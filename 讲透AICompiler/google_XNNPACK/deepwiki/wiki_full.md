# Page: Overview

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

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/on-pr-merge-to-master.yml](.github/workflows/on-pr-merge-to-master.yml)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [MODULE.bazel](MODULE.bazel)
- [README.md](README.md)
- [WORKSPACE](WORKSPACE)
- [WORKSPACE.bzlmod](WORKSPACE.bzlmod)
- [bench/gemm-benchmark.h](bench/gemm-benchmark.h)
- [bench/qs8-gemm.cc](bench/qs8-gemm.cc)
- [bench/qu8-gemm.cc](bench/qu8-gemm.cc)
- [build_defs.bzl](build_defs.bzl)
- [cmake/DownloadCpuinfo.cmake](cmake/DownloadCpuinfo.cmake)
- [cmake/DownloadFXdiv.cmake](cmake/DownloadFXdiv.cmake)
- [cmake/DownloadGoogleBenchmark.cmake](cmake/DownloadGoogleBenchmark.cmake)
- [cmake/DownloadGoogleTest.cmake](cmake/DownloadGoogleTest.cmake)
- [cmake/DownloadKleidiAI.cmake](cmake/DownloadKleidiAI.cmake)
- [cmake/DownloadPThreadPool.cmake](cmake/DownloadPThreadPool.cmake)
- [cmake/x64_arm64.toolchain](cmake/x64_arm64.toolchain)
- [emscripten.bzl](emscripten.bzl)
- [include/xnnpack.h](include/xnnpack.h)
- [scripts/build-windows-arm64.cmd](scripts/build-windows-arm64.cmd)
- [scripts/build-windows-x64.cmd](scripts/build-windows-x64.cmd)
- [scripts/build-windows-x86.cmd](scripts/build-windows-x86.cmd)
- [scripts/generate-f32-qs8-vcvt.sh](scripts/generate-f32-qs8-vcvt.sh)
- [scripts/generate-qs8-gemm.sh](scripts/generate-qs8-gemm.sh)
- [scripts/generate-qs8-igemm.sh](scripts/generate-qs8-igemm.sh)
- [src/enums/operator-type.c](src/enums/operator-type.c)
- [src/init.c](src/init.c)
- [src/microparams-init.c](src/microparams-init.c)
- [src/operator-run.c](src/operator-run.c)
- [src/operators/unary-elementwise-nc.c](src/operators/unary-elementwise-nc.c)
- [src/xnnpack/compute.h](src/xnnpack/compute.h)
- [src/xnnpack/config.h](src/xnnpack/config.h)
- [src/xnnpack/gemm.h](src/xnnpack/gemm.h)
- [src/xnnpack/igemm.h](src/xnnpack/igemm.h)
- [src/xnnpack/microfnptr.h](src/xnnpack/microfnptr.h)
- [src/xnnpack/microparams-init.h](src/xnnpack/microparams-init.h)
- [src/xnnpack/microparams.h](src/xnnpack/microparams.h)
- [src/xnnpack/operator-type.h](src/xnnpack/operator-type.h)
- [src/xnnpack/operator.h](src/xnnpack/operator.h)
- [src/xnnpack/params.h](src/xnnpack/params.h)
- [src/xnnpack/simd/f16-avx512fp16.h](src/xnnpack/simd/f16-avx512fp16.h)
- [src/xnnpack/simd/f16-neonfp16arith.h](src/xnnpack/simd/f16-neonfp16arith.h)
- [src/xnnpack/simd/f16-scalar.h](src/xnnpack/simd/f16-scalar.h)
- [src/xnnpack/simd/f32-avx.h](src/xnnpack/simd/f32-avx.h)
- [src/xnnpack/simd/f32-avx2.h](src/xnnpack/simd/f32-avx2.h)
- [src/xnnpack/simd/f32-fma3.h](src/xnnpack/simd/f32-fma3.h)
- [src/xnnpack/vcvt.h](src/xnnpack/vcvt.h)
- [test/f32-qs8-vcvt.cc](test/f32-qs8-vcvt.cc)
- [test/f32-qu8-vcvt.cc](test/f32-qu8-vcvt.cc)
- [test/qu8-gemm-minmax-rndnu.cc](test/qu8-gemm-minmax-rndnu.cc)
- [test/qu8-gemm-minmax-rndnu.yaml](test/qu8-gemm-minmax-rndnu.yaml)
- [test/qu8-igemm-minmax-rndnu.cc](test/qu8-igemm-minmax-rndnu.cc)
- [test/qu8-igemm-minmax-rndnu.yaml](test/qu8-igemm-minmax-rndnu.yaml)
- [test/simd/f16-simd-avx512fp16.cc](test/simd/f16-simd-avx512fp16.cc)
- [test/simd/f16-simd-neonfp16arith.cc](test/simd/f16-simd-neonfp16arith.cc)
- [test/simd/f16-simd-scalar.cc](test/simd/f16-simd-scalar.cc)
- [test/simd/f16-simd.cc.in](test/simd/f16-simd.cc.in)
- [test/simd/f32-simd.cc](test/simd/f32-simd.cc)

</details>



This document describes XNNPACK's build system, which supports multiple platforms and architectures using both Bazel and CMake. XNNPACK is designed to build efficiently across various platforms including x86, ARM, WebAssembly, and RISC-V with architecture-specific optimizations.

## Build System Architecture

XNNPACK uses a dual build system approach, supporting both Bazel and CMake to accommodate different development environments:

```mermaid
graph TD
    subgraph "XNNPACK Build System"
        direction TB
        subgraph "Build Configuration"
            BC["Platform/Architecture Detection"]
            CF["Feature Configuration"]
            CM["Compiler Settings"]
        end

        subgraph "Build Systems"
            BZ["Bazel Build"]
            CM["CMake Build"]
        end

        subgraph "Microkernel Generation"
            MKG["Code Generation Scripts"]
            MKT["Microkernel Templates"]
            MKI["Generated Implementations"]
        end

        BC --> CF
        CF --> BZ
        CF --> CM
        MKG --> MKI
        MKT --> MKG
        MKI --> BZ
        MKI --> CM
    end

    subgraph "Dependencies"
        DEP1["pthreadpool"]
        DEP2["FXdiv"]
        DEP3["cpuinfo"]
        DEP4["GoogleTest (optional)"]
        DEP5["GoogleBenchmark (optional)"]
    end

    DEP1 & DEP2 & DEP3 --> BZ
    DEP1 & DEP2 & DEP3 --> CM
    DEP4 & DEP5 --> BZ
    DEP4 & DEP5 --> CM
```

Sources: [BUILD.bazel:9-45](), [CMakeLists.txt:9-19](), [build_defs.bzl:1-17]()

## Core Build Files

The build system is defined by the following key files:

| File | Purpose |
|------|---------|
| [BUILD.bazel]() | Primary Bazel build file with targets, rules, and configurations |
| [CMakeLists.txt]() | Primary CMake configuration file |
| [build_defs.bzl]() | Bazel build definitions and custom rules |
| [build_params.bzl]() | Parameters and configurations for Bazel build |
| [WORKSPACE]() | Defines external dependencies for Bazel |
| [cmake/*.cmake]() | CMake utility scripts (DownloadCpuinfo.cmake, etc.) |

Sources: [BUILD.bazel](), [CMakeLists.txt](), [build_defs.bzl](), [WORKSPACE:1-20]()

## Bazel Build System

XNNPACK's Bazel build system is organized around modular components and conditional compilation for different architectures.

```mermaid
flowchart TD
    subgraph "Bazel Build Flow"
        direction TB
        WS["WORKSPACE\nExternal Dependencies"] --> BD
        BD["build_defs.bzl\nBuild Rules"] --> BP
        BP["build_params.bzl\nBuild Parameters"] --> BB
        BB["BUILD.bazel\nMain Build File"] --> MK
        MK["microkernel targets"] --> XP
        XP["XNNPACK Target"]
    end

    subgraph "Key Build Rules"
        XL["xnnpack_cc_library"]
        XT["xnnpack_transitive_source_list"]
        XM["xnnpack_min_size_copts"]
        XC["xnnpack_configurable_defines"]
    end

    BD --> XL & XT & XM & XC
    XL & XT & XM & XC --> BB
```

Sources: [BUILD.bazel:9-45](), [build_defs.bzl:1-205]()

### Key Bazel Features

1. **Custom Build Rules**: Defined in `build_defs.bzl` to simplify the creation of library targets.
   ```python
   # Example from build_defs.bzl
   def xnnpack_cc_library(name, **kwargs):
     # Custom library creation rule
   ```

2. **Architecture Detection and Configuration**: 
   - Uses `config_setting` to detect architecture and enable specific features.
   - Conditionally enables SIMD instructions based on architecture.

   ```python
   # Example from BUILD.bazel
   config_setting(
       name = "xnn_enable_arm_fp16_scalar_explicit_true",
       define_values = {"xnn_enable_arm_fp16_scalar": "true"},
   )
   ```

3. **Source Organization**:
   - Microkernels are organized by architecture and instruction set
   - Uses `select()` to conditionally include relevant source files

Sources: [BUILD.bazel:1194-1337](), [build_defs.bzl:312-333]()

### Microkernel Generation

The Bazel build system uses a generator to produce architecture-specific implementation files:

```python
genrule(
    name = "generated_microkernel_lists",
    srcs = glob([
        "**/*.c",
        "**/*.cc",
        "**/*.S",
    ]),
    outs = ([
        "testdata/gen/microkernels.bzl",
        "testdata/cmake/gen/microkernels.cmake",
    ] + ["testdata/gen/" + arch + "_microkernels.bzl" for arch in xnnpack_archs()] +
        ["testdata/cmake/gen/" + arch + "_microkernels.cmake" for arch in xnnpack_archs()]),
    cmd = ("$(location //tools:update_microkernels) " +
           "--output $(RULEDIR)/testdata " +
           "--root_dir %s" % (package_name() if package_name() else ".")),
    compatible_with = [],
    tools = ["//tools:update_microkernels"],
    visibility = ["//:__subpackages__"],
)
```

Sources: [BUILD.bazel:638-656]()

## CMake Build System

The CMake build system is designed to work across multiple platforms with robust architecture detection.

```mermaid
flowchart TD
    subgraph "CMake Build Configuration Flow"
        direction TB
        CM["CMakeLists.txt"] --> PD
        PD["Platform Detection"] --> AD
        AD["Architecture Detection"] --> FE
        FE["Feature Enablement"] --> DM
        DM["Dependency Management"] --> SL
        SL["Source Lists Generation"] --> BC
        BC["Build Configuration"]
    end

    subgraph "Key CMake Components"
        direction LR
        DC["DownloadCpuinfo.cmake"]
        DF["DownloadFXdiv.cmake"]
        DP["DownloadPThreadPool.cmake"]
        DG["DownloadGoogleTest.cmake"]
        GB["DownloadGoogleBenchmark.cmake"]
    end

    DM --> DC & DF & DP & DG & GB
```

Sources: [CMakeLists.txt:9-105](), [cmake/DownloadCpuinfo.cmake](), [cmake/DownloadPThreadPool.cmake]()

### Architecture Detection

The CMake build system detects the target processor and sets appropriate variables:

```cmake
# Determine target processor
IF(CMAKE_OSX_ARCHITECTURES)
  LIST(LENGTH CMAKE_OSX_ARCHITECTURES CMAKE_OSX_ARCHITECTURES_COUNT)
  IF(CMAKE_OSX_ARCHITECTURES_COUNT GREATER 1)
    MESSAGE(FATAL_ERROR "Unsupported XNNPACK build with multiple OSX architectures (${CMAKE_OSX_ARCHITECTURES}). "
      "Specify a single architecture in CMAKE_OSX_ARCHITECTURES and re-configure. ")
  ENDIF()
  IF(NOT CMAKE_OSX_ARCHITECTURES MATCHES "^(x86_64|arm64|arm64e|arm64_32)$")
    MESSAGE(FATAL_ERROR "Unrecognized CMAKE_OSX_ARCHITECTURES value \"${CMAKE_OSX_ARCHITECTURES}\"")
  ENDIF()
  SET(XNNPACK_TARGET_PROCESSOR "${CMAKE_OSX_ARCHITECTURES}")
  ADD_COMPILE_OPTIONS("-Wno-shorten-64-to-32")
ELSEIF(CMAKE_GENERATOR MATCHES "^Visual Studio " AND CMAKE_GENERATOR_PLATFORM)
  # Windows platform detection
ELSE()
  # Default platform detection
ENDIF()
```

Sources: [CMakeLists.txt:66-105]()

### Feature Configuration

CMake provides options to enable or disable specific architecture features:

```cmake
OPTION(XNNPACK_ENABLE_ARM_FP16_SCALAR "Build XNNPACK with ARM FP16 (FP16 data processing) scalar micro-kernels" ON)
OPTION(XNNPACK_ENABLE_ARM_FP16_VECTOR "Build XNNPACK with ARM FP16 (FP16 data processing) vector micro-kernels" ON)
OPTION(XNNPACK_ENABLE_ARM_BF16 "Build XNNPACK with ARM BF16 (BFLOAT16) micro-kernels" ON)
OPTION(XNNPACK_ENABLE_ARM_DOTPROD "Build XNNPACK with ARM DotProd (integer dot product) micro-kernels" ON)
OPTION(XNNPACK_ENABLE_ARM_I8MM "Build XNNPACK with ARM I8MM (8-bit integer matrix multiply accumulate) micro-kernels" ON)
```

Sources: [CMakeLists.txt:108-126]()

### Dependency Management

CMake downloads dependencies if not available on the system:

```cmake
IF(NOT XNNPACK_USE_SYSTEM_LIBS)
  IF(NOT DEFINED CPUINFO_SOURCE_DIR)
    MESSAGE(STATUS "Downloading cpuinfo to ${CMAKE_BINARY_DIR}/cpuinfo-source (define CPUINFO_SOURCE_DIR to avoid it)")
    CONFIGURE_FILE(cmake/DownloadCpuinfo.cmake "${CMAKE_BINARY_DIR}/cpuinfo-download/CMakeLists.txt")
    EXECUTE_PROCESS(COMMAND "${CMAKE_COMMAND}" -G "${CMAKE_GENERATOR}" .
      WORKING_DIRECTORY "${CMAKE_BINARY_DIR}/cpuinfo-download")
    EXECUTE_PROCESS(COMMAND "${CMAKE_COMMAND}" --build .
      WORKING_DIRECTORY "${CMAKE_BINARY_DIR}/cpuinfo-download")
    SET(CPUINFO_SOURCE_DIR "${CMAKE_BINARY_DIR}/cpuinfo-source" CACHE STRING "cpuinfo source directory")
  ENDIF()
  # Similar blocks for other dependencies
ENDIF()
```

Sources: [CMakeLists.txt:387-446]()

## Microkernel and Architecture Support

A core feature of XNNPACK's build system is its ability to support different architectures through specialized microkernel implementations.

```mermaid
graph TD
    subgraph "Architecture Support System"
        direction TB
        subgraph "Architecture Detection"
            AD["Detect Processor Type"] --> AO[Architecture Options]
            AO --> FC[Feature Configuration]
        end

        subgraph "Microkernel Selection"
            MKS["Source Generation Scripts\ngenerate-*.sh"] --> MKT["Microkernel Templates\n*.c.in files"]
            MKT --> MKI["Generated Implementations\n*.c files"]
            MKI --> MKR["Runtime Dispatch\nconfigs/*.c"]
        end
        
        FC --> MKS
    end

    subgraph "Architecture Layer"
        direction LR
        ARM["ARM\n(NEON, SVE, SME)"]
        X86["x86\n(SSE, AVX, AVX2, AVX512)"]
        WASM["WebAssembly\n(SIMD, Relaxed SIMD)"]
        RISCV["RISC-V\n(Vector Extension)"]
        HVX["Hexagon HVX"]
    end

    ARM & X86 & WASM & RISCV & HVX --> AD
```

Sources: [CMakeLists.txt:66-105](), [BUILD.bazel:264-284](), [scripts/generate-qs8-gemm.sh](), [scripts/generate-qs8-igemm.sh]()

### Conditional Compilation by Architecture

Both Bazel and CMake conditionally include architecture-specific code:

#### Bazel Example:
```python
# Generated for each architecture
[
    xnnpack_cc_library_for_arch(
        name = arch + "_prod_microkernels",
        srcs = prod_asm_srcs_for_arch(arch) + prod_c_srcs_for_arch(arch),
        arch = arch,
        compatible_with = [],
        defines = xnnpack_configurable_defines(),
        # Internal build flag.
        tags = ["nobuilder"],
        deps = MICROKERNEL_DEPS,
    )
    for arch in xnnpack_archs()
]
```

Sources: [BUILD.bazel:667-690]()

#### CMake Example:
```cmake
# ARM-specific microkernel inclusion
IF(XNNPACK_TARGET_PROCESSOR STREQUAL "arm")
  LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_ARMSIMD32_MICROKERNEL_SRCS})
  LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_NEON_MICROKERNEL_SRCS})
  LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_NEONFP16_MICROKERNEL_SRCS})
  LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_NEONFMA_MICROKERNEL_SRCS})
  LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_NEONV8_MICROKERNEL_SRCS})
  IF(XNNPACK_ENABLE_ARM_FP16_SCALAR)
    LIST(APPEND PROD_MICROKERNEL_SRCS ${PROD_FP16ARITH_MICROKERNEL_SRCS})
  ENDIF()
  # More architecture-specific inclusions
ENDIF()
```

Sources: [CMakeLists.txt:581-623]()

## Dependency Management

The build system handles dependencies differently for Bazel and CMake.

### Bazel Dependencies

Bazel dependencies are managed through the WORKSPACE file:

```python
# Google Test framework, used by most unit-tests.
http_archive(
    name = "com_google_googletest",
    sha256 = "648b9430fca63acc68c59ee98f624dcbcd9c24ea6b278c306ab6b7f49f62034a",
    strip_prefix = "googletest-d144031940543e15423a25ae5a8a74141044862f",
    urls = ["https://github.com/google/googletest/archive/d144031940543e15423a25ae5a8a74141044862f.zip"],
)

# FXdiv library, used for repeated integer division by the same factor
http_archive(
    name = "FXdiv",
    sha256 = "ab7dfb08829bee33dca38405d647868fb214ac685e379ec7ef2bebcd234cd44d",
    strip_prefix = "FXdiv-b408327ac2a15ec3e43352421954f5b1967701d1",
    urls = ["https://github.com/Maratyszcza/FXdiv/archive/b408327ac2a15ec3e43352421954f5b1967701d1.zip"],
)
```

Sources: [WORKSPACE:54-81]()

### CMake Dependencies

CMake dependencies are downloaded and configured during the build process:

```cmake
IF(NOT XNNPACK_USE_SYSTEM_LIBS)
  IF(NOT DEFINED CPUINFO_SOURCE_DIR)
    MESSAGE(STATUS "Downloading cpuinfo to ${CMAKE_BINARY_DIR}/cpuinfo-source (define CPUINFO_SOURCE_DIR to avoid it)")
    CONFIGURE_FILE(cmake/DownloadCpuinfo.cmake "${CMAKE_BINARY_DIR}/cpuinfo-download/CMakeLists.txt")
    EXECUTE_PROCESS(COMMAND "${CMAKE_COMMAND}" -G "${CMAKE_GENERATOR}" .
      WORKING_DIRECTORY "${CMAKE_BINARY_DIR}/cpuinfo-download")
    EXECUTE_PROCESS(COMMAND "${CMAKE_COMMAND}" --build .
      WORKING_DIRECTORY "${CMAKE_BINARY_DIR}/cpuinfo-download")
    SET(CPUINFO_SOURCE_DIR "${CMAKE_BINARY_DIR}/cpuinfo-source" CACHE STRING "cpuinfo source directory")
  ENDIF()
  # Similar blocks for other dependencies
ENDIF()
```

Sources: [CMakeLists.txt:387-446]()

## Microkernel Generation System

A critical part of XNNPACK's build system is the microkernel generation process that creates optimized implementations for different architectures.

```mermaid
flowchart TD
    subgraph "Microkernel Generation System"
        direction TB
        TEMPL["Template Files\n*.c.in"] --> GENSCR["Generation Scripts\ngenerate-*.sh"]
        GENSCR --> XNGEN["XNGEN Tool\ntools/xngen"]
        XNGEN --> IMPLS["Generated Implementations\n*.c files"]
        IMPLS --> CONF["Config Registration\nsrc/configs/*.c"]
        CONF --> DISP["Runtime Dispatch"]
    end

    subgraph "Architecture Parameters"
        ARM["ARM Parameters"]
        X86["x86 Parameters"]
        WASM["WebAssembly Parameters"]
        RISCV["RISC-V Parameters"]
    end

    ARM & X86 & WASM & RISCV --> GENSCR
```

Sources: [scripts/generate-qs8-gemm.sh:1-40](), [scripts/generate-qs8-igemm.sh:1-14]()

Example of microkernel generation script:

```bash
# From generate-qs8-gemm.sh
tools/xngen src/qs8-gemm/scalar.c.in -D MR=1 -D NR=2 -D REQUANTIZATION= -D VARIANT= -D DATATYPE=QD8 -D WASM=0 -o src/qd8-f32-qc8w-gemm/gen/qd8-f32-qc8w-gemm-1x2-minmax-scalar.c
```

Sources: [scripts/generate-qs8-gemm.sh:8-39]()

## Build Configuration Options

Both build systems offer configuration options to customize the build.

### Bazel Configuration Options

Bazel configurations are defined through build flags and config_setting rules:

```python
# Enables usage of ARM FP16 (FP16 arithmetics) scalar kernels.
config_setting(
    name = "xnn_enable_arm_fp16_scalar_explicit_true",
    define_values = {"xnn_enable_arm_fp16_scalar": "true"},
)

# Disables usage of ARM FP16 (FP16 arithmetics) scalar kernels.
config_setting(
    name = "xnn_enable_arm_fp16_scalar_explicit_false",
    define_values = {"xnn_enable_arm_fp16_scalar": "false"},
)
```

Sources: [BUILD.bazel:1194-1206]()

### CMake Configuration Options

CMake options provide similar configurability:

```cmake
OPTION(XNNPACK_LIBRARY_TYPE "Type of library (shared, static, or default) to build" "default")
OPTION(XNNPACK_ENABLE_ASSEMBLY "Build XNNPACK with assembly micro-kernels" ON)
OPTION(XNNPACK_ENABLE_MEMOPT "Build XNNPACK with optimized memory allocation scheme" ON)
OPTION(XNNPACK_ENABLE_SPARSE "Build XNNPACK with graph rewriting for sparse inference" ON)
OPTION(XNNPACK_BUILD_LIBRARY "Build XNNPACK library" ON)
OPTION(XNNPACK_BUILD_TESTS "Build XNNPACK unit tests" ON)
OPTION(XNNPACK_BUILD_ALL_MICROKERNELS "Builds all XNNPACK Microkernels" ON)
OPTION(XNNPACK_BUILD_BENCHMARKS "Build XNNPACK benchmarks" ON)
OPTION(XNNPACK_BUILD_WITH_LIBM "Build XNNPACK with libm, can turn off on Windows to avoid mutiple math functions issue." ON)
OPTION(XNNPACK_USE_SYSTEM_LIBS "Use system-provided dependency libraries" OFF)
```

Sources: [CMakeLists.txt:44-61]()

## CI/CD Integration

The build system includes GitHub Actions workflows for continuous integration:

```yaml
name: Build and Run Tests

jobs:
  cmake-linux-x86_64:
    runs-on: 'ubuntu-24.04-8core'
    steps:
      - uses: actions/checkout@v4
      - name: Update apt
        run: |
          echo 'set man-db/auto-update false' | sudo debconf-communicate >/dev/null
          sudo dpkg-reconfigure man-db
          sudo apt update
      - name: Install ninja
        run: sudo apt install ninja-build
      - name: Setup ccache
        uses: hendrikmuhs/ccache-action@v1.2
      - name: Configure and build
        run: scripts/build-local.sh
      - name: Run tests
        if: ${{ inputs.run-tests }}
        run: ctest --output-on-failure --parallel $(nproc)
        working-directory: ${{ github.workspace }}/build/local
```

Sources: [.github/workflows/build.yml:22-46]()

## Cross-Compilation Support

The build system supports cross-compilation for various architectures:

```yaml
cmake-linux-armhf:
  runs-on: arm-ubuntu-arm-22.04-8core
  steps:
    # Setup steps omitted
    - name: Install armhf cross-toolchain
      run: sudo apt install crossbuild-essential-armhf
    - name: Configure and build
      run: scripts/build-linux-armhf.sh -DCMAKE_BUILD_TYPE=Release
    - name: Link the armhf loader to run the test binaries
      run: sudo ln -s /usr/arm-linux-gnueabihf/lib/ld-linux-armhf.so.3 /usr/lib/ld-linux-armhf.so.3
    - name: Run tests
      env:
        LD_LIBRARY_PATH: /usr/arm-linux-gnueabihf/lib/:${{ env.LD_LIBRARY_PATH }}
      run: ctest --output-on-failure --parallel $(nproc)
```

Sources: [.github/workflows/build.yml:74-104]()

## Conclusion

XNNPACK's build system is designed to handle the complexity of building highly optimized neural network operators across multiple architectures and platforms. It uses both Bazel and CMake to provide flexibility for different development environments, with robust architecture detection, microkernel generation, and dependency management systems. The conditional compilation and configuration options allow for fine-tuning of the build for specific target platforms and use cases.

---

# Page: Supported Platforms and Architecture Detection

# Supported Platforms and Architecture Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/on-pr-merge-to-master.yml](.github/workflows/on-pr-merge-to-master.yml)
- [MODULE.bazel](MODULE.bazel)
- [README.md](README.md)
- [WORKSPACE](WORKSPACE)
- [WORKSPACE.bzlmod](WORKSPACE.bzlmod)
- [bench/gemm-benchmark.h](bench/gemm-benchmark.h)
- [bench/utils.cc](bench/utils.cc)
- [bench/utils.h](bench/utils.h)
- [build_defs.bzl](build_defs.bzl)
- [cmake/DownloadCpuinfo.cmake](cmake/DownloadCpuinfo.cmake)
- [cmake/DownloadFXdiv.cmake](cmake/DownloadFXdiv.cmake)
- [cmake/DownloadGoogleBenchmark.cmake](cmake/DownloadGoogleBenchmark.cmake)
- [cmake/DownloadGoogleTest.cmake](cmake/DownloadGoogleTest.cmake)
- [cmake/DownloadKleidiAI.cmake](cmake/DownloadKleidiAI.cmake)
- [cmake/DownloadPThreadPool.cmake](cmake/DownloadPThreadPool.cmake)
- [cmake/x64_arm64.toolchain](cmake/x64_arm64.toolchain)
- [emscripten.bzl](emscripten.bzl)
- [scripts/build-windows-arm64.cmd](scripts/build-windows-arm64.cmd)
- [scripts/build-windows-x64.cmd](scripts/build-windows-x64.cmd)
- [scripts/build-windows-x86.cmd](scripts/build-windows-x86.cmd)
- [src/configs/hardware-config.c](src/configs/hardware-config.c)
- [src/xnnpack/hardware-config.h](src/xnnpack/hardware-config.h)
- [src/xnnpack/isa-checks.h](src/xnnpack/isa-checks.h)
- [src/xnnpack/simd/f16-avx512fp16.h](src/xnnpack/simd/f16-avx512fp16.h)
- [src/xnnpack/simd/f16-neonfp16arith.h](src/xnnpack/simd/f16-neonfp16arith.h)
- [src/xnnpack/simd/f16-scalar.h](src/xnnpack/simd/f16-scalar.h)
- [src/xnnpack/simd/f32-avx.h](src/xnnpack/simd/f32-avx.h)
- [src/xnnpack/simd/f32-avx2.h](src/xnnpack/simd/f32-avx2.h)
- [src/xnnpack/simd/f32-fma3.h](src/xnnpack/simd/f32-fma3.h)
- [test/simd/f16-simd-avx512fp16.cc](test/simd/f16-simd-avx512fp16.cc)
- [test/simd/f16-simd-neonfp16arith.cc](test/simd/f16-simd-neonfp16arith.cc)
- [test/simd/f16-simd-scalar.cc](test/simd/f16-simd-scalar.cc)
- [test/simd/f16-simd.cc.in](test/simd/f16-simd.cc.in)
- [test/simd/f32-simd.cc](test/simd/f32-simd.cc)
- [tools/update-microkernels.py](tools/update-microkernels.py)
- [tools/xnncommon.py](tools/xnncommon.py)

</details>



XNNPACK is designed to run efficiently across a wide range of hardware platforms by detecting available CPU features at runtime and selecting the most optimized implementation paths. This page explains how XNNPACK identifies target architectures, detects CPU capabilities, and enables architecture-specific optimizations.

## Supported Platforms

XNNPACK officially supports the following architectures and platforms:

| Architecture | Platforms | Instruction Set Extensions |
|--------------|-----------|----------------------------|
| ARM64 (AArch64) | Android, iOS, macOS, Linux, Windows | NEON, FP16, BF16, DOT, I8MM, SVE, SVE2, SME, SME2 |
| ARM32 (AArch32) | Android, Linux | NEON, VFPv2, VFPv3, FP16 |
| x86 and x86-64 | Windows, Linux, macOS, Android, iOS simulator | SSE2, SSSE3, SSE4.1, AVX, AVX2, FMA3, F16C, AVX512 variants |
| WebAssembly | Browsers, Node.js | MVP, SIMD, Relaxed SIMD |
| RISC-V | Linux | Vector Extension (RVV), FP16 |
| Hexagon | DSP | HVX |

The library is designed to gracefully fall back to the most efficient available implementation when running on hardware with limited capabilities.

Sources: [README.md:5-14](), [build_defs.bzl:86-162]()

## Architecture Detection System

XNNPACK uses a modular architecture detection system to identify hardware capabilities at runtime.

```mermaid
flowchart TD
    A["Application"] --> B["xnn_init_hardware_config()"]
    B --> C{"CPUInfo Available?"}
    
    C -->|"Yes"| D["cpuinfo_initialize()"]
    C -->|"No"| E["Platform-specific Detection"]
    
    D --> F["Query CPU Features"]
    F --> G["cpuinfo_has_arm_neon()"]
    F --> H["cpuinfo_has_x86_avx2()"]
    F --> I["cpuinfo_has_arm_sve()"]
    F --> J["...other feature checks"]
    
    E --> K["Windows API"]
    E --> L["RISC-V Auxiliary Vectors"]
    E --> M["WebAssembly Feature Detection"]
    
    G & H & I & J & K & L & M --> N["Populate xnn_hardware_config"]
    
    N --> O["Return Config Pointer"]
```

This architecture detection system is designed to work across multiple platforms, providing a consistent interface for the rest of the library to query hardware capabilities.

Sources: [src/configs/hardware-config.c:67-446](), [src/xnnpack/hardware-config.h:82-162]()

### Hardware Config Structure

The core of the architecture detection system is the `xnn_hardware_config` structure, which stores information about detected CPU features:

```mermaid
classDiagram
    class xnn_hardware_config {
        uint64_t arch_flags
        bool use_arm_neon
        bool use_arm_neon_fp16
        bool use_arm_neon_fma
        bool use_arm_neon_v8
        bool use_arm_fp16_arith
        bool use_arm_neon_fp16_arith
        bool use_arm_neon_bf16
        bool use_arm_neon_dot
        bool use_arm_neon_i8mm
        bool use_arm_sve
        bool use_arm_sve2
        bool use_arm_sme
        bool use_arm_sme2
        bool use_x86_ssse3
        bool use_x86_avx
        bool use_x86_avx2
        bool use_x86_avx512f
        bool use_riscv_vector
        bool use_hvx
        size_t l1_data_cache_bytes
        size_t l2_data_cache_bytes
    }
```

This structure serves as a central repository of hardware capabilities that can be queried by various parts of the library to select optimized code paths.

Sources: [src/xnnpack/hardware-config.h:82-162]()

### Architecture Flag Enums

XNNPACK defines architecture-specific flags as enum values that represent different CPU features:

```mermaid
classDiagram
    class xnn_arch_flags {
        <<enumeration>>
        xnn_arch_arm_v6
        xnn_arch_arm_vfpv2
        xnn_arch_arm_vfpv3
        xnn_arch_arm_neon
        xnn_arch_arm_neon_fma
        xnn_arch_arm_neon_v8
        xnn_arch_arm_fp16_arith
        xnn_arch_arm_neon_fp16_arith
        xnn_arch_arm_neon_dot
        xnn_arch_arm_neon_i8mm
        xnn_arch_arm_sve
        xnn_arch_arm_sme
        xnn_arch_x86_ssse3
        xnn_arch_x86_avx
        xnn_arch_x86_avx2
        xnn_arch_x86_avx512f
        xnn_arch_riscv_vector
        xnn_arch_wasm_pshufb
        xnn_arch_hvx
    }
```

These flags are stored in the `arch_flags` field of the hardware config structure, allowing for efficient querying of supported features.

Sources: [src/xnnpack/hardware-config.h:19-79]()

## CPU Feature Detection Process

### Initialization Process

The CPU feature detection process starts with the initialization of the hardware configuration:

```mermaid
sequenceDiagram
    participant App as Application
    participant Init as xnn_init_hardware_config()
    participant CPUInfo as cpuinfo_initialize()
    participant HWConfig as hardware_config

    App->>Init: Call
    Init->>CPUInfo: Initialize CPUInfo library
    
    alt CPUInfo initialized successfully
        CPUInfo-->>Init: Return success
        Init->>CPUInfo: Query specific features
        CPUInfo-->>Init: Return feature availability
    else CPUInfo initialization failed
        CPUInfo-->>Init: Return failure
        Init->>Init: Use platform-specific detection
    end
    
    Init->>HWConfig: Populate feature flags
    Init-->>App: Return pointer to hardware_config
```

The `xnn_init_hardware_config()` function performs the following steps:

1. Initializes the CPUInfo library (if available)
2. Queries CPU features using CPUInfo or platform-specific methods
3. Populates the hardware config structure with detected features
4. Returns a pointer to the hardware config structure

Sources: [src/configs/hardware-config.c:71-445](), [src/configs/hardware-config.c:447-481]()

### Platform-Specific Detection

XNNPACK uses different detection mechanisms depending on the platform:

#### ARM Detection

```c
// On Windows
#if XNN_PLATFORM_WINDOWS
  SYSTEM_INFO system_info;
  GetSystemInfo(&system_info);
  hardware_config.use_arm_neon_fp16_arith = !!IsProcessorFeaturePresent(PF_ARM_V82_DP_INSTRUCTIONS_AVAILABLE);
