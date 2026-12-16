<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · extra page CUDA Utilities · fetched 2026-11-22 -->

# CUDA Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hart/kernels/csrc/common/dispatch_utils.h](hart/kernels/csrc/common/dispatch_utils.h)
- [hart/kernels/csrc/common/reduction_utils.cuh](hart/kernels/csrc/common/reduction_utils.cuh)
- [hart/kernels/csrc/common/utils.cuh](hart/kernels/csrc/common/utils.cuh)

</details>



This page documents the CUDA utility functions and optimizations employed in the HART system. These utilities provide foundational support for efficient GPU execution of the HART model's computational components. For information on the specific Layer Normalization and RoPE implementations that use these utilities, see [Layer Normalization and RoPE](#3.2.1).

## Overview

The HART system uses several CUDA optimization utilities organized into three main categories:

1. **Dispatch Utilities**: Type-aware dispatching mechanisms for creating specialized CUDA kernels
2. **Reduction Utilities**: Efficient algorithms for parallel reduction operations across threads
3. **Type Conversion Utilities**: Functions for converting between different numeric types with minimal overhead

These utilities form the foundation for implementing high-performance CUDA kernels throughout the HART codebase.

```mermaid
graph TD
    subgraph "HART CUDA Utilities"
        direction TB
        DispatchUtils["Dispatch Utilities\n(dispatch_utils.h)"]
        ReductionUtils["Reduction Utilities\n(reduction_utils.cuh)"]
        TypeConvUtils["Type Conversion Utilities\n(utils.cuh)"]
    end
    
    subgraph "Kernel Implementations"
        LayerNorm["Layer Normalization\n(layernorm_kernels.cu)"]
        RoPE["Rotary Position Embedding\n(fused_rope.h)"]
    end
    
    subgraph "Python Interface"
        PyBind["PyBind Interface\n(pybind.cpp)"]
        PyModels["HART Python Models"]
    end
    
    DispatchUtils --> LayerNorm
    ReductionUtils --> LayerNorm
    TypeConvUtils --> LayerNorm
    TypeConvUtils --> RoPE
    
    LayerNorm & RoPE --> PyBind
    PyBind --> PyModels
```

Sources: [hart/kernels/csrc/common/dispatch_utils.h](), [hart/kernels/csrc/common/reduction_utils.cuh](), [hart/kernels/csrc/common/utils.cuh]()

## Dispatch Utilities

The dispatch utilities provide macros for creating specialized CUDA kernels for different data types without duplicating code. They are adapted from PyTorch's dispatching system.

### Key Components

- `VLLM_DISPATCH_CASE_FLOATING_TYPES`: Macro that handles dispatching for different floating-point types (Float, Half, BFloat16)
- `VLLM_DISPATCH_FLOATING_TYPES`: Higher-level macro that creates a switch statement for type-based dispatching

### Implementation

The dispatch utilities are implemented in [hart/kernels/csrc/common/dispatch_utils.h:7-13](), providing a clean way to create specialized kernels for different data types:

```mermaid
graph TD
    subgraph "VLLM_DISPATCH_FLOATING_TYPES"
        Dispatcher["Type Switch\n(based on input tensor type)"]
        Float["Float Implementation"]
        Half["Half Implementation"]
        BFloat16["BFloat16 Implementation"]
        
        Dispatcher --> Float
        Dispatcher --> Half
        Dispatcher --> BFloat16
    end
    
    KernelTemplate["Kernel Template Code"] --> Dispatcher
    Float & Half & BFloat16 --> CompiledKernel["Specialized Compiled Kernel"]
```

Sources: [hart/kernels/csrc/common/dispatch_utils.h]()

## Reduction Utilities

Reduction utilities provide efficient parallel algorithms for operations like sum and max across threads in a CUDA block or warp. These are critical for operations like layer normalization that need to compute statistics across tensor dimensions.

### Key Functions

| Function | Purpose | Level |
|----------|---------|-------|
| `warpReduceSum` | Sum values across threads in a warp | Warp |
| `blockReduceSum` | Sum values across all threads in a block | Block |
| `blockAllReduceSum` | Sum values and make result available to all threads | Block |
| `warpReduceMax` | Find maximum value across threads in a warp | Warp |
| `blockReduceMax` | Find maximum value across all threads in a block | Block |
| `blockAllReduceMax` | Find maximum value and make it available to all threads | Block |
| `warpReduceSumV2` | Sum multiple values across threads in a warp | Warp |
| `blockReduceSumV2` | Sum multiple values across all threads in a block | Block |

### Implementation Details

The reduction utilities use CUDA's warp-level primitives like `__shfl_xor_sync` for efficient communication between threads. For block-level reductions, they use a two-step approach:

1. First reduce within each warp
2. Then reduce across warps using shared memory

This approach minimizes thread synchronization overhead and maximizes parallel efficiency.

```mermaid
flowchart TD
    subgraph "Block Reduction Pattern"
        direction TB
        Thread1["Thread Values"] --> WarpRed1["Warp Reduction\n(warpReduceSum)"]
        Thread2["Thread Values"] --> WarpRed2["Warp Reduction\n(warpReduceSum)"]
        Thread3["Thread Values"] --> WarpRed3["Warp Reduction\n(warpReduceSum)"]
        
        WarpRed1 & WarpRed2 & WarpRed3 --> SharedMem["Shared Memory\n(warp results)"]
        
        SharedMem --> FinalRed["Final Reduction\n(first threads of each warp)"]
        FinalRed --> Result["Reduction Result"]
    end
```

Sources: [hart/kernels/csrc/common/reduction_utils.cuh:22-153]()

## Type Conversion Utilities

The type conversion utilities provide functions for efficiently converting between different numeric types in CUDA kernels. These are essential for mixed-precision operations and for handling different input tensor types.

### Key Components

- `FloatTypeConverter`: Converts between PyTorch and CUDA data types
- `num_elems`: Indicates the number of elements in a vector type 
- `packed_as`: Facilitates packing and unpacking of types (e.g., half to half2)
- `cuda_cast`: Template functions for type conversions with special handling for different combinations
- `ldg`: Wrapper around CUDA's `__ldg` for efficient global memory access

### Type Conversion Paths

```mermaid
graph TD
    subgraph "CUDA Type Conversion System"
        direction TB
        PyTorchTypes["PyTorch Types\n(at::Half, at::BFloat16, float)"]
        CUDATypes["CUDA Types\n(half, __nv_bfloat16, float)"]
        VectorTypes["Vector Types\n(half2, __nv_bfloat162, float2)"]
        
        PyTorchTypes <--"FloatTypeConverter"--> CUDATypes
        CUDATypes <--"packed_as"--> VectorTypes
        VectorTypes <--"cuda_cast"--> CUDATypes
    end
```

### Common Operations

The utility file also provides template implementations for common operations on different data types:

- `cuda_sum`: Computes the sum of elements in a vector type
- `cuda_max`: Finds the maximum value in a vector type or between two values
- `cuda_abs`: Computes the absolute value for various types

These operations handle the nuances of different data types, including vector types like half2 and float2.

Sources: [hart/kernels/csrc/common/utils.cuh:14-495]()

## Usage in HART System

The CUDA utilities are primarily used in the implementation of performance-critical operations in the HART model:

1. **Layer Normalization**: Uses reduction utilities to compute mean and variance, and type conversion utilities to handle different precision levels.

2. **Rotary Position Embeddings (RoPE)**: Uses dispatch and type conversion utilities to implement efficient position encoding.

3. **Autoregressive Model**: The discrete autoregressive model component relies on these optimizations for efficient processing of discrete tokens.

4. **Residual Diffusion Module**: The continuous token processing in the residual diffusion module also benefits from these optimizations.

```mermaid
graph TD
    subgraph "HART Core Components"
        ARModel["Discrete Autoregressive Model"]
        DiffusionModule["Residual Diffusion Module"]
    end
    
    subgraph "CUDA Optimized Operations"
        LayerNorm["Layer Normalization"]
        RoPE["Rotary Position Embedding"]
    end
    
    subgraph "CUDA Utilities"
        DispatchUtils["Dispatch Utilities"]
        ReductionUtils["Reduction Utilities"]
        TypeConvUtils["Type Conversion Utilities"]
    end
    
    ARModel --> LayerNorm & RoPE
    DiffusionModule --> LayerNorm
    
    LayerNorm --> DispatchUtils & ReductionUtils & TypeConvUtils
    RoPE --> DispatchUtils & TypeConvUtils
```

Sources: [hart/kernels/csrc/common/dispatch_utils.h](), [hart/kernels/csrc/common/reduction_utils.cuh](), [hart/kernels/csrc/common/utils.cuh]()

## Performance Considerations

These CUDA utilities contribute to HART's overall performance in several ways:

1. **Reduced Memory Bandwidth**: Through efficient type conversion and packing operations
2. **Minimized Thread Synchronization**: Using warp-level primitives and optimized reduction patterns
3. **Precision Flexibility**: Supporting multiple precision levels (float, half, bfloat16) with minimal overhead
4. **Compiler Optimization**: Using templates and macros to allow for compiler optimizations and specializations

By building on these foundational utilities, HART achieves high-performance image generation while maintaining computational efficiency.

---

