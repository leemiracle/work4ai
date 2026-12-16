<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemmlowp · page 7 Public APIs · fetched 2026-11-17 -->

# Public APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eight_bit_int_gemm/eight_bit_int_gemm.cc](eight_bit_int_gemm/eight_bit_int_gemm.cc)
- [internal/multi_thread_gemm.h](internal/multi_thread_gemm.h)
- [internal/single_thread_gemm.h](internal/single_thread_gemm.h)
- [meta/multi_thread_gemm.h](meta/multi_thread_gemm.h)
- [public/gemmlowp.h](public/gemmlowp.h)
- [scripts/ci-test.sh](scripts/ci-test.sh)
- [test/correctness_meta_gemm.cc](test/correctness_meta_gemm.cc)

</details>



This page covers the user-facing interfaces that applications use to perform matrix multiplication operations with gemmlowp. These APIs provide different levels of abstraction and specialization for various use cases. For information about the internal execution engine that powers these APIs, see [Core Architecture](#3). For details about the data processing pipeline, see [Data Processing Pipeline](#4).

The public APIs are organized into three main categories: specialized eight-bit integer GEMM functions, the core GEMM interface with flexible output pipelines, and fundamental data structures for matrix representation.

## API Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        APP[Application Code]
    end
    
    subgraph "Public API Layer"
        EBI_API[EightBitIntGemm<br/>Specialized 8-bit API]
        CORE_API[Core GEMM Interface<br/>GemmWithOutputPipeline]
        UTILS[Data Structures<br/>MatrixMap, VectorMap]
    end
    
    subgraph "Internal Implementation" 
        DISPATCH[DispatchGemmShape]
        STG[SingleThreadGemm]
        MTG[MultiThreadGemm]
    end
    
    APP --> EBI_API
    APP --> CORE_API
    APP --> UTILS
    
    EBI_API --> CORE_API
    CORE_API --> DISPATCH
    DISPATCH --> STG
    DISPATCH --> MTG
    
    UTILS -.-> EBI_API
    UTILS -.-> CORE_API
```

**Sources:** [public/gemmlowp.h:1-87](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:1-418]()

## API Entry Points and Function Mapping

```mermaid
graph TB
    subgraph "EightBitIntGemm Functions"
        EBI_MAIN["EightBitIntGemm<br/>(uint8_t output)"]
        EBI_FLOAT["EightBitIntGemm<br/>(float output)"]
        EBI_THREADS["SetMaxNumThreads"]
        EBI_CLEANUP["FreePersistentResources"]
    end
    
    subgraph "Core GEMM Functions"
        GEMM_PC["GemmWithOutputPipelinePC<br/>(per-channel quantization)"]
        GEMM_LEGACY["GemmWithOutputPipeline<br/>(legacy interface)"]
        GEMM_SIMPLE["Gemm<br/>(simple interface)"]
    end
    
    subgraph "Context Management"
        GCTX["GemmContext"]
        GLOBAL_CTX["global_context"]
    end
    
    EBI_MAIN --> GEMM_LEGACY
    EBI_FLOAT --> GEMM_LEGACY
    EBI_THREADS --> GCTX
    EBI_CLEANUP --> GLOBAL_CTX
    
    GEMM_LEGACY --> GEMM_PC
    GEMM_SIMPLE --> GEMM_LEGACY
    
    GEMM_PC --> GCTX
    GEMM_LEGACY --> GCTX
```

**Sources:** [public/gemmlowp.h:28-83](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:301-414]()

## 7.1 Eight-bit Integer GEMM

The eight-bit integer GEMM API provides a specialized interface optimized for 8-bit quantized neural network operations. This API handles the most common use case in mobile inference workloads.

### Primary Functions

| Function | Output Type | Purpose |
|----------|-------------|---------|
| `EightBitIntGemm` | `uint8_t` | Quantized 8-bit output with scaling and shifting |
| `EightBitIntGemm` | `float` | Floating-point output for mixed-precision workflows |
| `SetMaxNumThreads` | - | Configure threading for all subsequent operations |
| `FreePersistentResources` | - | Clean up global state and memory |

The main `EightBitIntGemm` function supports various transpose combinations and includes built-in quantization parameters:

```mermaid
graph LR
    INPUT_A["Matrix A<br/>(uint8_t)"] --> EIGHT_BIT["EightBitIntGemm"]
    INPUT_B["Matrix B<br/>(uint8_t)"] --> EIGHT_BIT
    OFFSET_A["a_offset"] --> EIGHT_BIT
    OFFSET_B["b_offset"] --> EIGHT_BIT
    QUANT_PARAMS["c_offset, c_mult_int, c_shift"] --> EIGHT_BIT
    EIGHT_BIT --> OUTPUT_C["Matrix C<br/>(uint8_t or float)"]
```

**Sources:** [eight_bit_int_gemm/eight_bit_int_gemm.cc:301-336](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:338-402]()

### Global State Management

The eight-bit API maintains global state through a singleton pattern:

- **Global Context**: `GetOrCreateGlobalContext()` returns a persistent `GemmContext` instance
- **Global Scratch**: `GetOrCreateGlobalScratch()` manages temporary memory for meta-path optimizations  
- **Thread Safety**: All entry points use `ScopedLock` with `GlobalMutexes::EightBitIntGemm()`

**Sources:** [eight_bit_int_gemm/eight_bit_int_gemm.cc:53-66](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:173-185](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:307-308]()

### Meta-Path Optimizations

When compiled with `GEMMLOWP_USE_META_FASTPATH` and NEON support, the API can use optimized code paths:

```mermaid
graph TB
    ENTRY["EightBitIntGemm Entry Point"]
    CHECK["CanHandleMetaFastpath?"]
    META_Q8["MetaGemmQuantized8Bit"]
    META_F["MetaGemmFloat"] 
    FALLBACK["Standard Implementation"]
    
    ENTRY --> CHECK
    CHECK -->|"Yes, uint8_t output"| META_Q8
    CHECK -->|"Yes, float output"| META_F
    CHECK -->|"No"| FALLBACK
```

**Sources:** [eight_bit_int_gemm/eight_bit_int_gemm.cc:310-317](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:347-354](), [eight_bit_int_gemm/eight_bit_int_gemm.cc:217-246]()

## 7.2 Core GEMM Interface

The core GEMM interface in `public/gemmlowp.h` provides the main public API for general matrix multiplication operations with flexible output processing pipelines.

### Function Hierarchy

The core API consists of three main function templates with increasing levels of abstraction:

```mermaid
graph TB
    APP_CALL["Application Call"]
    
    GEMM_SIMPLE["Gemm<br/>(result_offset, result_mult_int, result_shift)"]
    GEMM_LEGACY["GemmWithOutputPipeline<br/>(uniform offsets)"]
    GEMM_PC["GemmWithOutputPipelinePC<br/>(per-channel offsets)"]
    DISPATCH["DispatchGemmShape"]
    
    APP_CALL --> GEMM_SIMPLE
    APP_CALL --> GEMM_LEGACY  
    APP_CALL --> GEMM_PC
    
    GEMM_SIMPLE --> GEMM_LEGACY
    GEMM_LEGACY --> GEMM_PC
    GEMM_PC --> DISPATCH
```

**Sources:** [public/gemmlowp.h:72-83](), [public/gemmlowp.h:53-66](), [public/gemmlowp.h:34-43]()

### Template Parameters

All core GEMM functions are heavily templated to support various data types and memory layouts:

| Parameter | Purpose | Common Values |
|-----------|---------|---------------|
| `InputScalar` | Input matrix element type | `uint8_t`, `int8_t` |
| `OutputScalar` | Output matrix element type | `uint8_t`, `int32_t`, `float` |
| `BitDepthParams` | Precision configuration | `DefaultL8R8BitDepthParams` |
| `LhsOrder`, `RhsOrder`, `ResultOrder` | Memory layout | `MapOrder::ColMajor`, `MapOrder::RowMajor` |
| `LhsOffset`, `RhsOffset` | Zero-point offset types | `VectorDup`, `VectorMap` |
| `OutputPipelineType` | Post-processing pipeline | Output stage combinations |

**Sources:** [public/gemmlowp.h:30-40](), [public/gemmlowp.h:50-58](), [public/gemmlowp.h:72-79]()

### Context Management

The core API uses `GemmContext` for configuration and resource management:

```mermaid
graph LR
    GCTX["GemmContext"]
    MTGCTX["MultiThreadGemmContext"]
    STGCTX["SingleThreadGemmContext"]
    
    GCTX --> MTGCTX
    MTGCTX --> STGCTX
    
    subgraph "Configuration"
        THREADS["max_num_threads"]
        L1["l1_bytes_to_use"]
        L2["l2_bytes_to_use"]
        L2RHS["l2_rhs_factor"]
    end
    
    subgraph "Resources"
        ALLOC["Allocator"]
        WORKERS["WorkersPool"]
    end
    
    GCTX -.-> THREADS
    GCTX -.-> L1
    GCTX -.-> L2
    GCTX -.-> L2RHS
    GCTX -.-> ALLOC
    GCTX -.-> WORKERS
```

**Sources:** [public/gemmlowp.h:26](), [internal/multi_thread_gemm.h:542-575](), [internal/single_thread_gemm.h:41-60]()

## 7.3 Data Structures and Utilities

The public API relies on several fundamental data structures for matrix representation and parameter specification.

### Matrix Representation

```mermaid
graph TB
    subgraph "MatrixMap Template"
        MM_SCALAR["Scalar Type<br/>(uint8_t, int32_t, float)"]
        MM_ORDER["MapOrder<br/>(ColMajor, RowMajor)"]
        MM_DATA["Data Pointer"]
        MM_DIMS["Dimensions<br/>(rows, cols, stride)"]
    end
    
    subgraph "VectorMap Template"  
        VM_SCALAR["Scalar Type"]
        VM_SHAPE["VectorShape<br/>(Col, Row)"]
        VM_DATA["Data Pointer"]
        VM_SIZE["Size"]
    end
    
    subgraph "VectorDup"
        VD_VALUE["Duplicated Value"]
        VD_SIZE["Size"]
    end
```

**Sources:** [public/map.h]() (referenced from includes), [internal/single_thread_gemm.h:68-70]()

### Offset Types

The API supports different offset specifications for quantization:

| Type | Purpose | Usage |
|------|---------|-------|
| `VectorDup<const int32_t, VectorShape::Col>` | Uniform LHS offset | Same offset for all LHS elements |
| `VectorDup<const int32_t, VectorShape::Row>` | Uniform RHS offset | Same offset for all RHS elements |
| `VectorMap` | Per-channel offsets | Different offset per channel (row/column) |

**Sources:** [public/gemmlowp.h:59-62]()

### Output Pipeline Types

The output pipeline system allows flexible post-processing of GEMM results:

```mermaid
graph TB
    PACKED_RESULT["PackedResult<br/>(int32_t accumulation)"]
    
    subgraph "Output Stages"
        BIAS["OutputStageBiasAddition"]
        SCALE["OutputStageScaleInt32ByFixedPointAndExponent"] 
        CLAMP["OutputStageClamp"]
        SATURATE["OutputStageSaturatingCast"]
    end
    
    FINAL_OUTPUT["Final Output<br/>(uint8_t, float, etc.)"]
    
    PACKED_RESULT --> BIAS
    BIAS --> SCALE
    SCALE --> CLAMP  
    CLAMP --> SATURATE
    SATURATE --> FINAL_OUTPUT
```

**Sources:** [public/output_stages.h]() (referenced from includes), [public/gemmlowp.h:82]()

### BitDepth Parameters

Precision configuration is handled through bit-depth parameter types:

| Parameter Type | LHS Bits | RHS Bits | Usage |
|----------------|----------|----------|-------|
| `DefaultL8R8BitDepthParams` | 8 | 8 | Standard 8x8 bit multiplication |
| `DefaultL7R5BitDepthParams` | 7 | 5 | Reduced precision for faster computation |

**Sources:** [public/bit_depth.h]() (referenced from includes), [eight_bit_int_gemm/eight_bit_int_gemm.cc:99-100]()

---

