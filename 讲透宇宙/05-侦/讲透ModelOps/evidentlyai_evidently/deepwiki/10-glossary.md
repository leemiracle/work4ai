<!-- source: DeepWiki mcp.deepwiki.com · repo evidentlyai/evidently · page 10 Glossary · fetched 2026-11-28 -->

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