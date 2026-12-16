<!-- source: DeepWiki mcp.deepwiki.com · repo mirage-project/mirage · extra page Hopper and Blackwell Optimizations · fetched 2026-11-17 -->

# Hopper and Blackwell Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/qwen3/demo_hopper.py](demo/qwen3/demo_hopper.py)
- [include/mirage/persistent_kernel/tasks/blackwell/dflash_attention_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/dflash_attention_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/dflash_kv_store_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/dflash_kv_store_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/dflash_norm_rope_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/dflash_norm_rope_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/sm100_ptx.cuh](include/mirage/persistent_kernel/tasks/blackwell/sm100_ptx.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/barrier.cuh](include/mirage/persistent_kernel/tasks/hopper/barrier.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/linear_swapAB_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/linear_swapAB_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/matmul_demo_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/matmul_demo_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/moe_linear_swapAB_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/moe_linear_swapAB_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/tma.cuh](include/mirage/persistent_kernel/tasks/hopper/tma.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/utils.cuh](include/mirage/persistent_kernel/tasks/hopper/utils.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh](include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh)
- [python/mirage/mpk/models/dflash/__init__.py](python/mirage/mpk/models/dflash/__init__.py)
- [python/mirage/mpk/models/dflash/builder.py](python/mirage/mpk/models/dflash/builder.py)
- [tests/runtime_python/cute/hopper/gemm.cu](tests/runtime_python/cute/hopper/gemm.cu)
- [tests/runtime_python/hopper-moe/runtime_kernel_wrapper_moe_hopper.cu](tests/runtime_python/hopper-moe/runtime_kernel_wrapper_moe_hopper.cu)
- [tests/runtime_python/hopper-moe/setup.py](tests/runtime_python/hopper-moe/setup.py)
- [tests/runtime_python/hopper-moe/test_moe_w13_linear_hopper.py](tests/runtime_python/hopper-moe/test_moe_w13_linear_hopper.py)
- [tests/runtime_python/hopper-moe/test_moe_w2_linear_hopper.py](tests/runtime_python/hopper-moe/test_moe_w2_linear_hopper.py)
- [tests/runtime_python/hopper/runtime_kernel_wrapper_hopper.cu](tests/runtime_python/hopper/runtime_kernel_wrapper_hopper.cu)
- [tests/runtime_python/hopper/setup.py](tests/runtime_python/hopper/setup.py)
- [tests/runtime_python/hopper/test_multitoken_paged_attention_hopper.py](tests/runtime_python/hopper/test_multitoken_paged_attention_hopper.py)

</details>



This page documents architecture-specific optimizations for NVIDIA Hopper (compute capability 9.0+) and Blackwell (compute capability 10.0+) GPUs in Mirage. These optimizations leverage hardware features like TMA (Tensor Memory Accelerator), WGMMA (Warp Group Matrix Multiply Accumulate), and SM100-specific instructions to achieve superior performance for LLM inference workloads.

For general kernel implementations that work across architectures, see [Linear Algebra Kernels](3.5.1) and [Attention Kernels](3.5.2).

## Architecture Feature Overview

Hopper and Blackwell architectures introduce significant hardware improvements over previous generations:

```mermaid
graph TB
    subgraph "Ampere (SM 8.x)"
        A_SMEM["96KB Shared Memory"]
        A_ASYNC["cp.async<br/>Software-managed"]
        A_MMA["WMMA Instructions<br/>Standard MMA"]
    end
    
    subgraph "Hopper (SM 9.x)"
        H_SMEM["227KB Shared Memory"]
        H_TMA["TMA Units<br/>Hardware-accelerated<br/>Async Copy"]
        H_WGMMA["WGMMA Instructions<br/>Warp Group Level<br/>64x64x16 atoms"]
        H_BARRIER["Async Barriers<br/>Transaction-based"]
    end
    
    subgraph "Blackwell (SM 10.x)"
        B_SMEM["Enhanced Memory"]
        B_UMMA["UMMA Instructions<br/>Universal MMA"]
        B_SM100["SM100 PTX<br/>dflash optimizations"]
        B_MULTICAST["2SM Multicast<br/>Hardware-level data sharing"]
    end
    
    A_SMEM --> H_SMEM
    A_ASYNC --> H_TMA
    A_MMA --> H_WGMMA
    H_SMEM --> B_SMEM
    H_WGMMA --> B_UMMA
    H_TMA --> B_SM100
```

