<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 7 Distributed Processing with Ray · fetched 2026-11-28 -->

# Distributed Processing with Ray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_juicer/core/data/dataset_builder.py](data_juicer/core/data/dataset_builder.py)
- [data_juicer/core/data/load_strategy.py](data_juicer/core/data/load_strategy.py)
- [data_juicer/core/data/ray_dataset.py](data_juicer/core/data/ray_dataset.py)
- [data_juicer/core/executor/base.py](data_juicer/core/executor/base.py)
- [data_juicer/core/preflight.py](data_juicer/core/preflight.py)
- [data_juicer/ops/deduplicator/ray_basic_deduplicator.py](data_juicer/ops/deduplicator/ray_basic_deduplicator.py)
- [data_juicer/ops/deduplicator/ray_bts_minhash_cpp_deduplicator.py](data_juicer/ops/deduplicator/ray_bts_minhash_cpp_deduplicator.py)
- [data_juicer/ops/deduplicator/ray_bts_minhash_deduplicator.py](data_juicer/ops/deduplicator/ray_bts_minhash_deduplicator.py)
- [data_juicer/ops/deduplicator/ray_document_deduplicator.py](data_juicer/ops/deduplicator/ray_document_deduplicator.py)
- [data_juicer/ops/deduplicator/ray_image_deduplicator.py](data_juicer/ops/deduplicator/ray_image_deduplicator.py)
- [data_juicer/ops/deduplicator/ray_video_deduplicator.py](data_juicer/ops/deduplicator/ray_video_deduplicator.py)
- [data_juicer/utils/ray_utils.py](data_juicer/utils/ray_utils.py)
- [demos/process_video_on_ray/configs/demo.yaml](demos/process_video_on_ray/configs/demo.yaml)
- [tests/core/data/test_dataset_builder.py](tests/core/data/test_dataset_builder.py)
- [tests/core/data/test_load_strategy.py](tests/core/data/test_load_strategy.py)
- [tests/core/data/test_ray_dataset.py](tests/core/data/test_ray_dataset.py)
- [tests/ops/test_base_op.py](tests/ops/test_base_op.py)
- [tests/utils/test_ray_utils.py](tests/utils/test_ray_utils.py)

</details>





This document covers Data-Juicer's distributed processing capabilities using [Ray](https://www.ray.io/), enabling multi-machine, large-scale data processing. For cluster setup and initialization details, see section [Ray Mode Overview](#7.1). For resource allocation strategies, see [Resource Management and Allocation](#7.2). For distributed deduplication algorithms, see [Distributed Deduplication](#7.3). For Ray-specific operator implementations, see [Ray-Specific Operators and Optimizations](#7.4).

