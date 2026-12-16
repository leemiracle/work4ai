<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 9 Distributed Execution and Workers · fetched 2026-11-22 -->

# Distributed Execution and Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/models/base.py](src/verl_vla/models/base.py)
- [src/verl_vla/train_cluster/env_loop.py](src/verl_vla/train_cluster/env_loop.py)
- [src/verl_vla/trainer/sac/sac_ray_trainer.py](src/verl_vla/trainer/sac/sac_ray_trainer.py)
- [src/verl_vla/trainer/sft/__init__.py](src/verl_vla/trainer/sft/__init__.py)
- [src/verl_vla/trainer/sft/sft_ray_trainer.py](src/verl_vla/trainer/sft/sft_ray_trainer.py)
- [src/verl_vla/utils/data.py](src/verl_vla/utils/data.py)
- [src/verl_vla/workers/config/actor.py](src/verl_vla/workers/config/actor.py)
- [src/verl_vla/workers/config/rollout.py](src/verl_vla/workers/config/rollout.py)
- [src/verl_vla/workers/engine/engine_workers.py](src/verl_vla/workers/engine/engine_workers.py)
- [src/verl_vla/workers/engine/sac/training_worker.py](src/verl_vla/workers/engine/sac/training_worker.py)
- [src/verl_vla/workers/engine/sft/training_worker.py](src/verl_vla/workers/engine/sft/training_worker.py)
- [src/verl_vla/workers/env/env_worker.py](src/verl_vla/workers/env/env_worker.py)
- [src/verl_vla/workers/rollout/hf_rollout.py](src/verl_vla/workers/rollout/hf_rollout.py)
- [src/verl_vla/workflows/config/rollout/rollout.yaml](src/verl_vla/workflows/config/rollout/rollout.yaml)
- [tests/utils/test_progress_counts.py](tests/utils/test_progress_counts.py)

</details>



The `verl-vla` framework utilizes a distributed worker architecture to scale VLA (Vision-Language-Action) model training and inference. By leveraging Ray for orchestration and PyTorch FSDP for model sharding, the system separates concerns between model updates (Training Workers) and environment interaction (Rollout Workers).

The core of this architecture is the **two-mesh design**, which allows the system to efficiently handle large-scale models by either colocating Actor and Rollout resources or deploying them on separate device meshes to optimize throughput.

### System Architecture Overview

The following diagram illustrates how high-level system components map to specific code entities within the distributed worker infrastructure.

**Worker Entity Mapping**
```mermaid
graph TD
    subgraph "Distributed Worker Space"
        A["Actor/Rollout Worker"] --> VARW["VLAActorRolloutRefWorker"]
        T["Training Logic"] --> STW["SACTrainingWorker"]
        T --> SFTW["SFTTrainingWorker"]
        R["Inference Logic"] --> HFR["HFRollout"]
    end

    subgraph "Code Entities"
        VARW -- "inherits" --> ARRW["ActorRolloutRefWorker (verl)"]
        STW -- "manages" --> SRP["SACReplayPool"]
        HFR -- "uses" --> VFE["VLAFSDPEngine"]
    end

    subgraph "File Locations"
        VARW_F["engine_workers.py"]
        STW_F["sac/training_worker.py"]
        SFTW_F["sft/training_worker.py"]
        HFR_F["hf_rollout.py"]
    end

    VARW --- VARW_F
    STW --- STW_F
    SFTW --- SFTW_F
    HFR --- HFR_F
```
**Sources:** [src/verl_vla/workers/engine/engine_workers.py:55-66](), [src/verl_vla/workers/engine/sac/training_worker.py:37-54](), [src/verl_vla/workers/engine/sft/training_worker.py:27-36](), [src/verl_vla/workers/rollout/hf_rollout.py:34-56]().

---

### Actor and Rollout Workers

The `VLAActorRolloutRefWorker` is the primary entry point for distributed model execution [src/verl_vla/workers/engine/engine_workers.py:55-56](). It acts as a container that can assume multiple roles—`actor`, `rollout`, or both—depending on the `TrainCluster` topology [src/verl_vla/workers/engine/engine_workers.py:75-78]().

