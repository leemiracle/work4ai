<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 3 Core Concepts · fetched 2026-11-28 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [data_juicer/__init__.py](data_juicer/__init__.py)
- [data_juicer/config/config.py](data_juicer/config/config.py)
- [data_juicer/config/config_all.yaml](data_juicer/config/config_all.yaml)
- [data_juicer/core/executor/default_executor.py](data_juicer/core/executor/default_executor.py)
- [data_juicer/core/executor/ray_executor.py](data_juicer/core/executor/ray_executor.py)
- [data_juicer/core/executor/ray_executor_partitioned.py](data_juicer/core/executor/ray_executor_partitioned.py)
- [data_juicer/ops/base_op.py](data_juicer/ops/base_op.py)
- [docs/DeveloperGuide.md](docs/DeveloperGuide.md)
- [docs/DeveloperGuide_ZH.md](docs/DeveloperGuide_ZH.md)
- [docs/awesome_llm_data.md](docs/awesome_llm_data.md)
- [tests/core/executor/test_auto_partition_cluster.py](tests/core/executor/test_auto_partition_cluster.py)
- [tests/core/executor/test_ray_executor_partitioned.py](tests/core/executor/test_ray_executor_partitioned.py)
- [tests/ops/mapper/test_text_tagging_by_prompt_mapper.py](tests/ops/mapper/test_text_tagging_by_prompt_mapper.py)

</details>



This page explains the fundamental concepts and architecture of Data-Juicer, serving as a high-level overview of the system's architecture, data model, and processing paradigms designed for the foundation model era [README.md:22-25](). 

As a parent page, this document provides conceptual introductions and links to detailed child pages:
- [System Architecture](#3.1) — Detailed explanation of the overall system architecture, component relationships, and design patterns.
- [Data Processing Pipeline](#3.2) — Explanation of the end-to-end data processing flow from input to output.
- [Configuration System](#3.3) — Description of the configuration management system, YAML files, and parameter handling.
- [Execution Modes](#3.4) — Explanation of local vs. distributed execution and trade-offs.

---

## System Overview

Data-Juicer is a configuration-driven, operator-based data processing system. It follows a layered architecture with clear separation of concerns across multiple layers, scaling from local laptops to thousand-node clusters [README.md:22-25]().

### Architecture Layers and Code Entities

The system bridges user intents (natural language recipes and CLI commands) with concrete code entities in the codebase. For details, see [System Architecture](#3.1).

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI["CLI Commands<br/>dj-process"]
        YAML["YAML Recipes<br/>process.yaml"]
    end
    
    subgraph "Code Entity Space"
        ConfigMgmt["init_configs()<br/>data_juicer/config/config.py"]
        DefaultExec["DefaultExecutor<br/>data_juicer/core/executor/default_executor.py"]
        RayExec["RayExecutor<br/>data_juicer/core/executor/ray_executor.py"]
        DatasetBuilder["DatasetBuilder<br/>data_juicer/core/data/dataset_builder.py"]
        OpRegistry["OPERATORS Registry<br/>data_juicer/ops/base_op.py"]
    end
    
    CLI --> ConfigMgmt
    YAML --> ConfigMgmt
    ConfigMgmt --> DefaultExec
    ConfigMgmt --> RayExec
    DefaultExec --> DatasetBuilder
    RayExec --> DatasetBuilder
    ConfigMgmt --> OpRegistry
```
Sources: [data_juicer/config/config.py:101-160](), [data_juicer/ops/base_op.py:22-28](), [data_juicer/core/executor/ray_executor.py:44-142](), [data_juicer/core/data/dataset_builder.py:1-20]()

---

## Data Processing Pipeline

Data-Juicer organizes data workflows as composable sequences of operations applied to datasets. For a deep dive into the end-to-end data flow, validation, and transformations, see [Data Processing Pipeline](#3.2).

### End-to-End Pipeline Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        InputData["Raw Dataset Source"]
        Recipe["YAML Configuration Recipe"]
    end
    
    subgraph "Code Entity Space"
        Builder["DatasetBuilder<br/>data_juicer/core/data/dataset_builder.py"]
        Loader["load_ops()<br/>data_juicer/ops/__init__.py"]
        Exec["DefaultExecutor / RayExecutor<br/>executor/"]
        Export["Exporter / RayExporter<br/>ray_exporter.py"]
    end
    
    InputData --> Builder
    Recipe --> Loader
    Builder --> Exec
    Loader --> Exec
    Exec --> Export
```
Sources: [data_juicer/config/config.py:101-200](), [data_juicer/core/executor/ray_executor.py:143-180](), [data_juicer/core/data/dataset_builder.py:1-40]()

---

## Configuration System

Data-Juicer utilizes a recipe-first configuration design powered by `jsonargparse` [README.md:67](), [docs/DeveloperGuide.md:127-128](). Configurations can be specified via YAML files, environment variables, or CLI arguments. For complete details on parameters and parsing priority, see [Configuration System](#3.3).

---

## Execution Modes

To scale across different computational environments, Data-Juicer supports multiple execution backends [README.md:24]():
*   **Default Mode**: Uses `DefaultExecutor` with Python multiprocessing for local development and moderate datasets [data_juicer/config/config.py:155-160](), [data_juicer/core/executor/default_executor.py:33-58]().
*   **Ray Mode**: Uses `RayExecutor` for distributed, cluster-scale processing via Ray Data [data_juicer/core/executor/ray_executor.py:48-58]().
*   **Ray Partitioned Mode**: Uses `PartitionedRayExecutor` for robust, chunked large-scale distributed execution [data_juicer/core/executor/ray_executor_partitioned.py:4-9]().

For detailed trade-offs and usage guidelines, see [Execution Modes](#3.4).

---

## Core Abstractions and Operators

Data-Juicer centers around atomic processing units called **Operators**, registered dynamically within the global `OPERATORS` registry (`data_juicer/ops/base_op.py`) [data_juicer/ops/base_op.py:22-28]():
*   **Mapper**: Transforms samples (e.g., text cleaning, tokenization) [docs/DeveloperGuide.md:46-47]().
*   **Filter**: Evaluates sample statistics and drops invalid rows [docs/DeveloperGuide.md:56-58]().
*   **Deduplicator**: Removes redundant duplicates using MinHash/SimHash techniques [data_juicer/core/data/ray_dataset.py:16]().
*   **Selector**: Ranks and selects subsets of data.

Data samples are represented as dictionaries adhering to standardized fields such as `text`, `__dj__stats__`, and `__dj__meta__` [data_juicer/utils/constant.py:8](), [docs/DeveloperGuide.md:50-52]().

Sources: [data_juicer/ops/base_op.py:22-28](), [docs/DeveloperGuide.md:46-58](), [data_juicer/utils/constant.py:8]()

---

