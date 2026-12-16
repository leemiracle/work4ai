<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 8 Kernel Layer · fetched 2026-11-19 -->

# Kernel Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [freetoken-kernel-cache/pyproject.toml](freetoken-kernel-cache/pyproject.toml)
- [install.sh](install.sh)
- [python/freetoken/attention/fa.py](python/freetoken/attention/fa.py)
- [python/freetoken/kernel/aot_models.py](python/freetoken/kernel/aot_models.py)
- [python/freetoken/kernel/backend.py](python/freetoken/kernel/backend.py)
- [python/freetoken/models/qwen3_5_moe/config.py](python/freetoken/models/qwen3_5_moe/config.py)
- [python/freetoken/moe/fused.py](python/freetoken/moe/fused.py)
- [python/freetoken/moe/offload_cache.py](python/freetoken/moe/offload_cache.py)
- [scripts/ci/retag-manylinux.py](scripts/ci/retag-manylinux.py)
- [tests/moe/test_fused_moe.py](tests/moe/test_fused_moe.py)

</details>



The Kernel Layer in FreeToken provides the high-performance primitives required for low-latency inference, particularly for quantized Mixture-of-Experts (MoE) and sparse attention architectures. It utilizes a multi-tiered execution strategy combining **Triton** for flexible GPU kernels, **C++/CUDA extensions** for CPU-side MoE, and a specialized **Kernel Cache** system to eliminate JIT compilation overhead during production deployments.

## Architecture Overview

FreeToken's kernel infrastructure is designed to bridge the gap between high-level Python logic and low-level hardware capabilities. A critical component is the **AOT (Ahead-of-Time) Support Table**, which explicitly declares the kernel shapes required for every supported model family to ensure cache hits [python/freetoken/kernel/aot_models.py:1-9]().

### System to Code Entity Mapping

The following diagram maps high-level kernel responsibilities to their primary code entities and file locations.

**Kernel Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Python Dispatch"
        A[Engine] --> B[AotModel]
        B --> C[TritonKernels]
        A --> D[CpuMoeExecutor]
    end

    subgraph "Kernel Implementation"
        C -- "Compiles" --> E[JIT_Cache]
        C -- "Specializes" --> F[E4M3_Compat]
        
        subgraph "Triton Space"
            C --> G[LinearKernels]
            C --> H[ActivationKernels]
            C --> I[IndexKernels]
            C --> J[MoE_Router_Kernels]
            C --> K[MoE_Align_Kernels]
        end

        subgraph "C++/CUDA Space"
            D --> L[CPU_MoE_Extension]
            M[SGL_Kernel] --> J
            M --> K
            M --> N[FlashAttention_Kernels]
        end
    end

    B --- "python/freetoken/kernel/aot_models.py"
    F --- "python/freetoken/kernel/triton/e4m3_compat.py"
    H --- "python/freetoken/kernel/triton/activation.py"
    I --- "python/freetoken/kernel/index.py"
    J --- "python/freetoken/kernel/triton/moe_router.py"
    K --- "python/freetoken/kernel/triton/moe_align.py"
    L --- "freetoken.moe.fused"
    M --- "sgl_kernel"
    N --- "freetoken.attention.fa"
