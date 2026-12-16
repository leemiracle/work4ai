<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/Megatron-LM · page 8 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh](experimental/lite/examples/verl/scripts/run_deepseek_v4_dapo.sh)
- [experimental/lite/examples/verl/sitecustomize.py](experimental/lite/examples/verl/sitecustomize.py)
- [experimental/lite/examples/verl/verl_mlite/compat.py](experimental/lite/examples/verl/verl_mlite/compat.py)
- [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py](experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/__init__.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/__init__.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/model.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/moe.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/moe.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py)
- [experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py](experimental/lite/megatron/lite/model/deepseek_v4/lite/resync.py)
- [experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py](experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/kimi_k2/lite/checkpoint.py](experimental/lite/megatron/lite/model/kimi_k2/lite/checkpoint.py)
- [experimental/lite/megatron/lite/model/qwen3_5/lite/model.py](experimental/lite/megatron/lite/model/qwen3_5/lite/model.py)
- [experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py](experimental/lite/megatron/lite/model/qwen3_5/lite/protocol.py)
- [experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py](experimental/lite/megatron/lite/model/qwen3_moe/lite/model.py)
- [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py](experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py)
- [experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py](experimental/lite/megatron/lite/primitive/ckpt/weight_sync_fingerprint.py)
- [experimental/lite/megatron/lite/primitive/modules/attention/csa.py](experimental/lite/megatron/lite/primitive/modules/attention/csa.py)
- [experimental/lite/megatron/lite/primitive/modules/dispatcher.py](experimental/lite/megatron/lite/primitive/modules/dispatcher.py)
- [experimental/lite/megatron/lite/primitive/modules/experts.py](experimental/lite/megatron/lite/primitive/modules/experts.py)
- [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py](experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/__init__.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/__init__.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/adamw.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/grad_clip.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/grad_clip.py)
- [experimental/lite/megatron/lite/primitive/optimizers/fsdp2/state.py](experimental/lite/megatron/lite/primitive/optimizers/fsdp2/state.py)
- [experimental/lite/megatron/lite/primitive/parallel/pipeline.py](experimental/lite/megatron/lite/primitive/parallel/pipeline.py)
- [experimental/lite/megatron/lite/primitive/quantization/__init__.py](experimental/lite/megatron/lite/primitive/quantization/__init__.py)
- [experimental/lite/megatron/lite/primitive/quantization/block_fp8.py](experimental/lite/megatron/lite/primitive/quantization/block_fp8.py)
- [experimental/lite/megatron/lite/primitive/quantization/mxfp4.py](experimental/lite/megatron/lite/primitive/quantization/mxfp4.py)
- [experimental/lite/megatron/lite/primitive/train_step.py](experimental/lite/megatron/lite/primitive/train_step.py)
- [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py](experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py)
- [experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py](experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py)
- [experimental/lite/megatron/lite/runtime/contracts/handle.py](experimental/lite/megatron/lite/runtime/contracts/handle.py)
- [experimental/lite/tests/unit/primitive/parallel/test_parallel_dimensions_independent_unit.py](experimental/lite/tests/unit/primitive/parallel/test_parallel_dimensions_independent_unit.py)
- [experimental/lite/tests/unit/runtime/test_dynamic_cp_plugin_unit.py](experimental/lite/tests/unit/runtime/test_dynamic_cp_plugin_unit.py)
- [experimental/lite/tests/unit/verl/test_mlite_engine_metrics.py](experimental/lite/tests/unit/verl/test_mlite_engine_metrics.py)

</details>



This page defines technical terms, abbreviations, and domain-specific concepts used within the Megatron Lite (`mlite`) codebase. It serves as a reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core Architecture & Parallelism

### 5D Parallelism
Megatron Lite supports a multi-dimensional parallelism strategy to scale large models across thousands of GPUs.
*   **TP (Tensor Parallelism):** Shards individual layers (e.g., `ColumnParallelLinear`) across devices [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py:165-173]().
*   **PP (Pipeline Parallelism):** Partitions model layers into stages executed sequentially. `mlite` handles P2P communication and micro-batch orchestration [experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py:83-129]().
*   **DP (Data Parallelism):** Replicates the model across groups to process different data samples.
*   **CP (Context Parallelism):** Shards the sequence dimension. `mlite` implements `headwise` and `chunkwise` modes for SSMs like Gated DeltaNet [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py:4-31]().
*   **EP (Expert Parallelism):** Shards MoE experts across devices, typically used in conjunction with `ETP` [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:22-23]().

### ParallelState
A central object managing process groups for all parallelism dimensions. It is initialized via `init_parallel` and used by primitives to determine sharding behavior [experimental/lite/megatron/lite/primitive/parallel/__init__.py:1-20]().

### THD Layout
A data layout where `[Total tokens, Hidden size]` is used for packed sequences of varying lengths. The `thd` module provides utilities like `pack_nested_thd` to handle CP/TP sharding for these packed buffers [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:153-163]().

### Model-to-Code Mapping: Parallelism
The following diagram bridges the abstract parallelism concepts to the specific code entities managing them.

