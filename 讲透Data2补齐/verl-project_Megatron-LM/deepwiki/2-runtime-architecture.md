<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/Megatron-LM · page 2 Runtime Architecture · fetched 2026-11-22 -->

# Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/bench/__init__.py](experimental/lite/examples/bench/__init__.py)
- [experimental/lite/megatron/lite/__init__.py](experimental/lite/megatron/lite/__init__.py)
- [experimental/lite/megatron/lite/primitive/modules/router.py](experimental/lite/megatron/lite/primitive/modules/router.py)
- [experimental/lite/megatron/lite/runtime/__init__.py](experimental/lite/megatron/lite/runtime/__init__.py)
- [experimental/lite/megatron/lite/runtime/backends/__init__.py](experimental/lite/megatron/lite/runtime/backends/__init__.py)
- [experimental/lite/megatron/lite/runtime/contracts/__init__.py](experimental/lite/megatron/lite/runtime/contracts/__init__.py)
- [experimental/lite/megatron/lite/runtime/contracts/config.py](experimental/lite/megatron/lite/runtime/contracts/config.py)
- [experimental/lite/megatron/lite/runtime/megatron_utils.py](experimental/lite/megatron/lite/runtime/megatron_utils.py)

</details>



The **Runtime Architecture** provides a unified execution layer that abstracts the complexities of distributed training, model lifecycle management, and hardware orchestration. By decoupling the training loop logic from specific model implementations, it allows the same training script to run across different backends (e.g., Megatron Lite, Megatron-Core, or reference bridges) with minimal changes.

## Runtime Tiers and Interface

All runtime implementations inherit from the `Runtime` abstract base class [experimental/lite/megatron/lite/runtime/backends/__init__.py:36-40](). The API is organized into three capability tiers, allowing backends to gradually opt-in to advanced features like Reinforcement Learning (RL) support.

### API Tiers
| Tier | Name | Required Methods | Purpose |
| :--- | :--- | :--- | :--- |
| **L1** | **Pretrain Ready** | `build_model`, `save_checkpoint`, `load_checkpoint`, `train_mode`, `eval_mode`, `forward_backward`, `zero_grad`, `optimizer_step`, `lr_scheduler_step` | Standard pretraining and SFT workflows. |
| **L2** | **RL Ready** | `export_weights` | Enables RL frameworks to extract weights for inference engines. |
| **L3** | **RL Best** | `to` | Enables GPU memory reclamation by offloading model/optimizer states to CPU. |

Sources: [experimental/lite/megatron/lite/runtime/backends/__init__.py:6-21](), [experimental/lite/megatron/lite/runtime/backends/__init__.py:42-154]()

## Configuration and Factory

The runtime is instantiated via a hierarchical configuration system. Users define a `RuntimeConfig`, which specifies the desired backend and its specific parameters.

### Configuration Entities
*   **`RuntimeConfig`**: The top-level entry point containing the backend name and the path to HuggingFace weights [experimental/lite/megatron/lite/runtime/contracts/config.py:73-86]().
*   **`ParallelConfig`**: Defines the 5D parallelism strategy (TP, PP, DP, CP, EP) and VPP (Virtual Pipeline Parallelism) [experimental/lite/megatron/lite/runtime/contracts/config.py:22-35]().
*   **`OptimizerConfig`**: A stable schema for Adam/AdamW parameters, gradient clipping, and LR scheduling, aligned with VERL requirements [experimental/lite/megatron/lite/runtime/contracts/config.py:38-71]().

### Backend Registration
Backends are managed via a central `RUNTIME_REGISTRY` [experimental/lite/megatron/lite/runtime/backends/__init__.py:175-179](). New backends can be added at runtime using `register_runtime` [experimental/lite/megatron/lite/runtime/__init__.py:31-43]().

### Code Entity Mapping: Configuration to Factory
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCfg["User Configuration"]
        Factory["Runtime Factory"]
        Inst["Active Backend Instance"]
    end

    subgraph "Code Entity Space"
        RTC["RuntimeConfig"]
        CR["create_runtime()"]
        RR["RUNTIME_REGISTRY"]
        MLR["MegatronLiteRuntime"]
        BR["BridgeRuntime"]
    end

    UserCfg --> RTC
    RTC -- "backend='mlite'" --> CR
    Factory --> CR
    CR -- "imports via" --> RR
    RR -- "mlite" --> MLR
    RR -- "bridge" --> BR
    MLR --> Inst
    BR --> Inst
