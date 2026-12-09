<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 13 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_juicer/config/config.py](data_juicer/config/config.py)
- [data_juicer/config/config_all.yaml](data_juicer/config/config_all.yaml)
- [data_juicer/core/executor/default_executor.py](data_juicer/core/executor/default_executor.py)
- [data_juicer/core/executor/ray_executor.py](data_juicer/core/executor/ray_executor.py)
- [data_juicer/core/executor/ray_executor_partitioned.py](data_juicer/core/executor/ray_executor_partitioned.py)
- [data_juicer/ops/base_op.py](data_juicer/ops/base_op.py)
- [data_juicer/ops/filter/__init__.py](data_juicer/ops/filter/__init__.py)
- [data_juicer/ops/mapper/__init__.py](data_juicer/ops/mapper/__init__.py)
- [data_juicer/utils/constant.py](data_juicer/utils/constant.py)
- [data_juicer/utils/mm_utils.py](data_juicer/utils/mm_utils.py)
- [data_juicer/utils/model_utils.py](data_juicer/utils/model_utils.py)
- [docs/Operators.md](docs/Operators.md)
- [tests/core/executor/test_auto_partition_cluster.py](tests/core/executor/test_auto_partition_cluster.py)
- [tests/core/executor/test_ray_executor_partitioned.py](tests/core/executor/test_ray_executor_partitioned.py)
- [tests/utils/test_constant.py](tests/utils/test_constant.py)

</details>



This page provides technical definitions for codebase-specific terms, abbreviations, and domain concepts within Data-Juicer. It serves as a reference for onboarding engineers to understand the system's architecture, data flow, and specialized terminology.

## Core Concepts & Operator Types

Data-Juicer is built around a modular **Operator (OP)** system. Operators are the primary building blocks for data transformation and quality control.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **OP** | The base class for all processing units. Defines the `process` method interface. | `data_juicer/ops/base_op.py` [data_juicer/ops/base_op.py:22-22]() |
| **Mapper** | An OP that edits, transforms, or adds metadata to samples. Can change the content of a sample. | `data_juicer/ops/mapper/__init__.py` [data_juicer/ops/mapper/__init__.py:1-122]() |
| **Filter** | An OP that calculates scores (stats) and removes low-quality samples based on thresholds. | `data_juicer/ops/filter/__init__.py` [data_juicer/ops/filter/__init__.py:1-121]() |
| **Deduplicator** | Specialized OPs for identifying and removing redundant data using exact or fuzzy matching (e.g., MinHash, SimHash). | `docs/Operators.md` [docs/Operators.md:82-95]() |
| **Aggregator** | OPs that summarize information across multiple samples (e.g., merging entity attributes). | `docs/Operators.md` [docs/Operators.md:73-81]() |
| **Selector** | OPs that rank samples and select the top-k based on specific criteria. | `docs/Operators.md` [docs/Operators.md:51-51]() |
| **Formatter** | Handles data loading and unification from various source formats into the internal representation. | `docs/Operators.md` [docs/Operators.md:47-47]() |

### Natural Language to Code Entity Space: Operator Lifecycle

The following diagram illustrates how high-level processing concepts map to specific Python classes and registry mechanisms.

**Operator System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Clean HTML tags'"]
        B["'Remove short text'"]
        C["'Find duplicates'"]
    end

    subgraph "Code Entity Space"
        A --> A1["CleanHtmlMapper"]
        B --> B1["TextLengthFilter"]
        C --> C1["DocumentMinhashDeduplicator"]

        A1 -- "inherits" --> M["Mapper (Base class)"]
        B1 -- "inherits" --> F["Filter (Base class)"]
        C1 -- "inherits" --> D["Deduplicator (Base class)"]

        M & F & D -- "registered in" --> R["OPERATORS (Registry)"]
    end

    subgraph "Execution"
        R -- "instantiated by" --> E["DefaultExecutor / RayExecutor"]
    end
