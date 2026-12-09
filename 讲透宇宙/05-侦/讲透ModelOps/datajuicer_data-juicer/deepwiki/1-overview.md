<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [data_juicer/__init__.py](data_juicer/__init__.py)
- [docs/DeveloperGuide.md](docs/DeveloperGuide.md)
- [docs/DeveloperGuide_ZH.md](docs/DeveloperGuide_ZH.md)
- [docs/Juicer.md](docs/Juicer.md)
- [docs/Juicer_ZH.md](docs/Juicer_ZH.md)
- [docs/awesome_llm_data.md](docs/awesome_llm_data.md)
- [docs/news.md](docs/news.md)
- [docs/news_zh.md](docs/news_zh.md)
- [docs/sphinx_doc/source/docs_index.rst](docs/sphinx_doc/source/docs_index.rst)
- [docs/sphinx_doc/source/docs_index_ZH.rst](docs/sphinx_doc/source/docs_index_ZH.rst)
- [docs/sphinx_doc/source/index.rst](docs/sphinx_doc/source/index.rst)
- [docs/sphinx_doc/source/index_ZH.rst](docs/sphinx_doc/source/index_ZH.rst)
- [tests/ops/mapper/test_text_tagging_by_prompt_mapper.py](tests/ops/mapper/test_text_tagging_by_prompt_mapper.py)

</details>



## Purpose and Scope

Data-Juicer (DJ) is a comprehensive data operating system designed for foundation models, transforming raw data chaos into AI-ready intelligence [README.md:1-22](). It treats data processing as *composable infrastructure* [README.md:22]—providing modular building blocks to clean, synthesize, and analyze data across the entire AI lifecycle, scaling seamlessly from local machines to thousand-node clusters [README.md:22-24]().

This page serves as the technical overview of Data-Juicer, detailing its high-level architecture, core components, data processing flow, execution engines, and model integration mechanisms. For installation instructions, see the Getting Started guide [docs/sphinx_doc/source/docs_index.rst:16](); for custom development, see the Developer Guide [docs/sphinx_doc/source/docs_index.rst:55]().

**Sources:** [README.md:1-25](), [docs/sphinx_doc/source/docs_index.rst:16-55]()

---

## High-Level Architecture & Code Mapping

Data-Juicer is organized around a clean separation of concerns: configuration parsing, core execution engines, extensible operator registries, dataset wrappers, and model management backends. The following diagram bridges natural language concepts of the system to their precise code entities (`file paths`, `classes`, and `functions`).

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI["Command Line Interface"]
        Config["Configuration Management"]
        Engine["Execution Engine"]
        Operators["Operator Registry"]
        DataLayer["Dataset & Storage"]
        Models["Model Management"]
    end

    subgraph "Code Entity Space"
        CLI_Code["scripts/process_data.py<br/>tools/process_data.py"] --> Config_Code["data_juicer/config/config.py<br/>init_configs()"]
        Config_Code --> Exec_Code["data_juicer/core/executor.py<br/>DefaultExecutor / RayExecutor"]
        
        Exec_Code --> Data_Code["data_juicer/core/data.py<br/>NestedDataset"]
        Exec_Code --> OpReg_Code["data_juicer/ops/base_op.py<br/>OPERATORS.register_module()"]
        
        OpReg_Code --> OpTypes["data_juicer/ops/mapper/<br/>data_juicer/ops/filter/<br/>data_juicer/ops/deduplicator/"]
        
        Data_Code --> Export_Code["data_juicer/core/exporter.py<br/>Exporter / RayExporter"]
        OpTypes --> Model_Code["data_juicer/utils/model_utils.py<br/>prepare_model() / get_model()<br/>MODEL_ZOO"]
    end

    CLI -.-> CLI_Code
    Config -.-> Config_Code
    Engine -.-> Exec_Code
    Operators -.-> OpReg_Code
    DataLayer --> Data_Code
    Models -.-> Model_Code

    style CLI_Code fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Config_Code fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Exec_Code fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Data_Code fill:#f5f5f5,stroke:#333,stroke-width:1px
    style OpReg_Code fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Export_Code fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Model_Code fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**Figure 1: Architectural Bridge from Natural Language to Code Entities** - Associates conceptual system modules directly with their implementing files, classes, and entry-point functions.

