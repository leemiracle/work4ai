# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/features/custom_reports.md](docs/features/custom_reports.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [examples/integrations/ydata_fabric_pipelines/data_profiling.ipynb](examples/integrations/ydata_fabric_pipelines/data_profiling.ipynb)
- [examples/titanic/titanic_cloud.ipynb](examples/titanic/titanic_cloud.ipynb)
- [setup.py](setup.py)
- [src/ydata_profiling/__init__.py](src/ydata_profiling/__init__.py)

</details>



The `fg-data-profiling` package provides a one-line Exploratory Data Analysis (EDA) experience for pandas and Spark DataFrames. It extends the standard `df.describe()` functionality by generating comprehensive reports that include type inference, univariate and multivariate statistics, correlations, and data quality alerts [README.md:31-34]().

## Installation

`fg-data-profiling` can be installed via standard Python package managers or from source.

### Using pip
The primary method for installation is through `pip`.
```bash
pip install -U fg-data-profiling
```
[docs/getting-started/installation.md:8-9]()

### Using conda
The package is available on the `conda-forge` channel. It is recommended to create a dedicated environment.
```bash
conda create -n data-profiling
conda activate data-profiling
conda install -c conda-forge fg-data-profiling
```
[docs/getting-started/installation.md:30-34]()

### Optional Dependency Extras
The library provides several "extras" to include additional functionality while keeping the base installation lightweight:

| Extra | Purpose |
| :--- | :--- |
| `[notebook]` | Support for interactive Jupyter widgets and progress bars [docs/getting-started/installation.md:77](). |
| `[unicode]` | Detailed Unicode analysis (scripts, blocks, character categories) [docs/getting-started/installation.md:78](). |
| `[pyspark]` | Support for the PySpark engine to profile large-scale datasets [docs/getting-started/installation.md:79](). |

Example installation with extras:
```bash
pip install -U "fg-data-profiling[notebook, unicode, pyspark]"
```
[docs/getting-started/installation.md:82-84]()

### From Source
To install the latest development version, clone the repository and use `setup.py` [setup.py:16-18]():
```bash
git clone https://github.com/Data-Centric-AI-Community/fg-data-profiling.git
cd fg-data-profiling
python setup.py install
```
[docs/getting-started/installation.md:60-65]()

---

## Quickstart

The core entity in the codebase is the `ProfileReport` class [src/ydata_profiling/__init__.py:13](). This class orchestrates the data flow from a raw DataFrame to a rendered report.

### Basic Usage
To generate a report, initialize `ProfileReport` with a pandas `DataFrame`.

```python
import pandas as pd
from data_profiling import ProfileReport

# Load data
df = pd.read_csv("data.csv")

# Generate report
profile = ProfileReport(df, title="Profiling Report")
```
[README.md:87-98]()

### Exporting Results
The `ProfileReport` object provides several methods to export the generated analysis:

1.  **HTML File**: Generates a standalone interactive web page.
    ```python
    profile.to_file("report.html")
    ```
    [docs/getting-started/quickstart.md:49]()
2.  **JSON**: Useful for integrating profiling metadata into automated pipelines.
    ```python
    json_data = profile.to_json()
    profile.to_file("report.json")
    ```
    [docs/getting-started/quickstart.md:56-59]()
3.  **Jupyter Widgets**: Renders an interactive UI directly inside a notebook cell.
    ```python
    profile.to_widgets()
    ```
    [docs/getting-started/quickstart.md:32]()
4.  **IFrame**: Embeds the HTML report in a notebook iframe.
    ```python
    profile.to_notebook_iframe()
    ```
    [docs/getting-started/quickstart.md:38]()

---

## Data Flow and Architecture

The following diagrams illustrate the transition from high-level user commands to the internal code entities that handle the profiling logic.

### User Interaction to Code Entities
This diagram bridges the "Natural Language Space" (actions) to the "Code Entity Space" (classes and methods).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Load Data"] --> B["Create Profile"]
        B --> C["Export Results"]
    end

    subgraph "Code Entity Space"
        B1["pd.DataFrame / spark.sql.DataFrame"]
        B2["ProfileReport(df, **kwargs)"]
        C1["to_file()"]
        C2["to_widgets()"]
        C3["to_json()"]
    end

    A -.-> B1
    B -.-> B2
    C -.-> C1
    C -.-> C2
    C -.-> C3

    B2 --> D["src/data_profiling/profile_report.py"]
    C1 --> E["src/data_profiling/report/renderer/html.py"]
```
**Sources:** [src/ydata_profiling/__init__.py:11-14](), [docs/getting-started/quickstart.md:9-18](), [docs/getting-started/quickstart.md:43-60]()

### Internal Data Processing Flow
This diagram shows how data flows through the system components during a standard profiling run.

```mermaid
graph LR
    Input["Raw DataFrame"] --> PR["ProfileReport"]
    
    subgraph "Internal Pipeline"
        PR --> Config["Settings (config.py)"]
        Config --> Infer["Type Inference (visions)"]
        Infer --> Summarize["Summarizer (describe.py)"]
        Summarize --> Desc["BaseDescription"]
    end
    
    Desc --> HTML["HTML Renderer"]
    Desc --> Widget["Widget Renderer"]
    Desc --> JSON["JSON Formatter"]
    
    HTML --> Output[".html file"]
    Widget --> NB["Jupyter Notebook"]
    JSON --> JS[".json file"]
```
**Sources:** [README.md:100-110](), [docs/features/custom_reports.md:29-34](), [src/ydata_profiling/__init__.py:17-21]()

---

## Migration from `ydata-profiling`
If you are moving from the previous package namespace, you must update your environment and imports.

1.  **Uninstall old package**: `pip uninstall ydata-profiling` [README.md:43]()
2.  **Install new package**: `pip install fg-data-profiling` [README.md:49]()
3.  **Update imports**: Change `import ydata_profiling` to `import data_profiling` [README.md:62]().

The package includes a compatibility layer in `src/ydata_profiling/__init__.py` that issues a `DeprecationWarning` if the old namespace is used [src/ydata_profiling/__init__.py:29-36]().

**Sources:**
- `README.md` [3-128]()
- `setup.py` [1-18]()
- `src/ydata_profiling/__init__.py` [1-44]()
- `docs/getting-started/installation.md` [1-85]()
- `docs/getting-started/quickstart.md` [1-103]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/ydata_profiling/__init__.py](src/ydata_profiling/__init__.py)
- [tests/backends/spark_backend/test_correlations_spark.py](tests/backends/spark_backend/test_correlations_spark.py)
- [tests/backends/spark_backend/test_descriptions_spark.py](tests/backends/spark_backend/test_descriptions_spark.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/test_console.py](tests/unit/test_console.py)
- [tests/unit/test_describe.py](tests/unit/test_describe.py)
- [tests/unit/test_example.py](tests/unit/test_example.py)
- [tests/unit/test_modular.py](tests/unit/test_modular.py)

</details>



This page defines the core domain vocabulary and technical entities used throughout the `fg-data-profiling` codebase. Understanding these concepts is essential for navigating the pipeline that transforms raw data into an interactive report.

## Conceptual Map

The following diagram illustrates the relationship between high-level concepts and their implementation in the code.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input (DataFrame)"]
        B["Configuration"]
        C["Type Inference"]
        D["Statistical Analysis"]
        E["Data Quality Issues"]
        F["Interactive Report"]
    end

    subgraph "Code Entity Space"
        A1["pandas.DataFrame / pyspark.sql.DataFrame"]
        B1["data_profiling.config.Settings"]
        C1["data_profiling.model.typeset.ProfilingTypeSet"]
        D1["data_profiling.model.summarizer.ProfilingSummarizer"]
        E1["data_profiling.model.alerts.Alert"]
        F1["data_profiling.profile_report.ProfileReport"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    F --- F1

    A1 --> F1
    B1 --> F1
    C1 --> D1
    D1 --> F1
    E1 --> D1
```
Sources: [src/data_profiling/profile_report.py:1-13](), [src/data_profiling/config.py:8-15](), [src/data_profiling/model/typeset.py:11-17]()

---

## Core Entities

### ProfileReport
The `ProfileReport` is the primary entry point for the library. It acts as a controller that orchestrates the data analysis and report generation. It maintains an internal state including the input data, the calculated description, and the rendered output.

*   **Key Responsibilities**: Managing the lifecycle of the profiling process, from initial data ingestion to exporting results.
*   **Storage**: It uses a multi-stage cache to store the `BaseDescription`, HTML strings, and Jupyter widgets to avoid redundant computations.
*   **Methods**:
    *   `get_description()`: Triggers the calculation pipeline if not already cached. [tests/unit/test_modular.py:40-57]()
    *   `to_file()`, `to_html()`, `to_json()`: Export the results into various formats. [tests/unit/test_example.py:40-47]()

### Settings
The configuration of the profiling engine is managed via the `Settings` class (and `SparkSettings` for Spark backends). These are Pydantic models that define thresholds, plot parameters, and feature toggles.

*   **Presets**: Shorthand configurations like `minimal=True` or `explorative=True` can be passed to `ProfileReport` to quickly adjust the depth of analysis. [tests/unit/test_console.py:35-48]()
*   **Hierarchy**: Settings are organized into groups such as `vars` (per-type settings), `correlations`, and `interactions`. [tests/unit/test_modular.py:41-54]()

### TypeSet (ProfilingTypeSet)
Based on the `visions` library, the `ProfilingTypeSet` is responsible for semantic type inference. It maps raw data types (like `float64` or `object`) to semantic types (like `Numeric`, `Categorical`, or `URL`).

*   **Implementation**: Defined in `data_profiling.model.typeset.ProfilingTypeSet`. [src/data_profiling/model/typeset.py:11-17]()
*   **Logic**: It uses a Directed Acyclic Graph (DAG) of relations to attempt casting and validating data against specific types.

### Summarizer (ProfilingSummarizer)
The `ProfilingSummarizer` is the execution engine that calculates statistics for each variable. It dispatches specific calculation logic based on the type identified by the `TypeSet`.

*   **Logic**: It uses a handler-based approach where different functions (e.g., `describe_numeric_1d`) are registered to handle specific semantic types. [src/data_profiling/model/summary.py:10-11]()
*   **Backend Dispatch**: It handles the logic for both `pandas` and `pyspark` backends. [tests/conftest.py:46-54]()

---

## Data Flow and Intermediate Objects

### BaseDescription
The `BaseDescription` is the "Source of Truth" for a profile. It is a dictionary-like structure (implemented as a dataclass) containing all raw statistics, correlation matrices, and alerts. It is the bridge between the **Analysis** phase and the **Rendering** phase.

*   **Content**: Includes `table` statistics (global metadata) and `variables` (per-column statistics). [tests/unit/test_example.py:49-49]()

### Alerts
Alerts are data quality notifications generated during the summarization process. Each alert has an `AlertType` (e.g., `CONSTANT`, `HIGH_CORRELATION`, `SKEWED`).

*   **Generation**: Alerts are triggered when calculated statistics exceed thresholds defined in `Settings`. [README.md:112-116]()

---

## Backend Split: Pandas vs. Spark

The library maintains a strict separation between data processing backends to support both local (pandas) and distributed (Spark) workloads.

**Backend Dispatch Architecture**
```mermaid
graph LR
    subgraph "Common Interface"
        PR["ProfileReport"]
        S["Settings"]
    end

    subgraph "Pandas Backend"
        PB["model.pandas"]
        DPP["describe_1d (Pandas)"]
        CP["correlations_pandas"]
    end

    subgraph "Spark Backend"
        SB["model.spark"]
        DPS["describe_1d (Spark)"]
        CS["correlations_spark"]
    end

    PR --> S
    S --> PB
    S --> SB
    PB --> DPP
    PB --> CP
    SB --> DPS
    SB --> CS
```

| Feature | Pandas Backend | Spark Backend |
| :--- | :--- | :--- |
| **Execution** | Single-node, in-memory. | Distributed, lazy evaluation. |
| **Summarizer** | `describe_1d` using NumPy/SciPy. | `describe_1d` using Spark SQL functions. |
| **Correlations** | Full support (Pearson, Spearman, Kendall, Phi_k). | Partial support (Pearson, Spearman). [tests/backends/spark_backend/test_correlations_spark.py:80-86]() |
| **Entry Point** | `import data_profiling` | Auto-detected if `pyspark` is installed. [src/ydata_profiling/__init__.py:19-21]() |

Sources: [src/ydata_profiling/__init__.py:16-21](), [tests/backends/spark_backend/test_descriptions_spark.py:8-12](), [tests/backends/spark_backend/test_correlations_spark.py:1-16]()

---

# Page: Core Architecture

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

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced_settings/analytics.md](docs/advanced_settings/analytics.md)
- [docs/advanced_settings/available_settings.md](docs/advanced_settings/available_settings.md)
- [docs/advanced_settings/caching.md](docs/advanced_settings/caching.md)
- [docs/advanced_settings/changing_settings.md](docs/advanced_settings/changing_settings.md)
- [docs/advanced_settings/tables/config_general.csv](docs/advanced_settings/tables/config_general.csv)
- [docs/advanced_settings/tables/config_html.csv](docs/advanced_settings/tables/config_html.csv)
- [docs/features/comparing_datasets.md](docs/features/comparing_datasets.md)
- [docs/features/metadata.md](docs/features/metadata.md)
- [examples/hcc/eda-with-feature-comparison.ipynb](examples/hcc/eda-with-feature-comparison.ipynb)
- [examples/integrations/great_expectations/great_expectations_example.py](examples/integrations/great_expectations/great_expectations_example.py)
- [mkdocs.yml](mkdocs.yml)
- [tests/unit/test_config.py](tests/unit/test_config.py)

</details>



The configuration system in `data-profiling` is a robust, hierarchical structure built on **Pydantic** models. It governs every aspect of the profiling pipeline, from resource allocation (thread pools) and type inference thresholds to the visual styling of the final HTML report. The system supports multiple input formats (YAML, environment variables, Python dictionaries) and provides shorthand presets for common use cases like performance-optimized "minimal" profiling or privacy-focused "sensitive" data handling.

## Core Configuration Architecture

The configuration is centered around the `Settings` class, which aggregates several sub-models representing different logical groups of settings.

### Pydantic Models and Hierarchy
The system uses Pydantic for validation and type enforcement. The primary entry point is the `Settings` model, which contains nested models such as `HtmlSettings`, `VarSettings`, and `CorrelationsSettings` [src/data_profiling/config.py:1-100](). For Spark-specific execution, `SparkSettings` extends the base configuration to include cluster-specific parameters [src/data_profiling/config.py:101-150]().

**Relationship between Natural Language and Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["General Settings"]
        B["Variable Summaries"]
        C["Visual Style"]
        D["Correlations"]
    end

    subgraph "Code Entity Space (src/data_profiling/config.py)"
        A --> E["Settings.pool_size"]
        A --> F["Settings.title"]
        B --> G["VarSettings"]
        C --> H["HtmlSettings"]
        D --> I["CorrelationsSettings"]
    end

    E["pool_size"] --- E_val["int"]
    F["title"] --- F_val["str"]
    G --- G_type["NumVars, CatVars, etc."]
```
Sources: [src/data_profiling/config.py:1-150](), [docs/advanced_settings/available_settings.md:1-15]()

## Configuration Groups

Settings are organized into functional groups to allow granular control over the profiling engine:

| Group | Description | Key Parameters |
| :--- | :--- | :--- |
| **General** | Global execution and metadata. | `title`, `pool_size`, `progress_bar` |
| **Vars** | Logic for specific variable types. | `num`, `cat`, `image`, `timeseries`, `bool` |
| **Correlations**| Thresholds and calculation toggles. | `pearson`, `spearman`, `phi_k`, `cramers` |
| **Missing Data**| Visualization toggles for missingness. | `matrix`, `bar`, `heatmap`, `dendrogram` |
| **HTML** | Report appearance and minification. | `minify_html`, `use_local_assets`, `style.theme` |
| **Dataset** | Metadata for the "About" section. | `description`, `creator`, `url`, `copyright_year` |

Sources: [docs/advanced_settings/tables/config_general.csv:1-5](), [docs/advanced_settings/tables/config_html.csv:1-9](), [docs/features/metadata.md:1-30]()

## The Three Ways to Change Settings

The configuration system supports a priority-based resolution of settings from three distinct sources.

### 1. Through Code (Direct Manipulation)
Settings can be passed during the instantiation of a `ProfileReport` or modified post-instantiation via the `config` attribute [tests/unit/test_config.py:4-14]().

```python
# During instantiation
profile = ProfileReport(df, title="Custom Title", pool_size=4)

# Post-instantiation
profile.config.html.minify_html = False
```

### 2. Through YAML Files
The library ships with `config_default.yaml` and `config_minimal.yaml`. Users can provide their own YAML file via the `config_file` parameter [docs/advanced_settings/changing_settings.md:45-66]().

### 3. Through Environment Variables
Any setting can be overridden using environment variables prefixed with `PROFILE_`. For example, `PROFILE_TITLE` overrides `config.title`, and complex nested objects can be passed as JSON strings via variables like `PROFILE_PLOT` [tests/unit/test_config.py:27-34]().

**Data Flow for Configuration Resolution**

```mermaid
graph LR
    ENV["Environment Variables (PROFILE_*)"] --> RESOLVER["Config Resolver"]
    YAML["YAML File (config_file=)"] --> RESOLVER
    CODE["Python Dict / Args"] --> RESOLVER
    
    RESOLVER --> MODEL["Pydantic Settings Object"]
    MODEL --> DESCRIBE["Describe Pipeline"]
    MODEL --> RENDER["Report Renderer"]
```
Sources: [docs/advanced_settings/changing_settings.md:1-88](), [tests/unit/test_config.py:27-34]()

## Shorthand Presets and Shorthands

To simplify common configurations, the system provides "shorthands" and "presets."

### Configuration Shorthands
Shorthands allow users to disable entire sections of the report by passing `None` to the corresponding parameter in the `ProfileReport` constructor [tests/unit/test_config.py:16-25]().
- `samples=None`: Disables the head/tail dataset preview.
- `correlations=None`: Disables all correlation matrix calculations.
- `missing_diagrams=None`: Disables all missing value visualizations.
- `interactions=None`: Disables pairwise scatter plots.

### Presets
- **Minimal (`minimal=True`)**: Loads `config_minimal.yaml`. It disables expensive computations like correlations and interactions, making it suitable for very large datasets [docs/advanced_settings/changing_settings.md:53-55]().
- **Explorative (`explorative=True`)**: Enables deeper analysis, such as identifying variable interactions and more complex correlations [examples/integrations/great_expectations/great_expectations_example.py:14]().
- **Sensitive (`sensitive=True`)**: Automatically redacts potential PII. It disables samples, duplicate previews, and enables redaction for `CatVars` and `TextVars` [docs/features/sensitive_data.md]().

## Caching and Invalidation
The `ProfileReport` object caches results at different stages (description, report structure, HTML). If settings are changed after a report has already been computed, the cache must be invalidated to reflect the changes [docs/advanced_settings/caching.md:1-11]().

```python
# Invalidate all caches
profile.invalidate_cache()

# Invalidate only the HTML rendering
profile.invalidate_cache("rendering")
```
Sources: [docs/advanced_settings/caching.md:1-11]()

---

# Page: Type Inference and TypeSet

# Type Inference and TypeSet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/issues/test_issue397.py](tests/issues/test_issue397.py)
- [tests/issues/test_issue664.py](tests/issues/test_issue664.py)
- [tests/issues/test_issue72.py](tests/issues/test_issue72.py)
- [tests/unit/test_console.py](tests/unit/test_console.py)
- [tests/unit/test_describe.py](tests/unit/test_describe.py)
- [tests/unit/test_example.py](tests/unit/test_example.py)
- [tests/unit/test_modular.py](tests/unit/test_modular.py)
- [tests/unit/test_pd_future_infer_string.py](tests/unit/test_pd_future_infer_string.py)
- [tests/unit/test_typeset_custom.py](tests/unit/test_typeset_custom.py)
- [tests/unit/test_typeset_default.py](tests/unit/test_typeset_default.py)

</details>



The type inference system is the foundational layer of the data-profiling pipeline. It is responsible for mapping raw pandas or Spark data types into a rich set of semantic profiling types. This system is built upon the `visions` library, extending it with custom relations and logic specific to data quality and exploratory analysis.

## Overview of ProfilingTypeSet

The `ProfilingTypeSet` is the central class that manages the collection of supported types and the relationships between them. It determines how a column is classified—for instance, deciding whether a series of integers should be treated as `Numeric` or `Categorical` based on user-defined thresholds.

### Supported Profiling Types
The system supports the following internal types:
*   **Numeric**: Continuous or discrete numerical values (integers, floats, complex numbers).
*   **Categorical**: Discrete values with limited cardinality.
*   **Boolean**: Binary values (True/False, 0/1, Yes/No).
*   **DateTime**: Temporal data points.
*   **Text**: General string data.
*   **URL**: Web addresses.
*   **File / Path**: Local or network file system references.
*   **Image**: Image files (often analyzed for EXIF metadata).
*   **TimeSeries**: Numeric sequences identified as temporal series.
*   **Unsupported**: Types that cannot be profiled (e.g., complex nested dicts or mixed objects).

**Sources:** [data_profiling/model/typeset.py:11-11](), [tests/unit/test_typeset_default.py:111-118](), [tests/unit/test_typeset_custom.py:147-153]()

## Implementation and Data Flow

The inference process follows a Directed Acyclic Graph (DAG) traversal provided by the `visions` backend. When a `ProfileReport` is initialized, it uses a `ProfilingTypeSet` instance (configured via `Settings`) to inspect each column.

### The Inference Logic
The logic distinguishes between **membership** (does the data currently match this type?) and **inference** (can the data be cast/converted to this type?).

1.  **Base Type Detection**: The system first checks if the raw dtype satisfies the requirements of a base type (e.g., `Numeric` or `DateTime`).
2.  **Relation Traversal**: If a column is initially identified as `Text`, the system attempts to traverse relations to see if it can be more specifically typed as a `URL`, `Path`, or `DateTime`.
3.  **Threshold-Based Conversion**: For numerical data, the `low_categorical_threshold` setting determines if a `Numeric` type should be downgraded to `Categorical`.

### Code Entity Map: Type Inference Pipeline

The following diagram maps the conceptual inference flow to the specific classes and functions in the codebase.

Title: Type Inference Code Entity Map
```mermaid
graph TD
    subgraph "Input Space"
        DF["pd.DataFrame / Spark DataFrame"]
    end

    subgraph "Core Logic (src/data_profiling/model/)"
        TS["ProfilingTypeSet (typeset.py)"]
        D1D["describe_1d (summary.py)"]
        REL["typeset_relations.py"]
    end

    subgraph "Type Entities"
        NUM["Numeric"]
        CAT["Categorical"]
        BOOL["Boolean"]
        DT["DateTime"]
        TXT["Text"]
    end

    DF --> D1D
    D1D --> TS
    TS --> REL
    REL --> NUM
    REL --> CAT
    REL --> BOOL
    REL --> DT
    REL --> TXT

    style TS stroke-width:2px
    style D1D stroke-width:2px
```
**Sources:** [data_profiling/model/typeset.py:19-19](), [tests/unit/test_describe.py:9-11](), [tests/unit/test_describe.py:52-52]()

## Handler DAG and Relations

The `ProfilingTypeSet` uses `typeset_relations.py` (referenced via implementation) to define how types evolve. For example, a `Text` series that contains only "True" and "False" strings can be inferred as `Boolean`.

### Threshold Logic Example
A common point of configuration is the `low_categorical_threshold`. If a numeric column has fewer unique values than this threshold, it is treated as `Categorical` to provide more relevant statistics (like frequency tables instead of histograms).

| Scenario | Config Value | Data | Resulting Type |
| :--- | :--- | :--- | :--- |
| `low_categorical_threshold` | 0 | `[1, 2, 3, 3]` | `Numeric` |
| `low_categorical_threshold` | 5 | `[1, 2, 3, 3]` | `Categorical` |

**Sources:** [tests/unit/test_describe.py:49-50](), [tests/issues/test_issue72.py:11-48](), [tests/unit/test_typeset_custom.py:143-145]()

## Type Schema Overrides

Users can manually override the inference engine by providing a `type_schema` in the `ProfileReport` constructor. This forces the system to skip inference for specific columns and use the provided type directly.

### Type Mapping Implementation

Title: Mapping Raw Data to Profiling Types
```mermaid
graph LR
    subgraph "Raw Data (Pandas/Spark)"
        INT["int64 / IntegerType"]
        OBJ["object / StringType"]
        FLT["float64 / DoubleType"]
    end

    subgraph "Inference Engine (ProfilingTypeSet)"
        INF{"Inference DAG"}
    end

    subgraph "Internal Profiling Types"
        Numeric["Numeric"]
        Categorical["Categorical"]
        Text["Text"]
        Boolean["Boolean"]
    end

    INT --> INF
    OBJ --> INF
    FLT --> INF

    INF --> Numeric
    INF --> Categorical
    INF --> Text
    INF --> Boolean

    Numeric -.->|"n_distinct < threshold"| Categorical
