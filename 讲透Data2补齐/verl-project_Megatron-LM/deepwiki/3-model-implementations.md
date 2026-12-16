<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/Megatron-LM · page 3 Model Implementations · fetched 2026-11-22 -->

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/megatron/lite/model/kimi_k2/lite/protocol.py](experimental/lite/megatron/lite/model/kimi_k2/lite/protocol.py)
- [experimental/lite/megatron/lite/model/protocol_utils.py](experimental/lite/megatron/lite/model/protocol_utils.py)
- [experimental/lite/megatron/lite/model/qwen3_5/config.py](experimental/lite/megatron/lite/model/qwen3_5/config.py)
- [experimental/lite/megatron/lite/model/qwen3_moe/lite/protocol.py](experimental/lite/megatron/lite/model/qwen3_moe/lite/protocol.py)
- [experimental/lite/megatron/lite/model/registry.py](experimental/lite/megatron/lite/model/registry.py)
- [experimental/lite/megatron/lite/primitive/ckpt/distckpt.py](experimental/lite/megatron/lite/primitive/ckpt/distckpt.py)
- [experimental/lite/megatron/lite/primitive/modules/router_replay.py](experimental/lite/megatron/lite/primitive/modules/router_replay.py)
- [experimental/lite/megatron/lite/runtime/backends/mlite/router_replay.py](experimental/lite/megatron/lite/runtime/backends/mlite/router_replay.py)
- [experimental/lite/tests/unit/model/qwen3_5/lite/test_qwen35_export.py](experimental/lite/tests/unit/model/qwen3_5/lite/test_qwen35_export.py)
- [experimental/lite/tests/unit/model/test_cross_entropy_fusion_unit.py](experimental/lite/tests/unit/model/test_cross_entropy_fusion_unit.py)
- [experimental/lite/tests/unit/model/test_hf_save_protocol_contract.py](experimental/lite/tests/unit/model/test_hf_save_protocol_contract.py)
- [experimental/lite/tests/unit/model/test_qwen_config_unit.py](experimental/lite/tests/unit/model/test_qwen_config_unit.py)
- [experimental/lite/tests/unit/primitive/test_router_replay_mask_unit.py](experimental/lite/tests/unit/primitive/test_router_replay_mask_unit.py)

</details>



The model layer in Megatron Lite defines how specific architectures (e.g., Qwen, DeepSeek, GLM) are instantiated and interfaced with the runtime. It follows a strict **Model Protocol** that decouples the high-level runtime logic (pipeline scheduling, data loading) from the low-level model architecture.

## Model Registry

The `megatron.lite.model.registry` serves as the central hub for discovering and loading model implementations. It maps Hugging Face `model_type` strings to native Megatron Lite packages and their associated protocols [megatron/lite/model/registry.py:11-24]().

### Registration Flow
Models are registered using `register_model`, which populates internal mapping tables for resolution during runtime initialization [megatron/lite/model/registry.py:31-57]().

| Registry Table | Purpose |
| :--- | :--- |
| `MODEL_PACKAGES` | Maps `model_name` to the source package path. |
| `_HF_MODEL_TYPE_MAP` | Maps HF `config.json` `model_type` to Lite names. |
| `TRAIN_RUNTIME_MODULES` | Maps a runtime key to the implementation's `protocol.py`. |

**Sources:** [megatron/lite/model/registry.py:11-24](), [megatron/lite/model/registry.py:31-57]()

## Model Protocol Contract

Every model implementation must provide a `protocol.py` that adheres to the `ModelProtocol` contract. This ensures the `MegatronLiteRuntime` can interact with any model without knowing its internal architecture.

### Core Lifecycle Functions
The protocol requires the following functions:
*   `build_model_config(source, **overrides)`: Resolves architecture parameters from a Hugging Face source or dictionary [megatron/lite/model/qwen3_moe/lite/protocol.py:138-147]().
*   `build_model(model_cfg, *, impl_cfg)`: The primary entry point that initializes `ParallelState`, constructs model chunks (for VPP), and prepares the optimizer [megatron/lite/model/qwen3_moe/lite/protocol.py:171-206]().
*   `load_hf_weights` / `save_hf_weights`: Handles sharded weight I/O between native Megatron Lite layouts and standard Hugging Face formats [megatron/lite/model/qwen3_moe/lite/protocol.py:13-15]().

