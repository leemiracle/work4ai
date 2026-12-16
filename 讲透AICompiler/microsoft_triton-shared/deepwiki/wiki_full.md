# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/compiler.py](backend/compiler.py)
- [backend/driver.py](backend/driver.py)
- [lib/Analysis/CMakeLists.txt](lib/Analysis/CMakeLists.txt)
- [lib/AnalysisStructured/CMakeLists.txt](lib/AnalysisStructured/CMakeLists.txt)
- [lib/Conversion/StructuredToMemref/CMakeLists.txt](lib/Conversion/StructuredToMemref/CMakeLists.txt)
- [lib/Conversion/TritonToLinalg/CMakeLists.txt](lib/Conversion/TritonToLinalg/CMakeLists.txt)
- [lib/Conversion/TritonToStructured/CMakeLists.txt](lib/Conversion/TritonToStructured/CMakeLists.txt)
- [lib/Conversion/UnstructuredToMemref/CMakeLists.txt](lib/Conversion/UnstructuredToMemref/CMakeLists.txt)
- [lib/Dialect/TritonStructured/IR/CMakeLists.txt](lib/Dialect/TritonStructured/IR/CMakeLists.txt)
- [lib/Dialect/TritonTilingExt/IR/CMakeLists.txt](lib/Dialect/TritonTilingExt/IR/CMakeLists.txt)
- [scripts/SANITIZER.md](scripts/SANITIZER.md)
- [scripts/build_llvm_for_sanitizers.sh](scripts/build_llvm_for_sanitizers.sh)
- [scripts/build_triton_shared_for_sanitizers.sh](scripts/build_triton_shared_for_sanitizers.sh)
- [scripts/run_triton_with_sanitizers.sh](scripts/run_triton_with_sanitizers.sh)

</details>



This document describes the overall architecture of triton-shared, a middle-layer compiler infrastructure that transforms Triton IR into core MLIR dialects to enable backend sharing and cross-target compatibility. The architecture spans from high-level Triton operations through multiple intermediate representations to executable code generation.

For information about specific conversion passes and their implementation details, see [Conversion Systems](#3). For details about the analysis infrastructure that supports these transformations, see [Analysis Systems](#4). For the complete CPU backend implementation, see [CPU Backend](#5).

## System Overview

triton-shared implements a three-stage compilation architecture that progressively lowers Triton IR through structured intermediate representations to target-specific code. The system serves as a shared middle layer that enables multiple backends to reuse common transformation and analysis infrastructure.

**Core System Architecture**

```mermaid
graph TB
    subgraph "Input Layer"
        A["Python @triton.jit"] --> B["Triton IR (tt.*)"]
    end
    
    subgraph "triton-shared Middle Layer"
        C["CPUBackend.make_ttir()"]
        D["_ttir_to_ttsharedir()"]
        E["_ttsharedir_to_llir()"]
        F["_llir_to_bin()"]
        
        B --> C
        C --> D
        D --> E
        E --> F
    end
    
    subgraph "Target Dialects"
        G["TritonStructured (tts.*)"]
        H["Linalg Dialect"]
        I["MemRef Dialect"]
        J["Tensor Dialect"]
    end
    
    subgraph "Output Layer"
        K["LLVM IR"]
        L["Object Code"]
        M["CPULauncher Runtime"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
    
    E --> K
    F --> L
    L --> M
```

Sources: [README.md:7-11](), [backend/compiler.py:262-267]()

## Compilation Pipeline Architecture

The compilation pipeline consists of four distinct stages, each handling specific transformations and optimizations. The `CPUBackend` class orchestrates this pipeline through the `add_stages` method.

**Pipeline Stage Flow**

```mermaid
graph LR
    subgraph "Stage Functions"
        A["make_ttir()"] --> B["_ttir_to_ttsharedir()"]
        B --> C["_ttsharedir_to_llir()"]
        C --> D["_llir_to_bin()"]
    end
    
    subgraph "Stage Outputs"
        E["TTIR Module"] --> F["TTShared MLIR"]
        F --> G["LLVM MLIR"]
        G --> H["Object Binary"]
    end
    
    subgraph "Key Tools"
        I["triton-shared-opt"]
        J["mlir-opt"]
        K["mlir-translate"]
        L["llc/clang++"]
    end
    
    B --> I
    C --> J
    C --> K
    D --> L
    
    A --> E
    B --> F
    C --> G
    D --> H
```

**Stage Implementation Details**

| Stage | Function | Primary Tools | Key Transformations |
|-------|----------|---------------|-------------------|
| TTIR | `make_ttir()` | Triton passes | Inlining, canonicalization, loop unrolling |
| TTSharedIR | `_ttir_to_ttsharedir()` | `triton-shared-opt` | `--triton-to-linalg-experimental` |
| LLIR | `_ttsharedir_to_llir()` | `mlir-opt`, `mlir-translate` | Bufferization, LLVM lowering |
| Object | `_llir_to_bin()` | `llc`, `clang++` | Binary compilation, sanitizer support |

Sources: [backend/compiler.py:245-267](), [backend/compiler.py:48-68](), [backend/compiler.py:75-125](), [backend/compiler.py:132-176]()

## Dialect Ecosystem

triton-shared introduces several intermediate dialects that bridge the gap between high-level Triton operations and low-level memory operations. These dialects enable structured analysis and transformation of pointer arithmetic and memory access patterns.

**Dialect Dependency Graph**

```mermaid
graph TD
    subgraph "Source Dialects"
        A["tt.TritonDialect"]
        B["arith.ArithDialect"] 
        C["scf.SCFDialect"]
    end
    
    subgraph "Intermediate Dialects"
        D["tts.TritonStructuredDialect"]
        E["tptr.TPtrDialect"]
        F["TritonTilingExtDialect"]
    end
    
    subgraph "Target Dialects"
        G["linalg.LinalgDialect"]
        H["memref.MemRefDialect"]
        I["tensor.TensorDialect"]
        J["func.FuncDialect"]
    end
    
    A --> D
    A --> E
    B --> G
    C --> G
    
    D --> H
    E --> H
    F --> G
    
    G --> I
    H --> J
```

**Dialect Characteristics**

| Dialect | Namespace | Purpose | Key Operations |
|---------|-----------|---------|----------------|
| TritonStructured | `tts.*` | Structured pointer analysis | Memory access patterns |
| TPtr | `tptr.*` | Pointer abstractions | Type reconciliation |
| TritonTilingExt | Custom | Tiling extensions | `tiling_ext.cumsum` |

Sources: [lib/Dialect/TritonStructured/IR/CMakeLists.txt:1-11](), [lib/Dialect/TritonTilingExt/IR/CMakeLists.txt:1-17]()

## Analysis Infrastructure

The analysis system provides three specialized components that decode complex memory access patterns and enable safe instruction elimination during conversion.

**Analysis Component Architecture**

```mermaid
graph TB
    subgraph "Analysis Components"
        A["PtrAnalysis"]
        B["MaskAnalysis"] 
        C["UseAnalysis"]
    end
    
    subgraph "Analysis Outputs"
        D["PtrState<br/>Structured Memory Access"]
        E["MaskState<br/>Access Patterns"]
        F["MetaUse vs MixedUse<br/>Instruction Classification"]
    end
    
    subgraph "Conversion Passes"
        G["TritonToStructuredPass"]
        H["StructuredToMemrefPass"]
        I["TritonArithToLinalgPass"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
    
    G --> H
    H --> I
```

The analysis infrastructure operates on the principle of progressive refinement, where pointer arithmetic is first analyzed to create structured representations, then memory access patterns are decoded, and finally instruction usage is classified to enable safe elimination of address calculation operations.

Sources: [lib/Analysis/CMakeLists.txt:1-13](), [README.md:84-94]()

## Backend Integration Architecture

The backend system demonstrates how triton-shared integrates with target-specific compilation and runtime systems. The CPU backend serves as the reference implementation.

**Backend Component Structure**

```mermaid
graph TB
    subgraph "Backend Interface"
        A["BaseBackend"]
        B["DriverBase"]
    end
    
    subgraph "CPU Backend Implementation"
        C["CPUBackend"]
        D["CPUDriver"]
        E["CPULauncher"]
        F["CPUUtils"]
    end
    
    subgraph "Runtime Generation"
        G["_generate_launcher()"]
        H["compile_module()"]
        I["launch() function"]
    end
    
    subgraph "External Dependencies"
        J["LLVM Tools<br/>mlir-opt, llc, clang++"]
        K["CRunnerUtils<br/>MLIR Runtime"]
        L["Python C API<br/>Extension Module"]
    end
    
    A --> C
    B --> D
    C --> E
    E --> F
    
    E --> G
    G --> H
    H --> I
    
    C --> J
    H --> K
    I --> L
```

**Backend Plugin Discovery**

The backend system uses environment-based plugin discovery through `TRITON_PLUGIN_DIRS`, enabling modular backend registration without core modification.

Sources: [backend/compiler.py:206-276](), [backend/driver.py:418-464](), [backend/driver.py:88-245]()

## Runtime Code Generation

triton-shared generates custom C++ launcher code for each kernel, enabling grid-based parallelism and Python integration. This runtime generation approach provides flexibility for target-specific optimizations.

**Runtime Generation Pipeline**

```mermaid
graph LR
    subgraph "Input Analysis"
        A["Kernel Signature"]
        B["Constants Analysis"]
        C["Type Mapping"]
    end
    
    subgraph "Code Generation"
        D["_generate_launcher()"]
        E["C++ Template<br/>Expansion"]
        F["Python C Extension<br/>Module Generation"]
    end
    
    subgraph "Compilation & Caching"
        G["compile_module()"]
        H["Cache Management<br/>get_cache_manager()"]
        I["Dynamic Loading<br/>importlib.util"]
    end
    
    subgraph "Execution"
        J["Grid Parallelization<br/>for(x,y,z) loops"]
        K["Sanitizer Support<br/>OpenMP, TSan"]
        L["Python Launch<br/>Interface"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
    
    G --> H
    H --> I
    I --> J
    
    J --> K
    K --> L
```

The runtime system supports advanced debugging features including AddressSanitizer (ASan) and ThreadSanitizer (TSan) through conditional compilation flags and runtime library linking.

Sources: [backend/driver.py:88-245](), [backend/driver.py:247-357](), [backend/driver.py:359-375]()

## Development and Testing Infrastructure

triton-shared includes comprehensive testing infrastructure that validates the compilation pipeline across multiple platforms and configurations.

**Testing Architecture Overview**

```mermaid
graph TB
    subgraph "Development Tools"
        A["triton-shared-opt<br/>CLI Testing Tool"]
        B["TRITON_SHARED_DUMP_PATH<br/>IR Debugging"]
        C["Environment Configuration<br/>LLVM_BINARY_DIR, etc."]
    end
    
    subgraph "Test Categories"
        D["MLIR Conversion Tests<br/>.mlir files"]
        E["Python Kernel Tests<br/>Runtime Validation"]
        F["Sanitizer Tests<br/>Memory Safety"]
        G["Cross-Platform Tests<br/>x86_64, ARM64"]
    end
    
    subgraph "CI/CD Pipeline"
        H["GitHub Actions<br/>Workflow Orchestration"]
        I["integration-tests.yml"]
        J["test-plugin.yml"]
        K["nightly-tests.yml"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> H
    E --> I
    F --> J
    G --> K
```

The testing infrastructure emphasizes both correctness validation through MLIR conversion tests and practical usage validation through Python kernel examples that demonstrate end-to-end compilation and execution.

Sources: [README.md:162-177](), [README.md:179-211](), [scripts/SANITIZER.md:13-42]()

---

# Page: Conversion Systems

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

# Page: Triton Arith to Linalg Conversion

# Triton Arith to Linalg Conversion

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



This page documents the primary conversion pass that transforms Triton arithmetic operations to Linalg operations using pattern matching and rewriting infrastructure. This conversion enables Triton arithmetic computations to be lowered to standard MLIR dialects for backend-agnostic execution.

For information about the complete pipeline that orchestrates multiple conversion stages, see [Triton to Linalg Experimental Pipeline](#3.2). For pointer-specific conversions, see [Triton to Structured Conversion](#3.3).

## Purpose and Architecture

The `TritonArithToLinalgPass` serves as a core transformation that converts high-level Triton operations into equivalent Linalg operations while preserving semantics and enabling optimization opportunities. The pass operates through a pattern-based rewriting system that matches specific Triton operations and replaces them with functionally equivalent Linalg constructs.

## Pass Architecture

```mermaid
graph TD
    subgraph "TritonArithToLinalgPass"
        A["TritonArithToLinalgPass"] --> B["Pattern Application"]
        B --> C["Target Configuration"]
        C --> D["Dialect Conversion"]
    end
    
    subgraph "Input Operations"
        E["tt.splat"] --> F["tt.broadcast"]
        F --> G["tt.transpose"]
        G --> H["tt.make_range"]
        H --> I["tt.load/tt.store"]
        I --> J["arithmetic operations"]
    end
    
    subgraph "Output Operations"
        K["linalg.fill"] --> L["linalg.generic"]
        L --> M["linalg.transpose"]
        M --> N["tensor.empty + linalg.generic"]
        N --> O["memref operations"]
        O --> P["arith/math operations"]
    end
    
    E --> A
    F --> A
    G --> A
    H --> A
    I --> A
    J --> A
    
    D --> K
    D --> L
    D --> M
    D --> N
    D --> O
    D --> P
    
    subgraph "Configuration Flags"
        Q["tensorPtrToLinalg"]
        R["pidsToFuncArgs"]
        S["addptrToLinalg"]
        T["assertToCf"]
        U["ttToFuncFunc"]
    end
    
    Q --> C
    R --> C
    S --> C
    T --> C
    U --> C
```

Sources: [lib/Conversion/TritonArithToLinalg/TritonArithToLinalgPass.cpp:39-242](), [lib/Conversion/TritonArithToLinalg/TritonArithToLinalg.cpp:51-104]()

## Core Conversion Patterns

The conversion system implements numerous pattern converters that handle specific Triton operations. Each converter extends `OpConversionPattern` and implements the `matchAndRewrite` method to perform the transformation.

### Tensor Operation Converters

```mermaid
graph LR
    subgraph "Triton Operations"
        A["SplatOp"]
        B["BroadcastOp"]
        C["TransOp"]
        D["MakeRangeOp"]
        E["ExpandDimsOp"]
    end
    
    subgraph "Conversion Patterns"
        F["SplatConverter"]
        G["BroadcastConverter"]
        H["TransposeConverter"]
        I["MakeRangeConverter"]
        J["ExpandDimsConverter"]
    end
    
    subgraph "Linalg Operations"
        K["linalg.fill"]
        L["linalg.generic"]
        M["linalg.transpose"]
        N["linalg.generic + linalg.index"]
        O["tensor.expand_shape"]
    end
    
    A --> F --> K
    B --> G --> L
    C --> H --> M
    D --> I --> N
    E --> J --> O
```

Sources: [include/triton-shared/Conversion/TritonArithToLinalg/ConversionPatterns.hpp:629-783]()

### Key Converter Implementations

| Converter | Input Operation | Output Operation | Implementation Location |
|-----------|----------------|------------------|------------------------|
| `SplatConverter` | `triton::SplatOp` | `linalg::FillOp` | [ConversionPatterns.hpp:629-650]() |
| `BroadcastConverter` | `triton::BroadcastOp` | `linalg::GenericOp` | [ConversionPatterns.hpp:652-697]() |
| `TransposeConverter` | `triton::TransOp` | `linalg::TransposeOp` | [ConversionPatterns.hpp:729-740]() |
| `MakeRangeConverter` | `triton::MakeRangeOp` | `linalg::GenericOp` | [ConversionPatterns.hpp:742-783]() |
| `MatmulConverter` | `triton::DotOp` | `linalg::MatmulOp` | [ConversionPatterns.hpp:1600-1700]() |

### Memory Operation Converters

```mermaid
graph TD
    subgraph "Memory Operations"
        A["LoadOp"] --> B["LoadConverter"]
        C["StoreOp"] --> D["StoreConverter"]
        E["MakeTensorPtrOp"] --> F["MakeTensorPtrConverter"]
    end
    
    subgraph "Pointer Analysis"
        G["PtrState"] --> H["Offset Calculation"]
        H --> I["Stride Calculation"]
        I --> J["Shape Analysis"]
    end
    
    subgraph "Output Operations"
        K["memref.copy"]
        L["bufferization.materialize_in_destination"]
        M["memref.cast"]
    end
    
    B --> G
    D --> G
    F --> G
    
    J --> K
    J --> L
    J --> M
```

Sources: [include/triton-shared/Conversion/TritonArithToLinalg/ConversionPatterns.hpp:272-556]()

## Pass Configuration Options

The `TritonArithToLinalgPass` supports several configuration flags that control which conversions are applied:

| Flag | Purpose | Default | Impact |
|------|---------|---------|---------|
| `tensorPtrToLinalg` | Convert tensor pointer operations | `false` | Enables conversion of `tt.load`, `tt.store`, `tt.int_to_ptr`, `tt.ptr_to_int` |
| `pidsToFuncArgs` | Convert program ID ops to function arguments | `false` | Adds `num_programs` and `program_id` arguments to functions |
| `addptrToLinalg` | Convert address pointer operations | `false` | Enables conversion of `tt.addptr` to Linalg operations |
| `assertToCf` | Convert assert operations to control flow | `false` | Converts `tt.assert` to `cf.assert` |
| `ttToFuncFunc` | Convert Triton functions to standard functions | `false` | Converts `tt.func` and `tt.return` to `func.func` and `func.return` |

Sources: [lib/Conversion/TritonArithToLinalg/TritonArithToLinalgPass.cpp:152-240]()

## Program Info Extension

When `pidsToFuncArgs` is enabled, the pass automatically extends function signatures to include program information:

- **num_programs**: 3 `i32` arguments representing the launch grid dimensions
- **program_id**: 3 `i32` arguments representing the current program position

This transformation is implemented by the `addProgramInfo` function which modifies function types, argument attributes, and block arguments.

Sources: [lib/Conversion/TritonArithToLinalg/TritonArithToLinalgPass.cpp:51-76]()

## Conversion Example

The following example demonstrates how a Triton kernel with reduction operations is converted:

**Input Triton IR:**
```mlir
tt.func public @unsplat_kernel(%arg0: !tt.ptr<i32>) {
  %cst = arith.constant dense<42> : tensor<1xi32>
  %0 = tt.splat %arg0 : !tt.ptr<i32> -> tensor<1x!tt.ptr<i32>>
  %1 = tt.load %0 : tensor<1x!tt.ptr<i32>>
  %2 = arith.cmpi sgt, %1, %cst : tensor<1xi32>
  %3 = "tt.reduce"(%2) <{axis = 0 : i32}> ({
  ^bb0(%arg1: i1, %arg2: i1):
    tt.reduce.return %arg1 : i1
  }) : (tensor<1xi1>) -> i1
  tt.return
}
```

**Output Linalg IR:**
```mlir
func.func @unsplat_kernel(%arg0: memref<*xi32>, ...) {
  %cst_42 = arith.constant 42 : i32
  %0 = tensor.empty() : tensor<1xi32>
  %1 = linalg.fill ins(%cst_42 : i32) outs(%0 : tensor<1xi32>) -> tensor<1xi32>
  %2 = linalg.generic {...} ins(...) outs(...) {
    // Element-wise comparison logic
  } -> tensor<1xi1>
  %extracted = tensor.extract %2[%c0] : tensor<1xi1>
  func.return
}
```

Sources: [test/Conversion/TritonToLinalgExperimental/reduce_unsplat.mlir:1-51]()

## Pattern Population Functions

The conversion patterns are organized into several population functions:

- `populateTritonArithToLinalgConversionPatterns`: Main pattern population including arithmetic, tensor, and memory operations
- `populateTritonTensorPtrConversionPatterns`: Specialized patterns for tensor pointer operations
- `populateTritonArithToLinalgCanonicalizationPatterns`: Canonicalization patterns for min/max operations

These functions are called during pass initialization to register the appropriate conversion patterns based on configuration flags.

Sources: [lib/Conversion/TritonArithToLinalg/TritonArithToLinalg.cpp:37-104]()

---

# Page: Triton to Linalg Experimental Pipeline

# Triton to Linalg Experimental Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Conversion/TritonToLinalgExperimental/Passes.h](include/triton-shared/Conversion/TritonToLinalgExperimental/Passes.h)
- [include/triton-shared/Conversion/TritonToLinalgExperimental/Passes.td](include/triton-shared/Conversion/TritonToLinalgExperimental/Passes.td)
- [lib/Conversion/TritonToLinalgExperimental/CMakeLists.txt](lib/Conversion/TritonToLinalgExperimental/CMakeLists.txt)
- [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp](lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp)

</details>



The Triton to Linalg Experimental Pipeline is a comprehensive multi-stage conversion system that orchestrates the transformation of Triton IR through various intermediate representations to reach the Linalg dialect. Unlike direct conversion approaches, this experimental pipeline provides a structured pathway that handles complex pointer analysis, memory operations, and type reconciliation through intermediate dialects.

This pipeline represents an alternative approach to the single-stage [Triton Arith to Linalg Conversion](#3.1), offering more sophisticated handling of pointer operations and memory patterns.

## Pipeline Architecture Overview

The experimental pipeline implements a multi-stage conversion strategy that decomposes the complex transformation from Triton IR to Linalg into manageable phases. Each stage handles specific aspects of the conversion, enabling better analysis and optimization opportunities.

**Multi-Stage Conversion Pipeline**
```mermaid
flowchart TD
    TritonIR["Triton IR<br/>tt.* operations"] --> TritonToStructured["createTritonToStructuredPass"]
    TritonToStructured --> StructuredIR["TritonStructured IR<br/>tts.* operations"]
    
    StructuredIR --> TritonToUnstructured["createTritonToUnstructuredPass"]
    TritonToUnstructured --> UnstructuredIR["Unstructured IR<br/>Base + Offset"]
    
    UnstructuredIR --> TritonArithToLinalg["createTritonArithToLinalgPass"]
    TritonArithToLinalg --> LinalgIR["Linalg IR<br/>linalg.* operations"]
    
    StructuredIR --> StructuredToMemref["createStructuredToMemrefPass"]
    UnstructuredIR --> UnstructuredToMemref["createUnstructuredToMemrefPass"]
    LinalgIR --> TritonPtrToMemref["createTritonPtrToMemrefPass"]
    
    StructuredToMemref --> MemrefIR["MemRef IR<br/>memref.* operations"]
    UnstructuredToMemref --> MemrefIR
    TritonPtrToMemref --> MemrefIR
    
    MemrefIR --> TritonToPtr["createTritonToPtrPass"]
    TritonToPtr --> PtrIR["Ptr Dialect<br/>ptr.* operations"]
    
    PtrIR --> ReconcilePtrCasts["createReconcilePtrCastsPass"]
    ReconcilePtrCasts --> FinalIR["Reconciled IR"]
```

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:52-89]()

## Core Implementation: TritonToLinalgExperimentalPass

The `TritonToLinalgExperimentalPass` serves as the orchestrator for the entire multi-stage conversion pipeline. It configures and executes a sequence of specialized passes to transform Triton IR through intermediate representations.

**Pass Implementation Structure**
```mermaid
classDiagram
    class TritonToLinalgExperimentalPass {
        +runOnOperation()
        +getDependentDialects(DialectRegistry)
        -enableMakeGatherScatterTensorPtr: bool
        -enableCollapseShape: bool
    }
    
    class PassManager {
        +addPass(Pass)
        +runPipeline()
    }
    
    class DialectRegistry {
        +insert~FuncDialect~()
        +insert~LinalgDialect~()
        +insert~TritonStructuredDialect~()
        +insert~TPtrDialect~()
    }
    
    TritonToLinalgExperimentalPass --> PassManager : "creates and configures"
    TritonToLinalgExperimentalPass --> DialectRegistry : "registers dialects"
```

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:39-50](), [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:52-89]()

## Pipeline Configuration Options

The experimental pipeline provides several configuration options to control its behavior:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `enableMakeGatherScatterTensorPtr` | bool | true | Enable support for gather/scatter tensor pointer operations |
| `enableCollapseShape` | bool | false | Enable tensor dimension compression optimization |

Sources: [include/triton-shared/Conversion/TritonToLinalgExperimental/Passes.td:16-21]()

## Required Dialects

The pipeline operates across multiple MLIR dialects, requiring registration of all participating dialects:

| Dialect Category | Dialects |
|------------------|----------|
| **Core MLIR** | `func::FuncDialect`, `arith::ArithDialect`, `math::MathDialect` |
| **Tensor Operations** | `linalg::LinalgDialect`, `tensor::TensorDialect`, `memref::MemRefDialect` |
| **Control Flow** | `scf::SCFDialect`, `affine::AffineDialect` |
| **triton-shared Extensions** | `tts::TritonStructuredDialect`, `tptr::TPtrDialect`, `ptr::PtrDialect` |
| **Bufferization** | `bufferization::BufferizationDialect` |
| **Tiling Extensions** | `ttx::TritonTilingExtDialect` |

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:43-49]()

## Detailed Pipeline Execution Sequence

The experimental pipeline executes passes in a carefully orchestrated sequence to handle the complexity of Triton to Linalg conversion:

### Phase 1: Structured Conversion and Initial Cleanup
1. **`createTritonToStructuredPass`** - Transform Triton operations to structured representations with pointer analysis
2. **`createCSEPass`** - Eliminate common subexpressions
3. **`createCanonicalizerPass`** - Apply canonicalization patterns

### Phase 2: Dual-Path Conversion Strategy  
4. **`createTritonToUnstructuredPass`** - Create unstructured representations for complex pointer patterns
5. **`createTritonArithToLinalgPass`** - Convert arithmetic operations to Linalg (with `tensorPtrToLinalg=true`)

### Phase 3: Memory Operation Lowering
6. **`createStructuredToMemrefPass`** - Lower structured operations to memref operations  
7. **`createUnstructuredToMemrefPass`** - Lower unstructured operations to memref operations
8. **`createTritonPtrToMemrefPass`** - Handle remaining Triton pointer operations

### Phase 4: Pointer Type Reconciliation
9. **`createTritonToPtrPass`** - Convert remaining Triton pointer operations to Ptr dialect
10. **`createReconcileUnrealizedCastsPass`** - Clean up unrealized cast operations
11. **`createReconcilePtrCastsPass`** - Reconcile pointer type casts between dialects

