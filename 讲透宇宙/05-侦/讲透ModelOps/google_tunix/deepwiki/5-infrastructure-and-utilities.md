<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · page 5 Infrastructure and Utilities · fetched 2026-11-28 -->

# Infrastructure and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rl/grpo/gsm8k/configs/gemma2_2b.yaml](examples/rl/grpo/gsm8k/configs/gemma2_2b.yaml)
- [tests/cli/config_test.py](tests/cli/config_test.py)
- [tests/sft/metrics_logger_test.py](tests/sft/metrics_logger_test.py)
- [tests/sft/profiler_test.py](tests/sft/profiler_test.py)
- [tests/sft/progress_bar_test.py](tests/sft/progress_bar_test.py)
- [tunix/cli/base_config.yaml](tunix/cli/base_config.yaml)
- [tunix/cli/config.py](tunix/cli/config.py)
- [tunix/cli/grpo_main.py](tunix/cli/grpo_main.py)
- [tunix/sft/metrics_logger.py](tunix/sft/metrics_logger.py)
- [tunix/sft/profiler.py](tunix/sft/profiler.py)
- [tunix/sft/progress_bar.py](tunix/sft/progress_bar.py)

</details>



## Overview

The infrastructure and utilities package in Tunix provides foundational supporting systems that underpin all model training, evaluation, and inference workflows. These modules handle distributed execution topologies, logging and observability, data streaming and tokenization, and command-line configuration management. 

By centralizing these concerns, Tunix maintains a clean separation between core algorithmic logic (such as SFT, reinforcement learning, and distillation) and execution plumbing. For detailed documentation on specific child components, consult the dedicated child pages linked below.

```mermaid
graph TB
    subgraph "Infrastructure Subsystems"
        DIST["Distributed Training & Sharding<br/>tunix/utils/mesh.py"]
        METRICS["Metrics, Logging & Checkpointing<br/>tunix/sft/metrics_logger.py"]
        DATA["Data Pipeline & Tokenization<br/>tunix/cli/utils/data.py"]
        CLI["CLI & Model Configuration<br/>tunix/cli/config.py"]
    end

    subgraph "Execution Consumers"
        SFT["PeftTrainer"]
        RL["GrpoLearner / GRPOLearner"]
        DISTILL["DistillationTrainer"]
    end

    DIST --> SFT
    DIST --> RL
    METRICS --> SFT
    METRICS --> RL
    METRICS --> DISTILL
    DATA --> SFT
    DATA --> RL
    CLI --> SFT
    CLI --> RL
    CLI --> DISTILL
```
Sources: [tunix/cli/config.py:34-39](), [tunix/cli/grpo_main.py:39-40]()

---

## 5.1 Distributed Training and Sharding

Tunix leverages JAX's native sharding and mesh abstractions to scale model training and inference across single-host accelerators and multi-node TPU/GPU clusters. This layer configures device topologies, maps model roles to specific logical meshes, and manages distributed parallel strategies including Fully Sharded Data Parallel (FSDP), Tensor Parallelism (TP), and Data Parallelism (DP).