```
Sources: [experimental/lite/megatron/lite/runtime/__init__.py:46-50](), [experimental/lite/megatron/lite/runtime/backends/__init__.py:175-179](), [experimental/lite/megatron/lite/runtime/contracts/config.py:73-86]()

## Lifecycle of a Training Session

A typical training session follows a structured lifecycle, orchestrated by the `Runtime` methods. The `ModelHandle` serves as an opaque token representing the model and optimizer state across these calls [experimental/lite/megatron/lite/runtime/contracts/handle.py]().

1.  **Initialization**: `create_runtime(cfg)` loads the backend code.
2.  **Model Building**: `rt.build_model()` initializes the model architecture and parallel state, returning a `ModelHandle` [experimental/lite/megatron/lite/runtime/backends/__init__.py:47-55]().
3.  **Weight Loading**: `rt.load_checkpoint(handle, path)` populates the model with weights [experimental/lite/megatron/lite/runtime/backends/__init__.py:61]().
4.  **Training Step**:
    *   `rt.zero_grad(handle)`: Clears gradients [experimental/lite/megatron/lite/runtime/backends/__init__.py:101]().
    *   `rt.forward_backward(handle, data, loss_fn)`: Orchestrates micro-batching and gradient accumulation [experimental/lite/megatron/lite/runtime/backends/__init__.py:74-84]().
    *   `rt.optimizer_step(handle)`: Synchronizes gradients and updates weights [experimental/lite/megatron/lite/runtime/backends/__init__.py:104-110]().
    *   `rt.lr_scheduler_step(handle)`: Updates the learning rate [experimental/lite/megatron/lite/runtime/backends/__init__.py:113]().
5.  **Checkpointing**: `rt.save_checkpoint(handle, path)` persists the state [experimental/lite/megatron/lite/runtime/backends/__init__.py:58]().

### Code Entity Mapping: Session Lifecycle
```mermaid
sequenceDiagram
    participant App as "Application/Trainer"
    participant RT as "Runtime Instance"
    participant MH as "ModelHandle"

    App->>RT: build_model(hf_path, cfg)
    RT-->>MH: return ModelHandle
    App->>RT: load_checkpoint(MH, path)
    
    loop Training Step
        App->>RT: zero_grad(MH)
        App->>RT: forward_backward(MH, data, loss_fn)
        App->>RT: optimizer_step(MH)
        App->>RT: lr_scheduler_step(MH)
    end
    
    App->>RT: save_checkpoint(MH, path)
```
Sources: [experimental/lite/megatron/lite/runtime/backends/__init__.py:42-114](), [experimental/lite/examples/bench/session.py:5-7]()

## Subsystems and Plugins

The runtime layer is extended by specialized backends and plugins that handle specific performance or architectural requirements.

### MegatronLite Runtime Backend (mlite)
The primary backend for Megatron Lite. It implements high-performance pipeline schedules (1F1B, VPP), micro-batch orchestration, and efficient model/optimizer offloading for RL workflows.
For details, see [MegatronLite Runtime Backend (mlite)](#2.1).

### Dynamic Context Parallelism Plugin
A specialized plugin that intercepts the `forward_backward` loop to dynamically resize Context Parallel (CP) groups based on the sequence length of individual micro-batches. This allows for significant throughput improvements in variable-length packing scenarios.
For details, see [Dynamic Context Parallelism Plugin](#2.2).

### Reference Backends: Bridge & MBridge
Reference implementations used for parity validation. The `bridge` backend wraps the upstream Megatron-Core training loop, while `mbridge` provides a bridge for benchmarking and correctness verification against standard baselines.
For details, see [Reference Backends: Bridge & MBridge](#2.3).

### Utilities and Training Hooks
The runtime utilizes `megatron_utils.py` to register necessary Megatron-Core training hooks, such as `finalize_model_grads` and gradient/parameter synchronization functions [experimental/lite/megatron/lite/runtime/megatron_utils.py:45-79](). It also provides zero-copy model offloading utilities that resize GPU buffers to free memory without destroying the underlying storage [experimental/lite/megatron/lite/runtime/megatron_utils.py:123-145]().

Sources: [experimental/lite/megatron/lite/runtime/megatron_utils.py:1-10](), [experimental/lite/megatron/lite/runtime/megatron_utils.py:45-79](), [experimental/lite/megatron/lite/runtime/megatron_utils.py:123-145]()

---