**Sources:** [demo/qwen3/demo_hopper.py:12-49](), [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh:93-100]()

### Key Features by Architecture

| Feature | Hopper (SM 9.0) | Blackwell (SM 10.0) |
|---------|-----------------|---------------------|
| Shared Memory | Up to 227KB | Enhanced capacity |
| Async Copy | TMA (hardware-accelerated) | Enhanced TMA / dflash |
| Matrix Multiply | WGMMA (warp group level) | UMMA / SM100 Specialized |
| Barriers | Async transaction barriers | Enhanced barriers |
| Attention | Paged Attention (Hopper) | dflash Attention (Blackwell) |

**Sources:** [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh:93-100](), [include/mirage/persistent_kernel/tasks/blackwell/dflash_attention_sm100.cuh:1-50]()

## TMA (Tensor Memory Accelerator)

TMA is a hardware unit in Hopper that accelerates asynchronous memory transfers between global and shared memory. Unlike software-managed `cp.async`, TMA operations are managed by dedicated hardware using descriptors.

### TMA Descriptor Creation
Mirage uses `fill_tma_desc` to populate the `CUtensorMap` structure, which defines the global memory shape, stride, and shared memory box size.

```mermaid
graph TB
    INPUT["Tensor Metadata<br/>dims, strides, ptr"]
    
    INPUT --> SHAPE["Global Memory Shape<br/>gmem_shape[2]"]
    INPUT --> STRIDE["Global Memory Stride<br/>gmem_stride[2]"]
    INPUT --> BOX["Shared Memory Box<br/>smem_shape[2]"]
    
    SHAPE --> DESC["CUtensorMap<br/>TMA Descriptor"]
    STRIDE --> DESC
    BOX --> DESC
    
    DESC --> API["fill_tma_desc<br/>Runtime Utility"]
```

**Sources:** [tests/runtime_python/hopper-moe/runtime_kernel_wrapper_moe_hopper.cu:151-165]()

The `tma_2d` class encapsulates these descriptors for specific kernel configurations, such as weights in MoE or Linear layers [tests/runtime_python/hopper/runtime_kernel_wrapper_hopper.cu:103-161]().

### TMA in Linear Kernels
The Hopper linear kernel (`linear_swapAB_kernel_hopper`) demonstrates TMA usage with explicit barrier synchronization [include/mirage/persistent_kernel/tasks/hopper/linear_swapAB_hopper.cuh:212-264](). It calculates offsets for `SHARED_INPUT_BARRIER_OFFSET` and `SHARED_WEIGHT_BARRIER_OFFSET` to track data arrival [include/mirage/persistent_kernel/tasks/hopper/linear_swapAB_hopper.cuh:115-121]().

## WGMMA (Warp Group Matrix Multiply Accumulate)

WGMMA operates at warp group granularity (128 threads) and provides higher throughput than previous MMA instructions.

### Matrix Descriptors
WGMMA uses matrix descriptors (`mma_descriptor`) that encode shared memory addresses and swizzle modes [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh:46-91]().

```mermaid
graph LR
    SMEM["Shared Memory<br/>Swizzled Layout<br/>smem_tma<B,M,S>"]
    
    SMEM --> DESC_CLASS["mma_descriptor<SMEM>"]
    DESC_CLASS --> DESC_VAL["Descriptor Value<br/>64-bit encoded"]
    
    DESC_VAL --> WGMMA["wgmma.mma_async.sync.aligned"]
```

**Sources:** [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh:46-91]()

### WGMMA in Linear Kernel
Example from `linear_swapAB_kernel_hopper` using `wgmma_m64n16k16_bf16bf16bf32` [include/mirage/persistent_kernel/tasks/hopper/linear_swapAB_hopper.cuh:269-314]():
1. **Arrive**: `warpgroup_arrive()` starts the operation.
2. **Commit**: `warpgroup_commit_batch()` tracks the group [include/mirage/persistent_kernel/tasks/hopper/wgmma.cuh:93-100]().
3. **Wait**: `wgmma_async_wait<0>()` ensures completion before reading results.