#else
  // On other platforms, use CPUInfo
  hardware_config.use_arm_fp16_arith = cpuinfo_has_arm_fp16_arith();
  hardware_config.use_arm_neon_fp16_arith = cpuinfo_has_arm_neon_fp16_arith();
  // ...
#endif
```

Sources: [src/configs/hardware-config.c:72-114]()

#### x86 Detection

```c
hardware_config.use_x86_ssse3 = cpuinfo_has_x86_ssse3();
hardware_config.use_x86_avx = cpuinfo_has_x86_avx();
hardware_config.use_x86_avx2 = cpuinfo_has_x86_avx2();
// ...
```

Sources: [src/configs/hardware-config.c:116-201]()

#### RISC-V Detection

```c
const long hwcap = getauxval(AT_HWCAP);
hardware_config.use_riscv_vector = (hwcap & COMPAT_HWCAP_ISA_V) != 0;
```

Sources: [src/configs/hardware-config.c:211-224]()

#### WebAssembly Detection

```c
// On WebAssembly, detect x86 platform by behavior of NaN operations
static const volatile float inf = INFINITY;
hardware_config.is_x86 = signbit(inf - inf);

// Detect SIMD capabilities by testing instruction behavior
hardware_config.use_wasm_pshufb = !wasm_v128_any_true(diff);
```

Sources: [src/configs/hardware-config.c:243-315]()

## Runtime Feature Selection

Once the hardware configuration is initialized, XNNPACK uses it to select optimized code paths at runtime:

```mermaid
flowchart LR
    A["Operation Request"] --> B[xnn_init_hardware_config]
    B --> C["hardware_config"]
    
    C --> D1{"hardware_config->use_arm_neon?"}
    C --> D2{"hardware_config->use_x86_avx2?"}
    C --> D3{"hardware_config->use_riscv_vector?"}
    
    D1 -->|"Yes"| E1["ARM NEON Microkernel"]
    D1 -->|"No"| F["Generic Microkernel"]
    
    D2 -->|"Yes"| E2["AVX2 Microkernel"]
    D2 -->|"No"| F
    
    D3 -->|"Yes"| E3["RISC-V Vector Microkernel"]
    D3 -->|"No"| F
    
    E1 & E2 & E3 & F --> G["Execute Operation"]
```

XNNPACK provides utility functions to check for specific CPU features in benchmarks and tests:

```c
bool CheckNEON(benchmark::State& state) {
  const xnn_hardware_config* hardware_config = xnn_init_hardware_config();
  if (hardware_config == nullptr || !hardware_config->use_arm_neon) {
    state.SkipWithError("no NEON extension");
    return false;
  }
  return true;
}
```

Sources: [bench/utils.cc:297-321](), [bench/utils.cc:457-487](), [src/xnnpack/isa-checks.h:47-70]()

### Feature Checks in Microkernels

XNNPACK uses macros to check for CPU features in both test code and production code:

```c
#define TEST_REQUIRES_X86_AVX2 TEST_REQUIRES_HWCONFIG_FLAG(use_x86_avx2)
```

These macros ensure that code paths requiring specific CPU features are only executed when those features are available.

Sources: [src/xnnpack/isa-checks.h:136-144](), [test/simd/f16-simd-avx512fp16.cc:34]()

## Build System Integration

XNNPACK's build system is designed to handle multiple architectures with architecture-specific source files and compiler flags.

### Bazel Build System

The `xnnpack_cc_library` function in `build_defs.bzl` supports architecture-specific source files and compiler flags:

```mermaid
flowchart TD
    A["xnnpack_cc_library()"] --> B["Select Sources by Architecture"]
    
    B --> C1["aarch32_srcs for ARM32"]
    B --> C2["aarch64_srcs for ARM64"]
    B --> C3["x86_srcs for x86/x86-64"]
    B --> C4["riscv_srcs for RISC-V"]
    B --> C5["wasm_srcs for WebAssembly"]
    B --> C6["hexagon_srcs for Hexagon"]
    
    A --> D["Select Compiler Flags by Architecture"]
    
    D --> E1["aarch32_copts for ARM32"]
    D --> E2["aarch64_copts for ARM64"]
    D --> E3["gcc_x86_copts/msvc_x86_copts for x86"]
    D --> E4["riscv_copts for RISC-V"]
    D --> E5["wasm_copts for WebAssembly"]
    D --> E6["hexagon_copts for Hexagon"]
    
    C1 & C2 & C3 & C4 & C5 & C6 & E1 & E2 & E3 & E4 & E5 & E6 --> F["native.cc_library()"]
```

This allows for efficient conditional compilation based on the target architecture.

Sources: [build_defs.bzl:86-240]()

### CMake Build System

The CMake build system uses platform-specific compilation options and source files:

```
SET(AARCH64_NEONFP16_MICROKERNEL_SRCS
  src/f16-gemm/gen/f16-gemm-6x8-minmax-neonfp16arith-aarch64.c
  src/f16-gemm/gen/f16-gemm-6x16-minmax-neonfp16arith-aarch64.c
  ...)
```

These files are conditionally included based on the target architecture.

Sources: [tools/update-microkernels.py:437-468]()

### CI/CD Pipeline

XNNPACK's CI/CD pipeline builds and tests the library on multiple architectures:

```mermaid
flowchart TD
    A["GitHub Actions"] --> B["Build Matrix"]
    
    B --> C1["cmake-linux-x86_64"]
    B --> C2["cmake-linux-aarch64"]
    B --> C3["cmake-linux-armhf"]
    B --> C4["cmake-linux-riscv64"]
    B --> C5["cmake-windows-arm64"]
    B --> C6["cmake-windows-x64"]
    B --> C7["cmake-ios-arm64"]
    B --> C8["bazel-linux-x86_64"]
    
    C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 --> D["Build and Test"]
```

This ensures that XNNPACK works correctly on all supported platforms.

Sources: [.github/workflows/build.yml:22-585]()

## Hardware-Specific Optimizations

XNNPACK implements hardware-specific optimizations using SIMD intrinsics:

### x86 AVX512FP16 Optimizations

```c
// SIMD vector type for f16 using AVX512F.
typedef __m512h xnn_simd_f16_t;
#define xnn_simd_size_f16 32
#define xnn_simd_log2_size_f16 5

static XNN_INLINE xnn_simd_f16_t xnn_add_f16(xnn_simd_f16_t a,
                                             xnn_simd_f16_t b) {
  return _mm512_add_ph(a, b);
}
```

Sources: [src/xnnpack/simd/f16-avx512fp16.h:19-65]()

### ARM NEON Optimizations

```c
// SIMD vector type for f16 using NEON.
typedef float16x8_t xnn_simd_f16_t;
#define xnn_simd_size_f16 8
#define xnn_simd_log2_size_f16 3

static XNN_INLINE xnn_simd_f16_t xnn_add_f16(xnn_simd_f16_t a,
                                             xnn_simd_f16_t b) {
  return vaddq_f16(a, b);
}
```

Sources: [src/xnnpack/simd/f16-neonfp16arith.h:17-30]()

### Scalar Fallbacks

```c
// SIMD vector type for f16 using SCALAR.
typedef xnn_float16 xnn_simd_f16_t;
#define xnn_simd_size_f16 1
#define xnn_simd_log2_size_f16 0

static XNN_INLINE xnn_simd_f16_t xnn_add_f16(xnn_simd_f16_t a,
                                             xnn_simd_f16_t b) {
#if XNN_HAVE_FLOAT16
  return a + b;
#else
  return xnn_float16_from_float(xnn_float16_to_float(a) +
                                xnn_float16_to_float(b));
#endif  // XNN_HAVE_FLOAT16
}
```

Sources: [src/xnnpack/simd/f16-scalar.h:17-52]()

## Testing and Verification

XNNPACK includes thorough testing for architecture-specific code paths:

```c
// Test for x86 AVX512FP16
TEST_F(F16SimdAVX512FP16Test, Add) {
  // Skip the test if AVX512FP16 is not supported
  TEST_REQUIRES_X86_AVX512FP16;
  
  // Load test values
  const xnn_simd_f16_t va = xnn_load_f16(inputs_.data());
  const xnn_simd_f16_t vb = xnn_load_f16(inputs_.data() + xnn_simd_size_f16);
  
  // Perform the operation
  const xnn_simd_f16_t vc = xnn_add_f16(va, vb);
  
  // Store the result
  xnn_store_f16(output_.data(), vc);
  
  // Verify the result
  for (size_t i = 0; i < xnn_simd_size_f16; i++) {
    EXPECT_EQ(output_[i], xnn_float16_from_float(
                               xnn_float16_to_float(inputs_[i]) +
                               xnn_float16_to_float(inputs_[i + xnn_simd_size_f16])));
  }
}
```

Sources: [test/simd/f16-simd-avx512fp16.cc:60-704](), [test/simd/f16-simd-neonfp16arith.cc:1-23]()

## Dynamic Module Behavior

When an application using XNNPACK starts, it initializes the hardware configuration by calling `xnn_init_hardware_config()`. This function detects the available CPU features and populates the hardware configuration structure. The rest of the library then uses this configuration to select optimized code paths.

The hardware detection process is efficient and happens only once, as it's protected by a once flag:

```c
XNN_INIT_ONCE_GUARD(hardware);

// ...

XNN_INIT_ONCE(hardware);
```

This ensures that the hardware detection overhead is minimized.

Sources: [src/configs/hardware-config.c:69](), [src/configs/hardware-config.c:479]()

## Summary

XNNPACK's architecture detection system allows it to run efficiently on a wide range of hardware platforms by:

1. Detecting CPU features at runtime
2. Selecting optimized code paths based on detected features
3. Supporting conditional compilation for different architectures
4. Providing a consistent interface for querying hardware capabilities
5. Falling back to generic implementations when optimized paths are not available

This approach ensures that XNNPACK can deliver high performance across various platforms while maintaining a clean and maintainable codebase.

Sources: [README.md:4-14](), [src/configs/hardware-config.c:446-481]()

---

# Page: Core APIs and Runtime

# Core APIs and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [bench/qs8-gemm.cc](bench/qs8-gemm.cc)
- [bench/qu8-gemm.cc](bench/qu8-gemm.cc)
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



This document provides a comprehensive overview of XNNPACK's core APIs and runtime system, which together enable the creation, management, and execution of neural network operations. These components serve as the foundation for defining computational graphs and efficiently executing them on various hardware platforms.

## Overview

XNNPACK's core API and runtime system form the central architecture that integrates all the library's functionality. The system provides:

- A public API for library initialization, operation creation, and execution
- A subgraph system for defining computational graphs
- A runtime engine for memory management and execution
- Workspace management and caching mechanisms
- Thread pool integration for parallel execution

```mermaid
graph TD
    subgraph "API Layer"
        INIT["xnn_initialize()"]
        CREATE["Create APIs<br>xnn_create_*"]
        SUBGRAPH["Subgraph APIs<br>xnn_create_subgraph()"]
        RUNTIME["Runtime APIs<br>xnn_create_runtime()"]
        RUN["Run APIs<br>xnn_run_*()"]
        
        INIT --> CREATE
        CREATE --> SUBGRAPH
        SUBGRAPH --> RUNTIME
        RUNTIME --> RUN
    end
    
    subgraph "Core Components"
        HW["Hardware Config"]
        OPERATOR["Operators"]
        MEMORY["Memory<br>Management"]
        PARAMS["Parameters"]
        THREAD["Thread Pool"]
        
        HW <--> OPERATOR
        OPERATOR <--> MEMORY
        OPERATOR <--> PARAMS
        OPERATOR <--> THREAD
    end
    
    INIT --> HW
    CREATE --> OPERATOR
    RUNTIME --> MEMORY
    RUN --> OPERATOR
    RUN --> THREAD
```

Sources: [include/xnnpack.h:1-225](), [src/init.c:1-85](), [src/runtime.c:1-200]()

## Library Initialization

Before using any functionality, XNNPACK must be initialized through `xnn_initialize()`. This function performs crucial setup operations:

1. Detects the host hardware capabilities
2. Sets up memory management through a custom or default allocator
3. Initializes global parameters

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XNNAPI as "XNNPACK API"
    participant HWConfig as "Hardware Config"
    participant Params as "Global Parameters"
    
    App->>XNNAPI: xnn_initialize(allocator)
    XNNAPI->>HWConfig: xnn_init_hardware_config()
    HWConfig-->>XNNAPI: hardware_config
    
    alt hardware not supported
        XNNAPI-->>App: xnn_status_unsupported_hardware
    else hardware supported
        XNNAPI->>Params: Set allocator (custom or default)
        XNNAPI->>Params: Set init_flags
        XNNAPI-->>App: xnn_status_success
    end
```

The initialization code in `src/init.c` shows this process:

```c
enum xnn_status xnn_initialize(const struct xnn_allocator* allocator) {
  const struct xnn_hardware_config* hardware_config = xnn_init_hardware_config();
  if (hardware_config == NULL) {
    xnn_log_error("XNNPACK initialization failed: hardware not supported");
    return xnn_status_unsupported_hardware;
  }

  if (allocator == NULL) {
    allocator = &xnn_default_allocator;
  }
  // Set up allocator and other parameters
  // ...
  
  return xnn_status_success;
}
```

Sources: [src/init.c:47-80](), [include/xnnpack.h:186-207](), [src/xnnpack/params.h:1-32]()

## Subgraph Definition

The subgraph system provides a representation of computational graphs using Values (tensors) and Nodes (operations).

### Subgraph Creation

A subgraph is created using `xnn_create_subgraph()`. This function allocates memory for the subgraph structure and initializes it:

```mermaid
classDiagram
    class xnn_subgraph {
        uint32_t external_value_ids
        struct xnn_value* values
        size_t num_values
        struct xnn_node* nodes
        size_t num_nodes
    }
    
    class xnn_value {
        uint32_t id
        enum xnn_datatype datatype
        struct xnn_shape shape
        size_t size
        enum xnn_allocation_type allocation_type
        uint32_t flags
        void* data
        uint32_t producer
        uint32_t first_consumer
        uint32_t num_consumers
    }
    
    class xnn_node {
        enum xnn_node_type type
        uint32_t id
        uint32_t inputs[XNN_MAX_INPUTS]
        uint32_t num_inputs
        uint32_t outputs[XNN_MAX_OUTPUTS]
        uint32_t num_outputs
        union params
    }
    
    xnn_subgraph "1" --> "*" xnn_value : contains
    xnn_subgraph "1" --> "*" xnn_node : contains
```

### Value Definition

Values in a subgraph represent tensors with specific properties:

- **Data type**: The type of elements (e.g., fp32, fp16, quantized int8)
- **Shape**: Dimensions of the tensor
- **Allocation type**: How memory is allocated (external, workspace, static)
- **Flags**: Marking values as inputs, outputs, or persistent

Values are added to a subgraph using functions like `xnn_define_tensor_value()` or `xnn_define_quantized_tensor_value()`.

### Node Definition

Nodes represent operations to be performed on Values. Each node type (e.g., convolution, fully connected, elementwise) has specific parameters. Nodes are added to the subgraph through operator-specific functions like `xnn_define_convolution_2d()` or `xnn_define_fully_connected()`.

Sources: [src/subgraph.c:107-148](), [src/xnnpack/subgraph.h:60-220](), [src/subgraph/fully-connected.c:1-50]()

## Runtime System

The runtime system converts a defined subgraph into an executable form, managing memory allocation and execution.

### Runtime Creation

A runtime is created from a subgraph using `xnn_create_runtime()` or its variants. This process involves:

1. Converting the subgraph representation to an optimized form
2. Planning memory allocation for workspace tensors
3. Setting up operator execution

```mermaid
graph TD
    subgraph "Runtime Creation"
        SG["Subgraph"] --> PLAN["Memory Planning"]
        PLAN --> OPT["Graph Optimization"]
        OPT --> ALLOC["Memory Allocation"]
        ALLOC --> SETUP["Operator Setup"]
    end
    
    subgraph "Runtime Execution"
        INPUTS["Set External Inputs"] --> EXEC["Execute Operations"]
        EXEC --> OUTPUTS["Get External Outputs"]
    end
    
    SETUP --> INPUTS
```

### Memory Planning

The memory planner analyzes the subgraph to determine:
- Which tensors can share memory
- The optimal order of execution to minimize memory usage
- Size requirements for workspace allocation

### Runtime Execution

Once a runtime is created, it can be executed with `xnn_run_runtime()`. This function:

1. Configures thread pool usage
2. Sets up execution context
3. Invokes operators in the correct sequence
4. Manages intermediate tensor data

Sources: [src/runtime.c:185-217](), [src/runtime.c:350-400](), [src/runtime.c:1167-1200]()

## Memory Management

XNNPACK provides several mechanisms for memory management to optimize performance.

### Workspace

The workspace system allocates a single block of memory used for intermediate tensors and operator temporary storage:

```c
enum xnn_status xnn_create_workspace(xnn_workspace_t* workspace_out) {
  struct xnn_workspace* workspace = NULL;
  workspace = xnn_allocate_zero_memory(sizeof(struct xnn_workspace));
  if (workspace == NULL) {
    xnn_log_error("failed to allocate memory for workspace descriptor");
    return xnn_status_out_of_memory;
  }
  workspace->ref_count = 1;
  *workspace_out = workspace;
  return xnn_status_success;
}
```

A workspace can be shared between multiple runtimes to reduce memory usage.

### Weights Cache

The weights cache mechanism provides memory for storing packed weights. This allows:
- Sharing weights between multiple operators
- Avoiding redundant weight packing operations
- Optimizing memory access patterns for specific hardware

```mermaid
graph TD
    subgraph "Memory Management"
        ALLOC["Allocator"]
        
        subgraph "Workspace System"
            WS["Workspace"]
            INT["Intermediate Tensors"]
            TEMP["Temporary Storage"]
            
            WS --> INT
            WS --> TEMP
        end
        
        subgraph "Cache System"
            WCACHE["Weights Cache"]
            PACKED["Packed Weights"]
            
            WCACHE --> PACKED
        end
        
        ALLOC --> WS
        ALLOC --> WCACHE
    end
```

Sources: [src/runtime.c:92-123](), [src/runtime.c:125-183](), [src/xnnpack/cache.h:1-50]()

## Operator Lifecycle

XNNPACK operators follow a defined lifecycle with distinct phases.

### Creation

Operators are created using type-specific functions like `xnn_create_convolution2d_nhwc_*()`. This sets up:
- Operation parameters (kernel size, stride, etc.)
- Data type and quantization parameters
- Input/output configuration

### Reshape

The reshape phase updates operator dimensions when input sizes change. This is particularly important for operations that need to adapt to different batch sizes or feature map dimensions.

### Setup

The setup phase connects an operator to specific input/output tensors, ensuring:
- Memory alignment
- Proper indirection buffer setup
- Thread workload distribution

### Run

The run phase performs the actual computation. It:
1. Selects the appropriate micro-kernel based on hardware capabilities
2. Divides work among available threads
3. Executes the computation with optimized assembly

```mermaid
stateDiagram-v2
    [*] --> Created: xnn_create_*()
    Created --> Reshaped: xnn_reshape_*()
    Reshaped --> Setup: xnn_setup_*()
    Setup --> Running: xnn_run_*()
    Running --> Setup: Change inputs/outputs
    Running --> Reshaped: Change dimensions
    Running --> [*]: xnn_delete_*()
    Setup --> [*]: xnn_delete_*()
    Reshaped --> [*]: xnn_delete_*()
    Created --> [*]: xnn_delete_*()
```

Sources: [src/operator-run.c:1-100](), [src/xnnpack/operator.h:1-120](), [src/operators/unary-elementwise-nc.c:1-60]()

## Parallelization Strategy

XNNPACK uses a sophisticated parallelization system to distribute computation across available threads.

### Parallelization Types

The system supports various parallelization patterns defined in `xnn_parallelization_type`:

```c
enum xnn_parallelization_type {
  xnn_parallelization_type_invalid = 0,
  xnn_parallelization_type_1d,
  xnn_parallelization_type_1d_with_thread,
  xnn_parallelization_type_1d_tile_1d,
  xnn_parallelization_type_1d_tile_1d_dynamic,
  xnn_parallelization_type_2d,
  xnn_parallelization_type_2d_with_thread,
  xnn_parallelization_type_2d_tile_1d,
  xnn_parallelization_type_2d_tile_2d,
  // More types...
};
```

Each type corresponds to a different way of dividing work across dimensions of the computation.

### Compute Parameters

The `compute_parameters` structure encapsulates the parallelization strategy:

```c
struct compute_parameters {
  enum xnn_parallelization_type type;
  union {
    pthreadpool_task_1d_t task_1d;
    pthreadpool_task_1d_with_thread_t task_1d_with_thread;
    pthreadpool_task_1d_tile_1d_t task_1d_tile_1d;
    // More task types...
  };
  const void* context;
};
```

This allows operators to select the most efficient parallelization approach based on:
- The operation type
- Input dimensions
- Number of available threads
- Hardware capabilities

Sources: [src/xnnpack/compute.h:20-54](), [src/operator-run.c:200-300]()

## Microkernel System

At the heart of XNNPACK's performance is the microkernel system, which provides highly optimized low-level computation routines.

```mermaid
graph TD
    subgraph "Operator Layer"
        OP["Operator<br>xnn_operator_t"]
        COMP["Compute Function<br>xnn_compute_*"]
        PARAMS["Micro Parameters<br>xnn_*_params"]
    end
    
    subgraph "Microkernel Layer"
        UK["Microkernel<br>xnn_ukernel"]
        CONFIG["Microkernel Config<br>xnn_*_config"]
        FN["Function Pointer<br>xnn_*_ukernel_fn"]
    end
    
    subgraph "Hardware Layer"
        HWCFG["Hardware Config"]
        ISA["ISA Detection"]
        SIMD["SIMD Abstraction"]
    end
    
    OP --> COMP
    COMP --> UK
    OP --> PARAMS
    PARAMS --> UK
    UK --> FN
    CONFIG --> UK
    HWCFG --> CONFIG
    ISA --> HWCFG
    FN --> SIMD
```

### Microkernel Types

XNNPACK defines various microkernel types for different operations:

- GEMM (General Matrix Multiplication)
- IGEMM (Indirect GEMM, used for convolution)
- DWCONV (Depthwise Convolution)
- VUNARY (Vector Unary operations)
- VBINARY (Vector Binary operations)

Each type has specific function signatures and parameters defined in headers like `src/xnnpack/gemm.h` and `src/xnnpack/igemm.h`.

### Hardware Optimization

Microkernels are selected based on hardware capabilities to leverage:
- SIMD instructions (AVX512, NEON, etc.)
- Cache characteristics
- Register usage patterns

This selection happens at runtime based on the hardware detection performed during initialization.

Sources: [src/xnnpack/gemm.h:1-100](), [src/xnnpack/igemm.h:1-100](), [src/xnnpack/microfnptr.h:1-50]()

## Usage Example Flow

To illustrate how these components work together, here's a typical usage flow:

1. **Initialize XNNPACK**:
   ```c
   xnn_initialize(NULL);  // Use default allocator
   ```

2. **Create a subgraph**:
   ```c
   xnn_subgraph_t subgraph;
   xnn_create_subgraph(/* external_value_ids */ 2, /* flags */ 0, &subgraph);
   ```

3. **Define input and output values**:
   ```c
   uint32_t input_id, output_id;
   xnn_define_tensor_value(subgraph, xnn_datatype_fp32, /* dims */ ..., 
                          /* data */ NULL, /* external_id */ 0,
                          XNN_VALUE_FLAG_EXTERNAL_INPUT, &input_id);
   xnn_define_tensor_value(subgraph, xnn_datatype_fp32, /* dims */ ..., 
                          /* data */ NULL, /* external_id */ 1,
                          XNN_VALUE_FLAG_EXTERNAL_OUTPUT, &output_id);
   ```

4. **Define an operation**:
   ```c
   xnn_define_fully_connected(subgraph, /* input_id */ input_id,
                             /* filter_id */ ..., /* bias_id */ ...,
                             /* output_id */ output_id, /* flags */ 0);
   ```

5. **Create a runtime**:
   ```c
   xnn_runtime_t runtime;
   xnn_create_runtime(subgraph, &runtime);
   ```

6. **Execute the runtime**:
   ```c
   xnn_setup_runtime(runtime, /* thread_pool */ NULL);
   xnn_run_runtime(runtime, /* thread_pool */ NULL);
   ```

7. **Clean up**:
   ```c
   xnn_delete_runtime(runtime);
   xnn_delete_subgraph(subgraph);
   xnn_deinitialize();
   ```

Sources: [include/xnnpack.h:185-225](), [include/xnnpack.h:300-350](), [include/xnnpack.h:600-650]()

## Conclusion

XNNPACK's Core APIs and Runtime system provide a powerful foundation for neural network inference. The architecture balances flexibility, performance, and memory efficiency through:

1. A clear API for defining and executing neural network operations
2. A subgraph system for representing computational graphs
3. A runtime system for optimized execution
4. Sophisticated memory management mechanisms
5. Efficient parallelization across available threads
6. Highly optimized microkernels for various platforms

These components work together to enable high-performance neural network inference on a wide range of devices, from mobile phones to high-end servers.

---

# Page: Subgraph Definition and Execution

# Subgraph Definition and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/enums/datatype-strings.c](src/enums/datatype-strings.c)
- [src/memory-planner.c](src/memory-planner.c)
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
- [src/xnnpack/internal.h](src/xnnpack/internal.h)
- [src/xnnpack/memory-planner.h](src/xnnpack/memory-planner.h)
- [src/xnnpack/node-type-defs.h](src/xnnpack/node-type-defs.h)
- [src/xnnpack/subgraph.h](src/xnnpack/subgraph.h)
- [test/indirection.cc](test/indirection.cc)

</details>



This document explains how to define computational graphs in XNNPACK, optimize them, and execute them efficiently. It covers the process from subgraph creation through runtime execution, focusing on the API and internal mechanisms that transform neural network models into optimized execution plans.

For information about memory management, see [Memory Management](#3.2).

## Overview

XNNPACK's subgraph system provides a way to define, optimize, and execute computational graphs for neural network inference. The system follows a multi-phase workflow:

1. **Subgraph Definition** - Create a subgraph and populate it with tensor values and operation nodes
2. **Subgraph Optimization** - Apply optimizations to improve performance
3. **Runtime Creation** - Convert the optimized subgraph to an execution plan
4. **Execution** - Execute the runtime with input data to produce outputs

```mermaid
flowchart LR
    subgraph "Subgraph Definition"
        A1["xnn_create_subgraph"] --> A2["Define tensor values"]
        A2 --> A3["Define operation nodes"]
    end
    
    subgraph "Optimization"
        B1["xnn_subgraph_optimize"] --> B2["Layout optimization"]
        B2 --> B3["In-place operations"]
        B3 --> B4["Memory planning"]
    end
    
    subgraph "Runtime Creation"
        C1["xnn_create_runtime"] --> C2["Create operators"]
        C2 --> C3["Plan memory"]
    end
    
    subgraph "Execution"
        D1["xnn_setup_runtime"] --> D2["xnn_reshape_runtime"]
        D2 --> D3["xnn_run_runtime"]
    end
    
    A3 --> B1
    B4 --> C1
    C3 --> D1
```

Sources:
- [src/subgraph.c](src/subgraph.c)
- [src/runtime.c](src/runtime.c)
- [src/xnnpack/subgraph.h](src/xnnpack/subgraph.h)

## Subgraph Definition

A subgraph is a computational graph consisting of tensor values and operator nodes. Defining a subgraph is the first step in building a neural network inference pipeline.

### Creating a Subgraph

To create a subgraph, use `xnn_create_subgraph`:

```mermaid
classDiagram
    class xnn_subgraph {
        uint32_t external_value_ids
        uint32_t num_values
        struct xnn_value* values
        uint32_t num_nodes
        struct xnn_node* nodes
    }
    
    class xnn_value {
        uint32_t id
        enum xnn_value_type type
        enum xnn_datatype datatype
        struct xnn_shape shape
        size_t size
        enum xnn_allocation_type allocation_type
        uint32_t flags
        void* data
        uint32_t producer
        uint32_t first_consumer
        uint32_t num_consumers
    }
    
    class xnn_node {
        enum xnn_node_type type
        uint32_t id
        union params
        uint32_t inputs[5]
        uint32_t outputs[4]
        uint32_t flags
    }
    
    xnn_subgraph "1" --> "*" xnn_value : contains
    xnn_subgraph "1" --> "*" xnn_node : contains
```

Sources:
- [src/subgraph.c:107-148](src/subgraph.c:107-148)
- [src/xnnpack/subgraph.h:444-457](src/xnnpack/subgraph.h:444-457)

### Defining Tensor Values

Tensors are represented as `xnn_value` structures within the subgraph. There are several functions to define different types of tensors:

- `xnn_define_tensor_value` - For floating-point and integer tensors
- `xnn_define_quantized_tensor_value` - For uniformly quantized tensors
- `xnn_define_channelwise_quantized_tensor_value` - For per-channel quantized tensors
- `xnn_define_dynamically_quantized_tensor_value` - For dynamically quantized tensors

Each tensor has an allocation type indicating how its memory is managed:
- `xnn_allocation_type_external` - Memory provided by the user during execution
- `xnn_allocation_type_static` - Pre-initialized constant data (weights, biases)
- `xnn_allocation_type_workspace` - Temporary memory managed by XNNPACK
- `xnn_allocation_type_persistent` - Memory persists between executions

Sources:
- [src/tensor.c:99-214](src/tensor.c:99-214)
- [src/xnnpack/subgraph.h:89-191](src/xnnpack/subgraph.h:89-191)

### Defining Operation Nodes

Each operation in the subgraph is represented by an `xnn_node` structure. The subgraph system supports a wide range of operations, including:

- Convolution operations (`xnn_define_convolution_2d`, `xnn_define_depthwise_convolution_2d`)
- Pooling operations (`xnn_define_average_pooling_2d`, `xnn_define_max_pooling_2d`)
- Element-wise operations (`xnn_define_add2`, `xnn_define_multiply2`)
- Fully connected operations (`xnn_define_fully_connected`)
- And many more...

Each node has input and output tensors, identified by their value IDs:

```mermaid
flowchart LR
    V1["Input Tensor\nxnn_value"]
    V2["Weight Tensor\nxnn_value"]
    V3["Bias Tensor\nxnn_value"]
    V4["Output Tensor\nxnn_value"]
    
    N1["Convolution Node\nxnn_node"] 
    
    V1 -- "inputs[0]" --> N1
    V2 -- "inputs[1]" --> N1
    V3 -- "inputs[2]" --> N1
    N1 -- "outputs[0]" --> V4
```

Sources:
- [src/subgraph/convolution-2d.c:152-219](src/subgraph/convolution-2d.c:152-219)
- [src/subgraph/fully-connected.c:243-343](src/subgraph/fully-connected.c:243-343)
- [src/xnnpack/subgraph.h:242-378](src/xnnpack/subgraph.h:242-378)

## Subgraph Optimization

Before execution, subgraphs undergo optimization to improve performance and memory usage.

### Consumer and Producer Analysis

The optimization process begins with an analysis that tracks the relationship between tensors and operations:

```c
xnn_subgraph_analyze_consumers_and_producers(subgraph);
```

This analyzes which operation produces each tensor and which operations consume it. This information is crucial for subsequent optimizations.

Sources:
- [src/subgraph.c:269-316](src/subgraph.c:269-316)
- [src/runtime.c:602-605](src/runtime.c:602-605)

### Layout Optimization

XNNPACK can optimize tensor layouts to take advantage of hardware-specific optimizations:

```c
xnn_subgraph_rewrite_for_nchw(subgraph);
```

This transformation identifies parts of the graph that can use NCHW tensor layout (instead of the default NHWC) for better performance on certain platforms and workloads.

Sources:
- [src/subgraph.c:593-743](src/subgraph.c:593-743)

### In-Place Operation Optimization

To reduce memory usage, XNNPACK identifies operations that can work in-place (overwriting their input with the output):

```mermaid
flowchart LR
    subgraph "Before Optimization"
        A1["Input Tensor"] --> Op1["Activation"]
        Op1 --> A2["Temporary Tensor"]
        A2 --> Op2["Next Operation"]
    end
    
    subgraph "After Optimization"
        B1["Input Tensor"] --> Op1B["Activation\n(in-place)"]
        Op1B --> Op2B["Next Operation"]
    end
```

Operations that can be optimized in-place include:
- Unary elementwise operations (ReLU, sigmoid, etc.)
- Binary elementwise operations with broadcasting
- Copy operations
- Reshape operations

Sources:
- [src/runtime.c:386-433](src/runtime.c:386-433)

## Runtime Creation

After optimization, the subgraph is converted into a runtime for execution.

### Creating a Runtime from a Subgraph

The runtime creation process involves:
1. Creating operator objects for each node
2. Planning memory allocation for tensors
3. Setting up execution order

```c
xnn_create_runtime(subgraph, &runtime);
```

Several variants of this function exist:
- `xnn_create_runtime` - Basic runtime creation
- `xnn_create_runtime_v2` - Adds threadpool support
- `xnn_create_runtime_v3` - Adds weights cache support
- `xnn_create_runtime_v4` - Adds workspace customization

Sources:
- [src/runtime.c:185-685](src/runtime.c:185-685)

### Memory Planning

The memory planner allocates workspace memory for internal tensors. It uses a sophisticated algorithm to reuse memory between tensors with non-overlapping lifetimes:

```mermaid
flowchart LR
    subgraph "Tensor Lifecycle Analysis"
        A1["Identify first/last use\nof each tensor"]
        A2["Sort tensors by size"]
        A3["Plan memory offsets"]
    end
    
    subgraph "Memory Allocation"
        B1["Allocate workspace\nbuffer"]
        B2["Assign tensor pointers\nto workspace offsets"]
    end
    
    A1 --> A2 --> A3 --> B1 --> B2
```

The memory planner minimizes the total workspace size by reusing memory between tensors that are not alive simultaneously.

Sources:
- [src/runtime.c:687-738](src/runtime.c:687-738)
- [src/memory-planner.c:1-114](src/memory-planner.c:1-114)
- [src/xnnpack/memory-planner.h:19-39](src/xnnpack/memory-planner.h:19-39)

## Runtime Setup and Execution

Once a runtime is created, it can be set up with input data and executed to produce outputs.

### Setting Up External Values

External tensors (inputs and outputs) need to be connected to actual data memory before execution:

```c
xnn_setup_runtime(runtime, num_external_values, external_values);
```

The `external_values` array provides pointers to the memory buffers for each external tensor.

Sources:
- [src/runtime.c:847-871](src/runtime.c:847-871)
- [src/runtime.c:791-822](src/runtime.c:791-822)

### Reshaping the Runtime

If input dimensions change, the runtime can be reshaped without recreating it:

```c
xnn_reshape_runtime(runtime);
```

This recalculates output dimensions and reallocates buffers if necessary.

Sources:
- [src/runtime.c:740-789](src/runtime.c:740-789)

### Execution Model

The execution process follows these steps:

1. Set up external values (inputs/outputs)
2. Reshape the runtime if dimensions changed
3. Execute all operators in sequence

```mermaid
flowchart TB
    A["Setup External Values"] --> B["Reshape Runtime"]
    B --> C["Execute Operators"]
    
    subgraph "Execute Operators"
        D1["Get input pointers from values"]
        D2["Execute microkernels"]
        D3["Write to output pointers"]
    end
    
    C --> D1 --> D2 --> D3
```

Each operator performs the following steps:
1. Fetch input data pointers from value table
2. Execute the operation using optimized microkernels
3. Write results to output data pointers

Sources:
- [src/runtime.c:823-845](src/runtime.c:823-845)
- [src/runtime.c:824-845](src/runtime.c:824-845)

## Advanced Features

### Workspace Sharing

Multiple runtimes can share the same workspace memory to reduce total memory usage:

```c
xnn_create_workspace(&workspace);
xnn_create_runtime_v4(subgraph1, weights_cache, workspace, threadpool, flags, &runtime1);
xnn_create_runtime_v4(subgraph2, weights_cache, workspace, threadpool, flags, &runtime2);
```

This is useful when running multiple networks sequentially.

Sources:
- [src/runtime.c:92-123](src/runtime.c:92-123)
- [src/runtime.c:522-683](src/runtime.c:522-683)

### Profiling

XNNPACK runtimes can collect performance information when created with the `XNN_FLAG_BASIC_PROFILING` flag:

```c
xnn_create_runtime_v2(subgraph, threadpool, XNN_FLAG_BASIC_PROFILING, &runtime);
```

After execution, profiling information can be retrieved using `xnn_get_runtime_profiling_info`.

Sources:
- [src/runtime.c:675-677](src/runtime.c:675-677)
- [src/runtime.c:893-942](src/runtime.c:893-942)

### Slinky Integration

XNNPACK includes optional integration with the Slinky execution engine, which provides advanced scheduling capabilities:

```mermaid
flowchart LR
    A["xnn_create_runtime_v2(..., XNN_FLAG_SLINKY_ENABLED, ...)"]
    
    subgraph "Normal Execution Path"
        B1["xnn_setup_runtime"]
        B2["xnn_reshape_runtime"]
        B3["Standard Execution"]
    end
    
    subgraph "Slinky Execution Path"
        S1["slinky_init_pipeline"]
        S2["slinky_setup_pipeline"]
        S3["slinky_reshape_pipeline"]
        S4["slinky_invoke_pipeline"]
    end
    
    A --> B1
    A --> S1
    
    B1 --> B2 --> B3
    S1 --> S2 --> S3 --> S4
```

The Slinky engine is enabled via the `XNN_FLAG_SLINKY_ENABLED` flag and provides an alternative execution engine with different performance characteristics.

Sources:
- [src/runtime.c:743-761](src/runtime.c:743-761)
- [src/xnnpack/subgraph.h:38-52](src/xnnpack/subgraph.h:38-52)

## Summary

The XNNPACK subgraph system provides a flexible and efficient way to define, optimize, and execute neural network computation graphs. The system handles memory management, operation scheduling, and hardware-specific optimizations automatically, allowing developers to focus on model architecture rather than implementation details.

Key components of the system include:
1. The subgraph definition API for building computational graphs
2. Optimization passes that improve performance and memory usage
3. The runtime system that efficiently executes the optimized graph
4. Advanced features like workspace sharing and profiling

By separating graph definition from execution, XNNPACK enables both runtime efficiency and development flexibility.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cache.c](src/cache.c)
- [src/enums/datatype-strings.c](src/enums/datatype-strings.c)
- [src/memory-planner.c](src/memory-planner.c)
- [src/memory.c](src/memory.c)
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
- [src/xnnpack/allocator.h](src/xnnpack/allocator.h)
- [src/xnnpack/array-helpers.h](src/xnnpack/array-helpers.h)
- [src/xnnpack/cache.h](src/xnnpack/cache.h)
- [src/xnnpack/common.h](src/xnnpack/common.h)
- [src/xnnpack/internal.h](src/xnnpack/internal.h)
- [src/xnnpack/memory-planner.h](src/xnnpack/memory-planner.h)
- [src/xnnpack/memory.h](src/xnnpack/memory.h)
- [src/xnnpack/node-type-defs.h](src/xnnpack/node-type-defs.h)
- [src/xnnpack/subgraph.h](src/xnnpack/subgraph.h)
- [test/indirection.cc](test/indirection.cc)
- [test/replicable_random_device.h](test/replicable_random_device.h)
- [test/weights-cache.cc](test/weights-cache.cc)

