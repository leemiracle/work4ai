<!-- source: DeepWiki mcp.deepwiki.com · repo Data-Centric-AI-Community/fg-data-profiling · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report_form.yaml](.github/ISSUE_TEMPLATE/bug_report_form.yaml)
- [.github/ISSUE_TEMPLATE/feature_request_form.yaml](.github/ISSUE_TEMPLATE/feature_request_form.yaml)
- [README.md](README.md)
- [docs/features/custom_reports.md](docs/features/custom_reports.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/index.md](docs/index.md)
- [docs/integrations/pyspark.md](docs/integrations/pyspark.md)
- [setup.py](setup.py)
- [src/ydata_profiling/__init__.py](src/ydata_profiling/__init__.py)

</details>



`fg-data-profiling` (formerly `ydata-profiling`) is a leading Python library designed to provide a one-line Exploratory Data Analysis (EDA) experience. It automates the generation of detailed reports that include descriptive statistics, data quality alerts, and complex visualizations, significantly reducing the manual effort required to understand a dataset [README.md:31-33]().

The library supports both **pandas** and **PySpark** DataFrames, allowing it to scale from small local datasets to large-scale big data environments [docs/index.md:38-39]().

### Namespace Migration
The package underwent a significant rename from `ydata-profiling` to `fg-data-profiling`. Users migrating to the current version must update their environment and imports to reflect the new `data_profiling` namespace [README.md:3-4](), [src/ydata_profiling/__init__.py:29-36]().

```python
# Old import (Deprecated)
from ydata_profiling import ProfileReport

# New import
from data_profiling import ProfileReport
```

## Key Capabilities

The core functionality of `fg-data-profiling` revolves around transforming raw data into a structured `ProfileReport` [src/data_profiling/profile_report.py:1](). Key features include:

*   **Type Inference**: Automatic detection of data types such as Categorical, Numerical, Date, and Time-Series [README.md:102]().
*   **Univariate Analysis**: Statistics (mean, median, mode) and distribution histograms for individual variables [README.md:104]().
*   **Multivariate Analysis**: Correlations, missing data diagrams, and pairwise interactions [README.md:105]().
*   **Data Quality Alerts**: Automated identification of issues like high cardinality, skewness, and constant values [README.md:115]().
*   **Dataset Comparison**: Tools to compare two different versions of a dataset (e.g., train vs. test) [README.md:109]().
*   **Flexible Output**: Reports can be exported as HTML files, JSON for pipeline integration, or interactive Jupyter widgets [README.md:110]().

**Sources:** [README.md:100-117](), [docs/index.md:25-40]()

## System Architecture

The following diagram illustrates how the natural language concept of "Profiling" maps to the internal code entities and execution flow.

### Logic Flow: From DataFrame to Report
This diagram bridges the gap between user intent and the internal `ProfileReport` orchestration.

```mermaid
graph TD
    User["User Code"] -- "Instantiates" --> PR["ProfileReport (src/data_profiling/profile_report.py)"]
    PR -- "Triggers" --> Describe["describe() (src/data_profiling/model/describe.py)"]
    
    subgraph "Execution Pipeline"
        Describe -- "Type Detection" --> TS["ProfilingTypeSet (src/data_profiling/model/typeset.py)"]
        Describe -- "Statistics" --> SUM["Summarizer (src/data_profiling/model/summarizer.py)"]
    end
    
    PR -- "Renders" --> Render["Renderer (src/data_profiling/report/renderer.py)"]
    Render -- "Export" --> HTML["to_file('report.html')"]
    Render -- "Export" --> JSON["to_json()"]
```
**Sources:** [src/data_profiling/profile_report.py:13](), [src/ydata_profiling/__init__.py:11-13](), [docs/getting-started/quickstart.md:17-59]()

### Backend Dispatching
The library uses a dispatch pattern to handle different DataFrame backends (pandas vs. Spark).

```mermaid
graph LR
    subgraph "Frontend"
        PR["ProfileReport"]
    end

    subgraph "Backend Dispatcher"
        PR -- "pandas.DataFrame" --> P_DESC["describe_pandas (src/data_profiling/model/pandas/describe_pandas.py)"]
        PR -- "pyspark.sql.DataFrame" --> S_DESC["describe_spark (src/data_profiling/model/spark/describe_spark.py)"]
    end

    subgraph "Specific Implementations"
        P_DESC --> P_CORR["Correlations (src/data_profiling/model/correlations.py)"]
        S_DESC --> S_CORR["Spark Correlations (src/data_profiling/model/spark/correlations_spark.py)"]
    end
```
**Sources:** [src/ydata_profiling/__init__.py:17-21](), [docs/integrations/pyspark.md:82-120]()

## Wiki Structure

This documentation is organized into sections that guide you from basic usage to deep technical customization:

1.  **[Getting Started](#1.1)**: Installation via pip/conda and generating your first report in a notebook or CLI.
2.  **[Key Concepts and Terminology](#1.2)**: A deep dive into the vocabulary of the library, defining what `Summarizers`, `TypeSets`, and `Alerts` are.
3.  **Core Architecture**: Detailed look at the internal pipeline, configuration system, and rendering engine.
4.  **Analysis Features**: Documentation on specific analytical modules like Time-Series, Correlations, and PII detection.
5.  **Spark Backend**: Specialized instructions and limitations for profiling large-scale data using PySpark.
6.  **Integrations & Advanced Usage**: How to use the library with Great Expectations, Streamlit, or within CI/CD pipelines.

For more details on the initial setup, see **[Getting Started](#1.1)**. For a conceptual map of the library's components, see **[Key Concepts and Terminology](#1.2)**.

**Sources:** [README.md:130-135](), [docs/index.md:43-63]()

---