**Sources:** [README.md:65-82](), [data_juicer/config/config.py:1-40](), [data_juicer/core/executor.py:1-50](), [data_juicer/core/data.py:1-40](), [data_juicer/ops/base_op.py:1-60](), [data_juicer/utils/model_utils.py:30-60]()

---

## Core Components

### Configuration System

Data-Juicer uses a hierarchical configuration system powered by `jsonargparse` [docs/DeveloperGuide.md:128](). It merges options from hard-coded defaults, YAML recipe files (e.g., `data_juicer/config/config_all.yaml`), environment variables, and POSIX-style CLI flags [docs/DeveloperGuide.md:141-147](). 

- **Hierarchical Dots**: Parameters can be targeted via dot-notation (e.g., `text_length_filter.min_len`) [docs/DeveloperGuide.md:154-155]().
- **Automatic Docstring Registration**: Operator descriptions are automatically extracted to generate CLI help menus [docs/DeveloperGuide.md:154-155]().

**Sources:** [docs/DeveloperGuide.md:126-173](), [data_juicer/config/config_all.yaml:1-60]()

### Operator System (OPs)

Operators form the heart of Data-Juicer, with over 200 built-in implementations categorized into 8 functional types [README.md:8](), [docs/Operators.md:39-42]():

| Operator Type | Primary Role | Base Class File |
| :--- | :--- | :--- |
| **Mapper** | Transforms and augments samples (e.g. text normalization, captioning) | `data_juicer/ops/mapper/base_mapper.py` |
| **Filter** | Evaluates sample quality and removes substandard data | `data_juicer/ops/filter/base_filter.py` |
| **Deduplicator** | Detects and removes exact or fuzzy duplicates (MinHash/SimHash) | `data_juicer/ops/deduplicator/base_deduplicator.py` |
| **Aggregator** | Summarizes batched samples into global conclusions | `data_juicer/ops/aggregator/base_aggregator.py` |
| **Selector** | Ranks and selects top-k or filtered subsets | `data_juicer/ops/selector/base_selector.py` |
| **Grouper** | Groups related samples into batches | `data_juicer/ops/grouper/base_grouper.py` |
| **Formatter** | Canonicalizes raw source layouts into standard dictionaries | `data_juicer/ops/formatter/base_formatter.py` |
| **Pipeline** | Executes dataset-level structural operations (e.g., Ray repartition) | `data_juicer/ops/pipeline/base_pipeline.py` |

**Sources:** [docs/Operators.md:39-51](), [data_juicer/ops/base_op.py:1-100]()

### Execution Engine & Mode Mapping

Data-Juicer supports local multiprocessing and distributed Ray clusters [README.md:24](). The execution engine dynamically selects the runner and dataset structure based on configuration parameters.

