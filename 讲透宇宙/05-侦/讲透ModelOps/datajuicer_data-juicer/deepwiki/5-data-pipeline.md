<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 5 Data Pipeline · fetched 2026-11-28 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_juicer/core/data/dataset_builder.py](data_juicer/core/data/dataset_builder.py)
- [data_juicer/core/data/load_strategy.py](data_juicer/core/data/load_strategy.py)
- [data_juicer/core/data/ray_dataset.py](data_juicer/core/data/ray_dataset.py)
- [data_juicer/core/executor/base.py](data_juicer/core/executor/base.py)
- [data_juicer/core/exporter.py](data_juicer/core/exporter.py)
- [data_juicer/core/ray_exporter.py](data_juicer/core/ray_exporter.py)
- [data_juicer/utils/file_utils.py](data_juicer/utils/file_utils.py)
- [data_juicer/utils/fs_utils.py](data_juicer/utils/fs_utils.py)
- [data_juicer/utils/hdfs_utils.py](data_juicer/utils/hdfs_utils.py)
- [data_juicer/utils/s3_utils.py](data_juicer/utils/s3_utils.py)
- [demos/process_on_ray/configs/demo_hdfs.yaml](demos/process_on_ray/configs/demo_hdfs.yaml)
- [demos/process_simple/process_hdfs.yaml](demos/process_simple/process_hdfs.yaml)
- [tests/core/data/test_dataset_builder.py](tests/core/data/test_dataset_builder.py)
- [tests/core/data/test_load_strategy.py](tests/core/data/test_load_strategy.py)
- [tests/core/data/test_ray_dataset.py](tests/core/data/test_ray_dataset.py)
- [tests/core/test_exporter.py](tests/core/test_exporter.py)
- [tests/core/test_ray_exporter.py](tests/core/test_ray_exporter.py)
- [tests/utils/test_fs_utils.py](tests/utils/test_fs_utils.py)
- [tests/utils/test_hdfs_utils.py](tests/utils/test_hdfs_utils.py)
- [tests/utils/test_s3_utils.py](tests/utils/test_s3_utils.py)

</details>



## Purpose and Scope

The Data Pipeline in Data-Juicer encompasses the end-to-end lifecycle of data: from ingestion and format unification to complex processing, analysis, and final export. It is designed to be highly modular, allowing users to define complex Directed Acyclic Graphs (DAGs) of operators that can execute on a single machine or across a distributed Ray cluster.

This page provides a high-level overview of the pipeline components and how they interact. For deep technical details on specific stages, refer to the following child pages:

