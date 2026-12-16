<!-- source: DeepWiki mcp.deepwiki.com · repo Data-Centric-AI-Community/fg-data-profiling · page 10 Glossary · fetched 2026-11-19 -->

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