</details>



This page documents the memory management system in XNNPACK, which is responsible for efficient allocation, deallocation, and optimization of memory resources across the neural network operations. This includes both temporary buffers for computation and storage for weights and other persistent data.

For information on the runtime execution system that uses this memory management, see [Core APIs and Runtime](#3). For details on the weights caching system specifically, see [Weights Cache](#7.1).

## Memory Allocation Types

XNNPACK defines four primary types of memory allocation to handle different use cases across the library:

| Allocation Type | Description | When Used | Memory Owner |
|-----------------|-------------|-----------|--------------|
| `static` | Static data that doesn't change during execution | Weights, biases, and other constant values | User provides, runtime references |
| `external` | Data provided by the user that may change | Input and output tensors | User manages |
| `workspace` | Temporary memory used during computation | Intermediate tensors, operator buffers | Runtime allocates and manages |
| `persistent` | Memory that persists between runs | Reusable intermediate tensors | Runtime allocates, persists until runtime deletion |

The allocation type is determined during the creation of values in the subgraph and influences how the memory is managed during execution:

```mermaid
flowchart LR
    subgraph "Tensor Creation"
        ValueCreation["xnn_define_tensor_value()"]
    end
    
    subgraph "Allocation Type Determination"
        CheckData["Has data pointer?"]
        CheckExternal["Is external input/output?"]
        CheckPersistent["Has persistent flag?"]
        
        SetStatic["xnn_allocation_type_static"]
        SetExternal["xnn_allocation_type_external"]
        SetPersistent["xnn_allocation_type_persistent"]
        SetWorkspace["xnn_allocation_type_workspace"]
    end
    
    ValueCreation --> CheckData
    CheckData -->|"Yes"| SetStatic
    CheckData -->|"No"| CheckExternal
    CheckExternal -->|"Yes"| SetExternal
    CheckExternal -->|"No"| CheckPersistent
    CheckPersistent -->|"Yes"| SetPersistent
    CheckPersistent -->|"No"| SetWorkspace
```

Sources: [src/tensor.c:25-36](). [src/xnnpack/subgraph.h:194-224](). [src/runtime.c:92-108]().

## Memory Allocators

The memory allocation system provides different allocation functions tailored to various needs within XNNPACK. All allocations go through the allocator functions, allowing customization of memory management.

### Core Allocation Functions

| Function | Purpose | Alignment |
|----------|---------|-----------|
| `xnn_allocate_memory` | General purpose memory allocation | Platform default |
| `xnn_allocate_zero_memory` | Allocation with zero initialization | Platform default |
| `xnn_reallocate_memory` | Resize existing allocations | Platform default |
| `xnn_release_memory` | Free allocations | - |
| `xnn_allocate_simd_memory` | SIMD-aligned memory allocation | `XNN_ALLOCATION_ALIGNMENT` |
| `xnn_allocate_zero_simd_memory` | SIMD-aligned with zero initialization | `XNN_ALLOCATION_ALIGNMENT` |
| `xnn_release_simd_memory` | Free SIMD-aligned allocations | - |

The alignment value (`XNN_ALLOCATION_ALIGNMENT`) is platform-specific, ranging from 4 bytes on WebAssembly to 128 bytes on Hexagon processors, ensuring optimal memory access patterns for each architecture.

### Platform-Specific Memory Allocation

XNNPACK implements platform-specific memory allocation through a unified interface:

```mermaid
flowchart TD
    Allocate["allocate_buffer(size)"] --> CheckPlatform{"Platform?"}
    
    CheckPlatform -->|"Windows"| Win["VirtualAlloc()"]
    CheckPlatform -->|"QURT"| QURT["qurt_malloc()"]
    CheckPlatform -->|"No mmap"| NoMMAP["malloc()"]
    CheckPlatform -->|"Others"| MMAP["mmap()"]
    
    Win & QURT & NoMMAP & MMAP --> Return["Return allocated memory"]
    
    Release["release_memory(ptr, size)"] --> CheckPlatformR{"Platform?"}
    
    CheckPlatformR -->|"Windows"| WinR["VirtualFree()"]
    CheckPlatformR -->|"QURT"| QURTR["qurt_free()"]
    CheckPlatformR -->|"No mmap"| NoMMAPR["free()"]
    CheckPlatformR -->|"Others"| MMAPR["munmap()"]
```

Sources: [src/memory.c:82-138](). [src/xnnpack/allocator.h:28-70]().

## Memory Planning

Memory planning is a critical component of XNNPACK that optimizes memory usage by analyzing the tensor lifetimes and enabling memory reuse where possible.

### Memory Planning Process

The memory planner analyzes the computation graph to determine when tensors are created and last used, enabling multiple tensors to share the same memory when their lifetimes don't overlap.

```mermaid
flowchart TD
    subgraph "Memory Planning Process"
        Init["Initialize memory tracker"]
        AddTensors["Add workspace tensors to tracker"]
        AddPersistent["Track persistent memory"]
        AddOps["Add operator workspaces"]
        Optimize["Optimize in-place operations"]
        Plan["Plan memory allocation"]
        Initialize["Initialize workspace values"]
    end
    
    Create["xnn_plan_memory()"] --> Init
    Init --> AddTensors
    AddTensors --> AddPersistent
    AddPersistent --> AddOps
    AddOps --> Optimize
    Optimize --> Plan
    Plan --> Initialize
```

Sources: [src/runtime.c:687-738](). [src/memory-planner.c]().

### In-Place Operation Optimization

A key optimization is identifying operations that can work "in-place" - reusing the input tensor's memory for output:

```mermaid
flowchart LR
    subgraph "In-Place Operation Detection"
        Check["input_memory_can_be_reused()"]
        CheckWS["Both in workspace?"]
        CheckCons["Input has single consumer?"]
        CheckSize["Output fits in input?"]
    end
    
    subgraph "Operations Eligible for In-Place"
        Unary["Unary elementwise"]
        Binary["Binary elementwise"]
        Copy["Copy"]
        Softmax["Softmax"]
        Reshape["Static reshape"]
    end
    
    CheckOp["Check operation type"] --> Unary & Binary & Copy & Softmax & Reshape
    Unary & Binary & Copy & Softmax & Reshape --> Check
    
    Check --> CheckWS
    CheckWS -->|"Yes"| CheckCons
    CheckWS -->|"No"| NotReusable["Cannot reuse"]
    CheckCons -->|"Yes"| CheckSize
    CheckCons -->|"No"| NotReusable
    CheckSize -->|"Yes"| Reusable["Mark for reuse"]
    CheckSize -->|"No"| NotReusable
```

Sources: [src/runtime.c:366-377](). [src/runtime.c:386-433]().

## Workspace Management

The workspace is a memory buffer managed by the runtime to hold temporary data needed during execution, including intermediate tensors and operator work buffers.

### Workspace Structure and Lifecycle

```mermaid
classDiagram
    class xnn_workspace {
        void* data
        size_t size
        struct xnn_runtime* first_user
        size_t ref_count
        size_t persistent_size
    }
    
    class xnn_runtime {
        struct xnn_workspace* workspace
        struct xnn_runtime* next_workspace_user
    }
    
    xnn_workspace "1" -- "*" xnn_runtime : used by
    xnn_runtime --> xnn_runtime : next_workspace_user
```

Workspaces can be shared between multiple runtimes for memory efficiency. The workspace includes:
- `data`: The actual memory buffer
- `size`: Current size of the buffer
- `ref_count`: Number of runtimes using this workspace
- `persistent_size`: Size of the persistent section at the start of the buffer
- `first_user`: Linked list of runtimes using this workspace

Sources: [src/xnnpack/subgraph.h:575-582](). [src/runtime.c:92-123]().

### Workspace Memory Layout

The workspace buffer is divided into persistent and temporary sections:

```mermaid
flowchart LR
    subgraph "Workspace Memory"
        direction LR
        Persistent["Persistent Memory\n(Never overwritten)"] --- Workspace["Temporary Workspace\n(Reused across operations)"]
    end
```

The persistent section stores tensors that need to be retained across multiple runs, while the workspace section is allocated using the memory planner to maximize reuse.

Sources: [src/runtime.c:219-359](). [src/memory-planner.c]().

## Weights Cache

The weights cache provides a mechanism to store processed weights and avoid redundant transformation operations. For details on the weights cache implementation, see [Weights Cache](#7.1).

```mermaid
classDiagram
    class xnn_weights_cache_provider {
        void* context
        size_t (*look_up)(void*, const struct xnn_weights_cache_look_up_key*)
        void* (*reserve_space)(void*, size_t)
        size_t (*look_up_or_insert)(void*, const struct xnn_weights_cache_look_up_key*, void*, size_t)
        bool (*is_finalized)(void*)
        void* (*offset_to_addr)(void*, size_t)
        enum xnn_status (*delete_cache)(void*)
    }
    
    class xnn_internal_weights_cache {
        struct xnn_mutex mutex
        struct xnn_cache cache
    }
    
    class xnn_weights_buffer {
        void* start
        size_t size
        size_t capacity
    }
    
    xnn_weights_cache_provider --> xnn_internal_weights_cache : context
    xnn_internal_weights_cache --> xnn_weights_buffer : cache.weights
```

Sources: [src/cache.c](). [src/runtime.c:125-183]().

## Runtime Memory Management

The runtime combines all the memory management components to efficiently allocate and use memory during neural network execution.

### Memory Planning and Reallocation

```mermaid
flowchart TD
    subgraph "Runtime Memory Management"
        direction TB
        Plan["xnn_plan_memory()"]
        Reshape["xnn_reshape_runtime()"]
        Setup["xnn_setup_runtime()"]
        
        Plan --> Allocate["Allocate workspace if needed"]
        Allocate --> InitValues["Initialize workspace values"]
        
        Reshape --> CheckRealloc{"Reallocation\nrequired?"}
        CheckRealloc -->|"Yes"| Plan
        CheckRealloc -->|"No"| Continue["Continue execution"]
        
        Setup --> SetExternal["Set external values"]
        SetExternal --> Reshape
    end
```

When a runtime is reshaped (due to input size changes) or set up, it may require memory reallocation. The system checks if the current workspace is sufficient and only reallocates when necessary.

Sources: [src/runtime.c:687-789](). [src/runtime.c:846-870]().

### Memory Allocation Optimization

The runtime employs several optimization techniques to minimize memory usage:

1. **In-place operations**: Reusing input memory for output when possible
2. **Tensor memory sharing**: Sharing memory between tensors with non-overlapping lifetimes
3. **Workspace sharing**: Allowing multiple runtimes to share a workspace
4. **Lazy allocation**: Only allocating memory when needed

Sources: [src/runtime.c:386-433](). [src/runtime.c:659-674]().

## Low-Level Memory Implementation

The low-level memory implementation handles the actual allocation and management of memory buffers, with platform-specific optimizations.

### Memory Buffer Management

```mermaid
flowchart TD
    subgraph "Memory Buffer Operations"
        Allocate["xnn_allocate_weights_memory()"]
        Release["xnn_release_weights_memory()"]
        Reserve["xnn_reserve_weights_memory()"]
        
        Allocate --> AllocBuf["allocate_buffer()"]
        Release --> RelMem["release_memory()"]
        Reserve --> CheckSize{"Sufficient\nspace?"}
        
        CheckSize -->|"Yes"| UseExisting["Use existing buffer"]
        CheckSize -->|"No"| ResizeBuf["resize_buffer()"]
    end
```

The resize operation varies by platform:
- On Linux: Uses `mremap()` for efficient resizing
- On other platforms: Allocates new memory, copies data, and releases old memory

Sources: [src/memory.c:268-301](). [src/memory.c:144-172]().

### Memory Permissions

For platforms that support it, XNNPACK can set memory permissions to improve security and performance:

| Permission | Purpose | Implementation |
|------------|---------|----------------|
| `read_only` | Prevent accidental writes to constant data | `PAGE_READONLY` / `PROT_READ` |
| `read_execute` | Allow execution of generated code | `PAGE_EXECUTE_READ` / `PROT_READ | PROT_EXEC` |

Sources: [src/memory.c:227-266]().

## Memory Management Integration with Operator System

The memory management system integrates closely with the operator system, ensuring efficient memory usage during neural network execution.

```mermaid
flowchart TB
    subgraph "Memory Management"
        Allocators["Memory Allocators"]
        Workspace["Workspace Management"]
        WeightsCache["Weights Cache"]
        Planning["Memory Planning"]
    end
    
    subgraph "Operator System"
        Create["Operator Creation"]
        Reshape["Operator Reshape"]
        Setup["Operator Setup"]
        Execute["Operator Execution"]
    end
    
    Create --> WeightsCache
    Reshape --> Planning
    Setup --> Workspace
    Execute --> Workspace
    
    Planning --> Allocators
    WeightsCache --> Allocators
    Workspace --> Allocators
```

During operator creation, processed weights are stored in the weights cache. When operators are reshaped, the memory planner determines if reallocation is needed. During setup and execution, operators access their data and workspaces through the workspace management system.

Sources: [src/runtime.c:219-359](). [src/runtime.c:824-845]().

---

# Page: Operator System

# Operator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [bench/f16-dwconv.cc](bench/f16-dwconv.cc)
- [bench/f32-dwconv.cc](bench/f32-dwconv.cc)
- [bench/qs8-dwconv.cc](bench/qs8-dwconv.cc)
- [bench/qs8-gemm.cc](bench/qs8-gemm.cc)
- [bench/qu8-gemm.cc](bench/qu8-gemm.cc)
- [include/xnnpack.h](include/xnnpack.h)
- [scripts/generate-f32-dwconv.sh](scripts/generate-f32-dwconv.sh)
- [scripts/generate-f32-qs8-vcvt.sh](scripts/generate-f32-qs8-vcvt.sh)
- [scripts/generate-qs8-gemm.sh](scripts/generate-qs8-gemm.sh)
- [scripts/generate-qs8-igemm.sh](scripts/generate-qs8-igemm.sh)
- [src/enums/operator-type.c](src/enums/operator-type.c)
- [src/init.c](src/init.c)
- [src/microparams-init.c](src/microparams-init.c)
- [src/operator-run.c](src/operator-run.c)
- [src/operator-utils.c](src/operator-utils.c)
- [src/operators/convolution-nchw.c](src/operators/convolution-nchw.c)
- [src/operators/convolution-nhwc.c](src/operators/convolution-nhwc.c)
- [src/operators/deconvolution-nhwc.c](src/operators/deconvolution-nhwc.c)
- [src/operators/fully-connected-nc.c](src/operators/fully-connected-nc.c)
- [src/operators/unary-elementwise-nc.c](src/operators/unary-elementwise-nc.c)
- [src/reference/packing.cc](src/reference/packing.cc)
- [src/xnnpack/compute.h](src/xnnpack/compute.h)
- [src/xnnpack/config.h](src/xnnpack/config.h)
- [src/xnnpack/gemm.h](src/xnnpack/gemm.h)
- [src/xnnpack/igemm.h](src/xnnpack/igemm.h)
- [src/xnnpack/microfnptr.h](src/xnnpack/microfnptr.h)
- [src/xnnpack/microparams-init.h](src/xnnpack/microparams-init.h)
- [src/xnnpack/microparams.h](src/xnnpack/microparams.h)
- [src/xnnpack/operator-type.h](src/xnnpack/operator-type.h)
- [src/xnnpack/operator-utils.h](src/xnnpack/operator-utils.h)
- [src/xnnpack/operator.h](src/xnnpack/operator.h)
- [src/xnnpack/pack.h](src/xnnpack/pack.h)
- [src/xnnpack/params.h](src/xnnpack/params.h)
- [src/xnnpack/vcvt.h](src/xnnpack/vcvt.h)
- [test/dwconv-microkernel-tester.cc](test/dwconv-microkernel-tester.cc)
- [test/dwconv-microkernel-tester.h](test/dwconv-microkernel-tester.h)
- [test/f32-qs8-vcvt.cc](test/f32-qs8-vcvt.cc)
- [test/f32-qu8-vcvt.cc](test/f32-qu8-vcvt.cc)
- [test/packing.cc](test/packing.cc)
- [test/qu8-gemm-minmax-rndnu.cc](test/qu8-gemm-minmax-rndnu.cc)
- [test/qu8-gemm-minmax-rndnu.yaml](test/qu8-gemm-minmax-rndnu.yaml)
- [test/qu8-igemm-minmax-rndnu.cc](test/qu8-igemm-minmax-rndnu.cc)
- [test/qu8-igemm-minmax-rndnu.yaml](test/qu8-igemm-minmax-rndnu.yaml)

</details>



This page provides an overview of the XNNPACK Operator System, which is the foundation for executing neural network operations. The Operator System enables efficient inference by managing the lifecycle of computational operators, integrating optimized microkernels, and handling memory resources. For information about specific operator implementations like convolutions or matrix multiplication, see [GEMM Operations](#4.1), [Convolution Operations](#4.2), and other related pages.

## System Overview

The Operator System in XNNPACK provides a unified framework for creating, configuring, and executing neural network operations. It bridges the gap between high-level neural network operations and low-level, hardware-specific optimized implementations.

```mermaid
flowchart TD
    subgraph "API Layer"
        API["XNNPACK API<br>xnn_create_*, xnn_setup_*, xnn_run_*"]
    end
    
    subgraph "Operator System"
        OP["Operator Structure<br>xnn_operator"]
        
        subgraph "Operator Types"
            CONV["Convolution<br>Standard/Depthwise"]
            FC["Fully Connected"]
            POOL["Pooling<br>Max/Avg/ArgMax"]
            ELEM["Element-wise<br>Unary/Binary"]
            OTHER["Other Specialized<br>Operators"]
        end
        
        MEM["Memory Management<br>Weight Packing & Caching"]
        PAR["Parallelization<br>Strategies"]
    end
    
    subgraph "Microkernel Layer"
        UK["Microkernel Dispatch"]
        UKTYPES["Microkernel Types<br>GEMM/IGEMM/DWCONV/etc."]
    end
    
    subgraph "Hardware Layer"
        HW["Hardware-specific<br>Implementations"]
        SIMD["SIMD Optimizations"]
    end
    
    API --> OP
    OP --> CONV & FC & POOL & ELEM & OTHER
    CONV & FC & POOL & ELEM & OTHER --> MEM
    CONV & FC & POOL & ELEM & OTHER --> PAR
    CONV & FC & POOL & ELEM & OTHER --> UK
    UK --> UKTYPES
    UKTYPES --> HW
    HW --> SIMD
```

Sources: [src/xnnpack/operator.h:33-382](), [src/xnnpack/microfnptr.h:18-22](), [include/xnnpack.h:184-207](), [src/operator-run.c:31-77]()

## Operator Structure and Lifecycle

The fundamental entity in the Operator System is the `xnn_operator_t`, which encapsulates all the state and logic needed to execute a specific neural network operation.

### Operator Structure

The `struct xnn_operator` contains:

- Configuration parameters (dimensions, strides, padding, etc.)
- Input and output pointers
- Packed weights and workspace memory
- Microkernel function pointers
- Execution state and context

```mermaid
classDiagram
    class xnn_operator {
        +enum xnn_operator_type type
        +struct xnn_ukernel ukernel
        +size_t batch_size
        +uint32_t groups
        +size_t group_channels
        +void* input
        +void* output
        +void* weights
        +struct compute_parameters compute[XNN_MAX_COMPUTE_INVOCATIONS]
        +union context
        +xnn_weights_cache_t weights_cache
        +enum xnn_run_state state
    }
    
    class xnn_ukernel {
        +enum xnn_microkernel_type type
        +enum xnn_microkernel_type subtype
        +union~various microkernel structs~
    }
    
    xnn_operator "1" --> "1" xnn_ukernel
```

Sources: [src/xnnpack/operator.h:135-381](), [src/xnnpack/microfnptr.h:18-22]()

### Operator Lifecycle

Operators in XNNPACK follow a consistent lifecycle pattern from creation to execution:

```mermaid
stateDiagram-v2
    [*] --> Invalid: Create
    Invalid --> NeedsSetup: Reshape
    Invalid --> Ready: Create & Setup
    NeedsSetup --> Ready: Setup
    Ready --> Ready: Run
    Ready --> Skip: No-op optimizations
    Ready --> [*]: Delete
    Skip --> [*]: Delete
    NeedsSetup --> [*]: Delete
    Invalid --> [*]: Delete
    
    note right of Invalid
        xnn_run_state_invalid
        Initial state after creation
    end note
    
    note right of NeedsSetup
        xnn_run_state_needs_setup
        After reshape, needs setup
    end note
    
    note right of Ready
        xnn_run_state_ready
        Ready for execution
    end note
    
    note right of Skip
        xnn_run_state_skip
        Operator can be skipped
    end note
```

The lifecycle is managed through state transitions:

1. **Creation** (`xnn_create_*`): Validates parameters and initializes the operator structure
2. **Reshape** (optional): Changes dimensions without changing weights
3. **Setup** (`xnn_setup_*`): Prepares for execution with specific input/output pointers
4. **Execution** (`xnn_run_*`): Runs the operator, potentially using multiple threads
5. **Deletion** (`xnn_delete_*`): Frees resources associated with the operator

Sources: [src/xnnpack/operator.h:119-133](), [include/xnnpack.h:184-207](), [src/operators/convolution-nhwc.c:38-122](), [src/operators/fully-connected-nc.c:38-100]()

## Microkernel Integration

The Operator System leverages specialized microkernels for efficient computation on various hardware platforms.

### Microkernel Types and Selection

XNNPACK includes specialized microkernels for different operation types:

| Microkernel Type | Purpose | Examples |
|-----------------|---------|----------|
| GEMM | General Matrix Multiplication | Fully Connected, Batched MatMul |
| IGEMM | Indirect GEMM | Standard Convolution |
| DWCONV | Depthwise Convolution | Depthwise Conv, Grouped Conv |
| VUNARY | Vector Unary Operations | ReLU, Sigmoid, Tanh |
| VBINARY | Vector Binary Operations | Add, Multiply, Subtract |
| VMULCADDC | Vector Multiply-Accumulate | 1x1 Convolution optimization |

The system selects the appropriate microkernel based on:
- Operation type and parameters
- Hardware capabilities
- Data type (FP32, FP16, INT8, etc.)

```mermaid
flowchart TD
    OP["Operator Creation"] --> CONFIG["Compute Configuration"]
    CONFIG --> SELECT["Microkernel Selection"]
    
    subgraph "Selection Factors"
        OPTYPE["Operation Type"]
        HWCAP["Hardware Capabilities"]
        DTYPE["Data Type"]
        DIMS["Input/Output Dimensions"]
    end
    
    SELECT --> |Considers| OPTYPE
    SELECT --> |Considers| HWCAP
    SELECT --> |Considers| DTYPE
    SELECT --> |Considers| DIMS
    
    SELECT --> UK["Selected Microkernel<br>Implementation"]
    UK --> EXEC["Execution"]
```

Sources: [src/xnnpack/operator.h:99-117](), [src/operators/convolution-nhwc.c:47-66](), [src/xnnpack/microkernel-type.h]()

## Memory Management and Optimization

The Operator System implements several memory optimizations to enhance performance.

### Weight Packing

Neural network weights are transformed ("packed") into memory layouts optimized for specific microkernels:

```mermaid
flowchart LR
    subgraph "Original Weights"
        RAW["Raw Weights<br>NCHW/NHWC/etc."]
    end
    
    subgraph "Packing Process"
        PACK["Packing Functions<br>xnn_pack_*"]
        BLOCK["Blocking for<br>Cache Efficiency"]
        ALIGN["Memory Alignment"]
        TRANS["Layout Transformation"]
    end
    
    subgraph "Packed Weights"
        PACKED["Optimized Memory Layout<br>Ready for Microkernels"]
    end
    
    RAW --> PACK
    PACK --> BLOCK
    BLOCK --> ALIGN
    ALIGN --> TRANS
    TRANS --> PACKED
```

Weight packing performs several optimizations:
- Reordering elements for efficient memory access patterns
- Blocking to optimize cache utilization
- Pre-computing values where applicable
- Embedding quantization parameters if needed

Sources: [src/xnnpack/pack.h:33-62](), [src/operators/convolution-nhwc.c:154-221](), [src/operators/fully-connected-nc.c:38-100]()

### Weights Cache

To avoid redundant weight packing across operators or operator runs, XNNPACK implements a weights cache:

```mermaid
flowchart TD
    CREATE["Operator Creation"] --> NEED{"Need to<br>Pack Weights?"}
    NEED -->|Yes| CACHE{"In Cache?"}
    NEED -->|No| DONE["Done"]
    
    CACHE -->|Yes| GETREF["Get Reference<br>from Cache"]
    CACHE -->|No| ALLOC["Allocate Memory"]
    
    ALLOC --> PACK["Pack Weights"]
    PACK --> STORE["Store in Cache"]
    STORE --> DONE
    GETREF --> DONE
```

The cache system uses a key-based lookup to identify previously packed weights, significantly reducing memory usage and initialization time for applications with weight sharing.

Sources: [src/xnnpack/cache.h](), [src/operators/convolution-nhwc.c:201-221](), [src/operators/fully-connected-nc.c:284-288]()

## Parallelization Strategies

The Operator System provides flexible parallelization through integration with pthreadpool.

### Compute Contexts and Parallelization Types

Operators define compute functions and parallelization strategies based on their needs:

```mermaid
flowchart TD
    OP["Operator"] --> COMP["Compute Parameters"]
    
    COMP --> TYPE["Parallelization Type"]
    COMP --> TASK["Task Function"]
    COMP --> RANGE["Range Parameters"]
    COMP --> TILE["Tiling Parameters"]
    
    subgraph "Parallelization Types"
        P1D["1D<br>Simple Range"]
        P2D["2D<br>Height x Width"]
        P3D["3D<br>Batch x Height x Width"]
        PTILE["Tiled<br>Block Processing"]
    end
    
    TYPE --> P1D & P2D & P3D & PTILE
    
    TASK & TYPE & RANGE & TILE --> EXEC["Execution with<br>pthreadpool"]
```

XNNPACK supports various parallelization patterns:
- 1D: Simple range parallelization
- 2D: Parallelization across two dimensions (e.g., height and width)
- 3D: Parallelization across three dimensions (e.g., batch, height, width)
- Tiled: Block-based processing for improved cache locality

Sources: [src/xnnpack/compute.h:20-101](), [src/operator-run.c:31-128](), [src/operators/convolution-nhwc.c:1000-1060]()

## Supported Operators

The XNNPACK Operator System implements a wide range of neural network operations:

| Category | Operators | Implementation Files |
|----------|-----------|---------------------|
| Convolution | Standard, Depthwise, Grouped, Deconvolution | convolution-nhwc.c, convolution-nchw.c, deconvolution-nhwc.c |
| Pooling | Max Pooling, Average Pooling, ArgMax Pooling | max-pooling-nhwc.c, average-pooling-nhwc.c |
| Matrix Multiplication | Fully Connected, Batch MatMul | fully-connected-nc.c, batch-matrix-multiply-nc.c |
| Element-wise | Unary (ReLU, Sigmoid, etc.), Binary (Add, Mul, etc.) | unary-elementwise-nc.c, binary-elementwise-nd.c |
| Tensor Manipulation | Transpose, Reshape, Resize | transpose-nd.c, resize-bilinear-nhwc.c |
| Specialized | Softmax, Reduce, Constant-pad | softmax-nc.c, reduce-nd.c, constant-pad-nd.c |

Each operator follows the standard creation-setup-execution pattern while implementing operation-specific logic and optimizations.

Sources: [CMakeLists.txt:470-492](), [BUILD.bazel:48-52](), [src/operators/]()

## Integration with Hardware Configuration

The Operator System adapts to available hardware capabilities through the hardware configuration system:

```mermaid
flowchart TD
    INIT["XNNPACK Initialization"] --> HWDETECT["Hardware Detection"]
    HWDETECT --> HWCFG["Hardware Configuration"]
    
    subgraph "Hardware-specific Features"
        SIMD["SIMD Extensions<br>NEON, AVX, etc."]
        INSTR["Special Instructions<br>FMA, BF16, etc."]
        CACHE["Cache Characteristics"]
    end
    
    HWCFG --> SIMD & INSTR & CACHE
    
    HWCFG --> OPMICRO["Operator Microkernel<br>Selection"]
    OPMICRO --> EXECUTE["Optimized Execution"]
```

During initialization, XNNPACK:
1. Detects available CPU features
2. Initializes hardware configuration
3. Prepares microkernel dispatch tables
4. Selects the appropriate implementation for each operation

This allows a single binary to run optimally across various hardware platforms.

Sources: [src/init.c:47-84](), [src/xnnpack/hardware-config.h](), [src/operators/convolution-nhwc.c:47-66]()

## Summary

The XNNPACK Operator System provides a comprehensive framework for neural network inference by:

- Abstracting operation implementations behind a consistent API
- Integrating highly optimized, architecture-specific microkernels
- Managing memory efficiently through packing and caching
- Implementing flexible parallelization strategies
- Adapting to hardware capabilities at runtime

This architecture enables high-performance inference across a wide range of platforms, from mobile devices to desktops, while maintaining a clean and consistent programming interface.

Sources: [include/xnnpack.h:184-207](), [src/xnnpack/operator.h:33-382](), [src/operator-run.c:31-77]()

---

# Page: Matrix Multiplication (GEMM)

# Matrix Multiplication (GEMM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/BUILD.bazel](bench/BUILD.bazel)
- [bench/f32-gemm-minmax.cc](bench/f32-gemm-minmax.cc)
- [bench/f32-gemm.cc](bench/f32-gemm.cc)
- [bench/f32-igemm.cc](bench/f32-igemm.cc)
- [cmake/gen/hvx_microkernels.cmake](cmake/gen/hvx_microkernels.cmake)
- [cmake/gen/scalar_microkernels.cmake](cmake/gen/scalar_microkernels.cmake)
- [gen/hvx_microkernels.bzl](gen/hvx_microkernels.bzl)
- [gen/scalar_microkernels.bzl](gen/scalar_microkernels.bzl)
- [scripts/generate-f32-gemm.sh](scripts/generate-f32-gemm.sh)
- [scripts/generate-f32-igemm.sh](scripts/generate-f32-igemm.sh)
- [scripts/generate-tests.sh](scripts/generate-tests.sh)
- [src/configs/gemm-config.c](src/configs/gemm-config.c)
- [src/configs/unary-elementwise-config.c](src/configs/unary-elementwise-config.c)
- [src/f32-rsum/gen/f32-rsum-hvx-u128-acc2.c](src/f32-rsum/gen/f32-rsum-hvx-u128-acc2.c)
- [src/f32-rsum/gen/f32-rsum-hvx-u128-acc4.c](src/f32-rsum/gen/f32-rsum-hvx-u128-acc4.c)
- [src/f32-rsum/gen/f32-rsum-hvx-u256-acc4.c](src/f32-rsum/gen/f32-rsum-hvx-u256-acc4.c)
- [src/f32-rsum/gen/f32-rsum-hvx-u32.c](src/f32-rsum/gen/f32-rsum-hvx-u32.c)
- [src/f32-rsum/gen/f32-rsum-hvx-u64-acc2.c](src/f32-rsum/gen/f32-rsum-hvx-u64-acc2.c)
- [src/f32-rsum/gen/f32-rsum-hvx-u96-acc3.c](src/f32-rsum/gen/f32-rsum-hvx-u96-acc3.c)
- [src/f32-rsum/hvx.c.in](src/f32-rsum/hvx.c.in)
- [src/qs8-gemm/c4-hvx.c.in](src/qs8-gemm/c4-hvx.c.in)
- [src/qs8-igemm/c4-hvx.c.in](src/qs8-igemm/c4-hvx.c.in)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-1x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-1x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-4x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-4x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-8x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-8x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-1x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-1x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-4x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-4x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-8x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-8x32c4-minmax-fp32-hvx.c)
- [test/BUILD.bazel](test/BUILD.bazel)
- [test/f32-gemm-minmax-2.cc](test/f32-gemm-minmax-2.cc)
- [test/f32-gemm-minmax.cc](test/f32-gemm-minmax.cc)
- [test/f32-gemm-minmax.yaml](test/f32-gemm-minmax.yaml)
- [test/f32-igemm-minmax-2.cc](test/f32-igemm-minmax-2.cc)
- [test/f32-igemm-minmax.cc](test/f32-igemm-minmax.cc)
- [test/f32-igemm-minmax.yaml](test/f32-igemm-minmax.yaml)
- [test/gemm-microkernel-tester.cc](test/gemm-microkernel-tester.cc)
- [test/gemm-microkernel-tester.h](test/gemm-microkernel-tester.h)
- [tools/generate-gemm-test.py](tools/generate-gemm-test.py)

</details>



This page documents the matrix multiplication (GEMM) implementation in XNNPACK, covering both the API and internal architecture of these critical operations. GEMM operations form the computational foundation for many neural network layers, particularly fully-connected layers. For convolution operations implemented via GEMM, see [Convolution Operations](#4.2).

## Overview

XNNPACK implements General Matrix Multiplication (GEMM) as a highly optimized operation that computes:

```
C = minmax(α × A × B + β × C₀, min, max)
```

Where:
- A is an M×K matrix
- B is a K×N matrix
- C is an M×N matrix
- α and β are scalar multipliers
- minmax applies elementwise minimum and maximum clipping to the result

GEMM operations in XNNPACK are optimized for both performance and portability across a wide range of hardware architectures, with specialized implementations for different data types, quantization schemes, and hardware features.

Sources: [src/configs/gemm-config.c:1-115]()

## Architecture

### GEMM Configuration System

XNNPACK dynamically selects the most efficient GEMM implementation based on the hardware capabilities and input parameters. This selection happens through the GEMM configuration system.

```mermaid
flowchart TD
    subgraph "GEMM Configuration Selection"
        init["xnn_init_*_gemm_config()"] --> detect["Hardware Detection"]
        detect --> select["Select Microkernel"]
        select --> params["Initialize Parameters"]
    end
    
    subgraph "GEMM Execution"
        params --> pack["Pack Weights"]
        pack --> execute["Execute GEMM Microkernel"]
    end
    
    execute --> output["Output"]
```

The configuration for each GEMM variant is stored in `struct xnn_gemm_config` objects, which contain function pointers to the appropriate micro-kernels, initialization functions, and packing functions for the current hardware.

Sources: [src/configs/gemm-config.c:32-60](), [src/configs/gemm-config.c:367-467]()

### Key Parameters in GEMM Micro-kernels

Every GEMM micro-kernel is characterized by several critical parameters that define its execution pattern:

- **MR**: Number of rows processed per micro-kernel call
- **NR**: Number of columns processed per micro-kernel call
- **KR**: Number of elements processed at once along the K dimension
- **SR**: Stride along the K dimension for packing

These parameters affect both performance and memory layout requirements.

```mermaid
flowchart TD
    subgraph "GEMM Parameters"
        mr["MR (Rows)"] --> block["Microkernel\nProcessing Block"]
        nr["NR (Columns)"] --> block
        kr["KR (K block size)"] --> block
        sr["SR (K stride)"] --> block
    end
    
    subgraph "Matrix Dimensions"
        M["M (Total Rows)"] --> tiling
        N["N (Total Columns)"] --> tiling
        K["K (Inner Dimension)"] --> tiling
        tiling["Tiling Strategy"] --> loops["Nested Loops"]
    end
    
    block --> loops
    loops --> exec["Execution"]
```

Sources: [test/gemm-microkernel-tester.h:32-71](), [src/configs/gemm-config.c:104-247]()

## Implementation Varieties

XNNPACK supports multiple variants of GEMM operations for different data types and quantization schemes:

| GEMM Variant | Description | Primary Use Case |
|--------------|-------------|------------------|
| f32_gemm     | 32-bit floating point | High-precision inference |
| f16_gemm     | 16-bit floating point | Memory-efficient inference |
| bf16_f32_gemm | BFloat16 input with F32 accumulation | Training-friendly inference |
| qs8_qc8w_gemm | 8-bit signed integer with 8-bit weights | Quantized inference |
| qu8_gemm | 8-bit unsigned integer | Legacy quantized inference |
| qd8_f32_gemm | 8-bit data, F32 output | Mixed-precision inference |

Each variant has specialized micro-kernels optimized for different architectures.

Sources: [bench/f32-gemm.cc:36-108](), [src/configs/gemm-config.c:32-60]()

## Execution Flow

A typical GEMM operation in XNNPACK follows this execution flow:

```mermaid
sequenceDiagram
    participant User
    participant API as XNNPACK API
    participant Config as GEMM Config
    participant Pack as Weight Packing
    participant MKernel as GEMM Microkernel
    
    User->>API: Call xnn_create_gemm_op
    API->>Config: Initialize GEMM parameters
    API->>Pack: Pack weights (B matrix)
    User->>API: Call xnn_setup_gemm_op
    User->>API: Call xnn_run_op
    API->>MKernel: Execute microkernel in tiled fashion
    MKernel->>User: Return result in C matrix
```

The critical optimization is that weights (B matrix) are packed once during initialization but can be used multiple times during inference, amortizing the packing cost.

Sources: [bench/f32-gemm.cc:62-97](), [bench/f32-igemm.cc:138-164]()

## Micro-kernel Selection Logic

XNNPACK selects the most efficient GEMM micro-kernel based on the available hardware features. The selection happens in the initialization functions like `init_f32_gemm_config()`.

```mermaid
flowchart TD
    start["Initialize GEMM Config"] --> arch{"Detect Architecture"}
    
    arch -->|"ARM"| arm["ARM-specific Logic"]
    arch -->|"x86"| x86["x86-specific Logic"]
    arch -->|"WASM"| wasm["WebAssembly Logic"]
    arch -->|"Other"| generic["Generic Implementation"]
    
    arm --> cores{"Multiple Cores?"}
    cores -->|"Yes"| bigLittle["Big/Little Core Detection"]
    cores -->|"No"| singleMK["Single Microkernel"]
    
    bigLittle --> specMK["Specialized Microkernels\nper Core Type"]
    
    x86 --> avx{"AVX Support?"}
    avx -->|"AVX512"| avx512["AVX512 Microkernels"]
    avx -->|"AVX2"| avx2["AVX2 Microkernels"]
    avx -->|"AVX"| avx1["AVX Microkernels"]
    avx -->|"SSE"| sse["SSE Microkernels"]
    
    specMK & singleMK & avx512 & avx2 & avx1 & sse & generic --> config["Populate Config Structure"]
```

This selection logic ensures optimal performance across a wide range of hardware.

Sources: [src/configs/gemm-config.c:367-467](), [src/configs/gemm-config.c:584-627]()

## Micro-kernel Implementation

GEMM micro-kernels are the core computational units in XNNPACK's matrix multiplication implementation. They're designed to process small tiles of the input matrices efficiently.

### Micro-kernel Structure

The general structure of a GEMM micro-kernel:

```mermaid
flowchart TD
    subgraph "GEMM Microkernel"
        init["Initialize Accumulators"] --> loopK["Loop over K dimension"]
        loopK --> loopM["Loop over M (rows)"]
        loopM --> loopN["Loop over N (columns)"]
        loopN --> acc["Accumulate A[m,k] * B[k,n]"]
        acc --> endN["End N loop"]
        endN --> endM["End M loop"]
        endM --> endK["End K loop"]
        endK --> post["Post-processing\n(bias addition, activation)"]
        post --> store["Store Results to C"]
    end
```

Each micro-kernel is specialized for specific MR and NR values, allowing for efficient register usage and SIMD optimization.

Sources: [test/gemm-microkernel-tester.cc:123-296](), [test/gemm-microkernel-tester.cc:298-468]()

## Optimizations

XNNPACK employs several key optimizations in its GEMM implementation:

### Weight Packing

Weight matrices are packed to optimize memory access patterns:

```mermaid
flowchart TD
    orig["Original B Matrix\n(K × N layout)"] --> pack["Packing Function"]
    pack --> packed["Packed B Matrix\n(Optimized layout)"]
    
    subgraph "Packing Benefits"
        direction LR
        benefit1["Contiguous Memory Access"]
        benefit2["Reduced Cache Misses"]
        benefit3["SIMD-friendly Layout"]
    end
    
    packed --> benefit1
    packed --> benefit2
    packed --> benefit3
```

The packing transforms the weight matrix from row-major or column-major format into a specialized layout that maximizes performance for a specific micro-kernel.

Sources: [src/configs/gemm-config.c:103-106](), [bench/f32-gemm.cc:62-72]()

### SIMD Vectorization

GEMM micro-kernels leverage SIMD instructions for maximum performance:

- ARM uses NEON, SVE, or SME depending on the architecture
- x86 uses SSE, AVX, AVX2, or AVX512 based on CPU capabilities
- WebAssembly uses WASM SIMD when available

The micro-kernels are carefully tuned to maximize SIMD register utilization.

Sources: [src/configs/gemm-config.c:231-245](), [src/configs/gemm-config.c:584-627]()

### Multi-threading

While individual GEMM micro-kernels operate on small tiles, the overall GEMM operation can be parallelized across multiple cores by partitioning the M dimension (rows of output).

For big.LITTLE architectures, XNNPACK provides specialized micro-kernels for each core type to maximize performance.

Sources: [src/configs/gemm-config.c:441-476]()

## Testing and Benchmarking

XNNPACK includes comprehensive testing and benchmarking for GEMM operations:

1. **Unit Tests**: Verify correctness across different micro-kernels, data types, and sizes
2. **Benchmarks**: Measure performance for various matrix sizes and configurations

The testing infrastructure ensures numerical accuracy while the benchmarking system helps identify optimal configurations.

Sources: [test/f32-gemm-minmax.yaml:1-11](), [bench/f32-gemm.cc:1-45](), [bench/f32-gemm.cc:36-108]()

## Integration with Neural Network Operations

GEMM operations form the computational foundation for several neural network operations:

```mermaid
flowchart LR
    gemm["GEMM"] --> fc["Fully Connected Layers"]
    gemm --> conv["Convolutions\n(via im2col)"]
    
    gemm --> rnn["RNN/LSTM\nCells"]
    
    subgraph "Performance-Critical NN Operations"
        fc
        conv
        rnn
    end
```

This makes the performance of GEMM operations critical to overall neural network inference speed.

Sources: [bench/f32-gemm.cc:1-45](), [test/f32-igemm-minmax.yaml:1-20]()

## GEMM vs. IGEMM

XNNPACK implements both direct GEMM and indirect GEMM (IGEMM) operations:

| Operation | Purpose | Key Difference |
|-----------|---------|----------------|
| GEMM | Direct matrix multiplication | Operates directly on input matrices |
| IGEMM | Indirect matrix multiplication | Uses indirection buffer for input, optimized for convolutions |

IGEMM is particularly useful for convolution operations as it allows efficient handling of input patches without explicitly materializing the im2col buffer.

Sources: [src/xnnpack/igemm.h](), [test/f32-igemm-minmax.cc:1-15]()

---

# Page: Convolution Operations

# Convolution Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/f16-dwconv.cc](bench/f16-dwconv.cc)
- [bench/f32-dwconv.cc](bench/f32-dwconv.cc)
- [bench/f32-dwconv2d-chw.cc](bench/f32-dwconv2d-chw.cc)
- [bench/qs8-dwconv.cc](bench/qs8-dwconv.cc)
- [scripts/generate-f32-dwconv.sh](scripts/generate-f32-dwconv.sh)
- [scripts/generate-f32-dwconv2d-chw.sh](scripts/generate-f32-dwconv2d-chw.sh)
- [scripts/generate-qs8-dwconv.sh](scripts/generate-qs8-dwconv.sh)
- [src/operator-utils.c](src/operator-utils.c)
- [src/operators/convolution-nchw.c](src/operators/convolution-nchw.c)
- [src/operators/convolution-nhwc.c](src/operators/convolution-nhwc.c)
- [src/operators/deconvolution-nhwc.c](src/operators/deconvolution-nhwc.c)
- [src/operators/fully-connected-nc.c](src/operators/fully-connected-nc.c)
- [src/reference/packing.cc](src/reference/packing.cc)
- [src/xnnpack/dwconv.h](src/xnnpack/dwconv.h)
- [src/xnnpack/operator-utils.h](src/xnnpack/operator-utils.h)
- [src/xnnpack/pack.h](src/xnnpack/pack.h)
- [test/dwconv-microkernel-tester.cc](test/dwconv-microkernel-tester.cc)
- [test/dwconv-microkernel-tester.h](test/dwconv-microkernel-tester.h)
- [test/f32-dwconv2d-chw.cc](test/f32-dwconv2d-chw.cc)
- [test/f32-dwconv2d-chw.yaml](test/f32-dwconv2d-chw.yaml)
- [test/packing.cc](test/packing.cc)
- [tools/generate-dwconv2d-chw-test.py](tools/generate-dwconv2d-chw-test.py)

</details>



This document describes the convolution operation implementations in XNNPACK, including standard convolution, depthwise convolution, and transposed convolution (deconvolution). For information about matrix multiplication operations that power certain convolution implementations, see [Matrix Multiplication (GEMM)](#4.1).

## Overview of Convolution Operations

Convolution operations are fundamental building blocks in neural networks, especially for computer vision tasks. XNNPACK implements several variants of convolution with different memory layouts, algorithms, and optimization techniques to achieve high performance across various hardware platforms.

```mermaid
flowchart TD
    A["Input"] --> B["Convolution Operator"]
    K["Weights/Kernel"] --> W["Weight Packing"]
    W --> B
    B --> C["Output"]
    
    B --- P1["Execution Paths"]
    P1 --- P2["VMULCADDC\n(1x1 convolution)"]
    P1 --- P3["DWCONV\n(depthwise convolution)"]
    P1 --- P4["IGEMM\n(general convolution)"]
```

Sources: [src/operators/convolution-nhwc.c:410-679]()

## Supported Convolution Types

### Standard Convolution

Standard convolution applies a set of learned filters across all input channels to produce output channels. In XNNPACK, standard convolution is typically implemented using an implicit im2col operation followed by GEMM (General Matrix Multiplication).

### Depthwise Convolution

Depthwise convolution applies a separate filter to each input channel, resulting in significant computational savings. XNNPACK provides highly optimized kernels for common depthwise convolution patterns (e.g., 3×3, 5×5 kernels).

### Grouped Convolution

Grouped convolution is a generalization where input and output channels are divided into groups, with connections only within each group. It includes both standard convolution (groups=1) and depthwise convolution (groups=input_channels) as special cases.

### Deconvolution (Transposed Convolution)

Deconvolution, or transposed convolution, performs upsampling operations and is commonly used in generative models and semantic segmentation networks.

```mermaid
flowchart TD
    A["Convolution Types"] --> B1["Standard Convolution"]
    A --> B2["Depthwise Convolution"]
    A --> B3["Grouped Convolution"]
    A --> B4["Deconvolution"]
    
    B1 --> C1["IGEMM Path"]
    B2 --> C2["DWCONV Path"]
    B3 --> C3["IGEMM Path\n(Multiple Groups)"]
    B4 --> C4["Specialized Kernels"]
    
    subgraph "Memory Layouts"
    D1["NHWC\n(channels last)"]
    D2["NCHW\n(channels first)"]
    end
    
    C1 & C2 & C3 & C4 --> D1
    C1 & C2 --> D2
```

Sources: [src/operators/convolution-nhwc.c](), [src/operators/convolution-nchw.c](), [src/operators/deconvolution-nhwc.c]()

## Internal Implementation

### Execution Paths

The convolution operator implementation selects from several execution paths based on the convolution parameters:

1. **VMULCADDC Path** - Used for 1×1 convolutions (pointwise convolutions)
2. **DWCONV Path** - Specialized for depthwise convolutions
3. **IGEMM Path** - General matrix multiplication for standard convolutions

```mermaid
flowchart LR
    A["create_convolution2d_nhwc"] --> B["Select Execution Path"]
    B --> C1["create_vmulcaddc_path\n(1×1 convolution)"]
    B --> C2["create_dwconv_path\n(depthwise convolution)"]
    B --> C3["create_igemm\n(general convolution)"]
    
    C1 & C2 & C3 --> D["Configure Operator"]
    D --> E["Set Parameters"]
    E --> F["Ready for Execution"]
```

Sources: [src/operators/convolution-nhwc.c:68-122](), [src/operators/convolution-nhwc.c:124-238](), [src/operators/convolution-nhwc.c:240-408]()

### Weight Packing

Convolution operators use weight packing to optimize memory access patterns during execution. Weights are rearranged into formats that align with the execution strategy of specific microkernels.

```mermaid
flowchart TD
    A["Original Weights"] --> B["Weight Packing"]
    
    B --> C1["xnn_pack_conv_kgo_w\n(kernel-groups-output)"]
    B --> C2["xnn_pack_conv_goki_w\n(groups-output-kernel-input)"]
    B --> C3["xnn_pack_dwconv_ghw_w\n(groups-height-width)"]
    B --> C4["xnn_pack_dwconv_hwg_w\n(height-width-groups)"]
    
    C1 & C2 & C3 & C4 --> D["Packed Weights"]
    
    E["Weights Cache"] --> F["Check Cache"]
    F -->|"Cache Hit"| G["Use Cached Weights"]
    F -->|"Cache Miss"| B
    
    D --> H["Store in Cache"]
    H --> G
    G --> I["Execute Convolution"]
```

Sources: [src/xnnpack/pack.h](), [src/operators/convolution-nhwc.c:240-408]()

### Memory Requirements and Allocation

The convolution operator allocates several buffers:

1. **Packed Weights** - Rearranged weights optimized for specific microkernel access patterns
2. **Zero Buffer** - Buffer for zero padding
3. **Indirection Buffer** - For indirect addressing of input elements (allocated during setup)

The memory requirements depend on the convolution parameters, such as kernel size, input/output channels, and execution path.

| Buffer Type | Size Determination | Purpose |
|-------------|-------------------|---------|
| Packed Weights | Based on kernel size, channels, microkernel tiles | Optimized weight layout for computation |
| Zero Buffer | Based on channel stride | Used for input padding |
| Indirection | Based on output dimensions | Indirect addressing for input access |

Sources: [src/operators/convolution-nhwc.c:632-645](), [src/operator-utils.c:24-43]()

## Key Data Structures

### Convolution Operator Structure

The convolution operator structure contains the parameters and state for executing convolution operations:

```mermaid
classDiagram
    class xnn_operator {
        +kernel_height
        +kernel_width
        +stride_height
        +stride_width
        +dilation_height
        +dilation_width
        +groups
        +group_input_channels
        +group_output_channels
        +packed_weights
        +zero_buffer
        +padding_top/right/bottom/left
        +ukernel
    }
    
    class xnn_ukernel {
        +type (igemm/dwconv/vmulcaddc)
        +function pointers
        +tile parameters (mr, nr, kr, sr)
    }
    
    xnn_operator "1" --> "1" xnn_ukernel
```

Sources: [src/operators/convolution-nhwc.c:647-669]()

### Microkernel Selection

XNNPACK selects the appropriate microkernel based on:

1. **Hardware Architecture** - ARM NEON, x86 AVX, WebAssembly SIMD, etc.
2. **Data Type** - f32, f16, qs8, etc.
3. **Convolution Type** - Standard, depthwise, etc.
4. **Kernel Size** - 3×3, 5×5, etc. for depthwise convolution

```mermaid
flowchart TD
    A["Microkernel Selection"] --> B["Data Type"]
    A --> C["Architecture"]
    A --> D["Convolution Type"]
    A --> E["Kernel Size"]
    
    B & C & D & E --> F["Selected Microkernel"]
    
    F --> G1["igemm Microkernels"]
    F --> G2["dwconv Microkernels"]
    F --> G3["vmulcaddc Microkernels"]
```

Sources: [src/operators/convolution-nhwc.c:569-576](), [src/xnnpack/dwconv.h]()

## Convolution Execution Flow

The execution of a convolution operation follows these steps:

1. **Operator Creation** - Allocate and initialize the operator structure
2. **Weight Packing** - Pack weights into an optimized layout
3. **Setup** - Allocate indirection buffer and prepare for execution
4. **Execution** - Run the convolution using the appropriate microkernel
5. **Cleanup** - Free resources when the operator is no longer needed

```mermaid
flowchart LR
    A["xnn_create_convolution2d_nhwc"] --> B["create_convolution2d_nhwc"]
    B --> C["Pack Weights"]
    C --> D["Wait for xnn_setup_convolution2d_nhwc"] 
    D --> E["Allocate Indirection Buffer"]
    E --> F["Wait for xnn_run_convolution2d_nhwc"]
    F --> G["Execute Convolution"]
    G --> H["xnn_delete_operator"]
```

Sources: [src/operators/convolution-nhwc.c:410-679]()

## Optimizations

### Weight Caching

XNNPACK can cache packed weights to avoid repacking between inference runs. This is particularly beneficial for models that are run repeatedly with different inputs.

```c
if (use_weights_cache(convolution_op)) {
  struct xnn_weights_cache_look_up_key cache_key;
  cache_key.seed = /* ... */;
  cache_key.kernel = kernel;
  cache_key.bias = bias;
  convolution_op->packed_weights.offset = xnn_look_up_or_insert_weights_cache(
      convolution_op->weights_cache, &cache_key, weights_ptr, aligned_total_weights_size);
}
```

Sources: [src/operators/convolution-nhwc.c:395-401](), [src/operator-utils.c:24-43]()

### Indirection

XNNPACK uses indirect addressing to simplify the implementation of convolution microkernels. Instead of complex indexing calculations, indirection buffers store pointers to input elements.

### Zero Padding

For convolutions with padding, XNNPACK allocates and initializes a zero buffer, which is used during execution to handle out-of-bounds accesses.

```c
if (any_padding || tf_same_padding) {
  convolution_op->zero_size = zero_size;
  convolution_op->zero_buffer = xnn_allocate_simd_memory(zero_size);
  if (convolution_op->zero_buffer == NULL) {
    xnn_log_error(
      "failed to allocate %zu bytes for %s operator zero padding",
      zero_size, xnn_operator_type_to_string(operator_type));
    goto error;
  }
  memset(convolution_op->zero_buffer, input_padding_byte, zero_size);
}
```

Sources: [src/operators/convolution-nhwc.c:633-645]()

## Integration with XNNPACK

Convolution operations are integrated with other XNNPACK components:

1. **API Layer** - Public API in `include/xnnpack.h`
2. **Operator System** - Convolution is one of many operator types
3. **Subgraph System** - Convolution nodes can be part of computation graphs
4. **Runtime System** - Handles memory planning and execution

```mermaid
flowchart TD
    A["API Layer"] --> B["Operator System"]
    B --> C["Convolution Operations"]
    
    C --> D1["create_convolution2d_nhwc"]
    C --> D2["create_convolution2d_nchw"]
    C --> D3["create_deconvolution2d_nhwc"]
    
    D1 & D2 & D3 --> E["Weight Packing"]
    E --> F["Microkernel Execution"]
    
    G["Subgraph System"] --> H["Convolution Node"]
    H --> D1
    
    I["Runtime System"] --> J["Execute Operator"]
    J --> F
```

Sources: [src/operators/convolution-nhwc.c](), [src/operators/convolution-nchw.c](), [src/operators/deconvolution-nhwc.c]()

## Advanced Features

### Different Data Types

XNNPACK supports convolution operations with various data types:

- **FP32** - 32-bit floating-point
- **FP16** - 16-bit floating-point 
- **QS8** - 8-bit signed quantized
- **QU8** - 8-bit unsigned quantized

### Dynamic Quantization

Some convolution implementations support dynamic quantization, where quantization parameters are determined at runtime.

### TensorFlow SAME Padding

XNNPACK supports TensorFlow's "SAME" padding scheme, which automatically calculates padding to ensure the output size is the same as input size divided by stride.

```c
if ((flags & XNN_FLAG_TENSORFLOW_SAME_PADDING) != 0) {
  if (any_padding) {
    xnn_log_error(
      "failed to create %s operator with %" PRIu32 "+%" PRIu32 "x%" PRIu32 "+%" PRIu32" padding: "
      "TensorFlow SAME padding can't be combined with explicit padding specification",
      xnn_operator_type_to_string(operator_type),
      input_padding_top, input_padding_left, input_padding_bottom, input_padding_right);
    goto error;
  }
}
```

Sources: [src/operators/convolution-nhwc.c:543-552]()

## Summary

Convolution operations in XNNPACK provide a flexible and optimized implementation for neural network inference. The system supports:

1. Different convolution types (standard, depthwise, grouped, deconvolution)
2. Multiple memory layouts (NHWC, NCHW)
3. Various execution paths optimized for different scenarios
4. Weight packing and caching for performance
5. Architecture-specific optimizations

Understanding the convolution implementation is essential for optimizing neural network inference using XNNPACK, as convolution operations often dominate the computational cost in vision-based neural networks.

Sources: [src/operators/convolution-nhwc.c](), [src/operators/convolution-nchw.c](), [src/operators/deconvolution-nhwc.c](), [src/xnnpack/pack.h](), [src/xnnpack/dwconv.h]()

---

# Page: Pooling and Tensor Manipulation

# Pooling and Tensor Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/gen/rvv_microkernels.cmake](cmake/gen/rvv_microkernels.cmake)
- [gen/rvv_microkernels.bzl](gen/rvv_microkernels.bzl)
- [src/configs/argmaxpool-config.c](src/configs/argmaxpool-config.c)
- [src/configs/reduce-config.c](src/configs/reduce-config.c)
- [src/f32-argmaxpool/f32-argmaxpool-9p8x-neon-c4.c](src/f32-argmaxpool/f32-argmaxpool-9p8x-neon-c4.c)
- [src/f32-argmaxpool/f32-argmaxpool-9p8x-rvv-u1v.c](src/f32-argmaxpool/f32-argmaxpool-9p8x-rvv-u1v.c)
- [src/f32-argmaxpool/f32-argmaxpool-9p8x-scalar-c1.c](src/f32-argmaxpool/f32-argmaxpool-9p8x-scalar-c1.c)
- [src/f32-argmaxpool/f32-argmaxpool-9p8x-sse2-c4.c](src/f32-argmaxpool/f32-argmaxpool-9p8x-sse2-c4.c)
- [src/f32-argmaxpool/f32-argmaxpool-9p8x-wasmsimd-c4.c](src/f32-argmaxpool/f32-argmaxpool-9p8x-wasmsimd-c4.c)
- [src/indirection.c](src/indirection.c)
- [src/operators/argmax-pooling-nhwc.c](src/operators/argmax-pooling-nhwc.c)
- [src/operators/average-pooling-nhwc.c](src/operators/average-pooling-nhwc.c)
- [src/operators/max-pooling-nhwc.c](src/operators/max-pooling-nhwc.c)
- [src/operators/resize-bilinear-nchw.c](src/operators/resize-bilinear-nchw.c)
- [src/operators/resize-bilinear-nhwc.c](src/operators/resize-bilinear-nhwc.c)
- [src/subgraph/static-resize-bilinear-2d.c](src/subgraph/static-resize-bilinear-2d.c)
- [src/subgraph/unpooling-2d.c](src/subgraph/unpooling-2d.c)
- [src/xnnpack/argmaxpool.h](src/xnnpack/argmaxpool.h)
- [src/xnnpack/config-types.h](src/xnnpack/config-types.h)
- [src/xnnpack/indirection.h](src/xnnpack/indirection.h)
- [test/argmaxpool-microkernel-tester.h](test/argmaxpool-microkernel-tester.h)
- [test/f32-argmaxpool.cc](test/f32-argmaxpool.cc)
- [test/f32-argmaxpool.yaml](test/f32-argmaxpool.yaml)
- [tools/generate-argmaxpool-test.py](tools/generate-argmaxpool-test.py)

</details>



This page describes the pooling and tensor manipulation operations in XNNPACK, including average pooling, max pooling, argmax pooling, unpooling, and resize operations. These operations are fundamental to neural network architectures, allowing for spatial downsampling, feature extraction, and tensor reshaping. For convolution operations, see [Convolution Operations](#4.2).

## Overview of Pooling Operations

Pooling operations in XNNPACK reduce spatial dimensions of tensors by applying a specific function (like average or maximum) over sliding windows. All pooling operators share a similar architecture with specialized microkernels for different data types and hardware platforms.

```mermaid
flowchart TD
    subgraph "Pooling API"
        A1["xnn_create_*_pooling2d_nhwc"]
        A2["xnn_reshape_*_pooling2d_nhwc"]
        A3["xnn_setup_*_pooling2d_nhwc"]
    end
    
    subgraph "Implementation"
        B1["Indirection Buffer\nGenerates optimized memory access patterns"]
        B2["Microkernel Selection\nBased on architecture and data type"]
        B3["Execution\nParallelized across batch and height dimensions"]
    end
    
    subgraph "Microkernels"
        C1["Average Pooling\nAverages values in window"]
        C2["Max Pooling\nFinds maximum in window"]
        C3["ArgMax Pooling\nFinds maximum and its index"]
    end
    
    A1 --> B1
    A2 --> B1
    A2 --> B2
    A3 --> B3
    
    B1 --> B3
    B2 --> B3
    B3 --> C1
    B3 --> C2
    B3 --> C3
```

Sources: [src/operators/average-pooling-nhwc.c:40-120](). [src/operators/max-pooling-nhwc.c:40-140](). [src/xnnpack/indirection.h:84-93]().

## Common Pooling Parameters

All pooling operations share a common set of parameters that control their behavior:

| Parameter | Description |
|-----------|-------------|
| `input_padding_{top,right,bottom,left}` | Padding added around input tensor |
| `pooling_height`, `pooling_width` | Dimensions of the pooling window |
| `stride_height`, `stride_width` | Step size between pooling windows |
| `dilation_height`, `dilation_width` | Spacing between kernel elements |
| `channels` | Number of channels in input/output tensors |
| `input_pixel_stride`, `output_pixel_stride` | Channel stride for input/output |
| `output_min`, `output_max` | Value clamping bounds |
| `flags` | Operation flags (e.g., TensorFlow SAME padding) |

Sources: [src/operators/average-pooling-nhwc.c:33-75](). [src/operators/max-pooling-nhwc.c:33-66]().

## Average Pooling

Average pooling computes the mean value over each window of the input tensor. XNNPACK provides two variants of average pooling:

1. **Standard Average Pooling**: Includes padding elements (treated as zeros) in the average calculation
2. **Pixelwise Average Pooling**: Excludes padding elements from the average calculation

```mermaid
flowchart TD
    subgraph "Average Pooling Operation"
        Init["Create operator\nxnn_create_average_pooling2d_nhwc_*"]
        Reshape["Reshape operator\nxnn_reshape_average_pooling2d_nhwc_*"]
        Setup["Setup operation\nxnn_setup_average_pooling2d_nhwc_*"]
        Exec["Execute operation\nxnn_compute_average_pooling"]
        
        Init --> Reshape
        Reshape --> Setup
        Setup --> Exec
    end
    
    subgraph "Implementation Details"
        Indir["Indirection Buffer Setup\nxnn_indirection_init_dwconv2d_compressed"]
        Pixel["Pixelwise Buffer\nStores scaling factors for each output pixel"]
        Param["Parameter Initialization\nPrepares scaling factor: 1/pooling_size"]
        Kernel["Microkernel Execution\nAveraged values with scaling"]
    end
    
    Reshape --> Indir
    Reshape --> Pixel
    Reshape --> Param
    Exec --> Kernel
    Indir --> Kernel
    Pixel --> Kernel
    Param --> Kernel
```

The implementation uses a scaling factor of `1/pooling_size` to efficiently compute averages. For pixelwise average pooling, individual scaling factors are computed for each output pixel based on the number of valid (non-padding) elements.

Sources: [src/operators/average-pooling-nhwc.c:122-198](). [src/operators/average-pooling-nhwc.c:516-557](). [src/operators/average-pooling-nhwc.c:262-514]().

### Pooling Size and Output Dimension Calculation

When using TensorFlow SAME padding mode, output dimensions are calculated as:

```
output_dimension = ceil(input_dimension / stride_dimension)
```

For explicit padding, the formula is:

```
output_dimension = floor((input_dimension + padding_left + padding_right - kernel_size) / stride) + 1
```

Sources: [src/operators/average-pooling-nhwc.c:33-38](). [src/operators/average-pooling-nhwc.c:358-385]().

## Max Pooling

Max pooling computes the maximum value over each window of the input tensor. Unlike average pooling, there's no distinction between standard and pixelwise variants since the maximum calculation isn't affected by padding (padding values are set to negative infinity or zero depending on data type).

```mermaid
flowchart TD
    subgraph "Max Pooling API"
        A1["xnn_create_max_pooling2d_nhwc_*\n(f16, f32, s8, u8)"]
        A2["xnn_reshape_max_pooling2d_nhwc_*"]
        A3["xnn_setup_max_pooling2d_nhwc_*"]
    end
    
    subgraph "Data Flow"
        B1["Input Tensor\n(NHWC layout)"]
        B2["Indirection Buffer\nOptimized pointer access pattern"]
        B3["Microkernel Execution\nFinds maximum in each window"]
        B4["Output Tensor\n(NHWC layout)"]
    end
    
    subgraph "Configuration"
        C1["xnn_maxpool_config\nContains microkernel function pointers"]
        C2["Initialization Functions\ninit.s8, init.u8, init.f32, init.f16"]
    end
    
    A1 --> C1
    A2 --> B1
    A2 --> B2
    A3 --> B3
    B3 --> B4
    
    C1 --> C2
    C2 --> B3
    B1 --> B2
    B2 --> B3
```

Sources: [src/operators/max-pooling-nhwc.c:142-340](). [src/xnnpack/config-types.h:184-192]().

## ArgMax Pooling

ArgMax pooling is a specialized form of max pooling that not only computes the maximum value but also returns the index of that maximum value within the pooling window. This is useful for operations like max unpooling, where the indices are needed to scatter elements back to their original positions.

```mermaid
flowchart TD
    subgraph "ArgMax Pooling Flow"
        A1["xnn_create_argmax_pooling2d_nhwc_f32"]
        A2["xnn_reshape_argmax_pooling2d_nhwc_f32"]
        A3["xnn_setup_argmax_pooling2d_nhwc_f32"]
        A4["xnn_run_operator"]
    end
    
    subgraph "Implementation Details"
        B1["Initialize indices\nvuint32m1_t fidx_f32v = __riscv_vmv_v_x_u32m1(0)"]
        B2["Process elements in groups of 9\nk -= 9"]
        B3["Compare current max with new elements"]
        B4["Update max value and its index"]
        B5["Output both value and index tensors"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
```

The implementation features a primary tile size (typically 9) and an incremental tile size (typically 8) for processing elements efficiently.

Sources: [src/f32-argmaxpool/f32-argmaxpool-9p8x-rvv-u1v.c:11-81](). [src/operators/argmax-pooling-nhwc.c:35-121]().

## Tensor Resizing Operations

### Bilinear Resize

XNNPACK provides bilinear interpolation for resizing tensors with both NHWC and NCHW layouts. This operation computes new pixel values by linearly interpolating between neighboring pixels in the input tensor.

```mermaid
flowchart TD
    subgraph "Bilinear Resize API"
        A1["xnn_create_resize_bilinear2d_nhwc\nxnn_create_resize_bilinear2d_nchw"]
        A2["xnn_reshape_resize_bilinear2d_*"]
        A3["xnn_setup_resize_bilinear2d_*"]
    end
    
    subgraph "Core Components"
        B1["Indirection Buffer\nStores pointers to interpolation points"]
        B2["Packed Weights\nStores interpolation coefficients"]
        B3["Configuration\nArchitecture-specific implementation"]
    end
    
    subgraph "Interpolation Process"
        C1["Calculate sample points\nf = align_corners ? i/(out-1)*(in-1) : i*in/out"]
        C2["Compute floor and fractional parts"]
        C3["Calculate four corner weights"]
        C4["Bilinear interpolation\nw1*p1 + w2*p2 + w3*p3 + w4*p4"]
    end
    
    A1 --> B3
    A2 --> B1
    A2 --> B2
    A3 --> C1
    
    B1 --> C4
    B2 --> C4
    C1 --> C2
    C2 --> C3
    C3 --> C4
```

Bilinear resize supports two sampling modes:
1. `align_corners`: Samples at evenly distributed positions including the corners
2. `tensorflow_legacy_mode`: Uses TensorFlow's original scaling formula

Sources: [src/operators/resize-bilinear-nhwc.c:44-99](). [src/operators/resize-bilinear-nchw.c:38-103](). [src/indirection.c:430-463]().

## Indirection System for Memory Access Optimization

A key performance feature of XNNPACK's pooling and tensor manipulation operations is the indirection buffer, which optimizes memory access patterns for tensor operations with spatial windows.

```mermaid
flowchart TD
    subgraph "Indirection Buffer System"
        In["Input Tensor\nNHWC layout"]
        IB["Indirection Buffer\nArray of pointers to input elements"]
        Out["Output Tensor\nNHWC layout"]
        
        Init["xnn_indirection_init_*\nInitializes buffer with input element pointers"]
        Comp["Computation Loop\nAccesses input via indirection buffer"]
    end
    
    subgraph "Memory Access Optimization"
        D1["Regular memory access pattern\nSequential reads from indirection buffer"]
        D2["Avoids irregular access patterns\nNo stride/dilation calculations during computation"]
        D3["Zero padding handling\nPoints to zero buffer for out-of-bounds elements"]
        D4["Compressed buffer for repeated patterns\nReduces memory usage for large tensors"]
    end
    
    In --> Init
    Init --> IB
    IB --> Comp
    Comp --> Out
    
    IB --> D1
    IB --> D2
    IB --> D3
    IB --> D4
```

The indirection buffer transforms irregular memory access patterns into regular ones, making tensor operations more cache-friendly and vectorization-friendly. This is especially beneficial for operations with complex access patterns like dilated pooling or bilinear resize.

Sources: [src/xnnpack/indirection.h:23-154](). [src/indirection.c:23-79](). [src/indirection.c:195-294]().

### Compressed Indirection for Efficiency

For large tensors, XNNPACK uses a compressed indirection buffer that exploits the repetitive nature of pooling operations. The buffer is divided into three sections:

1. **Top section**: Full indirection buffer for the top rows (dealing with top padding)
2. **Middle section**: Compressed to a single row (since each row follows a fixed pattern relative to the previous row)
3. **Bottom section**: Full indirection buffer for the bottom rows (dealing with bottom padding)

This compression significantly reduces memory usage for large tensors while maintaining performance.

Sources: [src/indirection.c:195-294](). [src/xnnpack/indirection.h:32-57]().

## Architecture-Specific Optimizations

XNNPACK provides highly optimized implementations of pooling and tensor manipulation operations for different hardware architectures.

```mermaid
flowchart LR
    subgraph "Supported Architectures"
        ARM["ARM NEON\nNEON, SVE, SME"]
        X86["x86\nSSE, AVX, AVX2, AVX512"]
        WASM["WebAssembly\nSIMD, Relaxed SIMD"]
        RISCV["RISC-V\nVector Extension (RVV)"]
        HEX["Hexagon HVX"]
    end
    
    subgraph "Pooling Microkernel Selection"
        Config["xnn_*_config\nMicrokernel function pointers"]
        Init["Hardware detection and initialization"]
        Dispatch["Runtime dispatch based on hardware"]
    end
    
    Init --> |"Detects capabilities"| ARM
    Init --> |"Detects capabilities"| X86
    Init --> |"Detects capabilities"| WASM
    Init --> |"Detects capabilities"| RISCV
    Init --> |"Detects capabilities"| HEX
    
    ARM --> Dispatch
    X86 --> Dispatch
    WASM --> Dispatch
    RISCV --> Dispatch
    HEX --> Dispatch
    
    Dispatch --> Config
```

The microkernel selection is handled through configuration structures like `xnn_avgpool_config`, `xnn_maxpool_config`, and `xnn_argmaxpool_config`. These structures are initialized at runtime based on the detected hardware capabilities, and they contain function pointers to the most optimized microkernel implementations for the current hardware.

Sources: [src/configs/reduce-config.c:79-183](). [cmake/gen/rvv_microkernels.cmake:13-97](). [gen/rvv_microkernels.bzl:8-94]().

## Implementation Examples

### Average Pooling

The average pooling operation performs the following steps:

1. Create operator with desired parameters
2. Reshape operator for specific input dimensions
3. Setup operator with input/output tensors
4. Execute the operation

```
// Create an average pooling operator
status = xnn_create_average_pooling2d_nhwc_f32(
  /* input_padding_top = */ 1,
  /* input_padding_right = */ 1,
  /* input_padding_bottom = */ 1,
  /* input_padding_left = */ 1,
  /* pooling_height = */ 3,
  /* pooling_width = */ 3,
  /* stride_height = */ 2,
  /* stride_width = */ 2,
  /* output_min = */ -std::numeric_limits<float>::infinity(),
  /* output_max = */ std::numeric_limits<float>::infinity(),
  /* flags = */ 0,
  /* average_pooling_op_out = */ &average_pooling_op);
```

Sources: [src/operators/average-pooling-nhwc.c:200-261](). [src/operators/average-pooling-nhwc.c:559-674]().

### ArgMax Pooling Example

ArgMax pooling not only computes the maximum value but also tracks the index of that maximum value:

```
// Create an argmax pooling operator
status = xnn_create_argmax_pooling2d_nhwc_f32(
  /* input_padding_top = */ 0,
  /* input_padding_right = */ 0,
  /* input_padding_bottom = */ 0,
  /* input_padding_left = */ 0,
  /* pooling_height = */ 3,
  /* pooling_width = */ 3,
  /* flags = */ 0,
  /* argmax_pooling_op_out = */ &argmax_pooling_op);
```

Sources: [src/operators/argmax-pooling-nhwc.c:35-121](). [src/f32-argmaxpool/f32-argmaxpool-9p8x-rvv-u1v.c:11-81]().

## Summary

The pooling and tensor manipulation systems in XNNPACK provide highly optimized implementations of essential neural network operations. The key features include:

1. **Multiple pooling types**: Average pooling, max pooling, and argmax pooling
2. **Tensor resizing**: Bilinear interpolation for both NHWC and NCHW layouts
3. **Indirection system**: Memory access optimization through pointer indirection
4. **Architecture-specific optimizations**: Specialized implementations for different hardware platforms
5. **Flexible API**: Support for various tensor layouts, data types, and operation parameters

These systems are implemented with a focus on performance, memory efficiency, and hardware portability, making them suitable for a wide range of neural network applications on mobile and embedded devices.

---

# Page: Elementwise Operations

# Elementwise Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate-build-identifier.py](scripts/generate-build-identifier.py)
- [scripts/generate-f32-vunary.sh](scripts/generate-f32-vunary.sh)
- [src/operators/binary-elementwise-nd.c](src/operators/binary-elementwise-nd.c)
- [src/xnnpack/vunary.h](src/xnnpack/vunary.h)
- [test/build-identifier.cc](test/build-identifier.cc)
- [test/f16-vclamp.cc](test/f16-vclamp.cc)
- [test/f32-vabs.cc](test/f32-vabs.cc)
- [test/f32-vclamp.cc](test/f32-vclamp.cc)
- [test/f32-vhswish.cc](test/f32-vhswish.cc)
- [test/f32-vneg.cc](test/f32-vneg.cc)
- [test/f32-vsqr.cc](test/f32-vsqr.cc)
- [test/f32-vsqrt.cc](test/f32-vsqrt.cc)
- [test/qs8-vmul-minmax-fp32.cc](test/qs8-vmul-minmax-fp32.cc)
- [test/qs8-vmulc-minmax-fp32.cc](test/qs8-vmulc-minmax-fp32.cc)
- [test/qu8-vmul-minmax-fp32.cc](test/qu8-vmul-minmax-fp32.cc)
- [test/qu8-vmulc-minmax-fp32.cc](test/qu8-vmulc-minmax-fp32.cc)
- [test/vunary-microkernel-tester.h](test/vunary-microkernel-tester.h)
- [tools/generate-raddstoreexpminusmax-test.py](tools/generate-raddstoreexpminusmax-test.py)
- [tools/generate-vbinary-test.py](tools/generate-vbinary-test.py)
- [tools/generate-vunary-test.py](tools/generate-vunary-test.py)

</details>



Elementwise operations in XNNPACK apply functions to tensor elements individually. This page documents both unary elementwise operations (operating on a single tensor) and binary elementwise operations (operating on two tensors), which form fundamental building blocks for neural network computations.

## Overview

XNNPACK provides highly optimized implementations of common elementwise operations across multiple hardware architectures and data types. The library organizes these operations into two main categories:

1. **Unary operations** - Apply a function to each element of a single input tensor
2. **Binary operations** - Apply a function to corresponding elements from two input tensors

## Unary Elementwise Operations

Unary operations transform individual tensor elements using a single input and produce an output of the same shape.

### Unary Operation Workflow

```mermaid
graph LR
    Input["Input Tensor x"] --> Op["xnn_DTYPE_OPNAME_ukernel"]
    Op --> Output["Output Tensor y"]
```

Sources: [src/xnnpack/vunary.h:19-126]()

### Supported Unary Operations

XNNPACK implements a wide range of unary operations:

| Operation | Description | Supported Data Types |
|-----------|-------------|---------------------|
| abs | Absolute value | fp32, fp16, qint8, quint8 |
| neg | Negation | fp32, fp16, qint8, quint8 |
| sqr | Square | fp32, fp16 |
| sqrt | Square root | fp32, fp16 |
| exp | Exponential | fp32, fp16 |
| log | Natural logarithm | fp32 |
| sin | Sine | fp32, fp16 |
| cos | Cosine | fp32, fp16 |
| tanh | Hyperbolic tangent | fp32, fp16 |
| relu | Rectified Linear Unit | fp32, fp16 |
| lrelu | Leaky ReLU | fp32, fp16, qint8, quint8 |
| hswish | Hard Swish | fp32, fp16 |
| clamp | Value clamping | fp32, fp16, qint8, quint8 |

Sources: [src/xnnpack/vunary.h:53-102](), [test/f32-vabs.cc:29-40](), [test/f32-vneg.cc:29-40](), [test/f32-vsqr.cc:29-40](), [test/f32-vsqrt.cc:29-47](), [test/f32-vclamp.cc:29-64](), [test/f32-vhswish.cc:29-40](), [test/f16-vclamp.cc:29-64]()

### Implementation

Unary operations use a consistent naming and implementation pattern:

```c
void xnn_DATATYPE_OPERATION_ukernel__ARCHITECTURE_BATCH(
    size_t n,
    const INPUT_TYPE* x,
    OUTPUT_TYPE* y,
    const PARAMS_TYPE* params);
```

Where:
- `DATATYPE` is the data type (f32, f16, etc.)
- `OPERATION` is the operation (abs, neg, etc.)
- `ARCHITECTURE` is the target architecture (avx, neon, etc.)
- `BATCH` is the number of elements processed per iteration

Each unary operation has specialized implementations for different architectures to leverage SIMD capabilities where available.

Sources: [src/xnnpack/vunary.h:19-37](), [scripts/generate-f32-vunary.sh:7-58]()

## Binary Elementwise Operations

Binary operations combine elements from two input tensors to produce an output tensor. These operations are more complex as they must handle tensors with potentially different shapes through broadcasting.

### Binary Operation Workflow

```mermaid
graph TD
    InputA["Input A"] --> BinaryOp["xnn_create_binary_elementwise_nd"]
    InputB["Input B"] --> BinaryOp
    BinaryOp --> Reshape["xnn_reshape_binary_elementwise_nd<br>Handles Broadcasting"]
    Reshape --> Setup["xnn_setup_binary_elementwise_nd"]
    Setup --> Run["xnn_run_operator"]
    Run --> Output["Output"]
```

Sources: [src/operators/binary-elementwise-nd.c:221-252](), [src/operators/binary-elementwise-nd.c:254-477](), [src/operators/binary-elementwise-nd.c:479-510](), [src/operators/binary-elementwise-nd.c:512-543]()

### Supported Binary Operations

XNNPACK supports various binary elementwise operations:

| Operation | Description | Supported Data Types |
|-----------|-------------|---------------------|
| add | Addition | fp32, fp16, qint8, quint8 |
| subtract | Subtraction | fp32, fp16, qint8, quint8 |
| multiply | Multiplication | fp32, fp16, qint8, quint8 |
| divide | Division | fp32, fp16 |
| maximum | Element-wise maximum | fp32, fp16 |
| minimum | Element-wise minimum | fp32, fp16 |
| copysign | Copy sign from one tensor to another | fp32 |
| squared_difference | Squared difference | fp32, fp16 |
| prelu | Parametric ReLU | fp32, fp16 |

Sources: [src/operators/binary-elementwise-nd.c:31-127](), [test/qu8-vmul-minmax-fp32.cc:16-34](), [test/qu8-vmulc-minmax-fp32.cc:16-34](), [test/qs8-vmul-minmax-fp32.cc:16-34](), [test/qs8-vmulc-minmax-fp32.cc:16-34]()

### Broadcasting Mechanism

Broadcasting allows operations between tensors of different shapes. The implementation in XNNPACK:

1. Processes dimensions from right to left
2. Two dimensions are compatible when they are equal or one is 1
3. The output dimension is the maximum of the two input dimensions
4. Compresses compatible dimensions to minimize computational overhead

For example, a tensor of shape [3, 1, 5] can be broadcast with a tensor of shape [1, 4, 5] to produce an output of shape [3, 4, 5].

```mermaid
graph TD
    subgraph "Broadcasting Example"
        InputA["Input A [3,1,5]"] --> Check["Broadcast Check"]
        InputB["Input B [1,4,5]"] --> Check
        Check --> Compress["Dimension Compression"]
        Compress --> Strides["Compute Strides"]
        Strides --> Execute["Execute Operation"]
        Execute --> Output["Output [3,4,5]"]
    end
```

Sources: [src/operators/binary-elementwise-nd.c:276-353]()

### Implementation Details

Binary elementwise operations follow this workflow:

1. **Initialization**: The `init_binary_elementwise_nd` function initializes configuration parameters for the specific binary operation and data type.

2. **Reshaping**: The `xnn_reshape_binary_elementwise_nd` function analyzes input shapes, handles broadcasting, and determines the optimal computation strategy by:
   - Compressing dimensions to minimize the number of nested loops
   - Computing strides for each dimension
   - Determining the best parallelization approach based on tensor dimensionality

3. **Setup**: The `xnn_setup_binary_elementwise_nd` function connects the operation with input and output tensors.

4. **Execution**: The `xnn_run_binary_elementwise_nd` function executes the operation, leveraging optimized kernels and parallelization.

Sources: [src/operators/binary-elementwise-nd.c:130-219](), [src/operators/binary-elementwise-nd.c:254-477](), [src/operators/binary-elementwise-nd.c:479-510](), [src/operators/binary-elementwise-nd.c:512-543]()

## Overall Architecture

XNNPACK's elementwise operations system is structured for performance, flexibility, and maintainability:

```mermaid
graph TD
    API["include/xnnpack.h"] --> vunary["src/xnnpack/vunary.h"]
    API --> binary_elementwise["src/operators/binary-elementwise-nd.c"]
    vunary --> unary_kernels["Unary Kernels<br>src/f32-vneg/<br>src/f32-vabs/etc."]
    binary_elementwise --> binary_kernels["Binary Kernels<br>src/qu8-vmul/<br>src/qs8-vmul/etc."]
    unary_kernels --> generators["Code Generators<br>tools/generate-vunary-test.py"]
    binary_kernels --> generators["Code Generators<br>tools/generate-vbinary-test.py"]
    generators --> tests["Microkernel Tests"]
```

Sources: [tools/generate-vunary-test.py:1-273](), [tools/generate-vbinary-test.py:1-173](), [test/vunary-microkernel-tester.h:70-243]()

## Usage Example: Binary Elementwise Operation

```c
// Create a binary elementwise addition operator
xnn_operator_t add_op = NULL;
xnn_status status = xnn_create_binary_elementwise_nd(
    xnn_binary_add,       // Operation type
    xnn_datatype_fp32,    // Data type
    NULL, NULL, NULL,     // Quantization parameters (NULL for fp32)
    0,                    // Flags
    &add_op);

// Define input shapes
size_t input1_shape[2] = {2, 3};  // 2x3 tensor
size_t input2_shape[2] = {1, 3};  // 1x3 tensor (will be broadcast)

// Reshape for the given input shapes
status = xnn_reshape_binary_elementwise_nd(
    add_op,
    2, input1_shape,      // Input1 dimensions and shape
    2, input2_shape,      // Input2 dimensions and shape
    thread_pool);         // Thread pool for parallelization

// Setup input and output tensors
float input1_data[6] = {1.0f, 2.0f, 3.0f, 4.0f, 5.0f, 6.0f};
float input2_data[3] = {0.1f, 0.2f, 0.3f};
float output_data[6];
status = xnn_setup_binary_elementwise_nd(
    add_op,
    input1_data, input2_data, output_data);

// Run the operation
status = xnn_run_operator(add_op, thread_pool);

// Clean up
xnn_delete_operator(add_op);
```

Sources: [src/operators/binary-elementwise-nd.c:221-252](), [src/operators/binary-elementwise-nd.c:254-477](), [src/operators/binary-elementwise-nd.c:479-510](), [src/operators/binary-elementwise-nd.c:512-543]()

## Performance Considerations

Elementwise operations in XNNPACK are highly optimized for performance:

1. **SIMD Vectorization**: Operations leverage architecture-specific SIMD instructions (SSE, AVX, NEON, SVE, etc.) to process multiple elements simultaneously.

2. **Kernel Selection**: The library automatically selects the most efficient implementation based on hardware capabilities at runtime.

3. **Parallelization**: Operations can be parallelized across multiple threads using the provided thread pool.

4. **Memory Access Patterns**: Implementations are designed to maximize cache efficiency through optimal memory access patterns.

5. **Quantized Operations**: For quantized data types, operations efficiently handle dequantization, computation, and requantization within a single pass.

6. **Broadcasting Optimization**: The implementation compresses dimensions to minimize computational overhead during broadcasting.

Sources: [src/operators/binary-elementwise-nd.c:361-473](), [test/vunary-microkernel-tester.h:69-132]()

---

# Page: Microkernel Architecture

# Microkernel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/f32-gemm-minmax.cc](bench/f32-gemm-minmax.cc)
- [bench/f32-gemm.cc](bench/f32-gemm.cc)
- [bench/f32-igemm.cc](bench/f32-igemm.cc)
- [scripts/generate-f32-gemm.sh](scripts/generate-f32-gemm.sh)
- [scripts/generate-f32-igemm.sh](scripts/generate-f32-igemm.sh)
- [src/qs8-gemm/c4-hvx.c.in](src/qs8-gemm/c4-hvx.c.in)
- [src/qs8-igemm/c4-hvx.c.in](src/qs8-igemm/c4-hvx.c.in)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-1x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-1x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-4x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-4x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-8x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-8x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-1x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-1x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-4x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-4x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-8x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-8x32c4-minmax-fp32-hvx.c)
- [test/f32-gemm-minmax-2.cc](test/f32-gemm-minmax-2.cc)
- [test/f32-gemm-minmax.cc](test/f32-gemm-minmax.cc)
- [test/f32-gemm-minmax.yaml](test/f32-gemm-minmax.yaml)
- [test/f32-igemm-minmax-2.cc](test/f32-igemm-minmax-2.cc)
- [test/f32-igemm-minmax.cc](test/f32-igemm-minmax.cc)
- [test/f32-igemm-minmax.yaml](test/f32-igemm-minmax.yaml)
- [test/gemm-microkernel-tester.cc](test/gemm-microkernel-tester.cc)
- [test/gemm-microkernel-tester.h](test/gemm-microkernel-tester.h)
- [tools/generate-gemm-test.py](tools/generate-gemm-test.py)

</details>



This document describes the microkernel architecture within XNNPACK, which forms the computational core of the library. Microkernels are the lowest-level optimized functions that implement fundamental operations such as matrix multiplication and convolution across various hardware architectures. For information about operator implementations that use these microkernels, see [Operator System](#4).

## Overview of Microkernels

Microkernels in XNNPACK are small, highly optimized functions that execute the inner loops of neural network operations. They are designed to:

1. Maximize computational efficiency for specific hardware architectures
2. Operate on small tiles of data that fit in CPU registers
3. Leverage SIMD (Single Instruction Multiple Data) instructions
4. Support various data types (floating-point, quantized integer)

The microkernel approach allows XNNPACK to adapt to different hardware while maintaining a consistent API and operator implementation.

```mermaid
flowchart TD
    subgraph "Microkernel System"
        MK["Microkernels"]
        PARAM["Parameters<br>mr, nr, kr, sr"]
        IMPL["Architecture-Specific<br>Implementations"]
        DATATYPE["Data Types<br>f32, f16, qs8, etc."]
        
        MK --- PARAM
        MK --- IMPL
        MK --- DATATYPE
    end
    
    subgraph "Operation Types"
        GEMM["GEMM<br>(Matrix Multiplication)"]
        IGEMM["IGEMM<br>(Indirect GEMM)"]
        PPMM["PPMM<br>(Packed-Packed MM)"]
        OTHER["Other Operations"]
        
        MK --> GEMM
        MK --> IGEMM
        MK --> PPMM
        MK --> OTHER
    end
    
    subgraph "Hardware Architectures"
        ARM["ARM (32/64-bit)<br>NEON, SVE"]
        X86["x86 (32/64-bit)<br>SSE, AVX, AVX512"]
        WASM["WebAssembly<br>SIMD"]
        RISCV["RISC-V<br>Vector Extension"]
        HVX["Hexagon HVX"]
        
        IMPL --> ARM
        IMPL --> X86
        IMPL --> WASM
        IMPL --> RISCV
        IMPL --> HVX
    end
```

Sources: [test/gemm-microkernel-tester.h:28-386](), [scripts/generate-f32-gemm.sh:1-116]()

## Microkernel Parameters and Naming Convention

Microkernels are parameterized by several key dimensions that define how they process data:

| Parameter | Description |
|-----------|-------------|
| mr | Number of rows processed per microkernel call |
| nr | Number of columns processed per microkernel call |
| kr | Block size in the reduction dimension |
| sr | Stride in the reduction dimension for memory access |

The naming convention for microkernels follows a pattern that encodes these parameters along with other important characteristics:

```
{datatype}_{operation}_{activation}_ukernel_{dimensions}__{implementation}
```

For example, `f32_gemm_minmax_ukernel_4x8__asm_aarch64_neonfma_ld64` represents:
- `f32`: 32-bit floating-point data type
- `gemm`: General matrix multiplication operation
- `minmax`: Min/max activation function
- `4x8`: Processes 4 rows and 8 columns per call (mr=4, nr=8)
- `asm_aarch64_neonfma_ld64`: AArch64 assembly implementation using NEON FMA instructions with 64-bit loads

Sources: [test/gemm-microkernel-tester.h:28-63](), [tools/generate-gemm-test.py:43-84]()

## Microkernel Types

XNNPACK includes several types of microkernels for different operations:

```mermaid
classDiagram
    class "Microkernel Types" {
        +GEMM
        +IGEMM
        +PPMM
        +GEMMInc
        +Others
    }
    
    class "GEMM" {
        "General Matrix Multiplication"
        +Direct matrix multiplication
        +A[m,k] × B[k,n] → C[m,n]
    }
    
    class "IGEMM" {
        "Indirect GEMM"
        +For convolution operations
        +Uses indirection buffer
    }
    
    class "PPMM" {
        "Packed-Packed Matrix Multiplication"
        +Both matrices pre-packed
        +Higher performance
    }
    
    class "GEMMInc" {
        "GEMM with Accumulation"
        +Adds to existing output
        +Used in iterative algorithms
    }
    
    "Microkernel Types" --> "GEMM"
    "Microkernel Types" --> "IGEMM"
    "Microkernel Types" --> "PPMM"
    "Microkernel Types" --> "GEMMInc"
```

### GEMM Microkernels

GEMM (General Matrix Multiplication) microkernels are the most fundamental, computing:
C[m,n] = A[m,k] × B[k,n] + bias[n]

They typically process tiles of the output matrix, with each call computing an mr×nr block of results.

### IGEMM Microkernels

IGEMM (Indirect GEMM) microkernels are used for convolution operations. They use an indirection buffer to handle non-contiguous memory access patterns in convolution.

### Other Specialized Microkernels

XNNPACK also includes specialized variants like PPMM (Packed-Packed Matrix Multiplication) and GEMMInc (GEMM with accumulation of results).

Sources: [bench/f32-gemm.cc:36-108](), [bench/f32-igemm.cc:26-148](), [test/f32-gemm-minmax.yaml:1-133]()

## Tiling and Register Blocking

Microkernels achieve high performance through efficient use of CPU registers and cache. The key strategy is tiling:

```mermaid
graph TD
    subgraph "Matrix Multiplication C = A × B"
        A["Matrix A<br>[M×K]"] --- MM["Multiplication"] 
        B["Matrix B<br>[K×N]"] --- MM
        MM --- C["Matrix C<br>[M×N]"]
    end
    
    subgraph "Tiled Execution"
        BM["Block of M<br>(mr rows)"] --- BMM["Block<br>Multiplication"]
        BK["Block of K<br>(kr elements)"] --- BMM
        BN["Block of N<br>(nr columns)"] --- BMM
        BMM --- BC["Block of C<br>(mr×nr)"]
    end
    
    C -.- BC
```

1. **Outer Loops**: The surrounding code loops over the matrices in tiles of size mr×nr
2. **Register Blocking**: Each microkernel loads a block of the input into registers
3. **Inner Loop**: Processes the reduction dimension (K) in steps of kr
4. **SIMD Utilization**: Uses SIMD instructions to process multiple elements simultaneously

This approach ensures:
- Data remains in registers as long as possible
- Memory access follows cache-friendly patterns
- SIMD instructions are used efficiently

Sources: [bench/f32-gemm.cc:90-97](), [bench/f32-igemm.cc:125-135]()

## Data Formats and Packing

To maximize performance, XNNPACK uses specialized memory layouts for weights and activations:

### Weight Packing

Before computation, weights are reorganized into optimized layouts:

```mermaid
graph LR
    subgraph "Original Weights"
        W["Weights Matrix<br>[K×N]"]
    end
    
    subgraph "Packed Weights"
        PW["Packed for SIMD<br>Processing"]
        
        KB1["K Block 1"] --> NB1["Nr Block 1"]
        KB1 --> NB2["Nr Block 2"]
        KB1 --> NBN["..."]
        
        KB2["K Block 2"] --> NB1
        KB2 --> NB2
        KB2 --> NBN
        
        KBN["..."] --> NB1
        KBN --> NB2
        KBN --> NBN
    end
    
    W -- "Pack Function<br>xnn_pack_f32_gemm_goi_w" --> PW
```

Packing functions like `xnn_pack_f32_gemm_goi_w` reorder weights to:
- Group columns for efficient SIMD processing
- Interleave elements for better cache utilization
- Add padding to ensure proper alignment
- Pre-compute certain values to reduce runtime overhead

### Indirection Buffers for IGEMM

IGEMM operations use indirection buffers to handle non-contiguous memory access patterns:

1. An indirection buffer contains pointers to input data
2. The microkernel follows these pointers to access input elements
3. This enables efficient implementation of operations like convolution

Sources: [test/gemm-microkernel-tester.cc:70-96](), [bench/f32-gemm.cc:69-73](), [bench/f32-igemm.cc:98-111]()

## Code Generation System

XNNPACK uses an extensive code generation system to produce optimized microkernels for different architectures and configurations:

```mermaid
flowchart TD
    TMPL["Template Files<br>.c.in, .S.in"] --> GEN["Generation Scripts<br>generate-f32-gemm.sh"]
    GEN --> IMPL["Generated Implementations<br>.c, .S files"]
    PARAM["Parameters<br>MR, NR, ACTIVATION,<br>ARCHITECTURE"] --> GEN
    TMPL2["Python Generation<br>generate-gemm-test.py"] --> TESTS["Test Code"]
    
    IMPL --> REG["Registration<br>in configs"]
    REG --> DISP["Runtime Dispatch"]
    
    HWDET["Hardware Detection"] --> DISP
    DISP --> RUN["Execution"]
```

### Code Generation Process

1. **Templates**: Base files with placeholders (e.g., `src/f32-gemm/scalar.c.in`)
2. **Generation Scripts**: Shell scripts that invoke code generators with specific parameters
3. **Parameters**: Values like MR, NR, activation function, architecture-specific optimizations
4. **Generated Code**: Specialized implementations for each configuration

This system allows XNNPACK to maintain hundreds of specialized microkernel variants without code duplication, ensuring:
- Consistent implementation across variants
- Architecture-specific optimizations
- Specialized code paths for different scenarios

Sources: [scripts/generate-f32-gemm.sh:1-116](), [scripts/generate-f32-igemm.sh:1-79](), [tools/generate-gemm-test.py:87-342]()

## Testing Infrastructure

XNNPACK includes a comprehensive testing infrastructure for microkernels to ensure correctness across architectures:

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        TESTER["GemmMicrokernelTester<br>Class"]
        PARAMS["Test Parameters<br>M, N, K, Strides"]
        GEN["Test Generation<br>create-gemm-test.py"]
        
        TESTER --> TEST["Test Methods"]
        PARAMS --> TEST
        GEN --> TESTCASES["Generated Test Cases"]
        TESTCASES --> TEST
    end
    
    TEST --> REF["Reference Implementation<br>Computation"]
    TEST --> OPT["Optimized Microkernel<br>Execution"]
    
    REF --> CMP["Compare Results"]
    OPT --> CMP
    
    CMP --> VALID["Validation"]
```

The `GemmMicrokernelTester` class provides:
- Parameterized tests for different input configurations
- Reference implementations for result verification
- Support for all microkernel types and data formats
- Tolerance handling for different numeric precision

Tests verify:
- Correctness for different tile sizes
- Handling of edge cases
- Performance optimizations
- Architecture-specific features

Sources: [test/gemm-microkernel-tester.h:216-355](), [test/gemm-microkernel-tester.cc:98-848](), [test/f32-gemm-minmax.cc:34-201]()

## Benchmarking System

XNNPACK includes a benchmarking system to measure and optimize microkernel performance:

```mermaid
flowchart TD
    subgraph "Benchmark System"
        BENCH["Benchmark Function"]
        PARAMS["Parameters<br>M, N, K, Strides"]
        DATA["Test Data Generation"]
        
        BENCH --> SETUP["Setup Phase"]
        PARAMS --> SETUP
        DATA --> SETUP
        
        SETUP --> LOOP["Measurement Loop"]
        LOOP --> TIMING["Performance Metrics"]
    end
    
    subgraph "Cache Control"
        PREFETCH["Prefetch Control"]
        BUFFERS["Circular Buffers"]
        
        PREFETCH --> LOOP
        BUFFERS --> LOOP
    end
    
    TIMING --> ANALYSIS["Performance Analysis"]
```

Key features of the benchmarking system:
- Measures performance in FLOPS (floating point operations per second)
- Controls cache state for consistent measurements
- Supports different microkernel configurations
- Enables comparison between different implementations

Sources: [bench/f32-gemm.cc:36-108](), [bench/f32-igemm.cc:26-148]()

## Architecture-Specific Optimizations

Microkernels are heavily optimized for different CPU architectures:

### ARM NEON

- Vector load/store operations (LD64, LD128)
- NEON SIMD instructions for parallel computation
- Architecture-specific tuning (Cortex-A53, A55, A73, A75)
- Use of FMA (Fused Multiply-Add) on supported processors
- Prefetching optimizations

### x86 SSE/AVX

- SSE, AVX, AVX2, AVX-512 vector instructions
- Different register widths (128-bit, 256-bit, 512-bit)
- FMA instructions when available
- Cache optimization techniques

### WebAssembly SIMD

- WebAssembly SIMD128 instruction set
- Load-splat and load-lane operations
- Platform-agnostic SIMD optimizations

### Other Architectures

- RISC-V Vector Extension
- Hexagon HVX (Digital Signal Processor)

Each architecture implementation is carefully tuned to:
- Maximize instruction-level parallelism
- Optimize register usage
- Minimize memory access latency
- Leverage specialized instructions

Sources: [scripts/generate-f32-gemm.sh:43-126](), [scripts/generate-f32-igemm.sh:48-73](), [test/f32-gemm-minmax.yaml:6-133]()

## Integration with Operators

Microkernels are integrated into higher-level operators through a carefully designed interface:

```mermaid
flowchart TD
    OP["Operator<br>(e.g., Convolution)"] --> PREP["Input Preparation<br>Packing, Indirection"]
    PREP --> LOOP["Tiling Loop<br>mr × nr blocks"]
    LOOP --> MK["Microkernel<br>Execution"]
    MK --> POST["Post-processing<br>Activation functions"]
    POST --> OUT["Output"]
    
    subgraph "Microkernel Interface"
        MKI["Function Pointer<br>xnn_*_ukernel_fn"]
        PARAMS["Operation Parameters<br>Dimensions, strides"]
        MEM["Memory Pointers<br>Input, weights, output"]
        
        MKI --- PARAMS
        MKI --- MEM
    end
    
    LOOP -.- MKI
```

The integration follows these steps:
1. **Preparation**: Data packing and arrangement
2. **Tiled Execution**: Loop over the output in blocks of size mr×nr
3. **Microkernel Invocation**: Call architecture-specific microkernels
4. **Post-processing**: Apply activation functions and other transformations

This abstraction allows the operator implementations to be architecture-agnostic while still benefiting from the highly optimized microkernels.

Sources: [bench/f32-gemm.cc:90-97](), [bench/f32-igemm.cc:125-135](), [test/gemm-microkernel-tester.cc:427-467]()

## Conclusion

The microkernel architecture is a fundamental component of XNNPACK that enables high-performance neural network computation across diverse hardware platforms. By combining:

1. Carefully designed tiling strategies
2. Architecture-specific SIMD optimizations 
3. Efficient memory access patterns
4. Code generation for specialization

XNNPACK achieves state-of-the-art performance while maintaining portability across platforms ranging from mobile devices to web browsers.

The microkernels serve as the computational foundation upon which the rest of XNNPACK is built, providing the low-level performance needed for efficient neural network inference.

---

# Page: SIMD Abstraction Layer

# SIMD Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/utils.cc](bench/utils.cc)
- [bench/utils.h](bench/utils.h)
- [src/configs/hardware-config.c](src/configs/hardware-config.c)
- [src/f32-vlog/gen/f32-vlog-avx2-rational-3-3-div.c](src/f32-vlog/gen/f32-vlog-avx2-rational-3-3-div.c)
- [src/f32-vlog/gen/f32-vlog-avx512f-rational-3-3-div.c](src/f32-vlog/gen/f32-vlog-avx512f-rational-3-3-div.c)
- [src/f32-vlog/gen/f32-vlog-avx512f-rational-3-3-nr.c](src/f32-vlog/gen/f32-vlog-avx512f-rational-3-3-nr.c)
- [src/f32-vlog/gen/f32-vlog-fma3-rational-3-3-div.c](src/f32-vlog/gen/f32-vlog-fma3-rational-3-3-div.c)
- [src/f32-vlog/gen/f32-vlog-fma3-rational-3-3-nr.c](src/f32-vlog/gen/f32-vlog-fma3-rational-3-3-nr.c)
- [src/f32-vlog/gen/f32-vlog-neon-rational-3-3-div.c](src/f32-vlog/gen/f32-vlog-neon-rational-3-3-div.c)
- [src/f32-vlog/gen/f32-vlog-scalar-rational-3-3-div.c](src/f32-vlog/gen/f32-vlog-scalar-rational-3-3-div.c)
- [src/f32-vlog/gen/f32-vlog-sse2-rational-3-3-div.c](src/f32-vlog/gen/f32-vlog-sse2-rational-3-3-div.c)
- [src/f32-vlog/gen/f32-vlog-wasmsimd-rational-3-3-div.c](src/f32-vlog/gen/f32-vlog-wasmsimd-rational-3-3-div.c)
- [src/f32-vlog/rational-3-3.c.in](src/f32-vlog/rational-3-3.c.in)
- [src/xnnpack/hardware-config.h](src/xnnpack/hardware-config.h)
- [src/xnnpack/intrinsics-polyfill.h](src/xnnpack/intrinsics-polyfill.h)
- [src/xnnpack/isa-checks.h](src/xnnpack/isa-checks.h)
- [src/xnnpack/simd/f32-avx-base.h](src/xnnpack/simd/f32-avx-base.h)
- [src/xnnpack/simd/f32-avx512f.h](src/xnnpack/simd/f32-avx512f.h)
- [src/xnnpack/simd/f32-hvx.h](src/xnnpack/simd/f32-hvx.h)
- [src/xnnpack/simd/f32-neon.h](src/xnnpack/simd/f32-neon.h)
- [src/xnnpack/simd/f32-scalar.h](src/xnnpack/simd/f32-scalar.h)
- [src/xnnpack/simd/f32-sse2.h](src/xnnpack/simd/f32-sse2.h)
- [src/xnnpack/simd/f32-wasmsimd.h](src/xnnpack/simd/f32-wasmsimd.h)
- [src/xnnpack/simd/s8-hvx.h](src/xnnpack/simd/s8-hvx.h)
- [src/xnnpack/simd/u8-hvx.h](src/xnnpack/simd/u8-hvx.h)
- [tools/update-microkernels.py](tools/update-microkernels.py)
- [tools/xnncommon.py](tools/xnncommon.py)

</details>



This document describes the SIMD (Single Instruction Multiple Data) Abstraction Layer in XNNPACK. This layer provides a unified interface for SIMD operations across different hardware architectures, allowing the rest of XNNPACK to leverage hardware-specific optimizations without duplicating algorithm implementations. For information on the microkernel architecture that uses this abstraction, see [Microkernel Architecture](#5).

## Purpose and Design

The SIMD Abstraction Layer serves as a bridge between architecture-specific SIMD intrinsics and the rest of XNNPACK, particularly microkernels. It provides a consistent, platform-agnostic API that hides the complexity of different SIMD instruction sets (like SSE2, AVX, NEON, etc.) while still delivering near-native performance.

```mermaid
graph TD
    A["Microkernels"] --> B["SIMD Abstraction Layer"]
    B --> C1["x86/x86-64<br>SSE2, AVX, AVX512"]
    B --> C2["ARM/ARM64<br>NEON, SVE, SME"]
    B --> C3["WebAssembly<br>SIMD, Relaxed SIMD"]
    B --> C4["RISC-V<br>Vector Extension"]
    B --> C5["Hexagon<br>HVX"]
    C1 & C2 & C3 & C4 & C5 --> D["Hardware SIMD Instructions"]
```

Sources: [src/xnnpack/simd/f32-sse2.h](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-sse2.h), [src/xnnpack/simd/f32-neon.h](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-neon.h), [src/xnnpack/simd/f32-hvx.h](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-hvx.h)

## Key Components

The SIMD Abstraction Layer consists of several key components:

1. **Type definitions** - Architecture-independent SIMD vector types
2. **Common operations** - Unified functions for arithmetic, logical, and memory operations
3. **Constant definitions** - Macros for defining SIMD constants
4. **Hardware detection** - Logic to select appropriate implementations based on detected hardware capabilities

```mermaid
graph TD
    A["Hardware Config<br>(hardware-config.c)"] -->|"Detects available<br>CPU features"| B["SIMD Abstraction Layer"]
    B -->|"Provides unified interface"| C["Microkernel Implementation"]
    
    subgraph "SIMD Abstraction Layer"
        D1["Type Definitions<br>(xnn_simd_f32_t)"]
        D2["Operation Functions<br>(xnn_add_f32, xnn_mul_f32)"]
        D3["Memory Operations<br>(xnn_load_f32, xnn_store_f32)"]
        D4["Constants<br>(XNN_SIMD_CONST_F32)"]
    end
    
    C --> E["XNNPACK Operators"]
```

Sources: [src/xnnpack/simd/f32-sse2.h:20-23](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-sse2.h#L20-L23), [src/configs/hardware-config.c](https://github.com/google/XNNPACK/blob/main/src/configs/hardware-config.c)

## Common Interface

The SIMD Abstraction Layer provides a consistent interface across all supported architectures. This allows microkernel implementations to be written once and efficiently run on multiple platforms.

### Data Types and Constants

Each architecture-specific implementation defines a vector type and associated constants:

```c
// Example from f32-sse2.h
typedef __m128 xnn_simd_f32_t;
#define xnn_simd_size_f32 4
#define xnn_simd_log2_size_f32 2
#define xnn_simd_bytes_f32 (xnn_simd_size_f32 * sizeof(float))

// Macro for defining constants
#define XNN_SIMD_CONST_F32(var, val) \
  const xnn_simd_f32_t var = _mm_set1_ps(val);
```

Sources: [src/xnnpack/simd/f32-sse2.h:20-29](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-sse2.h#L20-L29)

### Operation Categories

The interface includes functions in several categories:

| Category | Examples | Description |
|----------|----------|-------------|
| Arithmetic | `xnn_add_f32`, `xnn_mul_f32`, `xnn_fmadd_f32` | Basic math operations |
| Logical | `xnn_and_f32`, `xnn_or_f32`, `xnn_xor_f32` | Bitwise operations |
| Comparison | `xnn_cmpeq_f32`, `xnn_max_f32`, `xnn_min_f32` | Comparison operations |
| Memory | `xnn_load_f32`, `xnn_store_f32`, `xnn_set1_f32` | Memory access operations |
| Special | `xnn_rcp_f32`, `xnn_rsqrt_f32`, `xnn_round_f32` | Special mathematical functions |

Sources: [src/xnnpack/simd/f32-sse2.h:38-178](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-sse2.h#L38-L178), [src/xnnpack/simd/f32-neon.h:51-127](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-neon.h#L51-L127)

## Architecture-Specific Implementations

The SIMD Abstraction Layer includes separate implementations for each supported architecture, each providing the same interface but using architecture-specific intrinsics.

```mermaid
graph TD
    A["xnn_simd_f32_t Interface"] --> B1["f32-scalar.h<br>(Non-SIMD fallback)"]
    A --> B2["f32-sse2.h<br>(x86 SSE2)"]
    A --> B3["f32-avx-base.h<br>AVX/AVX2/FMA3)"]
    A --> B4["f32-avx512f.h<br>(x86 AVX-512)"]
    A --> B5["f32-neon.h<br>(ARM NEON)"]
    A --> B6["f32-wasmsimd.h<br>(WebAssembly)"]
    A --> B7["f32-hvx.h<br>(Hexagon HVX)"]
    
    B1 --> C1["Scalar operations"]
    B2 --> C2["__m128 intrinsics"]
    B3 --> C3["__m256 intrinsics"]
    B4 --> C4["__m512 intrinsics"]
    B5 --> C5["NEON intrinsics"]
    B6 --> C6["v128_t intrinsics"]
    B7 --> C7["HVX_Vector intrinsics"]
```

Sources: [src/xnnpack/simd/f32-scalar.h](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-scalar.h), [src/xnnpack/simd/f32-sse2.h](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-sse2.h), [src/xnnpack/simd/f32-neon.h](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-neon.h), [src/xnnpack/simd/f32-hvx.h](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-hvx.h)

### Architecture Differences

Different architectures have different capabilities, which the abstraction layer handles in several ways:

1. **Feature detection flags** - The hardware configuration system identifies available SIMD extensions
2. **Capability macros** - Macros like `XNN_SIMD_HAS_NATIVE_FMA` indicate whether certain operations are natively supported
3. **Fallback implementations** - For operations not natively supported, efficient fallbacks are provided

Example of feature detection and capability indication:

```c
// From f32-neon.h
// Whether or not this architecture has native fused multiply-add support.
#if __ARM_FEATURE_FMA
#define XNN_SIMD_HAS_NATIVE_FMA 1
#else
#define XNN_SIMD_HAS_NATIVE_FMA 0
#endif  // __ARM_FEATURE_FMA

// From f32-hvx.h
// Special functions availability
#define XNN_SIMD_HAVE_RCP_F32 0
#define XNN_SIMD_NUM_RCP_ITER_F32 1
#define XNN_SIMD_HAVE_RSQRT_F32 0
#define XNN_SIMD_NUM_RCP_ITER_F32 2
```

Sources: [src/xnnpack/simd/f32-neon.h:27-32](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-neon.h#L27-L32), [src/xnnpack/simd/f32-hvx.h:154-157](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-hvx.h#L154-L157)

## Hardware Configuration and Detection

XNNPACK includes a comprehensive hardware detection system that identifies available SIMD features at runtime:

```mermaid
sequenceDiagram
    participant App as Application
    participant Init as xnn_init_hardware_config
    participant HW as Hardware Detection
    participant Op as XNNPACK Operator
    participant SIMD as SIMD Abstraction Layer
    
    App->>Init: Initialize XNNPACK
    Init->>HW: Detect CPU features
    HW-->>Init: Return hardware config
    
    App->>Op: Execute operation
    Note over Op: Select appropriate implementation
    Op->>SIMD: Use SIMD operations
    SIMD-->>Op: Return results
    Op-->>App: Return operation results
```

The `xnn_hardware_config` structure stores detected capabilities:

```c
struct xnn_hardware_config {
  uint64_t arch_flags;
  
  // Architecture-specific capabilities
  #if XNN_ARCH_ARM || XNN_ARCH_ARM64
  bool use_arm_neon;
  bool use_arm_neon_fp16;
  bool use_arm_neon_dot;
  // ...more ARM flags...
  #endif
  
  #if XNN_ARCH_X86 || XNN_ARCH_X86_64
  bool use_x86_avx;
  bool use_x86_avx2;
  bool use_x86_avx512f;
  // ...more x86 flags...
  #endif
  
  // ...other architectures...
};
```

Sources: [src/xnnpack/hardware-config.h:82-162](https://github.com/google/XNNPACK/blob/main/src/xnnpack/hardware-config.h#L82-L162), [src/configs/hardware-config.c:71-445](https://github.com/google/XNNPACK/blob/main/src/configs/hardware-config.c#L71-L445)

## Intrinsic Polyfills

In some cases, compiler or platform combinations lack certain intrinsics. XNNPACK provides polyfills for these missing intrinsics:

```c
// Example polyfill for _mm_storeu_si32 on older compilers
#if defined(__SSE2__)
#if (defined(__GNUC__) && !defined(__clang__) && !defined(__INTEL_COMPILER) && __GNUC__ < 11) || 
   /* other compiler conditions... */
   
static XNN_INTRINSIC void _mm_storeu_si32(void* address, __m128i v) {
  unaligned_store_u32(address, (uint32_t)_mm_cvtsi128_si32(v));
}
#endif
#endif  // SSE2
```

Sources: [src/xnnpack/intrinsics-polyfill.h:15-38](https://github.com/google/XNNPACK/blob/main/src/xnnpack/intrinsics-polyfill.h#L15-L38)

## Tail Processing Operations

The SIMD Abstraction Layer includes special operations for handling partial vectors (tails), which are crucial for processing data whose size is not a multiple of the SIMD vector width:

```c
// Example from f32-sse2.h
static XNN_INLINE xnn_simd_f32_t
xnn_load_tail_f32(const float* input, size_t num_elements) XNN_OOB_READS {
  assert(num_elements > 0);
  assert(num_elements < xnn_simd_size_f32);
  return _mm_loadu_ps(input);
}

static XNN_INLINE void xnn_store_tail_f32(float* output, xnn_simd_f32_t v,
                                         size_t num_elements) {
  assert(num_elements > 0);
  assert(num_elements < xnn_simd_size_f32);

  if (num_elements & 2) {
    _mm_storel_pi((__m64*)output, v);
    v = _mm_movehl_ps(v, v);
    output += 2;
  }
  if (num_elements & 1) {
    _mm_store_ss(output, v);
  }
}
```

Sources: [src/xnnpack/simd/f32-sse2.h:183-225](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-sse2.h#L183-L225), [src/xnnpack/simd/f32-neon.h:217-261](https://github.com/google/XNNPACK/blob/main/src/xnnpack/simd/f32-neon.h#L217-L261)

## Usage in Microkernels

Microkernels in XNNPACK use the SIMD Abstraction Layer to implement optimized algorithms that work efficiently across different platforms. For example, the vector logarithm implementation:

```c
// From f32-vlog-sse2-rational-3-3-div.c
void xnn_f32_vlog_ukernel__sse2_rational_3_3_div_u8(
    size_t n,
    const float* input,
    float* output,
    const union xnn_f32_log_params params[restrict XNN_MIN_ELEMENTS(1)]) {
  
  // Load parameters using SIMD abstraction
  const xnn_simd_f32_t vln2 = xnn_set1_f32(params->sse2.ln2);
  const xnn_simd_f32_t va0 = xnn_set1_f32(params->sse2.a[0]);
  // ...more parameter loading...
  
  for (; n >= 8 * sizeof(float); n -= 8 * sizeof(float)) {
    // Load data using SIMD abstraction
    xnn_simd_f32_t vx = xnn_load_f32(input);
    
    // Process using SIMD operations
    const xnn_simd_f32_t vz = xnn_mul_f32(vf, vinvestigator);
    xnn_simd_f32_t vn = xnn_fmadd_f32(vz, vln2inv, vmagic_bias);
    // ...more SIMD computation...
    
    // Store results using SIMD abstraction
    xnn_store_f32(output, vresult);
    
    input += 8;
    output += 8;
  }
  
  // Handle remaining elements...
}
```

Sources: [src/f32-vlog/gen/f32-vlog-sse2-rational-3-3-div.c](https://github.com/google/XNNPACK/blob/main/src/f32-vlog/gen/f32-vlog-sse2-rational-3-3-div.c)

## Architecture Matrix and Platform Support

The SIMD Abstraction Layer supports a wide range of architectures and SIMD instruction sets:

| Architecture | Supported SIMD Instruction Sets |
|--------------|--------------------------------|
| x86/x86-64 | SSE2, SSSE3, SSE4.1, AVX, AVX2, FMA3, AVX512F, AVX512SKX, AVX512VBMI, AVX512VNNI |
| ARM/ARM64 | NEON, NEON-FP16, NEON-FMA, NEON-V8, NEON-DOT, NEON-I8MM, SVE, SME |
| WebAssembly | WASM SIMD, WASM Relaxed SIMD, PSHUFB, SDOT, USDOT, BLENDVPS |
| RISC-V | Vector Extension (RVV) |
| Hexagon | HVX |
| Scalar | Non-SIMD fallback for all platforms |

Sources: [src/xnnpack/hardware-config.h:19-79](https://github.com/google/XNNPACK/blob/main/src/xnnpack/hardware-config.h#L19-L79), [tools/xnncommon.py:26-41](https://github.com/google/XNNPACK/blob/main/tools/xnncommon.py#L26-L41)

## Runtime Detection and Selection

At runtime, XNNPACK:

1. Detects available hardware capabilities using `xnn_init_hardware_config()`
2. Fills the `xnn_hardware_config` structure with detected capabilities
3. Uses ISA-specific checks to select the appropriate implementation
4. Falls back to less optimized implementations when necessary

ISA checks in benchmark utilities:

```c
// Example ISA check for AVX2
bool CheckAVX2(benchmark::State& state) {
  const xnn_hardware_config* hardware_config = xnn_init_hardware_config();
  if (hardware_config == nullptr || !hardware_config->use_x86_avx2) {
    state.SkipWithError("no AVX2 extension");
    return false;
  }
  return true;
}
```

Sources: [bench/utils.cc:138-643](https://github.com/google/XNNPACK/blob/main/bench/utils.cc#L138-L643), [src/xnnpack/isa-checks.h:9-922](https://github.com/google/XNNPACK/blob/main/src/xnnpack/isa-checks.h#L9-L922)

## Summary

The SIMD Abstraction Layer provides a clean, unified interface for SIMD operations across different architectures. It allows XNNPACK to achieve high performance on a wide range of platforms while maintaining a single, maintainable codebase. This abstraction is a key factor in XNNPACK's portability and performance characteristics.

Key benefits include:
- Uniform API regardless of underlying hardware
- Hardware-specific optimizations without code duplication
- Efficient handling of architectural differences
- Support for a wide range of SIMD instruction sets
- Clean separation between algorithm logic and hardware specifics

---

# Page: Weights Packing and Data Layout

# Weights Packing and Data Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/f16-dwconv.cc](bench/f16-dwconv.cc)
- [bench/f32-dwconv.cc](bench/f32-dwconv.cc)
- [bench/packw-benchmark.h](bench/packw-benchmark.h)
- [bench/qs8-dwconv.cc](bench/qs8-dwconv.cc)
- [bench/x16-packw.cc](bench/x16-packw.cc)
- [bench/x32-packw.cc](bench/x32-packw.cc)
- [bench/x8-packw.cc](bench/x8-packw.cc)
- [scripts/generate-f32-dwconv.sh](scripts/generate-f32-dwconv.sh)
- [scripts/generate-x16-packw.sh](scripts/generate-x16-packw.sh)
- [scripts/generate-x32-packw.sh](scripts/generate-x32-packw.sh)
- [src/operator-utils.c](src/operator-utils.c)
- [src/operators/convolution-nchw.c](src/operators/convolution-nchw.c)
- [src/operators/convolution-nhwc.c](src/operators/convolution-nhwc.c)
- [src/operators/deconvolution-nhwc.c](src/operators/deconvolution-nhwc.c)
- [src/operators/fully-connected-nc.c](src/operators/fully-connected-nc.c)
- [src/reference/packing.cc](src/reference/packing.cc)
- [src/x16-packw/avx.c.in](src/x16-packw/avx.c.in)
- [src/x32-packw/NR2-neon.c.in](src/x32-packw/NR2-neon.c.in)
- [src/x32-packw/gen/x32-packw-x2-gemm-gio-scalar.c](src/x32-packw/gen/x32-packw-x2-gemm-gio-scalar.c)
- [src/x32-packw/neon.c.in](src/x32-packw/neon.c.in)
- [src/x32-packw/scalar.c.in](src/x32-packw/scalar.c.in)
- [src/x32-packw/x32-packw.h](src/x32-packw/x32-packw.h)
- [src/xnnpack/operator-utils.h](src/xnnpack/operator-utils.h)
- [src/xnnpack/pack.h](src/xnnpack/pack.h)
- [src/xnnpack/packw.h](src/xnnpack/packw.h)
- [test/dwconv-microkernel-tester.cc](test/dwconv-microkernel-tester.cc)
- [test/dwconv-microkernel-tester.h](test/dwconv-microkernel-tester.h)
- [test/packing.cc](test/packing.cc)
- [test/packw-microkernel-tester.h](test/packw-microkernel-tester.h)
- [test/x16-packw.cc](test/x16-packw.cc)
- [test/x32-packw.cc](test/x32-packw.cc)
- [test/x8-packw.cc](test/x8-packw.cc)

</details>



This document explains how XNNPACK organizes neural network weights in memory for optimal execution performance. Weight packing is a critical optimization technique that transforms weights from their natural layout to specialized memory layouts that maximize computational efficiency during inference.

For information about the SIMD abstraction layer that enables architecture-specific optimizations, see [SIMD Abstraction Layer](#5.1). For information about how the packed weights are generated from templates, see [Code Generation System](#5.3).

## Purpose of Weight Packing

Weight packing in XNNPACK serves several crucial purposes:

1. **Memory Access Efficiency**: Arranges weights to maximize cache utilization and minimize cache misses during computation
2. **SIMD Optimization**: Organizes data to enable efficient SIMD (Single Instruction Multiple Data) operations
3. **Quantization Support**: Incorporates quantization parameters alongside weights for quantized inference
4. **Architecture-Specific Layouts**: Optimizes weight layout for specific hardware architectures (ARM, x86, etc.)
5. **Operation-Specific Arrangements**: Uses different packing strategies optimized for different operations (convolution, matrix multiplication, etc.)

Sources: [src/xnnpack/pack.h:19-39](), [src/xnnpack/operator-utils.h:6-17]()

## Packing Dimensions and Parameters

Weight packing in XNNPACK is organized around several key parameters that control the tiling dimensions and access patterns:

- **NR**: Number of output channels processed per iteration
- **KR**: Number of input channels processed per iteration
- **SR**: Stride for input channels (used for specific optimizations)
- **Channel Tile**: Number of channels processed together in channel-wise operations
- **Primary Tile**: Number of elements processed together in primary dimension (e.g., kernel elements in DWCONV)

Here's a diagram showing how these parameters relate to the memory layout:

```mermaid
flowchart TD
    subgraph "Original Weights"
        OW["Weights (G × OC × IC × KH × KW)"]
    end
    
    subgraph "Packing Process"
        P1["Reshape by packing parameters"]
        P2["Apply padding to match tiles"]
        P3["Reorder for architecture-specific access"]
    end
    
    subgraph "Packed Weights"
        PW["Packed weights\nRounded to NR, KR, SR\nWith bias and scale data"]
    end
    
    OW --> P1 --> P2 --> P3 --> PW
    
    style OW fill:white
    style PW fill:white
```

Sources: [src/operators/convolution-nhwc.c:145-170](), [src/operators/fully-connected-nc.c:120-160]()

## Packing Formats and Naming Conventions

XNNPACK uses specific naming conventions for its packing functions that indicate the data types, operations, and layout formats:

| Function Name Pattern | Meaning |
|----------------------|---------|
| `xnn_pack_f32_gemm_goi_w` | Pack 32-bit float weights for GEMM in Group-OutputChannel-InputChannel layout |
| `xnn_pack_qs8_conv_kgo_w` | Pack 8-bit quantized weights for convolution in Kernel-Group-OutputChannel layout |
| `xnn_pack_f16_dwconv_ghw_w` | Pack 16-bit float weights for depthwise convolution in Group-Height-Width layout |
| `xnn_pack_qs8_qc4w_gemm_goi_w` | Pack 8-bit quantized weights with 4-bit weights for GEMM in GOI layout |

The weight layout formats include:
- **GOI**: Group, Output channels, Input channels
- **GIO**: Group, Input channels, Output channels
- **KGO**: Kernel, Group, Output channels
- **GOKI**: Group, Output channels, Kernel, Input channels
- **HWG**: Height, Width, Group (for depthwise convolution)
- **GHW**: Group, Height, Width (alternative for depthwise convolution)

Sources: [src/xnnpack/pack.h:38-168](), [test/packing.cc:19-88]()

## Memory Layout Transformation

Weight packing transforms the original weight tensor into a format optimized for fast computation:

```mermaid
flowchart LR
    subgraph "Original Layout"
        O1["Output Channel 1"] --- O2["Output Channel 2"] --- O3["..."] --- O4["Output Channel N"]
        subgraph "Output Channel 1"
            IC1["Input Channels"] 
        end
    end
    
    subgraph "Packed Layout"
        P1["Bias Data (NR-aligned)"]
        P2["Weights Block 1 (NR × KR × SR aligned)"]
        P3["Weights Block 2"]
        P4["..."]
        P5["Extra Data (scales, zero points)"]
        
        P1 --- P2 --- P3 --- P4 --- P5
    end
    
    O1 --> P2
    O2 --> P2
    O3 --> P3
    O4 --> P3
```

The packed layout includes:
1. **Bias values**: Aligned to the output channel tile size (NR)
2. **Packed weights**: Organized in blocks with dimensions aligned to NR, KR, and SR
3. **Extra data**: For quantized formats, includes scales and zero points

Sources: [src/operators/convolution-nhwc.c:194-236](), [src/operators/fully-connected-nc.c:192-226]()

## Specialized Packing for Different Operations

XNNPACK uses different packing strategies based on the operation type:

### GEMM and Fully Connected Packing

General Matrix Multiplication (GEMM) and fully connected operations pack weights to optimize for the GEMM computation pattern:

```mermaid
flowchart TD
    subgraph "GEMM/FC Packed Layout"
        B["Biases (N-aligned)"]
        W["Weights (N × K-aligned)"]
        X["Extra Data (scales, etc.)"]
        
        B --- W --- X
    end
    
    W --> |"Accessed by"| M1["Multiple output channels\n(NR at a time)"]
    W --> |"Accessed by"| M2["Multiple input channels\n(KR at a time)"]
```

Sources: [src/operators/fully-connected-nc.c:151-182](), [test/packing.cc:96-127]()

### Convolution Packing

Convolution operators use specialized packing to handle the spatial dimensions:

```mermaid
flowchart TD
    subgraph "Convolution Packed Layout"
        B["Biases (OC-aligned)"]
        W["Weights (OC × IC × KH × KW)"]
        X["Extra Data (scales, etc.)"]
        
        B --- W --- X
    end
    
    W --> |"Accessed by"| K1["Multiple output channels"]
    W --> |"Accessed by"| K2["Kernel elements"]
    W --> |"Accessed by"| K3["Input channels"]
```

Sources: [src/operators/convolution-nhwc.c:194-263](), [src/operators/convolution-nchw.c:154-208]()

### Depthwise Convolution Packing

Depthwise convolution has its own specialized packing format because input and output channels have a one-to-one correspondence:

```mermaid
flowchart TD
    subgraph "DWCONV Packed Layout"
        B["Biases (C-aligned)"]
        W["Weights (C × KH × KW)"]
        X["Extra Data (scales, etc.)"]
        
        B --- W --- X
    end
    
    W --> |"Accessed by"| D1["Channel blocks\n(channel_tile at a time)"]
    W --> |"Accessed by"| D2["Kernel elements\n(primary_tile at a time)"]
```

Sources: [src/operators/convolution-nhwc.c:123-147](), [bench/f32-dwconv.cc:97-101]()

## Quantized Weight Packing

XNNPACK supports multiple quantization strategies, each with its own packing format:

### Channel-wise Quantization (QC8W)

In channel-wise quantization, each output channel has its own scale:

```mermaid
flowchart TD
    subgraph "QC8W Packed Layout"
        B["Biases (N-aligned)"]
        W["Quantized Weights (N × K-aligned)"]
        S["Per-channel Scales (N)"]
        
        B --- W --- S
    end
```

Sources: [src/operators/convolution-nhwc.c:866-942](), [src/operators/fully-connected-nc.c:479-502]()

### 4-bit Quantization (QC4W)

4-bit quantization packs two weight values into a single byte, requiring special handling:

```mermaid
flowchart TD
    subgraph "QC4W Packed Layout"
        B["Biases (N-aligned)"]
        W["4-bit Weights (N × K/2-aligned)"]
        S["Per-channel Scales (N)"]
        Z["Row Sums for Zero Point Compensation"]
        
        B --- W --- S --- Z
    end
```

Sources: [test/packing.cc:124-150](), [src/operators/fully-connected-nc.c:414-533]()

### Block-wise Quantization (QB4W)

Block-wise quantization divides input channels into blocks, each with its own scale:

```mermaid
flowchart TD
    subgraph "QB4W Packed Layout"
        B["Biases (N-aligned)"]
        W["4-bit Weights (N × K/2-aligned)"]
        S["Block Scales (N × Num_Blocks)"]
        Z["Row Sums by Block"]
        
        B --- W --- S --- Z
    end
```

Sources: [test/packing.cc:186-396](), [src/operators/fully-connected-nc.c:556-678]()

## Weights Caching Mechanism

XNNPACK includes a caching mechanism to avoid repacking the same weights multiple times:

```mermaid
flowchart TD
    N1["Operator Creation"] --> C1{"Weights\nAlready Cached?"}
    C1 -->|"Yes"| R1["Reuse Packed Weights"]
    C1 -->|"No"| P1["Pack Weights"]
    P1 --> I1["Insert into Cache"]
    I1 --> E1["Execute Operator"]
    R1 --> E1
```

The caching mechanism:
1. Uses a hash-based lookup to find previously packed weights
2. Reuses weights to avoid redundant packing
3. Works across different operators and subgraphs

Sources: [src/xnnpack/operator-utils.c:24-43](), [src/operators/convolution-nhwc.c:337-344](), [src/operators/fully-connected-nc.c:165-259]()

## Architecture-Specific Packing Optimizations

XNNPACK employs architecture-specific packing strategies to maximize performance on different hardware:

### ARM NEON Packing

```mermaid
flowchart LR
    subgraph "ARM NEON Packing"
        N1["Use NEON intrinsics\nfor vectorized packing"]
        N2["Optimize prefetching\nfor ARM cache hierarchy"]
        N3["Support specific ARM\nSIMD layouts"]
    end
```

Sources: [src/x32-packw/neon.c.in:16-18](), [scripts/generate-x32-packw.sh:32-52]()

### x86 SSE/AVX Packing

```mermaid
flowchart LR
    subgraph "x86 SSE/AVX Packing"
        X1["Use SSE/AVX intrinsics\nfor vectorized packing"]
        X2["Align to specific x86\ncache line sizes"]
        X3["Support different\ninstruction set extensions"]
    end
```

Sources: [scripts/generate-x32-packw.sh:57-74](), [test/x32-packw.cc:44-97]()

### WebAssembly SIMD Packing

```mermaid
flowchart LR
    subgraph "WebAssembly SIMD Packing"
        W1["Use WASM SIMD\nintrinsics when available"]
        W2["Fallback to scalar code\nwhen SIMD unavailable"]
        W3["Balance between code size\nand performance"]
    end
```

## Integration with Operators

Weights packing is tightly integrated with XNNPACK's operator system:

```mermaid
flowchart TD
    subgraph "Operator Creation Process"
        C1["Create Operator"] --> D1["Determine Optimal Kernel"]
        D1 --> P1["Pack Weights"]
        P1 --> S1["Setup Operator Structure"]
    end
    
    subgraph "Operator Execution"
        S1 --> E1["Execute Operator"]
        E1 --> A1["Access Packed Weights"]
        A1 --> C2["Compute with Microkernel"]
    end
```

The operator creation process:
1. Determines the optimal microkernel based on hardware and operation
2. Selects corresponding packing parameters (NR, KR, SR)
3. Packs weights according to these parameters
4. Sets up the operator structure with the packed weights

Sources: [src/operators/convolution-nhwc.c:410-679](), [src/operators/fully-connected-nc.c:38-292]()

## Testing and Benchmarking

XNNPACK includes extensive testing and benchmarking infrastructure for weight packing:

```mermaid
flowchart TD
    subgraph "Weight Packing Testing"
        T1["Unit Tests\nfor correctness"] --> T2["Architecture-specific\ntests"]
        T2 --> T3["Edge case tests\n(various dimensions)"]
    end
    
    subgraph "Weight Packing Benchmarking"
        B1["Performance\nmeasurement"] --> B2["Compare different\npacking strategies"]
        B2 --> B3["Architecture-specific\nbenchmarks"]
    end
```

Sources: [test/packing.cc:1-396](), [test/x32-packw.cc:1-253](), [bench/x32-packw.cc:1-41]()

## Conclusion

Weight packing is a fundamental optimization technique in XNNPACK that significantly impacts inference performance. By transforming weights into architecture-optimized memory layouts, XNNPACK achieves high computational efficiency across a wide range of devices and neural network operations.

The packing system is:
- Flexible enough to support various data types and quantization schemes
- Optimized for different hardware architectures
- Integrated with a caching mechanism for efficiency
- Tailored to different neural network operations

Sources: [src/xnnpack/pack.h:1-116](), [src/operators/convolution-nhwc.c:40-122]()

---

# Page: Code Generation System

# Code Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/f32-gemm-minmax.cc](bench/f32-gemm-minmax.cc)
- [bench/f32-gemm.cc](bench/f32-gemm.cc)
- [bench/f32-igemm.cc](bench/f32-igemm.cc)
- [bench/packw-benchmark.h](bench/packw-benchmark.h)
- [bench/x16-packw.cc](bench/x16-packw.cc)
- [bench/x32-packw.cc](bench/x32-packw.cc)
- [bench/x8-packw.cc](bench/x8-packw.cc)
- [scripts/generate-f32-gemm.sh](scripts/generate-f32-gemm.sh)
- [scripts/generate-f32-igemm.sh](scripts/generate-f32-igemm.sh)
- [scripts/generate-x16-packw.sh](scripts/generate-x16-packw.sh)
- [scripts/generate-x32-packw.sh](scripts/generate-x32-packw.sh)
- [src/x16-packw/avx.c.in](src/x16-packw/avx.c.in)
- [src/x32-packw/NR2-neon.c.in](src/x32-packw/NR2-neon.c.in)
- [src/x32-packw/gen/x32-packw-x2-gemm-gio-scalar.c](src/x32-packw/gen/x32-packw-x2-gemm-gio-scalar.c)
- [src/x32-packw/neon.c.in](src/x32-packw/neon.c.in)
- [src/x32-packw/scalar.c.in](src/x32-packw/scalar.c.in)
- [src/x32-packw/x32-packw.h](src/x32-packw/x32-packw.h)
- [src/xnnpack/packw.h](src/xnnpack/packw.h)
- [test/f32-gemm-minmax-2.cc](test/f32-gemm-minmax-2.cc)
- [test/f32-gemm-minmax.cc](test/f32-gemm-minmax.cc)
- [test/f32-gemm-minmax.yaml](test/f32-gemm-minmax.yaml)
- [test/f32-igemm-minmax-2.cc](test/f32-igemm-minmax-2.cc)
- [test/f32-igemm-minmax.cc](test/f32-igemm-minmax.cc)
- [test/f32-igemm-minmax.yaml](test/f32-igemm-minmax.yaml)
- [test/packw-microkernel-tester.h](test/packw-microkernel-tester.h)
- [test/x16-packw.cc](test/x16-packw.cc)
- [test/x32-packw.cc](test/x32-packw.cc)
- [test/x8-packw.cc](test/x8-packw.cc)

</details>



The XNNPACK Code Generation System is responsible for creating optimized microkernel implementations across multiple architectures, instruction sets, and parameter configurations. Rather than manually writing thousands of specialized microkernel variants, XNNPACK uses a template-based approach to generate these implementations automatically, ensuring consistency while maximizing performance across diverse hardware platforms.

## Overview

XNNPACK relies heavily on code generation to support its wide range of optimized implementations. The code generation system uses template files (with `.c.in` or `.S.in` extensions) that contain parameterized code with special directives. Generation scripts specify various parameter combinations, and a tool called `xngen` processes these templates to produce the final C or assembly implementations.

```mermaid
flowchart TD
    subgraph "Code Generation System"
        T["Template Files<br>(.c.in, .S.in)"] --> G["Generation Scripts<br>(generate-*.sh)"]
        G --> X["Code Generator<br>(xngen)"]
        P["Parameters<br>(MR, NR, ARCH, etc.)"] --> X
        X --> C["Generated Code<br>(.c, .S files)"]
    end
    
    C --> B["Build System"]
    C --> Test["Testing Framework"]
    C --> Bench["Benchmarking System"]
```

Sources: [scripts/generate-f32-gemm.sh:1-9](), [scripts/generate-f32-igemm.sh:1-9](), [scripts/generate-x32-packw.sh:1-9]()

## Generation Components

### Template Files

Template files serve as the foundation of the code generation system. They contain parameterized code with special directives that control how the code is generated based on input parameters.

```mermaid
flowchart LR
    subgraph "Template File Components"
        direction TB
        A["Parameter Assertions<br>($assert statements)"] --> T["Template File"]
        V["Variable Definitions<br>($ABC = ...)"] --> T
        C["Conditional Logic<br>($if/$else blocks)"] --> T
        L["Loops<br>($for statements)"] --> T
        S["String Substitution<br>(${VARIABLE})"] --> T
    end
```

Sources: [src/x32-packw/neon.c.in:1-25](), [src/x32-packw/scalar.c.in:1-10]()

### Template Parameters

Parameters control various aspects of the generated code, including:

| Parameter Type | Examples | Description |
|----------------|----------|-------------|
| Microkernel Shape | MR, NR, KR, SR | Matrix dimensions and blocking factors |
| Data Type | F32, QS8, QU8 | Data type for the operation |
| Architecture | ARM, x86, WASM | Target architecture |
| Instruction Set | NEON, AVX, SSE | SIMD instruction set to use |
| Activation Function | MINMAX, RELU, LINEAR | Activation function to apply |
| Memory Access | LD64, LD128 | Load pattern and memory access strategy |
| Optimization | PREFETCH, ACC2, ACC4 | Additional optimization techniques |

Sources: [scripts/generate-f32-gemm.sh:9-37](), [scripts/generate-f32-igemm.sh:9-33](), [scripts/generate-x32-packw.sh:9-22]()

## Code Generation Workflow

The code generation process follows a structured workflow from templates to compiled code:

```mermaid
flowchart TD
    T1["Template Files<br>(.c.in, .S.in)"] --> S["Shell Scripts<br>(generate-*.sh)"]
    S --> |"Invokes with parameters"| X["xngen Tool"]
    X --> |"Processes templates"| G["Generated Files<br>(.c, .S)"]
    G --> |"Compiled during build"| O["Object Files<br>(.o)"]
    O --> L["XNNPACK Library"]
    
    subgraph "Parameters"
        P1["Architecture<br>(ARM, x86, WASM)"]
        P2["Data Type<br>(F32, QS8, QU8)"]
        P3["Matrix Dimensions<br>(MR, NR, KR)"]
        P4["Optimization Flags<br>(FMA, PREFETCH)"]
    end
    
    P1 & P2 & P3 & P4 --> S
```

Sources: [scripts/generate-f32-gemm.sh:1-100](), [bench/f32-gemm.cc:35-108]()

### Generation Scripts

Generation scripts (e.g., `generate-f32-gemm.sh`) define parameter combinations and invoke the code generator for each combination. They are organized by operation type and data type.

Example invocation from a generation script:

```
tools/xngen src/f32-gemm/scalar.c.in \
    -D MR=1 -D NR=4 -D WASM=0 -D INC=0 -D ACTIVATION=MINMAX -D DATATYPE=F32 \
    -o src/f32-gemm/gen/f32-gemm-1x4-minmax-scalar.c
```

This generates a scalar implementation of GEMM with a 1x4 tile size, using MINMAX activation and F32 data type.

Sources: [scripts/generate-f32-gemm.sh:9-42](), [scripts/generate-f32-igemm.sh:9-33]()

## Generated Microkernel Types

XNNPACK generates several types of microkernels to support various operations and optimization strategies:

### GEMM Microkernels

General Matrix Multiplication microkernels are the core compute primitives in XNNPACK, used for fully-connected layers and as building blocks for other operations.

```mermaid
graph TD
    subgraph "GEMM Microkernel Variants"
        Scalar["Scalar Implementations<br>f32-gemm-*x*-scalar.c"]
        SIMD["SIMD Implementations<br>f32-gemm-*x*-neon/avx/sse.c"]
        ASM["Assembly Implementations<br>f32-gemm-*x*-aarch64/x86.S"]
    end
    
    Scalar & SIMD & ASM --> Uses["Used in<br>Matrix Multiplication<br>Fully Connected Layers"]
```

Sources: [scripts/generate-f32-gemm.sh:8-42](), [bench/f32-gemm.cc:36-108]()

### IGEMM Microkernels

Indirect GEMM microkernels are used primarily for convolution operations, where the input data is accessed indirectly through pointers.

```mermaid
graph TD
    subgraph "IGEMM Microkernel Variants"
        Scalar["Scalar Implementations<br>f32-igemm-*x*-scalar.c"]
        SIMD["SIMD Implementations<br>f32-igemm-*x*-neon/avx/sse.c"]
        ASM["Assembly Implementations<br>f32-igemm-*x*-aarch64/x86.S"]
    end
    
    Scalar & SIMD & ASM --> Uses["Used in<br>Convolution Operations"]
```

Sources: [scripts/generate-f32-igemm.sh:8-33](), [bench/f32-igemm.cc:26-148]()

### Weight Packing Kernels

Weight packing kernels rearrange weights to optimize memory access patterns during computation.

```mermaid
graph TD
    subgraph "Weight Packing Variants"
        X32["32-bit Implementations<br>x32-packw-*.c"]
        X16["16-bit Implementations<br>x16-packw-*.c"]
        X8["8-bit Implementations<br>x8-packw-*.c"]
    end
    
    X32 & X16 & X8 --> Uses["Used for<br>Weight Preprocessing<br>Before Computation"]
```

Sources: [scripts/generate-x32-packw.sh:8-22](), [test/x32-packw.cc:16-38](), [test/packw-microkernel-tester.h:25-87]()

## Template Language Features

The template language used in XNNPACK's code generation system includes several key features:

### Assertions

Template assertions validate parameter combinations before code generation:

```
$assert NR >= 4
$assert NR % 4 == 0
$assert KBLOCK >= 4
```

### Conditional Logic

Conditional statements control inclusion of code blocks based on parameters:

```
$if PREFETCH:
  #include "src/xnnpack/prefetch.h"
$endif

$if FMA != 0:
  // FMA-specific code
$else:
  // Non-FMA code
$endif
```

### String Manipulation

Templates can manipulate strings and use variables in string contexts:

```
$ABC = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
$IFWHILE = "if" if KBLOCK==8 else "while"
```

### Parameter Substitution

Parameters are substituted directly into the code:

```
void xnn_f32_gemm_minmax_ukernel_${MR}x${NR}__${IMPLEMENTATION}(
  size_t mr,
  size_t nc,
  size_t kc,
  const float* a,
  size_t a_stride,
  const float* w,
  float* c,
  size_t cm_stride,
  size_t cn_stride,
  const union xnn_f32_minmax_params params[restrict XNN_MIN_ELEMENTS(1)]) 
```

Sources: [src/x32-packw/neon.c.in:6-24]()

## Integration with Testing and Benchmarking

The generated code is automatically integrated with XNNPACK's testing and benchmarking frameworks.

```mermaid
flowchart TD
    G["Generated Microkernels"] --> T["Testing Framework"]
    G --> B["Benchmarking System"]
    
    subgraph "Testing"
        T --> UT["Unit Tests<br>test/*.cc"]
        UT --> TV["Tests Verify<br>Correctness"]
    end
    
    subgraph "Benchmarking"
        B --> BM["Benchmarks<br>bench/*.cc"]
        BM --> BP["Performance<br>Measurement"]
    end
```

### Testing

Each generated microkernel is automatically tested with a comprehensive set of test cases that verify correctness across various input configurations, ensuring that all generated variants work correctly.

Sources: [test/f32-gemm-minmax.cc:16-41](), [test/f32-igemm-minmax.cc:16-41](), [test/x32-packw.cc:16-38]()

### Benchmarking

The benchmarking framework measures the performance of each generated microkernel, allowing developers to compare different implementations and parameter choices.

Sources: [bench/f32-gemm.cc:36-108](), [bench/f32-igemm.cc:26-48](), [bench/x32-packw.cc:14-27]()

## Build System Integration

The code generation system is tightly integrated with XNNPACK's build system, which orchestrates the generation and compilation of microkernels.

```mermaid
flowchart TD
    S["Generation Scripts<br>scripts/generate-*.sh"] --> G["Generated Code<br>src/*/gen/*.c"]
    G --> B["Build Rules<br>BUILD.bazel/CMakeLists.txt"]
    B --> |"Compilation"| O["Object Files<br>.o"]
    O --> L["XNNPACK Library<br>libxnnpack.a"]
```

During the build process:

1. Generation scripts are executed to create microkernel implementations
2. Generated files are compiled according to build rules
3. Resulting object files are linked into the XNNPACK library

Sources: [bench/f32-gemm.cc:25-35](), [bench/x32-packw.cc:7-16]()

## Benefits of Code Generation

The code generation approach provides several key benefits:

1. **Maintainability**: Changes to algorithm structure need only be made in the template files, not in hundreds of individual implementations
2. **Consistency**: Ensures consistent implementation across different architectures and parameter sets
3. **Coverage**: Enables XNNPACK to support a wide range of architectures, data types, and optimization techniques
4. **Performance**: Allows fine-tuning of implementations for specific architectures and use cases
5. **Testability**: Makes it easier to systematically test all variants with automated test generation

By using code generation, XNNPACK achieves both high performance and broad hardware compatibility without the maintenance burden of writing thousands of specialized implementations by hand.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/on-pr-merge-to-master.yml](.github/workflows/on-pr-merge-to-master.yml)
- [bench/gemm-benchmark.h](bench/gemm-benchmark.h)
- [cmake/x64_arm64.toolchain](cmake/x64_arm64.toolchain)
- [scripts/build-windows-arm64.cmd](scripts/build-windows-arm64.cmd)
- [scripts/build-windows-x64.cmd](scripts/build-windows-x64.cmd)
- [scripts/build-windows-x86.cmd](scripts/build-windows-x86.cmd)
- [src/qs8-gemm/c4-hvx.c.in](src/qs8-gemm/c4-hvx.c.in)
- [src/qs8-igemm/c4-hvx.c.in](src/qs8-igemm/c4-hvx.c.in)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-1x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-1x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-4x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-4x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-8x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-8x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-1x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-1x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-4x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-4x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-8x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-8x32c4-minmax-fp32-hvx.c)
- [src/xnnpack/simd/f16-avx512fp16.h](src/xnnpack/simd/f16-avx512fp16.h)
- [src/xnnpack/simd/f16-neonfp16arith.h](src/xnnpack/simd/f16-neonfp16arith.h)
- [src/xnnpack/simd/f16-scalar.h](src/xnnpack/simd/f16-scalar.h)
- [src/xnnpack/simd/f32-avx.h](src/xnnpack/simd/f32-avx.h)
- [src/xnnpack/simd/f32-avx2.h](src/xnnpack/simd/f32-avx2.h)
- [src/xnnpack/simd/f32-fma3.h](src/xnnpack/simd/f32-fma3.h)
- [test/gemm-microkernel-tester.cc](test/gemm-microkernel-tester.cc)
- [test/gemm-microkernel-tester.h](test/gemm-microkernel-tester.h)
- [test/simd/f16-simd-avx512fp16.cc](test/simd/f16-simd-avx512fp16.cc)
- [test/simd/f16-simd-neonfp16arith.cc](test/simd/f16-simd-neonfp16arith.cc)
- [test/simd/f16-simd-scalar.cc](test/simd/f16-simd-scalar.cc)
- [test/simd/f16-simd.cc.in](test/simd/f16-simd.cc.in)
- [test/simd/f32-simd.cc](test/simd/f32-simd.cc)
- [tools/generate-gemm-test.py](tools/generate-gemm-test.py)

</details>



This page documents the comprehensive testing framework used within XNNPACK to ensure correctness and performance across different platforms, architectures, and data types. The testing framework is designed to validate the various neural network operators implemented in XNNPACK, with particular emphasis on the microkernel implementations that provide architecture-specific optimizations.

## Overview of the Testing Framework

XNNPACK's testing framework is built around two key components:
1. **Test generators** - Python scripts that create parametrized C++ test files
2. **Test harnesses** - C++ classes that perform thorough validation of operator implementations

The framework is integrated with both GitHub Actions for continuous integration and local test runners to ensure correctness across a wide range of platforms, from mobile ARM devices to x86 servers.

```mermaid
flowchart TD
    subgraph "Test Generation"
        PY["Python Generators\n(tools/*.py)"] --> |"Generate"| TEST["Generated Test Files\n(test/*.cc)"]
    end
    
    subgraph "Test Execution"
        TEST --> |"Compile and Run"| RESULT["Test Results"]
        TESTER["Test Harnesses\n(test/*-tester.h)"] --> TEST
    end
    
    subgraph "Build & CI System"
        CI["GitHub Actions\n(.github/workflows)"] --> |"Triggers"| BUILD["Build System\n(CMake/Bazel)"]
        BUILD --> |"Executes"| TEST
    end
    
    subgraph "Architecture Support"
        CPU["CPU Architecture Detection"] --> TEST
        ISA["Instruction Set\nAvailability Checks"] --> TEST
    end
```

Sources:
- [.github/workflows/build.yml:1-586]()
- [tools/generate-gemm-test.py:1-690]()
- [test/gemm-microkernel-tester.h:1-519]()

## Test Generation System

XNNPACK uses Python scripts to automatically generate test files. These generators create comprehensive test suites that cover a wide range of parameters and edge cases for each operator implementation.

```mermaid
flowchart LR
    subgraph "Test Generation System"
        SP["Template Specs\n(YAML Files)"] --> GEN["Generator Script\n(tools/generate-*.py)"]
        TEMPL["Code Templates\n(*.cc.in)"] --> GEN
        
        GEN --> |"Generate"| TEST["Generated Tests\n(test/*.cc)"]
        
        GEN --> |"Generate"| BENCH["Generated Benchmarks\n(bench/*.cc)"]
    end
    
    subgraph "Test Parameters"
        PARAMS["Test Parameters:\n- Matrix Dimensions\n- Data Types\n- Kernel Sizes\n- Edge Cases"] --> GEN
    end
```

The test generation process typically involves:

1. Template specifications in YAML format
2. Code templates with parametrization placeholders
3. Python generator scripts that combine the above to create test files

For example, the GEMM test generator creates tests for different:
- Matrix dimensions (M, N, K)
- Block sizes and kernel dimensions
- Data types (fp32, fp16, int8, etc.)
- Quantization parameters
- Activation functions

Sources:
- [tools/generate-gemm-test.py:1-600]()
- [src/qs8-gemm/c4-hvx.c.in:1-62]()

### Example of Test Generation

The GEMM test generator creates comprehensive test cases for each microkernel implementation:

```python
# Example of how test cases are created (simplified)
gemm_tests.push_back(GemmTestParams(
    "k_eq_" + kbs,                 # Test name
    tester.clone()                 # Clone the tester
        .m(mr).n(nr).k(k_block)    # Set dimensions
        .b_zero_point(8)           # Set quantization parameters
    , test_func, isa_check));      # Set test function and ISA check
```

This approach ensures consistent test coverage across all implementations.

Sources:
- [tools/generate-gemm-test.py:144-152]()
- [tools/generate-gemm-test.py:166-176]()

## Microkernel Testing Architecture

XNNPACK's microkernel testing is centered around specialized tester classes like `GemmMicrokernelTester`, which provide a structured way to validate each implementation against a reference.

```mermaid
classDiagram
    class GemmMicrokernelTester {
        +size_t mr()
        +size_t nr()
        +size_t kr()
        +size_t m()
        +size_t n()
        +size_t k()
        +Test(gemm_ukernel_fn, init_params, pack)
        -Generate reference outputs()
        -Compare results()
    }
    
    class GemmTest {
        +SetUp()
        +Test()
    }
    
    class GemmTestParams {
        +std::string test_name
        +GemmMicrokernelTester tester
        +std::function test_func
        +std::function isa_check
    }
    
    GemmTest --> GemmTestParams : uses
    GemmTestParams --> GemmMicrokernelTester : contains
```

The microkernel testing workflow generally follows these steps:

1. Setup test parameters (dimensions, data types, etc.)
2. Generate input data (using controlled random generation)
3. Run the reference implementation to get "expected" results
4. Run the optimized implementation being tested
5. Compare results and validate within tolerance limits

Sources:
- [test/gemm-microkernel-tester.h:28-386]()
- [test/gemm-microkernel-tester.cc:29-96]()

## Test Execution Process

When a test is executed, it goes through a comprehensive verification process:

```mermaid
flowchart TD
    subgraph "Test Execution Process"
        SETUP["Setup Test Parameters"] --> GEN["Generate Input Data"]
        GEN --> REF["Run Reference Implementation"]
        GEN --> OPT["Run Optimized Implementation"]
        REF --> COMP["Compare Results"]
        OPT --> COMP
        COMP --> |"Within Tolerance?"| PASS["Pass"]
        COMP --> |"Exceeds Tolerance?"| FAIL["Fail"]
    end
    
    subgraph "Input Generation"
        RAND["Controlled Random Generation\n(ReplicableRandomDevice)"] --> |"Feeds"| GEN
    end
    
    subgraph "Result Verification"
        TOL["Tolerance Calculation\nBased on Computation Complexity"] --> COMP
    end
```

The testing framework applies appropriate tolerances based on:
- The numerical precision of the data type
- The complexity of the computation
- The specific architectural features (e.g., FMA operations)

Sources:
- [test/gemm-microkernel-tester.cc:98-113]()
- [test/gemm-microkernel-tester.cc:123-296]()

### Testing Data Generation

XNNPACK uses controlled random data generation to thoroughly test implementations:

```cpp
// Example of input data generation (simplified)
xnnpack::ReplicableRandomDevice rng;
auto f32rng = std::bind(std::uniform_real_distribution<float>(-1.f, 1.f),
                         std::ref(rng));
std::generate(input.begin(), input.end(), std::ref(f32rng));
```

The framework uses `ReplicableRandomDevice` to ensure that tests are reproducible while still covering a wide range of input values.

Sources:
- [test/gemm-microkernel-tester.cc:128-131]()
- [test/gemm-microkernel-tester.cc:331-334]()

## Cross-Platform Testing Infrastructure

XNNPACK's testing framework runs on a wide variety of platforms and architectures through GitHub Actions:

```mermaid
flowchart TD
    subgraph "Cross-Platform Testing"
        GHA["GitHub Actions"] --> |"Builds & Tests"| PLAT["Multiple Platforms"]
        
        PLAT --> X86["x86/x64\n(Windows/Linux/macOS)"]
        PLAT --> ARM["ARM\n(32/64-bit)"]
        PLAT --> RISCV["RISC-V"]
        PLAT --> ANDROID["Android"]
        PLAT --> IOS["iOS"]
        
        subgraph "Build Systems"
            CMAKE["CMake"] --> |"Builds"| TESTS["Test Executables"]
            BAZEL["Bazel"] --> |"Builds"| TESTS
        end
        
        X86 & ARM & RISCV & ANDROID & IOS --> |"Run"| TESTS
    end
```

Each platform runs tests for the relevant architecture-specific implementations:

| Platform | Architectures Tested | Examples |
|----------|----------------------|----------|
| Linux x86_64 | x86, x86_64, SSE, AVX, AVX2, AVX512 | cmake-linux-x86_64, bazel-linux-x86_64-clang-18 |
| Linux ARM | AArch32, AArch64, NEON, SVE | cmake-linux-aarch64, cmake-linux-armhf |
| Windows | x86, x64, ARM64 | cmake-windows-x64, cmake-windows-arm64 |
| Android | ARM32, ARM64, x86 | cmake-android |
| iOS | ARM64, x86_64 simulator | cmake-ios-arm64, cmake-ios-x86_64 |
| RISC-V | RV64GC, Vector extensions | cmake-linux-riscv64, cmake-linux-riscv64-rvv |

Sources:
- [.github/workflows/build.yml:22-75]()
- [.github/workflows/build.yml:106-189]()
- [.github/workflows/build.yml:274-307]()

## Microkernel Test Implementation

The actual test implementations thoroughly verify microkernels by comparing against reference implementations:

```mermaid
flowchart TD
    subgraph "Microkernel Test Process"
        PARAMS["Set Test Parameters"] --> BUFFER["Allocate Buffers"]
        BUFFER --> GENIN["Generate Inputs"]
        GENIN --> PACKW["Pack Weights\n(if needed)"]
        PACKW --> REFCOMP["Compute Reference Output"]
        REFCOMP --> RUNMK["Run Microkernel Implementation"]
        RUNMK --> VERIFY["Verify Results\nWithin Tolerance"]
    end
    
    subgraph "Tolerance Handling"
        PREC["Numerical Precision"] --> TOL["Tolerance Calculation"]
        DEPTH["Computation Depth"] --> TOL
        TOL --> VERIFY
    end
```

For example, in GEMM testing:

1. Matrices A, B, and output buffer C are allocated
2. Random input values are generated
3. Weights are packed in the format expected by the microkernel
4. Reference computation performs the matrix multiplication
5. The microkernel is executed with the same input
6. Results are compared within appropriate tolerance

Sources:
- [test/gemm-microkernel-tester.cc:470-570]()
- [test/gemm-microkernel-tester.cc:123-296]()

### Testing Parameter Variations

Tests systematically vary parameters to ensure comprehensive coverage:

```cpp
// Example of parameter variations in test generation
gemm_tests.push_back(GemmTestParams(
    "k_eq_" + kbs + "_subtile",      // Test name for small dimensions
    tester.clone()
        .k(k_block)                  // Fixed K dimension
        .b_zero_point(8)             // Fixed quantization parameter
    , test_func, isa_check)
    .loop_n(1, nr)                   // Loop N from 1 to nr
    .loop_m(1, mr));                 // Loop M from 1 to mr
```

Common parameter variations include:
- Input/output dimensions (particularly handling edge cases)
- Stride values for memory layout testing
- Zero points for quantized operations
- Activation min/max values

Sources:
- [tools/generate-gemm-test.py:166-176]()
- [tools/generate-gemm-test.py:187-196]()
- [tools/generate-gemm-test.py:293-304]()

## Instruction Set Architecture Testing

The framework includes mechanisms to detect available instruction sets and appropriately skip tests on unsupported platforms:

```cpp
// Example of ISA check in test execution
if (params.isa_check) {
  params.isa_check();
  if (IsSkipped()) {
    return;
  }
}
```

This ensures that architecture-specific optimizations are only tested on platforms that support them.

Sources:
- [test/gemm-microkernel-tester.cc:35-40]()
- [tools/generate-gemm-test.py:617-622]()

## Integration with CI/CD

XNNPACK's testing framework is deeply integrated with the CI/CD pipeline through GitHub Actions:

```mermaid
flowchart LR
    subgraph "CI/CD Integration"
        PR["Pull Request"] --> GHWF["GitHub Workflow\n(.github/workflows)"]
        GHWF --> |"Triggers"| TEST["Run Tests"]
        TEST --> |"Success"| MERGE["Can Merge"]
        TEST --> |"Failure"| FIX["Needs Fix"]
        
        MERGE --> MASTER["Merge to Master"]
        MASTER --> CACHE["Update Build Caches\n(on-pr-merge-to-master.yml)"]
    end
```

The testing framework runs on every pull request and updates build caches on merges to master.

Sources:
- [.github/workflows/build.yml:1-586]()
- [.github/workflows/on-pr-merge-to-master.yml:1-14]()

## Benchmarking Integration

The testing framework is closely tied to the benchmarking system, which uses the same infrastructure to measure performance:

```cpp
void GEMMBenchmark(benchmark::State& state, xnn_qs8_gemm_minmax_ukernel_fn gemm,
                   xnn_init_qs8_conv_minmax_params_fn init_params,
                   xnn_pack_qs8_gemm_fn pack, size_t mr, size_t nr, size_t kr,
                   size_t sr, benchmark::utils::IsaCheckFunction isa_check);
```

Test generators often create both test and benchmark files from the same template.

Sources:
- [bench/gemm-benchmark.h:22-26]()
- [tools/generate-gemm-test.py:87-112]()

## Conclusion

XNNPACK's testing framework provides comprehensive validation of neural network operators across many platforms and architectures. It combines:

1. Automated test generation to ensure consistent test coverage
2. Thorough parameter space exploration to catch edge cases
3. Cross-platform execution to validate architecture-specific optimizations
4. Precise tolerance handling for different numerical precisions
5. Deep integration with CI/CD to prevent regressions

This framework is essential for maintaining the high performance and correctness guarantees of XNNPACK across its supported platforms.

---

# Page: Benchmarking System

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/f32-gemm-minmax.cc](bench/f32-gemm-minmax.cc)
- [bench/f32-gemm.cc](bench/f32-gemm.cc)
- [bench/f32-igemm.cc](bench/f32-igemm.cc)
- [bench/utils.cc](bench/utils.cc)
- [bench/utils.h](bench/utils.h)
- [scripts/generate-f32-gemm.sh](scripts/generate-f32-gemm.sh)
- [scripts/generate-f32-igemm.sh](scripts/generate-f32-igemm.sh)
- [src/configs/hardware-config.c](src/configs/hardware-config.c)
- [src/xnnpack/hardware-config.h](src/xnnpack/hardware-config.h)
- [src/xnnpack/isa-checks.h](src/xnnpack/isa-checks.h)
- [test/f32-gemm-minmax-2.cc](test/f32-gemm-minmax-2.cc)
- [test/f32-gemm-minmax.cc](test/f32-gemm-minmax.cc)
- [test/f32-gemm-minmax.yaml](test/f32-gemm-minmax.yaml)
- [test/f32-igemm-minmax-2.cc](test/f32-igemm-minmax-2.cc)
- [test/f32-igemm-minmax.cc](test/f32-igemm-minmax.cc)
- [test/f32-igemm-minmax.yaml](test/f32-igemm-minmax.yaml)
- [tools/update-microkernels.py](tools/update-microkernels.py)
- [tools/xnncommon.py](tools/xnncommon.py)

</details>



## Purpose and Scope

The benchmarking system in XNNPACK is designed to measure the performance of neural network operators across different hardware architectures and implementation strategies. It provides a framework for controlling testing conditions, measuring execution time, and calculating performance metrics such as FLOPS (floating-point operations per second). This page focuses on the architecture and usage of the benchmarking infrastructure; for information about specific operator implementations, see the [Operator System](#4) section.

## Overview of the Benchmarking Architecture

The XNNPACK benchmarking system builds on top of the Google Benchmark library while adding neural network-specific functionality for measuring operator performance in controlled environments. The system includes mechanisms for hardware detection, cache control, and performance measurement.

```mermaid
flowchart TD
    subgraph "Benchmark Setup"
        A1["Command-line Arguments"]
        A2["Hardware Detection"]
        A3["Memory Allocation"]
        A4["Data Initialization"]
    end
    
    subgraph "Execution"
        B1["Cache Control"]
        B2["Microkernel Execution"]
        B3["Timing Measurement"]
    end
    
    subgraph "Reporting"
        C1["Performance Metrics"]
        C2["CPU Frequency"]
        C3["FLOPS Calculation"]
    end
    
    A1 --> A2 --> A3 --> A4
    A4 --> B1 --> B2 --> B3
    B3 --> C1 --> C2 --> C3
```

Sources: [bench/f32-gemm.cc:36-108](), [bench/utils.cc:106-150](), [bench/utils.h:17-40]()

## Core Components

### 1. Benchmark Initialization and Configuration

The benchmarking system supports various configuration options through command-line arguments:

```mermaid
classDiagram
    class BenchmarkConfig {
        int FLAGS_num_threads
        int FLAGS_batch_size
        uint32_t FLAGS_xnn_runtime_flags
        uint32_t FLAGS_benchmark_min_iters
        ProcessArgs()
        DisableDenormals()
    }
```

These options are processed using the `ProcessArgs` function, which parses command-line arguments to configure the benchmarking environment.

Sources: [bench/utils.cc:36-41](), [bench/utils.cc:106-150](), [bench/utils.h:17-40]()

### 2. Hardware Detection and ISA Checks

The benchmarking system detects hardware capabilities to ensure benchmarks run only on supported architectures:

```mermaid
flowchart TD
    subgraph "Hardware Configuration"
        HC["hardware_config"]
        ISA["ISA Detection"]
    end
    
    subgraph "Architecture-Specific Tests"
        A1["ARM Tests"]
        A2["x86 Tests"]
        A3["RISC-V Tests"]
        A4["WASM Tests"]
    end
    
    ISA --> HC
    HC --> A1 & A2 & A3 & A4
```

The system uses a variety of ISA check functions to determine whether specific CPU features are available:

| Function | Architecture | Feature |
|----------|-------------|---------|
| `CheckNEON` | ARM/ARM64 | NEON SIMD |
| `CheckNEONFMA` | ARM/ARM64 | NEON FMA |
| `CheckAVX2` | x86/x86-64 | AVX2 |
| `CheckAVX512F` | x86/x86-64 | AVX-512F |
| `CheckRVV` | RISC-V | Vector Extension |

Sources: [bench/utils.cc:261-553](), [src/configs/hardware-config.c:71-243](), [src/xnnpack/hardware-config.h:19-39]()

### 3. Cache Control Mechanisms

To ensure consistent and accurate performance measurements, the benchmarking system implements various cache control mechanisms:

```mermaid
flowchart LR
    subgraph "Cache Control"
        P1["PrefetchToL1()"]
        W1["WipeCache()"]
        W2["WipePthreadpoolL2Caches()"]
    end
    
    B["Benchmark State"] --> P1
    B --> W1
    B --> W2
    
    P1 --> E["Execution"]
    W1 --> E
    W2 --> E
```

These functions ensure that data is in the expected state before timing measurements, controlling for cache effects that could skew results.

Sources: [bench/utils.cc:152-191](), [bench/f32-gemm.cc:80-89]()

## Benchmark Implementation

### Operation-Specific Benchmark Functions

The benchmarking system provides specialized functions for different operations:

1. **GEMM Benchmarks**
   - `GEMMBenchmark`: Benchmarks general matrix multiplication
   - `GEMMGoiBenchmark`: Benchmarks GEMM with grouped output-input layout
   - `PPMM1PBenchmark` and `PPMM2PBenchmark`: Benchmarks packed matrix multiplication

2. **IGEMM Benchmarks**
   - `f32_igemm`: Benchmarks indirect GEMM (used for convolutions)

Each benchmark function follows a similar pattern:

```mermaid
sequenceDiagram
    participant BS as Benchmark State
    participant Setup as Setup Phase
    participant Timing as Timing Phase
    participant Report as Reporting
    
    BS->>Setup: Initialize memory & parameters
    Setup->>Setup: Generate random input data
    Setup->>Setup: Pack weights
    loop For each iteration
        BS->>Timing: PauseTiming()
        Timing->>Timing: Control cache state
        BS->>Timing: ResumeTiming()
        Timing->>Timing: Execute operation
    end
    Timing->>Report: Calculate metrics
    Report->>BS: Report FLOPS
```

Sources: [bench/f32-gemm.cc:36-108](), [bench/f32-gemm.cc:110-173](), [bench/f32-igemm.cc:26-148]()

### Memory Management and Data Organization

The benchmarking system uses careful memory management to control for cache effects:

```mermaid
flowchart TD
    subgraph "Buffer Management"
        B1["Input Buffer (a)"]
        B2["Weight Buffer (w)"]
        B3["Output Buffer (c)"]
        B4["Circular Buffers"]
    end
    
    B1 --> P["Prefetch to L1"]
    B2 --> CB["Control Buffer Index"]
    B3 --> CB
    
    P --> E["Execution"]
    B4 --> E
    CB --> E
```

Key techniques include:
- Using circular buffers larger than cache size to ensure predictable cache behavior
- Prefetching input data to L1 cache
- Explicit control of buffer indices to manage cache state

Sources: [bench/f32-gemm.cc:56-73](), [bench/f32-gemm.cc:80-89](), [bench/f32-igemm.cc:71-113]()

## Performance Metrics and Reporting

The benchmarking system reports several key metrics:

1. **FLOPS (Floating-Point Operations Per Second)**
   - Calculated based on the operation dimensions and iterations
   - Reported as a rate using Google Benchmark's Counter

2. **CPU Frequency**
   - Detected at runtime to correlate with performance
   - Helps normalize results across different hardware

Example from f32-gemm.cc:
```
state.counters["FLOPS"] =
    benchmark::Counter(uint64_t(state.iterations()) * 2 * mc * nc * kc,
                       benchmark::Counter::kIsRate);
```

Sources: [bench/f32-gemm.cc:105-107](), [bench/f32-igemm.cc:143-147](), [bench/utils.cc:224-243]()

## Benchmark Registration and Execution

Benchmarks are registered using macros that expand to Google Benchmark registration:

```mermaid
flowchart LR
    subgraph "Benchmark Registration"
        M1["BENCHMARK_GEMM Macro"]
        M2["BENCHMARK_CONV Macro"]
    end
    
    subgraph "Function Registration"
        R1["Register Function with Arguments"]
        R2["Apply Benchmark Arguments"]
    end
    
    M1 --> R1
    M2 --> R1
    R1 --> R2
    R2 --> E["Execute Benchmarks"]
```

The benchmarking system uses macros to simplify the registration of benchmark functions with different arguments, covering various dimensions, kernel sizes, and other parameters.

Sources: [bench/f32-gemm.cc:889-1004](), [bench/f32-igemm.cc:472-500]()

## Integration with Code Generation

The benchmarking system is tightly integrated with XNNPACK's code generation infrastructure:

```mermaid
flowchart TD
    subgraph "Code Generation"
        G1["Generate Microkernel Code"]
        G2["Generate Benchmark Code"]
    end
    
    subgraph "Benchmarking"
        B1["Benchmark Functions"]
        B2["Register Benchmarks"]
    end
    
    G1 --> G2 --> B1 --> B2
```

The benchmarking system tests microkernels generated by scripts like `generate-f32-gemm.sh`, enabling comprehensive performance evaluation of generated code.

Sources: [scripts/generate-f32-gemm.sh:1-214](), [scripts/generate-f32-igemm.sh:1-109]()

## Using the Benchmarking System

To use the benchmarking system:

1. **Build the benchmark executable**
   - Compile the specific benchmark you want to run

2. **Run with appropriate parameters**
   - Example: `./f32-gemm-bench --num_threads=1 --batch_size=1`

3. **Available parameters include:**
   - `--num_threads`: Number of threads to use (default: 1)
   - `--batch_size`: Batch size for operations (default: 1)
   - `--xnn_runtime_flags`: Runtime flags for XNNPACK
   - `--benchmark_min_iters`: Minimum number of iterations (default: 1)

4. **Interpret results**
   - Look at FLOPS measurements to compare different implementations
   - Consider CPU frequency when comparing across different hardware

Sources: [bench/utils.cc:106-150](), [bench/utils.h:17-40]()

## Conclusion

The XNNPACK benchmarking system provides a robust framework for measuring the performance of neural network operations across different architectures and implementations. By carefully controlling cache state, supporting various hardware architectures, and reporting detailed performance metrics, it enables accurate comparison of different optimization strategies and implementation choices.

The system's integration with code generation tools and comprehensive hardware detection capabilities make it a powerful tool for evaluating the performance characteristics of the XNNPACK library across its supported platforms.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cache.c](src/cache.c)
- [src/memory.c](src/memory.c)
- [src/xnnpack/allocator.h](src/xnnpack/allocator.h)
- [src/xnnpack/array-helpers.h](src/xnnpack/array-helpers.h)
- [src/xnnpack/cache.h](src/xnnpack/cache.h)
- [src/xnnpack/common.h](src/xnnpack/common.h)
- [src/xnnpack/memory.h](src/xnnpack/memory.h)
- [test/replicable_random_device.h](test/replicable_random_device.h)
- [test/weights-cache.cc](test/weights-cache.cc)

</details>



This document describes the specialized features in XNNPACK that enhance performance, memory efficiency, and platform adaptation. It covers the weights caching system, memory management strategies, and other optimization techniques. For information about the core runtime system, see [Core APIs and Runtime](#3).

## Weights Cache System

XNNPACK implements a sophisticated weights caching system that improves performance by reusing packed weights across multiple operations and invocations. This reduces redundant weight packing operations, which can be computationally expensive.

```mermaid
graph TD
    WC["xnn_internal_weights_cache"] --> XC["xnn_cache"]
    WC --> MX["xnn_mutex"]
    WC --> FS["finalization_state"]
    XC --> HT["Hash Table Buckets"]
    XC --> WB["xnn_weights_buffer"]
    WB --> MS["Memory Start Pointer"]
    WB --> SZ["Size"]
    WB --> CP["Capacity"]
    HT --> B1["Bucket 1"]
    HT --> B2["Bucket 2"]
    HT --> BN["Bucket N..."]
    B1 --> H["hash"]
    B1 --> OS["size"]
    B1 --> OF["offset"]
```

Sources: [src/cache.c:1-200](), [src/xnnpack/cache.h:1-80]()

### Cache Architecture

The weights cache consists of several key components:

1. **Memory Buffer** (`xnn_weights_buffer`): A contiguous memory region that stores packed weights.
2. **Hash Table**: A lookup mechanism that maps weight configurations to their offsets in the buffer.
3. **Mutex**: Ensures thread safety for cache operations.

The cache uses a hash-based lookup system with open addressing and linear probing to efficiently find previously cached weights.

```mermaid
flowchart LR
    subgraph "Cache Operations"
        Init["Initialize Cache\nxnn_internal_init_weights_cache_with_size"] --> Reserve["Reserve Space\nxnn_internal_reserve_space_in_weights_cache"]
        Reserve --> LookupInsert["Lookup or Insert\nxnn_internal_get_or_insert_weights_cache"]
        LookupInsert --> Finalize["Finalize Cache\nxnn_internal_finalize_weights_cache"]
        Finalize --> Release["Release Cache\nxnn_internal_release_weights_cache"]
    end
```

Sources: [src/cache.c:230-340](), [src/cache.c:340-440](), [src/xnnpack/cache.h:80-120]()

### Cache Initialization and Operation

To use the weights cache:

1. **Initialize**: Create a cache with a specified initial size
   ```c
   xnn_internal_init_weights_cache_with_size(&cache, XNN_DEFAULT_WEIGHTS_BUFFER_SIZE);
   ```

2. **Reserve Space**: Before inserting new weights, reserve space in the cache
   ```c
   void* ptr = xnn_internal_reserve_space_in_weights_cache(&cache, size);
   ```

3. **Insert/Lookup**: After packing weights, attempt to find them in cache or insert them
   ```c
   size_t offset = xnn_internal_get_or_insert_weights_cache(&cache, key, ptr, size);
   ```

4. **Finalize**: When done adding weights, finalize the cache to optimize memory usage
   ```c
   xnn_internal_finalize_weights_cache(&cache, finalization_kind);
   ```

5. **Release**: Free resources when cache is no longer needed
   ```c
   xnn_internal_release_weights_cache(&cache);
   ```

Sources: [test/weights-cache.cc:30-90](), [test/weights-cache.cc:330-375]()

### Cache Finalization Modes

The cache supports two finalization modes that control memory handling:

1. **Hard Finalization**: Aggressively releases unused memory and sets weights to read-only
   - No further insertions are allowed
   - Memory is compacted to minimal size
   - Hash table is released to save memory

2. **Soft Finalization**: Reserves some additional buffer space
   - Allows cache hits to be serviced
   - No new insertions allowed (cache misses rejected)
   - Maintains lookup structures

```mermaid
flowchart TD
    Start["Cache State\nNot Finalized"] --> Decision{"Finalization Kind?"}
    Decision -->|"Hard\nxnn_weights_cache_finalization_kind_hard"| Hard["Hard Finalized\n- Memory compacted\n- Hash table released\n- Read-only weights"]
    Decision -->|"Soft\nxnn_weights_cache_finalization_kind_soft"| Soft["Soft Finalized\n- Extra space reserved\n- Hash table kept\n- Cache hits possible"]
```

Sources: [src/cache.c:275-320](), [test/weights-cache.cc:330-410]()

### Thread Safety

The weights cache is thread-safe through the use of mutexes:

- The `xnn_mutex` protects all cache operations
- When reserving space, the mutex is locked
- The mutex is unlocked after weights are inserted or looked up
- Operations on a finalized cache handle thread safety appropriately

Sources: [src/cache.c:335-375](), [test/weights-cache.cc:265-330]()

## Memory Management System

XNNPACK implements a platform-agnostic memory management system that optimizes allocations based on the target platform and provides specialized features for neural network operations.

```mermaid
flowchart TD
    subgraph "Memory Management System"
        Init["Init System\nXNN_INIT_ONCE"] --> PageSize["Get Page Size"]
        Allocate["allocate_buffer"] --> A1["Windows: VirtualAlloc"]
        Allocate --> A2["Linux: mmap"]
        Allocate --> A3["QURT: qurt_malloc"]
        Allocate --> A4["Other: malloc"]
        Release["release_memory"] --> R1["Windows: VirtualFree"]
        Release --> R2["Linux: munmap"]
        Release --> R3["QURT: qurt_free"]
        Release --> R4["Other: free"]
        Resize["resize_buffer"] --> RS1["Linux: mremap"]
        Resize --> RS2["Other: allocate+copy+release"]
        ReleaseUnused["release_unused_memory"] --> RU1["Windows: VirtualFree(MEM_DECOMMIT)"]
        ReleaseUnused --> RU2["Linux: munmap partial"]
        Permission["set_memory_permission"] --> P1["Windows: VirtualProtect"]
        Permission --> P2["Linux: mprotect"]
    end
```

Sources: [src/memory.c:50-220](), [src/memory.c:220-266]()

### Platform-Specific Memory Allocation

XNNPACK uses different memory allocation strategies depending on the platform:

1. **Windows**: Uses `VirtualAlloc`/`VirtualFree` with page-aligned allocations
2. **Linux/Unix**: Uses `mmap`/`munmap` for efficient memory management
3. **QURT (Hexagon)**: Uses `qurt_malloc`/`qurt_free` for DSP platforms
4. **WebAssembly**: Uses standard allocation with platform limitations handled
5. **Other platforms**: Falls back to standard `malloc`/`free`

These different strategies enable XNNPACK to efficiently manage memory across a wide range of platforms while maintaining consistent behavior.

Sources: [src/memory.c:80-115](), [src/memory.c:115-140]()

### Memory Buffer Operations

Key memory operations for weights and code:

1. **Weights Buffer Allocation**: `xnn_allocate_weights_memory` creates a buffer with specified initial size
2. **Memory Reservation**: `xnn_reserve_weights_memory` ensures sufficient space is available
3. **Memory Finalization**: `xnn_finalize_weights_memory` optimizes memory usage and sets permissions
4. **Memory Release**: `xnn_release_weights_memory` frees all associated resources

```mermaid
sequenceDiagram
    participant App as Application
    participant Buffer as xnn_weights_buffer
    participant OS as OS Memory Services
    
    App->>Buffer: xnn_allocate_weights_memory(size)
    Buffer->>OS: allocate_buffer(page_aligned_size)
    App->>Buffer: xnn_reserve_weights_memory(needed_size)
    alt needs growth
        Buffer->>OS: resize_buffer(old, new_size)
    end
    App->>Buffer: Write weights
    App->>Buffer: xnn_finalize_weights_memory()
    Buffer->>OS: release_unused_memory()
    Buffer->>OS: set_memory_permission(read_only)
    App->>Buffer: xnn_release_weights_memory()
    Buffer->>OS: release_memory()
```

Sources: [src/memory.c:268-322](), [test/weights-cache.cc:125-165]()

### Memory Optimization Techniques

Several techniques are used to optimize memory usage:

1. **Page-Aligned Allocations**: All memory allocations are aligned to the system page size for efficiency
2. **Memory Resizing**: `resize_buffer` efficiently grows buffers, using `mremap` on Linux or allocation+copy on other platforms
3. **Unused Memory Release**: `release_unused_memory` reclaims memory that's no longer needed
4. **Memory Permissions**: `set_memory_permission` sets appropriate read/execute permissions for security and performance

Sources: [src/memory.c:140-172](), [src/memory.c:175-220]()

## Platform Detection and Optimization

XNNPACK uses extensive macros to detect and optimize for different architectures and platforms, enabling efficient cross-platform performance.

```mermaid
flowchart TD
    subgraph "Platform Detection System"
        Arch["Architecture Detection\nXNN_ARCH_*"] -->|"x86/x86-64"| X86["XNN_ARCH_X86 / XNN_ARCH_X86_64"]
        Arch -->|"ARM/ARM64"| ARM["XNN_ARCH_ARM / XNN_ARCH_ARM64"]
        Arch -->|"WebAssembly"| WASM["XNN_ARCH_WASM / XNN_ARCH_WASMSIMD / XNN_ARCH_WASMRELAXEDSIMD"]
        Arch -->|"RISC-V"| RISCV["XNN_ARCH_RISCV"]
        Arch -->|"Hexagon"| HEX["XNN_ARCH_HEXAGON"]
        Arch -->|"PPC64"| PPC["XNN_ARCH_PPC64"]
        
        Platform["Platform Detection\nXNN_PLATFORM_*"] --> P1["XNN_PLATFORM_ANDROID"]
        Platform --> P2["XNN_PLATFORM_IOS"]
        Platform --> P3["XNN_PLATFORM_LINUX"]
        Platform --> P4["XNN_PLATFORM_WINDOWS"]
        Platform --> P5["XNN_PLATFORM_WEB"]
        Platform --> P6["XNN_PLATFORM_QURT"]
        
        Features["Feature Detection"] --> F1["XNN_HAS_MMAP"]
        Features --> F2["XNN_HAS_PTHREADS"]
    end
```

Sources: [src/xnnpack/common.h:15-150]()

### Architecture and Platform Detection

XNNPACK uses preprocessor macros to identify the target architecture and platform:

1. **Architecture Detection**: Macros like `XNN_ARCH_X86`, `XNN_ARCH_ARM64`, etc.
2. **Platform Detection**: Macros like `XNN_PLATFORM_ANDROID`, `XNN_PLATFORM_WEB`, etc.
3. **Compiler Detection**: Macros like `XNN_COMPILER_CLANG`, `XNN_COMPILER_GCC`, etc.

These macros enable conditional compilation to optimize code for each target.

Sources: [src/xnnpack/common.h:15-60](), [src/xnnpack/common.h:82-138](), [src/xnnpack/common.h:152-178]()

### Optimization Techniques

Several performance optimization techniques are employed:

1. **Alignment Control**: Macros like `XNN_ALIGN` and `XNN_UNALIGNED` for data alignment
2. **Branch Prediction**: `XNN_LIKELY` and `XNN_UNLIKELY` for branch optimization
3. **Allocation Alignment**: Architecture-specific `XNN_ALLOCATION_ALIGNMENT` values
4. **SIMD Size Handling**: `XNN_MAX_SIMD_SIZE` for efficient vectorization
5. **Compiler Intrinsics**: `XNN_INTRINSIC` and `XNN_INLINE` for inlining control

Sources: [src/xnnpack/common.h:227-246](), [src/xnnpack/common.h:266-281](), [src/xnnpack/common.h:360-393]()

## Randomized Testing Framework

XNNPACK includes a specialized testing framework for generating reproducible randomized tests, which is essential for thorough validation of numerical algorithms.

```mermaid
flowchart LR
    subgraph "Randomized Testing"
        RRD["ReplicableRandomDevice"] --> XS["Xoshiro128Plus\nFast PRNG"]
        RRD --> ST["ScopedTrace\nReproduction Info"]
        FT["FuzzTest"] --> FI["FuzzIterator"]
        FT --> TD["Time Duration"]
        FT --> MI["Min/Max Iterations"]
    end
```

Sources: [test/replicable_random_device.h:20-90](), [test/replicable_random_device.h:90-140]()

### Replicable Random Device

The `ReplicableRandomDevice` ensures that randomized tests can be reproduced:

1. Uses Google Test's random seed for initialization
2. Registers a trace that outputs the seed on test failure for easy reproduction
3. Implements a fast Xoshiro128+ PRNG for efficient random number generation

This approach ensures that stochastic tests are both thorough and reproducible.

Sources: [test/replicable_random_device.h:20-55](), [test/replicable_random_device.h:60-88]()

### Fuzzing Infrastructure

The `FuzzTest` class enables time-based fuzzing:

1. Runs tests for a specified duration rather than a fixed number of iterations
2. Supports minimum and maximum iteration bounds
3. Works seamlessly with the replicable random device

This approach is particularly valuable for testing complex numerical operations under varied inputs.

Sources: [test/replicable_random_device.h:95-140]()

## Array and Collection Helpers

XNNPACK provides specialized array and collection utilities that optimize memory usage and simplify array operations.

```mermaid
flowchart TD
    subgraph "Array Utilities"
        AA["ArrayApply"] --> AAI["ArrayApplyImpl"]
        MA["MakeArray"] --> MAI["MakeArrayImpl"]
        AP["ArrayPrefix"] -->|"Fixed Size"| FA["std::array"]
        AP -->|"Methods"| M1["push_back"]
        AP -->|"Methods"| M2["emplace_back"]
        AP -->|"Methods"| M3["begin/end"]
    end
```

Sources: [src/xnnpack/array-helpers.h:10-40](), [src/xnnpack/array-helpers.h:40-95]()

### ArrayPrefix

The `ArrayPrefix` template provides a fixed-capacity array with dynamic size tracking:

1. Maintains a fixed-size array with a current size counter
2. Supports `push_back` and `emplace_back` operations like dynamic containers
3. Prevents heap allocations while providing vector-like semantics
4. Implements STL-compatible iterators

This utility is particularly useful for small, bounded collections that need to avoid dynamic memory allocation.

Sources: [src/xnnpack/array-helpers.h:34-95]()

### Array Utility Functions

Additional array utilities include:

1. `ArrayApply`: Apply a function to all elements in an array
2. `MakeArray`: Create a fixed-size array filled with a single value

These utilities simplify common array operations while maintaining efficiency.

Sources: [src/xnnpack/array-helpers.h:10-33]()

---

# Page: Weights Cache

# Weights Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/f16-dwconv.cc](bench/f16-dwconv.cc)
- [bench/f32-dwconv.cc](bench/f32-dwconv.cc)
- [bench/qs8-dwconv.cc](bench/qs8-dwconv.cc)
- [scripts/generate-f32-dwconv.sh](scripts/generate-f32-dwconv.sh)
- [src/cache.c](src/cache.c)
- [src/memory.c](src/memory.c)
- [src/operator-utils.c](src/operator-utils.c)
- [src/operators/convolution-nchw.c](src/operators/convolution-nchw.c)
- [src/operators/convolution-nhwc.c](src/operators/convolution-nhwc.c)
- [src/operators/deconvolution-nhwc.c](src/operators/deconvolution-nhwc.c)
- [src/operators/fully-connected-nc.c](src/operators/fully-connected-nc.c)
- [src/reference/packing.cc](src/reference/packing.cc)
- [src/xnnpack/allocator.h](src/xnnpack/allocator.h)
- [src/xnnpack/array-helpers.h](src/xnnpack/array-helpers.h)
- [src/xnnpack/cache.h](src/xnnpack/cache.h)
- [src/xnnpack/common.h](src/xnnpack/common.h)
- [src/xnnpack/memory.h](src/xnnpack/memory.h)
- [src/xnnpack/operator-utils.h](src/xnnpack/operator-utils.h)
- [src/xnnpack/pack.h](src/xnnpack/pack.h)
- [test/dwconv-microkernel-tester.cc](test/dwconv-microkernel-tester.cc)
- [test/dwconv-microkernel-tester.h](test/dwconv-microkernel-tester.h)
- [test/packing.cc](test/packing.cc)
- [test/replicable_random_device.h](test/replicable_random_device.h)
- [test/weights-cache.cc](test/weights-cache.cc)

</details>



The Weights Cache system in XNNPACK provides a memory optimization mechanism that allows for reusing packed weights across multiple operators. By caching frequently used weights, XNNPACK reduces memory allocation overhead and eliminates redundant weight packing operations, which can significantly improve performance in inference workloads with shared weights.

## Purpose and Scope

The Weights Cache addresses several challenges in neural network inference:

1. **Memory Efficiency**: Reduces memory consumption by allowing multiple operators to share the same packed weights
2. **Performance Optimization**: Eliminates redundant weight transformation operations
3. **Inference Latency**: Decreases initialization time for models with weight sharing

This document focuses on the implementation and usage of the weights cache system. For information about memory management in general, see the Memory Management page, and for details about weight packing formats, see [Weights Packing and Data Layout](#5.2).

Sources: [src/cache.c:1-27](), [src/xnnpack/operator-utils.h:15-17]()

## Architecture Overview

The Weights Cache implements a hash table-based lookup system with memory management for storing packed weights.

```mermaid
flowchart TD
    subgraph "Application Code"
        App["Neural Network Model"]
    end
    
    subgraph "XNNPACK Operators"
        Op1["Operator 1"]
        Op2["Operator 2"]
        Op3["Operator 3"]
    end
    
    subgraph "Weights Cache System"
        Handle["xnn_weights_cache_t\n(Cache Handle)"]
        HashTable["Hash Table\n(Cache Keys → Offsets)"]
        MemBuffer["Memory Buffer\n(Packed Weights Storage)"]
    end
    
    App --> Op1 & Op2 & Op3
    Op1 & Op2 & Op3 --> Handle
    Handle --> HashTable
    HashTable --> MemBuffer
```

### Key Components

1. **Cache Handle** (`xnn_weights_cache_t`): Provides an interface to interact with the cache
2. **Hash Table**: Maps cache keys to memory offsets within the buffer
3. **Memory Buffer**: A contiguous memory region that stores packed weights data
4. **Cache Keys**: Uniquely identify weights based on their parameters and content
5. **Thread Safety**: Mutex-protected access for concurrent operations

Sources: [src/cache.c:33-76](), [test/weights-cache.cc:19-30]()

## Memory Management

The Weights Cache manages a large contiguous memory buffer for storing packed weights. This buffer has a fixed capacity defined at initialization time but can be resized if needed.

```mermaid
flowchart LR
    subgraph "Weights Cache Memory Layout"
        Start["Buffer Start\nAddress"]
        Used["Used Memory\n(Packed Weights)"]
        Free["Free Memory\n(Available)"]
        End["Buffer End\nAddress"]
    end
    
    Start --> Used --> Free --> End
    
    subgraph "Hash Table Maps"
        Key1["Cache Key 1"] --> Offset1["Offset 1"]
        Key2["Cache Key 2"] --> Offset2["Offset 2"]
        KeyN["Cache Key N"] --> OffsetN["Offset N"]
    end
    
    Offset1 & Offset2 & OffsetN -.-> Used
```

### Memory Allocation Strategies

1. **Fixed Size Allocation**: The cache buffer starts with a fixed size (default or user-specified)
2. **Page-Aligned Memory**: Buffer memory is page-aligned for optimal performance
3. **Offset-Based References**: Weights are referenced by offsets rather than direct pointers to support cache resizing
4. **Space Reservation**: Memory space is reserved before weights are packed

Sources: [src/memory.c:50-80](), [src/memory.c:145-172]()

## Cache Operations

### Cache Initialization

The cache must be initialized before use, typically with a default size or a user-specified size:

```
xnn_weights_cache_t cache;
xnn_status status = xnn_init_weights_cache(&cache);
```

### Weights Lookup and Insertion

Operators use the cache through a few key operations:

1. **Check for Cache**: Determine if a weights cache is associated with the operator
2. **Generate Cache Key**: Create a key based on weights content and parameters
3. **Lookup Weights**: Check if the weights are already cached
4. **Insert Weights**: If not found, pack weights and insert into the cache

### Cache Key Generation

Cache keys include:
- A seed value (hash of parameters like kernel size, channels, etc.)
- Pointers to the original kernel and bias data

This design ensures weights are uniquely identified while allowing for efficient lookups.

Sources: [src/operators/convolution-nhwc.c:90-109](), [src/operators/fully-connected-nc.c:171-175]()

## Usage Pattern

The typical usage pattern for the weights cache is illustrated in the following diagram:

```mermaid
sequenceDiagram
    participant Operator as "XNNPACK Operator"
    participant Utils as "Operator Utils"
    participant Cache as "Weights Cache"
    participant Memory as "Memory System"
    
    Operator->>Utils: use_weights_cache(op)
    Utils-->>Operator: true/false
    
    alt Cache Available
        Operator->>Operator: Create cache_key
        Operator->>Cache: xnn_weights_cache_look_up(cache, key)
        
        alt Weights Found in Cache
            Cache-->>Operator: offset to weights
        else Weights Not Found
            Operator->>Memory: xnn_get_pointer_to_write_weights(op, size)
            Memory-->>Operator: weights_ptr
            Operator->>Operator: Pack weights into weights_ptr
            Operator->>Cache: xnn_look_up_or_insert_weights_cache(cache, key, weights_ptr, size)
            Cache-->>Operator: offset to cached weights
        end
    else No Cache
        Operator->>Memory: xnn_allocate_simd_memory(size)
        Memory-->>Operator: weights_ptr
        Operator->>Operator: Pack weights into weights_ptr
    end
    
    Operator->>Utils: packed_weights(op)
    Utils-->>Operator: pointer to actual weights data
```

Sources: [src/xnnpack/operator-utils.h:15-22](), [src/operators/convolution-nhwc.c:90-109](), [src/operators/fully-connected-nc.c:171-256]()

## Implementation Details

### Hash Table Implementation

The cache uses a hash table to map cache keys to offsets within the memory buffer:

- **Initial Size**: Starts with 32 buckets (defined by `XNN_CACHE_INITIAL_BUCKETS`)
- **Load Factor**: Maintains a maximum load factor of 0.75 (3/4 entries per bucket)
- **Collision Resolution**: Uses linear probing to handle hash collisions
- **Growth Policy**: When load factor exceeds the maximum, the table size is doubled
- **Hashing Function**: Uses MurmurHash3 for efficient key hashing

### Memory Layout

The weights cache memory buffer has the following characteristics:

- **Alignment**: Memory is aligned to `XNN_ALLOCATION_ALIGNMENT` (typically 64 bytes on x86)
- **Contiguous Storage**: All weights are stored in a single contiguous buffer
- **Offset-Based Access**: Weights are referenced by offsets from the buffer start

Sources: [src/cache.c:20-26](), [src/cache.c:155-195]()

## Code Example: Using Weights Cache in Operators

Here's a simplified example of how the weights cache is used in XNNPACK operators:

```c
// Check if a weights cache is available
if (use_weights_cache(operator)) {
  // Create a cache key from operator parameters
  struct xnn_weights_cache_look_up_key cache_key;
  cache_key.seed = compute_seed_from_parameters();
  cache_key.kernel = kernel_ptr;
  cache_key.bias = bias_ptr;
  
  // Look up or insert the weights in the cache
  operator->packed_weights.offset = xnn_look_up_or_insert_weights_cache(
    operator->weights_cache,
    &cache_key,
    packed_weights_ptr,
    packed_weights_size);
}
```

### Cache Key Components

| Component | Purpose | Example |
|-----------|---------|---------|
| `seed` | Hash of operation parameters | `groups ^ channels ^ kernel_size ^ tile_size` |
| `kernel` | Pointer to original kernel data | Address of kernel matrix |
| `bias` | Pointer to original bias data | Address of bias vector |

Sources: [src/operators/convolution-nhwc.c:90-109](), [src/operators/convolution-nchw.c:195-201]()

## Performance Benefits

The weights cache provides significant performance improvements in two key scenarios:

1. **Weight Sharing**: When multiple operators use the same weights (e.g., in multi-branch networks)
2. **Operator Reuse**: When the same operator is reused across multiple runs

For example, in a typical CNN with shared weights across multiple layers, the weights cache can reduce:
- Memory usage by 2-3x
- Initialization time by 30-50%

Sources: [src/operators/convolution-nhwc.c:90-109]()

## Thread Safety

The weights cache implementation uses a mutex to ensure thread safety during lookup and insertion operations:

```mermaid
flowchart TD
    subgraph "Thread 1"
        Op1["Operator 1"]
    end
    
    subgraph "Thread 2"
        Op2["Operator 2"]
    end
    
    subgraph "Weights Cache"
        Mutex["Cache Mutex"]
        HashTable["Hash Table"]
        Memory["Memory Buffer"]
    end
    
    Op1 -->|"1. Lock"| Mutex
    Mutex -->|"2. Lookup/Insert"| HashTable
    HashTable -->|"3. Access/Modify"| Memory
    Mutex -->|"4. Unlock"| Op1
    
    Op2 -.->|"Wait for Mutex"| Mutex
```

This ensures that the cache can be safely shared across multiple threads without data corruption.

Sources: [src/cache.c:155-195](), [test/weights-cache.cc:122-154]()

## Limitations and Future Directions

The weights cache has a few limitations to be aware of:

1. **Fixed Initial Size**: The cache starts with a fixed size that might be too small or too large
2. **Linear Probing**: Hash collisions are resolved with linear probing, which may be inefficient for large caches
3. **No Eviction Policy**: The cache does not automatically evict entries when full

Future improvements may include:
- Adaptive sizing based on workload
- More sophisticated collision resolution
- Optional LRU-based eviction policy

Sources: [src/cache.c:20-26](), [test/weights-cache.cc:40-67]()