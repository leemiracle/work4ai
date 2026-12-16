<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DRPO/README.md](DRPO/README.md)
- [DRPO/config.yaml](DRPO/config.yaml)
- [FlowDPPO/README.md](FlowDPPO/README.md)
- [README.md](README.md)
- [examples/unified_model/hi3_vllmomni.yaml](examples/unified_model/hi3_vllmomni.yaml)
- [unirl/models/qwen3/ar.py](unirl/models/qwen3/ar.py)
- [unirl/train/backend/fsdp.py](unirl/train/backend/fsdp.py)
- [unirl/train/fsdp_utils.py](unirl/train/fsdp_utils.py)
- [unirl/train/inject.py](unirl/train/inject.py)
- [unirl/trainer/base.py](unirl/trainer/base.py)
- [unirl/trainer/pe.py](unirl/trainer/pe.py)
- [unirl/trainer/unified_model.py](unirl/trainer/unified_model.py)
- [unirl/types/media_preview.py](unirl/types/media_preview.py)
- [unirl/types/rollout_req.py](unirl/types/rollout_req.py)
- [unirl/types/rollout_resp.py](unirl/types/rollout_resp.py)
- [unirl/utils/__init__.py](unirl/utils/__init__.py)
- [unirl/utils/wandb_logger.py](unirl/utils/wandb_logger.py)

</details>



This page provides definitions for the core technical terms, domain concepts, and abbreviations used throughout the UniRL codebase.

## System Architecture Concepts

### 1. Core RL Loop (Rollout-Reward-Advantage-Train)
The central orchestration cycle of the framework. It consists of five distinct phases coordinated by the `BaseTrainer`:
1.  **Rollout**: Generating samples using the policy model via a `BaseRolloutEngine`.
2.  **Reward**: Scoring samples using a `RewardService`.
3.  **Advantage**: Computing advantages (e.g., GRPO/PPO) on the driver side.
4.  **Train**: Updating model weights using a `TrainStack`.
5.  **Sync**: Synchronizing updated weights back to remote rollout workers.

### 2. DevicePool
The abstraction for distributed resource management. It manages a set of Ray workers (one per GPU) and handles the placement of `Remote` objects across the cluster.
*   **Code Pointer**: `DevicePool` in [unirl/distributed/group/device_pool.py]() (referenced in [unirl/trainer/base.py:75-82]()).

### 3. Remote / Handle
*   **Remote**: A class that lives on one or more Ray workers in the `DevicePool`.
*   **Handle**: The driver-side proxy used to dispatch methods to `Remote` objects. It supports various dispatch modes like `BROADCAST` and `DP_SCATTER`.
*   **Code Pointer**: `Remote` in [unirl/distributed/group/remote.py](); `Handle` in [unirl/distributed/group/dispatch.py]().

### 4. Bundle / Pipeline / Stage
The "Model Contract" used to wrap different model families:
*   **Bundle**: Owns the raw model weights and handles loading (e.g., `HunyuanImage3Bundle`).
*   **Pipeline**: Composes multiple stages into a functional generation flow (e.g., `HunyuanImage3Pipeline`).
*   **Stage**: A single functional unit of the model (e.g., `DiffusionStage`, `ARStage`).
*   **Code Pointer**: [unirl/models/hunyuan_image3/bundle.py:51-60](); [unirl/models/hunyuan_image3/pipeline.py:69-70]().

---

## Data Structures

### 5. RolloutReq / RolloutResp
The standardized "on-wire" containers for RL data.
*   **RolloutReq**: Carries input prompts (`primitives`), sampling parameters, and the $\sigma$ schedule.
*   **RolloutResp**: Carries the generated results organized into **Tracks**.
*   **Code Pointer**: `RolloutReq` in [unirl/types/rollout_req.py:66-92](); `RolloutResp` in [unirl/types/rollout_resp.py]().

### 6. Track
A coherent slice of a rollout representing one modality or lifecycle stage (e.g., an "ar" track for text followed by an "image" track for diffusion). Tracks form a fan-out tree linked by `parent_ids`.
*   **Code Pointer**: `RolloutTrack` in [unirl/types/rollout_resp.py:72-104]().

### 7. Segment (TextSegment / LatentSegment)
The mathematical representation of a generated sample within a Track.
*   **TextSegment**: Varlen tokens, log-probs, and `cu_seqlens` for AR models.
*   **LatentSegment**: Diffusion latents ($x_0, x_t$) and noise indices.
*   **Code Pointer**: `Segment` in [unirl/types/segments.py]().

---

## Distributed Runtime & Memory

