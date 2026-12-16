<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 5 Training Stack and FSDP Backend · fetched 2026-11-13 -->

# Training Stack and FSDP Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unirl/train/backend/fsdp.py](unirl/train/backend/fsdp.py)
- [unirl/train/fsdp_utils.py](unirl/train/fsdp_utils.py)
- [unirl/train/stack.py](unirl/train/stack.py)

</details>



The training subsystem in UniRL is responsible for the "optimizer half" of the RL loop. It manages model weights, gradient updates, and the orchestration of the training lifecycle. This system is divided into three primary layers: the **TrainStack** (the high-level driver), the **FSDPBackend** (the state and optimizer owner), and a set of **FSDP Utilities** (the distributed primitives).

### System Overview

The training architecture is designed to handle large-scale models using PyTorch Fully Sharded Data Parallel (FSDP). It supports advanced RL requirements such as multi-update mini-batching (replaying a rollout multiple times), gradient accumulation, and Exponential Moving Average (EMA) of weights.

#### Training Stack Architecture
The following diagram illustrates the relationship between the core training entities and their corresponding code implementations.

**Diagram: Training Entity Mapping**
```mermaid
graph TD
    subgraph "Logic Layer"
        TS["TrainStack"]
        SA["StageAlgorithm"]
    end

    subgraph "State Layer"
        FB["FSDPBackend"]
        OPT["Optimizer/Scheduler"]
        EMA["EMA/Shadow"]
    end

    subgraph "Infrastructure Layer"
        FU["FSDP Utilities"]
        DCP["Distributed Checkpoint (DCP)"]
    end

    TS -- "orchestrates" --> SA
    TS -- "triggers step" --> FB
    FB -- "owns" --> OPT
    FB -- "manages" --> EMA
    FB -- "uses" --> FU
    FU -- "wraps" --> DCP

    style TS stroke-width:2px
    style FB stroke-width:2px
```
Sources: [unirl/train/stack.py:156-166](), [unirl/train/backend/fsdp.py:57-64](), [unirl/train/fsdp_utils.py:15-16]()

---

### 5.1 TrainStack: Mini-batch Sequencing and Multi-update
The `TrainStack` acts as the primary driver for a single training track. It coordinates the `StageAlgorithm` (which computes losses) and the `FSDPBackend` (which applies updates). 

Key responsibilities include:
*   **Rollout Alignment**: Moving training inputs (segments, conditions, advantages) from CPU/Ray IPC memory to the GPU device [unirl/train/stack.py:134-154]().
*   **Multi-update Lifecycle**: Implementing the `train_track` loop, which partitions a rollout into mini-batches and updates the model multiple times per rollout while keeping a consistent $\pi_{old}$ anchor via `prepare_segment` [unirl/train/stack.py:8-22]().
*   **Micro-batching**: Executing gradient accumulation by slicing mini-batches into smaller micro-batches to fit into GPU memory [unirl/train/stack.py:23-31]().

For details, see [TrainStack: Mini-batch Sequencing and Multi-update](#5.1).

Sources: [unirl/train/stack.py:1-31](), [unirl/train/stack.py:156-200]()

---

### 5.2 FSDPBackend: Model Wrapping and Optimizer
The `FSDPBackend` is the "Source of Truth" for the model's trainable state. It handles the structural preparation of the model before training begins.

Key features include:
*   **Structural Injection**: Injecting LoRA adapters, DiffusionNFT adapters, or mirror EMA weights into the model before FSDP wrapping [unirl/train/backend/fsdp.py:98-137]().
*   **Optimizer Management**: Building and stepping the optimizer and learning rate scheduler. It includes logic to skip updates if non-finite gradients (NaN/Inf) are detected [unirl/train/backend/fsdp.py:161-171]().
*   **Memory Management**: Providing `fsdp_onload` and `fsdp_offload` methods to move parameters between GPU and CPU, which is critical for "colocate" deployment modes where rollout and training share the same GPU [unirl/train/backend/fsdp.py:270-282]().

For details, see [FSDPBackend: Model Wrapping, LoRA Injection, and Optimizer](#5.2).

Sources: [unirl/train/backend/fsdp.py:1-9](), [unirl/train/backend/fsdp.py:57-150]()

---

### 5.3 FSDP Utilities: State Dict and CPU Offload
The `fsdp_utils` layer provides low-level primitives for interacting with sharded FSDP models. These utilities ensure that complex operations like checkpointing and gradient clipping work correctly in a distributed environment.

Key utilities include:
*   **Distributed Checkpointing (DCP)**: Functions like `gather_state_dict` and `load_model_state_dict` use DCP to efficiently collect or broadcast full model weights across the training mesh [unirl/train/fsdp_utils.py:15-49]().
*   **FSDP-Safe Clipping**: `clip_grad_norm` provides a fallback mechanism for gradient clipping when standard PyTorch methods fail due to mixed DTensor/Tensor types or CPU offloading [unirl/train/fsdp_utils.py:140-166]().
*   **Adapter Export**: Specialized logic to extract only LoRA or NFT (shadow) weights for lightweight inference deployment [unirl/train/fsdp_utils.py:106-138]().

For details, see [FSDP Utilities: State Dict, Gradient Clipping, and CPU Offload](#5.3).

Sources: [unirl/train/fsdp_utils.py:1-10](), [unirl/train/fsdp_utils.py:140-184]()

---

### Training Control Flow
The interaction between these components during a single training step is summarized below:

**Diagram: Training Step Flow**
```mermaid
sequenceDiagram
    participant TS as TrainStack
    participant FB as FSDPBackend
    participant SA as StageAlgorithm
    participant FU as FSDPUtils

    TS->>TS: _align_track_to_model()
    TS->>SA: prepare_segment(anchor_π_old)
    loop Mini-Batches
        TS->>FB: zero_grad()
        loop Micro-Batches
            TS->>SA: compute_loss_and_backward()
        end
        TS->>FB: optimizer_step()
        FB->>FU: clip_grad_norm()
        FB->>FB: EMA update
    end
    TS->>FB: on_rollout_end()
```
Sources: [unirl/train/stack.py:8-31](), [unirl/train/backend/fsdp.py:214-250](), [unirl/train/fsdp_utils.py:140-145]()

---

