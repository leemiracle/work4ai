<!-- source: DeepWiki mcp.deepwiki.com · repo Data-Centric-AI-Community/fg-data-profiling · page 3 Analysis Features · fetched 2026-11-19 -->

# Analysis Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/custom_reports.md](docs/features/custom_reports.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [tests/unit/test_console.py](tests/unit/test_console.py)
- [tests/unit/test_describe.py](tests/unit/test_describe.py)
- [tests/unit/test_example.py](tests/unit/test_example.py)
- [tests/unit/test_modular.py](tests/unit/test_modular.py)

</details>



The analytical engine of `data-profiling` transforms raw data into a structured `BaseDescription` containing statistical insights, relationship mappings, and data quality indicators. This process is orchestrated by the `describe` function, which dispatches specialized analysis routines based on the inferred data types and user configuration.

The library categorizes its analysis into five primary domains:
1.  **Univariate Analysis**: Detailed statistics for individual variables.
2.  **Multivariate Analysis**: Correlations and pairwise interactions between variables.
3.  **Time-Series Analysis**: Sequential patterns and temporal dependencies.
4.  **Data Quality Alerts**: Automated identification of potential data issues.
5.  **Missing Data Analysis**: Visual and statistical summaries of data completeness.

### Analysis Workflow Architecture

The following diagram illustrates how the `ProfileReport` coordinates different analysis modules to populate the final report description.

**System Analysis Orchestration**
```mermaid
graph TD
    PR["ProfileReport"] --> DESC["describe()"]
    DESC --> SUM["ProfilingSummarizer (Univariate)"]
    DESC --> CORR["CorrelationBackend (Multivariate)"]
    DESC --> MISS["MissingDataBackend (Completeness)"]
    DESC --> ALERTS["check_alerts (Data Quality)"]

    subgraph "Natural Language Space"
        "Statistical Summaries"
        "Relationship Matrices"
        "Sparsity Patterns"
        "Data Quality Warnings"
    end

    subgraph "Code Entity Space"
        SUM_C["describe_1d()"]
        CORR_C["calculate_correlation()"]
        MISS_C["get_matrix()"]
        ALERTS_C["AlertType Enum"]
    end

    SUM --- SUM_C
    CORR --- CORR_C
    MISS --- MISS_C
    ALERTS --- ALERTS_C
```
**Sources:** [data_profiling/model/describe.py:9-70](), [tests/unit/test_describe.py:9-11]()

---

### [Univariate Variable Analysis](#3.1)
Univariate analysis is performed by `describe_1d`, which applies a chain of summarization algorithms tailored to the variable's type (e.g., Numeric, Categorical, Boolean). For numeric data, it computes moments (mean, variance), quantiles, and distribution metrics like skewness and kurtosis [tests/unit/test_describe.py:208-239](). For categorical data, it generates frequency tables and character-level analysis [tests/unit/test_describe.py:101-111]().

For details, see [Univariate Variable Analysis](#3.1).

### [Correlations and Interactions](#3.2)
The library computes relationship metrics between variables using various methods such as Pearson, Spearman, Kendall, and Phi_k. This is managed by the `CorrelationBackend`, which handles the dispatch between different calculation engines (Pandas or Spark). Additionally, it can generate pairwise interaction plots (scatter plots) for continuous variables [tests/unit/test_modular.py:84-91]().

For details, see [Correlations and Interactions](#3.2).

### [Time-Series Analysis](#3.3)
When `tsmode=True` is enabled in the configuration, the library activates specialized time-series descriptors. This includes identifying numeric sequences as time-series, computing Autocorrelation (ACF) and Partial Autocorrelation (PACF) plots, and detecting seasonality or gaps in the data sequence.

For details, see [Time-Series Analysis](#3.3).

### [Alerts and Data Quality](#3.4)
The data quality engine automatically flags potential issues using the `AlertType` enumeration. Alerts are generated based on thresholds defined in the `Settings` [tests/unit/test_describe.py:49-50](). Common alerts include `CONSTANT` variables, `HIGH_CORRELATION` between features, `MISSING` values, and `DUPLICATES` [tests/unit/test_example.py:31-38]().

**Alert Generation Logic**
```mermaid
graph LR
    subgraph "Data Input"
        DF["DataFrame"]
    end

    subgraph "Analysis Engine"
        STAT["Summary Statistics"]
        CORR["Correlation Matrix"]
    end

    subgraph "Alert Logic (src/data_profiling/model/alerts.py)"
        THRESH["Threshold Comparison"]
        ENUM["AlertType Enumeration"]
    end

    DF --> STAT
    DF --> CORR
    STAT --> THRESH
    CORR --> THRESH
    THRESH --> ENUM
    ENUM --> REPORT["Final Report Alerts"]
```
**Sources:** [data_profiling/model/describe.py:40-60](), [tests/unit/test_example.py:22-38]()

For details, see [Alerts and Data Quality](#3.4).

### [Missing Data Visualisation](#3.5)
The missing data subsystem provides a comprehensive view of data sparsity. It utilizes the `MissingDataBackend` to generate three primary visual representations: the nullity matrix, bar charts of completion, and correlation heatmaps of missingness [tests/unit/test_modular.py:92-96](). These can be toggled via the `missing_diagrams` configuration.

For details, see [Missing Data Visualisation](#3.5).

---
**Sources:**
- [tests/unit/test_describe.py:1-239]()
- [tests/unit/test_example.py:8-51]()
- [tests/unit/test_modular.py:40-105]()
- [docs/features/custom_reports.md:62-88]()

---

