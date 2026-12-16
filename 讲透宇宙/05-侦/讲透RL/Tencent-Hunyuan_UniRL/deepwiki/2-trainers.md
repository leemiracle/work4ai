<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 2 Trainers · fetched 2026-11-13 -->

# Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/trainer/README.md](unirl/trainer/README.md)
- [unirl/trainer/base.py](unirl/trainer/base.py)

</details>



The **Trainer** is the orchestration hub of the UniRL framework. It acts as the driver-side conductor that instantiates the distributed worker graph, manages the device topology, and executes the core RL loop: **rollout → reward → advantage → train → sync**.

While the mathematical logic for losses resides in `unirl/algorithms` and the model architectures in `unirl/models`, the Trainer is the single location where these subsystems are wired together. It owns **placement and sequencing**, ensuring that the rollout engine and training stack share the same model weights (the "shared-bundle" contract) and are placed correctly on the available hardware.

### Trainer Architecture and Code Entities

The following diagram illustrates the relationship between the driver-side Trainer and the remote entities it manages across the `DevicePool`.

**Trainer Orchestration Map**
```mermaid
graph TD
    subgraph "Driver Process (CPU)"
        A["BaseTrainer [unirl/trainer/base.py]"] --> B["DevicePool [unirl/distributed/group/device_pool.py]"]
        A --> C["UniRLWandBLogger [unirl/utils/wandb_logger.py]"]
        A --> D["PhaseTimer [unirl/utils/wandb_logger.py]"]
    end

    subgraph "Remote Worker Graph (GPU Mesh)"
        B --> E["RolloutEngine [unirl/rollout/base.py]"]
        B --> F["TrainStack [unirl/train/stack.py]"]
        B --> G["WeightSyncHandler [unirl/distributed/remote/weight_sync.py]"]
    end

    A -- "train_step()" --> E
    E -- "RolloutTrack" --> H["RewardService [unirl/reward/service.py]"]
    H -- "Advantages" --> F
    F -- "Grad Step" --> G
    G -- "Sync Weights" --> E
```
**Sources:** [unirl/trainer/base.py:52-108](), [unirl/trainer/README.md:9-25](), [unirl/trainer/README.md:39-45]()

---

### Shared Infrastructure: BaseTrainer

All domain-specific trainers inherit from `BaseTrainer` [unirl/trainer/base.py:52](). This base class handles the heavy lifting of distributed initialization and lifecycle management:

*   **DevicePool & Transport**: It initializes the `DevicePool` and bootstraps the `TransferQueue` (TQ) if the `transport_kind` is set to `transfer_queue` [unirl/trainer/base.py:74-82]().
*   **Buffer Reclamation**: It automatically wraps the `train_step` method to reclaim zero-copy RDMA buffers (via Mooncake) after every rollout, preventing memory leaks in high-throughput scenarios [unirl/trainer/base.py:112-134]().
*   **Observability**: It integrates the `UniRLWandBLogger` and `PhaseTimer` to provide standardized wall-clock attribution for every phase of the RL loop [unirl/trainer/base.py:102-108]().
*   **Checkpointing**: It provides the logic for saving and loading model states, optimizer states, and trainer progress, supporting both `full` and `adapter` (LoRA-only) save modes [unirl/trainer/README.md:58-70]().

For details on these core mechanisms, see [BaseTrainer: DevicePool, TransferQueue, and Checkpointing](#2.1).

---

### Domain-Specific Trainers

UniRL provides four specialized trainers, categorized by their model tracks and training requirements.

| Trainer | Tracks | Training Stack | Distinctive Feature |
| :--- | :---: | :--- | :--- |
| `DiffusionTrainer` | 1 | `TrainStack` | Manages FSDP-offload and DiffusionNFT EMA-adapter swapping [unirl/trainer/README.md:50](). |
| `ARTrainer` | 1 | `TrainStack` | Reference loop for Autoregressive models (LLMs) [unirl/trainer/README.md:50](). |
| `PETrainer` | 2 | Two `TrainStack`s | Prompt Enhancement; trains an AR model and a Diffusion model simultaneously [unirl/trainer/README.md:51](). |
| `UnifiedModelTrainer` | 2 | `UnifiedModelTrainStack` | Trains a single MoE backbone (e.g., HunyuanImage3) for both text and image tasks [unirl/trainer/README.md:52](). |

#### Diffusion and AR Trainers
The `DiffusionTrainer` and `ARTrainer` are single-track trainers used for standard RL post-training. The `DiffusionTrainer` specifically handles the complexity of Diffusion models, including SDE scheduling and the `DiffusionNFT` EMA dance required to maintain stable training.
For details, see [DiffusionTrainer and ARTrainer](#2.2).

#### Multi-Track Trainers (PE and Unified)
The `PETrainer` (Prompt Enhancement) manages two distinct models: an AR "enhancer" and a Diffusion "generator". It uses `propagate_rewards` to credit the AR model for the quality of the final generated image. The `UnifiedModelTrainer` is designed for architectures like HunyuanImage3, where a single backbone performs multiple modalities; it uses a `UnifiedModelTrainStack` to accumulate gradients from different loss heads into a single optimizer step.
For details, see [PETrainer and UnifiedModelTrainer](#2.3).

**Trainer-to-Code Entity Relationship**
```mermaid
classDiagram
    class BaseTrainer {
        +DevicePool pool
        +UniRLWandBLogger wandb_logger
        +_init_wandb()
        +_reset_transport_buffers()
    }
    class DiffusionTrainer {
        +DiffusionStage stage
        +DiffusionNFT nft_handler
    }
    class ARTrainer {
        +ARStage stage
    }
    class PETrainer {
        +ARStage ar_stage
        +DiffusionStage diff_stage
    }
    class UnifiedModelTrainer {
        +HunyuanImage3Bundle bundle
        +UnifiedModelTrainStack stack
    }

    BaseTrainer <|-- DiffusionTrainer
    BaseTrainer <|-- ARTrainer
    BaseTrainer <|-- PETrainer
    BaseTrainer <|-- UnifiedModelTrainer
```
**Sources:** [unirl/trainer/base.py:52](), [unirl/trainer/README.md:46-53]()

**Sources:**
- [unirl/trainer/base.py:14-148]()
- [unirl/trainer/README.md:1-126]()

---