```mermaid
graph TB
    subgraph "Execution Invocation"
        InitConfig["init_configs()<br/>data_juicer/config/config.py"]
    end

    subgraph "Engine Dispatcher"
        ExecutorType{"cfg.executor_type"}
        DefaultExec["DefaultExecutor<br/>data_juicer/core/executor.py"]
        RayExec["RayExecutor<br/>data_juicer/core/ray_executor.py"]
    end

    subgraph "Underlying Dataset & Workers"
        NestedDS["NestedDataset<br/>data_juicer/core/data.py<br/>(Local Multiprocessing)"]
        RayDS["RayDataset<br/>Ray Data Task/Actor Pools<br/>(Distributed Cluster)"]
    end

    InitConfig --> ExecutorType
    ExecutorType -- "default" --> DefaultExec
    ExecutorType -- "ray" --> RayExec

    DefaultExec --> NestedDS
    RayExec --> RayDS

    style DefaultExec fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RayExec fill:#f5f5f5,stroke:#333,stroke-width:1px
    style NestedDS fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RayDS fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**Figure 2: Execution Engine Dispatch and Code Mapping** - Shows how execution configuration maps directly to `DefaultExecutor` or `RayExecutor` classes and their respective dataset wrappers.

- **Local Mode (`DefaultExecutor`)**: Utilizes Hugging Face Datasets via `NestedDataset` [data_juicer/core/data.py:1-50]() combined with Python multiprocessing [data_juicer/core/executor.py:1-80]().
- **Distributed Mode (`RayExecutor`)**: Scales across distributed Ray nodes utilizing Ray Data primitives and optimized partition strategies [README.md:24](), [data_juicer/core/ray_executor.py:1-90]().

**Sources:** [README.md:22-25](), [data_juicer/core/executor.py:1-90](), [data_juicer/core/ray_executor.py:1-90](), [data_juicer/core/data.py:1-50]()

### Multimodal Data Management

Data-Juicer treats text, image, audio, and video modalities uniformly by embedding special tokens in text sequences [data_juicer/utils/mm_utils.py:24-35]().

- **Special Token Constants**: Defined in `data_juicer/utils/constant.py` (e.g., `SpecialTokens.image`, `SpecialTokens.audio`) [data_juicer/utils/constant.py:20-40]().
- **Lazy Context Loading**: Multimodal assets are loaded on demand via `load_data_with_context` to minimize memory footprints [data_juicer/utils/mm_utils.py:145-185]().
- **Namespaced Fields**: Samples use `Fields.stats` for computed metrics and `Fields.meta` for generated descriptive attributes [data_juicer/utils/constant.py:19-30]().

**Sources:** [data_juicer/utils/mm_utils.py:24-185](), [data_juicer/utils/constant.py:19-45]()

### Model Management System

Model-powered operators (such as LLM tagging, QA generation, and embedding similarity) rely on a centralized two-phase lifecycle managed by `data_juicer/utils/model_utils.py` [data_juicer/utils/model_utils.py:30-152]().

1. **Preparation (`prepare_model`)**: Resolves model IDs, checks CUDA availability, handles caching in `DATA_JUICER_MODELS_CACHE`, and configures API or local backends (HuggingFace, vLLM, LiteLLM) [README.md:95](), [data_juicer/utils/model_utils.py:30-90]().
2. **Retrieval (`get_model`)**: Fetches or initializes model instances from the global `MODEL_ZOO` cache [data_juicer/utils/model_utils.py:90-152]().

**Sources:** [README.md:95](), [data_juicer/utils/model_utils.py:30-152]()

---

## Data Processing Flow

The end-to-end data transformation workflow proceeds through clear ingestion, evaluation, transformation, and export phases.

```mermaid
graph TB
    subgraph "1. Ingestion"
        Load["Dataset Loader<br/>load_jsonl_lenient()<br/>data_juicer/utils/file_utils.py"]
    end

    subgraph "2. Processing Pipeline"
        FilterOp["Filter Operators<br/>compute_stats_single()<br/>data_juicer/ops/filter/"]
        MapperOp["Mapper Operators<br/>process_single()<br/>data_juicer/ops/mapper/"]
        DedupOp["Deduplicators<br/>compute_hash()<br/>data_juicer/ops/deduplicator/"]
    end

    subgraph "3. Context Storage"
        StatsStore["Fields.stats<br/>data_juicer/utils/constant.py"]
        MetaStore["Fields.meta<br/>data_juicer/utils/constant.py"]
    end

    subgraph "4. Export & Sharding"
        ExportEngine["Exporter / RayExporter<br/>data_juicer/core/exporter.py"]
    end

    Load --> FilterOp
    FilterOp --> StatsStore
    FilterOp --> MapperOp
    MapperOp --> MetaStore
    MapperOp --> DedupOp
    DedupOp --> ExportEngine

    style Load fill:#f5f5f5,stroke:#333,stroke-width:1px
    style FilterOp fill:#f5f5f5,stroke:#333,stroke-width:1px
    style MapperOp fill:#f5f5f5,stroke:#333,stroke-width:1px
    style DedupOp fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ExportEngine fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**Figure 3: End-to-End Data Processing Flow with Code Mappings** - Illustrates sample progression across loader utilities, filter/mapper operations, metadata/stats namespaces, and export functions.

**Processing Stages:**
1. **Ingestion**: Datasets are loaded from local files, S3, HDFS, or Hugging Face [README.md:98](), [data_juicer/config/config_all.yaml:5-40]().
2. **Execution**: Operators execute sequentially or in fused batches (`FusedSequentialBatchOp`), updating sample dictionaries in-place [README.md:127]().
3. **Observability & Export**: Final datasets are sharded and exported via `Exporter` or `RayExporter` with configurable field retention [README.md:98](), [data_juicer/core/exporter.py:1-100]().

**Sources:** [README.md:98](), [data_juicer/config/config_all.yaml:1-60](), [data_juicer/core/exporter.py:1-100](), [data_juicer/utils/constant.py:1-40]()

---

