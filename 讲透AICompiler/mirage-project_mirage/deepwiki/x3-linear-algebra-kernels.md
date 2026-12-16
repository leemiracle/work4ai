<!-- source: DeepWiki mcp.deepwiki.com · repo mirage-project/mirage · extra page Linear Algebra Kernels · fetched 2026-11-17 -->

# Linear Algebra Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/config.h](include/mirage/config.h)
- [include/mirage/persistent_kernel/profiler.h](include/mirage/persistent_kernel/profiler.h)
- [include/mirage/persistent_kernel/tasks/ampere/argmax.cuh](include/mirage/persistent_kernel/tasks/ampere/argmax.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/element_binary.cuh](include/mirage/persistent_kernel/tasks/ampere/element_binary.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh](include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/linear.cuh](include/mirage/persistent_kernel/tasks/ampere/linear.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/linear_cutlass.cuh](include/mirage/persistent_kernel/tasks/ampere/linear_cutlass.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/rmsnorm.cuh](include/mirage/persistent_kernel/tasks/ampere/rmsnorm.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh](include/mirage/persistent_kernel/tasks/ampere/smem_layout.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/fp8_group_gemm_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/fp8_group_gemm_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_1d2d_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_1d2d_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/linear_fp8_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/linear_sm100_mpk.cuh](include/mirage/persistent_kernel/tasks/blackwell/linear_sm100_mpk.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh](include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/sm100_utils.cuh](include/mirage/persistent_kernel/tasks/blackwell/sm100_utils.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/storage.cuh](include/mirage/persistent_kernel/tasks/blackwell/storage.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/common/copy_sm80.cuh](include/mirage/persistent_kernel/tasks/common/copy_sm80.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/speculative_decoding/mtp_token_ops.cuh](include/mirage/persistent_kernel/tasks/speculative_decoding/mtp_token_ops.cuh)
- [scripts/format.sh](scripts/format.sh)
- [tests/runtime_python/blackwell/sm100_linear/runtime_kernel_wrapper_sm100.cu](tests/runtime_python/blackwell/sm100_linear/runtime_kernel_wrapper_sm100.cu)
- [tests/runtime_python/blackwell/sm100_linear/test_matmul_mpk.py](tests/runtime_python/blackwell/sm100_linear/test_matmul_mpk.py)
- [tests/runtime_python/blackwell/sm100_linear_fp8/runtime_kernel_wrapper_sm100.cu](tests/runtime_python/blackwell/sm100_linear_fp8/runtime_kernel_wrapper_sm100.cu)
- [tests/runtime_python/blackwell/sm100_moe/test_gate_topk.py](tests/runtime_python/blackwell/sm100_moe/test_gate_topk.py)
- [tests/runtime_python/blackwell/sm100_moe/test_w13_linear.py](tests/runtime_python/blackwell/sm100_moe/test_w13_linear.py)

</details>



## Purpose and Scope

This document describes the linear algebra kernel implementations used by the Mirage Persistent Kernel System for LLM inference. These kernels implement optimized matrix multiplication (MatMul), RMSNorm, and specialized operations for Mixture-of-Experts (MoE) and FP8 quantization. The codebase supports multiple NVIDIA architectures, including **Ampere (SM80)**, **Hopper (SM90)**, and **Blackwell (SM100)**, utilizing both manual CUDA/PTX implementations and the **CUTLASS/CuTe** libraries for advanced hardware features like TMA (Tensor Memory Accelerator), UMMA (Unified Matrix Multiply-Accumulate), and TMEM (Tensor Memory).

## Kernel Overview

Mirage provides specialized kernels for various precision formats (FP16, BF16, FP8) and architectural features:

| Kernel Type | Architectures | Key Operations | Implementation |
| :--- | :--- | :--- | :--- |
| **Linear / MatMul** | SM80, SM100 | $Y = XW + b$ | Ampere: Manual/CUTLASS; Blackwell: CuTe/UMMA/TMEM |
| **MoE Linear** | SM100 | Gated Expert GEMM | Blackwell: FP8 Block-Scaled, UMMA |
| **RMSNorm** | SM80, SM90, SM100 | $Y = \frac{X}{\text{RMS}(X)} \cdot \gamma$ | Manual shared memory reduction |
| **Top-K Softmax** | SM100 | Expert Routing | Fused softmax, max, and argmax for MoE gating |
| **FP8 Quantization** | SM100 | Per-token scaling | Group-based quantization to E4M3 with UE8M0 scales |
| **Elementwise** | SM80 | SiLU, GeLU, ReLU | Fused unary and binary ops in shared memory |

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/linear_sm100_mpk.cuh:46-50](), [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh:52-59](), [include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh:65-80](), [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:48-55](), [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:19-29]()

## Blackwell (SM100) Linear Kernels

Blackwell implementations leverage the **SM100 UMMA** (Unified MMA) instructions and **TMEM** (Tensor Memory) for accumulation. The `linear_sm100_mpk_task_impl` uses CuTe's `SM100_MMA_F16BF16_SS` atom to execute matrix multiplication on the hardware [include/mirage/persistent_kernel/tasks/blackwell/linear_sm100_mpk.cuh:61-68]().

### Mixture-of-Experts (MoE) Kernels
The Blackwell MoE implementation (`moe_linear_sm100_task_impl`) is designed for high-throughput expert execution. It supports:
- **Expert Gating:** Routing indices and masks to handle token-to-expert mapping [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh:53-58]().
- **Top-K Softmax:** A fused kernel (`topk_softmax_task_impl`) that computes expert scores and handles routing indices. It uses warp-level reductions to eliminate inter-warp communication for expert counts up to 256 [include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh:47-50]().
- **Weight Scaling:** Support for `W13_LINEAR` fusion patterns common in Gated Linear Units (GLU) [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh:47-51]().