*   **Actor Role:** Responsible for parameter updates using `SACTrainingWorker`, `SFTTrainingWorker`, or `FPOTrainingWorker` [src/verl_vla/workers/engine/engine_workers.py:48-52]().
*   **Rollout Role:** Responsible for generating actions and interacting with environment workers via `HFRollout` [src/verl_vla/workers/engine/engine_workers.py:153-157]().
*   **Two-Mesh Design:** The system supports switching the FSDP engine between training and rollout modes via `switch_to_rollout` and `switch_to_train` [src/verl_vla/workers/engine/engine_workers.py:105-112](). This allows for memory-efficient colocation where the same GPU resources are reused for both phases.

For a deep dive into the internal state transitions and the interaction between FSDP and HFRollout, see **[Actor and Rollout Workers](#9.1)**.

**Sources:** [src/verl_vla/workers/engine/engine_workers.py:115-170](), [src/verl_vla/train_cluster/env_loop.py:80-93]().

---

### Training Workers (SAC and SFT)

Training is partitioned into algorithm-specific workers that manage the optimization loop and data buffering.

| Worker Class | Algorithm | Key Responsibilities |
| :--- | :--- | :--- |
| `SACTrainingWorker` | Soft Actor-Critic | Manages `SACReplayPool`, critic/actor optimizers, auto-entropy tuning, and CQL/TD3+BC regularization [src/verl_vla/workers/engine/sac/training_worker.py:65-112](). |
| `SFTTrainingWorker` | Supervised Fine-Tuning | Handles standard SFT loss, EMA (Exponential Moving Average) weight tracking, and ACP prompt tagging [src/verl_vla/workers/engine/sft/training_worker.py:27-76](). |

These workers are registered in the `ACTOR_WORKER_REGISTRY` and instantiated by the `VLAActorRolloutRefWorker` during the `init_model` phase [src/verl_vla/workers/engine/engine_workers.py:48-52]().

**Sources:** [src/verl_vla/workers/engine/sac/training_worker.py:37-112](), [src/verl_vla/workers/engine/sft/training_worker.py:97-146]().

---

### Weight Synchronization and Checkpointing

In distributed settings, especially when Rollout and Actor meshes are separate, weights must be synchronized periodically. The system uses a `CheckpointEngine` to facilitate async weight streaming.

**Weight Update Workflow**
```mermaid
sequenceDiagram
    participant A as Actor Worker
    participant CE as CheckpointEngine
    participant R as Rollout Worker (HFRollout)

    A->>A: Perform Training Step
    A->>CE: save_checkpoint()
    CE-->>R: update_weights(weights_generator)
    Note over R: HFRollout.update_weights()
    R->>R: target_tensor.copy_(param)
```
**Sources:** [src/verl_vla/workers/rollout/hf_rollout.py:124-163](), [src/verl_vla/workers/engine/engine_workers.py:64]().

The `update_weights` method in `HFRollout` iterates through an async generator of parameters, stripping FSDP prefixes (e.g., `_fsdp_wrapped_module.`) to correctly map updated weights to the rollout model's `state_dict` [src/verl_vla/workers/rollout/hf_rollout.py:136-158]().

For details on the `NativePolicyFSDPCheckpointManager`, LoRA export, and ESI-aware saving, see **[Weight Synchronization and Checkpointing](#9.2)**.

---

### Configuration and Resource Management

Workers are configured via Hydra-based dataclasses. The `ActorConfig` and `RolloutConfig` define the hardware requirements (nodes, GPUs per node) and algorithmic hyperparameters.

*   **ActorConfig:** Defines `mini_batch_size`, `ema_decay`, and algorithm-specific configs like `SACConfig` or `SFTActorConfig` [src/verl_vla/workers/config/actor.py:35-38]().
*   **RolloutConfig:** Defines sampling parameters (`temperature`, `top_k`), `gpu_memory_utilization`, and whether to output critic values [src/verl_vla/workers/config/rollout.py:33-63]().

**Sources:** [src/verl_vla/workers/config/actor.py:42-133](), [src/verl_vla/workers/config/rollout.py:33-63]().

---

