<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/triton-shared · page 3 Conversion Systems · fetched 2026-11-17 -->

# Conversion Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Conversion/TritonArithToLinalg/ConversionPatterns.hpp](include/triton-shared/Conversion/TritonArithToLinalg/ConversionPatterns.hpp)
- [lib/Conversion/TritonArithToLinalg/TritonArithToLinalg.cpp](lib/Conversion/TritonArithToLinalg/TritonArithToLinalg.cpp)
- [lib/Conversion/TritonArithToLinalg/TritonArithToLinalgPass.cpp](lib/Conversion/TritonArithToLinalg/TritonArithToLinalgPass.cpp)
- [lib/Conversion/TritonToLinalg/TritonToLinalg.cpp](lib/Conversion/TritonToLinalg/TritonToLinalg.cpp)
- [python/examples/conftest.py](python/examples/conftest.py)
- [test/Conversion/TritonToLinalgExperimental/reduce_unsplat.mlir](test/Conversion/TritonToLinalgExperimental/reduce_unsplat.mlir)

</details>



The conversion systems form the core transformation infrastructure of triton-shared, responsible for converting Triton IR through various intermediate representations to target dialects like Linalg, MemRef, and standard MLIR operations. This system enables Triton programs to execute on different hardware backends by providing multiple conversion paths and analysis-driven transformations.