```
**Sources:** `data_juicer/ops/base_op.py` [data_juicer/ops/base_op.py:22-28](), `data_juicer/ops/mapper/__init__.py` [data_juicer/ops/mapper/__init__.py:19-19](), `data_juicer/ops/filter/__init__.py` [data_juicer/ops/filter/__init__.py:43-43]().

## Field Namespacing

Data-Juicer uses a strict namespacing convention to prevent collisions between original data fields and generated metadata.

*   **`__dj__stats__`**: Used by Filters to store intermediate scores used for thresholding. Defined in `Fields.stats`. [data_juicer/utils/constant.py:21-21]()
*   **`__dj__meta__`**: Used by Mappers to store extracted attributes or tags. Defined in `Fields.meta`. [data_juicer/utils/constant.py:23-23]()
*   **`__dj__batch_meta__`**: Used by Aggregators to store metadata for batch samples. Defined in `Fields.batch_meta`. [data_juicer/utils/constant.py:25-25]()
*   **`__dj__context__`**: Temporary storage for shared objects (like model outputs) to avoid redundant computation. Defined in `Fields.context`. [data_juicer/utils/constant.py:26-26]()
*   **`__dj__source_file__`**: Stores the original file path from which a sample was derived. Defined in `Fields.source_file`. [data_juicer/utils/constant.py:34-34]()
*   **`__dj__produced_data__`**: The directory name to store produced multimodal data. Defined in `Fields.multimodal_data_output_dir`. [data_juicer/utils/constant.py:37-37]()

**Sources:** `data_juicer/utils/constant.py` [data_juicer/utils/constant.py:19-39]()

## Execution & Parallelism

Data-Juicer supports multiple execution modes to scale from local testing to large clusters.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **DefaultExecutor** | Executes OPs sequentially on a single machine using `multiprocess`. | `data_juicer/core/executor/default_executor.py` [data_juicer/core/executor/default_executor.py:33-33]() |
| **RayExecutor** | Leverages Ray for distributed processing across a cluster. Supports `map_batches` for efficiency. | `data_juicer/core/executor/ray_executor.py` [data_juicer/core/executor/ray_executor.py:48-48]() |
| **PartitionedRayExecutor** | An advanced Ray executor that uses deterministic partitioning for better fault tolerance and resource isolation. | `data_juicer/core/executor/ray_executor_partitioned.py` [data_juicer/core/executor/ray_executor_partitioned.py:1-9]() |
| **OP Fusion** | A performance optimization that merges multiple OPs into a single execution stage to reduce data serialization overhead. | `data_juicer/ops/op_fusion.py` [data_juicer/config/config.py:30-30]() |

### Data Flow: Distributed Processing

This diagram bridges the concept of "Distributed Scaling" to the Ray-based code entities.

**Distributed Execution Flow**
```mermaid
sequenceDiagram
    participant CLI as "dj-process (CLI)"
    participant CFG as "ConfigManager"
    participant EXEC as "RayExecutor"
    participant RDS as "RayDataset"
    participant OP as "Operator (Actor/Task)"

    CLI->>CFG: "Load YAML Recipe"
    CFG->>EXEC: "Initialize with executor_type='ray'"
    EXEC->>RDS: "load_dataset()"
    RDS->>RDS: "map_batches(convert_to_absolute_paths)"
    loop "For each OP in Pipeline"
        EXEC->>RDS: "process(op)"
        RDS->>OP: "Ray Compute Strategy (ActorPool)"
        OP-->>RDS: "Return Processed Table"
    end
    RDS-->>EXEC: "Final Dataset"
    EXEC->>CLI: "Export to JSONL/Parquet"
