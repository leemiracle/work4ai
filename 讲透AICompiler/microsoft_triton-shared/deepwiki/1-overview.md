<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/triton-shared · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/compiler.py](backend/compiler.py)
- [backend/driver.py](backend/driver.py)
- [scripts/SANITIZER.md](scripts/SANITIZER.md)
- [scripts/build_llvm_for_sanitizers.sh](scripts/build_llvm_for_sanitizers.sh)
- [scripts/build_triton_shared_for_sanitizers.sh](scripts/build_triton_shared_for_sanitizers.sh)
- [scripts/run_triton_with_sanitizers.sh](scripts/run_triton_with_sanitizers.sh)

</details>



The triton-shared repository is a middle-layer component for the Triton Compiler. It serves as an intermediary that lowers Triton IR to MLIR core dialects, enabling hardware-agnostic optimizations and facilitating the development of multiple backend targets. This document provides a high-level overview of the triton-shared project, its architecture, and its key components.

## Purpose and Scope

Triton-shared provides a shared infrastructure for the Triton Compiler ecosystem by:

1. Transforming Triton IR into standard MLIR dialects
2. Enabling code reuse across different hardware targets
3. Leveraging existing MLIR optimization passes
4. Providing analysis tools for understanding Triton programs

For specific information about the conversion systems that transform Triton IR to other dialects, see [Conversion Systems](#3).

Sources: [README.md:3-11]()

## Architecture

Triton-shared implements a middle-layer approach that sits between the frontend Triton IR and hardware-specific backend implementations. The general architecture is designed to facilitate the translation of Triton's domain-specific dialect into more general MLIR dialects that can be shared across multiple targets.

```mermaid
flowchart TD
    subgraph "Frontend"
        TritonIR["Triton IR"]
    end

    subgraph "triton-shared Middle Layer"
        MidLayer["Conversion Pipeline"]
        Analysis["Analysis Systems"]
        ConvSys["Conversion Systems"]
    end

    subgraph "Backend"
        HW["Hardware-specific IR"]
        CPUBackend["CPU Backend"]
    end

    TritonIR --> MidLayer
    MidLayer --> HW
    
    Analysis --> MidLayer
    ConvSys --> MidLayer
    MidLayer --> CPUBackend
    CPUBackend --> HW
```

The middle layer uses MLIR's Linalg and Tensor dialects for operations on Triton block values, while operations on Triton pointers use the Memref dialect. This separation allows for effective handling of both computational operations and memory access patterns.

Sources: [README.md:5-11](), [README.md:79-94]()

## Key Components

Triton-shared consists of several interconnected components that work together to transform Triton programs:

```mermaid
flowchart LR
    subgraph "triton-shared"
        Convert["Conversion Systems"]
        Analyze["Analysis Systems"]
        Backend["CPU Backend"]
        Tools["Tools & Utilities"]
    end
    
    subgraph "Conversion Systems"
        TritonToLinalg["triton::createTritonToLinalgPass()"]
        TritonToLinalgExp["triton::createTritonToLinalgExperimentalPass()"]
        TritonArithToLinalg["triton::registerTritonArithToLinalgPasses()"]
        TritonToStructured["triton::createTritonToStructuredPass()"]
        StructuredToMemref["triton::registerStructuredToMemrefPasses()"]
        TritonToUnstructured["triton::registerTritonToUnstructuredPasses()"]
        UnstructuredToMemref["triton::registerUnstructuredToMemref()"]
        TritonToPtr["triton::createTritonToPtrPass()"]
        ReconcilePtrCasts["triton::createReconcilePtrCastsPass()"]
    end
    
    subgraph "Analysis Systems"
        PtrAnalysis["Pointer Analysis"]
        MaskAnalysis["Mask Analysis"]
        UseAnalysis["Use Analysis"]
    end
    
    Convert --> TritonToLinalg
    Convert --> TritonToLinalgExp
    Convert --> TritonArithToLinalg
    Convert --> TritonToStructured
    Convert --> StructuredToMemref
    Convert --> TritonToUnstructured
    Convert --> UnstructuredToMemref
    Convert --> TritonToPtr
    Convert --> ReconcilePtrCasts
    
    Analyze --> PtrAnalysis
    Analyze --> MaskAnalysis
    Analyze --> UseAnalysis
```

### Conversion Systems

The conversion systems transform Triton IR into various MLIR dialects through multiple possible paths:

| Conversion Path | Description | Main Pass |
|-----------------|-------------|-----------|
| Triton to Linalg | Converts Triton dialect to Linalg dialect | `triton::createTritonToLinalgPass()` |
| Triton to Linalg Experimental | Experimental conversion path with multiple steps | `triton::createTritonToLinalgExperimentalPass()` |
| Triton Arith to Linalg | Converts Triton arithmetic operations to Linalg | `triton::registerTritonArithToLinalgPasses()` |
| Triton to Structured | Converts Triton to Structured IR | `triton::createTritonToStructuredPass()` |
| Structured to Memref | Converts Structured IR to Memref IR | `triton::registerStructuredToMemrefPasses()` |
| Triton to Unstructured | Converts Triton to Unstructured IR | `triton::registerTritonToUnstructuredPasses()` |
| Unstructured to Memref | Converts Unstructured IR to Memref IR | `triton::registerUnstructuredToMemref()` |
| Triton to Ptr | Converts Triton pointer operations to Ptr dialect | `triton::createTritonToPtrPass()` |
| Reconcile Ptr Casts | Reconciles pointer casts between dialects | `triton::createReconcilePtrCastsPass()` |

Sources: [README.md:97-159](), [tools/RegisterTritonSharedDialects.h:37-65](), [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:40-86]()

### Analysis Systems

The analysis systems extract structured information from Triton programs to facilitate conversion:

1. **Pointer Analysis**: Extracts structured memory access patterns from a Triton program during load and store operations. It walks the IR and builds strided memory accesses in the `memref` dialect.

2. **Use Analysis**: Identifies instructions used in address calculation that can be safely removed after pointer analysis. It categorizes uses as `MetaUse` (only used in address calculation) or `MixedUse` (used in both address calculation and data manipulation).

3. **Mask Analysis**: Handles masked loads and stores in Triton programs.

Sources: [README.md:82-94]()

## Conversion Pipeline

The conversion process from Triton IR to hardware-specific code involves several paths, each suitable for different kinds of operations:

```mermaid
flowchart TD
    Triton["Triton IR"] --> ToStructured["TritonToStructured"]
    Triton --> ToUnstructured["TritonToUnstructured"]
    Triton --> ArithToLinalg["TritonArithToLinalg"]
    Triton --> ToPtr["TritonToPtr"]
    Triton --> ToLinalg["TritonToLinalg (Experimental)"]
    
    ToStructured --> Structured["Structured IR"]
    ToUnstructured --> Unstructured["Unstructured IR"]
    ArithToLinalg --> Linalg["Linalg Dialect"]
    ToPtr --> PtrDialect["Ptr Dialect"]
    ToLinalg --> Linalg
    
    Structured --> StructuredToMemref["StructuredToMemref"]
    Unstructured --> UnstructuredToMemref["UnstructuredToMemref"]
    
    StructuredToMemref --> Memref["Memref Dialect"]
    UnstructuredToMemref --> Memref
    PtrDialect --> ReconcilePtrCasts["ReconcilePtrCasts"]
    ReconcilePtrCasts --> Memref
    
    Linalg --> Target["Hardware-specific IR"]
    Memref --> Target
```

The experimental pipeline found in `TritonToLinalgExperimentalPass` combines multiple conversion paths:

1. First converts Triton to Structured IR
2. Runs CSE and canonicalization passes
3. Converts to Unstructured IR
4. Converts Triton arithmetic operations to Linalg dialect
5. Converts Structured IR to Memref
6. Converts Unstructured IR to Memref
7. Converts Triton pointers to Memref
8. Converts remaining Triton operations to Ptr dialect
9. Reconciles unrealized casts and pointer casts
10. Finalizes with CSE and canonicalization passes

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:51-85](), [include/triton-shared/Conversion/TritonToLinalgExperimental/Passes.td:1-28]()