```
**Sources:** [tests/unit/test_typeset_default.py:111-118](), [tests/issues/test_issue397.py:23-30](), [tests/unit/test_typeset_custom.py:166-207]()

## Special Case Handling

### Infinite and NaN Values
The inference engine must account for non-standard values. `Numeric` types track `n_infinite` and `p_infinite` [tests/issues/test_issue397.py:32-37](). For `Boolean` types, the system handles nullable booleans (including `np.nan` or `pd.NA`) by mapping them to a specialized boolean logic that preserves the null count [tests/unit/test_describe.py:126-138]().

### Complex and Mixed Types
*   **Complex Numbers**: These are generally mapped to `Numeric` [tests/unit/test_typeset_default.py:138-145]().
*   **Mixed Types**: Columns containing a mix of strings and integers are often classified as `Unsupported` or `Categorical` depending on the distribution and configuration [tests/unit/test_typeset_custom.py:206-206]().
*   **Empty/Null Series**: A series containing only `NaN` or `None` is classified as `Unsupported` [tests/unit/test_typeset_default.py:202-203](), [tests/issues/test_issue664.py:11-19]().

**Sources:** [tests/issues/test_issue397.py:32-37](), [tests/unit/test_describe.py:126-138](), [tests/unit/test_typeset_default.py:138-145](), [tests/unit/test_typeset_default.py:202-203](), [tests/issues/test_issue664.py:11-19]()

---

# Page: Describe Pipeline and Summarizer

# Describe Pipeline and Summarizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/test_console.py](tests/unit/test_console.py)
- [tests/unit/test_describe.py](tests/unit/test_describe.py)
- [tests/unit/test_example.py](tests/unit/test_example.py)
- [tests/unit/test_modular.py](tests/unit/test_modular.py)
- [tests/unit/test_summarizer.py](tests/unit/test_summarizer.py)
- [tests/unit/test_summary.py](tests/unit/test_summary.py)
- [tests/unit/test_summary_algos.py](tests/unit/test_summary_algos.py)

</details>



The `describe` pipeline is the central engine of the profiling process. It transforms a raw DataFrame into a structured `BaseDescription` object by orchestrating type inference, univariate analysis, and multivariate statistical computations. This pipeline is primarily managed in `src/data_profiling/model/describe.py` and relies on the `ProfilingSummarizer` to dispatch variable-specific algorithms.

## The Execution Path of `describe()`

The `describe()` function [src/data_profiling/model/describe.py:46-110]() serves as the entry point for the profiling logic. It follows a sequential execution flow to populate the final summary.

### 1. Preprocessing and Metadata
The pipeline begins by capturing dataset-level metadata and initializing the summary structure. It calculates table-level statistics such as the number of observations, number of variables, and memory usage via `get_table_stats` [src/data_profiling/model/table.py:10-50]().

### 2. Univariate Analysis (1D Describe)
The pipeline iterates through each column in the DataFrame. For each column, it performs:
*   **Type Inference**: The `ProfilingTypeSet` determines the logical type (e.g., Numeric, Categorical, TimeSeries).
*   **Summary Dispatch**: The `describe_1d` function [src/data_profiling/model/summary.py:15-60]() is called, which utilizes the `ProfilingSummarizer` to apply a chain of handlers based on the inferred type.

### 3. Multivariate and Global Analysis
Once univariate statistics are gathered, the pipeline executes global checks:
*   **Correlations**: Calculates correlation matrices (Pearson, Spearman, etc.) [src/data_profiling/model/correlations.py:20-80]().
*   **Interactions**: Computes pairwise interactions (e.g., scatter plots) if configured [src/data_profiling/model/describe.py:85-90]().
*   **Missing Data**: Generates missing value visualizations (matrix, bar, heatmap).
*   **Duplicates**: Identifies duplicate rows within the dataset.

### 4. Alert Generation
The final step in the pipeline is the generation of `Alerts` [src/data_profiling/model/alerts.py:10-100](). It analyzes the calculated statistics against thresholds defined in the `Settings` to flag issues like high cardinality, constant values, or high correlation.

### Data Flow Diagram: Raw Data to BaseDescription

"This diagram illustrates how the `describe()` function orchestrates various components to produce the final description."

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw DataFrame"]
        Output["BaseDescription Object"]
    end

    subgraph "Code Entity Space"
        DF["pd.DataFrame / Spark DataFrame"]
        DESC["describe() in model/describe.py"]
        STATS["get_table_stats()"]
        D1D["describe_1d() in model/summary.py"]
        SUMM["ProfilingSummarizer.summarize()"]
        CORR["calculate_correlation()"]
        ALERTS["get_alerts() in model/alerts.py"]
    end

    Input --> DF
    DF --> DESC
    DESC --> STATS
    DESC --> D1D
    D1D --> SUMM
    DESC --> CORR
    DESC --> ALERTS
    ALERTS --> Output
    STATS --> Output
    SUMM --> Output
    CORR --> Output
```
Sources: [src/data_profiling/model/describe.py:46-110](), [src/data_profiling/model/summary.py:15-60](), [src/data_profiling/model/table.py:10-50]().

---

## ProfilingSummarizer and Handler Composition

The `ProfilingSummarizer` [src/data_profiling/model/summarizer.py:20-100]() implements a flexible architecture for computing statistics. It uses a `BaseSummarizer` as a foundation and composes multiple `Handler` objects into a processing DAG (Directed Acyclic Graph).

### BaseSummarizer and Dispatch
The summarizer maintains a mapping between logical types and a sequence of summary functions. When `summarize()` is called, it identifies the correct handler for the given type and executes the associated algorithms.

### Summary Algorithms
The `summary_algorithms` module contains the actual logic for computing metrics. These are organized into functional units:
*   **`describe_counts`**: Computes value counts and basic frequencies [src/data_profiling/model/summary_algorithms.py:7-40]().
*   **`describe_generic`**: Handles missing values and basic item counts [src/data_profiling/model/summary_algorithms.py:48-60]().
*   **`describe_supported`**: Calculates distinct counts and uniqueness percentages [src/data_profiling/model/summary_algorithms.py:53-65]().
*   **`histogram_compute`**: Generates data for histograms and mini-histograms [src/data_profiling/model/summary_algorithms.py:10-25]().

### Component Interaction: Summarizer and Algorithms

"This diagram maps the logical summary types to the specific functions in the `summary_algorithms` module."

```mermaid
graph LR
    subgraph "ProfilingSummarizer Dispatch"
        PS["ProfilingSummarizer"]
        H_NUM["Numeric Handler"]
        H_CAT["Categorical Handler"]
    end

    subgraph "summary_algorithms.py"
        ALG_GEN["describe_generic()"]
        ALG_CNT["describe_counts()"]
        ALG_SUP["describe_supported()"]
        ALG_HIST["histogram_compute()"]
    end

    PS -- "Dispatch" --> H_NUM
    PS -- "Dispatch" --> H_CAT
    
    H_NUM --> ALG_GEN
    H_NUM --> ALG_CNT
    H_NUM --> ALG_HIST
    
    H_CAT --> ALG_GEN
    H_CAT --> ALG_CNT
    H_CAT --> ALG_SUP
```
Sources: [src/data_profiling/model/summarizer.py:5-30](), [src/data_profiling/model/summary_algorithms.py:1-80](), [tests/unit/test_summarizer.py:11-68]().

---

## Implementation Details

### Table Statistics
Table-level statistics are gathered early to provide context for the rest of the profiling. This includes the total count of cells, missing cells, and the memory footprint of the DataFrame.
*   **Function**: `get_table_stats(config, df, variable_stats)` [src/data_profiling/model/table.py:8-15]().

### Per-Column Dispatch
The `describe_1d` function is the bridge between the high-level pipeline and the low-level summarizer. It ensures that the correct `ProfilingTypeSet` is used to identify column types before passing them to the summarizer.
*   **Function**: `describe_1d(config, series, summarizer, typeset)` [src/data_profiling/model/summary.py:10-52]().

### Summary Algorithm Composition
The summarizer does not perform calculations itself; it delegates to specific functions that return a dictionary of results. These dictionaries are merged to form the complete description for a variable.
| Algorithm | Responsibility |
| :--- | :--- |
| `describe_counts` | Frequency tables, mode, and value counts. |
| `describe_generic` | Row counts, missing values ($n$ and $\%$). |
| `describe_supported` | Distinct values, uniqueness, and commonality. |
| `histogram_compute` | Binning logic and density calculations. |

Sources: [src/data_profiling/model/summary_algorithms.py:7-72](), [tests/unit/test_summary_algos.py:7-81](), [tests/unit/test_describe.py:47-63]().

---

# Page: Report Rendering and Output Formats

# Report Rendering and Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/notebooks/lazy_pipeline.ipynb](tests/notebooks/lazy_pipeline.ipynb)
- [tests/notebooks/meteorites.ipynb](tests/notebooks/meteorites.ipynb)
- [tests/notebooks/titanic.ipynb](tests/notebooks/titanic.ipynb)
- [tests/unit/test_formatters.py](tests/unit/test_formatters.py)
- [tests/unit/test_output.py](tests/unit/test_output.py)

</details>



This page details the transformation of analytical data into user-facing reports. The rendering layer converts the raw `BaseDescription` dictionary (produced by the summarization pipeline) into a structured presentation tree, which is then rendered via Jinja2 templates or interactive widgets.

## Rendering Pipeline Overview

The transformation process follows a strict hierarchy from data to visual representation. The `ProfileReport` object manages this lifecycle, utilizing a multi-stage cache to prevent redundant computations.

### From Description to Presentation Tree
The primary transformation occurs when the `BaseDescription` is passed to the report structure generator. This process converts statistical results into a "Root" presentation tree consisting of logical components:
*   **Containers**: Grouping elements for layout.
*   **Variables**: Type-specific displays for individual columns.
*   **Collapse/Dropdown**: Interactive elements for hiding/showing detail.
*   **HTML/Image**: Leaf nodes containing raw rendered content or plots.

### Data Flow Diagram
The following diagram traces the flow from the `BaseDescription` (Natural Language Space) to the rendered output methods (Code Entity Space).

**Figure 1: Rendering Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Statistical Summary"]
        B["Visual Structure"]
        C["Final Report"]
    end

    subgraph "Code Entity Space"
        A1["BaseDescription (Dict)"]
        B1["Root (Presentation Tree)"]
        C1["Jinja2 Templates (.html)"]
        D1["Ipywidgets (Notebook)"]

        A1 -->|"get_report_structure()"| B1
        B1 -->|"render_html()"| C1
        B1 -->|"render_widgets()"| D1
    end

    A --- A1
    B --- B1
    C --- C1
```
**Sources:** `tests/unit/test_output.py:14-30`(), `tests/notebooks/lazy_pipeline.ipynb:96-130`()

## Output Methods

The `ProfileReport` class provides four primary methods for exporting or displaying the generated analysis.

| Method | Output Format | Primary Use Case |
| :--- | :--- | :--- |
| `to_file(output_file)` | HTML file | Saving reports for offline viewing or sharing. |
| `to_html()` | String | Programmatic access to the raw HTML source. |
| `to_json()` | String | Exporting raw statistics for integration with other tools. |
| `to_widgets()` | Ipywidgets | Interactive exploration within Jupyter Notebooks/Lab. |
| `to_notebook_iframe()` | HTML Iframe | Embedding the HTML report inside a notebook cell. |

### JSON Export
The `to_json()` method serializes the internal `BaseDescription` into a JSON string. This output includes keys for `analysis`, `correlations`, `missing`, `variables`, `alerts`, `package`, `sample`, `duplicates`, `table`, and `scatter` [tests/unit/test_output.py:14-30]().

### Notebook Rendering
In a Jupyter environment, calling `display(report)` or simply referencing the object at the end of a cell triggers the `_repr_html_` or widget representation [tests/notebooks/meteorites.ipynb:76-89](). Users can toggle between the static HTML iframe and interactive widgets using `to_notebook_iframe()` and `to_widgets()` [tests/notebooks/titanic.ipynb:90-112]().

**Sources:** `tests/unit/test_output.py:14-30`(), `tests/notebooks/meteorites.ipynb:76-89`(), `tests/notebooks/titanic.ipynb:90-112`()

## Formatters and Utility Functions

The `data_profiling.report.formatters` module provides a suite of functions to ensure data is presented in a human-readable format within the templates. These formatters handle numeric precision, memory sizes, and CSS styling.

### Key Formatter Functions
*   **`fmt_numeric(value, precision)`**: Formats large numbers using scientific notation (e.g., $1 \times 10^{20}$) or rounds to specified decimal places [tests/unit/test_formatters.py:75-90]().
*   **`fmt_bytesize(num, fmt)`**: Converts raw integers into human-readable memory strings like `1.0 KiB` or `7.5 GiB` [tests/unit/test_formatters.py:36-53]().
*   **`fmt_array(array, threshold)`**: Truncates large numpy arrays for display, showing leading and trailing elements (e.g., `[1. 2. ... 10.]`) [tests/unit/test_formatters.py:55-72]().
*   **`fmt_monotonic(value)`**: Converts monotonicity scores into descriptors like "Strictly increasing" or "Decreasing" [tests/unit/test_formatters.py:93-105]().
*   **`fmt_color(text, color)`** and **`fmt_class(text, cls)`**: Wrap text in HTML spans with specific inline styles or Bootstrap classes [tests/unit/test_formatters.py:14-33]().

**Sources:** `tests/unit/test_formatters.py:4-11`(), `tests/unit/test_formatters.py:14-105`()

## Caching and Invalidation Lifecycle

To optimize performance, `ProfileReport` implements a lazy execution model and a four-stage cache. Computation only occurs when a specific output is requested.

### Cache Stages
1.  **`_description_set`**: The raw analytical results (BaseDescription).
2.  **`_report`**: The presentation tree (Root).
3.  **`_html`**: The rendered HTML string.
4.  **`_widgets`**: The ipywidgets object.

### Invalidation Logic
The `invalidate_cache(scope)` method allows for selective clearing of these stages [tests/notebooks/lazy_pipeline.ipynb:113-117]().
*   If `scope="rendering"` is passed, only the `_report`, `_html`, and `_widgets` are cleared. This is useful when changing visual settings (e.g., `html.style.theme`) without re-calculating the underlying data [tests/notebooks/lazy_pipeline.ipynb:113-117]().
*   Calling `invalidate_cache()` without arguments clears all stages, forcing a full re-computation of the statistics [tests/notebooks/lazy_pipeline.ipynb:128-130]().

**Figure 2: Cache Invalidation Logic**
```mermaid
graph TD
    subgraph "Cache Storage"
        D["_description_set"]
        R["_report"]
        H["_html"]
        W["_widgets"]
    end

    subgraph "Invalidation Actions"
        I1["invalidate_cache('rendering')"]
        I2["invalidate_cache()"]
    end

    I1 -->|"Clears"| R
    I1 -->|"Clears"| H
    I1 -->|"Clears"| W
    
    I2 -->|"Clears"| D
    I2 -->|"Clears"| R
    I2 -->|"Clears"| H
    I2 -->|"Clears"| W
```

**Sources:** `tests/notebooks/lazy_pipeline.ipynb:96-130`()

---

# Page: Analysis Features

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

# Page: Univariate Variable Analysis

# Univariate Variable Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/features/images_cats_and_dogs.py](examples/features/images_cats_and_dogs.py)
- [examples/features/images_exif.py](examples/features/images_exif.py)
- [tests/unit/test_console.py](tests/unit/test_console.py)
- [tests/unit/test_describe.py](tests/unit/test_describe.py)
- [tests/unit/test_example.py](tests/unit/test_example.py)
- [tests/unit/test_html_export.py](tests/unit/test_html_export.py)
- [tests/unit/test_modular.py](tests/unit/test_modular.py)
- [tests/unit/test_pandas/__init__.py](tests/unit/test_pandas/__init__.py)
- [tests/unit/test_pandas/test_describe_categorical_pandas.py](tests/unit/test_pandas/test_describe_categorical_pandas.py)
- [tests/unit/test_pandas/test_discretize.py](tests/unit/test_pandas/test_discretize.py)
- [tests/unit/test_pandas/test_imbalance.py](tests/unit/test_pandas/test_imbalance.py)

</details>



Univariate analysis is the core component of the profiling pipeline, responsible for generating detailed statistical summaries for individual variables based on their inferred types. This analysis is primarily implemented within the `src/data_profiling/model/pandas/` directory, where specialized modules handle the unique statistical requirements of different data types.

The process transforms a raw `pd.Series` into a dictionary of metrics (the "variable description") which is later used for alert generation and report rendering [src/data_profiling/model/describe.py:9-10]().

## Analysis Pipeline Overview

The univariate analysis is triggered by the `describe_1d` function, which dispatches the data to the appropriate summarizer based on the `ProfilingTypeSet` [src/data_profiling/model/summary.py:10]().

### Data Flow: From Series to Summary
The following diagram illustrates how a single column flows through the pandas-specific summarization modules.

**Variable Summarization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Input Series"]
        Type["Variable Type"]
        Summary["Statistical Summary"]
    end

    subgraph "Code Entity Space"
        PR["ProfilingSummarizer"]
        D1D["describe_1d()"]
        
        subgraph "Pandas Modules"
            NUM["describe_numeric_pandas.py"]
            CAT["describe_categorical_pandas.py"]
            TXT["describe_text_pandas.py"]
            IMG["describe_image_pandas.py"]
        end
    end

    Input --> D1D
    Type --> D1D
    D1D --> PR
    PR --> NUM
    PR --> CAT
    PR --> TXT
    PR --> IMG
    NUM --> Summary
    CAT --> Summary
    TXT --> Summary
    IMG --> Summary
```
Sources: [src/data_profiling/model/describe.py:9-11](), [src/data_profiling/model/summary.py:10](), [tests/unit/test_describe.py:47-52]()

---

## Numeric Analysis
Numeric analysis computes standard moments, quantiles, and distribution metrics.

*   **Moments:** Mean, standard deviation, variance, sum [tests/unit/test_describe.py:224-238]().
*   **Quantiles:** 5%, 25%, 50% (median), 75%, 95% [tests/unit/test_describe.py:209-213]().
*   **Shape & Spread:** Skewness, Kurtosis, Interquartile Range (IQR), Median Absolute Deviation (MAD), and Coefficient of Variation (CV) [tests/unit/test_describe.py:217-238]().
*   **Value Counts:** Identification of zeros, negative values, and infinite values [tests/unit/test_describe.py:215-233]().
*   **Visualizations:** Histogram and mini-histogram generation.

Sources: [tests/unit/test_describe.py:208-239]()

## Categorical and Text Analysis
Categorical variables focus on frequency distributions and cardinality, while text variables extend this with character-level insights.

### Categorical Metrics
*   **Frequency Table:** Value counts for distinct categories.
*   **Cardinality:** Count of distinct and unique values [tests/unit/test_describe.py:18-43]().
*   **Imbalance Score:** Computed via `column_imbalance_score` to detect non-uniform distributions [tests/unit/test_pandas/test_imbalance.py:3-8]().

### Text-Specific Metrics
Text analysis (in `describe_text_pandas.py`) adds deep inspection of string contents:
*   **Word Analysis:** Tokenization and word frequency counts via `word_summary_vc`, including stop-word filtering [tests/unit/test_pandas/test_categorical_pandas.py:4-23]().
*   **Script Analysis:** Detection of character sets (e.g., Latin, Cyrillic).
*   **Length Stats:** Mean, min, and max character/word lengths.

Sources: [tests/unit/test_pandas/test_categorical_pandas.py:4-23](), [tests/unit/test_pandas/test_imbalance.py:3-19]()

## Specialized Variable Types

### Boolean Analysis
Calculates the frequency of `True` and `False` values, handling missing data (`NaN`) specifically to determine the percentage of each state [tests/unit/test_describe.py:125-138]().

### DateTime Analysis
Provides temporal range analysis:
*   Minimum and maximum timestamps.
*   Time range (duration).
*   Distribution of records over time (histogram).

### File, Path, and URL Analysis
These types extend Categorical analysis by parsing string components:
*   **Path/File:** Extraction of extensions, directory stems, and existence checks [examples/features/images_cats_and_dogs.py:52-53]().
*   **URL:** Analysis of schemes (http/https), netloc (domains), and path segments.

### Image Analysis
Image analysis is "expensive" and must be explicitly enabled via `image.active = True` [examples/features/images_cats_and_dogs.py:54]().
*   **EXIF Data:** Extraction of metadata like camera model, exposure time, and GPS coordinates [examples/features/images_exif.py:53-54]().
*   **Physical Properties:** Image dimensions (width, height), aspect ratio, and color space [examples/features/images_cats_and_dogs.py:62-66]().
*   **Hashing:** Computation of image hashes to identify duplicates or near-duplicates.

Sources: [examples/features/images_exif.py:33-54](), [examples/features/images_cats_and_dogs.py:49-67]()

---

## Discretization Logic
For certain visualizations and correlations (like Phi_k), continuous numeric data is discretized into bins using the `Discretizer` class [tests/unit/test_pandas/test_discretize.py:3-6]().

*   **Quantile Discretization:** Bins data into equal-sized buckets based on sample quantiles [tests/unit/test_pandas/test_discretize.py:9-25]().
*   **Uniform Discretization:** Bins data into equal-width intervals [tests/unit/test_pandas/test_discretize.py:28-44]().

**Entity Mapping: Discretization**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Binning["Binning Strategy"]
        Buckets["Buckets/Bins"]
    end

    subgraph "Code Entity Space"
        DT["DiscretizationType"]
        DZ["Discretizer"]
        DFD["discretize_dataframe()"]
    end

    Binning --> DT
    DT --> DZ
    DZ --> DFD
    DFD --> Buckets
```
Sources: [tests/unit/test_pandas/test_discretize.py:3-25]()

## Implementation Summary Table

| Variable Type | Primary Implementation Module | Key Metrics / Features |
| :--- | :--- | :--- |
| **Numeric** | `describe_numeric_pandas.py` | Mean, Std, Skewness, Kurtosis, Quantiles, Histogram |
| **Categorical** | `describe_categorical_pandas.py` | Frequency Table, Imbalance Score, Cardinality |
| **Text** | `describe_text_pandas.py` | Word Counts, Script Detection, Length Analysis |
| **Boolean** | `describe_boolean_pandas.py` | True/False/NaN counts |
| **DateTime** | `describe_datetime_pandas.py` | Range, Duration, Temporal Histogram |
| **Image** | `describe_image_pandas.py` | EXIF, Dimensions, Hashing |
| **Path/URL** | `describe_path_pandas.py` | Extension distribution, Domain parsing |

Sources: [src/data_profiling/model/pandas/describe_categorical_pandas.py:4](), [tests/unit/test_describe.py:178-239](), [examples/features/images_exif.py:33-54]()

---

# Page: Correlations and Interactions

# Correlations and Interactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/features/correlation_auto_example.py](examples/features/correlation_auto_example.py)
- [examples/features/correlation_demo.py](examples/features/correlation_demo.py)
- [examples/features/eda_dataset_compare.py](examples/features/eda_dataset_compare.py)
- [examples/hcc/eda-with-feature-comparison.py](examples/hcc/eda-with-feature-comparison.py)
- [tests/unit/test_correlations.py](tests/unit/test_correlations.py)
- [tests/unit/test_pandas/test_correlations.py](tests/unit/test_pandas/test_correlations.py)

</details>



The correlation and interaction subsystem provides a comprehensive analysis of relationships between variables in a dataset. It implements a multi-method approach to capture linear, non-linear, and categorical associations, utilizing a dispatch pattern to support both pandas and Spark backends.

## Correlation Methods and "Auto" Logic

The library supports several statistical methods for calculating pairwise associations. These are configured via the `correlations` dictionary in the `Settings` object [src/data_profiling/config.py:1]().

### Supported Methods
*   **Pearson ($r$):** Measures linear correlation between numeric variables.
*   **Spearman ($\rho$):** Measures monotonic relationships between numeric variables.
*   **Kendall ($\tau$):** Measures ordinal association between numeric variables.
*   **Phi_k ($\phi_k$):** A correlation coefficient based on structural independence, capable of capturing non-linear relationships and working across mixed types.
*   **Cramér's V ($V$):** Measures association between two categorical variables.
*   **Auto:** A smart dispatch method that selects the most appropriate metric based on the variable types being compared [examples/features/correlation_auto_example.py:9-16]().

### The "Auto" Dispatch Pattern
The `auto` method simplifies interpretation by mapping variable pairs to specific metrics:

| Variable Type A | Variable Type B | Method Used | Range |
| :--- | :--- | :--- | :--- |
| Categorical | Categorical | Cramér's V | [0, 1] |
| Numerical | Categorical | Cramér's V (Discretized) | [0, 1] |
| Numerical | Numerical | Spearman's Rho | [-1, 1] |

Sources: [examples/features/correlation_auto_example.py:9-16](), [tests/unit/test_pandas/test_correlations.py:64-87]()

## Implementation Architecture

The correlation system follows a backend-agnostic dispatch pattern. The core logic resides in `src/data_profiling/model/correlations.py`, which delegates execution to specific implementations based on the DataFrame type (pandas or Spark).

### Correlation Dispatch Flow
The following diagram illustrates how a request for correlation is routed through the system.

**Correlation Backend Dispatch**
```mermaid
graph TD
    PR["ProfileReport"] -- "calls" --> DS["describe()"]
    DS -- "calls" --> CB["CorrelationBackend.run()"]
    CB -- "dispatch" --> PCB["PandasCorrelationBackend"]
    CB -- "dispatch" --> SCB["SparkCorrelationBackend"]
    
    subgraph "Pandas Implementation"
    PCB -- "invokes" --> PAC["auto_compute"]
    PCB -- "invokes" --> PSC["spearman_compute"]
    PCB -- "invokes" --> PCC["cramers_compute"]
    end
    
    subgraph "Spark Implementation"
    SCB -- "invokes" --> SSC["spark_spearman_compute"]
    SCB -- "invokes" --> SPC["spark_pearson_compute"]
    end
```
Sources: [src/data_profiling/model/correlations.py:1](), [tests/unit/test_pandas/test_correlations.py:6-14]()

### Data Flow for Calculation
1.  **Preprocessing:** Variables are identified as Numeric or Categorical via the `TypeSet` [tests/unit/test_pandas/test_correlations.py:48-57]().
2.  **Calculation:** The selected backend computes a matrix. For `auto` mode, numerical columns may be discretized into bins (defaulting to 8) to allow Cramér's V calculation against categorical columns [examples/features/correlation_auto_example.py:33]().
3.  **Alert Generation:** The function `perform_check_correlation` evaluates the resulting matrix. If a pair exceeds the `threshold` defined in settings, a `HIGH_CORRELATION` alert is generated [src/data_profiling/model/alerts.py:1]().

## Interactions and Scatter Plots

Interactions provide a visual counterpart to correlations by generating pairwise scatter plots (for numeric variables).

*   **Logic:** Interactions are typically computed for all pairs of numeric variables unless restricted by configuration.
*   **Rendering:** In the final report, interactions are presented as a grid or a toggleable interface where users can select X and Y axes to view the corresponding scatter plot.
*   **Comparison Mode:** When comparing two datasets (e.g., Train/Test), interactions show both datasets' distributions on the same plot to highlight drift [examples/features/eda_dataset_compare.py:15-20]().

**Interaction Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
    Scatter["Scatter Plot"]
    Rel["Variable Relationship"]
    end

    subgraph "Code Entity Space"
    INT["interactions"]
    PR["ProfileReport.description_set"]
    GCI["get_correlation_items()"]
    CT["CorrelationTable"]
    end

    Scatter --> INT
    Rel --> GCI
    INT --> PR
    GCI --> CT
```
Sources: [tests/unit/test_correlations.py:7-8](), [tests/unit/test_correlations.py:49-53]()

