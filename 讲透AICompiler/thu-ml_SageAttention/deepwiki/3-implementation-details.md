<!-- source: DeepWiki mcp.deepwiki.com · repo thu-ml/SageAttention · page 3 Implementation Details · fetched 2026-11-17 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/cp_async.cuh](csrc/cp_async.cuh)
- [csrc/math.cuh](csrc/math.cuh)
- [csrc/mma.cuh](csrc/mma.cuh)
- [csrc/numeric_conversion.cuh](csrc/numeric_conversion.cuh)
- [csrc/permuted_smem.cuh](csrc/permuted_smem.cuh)

</details>



This page documents the low-level kernel implementations that power SageAttention's attention computation. It covers the architecture-specific CUDA kernels (SM80, SM89, SM90) and the portable Triton kernels, along with the utility functions and data structures they depend on.

For high-level API usage and integration patterns, see [Usage and Integration](#5). For quantization preprocessing, see [Quantization System](#2.3). For kernel selection logic, see [Kernel Dispatch System](#2.2).

## Overview of Kernel Architecture

SageAttention implements attention computation using two backend approaches:

1. **CUDA Kernels**: Hand-optimized CUDA/C++ implementations targeting specific GPU architectures with specialized instructions (tensor cores, TMA, WGMMA). For details, see [CUDA Kernels](#3.1).
2. **Triton Kernels**: Higher-level Python-based implementations using Triton that compile to efficient GPU code across multiple architectures. For details, see [Triton Kernels](#3.2).

Both backends compute attention using the same mathematical approach: quantize Q and K to INT8, compute QK^T using integer tensor cores, apply softmax, then compute P*V. The key differences lie in memory management strategies, instruction selection, and accumulation precision.

### Natural Language to Code Entity Space: Dispatch and Kernels

```mermaid
graph TB
    subgraph "Kernel Selection"
        Dispatch["core.py<br/>sageattn() dispatcher"]
    end
    
    subgraph "CUDA Backend"
        SM80["qk_int_sv_f16_cuda_sm80.cu<br/>qk_int_sv_f16_attn_kernel<br/>INT8 QK + FP16 PV<br/>Ampere Tensor Cores"]
        SM89["qk_int_sv_f8_cuda_sm89.cu<br/>qk_int_sv_f8_attn_kernel<br/>INT8 QK + FP8 PV<br/>Ada Tensor Cores"]
        SM90["qk_int_sv_f8_cuda_sm90.cu<br/>qk_int8_sv_f8_attn_kernel<br/>INT8 QK + FP8 PV<br/>TMA + WGMMA"]
    end
    
    subgraph "Triton Backend"
        TritonStd["attn_qk_int8_per_block.py<br/>_attn_fwd kernel<br/>Standard Attention"]
        TritonCausal["attn_qk_int8_per_block_causal.py<br/>_attn_fwd kernel<br/>Causal Masking"]
        TritonVarlen["attn_qk_int8_block_varlen.py<br/>_attn_fwd kernel<br/>Variable Length"]
    end
    
    Dispatch -->|"SM80/81"| SM80
    Dispatch -->|"SM86"| TritonStd
    Dispatch -->|"SM89/120"| SM89
    Dispatch -->|"SM90"| SM90
    Dispatch -->|"causal=True"| TritonCausal
    Dispatch -->|"varlen=True"| TritonVarlen
    
    SM80 -->|"CTA_Q=128<br/>CTA_K=64<br/>WARP_Q=32"| TensorOps80["MMA m16n16k32<br/>INT8xINT8→INT32"]
    SM90 -->|"CTA_Q=64<br/>CTA_K=128<br/>NUM_THREADS=128"| TensorOps90["WGMMA<br/>Warpgroup Operations"]
    
    TritonStd -->|"BLOCK_M=128<br/>BLOCK_N=64"| TritonOps["tl.dot<br/>tl.math.exp2"]
```

**Sources:** [sageattention/core.py](), [csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:1-1380](), [csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:1-916](), [sageattention/triton/attn_qk_int8_per_block.py:1-184]()

---

## CUDA Kernel Implementations

The CUDA backend provides specialized implementations for different NVIDIA architectures. These kernels utilize low-level PTX instructions and manual memory management to achieve peak performance.

- **SM80 (Ampere)**: Uses `mma.sync.aligned.m16n16k32.row.col.s32.s8.s8.s32` for INT8 QK computation and `mma.sync.aligned.m16n16k16.row.col.f32.f16.f16.f32` for PV computation [csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:34-42]().
- **SM89 (Ada)**: Optimizes for RTX 40-series by using FP8 for the value matrix and PV computation.
- **SM90 (Hopper)**: Leverages **TMA (Tensor Memory Accelerator)** for bulk data movement [csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:68-82]() and **WGMMA (Warpgroup MMA)** for high-throughput computation [csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:270-283]().

For details on architecture-specific optimizations, see [CUDA Kernels](#3.1).

**Sources:** [csrc/qattn/qk_int_sv_f16_cuda_sm80.cu:44-53](), [csrc/qattn/qk_int_sv_f8_cuda_sm90.cu:29-51]()

---

## Triton Kernel Implementations

Triton kernels provide high-performance, portable attention implementations. They are particularly used for SM86 (Ampere RTX 30-series) and for features like causal masking and variable-length sequences.

- **Standard Attention**: Implemented in `attn_qk_int8_per_block.py`, using `tl.dot` for INT8 matrix multiplication [sageattention/triton/attn_qk_int8_per_block.py:21-73]().
- **Causal Attention**: Uses a two-stage approach in `attn_qk_int8_per_block_causal.py` to handle the triangular mask efficiently without redundant computation [sageattention/triton/attn_qk_int8_per_block_causal.py:21-66]().
- **Variable Length**: Uses cumulative sequence length indices (`cu_seqlens_q`, `cu_seqlens_k`) to process batches of sequences with different lengths [sageattention/triton/attn_qk_int8_block_varlen.py:59-122]().

For details on the Triton implementation logic and software pipelining, see [Triton Kernels](#3.2).

**Sources:** [sageattention/triton/attn_qk_int8_per_block.py:1-184](), [sageattention/triton/attn_qk_int8_per_block_causal.py:1-160](), [sageattention/triton/attn_qk_int8_block_varlen.py:1-151]()

---

## Low-level Utilities

The CUDA kernels rely on a set of common utilities and headers that abstract hardware-specific instructions and provide optimized math operations.

### Math and Conversion Space

```mermaid
graph LR
    subgraph "Math Utilities (math.cuh)"
        EXP["ptx_exp2<br/>ex2.approx.f32"]
        LOG["ptx_log2<br/>lg2.approx.f32"]
        TANH["tanh<br/>tanh.approx.f32"]
    end

    subgraph "Numeric Conversion (numeric_conversion.cuh)"
        F32_TO_I8["float_to_int8_rn<br/>cvt.rni.sat.s8.f32"]
        F32_TO_FP8["floatx4_to_e4m3x4<br/>cvt.rn.satfinite.e4m3x2.f32"]
    end

    subgraph "MMA Abstractions (mma.cuh / wgmma.cuh)"
        LDM["ldmatrix_m8n8x4<br/>ldmatrix.sync.aligned"]
        MMA80["mma_sync_m16n8k16_row_col_f16f16f32"]
    end

    EXP -->|Used in| Softmax["Online Softmax Update"]
    F32_TO_I8 -->|Used in| Quant["Quantization Pipeline"]
    LDM -->|Used in| SM80_K["SM80 Kernel"]
```

**Key Utility Components:**
- **PTX Math**: Wrappers for fast hardware approximations like `ptx_exp2`, `ptx_log2`, and `tanh` in `csrc/math.cuh` [csrc/math.cuh:43-57]().
- **Numeric Conversion**: Optimized routines for casting between FP32, FP16, INT8, and FP8 formats in `csrc/numeric_conversion.cuh` [csrc/numeric_conversion.cuh:144-149]().
- **Memory Helpers**: `cp_async.cuh` provides wrappers for asynchronous global-to-shared memory copies [csrc/cp_async.cuh:71-85](), while `permuted_smem.cuh` handles swizzled shared memory layouts to avoid bank conflicts [csrc/permuted_smem.cuh:86-94]().
- **Dispatching**: `csrc/dispatch_utils.h` contains macros like `DISPATCH_HEAD_DIM` to instantiate kernel templates for various runtime parameters.

For details on these low-level building blocks, see [Low-level Utilities](#3.3).

**Sources:** [csrc/math.cuh:1-154](), [csrc/numeric_conversion.cuh:1-149](), [csrc/mma.cuh:74-103](), [csrc/cp_async.cuh:1-140](), [csrc/permuted_smem.cuh:1-180]()

---

