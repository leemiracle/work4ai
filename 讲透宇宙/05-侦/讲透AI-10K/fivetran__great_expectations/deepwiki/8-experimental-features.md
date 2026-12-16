<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 8 Experimental Features · fetched 2026-11-19 -->

# Experimental Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/experimental/metric_repository/batch_inspector.py](great_expectations/experimental/metric_repository/batch_inspector.py)
- [great_expectations/experimental/metric_repository/cloud_data_store.py](great_expectations/experimental/metric_repository/cloud_data_store.py)
- [great_expectations/experimental/metric_repository/data_store.py](great_expectations/experimental/metric_repository/data_store.py)
- [great_expectations/experimental/metric_repository/metric_list_metric_retriever.py](great_expectations/experimental/metric_repository/metric_list_metric_retriever.py)
- [great_expectations/experimental/metric_repository/metric_repository.py](great_expectations/experimental/metric_repository/metric_repository.py)
- [great_expectations/experimental/metric_repository/metric_retriever.py](great_expectations/experimental/metric_repository/metric_retriever.py)
- [great_expectations/experimental/metric_repository/metrics.py](great_expectations/experimental/metric_repository/metrics.py)
- [great_expectations/validator/metric_configuration.py](great_expectations/validator/metric_configuration.py)
- [tests/experimental/metric_repository/test_batch_inspector.py](tests/experimental/metric_repository/test_batch_inspector.py)
- [tests/experimental/metric_repository/test_metric_list_metric_retriever.py](tests/experimental/metric_repository/test_metric_list_metric_retriever.py)
- [tests/experimental/metric_repository/test_metric_repository.py](tests/experimental/metric_repository/test_metric_repository.py)
- [tests/validator/test_exception_info.py](tests/validator/test_exception_info.py)
- [tests/validator/test_metric_configuration.py](tests/validator/test_metric_configuration.py)

</details>



Experimental features in Great Expectations (GX) represent subsystems that are under active development and not yet part of the stable public API. These features allow for early adoption and feedback on new capabilities, such as advanced metric persistence and specialized data profiling.

The primary experimental system currently in development is the **Metric Repository**.

## Metric Repository

The `MetricRepository` system provides a structured way to compute, store, and retrieve metrics independently of the standard Validation process. Unlike traditional Expectations that return boolean success results, the Metric Repository focuses on the raw computed values (e.g., mean, null counts, row counts) and their persistence for longitudinal analysis.

### Core Components

The system is built around a few central abstractions:

*   **`Metric`**: The base generic class for all computed values. It is specialized into `TableMetric` (e.g., row counts) and `ColumnMetric` (e.g., column mean).
*   **`MetricRetriever`**: Responsible for orchestrating the computation of metrics via a `Validator`. The `MetricListMetricRetriever` specifically handles batches and maps requested `MetricTypes` to execution engine calls.
*   **`BatchInspector`**: A high-level coordinator that uses one or more `MetricRetriever` instances to produce a `MetricRun`.
*   **`MetricRepository` and `DataStore`**: Handle the persistence of `MetricRun` objects. The `CloudDataStore` implementation enables streaming these metrics to GX Cloud using JSON:API.

### Metric Computation Flow

The following diagram illustrates how the experimental classes bridge the gap between high-level requests and the internal GX `Validator`.

**Metric Retrieval Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Request: 'Compute Mean for Column A'"]
    end

    subgraph "Code Entity Space"
        [MetricListMetricRetriever] --> [MetricConfiguration]
        [MetricConfiguration] --> [Validator]
        [Validator] -- "computes" --> [Metric]
        [Metric] -- "encapsulated in" --> [MetricRun]
    end

    REQ --> [MetricListMetricRetriever]
```
Sources: [great_expectations/experimental/metric_repository/metric_retriever.py:41-58](), [great_expectations/experimental/metric_repository/metric_list_metric_retriever.py:33-43](), [great_expectations/experimental/metric_repository/batch_inspector.py:20-35]()

### Persistence Architecture

The `MetricRepository` acts as a facade over a `DataStore`, which abstracts the underlying storage mechanism (e.g., GX Cloud).

**Metric Persistence System**
```mermaid
graph LR
    subgraph "Code Entity Space"
        MR["MetricRepository"]
        DS["DataStore (ABC)"]
        CDS["CloudDataStore"]
        ORJ["orjson_dumps"]
        
        MR -- "uses" --> DS
        DS <|-- CDS
        CDS -- "serializes with" --> ORJ
    end

    subgraph "External Space"
        GXCloud["GX Cloud API"]
    end

    CDS -- "POST /metric-runs" --> GXCloud
```
Sources: [great_expectations/experimental/metric_repository/metric_repository.py:11-23](), [great_expectations/experimental/metric_repository/data_store.py:13-30](), [great_expectations/experimental/metric_repository/cloud_data_store.py:52-106]()

### Key Features
*   **Partial Failure Handling**: The `MetricRetriever` captures exceptions during computation into a `MetricException` object rather than failing the entire run [great_expectations/experimental/metric_repository/metric_retriever.py:71-108]().
*   **NumPy Serialization**: The `CloudDataStore` utilizes `orjson` with `OPT_SERIALIZE_NUMPY` to handle high-performance serialization of numeric data types common in data science workflows [great_expectations/experimental/metric_repository/cloud_data_store.py:26-34]().
*   **Typed Metrics**: The `MetricTypes` enum defines the supported surface area for column and table-level descriptive statistics [great_expectations/experimental/metric_repository/metrics.py:34-54]().

For deep technical details on implementation, serialization, and partial failure handling, see the child page:
*   **[Metric Repository](#8.1)**

Sources: [great_expectations/experimental/metric_repository/metrics.py:70-89](), [great_expectations/experimental/metric_repository/metric_retriever.py:121-142](), [great_expectations/validator/metric_configuration.py:20-63]()

---

