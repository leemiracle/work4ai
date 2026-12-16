<!-- source: DeepWiki mcp.deepwiki.com · repo hidet-org/hidet · page 6 CUDA Backend · fetched 2026-11-17 -->

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/cuda/capability.py](python/hidet/cuda/capability.py)
- [python/hidet/ir/primitives/__init__.py](python/hidet/ir/primitives/__init__.py)
- [python/hidet/ir/primitives/cuda/__init__.py](python/hidet/ir/primitives/cuda/__init__.py)
- [python/hidet/ir/primitives/cuda/barrier.py](python/hidet/ir/primitives/cuda/barrier.py)
- [python/hidet/ir/primitives/cuda/copy_tma.py](python/hidet/ir/primitives/cuda/copy_tma.py)
- [python/hidet/ir/primitives/cuda/smem.py](python/hidet/ir/primitives/cuda/smem.py)
- [python/hidet/ir/primitives/cuda/tcgen05_cp.py](python/hidet/ir/primitives/cuda/tcgen05_cp.py)
- [python/hidet/ir/primitives/cuda/tcgen05_ldst.py](python/hidet/ir/primitives/cuda/tcgen05_ldst.py)
- [python/hidet/ir/primitives/cuda/tmem.py](python/hidet/ir/primitives/cuda/tmem.py)
- [python/hidet/ir/primitives/cuda/wgmma.py](python/hidet/ir/primitives/cuda/wgmma.py)
- [python/hidet/ir/primitives/func.py](python/hidet/ir/primitives/func.py)
- [python/hidet/transforms/cute/cuda/lower_ops/mbarrier.py](python/hidet/transforms/cute/cuda/lower_ops/mbarrier.py)
- [python/hidet/transforms/cute/generic/deadcode_elimination.py](python/hidet/transforms/cute/generic/deadcode_elimination.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/cute_kernel/test_hopper_gemm.py](tests/cute_kernel/test_hopper_gemm.py)
- [tests/cute_ops/test_tensor.py](tests/cute_ops/test_tensor.py)
- [tests/ir/primitives/cuda/test_tcgen05_cp.py](tests/ir/primitives/cuda/test_tcgen05_cp.py)
- [tests/ir/primitives/cuda/test_tcgen05_ldst.py](tests/ir/primitives/cuda/test_tcgen05_ldst.py)
- [tests/ir/primitives/cuda/test_tmem_alloc.py](tests/ir/primitives/cuda/test_tmem_alloc.py)
- [tests/ir/primitives/cuda/test_wgmma.py](tests/ir/primitives/cuda/test_wgmma.py)

</details>



This document covers Hidet's CUDA backend system, which provides low-level GPU programming interfaces and hardware-specific optimizations for NVIDIA GPUs. The CUDA backend implements primitive operations, advanced GPU features, and architecture-specific optimizations that enable high-performance kernel generation.