**Parallelism Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Tensor Parallel (TP)"]
        B["Context Parallel (CP)"]
        C["Pipeline Parallel (PP)"]
        D["Expert Parallel (EP)"]
    end

    subgraph "Code Entity Space"
        A1["ColumnParallelLinear"]
        A2["RowParallelLinear"]
        B1["zigzag_slice_for_cp"]
        B2["DynamicCPPlugin"]
        C1["_infer_pipeline_tensor_shape"]
        C2["send_forward / recv_forward"]
        D1["ExpertParallelState"]
        D2["TokenDispatcher"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
```
Sources: [experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py:46-60](), [experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py:83-129](), [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:4-8]()

---

## Runtime & Execution

### PackedBatch
A container for training data where multiple sequences are concatenated into a single tensor to avoid padding waste. It includes `input_ids`, `labels`, `seq_lens`, and optional metadata like `routed_experts` for R3 replay [experimental/lite/megatron/lite/runtime/contracts/data.py:1-20]().

### ModelHandle
A contract object returned by the runtime that encapsulates the instantiated `nn.Module`, its `ParallelState`, and the `ImplConfig` used to build it. It serves as the primary interface for the `forward_backward` loop [experimental/lite/megatron/lite/runtime/contracts/handle.py:1-20]().

### Dynamic CP (Context Parallelism)
A plugin that allows the CP size to change dynamically per micro-batch based on sequence length. It uses a `dp_cp_group` pool and JIT-binds ranks to sub-groups [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:37-78]().

### R3 (Router Replay)
A mechanism to record MoE routing decisions during rollout and replay them exactly during training. This ensures training/inference log-prob parity. The `r3_replay_mask` in `PackedBatch` controls which tokens use replayed routes [experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py:96-134]().

---

## Model Layer Concepts

### ModelProtocol
A set of required functions that every model implementation (e.g., Qwen, DeepSeek) must provide. Key functions include `build_model`, `load_hf_weights`, and `export_hf_weights` [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:98-115]().

### ImplConfig
A dataclass defining model-specific implementation hyperparameters such as `use_thd`, `recompute` strategies, and `qat` (Quantization Aware Training) specifications [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:52-70]().

### MTP (Multi-Token Prediction)
An architecture feature in models like DeepSeek-V4 where the model predicts multiple future tokens simultaneously. In `mlite`, MTP layers are often folded into the decoder namespace for checkpointing [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:20-21]().

---

## Primitives & Kernels

### CSA (Compressed Sparse Attention)
A specialized attention mechanism used in DeepSeek-V4. It involves `compressor` and `indexer` submodules and is typically not TP-capable, requiring `TP=1` [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:15-22]().

### DSA (Dynamic Sparse Attention)
The attention primitive for GLM-5 models. It uses fused kernels for sparse indexing and is constrained to `TP=1` in current implementations [experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py:9-21]().

### HFWeights Protocol
A protocol defining how native Megatron Lite tensors map to HuggingFace (HF) format. It handles tensor math for merging/splitting QKV weights and EP/TP sharding logic [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:115-166]().

### Model Lifecycle: Weight Flow
This diagram tracks how weights move from HuggingFace files into the Megatron Lite runtime.

**Weight Transformation Pipeline**
```mermaid
graph LR
    subgraph "External Space"
        HF[".safetensors files"]
    end

    subgraph "Primitive Layer"
        STR["SafeTensorReader"]
        HFW["HFWeights Protocol"]
    end

    subgraph "Model Layer"
        LHF["load_hf_weights"]
        MAP["weight_map"]
    end

    subgraph "Runtime Layer"
        MB["ModelBundle"]
        MH["ModelHandle"]
    end

    HF --> STR
    STR --> LHF
    LHF --> HFW
    HFW --> MAP
    MAP --> MB
    MB --> MH
```
Sources: [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:8-9](), [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:172-180](), [experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py:25-26]()

---

## Quantization & Optimizers

### MXFP4 / Block-FP8
Low-precision formats used for memory-efficient training and rollout.
*   **MXFP4:** Microscaling format with `E2M1` elements and `E8M0` scales, using a block size of 32 [experimental/lite/megatron/lite/primitive/quantization/mxfp4.py:31]().
*   **Block-FP8:** `E4M3` elements with 128x128 scaling blocks [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:41]().

### FSDP2 (Fully Sharded Data Parallel)
A sharding strategy where model parameters, gradients, and optimizer states are sharded across the DP group. In `mlite`, FSDP2 parameters are stored as `DTensor` [experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py:92-111]().

### ResyncFormat
An enumeration defining the target format for weight synchronization between the training actor and the rollout worker (e.g., `mxfp4`, `block_fp8`) [experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py:41]().

Sources:
* `experimental/lite/megatron/lite/primitive/ckpt/hf_weights.py`
* `experimental/lite/megatron/lite/runtime/backends/mlite/runtime.py`
* `experimental/lite/megatron/lite/runtime/backends/mlite/dynamic_cp.py`
* `experimental/lite/megatron/lite/model/deepseek_v4/lite/protocol.py`
* `experimental/lite/megatron/lite/model/deepseek_v4/lite/checkpoint.py`
* `experimental/lite/megatron/lite/model/glm5/lite/checkpoint.py`
* `experimental/lite/megatron/lite/primitive/modules/gated_delta_net.py`