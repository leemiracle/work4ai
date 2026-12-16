<!-- source: DeepWiki mcp.deepwiki.com · repo google/XNNPACK · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [MODULE.bazel](MODULE.bazel)
- [README.md](README.md)
- [WORKSPACE](WORKSPACE)
- [WORKSPACE.bzlmod](WORKSPACE.bzlmod)
- [bench/qs8-gemm.cc](bench/qs8-gemm.cc)
- [bench/qu8-gemm.cc](bench/qu8-gemm.cc)
- [build_defs.bzl](build_defs.bzl)
- [cmake/DownloadCpuinfo.cmake](cmake/DownloadCpuinfo.cmake)
- [cmake/DownloadFXdiv.cmake](cmake/DownloadFXdiv.cmake)
- [cmake/DownloadGoogleBenchmark.cmake](cmake/DownloadGoogleBenchmark.cmake)
- [cmake/DownloadGoogleTest.cmake](cmake/DownloadGoogleTest.cmake)
- [cmake/DownloadKleidiAI.cmake](cmake/DownloadKleidiAI.cmake)
- [cmake/DownloadPThreadPool.cmake](cmake/DownloadPThreadPool.cmake)
- [emscripten.bzl](emscripten.bzl)
- [include/xnnpack.h](include/xnnpack.h)
- [scripts/generate-f32-qs8-vcvt.sh](scripts/generate-f32-qs8-vcvt.sh)
- [scripts/generate-qs8-gemm.sh](scripts/generate-qs8-gemm.sh)
- [scripts/generate-qs8-igemm.sh](scripts/generate-qs8-igemm.sh)
- [src/enums/datatype-strings.c](src/enums/datatype-strings.c)
- [src/enums/operator-type.c](src/enums/operator-type.c)
- [src/init.c](src/init.c)
- [src/memory-planner.c](src/memory-planner.c)
- [src/microparams-init.c](src/microparams-init.c)
- [src/operator-run.c](src/operator-run.c)
- [src/operators/unary-elementwise-nc.c](src/operators/unary-elementwise-nc.c)
- [src/runtime.c](src/runtime.c)
- [src/subgraph.c](src/subgraph.c)
- [src/subgraph/argmax-pooling-2d.c](src/subgraph/argmax-pooling-2d.c)
- [src/subgraph/average-pooling-2d.c](src/subgraph/average-pooling-2d.c)
- [src/subgraph/binary.c](src/subgraph/binary.c)
- [src/subgraph/convolution-2d.c](src/subgraph/convolution-2d.c)
- [src/subgraph/deconvolution-2d.c](src/subgraph/deconvolution-2d.c)
- [src/subgraph/depthwise-convolution-2d.c](src/subgraph/depthwise-convolution-2d.c)
- [src/subgraph/fully-connected.c](src/subgraph/fully-connected.c)
- [src/subgraph/max-pooling-2d.c](src/subgraph/max-pooling-2d.c)
- [src/subgraph/reshape-helpers.c](src/subgraph/reshape-helpers.c)
- [src/subgraph/static-constant-pad.c](src/subgraph/static-constant-pad.c)
- [src/tensor.c](src/tensor.c)
- [src/xnnpack/compute.h](src/xnnpack/compute.h)
- [src/xnnpack/config.h](src/xnnpack/config.h)
- [src/xnnpack/gemm.h](src/xnnpack/gemm.h)
- [src/xnnpack/igemm.h](src/xnnpack/igemm.h)
- [src/xnnpack/internal.h](src/xnnpack/internal.h)
- [src/xnnpack/memory-planner.h](src/xnnpack/memory-planner.h)
- [src/xnnpack/microfnptr.h](src/xnnpack/microfnptr.h)
- [src/xnnpack/microparams-init.h](src/xnnpack/microparams-init.h)
- [src/xnnpack/microparams.h](src/xnnpack/microparams.h)
- [src/xnnpack/node-type-defs.h](src/xnnpack/node-type-defs.h)
- [src/xnnpack/operator-type.h](src/xnnpack/operator-type.h)
- [src/xnnpack/operator.h](src/xnnpack/operator.h)
- [src/xnnpack/params.h](src/xnnpack/params.h)
- [src/xnnpack/subgraph.h](src/xnnpack/subgraph.h)
- [src/xnnpack/vcvt.h](src/xnnpack/vcvt.h)
- [test/f32-qs8-vcvt.cc](test/f32-qs8-vcvt.cc)
- [test/f32-qu8-vcvt.cc](test/f32-qu8-vcvt.cc)
- [test/indirection.cc](test/indirection.cc)
- [test/qu8-gemm-minmax-rndnu.cc](test/qu8-gemm-minmax-rndnu.cc)
- [test/qu8-gemm-minmax-rndnu.yaml](test/qu8-gemm-minmax-rndnu.yaml)
- [test/qu8-igemm-minmax-rndnu.cc](test/qu8-igemm-minmax-rndnu.cc)
- [test/qu8-igemm-minmax-rndnu.yaml](test/qu8-igemm-minmax-rndnu.yaml)

