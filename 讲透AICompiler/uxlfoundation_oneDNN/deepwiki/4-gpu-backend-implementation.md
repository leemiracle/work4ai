<!-- source: DeepWiki mcp.deepwiki.com · repo uxlfoundation/oneDNN · page 4 GPU Backend Implementation · fetched 2026-11-17 -->

# GPU Backend Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gpu/intel/compute/device_info.cpp](src/gpu/intel/compute/device_info.cpp)
- [src/gpu/intel/compute/device_info.hpp](src/gpu/intel/compute/device_info.hpp)
- [src/gpu/intel/conv/jit/config.cpp](src/gpu/intel/conv/jit/config.cpp)
- [src/gpu/intel/conv/jit/normalization.cpp](src/gpu/intel/conv/jit/normalization.cpp)
- [src/gpu/intel/conv/jit/plan.cpp](src/gpu/intel/conv/jit/plan.cpp)
- [src/gpu/intel/conv/jit/v2/kernel_desc.cpp](src/gpu/intel/conv/jit/v2/kernel_desc.cpp)
- [src/gpu/intel/conv/jit/zp_plan.cpp](src/gpu/intel/conv/jit/zp_plan.cpp)
- [src/gpu/intel/jit/grf_usage.cpp](src/gpu/intel/jit/grf_usage.cpp)
- [src/gpu/intel/jit/ir/README.md](src/gpu/intel/jit/ir/README.md)
- [src/gpu/intel/jit/ir/eltwise.hpp](src/gpu/intel/jit/ir/eltwise.hpp)
- [src/gpu/intel/jit/ir/epilogue.cpp](src/gpu/intel/jit/ir/epilogue.cpp)
- [src/gpu/intel/jit/ir/post_ops.cpp](src/gpu/intel/jit/ir/post_ops.cpp)
- [src/gpu/intel/jit/ir/post_ops.hpp](src/gpu/intel/jit/ir/post_ops.hpp)
- [src/gpu/intel/jit/ir/reduce.cpp](src/gpu/intel/jit/ir/reduce.cpp)
- [src/gpu/intel/jit/ir/reduce.hpp](src/gpu/intel/jit/ir/reduce.hpp)
- [src/gpu/intel/jit/ir/send_plan.cpp](src/gpu/intel/jit/ir/send_plan.cpp)
- [src/gpu/intel/jit/ir/slm_reduce_builder.cpp](src/gpu/intel/jit/ir/slm_reduce_builder.cpp)
- [src/gpu/intel/jit/ir/tensor.cpp](src/gpu/intel/jit/ir/tensor.cpp)
- [src/gpu/intel/jit/ir/tensor.hpp](src/gpu/intel/jit/ir/tensor.hpp)
- [src/gpu/intel/jit/ir/tensor_config.cpp](src/gpu/intel/jit/ir/tensor_config.cpp)
- [src/gpu/intel/jit/ir/tensor_config.hpp](src/gpu/intel/jit/ir/tensor_config.hpp)
- [src/gpu/intel/jit/pass/slm.cpp](src/gpu/intel/jit/pass/slm.cpp)
- [src/gpu/intel/jit/utils/iterator.hpp](src/gpu/intel/jit/utils/iterator.hpp)
- [src/gpu/intel/ocl/hw_info.cpp](src/gpu/intel/ocl/hw_info.cpp)
- [src/gpu/intel/ocl/hw_info.hpp](src/gpu/intel/ocl/hw_info.hpp)
- [src/gpu/intel/pool/jit/ir_builder.cpp](src/gpu/intel/pool/jit/ir_builder.cpp)
- [src/gpu/intel/reorder/jit/tiler.cpp](src/gpu/intel/reorder/jit/tiler.cpp)
- [src/gpu/intel/sycl/compat.cpp](src/gpu/intel/sycl/compat.cpp)
- [src/gpu/intel/sycl/compat.hpp](src/gpu/intel/sycl/compat.hpp)
- [src/gpu/intel/sycl/device_info.cpp](src/gpu/intel/sycl/device_info.cpp)
- [src/gpu/intel/sycl/interop_kernel.cpp](src/gpu/intel/sycl/interop_kernel.cpp)
- [src/gpu/intel/sycl/utils.cpp](src/gpu/intel/sycl/utils.cpp)
- [src/gpu/intel/sycl/utils.hpp](src/gpu/intel/sycl/utils.hpp)
- [src/gpu/intel/utils.hpp](src/gpu/intel/utils.hpp)
- [src/gpu/intel/ze/CMakeLists.txt](src/gpu/intel/ze/CMakeLists.txt)
- [src/xpu/sycl/compat.cpp](src/xpu/sycl/compat.cpp)
- [src/xpu/sycl/utils.cpp](src/xpu/sycl/utils.cpp)
- [src/xpu/sycl/utils.hpp](src/xpu/sycl/utils.hpp)