*   [Data Loading and Formatters](#5.1) — Detailed coverage of `LocalFormatter`, `RemoteFormatter`, and format unification.
*   [Executor Architecture](#5.2) — Deep dive into `DefaultExecutor`, `RayExecutor`, and the `DAGExecutionMixin`.
*   [Data Export and Storage](#5.3) — Technical details on `Exporter`, `RayExporter`, and storage integrations (S3, local).
*   [Analyzer and Statistics](#5.4) — Coverage of the `Analyzer` and statistical visualization components.
*   [Operator Fusion and Optimization](#5.5) — Explanation of `FusedSequentialBatchOp` and performance optimization strategies.

## Data Pipeline Architecture

The pipeline follows a structured flow managed by an `Executor`. It bridges the gap between raw data sources and high-quality datasets ready for model training.

### Pipeline Execution Flow

```mermaid
graph TB
    subgraph "Ingestion Layer"
        Source["Data Source<br/>(Local/HF/S3/HDFS)"]
        DataLoadStrategyRegistry["DataLoadStrategyRegistry<br/>(get_strategy_class)"]
        DataLoadStrategy["DataLoadStrategy<br/>(load_data)"]
        Unify["unify_format()"]
    end

    subgraph "Execution Layer"
        Executor["Executor Instance<br/>(DefaultExecutor/RayExecutor)"]
        DAG["Pipeline DAG<br/>(DAGExecutionMixin)"]
        Fusion["Operator Fusion<br/>(fuse_operators)"]
    end

    subgraph "Processing Layer"
        OP1["Operator 1<br/>(Mapper/Filter/etc.)"]
        OP2["Operator 2"]
        OPN["Operator N"]
    end

    subgraph "Storage Layer"
        Export["Exporter Class<br/>(Exporter/RayExporter)"]
        Storage["Output Storage<br/>(JSONL/Parquet/WDS)"]
    end

    Source --> DataLoadStrategyRegistry
    DataLoadStrategyRegistry --> DataLoadStrategy
    DataLoadStrategy --> Unify
    Unify --> Executor
    Executor --> DAG
    DAG --> Fusion
    Fusion --> OP1
    OP1 --> OP2
    OP2 --> OPN
    OPN --> Export
    Export --> Storage
```

**Sources:** [data_juicer/core/executor/default_executor.py:29-35](), [data_juicer/format/formatter.py:15-21](), [data_juicer/core/executor/ray_executor_partitioned.py:149-159](), [data_juicer/core/data/load_strategy.py:76-141]()

## Core Components

### Data Loading and Formatters
The pipeline begins with the `DataLoadStrategyRegistry` which selects the appropriate `DataLoadStrategy` based on the executor type, data type, and data source (e.g., local, S3, HDFS, HuggingFace). This strategy then loads the data, which is subsequently passed to `unify_format` to ensure all incoming data conforms to the internal schema using `Fields.text`, `Fields.meta`, and `Fields.stats`. The `RayDataset` class also handles preprocessing steps like converting relative paths to absolute paths for multimodal data [data_juicer/core/data/ray_dataset.py:66-89]().

For details, see [Data Loading and Formatters](#5.1).

**Sources:** [data_juicer/core/data/load_strategy.py:76-141](), [data_juicer/format/formatter.py:22-53](), [data_juicer/format/formatter.py:127-142](), [data_juicer/format/formatter.py:182-194](), [data_juicer/core/data/ray_dataset.py:66-89]()

### Executor Architecture
Executors are the central orchestrators of the pipeline.
*   `DefaultExecutor`: Uses the `datasets` library and standard multiprocessing for local execution.
*   `RayExecutor`: Leverages Ray for distributed processing across clusters.
*   `PartitionedRayExecutor`: Implements a simplified partitioned strategy for massive datasets, supporting deterministic splitting and merging.

Executors also integrate the `EventLoggingMixin` for job management and the `DAGExecutionMixin` to handle complex operator dependencies.

For details, see [Executor Architecture](#5.2).

**Sources:** [data_juicer/core/executor/default_executor.py:29-54](), [data_juicer/core/executor/ray_executor_partitioned.py:149-179](), [data_juicer/core/executor/event_logging_mixin.py:1-20]()

### Analyzer and Statistics
The `Analyzer` component allows users to gain insights into their data before or after processing. It executes only the `Filter` or `Tagging` ops to compute statistics without modifying the content. It then applies `OverallAnalysis`, `ColumnWiseAnalysis`, and `CorrelationAnalysis` to generate distribution figures and statistical tables.

For details, see [Analyzer and Statistics](#5.4).

**Sources:** [data_juicer/core/analyzer.py:25-34](), [data_juicer/core/analyzer.py:125-144](), [data_juicer/core/analyzer.py:159-181]()

### Operator Fusion and Optimization
To reduce the overhead of multiple dataset passes and scheduler stages, Data-Juicer implements `fuse_operators`. This mechanism combines consecutive independent operators into a single stage. The `FusedSequentialBatchOp` executes these sub-operators sequentially within one dataset map operation, sharing intermediate variables (like loaded images or tokenized text) via a shared context.

For details, see [Operator Fusion and Optimization](#5.5).

**Sources:** [data_juicer/ops/op_fusion.py:39-51](), [data_juicer/ops/fused_sequential_batch_op.py:41-51](), [data_juicer/ops/fused_batch_executor.py:39-48]()

### Data Export and Storage
The final stage is handled by the `Exporter` (for `DefaultExecutor`) or `RayExporter` (for `RayExecutor`). These classes support sharding, parallel export, and various formats including JSONL, Parquet, and WebDataset. They also handle integration with remote storage like S3 and HDFS, including credential management and secure data transfer with encryption options [data_juicer/core/exporter.py:77-91](), [data_juicer/core/ray_exporter.py:75-89]().

For details, see [Data Export and Storage](#5.3).

**Sources:** [data_juicer/core/exporter.py:1-30](), [data_juicer/core/executor/default_executor.py:108-119](), [data_juicer/core/ray_exporter.py:1-20](), [data_juicer/core/exporter.py:77-91](), [data_juicer/core/ray_exporter.py:75-89]()

## Code Entity Mapping

The following diagram bridges high-level pipeline concepts to specific classes and functions in the codebase.

```mermaid
classDiagram
    class DataLoadStrategyRegistry {
        +get_strategy_class()
        +register()
    }
    class DataLoadStrategy {
        <<abstract>>
        +load_data()
    }
    class RayLocalJsonDataLoadStrategy
    class RayS3DataLoadStrategy
    class RayHdfsDataLoadStrategy
    class DefaultLocalDataLoadStrategy
    class DefaultS3DataLoadStrategy
    class DefaultHdfsDataLoadStrategy

    class DJDataset {
        <<abstract>>
        +process()
    }
    class RayDataset {
        +process()
        +preprocess_dataset()
    }

    class BaseExecutor {
        <<abstract>>
        +run()
    }
    class DefaultExecutor
    class RayExecutor
    class PartitionedRayExecutor

    class BaseExporter {
        <<abstract>>
        +export()
    }
    class Exporter
    class RayExporter

    class Analyzer {
        +run()
    }

    DataLoadStrategyRegistry --> DataLoadStrategy : selects
    DataLoadStrategy <|-- RayLocalJsonDataLoadStrategy
    DataLoadStrategy <|-- RayS3DataLoadStrategy
    DataLoadStrategy <|-- RayHdfsDataLoadStrategy
    DataLoadStrategy <|-- DefaultLocalDataLoadStrategy
    DataLoadStrategy <|-- DefaultS3DataLoadStrategy
    DataLoadStrategy <|-- DefaultHdfsDataLoadStrategy

    DataLoadStrategy --> DJDataset : produces
    DJDataset <|-- RayDataset
    RayDataset --> RayDataset : preprocess_dataset()

    BaseExecutor <|-- DefaultExecutor
    BaseExecutor <|-- RayExecutor
    BaseExecutor <|-- PartitionedRayExecutor

    BaseExporter <|-- Exporter
    BaseExporter <|-- RayExporter

    DefaultExecutor --> Exporter : uses
    RayExecutor --> RayExporter : uses
    PartitionedRayExecutor --> RayExporter : uses

    DJDataset --> BaseExecutor : processed by
    BaseExecutor --> BaseExporter : exports with
    Analyzer --> DJDataset : analyzes
```

**Sources:** [data_juicer/core/data/load_strategy.py:76-141](), [data_juicer/core/data/load_strategy.py:167-176](), [data_juicer/core/data/load_strategy.py:200-208](), [data_juicer/core/data/load_strategy.py:800-808](), [data_juicer/core/data/load_strategy.py:840-848](), [data_juicer/core/data/load_strategy.py:880-888](), [data_juicer/core/data/load_strategy.py:917-924](), [data_juicer/core/data/ray_dataset.py:103-111](), [data_juicer/core/data/ray_dataset.py:186-196](), [data_juicer/core/data/ray_dataset.py:92-95](), [data_juicer/core/executor/base.py:1-20](), [data_juicer/core/executor/default_executor.py:29-35](), [data_juicer/core/executor/ray_executor_partitioned.py:149-159](), [data_juicer/core/exporter.py:15-30](), [data_juicer/core/ray_exporter.py:15-42](), [data_juicer/core/analyzer.py:25-34]()

---