For local (single-machine) processing, see [Executor Architecture](#5.2).

## Purpose and Scope

Ray mode enables Data-Juicer to process datasets across multiple machines in a distributed cluster. This document explains:

- The `RayExecutor` architecture and how it differs from `DefaultExecutor`.
- The `RayDataset` abstraction over `ray.data.Dataset`.
- Actor vs Task execution patterns for operators.
- Resource management across cluster nodes.
- Integration with Ray's distributed computing primitives.

This document focuses on the high-level architecture. Detailed resource allocation algorithms are covered in [Resource Management and Allocation](#7.2), distributed deduplication in [Distributed Deduplication](#7.3), and operator-specific implementations in [Ray-Specific Operators and Optimizations](#7.4).

## Execution Mode Comparison

Data-Juicer supports two primary execution modes, selected via the `executor_type` configuration parameter in `config.py` [data_juicer/config/config.py:155-160]():

| Aspect | DefaultExecutor | RayExecutor |
|--------|----------------|-------------|
| Configuration | `executor_type: 'default'` | `executor_type: 'ray'` or `'ray_partitioned'` |
| Execution | Single machine | Multi-machine cluster |
| Dataset Type | `NestedDataset` (HuggingFace) | `RayDataset` (ray.data.Dataset) |
| Parallelism | Multiprocessing (`num_proc`) | Ray actors/tasks across nodes |
| Operator Support | All operators | Filter, Mapper, Deduplicator, Pipeline |
| Checkpoint Support | Full checkpoint/resume | Supported in `ray_partitioned` mode |
| S3 Support | Via local filesystem | Native `ray.data` S3 integration |

Sources: [data_juicer/config/config.py:155-160](), [data_juicer/core/executor/ray_executor.py:44-54](), [data_juicer/core/data/ray_dataset.py:93-108]()

## Ray Integration Architecture

The following diagram bridges the high-level configuration to the underlying code entities:

### Ray System Mapping
```mermaid
graph TB
    subgraph "Entry Point"
        CFG["config.py<br/>executor_type: 'ray'"]
    end
    
    subgraph "Core Execution [Code Space]"
        Exec["RayExecutor<br/>[ray_executor.py]"]
        DS["RayDataset<br/>[ray_dataset.py]"]
        Builder["DatasetBuilder<br/>[dataset_builder.py]"]
    end
    
    subgraph "Ray Backend [Distributed Space]"
        RData["ray.data.Dataset"]
        RInit["initialize_ray()<br/>[ray_utils.py]"]
        RNodes["get_ray_nodes_info()<br/>[ray_utils.py]"]
    end

    CFG --> Exec
    Exec --> RInit
    Exec --> Builder
    Builder --> DS
    DS --> RData
    RInit --> RNodes
```

**Key Components:**

- **RayExecutor**: Main entry point for distributed execution, initializes Ray cluster [data_juicer/core/executor/ray_executor.py:44-54]().
- **initialize_ray()**: Connects to Ray cluster using `ray_address` from config [data_juicer/utils/ray_utils.py:23-48]().
- **RayDataset**: Wrapper around `ray.data.Dataset` implementing the `DJDataset` interface [data_juicer/core/data/ray_dataset.py:103-110]().
- **Ray Actors**: Stateful workers used for GPU-based operations and complex deduplication [data_juicer/core/data/ray_dataset.py:204-218]().
- **Ray Tasks**: Stateless workers for standard CPU-based transformations [data_juicer/core/data/ray_dataset.py:220-229]().

Sources: [data_juicer/core/executor/ray_executor.py:44-85](), [data_juicer/core/data/ray_dataset.py:93-108](), [data_juicer/utils/ray_utils.py:1-46]()

## RayExecutor Workflow

The `RayExecutor` follows a specific initialization and execution sequence:

```mermaid
flowchart TB
    Start([RayExecutor.run]) --> LoadData["datasetbuilder.load_dataset()<br/>[ray_executor.py:162]"]
    LoadData --> LoadOps["load_ops(cfg.process)<br/>[ray_executor.py:169]"]
    LoadOps --> DAG["_initialize_dag_execution()<br/>[ray_executor.py:172]"]
    DAG --> Process["dataset.process(ops)<br/>[ray_dataset.py:186]"]
    
    Process --> OpLoop{For each op}
    OpLoop --> RunOp["_run_single_op(op)<br/>[ray_dataset.py:191]"]
    
    RunOp --> Mapper["map_batches(op.process)<br/>[ray_dataset.py:204]"]
    RunOp --> Filter["map_batches(compute_stats)<br/>then filter(op.process)<br/>[ray_dataset.py:234]"]
    RunOp --> Dedup["op.run(dataset)<br/>[ray_dataset.py:304]"]
    
    Mapper --> NextOp{More ops?}
    Filter --> NextOp
    Dedup --> NextOp
    NextOp -->|Yes| OpLoop
    NextOp -->|No| Export["exporter.export(dataset)<br/>[ray_executor.py:206]"]
```

Sources: [data_juicer/core/executor/ray_executor.py:143-210](), [data_juicer/core/data/ray_dataset.py:186-192]()

## Operator Execution Patterns

### Mapper and Filter Execution
Mappers and Filters leverage `map_batches` for parallel processing. The system automatically decides between Actors and Tasks based on the operator's resource requirements [data_juicer/core/data/ray_dataset.py:204-229]().

- **Mapper**: Directly applies `op.process` or the operator class via `map_batches` [data_juicer/core/data/ray_dataset.py:204-233]().
- **Filter**: Executes in two phases:
    1. `compute_stats`: Generates metadata used for filtering [data_juicer/core/data/ray_dataset.py:234-272]().
    2. `filter`: Applies the actual predicate based on computed stats [data_juicer/core/data/ray_dataset.py:284-303]().

### Deduplicator Execution
Deduplicators in Ray mode (prefixed with `ray_`) often override the standard flow to implement specialized distributed algorithms like BTS Union-Find [data_juicer/core/data/ray_dataset.py:304-308](). These operators directly manage their own Ray Actors for stateful coordination. Examples include `RayDocumentDeduplicator` [data_juicer/ops/deduplicator/ray_document_deduplicator.py:13-24](), `RayImageDeduplicator` [data_juicer/ops/deduplicator/ray_image_deduplicator.py:30-38](), and `RayBTSMinHashDeduplicator` [data_juicer/ops/deduplicator/ray_bts_minhash_deduplicator.py:26-27]().

Sources: [data_juicer/core/data/ray_dataset.py:194-308](), [data_juicer/ops/deduplicator/ray_document_deduplicator.py:13-24](), [data_juicer/ops/deduplicator/ray_image_deduplicator.py:30-38](), [data_juicer/ops/deduplicator/ray_bts_minhash_deduplicator.py:26-27]()

## Streaming and Optimization

Data-Juicer implements several Ray-specific optimizations to handle foundation model datasets:

- **Streaming JSON Loading**: The `read_json_stream` function in `RayDataset` handles large JSONL files by setting an appropriate `block_size` for PyArrow, preventing "straddling object" errors [tests/core/data/test_ray_dataset.py:144-147](). This allows efficient processing of records that might span multiple blocks.
- **Subset Splitting**: Automatically splits large files into smaller chunks (e.g., 128MB) to maximize cluster utilization and reduce network overhead.
- **Auto-Parallelism**: The `calculate_ray_np` utility dynamically determines the optimal number of processes/actors based on cluster resource availability [data_juicer/core/data/ray_dataset.py:195]().

Sources: [data_juicer/core/data/ray_dataset.py:195](), [tests/core/data/test_ray_dataset.py:144-147]()

## Configuration and Quick Start

To enable Ray mode, users must install the `dist` dependencies and set the `executor_type` to `ray`.

```yaml
# demos/process_on_ray/configs/demo.yaml
project_name: 'ray-demo'
dataset_path: './demos/process_on_ray/data/demo-dataset.jsonl'
executor_type: 'ray'
ray_address: 'auto'
process:
  - alphanumeric_filter:
      min_ratio: 0.0
      max_ratio: 0.9
```

Sources: [demos/process_on_ray/configs/demo.yaml:1-18]()

## Distributed Components Summary

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Executor** | `RayExecutor` | Orchestrates the job, manages Ray lifecycle and exporters. |
| **Dataset** | `RayDataset` | Wraps `ray.data.Dataset`, handles operator mapping to Ray primitives. |
| **Tracer** | `RayTracer` | A remote Ray Actor that collects sample-level changes across the cluster. |
| **Exporter** | `RayExporter` | Handles distributed writes to local disk or S3. |

Sources: [data_juicer/core/executor/base.py:1-20](), [data_juicer/core/data/ray_dataset.py:93-108]()

---