## MoE (Mixture of Experts) Optimizations

Mirage implements specialized MoE kernels for Hopper using TMA and WGMMA via the `moe_linear_sm90_task_impl` function [include/mirage/persistent_kernel/tasks/hopper/moe_linear_swapAB_hopper.cuh:95-102]().

### MoE Shared Storage
The `MoESharedStorage` struct manages pipelined buffers for A and B matrices [include/mirage/persistent_kernel/tasks/hopper/moe_linear_swapAB_hopper.cuh:50-74]():
- `A`, `B`: Shared memory for weights and inputs.
- `a_full_mbar_ptr`, `b_full_mbar_ptr`: Barriers for TMA transaction tracking.

### MoE Implementation
The implementation uses `cute::local_tile` and `cute::make_tiled_mma` to partition work across the warp group [include/mirage/persistent_kernel/tasks/hopper/moe_linear_swapAB_hopper.cuh:118-139]().

## Blackwell (SM100) Specific Optimizations

Blackwell optimizations focus on the **dflash** attention mechanism and SM100 PTX instructions.

### dflash Attention Mechanism
The `dflash` implementation includes several specialized kernels for Blackwell:
- `dflash_attention_sm100`: Main attention loop using Blackwell-specific UMMA/MMA instructions [include/mirage/persistent_kernel/tasks/blackwell/dflash_attention_sm100.cuh:185-200]().
- `dflash_norm_rope_sm100`: Per-head RMSNorm and RoPE application within the persistent kernel [include/mirage/persistent_kernel/tasks/blackwell/dflash_norm_rope_sm100.cuh:35-42]().
- `dflash_kv_store_sm100`: Standalone paged KV-cache store for writing projected K/V tokens into the draft cache [include/mirage/persistent_kernel/tasks/blackwell/dflash_kv_store_sm100.cuh:39-45]().

### SM100 Instruction Mapping
The codebase maps system-level attention logic to SM100-specific code entities:

```mermaid
graph TB
    subgraph "Blackwell Runtime Space"
        MODEL["DFlash Builder<br/>builder.py"]
        K_STORE["KV Store<br/>dflash_kv_store_sm100"]
        ATTN_EXEC["Attention Execution<br/>dflash_attention_sm100"]
    end
    
    subgraph "Code Entity Space"
        PTX["sm100_ptx.cuh<br/>Inline Assembly"]
        ROPE["dflash_norm_rope_sm100.cuh<br/>RMSNorm + RoPE"]
        TMA_2D["tma.cuh<br/>TMA Descriptors"]
    end
    
    MODEL --> ATTN_EXEC
    ATTN_EXEC --> PTX
    K_STORE --> TMA_2D
    ATTN_EXEC --> ROPE
```

**Sources:** [include/mirage/persistent_kernel/tasks/blackwell/dflash_attention_sm100.cuh:1-50](), [include/mirage/persistent_kernel/tasks/blackwell/sm100_ptx.cuh:1-30](), [python/mirage/mpk/models/dflash/builder.py:1-40]()

## Performance Tuning

### Grid Size Heuristics
For Hopper, grid sizes are tuned based on layer characteristics [demo/qwen3/demo_hopper.py:12-29]():
- **Linear with Residual**: Typically `size // 64` as they are more memory-bound [demo/qwen3/demo_hopper.py:15-18]().
- **LM Head**: Partitioned to `size // 256` due to large output dimensions [demo/qwen3/demo_hopper.py:20-21]().
- **Standard Linear**: Optimized to use 128, 96, or 64 SMs [demo/qwen3/demo_hopper.py:22-28]().

### Build Configuration
Hopper and Blackwell kernels require specific NVCC flags for the SM90a and SM100 architectures [tests/runtime_python/hopper/setup.py:46-58]():
- `-DMIRAGE_GRACE_HOPPER` [tests/runtime_python/hopper/setup.py:47]()
- `-DMPK_TARGET_CC=90` (for Hopper) [tests/runtime_python/hopper/setup.py:49]()
- `-gencode=arch=compute_90a,code=sm_90a` [tests/runtime_python/hopper/setup.py:52]()

**Sources:** [demo/qwen3/demo_hopper.py:12-29](), [tests/runtime_python/hopper/setup.py:46-58]()

---