### Phase 5: Final Optimization and Cleanup
12. **`createRemoveDeadValuesPass`** - Remove unused values, particularly loop iter-args
13. **`createCSEPass`** and **`createCanonicalizerPass`** - Final cleanup
14. **`createCollapseShapePass`** - Optional tensor dimension compression (if `enableCollapseShape=true`)

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:56-84]()

**Pipeline Execution Flow**
```mermaid
flowchart TD
    Start["Triton IR Input"] --> Phase1["Phase 1: Structured Conversion"]
    Phase1 --> TritonToStructured["createTritonToStructuredPass<br/>enableMakeGatherScatterTensorPtr"]
    TritonToStructured --> CSE1["createCSEPass"]
    CSE1 --> Canon1["createCanonicalizerPass"]
    
    Canon1 --> Phase2["Phase 2: Dual-Path Conversion"]
    Phase2 --> TritonToUnstructured["createTritonToUnstructuredPass"]
    TritonToUnstructured --> TritonArithToLinalg["createTritonArithToLinalgPass<br/>tensorPtrToLinalg=true"]
    
    TritonArithToLinalg --> Phase3["Phase 3: Memory Lowering"]
    Phase3 --> StructuredToMemref["createStructuredToMemrefPass"]
    StructuredToMemref --> UnstructuredToMemref["createUnstructuredToMemrefPass"]
    UnstructuredToMemref --> TritonPtrToMemref["createTritonPtrToMemrefPass"]
    
    TritonPtrToMemref --> Phase4["Phase 4: Pointer Reconciliation"]
    Phase4 --> TritonToPtr["createTritonToPtrPass"]
    TritonToPtr --> ReconcileUnrealized["createReconcileUnrealizedCastsPass"]
    ReconcileUnrealized --> ReconcilePtrCasts["createReconcilePtrCastsPass"]
    
    ReconcilePtrCasts --> Phase5["Phase 5: Final Optimization"]
    Phase5 --> RemoveDeadValues["createRemoveDeadValuesPass"]
    RemoveDeadValues --> CSE2["createCSEPass"]
    CSE2 --> Canon2["createCanonicalizerPass"]
    Canon2 --> CollapseCheck{enableCollapseShape?}
    CollapseCheck -->|true| CollapseShape["createCollapseShapePass"]
    CollapseCheck -->|false| FinalIR["Final Linalg + MemRef IR"]
    CollapseShape --> FinalIR
```

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:52-89]()

## Intermediate Dialect Strategy

The experimental pipeline leverages intermediate dialects to decompose the complex transformation problem:

### TritonStructured Dialect (`tts.*`)
Represents structured pointer operations where pointer arithmetic patterns are analyzed and represented explicitly. This enables better optimization of regular memory access patterns.

### TPtr Dialect (`tptr.*`) 
Provides pointer abstractions that bridge between Triton's pointer model and MLIR's memref model. The `tptr` dialect operations are designed to be easily analyzable and convertible to memref operations.

### Ptr Dialect (`ptr.*`)
Generic pointer operations from MLIR's pointer dialect, used as a final intermediate step before reaching memref operations.

**Dialect Transformation Flow**
```mermaid
flowchart LR
    TritonOps["tt.load<br/>tt.store<br/>tt.addptr"] --> StructuredOps["tts.load<br/>tts.store<br/>tts.pointer_arith"]
    StructuredOps --> TPtrOps["tptr.advance<br/>tptr.extract<br/>tptr.to_memref"]
    TPtrOps --> PtrOps["ptr.advance<br/>ptr.extract<br/>ptr.to_memref"] 
    PtrOps --> MemrefOps["memref.load<br/>memref.store<br/>memref.reinterpret_cast"]
    MemrefOps --> LinalgOps["linalg.generic<br/>linalg.fill<br/>linalg.reduce"]
```

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:8-21]()

## Key Conversion Features

### Gather/Scatter Tensor Pointer Support
The pipeline includes sophisticated support for gather/scatter operations through the `enableMakeGatherScatterTensorPtr` option. This enables handling of irregular memory access patterns that are common in sparse computations.

### Tensor Dimension Compression
The optional `createCollapseShapePass` improves the efficiency of Linalg operations by compressing tensor dimensions where possible. This optimization is particularly beneficial for:
- `linalg.broadcast` operations
- `linalg.transpose` operations  
- `linalg.fill` operations
- `linalg.reduce` operations

**CollapseShape Optimization Process**
```mermaid
flowchart TD
    Before["linalg.fill on<br/>tensor<1x32x1x64xf32>"] --> Analysis["Dimension Analysis<br/>Identify collapsible dims"]
    Analysis --> Collapse["tensor.collapse_shape<br/>[[0,1,2], [3]]"]
    Collapse --> OptimizedOp["linalg.fill on<br/>tensor<32x64xf32>"]
    OptimizedOp --> Expand["tensor.expand_shape<br/>[[0,1,2], [3]]"]
    Expand --> After["tensor<1x32x1x64xf32>"]
```

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:79-84](), [include/triton-shared/Conversion/TritonToLinalgExperimental/Passes.td:34-37]()

### Pointer Cast Reconciliation
The `createReconcilePtrCastsPass` handles the complex task of reconciling `unrealized_conversion_cast` operations between different pointer types (`tt.ptr`, `ptr.ptr`, `memref`). This ensures type consistency across the conversion pipeline.

Sources: [include/triton-shared/Conversion/TritonToLinalgExperimental/Passes.td:24-27]()

## Advanced Pipeline Features

### Dead Value Elimination
The pipeline includes targeted cleanup with `createRemoveDeadValuesPass`, which is particularly effective at removing unused loop iteration arguments created during the `triton-to-structured` conversion phase.

### Canonicalization Strategy
The pipeline applies canonicalization at strategic points:
1. **Early canonicalization** after structured conversion to simplify analysis
2. **Pre-collapse canonicalization** that rewrites `tensor.expand_shape(linalg.fill)` to `linalg.fill(tensor.expand_shape)` to enable more effective shape collapse
3. **Final canonicalization** for cleanup

### Pass Ordering Rationale
The specific ordering of passes is critical for correctness:
- **Structured conversion first** enables better pointer analysis
- **Dual-path lowering** handles both regular and irregular memory patterns
- **Reconciliation after all conversions** ensures type consistency
- **Collapse shape last** maximizes optimization opportunities after all transformations

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:73-84]()

## Relationship to Other Conversion Systems

The experimental pipeline orchestrates and integrates multiple conversion subsystems within triton-shared:

**Conversion System Integration**
```mermaid
flowchart TD
    ExperimentalPipeline["TritonToLinalgExperimentalPass"] --> TritonToStructured["TritonToStructured<br/>(Page 3.3)"]
    ExperimentalPipeline --> TritonToUnstructured["TritonToUnstructured<br/>(Page 3.4)"]
    ExperimentalPipeline --> TritonArithToLinalg["TritonArithToLinalg<br/>(Page 3.1)"]
    ExperimentalPipeline --> StructuredToMemref["StructuredToMemref<br/>(Page 3.5)"]
    ExperimentalPipeline --> UnstructuredToMemref["UnstructuredToMemref<br/>(Page 3.6)"]
    ExperimentalPipeline --> ReconcilePtrCasts["ReconcilePtrCasts<br/>(Page 3.7)"]
    
    subgraph "Other Conversion Approaches"
        DirectTritonToLinalg["Direct Triton to Linalg<br/>(Alternative approach)"]
        StandaloneConversions["Individual Pass Usage"]
    end
    
    ExperimentalPipeline -.-> |"Comprehensive alternative to"| DirectTritonToLinalg
    StandaloneConversions -.-> |"Individual components of"| ExperimentalPipeline
```

### Advantages of the Experimental Pipeline
- **Comprehensive coverage** of all Triton operation types
- **Better pointer analysis** through structured intermediate representations  
- **Type safety** with explicit reconciliation passes
- **Optimization opportunities** through multi-stage transformations
- **Modularity** with well-defined intermediate dialects

### Integration Points
| Conversion System | Role in Pipeline | Stage |
|-------------------|------------------|-------|
| **TritonToStructured** | Pointer pattern analysis | Phase 1 |
| **TritonToUnstructured** | Complex pointer handling | Phase 2 |
| **TritonArithToLinalg** | Arithmetic operation lowering | Phase 2 |
| **StructuredToMemref** | Regular memory operation lowering | Phase 3 |
| **UnstructuredToMemref** | Irregular memory operation lowering | Phase 3 |
| **ReconcilePtrCasts** | Type consistency enforcement | Phase 4 |

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:9-18](), [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:56-71]()

## Implementation Architecture

### Pass Dependencies and Build System

The experimental pipeline requires a comprehensive set of library dependencies to orchestrate all conversion stages:

**Build Dependencies**
```mermaid
graph TD
    TritonToLinalgExperimental --> TritonTilingExtIR
    TritonToLinalgExperimental --> MLIRArithDialect
    TritonToLinalgExperimental --> MLIRTensorDialect
    TritonToLinalgExperimental --> TPtrIR
    TritonToLinalgExperimental --> TritonIR
    TritonToLinalgExperimental --> TritonSharedAnalysis
    
    TritonToLinalgExperimental --> TritonArithToLinalg
    TritonToLinalgExperimental --> StructuredToMemref
    TritonToLinalgExperimental --> TritonToStructured
    TritonToLinalgExperimental --> TritonToUnstructured
    TritonToLinalgExperimental --> TritonPtrToMemref
    TritonToLinalgExperimental --> UnstructuredToMemref
```

Sources: [lib/Conversion/TritonToLinalgExperimental/CMakeLists.txt:16-38]()

### Source File Organization

The experimental pipeline implementation consists of multiple specialized source files:

| File | Purpose |
|------|---------|
| `TritonToLinalgExperimentalPass.cpp` | Main pipeline orchestration |
| `ReconcilePtrCastsPass.cpp` | Pointer type reconciliation |
| `TritonToPtrPass.cpp` | Triton to Ptr dialect conversion |
| `CollapseShape.cpp` | Tensor dimension optimization |

Sources: [lib/Conversion/TritonToLinalgExperimental/CMakeLists.txt:7-11]()

### Pass Registration and CLI Integration

The pipeline integrates with MLIR's pass infrastructure through tablegen-generated pass registration:

**Pass Definitions**
| Pass Name | CLI Argument | Target Operation |
|-----------|--------------|------------------|
| `TritonToLinalgExperimental` | `triton-to-linalg-experimental` | `mlir::ModuleOp` |
| `ReconcilePtrCasts` | `reconcile-ptr-casts` | `mlir::ModuleOp` |
| `TritonToPtr` | `triton-to-ptr` | `mlir::ModuleOp` |
| `CollapseShape` | `collapse-shape` | `mlir::ModuleOp` |

Sources: [include/triton-shared/Conversion/TritonToLinalgExperimental/Passes.td:13-37]()

### Error Handling and Pipeline Failure

The pipeline implements comprehensive error handling through MLIR's pass failure mechanism:

```cpp
if (failed(runPipeline(pm, getOperation()))) {
  signalPassFailure();
}
```

This ensures that any failure in the sub-passes properly propagates to indicate pipeline failure.

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:86-88]()

## Summary

The Triton to Linalg conversion is a key component in the triton-shared compilation pipeline that enables Triton programs to be lowered to standard MLIR dialects. It handles a wide range of Triton operations, from basic arithmetic to complex tensor manipulations and control flow. The conversion preserves the semantics of Triton programs while enabling further optimization and code generation through the MLIR infrastructure.

---

# Page: Triton to Structured Conversion

# Triton to Structured Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Conversion/TritonToStructured/Passes.td](include/triton-shared/Conversion/TritonToStructured/Passes.td)
- [include/triton-shared/Conversion/TritonToStructured/TritonToStructured.h](include/triton-shared/Conversion/TritonToStructured/TritonToStructured.h)
- [lib/Conversion/TritonPtrToMemref/TritonPtrToMemrefPass.cpp](lib/Conversion/TritonPtrToMemref/TritonPtrToMemrefPass.cpp)
- [lib/Conversion/TritonToStructured/TritonToStructuredPass.cpp](lib/Conversion/TritonToStructured/TritonToStructuredPass.cpp)
- [test/Conversion/TritonToStructured/tensor_indices_loop_iterargs_not_used_ptranalysis_prepass.mlir](test/Conversion/TritonToStructured/tensor_indices_loop_iterargs_not_used_ptranalysis_prepass.mlir)
- [test/Conversion/TritonToStructured/triton-to-structured-prepass.mlir](test/Conversion/TritonToStructured/triton-to-structured-prepass.mlir)
- [tools/triton-shared-opt/CMakeLists.txt](tools/triton-shared-opt/CMakeLists.txt)

</details>



## Purpose and Scope

The Triton to Structured Conversion system transforms Triton pointer types into structured representations that enable pointer analysis and efficient handling of memory access patterns in loops. This conversion is a critical preprocessing step that prepares Triton IR for subsequent analysis and lowering passes.

The conversion performs these key transformations:

1. Converts Triton pointer types to tuple types containing pointer, offset, and stride information
2. Decomposes these tuples into individual components for use in structured control flow
3. Integrates with PtrAnalysis to analyze pointer arithmetic sequences
4. Inserts `tts.get_structured_state` operations as placeholders for structured pointer state

This conversion specifically targets regular memory access patterns and works in conjunction with the PtrAnalysis system to understand pointer arithmetic sequences.

## System Architecture

**Title: Triton to Structured Conversion Pipeline**

```mermaid
flowchart TD
    TritonIR["Triton IR<br/>tt.ptr types"]
    
    subgraph "TritonToStructuredPass"
        Prepass1["Stage 1: Pointer to Tuple<br/>convertToPointerTupleWithOffsetsAndStrides()"]
        Prepass2["Stage 2: Tuple Decomposition<br/>decomposePointerTuple()"]
        PtrAnalysis["PtrAnalysis<br/>rewriteOp()"]
        Rewrite["Rewrite GetStructuredStateOp<br/>rewriteGetStructuredStateOp()"]
    end
    
    TupleIR["Tuple Type IR<br/>tuple<ptr, offset, stride>"]
    StructuredIR["Structured IR<br/>tts.get_structured_state ops"]
    FinalIR["Final Structured IR<br/>Analyzed pointer states"]
    
    TritonIR --> Prepass1
    Prepass1 --> TupleIR
    TupleIR --> Prepass2
    Prepass2 --> StructuredIR
    StructuredIR --> PtrAnalysis
    PtrAnalysis --> Rewrite
    Rewrite --> FinalIR
```

Sources: [lib/Conversion/TritonToStructured/TritonToStructuredPass.cpp:305-338]()

## Two-Stage Prepass Design

The conversion uses a two-stage prepass approach to handle the complexity of type conversions in SCF loops. This design overcomes limitations in MLIR's 1->N type conversion infrastructure when dealing with recursive type conversions.

### Stage 1: Pointer to Tuple Conversion

**Title: Type Conversion in convertToPointerTupleWithOffsetsAndStrides**

```mermaid
flowchart LR
    subgraph "Input Types"
        RankedTensor["RankedTensorType<br/>tensor<MxNx!tt.ptr<T>>"]
        PointerType["PointerType<br/>!tt.ptr<tensor<T>>"]
        IntTensor["RankedTensorType<br/>tensor<MxNxi32>"]
    end
    
    subgraph "Output Types" 
        TuplePtr["TupleType<br/>tuple<tensor<ptr>, offset, stride>"]
        TupleInt["TupleType<br/>tuple<tensor<i32>, offset, stride>"]
        TupleBlock["TupleType<br/>tuple<ptr, offset, stride>"]
    end
    
    RankedTensor --> TuplePtr
    PointerType --> TupleBlock
    IntTensor --> TupleInt
```

Sources: [lib/Conversion/TritonToStructured/TritonToStructuredPass.cpp:86-130]()

The first stage converts:
- **Unstructured pointers** (`tensor<!tt.ptr<type>>`) to tuple types
- **Block pointers** (`!tt.ptr<tensor<type>>`) to tuple types  
- **Integer tensors** that might be used in pointer arithmetic to tuple types

Key implementation details:
- Uses `getStructuredStateTupleType()` to create tuple types containing `{pointer, offset_0, offset_1, ..., stride_0, stride_1, ...}`
- Only converts tensor types with pointer elements or integer/index elements (excluding boolean tensors)
- Returns `std::nullopt` to allow other converters to handle non-pointer types

### Stage 2: Tuple Decomposition

**Title: Tuple Decomposition in decomposePointerTuple**

```mermaid
flowchart LR
    subgraph "Before Decomposition"
        Tuple["TupleType<br/>tuple<ptr, offset, stride>"]
        SCFFor1["scf.for with tuple iter_args"]
    end
    
    subgraph "After Decomposition"
        Individual["Individual Values<br/>ptr, offset, stride"]
        GetState["tts.get_structured_state<br/>placeholder op"]
        SCFFor2["scf.for with expanded iter_args"]
    end
    
    Tuple --> Individual
    SCFFor1 --> SCFFor2
    Individual --> GetState
```

Sources: [lib/Conversion/TritonToStructured/TritonToStructuredPass.cpp:173-242]()

The second stage performs 1->N type conversion:
- Decomposes tuple types into individual component values
- Creates `tts.get_structured_state` operations as placeholders
- Transforms `scf.for` loops to carry individual pointer state components as iter_args

## Type Converter Infrastructure

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `TypeConverter` | Handles type conversions and materializations | `addConversion()`, `addSourceMaterialization()`, `addTargetMaterialization()` |
| `UnrealizedConversionCastOp` | Temporary cast operations during conversion | Created by materialization hooks |
| `getStructuredStateTupleType()` | Creates tuple types for structured state | Returns `TupleType` with pointer + offsets + strides |

Sources: [lib/Conversion/TritonToStructured/TritonToStructuredPass.cpp:55-153]()

## PtrAnalysis Integration

The conversion integrates with the PtrAnalysis system to analyze pointer arithmetic sequences and compute structured pointer states.

**Title: PtrAnalysis Integration Flow**

```mermaid
flowchart TD
    GetState["tts.get_structured_state ops<br/>created by prepass"]
    PtrAnalysis["mlir::tts::PtrAnalysis<br/>initializeMaybeStructuredArgs()"]
    RewriteOp["ptrAnalysis.rewriteOp()<br/>analyze pointer arithmetic"]
    PtrState["PtrState computed<br/>for each pointer value"]
    RewriteGet["ptrAnalysis.rewriteGetStructuredStateOp()<br/>replace placeholders"]
    FinalIR["Final structured IR<br/>with computed states"]
    
    GetState --> PtrAnalysis
    PtrAnalysis --> RewriteOp
    RewriteOp --> PtrState
    PtrState --> RewriteGet
    RewriteGet --> FinalIR
```

Sources: [lib/Conversion/TritonToStructured/TritonToStructuredPass.cpp:324-337]()

### Key Operations

| Operation | Purpose | Generated By |
|-----------|---------|--------------|
| `tts.get_structured_state` | Placeholder for structured pointer state decomposition | Stage 2 prepass |
| `UnrealizedConversionCastOp` | Temporary type conversions during transformation | Type converter materializations |
| PtrState operations | Actual offset and stride computations | PtrAnalysis rewrite |

### Supported Pointer Types

The conversion handles these Triton pointer types:

1. **Unstructured Pointers**: `tensor<!tt.ptr<type>>` - Pointers in tensor form
2. **Block Pointers**: `!tt.ptr<tensor<type>>` - Pointers to tensor blocks  
3. **Integer Tensors**: `tensor<i32>`, `tensor<index>` - Used in pointer arithmetic

Sources: [lib/Conversion/TritonToStructured/TritonToStructuredPass.cpp:86-122]()

## Implementation Examples

### Example 1: Simple Loop with Pointer Iter Args

Original Triton IR:
```mlir
%11 = tt.addptr %10, %9 : tensor<2x2x!tt.ptr<f32>>, tensor<2x2xi32>
%20 = tt.addptr %18, %19 : tensor<2x2x!tt.ptr<f32>>, tensor<2x2xi32>
%23:2 = scf.for %arg8 = %c0_i32 to %c2_i32 step %c1_i32 
        iter_args(%arg9 = %11, %arg10 = %20) -> (tensor<2x2x!tt.ptr<f32>>, tensor<2x2x!tt.ptr<f32>>) {
  %24 = tt.load %arg9 : tensor<2x2x!tt.ptr<f32>>
  tt.store %arg10, %24 : tensor<2x2x!tt.ptr<f32>>
  %25 = tt.addptr %arg9, %22 : tensor<2x2x!tt.ptr<f32>>, tensor<2x2xi32>
  %26 = tt.addptr %arg10, %22 : tensor<2x2x!tt.ptr<f32>>, tensor<2x2xi32>
  scf.yield %25, %26 : tensor<2x2x!tt.ptr<f32>>, tensor<2x2x!tt.ptr<f32>>
}
```

After Prepass (run-prepass-only):
```mlir
%structured_1, %offsets_1, %strides_1 = "tts.get_structured_state"(%11) : (tensor<2x2x!tt.ptr<f32>>) -> (tensor<2x2x!tt.ptr<f32>>, index, index)
%structured_2, %offsets_2, %strides_2 = "tts.get_structured_state"(%20) : (tensor<2x2x!tt.ptr<f32>>) -> (tensor<2x2x!tt.ptr<f32>>, index, index)

%result:6 = scf.for %arg8 = %c0_i32 to %c2_i32 step %c1_i32 
           iter_args(%arg9 = %structured_1, %arg10 = %offsets_1, %arg11 = %strides_1, 
                     %arg12 = %structured_2, %arg13 = %offsets_2, %arg14 = %strides_2) 
           -> (tensor<2x2x!tt.ptr<f32>>, index, index, tensor<2x2x!tt.ptr<f32>>, index, index) {
  // loop body with decomposed state
  %new_structured_1, %new_offsets_1, %new_strides_1 = "tts.get_structured_state"(%updated_ptr_1) 
  %new_structured_2, %new_offsets_2, %new_strides_2 = "tts.get_structured_state"(%updated_ptr_2)
  scf.yield %new_structured_1, %new_offsets_1, %new_strides_1, %new_structured_2, %new_offsets_2, %new_strides_2
}
```

Sources: [test/Conversion/TritonToStructured/triton-to-structured-prepass.mlir:32-44]()

### Example 2: Integer Tensor Iter Args

When integer tensors are used in loops (potentially for pointer arithmetic), they also get structured state treatment:

Original:
```mlir
%0 = tt.make_range {end = 4 : i32, start = 0 : i32} : tensor<4xi32>
%2:2 = scf.for %arg1 = %c0_i32 to %c2_i32 step %c1_i32 
       iter_args(%arg2 = %0, %arg3 = %0) -> (tensor<4xi32>, tensor<4xi32>) {
  %5 = arith.addi %arg2, %cst : tensor<4xi32>
  %6 = arith.addi %arg3, %cst : tensor<4xi32>
  scf.yield %5, %6 : tensor<4xi32>, tensor<4xi32>
}
```

After Prepass:
```mlir
%structured, %offsets, %strides = "tts.get_structured_state"(%0) : (tensor<4xi32>) -> (tensor<4xi32>, index, index)
%2:6 = scf.for %arg1 = %c0_i32 to %c2_i32 step %c1_i32 
       iter_args(%arg2 = %structured, %arg3 = %offsets, %arg4 = %strides, 
                 %arg5 = %structured, %arg6 = %offsets, %arg7 = %strides) 
       -> (tensor<4xi32>, index, index, tensor<4xi32>, index, index) {
  // Updated operations with structured state
}
```

Sources: [test/Conversion/TritonToStructured/tensor_indices_loop_iterargs_not_used_ptranalysis_prepass.mlir:31-40]()

## Implementation Details

### Offset Bit Width Management

The unstructured conversion path allows configuring the bit width of offset calculations (default is 32 bits). If intermediate operations introduce larger bit widths, offsets are sign-extended as needed.

Source: [lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp:106-136]()

### Pointer Insight

A crucial insight that enables these conversions is that a Triton pointer (`tt.ptr`) implicitly contains:
1. A base pointer (typically from kernel arguments)
2. An offset (either a single value or a tensor of values)

By explicitly separating these two components, the conversion can handle pointer arithmetic operations more efficiently and limit the usage of the Triton pointer type.

Source: [lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp:76-91]()

## Summary

The Triton to Structured and Unstructured Conversion systems provide two parallel paths for transforming Triton IR into intermediate representations:

1. The Structured Conversion path handles regular memory access patterns, creating structured tensor pointers.
2. The Unstructured Conversion path handles irregular memory access patterns, transforming them into gather/scatter operations with explicit offsets.

These conversions are crucial steps in the triton-shared compiler pipeline, preparing the IR for further lowering to memref operations and eventually to hardware-specific code.

---

# Page: Triton to Unstructured Conversion

# Triton to Unstructured Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Conversion/TritonToUnstructured/CMakeLists.txt](lib/Conversion/TritonToUnstructured/CMakeLists.txt)
- [lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp](lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp)
- [test/Conversion/TritonToLinalgExperimental/conditional_ptr_as_src.mlir](test/Conversion/TritonToLinalgExperimental/conditional_ptr_as_src.mlir)
- [test/Conversion/TritonToStructured/conditional_ptr_as_src.mlir](test/Conversion/TritonToStructured/conditional_ptr_as_src.mlir)

</details>



This page documents the Triton to Unstructured conversion pass, which transforms Triton pointer operations into unstructured memory access patterns using base pointers and offset tensors. This conversion enables the lowering of complex pointer arithmetic to simple gather/scatter operations that can be efficiently compiled to target backends.