## Usage Modes

Triton-shared can be used in three main modes:

1. **Stand-Alone Mode**: The middle layer can be used independently to convert Triton dialect to middle layer dialects for testing and validation.
   ```
   triton-shared-opt --triton-to-linalg %file
   ```

2. **Backend Component**: The intended use of Triton-shared is as a component in a Triton backend, leveraging its conversion capabilities within a larger compiler system.

3. **Reference CPU Backend**: Triton-shared includes an experimental reference CPU backend that demonstrates how the middle layer can be integrated into a complete backend:
   ```python
   import triton
   from triton.backends.triton_shared.driver import CPUDriver
   
   triton.runtime.driver.set_active(CPUDriver())
   ```

Sources: [README.md:54-76]()

## Registered Dialects

The triton-shared project registers and uses multiple MLIR dialects to facilitate the conversion process:

| Category | Registered Dialects |
|----------|---------------------|
| Triton Dialects | `triton::TritonDialect`, `tts::TritonStructuredDialect`, `ttx::TritonTilingExtDialect`, `tptr::TPtrDialect` |
| MLIR Core Dialects | `ptr::PtrDialect`, `cf::ControlFlowDialect`, `math::MathDialect`, `arith::ArithDialect`, `scf::SCFDialect`, `gpu::GPUDialect`, `linalg::LinalgDialect`, `func::FuncDialect`, `tensor::TensorDialect`, `memref::MemRefDialect`, `bufferization::BufferizationDialect` |

Sources: [tools/RegisterTritonSharedDialects.h:37-65](), [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:42-48]()

## Limitations

Currently, triton-shared only supports lowering programs that have structured memory access patterns. The prototype has been tested on several Triton kernel examples:

1. Vector addition
2. Fused softmax
3. Matrix multiplication
4. Layer normalization
5. Fused attention

Sources: [README.md:79-80](), [README.md:162-168]()

For more detailed information about specific components, see the following pages:
- [Architecture](#2) for the overall system design
- [Conversion Systems](#3) for details on the transformation passes
- [Analysis Systems](#4) for information on the analysis tools
- [CPU Backend](#5) for documentation on the reference CPU implementation

---

