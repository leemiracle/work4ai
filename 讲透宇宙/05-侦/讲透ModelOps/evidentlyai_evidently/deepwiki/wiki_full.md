# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/evidently/_version.py](src/evidently/_version.py)

</details>



This document provides a comprehensive introduction to Evidently, an open-source Python framework for evaluating, testing, and monitoring machine learning (ML) and large language model (LLM) systems. This overview covers the framework's core purpose, architectural design, and primary usage patterns. 

For detailed installation instructions, see [Installation and Setup](#2). For in-depth coverage of specific evaluation capabilities, see [Core Capabilities](#1.1) and [LLM Evaluation](#4). For a deep dive into the system structure, see [Architectural Overview](#1.2).

## Purpose and Scope

Evidently is designed to address the complete evaluation lifecycle for ML and LLM systems, from experimental validation to production monitoring. The framework provides a unified interface for assessing data quality, model performance, and system behavior across tabular and text data domains [README.md:1-36]().

The framework supports three primary evaluation modes:
- **Offline evaluation**: One-time analysis and reporting for experiments and debugging [README.md:40-45]().
- **Continuous testing**: Automated validation with pass/fail conditions for CI/CD pipelines [README.md:47-51]().
- **Live monitoring**: Real-time tracking of system performance and data drift via a web-based UI [README.md:56-68]().

Evidently processes various data types including structured datasets, model predictions, and LLM outputs, producing results in multiple formats including interactive reports, JSON exports, and monitoring dashboards [README.md:177-182]().

Sources: [README.md:1-68](), [README.md:177-182]()

## Core System Architecture

The following diagram illustrates Evidently's modular architecture and how its major components, such as `Report` and `TestSuite`, interact with data structures like `Dataset` and `DataDefinition`.

**System Architecture Overview**

```mermaid
graph TB
    subgraph "Data Input Layer"
        PandasDF["pandas.DataFrame"]
        MLPredictions["Model Predictions"] 
        LLMOutputs["LLM Outputs"]
    end
    
    subgraph "Data Processing Core"
        Dataset["evidently.Dataset"]
        DataDefinition["evidently.DataDefinition"]
        ColumnMapping["evidently.ColumnMapping"] 
        Descriptors["evidently.descriptors.*"]
    end
    
    subgraph "Evaluation Engine"
        Report["evidently.report.Report"]
        TestSuite["evidently.test_suite.TestSuite"]
        Metrics["evidently.metrics.*"]
        Presets["evidently.presets.*"]
    end
    
    subgraph "Execution Layer"
        PythonEngine["evidently.base_metric.PythonEngine"]
        MetricRegistry["Metric Registry"]
    end
    
    subgraph "Output Generation" 
        Snapshot["evidently.suite.base_suite.Snapshot"]
        HTMLReport["HTML Report"]
        JSONExport["JSON Export"]
    end
    
    subgraph "User Interfaces"
        PythonAPI["Python API"]
        CLI["evidently ui"]
        MonitoringUI["evidently-ui-lib (React)"]
    end
    
    subgraph "Storage Backends"
        Workspace["evidently.ui.workspace.Workspace"]
        CloudWorkspace["evidently.ui.workspace.CloudWorkspace"] 
    end
    
    PandasDF --> Dataset
    MLPredictions --> Dataset
    LLMOutputs --> Dataset
    
    Dataset --> DataDefinition
    DataDefinition --> ColumnMapping
    ColumnMapping --> Descriptors
    
    Descriptors --> Report
    Descriptors --> TestSuite
    Report --> Metrics
    Report --> Presets
    
    Metrics --> PythonEngine
    Presets --> PythonEngine
    PythonEngine --> MetricRegistry
    
    MetricRegistry --> Snapshot
    Snapshot --> HTMLReport
    Snapshot --> JSONExport  
    
    PythonAPI --> Report
    PythonAPI --> TestSuite
    CLI --> MonitoringUI
    MonitoringUI --> Workspace
    
    Snapshot --> Workspace
    Workspace --> CloudWorkspace
```

This architecture demonstrates Evidently's separation of concerns: data processing transforms raw inputs into structured `Dataset` objects [README.md:114-121](), the evaluation engine computes metrics and tests, and the `Workspace` handles the persistence of results as `Snapshots`. For more details, see [Architectural Overview](#1.2).

Sources: [README.md:27-36](), [README.md:91-139](), [README.md:201-206]()

## Primary Usage Patterns

Evidently supports two main entry points for evaluation, each optimized for different stages of the ML lifecycle:

**Report-Based Evaluation Workflow**
Reports compute and summarize data, ML, and LLM quality evaluations. They are best for experiments and exploratory analysis [README.md:40-45]().

```mermaid
graph LR
    subgraph "Input Preparation"
        CurrentData["current: pd.DataFrame"]
        RefData["reference: pd.DataFrame"] 
    end
    
    subgraph "Report Configuration"
        ReportClass["Report([Metrics/Presets])"]
        DataDriftPreset["DataDriftPreset"]
        TextEvals["TextEvals"]
    end
    
    subgraph "Execution"
        RunReport["report.run(current, reference)"]
    end
    
    subgraph "Output Options"
        InteractiveView["Jupyter Display"]
        HTMLExport["save_html()"]
        JSONExport["json()"]
    end
    
    CurrentData --> ReportClass
    RefData --> ReportClass
    DataDriftPreset --> ReportClass
    TextEvals --> ReportClass
    
    ReportClass --> RunReport
    RunReport --> InteractiveView
    RunReport --> HTMLExport
    RunReport --> JSONExport
```

**Test Suite Validation Workflow**
A `TestSuite` adds pass/fail conditions to metrics, making it ideal for regression testing and CI/CD checks [README.md:47-51]().

```mermaid
graph LR
    subgraph "Test Configuration"
        TestSuiteClass["TestSuite([Tests])"]
        TestConditions["gt, lt, eq"]
    end
    
    subgraph "Validation Execution"  
        RunTests["test_suite.run()"]
    end
    
    subgraph "Results Processing"
        TestStatus["SUCCESS / FAIL / ERROR"]
    end
    
    TestSuiteClass --> RunTests
    TestConditions --> TestSuiteClass
    RunTests --> TestStatus
```

For details on these components, see [Core Capabilities](#1.1).

Sources: [README.md:38-51](), [README.md:83-181]()

## Key Framework Components

| Component | Purpose | Key Classes / Namespaces |
|-----------|---------|-------------|
| **Data Processing** | Transform raw inputs into structured datasets | `Dataset`, `DataDefinition`, `ColumnMapping` |
| **Reports** | Summarize evaluation metrics | `evidently.report.Report` |
| **Test Suites** | Validate data with pass/fail conditions | `evidently.test_suite.TestSuite` |
| **Metrics** | Individual evaluation computations | `evidently.metrics.*` |
| **Presets** | Pre-configured evaluation bundles | `DataDriftPreset`, `TextEvals` |
| **Descriptors** | Row-level evaluators for text | `Sentiment`, `TextLength`, `Contains` |
| **Monitoring UI** | Web dashboard for tracking metrics | `evidently ui` command |
| **Storage** | Persist evaluation results | `Workspace`, `Project` |

Sources: [README.md:91-99](), [README.md:114-121](), [README.md:132-136](), [README.md:154-167](), [README.md:201-206]()

## Evaluation Capabilities Overview

Evidently provides over 100 built-in evaluations [README.md:33](). These are categorized into several domains to support diverse ML tasks.

**Built-in Evaluation Domains**

```mermaid
graph TD
    subgraph "LLM & Text"
        TextDescriptors["Text Descriptors (Sentiment, Length)"]
        LLMJudges["LLM-as-a-Judge"]
    end
    
    subgraph "Data Quality & Drift"
        DataDrift["Data Drift (PSI, KS-test)"]
        Quality["Data Quality (Missing values, Duplicates)"]
    end
    
    subgraph "ML Performance"
        Classification["Classification (Accuracy, F1)"]
        Regression["Regression (MAE, RMSE)"]
        RecSys["Ranking & Recommendations"]
    end
    
    TextDescriptors --> LLMJudges
    DataDrift --> Quality
    Classification --> RecSys
    Regression --> RecSys
```

For a full list of metrics and presets, see [Core Capabilities](#1.1). For specific LLM evaluation techniques, see [LLM Evaluation](#4).

Sources: [README.md:27-36](), [README.md:97-98](), [README.md:154-164](), [README.md:208-210]()

---

# Page: Core Capabilities

# Core Capabilities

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



This document details the main features of Evidently: Reports, Test Suites, monitoring dashboards, and LLM evaluation capabilities. These core capabilities provide comprehensive ML and LLM evaluation, from experiments to production monitoring, built on a modular three-layer architecture (Evaluation, Testing, and Visualization).

## Framework Capabilities Overview

Evidently provides modular evaluation tools built around four core capabilities. The framework supports both tabular and text data, with 100+ built-in metrics and extensible Python interfaces for custom evaluations.

**Core Capabilities Architecture**

```mermaid
flowchart TD
    subgraph "Core Execution Layer"
        Report["Report: evidently.core.report.Report"]
        TestSuite["TestSuite: evidently.legacy.test_suite.TestSuite"]
        Context["Context: evidently.core.report.Context"]
        Snapshot["Snapshot: evidently.core.report.Snapshot"]
    end
    
    subgraph "Metrics System"
        Metric["Metric: evidently.core.metric_types.Metric"]
        DataDriftPreset["DataDriftPreset: evidently.presets"]
        TextEvals["TextEvals: LLM evaluation preset"]
        Descriptors["Descriptors: evidently.descriptors"]
    end
    
    subgraph "Monitoring Infrastructure"
        MonitoringUI["evidently-ui-lib: React dashboard"]
        Workspace["Workspace: evidently.ui.workspace.Workspace"]
        Project["Project: evidently.ui.workspace.Project"]
    end
    
    subgraph "Data Processing"
        Dataset["Dataset: evidently.core.datasets.Dataset"]
        DataDefinition["DataDefinition: evidently.core.datasets.DataDefinition"]
        ColumnRole["ColumnRole: evidently.core.datasets.ColumnRole"]
    end
    
    Report --> Context
    TestSuite --> Context
    Context --> Metric
    Metric --> DataDriftPreset
    Metric --> TextEvals
    
    Report --> Snapshot
    TestSuite --> Snapshot
    Snapshot --> Workspace
    Workspace --> Project
    Project --> MonitoringUI
    
    Dataset --> Report
    Dataset --> TestSuite
    DataDefinition --> Dataset
    Descriptors --> Dataset
```

Sources: [src/evidently/core/report.py:123-146](), [src/evidently/core/datasets.py:45-72](), [README.md:25-37]()

## Reports System

The `Report` class is the primary interface for computing and summarizing data, ML, and LLM quality evaluations. Reports execute metrics and generate `Snapshot` objects containing results and visualization widgets.

Key `Report` capabilities:
- **Modular Metrics**: Initialize with individual `Metric` instances or `MetricContainer` presets [src/evidently/core/report.py:48-52]().
- **Execution Lifecycle**: The `Report.run()` method initializes a `Context`, processes datasets, and executes calculations [src/evidently/core/report.py:123-146]().
- **Output Formats**: Export results as JSON, Python dictionaries, or interactive HTML files via `save_html()` [README.md:174-180]().
- **Caching**: The `Context` object manages state and caches computed metric results to optimize multi-metric runs [src/evidently/core/report.py:123-134]().

**Report Execution Pipeline**

```mermaid
flowchart LR
    subgraph "Input"
        PD["Pandas DataFrame"]
        DD["DataDefinition"]
        DS["Dataset: evidently.core.datasets.Dataset"]
    end
    
    subgraph "Execution"
        R["Report: evidently.core.report.Report"]
        CTX["Context: evidently.core.report.Context"]
        MET["Metric: evidently.core.metric_types.Metric"]
    end
    
    subgraph "Output"
        SN["Snapshot: evidently.core.report.Snapshot"]
        HTML["save_html()"]
        JSON["json()"]
    end
    
    PD --> DS
    DD --> DS
    DS --> R
    R --> CTX
    CTX --> MET
    MET --> SN
    SN --> HTML
    SN --> JSON
```

Sources: [src/evidently/core/report.py:123-190](), [README.md:86-141]()

## Test Suites

The `TestSuite` class extends the evaluation framework by adding pass/fail conditions to metrics. While Reports focus on measurement, Test Suites focus on validation and regression testing.

Key `TestSuite` capabilities:
- **Test Conditions**: Set conditions using simple syntax like `gt` (greater than) or `lt` (less than) [README.md:47-51]().
- **Zero-Setup Testing**: Automatically generate test conditions based on a reference dataset [README.md:49-50]().
- **Status Levels**: Results include statuses such as `SUCCESS`, `FAIL`, `WARNING`, and `ERROR` [src/evidently/legacy/tests/base_test.py:43-43]().
- **CI/CD Integration**: Structured JSON output allows for automated gates in deployment pipelines.

Sources: [README.md:47-51](), [src/evidently/core/report.py:43-43]()

## Metrics and Presets

Evidently provides over 100 built-in metrics organized into `Presets` for common tasks.

### Core Metric Categories
- **Data Quality**: Statistics on missing values, duplicates, and correlations.
- **Data Drift**: Statistical tests (e.g., PSI, KS, Jensen-Shannon) to detect distribution shifts [src/evidently/presets/drift.py:23-23]().
- **Classification/Regression**: Standard ML performance metrics (Accuracy, F1, RMSE, etc.) [src/evidently/ui/service/demo_projects/reviews.py:110-110]().
- **Text Analysis**: Specialized descriptors for NLP tasks [src/evidently/descriptors/__init__.py:1-20]().

### Implementation Pattern
Metrics follow a separation of concerns:
1.  **Metric**: Defines the parameters and required data [src/evidently/core/metric_types.py:20-20]().
2.  **MetricResult**: A Pydantic-based model for the calculated values [src/evidently/core/metric_types.py:23-23]().
3.  **MetricCalculation**: The actual logic performed within the `Context` [src/evidently/core/metric_types.py:21-21]().

Sources: [src/evidently/core/report.py:20-26](), [src/evidently/ui/service/demo_projects/reviews.py:105-129]()

## Monitoring Dashboard

The Monitoring UI enables visualization of metrics and test results over time by organizing snapshots into `Projects`.

Key components:
- **Workspace**: Manages the storage of projects and snapshots. Can be `LocalWorkspace` (file-based) or `RemoteWorkspace` (API-based) [src/evidently/ui/workspace.py:4-6]().
- **Project**: Groups related evaluations and defines the dashboard configuration [src/evidently/ui/workspace.py:146-162]().
- **Dashboard Panels**: Configurable visualizations including `DashboardPanelPlot` and `DashboardTabModel` [src/evidently/ui/workspace.py:43-45]().
- **ProjectDashboard**: Interface for adding tabs and panels to a project's view [src/evidently/ui/workspace.py:59-67]().

**Monitoring Infrastructure**

```mermaid
flowchart TD
    subgraph "Storage"
        WS["Workspace: evidently.ui.workspace.Workspace"]
        PRJ["Project: evidently.ui.workspace.Project"]
        SNP["Snapshot: evidently.core.report.Snapshot"]
    end
    
    subgraph "Visualization"
        DB["ProjectDashboard: evidently.ui.workspace.ProjectDashboard"]
        PANEL["DashboardPanelPlot: evidently.sdk.models.DashboardPanelPlot"]
        TAB["DashboardTabModel: evidently.sdk.models.DashboardTabModel"]
    end
    
    WS --> PRJ
    PRJ --> SNP
    PRJ --> DB
    DB --> TAB
    TAB --> PANEL
```

Sources: [src/evidently/ui/workspace.py:59-162](), [tests/future/test_ui/test_workspace/test_local.py:14-15]()

## LLM Evaluation Capabilities

Evidently features specialized support for Generative AI and RAG (Retrieval-Augmented Generation) systems.

- **Descriptors**: Row-level evaluators that extract features from text, such as `Sentiment`, `TextLength`, and `Contains` [README.md:111-120]().
- **LLM-as-a-Judge**: Using LLMs to evaluate other LLM outputs for criteria like relevance or toxicity [README.md:141-141]().
- **TextEvals Preset**: A pre-configured set of metrics for rapid text data assessment [src/evidently/presets/text_evals.py:25-25]().
- **DataDefinition for LLM**: Roles like `Context`, `Input`, and `Descriptor` allow the framework to understand the structure of LLM interactions [src/evidently/core/datasets.py:60-72]().

### LLM Evaluation Example
```python
eval_dataset = Dataset.from_pandas(
    df,
    descriptors=[
        Sentiment("answer", alias="Sentiment"),
        TextLength("answer", alias="Length")
    ]
)
report = Report([TextEvals()])
report.run(eval_dataset)
```

Sources: [src/evidently/core/datasets.py:45-72](), [README.md:113-122](), [src/evidently/ui/service/demo_projects/reviews.py:80-85]()

---

# Page: Architectural Overview

# Architectural Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/future_examples/future_dashboads.ipynb](examples/future_examples/future_dashboads.ipynb)
- [examples/future_examples/list_metrics.ipynb](examples/future_examples/list_metrics.ipynb)
- [examples/future_examples/metric_workbench.ipynb](examples/future_examples/metric_workbench.ipynb)
- [src/evidently/core/metric_types.py](src/evidently/core/metric_types.py)
- [src/evidently/future/datasets.py](src/evidently/future/datasets.py)
- [src/evidently/future/metric_types.py](src/evidently/future/metric_types.py)
- [src/evidently/future/report.py](src/evidently/future/report.py)
- [src/evidently/metrics/column_statistics.py](src/evidently/metrics/column_statistics.py)
- [src/evidently/metrics/row_test_summary.py](src/evidently/metrics/row_test_summary.py)
- [src/evidently/presets/dataset_stats.py](src/evidently/presets/dataset_stats.py)
- [tests/future/test_data_definition.py](tests/future/test_data_definition.py)

</details>



This document provides a high-level overview of Evidently's system architecture, covering the core components, data flow, and execution engines that enable ML monitoring and evaluation capabilities.

## System Architecture

Evidently follows a layered architecture with clear separation between data processing, metric calculation, and presentation layers. The system is designed around a polymorphic type system that enables extensible metric definitions and flexible execution engines.

### Core Architecture Components

```mermaid
graph TB
    subgraph "Data Layer"
        PandasDataset["Dataset (core.datasets)"]
        DataDefinition["DataDefinition"]
        ColumnMapping["ColumnMapping (legacy)"]
    end
    
    subgraph "Execution Layer"
        Context["Context (core.report)"]
        MetricCalculationBase["MetricCalculationBase (core.metric_types)"]
    end
    
    subgraph "Type System"
        EvidentlyBaseModel["EvidentlyBaseModel"]
        PolymorphicModel["PolymorphicModel"]
        MetricResult["MetricResult"]
    end
    
    subgraph "Output Layer"
        Snapshot["Snapshot (core.report)"]
        Report["Report (core.report)"]
        BaseWidgetInfo["BaseWidgetInfo (legacy)"]
    end
    
    PandasDataset --> Context
    DataDefinition --> PandasDataset
    Context --> MetricCalculationBase
    MetricCalculationBase --> MetricResult
    MetricResult --> Snapshot
    Snapshot --> Report
    
    EvidentlyBaseModel --> PolymorphicModel
    PolymorphicModel --> MetricResult
    PolymorphicModel --> MetricCalculationBase
```

**Sources:** [src/evidently/core/datasets.py:583-647](), [src/evidently/core/report.py:84-211](), [src/evidently/pydantic_utils.py:196-291](), [src/evidently/core/metric_types.py:165-220]()

### Data Processing Pipeline

The data processing pipeline transforms raw input data through structured definitions and feature engineering to produce analysis-ready datasets.

```mermaid
graph LR
    subgraph "Input Processing"
        DataFrame["pd.DataFrame"]
        DataDef["DataDefinition"]
    end
    
    subgraph "Dataset Creation"
        DatasetClass["Dataset (core.datasets)"]
        DatasetColumn["DatasetColumn"]
        ColumnType["ColumnType (legacy)"]
    end
    
    subgraph "Feature Processing"
        Descriptor["Descriptor (core.datasets)"]
        GeneratedFeatures["_generate_descriptors()"]
    end
    
    subgraph "Analysis Ready"
        Context["Context"]
        MetricCalc["MetricCalculationBase"]
    end
    
    DataFrame --> DatasetClass
    DataDef --> DatasetClass
    DatasetClass --> DatasetColumn
    DatasetColumn --> Descriptor
    Descriptor --> GeneratedFeatures
    GeneratedFeatures --> Context
    Context --> MetricCalc
```

**Sources:** [src/evidently/core/datasets.py:683-753](), [src/evidently/core/datasets.py:308-346](), [src/evidently/core/datasets.py:651-681](), [src/evidently/core/datasets.py:722-736]()

## Execution Engines

Evidently uses a dual execution engine approach, transitioning from a legacy metric system to a next-generation engine for enhanced performance and type safety.

### Current Execution Engine

The `Context` manages the execution flow, ensuring that metrics are calculated and results are cached.

```mermaid
graph TD
    subgraph "Metric Definition"
        Metric["Metric[TCalculation]"]
        MetricConfig["MetricConfig"]
    end
    
    subgraph "Calculation Layer"
        MetricCalculation["MetricCalculationBase[TResult]"]
        Context["Context"]
        get_metric_result["Context.get_metric_result()"]
    end
    
    subgraph "Result Processing"
        MetricResult["MetricResult"]
        SingleValue["SingleValue"]
        ByLabelValue["ByLabelValue"]
    end
    
    Metric --> MetricCalculation
    MetricCalculation --> Context
    Context --> get_metric_result
    get_metric_result --> MetricResult
    MetricResult --> SingleValue
    MetricResult --> ByLabelValue
```

**Sources:** [src/evidently/core/metric_types.py:653-713](), [src/evidently/core/metric_types.py:77-120](), [src/evidently/core/report.py:112-133]()

### Type System and Polymorphism

The framework uses a sophisticated type system built on Pydantic that enables runtime type resolution via aliases.

```mermaid
graph TB
    subgraph "Base Types"
        BaseModel["BaseModel"]
        FrozenBaseModel["FrozenBaseModel"]
    end
    
    subgraph "Evidently Core"
        PolymorphicModel["PolymorphicModel"]
        EvidentlyBaseModel["EvidentlyBaseModel"]
        AutoAliasMixin["AutoAliasMixin"]
    end
    
    subgraph "Type Registration"
        TYPE_ALIASES["TYPE_ALIASES"]
        register_type_alias["register_type_alias()"]
    end
    
    BaseModel --> FrozenBaseModel
    FrozenBaseModel --> EvidentlyBaseModel
    BaseModel --> PolymorphicModel
    PolymorphicModel --> EvidentlyBaseModel
    EvidentlyBaseModel --> MetricResult
    register_type_alias --> TYPE_ALIASES
```

**Sources:** [src/evidently/pydantic_utils.py:69-120](), [src/evidently/pydantic_utils.py:196-291](), [src/evidently/pydantic_utils.py:322-349]()

## Report Generation System

The report generation system orchestrates metric calculation, widget rendering, and output formatting.

### Report Execution Flow

The `Report.run()` method initializes the context and iterates through requested metrics or presets.

```mermaid
graph TD
    subgraph "Input Stage"
        current_data["current_data: Dataset"]
        reference_data["reference_data: Dataset"]
        metrics_list["metrics: List[MetricOrContainer]"]
    end
    
    subgraph "Execution Context"
        Context["Context"]
        Snapshot["Snapshot"]
        MetricContainer["MetricContainer"]
    end
    
    subgraph "Calculation Engine"
        calculate_metric["calculate_metric()"]
        MetricCalculationBase["MetricCalculationBase"]
    end
    
    subgraph "Output Generation"
        SnapshotItem["SnapshotItem"]
        render_widgets["MetricResult.widget"]
        HTML_output["save_html()"]
    end
    
    current_data --> Context
    reference_data --> Context
    metrics_list --> Snapshot
    Context --> calculate_metric
    calculate_metric --> MetricResult
    MetricResult --> render_widgets
    render_widgets --> SnapshotItem
    SnapshotItem --> HTML_output
```

**Sources:** [src/evidently/core/report.py:322-341](), [src/evidently/core/report.py:112-133](), [src/evidently/core/report.py:666-685](), [src/evidently/core/metric_types.py:182-183]()

### Context and Metric Resolution

The `Context` class serves as the central execution coordinator, managing metric dependencies and providing data access patterns via `DatasetColumn`.

**Sources:** [src/evidently/core/report.py:84-211](), [src/evidently/core/report.py:56-74](), [src/evidently/core/metric_types.py:77-120]()

## Metric Type System

Evidently defines a comprehensive type system for metric results that supports various data analysis patterns.

### Metric Result Types

| Class Name | Purpose | Result Type |
| :--- | :--- | :--- |
| `SingleValue` | Stores a single numeric or boolean result. | `Value = Union[float, int]` |
| `CountValue` | Stores count and share (e.g., missing values). | `count: int, share: float` |
| `ByLabelValue` | Stores results mapped to specific labels. | `values: Dict[Label, SingleValue]` |
| `MeanStdValue` | Stores mean and standard deviation. | `mean: float, std: float` |

**Sources:** [src/evidently/core/metric_types.py:278-453](), [src/evidently/core/metric_types.py:291-317](), [src/evidently/core/metric_types.py:319-372]()

### Metric Testing Framework

The testing framework provides declarative test definitions (e.g., `eq`, `lt`, `gte`) that bind to specific metric results.

```mermaid
graph TD
    subgraph "Test Definition"
        MetricTest["MetricTest"]
        BoundTest["BoundTest"]
    end
    
    subgraph "Test Binding"
        bind_single["bind_single()"]
        bind_by_label["bind_by_label()"]
    end
    
    subgraph "Test Execution"
        run_test["run_test()"]
        MetricTestResult["MetricTestResult"]
        TestStatus["TestStatus (legacy)"]
    end
    
    MetricTest --> bind_single
    bind_single --> BoundTest
    BoundTest --> run_test
    run_test --> MetricTestResult
    MetricTestResult --> TestStatus
```

**Sources:** [src/evidently/core/metric_types.py:715-755](), [src/evidently/core/metric_types.py:757-768](), [src/evidently/core/metric_types.py:268-276]()

## Next-Generation API Bridge

Evidently is transitioning to a "Future" API. Compatibility is maintained through backport utilities that convert new snapshots to legacy formats for use in the existing UI.

*   **Snapshot Conversion:** `snapshot_v2_to_v1` converts next-gen snapshots to legacy `Report` objects.
*   **Metric Mapping:** Future metrics inherit from `evidently.core.metric_types.Metric`.

**Sources:** [examples/future_examples/future_dashboads.ipynb:27-28](), [src/evidently/future/metric_types.py:1-2]()

## Storage and Serialization

The framework provides multiple serialization strategies, primarily utilizing Pydantic for JSON compatibility and a custom `NumpyEncoder` for handling scientific data types.

**Sources:** [src/evidently/pydantic_utils.py:322-349](), [src/evidently/core/report.py:389-443](), [src/evidently/core/report.py:407-425]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker/Dockerfile.service](docker/Dockerfile.service)
- [docker/Dockerfile.service.dev](docker/Dockerfile.service.dev)
- [pyproject.toml](pyproject.toml)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.min.txt](requirements.min.txt)
- [src/evidently/legacy/utils/visualizations.py](src/evidently/legacy/utils/visualizations.py)
- [src/evidently/ui/utils.py](src/evidently/ui/utils.py)
- [tests/test_setup.py](tests/test_setup.py)
- [ui/README.md](ui/README.md)
- [ui/package.json](ui/package.json)
- [ui/packages/evidently-ui-lib/package.json](ui/packages/evidently-ui-lib/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/pnpm-workspace.yaml](ui/pnpm-workspace.yaml)
- [ui/service/package.json](ui/service/package.json)
- [ui/standalone/package.json](ui/standalone/package.json)
- [ui/tsconfig.base.ui.json](ui/tsconfig.base.ui.json)

</details>



This document covers installation procedures, dependency management, and development environment setup for the Evidently framework. It includes basic installation methods, optional feature sets, development workflows, and build system configuration using `hatchling`.

For information about using the CLI after installation, see [Command Line Interface](#7). For details on setting up a local development environment, see [Development Environment](#2.1). For production and Docker deployment, see [Docker and Production Deployment](#2.2).

## Basic Installation

Evidently supports installation through multiple package managers with Python 3.10+ compatibility [pyproject.toml:14]().

### PyPI Installation

```bash
pip install evidently
```

### Conda Installation  

```bash
conda install -c conda-forge evidently
```

The base installation includes core functionality for reports, test suites, and basic metrics.

**Installation Options Diagram**

```mermaid
graph TD
    A["pip install evidently"] --> B["Base Package"]
    C["pip install evidently[llm]"] --> D["LLM Evaluation"]
    E["pip install evidently[dev]"] --> F["Development Tools"]
    G["pip install evidently[spark]"] --> H["Apache Spark Support"] 
    I["pip install evidently[fsspec]"] --> J["Cloud Storage"]
    
    B --> K["Core Dependencies"]
    K --> L["plotly>=5.10.0"]
    K --> M["pandas[parquet]>=1.3.5"]
    K --> N["scikit-learn>=1.1.1"]
    K --> O["litestar>=2.19.0"]
    
    D --> P["openai>=1.16.2"]
    D --> Q["transformers[torch]>=4.39.3"]
    D --> R["sentence-transformers>=2.7.0"]
    
    F --> S["pytest==7.4.4"]
    F --> T["mypy==1.1.1"]
    F --> U["ruff==0.3.7"]
    
    H --> V["pyspark>=3.4.0"]
    
    J --> W["s3fs>=2024.9.0"]
    J --> X["gcsfs>=2024.9.0"]
```

Sources: [pyproject.toml:30-57](), [pyproject.toml:59-110]()

## Installation Options and Extras

Evidently provides several optional feature sets through `project.optional-dependencies` [pyproject.toml:59]().

### Available Extras

| Extra | Purpose | Key Dependencies |
|-------|---------|------------------|
| `llm` | LLM evaluation and text analysis | `openai`, `evaluate`, `transformers`, `sentence-transformers`, `litellm` |
| `dev` | Development and testing tools | `pytest`, `mypy`, `ruff`, `pre-commit`, `pip-audit` |
| `spark` | Apache Spark integration | `pyspark>=3.4.0` |
| `fsspec` | Cloud storage backends | `s3fs`, `gcsfs` |
| `sql` | SQL storage for the UI service | `sqlalchemy`, `psycopg2-binary`, `alembic` |

### Combined Installation

```bash
# Install multiple extras
pip install evidently[llm,dev,spark,fsspec,sql]

# Development with all features
pip install -e .[dev,spark,fsspec,llm]
```

### Core Dependencies

The base installation requires these essential packages:

- **Data Processing**: `pandas[parquet]>=1.3.5`, `numpy>=1.23.0`, `scipy>=1.10.0` [pyproject.toml:34-37]()
- **ML Libraries**: `scikit-learn>=1.1.1`, `statsmodels>=0.14.0`, `nltk>=3.6.7` [pyproject.toml:31-36]()
- **Visualization**: `plotly>=5.10.0` [pyproject.toml:31]()
- **Web Framework**: `litestar>=2.19.0`, `uvicorn[standard]>=0.22.0` [pyproject.toml:41-43]()
- **Utilities**: `pydantic>=1.10.16`, `typer>=0.3`, `rich>=13`, `dynaconf>=3.2.4` [pyproject.toml:40-48]()

Sources: [pyproject.toml:30-57](), [requirements.min.txt:1-30]()

## Development Setup

### Environment Preparation

Evidently requires Python 3.10 or higher [CONTRIBUTING.md:43-44]().

```bash
# Clone repository
git clone https://github.com/evidentlyai/evidently.git
cd evidently

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows
```

### Development Installation

To use the local copy as an editable dependency:

```bash
pip install -e .[dev,llm]
```

For details on setting up the React-based UI workspace, see [Development Environment](#2.1).

### Development Workflow

The project uses `pre-commit` for automated checks and `ruff` for linting [CONTRIBUTING.md:89-104]().

```mermaid
graph LR
    A["Local Development"] --> B["pre-commit install"]
    B --> C["ruff check & format"]
    C --> D["mypy"]
    D --> E["pytest tests/"]
    
    F["GitHub Push"] --> G["GitHub Actions CI"]
    G --> H["changed_files job"]
    H --> I["linter job"]
    H --> J["test jobs"]
    
    I --> K["pre-commit run --all"]
    I --> L["mypy"]
    
    J --> M["test-minimal (min reqs)"]
    J --> N["Example Tests (notebooks)"]
```

Sources: [CONTRIBUTING.md:87-121](), [.github/workflows/main.yml:31-187]()

## Dependencies and Requirements

### Minimum Requirements

The project maintains exact version specifications for reproducible builds in `requirements.min.txt` [requirements.min.txt:1-36]().

### Version Constraints

Core dependencies use lower-bound constraints in `pyproject.toml` but exact versions in `requirements.min.txt` for CI/CD consistency:

- `pandas[parquet]>=1.3.5` [pyproject.toml:34]() vs `pandas[parquet]==1.3.5` [requirements.min.txt:5]()
- `plotly>=5.10.0,<6` [pyproject.toml:31]() vs `plotly==5.10.0` [requirements.min.txt:2]()

### Python Version Support

- **Minimum**: Python 3.10 [pyproject.toml:14]()
- **Tested**: Python 3.10, 3.11, 3.12, 3.13 [pyproject.toml:25-28]()
- **Platforms**: Ubuntu, Windows, macOS [.github/workflows/main.yml:151]()

Sources: [pyproject.toml:14-29](), [requirements.min.txt:1-36]()

## Build System and Package Structure

The build system transitioned to `hatchling` [pyproject.toml:1-3]().

**Build System Structure**

```mermaid
graph TD
    A["pyproject.toml"] --> B["hatchling.build"]
    A --> C["tool.hatch.version"]
    C --> D["src/evidently/_version.py"]
    
    E["package structure"] --> F["src/evidently/"]
    F --> G["nbextension/static/"]
    F --> H["legacy/ui/assets/"]
    F --> I["ui/service/assets/"]
    F --> J["ui/service/storage/sql/migrations/"]
    
    K["project.scripts"] --> L["evidently = evidently.cli:app"]
```

### Package Data and Assets

Hatch is configured to include static assets for various UI components in the wheel [pyproject.toml:121-125]():

- **Jupyter Extension**: `src/evidently/nbextension/static`
- **Legacy UI**: `src/evidently/legacy/ui/assets`
- **Current UI Service**: `src/evidently/ui/service/assets`
- **Database Migrations**: `src/evidently/ui/service/storage/sql/migrations`

Sources: [pyproject.toml:1-132](), [src/evidently/_version.py]()

## Verification and Testing

### Installation Verification

```python
import evidently
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset

print(f"Evidently version: {evidently.__version__}")
```

### Running Tests

```bash
# Run unit tests
pytest -v tests

# Run smoke tests (examples)
python example_test.py
```

For details on running the full CI suite, see [Development Environment](#2.1).

Sources: [CONTRIBUTING.md:115-133](), [.github/workflows/examples.yml:48-50]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/on-create.sh](.devcontainer/on-create.sh)
- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.min.txt](requirements.min.txt)
- [src/evidently/ui/utils.py](src/evidently/ui/utils.py)
- [tests/test_setup.py](tests/test_setup.py)
- [ui/README.md](ui/README.md)
- [ui/package.json](ui/package.json)
- [ui/packages/evidently-ui-lib/package.json](ui/packages/evidently-ui-lib/package.json)
- [ui/pnpm-lock.yaml](ui/pnpm-lock.yaml)
- [ui/pnpm-workspace.yaml](ui/pnpm-workspace.yaml)
- [ui/service/package.json](ui/service/package.json)
- [ui/standalone/package.json](ui/standalone/package.json)
- [ui/tsconfig.base.ui.json](ui/tsconfig.base.ui.json)

</details>



This page details the setup and configuration required for local development and contribution to the Evidently codebase. It covers the Python backend, the React-based UI workspace, and the automated quality assurance tools used in the project.

## 1. Python Backend Setup

Evidently supports Python 3.10 and newer for development [CONTRIBUTING.md:43-44](). The backend relies on a variety of data science and web service libraries.

### 1.1 Virtual Environment
It is recommended to use a virtual environment to isolate dependencies.

```bash
# MacOS / Linux
python3 -m venv venv
source venv/bin/activate

# Windows
py -m venv venv
.\venv\Scripts\activate
```
Sources: [CONTRIBUTING.md:46-60]()

### 1.2 Installation in Editable Mode
To reflect changes immediately, install the package in editable mode with development and LLM extras.

```bash
pip install -e ".[dev,llm]"
```
Sources: [CONTRIBUTING.md:68-83]()

### 1.3 Backend Dependency Architecture

The backend is structured around core data processing and the `litestar` web framework for the monitoring service.

```mermaid
graph TD
    subgraph "Core Dependencies"
        A["pandas[parquet]"] --> B["Data Handling"]
        C["scikit-learn"] --> D["Statistical Calculations"]
        E["plotly"] --> F["Visualization Generation"]
    end

    subgraph "Service Layer"
        G["litestar"] --> H["API Framework"]
        I["uvicorn"] --> J["ASGI Server"]
        K["pydantic"] --> L["Data Validation/Serialization"]
    end

    subgraph "Development Tools"
        M["pytest"] --> N["Test Runner"]
        O["ruff"] --> P["Linting/Formatting"]
        Q["mypy"] --> R["Static Type Checking"]
    end
```
Sources: [requirements.min.txt:1-36](), [requirements.dev.txt:1-30]()

---

## 2. UI Frontend Setup

The Evidently UI is a monorepo located in the `ui/` directory, managed by `pnpm` workspaces [ui/pnpm-workspace.yaml](). It consists of a shared library and several entry-point applications.

### 2.1 Workspace Structure
The UI utilizes a `pnpm` workspace to manage internal dependencies between packages.

| Package Path | Entity Name | Purpose |
| :--- | :--- | :--- |
| `ui/packages/evidently-ui-lib` | `evidently-ui-lib` | Core React component library and logic [ui/packages/evidently-ui-lib/package.json:2]() |
| `ui/service` | `service` | The main monitoring dashboard application [ui/service/package.json:2]() |
| `ui/standalone` | `standalone` | Assets for Jupyter notebook extensions [ui/package.json:11]() |

### 2.2 Building the UI
Building the UI involves compiling TypeScript/React code and syncing the resulting assets into the Python package structure.

```bash
cd ui
pnpm install
pnpm full-build
```
The `full-build` script executes the following sequence:
1. `pnpm build`: Compiles all workspace projects [ui/package.json:7]().
2. `clean-assets-all`: Removes old assets from `src/evidently/ui/service/assets` [ui/package.json:12]().
3. `copy-assets-all`: Copies new bundles into the Python source tree for distribution [ui/package.json:13]().

Sources: [ui/package.json:1-23](), [ui/service/package.json:1-31]()

---

## 3. Code Quality and Linting

Evidently enforces strict code quality through several tools integrated into the development workflow and CI pipelines.

### 3.1 Toolchain Configuration
*   **Ruff**: Used for both linting and code formatting [CONTRIBUTING.md:97-104]().
*   **Mypy**: Performs static type checking for Python [CONTRIBUTING.md:106-113]().
*   **Biome**: Used for linting and formatting the UI (TypeScript/React) code [ui/service/package.json:9]().
*   **Pre-commit**: Orchestrates these checks locally before commits are finalized [CONTRIBUTING.md:87-93]().

### 3.2 CI Workflow Integration
The `CI` workflow in `.github/workflows/main.yml` uses a `changed_files` job to determine which tests to run based on the modified files [ .github/workflows/main.yml:31-39]().

```mermaid
graph TD
    subgraph "Local Dev"
        PC["pre-commit install"] --> PCH["pre-commit run"]
    end

    subgraph "CI Linter Job"
        PCH --> LINT["ruff check"]
        LINT --> MYPY["mypy"]
    end

    subgraph "CI Test Matrix"
        MYPY --> MIN["test-minimal (reqs.min.txt)"]
        MYPY --> MAIN["test (Python 3.10-3.12)"]
    end
```
Sources: [.github/workflows/main.yml:110-134](), [CONTRIBUTING.md:85-113]()

---

## 4. Testing Framework

### 4.1 Unit and Integration Tests
Python tests are managed by `pytest`.
```bash
pytest -v tests
```
Sources: [CONTRIBUTING.md:120]()

### 4.2 Smoke Testing (Examples)
The project validates functionality by running Jupyter notebooks from the `examples/` directory. This involves converting them to scripts via `nbconvert` and executing them against real datasets [CONTRIBUTING.md:123-133]().
*   **Script**: `example_test.py` [ .github/workflows/examples.yml:49]()
*   **Data**: Uses the Bike-Sharing dataset [ .github/workflows/examples.yml:27-31]()

### 4.3 UI Visual Testing
The UI service includes end-to-end tests using Playwright, located in the `ui/service` and `ui/html-visual-testing` packages [ui/service/package.json:11](), [ui/pnpm-lock.yaml:15-19]().

### 4.4 Minimal Requirements Validation
A specific test `tests/test_setup.py` ensures that `requirements.min.txt` stays in sync with `pyproject.toml` to prevent dependency drift [tests/test_setup.py:9-37]().

Sources: [tests/test_setup.py:1-42](), [.github/workflows/main.yml:149-180](), [.github/workflows/examples.yml:1-52]()

---

# Page: Docker and Production Deployment

# Docker and Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitbook.yaml](.gitbook.yaml)
- [.github/share-actions/generate-api-reference/action.yml](.github/share-actions/generate-api-reference/action.yml)
- [.github/share-actions/get-bikes-dataset-cached/action.yml](.github/share-actions/get-bikes-dataset-cached/action.yml)
- [.github/share-actions/get-scipy-datasets/action.yml](.github/share-actions/get-scipy-datasets/action.yml)
- [.github/share-actions/ui-node-pnpm-install/action.yml](.github/share-actions/ui-node-pnpm-install/action.yml)
- [.github/share-actions/ui-types-from-backend/action.yml](.github/share-actions/ui-types-from-backend/action.yml)
- [.github/workflows/deploy-artifacts-to-github-pages.yml](.github/workflows/deploy-artifacts-to-github-pages.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [docker/Dockerfile.service](docker/Dockerfile.service)
- [docker/Dockerfile.service.dev](docker/Dockerfile.service.dev)
- [docker/Makefile](docker/Makefile)
- [examples/service/.gitignore](examples/service/.gitignore)
- [examples/service/README.md](examples/service/README.md)
- [examples/service/docker_s3_tutorial.ipynb](examples/service/docker_s3_tutorial.ipynb)
- [examples/service/remote_demo_project.py](examples/service/remote_demo_project.py)
- [examples/service/run_service.sh](examples/service/run_service.sh)
- [examples/service/workspace_tutorial.ipynb](examples/service/workspace_tutorial.ipynb)
- [src/evidently/ui/service/api/projects.py](src/evidently/ui/service/api/projects.py)
- [src/evidently/ui/service/services/dashbord/file.py](src/evidently/ui/service/services/dashbord/file.py)

</details>



This document provides technical details for deploying Evidently in production environments using Docker. It covers the containerization strategy, official image configuration, and support for cloud storage backends like S3 and GCS.

For information on the CI/CD pipelines that build these images, see [CI/CD Pipelines](#8.1). For local development setup, see [Development Environment](#2.1).

## Docker Architecture

Evidently provides a containerized version of its monitoring service, built on a Python 3.11 slim Debian base. The architecture separates the service logic from the storage backend, allowing for scalable deployments.

```mermaid
graph TD
    subgraph "Docker Container"
        A["Entrypoint: evidently ui"] --> B["Litestar ASGI App"]
        B --> C["ProjectManager"]
        C --> D["Metadata Storage (SQL/Local)"]
        C --> E["Blob Storage (Local/S3/GCS)"]
    end

    subgraph "External Storage (Optional)"
        F[("Amazon S3")]
        G[("Google Cloud Storage")]
    end

    E -.-> F
    E -.-> G

    subgraph "Client Access"
        H["Browser (UI)"] --> A
        I["Python SDK (RemoteWorkspace)"] --> A
    end
```
**Docker Service Data Flow**

Sources: [docker/Dockerfile.service:1-32](), [src/evidently/ui/service/api/projects.py:50-58](), [examples/service/README.md:17-31]()

## Dockerfile Specifications

Evidently maintains two primary Dockerfiles for different lifecycle stages: production and development.

### Production Image (`Dockerfile.service`)
The production image is optimized for size and security. It uses a multi-stage-like approach where build tools are installed only to compile dependencies and then removed.

| Component | Specification |
| :--- | :--- |
| **Base Image** | `python:3.11-slim-bookworm` |
| **Default Extras** | `[sql]` (SQLAlchemy support for metadata) |
| **Build Tools** | `build-essential`, `make`, `gcc` (removed after install) |
| **Entrypoint** | `evidently ui --host 0.0.0.0` |
| **Working Dir** | `/app` |

The `INSTALL_EXTRAS` argument [docker/Dockerfile.service:5-5]() allows users to customize the installation (e.g., adding `[s3]` or `[gcs]`) during the build process.

Sources: [docker/Dockerfile.service:1-32]()

### Development Image (`Dockerfile.service.dev`)
The development image keeps build tools installed and is intended for rapid testing of local changes within a containerized environment.

Sources: [docker/Dockerfile.service.dev:1-30]()

## Image Build and Release Management

The `docker/Makefile` manages the build logic, including versioning and multi-platform support via `buildx`.

```mermaid
graph LR
    subgraph "Makefile Targets"
        direction TB
        build["make build"]
        build_dev["make build_dev"]
        release["make release"]
        buildx["make buildx"]
    end

    subgraph "Logic Flow"
        git_ver["Get CODE_VERSION from evidently._version"]
        git_ref["Get GIT_COMMIT_SHORT"]
        platform["Platform: linux/amd64, linux/aarch64"]
    end

    build --> git_ver
    release --> platform
    release --> git_ver
```
**Docker Build Automation**

The versioning logic [docker/Makefile:21-52]() ensures that production releases are only made from clean repositories and tagged with the version found in `evidently/_version.py`.

Sources: [docker/Makefile:1-97](), [src/evidently/_version.py]()

## Production Storage Backends

In production, Evidently often requires persistent storage that survives container restarts. While the default uses local filesystem storage, Evidently supports cloud backends.

### S3 and GCS Integration
To use cloud storage, the Docker image must be built or run with the appropriate `fsspec` implementations. The official documentation and examples provide a tutorial for configuring these backends.

- **S3 Support**: Requires `s3fs`.
- **GCS Support**: Requires `gcsfs`.

In a production environment, credentials are typically passed via environment variables (e.g., `AWS_ACCESS_KEY_ID`, `GOOGLE_APPLICATION_CREDENTIALS`).

Sources: [examples/service/README.md:12-12](), [docker/Dockerfile.service:5-5](), [.github/share-actions/get-scipy-datasets/action.yml:22-35]()

## Deployment Example: Evidently UI Service

The service can be started using the `evidently ui` command. When running in Docker, the `--host 0.0.0.0` flag is mandatory to allow external traffic to reach the container.

### Execution via Shell Script
A common pattern for starting the service is provided in `run_service.sh`:

```bash
# Example logic from run_service.sh
docker run -p 8000:8000 evidently/evidently-service:latest
```

Once running, the service exposes an API that `RemoteWorkspace` can interact with to upload snapshots.

### API Dependencies
The service uses `litestar` for routing. Key dependencies for project management include:
- `ProjectManager`: Manages the lifecycle of projects and snapshots [src/evidently/ui/service/api/projects.py:52-52]().
- `path_project_dependency`: A dependency injection function that retrieves a `Project` by ID and handles 404 errors [src/evidently/ui/service/api/projects.py:50-58]().

Sources: [examples/service/README.md:17-45](), [src/evidently/ui/service/api/projects.py:50-71](), [docker/Dockerfile.service:32-32]()

## GitHub Pages Artifact Deployment

For static reports and API documentation, Evidently uses a specialized workflow to deploy artifacts to GitHub Pages. This is distinct from the live UI service and is used for hosting generated documentation and test reports.

The workflow `deploy-artifacts-to-github-pages.yml` performs the following:
1. Downloads `api-reference` artifacts [`.github/workflows/deploy-artifacts-to-github-pages.yml:24-31`]().
2. Downloads `pytest-html-report` and `playwright-report` artifacts [`.github/workflows/deploy-artifacts-to-github-pages.yml:33-58`]().
3. Deploys to the `gh-pages` branch [`.github/workflows/deploy-artifacts-to-github-pages.yml:19-22`]().

Sources: [.github/workflows/deploy-artifacts-to-github-pages.yml:1-87](), [.github/share-actions/generate-api-reference/action.yml:1-49]()

---

# Page: Core Concepts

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

# Page: Data Input and Column Mapping

# Data Input and Column Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/future_examples/future_dashboads.ipynb](examples/future_examples/future_dashboads.ipynb)
- [examples/future_examples/list_metrics.ipynb](examples/future_examples/list_metrics.ipynb)
- [examples/future_examples/metric_workbench.ipynb](examples/future_examples/metric_workbench.ipynb)
- [src/evidently/core/datasets.py](src/evidently/core/datasets.py)
- [src/evidently/core/report.py](src/evidently/core/report.py)
- [src/evidently/future/datasets.py](src/evidently/future/datasets.py)
- [src/evidently/future/metric_types.py](src/evidently/future/metric_types.py)
- [src/evidently/future/report.py](src/evidently/future/report.py)
- [src/evidently/legacy/utils/data_preprocessing.py](src/evidently/legacy/utils/data_preprocessing.py)
- [src/evidently/ui/__init__.py](src/evidently/ui/__init__.py)
- [src/evidently/ui/service/demo_projects/reviews.py](src/evidently/ui/service/demo_projects/reviews.py)
- [src/evidently/ui/workspace.py](src/evidently/ui/workspace.py)
- [tests/future/test_data_definition.py](tests/future/test_data_definition.py)
- [tests/future/test_ui/test_workspace/test_local.py](tests/future/test_ui/test_workspace/test_local.py)

</details>



This document covers how Evidently handles data input, column type definitions, and data structure configuration. It explains the `DataDefinition` system for specifying column roles and types, automatic column type inference, and task-specific configurations for different ML scenarios.

## Overview

Evidently's data input system is built around two main concepts:

- **Dataset** - Wraps pandas DataFrames with metadata, type information, and computed descriptors.
- **DataDefinition** - Specifies column types, roles, and task configurations (classification, regression, etc.).

The system supports automatic column type inference while allowing explicit configuration for complex scenarios.

Title: Dataset Creation Flow
```mermaid
graph TD
    A["pandas.DataFrame"] --> B["Dataset.from_pandas()"]
    B --> C["PandasDataset"]
    C --> D["DataDefinition"]
    D --> E["Column Type Inference"]
    D --> F["Task Configuration"]
    E --> G["ColumnType enum"]
    F --> H["Classification/Regression/LLM"]
```
Sources: [src/evidently/core/datasets.py:588-601](), [src/evidently/core/datasets.py:683-762]()

## Core Data Structures

### DataDefinition Class

The `DataDefinition` class is the central configuration object that defines the structure and semantics of your data. It allows the framework to understand which columns should be treated as features, targets, or identifiers.

| Field | Type | Purpose |
|-------|------|---------|
| `numerical_columns` | `List[str]` | Columns containing continuous numeric values. |
| `categorical_columns` | `List[str]` | Columns with discrete categorical values. |
| `text_columns` | `List[str]` | Columns containing text data. |
| `datetime_columns` | `List[str]` | Columns with datetime values. |
| `id_column` | `str` | Unique identifier column. |
| `timestamp` | `str` | Timestamp column for time-series analysis. |
| `classification` | `List[Classification]` | Classification task configurations (binary or multiclass). |
| `regression` | `List[Regression]` | Regression task configurations. |
| `service_columns` | `ServiceColumns` | Special service columns like trace links. |

Title: DataDefinition Structure
```mermaid
graph LR
    A["DataDefinition"] --> B["numerical_columns"]
    A --> C["categorical_columns"] 
    A --> D["text_columns"]
    A --> E["datetime_columns"]
    A --> F["classification"]
    A --> G["regression"]
    A --> H["service_columns"]
    
    F --> I["BinaryClassification"]
    F --> J["MulticlassClassification"]
    G --> K["Regression"]
```
Sources: [src/evidently/core/datasets.py:170-218](), [src/evidently/core/datasets.py:219-279]()

### Column Types and Roles

The system defines column types through the `ColumnType` enum and assigns semantic roles via `ColumnRole`.

Title: Column Classification System
```mermaid
graph TD
    A["ColumnInfo"] --> B["ColumnType"]
    A --> C["ColumnRole"] 
    
    B --> D["Numerical"]
    B --> E["Categorical"]
    B --> F["Text"]
    B --> G["Datetime"]
    B --> H["Id"]
    
    C --> J["Target"]
    C --> K["Output"] 
    C --> L["Feature"]
    C --> M["Descriptor"]
    C --> N["UserId"]
    C --> O["ItemId"]
```
Sources: [src/evidently/core/datasets.py:45-82](), [src/evidently/legacy/core.py:23-31]()

## Automatic Column Type Inference

When a `DataDefinition` is not provided or is incomplete, Evidently automatically infers column types using the `infer_column_type` function.

Title: Column Type Inference Logic
```mermaid
graph TD
    A["Column Data"] --> B{"Data Type Check"}
    B -- "float" --> D["Numerical"]
    B -- "int" --> F{"Cardinality Check"}
    F -- "<= 10 unique" --> H["Categorical"]
    F -- "> 10 unique" --> J["Numerical"]
    B -- "string/object" --> L{"Uniqueness Check"}
    L -- "> 50% unique" --> N["Text"]
    L -- "<= 50% unique" --> P["Categorical"]
    B -- "datetime" --> R["Datetime"]
    B -- "bool/category" --> T["Categorical"]
```

The inference uses the following rules:
- **Float**: Always `Numerical`.
- **Integer**: `Categorical` if ≤10 unique values, otherwise `Numerical`. [tests/future/test_data_definition.py:23-24]()
- **String/Object**: `Text` if >50% unique values, otherwise `Categorical`.
- **Boolean/Category**: Always `Categorical`. [tests/future/test_data_definition.py:25-28]()
- **Datetime**: Always `Datetime`. [tests/future/test_data_definition.py:26-29]()

Sources: [src/evidently/core/datasets.py:651-681](), [tests/future/test_data_definition.py:17-33]()

## Dataset Creation

### Basic Dataset Creation

Datasets are typically created from pandas DataFrames. You can rely on inference or provide an explicit `DataDefinition`.

```python
from evidently import Dataset, DataDefinition

# Automatic inference
dataset = Dataset.from_pandas(df)

# Explicit definition
data_def = DataDefinition(
    numerical_columns=["age", "income"],
    categorical_columns=["gender", "city"],
    text_columns=["review_text"]
)
dataset = Dataset.from_pandas(df, data_definition=data_def)
```

### PandasDataset Implementation

The `PandasDataset` class (instantiated via `Dataset.from_pandas`) manages the lifecycle of the data, including type resolution and descriptor computation.

Title: PandasDataset Initialization Flow
```mermaid
graph TD
    A["PandasDataset.from_pandas()"] --> B{"DataDefinition provided?"}
    B -- "Yes" --> D["Use provided definition"]
    B -- "No" --> F["_generate_data_definition()"]
    F --> G["infer_column_type()"]
    G --> H["Create column lists"]
    D --> I["_collect_stats()"]
    H --> I
    I --> J["DatasetStats"]
```
Sources: [src/evidently/core/datasets.py:690-762](), [src/evidently/core/datasets.py:773-810]()

## Task-Specific Configurations

### Classification Tasks

Classification configurations map columns to specific roles like `target`, `prediction_labels`, and `prediction_probas`.

Title: Classification Configuration
```mermaid
graph LR
    A["BinaryClassification"] --> B["target: str"]
    A --> C["prediction_labels: str"]
    A --> D["prediction_probas: str"] 
    A --> E["pos_label: Label"]
    
    G["MulticlassClassification"] --> H["target: str"]
    G --> I["prediction_labels: str"]
    G --> J["prediction_probas: List[str]"]
```
Sources: [src/evidently/core/datasets.py:85-154](), [src/evidently/core/datasets.py:156-218]()

### Regression Tasks

Regression tasks require a `target` and a `prediction` column.

```python
from evidently.core.datasets import Regression

regression_def = DataDefinition(
    regression=[Regression(
        name="default",
        target="price",
        prediction="predicted_price"
    )]
)
```
Sources: [src/evidently/core/datasets.py:219-250]()

## Descriptors

Descriptors allow for the computation of additional features (e.g., text length, sentiment) directly during dataset creation.

Title: Descriptor System
```mermaid
graph TD
    A["Descriptor"] --> B["generate_data()"]
    B --> C["DatasetColumn"]
    A --> D["validate_input()"]
    A --> E["list_input_columns()"]
    A --> F["list_output_columns()"]
```
Sources: [src/evidently/core/datasets.py:308-346](), [examples/future_examples/metric_workbench.ipynb:49-57]()

## Dataset Statistics

The system automatically collects statistics for each column to optimize later metric calculations.

Title: Statistics Collection
```mermaid
graph LR
    A["DatasetStats"] --> B["row_count: int"]
    A --> C["column_count: int"] 
    A --> D["column_stats: Dict"]
    
    D --> E["ColumnStats"]
    E --> F["GeneralColumnStats"]
    E --> G["NumericalColumnStats"]
    E --> H["CategoricalColumnStats"]
```
Sources: [src/evidently/core/datasets.py:522-578](), [src/evidently/core/datasets.py:839-878]()

## Integration with Legacy System

Evidently maintains compatibility with the legacy `ColumnMapping` system. The `create_data_definition` function in `data_preprocessing.py` acts as a bridge, converting legacy mapping objects into the modern `DataDefinition` format.

Sources: [src/evidently/legacy/utils/data_preprocessing.py:152-178](), [src/evidently/legacy/pipeline/column_mapping.py]()

---

# Page: Reports

# Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/core/datasets.py](src/evidently/core/datasets.py)
- [src/evidently/core/metric_types.py](src/evidently/core/metric_types.py)
- [src/evidently/core/report.py](src/evidently/core/report.py)
- [src/evidently/metrics/column_statistics.py](src/evidently/metrics/column_statistics.py)
- [src/evidently/metrics/row_test_summary.py](src/evidently/metrics/row_test_summary.py)
- [src/evidently/presets/dataset_stats.py](src/evidently/presets/dataset_stats.py)
- [src/evidently/ui/__init__.py](src/evidently/ui/__init__.py)
- [src/evidently/ui/service/demo_projects/reviews.py](src/evidently/ui/service/demo_projects/reviews.py)
- [src/evidently/ui/workspace.py](src/evidently/ui/workspace.py)
- [tests/future/test_ui/test_workspace/test_local.py](tests/future/test_ui/test_workspace/test_local.py)
- [tests/report/test_report.py](tests/report/test_report.py)

</details>



Reports are the primary interface for computing and visualizing data quality, ML model performance, and LLM evaluation metrics in Evidently. They provide a comprehensive framework for analyzing datasets through configurable metrics and presets, with support for multiple output formats including interactive HTML, JSON, and Python dictionaries.

## Overview

Reports in Evidently serve as containers for executing collections of metrics against datasets. They support both single-dataset analysis and comparative analysis between current and reference datasets. The report system is built around a modular architecture that separates metric definitions, execution engines, and output rendering.

**Core Report Architecture**

```mermaid
graph TD
    subgraph "Code Entity Space"
        Report["evidently.core.report.Report"]
        Metric["evidently.core.metric_types.Metric"]
        Context["evidently.core.report.Context"]
        Snapshot["evidently.core.report.Snapshot"]
        Dataset["evidently.core.datasets.Dataset"]
    end

    Report -->|contains| Metric
    Report -->|creates| Context
    Context -->|manages| Dataset
    Context -->|executes| Metric
    Report -->|produces| Snapshot
    
    Snapshot -->|serializes to| ReportModel["evidently.core.serialization.ReportModel"]
```

Sources: [src/evidently/core/report.py:123-146](), [src/evidently/core/report.py:347-360](), [src/evidently/core/metric_types.py:20-24]()

## Report lifecycle: Report.run()

The `Report.run()` method initiates the evaluation lifecycle. It transforms raw data into structured `Dataset` objects, initializes an execution `Context`, and orchestrates the calculation of all included metrics.

**The Report.run() Lifecycle**

```mermaid
sequenceDiagram
    participant User
    participant Report
    participant Context
    participant Metric
    participant Calculation as MetricCalculation

    User->>Report: run(current, reference)
    Report->>Report: init_dataset() (creates Dataset objects)
    Report->>Context: __init__(self)
    Report->>Context: init_dataset(current, reference)
    
    loop for each MetricOrContainer
        Report->>Context: calculate_metric(metric)
        Context->>Metric: get_calculation()
        Context->>Calculation: calculate(context, current, reference)
        Calculation-->>Context: return MetricResult
        Context->>Context: cache result (by fingerprint)
    end
    
    Report-->>User: return Snapshot
```

1.  **Data Ingestion**: Input data (pandas DataFrames) is converted into `Dataset` objects. This process incorporates `DataDefinition` and `ColumnMapping` [src/evidently/core/report.py:445-460]().
2.  **Context Initialization**: A `Context` object is created to track the state of the run, providing a shared environment for metrics to access data and other metric results [src/evidently/core/report.py:147-162]().
3.  **Metric Calculation**: The report iterates through its metrics. For each, it requests a `MetricCalculation` class, which performs the actual computation [src/evidently/core/report.py:191-210]().
4.  **Result Caching**: Results are stored in the `Context` using a fingerprint-based cache, ensuring that identical metrics are not recalculated [src/evidently/core/report.py:215-225]().

Sources: [src/evidently/core/report.py:191-230](), [src/evidently/core/report.py:440-470](), [src/evidently/core/metric_types.py:228-245]()

## Context and Metric Result Caching

The `Context` class is the central hub for data and state during a report run. It handles dependency resolution between metrics and ensures efficient execution through result caching.

-   **Data Access**: Metrics access column data via `Context.column(name)`, which returns a `ContextColumnData` wrapper [src/evidently/core/report.py:180-189]().
-   **Dependency Management**: Metrics can depend on other metrics. The `Context` resolves these by checking the cache or triggering calculation for the dependency [src/evidently/core/report.py:191-205]().
-   **Fingerprinting**: Caching is based on the `Fingerprint` of a metric, which is a unique hash of the metric's class and its configuration parameters [src/evidently/core/report.py:215-220]().

Sources: [src/evidently/core/report.py:60-103](), [src/evidently/core/report.py:123-146](), [src/evidently/pydantic_utils.py:49-51]()

## Snapshots and Output Formats

A `Snapshot` is the immutable result of a `Report.run()`. It contains the computed `MetricResult` objects, metadata (timestamp, tags), and visualization widgets.

### Output Formats

| Format | Description | Implementation |
| :--- | :--- | :--- |
| **HTML** | Interactive dashboard with Plotly charts. | `Report.save_html()` or `Report.show()` |
| **JSON** | Machine-readable representation of metric results. | `Report.json()` |
| **Python Dict** | Native Python dictionary for programmatic access. | `Report.as_dict()` |
| **Snapshot Model** | Pydantic-based model for serialization and storage. | `Snapshot.model()` [src/evidently/core/report.py:347-360]() |

### Snapshot Components

```mermaid
classDiagram
    class Snapshot {
        +Report report
        +datetime timestamp
        +dict metadata
        +list tags
        +as_dict()
        +json()
        +save_html()
    }
    class ReportModel {
        +list metrics
        +list widgets
        +dict metadata
    }
    Snapshot --> ReportModel : model()
```

Sources: [src/evidently/core/report.py:317-345](), [src/evidently/core/serialization.py:27-35](), [tests/report/test_report.py:41-62]()

## Metric Containers and Presets

Reports often use `MetricContainer` or `Presets` to group related metrics. 

-   **MetricContainer**: A class that can dynamically generate a list of metrics based on the data context (e.g., column types). Examples include `ValueStats` [src/evidently/presets/dataset_stats.py:52-59]() and `RowTestSummary` [src/evidently/metrics/row_test_summary.py:20-23]().
-   **Lifecycle in Report**: During `Report.run()`, containers are expanded into their constituent metrics via `generate_metrics(context)` [src/evidently/presets/dataset_stats.py:135-150]().

Sources: [src/evidently/core/container.py:14-25](), [src/evidently/presets/dataset_stats.py:135-155](), [src/evidently/metrics/row_test_summary.py:24-26]()

## Workspace Integration

Snapshots can be persisted in a `Workspace` for long-term monitoring and comparison in the Evidently UI.

-   **Local Workspace**: Stores snapshots as files in a local directory [src/evidently/ui/workspace.py:53-54]().
-   **Remote/Cloud Workspace**: Sends snapshots to an Evidently service or Cloud via API [src/evidently/ui/workspace.py:36-39]().

```python
from evidently.ui.workspace import Workspace
from evidently.core.report import Report

# Create a report and run it
report = Report(metrics=[...])
snapshot = report.run(current_data, reference_data)

# Save to workspace
ws = Workspace.create("my_workspace")
project = ws.create_project("My Project")
ws.add_run(project.id, snapshot)
```

Sources: [src/evidently/ui/workspace.py:146-162](), [src/evidently/ui/workspace.py:24-35](), [tests/future/test_ui/test_workspace/test_local.py:68-72]()

---

# Page: Test Suites

# Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/core/registries/bound_tests.py](src/evidently/core/registries/bound_tests.py)
- [src/evidently/core/tests.py](src/evidently/core/tests.py)
- [src/evidently/legacy/metrics/recsys/base_top_k.py](src/evidently/legacy/metrics/recsys/base_top_k.py)
- [src/evidently/tests/aliases.py](src/evidently/tests/aliases.py)
- [src/evidently/tests/numerical_tests.py](src/evidently/tests/numerical_tests.py)
- [tests/future/test_dataframe_test_config.py](tests/future/test_dataframe_test_config.py)
- [tests/future/tests/__init__.py](tests/future/tests/__init__.py)
- [tests/future/tests/test_generic_tests_creation.py](tests/future/tests/test_generic_tests_creation.py)
- [tests/test_suite/test_test_suite.py](tests/test_suite/test_test_suite.py)
- [tests/tests/test_classification_performance_tests.py](tests/tests/test_classification_performance_tests.py)
- [tests/tests/test_data_drift_tests.py](tests/tests/test_data_drift_tests.py)
- [tests/tests/test_data_integrity_tests.py](tests/tests/test_data_integrity_tests.py)
- [tests/tests/test_data_quality_tests.py](tests/tests/test_data_quality_tests.py)

</details>



Test Suites provide pass/fail validation capabilities for ML and LLM systems, enabling regression testing, CI/CD checks, and data validation. They transform any Report into a structured testing framework by adding explicit conditions and thresholds. For information about generating exploratory analysis and metrics, see [Reports](#3.2). For details about monitoring and dashboard functionality, see [Monitoring Dashboard](#5.1).

## Core Architecture

Test Suites are built on top of Evidently's metrics system but add explicit pass/fail conditions to enable automated validation. The system supports both individual tests and composite test suites with comprehensive result reporting.

### Test Suite Components

```mermaid
graph TB
    subgraph "Test Suite Structure"
        [TestSuite] --> B["List of Test Objects"]
        B --> [TestColumnValueMin]
        B --> [TestAccuracyScore]
        B --> [TestNumberOfColumns]
        B --> F["...other tests"]
    end
    
    subgraph "Test Execution"
        [TestSuite.run] --> H["current_data"]
        [TestSuite.run] --> I["reference_data"]  
        [TestSuite.run] --> J["column_mapping"]
        H --> K["Test Evaluation"]
        I --> K
        J --> K
    end
    
    subgraph "Test Results"
        K --> [MetricTestResult]
        [MetricTestResult] --> M["status: SUCCESS/FAIL/WARNING/ERROR"]
        [MetricTestResult] --> N["description"]
        [MetricTestResult] --> O["parameters"]
        [MetricTestResult] --> P["group"]
    end
    
    subgraph "Output Formats"
        [MetricTestResult] --> Q["JSON export"]
        [MetricTestResult] --> R["HTML display"]
        [MetricTestResult] --> S["Python dict"]
        [MetricTestResult] --> T["Boolean evaluation"]
    end
```

**Test Suite Architecture**
Sources: [tests/test_suite/test_test_suite.py:104-105](), [tests/tests/test_data_quality_tests.py:91-96](), [src/evidently/core/metric_types.py:12](), [src/evidently/core/metric_types.py:302-315]()

### Test Condition System

The framework uses a unified interface to handle thresholds. A `ThresholdType` can be a raw numeric value, an `ApproxValue` for fuzzy matching, or a `Reference` object for relative comparisons against a baseline dataset.

```mermaid
graph LR
    subgraph "Condition Types"
        [eq]
        [not_eq]
        [gt]
        [gte]
        [lt]
        [lte]
    end
    
    subgraph "Condition Application"
        [GenericTest] --> [MetricTest]
        [GenericTest] --> [DescriptorTest]
        [MetricTest] --> [BoundTest]
        [BoundTest] --> [MetricTestResult]
    end
    
    subgraph "Threshold Resolution"
        [ThresholdType] --> [ApproxValue]
        [ThresholdType] --> [Reference]
        [Reference] --> [Relative/Absolute]
    end
    
    [eq] --> [GenericTest]
    [gt] --> [GenericTest]
    [lt] --> [GenericTest]
```

**Test Condition Framework**
Sources: [src/evidently/core/tests.py:37-41](), [src/evidently/tests/aliases.py:54-220](), [src/evidently/core/tests.py:21-32](), [src/evidently/core/tests.py:56-70]()

## Test Status Levels

Tests in Evidently result in one of four statuses defined in `TestStatus`:
*   **SUCCESS**: The metric value satisfies the defined condition [src/evidently/core/metric_types.py:13]().
*   **FAIL**: The metric value violates the condition [src/evidently/core/metric_types.py:14]().
*   **WARNING**: Used for non-critical failures that should be flagged but not necessarily break a pipeline [src/evidently/core/metric_types.py:15]().
*   **ERROR**: Execution failed due to code exceptions or missing data [src/evidently/core/metric_types.py:16]().

Sources: [src/evidently/core/metric_types.py:12-16](), [tests/tests/test_data_quality_tests.py:117]()

## BoundTest Mechanics

A `BoundTest` is a test instance specifically linked to a metric calculation result. The `GenericTest` class acts as a factory that binds conditions to specific data slots (e.g., single values, counts, or dataframe columns).

| Binding Method | Purpose | Code Entity |
| :--- | :--- | :--- |
| `bind_single` | Bind to a single-value metric result | `GenericTest.bind_single` |
| `bind_count` | Bind to a count or share result | `GenericTest.bind_count` |
| `bind_by_label` | Bind to a specific label in multi-class results | `GenericTest.bind_by_label` |
| `bind_dataframe` | Bind to a specific column in a dataframe result | `GenericTest.bind_dataframe` |

Sources: [src/evidently/core/tests.py:97-168](), [src/evidently/core/registries/bound_tests.py:6-13]()

## Test Categories

### Data Quality and Integrity
Data quality tests validate statistical properties (min, max, mean, quantiles), while integrity tests focus on structural completeness (missing values, duplicated rows, column types).

Sources: [tests/tests/test_data_quality_tests.py:9-31](), [tests/tests/test_data_integrity_tests.py:10-30]()

### Performance and Drift
Performance tests cover classification (Accuracy, F1, Precision, Recall) and regression (MAE, RMSE, R2). Drift tests detect distribution shifts using statistical methods like Chi-square or Z-tests.

Sources: [tests/tests/test_classification_performance_tests.py:8-20](), [tests/tests/test_data_drift_tests.py:7-9]()

## Zero-Setup Testing with Reference Data

Evidently supports "zero-setup" testing where thresholds are automatically derived from a `reference_data` dataset. If a test is initialized without explicit thresholds, it uses the `Reference` logic to compare the `current_data` against the baseline.

```python
# Example of reference-based testing
from evidently.legacy.test_suite import TestSuite
from evidently.legacy.tests import TestColumnValueMean

# Threshold is automatically inferred from reference_data
suite = TestSuite(tests=[TestColumnValueMean(column_name="target")])
suite.run(current_data=curr, reference_data=ref)
```

The `ComparisonTest.get_threshold` method handles this resolution, raising a `ValueError` if a `Reference` threshold is requested but no reference dataset is provided.

Sources: [src/evidently/core/tests.py:21-32](), [src/evidently/tests/numerical_tests.py:51-57](), [tests/tests/test_data_quality_tests.py:128-132]()

## CI/CD Integration

Test Suites are designed for automation. The `TestSuite` object implements a boolean evaluation: it returns `True` only if all tests pass.

```mermaid
graph LR
    [CI/CD Runner] --> [TestSuite.run]
    [TestSuite.run] --> [Boolean Check]
    [Boolean Check] -- "False" --> [Pipeline Fail]
    [Boolean Check] -- "True" --> [Pipeline Pass]
    [TestSuite.run] --> [JSON Export]
    [JSON Export] --> [Artifact Storage]
```

The `TestSuite.json()` method produces a structured report containing a `summary` section with `all_passed`, `total_tests`, and `success_tests` counts, suitable for parsing by deployment scripts.

Sources: [tests/test_suite/test_test_suite.py:170-184](), [tests/tests/test_data_quality_tests.py:96](), [tests/tests/test_classification_performance_tests.py:50-59]()

---

# Page: Metrics and Presets

# Metrics and Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cookbook/recsys_metrics.ipynb](examples/cookbook/recsys_metrics.ipynb)
- [src/evidently/core/metric_types.py](src/evidently/core/metric_types.py)
- [src/evidently/core/registries/metrics.py](src/evidently/core/registries/metrics.py)
- [src/evidently/core/registries/presets.py](src/evidently/core/registries/presets.py)
- [src/evidently/legacy/metrics/regression_performance/utils.py](src/evidently/legacy/metrics/regression_performance/utils.py)
- [src/evidently/legacy/metrics/utils.py](src/evidently/legacy/metrics/utils.py)
- [src/evidently/legacy/ui/workspace/base.py](src/evidently/legacy/ui/workspace/base.py)
- [src/evidently/metrics/__init__.py](src/evidently/metrics/__init__.py)
- [src/evidently/metrics/_legacy.py](src/evidently/metrics/_legacy.py)
- [src/evidently/metrics/classification.py](src/evidently/metrics/classification.py)
- [src/evidently/metrics/column_statistics.py](src/evidently/metrics/column_statistics.py)
- [src/evidently/metrics/recsys.py](src/evidently/metrics/recsys.py)
- [src/evidently/metrics/regression.py](src/evidently/metrics/regression.py)
- [src/evidently/metrics/row_test_summary.py](src/evidently/metrics/row_test_summary.py)
- [src/evidently/presets/__init__.py](src/evidently/presets/__init__.py)
- [src/evidently/presets/classification.py](src/evidently/presets/classification.py)
- [src/evidently/presets/dataset_stats.py](src/evidently/presets/dataset_stats.py)
- [src/evidently/presets/drift.py](src/evidently/presets/drift.py)
- [src/evidently/presets/recsys.py](src/evidently/presets/recsys.py)
- [src/evidently/presets/regression.py](src/evidently/presets/regression.py)
- [tests/future/metrics/all_metrics_tests.py](tests/future/metrics/all_metrics_tests.py)
- [tests/future/metrics/test_test_fields.py](tests/future/metrics/test_test_fields.py)
- [tests/future/presets/__init__.py](tests/future/presets/__init__.py)
- [tests/future/presets/regression.py](tests/future/presets/regression.py)
- [tests/future/presets/test_serialization.py](tests/future/presets/test_serialization.py)
- [tests/future/presets/test_test_fields.py](tests/future/presets/test_test_fields.py)
- [tests/metrics/regression_performance/test_utils.py](tests/metrics/regression_performance/test_utils.py)

</details>



This page covers Evidently's metrics system and presets - the core analytical components that evaluate data quality, model performance, and data drift. Metrics provide specific calculations (like accuracy or missing values count), while presets group related metrics for common use cases. For information about statistical tests that can be applied to metrics, see [Statistical Tests](#3.5). For details on creating custom metrics, see [Creating Custom Metrics and Tests](#9.1).

## Metrics System Overview

Evidently's metrics system provides a comprehensive set of analytical tools organized into categories based on ML tasks and data analysis needs. Metrics can be used individually in a `Report` or grouped into `Preset` objects [src/evidently/metrics/__init__.py:1-28]().

### Metric Execution Flow

The system separates the metric definition from its calculation logic using a `Metric` / `MetricCalculation` pattern.

Title: Metric Execution and Result Flow
```mermaid
graph TB
    subgraph "Metric Definition Space"
        MA["Metric (Base Class)"]
        SV["SingleValueMetric"]
        CM["ColumnMetric"]
        DM["DataframeMetric"]
    end
    
    subgraph "Calculation Space"
        MC["MetricCalculation (Base)"]
        SVC["SingleValueCalculation"]
        LMC["LegacyMetricCalculation"]
    end
    
    subgraph "Result Space"
        MR["MetricResult (Polymorphic)"]
        SVV["SingleValue"]
        DFV["DataframeValue"]
        BLV["ByLabelValue"]
    end
    
    MA -- "defines" --> MC
    SV -- "inherits" --> MA
    CM -- "inherits" --> MA
    DM -- "inherits" --> MA
    
    MC -- "produces" --> MR
    SVC -- "produces" --> SVV
    LMC -- "bridges legacy" --> MR
    
    MR -- "subtypes" --> SVV
    MR -- "subtypes" --> DFV
    MR -- "subtypes" --> BLV
```
Sources: [src/evidently/core/metric_types.py:165-224](), [src/evidently/core/metric_types.py:348-400](), [src/evidently/metrics/column_statistics.py:93-129]()

## Classification Metrics

Classification metrics evaluate the performance of classification models, supporting binary and multiclass tasks [src/evidently/metrics/__init__.py:30-53]().

### Core Classification Metrics

| Metric | Class | Purpose |
|--------|-------|---------|
| Accuracy | `Accuracy` | Overall prediction accuracy |
| Precision | `Precision` | Positive prediction precision |
| Recall | `Recall` | True positive rate |
| F1 Score | `F1Score` | Harmonic mean of precision and recall |
| ROC AUC | `RocAuc` | Area under ROC curve |
| Log Loss | `LogLoss` | Logarithmic loss |

### Per-Label and Confusion Matrix Metrics

| Metric | Class | Purpose |
|--------|-------|---------|
| F1 By Label | `F1ByLabel` | F1 score for each class |
| Precision By Label | `PrecisionByLabel` | Precision for each class |
| Recall By Label | `RecallByLabel` | Recall for each class |
| ROC AUC By Label | `RocAucByLabel` | ROC AUC for each class |
| True Positive Rate | `TPR` | Sensitivity |
| True Negative Rate | `TNR` | Specificity |
| False Positive Rate | `FPR` | Type I error rate |
| False Negative Rate | `FNR` | Type II error rate |

Sources: [src/evidently/metrics/__init__.py:30-53](), [src/evidently/core/registries/metrics.py:12-39]()

## Regression Metrics

Regression metrics evaluate continuous prediction tasks, measuring prediction errors and model fit quality [src/evidently/metrics/__init__.py:102-110]().

### Core Regression Metrics

| Metric | Class | Purpose |
|--------|-------|---------|
| Mean Error | `MeanError` | Average prediction error (prediction - target) [src/evidently/metrics/regression.py:131-137]() |
| Mean Absolute Error | `MAE` | Average absolute error |
| Mean Absolute Percentage Error | `MAPE` | Percentage-based error |
| Root Mean Square Error | `RMSE` | Root mean squared error |
| R² Score | `R2Score` | Coefficient of determination |
| Absolute Max Error | `AbsMaxError` | Maximum absolute error |

Regression metrics often inherit from `LegacyRegressionMeanStdMetric` or `LegacyRegressionSingleValueMetric` to leverage existing calculation logic while providing modern result types like `MeanStdValue` [src/evidently/metrics/regression.py:79-130]().

Sources: [src/evidently/metrics/__init__.py:102-110](), [src/evidently/metrics/regression.py:131-180]()

## Column Statistics Metrics

Column statistics metrics analyze individual columns for data quality, distribution properties, and drift detection [src/evidently/metrics/column_statistics.py:1-202]().

### Numerical and Categorical Metrics

| Metric | Class | Purpose |
|--------|-------|---------|
| Min Value | `MinValue` | Smallest value in a numerical column [src/evidently/metrics/column_statistics.py:130-138]() |
| Max Value | `MaxValue` | Largest value in a numerical column [src/evidently/metrics/column_statistics.py:168-176]() |
| Mean Value | `MeanValue` | Arithmetic mean of values [src/evidently/metrics/column_statistics.py:149-157]() |
| Category Count | `CategoryCount` | Count of specific categories |
| Unique Value Count | `UniqueValueCount` | Number of unique values |
| Missing Value Count | `MissingValueCount` | Count of missing values |

### Range and Drift Metrics

| Metric | Class | Purpose |
|--------|-------|---------|
| In Range Value Count | `InRangeValueCount` | Values within [left, right] range |
| Out Range Value Count | `OutRangeValueCount` | Values outside specified range |
| Value Drift | `ValueDrift` | Statistical drift detection for a column |
| Drifted Columns Count | `DriftedColumnsCount` | Total number of drifted columns in dataset |

Sources: [src/evidently/metrics/__init__.py:54-69](), [src/evidently/metrics/column_statistics.py:130-186]()

## Dataset Statistics Metrics

Dataset-level metrics provide overall data quality and structure information [src/evidently/metrics/__init__.py:74-83]().

| Metric | Class | Purpose |
|--------|-------|---------|
| Row Count | `RowCount` | Total number of rows |
| Column Count | `ColumnCount` | Total number of columns |
| Duplicated Row Count | `DuplicatedRowCount` | Number of identical rows |
| Dataset Missing Value Count | `DatasetMissingValueCount` | Total missing values across all columns |
| Empty Rows Count | `EmptyRowsCount` | Rows where all values are missing |
| Constant Columns Count | `ConstantColumnsCount` | Columns with only one unique value |

Sources: [src/evidently/metrics/__init__.py:74-83](), [src/evidently/core/registries/metrics.py:56-65]()

## Presets System

Presets are `MetricContainer` objects that group related metrics. They use a `generate_metrics` method to dynamically create a list of metrics based on the data context [src/evidently/presets/dataset_stats.py:52-154]().

Title: Preset to Metric Resolution
```mermaid
graph LR
    subgraph "Preset Logic"
        P["MetricContainer (Preset)"]
        GM["generate_metrics(context)"]
    end
    
    subgraph "Context"
        C["Context"]
        DD["DataDefinition"]
    end
    
    subgraph "Generated Metrics"
        M1["Metric A"]
        M2["Metric B"]
        M3["Metric C"]
    end
    
    P -- "calls" --> GM
    GM -- "reads" --> C
    C -- "contains" --> DD
    GM -- "returns list" --> M1
    GM -- "returns list" --> M2
    GM -- "returns list" --> M3
```

### Key Presets

- **DataSummaryPreset**: Provides a high-level summary of dataset quality and statistics [src/evidently/presets/__init__.py]().
- **DataDriftPreset**: Automatically detects drift for all features using statistical tests [src/evidently/presets/drift.py]().
- **ValueStats**: A small preset providing descriptive statistics for a single column (min, max, mean, std, quantiles) [src/evidently/presets/dataset_stats.py:52-59]().
- **ClassificationQuality**: Comprehensive evaluation for classification models [src/evidently/presets/classification.py]().
- **RegressionQuality**: Complete evaluation for regression models [src/evidently/presets/regression.py]().

Sources: [src/evidently/presets/dataset_stats.py:52-154](), [src/evidently/core/container.py:13-16]()

## Metric Result Types

Evidently uses specific types for metric results to ensure consistency and enable automated value extraction [src/evidently/core/metric_types.py:165-171]().

| Result Type | Class | Description |
|-------------|-------|-------------|
| **Single Value** | `SingleValue` | A single numeric or string result [src/evidently/core/metric_types.py:348-352](). |
| **By Label Value** | `ByLabelValue` | A dictionary-like result mapping labels to values [src/evidently/core/metric_types.py:378-382](). |
| **Dataframe Value** | `DataframeValue` | A result containing a pandas DataFrame [src/evidently/core/metric_types.py:364-368](). |
| **Mean Std Value** | `MeanStdValue` | Contains both a mean and a standard deviation [src/evidently/core/metric_types.py:401-405](). |
| **Count Value** | `CountValue` | Contains both a raw count and a share (percentage) [src/evidently/core/metric_types.py:428-432](). |

### Value Extraction

The `MetricValueLocation` class allows extracting specific sub-values from complex results (e.g., getting the "share" from a `CountValue` or a specific label's value from `ByLabelValue`) [src/evidently/core/metric_types.py:77-164]().

Sources: [src/evidently/core/metric_types.py:77-164](), [src/evidently/core/metric_types.py:348-440]()

## Recommendation System Metrics

Specialized metrics for ranking and recommendation tasks. These typically work with a `ranking_name` to identify the specific task in the `DataDefinition` [src/evidently/metrics/recsys.py:78-83]().

| Metric | Class | Purpose |
|--------|-------|---------|
| **NDCG** | `NDCG` | Normalized Discounted Cumulative Gain at K [src/evidently/metrics/recsys.py:140-152](). |
| **MAP** | `MAP` | Mean Average Precision at K [src/evidently/metrics/recsys.py:186-198](). |
| **MRR** | `MRR` | Mean Reciprocal Rank at K [src/evidently/metrics/recsys.py:164-175](). |
| **Hit Rate** | `HitRate` | Hit rate at K. |
| **Precision@K** | `PrecisionTopK` | Precision for top K recommendations. |
| **Recall@K** | `RecallTopK` | Recall for top K recommendations. |

Sources: [src/evidently/metrics/recsys.py:140-198](), [src/evidently/metrics/__init__.py:86-101]()

---

# Page: Statistical Tests

# Statistical Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/legacy/calculations/data_drift.py](src/evidently/legacy/calculations/data_drift.py)
- [src/evidently/legacy/calculations/stattests/mmd_stattest.py](src/evidently/legacy/calculations/stattests/mmd_stattest.py)
- [src/evidently/legacy/metrics/data_drift/embedding_drift_methods.py](src/evidently/legacy/metrics/data_drift/embedding_drift_methods.py)
- [src/evidently/legacy/options/data_drift.py](src/evidently/legacy/options/data_drift.py)
- [src/evidently/metrics/embeddings.py](src/evidently/metrics/embeddings.py)
- [tests/calculations/test_data_drift.py](tests/calculations/test_data_drift.py)
- [tests/metrics/data_drift/test_column_drift_metric.py](tests/metrics/data_drift/test_column_drift_metric.py)
- [tests/metrics/data_drift/test_data_drift_table.py](tests/metrics/data_drift/test_data_drift_table.py)
- [tests/metrics/data_drift/test_dataset_drift_metric.py](tests/metrics/data_drift/test_dataset_drift_metric.py)
- [tests/stattests/test_stattests.py](tests/stattests/test_stattests.py)

</details>



Statistical tests in Evidently provide the mathematical foundation for data drift detection and distribution comparison. These tests compare reference datasets against current datasets to determine if statistically significant changes have occurred, enabling automated monitoring of ML model inputs and outputs.

## Overview

Statistical tests form a core component of Evidently's drift detection capabilities. Each test implements a specific statistical method to compare two datasets and determine whether they come from the same underlying distribution. The framework provides a wide variety of statistical tests optimized for different data types (Numerical, Categorical, Text) and use cases.

## Test Architecture

The selection and execution of statistical tests follow a structured logic that combines user configuration with automatic feature type detection.

### Selection and Execution Flow

```mermaid
graph TD
    subgraph "Input Layer"
        REF["Reference pd.Series"]
        CUR["Current pd.Series"]
        MAP["ColumnMapping / ColumnType"]
    end

    subgraph "Logic Layer"
        OPTS["DataDriftOptions"]
        RESOLVE["resolve_stattest_threshold()"]
        GET["get_stattest()"]
    end

    subgraph "Implementation Layer"
        ST_REG["StatTest Registry"]
        ST_IMPL["_stattest_func()"]
    end

    subgraph "Output"
        RES["(drift_score, drift_detected)"]
    end

    REF --> GET
    CUR --> GET
    MAP --> GET
    OPTS --> RESOLVE
    RESOLVE --> GET
    GET --> ST_REG
    ST_REG --> ST_IMPL
    ST_IMPL --> RES

    style ST_IMPL fill:#f9f9f9
    style RES fill:#e6ffe6
```

Sources: [src/evidently/legacy/calculations/data_drift.py:123-174](), [src/evidently/legacy/options/data_drift.py:89-103](), [src/evidently/legacy/calculations/stattests/registry.py:1-40]()

## Available Statistical Tests

The framework provides specialized implementations registered in the `StatTest` registry.

### Numerical Data Tests

| Test Name | Function / Implementation | Use Case |
|-----------|---------------------------|----------|
| `anderson` | `anderson_darling_test` | Non-parametric test for distribution comparison [src/evidently/legacy/calculations/stattests/anderson_darling_stattest.py:1-40]() |
| `cramer_von_mises` | `cramer_von_mises` | Two-sample test for distribution similarity [tests/stattests/test_stattests.py:10-10]() |
| `empirical_mmd` | `_mmd_stattest` | Maximum Mean Discrepancy using RBF kernels [src/evidently/legacy/calculations/stattests/mmd_stattest.py:121-152]() |
| `t_test` | `t_test` | Parametric comparison of means [tests/stattests/test_stattests.py:19-19]() |
| `mannw` | `mann_whitney_u_stat_test` | Rank-based non-parametric comparison [tests/stattests/test_stattests.py:16-16]() |

### Categorical Data Tests

| Test Name | Function / Implementation | Use Case |
|-----------|---------------------------|----------|
| `chisquare` | `chi_stat_test` | Frequency comparison for categorical distributions [tests/stattests/test_stattests.py:9-9]() |
| `fisher_exact` | `fisher_exact_test` | Exact test for 2x2 contingency tables [tests/stattests/test_stattests.py:13-13]() |
| `g_test` | `g_test` | Log-likelihood ratio test for frequencies [tests/stattests/test_stattests.py:14-14]() |
| `z` | `z_stat_test` | Z-test for comparing proportions [tests/stattests/test_stattests.py:7-7]() |

### Distance and Information Metrics

| Test Name | Function / Implementation | Use Case |
|-----------|---------------------------|----------|
| `hellinger` | `hellinger_stat_test` | Hellinger distance between distributions [tests/stattests/test_stattests.py:15-15]() |
| `psi` | `psi_stat_test` | Population Stability Index (PSI) [tests/metrics/data_drift/test_column_drift_metric.py:9-9]() |
| `tvd` | `tvd_test` | Total Variation Distance [tests/stattests/test_stattests.py:20-20]() |

Sources: [tests/stattests/test_stattests.py:7-20](), [src/evidently/legacy/calculations/stattests/mmd_stattest.py:145-152]()

## Test Configuration

Statistical tests are configured via `DataDriftOptions`. This class allows setting thresholds and specific tests at various levels of granularity.

### Configuration Parameters

- `all_features_stattest`: Global override for all features [src/evidently/legacy/options/data_drift.py:53-53]().
- `num_features_stattest` / `cat_features_stattest`: Type-specific overrides [src/evidently/legacy/options/data_drift.py:54-55]().
- `per_feature_stattest`: Dictionary mapping feature names to specific tests [src/evidently/legacy/options/data_drift.py:57-57]().
- `threshold`: Level of significance (e.g., 0.05). If not set, `confidence` is used as `1 - confidence` [src/evidently/legacy/options/data_drift.py:114-115]().

### Threshold Resolution Logic

The `get_threshold` method resolves the appropriate value by checking overrides in order: per-feature, per-type, then global defaults [src/evidently/legacy/options/data_drift.py:105-123]().

Sources: [src/evidently/legacy/options/data_drift.py:45-70]()

## Embedding Drift Methods

For high-dimensional data like embeddings, Evidently provides specialized `DriftMethod` implementations that reduce dimensions or use distance-based heuristics.

```mermaid
graph LR
    subgraph "Embedding Methods"
        DIST["DistanceDriftMethod"]
        MODEL["ModelDriftMethod"]
        MMD["MMDDriftMethod"]
    end

    subgraph "Techniques"
        PCA["PCA Reduction"]
        BOOT["Bootstrap Resampling"]
        CLF["SGDClassifier (ROC AUC)"]
    end

    DIST --> PCA
    DIST --> BOOT
    MODEL --> CLF
    MODEL --> PCA
```

### Key Methods
- **Distance-based**: Calculates distances (Euclidean, Cosine, etc.) between centroids of reference and current embeddings [src/evidently/legacy/metrics/data_drift/embedding_drift_methods.py:63-72]().
- **Model-based**: Trains an `SGDClassifier` to distinguish between reference and current data. Drift is detected if the ROC AUC exceeds a threshold (default 0.55) [src/evidently/legacy/metrics/data_drift/embedding_drift_methods.py:131-158]().
- **Bootstrap**: Many methods support `bootstrap=True`, which calculates a distribution of the metric on the reference data to determine the threshold dynamically [src/evidently/legacy/metrics/data_drift/embedding_drift_methods.py:73-89]().

Sources: [src/evidently/legacy/metrics/data_drift/embedding_drift_methods.py:49-158](), [src/evidently/metrics/embeddings.py:21-57]()

## Implementation Details

### Data Cleaning
Before a statistical test is executed, the `get_one_column_drift` function performs data validation:
1. Columns must exist in both datasets [src/evidently/legacy/calculations/data_drift.py:114-118]().
2. Infinite values are replaced with `NaN`, and all `NaN`s are dropped [src/evidently/legacy/calculations/data_drift.py:140-149]().
3. If the resulting column is empty, a `ValueError` is raised [src/evidently/legacy/calculations/data_drift.py:152-153]().

### Result Object
Tests return a `ColumnDataDriftMetrics` object containing:
- `drift_score`: The raw p-value or distance metric [src/evidently/legacy/calculations/data_drift.py:70-70]().
- `drift_detected`: Boolean flag based on the threshold [src/evidently/legacy/calculations/data_drift.py:71-71]().
- `stattest_name`: Display name of the test used [src/evidently/legacy/calculations/data_drift.py:68-68]().

Sources: [src/evidently/legacy/calculations/data_drift.py:56-79](), [src/evidently/legacy/calculations/data_drift.py:114-174]()

---

# Page: LLM Evaluation

# LLM Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/descriptors/__init__.py](src/evidently/descriptors/__init__.py)
- [src/evidently/descriptors/_context_relevance.py](src/evidently/descriptors/_context_relevance.py)
- [src/evidently/descriptors/_custom_descriptors.py](src/evidently/descriptors/_custom_descriptors.py)
- [src/evidently/descriptors/_text_length.py](src/evidently/descriptors/_text_length.py)
- [src/evidently/descriptors/generated_descriptors.py](src/evidently/descriptors/generated_descriptors.py)
- [src/evidently/descriptors/llm_judges.py](src/evidently/descriptors/llm_judges.py)
- [src/evidently/descriptors/text_match.py](src/evidently/descriptors/text_match.py)
- [src/evidently/generators/__init__.py](src/evidently/generators/__init__.py)
- [src/evidently/guardrails/__init__.py](src/evidently/guardrails/__init__.py)
- [src/evidently/legacy/_registry.py](src/evidently/legacy/_registry.py)
- [src/evidently/legacy/features/llm_judge.py](src/evidently/legacy/features/llm_judge.py)
- [src/evidently/legacy/utils/llm/__init__.py](src/evidently/legacy/utils/llm/__init__.py)
- [src/evidently/legacy/utils/llm/base.py](src/evidently/legacy/utils/llm/base.py)
- [src/evidently/legacy/utils/llm/errors.py](src/evidently/legacy/utils/llm/errors.py)
- [src/evidently/legacy/utils/llm/prompts.py](src/evidently/legacy/utils/llm/prompts.py)
- [src/evidently/llm/models.py](src/evidently/llm/models.py)
- [src/evidently/llm/templates.py](src/evidently/llm/templates.py)
- [src/evidently/tests/__init__.py](src/evidently/tests/__init__.py)

</details>



This document describes Evidently's capabilities for evaluating Large Language Model (LLM) outputs using specialized LLM-as-a-judge techniques and LLM-specific metrics. Evidently provides a comprehensive framework for assessing LLM-generated text across dimensions like content quality, safety, factual correctness, and context alignment.

## Overview of LLM Evaluation in Evidently

Evidently's LLM evaluation system enables automated assessment of LLM outputs through specialized evaluation techniques:

1.  **LLM-as-Judge**: Using `LLMEval` and `LLMJudge` classes to leverage external LLMs for evaluation [src/evidently/descriptors/llm_judges.py:119-146]().
2.  **Pre-built LLM Evaluators**: Specialized descriptors like `ToxicityLLMEval`, `BiasLLMEval`, and `FaithfulnessLLMEval` [src/evidently/descriptors/generated_descriptors.py:444-720]().
3.  **Context-aware Evaluation**: Classes like `ContextRelevance` and `ContextQualityLLMEval` for RAG and context-based tasks [src/evidently/descriptors/_context_relevance.py:1-116]().
4.  **Configurable Providers**: Support for OpenAI, Anthropic, and other LLM providers via `LLMWrapper` [src/evidently/descriptors/llm_judges.py:64-68]().

The system integrates with Evidently's `Dataset`, `Report`, and `Test Suite` frameworks through the descriptor pattern.

Sources: [src/evidently/descriptors/__init__.py:1-28](), [src/evidently/descriptors/llm_judges.py:33-62]()

## LLM Evaluation Architecture

The following diagrams illustrate how Evidently bridges high-level evaluation concepts with specific code entities.

**LLM Evaluation Processing Flow**

```mermaid
flowchart TD
    subgraph "Data Input Space"
        DataFrame["pd.DataFrame"]
        Dataset["evidently.core.datasets.Dataset"]
    end

    subgraph "Evaluation Logic (Code Entity Space)"
        Descriptor["evidently.core.datasets.Descriptor"]
        LLMEval["evidently.descriptors.llm_judges.LLMEval"]
        LLMJudge["evidently.legacy.features.llm_judge.LLMJudge"]
    end

    subgraph "Execution Space"
        LLMWrapper["evidently.legacy.utils.llm.wrapper.LLMWrapper"]
        PromptTemplate["evidently.llm.templates.BaseLLMPromptTemplate"]
        LLMRequest["evidently.legacy.utils.llm.wrapper.LLMRequest"]
    end

    DataFrame --> Dataset
    Dataset -- "add_descriptors()" --> Descriptor
    Descriptor <|-- LLMEval
    LLMEval -- "instantiates" --> LLMJudge
    LLMJudge -- "uses" --> PromptTemplate
    LLMJudge -- "calls run_batch_sync()" --> LLMWrapper
    LLMWrapper -- "sends" --> LLMRequest
```

**LLM Evaluation Category Mapping**

```mermaid
graph LR
    subgraph "Natural Language Tasks"
        Task_Safety["Safety & Bias"]
        Task_Quality["Content Quality"]
        Task_RAG["RAG / Context"]
    end

    subgraph "Code Entity Space (Descriptors)"
        PIILLMEval["evidently.descriptors.PIILLMEval"]
        ToxicityLLMEval["evidently.descriptors.ToxicityLLMEval"]
        CorrectnessLLMEval["evidently.descriptors.CorrectnessLLMEval"]
        FaithfulnessLLMEval["evidently.descriptors.FaithfulnessLLMEval"]
        ContextRelevance["evidently.descriptors.ContextRelevance"]
    end

    Task_Safety --> PIILLMEval
    Task_Safety --> ToxicityLLMEval
    Task_Quality --> CorrectnessLLMEval
    Task_Quality --> FaithfulnessLLMEval
    Task_RAG --> ContextRelevance
```

Sources: [src/evidently/descriptors/llm_judges.py:119-146](), [src/evidently/legacy/features/llm_judge.py:24-60](), [src/evidently/descriptors/_context_relevance.py:192-195]()

## Core Components

### LLM Descriptors and Judges
The `GenericLLMDescriptor` [src/evidently/descriptors/llm_judges.py:33-43]() and `LLMEval` [src/evidently/descriptors/llm_judges.py:119-131]() classes are the primary entry points for LLM-based evaluations. They manage the mapping of dataset columns to prompt variables via `input_columns` [src/evidently/descriptors/llm_judges.py:52-53]().

The underlying execution logic is often handled by `LLMJudge` [src/evidently/legacy/features/llm_judge.py:24-38](), which uses an `LLMWrapper` to communicate with providers like OpenAI or Anthropic [src/evidently/legacy/features/llm_judge.py:41-44]().

### Prompt Templates
Evidently uses structured templates to define the evaluation task.
*   **BinaryClassificationPromptTemplate**: For yes/no or target/non-target labels [src/evidently/descriptors/_context_relevance.py:79-101]().
*   **MulticlassClassificationPromptTemplate**: For categorizing outputs into multiple buckets [src/evidently/legacy/features/llm_judge.py:18-18]().

For details on configuring prompts, see [LLM Judges and Prompt Templates](#4.2).

## Pre-built LLM Evaluators

Evidently includes a library of pre-configured LLM descriptors for common tasks:

| Category | Class | Purpose |
| :--- | :--- | :--- |
| **Safety** | `PIILLMEval` | Detects PII in text [src/evidently/descriptors/generated_descriptors.py:611-628]() |
| **Safety** | `ToxicityLLMEval` | Detects harmful/toxic content [src/evidently/descriptors/generated_descriptors.py:703-720]() |
| **Quality** | `CorrectnessLLMEval` | Compares response against a reference [src/evidently/descriptors/generated_descriptors.py:511-529]() |
| **Quality** | `FaithfulnessLLMEval` | Checks if response is grounded in context [src/evidently/descriptors/generated_descriptors.py:578-596]() |
| **RAG** | `ContextRelevance` | Scores context vs question relevance [src/evidently/descriptors/_context_relevance.py:1-27]() |

For a full list and parameter details, see [Descriptors and Text Analysis](#4.1).

## Guardrails

Guardrails provide runtime validation for LLM outputs. They can be applied to functions using the `@guard` decorator [src/evidently/guardrails/decorators.py:27-27](). If a guard (e.g., `PIICheck`, `ToxicityGuard`) fails, a `GuardException` is raised [src/evidently/guardrails/core.py:26-26]().

**Available Guards:**
*   `PIICheck`: Blocks PII [src/evidently/guardrails/__init__.py:29-29]().
*   `IncludesWords`: Blocks or allows specific word presence [src/evidently/guardrails/__init__.py:28-28]().
*   `PythonFunction`: Allows custom validation logic [src/evidently/guardrails/__init__.py:30-30]().

For details on runtime validation, see [Guardrails](#4.3).

## Prompt Optimization and Data Generation

Evidently provides tools to improve LLM systems beyond just evaluation:
*   **Prompt Optimization**: Systematically testing and improving prompt templates based on scores.
*   **Synthetic Data Generation**: Using `FewShotDatasetGenerator` or `RAGDatasetGenerator` to create evaluation datasets.
*   **Prompt Registry**: Managing and versioning prompt templates for deployment.

For details on these advanced features, see [Prompt Optimization and Data Generation](#4.4).

Sources: [src/evidently/descriptors/llm_judges.py:119-171](), [src/evidently/guardrails/__init__.py:1-33](), [src/evidently/descriptors/generated_descriptors.py:444-720]()

---

# Page: Descriptors and Text Analysis

# Descriptors and Text Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cookbook/datagen.ipynb](examples/cookbook/datagen.ipynb)
- [examples/cookbook/descriptors.ipynb](examples/cookbook/descriptors.ipynb)
- [src/evidently/core/registries/datagen.py](src/evidently/core/registries/datagen.py)
- [src/evidently/core/registries/prompt_blocks.py](src/evidently/core/registries/prompt_blocks.py)
- [src/evidently/core/registries/prompt_templates.py](src/evidently/core/registries/prompt_templates.py)
- [src/evidently/core/registries/rag.py](src/evidently/core/registries/rag.py)
- [src/evidently/descriptors/__init__.py](src/evidently/descriptors/__init__.py)
- [src/evidently/descriptors/_context_relevance.py](src/evidently/descriptors/_context_relevance.py)
- [src/evidently/descriptors/_custom_descriptors.py](src/evidently/descriptors/_custom_descriptors.py)
- [src/evidently/descriptors/_text_length.py](src/evidently/descriptors/_text_length.py)
- [src/evidently/descriptors/generated_descriptors.py](src/evidently/descriptors/generated_descriptors.py)
- [src/evidently/descriptors/llm_judges.py](src/evidently/descriptors/llm_judges.py)
- [src/evidently/descriptors/text_match.py](src/evidently/descriptors/text_match.py)
- [src/evidently/generators/__init__.py](src/evidently/generators/__init__.py)
- [src/evidently/guardrails/__init__.py](src/evidently/guardrails/__init__.py)
- [src/evidently/legacy/features/words_feature.py](src/evidently/legacy/features/words_feature.py)
- [src/evidently/tests/__init__.py](src/evidently/tests/__init__.py)
- [tests/descriptors/__init__.py](tests/descriptors/__init__.py)
- [tests/descriptors/test_serialization.py](tests/descriptors/test_serialization.py)
- [tests/future/descriptors/test_text_match.py](tests/future/descriptors/test_text_match.py)
- [tests/future/descriptors/test_text_match_compat.py](tests/future/descriptors/test_text_match_compat.py)

</details>



## Purpose and Scope

Descriptors are feature extraction components that compute derived features from text data for evaluation and analysis. They enable users to extract statistical measures, perform content validation, apply semantic analysis, and leverage LLM-based evaluation techniques on text columns. This page covers the descriptor system architecture, available descriptor types, LLM-based text analysis, and custom descriptor creation.

For information about using descriptors within reports and test suites, see [Reports](#3.2) and [Test Suites](#3.3). For the broader context of LLM evaluation workflows, see [LLM Evaluation](#4).

## Descriptor System Architecture

Descriptors transform input data columns into computed feature columns that can be used for analysis, testing, and reporting. The system supports both simple statistical measures and complex LLM-based evaluations.

**Descriptor System Overview**

```mermaid
graph TB
    subgraph "Input Data"
        A["Dataset"] --> B["Text Columns"]
        A --> C["Numerical Columns"] 
        A --> D["Categorical Columns"]
    end
    
    subgraph "Descriptor Types"
        E["TextLength"]
        F["Contains"]
        G["SemanticSimilarity"]
        H["LLMEval"]
        I["CustomDescriptor"]
    end
    
    subgraph "Processing"
        J["FeatureDescriptor"]
        K["GenericLLMDescriptor"]
        L["Dataset.add_descriptors()"]
    end
    
    subgraph "Output"
        M["Enhanced Dataset"]
        N["Computed Columns"]
        O["Test Results"]
    end
    
    B --> E
    B --> F
    B --> G
    B --> H
    C --> I
    
    E --> J
    F --> J
    G --> J
    H --> K
    I --> J
    
    J --> L
    K --> L
    L --> M
    M --> N
    M --> O
```

Sources: [src/evidently/descriptors/__init__.py:1-28](), [src/evidently/descriptors/generated_descriptors.py:8-26](), [examples/cookbook/descriptors.ipynb:16-60]()

**Dataset Integration Workflow**

```mermaid
graph LR
    subgraph "Dataset Creation"
        A["pandas.DataFrame"] --> B["Dataset.from_pandas()"]
        C["descriptors=[...]"] --> B
        D["DataDefinition"] --> B
    end
    
    subgraph "Descriptor Processing"
        B --> E["Dataset.add_descriptors()"]
        F["Descriptor.generate_data()"] --> G["DatasetColumn"]
        E --> F
    end
    
    subgraph "Result Dataset"
        G --> H["Enhanced DataFrame"]
        I["Original Columns"] --> H
        J["Computed Columns"] --> H
        H --> K["Analysis Ready"]
    end
```

Sources: [examples/cookbook/descriptors.ipynb:217-225](), [src/evidently/core/datasets.py]()

## Descriptor Categories

### Text Statistics

Basic numerical measures of text properties that provide quantitative analysis of text content. The `TextLength` descriptor [src/evidently/descriptors/_text_length.py:17-25]() computes the character count for each row in a specified column, returning a `DatasetColumn` of `ColumnType.Numerical` [src/evidently/descriptors/_text_length.py:27-30]().

| Descriptor | Purpose | Output Type |
|------------|---------|-------------|
| `TextLength` | Character count in text | Numerical |
| `WordCount` | Number of words | Numerical |
| `SentenceCount` | Number of sentences | Numerical |
| `OOVWordsPercentage` | Out-of-vocabulary words percentage | Numerical |
| `NonLetterCharacterPercentage` | Non-letter character percentage | Numerical |

Sources: [src/evidently/descriptors/__init__.py:7-8](), [src/evidently/descriptors/_text_length.py:17-42](), [examples/cookbook/descriptors.ipynb:364-390]()

### Content Validation and Text Matching

The system provides a unified `TextMatch` descriptor [src/evidently/descriptors/text_match.py:117-141]() that handles various matching strategies including substring search, exact matches, and regular expressions. It uses a `TextMatchProcessor` [src/evidently/descriptors/text_match.py:36-115]() which can perform lemmatization via NLTK's `WordNetLemmatizer` [src/evidently/descriptors/text_match.py:44-55]().

| Descriptor | Purpose | Parameters |
|------------|---------|------------|
| `Contains` | Check if text contains specific items | `items`, `case_sensitive`, `mode` |
| `DoesNotContain` | Ensure text excludes specific items | `items`, `case_sensitive`, `mode` |
| `IncludesWords` | Check for vocabulary words | `words_list`, `mode`, `lemmatize` |
| `ExcludesWords` | Ensure vocabulary exclusion | `words_list`, `mode`, `lemmatize` |
| `ContainsLink` | Detect presence of URLs | None |
| `TextMatch` | Unified matching descriptor | `match_items`, `match_type`, `lemmatize` |

Sources: [src/evidently/descriptors/text_match.py:117-185](), [src/evidently/descriptors/generated_descriptors.py:60-126](), [src/evidently/legacy/features/words_feature.py:47-138]()

### Pattern Matching

Regular expression and string pattern-based validation descriptors.

| Descriptor | Purpose | Parameters |
|------------|---------|------------|
| `RegExp` | Regular expression matching | `reg_exp` |
| `BeginsWith` | Check text prefix | `prefix`, `case_sensitive` |
| `EndsWith` | Check text suffix | `suffix`, `case_sensitive` |
| `ExactMatch` | Compare columns for exact matches | `columns` |

Sources: [examples/cookbook/descriptors.ipynb:326-347](), [src/evidently/descriptors/generated_descriptors.py:38-58](), [src/evidently/descriptors/generated_descriptors.py:128-166]()

### Syntax Validation

Descriptors that validate structured data formats and code syntax.

| Descriptor | Purpose | Use Case |
|------------|---------|----------|
| `IsValidJSON` | JSON syntax validation | API responses, config validation |
| `IsValidPython` | Python code syntax validation | Code generation evaluation |
| `IsValidSQL` | SQL query syntax validation | Query generation assessment |
| `JSONSchemaMatch` | JSON structure validation | Schema compliance checking |
| `JSONMatch` | Compare JSON content | Data consistency validation |

Sources: [examples/cookbook/descriptors.ipynb:217-258](), [src/evidently/descriptors/__init__.py:51-55]()

### Semantic Analysis

Machine learning-based descriptors for semantic understanding and similarity. `ContextRelevance` [src/evidently/descriptors/_context_relevance.py:198-215]() allows evaluating how relevant a context is to a question using either `semantic_similarity` (Sentence Transformers) or `llm` (GPT-4o-mini by default) [src/evidently/descriptors/_context_relevance.py:29-116]().

| Descriptor | Purpose | Model/Approach |
|------------|---------|----------------|
| `SemanticSimilarity` | Compute semantic similarity between texts | Sentence transformers |
| `BERTScore` | BERT-based similarity scoring | BERT models |
| `Sentiment` | Sentiment analysis | Pre-trained models |
| `ContextRelevance` | Question-Context relevance | Semantic/LLM Scoring |

Sources: [src/evidently/descriptors/_context_relevance.py:29-195](), [src/evidently/descriptors/generated_descriptors.py:16-35]()

## LLM-Based Descriptors

LLM descriptors leverage large language models to perform sophisticated text analysis and evaluation tasks. They use the `GenericLLMDescriptor` base class [src/evidently/descriptors/llm_judges.py:33-47]() for direct LLM integration or `LLMEval` [src/evidently/descriptors/llm_judges.py:119-131]() which wraps an `LLMJudge` [src/evidently/descriptors/llm_judges.py:135-146]().

**LLM Descriptor Architecture**

```mermaid
graph TB
    subgraph "evidently.descriptors.llm_judges"
        A["GenericLLMDescriptor"]
        B["provider: str"]
        C["model: str"] 
        D["prompt: PromptContent"]
        E["input_columns: Dict[str, str]"]
    end
    
    subgraph "evidently.legacy.utils.llm.wrapper"
        F["get_llm_wrapper()"]
        G["LLMWrapper"]
        H["iterate_messages()"]
        I["LLMRequest"]
    end
    
    subgraph "Execution Pipeline"
        J["Dataset rows"]
        K["_fmt_messages()"]
        L["run_batch_sync()"]
        M["response_parser"]
        N["DatasetColumn"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    A --> F
    F --> G
    A --> H
    H --> I
    
    J --> K
    K --> L
    G --> L
    L --> M
    M --> N
```

Sources: [src/evidently/descriptors/llm_judges.py:33-88](), [src/evidently/legacy/utils/llm/wrapper.py]()

### Pre-built LLM Evaluators

Evidently provides ready-to-use LLM evaluators for common text analysis tasks:

| Evaluator | Purpose | Required Parameters |
|-----------|---------|-------------------|
| `NegativityLLMEval` | Detect negative sentiment | `column_name` |
| `ToxicityLLMEval` | Identify toxic content | `column_name` |
| `PIILLMEval` | Detect personally identifiable information | `column_name` |
| `BiasLLMEval` | Assess content bias | `column_name` |
| `DeclineLLMEval` | Detect refusal/decline responses | `column_name` |
| `CorrectnessLLMEval` | Evaluate correctness against target | `column_name`, `target_output` |
| `CompletenessLLMEval` | Assess response completeness | `column_name`, `context` |
| `FaithfulnessLLMEval` | Check faithfulness to context | `column_name`, `context` |
| `ContextQualityLLMEval` | Evaluate context quality | `column_name`, `question` |

Sources: [src/evidently/descriptors/__init__.py:39-67](), [src/evidently/descriptors/generated_descriptors.py:444-771]()

### Custom LLM Evaluation

Users can create custom LLM evaluators using prompt templates:

```python
from evidently.llm.templates import BinaryClassificationPromptTemplate
from evidently.descriptors import LLMEval

# Binary classification template
custom_criteria = BinaryClassificationPromptTemplate(      
    criteria="Conciseness evaluation criteria...",
    target_category="concise",
    non_target_category="verbose",
    uncertainty="unknown",
    include_reasoning=True,
    pre_messages=[("system", "You are a judge which evaluates text.")]
)

# Use with LLMEval descriptor
LLMEval(input_column="Answer", template=custom_criteria, provider="openai", model="gpt-4o-mini")
```

Sources: [src/evidently/descriptors/llm_judges.py:119-146](), [src/evidently/llm/templates/__init__.py](), [examples/cookbook/descriptors.ipynb:494-510]()

## Custom Descriptors

Users can create custom descriptors for specialized feature extraction using `CustomDescriptor` and `CustomColumnDescriptor` [src/evidently/descriptors/_custom_descriptors.py:17-85]().

### Single Column Custom Descriptors

The `CustomColumnDescriptor` applies a `Callable[[DatasetColumn], DatasetColumn]` to a single column [src/evidently/descriptors/_custom_descriptors.py:14-17]().

```python
from evidently.descriptors import CustomColumnDescriptor
from evidently.core.datasets import DatasetColumn

def is_empty_string_callable(data: DatasetColumn) -> DatasetColumn:
    return DatasetColumn(
        type=ColumnType.Categorical, 
        data=pd.Series(["EMPTY" if val == "" else "NON EMPTY" for val in data.data])
    )

# Usage
CustomColumnDescriptor(column_name="Question", func=is_empty_string_callable, alias="is Question empty?")
```

Sources: [src/evidently/descriptors/_custom_descriptors.py:17-53](), [examples/cookbook/descriptors.ipynb:744-747]()

### Multi-Column Custom Descriptors

The `CustomDescriptor` applies a function to the entire `Dataset` object [src/evidently/descriptors/_custom_descriptors.py:58-64]().

```python
from evidently.descriptors import CustomDescriptor

def exact_match_callable(dataset: Dataset) -> DatasetColumn:
    return DatasetColumn(
        type=ColumnType.Categorical,
        data=pd.Series([
            "MATCH" if val else "MISMATCH" 
            for val in dataset.column("JsonMatchLHS").data == dataset.column("JsonMatchRHS").data
        ])
    )

# Usage  
CustomDescriptor(func=exact_match_callable, alias="Match between JsonMatchLHS and JsonMatchRHS")
```

Sources: [src/evidently/descriptors/_custom_descriptors.py:58-85](), [examples/cookbook/descriptors.ipynb:750-753]()

## Test Integration

Descriptors can be combined with tests to create validation rules. The `Descriptor` base class accepts a list of `AnyDescriptorTest` in its constructor [src/evidently/descriptors/llm_judges.py:55-62]().

**Test Integration Architecture**

```mermaid
graph TB
    subgraph "evidently.core.datasets.Descriptor"
        A["Descriptor Definition"]
        B["tests: List[AnyDescriptorTest]"]
        C["generate_data()"]
    end
    
    subgraph "evidently.tests.aliases"
        D["eq()"]
        E["lte()"]
        F["gt()"]
    end
    
    subgraph "Test Summary"
        G["TestSummary"]
        H["success_all"]
        I["success_count"]
        J["success_rate"]
    end
    
    A --> B
    D --> B
    E --> B
    B --> C
    C --> G
    G --> H
    G --> I
    G --> J
```

Sources: [src/evidently/descriptors/llm_judges.py:55-62](), [src/evidently/tests/aliases.py:31-38](), [src/evidently/core/datasets.py]()

### Test Usage Examples

```python
from evidently.tests import eq, lte
from evidently.descriptors import TextLength, Contains

# Descriptors with inline tests
Contains(column_name="Question", items=["What"], tests=[eq(True, alias="contains_what")]),
TextLength(column_name="Answer", tests=[lte(100, alias="Answer is short")]),
```

Sources: [src/evidently/descriptors/_text_length.py:23-25](), [src/evidently/descriptors/generated_descriptors.py:60-76](), [src/evidently/tests/aliases.py:31-38]()

## Usage Patterns

### LLM Provider Configuration

When using LLM-based descriptors, provider options (like API keys) are passed via the `Options` system [src/evidently/descriptors/llm_judges.py:64-68]().

```python
from evidently.llm.options import AnthropicOptions
from evidently import Dataset

dataset = Dataset.from_pandas(
    df,
    descriptors=[
        NegativityLLMEval("Answer", provider='anthropic', model='claude-3-5-sonnet-20240620'),
    ],
    options=AnthropicOptions(api_key="YOUR_KEY_HERE")
)
```

Sources: [src/evidently/descriptors/llm_judges.py:64-68](), [examples/cookbook/descriptors.ipynb:614-624]()

---

# Page: LLM Judges and Prompt Templates

# LLM Judges and Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/future_examples/llm_providers.ipynb](examples/future_examples/llm_providers.ipynb)
- [examples/future_examples/prompt_registry.ipynb](examples/future_examples/prompt_registry.ipynb)
- [src/evidently/descriptors/__init__.py](src/evidently/descriptors/__init__.py)
- [src/evidently/descriptors/_context_relevance.py](src/evidently/descriptors/_context_relevance.py)
- [src/evidently/descriptors/_custom_descriptors.py](src/evidently/descriptors/_custom_descriptors.py)
- [src/evidently/descriptors/_text_length.py](src/evidently/descriptors/_text_length.py)
- [src/evidently/descriptors/generated_descriptors.py](src/evidently/descriptors/generated_descriptors.py)
- [src/evidently/descriptors/llm_judges.py](src/evidently/descriptors/llm_judges.py)
- [src/evidently/descriptors/text_match.py](src/evidently/descriptors/text_match.py)
- [src/evidently/generators/__init__.py](src/evidently/generators/__init__.py)
- [src/evidently/guardrails/__init__.py](src/evidently/guardrails/__init__.py)
- [src/evidently/legacy/_registry.py](src/evidently/legacy/_registry.py)
- [src/evidently/legacy/features/llm_judge.py](src/evidently/legacy/features/llm_judge.py)
- [src/evidently/legacy/options/base.py](src/evidently/legacy/options/base.py)
- [src/evidently/legacy/utils/llm/__init__.py](src/evidently/legacy/utils/llm/__init__.py)
- [src/evidently/legacy/utils/llm/base.py](src/evidently/legacy/utils/llm/base.py)
- [src/evidently/legacy/utils/llm/errors.py](src/evidently/legacy/utils/llm/errors.py)
- [src/evidently/legacy/utils/llm/prompts.py](src/evidently/legacy/utils/llm/prompts.py)
- [src/evidently/legacy/utils/llm/wrapper.py](src/evidently/legacy/utils/llm/wrapper.py)
- [src/evidently/llm/models.py](src/evidently/llm/models.py)
- [src/evidently/llm/options.py](src/evidently/llm/options.py)
- [src/evidently/llm/prompts/__init__.py](src/evidently/llm/prompts/__init__.py)
- [src/evidently/llm/prompts/content.py](src/evidently/llm/prompts/content.py)
- [src/evidently/llm/templates.py](src/evidently/llm/templates.py)
- [src/evidently/sdk/artifacts.py](src/evidently/sdk/artifacts.py)
- [src/evidently/sdk/prompts.py](src/evidently/sdk/prompts.py)
- [src/evidently/tests/__init__.py](src/evidently/tests/__init__.py)
- [src/evidently/ui/service/storage/sql/data.py](src/evidently/ui/service/storage/sql/data.py)
- [src/evidently/utils/llm/wrapper.py](src/evidently/utils/llm/wrapper.py)
- [tests/features/test_llm_judge.py](tests/features/test_llm_judge.py)
- [ui/packages/evidently-ui-lib/src/router-utils/components/navigations.tsx](ui/packages/evidently-ui-lib/src/router-utils/components/navigations.tsx)

</details>



This page details the implementation and usage of LLM-based evaluations in Evidently. It covers the structured evaluation framework using `LLMEval` and `LLMJudge`, the configuration of prompt templates, and the underlying provider wrappers that facilitate batch execution across different LLM vendors.

## 1. Overview of LLM Evaluation Framework

Evidently provides a structured way to use Large Language Models (LLMs) as "judges" to evaluate text data. This is primarily implemented through the `Descriptor` system, allowing row-level scoring and classification of text columns [src/evidently/descriptors/llm_judges.py:1-119]().

The framework consists of three main layers:
1.  **Prompt Templates**: Define the instructions, criteria, and expected output format (e.g., binary classification, scoring).
2.  **LLM Judges/Evaluators**: Orchestrate the data flow between the dataset and the LLM provider.
3.  **LLM Wrappers**: Provide a unified interface for interacting with different providers like OpenAI and Anthropic.

### Relationship between Natural Language and Code Entities

The following diagram bridges the gap between the conceptual evaluation (Natural Language Space) and the internal code implementation (Code Entity Space).

**Figure 1: LLM Evaluation Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Criteria["Evaluation Criteria (e.g., 'Is it toxic?')"]
        Instructions["Instructions (e.g., 'Output GOOD or BAD')"]
        RawText["Dataset Text Content"]
    end

    subgraph "Code Entity Space"
        Template["BaseLLMPromptTemplate"]
        Content["PromptContent / TemplatePromptContent"]
        Judge["LLMEval / LLMJudge"]
        Wrapper["LLMWrapper / OpenAIWrapper"]
        
        Judge -->|"uses"| Template
        Template -->|"defines"| Content
        Judge -->|"calls"| Wrapper
        Wrapper -->|"sends"| RawText
    end

    Criteria -.->|"encoded in"| Template
    Instructions -.->|"encoded in"| Template
    RawText -.->|"mapped via"| Judge
```
Sources: [src/evidently/descriptors/llm_judges.py:119-146](), [src/evidently/llm/prompts/content.py:108-110](), [src/evidently/legacy/features/llm_judge.py:12-13]()

---

## 2. LLM Evaluators and Judges

Evidently uses two primary classes for LLM-based evaluation: `GenericLLMDescriptor` and `LLMEval`.

### GenericLLMDescriptor
This is the base class for flexible LLM evaluations where users can provide raw messages or specific prompt content [src/evidently/descriptors/llm_judges.py:33-43](). It supports:
*   **Variable Mapping**: `input_columns` maps dataset column names to variables inside the prompt [src/evidently/descriptors/llm_judges.py:36-37]().
*   **Batch Execution**: Uses `run_batch_sync` to process multiple rows efficiently [src/evidently/descriptors/llm_judges.py:88-88]().

### LLMEval
A high-level descriptor that uses a `BaseLLMPromptTemplate` to perform structured tasks [src/evidently/descriptors/llm_judges.py:119-132](). It internally delegates to `LLMJudge` to generate features [src/evidently/descriptors/llm_judges.py:160-166]().

**Figure 2: Data Flow in LLMEval.generate_data()**
```mermaid
sequenceDiagram
    participant D as Dataset
    participant E as LLMEval
    participant J as LLMJudge
    participant W as LLMWrapper
    
    D->>E: generate_data(dataset, options)
    E->>J: generate_features_renamed(df, definition, options)
    J->>W: run_batch_sync(requests)
    W-->>J: List[LLMResponse]
    J-->>E: pd.DataFrame (features)
    E-->>D: Dict[DisplayName, DatasetColumn]
```
Sources: [src/evidently/descriptors/llm_judges.py:156-167](), [src/evidently/legacy/features/llm_judge.py:14-16]()

---

## 3. Prompt Templates

Prompt templates define how data is presented to the LLM and how the response should be parsed. The base class is `BaseLLMPromptTemplate` [src/evidently/llm/templates.py:30-30]().

### BinaryClassificationPromptTemplate
Used for "Yes/No" or "Good/Bad" style evaluations. It supports:
*   **Target/Non-target categories**: e.g., "RELEVANT" vs "IRRELEVANT" [src/evidently/descriptors/_context_relevance.py:95-96]().
*   **Reasoning**: Option to include `include_reasoning=True` to extract the LLM's explanation [src/evidently/descriptors/_context_relevance.py:98-98]().
*   **Scoring**: Option to include a numerical score alongside the category [src/evidently/descriptors/_context_relevance.py:99-99]().

### Response Parsing
Templates provide a parser via `get_parser()` which typically handles JSON responses from the LLM [src/evidently/descriptors/llm_judges.py:81-81](). For example, `BinaryClassificationPromptTemplate` parses JSON containing "result", "reasoning", and "score" [tests/features/test_llm_judge.py:43-78]().

Sources: [src/evidently/llm/prompts/content.py:131-132](), [tests/features/test_llm_judge.py:13-15]()

---

## 4. LLM Providers and Wrappers

Evidently abstracts LLM communication through `LLMWrapper`. Wrappers handle authentication, model selection, and batching.

| Wrapper | Provider | Description |
| :--- | :--- | :--- |
| `OpenAIWrapper` | `openai` | Supports GPT models (e.g., `gpt-4o-mini`) [src/evidently/descriptors/_context_relevance.py:74-74](). |
| `AnthropicWrapper` | `anthropic` | Supports Claude models. |
| `get_llm_wrapper` | Dynamic | Factory function to initialize wrappers based on provider string [src/evidently/descriptors/llm_judges.py:67-67](). |

### Batch Execution
To optimize performance, descriptors use `run_batch_sync`. This method iterates through the dataset rows, formats messages for each, and sends them to the provider [src/evidently/descriptors/llm_judges.py:74-83]().

Sources: [src/evidently/legacy/utils/llm/wrapper.py:1-3](), [src/evidently/descriptors/llm_judges.py:64-68]()

---

## 5. Pre-built LLM Judges

Evidently includes several specialized evaluators that come with pre-configured templates for common NLP tasks [src/evidently/descriptors/generated_descriptors.py]():

*   **ToxicityLLMEval**: Evaluates if the text contains toxic content [src/evidently/descriptors/__init__.py:67-67]().
*   **PIILLMEval**: Detects Personally Identifiable Information [src/evidently/descriptors/__init__.py:63-63]().
*   **BiasLLMEval**: Identifies potential biases in text [src/evidently/descriptors/__init__.py:39-39]().
*   **CorrectnessLLMEval**: Checks factual accuracy [src/evidently/descriptors/__init__.py:44-44]().
*   **ContextRelevance**: Specifically designed for RAG pipelines to check if a retrieved context is relevant to a question [src/evidently/descriptors/_context_relevance.py:79-101]().

---

## 6. Prompt Management and Versioning

For production use cases, Evidently supports a **Prompt Registry** (primarily in Cloud/Remote workspaces).

*   **Prompt**: A versioned object identified by a `PromptID` [src/evidently/sdk/prompts.py:51-66]().
*   **PromptVersion**: A specific iteration of a prompt, allowing rollbacks and tracking [src/evidently/sdk/prompts.py:82-101]().
*   **RemotePrompt**: Provides API access to `bump_version`, `list_versions`, and `get_version` [src/evidently/sdk/prompts.py:136-154]().

Templates can be saved to the registry and retrieved for use in a judge:
```python
# Conceptual usage from examples
template_prompt = ws.prompts.get_or_create_prompt(project_id, "my template")
template_prompt.bump_version(judge.feature.template)
new_judge = LLMJudge(template=template_prompt.get_version().content.template)
```
Sources: [examples/future_examples/prompt_registry.ipynb:238-271](), [src/evidently/sdk/prompts.py:186-195]()

---

# Page: Guardrails

# Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cookbook/guardrails.ipynb](examples/cookbook/guardrails.ipynb)
- [src/evidently/descriptors/__init__.py](src/evidently/descriptors/__init__.py)
- [src/evidently/descriptors/_context_relevance.py](src/evidently/descriptors/_context_relevance.py)
- [src/evidently/descriptors/_custom_descriptors.py](src/evidently/descriptors/_custom_descriptors.py)
- [src/evidently/descriptors/_text_length.py](src/evidently/descriptors/_text_length.py)
- [src/evidently/descriptors/generated_descriptors.py](src/evidently/descriptors/generated_descriptors.py)
- [src/evidently/descriptors/llm_judges.py](src/evidently/descriptors/llm_judges.py)
- [src/evidently/descriptors/text_match.py](src/evidently/descriptors/text_match.py)
- [src/evidently/generators/__init__.py](src/evidently/generators/__init__.py)
- [src/evidently/guardrails/__init__.py](src/evidently/guardrails/__init__.py)
- [src/evidently/guardrails/core.py](src/evidently/guardrails/core.py)
- [src/evidently/guardrails/decorators.py](src/evidently/guardrails/decorators.py)
- [src/evidently/guardrails/guards/__init__.py](src/evidently/guardrails/guards/__init__.py)
- [src/evidently/guardrails/guards/negativity.py](src/evidently/guardrails/guards/negativity.py)
- [src/evidently/guardrails/guards/pii_llm.py](src/evidently/guardrails/guards/pii_llm.py)
- [src/evidently/guardrails/guards/python_function.py](src/evidently/guardrails/guards/python_function.py)
- [src/evidently/guardrails/guards/toxicity.py](src/evidently/guardrails/guards/toxicity.py)
- [src/evidently/guardrails/guards/word_presence.py](src/evidently/guardrails/guards/word_presence.py)
- [src/evidently/guardrails/trace.py](src/evidently/guardrails/trace.py)
- [src/evidently/tests/__init__.py](src/evidently/tests/__init__.py)

</details>



Guardrails in Evidently provide a runtime validation layer for LLM outputs and inputs. Unlike Reports and Test Suites which are typically used for offline evaluation or batch monitoring, Guardrails are designed to be integrated directly into application logic to intercept and validate data in real-time.

### Overview and Data Flow

Guardrails operate by checking a string input against predefined criteria. If the criteria are not met, a `GuardException` is raised, allowing the application to handle the failure (e.g., by returning a canned response or retrying the LLM call).

**Guardrail Execution Flow**
The following diagram illustrates how a guardrail intercepts data between an LLM and the application logic.

```mermaid
graph TD
    subgraph "Application Logic"
        "LLM_Output"["LLM Output String"]
        "App_Code"["Application Function"]
    end

    subgraph "Evidently Guardrail Space"
        "Guard_Decorator"["@guard decorator"]
        "Guard_Instance"["GuardrailBase Instance"]
        "Validator"["validate(data)"]
        "Exception"["GuardException"]
    end

    "LLM_Output" --> "Guard_Decorator"
    "Guard_Decorator" --> "Validator"
    "Validator" -- "Fails" --> "Exception"
    "Validator" -- "Passes" --> "App_Code"
    "Exception" -- "Caught by" --> "App_Code"
```
**Sources:** [src/evidently/guardrails/core.py:6-25](), [src/evidently/guardrails/decorators.py:17-39]()

---

### Available Guard Types

Evidently provides several built-in guardrails, many of which leverage underlying [Descriptors](4.1.-Descriptors-and-Text-Analysis) or LLM-as-a-judge patterns.

| Guard Class | Description | Implementation Detail |
| :--- | :--- | :--- |
| `PIICheck` | Detects Personally Identifiable Information. | Uses `PIILLMEval` with a specific prompt. |
| `ToxicityCheck` | Detects toxic or offensive content. | Uses `ToxicityLLMEval`. |
| `NegativityCheck` | Detects negative sentiment. | Uses `NegativityLLMEval`. |
| `WordPresence` | Checks for the presence/absence of specific words. | Uses `WordsPresence` descriptor logic. |
| `PythonFunction` | Allows custom validation logic via a Python callable. | Executes a user-provided function. |

#### PythonFunction Guard
The `PythonFunction` guard is the most flexible, taking a `Callable[[str], bool]` as an argument. It raises a `GuardException` if the callable returns `False`.

**Sources:** [src/evidently/guardrails/guards/pii_llm.py:11-29](), [src/evidently/guardrails/guards/python_function.py:7-19](), [src/evidently/guardrails/guards/toxicity.py:1-10](), [src/evidently/guardrails/guards/word_presence.py:1-10]()

---

### Implementation Patterns

There are two primary ways to implement guardrails: using the `@guard` decorator or direct manual validation.

#### 1. The @guard Decorator
The `@guard` decorator wraps a function and validates one of its arguments before execution. By default, it looks for an argument named `"input"`, but this can be customized via `input_arg`.

```python
from evidently.guardrails import guard, PIICheck

@guard(PIICheck(), input_arg="response")
def generate_response(response: str):
    return response
```
**Sources:** [src/evidently/guardrails/decorators.py:17-39](), [examples/cookbook/guardrails.ipynb:125-128]()

#### 2. Manual Validation
For more control, you can instantiate a guard and call `.validate()` directly within your code. This is useful for custom error handling.

```python
from evidently.guardrails import PythonFunction, GuardException

def my_validator(data: str) -> bool:
    return len(data) <= 100

def process_text(text: str):
    try:
        PythonFunction(my_validator).validate(text)
    except GuardException as e:
        return f"Validation failed: {e}"
    return text
```
**Sources:** [src/evidently/guardrails/guards/python_function.py:7-19](), [examples/cookbook/guardrails.ipynb:181-190]()

---

### Exception Handling

The system uses a specific hierarchy for exceptions to allow granular catching:

- `GuardException`: The base exception raised when a single guardrail fails. It contains a reference to the `guard` that failed and a `message` explaining why. [src/evidently/guardrails/core.py:28-37]()
- `GuardsException`: Raised by the `validate_guards` helper when multiple guardrails are checked simultaneously. It contains a dictionary `failed_guards` mapping the failed guard instances to their respective `GuardException`. [src/evidently/guardrails/core.py:47-55]()

---

### Tracing and Monitoring

Guardrails can be integrated with `tracely` to provide observability into which guards passed or failed during a specific execution span.

**Guardrail Trace Mapping**
This diagram shows how the `GuardrailsInterceptor` maps code-level guard failures to telemetry attributes.

```mermaid
graph LR
    subgraph "Code Execution"
        "Guard_Instance"["GuardrailBase"]
        "Ex"["GuardException"]
    end

    subgraph "Telemetry Space (tracely)"
        "Interceptor"["GuardrailsInterceptor"]
        "Span"["SpanObject"]
        "Attr1"["evidently.guardrail.id.name"]
        "Attr2"["evidently.guardrail.id.status"]
    end

    "Guard_Instance" -- "on_exception" --> "Interceptor"
    "Ex" -- "provides error msg" --> "Interceptor"
    "Interceptor" -- "set_attribute" --> "Span"
    "Span" --> "Attr1"
    "Span" --> "Attr2"
```

**Sources:** [src/evidently/guardrails/trace.py:16-48](), [src/evidently/guardrails/decorators.py:28-34]()

---

### Integration with Evaluation Pipelines

While Guardrails are runtime components, they often share logic with Evidently's evaluation descriptors. For example, `PIICheck` internally uses `PIILLMEval` [src/evidently/guardrails/guards/pii_llm.py:19-26](). This allows users to:
1. **Test** prompts and outputs offline using `Report` and `LLMEval` descriptors [src/evidently/descriptors/llm_judges.py:119-146]().
2. **Deploy** the same logic as a runtime `Guardrail` to ensure production outputs adhere to the tested standards.

**Sources:** [src/evidently/descriptors/llm_judges.py:33-117](), [src/evidently/guardrails/core.py:58-66]()

---

# Page: Prompt Optimization and Data Generation

# Prompt Optimization and Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cookbook/datagen.ipynb](examples/cookbook/datagen.ipynb)
- [examples/cookbook/descriptors.ipynb](examples/cookbook/descriptors.ipynb)
- [examples/cookbook/prompt_optimization_bookings_example.ipynb](examples/cookbook/prompt_optimization_bookings_example.ipynb)
- [examples/cookbook/prompt_optimization_code_review_example.ipynb](examples/cookbook/prompt_optimization_code_review_example.ipynb)
- [examples/cookbook/prompt_optimization_tweet_generation_example.ipynb](examples/cookbook/prompt_optimization_tweet_generation_example.ipynb)
- [examples/future_examples/prompt_registry.ipynb](examples/future_examples/prompt_registry.ipynb)
- [src/evidently/core/registries/datagen.py](src/evidently/core/registries/datagen.py)
- [src/evidently/core/registries/optimizers.py](src/evidently/core/registries/optimizers.py)
- [src/evidently/core/registries/prompt_blocks.py](src/evidently/core/registries/prompt_blocks.py)
- [src/evidently/core/registries/prompt_templates.py](src/evidently/core/registries/prompt_templates.py)
- [src/evidently/core/registries/rag.py](src/evidently/core/registries/rag.py)
- [src/evidently/llm/datagen/base.py](src/evidently/llm/datagen/base.py)
- [src/evidently/llm/datagen/config.py](src/evidently/llm/datagen/config.py)
- [src/evidently/llm/datagen/fewshot.py](src/evidently/llm/datagen/fewshot.py)
- [src/evidently/llm/datagen/rag.py](src/evidently/llm/datagen/rag.py)
- [src/evidently/llm/optimization/__init__.py](src/evidently/llm/optimization/__init__.py)
- [src/evidently/llm/optimization/optimizer.py](src/evidently/llm/optimization/optimizer.py)
- [src/evidently/llm/optimization/prompts.py](src/evidently/llm/optimization/prompts.py)
- [src/evidently/llm/optimization/scorers.py](src/evidently/llm/optimization/scorers.py)
- [src/evidently/llm/prompts/__init__.py](src/evidently/llm/prompts/__init__.py)
- [src/evidently/llm/prompts/content.py](src/evidently/llm/prompts/content.py)
- [src/evidently/llm/utils/blocks.py](src/evidently/llm/utils/blocks.py)
- [src/evidently/llm/utils/wrapper.py](src/evidently/llm/utils/wrapper.py)
- [src/evidently/sdk/artifacts.py](src/evidently/sdk/artifacts.py)
- [src/evidently/sdk/prompts.py](src/evidently/sdk/prompts.py)
- [src/evidently/ui/service/storage/sql/data.py](src/evidently/ui/service/storage/sql/data.py)
- [ui/packages/evidently-ui-lib/src/router-utils/components/navigations.tsx](ui/packages/evidently-ui-lib/src/router-utils/components/navigations.tsx)

</details>



Evidently provides a suite of tools for the automated improvement of LLM prompts, synthetic data generation, and centralized management of prompt versions. These capabilities allow developers to transition from manual "prompt engineering" to a systematic, data-driven optimization workflow.

## 1. Prompt Optimization

The `PromptOptimizer` is the central entity for iteratively improving prompt quality based on performance metrics. It uses an optimization strategy (e.g., feedback-based refinement) to modify a prompt and evaluates the result using defined scorers.

### Core Architecture and Data Flow

The optimization process follows a loop:
1. **Execution**: The `PromptExecutor` runs the current prompt against a dataset.
2. **Scoring**: An `OptimizationScorer` evaluates the outputs (e.g., checking accuracy against ground truth).
3. **Refinement**: The `PromptOptimizerStrategy` analyzes the scores and logs to generate a new, improved prompt version.

#### System to Code Entity Mapping

The following diagram bridges the high-level optimization concepts to the specific classes implemented in `evidently.llm.optimization`.

**Prompt Optimization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["Initial Prompt Template"]
        Criteria["Evaluation Criteria"]
        RefinedPrompt["Optimized Prompt"]
    end

    subgraph "Code Entity Space (evidently.llm.optimization)"
        PO["PromptOptimizer"]
        Strategy["PromptOptimizerStrategy (e.g., FeedbackStrategy)"]
        Executor["PromptExecutor (e.g., LLMJudgePromptExecutor)"]
        Scorer["OptimizationScorer (e.g., AccuracyScorer)"]
        Dataset["LLMDataset"]
        Log["PromptOptimizationLog"]
    end

    UserPrompt --> PO
    PO --> Strategy
    Strategy --> Executor
    Executor --> Dataset
    Dataset --> Scorer
    Scorer --> Strategy
    Strategy --> Log
    Log --> RefinedPrompt
```
**Sources:** [src/evidently/llm/optimization/optimizer.py:34-49](), [src/evidently/llm/optimization/prompts.py:91-133](), [src/evidently/llm/optimization/prompts.py:121-131]()

### Optimization Components

| Component | Class / Interface | Role |
| :--- | :--- | :--- |
| **Optimizer** | `PromptOptimizer` | Orchestrates the optimization loop and manages state. |
| **Strategy** | `PromptOptimizerStrategy` | Logic for generating new prompts. `FeedbackStrategy` uses LLM feedback to refine instructions. |
| **Executor** | `PromptExecutor` | Interfaces with the LLM. `LLMJudgePromptExecutor` wraps an `LLMJudge` to perform classification tasks. |
| **Scorer** | `OptimizationScorer` | Calculates performance metrics. Includes `AccuracyScorer`, `F1Scorer`, `PrecisionScorer`, etc. |
| **Dataset** | `LLMDataset` | Holds input values, targets, and reasoning. Supports splitting into `train`, `val`, and `test`. |

**Sources:** [src/evidently/llm/optimization/prompts.py:91-131](), [src/evidently/llm/optimization/optimizer.py:160-180](), [src/evidently/llm/optimization/scorers.py:23-33](), [src/evidently/core/registries/optimizers.py:10-38]()

### Implementation Example: Feedback Strategy
The `FeedbackStrategy` is a common approach where an "optimizer LLM" is given the current prompt, a sample of failures, and instructions to improve the prompt to avoid those failures.

```python
# From examples/cookbook/prompt_optimization_code_review_example.ipynb
optimizer = PromptOptimizer("code_review_example", strategy="feedback", verbose=True)
await optimizer.arun(executor=judge, scorer="accuracy", dataset=dataset, repetitions=5)
print(optimizer.best_prompt())
```
**Sources:** [examples/cookbook/prompt_optimization_code_review_example.ipynb:118-132](), [src/evidently/llm/optimization/prompts.py:121-131]()

---

## 2. Synthetic Data Generation

Evidently provides generators to create synthetic datasets for testing and fine-tuning LLMs. These are useful when real-world data is scarce or sensitive.

### Few-Shot Generation
The `FewShotDatasetGenerator` produces new data points based on a provided `UserProfile` and a small set of existing `examples`.

*   **UserProfile**: Defines the `role`, `intent`, and `tone` of the generator.
*   **Examples**: A list of strings that serve as the "seed" for the style and content.

**Sources:** [examples/cookbook/datagen.ipynb:61-77](), [src/evidently/llm/datagen/fewshot.py]()

### RAG Dataset Generation
The `RagDatasetGenerator` (Retrieval-Augmented Generation) uses a provided knowledge base (text documents) to generate questions and answers that are grounded in that specific context. This is essential for testing the "Faithfulness" and "Relevance" of RAG systems.

**Sources:** [examples/cookbook/datagen.ipynb:172-200](), [src/evidently/llm/datagen/rag.py]()

---

## 3. Prompt Registry and Versioning

The Prompt Registry allows for centralized, versioned storage of prompts within an Evidently Workspace (local or cloud). This prevents "prompt drift" and allows programmatic retrieval of production-ready templates.

### Data Model
The registry uses a hierarchical structure:
*   **Prompt**: A named entity belonging to a `Project`.
*   **PromptVersion**: A specific iteration of a prompt, containing the actual content and metadata (author, timestamp).
*   **PromptContent**: An abstraction that can represent raw `TEXT`, a list of `MESSAGES`, or a structured `TEMPLATE`.

**Registry Entity Relationships**
```mermaid
classDiagram
    class Project {
        +UUID id
    }
    class Prompt {
        +PromptID id
        +ProjectID project_id
        +str name
        +PromptMetadata metadata
    }
    class PromptVersion {
        +PromptVersionID id
        +PromptID prompt_id
        +int version
        +PromptContent content
        +PromptContentType content_type
    }
    class PromptContent {
        <<abstract>>
        +as_text() str
        +as_messages() List
    }
    Project "1" --* "n" Prompt
    Prompt "1" --* "n" PromptVersion
    PromptVersion "1" --* "1" PromptContent
    PromptContent <|-- TextPromptContent
    PromptContent <|-- TemplatePromptContent
```
**Sources:** [src/evidently/sdk/prompts.py:51-131](), [src/evidently/llm/prompts/content.py:17-24](), [src/evidently/llm/prompts/content.py:108-129]()

### Key Functions for Prompt Management
The `RemotePrompt` class (returned by `PromptAPI`) provides methods to manage these versions:

*   `list_versions()`: Retrieves all versions for a prompt [src/evidently/sdk/prompts.py:167-173]().
*   `get_version(version="latest")`: Retrieves a specific version or the most recent one [src/evidently/sdk/prompts.py:175-184]().
*   `bump_version(content)`: Creates a new version with incremented version numbers [src/evidently/sdk/prompts.py:186-195]().

### Integration with LLM Judges
Prompts stored in the registry can be seamlessly loaded into an `LLMJudge` for evaluation tasks.

```python
# From examples/future_examples/prompt_registry.ipynb
template_prompt = ws.prompts.get_or_create_prompt(project.id, "my template")
new_judge = LLMJudge(
    provider="openai",
    model="gpt-4o-mini",
    template=template_prompt.get_version("latest").content.template
)
```
**Sources:** [examples/future_examples/prompt_registry.ipynb:238-271](), [src/evidently/llm/prompts/content.py:108-129]()

---

## 4. LLM Infrastructure: Wrappers and Rate Limiting

To support large-scale optimization and data generation, Evidently includes a robust LLM execution layer in `evidently.llm.utils.wrapper`.

*   **RateLimiter**: Manages API quotas using `RateLimits` (RPM - Requests Per Minute, TPM - Tokens Per Minute). It tracks historical usage to estimate output sizes and prevent `LLMRateLimitError`.
*   **LLMWrapper**: An abstraction over providers (OpenAI, Anthropic). It handles retries, asynchronous execution, and token usage tracking via `LLMResult`.

**Sources:** [src/evidently/llm/utils/wrapper.py:36-52](), [src/evidently/llm/utils/wrapper.py:144-160](), [src/evidently/llm/utils/wrapper.py:206-216]()

---

# Page: User Interface and Dashboards

# User Interface and Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/legacy/ui/assets/index.html](src/evidently/legacy/ui/assets/index.html)
- [src/evidently/nbextension/static/index.js](src/evidently/nbextension/static/index.js)
- [src/evidently/ui/service/api/artifacts.py](src/evidently/ui/service/api/artifacts.py)
- [src/evidently/ui/service/api/datasets.py](src/evidently/ui/service/api/datasets.py)
- [src/evidently/ui/service/api/prompts.py](src/evidently/ui/service/api/prompts.py)
- [src/evidently/ui/service/app.py](src/evidently/ui/service/app.py)
- [src/evidently/ui/service/assets/index.html](src/evidently/ui/service/assets/index.html)
- [src/evidently/ui/service/local_service.py](src/evidently/ui/service/local_service.py)
- [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx](ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx)
- [ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx](ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx)
- [ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx](ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx)
- [ui/service/tests/visual.spec.ts-snapshots.dvc](ui/service/tests/visual.spec.ts-snapshots.dvc)

</details>



This document covers Evidently's web-based monitoring interface and dashboard system, including the React frontend, storage backends, and API integration. The UI provides interactive visualization capabilities for monitoring ML model performance and data quality over time.

For information about the monitoring service and real-time data collection, see [Real-time Monitoring and Collection](#5.3). For details about project and workspace management concepts, see [Data Storage and Project Management](#5.2).

## Web-based Monitoring Interface

Evidently provides a comprehensive web-based interface for monitoring ML models and data quality. The interface is built as a single-page application using React and serves both interactive dashboards and individual report viewing capabilities.

```mermaid
graph TB
    subgraph "Frontend Application (evidently-ui-lib)"
        A["index.html"]
        B["React Router"]
        C["SnapshotsListTemplate"]
        D["BigGraphWidgetContent"]
    end
    
    subgraph "Backend Services (Litestar)"
        E["LocalServiceComponent"]
        F["projects_router"]
        G["artifacts_router"]
        H["prompts_router"]
    end
    
    subgraph "Data Layer"
        I["LocalStorageComponent"]
        J["DatasetManager"]
        K["ArtifactManager"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    E --> G
    E --> H
    F --> I
    G --> K
    H --> K
    I --> J
    
    style E fill:#f9f
    style C fill:#9f9
    style I fill:#99f
```

**Frontend Entry Points and Structure**

The main application entry point is defined in the HTML template that loads the React application. The production build uses preloaded module scripts for optimized performance.

Sources: [src/evidently/ui/service/assets/index.html:1-30](), [src/evidently/legacy/ui/assets/index.html:1-25]()

The frontend architecture uses a dedicated UI library (`evidently-ui-lib`) that provides specialized components for different types of data visualization including plots, tables, and interactive dashboards.

## Dashboard System Architecture

The dashboard system consists of configurable panels that display various metrics and visualizations. Each dashboard is associated with a project and can contain multiple panel types including plots, counters, and rich data displays.

```mermaid
graph TD
    subgraph "Dashboard UI Components"
        A["SnapshotsListTemplate"]
        B["BigGraphWidgetContent"]
        C["RichDataWidget"]
    end
    
    subgraph "Visualization Libraries"
        D["Plotly (Plot component)"]
        E["MUI (Material UI)"]
        F["nivo (hack for vite)"]
    end
    
    subgraph "API Models"
        G["ReportModel"]
        H["MetadataModel"]
        I["AdditionalGraphInfo"]
    end
    
    A --> G
    A --> H
    B --> I
    B --> D
    C --> D
    C --> E
    
    style A fill:#f9f
    style B fill:#9f9
    style D fill:#99f
```

**Dashboard Component Implementation**

The UI utilizes a set of robust templates and widgets for rendering ML monitoring data. The `SnapshotsListTemplate` manages the display, filtering, and sorting of project snapshots (Reports and Test Suites).

Sources: [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:156-232]()

**Panel Configuration and Types**

Dashboard panels support multiple visualization types including:
- **Big Graph Widgets**: Large-scale visualizations using `BigGraphWidgetContent` with theme-aware Plotly templates.
- **Rich Data Widgets**: Complex displays combining headers, metrics tables, and embedded graphs using `RichDataWidget`.
- **Snapshot Lists**: Interactive tables with pagination, tag filtering, and metadata searching.

Sources: [ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx:11-48](), [ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx:24-121](), [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:188-224]()

## Storage and Data Management

The UI system supports multiple storage backends for persisting projects, snapshots, and dashboard configurations. The backend is built on the `Litestar` framework and follows a component-based architecture.

**Local Service Architecture**

The `LocalServiceComponent` coordinates the API routers and dependencies required for the web interface. It integrates security, storage, and telemetry components.

Sources: [src/evidently/ui/service/local_service.py:47-85](), [src/evidently/ui/service/local_service.py:145-153]()

**Core Managers**

The backend uses specialized managers to handle different data types:
- **DatasetManager**: Handles dataset uploads, updates, and pagination.
- **ArtifactManager**: Manages generic artifacts and versions, which are used as the foundation for prompt management.
- **SnapshotDatasetLinksManager**: Maintains relationships between snapshots and their associated datasets.

Sources: [src/evidently/ui/service/api/datasets.py:102-149](), [src/evidently/ui/service/api/artifacts.py:126-155](), [src/evidently/ui/service/api/prompts.py:104-112]()

## Frontend Components and Visualization

The UI system provides rich visualization capabilities through a component-based architecture built on React and Material-UI. Components support interactive features like tag filtering, metadata search, and theme switching.

**Interactive Features**

The snapshot management interface provides advanced interactivity:
- **Tag Filtering**: Users can filter snapshots by tags, with the state synchronized to the URL query string.
- **Metadata Search**: A text-based search that scans flattened metadata structures.
- **Pagination**: Efficient handling of large snapshot lists using `TablePaginationActions`.

Sources: [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:113-154](), [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:176-204]()

**Theming and Plotting**

Visualizations are responsive and support light/dark modes. The `BigGraphWidgetContent` and `RichDataWidget` both use a custom `Plot` component that applies `darkPlotlyLayoutTemplate` when the dark mode is active.

Sources: [ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx:12-28](), [ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx:30-43]()

## API Integration

The UI communicates with the backend through a REST API that provides endpoints for project management, snapshot access, and dataset operations.

**Core API Routers**

The `LocalServiceComponent` registers several key routers:
- **Projects API**: Created via `create_projects_api(guard)` for core project and dashboard operations.
- **Datasets API**: Provides endpoints for uploading (`/upload`), patching, and retrieving datasets.
- **Prompts & Artifacts API**: Manages LLM prompts and generic artifacts.

Sources: [src/evidently/ui/service/local_service.py:54-62](), [src/evidently/ui/service/api/datasets.py:102-192]()

**Application Bootstrapping**

The service is initialized via `create_app`, which builds the Litestar application using an `AppBuilder` and a `ConfigContext`.

Sources: [src/evidently/ui/service/app.py:17-23](), [src/evidently/ui/service/app.py:57-65]()

---

# Page: Monitoring Dashboard

# Monitoring Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/legacy/ui/assets/index.html](src/evidently/legacy/ui/assets/index.html)
- [src/evidently/nbextension/static/index.js](src/evidently/nbextension/static/index.js)
- [src/evidently/ui/service/assets/index.html](src/evidently/ui/service/assets/index.html)
- [src/evidently/ui/service/assets/static/img/evidently-ai-logo.png](src/evidently/ui/service/assets/static/img/evidently-ai-logo.png)
- [ui/packages/evidently-ui-lib/src/api/index.tsx](ui/packages/evidently-ui-lib/src/api/index.tsx)
- [ui/packages/evidently-ui-lib/src/api/types/index.ts](ui/packages/evidently-ui-lib/src/api/types/index.ts)
- [ui/packages/evidently-ui-lib/src/components/Widgets/WidgetsContent.tsx](ui/packages/evidently-ui-lib/src/components/Widgets/WidgetsContent.tsx)
- [ui/packages/evidently-ui-lib/src/routes-components/snapshotId/index.tsx](ui/packages/evidently-ui-lib/src/routes-components/snapshotId/index.tsx)
- [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx](ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx)
- [ui/packages/evidently-ui-lib/src/standalone/app.tsx](ui/packages/evidently-ui-lib/src/standalone/app.tsx)
- [ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx](ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx)
- [ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx](ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx)
- [ui/service/src/Components/Datasets/DatasetViewer.tsx](ui/service/src/Components/Datasets/DatasetViewer.tsx)
- [ui/service/src/Components/Datasets/Toolbar/Components/DownloadDatasetButton.tsx](ui/service/src/Components/Datasets/Toolbar/Components/DownloadDatasetButton.tsx)
- [ui/service/src/assets/evidently-ai-logo.png](ui/service/src/assets/evidently-ai-logo.png)
- [ui/service/src/main.tsx](ui/service/src/main.tsx)
- [ui/service/tests/visual.spec.ts-snapshots.dvc](ui/service/tests/visual.spec.ts-snapshots.dvc)
- [ui/standalone/src/main.tsx](ui/standalone/src/main.tsx)

</details>



The monitoring dashboard provides a web-based interface for visualizing ML model performance metrics, data drift analysis, and other monitoring data collected by Evidently. This system serves as the primary interface for interactive exploration of monitoring results through configurable panels, charts, and real-time data updates.

For information about setting up monitoring projects and workspaces, see [Data Storage and Project Management](#5.2). For details about automated data collection, see [Real-time Monitoring and Collection](#5.3).

## Dashboard Architecture

The monitoring dashboard follows a multi-layered architecture with a React frontend, RESTful API backend, and flexible data storage options. The UI is built using the `evidently-ui-lib` package, which leverages Material UI (MUI) and Plotly for visualizations.

### Frontend Architecture

```mermaid
graph TB
    subgraph "React Frontend (evidently-ui-lib)"
        A["index.html"] --> B["RouterProvider"]
        B --> C["SnapshotTemplateComponent"]
        C --> D["DashboardContext.Provider"]
        D --> E["SnapshotWidgets"]
        E --> F["WidgetComponent"]
    end
    
    subgraph "Widget Implementations"
        F --> G["BigGraphWidgetContent"]
        F --> H["RichDataWidget"]
        F --> I["TestSuiteWidget"]
        F --> J["CounterWidget"]
    end
    
    subgraph "Visualization Libraries"
        G --> K["Plotly.js"]
        H --> L["MUI Table"]
        H --> K
        I --> L
    end
    
    subgraph "Data Flow"
        M["DashboardInfoModel"] --> C
        N["WidgetInfo"] --> E
    end
    
    style C fill:#f9f9f9
    style E fill:#f9f9f9
    style M fill:#e6f3ff
```

**Dashboard Frontend Components**

The dashboard frontend is initialized in `ui/service/src/main.tsx` using `ReactDOM.createRoot` and `RouterProvider`. The core rendering logic for snapshots resides in `SnapshotTemplateComponent`, which wraps widgets in a `DashboardContext`.

Sources: [ui/service/src/main.tsx:14-25](), [ui/packages/evidently-ui-lib/src/routes-components/snapshotId/index.tsx:13-21](), [ui/packages/evidently-ui-lib/src/components/Widgets/WidgetsContent.tsx:1-20]()

### Backend API Integration

The UI communicates with the backend via an OpenAPI-generated client. Data structures like `ReportModel` and `DashboardInfoModel` are defined in the API layer to ensure type safety between the Python backend and the TypeScript frontend.

Sources: [ui/packages/evidently-ui-lib/src/api/types/index.ts:20-33](), [ui/packages/evidently-ui-lib/src/api/index.tsx:198-219]()

## Dashboard Panel System

The dashboard uses a modular widget system where different visualization types are implemented as separate components.

### Panel Types and Implementation

| Widget Type | Component Implementation | Data Model | Description |
|------------|-------------------------|------------|-------------|
| Plot Panel | `BigGraphWidgetContent` | `AdditionalGraphInfo` | Full-width Plotly charts for time series or distributions. |
| Rich Data | `RichDataWidget` | `RichDataParams` | Combines metrics tables with a sidecar Plotly graph. |
| Test Suite | `TestSuiteWidget` | `TestSuiteWidgetParams` | Displays test results with pass/fail status and severity. |
| Counter | `CounterWidget` | `CounterWidgetParams` | High-level summary statistics. |

Sources: [ui/packages/evidently-ui-lib/src/api/index.tsx:198-219](), [ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx:11-46](), [ui/packages/evidently-ui-lib/src/widgets/RichDataWidget.tsx:24-121]()

### Plot Panel Architecture

The `BigGraphWidgetContent` component serves as the primary container for complex visualizations. It integrates `Plotly` and handles theme switching (dark/light mode).

```mermaid
graph TB
    subgraph "BigGraphWidgetContent"
        A["AdditionalGraphInfo"] --> B["Plotly Data"]
        A --> C["Plotly Layout"]
        
        D["useThemeMode()"] --> E["tOverride"]
        E --> F["darkPlotlyLayoutTemplate"]
        
        B & C & E --> G["Plot Component"]
    end
    
    subgraph "Visual Parameters"
        H["WidgetSize"] --> I["minHeight calculation"]
        I --> G
    end
    
    style G fill:#f9f9f9
    style F fill:#e6f3ff
```

**Plot Panel Implementation Details**

The height of the plot is dynamically calculated based on the `widgetSize` property: `minHeight: 300 + 100 * (1 + props.widgetSize / 2)`.

Sources: [ui/packages/evidently-ui-lib/src/widgets/BigGraphWidgetContent.tsx:33-42](), [ui/packages/evidently-ui-lib/src/api/index.tsx:73-77]()

## Snapshot Management

The `SnapshotsListTemplate` provides the interface for managing, filtering, and sorting evaluation results (snapshots).

### Filtering and Sorting

The UI supports several interactive features for managing large lists of snapshots:
*   **Tag Filtering**: Snapshots can be filtered by tags using the `selectedTags` state.
*   **Metadata Search**: A text-based query system that searches through the `MetadataModel` using `metadataToOneString`.
*   **Timestamp Sorting**: Sorting by execution time in `asc` or `desc` order.
*   **Pagination**: Managed via `TablePagination` with configurable rows per page.

Sources: [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:171-224](), [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:47-60]()

### Snapshot List Data Flow

```mermaid
graph LR
    subgraph "SnapshotsListTemplate"
        A["snapshots: ReportModel[]"] --> B["filteredSnapshotsByTags"]
        B --> C["filteredSnapshotsByMetadata"]
        C --> D["resultSnapshots (Sorted)"]
        D --> E["paginatedSnapshots"]
    end
    
    subgraph "UI Controls"
        F["Autocomplete (Tags)"] --> B
        G["TextField (Metadata)"] --> C
        H["TableSortLabel"] --> D
        I["TablePagination"] --> E
    end
    
    style D fill:#f9f9f9
    style E fill:#e6f3ff
```

Sources: [ui/packages/evidently-ui-lib/src/routes-components/snapshots/index.tsx:188-232]()

## Asset Management and Build System

The dashboard UI is distributed as pre-compiled static assets within the Python package.

### Build Pipeline

| Build Target | Source Directory | Output Location | Purpose |
|-------------|------------------|-----------------|---------|
| Standalone/NB | `ui/standalone/` | `src/evidently/nbextension/static/` | Jupyter notebook and standalone HTML integration. |
| Service UI | `ui/service/` | `src/evidently/ui/service/assets/` | Main monitoring service UI. |
| Legacy UI | `ui/service/` | `src/evidently/legacy/ui/assets/` | Legacy monitoring interface. |

Sources: [src/evidently/ui/service/assets/index.html:14-20](), [src/evidently/legacy/ui/assets/index.html:14-15](), [src/evidently/nbextension/static/index.js:1]()

### Static Asset Integration

The `index.html` file in the service assets preloads specific JS chunks for optimized performance, including `snapshot-view-main` and `index-dashboard-main`.

Sources: [src/evidently/ui/service/assets/index.html:14-20]()

---

# Page: Data Storage and Project Management

# Data Storage and Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/core/datasets.py](src/evidently/core/datasets.py)
- [src/evidently/core/registries/configs.py](src/evidently/core/registries/configs.py)
- [src/evidently/core/report.py](src/evidently/core/report.py)
- [src/evidently/core/serialization.py](src/evidently/core/serialization.py)
- [src/evidently/legacy/ui/api/models.py](src/evidently/legacy/ui/api/models.py)
- [src/evidently/legacy/ui/base.py](src/evidently/legacy/ui/base.py)
- [src/evidently/sdk/models.py](src/evidently/sdk/models.py)
- [src/evidently/ui/__init__.py](src/evidently/ui/__init__.py)
- [src/evidently/ui/service/api/models.py](src/evidently/ui/service/api/models.py)
- [src/evidently/ui/service/base.py](src/evidently/ui/service/base.py)
- [src/evidently/ui/service/demo_projects/reviews.py](src/evidently/ui/service/demo_projects/reviews.py)
- [src/evidently/ui/service/managers/auth.py](src/evidently/ui/service/managers/auth.py)
- [src/evidently/ui/service/storage/local/base.py](src/evidently/ui/service/storage/local/base.py)
- [src/evidently/ui/service/storage/local/watcher.py](src/evidently/ui/service/storage/local/watcher.py)
- [src/evidently/ui/storage/__init__.py](src/evidently/ui/storage/__init__.py)
- [src/evidently/ui/storage/local/__init__.py](src/evidently/ui/storage/local/__init__.py)
- [src/evidently/ui/storage/local/base.py](src/evidently/ui/storage/local/base.py)
- [src/evidently/ui/workspace.py](src/evidently/ui/workspace.py)
- [tests/future/test_ui/__init__.py](tests/future/test_ui/__init__.py)
- [tests/future/test_ui/test_workspace/__init__.py](tests/future/test_ui/test_workspace/__init__.py)
- [tests/future/test_ui/test_workspace/test_local.py](tests/future/test_ui/test_workspace/test_local.py)

</details>



This document covers Evidently's data persistence layer and project management system. It explains how projects, snapshots, dashboards, and datasets are stored and managed across different storage backends including local filesystem, remote API services, and cloud storage.

For information about the monitoring UI and dashboard visualization, see [Monitoring Dashboard](#5.1). For details about real-time monitoring and data collection, see [Real-time Monitoring and Collection](#5.3).

## Storage Architecture Overview

Evidently provides a flexible storage architecture that supports multiple backends through a common interface. The system is built around three core abstractions: workspaces for storage management, projects for organizing work, and snapshots for storing analysis results.

```mermaid
graph TB
    subgraph "Workspace Interface"
        WB["WorkspaceBase (Abstract)"]
    end
    
    subgraph "Storage Implementations"
        LW["Workspace (Local)"]
        RW["RemoteWorkspace"]  
        CW["CloudWorkspace"]
    end
    
    subgraph "Storage Backends"
        LS["LocalState"]
        FSL["FSLocation"]
        API["REST API"]
        CLOUD["Evidently Cloud"]
    end
    
    subgraph "Data Models"
        PM["ProjectModel"]
        SM["SnapshotModel"] 
        DM["DashboardModel"]
        DSM["Dataset"]
    end
    
    WB --> LW
    WB --> RW
    WB --> CW
    
    LW --> LS
    LS --> FSL
    RW --> API
    CW --> CLOUD
    
    LW --> PM
    LW --> SM
    LW --> DM
    RW --> PM
    RW --> SM
    RW --> DM
    CW --> PM
    CW --> SM
    CW --> DM
    CW --> DSM
```

**Storage Architecture Components**

Sources: [src/evidently/ui/workspace.py:267-367](), [src/evidently/ui/storage/local/base.py:32-103]()

## Workspace Types and Storage Backends

The system provides three main workspace implementations, each targeting different deployment scenarios and storage requirements.

### Local Filesystem Storage

The `Workspace` class provides local filesystem-based storage using the `LocalState` implementation [src/evidently/ui/workspace.py:369-373](). Projects are stored as directory structures identified by UUIDs [src/evidently/ui/storage/local/base.py:37-38]().

```mermaid
graph LR
    subgraph "Local Storage Structure"
        ROOT["workspace/"]
        PROJ1["project-uuid-1/"]
        PROJ2["project-uuid-2/"]
        
        subgraph "Project Directory"
            META["metadata.json"]
            DASH["dashboard.json"]
            SNAPS["snapshots/"]
            SNAP1["snapshot-uuid-1.json"]
            SNAP2["snapshot-uuid-2.json"]
        end
    end
    
    ROOT --> PROJ1
    ROOT --> PROJ2
    PROJ1 --> META
    PROJ1 --> DASH
    PROJ1 --> SNAPS
    SNAPS --> SNAP1
    SNAPS --> SNAP2
```

**Local Storage Directory Structure**

| Component | File/Dir Name | Description |
|-----------|--------------|-------------|
| Project Metadata | `metadata.json` | Project configuration and metadata [src/evidently/ui/storage/local/base.py:19]() |
| Dashboard Config | `dashboard.json` | Dashboard panels and layout [src/evidently/ui/storage/local/base.py:20]() |
| Snapshots Dir | `snapshots` | Directory containing run results [src/evidently/ui/storage/local/base.py:21]() |

The `LocalState` class manages the reading and writing of these artifacts using `FSLocation` [src/evidently/ui/storage/local/base.py:33-35](). It includes a `reload_snapshots` method to synchronize the in-memory state with the filesystem [src/evidently/ui/service/storage/local/base.py:131-149]().

Sources: [src/evidently/ui/storage/local/base.py:17-51](), [src/evidently/ui/workspace.py:369-434](), [src/evidently/ui/service/storage/local/base.py:106-165]()

### Remote API Storage

The `RemoteWorkspace` class communicates with a remote Evidently service via REST API [src/evidently/ui/workspace.py:436-440](). It handles authentication via a secret header [src/evidently/ui/workspace.py:448]() and provides programmatic access to remote artifacts.

```mermaid
graph TB
    subgraph "Remote Workspace"
        RW["RemoteWorkspace"]
        RB["RemoteBase"]
    end
    
    subgraph "API Routes"
        PROJ_API["/api/projects"]
        SNAP_API["/api/projects/{project_id}/snapshots"]
        DASH_API["/api/projects/{project_id}/dashboard"]
    end
    
    subgraph "Authentication"
        SECRET["SECRET_HEADER_NAME"]
        VERIFY["verify()"]
    end
    
    RW --> RB
    RW --> SECRET
    RW --> VERIFY
    RW --> PROJ_API
    RW --> SNAP_API
    RW --> DASH_API
```

**Remote API Communication**

Sources: [src/evidently/ui/workspace.py:436-557]()

### Cloud Storage

The `CloudWorkspace` extends `RemoteWorkspace` [src/evidently/ui/workspace.py:559]() and incorporates cloud-specific features such as JWT token management via `ACCESS_TOKEN_COOKIE` [src/evidently/ui/workspace.py:36]() and organization-level project management.

Sources: [src/evidently/ui/workspace.py:559-755]()

## Project Management

Projects are the top-level organizational unit represented by the `Project` class [src/evidently/ui/workspace.py:146](). They group related snapshots and maintain a dashboard configuration.

### Project Operations and Data Model

The `Project` class wraps a `ProjectModel` [src/evidently/ui/workspace.py:164]() and provides methods for lifecycle management:

| Method | Role | Source |
|--------|------|--------|
| `save()` | Persists project metadata changes | [src/evidently/ui/workspace.py:228-233]() |
| `add_snapshot()` | Associates a run with the project | [src/evidently/ui/service/base.py:170-171]() |
| `list_snapshots()` | Retrieves metadata for all project runs | [src/evidently/ui/service/base.py:178-179]() |
| `delete()` | Removes the project and its artifacts | [src/evidently/ui/workspace.py:260-265]() |

```mermaid
graph TD
    subgraph "Code Entities"
        P["Project (Class)"]
        PM["ProjectModel (Pydantic)"]
        WS["WorkspaceBase (Manager)"]
    end

    subgraph "Attributes"
        ID["id: ProjectID"]
        NAME["name: str"]
        DESC["description: str"]
    end

    P -- "wraps" --> PM
    P -- "uses" --> WS
    PM -- "contains" --> ID
    PM -- "contains" --> NAME
    PM -- "contains" --> DESC
```

**Project Entity Relationship**

Sources: [src/evidently/ui/workspace.py:146-265](), [src/evidently/sdk/models.py:98-116]()

## Snapshot Storage and Serialization

Snapshots capture the state of a `Report` or `TestSuite` at a specific point in time [src/evidently/core/report.py:23]().

### Serialization Flow

Snapshots are converted to a `SnapshotModel` [src/evidently/core/serialization.py:24]() and serialized to JSON using `NumpyEncoder` [src/evidently/ui/storage/local/base.py:65]().

```mermaid
graph LR
    subgraph "Snapshot Serialization"
        S["Snapshot Object"]
        M["SnapshotModel"]
        NE["NumpyEncoder"]
        JSON["JSON Blob"]
    end
    
    S -- "to_model()" --> M
    M -- "json.dump()" --> NE
    NE --> JSON
```

**Snapshot Persistence Flow**

Sources: [src/evidently/ui/storage/local/base.py:62-66](), [src/evidently/core/report.py:147-163]()

## Dashboard and Panel Management

Dashboards are configured via the `ProjectDashboard` interface [src/evidently/ui/workspace.py:59](). They consist of tabs and panels that visualize metrics stored in snapshots.

### Dashboard Configuration Entities

| Entity | Class | Purpose |
|--------|-------|---------|
| Dashboard | `DashboardModel` | Container for tabs and panels [src/evidently/sdk/models.py:85]() |
| Tab | `DashboardTabModel` | Logical grouping of panels [src/evidently/sdk/models.py:21]() |
| Panel | `DashboardPanelPlot` | Visual component (plot, counter, etc.) [src/evidently/sdk/models.py:63]() |
| Metric | `PanelMetric` | Data source for a panel [src/evidently/sdk/models.py:36]() |

Sources: [src/evidently/sdk/models.py:21-96](), [src/evidently/ui/workspace.py:59-144]()

## Dataset Management

The SDK provides capabilities to manage datasets independently of snapshots through `RemoteDatasetsManager` [src/evidently/ui/workspace.py:42](). Datasets can be added to projects and retrieved for analysis [tests/future/test_ui/test_workspace/test_local.py:102-145]().

Sources: [src/evidently/core/datasets.py](), [tests/future/test_ui/test_workspace/test_local.py:97-145]()

---

# Page: Real-time Monitoring and Collection

# Real-time Monitoring and Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/cli/demo_project.py](src/evidently/cli/demo_project.py)
- [src/evidently/legacy/utils/sync.py](src/evidently/legacy/utils/sync.py)
- [src/evidently/ui/runner/__init__.py](src/evidently/ui/runner/__init__.py)
- [src/evidently/ui/runner/core.py](src/evidently/ui/runner/core.py)
- [src/evidently/ui/runner/utils.py](src/evidently/ui/runner/utils.py)
- [src/evidently/ui/service/components/tracing.py](src/evidently/ui/service/components/tracing.py)
- [src/evidently/ui/service/demo_projects/__init__.py](src/evidently/ui/service/demo_projects/__init__.py)
- [src/evidently/ui/service/managers/datasets.py](src/evidently/ui/service/managers/datasets.py)
- [src/evidently/ui/service/tracing/api.py](src/evidently/ui/service/tracing/api.py)
- [src/evidently/ui/service/tracing/storage/base.py](src/evidently/ui/service/tracing/storage/base.py)
- [src/evidently/ui/service/tracing/storage/file.py](src/evidently/ui/service/tracing/storage/file.py)
- [src/evidently/ui/service/tracing/storage/sql.py](src/evidently/ui/service/tracing/storage/sql.py)
- [tests/collector/conftest.py](tests/collector/conftest.py)
- [tests/collector/test_app.py](tests/collector/test_app.py)
- [tests/ui/conftest.py](tests/ui/conftest.py)
- [tests/ui/test_app.py](tests/ui/test_app.py)
- [ui/packages/evidently-ui-lib/src/components/Traces/DialogViewer/components/Message.tsx](ui/packages/evidently-ui-lib/src/components/Traces/DialogViewer/components/Message.tsx)
- [ui/packages/evidently-ui-lib/src/components/Traces/DialogViewer/components/SessionCardContent.tsx](ui/packages/evidently-ui-lib/src/components/Traces/DialogViewer/components/SessionCardContent.tsx)
- [ui/packages/evidently-ui-lib/src/components/Traces/DialogViewer/components/TraceComponent.tsx](ui/packages/evidently-ui-lib/src/components/Traces/DialogViewer/components/TraceComponent.tsx)

</details>



This document covers Evidently's real-time data collection, monitoring, and tracing capabilities. The system enables continuous monitoring by automatically collecting data via the collector service, applying triggers for automated report generation, and integrating OpenTelemetry-based tracing for agentic systems and LLM applications.

## Collector Service Architecture

The collector service provides a REST API-based system for continuous data monitoring. It consists of configuration management, trigger systems, data storage, and integration with the broader Evidently monitoring infrastructure.

```mermaid
graph TB
    subgraph "Collector Service API"
        A["CollectorServiceConfig"]
        B["check_snapshots_factory()"]
    end
    
    subgraph "Individual Collectors"
        D["CollectorConfig"]
        E["ReportConfig"]
        F["Trigger Systems"]
        G["CollectorStorage"]
    end
    
    subgraph "Trigger Types"
        H["RowsCountTrigger"]
        I["IntervalTrigger"] 
        J["RowsCountOrIntervalTrigger"]
    end
    
    subgraph "Integration Points"
        K["WorkspaceView"]
        L["Project Management"]
        M["Snapshot Creation"]
    end
    
    A --> D
    D --> E
    D --> F
    D --> G
    F --> H
    F --> I
    F --> J
    
    B --> D
    D --> K
    K --> L
    B --> M
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
    style F fill:#e1f5fe
```

**Collector Service Architecture Overview**

The collector service manages multiple individual collectors. The `check_snapshots_factory` function in `evidently.legacy.collector.app` [tests/collector/test_app.py:10]() is the primary orchestrator that evaluates triggers and generates snapshots.

Sources: [tests/collector/test_app.py:10-15](), [tests/collector/test_app.py:22-25]()

## Tracing and OpenTelemetry Integration

Evidently supports real-time tracing for agentic systems using the OpenTelemetry (OTLP) protocol. This allows for monitoring LLM interactions, tool calls, and complex multi-step agent workflows.

### Tracing Storage and Models
Traces are stored using implementations of the `TracingStorage` abstract base class [src/evidently/ui/service/tracing/storage/base.py:43](). The system supports two primary storage backends:
1. **SQL Storage**: `SQLTracingStorage` uses SQLAlchemy to store spans in a `trace_spans` table [src/evidently/ui/service/tracing/storage/sql.py:37-72]().
2. **File Storage**: `FileTracingStorage` stores traces as JSONL files within the workspace directory structure [src/evidently/ui/service/tracing/storage/file.py:101-132]().

### Data Flow for Traces
Traces are ingested via the `/api/tracing/` endpoint which accepts OTLP protobuf data.

```mermaid
sequenceDiagram
    participant App as Agentic System (OTLP Client)
    participant API as Tracing API (litestar)
    participant Storage as TracingStorage (SQL/File)
    participant UI as Evidently UI
    
    App->>API: POST /api/tracing/ (ExportTraceServiceRequest)
    API->>Storage: save(export_id, service_name, message)
    Storage->>Storage: Convert Protobuf to TraceModel
    Storage-->>API: Success
    API-->>App: ExportTraceServiceResponse
    
    UI->>API: GET /api/tracing/list?export_id={id}
    API->>Storage: read_traces_with_filter()
    Storage-->>UI: List[TraceModel]
```

**Trace Ingestion and Retrieval Flow**

The ingestion logic in `src/evidently/ui/service/tracing/api.py` [src/evidently/ui/service/tracing/api.py:36-62]() extracts the `evidently.export_id` from resource attributes to route traces to the correct dataset.

Sources: [src/evidently/ui/service/tracing/storage/base.py:18-32](), [src/evidently/ui/service/tracing/storage/sql.py:89-130](), [src/evidently/ui/service/tracing/api.py:36-62]()

## Agentic System Tracing and Feedback

For agentic systems, Evidently provides specific features to handle sessions, users, and human-in-the-loop feedback.

### Session Management
Traces can be grouped by `session_id` or `user_id`. The `trace_sessions` endpoint [src/evidently/ui/service/tracing/api.py:119-158]() applies grouping logic based on `DatasetTracingParams`.

### Human Feedback
The system allows attaching feedback to specific traces via the `add_human_feedback` endpoint [src/evidently/ui/service/tracing/api.py:166-198](). This feedback is stored alongside the trace data and can be used as target labels for evaluating LLM performance.

| Component | Class/Function | Role |
|-----------|----------------|------|
| **Feedback Model** | `HumanFeedbackModel` | Defines `label` and `comment` [src/evidently/ui/service/tracing/storage/base.py:35]() |
| **Storage API** | `TracingStorage.add_feedback` | Persists feedback to the backend [src/evidently/ui/service/tracing/storage/base.py:89]() |
| **Metadata Update** | `DatasetManager.update_dataset_tracing_metadata` | Updates session fields and split times [src/evidently/ui/service/tracing/api.py:116]() |

Sources: [src/evidently/ui/service/tracing/api.py:119-158](), [src/evidently/ui/service/tracing/api.py:166-198](), [src/evidently/ui/service/tracing/storage/base.py:35-40]()

## Service Runner and Scheduled Evaluations

The `EvidentlyUIRunner` provides a programmatic way to manage the UI service and its background processes, including scheduled evaluations.

### Runner Lifecycle
The runner manages the lifecycle of the UI service process using `subprocess.Popen` [src/evidently/ui/runner/core.py:118](). It includes health check mechanisms [src/evidently/ui/runner/utils.py:8-16]() and graceful termination [src/evidently/ui/runner/utils.py:34-54]().

```mermaid
graph LR
    subgraph "EvidentlyUIRunnerImpl"
        R["run(force=True)"]
        S["_stop_service()"]
        H["is_service_running()"]
    end
    
    subgraph "Process Management"
        P["subprocess.Popen"]
        T["terminate_process()"]
        HC["call_service_healt_check()"]
    end
    
    R --> S
    S --> T
    R --> P
    H --> HC
```

**Service Runner Process Management**

Sources: [src/evidently/ui/runner/core.py:185-204](), [src/evidently/ui/runner/utils.py:19-31](), [src/evidently/ui/runner/utils.py:34-48]()

## Integration with Monitoring Dashboard

Real-time collection and tracing are surfaced in the UI through specialized components.

- **ServicePage**: A utility to construct deep-link URLs to specific reports, datasets, or traces [src/evidently/ui/runner/core.py:29-83]().
- **TracingComponent**: Integrates the tracing API routes into the main UI service [src/evidently/ui/service/components/tracing.py:25-35]().
- **Demo Projects**: The `demo_project` CLI command allows users to quickly initialize workspaces with real-time monitoring examples like "bikes" or "reviews" [src/evidently/cli/demo_project.py:17-38]().

Sources: [src/evidently/ui/runner/core.py:60-83](), [src/evidently/ui/service/components/tracing.py:30-35](), [src/evidently/cli/demo_project.py:17-38]()

---

# Page: Next-Generation APIs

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

# Page: Future Metrics System

# Future Metrics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cookbook/recsys_metrics.ipynb](examples/cookbook/recsys_metrics.ipynb)
- [examples/future_examples/future_dashboads.ipynb](examples/future_examples/future_dashboads.ipynb)
- [examples/future_examples/list_metrics.ipynb](examples/future_examples/list_metrics.ipynb)
- [examples/future_examples/metric_workbench.ipynb](examples/future_examples/metric_workbench.ipynb)
- [src/evidently/core/metric_types.py](src/evidently/core/metric_types.py)
- [src/evidently/core/registries/metrics.py](src/evidently/core/registries/metrics.py)
- [src/evidently/core/registries/presets.py](src/evidently/core/registries/presets.py)
- [src/evidently/future/__init__.py](src/evidently/future/__init__.py)
- [src/evidently/future/datasets.py](src/evidently/future/datasets.py)
- [src/evidently/future/descriptors/__init__.py](src/evidently/future/descriptors/__init__.py)
- [src/evidently/future/generators/__init__.py](src/evidently/future/generators/__init__.py)
- [src/evidently/future/metric_types.py](src/evidently/future/metric_types.py)
- [src/evidently/future/metrics/__init__.py](src/evidently/future/metrics/__init__.py)
- [src/evidently/future/presets/__init__.py](src/evidently/future/presets/__init__.py)
- [src/evidently/future/report.py](src/evidently/future/report.py)
- [src/evidently/future/tests/__init__.py](src/evidently/future/tests/__init__.py)
- [src/evidently/metrics/__init__.py](src/evidently/metrics/__init__.py)
- [src/evidently/metrics/column_statistics.py](src/evidently/metrics/column_statistics.py)
- [src/evidently/metrics/recsys.py](src/evidently/metrics/recsys.py)
- [src/evidently/metrics/row_test_summary.py](src/evidently/metrics/row_test_summary.py)
- [src/evidently/presets/__init__.py](src/evidently/presets/__init__.py)
- [src/evidently/presets/dataset_stats.py](src/evidently/presets/dataset_stats.py)
- [src/evidently/presets/recsys.py](src/evidently/presets/recsys.py)
- [tests/future/metrics/all_metrics_tests.py](tests/future/metrics/all_metrics_tests.py)
- [tests/future/metrics/test_test_fields.py](tests/future/metrics/test_test_fields.py)
- [tests/future/presets/test_serialization.py](tests/future/presets/test_serialization.py)
- [tests/future/presets/test_test_fields.py](tests/future/presets/test_test_fields.py)
- [tests/future/test_data_definition.py](tests/future/test_data_definition.py)

</details>



This document describes Evidently's next-generation metrics API, which provides improved type safety, better composability, and enhanced testing integration compared to the legacy metrics system. The future metrics system is built around core abstractions in `evidently.core.*` and offers a more structured approach to metric definition, execution, and result handling.

For information about the current legacy metrics system, see [Creating Custom Metrics and Tests](#9.1). For details about the overall architectural evolution, see [Core Architecture and Internals](#9.2).

## Core Architecture

The future metrics system is organized around several key abstractions that provide better separation of concerns and improved extensibility.

```mermaid
graph TB
    subgraph "API Layer"
        Future["evidently.future.*"]
        Core["evidently.core.*"]
    end
    
    subgraph "Data Abstraction"
        Dataset["Dataset"]
        DataDefinition["DataDefinition"]
        DatasetColumn["DatasetColumn"]
        Descriptor["Descriptor"]
    end
    
    subgraph "Metric Types"
        Metric["Metric"]
        SingleValueMetric["SingleValueMetric"]
        MetricResult["MetricResult"]
        SingleValue["SingleValue"]
    end
    
    subgraph "Execution Engine"
        MetricCalculation["MetricCalculation"]
        SingleValueCalculation["SingleValueCalculation"]
        Context["Context"]
    end
    
    subgraph "Testing Framework"
        BoundTest["BoundTest"]
        TestResult["TestResult"]
        MetricTests["MetricTests"]
    end
    
    Future --> Core
    Core --> Dataset
    Core --> Metric
    Dataset --> DataDefinition
    Dataset --> DatasetColumn
    Metric --> MetricCalculation
    MetricCalculation --> Context
    Metric --> BoundTest
    SingleValueMetric --> SingleValueCalculation
    SingleValueCalculation --> SingleValue
```

**Core Metrics System Architecture**

The system provides a clean separation between metric definitions (`Metric`), their implementations (`MetricCalculation`), and the execution context (`Context`). Metric results are encapsulated in `MetricResult` objects which can contain structured data and visualizations.

Sources: [src/evidently/future/metric_types.py:1-2](), [src/evidently/future/report.py:1-2](), [src/evidently/core/metric_types.py:165-185](), [src/evidently/core/metric_types.py:321-340]()

## Dataset and Data Handling

The future system introduces enhanced data handling through the `Dataset` class and `DataDefinition`, providing better type safety and feature management.

```mermaid
graph LR
    subgraph "Data Input"
        DataFrame["pd.DataFrame"]
        RawData["Raw Data"]
    end
    
    subgraph "Data Definition"
        DataDefinition["DataDefinition"]
        NumericalCols["numerical_columns"]
        CategoricalCols["categorical_columns"]
        TextCols["text_columns"]
        TaskDef["Task Definitions"]
    end
    
    subgraph "Dataset Creation"
        Dataset["Dataset"]
        Descriptors["Descriptors"]
        EnhancedDF["Enhanced DataFrame"]
    end
    
    subgraph "Task Types"
        BinaryClassification["BinaryClassification"]
        Regression["Regression"]
    end
    
    DataFrame --> Dataset
    RawData --> Dataset
    DataDefinition --> Dataset
    NumericalCols --> DataDefinition
    CategoricalCols --> DataDefinition
    TextCols --> DataDefinition
    TaskDef --> DataDefinition
    BinaryClassification --> TaskDef
    Regression --> TaskDef
    Descriptors --> Dataset
    Dataset --> EnhancedDF
```

**Dataset Creation and Enhancement Pipeline**

The `Dataset.from_pandas()` method creates enhanced datasets with rich metadata and feature engineering capabilities via descriptors.

| Component | Purpose | Key Methods / Classes |
|-----------|---------|-------------|
| `Dataset` | Enhanced data container | `from_pandas()`, `column()`, `as_dataframe()` |
| `DataDefinition` | Column type and task specification | `numerical_columns`, `categorical_columns`, `classification`, `regression` |
| `Descriptor` | Feature engineering/Extraction | `TextLength`, `generate_data()` |
| `DatasetColumn` | Typed column container | Data access with `ColumnType` info |

Sources: [examples/future_examples/list_metrics.ipynb:47-61](), [src/evidently/core/datasets.py:10-15](), [tests/future/test_data_definition.py:121-143]()

## Metric Definition and Implementation

The future system uses a two-part design where metric definitions are separate from their implementations, enabling better testing and modularity.

```mermaid
graph TB
    subgraph "Metric Definitions"
        Metric["Metric"]
        SingleValueMetric["SingleValueMetric"]
        StatisticsMetric["StatisticsMetric"]
    end
    
    subgraph "Metric Implementations"
        MetricCalculationBase["MetricCalculationBase"]
        SingleValueCalculation["SingleValueCalculation[T]"]
        StatisticsCalculation["StatisticsCalculation"]
    end
    
    subgraph "Results"
        MetricResult["MetricResult"]
        SingleValue["SingleValue"]
        Widget["Widget"]
    end
    
    subgraph "Testing"
        DefaultTests["_default_tests()"]
        RefTests["_default_tests_with_reference()"]
        BoundTest["BoundTest"]
    end
    
    Metric --> MetricCalculationBase
    SingleValueMetric --> SingleValueCalculation
    StatisticsMetric --> StatisticsCalculation
    MetricCalculationBase --> MetricResult
    SingleValueCalculation --> SingleValue
    SingleValue --> Widget
    SingleValueMetric --> DefaultTests
    SingleValueMetric --> RefTests
    DefaultTests --> BoundTest
    RefTests --> BoundTest
```

**Metric Definition and Implementation Structure**

Metrics define their interface and default tests, while implementations (Calculations) handle the actual computation and visualization. For example, `MeanValue` inherits from `StatisticsMetric`, and its logic is in `MeanValueCalculation`.

Sources: [src/evidently/metrics/column_statistics.py:93-129](), [src/evidently/metrics/column_statistics.py:149-166](), [src/evidently/core/metric_types.py:321-340]()

### Fingerprint System

The system utilizes a `Fingerprint` mechanism to uniquely identify metric instances and their results. This is critical for serialization and linking tests to specific metrics.

Sources: [src/evidently/core/metric_types.py:49-50](), [src/evidently/metrics/column_statistics.py:95]()

## Testing Integration

The future metrics system provides built-in testing capabilities that are tightly integrated with metric definitions. Tests are "bound" to metrics using fingerprints.

```mermaid
graph LR
    subgraph "Test Definition"
        MetricWithTests["Metric + Tests"]
        DefaultTests["Default Tests"]
        CustomTests["Custom Tests"]
    end
    
    subgraph "Test Types"
        NumericalTests["Numerical Tests"]
        ReferenceTests["Reference Tests"]
        StatusTests["TestStatus"]
    end
    
    subgraph "Test Execution"
        BoundTest["BoundTest"]
        MetricTestResult["MetricTestResult"]
        PassFail["SUCCESS/FAIL/WARNING"]
    end
    
    subgraph "Test Functions"
        eq["eq()"]
        lt["lt()"]
        lte["lte()"]
        gt["gt()"]
        gte["gte()"]
    end
    
    MetricWithTests --> BoundTest
    DefaultTests --> BoundTest
    CustomTests --> BoundTest
    NumericalTests --> eq
    NumericalTests --> lt
    NumericalTests --> lte
    ReferenceTests --> gt
    ReferenceTests --> gte
    BoundTest --> MetricTestResult
    MetricTestResult --> PassFail
```

**Testing Framework Structure**

Tests can be defined at the metric level or applied to specific metric results, with support for reference-based comparisons using `Reference`.

| Test Type | Purpose | Example |
|-----------|---------|---------|
| Value Tests | Direct value comparison | `tests=[lte(0.5)]` |
| Reference Tests | Compare with reference data | `tests=[eq(Reference(relative=0.1))]` |
| Bound Tests | Test instance tied to metric | `BoundTest` |

Sources: [src/evidently/metrics/column_statistics.py:94-95](), [tests/future/metrics/all_metrics_tests.py:130-142](), [src/evidently/core/metric_types.py:184-185]()

## Report Generation and Execution

The future system leverages a `Context` object to manage the lifecycle of metric execution and data access.

```mermaid
graph TB
    subgraph "Report Creation"
        Report["Report([metrics])"]
        MetricList["List[Metric]"]
        Presets["Presets"]
    end
    
    subgraph "Data Input"
        CurrentData["Current Dataset"]
        ReferenceData["Reference Dataset"]
    end
    
    subgraph "Execution"
        ReportRun["report.run()"]
        Context["Context"]
        MetricCalculation["MetricCalculation.calculate()"]
    end
    
    subgraph "Results"
        Snapshot["Snapshot"]
        MetricResult["MetricResult"]
        MetricTestResult["MetricTestResult"]
        BaseWidgetInfo["BaseWidgetInfo"]
    end
    
    MetricList --> Report
    Presets --> Report
    Report --> ReportRun
    CurrentData --> ReportRun
    ReferenceData --> ReportRun
    ReportRun --> Context
    Context --> MetricCalculation
    MetricCalculation --> Snapshot
    Snapshot --> MetricResult
    MetricResult --> MetricTestResult
    MetricResult --> BaseWidgetInfo
```

**Report Generation Pipeline**

Reports orchestrate metric execution via the `Context`. The `Context` provides methods like `get_metric_result` and `init_dataset` to manage state during a run.

Sources: [src/evidently/core/metric_types.py:113-119](), [examples/future_examples/list_metrics.ipynb:197-203](), [src/evidently/core/metric_types.py:182-183]()

## Preset System

The future system includes enhanced presets that provide comprehensive metric collections. Presets like `ValueStats` can dynamically generate metrics based on column types.

| Preset | Description | Key Components |
|--------|-------------|----------------|
| `ValueStats` | Descriptive stats for a single column | `MeanValue`, `StdValue`, `QuantileValue` |
| `DataSummaryPreset` | Overall dataset statistics | `RowCount`, `ColumnCount`, `MissingValueCount` |

Sources: [src/evidently/presets/dataset_stats.py:52-59](), [src/evidently/presets/dataset_stats.py:135-154](), [src/evidently/core/registries/presets.py:4-6]()

## Core Registries and Serialization

The system relies on registries to manage the mapping between class names and serialized type aliases, ensuring cross-version compatibility and correct polymorphic deserialization.

*   **Metric Registry**: Maps metrics like `evidently.metrics.classification.Accuracy` to aliases like `evidently:metric_v2:Accuracy`.
*   **Metric Result Registry**: Handles polymorphic results using `PolymorphicModel`.
*   **Compatibility**: The `snapshot_v2_to_v1` (internal logic) and `AutoAliasMixin` facilitate the transition between legacy and future formats.

Sources: [src/evidently/core/registries/metrics.py:6-12](), [src/evidently/core/metric_types.py:165-176](), [src/evidently/pydantic_utils.py:47-51]()

## Migration and Compatibility

The `evidently.future.*` modules serve as compatibility wrappers that re-export functionality from `evidently.core.*`.

```python
# src/evidently/future/metric_types.py
from evidently.core.metric_types import * 

# src/evidently/future/report.py
from evidently.core.report import *
```

This allows users to gradually adopt the new API patterns while the core logic resides in the `core` package.

Sources: [src/evidently/future/metric_types.py:1-2](), [src/evidently/future/report.py:1-2](), [src/evidently/future/datasets.py:1-2]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/cli/__init__.py](src/evidently/cli/__init__.py)
- [src/evidently/cli/legacy_ui.py](src/evidently/cli/legacy_ui.py)
- [src/evidently/cli/main.py](src/evidently/cli/main.py)
- [src/evidently/cli/report.py](src/evidently/cli/report.py)
- [src/evidently/cli/ui.py](src/evidently/cli/ui.py)
- [src/evidently/cli/utils.py](src/evidently/cli/utils.py)
- [src/evidently/core/_utils.py](src/evidently/core/_utils.py)
- [src/evidently/legacy/calculations/utils.py](src/evidently/legacy/calculations/utils.py)
- [src/evidently/legacy/metrics/data_quality/dataset_correlations_metric.py](src/evidently/legacy/metrics/data_quality/dataset_correlations_metric.py)
- [src/evidently/legacy/metrics/recsys/precision_recall_k.py](src/evidently/legacy/metrics/recsys/precision_recall_k.py)
- [src/evidently/legacy/metrics/regression_performance/error_normality.py](src/evidently/legacy/metrics/regression_performance/error_normality.py)
- [src/evidently/tests/descriptors.py](src/evidently/tests/descriptors.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/cli/test_ui.py](tests/cli/test_ui.py)
- [tests/future/descriptors/test_conditions.py](tests/future/descriptors/test_conditions.py)
- [tests/ui/__init__.py](tests/ui/__init__.py)
- [tests/ui/test_demo_project.py](tests/ui/test_demo_project.py)

</details>



The Command Line Interface (CLI) provides technical users with direct access to Evidently's core functionality, including report generation, monitoring UI management, and workspace operations. Built on the `typer` framework, the CLI serves as a bridge between the terminal environment and the underlying Python evaluation engine.

## CLI Architecture and Entry Points

The CLI entry point is defined in `src/evidently/cli/__init__.py`, which aggregates commands from specialized modules. The application is initialized as a `Typer` instance in `src/evidently/cli/main.py`.

```mermaid
graph TD
    subgraph "CLI Command Registry [src/evidently/cli/main.py]"
        Main["app = Typer()"]
    end

    subgraph "Command Implementations"
        UI["ui() [cli/ui.py]"]
        Report["run_report() [cli/report.py]"]
        Demo["generate_demo_project() [cli/demo_project.py]"]
        Migrate["migrate() [cli/migrate.py]"]
    end

    Main -->|"@app.command('ui')"| UI
    Main -->|"@app.command('report')"| Report
    Main -->|"@app.command('demo_project')"| Demo
    Main -->|"@app.command('migrate')"| Migrate

    subgraph "Execution Context"
        UI -->|"invokes"| RunUI["evidently.ui.service.app.run()"]
        Report -->|"invokes"| ReportRun["evidently.Report.run()"]
    end
```

Sources: [src/evidently/cli/__init__.py:4-10](), [src/evidently/cli/main.py:3-16]()

## UI Service Management

The `evidently ui` command launches the monitoring service. It supports both local workspace management and background initialization of demo projects.

### Command Options
| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--host` | `str` | `127.0.0.1` | Service host address |
| `--port` | `int` | `8000` | Service port |
| `--workspace` | `str` | `workspace` | Path to the local workspace directory |
| `--demo-projects` | `str` | `""` | Comma-separated list of demo projects to initialize |
| `--secret` | `str` | `None` | Secret key for authenticated write operations |
| `--conf-path` | `str` | `None` | Path to a configuration file |

### Demo Project Initialization
When `--demo-projects` is provided, the CLI spawns a daemon thread `_create_demo_projects_task` that polls the service's `/api/version` endpoint. Once the server is healthy, it uses `RemoteWorkspace` to inject demo snapshots.

```mermaid
sequenceDiagram
    participant CLI as cli.ui.ui()
    participant Thread as _create_demo_projects_task
    participant Server as UI Service (Litestar)
    participant WS as RemoteWorkspace

    CLI->>Server: Start Service (run)
    CLI->>Thread: Start Daemon Thread
    loop Polling
        Thread->>Server: GET /api/version
    end
    Server-->>Thread: 200 OK
    Thread->>WS: init(base_url, secret)
    Thread->>WS: list_projects()
    alt Project Missing
        Thread->>WS: demo_project.create(ws)
    end
```
Sources: [src/evidently/cli/ui.py:40-85](), [src/evidently/cli/ui.py:88-133]()

## Report Generation via CLI

The `evidently report` command allows users to execute `Report` objects using configuration files (JSON or Python) without writing a full script.

### Data Flow and Configuration
The CLI uses `load_config` to resolve a `ReportConfig` object, which inherits from `evidently.cli.utils._Config`. This config defines the metrics, descriptors, and metadata for the run.

```mermaid
graph LR
    subgraph "Input Resolution [src/evidently/cli/utils.py]"
        URI["_URI Class"]
        URI -->|"load_dataset()"| DS["Dataset"]
        URI -->|"upload_snapshot()"| Target["Local File / Remote WS"]
    end

    subgraph "Report Lifecycle [src/evidently/cli/report.py]"
        Config["ReportConfig"] -->|"to_report()"| R["Report Object"]
        DS -->|"run(input, reference)"| R
        R -->|"produces"| S["Snapshot"]
    end

    S --> Target
```

### CLI Arguments for Reports
- `config_path`: Path to a JSON or `.py` file defining the `ReportConfig`.
- `input`: URI for the current dataset (local path, `http://`, or `cloud://`).
- `output`: URI for the resulting snapshot.
- `--reference-path`: Optional URI for the reference dataset.
- `--test-summary`: If enabled, prints a colored summary of test results to the terminal using `TestStatus` levels.

Sources: [src/evidently/cli/report.py:26-48](), [src/evidently/cli/report.py:79-97](), [src/evidently/cli/utils.py:22-86]()

## Configuration Loading Logic

The CLI supports flexible configuration via the `load_config` utility in `src/evidently/cli/utils.py`. It can load Pydantic-based configurations from:
1.  **JSON Files**: Standard `BaseModel.parse_obj` logic.
2.  **Python Modules**: Uses `importlib.util.spec_from_file_location` to dynamically load a script and extract an object matching the expected type (e.g., `ReportConfig`).

If a colon `:` is present in the path (e.g., `config.py:my_config`), the CLI specifically extracts that attribute from the module.

Sources: [src/evidently/cli/utils.py:102-137]()

## Terminal Feedback and Status

For commands that involve testing (like `report --test-summary`), the CLI provides visual feedback using `typer.secho` based on the `TestStatus` enum:

| Status | Color | Impact |
| :--- | :--- | :--- |
| `SUCCESS` | Green | No action |
| `WARNING` | Yellow | Terminal warning |
| `FAIL` / `ERROR` | Red | CLI exits with `code=1` |
| `SKIPPED` | White | Informational |

Sources: [src/evidently/cli/report.py:106-126]()

---

# Page: Deployment and CI/CD

# Deployment and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/share-actions/generate-api-reference/action.yml](.github/share-actions/generate-api-reference/action.yml)
- [.github/share-actions/get-bikes-dataset-cached/action.yml](.github/share-actions/get-bikes-dataset-cached/action.yml)
- [.github/share-actions/get-scipy-datasets/action.yml](.github/share-actions/get-scipy-datasets/action.yml)
- [.github/share-actions/ui-node-pnpm-install/action.yml](.github/share-actions/ui-node-pnpm-install/action.yml)
- [.github/share-actions/ui-types-from-backend/action.yml](.github/share-actions/ui-types-from-backend/action.yml)
- [.github/workflows/deploy-artifacts-to-github-pages.yml](.github/workflows/deploy-artifacts-to-github-pages.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [docker/Dockerfile.service](docker/Dockerfile.service)
- [docker/Dockerfile.service.dev](docker/Dockerfile.service.dev)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.min.txt](requirements.min.txt)
- [src/evidently/ui/utils.py](src/evidently/ui/utils.py)
- [tests/test_setup.py](tests/test_setup.py)

</details>



This document covers the deployment and continuous integration/continuous deployment (CI/CD) infrastructure for Evidently. It details the automated build pipelines, Docker containerization, package distribution, and release management processes.

For information about the command line interface for local development and deployment operations, see [Command Line Interface](#7). For development setup and contribution workflows, see [Developer Guide](#9).

## CI/CD Pipeline Architecture

Evidently uses GitHub Actions for all CI/CD operations, with multiple specialized workflows handling different aspects of the build and deployment process.

```mermaid
graph TB
    subgraph "Trigger Events"
        A["push_to_main"]
        B["pull_request"]
        C["tag_push (v**)"]
        D["schedule_daily"]
        E["manual_dispatch"]
    end
    
    subgraph "CI Workflows [.github/workflows/]"
        F["main.yml"]
        G["ui.yml"] 
        H["examples.yml"]
    end
    
    subgraph "Release & Deployment"
        I["release.yml"]
        J["docker.yml"]
        K["deploy-artifacts-to-github-pages.yml"]
    end
    
    subgraph "Build Outputs"
        L["PyPI Package"]
        M["Docker Images"]
        N["GitHub Releases"]
        O["API Reference (GH Pages)"]
    end
    
    A --> F
    B --> F
    B --> G
    C --> I
    D --> H
    E --> J
    F --> K
    
    I --> L
    I --> M
    I --> N
    I --> O
    J --> M
    K --> O
```

**Main CI/CD Pipeline Architecture**

The system implements a multi-stage pipeline with the following key workflows:

- **`main.yml`**: Primary CI pipeline for Python code testing, linting, and building [.github/workflows/main.yml:1-187]().
- **`ui.yml`**: UI-specific testing, type checking, and asset building [.github/workflows/ui.yml:1-238]().
- **`release.yml`**: Automated release to PyPI and Docker Hub on version tags [.github/workflows/release.yml:1-181]().
- **`docker.yml`**: Manual Docker image publishing [.github/workflows/docker.yml:1-26]().
- **`examples.yml`**: Daily testing of example notebooks [.github/workflows/examples.yml:1-52]().
- **`deploy-artifacts-to-github-pages.yml`**: Deploys documentation and test reports [.github/workflows/deploy-artifacts-to-github-pages.yml:1-87]().

For details, see [CI/CD Pipelines](#8.1).

Sources: [.github/workflows/main.yml:1-187](), [.github/workflows/release.yml:1-181](), [.github/workflows/examples.yml:1-52](), [.github/workflows/docker.yml:1-26](), [.github/workflows/deploy-artifacts-to-github-pages.yml:1-87]()

## Docker and Production Deployment

Evidently provides official Docker images for the monitoring service. The build process uses `docker/Dockerfile.service` as the primary production target.

```mermaid
graph LR
    subgraph "Source Entities"
        PY["pyproject.toml"]
        SRC["src/evidently"]
        APP["app/ (Working Dir)"]
    end

    subgraph "Docker Build Process [Dockerfile.service]"
        B1["FROM python:3.11-slim"]
        B2["pip install .[sql]"]
        B3["ENTRYPOINT evidently ui"]
    end

    subgraph "Deployment Environments"
        D1["Local Docker"]
        D2["Kubernetes / Cloud"]
        D3["Docker Hub (evidently/evidently-service)"]
    end

    PY --> B2
    SRC --> B2
    B1 --> B2
    B2 --> B3
    B3 --> D1
    B3 --> D2
    B3 --> D3
```

**Docker Build and Deployment Flow**

### Docker Configuration
- **Production Image**: Uses `python:3.11-slim-bookworm` as the base [docker/Dockerfile.service:1](). It installs the package with extras like `[sql]` for database support [docker/Dockerfile.service:5-25]().
- **Entrypoint**: The container runs `evidently ui --host 0.0.0.0` by default [docker/Dockerfile.service:32]().
- **Development Image**: A separate `docker/Dockerfile.service.dev` exists for local testing with build tools included [docker/Dockerfile.service.dev:1-30]().

### Deployment Links
The UI utility functions provide templates for generating links to running services and reports, which are often used in CI/CD comments or internal dashboards [src/evidently/ui/utils.py:78-138]().

Sources: [docker/Dockerfile.service:1-33](), [docker/Dockerfile.service.dev:1-31](), [src/evidently/ui/utils.py:78-138]()

## Release Management

The release process is triggered by pushing a version tag (e.g., `v0.5.0`). 

1. **Version Verification**: The `check` job ensures the Git tag matches the version in `src/evidently/_version.py` [.github/workflows/release.yml:20-29]().
2. **Distribution**: Uses `uv build` to create binary wheels and source tarballs [.github/workflows/release.yml:43-46]().
3. **Publishing**: 
    - **PyPI**: Published via `pypa/gh-action-pypi-publish` [.github/workflows/release.yml:72-73]().
    - **Docker Hub**: Multi-platform images (`linux/amd64`, `linux/arm64`) are pushed to `evidently/evidently-service` [.github/workflows/release.yml:108-111]().
4. **Documentation**: Triggers the API reference generation and deployment to GitHub Pages [.github/workflows/release.yml:113-158]().

Sources: [.github/workflows/release.yml:1-181](), [src/evidently/_version.py]()

## API Reference Generation

Evidently maintains technical documentation via automated API reference generation. This process uses `pdoc` to extract documentation from the Python source code and applies a custom theme.

- **Automation**: The `generate-api-reference` job runs during releases and CI [.github/workflows/release.yml:113-133]().
- **Deployment**: Artifacts are uploaded and deployed to the `gh-pages` branch [.github/workflows/deploy-artifacts-to-github-pages.yml:24-31]().

For details, see [API Reference Generation](#8.2).

Sources: [.github/workflows/release.yml:113-158](), [.github/workflows/deploy-artifacts-to-github-pages.yml:1-87]()

## Dependency Specifications

The project maintains separate requirement files to ensure stability across different environments:

- **`requirements.min.txt`**: Defines the absolute minimum versions for core functionality, including `pandas`, `scikit-learn`, and `pydantic` [requirements.min.txt:1-37]().
- **`requirements.dev.txt`**: Includes testing and linting tools like `pytest`, `mypy`, and `ruff` [requirements.dev.txt:1-30]().

Sources: [requirements.min.txt:1-37](), [requirements.dev.txt:1-30]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/jupyter-to-html.sh](.github/scripts/jupyter-to-html.sh)
- [.github/scripts/transform-jupyter-python.mjs](.github/scripts/transform-jupyter-python.mjs)
- [.github/share-actions/generate-api-reference/action.yml](.github/share-actions/generate-api-reference/action.yml)
- [.github/share-actions/get-bikes-dataset-cached/action.yml](.github/share-actions/get-bikes-dataset-cached/action.yml)
- [.github/share-actions/get-scipy-datasets/action.yml](.github/share-actions/get-scipy-datasets/action.yml)
- [.github/share-actions/ui-node-pnpm-install/action.yml](.github/share-actions/ui-node-pnpm-install/action.yml)
- [.github/share-actions/ui-types-from-backend/action.yml](.github/share-actions/ui-types-from-backend/action.yml)
- [.github/workflows/deploy-artifacts-to-github-pages.yml](.github/workflows/deploy-artifacts-to-github-pages.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [example_test.py](example_test.py)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.min.txt](requirements.min.txt)
- [src/evidently/ui/utils.py](src/evidently/ui/utils.py)
- [tests/test_setup.py](tests/test_setup.py)
- [ui/html-visual-testing/.gitignore](ui/html-visual-testing/.gitignore)
- [ui/html-visual-testing/README.md](ui/html-visual-testing/README.md)
- [ui/html-visual-testing/package.json](ui/html-visual-testing/package.json)
- [ui/html-visual-testing/playwright.config.ts](ui/html-visual-testing/playwright.config.ts)
- [ui/html-visual-testing/tests/.gitignore](ui/html-visual-testing/tests/.gitignore)
- [ui/html-visual-testing/tests/helpers.ts](ui/html-visual-testing/tests/helpers.ts)

</details>



This document covers the deployment and continuous integration/continuous deployment (CI/CD) infrastructure for Evidently. It details the automated build pipelines, Docker containerization, package distribution, and release management processes.

For information about the command line interface for local development and deployment operations, see [Command Line Interface](#7). For development setup and contribution workflows, see [Developer Guide](#9).

## CI/CD Pipeline Architecture

Evidently uses GitHub Actions for all CI/CD operations, with multiple specialized workflows handling different aspects of the build and deployment process.

Title: CI/CD Workflow Triggers and Outputs
```mermaid
graph TB
    subgraph "Trigger Events"
        A["push (main)"]
        B["pull_request (main)"]
        C["tag_push (v**)"]
        D["schedule (daily)"]
        E["workflow_dispatch"]
    end
    
    subgraph "CI Workflows"
        F["main.yml (CI)"]
        G["ui.yml (UI CI)"] 
        H["examples.yml (Example Tests)"]
    end
    
    subgraph "Release Workflows"
        I["release.yml (Publish)"]
        J["docker.yml (Docker Hub)"]
    end
    
    subgraph "Build Outputs"
        K["PyPI Package"]
        L["Docker Hub Images"]
        M["GitHub Releases"]
        N["API Reference (gh-pages)"]
    end
    
    A --> F
    B --> F
    B --> G
    C --> I
    D --> H
    E --> J
    
    F --> K
    G --> N
    I --> K
    I --> L
    I --> M
    J --> L
```

The system implements a multi-stage pipeline with the following key workflows:

- **`main.yml`**: Primary CI pipeline for Python code testing, linting, and building [.github/workflows/main.yml:1-3]()
- **`ui.yml`**: UI-specific testing, type checking, and asset building [.github/workflows/ui.yml:1-3]()
- **`release.yml`**: Automated release to PyPI and Docker Hub on version tags [.github/workflows/release.yml:1-7]()
- **`docker.yml`**: Manual Docker image publishing [.github/workflows/docker.yml:1-10]()
- **`examples.yml`**: Daily testing of example notebooks [.github/workflows/examples.yml:1-9]()

**Sources:** [.github/workflows/main.yml:1-187](), [.github/workflows/release.yml:1-136](), [.github/workflows/docker.yml:1-26](), [.github/workflows/examples.yml:1-52]()

## Build System Components

The build system consists of Python package building, UI asset compilation, and Docker image creation, each with specific tooling and configurations.

Title: Build Tooling and Asset Flow
```mermaid
graph LR
    subgraph "Python Build (uv/setuptools)"
        A["setup.py"]
        B["requirements.min.txt"]
        C["uv build"]
    end
    
    subgraph "UI Build (pnpm)"
        D["pnpm-workspace.yaml"]
        E["evidently-ui-lib"]
        F["ui/service"]
        G["ui/standalone"]
        H["vite build"]
    end
    
    subgraph "Docker Build"
        I["Dockerfile.service"]
        J["docker/Makefile"]
        K["buildx"]
    end
    
    subgraph "Distribution"
        L["sdist / wheel"]
        M["evidently-service image"]
    end
    
    A --> C
    B --> C
    
    D --> H
    E --> H
    F --> H
    G --> H
    
    I --> K
    J --> K
    
    C --> L
    K --> M
```

### Python Package Build
The Python package build process has transitioned toward using `uv` for faster builds and dependency management [.github/workflows/release.yml:43-46]().

- **`setup.py`**: Main package configuration for distribution [.github/workflows/main.yml:62]().
- **Dependency Management**:
    - `requirements.min.txt`: Contains pinned minimum versions for core dependencies like `pandas`, `scikit-learn`, and `litestar` [requirements.min.txt:1-37]().
    - `requirements.dev.txt`: Development and testing tools including `pytest`, `mypy`, and `ruff` [requirements.dev.txt:1-30]().

**Sources:** [.github/workflows/release.yml:43-46](), [requirements.min.txt:1-37](), [requirements.dev.txt:1-30]()

### Docker Build Process
Docker images are built using multi-stage builds with multi-platform support (`linux/amd64`, `linux/arm64`) [.github/workflows/release.yml:108-111]().

- **Production image**: Uses `docker/Dockerfile.service` [.github/workflows/release.yml:108]().
- **Automation**: The `docker/Makefile` provides targets for `release` and `buildx` operations [.github/workflows/docker.yml:22-25]().

**Sources:** [.github/workflows/release.yml:104-112](), [.github/workflows/docker.yml:1-26]()

## Main CI Pipeline

The primary CI workflow implements a conditional execution strategy to optimize runner usage.

### Conditional Execution Strategy
The `changed_files` job uses `tj-actions/changed-files` to determine which subsequent jobs should run [.github/workflows/main.yml:31-47]().

- **`evidently_python`**: Triggers on changes to `src/evidently/**`, `tests/**`, or requirements files [.github/workflows/main.yml:53-66]().
- **`ui`**: Triggers on changes to the `ui/**` directory [.github/workflows/main.yml:67-69]().
- **`ui_build`**: Triggers on changes to UI assets within the Python source or notebook extensions [.github/workflows/main.yml:70-73]().

### Code Quality and Testing Matrix
- **Linter**: Runs `pre-commit` and `mypy` on Python 3.10 [.github/workflows/main.yml:110-133]().
- **Minimal Requirements**: Tests the package against the bare minimum dependencies defined in `requirements.min.txt` [.github/workflows/main.yml:149-177]().
- **Multi-OS Matrix**: Tests are executed across Ubuntu, Windows, and macOS to ensure cross-platform compatibility [.github/workflows/main.yml:32]().

**Sources:** [.github/workflows/main.yml:31-74](), [.github/workflows/main.yml:110-177]()

## Release and Documentation Automation

### Release Pipeline
When a version tag (e.g., `v0.1.0`) is pushed, the `release.yml` workflow triggers [.github/workflows/release.yml:3-6]().

1. **Precondition Check**: Verifies that the tag matches the version string in `src/evidently/_version.py` [.github/workflows/release.yml:9-29]().
2. **PyPI Publishing**: Builds the distribution using `uv build` and publishes to PyPI using trusted publishing (OIDC) [.github/workflows/release.yml:31-73]().
3. **Docker Hub**: Builds and pushes the `evidently-service` image with the version tag and the `latest` tag [.github/workflows/release.yml:75-112]().

### API Reference Generation
The documentation is automatically updated following a successful release:
- **Generation**: Uses `pdoc` (via `generate.py`) to build HTML documentation from the source code [.github/share-actions/generate-api-reference/action.yml:27-47]().
- **Deployment**: The `deploy-artifacts-to-github-pages.yml` workflow downloads the `api-reference` artifact and pushes it to the `gh-pages` branch [.github/workflows/deploy-artifacts-to-github-pages.yml:1-31]().

**Sources:** [.github/workflows/release.yml:1-136](), [.github/share-actions/generate-api-reference/action.yml:1-49](), [.github/workflows/deploy-artifacts-to-github-pages.yml:1-87]()

## Example Validation
To ensure that documentation and tutorials remain functional, a scheduled workflow runs daily [.github/workflows/examples.yml:3-5]().

- **Conversion**: Converts `.ipynb` notebooks in the `examples/` directory to Python scripts using `jupyter nbconvert` [.github/workflows/examples.yml:47]().
- **Execution**: Runs the generated scripts using `example_test.py` [.github/workflows/examples.yml:49]().
- **Exclusion Logic**: `example_test.py` contains an `excludes` list for scripts that require cloud credentials or have significant resource requirements [example_test.py:4-17]().

**Sources:** [.github/workflows/examples.yml:1-52](), [example_test.py:1-36]()

---

# Page: API Reference Generation

# API Reference Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/share-actions/generate-api-reference/action.yml](.github/share-actions/generate-api-reference/action.yml)
- [.github/share-actions/get-bikes-dataset-cached/action.yml](.github/share-actions/get-bikes-dataset-cached/action.yml)
- [.github/share-actions/get-scipy-datasets/action.yml](.github/share-actions/get-scipy-datasets/action.yml)
- [.github/share-actions/ui-node-pnpm-install/action.yml](.github/share-actions/ui-node-pnpm-install/action.yml)
- [.github/share-actions/ui-types-from-backend/action.yml](.github/share-actions/ui-types-from-backend/action.yml)
- [.github/workflows/deploy-artifacts-to-github-pages.yml](.github/workflows/deploy-artifacts-to-github-pages.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [api-reference/README.md](api-reference/README.md)
- [api-reference/evidently-theme/custom.css](api-reference/evidently-theme/custom.css)
- [api-reference/evidently-theme/index.html.jinja2](api-reference/evidently-theme/index.html.jinja2)
- [api-reference/evidently-theme/module.html.jinja2](api-reference/evidently-theme/module.html.jinja2)
- [api-reference/evidently-theme/syntax-highlighting.css](api-reference/evidently-theme/syntax-highlighting.css)
- [api-reference/evidently-theme/theme.css](api-reference/evidently-theme/theme.css)
- [api-reference/evidently-theme/version_header.html.jinja2](api-reference/evidently-theme/version_header.html.jinja2)
- [api-reference/generate.py](api-reference/generate.py)
- [api-reference/local-dev.sh](api-reference/local-dev.sh)
- [src/evidently/__init__.py](src/evidently/__init__.py)
- [src/evidently/core/compare.py](src/evidently/core/compare.py)
- [src/evidently/legacy/core.py](src/evidently/legacy/core.py)
- [src/evidently/nbextension/__init__.py](src/evidently/nbextension/__init__.py)

</details>



The Evidently API reference documentation is a set of static HTML files generated from the Python source code using `pdoc`. This system provides a comprehensive technical reference for all public modules, classes, and functions, including the core evaluation logic, metrics, and testing frameworks.

## Generation System Architecture

The documentation generation is centered around a CLI tool, `api-reference/generate.py`, which orchestrates the environment setup and documentation build process. It uses `uv` to manage ephemeral environments, ensuring that the documentation is built against the correct versions of dependencies and the Evidently package itself.

### Documentation Data Flow

The following diagram illustrates how the generation script transforms source code and metadata into the final documentation artifacts.

**API Reference Build Pipeline**

```mermaid
graph TD
    subgraph "Input Space"
        "src/evidently/"["Source Code (src/evidently/)"]
        "git_rev"["Git Revision (Branch/Tag/Hash)"]
        "local_src"["Local Source Flag"]
    end

    subgraph "Generation Logic (api-reference/generate.py)"
        "build_uv"["build_uv_run_flags()"]
        "build_evidently"["build_with_flag_for_evidently()"]
        "get_pdoc"["get_pdoc_flags()"]
        "run_pdoc"["run_pdoc()"]
    end

    subgraph "Environment (uv run)"
        "pdoc_bin"["pdoc executable"]
        "jinja_templates"["evidently-theme/*.jinja2"]
        "css_assets"["evidently-theme/*.css"]
    end

    "src/evidently/" --> "run_pdoc"
    "git_rev" --> "build_evidently"
    "local_src" --> "build_evidently"
    
    "build_uv" --> "run_pdoc"
    "build_evidently" --> "run_pdoc"
    "get_pdoc" --> "run_pdoc"
    
    "run_pdoc" -- "Executes" --> "pdoc_bin"
    "jinja_templates" -- "Theming" --> "pdoc_bin"
    "css_assets" -- "Styling" --> "pdoc_bin"
    
    "pdoc_bin" -- "Output" --> "dist_dir"["api-reference/dist/"]
```

Sources: [api-reference/generate.py:32-58](), [api-reference/generate.py:181-217](), [api-reference/README.md:64-69]()

## Core Implementation Details

The generation process is highly configurable, allowing for documentation of local changes or specific Git versions.

### The `generate.py` Script
The script [api-reference/generate.py:1-23]() uses `typer` to provide a CLI interface. Its primary functions include:
*   **Environment Preparation**: It constructs `uv run` commands that include necessary extras like `[sql]` [api-reference/generate.py:90-97]().
*   **Version Handling**: It extracts revision info (branch names, tags, or commit hashes) to determine the output directory and source code links [api-reference/generate.py:110-120]().
*   **Module Selection**: By default, it documents `evidently` and `evidently.core`, but additional modules can be passed via the `--additional-modules` flag [api-reference/generate.py:37-38](), [api-reference/generate.py:71-72]().

### Custom Theming
Evidently uses a custom theme located in `api-reference/evidently-theme/` to match its brand identity. 
*   **Templates**: Jinja2 templates like `module.html.jinja2` and `index.html.jinja2` define the structure.
*   **Styles**: `theme.css`, `custom.css`, and `syntax-highlighting.css` provide the visual layout [api-reference/generate.py:50-51]().
*   **Metadata**: The generator injects a `VERSION` and `API_REFERENCE_INDEX_HREF` into the environment, which are used by the templates to display version headers [api-reference/generate.py:194-197]().

Sources: [api-reference/generate.py:33-58](), [api-reference/generate.py:194-207]()

## Development Workflow

For developers updating docstrings or the theme, a local development server is provided.

### Live Reloading
The `api-reference/local-dev.sh` script facilitates rapid iteration by:
1.  Starting a `live-server` on the `dist` directory [api-reference/local-dev.sh:7]().
2.  Running `nodemon` to watch for changes in `.py` files [api-reference/local-dev.sh:10]().
3.  Automatically triggering `generate.py --local-source-code` upon any change [api-reference/local-dev.sh:10]().

### Code-to-Documentation Mapping
The following diagram maps the logical documentation components to the code entities and files that manage them.

**Documentation Component Mapping**

```mermaid
graph LR
    subgraph "Logical Documentation"
        "API_Index"["API Index Page"]
        "Module_Ref"["Module Reference"]
        "Source_Links"["Source Code Links"]
    end

    subgraph "Code Entity / File"
        "generate_py"["api-reference/generate.py"]
        "evidently_init"["src/evidently/__init__.py"]
        "theme_jinja"["api-reference/evidently-theme/module.html.jinja2"]
    end

    "API_Index" -- "Generated by" --> "generate_py"
    "Module_Ref" -- "Parses" --> "evidently_init"
    "Source_Links" -- "URL Template" --> "theme_jinja"
    "generate_py" -- "Configures" --> "theme_jinja"
```

Sources: [api-reference/generate.py:148-160](), [src/evidently/__init__.py:28-51](), [api-reference/local-dev.sh:1-11]()

## Automated Deployment

The API reference is automatically built and deployed via GitHub Actions.

### GitHub Pages Integration
The workflow `.github/workflows/deploy-artifacts-to-github-pages.yml` manages the deployment:
1.  **Trigger**: It runs after the main `CI` workflow completes successfully [.github/workflows/deploy-artifacts-to-github-pages.yml:3-7]().
2.  **Artifact Retrieval**: It downloads the `api-reference` artifact generated during the CI run [.github/workflows/deploy-artifacts-to-github-pages.yml:24-31]().
3.  **Deployment**: It uses a shared action `build-and-deploy` to push the static files to the `gh-pages` branch [.github/workflows/deploy-artifacts-to-github-pages.yml:61-62]().
4.  **PR Previews**: For pull requests, it generates a unique path (e.g., `pr-123-branch-name`) and comments with a link to the preview [.github/workflows/deploy-artifacts-to-github-pages.yml:64-86]().

### CI Documentation Step
The actual generation during CI is handled by the shared action `.github/share-actions/generate-api-reference/action.yml`. It sets the `--api-reference-index-href` to `/evidently/api-reference` to ensure correct internal linking when hosted on GitHub Pages [.github/share-actions/generate-api-reference/action.yml:47]().

Sources: [.github/workflows/deploy-artifacts-to-github-pages.yml:1-87](), [.github/share-actions/generate-api-reference/action.yml:1-49]()

---

# Page: Developer Guide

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

# Page: Creating Custom Metrics and Tests

# Creating Custom Metrics and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/core/metric_types.py](src/evidently/core/metric_types.py)
- [src/evidently/core/registries/__init__.py](src/evidently/core/registries/__init__.py)
- [src/evidently/core/registries/bound_tests.py](src/evidently/core/registries/bound_tests.py)
- [src/evidently/core/registries/descriptors.py](src/evidently/core/registries/descriptors.py)
- [src/evidently/core/registries/prompts.py](src/evidently/core/registries/prompts.py)
- [src/evidently/core/tests.py](src/evidently/core/tests.py)
- [src/evidently/legacy/metrics/recsys/base_top_k.py](src/evidently/legacy/metrics/recsys/base_top_k.py)
- [src/evidently/metrics/column_statistics.py](src/evidently/metrics/column_statistics.py)
- [src/evidently/metrics/row_test_summary.py](src/evidently/metrics/row_test_summary.py)
- [src/evidently/presets/dataset_stats.py](src/evidently/presets/dataset_stats.py)
- [src/evidently/tests/aliases.py](src/evidently/tests/aliases.py)
- [tests/future/descriptors/test_descriptors.py](tests/future/descriptors/test_descriptors.py)
- [tests/future/test_dataframe_test_config.py](tests/future/test_dataframe_test_config.py)
- [tests/metrics/__init__.py](tests/metrics/__init__.py)
- [tests/metrics/test_base_metric.py](tests/metrics/test_base_metric.py)
- [tests/test_pydantic_aliases.py](tests/test_pydantic_aliases.py)

</details>



This document covers how to extend Evidently by implementing custom metrics and tests using the next-generation API. The new architecture emphasizes a strict separation between metric definitions, their calculation logic, and the resulting data structures.

For information about using existing metrics and tests, see [Metrics and Presets](#3.4) and [Test Suites](#3.3). For details about the core execution framework, see [Core Architecture and Internals](#9.2).

## Next-Generation Metric Pattern

The next-generation API introduces a tripartite pattern for metrics: `Metric`, `MetricCalculation`, and `MetricResult`. This separation allows for better type safety and decoupling of data processing from visualization.

### Metric/Calculation/Result Architecture

```mermaid
graph TD
    subgraph "Metric Definition Space"
        M["Metric Class"]
        MC["MetricConfig"]
    end
    
    subgraph "Execution Space"
        CALC["MetricCalculation"]
        CTX["Context"]
        DATA["Dataset (Current/Ref)"]
    end
    
    subgraph "Data Space"
        RES["MetricResult"]
        MVL["MetricValueLocation"]
    end

    M -->|configures| MC
    M -->|instantiates| CALC
    CALC -->|calculate(context, data)| RES
    RES -->|references| MVL
    CTX -->|provides| DATA
    CTX -->|caches| RES
```

**Key Classes**:
- **`Metric`**: A configuration object (Pydantic model) that defines parameters and returns a calculation object via `get_calculation()` [src/evidently/core/metric_types.py:202-212]().
- **`MetricCalculation`**: Contains the actual logic to process data and return a `MetricResult` [src/evidently/core/metric_types.py:534-548]().
- **`MetricResult`**: A structured container for computed values, including visualization widgets and test results [src/evidently/core/metric_types.py:165-184]().

Sources: [src/evidently/core/metric_types.py:165-184](), [src/evidently/core/metric_types.py:202-212](), [src/evidently/core/metric_types.py:534-548]()

## Implementing a Custom Metric

To implement a new metric, you typically inherit from specialized base classes like `ColumnMetric` or `SingleValueMetric`.

### Example: Column Statistics Metric
A common pattern involves inheriting from `StatisticsMetric` and `StatisticsCalculation`.

```python
class MinValue(StatisticsMetric):
    """Metric definition class"""
    pass

class MinValueCalculation(StatisticsCalculation[MinValue]):
    """Calculation logic class"""
    def calculate_value(self, column: DatasetColumn) -> Union[float, int]:
        return column.data.min()

    def display_name(self) -> str:
        return f"Minimal value of '{self.column}'"
```
Sources: [src/evidently/metrics/column_statistics.py:130-148]()

### Result Types
Evidently provides several standard result types to ensure consistency:
- **`SingleValue`**: A single numeric result [src/evidently/core/metric_types.py:252-258]().
- **`ByLabelValue`**: Results grouped by label (e.g., per-class precision) [src/evidently/core/metric_types.py:302-309]().
- **`CountValue`**: Stores both an absolute count and a relative share [src/evidently/core/metric_types.py:348-356]().
- **`DataframeValue`**: Returns a complete pandas-compatible structure [src/evidently/core/metric_types.py:465-471]().

## Creating Custom Tests

In the new API, tests are often bound to specific metric results. A `GenericTest` provides a unified interface that can work with both metrics and descriptors.

### Test Binding Flow

```mermaid
graph LR
    subgraph "Test Definition"
        GT["GenericTest"]
        MT["MetricTest"]
        DT["DescriptorTest"]
    end

    subgraph "Binding Logic"
        BT["BoundTest"]
        FP["Fingerprint"]
    end

    subgraph "Execution"
        TR["MetricTestResult"]
        STAT["TestStatus (SUCCESS/FAIL)"]
    end

    GT -->|for_metric()| MT
    MT -->|bind_single(fingerprint)| BT
    BT -->|execute| TR
    TR -->|contains| STAT
```

**Implementation Details**:
- **`GenericTest`**: Contains implementations for both metrics and descriptors [src/evidently/core/tests.py:56-68]().
- **`BoundTest`**: A test instance tied to a specific metric fingerprint, ready for execution [src/evidently/core/metric_types.py:648-657]().
- **Thresholds**: Tests use `ThresholdType`, which can be a raw number, an `ApproxValue`, or a `Reference` (comparing current to reference data) [src/evidently/core/tests.py:21-38]().

Sources: [src/evidently/core/tests.py:56-68](), [src/evidently/core/metric_types.py:648-657](), [src/evidently/core/tests.py:21-38]()

## Custom Descriptors

Descriptors are used for row-level feature extraction, especially in text analysis. You can create custom descriptors using callables.

| Descriptor Type | Class | Description |
|---|-|---|
| **Custom Column** | `CustomColumnDescriptor` | Applies a function to a specific column [src/evidently/core/registries/descriptors.py:9-9](). |
| **Custom Dataset** | `CustomDescriptor` | Applies a function to the entire dataset [src/evidently/core/registries/descriptors.py:10-10](). |
| **LLM-based** | `LLMEval` | Uses an LLM to generate row-level labels [src/evidently/core/registries/descriptors.py:21-21](). |

Sources: [src/evidently/core/registries/descriptors.py:7-24](), [tests/future/descriptors/test_descriptors.py:118-119]()

## MetricContainers and Presets

`MetricContainer` is the base class for creating presets. It allows for dynamic generation of metrics based on the data context (e.g., column types).

### Preset Generation Logic
The `generate_metrics` method is the core of a container. It receives the `Context` and returns a sequence of metrics.

```python
def generate_metrics(self, context: Context) -> Sequence[MetricOrContainer]:
    metrics = [RowCount()]
    column_type = context.column(self.column).column_type
    if column_type == ColumnType.Numerical:
        metrics.append(MeanValue(column=self.column))
    return metrics
```
Sources: [src/evidently/presets/dataset_stats.py:135-154]()

## Serialization and Registration

Evidently uses a global registry to manage polymorphic types for JSON serialization. Every custom metric, test, or result must be registered.

**The Alias Registry**:
- Classes use `AutoAliasMixin` to generate unique type identifiers [src/evidently/core/metric_types.py:165-165]().
- The `register_type_alias` function maps these identifiers to the actual class paths [src/evidently/core/registries/metrics.py:5-7]().
- Registries are organized by type: `metrics`, `metric_results`, `metric_tests`, `presets`, and `descriptors` [src/evidently/core/registries/__init__.py:1-35]().

Sources: [src/evidently/core/registries/__init__.py:1-35](), [src/evidently/core/registries/metrics.py:1-10](), [src/evidently/core/registries/descriptors.py:1-24]()

---

# Page: Core Architecture and Internals

# Core Architecture and Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/get-types-from-back.sh](.github/scripts/get-types-from-back.sh)
- [src/evidently/_pydantic_compat.py](src/evidently/_pydantic_compat.py)
- [src/evidently/core/registries/dataset_models.py](src/evidently/core/registries/dataset_models.py)
- [src/evidently/legacy/calculations/data_drift.py](src/evidently/legacy/calculations/data_drift.py)
- [src/evidently/legacy/metrics/data_drift/embedding_drift_methods.py](src/evidently/legacy/metrics/data_drift/embedding_drift_methods.py)
- [src/evidently/legacy/options/data_drift.py](src/evidently/legacy/options/data_drift.py)
- [src/evidently/legacy/spark/visualizations.py](src/evidently/legacy/spark/visualizations.py)
- [src/evidently/metrics/embeddings.py](src/evidently/metrics/embeddings.py)
- [src/evidently/pydantic_utils.py](src/evidently/pydantic_utils.py)
- [src/evidently/ui/service/assets/static/js/Pie-lc8No2Ny.js](src/evidently/ui/service/assets/static/js/Pie-lc8No2Ny.js)
- [src/evidently/ui/service/assets/static/js/index-BVvVAX8f.js](src/evidently/ui/service/assets/static/js/index-BVvVAX8f.js)
- [src/evidently/ui/service/assets/static/js/index-dashboard-main-DYu3iqfo.js](src/evidently/ui/service/assets/static/js/index-dashboard-main-DYu3iqfo.js)
- [src/evidently/ui/service/assets/static/js/snapshot-view-main-DBpHJmd8.js](src/evidently/ui/service/assets/static/js/snapshot-view-main-DBpHJmd8.js)
- [src/evidently/ui/service/datasets/data_source.py](src/evidently/ui/service/datasets/data_source.py)
- [src/evidently/ui/service/datasets/filters.py](src/evidently/ui/service/datasets/filters.py)
- [src/evidently/ui/service/datasets/metadata.py](src/evidently/ui/service/datasets/metadata.py)
- [src/evidently/utils/schema.py](src/evidently/utils/schema.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/multitest/conftest.py](tests/multitest/conftest.py)
- [tests/multitest/metrics/classification.py](tests/multitest/metrics/classification.py)
- [tests/multitest/metrics/conftest.py](tests/multitest/metrics/conftest.py)
- [tests/multitest/metrics/custom.py](tests/multitest/metrics/custom.py)
- [tests/multitest/metrics/data_drift.py](tests/multitest/metrics/data_drift.py)
- [tests/multitest/metrics/data_integrity.py](tests/multitest/metrics/data_integrity.py)
- [tests/multitest/metrics/data_quality.py](tests/multitest/metrics/data_quality.py)
- [tests/multitest/metrics/recsys.py](tests/multitest/metrics/recsys.py)
- [tests/multitest/metrics/regression.py](tests/multitest/metrics/regression.py)
- [tests/multitest/metrics/test_all.py](tests/multitest/metrics/test_all.py)
- [tests/ui/test_dashboards.py](tests/ui/test_dashboards.py)
- [tests/utils/test_pydantic_utils.py](tests/utils/test_pydantic_utils.py)

</details>



This page provides a deep dive into the internal mechanisms of Evidently, focusing on the execution engines, the serialization system, and the underlying Pydantic-based architecture that powers the framework's extensibility and data processing.

## Execution Engines and Data Processing

Evidently employs a decoupled architecture where metrics define *what* to calculate, while **Engines** define *how* to execute those calculations on specific data backends.

### Python and Spark Engines
The primary engine is the `PythonEngine`, which operates on pandas DataFrames. For large-scale data, Evidently integrates with Apache Spark through specialized calculation logic.

*   **Spark Integration**: Spark-specific visualizations and distributions are handled in `evidently.legacy.spark.visualizations`. It includes logic for time-index plots `[src/evidently/legacy/spark/visualizations.py:22-48]()` and histogram generation using the Doane formula `[src/evidently/legacy/spark/visualizations.py:114-116]()`.
*   **Statistical Tests**: The framework supports a registry of statistical tests (e.g., PSI, K-S test). Implementations are mapped to engines; for example, a PSI implementation can be added to the `PythonEngine` via `add_stattest_impl` `[tests/multitest/metrics/data_drift.py:129-135]()`.

### Data Flow Diagram: Execution Engine Logic
The following diagram illustrates how a Metric request is routed through the calculation engine to produce a Result.

```mermaid
graph TD
    subgraph "Metric Definition Space"
        Metric["Metric (e.g., ColumnDriftMetric)"]
        MetricResult["MetricResult (e.g., ColumnDataDriftMetrics)"]
    end

    subgraph "Execution Engine Space"
        Engine["CalculationEngine (e.g., PythonEngine)"]
        StatTestRegistry["StatTest Registry (_impls)"]
        CalcLogic["Calculation Logic (e.g., get_one_column_drift)"]
    end

    subgraph "Data Space"
        PD["pandas.DataFrame"]
        Spark["pyspark.sql.DataFrame"]
    end

    Metric -->|"calls calculate()"| Engine
    Engine -->|"looks up impl"| StatTestRegistry
    StatTestRegistry -->|"executes"| CalcLogic
    CalcLogic -->|"reads"| PD
    CalcLogic -->|"reads"| Spark
    CalcLogic -->|"returns"| MetricResult
```
**Sources:** `[tests/multitest/metrics/data_drift.py:129-135]()`, `[src/evidently/legacy/calculations/data_drift.py:102-113]()`, `[src/evidently/legacy/spark/visualizations.py:101-131]()`.

---

## Pydantic Utilities and Compatibility Layer

Evidently relies heavily on Pydantic for data validation and serialization. To maintain compatibility across Pydantic v1 and v2, a dedicated layer is used.

### The Compatibility Layer (`_pydantic_compat.py`)
This module detects the installed Pydantic version and exports a unified interface. It handles imports for `BaseModel`, `Field`, `validator`, and internal utilities like `SHAPE_DICT` or `ModelMetaclass` `[src/evidently/_pydantic_compat.py:5-60]()`.

### Polymorphic Serialization
The `PolymorphicModel` class `[src/evidently/pydantic_utils.py:197-230]()` is a core internal API. It allows Evidently to:
1.  **Serialize/Deserialize complex hierarchies**: Objects are saved with a `type` field.
2.  **Alias Management**: Types can be registered with short aliases (e.g., `evidently:metric_result:ColumnDataDriftMetrics`) to ensure stable serialization even if class paths change `[src/evidently/pydantic_utils.py:136-150]()`.
3.  **Security**: Deserialization is restricted to allowed prefixes defined in `ALLOWED_TYPE_PREFIXES` or the `EVIDENTLY_TYPE_PREFIXES` environment variable `[src/evidently/pydantic_utils.py:127-130]()`.

### Field Path and Tagging
Evidently uses a `FieldPath` utility to programmatically navigate nested `MetricResult` structures `[src/evidently/pydantic_utils.py:255-316]()`. This is used by the UI to map dashboard widgets to specific data points.
*   **IncludeTags**: Fields can be tagged (e.g., `IncludeTags.Render`, `IncludeTags.Current`) to control their visibility in HTML reports or JSON exports `[src/evidently/legacy/calculations/data_drift.py:41-46]()`.

**Sources:** `[src/evidently/_pydantic_compat.py:1-94]()`, `[src/evidently/pydantic_utils.py:81-122]()`, `[src/evidently/pydantic_utils.py:197-230]()`.

---

## Serialization System Internals

The serialization system ensures that `Report` snapshots are reproducible and portable.

### Fingerprinting
Every component (Metric, Test, Preset) implements `get_fingerprint()`. This generates a stable MD5 hash based on the object's configuration `[src/evidently/pydantic_utils.py:321-348]()`.
*   Fingerprints are used to identify metrics in the UI and to prevent redundant calculations `[tests/ui/test_dashboards.py:61-67]()`.
*   The system uses `json.dumps` with sorted keys and a custom `FingerprintPart` type to ensure consistency `[src/evidently/pydantic_utils.py:189-191]()`.

### Snapshot Lifecycle
1.  **Calculation**: `Report.run()` triggers the engine.
2.  **Result Aggregation**: Results are stored in `MetricResult` Pydantic models.
3.  **Serialization**: The `Report` is converted to a dictionary/JSON. The `PolymorphicModel` logic inserts the `type` alias.
4.  **Persistence**: Snapshots are saved to disk or cloud storage.

### Internal Logic: Pydantic to JSON Alias Mapping
The following diagram shows how the system maps code entities to their serialized representation.

```mermaid
classDiagram
    class PolymorphicModel {
        +Config.type_alias: str
        +__get_type__() str
    }
    class ColumnDataDriftMetrics {
        +type_alias: "evidently:metric_result:ColumnDataDriftMetrics"
    }
    class DriftStatsField {
        +type_alias: "evidently:metric_result:DriftStatsField"
    }
    class MetricResult {
        <<abstract>>
    }

    PolymorphicModel <|-- MetricResult
    MetricResult <|-- ColumnDataDriftMetrics
    MetricResult <|-- DriftStatsField

    note for ColumnDataDriftMetrics "Serialized as: {'type': 'evidently:metric_result:ColumnDataDriftMetrics', ...}"
```
**Sources:** `[src/evidently/pydantic_utils.py:197-230]()`, `[src/evidently/legacy/calculations/data_drift.py:36-59]()`.

---

## Legacy API Internals

The "Legacy" API refers to the `evidently.legacy` namespace, which contains the stable implementation of Reports and Test Suites used in the current version of the library.

### Metric Calculation Pipeline
In the legacy pipeline, `get_one_column_drift` is a key function that orchestrates:
1.  **Data Cleaning**: Handling NaNs and Infinities `[src/evidently/legacy/calculations/data_drift.py:139-152]()`.
2.  **Type Inference**: Recognizing if a column is Numerical, Categorical, or Text `[src/evidently/legacy/calculations/data_drift.py:120-122]()`.
3.  **StatTest Selection**: Selecting the appropriate statistical test based on column type and user options `[src/evidently/legacy/calculations/data_drift.py:125-134]()`.

### Visualization Utilities
The legacy UI uses `getattr_nested` to extract values from `MetricResult` objects based on string paths `[src/evidently/legacy/ui/dashboards/utils.py:15]()`. This allows the dashboard to dynamically render components like `PanelValue` by referencing specific fields like `field1.nested_field` `[tests/utils/test_pydantic_utils.py:56-60]()`.

**Sources:** `[src/evidently/legacy/calculations/data_drift.py:102-185]()`, `[tests/ui/test_dashboards.py:34-40]()`, `[tests/utils/test_pydantic_utils.py:87-98]()`.

---

## Internal APIs for Advanced Customization

For developers extending Evidently, several internal registries and base classes are critical:

| Component | Purpose | Location |
| :--- | :--- | :--- |
| `FrozenBaseModel` | A Pydantic model that is immutable after initialization, used for Metric configurations. | `[src/evidently/pydantic_utils.py:81]()` |
| `autoregister` | A decorator that automatically adds a subclass to the `PolymorphicModel` registry. | `[src/evidently/pydantic_utils.py:151]()` |
| `StatTest` | The base class for defining new statistical tests for drift detection. | `[tests/multitest/metrics/data_drift.py:129]()` |
| `MetricResult` | The base class for all metric outputs; defines how results are serialized and tagged. | `[src/evidently/legacy/base_metric.py:15]()` |

### Custom StatTest Implementation
To add a new statistical method, one must define a `StatTest` object and register its implementation for the `PythonEngine` or `SparkEngine` `[tests/multitest/metrics/data_drift.py:135]()`.

**Sources:** `[src/evidently/pydantic_utils.py:81-122]()`, `[tests/multitest/metrics/data_drift.py:129-135]()`.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/cookbook/recsys_metrics.ipynb](examples/cookbook/recsys_metrics.ipynb)
- [examples/future_examples/future_dashboads.ipynb](examples/future_examples/future_dashboads.ipynb)
- [examples/future_examples/list_metrics.ipynb](examples/future_examples/list_metrics.ipynb)
- [examples/future_examples/metric_workbench.ipynb](examples/future_examples/metric_workbench.ipynb)
- [src/evidently/core/datasets.py](src/evidently/core/datasets.py)
- [src/evidently/core/metric_types.py](src/evidently/core/metric_types.py)
- [src/evidently/core/registries/metrics.py](src/evidently/core/registries/metrics.py)
- [src/evidently/core/report.py](src/evidently/core/report.py)
- [src/evidently/descriptors/__init__.py](src/evidently/descriptors/__init__.py)
- [src/evidently/descriptors/_context_relevance.py](src/evidently/descriptors/_context_relevance.py)
- [src/evidently/descriptors/_custom_descriptors.py](src/evidently/descriptors/_custom_descriptors.py)
- [src/evidently/descriptors/_text_length.py](src/evidently/descriptors/_text_length.py)
- [src/evidently/descriptors/generated_descriptors.py](src/evidently/descriptors/generated_descriptors.py)
- [src/evidently/descriptors/llm_judges.py](src/evidently/descriptors/llm_judges.py)
- [src/evidently/descriptors/text_match.py](src/evidently/descriptors/text_match.py)
- [src/evidently/future/datasets.py](src/evidently/future/datasets.py)
- [src/evidently/future/metric_types.py](src/evidently/future/metric_types.py)
- [src/evidently/future/report.py](src/evidently/future/report.py)
- [src/evidently/generators/__init__.py](src/evidently/generators/__init__.py)
- [src/evidently/guardrails/__init__.py](src/evidently/guardrails/__init__.py)
- [src/evidently/metrics/__init__.py](src/evidently/metrics/__init__.py)
- [src/evidently/metrics/column_statistics.py](src/evidently/metrics/column_statistics.py)
- [src/evidently/metrics/recsys.py](src/evidently/metrics/recsys.py)
- [src/evidently/metrics/row_test_summary.py](src/evidently/metrics/row_test_summary.py)
- [src/evidently/presets/__init__.py](src/evidently/presets/__init__.py)
- [src/evidently/presets/dataset_stats.py](src/evidently/presets/dataset_stats.py)
- [src/evidently/presets/recsys.py](src/evidently/presets/recsys.py)
- [src/evidently/tests/__init__.py](src/evidently/tests/__init__.py)
- [src/evidently/ui/__init__.py](src/evidently/ui/__init__.py)
- [src/evidently/ui/service/demo_projects/reviews.py](src/evidently/ui/service/demo_projects/reviews.py)
- [src/evidently/ui/workspace.py](src/evidently/ui/workspace.py)
- [tests/future/metrics/all_metrics_tests.py](tests/future/metrics/all_metrics_tests.py)
- [tests/future/metrics/test_test_fields.py](tests/future/metrics/test_test_fields.py)
- [tests/future/test_data_definition.py](tests/future/test_data_definition.py)
- [tests/future/test_ui/test_workspace/test_local.py](tests/future/test_ui/test_workspace/test_local.py)

</details>



This glossary defines technical terms, domain-specific concepts, and codebase-specific jargon used within the Evidently framework. It is intended to help onboarding engineers navigate the relationships between natural language concepts and their concrete implementations in the code.

## Core Evaluation Entities

### Dataset
A wrapper around data (typically a `pandas.DataFrame`) that includes semantic metadata via a `DataDefinition`. It distinguishes between "current" data (the data being evaluated) and "reference" data (the baseline for comparison).
*   **Implementation**: `Dataset` in [src/evidently/core/datasets.py:114-121]()
*   **Data Definition**: `DataDefinition` in [src/evidently/core/datasets.py:84-99]() defines column roles and types.

### Report
The primary object used to compute and summarize metrics. A `Report` contains a list of metrics or presets and, upon calling `run()`, produces a `Snapshot`.
*   **Implementation**: `Report` in [src/evidently/core/report.py:123-146]() (Legacy) and [src/evidently/future/report.py:1-2]() (Next-Gen).
*   **Execution**: The `run()` method orchestrates the calculation via a `Context` [src/evidently/core/report.py:207-228]().

### Snapshot
A serialized, point-in-time state of a `Report` or `TestSuite`. It contains the computed `MetricResult` objects and metadata, allowing the report to be reconstructed or visualized in the Monitoring UI without re-running calculations.
*   **Implementation**: `Snapshot` in [src/evidently/core/report.py:23-28]() and its Pydantic model `SnapshotModel` in [src/evidently/core/serialization.py:28-29]().

### Metric vs. MetricCalculation
In the next-generation API, Evidently separates the **definition** of a metric from its **execution logic**.
*   **Metric**: A configuration object (Pydantic model) that stores parameters (e.g., column name, threshold). [src/evidently/core/metric_types.py:20-22]()
*   **MetricCalculation**: The class containing the actual `calculate()` logic that takes a `Context` and `Dataset` as input. [src/evidently/core/metric_types.py:21-23]()

### Mapping: Evaluation Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Evaluation Run"]
        B["Data Schema"]
        C["Result Artifact"]
        D["Row-level Scorer"]
    end

    subgraph "Code Entity Space"
        A --> E["Report.run()"]
        E -- uses --> F["Context"]
        B --> G["DataDefinition"]
        G -- uses --> H["ColumnRole"]
        C --> I["Snapshot"]
        D --> J["Descriptor"]
    end

    classDef entity font-family:monospace;
    class E,F,G,H,I,J entity;
```
**Sources**: [src/evidently/core/report.py:123-228](), [src/evidently/core/datasets.py:45-82](), [src/evidently/core/serialization.py:28-29]()

---

## Data Semantics

### ColumnRole
An enumeration defining the semantic purpose of a column. This informs how metrics treat specific data (e.g., distinguishing a model's input features from its target ground truth).
*   **Values**: `Target`, `Output` (predictions), `Feature`, `Descriptor`, `UserId`, `ItemId`.
*   **Implementation**: `ColumnRole` in [src/evidently/core/datasets.py:45-72]().

### Descriptor
A specialized component that performs row-level feature extraction or scoring, particularly for text data. Descriptors add new columns to a `Dataset` (e.g., `Sentiment`, `TextLength`).
*   **Implementation**: `Descriptor` in [src/evidently/descriptors/__init__.py:1-28]().
*   **LLM Judges**: `LLMEval` and `LLMJudge` are descriptors that use Large Language Models to score text. [src/evidently/descriptors/llm_judges.py:33-118]().

---

## Infrastructure and UI

### Workspace
A management layer for organizing `Projects`. It handles the storage and retrieval of snapshots across different backends (Local, Remote, or Cloud).
*   **Implementation**: `WorkspaceBase` and its variants like `RemoteWorkspace` and `CloudWorkspace`. [src/evidently/ui/workspace.py:1-57]().
*   **Local Storage**: Uses `FSSpecBlobStorage` to save artifacts to the filesystem. [src/evidently/ui/workspace.py:50-51]().

### Project
A container within a `Workspace` that groups related snapshots and defines a `Dashboard` for visualization.
*   **Implementation**: `Project` in [src/evidently/ui/workspace.py:146-183]().
*   **Dashboard Configuration**: Managed via `ProjectDashboard`. [src/evidently/ui/workspace.py:59-126]().

### Mapping: UI and Storage Architecture

```mermaid
graph TD
    subgraph "User Interface"
        UI["Evidently UI / Dashboard"]
    end

    subgraph "Management Logic"
        WS["Workspace"]
        PR["Project"]
        DB["ProjectDashboard"]
    end

    subgraph "Persistence"
        BS["FSSpecBlobStorage"]
        SM["SnapshotModel (JSON)"]
    end

    UI -- calls --> WS
    WS -- manages --> PR
    PR -- has --> DB
    PR -- saves to --> BS
    BS -- stores --> SM

    classDef code font-family:monospace;
    class WS,PR,DB,BS,SM code;
```
**Sources**: [src/evidently/ui/workspace.py:59-183](), [src/evidently/core/serialization.py:28-29]()

---

## Internal Logic Terms

### Context
The internal "state machine" created during `Report.run()`. It facilitates:
1.  **Result Caching**: Ensuring the same metric isn't calculated twice.
2.  **Dependency Injection**: Allowing metrics to depend on the results of other metrics.
*   **Implementation**: `Context` in [src/evidently/core/report.py:123-162]().
*   **Metric Retrieval**: `get_metric_result()` in [src/evidently/core/report.py:191-205]().

### Fingerprint
A unique hash generated for a `Metric` based on its parameters and class. It is used by the `Context` to identify cached results.
*   **Implementation**: `Fingerprint` in [src/evidently/pydantic_utils.py:49]().

### MetricResult
The base class for all data returned by a metric. Subclasses define the structure of the output (e.g., a single number, a dictionary by label, or a dataframe).
*   **Common Types**:
    *   `SingleValue`: A single scalar (e.g., Accuracy). [src/evidently/core/metric_types.py:165-185]()
    *   `ByLabelValue`: A mapping of labels to values (e.g., F1-score per class). [src/evidently/core/metric_types.py:136-143]()

**Sources**: [src/evidently/core/report.py:123-205](), [src/evidently/core/metric_types.py:62-185](), [src/evidently/pydantic_utils.py:47-51]()