<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 12 Reference · fetched 2026-11-28 -->

# Reference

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



This page serves as a central hub for reference materials and additional resources within the Data-Juicer ecosystem. It provides a high-level overview of key components like configuration, constants, and external resources, with links to child pages for in-depth details.

---

## Configuration File Reference

Data-Juicer's behavior is primarily controlled through configuration files, typically in YAML format. These files define global parameters, dataset specifics, and the sequence of operators to be applied. The system uses `jsonargparse` to handle configurations, allowing parameters to be set via files, command-line arguments, or environment variables.

For a complete and exhaustive list of all configurable parameters and their detailed descriptions, refer to the dedicated child page.

**For details, see [Configuration File Reference](#12.1)**.

**Configuration System Overview**
```mermaid
graph TD
    A[User Input] --> B{Configuration System}
    B --> C[YAML Files]
    B --> D[CLI Arguments]
    B --> E[Environment Variables]
    C -- "config_all.yaml" --> F[Global Parameters]
    C -- "dataset config" --> G[Dataset Parameters]
    C -- "process list" --> H[Operator Parameters]
    F & G & H --> I[Parsed Configuration (Namespace)]
    I --> J[Data-Juicer Execution]
```
This diagram illustrates how various inputs converge into a unified configuration object that drives Data-Juicer's operations.
Sources: [data_juicer/config/config.py:102-116](), [data_juicer/config/config_all.yaml:1-5]()

---

## Constants and Field Keys

Data-Juicer relies on a set of predefined constants and field keys to ensure consistency and interoperability across its various modules and operators. These include internal field names for data samples, keys for storing statistics and metadata, and special tokens for multimodal data handling. Understanding these constants is crucial for developing custom operators or debugging pipelines.

The child page provides a comprehensive reference for `Fields`, `StatsKeys`, `MetaKeys`, `HashKeys`, `InterVars`, and other important constants used throughout the codebase.

**For details, see [Constants and Field Keys](#12.2)**.

**Key Constant Categories**
```mermaid
graph TD
    A[Data-Juicer Constants] --> B[Fields]
    A --> C[StatsKeys]
    A --> D[MetaKeys]
    A --> E[HashKeys]
    A --> F[InterVars]
    A --> G[SpecialTokens]

    B -- "Internal data structure" --> H[e.g., Fields.text, Fields.stats]
    C -- "Operator-generated statistics" --> I[e.g., StatsKeys.text_len]
    D -- "Metadata for AI tasks" --> J[e.g., MetaKeys.agent_tool_types]
    E -- "Deduplication hashes" --> K[e.g., HashKeys.minhash]
    F -- "Intermediate variables" --> L[e.g., InterVars.is_clean]
    G -- "Multimodal placeholders" --> M[e.g., SpecialTokens.image]
```
This diagram categorizes the different types of constants used within Data-Juicer.
Sources: [data_juicer/utils/constant.py:1-176](), [data_juicer/utils/mm_utils.py:24-30]()

---

## Awesome List - Data-Model Co-development

The "Awesome List - Data-Model Co-development" is a curated collection of research papers, articles, and resources focused on the synergistic development of data and models, particularly for Multi-Modal Large Language Models (MLLMs). This list is continuously updated and categorized based on a proposed taxonomy, making it an invaluable resource for researchers and practitioners in the field.

**For details, see [Awesome List - Data-Model Co-development](#12.3)**.

**Data-Model Co-development Taxonomy**
```mermaid
graph TD
    A[Data-Model Co-development] --> B[Data4Model]
    A --> C[Model4Data]

    B --> B1[Scaling]
    B --> B2[Usability]

    C --> C1[Synthesis]
    C --> C2[Insights]

    B1 --> B1a[Scaling Up: Larger Datasets]
    B1 --> B1b[Scaling Effectiveness: Better Subsets]

    B2 --> B2a[Instruction Responsiveness]
    B2 --> B2b[Reasoning Ability]
    B2 --> B2c[Ethics]
    B2 --> B2d[Evaluation]

    C1 --> C1a[Model as Data Creator]
    C1 --> C1b[Model as Data Mapper]
    C1 --> C1c[Model as Data Filter]
    C1 --> C1d[Model as Data Evaluator]

    C2 --> C2a[Model as Data Navigator]
    C2 --> C2b[Model as Data Extractor]
    C2 --> C2c[Model as Data Analyzer]
    C2 --> C2d[Model as Data Visualizer]
```
This diagram illustrates the taxonomy used to categorize resources in the Awesome List, highlighting the dual nature of data-model co-development.
Sources: [docs/awesome_llm_data.md:1-75]()

---

## Community and Resources

Data-Juicer fosters an active community and provides various channels for support, collaboration, and staying updated with the latest developments. This section links to official documentation, community forums, issue trackers, and other helpful resources.

**For details, see [Community and Resources](#12.4)**.

**Community Engagement Channels**
```mermaid
graph TD
    A[Data-Juicer Community] --> B[GitHub Repository]
    A --> C[Documentation Website]
    A --> D[Discord Channel]
    A --> E[DingTalk Group]
    A --> F[Issue Tracker]
    A --> G[News & Releases]

    B -- "Code, Issues, PRs" --> H[Developers]
    C -- "Guides, API Reference" --> I[Users & Developers]
    D -- "Real-time Chat" --> J[Community Support]
    E -- "Chinese Community" --> K[Chinese Users]
    F -- "Bug Reports, Feature Requests" --> L[Contributors]
    G -- "Latest Updates" --> M[All Stakeholders]
```
This diagram outlines the various platforms and channels available for engaging with the Data-Juicer community.
Sources: [README.md:7-12](), [README.md:89-108]()

---

