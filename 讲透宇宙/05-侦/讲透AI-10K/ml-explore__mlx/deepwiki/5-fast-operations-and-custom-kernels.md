<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · page 5 Fast Operations and Custom Kernels · fetched 2026-11-19 -->

# Fast Operations and Custom Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/python/rope_bench.py](benchmarks/python/rope_bench.py)
- [docs/src/python/fast.rst](docs/src/python/fast.rst)
- [mlx/backend/cuda/cross_entropy.cu](mlx/backend/cuda/cross_entropy.cu)
- [mlx/backend/metal/kernels/rope.metal](mlx/backend/metal/kernels/rope.metal)
- [mlx/backend/metal/rope.cpp](mlx/backend/metal/rope.cpp)
- [mlx/backend/no_cpu/primitives.cpp](mlx/backend/no_cpu/primitives.cpp)
- [mlx/backend/no_gpu/primitives.cpp](mlx/backend/no_gpu/primitives.cpp)
- [mlx/fast.cpp](mlx/fast.cpp)
- [mlx/fast.h](mlx/fast.h)
- [mlx/fast_primitives.h](mlx/fast_primitives.h)
- [python/src/fast.cpp](python/src/fast.cpp)
- [python/tests/test_fast.py](python/tests/test_fast.py)

</details>



This page documents the `mlx.fast` namespace (`mlx::core::fast`), which provides highly optimized implementations of performance-critical neural network operations—such as normalization, attention, and positional encodings—alongside APIs for defining custom Metal and CUDA kernels. 