</details>



## Purpose and Scope

This document provides an overview of the GPU backend implementation in oneDNN, covering the architecture, JIT compilation strategies, and runtime infrastructure for Intel GPUs. The GPU backend supports OpenCL and SYCL execution models and provides two primary JIT compilation paths: a DSL-based approach for GEMM operations (gemmstone framework) and an IR-based approach for convolution and other operations.

Detailed documentation for specific subsystems:
- GPU GEMM JIT generation using gemmstone: see [GPU GEMM JIT Generation](#4.1)
- IR-based JIT compilation infrastructure: see [GPU JIT IR Core System](#4.2)
- Tensor abstractions and memory operations: see [GPU JIT Tensor and Memory System](#4.3)
- Attention operations: see [SDPA Primitive for Attention](#4.4)
- Vendor-specific backends (NVIDIA/AMD): see [Vendor GPU Backends (NVIDIA, AMD, Generic SYCL)](#4.5)

For CPU backend implementation, see [CPU Backend Implementation](#3).

---

## Architecture Overview

The GPU backend implements primitives through Just-In-Time (JIT) compilation, generating optimized GPU kernels at runtime based on problem specifications. The architecture consists of three main layers: primitive descriptors, JIT compilation systems, and runtime infrastructure.

### Component Architecture

```mermaid
graph TB
    subgraph "Primitive Layer"
        GPUMATMUL["GPU MatMul<br/>ref_matmul_t<br/>gen_gemm_t"]
        GPUCONV["GPU Convolution<br/>gen_convolution_fwd_t<br/>IR-based"]
        GPUSDPA["GPU SDPA<br/>ref_sdpa_t<br/>micro_sdpa_t"]
        GPUNORM["GPU Normalization<br/>ref_batch_normalization_t"]
    end
    
    subgraph "JIT Compilation Systems"
        GEMMDSL["GEMM DSL Builder<br/>generator_dsl_t<br/>gemmstone framework"]
        IRJIT["IR JIT Compiler<br/>ir_builder_t<br/>compute_builder_t"]
        MICROKERNEL["Micro-kernel CL<br/>micro_sdpa.cl<br/>tile_ops.h"]
    end
    
    subgraph "Code Generation"
        NGEN["ngen Assembly<br/>generator_base_t<br/>EU instruction emit"]
        OPENCL["OpenCL C<br/>String-based kernels<br/>Runtime compilation"]
    end
    
    subgraph "Runtime Infrastructure"
        KERNEL["compute::kernel_t<br/>Compiled kernel object"]
        ENGINE["compute::engine_t<br/>GPU device manager"]
        STREAM["compute::stream_t<br/>Command queue"]
        DEVICEINFO["device_info_t<br/>Hardware capabilities"]
    end
    
    GPUMATMUL --> GEMMDSL
    GPUMATMUL --> IRJIT
    GPUCONV --> IRJIT
    GPUSDPA --> MICROKERNEL
    GPUNORM --> OPENCL
    
    GEMMDSL --> NGEN
    IRJIT --> OPENCL
    MICROKERNEL --> OPENCL
    
    NGEN --> KERNEL
    OPENCL --> KERNEL
    
    KERNEL --> ENGINE
    ENGINE --> STREAM
    DEVICEINFO -.queries.-> GEMMDSL
```

Sources: [src/gpu/intel/compute/device_info.hpp:182-207](), [src/gpu/intel/conv/jit/config.cpp:125-204]()

### Primitive Implementation Strategy

GPU primitives follow one of several implementation approaches based on performance requirements and hardware features:

| Approach | Primitives | Code Generation | Characteristics |
|----------|------------|----------------|-----------------|
| **GEMM DSL** | MatMul, Inner Product | ngen (EU assembly) | High performance, architecture-aware, Xe-specific |
| **IR-Based** | Convolution, Pooling, Reorder | OpenCL C via IR | Flexible, portable, complex optimization passes |
| **Micro-kernel** | SDPA (Attention) | Hand-written OpenCL C | Specialized, tuned for specific tile operations |
| **Vendor** | NVIDIA/AMD | cuDNN / MIOpen | Direct integration with vendor-provided libraries |

---

## JIT Compilation Strategies

### Overview of Compilation Paths

The library utilizes different compilation paths depending on the target architecture (e.g., `gpu_arch_t::xe_hpc` vs `xe_lp`) and operation type.

```mermaid
graph LR
    subgraph "Input"
        PRIMDESC["Primitive Descriptor<br/>Operation configuration"]
    end
    
    subgraph "GEMM Path"
        GEMMPROB["GEMMProblem<br/>M/N/K, types, batch"]
        GEMMSTRAT["GEMMStrategy<br/>Blocking, unroll, tiles"]
        NGENCODE["ngen codegen<br/>EU instructions"]
    end
    
    subgraph "IR Path"
        IRPROB["Problem Config<br/>config_t, shapes"]
        IRDSL["DSL Operations<br/>load, mma, store"]
        IRPASS["Optimization Passes<br/>simplify, inject_send"]
        OCLCODE["OpenCL C Generation<br/>ir_to_ocl"]
    end
    
    subgraph "Runtime"
        COMPILE["Compile Kernel<br/>OCL/SYCL compiler"]
        BINARY["Kernel Binary<br/>compute::kernel_t"]
    end
    
    PRIMDESC --> GEMMPROB
    PRIMDESC --> IRPROB
    
    GEMMPROB --> GEMMSTRAT
    GEMMSTRAT --> NGENCODE
    
    IRPROB --> IRDSL
    IRDSL --> IRPASS
    IRPASS --> OCLCODE
    
    NGENCODE --> COMPILE
    OCLCODE --> COMPILE
    COMPILE --> BINARY
```

Sources: [src/gpu/intel/conv/jit/config.cpp:125-204](), [src/gpu/intel/conv/jit/plan.cpp:146-192]()

### IR-Based Compilation

The IR-based system provides a flexible compilation path used primarily for convolution and pooling. It constructs an intermediate representation (IR) that undergoes multiple optimization passes before OpenCL C generation.

**IR Hierarchy and Tile Levels:**
The system maps problem dimensions to different execution levels:
- `grid_dim`: Maps to Thread Group (Work Group)
- `loop_dim`: Maps to Loop in thread
- `tg_dim`: Maps to Thread in thread group (Sub-group)
- `iter_dim`: Maps to Iteration in loop

Sources: [src/gpu/intel/conv/jit/plan.cpp:34-42]()

### Tensor and Memory System

Memory operations are abstracted through the `send_plan_t` interface, which handles the complexity of GPU load/store message generation.

**Key Abstractions:**
- `layout_t`: Describes physical memory layout, including blocking and strides [src/gpu/intel/jit/ir/tensor.cpp:143-191]().
- `view_t`: A multi-dimensional view over a tensor, used to create sub-tiles [src/gpu/intel/jit/ir/epilogue.cpp:36-41]().
- `grid_info_t`: Describes the grid of work items and their mapping to tensor dimensions [src/gpu/intel/jit/ir/tensor.hpp:44-59]().

**Send Plan Implementation:**
The `send_plan_impl_t` handles the generation of `stmt_t` for memory access, supporting:
- **Block 2D**: Rectangular tile access [src/gpu/intel/jit/ir/send_plan.cpp:111-122]().
- **Scattered**: Indirect or non-contiguous access [src/gpu/intel/jit/ir/send_plan.cpp:42-43]().
- **Reorders**: Automatic reordering between message layout and register layout [src/gpu/intel/jit/ir/send_plan.cpp:68-80]().

Sources: [src/gpu/intel/jit/ir/send_plan.cpp:37-81](), [src/gpu/intel/jit/ir/tensor.hpp:44-59]()

---

## Post-Operations and Epilogue

Post-operations (fusions) are handled in the `epilogue_t` system. This allows fusing operations like Eltwise, Sum, and Binary operations into the main kernel.

**Post-Op Tensor Management:**
The `post_op_tensor_t` class manages tensors involved in post-ops, handling:
- **Loading/Storing**: Determining if a tensor needs global memory access [src/gpu/intel/jit/ir/epilogue.cpp:172-178]().
- **F32 Conversion**: Converting input types to f32 for intermediate calculation [src/gpu/intel/jit/ir/epilogue.cpp:182-185]().
- **Zero Padding**: Ensuring correct behavior at tensor boundaries [src/gpu/intel/jit/ir/epilogue.cpp:32-55]().

Sources: [src/gpu/intel/jit/ir/epilogue.cpp:123-186]()

---

## Hardware Abstraction Layer

The GPU backend relies on `device_info_t` to query hardware-specific parameters used to tune JIT generation.

| Parameter | Purpose |
|-----------|---------|
| `gpu_arch()` | Identifies architecture (XeLP, XeHP, XeHPC, Xe2, etc.) [src/gpu/intel/compute/device_info.hpp:44-55]() |
| `grf_size()` | Size of General Purpose Registers (usually 32 or 64 bytes) [src/gpu/intel/compute/device_info.cpp:185-188]() |
| `max_eus_per_wg()` | Max Execution Units per Work Group, used for occupancy tuning [src/gpu/intel/compute/device_info.cpp:153-167]() |
| `mayiuse_systolic()` | Checks for hardware support for matrix multiply-accumulate (DPAS) [src/gpu/intel/sycl/device_info.cpp:52-59]() |

**SYCL/OpenCL Backend Selection:**
The runtime can dynamically detect and initialize the appropriate hardware info via Level Zero (`ze`) or OpenCL (`ocl`) backends [src/gpu/intel/sycl/device_info.cpp:44-65]().

Sources: [src/gpu/intel/compute/device_info.hpp:44-55](), [src/gpu/intel/compute/device_info.cpp:153-188](), [src/gpu/intel/sycl/device_info.cpp:44-65]()

---

## Summary of Subsystems

- **GPU GEMM JIT Generation**: High-performance path for MatMul using the gemmstone framework. See [GPU GEMM JIT Generation](#4.1).
- **GPU JIT IR Core**: Core infrastructure for building, optimizing, and lowering IR to OpenCL C. See [GPU JIT IR Core System](#4.2).
- **GPU JIT Tensor System**: Advanced layout and memory planning for complex access patterns. See [GPU JIT Tensor and Memory System](#4.3).
- **Attention Primitives**: Specialized SDPA implementation for Transformers. See [SDPA Primitive for Attention](#4.4).
- **Vendor Backends**: Integration with NVIDIA cuDNN and AMD MIOpen. See [Vendor GPU Backends (NVIDIA, AMD, Generic SYCL)](#4.5).

---

