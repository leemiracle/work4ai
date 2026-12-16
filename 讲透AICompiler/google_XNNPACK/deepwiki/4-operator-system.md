<!-- source: DeepWiki mcp.deepwiki.com · repo google/XNNPACK · page 4 Operator System · fetched 2026-11-17 -->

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