</details>



XNNPACK is a highly optimized library for neural network inference that specializes in performance across multiple hardware platforms including ARM, x86, WebAssembly, and RISC-V architectures. This document provides a technical overview of XNNPACK's architecture, components, and execution flow.

XNNPACK is designed as a low-level building block for machine learning frameworks rather than for direct use by deep learning practitioners. It focuses on providing efficient implementations of common neural network operations with a particular emphasis on mobile and embedded devices.

Sources: [include/xnnpack.h:185-207](), [src/init.c:47-84](), [BUILD.bazel:6-8]()

## High-Level Architecture

```mermaid
graph TD
    subgraph "API Layer"
        API["Public API<br>include/xnnpack.h"] --> OPS["Operator API<br>Direct operator execution"]
        API --> SG["Subgraph API<br>Computational graph definition"]
    end

    subgraph "Execution Layer"
        SG --> RT["Runtime System"]
        OPS --> EXEC["Operator Execution"]
        
        RT --> MP["Memory Planner"]
        RT --> RUNTIME["Runtime Execution"]
    end

    subgraph "Operator Implementations"
        OP["Operators"] --> CONV["Convolution"]
        OP --> FC["Fully Connected"]
        OP --> POOL["Pooling"]
        OP --> ELEM["Elementwise Ops"]
        OP --> BINARY["Binary Ops"]
        OP --> UNARY["Unary Ops"]
    end

    subgraph "Platform Optimizations"
        UK["Microkernels"] --> SIMD["SIMD Abstraction Layer"]
        UK --> PACK["Weight Packing"]
        
        SIMD --> ARCH["Architecture-specific Implementations<br>(ARM, x86, WebAssembly, RISC-V)"]
    end

    EXEC --> OP
    OP --> UK
    RUNTIME --> OP
```

XNNPACK follows a layered architecture that separates the public API from the implementation details. The API layer provides functions to create, setup, and run neural network operations. The execution layer manages memory and dispatches operations to their appropriate implementations. The operator implementations layer contains optimized code for different neural network operations, while the platform optimizations layer ensures these operations run efficiently on various hardware architectures.

Sources: [include/xnnpack.h:184-224](), [src/operator.h:135-348](), [src/xnnpack/compute.h:20-54]()

## Key Components

### API System

XNNPACK offers two main API patterns:

1. **Direct Operator API**: For executing individual operations
   - Each operator follows a create → reshape → setup → run lifecycle
   - Simple interface for basic operations

2. **Subgraph API**: For defining and executing computational graphs
   - Define tensor values (with `xnn_define_tensor_value`)
   - Define nodes connecting values (with `xnn_define_*_node` functions)
   - Create runtime from subgraph (with `xnn_create_runtime`)
   - Execute computation (with `xnn_run_runtime`)

Sources: [include/xnnpack.h:229-447](), [src/init.c:47-84](), [src/subgraph.c:107-148]()

### Tensor Values

Tensors in XNNPACK are represented as `xnn_value` structures with the following properties:

| Property | Description |
|----------|-------------|
| `datatype` | Type of elements (fp32, fp16, qint8, etc.) |
| `shape` | Dimensions of the tensor |
| `allocation_type` | How memory is allocated (external, static, workspace) |
| `flags` | Properties like external input/output, persistence |
| `quantization` | Parameters for quantized tensors |

Sources: [src/xnnpack/subgraph.h:89-191]()

### Operators

XNNPACK provides a comprehensive set of neural network operators:

```mermaid
graph TB
    subgraph "Operator Categories"
        CONV["Convolution Operators"] --> STDCONV["Standard Convolution"]
        CONV --> DWCONV["Depthwise Convolution"]
        CONV --> DECONV["Deconvolution"]
        
        MAT["Matrix Operations"] --> GEMM["General Matrix Multiply (GEMM)"]
        MAT --> FC["Fully Connected"]
        
        POOL["Pooling Operators"] --> MAXPOOL["Max Pooling"]
        POOL --> AVGPOOL["Average Pooling"]
        
        ELEM["Element-wise Operators"] --> UNARY["Unary<br>(ReLU, Sigmoid, Tanh, etc.)"]
        ELEM --> BINARY["Binary<br>(Add, Mul, Min, Max, etc.)"]
        
        OTHER["Other Operators"] --> RESIZE["Resize/Interpolation"]
        OTHER --> TRANS["Transpose"]
        OTHER --> CONCAT["Concatenation"]
    end
```

Each operator is implemented using a specialized microkernel system for maximum performance across different architectures.

Sources: [src/operator-utils.h](), [BUILD.bazel:470-492](), [src/xnnpack/operator-type.h]()

### Microkernels

Microkernels are the core computation units of XNNPACK, providing highly optimized implementations for specific operations:

| Microkernel Type | Function | Optimizations |
|------------------|----------|---------------|
| GEMM | Matrix multiplication | Tiling, SIMD, architecture-specific |
| IGEMM | Indirect GEMM (for convolution) | Memory indirection, efficient access patterns |
| Elementwise | Per-element operations | Vectorization, batch processing |
| Pooling | Spatial reduction | Efficient memory access, vectorization |
| Transposition | Data layout transformation | Cache-friendly access patterns |

Microkernels are often generated from templates to support various configurations (e.g., different register blocking sizes) and target architectures.

Sources: [BUILD.bazel:61-214](), [src/xnnpack/gemm.h](), [src/xnnpack/igemm.h]()

## Execution Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant API as XNNPACK API
    participant Sub as Subgraph System
    participant Run as Runtime
    participant Op as Operators
    participant Micro as Microkernels
    
    App->>API: xnn_initialize()
    Note over API: Initialize hardware detection
    
    alt Direct Operator Execution
        App->>API: xnn_create_*_op()
        API->>Op: Create operator
        App->>API: xnn_reshape_*_op()
        API->>Op: Update dimensions
        App->>API: xnn_setup_*_op()
        API->>Op: Set input/output pointers
        App->>API: xnn_run_op()
        API->>Op: Execute operation
        Op->>Micro: Dispatch to microkernels
    else Subgraph Execution
        App->>API: xnn_create_subgraph()
        API->>Sub: Create subgraph
        App->>API: xnn_define_tensor_value()
        API->>Sub: Define tensors
        App->>API: xnn_define_*_node()
        API->>Sub: Add operations
        App->>API: xnn_create_runtime()
        API->>Run: Build runtime from subgraph
        App->>API: xnn_reshape_external_value()
        API->>Run: Update tensor shapes
        App->>API: xnn_setup_runtime()
        API->>Run: Set input/output pointers
        App->>API: xnn_run_runtime()
        Run->>Op: Execute operations
        Op->>Micro: Dispatch to microkernels
    end
    
    App->>API: xnn_deinitialize()