```
Sources: [python/freetoken/kernel/aot_models.py:1-9](), [python/freetoken/kernel/triton/e4m3_compat.py:1-24](), [python/freetoken/kernel/triton/activation.py:1-12](), [python/freetoken/moe/fused.py:42-44](), [python/freetoken/moe/fused.py:90-94](), [python/freetoken/attention/fa.py:173-174]()

## Kernel Execution Modes

FreeToken kernels operate in three distinct modes depending on the deployment environment and hardware:

1.  **Just-In-Time (JIT):** Standard Triton behavior where kernels are compiled upon first invocation. This is used during development or when the prebuilt cache is unavailable. A working CUDA toolkit (nvcc) is required for JIT compilation [install.sh:28-30]().
2.  **Ahead-Of-Time (AOT):** Kernels for critical paths (like KV store and MoE decode) are pre-compiled. The `AotModel` class tracks `kv_groups` and `expert_formats` to generate the exact spec lists needed for pre-compilation [python/freetoken/kernel/aot_models.py:41-59]().
3.  **Hardware-Specialized:** Certain kernels utilize SM90+ (Hopper) features. For pre-SM90 GPUs, the `e4m3_compat` layer provides bit-exact emulation of FP8 (e4m3) primitives, allowing newer quantized models to run on older hardware (e.g., A100) via `torch.uint8` views.

## Key Kernel Families

### Quantized Linear Kernels
FreeToken implements a suite of Triton kernels for low-bitwidth linear operations.
*   **FP8 (W8A16/W8A8):** Per-tensor and per-block scaled GEMM/GEMV. The `fp8_block` format for experts uses FP8 weights and BF16 per-block scales [python/freetoken/moe/offload_cache.py:40-44](). The `fp8_block_scale_pad` function ensures 16-byte alignment for fused copies [python/freetoken/kernel/aot_models.py:66-70]().
*   **NVFP4 & MXFP8:** Specialized kernels for NVIDIA's 4-bit and Microscaling 8-bit formats. `nvfp4` uses packed e2m1 codes with fp8-e4m3 per-16 block scales and fp16 per-row globals [python/freetoken/moe/offload_cache.py:51-57](). `mxfp4_triton` uses transposed split-K blocks/scales with bf16 bias [python/freetoken/moe/offload_cache.py:65-74]().
*   **Compatibility:** `e4m3_native_cx` determines at compile-time whether to use hardware FP8 or software emulation.

For technical details, see [Quantized Linear Kernels (FP8, NVFP4, MXFP8)](#8.1).

Sources: [python/freetoken/moe/offload_cache.py:40-44](), [python/freetoken/moe/offload_cache.py:51-57](), [python/freetoken/moe/offload_cache.py:65-74](), [python/freetoken/kernel/aot_models.py:66-70]()

### MoE Decode and Sparse Attention
These kernels handle the high-fanout nature of MoE models and unique sparse patterns:
*   **Fused MoE Decode:** Combines routing, expert loading, and computation for NVFP4, MXFP4, and FP8-block formats. The `fused_experts_decode_impl` and `fused_experts_impl` functions handle the core logic [tests/moe/test_fused_moe.py:65-66](). These kernels are CUDA graph capturable [tests/moe/test_fused_moe.py:160-161]().
*   **MoE Alignment:** The `moe_align_block_size` function aligns token distribution across experts for block matrix multiplication, optionally using `sgl_kernel` if installed, otherwise falling back to Triton [python/freetoken/moe/fused.py:87-94]().
*   **Fused Top-K:** The `fused_topk` function performs softmax routing and selects top-k experts, using a Triton kernel `fused_topk_softmax` [python/freetoken/moe/fused.py:42-44]().
*   **Sparse Attention:** Implementations for **MiniMax-M3** and **DeepSeek-V4** sparse tiers.
*   **QSA Kernels:** Compressed-sparse attention for **Qwen3.8-Flash-Next**, including `attend`, `compress`, and `expand` operations.
*   **FlashAttention Backend:** The `FlashAttentionBackend` uses `sgl_kernel.flash_attn.flash_attn_with_kvcache` for attention operations, with a fallback to Triton if `sgl_kernel` is not installed or for unsupported architectures [python/freetoken/attention/fa.py:173-174](). It explicitly checks for SM12+ support [python/freetoken/attention/fa.py:38-43]().

For details, see [Attention, MoE, and Utility Kernels](#8.2).

Sources: [tests/moe/test_fused_moe.py:65-66](), [tests/moe/test_fused_moe.py:160-161](), [python/freetoken/moe/fused.py:87-94](), [python/freetoken/moe/fused.py:42-44](), [python/freetoken/attention/fa.py:173-174](), [python/freetoken/attention/fa.py:38-43]()

### Activation and Elementwise Kernels
FreeToken provides optimized Triton implementations for activation functions, often fused with multiplication (e.g., `SiLU-and-Mul`).
*   **Performance:** Uses PTX intrinsics for maximum throughput.
*   **Hardware Acceleration:** Utilizes **Program Descriptor List (PDL)** / `griddepcontrol` on SM90+ to minimize launch overhead.

Sources: `python/freetoken/kernel/triton/activation.py:1-12`()

## Kernel Cache Infrastructure

The `freetoken-kernel-cache` is a companion package providing pre-built binaries. It is version-synced with `torch` and `apache-tvm-ffi` to ensure ABI stability [freetoken-kernel-cache/pyproject.toml:10-12](). The build process reads `torch.version.cuda` for the wheel's local version and `torch.utils.cpp_extension.CUDA_HOME` to find `nvcc` [freetoken-kernel-cache/pyproject.toml:3-6]().

| Component | Role | Logic Reference |
| :--- | :--- | :--- |
| **AOT Registry** | Maps models to kernel shapes (e.g., `hidden_size`, `top_k`). | `[python/freetoken/kernel/aot_models.py:132-161]()` |
| **Bank Geometry** | Calculates per-expert row bytes for offload bank copies, ensuring 16-byte alignment for fused multi-bank copies. | `[python/freetoken/kernel/aot_models.py:73-128]()` |
| **Backend Dispatch** | Probes for optional native kernel packages like `flashinfer` or `sgl_kernel` and falls back to Triton if not installed [python/freetoken/kernel/backend.py:1-5](). | `[python/freetoken/kernel/backend.py:28-33]()` |
| **GPU Selection** | Binds processes to specific GPU UUIDs for stable kernel dispatch. | `[python/freetoken/gpu_select.py:8-12]()` |
| **Wheel Retagging** | The `retag-manylinux.py` script ensures that C-extension wheels are correctly tagged with their `manylinux` policy for PyPI upload, using `auditwheel` [scripts/ci/retag-manylinux.py:1-16](). | `[scripts/ci/retag-manylinux.py:39-66]()` |

Sources: [freetoken-kernel-cache/pyproject.toml:10-12](), [freetoken-kernel-cache/pyproject.toml:3-6](), [python/freetoken/kernel/aot_models.py:132-161](), [python/freetoken/kernel/aot_models.py:73-128](), [python/freetoken/kernel/backend.py:1-5](), [python/freetoken/kernel/backend.py:28-33](), [scripts/ci/retag-manylinux.py:1-16](), [scripts/ci/retag-manylinux.py:39-66]()

## Data Flow: FP8 Emulation Example

The following diagram illustrates how the kernel layer handles FP8 data on hardware that does not natively support it (pre-SM90).

**FP8 Emulation Logic Flow**
```mermaid
graph TD
    A[Input_FP8_Tensor] --> B[e4m3_kernel_view]
    B -- "Native (SM90+)" --> C[Native_FP8_Ops]
    B -- "Emulated (< SM90)" --> D[Uint8_View]
    
    subgraph "Emulation Kernel"
        D --> E[e4m3_u8_to_f32]
        E --> F[Compute_F32]
        F --> G[round_e4m3]
        G --> H[Output_Uint8]
    end
    
    C --> I[Output_FP8]
```
Sources: `python/freetoken/kernel/triton/e4m3_compat.py:70-80`(), `python/freetoken/kernel/triton/e4m3_compat.py:92-96`(), `python/freetoken/kernel/triton/e4m3_compat.py:109-125`()

---