For comprehensive details on mesh construction, role placement, dynamic PyTree resharding, MaxText interoperability, and Pathways integration, see [Distributed Training and Sharding](#5.1).

```mermaid
graph TB
    subgraph "Mesh & Topology Space"
        MESH_UTIL["jax.sharding.Mesh<br/>tunix/utils/mesh.py"]
        ROLE_MESH["role_to_mesh<br/>Role-based placement"]
    end

    subgraph "Strategy Space"
        FSDP["FSDP Sharding<br/>PartitionSpec('fsdp', None)"]
        TP["Tensor Parallelism<br/>PartitionSpec('fsdp', 'tp')"]
    end

    MESH_UTIL --> ROLE_MESH
    ROLE_MESH --> FSDP
    ROLE_MESH --> TP
```
Sources: [tunix/cli/config.py:38](), [examples/rl/grpo/gsm8k/configs/gemma2_2b.yaml:20-37]()

---

## 5.2 Metrics, Logging, and Checkpointing

Observability and state persistence are handled through a unified metrics logging backend, Orbax-based checkpoint managers, and profiling utilities. The metrics infrastructure supports multi-backend emission (TensorBoard, Weights & Biases, and Google-internal Clu) along with optional OpenTelemetry double-writing.

For complete documentation on metrics collection, system telemetry, MLPerf logging utilities, Orbax checkpoints, and profiling hooks, see [Metrics, Logging, and Checkpointing](#5.2).

```mermaid
graph TB
    subgraph "Logging & Telemetry Space"
        LOGGER["MetricsLogger<br/>tunix/sft/metrics_logger.py"]
        PROGRESS["ProgressBar<br/>tunix/sft/progress_bar.py"]
    end

    subgraph "Backend Space"
        TB["TensorboardBackend"]
        WANDB["WandbBackend"]
        OTEL["OpenTelemetry Gauges"]
    end

    LOGGER --> TB
    LOGGER --> WANDB
    LOGGER --> OTEL
    PROGRESS --> LOGGER
```
Sources: [tunix/sft/metrics_logger.py:34-38](), [tunix/sft/progress_bar.py:7-8]()

### 5.2.1 Performance Tracing (`tunix/perf`)

The `tunix/perf` package provides lightweight performance tracing primitives, metrics buffers, span management, and Perfetto-compatible trace exports for profiling execution bottlenecks.

For details on trace contexts and timeline writers, see [Metrics, Logging, and Checkpointing](#5.2).

```mermaid
graph TB
    subgraph "Performance Tracing"
        PERF_METRICS["perf.metrics<br/>Buffers & Spans"]
        PROFILER["Profiler<br/>tunix/sft/profiler.py"]
    end

    PROFILER --> PERF_METRICS
```
Sources: [tunix/cli/config.py:34](), [tunix/sft/profiler.py:45-46]()

---

## 5.3 Data Pipeline and Tokenization

Data ingestion and tokenization are managed via modular adapters supporting HuggingFace datasets, TFDS, and Grain pipelines. This subsystem handles chat template application, custom batching functions, translation/math dataset loaders, and a unified tokenizer adapter pattern.

For details on dataset builders, batch iterators, CLI data helpers, and tokenizer abstractions, see [Data Pipeline and Tokenization](#5.3).

```mermaid
graph TB
    subgraph "Data & Tokenization Space"
        DATA_LIB["data_lib.post_init_dataset<br/>tunix/cli/utils/data.py"]
        TOKENIZER["TokenizerAdapter<br/>SentencePiece / HF"]
    end

    DATA_LIB --> TOKENIZER
```
Sources: [tunix/cli/grpo_main.py:40](), [examples/rl/grpo/gsm8k/configs/gemma2_2b.yaml:38-46]()

---

## 5.4 CLI and Model Configuration System

The command-line interface and configuration framework process entrypoint scripts (`peft_main`, `grpo_main`, `ppo_main`), YAML configuration files, environment variable overrides (`T_`), and hyperparameter dataclasses. 

For comprehensive documentation on configuration precedence, `HyperParameters`, reward function dynamic loading, and CLI utility functions, see [CLI and Model Configuration System](#5.4).

```mermaid
graph TB
    subgraph "CLI & Config Space"
        HP["HyperParameters<br/>tunix/cli/config.py"]
        MAIN["GrpoPipeline<br/>tunix/cli/grpo_main.py"]
        YAML["Base Config<br/>tunix/cli/base_config.yaml"]
    end

    YAML --> HP
    HP --> MAIN
```
Sources: [tunix/cli/config.py:170-185](), [tunix/cli/grpo_main.py:43-66](), [tunix/cli/base_config.yaml:16-111]()

---

