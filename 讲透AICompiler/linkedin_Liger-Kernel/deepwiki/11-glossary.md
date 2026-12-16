<!-- source: DeepWiki mcp.deepwiki.com · repo linkedin/Liger-Kernel · page 11 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark/data/all_benchmark_data.csv](benchmark/data/all_benchmark_data.csv)
- [benchmark/scripts/benchmark_attn_res.py](benchmark/scripts/benchmark_attn_res.py)
- [liger_cute_kernels/csrc/core/src/moe/mlp3.cuh](liger_cute_kernels/csrc/core/src/moe/mlp3.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp4.cuh](liger_cute_kernels/csrc/core/src/moe/mlp4.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp_bwd.cuh](liger_cute_kernels/csrc/core/src/moe/mlp_bwd.cuh)
- [liger_cute_kernels/csrc/core/src/moe/moe_bwd.cu](liger_cute_kernels/csrc/core/src/moe/moe_bwd.cu)
- [liger_cute_kernels/csrc/core/src/moe/moe_dispatch_configs_sm100.cuh](liger_cute_kernels/csrc/core/src/moe/moe_dispatch_configs_sm100.cuh)
- [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tune_configs.hpp](liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tune_configs.hpp)
- [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_multi_sm100.cuh](liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_multi_sm100.cuh)
- [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_single_sm100.cuh](liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_single_sm100.cuh)
- [liger_cute_kernels/csrc/core/src/moe/tune/tune_moe_fwd_bwd.cu](liger_cute_kernels/csrc/core/src/moe/tune/tune_moe_fwd_bwd.cu)
- [liger_cute_kernels/tests/cpp/test_mlp3.cu](liger_cute_kernels/tests/cpp/test_mlp3.cu)
- [liger_cute_kernels/tests/cpp/test_mlp4.cu](liger_cute_kernels/tests/cpp/test_mlp4.cu)
- [src/liger_kernel/chunked_loss/cpo_loss.py](src/liger_kernel/chunked_loss/cpo_loss.py)
- [src/liger_kernel/chunked_loss/dpo_loss.py](src/liger_kernel/chunked_loss/dpo_loss.py)
- [src/liger_kernel/chunked_loss/fused_linear_ppo.py](src/liger_kernel/chunked_loss/fused_linear_ppo.py)
- [src/liger_kernel/chunked_loss/fused_linear_preference.py](src/liger_kernel/chunked_loss/fused_linear_preference.py)
- [src/liger_kernel/chunked_loss/grpo_loss.py](src/liger_kernel/chunked_loss/grpo_loss.py)
- [src/liger_kernel/chunked_loss/orpo_loss.py](src/liger_kernel/chunked_loss/orpo_loss.py)
- [src/liger_kernel/chunked_loss/simpo_loss.py](src/liger_kernel/chunked_loss/simpo_loss.py)
- [src/liger_kernel/ops/__init__.py](src/liger_kernel/ops/__init__.py)
- [src/liger_kernel/ops/backends/_ascend/ops/__init__.py](src/liger_kernel/ops/backends/_ascend/ops/__init__.py)
- [src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py](src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py)
- [src/liger_kernel/ops/backends/_ascend/ops/group_norm.py](src/liger_kernel/ops/backends/_ascend/ops/group_norm.py)
- [src/liger_kernel/ops/backends/_ascend/ops/mhc.py](src/liger_kernel/ops/backends/_ascend/ops/mhc.py)
- [src/liger_kernel/ops/cross_entropy.py](src/liger_kernel/ops/cross_entropy.py)
- [src/liger_kernel/ops/fused_linear_cross_entropy.py](src/liger_kernel/ops/fused_linear_cross_entropy.py)
- [src/liger_kernel/ops/geglu.py](src/liger_kernel/ops/geglu.py)
- [src/liger_kernel/ops/grpo_loss.py](src/liger_kernel/ops/grpo_loss.py)
- [src/liger_kernel/ops/rms_norm.py](src/liger_kernel/ops/rms_norm.py)
- [src/liger_kernel/ops/swiglu.py](src/liger_kernel/ops/swiglu.py)
- [src/liger_kernel/ops/utils.py](src/liger_kernel/ops/utils.py)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/cross_entropy.py](src/liger_kernel/transformers/cross_entropy.py)
- [src/liger_kernel/transformers/functional.py](src/liger_kernel/transformers/functional.py)
- [src/liger_kernel/transformers/fused_linear_cross_entropy.py](src/liger_kernel/transformers/fused_linear_cross_entropy.py)
- [src/liger_kernel/transformers/grpo_loss.py](src/liger_kernel/transformers/grpo_loss.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [src/liger_kernel/transformers/rms_norm.py](src/liger_kernel/transformers/rms_norm.py)
- [test/chunked_loss/test_cpo_loss.py](test/chunked_loss/test_cpo_loss.py)
- [test/chunked_loss/test_dpo_loss.py](test/chunked_loss/test_dpo_loss.py)
- [test/chunked_loss/test_grpo_loss.py](test/chunked_loss/test_grpo_loss.py)
- [test/chunked_loss/test_orpo_loss.py](test/chunked_loss/test_orpo_loss.py)
- [test/chunked_loss/test_simpo_loss.py](test/chunked_loss/test_simpo_loss.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_attn_res.py](test/transformers/test_attn_res.py)
- [test/transformers/test_cross_entropy.py](test/transformers/test_cross_entropy.py)
- [test/transformers/test_fused_linear_cross_entropy.py](test/transformers/test_fused_linear_cross_entropy.py)
- [test/transformers/test_grpo_loss.py](test/transformers/test_grpo_loss.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/transformers/test_rms_norm.py](test/transformers/test_rms_norm.py)
- [test/utils.py](test/utils.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout Liger Kernel. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the optimization suite.

## Core Concepts

### Chunking Strategy
A fundamental memory optimization technique used in Liger Kernel to reduce the peak memory footprint of large tensors (like logits) during the forward and backward passes. Instead of materializing a full `[Batch * Sequence, Vocab]` tensor, the operation is partitioned into smaller chunks.

*   **Implementation**: In `LigerFusedLinearCrossEntropyLoss`, the input is processed in segments. For each chunk, Liger computes the linear projection, calculates the loss and gradients, and then discards the materialized logits before moving to the next chunk [src/liger_kernel/ops/fused_linear_cross_entropy.py:60-70]().
*   **inc_factor**: A calculated ratio `(V + H - 1) // H` used to determine the optimal chunk size to keep memory consumption roughly equivalent to the input activation size [src/liger_kernel/ops/fused_linear_cross_entropy.py:68-69]().

### Monkey Patching
The mechanism by which Liger Kernel replaces standard HuggingFace Transformer modules with optimized Triton-based versions at runtime without requiring manual model code modification.

*   **Registry**: The `MODEL_TYPE_TO_APPLY_LIGER_FN` dictionary maps model types (e.g., "llama", "qwen2") to specific patching functions [src/liger_kernel/transformers/monkey_patch.py:43]().
*   **Binding**: Liger uses `_bind_method_to_module` to dynamically attach new `forward` methods to existing class instances, ensuring `self` is correctly passed [src/liger_kernel/transformers/monkey_patch.py:63-65]().

### Online Softmax
An optimized softmax algorithm (based on the "Online Normalizer" approach) that computes the max and sum of exponentials in a single pass (or fewer passes than standard softmax) to improve hardware utilization and numerical stability.

*   **Logic**: Implemented within the Triton kernels to avoid multiple global memory accesses [src/liger_kernel/ops/cross_entropy.py:135-140]().

---

## Codebase Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **LCE** | Short for **Linear Cross Entropy**. Refers to the fused operation where the final `lm_head` linear layer and the `CrossEntropyLoss` are computed together. | [src/liger_kernel/transformers/model/llama.py:23]() |
| **mMRoPE** | **Multimodal Rotary Positional Embedding**. A variant of RoPE used in models like Qwen2-VL to handle positional encoding across multiple dimensions (time, height, width). | [src/liger_kernel/transformers/monkey_patch.py:32]() |
| **Z-Loss** | An auxiliary loss term `log(sum(exp(logits)))^2` used to encourage the log-sum-exp to be close to zero, improving training stability in large-scale models. | [src/liger_kernel/ops/cross_entropy.py:82]() |
| **Softcapping** | A technique (often used in Gemma 2) that scales logits using a `tanh` function to prevent them from growing too large: `softcap * tanh(logits / softcap)`. | [src/liger_kernel/ops/cross_entropy.py:84]() |
| **DTensor** | **Distributed Tensor**. Used in PyTorch FSDP2/DeviceMesh. Liger kernels include defensive checks to handle these specialized tensor types. | [src/liger_kernel/ops/rms_norm.py:46-49]() |

---

## Architecture Diagrams

### From Natural Language to Code: The Patching System
This diagram maps the high-level concept of "Applying Liger to a Model" to the specific code entities responsible for the transformation.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["'Apply Liger to Llama'"]
    end

    subgraph "Code Entity Space"
        B["apply_liger_kernel_to_llama()"]
        C["MODEL_TYPE_TO_APPLY_LIGER_FN"]
        D["_patch_rms_norm_module()"]
        E["llama_lce_forward()"]
        F["LigerRMSNorm.forward"]
    end

    A --> B
    B --> C
    B -- "Patches Norms" --> D
    D -- "Replaces with" --> F
    B -- "Patches LM Head" --> E
```
**Sources:** [src/liger_kernel/transformers/monkey_patch.py:23-43](), [src/liger_kernel/transformers/monkey_patch.py:68-101]()

### Data Flow: Fused Linear Cross Entropy (LCE)
This diagram bridges the mathematical concept of Cross Entropy to the Liger implementation, showing how chunking and Triton kernels interact.

```mermaid
graph LR
    subgraph "Mathematical Space"
        Input["Input (X)"]
        Weight["Weight (W)"]
        Target["Target (Y)"]
        Softmax["Softmax(XW)"]
        Loss["-log(Softmax)"]
    end

    subgraph "Liger Implementation Space"
        LCE["fused_linear_cross_entropy_forward"]
        Chunk["Chunk Loop (num_chunks)"]
        Kernel["liger_cross_entropy_kernel (Triton)"]
        Grad["grad_input / grad_weight"]
    end

    Input --> LCE
    Weight --> LCE
    LCE --> Chunk
    Chunk -- "Materialize Logits Chunk" --> Kernel
    Kernel -- "Compute Loss/Grad" --> Grad
    Kernel -- "Online Softmax" --> Softmax
```
**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:21-108](), [src/liger_kernel/ops/cross_entropy.py:30-60]()

---

## Hardware Backends & Precision

### Backends
*   **Ascend NPU**: Optimized implementations for Huawei Ascend hardware, utilizing specific tiling and memory management strategies (e.g., `ub_manager`).
    *   **Source**: [src/liger_kernel/ops/backends/_ascend/ops/__init__.py:1-15]()
*   **CuTile / CuTe**: Backends leveraging NVIDIA's Cutlass DSL for high-performance kernels on Hopper (SM90) and Blackwell (SM100) architectures.

### Precision Modes
*   **Casting Mode**: Defines how normalization layers handle precision.
    *   `LLAMA`: Computes `rstd` in FP32, but performs weight multiplication in the original dtype [src/liger_kernel/ops/rms_norm.py:97-99]().
    *   `GEMMA`: Computes the entire operation in FP32 and casts back at the end [src/liger_kernel/ops/rms_norm.py:101-104]().
*   **accum_dtype**: The data type used for accumulating gradients in the backward pass, typically `torch.float32` to maintain numerical stability during large-scale training [src/liger_kernel/ops/fused_linear_cross_entropy.py:74-81]().

---

## Testing & QA Jargon

*   **MiniModel**: A scaled-down version of a transformer model (e.g., 2 layers, small hidden size) used for fast convergence testing and gradient verification.
    *   **Source**: [test/utils.py:65](), [test/convergence/fp32/test_mini_models.py:65]()
*   **assert_verbose_allclose**: A specialized assertion utility that provides detailed indices and values when two tensors fail the `allclose` check, aiding in debugging kernel precision issues.
    *   **Source**: [test/utils.py:148-208]()
*   **Revert Functions**: Utilities used in the test suite to undo monkey patches and return a model to its original HuggingFace implementation to ensure clean state between tests.
    *   **Source**: [test/convergence/fp32/test_mini_models.py:70-105]()