## Report Presentation

The correlation results are transformed into renderable objects via `get_correlation_items` [tests/unit/test_correlations.py:7]().

*   **CorrelationTable:** A tabular representation of the coefficients [tests/unit/test_correlations.py:52]().
*   **Image:** A heatmap visualization of the correlation matrix [tests/unit/test_correlations.py:53]().
*   **Toggles:** Users can switch between different methods (Pearson, Spearman, etc.) in the HTML report if they are enabled in the configuration [examples/features/correlation_demo.py:61-66]().

### Comparison Reports
When `ProfileReport.compare()` is invoked, the correlation subsystem computes matrices for both datasets. The report then renders these side-by-side or as difference heatmaps to facilitate dataset drift analysis [tests/unit/test_correlations.py:63-74]().

Sources: [tests/unit/test_correlations.py:47-54](), [examples/hcc/eda-with-feature-comparison.py:32-34]()

---

# Page: Time-Series Analysis

# Time-Series Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/time_series_datasets.md](docs/features/time_series_datasets.md)
- [examples/usaairquality/usaairquality.ipynb](examples/usaairquality/usaairquality.ipynb)
- [examples/usaairquality/usaairquality.py](examples/usaairquality/usaairquality.py)
- [tests/issues/test_issue147.py](tests/issues/test_issue147.py)
- [tests/issues/test_issue169.py](tests/issues/test_issue169.py)
- [tests/unit/test_dataset_schema.py](tests/unit/test_dataset_schema.py)
- [tests/unit/test_time_series.py](tests/unit/test_time_series.py)
- [tests/unit/test_url.py](tests/unit/test_url.py)

</details>



The `data-profiling` library provides specialized analysis for time-dependent data. When enabled, the profiling engine shifts from standard univariate statistics to temporal analysis, focusing on autocorrelation, stationarity, seasonality, and temporal gaps. This mode is essential for identifying patterns in sequences where the order of observations is significant.

## Overview and Activation

Time-series profiling is activated by setting the `tsmode=True` flag in the `ProfileReport` constructor [tests/unit/test_time_series.py:33-33](). By default, the system assumes the DataFrame is already sorted; however, users can specify a temporal index or column using the `sortby` parameter [docs/features/time_series_datasets.md:58-60]().

### Identification Logic
When `tsmode` is active, the system attempts to identify `TimeSeries` variables among numeric sequences. This identification is driven by the presence of autocorrelation [docs/features/time_series_datasets.md:55-57](). Alternatively, users can explicitly force variables to be treated as time-series using the `type_schema` configuration [docs/features/time_series_datasets.md:135-141]().

**Natural Language to Code Entity Map: Activation**

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Activation Flag** | `tsmode` | Boolean parameter in `ProfileReport` that enables the TS pipeline [tests/unit/test_time_series.py:33-33](). |
| **Temporal Ordering** | `sortby` | Configuration key used to sort the dataframe before analysis [tests/unit/test_time_series.py:75-78](). |
| **TS Configuration** | `TimeseriesVars` | Pydantic model in `data_profiling.config` governing TS settings [tests/unit/test_time_series.py:119-119](). |
| **Type Override** | `type_schema` | Dictionary mapping column names to the `"timeseries"` type [docs/features/time_series_datasets.md:143-149](). |

**Sources:** [tests/unit/test_time_series.py:33-119](), [docs/features/time_series_datasets.md:55-149]().

## Statistical Analysis and Visualizations

When a variable is identified as a `TimeSeries`, the standard profiling output is modified to include temporal-specific metrics and plots.

### Autocorrelation (ACF) and Partial Autocorrelation (PACF)
The system calculates the Autocorrelation Function (ACF) and Partial Autocorrelation Function (PACF) to identify the relationship between an observation and its previous lags [docs/features/time_series_datasets.md:9-12](). In the generated HTML report, these are rendered in a dedicated "Autocorrelation" tab [tests/unit/test_time_series.py:59-63]().

### Seasonality and Stationarity
The analysis includes two specialized detection mechanisms:
1.  **Stationarity:** Determined using the **Augmented Dickey-Fuller (ADF)** test. If statistical properties like mean and variance change over time, a `NON_STATIONARY` alert is triggered [docs/features/time_series_datasets.md:70-80]().
2.  **Seasonality:** Also based on ADF tests and visual inspection of lags, triggering a `SEASONAL` alert if recurring patterns are detected at regular intervals [docs/features/time_series_datasets.md:82-92]().

### Line Plots and Gaps
For `TimeSeries` variables, the standard histogram is replaced by a line plot to visualize the sequence [docs/features/time_series_datasets.md:133-134](). The system also identifies "gaps"—intervals where data points are missing—by analyzing the distribution of time intervals between consecutive observations [docs/features/time_series_datasets.md:107-110]().

**System Data Flow: Time-Series Summarization**

```mermaid
graph TD
    subgraph "Input Layer"
        DF["pd.DataFrame"]
        CFG["Config (tsmode=True)"]
    end

    subgraph "Processing Layer (describe_timeseries_pandas.py)"
        SORT["Sort by 'sortby' column"]
        TYPE["Identify TimeSeries Type"]
        ACF["Compute ACF/PACF"]
        ADF["Augmented Dickey-Fuller Test"]
        GAP["Interval Gap Analysis"]
    end

    subgraph "Alert & Visualization"
        S_ALERT["SEASONAL Alert"]
        NS_ALERT["NON_STATIONARY Alert"]
        LP["Line Plot Generation"]
        TAB["Autocorrelation Tab"]
    end

    DF --> SORT
    CFG --> SORT
    SORT --> TYPE
    TYPE --> ACF
    TYPE --> ADF
    TYPE --> GAP
    ADF --> S_ALERT
    ADF --> NS_ALERT
    ACF --> TAB
    GAP --> LP
```

**Sources:** [docs/features/time_series_datasets.md:9-110](), [tests/unit/test_time_series.py:59-70]().

## Multi-Entity Time-Series

In many real-world scenarios, a single dataset contains multiple independent time-series (e.g., air quality sensors at different locations). The `data-profiling` library handles this through grouping and specialized heatmaps.

### Time-Series Heatmap
The `timeseries_heatmap` function in `data_profiling.visualisation.plot` provides a high-level view of data availability across multiple entities over time [examples/usaairquality/usaairquality.py:8-25](). It visualizes the temporal distribution for each entity (defined by an `entity_column`) to help identify missing periods across the entire fleet of sensors or subjects [examples/usaairquality/usaairquality.ipynb:146-159]().

### Profiling Per Entity
To get detailed statistics for multi-entity data, it is recommended to group the data and generate individual reports for each entity [examples/usaairquality/usaairquality.py:28-32]().

**Code Entity Association: Multi-Entity Handling**

| Entity | Implementation Location | Purpose |
| :--- | :--- | :--- |
| `timeseries_heatmap` | `data_profiling.visualisation.plot` | Visualizes temporal density across entities [examples/usaairquality/usaairquality.py:8-8](). |
| `entity_column` | Parameter in `timeseries_heatmap` | Defines the grouping key for multi-series visualization [examples/usaairquality/usaairquality.py:25-25](). |
| `ProfileReport` | `data_profiling.model.describe` | Instantiated per group for deep analysis [examples/usaairquality/usaairquality.py:30-30](). |

**Sources:** [examples/usaairquality/usaairquality.py:8-32](), [examples/usaairquality/usaairquality.ipynb:146-159]().

## Configuration: TimeseriesVars

The behavior of the time-series module is controlled via the `vars.timeseries` section of the configuration.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `active` | `bool` | Whether time-series identification is enabled [tests/unit/test_time_series.py:119-119](). |
| `sortby` | `str` | The column used to define chronological order [tests/unit/test_time_series.py:78-78](). |
| `autocorrelation` | `float` | Threshold for identifying temporal dependence [docs/features/time_series_datasets.md:61-62](). |
| `n_lags` | `int` | Number of lags to calculate for ACF/PACF plots. |

**Sources:** [tests/unit/test_time_series.py:78-119](), [docs/features/time_series_datasets.md:61-62]().

---

# Page: Alerts and Data Quality

# Alerts and Data Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/test_console.py](tests/unit/test_console.py)
- [tests/unit/test_describe.py](tests/unit/test_describe.py)
- [tests/unit/test_duplicates.py](tests/unit/test_duplicates.py)
- [tests/unit/test_example.py](tests/unit/test_example.py)
- [tests/unit/test_modular.py](tests/unit/test_modular.py)
- [tests/unit/test_sort.py](tests/unit/test_sort.py)

</details>



The alerts system in `data-profiling` is responsible for identifying potential data quality issues, statistical anomalies, and structural problems within a dataset. Alerts are generated during the summarization process and are surfaced in the final report to guide the user's attention to variables that may require cleaning or further investigation.

### Alert Generation Logic

Alerts are defined by the `AlertType` enumeration and are computed by evaluating specific metrics against configurable thresholds. The generation logic is integrated into the `describe` pipeline, where per-variable statistics and table-level summaries are analyzed.

#### Supported Alert Types

The following table documents the alerts supported by the system, as implemented in the core model:

| Alert Type | Description | Implementation Context |
| :--- | :--- | :--- |
| `CONSTANT` | Variable has only one distinct value. | [tests/unit/test_modular.py:22-23]() |
| `ZEROS` | Variable contains a high percentage of zeros. | [tests/unit/test_describe.py:232-233]() |
| `HIGH_CORRELATION` | Variable is highly correlated with another variable. | [tests/unit/test_example.py:31-32]() |
| `HIGH_CARDINALITY` | Categorical variable has a high number of distinct values. | [tests/unit/test_describe.py:188-200]() |
| `SKEWED` | Numeric variable exhibits significant skewness. | [tests/unit/test_describe.py:235-235]() |
| `IMBALANCE` | Categorical variable has a highly uneven distribution. | [tests/unit/test_describe.py:101-111]() |
| `MISSING` | Variable contains missing values (NaN/Null). | [tests/unit/test_describe.py:226-227]() |
| `INFINITE` | Numeric variable contains infinite values. | [tests/unit/test_describe.py:215-216]() |
| `DUPLICATES` | Dataset contains duplicate rows. | [tests/unit/test_duplicates.py:21-23]() |
| `NEAR_DUPLICATES` | Rows are highly similar but not identical. | [tests/unit/test_example.py:34-37]() |
| `TYPE_DATE` | A text variable that could potentially be parsed as a date. | [tests/unit/test_example.py:19-20]() |
| `UNIQUE` | Every value in the variable is distinct. | [tests/unit/test_describe.py:17-18]() |
| `DIRTY_CATEGORY` | Categorical values contain noise (e.g., trailing spaces). | [tests/unit/test_describe.py:101-111]() |
| `UNSUPPORTED` | Variable type is not supported for detailed analysis. | [tests/unit/test_describe.py:139-149]() |

**Sources:** [tests/unit/test_describe.py:17-235](), [tests/unit/test_duplicates.py:21-23](), [tests/unit/test_example.py:19-37]()

---

### Data Quality Flow

The data quality analysis follows a structured path from raw data ingestion to alert rendering.

**Alert Generation Workflow**
The diagram below illustrates how raw data is transformed into a set of actionable alerts within the `ProfileReport`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw DataFrame"] -- "Summarization" --> B["Data Quality Issues"]
        B -- "Filtering" --> C["Alerts Section"]
    end

    subgraph "Code Entity Space"
        DF["pd.DataFrame / Spark DataFrame"] --> DESC["describe() [src/data_profiling/model/describe.py]"]
        DESC --> SUM["describe_1d() [src/data_profiling/model/summary.py]"]
        SUM --> METRICS["BaseDescription [src/data_profiling/model/summary.py]"]
        METRICS --> ALERTS["get_alerts() [src/data_profiling/model/alerts.py]"]
        ALERTS --> TYPE["AlertType [src/data_profiling/model/alerts.py]"]
        TYPE --> REPORT["to_html() [src/data_profiling/report/presentation/core/container.py]"]
    end

    DF -.-> A
    METRICS -.-> B
    REPORT -.-> C
```
**Sources:** [tests/unit/test_describe.py:9-11](), [tests/unit/test_example.py:4-6](), [tests/unit/test_duplicates.py:6-6]()

---

### Thresholds and Configuration

Alerts are not absolute; they are triggered based on thresholds defined in the `Settings` object. Users can tune these values to reduce noise or increase sensitivity.

| Threshold Parameter | Default Scope | Description |
| :--- | :--- | :--- |
| `low_categorical_threshold` | `vars.num` | Determines when a numeric variable is treated as categorical. [tests/unit/test_describe.py:49-50]() |
| `correlation_threshold` | `correlations` | The minimum coefficient to trigger a `HIGH_CORRELATION` alert. [tests/unit/test_modular.py:85-91]() |
| `duplicates` | `duplicates` | Configures whether to check for duplicate rows and how many to display. [tests/unit/test_example.py:44-44]() |
| `minimal` | `config` | Shorthand to disable expensive alert checks (e.g., correlations). [tests/unit/test_console.py:35-38]() |

**Sources:** [tests/unit/test_describe.py:49-50](), [tests/unit/test_modular.py:85-91](), [tests/unit/test_console.py:35-38]()

---

### Duplicate Detection

The system handles duplicates at the table level using the `get_duplicates` function. This process identifies identical rows and calculates both the absolute count (`n_duplicates`) and the proportion (`p_duplicates`) relative to the total dataset size.

**Duplicate Logic Association**

```mermaid
graph LR
    subgraph "Detection Logic"
        GD["get_duplicates()"]
    end

    subgraph "Metrics Output"
        ND["n_duplicates"]
        PD["p_duplicates"]
    end

    subgraph "Report Presentation"
        DR["Duplicate Rows Table"]
    end

    GD --> ND
    GD --> PD
    ND --> DR
    PD --> DR
```

*   **Logic:** `get_duplicates` accepts the dataframe and the list of columns to consider. It returns a tuple containing the summary metrics and a dataframe of the duplicate entries themselves. [tests/unit/test_duplicates.py:6-21]()
*   **Conflict Prevention:** The system checks if a column named `# duplicates` already exists in the data to prevent collisions during the reporting phase. [tests/unit/test_duplicates.py:27-31]()

**Sources:** [tests/unit/test_duplicates.py:6-31]()

---

### Alert Rendering in Reports

Alerts are grouped and presented in the "Overview" section of the generated `ProfileReport`.

1.  **Overview Tab:** Displays a summary of all triggered alerts, categorized by type (e.g., "Warnings").
2.  **Variable Details:** Specific alerts (like `SKEWED` or `MISSING`) are also displayed alongside the univariate statistics for the affected column. [tests/unit/test_describe.py:178-207]()
3.  **Modular Control:** Users can toggle the inclusion of specific analysis components (like correlations or duplicates) which in turn enables or disables the generation of associated alerts. [tests/unit/test_modular.py:60-75]()

**Sources:** [tests/unit/test_describe.py:178-207](), [tests/unit/test_modular.py:60-75]()

---

# Page: Missing Data Visualisation

# Missing Data Visualisation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/test_console.py](tests/unit/test_console.py)
- [tests/unit/test_describe.py](tests/unit/test_describe.py)
- [tests/unit/test_example.py](tests/unit/test_example.py)
- [tests/unit/test_ge_integration.py](tests/unit/test_ge_integration.py)
- [tests/unit/test_modular.py](tests/unit/test_modular.py)
- [tests/unit/test_plot.py](tests/unit/test_plot.py)

</details>



The missing data visualisation subsystem provides a comprehensive analysis of nullity patterns within a dataset. It enables users to identify whether data is missing at random or if there are systematic relationships between the absence of values across different variables. The system supports three primary diagram types: a nullity matrix, a bar chart of counts, and a correlation heatmap of missingness.

## Architecture and Dispatch

The analysis follows a backend-agnostic dispatch pattern similar to the correlation and summarization modules. The central entry point is the `MissingData` class, which delegates the actual computation and plot generation to a specific backend (e.g., pandas or Spark) via the `MissingDataBackend` interface.

### Data Flow for Missing Analysis

The following diagram illustrates how the `ProfileReport` triggers missing data analysis through the configuration and backend layers.

**Missing Data Execution Flow**
```mermaid
graph TD
    PR["ProfileReport"] -- "get_description()" --> DESC["describe()"]
    DESC -- "calls" --> MD["MissingData.compute()"]
    MD -- "dispatches to" --> MDB["MissingDataBackend"]
    
    subgraph "Backend Logic"
        MDB -- "matrix" --> PLOT_M["_plot_matrix()"]
        MDB -- "bar" --> PLOT_B["_plot_bar()"]
        MDB -- "heatmap" --> PLOT_H["_plot_heatmap()"]
    end
    
    subgraph "Configuration"
        CFG["Settings.missing_diagrams"] -- "toggles" --> MD
    end
    
    PLOT_M -- "returns SVG" --> DESC
    PLOT_B -- "returns SVG" --> DESC
    PLOT_H -- "returns SVG" --> DESC
```
**Sources:** [tests/unit/test_modular.py:40-54](), [tests/unit/test_modular.py:79-98]()

## Supported Diagram Types

The system generates three distinct visualisations to help diagnose data quality issues related to completeness.

| Diagram Type | Description | Configuration Key |
| :--- | :--- | :--- |
| **Matrix** | A sparkline-style view showing the location of missing values across the entire dataset. | `missing_diagrams['matrix']` |
| **Bar Chart** | A simple count of non-missing values per column, providing a quick summary of completeness. | `missing_diagrams['bar']` |
| **Heatmap** | A correlation plot showing how the presence or absence of one variable relates to another. | `missing_diagrams['heatmap']` |

### Configuration Toggles
Visualisations can be enabled or disabled individually via the `missing_diagrams` dictionary in the `Settings` object. Setting a diagram type to `False` prevents the overhead of computing and rendering that specific plot [tests/unit/test_modular.py:48-52](). If `missing_diagrams` is set to `None`, the entire "Missing values" section is omitted from the final report [tests/unit/test_modular.py:68-75]().

## Implementation Details

The core plotting logic resides in the visualisation layer, while the data preparation is handled by the model backends.

### Visualisation Module
The `data_profiling.visualisation.plot` module contains utility functions for creating specialized charts. While general plotting is handled there, missing-specific logic often leverages standard `matplotlib` `Axes` objects [tests/unit/test_plot.py:5-12]().

Key characteristics of the implementation:
* **Output Format:** Diagrams are typically rendered as SVG strings for embedding in HTML reports, ensuring high resolution and small file sizes.
* **Backend Independence:** The `MissingData` dispatch mechanism ensures that whether the input is a pandas `DataFrame` or a Spark `DataFrame`, the appropriate computation method is used to generate the necessary nullity statistics.

**Mapping Code Entities to Visual Components**
```mermaid
classDiagram
    class ProfileReport {
        +get_description()
    }
    class MissingData {
        +compute(config, df)
    }
    class MissingDataBackend {
        <<interface>>
        +matrix(df)
        +bar(df)
        +heatmap(df)
    }
    class PandasMissingDataBackend {
        +matrix(df)
    }
    class SparkMissingDataBackend {
        +matrix(df)
    }

    ProfileReport ..> MissingData : triggers
    MissingData o-- MissingDataBackend : uses
    MissingDataBackend <|-- PandasMissingDataBackend
    MissingDataBackend <|-- SparkMissingDataBackend
```
**Sources:** [tests/unit/test_describe.py:9-10](), [tests/unit/test_modular.py:40-54]()

## Testing and Validation

The missing data subsystem is validated through modular tests that ensure the presence or absence of diagrams based on configuration settings.

* **Modular Tests:** Ensure that when `missing_diagrams` keys are set to `False`, the resulting `BaseDescription` reflects these choices [tests/unit/test_modular.py:56-57]().
* **Integration Tests:** Verify that the "Missing values" header is correctly injected or removed from the final HTML output based on the `ProfileReport` settings [tests/unit/test_modular.py:75-104]().

**Sources:** [tests/unit/test_modular.py:40-105]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/features/big_data.md](docs/features/big_data.md)
- [docs/features/sensitive_data.md](docs/features/sensitive_data.md)
- [setup.py](setup.py)
- [src/ydata_profiling/__init__.py](src/ydata_profiling/__init__.py)

</details>



The `fg-data-profiling` library provides a suite of advanced features designed for power users and production workflows. Beyond standard univariate and multivariate analysis, the system supports comparing multiple datasets (e.g., for detecting training/serving drift), handling sensitive PII data through redaction and mocking, and integrating with data quality frameworks like Great Expectations.

The following diagram maps the high-level advanced features to their primary entry points in the codebase.

### Advanced Feature Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dataset Comparison"]
        B["PII Handling"]
        C["Data Quality Validation"]
        D["Persistence & Performance"]
    end

    subgraph "Code Entity Space"
        A --> COMPARE["compare() in src/data_profiling/compare_reports.py"]
        B --> SENSITIVE["redact_summary() in src/data_profiling/model/summarizer.py"]
        C --> GX["ExpectationsReport in src/data_profiling/expectations_report.py"]
        D --> SERIAL["SerializeReport in src/data_profiling/serialize_report.py"]
    end

    COMPARE --- PR["ProfileReport"]
    GX --- PR
    SERIAL --- PR
```
**Sources:** [src/ydata_profiling/__init__.py:11-13](), [docs/features/sensitive_data.md:9-11]()

---

## Dataset Comparison
The comparison feature allows users to visualize differences between two or more datasets side-by-side in a single report. This is commonly used for analyzing train/test splits or monitoring temporal drift in data distributions.

The logic is driven by the `compare()` function, which merges multiple `ProfileReport` objects. Internally, it utilizes `_update_merge_dict` to align statistics across reports and renders them using distinct color schemes defined in the `primary_colors` configuration.

For details, see [Dataset Comparison](#4.1).

**Sources:** [src/ydata_profiling/__init__.py:11-11](), [README.md:109-109]()

---

## Sensitive Data and PII Handling
For datasets containing Private Identifiable Information (PII), the library offers a `sensitive=True` preset. This configuration automatically disables potentially leaky features such as raw data samples and duplicate row listings.

Users can further customize this behavior by:
- Using `redact_summary()` to mask specific variable types (e.g., `CatVars`, `TextVars`).
- Injecting custom mock data into the sample section using the `sample` parameter in `ProfileReport`.
- Disabling specific aggregates that might leak information (min/max on sensitive strings).

For details, see [Sensitive Data and PII Handling](#4.2).

**Sources:** [docs/features/sensitive_data.md:1-42](), [README.md:134-134]()

---

## Great Expectations Integration
The library integrates with [Great Expectations](https://greatexpectations.io/) via the `ExpectationsReport` mixin. This allows users to automatically generate an Expectation Suite based on the profiling results.

The `ExpectationHandler` maps internal profiling types to specific validation algorithms. Users can export these suites using `to_expectation_suite()`, which supports integration with a `data_context` for automated validation and Data Docs generation.

For details, see [Great Expectations Integration](#4.3).

**Sources:** [src/data_profiling/expectations_report.py:1-50](), [README.md:110-110]()

---

## Serialization and Caching
To support long-running analysis and distributed workflows, `ProfileReport` implements the `SerializeReport` mixin. This enables saving the state of a report (including the computed `BaseDescription`) using `pickle`.

The system manages a four-stage internal cache:
1. `_description_set`: Raw statistical data.
2. `_report`: The presentation structure.
3. `_html`: Rendered HTML string.
4. `_widgets`: Jupyter widget objects.

Users can utilize `lazy=True` to initialize a report without immediate computation, or `invalidate_cache()` to force re-computation after configuration changes.

For details, see [Serialization and Caching](#4.4).

**Sources:** [src/data_profiling/serialize_report.py:1-30](), [docs/features/big_data.md:114-121]()

---

## System Integration Flow
The following diagram illustrates how advanced components interact with the core `ProfileReport` lifecycle.

```mermaid
sequenceDiagram
    participant U as User Code
    participant PR as ProfileReport
    participant SR as SerializeReport
    participant GX as ExpectationsReport
    participant CR as compare_reports

    U->>PR: init(df, lazy=True)
    Note over PR: Cache is empty
    U->>PR: to_file()
    PR->>PR: describe()
    PR->>SR: _description_set cached
    U->>GX: to_expectation_suite()
    GX->>PR: reads _description_set
    U->>CR: compare([report1, report2])
    CR->>U: side-by-side HTML
```
**Sources:** [src/data_profiling/profile_report.py:1-100](), [src/data_profiling/serialize_report.py:1-20]()

---

# Page: Dataset Comparison

# Dataset Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/custom_reports.md](docs/features/custom_reports.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [tests/unit/test_comparison.py](tests/unit/test_comparison.py)

</details>



The Dataset Comparison feature in `data-profiling` allows users to analyze differences between two or more datasets side-by-side. This is particularly useful for identifying data drift in production pipelines, validating train/test split consistency, or monitoring temporal changes in time-series data.

## The `compare()` Function

The primary entry point for comparison is the `compare()` function defined in `src/data_profiling/compare_reports.py`. It accepts a list of `ProfileReport` objects or their underlying description dictionaries and returns a new `ProfileReport` object containing the merged results [tests/unit/test_comparison.py:5-21]().

### Core Implementation
The comparison logic relies on merging multiple statistical summaries into a single structure where each metric becomes a list of values (one per dataset) instead of a single scalar.

| Feature | Description |
| :--- | :--- |
| **Input Validation** | Requires at least two reports to perform a comparison [tests/unit/test_comparison.py:16-21](). |
| **Title Generation** | Automatically generates a comparison title (e.g., "Comparing A and B") using the `_compare_title` helper [tests/unit/test_comparison.py:56-60](). |
| **Data Merging** | Internal dictionaries are merged via `_update_merge_dict`, which aggregates corresponding keys from multiple `BaseDescription` objects. |
| **Output** | Returns a `ProfileReport` that can be rendered to HTML, JSON, or Widgets like any standard report [tests/unit/test_comparison.py:62-71](). |

### Comparison Data Flow
The following diagram illustrates how individual reports are processed and merged into a unified comparison report.

**Comparison Logic Flow**
```mermaid
graph TD
    subgraph "Input Space"
        df1["pd.DataFrame (Train)"]
        df2["pd.DataFrame (Test)"]
    end

    subgraph "Entity Space: ProfileReport"
        PR1["ProfileReport(df1)"]
        PR2["ProfileReport(df2)"]
    end

    subgraph "Entity Space: compare_reports.py"
        COMP["compare([PR1, PR2])"]
        MERGE["_update_merge_dict()"]
        TITLE["_compare_title()"]
    end

    df1 --> PR1
    df2 --> PR2
    PR1 --> COMP
    PR2 --> COMP
    COMP --> TITLE
    COMP --> MERGE
    MERGE --> RESULT["Merged ProfileReport"]
