<!-- source: DeepWiki mcp.deepwiki.com · repo uxlfoundation/oneDNN · page 3 CPU Backend Implementation · fetched 2026-11-17 -->

# CPU Backend Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/advanced/dpcpp_interoperability.md](doc/advanced/dpcpp_interoperability.md)
- [doc/advanced/int8_computations.md](doc/advanced/int8_computations.md)
- [doc/advanced/opencl_interoperability.md](doc/advanced/opencl_interoperability.md)
- [doc/advanced/primitive_cache.md](doc/advanced/primitive_cache.md)
- [doc/advanced/transition-to-dnnl.md](doc/advanced/transition-to-dnnl.md)
- [doc/performance_considerations/cpu_isa_hints.md](doc/performance_considerations/cpu_isa_hints.md)
- [doc/performance_considerations/dispatcher_control.md](doc/performance_considerations/dispatcher_control.md)
- [doc/performance_considerations/inspecting_jit.md](doc/performance_considerations/inspecting_jit.md)
- [doc/performance_considerations/profilers.md](doc/performance_considerations/profilers.md)
- [doc/usage_models/training_bf16.md](doc/usage_models/training_bf16.md)
- [src/cpu/aarch64/brgemm/brgemm.cpp](src/cpu/aarch64/brgemm/brgemm.cpp)
- [src/cpu/aarch64/brgemm/brgemm.hpp](src/cpu/aarch64/brgemm/brgemm.hpp)
- [src/cpu/aarch64/brgemm/brgemm_containers.cpp](src/cpu/aarch64/brgemm/brgemm_containers.cpp)
- [src/cpu/aarch64/brgemm/brgemm_containers.hpp](src/cpu/aarch64/brgemm/brgemm_containers.hpp)
- [src/cpu/aarch64/brgemm/brgemm_types.hpp](src/cpu/aarch64/brgemm/brgemm_types.hpp)
- [src/cpu/aarch64/brgemm/brgemm_utils.cpp](src/cpu/aarch64/brgemm/brgemm_utils.cpp)
- [src/cpu/aarch64/brgemm/brgemm_utils.hpp](src/cpu/aarch64/brgemm/brgemm_utils.hpp)
- [src/cpu/aarch64/brgemm/jit_brdgmm_kernel.cpp](src/cpu/aarch64/brgemm/jit_brdgmm_kernel.cpp)
- [src/cpu/aarch64/brgemm/jit_brdgmm_kernel.hpp](src/cpu/aarch64/brgemm/jit_brdgmm_kernel.hpp)
- [src/cpu/aarch64/brgemm/jit_brgemm_kernel.cpp](src/cpu/aarch64/brgemm/jit_brgemm_kernel.cpp)
- [src/cpu/aarch64/jit_brdgmm_dw_conv.cpp](src/cpu/aarch64/jit_brdgmm_dw_conv.cpp)
- [src/cpu/aarch64/jit_brdgmm_dw_conv.hpp](src/cpu/aarch64/jit_brdgmm_dw_conv.hpp)
- [src/cpu/aarch64/jit_brgemm_1x1_conv.cpp](src/cpu/aarch64/jit_brgemm_1x1_conv.cpp)
- [src/cpu/aarch64/jit_brgemm_1x1_conv.hpp](src/cpu/aarch64/jit_brgemm_1x1_conv.hpp)
- [src/cpu/aarch64/jit_brgemm_conv.cpp](src/cpu/aarch64/jit_brgemm_conv.cpp)
- [src/cpu/aarch64/jit_brgemm_conv.hpp](src/cpu/aarch64/jit_brgemm_conv.hpp)
- [src/cpu/aarch64/jit_brgemm_conv_comp_pad_kernel.cpp](src/cpu/aarch64/jit_brgemm_conv_comp_pad_kernel.cpp)
- [src/cpu/aarch64/jit_brgemm_conv_comp_pad_kernel.hpp](src/cpu/aarch64/jit_brgemm_conv_comp_pad_kernel.hpp)
- [src/cpu/aarch64/jit_brgemm_conv_utils.cpp](src/cpu/aarch64/jit_brgemm_conv_utils.cpp)
- [src/cpu/aarch64/jit_brgemm_post_ops.hpp](src/cpu/aarch64/jit_brgemm_post_ops.hpp)
- [src/cpu/aarch64/matmul/brgemm_matmul.cpp](src/cpu/aarch64/matmul/brgemm_matmul.cpp)
- [src/cpu/aarch64/matmul/brgemm_matmul.hpp](src/cpu/aarch64/matmul/brgemm_matmul.hpp)
- [src/cpu/aarch64/matmul/brgemm_matmul_reorders.cpp](src/cpu/aarch64/matmul/brgemm_matmul_reorders.cpp)
- [src/cpu/aarch64/matmul/brgemm_matmul_utils.cpp](src/cpu/aarch64/matmul/brgemm_matmul_utils.cpp)
- [src/cpu/aarch64/matmul/brgemm_matmul_utils.hpp](src/cpu/aarch64/matmul/brgemm_matmul_utils.hpp)
- [src/cpu/aarch64/ukernel/attr_params.cpp](src/cpu/aarch64/ukernel/attr_params.cpp)
- [src/cpu/aarch64/ukernel/attr_params.hpp](src/cpu/aarch64/ukernel/attr_params.hpp)
- [src/cpu/aarch64/ukernel/brgemm.cpp](src/cpu/aarch64/ukernel/brgemm.cpp)
- [src/cpu/aarch64/ukernel/brgemm.hpp](src/cpu/aarch64/ukernel/brgemm.hpp)
- [src/cpu/cpu_convolution_list.cpp](src/cpu/cpu_convolution_list.cpp)
- [src/cpu/gemm_convolution_utils.cpp](src/cpu/gemm_convolution_utils.cpp)
- [src/cpu/x64/brgemm/brgemm.cpp](src/cpu/x64/brgemm/brgemm.cpp)
- [src/cpu/x64/brgemm/brgemm_types.hpp](src/cpu/x64/brgemm/brgemm_types.hpp)
- [src/cpu/x64/brgemm/brgemm_utils.cpp](src/cpu/x64/brgemm/brgemm_utils.cpp)
- [src/cpu/x64/brgemm/jit_brdgmm_kernel.cpp](src/cpu/x64/brgemm/jit_brdgmm_kernel.cpp)
- [src/cpu/x64/brgemm/jit_brdgmm_kernel.hpp](src/cpu/x64/brgemm/jit_brdgmm_kernel.hpp)
- [src/cpu/x64/brgemm/jit_brgemm_amx_uker.cpp](src/cpu/x64/brgemm/jit_brgemm_amx_uker.cpp)
- [src/cpu/x64/brgemm/jit_brgemm_kernel.cpp](src/cpu/x64/brgemm/jit_brgemm_kernel.cpp)
- [src/cpu/x64/cpu_isa_traits.cpp](src/cpu/x64/cpu_isa_traits.cpp)
- [src/cpu/x64/cpu_isa_traits.hpp](src/cpu/x64/cpu_isa_traits.hpp)
- [src/cpu/x64/injectors/injector_utils.cpp](src/cpu/x64/injectors/injector_utils.cpp)
- [src/cpu/x64/injectors/injector_utils.hpp](src/cpu/x64/injectors/injector_utils.hpp)
- [src/cpu/x64/jit_brgemm_post_ops.cpp](src/cpu/x64/jit_brgemm_post_ops.cpp)
- [src/cpu/x64/jit_brgemm_post_ops.hpp](src/cpu/x64/jit_brgemm_post_ops.hpp)
- [src/cpu/x64/jit_generator.hpp](src/cpu/x64/jit_generator.hpp)
- [src/cpu/x64/matmul/amx_blocking_heuristics.cpp](src/cpu/x64/matmul/amx_blocking_heuristics.cpp)
- [src/cpu/x64/matmul/amx_blocking_heuristics.hpp](src/cpu/x64/matmul/amx_blocking_heuristics.hpp)
- [src/cpu/x64/matmul/brgemm_matmul.cpp](src/cpu/x64/matmul/brgemm_matmul.cpp)
- [src/cpu/x64/matmul/brgemm_matmul.hpp](src/cpu/x64/matmul/brgemm_matmul.hpp)
- [src/cpu/x64/matmul/brgemm_matmul_copy_utils.cpp](src/cpu/x64/matmul/brgemm_matmul_copy_utils.cpp)
- [src/cpu/x64/matmul/brgemm_matmul_copy_utils.hpp](src/cpu/x64/matmul/brgemm_matmul_copy_utils.hpp)
- [src/cpu/x64/matmul/brgemm_matmul_reorders.cpp](src/cpu/x64/matmul/brgemm_matmul_reorders.cpp)
- [src/cpu/x64/matmul/brgemm_matmul_utils.cpp](src/cpu/x64/matmul/brgemm_matmul_utils.cpp)
- [src/cpu/x64/matmul/brgemm_matmul_utils.hpp](src/cpu/x64/matmul/brgemm_matmul_utils.hpp)
- [tests/gtests/internals/test_env_vars_dnnl.cpp](tests/gtests/internals/test_env_vars_dnnl.cpp)
- [tests/gtests/internals/test_env_vars_onednn.cpp](tests/gtests/internals/test_env_vars_onednn.cpp)
- [tests/test_isa_common.hpp](tests/test_isa_common.hpp)