For information about the analysis infrastructure that supports these conversions, see [Analysis Systems](#4). For details about the CPU backend implementation that consumes the converted IR, see [CPU Backend](#5).

## Architecture Overview

The conversion system implements a multi-stage pipeline that progressively lowers high-level Triton operations to executable representations. The system supports multiple conversion strategies depending on the target backend and optimization requirements.

```mermaid
graph TD
    A["Triton IR<br/>(tt.* operations)"] --> B{{"Conversion Strategy"}}
    
    B --> C["Direct Arith Conversion<br/>TritonArithToLinalgPass"]
    B --> D["Structured Conversion<br/>TritonToStructuredPass"]
    B --> E["Experimental Pipeline<br/>TritonToLinalgExperimental"]
    
    C --> F["Linalg IR<br/>(linalg.* operations)"]
    
    D --> G["TritonStructured IR<br/>(tts.* operations)"]
    G --> H["StructuredToMemrefPass"]
    H --> I["MemRef IR<br/>(memref.* operations)"]
    
    E --> J["Multi-stage Pipeline<br/>Structured → Linalg → MemRef"]
    J --> F
    J --> I
    
    F --> K["Standard MLIR Passes"]
    I --> K
    K --> L["Target Backend"]
    
    subgraph "Analysis Support"
        M["PtrAnalysis<br/>Pointer arithmetic decoding"]
        N["MaskAnalysis<br/>Memory access patterns"]
        O["UseAnalysis<br/>Value usage tracking"]
    end
    
    D --> M
    H --> N
    C --> O
```

Sources: [lib/Conversion/TritonArithToLinalg/TritonArithToLinalgPass.cpp:101-241](), [lib/Conversion/TritonToLinalg/TritonToLinalg.cpp:25-94]()

## Core Conversion Passes

The conversion system provides several main passes, each targeting different aspects of the transformation pipeline:

| Pass | Purpose | Input Dialect | Output Dialect | Key Features |
|------|---------|---------------|----------------|--------------|
| `TritonArithToLinalgPass` | Convert arithmetic operations | Triton | Linalg, Tensor | Element-wise operations, reductions, memory ops |
| `TritonToStructuredPass` | Structure pointer operations | Triton | TritonStructured | Pointer analysis, loop handling |
| `StructuredToMemrefPass` | Lower to memory operations | TritonStructured | MemRef | Gather/scatter, memory layout |
| `UnstructuredToMemrefPass` | Handle unstructured memory | Triton | MemRef, Linalg | Base pointers, offset tensors |
| `TritonToLinalgExperimental` | Complete pipeline | Triton | Linalg, MemRef | Multi-stage orchestration |

Sources: [lib/Conversion/TritonArithToLinalg/TritonArithToLinalgPass.cpp:39-76](), [include/triton-shared/Conversion/TritonArithToLinalg/ConversionPatterns.hpp:172-627]()

## Operation Conversion Patterns

The system implements conversion patterns that map specific Triton operations to equivalent representations in target dialects. These patterns handle the semantic transformation while preserving program behavior.

```mermaid
graph LR
    subgraph "Triton Operations"
        A["tt.load"]
        B["tt.store"]
        C["tt.splat"]
        D["tt.broadcast"]
        E["tt.make_range"]
        F["tt.trans"]
        G["tt.dot"]
        H["tt.reduce"]
        I["tt.addptr"]
        J["tt.make_tensor_ptr"]
    end
    
    subgraph "Conversion Patterns"
        K["LoadConverter"]
        L["StoreConverter"]
        M["SplatConverter"]
        N["BroadcastConverter"]
        O["MakeRangeConverter"]
        P["TransposeConverter"]
        Q["MatmulConverter"]
        R["ReduceConverter"]
        S["AddPtrConverter"]
        T["MakeTensorPtrConverter"]
    end
    
    subgraph "Target Operations"
        U["memref.copy<br/>bufferization.to_tensor"]
        V["bufferization.materialize_in_destination"]
        W["linalg.fill"]
        X["linalg.generic<br/>broadcastDims attr"]
        Y["linalg.generic<br/>index mapping"]
        Z["linalg.transpose"]
        AA["linalg.matmul"]
        BB["linalg.reduce"]
        CC["memref.subview<br/>pointer arithmetic"]
        DD["memref.cast<br/>PtrState"]
    end
    
    A --> K --> U
    B --> L --> V
    C --> M --> W
    D --> N --> X
    E --> O --> Y
    F --> P --> Z
    G --> Q --> AA
    H --> R --> BB
    I --> S --> CC
    J --> T --> DD
```

Sources: [include/triton-shared/Conversion/TritonArithToLinalg/ConversionPatterns.hpp:272-1047](), [lib/Conversion/TritonArithToLinalg/TritonArithToLinalg.cpp:51-104]()

## Memory Operation Handling

The conversion system provides sophisticated handling of memory operations, supporting both structured and unstructured memory access patterns:

### Structured Memory Access
- **Tensor Pointers**: `tt.make_tensor_ptr` operations are converted to structured representations using `PtrState`
- **Block Loads/Stores**: Contiguous memory operations use `memref.copy` with subview operations
- **Masked Operations**: Runtime mask analysis generates conditional memory operations

### Unstructured Memory Access  
- **Gather/Scatter**: Indirect memory access patterns are converted to `linalg.generic` operations with `tensor.extract`
- **Pointer Arithmetic**: Complex address calculations are analyzed and converted to affine expressions
- **Scalar Operations**: Single-element operations use `affine.load`/`affine.store` with constant maps

Sources: [include/triton-shared/Conversion/TritonArithToLinalg/ConversionPatterns.hpp:349-556](), [lib/Conversion/TritonArithToLinalg/TritonArithToLinalgPass.cpp:152-182]()

## Control Flow Integration

The conversion system handles control flow constructs by preserving their semantics while adapting operand types:

- **Loops**: `scf.for` operations are rewritten to handle converted pointer types through `LoopConverter`
- **Conditionals**: `scf.if` operations work seamlessly with converted tensor and memref types
- **Function Calls**: `tt.call` operations are converted to `func.call` with proper argument forwarding
- **Program Information**: Grid dimensions and program IDs are converted to function arguments when enabled

Sources: [include/triton-shared/Conversion/TritonArithToLinalg/ConversionPatterns.hpp:558-582](), [lib/Conversion/TritonArithToLinalg/TritonArithToLinalgPass.cpp:51-76]()

## Type System Integration

The conversion system maintains type safety while transforming between different type systems:

- **Tensor Types**: Preserved for value semantics with shape and element type information
- **Pointer Types**: Converted to `memref` types or eliminated through analysis
- **Scalar Types**: Maintained through the conversion pipeline
- **Function Types**: Extended with additional arguments for runtime information

The system uses MLIR's type conversion infrastructure to ensure consistency across all transformation stages.

Sources: [include/triton-shared/Conversion/TritonArithToLinalg/ConversionPatterns.hpp:147-161](), [lib/Conversion/TritonArithToLinalg/TritonArithToLinalgPass.cpp:92-99]()

---

