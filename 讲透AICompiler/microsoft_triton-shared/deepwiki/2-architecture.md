<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/triton-shared · page 2 Architecture · fetched 2026-11-17 -->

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