</details>



## Purpose and Scope

This page documents the CPU-specific implementation infrastructure in oneDNN, with a focus on the **BRGEMM (Blocked Reduced GEMM)** system that powers high-performance matrix operations on x64, AArch64, and RISC-V architectures. BRGEMM is the core computational engine for CPU primitives including MatMul, Convolution, and Inner Product.

For detailed information on specific primitives and architectures:
- MatMul primitive implementation: see [BRGEMM MatMul Primitive](#3.1)
- Convolution primitive implementation: see [BRGEMM Convolution Primitive](#3.2)
- AArch64 and RISC-V specific backends: see [AArch64 and RISC-V CPU Backends](#3.3)
- General primitive framework: see [Primitive Execution Framework](#2.2)

The CPU backend provides highly optimized kernels using:
- **AMX (Advanced Matrix Extensions)** for int8/bf16/fp16/fp8 on newer Intel CPUs [src/cpu/x64/cpu_isa_traits.hpp:145-150]()
- **AVX-512** with VNNI for int8 and bf16 operations [src/cpu/x64/cpu_isa_traits.hpp:135-137]()
- **AVX2** and **SSE4.1** fallbacks for broader CPU support [src/cpu/x64/cpu_isa_traits.hpp:129-133]()
- **JIT (Just-In-Time) compilation** via Xbyak for runtime code generation [src/cpu/x64/jit_generator.hpp:1-50]()

## BRGEMM Infrastructure Overview

BRGEMM (Blocked Reduced GEMM) is a batched, blocked matrix multiplication kernel that reduces the overhead of traditional GEMM by blocking large matrices into cache-friendly tiles and processing multiple small multiplications together.

**Key BRGEMM Types** [src/cpu/x64/brgemm/brgemm_types.hpp:34-45]():
- `brgemm_addr`: A and B arrays of pointers to matrices.
- `brgemm_offs`: Base address and array of offsets from base.
- `brgemm_strd`: Base address and fixed stride between matrices (most efficient for regular layouts).
- `brgemm_static_offs`: Base address and static array of fixed offsets.

Sources: [src/cpu/x64/brgemm/brgemm_types.hpp:34-60](), [src/cpu/x64/brgemm/brgemm.cpp:17-50]()

## BRGEMM System Architecture

The following diagram illustrates the relationship between configuration, kernel generation, and the parallel execution framework.

### System Entity Map
```mermaid
graph TD
    subgraph "Configuration & Heuristics"
        CONF["brgemm_matmul_conf_t<br/>Problem Configuration"]
        BLOCK["matmul_amx_blocking_params_t<br/>AMX Blocking Heuristics"]
        UTILS["brgemm_matmul_conf_utils_t<br/>Validation Helpers"]
        
        CONF --> UTILS
        UTILS --> BLOCK
    end
    
    subgraph "JIT Kernel Generation"
        FACTORY["brgemm_kernel_create<br/>Kernel Factory"]
        UKER["jit_brgemm_amx_uker_base_t<br/>AMX Microkernel"]
        KERN["jit_brgemm_kernel_t<br/>Standard AVX Kernel"]
        BRDGMM["jit_brdgmm_kernel_t<br/>Reduced Dimension Kernel"]
        
        FACTORY --> UKER
        FACTORY --> KERN
        FACTORY --> BRDGMM
    end
    
    subgraph "Data Preparation (Copy)"
        COPYA["jit_brgemm_matmul_copy_a_t<br/>Activation Preparation"]
        COPYB["jit_brgemm_matmul_copy_b_t<br/>Weights Preparation"]
        
        BLOCK -.-> COPYA
        BLOCK -.-> COPYB
    end
    
    subgraph "Execution"
        EXEC["brgemm_matmul_t::execute_body<br/>Parallel Execution"]
        PARAMS["brgemm_kernel_params_t<br/>Runtime Parameters"]
        
        UKER --> PARAMS
        KERN --> PARAMS
        EXEC --> PARAMS
    end
```
Sources: [src/cpu/x64/matmul/brgemm_matmul_utils.hpp:86-100](), [src/cpu/x64/brgemm/brgemm.cpp:82-108](), [src/cpu/x64/matmul/amx_blocking_heuristics.cpp:33-63]()

## Configuration System

The configuration system determines optimal blocking parameters and execution strategy based on problem dimensions, data types, and hardware capabilities.

### Configuration Structures
The `brgemm_matmul_conf_t` structure [src/cpu/x64/matmul/brgemm_matmul_utils.hpp:86-223]() stores the derived parameters for execution:
- **Dimensions**: `M`, `N`, `K`, `batch` [src/cpu/x64/matmul/brgemm_matmul_utils.hpp:88]().
- **Blocking**: `M_blk`, `N_blk`, `K_blk` and their respective tails [src/cpu/x64/matmul/brgemm_matmul_utils.hpp:89]().
- **Threading**: `nthr_k`, `nthr_m`, `nthr_n`, `nthr_b` for multi-dimensional parallelization [src/cpu/x64/matmul/brgemm_matmul_utils.hpp:138]().
- **ISA Info**: `is_amx` flag and `isa` traits [src/cpu/x64/matmul/brgemm_matmul_utils.hpp:101-203]().

### Blocking Heuristics
Heuristics are specialized by architecture. For AMX, the `matmul_amx_blocking_params_t` class [src/cpu/x64/matmul/amx_blocking_heuristics.cpp:33-63]() manages:
- **Cache Thresholds**: Selection based on L1/L2 core cache sizes [src/cpu/x64/matmul/amx_blocking_heuristics.cpp:84-94]().
- **Small Dimension Optimization**: `maybe_small_dims_heuristics` handles memory-bound cases where M, N, or K are small [src/cpu/x64/matmul/amx_blocking_heuristics.cpp:168-185]().
- **Tile Sizes**: Selecting `N_blk` from {16, 32, 48, 64} based on format tags [src/cpu/x64/matmul/brgemm_matmul_utils.cpp:52-81]().

Sources: [src/cpu/x64/matmul/brgemm_matmul_utils.hpp:86-223](), [src/cpu/x64/matmul/amx_blocking_heuristics.cpp:1-185]()

## Kernel Generation

oneDNN generates specialized assembly kernels for different CPU features.

### AMX Microkernel
The **`jit_brgemm_amx_uker_base_t`** [src/cpu/x64/brgemm/jit_brgemm_amx_uker.cpp:42-76]() handles AMX-specific tile management:
- **Tile Configuration**: Manages `amx_tile_configure` to set up the palette.
- **Post-ops Integration**: Uses `jit_uni_postops_injector` to fuse eltwise, binary, and sum operations directly into the kernel [src/cpu/x64/brgemm/jit_brgemm_amx_uker.cpp:102-108]().
- **FP8 Support**: Includes conversion logic for `f8_e5m2` and `f8_e4m3` data types [src/cpu/x64/brgemm/jit_brgemm_amx_uker.cpp:64-76]().

### Standard AVX Kernel
The **`jit_brgemm_kernel_t<Wmm>`** [src/cpu/x64/brgemm/jit_brgemm_kernel.cpp:48-96]() provides a template for vector-based architectures:
- `Wmm` is typically `Zmm` for AVX-512 or `Ymm` for AVX2 [src/cpu/x64/brgemm/jit_brgemm_kernel.cpp:154-156]().
- Supports **BF16 Emulation** on hardware without native instructions [src/cpu/x64/brgemm/jit_brgemm_kernel.cpp:137-141]().

Sources: [src/cpu/x64/brgemm/jit_brgemm_amx_uker.cpp:42-137](), [src/cpu/x64/brgemm/jit_brgemm_kernel.cpp:48-145]()

## Data Copy Utilities

Optimal BRGEMM performance often requires reordering data into blocked formats (e.g., VNNI layout for int8/bf16).

### Activation/Source Copy (Copy A)
**`jit_brgemm_matmul_copy_a_impl_t`** [src/cpu/x64/matmul/brgemm_matmul_copy_utils.cpp:38-65]() prepares the source matrix:
- **VNNI Granularity**: Handles sub-blocking requirements for different data types [src/cpu/x64/matmul/brgemm_matmul_copy_utils.cpp:47-49]().
- **Compensation**: Computes zero-point compensation for quantization during the copy phase [src/cpu/x64/matmul/brgemm_matmul_copy_utils.cpp:54-57]().
- **FP16 Instructions**: Uses native `vcvtph2psx` when available [src/cpu/x64/matmul/brgemm_matmul_copy_utils.cpp:59-61]().

### Weights Copy (Copy B)
Weights are often blocked by the N dimension (e.g., `BA16a64b4a`) to match the BRGEMM kernel's expected layout [src/cpu/x64/matmul/brgemm_matmul_utils.cpp:52-81]().

Sources: [src/cpu/x64/matmul/brgemm_matmul_copy_utils.cpp:38-195](), [src/cpu/x64/matmul/brgemm_matmul_utils.cpp:52-81]()

## Execution Model

The execution model handles the multi-dimensional loop nest and parallel distribution of work.

### Loop Hierarchy and Threading
The execution framework splits work across `M`, `N`, and `K` dimensions:
1. **M/N/Batch Parallelism**: Distributed across `nthr_bmn` threads [src/cpu/x64/matmul/brgemm_matmul_utils.cpp:106-109]().
2. **K Parallelism**: If `nthr_k > 1`, threads perform partial reductions into a scratchpad buffer [src/cpu/x64/matmul/amx_blocking_heuristics.cpp:78-79]().
3. **Execution Order**: `is_thread_chunks_exec_order_horizontal` determines if threads prioritize M or N cache locality [src/cpu/x64/matmul/brgemm_matmul_utils.cpp:117-131]().

### Kernel Execution Flow
```mermaid
sequenceDiagram
    participant P as Primitive::execute
    participant B as brgemm_kernel_execute
    participant K as JIT_Kernel (Assembly)
    
    P->>B: Passes brgemm_kernel_params_t
    B->>K: Calls JIT'd function pointer
    Note over K: 1. Load tiles/registers
    Note over K: 2. Loop over Batch Size (BS)
    Note over K: 3. Compute (tdpb* / vfmadd*)
    Note over K: 4. Apply Post-ops (if requested)
    K-->>B: Return
    B-->>P: Return
```
Sources: [src/cpu/x64/brgemm/brgemm.cpp:82-108](), [src/cpu/x64/brgemm/brgemm.cpp:138-178](), [src/cpu/x64/matmul/brgemm_matmul.cpp:53-100]()

## Architecture Support Summary

| ISA | Features | Implementation |
|-----|----------|----------------|
| **AMX** | `int8`, `bf16`, `f16`, `fp8`, `bf32` | `jit_brgemm_amx_uker_base_t` [src/cpu/x64/brgemm/jit_brgemm_amx_uker.cpp:42]() |
| **AVX-512** | `f32`, `int8` (VNNI), `bf16` | `jit_brgemm_kernel_t<Zmm>` [src/cpu/x64/brgemm/jit_brgemm_kernel.cpp:48]() |
| **AVX2** | `f32`, `int8` | `jit_brgemm_kernel_t<Ymm>` [src/cpu/x64/brgemm/jit_brgemm_kernel.cpp:154]() |
| **AArch64** | `f32`, `sve_512` | `brgemm_convolution_fwd_t<sve_512>` [src/cpu/cpu_convolution_list.cpp:153]() |
| **RISC-V** | `RVV` | `rvv_brgemm_conv` [src/cpu/cpu_convolution_list.cpp:78]() |

Sources: [src/cpu/x64/cpu_isa_traits.hpp:127-155](), [src/cpu/cpu_convolution_list.cpp:33-82]()

---

