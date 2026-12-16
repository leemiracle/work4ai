<!-- source: DeepWiki mcp.deepwiki.com · repo Data-Centric-AI-Community/fg-data-profiling · page 5 Spark Backend · fetched 2026-11-19 -->

# Spark Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report_form.yaml](.github/ISSUE_TEMPLATE/bug_report_form.yaml)
- [.github/ISSUE_TEMPLATE/feature_request_form.yaml](.github/ISSUE_TEMPLATE/feature_request_form.yaml)
- [docs/index.md](docs/index.md)
- [docs/integrations/pyspark.md](docs/integrations/pyspark.md)
- [examples/features/spark_example.py](examples/features/spark_example.py)
- [pyproject.toml](pyproject.toml)
- [tests/backends/spark_backend/test_correlations_spark.py](tests/backends/spark_backend/test_correlations_spark.py)
- [tests/backends/spark_backend/test_descriptions_spark.py](tests/backends/spark_backend/test_descriptions_spark.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The Spark Backend enables `data-profiling` to process large-scale datasets by leveraging the distributed computing power of Apache Spark. Introduced in version 4.0.0, this integration allows users to generate comprehensive profile reports for `pyspark.sql.DataFrame` objects using a single line of code, mirroring the familiar pandas API [docs/integrations/pyspark.md:4-16]().

When a Spark DataFrame is passed to `ProfileReport`, the system automatically activates the Spark-specific execution path [docs/integrations/pyspark.md:108-120](). This backend is designed to handle datasets that exceed the memory limits of a single machine by distributing statistical computations across a Spark cluster.

### Architectural Overview

The Spark backend architecture is designed to be functionally equivalent to the pandas layer while replacing local operations with distributed Spark SQL and MLlib transformations.

#### System Mapping: From ProfileReport to Spark Entities

The following diagram illustrates how the high-level `ProfileReport` interface interacts with Spark-specific components when a Spark DataFrame is detected.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Data Scientist"]
        Report["Profile Report Generation"]
    end

    subgraph "Code Entity Space"
        PR["ProfileReport(df)"]
        SparkDF["pyspark.sql.DataFrame"]
        Summarizer["ProfilingSummarizer(use_spark=True)"]
        SparkSettings["SparkSettings"]
        SparkDesc["describe_numeric_spark.py"]
        SparkCorr["correlations_spark.py"]
    end

    User -->|Provides| SparkDF
    SparkDF --> PR
    PR -->|Dispatches| Summarizer
    Summarizer -->|Uses| SparkSettings
    Summarizer -->|Computes Stats| SparkDesc
    Summarizer -->|Computes Matrix| SparkCorr
```
**Sources:** [src/data_profiling/model/summarizer.py:53](), [tests/conftest.py:52-54](), [tests/backends/spark_backend/test_descriptions_spark.py:8-9]()

### Supported Features vs. Feature Gaps

The Spark backend currently implements a subset of the full pandas feature set, focusing on the most computationally expensive univariate and bivariate analyses.

| Feature Category | Supported in Spark | Implementation Details |
| :--- | :---: | :--- |
| **Univariate Analysis** | ✅ | Basic stats (mean, std, min, max) for Numeric, Categorical, Boolean, and Date types [docs/integrations/pyspark.md:91-94](). |
| **Correlations** | ✅ | Pearson and Spearman matrices [docs/integrations/pyspark.md:95](). |
| **Samples** | ✅ | Head and Tail retrieval [docs/integrations/pyspark.md:94](). |
| **Missing Data** | 🚧 | Partial support; advanced diagrams (matrix/heatmap) are pending [docs/integrations/pyspark.md:99](). |
| **Interactions** | 🚧 | Pending implementation [docs/integrations/pyspark.md:100](). |
| **Kendall Correlation** | ❌ | Not implemented (raises `NotImplementedError`) [tests/backends/spark_backend/test_correlations_spark.py:85-86](). |

**Sources:** [docs/integrations/pyspark.md:82-102](), [tests/backends/spark_backend/test_correlations_spark.py:80-87]()

### Backend Dispatch and Execution

The backend relies on the `ProfilingSummarizer` being initialized with `use_spark=True` [tests/conftest.py:52-54](). This triggers the use of Spark-specific computation functions, such as `spark_pearson_compute` and `spark_spearman_compute`, which utilize Spark's native aggregation capabilities [tests/backends/spark_backend/test_correlations_spark.py:11-16]().

To ensure consistency with pandas, the backend often performs permissive casting. For instance, `spark.sql.ansi.enabled` is typically set to `false` in the `SparkSession` to allow the engine to handle mixed types and NaN values more gracefully during profiling [tests/conftest.py:122]().

#### Data Flow: Distributed Computation to Report

```mermaid
graph LR
    subgraph "Spark Cluster"
        SDF["pyspark.sql.DataFrame"]
        Agg["Spark Aggregations"]
    end

    subgraph "Local Driver"
        Summarizer["ProfilingSummarizer"]
        PandasRes["pd.DataFrame (Stats)"]
        HTML["Jinja2 Template"]
    end

    SDF -->|map/reduce| Agg
    Agg -->|collect()| Summarizer
    Summarizer -->|Format| PandasRes
    PandasRes -->|Render| HTML
```
**Sources:** [docs/integrations/pyspark.md:108-120](), [tests/backends/spark_backend/test_correlations_spark.py:55-63]()

---

### Detailed Documentation

For specific information on setting up your environment or the internal code structure of the Spark modules, refer to the following child pages:

*   **[Spark Setup and Configuration](#5.1)**: Details on installing system requirements (Java, Hadoop), configuring `SparkSettings`, and managing environment variables like `PYSPARK_PYTHON`.
*   **[Spark Backend Implementation](#5.2)**: A deep dive into the `src/data_profiling/model/spark/` directory, covering how univariate statistics are calculated across partitions and the logic behind Spark correlation matrices.

**Sources:** [pyproject.toml:108-117](), [docs/integrations/pyspark.md:20-46]()

---