For information about structured pointer conversion that uses pointer analysis, see [Triton to Structured Conversion](#3.3). For the subsequent lowering to memref operations, see [Unstructured to Memref Conversion](#3.6).

## Purpose and Transformation Overview

The `TritonToUnstructuredPass` converts Triton pointer operations into a simpler form where all memory accesses use a single base pointer from kernel arguments combined with computed offset tensors. This transformation eliminates intermediate pointer-producing operations and consolidates memory access patterns into `tts.gather` and `tts.scatter` operations.

**Transformation Goal**: Convert chains of `tt.addptr`, `tt.splat`, and `tt.broadcast` operations into offset computation sequences that feed into gather/scatter operations with base pointers directly from kernel arguments.

```mermaid
graph TB
    subgraph "Before Transformation"
        A["tt.addptr %ptr, %offset1"] --> B["tt.splat %new_ptr"]
        B --> C["tt.addptr %splat_ptr, %offset2"]
        C --> D["tt.load %final_ptr"]
    end
    
    subgraph "After Transformation"
        E["arith.addi %offset1, %offset2"] --> F["tensor.splat %combined_offset"]
        F --> G["tts.gather %base_ptr[%offset_tensor]"]
    end
    
    A -.-> E
    D -.-> G
```

Sources: [lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp:8-45]()

## Algorithm and Implementation

### Core Data Structure

The pass uses a `PtrOffset` structure to track pointer decomposition:

| Field | Type | Purpose |
|-------|------|---------|
| `ptr` | `Value` | Source pointer from kernel argument |
| `ptrType` | `Type` | Original pointer type for type compatibility |
| `bitWidth` | `unsigned int` | Bit width for offset computations |
| `offset` | `Value` | Accumulated offset value |

### Worklist-Based Transformation

The algorithm follows a worklist-based approach implemented in `processUnstructuredPtrs()`:

```mermaid
graph TD
    A["Initialize worklist with pointer arguments"] --> B["Process each pointer use"]
    B --> C{"Operation Type?"}
    
    C -->|"tt.addptr"| D["Accumulate offsets with sign extension"]
    C -->|"tt.splat/broadcast"| E["Clone operation on offsets"]
    C -->|"tt.load/store"| F["Convert to gather/scatter"]
    C -->|"scf.for"| G["Update iter-args and results"]
    
    D --> H["Add result to worklist"]
    E --> H
    F --> I["Replace with tts operation"]
    G --> H
    
    H --> J{"Worklist empty?"}
    J -->|No| B
    J -->|Yes| K["Clean up deleted operations"]
```

Sources: [lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp:243-572]()

### Bit Width Management

The pass handles dynamic bit width extension to accommodate larger offsets:

```mermaid
graph LR
    A["Default 32-bit offset"] --> B{"Larger offset encountered?"}
    B -->|Yes| C["Sign-extend to larger width"]
    B -->|No| D["Keep current width"]
    C --> E["Update PtrOffset bitWidth"]
    D --> E
```

Sources: [lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp:335-349]()

## Supported Operations

### Pointer Arithmetic Operations

| Triton Operation | Transformation | Result |
|------------------|----------------|---------|
| `triton::AddPtrOp` | Offset accumulation | `arith.AddIOp` on offsets |
| `triton::SplatOp` | Offset broadcasting | Splat operation on offset tensor |
| `triton::BroadcastOp` | Offset broadcasting | Broadcast operation on offset tensor |
| `triton::ExpandDimsOp` | Offset shape manipulation | ExpandDims on offset tensor |

### Memory Operations

| Triton Operation | Unstructured Result |
|------------------|-------------------|
| `triton::LoadOp` | `tts::GatherOp` |
| `triton::StoreOp` | `tts::ScatterOp` |

### Control Flow Support

The pass handles `scf.ForOp` by updating iter-args and results to use offset types instead of pointer types:

Sources: [lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp:413-457]()

## Code Entity Relationships

```mermaid
graph TB
    subgraph "TritonToUnstructuredPass"
        A["TritonToUnstructuredPass::processUnstructuredPtrs()"]
        B["PtrOffset struct"]
        C["offsetMap: DenseMap<Value, PtrOffset>"]
        D["workList: queue<Value>"]
    end
    
    subgraph "Input Operations"
        E["triton::AddPtrOp"]
        F["triton::LoadOp"] 
        G["triton::StoreOp"]
        H["triton::SplatOp"]
    end
    
    subgraph "Output Operations"
        I["tts::GatherOp"]
        J["tts::ScatterOp"]
        K["arith::AddIOp"]
        L["tensor operations"]
    end
    
    A --> C
    A --> D
    C --> B
    
    E --> A
    F --> A
    G --> A
    H --> A
    
    A --> I
    A --> J
    A --> K
    A --> L
```

Sources: [lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp:219-589]()

## Limitations and Constraints

### Single Base Pointer Assumption

The current implementation assumes all memory accesses can be represented with a single base pointer and offset tensors. Operations like `triton::CatOp` that could create tensors with multiple base pointers are not supported:

```mlir
// Not supported: multiple bases after cat
%ptrs = tt.cat %in0_ptrs, %in1_ptrs, can_reorder=True
```

### Control Flow Restrictions

The pass fails when `tt.addptr` operations are found within `scf.if` operations, as it cannot guarantee that pointers from different branches have the same source:

Sources: [lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp:320-325]()

### Type Conversion Limitations

Unlike traditional MLIR ConversionPatternRewriter approaches, this pass uses manual worklist processing because TypeConverter doesn't support dynamic types based on values. This allows optimal bit width selection but requires careful IR state management.

Sources: [lib/Conversion/TritonToUnstructured/TritonToUnstructuredPass.cpp:126-136]()

## Example Transformation

Consider this conditional pointer usage pattern:

**Input MLIR**:
```mlir
%1 = scf.if %0 -> (!tt.ptr<f32>) {
  %9 = arith.muli %arg2, %c2_i32 : i32
  %10 = tt.addptr %arg0, %9 : !tt.ptr<f32>, i32
  scf.yield %10 : !tt.ptr<f32>
} else {
  %9 = tt.addptr %arg0, %arg2 : !tt.ptr<f32>, i32
  scf.yield %9 : !tt.ptr<f32>
}
%2 = tt.addptr %1, %c6_i32 : !tt.ptr<f32>, i32
%4 = tt.splat %2 : !tt.ptr<f32> -> tensor<4x!tt.ptr<f32>>
%5 = tt.addptr %4, %3 : tensor<4x!tt.ptr<f32>>, tensor<4xi32>
%6 = tt.load %5 : tensor<4x!tt.ptr<f32>>
```

The transformation decomposes this into offset computations and a final gather operation using the original base pointer `%arg0`.

Sources: [test/Conversion/TritonToStructured/conditional_ptr_as_src.mlir:1-36](), [test/Conversion/TritonToLinalgExperimental/conditional_ptr_as_src.mlir:1-58]()

---

# Page: Structured to Memref Conversion

# Structured to Memref Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Conversion/StructuredToMemref/StructuredToMemref.cpp](lib/Conversion/StructuredToMemref/StructuredToMemref.cpp)
- [lib/Conversion/StructuredToMemref/StructuredToMemrefPass.cpp](lib/Conversion/StructuredToMemref/StructuredToMemrefPass.cpp)
- [python/examples/test_index_select.py](python/examples/test_index_select.py)
- [python/examples/test_scalar_store.py](python/examples/test_scalar_store.py)
- [test/Conversion/StructuredToMemref/addptr_scalar_for.mlir](test/Conversion/StructuredToMemref/addptr_scalar_for.mlir)
- [test/Conversion/StructuredToMemref/addptr_scalar_for_2d.mlir](test/Conversion/StructuredToMemref/addptr_scalar_for_2d.mlir)
- [test/Conversion/StructuredToMemref/gather_scatter_ptr_in_loop_to_linalg.mlir](test/Conversion/StructuredToMemref/gather_scatter_ptr_in_loop_to_linalg.mlir)
- [test/Conversion/StructuredToMemref/gather_scatter_ptr_to_linalg.mlir](test/Conversion/StructuredToMemref/gather_scatter_ptr_to_linalg.mlir)
- [test/Conversion/StructuredToMemref/nested_loops.mlir](test/Conversion/StructuredToMemref/nested_loops.mlir)
- [test/Conversion/StructuredToMemref/ridiculously_nested_loops.mlir](test/Conversion/StructuredToMemref/ridiculously_nested_loops.mlir)
- [test/Conversion/StructuredToMemref/tensor_indices_loop_iterargs_nested.mlir](test/Conversion/StructuredToMemref/tensor_indices_loop_iterargs_nested.mlir)
- [test/Conversion/TritonToLinalgExperimental/mixed_structured_unstructured.mlir](test/Conversion/TritonToLinalgExperimental/mixed_structured_unstructured.mlir)
- [test/Conversion/TritonToStructured/gather_scatter_double_mod.mlir](test/Conversion/TritonToStructured/gather_scatter_double_mod.mlir)
- [test/Conversion/TritonToStructured/gather_scatter_ptr.mlir](test/Conversion/TritonToStructured/gather_scatter_ptr.mlir)
- [test/Conversion/TritonToStructured/gather_scatter_ptr_3d.mlir](test/Conversion/TritonToStructured/gather_scatter_ptr_3d.mlir)
- [test/Conversion/TritonToStructured/index_select_row_i64_index.mlir](test/Conversion/TritonToStructured/index_select_row_i64_index.mlir)
- [test/Conversion/TritonToStructured/index_select_row_with_mod_plus_offset.mlir](test/Conversion/TritonToStructured/index_select_row_with_mod_plus_offset.mlir)

</details>



This page documents the Structured to Memref conversion system, which transforms operations from the TritonStructured dialect (`tts.*`) into standard MLIR memref operations. This conversion represents the final lowering stage from structured pointer abstractions to concrete memory operations.

For information about the initial conversion from Triton IR to structured representations, see [Triton to Structured Conversion](#3.3). For the complete experimental pipeline, see [Triton to Linalg Experimental Pipeline](#3.2).

## Architecture Overview

The Structured to Memref conversion system operates through a set of specialized conversion patterns that transform structured pointer operations into memref operations, handling complex memory access patterns including gather/scatter operations and wraparound scenarios.

### Core Conversion Flow

```mermaid
graph TD
    A["tts::MakeTensorPtrOp"] --> B["MakeTensorPtrConverter"]
    C["tts::MakeGatherScatterTensorPtrOp"] --> D["MakeGatherScatterTensorPtrConverter"] 
    E["tts::LoadOp"] --> F["LoadConverter"]
    G["tts::StoreOp"] --> H["StoreConverter"]
    
    B --> I["memref::ReinterpretCastOp"]
    D --> J["Base pointer preserved"]
    F --> K["memref::CopyOp + bufferization::ToTensorOp"]
    H --> L["bufferization::MaterializeInDestinationOp"]
    
    I --> M["Standard memref operations"]
    J --> M
    K --> M
    L --> M
    
    N["PtrToUnrankedMemrefConverter"] --> O["Type conversion: !tt.ptr<T> → memref<*xT>"]
```

**Diagram: Structured to Memref Conversion Architecture**

Sources: [lib/Conversion/StructuredToMemref/StructuredToMemref.cpp:227-597](), [lib/Conversion/StructuredToMemref/StructuredToMemrefPass.cpp:44-66]()

## Key Converter Classes

### MakeTensorPtrConverter

The `MakeTensorPtrConverter` handles three distinct pointer types:

| Pointer Type | Description | Conversion Strategy |
|--------------|-------------|-------------------|
| Block Pointers | `!tt.ptr<tensor<AxBxCxbf16>>` | Direct `memref::ReinterpretCastOp` |
| Structured Pointers | `tensor<AxBxCx!tt.ptr<bf16>>` | Direct `memref::ReinterpretCastOp` |
| Split Pointers | Pointers requiring wraparound | Side-by-side or stacked cast ops |

The converter analyzes pointer shapes to determine handling strategy:

```mermaid
graph TD
    A["MakeTensorPtrConverter::matchAndRewrite"] --> B{"isBlockPtr()"}
    A --> C{"isStructuredPtr()"}
    A --> D{"isSplitPtr()"}
    
    B -->|Yes| E["rewriteBlockPtr()"]
    C -->|Yes| F["rewriteStructuredPtr()"]
    D -->|Yes| G["rewriteSplitPtr()"]
    
    E --> H["memref::ReinterpretCastOp"]
    F --> H
    G --> I{"Split dimension analysis"}
    
    I -->|parentShape[0] dynamic/non-zero| J["createStackedCastOps()"]
    I -->|parentShape[1] dynamic/non-zero| K["createSideBySideCastOps()"]
    
    J --> L["UnrealizedConversionCastOp with WRAP_STACKED"]
    K --> M["UnrealizedConversionCastOp with WRAP_SIDE_BY_SIDE"]
```

**Diagram: MakeTensorPtrConverter Decision Flow**

Sources: [lib/Conversion/StructuredToMemref/StructuredToMemref.cpp:553-575](), [lib/Conversion/StructuredToMemref/StructuredToMemref.cpp:465-502]()

### Gather/Scatter Conversion

The `MakeGatherScatterTensorPtrConverter` preserves gather/scatter operations for later processing:

```mermaid
graph LR
    A["tts::MakeGatherScatterTensorPtrOp"] --> B["MakeGatherScatterTensorPtrConverter"]
    B --> C["adaptor.getBase()"]
    C --> D["Base pointer preserved for load/store processing"]
```

**Diagram: Gather/Scatter Pointer Preservation**

Sources: [lib/Conversion/StructuredToMemref/StructuredToMemref.cpp:578-597]()

## Memory Layout Handling

### Wraparound Scenarios

The system handles two types of memory wraparound:

#### Side-by-Side Wraparound
```mermaid
graph TD
    A["Target Memory Layout"] --> B["targetOffset % N = x"]
    B --> C["nextOffset = x + colSize"]
    C --> D["clampedOffset = min(nextOffset, N)"]
    D --> E["d1 = clampedOffset - x"]
    D --> F["d2 = colSize - d1"]
    
    E --> G["First chunk: sizes[rowSize, d1]"]
    F --> H["Second chunk: sizes[rowSize, d2]"]
    
    G --> I["createSideBySideCastOps()"]
    H --> I
```

**Diagram: Side-by-Side Wraparound Calculation**

#### Stacked Wraparound
```mermaid
graph TD
    A["Target Memory Layout"] --> B["wrappedAroundOff = targetOffset % strideRow"]
    B --> C["clampedOff = modRow + wrappedAroundOff"]
    C --> D["d1 = (clampedOff - targetOffset) / strideRow"]
    D --> E["d2 = rowSize - d1"]
    
    E --> F["First chunk: sizes[d1, colSize]"]
    E --> G["Second chunk: sizes[d2, colSize]"]
    
    F --> H["createStackedCastOps()"]
    G --> H
```

**Diagram: Stacked Wraparound Calculation**

Sources: [lib/Conversion/StructuredToMemref/StructuredToMemref.cpp:264-463]()

## Load and Store Conversion

### LoadConverter Patterns

The `LoadConverter` handles both structured and masked loads:

| Load Type | Implementation | Memory Operations |
|-----------|----------------|-------------------|
| Structured Load | Direct memory copy | `memref::CopyOp` |
| Masked Load | Conditional copy with padding | `memref::SubViewOp` + `memref::CopyOp` |
| Wraparound Load | Split memory operations | Multiple `memref::CopyOp` operations |

### Gather Operation Processing

For gather operations, the converter generates element-wise loops:

```mermaid
graph TD
    A["tts::LoadOp with gather pointer"] --> B["Extract gather offsets"]
    B --> C["Create result allocation"]
    C --> D["Loop over gather dimension"]
    D --> E["Extract offset element"]
    E --> F["Create memref::ReinterpretCastOp"]
    F --> G["memref::SubViewOp for bounds"]
    G --> H["memref::CopyOp to result"]
    H --> I{"More elements?"}
    I -->|Yes| D
    I -->|No| J["bufferization::ToTensorOp"]
```

**Diagram: Gather Load Processing**

Sources: [lib/Conversion/StructuredToMemref/StructuredToMemref.cpp:836-908](), [lib/Conversion/StructuredToMemref/StructuredToMemref.cpp:1117-1229]()

## Utility Functions

### Memory Layout Utilities

Key utility functions support the conversion process:

- `getMixedStridesForMemref()` - Adjusts zero strides for memref compatibility
- `accumulateTargetOffset()` - Computes target memory offsets
- `getResultMemrefType()` - Determines result memref types
- `fillWithValue()` - Handles mask padding with other values

### Stride Adjustment Logic

```mermaid
graph LR
    A["Original strides"] --> B{"size == 1 && stride == 0?"}
    B -->|Yes| C["Replace with accumulated size"]
    B -->|No| D["Keep original stride"]
    C --> E["Accumulate *= size"]
    D --> E
    E --> F["Continue for next dimension"]
```

**Diagram: Stride Adjustment for Memref Compatibility**

Sources: [lib/Conversion/StructuredToMemref/StructuredToMemref.cpp:108-128](), [lib/Conversion/StructuredToMemref/StructuredToMemref.cpp:130-159]()

## Integration with Pass Infrastructure

The `StructuredToMemrefPass` orchestrates the conversion:

```mermaid
graph TD
    A["StructuredToMemrefPass"] --> B["PtrToUnrankedMemrefConverter"]
    A --> C["RewritePatternSet with converters"]
    A --> D["ConversionTarget configuration"]
    
    B --> E["!tt.ptr<T> → memref<*xT, 0>"]
    C --> F["Pattern registration"]
    D --> G["Legal/Illegal operation marking"]
    
    F --> H["MakeTensorPtrConverter"]
    F --> I["MakeGatherScatterTensorPtrConverter"] 
    F --> J["LoadConverter"]
    F --> K["StoreConverter"]
    
    G --> L["Mark tts.* operations illegal"]
    G --> M["Mark memref.* operations legal"]
```

**Diagram: Pass Infrastructure Integration**

Sources: [lib/Conversion/StructuredToMemref/StructuredToMemrefPass.cpp:68-108]()

The pass marks `tts::LoadOp`, `tts::StoreOp`, and `tts::MakeTensorPtrOp` as illegal while allowing standard memref, linalg, and other core MLIR dialects as legal targets.

## Test Coverage and Examples

The system includes comprehensive test coverage demonstrating various conversion scenarios:

- **Gather/Scatter Operations**: [test/Conversion/TritonToStructured/gather_scatter_ptr.mlir:1-140]()
- **Loop Integration**: [test/Conversion/StructuredToMemref/gather_scatter_ptr_in_loop_to_linalg.mlir:1-300]()
- **Nested Loops**: [test/Conversion/StructuredToMemref/nested_loops.mlir:1-185]()
- **Index Select Patterns**: [python/examples/test_index_select.py:1-896]()

These tests validate the conversion from complex pointer arithmetic in Triton to efficient memref operations suitable for backend compilation.

---

# Page: Unstructured to Memref Conversion

# Unstructured to Memref Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp](lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp)
- [test/Conversion/StructuredToMemref/addptr_chain.mlir](test/Conversion/StructuredToMemref/addptr_chain.mlir)
- [test/Conversion/StructuredToMemref/addptr_scalar_loopback.mlir](test/Conversion/StructuredToMemref/addptr_scalar_loopback.mlir)
- [test/Conversion/StructuredToMemref/convert_addi_reduce.mlir](test/Conversion/StructuredToMemref/convert_addi_reduce.mlir)
- [test/Conversion/StructuredToMemref/convert_argmin_argmax.mlir](test/Conversion/StructuredToMemref/convert_argmin_argmax.mlir)
- [test/Conversion/StructuredToMemref/early_return.mlir](test/Conversion/StructuredToMemref/early_return.mlir)
- [test/Conversion/StructuredToMemref/kernel-05-layer-norm-fwd.mlir](test/Conversion/StructuredToMemref/kernel-05-layer-norm-fwd.mlir)
- [test/Conversion/StructuredToMemref/scalar_store_loop_iterargs.mlir](test/Conversion/StructuredToMemref/scalar_store_loop_iterargs.mlir)
- [test/Conversion/StructuredToMemref/scalar_store_nested_loop.mlir](test/Conversion/StructuredToMemref/scalar_store_nested_loop.mlir)
- [test/Conversion/StructuredToMemref/scalar_store_no_iterargs.mlir](test/Conversion/StructuredToMemref/scalar_store_no_iterargs.mlir)

</details>



## Purpose and Scope

The Unstructured to Memref Conversion system transforms unstructured memory operations (`tts::GatherOp` and `tts::ScatterOp`) into memref, linalg, and affine dialect operations. This conversion handles memory accesses with arbitrary offset patterns that cannot be easily structured into regular array accesses.

This conversion represents the final lowering step for one branch of the triton-shared compilation pipeline: Triton IR → Unstructured IR → Memref IR. For information about the structured conversion path, see [Structured to Memref Conversion](#3.5). For the preceding unstructured conversion step, see [Triton to Unstructured Conversion](#3.4).

## Conversion Architecture

The unstructured to memref conversion operates on `tts::GatherOp` and `tts::ScatterOp` operations, which represent memory reads and writes with arbitrary offset tensors. The conversion strategy differs based on whether the operations work on scalars or tensors.

```mermaid
graph TD
    A["tts::GatherOp"] --> B{"Scalar or Tensor?"}
    C["tts::ScatterOp"] --> B
    
    B -->|"Scalar"| D["ScalarLoadConverter"]
    B -->|"Scalar"| E["ScalarStoreConverter"]
    B -->|"Tensor"| F["GatherConverter"]
    B -->|"Tensor"| G["ScatterConverter"]
    
    D --> H["memref.reinterpret_cast + affine.load"]
    E --> I["memref.reinterpret_cast + affine.store"]
    F --> J["linalg.generic with tensor.extract"]
    G --> K["linalg.generic with memref.store"]
    
    L["PtrToUnrankedMemrefConverter"] --> M["UnrankedMemRefType"]
    
    H --> N["Final Memref/Affine IR"]
    I --> N
    J --> N
    K --> N
```

Sources: [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp:71-158](), [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp:161-283](), [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp:286-379]()

## Type Conversion System

The conversion uses `PtrToUnrankedMemrefConverter` to transform Triton pointer types to memref types:

| Input Type | Output Type | Usage |
|------------|-------------|--------|
| `triton::PointerType` | `UnrankedMemRefType` | Base pointer conversion |
| Other types | Pass through | No conversion needed |

The type converter creates unranked memref types with address space 0 from the pointee type of Triton pointers. It also provides target materialization through `UnrealizedConversionCastOp` for intermediate type compatibility.

Sources: [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp:46-60]()

## Scalar Memory Operations

### Scalar Load Conversion

`ScalarLoadConverter` transforms scalar `tts::GatherOp` operations into direct memref access:

```mermaid
graph LR
    A["tts::GatherOp<scalar>"] --> B["arith.index_cast"]
    B --> C["memref.reinterpret_cast"]
    C --> D["affine.load"]
    
    E["Base Pointer"] --> C
    F["Scalar Offset"] --> B
    
    G["getMemrefTypeForScalarPtr"] --> C
    G --> H["MemRefType<[1], elemType>"]
```

The conversion creates a 1D memref view with dynamic offset and unit stride, then performs an affine load at index 0. The helper function `getMemrefTypeForScalarPtr` generates the appropriate memref type with strided layout.

Sources: [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp:71-113](), [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp:62-69]()

### Scalar Store Conversion

`ScalarStoreConverter` follows a similar pattern for `tts::ScatterOp` operations, using `memref.reinterpret_cast` and `affine.store` instead of load operations.

Sources: [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp:115-158]()

## Tensor Memory Operations

### Tensor Gather Conversion

`GatherConverter` transforms tensor `tts::GatherOp` operations into `linalg.generic` operations that iterate over offset tensors:

```mermaid
graph TD
    A["tts::GatherOp<tensor>"] --> B["memref.cast to 1D"]
    B --> C["bufferization.to_tensor"]
    C --> D["linalg.generic"]
    
    E["Offset Tensor"] --> D
    F["Optional Mask Tensor"] --> D
    G["tensor.empty"] --> D
    
    D --> H["tensor.extract from base"]
    H --> I["Conditional logic for mask"]
    I --> J["linalg.yield"]
    
    K["scf.if for mask handling"] --> L["Value or Other/Zero"]
    K --> J
```

The converter treats the base pointer as a 1D memref since offsets are relative to a collapsed base pointer. The `linalg.generic` operation uses parallel iterators and includes mask handling with conditional `scf.if` operations.

Sources: [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp:161-283]()

### Tensor Scatter Conversion

`ScatterConverter` creates `linalg.generic` operations that store values using offset tensors:

```mermaid
graph LR
    A["tts::ScatterOp<tensor>"] --> B["memref.cast to 1D"]
    A --> C["linalg.generic inputs"]
    
    C --> D["Offset Tensor"]
    C --> E["Value Tensor"] 
    C --> F["Optional Mask Tensor"]
    
    G["linalg.generic body"] --> H["arith.index_cast"]
    H --> I["memref.store"]
    
    J["scf.if for mask"] --> I
    J --> K["Conditional store"]
```

The scatter operation doesn't produce outputs, focusing solely on side effects through `memref.store` operations within the generic body.

Sources: [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp:286-379]()

## Pass Implementation

The `UnstructuredToMemrefPass` coordinates the conversion process:

| Component | Purpose |
|-----------|---------|
| `ConversionTarget` | Defines legal/illegal operations |
| `RewritePatternSet` | Contains conversion patterns |
| `PtrToUnrankedMemrefConverter` | Handles type transformations |

The pass marks `tts::GatherOp` and `tts::ScatterOp` as illegal while allowing standard memref, linalg, and affine operations. It applies all four converter patterns using partial conversion.

Sources: [lib/Conversion/UnstructuredToMemref/UnstructuredToMemrefPass.cpp:381-422]()

## Conversion Examples

### Scalar Store in Loop

Test case demonstrating scalar pointer arithmetic in loops:

```
// Input: tt.store %ptr, %value with addptr operations
// Output: memref.reinterpret_cast + affine.store pattern
```

The conversion transforms loop-carried pointer updates into index calculations with memref reinterpretation.

Sources: [test/Conversion/StructuredToMemref/scalar_store_loop_iterargs.mlir:1-38](), [test/Conversion/StructuredToMemref/scalar_store_no_iterargs.mlir:1-32]()

### Nested Loop Patterns

Complex nested loops with pointer arithmetic get converted to nested `scf.for` operations with proper index management:

```
// Input: Nested scf.for with tt.addptr and tt.store
// Output: Nested scf.for with arith operations and affine.store
```

Sources: [test/Conversion/StructuredToMemref/scalar_store_nested_loop.mlir:1-45]()

### Tensor Operations

Large tensor operations like layer normalization demonstrate the tensor conversion patterns with `linalg.generic` operations handling gather/scatter patterns for vectorized memory access.

Sources: [test/Conversion/StructuredToMemref/kernel-05-layer-norm-fwd.mlir:1-279]()

---

# Page: Pointer Type Conversion and Reconciliation

# Pointer Type Conversion and Reconciliation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Dialect/TPtr/IR/CMakeLists.txt](include/triton-shared/Dialect/TPtr/IR/CMakeLists.txt)
- [include/triton-shared/Dialect/TPtr/IR/TPtrDialect.h](include/triton-shared/Dialect/TPtr/IR/TPtrDialect.h)
- [include/triton-shared/Dialect/TPtr/IR/TPtrDialect.td](include/triton-shared/Dialect/TPtr/IR/TPtrDialect.td)
- [lib/Conversion/TritonToLinalgExperimental/ReconcilePtrCastsPass.cpp](lib/Conversion/TritonToLinalgExperimental/ReconcilePtrCastsPass.cpp)
- [lib/Conversion/TritonToLinalgExperimental/TritonToPtrPass.cpp](lib/Conversion/TritonToLinalgExperimental/TritonToPtrPass.cpp)
- [lib/Dialect/TPtr/IR/TPtrDialect.cpp](lib/Dialect/TPtr/IR/TPtrDialect.cpp)
- [python/examples/test_addptr.py](python/examples/test_addptr.py)
- [python/examples/test_mask.py](python/examples/test_mask.py)
- [python/examples/test_nested_loops.py](python/examples/test_nested_loops.py)
- [python/examples/test_tensor_index_iterargs.py](python/examples/test_tensor_index_iterargs.py)
- [test/Conversion/ReconcilePtrCasts/ptr_into_memref.mlir](test/Conversion/ReconcilePtrCasts/ptr_into_memref.mlir)
- [test/Conversion/TritonToPtr/cast_with_int_ptr.mlir](test/Conversion/TritonToPtr/cast_with_int_ptr.mlir)
- [test/Conversion/TritonToPtr/cat_and_where_on_ptrs.mlir](test/Conversion/TritonToPtr/cat_and_where_on_ptrs.mlir)
- [test/Conversion/TritonToPtr/dynamic_masked_load_store.mlir](test/Conversion/TritonToPtr/dynamic_masked_load_store.mlir)
- [test/Conversion/TritonToPtr/masked_load_store.mlir](test/Conversion/TritonToPtr/masked_load_store.mlir)
- [test/Conversion/TritonToPtr/regular_load_store.mlir](test/Conversion/TritonToPtr/regular_load_store.mlir)
- [test/Conversion/TritonToPtr/triton_tensor_ptr_ops.mlir](test/Conversion/TritonToPtr/triton_tensor_ptr_ops.mlir)

</details>



This document covers the TPtrDialect and associated passes that handle conversion between different pointer representations during the lowering process from Triton IR to target dialects. The system provides a bridge between Triton's typed pointer operations and MLIR's untyped pointer operations, while reconciling type conversions that occur during the transformation process.

For information about broader conversion systems, see [Conversion Systems](#3). For structured pointer analysis, see [Pointer Analysis](#4.1).

## Overview

The pointer type conversion and reconciliation system consists of three main components:

1. **TPtrDialect** - A temporary pointer dialect providing typed pointer operations
2. **TritonToPtrPass** - Converts Triton pointer operations to TPtr dialect operations  
3. **ReconcilePtrCastsPass** - Removes unrealized conversion casts and replaces them with proper TPtr operations

```mermaid
graph TD
    A["tt.ptr<T> (Triton Pointers)"] --> B["TritonToPtrPass"]
    B --> C["!ptr.ptr + unrealized_conversion_cast"]
    C --> D["ReconcilePtrCastsPass"]
    D --> E["!ptr.ptr (Clean Pointer Operations)"]
    
    F["TPtrDialect Operations"] --> G["tptr.to_memref"]
    F --> H["tptr.from_memref"] 
    F --> I["tptr.ptradd"]
    F --> J["tptr.type_offset"]
    
    B --> F
    D --> F
```

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToPtrPass.cpp:1-503](), [lib/Conversion/TritonToLinalgExperimental/ReconcilePtrCastsPass.cpp:1-171]()

## TPtrDialect Operations

The TPtrDialect provides essential operations for pointer manipulation and memory space bridging:

| Operation | Purpose | Example |
|-----------|---------|---------|
| `tptr.to_memref` | Convert pointer to memref | `%memref = tptr.to_memref %ptr : !ptr.ptr to memref<1xi32>` |
| `tptr.from_memref` | Convert memref to pointer | `%ptr = tptr.from_memref %memref : memref<1xi32> to !ptr.ptr` |
| `tptr.ptradd` | Add offset to pointer | `%new_ptr = tptr.ptradd %ptr %offset : !ptr.ptr, i32 to !ptr.ptr` |
| `tptr.type_offset` | Get size of type | `%size = tptr.type_offset i32 : i32` |
| `tptr.ptrtoint` | Convert pointer to integer | `%int = tptr.ptrtoint %ptr : !ptr.ptr to i64` |
| `tptr.inttoptr` | Convert integer to pointer | `%ptr = tptr.inttoptr %int : i64 to !ptr.ptr` |

Sources: [include/triton-shared/Dialect/TPtr/IR/TPtrDialect.td:62-149](), [lib/Dialect/TPtr/IR/TPtrDialect.cpp:32-51]()

## TritonToPtrPass Conversion

The `TritonToPtrPass` transforms Triton pointer operations to use the upstream Ptr dialect, handling the semantic differences between typed and untyped pointers.

```mermaid
graph LR
    subgraph "Triton Operations"
        A["tt.addptr"]
        B["tt.load"]
        C["tt.store"] 
        D["tt.bitcast"]
        E["tt.ptr_to_int"]
        F["tt.int_to_ptr"]
    end
    
    subgraph "TPtr/Ptr Operations"
        G["tptr.ptradd + type_offset"]
        H["tptr.to_memref + memref.load"]
        I["tptr.to_memref + memref.store"]
        J["no-op (removed)"]
        K["tptr.ptrtoint"]
        L["tptr.inttoptr"]
    end
    
    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
```

### Key Conversion Patterns

The `TritonPtrTypeConverter` handles type conversion from Triton's typed pointers to untyped `!ptr.ptr`:

```mlir
// Before: !tt.ptr<i32>
// After:  !ptr.ptr<#tptr.default_memory_space>
```

**AddPtrConverter** scales offsets by pointee type size since `!ptr.ptr` is opaque:

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToPtrPass.cpp:169-196]()

**LoadConverter** and **StoreConverter** convert pointer loads/stores to memref operations with optional masking:

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToPtrPass.cpp:201-292]()

**BitCastConverter** removes bitcast operations since `!ptr.ptr` has no pointee type:

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToPtrPass.cpp:148-164]()

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToPtrPass.cpp:415-441](), [lib/Conversion/TritonToLinalgExperimental/TritonToPtrPass.cpp:442-502]()