### FP8 Quantization and Scaling
Mirage implements per-token group quantization (`per_token_group_quantize_fp8_task_impl`) to support FP8 execution on Blackwell.
- **Scaling Factors:** Supports both standard `float` scales and packed `UE8M0` scales [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:46-47]().
- **Group Reduction:** Uses `group_reduce_max` to find the maximum absolute value within a token group (typically size 128) to calculate the scaling factor [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:24-31]().
- **UE8M0 Encoding:** Specialized `encode_ue8m0` function for hardware-accelerated scaling, calculating `ceil(log2(scale)) + 127` [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:33-37]().

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh:31-59](), [include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh:52-80](), [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:48-55]()

### Code Entity Space: Blackwell Linear Operations
```mermaid
graph TD
    subgraph "Logic Space"
        MOE_GEMM["MoE Linear / Expert GEMM"]
        ROUTING["Top-K Expert Routing"]
        QUANT["FP8 Per-Token Quantization"]
    end

    subgraph "Code Entity Space (include/mirage/persistent_kernel/tasks/blackwell/)"
        MOE_IMPL["moe_linear_sm100.cuh"]
        TOPK_IMPL["topk_softmax_sm100.cuh"]
        FP8_QUANT["per_token_group_quantize_fp8.cuh"]
        TMEM_ALLOC["cute::tmem_allocator_sm100.hpp"]
        UMMA_ATOM["cute::SM100_MMA_F16BF16_SS"]
    end

    MOE_GEMM --> MOE_IMPL
    MOE_IMPL --> UMMA_ATOM
    MOE_IMPL --> TMEM_ALLOC
    ROUTING --> TOPK_IMPL
    QUANT --> FP8_QUANT
```
**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/moe_linear_sm100.cuh:15-20](), [include/mirage/persistent_kernel/tasks/blackwell/topk_softmax_sm100.cuh:52-54](), [include/mirage/persistent_kernel/tasks/blackwell/per_token_group_quantize_fp8.cuh:48-50]()

## Normalization and Elementwise Operations

Mirage implements optimized **RMSNorm** and elementwise activation kernels to minimize memory bandwidth overhead.

### RMSNorm Implementation
The `rms_norm_hopper_impl` and similar kernels perform:
1.  **Parallel Reduction:** Threads compute $x^2$ and use `shfl_xor_sync` for warp-level reduction [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:112-115]().
2.  **Block Reduction:** Warp results are stored in shared memory (`reduce_smem`) for final block-level reduction [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:116-128]().
3.  **Normalization:** Compute $rms\_rcp = \text{rsqrt}(\frac{\sum x^2}{N} + \epsilon)$ [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:130]().
4.  **Scaling:** Multiply normalized values by the learnable weight $\gamma$ [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:133-138]().

### Elementwise Operations (SiLU, GeLU)
The `perform_element_unary_op` function implements various activation functions:
- **SiLU:** $x \cdot \text{sigmoid}(x) = x \cdot (1 / (1 + \exp(-x)))$ [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:41-42]().
- **GeLU:** Standard approximation using `erff` [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:43-45]().
- **Chain Execution:** Mirage supports chaining multiple unary operations via `perform_element_unary_chain` to avoid multiple passes over memory [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:72-80]().

**Sources:** [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:19-23](), [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:33-63]()

## Multi-Token and Latent Operations

For models like DeepSeek V3, Mirage includes specialized kernels for Multi-Latent Attention (MLA) prep and multi-token processing.

- **MLA KV Cache Gather:** The `mla_kv_cache_gather_sm100_task_impl` gathers paged KV cache entries (c_latent and k_pe) into a contiguous buffer for TMA-based MLA decoding [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh:40-49](). It uses vectorized `uint4` loads to handle the 512-dim latent and 64-dim RoPE components [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh:93-107]().
- **Mul-Sum-Add:** A specialized expert output aggregator (`mul_sum_add_sm100_task_impl`) that computes the weighted sum of expert outputs across `NUM_TOPK` experts and adds a residual connection [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh:24-32]().

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh:16-25](), [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh:19-23]()

### Code Entity Space: Normalization and Attention Support
```mermaid
graph LR
    subgraph "Normalization & Elementwise"
        RMS_H["rms_norm_hopper_impl<br/>(rmsnorm_hopper.cuh)"]
        UNARY["perform_element_unary_op<br/>(element_unary.cuh)"]
        BINARY["div_col / mul<br/>(element_binary.cuh)"]
    end

    subgraph "Attention Support"
        MLA_GATHER["mla_kv_cache_gather_sm100_task_impl<br/>(mla_kv_cache_gather_sm100.cuh)"]
        MOE_SUM["mul_sum_add_sm100_task_impl<br/>(mul_sum_add_sm100.cuh)"]
    end

    RMS_H -- "Output" --> MOE_SUM
    UNARY -- "Activation" --> BINARY
    MLA_GATHER -- "Prepares" --> CONTIG_BUF["Contiguous KV Buffer"]
```
**Sources:** [include/mirage/persistent_kernel/tasks/hopper/rmsnorm_hopper.cuh:19-23](), [include/mirage/persistent_kernel/tasks/blackwell/mla_kv_cache_gather_sm100.cuh:43-44](), [include/mirage/persistent_kernel/tasks/blackwell/mul_sum_add_sm100.cuh:24-28](), [include/mirage/persistent_kernel/tasks/ampere/element_unary.cuh:33-35]()

---

