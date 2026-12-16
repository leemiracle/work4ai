<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 5 Execution Engines · fetched 2026-11-19 -->

# Execution Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/core/util.py](great_expectations/core/util.py)
- [great_expectations/execution_engine/execution_engine.py](great_expectations/execution_engine/execution_engine.py)
- [great_expectations/execution_engine/pandas_execution_engine.py](great_expectations/execution_engine/pandas_execution_engine.py)
- [great_expectations/execution_engine/sparkdf_execution_engine.py](great_expectations/execution_engine/sparkdf_execution_engine.py)
- [great_expectations/execution_engine/sqlalchemy_execution_engine.py](great_expectations/execution_engine/sqlalchemy_execution_engine.py)
- [great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py](great_expectations/expectations/metrics/column_pair_map_metrics/column_pair_values_in_set.py)
- [tests/core/test_util.py](tests/core/test_util.py)
- [tests/execution_engine/test_execution_engine.py](tests/execution_engine/test_execution_engine.py)
- [tests/execution_engine/test_pandas_execution_engine.py](tests/execution_engine/test_pandas_execution_engine.py)
- [tests/execution_engine/test_sparkdf_execution_engine.py](tests/execution_engine/test_sparkdf_execution_engine.py)
- [tests/execution_engine/test_sqlalchemy_execution_engine.py](tests/execution_engine/test_sqlalchemy_execution_engine.py)
- [tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py](tests/expectations/metrics/column_map_metrics/test_unexpected_indices_and_query.py)
- [tests/expectations/metrics/test_core.py](tests/expectations/metrics/test_core.py)
- [tests/expectations/metrics/test_map_metric.py](tests/expectations/metrics/test_map_metric.py)
- [tests/integration/spark/test_spark_config.py](tests/integration/spark/test_spark_config.py)

</details>



The **Execution Engine** layer is the computational heart of Great Expectations (GX). It abstracts the underlying data processing backend (Pandas, Spark, or SQL) so that Expectations and Metrics can be defined once and executed across different environments. 

The primary responsibility of an `ExecutionEngine` is to resolve `MetricConfiguration` requests into actual `MetricValue` results by interacting with `BatchData`.

### Core Architecture

The `ExecutionEngine` base class defines the interface for loading batches, sampling, partitioning, and resolving metrics [great_expectations/execution_engine/execution_engine.py:126-154]().

#### Metric Translation Flow
When a `Validator` needs to compute a metric, it passes a `MetricConfiguration` to the engine. The engine then:
1.  Identifies the `MetricProvider` registered for that metric name [great_expectations/execution_engine/execution_engine.py:30]().
2.  Determines the **Domain** (e.g., a specific column or the whole table) using `domain_kwargs`.
3.  Executes the backend-specific computation (e.g., a SQLAlchemy query or a Pandas `apply`).

#### Entity Relationship: From Request to Result
This diagram illustrates how high-level metric requests are mapped to code entities within the engine layer.

**Metric Resolution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["'Calculate the max of column A'"]
        BACKEND["'Run this on my SQL database'"]
    end

    subgraph "Code Entity Space"
        MC["MetricConfiguration"]
        EE["ExecutionEngine (Base Class)"]
        SAEE["SqlAlchemyExecutionEngine"]
        BD["SqlAlchemyBatchData"]
        MP["MetricProvider"]
        MV["MetricValue (Result)"]

        MC -- "Defines name & domain" --> EE
        EE -- "Subclassed by" --> SAEE
        SAEE -- "References" --> BD
        SAEE -- "Look up" --> MP
        MP -- "Computes" --> MV
    end

    REQ -.-> MC
    BACKEND -.-> SAEE
```
**Sources:** [great_expectations/execution_engine/execution_engine.py:84-123](), [great_expectations/execution_engine/sqlalchemy_execution_engine.py:84-88]()

---

### Key Engine Implementations

GX provides three primary engine implementations, each optimized for its respective backend.

| Engine | Backend | Key Feature |
| :--- | :--- | :--- |
| `PandasExecutionEngine` | In-memory Python | Immediate execution using standard Pandas API [great_expectations/execution_engine/pandas_execution_engine.py:84-117](). |
| `SparkDFExecutionEngine` | Apache Spark | Distributed computation using `pyspark.sql.DataFrame` [great_expectations/execution_engine/sparkdf_execution_engine.py:118-146](). |
| `SqlAlchemyExecutionEngine` | SQL Databases | Translates metrics into SQL queries via SQLAlchemy `selectable` objects [great_expectations/execution_engine/sqlalchemy_execution_engine.py:228-260](). |

#### Engine Inheritance and Components
Each engine utilizes specialized components for data partitioning and sampling.

```mermaid
graph DT
    subgraph "ExecutionEngine Hierarchy"
        Base["ExecutionEngine (ABC)"]
        Pandas["PandasExecutionEngine"]
        Spark["SparkDFExecutionEngine"]
        SQL["SqlAlchemyExecutionEngine"]
    end

    Base <|-- Pandas
    Base <|-- Spark
    Base <|-- SQL

    subgraph "Internal Components"
        P_Part["PandasDataPartitioner"]
        S_Part["SparkDataPartitioner"]
        SQL_Part["SqlAlchemyDataPartitioner"]
    end

    Pandas --> P_Part
    Spark --> S_Part
    SQL --> SQL_Part
```
**Sources:** [great_expectations/execution_engine/pandas_execution_engine.py:151-152](), [great_expectations/execution_engine/sparkdf_execution_engine.py:55-60](), [great_expectations/execution_engine/sqlalchemy_execution_engine.py:53-58]()

---

### Metric Bundling and Optimization

One of the most critical roles of the `ExecutionEngine` is performance optimization. 

*   **Deferred Execution (SQL & Spark):** These engines support "bundling." Multiple metrics (like `column.max`, `column.min`, and `column.mean`) can be combined into a single query or Spark job to minimize data passes [great_expectations/execution_engine/execution_engine.py:139-142]().
*   **Immediate Execution (Pandas):** Computations are executed immediately as they are requested [great_expectations/execution_engine/execution_engine.py:142]().

For details on SQL optimization and dialect handling, see [SQLAlchemy Execution Engine](#5.1).

---

### Data Handling and Cloud Storage

Execution engines are responsible for translating cloud storage URLs (S3, GCS, Azure) into a format the backend can read. 

*   **Pandas:** Uses `boto3`, `google-cloud-storage`, or `azure-storage-blob` to stream data into memory [great_expectations/execution_engine/pandas_execution_engine.py:154-200]().
*   **Spark:** Configures the `SparkSession` to handle protocols like `s3a://` or `wasbs://` [great_expectations/execution_engine/sparkdf_execution_engine.py:42-43]().

For details on cloud storage initialization and reader functions, see [Pandas and Spark Execution Engines](#5.2).

### Sources:
- [great_expectations/execution_engine/execution_engine.py:1-180]()
- [great_expectations/execution_engine/sqlalchemy_execution_engine.py:1-100]()
- [great_expectations/execution_engine/pandas_execution_engine.py:84-200]()
- [great_expectations/execution_engine/sparkdf_execution_engine.py:118-180]()

---