```
Sources: `[tests/unit/test_comparison.py:10-54]()`, `[src/data_profiling/compare_reports.py]()`

## Rendering and Visuals

When a comparison report is rendered, the HTML interface adapts to show side-by-side visualizations.

### Primary Colors and Styling
To distinguish between datasets, the report uses distinct colors for each dataset's plots and bars.
*   **Configuration**: Users can customize these via the `html.style.primary_colors` setting in the configuration [docs/features/custom_reports.md:11-13]().
*   **Side-by-Side Plots**: For numeric variables, histograms from all compared datasets are overlaid or placed adjacent to each other to highlight distribution shifts.
*   **Table Stats**: The "Overview" table displays columns for each dataset (e.g., "Dataset 1", "Dataset 2") to allow direct comparison of sample sizes, missing values, and duplicate counts [tests/unit/test_comparison.py:28-30]().

### Use Case: Temporal Drift
When used with `tsmode=True`, the comparison engine can highlight how time-series features evolve between different windows [tests/unit/test_comparison.py:73-98]().

**Comparison Execution and Rendering**
```mermaid
sequenceDiagram
    participant User
    participant PR as ProfileReport
    participant CR as compare_reports.py
    participant Render as html/templates

    User->>PR: ProfileReport(df1, tsmode=True)
    User->>PR: ProfileReport(df2, tsmode=True)
    User->>CR: compare([report1, report2])
    CR->>CR: _update_merge_dict(desc1, desc2)
    CR-->>User: comparison_report
    User->>Render: comparison_report.to_html()
    Render-->>User: Side-by-Side HTML Report
```
Sources: `[tests/unit/test_comparison.py:87-100]()`, `[docs/features/custom_reports.md:22-35]()`

## Unit Testing: `test_comparison.py`

The comparison functionality is validated in `tests/unit/test_comparison.py`. Key test cases include:

1.  **Argument Validation**: Ensuring a `ValueError` is raised if fewer than two reports are provided [tests/unit/test_comparison.py:16-21]().
2.  **N-Way Comparison**: Validating that the system correctly handles two, three, or more reports, and that the resulting table statistics reflect the correct number of datasets [tests/unit/test_comparison.py:24-54]().
3.  **HTML Generation**: Confirming that `to_html()` produces non-empty output for comparison objects [tests/unit/test_comparison.py:62-71]().
4.  **Time-Series Integration**: Specifically testing that comparison works when `tsmode` is enabled for the input reports [tests/unit/test_comparison.py:73-103]().

| Test Function | Target Logic |
| :--- | :--- |
| `test_compare_single` | Validation of minimum input count (2). |
| `test_compare_two` | Merging of two standard pandas profiles. |
| `test_compare_three_description` | Merging of three raw description dictionaries. |
| `test_compare_timeseries` | Validation of comparison for time-series datasets. |

Sources: `[tests/unit/test_comparison.py:1-103]()`

---

# Page: Sensitive Data and PII Handling

# Sensitive Data and PII Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/big_data.md](docs/features/big_data.md)
- [docs/features/collaborative_data_profiling.md](docs/features/collaborative_data_profiling.md)
- [docs/features/pii_identification_management.md](docs/features/pii_identification_management.md)
- [docs/features/sensitive_data.md](docs/features/sensitive_data.md)
- [examples/features/mask_sensitive.py](examples/features/mask_sensitive.py)
- [examples/features/urls.py](examples/features/urls.py)
- [tests/unit/test_custom_sample.py](tests/unit/test_custom_sample.py)
- [tests/unit/test_interactions.py](tests/unit/test_interactions.py)
- [tests/unit/test_sensitive.py](tests/unit/test_sensitive.py)

</details>



The `data-profiling` library provides specialized configurations and redaction mechanisms to ensure that generated reports do not leak individual records or sensitive values. This is critical for contexts such as healthcare (HIPAA) or financial services where sharing raw data samples is prohibited.

## The Sensitive Preset

The primary mechanism for handling sensitive data is the `sensitive=True` shorthand parameter in the `ProfileReport` constructor. This preset automatically groups several configuration options to provide only aggregate information while suppressing individual record displays [docs/features/sensitive_data.md:1-11]().

When `sensitive=True` is enabled, the following behaviors are triggered:
*   **Sample Suppression**: The "Sample" section (showing Head and Tail of the dataframe) is disabled [docs/features/sensitive_data.md:16-23]().
*   **Duplicate Detection Suppression**: The "Duplicate rows" section is disabled to prevent leaking specific row values [docs/features/sensitive_data.md:16-23]().
*   **Variable Redaction**: Categorical and Text variables are processed via `redact_summary()` to ensure specific values do not appear in the final output [tests/unit/test_sensitive.py:24-28]().

```python
# Enabling the sensitive preset
report = df.profile_report(sensitive=True)
```

Sources: [docs/features/sensitive_data.md:1-11](), [tests/unit/test_sensitive.py:24-28]()

## Redaction and Masking Implementation

The system ensures privacy by intercepting the summary dictionary before it is passed to the rendering engine. 

### Data Flow for Sensitive Handling

The following diagram illustrates how the `ProfileReport` manages sensitive data during the description phase.

**Sensitive Data Redaction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request (sensitive=True)"]
        Report["Privacy-Compliant HTML Report"]
    end

    subgraph "Code Entity Space"
        DF["pd.DataFrame / Spark DataFrame"]
        PR["ProfileReport (src/data_profiling/model/describe.py)"]
        Config["Settings.sensitive (src/data_profiling/config.py)"]
        Summarizer["ProfilingSummarizer (src/data_profiling/model/summarizer.py)"]
        Redact["redact_summary()"]
        Render["Renderer (src/data_profiling/report/renderer.py)"]
    end

    User -->|Initialize| PR
    PR -->|Check| Config
    DF -->|Describe| Summarizer
    Summarizer -->|Raw Stats| Redact
    Config -->|If True| Redact
    Redact -->|Masked Stats| Render
    Render --> Report
```
Sources: [src/data_profiling/model/describe.py](), [docs/features/sensitive_data.md:1-11]()

### Categorical and Text Variable Redaction
For variables identified as `Categorical` or `Text`, the summarizer avoids including the actual raw values in frequency tables or character analyses when sensitive mode is active. This prevents the "leakage" of names, addresses, or identifiers while still allowing for the analysis of distributions (e.g., length, count of nulls) [tests/unit/test_sensitive.py:24-28]().

## Custom Mock Sample Injection

In some scenarios, users may want to show a "representative" sample without using real data. The library allows for the injection of a custom mock dataset to replace the actual dataframe sample in the report [docs/features/sensitive_data.md:25-42]().

This is achieved by passing a dictionary to the `sample` parameter:

| Key | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | The title displayed in the Sample section of the report. |
| `data` | `pd.DataFrame` | The synthetic or mock data to be rendered. |
| `caption` | `str` | A disclaimer or explanation of the data's nature. |

**Example: Injecting Mock Data**
[examples/features/mask_sensitive.py:12-48]()
```python
mock_data = pd.DataFrame({
    "name": ["Mock User A", "Mock User B"],
    "value": [10, 20]
})

report = ProfileReport(
    df,
    sensitive=True,
    sample={
        "name": "Synthetic Data Sample",
        "data": mock_data,
        "caption": "Disclaimer: This is synthetic data for illustrative purposes."
    }
)
```
Sources: [docs/features/sensitive_data.md:25-42](), [tests/unit/test_custom_sample.py:7-39]()

## Disabling Specific Sections

If the `sensitive=True` preset is too broad, users can granularly disable specific data-leaking components via the `ProfileReport` constructor or the `Settings` object [docs/features/sensitive_data.md:18-23]():

*   `samples=None`: Completely removes the Sample section.
*   `duplicates=None`: Completely removes the Duplicate Rows section.
*   `interactions=None`: Disables pairwise scatter plots which might reveal individual data points [examples/features/mask_sensitive.py:47-47]().

Sources: [docs/features/sensitive_data.md:18-23](), [examples/features/mask_sensitive.py:41-48]()

## PII Management in Enterprise (YData Fabric)

While the open-source `data-profiling` library provides redaction and masking, automated Personally Identifiable Information (PII) identification is an advanced feature integrated into the **YData Fabric Data Catalog** [docs/features/pii_identification_management.md:1-18]().

**Entity Mapping: Open Source vs. Enterprise PII**
```mermaid
graph LR
    subgraph "data-profiling (Open Source)"
        S_Param["sensitive=True"]
        S_Redact["redact_summary()"]
        S_Sample["Custom Sample Injection"]
    end

    subgraph "YData Fabric (Enterprise)"
        NER["Named Entity Recognition (NER)"]
        Catalog["Data Catalog PII Tagger"]
        Compliance["GDPR/CCPA Compliance Engine"]
    end

    S_Param -.->|Manual Trigger| S_Redact
    NER -->|Automated Detection| Catalog
    Catalog -->|Metadata Management| Compliance
```
Sources: [docs/features/pii_identification_management.md:15-21](), [docs/features/collaborative_data_profiling.md:33-41]()

## Important Privacy Considerations

### Numeric Aggregates and Information Leakage
The library warns that sensitive numeric data (e.g., phone numbers, credit card suffixes) should be cast to `str` before profiling. If pandas coerces these to numeric types, the library will compute aggregates like `min`, `max`, and `quantiles`, which can leak information about the underlying sensitive values [docs/features/sensitive_data.md:44-54]().

### Local Execution
A key security feature of `data-profiling` is that all computations are performed locally on the user's machine or within their private Spark cluster. No data is transmitted to external services during the profiling process [docs/features/sensitive_data.md:13-14]().

Sources: [docs/features/sensitive_data.md:13-14](), [docs/features/sensitive_data.md:44-54]()

---

# Page: Great Expectations Integration

# Great Expectations Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.DS_Store](docs/.DS_Store)
- [docs/advanced_settings/tables/config_general.csv](docs/advanced_settings/tables/config_general.csv)
- [docs/integrations/great_expectations.md](docs/integrations/great_expectations.md)
- [examples/hcc/eda-with-feature-comparison.ipynb](examples/hcc/eda-with-feature-comparison.ipynb)
- [examples/integrations/great_expectations/great_expectations_example.py](examples/integrations/great_expectations/great_expectations_example.py)
- [tests/unit/test_ge_integration_expectations.py](tests/unit/test_ge_integration_expectations.py)

</details>