### 8. TransferQueue (TQ) / Mooncake
A high-performance RDMA-based transport backend used to move large tensors (like latents) between rollout workers and the training mesh without going through the Ray object store.
*   **Code Pointer**: `init_transfer_queue` in [unirl/trainer/base.py:14-49]().

### 9. Colocate Memory Dance (Onload/Offload)
A memory management strategy where FSDP training states (optimizer/grads) are offloaded to CPU during the rollout phase to make room for inference engines, and then onloaded back to GPU for the training phase.
*   **Code Pointer**: `fsdp_offload` and `fsdp_onload` in [unirl/train/fsdp_utils.py:169-184](); usage in `UnifiedModelTrainer` [unirl/trainer/unified_model.py:152-158]().

---

## Algorithms & Training

### 10. TrainStack
The object that manages the "Optimizer half" of the RL loop. It handles mini-batching, gradient accumulation, and the algorithm-specific loss computation.
*   **Code Pointer**: `TrainStack` in [unirl/train/stack.py]().

### 11. FSDPBackend
Wraps the model with PyTorch Fully Sharded Data Parallel (FSDP) and manages LoRA/NFT injection, optimizers, and schedulers.
*   **Code Pointer**: `FSDPBackend` in [unirl/train/backend/fsdp.py:57-190]().

### 12. NFT (Non-Freezing Training / DiffusionNFT)
A specific parameter-efficient fine-tuning (PEFT) method involving dual-adapter EMA (an "active" adapter and a "shadow/old" adapter).
*   **Code Pointer**: `inject_nft` in [unirl/train/inject.py:50](); `nft_state_dict` in [unirl/train/fsdp_utils.py:122-138]().

---

## Visual Glossary: Space Mapping

### Diagram 1: Natural Language to Code Entity Mapping (The RL Loop)
This diagram maps the conceptual phases of the RL loop to the specific classes and methods that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["1. Generate Samples"]
        B["2. Calculate Rewards"]
        C["3. Compute Advantages"]
        D["4. Update Weights"]
        E["5. Sync Weights"]
    end

    subgraph "Code Entity Space"
        A1["BaseRolloutEngine.generate()"]
        B1["RewardService.score_and_attach()"]
        C1["RolloutTrack.compute_advantages()"]
        D1["TrainStack.train_track()"]
        E1["WeightSync.sync()"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
    E -.-> E1

    A1 --> B1
    B1 --> C1
    C1 --> D1
    D1 --> E1
    E1 --> A1
```
**Sources**: [unirl/trainer/pe.py:8-15](), [unirl/trainer/unified_model.py:37-46](), [unirl/utils/wandb_logger.py:85-92]().

### Diagram 2: Model Hierarchy Mapping
This diagram shows how conceptual model components map to the "Bundle/Pipeline/Stage" contract.

```mermaid
graph LR
    subgraph "Conceptual Component"
        ModelWeights["Model Weights"]
        InferenceLogic["Inference Logic"]
        FunctionalBlock["Functional Block"]
    end

    subgraph "Code Entity"
        Bundle["HunyuanImage3Bundle"]
        Pipeline["HunyuanImage3Pipeline"]
        Stage["DiffusionStage / ARStage"]
    end

    ModelWeights --> Bundle
    InferenceLogic --> Pipeline
    FunctionalBlock --> Stage

    Bundle -- "materialize()" --> FSDP["FSDPBackend"]
    Pipeline -- "contains" --> Stage
    Stage -- "runs" --> SDE["FlowSDEStrategy"]
```
**Sources**: [unirl/models/hunyuan_image3/bundle.py](), [unirl/models/hunyuan_image3/pipeline.py](), [unirl/train/backend/fsdp.py:90-137](), [examples/unified_model/hi3_vllmomni.yaml:46-72]().

---

## Metrics & Observability

### 13. PhaseTimer
A utility that tracks wall-clock time for each phase of the RL loop (e.g., `generate`, `reward`, `train`) to provide performance attribution in W&B.
*   **Code Pointer**: `PhaseTimer` in [unirl/utils/wandb_logger.py:43-80](); `install_phase_timing` in [unirl/utils/wandb_logger.py:95-144]().

### 14. MediaPreview
A container for images and videos generated during rollout, used for visual logging in W&B.
*   **Code Pointer**: `MediaPreview` in [unirl/types/media_preview.py:25-85]().

---

**Sources**:
*   [unirl/trainer/base.py]()
*   [unirl/trainer/unified_model.py]()
*   [unirl/trainer/pe.py]()
*   [unirl/train/backend/fsdp.py]()
*   [unirl/train/fsdp_utils.py]()
*   [unirl/types/rollout_req.py]()
*   [unirl/types/rollout_resp.py]()
*   [unirl/utils/wandb_logger.py]()
*   [unirl/types/media_preview.py]()