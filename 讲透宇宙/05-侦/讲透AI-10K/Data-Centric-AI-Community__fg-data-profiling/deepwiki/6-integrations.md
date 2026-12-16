<!-- source: DeepWiki mcp.deepwiki.com · repo Data-Centric-AI-Community/fg-data-profiling · page 6 Integrations · fetched 2026-11-19 -->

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

