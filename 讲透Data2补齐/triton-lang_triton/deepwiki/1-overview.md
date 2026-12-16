<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/llvm-build.yml](.github/workflows/llvm-build.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [cmake/llvm-build-info.json](cmake/llvm-build-info.json)
- [docs/conf.py](docs/conf.py)
- [docs/getting-started/installation.rst](docs/getting-started/installation.rst)
- [docs/index.rst](docs/index.rst)
- [docs/programming-guide/chapter-3/debugging.rst](docs/programming-guide/chapter-3/debugging.rst)
- [docs/python-api/triton.language.rst](docs/python-api/triton.language.rst)
- [python/test/unit/tools/test_irsource.py](python/test/unit/tools/test_irsource.py)
- [python/triton/__init__.py](python/triton/__init__.py)
- [python/triton/_filecheck.py](python/triton/_filecheck.py)
- [python/triton/compiler/__init__.py](python/triton/compiler/__init__.py)
- [python/triton/experimental/gluon/_runtime.py](python/triton/experimental/gluon/_runtime.py)
- [python/tutorials/07-extern-functions.py](python/tutorials/07-extern-functions.py)
- [python/tutorials/08-grouped-gemm.py](python/tutorials/08-grouped-gemm.py)
- [scripts/build-llvm-project.sh](scripts/build-llvm-project.sh)

</details>



## Purpose and Scope

This document introduces the Triton compiler system, explaining its purpose as a domain-specific language (DSL) and compiler infrastructure for GPU programming. It provides a high-level summary of Triton's architecture, compilation flow, and key components to help developers understand how Python kernel code transforms into optimized GPU binaries.

This is a parent page. For detailed information about specific subsystems, refer to the child pages:
- **System Architecture and Compilation Flow**: see [System Architecture and Compilation Flow](#1.1) for details on the overall compilation pipeline from Python source through TTIR, TTGIR, LLIR to final GPU binaries.
- **Repository Structure**: see [Repository Structure](#1.2) for details on the organization of the repository, major directories, and how the codebase is structured between Python and C++ components.

**Sources:** [README.md:23-29](), [python/triton/language/core.py:1-20]()

---

## What is Triton?

Triton is an open-source language and compiler for writing custom deep-learning primitives that execute on GPUs. It provides:

- **A Python-embedded DSL**: Users write GPU kernels in Python using the `triton.language` API [python/triton/language/core.py:122-136]().
- **High-level abstractions**: Block-based tensor operations instead of low-level thread management [python/triton/language/core.py:17-18]().
- **Multi-backend support**: Targets NVIDIA GPUs (CUDA) and AMD GPUs (ROCm/HIP) [python/triton/compiler/compiler.py:5-7]().
- **Automatic optimization**: Layout optimization, memory coalescing, and operation fusion.
- **JIT compilation**: Kernels are compiled at runtime with specialization and caching [python/triton/runtime/jit.py:136-154]().

The primary goal is to enable higher productivity than CUDA while maintaining performance and flexibility compared to other DSLs [README.md:23-29]().

**Key Design Principle**: Users write kernels at the tensor-block level (e.g., processing blocks defined by `tl.arange`), and the compiler handles mapping to GPU hardware threads, memory hierarchies, and specialized instructions [python/triton/language/core.py:98-114]().

**Sources:** [README.md:23-29](), [python/triton/language/core.py:122-136](), [python/triton/runtime/jit.py:136-154]()

---

## High-Level Architecture

### System Layers

```mermaid
graph TB
    subgraph "UserSpace"
        A["@triton.jit decorated kernel"]
    end
    
    subgraph "FrontendLayer"
        B1["triton.language API"]
        B2["JITFunction"]
        B3["CodeGenerator"]
    end
    
    subgraph "IRLayers"
        C1["Triton IR (TTIR)"]
        C2["TritonGPU IR (TTGIR)"]
        C3["LLVM IR"]
    end
    
    subgraph "BackendLayer"
        D1["NVIDIA: PTX to cubin"]
        D2["AMD: AMDGCN to hsaco"]
    end
    
    subgraph "Execution"
        E["GPU Driver Launch"]
    end
    
    A --> B1
    A --> B2
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> D1
    C3 --> D2
    D1 --> E
    D2 --> E
```

**Triton Architecture: From Python to GPU Execution**

The architecture consists of five major layers:

| Layer | Key Components | Purpose |
|-------|---------------|---------|
| **User Space** | Python source with `@triton.jit` | Kernel definition [python/triton/runtime/jit.py:136-142]() |
| **Frontend** | `triton.language`, `JITFunction`, `CodeGenerator` | Parse, validate, generate IR [python/triton/compiler/code_generator.py:131-149]() |
| **IR Transformations** | TTIR → TTGIR → LLIR | Progressive lowering with optimizations [python/triton/compiler/compiler.py:78-82]() |
| **Backend** | PTX/AMDGCN generation, assembly | Hardware-specific code generation [python/triton/compiler/compiler.py:143-146]() |
| **Runtime** | Driver, cache system | Execution and management [python/triton/runtime/cache.py:18-19]() |

For comprehensive details on how these transformation stages operate, see [System Architecture and Compilation Flow](#1.1).

**Sources:** [python/triton/runtime/jit.py:136-154](), [python/triton/compiler/compiler.py:78-82](), [python/triton/compiler/code_generator.py:131-149]()

---

## Compilation Pipeline

### End-to-End Flow with Code Entities

```mermaid
graph LR
    A["Python AST"] --> B["CodeGenerator.visit"]
    B --> C["Triton IR"]
    C --> D["ASTSource.make_ir"]
    D --> E["TritonGPU IR"]
    E --> F["ConvertTritonGPUToLLVM"]
    F --> G["LLVM IR"]
    G --> H["PTX/AMDGCN Assembly"]
    H --> I["cubin/hsaco Binary"]
```

**Compilation Pipeline: IR Transformation Stages**

### Pipeline Stages

**1. Frontend Parsing** (`CodeGenerator`)
- Visits Python AST nodes using `ast.NodeVisitor` [python/triton/compiler/code_generator.py:1-7]().
- Builds MLIR operations via `ir.builder` [python/triton/compiler/code_generator.py:131-149]().
- Performs semantic analysis through `TritonSemantic` class [python/triton/language/semantic.py:26-34]().

**2. TTIR Generation** (`ASTSource.make_ir`)
- Converts Python AST to Triton dialect operations [python/triton/compiler/compiler.py:78-82]().
- Operations: `tt.load`, `tt.store`, `tt.dot`, `tt.reduce` [python/triton/language/__init__.py:31-126]().

**3. TTGIR Lowering**
- Adds layout encoding attributes to tensors.
- Converts `tt.*` ops to `ttg.*` ops.

**4. Optimization Passes**
- Layout propagation, memory optimization, pipelining.
- Backend-specific transformations configured in backend implementations.

**5. LLVM Lowering**
- Converts TTGIR to LLVM IR.
- Maps layouts to thread/warp operations.

**6. Binary Generation**
- NVIDIA: LLVM IR → PTX → `ptxas` → cubin [python/triton/compiler/compiler.py:143-146]().
- AMD: LLVM IR → AMDGCN → `llvm-mc` → hsaco [python/triton/compiler/compiler.py:143-146]().

For further details on the compilation flow, see [System Architecture and Compilation Flow](#1.1).

**Sources:** [python/triton/compiler/compiler.py:78-82](), [python/triton/compiler/code_generator.py:131-149](), [python/triton/language/semantic.py:26-34]()

---

## Key Components

### Core Classes and Modules

| Component | Location | Purpose |
|-----------|----------|---------|
| `JITFunction` | [python/triton/runtime/jit.py:108-113]() | Wraps kernel function, manages compilation and caching |
| `CodeGenerator` | [python/triton/compiler/code_generator.py:129-150]() | Converts Python AST to Triton MLIR |
| `TritonSemantic` | [python/triton/language/semantic.py:26-34]() | Type checking and semantic analysis |
| `ASTSource` | [python/triton/compiler/compiler.py:52-82]() | Container for Python source and metadata during compilation |
| `tensor` | [python/triton/language/core.py:50-91]() | Fundamental tensor type in language |

### Language API Surface

The `triton.language` module provides the user-facing API [python/triton/language/__init__.py:1-288]():

```python
# Core tensor operations (python/triton/language/core.py)
tl.load()      # Load from memory [python/triton/language/__init__.py:89]()
tl.store()     # Store to memory [python/triton/language/__init__.py:111]()
tl.dot()       # Matrix multiplication [python/triton/language/__init__.py:67]()
tl.reduce()    # Reduction operations [python/triton/language/__init__.py:104]()

# Programming model
tl.program_id()     # Get block ID [python/triton/language/__init__.py:102]()
tl.num_programs()   # Get grid size [python/triton/language/__init__.py:98]()
tl.arange()         # Create range tensor [python/triton/language/__init__.py:41]()
```

For information on directory organization and repository structure, see [Repository Structure](#1.2).

**Sources:** [python/triton/language/__init__.py:1-288](), [python/triton/language/core.py:122-136]()

---

## Programming Model

### Kernel Definition and Execution

**Kernel Structure:**
Kernels are defined using the `@triton.jit` decorator [python/triton/runtime/jit.py:108-113](). They operate on blocks of data using the `tl.tensor` type.

**Execution Model:**
- Kernels are launched with a grid specification (e.g., `(1, )`) [python/test/unit/language/test_core.py:160]().
- Each program instance processes a block of data.
- The `program_id` identifies which block this instance handles [python/triton/language/semantic.py:39-42]().
- Compilation happens on first invocation, results are cached in the cache manager [python/test/unit/runtime/test_cache.py:18-19]().

**Type System:**
- `tensor`: Block of values, shape known at compile time [python/triton/language/core.py:50-91]().
- `tl.constexpr`: Compile-time constant values used for shapes or specialized logic [python/triton/language/core.py:192-208]().
- `dtype`: Scalar types (int32, float16, etc.) [python/triton/language/semantic.py:124-153]().

**Sources:** [python/triton/runtime/jit.py:108-113](), [python/triton/language/semantic.py:39-42](), [python/test/unit/runtime/test_cache.py:18-19]()

---

## Build System Integration

### Dependencies and Configuration

**Core Dependencies:**
- **LLVM/MLIR**: Specific version tracked in `cmake/llvm-build-info.json` [.github/workflows/llvm-build.yml:62-65]().
- **Python**: 3.10-3.14 [README.md:39]().
- **CMake**: Build system orchestration [README.md:99-100]().

**Build Process:**
1. Clone LLVM at pinned commit [.github/workflows/llvm-build.yml:91-96]().
2. Build LLVM with required projects (MLIR, lld, clang) [.github/workflows/llvm-build.yml:148]().
3. Build Triton C++ libraries against LLVM [README.md:110-113]().

**Key Configuration Knobs:**
- `TRITON_BUILD_WITH_CLANG_LLD`: Use clang and lld for faster builds [README.md:119-121]().
- `TRITON_HOME`: Location for cache and downloads [README.md:124-127]().
- `MAX_JOBS`: Limit build concurrency to manage memory [README.md:129-132]().

For detailed layout of the repository and codebase directories, see [Repository Structure](#1.2).

**Sources:** [README.md:64-114](), [.github/workflows/llvm-build.yml:137-155]()

---