## ReconcilePtrCastsPass

The `ReconcilePtrCastsPass` cleans up unrealized conversion casts introduced during the conversion process, replacing them with proper TPtr dialect operations.

```mermaid
graph TD
    A["unrealized_conversion_cast chains"] --> B["SimplifyUnrealizedCast"]
    B --> C["Simplified cast chains"]
    
    C --> D{"Cast Direction?"}
    D -->|"memref → ptr"| E["FromMemrefConverter"]
    D -->|"ptr → memref"| F["ToMemrefConverter"]
    
    E --> G["tptr.from_memref"]
    F --> H["tptr.to_memref"]
    
    I["Unranked memref handling"] --> J["memref.cast to ranked"]
    J --> E
    J --> F
```

### Conversion Patterns

**SimplifyUnrealizedCast** removes intermediate conversion casts by chaining them directly:

Sources: [lib/Conversion/TritonToLinalgExperimental/ReconcilePtrCastsPass.cpp:46-72]()

**FromMemrefConverter** handles `memref → ptr` conversions, including unranked memref casting:

Sources: [lib/Conversion/TritonToLinalgExperimental/ReconcilePtrCastsPass.cpp:74-111]()

**ToMemrefConverter** handles `ptr → memref` conversions with dynamic shape support:

Sources: [lib/Conversion/TritonToLinalgExperimental/ReconcilePtrCastsPass.cpp:113-145]()

## Memory Space Handling

The `DefaultMemorySpaceAttr` provides a default memory space implementation required by the Ptr dialect:

```mlir
!ptr.ptr<#tptr.default_memory_space>
```

This attribute validates all memory operations (load, store, atomic operations, address space casts) by returning `true`, making it permissive for the conversion process.

Sources: [include/triton-shared/Dialect/TPtr/IR/TPtrDialect.td:47-53](), [lib/Dialect/TPtr/IR/TPtrDialect.cpp:53-89]()

## Integration with Conversion Pipeline

The pointer conversion passes integrate into the broader experimental conversion pipeline:

```mermaid
graph LR
    A["Triton IR"] --> B["TritonArithToLinalgPass"]
    B --> C["TritonToPtrPass"] 
    C --> D["ReconcilePtrCastsPass"]
    D --> E["Target Dialects"]
    
    F["TPtrDialect"] --> C
    F --> D
    
    G["Ptr Dialect"] --> E
    H["MemRef Dialect"] --> E
```

The passes ensure that:
1. Triton's typed pointer semantics are properly handled during conversion
2. Type safety is maintained through explicit scaling operations
3. Memory operations are correctly mapped to memref operations
4. Unrealized conversion casts are eliminated for clean final IR

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToPtrPass.cpp:452-496](), [lib/Conversion/TritonToLinalgExperimental/ReconcilePtrCastsPass.cpp:147-170]()

---

# Page: Analysis Systems

# Analysis Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Analysis/OpFoldResultUtils.h](include/triton-shared/Analysis/OpFoldResultUtils.h)
- [include/triton-shared/AnalysisStructured/PtrAnalysis.h](include/triton-shared/AnalysisStructured/PtrAnalysis.h)
- [include/triton-shared/Dialect/TritonStructured/IR/TritonStructuredDialect.td](include/triton-shared/Dialect/TritonStructured/IR/TritonStructuredDialect.td)
- [lib/Analysis/OpFoldResultUtils.cpp](lib/Analysis/OpFoldResultUtils.cpp)
- [lib/Analysis/PtrAnalysis.cpp](lib/Analysis/PtrAnalysis.cpp)
- [lib/AnalysisStructured/PtrAnalysis.cpp](lib/AnalysisStructured/PtrAnalysis.cpp)
- [lib/Dialect/TritonStructured/IR/TritonStructuredOps.cpp](lib/Dialect/TritonStructured/IR/TritonStructuredOps.cpp)
- [test/Conversion/TritonToStructured/gather_scatter_ptr_simple.mlir](test/Conversion/TritonToStructured/gather_scatter_ptr_simple.mlir)
- [test/Conversion/TritonToStructured/masked_ldst_2d.mlir](test/Conversion/TritonToStructured/masked_ldst_2d.mlir)

</details>



The Analysis Systems in triton-shared provide crucial infrastructure for understanding and transforming pointer arithmetic, memory access patterns, and value usage in Triton IR. These systems enable the conversion passes to make informed decisions about how to lower high-level Triton operations to structured representations and ultimately to target dialects like Linalg and MemRef.