The `data-profiling` library integrates with [Great Expectations](https://www.greatexpectations.io) (GE) to bridge the gap between exploratory data analysis and automated data quality validation. This integration allows users to automatically generate **Expectation Suites**—essentially unit tests for data—based on the statistical properties identified during the profiling process [docs/integrations/great_expectations.md:12-19]().

!!! note "Support Status"
    Great Expectations integration is maintained for specific legacy versions. To ensure compatibility, use `data-profiling==2.1.0` and `great-expectations==0.13.4` [docs/integrations/great_expectations.md:3-10]().

## Overview of Implementation

The integration is primarily implemented via the `ExpectationsReport` mixin. This mixin provides the `to_expectation_suite()` method to the `ProfileReport` class, allowing a seamless transition from a visual report to a functional validation suite [docs/integrations/great_expectations.md:56-59]().

### Data Flow: From Profile to Expectations
The system transforms the `BaseDescription` (the dictionary containing all calculated statistics) into a set of Expectations by mapping internal variable types to specific validation algorithms.

**Logic Flow for Suite Generation:**
1.  **Summarization**: The standard profiling pipeline runs to calculate statistics (min, max, uniqueness, missing values, etc.).
2.  **Dispatch**: The `ExpectationHandler` identifies the variable type for each column.
3.  **Algorithm Execution**: Type-specific functions in `data_profiling.model.expectation_algorithms` are called to generate assertions [tests/unit/test_ge_integration_expectations.py:5-14]().
4.  **Suite Assembly**: Expectations are collected into a Great Expectations `ExpectationSuite` object [docs/integrations/great_expectations.md:56-59]().

### Entity Mapping: Profile to GE
The following diagram illustrates how the profiling entities map to Great Expectations components.

**Entity Association Diagram**
```mermaid
graph TD
    subgraph "data-profiling Space"
        PR["ProfileReport"]
        DESC["BaseDescription (Stats)"]
        EH["ExpectationHandler"]
    end

    subgraph "Great Expectations Space"
        ES["ExpectationSuite"]
        DC["DataContext"]
        DD["Data Docs"]
        BV["Batch / Validation"]
    end

    PR -- "to_expectation_suite()" --> EH
    DESC -- "input data" --> EH
    EH -- "generates" --> ES
    ES -- "stored in" --> DC
    DC -- "renders" --> DD
    BV -- "uses" --> ES
```
Sources: [docs/integrations/great_expectations.md:56-93](), [tests/unit/test_ge_integration_expectations.py:5-14]()

## The `to_expectation_suite()` Method

This method is the primary entry point for the integration. It handles the creation, optional saving, and validation of the suite [docs/integrations/great_expectations.md:97-105]().

### Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `suite_name` | `str` | The name assigned to the generated Expectation Suite. |
| `data_context` | `DataContext` | A Great Expectations `DataContext` object. If provided, allows saving and building docs [docs/integrations/great_expectations.md:89-93](). |
| `save_suite` | `bool` | If `True`, saves the suite to the Data Context [docs/integrations/great_expectations.md:101](). |
| `run_validation` | `bool` | If `True`, runs the suite against the current DataFrame immediately [docs/integrations/great_expectations.md:102](). |
| `build_data_docs` | `bool` | If `True`, triggers the rendering of GE HTML Data Docs [docs/integrations/great_expectations.md:103](). |
| `handler` | `Handler` | Optional custom handler to override the default type-to-expectation mapping [docs/integrations/great_expectations.md:104](). |

Sources: [docs/integrations/great_expectations.md:97-105](), [examples/integrations/great_expectations/great_expectations_example.py:32-37]()

## Supported Expectation Algorithms

The integration maps profiling results to GE expectations using specialized functions in the `expectation_algorithms` module.

### Type-to-Algorithm Mapping
The system uses the following logic to generate assertions based on variable types:

| Variable Type | Primary Expectations Generated | Source Function |
| :--- | :--- | :--- |
| **Generic** (All) | `expect_column_to_exist`, `expect_column_values_to_not_be_null` (if 0 missing), `expect_column_values_to_be_unique` (if p_unique=1.0) | `generic_expectations` |
| **Numeric** | `expect_column_values_to_be_in_type_list`, `expect_column_values_to_be_between`, `expect_column_values_to_be_increasing/decreasing` | `numeric_expectations` |
| **Categorical** | `expect_column_values_to_be_in_set` (based on value counts) | `categorical_expectations` |
| **DateTime** | `expect_column_values_to_be_between` (with `parse_strings_as_datetimes=True`) | `datetime_expectations` |
| **File** | `expect_file_to_exist` | `file_expectations` |

Sources: [tests/unit/test_ge_integration_expectations.py:22-148]()

### Algorithm Implementation Details
The algorithms are not 1:1 mappings but conditional logic based on the profile statistics. For example, `numeric_expectations` only generates a `between` expectation if both `min` and `max` are present in the summary [tests/unit/test_ge_integration_expectations.py:70-74](). Similarly, `categorical_expectations` will only assert a set of values if the number of distinct values is within reasonable bounds [tests/unit/test_ge_integration_expectations.py:110-112]().

**Algorithm Dispatch Logic**
```mermaid
flowchart TD
    Start["to_expectation_suite()"] --> Summarize["Get Profile Summary"]
    Summarize --> Loop["Iterate over Columns"]
    Loop --> TypeCheck{"Identify Type"}
    
    TypeCheck -- "Numeric" --> Num["numeric_expectations()"]
    TypeCheck -- "Categorical" --> Cat["categorical_expectations()"]
    TypeCheck -- "DateTime" --> DT["datetime_expectations()"]
    TypeCheck -- "Other" --> Generic["generic_expectations()"]
    
    Num --> Assemble["Add to ExpectationSuite"]
    Cat --> Assemble
    DT --> Assemble
    Generic --> Assemble
    
    Assemble --> End["Return Suite / Save to DataContext"]
```
Sources: [tests/unit/test_ge_integration_expectations.py:5-14](), [docs/integrations/great_expectations.md:56-59]()

## Usage Example

The following demonstrates a complete workflow: initializing a GE context, generating a profile, and converting it to a suite with automated validation and documentation building.

```python
import great_expectations as ge
import pandas as pd
from data_profiling import ProfileReport

# 1. Prepare Data
df = pd.read_csv("titanic.csv")

# 2. Initialize Great Expectations Context
data_context = ge.data_context.DataContext(context_root_dir="./ge_root")

# 3. Profile and Convert
profile = ProfileReport(df, title="Titanic Profiling", explorative=True)
suite = profile.to_expectation_suite(
    suite_name="titanic_v1",
    data_context=data_context,
    save_suite=True,
    run_validation=True,
    build_data_docs=True
)
```
Sources: [docs/integrations/great_expectations.md:86-93](), [examples/integrations/great_expectations/great_expectations_example.py:16-29]()

---

# Page: Serialization and Caching

# Serialization and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced_settings/available_settings.md](docs/advanced_settings/available_settings.md)
- [docs/advanced_settings/caching.md](docs/advanced_settings/caching.md)
- [docs/advanced_settings/changing_settings.md](docs/advanced_settings/changing_settings.md)
- [docs/features/comparing_datasets.md](docs/features/comparing_datasets.md)
- [docs/features/metadata.md](docs/features/metadata.md)
- [tests/issues/test_issue502.py](tests/issues/test_issue502.py)
- [tests/notebooks/lazy_pipeline.ipynb](tests/notebooks/lazy_pipeline.ipynb)
- [tests/notebooks/meteorites.ipynb](tests/notebooks/meteorites.ipynb)
- [tests/notebooks/titanic.ipynb](tests/notebooks/titanic.ipynb)
- [tests/unit/test_serialize.py](tests/unit/test_serialize.py)

</details>



This page details the mechanisms for persisting `ProfileReport` objects and the multi-stage internal caching system used to optimize performance. It covers how the library manages data flow from raw DataFrames to rendered outputs, including lazy execution modes and manual cache invalidation.

## Serialization with SerializeReport

The `ProfileReport` class incorporates the `SerializeReport` mixin, which provides methods for dumping and loading report objects using Python's `pickle` protocol. This allows users to save the state of a profile—including the computed statistics—and reload it later without re-running the expensive `describe` pipeline.

### Key Methods
*   `dump(output_path)`: Serializes the `ProfileReport` object to a file. [tests/unit/test_serialize.py:51-51]()
*   `dumps()`: Returns the serialized byte representation of the report. [tests/unit/test_serialize.py:79-79]()
*   `load(input_path)`: Class method to reconstruct a `ProfileReport` from a file. [tests/unit/test_serialize.py:56-56]()
*   `loads(data)`: Class method to reconstruct a `ProfileReport` from bytes. [tests/unit/test_serialize.py:82-82]()

### Validation during Loading
When loading a serialized report into an existing `ProfileReport` instance, the library performs safety checks to ensure the data matches the current object:
1.  **DataFrame Consistency**: The library validates that the DataFrame associated with the new report matches the one used during serialization. If they do not match, a `ValueError` is raised. [tests/unit/test_serialize.py:85-90]()
2.  **Configuration**: By default, the library expects configurations to match, though this can be managed during the `loads` process. [tests/unit/test_serialize.py:81-82]()

**Sources:** `tests/unit/test_serialize.py`

---

## Internal Caching Architecture

The `ProfileReport` object utilizes a four-stage internal cache to prevent redundant computations. Each stage represents a transformation of the data along the profiling pipeline.

### The Four Cache Stages

| Cache Attribute | Content | Source Entity |
| :--- | :--- | :--- |
| `_description_set` | Raw statistical data (dictionaries/BaseDescription). | `describe_1d`, `ProfilingSummarizer` |
| `_report` | The presentation tree (Root/Container objects). | `report_layer` |
| `_html` | Rendered HTML string. | Jinja2 Templates |
| `_widgets` | Rendered IPyWidgets for Jupyter. | `ipywidgets` |

### Cache Data Flow
The following diagram illustrates how data moves through these caches and which code entities are responsible for each transition.

**Diagram: Serialization and Cache Transformation Flow**
```mermaid
graph TD
    DF["pd.DataFrame / Spark DataFrame"] -->|describe_pipeline| DS["_description_set (BaseDescription)"]
    DS -->|render_report| R["_report (Presentation Tree)"]
    R -->|to_html| H["_html (String)"]
    R -->|to_widgets| W["_widgets (IPyWidgets)"]

    subgraph Serialization_Space [SerializeReport Mixin]
        DS -.->|pickle.dump| FILE[".pp file"]
        FILE -.->|pickle.load| DS
    end

    subgraph Cache_Entities [Code Entities]
        DS_Entity["src/data_profiling/model/describe.py"]
        R_Entity["src/data_profiling/report/presentation/"]
        H_Entity["src/data_profiling/report/renderer/"]
    end
```
**Sources:** `docs/advanced_settings/caching.md`, `tests/unit/test_serialize.py`, `tests/notebooks/lazy_pipeline.ipynb`

---

## Cache Invalidation

When configuration settings are modified after a report has been partially or fully computed, the internal caches may become stale. The `invalidate_cache(scope)` method allows developers to clear specific stages of the pipeline. [docs/advanced_settings/caching.md:5-9]()

### Invalidation Scopes
*   `rendering`: Clears `_html`, `_json`, and `_widgets`. Use this when changing visual themes or precision settings that don't affect the underlying statistics. [docs/advanced_settings/caching.md:7-7](), [tests/notebooks/lazy_pipeline.ipynb:115-115]()
*   `report`: Clears the presentation tree (`_report`) and all rendering caches. Use this when changing the structure of the report (e.g., toggling sections like correlations). [docs/advanced_settings/caching.md:8-8]()
*   `None` (Default): Clears all caches, including the `_description_set`. This forces a full re-computation of statistics from the raw DataFrame. [docs/advanced_settings/caching.md:9-9](), [tests/notebooks/lazy_pipeline.ipynb:128-128]()

**Sources:** `docs/advanced_settings/caching.md`, `tests/notebooks/lazy_pipeline.ipynb`

---

## Lazy Execution Mode

The `lazy` parameter in `ProfileReport` controls when the heavy lifting of data profiling occurs. [tests/notebooks/lazy_pipeline.ipynb:49-49]()

### `lazy=False` (Default)
The entire profiling pipeline (description, report generation, and rendering) is triggered immediately upon instantiation of the `ProfileReport` object. This is suitable for small datasets where immediate feedback is desired. [tests/notebooks/lazy_pipeline.ipynb:49-49]()

### `lazy=True`
Instantiation only initializes the configuration and stores the DataFrame reference. No computation occurs until an output method (like `to_html()`, `to_widgets()`, or accessing the `description_set` property) is called. [tests/notebooks/lazy_pipeline.ipynb:69-70]()

**Execution Behavior in Lazy Mode:**
1.  **Instantiation**: `profile = ProfileReport(df, lazy=True)` -> No progress bars, no CPU usage. [tests/notebooks/lazy_pipeline.ipynb:98-99]()
2.  **Property Access**: Accessing `profile.description_set` triggers the univariate and multivariate analysis. [tests/notebooks/lazy_pipeline.ipynb:102-103]()
3.  **Rendering**: Accessing `profile.html` or calling `to_file()` triggers the presentation layer and template rendering. [tests/notebooks/lazy_pipeline.ipynb:110-111]()

**Sources:** `tests/notebooks/lazy_pipeline.ipynb`, `tests/notebooks/meteorites.ipynb`, `tests/notebooks/titanic.ipynb`

---

## Implementation Reference: `serialize_report.py` logic

The logic for serialization ensures that the `_description_set` is the primary object preserved. When a report is reloaded:
*   The `_description_set` is restored to its state at the time of dumping. [tests/unit/test_serialize.py:57-58]()
*   The `_report` (presentation tree) and rendering caches are typically reset to `None` to ensure that any new configuration in the loading environment is applied when the report is next rendered. [tests/unit/test_serialize.py:60-61]()

**Diagram: Object Lifecycle and Persistence**
```mermaid
sequenceDiagram
    participant User
    participant PR as ProfileReport (Instance)
    participant SR as SerializeReport (Mixin)
    participant Cache as Internal Cache

    User->>PR: ProfileReport(df, lazy=True)
    User->>PR: to_json()
    PR->>Cache: Check _description_set
    Cache-->>PR: Miss
    PR->>PR: Run Describe Pipeline
    PR->>Cache: Store _description_set
    PR-->>User: JSON String

    User->>SR: dump("profile.pp")
    SR->>Cache: Read _description_set
    SR->>User: Save to Disk

    Note over User, SR: Later / Different Session

    User->>SR: load("profile.pp")
    SR->>PR: Create new Instance
    SR->>Cache: Populate _description_set
    PR-->>User: ProfileReport (Ready)
```
**Sources:** `tests/unit/test_serialize.py`, `tests/notebooks/lazy_pipeline.ipynb`

---

# Page: Spark Backend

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

# Page: Spark Setup and Configuration

# Spark Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report_form.yaml](.github/ISSUE_TEMPLATE/bug_report_form.yaml)
- [.github/ISSUE_TEMPLATE/feature_request_form.yaml](.github/ISSUE_TEMPLATE/feature_request_form.yaml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [docs/index.md](docs/index.md)
- [docs/integrations/pyspark.md](docs/integrations/pyspark.md)
- [make.bat](make.bat)

</details>



This page details the technical requirements and configuration parameters necessary to enable the Spark backend for `data-profiling`. Since version 4.0.0, the library supports distributed profiling using PySpark, allowing it to handle datasets that exceed local memory limits [docs/integrations/pyspark.md:4-5]().

## Installation and Prerequisites

To use the Spark backend, the environment must satisfy specific system-level and Python dependencies.

### System Requirements
1.  **Java JDK**: Spark requires a Java runtime. Java 11 or 17 is recommended [Makefile:39-39](), [.github/workflows/tests.yml:144-148]().
2.  **Apache Spark**: A Spark installation (version > 3.3) is required [docs/integrations/pyspark.md:29-30]().
3.  **Hadoop**: Usually bundled with Spark binaries (e.g., Hadoop 2.7 or 3.x) [docs/integrations/pyspark.md:36-36]().

### Python Dependencies
The library requires `pyspark` and `pyarrow` for efficient data serialization between JVM and Python processes.
*   `pyspark >= 3.3` [docs/integrations/pyspark.md:29-30]()
*   `pyarrow > 4.0.0` [.github/workflows/tests.yml:167-167]()

Installation via pip:
```bash
pip install "data-profiling[pyspark]"
```
[docs/integrations/pyspark.md:79-80]()

### Environment Variables
For the Spark driver and executors to correctly locate the Python interpreter and manage local storage, the following variables should be configured:

| Variable | Description |
| :--- | :--- |
| `PYSPARK_PYTHON` | Path to the Python executable for executors [.github/workflows/tests.yml:170-170]() |
| `PYSPARK_DRIVER_PYTHON` | Path to the Python executable for the driver [.github/workflows/tests.yml:171-171]() |
| `SPARK_LOCAL_IP` | Usually set to `127.0.0.1` for local mode [.github/workflows/tests.yml:172-172]() |
| `SPARK_LOCAL_DIRS` | Temporary directory for Spark shuffle files [.github/workflows/tests.yml:173-173]() |

**Sources:** [.github/workflows/tests.yml:144-174](), [docs/integrations/pyspark.md:20-80](), [Makefile:37-43]()

---

## SparkSession Configuration

The `SparkSession` must be initialized before passing a Spark DataFrame to `ProfileReport`. Specific settings are recommended to ensure compatibility with `data-profiling` logic.

### Recommended Fixture Setup
When running tests or production pipelines, the session should be configured to handle ANSI SQL and host binding correctly:

```python
from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .master("local[*]") \
    .appName("DataProfiling") \
    .config("spark.sql.ansi.enabled", "true") \
    .config("spark.driver.host", "127.0.0.1") \
    .getOrCreate()
```

### Data Flow: From SparkSession to ProfileReport
The following diagram illustrates how the system transitions from a standard Spark environment into the `data-profiling` entity space.

**Diagram: Spark Integration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Script"]
        SparkEnv["Spark Cluster/Local"]
    end

    subgraph "Code Entity Space"
        S_SESS["pyspark.sql.SparkSession"]
        S_DF["pyspark.sql.DataFrame"]
        PR["data_profiling.ProfileReport"]
        S_SET["data_profiling.config.SparkSettings"]
    end

    User -->|Initializes| S_SESS
    S_SESS -->|Reads Data| S_DF
    S_DF -->|Passed to| PR
    PR -->|Uses| S_SET
    S_SET -->|Controls| SparkBackend["Spark Backend Logic"]
```
**Sources:** [docs/integrations/pyspark.md:108-120](), [.github/workflows/tests.yml:169-173]()

---

## SparkSettings Configuration Object

The Spark backend behavior is governed by a specialized configuration subset. While most `Settings` apply to both pandas and Spark, specific flags impact how Spark jobs are executed.

### Key Spark Configuration Parameters
The configuration system (often defined via YAML or Pydantic models) includes parameters that manage the overhead of distributed computation.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `spark.sql.ansi.enabled` | Boolean | Ensures standard SQL behavior for type casts. |
| `spark.driver.host` | String | Sets the address for the driver to bind to. |

### Integration Guide (`pyspark.md`)
The integration documentation emphasizes that while the interface remains a single line of code (`ProfileReport(df)`), the internal execution switches to a distributed summarizer [docs/integrations/pyspark.md:14-18]().

**Supported Features in Spark:**
*   **Univariate Analysis**: Descriptive statistics for individual columns [docs/integrations/pyspark.md:93-93]().
*   **Samples**: Head and Tail retrieval using Spark actions [docs/integrations/pyspark.md:94-94]().
*   **Correlations**: Pearson and Spearman matrices computed via Spark MLlib or native aggregates [docs/integrations/pyspark.md:95-95]().

**Sources:** [docs/integrations/pyspark.md:82-101](), [.github/workflows/tests.yml:124-138]()

---

## Automated Testing Environment

The codebase maintains a rigorous CI pipeline for Spark across multiple Python and PySpark versions to ensure configuration stability.

### CI Test Matrix
The project tests compatibility for:
*   **Python Versions**: 3.10, 3.11, 3.12 [.github/workflows/tests.yml:131-136]()
*   **Spark Versions**: 3.5.x (Legacy) and 4.0.x (Current) [.github/workflows/tests.yml:130-135]()

### Test Execution Entity Map
This diagram bridges the testing commands to the internal backend test structures.

**Diagram: Spark Test Infrastructure**
```mermaid
graph LR
    subgraph "Commands"
        M_TS["make test_spark"]
    end

    subgraph "Code Entities"
        PYT["pytest"]
        S_B_DIR["tests/backends/spark_backend/"]
        S_CONF["tests/backends/spark_backend/conftest.py"]
    end

    M_TS -->|Invokes| PYT
    PYT -->|Targets| S_B_DIR
    S_B_DIR -->|Loads Fixtures| S_CONF
    S_CONF -->|Provides| SparkSessionFixture["SparkSession Fixture"]
```
**Sources:** [Makefile:12-14](), [.github/workflows/tests.yml:176-180](), [tests/backends/spark_backend/conftest.py (referenced)]()

---

## Summary of Integration Steps
1.  **Environment**: Install Java 11/17 and set `PYSPARK_PYTHON` [.github/workflows/tests.yml:144-170]().
2.  **Dependencies**: `pip install data-profiling[pyspark]` [docs/integrations/pyspark.md:79-80]().
3.  **Initialization**: Create a `SparkSession` with `spark.sql.ansi.enabled=true`.
4.  **Execution**: Pass a `pyspark.sql.DataFrame` to `ProfileReport(df)` [docs/integrations/pyspark.md:118-118]().

**Sources:** [docs/integrations/pyspark.md:1-132](), [.github/workflows/tests.yml:124-182](), [Makefile:12-14, 37-43]()

---

# Page: Spark Backend Implementation

# Spark Backend Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [tests/backends/spark_backend/test_correlations_spark.py](tests/backends/spark_backend/test_correlations_spark.py)
- [tests/backends/spark_backend/test_descriptions_spark.py](tests/backends/spark_backend/test_descriptions_spark.py)
- [tests/backends/spark_backend/test_duplicates.py](tests/backends/spark_backend/test_duplicates.py)
- [tests/backends/spark_backend/test_issue1429.py](tests/backends/spark_backend/test_issue1429.py)
- [tests/backends/spark_backend/test_issue1602.py](tests/backends/spark_backend/test_issue1602.py)
- [tests/backends/spark_backend/test_issue1722.py](tests/backends/spark_backend/test_issue1722.py)
- [tests/backends/spark_backend/test_missing_spark.py](tests/backends/spark_backend/test_missing_spark.py)
- [tests/backends/spark_backend/test_sample_spark.py](tests/backends/spark_backend/test_sample_spark.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The Spark backend provides a distributed computing alternative to the default pandas-based profiling engine. It is designed to handle large-scale datasets by leveraging PySpark for statistical computations, while maintaining a consistent interface with the rest of the `data-profiling` library.

## Overview and Architecture

The Spark implementation mirrors the pandas backend structure but substitutes pandas-specific operations with Spark SQL functions and DataFrame transformations. The backend is activated when a `pyspark.sql.DataFrame` is passed to the `ProfileReport` constructor.

### Data Flow and Dispatch
The system uses a dispatch pattern where high-level requests for correlations or missing data visualizations are routed to Spark-specific implementations located in `src/data_profiling/model/spark/`.

**Natural Language to Code Entity Mapping: Execution Flow**

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Spark Summarizer** | `ProfilingSummarizer(typeset, use_spark=True)` | [tests/conftest.py:52-53]() |
| **Numeric Profiling** | `describe_numeric_1d_spark` | [tests/backends/spark_backend/test_issue1429.py:88-90]() |
| **Generic Profiling** | `describe_generic_spark` | [tests/backends/spark_backend/test_issue1429.py:80-82]() |
| **Value Counts** | `describe_counts_spark` | [tests/backends/spark_backend/test_issue1429.py:76-78]() |
| **Sample Extraction** | `get_sample_spark` | [tests/backends/spark_backend/test_sample_spark.py:6-6]() |

**System Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Interface Layer"
        PR["ProfileReport"]
    end

    subgraph "Spark Backend (src/data_profiling/model/spark/)"
        D["describe()"]
        C["correlations_spark.py"]
        M["missing_spark.py"]
        S["sample_spark.py"]
        DP["duplicates_spark.py"]
    end

    subgraph "Compute Modules"
        NS["numeric_stats_spark"]
        PC["spark_pearson_compute"]
        SC["spark_spearman_compute"]
    end

    PR --> D
    D --> NS
    D --> C
    D --> M
    C --> PC
    C --> SC
    D --> S
    D --> DP
```
Sources: [tests/backends/spark_backend/test_descriptions_spark.py:9-9](), [tests/backends/spark_backend/test_correlations_spark.py:11-16](), [tests/backends/spark_backend/test_sample_spark.py:6-6](), [tests/backends/spark_backend/test_duplicates.py:5-5]()

## Statistical Computation

### Numeric Variable Analysis
The Spark backend implements numeric statistics such as mean, standard deviation, variance, skewness, and kurtosis using Spark's native aggregation functions.

*   **Percentiles & Moments**: Spark computes quantiles (5%, 25%, 50%, 75%, 95%) and moments (kurtosis, skewness) via `numeric_stats_spark` [tests/backends/spark_backend/test_issue1429.py:17-18]().
*   **Permissive Casts**: To ensure compatibility with various Spark versions and configurations, the backend often relies on setting `spark.sql.ansi.enabled` to `false` in the `SparkSession` to allow for more flexible type casting during profiling [tests/conftest.py:122-122]().
*   **NaN Handling**: Spark handles `NaN` and `None` differently than pandas. The backend converts `NaN` to `None` in specific contexts to ensure consistency in the final summary [tests/backends/spark_backend/test_issue1429.py:92-95]().

### Categorical and Generic Analysis
*   **Value Counts**: Computed via `describe_counts_spark`, which returns a pandas Series of counts for the top values, excluding `NaN` [tests/backends/spark_backend/test_issue1429.py:113-114]().
*   **Distinct Counts**: Computed via `describe_generic_spark` to identify unique and missing values [tests/backends/spark_backend/test_issue1429.py:80-82]().

Sources: [tests/backends/spark_backend/test_issue1429.py:61-97](), [tests/conftest.py:117-124]()

## Correlations and Missing Data

The Spark backend implements the `CorrelationBackend` and `MissingDataBackend` patterns to provide distributed versions of standard visualizations.

### Correlation Implementation
Two primary correlation methods are currently implemented for Spark:
1.  **Pearson**: Implemented in `spark_pearson_compute` [tests/backends/spark_backend/test_correlations_spark.py:11-13]().
2.  **Spearman**: Implemented in `spark_spearman_compute` [tests/backends/spark_backend/test_correlations_spark.py:14-16]().

**Comparison of Correlation Backend Support**
| Method | Spark Support | Implementation |
| :--- | :--- | :--- |
| Pearson | Yes | `spark_pearson_compute` |
| Spearman | Yes | `spark_spearman_compute` |
| Kendall | No | Raises `NotImplementedError` |

Sources: [tests/backends/spark_backend/test_correlations_spark.py:52-87]()

### Missing Data Visualization
The Spark backend provides distributed missing data analysis. For example, `missing_bar` generates a bar chart representing the nullity of the dataset by aggregating missing value counts across Spark partitions [tests/backends/spark_backend/test_missing_spark.py:8-8]().

Sources: [tests/backends/spark_backend/test_missing_spark.py:24-28]()

## Samples and Duplicates

### Sample Extraction
The function `get_sample_spark` is used to retrieve "head" and "random" samples from the distributed DataFrame. It allows users to configure the number of rows retrieved via `config.samples.head` [tests/backends/spark_backend/test_sample_spark.py:41-49]().

### Duplicate Detection
`get_duplicates_spark` identifies duplicate rows by performing a group-by operation on all columns (or a subset) and counting occurrences. It populates the `n_duplicates` statistic in the report summary [tests/backends/spark_backend/test_duplicates.py:29-38]().

Sources: [tests/backends/spark_backend/test_sample_spark.py:40-68](), [tests/backends/spark_backend/test_duplicates.py:20-40]()

## Known Gaps and Edge Cases

The Spark backend is under active development and has several known limitations compared to the pandas backend:

*   **Kendall Correlation**: Not currently implemented for Spark; calling it will raise a `NotImplementedError` [tests/backends/spark_backend/test_correlations_spark.py:85-86]().
*   **Pairwise Interactions**: Spark-based scatter plot interactions are currently pending implementation.
*   **Complex Types**: While Spark supports complex types like `MapType`, `ArrayType`, and `StructType`, these often require JSON casting or string conversion to be fully compatible with the profiling summarizers [tests/backends/spark_backend/test_issue1722.py:78-85]().
*   **Decimal Types**: Support for `DecimalType` was specifically addressed to ensure high-precision numeric data does not break the profiling pipeline [tests/backends/spark_backend/test_issue1602.py:11-27]().

Sources: [tests/backends/spark_backend/test_correlations_spark.py:80-87](), [tests/backends/spark_backend/test_issue1722.py:59-91](), [tests/backends/spark_backend/test_issue1602.py:1-34]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.DS_Store](docs/.DS_Store)
- [docs/integrations/bytewax.md](docs/integrations/bytewax.md)
- [docs/integrations/great_expectations.md](docs/integrations/great_expectations.md)
- [docs/integrations/ides.md](docs/integrations/ides.md)

</details>



The `data-profiling` library is designed to fit into diverse data science workflows, ranging from interactive exploration in local IDEs to automated data quality checks in streaming pipelines. This section provides an overview of how the library connects with third-party tools and platforms.

## Overview of Ecosystem Connectivity

`data-profiling` serves as a bridge between raw data sources and actionable insights. The integration architecture allows it to consume various DataFrame types (Pandas, Spark) and output results into formats compatible with modern development environments and data orchestration platforms.

The following diagram illustrates the relationship between the core `ProfileReport` and the supported integration categories:

### Integration Architecture
```mermaid
graph TD
    subgraph "Data Sources (Code Entity Space)"
        DF["pandas.DataFrame"]
        SDF["pyspark.sql.DataFrame"]
    end

    subgraph "Core Library"
        PR["data_profiling.ProfileReport"]
    end

    subgraph "Notebook & IDEs"
        NB["Jupyter/VS Code"]
        PC["PyCharm External Tools"]
    end

    subgraph "Pipeline & Platforms"
        BW["Bytewax Streaming"]
        GE["Great Expectations"]
        DB["Databricks"]
    end

    DF --> PR
    SDF --> PR
    PR --> NB
    PR --> PC
    PR --> BW
    PR --> GE
    PR --> DB
```
**Sources:** [docs/integrations/bytewax.md:109-124](), [docs/integrations/great_expectations.md:70-79](), [docs/integrations/ides.md:3-36]()

---

## Notebook and IDE Integrations
The library offers deep integration with interactive environments to provide a seamless "EDA-in-place" experience.

*   **Jupyter and VS Code**: Support for rich HTML representations via `_repr_html_`, interactive `ipywidgets` for navigation, and embedded iframes.
*   **PyCharm**: Can be configured as an **External Tool** [docs/integrations/ides.md:26-36](), allowing users to right-click a dataset file and generate a report using the `data_profiling` executable.
*   **Pandas Decorator**: Injects the `profile_report()` method directly into Pandas DataFrames for quick access.

For details, see [Notebook and IDE Integrations](#6.1).

**Sources:** [docs/integrations/ides.md:1-43]()

---

## Pipeline and Platform Integrations
`data-profiling` extends beyond static analysis, integrating with tools that handle data in motion or within managed cloud environments.

### Streaming with Bytewax
The library integrates with **Bytewax** to profile streaming data. By using stateful window operators (e.g., `TumblingWindow`), `data-profiling` can generate snapshots of data quality for specific time windows or device IDs in real-time [docs/integrations/bytewax.md:66-102]().

### Data Validation with Great Expectations
The `to_expectation_suite()` method allows users to transform a `ProfileReport` into a **Great Expectations** `ExpectationSuite` [docs/integrations/great_expectations.md:56-59](). This enables "unit testing for data" by automatically generating assertions based on the statistical properties discovered during profiling.

| Integration | Primary Use Case | Key Function/Class |
| :--- | :--- | :--- |
| **Bytewax** | Real-time stream profiling | `bytewax.dataflow.Dataflow` [docs/integrations/bytewax.md:52-53]() |
| **Great Expectations** | Automated data quality suites | `to_expectation_suite()` [docs/integrations/great_expectations.md:79-79]() |
| **Databricks** | Distributed Spark profiling | `ProfileReport(spark_df)` |

For details, see [Pipeline and Platform Integrations](#6.2).

**Sources:** [docs/integrations/bytewax.md:1-131](), [docs/integrations/great_expectations.md:1-110]()

---

## Dataflow and Code Mapping
This diagram maps the natural language concept of "Profiling a Stream" to the specific code entities used in the Bytewax integration.

### Streaming Integration Map
```mermaid
graph LR
    subgraph "Natural Language: Streaming EDA"
        Input["Incoming Stream"]
        Window["Time Windowing"]
        Profile["Generate Report"]
    end

    subgraph "Code Entity Space"
        Input --> CSV["bytewax.connectors.files.CSVInput"]
        Window --> TW["bytewax.window.TumblingWindow"]
        Profile --> PR_Call["data_profiling.ProfileReport(tsmode=True)"]
    end

    CSV -.-> [docs/integrations/bytewax.md:53-53]
    TW -.-> [docs/integrations/bytewax.md:97-97]
    PR_Call -.-> [docs/integrations/bytewax.md:122-124]
```
**Sources:** [docs/integrations/bytewax.md:51-131]()

---

# Page: Notebook and IDE Integrations

# Notebook and IDE Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [docs/integrations/ides.md](docs/integrations/ides.md)
- [tests/notebooks/lazy_pipeline.ipynb](tests/notebooks/lazy_pipeline.ipynb)
- [tests/notebooks/meteorites.ipynb](tests/notebooks/meteorites.ipynb)
- [tests/notebooks/titanic.ipynb](tests/notebooks/titanic.ipynb)
- [tests/unit/test_decorator.py](tests/unit/test_decorator.py)

</details>



This section documents the native support for interactive environments, specifically focusing on Jupyter Notebook/Lab, VS Code, and other IDEs. The library provides specialized output methods, progress tracking via `ipywidgets`, and a pandas decorator for seamless data profiling within a data science workflow.

## Jupyter Notebook and Lab Usage

The library provides multiple ways to display reports within Jupyter environments, catering to different performance needs and interactivity requirements.

### Display Methods and `_repr_html_`
The `ProfileReport` class implements `_repr_html_`, allowing it to be rendered automatically when a `ProfileReport` object is the last line in a Jupyter cell [tests/notebooks/meteorites.ipynb:84-87](). For explicit rendering, the library provides several methods:

| Method | Description | Implementation Detail |
| :--- | :--- | :--- |
| `to_widgets()` | Renders the report as native `ipywidgets`. | Uses `Tab` and `HTML` widgets for a paginated UI [tests/notebooks/titanic.ipynb:92-97](). |
| `to_notebook_iframe()` | Renders the HTML report inside an `<iframe>`. | Useful for isolated styling and avoiding CSS conflicts [tests/notebooks/titanic.ipynb:108-111](). |
| `display(pr)` | Standard IPython display. | Dispatches to the object's HTML representation [tests/notebooks/meteorites.ipynb:135-140](). |

### Progress Bars
Interactive progress bars are powered by `ipywidgets` (specifically `FloatProgress`) when running in a notebook environment [tests/notebooks/meteorites.ipynb:106-108](). These can be toggled via the `progress_bar` parameter in the constructor [tests/notebooks/titanic.ipynb:53-55]().

**Data Flow: Notebook Rendering**
The following diagram illustrates how a `ProfileReport` transitions from computation to notebook display.

Title: Notebook Display Data Flow
```mermaid
graph TD
    subgraph "Notebook Environment"
        "CellExecution"["Jupyter Cell Execution"]
        "IPyDisplay"["IPython.display"]
    end

    subgraph "ProfileReport Entity"
        "PR_Obj"["ProfileReport Object"]
        "to_widgets"["to_widgets()"]
        "to_nb_iframe"["to_notebook_iframe()"]
        "_repr_html_"["_repr_html_()"]
    end

    subgraph "Widget Layer"
        "IPyW"["ipywidgets.widgets"]
        "FloatProg"["FloatProgress (Progress Bar)"]
    end

    "CellExecution" --> "PR_Obj"
    "PR_Obj" -- "Triggered by display()" --> "_repr_html_"
    "PR_Obj" -- "Explicit Call" --> "to_widgets"
    "PR_Obj" -- "Explicit Call" --> "to_nb_iframe"
    "to_widgets" --> "IPyW"
    "PR_Obj" -- "Calculation Phase" --> "FloatProg"
    "_repr_html_" --> "IPyDisplay"
    "to_nb_iframe" --> "IPyDisplay"
```
Sources: [tests/notebooks/meteorites.ipynb:84-110](), [tests/notebooks/titanic.ipynb:49-111]()

## Pandas Decorator
The library injects a `profile_report` method directly into pandas DataFrames via a controller pattern. This allows users to call `df.profile_report()` instead of instantiating the class manually [tests/notebooks/lazy_pipeline.ipynb:65-70]().

*   **Lazy Execution**: When using the decorator, the report can be initialized in `lazy=True` mode, where no computation happens until an output method (like `to_html` or `to_file`) is called [tests/notebooks/lazy_pipeline.ipynb:69-75]().
*   **Configuration Injunction**: Arguments passed to `df.profile_report(...)` are forwarded to the `ProfileReport` constructor [tests/unit/test_decorator.py:12-17]().

Sources: [tests/notebooks/lazy_pipeline.ipynb:65-75](), [tests/unit/test_decorator.py:11-17]()

## IDE Support and External Tools

### PyCharm Integration
The package can be integrated into PyCharm as an **External Tool**. This allows developers to right-click a dataset file (e.g., CSV) and generate a report without writing Python code [docs/integrations/ides.md:3-6]().

*   **Program**: Path to the `data_profiling` executable [docs/integrations/ides.md:12-24]().
*   **Arguments**: `"$FilePath$" "$FileDir$/$FileNameWithoutAllExtensions$_report.html"` [docs/integrations/ides.md:33-34]().

### VS Code and Devcontainers
The repository includes a `.devcontainer` configuration to provide a consistent development environment for VS Code users [.devcontainer/devcontainer.json:4-5]().

*   **Base Image**: `mcr.microsoft.com/vscode/devcontainers/python` (defaulting to 3.10-bullseye) [.devcontainer/devcontainer.json:13]().
*   **Extensions**: Automatically installs `ms-python.python`, `ms-python.vscode-pylance`, and `ms-azuretools.vscode-docker` [.devcontainer/devcontainer.json:36-40]().
*   **Post-Create**: Automatically installs dependencies from `requirements.txt`, `requirements-dev.txt`, and `requirements-test.txt` [.devcontainer/devcontainer.json:46]().
*   **Features**: Enables `jupyterlab` within the container [.devcontainer/devcontainer.json:50-52]().

**Natural Language to Code Entity Space: IDE Config**

Title: IDE and Container Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        "VSCode_Env"["VS Code Development Environment"]
        "PyCharm_Tool"["PyCharm External Tool"]
        "Notebook_UI"["Interactive Notebook UI"]
    end

    subgraph "Code Entity Space"
        "DevCont"["devcontainer.json"]
        "Dockerfile"["Dockerfile"]
        "PR_Exec"["data_profiling (CLI Executable)"]
        "RepHTML"["_repr_html_"]
        "RepWidget"["to_widgets"]
    end

    "VSCode_Env" -- "Configured by" --> "DevCont"
    "DevCont" -- "Uses" --> "Dockerfile"
    "PyCharm_Tool" -- "Invokes" --> "PR_Exec"
    "Notebook_UI" -- "Renders via" --> "RepHTML"
    "Notebook_UI" -- "Renders via" --> "RepWidget"
```
Sources: [.devcontainer/devcontainer.json:4-52](), [.devcontainer/Dockerfile:1-6](), [docs/integrations/ides.md:31-35](), [tests/notebooks/titanic.ipynb:92-111]()

## Caching and Invalidation in Notebooks
In an interactive session, re-running cells can be expensive. The library manages an internal cache for the description set, report structure, and rendered HTML [tests/notebooks/lazy_pipeline.ipynb:96-112]().

*   **Invalidation**: Users can manually trigger `invalidate_cache(scope="rendering")` if they change visual settings (like themes) without wanting to recompute the underlying statistics [tests/notebooks/lazy_pipeline.ipynb:114-117]().
*   **Automatic Invalidation**: Changing core configuration (like `samples.head`) triggers a full cache invalidation on the next execution [tests/notebooks/lazy_pipeline.ipynb:124-130]().

Sources: [tests/notebooks/lazy_pipeline.ipynb:96-130]()

---

# Page: Pipeline and Platform Integrations

# Pipeline and Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/integrations/bytewax.md](docs/integrations/bytewax.md)
- [docs/integrations/interactive_applications.md](docs/integrations/interactive_applications.md)
- [docs/integrations/other_dataframe_libraries.md](docs/integrations/other_dataframe_libraries.md)
- [examples/integrations/databricks/ydata-profiling in Databricks.dbc](examples/integrations/databricks/ydata-profiling in Databricks.dbc)
- [examples/integrations/databricks/ydata-profiling in Databricks.ipynb](examples/integrations/databricks/ydata-profiling in Databricks.ipynb)
- [examples/integrations/ydata_fabric_pipelines/data_profiling.ipynb](examples/integrations/ydata_fabric_pipelines/data_profiling.ipynb)
- [examples/titanic/titanic_cloud.ipynb](examples/titanic/titanic_cloud.ipynb)

</details>



The `data-profiling` library is designed to be highly portable, supporting integration with modern data orchestration tools, streaming frameworks, and various cloud platforms. This page documents how the `ProfileReport` class and its underlying engine interface with external ecosystems like Bytewax, YData Fabric, Databricks, and alternative DataFrame libraries.

## Streaming Pipelines with Bytewax

Integration with [Bytewax](https://github.com/bytewax/bytewax) allows for real-time data profiling of streaming snapshots [docs/integrations/bytewax.md:5-10](). In this architecture, Bytewax handles the stateful windowing of data, while `data-profiling` generates reports for discrete time intervals or device-specific clusters.

### Implementation Flow
The typical implementation involves using Bytewax's `Dataflow` to ingest data, followed by a windowing operator like `fold_window` to aggregate records into a list that is then converted to a `pandas.DataFrame` for profiling [docs/integrations/bytewax.md:52-102]().

**Data Flow: Streaming to Profile**
```mermaid
graph TD
    subgraph "Bytewax Pipeline"
        A["CSVInput / Kafka"] --> B["flow.map(parse_time)"]
        B --> C["flow.fold_window()"]
        C --> D["acc_values (Accumulator)"]
    end
    
    subgraph "data-profiling Integration"
        D --> E["pd.DataFrame(readings)"]
        E --> F["ProfileReport(tsmode=True)"]
        F --> G["profile.to_file()"]
    end
    
    "Source: docs/integrations/bytewax.md"
```

In streaming contexts, the `tsmode=True` and `sortby` parameters are critical for identifying temporal patterns in the windowed data [docs/integrations/bytewax.md:122-124]().

**Sources:** [docs/integrations/bytewax.md:33-131](), [docs/integrations/bytewax.md:168-177]()

## YData Fabric Pipelines

`data-profiling` is a core component of YData Fabric pipelines, where it serves as the primary tool for Exploratory Data Analysis (EDA) steps [examples/integrations/ydata_fabric_pipelines/data_profiling.ipynb:33-40]().

### Metadata and Data Sources
In the Fabric environment, the library interacts with `ydata.labs.datasources.DataSources` and `ydata.metadata.Metadata` to ingest data and persist profiling results as pipeline artifacts [examples/integrations/ydata_fabric_pipelines/data_profiling.ipynb:93-100]().

**Entity Mapping: Fabric Pipeline Integration**
```mermaid
graph LR
    subgraph "Natural Language Space"
        DS["Data Source"]
        MD["Metadata"]
        PR["Profiling Report"]
    end

    subgraph "Code Entity Space"
        YDS["ydata.labs.datasources.DataSources"]
        YMD["ydata.metadata.Metadata"]
        UPR["ydata.profiling.ProfileReport"]
        TOH["ProfileReport.to_html()"]
    end

    DS --- YDS
    MD --- YMD
    PR --- UPR
    UPR --- TOH
```

To visualize the report within the Fabric UI or Kubeflow-based pipelines, the HTML output is often wrapped in a JSON metadata file defined for the `mlpipeline-ui-metadata.json` standard [examples/integrations/ydata_fabric_pipelines/data_profiling.ipynb:223-241]().

**Sources:** [examples/integrations/ydata_fabric_pipelines/data_profiling.ipynb:93-120](), [examples/integrations/ydata_fabric_pipelines/data_profiling.ipynb:196-241]()

## Databricks and Spark Integration

The library supports native profiling of Spark DataFrames within Databricks environments [examples/integrations/databricks/ydata-profiling in Databricks.ipynb:82-84]().

### Execution Model
When running on Databricks, the `ProfileReport` can consume a Spark DataFrame directly. For large-scale datasets, users often disable heavy computations like `interactions` or `infer_dtypes` to optimize performance [examples/integrations/databricks/ydata-profiling in Databricks.ipynb:103-114]().

**Code Interaction: Databricks Display**
```mermaid
graph TD
    subgraph "Databricks Workspace"
        S["spark.table()"] --> DF["pyspark.sql.DataFrame"]
        DF --> PR["ProfileReport"]
        PR --> HTML["report.to_html()"]
        HTML --> DIS["displayHTML()"]
    end
    
    subgraph "data_profiling Package"
        PR_CLS["ProfileReport class"]
        TH_METH["to_html()"]
    end

    PR --- PR_CLS
    HTML --- TH_METH
```

The `displayHTML()` function is a Databricks-specific utility used to render the `to_html()` output directly in the notebook UI [examples/integrations/databricks/ydata-profiling in Databricks.ipynb:146-148]().

**Sources:** [examples/integrations/databricks/ydata-profiling in Databricks.ipynb:49-51](), [examples/integrations/databricks/ydata-profiling in Databricks.ipynb:101-114](), [examples/integrations/databricks/ydata-profiling in Databricks.ipynb:146-148]()

## Other DataFrame Libraries

While the core engine is built on `pandas` and `pyspark`, other libraries in the Python ecosystem (Dask, Vaex, Modin) are supported via conversion to `pandas.DataFrame` [docs/integrations/other_dataframe_libraries.md:3-9]().

### Conversion Patterns

| Library | Conversion Method | Note |
| :--- | :--- | :--- |
| **Dask** | `df.compute()` | Pulls distributed data into local memory [docs/integrations/other_dataframe_libraries.md:13-16](). |
| **Vaex** | `df.to_pandas_df()` | Standard Vaex to Pandas conversion [docs/integrations/other_dataframe_libraries.md:18-21](). |
| **Modin** | `df._to_pandas()` | Uses the internal private method or via intermediate storage [docs/integrations/other_dataframe_libraries.md:22-34](). |

For extremely large datasets in these formats, it is recommended to perform sampling before conversion to avoid `OutOfMemory` errors [docs/integrations/other_dataframe_libraries.md:10-11]().

**Sources:** [docs/integrations/other_dataframe_libraries.md:1-34]()

## Platform Specific Setup

To enable interactive features (like progress bars and widget views) across these platforms, specific installation "extras" are required [docs/getting-started/installation.md:74-80]().

*   **Jupyter/Notebooks:** `pip install data-profiling[notebook]` [docs/getting-started/installation.md:46-48]().
*   **Spark/Databricks:** `pip install data-profiling[pyspark]` [docs/getting-started/installation.md:79-84]().

**Sources:** [docs/getting-started/installation.md:40-56](), [docs/getting-started/installation.md:74-84]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/census/census.py](examples/census/census.py)
- [examples/meteorites/meteorites.ipynb](examples/meteorites/meteorites.ipynb)
- [examples/titanic/titanic.ipynb](examples/titanic/titanic.ipynb)
- [examples/titanic/titanic.py](examples/titanic/titanic.py)
- [examples/usaairquality/usaairquality.ipynb](examples/usaairquality/usaairquality.ipynb)
- [examples/usaairquality/usaairquality.py](examples/usaairquality/usaairquality.py)

</details>



The `examples/` directory serves as a practical gallery for the `data-profiling` library, demonstrating how to handle diverse data types, configure advanced analysis settings, and integrate with notebook environments. These examples range from canonical machine learning datasets to complex time-series and multi-entity scenarios.

### Overview of Example Workflows

Most examples follow a standardized pattern using the `ProfileReport` class and the `cache_file` utility to fetch remote data. The following diagram maps the typical flow from raw data to a rendered report as seen in the example scripts.

**Example Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Load Dataset"] --> B["Prepare Data"]
        B --> C["Generate Profile"]
        C --> D["Export/Display"]
    end

    subgraph "Code Entity Space"
        E["cache_file()"] --> F["pd.read_csv()"]
        F --> G["ProfileReport()"]
        G --> H["to_file() / to_widgets()"]
    end

    A --- E
    B --- F
    C --- G
    D --- H
```
Sources: [examples/titanic/titanic.py:3-15](), [examples/usaairquality/usaairquality.py:6-32]()

---

## Standard Dataset Examples

The library includes several "canonical" examples that highlight specific statistical challenges or configuration requirements.

| Example | Primary Focus | Key Features Demonstrated |
| :--- | :--- | :--- |
| **Titanic** | Classification | Basic profiling, `explorative=True` mode, and Jupyter widget integration. |
| **Meteorites** | Mixed Types | Handling coordinates, constant variables, and highly correlated features. |
| **Census** | Metadata | Using `Dataset` configuration for column definitions and author metadata. |
| **USA Air Quality** | Time-Series | Multi-entity profiling using `tsmode=True` and `sortby` parameters. |

### Time-Series Profiling
The USA Air Quality example demonstrates the library's ability to handle temporal data. By setting `tsmode=True`, the `ProfileReport` shifts from standard histograms to line plots and includes Autocorrelation (ACF) and Partial Autocorrelation (PACF) analysis [examples/usaairquality/usaairquality.ipynb:131-138](). It also introduces the `timeseries_heatmap` to visualize data density across different entities [examples/usaairquality/usaairquality.py:8-25]().

### Metadata and Descriptions
The Census example illustrates how to enrich reports with business context. It uses the `data_profiling.config.Dataset` model to inject descriptions, copyright info, and URLs into the final HTML output [examples/census/census.py:50-57]().

For details, see [Standard Dataset Examples](#7.1).

Sources: [examples/titanic/titanic.py:1-16](), [examples/meteorites/meteorites.ipynb:99-118](), [examples/census/census.py:43-62](), [examples/usaairquality/usaairquality.py:27-32]()

---

## Feature-Specific Examples

Beyond full datasets, specific scripts in `examples/features/` (and specialized notebooks) showcase individual library capabilities.

**Feature Mapping to Code Entities**
```mermaid
graph LR
    subgraph "Library Features"
        "Time-Series Support" --> TS["tsmode=True"]
        "Interactive UI" --> WIDGETS["to_widgets()"]
        "Rich Metadata" --> DESC["variables.descriptions"]
        "Deep Analysis" --> EXPLORATIVE["explorative=True"]
    end

    subgraph "Implementation Site"
        TS --- "ProfileReport"
        WIDGETS --- "data_profiling.ProfileReport"
        DESC --- "data_profiling.config.Dataset"
        EXPLORATIVE --- "ProfileReport.__init__"
    end
```
Sources: [examples/usaairquality/usaairquality.ipynb:171-176](), [examples/titanic/titanic.ipynb:97-98](), [examples/census/census.py:57-60]()

### Advanced Analytics
*   **Correlations:** Examples demonstrate the "Auto" correlation mode which selects the best measure (Pearson, Spearman, etc.) based on the data type.
*   **Unicode/Text:** Demonstrates Russian vocabulary analysis and character-level profiling.
*   **Sensitive Data:** Scripts showing how to mask PII or redact specific summaries using the `sensitive` preset.
*   **Image/URL:** Specialized profiling for EXIF metadata in images and structure analysis for URLs.
*   **Spark:** Large-scale profiling using the PySpark backend.

For details, see [Feature-Specific Examples](#7.2).

Sources: [examples/meteorites/meteorites.ipynb:161-173](), [examples/usaairquality/usaairquality.ipynb:131-139]()

---

# Page: Standard Dataset Examples

# Standard Dataset Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/bank_marketing_data/banking_data.py](examples/bank_marketing_data/banking_data.py)
- [examples/census/census.py](examples/census/census.py)
- [examples/colors/colors.py](examples/colors/colors.py)
- [examples/meteorites/meteorites.ipynb](examples/meteorites/meteorites.ipynb)
- [examples/meteorites/meteorites.py](examples/meteorites/meteorites.py)
- [examples/meteorites/meteorites_cloud.ipynb](examples/meteorites/meteorites_cloud.ipynb)
- [examples/nza/nza.py](examples/nza/nza.py)
- [examples/rdw/rdw.py](examples/rdw/rdw.py)
- [examples/stata_auto/stata_auto.py](examples/stata_auto/stata_auto.py)
- [examples/titanic/titanic.ipynb](examples/titanic/titanic.ipynb)
- [examples/titanic/titanic.py](examples/titanic/titanic.py)
- [examples/vektis/vektis.py](examples/vektis/vektis.py)
- [tests/issues/test_issue377.py](tests/issues/test_issue377.py)

</details>



The `data-profiling` library includes a suite of standard dataset examples designed to showcase the library's analytical depth across various data types and scenarios. These examples serve as both functional tests and pedagogical tools for understanding how the profiling engine handles classification data, mixed types, time-series, and large-scale metadata definitions.

## Overview of Canonical Examples

The examples are located in the `examples/` directory. Each example typically demonstrates a specific feature set, such as `explorative` mode, custom column definitions, or handling highly correlated variables.

### Data Flow for Examples
The following diagram illustrates the standard flow used in these example scripts to transform raw external data into a `ProfileReport`.

**Example Execution Pipeline**
```mermaid
graph TD
    subgraph "External Data Space"
        URL["Remote URL (CSV/Parquet/DTA)"]
    end

    subgraph "Data Preparation (Natural Language Space)"
        Cache["cache_file() / cache_zipped_file()"]
        Read["pd.read_csv() / pd.read_parquet()"]
        Prep["Feature Engineering (Fake Vars/Types)"]
    end

    subgraph "Code Entity Space (src/data_profiling/)"
        PR["ProfileReport Class"]
        Config["Settings / Dataset Model"]
        ToHTML["to_file() / to_widgets()"]
    end

    URL -->|"Requests"| Cache
    Cache --> Read
    Read --> Prep
    Prep -->|"DataFrame"| PR
    Config -->|"config parameter"| PR
    PR --> ToHTML
```
Sources: [examples/meteorites/meteorites.py:7-40](), [examples/titanic/titanic.py:3-15](), [examples/census/census.py:7-62]()

---

## Titanic: Classification and Baseline Profiling
The Titanic dataset is the library's "Hello World" example. It demonstrates the standard univariate analysis for a mix of categorical (Sex, Embarked) and numeric (Age, Fare) variables commonly found in classification tasks.

*   **Implementation**: Uses `ProfileReport` with `explorative=True` to enable full statistical depth, including detailed quantile and descriptive statistics for numeric columns.
*   **Key Functions**: `ProfileReport(df, title="Titanic Dataset", explorative=True)` [examples/titanic/titanic.py:14-14]().
*   **Demonstration**: Basic data quality alerts such as missing values (Age) and high cardinality (Name).

Sources: [examples/titanic/titanic.py:1-16](), [examples/titanic/titanic.ipynb:80-110]()

---

## Meteorites: Mixed Types and Correlations
The NASA Meteorite Landings example is more complex, involving geographical data and artificial variables added to demonstrate specific library alerts.

*   **Mixed Types**: The script injects a `mixed` column containing both integers and strings to test the type inference engine [examples/meteorites/meteorites.py:28-29]().
*   **Constant Variables**: A `source` column is added with a single value ("NASA") to trigger the `CONSTANT` alert [examples/meteorites/meteorites.py:22-23]().
*   **Correlations**: A `reclat_city` column is derived from `reclat` with added noise to demonstrate the correlation detection system [examples/meteorites/meteorites.py:34-35]().
*   **Duplicates**: Explicitly adds duplicate rows to showcase the duplication detection logic [examples/meteorites/meteorites.py:37-40]().

**Meteorite Data Preparation Logic**
```mermaid
graph LR
    DF["Raw Meteorite DataFrame"]
    DF --> C["Add Constant: 'source'"]
    DF --> B["Add Boolean: np.random.choice"]
    DF --> M["Add Mixed: [1, 'A']"]
    DF --> Corr["Add Correlated: 'reclat' + noise"]
    DF --> Dup["pd.concat([df, head(10)])"]
    
    C & B & M & Corr & Dup --> Report["ProfileReport(df)"]
```
Sources: [examples/meteorites/meteorites.py:18-40](), [examples/meteorites/meteorites.ipynb:102-118]()

---

## Census: Metadata and Column Definitions
The Census (Adult Income) example focuses on the **Metadata Layer**. It demonstrates how to enrich a report with external business logic and descriptions.

*   **Dataset Metadata**: Uses the `Dataset` Pydantic model from `data_profiling.config` to define author, copyright, and dataset-level descriptions [examples/census/census.py:50-56]().
*   **Variable Descriptions**: Loads a JSON file (`census_column_definition.json`) and maps it to `profile.config.variables.descriptions` to provide tooltips for every column in the final HTML report [examples/census/census.py:46-57]().
*   **Configuration**: Demonstrates toggling UI elements like `show_variable_description` [examples/census/census.py:60-60]().

Sources: [examples/census/census.py:1-63]()

---

## USA Air Quality: Time-Series
The Air Quality example (often referred to in `tsmode` documentation) demonstrates the library's ability to handle temporal data.

*   **TimeSeries Type**: When `tsmode=True` is passed to the `ProfileReport`, the summarizer switches from standard numeric analysis to time-series analysis.
*   **Features**: Includes Autocorrelation (ACF) and Partial Autocorrelation (PACF) plots, seasonality detection, and gap analysis for missing time steps.
*   **Configuration**: Controlled via the `TimeseriesVars` settings group.

---

## Other Specialized Examples

| Example | Focus / Demonstration | Key Implementation Detail |
| :--- | :--- | :--- |
| **RDW (Vehicle Data)** | Large-scale Parquet profiling and Date handling. | Coerces multiple columns to datetime [examples/rdw/rdw.py:12-21](). Uses `minimal=True` for performance [examples/rdw/rdw.py:26-27](). |
| **Bank Marketing** | Zipped data and performance. | Uses `cache_zipped_file` to handle remote `.zip` archives [examples/bank_marketing_data/banking_data.py:11-14](). |
| **Stata Auto** | Non-CSV formats. | Demonstrates `pd.read_stata()` integration [examples/stata_auto/stata_auto.py:11-11](). |
| **Colors** | Simple categorical analysis. | Demonstrates profiling on datasets with no headers [examples/colors/colors.py:14-14](). |
| **NZA / Vektis** | Healthcare/Financial data patterns. | Demonstrates handling of large datasets with specific column formatting needs. |

Sources: [examples/rdw/rdw.py:1-35](), [examples/bank_marketing_data/banking_data.py:1-22](), [examples/stata_auto/stata_auto.py:1-15](), [examples/colors/colors.py:1-17]()

---

# Page: Feature-Specific Examples

# Feature-Specific Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chicago_employees/chicago_employees.py](examples/chicago_employees/chicago_employees.py)
- [examples/features/correlation_auto_example.py](examples/features/correlation_auto_example.py)
- [examples/features/images_cats_and_dogs.py](examples/features/images_cats_and_dogs.py)
- [examples/features/images_exif.py](examples/features/images_exif.py)
- [examples/features/mask_sensitive.py](examples/features/mask_sensitive.py)
- [examples/features/russian_vocabulary.py](examples/features/russian_vocabulary.py)
- [examples/features/spark_example.py](examples/features/spark_example.py)
- [examples/features/theme_flatly_demo.py](examples/features/theme_flatly_demo.py)
- [examples/features/urls.py](examples/features/urls.py)
- [tests/unit/test_custom_sample.py](tests/unit/test_custom_sample.py)
- [tests/unit/test_html_export.py](tests/unit/test_html_export.py)
- [tests/unit/test_interactions.py](tests/unit/test_interactions.py)

</details>



The `examples/features/` directory contains specialized scripts that demonstrate the library's granular capabilities beyond standard tabular profiling. These examples cover advanced configuration for correlations, image-specific analysis (EXIF and dimensions), sensitive data masking, URL detection, and multi-language text analysis.

## Correlation Configuration

The library provides several correlation methods, including a heuristic "Auto" mode designed for interpretability across mixed data types.

### Auto Correlation Logic
The "Auto" correlation mapping follows specific metrics based on variable types:
*   **Categorical-Categorical**: Cramer's V [0,1] [examples/features/correlation_auto_example.py:12]().
*   **Numerical-Categorical**: Cramer's V [0,1], calculated by discretizing the numerical column [examples/features/correlation_auto_example.py:13]().
*   **Numerical-Numerical**: Spearman's Rho [-1,1] [examples/features/correlation_auto_example.py:14]().

Users can adjust the granularity of the Numerical-Categorical association by modifying the number of bins used for discretization via `profile.config.correlations["auto"].n_bins` [examples/features/correlation_auto_example.py:33]().

### Correlation Backend Selection
The correlation system allows enabling or disabling specific algorithms (Pearson, Spearman, Kendall, Phi_k, Cramér's V) through the `Settings` object or the `ProfileReport` constructor [examples/features/spark_example.py:123-130]().

**Sources:** [examples/features/correlation_auto_example.py:9-33](), [examples/features/spark_example.py:108-110]()

---

## Image and File Profiling

The library includes specialized handlers for datasets containing file paths and images. These features are disabled by default due to computational costs but can be activated via configuration [examples/features/images_exif.py:42-43]().

### EXIF Data Extraction
When image profiling is active, the library can extract "hidden" EXIF information from supported image formats. This is demonstrated using the Kaggle Celebrity Faces dataset [examples/features/images_exif.py:15-53]().

### Image Dimensions and Visualizations
For large image datasets, the library provides scatter plots of image dimensions. If the number of samples exceeds a specific threshold, the report automatically switches to hexbin plots to maintain performance [examples/features/images_cats_and_dogs.py:47-49]().

| Feature | Configuration Path | Description |
| :--- | :--- | :--- |
| **Path Analysis** | `config.vars.path.active` | Enables analysis of file system paths [examples/features/images_cats_and_dogs.py:52](). |
| **File Analysis** | `config.vars.file.active` | Enables file-level metadata analysis [examples/features/images_cats_and_dogs.py:53](). |
| **Image Analysis** | `config.vars.image.active` | Enables image dimension and hash analysis [examples/features/images_cats_and_dogs.py:54](). |
| **EXIF Extraction** | `config.vars.image.exif` | Toggles extraction of EXIF metadata [examples/features/images_cats_and_dogs.py:57](). |

**Sources:** [examples/features/images_exif.py:26-53](), [examples/features/images_cats_and_dogs.py:47-57]()

---

## Sensitive Data and Custom Samples

To handle Privacy-enhancing requirements, the library supports masking real data samples and substituting them with mock data.

### Masking and Redaction
Setting `sensitive=True` in the `ProfileReport` constructor triggers a preset that restricts the display of raw data values [examples/features/mask_sensitive.py:40](). This is often combined with disabling interactions and correlations to prevent data leakage through secondary signals [examples/features/mask_sensitive.py:47]().

### Mock Data Injection
The `sample` parameter allows developers to provide a `pd.DataFrame` of synthetic or "safe" data that will be displayed in the report instead of the actual dataset samples [examples/features/mask_sensitive.py:41-45]().

**Data Flow: Custom Sample Injection**
The following diagram illustrates how custom mock data is passed into the report description.

Title: Custom Sample Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Mock Data" --> "Custom Sample Definition"
    end

    subgraph "Code Entity Space"
        "Custom Sample Definition" --> PR["ProfileReport(sample={...})"]
        PR --> GD["report.get_description()"]
        GD --> SML["BaseDescription.sample"]
        SML -->|"id: 'custom'"| HTML["report.to_html()"]
    end
```
**Sources:** [examples/features/mask_sensitive.py:14-48](), [tests/unit/test_custom_sample.py:30-51]()

---

## Text and URL Analysis

### Unicode and Vocabulary Analysis
The library can perform character and word-level analysis on non-English text, such as Russian vocabulary datasets. By enabling `words` and `characters` analysis in `CatVars`, the report generates frequency distributions and script analysis [examples/features/russian_vocabulary.py:15]().

### URL Detection
When a column is identified as containing URLs, the library can perform specialized analysis (e.g., scheme, domain, and path breakdown). This must be explicitly activated in the configuration [examples/features/urls.py:18]().

**Sources:** [examples/features/russian_vocabulary.py:12-17](), [examples/features/urls.py:15-19]()

---

## HTML Theme Customization

The report's visual appearance can be customized using Bootstrap-compatible themes and custom branding assets.

### Theme Selection
The library supports various themes (e.g., "Flatly", "United") which can be applied via the `html` configuration block [tests/unit/test_html_export.py:105]().

### Custom Branding
Users can inject custom logos via Base64 encoded strings within the `html["style"]["logo"]` configuration [examples/features/theme_flatly_demo.py:19-22]().

**Code Mapping: HTML Styling**
Title: Styling Configuration Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Visual Theme" --> "Brand Logo"
    end

    subgraph "Code Entity Space"
        "Visual Theme" --> THEME["Settings.html.style.theme"]
        "Brand Logo" --> LOGO["Settings.html.style.logo"]
        THEME --> PR["ProfileReport"]
        LOGO --> PR
        PR --> TF["ProfileReport.to_file()"]
    end
```

**Sources:** [examples/features/theme_flatly_demo.py:16-24](), [tests/unit/test_html_export.py:102-106]()

---

## Spark Backend Profiling

The Spark backend mirrors the pandas API but utilizes Spark's distributed execution for large datasets.

### Configuration Constraints
In Spark mode, certain features like `interactions` or specific correlation methods (e.g., Kendall) may be disabled to ensure performance or because they are not yet implemented for distributed execution [examples/features/spark_example.py:108-116]().

### Initialization
A `SparkSession` must be provided or available in the environment. The backend is automatically selected when a Spark DataFrame is passed to `ProfileReport` [examples/features/spark_example.py:16-21]().

**Sources:** [examples/features/spark_example.py:16-131]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [make.bat](make.bat)
- [pyproject.toml](pyproject.toml)
- [tests/backends/spark_backend/test_correlations_spark.py](tests/backends/spark_backend/test_correlations_spark.py)
- [tests/backends/spark_backend/test_descriptions_spark.py](tests/backends/spark_backend/test_descriptions_spark.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The `fg-data-profiling` test suite is designed to ensure the reliability of data summarization, type inference, and report rendering across multiple environments. The project follows a philosophy of rigorous regression testing for community-reported bugs and extensive coverage for both its core Pandas implementation and the distributed Spark backend.

### Test Infrastructure Overview

The testing framework is built on `pytest` and integrated into the development lifecycle via a `Makefile` and GitHub Actions workflows. The suite is categorized into unit tests, issue-specific regressions, and backend-specific validation.

#### Execution Commands
The `Makefile` and `make.bat` provide standardized entry points for running different segments of the test suite:

| Target | Command | Description |
| :--- | :--- | :--- |
| **Unit & Issues** | `make test` | Runs core unit tests and issue regression tests. [Makefile:6-11]() |
| **Spark Backend** | `make test_spark` | Runs tests specifically for the PySpark implementation. [Makefile:12-14]() |
| **Coverage** | `make test_cov` | Executes the suite with `pytest-cov` for coverage reporting. [Makefile:16-21]() |
| **Linting** | `make lint` | Runs `pre-commit` hooks (Black, Flake8, Mypy, etc.). [Makefile:49-50]() |

### System Mapping: Test Suite to Code Entities

The following diagram bridges the logical test categories to their physical locations and the core classes they exercise.

**Test Architecture and Entity Mapping**
```mermaid
graph TD
    subgraph "Test Categories"
        UT["Unit Tests"]
        IR["Issue Regressions"]
        SB["Spark Backend Tests"]
    end

    subgraph "Core Code Entities"
        PR["ProfileReport"]
        PS["ProfilingSummarizer"]
        PTS["ProfilingTypeSet"]
        S["Settings"]
    end

    UT -->|"tests/unit/"| PS
    UT -->|"tests/unit/"| PTS
    IR -->|"tests/issues/"| PR
    SB -->|"tests/backends/spark_backend/"| PS
    
    subgraph "Fixtures (conftest.py)"
        F_S["settings fixture"] --> S
        F_T["typeset fixture"] --> PTS
        F_Sum["summarizer fixture"] --> PS
    end
```
**Sources:** [tests/conftest.py:46-64](), [Makefile:6-14]()

### Global Fixtures and Configuration

The `tests/conftest.py` file defines the shared environment for the suite. It provides critical fixtures that instantiate core components with default or custom configurations, ensuring consistency across test modules.

*   **Settings and TypeSet**: Fixtures like `config()` and `typeset()` ensure that the `Settings` factory and `ProfilingTypeSet` are correctly initialized for each test. [tests/conftest.py:56-64]()
*   **Summarizer**: The `summarizer` and `summarizer_spark` fixtures provide pre-configured `ProfilingSummarizer` instances, with the latter specifically toggling the `use_spark` flag. [tests/conftest.py:46-54]()
*   **Spark Session**: For backend testing, `spark_session` handles the lifecycle of a local `SparkSession`, including setting permissive SQL configurations (e.g., `spark.sql.ansi.enabled=false`). [tests/conftest.py:109-129]()

### CI/CD Integration

Testing is automated via GitHub Actions, executing a matrix of Python versions (3.10 to 3.13) and OS environments.

**CI Workflow Entity Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions (tests.yml)"
        J_T["Job: Tests"]
        J_C["Job: Coverage"]
        J_S["Job: test_spark"]
    end

    subgraph "Environment Setup"
        E_P["Python 3.10-3.13"]
        E_J["Java 17 (Temurin)"]
        E_S["PySpark 3.5/4.0"]
    end

    J_T --> E_P
    J_S --> E_J
    J_S --> E_S
    J_C -->|"codecov"| Repo["Codecov Dashboard"]
```
**Sources:** [.github/workflows/tests.yml:14-182]()

---

### Sub-Pages

#### [Unit Tests](#8.1)
Covers the fundamental components of the library, including the `describe` pipeline, type inference logic in `ProfilingTypeSet`, and individual summary algorithms. For details, see [Unit Tests](#8.1).

#### [Issue Regression Tests](#8.2)
Documents the extensive collection of tests located in `tests/issues/`. These tests ensure that once a bug is fixed (e.g., issue 545 regarding correlation edge cases), it remains fixed in future releases. For details, see [Issue Regression Tests](#8.2).

#### [Spark Backend Tests](#8.3)
Focuses on the distributed computing implementation. This includes validating that `spark_pearson_compute` and `spark_spearman_compute` yield results consistent with the Pandas implementation. For details, see [Spark Backend Tests](#8.3).

---
**Sources:**
- [.github/workflows/tests.yml:14-182]()
- [Makefile:1-61]()
- [tests/conftest.py:1-130]()
- [tests/backends/spark_backend/test_correlations_spark.py:52-87]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/issues/test_issue147.py](tests/issues/test_issue147.py)
- [tests/issues/test_issue169.py](tests/issues/test_issue169.py)
- [tests/issues/test_issue397.py](tests/issues/test_issue397.py)
- [tests/issues/test_issue502.py](tests/issues/test_issue502.py)
- [tests/issues/test_issue664.py](tests/issues/test_issue664.py)
- [tests/issues/test_issue72.py](tests/issues/test_issue72.py)
- [tests/unit/test_console.py](tests/unit/test_console.py)
- [tests/unit/test_dataset_schema.py](tests/unit/test_dataset_schema.py)
- [tests/unit/test_describe.py](tests/unit/test_describe.py)
- [tests/unit/test_example.py](tests/unit/test_example.py)
- [tests/unit/test_ge_integration.py](tests/unit/test_ge_integration.py)
- [tests/unit/test_modular.py](tests/unit/test_modular.py)
- [tests/unit/test_pandas/test_correlations.py](tests/unit/test_pandas/test_correlations.py)
- [tests/unit/test_plot.py](tests/unit/test_plot.py)
- [tests/unit/test_renderable.py](tests/unit/test_renderable.py)
- [tests/unit/test_serialize.py](tests/unit/test_serialize.py)
- [tests/unit/test_time_series.py](tests/unit/test_time_series.py)
- [tests/unit/test_typeset_custom.py](tests/unit/test_typeset_custom.py)
- [tests/unit/test_typeset_default.py](tests/unit/test_typeset_default.py)
- [tests/unit/test_url.py](tests/unit/test_url.py)
- [tests/unit/test_utils.py](tests/unit/test_utils.py)

</details>



The `tests/unit/` directory contains the test suite designed to validate the individual components of the `data-profiling` library in isolation. These tests ensure that the core logic—ranging from type inference and statistical summarization to serialization and visualization—remains correct across updates. The suite utilizes `pytest` and leverages a factory pattern for `Settings` to test various configurations.

## Test Suite Structure and Execution

The unit tests are organized by functional area, with a specific sub-package `tests/unit/test_pandas/` dedicated to pandas-specific logic.

### Running the Suite
The suite is typically executed using the `Makefile` target:
```bash
make test
```
This command triggers `pytest` across the `tests/unit/` and `tests/issues/` directories. For local development, developers can run specific files (e.g., `pytest tests/unit/test_describe.py`) to isolate features under development.

### Key Fixtures and Configuration
Tests often rely on the `summarizer` and `typeset` fixtures to provide the necessary context for the `describe` pipeline [tests/unit/test_describe.py:47-49](). The `Settings` object is frequently instantiated within tests to verify behavior under different configuration states, such as `minimal=True` or custom thresholds [tests/unit/test_describe.py:49-50]().

## Pipeline Integration (test_describe.py)

`test_describe.py` validates the primary data transformation pipeline where a `pd.Series` or `pd.DataFrame` is converted into a statistical summary.

*   **1D Summarization**: The function `describe_1d` is tested against various edge cases, particularly focusing on uniqueness and handling of `NaN` values [tests/unit/test_describe.py:46-63]().
*   **Data Consistency**: Tests compare computed metrics (e.g., mean, variance, kurtosis, skewness) against hardcoded `expected_results` to prevent regression in statistical calculations [tests/unit/test_describe.py:178-239]().

### Describe Pipeline Data Flow
The following diagram illustrates how `test_describe.py` interacts with the core entities to validate the pipeline.

**Diagram: Describe Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Data (Series/DF)"]
        Expected["Expected Statistics"]
        Logic["Profiling Logic"]
    end

    subgraph "Code Entity Space"
        Data["pd.Series / pd.DataFrame"]
        S["Settings Class"]
        D1D["describe_1d()"]
        Summ["ProfilingSummarizer"]
        TS["ProfilingTypeSet"]
        Res["Result Dictionary"]
    end

    Input --> Data
    Expected --> Logic
    Data --> D1D
    S --> D1D
    Summ --> D1D
    TS --> D1D
    D1D --> Res
    Res -- "Assert Equals" --> Expected
```
Sources: [tests/unit/test_describe.py:9-11](), [tests/unit/test_describe.py:46-63]()

## Type Inference (test_typeset_default.py / test_typeset_custom.py)

Type inference validation ensures that the `ProfilingTypeSet` (built on the `visions` library) correctly maps data to internal types like `Numeric`, `Categorical`, `DateTime`, or `TimeSeries`.

*   **Default Typeset**: `test_typeset_default.py` uses a comprehensive mapping of `pd.Series` objects to their expected `ProfilingTypeSet` types [tests/unit/test_typeset_default.py:108-117](). It checks for inclusion in type sets (e.g., ensuring an integer series is recognized as `Numeric`) [tests/unit/test_typeset_default.py:120-145]().
*   **Edge Cases**: Validates complex types, including `url_nan_series`, `complex_series_float`, and various string-encoded numbers [tests/unit/test_typeset_default.py:23-77]().

Sources: [tests/unit/test_typeset_default.py:19-20](), [tests/unit/test_typeset_default.py:111-117]()

## Time-Series Analysis (test_time_series.py)

The `test_time_series.py` module focuses on the `tsmode=True` functionality.

*   **Identification**: Verifies that sequences (ascending, descending, or with noise) are correctly identified as `TimeSeries` in the final HTML report [tests/unit/test_time_series.py:51-57]().
*   **Autocorrelation and Seasonality**: Tests if the report correctly generates "Autocorrelation" tabs and identifies "Seasonal" warnings [tests/unit/test_time_series.py:59-71]().
*   **Sorting Logic**: Validates the `sortby` parameter, ensuring that the `profile.config.vars.timeseries.sortby` setting is correctly applied and that invalid columns raise a `KeyError` [tests/unit/test_time_series.py:73-94]().

Sources: [tests/unit/test_time_series.py:5-34](), [tests/unit/test_time_series.py:75-79]()

## Serialization and Caching (test_serialize.py)

`test_serialize.py` ensures that `ProfileReport` objects can be persisted and restored without data loss.

*   **Dump/Load**: Validates that a profile dumped to a `.pp` file and reloaded maintains the same `_description_set` and produces identical JSON output [tests/unit/test_serialize.py:40-66]().
*   **Integrity Checks**: The `loads()` method is tested to ensure it raises a `ValueError` if the user attempts to load a serialized report onto a mismatched DataFrame [tests/unit/test_serialize.py:85-90]().

Sources: [tests/unit/test_serialize.py:5-6](), [tests/unit/test_serialize.py:51-56]()

## Visualisation and Plotting (test_plot.py)

Tests in `test_plot.py` verify the low-level plotting functions used during report generation.

*   **Chart Types**: Validates `_plot_stacked_barh` and `_plot_pie_chart`, ensuring they return `matplotlib.axes.Axes` objects and correctly handle legend visibility [tests/unit/test_plot.py:47-77]().
*   **Heatmaps**: Checks `_create_timeseries_heatmap` and its data preparation helper `_prepare_heatmap_data` across various data types (integers, dates, floats) [tests/unit/test_plot.py:79-99]().

Sources: [tests/unit/test_plot.py:7-12](), [tests/unit/test_plot.py:80-82]()

## Utility and Integration Tests

| File | Purpose | Key Functions Tested |
| :--- | :--- | :--- |
| `test_utils.py` | Validates helper functions for DataFrame manipulation. | `read_pandas`, `expand_mixed`, `uncompressed_extension` [tests/unit/test_utils.py:7-12]() |
| `test_modular.py` | Tests the ability to toggle report sections (Correlations, Samples, etc.). | `get_description`, `to_html` with `correlations=None` [tests/unit/test_modular.py:40-75]() |
| `test_ge_integration.py`| Validates Great Expectations suite generation. | `to_expectation_suite` [tests/unit/test_ge_integration.py:27-40]() |
| `test_console.py` | Tests the CLI interface. | `console.main` with `--minimal` and `--explorative` flags [tests/unit/test_console.py:25-44]() |

### CLI and Controller Mapping
This diagram maps the CLI commands to the internal controller logic.

**Diagram: CLI to Controller Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User at Terminal"]
        Args["CLI Arguments"]
    end

    subgraph "Code Entity Space"
        Main["console.main()"]
        PR["ProfileReport"]
        Cfg["Settings"]
        HTML["to_html()"]
    end

    User -- "data-profiling --minimal" --> Args
    Args --> Main
    Main -- "instantiates" --> PR
    Main -- "applies minimal preset" --> Cfg
    PR -- "renders" --> HTML
```
Sources: [tests/unit/test_console.py:6-7](), [tests/unit/test_console.py:25-44]()

---

# Page: Issue Regression Tests

# Issue Regression Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/issues/data/sample_eda_df.pkl](tests/issues/data/sample_eda_df.pkl)
- [tests/issues/test_issue100.py](tests/issues/test_issue100.py)
- [tests/issues/test_issue120.py](tests/issues/test_issue120.py)
- [tests/issues/test_issue1631.py](tests/issues/test_issue1631.py)
- [tests/issues/test_issue200.py](tests/issues/test_issue200.py)
- [tests/issues/test_issue282.py](tests/issues/test_issue282.py)
- [tests/issues/test_issue353.py](tests/issues/test_issue353.py)
- [tests/issues/test_issue416.py](tests/issues/test_issue416.py)
- [tests/issues/test_issue51.py](tests/issues/test_issue51.py)
- [tests/issues/test_issue523.py](tests/issues/test_issue523.py)
- [tests/issues/test_issue537.py](tests/issues/test_issue537.py)
- [tests/issues/test_issue545.py](tests/issues/test_issue545.py)
- [tests/issues/test_issue915.py](tests/issues/test_issue915.py)
- [tests/issues/test_issue94.py](tests/issues/test_issue94.py)
- [tests/issues/test_issueXXX.py](tests/issues/test_issueXXX.py)
- [tests/unit/test_pandas/test_compat.py](tests/unit/test_pandas/test_compat.py)
- [tests/unit/test_report_options.py](tests/unit/test_report_options.py)

</details>



The `tests/issues/` directory is a critical component of the `data-profiling` quality assurance pipeline. It contains specialized tests designed to reproduce and verify fixes for specific bugs reported by the community. Unlike general unit tests, these focus on edge cases, specific data distributions, or environment-specific failures that occurred in real-world usage.

## Organization and Naming Conventions

The regression suite follows a strict naming convention to ensure traceability between the codebase and the GitHub issue tracker.

### File Naming
All regression tests are named using the pattern `test_issueNNN.py`, where `NNN` corresponds to the issue number on the project's GitHub repository. For example:
*   `test_issue51.py` addresses empty string handling in categorical variables [tests/issues/test_issue51.py:1-4]().
*   `test_issue94.py` addresses `ZeroDivisionError` during profiling [tests/issues/test_issue94.py:1-7]().

### The Template
A template file, `tests/issues/test_issueXXX.py`, is provided to help contributors create new regression tests. This ensures that new tests follow the standard structure, including proper imports and `ProfileReport` instantiation.

### Sample Data
While many tests generate data programmatically using `numpy` or `pandas`, some require specific complex DataFrames. These are stored in `tests/issues/data/`. A notable file is `sample_eda_df.pkl`, which is a pickled Pandas DataFrame used to verify fixes for complex schema interactions [tests/issues/test_issue545.py:19-21]().

**Sources:** [tests/issues/test_issue51.py:1-8](), [tests/issues/test_issue94.py:1-13](), [tests/issues/test_issue545.py:19-21](), [tests/issues/test_issueXXX.py:1-5]().

---

## Data Flow in Regression Tests

The typical regression test follows a "Load-Profile-Assert" flow. It often involves fetching remote data or loading local pickles that previously caused the library to crash or produce incorrect statistics.

### Regression Test Execution Flow
Title: Issue Regression Data Flow
```mermaid
graph TD
    subgraph "Input Source"
        A["Programmatic Data (np/pd)"]
        B["Local Pickle (sample_eda_df.pkl)"]
        C["Remote URL (requests/cache_file)"]
    end

    subgraph "Profiling Core"
        D["ProfileReport(df, **kwargs)"]
        E["describe_1d() / Summarizer"]
        F["to_html() / to_json()"]
    end

    subgraph "Verification"
        G["Assertion (HTML content)"]
        H["Assertion (Description values)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    E --> H
```
**Sources:** [tests/issues/test_issue51.py:11-25](), [tests/issues/test_issue416.py:11-33](), [tests/issues/test_issue537.py:14-27]().

---

## Notable Regression Highlights

The following table summarizes key historical regressions and the specific logic they verify:

| Issue | Focus Area | Description |
| :--- | :--- | :--- |
| **51** | Categorical Correlations | Ensures that empty strings (`''`) and identical constants do not crash Cramer's V calculations [tests/issues/test_issue51.py:48-88](). |
| **94** | CSV Parsing | Verifies that small categorical datasets don't trigger `ZeroDivisionError` [tests/issues/test_issue94.py:15-33](). |
| **120** | Summarizer Config | Validates that enabling character/word analysis for categories doesn't fail when `correlations=None` [tests/issues/test_issue120.py:17-26](). |
| **353** | HTML Rendering | Ensures full-width style configurations render correctly with mixed numeric/categorical types [tests/issues/test_issue353.py:11-23](). |
| **416** | Type Inference | Verifies correct detection of `Path`, `URL`, and `Categorical` types and their common prefixes [tests/issues/test_issue416.py:11-33](). |
| **523** | Nullable Integers | Ensures `pd.Int64Dtype` (containing `pd.NA`) is handled without errors [tests/issues/test_issue523.py:12-33](). |
| **537** | Multiprocessing | (Historical) Tested race conditions in parallel `describe_1d` operations [tests/issues/test_issue537.py:30-36](). |
| **545** | Compatibility | Validates report generation on specific Pandas versions (1.1.1+) using `sample_eda_df.pkl` [tests/issues/test_issue545.py:15-30](). |
| **915** | Large Integers | Ensures extreme value tabs (Minimum/Maximum) handle very large integer series [tests/issues/test_issue915.py:11-28](). |

**Sources:** [tests/issues/test_issue51.py](), [tests/issues/test_issue94.py](), [tests/issues/test_issue120.py](), [tests/issues/test_issue353.py](), [tests/issues/test_issue416.py](), [tests/issues/test_issue523.py](), [tests/issues/test_issue537.py](), [tests/issues/test_issue545.py](), [tests/issues/test_issue915.py]().

---

## Technical Implementation Details

### External Data Fetching
Some tests utilize `data_profiling.utils.cache.cache_file` or custom `requests` logic to pull datasets that triggered bugs. For instance, Issue 416 downloads a TSV to verify URL/Path detection [tests/issues/test_issue416.py:12-17](), while Issue 51 fetches a specific buggy pickle [tests/issues/test_issue51.py:13-16]().

### Multiprocessing Verification
Issue 537 provides a unique example of testing the `Summarizer` in a concurrent environment. It uses a `ThreadPoolExecutor` to map `describe_1d` across DataFrame columns, simulating the internal parallelization of the `ProfileReport` to catch race conditions [tests/issues/test_issue537.py:107-117]().

Title: Multiprocessing Regression Test Structure
```mermaid
sequenceDiagram
    participant T as test_multiprocessing_describe1d
    participant E as ThreadPoolExecutor
    participant M as mock_multiprocess_1d
    participant D as describe_1d (model.summary)

    T->>E: executor.map(process_func, args)
    loop Parallel Execution
        E->>M: column, series
        M->>D: config, series, summarizer, typeset
        D-->>M: dict (description)
        M-->>E: (column, dict)
    end
    E-->>T: list of results
```
**Sources:** [tests/issues/test_issue537.py:14-27](), [tests/issues/test_issue537.py:107-117]().

### Configuration Persistence
Regression tests often verify that specific `Settings` changes persist through the pipeline. In Issue 915, the `n_extreme_obs` setting is modified, followed by a call to `invalidate_cache()`, to ensure the subsequent `to_html()` call reflects the updated configuration [tests/issues/test_issue915.py:15-20]().

**Sources:** [tests/issues/test_issue915.py:15-20](), [tests/unit/test_report_options.py:147-159]().

---

# Page: Spark Backend Tests

# Spark Backend Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pyproject.toml](pyproject.toml)
- [tests/backends/spark_backend/test_correlations_spark.py](tests/backends/spark_backend/test_correlations_spark.py)
- [tests/backends/spark_backend/test_descriptions_spark.py](tests/backends/spark_backend/test_descriptions_spark.py)
- [tests/backends/spark_backend/test_duplicates.py](tests/backends/spark_backend/test_duplicates.py)
- [tests/backends/spark_backend/test_missing_spark.py](tests/backends/spark_backend/test_missing_spark.py)
- [tests/backends/spark_backend/test_sample_spark.py](tests/backends/spark_backend/test_sample_spark.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The Spark backend test suite ensures the reliability and correctness of the profiling pipeline when operating on distributed `pyspark.sql.DataFrame` objects. These tests validate that the Spark implementation of statistical computations, correlations, missing data visualizations, and data sampling matches the expected behavior of the core library.

## Infrastructure and Environment

Spark tests require a specific environment including Java (JDK 17) and PySpark. The CI environment is configured to run a matrix of Python and PySpark versions to ensure compatibility across legacy and current Spark releases.

### CI Environment Setup
The GitHub Actions workflow `test_spark` manages the environment preparation:
*   **Java Setup:** Installs Temurin Java 17 `[.github/workflows/tests.yml:144-148]()`.
*   **Environment Variables:** Configures `PYSPARK_PYTHON` and `PYSPARK_DRIVER_PYTHON` to the current virtual environment's python executable `[.github/workflows/tests.yml:170-171]()`.
*   **Networking:** Sets `SPARK_LOCAL_IP` to `127.0.0.1` and defines a temporary directory for Spark metadata `[.github/workflows/tests.yml:172-174]()`.

### SparkSession Fixture
The `tests/conftest.py` file provides the global fixtures used by all Spark tests. It manages the lifecycle of the `SparkContext` and `SparkSession` to prevent resource leaks between test runs.

*   **`spark_context`**: Initializes a `SparkConf` with `local[*]` master and specific port mappings (4040, 4041) `[tests/conftest.py:77-101]()`.
*   **`spark_session`**: Creates a session with `spark.sql.ansi.enabled` set to `false` to ensure permissive casting behavior during profiling `[tests/conftest.py:110-124]()`.

**Sources:** `[.github/workflows/tests.yml:124-181]()`, `[tests/conftest.py:76-130]()`.

## Code Entity Mapping

The following diagram bridges the Natural Language concepts of the Spark testing suite to the specific Code Entities (functions and fixtures) that implement them.

### Spark Testing Logic Flow
"This diagram illustrates how Spark fixtures are injected into test functions and how those functions interact with the Spark-specific model implementations."

```mermaid
graph TD
    subgraph "Fixtures (conftest.py)"
        SC["spark_context (session)"]
        SS["spark_session (session)"]
        SUMM["summarizer_spark (function)"]
    end

    subgraph "Test Modules"
        T_DESC["test_descriptions_spark.py"]
        T_CORR["test_correlations_spark.py"]
        T_SAMP["test_sample_spark.py"]
        T_DUP["test_duplicates.py"]
    end

    subgraph "Spark Backend Implementation"
        M_DESC["describe()"]
        M_CORR["spark_pearson_compute()"]
        M_SAMP["get_sample_spark()"]
        M_DUP["get_duplicates_spark()"]
    end

    SS --> T_DESC
    SS --> T_CORR
    SS --> T_SAMP
    SS --> T_DUP
    
    T_DESC -- "calls" --> M_DESC
    T_CORR -- "calls" --> M_CORR
    T_SAMP -- "calls" --> M_SAMP
    T_DUP -- "calls" --> M_DUP
```
**Sources:** `[tests/conftest.py:52-54]()`, `[tests/backends/spark_backend/test_correlations_spark.py:11-16]()`, `[tests/backends/spark_backend/test_sample_spark.py:6]()`.

## Test Modules and Implementation

### Statistical Descriptions
The module `test_descriptions_spark.py` validates the full `describe` pipeline for Spark. It uses a comprehensive dataset (`describe_data`) containing:
*   Numeric types with `NaN` and negative values.
*   Categorical data with HTML tags and Unicode.
*   Boolean types (with and without `NaN`).
*   Date and Time types (`datetime.date` and `pd.NaT`).
*   Complex types (Lists and Dicts).

The tests compare the output of the Spark-based `describe` function against a dictionary of expected results `[tests/backends/spark_backend/test_descriptions_spark.py:15-110]()`.

### Correlations
`test_correlations_spark.py` ensures that Spark's distributed correlation calculations match Pandas' results.

| Function | Validation Logic |
| :--- | :--- |
| `test_spearman_spark` | Compares `spark_spearman_compute` results with `pandas_spearman_compute` using `pd.testing.assert_frame_equal` `[tests/backends/spark_backend/test_correlations_spark.py:52-63]()`. |
| `test_pearson_spark` | Compares `spark_pearson_compute` results with `pandas_pearson_compute` `[tests/backends/spark_backend/test_correlations_spark.py:66-77]()`. |
| `test_kendall_spark` | Asserts that a `NotImplementedError` is raised, as Kendall is currently unsupported in the Spark backend `[tests/backends/spark_backend/test_correlations_spark.py:80-87]()`. |

### Sampling and Duplicates
*   **Sampling:** `test_sample_spark.py` validates `get_sample_spark`. It tests the ability to retrieve a specific number of "head" rows and handles empty DataFrames by asserting that the returned sample list is empty `[tests/backends/spark_backend/test_sample_spark.py:40-68]()`.
*   **Duplicates:** `test_duplicates.py` validates `get_duplicates_spark`. It checks both the case where duplicate detection is disabled via config and the case where it identifies duplicate rows and counts them correctly using a custom key `[tests/backends/spark_backend/test_duplicates.py:20-40]()`.

### Missing Data Visualizations
The `test_spark_missing_bar` function in `test_missing_spark.py` triggers the `missing_bar` generation for a Spark DataFrame. It verifies that the backend can generate an SVG string representation of the missing data distribution `[tests/backends/spark_backend/test_missing_spark.py:24-29]()`.

**Sources:** `[tests/backends/spark_backend/test_descriptions_spark.py:1-110]()`, `[tests/backends/spark_backend/test_correlations_spark.py:1-87]()`, `[tests/backends/spark_backend/test_sample_spark.py:1-68]()`, `[tests/backends/spark_backend/test_duplicates.py:1-40]()`.

## Execution and Command Line

Developers can run the Spark backend tests locally using the provided `Makefile`.

### Data Flow: Test Execution
"This diagram shows the relationship between the developer command, the Makefile target, and the underlying pytest execution."

```mermaid
graph LR
    DEV["Developer"] -- "make test_spark" --> MK["Makefile"]
    MK -- "pytest tests/backends/spark_backend/" --> PT["pytest"]
    PT -- "loads" --> CF["tests/conftest.py"]
    CF -- "provides" --> SS["spark_session"]
    PT -- "executes" --> TM["Spark Test Modules"]
```

**Key Commands:**
*   **Install Spark dependencies:** `pip install ".[spark]"` or `pip install "pyspark>=4.0" "pyarrow>=4.0.0"` `[pyproject.toml:111-117]()`.
*   **Run Spark tests:** `make test_spark` `[.github/workflows/tests.yml:180]()`.

**Sources:** `[pyproject.toml:111-117]()`, `[.github/workflows/tests.yml:176-181]()`.

---

# Page: CI/CD and Developer Tooling

# CI/CD and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull-request.yml](.github/workflows/pull-request.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [make.bat](make.bat)

</details>



This section provides an overview of the development infrastructure used to maintain the `data-profiling` library. It covers the automated workflows, local development utilities, and release processes that ensure code quality across both pandas and Spark backends.

The infrastructure is designed to enforce strict linting, comprehensive testing across multiple Python and dependency versions, and automated documentation deployment.

## GitHub Actions Workflows

The project utilizes GitHub Actions for continuous integration and delivery. These workflows are triggered by pull requests, pushes to core branches (`master`, `develop`), and release events.

### CI/CD Pipeline Overview

The following diagram maps the relationship between GitHub events and the specific workflow files that handle them.

**Workflow Execution Map**
```mermaid
graph TD
    subgraph "GitHub Events"
        PR["Pull Request"]
        PUSH_M["Push to master/develop"]
        REL["Release Created"]
    end

    subgraph "Workflows (.github/workflows/)"
        PR_W["pull-request.yml"]
        TEST_W["tests.yml"]
        REL_W["release.yml"]
        DOC_W["docs.yaml"]
    end

    PR --> PR_W
    PR --> TEST_W
    PUSH_M --> TEST_W
    PUSH_M --> DOC_W
    REL --> REL_W

    PR_W --> LINT["make lint (pre-commit)"]
    PR_W --> VDOCS["mkdocs build"]
    TEST_W --> UNIT["make test (pytest)"]
    TEST_W --> SPARK["make test_spark"]
    REL_W --> PUB["publish-pypi"]
```

Key workflow responsibilities include:
*   **Quality Gates**: `pull-request.yml` executes `commitlint` for message standards and `make lint` to enforce formatting via pre-commit hooks [.github/workflows/pull-request.yml:13-70]().
*   **Test Matrix**: `tests.yml` runs unit tests across Python versions 3.10 through 3.13, ensuring compatibility with varying versions of `pandas` and `numpy` [.github/workflows/tests.yml:14-22]().
*   **Spark Validation**: A dedicated `test_spark` job validates the PySpark backend using Java 17 and Spark versions 3.5 and 4.0 [.github/workflows/tests.yml:124-149]().
*   **Automated Releases**: `release.yml` automates the building of distribution wheels and source distributions, uploading them as GitHub assets and publishing to PyPI [.github/workflows/release.yml:13-89]().

For details, see [GitHub Actions Workflows](#9.1).

**Sources:** [.github/workflows/pull-request.yml:1-118](), [.github/workflows/tests.yml:1-182](), [.github/workflows/release.yml:1-89]().

## Local Development Setup

Local development is standardized through a `Makefile` (and `make.bat` for Windows users) to ensure parity between developer environments and CI.

### Tooling and Environment

The development environment relies on `pre-commit` to run a suite of hooks before code is committed. This includes:
*   **Formatting**: `black` and `isort` for Python files [.pre-commit-config.yaml:9-32](), and `nbQA` for Jupyter Notebooks [.pre-commit-config.yaml:14-21]().
*   **Linting**: `flake8` with several plugins (comprehensions, simplify, etc.) [.pre-commit-config.yaml:39-50]() and `mypy` for static type checking [.pre-commit-config.yaml:70-78]().
*   **Security & Best Practices**: `tryceratops` for exception handling linting [.pre-commit-config.yaml:79-83]() and `nbstripout` to keep notebooks clean [.pre-commit-config.yaml:84-87]().

### Common Commands

Developers interact with the codebase primarily through `make` targets:

| Target | Description | Code Reference |
| :--- | :--- | :--- |
| `make install` | Installs the package in editable mode with notebook dependencies. | [Makefile:31-32]() |
| `make lint` | Runs all `pre-commit` hooks against the entire repository. | [Makefile:49-50]() |
| `make test` | Runs unit tests, issue regressions, and notebook validation. | [Makefile:6-10]() |
| `make test_spark` | Executes tests specifically for the PySpark backend. | [Makefile:12-14]() |
| `make docs` | Builds the project documentation using `mkdocs`. | [Makefile:3-4]() |

**Development Tooling Architecture**
```mermaid
graph LR
    subgraph "Developer Environment"
        CODE["Source Code"]
        PRE["pre-commit hooks"]
        MAKE["Makefile / make.bat"]
    end

    subgraph "Code Quality Tools"
        BLACK["black / isort"]
        FLAKE["flake8"]
        MYPY["mypy"]
        PYTEST["pytest"]
    end

    CODE --> PRE
    PRE --> BLACK
    PRE --> FLAKE
    PRE --> MYPY
    
    MAKE --> |"make lint"| PRE
    MAKE --> |"make test"| PYTEST
    MAKE --> |"make install"| PIP["pip install -e ."]
```

For details, see [Local Development Setup](#9.2).

**Sources:** [Makefile:1-61](), [make.bat:1-61](), [.pre-commit-config.yaml:1-88]().

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/merge-dev.yml](.github/workflows/merge-dev.yml)
- [.github/workflows/merge-master.yml](.github/workflows/merge-master.yml)
- [.github/workflows/pull-request.yml](.github/workflows/pull-request.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)

</details>



The `data-profiling` repository utilizes seven distinct GitHub Actions workflows to automate code quality checks, multi-environment testing (including Spark), documentation publishing, and semantic versioning for releases. These workflows ensure that the project maintains high standards across its diverse set of backends and output formats.

## Pull Request and Quality Assurance

The `pull-request.yml` workflow is the primary gatekeeper for contributions. It enforces commit message standards, code formatting, and documentation validity.

### Implementation Details
*   **Commit Linting**: Uses `wagoid/commitlint-github-action@v6` to ensure all commit messages follow the Conventional Commits specification `[.github/workflows/pull-request.yml:13-22]()`.
*   **Source Linting**: Executes `make lint` which triggers the project's pre-commit hooks (Black, Isort, Flake8, etc.) `[.github/workflows/pull-request.yml:68-69]()`. If changes are detected, the workflow automatically commits the formatting fixes back to the PR branch using `ad-m/github-push-action@v0.8.0` `[.github/workflows/pull-request.yml:71-88]()`.
*   **Documentation Validation**: Installs `[docs]` extras and runs `mkdocs build` to ensure that any changes to the documentation or examples do not break the site build `[.github/workflows/pull-request.yml:89-118]()`.

**Workflow Logic: PR Validation**
```mermaid
graph TD
    PR["Pull Request Event"] --> CL["Lint Commit Message"]
    PR --> LS["Lint Source Code"]
    PR --> VD["Validate Docs"]
    
    subgraph "Linting Process"
    LS --> ML["make lint"]
    ML --> CHK{Changes?}
    CHK -- "Yes" --> AC["Auto-commit & Push"]
    CHK -- "No" --> Done[Done]
    end
    
    subgraph "Docs Process"
    VD --> MK["mkdocs build"]
    end
```
Sources: `[.github/workflows/pull-request.yml:1-118]()`

## Multi-Software Test Suite

The `tests.yml` workflow handles the execution of the test suite across a matrix of environments. It covers standard pandas-based profiling, coverage reporting, and dedicated Spark backend testing.

### Test Matrix and Coverage
The `test` job runs on a matrix of Python versions (3.10 to 3.13) `[.github/workflows/tests.yml:19-19]()`. It explicitly installs `pandas>1.1` and `numpy>=1.21` to ensure compatibility with core dependencies `[.github/workflows/tests.yml:20-21]()`. 

A separate `coverage` job runs on Python 3.13 to generate reports via `make test_cov`, which are then uploaded to Codecov `[.github/workflows/tests.yml:62-123]()`.

### Spark Backend Testing
The `test_spark` job validates the PySpark integration. It requires a specific environment setup:
*   **Java Setup**: Installs Java 17 (Temurin) as required by Spark `[.github/workflows/tests.yml:144-149]()`.
*   **Spark Matrix**: Tests against both Spark 3.5.x and 4.0.x lines `[.github/workflows/tests.yml:127-137]()`.
*   **Environment Binding**: Configures `PYSPARK_PYTHON` and `PYSPARK_DRIVER_PYTHON` to the current runner's Python path and sets `SPARK_LOCAL_IP=127.0.0.1` for local execution `[.github/workflows/tests.yml:170-173]()`.

**Data Flow: Test Execution**
```mermaid
graph LR
    subgraph "CI Environment"
    V["Python 3.10-3.13"]
    J["Java 17"]
    end

    subgraph "Test Execution"
    T1["make test"]
    T2["make test_cov"]
    T3["make test_spark"]
    end

    V --> T1
    V --> T2
    V & J --> T3
    
    T2 --> CC["Codecov Upload"]
```
Sources: `[.github/workflows/tests.yml:1-182]()`

## Release and Versioning Automation

The project uses a sophisticated versioning strategy involving semantic release on `master` and pre-release tags on `develop`.

### Release Orchestration
1.  **Merge into Develop**: When code hits the `develop` branch, `merge-dev.yml` calculates a `.pre` tag based on the latest release tag and the number of existing pre-releases for that version `[.github/workflows/merge-dev.yml:29-47]()`.
2.  **Merge into Master**: When code hits `master`, `merge-master.yml` uses `cycjimmy/semantic-release-action@v3` in dry-run mode to determine the next semantic version `[.github/workflows/merge-master.yml:31-35]()`. It creates a `.rc` (Release Candidate) tag and generates a draft release on GitHub with automated release notes `[.github/workflows/merge-master.yml:46-84]()`.
3.  **Final Release**: The `release.yml` workflow is triggered when a GitHub Release is published `[.github/workflows/release.yml:4-7]()`.

### Package Distribution
The `release.yml` workflow performs three critical tasks:
*   **package**: Builds the distribution files (sdist and wheel) using `make package` `[.github/workflows/release.yml:13-55]()`.
*   **upload-assets**: Attaches the built `.whl` and `.tar.gz` files to the GitHub Release `[.github/workflows/release.yml:56-73]()`.
*   **publish-pypi**: Uploads the packages to PyPI using Trusted Publishing (OIDC) `[.github/workflows/release.yml:74-89]()`.

**System Interaction: Versioning to Distribution**
```mermaid
sequenceDiagram
    participant D as develop branch
    participant M as master branch
    participant G as GitHub Release
    participant P as PyPI

    D->>D: merge-dev.yml (Create .pre tag)
    M->>M: merge-master.yml (Create .rc tag & Draft)
    G->>G: User publishes Draft
    G->>P: release.yml (Build & Publish)
```
Sources: `[.github/workflows/merge-dev.yml:1-62]()`, `[.github/workflows/merge-master.yml:1-84]()`, `[.github/workflows/release.yml:1-89]()`

## Documentation and Triage

### Documentation Publishing
The `docs.yaml` workflow automates the deployment of the MkDocs site. It extracts the major/minor version from the latest git tag `[.github/workflows/docs.yaml:33-44]()` and passes it to `make publish-docs` `[.github/workflows/docs.yaml:82]()`. This ensures the documentation version matches the library version. It triggers on changes to `docs/`, `examples/`, or `mkdocs.yml` `[.github/workflows/docs.yaml:7-12]()`.

### Issue Triage
The `triage.yml` workflow provides basic community management by automatically applying the `needs-triage` label to any newly opened or reopened issues `[.github/workflows/triage.yml:1-25]()`.

Sources: `[.github/workflows/docs.yaml:1-83]()`, `[.github/workflows/triage.yml:1-25]()`

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/semantic.yml](.github/semantic.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.releaserc.json](.releaserc.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [commitlint.config.cjs](commitlint.config.cjs)
- [install.bat](install.bat)
- [make.bat](make.bat)
- [renovate.json](renovate.json)

</details>



This page provides technical details for setting up and maintaining a local development environment for the `data-profiling` codebase. It covers the automated tooling, quality enforcement hooks, and environment configurations used by the community.

## Environment Orchestration

The project uses a `Makefile` (and `make.bat` for Windows) to standardize common development tasks. These scripts act as the primary entry point for installing dependencies, running tests, and generating documentation.

### Makefile Targets and Workflow

The `Makefile` defines several high-level targets that orchestrate the development lifecycle:

| Target | Description | Implementation |
| :--- | :--- | :--- |
| `make install` | Installs the package in editable mode with notebook support. | `pip install -e ".[notebook]"` [Makefile:31-32]() |
| `make lint` | Executes all configured pre-commit hooks against all files. | `pre-commit run --all-files` [Makefile:49-50]() |
| `make test` | Runs unit tests, issue regression tests, and notebook validation. | `pytest tests/unit/`, `tests/issues/`, and `--nbval tests/notebooks/` [Makefile:6-10]() |
| `make test_spark` | Runs the Spark backend specific test suite. | `pytest tests/backends/spark_backend/` [Makefile:12-15]() |
| `make docs` | Builds the project documentation using MkDocs. | `mkdocs build` [Makefile:3-4]() |
| `make package` | Cleans build artifacts and generates source/wheel distributions. | `python setup.py sdist bdist_wheel` [Makefile:25-30]() |

### Windows Support
For Windows environments, `make.bat` provides parity for core commands like `install`, `test`, `lint`, and `docs` [make.bat:4-57](). A simplified `install.bat` is also available for quick environment bootstrap using `requirements.txt` [install.bat:1-4]().

**Sources:**
- [Makefile:1-61]()
- [make.bat:1-61]()
- [install.bat:1-4]()

---

## Code Quality and Pre-commit Hooks

The project enforces strict code quality standards via `.pre-commit-config.yaml`. These hooks are executed automatically on commit or can be run manually via `make lint`.

### Hook Pipeline Logic

The following diagram illustrates the flow of a code change through the pre-commit validation layer:

**Title: Pre-commit Validation Pipeline**
```mermaid
graph TD
    "Git_Commit"["Git Commit Action"] --> "Commitizen"["Commitizen (commit-msg)"]
    "Commitizen" --> "Black"["Black (Formatting)"]
    "Black" --> "isort"["isort (Import Sorting)"]
    "isort" --> "Flake8"["Flake8 (Linting)"]
    "Flake8" --> "Mypy"["Mypy (Static Typing)"]
    "Mypy" --> "nbQA"["nbQA (Notebook Quality)"]
    "nbQA" --> "nbstripout"["nbstripout (Clean Notebooks)"]
    "nbstripout" --> "Tryceratops"["Tryceratops (Exception Handling)"]

    subgraph "Notebook_Processing"["Notebook Processing"]
        "nbQA" -- "nbqa-black" --> "nbQA"
        "nbQA" -- "nbqa-isort" --> "nbQA"
    end

    subgraph "Linting_Rules"["Linting Rules"]
        "Flake8" -- "flake8-annotations" --> "Flake8"
        "Flake8" -- "flake8-print" --> "Flake8"
    end
```

### Key Tool Configurations
- **Formatting**: `black` is used for Python files [ .pre-commit-config.yaml:9-13](), while `blacken-docs` ensures code snippets within documentation are also formatted [.pre-commit-config.yaml:66-69]().
- **Static Analysis**: `mypy` performs type checking with additional stubs for `requests`, `PyYAML`, and `setuptools` [.pre-commit-config.yaml:70-78]().
- **Jupyter Notebooks**: `nbQA` runs `black` and `isort` on notebook cells [.pre-commit-config.yaml:14-21](), while `nbstripout` ensures no output data is committed to the repository [.pre-commit-config.yaml:84-87]().
- **Exception Safety**: `tryceratops` is utilized to prevent common exception handling anti-patterns [.pre-commit-config.yaml:79-83]().
- **Commit Standards**: `commitizen` enforces the Conventional Commits specification during the `commit-msg` stage [.pre-commit-config.yaml:4-8]().

**Sources:**
- [.pre-commit-config.yaml:1-93]()
- [commitlint.config.cjs:1-9]()

---

## Containerized Development (Devcontainer)

To ensure environment parity across different operating systems, the project includes a VS Code Devcontainer configuration.

### Devcontainer Architecture

**Title: Devcontainer Environment Mapping**
```mermaid
graph LR
    subgraph "Host_OS"["Host OS"]
        "VSCode"["VS Code Editor"]
        "Docker_Engine"["Docker Engine"]
    end

    subgraph "Dev_Container"["Dev Container (3.10-bullseye)"]
        "Python_Interpreter"["/usr/local/bin/python"]
        "Pip_Packages"["requirements-dev.txt"]
        "Extensions"["Pylance / Jupyter / Docker"]
    end

    "VSCode" --> "Docker_Engine"
    "Docker_Engine" --> "Dev_Container"
    "Dev_Container" -- "postCreateCommand" --> "Pip_Packages"
```

The container is based on `mcr.microsoft.com/vscode/devcontainers/python:0-3.10-bullseye` [.devcontainer/Dockerfile:1-2](). Upon creation, it automatically installs all dependency tiers:
1. Core requirements (`requirements.txt`)
2. Development tools (`requirements-dev.txt`)
3. Testing framework (`requirements-test.txt`) [.devcontainer/devcontainer.json:46]()

**Sources:**
- [.devcontainer/devcontainer.json:1-54]()
- [.devcontainer/Dockerfile:1-6]()

---

## Contribution Guidelines

The `CONTRIBUTING.md` file defines the thematic areas where the community encourages involvement and the protocol for submitting changes.

### Contribution Themes
- **Exploratory Data Analysis**: Extending support for GPS, text encoding, and time-series [CONTRIBUTING.md:11-20]().
- **Performance**: Optimizing for big data using multiprocessing or alternative formats like Parquet [CONTRIBUTING.md:22-33]().
- **UX/Presentation**: Improving `ipywidgets` interactivity and supporting non-HTML formats like PDF [CONTRIBUTING.md:35-49]().

### Submission Process
1. **Bug Reporting**: Search existing issues before opening a new one using provided templates [CONTRIBUTING.md:68-74]().
2. **Pull Requests**: Must include a clear description of the problem/solution and reference the relevant issue number [CONTRIBUTING.md:75-81]().
3. **Versioning**: The project uses Semantic Versioning managed via `semantic-release` [.releaserc.json:1-12]() and `renovate` for dependency management [renovate.json:1-20]().

**Sources:**
- [CONTRIBUTING.md:1-103]()
- [.releaserc.json:1-12]()
- [renovate.json:1-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull-request.yml](.github/workflows/pull-request.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/features/big_data.md](docs/features/big_data.md)
- [docs/features/sensitive_data.md](docs/features/sensitive_data.md)
- [make.bat](make.bat)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/ydata_profiling/__init__.py](src/ydata_profiling/__init__.py)
- [tests/backends/spark_backend/test_correlations_spark.py](tests/backends/spark_backend/test_correlations_spark.py)
- [tests/backends/spark_backend/test_descriptions_spark.py](tests/backends/spark_backend/test_descriptions_spark.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/issues/test_issue147.py](tests/issues/test_issue147.py)
- [tests/issues/test_issue169.py](tests/issues/test_issue169.py)
- [tests/unit/test_console.py](tests/unit/test_console.py)
- [tests/unit/test_dataset_schema.py](tests/unit/test_dataset_schema.py)
- [tests/unit/test_describe.py](tests/unit/test_describe.py)
- [tests/unit/test_example.py](tests/unit/test_example.py)
- [tests/unit/test_modular.py](tests/unit/test_modular.py)
- [tests/unit/test_time_series.py](tests/unit/test_time_series.py)
- [tests/unit/test_url.py](tests/unit/test_url.py)

</details>



This page provides definitions for the core terminology, domain concepts, and architectural components of the `fg-data-profiling` codebase. It serves as a technical reference for engineers to understand how natural language concepts map to specific code entities.

## Core Concepts

### ProfileReport
The primary entry point for users. It is a class that encapsulates the data, the configuration, and the generated results. It manages the lifecycle of a report from data ingestion to rendering.

*   **Implementation**: Defined in `ProfileReport` [src/data_profiling/profile_report.py:13]().
*   **Data Flow**: It takes a pandas or Spark DataFrame, triggers the `describe` pipeline, and stores the result in a `BaseDescription`.
*   **Key Methods**: `to_file()`, `to_html()`, `to_json()`, and `to_widgets()` [README.md:110]().

### BaseDescription
A dictionary-like structure (often wrapped in a Pydantic model or dataclass) that contains all the raw statistical metadata calculated during the "Describe" phase. It is backend-agnostic.

*   **Implementation**: Referenced as the return type of `get_description()` [tests/unit/test_example.py:49]().
*   **Role**: Serves as the intermediate representation between the statistical engine and the rendering engine.

### Settings / Config
The centralized configuration system based on Pydantic. It controls everything from which correlations to calculate to the appearance of the HTML report.

*   **Implementation**: `Settings` class [src/data_profiling/config.py:8]().
*   **Usage**: Injected into almost every major component, including the summarizer and typeset [tests/unit/test_describe.py:49-52]().

---

## The Analysis Pipeline

The transformation of data follows a specific flow: **DataFrame → Type Inference → Summarization → Presentation Tree → Output**.

### Mapping: Natural Language to Code Entities

The following diagram illustrates how high-level profiling steps map to specific classes and functions in the codebase.

**Pipeline Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Data"]
        B["Data Type Detection"]
        C["Statistical Analysis"]
        D["Report Generation"]
    end

    subgraph "Code Entity Space"
        A1["pd.DataFrame / pyspark.sql.DataFrame"]
        B1["ProfilingTypeSet"]
        C1["ProfilingSummarizer"]
        C2["describe_1d()"]
        D1["ProfileReport"]
        D2["to_html() / to_json()"]
    end

    A --> A1
    B --> B1
    C --> C1
    C --> C2
    D --> D1
    D --> D2

    A1 -.-> D1
    B1 -.-> C1
    C1 -.-> D1
```
**Sources**: [src/data_profiling/profile_report.py:13](), [tests/unit/test_describe.py:9-11](), [tests/conftest.py:47-64]()

---

## Domain Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **TypeSet** | A collection of logic (based on the `visions` library) used to infer the semantic type of a column (e.g., URL, Path, Image). | `ProfilingTypeSet` [src/data_profiling/model/typeset.py:11]() |
| **Summarizer** | The engine that dispatches statistical calculations based on the inferred type of a variable. | `ProfilingSummarizer` [src/data_profiling/model/summarizer.py:16]() |
| **Describe 1D** | The process of calculating univariate statistics for a single column. | `describe_1d` [src/data_profiling/model/summary.py:10]() |
| **Alerts** | Automatic warnings generated when data quality issues are detected (e.g., high cardinality, skewness, constant values). | `README.md:115]() |
| **TSMode** | Time-series mode; a configuration toggle that enables temporal analysis like ACF/PACF plots. | `tsmode=True` [tests/unit/test_time_series.py:33]() |
| **Compare** | A feature that merges two or more `ProfileReport` objects to show side-by-side differences. | `compare` [src/data_profiling/compare_reports.py:11]() |

---

## Backend & Infrastructure

### Spark Backend
The system allows profiling of large datasets using PySpark. It mirrors the pandas logic but uses Spark SQL functions for distributed computation.

*   **Implementation**: Located in `src/data_profiling/model/spark/` [src/ydata_profiling/__init__.py:21]().
*   **Context**: Requires a `SparkSession` which is often configured with permissive casts for profiling [tests/conftest.py:122]().

### Rendering Layer
The rendering layer converts the `BaseDescription` into a visual format using Jinja2 templates for HTML or ipywidgets for Jupyter.

**Presentation Flow Diagram**
```mermaid
graph LR
    subgraph "Logic Layer"
        DESC["BaseDescription (Dict)"]
    end

    subgraph "Presentation Layer"
        direction TB
        ROOT["Root Presentation Object"]
        COMP["Containers / Variables"]
        JINJA["Jinja2 Templates"]
    end

    subgraph "Output Formats"
        HTML["to_html()"]
        WIDGET["to_widgets()"]
        JSON["to_json()"]
    end

    DESC --> ROOT
    ROOT --> COMP
    COMP --> JINJA
    JINJA --> HTML
    ROOT --> WIDGET
    DESC --> JSON
```
**Sources**: [src/data_profiling/profile_report.py:110](), [README.md:110]()

---

## Developer Tooling Terms

*   **Pre-commit**: A suite of hooks (Black, Isort, Flake8, Mypy) that run before every commit to ensure code quality. [ .pre-commit-config.yaml:3-88]()
*   **Makefile**: The standard interface for developer tasks like `make install`, `make test`, and `make lint`. [Makefile:1-61]()
*   **Issue Regression Tests**: Tests located in `tests/issues/` designed to prevent the reappearance of previously fixed bugs. [Makefile:8]()
*   **Commitizen**: A tool used to enforce conventional commit messages, facilitating automated versioning. [.pre-commit-config.yaml:4-8]()

**Sources**: [Makefile:1-61](), [.pre-commit-config.yaml:1-93](), [pyproject.toml:138-140]()