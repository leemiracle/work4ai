<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 2 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/images/architecture.excalidraw](docs/_static/images/architecture.excalidraw)
- [docs/_static/images/architecture.png](docs/_static/images/architecture.png)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png](docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-training.png](docs/_static/images/pi05-libero-spatial-task2-fpo-training.png)
- [docs/framework-overview/architecture.md](docs/framework-overview/architecture.md)
- [docs/framework-overview/index.md](docs/framework-overview/index.md)
- [docs/framework-overview/model-integration.md](docs/framework-overview/model-integration.md)
- [docs/framework-overview/resource-and-configuration.md](docs/framework-overview/resource-and-configuration.md)
- [docs/framework-overview/train-cluster.md](docs/framework-overview/train-cluster.md)
- [docs/framework-overview/workflows-and-trainers.md](docs/framework-overview/workflows-and-trainers.md)
- [docs/reinforcement-learning/fpo/index.md](docs/reinforcement-learning/fpo/index.md)
- [docs/reinforcement-learning/fpo/pi05/index.md](docs/reinforcement-learning/fpo/pi05/index.md)
- [docs/reinforcement-learning/fpo/pi05/libero-spatial.md](docs/reinforcement-learning/fpo/pi05/libero-spatial.md)
- [docs/reinforcement-learning/index.md](docs/reinforcement-learning/index.md)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh)
- [src/verl_vla/train_cluster/cluster.py](src/verl_vla/train_cluster/cluster.py)
- [src/verl_vla/workflows/common/__init__.py](src/verl_vla/workflows/common/__init__.py)
- [src/verl_vla/workflows/common/collection.py](src/verl_vla/workflows/common/collection.py)
- [src/verl_vla/workflows/dagger.py](src/verl_vla/workflows/dagger.py)
- [src/verl_vla/workflows/train/recap/collect_data.py](src/verl_vla/workflows/train/recap/collect_data.py)
- [src/verl_vla/workflows/train/recap/compute_return.py](src/verl_vla/workflows/train/recap/compute_return.py)
- [src/verl_vla/workflows/train/recap/config.py](src/verl_vla/workflows/train/recap/config.py)
- [src/verl_vla/workflows/train/recap/train_policy.py](src/verl_vla/workflows/train/recap/train_policy.py)

</details>



The `verl-vla` framework is a unified cloud-edge post-training system designed for Vision-Language-Action (VLA) policies [README.md:5-13](). It bridges the gap between high-compute cloud GPU clusters and edge-side robot simulators or physical hardware by organizing resources into functional roles rather than physical locations [README.md:37-41]().

The architecture is built on three primary layers:
1.  **Workflows**: Define end-to-end procedures, managing the lifecycle of data and checkpoints between stages [README.md:30-31]().
2.  **Trainers**: Advance specific optimization algorithms (e.g., SFT, SAC, RECAP, FPO) [README.md:31-31]().
3.  **TrainCluster**: Orchestrates distributed workers across heterogeneous hardware for rollout, training, and evaluation [README.md:32-33]().

### System Hierarchy and Data Flow

The following diagram illustrates how high-level system components map to specific code entities and how data flows through the layered architecture.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Workflow Layer"
        WF["Workflow (e.g., vvla-train-fpo)"]
        HY["Hydra Config System"]
    end

    subgraph "Orchestration Layer"
        TC["TrainCluster Class"]
        RP["VLAResourcePoolManager"]
    end

    subgraph "Worker Layer"
        RW["VLAActorRolloutRefWorker"]
        TW["SACTrainingWorker / FPORayTrainer"]
        EW["EnvWorker"]
        EL["EnvLoop"]
    end

    subgraph "Model & Environment"
        MA["Model Adapter (ACT, PI0.5, GR00T)"]
        BE["BaseEnv / Simulator Backend"]
    end

    WF --> TC
    HY -.-> WF
    TC --> RP
    TC --> RW
    TC --> TW
    TC --> EL
    EL --> EW
    RW --> MA
    EW --> BE
```
**Sources:** [README.md:30-35](), [src/verl_vla/train_cluster/cluster.py:82-100](), [src/verl_vla/train_cluster/cluster.py:125-150](), [README.md:95-100]()

---

### Distributed Orchestration: TrainCluster
The `TrainCluster` abstraction is the foundation of the framework's distributed execution. It organizes resources into specific topologies—such as `actor`, `env-actor-rollout`, `env-rollout`, and `env-only`—allowing the same workflow to run on a single machine or across a multi-node cluster [src/verl_vla/train_cluster/cluster.py:85-98]().

It provides a unified API for:
*   **Interaction**: `rollout()` and trajectory collection via `EnvLoop` [src/verl_vla/train_cluster/cluster.py:93]().
*   **Optimization**: `train()` and `update_weights()` for policy improvement [src/verl_vla/train_cluster/cluster.py:93]().
*   **Management**: `load_checkpoint()` and `save_checkpoint()` via `CheckpointHelper` [src/verl_vla/train_cluster/cluster.py:95]().

For details, see [TrainCluster](#2.1).

**Sources:** [src/verl_vla/train_cluster/cluster.py:82-121](), [README.md:39-45]()

---

### Execution Patterns: Workflows and Trainers
`verl-vla` separates **what** to run (Workflows) from **how** to update models (Trainers). This allows developers to compose complex, multi-stage procedures like RECAP or FPO without rebuilding the execution stack [README.md:84-88](). For example, the FPO workflow uses Monte Carlo sampling of flow-matching losses to update the policy [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:82-88]().

| Component | Role | Examples |
| :--- | :--- | :--- |
| **Workflow** | End-to-end procedure & lifecycle | `vvla-dagger`, `vvla-train-recap`, `vvla-train-fpo` |
| **Trainer** | Algorithm implementation | `RobRaySFTTrainer`, `FPORayTrainer` |
| **CLI** | Entrypoint to workflows | `vvla-train-sft`, `vvla-train-fpo` |

For details, see [Workflows and Trainers](#2.2).

**Sources:** [README.md:30-35](), [src/verl_vla/workflows/train/recap/collect_data.py:42-62](), [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:27-38]()

---

### Model and Environment Adapters
To maintain flexibility, the framework uses a trainable wrapper pattern for models and a standardized lifecycle for environments.

*   **Model Adapters**: Preserve upstream-native implementations (e.g., ACT, PI0.5, GR00T) while exposing a consistent interface for FSDP training and rollout [README.md:95-98](), [README.md:102-105]().
*   **Environment Workers**: Abstract the differences between simulators like LIBERO and Isaac Lab Arena, or real robots like Piper, through a shared observation-action contract [README.md:98-98](), [src/verl_vla/workers/env/env_worker.py:1-50]().

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        N1["VLA Policy"]
        N2["Simulator"]
        N3["Distributed Training"]
    end

    subgraph "Code Entity Space"
        C1["TrainableVLAModelBase"]
        C2["BaseEnv / EnvWorker"]
        C3["TrainCluster / RayWorkerGroup"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3
```
**Sources:** [README.md:95-105](), [src/verl_vla/train_cluster/cluster.py:27-28]()

---

### Resource and Configuration System
The framework utilizes a hierarchical Hydra-based configuration system. This system manages GPU/CPU placement, Ray resource labels, and cluster composition via YAML files [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh:11-24](). It ensures that experiments are reproducible by combining verified environments with minimal launchers and documentation [README.md:88-91]().

For details, see [Resource and Configuration System](#2.3).

**Sources:** [README.md:88-91](), [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh:11-24](), [src/verl_vla/train_cluster/config.py:34-40]()

---