For information about the conversion passes that utilize these analysis systems, see [Conversion Systems](#3). For details about specific pointer analysis implementations used during conversion, see [Pointer Analysis](#4.1) and [Mask Analysis](#4.2).

## Overview of Analysis Infrastructure

The analysis systems form the analytical foundation that supports triton-shared's conversion passes. The primary analysis components work together to decode complex pointer arithmetic patterns and enable structured transformations.

```mermaid
graph TB
    subgraph "Analysis Systems Architecture"
        PtrAnalysis["PtrAnalysis<br/>lib/AnalysisStructured/PtrAnalysis.cpp"]
        MaskAnalysis["MaskAnalysis<br/>triton-shared/Analysis/MaskAnalysis.h"]
        UseAnalysis["UseAnalysis<br/>Value Usage Tracking"]
        OpFoldUtils["OpFoldResultUtils<br/>lib/Analysis/OpFoldResultUtils.cpp"]
    end
    
    subgraph "Core Data Structures"
        PtrState["PtrState<br/>Pointer State Representation"]
        MaskState["MaskState<br/>Memory Access Patterns"]
    end
    
    subgraph "Conversion Passes"
        TritonToStructured["TritonToStructuredPass"]
        StructuredToMemref["StructuredToMemrefPass"]
        TritonArithToLinalg["TritonArithToLinalgPass"]
    end
    
    PtrAnalysis --> PtrState
    MaskAnalysis --> MaskState
    PtrAnalysis --> OpFoldUtils
    
    PtrState --> TritonToStructured
    MaskState --> StructuredToMemref
    UseAnalysis --> TritonArithToLinalg
    
    OpFoldUtils --> PtrAnalysis
    OpFoldUtils --> MaskAnalysis
```

**Analysis Systems Integration**

Sources: [lib/AnalysisStructured/PtrAnalysis.cpp:8-18](), [include/triton-shared/AnalysisStructured/PtrAnalysis.h:8-30](), [lib/Analysis/OpFoldResultUtils.cpp:8-18]()

## Pointer Analysis System

The pointer analysis system is the most comprehensive analysis component, responsible for decoding complex pointer arithmetic patterns and creating structured representations that enable efficient lowering to target dialects.

### PtrState Data Structure

The `PtrState` class serves as the central data structure for representing the results of pointer arithmetic analysis:

```mermaid
graph LR
    subgraph "PtrState Structure"
        offsets["offsets: SmallVector&lt;OpFoldResult&gt;<br/>Element-wise offsets"]
        sizes["sizes: SmallVector&lt;OpFoldResult&gt;<br/>Dimension sizes"]  
        strides["strides: SmallVector&lt;OpFoldResult&gt;<br/>Memory strides"]
        shape["shape: SmallVector&lt;OpFoldResult&gt;<br/>Modulo bounds"]
        source["source: Value<br/>Base pointer"]
        scalar["scalar: Value<br/>Scalar component"]
        order["order: SmallVector&lt;int32_t&gt;<br/>Block pointer order"]
    end
    
    subgraph "PtrState Types"
        structured["Structured Pointers<br/>dimIsStructured() == true"]
        unstructured["Unstructured Pointers<br/>For gather/scatter access"]  
        blockptr["Block Pointers<br/>isBlockPtr() == true"]
    end
    
    offsets --> structured
    offsets --> unstructured
    order --> blockptr
    shape --> structured
```

**PtrState Core Methods and Properties**

Sources: [include/triton-shared/AnalysisStructured/PtrAnalysis.h:52-129](), [lib/AnalysisStructured/PtrAnalysis.cpp:44-112]()

### Analysis Visitor Pattern

The `PtrAnalysis` class implements a comprehensive visitor pattern to traverse and analyze different Triton operations:

| Operation Category | Visitor Methods | Purpose |
|-------------------|----------------|---------|
| Arithmetic | `visitOperandAdd`, `visitOperandMul`, `visitOperandRem` | Decode arithmetic operations on pointers |
| Tensor Operations | `visitOperandMakeRange`, `visitOperandExpandDims`, `visitOperandBroadcast`, `visitOperandSplat` | Handle tensor shape manipulations |
| Pointer Operations | `visitOperandAddptr`, `visitOperandMakeTensorPtr` | Process pointer arithmetic and creation |
| Control Flow | `visitOperandForOp`, `rewriteForOp` | Analyze loops and pointer updates |

```mermaid
graph TD
    subgraph "PtrAnalysis Visitor Flow"
        visitOperand["visitOperand(Value, PtrState&)"]
        
        visitAdd["visitOperandAdd<br/>arith::AddIOp"]
        visitMul["visitOperandMul<br/>arith::MulIOp"] 
        visitRem["visitOperandRem<br/>arith::RemSIOp"]
        visitMakeRange["visitOperandMakeRange<br/>triton::MakeRangeOp"]
        visitAddPtr["visitOperandAddptr<br/>triton::AddPtrOp"]
        visitSplat["visitOperandSplat<br/>triton::SplatOp"]
        
        addState["PtrState::addState<br/>Combine two pointer states"]
        mulState["PtrState::mulState<br/>Scale pointer state"]
        rebuildGatherScatter["rebuildAsGatherScatter<br/>Handle unstructured access"]
    end
    
    visitOperand --> visitAdd
    visitOperand --> visitMul
    visitOperand --> visitRem
    visitOperand --> visitMakeRange
    visitOperand --> visitAddPtr
    visitOperand --> visitSplat
    
    visitAdd --> addState
    visitMul --> mulState
    visitRem --> rebuildGatherScatter
```

**Analysis Operation Dispatch**

Sources: [lib/AnalysisStructured/PtrAnalysis.cpp:629-675](), [lib/AnalysisStructured/PtrAnalysis.cpp:677-716](), [lib/AnalysisStructured/PtrAnalysis.cpp:718-797]()

### Structured vs Unstructured Analysis

The pointer analysis system supports two distinct analysis modes for handling different access patterns:

```mermaid
graph TB
    subgraph "Analysis Modes"
        structured["Structured Analysis<br/>isAnalysisingUnstructured = false"]
        unstructured["Unstructured Analysis<br/>isAnalysisingUnstructured = true"]
    end
    
    subgraph "Structured Patterns"
        contiguous["Contiguous Access<br/>Regular stride patterns"]
        modulo["Modulo Operations<br/>Wraparound behavior"]
        blockptr["Block Pointers<br/>tt.make_tensor_ptr"]
    end
    
    subgraph "Unstructured Patterns"  
        gather["Gather Operations<br/>Indirect memory access"]
        scatter["Scatter Operations<br/>Sparse writes"]
        irregular["Irregular Patterns<br/>Complex offset tensors"]
    end
    
    structured --> contiguous
    structured --> modulo  
    structured --> blockptr
    
    unstructured --> gather
    unstructured --> scatter
    unstructured --> irregular
    
    contiguous --> |"createTTSMakeTensorPtrOp"| TTSMakePtr["tts::MakeTensorPtrOp"]
    gather --> |"createTTSMakeGatherScatterTensorPtrOp"| TTSGatherPtr["tts::MakeGatherScatterTensorPtrOp"]
```

**Dual-Mode Analysis Architecture**

Sources: [lib/AnalysisStructured/PtrAnalysis.cpp:152-188](), [lib/AnalysisStructured/PtrAnalysis.cpp:564-627](), [lib/AnalysisStructured/PtrAnalysis.cpp:583-627]()

## Supporting Analysis Utilities

### OpFoldResult Utilities

The `OpFoldResultUtils` module provides essential utilities for working with MLIR's `OpFoldResult` type, which represents values that can be either compile-time constants or runtime values:

| Utility Function | Purpose | Usage in Analysis |
|-----------------|---------|------------------|
| `getIntAttr` | Extract integer constants | Detecting static offsets and strides |
| `hasConstZero` | Check for zero constants | Optimizing trivial cases |
| `addOFRs`, `mulOFRs` | Arithmetic on mixed values | Combining pointer state components |
| `ofrToIndexValue` | Convert to runtime values | Generating analysis results |
| `expandOFRIndex` | Type-aware expansion | Handling tensor type conversions |

```mermaid
graph LR
    subgraph "OpFoldResult Processing"
        input["OpFoldResult<br/>(Attribute | Value)"]
        
        constPath["Constant Path<br/>IntegerAttr"]
        valuePath["Runtime Path<br/>Value"]
        
        constOps["Constant Folding<br/>Compile-time arithmetic"]
        runtimeOps["Runtime Operations<br/>arith.addi, arith.muli"]
        
        result["OpFoldResult<br/>Optimized representation"]
    end
    
    input --> constPath
    input --> valuePath
    
    constPath --> constOps
    valuePath --> runtimeOps
    
    constOps --> result
    runtimeOps --> result
```

**OpFoldResult Utility Functions**

Sources: [lib/Analysis/OpFoldResultUtils.cpp:22-53](), [lib/Analysis/OpFoldResultUtils.cpp:165-196](), [lib/Analysis/OpFoldResultUtils.cpp:230-281]()

## Integration with Conversion Infrastructure

The analysis systems integrate tightly with triton-shared's conversion passes, providing the analytical foundation for transformation decisions:

```mermaid
graph TB
    subgraph "Analysis to Conversion Flow"
        analysis["PtrAnalysis<br/>Decode pointer arithmetic"]
        rewrite["Analysis Rewrite Methods"]
        conversion["Conversion Passes"]
        target["Target Operations"]
    end
    
    subgraph "Rewrite Methods"
        rewriteAddPtr["rewriteAddptrOp<br/>Transform tt.addptr"]
        rewriteLoad["rewriteLoadOp<br/>Transform tt.load"]  
        rewriteStore["rewriteStoreOp<br/>Transform tt.store"]
        rewriteFor["rewriteForOp<br/>Transform scf.for"]
    end
    
    subgraph "Target Operations"
        ttsMakePtr["tts.make_tptr<br/>Structured pointers"]
        ttsGatherPtr["tts.make_gather_scatter_tptr<br/>Unstructured access"]
        ttsLoad["tts.load<br/>Structured load"]
        ttsStore["tts.store<br/>Structured store"]
    end
    
    analysis --> rewrite
    rewrite --> rewriteAddPtr
    rewrite --> rewriteLoad
    rewrite --> rewriteStore  
    rewrite --> rewriteFor
    
    rewriteAddPtr --> ttsMakePtr
    rewriteAddPtr --> ttsGatherPtr
    rewriteLoad --> ttsLoad
    rewriteStore --> ttsStore
    
    conversion --> target
```

**Analysis-Driven Transformation Pipeline**

Sources: [lib/AnalysisStructured/PtrAnalysis.cpp:1345-1372](), [lib/AnalysisStructured/PtrAnalysis.cpp:1526-1572](), [lib/AnalysisStructured/PtrAnalysis.cpp:1629-1675]()

The analysis systems serve as the foundation for triton-shared's ability to understand and transform complex Triton pointer arithmetic into structured representations that can be efficiently lowered to target execution platforms.

---

# Page: Pointer Analysis

# Pointer Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Analysis/OpFoldResultUtils.h](include/triton-shared/Analysis/OpFoldResultUtils.h)
- [include/triton-shared/AnalysisStructured/PtrAnalysis.h](include/triton-shared/AnalysisStructured/PtrAnalysis.h)
- [include/triton-shared/Dialect/TritonStructured/IR/TritonStructuredDialect.td](include/triton-shared/Dialect/TritonStructured/IR/TritonStructuredDialect.td)
- [lib/Analysis/OpFoldResultUtils.cpp](lib/Analysis/OpFoldResultUtils.cpp)
- [lib/Analysis/PtrAnalysis.cpp](lib/Analysis/PtrAnalysis.cpp)
- [lib/AnalysisStructured/PtrAnalysis.cpp](lib/AnalysisStructured/PtrAnalysis.cpp)
- [lib/Dialect/TritonStructured/IR/TritonStructuredOps.cpp](lib/Dialect/TritonStructured/IR/TritonStructuredOps.cpp)
- [test/Conversion/TritonToStructured/gather_scatter_ptr_simple.mlir](test/Conversion/TritonToStructured/gather_scatter_ptr_simple.mlir)
- [test/Conversion/TritonToStructured/masked_ldst_2d.mlir](test/Conversion/TritonToStructured/masked_ldst_2d.mlir)

</details>



## Purpose and Scope

The Pointer Analysis system decodes complex pointer arithmetic patterns in Triton IR and transforms them into structured representations that can be efficiently lowered to target dialects. This analysis is a critical component of the conversion pipeline that enables triton-shared to understand and optimize memory access patterns.

The system analyzes sequences of pointer operations (`tt.addptr`, `tt.make_range`, `tt.expand_dims`, etc.) and arithmetic operations (`arith.addi`, `arith.muli`, `arith.remsi`) to extract structured information about memory layout, strides, offsets, and access patterns. This structured information is then used to generate `tts.make_tptr` and `tts.make_gather_scatter_tptr` operations that explicitly encode the memory access semantics.

For information about the broader conversion pipeline, see [Conversion Systems](#3). For details about the target TritonStructured dialect operations, see [Triton to Structured Conversion](#3.3).

## Core Data Structures

### PtrState Structure

The `PtrState` struct is the fundamental data structure that represents the decoded state of a pointer expression. It captures all the essential information needed to understand how memory is accessed.

```mermaid
graph TB
    subgraph "PtrState Components"
        A["offsets: SmallVector&lt;OpFoldResult&gt;"]
        B["sizes: SmallVector&lt;OpFoldResult&gt;"]
        C["strides: SmallVector&lt;OpFoldResult&gt;"]
        D["shape: SmallVector&lt;OpFoldResult&gt;"]
        E["order: SmallVector&lt;int32_t&gt;"]
        F["source: Value"]
        G["scalar: Value"]
    end
    
    subgraph "Pointer Types"
        H["Block Pointer<br/>(!tt.ptr&lt;tensor&lt;type&gt;&gt;)"]
        I["Structured Pointer<br/>(tensor&lt;!tt.ptr&lt;type&gt;&gt;)"]
        J["Gather/Scatter Pointer<br/>(unstructured access)"]
    end
    
    E --> H
    A --> I
    A --> J
    B --> I
    C --> I
    
    F --> K["Base Memory Address"]
    G --> L["Scalar Offset Value"]
```

**Sources:** [include/triton-shared/AnalysisStructured/PtrAnalysis.h:52-61](), [lib/AnalysisStructured/PtrAnalysis.cpp:44-48]()

### Key PtrState Methods

The `PtrState` class provides several important classification and manipulation methods:

| Method | Purpose |
|--------|---------|
| `isStructured()` | Determines if all dimensions have structured (non-tensor) offsets |
| `isBlockPtr()` | Checks if the pointer represents a block pointer (order field non-empty) |
| `hasModulo()` | Detects wraparound behavior in any dimension |
| `dimIsStructured(dim)` | Checks if a specific dimension has structured access |
| `getNonStructuredDim()` | Returns the dimension with unstructured access (gather/scatter) |

**Sources:** [lib/AnalysisStructured/PtrAnalysis.cpp:106-111](), [lib/AnalysisStructured/PtrAnalysis.cpp:83-98]()

## Analysis Process Flow

### Operation Visitor Pattern

The `PtrAnalysis` class uses a visitor pattern to recursively analyze pointer expressions. Each operation type has a dedicated visitor method that processes the operands and builds the corresponding `PtrState`.

```mermaid
graph TD
    A["visitOperand()"] --> B{"Operation Type?"}
    
    B --> C["visitOperandAdd()<br/>(arith.addi)"]
    B --> D["visitOperandMul()<br/>(arith.muli)"]
    B --> E["visitOperandRem()<br/>(arith.remsi)"]
    B --> F["visitOperandMakeRange()<br/>(tt.make_range)"]
    B --> G["visitOperandExpandDims()<br/>(tt.expand_dims)"]
    B --> H["visitOperandBroadcast()<br/>(tt.broadcast)"]
    B --> I["visitOperandSplat()<br/>(tt.splat)"]
    B --> J["visitOperandAddptr()<br/>(tt.addptr)"]
    
    C --> K["addState()"]
    D --> L["mulState()"]
    E --> M["Apply Modulo"]
    F --> N["Create Range State"]
    G --> O["Insert Dimension"]
    H --> P["Update Sizes"]
    I --> Q["Create Splat State"]
    J --> R["Combine Ptr + Offset"]
    
    K --> S["Combined PtrState"]
    L --> S
    M --> S
    N --> S
    O --> S
    P --> S
    Q --> S
    R --> S
```

**Sources:** [lib/AnalysisStructured/PtrAnalysis.cpp:629-675](), [include/triton-shared/AnalysisStructured/PtrAnalysis.h:199-203]()

### State Combination Operations

The analysis system provides sophisticated methods for combining `PtrState` objects when processing arithmetic operations:

#### Addition (`addState`)
Combines two pointer states for addition operations, handling cases where one state has a base pointer and the other has offsets.

```mermaid
graph LR
    A["PtrState A<br/>(base pointer)"] --> C["addState()"]
    B["PtrState B<br/>(offset pattern)"] --> C
    C --> D["Combined PtrState<br/>(base + offsets)"]
    
    subgraph "Addition Rules"
        E["Only one state can have source"]
        F["Offsets are added element-wise"]
        G["Strides are added element-wise"]
        H["Modulo constraints checked"]
    end
```

**Sources:** [lib/AnalysisStructured/PtrAnalysis.cpp:188-414]()

#### Multiplication (`mulState`)
Handles scalar multiplication of pointer states, typically used for stride scaling.

**Sources:** [lib/AnalysisStructured/PtrAnalysis.cpp:450-535]()

## Structured vs Unstructured Analysis

### Two-Phase Analysis Mode

The system operates in two distinct modes to handle complex pointer patterns involving both structured and unstructured components:

```mermaid
graph TB
    subgraph "Phase 1: Identification"
        A["isAnalysisingUnstructured = false"]
        B["Identify unstructured dimensions"]
        C["Build basic PtrState structure"]
    end
    
    subgraph "Phase 2: Detailed Analysis"
        D["isAnalysisingUnstructured = true"]
        E["Calculate strides/offsets for unstructured"]
        F["Handle modulo operations correctly"]
    end
    
    A --> B --> C
    C --> G["Switch to Phase 2 if needed"]
    G --> D --> E --> F
    
    H["Example: ptr + (row_offsets % mod + some_number) + row_indices"]
    I["Phase 1: Identify row_indices as unstructured"]
    J["Phase 2: Calculate proper offsets for row_indices"]
    
    H --> I --> J
```

**Sources:** [include/triton-shared/AnalysisStructured/PtrAnalysis.h:154-188]()

### Structured Pointer Characteristics

Structured pointers have regular, predictable access patterns:
- All offsets are scalar values or simple arithmetic expressions
- Memory access follows a regular stride pattern
- Can be efficiently lowered to memref operations

### Unstructured Pointer Characteristics  

Unstructured pointers have irregular access patterns:
- At least one dimension has tensor-typed offsets
- Typically result from gather/scatter operations
- Require special handling via `tts.make_gather_scatter_tptr`

**Sources:** [lib/AnalysisStructured/PtrAnalysis.cpp:78-104]()

## Output Generation

### Structured Tensor Pointer Creation

For structured access patterns, the analysis generates `tts.make_tptr` operations:

```mermaid
graph LR
    A["PtrState<br/>(structured)"] --> B["createTTSMakeTensorPtrOp()"]
    B --> C["tts.make_tptr"]
    
    subgraph "Generated Operation"
        D["base: source pointer"]
        E["sizes: tensor dimensions"]
        F["strides: memory strides"]
        G["offsets: base offsets"]
        H["shape: modulo bounds"]
        I["order: memory layout"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```

**Sources:** [lib/AnalysisStructured/PtrAnalysis.cpp:564-581]()

### Gather/Scatter Tensor Pointer Creation

For unstructured access patterns, the analysis generates `tts.make_gather_scatter_tptr` operations:

```mermaid
graph LR
    A["PtrState<br/>(unstructured)"] --> B["createTTSMakeGatherScatterTensorPtrOp()"]
    B --> C["tts.make_gather_scatter_tptr"]
    
    subgraph "Generated Operation"
        D["base: source pointer"]
        E["gather_scatter_offset: irregular offsets"]
        F["gather_scatter_dim: unstructured dimension"]
        G["sizes: tensor dimensions"]
        H["strides: regular strides"]
        I["offsets: regular offsets"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```

**Sources:** [lib/AnalysisStructured/PtrAnalysis.cpp:583-627]()

## Modulo and Wraparound Handling

### Modulo Operation Analysis

The system handles modulo operations (`arith.remsi`) to detect memory wraparound patterns:

```mermaid
graph TB
    A["arith.remsi operation"] --> B["visitOperandRem()"]
    B --> C{"Tensor Rank?"}
    
    C --> D["Rank 1:<br/>Apply modulo before expanding"]
    C --> E["Rank 2:<br/>Apply to non-singleton dimension"]
    
    D --> F["state.shape[0] = modulo_value"]
    E --> G{"Which dimension?"}
    
    G --> H["shape[0] == 1:<br/>state.shape[1] = modulo_value"]
    G --> I["shape[1] == 1:<br/>state.shape[0] = modulo_value"]
    
    subgraph "Example Pattern"
        J["(pid * BLOCK_SIZE + arange) % M"]
        K["Applied before expand_dims"]
    end
```

**Sources:** [lib/AnalysisStructured/PtrAnalysis.cpp:718-798]()

### Modulo Constraints

The system enforces several constraints on modulo operations:
- Only one operand in an addition can have modulo
- Multiple modulo operations in an expression are not supported
- Modulo with unstructured pointers requires special handling

**Sources:** [lib/AnalysisStructured/PtrAnalysis.cpp:341-411]()

## Loop Integration

### SCF For Loop Support

The analysis integrates with `scf.for` loops to handle evolving pointer states across iterations:

```mermaid
graph TB
    subgraph "Loop Analysis"
        A["getLoopInitArgPtrState()"]
        B["getLoopIterArgPtrState()"]
        C["getLoopResultPtrState()"]
        D["reconcileLoopPtrState()"]
    end
    
    subgraph "State Evolution"
        E["Init Args<br/>(initial state)"]
        F["Iter Args<br/>(current iteration)"]
        G["Result Values<br/>(final state)"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H["Map pointer states to<br/>loop-carried values"]
    
    I["Example: ptr += stride in loop"]
    J["Init: base_ptr, stride=S"]
    K["Iter: base_ptr + i*S, stride=S"]
    L["Result: base_ptr + N*S, stride=S"]
    
    I --> J --> K --> L
```

**Sources:** [include/triton-shared/AnalysisStructured/PtrAnalysis.h:334-341](), [lib/AnalysisStructured/PtrAnalysis.cpp:1436-1458]()

## Utility Functions and OpFoldResult Handling

### OpFoldResult Operations

The analysis relies heavily on `OpFoldResult` utilities for handling mixed constant/dynamic values:

| Function | Purpose |
|----------|---------|
| `addOFRs()` | Add two OpFoldResult values |
| `mulOFRs()` | Multiply two OpFoldResult values |  
| `expandOFRIndex()` | Expand scalar to tensor type |
| `ofrToIndexValue()` | Convert to index-typed value |
| `getIntAttr()` | Extract integer attribute if present |

**Sources:** [lib/Analysis/OpFoldResultUtils.cpp:165-281](), [include/triton-shared/Analysis/OpFoldResultUtils.h:22-68]()

### Constant Folding and Optimization

The utility functions perform constant folding when possible and generate minimal instruction sequences for dynamic cases:

```mermaid
graph LR
    A["OpFoldResult A"] --> C["Operation<br/>(add/mul/etc)"]
    B["OpFoldResult B"] --> C
    
    C --> D{"Both Constants?"}
    D --> E["Yes: Return<br/>folded constant"]
    D --> F["No: Generate<br/>runtime operation"]
    
    G["Example: offset + 0 → offset"]
    H["Example: stride * 1 → stride"]
    I["Example: 5 + 3 → 8"]
```

**Sources:** [lib/Analysis/OpFoldResultUtils.cpp:165-195](), [lib/Analysis/OpFoldResultUtils.cpp:230-281]()

---

# Page: Mask Analysis

# Mask Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Analysis/MaskAnalysis.h](include/triton-shared/Analysis/MaskAnalysis.h)
- [lib/Analysis/MaskAnalysis.cpp](lib/Analysis/MaskAnalysis.cpp)
- [python/examples/test_mask_loop_iter_arg.py](python/examples/test_mask_loop_iter_arg.py)
- [test/Conversion/TritonToStructured/mask_ld_st_scalar_dim.mlir](test/Conversion/TritonToStructured/mask_ld_st_scalar_dim.mlir)
- [test/Conversion/TritonToStructured/mask_loop_iter_arg.mlir](test/Conversion/TritonToStructured/mask_loop_iter_arg.mlir)

</details>



## Purpose and Scope

The Mask Analysis system analyzes memory access patterns in Triton operations to optimize load and store operations by determining the exact memory regions that need to be accessed. This analysis enables the conversion passes to generate efficient structured memory operations with precise bounds rather than relying on potentially inefficient masked operations.

The system decodes complex mask expressions built from range operations, comparisons, and logical operations to extract structured access patterns that can be lowered to optimized `memref` subviews and `tensor` slices. For information about the broader conversion infrastructure that uses this analysis, see [Conversion Systems](#3).

## Core Data Structure

The `MaskState` struct serves as the central representation for decoded mask patterns used in memory operations.

### MaskState Architecture

```mermaid
graph TB
    MaskState["MaskState"]
    
    subgraph "Core Fields"
        start["start: OpFoldResult<br/>Range start index"]
        end["end: OpFoldResult<br/>Range end index"]
        dims["dims: SmallVector&lt;OpFoldResult&gt;<br/>Access dimensions"]
        scalar["scalar: OpFoldResult<br/>Scalar value shortcut"]
        useUnsafeMask["useUnsafeMask: bool<br/>Unsafe mask flag"]
    end
    
    subgraph "State Types"
        RangeState["Range State<br/>start + end populated"]
        ScalarState["Scalar State<br/>scalar populated"]
        MaskOnlyState["Mask State<br/>dims only populated"]
    end
    
    subgraph "Key Methods"
        parse["parse(Value, Location, OpBuilder)"]
        getExtractSlice["getExtractSlice()"]
        getSubview["getSubview()"]
        getSideBySideSubviews["getSideBySideSubviews()"]
        getStackedSubviews["getStackedSubviews()"]
    end
    
    MaskState --> start
    MaskState --> end
    MaskState --> dims
    MaskState --> scalar
    MaskState --> useUnsafeMask
    
    MaskState --> RangeState
    MaskState --> ScalarState
    MaskState --> MaskOnlyState
    
    MaskState --> parse
    MaskState --> getExtractSlice
    MaskState --> getSubview
    MaskState --> getSideBySideSubviews
    MaskState --> getStackedSubviews
```

Sources: [include/triton-shared/Analysis/MaskAnalysis.h:47-161]()

### MaskState Lifecycle

The `MaskState` follows a three-stage lifecycle during mask analysis:

| Stage | Description | Fields Populated | Example Operations |
|-------|-------------|------------------|-------------------|
| 1. Range Creation | Initial range from `make_range` or arithmetic | `start`, `end`, `dims` OR `scalar` | `tt.make_range`, `arith.addi` |
| 2. Comparison | Range compared with scalar bounds | `dims` only | `arith.cmpi slt` |
| 3. Combination | Results combined via logical operations | `dims` only | `arith.andi`, `tt.broadcast` |

Sources: [include/triton-shared/Analysis/MaskAnalysis.h:35-46]()

## Operation Parsing Pipeline

The mask analysis system parses Triton IR operations recursively to build `MaskState` representations.

### Parsing Dispatch System

```mermaid
graph TD
    parse["MaskState::parse(Value, Location, OpBuilder)"]
    
    subgraph "Constant Operations"
        ConstantOp["arith::ConstantOp"] --> parseConstant["parseConstant()"]
        IntegerType["IntegerType scalar"] --> parseIntScalar["parseIntScalar()"]
    end
    
    subgraph "Arithmetic Operations"
        AddIOp["arith::AddIOp"] --> parseAdd["parseAdd()"]
        AndIOp["arith::AndIOp"] --> parseAnd["parseAnd()"]
        CmpIOp["arith::CmpIOp"] --> parseCmp["parseCmp()"]
        ExtSIOp["arith::ExtSIOp"] --> parseExtSI["parseExtSI()"]
    end
    
    subgraph "Triton Operations"
        MakeRangeOp["triton::MakeRangeOp"] --> parseMakeRange["parseMakeRange()"]
        BroadcastOp["triton::BroadcastOp"] --> parseBroadcast["parseBroadcast()"]
        SplatOp["triton::SplatOp"] --> parseSplat["parseSplat()"]
        ExpandDimsOp["triton::ExpandDimsOp"] --> parseExpandDims["parseExpandDims()"]
    end
    
    subgraph "Special Cases"
        LoopIterArg["Loop iteration argument"] --> parseLoopIterArg["parseLoopIterArg()"]
    end
    
    parse --> ConstantOp
    parse --> IntegerType
    parse --> AddIOp
    parse --> AndIOp
    parse --> CmpIOp
    parse --> ExtSIOp
    parse --> MakeRangeOp
    parse --> BroadcastOp
    parse --> SplatOp
    parse --> ExpandDimsOp
    parse --> LoopIterArg
```

Sources: [lib/Analysis/MaskAnalysis.cpp:30-57]()

### Comparison Operation Analysis

The `parseCmp` method handles the critical transformation from range comparisons to bounded access patterns:

```mermaid
graph TB
    parseCmp["parseCmp(arith::CmpIOp)"]
    
    subgraph "Supported Predicates"
        slt["slt/ult<br/>Less than comparison"]
        sge["sge against 0<br/>Greater-equal zero"]
    end
    
    subgraph "Scalar Comparison Cases"
        scalarCase["Both operands scalar<br/>dim = lhs < rhs ? lhs.dim : 0"]
    end
    
    subgraph "Range Comparison Cases"
        rangeCase["LHS range, RHS scalar<br/>newEnd = min(end, scalar)<br/>newEnd = max(newEnd, start)<br/>dim = newEnd - start"]
        boundsCase["sge against 0<br/>dim = end (unchanged)"]
    end
    
    parseCmp --> slt
    parseCmp --> sge
    slt --> scalarCase
    slt --> rangeCase
    sge --> boundsCase
```

Sources: [lib/Analysis/MaskAnalysis.cpp:344-434]()

## Memory Operation Generation

The `MaskState` generates optimized memory operations by creating precise subviews and slices based on the analyzed access patterns.

### Memory Operation Types

```mermaid
graph LR
    subgraph "Input Types"
        TensorType["Tensor Operations"]
        MemRefType["MemRef Operations"]
    end
    
    subgraph "MaskState Methods"
        getExtractSlice["getExtractSlice()<br/>tensor::ExtractSliceOp"]
        getSubview["getSubview()<br/>memref::SubViewOp"]
    end
    
    subgraph "Advanced Operations"
        getSideBySideSubviews["getSideBySideSubviews()<br/>Side-by-side wrap-around"]
        getStackedSubviews["getStackedSubviews()<br/>Stacked wrap-around"]
    end
    
    TensorType --> getExtractSlice
    MemRefType --> getSubview
    getSubview --> getSideBySideSubviews
    getSubview --> getStackedSubviews
```

Sources: [lib/Analysis/MaskAnalysis.cpp:59-186]()

### Wrap-around Memory Layout Handling

The system handles complex memory layouts where data wraps around buffer boundaries:

```mermaid
graph TB
    subgraph "Side-by-Side Wrap-around"
        sideBySide["Original Buffer Layout<br/>|  block2  |  block1    |<br/>After copy:<br/>|  block1     | block2 |"]
        
        sideBySideFormula["colView1 = min(colFull, col1)<br/>colView2 = colFull - colView1<br/>rowView1 = rowView2 = rowFull"]
    end
    
    subgraph "Stacked Wrap-around"
        stacked["Vertical stacking of blocks<br/>rowView1 = min(rowFull, row1)<br/>rowView2 = rowFull - rowView1"]
    end
    
    getSideBySideSubviews["getSideBySideSubviews()"] --> sideBySide
    sideBySide --> sideBySideFormula
    
    getStackedSubviews["getStackedSubviews()"] --> stacked
```

Sources: [lib/Analysis/MaskAnalysis.cpp:96-186]()

## Loop Iteration Support

The mask analysis system provides sophisticated support for masks that change across loop iterations, particularly important for vectorized kernels.

### Loop Iteration Argument Analysis

```mermaid
graph TD
    parseLoopIterArg["parseLoopIterArg(Value)"]
    
    subgraph "Prerequisites"
        ptrAnalysis["PtrAnalysis prepass completed<br/>Offset at argIndex + 1"]
        sameIndices["Same tensor indices for<br/>mask and pointer arithmetic"]
    end
    
    subgraph "Processing Steps"
        findForOp["Locate parent scf::ForOp"]
        getInitArg["Extract init argument"]
        parseInitArg["Parse tts::GetStructuredStateOp"]
        computeDistance["dist = lhsState.end - lhsState.start"]
    end
    
    subgraph "Result Generation"
        setStart["start = forOp.getRegionIterArg(argIndex + 1)"]
        setEnd["end = start + dist"]
        setDims["dims = lhsState.dims"]
    end
    
    parseLoopIterArg --> ptrAnalysis
    parseLoopIterArg --> sameIndices
    parseLoopIterArg --> findForOp
    findForOp --> getInitArg
    getInitArg --> parseInitArg
    parseInitArg --> computeDistance
    computeDistance --> setStart
    setStart --> setEnd
    setEnd --> setDims
```

Sources: [lib/Analysis/MaskAnalysis.cpp:436-519]()

### Example: Mask Loop Pattern

The following pattern demonstrates how mask analysis handles evolving loop indices:

```python
# Python Triton code pattern
idx = offset + tl.arange(0, 4)
for it in range(n):
    mask = idx < size
    x = tl.load(x_ptr + idx, mask=mask)
    tl.store(y_ptr + idx, x, mask=mask)
    idx += 4
```

This generates IR where the mask's starting offset depends on the loop iteration argument, which the analysis system tracks by:

1. Parsing the initial mask state before loop entry
2. Computing the distance between start and end offsets
3. Using the loop iteration argument as the new start offset
4. Maintaining consistent dimensions across iterations

Sources: [lib/Analysis/MaskAnalysis.cpp:456-485](), [python/examples/test_mask_loop_iter_arg.py:22-27]()

## Integration with Conversion Passes

The Mask Analysis system integrates with the broader triton-shared conversion infrastructure to enable efficient memory operation lowering.

### Conversion Pass Integration

```mermaid
graph LR
    subgraph "Triton Operations"
        ttLoad["tt.load with mask"]
        ttStore["tt.store with mask"]
    end
    
    subgraph "Analysis Phase"
        MaskAnalysis["MaskAnalysis<br/>MaskState::parse()"]
        PtrAnalysis["PtrAnalysis<br/>(prerequisite)"]
    end
    
    subgraph "Structured Operations"
        ttsLoad["tts.load<br/>with static_mask_dims"]
        ttsStore["tts.store<br/>with static_mask_dims"]
    end
    
    subgraph "Memory Operations"
        memrefSubview["memref.subview"]
        tensorExtractSlice["tensor.extract_slice"]
    end
    
    ttLoad --> MaskAnalysis
    ttStore --> MaskAnalysis
    PtrAnalysis --> MaskAnalysis
    
    MaskAnalysis --> ttsLoad
    MaskAnalysis --> ttsStore
    
    ttsLoad --> memrefSubview
    ttsLoad --> tensorExtractSlice
    ttsStore --> memrefSubview
    ttsStore --> tensorExtractSlice
```

Sources: [test/Conversion/TritonToStructured/mask_ld_st_scalar_dim.mlir:41-44](), [test/Conversion/TritonToStructured/mask_loop_iter_arg.mlir:43-44]()

The analysis results are encoded in the `static_mask_dims` attribute of structured operations, where `-9223372036854775808` represents dynamic dimensions that require runtime bounds checking.

Sources: [test/Conversion/TritonToStructured/mask_ld_st_scalar_dim.mlir:41-44]()

---

# Page: CPU Backend

# CPU Backend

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



The CPU Backend is a reference implementation that demonstrates how triton-shared can be used as a complete middle layer for Triton compilation. It provides an end-to-end compilation pipeline and runtime execution system for running Triton kernels on CPU hardware. This backend serves as both a proof-of-concept for the triton-shared architecture and a practical tool for development and testing.

For information about the conversion systems that the CPU backend utilizes, see [Conversion Systems](#3). For details about the analysis infrastructure, see [Analysis Systems](#4).

## Architecture Overview

The CPU Backend consists of two main components: the `CPUBackend` compiler and the `CPUDriver` runtime system. The compiler transforms Triton IR through multiple intermediate stages to generate executable object files, while the driver provides the runtime infrastructure for kernel execution.

### CPU Backend System Architecture

```mermaid
graph TB
    subgraph "Triton Frontend"
        A["Python @triton.jit"] --> B["Triton IR (tt.*)"]
    end
    
    subgraph "CPUBackend Compilation Pipeline"
        C["CPUBackend.make_ttir()"] --> D["CPUBackend.add_stages()"]
        D --> E["ttir stage"]
        D --> F["ttsharedir stage"] 
        D --> G["llir stage"]
        D --> H["obj stage"]
    end
    
    subgraph "External Tools"
        I["triton-shared-opt"]
        J["mlir-opt"]
        K["mlir-translate"] 
        L["llc / clang++"]
    end
    
    subgraph "CPUDriver Runtime"
        M["CPUDriver.set_active()"]
        N["CPULauncher"]
        O["compile_module()"]
        P["C++ Code Generation"]
    end
    
    B --> C
    F --> I
    G --> J
    G --> K
    H --> L
    
    H --> M
    M --> N
    N --> O
    O --> P
    
    subgraph "Execution"
        Q["Grid-based Parallelization"]
        R["OpenMP Support"]
        S["Sanitizer Integration"]
    end
    
    P --> Q
    Q --> R
    Q --> S
```

Sources: [backend/compiler.py:206-267](), [backend/driver.py:418-464]()

## CPUBackend Compiler

The `CPUBackend` class implements the `BaseBackend` interface and defines a four-stage compilation pipeline that transforms Triton IR into executable object code.

### Compilation Stages

| Stage | Input | Output | Primary Tool | Purpose |
|-------|-------|--------|--------------|---------|
| `ttir` | Triton IR | Optimized Triton IR | Built-in passes | Standard Triton optimizations |
| `ttsharedir` | Triton IR | Linalg/MemRef IR | `triton-shared-opt` | triton-shared conversion |
| `llir` | Linalg IR | LLVM IR | `mlir-opt`, `mlir-translate` | Standard MLIR lowering |
| `obj` | LLVM IR | Object file | `llc`/`clang++` | Binary generation |

### CPUBackend Compilation Flow

```mermaid
graph TD
    subgraph "Stage 1: TTIR Processing"
        A["make_ttir()"] --> B["passes.common.add_inliner()"]
        B --> C["passes.ttir.add_rewrite_tensor_pointer()"]
        C --> D["passes.ttir.add_combine()"]
        D --> E["passes.common.add_cse()"]
    end
    
    subgraph "Stage 2: TTSharedIR Generation"
        F["_ttir_to_ttsharedir()"] --> G["triton-shared-opt"]
        G --> H["--triton-to-linalg-experimental"]
        H --> I["--mlir-print-debuginfo"]
    end
    
    subgraph "Stage 3: LLIR Generation"
        J["_ttsharedir_to_llir()"] --> K["mlir-opt"]
        K --> L["--convert-linalg-to-affine-loops"]
        L --> M["--one-shot-bufferize"]
        M --> N["--convert-func-to-llvm"]
        N --> O["mlir-translate --mlir-to-llvmir"]
    end
    
    subgraph "Stage 4: Object Generation"
        P["_llir_to_bin()"] --> Q{"Sanitizer?"}
        Q -->|Yes| R["opt -passes=sanitizer-attributes"]
        Q -->|No| S["llc -filetype=obj"]
        R --> T["clang++ with sanitizer flags"]
        T --> U["Object File"]
        S --> U
    end
    
    E --> F
    I --> J
    O --> P
```

Sources: [backend/compiler.py:245-260](), [backend/compiler.py:48-67](), [backend/compiler.py:75-124](), [backend/compiler.py:132-175]()

### CPUOptions Configuration

The `CPUOptions` dataclass defines compilation parameters specific to the CPU backend:

```python
@dataclass(frozen=True)
class CPUOptions:
    debug: bool = False
    arch: str = None
    num_warps: int = 0
    num_ctas: int = 0
    num_stages: int = 1
    supported_fp8_dtypes: Tuple[str] = ()
    sanitize_overflow: bool = True
```

Sources: [backend/compiler.py:179-196]()

## CPUDriver Runtime System

The `CPUDriver` provides the runtime infrastructure for executing compiled kernels. It implements dynamic code generation and JIT compilation to create executable kernel launchers.

### CPUDriver Components

```mermaid
graph TB
    subgraph "CPUDriver Class"
        A["CPUDriver"] --> B["utils: CPUUtils"]
        A --> C["launcher_cls: CPULauncher"]
        A --> D["binary_ext: 'obj'"]
    end
    
    subgraph "CPUUtils Static Methods"
        E["get_device_properties()"] --> F["max_shared_mem: 2^20"]
        G["load_binary()"] --> H["Returns kernel_obj"]
    end
    
    subgraph "CPULauncher Workflow"
        I["__init__(src, metadata)"] --> J["_generate_launcher()"]
        J --> K["compile_module()"]
        K --> L["__call__(*args, **kwargs)"]
    end
    
    subgraph "Target Integration"
        M["get_current_target()"] --> N["GPUTarget('cpu', 0, 0)"]
        O["get_active_torch_device()"] --> P["torch.device('cpu')"]
    end
    
    B --> E
    B --> G
    C --> I
    A --> M
    A --> O
```

Sources: [backend/driver.py:418-464](), [backend/driver.py:378-416](), [backend/driver.py:359-376]()

## Dynamic Launcher Generation

The CPU backend generates C++ launcher code dynamically for each kernel, enabling flexible parameter handling and grid-based execution.

### Launcher Code Generation Process

```mermaid
graph TD
    subgraph "Input Processing"
        A["Kernel Signature"] --> B["_ty_to_cpp()"]
        A --> C["Constants Dictionary"]
        A --> D["Kernel Metadata"]
    end
    
    subgraph "Code Generation"
        E["_generate_launcher()"] --> F["Argument Declarations"]
        E --> G["Parameter Conversion"] 
        E --> H["Grid Loop Generation"]
        E --> I["Python Extension Module"]
    end
    
    subgraph "Compilation"
        J["compile_module()"] --> K["Write C++ Source"]
        K --> L["Link with Kernel Object"]
        L --> M["Generate .so Library"]
    end
    
    subgraph "Execution"
        N["Launch Grid"] --> O["OpenMP Parallel Loops"]
        O --> P["Kernel Invocation"]
        P --> Q["MemRef Handling"]
    end
    
    B --> E
    C --> E  
    D --> E
    F --> J
    G --> J
    H --> J
    I --> J
    M --> N
```

Sources: [backend/driver.py:88-244](), [backend/driver.py:247-356]()

### Type System and Memory Handling

The launcher generation includes comprehensive type conversion and memory management:

| Triton Type | C++ Type | Python Format | Purpose |
|-------------|----------|---------------|---------|
| `*T` | `void*` | `O` | Pointer types |
| `i32` | `int32_t` | `i` | 32-bit integers |
| `f32` | `float` | `f` | 32-bit floats |
| `constexpr` | `PyObject*` | `O` | Compile-time constants |

The launcher uses `StridedMemRefType<char, 0>` structures to interface with MLIR's memref calling convention and `getPointer()` function to extract data pointers from Python objects.

Sources: [backend/driver.py:41-87](), [backend/driver.py:123-125](), [backend/driver.py:138-169]()

## Sanitizer Integration

The CPU backend provides comprehensive sanitizer support for debugging memory safety and concurrency issues in Triton programs.

### Sanitizer Support Architecture

```mermaid
graph TB
    subgraph "Build-time Configuration"
        A["TRITON_SHARED_SANITIZER_TYPE"] --> B{"Sanitizer Type"}
        B -->|asan| C["AddressSanitizer"]
        B -->|tsan| D["ThreadSanitizer"]
        B -->|""| E["No Sanitizer"]
    end
    
    subgraph "Compilation Modifications"
        F["--add-llvm-debug-info"] --> G["triton-shared-opt"]
        H["opt -passes=sanitizer-attributes"] --> I["LLVM IR Instrumentation"]
        J["clang++ -fsanitize=address"] --> K["ASan Object"]
        L["clang++ -fsanitize=thread"] --> M["TSan Object"]
    end
    
    subgraph "Runtime Requirements"
        N["LD_PRELOAD=libclang_rt.asan.so"] --> O["ASan Runtime"]
        P["LD_PRELOAD=libclang_rt.tsan.so"] --> Q["TSan Runtime"]
        R["#pragma omp parallel for"] --> S["Grid Parallelization"]
    end
    
    C --> F
    C --> J
    D --> F
    D --> L
    D --> R
    
    G --> H
    I --> K
    I --> M
    O --> K
    Q --> M
    Q --> S
```

Sources: [backend/compiler.py:37-46](), [backend/compiler.py:60-64](), [backend/compiler.py:142-170](), [backend/driver.py:21-38](), [backend/driver.py:117-119]()

### Sanitizer Build Process

The sanitizer feature requires a custom LLVM build with additional projects:

1. **Custom LLVM Build**: Includes `clang`, `compiler-rt`, and `openmp` projects
2. **Sanitizer Attributes Pass**: LLVM pass that instruments functions with sanitizer attributes  
3. **Runtime Libraries**: `libclang_rt.asan.so` or `libclang_rt.tsan.so` for runtime detection
4. **OpenMP Integration**: For TSan grid parallelization using `#pragma omp parallel for`

Sources: [scripts/build_llvm_for_sanitizers.sh:42-44](), [scripts/SANITIZER.md:22-23]()

## Environment Variables and Configuration

The CPU backend relies on several environment variables for proper operation:

| Variable | Purpose | Required | Example |
|----------|---------|----------|---------|
| `TRITON_PLUGIN_DIRS` | Plugin discovery | Yes | `/path/to/triton_shared` |
| `LLVM_BINARY_DIR` | LLVM tools location | Yes | `/usr/local/bin` |
| `TRITON_SHARED_OPT_PATH` | triton-shared-opt tool | Yes | `/path/to/triton-shared-opt` |
| `TRITON_SHARED_DUMP_PATH` | IR dump directory | No | `/tmp/ir_dumps` |
| `TRITON_SHARED_SANITIZER_TYPE` | Sanitizer selection | No | `asan` or `tsan` |

Sources: [backend/compiler.py:16-20](), [backend/compiler.py:23-27](), [backend/compiler.py:30-35](), [README.md:23](), [README.md:181-192]()

## Usage and Integration

### Basic Usage

To use the CPU backend in a Triton program:

```python
import triton
from triton.backends.triton_shared.driver import CPUDriver

triton.runtime.driver.set_active(CPUDriver())

@triton.jit
def my_kernel(x_ptr, y_ptr, n, BLOCK_SIZE: tl.constexpr):
    # Kernel implementation
    pass
```

### IR Dumping

Enable IR dumping to inspect compilation stages:

```bash
export TRITON_SHARED_DUMP_PATH=/tmp/ir_dumps
python my_program.py
ls /tmp/ir_dumps  # Shows tt.mlir, ttshared.mlir, ll.mlir, ll.ir
```

### Sanitizer Usage

Run with AddressSanitizer for memory error detection:

```bash
export TRITON_SHARED_SANITIZER_TYPE=asan
LD_PRELOAD=/path/to/libclang_rt.asan.so python my_program.py
```

Sources: [README.md:66-75](), [README.md:188-207](), [scripts/run_triton_with_sanitizers.sh:21-41]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Conversion/TritonArithToLinalg/ConversionTools.h](include/triton-shared/Conversion/TritonArithToLinalg/ConversionTools.h)
- [include/triton-shared/Conversion/TritonToLinalgExperimental/CollapseShape.h](include/triton-shared/Conversion/TritonToLinalgExperimental/CollapseShape.h)
- [lib/Conversion/TritonToLinalgExperimental/CollapseShape.cpp](lib/Conversion/TritonToLinalgExperimental/CollapseShape.cpp)
- [test/Conversion/TritonToLinalgExperimental/collapse_shape.mlir](test/Conversion/TritonToLinalgExperimental/collapse_shape.mlir)
- [tools/triton-shared-opt/RegisterTritonSharedDialects.h](tools/triton-shared-opt/RegisterTritonSharedDialects.h)

</details>



This document covers the command-line tools, utility functions, and optimization passes that support development and operation of the triton-shared compiler infrastructure. The primary tool is `triton-shared-opt`, which provides MLIR-based optimization and transformation capabilities. For detailed information about dialect registration and specific tool usage, see [triton-shared-opt and Dialect Registration](#6.1).

## Overview

The triton-shared toolchain includes several categories of utilities:
- Command-line tools for MLIR transformation and optimization
- Dialect registration infrastructure for extending MLIR with triton-shared functionality  
- Optimization passes for improving generated code performance
- Utility functions for common conversion operations

## Command-Line Tools

### triton-shared-opt Tool Architecture

```mermaid
graph TB
    A["triton-shared-opt CLI"] --> B["registerTritonSharedDialects()"]
    B --> C["mlir::registerAllPasses()"]
    B --> D["mlir::registerLinalgPasses()"]
    B --> E["Triton Pass Registration"]
    B --> F["Dialect Registry Insert"]
    
    E --> G["registerTritonToLinalgPass()"]
    E --> H["registerTritonArithToLinalgPasses()"]
    E --> I["registerStructuredToMemrefPasses()"]
    E --> J["registerCollapseShapePass()"]
    
    F --> K["TPtrDialect"]
    F --> L["TritonStructuredDialect"]
    F --> M["TritonDialect"]
    F --> N["LinalgDialect"]
    F --> O["MemRefDialect"]
    
    P["Input MLIR"] --> A
    A --> Q["Transformed MLIR"]
```

The `triton-shared-opt` tool serves as the primary command-line interface for applying transformations and optimizations to MLIR code. It extends the standard MLIR optimization tool with triton-shared specific dialects and passes.

Sources: [tools/triton-shared-opt/RegisterTritonSharedDialects.h:28-51]()

### Dialect Registration System

```mermaid
graph LR
    A["registerTritonSharedDialects()"] --> B["Pass Registration"]
    A --> C["Dialect Registration"]
    
    B --> D["registerTritonToLinalgExperimentalPasses()"]
    B --> E["registerTritonToStructuredPass()"]
    B --> F["registerTritonPtrToMemref()"]
    B --> G["registerUnstructuredToMemref()"]
    B --> H["registerAddLLVMDebugInfoPass()"]
    
    C --> I["tptr::TPtrDialect"]
    C --> J["tts::TritonStructuredDialect"]
    C --> K["ttx::TritonTilingExtDialect"]
    C --> L["mlir::triton::TritonDialect"]
    C --> M["Standard MLIR Dialects"]
```

The dialect registration function `registerTritonSharedDialects` centralizes the setup of all required MLIR components, ensuring that triton-shared passes and dialects are available for use.

Sources: [tools/triton-shared-opt/RegisterTritonSharedDialects.h:28-51]()

## Optimization Passes

### CollapseShape Pass System

The `CollapseShape` pass provides several optimization patterns that reduce tensor dimensionality to improve performance:

| Pattern Class | Target Operation | Optimization Strategy |
|---------------|------------------|----------------------|
| `CollapseFill` | `linalg.FillOp` | Collapse high-dimensional fills to 1D, then expand back |
| `CollapseTranspose` | `linalg.TransposeOp` | Reduce transpose dimensionality by grouping consecutive dimensions |
| `CollapseBroadCast` | `linalg.GenericOp` | Simplify broadcast operations with fewer dimensions |
| `CollapseReduce` | `linalg.ReduceOp` | Optimize reduction operations by collapsing non-reduction dimensions |

```mermaid
graph TD
    A["High-Rank Tensor Operation"] --> B["CollapseShape Pattern"]
    B --> C["tensor.collapse_shape"]
    C --> D["Lower-Rank Operation"]
    D --> E["tensor.expand_shape"]
    E --> F["Optimized Result"]
    
    G["CollapseFill"] --> H["1D Fill + Expand"]
    I["CollapseTranspose"] --> J["Simplified Permutation"]
    K["CollapseBroadCast"] --> L["Reduced Broadcast Dims"]
    M["CollapseReduce"] --> N["Fewer Reduction Loops"]
```

Sources: [lib/Conversion/TritonToLinalgExperimental/CollapseShape.cpp:40-511]()

### Example Transformations

The CollapseShape pass transforms operations like:

**Before (Fill Operation):**
```mlir
linalg.fill ins(%c1_i32 : i32) outs(%tensor : tensor<1x1x1x1x1x2x1xi32>)
```

**After (Optimized Fill):**
```mlir
%collapsed = tensor.collapse_shape %tensor [[0,1,2,3,4,5,6]]
%filled = linalg.fill ins(%c1_i32 : i32) outs(%collapsed : tensor<2xi32>)
%result = tensor.expand_shape %filled [[0,1,2,3,4,5,6]]
```

Sources: [test/Conversion/TritonToLinalgExperimental/collapse_shape.mlir:11-18]()

## Conversion Utilities

### Affine Map and Broadcasting Utilities

The `ConversionTools.h` header provides utility functions for common conversion operations:

```mermaid
graph LR
    A["ConversionTools"] --> B["getNParallelLoopsAttrs()"]
    A --> C["getBroadcastDims()"]
    A --> D["getBroadcastAffineMap()"]
    
    B --> E["SmallVector<IteratorType>"]
    C --> F["SmallVector<int64_t>"]
    D --> G["AffineMap"]
    
    H["Tensor Broadcasting"] --> C
    H --> D
    I["Linalg Operations"] --> B
    J["Pattern Matching"] --> B
    J --> C
    J --> D
```

### Key Utility Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `getNParallelLoopsAttrs(n)` | Generate n parallel loop iterator types | `SmallVector<utils::IteratorType>` |
| `getBroadcastDims(src, dst)` | Identify which dimensions need broadcasting | `SmallVector<int64_t>` |
| `getBroadcastAffineMap(context, inputShape, broadcastShape)` | Create affine map for broadcasting | `AffineMap` |

Sources: [include/triton-shared/Conversion/TritonArithToLinalg/ConversionTools.h:9-54]()

## Pass Infrastructure Integration

### Pass Registration and Execution

```mermaid
graph TB
    A["CollapseShapePass"] --> B["getDependentDialects()"]
    A --> C["runOnOperation()"]
    
    B --> D["registry.insert<LinalgDialect>"]
    B --> E["registry.insert<TensorDialect>"]
    
    C --> F["RewritePatternSet patterns"]
    F --> G["patterns.add<CollapseFill>"]
    F --> H["patterns.add<CollapseBroadCast>"]
    F --> I["patterns.add<CollapseTranspose>"]
    F --> J["patterns.add<CollapseReduce>"]
    
    K["applyPatternsGreedily()"] --> L["Success/Failure"]
    F --> K
```

The pass infrastructure follows standard MLIR patterns, with dependency registration and greedy pattern application for optimization.

Sources: [lib/Conversion/TritonToLinalgExperimental/CollapseShape.cpp:488-511]()

---

# Page: triton-shared-opt and Dialect Registration

# triton-shared-opt and Dialect Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Conversion/TritonArithToLinalg/ConversionTools.h](include/triton-shared/Conversion/TritonArithToLinalg/ConversionTools.h)
- [include/triton-shared/Conversion/TritonToLinalgExperimental/CollapseShape.h](include/triton-shared/Conversion/TritonToLinalgExperimental/CollapseShape.h)
- [lib/Conversion/TritonToLinalgExperimental/CollapseShape.cpp](lib/Conversion/TritonToLinalgExperimental/CollapseShape.cpp)
- [test/Conversion/TritonToLinalgExperimental/collapse_shape.mlir](test/Conversion/TritonToLinalgExperimental/collapse_shape.mlir)
- [tools/triton-shared-opt/RegisterTritonSharedDialects.h](tools/triton-shared-opt/RegisterTritonSharedDialects.h)

</details>



## Purpose and Scope

This page documents the `triton-shared-opt` tool and the dialect registration mechanism in the triton-shared repository. The `triton-shared-opt` tool enables applying MLIR optimization passes to Triton IR code, and the dialect registration is essential for making various dialects available to the tool. This page focuses specifically on how dialects are registered and used within the triton-shared infrastructure; for information on individual conversion systems, see the [Conversion Systems](#3) page.

## triton-shared-opt Tool

The `triton-shared-opt` tool is a command-line utility that provides a way to run optimization and transformation passes on MLIR modules containing Triton IR. It is built on top of MLIR's modular infrastructure and leverages the dialect registration mechanism to work with multiple dialects simultaneously.

```mermaid
flowchart TD
    User["User"] -->|"Input IR (.mlir)"| TritonSharedOpt["triton-shared-opt tool"]
    TritonSharedOpt -->|"Registers dialects"| DialectRegistry["MLIR Dialect Registry"]
    TritonSharedOpt -->|"Applies passes"| PassManager["MLIR Pass Manager"]
    DialectRegistry -->|"Makes dialects available to"| PassManager
    PassManager -->|"Transformed IR (.mlir)"| User
```

Sources: [tools/RegisterTritonSharedDialects.h:37-65]()

## Dialect Registration

Dialect registration is the process of making MLIR dialects available to the MLIR context. In triton-shared, this is handled by the `registerTritonSharedDialects` function, which registers both the Triton dialects and the core MLIR dialects needed for the conversion pipeline.

### The registerTritonSharedDialects Function

The core function for dialect registration is defined in `RegisterTritonSharedDialects.h`:

```mermaid
flowchart LR
    Register["registerTritonSharedDialects()"] -->|"registers"| Passes["Passes"]
    Register -->|"registers"| Dialects["Dialects"]
    
    subgraph "Passes"
        AllPasses["All MLIR Passes"]
        TritonPasses["Triton Passes"]
        LinalgPasses["Linalg Passes"]
        TestPasses["Test Passes"]
        ConversionPasses["Conversion Passes"]
    end
    
    subgraph "Dialects"
        TritonDialects["Triton Dialects"]
        CoreDialects["Core MLIR Dialects"]
    end
    
    TritonDialects -->|"includes"| TPtrDialect["TPtrDialect"]
    TritonDialects -->|"includes"| StructuredDialect["TritonStructuredDialect"]
    TritonDialects -->|"includes"| TilingExtDialect["TritonTilingExtDialect"]
    TritonDialects -->|"includes"| TritonDialect["TritonDialect"]
    
    CoreDialects -->|"includes"| PtrDialect["PtrDialect"]
    CoreDialects -->|"includes"| LinalgDialect["LinalgDialect"]
    CoreDialects -->|"includes"| TensorDialect["TensorDialect"]
    CoreDialects -->|"includes"| MemRefDialect["MemRefDialect"]
    CoreDialects -->|"includes"| OtherCore["Other Core Dialects"]
```

Sources: [tools/RegisterTritonSharedDialects.h:37-65]()

This function performs two main tasks:

1. **Registering Passes**: It registers all standard MLIR passes, Triton passes, Linalg passes, and various conversion passes that transform Triton IR to other dialects.

2. **Registering Dialects**: It registers the following dialects:
   - Triton-related dialects: `TPtrDialect`, `TritonTilingExtDialect`, `TritonStructuredDialect`, `TritonDialect`
   - MLIR core dialects: `PtrDialect`, `ControlFlowDialect`, `MathDialect`, `ArithDialect`, `SCFDialect`, `GPUDialect`, `LinalgDialect`, `FuncDialect`, `TensorDialect`, `MemRefDialect`, `BufferizationDialect`

### Pass Registration

The registerTritonSharedDialects function registers various passes that can be used with the triton-shared-opt tool:

| Pass Category | Passes |
|---------------|--------|
| Core MLIR | All standard MLIR passes |
| Triton | Triton passes |
| Linalg | Linalg passes |
| Test | Test passes (alias, alignment, allocation, membar) |
| Conversion | TritonToLinalg, TritonToLinalgExperimental, TritonToStructured, TritonPtrToMemref, ReconcilePtrCasts, TritonToPtr, UnstructuredToMemref, TritonToUnstructured, TritonArithToLinalg, StructuredToMemref |

Sources: [tools/RegisterTritonSharedDialects.h:38-54]()

## Usage in Conversion Passes

The registered dialects are used in various conversion passes, with one example being the `TritonToLinalgExperimentalPass`. This pass demonstrates how the registered dialects are used in practice to transform Triton IR into other representations.

```mermaid
flowchart TD
    ModuleOp["ModuleOp"] -->|"Input to"| TritonToLinalgExp["TritonToLinalgExperimentalPass"]
    
    subgraph "TritonToLinalgExperimentalPass Pipeline"
        TritonToStructured["createTritonToStructuredPass()"]
        CSE1["createCSEPass()"]
        Canonicalizer1["createCanonicalizerPass()"]
        TritonToUnstructured["createTritonToUnstructuredPass()"]
        TritonArithToLinalg["createTritonArithToLinalgPass()"]
        StructuredToMemref["createStructuredToMemrefPass()"]
        UnstructuredToMemref["createUnstructuredToMemrefPass()"]
        TritonPtrToMemref["createTritonPtrToMemrefPass()"]
        TritonToPtr["createTritonToPtrPass()"]
        ReconcileUnrealizedCasts["createReconcileUnrealizedCastsPass()"]
        ReconcilePtrCasts["createReconcilePtrCastsPass()"]
        CSE2["createCSEPass()"]
        Canonicalizer2["createCanonicalizerPass()"]
    end
    
    TritonToLinalgExp -->|"creates PassManager with"| TritonToStructured
    TritonToStructured --> CSE1
    CSE1 --> Canonicalizer1
    Canonicalizer1 --> TritonToUnstructured
    TritonToUnstructured --> TritonArithToLinalg
    TritonArithToLinalg --> StructuredToMemref
    StructuredToMemref --> UnstructuredToMemref
    UnstructuredToMemref --> TritonPtrToMemref
    TritonPtrToMemref --> TritonToPtr
    TritonToPtr --> ReconcileUnrealizedCasts
    ReconcileUnrealizedCasts --> ReconcilePtrCasts
    ReconcilePtrCasts --> CSE2
    CSE2 --> Canonicalizer2
    Canonicalizer2 -->|"Output from"| ModuleOp
```

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:38-86]()

The `TritonToLinalgExperimentalPass` requires specific dialects to be available, which it declares in its `getDependentDialects` method:

```cpp
void getDependentDialects(DialectRegistry &registry) const override {
  registry.insert<func::FuncDialect, arith::ArithDialect, math::MathDialect,
                  linalg::LinalgDialect, affine::AffineDialect,
                  scf::SCFDialect, tensor::TensorDialect,
                  bufferization::BufferizationDialect, memref::MemRefDialect,
                  ttx::TritonTilingExtDialect, tts::TritonStructuredDialect,
                  tptr::TPtrDialect, ptr::PtrDialect>();
}
```

This pattern of explicitly declaring dialect dependencies is common in MLIR passes and ensures that all required dialects are available when the pass runs.

Sources: [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:42-48]()

## Passes Defined in triton-shared

The triton-shared repository defines several passes that can be used with the triton-shared-opt tool. These passes are defined in TableGen files and then registered for use.

| Pass | Description | Constructor Function |
|------|-------------|---------------------|
| TritonToLinalgExperimental | Converts Triton to Linalg dialect | `triton::createTritonToLinalgExperimentalPass()` |
| ReconcilePtrCasts | Converts unrealized_cast op between tt.ptr or ptr.ptr to memref to to_memref or from_memref | `triton::createReconcilePtrCastsPass()` |
| TritonToPtr | Converts Triton ops on pointers to the Ptr dialect | `triton::createTritonToPtrPass()` |

Sources: [include/triton-shared/Conversion/TritonToLinalgExperimental/Passes.td:13-26]()

## Complete Conversion Pipeline and Interdependencies

The triton-shared-opt tool orchestrates a complete conversion pipeline that transforms Triton IR down to hardware-specific code. This pipeline involves multiple passes that depend on each other, as seen in the example of TritonToLinalgExperimentalPass.

```mermaid
flowchart TD
    TritonIR["Triton IR"] -->|"triton-shared-opt pipeline"| Middle["Middle Layer Processing"]
    Middle -->|"Output"| Hardware["Hardware-specific IR"]
    
    subgraph "Registered Dialects"
        TritonDialects["Triton Dialects"]
        MLIRDialects["Core MLIR Dialects"]
    end
    
    subgraph "Registered Passes"
        ConversionPasses["Conversion Passes"]
        OptimizationPasses["Optimization Passes"]
    end
    
    Middle -->|"uses"| TritonDialects
    Middle -->|"uses"| MLIRDialects
    Middle -->|"applies"| ConversionPasses
    Middle -->|"applies"| OptimizationPasses
    
    ConversionPasses -->|"transforms between"| TritonDialects
    ConversionPasses -->|"transforms to"| MLIRDialects
    OptimizationPasses -->|"optimizes"| TritonDialects
    OptimizationPasses -->|"optimizes"| MLIRDialects
```

Sources: [tools/RegisterTritonSharedDialects.h:37-65](), [lib/Conversion/TritonToLinalgExperimental/TritonToLinalgExperimentalPass.cpp:38-86]()

## Conclusion

The triton-shared-opt tool and dialect registration mechanism form the backbone of the triton-shared infrastructure. They enable the transformation of Triton IR through various intermediate representations and ultimately to hardware-specific code. By registering both Triton dialects and MLIR core dialects, triton-shared-opt can apply a wide range of transformation and optimization passes to Triton programs.

---

# Page: Build and Test Infrastructure

# Build and Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)

</details>



## Purpose and Scope

This document covers the comprehensive build and test infrastructure for triton-shared, including the CI/CD pipeline, automated testing workflows, and cross-platform validation systems. The infrastructure ensures code quality through multiple test categories spanning MLIR conversion validation, Python kernel testing, and end-to-end CPU backend execution.

For specific details about the GitHub Actions workflows and CI/CD implementation, see [GitHub Actions and CI/CD Pipeline](#7.1). For example usage patterns that serve as integration tests, see [Python Kernel Examples](#8.1) and [Conversion Test Cases and Patterns](#8.2).

## Testing Architecture Overview

The triton-shared testing infrastructure is built around GitHub Actions workflows that orchestrate multiple test categories across different platforms. The system validates both the correctness of MLIR transformations and the runtime behavior of generated kernels.

```mermaid
graph TB
    subgraph "CI_Triggers" ["CI/CD Triggers"]
        PR["Pull Requests"]
        Push["Push to main"]
        Schedule["Nightly Schedule"]
    end
    
    subgraph "Workflow_Files" ["GitHub Actions Workflows"]
        IntegrationTests["integration-tests.yml"]
        TestPlugin["test-plugin.yml"] 
        NightlyTests["nightly-tests.yml"]
    end
    
    subgraph "Test_Categories" ["Test Categories"]
        MLIRTests["MLIR Conversion Tests<br/>.mlir files"]
        PythonTests["Python Kernel Tests<br/>Runtime validation"]
        CPUTests["CPU Backend Tests<br/>End-to-end execution"]
        SanitizerTests["Sanitizer Tests<br/>Memory safety"]
    end
    
    subgraph "Test_Platforms" ["Target Platforms"]
        Ubuntu_x86["x86_64 Ubuntu"]
        Ubuntu_ARM["ARM64 Ubuntu"]
        CPU_Runtime["CPU Runtime Environment"]
    end
    
    subgraph "Build_Tools" ["Build and Analysis Tools"]
        TritonOpt["triton-shared-opt"]
        LLVMTools["LLVM toolchain<br/>mlir-opt, llc, clang++"]
        Sanitizers["AddressSanitizer<br/>MemorySanitizer"]
    end
    
    PR --> IntegrationTests
    Push --> IntegrationTests
    Schedule --> NightlyTests
    
    IntegrationTests --> TestPlugin
    NightlyTests --> TestPlugin
    
    TestPlugin --> MLIRTests
    TestPlugin --> PythonTests  
    TestPlugin --> CPUTests
    TestPlugin --> SanitizerTests
    
    MLIRTests --> Ubuntu_x86
    PythonTests --> Ubuntu_x86
    CPUTests --> Ubuntu_ARM
    SanitizerTests --> Ubuntu_x86
    
    MLIRTests --> TritonOpt
    CPUTests --> LLVMTools
    SanitizerTests --> Sanitizers
    
    PythonTests --> CPU_Runtime
    CPUTests --> CPU_Runtime
```

Sources: [.github/workflows/integration-tests.yml:1-14]()

## Workflow Orchestration

The testing infrastructure uses a hierarchical workflow system where the main `integration-tests.yml` workflow delegates execution to the `test-plugin.yml` workflow. This design enables reusability and parameterization of test execution.

### Integration Tests Workflow

The primary entry point for CI testing is the integration tests workflow, which triggers on pull requests and pushes to the main branch:

```mermaid
graph LR
    subgraph "integration_tests_yml" ["integration-tests.yml"]
        Triggers["on: pull_request, push"]
        CallWorkflow["uses: ./.github/workflows/test-plugin.yml"]
        WithParams["with: triton-shared-ref: github.ref"]
    end
    
    subgraph "test_plugin_yml" ["test-plugin.yml"]  
        ExecutionEngine["Test Execution Engine"]
        MultiPlatform["Multi-platform Testing"]
        TestMatrix["Test Matrix Configuration"]
    end
    
    Triggers --> CallWorkflow
    CallWorkflow --> WithParams
    WithParams --> ExecutionEngine
    ExecutionEngine --> MultiPlatform
    ExecutionEngine --> TestMatrix
```

The workflow passes the current Git reference to enable testing of specific commits or branches, supporting both development and production validation scenarios.

Sources: [.github/workflows/integration-tests.yml:3-13]()

## Test Categories and Validation

The testing infrastructure encompasses multiple validation layers, each targeting different aspects of the triton-shared compilation pipeline:

| Test Category | Purpose | File Types | Validation Method |
|---------------|---------|------------|-------------------|
| MLIR Conversion Tests | Validate transformation passes | `.mlir` files | Pattern matching against expected IR |
| Python Kernel Tests | Runtime correctness validation | `.py` files | Numerical result comparison |
| CPU Backend Tests | End-to-end compilation and execution | Python kernels | Full pipeline validation |
| Sanitizer Tests | Memory safety and error detection | All test types | Runtime error detection |

### MLIR Conversion Testing

MLIR tests validate the correctness of conversion passes by comparing the output of transformation passes against expected results. These tests use the `triton-shared-opt` tool to apply specific passes and verify the resulting IR structure.

### Python Kernel Runtime Testing

Python kernel tests execute actual Triton kernels using the CPU backend and validate numerical correctness. These tests exercise the complete compilation pipeline from Python source through MLIR transformations to executable code.

### Cross-Platform Validation

The infrastructure supports multiple target platforms to ensure compatibility across different architectures:

```mermaid
graph TB
    subgraph "Platform_Matrix" ["Platform Testing Matrix"]
        x86_64["x86_64 Ubuntu<br/>Primary platform"]
        ARM64["ARM64 Ubuntu<br/>Cross-platform validation"]
    end
    
    subgraph "Runtime_Config" ["Runtime Configuration"]
        CPUDriver["triton.runtime.driver.set_active('cpu')"]
        DeviceConfig["torch.device('cpu')"]
        MemoryConfig["CRunnerUtils integration"]
    end
    
    subgraph "Tool_Dependencies" ["Tool Dependencies"]
        LLVM["LLVM toolchain"]
        PyTorch["PyTorch integration"]
        TritonSubmodule["Triton submodule"]
    end
    
    x86_64 --> CPUDriver
    ARM64 --> CPUDriver
    CPUDriver --> DeviceConfig
    DeviceConfig --> MemoryConfig
    
    x86_64 --> LLVM
    ARM64 --> LLVM
    LLVM --> PyTorch
    PyTorch --> TritonSubmodule
```

Sources: Based on system architecture diagrams and testing infrastructure overview

## Build System Integration

The testing infrastructure integrates with the broader build system through external tool dependencies and runtime components:

### External Tool Dependencies

The build and test system relies on several external tools that must be available in the CI environment:

- **LLVM toolchain**: `mlir-opt`, `llc`, `clang++` for MLIR processing and code generation
- **triton-shared-opt**: Custom MLIR optimization tool for dialect-specific transformations
- **Python ecosystem**: PyTorch, NumPy, and Triton for kernel development and validation
- **Sanitizer tools**: AddressSanitizer and MemorySanitizer for memory safety validation

### Runtime Environment Configuration

The test environment must be configured to use the CPU backend through the Triton plugin system:

```mermaid
graph LR
    subgraph "Environment_Setup" ["Environment Configuration"]
        PluginDiscovery["TRITON_PLUGIN_DIRS"]
        BackendSelection["triton.runtime.driver.set_active('cpu')"]
        DeviceMapping["torch.device('cpu')"]
    end
    
    subgraph "Backend_Components" ["CPU Backend Components"]
        CPUBackend["CPUBackend compilation"]
        CPUDriver["CPUDriver runtime"]
        CPULauncher["CPULauncher execution"]
    end
    
    subgraph "Test_Execution" ["Test Execution"]
        KernelLaunch["Kernel launch"]
        ResultValidation["Result validation"]
        MemoryChecking["Memory safety checks"]
    end
    
    PluginDiscovery --> BackendSelection
    BackendSelection --> DeviceMapping
    DeviceMapping --> CPUBackend
    CPUBackend --> CPUDriver
    CPUDriver --> CPULauncher
    CPULauncher --> KernelLaunch
    KernelLaunch --> ResultValidation
    ResultValidation --> MemoryChecking
```

This configuration ensures that tests execute using the CPU backend rather than requiring GPU hardware, enabling CI testing in standard cloud environments.

Sources: Based on CPU backend architecture and testing infrastructure requirements

---

# Page: GitHub Actions and CI/CD Pipeline

# GitHub Actions and CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/nightly-tests.yml](.github/workflows/nightly-tests.yml)
- [.github/workflows/test-plugin.yml](.github/workflows/test-plugin.yml)
- [backend/include/ExecutionEngine/CRunnerUtils.cpp](backend/include/ExecutionEngine/CRunnerUtils.cpp)
- [backend/include/ExecutionEngine/CRunnerUtils.h](backend/include/ExecutionEngine/CRunnerUtils.h)
- [backend/include/ExecutionEngine/Msan.h](backend/include/ExecutionEngine/Msan.h)
- [backend/include/ExecutionEngine/version.txt](backend/include/ExecutionEngine/version.txt)

</details>



This document details the comprehensive CI/CD pipeline for the triton-shared repository, implemented through GitHub Actions workflows. The pipeline ensures automated testing, cross-platform validation, and continuous integration with the Triton compiler ecosystem.

## CI/CD Pipeline Architecture

The triton-shared repository implements a three-tier GitHub Actions pipeline that provides comprehensive testing coverage, automated failure reporting, and cross-platform validation. The pipeline orchestrates workflows across multiple trigger points to ensure code quality and integration stability.

### Pipeline Overview

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PR["pull_request/push to main"] 
        Schedule["schedule: cron '23 10 * * *'"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Workflow Layer"
        IntegrationTests["integration-tests.yml"]
        NightlyTests["nightly-tests.yml"]
    end
    
    subgraph "Execution Layer"
        TestPlugin["test-plugin.yml"]
        ReportFailure["report-failure job"]
    end
    
    subgraph "Platform Jobs"
        x86Job["build_and_test_triton_shared"]
        ARMJob["build_and_test_triton_shared_arm"]
    end
    
    PR --> IntegrationTests
    Schedule --> NightlyTests
    Manual --> NightlyTests
    
    IntegrationTests --> TestPlugin
    NightlyTests --> TestPlugin
    NightlyTests --> ReportFailure
    
    TestPlugin --> x86Job
    TestPlugin --> ARMJob
```

Sources: [.github/workflows/integration-tests.yml:3-7](), [.github/workflows/nightly-tests.yml:4-5](), [.github/workflows/test-plugin.yml:28-105]()

## Workflow Configuration and Structure

The CI/CD pipeline is composed of three main workflow files that work together to provide comprehensive testing coverage.

### Workflow File Structure

| Workflow File | Primary Purpose | Trigger Conditions | Key Jobs |
|---------------|-----------------|-------------------|----------|
| `integration-tests.yml` | PR/Push validation | `pull_request`, `push` to main | `call-workflow` |
| `nightly-tests.yml` | Scheduled testing + failure reporting | `schedule`, `workflow_dispatch` | `call-workflow`, `report-failure` |
| `test-plugin.yml` | Core test execution | `workflow_call`, `workflow_dispatch` | `build_and_test_triton_shared`, `build_and_test_triton_shared_arm` |

### Plugin Integration Environment

The pipeline configures the Triton plugin integration through environment variables and build configuration:

```mermaid
flowchart LR
    subgraph "Environment Setup"
        PluginDir["TRITON_PLUGIN_DIRS=${GITHUB_WORKSPACE}/triton_shared"]
        TritonOpt["TRITON_SHARED_OPT_PATH"]
        LLVMBin["LLVM_BINARY_DIR"]
    end
    
    subgraph "Build Configuration"
        ClangLLD["TRITON_BUILD_WITH_CLANG_LLD=true"]
        CCache["TRITON_BUILD_WITH_CCACHE=true"]
    end
    
    subgraph "Test Execution"
        LitTests["lit -v ${LIT_TEST_DIR}"]
        PytestExamples["pytest python/examples"]
    end
    
    PluginDir --> LitTests
    TritonOpt --> PytestExamples
    LLVMBin --> PytestExamples
    ClangLLD --> LitTests
    CCache --> LitTests
```

Sources: [.github/workflows/test-plugin.yml:73-74](), [.github/workflows/test-plugin.yml:94-97](), [.github/workflows/test-plugin.yml:147-148](), [.github/workflows/test-plugin.yml:167-170]()

## Pipeline Execution Stages

The CI/CD pipeline executes tests through a multi-stage process that validates different aspects of the triton-shared system.

### Stage 1: Environment Preparation

```mermaid
flowchart TD
    subgraph "checkout_and_setup"
        CheckoutTritonShared["Checkout Triton-Shared"]
        CheckoutTriton["Checkout triton at triton-ref"]
        ClearCache["Clear Triton Cache"]
        UpdatePath["Update PATH"]
    end
    
    subgraph "dependency_installation"
        PreCommit["Install pre-commit"]
        PipInstall["pip install cmake ninja pytest-xdist pybind11"]
        AptInstall["apt-get install ccache clang lld"]
    end
    
    CheckoutTritonShared --> CheckoutTriton
    CheckoutTriton --> ClearCache
    ClearCache --> UpdatePath
    UpdatePath --> PreCommit
    PreCommit --> PipInstall
    PipInstall --> AptInstall
```

Sources: [.github/workflows/test-plugin.yml:37-58](), [.github/workflows/test-plugin.yml:66-72]()

### Stage 2: Build and Validation

| Step | Command | Purpose |
|------|---------|---------|
| Pre-commit checks | `python3 -m pre_commit run --all-files --verbose` | Code quality validation |
| Triton build | `pip install --no-build-isolation -vvv '.[tests]'` | Build Triton with plugin |
| LIT test discovery | `LIT_TEST_DIR="build/$(ls build \| grep -i cmake)/third_party/triton_shared/test"` | Locate test directory |
| LIT execution | `lit -v "${LIT_TEST_DIR}"` | Run MLIR conversion tests |

Sources: [.github/workflows/test-plugin.yml:60-84](), [.github/workflows/test-plugin.yml:134-158]()

### Stage 3: Runtime Testing

```mermaid
flowchart LR
    subgraph "test_environment_setup"
        TorchInstall["pip install torch --index-url pytorch.org/whl/cpu"]
        PytestInstall["pip install pytest"]
        EnvSetup["Setup TRITON_SHARED_OPT_PATH and LLVM_BINARY_DIR"]
    end
    
    subgraph "test_execution"
        PytestRun["pytest python/examples"]
        ExampleValidation["Validate CPU backend examples"]
    end
    
    TorchInstall --> PytestInstall
    PytestInstall --> EnvSetup
    EnvSetup --> PytestRun
    PytestRun --> ExampleValidation
```

Sources: [.github/workflows/test-plugin.yml:86-101](), [.github/workflows/test-plugin.yml:160-175]()

## Workflow Orchestration and Dependencies

The CI/CD system uses a hierarchical workflow structure where higher-level workflows orchestrate lower-level execution workflows.

### Integration Tests Workflow

The `integration-tests.yml` workflow serves as the primary entry point for pull request and push validation:

```mermaid
sequenceDiagram
    participant "PR/Push Event" as Event
    participant "integration-tests.yml" as Integration
    participant "test-plugin.yml" as TestPlugin
    participant "GitHub Status" as Status
    
    Event->>Integration: "Trigger on pull_request/push to main"
    Integration->>TestPlugin: "uses: ./.github/workflows/test-plugin.yml"
    Note over Integration,TestPlugin: "with: triton-shared-ref: ${{ github.ref }}"
    TestPlugin->>TestPlugin: "Execute build_and_test_triton_shared"
    TestPlugin->>TestPlugin: "Execute build_and_test_triton_shared_arm" 
    TestPlugin-->>Integration: "Return job results"
    Integration-->>Status: "Report success/failure to PR"
```

Sources: [.github/workflows/integration-tests.yml:10-13]()

### Nightly Tests Workflow

The `nightly-tests.yml` workflow provides scheduled testing with automated failure reporting:

```mermaid
sequenceDiagram
    participant "Cron Schedule" as Cron
    participant "nightly-tests.yml" as Nightly
    participant "test-plugin.yml" as TestPlugin
    participant "report-failure job" as Report
    participant "GitHub Issues" as Issues
    
    Cron->>Nightly: "schedule: cron '23 10 * * *'"
    Nightly->>TestPlugin: "uses: ./.github/workflows/test-plugin.yml"
    Note over Nightly,TestPlugin: "with: triton-shared-ref: 'main', triton-ref: 'main'"
    TestPlugin-->>Nightly: "Return test results"
    
    alt "Tests failed"
        Nightly->>Report: "needs: [call-workflow], if: failure()"
        Report->>Issues: "gh issue create/comment with label 'nightly-build-failure'"
        Report->>Issues: "Notify @microsoft/aifx-compilers"
    end
```

Sources: [.github/workflows/nightly-tests.yml:4-5](), [.github/workflows/nightly-tests.yml:17-24](), [.github/workflows/nightly-tests.yml:31-52]()

### Test Plugin Workflow Parameters

The `test-plugin.yml` workflow accepts configurable parameters for flexible execution:

| Parameter | Type | Required | Default | Purpose |
|-----------|------|----------|---------|---------|
| `triton-ref` | string | false | - | Specific Triton commit to test against |
| `triton-shared-ref` | string | true | - | Triton-shared commit/branch to test |
| `force-failure` | boolean | false | false | Force failure for testing pipeline |

Sources: [.github/workflows/test-plugin.yml:6-25]()

## Automated Failure Reporting System

The CI/CD pipeline includes sophisticated failure reporting that automatically creates and manages GitHub issues for build failures.

### Failure Detection and Reporting Logic

```mermaid
flowchart TD
    subgraph "failure_detection"
        TestFailure["needs.call-workflow.result == 'failure'"]
        ScheduleTrigger["github.event_name == 'schedule'"]
        ManualTrigger["inputs.notify-on-failure == true"]
    end
    
    subgraph "issue_management"
        SearchIssues["gh issue list --label nightly-build-failure --state open"]
        CreateIssue["gh issue create with title 'Nightly Build Failure YYYY-MM-DD'"]
        CommentIssue["gh issue comment on existing issue"]
    end
    
    subgraph "notification"
        NotifyTeam["cc @microsoft/aifx-compilers"]
        BuildURL["Include ${{ github.server_url }}/.../actions/runs/${{ github.run_id }}"]
    end
    
    TestFailure --> SearchIssues
    ScheduleTrigger --> SearchIssues
    ManualTrigger --> SearchIssues
    
    SearchIssues -->|"No existing issues"| CreateIssue
    SearchIssues -->|"Issue exists"| CommentIssue
    
    CreateIssue --> NotifyTeam
    CommentIssue --> NotifyTeam
    NotifyTeam --> BuildURL
```

Sources: [.github/workflows/nightly-tests.yml:31-52]()

## Cross-Platform Testing

To ensure broad compatibility, tests run on both x86 and ARM architectures:

| Architecture | Job | Purpose |
|--------------|-----|---------|
| x86-64 | build_and_test_triton_shared | Test on standard server environments |
| ARM | build_and_test_triton_shared_arm | Test on ARM-based environments |

This cross-platform approach ensures that triton-shared works correctly on different hardware architectures, which is particularly important for a compiler middle layer that targets various hardware backends.

Sources: [.github/workflows/test-plugin.yml:29-101](), [.github/workflows/test-plugin.yml:104-175]()

---

# Page: Examples and Usage

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/test_load_2d_tensor_block.py](python/examples/test_load_2d_tensor_block.py)
- [python/examples/test_load_2d_tensor_col.py](python/examples/test_load_2d_tensor_col.py)
- [python/examples/test_matmul.py](python/examples/test_matmul.py)
- [python/examples/test_modulo.py](python/examples/test_modulo.py)
- [python/examples/test_reduce.py](python/examples/test_reduce.py)
- [python/examples/test_softmax.py](python/examples/test_softmax.py)
- [python/examples/test_splat.py](python/examples/test_splat.py)
- [python/examples/test_vec_add.py](python/examples/test_vec_add.py)

</details>



This page provides practical examples of using triton-shared for accelerating common neural network operations. It demonstrates how to implement kernels using Triton's programming model, optimize their performance, and benchmark them against reference implementations. For information about the architecture and conversion systems, see [Architecture](#2) and [Conversion Systems](#3).

## Overview of Examples

The triton-shared repository includes comprehensive example implementations that demonstrate Triton kernels for common operations and memory access patterns:

**Core Operation Examples**
```mermaid
flowchart TD
    Examples["triton-shared Examples"] --> BasicOps["Basic Operations"]
    Examples --> MemoryPatterns["Memory Access Patterns"]
    Examples --> CompilerInspection["Compiler Pipeline Inspection"]
    
    BasicOps --> VecAdd["Vector Addition\n(add_kernel)"]
    BasicOps --> MatMul["Matrix Multiplication\n(matmul_kernel)"]
    BasicOps --> Softmax["Softmax\n(softmax_kernel)"]
    BasicOps --> Reduce["Reduction\n(reduce_kernel_2d)"]
    BasicOps --> Splat["Splat Operation\n(splat)"]
    
    MemoryPatterns --> Load2DCol["2D Column Loading\n(test_load_2d_tensor_col)"]
    MemoryPatterns --> Load2DBlock["2D Block Loading\n(test_load_2d_tensor_block)"]
    MemoryPatterns --> ModuloOps["Modulo Patterns\n(test_modulo)"]
    
    CompilerInspection --> InspectIR["Intermediate Representations\n(ttir, ttsharedir, llir)"]
    
    VecAdd --> VecAddFile["test_vec_add.py"]
    MatMul --> MatMulFile["test_matmul.py"]
    Softmax --> SoftmaxFile["test_softmax.py"]
    Reduce --> ReduceFile["test_reduce.py"]
    Splat --> SplatFile["test_splat.py"]
    Load2DCol --> Load2DColFile["test_load_2d_tensor_col.py"]
    Load2DBlock --> Load2DBlockFile["test_load_2d_tensor_block.py"]
    ModuloOps --> ModuloFile["test_modulo.py"]
```

Sources: [python/examples/test_vec_add.py](), [python/examples/test_matmul.py](), [python/examples/test_softmax.py](), [python/examples/test_reduce.py](), [python/examples/test_splat.py](), [python/examples/test_load_2d_tensor_col.py](), [python/examples/test_load_2d_tensor_block.py](), [python/examples/test_modulo.py]()

## Common Structure of Examples

All examples follow a similar structure:

1. **Kernel Definition**: A function decorated with `@triton.jit` that implements the core computation
2. **Python Wrapper**: A function that sets up inputs/outputs and launches the kernel
3. **Test Function**: Verifies correctness against a PyTorch reference implementation
4. **Benchmark Function**: Measures performance compared to PyTorch

```mermaid
flowchart TD
    KernelDef["@triton.jit\nKernel Definition"] --> ProgramID["tl.program_id(axis)\nParallelization"]
    ProgramID --> MemPointers["Pointer Arithmetic\nOffsets Calculation"]
    MemPointers --> MemLoad["tl.load(ptr, mask)\nLoad Input Data"]
    MemLoad --> Compute["Computation\n(tl.dot, arithmetic ops)"]
    Compute --> MemStore["tl.store(ptr, value, mask)\nStore Result"]
    
    subgraph "Meta-parameters"
        BlockSize["BLOCK_SIZE: tl.constexpr\n(Tile Size)"]
        NumWarps["num_warps\n(Threads per Kernel)"]
    end
    
    subgraph "Launch Grid"
        GridSize["grid = lambda meta: (...)\n(Number of Kernels)"]
    end
    
    BlockSize --> KernelDef
    NumWarps --> KernelDef
    GridSize --> KernelDef
```

Sources: [python/examples/test_vec_add.py:8-34](), [python/examples/test_matmul.py:33-108](), [python/examples/test_layernorm.py:29-76](), [python/examples/test_softmax.py:8-29]()

## Vector Addition Example

The vector addition example demonstrates the simplest use case of Triton - element-wise operations with 1D parallelism.

### Key Implementation Details

1. The kernel `add_kernel` takes input pointers, output pointer, size, and block size
2. It divides the input vectors into blocks processed by different program instances
3. It uses masks to handle cases where the vector size isn't a multiple of the block size

```
@triton.jit
def add_kernel(
    x_ptr,          # Pointer to first input vector
    y_ptr,          # Pointer to second input vector
    output_ptr,     # Pointer to output vector
    n_elements,     # Size of the vector
    BLOCK_SIZE: tl.constexpr,  # Number of elements per program
):
    # Get program ID and calculate offsets
    pid = tl.program_id(axis=0)
    block_start = pid * BLOCK_SIZE
    offsets = block_start + tl.arange(0, BLOCK_SIZE)
    mask = offsets < n_elements
    
    # Load inputs, compute sum, and store result
    x = tl.load(x_ptr + offsets, mask=mask)
    y = tl.load(y_ptr + offsets, mask=mask)
    output = x + y
    tl.store(output_ptr + offsets, output, mask=mask)
```

The Python wrapper function `add()` allocates the output tensor and launches the kernel with an appropriate grid size.

Sources: [python/examples/test_vec_add.py:8-34](), [python/examples/test_vec_add.py:37-53]()

## Matrix Multiplication Example

The matrix multiplication example demonstrates a more complex operation with 2D tiled access patterns.

### Key Implementation Details

1. The kernel `matmul_kernel` implements a blocked matrix multiplication algorithm
2. It uses a grouped ordering of program IDs to promote L2 cache reuse
3. It accumulates partial results in higher precision (float32) for numerical stability
4. It supports fusing activation functions (like leaky_relu) into the kernel

### Memory Access Pattern

```mermaid
flowchart TD
    MatrixA["Matrix A (M×K)"] --> Blocks["Tiled Blocks"]
    MatrixB["Matrix B (K×N)"] --> Blocks
    Blocks --> DotProduct["tl.dot(a, b)\nMatrix Multiplication"]
    DotProduct --> Accumulate["accumulator += result\nAccumulate Results"]
    Accumulate --> Optional["Optional Activation\n(e.g., leaky_relu)"]
    Optional --> StoreOutput["Store to Output Matrix C"]
    
    subgraph "Per-Block Processing"
        LoadA["Load Block from A\na = tl.load(a_ptrs, mask)"]
        LoadB["Load Block from B\nb = tl.load(b_ptrs, mask)"]
        Multiply["Multiply Blocks\naccumulator += tl.dot(a, b)"]
        AdvanceK["Advance to Next K Block"]
        
        LoadA --> LoadB --> Multiply --> AdvanceK
        AdvanceK --> |"Loop until K dimension\nis fully processed"| LoadA
    end
```

Sources: [python/examples/test_matmul.py:33-108](), [python/examples/test_matmul.py:119-142]()

## Reduction Example

The reduction example demonstrates how to implement efficient parallel reduction operations using `tl.make_block_ptr` and `triton.language.sum`.

### Key Implementation Details

1. The kernel `reduce_kernel_2d` processes reductions along one dimension using block pointers
2. It uses `tl.make_block_ptr` for structured memory access with proper boundary checking
3. It demonstrates how to inspect the compilation pipeline intermediate representations
4. Each program instance processes a different stride of the input data

### Processing Flow

```mermaid
flowchart TD
    InputTensor["Input Tensor\n(n_elements × tl.num_programs)"] --> ProgramGrid["Program Grid\n(n_cols programs)"]
    
    subgraph "Per-Program Operations"
        BlockPtr["Create Block Pointer\ntl.make_block_ptr(base, shape, strides, offsets)"]
        LoadData["Load Block\ntl.load(block_ptr, boundary_check=[0])"]
        Reduce["Reduce Sum\ntl.sum(x, axis=0)"]
        StoreResult["Store Result\ntl.store(output_ptr + pid0, output)"]
        
        BlockPtr --> LoadData --> Reduce --> StoreResult
    end
    
    ProgramGrid --> BlockPtr
    StoreResult --> OutputTensor["Output Tensor\n(n_cols,)"]
    
    subgraph "Compiler Inspection"
        CompileSource["triton.compiler.ASTSource"]
        CompileTarget["triton.compile(src, target)"]
        InspectIRs["ret.asm['ttir']\nret.asm['ttsharedir']\nret.asm['llir']\nret.asm['obj']"]
        
        CompileSource --> CompileTarget --> InspectIRs
    end
```

Sources: [python/examples/test_reduce.py:8-30](), [python/examples/test_reduce.py:44-61]()

## Softmax Example

The softmax example demonstrates how to implement a row-wise normalization operation.

### Key Implementation Details

1. The kernel `softmax_kernel` processes each row of the input independently
2. It subtracts the maximum value for numerical stability
3. It computes the exponential and normalizes by the sum
4. It adapts the number of warps based on the block size for optimal performance

### Processing Flow

```mermaid
flowchart TD
    Input["Input Matrix"] --> RowProcess["Process Each Row\n(One program per row)"]
    
    subgraph "Per-Row Operations"
        LoadRow["Load Row\nrow = tl.load(input_ptrs, mask)"]
        FindMax["Find Maximum\ntl.max(row, axis=0)"]
        Subtract["Subtract Maximum\nrow_minus_max = row - max"]
        Exponentiate["Exponentiate\nnumerator = tl.exp(row_minus_max)"]
        SumExp["Sum Exponents\ndenominator = tl.sum(numerator)"]
        Normalize["Normalize\nsoftmax_output = numerator / denominator"]
        Store["Store Result\ntl.store(output_ptrs, softmax_output)"]
        
        LoadRow --> FindMax --> Subtract --> Exponentiate --> SumExp --> Normalize --> Store
    end
    
    RowProcess --> LoadRow
    Store --> Output["Output Matrix"]
```

Sources: [python/examples/test_softmax.py:8-29](), [python/examples/test_softmax.py:32-58]()

## Benchmarking Utilities

The examples include a benchmarking utility to measure and compare performance:

```python
@benchmark.measure()
def bench_function(size, provider):
    # Setup input data
    # Execute operation based on provider ('torch' or 'triton')
    # Measure performance
```

Key features of the benchmarking utility:

| Feature | Description |
|---------|-------------|
| Wall Time | Measures real elapsed time using `time.perf_counter()` |
| CPU Time | Measures process CPU time using `time.process_time()` |
| Statistics | Reports average, minimum, standard deviation, and maximum times |
| Multiple Runs | Executes each operation multiple times for reliable measurements |
| CPU Backend | Selects the appropriate CPU backend for Triton |

Sources: [python/examples/test_vec_add.py:71-78](), [python/examples/test_matmul.py:160-167](), [python/examples/test_softmax.py:68-75]()

## Using the CPU Backend

All examples demonstrate the use of the CPU backend for Triton.

To use the CPU backend:

1. Import the required modules:
   ```python
   import triton
   from triton.backends.triton_shared.driver import CPUDriver
   ```

2. Set the CPU driver as active:
   ```python
   def select_cpu_backend():
       triton.runtime.driver.set_active(CPUDriver())
   ```

3. Call this function before executing any Triton kernels:
   ```python
   if __name__ == "__main__":
       benchmark.select_cpu_backend()
       # Execute kernels...
   ```

Sources: [python/examples/test_vec_add.py:81-82](), [python/examples/test_matmul.py:170-171](), [python/examples/test_softmax.py:78-79]()

## Best Practices

Based on the examples, here are some best practices for using triton-shared:

1. **Memory Access Patterns**:
   - Use tiled access patterns for better cache utilization
   - Use masks to handle boundary conditions

2. **Numerical Stability**:
   - Accumulate in higher precision (float32) when possible
   - Use techniques like maximum subtraction in softmax
   - Add small epsilon values to denominators to prevent division by zero

3. **Performance Optimization**:
   - Adjust block sizes based on the operation and data size
   - Scale the number of warps with problem complexity
   - Use constexpr meta-parameters for compile-time optimization

4. **Validation**:
   - Always test against a reference implementation
   - Use appropriate tolerance values for floating-point comparisons
   - Test with various input shapes and sizes

Sources: [python/examples/test_vec_add.py](), [python/examples/test_matmul.py](), [python/examples/test_layernorm.py](), [python/examples/test_softmax.py]()

---

# Page: Python Kernel Examples

# Python Kernel Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/test_load_2d_tensor_block.py](python/examples/test_load_2d_tensor_block.py)
- [python/examples/test_load_2d_tensor_col.py](python/examples/test_load_2d_tensor_col.py)
- [python/examples/test_matmul.py](python/examples/test_matmul.py)
- [python/examples/test_modulo.py](python/examples/test_modulo.py)
- [python/examples/test_reduce.py](python/examples/test_reduce.py)
- [python/examples/test_softmax.py](python/examples/test_softmax.py)
- [python/examples/test_splat.py](python/examples/test_splat.py)
- [python/examples/test_vec_add.py](python/examples/test_vec_add.py)

</details>



## Purpose and Scope

This page documents the Python kernel examples in the triton-shared repository that demonstrate common Triton programming patterns and serve as test cases for the compilation pipeline. These examples showcase typical GPU kernel operations including linear algebra, memory access patterns, and data transformations that are converted through the triton-shared middle layer.

For information about the conversion systems that process these kernels, see [Conversion Systems](#3). For details about the CPU backend that executes these examples, see [CPU Backend](#5).

## Kernel Pattern Overview

The examples demonstrate several fundamental kernel categories that exercise different aspects of the triton-shared compilation pipeline:

```mermaid
graph TB
    subgraph "Kernel Categories"
        A["Basic Operations<br/>add_kernel, splat"]
        B["Linear Algebra<br/>matmul_kernel, softmax_kernel"]
        C["Reduction Operations<br/>reduce_kernel_2d"]
        D["Memory Patterns<br/>Block loading, Column access"]
        E["Complex Addressing<br/>Modulo operations, Wrapping"]
    end
    
    subgraph "Core Triton Language Features"
        F["tl.program_id()"]
        G["tl.load() / tl.store()"]
        H["tl.make_block_ptr()"]
        I["tl.arange(), tl.zeros()"]
        J["tl.dot(), tl.sum()"]
        K["Masking operations"]
    end
    
    subgraph "Memory Access Patterns"
        L["Strided access<br/>stride_am, stride_bn"]
        M["Block pointers<br/>block_shape, offsets"]
        N["Boundary handling<br/>boundary_check, mask"]
        O["Pointer arithmetic<br/>offs_am, offs_bn"]
    end
    
    A --> F
    A --> G
    B --> J
    B --> L
    C --> J
    C --> M
    D --> H
    D --> N
    E --> O
    E --> K
    
    F --> L
    G --> M
    H --> N
    I --> O
    J --> K
```

Sources: [python/examples/test_vec_add.py:8-34](), [python/examples/test_matmul.py:33-108](), [python/examples/test_reduce.py:8-29](), [python/examples/test_load_2d_tensor_block.py:19-51]()

## Basic Operations

### Vector Addition

The `add_kernel` demonstrates fundamental Triton concepts including program ID calculation, pointer arithmetic, and masked memory operations:

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| Program ID | `tl.program_id(axis=0)` | Identifies current parallel instance |
| Offset calculation | `block_start + tl.arange(0, BLOCK_SIZE)` | Creates element indices |
| Masked loading | `tl.load(x_ptr + offsets, mask=mask)` | Safe memory access |
| Arithmetic | `output = x + y` | Element-wise computation |
| Masked storing | `tl.store(output_ptr + offsets, output, mask=mask)` | Safe memory write |

The kernel uses a 1D grid where each program processes `BLOCK_SIZE` elements, with masking to handle non-multiple input sizes.

Sources: [python/examples/test_vec_add.py:8-34]()

### Splat Operations

The `splat` kernel demonstrates broadcasting a scalar value across a 2D tensor using `tl.full()`:

```mermaid
graph LR
    A["f32_val<br/>Scalar input"] --> B["tl.full()<br/>Create 2D tensor"]
    B --> C["2D pointer array<br/>offs_row, offs_col"]
    C --> D["tl.store()<br/>Write to memory"]
    
    E["pid0"] --> F["2 * pid0<br/>Row offset"]
    F --> C
```

Sources: [python/examples/test_splat.py:7-21]()

## Linear Algebra Operations

### Matrix Multiplication

The `matmul_kernel` implements a blocked matrix multiplication with advanced features:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Block mapping | `pid_m`, `pid_n` calculation | Maps program to output blocks |
| Grouped ordering | `GROUP_SIZE_M` | Promotes L2 cache reuse |
| Pointer blocks | `a_ptrs`, `b_ptrs` arrays | Efficient memory access |
| Accumulation loop | K-dimension iteration | Computes partial products |
| Activation fusion | `leaky_relu(accumulator)` | Fuses activation functions |

The kernel uses a sophisticated program ID mapping scheme to optimize memory locality and supports configurable block sizes through `BLOCK_SIZE_M`, `BLOCK_SIZE_N`, and `BLOCK_SIZE_K`.

Sources: [python/examples/test_matmul.py:33-108]()

### Softmax

The `softmax_kernel` demonstrates row-wise parallel processing with reduction operations:

```mermaid
graph TD
    A["row_idx = tl.program_id(0)"] --> B["Load row with masking"]
    B --> C["row - tl.max(row, axis=0)"]
    C --> D["tl.exp(row_minus_max)"]
    D --> E["tl.sum(numerator, axis=0)"]
    E --> F["numerator / denominator"]
    F --> G["Store with masking"]
    
    H["BLOCK_SIZE"] --> I["Next power of 2<br/>triton.next_power_of_2()"]
    I --> B
    I --> G
```

The kernel parallelizes across rows while computing reductions within each row, using power-of-2 block sizes for efficiency.

Sources: [python/examples/test_softmax.py:8-29]()

## Reduction Operations

The `reduce_kernel_2d` demonstrates structured reduction using `tl.make_block_ptr()`:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Block pointer | `tl.make_block_ptr()` with shape, strides | Structured memory access |
| Boundary checking | `boundary_check=[0]` | Safe access at boundaries |
| Reduction operation | `triton.language.sum(x, axis=0)` | Sum reduction along axis |
| Stride-based access | `stride * pid0` offset | Non-contiguous access patterns |

This pattern is commonly used for reductions along specific tensor dimensions.

Sources: [python/examples/test_reduce.py:8-29]()

## Memory Access Patterns

### 2D Tensor Block Loading

The block loading kernels demonstrate different memory access strategies:

```mermaid
graph TB
    subgraph "Column Loading Pattern"
        A["kernel (test_load_2d_tensor_col.py)"]
        A --> B["BLOCK_SIZE_ROW x 1 blocks"]
        B --> C["Each program loads full column"]
    end
    
    subgraph "Block Loading Pattern"  
        D["kernel (test_load_2d_tensor_block.py)"]
        D --> E["BLOCK_SIZE_ROW x BLOCK_SIZE_COL blocks"]
        E --> F["2D grid: (rows//BLOCK_ROW, cols//BLOCK_COL)"]
    end
    
    subgraph "Common Features"
        G["tl.make_block_ptr()"]
        H["shape, strides, offsets"]
        I["block_shape, order"]
        J["Boundary handling"]
    end
    
    B --> G
    E --> G
    G --> H
    H --> I
    I --> J
```

Sources: [python/examples/test_load_2d_tensor_col.py:19-46](), [python/examples/test_load_2d_tensor_block.py:19-51]()

### Modulo and Wrapping Operations

The modulo test cases demonstrate complex addressing patterns that exercise pointer analysis:

| Pattern | Example | Triton Construct |
|---------|---------|------------------|
| 1D modulo | `(6 + tl.arange(0, 4)) % N` | Wrapping within dimension |
| 2D modulo | `(2 + tl.arange(0, 4)) % M` | Row wrapping |
| Stacked operations | Loop with modulo addressing | Combined patterns |
| Masked loops | `mask=offs_k[:, None] < 2` | Conditional access |

These patterns test the triton-shared pointer analysis system's ability to handle complex address calculations.

Sources: [python/examples/test_modulo.py:54-98](), [python/examples/test_modulo.py:101-148](), [python/examples/test_modulo.py:151-208]()

## Integration with triton-shared Pipeline

The examples integrate with the triton-shared compilation pipeline through several mechanisms:

```mermaid
graph TD
    subgraph "Python Examples"
        A["@triton.jit decorated functions"]
        B["test_*() functions"]
        C["Grid launch: kernel[grid]()"]
        D["torch.testing.assert_close()"]
    end
    
    subgraph "Compilation Pipeline Integration"
        E["triton.compiler.ASTSource"]
        F["triton.compile()"]
        G["GPUTarget(device, 0, 0)"]
        H["ret.asm stages"]
    end
    
    subgraph "Assembly Output Stages"
        I["ret.asm['ttir']<br/>Triton IR"]
        J["ret.asm['ttsharedir']<br/>triton-shared IR"]
        K["ret.asm['llir']<br/>LLVM IR"]
        L["ret.asm['obj']<br/>Object code"]
    end
    
    subgraph "Runtime Integration"
        M["benchmark.select_cpu_backend()"]
        N["torch.device('cpu')"]
        O["CPUBackend execution"]
    end
    
    A --> E
    B --> F
    C --> G
    E --> F
    F --> H
    
    H --> I
    I --> J
    J --> K
    K --> L
    
    B --> M
    M --> N
    N --> O
    
    D --> O
```

The `test_reduce.py` example demonstrates explicit compilation pipeline usage by creating an `ASTSource` and calling `triton.compile()` to inspect intermediate representations at each stage.

Sources: [python/examples/test_reduce.py:44-61](), [python/examples/test_matmul.py:170-174](), [python/examples/test_vec_add.py:81-85]()

## Testing and Validation Patterns

The examples follow consistent testing patterns:

| Component | Pattern | Purpose |
|-----------|---------|---------|
| Test functions | `def test(device):` | Device-agnostic testing |
| Reference implementation | PyTorch operations | Correctness validation |
| Assertion | `torch.testing.assert_close()` | Numerical comparison |
| Benchmarking | `@benchmark.measure()` decorator | Performance measurement |
| Backend selection | `benchmark.select_cpu_backend()` | CPU execution setup |

These patterns ensure the examples serve both as documentation and as regression tests for the triton-shared compilation pipeline.

Sources: [python/examples/test_matmul.py:145-157](), [python/examples/test_softmax.py:60-65](), [python/examples/test_vec_add.py:56-69]()

---

# Page: Conversion Test Cases and Patterns

# Conversion Test Cases and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/Conversion/StructuredToMemref/addptr_for_more_init_args.mlir](test/Conversion/StructuredToMemref/addptr_for_more_init_args.mlir)
- [test/Conversion/StructuredToMemref/dot.mlir](test/Conversion/StructuredToMemref/dot.mlir)
- [test/Conversion/StructuredToMemref/use_dot_opc.mlir](test/Conversion/StructuredToMemref/use_dot_opc.mlir)
- [test/Conversion/StructuredToMemref/use_end_chain.mlir](test/Conversion/StructuredToMemref/use_end_chain.mlir)
- [test/Conversion/StructuredToMemref/use_mid_chain.mlir](test/Conversion/StructuredToMemref/use_mid_chain.mlir)
- [test/Conversion/TritonArithToLinalg/dot.mlir](test/Conversion/TritonArithToLinalg/dot.mlir)
- [test/Conversion/TritonToLinalg/convert_argmin_argmax_2d.mlir](test/Conversion/TritonToLinalg/convert_argmin_argmax_2d.mlir)
- [test/Conversion/TritonToLinalg/dot.mlir](test/Conversion/TritonToLinalg/dot.mlir)
- [test/Conversion/TritonToLinalg/use_dot_opc.mlir](test/Conversion/TritonToLinalg/use_dot_opc.mlir)
- [test/Conversion/TritonToLinalg/use_end_chain.mlir](test/Conversion/TritonToLinalg/use_end_chain.mlir)
- [test/Conversion/TritonToLinalg/use_mid_chain.mlir](test/Conversion/TritonToLinalg/use_mid_chain.mlir)
- [test/Conversion/TritonToLinalgExperimental/conditional_ptr_as_src_for_yield_input.mlir](test/Conversion/TritonToLinalgExperimental/conditional_ptr_as_src_for_yield_input.mlir)
- [test/Conversion/TritonToLinalgExperimental/unstructured_ptr_used_in_loop.mlir](test/Conversion/TritonToLinalgExperimental/unstructured_ptr_used_in_loop.mlir)
- [test/Conversion/TritonToStructured/conditional_ptr_as_src_for_yield_input.mlir](test/Conversion/TritonToStructured/conditional_ptr_as_src_for_yield_input.mlir)

</details>



This document catalogs the key test cases and conversion patterns that demonstrate how Triton IR is transformed through the various conversion passes in triton-shared. These test cases serve as both validation for the conversion infrastructure and examples of supported transformation patterns.

For information about the conversion system architecture, see [Conversion Systems](#3). For details on specific conversion passes, see [Triton Arith to Linalg Conversion](#3.1), [Triton to Structured Conversion](#3.3), and [Structured to Memref Conversion](#3.5).

## Test Infrastructure Organization

The conversion test cases are organized under `test/Conversion/` into several categories that correspond to the major conversion passes:

| Test Directory | Purpose | Target Dialect |
|---|---|---|
| `TritonToLinalg` | Direct Triton to Linalg conversion | `linalg.*` operations |
| `TritonArithToLinalg` | Arithmetic-focused conversions | `linalg.*` with arithmetic ops |
| `TritonToLinalgExperimental` | Full pipeline conversion | Multiple target dialects |
| `TritonToStructured` | Pointer analysis and structuring | `tts.*` operations |
| `StructuredToMemref` | Structured to memory operations | `memref.*` operations |
| `UnstructuredToMemref` | Unstructured memory lowering | `memref.*` operations |

**Test Case Flow Diagram**
```mermaid
graph TD
    A["Triton IR Input"] --> B["TritonToStructured"]
    A --> C["TritonArithToLinalg"]
    A --> D["TritonToLinalgExperimental"]
    
    B --> E["tts.make_tptr operations"]
    E --> F["StructuredToMemref"]
    F --> G["memref.reinterpret_cast"]
    
    C --> H["linalg.generic operations"]
    H --> I["tensor operations"]
    
    D --> J["Multi-stage pipeline"]
    J --> K["Final executable form"]
    
    L["Test Validation"] --> M["CHECK directives"]
    M --> N["Pattern matching"]
    N --> O["Output verification"]
```

Sources: [test/Conversion/TritonToStructured/conditional_ptr_as_src_for_yield_input.mlir:1](), [test/Conversion/TritonToLinalg/dot.mlir:1](), [test/Conversion/TritonToLinalgExperimental/conditional_ptr_as_src_for_yield_input.mlir:1]()

## Matrix Multiplication Patterns

Matrix multiplication represents one of the core conversion patterns, demonstrating the transformation from high-level `tt.dot` operations to optimized `linalg.matmul` operations.

**Dot Operation Conversion Flow**
```mermaid
graph LR
    A["tt.dot operation"] --> B["Pointer arithmetic analysis"]
    B --> C["Memory layout calculation"]
    C --> D["memref.reinterpret_cast"]
    D --> E["linalg.matmul"]
    E --> F["bufferization.materialize_in_destination"]
    
    G["tt.load operations"] --> H["Memory copy operations"]
    H --> I["bufferization.to_tensor"]
    I --> E
    
    J["tt.trans operations"] --> K["linalg.transpose"]
    K --> E
```

The basic matrix multiplication pattern involves several key transformations:

1. **Pointer Arithmetic Resolution**: Complex address calculations are analyzed and converted to structured memory access patterns
2. **Memory Layout Optimization**: Stride and offset calculations are optimized for the target memory layout
3. **Transpose Handling**: Matrix transpose operations are converted to `linalg.transpose` 
4. **Accumulator Initialization**: Zero initialization is handled through `linalg.fill` operations

Sources: [test/Conversion/TritonToLinalg/dot.mlir:46](), [test/Conversion/StructuredToMemref/dot.mlir:46](), [test/Conversion/TritonArithToLinalg/dot.mlir:46]()

## Pointer Arithmetic and Memory Access Patterns

Complex pointer arithmetic patterns demonstrate the sophisticated analysis capabilities of the conversion system. These patterns are particularly important for handling gather/scatter operations and complex memory access patterns.

**Conditional Pointer Usage Pattern**
```mermaid
graph TD
    A["tt.addptr with offsets"] --> B["PtrAnalysis"]
    B --> C["PtrState computation"]
    C --> D{"Conditional branch?"}
    
    D -->|Yes| E["scf.if operation"]
    D -->|No| F["Direct conversion"]
    
    E --> G["Branch-specific pointer calculation"]
    G --> H["scf.yield with pointer"]
    H --> I["tts.make_tptr operations"]
    
    F --> I
    I --> J["Memory access optimization"]
    J --> K["memref operations"]
```

The conditional pointer pattern demonstrates several important capabilities:

1. **Control Flow Handling**: Pointer calculations within `scf.if` blocks are properly analyzed
2. **Data Flow Analysis**: Values flowing through `scf.yield` operations maintain pointer semantics
3. **Structured Representation**: Complex pointer arithmetic is converted to `tts.make_tptr` operations
4. **Memory Layout Preservation**: Stride and offset information is maintained through the conversion

Sources: [test/Conversion/TritonToStructured/conditional_ptr_as_src_for_yield_input.mlir:16-30](), [test/Conversion/TritonToLinalgExperimental/conditional_ptr_as_src_for_yield_input.mlir:16-30]()

## Memory Access Pattern Categories

The test cases reveal several distinct categories of memory access patterns that the conversion system handles:

### Sequential Access Patterns
- **Range-based access**: `tt.make_range` operations converted to index calculations
- **Stride calculations**: Regular memory access patterns with predictable strides
- **Broadcast operations**: Expanding dimensions for parallel access

### Irregular Access Patterns  
- **Gather operations**: Indirect memory access through index arrays
- **Conditional masking**: Memory access controlled by boolean masks
- **Scatter operations**: Writing to indirect memory locations

### Loop-carried Access Patterns
- **Pointer updates**: Iterative pointer arithmetic within loops
- **Accumulator patterns**: Values carried through loop iterations
- **Multiple pointer tracking**: Managing multiple evolving pointer values

**Memory Access Pattern Classification**
```mermaid
graph LR
    A["Memory Access Patterns"] --> B["Sequential"]
    A --> C["Irregular"] 
    A --> D["Loop-carried"]
    
    B --> E["tt.make_range"]
    B --> F["Stride calculations"]
    B --> G["tt.broadcast"]
    
    C --> H["Gather/scatter"]
    C --> I["Conditional masking"]
    C --> J["Index-based access"]
    
    D --> K["scf.for loops"]
    D --> L["Pointer updates"]
    D --> M["iter_args handling"]
    
    E --> N["linalg.generic"]
    F --> O["memref.reinterpret_cast"]
    G --> P["Broadcasting attrs"]
    
    H --> Q["Unstructured conversion"]
    I --> R["Mask analysis"]
    J --> S["Index tensors"]
```

Sources: [test/Conversion/StructuredToMemref/use_end_chain.mlir:8-35](), [test/Conversion/StructuredToMemref/use_mid_chain.mlir:9-36](), [test/Conversion/StructuredToMemref/addptr_for_more_init_args.mlir:14-40]()

## Reduction Operation Patterns

Reduction operations like `argmin` and `argmax` demonstrate the conversion of higher-level aggregation operations to efficient `linalg.reduce` implementations.

**Reduction Conversion Pattern**
```mermaid
graph TD
    A["tt.reduce operation"] --> B["Reduce region analysis"]
    B --> C["Combiner function extraction"]
    C --> D["Initial value computation"]
    D --> E["linalg.reduce generation"]
    
    F["Reduction arguments"] --> G["Input tensor preparation"]
    G --> H["Index tensor creation"]
    H --> E
    
    I["Reduction body"] --> J["Comparison operations"]
    J --> K["Selection logic"]
    K --> L["linalg.yield operations"]
```

Key aspects of reduction pattern conversion:

1. **Combiner Function Translation**: The reduction body containing comparison and selection logic is converted to equivalent `linalg.reduce` operations
2. **Initial Value Handling**: Appropriate initial values are computed (e.g., negative infinity for max operations)
3. **Index Tracking**: For `argmin`/`argmax` operations, index values are properly tracked alongside the data values
4. **Type Conversion**: Final results may require type conversion (e.g., `arith.sitofp` for index-to-float conversion)

Sources: [test/Conversion/TritonToLinalg/convert_argmin_argmax_2d.mlir:36-46](), [test/Conversion/TritonToLinalg/convert_argmin_argmax_2d.mlir:144-154]()

## Complex Control Flow Patterns

Advanced test cases demonstrate handling of complex control flow scenarios that combine multiple conversion challenges:

### Loop with Pointer Evolution
Loop-based patterns show how pointer values evolve through iterations while maintaining proper memory access semantics:

```mermaid
graph TD
    A["scf.for with pointer iter_args"] --> B["Loop body analysis"]
    B --> C["Pointer arithmetic per iteration"]
    C --> D["Memory access operations"]
    D --> E["iter_args update"]
    E --> F["Next iteration or exit"]
    
    G["Multiple pointer tracking"] --> H["Independent offset calculation"]
    H --> I["Simultaneous memory operations"]
    I --> J["Synchronized pointer updates"]
```

### Conditional Memory Access
Conditional patterns demonstrate branch-dependent memory access with proper data flow:

1. **Branch Analysis**: Control flow is analyzed to understand pointer usage in each branch
2. **Merge Point Handling**: Values from different branches are properly merged at join points
3. **Memory Layout Consistency**: Memory access patterns remain consistent across branches

Sources: [test/Conversion/StructuredToMemref/addptr_for_more_init_args.mlir:21-40](), [test/Conversion/TritonToLinalgExperimental/unstructured_ptr_used_in_loop.mlir:79-97]()

## Test Validation Patterns

The test infrastructure uses several validation patterns to ensure correct conversion:

### CHECK Directive Patterns
- **Negative checks**: `CHECK-NOT:` directives ensure unwanted operations are eliminated
- **Pattern matching**: `CHECK-DAG:` allows order-independent validation
- **Sequential validation**: Standard `CHECK:` directives verify operation ordering

### Output Verification Strategies
- **Dialect verification**: Ensuring complete conversion to target dialects
- **Memory layout validation**: Verifying correct stride and offset calculations  
- **Type preservation**: Ensuring data types are correctly maintained through conversion

**Test Validation Flow**
```mermaid
graph LR
    A["Input Triton IR"] --> B["Conversion Pass"]
    B --> C["Output IR"]
    C --> D["CHECK Directives"]
    
    D --> E["Pattern Matching"]
    E --> F["Negative Checks"]
    F --> G["Type Validation"]
    G --> H["Success/Failure"]
    
    I["FileCheck Tool"] --> D
    J["Test Infrastructure"] --> I
```

Sources: [test/Conversion/TritonToLinalgExperimental/conditional_ptr_as_src_for_yield_input.mlir:40-41](), [test/Conversion/TritonToLinalg/dot.mlir:52-84](), [test/Conversion/StructuredToMemref/dot.mlir:52-82]()