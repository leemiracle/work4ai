<!-- source: DeepWiki mcp.deepwiki.com · repo google/flax · page 4 Training Infrastructure · fetched 2026-11-17 -->

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api_reference/flax.training.rst](docs/api_reference/flax.training.rst)
- [flax/__init__.py](flax/__init__.py)
- [flax/core/partial_eval.py](flax/core/partial_eval.py)
- [flax/jax_utils.py](flax/jax_utils.py)
- [flax/testing/__init__.py](flax/testing/__init__.py)
- [flax/testing/benchmark.py](flax/testing/benchmark.py)
- [flax/training/__init__.py](flax/training/__init__.py)
- [flax/training/common_utils.py](flax/training/common_utils.py)

</details>



## Purpose and Scope

This section provides an overview of Flax training utilities shared by both the Linen and NNX APIs, covering state management, optimizers, checkpoints, distributed helpers, metrics, and logging. As a parent page, this document outlines the high-level architecture and points to dedicated child pages for deep technical details.

Sources: [flax/jax_utils.py:15-184](), [flax/training/common_utils.py:15-108]()

---

## 4.1 TrainState and Optimization

Flax provides standard abstractions for tracking training progress, parameters, and optimizer states. For Linen models, `TrainState` encapsulates the step count, model parameters, apply function, and optimizer state (integrated with Optax). For NNX models, `nnx.Optimizer` handles state updates natively via reference semantics. Additionally, training pipelines frequently incorporate exponential moving average (EMA) of weights, early stopping logic, and dynamic loss scaling for mixed-precision training.

For details, see [TrainState and Optimization](#4.1).

```mermaid
graph TD
    subgraph "Optimization Components"
        TS["TrainState(flax/training/train_state.py)"] --> Opt["Optax Integration"]
        OptNC["nnx.Optimizer(flax/nnx)"] --> Optax["optax.GradientTransformation"]
    end
    
    subgraph "Utilities"
        ES["EarlyStopping"]
        EMA["Exponential Moving Average"]
    end
    
    TS --> ES
    TS --> EMA
```

Sources: [docs/api_reference/flax.training.rst:35-50]()

---

## 4.2 Checkpointing with Orbax

State persistence during and after training is managed through a robust checkpointing infrastructure that supports both legacy mechanisms and modern Orbax integration. Checkpoint systems handle saving and restoring nested PyTrees, multiprocess arrays across distributed cluster environments, and automated retention policies (keeping the top $N$ checkpoints or intervals).

For details, see [Checkpointing with Orbax](#4.2).

```mermaid
graph TD
    subgraph "Checkpoint System"
        SC["save_checkpoint()"] --> OCP["orbax.checkpoint.Checkpointer"]
        RC["restore_checkpoint()"] --> OCP
        MP["save_checkpoint_multiprocess()"] --> GDA["GlobalAsyncCheckpointManager"]
    end
    
    OCP --> HND["ocp.PyTreeCheckpointHandler"]
```

Sources: [docs/api_reference/flax.training.rst:5-21]()

---

## 4.3 Distributed Training Utilities

To facilitate multi-device data-parallel training (via `jax.pmap` or multi-host setups), Flax provides helpers in `jax_utils` and `common_utils`. These utilities manage array replication (`replicate`, `unreplicate`), local device sharding (`shard`, `shard_prng_key`), metric gathering (`get_metrics`), and eager device prefetching (`prefetch_to_device`) to overlap host data loading with device compute.

For details, see [Distributed Training Utilities](#4.3).

```mermaid
graph TD
    subgraph "Distributed Training Utilities"
        JU["flax.jax_utils"] --> REP["replicate()"]
        JU --> PREF["prefetch_to_device()"]
        CU["flax.training.common_utils"] --> SHARD["shard()"]
        CU --> MET["get_metrics()"]
    end
```

Sources: [flax/jax_utils.py:34-184](), [flax/training/common_utils.py:26-88]()

---

## 4.4 Metrics and Logging

Model monitoring and experiment tracking rely on serialization tools and event loggers. Flax incorporates the TensorBoard `SummaryWriter` wrapper alongside file system abstractions (`flax.io`) supporting local disks and cloud storage buckets. These primitives streamline the logging of scalars, histograms, images, text, and hyperparameter dictionaries during training loops.

For details, see [Metrics and Logging](#4.4).

```mermaid
graph TD
    subgraph "Logging Infrastructure"
        SW["SummaryWriter(flax.metrics.tensorboard)"] --> TB["TensorBoard Event Files"]
        IO["flax.io"] --> GFILE["Cloud & Local File System Abstraction"]
    end
```

Sources: [flax/testing/benchmark.py:35-43]()

---