```
**Sources:** `data_juicer/core/executor/ray_executor.py` [data_juicer/core/executor/ray_executor.py:170-171](), `data_juicer/config/config.py` [data_juicer/config/config.py:163-166](), `data_juicer/core/executor/ray_executor.py` [data_juicer/core/executor/ray_executor.py:68-68]().

## Model Backends & Integration

Data-Juicer integrates various model backends to power LLM-based and Multimodal OPs.

*   **Model Zoo**: A central registry and manager for model lifecycles (`prepare_model`, `get_model`). [data_juicer/utils/model_utils.py:55-55]()
*   **vLLM Backend**: Used for high-throughput inference of Large Language Models. [data_juicer/utils/model_utils.py:40-40]()
*   **API Backend**: Supports external services like OpenAI or DashScope (Alibaba Cloud). [data_juicer/utils/model_utils.py:44-48]()
*   **LazyLoader**: A utility to defer heavy library imports (like `torch` or `transformers`) until the moment they are needed by an OP. [data_juicer/utils/model_utils.py:32-53]()

**Sources:** `data_juicer/utils/model_utils.py` [data_juicer/utils/model_utils.py:32-55]()

## Deduplication Algorithms

*   **MinHash LSH**: Locality Sensitive Hashing used for fuzzy document deduplication. [docs/Operators.md:88-88]()
*   **BTS (Big Table Service) Union-Find**: A distributed algorithm implemented on Ray to find connected components (duplicate groups) across massive datasets. [docs/Operators.md:91-91]()
*   **Exact Match**: Hash-based matching for images, videos, or exact text strings. [docs/Operators.md:86-95]()

**Sources:** `docs/Operators.md` [docs/Operators.md:86-95]()

## Special Tokens

Special tokens are placeholders used to represent multimodal content within text fields, enabling unified processing of multimodal data. They are configurable via environment variables.

*   **`image`**: Represents an image. Default: `<__dj__image>`. [data_juicer/utils/mm_utils.py:25-25]()
*   **`audio`**: Represents an audio segment. Default: `<__dj__audio>`. [data_juicer/utils/mm_utils.py:26-26]()
*   **`video`**: Represents a video segment. Default: `<__dj__video>`. [data_juicer/utils/mm_utils.py:27-27]()
*   **`eoc` (End of Content)**: Marks the end of a content block. Default: `<|__dj__eoc|>`. [data_juicer/utils/mm_utils.py:29-29]()

These tokens can be accessed and modified through the `SpecialTokens` class. [data_juicer/utils/mm_utils.py:61-71]()

**Sources:** `data_juicer/utils/mm_utils.py` [data_juicer/utils/mm_utils.py:24-71](), `data_juicer/utils/constant.py` [data_juicer/utils/constant.py:12-12]()

## Job Management Concepts

*   **Recipe**: A YAML configuration file that defines the sequence of OPs and their parameters. [data_juicer/config/config_all.yaml:6-6]()
*   **Work Directory (`work_dir`)**: A designated directory for storing all job-related outputs, including logs, checkpoints, and temporary files. [data_juicer/config/config_all.yaml:6-6]()
*   **Checkpointing**: A mechanism to save the state of the processing pipeline, allowing for resumption from the last successful step in case of failures or interruptions. [data_juicer/config/config_all.yaml:53-53]()
*   **Tracing**: A feature to track and log changes to individual samples as they pass through different operators, aiding in debugging and understanding data transformations. [data_juicer/config/config_all.yaml:56-56]()
*   **Sandbox**: An iterative environment for co-developing data recipes and models. [data_juicer/config/config.py:129-135]()
*   **VLA (Vision-Language-Action)**: A category of operators specifically for embodied AI and robotics data (e.g., camera calibration, trajectory overlay). [data_juicer/utils/constant.py:48-59]()

**Sources:** `data_juicer/config/config_all.yaml` [data_juicer/config/config_all.yaml:6-56](), `data_juicer/config/config.py` [data_juicer/config/config.py:129-135](), `data_juicer/utils/constant.py` [data_juicer/utils/constant.py:48-59]()