For information about CUDA-specific operator implementations and optimizations, see [CUDA Optimizations](#5.3). For details about the compilation pipeline that uses these primitives, see [Code Generation](#4.3).

## Architecture Overview

The CUDA backend is organized into several interconnected subsystems that provide different levels of abstraction for GPU programming:

### CUDA Backend Component Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        IR["Hidet IR Constructs"]
        API["High-level APIs"]
    end
    
    subgraph "Primitive Function System"
        Registry["PrimitiveFunctionPool"]
        Lookup["lookup_primitive_function()"]
        Register["register_primitive_function()"]
    end
    
    subgraph "Core CUDA Primitives"
        Basic["Basic Operations<br/>threadIdx, blockIdx, syncthreads"]
        Memory["Memory Operations<br/>ldg*, stg*, lds*, sts*"]
        Math["Math Functions<br/>sin, cos, sqrt, etc."]
    end
    
    subgraph "Advanced GPU Features"
        WGMMA["WGMMA Instructions<br/>WgmmaConfig, wgmma_async"]
        TMA["TMA Operations<br/>copy_bulk_*, copy_tensor_*"]
        TMEM["Tensor Memory<br/>tcgen05_alloc, tcgen05_ld/st"]
    end
    
    subgraph "Memory Management"
        SMEM["Shared Memory<br/>dynamic_shared_memory"]
        Barriers["Memory Barriers<br/>mbarrier_*, fence_*"]
        CVTA["Address Conversion<br/>cvta_generic_to_shared"]
    end
    
    subgraph "Code Generation"
        ASM["Inline Assembly<br/>asm() statements"]
        PTX["PTX Instructions"]
        NVCC["NVCC Compilation"]
    end

    IR --> Registry
    API --> Registry
    Registry --> Basic
    Registry --> Memory
    Registry --> Math
    Registry --> WGMMA
    Registry --> TMA
    Registry --> TMEM
    Registry --> SMEM
    Registry --> Barriers
    Registry --> CVTA
    
    Basic --> ASM
    Memory --> ASM
    Math --> ASM
    WGMMA --> ASM
    TMA --> ASM
    TMEM --> ASM
    SMEM --> ASM
    Barriers --> ASM
    CVTA --> ASM
    
    ASM --> PTX
    PTX --> NVCC
```

Sources: [python/hidet/ir/primitives/cuda/__init__.py:1-44](), [python/hidet/ir/primitives/func.py:19-151](), [python/hidet/ir/primitives/__init__.py:1-45]()

## Primitive Function System

The CUDA backend uses a centralized primitive function registry system that manages registration and lookup of low-level CUDA operations:

### Primitive Function Registration Flow

```mermaid
graph LR
    subgraph "Registration Process"
        Define["@script<br/>function definition"]
        Register["register_primitive_function()"]
        Pool["PrimitiveFunctionPool<br/>name2func"]
    end
    
    subgraph "Usage Process"
        Call["call_cuda() or<br/>call_primitive_func()"]
        Lookup["lookup_primitive_function()"]
        Execute["Function execution"]
    end
    
    subgraph "Function Types"
        Internal["cuda_internal functions<br/>(PTX assembly)"]
        External["External functions<br/>(CUDA runtime)"]
    end
    
    Define --> Register
    Register --> Pool
    Call --> Lookup
    Lookup --> Pool
    Pool --> Execute
    
    Register --> Internal
    Register --> External
```

The `PrimitiveFunctionRegistry` class manages function metadata including name, type signature, and implementation details. Functions are registered with the naming convention `cuda_<operation_name>` and can be either internal PTX assembly or external CUDA runtime calls.

Sources: [python/hidet/ir/primitives/func.py:19-151](), [python/hidet/ir/primitives/cuda/funcs.py]()

## Core CUDA Primitives

### Basic Operations

The CUDA backend provides fundamental GPU programming primitives:

| Category | Functions | Description |
|----------|-----------|-------------|
| Thread Identification | `threadIdx`, `blockIdx`, `blockDim`, `gridDim` | GPU thread hierarchy access |
| Synchronization | `syncthreads()`, `syncwarp()` | Thread block and warp synchronization |
| Warp Operations | `shfl_sync()`, `shfl_up_sync()`, `active_mask()` | Warp-level communication |
| Memory Access | `ldg*()`, `stg*()`, `lds*()`, `sts*()` | Global and shared memory operations |

Sources: [python/hidet/ir/primitives/cuda/__init__.py:15-43](), [python/hidet/ir/primitives/cuda/vars.py](), [python/hidet/ir/primitives/cuda/sync.py]()

### Memory Operations

The CUDA backend provides vectorized memory operations with different cache policies:

```mermaid
graph TB
    subgraph "Global Memory Operations"
        LDG["ldg* functions<br/>ldg32, ldg64, ldg128, ldg256"]
        STG["stg* functions<br/>stg16, stg32, stg64, stg128"]
        Cache["Cache Policies<br/>_lu (last-use), normal"]
    end
    
    subgraph "Shared Memory Operations"
        LDS["lds* functions<br/>lds8, lds16, lds32, lds64"]
        STS["sts* functions<br/>sts8, sts16, sts32, sts64"]
        SMEM128["lds128/sts128<br/>128-bit operations"]
    end
    
    subgraph "Address Conversion"
        CVTA["cvta_generic_to_shared()"]
        ADDR["Address Space Conversion"]
    end
    
    LDG --> Cache
    STG --> Cache
    LDS --> SMEM128
    STS --> SMEM128
    CVTA --> ADDR
```

Sources: [python/hidet/ir/primitives/cuda/ldst.py](), [python/hidet/ir/primitives/cuda/cvta.py]()

## Advanced GPU Features

### WGMMA (Warpgroup Matrix Multiply Accumulate)

WGMMA is a Hopper architecture feature that enables high-throughput matrix operations across multiple warps:

```mermaid
graph TB
    subgraph "WGMMA Configuration"
        Config["WgmmaConfig<br/>m, n, k dimensions<br/>input/output dtypes"]
        Shapes["Supported Shapes<br/>m64n8k16 to m64n256k32"]
        Dtypes["Data Types<br/>f16, bf16, tf32, f8e4m3, i8"]
    end
    
    subgraph "WGMMA Operations"
        Async["wgmma_async()<br/>Asynchronous execution"]
        Fence["wgmma_fence()<br/>Memory ordering"]
        Commit["wgmma_commit_group()<br/>Group commit"]
        Wait["wgmma_wait_group()<br/>Wait for completion"]
    end
    
    subgraph "Storage Modes"
        Regs["Register Storage<br/>A operand in registers"]
        Shared["Shared Memory Storage<br/>A operand in shared memory"]
        Desc["Matrix Descriptors<br/>B operand descriptors"]
    end
    
    Config --> Async
    Shapes --> Config
    Dtypes --> Config
    Async --> Fence
    Fence --> Commit
    Commit --> Wait
    Regs --> Async
    Shared --> Async
    Desc --> Async
```

The `WgmmaConfig` class defines matrix dimensions, data types, and memory layouts. The system supports various precisions and can operate with either register or shared memory storage for the A operand.

Sources: [python/hidet/ir/primitives/cuda/wgmma.py:47-540](), [tests/ir/primitives/cuda/test_wgmma.py:118-487]()

### Tensor Memory Accelerator (TMA)

TMA provides high-bandwidth data movement between global memory and shared memory:

```mermaid
graph LR
    subgraph "TMA Copy Operations"
        Bulk["copy_bulk_*<br/>Bulk memory transfers"]
        Tensor["copy_tma_*<br/>Tensor-aware copies"]
        Multicast["Multicast Support<br/>Cluster-wide distribution"]
    end
    
    subgraph "TMA Directions"
        G2S["Global to Shared<br/>copy_bulk_g2s"]
        S2G["Shared to Global<br/>copy_bulk_s2g"]
        S2S["Shared to Shared<br/>copy_bulk_s2s"]
    end
    
    subgraph "Tensor Map Support"
        TMap["CUtensorMap<br/>Tensor descriptors"]
        Dims["1D to 5D tensors<br/>copy_tma_{dim}d_*"]
        Coords["Coordinate-based<br/>addressing"]
    end
    
    Bulk --> G2S
    Bulk --> S2G
    Bulk --> S2S
    Tensor --> TMap
    TMap --> Dims
    Dims --> Coords
    Multicast --> G2S
    Multicast --> S2S
```

Sources: [python/hidet/ir/primitives/cuda/copy_tma.py:1-500](), [python/hidet/ir/primitives/cuda/tensor_map.py]()

### Tensor Memory (TMEM) - Blackwell Architecture

TMEM provides on-chip memory for high-bandwidth matrix operations on Blackwell GPUs:

```mermaid
graph TB
    subgraph "TMEM Allocation"
        Alloc["tcgen05_alloc()<br/>Allocate tensor memory"]
        Dealloc["tcgen05_dealloc()<br/>Free tensor memory"]
        Permit["tcgen05_relinquish_alloc_permit()<br/>Release allocation permit"]
    end
    
    subgraph "TMEM Data Movement"
        Load["tcgen05_ld()<br/>Load from TMEM to registers"]
        Store["tcgen05_st()<br/>Store from registers to TMEM"]
        Copy["tcgen05_cp()<br/>Copy from shared memory to TMEM"]
        Wait["tcgen05_wait()<br/>Wait for operations"]
    end
    
    subgraph "TMEM Operations"
        Shift["tcgen05_shift()<br/>Shift matrix rows"]
        Addressing["compute_tmem_address()<br/>Address computation"]
        Formats["Data Formats<br/>16x64b, 32x32b, 16x128b"]
    end
    
    Alloc --> Load
    Alloc --> Store
    Alloc --> Copy
    Load --> Wait
    Store --> Wait
    Copy --> Wait
    Copy --> Shift
    Addressing --> Load
    Addressing --> Store
    Formats --> Load
    Formats --> Store
```

TMEM supports various data formats and provides both warp-wide and CTA-pair allocation modes. Operations are asynchronous and require explicit synchronization.

Sources: [python/hidet/ir/primitives/cuda/tmem.py:1-273](), [python/hidet/ir/primitives/cuda/tcgen05_ldst.py:1-400](), [python/hidet/ir/primitives/cuda/tcgen05_cp.py:1-300]()

## Memory Management

### Shared Memory Operations

The CUDA backend provides dynamic shared memory allocation and management:

```mermaid
graph LR
    subgraph "Shared Memory Allocation"
        Dynamic["dynamic_shared_memory()<br/>Runtime allocation"]
        Static["Compile-time allocation<br/>shared_tensor()"]
        Offset["Byte offset addressing"]
    end
    
    subgraph "Memory Barriers"
        MBar["Memory Barriers<br/>mbarrier_* functions"]
        Fence["Fence Operations<br/>fence_* functions"]
        Async["Asynchronous Operations<br/>cp_async_*"]
    end
    
    subgraph "Address Conversion"
        CVTA["cvta_generic_to_shared()<br/>Address space conversion"]
        Descriptors["Matrix Descriptors<br/>Memory layout encoding"]
    end
    
    Dynamic --> Offset
    Static --> Offset
    MBar --> Fence
    Fence --> Async
    CVTA --> Descriptors
```

The `dynamic_shared_memory()` function provides type-safe access to dynamically allocated shared memory with byte-level offset control.

Sources: [python/hidet/ir/primitives/cuda/smem.py:23-75](), [python/hidet/ir/primitives/cuda/barrier.py:1-491]()

## Synchronization Primitives

### Memory Barriers and Synchronization

The CUDA backend implements various synchronization mechanisms for different scopes:

| Barrier Type | Functions | Scope |
|--------------|-----------|-------|
| Memory Barriers | `mbarrier_init()`, `mbarrier_arrive()`, `mbarrier_wait()` | CTA/Cluster |
| Fence Operations | `fence()` with scopes: cta, cluster, gpu, sys | Memory ordering |
| Async Barriers | `cp_async_barrier_arrive()`, `cp_async_wait_group()` | Async copy operations |
| Named Barriers | `barrier_sync()`, `barrier_arrive()` | CTA synchronization |

The barrier system supports both blocking and non-blocking operations with configurable arrival counts and completion detection.

Sources: [python/hidet/ir/primitives/cuda/barrier.py:285-491](), [python/hidet/ir/primitives/cuda/cp_async.py]()

## Architecture-Specific Features

### GPU Architecture Detection

The CUDA backend includes comprehensive architecture detection and capability management:

```mermaid
graph TB
    subgraph "Architecture Support"
        Volta["Volta (sm_70-72)<br/>Basic tensor cores"]
        Turing["Turing (sm_75)<br/>Enhanced tensor cores"]
        Ampere["Ampere (sm_80-89)<br/>Sparse tensor cores"]
        Hopper["Hopper (sm_90a)<br/>WGMMA, TMA"]
        Blackwell["Blackwell (sm_100a)<br/>TMEM, advanced features"]
    end
    
    subgraph "Capability Detection"
        GetArch["get_arch()<br/>Architecture detection"]
        Capability["CudaComputeCapability<br/>Resource limits"]
        Features["Feature availability<br/>WGMMA, TMA, TMEM"]
    end
    
    subgraph "Test Configuration"
        Markers["pytest markers<br/>requires_cuda_*"]
        Skip["Architecture-based<br/>test skipping"]
        CI["CI/CD integration"]
    end
    
    GetArch --> Capability
    Capability --> Features
    Features --> Markers
    Markers --> Skip
    Skip --> CI
```

The system provides architecture-specific resource limits and feature detection to enable optimal code generation for each GPU generation.

Sources: [python/hidet/cuda/capability.py:1-85](), [tests/conftest.py:63-77](), [python/hidet/option/cuda.py]()

---