For foundational information on the primitive system and backend dispatch, see [Primitives System and Backend Dispatch](#2.3). For backend-specific kernel implementations, see [Metal Backend](#4.2) and [CUDA Backend](#4.3).

---

## 5.1 Overview and Custom Primitive System

The `mlx.fast` namespace provides specialized implementations of common operations that benefit from fused GPU kernels and custom gradient rules. These operations are built on top of the `Custom` primitive base class (`[mlx/fast_primitives.h:14-38]()`), which manages fallback execution and automatic differentiation transforms.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Custom["Custom<br/>([mlx/fast_primitives.h:14-38]())"]
        RMSNorm["RMSNorm<br/>([mlx/fast_primitives.h:40-73]())"]
        LayerNorm["LayerNorm<br/>([mlx/fast_primitives.h:161-193]())"]
        RoPE["RoPE<br/>([mlx/fast_primitives.h:220-234]())"]
        SDPA["ScaledDotProductAttention<br/>([mlx/fast_primitives.h]())"]
        CustomKernel["CustomKernel<br/>([mlx/fast_primitives.h]())"]
    end

    subgraph "Mechanism"
        Fallback["fallback_<br/>std::function"]
        UseFallback["use_fallback()<br/>static method"]
        VJP["vjp()<br/>custom gradient"]
    end

    Custom --> RMSNorm
    Custom --> LayerNorm
    Custom --> RoPE
    Custom --> SDPA
    Custom --> CustomKernel
    Custom --> Fallback
    Custom --> UseFallback
    Custom --> VJP

    style Custom fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Figure 5.1:** Custom Primitive Architecture bridging base class definitions to derived fast operations.

When an operation is invoked via `mlx.fast`, it checks whether a specialized hardware implementation is available using static methods like `use_fallback()` (`[mlx/fast_primitives.h:48]()). If hardware support is absent or conditions are met, it executes a pure-MLX `fallback_` function (`[mlx/fast_primitives.h:37]()); otherwise, it dispatches directly to optimized GPU routines.

For details, see [Overview and Custom Primitive System](#5.1).

**Sources:** `[mlx/fast.cpp:11-51]()`, `[mlx/fast_primitives.h:13-38]()`, `[python/src/fast.cpp:117-120]()`

---

## 5.2 Normalization Operations

Normalization routines such as Root Mean Square Normalization (`rms_norm`), Layer Normalization (`layer_norm`), and fused `cross_entropy` are implemented in `mlx.fast` to avoid multiple memory round-trips by fusing statistical reductions and scaling steps into single kernels.

```mermaid
graph LR
    subgraph "Code Entity Space"
        RMS["mlx::core::fast::rms_norm<br/>([mlx/fast.cpp:53-121]())"]
        LN["mlx::core::fast::layer_norm<br/>([mlx/fast.cpp]()"]
        CE["mlx::core::fast::cross_entropy<br/>([mlx/fast.cpp:190]())"]
        RMSVJP["mlx::core::fast::RMSNormVJP<br/>([mlx/fast_primitives.h:75-98]())"]
    end

    subgraph "GPU Kernels"
        MetalRMS["RMSNorm::eval_gpu<br/>([mlx/fast_primitives.h:54]())"]
        CudaCE["CrossEntropy::eval_gpu<br/>([mlx/backend/cuda/cross_entropy.cu:133]())"]
    end

    RMS --> RMSVJP
    RMS --> MetalRMS
    CE --> CudaCE

    style RMS fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Figure 5.2:** Normalization operations and their associated VJP primitives and GPU evaluation routines.

These layers provide custom vector-Jacobian product primitives (`RMSNormVJP`, `LayerNormVJP`, `CrossEntropyVJP`) that compute backward gradients analytically or via specialized kernel routines rather than tracing through decomposed primitive graphs.

For details, see [Normalization Operations](#5.2).

**Sources:** `[mlx/fast.cpp:53-365]`, `[mlx/fast_primitives.h:39-218]`, `[python/src/fast.cpp:121-175]`, `[mlx/backend/cuda/cross_entropy.cu:28-90]`

---

## 5.3 Scaled Dot-Product Attention

The `scaled_dot_product_attention` function (`[mlx/fast.h:52-61]()`) computes multi-head attention:
$$\text{O} = \text{softmax}\left(\frac{Q K^T}{\sqrt{d_k}} + \text{mask}\right)V$$

```mermaid
graph TB
    subgraph "Code Entity Space"
        SDPA["mlx::core::fast::scaled_dot_product_attention<br/>([mlx/fast.h:52-61]())"]
        SDPAClass["ScaledDotProductAttention<br/>([mlx/fast_primitives.h]()"]
        SDPAVJP["ScaledDotProductAttentionVJP<br/>([mlx/fast_primitives.h]()"]
    end

    subgraph "Dispatch Logic"
        CheckTrain["Training Mode / Masking<br/>-> Fallback Path"]
        VectorKernel["Vector Attention (T_q <= 8)<br/>sdpa_vector"]
        FullKernel["Full Self Attention<br/>sdpa_full_self_attention_metal"]
    end

    SDPA --> SDPAClass
    SDPAClass --> CheckTrain
    SDPAClass --> VectorKernel
    SDPAClass --> FullKernel
    SDPAClass --> SDPAVJP

    style SDPA fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Figure 5.3:** SDPA dispatch hierarchy selecting between vector, full, and fallback paths based on sequence dimensions and training state.

Kernel selection depends on query sequence length (`T_q`), grouped-query attention (GQA) factors, mask types, and whether gradient tracking is active.

For details, see [Scaled Dot-Product Attention](#5.3).

**Sources:** `[mlx/fast.h:52-61]`, `[mlx/backend/no_gpu/primitives.cpp:26-53]`, `[python/src/fast.cpp:192-230]`

---

## 5.4 Rotary Positional Encoding

Rotary Positional Encoding (`rope`, `[mlx/fast.h:31-49]()`) applies rotary transformations to query and key tensors for transformer models.

```mermaid
graph LR
    subgraph "Code Entity Space"
        RoPEAPI["mlx::core::fast::rope<br/>([mlx/fast.h:31-49]())"]
        RoPEClass["mlx::core::fast::RoPE<br/>([mlx/fast_primitives.h:220-234]())"]
        MetalRoPE["RoPE::eval_gpu<br/>([mlx/backend/metal/rope.cpp:14-164]())"]
    end

    subgraph "Kernel Variants"
        Single["rope_single / rope_single_freqs<br/>([mlx/backend/metal/kernels/rope.metal:55-82]())"]
        Batch["rope / rope_freqs<br/>([mlx/backend/metal/kernels/rope.metal:155-210]())"]
    end

    RoPEAPI --> RoPEClass
    RoPEClass --> MetalRoPE
    MetalRoPE --> Single
    MetalRoPE --> Batch

    style RoPEAPI fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Figure 5.4:** Rotary Positional Encoding execution flow from Python/C++ API to Metal kernel variants.

The implementation handles both traditional interleaved layouts (`traditional=true`) and contiguous half-split layouts (`traditional=false`), optimizing single-token inference (`T=1`) and full-sequence tensor shapes across Metal and CUDA backends.

For details, see [Rotary Positional Encoding](#5.4).

**Sources:** `[mlx/fast.h:31-49]`, `[mlx/backend/metal/rope.cpp:1-166]`, `[mlx/backend/metal/kernels/rope.metal:1-212]`, `[python/tests/test_fast.py:11-50]`

---

## 5.5 User-Defined Custom Kernels

MLX provides APIs to define and JIT-compile custom GPU kernels directly from Python or C++ via `metal_kernel` (`[mlx/fast.h:77-85]()`) and `cuda_kernel` (`[mlx/fast.h:87-94]()`).

```mermaid
graph TB
    subgraph "Code Entity Space"
        MKAPI["mlx::core::fast::metal_kernel<br/>([mlx/fast.h:77-85]())"]
        CKAPI["mlx::core::fast::cuda_kernel<br/>([mlx/fast.h:87-94]())"]
        PreCK["mlx::core::fast::precompiled_cuda_kernel<br/>([mlx/fast.h:96-108]())"]
        PyFunc["PyCustomKernelFunction<br/>([python/src/fast.cpp:22-76]())"]
    end

    subgraph "Execution Pipeline"
        ParseArgs["Template Argument Parsing<br/>(Dtype, int, bool)"]
        JIT["JIT Compilation & Caching"]
        Dispatch["Grid & Threadgroup Dispatch"]
    end

    MKAPI --> PyFunc
    CKAPI --> PyFunc
    PyFunc --> ParseArgs
    ParseArgs --> JIT
    JIT --> Dispatch

    style MKAPI fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Figure 5.5:** Custom kernel pipeline for runtime signature generation, template parsing, and compilation.

These functions automatically parse input/output buffer bindings, handle template arguments (`TemplateArg`, `[mlx/fast.h:63]()), and manage execution grids for custom compute shaders.

For details, see [User-Defined Custom Kernels](#5.5).

**Sources:** `[mlx/fast.h:63-109]`, `[python/src/fast.cpp:20-115]`, `[docs/src/python/fast.rst:1-19]`

---

