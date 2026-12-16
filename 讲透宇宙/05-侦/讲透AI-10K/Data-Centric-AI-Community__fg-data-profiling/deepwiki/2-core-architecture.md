<!-- source: DeepWiki mcp.deepwiki.com · repo Data-Centric-AI-Community/fg-data-profiling · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [src/ydata_profiling/__init__.py](src/ydata_profiling/__init__.py)
- [tests/unit/test_console.py](tests/unit/test_console.py)
- [tests/unit/test_describe.py](tests/unit/test_describe.py)
- [tests/unit/test_example.py](tests/unit/test_example.py)
- [tests/unit/test_modular.py](tests/unit/test_modular.py)
- [tests/unit/test_summarizer.py](tests/unit/test_summarizer.py)

</details>



The core architecture of `fg-data-profiling` is designed as a sequential pipeline that transforms raw data (Pandas or Spark DataFrames) into a structured `ProfileReport`. This process involves multi-stage processing: configuration loading, type inference, statistical summarization, and finally, multi-format rendering.

The primary entry point for users is the `ProfileReport` class [src/data_profiling/profile_report.py:46](), which orchestrates the transition between these subsystems.

### The Profiling Pipeline

The transformation from data to report follows a rigorous flow managed by the `describe` function [src/data_profiling/model/describe.py:9](). The pipeline is designed to be backend-agnostic where possible, supporting both Pandas and PySpark [src/ydata_profiling/__init__.py:19-21]().

#### High-Level Pipeline Flow
The diagram below illustrates how a `ProfileReport` moves through the internal system entities.

**Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        DF["pd.DataFrame / Spark DataFrame"]
    end

    subgraph "Code Entity Space"
        PR["ProfileReport Class"]
        CONF["Settings (Pydantic)"]
        TS["ProfilingTypeSet"]
        SUMM["ProfilingSummarizer"]
        DESC["describe() Pipeline"]
        RENDER["Report Structure"]
    end

    subgraph "Output Space"
        HTML["HTML Report"]
        JSON["JSON Data"]
        WIDG["Jupyter Widgets"]
    end

    DF --> PR
    PR --> CONF
    CONF --> DESC
    PR --> TS
    TS --> DESC
    DESC --> SUMM
    SUMM --> DESC
    DESC --> RENDER
    RENDER --> HTML
    RENDER --> JSON
    RENDER --> WIDG
```
**Sources:** [src/data_profiling/profile_report.py:46-60](), [src/data_profiling/model/describe.py:9-15](), [src/ydata_profiling/__init__.py:11-14]()

---

### Major Subsystems

The architecture is divided into four functional pillars. Each pillar is explored in depth in its respective child page.

#### 1. Configuration System
The library uses a centralized configuration management system based on Pydantic. The `Settings` model [src/data_profiling/config.py:10]() defines all tunable parameters, from correlation thresholds to UI appearance. Users can modify behavior via YAML files, environment variables, or direct object manipulation.
*   **Key Entity:** `data_profiling.config.Settings`
*   **For details, see [Configuration System](#2.1).**

#### 2. Type Inference and TypeSet
Before analysis, every column is assigned a "Profiling Type" (e.g., Numeric, Categorical, TimeSeries, Image). This is handled by the `ProfilingTypeSet` [src/data_profiling/model/typeset.py:11](), which uses a Directed Acyclic Graph (DAG) of relations to infer types based on data content rather than just storage dtypes.
*   **Key Entity:** `data_profiling.model.typeset.ProfilingTypeSet`
*   **For details, see [Type Inference and TypeSet](#2.2).**

#### 3. Describe Pipeline and Summarizer
The "heavy lifting" occurs in the describe pipeline. It dispatches 1D summarization tasks for each column via the `ProfilingSummarizer` [src/data_profiling/model/summarizer.py:5](). This stage computes statistics, generates alerts (e.g., high cardinality, skewness), and calculates multivariate interactions like correlations.
*   **Key Entities:** `describe()`, `describe_1d()`, `ProfilingSummarizer`
*   **For details, see [Describe Pipeline and Summarizer](#2.3).**

#### 4. Report Rendering
The final stage converts the raw statistical dictionary (`BaseDescription`) into a visual presentation tree. This tree is composed of abstract UI components (Containers, Tables, Images) which are then rendered into HTML using Jinja2 templates or transformed into JSON for API consumption.
*   **Key Entity:** `data_profiling.report.presentation.core.Root`
*   **For details, see [Report Rendering and Output Formats](#2.4).**

---

### Internal Execution Logic

The following diagram bridges the natural language concepts of "profiling" to the specific code entities that execute the logic within the `ProfileReport` lifecycle.

**Logic Execution Map**
```mermaid
sequenceDiagram
    participant User
    participant PR as ProfileReport [profile_report.py]
    participant TS as ProfilingTypeSet [typeset.py]
    participant DP as describe() [describe.py]
    participant PS as ProfilingSummarizer [summarizer.py]

    User->>PR: init(df, **kwargs)
    PR->>PR: Load Settings [config.py]
    User->>PR: .get_description()
    PR->>DP: describe(config, df, summarizer, typeset)
    DP->>TS: infer_types(df)
    TS-->>DP: Type Map
    loop For each Column
        DP->>PS: summarize(series, type)
        PS-->>DP: Column Statistics
    end
    DP->>DP: Calculate Correlations & Alerts
    DP-->>PR: BaseDescription (Dict)
    PR-->>User: Return Summary
```
**Sources:** [src/data_profiling/profile_report.py:46-120](), [src/data_profiling/model/describe.py:9-40](), [src/data_profiling/model/summarizer.py:5-20](), [tests/unit/test_describe.py:9-11]()

### Data Backends
The architecture supports multiple backends by dispatching calls to specific implementations:
*   **Pandas:** The default backend for local, in-memory DataFrames [src/ydata_profiling/__init__.py:17]().
*   **Spark:** Activated when a `pyspark.sql.DataFrame` is provided, utilizing distributed computation for large-scale datasets [src/ydata_profiling/__init__.py:19-21]().

**Sources:** [src/ydata_profiling/__init__.py:1-44](), [README.md:100-117](), [setup.py:1-18]()

---