### ImplConfig
`ImplConfig` is a dataclass defined within each model's protocol. It contains implementation-specific knobs that are populated by the runtime from user configuration (e.g., YAML files) [megatron/lite/model/qwen3_moe/lite/protocol.py:77-100](). Common fields include:
*   `parallel`: A `ParallelConfig` object defining TP/PP/EP/CP sizes.
*   `recompute`: A list of module names for activation checkpointing.
*   `use_thd`: Boolean to enable the THD (Total-length, Head-dim) layout.
*   `qat`: Configuration for Quantization-Aware Training.

### ModelBundle
The `build_model` function returns a `ModelBundle` [megatron/lite/model/qwen3_moe/lite/protocol.py:171](). This container encapsulates all entities required by the runtime:
1.  **Model Chunks**: A list of `nn.Module` objects (one per VPP stage).
2.  **Optimizer**: The initialized optimizer (typically `DistributedOptimizer`).
3.  **Parallel State**: The `ParallelState` object managing process groups.
4.  **Forward/Unpack Functions**: Model-specific closures for processing `PackedBatch` inputs [megatron/lite/model/qwen3_moe/lite/protocol.py:155-169]().

**Sources:** [megatron/lite/model/qwen3_moe/lite/protocol.py:7-19](), [megatron/lite/model/qwen3_moe/lite/protocol.py:77-100](), [megatron/lite/model/qwen3_moe/lite/protocol.py:171-206]()

## Architecture to Protocol Mapping

The following diagram illustrates how the Model Layer bridges the gap between raw Hugging Face configurations and the executable `ModelBundle` used by the Runtime.

### System Mapping: HF Config to ModelBundle
```mermaid
graph TD
    subgraph "Natural Language / Config Space"
        HF["HF config.json"]
        UserYAML["User impl_cfg (YAML)"]
    end

    subgraph "Code Entity Space (megatron.lite.model)"
        Registry["registry.py: resolve_model_type_from_hf"]
        Proto["protocol.py: build_model"]
        CfgClass["config.py: ModelConfig Class"]
        Bundle["ModelBundle (primitive/bundle.py)"]
    end

    HF --> Registry
    Registry --> CfgClass
    UserYAML --> Proto
    CfgClass --> Proto
    Proto --> Bundle
    
    Bundle --> Chunks["List[nn.Module]"]
    Bundle --> Opt["DistributedOptimizer"]
    Bundle --> PS["ParallelState"]
```
**Sources:** [megatron/lite/model/registry.py:143-177](), [megatron/lite/model/qwen3_moe/lite/protocol.py:171-206](), [megatron/lite/primitive/bundle.py:1-43]()

## Shared Model Utilities

To reduce boilerplate, model implementations utilize `protocol_utils.py` for common tasks:
*   **THD Packing**: `pack_thd_forward_kwargs` handles the padding and Context Parallel (CP) splitting required for THD layouts [megatron/lite/model/protocol_utils.py:74-110]().
*   **Loss Context**: `add_loss_context_kwargs` injects runtime-specific loss information into the forward pass [megatron/lite/model/protocol_utils.py:29-32]().
*   **Router Replay (R3)**: Utilities for handling MoE router decision logging and replay during RLHF/GRPO workflows [megatron/lite/model/protocol_utils.py:36-50](), [megatron/lite/primitive/modules/router_replay.py:54-66]().

### Cross-Entropy Fusion
Model protocols use `set_cross_entropy_fusion` to enable memory-efficient fused kernels. This utility ensures that the fusion flag correctly traverses data-parallel wrappers (like `DistributedDataParallel`) which might otherwise hide the attribute from the underlying model chunks [megatron/lite/model/test_cross_entropy_fusion_unit.py:2-18]().

**Sources:** [megatron/lite/model/protocol_utils.py:74-110](), [megatron/lite/primitive/modules/router_replay.py:54-66](), [megatron/lite/model/test_cross_entropy_fusion_unit.py:2-18]()

## Supported Models

For detailed architecture information, weight specs, and implementation-specific constraints, see the following child pages:

*   **[Qwen3 MoE & Qwen3.5 Models](#3.1)**: Hybrid attention, MoE with SharedExperts, and Multi-Token Prediction (MTP) support.
*   **[DeepSeek-V4 Model](#3.2)**: Compressed Sparse Attention (CSA), Multi-Head Hyper-Connection (mHC), and hash routing.
*   **[Kimi K2 & GLM-5 Models](#3.3)**: Multi-head Latent Attention (MLA) and Dynamic Sparse Attention (DSA) with index sharing.

---