```

The execution flow in XNNPACK follows a structured pattern. After initialization, applications can either use the direct operator API for individual operations or the subgraph API for more complex computational graphs. Both approaches eventually dispatch to the same highly optimized microkernel implementations.

Sources: [include/xnnpack.h:185-207](), [src/runtime.c:185-219](), [src/operator-run.c]()

## Memory Management

XNNPACK employs sophisticated memory management to minimize overhead:

1. **Weights Cache**: Stores packed weights for reuse across multiple executions
2. **Memory Planner**: Allocates minimum memory required for intermediate tensors
3. **Data Layout Optimization**: Restructures data for efficient access patterns
4. **Buffer Reuse**: Reuses memory across operations where possible

Memory usage is carefully managed to optimize for mobile and embedded devices where memory constraints are common.

Sources: [src/runtime.c:125-170](), [src/xnnpack/cache.h](), [src/xnnpack/memory-planner.h]()

## Platform Optimization

XNNPACK achieves high performance through several optimization strategies:

### Hardware Detection and Specialization

```mermaid
graph TD
    subgraph "Hardware Detection"
        INIT["xnn_initialize()"] --> DETECT["Hardware Detection"]
        DETECT --> CAPS["Determine CPU Capabilities"]
    end
    
    subgraph "Microkernel Selection"
        CAPS --> TABLES["Config Tables"]
        TABLES --> SELECT["Select Optimal Implementation"]
        SELECT --> DISPATCH["Runtime Dispatch"]
    end
    
    subgraph "Architecture-Specific Implementations"
        DISPATCH --> ARM["ARM Implementations<br>(NEON, SVE, SME)"]
        DISPATCH --> X86["x86 Implementations<br>(SSE, AVX, AVX512)"]
        DISPATCH --> WASM["WebAssembly<br>Implementations"]
        DISPATCH --> RISC["RISC-V<br>Implementations"]
    end
```

The library detects available hardware features at initialization time and selects the most efficient implementation for each operation.

Sources: [src/init.c:47-68](), [src/hardware-config.c](), [CMakeLists.txt:302-328]()

### SIMD Abstraction

XNNPACK provides a SIMD abstraction layer that allows writing architecture-agnostic code that compiles to efficient implementations on each platform. This layer includes:

- Vector data types and operations
- Platform-specific intrinsics behind common interfaces
- Optimized math functions for each architecture

Sources: [BUILD.bazel:264-284](), [src/xnnpack/simd]()

### Code Generation

Many microkernels in XNNPACK are generated from templates to support various configurations and architectures:

1. Template files (`.c.in`) define the algorithm structure
2. Generation scripts parameterize these templates
3. Generated implementations are optimized for specific architectures

This approach allows maintaining a large number of optimized implementations without excessive code duplication.

Sources: [scripts/generate-qs8-gemm.sh](), [scripts/generate-qs8-igemm.sh]()

## Integration Methods

XNNPACK is designed to be integrated into higher-level frameworks in two main ways:

1. **Direct Integration**: Using the XNNPACK C API directly
   - Initialize with `xnn_initialize()`
   - Create, setup, and run operators
   - Clean up with `xnn_deinitialize()`

2. **Framework Integration**: Used as a backend for ML frameworks
   - TensorFlow Lite uses XNNPACK as a delegate
   - PyTorch Mobile integrates XNNPACK for performance-critical operations
   - Web frameworks can use XNNPACK via WebAssembly

Sources: [include/xnnpack.h:185-207](), [src/xnnpack/subgraph.h:229-237]()

## Build System

XNNPACK supports multiple build systems:

1. **Bazel**: Primary build system with fine-grained control
2. **CMake**: Alternative build system with broad platform support

The build system provides extensive configuration options to control which architectures and optimizations are enabled.

Sources: [BUILD.bazel](), [CMakeLists.txt](), [WORKSPACE]()

## Summary

XNNPACK is a high-performance neural network inference library that provides optimized implementations across multiple platforms. Its layered architecture, from the API through operators and microkernels down to architecture-specific code, enables excellent performance while maintaining flexibility. The library's focus on mobile and embedded devices makes it particularly valuable for edge inference scenarios.

For details on specific components, see the corresponding wiki pages on Operators, Building Systems, and Runtime Execution.

---

