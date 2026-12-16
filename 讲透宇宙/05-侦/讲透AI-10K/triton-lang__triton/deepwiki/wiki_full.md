# Page: Overview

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

# Page: System Architecture and Compilation Flow

# System Architecture and Compilation Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api/triton-semantics.rst](docs/python-api/triton-semantics.rst)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.h](include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.h)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.td](include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.td)
- [lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp)
- [lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp](lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/CMakeLists.txt](lib/Dialect/TritonNvidiaGPU/Transforms/CMakeLists.txt)
- [python/src/ir.cc](python/src/ir.cc)
- [python/src/llvm.cc](python/src/llvm.cc)
- [python/test/unit/language/test_compile_errors.py](python/test/unit/language/test_compile_errors.py)
- [python/test/unit/language/test_core.py](python/test/unit/language/test_core.py)
- [python/test/unit/language/test_frontend.py](python/test/unit/language/test_frontend.py)
- [python/test/unit/runtime/test_cache.py](python/test/unit/runtime/test_cache.py)
- [python/triton/compiler/code_generator.py](python/triton/compiler/code_generator.py)
- [python/triton/compiler/compiler.py](python/triton/compiler/compiler.py)
- [python/triton/language/__init__.py](python/triton/language/__init__.py)
- [python/triton/language/core.py](python/triton/language/core.py)
- [python/triton/language/semantic.py](python/triton/language/semantic.py)
- [python/triton/runtime/interpreter.py](python/triton/runtime/interpreter.py)
- [python/triton/runtime/jit.py](python/triton/runtime/jit.py)
- [third_party/nvidia/backend/compiler.py](third_party/nvidia/backend/compiler.py)
- [third_party/nvidia/triton_nvidia.cc](third_party/nvidia/triton_nvidia.cc)

</details>



## Purpose and Scope

This document describes the overall architecture of the Triton compiler and its compilation pipeline from Python source code to GPU binaries. It covers the major system components, IR transformation stages, and how they interact to produce optimized GPU kernels.

For details on specific topics:
- Python language features and JIT compilation: see [Python Frontend and Language](2)
- MLIR dialect definitions: see [MLIR Dialects and IR System](3)
- Optimization passes: see [Compiler Transformations and Optimization Passes](4)
- Backend-specific code generation: see [Backend Compilation and Code Generation](5)

**Sources:** [python/triton/compiler/compiler.py:1-50](), [python/triton/runtime/jit.py:1-50]()

---

## Overall System Architecture

The Triton compiler follows a multi-layered architecture that progressively transforms Python kernel code into hardware-specific GPU binaries. The `JITFunction` acts as the entry point, which leverages `ASTSource` to represent the kernel's metadata and source before invoking the backend-specific compiler.

**Compilation Flow Overview**

```mermaid
graph TB
    subgraph "Entry Point"
        JITFunction["JITFunction<br/>(triton.runtime.jit)"]
    end
    
    subgraph "Source Preparation"
        ASTSource["ASTSource<br/>(triton.compiler.compiler)"]
        IRSource["IRSource<br/>(triton.compiler.compiler)"]
    end
    
    subgraph "Code Generator"
        CodeGenerator["CodeGenerator<br/>(triton.compiler.code_generator)"]
        TritonSemantic["TritonSemantic<br/>(triton.language.semantic)"]
    end
    
    subgraph "MLIR Infrastructure"
        Context["MLIRContext<br/>(triton._C.libtriton.ir)"]
        Builder["ir.builder<br/>(python/src/ir.cc)"]
        PassManager["ir.pass_manager<br/>(python/src/passes.cc)"]
    end
    
    subgraph "IR Stages"
        TTIR["TTIR Module<br/>(tt.* operations)"]
        TTGIR["TTGIR Module<br/>(ttg.* operations)"]
        LLVMIR["LLVM IR Module<br/>(llvm.Module)"]
    end
    
    subgraph "Backend Selection"
        CUDABackend["CUDABackend<br/>(third_party/nvidia/backend/compiler.py)"]
        HIPBackend["HIPBackend<br/>(third_party/amd/backend/compiler.py)"]
    end
    
    subgraph "Binary Generation"
        PTX["PTX Assembly"]
        AMDGCN["AMDGCN Assembly"]
        Cubin["cubin Binary"]
        Hsaco["hsaco Binary"]
    end
    
    subgraph "Caching"
        CacheManager["get_cache_manager<br/>(triton.runtime.cache)"]
        CacheKey["get_cache_key<br/>(triton.runtime.cache)"]
    end
    
    JITFunction --> ASTSource
    JITFunction --> IRSource
    ASTSource --> CodeGenerator
    CodeGenerator --> TritonSemantic
    CodeGenerator --> Builder
    
    Context --> Builder
    Builder --> TTIR
    
    TTIR --> PassManager
    PassManager --> TTGIR
    TTGIR --> PassManager
    PassManager --> LLVMIR
    
    ASTSource --> CacheKey
    CacheKey --> CacheManager
    CacheManager -.cached binary.-> JITFunction
    
    LLVMIR --> CUDABackend
    LLVMIR --> HIPBackend
    
    CUDABackend --> PTX
    PTX --> Cubin
    
    HIPBackend --> AMDGCN
    AMDGCN --> Hsaco
    
    Cubin --> CacheManager
    Hsaco --> CacheManager
```

**Sources:** [python/triton/compiler/compiler.py:52-86](), [python/triton/runtime/jit.py:105-115](), [python/triton/compiler/code_generator.py:121-142]()

---

## Compilation Pipeline Stages

The compilation process orchestrated by the `compile()` function in `compiler.py` proceeds through distinct stages. Each backend implements the `BaseBackend` interface to handle target-specific IR generation.

**Stage Pipeline with Function Names**

```mermaid
graph LR
    subgraph "Stage 1: Source Preparation"
        A1["Python AST"]
        A2["ASTSource.hash()"]
        A3["get_cache_key()"]
    end
    
    subgraph "Stage 2: TTIR Generation"
        B1["CodeGenerator.visit()"]
        B2["ast_to_ttir()"]
        B3["passes.ttir.add_combine"]
    end
    
    subgraph "Stage 3: TTGIR Generation"
        C1["make_ttgir()"]
        C2["passes.ttir.add_convert_to_ttgpuir"]
        C3["passes.ttgpuir.add_coalesce"]
    end
    
    subgraph "Stage 4: LLIR Generation"
        D1["make_llir()"]
        D2["passes.convert.add_scf_to_cf"]
        D3["llvm.optimize_module()"]
    end
    
    subgraph "Stage 5: Assembly"
        E1["make_ptx() / make_amdgcn()"]
        E2["llvm.translate_to_asm()"]
    end
    
    subgraph "Stage 6: Binary"
        F1["ptxas / llvm-mc"]
        F2["cubin / hsaco"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> D1
    D1 --> D2
    D2 --> D3
    D3 --> E1
    E1 --> E2
    E2 --> F1
    F1 --> F2
```

**Key Compilation Functions:**

| Stage | Primary Function | Module | Description |
|-------|-----------------|--------|-------------|
| Source → TTIR | `ast_to_ttir()` | `code_generator.py` | Converts Python AST to Triton MLIR (TTIR) |
| TTIR → TTGIR | `make_ttgir()` | `BaseBackend` subclasses | Applies GPU-specific transformations and layout assignment |
| TTGIR → LLIR | `make_llir()` | `BaseBackend` subclasses | Lowers to LLVM IR with target-specific dialects |
| LLIR → ASM | `make_ptx()` / `make_amdgcn()` | `CUDABackend` / `HIPBackend` | Translates LLVM IR to target-specific assembly |
| ASM → Binary | `ptxas` / `llvm-mc` | External / Subprocess | Assembles assembly to final executable binaries |

**Sources:** [python/triton/compiler/compiler.py:78-81](), [third_party/nvidia/backend/compiler.py:164-200](), [python/triton/compiler/code_generator.py:103-116]()

---

## IR Transformation Details

Triton utilizes MLIR dialects to represent code at varying levels of abstraction.

### TTIR: Triton IR Stage
Hardware-agnostic tensor operations. Generated by the `CodeGenerator` class using `TritonSemantic` to map Python calls to IR.
- **Key operations**: `tt.load`, `tt.store`, `tt.dot`, `tt.reduce`. [python/triton/language/semantic.py:39-48]()
- **Functionality**: Handles SSA construction, local variable scoping, and constant folding. [python/triton/compiler/code_generator.py:129-149]()

**Sources:** [python/triton/compiler/code_generator.py:144-194](), [python/triton/language/semantic.py:39-48]()

### TTGIR: TritonGPU IR Stage
Introduces the concept of layouts and GPU-specific memory hierarchy.
- **Layouts**: Tensors are annotated with attributes like `BlockedEncodingAttr` or `MmaEncodingAttr`.
- **Shared Memory**: Managed through `ttg.local_alloc` and `ttg.local_load`.
- **Passes**: Includes `coalesce` to optimize global memory access and `accelerate_matmul` to target hardware tensor cores. [python/src/ir.cc:187-200]()

**Sources:** [python/src/ir.cc:187-200](), [third_party/nvidia/backend/compiler.py:109-135]()

### LLIR: LLVM IR Stage
The final IR stage before machine code generation.
- **Dialects**: Uses `nvvm` for NVIDIA-specific intrinsics and `rocdl` for AMD. [python/src/llvm.cc:1-50]()
- **Lowering**: Structured control flow (`scf`) is lowered to standard control flow (`cf`) before translation. [python/src/llvm.cc:15-16]()

**Sources:** [python/src/llvm.cc:1-50](), [third_party/nvidia/backend/compiler.py:84-94]()

---

## Backend Architecture

The compiler supports a plugin architecture where backends are registered to handle specific `GPUTarget` types.

**Backend Class Hierarchy**

```mermaid
graph TB
    BaseBackend["BaseBackend<br/>(triton.backends.compiler)"]
    
    CUDABackend["CUDABackend<br/>(third_party.nvidia.backend.compiler)"]
    HIPBackend["HIPBackend<br/>(third_party.amd.backend.compiler)"]
    
    BaseBackend --> CUDABackend
    BaseBackend --> HIPBackend
    
    subgraph "NVIDIA Specific"
        CUDAOptions["CUDAOptions<br/>(third_party.nvidia.backend.compiler)"]
        get_ptxas["get_ptxas()"]
        ptx_version["ptx_get_version()"]
    end
    
    CUDABackend --> CUDAOptions
    CUDABackend --> get_ptxas
    CUDABackend --> ptx_version
```

### NVIDIA Backend (CUDA)
The `CUDABackend` handles compilation for NVIDIA GPUs. It manages `CUDAOptions` such as `num_warps`, `num_stages`, and `ptx_version`. [third_party/nvidia/backend/compiler.py:109-135]() It invokes `ptxas` to generate `cubin` binaries. [third_party/nvidia/backend/compiler.py:38-48]()

### AMD Backend (HIP)
The `HIPBackend` handles compilation for AMD GPUs. It manages `HIPOptions` including `arch` (e.g., `gfx942`, `gfx1250`) and architecture-specific flags like `use_async_copy`. It supports features like `block_pingpong` and `in_thread_transpose` for specific GFX versions.

**Sources:** [third_party/nvidia/backend/compiler.py:109-164]()

---

## Entry Points and Orchestration

The `JITFunction` decorator wraps Python functions, providing the execution logic that orchestrates the transition from Python to compiled kernel launch.

**JIT Compilation Entry Flow**

```mermaid
graph TB
    subgraph "User Code"
        launch["kernel[grid](*args)"]
    end
    
    subgraph "JITFunction (triton.runtime.jit)"
        run["JITFunction.run()"]
        cache_key["JITFunction.cache_key"]
    end
    
    subgraph "Compilation (triton.compiler.compiler)"
        compile["compile()"]
        ASTSource["ASTSource.make_ir()"]
    end
    
    subgraph "Driver (triton.runtime.driver)"
        active["driver.active"]
        launch_kernel["launch_kernel()"]
    end
    
    launch --> run
    run --> cache_key
    cache_key --> compile
    compile --> ASTSource
    ASTSource --> active
    active --> launch_kernel
```

**Sources:** [python/triton/runtime/jit.py:13-22](), [python/triton/compiler/compiler.py:52-81]()

---

## Caching and Dependency Tracking

Triton employs a robust caching mechanism to avoid re-compiling kernels. The cache key is a SHA-256 hash derived from the kernel source, constants, and transitively called functions. [python/triton/runtime/jit.py:54-55]()

### Dependency Tracking
The `DependenciesFinder` class (an `ast.NodeVisitor`) traverses the kernel's AST to identify:
1.  **Global Variables**: Captured in `used_global_vals`. [python/triton/runtime/jit.py:90-91]()
2.  **Called JIT Functions**: Their cache keys are incorporated into the parent's hash. [python/triton/runtime/jit.py:99-113]()
3.  **Builtins**: Verified against `supported_python_builtins`. [python/triton/runtime/jit.py:61-72]()

**Sources:** [python/triton/runtime/jit.py:39-93](), [python/triton/runtime/jit.py:156-178]()

### Cache Management
The `FileCacheManager` and `RemoteCacheManager` handle the persistence of compiled artifacts (e.g., `.cubin`, `.hsaco`, `.json` metadata). [python/test/unit/runtime/test_cache.py:18-19]()

**Sources:** [python/test/unit/runtime/test_cache.py:17-36](), [python/triton/compiler/compiler.py:10-13]()

---

## Debugging and Instrumentation

The compiler provides specialized modes for debugging and profiling:
- **Interpreter Mode**: Executes kernels on CPU using NumPy via the `TritonSemantic` implementation in `interpreter.py`. [python/triton/runtime/interpreter.py:15-20]()
- **Diagnostics**: The `TritonSourceMgrDiagnosticHandler` in `ir.cc` maps MLIR errors back to Python source lines. [python/src/ir.cc:80-107]()
- **Sanitizers**: Hardware-specific sanitizers like `GSan` (Global Memory Sanitizer) or `FpSan` (Floating Point Sanitizer) can be enabled via `instrumentation_mode`. [third_party/nvidia/backend/compiler.py:144-150]()

**Sources:** [python/triton/runtime/interpreter.py:15-20](), [python/src/ir.cc:74-104](), [third_party/nvidia/backend/compiler.py:135-148]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [bin/CMakeLists.txt](bin/CMakeLists.txt)
- [cmake/nvidia-toolchain-version.json](cmake/nvidia-toolchain-version.json)
- [docs/getting-started/tutorials/parallel_reduction.png](docs/getting-started/tutorials/parallel_reduction.png)
- [python/build_helpers.py](python/build_helpers.py)
- [python/src/main.cc](python/src/main.cc)
- [python/test/unit/runtime/test_build.py](python/test/unit/runtime/test_build.py)
- [python/test/unit/runtime/test_compilation_listener.py](python/test/unit/runtime/test_compilation_listener.py)
- [python/triton/backends/__init__.py](python/triton/backends/__init__.py)
- [python/triton/knobs.py](python/triton/knobs.py)
- [python/tutorials/01-vector-add.py](python/tutorials/01-vector-add.py)
- [python/tutorials/02-fused-softmax.py](python/tutorials/02-fused-softmax.py)
- [python/tutorials/03-matrix-multiplication.py](python/tutorials/03-matrix-multiplication.py)
- [python/tutorials/04-low-memory-dropout.py](python/tutorials/04-low-memory-dropout.py)
- [python/tutorials/05-layer-norm.py](python/tutorials/05-layer-norm.py)
- [python/tutorials/06-fused-attention.py](python/tutorials/06-fused-attention.py)
- [setup.py](setup.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/TritonGPU/pipeline-loop-nest.mlir](test/TritonGPU/pipeline-loop-nest.mlir)
- [test/lib/CMakeLists.txt](test/lib/CMakeLists.txt)
- [test/lib/Dialect/CMakeLists.txt](test/lib/Dialect/CMakeLists.txt)
- [test/lit.site.cfg.py.in](test/lit.site.cfg.py.in)
- [third_party/proton/proton/__init__.py](third_party/proton/proton/__init__.py)

</details>



This page explains the organization of the Triton repository, documenting the purpose of major directories and how the codebase is structured between Python and C++ components, backends, build systems, and testing infrastructure.

For information about the compilation pipeline and IR transformations, see [System Architecture and Compilation Flow](#1.1). For details about specific subsystems like the Python frontend or MLIR dialects, see sections [Python Frontend and Language](#2) and [MLIR Dialects and IR System](#3) respectively.

---

## Overview

The Triton repository follows a layered architecture where Python frontend code, C++ compiler infrastructure, MLIR dialects, backend-specific implementations, and build/test systems are organized into distinct directory hierarchies. The structure separates:

- **Python package code** in `python/` (user-facing API, JIT compilation, language definitions)
- **C++ compiler infrastructure** in `lib/` and `include/` (MLIR dialects, optimization passes, lowering)
- **Backend implementations** in `third_party/` (NVIDIA, AMD, and plugin backends)
- **Build configuration** in root `CMakeLists.txt` and `cmake/` (LLVM integration, toolchain versions)
- **Testing and CI/CD** in `test/`, `python/test/`, and `.github/workflows/`

Sources: [CMakeLists.txt:1-29](), [bin/CMakeLists.txt:1-91]()

---

## Top-Level Directory Structure

```mermaid
graph TB
    subgraph "Repository_Root"
        ["python/"] -- "Python package source" --> A[Python_Core]
        ["lib/"] -- "C++ implementation" --> B[Compiler_Lib]
        ["include/"] -- "C++ headers" --> C[Headers]
        ["third_party/"] -- "Backends & dependencies" --> D[External_Backends]
        ["cmake/"] -- "Build system modules" --> E[Build_Config]
        ["test/"] -- "MLIR lit tests" --> F[IR_Tests]
        ["bin/"] -- "Compiler binaries" --> H[Compiler_Tools]
        ["docs/"] -- "Documentation" --> I[Sphinx_Docs]
        [".github/"] -- "CI/CD workflows" --> K[Workflows]
        ["CMakeLists.txt"] -- "Root build config" --> L[Root_CMake]
    end
    
    L --> A
    L --> B
    L --> C
    L --> D
    L --> E
    L --> H
```

**Directory Purpose Table**

| Directory | Purpose | Key Contents |
|-----------|---------|--------------|
| `python/` | Python package with frontend, language API, JIT compilation | `triton/language/`, `triton/compiler/`, `triton/runtime/` |
| `lib/` | C++ implementation of dialects, passes, and lowering | `Dialect/`, `Conversion/`, `Analysis/` |
| `include/` | C++ header files and MLIR tablegen definitions | `triton/Dialect/`, TableGen `.td` files |
| `third_party/` | Backend implementations and external dependencies | `nvidia/`, `amd/`, `proton/`, `f2reduce/` |
| `cmake/` | CMake modules and build configuration | `llvm-info.json`, `nvidia-toolchain-version.json` [cmake/nvidia-toolchain-version.json:1-10]() |
| `bin/` | C++ source for compiler binaries like `triton-opt` | `triton-opt.cpp`, `triton-reduce.cpp` [bin/CMakeLists.txt:3-23]() |
| `test/` | MLIR lit tests for passes and transformations | `.mlir` test files organized by pass |
| `docs/` | Sphinx documentation | API reference, tutorials, guides |
| `.github/` | CI/CD pipeline definitions | GitHub workflow files |

Sources: [CMakeLists.txt:1-29](), [bin/CMakeLists.txt:1-91](), [cmake/nvidia-toolchain-version.json:1-10]()

---

## Python Package Organization

The `python/` directory contains the user-facing Python package and frontend compilation pipeline.

```mermaid
graph TB
    subgraph "python_Package"
        A["triton/"]
        B["setup.py"]
        C["build_helpers.py"]
        
        A --> D["language/"]
        A --> E["compiler/"]
        A --> F["runtime/"]
        A --> G["backends/"]
        
        D --> D1["core.py"]
        D --> D2["semantic.py"]
        
        E --> E1["compiler.py"]
        E --> E2["code_generator.py"]
        
        F --> F1["jit.py"]
        F --> F2["cache.py"]
        
        G --> G1["compiler.py"]
        G --> G2["driver.py"]
    end
    
    subgraph "Build_Output"
        I["triton/_C/libtriton.so"]
        J["triton/backends/nvidia/"]
        K["triton/backends/amd/"]
    end
    
    A --> I
    G --> J
    G --> K
```

**Key Python Modules**

| Module | Purpose | Key Classes/Functions |
|--------|---------|----------------------|
| `triton/language/core.py` | Core language primitives | `tensor`, `load`, `store`, `dot` |
| `triton/compiler/compiler.py` | JIT compilation orchestration | `ASTSource`, `compile` |
| `triton/compiler/code_generator.py` | Python AST to MLIR translation | `CodeGenerator` class |
| `triton/runtime/jit.py` | Decorator implementation | `@triton.jit`, `JITFunction` |
| `triton/runtime/cache.py` | Kernel caching system | `CacheManager` |

The Python package is built using `setup.py` [setup.py:13-20](), with backend compilation helpers handled via `python/build_helpers.py` [python/build_helpers.py:1-24]().

Sources: [setup.py:13-20](), [python/build_helpers.py:1-24]()

---

## Backend Plugin Architecture

Backend implementations are located in `third_party/` as semi-independent modules that register themselves with the core compiler via `setup.py` and the `BackendInstaller` class [setup.py:57-127]().

```mermaid
graph TB
    subgraph "Backend_Registry"
        A["BackendInstaller::prepare"]
        B["BackendInstaller::copy"]
        C["BackendInstaller::copy_externals"]
    end

    subgraph "In-Tree_Backends"
        D["third_party/nvidia/"]
        E["third_party/amd/"]
    end

    subgraph "External_Plugins"
        F["TRITON_PLUGIN_DIRS"]
    end

    A --> B
    A --> C
    B --> D
    B --> E
    C --> F
```

**Backend Structure**

Each backend follows a standard directory layout as defined in `BackendInstaller`:
- `backend/`: Contains `compiler.py` and `driver.py` [setup.py:100-101]().
- `language/`: Optional backend-specific language extensions [setup.py:92-94]().
- `tools/`: Optional backend-specific tools [setup.py:96-98]().

**Backend Registration**

Backends are registered during build by setting `TRITON_CODEGEN_BACKENDS` or `TRITON_PLUGIN_DIRS` [setup.py:118]().
1. `BackendInstaller.copy` initializes submodules for in-tree backends in `third_party/` [setup.py:73-86]().
2. `BackendInstaller.copy_externals` searches `TRITON_PLUGIN_DIRS` for `backend/name.conf` to identify external plugins [setup.py:117-126]().
3. All identified backends are installed into `python/triton/backends/{name}` [setup.py:103]().

Sources: [setup.py:57-127]()

---

## Build System Structure

The build system uses CMake to orchestrate compilation of C++ components, LLVM/MLIR integration, and Python extension module creation.

```mermaid
graph TB
    subgraph "Build_Process"
        A["setup.py"] -- "invokes" --> B["build_helpers.py"]
        B -- "generates" --> C["triton-third-party-vars.cmake"]
        A -- "runs" --> D["CMake"]
        D -- "uses" --> E["cmake/nvidia-toolchain-version.json"]
    end
```

**Key Build System Components**

| Component | Purpose |
|-----------|---------|
| `CMakeLists.txt` | Root build configuration, handles LLVM linking and backend registration [CMakeLists.txt:1-136](). |
| `cmake/nvidia-toolchain-version.json` | Pinned versions for NVIDIA toolchain components like `ptxas` [cmake/nvidia-toolchain-version.json:1-10](). |
| `python/build_helpers.py` | Utility for downloading dependencies and generating CMake variables [python/build_helpers.py:1-40](). |
| `Makefile` | Developer helper for common tasks like `dev-install` and `test` [Makefile:1-87](). |

**LLVM Integration**

Triton depends on a specific LLVM/MLIR version. The build system resolves toolchain paths and external dependencies using `python/build_helpers.py` [python/build_helpers.py:1-40]() and configures target build options via root `CMakeLists.txt` [CMakeLists.txt:1-136]().

Sources: [CMakeLists.txt:1-136](), [python/build_helpers.py:1-40](), [Makefile:1-87](), [cmake/nvidia-toolchain-version.json:1-10]()

---

## Tutorials and Examples Directory Structure

The repository includes extensive usage guides, tutorials, and test vectors under `python/tutorials/` and related directories.

```mermaid
graph TB
    subgraph "tutorials_Directory"
        A["python/tutorials/"]
        A --> T1["01-vector-add.py"]
        A --> T2["02-fused-softmax.py"]
        A --> T3["03-matrix-multiplication.py"]
        A --> T4["05-layer-norm.py"]
        A --> T5["06-fused-attention.py"]
    end
```

**Key Tutorial Examples**

| File | Focus / Concept |
|------|-----------------|
| `python/tutorials/01-vector-add.py` | Basic SPMD programming model, `@triton.jit`, masking, and `perf_report` benchmarks [python/tutorials/01-vector-add.py:1-135](). |
| `python/tutorials/02-fused-softmax.py` | Row-wise reductions, SRAM allocation, and software pipelining [python/tutorials/02-fused-softmax.py:1-160](). |
| `python/tutorials/03-matrix-multiplication.py` | Block-level matmul, multi-dimensional pointer arithmetic, and L2 cache grouping [python/tutorials/03-matrix-multiplication.py:1-170](). |
| `python/tutorials/05-layer-norm.py` | Backward pass implementation and parallel reduction strategies [python/tutorials/05-layer-norm.py:1-158](). |
| `python/tutorials/06-fused-attention.py` | FlashAttention v2 algorithm, Hopper TMA descriptors, and warp specialization [python/tutorials/06-fused-attention.py:1-196](). |

Sources: [python/tutorials/01-vector-add.py:1-135](), [python/tutorials/02-fused-softmax.py:1-160](), [python/tutorials/03-matrix-multiplication.py:1-170](), [python/tutorials/05-layer-norm.py:1-158](), [python/tutorials/06-fused-attention.py:1-196]()

---

# Page: Python Frontend and Language

# Python Frontend and Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api/triton-semantics.rst](docs/python-api/triton-semantics.rst)
- [lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp)
- [lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp](lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp)
- [python/src/ir.cc](python/src/ir.cc)
- [python/test/unit/language/test_compile_errors.py](python/test/unit/language/test_compile_errors.py)
- [python/test/unit/language/test_core.py](python/test/unit/language/test_core.py)
- [python/test/unit/language/test_frontend.py](python/test/unit/language/test_frontend.py)
- [python/test/unit/runtime/test_cache.py](python/test/unit/runtime/test_cache.py)
- [python/triton/compiler/code_generator.py](python/triton/compiler/code_generator.py)
- [python/triton/compiler/compiler.py](python/triton/compiler/compiler.py)
- [python/triton/language/__init__.py](python/triton/language/__init__.py)
- [python/triton/language/core.py](python/triton/language/core.py)
- [python/triton/language/semantic.py](python/triton/language/semantic.py)
- [python/triton/runtime/interpreter.py](python/triton/runtime/interpreter.py)
- [python/triton/runtime/jit.py](python/triton/runtime/jit.py)

</details>



The Python Frontend and Language layer provides the user-facing interface for writing Triton GPU kernels. This includes the `triton.language` Domain-Specific Language (DSL), the `@triton.jit` decorator for Just-In-Time compilation, semantic analysis, and the code generator that transforms Python AST into Triton MLIR. As a parent page, this section offers a high-level overview of these components. For comprehensive technical details, consult the respective child pages linked throughout.

For details on the MLIR-based intermediate representations produced by this frontend, see [MLIR Dialects and IR System](#3). For backend code generation targeting specific GPUs, see [Backend Compilation and Code Generation](#5).

## Architecture Overview

The Python frontend serves as the entry point for Triton users, transforming Python code decorated with `@triton.jit` into Triton IR (TTIR). The frontend consists of interacting components handling parsing, semantic analysis, type checking, specialization, and IR generation.

```mermaid
graph TB
    subgraph "UserCodeLayer"
        A["PythonKernelFunction"] --> B["JITFunction"]
        C["triton.language"] --> B
    end
    
    subgraph "JITCompilationLayer"
        B --> D["DependenciesFinder"]
        B --> E["KernelParam"]
        D --> F["cache_key"]
        E --> G["native_specialize_impl"]
    end
    
    subgraph "CodeGenerationLayer"
        F --> H["ASTSource"]
        G --> H
        H --> I["CodeGenerator"]
        I --> J["TritonSemantic"]
        I --> K["ir.builder"]
    end
    
    style B fill:#ffe1e1
    style I fill:#fff4e1
    style J fill:#e1f5ff
    style K fill:#e1ffe1
```

**Diagram: Frontend Component Architecture**

The diagram illustrates how user code flows through the frontend layers. The `JITFunction` (`[python/triton/runtime/jit.py:455-570]()`) wraps the user's kernel, computes cache keys via `DependenciesFinder` (`[python/triton/runtime/jit.py:39-49]()`), performs type specialization, and invokes the `CodeGenerator` (`[python/triton/compiler/code_generator.py:129-131]()`) alongside `TritonSemantic` (`[python/triton/language/semantic.py:26-34]()`) to emit TTIR via `ir.builder`.

Sources: [python/triton/runtime/jit.py:39-570](), [python/triton/compiler/code_generator.py:129-131](), [python/triton/language/semantic.py:26-34]()

---

## 2.1. Triton Language Core (`triton.language`)

The `triton.language` module (aliased as `tl`) provides the domain-specific language for writing GPU kernels. It defines tensor types, pointer types, blocks, compile-time constants (`constexpr`), core memory operations (`load`, `store`), math functions, and programming model primitives like `program_id` and `num_programs`.

Functions in `triton.language` are marked with the `@builtin` decorator (`[python/triton/language/core.py:35-48]()`), which ensures the active `_semantic` builder context is correctly passed during JIT execution.

For detailed information on tensor shapes, layouts, standard library routines, and random number generation, see [Triton Language Core (triton.language)](#2.1).

Sources: [python/triton/language/core.py:35-154](), [python/triton/language/__init__.py:1-292]()

---

## 2.2. JIT Compilation and Caching

The `@triton.jit` decorator transforms standard Python functions into `JITFunction` instances (`[python/triton/runtime/jit.py]()`). When a kernel is invoked, the JIT engine performs dependency tracking via `DependenciesFinder` (`[python/triton/runtime/jit.py:39-49]()`), generates unique cache keys incorporating global variables and source changes, handles argument specialization, and manages compiled binary caching.

For details on cache key generation, autotuning, and JIT invocation mechanics, see [JIT Compilation and Caching](#2.2).

Sources: [python/triton/runtime/jit.py:39-266]()

---

## 2.3. Semantic Analysis and Type System

Semantic analysis is governed by the `TritonSemantic` class (`[python/triton/language/semantic.py:26-34]()`). It validates operations, implements implicit type casting rules (`integer_promote_impl`, `[python/triton/language/semantic.py:56-70]()`), and determines computation types for mixed-precision expressions (`computation_type_impl`, `[python/triton/language/semantic.py:71-115]()`).

For complete details on type promotion tables, error handling, and semantic validation rules, see [Semantic Analysis and Type System](#2.3).

Sources: [python/triton/language/semantic.py:26-125]()

---

## 2.4. Code Generator (AST to MLIR)

The `CodeGenerator` class (`[python/triton/compiler/code_generator.py]()`) parses Python AST nodes and lowers them into Triton MLIR (TTIR). It manages local and global scopes (`lscope`, `gscope`), constructs Static Single Assignment (SSA) form for control flow structures such as `if` statements and `for` loops via `enter_sub_region` (`[python/triton/compiler/code_generator.py:129-149]()`), and handles function inlining.

For in-depth coverage of AST transformation passes, value mapping, and control flow lowering, see [Code Generator (AST to MLIR)](#2.4).

Sources: [python/triton/compiler/code_generator.py:1-205]()

---

## 2.5. Interpreter Mode

Triton includes a CPU interpreter mode (`[python/triton/runtime/interpreter.py]()`) that executes kernels using NumPy backend operations. This mode is invaluable for debugging kernel logic, inspecting intermediate tensor values, and validating code correctness without requiring physical GPU hardware. It wraps arrays using `TensorHandle` (`[python/triton/runtime/interpreter.py:28-39]()`).

For usage guidelines, limitations, and debugging workflows, see [Interpreter Mode](#2.5).

Sources: [python/triton/runtime/interpreter.py:1-117]()

---

## 2.6. Gluon Experimental Frontend

The experimental Gluon frontend provides hardware-aware types, explicit memory descriptors, and support for advanced architectural features such as Hopper TMA and Blackwell TMEM.

For detailed documentation on Gluon types, memory descriptors, and architecture-specific operations (Hopper, Blackwell, CDNA, RDNA), see [Gluon Experimental Frontend](#2.6).

Sources: [python/test/unit/language/test_frontend.py:1-18](), [python/compiler/compiler.py:93]()

---

## 2.7. triton_kernels Reference Library

The `triton_kernels` library offers production-ready implementations of common primitives including matrix multiplication, reductions, top-k selection, distributed operations, and MXFP numerics support alongside specialize and roofline utilities.

For full API references and usage examples, see [triton_kernels Reference Library](#2.7).

Sources: [python/triton/language/__init__.py:6-30]()

---

# Page: Triton Language Core (triton.language)

# Triton Language Core (triton.language)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/llvm-info.json](cmake/llvm-info.json)
- [docs/python-api/triton-semantics.rst](docs/python-api/triton-semantics.rst)
- [lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp)
- [lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp](lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp)
- [python/src/ir.cc](python/src/ir.cc)
- [python/test/unit/language/test_compile_errors.py](python/test/unit/language/test_compile_errors.py)
- [python/test/unit/language/test_compile_only.py](python/test/unit/language/test_compile_only.py)
- [python/test/unit/language/test_core.py](python/test/unit/language/test_core.py)
- [python/test/unit/language/test_frontend.py](python/test/unit/language/test_frontend.py)
- [python/test/unit/language/test_random.py](python/test/unit/language/test_random.py)
- [python/test/unit/language/test_standard.py](python/test/unit/language/test_standard.py)
- [python/test/unit/runtime/test_cache.py](python/test/unit/runtime/test_cache.py)
- [python/triton/compiler/code_generator.py](python/triton/compiler/code_generator.py)
- [python/triton/compiler/compiler.py](python/triton/compiler/compiler.py)
- [python/triton/language/__init__.py](python/triton/language/__init__.py)
- [python/triton/language/core.py](python/triton/language/core.py)
- [python/triton/language/random.py](python/triton/language/random.py)
- [python/triton/language/semantic.py](python/triton/language/semantic.py)
- [python/triton/language/standard.py](python/triton/language/standard.py)
- [python/triton/runtime/interpreter.py](python/triton/runtime/interpreter.py)
- [python/triton/runtime/jit.py](python/triton/runtime/jit.py)
- [test/LLVMIR/convert-to-llvmir-with-dbg-info.mlir](test/LLVMIR/convert-to-llvmir-with-dbg-info.mlir)
- [third_party/amd/python/test/attn_fwd.ttir](third_party/amd/python/test/attn_fwd.ttir)

</details>



## Purpose and Scope

The `triton.language` module (abbreviated as `tl`) provides the Python API for writing GPU kernels in Triton. It defines the core data types, operations, and programming model primitives that kernel authors use to express parallel computations. This module serves as the user-facing interface for Triton's domain-specific language (DSL).

This page documents the type system, tensor operations, math/standard library operations, random number generation, and programming model. For information about:
- JIT compilation and caching mechanisms, see [JIT Compilation and Caching](2.2)
- Semantic analysis and type checking implementation, see [Semantic Analysis and Type System](2.3)
- Code generation from Python AST to MLIR, see [Code Generator (AST to MLIR)](2.4)
- The experimental Gluon frontend, see [Gluon Experimental Frontend](2.6)

Sources: [python/triton/language/core.py:1-100](), [python/triton/language/__init__.py:1-126]()

---

## Type System Overview

The Triton language type system consists of scalar types (`dtype`), pointer types (`pointer_type`), block types (`block_type`), tuple types (`tuple_type`), and compile-time constants (`constexpr`). All types inherit from the `base_type` abstract class [python/triton/language/core.py:170-191]().

### Type Hierarchy

```mermaid
graph TB
    base_type["base_type"]
    dtype["dtype"]
    pointer_type["pointer_type"]
    block_type["block_type"]
    tuple_type["tuple_type"]
    constexpr_type["constexpr_type"]
    
    base_type --> dtype
    base_type --> pointer_type
    base_type --> block_type
    base_type --> tuple_type
    base_type --> constexpr_type
    
    dtype --> sint["Signed Integers: int8, int16, int32, int64"]
    dtype --> uint["Unsigned Integers: int1, uint8, uint16, uint32, uint64"]
    dtype --> fp["Floating Point: fp8, fp16, bf16, fp32, fp64"]
```

Sources: [python/triton/language/core.py:170-208](), [python/triton/language/core.py:383-752]()

### Scalar Types (dtype)

The `dtype` class represents scalar data types. Each dtype has properties including bit width, signedness (for integers), and mantissa/exponent width (for floating point) [python/triton/language/core.py:383-450]().

**Key dtype instances**:
- **Integers**: `int1`, `int8`, `int16`, `int32`, `int64`, `uint8`, `uint16`, `uint32`, `uint64` [python/triton/language/core.py:512-536]()
- **Floating point**: `float16`, `bfloat16`, `float32`, `float64` [python/triton/language/core.py:538-548]()
- **FP8 types**: `float8e5`, `float8e5b16`, `float8e4nv`, `float8e4b8`, `float8e4b15` [python/triton/language/core.py:550-575]()

**Type Checking Methods**:
Methods like `is_int()`, `is_floating()`, and `is_ptr()` are used during semantic analysis to validate operations [python/triton/language/core.py:465-500]().

Sources: [python/triton/language/core.py:383-658]()

### Pointer Types (pointer_type)

The `pointer_type` represents addresses in memory. Pointers have an element type and a `const` qualifier.

```python
class pointer_type(dtype):
    def __init__(self, element_ty: dtype, address_space: int = 1, const: bool = False)
```

The `const` class [python/triton/language/core.py:144-152]() is used to mark pointers to constant data; the `store` function cannot be called with a pointer to `const`.

Sources: [python/triton/language/core.py:660-699]()

### Block Types (block_type)

The `block_type` represents N-dimensional arrays (tensors) with a fixed element type and shape.

**Key attributes**:
- `element_ty`: Scalar type of each element.
- `shape`: Tuple of integers defining dimensions.
- `numel`: Total number of elements.

Triton enforces a maximum tensor size via `TRITON_MAX_TENSOR_NUMEL` [python/triton/language/core.py:17]().

Sources: [python/triton/language/core.py:700-752]()

### Compile-Time Constants (constexpr)

The `constexpr` class [python/triton/language/core.py:210-230]() wraps Python values known at compile time. These are used for grid dimensions, block sizes, and conditional compilation. In the code generator, values are unwrapped using `_unwrap_if_constexpr` [python/triton/compiler/code_generator.py:17]().

Sources: [python/triton/language/core.py:206-360](), [python/triton/compiler/code_generator.py:17-62]()

---

## The tensor Class

The `tensor` class [python/triton/language/core.py:851-889]() is the primary runtime value in Triton kernels. It wraps an MLIR `ir.value` (the `handle`) and a `block_type` or `dtype`.

### Operator Overloading

The `tensor` class defines magic methods for standard Python operators, which are routed to the semantic layer via the `@builtin` decorator [python/triton/language/core.py:34-48]().

- **Arithmetic**: `__add__`, `__sub__`, `__mul__`, `__truediv__`, `__floordiv__`, `__mod__` [python/triton/language/core.py:892-930]()
- **Bitwise**: `__and__`, `__or__`, `__xor__`, `__lshift__`, `__rshift__` [python/triton/language/core.py:945-965]()
- **Comparison**: `__lt__`, `__le__`, `__gt__`, `__ge__`, `__eq__`, `__ne__` [python/triton/language/core.py:970-1000]()

### Member Functions

Functions decorated with `@_tensor_member_fn` [python/triton/language/core.py:50-91]() can be called as `x.sqrt()` instead of `tl.sqrt(x)`. This is achieved by dynamically setting the attribute on the `tensor` class [python/triton/language/core.py:90]().

Sources: [python/triton/language/core.py:851-1040]()

---

## Core Operations

### Memory Operations

#### load and store
- `load(pointer, mask, other, ...)`: Loads a block of data. Supports cache modifiers (`"ca"`, `"cg"`) and eviction policies [python/triton/language/core.py:1645-1714]().
- `store(pointer, value, mask, ...)`: Stores a block of data to memory [python/triton/language/core.py:1717-1753]().

#### Block Pointers
Block pointers provide a structured way to access multi-dimensional arrays without manual offset arithmetic.
- `make_block_ptr`: Constructs a descriptor for a block of memory [python/triton/language/core.py:1802-1835]().
- `advance`: Moves the block pointer by specified offsets [python/triton/language/core.py:1838-1849]().

Sources: [python/triton/language/core.py:1645-1850]()

### Matrix Multiplication (dot)

The `dot` operation [python/triton/language/core.py:2127-2188]() performs matrix multiplication. It supports precision control via `input_precision` (e.g., `"tf32"`, `"ieee"`) and hardware-specific features like FP8 fast accumulation.

```python
@builtin
def dot(input, other, acc=None, input_precision=None, ...)
```

Sources: [python/triton/language/core.py:2127-2220]()

### Reductions and Scans

- `reduce`: General reduction along an axis using a `combine_fn` [python/triton/language/core.py:2223-2255]().
- `associative_scan`: Parallel prefix scan along an axis [python/triton/language/core.py:2285-2318]().

Standard library functions like `sum`, `max`, `min`, `argmax`, and `argmin` are implemented using these primitives in `standard.py` [python/triton/language/standard.py:177-244]().

Sources: [python/triton/language/core.py:2223-2318](), [python/triton/language/standard.py:143-244]()

---

## Math and Standard Library Operations

Triton provides a comprehensive set of mathematical and utility functions exposed under `tl.math` and `tl` standard library modules.

- **Math Functions**: Elementary functions like `exp`, `log`, `sin`, `cos`, `sqrt`, `fdiv`, `tanh` are supported on tensor blocks and mapped directly to device-level intrinsics or math library calls during lowering.
- **Standard Library Utilities**: High-level reductions and compound operations such as `softmax`, `sigmoid`, `cdiv` (ceiling division), `ravel`, `zeros`, and `zeros_like` are defined in `python/triton/language/standard.py` [python/triton/language/standard.py:32-167]() and `python/triton/language/math.py`.

Sources: [python/triton/language/standard.py:1-167]()

---

## Random Number Generation

The `triton.language.random` module provides pseudorandom number generation primitives for kernel execution.
- `rand`: Generates uniformly distributed random values in `[0, 1)` for a given tensor shape and seed/offset.
- `randn`: Generates normally distributed random values.

These generators use stateful hashing and counter-based RNG algorithms (such as Philox) implemented directly inside Triton IR to ensure thread-safe, parallel random number generation across warps and blocks.

Sources: [python/triton/language/random.py:1-50]()

---

## Programming Model and Semantic Layer

### Execution Model

Triton uses a Single Program Multiple Data (SPMD) model where multiple instances of the same kernel run in parallel.
- `program_id(axis)`: Returns the ID of the current program (CTA) in the grid [python/triton/language/semantic.py:39-42]().
- `num_programs(axis)`: Returns the total grid size along an axis [python/triton/language/semantic.py:44-47]().

### Semantic Layer (TritonSemantic)

The `TritonSemantic` class [python/triton/language/semantic.py:26-34]() bridges the Python DSL and the MLIR IR. It handles:
1. **Type Promotion**: Implemented in `computation_type_impl` [python/triton/language/semantic.py:68-111](), following PyTorch-like rules for scalars and C-style rules for integers.
2. **Implicit Casting**: Automatically converts Python scalars to Triton tensors via `to_tensor` [python/triton/language/semantic.py:113-122]().
3. **IR Construction**: Calls C++ IR builder methods (e.g., `builder.create_get_program_id`) [python/triton/language/semantic.py:42]().

#### Type Promotion Logic

```mermaid
graph TD
    binary_op_a_b["BinaryOp(a, b)"] --> is_scalar{"Is scalar?"}
    is_scalar -- Yes --> py_promo["Apply PyTorch-style promotion"]
    is_scalar -- No --> is_fp64{"Is FP64?"}
    is_fp64 -- Yes --> res_fp64["Result: FP64"]
    is_fp64 -- No --> is_fp32{"Is FP32?"}
    is_fp32 -- Yes --> res_fp32["Result: FP32"]
    is_fp32 -- No --> int_promo["Integer Promotion (C-style)"]
```

Sources: [python/triton/language/semantic.py:53-111]()

---

## Code Entity Mapping

The following diagram associates high-level language concepts with their implementation entities in the codebase.

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        T["Triton Tensor"]
        L["Load Operation"]
        P["Program Index"]
        C["Compile-time Constant"]
    end

    subgraph CodeEntitySpace
        tensor_class["tl.tensor<br/>(core.py:851)"]
        load_fn["tl.load<br/>(core.py:1645)"]
        program_id_fn["tl.program_id<br/>(semantic.py:39)"]
        constexpr_class["tl.constexpr<br/>(core.py:210)"]
        semantic_class["TritonSemantic<br/>(semantic.py:26)"]
    end

    T --- tensor_class
    L --- load_fn
    P --- program_id_fn
    C --- constexpr_class
    load_fn -. "calls" .-> semantic_class
```

Sources: [python/triton/language/core.py:210-1645](), [python/triton/language/semantic.py:26-39]()

### Semantic Dispatch Flow

This diagram shows how a call to a Triton builtin (like `tl.add`) is dispatched through the system.

```mermaid
graph TD
    user_kernel["UserKernel: tl.add(x, y)"]
    builtin_decorator["builtin_wrapper<br/>(core.py:34)"]
    dispatcher_fn["tl.add_impl<br/>(core.py:40)"]
    semantic_layer["TritonSemantic.add<br/>(semantic.py:26)"]
    builder_ir["ir.builder.create_add<br/>(ir.cc:1)"]

    user_kernel --> builtin_decorator
    builtin_decorator --> dispatcher_fn
    dispatcher_fn --> semantic_layer
    semantic_layer --> builder_ir
```

Sources: [python/triton/language/core.py:34-50](), [python/triton/language/semantic.py:26-33](), [python/src/ir.cc:1-100]()

---

# Page: JIT Compilation and Caching

# JIT Compilation and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/python-api/triton-semantics.rst](docs/python-api/triton-semantics.rst)
- [lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp)
- [lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp](lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp)
- [pyproject.toml](pyproject.toml)
- [python/requirements.txt](python/requirements.txt)
- [python/src/ir.cc](python/src/ir.cc)
- [python/test/unit/language/test_annotations.py](python/test/unit/language/test_annotations.py)
- [python/test/unit/language/test_compile_errors.py](python/test/unit/language/test_compile_errors.py)
- [python/test/unit/language/test_core.py](python/test/unit/language/test_core.py)
- [python/test/unit/language/test_frontend.py](python/test/unit/language/test_frontend.py)
- [python/test/unit/runtime/test_autotuner.py](python/test/unit/runtime/test_autotuner.py)
- [python/test/unit/runtime/test_cache.py](python/test/unit/runtime/test_cache.py)
- [python/triton/compiler/code_generator.py](python/triton/compiler/code_generator.py)
- [python/triton/compiler/compiler.py](python/triton/compiler/compiler.py)
- [python/triton/compiler/make_launcher.py](python/triton/compiler/make_launcher.py)
- [python/triton/language/__init__.py](python/triton/language/__init__.py)
- [python/triton/language/core.py](python/triton/language/core.py)
- [python/triton/language/semantic.py](python/triton/language/semantic.py)
- [python/triton/runtime/__init__.py](python/triton/runtime/__init__.py)
- [python/triton/runtime/autotuner.py](python/triton/runtime/autotuner.py)
- [python/triton/runtime/cache.py](python/triton/runtime/cache.py)
- [python/triton/runtime/errors.py](python/triton/runtime/errors.py)
- [python/triton/runtime/interpreter.py](python/triton/runtime/interpreter.py)
- [python/triton/runtime/jit.py](python/triton/runtime/jit.py)
- [python/triton/testing.py](python/triton/testing.py)
- [third_party/proton/tutorials/matmul.py](third_party/proton/tutorials/matmul.py)

</details>



This page explains the Just-In-Time (JIT) compilation architecture and caching mechanisms in Triton. It covers the `@triton.jit` decorator, the `JITFunction` and `JITCallable` classes, argument specialization, dependency tracking via AST traversal (`DependenciesFinder`), autotuning integration, and the file/remote caching infrastructure.

## Overview

Triton's JIT compilation pipeline transforms decorated Python functions into optimized, specialized GPU kernels. When a kernel is invoked via `kernel[grid](*args)`, the runtime checks whether a binary compiled with the exact same signature and captured dependencies already exists in the cache.

```mermaid
graph TB
    subcode ["Code Entity Space"]
    direction TB
    A["@triton.jit decorator<br/>python/triton/runtime/jit.py"] --> B["JITFunction class<br/>python/triton/runtime/jit.py"]
    B --> C["kernel.__getitem__()<br/>python/triton/runtime/jit.py"]
    C --> D["native_specialize_impl()<br/>python/triton/_C/libtriton"]
    D --> E["DependenciesFinder.ret<br/>python/triton/runtime/jit.py"]
    E --> F["get_cache_manager()<br/>python/triton/runtime/cache.py"]
    F -->|Cache Miss| G["ASTSource.make_ir()<br/>python/triton/compiler/compiler.py"]
    G --> H["CompiledKernel<br/>python/triton/compiler/compiler.py"]
    F -->|Cache Hit| H
    H --> I["launcher / driver.launch<br/>python/triton/runtime/driver.py"]
    end
```
**Diagram: High-level JIT compilation and caching flow bridging system concepts to code entities**

Sources: `[python/triton/runtime/jit.py:1-804]`, `[python/triton/compiler/compiler.py:1-120]`, `[python/triton/runtime/cache.py:1-50]`

---

## The `@triton.jit` Decorator

The `@triton.jit` decorator is the primary user-facing entry point for defining Triton kernels and device-callable helper functions.

```mermaid
graph LR
    subcode ["Code Entity Space"]
    direction LR
    A["def kernel(x, y)<br/>User Python Function"] --> B["triton.jit()<br/>python/triton/runtime/jit.py"]
    B --> C["JITFunction<br/>Wrapper Instance"]
    C --> D["do_not_specialize<br/>Arguments"]
    C --> E["do_not_specialize_on_alignment<br/>Arguments"]
    C --> F["noinline<br/>Flag"]
    end
```
**Diagram: Decorator transformation mapping**

The decorator accepts several configuration arguments to control compiler behavior:
- `do_not_specialize`: A list or iterable of argument names that should not be specialized based on their concrete values `[python/triton/runtime/jit.py:612-615]()`.
- `do_not_specialize_on_alignment`: Arguments whose pointer alignment properties should be ignored during specialization `[python/triton/runtime/jit.py:616-619]()`.
- `noinline`: A boolean flag preventing the compiler from inline-expanding the function when called from other JIT functions `[python/triton/runtime/jit.py:620-621]()`.

Sources: `[python/triton/runtime/jit.py:612-647]`

---

## JITCallable and JITFunction Classes

### `JITCallable` Base Class

`JITCallable` provides shared functionality for source code extraction, global variable tracking, and hashing across JIT-compiled entities.

| Attribute / Property | Type | Description |
|----------------------|------|-------------|
| `fn` | `Callable` | The underlying Python function object `[python/triton/runtime/jit.py:456]()` |
| `_src` | `str` | Cleaned source code stripped of docstrings and decorator syntax `[python/triton/runtime/jit.py:476]()` |
| `hash` | `str` | Cached SHA-256 hash of the function source and its transitive dependencies `[python/triton/runtime/jit.py:461]()` |
| `used_global_vals` | `Dict` | Mapping of referenced global variables and their captured values `[python/triton/runtime/jit.py:463]()` |

Sources: `[python/triton/runtime/jit.py:455-541]`

### `JITFunction` Class

`JITFunction` inherits from `JITCallable` and implements `KernelInterface`. It handles kernel dispatch, grid binding via `__getitem__`, and argument type signature generation.

Sources: `[python/triton/runtime/jit.py:612-804]`

---

## Specialization and Signature Generation

Before compilation or cache lookup, Triton inspects kernel arguments to construct a specialized signature. 

- **Type Extraction**: Maps Python types and NumPy/PyTorch tensors to Triton IR types (`tl.dtype`, pointer types, block types).
- **Value Specialization**: Concrete scalar values (e.g., block sizes) are baked into the IR as compile-time constants (`constexpr`), unless listed in `do_not_specialize`.
- **Alignment Analysis**: Pointers are analyzed for memory alignment (typically 16-byte boundaries) unless listed in `do_not_specialize_on_alignment`.

The function `create_function_from_signature()` (`[python/triton/runtime/jit.py:391-448]()`) leverages `native_specialize_impl` (`[python/triton/runtime/jit.py:22]()`) to generate efficient signature parsing routines.

Sources: `[python/triton/runtime/jit.py:299-448]`

---

## Cache Key Computation and Dependency Tracking

To ensure correct incremental compilation and invalidation when source code or captured globals change, Triton utilizes the `DependenciesFinder` AST visitor.

```mermaid
graph TB
    subcode ["Code Entity Space"]
    direction TB
    A["DependenciesFinder<br/>python/triton/runtime/jit.py"] --> B["visit_Name()<br/>Tracks global/local names"]
    A --> C["visit_Attribute()<br/>Tracks module attribute access"]
    A --> D["visit_Call()<br/>Resolves nested JITCallable calls"]
    B --> E["record_reference()<br/>Captures global values & constexprs"]
    C --> E
    D --> F["_update_hash()<br/>Merges inner function cache_key"]
    E --> G["used_global_vals<br/>Dict[Tuple[str, int], Any]"]
    F --> H["hasher<br/>hashlib.sha256 accumulator"]
    G --> H
    H --> I["DependenciesFinder.ret<br/>SHA-256 Hex Digest"]
    end
```
**Diagram: AST dependency discovery via DependenciesFinder**

### Key Methods in `DependenciesFinder`:
- `visit_Name`: Intercepts variable lookups in the function scope, checking globals and nonlocals `[python/triton/runtime/jit.py:155-175]()`.
- `record_reference`: Validates and records interesting global references while skipping builtins and compiler intrinsics `[python/triton/runtime/jit.py:115-154]()`.
- `_update_hash`: Recursively integrates dependency hashes and verifies that overlapping global variables maintain consistent values across helper functions `[python/triton/runtime/jit.py:98-114]()`.

Sources: `[python/triton/runtime/jit.py:34-266]`

---

## Caching Mechanism and Storage

Compiled artifacts (such as metadata JSON, TTIR, and binary `.cubin` or `.hsaco` files) are managed by `FileCacheManager` or `RemoteCacheManager` (`[python/triton/runtime/cache.py:1-50]()`).

### Cache Key Components
The final cache key hash (`[python/triton/compiler/compiler.py:71-76]()`) incorporates:
1. **Source Hash**: The hex digest returned by `DependenciesFinder` (`[python/triton/runtime/jit.py:95-96]()`).
2. **Specialized Signature**: Encoded types and pointer properties of all arguments (`[python/triton/compiler/compiler.py:72]()`).
3. **Constants**: Explicit or inferred `constexpr` values (`[python/triton/compiler/compiler.py:74]()`).
4. **Compiler Attributes**: Metadata such as `num_warps`, `num_stages`, and `num_ctas` (`[python/triton/compiler/compiler.py:75]()`).
5. **Environment Knobs**: Active cache-invalidating environment variables retrieved via `get_cache_invalidating_env_vars()` (`[python/triton/compiler/compiler.py:4]()`).

Sources: `[python/triton/compiler/compiler.py:52-85]`, `[python/triton/runtime/cache.py:1-100]`

---

## Autotuning Integration

Autotuning (`[python/triton/runtime/autotuner.py:19-158]()`) wraps `JITFunction` instances to evaluate multiple compilation configurations (e.g., varying `num_warps`, `num_stages`, or block sizes). Each tested configuration compiles a distinct variant of the kernel, using separate cache keys derived from the configuration parameters.

Sources: `[python/triton/runtime/autotuner.py:19-158]`

---

# Page: Semantic Analysis and Type System

# Semantic Analysis and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api/triton-semantics.rst](docs/python-api/triton-semantics.rst)
- [lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp)
- [lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp](lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp)
- [python/src/ir.cc](python/src/ir.cc)
- [python/test/unit/language/test_compile_errors.py](python/test/unit/language/test_compile_errors.py)
- [python/test/unit/language/test_core.py](python/test/unit/language/test_core.py)
- [python/test/unit/language/test_frontend.py](python/test/unit/language/test_frontend.py)
- [python/test/unit/runtime/test_cache.py](python/test/unit/runtime/test_cache.py)
- [python/triton/compiler/code_generator.py](python/triton/compiler/code_generator.py)
- [python/triton/compiler/compiler.py](python/triton/compiler/compiler.py)
- [python/triton/language/__init__.py](python/triton/language/__init__.py)
- [python/triton/language/core.py](python/triton/language/core.py)
- [python/triton/language/semantic.py](python/triton/language/semantic.py)
- [python/triton/runtime/interpreter.py](python/triton/runtime/interpreter.py)
- [python/triton/runtime/jit.py](python/triton/runtime/jit.py)

</details>



This page documents the semantic layer of Triton's Python frontend, which handles type checking, type promotion, and translation of Python operations to MLIR IR builder calls. The semantic layer sits between the AST traversal (see [Code Generator (AST to MLIR)](#2.4)) and the IR construction, enforcing type safety and implementing Triton's type system semantics.

For information about high-level type definitions in `triton.language`, see [Triton Language Core (triton.language)](#2.1).

## Overview

The semantic layer is implemented primarily via the `TritonSemantic` class, which provides a unified interface for type-checking operations and generating MLIR IR (`ir.builder`). Each operation (addition, comparison, load, etc.) flows through Python AST translation, semantic validation, type promotion, and MLIR builder invocation [python/triton/language/semantic.py:26-34]().

Title: Semantic Analysis Compilation Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Node["ast.BinOp / ast.Call"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        CG["CodeGenerator.visit_BinOp<br/>python/triton/compiler/code_generator.py"]
        Sem["TritonSemantic.add<br/>python/triton/language/semantic.py"]
        TypeChk["computation_type_impl<br/>python/triton/language/semantic.py:71"]
        Builder["ir.builder<br/>python/src/ir.cc"]
    end
    
    Node --> CG
    CG --> Sem
    Sem --> TypeChk
    TypeChk --> Builder
```

Sources: [python/triton/language/semantic.py:26-115](), [python/triton/compiler/code_generator.py:274-288]()

## The TritonSemantic Class

The `TritonSemantic` class is a generic class parameterized by tensor types. It maintains a reference to an `ir.builder` (Python bindings to MLIR's `OpBuilder` [python/src/ir.cc:21-25]()) and implements methods for all operations supported in Triton kernels.

Title: Semantic Class Architecture
```mermaid
classDiagram
    class TritonSemantic {
        +builder: ir.builder
        +tensor: Type~TensorTy~
        +lang: module
        +program_id(axis) int
        +num_programs(axis) int
        +to_tensor(x) TensorTy
        +to_tensor_type(x) dtype
        +integer_promote_impl(a_ty, b_ty) dtype
        +computation_type_impl(...) dtype
        +add(input, other, sanitize_overflow)
        +sub(input, other, sanitize_overflow)
        +mul(input, other, sanitize_overflow)
    }
    
    class GluonSemantic {
        +Additional hardware-specific operations
    }
    
    TritonSemantic <|-- GluonSemantic
```

The `TritonSemantic` class is instantiated within the `CodeGenerator` initialization sequence and stored as `self.semantic` [python/triton/compiler/code_generator.py:274-288]().

Sources: [python/triton/language/semantic.py:26-34](), [python/triton/compiler/code_generator.py:274-288](), [python/src/ir.cc:21-25]()

## Type System Hierarchy

Triton's type system is defined through base and specialized type classes in `triton.language.core` [python/triton/language/core.py:171-192]().

Title: Type System Hierarchy and Code Entities
```mermaid
classDiagram
    class base_type {
        +__eq__(other)
        +__ne__(other)
        +mangle() str
        +_unflatten_ir(handles, cursor)
        +_flatten_ir_types(builder, out)
    }
    
    class dtype {
        +name: str
        +primitive_bitwidth: int
        +itemsize: int
        +is_floating() bool
        +is_int() bool
        +kind() DTypeKind
    }
    
    class pointer_type {
        +element_ty: dtype
        +address_space: int
        +const: bool
        +is_ptr() bool
    }
    
    class block_type {
        +element_ty: dtype
        +shape: tuple
        +numel: int
        +is_block() bool
    }
    
    class tuple_type {
        +types: list
        +fields: list
    }
    
    class constexpr_type {
        +value: Any
    }
    
    base_type <|-- dtype
    base_type <|-- constexpr_type
    dtype <|-- pointer_type
    dtype <|-- block_type
    base_type <|-- tuple_type
```

| Type Class | Purpose | Key Attributes | Source File Reference |
| :--- | :--- | :--- | :--- |
| `dtype` | Scalar data types | `name`, `primitive_bitwidth` | `python/triton/language/core.py` [python/triton/language/core.py:383-648]() |
| `pointer_type` | Memory pointers | `element_ty`, `address_space`, `const` | `python/triton/language/core.py` [python/triton/language/core.py:650-700]() |
| `block_type` | Multi-dimensional tensors | `element_ty`, `shape`, `numel` | `python/triton/language/core.py` [python/triton/language/core.py:702-750]() |
| `tuple_type` | Heterogeneous tuples | `types`, `fields` | `python/triton/language/core.py` [python/triton/language/core.py:752-791]() |
| `constexpr_type` | Compile-time constants | `value` | `python/triton/language/core.py` [python/triton/language/core.py:193-210]() |

Sources: [python/triton/language/core.py:171-192](), [python/triton/language/core.py:383-791]()

## Type Promotion and Implicit Casting

The semantic layer handles type promotion via `integer_promote_impl` and `computation_type_impl` [python/triton/language/semantic.py:56-115]().

### Integer Promotion Rules

Integer promotion follows C/C++ "usual arithmetic conversions" implemented in `integer_promote_impl` [python/triton/language/semantic.py:56-69](). When mixing signed and unsigned integer types of identical bitwidth, unsigned types take precedence if they meet width criteria.

Sources: [python/triton/language/semantic.py:56-69]()

### Computation Type Logic

`computation_type_impl` evaluates binary operations between scalar and tensor operands, floating-point type ranks (`fp64` > `fp32` > `fp16` / `bf16`), and handles special casting rules for division or modulo operations [python/triton/language/semantic.py:71-115]().

Sources: [python/triton/language/semantic.py:71-115]()

## Binary Operations and Translation

Binary operators undergo type validation, scalar-to-tensor conversion via `to_tensor`, pointer validation via `check_ptr_type_impl`, and optional overflow checking via `binary_op_sanitize_overflow_impl` [python/triton/language/semantic.py:116-259](). Operations are translated directly into `ir.builder` calls (such as `create_add`, `create_sub`, `create_mul`, `create_sdiv`, and `create_addptr`) [python/triton/language/semantic.py:230-357]().

Sources: [python/triton/language/semantic.py:116-357](), [python/triton/compiler/code_generator.py:1020-1035]()

---

# Page: Code Generator (AST to MLIR)

# Code Generator (AST to MLIR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api/triton-semantics.rst](docs/python-api/triton-semantics.rst)
- [lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp)
- [lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp](lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp)
- [python/src/ir.cc](python/src/ir.cc)
- [python/test/unit/language/test_compile_errors.py](python/test/unit/language/test_compile_errors.py)
- [python/test/unit/language/test_core.py](python/test/unit/language/test_core.py)
- [python/test/unit/language/test_frontend.py](python/test/unit/language/test_frontend.py)
- [python/test/unit/runtime/test_cache.py](python/test/unit/runtime/test_cache.py)
- [python/triton/compiler/code_generator.py](python/triton/compiler/code_generator.py)
- [python/triton/compiler/compiler.py](python/triton/compiler/compiler.py)
- [python/triton/language/__init__.py](python/triton/language/__init__.py)
- [python/triton/language/core.py](python/triton/language/core.py)
- [python/triton/language/semantic.py](python/triton/language/semantic.py)
- [python/triton/runtime/interpreter.py](python/triton/runtime/interpreter.py)
- [python/triton/runtime/jit.py](python/triton/runtime/jit.py)

</details>



## Purpose and Scope

The Code Generator is responsible for transforming Python Abstract Syntax Trees (AST) into Triton's MLIR representation (TTIR - Triton Intermediate Representation). This is the first major compilation stage that bridges user-written Python code and the compiler's intermediate representation.

This page covers the `CodeGenerator` class [python/triton/compiler/code_generator.py:157-1784]() and the `ast_to_ttir` function that orchestrate AST traversal, operation emission, and control flow handling. For information about the semantic layer that provides type checking and operation lowering, see [2.3 Semantic Analysis and Type System](). For the subsequent compilation stages that lower TTIR to GPU code, see [1.1 System Architecture and Compilation Flow]().

Sources: [python/triton/compiler/code_generator.py:1-1784]()

---

## Architecture Overview

The Code Generator operates as a visitor pattern over Python AST nodes, converting each language construct into corresponding MLIR operations. The `CodeGenerator` class maintains compilation state and delegates to helper components for specialized tasks.

### Key Components

```mermaid
graph TB
    AST["Python AST"]
    CG["CodeGenerator python/triton/compiler/code_generator.py"]
    Builder["ir.builder python/src/ir.cc"]
    Semantic["TritonSemantic python/triton/language/semantic.py"]
    Module["MLIR Module ir.module"]
    
    AST --> CG
    CG --> Builder
    CG --> Semantic
    Builder --> Module
    Semantic --> Builder
    
    subgraph "State Management"
        lscope["lscope local variables"]
        gscope["gscope global scope"]
        local_defs["local_defs SSA values"]
    end
    
    CG --> lscope
    CG --> gscope
    CG --> local_defs
```
*Figure 1: Code Generator component mapping to code entities.*

**Component Responsibilities:**

| Component | Purpose | Key Methods/Attributes |
|-----------|---------|----------------------|
| `CodeGenerator` | AST visitor, orchestrates compilation | `visit_*` methods, `lscope`, `gscope` [python/triton/compiler/code_generator.py:274-340]() |
| `ir.builder` | Emits MLIR operations | `create_*` methods for each op type [python/src/ir.cc:16-28]() |
| `TritonSemantic` | Type checking, implicit conversions | `computation_type_impl`, `to_tensor` [python/triton/language/semantic.py:68-127]() |
| `ASTSource` | Function signature representation | `make_ir`, `hash` [python/triton/compiler/compiler.py:52-85]() |
| `enter_sub_region` | Manages scoping for nested regions | Context manager for control flow [python/triton/compiler/code_generator.py:129-150]() |

Sources: [python/triton/compiler/code_generator.py:274-340](), [python/triton/language/semantic.py:26-33](), [python/triton/compiler/compiler.py:52-85]()

---

## Entry Point and Compilation Flow

The `ast_to_ttir` function serves as the entry point for AST to MLIR conversion. It is typically called by `ASTSource.make_ir` during the compilation pipeline.

```mermaid
graph LR
    A["ast_to_ttir()"]
    B["Parse AST ast.parse"]
    C["Create CodeGenerator"]
    D["Build Function Prototype"]
    E["Visit FunctionDef"]
    F["Finalize Module"]
    G["TTIR Module"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    subgraph "CodeGenerator.visit_FunctionDef"
        E1["Create MLIR Function builder.create_function"]
        E2["Deserialize Arguments unflatten_ir_values"]
        E3["Visit Function Body"]
        E4["Handle Returns visit_Return"]
    end
    
    E --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
```
*Figure 2: Compilation flow from AST to TTIR.*

The process begins by parsing the JIT function's source and creating a `CodeGenerator` instance with the appropriate context. The generator then visits the function definition node, creating the MLIR function signature and translating the body statements.

Sources: [python/triton/compiler/code_generator.py:1362-1400](), [python/triton/compiler/compiler.py:78-82]()

---

## AST Traversal Mechanism

The `CodeGenerator` extends `ast.NodeVisitor`, implementing `visit_*` methods for each AST node type. When a node is visited, the appropriate visitor method is called automatically.

### Core Visitor Methods

```mermaid
graph TB
    Visit["visit node"]
    
    subgraph "Expression Visitors"
        VN["visit_Name Variable lookup"]
        VB["visit_BinOp Binary operations"]
        VC["visit_Call Function calls"]
        VA["visit_Attribute Member access"]
    end
    
    subgraph "Statement Visitors"
        VS["visit_Assign Assignments"]
        VI["visit_If Conditionals"]
        VW["visit_While Loops"]
        VF["visit_For Iteration"]
        VR["visit_Return Returns"]
    end
    
    Visit --> VN
    Visit --> VB
    Visit --> VC
    Visit --> VA
    Visit --> VS
    Visit --> VI
    Visit --> VW
    Visit --> VF
    Visit --> VR
```
*Figure 3: AST visitor dispatch structure.*

**Key Visitor Implementations:**

| AST Node Type | Visitor Method | MLIR Result |
|---------------|----------------|-------------|
| `ast.Name` | `visit_Name` | Variable lookup from lscope/gscope [python/triton/compiler/code_generator.py:627-664]() |
| `ast.BinOp` | `visit_BinOp` | Calls semantic layer for type-aware operation [python/triton/compiler/code_generator.py:750-780]() |
| `ast.Call` | `visit_Call` | Function call or builtin operation [python/triton/compiler/code_generator.py:1230-1360]() |
| `ast.Assign` | `visit_Assign` | Stores value in lscope [python/triton/compiler/code_generator.py:666-700]() |
| `ast.If` | `visit_If` | Creates `scf.if` region [python/triton/compiler/code_generator.py:880-990]() |
| `ast.While` | `visit_While` | Creates `scf.while` region [python/triton/compiler/code_generator.py:990-1043]() |
| `ast.For` | `visit_For` | Creates `scf.for` region [python/triton/compiler/code_generator.py:1130-1230]() |

Sources: [python/triton/compiler/code_generator.py:615-1400]()

---

## Variable Scoping and Name Resolution

The `CodeGenerator` maintains dictionaries for variable management. The name resolution order is implemented to prioritize local definitions before falling back to global or builtin scopes.

### Scoping Mechanism

```mermaid
graph TB
    Lookup["Name Lookup visit_Name"]
    
    LD["local_defs SSA values in current block"]
    LS["lscope local variables in scope"]
    GS["gscope global scope"]
    BN["builtin_namespace Python builtins"]
    
    Lookup -->|"1. Check local"| LD
    Lookup -->|"2. Check lscope"| LS
    Lookup -->|"3. Check gscope"| GS
    Lookup -->|"4. Check builtins"| BN
```
*Figure 4: Scope resolution order.*

**Scope Definitions:**

- **`lscope`**: All local variables currently in scope (dict mapping name → value). [python/triton/compiler/code_generator.py:332-340]()
- **`local_defs`**: Variables defined in the current basic block, used for SSA construction. [python/triton/compiler/code_generator.py:131-132]()
- **`gscope`**: Global scope containing imports, JIT functions, and constexpr values. [python/triton/compiler/code_generator.py:334-335]()
- **`builtin_namespace`**: Python built-in functions allowed in kernels (`len`, `range`, etc.). [python/triton/compiler/code_generator.py:337-338]()

**Key constraint:** Only `constexpr` globals are allowed in JIT functions (with some exceptions for modules and JIT callables). This ensures kernel behavior is deterministic and cacheable. [python/triton/compiler/code_generator.py:366-415]()

Sources: [python/triton/compiler/code_generator.py:332-415]()

---

## Operation Emission

Operations are emitted through two layers: the `builder` creates raw MLIR operations, while the `semantic` layer provides high-level, type-aware operation construction.

### Example: Binary Operation Translation

For the Python expression `x + y`:

1. **AST Visit:** `visit_BinOp` is called with the `+` operator. [python/triton/compiler/code_generator.py:750-755]()
2. **Semantic Layer:** Calls `semantic.add(x, y)`. [python/triton/compiler/code_generator.py:774-775]()
3. **Type Checking:** `computation_type_impl` performs implicit type promotion (e.g., `int32 + int64` → `int64`). [python/triton/language/semantic.py:68-116]()
4. **Builder Dispatch:** Based on operand types, the builder creates the appropriate IR (e.g., `arith.addi` for integers or `arith.addf` for floats). [python/triton/language/semantic.py:230-259]()

Sources: [python/triton/language/semantic.py:230-259](), [python/triton/compiler/code_generator.py:750-780]()

### Tensor Type Conversion

The `CodeGenerator` converts between Triton's frontend types and MLIR types using the `to_ir` methods on dtypes.

| Triton Type | MLIR Type |
|-------------|-----------|
| `tensor` (scalar) | `dtype.to_ir(builder)` [python/triton/language/core.py:383-400]() |
| `block_type` | `builder.get_block_ty(element_ty, shape)` [python/triton/language/core.py:574-613]() |
| `pointer_type` | `builder.get_ptr_ty(element_ty, space)` [python/triton/language/core.py:463-500]() |

Sources: [python/triton/language/core.py:383-651](), [python/triton/compiler/code_generator.py:219-266]()

---

## Control Flow Handling

Control flow constructs (`if`/`while`/`for`) are translated into Structured Control Flow (SCF) dialect operations in MLIR.

### If Statement Translation

```mermaid
graph TB
    PyIf["Python if condition: ... else: ..."]
    
    VisitIf["visit_If"]
    CheckCond["Evaluate condition"]
    
    subgraph "Constexpr Path"
        StaticIf["Compile only taken branch"]
    end
    
    subgraph "Dynamic Path"
        CreateIf["builder.create_if"]
        ThenRegion["Create then region"]
        ElseRegion["Create else region"]
        Yields["Handle yield values scf.yield"]
    end
    
    PyIf --> VisitIf
    VisitIf --> CheckCond
    CheckCond -->|"constexpr"| StaticIf
    CheckCond -->|"tensor"| CreateIf
```
*Figure 5: Branching translation in visit_If.*

**Key Implementation Details:**

1. **Condition Evaluation:** If the condition is a `tl.constexpr`, only the taken branch is compiled. [python/triton/compiler/code_generator.py:885-900]()
2. **Region Management:** `enter_sub_region` context manager handles scoping by recording live-ins and restoring parent scopes on exit. [python/triton/compiler/code_generator.py:129-150]()
3. **Yield Handling:** Variables modified in branches become yield values for the `scf.if` operation to maintain SSA form. [python/triton/compiler/code_generator.py:940-980]()

Sources: [python/triton/compiler/code_generator.py:880-990]()

### Early Return Handling

Functions with early returns require identifying if a return statement exists inside a conditional branch. The `ContainsReturnChecker` AST visitor identifies these patterns.

```mermaid
graph TB
    Check["ContainsReturnChecker python/triton/compiler/code_generator.py"]
    Detect["Detect early returns in branches"]
    
    subgraph "No Early Returns"
        Simple["Standard control flow"]
    end
    
    subgraph "Has Early Returns"
        CreateLabel["Create return label"]
        Phi["Insert phi nodes at join points"]
    end
    
    Check --> Detect
    Detect -->|"No"| Simple
    Detect -->|"Yes"| CreateLabel
```
*Figure 6: Return checking and control flow structure.*

Sources: [python/triton/compiler/code_generator.py:152-217]()

---

## Function Definitions and Calls

### Function Signature Representation

The code generator handles argument deserialization by converting MLIR function arguments into Triton frontend `tensor` or `constexpr` values.

**Serialization Flow:**

1. **Argument Deserialization:** Converts MLIR `ir.value` handles back into `tl.tensor` objects using `unflatten_ir_values`. [python/triton/compiler/code_generator.py:118-125]()
2. **Function Body Visit:** Visits the AST statements in the function body. [python/triton/compiler/code_generator.py:1362-1375]()
3. **Return Value Serialization:** Flattens frontend values back into IR handles for the `tt.return` operation via `flatten_values_to_ir`. [python/triton/compiler/code_generator.py:111-116]()

Sources: [python/triton/compiler/code_generator.py:111-125](), [python/triton/compiler/code_generator.py:1362-1400]()

### Function Call Translation

Function calls are handled by resolving the callee in the current scope.

| Callee Type | Handling | Implementation |
|-------------|----------|----------------|
| Triton builtin | Direct operation emission | `getattr(semantic, fn_name)()` [python/triton/compiler/code_generator.py:1330-1340]() |
| JIT function (inline) | Inline function body | Visit callee's AST with new scope [python/triton/compiler/code_generator.py:1260-1280]() |
| JIT function (noinline) | External function call | Create separate function, emit `tt.call` [python/triton/compiler/code_generator.py:1285-1300]() |

Sources: [python/triton/compiler/code_generator.py:1230-1360]()

---

## Context and Location Management

The `CodeGenerator` tracks source location information to enable emitted MLIR diagnostics to directly reference Python source code.

- **Location Tracking:** `builder.set_loc` is used to update the current IR location based on AST node coordinates (`lineno`, `col_offset`). [python/triton/compiler/code_generator.py:290-294]()
- **Diagnostic Handler:** `TritonSourceMgrDiagnosticHandler` in C++ manages the mapping between MLIR diagnostics and the source manager. [python/src/ir.cc:80-110]()

Sources: [python/triton/compiler/code_generator.py:290-294](), [python/src/ir.cc:80-110]()

---

## Error Handling and Diagnostics

The `CodeGenerator` provides detailed error messages by combining Python source location with MLIR diagnostics.

1. **Traceback Filtering:** `filter_traceback` removes internal `code_generator.py` frames from stack traces to focus on user code. [python/triton/compiler/compiler.py:149-184]()
2. **Custom Exceptions:** 
   - `UnsupportedLanguageConstruct`: Raised for unsupported Python features. [python/triton/compiler/errors.py:22]()
   - `CompilationError`: Wraps general compilation failures. [python/triton/compiler/errors.py:22]()

Sources: [python/triton/compiler/errors.py:22](), [python/triton/compiler/compiler.py:149-186]()

---

## Integration with Semantic Layer

The `CodeGenerator` delegates type checking, implicit conversions, and operation semantics to the `TritonSemantic` class.

| Concern | Handler | Example |
|---------|---------|---------|
| AST traversal | `CodeGenerator` | `visit_BinOp`, `visit_Call` |
| Type promotion | `TritonSemantic` | `integer_promote_impl` [python/triton/language/semantic.py:53-66]() |
| Tensor creation | `TritonSemantic` | `to_tensor` [python/triton/language/semantic.py:113-122]() |
| Operation selection | `TritonSemantic` | `add` on int vs float [python/triton/language/semantic.py:230-259]() |

Sources: [python/triton/compiler/code_generator.py:750-780](), [python/triton/language/semantic.py:53-122]()

---

## Summary

The Code Generator serves as the crucial bridge between Python syntax and MLIR semantics:

1. **Traverses** Python AST using the visitor pattern.
2. **Resolves** names through a hierarchical scope system (`lscope`, `gscope`).
3. **Emits** type-safe MLIR operations via the `TritonSemantic` layer.
4. **Translates** control flow to SCF dialect operations (`scf.if`, `scf.for`, `scf.while`).
5. **Manages** function inlining and call graph construction.
6. **Tracks** source locations for precise error reporting.

The resulting TTIR module is ready for subsequent optimization passes in the Triton compiler pipeline.

Sources: [python/triton/compiler/code_generator.py:1-1784]()

---

# Page: Interpreter Mode

# Interpreter Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/python-api/triton-semantics.rst](docs/python-api/triton-semantics.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp)
- [lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp](lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp)
- [pytest.ini](pytest.ini)
- [python/src/ir.cc](python/src/ir.cc)
- [python/test-requirements.txt](python/test-requirements.txt)
- [python/test/conftest.py](python/test/conftest.py)
- [python/test/unit/instrumentation/test_gpuhello.py](python/test/unit/instrumentation/test_gpuhello.py)
- [python/test/unit/language/test_compile_errors.py](python/test/unit/language/test_compile_errors.py)
- [python/test/unit/language/test_core.py](python/test/unit/language/test_core.py)
- [python/test/unit/language/test_frontend.py](python/test/unit/language/test_frontend.py)
- [python/test/unit/runtime/test_cache.py](python/test/unit/runtime/test_cache.py)
- [python/test/unit/test_debug.py](python/test/unit/test_debug.py)
- [python/triton/compiler/code_generator.py](python/triton/compiler/code_generator.py)
- [python/triton/compiler/compiler.py](python/triton/compiler/compiler.py)
- [python/triton/language/__init__.py](python/triton/language/__init__.py)
- [python/triton/language/core.py](python/triton/language/core.py)
- [python/triton/language/semantic.py](python/triton/language/semantic.py)
- [python/triton/runtime/interpreter.py](python/triton/runtime/interpreter.py)
- [python/triton/runtime/jit.py](python/triton/runtime/jit.py)
- [python/triton_kernels/tests/conftest.py](python/triton_kernels/tests/conftest.py)
- [python/triton_kernels/tests/test_specialize.py](python/triton_kernels/tests/test_specialize.py)
- [python/triton_kernels/triton_kernels/specialize.py](python/triton_kernels/triton_kernels/specialize.py)

</details>



## Purpose and Scope

Interpreter Mode is a CPU-based execution path for Triton kernels that enables debugging, testing, and rapid prototyping without requiring GPU hardware. It executes Triton language operations directly on the CPU using NumPy as the computational backend, bypassing the full compilation pipeline (TTIR → TTGIR → LLVM IR → PTX/AMDGCN).

This mode is distinct from the standard GPU compilation and execution path. For information about the JIT compilation system that normally compiles to GPU code, see [JIT Compilation and Caching](#2.2).

**Sources:** [python/triton/runtime/interpreter.py:1-25]()

---

## Architecture and Integration

### Position in the Compilation Flow

The interpreter mode is triggered during the kernel launch process. When `JITFunction` is invoked, it checks if the interpreter should be used based on environment configuration or explicit flags.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCode["Python Kernel Code"]
        Launch["Kernel Launch"]
    end

    subgraph "Code Entity Space"
        JIT["triton.runtime.jit.JITFunction"]
        InterpFunc["triton.runtime.interpreter.InterpretedFunction"]
        GridExec["triton.runtime.interpreter.GridExecutor"]
        InterpBuild["triton.runtime.interpreter.InterpreterBuilder"]
        Semantic["triton.language.semantic.TritonSemantic"]
        NP["numpy.ndarray"]
    end

    UserCode --> JIT
    JIT -->|run| InterpFunc
    InterpFunc --> GridExec
    GridExec -->|iterates grid| InterpBuild
    InterpBuild --> Semantic
    Semantic -->|manipulates| NP
```

**Diagram: Interpreter Mode Execution Path** — Shows how interpreter mode associates high-level kernel launches with the `InterpretedFunction` and `InterpreterBuilder` entities to execute on NumPy arrays.

**Sources:** [python/triton/runtime/interpreter.py:890-950](), [python/triton/runtime/jit.py:136-150]()

### Key Components

The interpreter infrastructure is built around a builder pattern that mimics the MLIR `ir.builder` but performs immediate execution.

```mermaid
graph TB
    subgraph "Interpreter Core"
        IB["InterpreterBuilder"]
        TH["TensorHandle"]
        TDH["TensorDescHandle"]
    end

    subgraph "Triton Language Layer"
        TS["TritonSemantic"]
        TL["triton.language"]
    end

    TL -->|calls| TS
    TS -->|uses builder| IB
    IB -->|wraps data| TH
    IB -->|descriptors| TDH
```

**Diagram: Interpreter Component Relationships** — `InterpreterBuilder` ([python/triton/runtime/interpreter.py:313]()) acts as the backend for `TritonSemantic` ([python/triton/language/semantic.py:26]()) during interpreted execution.

**Sources:** [python/triton/runtime/interpreter.py:313-330](), [python/triton/language/semantic.py:26-33]()

---

## Core Data Structures

### TensorHandle

`TensorHandle` is the fundamental wrapper that bridges Triton tensor types with NumPy arrays. It stores numerical data, the Triton logical type, and metadata.

| Field | Type | Purpose |
|-------|------|---------|
| `data` | `np.ndarray` | The actual numerical data |
| `dtype` | `tl.dtype` | Triton type (pointer_type or scalar_type) |
| `attr` | `Dict` | Metadata attributes |

The constructor validates that the NumPy data size is compatible with the Triton `dtype` bitwidth ([python/triton/runtime/interpreter.py:40-43]()).

**Sources:** [python/triton/runtime/interpreter.py:28-59]()

### TensorDescHandle

`TensorDescHandle` ([python/triton/runtime/interpreter.py:61]()) represents tensor descriptors used with `load_tensor_descriptor` and `store_tensor_descriptor`. It manages base pointers, shapes, and strides, ensuring 16-byte alignment for hardware compatibility simulation ([python/triton/runtime/interpreter.py:73-83]()).

**Sources:** [python/triton/runtime/interpreter.py:61-102]()

---

## Type System and Conversions

### Triton to NumPy Type Mapping

The `_get_np_dtype()` function maps Triton types to NumPy dtypes ([python/triton/runtime/interpreter.py:146-175]()):

| Triton Type | NumPy Type | Notes |
|-------------|------------|-------|
| `tl.int1` | `np.bool_` | Boolean |
| `tl.float16` | `np.float16` | Half precision |
| `tl.bfloat16` | `np.uint16` | Stored as raw bits (NumPy lacks native BF16) |
| `tl.pointer_type` | `np.uint64` | Pointers as 64-bit integers |

**Sources:** [python/triton/runtime/interpreter.py:146-175]()

### Float Type Conversions

The `_convert_float()` function handles conversions between floating-point types with different precisions by manually adjusting exponent bias and mantissa widths ([python/triton/runtime/interpreter.py:178-265]()). This is used to simulate hardware-specific formats like FP8.

**Sources:** [python/triton/runtime/interpreter.py:178-265]()

---

## Execution Model

### GridExecutor

The `GridExecutor` class orchestrates kernel execution across grid dimensions ([python/triton/runtime/interpreter.py:890]()). It iterates through the grid, sets the `program_id` values for each axis (0, 1, 2), and executes the kernel for each cell sequentially.

**Sources:** [python/triton/runtime/interpreter.py:890-950]()

### InterpreterBuilder Implementation

`InterpreterBuilder` implements the semantic operations defined in the Triton language:

*   **Memory Ops**: `get_load` ([python/triton/runtime/interpreter.py:500]()) and `get_store` ([python/triton/runtime/interpreter.py:650]()) use NumPy indexing and `ctypes` for raw memory access.
*   **Program Metadata**: `create_get_program_id` ([python/triton/runtime/interpreter.py:348]()) and `create_get_num_programs` ([python/triton/runtime/interpreter.py:351]()) return the grid state managed by `GridExecutor`.
*   **Arithmetic**: Operations like `get_binary_op` ([python/triton/runtime/interpreter.py:365]()) map directly to NumPy ufuncs.

**Sources:** [python/triton/runtime/interpreter.py:313-889]()

---

## Testing and Debugging

### Detection and Markers

Tests detect if the interpreter is active using `is_interpreter()` ([python/test/unit/language/test_core.py:30]()). Specific tests can be isolated using the `@pytest.mark.interpreter` marker ([python/test/unit/language/test_core.py:150]()).

**Sources:** [python/test/unit/language/test_core.py:30](), [python/test/unit/language/test_core.py:150]()

### Patching Kernels

The `patch_kernel` function ([python/test/unit/language/test_core.py:99]()) allows the testing framework to modify the kernel source at runtime. In interpreter mode, it extracts the source code via `inspect.getsource`, performs string replacement, and executes the result in a local namespace ([python/test/unit/language/test_core.py:102-106]()).

**Sources:** [python/test/unit/language/test_core.py:99-114]()

### Known Limitations

*   **Bfloat16**: `bfloat16` is not natively supported in the interpreter for all operations because NumPy lacks the type ([python/test/unit/language/test_core.py:133-135]()).
*   **Alignment**: The interpreter enforces strict 16-byte alignment checks for tensor descriptors to simulate hardware constraints ([python/triton/runtime/interpreter.py:73]()).

**Sources:** [python/test/unit/language/test_core.py:133-136](), [python/triton/runtime/interpreter.py:73-83]()

---

# Page: Gluon Experimental Frontend

# Gluon Experimental Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/gluon/01-attention-forward.py](python/examples/gluon/01-attention-forward.py)
- [python/src/gluon_ir.cc](python/src/gluon_ir.cc)
- [python/test/gluon/test_core.py](python/test/gluon/test_core.py)
- [python/test/gluon/test_frontend.py](python/test/gluon/test_frontend.py)
- [python/test/gluon/test_lowerings.py](python/test/gluon/test_lowerings.py)
- [python/triton/experimental/gluon/language/__init__.py](python/triton/experimental/gluon/language/__init__.py)
- [python/triton/experimental/gluon/language/_core.py](python/triton/experimental/gluon/language/_core.py)
- [python/triton/experimental/gluon/language/_layouts.py](python/triton/experimental/gluon/language/_layouts.py)
- [python/triton/experimental/gluon/language/_semantic.py](python/triton/experimental/gluon/language/_semantic.py)
- [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py](python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py)
- [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py](python/triton/experimental/gluon/language/nvidia/hopper/__init__.py)
- [python/tutorials/gluon/04-tma.py](python/tutorials/gluon/04-tma.py)
- [python/tutorials/gluon/06-tcgen05.py](python/tutorials/gluon/06-tcgen05.py)
- [python/tutorials/gluon/07-persistence.py](python/tutorials/gluon/07-persistence.py)
- [python/tutorials/gluon/08-warp-specialization.py](python/tutorials/gluon/08-warp-specialization.py)
- [python/tutorials/gluon/09-tma-gather-scatter.py](python/tutorials/gluon/09-tma-gather-scatter.py)
- [python/tutorials/gluon/10-tcgen05-copy.py](python/tutorials/gluon/10-tcgen05-copy.py)
- [python/tutorials/gluon/11-tcgen05-mma-scaled.py](python/tutorials/gluon/11-tcgen05-mma-scaled.py)

</details>



The Gluon Experimental Frontend (`triton.experimental.gluon`) is an advanced GPU programming interface that provides **explicit layout control** for tensor operations [python/triton/experimental/gluon/language/_layouts.py:11-20](). Unlike the standard Triton frontend which uses automatic layout inference, Gluon requires users to specify data layouts explicitly, enabling fine-grained control over data distribution across GPU memory hierarchies [python/triton/experimental/gluon/language/_layouts.py:60-82](). This approach is designed for advanced users who need to optimize performance-critical kernels by precisely controlling memory access patterns and hardware utilization.

Sources: [python/triton/experimental/gluon/language/_layouts.py:11-82]()

## Key Distinctions from Standard Triton

| Aspect | Standard Triton (`@triton.jit`) | Gluon Frontend (`@gluon.jit`) |
|--------|--------------------------------|-------------------------------|
| Layout Control | Automatic layout inference | Explicit layout specification required |
| Type System | `block_type` | `distributed_type` with layout information [python/triton/experimental/gluon/language/_core.py:79-80]() |
| Memory Descriptors | Implicit | Explicit `shared_memory_descriptor` and `tensor_memory_descriptor` [python/triton/experimental/gluon/language/_core.py:80](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:38-39]() |
| Hardware Features | High-level abstractions | Direct access to TMA, TMEM, and TCGen5 [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:4-21](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:22-42]() |
| Use Case | General GPU programming | Performance-critical optimization |
| Target Audience | General users | Advanced performance engineers |

For standard Triton language features, see [Triton Language Core (triton.language)](#2.1). For MLIR dialect details, see [TritonGPU Dialect and Layout System](#3.2).

Sources: [python/triton/experimental/gluon/language/_core.py:79-80](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:22-42]()

## Architecture Overview

Gluon implements a multi-layered architecture that extends Triton's compilation pipeline with explicit layout control and hardware-specific features.

### Gluon System Architecture to Code Entities
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    PythonDecorator["Python JIT Decorator"]
    LayoutHierarchy["Layout Encoding Hierarchy"]
    SemanticAnalysis["Semantic Analysis Engine"]
    IRBuilderC["C++ IR Builder"]
    BlackwellOps["Blackwell TMEM & TCGen05 API"]
    HopperOps["Hopper TMA & WGMMA API"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    GluonJIT["triton.experimental.gluon.jit"]
    BlockedLayoutClass["triton.experimental.gluon.language._layouts.BlockedLayout"]
    SemanticClass["triton.experimental.gluon.language._semantic.GluonSemantic"]
    OpBuilderClass["triton._C.libtriton.gluon_ir.GluonOpBuilder"]
    BlackwellInit["triton.experimental.gluon.language.nvidia.blackwell"]
    HopperInit["triton.experimental.gluon.language.nvidia.hopper"]
    end

    PythonDecorator --> GluonJIT
    LayoutHierarchy --> BlockedLayoutClass
    SemanticAnalysis --> SemanticClass
    IRBuilderC --> OpBuilderClass
    BlackwellOps --> BlackwellInit
    HopperOps --> HopperInit
```
Sources: [python/triton/experimental/gluon/language/_core.py:90-106](), [python/triton/experimental/gluon/language/_layouts.py:60-82](), [python/triton/experimental/gluon/language/_semantic.py:100-108](), [python/src/gluon_ir.cc:88-140](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:22-44](), [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:11-23]()

**Key Implementation Classes and Functions:**

| Component | File Path | Core Entities |
|-----------|-----------|---------------|
| Language Core | `python/triton/experimental/gluon/language/_core.py` | `distributed_type`, `shared_memory_descriptor_type`, `builtin` decorator [python/triton/experimental/gluon/language/_core.py:79-106]() |
| Semantic Analysis | `python/triton/experimental/gluon/language/_semantic.py` | `GluonSemantic`, `GluonCallerContext`, `_compute_tmem_reg_layout` [python/triton/experimental/gluon/language/_semantic.py:23-98](), [python/triton/experimental/gluon/language/_semantic.py:100-108]() |
| IR Builder | `python/src/gluon_ir.cc` | `GluonOpBuilder`, `buildCgaLayoutAttr`, `getChecked` [python/src/gluon_ir.cc:48-140]() |
| Layout Classes | `python/triton/experimental/gluon/language/_layouts.py` | `BlockedLayout`, `SliceLayout`, `DistributedLinearLayout`, `AutoLayout` [python/triton/experimental/gluon/language/_layouts.py:31-200]() |
| Hopper Features | `python/triton/experimental/gluon/language/nvidia/hopper/__init__.py` | `warpgroup_mma()`, `warpgroup_mma_wait()`, `fence_async_shared()` [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:31-169]() |
| Blackwell Features | `python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py` | `allocate_tensor_memory()`, `tcgen05_mma()`, `tcgen05_mma_scaled()`, `TensorMemoryLayout` [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:42-45](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:128-165]() |

Sources: [python/triton/experimental/gluon/language/_core.py:79-106](), [python/triton/experimental/gluon/language/_semantic.py:23-108](), [python/src/gluon_ir.cc:48-140](), [python/triton/experimental/gluon/language/_layouts.py:31-200](), [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:31-169](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:42-165]()

## Entry Point and Compilation

### The @gluon.jit Decorator

Gluon kernels are defined using the `@gluon.jit` decorator, which enables the experimental frontend's semantic analysis. Unlike the standard Triton `@triton.jit`, Gluon functions use a specific semantic handler (`GluonSemantic`) to enforce explicit layout rules [python/triton/experimental/gluon/language/_semantic.py:100-108]().

```python
from triton.experimental import gluon
from triton.experimental.gluon import language as ttgl

@gluon.jit
def kernel(ptr, BLOCK_SIZE: ttgl.constexpr, layout: ttgl.constexpr):
    # Layout must be explicitly specified for all tensor operations
    offsets = ttgl.arange(0, BLOCK_SIZE, layout=layout)
    data = ttgl.load(ptr + offsets)
```

The decorator ensures that the `GluonSemantic` class handles the translation of Python AST into MLIR via `GluonOpBuilder`, providing the necessary context for Gluon's explicit-layout operations [python/triton/experimental/gluon/language/_semantic.py:100-108](), [python/src/gluon_ir.cc:88-140]().

Sources: [python/triton/experimental/gluon/language/_semantic.py:100-108](), [python/src/gluon_ir.cc:88-140](), [python/test/gluon/test_frontend.py:34-46]()

## Core Language Features and Type System

The Gluon frontend introduces `distributed_type` as the primary tensor abstraction, combining tensor shape information with explicit memory layout specifications (`BlockedLayout`, `SliceLayout`, `DistributedLinearLayout`) [python/triton/experimental/gluon/language/_core.py:79-80](), [python/triton/experimental/gluon/language/_layouts.py:60-200](). 

For full details on layouts, linear layout abstractions, and memory descriptors (`shared_memory_descriptor`, `tensor_memory_descriptor`), see [Gluon Type System and Memory Descriptors](#2.6.1).

Sources: [python/triton/experimental/gluon/language/_core.py:79-80](), [python/triton/experimental/gluon/language/_layouts.py:60-200]()

## Hardware-Specific Operations

Gluon provides direct access to architecture-specific capabilities for Hopper, Blackwell, and AMD CDNA/RDNA targets:

* **Hopper (`sm_90`)**: APIs for TMA asynchronous copy, `warpgroup_mma`, `mbarrier`, and multi-CTA cluster launch control [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:4-23]()
* **Blackwell (`sm_100`)**: APIs for `tcgen05_mma`, `tcgen05_mma_scaled`, TMEM allocation, and asynchronous commitments [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:22-48]()
* **AMD (CDNA/RDNA)**: APIs for MFMA/WMMA scaled operations, buffer loads/stores, direct-to-LDS async copy, TDM, and warp-pipeline patterns [python/test/gluon/test_frontend.py:17-25]()

For complete API documentation and usage patterns, see [Hardware-Specific Operations (Hopper, Blackwell)](#2.6.2) and [AMD Hardware-Specific Gluon Operations (CDNA/RDNA)](#2.6.3).

Sources: [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:4-23](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:22-48](), [python/test/gluon/test_frontend.py:17-25]()

---

### Child Pages
- [Gluon Type System and Memory Descriptors](#2.6.1)
- [Hardware-Specific Operations (Hopper, Blackwell)](#2.6.2)
- [AMD Hardware-Specific Gluon Operations (CDNA/RDNA)](#2.6.3)

---

# Page: Gluon Type System and Memory Descriptors

# Gluon Type System and Memory Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/Gluon/IR/CMakeLists.txt](include/triton/Dialect/Gluon/IR/CMakeLists.txt)
- [include/triton/Dialect/Gluon/IR/Dialect.h](include/triton/Dialect/Gluon/IR/Dialect.h)
- [include/triton/Dialect/Gluon/IR/GluonOps.td](include/triton/Dialect/Gluon/IR/GluonOps.td)
- [include/triton/Dialect/Triton/IR/Traits.h](include/triton/Dialect/Triton/IR/Traits.h)
- [include/triton/Dialect/Triton/IR/TritonInterfaces.td](include/triton/Dialect/Triton/IR/TritonInterfaces.td)
- [lib/Dialect/Gluon/IR/CMakeLists.txt](lib/Dialect/Gluon/IR/CMakeLists.txt)
- [lib/Dialect/Gluon/Transforms/InferLayoutUtils.cpp](lib/Dialect/Gluon/Transforms/InferLayoutUtils.cpp)
- [lib/Dialect/Gluon/Transforms/ResolveAutoEncodings.cpp](lib/Dialect/Gluon/Transforms/ResolveAutoEncodings.cpp)
- [lib/Dialect/Triton/IR/Traits.cpp](lib/Dialect/Triton/IR/Traits.cpp)
- [python/src/gluon_ir.cc](python/src/gluon_ir.cc)
- [python/test/gluon/test_core.py](python/test/gluon/test_core.py)
- [python/test/gluon/test_frontend.py](python/test/gluon/test_frontend.py)
- [python/test/gluon/test_lowerings.py](python/test/gluon/test_lowerings.py)
- [python/triton/experimental/gluon/language/__init__.py](python/triton/experimental/gluon/language/__init__.py)
- [python/triton/experimental/gluon/language/_core.py](python/triton/experimental/gluon/language/_core.py)
- [python/triton/experimental/gluon/language/_layouts.py](python/triton/experimental/gluon/language/_layouts.py)
- [python/triton/experimental/gluon/language/_semantic.py](python/triton/experimental/gluon/language/_semantic.py)
- [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py](python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py)
- [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py](python/triton/experimental/gluon/language/nvidia/hopper/__init__.py)
- [test/Gluon/auto_encoding.mlir](test/Gluon/auto_encoding.mlir)
- [test/Gluon/invalid_auto_encoding.mlir](test/Gluon/invalid_auto_encoding.mlir)

</details>



## Purpose and Scope

This page documents the Gluon type system and memory descriptor abstractions used in the experimental Gluon frontend. Gluon extends Triton's type system with hardware-aware types that explicitly model distributed tensors and GPU memory hierarchies (shared memory, tensor memory). These types enable fine-grained control over data layout and memory placement.

For information about Gluon's layout system (`BlockedLayout`, `NVMMASharedLayout`, etc.), see [Layout Encoding Attributes](). For hardware-specific operations using these descriptors, see [Hardware-Specific Operations (Hopper, Blackwell)]().

---

## Type System Overview

Gluon introduces three primary memory-aware types that extend Triton's base type system:

Diagram: Gluon Type Hierarchy
```mermaid
graph TB
    subgraph "Base Types"
        dtype["dtype"]
        base_type["base_type"]
    end
    
    subgraph "Gluon Types"
        distributed["distributed_type"]
        shared_desc["shared_memory_descriptor_type"]
        tmem_desc["tensor_memory_descriptor_type"]
    end
    
    subgraph "Layout System"
        dist_layout["DistributedLayout"]
        shared_layout["SharedLayout"]
        tmem_layout["TensorMemoryLayout"]
    end
    
    dtype --> distributed
    base_type --> shared_desc
    base_type --> tmem_desc
    
    distributed --> dist_layout
    shared_desc --> shared_layout
    tmem_desc --> tmem_layout
    
    style distributed fill:none
    style shared_desc fill:none
    style tmem_desc fill:none
```

Sources: [python/triton/experimental/gluon/language/_core.py:151-221](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:126-182]()

---

## Distributed Type

### Definition and Purpose

The `distributed_type` represents a tensor that is distributed across GPU threads, warps, and CTAs according to a specific layout. It is the primary type for computational tensors in Gluon kernels.

Diagram: Distributed Type and Layout Class Hierarchy
```mermaid
classDiagram
    class distributed_type {
        +dtype element_ty
        +List~int~ shape
        +DistributedLayout layout
        +to_ir(builder) Type
        +mangle() str
        +with_element_ty(scalar_ty) block_type
    }
    
    class DistributedLayout {
        <<interface>>
        +rank property
        +_to_ir(builder)
        +mangle()
    }
    
    class BlockedLayout {
        +List~int~ size_per_thread
        +List~int~ threads_per_warp
        +List~int~ warps_per_cta
        +List~int~ order
        +List~List~int~~ cga_layout
    }
    
    class NVMMADistributedLayout {
        +List~int~ version
        +List~int~ warps_per_cta
        +List~int~ instr_shape
    }
    
    distributed_type --> DistributedLayout
    DistributedLayout <|-- BlockedLayout
    DistributedLayout <|-- NVMMADistributedLayout
```

Sources: [python/triton/experimental/gluon/language/_core.py:151-183](), [python/triton/experimental/gluon/language/_layouts.py:11-120]()

### Construction and Usage

Distributed types are constructed by specifying element type, shape, and layout. Gluon validates that the layout rank matches the tensor rank (unless using `AutoLayout` or `CoalescedLayout`).

```python
# Example from test_frontend.py
layout = ttgl.BlockedLayout(
    size_per_thread=[1],
    threads_per_warp=[32],
    warps_per_cta=[4],
    order=[0]
)
tensor_type = ttgl.distributed_type(ttgl.int32, [128], layout)
```

**Key Properties:**
- `element_ty`: Scalar data type (e.g., `float16`, `int32`).
- `shape`: Tensor dimensions as a list of integers.
- `layout`: A `DistributedLayout` instance describing thread-to-data mapping.
- `cga_layout`: Describes how CTAs tile dimensions in a Cluster Grid Array (CGA).

Sources: [python/triton/experimental/gluon/language/_core.py:151-183](), [python/test/gluon/test_frontend.py:38-46]()

### MLIR Lowering

The `distributed_type` lowers to MLIR's `RankedTensorType` with encoding attributes via `GluonOpBuilder::get_distributed_ty`.

Diagram: Distributed Type Lowering Flow
```mermaid
graph LR
    py["Python: distributed_type"]
    ir["GluonOpBuilder: get_distributed_ty"]
    mlir["MLIR: tensor<128x128xf16, #ttg.blocked>"]
    
    py --> ir
    ir --> mlir
```

Sources: [python/src/gluon_ir.cc:88-140](), [python/triton/experimental/gluon/language/_core.py:151-183]()

---

## Shared Memory Descriptors

### Overview

Shared memory descriptors (`shared_memory_descriptor`) are handles to shared memory allocations with associated layout information. They enable explicit management of shared memory with operations like loading, storing, slicing, and indexing.

Diagram: Shared Memory Descriptor Architecture
```mermaid
graph TB
    subgraph "Python Type System"
        smd_type["shared_memory_descriptor_type"]
        smd_value["shared_memory_descriptor"]
    end
    
    subgraph "MLIR Type System"
        memdesc["!ttg.memdesc"]
    end
    
    subgraph "Operations"
        load["load"]
        store["store"]
        slice["slice"]
        index["index"]
        permute["permute"]
        reshape["reshape"]
    end
    
    smd_type --> smd_value
    smd_value --> memdesc
    smd_value --> load
    smd_value --> store
    smd_value --> slice
    smd_value --> index
    smd_value --> permute
    smd_value --> reshape
```

Sources: [python/triton/experimental/gluon/language/_core.py:185-406]()

### Type Structure

The `shared_memory_descriptor_type` contains:

| Field | Description |
|-------|-------------|
| `element_ty` | Scalar element type (e.g., `float16`, `int32`) |
| `shape` | Logical shape of the memory region |
| `layout` | `SharedLayout` instance (e.g., `NVMMASharedLayout`, `SwizzledSharedLayout`, `SharedLinearLayout`) |
| `alloc_shape` | Actual allocated shape (may differ from logical shape for subviews) |

Sources: [python/triton/experimental/gluon/language/_core.py:185-221]()

### Allocation and Initialization

Shared memory is allocated using `allocate_shared_memory`. This generates a `ttg.local_alloc` operation in MLIR.

```python
# From test_core.py
smem = ttgl.allocate_shared_memory(ttgl.float32, [BLOCK_N, BLOCK_M], smem_layout)
```

Sources: [python/triton/experimental/gluon/language/_semantic.py:99-162](), [python/test/gluon/test_core.py:111-112]()

### Memory Operations

#### Load and Store

Loading from shared memory converts it to a distributed tensor, while storing writes a distributed tensor to shared memory.

```python
# Load into registers with a specific layout
result = smem.load(dst_layout)

# Store distributed tensor into shared memory
smem.store(transposed)
```

Sources: [python/triton/experimental/gluon/language/_core.py:259-280](), [python/test/gluon/test_core.py:104-112]()

### Subview Operations

Shared memory descriptors support creating subviews without copying data. These generate MLIR ops like `ttg.memdesc_subslice`, `ttg.memdesc_index`, and `ttg.memdesc_trans`.

| Operation | Description |
|-----------|-------------|
| `slice(start, length, dim)` | Create a slice along dimension `dim`. |
| `index(idx)` | Index the first dimension. |
| `permute(order)` | Permute dimensions (transposition). |
| `reshape(shape)` | Reshape to new logical shape. |

Sources: [python/triton/experimental/gluon/language/_core.py:321-399]()

---

## Tensor Memory Descriptors (Blackwell)

### Architecture-Specific Type

Tensor memory descriptors (`tensor_memory_descriptor`) are Blackwell-specific types for accessing on-chip tensor memory (TMEM). They follow a similar pattern to shared memory descriptors but with different layout constraints.

Diagram: Tensor Memory Descriptor Architecture
```mermaid
graph TB
    subgraph "Tensor Memory System"
        tmd_type["tensor_memory_descriptor_type"]
        tmd_value["tensor_memory_descriptor"]
        
        tmem_layout["TensorMemoryLayout"]
        scales_layout["TensorMemoryScalesLayout"]
    end
    
    subgraph "Operations"
        alloc["allocate_tensor_memory"]
        load["load"]
        load_min["load_min"]
        load_max["load_max"]
        store["store"]
    end
    
    tmem_layout --> tmd_type
    scales_layout --> tmd_type
    tmd_type --> tmd_value
    
    alloc --> tmd_value
    tmd_value --> load
    tmd_value --> load_min
    tmd_value --> load_max
    tmd_value --> store
```

Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:126-372]()

### TensorMemoryLayout

The `TensorMemoryLayout` class defines how data is organized in TMEM:

| Field | Description |
|-------|-------------|
| `block` | `(M, N)` tuple defining tile size per CTA. |
| `col_stride` | Stride between adjacent columns. |
| `cga_layout` | CGA layout bases for multi-CTA access. |
| `fp4_padded` | Whether operand A uses padded MMAv5 FP4 layout. |

Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:126-159]()

### Allocation and Operations

Tensor memory is allocated with `allocate_tensor_memory`:

```python
# From test_lowerings.py
tmem = allocate_tensor_memory(
    element_ty=ttgl.float32,
    shape=[128, 128],
    layout=tmem_layout
)
```

**Reduction Loads:** TMEM supports load operations with built-in reduction (MIN/MAX) along the N-dimension, returning both the result tensor and the reduced values.

Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:222-304](), [python/test/gluon/test_lowerings.py:11-12]()

---

## Type Construction in IR

### GluonOpBuilder Interface

The `GluonOpBuilder` class in the C++ bindings provides methods to construct Gluon types and lower them to MLIR. It extends the standard `TritonOpBuilder`.

Diagram: GluonOpBuilder Class Inheritance
```mermaid
classDiagram
    class GluonOpBuilder {
        +get_distributed_ty(element_ty, shape, layout) Type
        +get_shared_mem_desc_ty(element_ty, shape, layout, alloc_shape) Type
        +get_tensor_mem_desc_ty(element_ty, shape, layout, alloc_shape) Type
        +get_blocked_layout(...) Attribute
        +get_nvmma_shared_layout(...) Attribute
        +get_tensor_memory_layout(...) Attribute
    }
    
    class TritonOpBuilder {
        <<parent>>
    }
    
    TritonOpBuilder <|-- GluonOpBuilder
```

Sources: [python/src/gluon_ir.cc:88-140]()

### Type Verification

The builder uses MLIR's `getChecked` pattern to validate types during construction. Error messages from the MLIR verifiers are intercepted and thrown as C++ exceptions, which propagate back to the Python frontend.

Sources: [python/src/gluon_ir.cc:97-130]()

---

## Integration with Semantic Analysis

### Type Checking Flow

The `GluonSemantic` class performs semantic analysis and type checking during code generation, ensuring that operations maintain layout consistency.

Diagram: GluonSemantic Verification Flow
```mermaid
graph TB
    codegen["CodeGenerator"]
    semantic["GluonSemantic"]
    builder["GluonOpBuilder"]
    
    check_alloc["allocate_shared"]
    check_load["shared_load"]
    check_store["shared_store"]
    
    codegen --> semantic
    semantic --> builder
    
    semantic --> check_alloc
    semantic --> check_load
    semantic --> check_store
```

Sources: [python/triton/experimental/gluon/language/_semantic.py:99-162]()

### Validation Examples

The semantic analyzer enforces shape and type matching:

```python
# Shared store validation
def shared_store(self, mem_desc, value):
    _check(value.shape == mem_desc.shape,
           lambda: f"source shape {value.shape} and destination shape {mem_desc.shape} must match")
    _check(value.dtype == mem_desc.dtype,
           lambda: f"source dtype {value.dtype} and destination dtype {mem_desc.dtype} must match")
```

Sources: [python/triton/experimental/gluon/language/_semantic.py:269-275]()

---

## Bidirectional Layout Mapping

Gluon provides a bidirectional mapping between Python layout objects and MLIR encoding attributes.

| MLIR Encoding | Python Layout Class |
|---------------|---------------------|
| `ttg::BlockedEncodingAttr` | `BlockedLayout` |
| `ttg::SliceEncodingAttr` | `SliceLayout` |
| `ttg::LinearEncodingAttr` | `DistributedLinearLayout` |
| `ttg::NVMMASharedEncodingAttr` | `NVMMASharedLayout` |
| `ttng::TensorMemoryEncodingAttr` | `TensorMemoryLayout` |
| `ttag::AMDMFMAEncodingAttr` | `AMDMFMALayout` |

Sources: [python/src/gluon_ir.cc:142-160](), [python/src/gluon_ir.cc:195-295]()

---

## Type Mangling

Each Gluon type implements a `mangle()` method to generate unique string representations for function name mangling, allowing the compiler to specialize kernels based on specific layouts and memory types.

```python
# Example: shared_memory_descriptor_mangling
def mangle(self) -> str:
    shape_str = "_".join([str(s) for s in self.shape])
    alloc_shape_str = "_".join([str(s) for s in self.alloc_shape])
    return f"MD{self.element_ty.mangle()}S{shape_str}SL{self.layout.mangle()}LAS{alloc_shape_str}ASMD"
```

Sources: [python/triton/experimental/gluon/language/_core.py:170-174](), [python/triton/experimental/gluon/language/_core.py:217-221]()

---

# Page: Hardware-Specific Operations (Hopper, Blackwell)

# Hardware-Specific Operations (Hopper, Blackwell)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/gluon/03-matmul-multicta.py](python/examples/gluon/03-matmul-multicta.py)
- [python/examples/gluon/04-2cta-block-scale-matmul.py](python/examples/gluon/04-2cta-block-scale-matmul.py)
- [python/src/gluon_ir.cc](python/src/gluon_ir.cc)
- [python/test/gluon/test_core.py](python/test/gluon/test_core.py)
- [python/test/gluon/test_frontend.py](python/test/gluon/test_frontend.py)
- [python/test/gluon/test_lowerings.py](python/test/gluon/test_lowerings.py)
- [python/triton/experimental/gluon/language/__init__.py](python/triton/experimental/gluon/language/__init__.py)
- [python/triton/experimental/gluon/language/_core.py](python/triton/experimental/gluon/language/_core.py)
- [python/triton/experimental/gluon/language/_layouts.py](python/triton/experimental/gluon/language/_layouts.py)
- [python/triton/experimental/gluon/language/_semantic.py](python/triton/experimental/gluon/language/_semantic.py)
- [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py](python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py)
- [python/triton/experimental/gluon/language/nvidia/blackwell/clc.py](python/triton/experimental/gluon/language/nvidia/blackwell/clc.py)
- [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py](python/triton/experimental/gluon/language/nvidia/hopper/__init__.py)
- [python/tutorials/gluon/12-cluster-launch-control.py](python/tutorials/gluon/12-cluster-launch-control.py)
- [python/tutorials/gluon/14-multicta.py](python/tutorials/gluon/14-multicta.py)
- [test/Conversion/clc_to_llvm.mlir](test/Conversion/clc_to_llvm.mlir)
- [test/Conversion/tma_multicast_to_llvm.mlir](test/Conversion/tma_multicast_to_llvm.mlir)

</details>



## Purpose and Scope

This document describes Gluon's hardware-specific APIs for NVIDIA Hopper (SM90) and Blackwell (SM100) GPU architectures. These APIs provide direct access to advanced hardware features including TMA (Tensor Memory Accelerator), TMEM (Tensor Memory), TCGen5 (Tensor Core Generation 5), and enhanced synchronization primitives like mbarriers and Cluster Launch Control (CLC).

For general Gluon type system and memory descriptors, see [Gluon Type System and Memory Descriptors](#2.6.1). For backend-specific compilation and code generation, see [NVIDIA CUDA Backend](#5.6).

Sources: [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:1-23](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:1-45]()

---

## Architecture Feature Overview

The following diagram maps high-level hardware features to their corresponding Gluon API entities across architecture generations, bridging architectural concepts to code symbols.

### Feature Mapping and Code Entity Space Diagram
```mermaid
graph TB
    subgraph "AmpereBackend[SM80+]"
        A1["async_copy<br/>triton.experimental.gluon.language.nvidia.ampere.async_copy"]
        A2["mbarrier<br/>ampere.mbarrier"]
        A3["mma_v2<br/>ampere.mma_v2"]
    end
    
    subgraph "HopperBackend[SM90]"
        H1["tma<br/>hopper.tma"]
        H2["warpgroup_mma<br/>hopper.warpgroup_mma"]
        H3["mbarrier.expect<br/>hopper.mbarrier"]
        H4["fence_async_shared<br/>hopper.fence_async_shared"]
        H5["cluster<br/>hopper.cluster"]
    end
    
    subgraph "BlackwellBackend[SM100]"
        B1["allocate_tensor_memory<br/>blackwell.allocate_tensor_memory"]
        B2["tcgen05_mma<br/>blackwell.tcgen05_mma"]
        B3["tcgen05_mma_scaled<br/>blackwell.tcgen05_mma_scaled"]
        B4["tcgen05_commit<br/>blackwell.tcgen05_commit"]
        B5["TensorMemoryLayout<br/>blackwell.TensorMemoryLayout"]
        B6["clc<br/>blackwell.clc"]
    end
    
    A1 --> H1
    A2 --> H3
    A3 --> H2
    H1 --> B1
    H2 --> B2
    H3 --> B4
    H5 --> B6
```
Sources: [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:11-21](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:21-35](), [python/test/gluon/test_core.py:31-49]()

---

## Hopper Architecture Support

### TMA (Tensor Memory Accelerator)

TMA enables efficient bulk data transfers between global memory and shared memory using hardware-managed descriptors. The API is located in `triton.experimental.gluon.language.nvidia.hopper.tma`.

#### TMA Operations

| Operation | Description | Synchronization |
|-----------|-------------|-----------------|
| `tma.async_copy_global_to_shared` | Copy from global to shared memory | MBarrier-driven |
| `tma.async_copy_shared_to_global` | Copy from shared to global memory | `tma.store_wait()` |
| `tma.make_tensor_descriptor` | Create device-side descriptor | Immediate |
| `tma.store_wait` | Wait for TMA stores to complete | Blocking |

Sources: [python/triton/experimental/gluon/language/nvidia/hopper/tma.py:12-31](), [python/test/gluon/test_core.py:87-111]()

#### TMA Descriptor Creation

TMA descriptors can be created on the host (for kernel arguments) or dynamically on the device.

**Host-side creation** (via `TensorDescriptor`):
```python
# Example from test_core.py
desc = gluon.nvidia.hopper.TensorDescriptor.from_tensor(
    tensor,                  # PyTorch tensor
    [16, 16],               # Block shape
    layout                  # Shared memory layout
)
```
[python/test/gluon/test_core.py:45-46](), [python/test/gluon/test_core.py:12-12]()

**Device-side creation** (via `tma.make_tensor_descriptor`):
```python
input_desc = tma.make_tensor_descriptor(
    input_ptr,
    shape=[XBLOCK, XBLOCK],
    strides=[XBLOCK, 1],
    block_shape=[XBLOCK, XBLOCK],
    layout=smem_layout,
)
```
Sources: [python/triton/experimental/gluon/language/nvidia/hopper/tma.py:30-30](), [python/test/gluon/test_core.py:326-334]()

### Warpgroup MMA Operations

Hopper introduces `warpgroup_mma` which executes Tensor Core operations at the warpgroup level (128 threads) asynchronously.

| Function | Purpose | Returns |
|----------|---------|---------|
| `warpgroup_mma` | Perform warpgroup MMA | `tensor` (sync) or `warpgroup_mma_accumulator` (async) |
| `warpgroup_mma_wait` | Wait for async MMA completion | Updated tensors |
| `warpgroup_mma_init` | Convert tensor to accumulator | `warpgroup_mma_accumulator` |

Sources: [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:98-149](), [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:153-171]()

---

## Blackwell Architecture Support

### Tensor Memory (TMEM)

Blackwell introduces Tensor Memory (TMEM), a dedicated on-chip memory for matrix multiplication accumulators and scaling factors.

#### TMEM Data Flow and Code Entity Interaction
```mermaid
graph LR
    subgraph "GlobalMemory"
        GM["Global Tensors & Scales"]
    end
    subgraph "SharedMemory"
        SM["tma.async_copy_global_to_shared"]
    end
    subgraph "TensorMemory"
        TM_ACC["allocate_tensor_memory"]
        TM_SCALE["TensorMemoryScalesLayout"]
    end
    subgraph "Registers"
        REG["tensor.store / convert_layout"]
    end

    GM --"tma.async_copy"--> SM
    GM --"TMA Load Scales"--> TM_SCALE
    SM --"tcgen05_mma"--> TM_ACC
    TM_SCALE --"tcgen05_mma_scaled"--> TM_ACC
    TM_ACC --"tmem_load / inline_asm"--> REG
```
Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:39-60](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:207-240](), [python/test/gluon/test_core.py:66-73]()

#### TMEM Allocation and Layout
TMEM is allocated using `allocate_tensor_memory`. It requires a `TensorMemoryLayout` which defines block dimensions and CTA distribution.

```python
# From test_frontend.py and test_core.py
tmem_layout = TensorMemoryLayout(block=[128, 128], col_stride=1)
acc_tmem = allocate_tensor_memory(ttgl.float32, [128, 128], tmem_layout)
```
Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:128-150](), [python/test/gluon/test_core.py:103-103]()

### TCGen5 MMA Operations

TCGen5 is the Blackwell Tensor Core engine. It supports standard MMA and hardware-accelerated FP8 scaling.

| Operation | Description |
|-----------|-------------|
| `tcgen05_mma` | Standard MMA using TMEM accumulators. |
| `tcgen05_mma_scaled` | MMA with hardware-applied FP8 scales from TMEM. |
| `tcgen05_commit` | Synchronizes multicast descriptors across CTAs. |
| `tcgen05_copy` | Direct TMEM-to-TMEM copy. |

Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:361-385](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:417-452](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:485-502]()

### Cluster Launch Control (CLC)

CLC provides hardware-accelerated tile scheduling and synchronization across CTA clusters.

```python
# From 03-matmul-multicta.py
clc_sched = clc.ClcTileSchedulerConsumer(
    clc_result_buffers=smem_clc_results,
    clc_barriers=smem_clc_barriers,
    ...
)
```
Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/clc.py:12-30](), [python/examples/gluon/03-matmul-multicta.py:191-205]()

---

## Synchronization and Barriers

### MBarrier Operations

MBarriers are the primary synchronization primitive for asynchronous operations (TMA, CP.ASYNC).

```mermaid
sequenceDiagram
    participant T as Thread[tl_core]
    participant B as MBarrier[mbarrier.init]
    participant H as Hardware[tma.async_copy]

    T->>B: mbarrier.init(count=1)
    T->>B: mbarrier.expect(bytes=1024)
    T->>H: tma.async_copy(..., barrier=B)
    Note over H: Transferring data asynchronously...
    H-->>B: signal completion
    T->>B: mbarrier.wait(phase=0)
    Note over T: Data visible in shared memory
```
Sources: [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:19-47](), [python/test/gluon/test_core.py:154-158]()

#### MBarrier API Summary
- `mbarrier.init`: Initializes the arrival count. [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:19-23]()
- `mbarrier.expect`: Increments the transaction tracking for TMA. [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:26-31]()
- `mbarrier.arrive`: Manual arrival at the barrier. [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:34-39]()
- `mbarrier.wait`: Blocks until the barrier reaches the specified phase. [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:42-47]()

### Fence Operations
- `fence_async_shared`: Ensures that previous asynchronous shared memory operations are visible. [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:30-38]()
- `fence_init_release_cluster`: Specifically used for cluster-wide barrier initialization. [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:49-51]()

Sources: [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:30-38](), [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:49-51]()

---

# Page: AMD Hardware-Specific Gluon Operations (CDNA/RDNA)

# AMD Hardware-Specific Gluon Operations (CDNA/RDNA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/triton/experimental/gluon/language/amd/__init__.py](python/triton/experimental/gluon/language/amd/__init__.py)
- [python/triton/experimental/gluon/language/amd/_layouts.py](python/triton/experimental/gluon/language/amd/_layouts.py)
- [python/triton/experimental/gluon/language/amd/_ops.py](python/triton/experimental/gluon/language/amd/_ops.py)
- [python/triton/experimental/gluon/language/amd/cdna3/__init__.py](python/triton/experimental/gluon/language/amd/cdna3/__init__.py)
- [python/triton/experimental/gluon/language/amd/cdna4/__init__.py](python/triton/experimental/gluon/language/amd/cdna4/__init__.py)
- [python/triton/experimental/gluon/language/amd/cdna4/async_copy.py](python/triton/experimental/gluon/language/amd/cdna4/async_copy.py)
- [python/triton/experimental/gluon/language/amd/cdna5/__init__.py](python/triton/experimental/gluon/language/amd/cdna5/__init__.py)
- [python/triton/experimental/gluon/language/amd/cdna5/_layouts.py](python/triton/experimental/gluon/language/amd/cdna5/_layouts.py)
- [python/triton/experimental/gluon/language/amd/cdna5/async_copy.py](python/triton/experimental/gluon/language/amd/cdna5/async_copy.py)
- [python/triton/experimental/gluon/language/amd/cdna5/cluster.py](python/triton/experimental/gluon/language/amd/cdna5/cluster.py)
- [python/triton/experimental/gluon/language/amd/cdna5/mbarrier.py](python/triton/experimental/gluon/language/amd/cdna5/mbarrier.py)
- [python/triton/experimental/gluon/language/amd/cdna5/tdm.py](python/triton/experimental/gluon/language/amd/cdna5/tdm.py)
- [python/triton/experimental/gluon/language/amd/rdna3/__init__.py](python/triton/experimental/gluon/language/amd/rdna3/__init__.py)
- [python/triton/experimental/gluon/language/amd/rdna4/__init__.py](python/triton/experimental/gluon/language/amd/rdna4/__init__.py)
- [python/triton/experimental/gluon/language/amd/warp_pipeline.py](python/triton/experimental/gluon/language/amd/warp_pipeline.py)
- [python/triton/experimental/gluon/language/nvidia/ampere/async_copy.py](python/triton/experimental/gluon/language/nvidia/ampere/async_copy.py)
- [python/triton/experimental/gluon/language/nvidia/ampere/mbarrier.py](python/triton/experimental/gluon/language/nvidia/ampere/mbarrier.py)
- [test/TritonGPU/amd/amd-convert-warp-pipeline.mlir](test/TritonGPU/amd/amd-convert-warp-pipeline.mlir)
- [test/TritonGPU/amd/amd-warp-pipeline.mlir](test/TritonGPU/amd/amd-warp-pipeline.mlir)
- [third_party/amd/include/Dialect/TritonAMDGPU/IR/Dialect.h](third_party/amd/include/Dialect/TritonAMDGPU/IR/Dialect.h)
- [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertWarpPipeline.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/ConvertWarpPipeline.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/WarpPipeliner.cpp](third_party/amd/lib/TritonAMDGPUTransforms/WarpPipeliner.cpp)
- [third_party/amd/python/test/test_gluon_cdna5.py](third_party/amd/python/test/test_gluon_cdna5.py)

</details>



This page documents the hardware-specific APIs and IR components within the Gluon frontend targeted at AMD's CDNA (Matrix Core) and RDNA (Graphics/WMMA) architectures. These operations provide explicit control over scaled matrix multiplication, asynchronous memory movement, and architecture-specific synchronization primitives across CDNA3/4/5 and RDNA3/4/GFX1250 hardware.

---

## Matrix Multiplication Acceleration (MFMA and WMMA)

Triton supports two primary hardware accelerators on AMD GPUs: **MFMA** (Matrix Fused Multiply-Add) for CDNA architectures and **WMMA** (Wavefront Matrix Multiply-Add) for RDNA and GFX1250 architectures.

### MFMA Layouts and Scaled Operations (CDNA)
The `AMDMFMALayout` class represents the distribution of matrix elements across registers for CDNA hardware `[python/triton/experimental/gluon/language/amd/_layouts.py:16-37]()`. It supports versions 1 through 4 (targeting GFX908 to GFX950).

On CDNA4 (GFX950), Gluon introduces `mfma_scaled` to support OCP Microscaling Formats (MX) `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:28-51]()`. This allows multiplying tensors of types such as `e2m1` (FP4), `e4m3` (FP8), and `e5m2` (BF8) with associated scale factors.

Key scaling utilities include:
*   **`get_mfma_scale_layout`**: Computes the required register distribution for scale tensors to match the dot operand layout `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:110-128]()`.
*   **`scaled_upcast`**: Folds raw E8M0 scale payloads into an upcast operation, converting them to the internal format expected by CDNA4 hardware `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:70-86]()`.

Sources: `[python/triton/experimental/gluon/language/amd/_layouts.py:16-37]()`, `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:28-128]()`.

### WMMA Operations (RDNA/GFX1250)
The `AMDWMMALayout` targets RDNA3, RDNA4, and the GFX1250 architecture `[python/triton/experimental/gluon/language/amd/_layouts.py:110-128]()`. GFX1250 specifically introduces version 3 WMMA, which supports larger instruction shapes like 16x16x128 for packed 4-bit types `[python/triton/experimental/gluon/language/amd/cdna5/__init__.py:76-90]()`.

Sources: `[python/triton/experimental/gluon/language/amd/_layouts.py:110-128]()`, `[python/triton/experimental/gluon/language/amd/cdna5/__init__.py:76-90]()`.

### Hardware Intrinsic Selection
The compiler maps high-level `tt.dot` or `tt.dot_scaled` operations to specific hardware intrinsics based on the target ISA and operand types:
*   **MFMA Selection**: `chooseMfmaInstruction` selects the appropriate `MfmaIntrinsic` based on the CDNA version and tensor shapes (e.g., 32x32, 16x16, or asymmetric 64x4) `[third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:173-196]()`.
*   **WMMA Selection**: The `WmmaDatabase` maintains a mapping of architecture versions to LLVM intrinsics (e.g., `llvm.amdgcn.wmma.f32.16x16x16.f16`) `[third_party/amd/lib/TritonAMDGPUTransforms/WmmaGroup.cpp:34-106]()`.

#### Diagram: Dot Acceleration Strategy
"Natural Language Space" to "Code Entity Space" mapping for Matmul acceleration.

```mermaid
graph TD
    subgraph "Python / Gluon"
        A["mfma_scaled() / dot()"] 
    end

    subgraph "TTGIR Transforms"
        B["AccelerateAMDMatmul Pass"]
        C["chooseMfmaInstruction()"]
        D["WmmaDatabase::get()"]
    end

    subgraph "LLVM Backend"
        E["DotOpMFMAConversionHelper"]
        F["DotOpWMMAConversionHelper"]
    end

    A --> B
    B --> C
    B --> D
    C -- "CDNA" --> E
    D -- "RDNA" --> F
    E -- "ROCDL Dialect" --> G["v_mfma_..."]
    F -- "ROCDL Dialect" --> H["v_wmma_..."]
```
Sources: `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:28-51]()`, `[third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:173-196]()`, `[third_party/amd/lib/TritonAMDGPUTransforms/WmmaGroup.cpp:34-45]()`.

---

## Memory Operations and Buffer APIs

AMD-specific memory operations in Gluon optimize for GCN/CDNA's buffer resource model and Local Data Share (LDS).

### Buffer Load/Store and Atomics
Gluon provides `buffer_load`, `buffer_store`, and various `buffer_atomic_*` operations `[python/triton/experimental/gluon/language/amd/cdna3/__init__.py:98-161]()`. Unlike standard pointer-based loads, these use a **base pointer + offset tensor** model.
*   They map directly to `buffer_load`/`buffer_store` in the Triton Dialect `[python/triton/experimental/gluon/language/amd/cdna3/__init__.py:130-161]()`.
*   Supports cache modifiers and specialized atomic operations (e.g., `fadd` on `bf16` specifically for CDNA4) `[python/triton/experimental/gluon/language/amd/cdna3/__init__.py:64-70]()`.

Sources: `[python/triton/experimental/gluon/language/amd/cdna3/__init__.py:64-161]()`.

### Shared Memory Optimization
For CDNA4, Triton includes logic to compute bank-conflict-free shared memory layouts:
*   **`compute_efficient_padded_shared_layout`**: Generates a `PartitionedSharedLayout` that avoids LDS bank conflicts for dot operands by applying specific padding patterns based on the MFMA instruction shape and data type `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:138-158]()`.
*   **`load_shared_fp4_repacked`**: A specialized operation to load M/N-packed FP4 bytes from shared memory into the K-packed register layout required for matrix cores `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:90-99]()`.

Sources: `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:90-99]()`, `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:138-158]()`.

### LDS Transpose (`ds_read_tr`)
On GFX1250 and CDNA4, the hardware supports `ds_read_tr`, which can perform a transpose while loading from LDS to registers. The compiler uses `lowerDsReadTr` to emit these intrinsics (e.g., `llvm.amdgcn.ds.load.tr16.b128`) when the `LinearLayout` conversion matches the hardware's transpose pattern `[third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:48-150]()`.

Sources: `[third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:48-150]()`.

#### Diagram: Memory Data Flow (Global to Register)
Associating hardware instructions with Triton code paths.

```mermaid
graph LR
    subgraph "Global Memory"
        GM["Buffer Descriptor + Offsets"]
    end

    subgraph "LDS (Shared Memory)"
        LDS["Swizzled / Padded Layout"]
    end

    subgraph "Registers (VGPRs)"
        REG["MFMA/WMMA Layout"]
    end

    GM -- "buffer_load" --> REG
    GM -- "async_copy" --> LDS
    LDS -- "ds_read_tr (Transpose Load)" --> REG
    LDS -- "local_load" --> REG
```
Sources: `[python/triton/experimental/gluon/language/amd/cdna3/__init__.py:98-110]()`, `[third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:85-104]()`, `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:14-24]()`.

---

## Synchronization and Warp Patterns

### PartitionedSharedLayout and Warp Pipelines
The `PartitionedSharedLayout` allows splitting shared memory access between different groups of warps. This is used to implement producer-consumer loops where some warps perform global-to-shared copies while others perform shared-to-register MFMA operations. Pipeline stages are lowered using `ConvertWarpPipeline.cpp` and `WarpPipeliner.cpp` `[third_party/amd/lib/TritonAMDGPUToLLVM/ConvertWarpPipeline.cpp:1-120]`, `[third_party/amd/lib/TritonAMDGPUTransforms/WarpPipeliner.cpp:1-100]()`.

Sources: `[third_party/amd/lib/TritonAMDGPUToLLVM/ConvertWarpPipeline.cpp:1-120]()`, `[third_party/amd/lib/TritonAMDGPUTransforms/WarpPipeliner.cpp:1-100]()`.

### CDNA5/GFX1250 Advanced Features
Experimental support for the latest AMD architectures includes:
*   **TDM (Tensor Data Movement)**: Specialized hardware for moving matrix data across tensor memory structures `[python/triton/experimental/gluon/language/amd/cdna5/tdm.py:1-30]()`.
*   **mbarrier**: Hardware-accelerated barriers for asynchronous synchronization across the thread block or clusters `[python/triton/experimental/gluon/language/amd/cdna5/mbarrier.py:1-30]()`.
*   **Cluster Support**: APIs to manage groups of Compute Units (CUs) for multi-CU collaborative kernels `[python/triton/experimental/gluon/language/amd/cdna5/cluster.py:1-22]()`.

Sources: `[python/triton/experimental/gluon/language/amd/cdna5/__init__.py:9-12]()`.

---

## Summary of Supported ISA Features

| Feature | Architecture | Gluon API / IR Attribute |
| :--- | :--- | :--- |
| **MFMA v1-v4** | CDNA 1/2/3/4 | `AMDMFMALayout` `[python/triton/experimental/gluon/language/amd/_layouts.py:16-37]()` |
| **MX Scaled Dot** | CDNA 4 (GFX950) | `mfma_scaled`, `scaled_upcast` `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:28-86]()` |
| **WMMA v1-v3** | RDNA 3/4, GFX1250 | `AMDWMMALayout` `[python/triton/experimental/gluon/language/amd/_layouts.py:110-128]()` |
| **LDS Transpose** | CDNA 4, GFX1250 | `ds_read_tr` (via `ttg.local_load`) `[third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:48-150]()` |
| **Buffer Ops** | All AMD GCN/CDNA | `buffer_load`, `buffer_store`, `buffer_atomic` `[python/triton/experimental/gluon/language/amd/cdna3/__init__.py:98-161]()` |
| **Async Copy** | CDNA 4/5 | `amd.async_copy` `[python/triton/experimental/gluon/language/amd/cdna4/async_copy.py:1-141]()` |

Sources: `[python/triton/experimental/gluon/language/amd/_layouts.py:16-128]()`, `[python/triton/experimental/gluon/language/amd/cdna4/__init__.py:28-86]()`, `[python/triton/experimental/gluon/language/amd/cdna3/__init__.py:98-161]()`, `[python/triton/experimental/gluon/language/amd/cdna4/async_copy.py:1-141]()`, `[third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:48-150]()`.

---

# Page: triton_kernels Reference Library

# triton_kernels Reference Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/test/unit/language/test_mxfp.py](python/test/unit/language/test_mxfp.py)
- [python/triton/tools/mxfp.py](python/triton/tools/mxfp.py)
- [python/triton_kernels/bench/bench_matmul_metadata.py](python/triton_kernels/bench/bench_matmul_metadata.py)
- [python/triton_kernels/bench/bench_mlp.py](python/triton_kernels/bench/bench_mlp.py)
- [python/triton_kernels/bench/bench_utils.py](python/triton_kernels/bench/bench_utils.py)
- [python/triton_kernels/tests/test_distributed.py](python/triton_kernels/tests/test_distributed.py)
- [python/triton_kernels/tests/test_matmul.py](python/triton_kernels/tests/test_matmul.py)
- [python/triton_kernels/tests/test_matmul_details/test_opt_flags_nvidia.py](python/triton_kernels/tests/test_matmul_details/test_opt_flags_nvidia.py)
- [python/triton_kernels/tests/test_matmul_details/test_opt_flags_split_k.py](python/triton_kernels/tests/test_matmul_details/test_opt_flags_split_k.py)
- [python/triton_kernels/tests/test_matmul_metadata.py](python/triton_kernels/tests/test_matmul_metadata.py)
- [python/triton_kernels/tests/test_mxfp.py](python/triton_kernels/tests/test_mxfp.py)
- [python/triton_kernels/tests/test_reduce.py](python/triton_kernels/tests/test_reduce.py)
- [python/triton_kernels/tests/test_tensor.py](python/triton_kernels/tests/test_tensor.py)
- [python/triton_kernels/tests/test_tensor_details/test_layout_blackwell.py](python/triton_kernels/tests/test_tensor_details/test_layout_blackwell.py)
- [python/triton_kernels/tests/test_tensor_details/test_layout_cdna4.py](python/triton_kernels/tests/test_tensor_details/test_layout_cdna4.py)
- [python/triton_kernels/tests/test_tensor_details/test_layout_gfx1250.py](python/triton_kernels/tests/test_tensor_details/test_layout_gfx1250.py)
- [python/triton_kernels/tests/test_tensor_details/test_layout_hopper.py](python/triton_kernels/tests/test_tensor_details/test_layout_hopper.py)
- [python/triton_kernels/tests/test_topk.py](python/triton_kernels/tests/test_topk.py)
- [python/triton_kernels/triton_kernels/distributed.py](python/triton_kernels/triton_kernels/distributed.py)
- [python/triton_kernels/triton_kernels/distributed_details/mesh.py](python/triton_kernels/triton_kernels/distributed_details/mesh.py)
- [python/triton_kernels/triton_kernels/matmul.py](python/triton_kernels/triton_kernels/matmul.py)
- [python/triton_kernels/triton_kernels/matmul_details/_common.py](python/triton_kernels/triton_kernels/matmul_details/_common.py)
- [python/triton_kernels/triton_kernels/matmul_details/_matmul.py](python/triton_kernels/triton_kernels/matmul_details/_matmul.py)
- [python/triton_kernels/triton_kernels/matmul_details/_p_matmul.py](python/triton_kernels/triton_kernels/matmul_details/_p_matmul.py)
- [python/triton_kernels/triton_kernels/matmul_details/opt_flags.py](python/triton_kernels/triton_kernels/matmul_details/opt_flags.py)
- [python/triton_kernels/triton_kernels/matmul_details/opt_flags_details/opt_flags_amd.py](python/triton_kernels/triton_kernels/matmul_details/opt_flags_details/opt_flags_amd.py)
- [python/triton_kernels/triton_kernels/matmul_details/opt_flags_details/opt_flags_nvidia.py](python/triton_kernels/triton_kernels/matmul_details/opt_flags_details/opt_flags_nvidia.py)
- [python/triton_kernels/triton_kernels/numerics_details/mxfp.py](python/triton_kernels/triton_kernels/numerics_details/mxfp.py)
- [python/triton_kernels/triton_kernels/numerics_details/mxfp_details/_downcast_to_mxfp.py](python/triton_kernels/triton_kernels/numerics_details/mxfp_details/_downcast_to_mxfp.py)
- [python/triton_kernels/triton_kernels/numerics_details/mxfp_details/_upcast_from_mxfp.py](python/triton_kernels/triton_kernels/numerics_details/mxfp_details/_upcast_from_mxfp.py)
- [python/triton_kernels/triton_kernels/reduce.py](python/triton_kernels/triton_kernels/reduce.py)
- [python/triton_kernels/triton_kernels/tensor.py](python/triton_kernels/triton_kernels/tensor.py)
- [python/triton_kernels/triton_kernels/tensor_details/bitmatrix.py](python/triton_kernels/triton_kernels/tensor_details/bitmatrix.py)
- [python/triton_kernels/triton_kernels/tensor_details/bitmatrix_details/sum_bitmatrix_rows.py](python/triton_kernels/triton_kernels/tensor_details/bitmatrix_details/sum_bitmatrix_rows.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout.py](python/triton_kernels/triton_kernels/tensor_details/layout.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout_details/base.py](python/triton_kernels/triton_kernels/tensor_details/layout_details/base.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout_details/blackwell_scale.py](python/triton_kernels/triton_kernels/tensor_details/layout_details/blackwell_scale.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout_details/blackwell_value.py](python/triton_kernels/triton_kernels/tensor_details/layout_details/blackwell_value.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout_details/blackwell_value_shuffled.py](python/triton_kernels/triton_kernels/tensor_details/layout_details/blackwell_value_shuffled.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout_details/cdna4_scale.py](python/triton_kernels/triton_kernels/tensor_details/layout_details/cdna4_scale.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout_details/gfx1250_scale.py](python/triton_kernels/triton_kernels/tensor_details/layout_details/gfx1250_scale.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout_details/hopper_scale.py](python/triton_kernels/triton_kernels/tensor_details/layout_details/hopper_scale.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout_details/hopper_value.py](python/triton_kernels/triton_kernels/tensor_details/layout_details/hopper_value.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout_details/strided.py](python/triton_kernels/triton_kernels/tensor_details/layout_details/strided.py)
- [python/triton_kernels/triton_kernels/topk.py](python/triton_kernels/triton_kernels/topk.py)
- [python/triton_kernels/triton_kernels/topk_details/_topk_backward.py](python/triton_kernels/triton_kernels/topk_details/_topk_backward.py)
- [python/triton_kernels/triton_kernels/topk_details/_topk_forward.py](python/triton_kernels/triton_kernels/topk_details/_topk_forward.py)
- [python/tutorials/10-block-scaled-matmul.py](python/tutorials/10-block-scaled-matmul.py)

</details>



## Purpose and Scope

The `triton_kernels` library is a production-grade collection of high-performance kernels and utilities built on top of the Triton compiler. It provides optimized implementations for core deep learning primitives like matrix multiplication (`matmul`), reductions, topk, and distributed operations, with extensive support for advanced hardware features and low-precision numerics (MXFP, FP4).

---

## Library Architecture and Core Entities

The library bridges high-level Python abstractions with low-level Triton JIT kernels [python/triton_kernels/triton_kernels/matmul.py:81-87](). It uses a specialized `Tensor` class that encapsulates hardware-specific layouts and metadata, allowing the kernels to handle complex memory patterns like ragged tensors and swizzled micro-scales.

### Code Entity Mapping

The following diagram shows how the high-level Python API calls map to the underlying kernel implementations and metadata structures.

**API to Kernel Mapping**
```mermaid
graph TD
    subgraph "Python API Space"
        MATMUL["matmul()"]
        REDUCE["reduce()"]
        TOPK["topk()"]
        DIST["convert_dp_to_ep()"]
    end

    subgraph "Logic & Specialization"
        SPEC["SpecializationModule"]
        OPT["OptFlags / make_opt_flags"]
        PREC["PrecisionConfig"]
    end

    subgraph "Kernel Entity Space"
        K_MATMUL["_matmul"]
        K_PMATMUL["_p_matmul"]
        K_REDUCE["_reduce_forward"]
        K_TOPK["_topk_forward"]
    end

    MATMUL --> SPEC
    MATMUL --> OPT
    SPEC --> K_MATMUL
    SPEC --> K_PMATMUL
    REDUCE --> K_REDUCE
    TOPK --> K_TOPK
    DIST --> K_MATMUL
    
    PREC -.-> MATMUL
    OPT -.-> K_MATMUL
```
Sources: [python/triton_kernels/triton_kernels/matmul.py:81-87](), [python/triton_kernels/triton_kernels/matmul.py:24-31](), [python/triton_kernels/triton_kernels/reduce.py:13-13](), [python/triton_kernels/triton_kernels/matmul_details/_matmul.py:41-43]()

---

## Matrix Multiplication (matmul)

The `matmul` implementation in `triton_kernels` is a multi-backend, feature-rich operator supporting standard, ragged, and batched modes.

### Implementation Variants
The library provides two primary JIT kernels for matrix multiplication:
1.  **`_matmul`**: A standard tiled matmul kernel [python/triton_kernels/triton_kernels/matmul_details/_matmul.py:43-110]().
2.  **`_p_matmul`**: A persistent kernel variant designed to minimize launch overhead and improve SM utilization for certain workloads [python/triton_kernels/triton_kernels/matmul_details/_p_matmul.py:62-130]().

### Precision and Numerics
The `PrecisionConfig` class [python/triton_kernels/triton_kernels/matmul.py:123-143]() manages numerical behavior, including:
*   **TF32**: Controlled via `allow_tf32`.
*   **MXFP Support**: Parameters for micro-scaling (`a_mx_scale`, `b_mx_scale`) and block sizes (`a_microblock_size`).
*   **Bitwise Invariance**: `enforce_bitwise_invariance` flag for deterministic results.
*   **Accumulator Scaling**: Managed via `acc_scale` and `flex_ctx` for Flexpoint support [python/triton_kernels/triton_kernels/matmul.py:116-128]().

### Performance Tuning (OptFlags)
Performance is tuned through `OptFlags`, which are determined per-target (NVIDIA/AMD) [python/triton_kernels/triton_kernels/matmul_details/opt_flags.py:21-41](). Key parameters include:
*   `block_m`, `block_n`, `block_k`: Tile dimensions.
*   `num_stages`: Number of pipeline stages for software pipelining.
*   `split_k`: Parallelization factor across the K dimension [python/triton_kernels/triton_kernels/matmul_details/opt_flags_details/opt_flags_nvidia.py:116-127]().
*   `is_persistent`: Boolean to toggle the persistent kernel.
*   `swap_xw`: Heuristic-based or manual control for swapping Activation and Weight roles to optimize for specific shapes [python/triton_kernels/triton_kernels/matmul_details/opt_flags_details/opt_flags_nvidia.py:35-48]().

Sources: [python/triton_kernels/triton_kernels/matmul.py:123-143](), [python/triton_kernels/triton_kernels/matmul_details/opt_flags.py:21-41](), [python/triton_kernels/triton_kernels/matmul_details/opt_flags_details/opt_flags_nvidia.py:116-127]()

---

## MXFP and Low-Precision Numerics

`triton_kernels` provides extensive support for Microscaling Formats (MX), specifically OCP MXFP8 and MXFP4.

### Data Flow for MXFP Quantization
The quantization process involves downcasting values and calculating block-based scales.

**MXFP Quantization Flow**
```mermaid
graph LR
    subgraph "Input Space"
        FP["Tensor (FP16/BF16)"]
    end

    subgraph "Transformation Engine"
        DOWN["downcast_to_mxfp"]
        Q_FN["_quantize_mxfp4_fn"]
    end

    subgraph "Output Space"
        VAL["Packed Values (UINT8)"]
        SCALE["Scales (UINT8/FP8)"]
    end

    FP --> DOWN
    DOWN --> Q_FN
    Q_FN --> VAL
    Q_FN --> SCALE
```
Sources: [python/triton_kernels/triton_kernels/numerics_details/mxfp.py:28-51](), [python/triton_kernels/triton_kernels/numerics_details/mxfp.py:8-9]()

### Key Functions
*   **`downcast_to_mxfp`**: Converts high-precision tensors to MX formats using a specified `microblock_size` (default 32 for MX, 16 for NVFP4) [python/triton_kernels/triton_kernels/numerics_details/mxfp.py:28-37]().
*   **`upcast_from_mxfp`**: Reconstructs high-precision values from packed data and scales [python/triton_kernels/triton_kernels/numerics_details/mxfp.py:95-108]().
*   **`upcast_mxfp4_tile`**: A Triton JIT utility for on-the-fly dequantization within kernels [python/triton_kernels/triton_kernels/numerics_details/mxfp_details/_upcast_from_mxfp.py:1-25]().
*   **`DequantScaleRoundingMode`**: Enum controlling scale calculation logic (`ROUND_UP` for no clipping vs `ROUND_DOWN` for OCP standard) [python/triton_kernels/triton_kernels/numerics_details/mxfp.py:19-26]().

Sources: [python/triton_kernels/triton_kernels/numerics_details/mxfp.py:28-51](), [python/triton_kernels/triton_kernels/numerics_details/mxfp.py:95-108](), [python/triton_kernels/triton_kernels/numerics_details/mxfp_details/_upcast_from_mxfp.py:1-25]()

---

## Hardware-Specific Layouts

The library manages complex memory layouts required by modern GPUs (Hopper, Blackwell, CDNA).

| Layout Class | Description | Hardware Target |
| :--- | :--- | :--- |
| `HopperMXScaleLayout` | Swizzled scales for NVIDIA Hopper TMA. | NVIDIA Hopper [python/triton_kernels/triton_kernels/tensor_details/layout_details/hopper_scale.py:1-20]() |
| `BlackwellMXScaleLayout` | Swizzled scales for NVIDIA Blackwell. | NVIDIA Blackwell [python/triton_kernels/triton_kernels/tensor_details/layout_details/blackwell_scale.py:16-32]() |
| `BlackwellActMXScaleLayout` | Swizzled scales specifically for activations on Blackwell, supporting ragged mode. | NVIDIA Blackwell [python/triton_kernels/triton_kernels/tensor_details/layout_details/blackwell_scale.py:34-53]() |
| `BlackwellMX4ValueShuffledLayout` | Value shuffling for MXFP4 on Blackwell. | NVIDIA Blackwell [python/triton_kernels/triton_kernels/tensor_details/layout_details/blackwell_value_shuffled.py:1-20]() |
| `CDNA4MXScaleLayout` | Scale layout for AMD CDNA4 architecture. | AMD CDNA4 [python/triton_kernels/triton_kernels/tensor_details/layout_details/cdna4_scale.py:1-20]() |

Sources: [python/triton_kernels/triton_kernels/tensor_details/layout_details/blackwell_scale.py:16-53](), [python/triton_kernels/triton_kernels/tensor_details/layout_details/hopper_scale.py:1-20]()

---

## Distributed Operations

The library includes utilities for Expert Parallelism (EP) and Data Parallelism (DP) transformations, often used in Mixture-of-Experts (MoE) models [python/triton_kernels/bench/bench_mlp.py:16-16]().

### Distributed Utilities
*   **`SymmetricMemoryPool`**: Manages memory across a `Mesh` of devices for collective operations [python/triton_kernels/bench/bench_mlp.py:111-120]().
*   **`convert_dp_to_ep`**: Reorders tokens from data-parallel local buffers to expert-parallel buffers based on routing indices [python/triton_kernels/bench/bench_mlp.py:80-82]().
*   **`convert_ep_to_dp`**: Reverses the expert-parallel sorting to return tokens to their original data-parallel order [python/triton_kernels/bench/bench_mlp.py:92-92]().
*   **`Mesh`**: Abstraction for device groups and logical topologies [python/triton_kernels/triton_kernels/distributed_details/mesh.py:1-20]().

Sources: [python/triton_kernels/bench/bench_mlp.py:16-120](), [python/triton_kernels/bench/bench_mlp.py:80-92]()

---

## Reductions and TopK

### Reductions
The `reduce` module provides optimized multi-dimensional reductions [python/triton_kernels/triton_kernels/reduce.py:1-30]().
*   **`OptFlags`**: Controls tiling, `num_warps`, and optimization features [python/triton_kernels/triton_kernels/reduce.py:30-50]().
*   **`PostprocessFn`**: Allows fusing an elementwise function after the reduction [python/triton_kernels/triton_kernels/reduce.py:25-35]().

### TopK
The `topk` kernel is used for routing in MoE models [python/triton_kernels/bench/bench_mlp.py:72-72]().
*   **`all_gather`**: Supports cross-device topk when `all_gather=True` is set, utilizing the `SymmetricMemoryPool` [python/triton_kernels/bench/bench_mlp.py:72-77]().

Sources: [python/triton_kernels/triton_kernels/reduce.py:1-50](), [python/triton_kernels/bench/bench_mlp.py:72-77]()

---

## Specialized Utilities

### Specialization and Closures
The `SpecializationModule` [python/triton_kernels/triton_kernels/specialize.py:1-30] allows for kernel specialization based on static arguments and fused functions. This is heavily used in `matmul` to fuse epilogues and activations [python/triton_kernels/triton_kernels/matmul.py:83-89]().
*   **`ClosureArg`**: Binds Python functions and their arguments to JIT `tl.constexpr` parameters. For `matmul`, these are mapped to `EPILOGUE_FN` and `ACTIVATION_FN` [python/triton_kernels/triton_kernels/matmul.py:85-88]().

### Roofline Analysis
The `roofline` utility [python/triton_kernels/bench/bench_mlp.py:7-7]() provides performance analysis by comparing kernel throughput against hardware limits (compute and bandwidth bound). It is integrated into the benchmarking suite to provide actionable performance feedback.

Sources: [python/triton_kernels/triton_kernels/matmul.py:83-89](), [python/triton_kernels/bench/bench_mlp.py:7-7]()

---

# Page: MLIR Dialects and IR System

# MLIR Dialects and IR System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/Triton/IR/CMakeLists.txt](include/triton/Dialect/Triton/IR/CMakeLists.txt)
- [include/triton/Dialect/Triton/IR/Dialect.h](include/triton/Dialect/Triton/IR/Dialect.h)
- [include/triton/Dialect/Triton/IR/OpInterfaces.h](include/triton/Dialect/Triton/IR/OpInterfaces.h)
- [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td](include/triton/Dialect/Triton/IR/TritonOpInterfaces.td)
- [include/triton/Dialect/Triton/IR/TritonOps.td](include/triton/Dialect/Triton/IR/TritonOps.td)
- [include/triton/Dialect/Triton/IR/TritonTypeInterfaces.td](include/triton/Dialect/Triton/IR/TritonTypeInterfaces.td)
- [include/triton/Dialect/Triton/IR/TritonTypes.td](include/triton/Dialect/Triton/IR/TritonTypes.td)
- [include/triton/Dialect/Triton/IR/Types.h](include/triton/Dialect/Triton/IR/Types.h)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td](include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td)
- [include/triton/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt](include/triton/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt)
- [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUDialect.td](include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUDialect.td)
- [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUTypes.td](include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUTypes.td)
- [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp](lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp)
- [lib/Dialect/Gluon/Transforms/Canonicalize.cpp](lib/Dialect/Gluon/Transforms/Canonicalize.cpp)
- [lib/Dialect/Triton/IR/OpInterfaces.cpp](lib/Dialect/Triton/IR/OpInterfaces.cpp)
- [lib/Dialect/Triton/IR/Ops.cpp](lib/Dialect/Triton/IR/Ops.cpp)
- [lib/Dialect/Triton/IR/Types.cpp](lib/Dialect/Triton/IR/Types.cpp)
- [lib/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt](lib/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt)
- [test/Triton/canonicalize.mlir](test/Triton/canonicalize.mlir)
- [test/Triton/invalid.mlir](test/Triton/invalid.mlir)
- [test/TritonNvidiaGPU/canonicalize.mlir](test/TritonNvidiaGPU/canonicalize.mlir)

</details>



This page provides an overview of the MLIR-based intermediate representation (IR) system used in Triton, including the dialect hierarchy, core operations, types, layout systems, and memory descriptors. 

As a parent page, this document keeps technical details high-level. For deep dives into specific topics, refer to the child pages:
- [Triton Dialect (TTIR)](#3.1) — Document the Triton dialect operations (`tt.*`) including load, store, dot, reduce, scan, tensor descriptors, and canonicalization passes.
- [TritonGPU Dialect and Layout System](#3.2) — Explain the TritonGPU dialect (`ttg.*`), its operations and types, and its role in GPU-specific transformations.
- [Layout Encoding Attributes](#3.3) — Detail various layout encoding attributes (`BlockedEncodingAttr`, `NvidiaMmaEncodingAttr`, `AMDMfmaEncodingAttr`, etc.).
- [LinearLayout System](#3.4) — Explain the `LinearLayout` abstraction as a canonical representation for layout conversions and utilities.
- [Memory Descriptors and Shared Memory Layouts](#3.5) — Document shared memory layout encodings (`SwizzledSharedEncodingAttr`, `NVMMASharedEncodingAttr`) and memory descriptors (`MemDescType`).
- [TritonNvidiaGPU Dialect and NVWS](#3.6) — Document the TritonNvidiaGPU dialect ops and attributes (`TMEM`, `TCGen5`, `mbarrier`, `CGA`) and NVIDIA warp-specialization.

---

## MLIR Dialect Hierarchy

Triton employs a layered dialect architecture where each dialect represents a progressively lower level of abstraction, moving from hardware-agnostic tensor computations down to hardware-specific LLVM intrinsics.

```mermaid
graph TB
    subgraph "HighLevelIR"
        TT["TritonDialect (tt.*)<br/>lib/Dialect/Triton/IR/Dialect.h"]
    end
    
    subgraph "GPUGenericIR"
        TTG["TritonGPUDialect (ttg.*)<br/>include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td"]
    end
    
    subgraph "VendorSpecificIR"
        TTNG["TritonNvidiaGPUDialect (ttng.*)<br/>include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUDialect.td"]
    end
    
    subgraph "LowerIR"
        LLVM["LLVM_Dialect<br/>mlir/Dialect/LLVMIR/LLVMDialect.h"]
    end
    
    TT --> TTG
    TTG --> TTNG
    TTNG --> LLVM
```

**Figure 1: MLIR Dialect Hierarchy and Code Entities**

Sources: [include/triton/Dialect/Triton/IR/Dialect.h:1-25](), [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:1-40](), [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp:1-56]()

### Triton Dialect (`tt.*`)

The Triton dialect (`triton::TritonDialect`) provides hardware-agnostic operations for tensor programming. Tensors at this stage are abstract multi-dimensional arrays with shape and element types. Key operations include memory access (`mlir::triton::LoadOp`, `mlir::triton::StoreOp`) [lib/Dialect/Triton/IR/Ops.cpp:84-166](), cast operations (`mlir::triton::BitcastOp`, `mlir::triton::IntToPtrOp`) [include/triton/Dialect/Triton/IR/TritonOps.td:33-82](), and compute primitives defined via interfaces like `DotOpInterface` [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td:34-87]().

Sources: [lib/Dialect/Triton/IR/Ops.cpp:84-189](), [include/triton/Dialect/Triton/IR/TritonOps.td:33-206](), [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td:34-87]()

### TritonGPU Dialect (`ttg.*`)

The TritonGPU dialect (`triton::gpu::TritonGPUDialect`) extends Triton operations by introducing **layout encodings** that dictate how tensor elements map across threads, warps, and Cooperative Thread Arrays (CTAs). It manages shared memory buffers via `MemDescType` and layout transitions via `convert_layout` [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:1-40](), [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp:44-52]().

Sources: [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:1-40](), [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp:44-52]()

---

## Core IR Concepts: Operations and Types

Triton operations and types are defined using MLIR TableGen (`.td`) files and implemented in C++. Operations carry traits such as `Pure`, `Elementwise`, and custom interfaces like `PredicatedOpInterface` and `AtomicOpInterface` [include/triton/Dialect/Triton/IR/TritonOps.td:27-43](), [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td:130-188]().

```mermaid
graph LR
    Op["mlir::Operation"] --> Attrs["Attributes<br/>compile-time parameters"]
    Op --> Operands["Operands<br/>mlir::Value"]
    Op --> Results["Results<br/>mlir::Value"]
    Op --> Traits["Traits & Interfaces<br/>DotOpInterface, Pure"]
```

**Figure 2: Operation Structure**

Sources: [include/triton/Dialect/Triton/IR/TritonOps.td:27-53](), [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td:34-87]()

### Key Triton Types

- **`PointerType` (`!tt.ptr`)**: Represents pointers pointing to scalar integer or floating-point types within specific address spaces (global, shared, descriptor) [include/triton/Dialect/Triton/IR/TritonTypes.td:54-81](), [lib/Dialect/Triton/IR/Types.cpp:116-122]().
- **`TensorDescType` (`!tt.tensordesc`)**: A portable abstraction for TMA (Tensor Memory Accelerator) descriptors, wrapping block shape and element types [include/triton/Dialect/Triton/IR/TritonTypes.td:107-167]().

Sources: [include/triton/Dialect/Triton/IR/TritonTypes.td:54-167](), [lib/Dialect/Triton/IR/Types.cpp:116-122]()

---

## Layout and Memory Descriptor Systems

Triton bridges logical tensor operations and physical hardware execution using layout encodings and memory descriptors.

- **Layout Encodings**: Attributes attached to `RankedTensorType` that specify how elements are distributed across threads and registers (e.g., `BlockedEncodingAttr`, `NvidiaMmaEncodingAttr`) [include/triton/Dialect/Triton/IR/Dialect.h:72-148]().
- **LinearLayout**: A uniform abstraction representing layout mappings as linear combinations of bits [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:22-34]().
- **Memory Descriptors (`MemDescType`)**: Used in TritonGPU to describe shared memory (`shared_memory`) or tensor memory (`tensor_memory`) allocations with precise swizzling and layout rules [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp:47-49]().

Sources: [include/triton/Dialect/Triton/IR/Dialect.h:72-148](), [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:22-34](), [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp:47-49]()

---

## Summary of Child Topics

For detailed technical documentation, please proceed to the respective child pages:
- **Triton Dialect (TTIR)**: See [Triton Dialect (TTIR)](#3.1)
- **TritonGPU Dialect**: See [TritonGPU Dialect and Layout System](#3.2)
- **Layout Encodings**: See [Layout Encoding Attributes](#3.3)
- **LinearLayout System**: See [LinearLayout System](#3.4)
- **Memory Descriptors**: See [Memory Descriptors and Shared Memory Layouts](#3.5)
- **NVIDIA GPU Backend Dialect**: See [TritonNvidiaGPU Dialect and NVWS](#3.6)

Sources: [include/triton/Dialect/Triton/IR/Dialect.h:1-25](), [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td:1-40]()

---

# Page: Triton Dialect (TTIR)

# Triton Dialect (TTIR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/Triton/IR/Dialect.h](include/triton/Dialect/Triton/IR/Dialect.h)
- [include/triton/Dialect/Triton/IR/OpInterfaces.h](include/triton/Dialect/Triton/IR/OpInterfaces.h)
- [include/triton/Dialect/Triton/IR/TritonOpInterfaces.td](include/triton/Dialect/Triton/IR/TritonOpInterfaces.td)
- [include/triton/Dialect/Triton/IR/TritonOps.td](include/triton/Dialect/Triton/IR/TritonOps.td)
- [include/triton/Dialect/Triton/Transforms/ArithTypeConversion.h](include/triton/Dialect/Triton/Transforms/ArithTypeConversion.h)
- [include/triton/Dialect/Triton/Transforms/FunctionTypeConversion.h](include/triton/Dialect/Triton/Transforms/FunctionTypeConversion.h)
- [lib/Dialect/Gluon/Transforms/Canonicalize.cpp](lib/Dialect/Gluon/Transforms/Canonicalize.cpp)
- [lib/Dialect/Triton/IR/CMakeLists.txt](lib/Dialect/Triton/IR/CMakeLists.txt)
- [lib/Dialect/Triton/IR/OpInterfaces.cpp](lib/Dialect/Triton/IR/OpInterfaces.cpp)
- [lib/Dialect/Triton/IR/Ops.cpp](lib/Dialect/Triton/IR/Ops.cpp)
- [lib/Dialect/Triton/Transforms/ArithTypeConversion.cpp](lib/Dialect/Triton/Transforms/ArithTypeConversion.cpp)
- [lib/Dialect/Triton/Transforms/Combine.cpp](lib/Dialect/Triton/Transforms/Combine.cpp)
- [lib/Dialect/Triton/Transforms/Combine.td](lib/Dialect/Triton/Transforms/Combine.td)
- [lib/Dialect/Triton/Transforms/FunctionTypeConversion.cpp](lib/Dialect/Triton/Transforms/FunctionTypeConversion.cpp)
- [lib/Dialect/Triton/Transforms/RewriteTensorDescriptorToPointer.cpp](lib/Dialect/Triton/Transforms/RewriteTensorDescriptorToPointer.cpp)
- [lib/Dialect/TritonGPU/Transforms/OptimizeThreadLocality.cpp](lib/Dialect/TritonGPU/Transforms/OptimizeThreadLocality.cpp)
- [python/test/unit/language/test_tensor_descriptor.py](python/test/unit/language/test_tensor_descriptor.py)
- [test/Triton/canonicalize.mlir](test/Triton/canonicalize.mlir)
- [test/Triton/combine.mlir](test/Triton/combine.mlir)
- [test/Triton/invalid.mlir](test/Triton/invalid.mlir)
- [test/Triton/rewrite-tensor-descriptor-to-pointer.mlir](test/Triton/rewrite-tensor-descriptor-to-pointer.mlir)
- [test/TritonGPU/amd/amd-optimize-epilogue.mlir](test/TritonGPU/amd/amd-optimize-epilogue.mlir)
- [test/TritonGPU/canonicalize.mlir](test/TritonGPU/canonicalize.mlir)
- [test/TritonGPU/optimize-locality.mlir](test/TritonGPU/optimize-locality.mlir)
- [test/TritonNvidiaGPU/canonicalize.mlir](test/TritonNvidiaGPU/canonicalize.mlir)
- [third_party/amd/lib/TritonAMDGPUTransforms/OptimizeEpilogue.cpp](third_party/amd/lib/TritonAMDGPUTransforms/OptimizeEpilogue.cpp)

</details>



The Triton Dialect (TTIR) is the high-level, layout-agnostic intermediate representation in the Triton compiler. It represents tensor operations without any GPU-specific layout information, serving as the first MLIR dialect in the compilation pipeline after Python AST parsing. TTIR operations capture the semantics of user-written kernel code using operations like `tt.load`, `tt.store`, `tt.dot`, and core control flow.

For information about GPU-specific layout representations, see **3.2 TritonGPU Dialect and Layout System**. For the Python-to-TTIR generation process, see **2.4 Code Generator (AST to MLIR)**.

---

## Position in the Compilation Pipeline

TTIR is the first intermediate representation after Python source code. The compilation flow proceeds:

Title: Triton Compilation Pipeline to TTIR
```mermaid
graph LR
    A["PythonSource(@triton.jit)"] --> B["ASTParsing"]
    B --> C["CodeGenerator"]
    C --> D["TTIRGeneration(tt.*ops)"]
    D --> E["TTGIR(ttg.*ops)"]
    E --> F["OptimizationPasses"]
    
    style D fill:#ffffff,stroke:#333,stroke-width:3px
```

Sources: `lib/Dialect/Triton/IR/Ops.cpp:1-32` [lib/Dialect/Triton/IR/Ops.cpp:1-32](), `include/triton/Dialect/Triton/IR/TritonOps.td:1-30` [include/triton/Dialect/Triton/IR/TritonOps.td:1-30]()

---

## Core Characteristics

TTIR has the following properties:

| Characteristic | Description |
|---------------|-------------|
| **Layout Agnostic** | No GPU-specific data distribution information (registers vs. shared memory) |
| **Tensor-based** | Operations work on multi-dimensional tensors as primary units |
| **Type Rich** | Strong type system with pointers (`tt.ptr`), tensors, and specialized scalars |
| **Target Independent** | Can be lowered to NVIDIA, AMD, or CPU backends |
| **Verifiable** | Built-in verification logic ensures IR structural correctness |

The dialect uses the prefix `tt` for operations (e.g., `tt.load`, `tt.dot`). It utilizes `TensorSizeTrait` and `VerifyTensorLayoutsTrait` to maintain IR integrity [include/triton/Dialect/Triton/IR/TritonOps.td:27-30]().

Sources: `include/triton/Dialect/Triton/IR/TritonOps.td:20-30` [include/triton/Dialect/Triton/IR/TritonOps.td:20-30](), `lib/Dialect/Triton/IR/Ops.cpp:192-207` [lib/Dialect/Triton/IR/Ops.cpp:192-207]()

---

## Type System and Tensor Descriptors

### Fundamental Types

TTIR defines several core types used to represent memory and computation:

Title: Triton Type Hierarchy
```mermaid
graph TD
    A["TritonTypes"] --> B["ScalarTypes"]
    A --> C["PointerTypes"]
    A --> D["TensorTypes"]
    
    B --> B1["Integer:i1,i8,i16,i32,i64"]
    B --> B2["Float:f8*,f16,bf16,f32,f64"]
    
    C --> C1["tt.ptr<element_type>"]
    C --> C2["AddressSpace(Global/Shared)"]
    
    D --> D1["RankedTensorType"]
    D --> D2["Shape+ElementType"]
```

Sources: `include/triton/Dialect/Triton/IR/TritonOps.td:1-100` [include/triton/Dialect/Triton/IR/TritonOps.td:1-100]()

### Tensor Descriptors
Triton supports advanced hardware-accelerated memory access patterns through tensor descriptors (commonly used with TMA on Hopper/Blackwell architectures). In the Python frontend and lower-level lowering passes, descriptors created via `tl.make_tensor_descriptor` encapsulate multi-dimensional shapes, strides, block shapes, and backing pointers. These are manipulated via operations like `tl.load_tensor_descriptor` and `tl.store_tensor_descriptor` [python/test/unit/language/test_tensor_descriptor.py:25-136](), which lower into specialized descriptor structures and operations before target-specific code generation.

Sources: `python/test/unit/language/test_tensor_descriptor.py:25-136` [python/test/unit/language/test_tensor_descriptor.py:25-136]()

### Pointer and Scalar Casting
TTIR includes explicit operations for moving between the pointer and integer domains, which is critical for pointer arithmetic in kernels:
- `tt.int_to_ptr`: Casts `i64` to a pointer type [include/triton/Dialect/Triton/IR/TritonOps.td:40-53]().
- `tt.ptr_to_int`: Casts a pointer back to `i64` [include/triton/Dialect/Triton/IR/TritonOps.td:55-66]().
- `tt.bitcast`: Standard bit-level reinterpretation, which enforces bit-width equality [include/triton/Dialect/Triton/IR/TritonOps.td:69-82](). Verification logic ensures pointers are not bitcast to non-pointer types [test/Triton/invalid.mlir:121-127]().

Sources: `include/triton/Dialect/Triton/IR/TritonOps.td:40-82` [include/triton/Dialect/Triton/IR/TritonOps.td:40-82](), `test/Triton/invalid.mlir:121-127` [test/Triton/invalid.mlir:121-127]()

---

## Operation Categories

### Memory Operations

Memory operations are the primary way to access device memory. They include support for masking and caching policies.

Title: Memory Access Flow
```mermaid
graph LR
    subgraph "GlobalMemoryResource"
        GM["::mlir::triton::GlobalMemory"]
    end
    
    PTR["PointerValue"] --> LOAD["tt.load"]
    LOAD --> RES["TensorResult"]
    MASK["Mask(i1Tensor)"] -.-> LOAD
    
    VAL["TensorValue"] --> STORE["tt.store"]
    STORE --> GM
    PTR -.-> STORE
```

**Key Operations:**
- **`tt.load`**: Loads from memory. Supports `mask` for predicated access and `other` for padding values [include/triton/Dialect/Triton/IR/TritonOps.td:214-230](). It tracks side effects via `MemoryEffects::Read` [lib/Dialect/Triton/IR/Ops.cpp:19-27]().
- **`tt.store`**: Stores to memory. Includes `CacheModifier` and `EvictionPolicy` attributes [include/triton/Dialect/Triton/IR/TritonOps.td:232-250]().
- **`tt.atomic_rmw`**: Performs atomic Read-Modify-Write operations (e.g., add, max, xchg) [lib/Dialect/Triton/IR/Ops.cpp:188-189]().
- **`tt.atomic_cas`**: Atomic Compare-And-Swap operation [lib/Dialect/TritonGPU/Transforms/Utility.cpp:101-113]().

Sources: `lib/Dialect/Triton/IR/Ops.cpp:19-27` [lib/Dialect/Triton/IR/Ops.cpp:19-27](), `include/triton/Dialect/Triton/IR/TritonOps.td:214-250` [include/triton/Dialect/Triton/IR/TritonOps.td:214-250](), `lib/Dialect/TritonGPU/Transforms/Utility.cpp:101-113` [lib/Dialect/TritonGPU/Transforms/Utility.cpp:101-113]()

### Pointer Arithmetic
- **`tt.addptr`**: Offsets a pointer by an integer. This operation is frequently canonicalized to combine multiple offsets [lib/Dialect/Triton/Transforms/Combine.cpp:23-62]().
- **`tt.splat`**: Broadcasts a scalar (often a base pointer) into a tensor of pointers [test/Triton/combine.mlir:90-109]().

Sources: `include/triton/Dialect/Triton/IR/TritonOps.td:196-209` [include/triton/Dialect/Triton/IR/TritonOps.td:196-209](), `lib/Dialect/Triton/Transforms/Combine.cpp:23-62` [lib/Dialect/Triton/Transforms/Combine.cpp:23-62]()

---

### Matrix Multiplication and Math

- **`tt.dot`**: The core matrix multiplication op. It takes `A`, `B`, and `C` (accumulator) tensors.
- **`tt.dot_scaled`**: Advanced dot product supporting scaled types (like E5M2/E4M3) often used in FP8 training [test/Triton/combine.mlir:46-67]().
- **`tt.fp_to_fp`**: Handles casting between various floating point formats, including specialized 8-bit types [include/triton/Dialect/Triton/IR/TritonOps.td:84-108]().
- **`tt.clampf`**: Elementwise clamping for floating point tensors [include/triton/Dialect/Triton/IR/TritonOps.td:114-139]().
- **`tt.precise_sqrt` / `tt.precise_divf`**: Precise mathematical operations for floating point types [include/triton/Dialect/Triton/IR/TritonOps.td:145-175]().

Sources: `include/triton/Dialect/Triton/IR/TritonOps.td:84-175` [include/triton/Dialect/Triton/IR/TritonOps.td:84-175](), `test/Triton/combine.mlir:46-67` [test/Triton/combine.mlir:46-67]()

---

### Reductions, Scans, and Histograms

TTIR provides generic reduction and scan frameworks that accept custom combination logic via MLIR regions.

| Operation | Description |
|-----------|-------------|
| `tt.reduce` | Reduces a tensor along a specified `axis`. Requires a `combineOp` region [test/TritonGPU/optimize-locality.mlir:41-45](). |
| `tt.scan` | Performs an inclusive/exclusive scan along an axis. |
| `tt.histogram` | Computes a histogram of input values into bins [test/TritonGPU/canonicalize.mlir:100-116](). |

Sources: `test/TritonGPU/optimize-locality.mlir:41-45` [test/TritonGPU/optimize-locality.mlir:41-45](), `test/TritonGPU/canonicalize.mlir:100-116` [test/TritonGPU/canonicalize.mlir:100-116]()

---

## Canonicalization and Optimization

TTIR includes a robust set of rewrite patterns to simplify the IR before layout assignment.

### Key Canonicalization Patterns
1. **Mask Folding**: `tt.load` or `tt.store` with a constant splat mask of `true` is simplified to a non-masked operation [lib/Dialect/Triton/IR/Ops.cpp:113-142]().
2. **Pointer Arithmetic Folding**: Multiple `tt.addptr` operations are combined into a single offset calculation if they don't overflow [lib/Dialect/Triton/Transforms/Combine.cpp:23-62]().
3. **Select-Masked-Load Fusion**: Fuses `arith.select` into a `tt.load` mask to avoid redundant branching [lib/Dialect/Triton/Transforms/Combine.cpp:71-108]().

### TTIR Combine Pass
The `TritonCombineOps` pass applies more complex optimizations:
- **Dot-Add Fusion**: Fuses `arith.addf` into the accumulator of a `tt.dot` [test/Triton/combine.mlir:26-43]().
- **Broadcast-Mul-Reduce to Dot**: Recognizes patterns like `sum(x * y)` where `x` and `y` are broadcasted and converts them into an efficient `tt.dot` [lib/Dialect/Triton/Transforms/Combine.cpp:112-189]().

Sources: `lib/Dialect/Triton/IR/Ops.cpp:113-142` [lib/Dialect/Triton/IR/Ops.cpp:113-142](), `lib/Dialect/Triton/Transforms/Combine.cpp:23-189` [lib/Dialect/Triton/Transforms/Combine.cpp:23-189](), `test/Triton/combine.mlir:26-43` [test/Triton/combine.mlir:26-43]()

---

## Dialect Interfaces

TTIR defines several interfaces that are implemented by backends to provide target-specific information during the transformation from TTIR to TTGIR.

- **`DialectInferLayoutInterface`**: Provides hooks to infer the resulting layout encoding for operations like `tt.trans`, `tt.reduce`, and `tt.reshape` [include/triton/Dialect/Triton/IR/Dialect.h:72-111]().
- **`DialectVerifyTensorLayoutInterface`**: Allows backends to verify that a given layout encoding is valid for a specific operation or tensor type [include/triton/Dialect/Triton/IR/Dialect.h:150-162]().

Sources: `include/triton/Dialect/Triton/IR/Dialect.h:72-162` [include/triton/Dialect/Triton/IR/Dialect.h:72-162]()

---

# Page: TritonGPU Dialect and Layout System

# TritonGPU Dialect and Layout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/IR/Dialect.h](include/triton/Dialect/TritonGPU/IR/Dialect.h)
- [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h](include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td](include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUOps.td](include/triton/Dialect/TritonGPU/IR/TritonGPUOps.td)
- [include/triton/Dialect/TritonGPU/Transforms/Utility.h](include/triton/Dialect/TritonGPU/Transforms/Utility.h)
- [lib/Conversion/TritonGPUToLLVM/ViewOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ViewOpToLLVM.cpp)
- [lib/Dialect/TritonGPU/IR/Dialect.cpp](lib/Dialect/TritonGPU/IR/Dialect.cpp)
- [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp](lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/IR/Ops.cpp](lib/Dialect/TritonGPU/IR/Ops.cpp)
- [lib/Dialect/TritonGPU/IR/Types.cpp](lib/Dialect/TritonGPU/IR/Types.cpp)
- [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp](lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/Utility.cpp](lib/Dialect/TritonGPU/Transforms/Utility.cpp)
- [test/TritonGPU/combine.mlir](test/TritonGPU/combine.mlir)
- [test/TritonGPU/invalid.mlir](test/TritonGPU/invalid.mlir)
- [test/TritonGPU/ops.mlir](test/TritonGPU/ops.mlir)
- [unittest/Dialect/TritonGPU/DialectTest.cpp](unittest/Dialect/TritonGPU/DialectTest.cpp)
- [unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp](unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp)

</details>



## Purpose and Scope

The TritonGPU dialect (`ttg.*` operations) represents GPU-specific intermediate representation in the Triton compiler. It extends the hardware-agnostic Triton dialect (`tt.*`) with layout information that describes how tensor data is distributed across GPU threads, warps, and thread blocks. This page covers the core dialect structure, layout encoding attributes, the LinearLayout system, and layout propagation mechanisms.

For information about specific layout optimization passes (e.g., pipelining, dot operand optimization), see section 4. For vendor-specific dialect extensions, see section 5.6 (NVIDIA) and 5.7 (AMD).

Sources: `[include/triton/Dialect/TritonGPU/IR/Dialect.h:1-25]()`, `[lib/Dialect/TritonGPU/IR/Dialect.cpp:1-25]()`

---

## TritonGPU Dialect Overview

The TritonGPU dialect serves as the primary IR for GPU-specific transformations. It operates on tensors with explicit layout encodings that describe data distribution across the GPU execution hierarchy.

### Execution Hierarchy and Code Mapping

Triton models the GPU execution and memory hierarchy using logical attributes and traits defined in the C++ codebase.

```mermaid
graph TB
    subgraph NaturalSpace["Natural Language Space"]
        CTA["CTA (Thread Block)"]
        Warp["Warp (32/64 threads)"]
        Thread["Thread (Registers)"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CGA["mlir::triton::gpu::CGAEncodingAttr"]
        DistTrait["mlir::triton::gpu::DistributedEncodingTrait"]
        LinEnc["mlir::triton::gpu::LinearEncodingAttr"]
        GenLin["mlir::triton::gpu::GenericLinearEncodingAttr"]
    end

    CTA --> CGA
    Warp --> DistTrait
    Thread --> LinEnc
    LinEnc --> GenLin
```
*Figure: Bridging GPU execution hierarchy concepts to TritonGPU code entities.*

Sources: `[lib/Dialect/TritonGPU/IR/Dialect.cpp:46-75]()`, `[include/triton/Dialect/TritonGPU/IR/Dialect.h:47-92]()`, `[include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:23-28]()`

### Core Concepts

| Concept | Description | Code Entity |
|---------|-------------|-------------|
| **Layout Encoding** | Attribute describing tensor distribution | `DistributedEncodingTrait` [lib/Dialect/TritonGPU/IR/Dialect.cpp:61-66]() |
| **CTA** | Cooperative Thread Array (thread block) | `lookupNumCTAs()` [include/triton/Dialect/TritonGPU/IR/Dialect.h:67-68]() |
| **Warp** | Group of threads executing in lockstep | `lookupNumWarps()` [include/triton/Dialect/TritonGPU/IR/Dialect.h:57-58]() |
| **Elements Per Thread** | Data owned by each thread | `getElemsPerThread()` [lib/Dialect/TritonGPU/IR/Dialect.cpp:138-142]() |
| **Shared Memory** | Resource for intra-CTA communication | `SharedMemory` [include/triton/Dialect/TritonGPU/IR/Dialect.h:100-103]() |

Sources: `[include/triton/Dialect/TritonGPU/IR/Dialect.h:47-180]()`, `[lib/Dialect/TritonGPU/IR/Dialect.cpp:126-166]()`

---

## Layout Encoding Attributes

Layout encodings are MLIR attributes that describe how logical tensor elements map to physical GPU resources. All layout attributes implement `LayoutEncodingTrait` or `SharedEncodingTrait`.

### Distributed Layout Attributes

#### BlockedEncodingAttr

The most common layout, distributing tensor elements across threads in a blocked pattern via `sizePerThread`, `threadsPerWarp`, `warpsPerCTA`, and `order`.

**Key functions:**
- `getElemsPerThread()`: Returns elements owned by each thread [lib/Dialect/TritonGPU/IR/Dialect.cpp:138-142]().
- `getWarpsPerCTA()`: Returns warps per CTA that access non-replicated elements [include/triton/Dialect/TritonGPU/IR/Dialect.h:186-187]().
- `getContigPerThread()`: Returns contiguous logical elements per thread [include/triton/Dialect/TritonGPU/IR/Dialect.h:192-195]().

Sources: `[include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:473-506]()`, `[lib/Dialect/TritonGPU/IR/Dialect.cpp:138-214]()`

#### NvidiaMmaEncodingAttr

Layout for NVIDIA MMA (Matrix Multiply-Accumulate) instructions. It handles versions from Volta (v1) through Blackwell (v5).

**Key functions:**
- `isAmpere()`, `isHopper()`: Capability checks for hardware features [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:143-145]().
- `nvidiaMmaTile()`: Creates a LinearLayout for a specific MMA tile [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:154-155]().

Sources: `[include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:137-148]()`, `[lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:154-195]()`

#### DotOperandEncodingAttr

Special encoding for dot operation operands, describing how matrices are laid out for multiplication. It references a "parent" layout (like MMA) to ensure compatibility.

Sources: `[lib/Dialect/TritonGPU/IR/Ops.cpp:58-60]()`, `[include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:123-149]()`

### Shared Memory Layout Attributes

#### SwizzledSharedEncodingAttr

Layout for data in shared memory with swizzling to avoid bank conflicts. Elements are XORed based on row/column indices to distribute them across banks using parameters `vec`, `perPhase`, and `maxPhase`.

Sources: `[include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:10-89]()`, `[lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:50-96]()`

#### NVMMASharedEncodingAttr

Specific to NVIDIA MMA v3 (Hopper) and later, supporting swizzling widths (e.g., 32, 64, 128 bytes) and FP4 padding.

Sources: `[lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:154-195]()`, `[include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:77-80]()`

---

## LinearLayout System

The `LinearLayout` class provides a canonical representation of all layout encodings as linear transformations from input dimensions (register, lane, warp, block, offset) to output dimensions (tensor indices).

### LinearLayout Transformation and Caching Pipeline

```mermaid
graph LR
    InputAttr["mlir::Attribute"] --> TransFunc["toLinearLayout()"]
    TransFunc --> LL["mlir::triton::LinearLayout"]
    LL --> Cache["LinearLayoutCache"]
    LL --> Validation["hasPowerOfTwoBases()"]
    LL --> Analysis["isPermutationMatrixLayout()"]
```
*Figure: Pipeline from layout attributes through `toLinearLayout` into the `LinearLayoutCache` and validation utilities.*

Sources: `[include/triton/Dialect/TritonGPU/IR/Dialect.h:71-93]`, `[lib/Dialect/TritonGPU/IR/Dialect.cpp:46-90]()`

### Conversion to LinearLayout

The dialect provides utility functions to convert any distributed or shared encoding to a `LinearLayout`:
- Tensor Type to Linear: `toLinearEncoding(RankedTensorType)` [include/triton/Dialect/TritonGPU/IR/Dialect.h:158]()
- Swizzled Shared: `swizzledSharedToLinearLayout()` [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:50-51]()

### Layout Analysis via LinearLayout

LinearLayout enables hardware-agnostic analysis of data distribution:
- `hasPowerOfTwoBases()`: Checks if every non-broadcast basis maps to a single power-of-2 in the output [include/triton/Dialect/TritonGPU/IR/Dialect.h:138-140]().
- `isPermutationMatrixLayout()`: Checks if the layout is a bijection after removing broadcasts [include/triton/Dialect/TritonGPU/IR/Dialect.h:142-145]().
- `isGenericLinearEncoding()`: Identifies layouts that require generic linear handling [lib/Dialect/TritonGPU/IR/Dialect.cpp:91-104]().

Sources: `[lib/Dialect/TritonGPU/IR/Dialect.cpp:46-136]`, `[include/triton/Dialect/TritonGPU/IR/Dialect.h:105-120]`, `[lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:1-150]()`

---

## Operations and Canonicalization

The `TritonGPU` dialect includes operations for layout conversion, memory management, and asynchronous execution.

### Key Operations

| Operation | Purpose | Code Entity |
|-----------|---------|-------------|
| `convert_layout` | Changes tensor distribution between encodings | `TTG_ConvertLayoutOp` [include/triton/Dialect/TritonGPU/IR/TritonGPUOps.td:59-73]() |
| `async_copy_global_to_local` | Async DMA from Global to Shared memory | `TTG_AsyncCopyGlobalToLocalOp` [include/triton/Dialect/TritonGPU/IR/TritonGPUOps.td:118-155]() |
| `async_wait` | Synchronization for async copy groups | `TTG_AsyncWaitOp` [include/triton/Dialect/TritonGPU/IR/TritonGPUOps.td:75-89]() |
| `inline_asm` | Run inline assembly once per thread | `TTG_InlineAsmOp` [include/triton/Dialect/TritonGPU/IR/TritonGPUOps.td:32-57]() |

Sources: `[include/triton/Dialect/TritonGPU/IR/TritonGPUOps.td:1-200]()`

### Canonicalization and Rewriting

The dialect implements patterns to simplify the IR by folding redundant conversions and views:
- **Convert Folding**: `isConvertTrivial()` checks if two layouts are structurally identical [lib/Dialect/TritonGPU/IR/Ops.cpp:84-92]().
- **Reshape/Transpose**: `CanonicalizeConvertFromReshape` and `CanonicalizeConvertFromTranspose` pull conversions through view operations [lib/Dialect/TritonGPU/IR/Ops.cpp:136-192]().
- **Splat/Join**: Lower high-level ops to LLVM by calculating contiguous register chunks using `LinearLayout` [lib/Conversion/TritonGPUToLLVM/ViewOpToLLVM.cpp:26-164]().

Sources: `[lib/Dialect/TritonGPU/IR/Ops.cpp:45-202]()`, `[lib/Conversion/TritonGPUToLLVM/ViewOpToLLVM.cpp:1-164]()`

---

## Layout Verification

TritonGPU enforces strict invariants on layouts during IR verification via traits such as `VerifyTensorLayoutsTrait` and `VerifyMemDescLayoutsTrait`:
- **Power-of-Two**: Requires dimensions to be powers of two for specific transformations [lib/Dialect/TritonGPU/IR/Dialect.cpp:74-81]().
- **Permutation Matrices**: Generic Linear layouts must be permutation matrices after removing broadcasts [lib/Dialect/TritonGPU/IR/Dialect.cpp:83-89]().
- **Warp Shuffles**: `force_warp_shuffle` on a conversion requires matching restrictions [include/triton/Dialect/TritonGPU/IR/TritonGPUOps.td:59-65]().

Sources: `[include/triton/Dialect/TritonGPU/IR/TritonGPUOps.td:27-30]()`, `[lib/Dialect/TritonGPU/IR/Dialect.cpp:74-90]()`

---

# Page: Layout Encoding Attributes

# Layout Encoding Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/IR/Dialect.h](include/triton/Dialect/TritonGPU/IR/Dialect.h)
- [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h](include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td](include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td)
- [include/triton/Dialect/TritonGPU/Transforms/Utility.h](include/triton/Dialect/TritonGPU/Transforms/Utility.h)
- [lib/Dialect/TritonGPU/IR/Dialect.cpp](lib/Dialect/TritonGPU/IR/Dialect.cpp)
- [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp](lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp](lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/Utility.cpp](lib/Dialect/TritonGPU/Transforms/Utility.cpp)
- [test/TritonGPU/combine.mlir](test/TritonGPU/combine.mlir)
- [unittest/Dialect/TritonGPU/DialectTest.cpp](unittest/Dialect/TritonGPU/DialectTest.cpp)
- [unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp](unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp)

</details>



## Purpose and Scope

Layout Encoding Attributes specify how tensor data is organized and distributed across the GPU hardware execution hierarchy (from per-thread registers, through warps and CTAs, to clusters) and memory types (registers, shared memory). They are implemented as MLIR attributes on tensor types within the TritonGPU dialect and control data layout for optimization and mapping onto GPU hardware primitives.

This page documents the principal Layout Encoding Attributes, their parameters, roles, and how they integrate with the Triton compiler IR. For their canonical mathematical abstraction and conversions, see [3.4 LinearLayout System](). For shared memory descriptor details and related layouts, see [3.5 Memory Descriptors and Shared Memory Layouts]().

---

## Attribute Hierarchy and Traits

Layout encodings are structured in two main families sensitive to their memory space and usage: *Distributed encodings* for register and thread-level tensor layouts, and *Shared encodings* for shared memory layouts with swizzling.

```mermaid
graph TD
    subgraph Trait_Interfaces ["Layout Encoding Traits"]
        LET["LayoutEncodingTrait<br/>(base interface)"]
        DET["DistributedEncodingTrait<br/>(register layouts)"]
        SET["SharedEncodingTrait<br/>(shared memory layouts)"]
    end
    
    subgraph Distributed_Encodings ["Distributed Encoding Attributes"]
        Blocked["BlockedEncodingAttr"]
        Linear["LinearEncodingAttr"]
        NvidiaMma["NvidiaMmaEncodingAttr"]
        AMDMfma["AMDMfmaEncodingAttr"]
        AMDWmma["AMDWmmaEncodingAttr"]
        DotOperand["DotOperandEncodingAttr"]
        Slice["SliceEncodingAttr"]
    end
    
    subgraph Shared_Encodings ["Shared Memory Encoding Attributes"]
        SwizzledShared["SwizzledSharedEncodingAttr"]
        PaddedShared["PaddedSharedEncodingAttr"]
        SharedLinear["SharedLinearEncodingAttr"]
        NVMMAShared["NVMMASharedEncodingAttr"]
        AMDRotatingShared["AMDRotatingSharedEncodingAttr"]
    end
    
    subgraph Special_Encodings ["Special Cluster Layout Encoding"]
        CGA["CGAEncodingAttr (Cluster Layout)"]
    end
    
    LET --> DET
    LET --> SET
    LET --> CGA
    
    DET --> Blocked
    DET --> Linear
    DET --> NvidiaMma
    DET --> AMDMfma
    DET --> AMDWmma
    DET --> DotOperand
    DET --> Slice
    
    SET --> SwizzledShared
    SET --> PaddedShared
    SET --> SharedLinear
    SET --> NVMMAShared
    SET --> AMDRotatingShared
```

| Trait                     | Key Methods & Properties                       | Purpose                        |
|---------------------------|-----------------------------------------------|--------------------------------|
| `LayoutEncodingTrait`     | `getCGALayout()`, `getRank()`                  | Base trait for all layouts      |
| `DistributedEncodingTrait`| `getRepOrder()`, `getTotalElemsPerThread()`, `toLinearLayout()` | For register/thread layouts    |
| `SharedEncodingTrait`     | `getAlignment()`                               | For shared memory layouts       |

*Sources:* [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:10-612](), [lib/Dialect/TritonGPU/IR/Dialect.cpp:12-32]()

---

## Distributed Encoding Attributes

Distributed encodings define tensor data layouts spanning the GPU compute hierarchy levels:

- **Per-thread** values stored in registers (**register** dimension)
- Groups of **threads** organized into **warps** (lanes)
- Groups of **warps** forming a **CTA/block**
- CTAs grouped in **clusters**

### BlockedEncodingAttr

The foundational distributed layout which partitions tensor dimensions according to GPU hierarchy levels.

#### Parameters

| Parameter        | Type                      | Description                                  |
|------------------|---------------------------|----------------------------------------------|
| `sizePerThread`  | `ArrayRef<unsigned>`        | Number of elements per thread per dimension |
| `threadsPerWarp` | `ArrayRef<unsigned>`        | Number of threads within a warp per dim     |
| `warpsPerCTA`    | `ArrayRef<unsigned>`        | Number of warps per streaming multiprocessor CTA per dim |
| `order`          | `ArrayRef<unsigned>`        | Dimension iteration order (fastest varying first) |
| `CGALayout`      | `CGAEncodingAttr`          | CTA cluster layout (blocks in cluster)       |

This layout directly corresponds to the GPU’s hierarchical partitioning of tensor elements, enabling explicit control over how data is split across hardware units.

*Sources:* [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:614-757](), [lib/Dialect/TritonGPU/IR/Dialect.cpp:190-210]()

---

### LinearEncodingAttr

A universal canonical form representing any distributed layout by a `LinearLayout` object.

- **Input dimensions:** `"register"`, `"lane"`, `"warp"`, `"block"`
- **Output dimensions:** `"dim0"`, `"dim1"`, ..., `"dimN-1"`

This attribute captures the layout as a linear algebraic mapping from the GPU hierarchy indices to tensor coordinates. It can be derived from or converted back to `BlockedEncodingAttr` and other distributed layouts.

*Sources:* [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:938-966](), [lib/Dialect/TritonGPU/IR/Dialect.cpp:46-59]()

---

### NvidiaMmaEncodingAttr

Encoding for NVIDIA’s hardware MMA instructions (tensor cores), supporting multiple MMA versions tailored for distinct GPU architectures:

| MMA Version | Architecture | Instruction Shape (M, N, [K])                                               |
|-------------|--------------|-----------------------------------------------------------------------------|
| v1          | Volta        | [16, 16]                                                                    |
| v2          | Ampere       | [16,8] (or [8,8] for F64)                                                   |
| v3          | Hopper       | [16, N, K], with N in {8,16,...,256} depending on element type              |
| v5          | Blackwell    | [128 or 64, 256, K], supports FP4 padded tensors                            |

The encoding captures tile shapes, warp/block distribution, and supports mixed precision FP4 via k-width parameters and swizzling.

*Sources:* [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:820-1046](), [lib/Dialect/TritonGPU/Transforms/Utility.cpp:31-89]()

---

### AMDMfmaEncodingAttr

Encoding tailored to AMD’s Matrix Fused Multiply-Add (MFMA) instructions, used on CDNA architectures like MI200/MI300.

Key parameters include:

- `version`: version of the AMD MFMA (e.g., 1 for MI200)
- `instrShape`: tile shape of each MFMA operation
- `warpsPerCTA`: warp distribution across dimensions
- `isTransposed`: whether layout indices are transposed from native order

*Sources:* [third_party/amd/include/Dialect/TritonAMDGPU/IR/TritonAMDGPUAttrDefs.td](), [unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp:62-75]()

---

### DotOperandEncodingAttr

A wrapper encoding for operands of dot (matmul) operations.

- `opIdx`: operand index (0 = LHS, 1 = RHS)
- `parent`: the parent MMA or MFMA encoding attribute (Nvidia, AMD)
- `kWidth`: number of elements in K per thread (aggregation factor)

This attribute adapts the parent MMA layout to optimize loading dot operands from shared memory into registers.

*Sources:* [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:1252-1340](), [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:44-64]()

---

### SliceEncodingAttr

Represents a layout derived by slicing (dropping) one dimension from another distributed layout, effectively lowering the rank by one.

- `dim`: the sliced dimension index
- `parent`: the parent distributed encoding attribute

This allows concise representation of sub-region or viewed layouts.

*Sources:* [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:1342-1392](), [lib/Dialect/TritonGPU/IR/Dialect.cpp:98-99]()

---

## Shared Memory Encoding Attributes

Shared memory encodings describe how tensors are stored with respect to shared memory, often incorporating swizzling to avoid bank conflicts and optimize hardware load/store operations.

```mermaid
graph LR
    subgraph Swizzling_Concept ["Shared Memory Swizzling"]
        Input["Tensor Logical Indices"]
        Swizzle["Swizzling Function (e.g., XOR patterns)"]
        Output["Shared Memory Offsets"]
        
        Input --> Swizzle
        Swizzle --> Output
    end
    
    subgraph Encoding_Parameters ["Swizzle Parameters"]
        Vec["vec (vector width)"]
        PerPhase["perPhase (rows per phase)"]
        MaxPhase["maxPhase (maximum phase count)"]
    end
    
    subgraph Shared_Encodings ["Shared Encoding Attributes"]
        SwizzledShared["SwizzledSharedEncodingAttr<br/>XOR-based swizzling"]
        NVMMAShared["NVMMASharedEncodingAttr<br/>NVIDIA MMA shared layout"]
        AMDRotatingShared["AMDRotatingSharedEncodingAttr<br/>AMD rotated swizzling"]
    end
```

---

### SwizzledSharedEncodingAttr

Implements XOR-based swizzling of shared memory addresses to break bank conflicts.

**Swizzling Pattern:**  
For an element at row `r` and column `c`:

```
phase = (r / perPhase) % maxPhase
swizzled_column = c ^ (vec * phase)
```

This distributes accesses to reduce shared memory bank conflicts. The `swizzledSharedToLinearLayout` function constructs the XOR-based bases to model this [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:49-95]().

*Sources:* [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:10-100](), [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:49-95]()

---

### NVMMASharedEncodingAttr

A specialized shared memory layout to match NVIDIA MMA tensor core matrix layouts, mainly for WGMMA and TCGen05 instructions.

- Supports swizzle byte widths of 32, 64, or 128 bytes [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:157-161]().
- Supports FP4 padded tensors needed for Blackwell (TCGen05) with the `fp4Padded` flag [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:165-180]().
- Maps to an 8x8 core matrix tiling scheme for shared memory offset computation [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:153-194]().

*Sources:* [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:393-461](), [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:153-194]()

---

### AMDRotatingSharedEncodingAttr

An AMD-specific shared memory swizzling layout that adds a rotating XOR pattern mixing a block number for further bank conflict reduction on CDNA and RDNA GPUs.

The rotation phase calculation extends the XOR with:

```
blockNo = (row / maxPhase / perPhase) % maxPhase
combinedPhase = phase ^ blockNo
```

This is used for AMD CDNA shared memory layouts to improve access efficiency and is implemented in `sharedToLinearLayoutAMDRotating` [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:132-136]().

*Sources:* [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:463-559](), [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:97-148]()

---

## Layout Propagation and Conversion in the Triton Compiler

To minimize costly layout conversions in GPU kernels, Triton's compiler applies layout propagation and rewriting passes.

### Layout Propagation Algorithm

Implemented in the `LayoutPropagation` class in `RemoveLayoutConversions.cpp`, the algorithm proceeds as:

1. **Find Anchors:** Identify "anchor" operations requiring fixed layouts, such as `tt.dot` results using MMA layouts, or constant and input ops [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:70-71]().
2. **Propagate Layouts:** Recursively propagate these anchor layouts to downstream consumers to converge on consistent layouts [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:72-73]().
3. **Resolve Conflicts:** For values with conflicting layouts from multiple ancestors, resolve conflicts using layout conversions or by choosing a preferred encoding [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:81]().
4. **Rewrite IR:** Rewrite operations and their types to the final decided layouts, eliminating unnecessary `convert_layout` ops [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:83]().

```mermaid
graph TD
    subgraph "Natural Language: Layout Reasoning"
        FixedOps["Ops with fixed layouts (e.g., dot results)"]
        FlowProp["Data-flow Layout Propagation"]
        LayoutConflicts["Multiple layouts conflict resolutions"]
    end

    subgraph "Code Entities in RemoveLayoutConversions.cpp"
        AnchorInit["LayoutPropagation::initAnchorLayout()"]
        Propagate["LayoutPropagation::propagateLayout()"]
        ConflictResolve["LayoutPropagation::resolveConflicts()"]
        IRRewrite["LayoutPropagation::rewrite()"]
    end

    FixedOps -.-> AnchorInit
    FlowProp -.-> Propagate
    LayoutConflicts -.-> ConflictResolve
    Propagate --> ConflictResolve
    ConflictResolve --> IRRewrite
```

*Sources:* [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:42-111]()

---

### AccelerateMatmul Pass

This pass selects the MMA encoding version suitable for the target GPU architecture and configures layout attributes accordingly.

- **Hardware Detection:** Analyzes target GPU’s compute capability to pick among MMA v1 (Volta), v2 (Ampere), v3 (Hopper), or v5 (Blackwell) encodings [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:42-83]().
- **Warp Distribution:** Computes warps per tile to distribute work balanced across warps [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:85-148]().
- **Shared Layout:** For MMAv3/v5, generates `NVMMASharedEncodingAttr` for efficient shared memory mapping required by hardware-specific load instructions (e.g., TMA/LDSM) [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:152-195]().

*Sources:* [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:1-200](), [lib/Dialect/TritonGPU/Transforms/Utility.cpp:31-89]()

---

## GPU Compute Hierarchy Mapping in Layout Encodings

Triton layouts explicate how tensor elements map onto the 4-level GPU execution hierarchy:

```mermaid
graph TD
    subgraph "Hardware Description"
        V["Values per Thread (registers)"]
        T["Threads per Warp (lanes)"]
        W["Warps per CTA (block)"]
        B["CTAs per Cluster (blocks)"]
    end

    subgraph "Triton Encoding Attributes"
        SPT["sizePerThread"]
        TPW["threadsPerWarp"]
        WPC["warpsPerCTA"]
        CGA["CGAEncodingAttr (cluster)"]
    end

    V -.-> SPT
    T -.-> TPW
    W -.-> WPC
    B -.-> CGA
```

Layout attributes precisely define these divisions, allowing the compiler and runtime to map computations and data movement accordingly.

### Key Utilities

- `getTotalElemsPerThread(Attribute layout, ArrayRef<int64_t> shape)` determines the total elements held by a thread [lib/Dialect/TritonGPU/IR/Dialect.cpp:126-129]().
- `getShapePerCTA(Attribute layout, ArrayRef<int64_t> shape)` computes sub-tensor shapes owned by each CTA [lib/Dialect/TritonGPU/IR/Dialect.cpp:160-165]().
- `getThreadsPerWarp(Attribute layout)` obtains the distribution of the 32 threads in a warp across each tensor dimension [lib/Dialect/TritonGPU/IR/Dialect.cpp:190-192]().

*Sources:* [lib/Dialect/TritonGPU/IR/Dialect.cpp:126-192](), [include/triton/Dialect/TritonGPU/IR/Dialect.h:47-175]()

---

This detailed description of Layout Encoding Attributes provides a foundational understanding to engineers working on Triton’s backend and GPU code generation layers. It links the MLIR attribute design directly with hardware-level mapping and optimizations. Additional algorithmic and implementation details can be found by browsing the cited source files.

# Summary Table of Key Layout Attributes

| Attribute Name               | Category         | Purpose/Usage                                         | Key Parameters                                  |
|-----------------------------|------------------|----------------------------------------------------|------------------------------------------------|
| `BlockedEncodingAttr`        | Distributed      | Partition tensor for hierarchic compute distribution | `sizePerThread`, `threadsPerWarp`, `warpsPerCTA`, `order`, `CGALayout` |
| `LinearEncodingAttr`         | Distributed      | Canonical linear algebraic representation of layout| `LinearLayout` object                           |
| `NvidiaMmaEncodingAttr`      | Distributed      | NVIDIA MMA tensor core operand layout              | MMA version, warp counts, instruction shape    |
| `AMDMfmaEncodingAttr`        | Distributed      | AMD MFMA matrix multiply layouts                    | Version, instr shape, warps per CTA, transposed|
| `DotOperandEncodingAttr`     | Distributed      | Dot operator operand view of parent MMA layout     | `opIdx`, parent encoding, `kWidth`              |
| `SliceEncodingAttr`          | Distributed      | Sliced derived layouts                              | Sliced dimension, parent layout                 |
| `SwizzledSharedEncodingAttr` | Shared memory    | XOR-based swizzling for shared memory bank conflict avoidance | `vec`, `perPhase`, `maxPhase`, `order`, `CGA` |
| `NVMMASharedEncodingAttr`    | Shared memory    | NVIDIA MMA shared memory layout with hardware swizzle | Swizzle byte width, padded flags, CGA layout  |
| `AMDRotatingSharedEncodingAttr` | Shared memory| AMD rotating swizzle encoding                      | `vec`, `perPhase`, `maxPhase`, `order`, `CGA` |

---

# References and Sources

- `include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:10-1340`  
- `lib/Dialect/TritonGPU/IR/Dialect.cpp:12-210`  
- `lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:49-194`  
- `lib/Dialect/TritonGPU/Transforms/Utility.cpp:31-89`  
- `lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:42-111`  
- `lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:1-200`  
- `unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp:62-75`

---

# Page: LinearLayout System

# LinearLayout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Tools/GenericSwizzling.h](include/triton/Tools/GenericSwizzling.h)
- [include/triton/Tools/LayoutUtils.h](include/triton/Tools/LayoutUtils.h)
- [include/triton/Tools/LinearLayout.h](include/triton/Tools/LinearLayout.h)
- [lib/Tools/GenericSwizzling.cpp](lib/Tools/GenericSwizzling.cpp)
- [lib/Tools/LayoutUtils.cpp](lib/Tools/LayoutUtils.cpp)
- [lib/Tools/LinearLayout.cpp](lib/Tools/LinearLayout.cpp)
- [python/triton/experimental/gsan/src/Hash.cuh](python/triton/experimental/gsan/src/Hash.cuh)
- [third_party/amd/CMakeLists.txt](third_party/amd/CMakeLists.txt)
- [third_party/nvidia/CMakeLists.txt](third_party/nvidia/CMakeLists.txt)
- [unittest/Analysis/CMakeLists.txt](unittest/Analysis/CMakeLists.txt)
- [unittest/CMakeLists.txt](unittest/CMakeLists.txt)
- [unittest/Dialect/TritonGPU/CMakeLists.txt](unittest/Dialect/TritonGPU/CMakeLists.txt)
- [unittest/Dialect/TritonGPU/PaddedTest.cpp](unittest/Dialect/TritonGPU/PaddedTest.cpp)
- [unittest/Dialect/TritonGPU/SwizzleTest.cpp](unittest/Dialect/TritonGPU/SwizzleTest.cpp)
- [unittest/Tools/LinearLayoutTest.cpp](unittest/Tools/LinearLayoutTest.cpp)

</details>



## Purpose and Scope

The LinearLayout System provides a **canonical mathematical representation** for all layout encodings in TritonGPU. It acts as a universal intermediate representation that enables reasoning about data distribution across the GPU's compute hierarchy (threads, warps, blocks) in a uniform way, independent of the specific encoding format [include/triton/Tools/LinearLayout.h:24-31]().

This page covers the structure and operations of the `LinearLayout` abstraction. For information about specific layout encoding attributes (e.g., `BlockedEncodingAttr`, `NvidiaMmaEncodingAttr`), see **3.3 Layout Encoding Attributes**. For shared memory layouts, see **3.5 Memory Descriptors and Shared Memory Layouts**.

---

## What is LinearLayout?

`LinearLayout` is a mathematical structure that represents how tensor elements are distributed across GPU computational units using **linear algebra**. It maps from the GPU's hierarchical compute structure (registers, lanes, warps, blocks) to logical tensor coordinates [include/triton/Tools/LinearLayout.h:24-31]().

The key insight is that most GPU layouts can be expressed as a **linear transformation** defined by a set of basis vectors [include/triton/Tools/LinearLayout.h:33-49](). This canonical representation enables:
- **Layout comparison**: Determine if two different encodings represent the same data distribution [lib/Dialect/TritonGPU/IR/Dialect.cpp:157-165]().
- **Layout composition**: Combine layouts (e.g., CTA layout + CGA layout) [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:95-96]().
- **Layout inference**: Deduce output layouts from input layouts for operations, such as reshape or transpose [lib/Dialect/TritonGPU/IR/Dialect.cpp:106-112]().
- **Optimization**: Identify when layout conversions are no-ops or can be done efficiently [lib/Dialect/TritonGPU/IR/Dialect.cpp:83-89]().

### System Entity Mapping

Title: LinearLayout Integration in Triton GPU Dialect
```mermaid
graph TB
    subgraph "Hardware Hierarchy (Input Space)"
        R["'register'<br/>Elements per thread"]
        L["'lane'<br/>Threads in warp"]
        W["'warp'<br/>Warps in CTA"]
        B["'block'<br/>CTAs in cluster"]
    end
    
    subgraph "Core Abstraction"
        LL["class LinearLayout<br/>(triton/Tools/LinearLayout.h)"]
        Bases["BasesT bases<br/>(Linear Mapping)"]
    end
    
    subgraph "MLIR Integration"
        Attr["class LinearEncodingAttr<br/>(TritonGPUAttrDefs.td)"]
        Conv["toLinearLayout()<br/>(LinearLayoutConversions.h)"]
    end
    
    subgraph "Logical Space (Output)"
        D0["'dim0'"]
        D1["'dim1'"]
        DN["'dimN'"]
    end
    
    R & L & W & B --> LL
    LL --> Bases
    Bases --> D0 & D1 & DN
    
    LL -- wraps into --> Attr
    Conv -- produces --> LL
```
Sources: [include/triton/Tools/LinearLayout.h:24-91](), [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:23-45](), [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:908-915]()

---

## LinearLayout Structure

### Input and Output Dimensions

A `LinearLayout` has two types of dimensions:

**Input Dimensions** (for distributed/register layouts) [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:23-28]():
- `"register"`: Elements held by a single thread.
- `"lane"`: Threads within a warp (typically 32 for NVIDIA, 64 for AMD).
- `"warp"`: Warps within a CTA/block.
- `"block"`: Blocks in a cluster (CGA).

**Input Dimensions** (for shared memory layouts) [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:30-36]():
- `"offset"`: The n'th element in the allocation within a thread block.
- `"block"`: Blocks in a cluster.

**Output Dimensions** [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:38-42]():
- `"dim0"`, `"dim1"`, ..., `"dimN"`: The location in the n'th logical dimension of the output tensor.

Sources: [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:22-45](), [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:27-31]()

### Bases Representation

The core of `LinearLayout` is a mapping from input dimensions to **bases** (vectors) [include/triton/Tools/LinearLayout.h:49-53]().

```cpp
using BasesT = llvm::MapVector<StringAttr, std::vector<std::vector<int32_t>>>;
```

Each basis vector represents how incrementing a particular bit in the input dimension affects the output coordinates [include/triton/Tools/LinearLayout.h:49-53](). For a rank-N tensor, each basis is an N-element vector.

#### Example: Simple 1D Blocked Layout
Consider a 1D tensor of 16 elements.
```cpp
// register: size 1, lane: size 4, warp: size 4, block: size 1
LinearLayout({
  {"lane",     {{1}, {2}}},           // bits 0-1 of lane map to output bits 0-1
  {"warp",     {{4}, {8}}},           // bits 0-1 of warp map to output bits 2-3
}, {"dim0"})
```
Sources: [unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp:152-163](), [include/triton/Tools/LinearLayout.h:49-64]()

---

## Encoding to LinearLayout Conversions

Every layout encoding attribute in TritonGPU can be converted to a `LinearLayout`. The conversion system is organized around the `toLinearLayout()` family of functions [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:50-56]().

Title: Layout Conversion Flow
```mermaid
graph LR
    subgraph "Source Encodings"
        Blocked["BlockedEncodingAttr"]
        NvMMA["NvidiaMmaEncodingAttr"]
        DotOp["DotOperandEncodingAttr"]
        Shared["SwizzledSharedEncodingAttr"]
        NVMMAShared["NVMMASharedEncodingAttr"]
        MFMA["AMDMfmaEncodingAttr"]
    end
    
    subgraph "Conversion Logic"
        Cnv["toLinearLayout()<br/>(LinearLayoutConversions.cpp)"]
    end
    
    subgraph "Canonical Form"
        LL["LinearLayout Instance"]
    end
    
    Blocked & NvMMA & DotOp & Shared & NVMMAShared & MFMA --> Cnv
    Cnv --> LL
```
Sources: [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:1-21](), [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:50-56]()

### Key Conversion Functions

| Function | Purpose |
|----------|---------|
| `toLinearLayout(RankedTensorType)` | Main entry point for tensor types [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:50](). |
| `toLinearLayout(MemDescType)` | Entry point for memory descriptors [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:51](). |
| `swizzledSharedToLinearLayout()` | Converts standard swizzled shared memory [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:50-96](). |
| `nvmmaSharedToLinearLayout()` | Converts NVIDIA-specific MMA shared layouts [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:77-80](). |
| `combineCtaCgaWithShape()` | Combines CTA and CGA layouts for a specific tensor shape [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:102-103](). |

### BlockedEncodingAttr Conversion
The conversion follows the `order` of the blocked layout, assigning bases to `"register"`, `"lane"`, `"warp"`, and `"block"` dimensions based on `sizePerThread`, `threadsPerWarp`, and `warpsPerCTA`.

### MMA Layout Conversions
MMA layouts are specialized for hardware matrix engines.
- **NVIDIA MMA**: Maps threads and registers to fragments based on instruction shape (e.g., 16x8x16) [unittest/Dialect/TritonGPU/DialectTest.cpp:66-70]().
- **AMD MFMA**: Configures layouts based on instruction shape and element bitwidth [unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp:62-75]().

### Shared Memory Layout Conversions
Shared memory layouts include swizzling to avoid bank conflicts.
- **SwizzledShared**: Implements the `((c / vec) ^ (r / perPhase)) * vec` pattern (simplified) [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:80-84]().
- **NVMMAShared**: Uses `getCoreMatrixLinearLayout()` to define the 8x8 core matrix tiling [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:154-195]().
- **AMDRotating**: Implements rotating swizzle patterns for AMD LDS [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:99-149]().

---

## LinearEncodingAttr: MLIR Wrapper

`LinearEncodingAttr` is an MLIR attribute that wraps a `LinearLayout` for use in the IR [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:908-915](). It implements the `DistributedEncodingTrait`, allowing it to participate in standard TritonGPU transformations.

### Key Methods
- `getTotalElemsPerThread()`: Calculates the total registers required [lib/Dialect/TritonGPU/IR/Dialect.cpp:126-129]().
- `getUniqueElemsPerThread()`: Calculates elements per thread ignoring register broadcasting [lib/Dialect/TritonGPU/IR/Dialect.cpp:131-136]().
- `getElemsPerThread()`: Calculates elements per dimension [lib/Dialect/TritonGPU/IR/Dialect.cpp:138-142]().

Sources: [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:908-961](), [lib/Dialect/TritonGPU/IR/Dialect.cpp:126-142]()

---

## Caching System

To avoid repeated expensive conversions, the `TritonGPUDialect` maintains thread-safe caches for `LinearLayout` and `LinearEncodingAttr` [include/triton/Dialect/TritonGPU/IR/Dialect.h:70-89]().

```cpp
// Cache key consists of tensor shape and the source encoding attribute
using CacheKey = std::tuple<std::vector<int64_t>, mlir::Attribute>;
```
Sources: [include/triton/Dialect/TritonGPU/IR/Dialect.h:25-92](), [lib/Dialect/TritonGPU/IR/Dialect.cpp:46-59]()

---

## Integration with Compiler Passes

The LinearLayout system is used extensively in lowering and optimization:

1.  **ViewOpToLLVM**: Uses `toLinearLayout` during `JoinOp` conversion to determine register mapping and contiguity [lib/Conversion/TritonGPUToLLVM/ViewOpToLLVM.cpp:149-163]().
2.  **Layout Inference**: The `DialectInferLayoutInterface` uses LinearLayouts to implement reshape and transpose inference by checking if the flattened C-contiguous layouts match [unittest/Dialect/TritonGPU/DialectTest.cpp:184-187]().
3.  **Memory Allocation**: `chooseShemLayoutForRegToRegConversion` uses LinearLayouts to define the mapping between registers and shared memory offsets during layout conversion [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:132-134]().
4.  **Generic Swizzling**: The `triton::gpu::optimalSwizzling` and `triton::gpu::optimalSwizzlingLdSt` functions in `GenericSwizzling.h` leverage `LinearLayout` to find optimal swizzling patterns for shared memory access, minimizing bank conflicts [include/triton/Tools/GenericSwizzling.h:44-54](). This involves analyzing source and destination layouts (`src`, `dst`) and shared memory layouts (`smem`) to determine the best `LocalMemOpTile` configuration [include/triton/Tools/GenericSwizzling.h:22-37](). The `bankConflictsLdSt` and `bankConflictsMemDesc` functions also use `LinearLayout` to quantify bank conflicts for given layouts [include/triton/Tools/GenericSwizzling.h:56-66]().

Sources: [lib/Conversion/TritonGPUToLLVM/ViewOpToLLVM.cpp:149-163](), [unittest/Dialect/TritonGPU/DialectTest.cpp:184-187](), [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:132-134](), [include/triton/Tools/GenericSwizzling.h:44-66](), [include/triton/Tools/GenericSwizzling.h:22-37]()

---

## Summary of Operations

The `LinearLayout` class supports several algebraic operations [include/triton/Tools/LinearLayout.h:95-107]():

| Operation | Method | Description |
|-----------|--------|-------------|
| **Multiplication** | `operator*` | Combines two layouts by appending or merging input dimensions [unittest/Tools/LinearLayoutTest.cpp:68-77](). |
| **Composition** | `compose` | Chains two layouts (L1 ∘ L2). |
| **Inversion** | `invertAndCompose` | Finds the mapping from one layout's output to another's input [lib/Tools/LayoutUtils.cpp:39-41](). |
| **Transpose** | `transposeOuts` | Reorders the output dimensions [unittest/Tools/LinearLayoutTest.cpp:149-162](). |
| **Flattening** | `flattenIns` / `flattenOuts` | Collapses multiple dimensions into a single linear dimension [lib/Dialect/TritonGPU/IR/Dialect.cpp:75-76]().
| **Sublayout** | `sublayout` | Extracts a sub-layout for a subset of input and output dimensions [lib/Tools/LayoutUtils.cpp:15](). |
| **Reshaping** | `reshapeIns` / `reshapeOuts` | Changes the shape of input or output dimensions while preserving the total size [lib/Tools/LinearLayout.cpp:200-201](). |
| **Concatenation** | `concatIns` / `concatOuts` | Combines two layouts along their input or output dimensions, requiring disjoint dimensions [unittest/Tools/LinearLayoutTest.cpp:133-137](). |
| **Identity Creation** | `identity1D` | Creates a 1D identity layout [unittest/Tools/LinearLayoutTest.cpp:41-45](). |
| **Zero Layout Creation** | `zeros1D` | Creates a 1D layout where all bases map to zero [unittest/Tools/LinearLayoutTest.cpp:63-66](). |
| **Size Adjustment** | `ensureLayoutNotLargerThan` / `ensureLayoutNotSmallerThan` | Adjusts the output dimension sizes of a layout to fit a target shape [include/triton/Tools/LayoutUtils.h:69-71](), [include/triton/Tools/LayoutUtils.h:80-82](). |

Sources: [include/triton/Tools/LinearLayout.h:95-107](), [unittest/Tools/LinearLayoutTest.cpp:68-162](), [lib/Tools/LayoutUtils.cpp:39-41](), [lib/Tools/LayoutUtils.cpp:15](), [lib/Tools/LinearLayout.cpp:200-201](), [unittest/Tools/LinearLayoutTest.cpp:133-137](), [unittest/Tools/LinearLayoutTest.cpp:41-45](), [unittest/Tools/LinearLayoutTest.cpp:63-66](), [include/triton/Tools/LayoutUtils.h:69-71](), [include/triton/Tools/LayoutUtils.h:80-82]()

---

# Page: Memory Descriptors and Shared Memory Layouts

# Memory Descriptors and Shared Memory Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/Triton/IR/CMakeLists.txt](include/triton/Dialect/Triton/IR/CMakeLists.txt)
- [include/triton/Dialect/Triton/IR/TritonTypeInterfaces.td](include/triton/Dialect/Triton/IR/TritonTypeInterfaces.td)
- [include/triton/Dialect/Triton/IR/TritonTypes.td](include/triton/Dialect/Triton/IR/TritonTypes.td)
- [include/triton/Dialect/Triton/IR/Types.h](include/triton/Dialect/Triton/IR/Types.h)
- [include/triton/Dialect/TritonGPU/IR/Dialect.h](include/triton/Dialect/TritonGPU/IR/Dialect.h)
- [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h](include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td](include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td](include/triton/Dialect/TritonGPU/IR/TritonGPUDialect.td)
- [include/triton/Dialect/TritonGPU/Transforms/Utility.h](include/triton/Dialect/TritonGPU/Transforms/Utility.h)
- [include/triton/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt](include/triton/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt)
- [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUDialect.td](include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUDialect.td)
- [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUTypes.td](include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUTypes.td)
- [lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp](lib/Conversion/TritonGPUToLLVM/TypeConverter.cpp)
- [lib/Dialect/Triton/IR/Types.cpp](lib/Dialect/Triton/IR/Types.cpp)
- [lib/Dialect/TritonGPU/IR/Dialect.cpp](lib/Dialect/TritonGPU/IR/Dialect.cpp)
- [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp](lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp](lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/Utility.cpp](lib/Dialect/TritonGPU/Transforms/Utility.cpp)
- [lib/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt](lib/Dialect/TritonNvidiaGPU/IR/CMakeLists.txt)
- [test/TritonGPU/combine.mlir](test/TritonGPU/combine.mlir)
- [unittest/Dialect/TritonGPU/DialectTest.cpp](unittest/Dialect/TritonGPU/DialectTest.cpp)
- [unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp](unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp)

</details>



## Purpose and Scope

This page documents the memory descriptor system and shared memory layouts in Triton. Memory descriptors represent handles to GPU memory allocations (shared memory or tensor memory) with associated layout information, enabling explicit control over data placement and access patterns in Triton kernels. This page covers:

- Memory descriptor types (`MemDescType`) and their associated memory spaces.
- Shared memory layout encodings (`SwizzledSharedEncodingAttr`, `NVMMASharedEncodingAttr`, etc.).
- Tensor memory layouts for NVIDIA Blackwell architecture.
- Operations on memory descriptors (allocation, load, store, slicing, reshaping).
- The use of `LinearLayout` for canonical representation of memory mappings.

**Sources:** [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:10-15](), [include/triton/Dialect/TritonGPU/IR/Dialect.h:98-102](), [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:30-45]()

---

## Memory Descriptor System Overview

Memory descriptors are first-class values in TritonGPU IR that represent handles to memory regions with associated layout metadata. Unlike distributed tensors (which represent values distributed across threads), memory descriptors represent shared memory or device-specific memory allocations that can be accessed by multiple threads. The C++ type is `mlir::triton::gpu::MemDescType`, and the memory space is defined via attributes like `SharedMemorySpaceAttr`.

### System Architecture: From IR to Memory Space
```mermaid
graph TB
    subgraph "Triton Memory Entities"
        MemDescType["MemDescType (C++ Class)<br/>lib/Dialect/TritonGPU/IR/Types.h"]
        LocalAllocOp["LocalAllocOp (Operation)<br/>ttg.local_alloc"]
        LocalLoadOp["LocalLoadOp (Operation)<br/>ttg.local_load"]
        LocalStoreOp["LocalStoreOp (Operation)<br/>ttg.local_store"]
    end

    subgraph "Layout Encodings (Attributes)"
        Swizzled["SwizzledSharedEncodingAttr<br/>#ttg.swizzled_shared"]
        NVMMAShared["NVMMASharedEncodingAttr<br/>#ttg.nvmma_shared"]
        AMDRotating["AMDRotatingSharedEncodingAttr<br/>#ttg.amd_rotating_shared"]
    end

    subgraph "Hardware Targets"
        SMem["Shared Memory (SRAM)"]
        TMem["Tensor Memory (Blackwell TMEM)"]
    end

    LocalAllocOp -->|returns| MemDescType
    MemDescType -->|contains| Swizzled
    MemDescType -->|contains| NVMMAShared
    LocalLoadOp -->|reads| MemDescType
    LocalStoreOp -->|writes| MemDescType
    MemDescType -.->|maps to| SMem
    MemDescType -.->|maps to| TMem
```
**Diagram: Relationship between Memory Descriptor types and Operations.**
**Sources:** [include/triton/Dialect/TritonGPU/IR/Dialect.h:98-102](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:33-36](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:61-70]()

The memory descriptor system supports two primary memory spaces:
- **Shared Memory**: GPU-shared memory accessible by all threads in a CTA. Created via `ttg.local_alloc` [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:37-38]().
- **Tensor Memory (TMEM)**: Blackwell-specific on-chip memory for matrix operations, represented by `TensorMemoryEncodingAttr` [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:18-20]().

Key helper functions in the C++ API include `getShapePerCTA()` and `getEncodingFromDescriptor()`, which is used during TMA (Tensor Memory Accelerator) lowering to determine the underlying shared encoding from a descriptor handle [include/triton/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.h:19-21]().

---

## Shared Memory Layout Encodings

Shared memory layouts describe how tensor elements are mapped to shared memory addresses. Different layouts optimize for hardware constraints like bank conflicts.

### SwizzledSharedEncodingAttr

`SwizzledSharedEncodingAttr` applies XOR-based swizzling to shared memory addresses. The swizzling pattern is controlled by:

| Parameter | Description |
|-----------|-------------|
| `vec` | Number of elements swizzled together as a unit [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:95](). |
| `perPhase` | Number of rows per swizzling phase [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:96](). |
| `maxPhase` | Maximum phase value for XOR swizzling [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:97](). |
| `order` | The fastest-changing axis first [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:98](). |

The conversion to `LinearLayout` for this attribute uses a 2D basis construction where the row dimension is XORed with the column dimension based on `vec`, `perPhase`, and `maxPhase` [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:75-86]().

**Sources:** [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td:10-100](), [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:50-96]()

### NVMMASharedEncodingAttr

`NVMMASharedEncodingAttr` represents the shared memory layout required for NVIDIA MMAv3 (Hopper) and MMAv5 (Blackwell) matrix operations. It handles specific hardware requirements like `swizzlingByteWidth` and `fp4Padded` for Blackwell FP4 operations [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:154-166]().

```mermaid
graph LR
    subgraph "NVMMAShared Layout Logic"
        InputShape["Tensor Shape"]
        BitWidth["Element BitWidth"]
        SwizzleWidth["Swizzling ByteWidth"]
        Fp4Pad["isFp4Padded"]
    end

    subgraph "getTMABlockShape Implementation"
        TMAFunc["getTMABlockShape()<br/>TMAUtilities.h"]
        Logic["Computes hardware-aligned<br/>block dimensions"]
    end

    InputShape --> TMAFunc
    BitWidth --> TMAFunc
    SwizzleWidth --> TMAFunc
    Fp4Pad --> TMAFunc
    TMAFunc --> Logic
    Logic --> Output["TMA Block Shape<br/>(e.g., 128x64)"]
```
**Diagram: Mapping logic for NVMMAShared block shapes.**
**Sources:** [include/triton/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.h:27-35](), [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:154-165]()

---

## Tensor Memory Accelerator (TMA) and Descriptors

In modern NVIDIA architectures, Triton uses **Tensor Descriptors** (`!tt.tensordesc`) to interface with the TMA hardware.

### TMA Lowering Flow
The `TMALowering` pass transforms high-level descriptor operations into architecture-specific asynchronous copies:

1.  **Descriptor Extraction**: The pass calls `getEncodingFromDescriptor` to determine the shared memory layout needed for the destination buffer [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:33]().
2.  **Buffer Allocation**: It creates a `ttg.local_alloc` with the inferred encoding [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:37-38]().
3.  **Barrier Initialization**: TMA requires hardware barriers. The pass inserts `ttng.init_barrier` and `ttng.barrier_expect` [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:49-55]().
4.  **Async Copy**: The operation is lowered to `ttng.async_tma_copy_global_to_local` [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:72-74]().
5.  **Synchronization**: `ttng.wait_barrier` ensures data is ready before consumption [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:58]().

**Sources:** [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:26-62](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:73-98]()

---

## Memory Descriptor Operations

Memory descriptors support several IR operations for manipulation:

| Operation | Purpose | Implementation Location |
|-----------|---------|-------------------------|
| `ttg.local_alloc` | Allocates shared memory or TMEM with a specific layout. | [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:37]() |
| `ttg.local_load` | Loads data from a memory descriptor into a distributed register tensor. | [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:60]() |
| `ttg.local_store` | Stores a register tensor into a memory descriptor. | [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:80]() |
| `ttg.memdesc_reshape` | Reshapes a memory descriptor without changing the underlying allocation. | [unittest/Dialect/TritonGPU/DialectTest.cpp:137-139]() |

### Pipelining with Descriptors
The `TMAStoresPipeline` pass optimizes memory descriptors by reusing allocations for stores of the same shape and type, which saves shared memory [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:115-127](). It inserts `ttng.fence_async_shared` to ensure memory consistency during asynchronous TMA transfers [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:81]().

**Sources:** [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:58-98](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:100-119]()

---

## Layout Conversion to LinearLayout

All layouts, including shared memory encodings, can be converted to a `LinearLayout` for canonical analysis. The `TritonGPUDialect::toLinearEncoding` function manages this conversion and uses a `LinearEncodingCache` to avoid redundant computations [lib/Dialect/TritonGPU/IR/Dialect.cpp:46-59]().

### Swizzling and Bank Mapping
The `chooseShemLayoutForRegToRegConversion` function determines the optimal shared memory layout for register-to-register conversions, ensuring that vectorization is maintained while minimizing bank conflicts [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h:132-134](). For AMD architectures, `AMDRotatingSharedEncodingAttr` provides a specialized rotating swizzle pattern to optimize LDS access [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:99-149]().

**Sources:** [lib/Dialect/TritonGPU/IR/Dialect.cpp:46-89](), [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:50-149](), [include/triton/Dialect/TritonGPU/IR/Dialect.h:90-92]()

---

# Page: TritonNvidiaGPU Dialect and NVWS

# TritonNvidiaGPU Dialect and NVWS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h](include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h)
- [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUAttrDefs.td](include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUAttrDefs.td)
- [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td](include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td)
- [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp](lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp)
- [lib/Dialect/TritonNvidiaGPU/IR/Ops.cpp](lib/Dialect/TritonNvidiaGPU/IR/Ops.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/PromoteLHSToTMem.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/PromoteLHSToTMem.cpp)
- [test/Conversion/tritonnvidiagpu_to_llvm.mlir](test/Conversion/tritonnvidiagpu_to_llvm.mlir)
- [test/NVWS/invalid.mlir](test/NVWS/invalid.mlir)
- [test/NVWS/lower_warp_group.mlir](test/NVWS/lower_warp_group.mlir)
- [test/NVWS/ops.mlir](test/NVWS/ops.mlir)
- [test/TritonGPU/promote-lhs-to-tmem.mlir](test/TritonGPU/promote-lhs-to-tmem.mlir)
- [test/TritonNvidiaGPU/invalid.mlir](test/TritonNvidiaGPU/invalid.mlir)
- [test/TritonNvidiaGPU/ops.mlir](test/TritonNvidiaGPU/ops.mlir)
- [test/TritonNvidiaGPU/test_promotion_to_tensor_memory.mlir](test/TritonNvidiaGPU/test_promotion_to_tensor_memory.mlir)
- [third_party/nvidia/include/Dialect/NVWS/IR/CMakeLists.txt](third_party/nvidia/include/Dialect/NVWS/IR/CMakeLists.txt)
- [third_party/nvidia/include/Dialect/NVWS/IR/Dialect.h](third_party/nvidia/include/Dialect/NVWS/IR/Dialect.h)
- [third_party/nvidia/include/Dialect/NVWS/IR/NVWSAttrDefs.td](third_party/nvidia/include/Dialect/NVWS/IR/NVWSAttrDefs.td)
- [third_party/nvidia/include/Dialect/NVWS/IR/NVWSDialect.td](third_party/nvidia/include/Dialect/NVWS/IR/NVWSDialect.td)
- [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td](third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td)
- [third_party/nvidia/include/Dialect/NVWS/IR/NVWSTypes.td](third_party/nvidia/include/Dialect/NVWS/IR/NVWSTypes.td)
- [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp](third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/BarrierOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/BarrierOpToLLVM.cpp)

</details>



This page documents the TritonNvidiaGPU dialect, which provides NVIDIA GPU-specific operations and attributes, and the NVWS (NVIDIA Warp Specialization) dialect, used by the NVIDIA backend for advanced warp management. These dialects enable fine-grained control over hardware features like Tensor Memory (TMEM), Tensor Cores (TCGen5), mbarriers, and Cooperative Group Arrays (CGA) on NVIDIA GPUs, particularly for Hopper and Blackwell architectures.

## TritonNvidiaGPU Dialect

The `triton.nvidia_gpu` dialect (`ttng`) introduces operations and attributes that map directly to NVIDIA GPU hardware features, allowing for optimized code generation.

### Tensor Memory (TMEM)

TMEM is a specialized memory space on NVIDIA GPUs (Blackwell architecture and later) designed for efficient access by Tensor Cores. The `ttng` dialect provides mechanisms to define and interact with TMEM.

#### `ttng.tensor_memory_encoding` Attribute

The `ttng.tensor_memory_encoding` attribute [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUAttrDefs.td:96-133]() describes how data is laid out in TMEM.
It includes parameters such as:
*   `blockM`, `blockN`: Dimensions of the data blocks.
*   `colStride`: The stride in elements along the column dimension. A `colStride` of 1 indicates packed memory.
*   `CGALayout`: Specifies the Cooperative Group Array (CGA) layout for the memory.
*   `twoCTAs`: A boolean indicating if the memory is laid out for a two-CTA mode.
*   `fp4Padded`: A boolean indicating if FP4 data is padded.

The `getTmemAllocSizes` function [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp:129-152]() calculates the number of rows and columns required for a given `MemDescType` in TMEM. The `getTMemSubSliceOffset` function [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp:154-161]() computes the offset for a sub-slice within TMEM.

#### `ttng.tensor_memory_scales_encoding` Attribute

This attribute [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUAttrDefs.td:135-157]() describes the layout of tensor memory scales, which are used in scaled matrix multiplications. It specifies that scales are organized as multiple copies of 32x4x4B blocks, duplicated over 4 warps to fill 128 rows of TMEM. The `blockRepOrder` parameter determines the ordering of repeated scale blocks along TMEM columns, which is crucial for hardware instruction layout, especially for Rubin NVFP4. The `getTensorMemoryScalesBlockRepOrder` function [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp:111-127]() determines this ordering based on the operation and data types.

#### TMEM Access Atoms

The `TMemAccessAtom` enum [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h:111-112]() defines different granularities for TMEM load/store operations, such as `I32x32b`, `I16x64b`, etc. Functions like `getElementsPerThread` [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h:114-125]() and `getOpShape` [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h:127-141]() provide details about these access patterns.

#### `ttng.async_tma_gather` Operation

The `ttng.async_tma_gather` operation [test/TritonNvidiaGPU/ops.mlir:103-114]() performs an asynchronous gather operation from global memory into shared memory using a Tensor Memory Access (TMA) descriptor. This operation is crucial for overlapping computation with memory transfers.

Sources:
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUAttrDefs.td:96-133]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUAttrDefs.td:135-157]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h:111-112]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h:114-125]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h:127-141]()
* [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp:111-127]()
* [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp:129-152]()
* [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp:154-161]()
* [test/TritonNvidiaGPU/ops.mlir:103-114]()

### Tensor Cores (TCGen5)

The `ttng` dialect supports Tensor Core operations, specifically `tc_gen5_mma` for Blackwell architecture (SM100+).

#### `ttng.tc_gen5_mma` Operation

The `ttng.tc_gen5_mma` operation [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:190-209]() performs a Tensor Core matrix multiply-accumulate operation. It takes two input memory descriptors (`A` and `B`), an accumulator memory descriptor (`C`), a boolean for `accUse` (whether to accumulate into `C`), and a predicate. It can optionally take a barrier and a barrier predicate for asynchronous operations. This operation supports various data types, including FP8, FP16, BF16, and INT8. The `is_async` and `is_unsigned` attributes can be used to specify asynchronous execution and unsigned integer operations, respectively.

The `tc_gen5_mma_scaled` operation [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:211-236]() is a variant that supports scaled inputs, taking additional scale memory descriptors (`scale_a`, `scale_b`) and specifying the element types for the LHS and RHS operands (e.g., `lhs = e2m1 rhs = e5m2`).

The `resolvePackedArithInstructionSpec` function [lib/Dialect/TritonNvidiaGPU/IR/Ops.cpp:88-138]() determines the specific instruction signature for packed arithmetic operations based on operand and result types, including modifiers and operand suffixes. This allows for flexible mapping to PTX instructions.

Sources:
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:190-209]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:211-236]()
* [lib/Dialect/TritonNvidiaGPU/IR/Ops.cpp:88-138]()
* [test/TritonNvidiaGPU/ops.mlir:20-65]()
* [test/TritonNvidiaGPU/ops.mlir:67-101]()
* [test/TritonNvidiaGPU/invalid.mlir:11-17]()
* [test/TritonNvidiaGPU/invalid.mlir:30-35]()

### MBarrier Synchronization

The `ttng` dialect provides operations for managing mbarriers, a hardware synchronization primitive on NVIDIA GPUs.

#### `ttng.init_barrier` Operation

The `ttng.init_barrier` operation [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:238-246]() initializes an mbarrier with a given expected transaction count. This is used to set up the barrier before it is used for synchronization. The `InitBarrierOpConversion` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/BarrierOpToLLVM.cpp:162-173]() handles the lowering of this operation to LLVM IR, generating the appropriate PTX `mbarrier.init` instruction.

#### `ttng.inval_barrier` Operation

The `ttng.inval_barrier` operation [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:248-256]() invalidates an mbarrier. This is typically used to reset the barrier state.

#### `ttng.wait_barrier` Operation

The `ttng.wait_barrier` operation [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:258-266]() causes the current warp to wait until the mbarrier reaches a specific phase. It can optionally take a predicate to conditionally wait. The `wait_barrier` operation is lowered to a loop that repeatedly calls `mbarrier.try_wait.parity.shared::cta.b64` until the barrier is complete [test/Conversion/tritonnvidiagpu_to_llvm.mlir:63-84]().

#### `ttng.arrive_barrier` Operation

The `ttng.arrive_barrier` operation [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:268-276]() signals that the current warp has arrived at the mbarrier, incrementing its transaction count. It can also take an optional predicate. This operation is lowered to `mbarrier.arrive.shared::cta.b64` [test/Conversion/tritonnvidiagpu_to_llvm.mlir:99]().

#### `ttng.fence_async_shared` Operation

The `ttng.fence_async_shared` operation [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:81-93]() inserts a fence for proxy asynchronous operations in shared memory. The `FenceAsyncSharedOpConversion` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/BarrierOpToLLVM.cpp:121-137]() lowers this to an `NVVM::FenceProxyOp` with the appropriate kind (`async_shared`) and space (`shared_cluster` or `shared_cta`).

#### `ttng.fence_mbarrier_init_release_cluster` Operation

This operation [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:95-108]() inserts a fence for mbarrier initialization and release operations at the cluster scope. The `createFenceMBarrierInitReleaseCluster` function [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/BarrierOpToLLVM.cpp:43-48]() generates the PTX `fence.mbarrier_init.release.cluster` instruction.

Sources:
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:81-93]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:95-108]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:238-246]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:248-256]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:258-266]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:268-276]()
* [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/BarrierOpToLLVM.cpp:43-48]()
* [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/BarrierOpToLLVM.cpp:121-137]()
* [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/BarrierOpToLLVM.cpp:162-173]()
* [test/Conversion/tritonnvidiagpu_to_llvm.mlir:63-84]()
* [test/Conversion/tritonnvidiagpu_to_llvm.mlir:99]()

### Cooperative Group Arrays (CGA)

CGA is a feature that allows multiple Cooperative Thread Arrays (CTAs) to coordinate their execution. The `ttng` dialect provides operations for managing CGA-scoped synchronization.

#### `ttng.cluster_barrier` Operation

The `ttng.cluster_barrier` operation [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:123-123]() synchronizes all warps at the cluster scope. It lowers to a cluster arrive/wait pair. In warp-specialized kernels, this barrier is wrapped in a `ttg.warp_specialize` region.

#### Cluster Launch Control (CLC) Operations

For Blackwell (SM100+) and dynamic persistent kernels, the `ttng` dialect includes CLC operations:
*   `ttng.clc_try_cancel_sync`: Requests cancellation of a pending cluster [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:127-132]().
*   `ttng.clc_try_cancel`: Issues a `clusterlaunchcontrol.try_cancel` instruction to atomically cancel a pending cluster launch [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:134-159](). The result is written asynchronously to a shared memory buffer, and an mbarrier is signaled on completion.
*   `ttng.clc_load_result`: Loads the 128-bit CLC response from shared memory into registers [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:161-176]().

Sources:
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:123-123]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:127-132]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:134-159]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:161-176]()

### Other TritonNvidiaGPU Operations

#### `ttng.packed_arith` Operation

The `ttng.packed_arith` operation [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:59-79]() applies element-wise arithmetic using packed PTX instructions. It supports packed x2, mixed-precision, and FP8/FP4/UE8M0 x4 arithmetic. Instruction types, modifiers, and grouping are inferred from tensor types. FP4 uses lower-nibble-first i8 values along the inferred halved dimension. The `PackedArithTypeInfo` struct [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h:62-69]() and `PackedArithInstructionSpec` struct [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h:71-76]() define the properties of these packed arithmetic operations.

#### `ttng.cache_policy` Attribute

The `ttng.cache_policy` attribute [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUAttrDefs.td:24-42]() provides NVIDIA global-memory cache hints. It can specify a cache modifier, L1 eviction priority, L2 fractional eviction policy, and L2 prefetch size. This attribute is a performance hint and does not have memory-ordering semantics. The `CachePolicyAttr::verify` function [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp:55-92]() validates the correctness of the cache policy attributes.

Sources:
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:59-79]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUAttrDefs.td:24-42]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h:62-69]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/Dialect.h:71-76]()
* [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp:55-92]()

### TritonNvidiaGPU Dialect Structure

The `TritonNvidiaGPU` dialect is defined in `lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp` [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp:45-50]() and its operations are declared in `include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td` [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td:47-50](). It extends the base `Triton` and `TritonGPU` dialects.

The following diagram illustrates the relationship between the TritonNvidiaGPU dialect and its core components:

```mermaid
graph TD
    subgraph "TritonNvidiaGPU Dialect (ttng)"
        A[ttng.Dialect] --> B(Operations)
        A --> C(Attributes)
        B --> B1(TMEM Operations)
        B --> B2(TCGen5 Operations)
        B --> B3(MBarrier Operations)
        B --> B4(CGA Operations)
        B --> B5(Packed Arithmetic)

        C --> C1(ttng.tensor_memory_encoding)
        C --> C2(ttng.tensor_memory_scales_encoding)
        C --> C3(ttng.cache_policy)

        B1 --> B1a(ttng.async_tma_gather)
        B2 --> B2a(ttng.tc_gen5_mma)
        B2 --> B2b(ttng.tc_gen5_mma_scaled)
        B3 --> B3a(ttng.init_barrier)
        B3 --> B3b(ttng.inval_barrier)
        B3 --> B3c(ttng.wait_barrier)
        B3 --> B3d(ttng.arrive_barrier)
        B3 --> B3e(ttng.fence_async_shared)
        B3 --> B3f(ttng.fence_mbarrier_init_release_cluster)
        B4 --> B4a(ttng.cluster_barrier)
        B4 --> B4b(ttng.clc_try_cancel_sync)
        B4 --> B4c(ttng.clc_try_cancel)
        B4 --> B4d(ttng.clc_load_result)
        B5 --> B5a(ttng.packed_arith)

        C1 --> C1a(blockM, blockN, colStride, CGALayout, twoCTAs, fp4Padded)
        C2 --> C2a(CGALayout, blockRepOrder)
        C3 --> C3a(cache_modifier, l1, l2_primary, l2_secondary, l2_fraction, l2_prefetch_size)
    end
```
Title: TritonNvidiaGPU Dialect Components
Sources:
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUAttrDefs.td]()
* [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOps.td]()
* [lib/Dialect/TritonNvidiaGPU/IR/Dialect.cpp]()

## NVWS Warp Specialization Dialect

The NVWS (NVIDIA Warp Specialization) dialect provides operations for managing warp specialization, a technique to partition work among different warps within a Cooperative Thread Array (CTA). This allows for more efficient resource utilization and optimized execution paths for specific warp roles.

### Core Concepts

*   **Warp Group**: A collection of warps that cooperate on a task. The `nvws.warp_group` operation [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:42-44]() defines such a group.
*   **Partition**: A subset of warps within a warp group, each assigned a specific role or task.
*   **Asynchronous Reference (ARef)**: A mechanism to manage asynchronous data transfers and dependencies between warps.

### NVWS Operations

#### `nvws.warp_group` Operation

The `nvws.warp_group` operation [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:42-44]() defines a region where warps are specialized. It can contain multiple regions, each representing a partition with a specified number of warps. The `WarpGroupOp::verify` function [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp:165-180]() ensures that the number of warps matches the number of regions and that results are yielded correctly.

```mlir
// Example of nvws.warp_group with two partitions
nvws.warp_group
partition0 num_warps(8) {
  // Operations for partition 0
  nvws.warp_group.return
}
partition1 num_warps(4) {
  // Operations for partition 1
  nvws.warp_group.return
}
```
Sources:
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:42-44]()
* [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp:165-180]()
* [test/NVWS/ops.mlir:73-87]()

#### ARef Operations

ARef operations are central to managing asynchronous data flow in warp-specialized kernels.

*   **`nvws.aref.create`**: Creates an asynchronous reference from a variadic number of buffers [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:46-63](). The inputs are expected to be array-like (Tensor, MemDesc) with matching first axis for multi-buffering. The `ArefCreateOp::verify` function [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp:23-45]() checks for valid input types and ensures that the buffers are not used elsewhere, guaranteeing async safety.

*   **`nvws.aref.phi`**: Selects a local or remote ARef value based on partition ownership [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:65-78](). This operation is resolved during partition-loop construction. The `ArefPhiOp::verify` function [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp:74-99]() validates that operands have disjoint partition ownership and that the union of operand partitions matches the phi's partition set.

*   **`nvws.aref.buffer`**: Retrieves a buffer from an ARef at a specific stage [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:80-97]().

*   **`nvws.aref.get.enter`**: Enters a region where data can be read from an ARef buffer [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:99-120](). These regions can span multiple iterations. The `ArefGetEnterOp::verify` function [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp:158-163]() validates the types of the ARef and the returned buffers.

*   **`nvws.aref.get.exit`**: Exits an ARef read region, indicating the buffer should no longer be used [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:122-141]().

*   **`nvws.aref.put.enter`**: Enters a region where data can be written to an ARef buffer [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:143-160](). The `ArefPutEnterOp::verify` function [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp:151-156]() validates the types of the ARef and the returned buffers.

*   **`nvws.aref.put.exit`**: Exits an ARef write region [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:162-181]().

Sources:
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:46-63]()
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:65-78]()
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:80-97]()
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:99-120]()
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:122-141]()
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:143-160]()
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:162-181]()
* [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp:23-45]()
* [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp:74-99]()
* [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp:151-156]()
* [third_party/nvidia/lib/Dialect/NVWS/IR/Ops.cpp:158-163]()
* [test/NVWS/ops.mlir:7-10]()
* [test/NVWS/ops.mlir:24-27]()
* [test/NVWS/ops.mlir:41-44]()
* [test/NVWS/ops.mlir:117-124]()

#### Token Operations

The NVWS dialect also includes operations for managing asynchronous tokens, which are used to track the completion of asynchronous tasks.

*   **`nvws.create_token`**: Creates a tensor of NVWS tokens [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:200-209]().
*   **`nvws.producer_acquire`**: Acquires a token for a producer, indicating it's about to start an asynchronous task [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:211-220]().
*   **`nvws.producer_commit`**: Commits a token, signaling that the producer's asynchronous task is complete [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:222-231]().
*   **`nvws.consumer_wait`**: Waits for a token to be committed by a producer [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:233-242]().
*   **`nvws.consumer_release`**: Releases a token after a consumer has finished processing the data [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:244-253]().

```mermaid
graph TD
    subgraph "NVWS Dialect"
        A[nvws.Dialect] --> B(Warp Group Operations)
        A --> C(ARef Operations)
        A --> D(Token Operations)

        B --> B1(nvws.warp_group)
        B --> B2(nvws.warp_group.return)

        C --> C1(nvws.aref.create)
        C --> C2(nvws.aref.phi)
        C --> C3(nvws.aref.buffer)
        C --> C4(nvws.aref.get.enter)
        C --> C5(nvws.aref.get.exit)
        C --> C6(nvws.aref.put.enter)
        C --> C7(nvws.aref.put.exit)

        D --> D1(nvws.create_token)
        D --> D2(nvws.producer_acquire)
        D --> D3(nvws.producer_commit)
        D --> D4(nvws.consumer_wait)
        D --> D5(nvws.consumer_release)
    end
```
Title: NVWS Dialect Components
Sources:
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td]()
* [test/NVWS/ops.mlir:100-108]()

Sources:
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:200-209]()
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:211-220]()
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:222-231]()
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:233-242]()
* [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:244-253]()
* [test/NVWS/ops.mlir:100-108]()

---

# Page: Compiler Transformations and Optimization Passes

# Compiler Transformations and Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/Transforms/Passes.h](include/triton/Dialect/TritonGPU/Transforms/Passes.h)
- [include/triton/Dialect/TritonGPU/Transforms/Passes.td](include/triton/Dialect/TritonGPU/Transforms/Passes.td)
- [lib/Dialect/TritonGPU/Transforms/CMakeLists.txt](lib/Dialect/TritonGPU/Transforms/CMakeLists.txt)
- [python/src/passes.cc](python/src/passes.cc)

</details>



This document describes the MLIR transformation passes that optimize TritonGPU IR (TTGIR) before lowering to LLVM IR. These passes operate on the `TritonGPU` dialect, which extends the base `Triton` dialect with layout encoding attributes that describe how tensor data is distributed across GPU threads, warps, and CTAs.

For details on the IR dialects themselves, see [MLIR Dialects and IR System](#3). For backend-specific lowering, see [Backend Compilation and Code Generation](#5). For the complete compilation pipeline context, see [System Architecture and Compilation Flow](#1.1).

## Overview of the Transformation Pipeline

The TritonGPU transformation pipeline operates between two key stages: after conversion from Triton IR (TTIR) to TritonGPU IR (TTGIR) and before lowering to LLVM IR. The primary goals are to:

1.  **Minimize layout conversions** by propagating layouts and eliminating redundant `ttg.convert_layout` operations.
2.  **Enable hardware acceleration** by transforming operations to use specialized instructions (MMA, MFMA, Tensor Cores).
3.  **Hide memory latency** through software pipelining and prefetching.
4.  **Optimize memory access patterns** through coalescing and layout selection.

### Optimization Flow and Code Entities

The following diagram maps the logical optimization stages to the primary C++ classes and functions responsible for the transformations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LProp["Layout Propagation"]
        MatAcc["Matmul Acceleration"]
        DotOpt["Dot Operand Optimization"]
        MemCoal["Memory Coalescing"]
        LoopPipe["Loop Pipelining"]
        WarpSpec["Warp Specialization"]
    end

    subgraph "Code Entity Space"
        LP_Pass["createTritonGPURemoveLayoutConversions"]
        AM_Pass["createTritonGPUAccelerateMatmul"]
        SD_Pass["createTritonGPUOptimizeDotOperands"]
        Coal_Pass["createTritonGPUCoalesce"]
        Pipe_Pass["createTritonGPUPipeline"]
        WS_Pass["createTritonGPUAutomaticWarpSpecialization"]
    end

    LProp --> LP_Pass
    MatAcc --> AM_Pass
    DotOpt --> SD_Pass
    MemCoal --> Coal_Pass
    LoopPipe --> Pipe_Pass
    WarpSpec --> WS_Pass

    LP_Pass -- "Removes redundant ttg.convert_layout" --> TritonGPUDialect
    AM_Pass -- "Transforms tt.dot to hardware MMA" --> TritonGPUDialect
    SD_Pass -- "Optimizes dot operand layouts" --> TritonGPUDialect
    Coal_Pass -- "Optimizes memory access patterns" --> TritonGPUDialect
    Pipe_Pass -- "Applies software pipelining" --> TritonGPUDialect
    WS_Pass -- "Partitions work across warps" --> TritonGPUDialect
```
Sources: [python/src/passes.cc:81-82](), [python/src/passes.cc:75](), [python/src/passes.cc:79-80](), [python/src/passes.cc:63](), [python/src/passes.cc:71](), [python/src/passes.cc:73-74]()

## Layout Encoding and Conversion Operations

Layout encodings are MLIR attributes attached to tensor types that describe data distribution. Key encoding types include:

| Encoding Type | Purpose | Example Use |
| :--- | :--- | :--- |
| `BlockedEncodingAttr` | General-purpose distributed layout | Default layout for most operations |
| `NvidiaMmaEncodingAttr` | Optimized for NVIDIA Tensor Cores | Matrix multiplication accumulator |
| `AMDMfmaEncodingAttr` | Optimized for AMD Matrix Cores | Matrix multiplication on AMD GPUs |
| `DotOperandEncodingAttr` | Specialized for dot product operands | Matrix multiplication inputs |
| `SliceEncodingAttr` | Reduced-dimension layout | Result of `reduce` operations |
| `SwizzledSharedEncodingAttr` | Swizzled shared memory layout | Avoiding bank conflicts in Smem |

The `ttg.convert_layout` operation changes a tensor's layout encoding:

```mlir
%1 = ttg.convert_layout %0 : tensor<64x64xf32, #blocked>
                            -> tensor<64x64xf32, #mma>
```

**Cost of Conversions**: Layout conversions typically require data movement through shared memory or warp shuffle instructions, making them expensive. The optimization passes aim to minimize these conversions while ensuring operations receive data in optimal layouts.

Sources: [include/triton/Dialect/TritonGPU/Transforms/Passes.td:200-202]()

## Layout Propagation and Conversion Removal

The `RemoveLayoutConversions` pass (`createTritonGPURemoveLayoutConversions`) is the primary optimization for eliminating redundant layout conversions [python/src/passes.cc:81-82](). It consists of two main components: `LayoutPropagation` and `LayoutRematerialization`.

For details, see [Layout Propagation and Conversion Removal](#4.1).

### LayoutPropagation Algorithm
The `LayoutPropagation` class implements a four-phase algorithm:
1.  **initAnchorLayout()**: Identifies "anchor" ops (Load, Store, Dot) that have layouts we want to preserve.
2.  **propagateLayout()**: Recursively propagates layouts to users and operands until a fix-point is reached.
3.  **resolveConflicts()**: Decides which layout to keep when multiple candidates exist.
4.  **rewrite()**: Walks the function in dominance order to rewrite the IR with the selected layouts.

### LayoutRematerialization
This class implements backward rematerialization to produce the result layout directly rather than converting it, which is often profitable for "cheap" operations like constants, splats, or elementwise arithmetic.

Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp]()

## Matrix Multiplication Acceleration

The `AccelerateMatmul` pass (`createTritonGPUAccelerateMatmul`) transforms `tt.dot` operations to use hardware matrix multiplication units (Tensor Cores) [python/src/passes.cc:75]().

For details, see [Matrix Multiplication Acceleration](#4.2).

**MMA Version Selection**:
The compiler selects the highest supported MMA version via `getMMAVersionSafe` based on hardware compute capability.
*   **v2**: Ampere/Turing (`mma.sync.m16n8k8`).
*   **v3**: Hopper (`wgmma`).
*   **v5**: Blackwell (`tcgen05.mma`).

**Instruction Shape Determination**:
The `mmaVersionToInstrShape` function calculates the specific hardware instruction shape (e.g., 16x16x16 for MMAv3) based on the version, tensor shape, and data types.

Sources: [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp](), [lib/Dialect/TritonGPU/Transforms/CMakeLists.txt:3]()

## Dot Operand Optimization

The `OptimizeDotOperands` pass (`createTritonGPUOptimizeDotOperands`) refines the layouts of operands feeding into matrix multiplication to ensure they match hardware requirements and minimize shared memory bank conflicts [python/src/passes.cc:79-80]().

For details, see [Dot Operand Optimization](#4.3).

**Key Transformations**:
*   **SwizzleShmemConvert**: Changes the encoding of shared memory converts to a `SwizzledSharedEncodingAttr` to avoid bank conflicts.
*   **FuseTransMMAV3Plus**: Folds `tt.trans` into `LocalAllocOp` when targeting MMAv3/v5, which can handle transposed layouts natively.
*   **ReshapeMemDesc**: Optimizes reshapes by converting them to `MemDescReshapeOp`, pushing the transformation into memory descriptors.

Sources: [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp](), [lib/Dialect/TritonGPU/Transforms/CMakeLists.txt:12]()

## Loop Pipelining and Software Pipelining

The Loop Pipeliner (`createTritonGPUPipeline`) overlaps memory transfers with computation by transforming loops into a pipelined form with multiple stages [python/src/passes.cc:71](). This involves passes like `createTritonGPUAssignLatencies` and `createTritonGPUScheduleLoops` [python/src/passes.cc:68-70]().

For details, see [Loop Pipelining and Software Pipelining](#4.4).

The transformation utilizes `scf::ForOp` and `scf::WhileOp` signature replacement utilities to manage cross-stage values. It generates a prologue for initial loads and an epilogue for final computations. The `createTritonGPUFuseNestedLoops` pass can fuse nested loops for better pipelining [python/src/passes.cc:98]().

```mermaid
graph TD
    subgraph "Loop Pipelining Passes"
        AssignLatencies["createTritonGPUAssignLatencies"]
        ScheduleLoops["createTritonGPUScheduleLoops"]
        Pipeline["createTritonGPUPipeline"]
        FuseNestedLoops["createTritonGPUFuseNestedLoops"]
    end

    AssignLatencies --> ScheduleLoops
    ScheduleLoops --> Pipeline
    FuseNestedLoops --> Pipeline
```
Sources: [python/src/passes.cc:68-71](), [python/src/passes.cc:98](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:6-26](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:29-41](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:43-50](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:83-97]()

## Prefetching and Asynchronous Operations

The Prefetcher pass (`createTritonGPUPrefetch`) inserts asynchronous operations to move data from global memory to shared memory before it is needed by compute units [python/src/passes.cc:74]().

For details, see [Prefetching and Asynchronous Operations](#4.5).

This pass utilizes `triton::gpu::AsyncCopyGlobalToLocalOp` and hardware features like NVIDIA TMA to overlap data movement with execution. The `getMemAccessPtr` utility identifies candidate operations for prefetching. The `createTritonGPUCoalesceAsyncCopy` pass further optimizes these operations [python/src/passes.cc:99-100]().

Sources: [python/src/passes.cc:74](), [python/src/passes.cc:99-100](), [lib/Dialect/TritonGPU/Transforms/Prefetch.cpp](), [lib/Dialect/TritonGPU/Transforms/CMakeLists.txt:26]()

## Memory Coalescing and Access Optimization

This pass (`createTritonGPUCoalesce`) analyzes memory access patterns to ensure that global memory loads and stores are coalesced, maximizing throughput [python/src/passes.cc:63]().

For details, see [Memory Coalescing and Access Optimization](#4.6).

The `getNumElementsPerThread` utility function calculates the optimal number of elements a single thread should process based on `ModuleAxisInfoAnalysis` (divisibility and contiguity) of the pointers. It caps vectorization based on hardware limits via `getMaxElementsPerThread`. The `createTritonGPUOptimizeThreadLocality` pass also contributes to memory access optimization [python/src/passes.cc:64-65]().

Sources: [python/src/passes.cc:63-65](), [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp](), [lib/Dialect/TritonGPU/Transforms/OptimizeThreadLocality.cpp]()

## Memory Analysis and Allocation

Before lowering to LLVM, the compiler must analyze shared memory requirements and allocate specific offsets for local buffers. This is handled by passes like `createAllocateSharedMemory` and `createTritonGPUGlobalScratchAllocationPass` [python/src/passes.cc:91-93]().

For details, see [Memory Analysis and Allocation](#4.7).

This involves:
*   **Liveness Analysis**: Determining the lifetime of shared memory buffers to allow reuse of memory space using `mlir::dataflow::LivenessAnalysis`.
*   **Allocation Analysis**: Calculating the total shared memory size required by the kernel.
*   **Offset Assignment**: Assigning `base + offset` addresses to `ttg.local_alloc` operations.
*   **TMEM Allocation**: The `createTritonGPUHoistTMEMAlloc` pass hoists TMEM allocations out of loops [python/src/passes.cc:66-67]().

Sources: [python/src/passes.cc:66-67](), [python/src/passes.cc:91-93](), [lib/Dialect/TritonGPU/Transforms/HoistTMEMAlloc.cpp](), [lib/Dialect/TritonGPU/Transforms/AllocateSharedMemory.cpp]()

## Warp Specialization

Warp specialization (`createTritonGPUAutomaticWarpSpecialization`) partitions available warps in a CTA into specialized groups (e.g., "producers" and "consumers") [python/src/passes.cc:73-74](). This involves passes like `createTritonGPUOptimizePartitionWarps` and `createTritonGPUPartitionScheduling` [include/triton/Dialect/TritonGPU/Transforms/Passes.td:160-177]().

For details, see [Warp Specialization](#4.8).

The `warpsPerTileV3` function determines how warps are distributed for MMAv3, often assigning warps to a single axis to facilitate reductions within the same warp group. The `createTritonGPUNormalizeWSWhileLoops` and `createTritonGPUPartitionLoops` passes are also part of this transformation [include/triton/Dialect/TritonGPU/Transforms/Passes.td:123-157]().

Sources: [python/src/passes.cc:73-74](), [python/src/passes.cc:113-114](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:99-121](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:123-140](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:143-157](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:160-167](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:169-177]()

---

# Page: Layout Propagation and Conversion Removal

# Layout Propagation and Conversion Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/IR/Dialect.h](include/triton/Dialect/TritonGPU/IR/Dialect.h)
- [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h](include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td](include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td)
- [include/triton/Dialect/TritonGPU/Transforms/Utility.h](include/triton/Dialect/TritonGPU/Transforms/Utility.h)
- [lib/Dialect/TritonGPU/IR/Dialect.cpp](lib/Dialect/TritonGPU/IR/Dialect.cpp)
- [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp](lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp](lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/ReorderInstructions.cpp](lib/Dialect/TritonGPU/Transforms/ReorderInstructions.cpp)
- [lib/Dialect/TritonGPU/Transforms/Utility.cpp](lib/Dialect/TritonGPU/Transforms/Utility.cpp)
- [test/TritonGPU/combine.mlir](test/TritonGPU/combine.mlir)
- [test/TritonGPU/reorder-instructions.mlir](test/TritonGPU/reorder-instructions.mlir)
- [unittest/Dialect/TritonGPU/DialectTest.cpp](unittest/Dialect/TritonGPU/DialectTest.cpp)
- [unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp](unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp)

</details>



## Purpose and Scope

This document describes the layout propagation and conversion removal optimization passes in the TritonGPU compiler. These passes work together to minimize expensive `ttg.convert_layout` operations by intelligently choosing and propagating tensor layouts throughout the program. The goal is to reduce layout conversions while respecting the layout requirements of anchor operations like loads, stores, and matrix multiplications.

For information about the layout encoding system itself, see [3.3. Layout Encoding Attributes](). For details on the LinearLayout abstraction used during layout conversions, see [3.4. LinearLayout System]().

## System Overview

The layout optimization system consists of two main components that run as part of the TritonGPU compilation pipeline:

1.  **Layout Propagation** (`LayoutPropagation` class): Analyzes the IR to determine optimal layouts for all tensor values based on anchor operations [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:60-68]().
2.  **Layout Rematerialization** (`LayoutRematerialization` class): Reduces conversion overhead by hoisting conversions and rematerializing operations in different layouts [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:113-115]().

These passes transform the intermediate representation to minimize the number and cost of layout conversion operations, which can be expensive on GPUs due to register shuffling or shared memory round-trips.

Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:42-59]()

## Architecture and Key Classes

### Layout Optimization Workflow

The diagram below associates the high-level optimization phases with the internal C++ classes and methods that implement them.

```mermaid
graph TB
    Pass["TritonGPURemoveLayoutConversions Pass"]
    
    subgraph "Layout Propagation Phase (LayoutPropagation)"
        LP["LayoutPropagation Class"]
        Init["initAnchorLayout()"]
        Prop["propagateLayout()"]
        Resolve["resolveConflicts()"]
        Rewrite["rewrite()"]
    end
    
    subgraph "Rematerialization Phase (LayoutRematerialization)"
        LR["LayoutRematerialization Class"]
        Backward["backwardRematerialization()"]
        Hoist1["hoistConvertDotOperand()"]
        Hoist2["hoistConvertOnTopOfExtOrBroadcast()"]
        Hoist3["hoistConvertIntoConditionals()"]
    end
    
    subgraph "Supporting Infrastructure"
        Infer["inferSrcEncoding() / inferDstEncoding()"]
        Anchor["isLayoutAnchor()"]
        Slice["getConvertBackwardSlice()"]
    end
    
    Pass --> LP
    LP --> Init
    Init --> Prop
    Prop --> Resolve
    Resolve --> Rewrite
    
    Pass --> LR
    LR --> Backward
    LR --> Hoist1
    LR --> Hoist2
    LR --> Hoist3
    
    LP --> Infer
    LP --> Anchor
    LR --> Slice
```
Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:60-168](), [lib/Dialect/TritonGPU/Transforms/Utility.cpp:520-590]()

### LayoutPropagation Class
The `LayoutPropagation` class manages the forward propagation of layouts from anchor operations to their uses. It maintains a mapping from each value to its candidate layouts [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:60-68]().

**Key Data Structures:**
*   `layouts`: `llvm::MapVector<Value, LayoutInfo>` - Maps each value to its set of candidate encodings [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:107-107]().
*   `originalEncodings`: `DenseMap<Value, Attribute>` - Tracks original encodings of tensor values rewritten in place [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:109-109]().

Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:60-112]()

### LayoutRematerialization Class
The `LayoutRematerialization` class optimizes conversion placement by rematerializing operations in different layouts and hoisting conversions to cheaper locations [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:113-115]().

**Key Methods:**
*   `backwardRematerialization()`: Main entry point for backward rematerialization [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:125-130]().
*   `hoistConvertDotOperand()`: Hoists conversions above dot operand preparations [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:133-133]().
*   `hoistConvertOnTopOfExtOrBroadcast()`: Hoists conversions above extension/broadcast operations to avoid converting larger tensors [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:134-134]().
*   `hoistConvertIntoConditionals()`: Pushes conversions into conditional branches [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:135-135]().

Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:113-168]()

## Layout Propagation Algorithm

The layout propagation algorithm works in four distinct phases:

### Phase 1: Anchor Initialization
The function `initAnchorLayout()` identifies anchor operations and initializes their layouts in the `layouts` data structure [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:70-70](). Anchor operations are those with a layout that should be preserved for performance reasons [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:45-46]().

| Operation Type | Condition | Reason |
| :--- | :--- | :--- |
| `tt.load`, `tt.store` | `isExpensiveLoadOrStore()` | Coalesced memory access is critical [lib/Dialect/TritonGPU/Transforms/Utility.cpp:133-135]() |
| `tt.dot` | Always | Requires specific operand encodings for MMA [lib/Dialect/TritonGPU/Transforms/Utility.cpp:1001-1012]() |
| `AtomicRMWOp`, `AtomicCASOp` | Always | Hardware atomics often require specific layouts [lib/Dialect/TritonGPU/Transforms/Utility.cpp:129-130]() |
| `DescriptorOpInterface` | Always | TMA operations have fixed layout requirements [lib/Dialect/TritonGPU/Transforms/Utility.cpp:1001-1012]() |

Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:42-111](), [lib/Dialect/TritonGPU/Transforms/Utility.cpp:133-135]()

### Phase 2: Layout Propagation
The algorithm recursively propagates layouts to all users of anchor ops until a fix point is reached [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:71-72]().

*   **Forward Propagation**: Layouts are pushed from operands to results using `inferDstEncoding` [include/triton/Dialect/TritonGPU/Transforms/Utility.h:129-129]().
*   **Backward Propagation**: In rematerialization, layouts are pushed from results to operands using `inferSrcEncoding` [include/triton/Dialect/TritonGPU/Transforms/Utility.h:132-132]().

Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:71-72](), [include/triton/Dialect/TritonGPU/Transforms/Utility.h:129-132]()

### Phase 3: Conflict Resolution
If a value has multiple candidate layouts, `resolveConflicts()` decides which layout the op should keep and inserts `ttg.convert_layout` ops where necessary [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:52-54]().

Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:52-54]()

### Phase 4: IR Rewriting
The IR is rewritten by walking the function in dominance order. Each op is rewritten using the layout decided during the analysis phase [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:55-59]().

Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:55-59]()

## Layout Rematerialization and Hoisting

### Backward Rematerialization
This process identifies a backward slice leading up to a `convert_layout` and recreates the operations in the destination layout if it is possible and profitable [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:127-130]().

```mermaid
graph LR
    subgraph "Logic Flow: getConvertBackwardSlice"
        Start["ConvertLayoutOp"]
        CheckFold["canFoldIntoConversion?"]
        CheckRemat["canBeRematerialized?"]
        CheckExpensive["isExpensiveToRemat?"]
        Result["Add to Slice"]
    end

    Start --> CheckFold
    CheckFold -- "Yes" --> Result
    CheckFold -- "No" --> CheckRemat
    CheckRemat -- "Yes" --> CheckExpensive
    CheckExpensive -- "No" --> Result
```
Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:127-130](), [include/triton/Dialect/TritonGPU/Transforms/Utility.h:136-136]()

### Foldable and Rematerializable Operations
Triton defines specific rules for which operations can be moved across layout boundaries without cost.

| Category | Operations | Logic |
| :--- | :--- | :--- |
| **Foldable** | `arith.constant`, `tt.splat`, `tt.make_range` | These ops can generate their values in any layout directly [test/TritonGPU/combine.mlir:27-51]() |
| **Rematerializable** | Elementwise ops (add, mul, etc.) | Safe to duplicate in a new layout if not too expensive [include/triton/Dialect/TritonGPU/Transforms/Utility.h:136-136]() |
| **Hoisting Targets** | `arith.extf`, `tt.broadcast` | Hoisting a convert above these makes the tensor smaller and cheaper to convert [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:137-142]() |

Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:132-150](), [test/TritonGPU/combine.mlir:27-51](), [include/triton/Dialect/TritonGPU/Transforms/Utility.h:136-136]()

## Layout Inference Logic

The system uses inference rules to maintain layout consistency through operations.

### Forward Inference (`inferDstEncoding`)
Calculates the output layout given an input layout [include/triton/Dialect/TritonGPU/Transforms/Utility.h:129-129]().
*   **Elementwise**: Output layout matches input layout.
*   **Reduce**: Creates a `SliceEncodingAttr` based on the reduction axis.
*   **Trans**: Permutes the layout dimensions.

Sources: [include/triton/Dialect/TritonGPU/Transforms/Utility.h:129-129]()

### Backward Inference (`inferSrcEncoding`)
Calculates the required input layout given a desired output layout [include/triton/Dialect/TritonGPU/Transforms/Utility.h:132-132]().
*   **Expand Dims**: Creates a `SliceEncodingAttr` to represent the expanded dimension.
*   **Join/Split**: Uses the `DialectInferLayoutInterface` to calculate the inverse layout.

Sources: [include/triton/Dialect/TritonGPU/Transforms/Utility.h:132-132]()

## Example Transformation: Hoisting Above Extension
Hoisting a conversion above an extension (`arith.extf`) is a key optimization. Converting a smaller data type (e.g., `f16`) is more efficient than converting the expanded type (e.g., `f32`) [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:137-142]().

**Before Hoisting:**
```mlir
%0 = arith.extf %arg0 : tensor<1024xf16, #layout0> to tensor<1024xf32, #layout0>
%1 = ttg.convert_layout %0 : tensor<1024xf32, #layout0> -> tensor<1024xf32, #layout1>
```

**After Hoisting:**
```mlir
%0 = ttg.convert_layout %arg0 : tensor<1024xf16, #layout0> -> tensor<1024xf16, #layout1>
%1 = arith.extf %0 : tensor<1024xf16, #layout1> to tensor<1024xf32, #layout1>
```
Sources: [test/TritonGPU/combine.mlir:115-126](), [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp:137-142]()

---

# Page: Matrix Multiplication Acceleration

# Matrix Multiplication Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.h](include/triton/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.h)
- [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp](lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp)
- [lib/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.cpp](lib/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.cpp)
- [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp](lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp)
- [python/test/regression/test_cast_matmul.py](python/test/regression/test_cast_matmul.py)
- [python/test/unit/language/test_matmul.py](python/test/unit/language/test_matmul.py)
- [test/TritonGPU/accelerate-matmul.mlir](test/TritonGPU/accelerate-matmul.mlir)
- [test/TritonGPU/dot-operands.mlir](test/TritonGPU/dot-operands.mlir)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv2.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv2.cpp)

</details>



## Purpose and Scope

This document describes the `AccelerateMatmul` compiler pass that transforms generic `tt.dot` and `tt.dot_scaled` operations into hardware-specific MMA (Matrix Multiply-Accumulate) operations. The pass is responsible for:

- Selecting the appropriate MMA version (v1, v2, v3, or v5) based on GPU compute capability and operation characteristics.
- Creating `NvidiaMmaEncodingAttr` or `AMDMfmaEncodingAttr` with optimal instruction shapes and warp configurations.
- Converting operand layouts to formats required by MMA instructions, including shared memory and TMEM (Tensor Memory) allocations.
- Handling both standard and mixed-precision scaled matrix multiplication operations.

For operand layout optimization after MMA acceleration, see [Dot Operand Optimization](#4.3). For the actual lowering of MMA operations to PTX/LLVM, see [MMA and Dot Operation Lowering](#5.5).

## MMA Version Selection (NVIDIA)

The pass selects MMA instruction versions based on GPU compute capability and operation compatibility:

```mermaid
graph TB
    Input["tt.dot or tt.dot_scaled<br/>with BlockedEncoding"]
    CC["Compute Capability<br/>Detection"]
    
    CC --> CC70["CC < 75<br/>MMAv1"]
    CC --> CC75["CC = 75<br/>MMAv2 (Turing)"]
    CC --> CC80["CC = 80-89<br/>MMAv2 (Ampere)"]
    CC --> CC90["CC = 90-99<br/>MMAv3 (Hopper)"]
    CC --> CC100["CC = 100-119<br/>MMAv5 (Blackwell)"]
    
    Input --> CC
    
    CC90 --> Check3["supportMMA(v3)?"]
    Check3 -->|Yes| V3["Use MMAv3<br/>WarpGroupDotOp"]
    Check3 -->|No| FallbackV2["Fallback to MMAv2"]
    
    CC100 --> Check5["supportMMA(v5)?"]
    Check5 -->|Yes| V5["Use MMAv5<br/>TCGen5MMAOp"]
    Check5 -->|No| FallbackV2_2["Fallback to MMAv2"]
    
    CC70 --> V1["MMAv1"]
    CC75 --> V2["MMAv2"]
    CC80 --> V2
    
    V3 --> Output["tt.dot with<br/>NvidiaMmaEncodingAttr"]
    V5 --> OutputV5["ttng.tc_gen5_mma<br/>with TMEM"]
    V2 --> Output
    FallbackV2 --> Output
    FallbackV2_2 --> Output
    
    style Input fill:#ffffff
    style V3 fill:#ffffff
    style V5 fill:#ffffff
    style Output fill:#ffffff
    style OutputV5 fill:#ffffff
```

**Figure 1: MMA Version Selection Flow**

Sources: [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:42-83]()

### Version Selection Logic

The `getMMAVersionSafe` function determines MMA version compatibility:

| Compute Capability | Preferred Versions | Hardware Context |
|-------------------|-------------------|------------------|
| < 75 | v1 | Volta and earlier |
| 75 - 89 | v2 | Turing and Ampere |
| 90 - 99 | v3, v2 | Hopper (WGMMA support) |
| 100 - 119 | v5, v2 | Blackwell (TCGen05/TMEM) |
| 120 - 129 | v2 | Consumer Blackwell |

Sources: [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:42-83]()

## Warp Distribution Strategy

The pass computes optimal warp distribution across the output tile dimensions to balance register pressure and maximize parallelism.

### NVIDIA MMAv2/v3 Warp Distribution

The algorithm prioritizes balancing `repM` and `repN` because register pressure is sensitive to the product of repetitions across dimensions.

- **Chained Dot Optimization:** If a dot operation's result is consumed by another dot (e.g., in Attention), the pass prefers assigning warps to a single axis (usually `[numWarps, 1]`) to allow reductions within the same warp. `warpsPerTileV2` uses `getSlice` to detect these chains.

Sources: [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:85-148](), [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:98-119]()

## Encoding and Layout Creation

### NVIDIA MMA Encoding
The `NvidiaMmaEncodingAttr` captures the version, instruction shape, and warp distribution. For MMAv3 (Hopper), instruction shapes like `[16, 16, 16]`, `[16, 64, 16]`, or `[16, 32, 16]` are selected based on data types and tensor shapes.

Sources: [test/TritonGPU/accelerate-matmul.mlir:3-5]()

## Operand Conversion and Mixed Precision

### Shared Memory and TMEM Allocations
MMA instructions often require operands to be in specific memory spaces (Shared Memory or Blackwell's Tensor Memory - TMEM).

- **`getSharedMemoryMMAOperand`:** Creates a shared memory allocation (`NVMMASharedEncodingAttr`) for a dot operand. It determines the memory order and handles transposes required by the hardware.
- **MMAv5 (Blackwell) TMEM:** The pass lowers `tt.dot` to `ttng.tc_gen5_mma` which operates on `tensor_memory`. This requires `ttng.tmem_alloc` and `ttng.tmem_store` operations.

Sources: [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:153-212]()

### Mixed-Precision and Scaled Dots
Blackwell introduces hardware support for scaled matrix multiplication (`tc_gen5_mma_scaled`). The `MMALowering` pass handles converting scales from shared memory to TMEM using `lowerScaleToTmem`.

The `DecomposeScaledBlocked` pass is responsible for converting `DotScaledOp` operations into a `DotOp` followed by scaling. This allows the `AccelerateMatmul` pass to then convert the `DotOp` into an MMA instruction. It handles various element types and ensures proper type promotion for the compute type.

Sources: [lib/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.cpp:27-48](), [lib/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.h:6-9]()

## Optimization Passes and Pattern Implementation

### Accumulator Initialization Optimization
The `OptimizeAccumulatorInitPass` looks for `tt.dot` or `ttng.tc_gen5_mma` operations where the accumulator is initialized to zero. Instead of loading zeros into registers/TMEM, it sets the `useAccumulator` flag to false (effectively `D = A*B` instead of `D = A*B + C`), saving memory bandwidth and initialization instructions.

### TMEM Allocation Hoisting
The `HoistTMEMAlloc` pass optimizes Blackwell TMEM usage by hoisting allocations out of loops. This is critical for performance as TMEM is a limited hardware resource. It uses a token-based dependency system (`ttg.async.token`) to ensure correct synchronization between asynchronous MMA operations and TMEM accesses.

### Dot Operand Optimization
The `OptimizeDotOperands` pass applies patterns to reduce layout conversion overhead:

| Pattern Name | Purpose |
|--------------|---------|
| `SwizzleShmemConvert` | Replaces `convert_layout` with a swizzled shared memory `local_alloc` + `local_load`. This is implemented in `SwizzleShmemConvert::matchAndRewrite` [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:28-82](). |
| `FuseTransMMAV3Plus` | Folds a `tt.trans` into the `local_alloc` by inferring a transposed shared memory layout. This is implemented in `FuseTransMMAV3Plus::matchAndRewrite` [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:96-132](). |
| `ReshapeMemDesc` | Folds a `tt.reshape` into a `memdesc_reshape` for MMAv3/v5 operands. This is implemented in `ReshapeMemDesc::matchAndRewrite` [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:145-176](). |

Sources: [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:24-83](), [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:91-133](), [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:141-177]()

## System Entities and Code Mapping

```mermaid
graph TD
    subgraph "NVIDIA Acceleration Logic"
        AM["AccelerateMatmul.cpp"]
        ML["MMALowering.cpp"]
        TMA["TensorMemoryAllocation.cpp"]
        OAI["OptimizeAccumulatorInit.cpp"]
        ODO["OptimizeDotOperands.cpp"]
        DSB["DecomposeScaledBlocked.cpp"]
    end

    subgraph "Dialect Entities"
        NMMA["NvidiaMmaEncodingAttr"]
        TMEM["TensorMemoryEncodingAttr"]
        WGD["WarpGroupDotOp (MMAv3)"]
        TCG5["TCGen5MMAOp (MMAv5)"]
        DotOp["tt.DotOp"]
        DotScaledOp["tt.DotScaledOp"]
        LocalAllocOp["ttg.LocalAllocOp"]
        MemDescTransOp["ttg.MemDescTransOp"]
        ConvertLayoutOp["ttg.ConvertLayoutOp"]
    end

    AM -- "selects" --> NMMA
    AM -- "emits" --> WGD
    AM -- "emits" --> TCG5
    DSB -- "transforms" --> DotScaledOp
    DSB -- "to" --> DotOp
    ODO -- "optimizes" --> LocalAllocOp
    ODO -- "optimizes" --> MemDescTransOp
    ODO -- "optimizes" --> ConvertLayoutOp
    OAI -- "optimizes" --> WGD
    OAI -- "optimizes" --> TCG5
```

**Figure 2: Mapping of Acceleration Passes to IR Entities**

Sources: [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:15-21](), [lib/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.cpp:1-15](), [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:1-12]()

### Summary of Dialect Entities

```mermaid
classDiagram
    class NvidiaMmaEncodingAttr {
        +int versionMajor
        +int versionMinor
        +ArrayRef instrShape
        +ArrayRef warpsPerCTA
    }
    class NVMMASharedEncodingAttr {
        +int swizzlingByteWidth
        +bool transposed
        +Type elementType
    }
    class TensorMemoryEncodingAttr {
        +int blockM
        +int blockN
        +int colStride
    }
    
    NvidiaMmaEncodingAttr --|> DistributedEncodingTrait
    NVMMASharedEncodingAttr --|> SharedMemoryEncodingAttr
    TensorMemoryEncodingAttr --|> DistributedEncodingTrait
```

Sources: [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:15-17]()

---

# Page: Dot Operand Optimization

# Dot Operand Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.h](include/triton/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.h)
- [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp](lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp)
- [lib/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.cpp](lib/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.cpp)
- [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp](lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp)
- [python/test/regression/test_cast_matmul.py](python/test/regression/test_cast_matmul.py)
- [python/test/unit/language/test_matmul.py](python/test/unit/language/test_matmul.py)
- [test/TritonGPU/accelerate-matmul.mlir](test/TritonGPU/accelerate-matmul.mlir)
- [test/TritonGPU/dot-operands.mlir](test/TritonGPU/dot-operands.mlir)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv2.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv2.cpp)

</details>



This document describes the **OptimizeDotOperands** pass, which optimizes memory layouts and data movement for operands of matrix multiplication (dot) operations. This pass operates at the TritonGPU dialect level and focuses on improving shared memory usage, eliminating redundant layout conversions, and enabling hardware-specific optimizations for tensor core instructions.

For information about how dot operations are initially accelerated with MMA encodings, see [Matrix Multiplication Acceleration](#4.2). For details on how these optimizations integrate with software pipelining, see [Loop Pipelining and Software Pipelining](#4.4).

**Sources:** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:1-334]()

---

## Overview and Purpose

The `OptimizeDotOperands` pass applies a set of rewrite patterns to optimize the operands of dot operations before they are lowered to hardware instructions. The primary goals are:

1.  **Shared Memory Swizzling**: Insert swizzled shared memory layouts to improve bank conflict avoidance.
2.  **Transpose Fusion**: Fuse transpose operations into memory descriptors for MMAv3+ to avoid explicit register transposes.
3.  **Memory Descriptor Reshaping**: Convert tensor reshapes into memory descriptor reshapes to eliminate data movement.
4.  **Scale Optimization**: Optimize scale operand handling for scaled dot products (MMAv5).

The pass runs after the `AccelerateMatmul` pass has assigned MMA encodings but before the actual lowering to LLVM IR.

**Sources:** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:1-334]()

---

## Pass Structure and Patterns

### Pass Entry Point

```
TritonGPUOptimizeDotOperandsPass::runOnOperation()
  ├─> Canonicalization (pre-pass)
  ├─> SwizzleShmemConvert
  ├─> FuseTransMMAV3Plus
  ├─> ReshapeMemDesc
  ├─> UseShmemForScales
  └─> ConvertLayoutOp canonicalization patterns
```

The pass applies patterns greedily using MLIR's `applyPatternsGreedily` framework. It first runs a canonicalization pass to simplify the IR, then applies the optimization patterns.

**Sources:** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:325-334]()

---

## Shared Memory Swizzling

### SwizzleShmemConvert Pattern

The `SwizzleShmemConvert` pattern identifies opportunities to use swizzled shared memory layouts, which reduce bank conflicts and improve memory bandwidth utilization.

**Pattern Matching:**
```
Input:  dot(convert(trans(src)))
         where convert produces DotOperandEncoding
         
Output: dot(convert(local_load(trans(alloc(src)))))
         where alloc uses SwizzledSharedEncodingAttr
```

### System to Code Mapping: Swizzle Transformation

```mermaid
graph LR
    subgraph "Natural Language Concept"
        NL1["Input Tensor"]
        NL2["Register Transpose"]
        NL3["MMA Operand Layout"]
    end

    subgraph "Code Entity Space (OptimizeDotOperands.cpp)"
        A["RankedTensorType srcTy"] -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:38-40]()" --> B["triton::TransOp"]
        B -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:34-36]()" --> C["triton::gpu::ConvertLayoutOp"]
        C -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:29-31]()" --> D["triton::DotOp"]
        
        E["triton::gpu::LocalAllocOp"] -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:68-73]()" --> F["triton::gpu::MemDescTransOp"]
        F -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:74-75]()" --> G["triton::gpu::LocalLoadOp"]
        G -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:76-80]()" --> D
    end

    NL1 -.-> A
    NL2 -.-> B
    NL3 -.-> C
```

### Key Implementation Details

The pattern performs the following steps:

1.  **Pattern Matching** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:29-48](): Matches `ConvertLayoutOp` feeding into a `DotOp`, with a transpose in between.
2.  **Encoding Computation** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:50-65](): Creates a `SwizzledSharedEncodingAttr` based on the dot operand encoding and tensor shape, with `needTrans=true` to account for the transpose.
3.  **IR Rewrite** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:68-81](): Replaces the pattern with `LocalAllocOp` → `MemDescTransOp` → `LocalLoadOp`.

The swizzled encoding optimizes memory access patterns by configuring appropriate `vec` (vectorization width) and `maxPhase` (swizzling phase) parameters based on the layout's linear properties.

**Sources:** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:25-84]()

---

## Transpose Fusion for MMAv3+

### FuseTransMMAV3Plus Pattern

For MMAv3 and MMAv5 (Hopper and Blackwell), transpose operations can be fused directly into the memory descriptor, avoiding the need to transpose data in registers before storing to shared memory.

**Pattern Matching:**
```
Input:  dot(alloc(trans(src)))
         where dot is WarpGroupDotOp or MMAv5OpInterface
         
Output: dot(trans(alloc(src)))
         where trans is MemDescTransOp
```

### Implementation Details

1.  **User Validation** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:98-102](): Ensures the alloc has exactly one use and it's an MMAv3/v5 operation (e.g., `WarpGroupDotOp` or `MMAv5OpInterface`).
2.  **Transpose Detection** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:106-108](): Matches transpose with order `[1, 0]`.
3.  **Encoding Inference** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:114-122](): Uses `DialectInferLayoutInterface::inferTransOpEncoding` to compute the source encoding.
4.  **Rewrite** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:128-130](): Creates new `LocalAllocOp` and `MemDescTransOp`.

**Sources:** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:92-133](), [test/TritonGPU/dot-operands.mlir:42-52]()

---

## Memory Descriptor Reshaping

### ReshapeMemDesc Pattern

Similar to transpose fusion, this pattern converts tensor reshapes into memory descriptor reshapes, avoiding data movement.

**Pattern Matching:**
```
Input:  alloc(reshape(src))
         
Output: memdesc_reshape(alloc(src))
```

### Implementation

1.  **Reshape Detection** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:150-152](): Identifies `ReshapeOp` feeding into `LocalAllocOp`.
2.  **Encoding Inference** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:163-167](): Uses `MemDescReshapeOp::inferReturnTypes` to compute source memory descriptor type.
3.  **Validation** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:170-173](): Ensures the resulting encoding is `NVMMASharedEncodingAttr` (MMAv3/v5 compatible).
4.  **Rewrite** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:175-179](): Creates new `LocalAllocOp` and `MemDescReshapeOp`.

**Sources:** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:141-181](), [test/TritonGPU/dot-operands.mlir:268-278]()

---

## Scale Optimization for Scaled Dot Products

### UseShmemForScales Pattern

For MMAv5 scaled dot operations (`tc_gen5_mma`), this pattern optimizes how scale operands are loaded. On Blackwell, hardware supports loading scales directly from shared memory, so the pass eliminates unnecessary `TMEMAllocOp` (which moves data to Tensor Memory).

### Blackwell Scale Optimization Flow

```mermaid
graph TB
    subgraph "Code Entities (OptimizeDotOperands.cpp)"
        S1["triton::gpu::LocalLoadOp"] -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:265]()" --> S2["triton::ReshapeOp"]
        S2 -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:258]()" --> S3["triton::TransOp"]
        S3 -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:250]()" --> S4["triton::ReshapeOp"]
        S4 -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:241]()" --> S5["triton::nvidia_gpu::TMEMAllocOp"]
        S5 -- "[lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:229]()" --> S6["triton::nvidia_gpu::TCGen5MMAOp"]
    end

    subgraph "Hardware Target"
        H1["SMEM (Shared Memory)"]
        H2["TMEM (Tensor Memory)"]
    end

    S1 -.-> H1
    S5 -.-> H2
```

### Implementation Details

**Sequence Detection** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:239-265]():
- Walks through the chain: `TMEMAllocOp` ← `ReshapeOp` ← `TransOp` ← `ReshapeOp` ← `LocalLoadOp` ← `LocalAllocOp`.
- Validates shape transformations match the expected pattern for hardware-specific scale loading.

**IR Rewrite** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:267-284]():
- Replaces tensor operations with equivalent memory descriptor operations (`MemDescReshapeOp`, `MemDescTransOp`).
- Updates the scaled dot operation to use the shared memory descriptor directly, bypassing TMEM allocation.

**Sources:** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:185-318](), [test/TritonGPU/dot-operands.mlir:136-172]()

---

## Key Code Entities

### Main Pass and Patterns

| Entity | Type | Purpose |
| :--- | :--- | :--- |
| `TritonGPUOptimizeDotOperandsPass` | Pass | Main pass implementation [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:325]() |
| `SwizzleShmemConvert` | Pattern | Optimizes shared memory bank conflicts [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:24]() |
| `FuseTransMMAV3Plus` | Pattern | Fuses transposes into memory descriptors [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:91]() |
| `ReshapeMemDesc` | Pattern | Fuses reshapes into memory descriptors [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:141]() |
| `UseShmemForScales` | Pattern | Optimizes scale loading for MMAv5 [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:185]() |

### MMA and Layout Utilities

| Function | File | Description |
| :--- | :--- | :--- |
| `getMMAVersionSafe` | [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:43]() | Determines supported MMA version for the target GPU |
| `warpsPerTileV3` | [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:124]() | Calculates warp distribution for MMAv3 |
| `getSharedMemoryMMAOperand` | [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:154]() | Helper to generate SMEM allocation for MMA operands |

**Sources:** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:1-334](), [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:1-185]()

---

## Hardware-Specific Considerations

### NVIDIA Architectures

| Architecture | Capability | Dot Operand Optimizations |
| :--- | :--- | :--- |
| **Ampere** | SM80 | Swizzled shared memory for MMAv2 [test/TritonGPU/dot-operands.mlir:84-99]() |
| **Hopper** | SM90 | Transpose/Reshape fusion for MMAv3 [test/TritonGPU/dot-operands.mlir:35-52]() |
| **Blackwell** | SM100 | Scale loading optimizations for MMAv5 [test/TritonGPU/dot-operands.mlir:63-76]() |

### MMA Version Support
The compiler selects the highest preferred version based on compute capability [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:43-83]():
- **MMA v5**: SM100-119 (Blackwell)
- **MMA v3**: SM90-99 (Hopper)
- **MMA v2**: SM75-89 (Turing, Ampere, Ada)

**Sources:** [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:43-83](), [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:98-102]()

---

# Page: Loop Pipelining and Software Pipelining

# Loop Pipelining and Software Pipelining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/Transforms/PipeliningUtility.h](include/triton/Dialect/TritonGPU/Transforms/PipeliningUtility.h)
- [include/triton/Dialect/TritonGPU/Transforms/Schedule.h](include/triton/Dialect/TritonGPU/Transforms/Schedule.h)
- [lib/Dialect/TritonGPU/Transforms/FuseNestedLoops.cpp](lib/Dialect/TritonGPU/Transforms/FuseNestedLoops.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/AssignLatencies.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/AssignLatencies.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/LowerLoops.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/LowerLoops.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipeliningUtility.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/PipeliningUtility.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/Schedule.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/Schedule.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/ScheduleLoops.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/ScheduleLoops.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/SoftwarePipeliner.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/SoftwarePipeliner.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/WGMMAPipeline.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/WGMMAPipeline.cpp)
- [python/test/unit/language/test_pipeliner.py](python/test/unit/language/test_pipeliner.py)
- [test/TritonGPU/automatic-warp-specialization.mlir](test/TritonGPU/automatic-warp-specialization.mlir)
- [test/TritonGPU/fuse-nested-loops.mlir](test/TritonGPU/fuse-nested-loops.mlir)
- [test/TritonGPU/loop-pipeline-blackwell.mlir](test/TritonGPU/loop-pipeline-blackwell.mlir)
- [test/TritonGPU/loop-pipeline-hip.mlir](test/TritonGPU/loop-pipeline-hip.mlir)
- [test/TritonGPU/loop-pipeline-hopper.mlir](test/TritonGPU/loop-pipeline-hopper.mlir)
- [test/TritonGPU/loop-pipeline.mlir](test/TritonGPU/loop-pipeline.mlir)
- [test/TritonGPU/pipeline-assign-latencies.mlir](test/TritonGPU/pipeline-assign-latencies.mlir)
- [test/TritonGPU/pipeline-lower-loop.mlir](test/TritonGPU/pipeline-lower-loop.mlir)
- [test/TritonGPU/pipeline-schedule-loop.mlir](test/TritonGPU/pipeline-schedule-loop.mlir)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM.cpp)

</details>



## Purpose and Scope

Loop pipelining is a compiler transformation in Triton that restructures loops to overlap memory operations with computation, thereby hiding memory latency and improving GPU kernel performance. This page covers the software pipelining infrastructure, stage assignment, prologue/epilogue generation, and specialized pipelining for matrix multiplication operations.

For general optimization passes, see [Compiler Transformations and Optimization Passes](#4). For memory-specific optimizations, see [Memory Coalescing and Access Optimization](#4.6). For asynchronous operations in general, see [Prefetching and Asynchronous Operations](#4.5).

---

## Overview of Software Pipelining

Software pipelining transforms a loop by scheduling operations from different iterations to execute concurrently. The key idea is to start loading data for iteration `i+1` while computing on data from iteration `i`, effectively overlapping memory access latency with computation.

The transformation converts a standard loop into three parts:

1. **Prologue**: Pre-loads data for the first `N-1` stages before entering the main loop.
2. **Kernel**: The pipelined loop body where operations from multiple logical iterations execute together.
3. **Epilogue**: Completes the final `N-1` iterations after the main loop.

**Diagram: Software Pipelining Transformation**

```mermaid
graph TB
    subgraph "Original_Loop"
        O1["for i in range(0, N):<br/>  load A[i]<br/>  load B[i]<br/>  compute C[i] = dot(A[i], B[i])"]
    end
    
    subgraph "Pipelined_Loop"
        P1["Prologue:<br/>  load A[0]<br/>  load B[0]<br/>  load A[1]<br/>  load B[1]"]
        P2["Kernel_Loop:<br/>for i in range(0, N-2):<br/>  compute C[i] = dot(A[i], B[i])<br/>  load A[i+2]<br/>  load B[i+2]"]
        P3["Epilogue:<br/>  compute C[N-2] = dot(A[N-2], B[N-2])<br/>  compute C[N-1] = dot(A[N-1], B[N-1])"]
        P1 --> P2 --> P3
    end
    
    O1 -.transforms_to.-> P1
```

Sources: [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:1-117]()

---

## Loop Pipelining Architecture

The pipelining infrastructure is centered around the `LoopPipelinerInternal` class, which manages the entire transformation process.

**Diagram: Pipelining Components and Flow**

```mermaid
graph TB
    subgraph "Input_Space"
        ForOp["scf::ForOp"]
        Options["triton::PipeliningOption<br/>- getScheduleFn<br/>- predicateFn<br/>- supportDynamicLoops<br/>- peelEpilogue"]
    end
    
    subgraph "LoopPipelinerInternal_Class"
        Init["initializeLoopInfo()<br/>- Collect schedule<br/>- Validate stages<br/>- Check dependencies"]
        Analyze["analyzeCrossStageValues()<br/>- Find values used<br/>  across stages<br/>- Track liveranges"]
        Prologue["emitPrologue()<br/>- Generate initial loads<br/>- Create predicates<br/>- Version values"]
        Kernel["createKernelLoop()<br/>- Build new loop args<br/>- Adjust upper bound"]
        KernelBody["createKernel()<br/>- Clone operations<br/>- Remap operands<br/>- Handle cross-stage values"]
        Epilogue["emitEpilogue()<br/>- Complete final stages<br/>- Sync remaining work"]
    end
    
    subgraph "Output_Space"
        NewLoop["Pipelined scf::ForOp"]
    end
    
    ForOp --> Init
    Options --> Init
    Init --> Analyze
    Analyze --> Prologue
    Prologue --> Kernel
    Kernel --> KernelBody
    KernelBody --> Epilogue
    Epilogue --> NewLoop
    
    subgraph "Supporting_Data_Structures"
        Stages["stages: DenseMap<Operation*, unsigned>"]
        OpOrder["opOrder: std::vector<Operation*>"]
        ValueMap["valueMapping:<br/>DenseMap<Value, SmallVector<Value>>"]
    end
    
    Init -.uses.-> Stages
    Init -.uses.-> OpOrder
    Prologue -.uses.-> ValueMap
    KernelBody -.uses.-> ValueMap
```

Sources: [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:51-117](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:130-236]()

---

## Pipeline Stages and Scheduling

Operations within the loop are assigned to **stages** (numbered 0, 1, 2, ..., maxStage), where stage 0 executes first and higher stages execute later. The scheduler determines which stage each operation belongs to, typically based on operation latency and dependencies.

### Latency Assignment
Before expansion, the `tritongpu-assign-latencies` pass assigns latency attributes to operations.
- `AssignLoadLatencies` calculates the stage distance between applicable loads based on indirection levels [lib/Dialect/TritonGPU/Transforms/Pipeliner/AssignLatencies.cpp:106-132]().
- Latencies can also be user-provided via attributes [lib/Dialect/TritonGPU/Transforms/Pipeliner/AssignLatencies.cpp:96-104]().
- `hasLoopCarriedAccumulatorCycle` checks for dependencies in `MMAv5` operations to avoid invalid schedules [lib/Dialect/TritonGPU/Transforms/Pipeliner/AssignLatencies.cpp:28-73]().

### Scheduling Constraints
The `verifySchedule()` function ensures that all definitions are scheduled before uses within the generated pipeline [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:90](). The `CoarseSchedule` class handles the mapping of operations to (stage, cluster) pairs [lib/Dialect/TritonGPU/Transforms/Pipeliner/LowerLoops.cpp:77-80]().

**Diagram: Stage Assignment Example**

```mermaid
graph LR
    subgraph "Stage_0_Memory"
        S0A["tt::LoadOp A"]
        S0B["tt::LoadOp B"]
    end
    
    subgraph "Stage_1_Layout"
        S1A["ttg::ConvertLayoutOp A"]
        S1B["ttg::ConvertLayoutOp B"]
    end
    
    subgraph "Stage_2_Compute"
        S2["tt::DotOp"]
    end
    
    S0A --> S1A
    S0B --> S1B
    S1A --> S2
    S1B --> S2
```

Sources: [lib/Dialect/TritonGPU/Transforms/Pipeliner/AssignLatencies.cpp:59-150](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:130-236](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/LowerLoops.cpp:76-130]()

---

## Prologue, Kernel, and Epilogue

### Prologue Generation
The prologue executes `maxStage` partial iterations before the main loop. For stage `i`, it executes all operations from stages `0` to `i`.
- For dynamic loops, the prologue uses predicates generated via `emitPredicateStageFn` to guard operations [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:179-183]().
- `valueMapping` tracks the version of values peeled from the loop [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:77-81]().

Sources: [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:296-380]()

### Kernel Loop Creation
The kernel is a new `scf::ForOp` that takes additional loop arguments for cross-stage values and buffer indices [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:416-478]().
- Circular buffer indexing is managed via `loopArgMap` which maps a `(Value, stage)` pair to a specific loop argument index [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:104-105]().

### Epilogue Generation
The epilogue completes the final `maxStage - 1` iterations. If `peelEpilogue` is false, the epilogue is integrated into the kernel using predicates [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:642-743](). Triton also supports custom epilogue peeling for `MMAv5` loops with waits in the last stage [lib/Dialect/TritonGPU/Transforms/Pipeliner/SoftwarePipeliner.cpp:119-123]().

---

## Cross-Stage Value Management

Values defined in stage `i` and used in stage `j` (where `j > i`) are managed as `LiverangeInfo`.

**Diagram: Cross-Stage Value Flow**

```mermaid
graph TB
    subgraph "Liverange_Analysis"
        Analyze["analyzeCrossStageValues()"]
        Def["defStage"]
        Last["lastUseStage"]
    end
    
    subgraph "Circular_Buffer_Management"
        LoopArgs["loopArgMap: (Value, unsigned) -> index"]
        InsIdx["insertIdx: modulo numStages"]
        ExtIdx["extractIdx: modulo numStages"]
    end
    
    Analyze --> Def
    Analyze --> Last
    Def -.determines.-> LoopArgs
    InsIdx -.tracks_writes.-> LoopArgs
    ExtIdx -.tracks_reads.-> LoopArgs
```

Sources: [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:53-56](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipelineExpander.cpp:382-414]()

---

## Async and Hardware-Specific Pipelining

### Hopper WGMMA Pipeline
On NVIDIA Hopper, `ttng::WarpGroupDotOp` can execute asynchronously.
- `rsDotNeedsWait()` determines if a dot operation requires a wait due to its LHS operand being defined inside the loop and not coming from another dot [lib/Dialect/TritonGPU/Transforms/Pipeliner/WGMMAPipeline.cpp:40-56]().
- `updateWaits()` analyzes `ttg::AsyncCommitGroupOp` counts to set optimal `num` values for `ttg::AsyncWaitOp` [lib/Dialect/TritonGPU/Transforms/Pipeliner/WGMMAPipeline.cpp:135-148]().
- `minNumInterleavedCommitOps()` calculates the minimum number of `async_commit_group` operations between a wait and its associated commit, which is used to determine the `num` parameter for `async_wait` [lib/Dialect/TritonGPU/Transforms/Pipeliner/WGMMAPipeline.cpp:61-131]().
- `threadValuesThroughWait` extends live ranges of memory descriptors by adding them as operands to `WarpGroupDotWaitOp` [lib/Dialect/TritonGPU/Transforms/Pipeliner/WGMMAPipeline.cpp:181-182]().

### Lowering to Async Copy
The `lowerLoops` phase converts standard `tt::LoadOp` into `ttg::AsyncCopyGlobalToLocalOp` when pipelining is beneficial [lib/Dialect/TritonGPU/Transforms/Pipeliner/LowerLoops.cpp:171-173]().
- Multi-buffering is implemented by allocating shared memory via `createAlloc()` [lib/Dialect/TritonGPU/Transforms/Pipeliner/LowerLoops.cpp:146-152]().
- `getDefUseStageDiff` determines the required buffer depth by calculating the distance between an operation's definition and its furthest use or wait [lib/Dialect/TritonGPU/Transforms/Pipeliner/LowerLoops.cpp:76-130]().

Sources: [lib/Dialect/TritonGPU/Transforms/Pipeliner/WGMMAPipeline.cpp:40-148](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/LowerLoops.cpp:154-183]()

---

## Pass Integration

The software pipelining is orchestrated through the `PipelinePass`.

**Pass Sequence Diagram**

```mermaid
graph LR
    Lower["lowerLoops()<br/>lib/Dialect/TritonGPU/Transforms/Pipeliner/LowerLoops.cpp"]
    Expand["expandLoops()<br/>lib/Dialect/TritonGPU/Transforms/Pipeliner/SoftwarePipeliner.cpp"]
    Mask["resolveMaskOp()<br/>lib/Dialect/TritonGPU/Transforms/Pipeliner/PipeliningUtility.cpp"]
    
    Lower --> Expand
    Expand --> Mask
```

| Pass Component | Role | Source |
|---|---|---|
| `PipelinePass` | Main entry point for `tritongpu-pipeline` | [lib/Dialect/TritonGPU/Transforms/Pipeliner/SoftwarePipeliner.cpp:171]() |
| `lowerLoops` | Pre-processes IR to use async copies and shared memory | [lib/Dialect/TritonGPU/Transforms/Pipeliner/LowerLoops.cpp]() |
| `expandLoops` | Calls `triton::pipelineForLoop` to emit prologue/kernel/epilogue | [lib/Dialect/TritonGPU/Transforms/Pipeliner/SoftwarePipeliner.cpp:64]() |
| `PipeliningUtility` | Provides `predicateOp` and `wrapInMaskOp` helpers | [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipeliningUtility.cpp:171-188]() |
| `pipelineWgmma` | Asynchronously launches dot operations for WGMMA | [lib/Dialect/TritonGPU/Transforms/Pipeliner/SoftwarePipeliner.cpp:37-45]()

Sources: [lib/Dialect/TritonGPU/Transforms/Pipeliner/SoftwarePipeliner.cpp:171-183](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/PipeliningUtility.cpp:1-188]()

---

# Page: Prefetching and Asynchronous Operations

# Prefetching and Asynchronous Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.h](include/triton/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.h)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.h](include/triton/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.h)
- [lib/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.cpp](lib/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp)
- [lib/Dialect/TritonGPU/Transforms/Prefetch.cpp](lib/Dialect/TritonGPU/Transforms/Prefetch.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.cpp)
- [test/TritonGPU/prefetch.mlir](test/TritonGPU/prefetch.mlir)
- [test/TritonNvidiaGPU/optimize_descriptor_encoding.mlir](test/TritonNvidiaGPU/optimize_descriptor_encoding.mlir)
- [test/TritonNvidiaGPU/tma_lowering.mlir](test/TritonNvidiaGPU/tma_lowering.mlir)
- [third_party/amd/lib/TritonAMDGPUTransforms/OptimizeDescriptorEncoding.cpp](third_party/amd/lib/TritonAMDGPUTransforms/OptimizeDescriptorEncoding.cpp)

</details>



## Purpose and Scope

This document describes the prefetching and asynchronous operation mechanisms in Triton's compiler optimization pipeline. These transformations overlap computation with memory transfers to hide memory latency and improve GPU utilization. The two main components are:

1.  **Prefetching**: A transformation that splits dot operation operands into smaller chunks and pulls the "head" of the load out of the loop.
2.  **Asynchronous Operations**: Hardware-accelerated memory copy and wait operations that run concurrently with computation.

For information about the broader loop pipelining framework, see [Loop Pipelining and Software Pipelining](). For details on memory layout conversions, see [Layout Conversion Lowering]().

---

## Overview

Prefetching and asynchronous operations work together to maximize GPU throughput. The key insight is that while matrix multiplication (`tt.dot`) operations execute, the GPU can simultaneously load data for the next iteration from global memory into shared memory, or from shared memory into registers.

### Transformation Flow

```mermaid
graph TB
    subgraph "Original Loop"
        A1["scf.for"]
        A2["ttg.local_load (shmem → reg)"]
        A3["tt.dot (compute)"]
        A4["scf.yield"]
    end
    
    subgraph "After Prefetch Pass"
        B1["Prologue: Load first K-tile"]
        B2["scf.for (iter_args: %pf_val)"]
        B3["tt.dot (%pf_val)"]
        B4["Load next K-tile while computing"]
        B5["scf.yield (%next_pf_val)"]
    end
    
    subgraph "After Pipeline Pass"
        C1["Prologue: Multiple ttg.async_copy"]
        C2["scf.for (pipelined)"]
        C3["ttg.async_wait"]
        C4["tt.dot (compute)"]
        C5["ttg.async_copy (next)"]
        C6["Epilogue: Drain pipeline"]
    end
    
    A1 --> A2 --> A3 --> A4
    
    A1 -.Prefetch Pass.-> B1
    B1 --> B2
    B2 --> B3 --> B4 --> B5
    
    B2 -.Pipeline Pass.-> C1
    C1 --> C2
    C2 --> C3 --> C4 --> C5 --> C6
```

**Sources:** [lib/Dialect/TritonGPU/Transforms/Prefetch.cpp:3-35](), [test/TritonGPU/prefetch.mlir:14-33]()

---

## The Prefetch Pass

The Prefetch Pass (`tritongpu-prefetch`) rewrites `tt.dot` loops to pull the prefetched head out of the loop and prefetch the next iteration's operands at the end of the loop body. This is primarily used for `ttg.local_load` operations.

### Prefetcher Class Architecture

The `Prefetcher` class manages the transformation of a specific `scf::ForOp`.

```mermaid
graph TD
    subgraph "Prefetcher Class (lib/Dialect/TritonGPU/Transforms/Prefetch.cpp)"
        P_CLASS["Prefetcher"]
        P_FOROP["forOp: scf::ForOp"]
        P_YIELDOP["yieldOp: scf::YieldOp"]
        P_DOTS["dots: SetVector<triton::DotOp>"]
        P_DOT2ASOURCE["dot2aSource: DenseMap<Value, Value>"]
        P_DOT2BSOURCE["dot2bSource: DenseMap<Value, Value>"]
        P_DOT2ATOKEN["dot2aToken: DenseMap<Value, Value>"]
        P_DOT2BTOKEN["dot2bToken: DenseMap<Value, Value>"]
        P_DOT2AVALS["dot2aVals: DenseMap<Value, SmallVector<Value>>"]
        P_DOT2BVALS["dot2bVals: DenseMap<Value, SmallVector<Value>>"]
        P_OPERAND2HEADPREFETCH["operand2headPrefetch: DenseMap<Value, Value>"]
        P_INITMATERIALIZATIONS["initMaterializations: DenseMap<Value, Value>"]
        
        INIT["initialize()"]
        EMIT["emitPrologue()"]
        GEN_PREFETCH["generatePrefetch()"]
        CREATE_NEW_FOR_OP["createNewForOp()"]
        CLONE_LOOP_BODY["cloneLoopBody()"]
        CREATE_YIELD_VALUES["createYieldValues()"]
        CLONE_ELEMENTWISE_OPS["cloneElementwiseOps()"]
    end

    P_CLASS -- "Constructed with" --> P_FOROP
    P_CLASS -- "Initializes" --> P_YIELDOP
    INIT -- "Populates" --> P_DOTS
    INIT -- "Populates" --> P_DOT2ASOURCE
    INIT -- "Populates" --> P_DOT2BSOURCE
    INIT -- "Populates" --> P_DOT2ATOKEN
    INIT -- "Populates" --> P_DOT2BTOKEN
    INIT -- "Populates" --> P_DOT2AVALS
    INIT -- "Populates" --> P_DOT2BVALS
    EMIT -- "Calls" --> GEN_PREFETCH
    CREATE_NEW_FOR_OP -- "Calls" --> CLONE_LOOP_BODY
    CREATE_NEW_FOR_OP -- "Calls" --> CREATE_YIELD_VALUES
    CLONE_LOOP_BODY -- "May call" --> CLONE_ELEMENTWISE_OPS
```

**Sources:** [lib/Dialect/TritonGPU/Transforms/Prefetch.cpp:61-141](), [lib/Dialect/TritonGPU/Transforms/Prefetch.cpp:143-162]()

### Prefetch Logic and Width

The prefetcher splits the K-dimension of a dot operation. The `prefetchWidth` is determined by the hardware and data type. For instance, on NVIDIA GPUs, it often targets the `kWidth` specified in the `DotOp` encoding.

| Key Function | Role |
| :--- | :--- |
| `initialize()` | Validates if the loop is a candidate (checks compute capability, dot encodings, and if operands are promotable). |
| `generatePrefetch()` | Creates a `ttg.memdesc_subslice` and `ttg.local_load` to fetch a specific tile of the operand. [lib/Dialect/TritonGPU/Transforms/Prefetch.cpp:164-210]() |
| `emitPrologue()` | Generates the initial loads before the loop starts. [lib/Dialect/TritonGPU/Transforms/Prefetch.cpp:765]() |
| `createNewForOp()` | Constructs the new `scf.for` with additional `iter_args` for the prefetched values. |

**Sources:** [lib/Dialect/TritonGPU/Transforms/Prefetch.cpp:164-210](), [lib/Dialect/TritonGPU/Transforms/Prefetch.cpp:765]()

---

## Asynchronous Operations

Triton uses specialized IR operations to represent hardware-accelerated asynchronous memory transfers, particularly for moving data from Global Memory to Local (Shared) Memory.

### Key Dialect Operations

| Operation | Dialect | Purpose |
| :--- | :--- | :--- |
| `ttng.async_tma_copy_global_to_local` | TritonNvidiaGPU | Initiates an asynchronous copy from global memory to local (shared) memory using TMA. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:72-74]() |
| `ttng.async_tma_gather` | TritonNvidiaGPU | Initiates an asynchronous gather operation using TMA. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:91-93]() |
| `ttng.async_tma_copy_local_to_global` | TritonNvidiaGPU | Initiates an asynchronous copy from local (shared) memory to global memory using TMA. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:127-129]() |
| `ttng.async_tma_reduce` | TritonNvidiaGPU | Initiates an asynchronous reduction operation using TMA. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:141-143]() |
| `ttng.async_tma_scatter` | TritonNvidiaGPU | Initiates an asynchronous scatter operation using TMA. [lib/Dialect/TritonNvidiaGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:91-93]() |
| `ttng.init_barrier` | TritonNvidiaGPU | Initializes a barrier for asynchronous operations. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:49]() |
| `ttng.wait_barrier` | TritonNvidiaGPU | Waits for a barrier to be released. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:57]() |
| `ttng.inval_barrier` | TritonNvidiaGPU | Invalidates a barrier. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:59]() |
| `ttng.fence_async_shared` | TritonNvidiaGPU | Inserts a fence for asynchronous shared memory operations. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:114]() |
| `ttng.tma_store_wait` | TritonNvidiaGPU | Waits for asynchronous TMA store operations to complete. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:115-116]() |
| `tt.descriptor_load` | Triton | Loads data using a tensor descriptor. [test/TritonNvidiaGPU/tma_lowering.mlir:15]() |
| `tt.descriptor_store` | Triton | Stores data using a tensor descriptor. [test/TritonNvidiaGPU/tma_lowering.mlir:30]() |
| `tt.descriptor_gather` | Triton | Gathers data using a tensor descriptor. [test/TritonNvidiaGPU/tma_lowering.mlir:89]() |
| `tt.descriptor_scatter` | Triton | Scatters data using a tensor descriptor. [test/TritonNvidiaGPU/tma_lowering.mlir:100]() |
| `tt.make_tensor_descriptor` | Triton | Creates a tensor descriptor. [test/TritonNvidiaGPU/tma_lowering.mlir:51]() |

**Sources:** [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:72-74](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:91-93](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:127-129](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:141-143](), [lib/Dialect/TritonNvidiaGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:91-93](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:49](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:57](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:59](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:114](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:115-116](), [test/TritonNvidiaGPU/tma_lowering.mlir:15](), [test/TritonNvidiaGPU/tma_lowering.mlir:30](), [test/TritonNvidiaGPU/tma_lowering.mlir:89](), [test/TritonNvidiaGPU/tma_lowering.mlir:100](), [test/TritonNvidiaGPU/tma_lowering.mlir:51]()

### TMA Lowering and Descriptor Encoding

The `TritonNvidiaGPUTMALoweringPass` is responsible for lowering `tt.descriptor_load`, `tt.descriptor_store`, `tt.descriptor_gather`, `tt.descriptor_scatter`, and `tt.descriptor_reduce` operations into NVIDIA-specific asynchronous TMA (Tensor Memory Accelerator) operations. This involves:

1.  **Shared Memory Allocation**: Allocating shared memory (`ttg.local_alloc`) for the data being transferred. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:38]
2.  **Barrier Management**: Initializing, waiting on, and invalidating barriers (`ttng.init_barrier`, `ttng.wait_barrier`, `ttng.inval_barrier`) to synchronize asynchronous copies. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:49-59]
3.  **Asynchronous Copy Operations**: Emitting `ttng.async_tma_copy_global_to_local`, `ttng.async_tma_gather`, `ttng.async_tma_copy_local_to_global`, `ttng.async_tma_reduce`, or `ttng.async_tma_scatter` operations. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:72-74]
4.  **Shared Memory Fences**: Inserting `ttng.fence_async_shared` to ensure memory ordering. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:114]
5.  **TMA Store Wait**: For store operations, `ttng.tma_store_wait` is used to ensure completion. [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:115-116]

The `TritonNvidiaGPUOptimizeDescriptorEncodingPass` ensures that tensor descriptors used with TMA operations have compatible shared memory encodings, specifically `NVMMASharedEncodingAttr` with `transposed=false`. It provides a fallback to `NVMMASharedEncodingAttr` if the existing encoding is not compatible. [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp:29-80]

The `TMAUtilities.h` and `TMAUtilities.cpp` files define helper functions for determining TMA swizzle modes (`getTMASwizzleMode`) and element types (`getTMAElementType`) based on the tensor descriptor's encoding and element type. These are crucial for correctly encoding the TMA descriptor. [include/triton/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.h:47-52](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.cpp:47-136]()

```mermaid
graph TD
    subgraph "TMA Lowering Process"
        A[tt.descriptor_load/store/gather/scatter/reduce] --> B{TritonNvidiaGPUTMALoweringPass}
        B --> C1[ttg.local_alloc (shared memory)]
        B --> C2[ttng.init_barrier]
        B --> C3[ttng.async_tma_copy_global_to_local / gather / store / reduce / scatter]
        B --> C4[ttng.wait_barrier]
        B --> C5[ttng.inval_barrier]
        B --> C6[ttng.fence_async_shared]
        B --> C7[ttng.tma_store_wait]
        
        D[tt.make_tensor_descriptor] --> E{TMA Descriptor Encoding}
        E -- "Uses" --> F[getTMASwizzleMode]
        E -- "Uses" --> G[getTMAElementType]
        E -- "Ensures compatibility with" --> H[NVMMASharedEncodingAttr]
    end

    subgraph "Descriptor Encoding Optimization"
        I[TritonNvidiaGPUOptimizeDescriptorEncodingPass] --> J{isCompatibleSharedEncoding}
        J -- "Checks for" --> K[NVMMASharedEncodingAttr (transposed=false)]
        J -- "If not compatible, builds" --> L[buildFallbackSharedEncoding]
    end

    B -- "Relies on" --> I
    E -- "Relies on" --> I
```

**Sources:** [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:25-157](), [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp:13-80](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.cpp:47-136]()

### TMA Stores Pipelining

The `pipelineTMAStores` function in `TMAStoresPipeline.cpp` handles pipelining of TMA store operations within a loop. It identifies `tt.DescriptorStoreLikeOpInterface` operations, allocates shared memory for them, and transforms them into asynchronous TMA copy operations.

1.  **Identify TMA Stores**: It walks the loop body to find `tt.DescriptorStoreLikeOpInterface` operations. [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:19-36]()
2.  **Allocate Shared Memory**: For each TMA store, it creates a `ttg.LocalAllocOp` to allocate shared memory for the source data. It reuses allocations for stores with the same shape and types to save shared memory. [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:57-70](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:112-126]()
3.  **Create Async Copy**: It replaces the original store operation with a sequence of `ttng.TMAStoreWaitOp` (read-only), `ttg.LocalStoreOp`, `ttng.FenceAsyncSharedOp`, and the appropriate `ttng.AsyncTMACopyLocalToGlobalOp`, `ttng.AsyncTMAReduceOp`, or `ttng.AsyncTMAScatterOp`. [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:72-97]()
4.  **Deallocate Shared Memory**: After the loop, it inserts `ttng.TMAStoreWaitOp` (non-read-only) and `ttg.LocalDeallocOp` to deallocate the shared memory buffers. [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:136-142]()
5.  **Lower TMA Descriptors**: If device-side TMA is used, it calls `lowerTMADescriptors` to multibuffer any descriptors in the loop. [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:99-103](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:144-148]()

**Sources:** [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:105-150]()

---

## Lowering to LLVM

Asynchronous operations are lowered to target-specific intrinsics to utilize hardware features like NVIDIA's `cp.async` or AMD's `global_load_lds`.

### AMD Lowering Example

On AMD CDNA3/CDNA4 architectures (e.g., `gfx942`, `gfx950`), asynchronous operations map to specific `rocdl` intrinsics:

*   **Async Copy**: Lowered to `rocdl.global.load.async.lds` or `rocdl.raw.ptr.buffer.load.async.lds`.
*   **Wait**: Lowered to `rocdl.wait.asyncmark`. The commit group count is passed through directly as LLVM handles the final `waitcnt` logic.
*   **Commit**: Lowered to `rocdl.asyncmark`.

**Sources:** [test/Conversion/amd/async_ops_to_llvm.mlir:16-114](), [test/Conversion/amd/buffer_load_to_local_to_llvm.mlir:16-44](), [test/Conversion/amd/async_ops_to_llvm.mlir:79-97]()

### Alias Analysis for Async Ops

To help LLVM optimize around asynchronous transfers, Triton attaches `alias_scopes` and `noalias_scopes` to these operations. This informs the LLVM optimizer that memory being written by an async copy does not conflict with other local loads until a wait occurs. The scopes are typically identified as `amdg.AsyncCopies` and `amdg.LocalLoads`.

**Sources:** [test/Conversion/amd/async-ops-alias-scopes.mlir:4-22](), [test/Conversion/amd/async-ops-alias-scopes.mlir:73-79]()

### Hardware-Specific ID Retrieval

Asynchronous coordination often depends on knowing the current warp or wave ID.
*   On `gfx12`, Triton uses the `rocdl.wave.id` instruction.
*   On `gfx9` (CDNA3/4), there is no dedicated hardware instruction for `wave_id`. It is computed from `rocdl.workitem.id.x` divided by the warp size, followed by a `rocdl.readfirstlane` instruction to ensure the value is scalarized and stored in a scalar register (e.g., initializing `$m0`).

**Sources:** [third_party/amd/lib/TritonAMDGPUToLLVM/WarpIdOpToLLVM.cpp:44-65](), [test/Conversion/amd/warp_id_to_llvm.mlir:10-17]()

---

# Page: Memory Coalescing and Access Optimization

# Memory Coalescing and Access Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Analysis/AxisInfo.h](include/triton/Analysis/AxisInfo.h)
- [include/triton/Conversion/TritonToTritonGPU/Passes.h](include/triton/Conversion/TritonToTritonGPU/Passes.h)
- [include/triton/Conversion/TritonToTritonGPU/Passes.td](include/triton/Conversion/TritonToTritonGPU/Passes.td)
- [include/triton/Dialect/Triton/IR/Utility.h](include/triton/Dialect/Triton/IR/Utility.h)
- [include/triton/Dialect/Triton/Transforms/LoopPeeling.h](include/triton/Dialect/Triton/Transforms/LoopPeeling.h)
- [include/triton/Dialect/TritonGPU/Transforms/TritonGPUConversion.h](include/triton/Dialect/TritonGPU/Transforms/TritonGPUConversion.h)
- [lib/Analysis/AxisInfo.cpp](lib/Analysis/AxisInfo.cpp)
- [lib/Conversion/TritonToTritonGPU/CMakeLists.txt](lib/Conversion/TritonToTritonGPU/CMakeLists.txt)
- [lib/Conversion/TritonToTritonGPU/TritonGPUConversion.cpp](lib/Conversion/TritonToTritonGPU/TritonGPUConversion.cpp)
- [lib/Dialect/Triton/IR/Utility.cpp](lib/Dialect/Triton/IR/Utility.cpp)
- [lib/Dialect/Triton/Transforms/LoopPeeling.cpp](lib/Dialect/Triton/Transforms/LoopPeeling.cpp)
- [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp](lib/Dialect/TritonGPU/Transforms/Coalesce.cpp)
- [test/Analysis/amd/test-alignment.mlir](test/Analysis/amd/test-alignment.mlir)
- [test/Analysis/test-alignment.mlir](test/Analysis/test-alignment.mlir)
- [test/Conversion/triton_to_tritongpu.mlir](test/Conversion/triton_to_tritongpu.mlir)
- [test/TritonGPU/coalesce.mlir](test/TritonGPU/coalesce.mlir)
- [test/include/Analysis/TestAxisInfo.h](test/include/Analysis/TestAxisInfo.h)
- [third_party/amd/include/Analysis/AxisInfoExt.h](third_party/amd/include/Analysis/AxisInfoExt.h)
- [third_party/amd/lib/Analysis/AxisInfoExt.cpp](third_party/amd/lib/Analysis/AxisInfoExt.cpp)

</details>



## Purpose and Scope

This page explains how Triton optimizes memory access patterns to maximize GPU memory bandwidth through coalescing. Memory coalescing refers to combining multiple memory accesses from different threads into fewer, wider transactions that can be serviced more efficiently by the memory system. The compiler analyzes tensor layouts, access patterns, and thread mappings to determine optimal vectorization strategies for load and store operations.

For information about shared memory layout optimization and swizzling, see [Memory Descriptors and Shared Memory Layouts](#3.5). For information about prefetching and asynchronous memory operations in the context of pipelining, see [Prefetching and Asynchronous Operations](#4.5). For the actual lowering of memory operations to LLVM IR, see [Memory Operations Lowering](#5.2).

---

## Memory Access Pattern Analysis

The compiler performs contiguity and alignment analysis to determine vectorization opportunities for memory operations. The analysis is performed by `ModuleAxisInfoAnalysis` which tracks properties of tensor values through the computation graph.

### Axis Information Lattice

The `AxisInfo` class represents known properties of a value's axes in a dataflow lattice [include/triton/Analysis/AxisInfo.h:23-175](). It tracks three primary vectors:
*   **Contiguity**: The length of the shortest sequence of contiguous integers along a dimension [include/triton/Analysis/AxisInfo.h:45-67]().
*   **Divisibility**: The largest power of two that divides the first element of all groups of length contiguity along a dimension [include/triton/Analysis/AxisInfo.h:70-93]().
*   **Constancy**: The length of the shortest sequence of repeating values along a dimension [include/triton/Analysis/AxisInfo.h:105-121]().
*   **Constant Value**: The exact fixed-width integer scalar or splat bits, if known [include/triton/Analysis/AxisInfo.h:174-175]().

"AxisInfo Analysis Flow"

```mermaid
graph TD
    A["Operation (e.g., arith.addi, tt.make_range)"]
    B["AxisInfoVisitor::getAxisInfo"]
    C["AxisInfo Lattice State"]
    D["contiguity[d]"]
    E["divisibility[d]"]
    F["constancy[d]"]
    G["constantValue"]
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
```

Sources:
- [include/triton/Analysis/AxisInfo.h:23-175]()
- [lib/Analysis/AxisInfo.cpp:39-63]()

### Contiguity and Vectorization Detection

The compiler uses `AxisInfo` to determine how many consecutive elements each thread accesses. The `ConstantEvaluator` within the axis analysis helps refine these bounds for arithmetic operations [lib/Analysis/AxisInfo.cpp:39-63]().

The `TritonGPUCoalesce` pass uses this analysis to determine the best layout for memory accesses. It determines the pointer's `AxisInfo` and builds a coalesced encoding using `buildCoalescedEncoding` [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:82-105]().

Sources:
- [lib/Analysis/AxisInfo.cpp:39-63]()
- [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:82-105]()

---

## The Coalescing Pass

The `CoalescePass` is a `ModulePass` that transforms memory operations to use layouts optimized for coalesced access [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:71-121]().

"Coalescing Transformation Pipeline"

```mermaid
graph TD
    A["ModuleOp"]
    B["ModuleAxisInfoAnalysis"]
    C["Identify tt.load / tt.store"]
    D["buildCoalescedEncoding()"]
    E["convertDistributedOpEncoding()"]
    F["New Layout (L2)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

The pass follows these steps:
1.  Runs `ModuleAxisInfoAnalysis` to gather `AxisInfo` for all values [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:80]().
2.  Walks the module to find memory access operations (Load, Store, Atomic) [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:86-89]().
3.  For each operation, determines a "coalesced" layout where the fastest-varying dimension in memory matches the fastest-varying dimension in the thread mapping [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:101-104]().
4.  Replaces the original operation with one using the new layout, inserting `ttg.convert_layout` ops via `convertDistributedOpEncoding` [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:117-120]().

Sources:
- [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:71-121]()

---

## Instruction Reordering for Access Optimization

The `TritonGPUReorderInstructions` pass further optimizes memory performance by moving operations to reduce register pressure and improve scheduling.

Key reordering strategies include:
*   **Sinking Conversions**: Moving `ttg.convert_layout` after the last `ttg.local_dealloc` in its block to free up registers earlier.
*   **Hoisting Allocations**: Moving `ttg.local_alloc` immediately after its source definition (unless it's a scalar/splat) to minimize the lifetime of the source tensor in registers.
*   **Dot Operand Ordering**: Moving `dot` operand conversions so that operand 1 (B) is processed after operand 0 (A) if it helps avoid write-after-read hazards or improves dominance.

"Instruction Reordering Logic"

```mermaid
graph LR
    A["triton::gpu::ConvertLayoutOp"] -- "Sink" --> B["After LocalDeallocOp"]
    C["triton::gpu::LocalAllocOp"] -- "Move After" --> D["Defining argOp"]
    E["Dot Operand 1 Load"] -- "Move After" --> F["Dot Operand 0 Load"]
```

Sources:
- [test/TritonGPU/reorder-instructions.mlir:48-68]()

---

## Layout-Driven Vectorization

Vectorization in Triton is heavily dependent on the `BlockedEncodingAttr`. The compiler selects `sizePerThread` and `order` to ensure that consecutive threads in the same warp access consecutive memory locations.

### Vectorization for Descriptor Operations
For hardware features like NVIDIA TMA (Tensor Memory Accelerator), the compiler picks layouts that support up to 16-byte vectorization even when L1 coalescing is handled by hardware [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:26-29]().

```cpp
// lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:37-41
int maxVectorSize = 128 / type.getElementTypeBitWidth();
int vectorSize = std::min(numElemsPerThread, maxVectorSize);
SmallVector<unsigned> sizePerThread(type.getRank(), 1);
sizePerThread.back() = vectorSize;
```

For TMA `gather4` and `scatter4` instructions, the compiler enforces a specific index layout where 4 consecutive indices are available to the issuing threads [lib/Conversion/TritonToTritonGPU/TritonGPUConversion.cpp:118-142](). This is handled by `getNewIndicesType` and `convertGatherScatterIndices` functions [lib/Conversion/TritonToTritonGPU/TritonGPUConversion.cpp:118-158]().

Sources:
- [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp:30-51]()
- [lib/Conversion/TritonToTritonGPU/TritonGPUConversion.cpp:118-142]()
- [lib/Conversion/TritonToTritonGPU/TritonGPUConversion.cpp:118-158]()

---

## Test Verification of Alignment and Coalescing

Triton uses specialized test passes to verify that axis information and alignment are correctly inferred.

### Alignment Inference Examples
The `test-print-alignment` pass verifies `AxisInfo` properties [test/Analysis/test-alignment.mlir:1-15]().
*   `arith.constant 1`: Results in `contiguity = [1], divisibility = [1], constancy = [1], constant_value = 1`.
*   `arith.extui %minus_one : i8 to i32`: Results in `constant_value = 255` [test/Analysis/test-alignment.mlir:22]().
*   Truncation of constants can improve divisibility if bits are zeroed [test/Analysis/test-alignment.mlir:34-35]().

The `AxisInfoAnalysisExt` class in the AMD backend extends the base `AxisInfoAnalysis` to handle AMD-specific operations like `amdgpu::ExtractSliceOp` [third_party/amd/lib/Analysis/AxisInfoExt.cpp:1-66](). This ensures that axis information is correctly propagated through such operations, which is crucial for optimizing memory access patterns on AMD GPUs.

Sources:
- [test/Analysis/test-alignment.mlir:1-105]()
- [third_party/amd/lib/Analysis/AxisInfoExt.cpp:1-66]()

### Coalescing Verification
The `tritongpu-coalesce` pass is verified by checking if `tt.load` and `tt.store` operations are converted to layouts with higher `sizePerThread` on the contiguous dimension (order[0]) [test/TritonGPU/coalesce.mlir:11-20]().

Sources:
- [test/TritonGPU/coalesce.mlir:1-50]()

---

## Alias Analysis in Shared Memory

The `SharedMemoryAliasAnalysis` is used during memory optimization to determine if different memory descriptors point to the same physical shared memory buffer.

*   `LocalAllocOp` creates a new buffer.
*   `MemDescViewTrait` operations (like `memdesc_trans` or `memdesc_index`) create aliases to existing buffers.
*   Control flow operations like `arith.select` join alias sets.

Sources:
- [test/Analysis/test-alias.mlir:40-92]()

---

# Page: Memory Analysis and Allocation

# Memory Analysis and Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Analysis/Alias.h](include/triton/Analysis/Alias.h)
- [include/triton/Analysis/Allocation.h](include/triton/Analysis/Allocation.h)
- [include/triton/Analysis/BufferRegion.h](include/triton/Analysis/BufferRegion.h)
- [include/triton/Analysis/Membar.h](include/triton/Analysis/Membar.h)
- [include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOpInterfaces.td](include/triton/Dialect/TritonNvidiaGPU/IR/TritonNvidiaGPUOpInterfaces.td)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/ClusterBarrierInsertion.h](include/triton/Dialect/TritonNvidiaGPU/Transforms/ClusterBarrierInsertion.h)
- [lib/Analysis/Alias.cpp](lib/Analysis/Alias.cpp)
- [lib/Analysis/Allocation.cpp](lib/Analysis/Allocation.cpp)
- [lib/Analysis/BufferRegion.cpp](lib/Analysis/BufferRegion.cpp)
- [lib/Analysis/Membar.cpp](lib/Analysis/Membar.cpp)
- [lib/Dialect/TritonGPU/Transforms/HoistTMEMAlloc.cpp](lib/Dialect/TritonGPU/Transforms/HoistTMEMAlloc.cpp)
- [lib/Dialect/TritonGPU/Transforms/OptimizeAccumulatorInit.cpp](lib/Dialect/TritonGPU/Transforms/OptimizeAccumulatorInit.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/ClusterBarrierInsertion.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/ClusterBarrierInsertion.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/MMALowering.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/MMALowering.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/ProxyFenceInsertion.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/ProxyFenceInsertion.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/TMemBarrierInsertion.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/TMemBarrierInsertion.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/TensorMemoryAllocation.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/TensorMemoryAllocation.cpp)
- [test/Analysis/test-alias.mlir](test/Analysis/test-alias.mlir)
- [test/Analysis/test-allocation.mlir](test/Analysis/test-allocation.mlir)
- [test/Analysis/test-buffer-region-alias.mlir](test/Analysis/test-buffer-region-alias.mlir)
- [test/Analysis/test-buffer-region-layout-alias.mlir](test/Analysis/test-buffer-region-layout-alias.mlir)
- [test/Analysis/test-buffer-region.mlir](test/Analysis/test-buffer-region.mlir)
- [test/Analysis/test-membar-ttng.mlir](test/Analysis/test-membar-ttng.mlir)
- [test/Analysis/test-membar.mlir](test/Analysis/test-membar.mlir)
- [test/TritonGPU/accumulator-init.mlir](test/TritonGPU/accumulator-init.mlir)
- [test/TritonGPU/hoist-tmem-alloc.mlir](test/TritonGPU/hoist-tmem-alloc.mlir)
- [test/TritonGPU/proxy_fence_insertion.mlir](test/TritonGPU/proxy_fence_insertion.mlir)
- [test/TritonNvidiaGPU/membar-cluster.mlir](test/TritonNvidiaGPU/membar-cluster.mlir)
- [test/TritonNvidiaGPU/mma_lowering.mlir](test/TritonNvidiaGPU/mma_lowering.mlir)
- [test/TritonNvidiaGPU/test_tensor_memory_allocation.mlir](test/TritonNvidiaGPU/test_tensor_memory_allocation.mlir)
- [test/TritonNvidiaGPU/tmem_barrier_insertion.mlir](test/TritonNvidiaGPU/tmem_barrier_insertion.mlir)
- [test/lib/Analysis/CMakeLists.txt](test/lib/Analysis/CMakeLists.txt)
- [test/lib/Analysis/TestAlias.cpp](test/lib/Analysis/TestAlias.cpp)
- [test/lib/Analysis/TestAxisInfo.cpp](test/lib/Analysis/TestAxisInfo.cpp)
- [test/lib/Analysis/TestBufferRegion.cpp](test/lib/Analysis/TestBufferRegion.cpp)
- [test/lib/Analysis/TestMembar.cpp](test/lib/Analysis/TestMembar.cpp)
- [unittest/Analysis/UtilityTest.cpp](unittest/Analysis/UtilityTest.cpp)

</details>



This document describes the memory analysis and allocation infrastructure in Triton, which manages shared memory usage on GPUs and ensures correct synchronization through barrier placement. This system analyzes operations to determine their shared memory requirements, allocates buffers efficiently using graph coloring, tracks memory dependencies, and inserts synchronization barriers where needed.

## System Overview

The memory analysis and allocation system consists of three main components:

1.  **Shared Memory Allocation** (`Allocation` class): Assigns offsets to shared memory buffers using graph coloring to minimize total memory usage.
2.  **Memory Barrier Analysis** (`MembarAnalysis` class): Inserts synchronization barriers to prevent data races (RAW/WAR/WAW hazards).
3.  **Alias Analysis** (`SharedMemoryAliasAnalysis` class): Tracks which values may point to the same shared memory locations.

These components work together during the compilation pipeline to ensure correct and efficient use of GPU shared memory.

Title: Memory Analysis System Architecture
```mermaid
graph TB
    subgraph "Input IR"
        A["FunctionOpInterface<br/>(tt.func)"]
    end
    
    subgraph "Analysis Phase"
        B["SharedMemoryAliasAnalysis<br/>visitOperation()"]
        C["AllocationAnalysis<br/>getValuesAndSizes()"]
        D["MembarAnalysis<br/>resolve()"]
    end
    
    subgraph "Key Data Structures"
        E["BufferT<br/>{size, offset, alignment, kind}"]
        F["BlockInfo<br/>{syncReadSlices, syncWriteSlices}"]
        G["BufferId<br/>{offset, size}"]
        H["BufferRangeMapT<br/>Buffer -> Interval"]
    end
    
    subgraph "Core Algorithms"
        I["Liveness::getLiveOperations<br/>Post-order traversal"]
        J["calculateStarts() + colorBuffers()<br/>Graph coloring"]
        K["intersects()<br/>Hazard detection"]
    end
    
    A --> B
    A --> C
    C --> D
    
    C --> E
    D --> F
    C --> G
    C --> H
    
    C --> I
    I --> J
    D --> K
```
Sources: [lib/Analysis/Allocation.cpp:1-19](), [lib/Analysis/Membar.cpp:1-11](), [lib/Analysis/Alias.cpp:1-8]()

## Buffer Classification and Size Computation

Triton identifies three types of shared memory buffers, each with different characteristics and lifetime management defined in the `BufferKind` enum [include/triton/Analysis/Allocation.h:174-174]():

| Buffer Kind | Created By | Lifetime | Example Use Case |
| :--- | :--- | :--- | :--- |
| **Explicit** | `ttg.local_alloc` | User-controlled | Data staging for matrix multiplication |
| **Scratch** | Operations needing temp storage | Single operation scope | Reduction workspace, scan buffers |
| **Virtual** | Function calls | Call duration | Callee's shared memory needs |

### Buffer Types and Creation

The `BufferT` struct [include/triton/Analysis/Allocation.h:170-200]() represents a shared memory buffer. It includes `neighbors` for partitioned tensors, which reside in different physical partitions but may be analyzed together [include/triton/Analysis/Allocation.h:185-185]().

Title: Buffer Types in the Allocation System
```mermaid
graph LR
    subgraph "Buffer_Creation"
        A1["ttg.local_alloc<br/>getExplicitValueSize()"]
        A2["tt.reduce / tt.scan<br/>defaultAllocationAnalysisScratchSizeFn()"]
        A3["tt.call<br/>getScratchValueSize()"]
        A4["ttg.convert_layout<br/>getNumScratchElemsSwizzledCvt()"]
    end
    
    subgraph "BufferT_Kind_enum"
        B1["BufferKind::Explicit"]
        B2["BufferKind::Scratch"]
        B3["BufferKind::Virtual"]
    end
    
    subgraph "Allocation_Internal"
        C["BufferT<br/>Stores id, size, offset, alignment"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B2
    
    B1 --> C
    B2 --> C
    B3 --> C
```
Sources: [lib/Analysis/Allocation.cpp:95-147](), [include/triton/Analysis/Allocation.h:170-200]()

### Scratch Size Computation

Operations delegate to `defaultAllocationAnalysisScratchSizeFn` [lib/Analysis/Allocation.cpp:95-147]() to compute the exact buffer size needed.

- **Reduce operations**: `ReduceOpHelper(reduceOp).getScratchSizeInBytes()` computes workspace size based on warp synchronization [lib/Analysis/Allocation.cpp:96-98]().
- **Scan operations**: `ScanLoweringHelper(scanOp).getScratchSizeInBytes()` calculates space for inter-warp communication [lib/Analysis/Allocation.cpp:99-102]().
- **Layout conversions**: `getNumScratchElemsSwizzledCvt()` uses `optimalSwizzlingLdSt` [lib/Analysis/Allocation.cpp:52-53]() to determine buffer size while avoiding bank conflicts. It calculates elements based on the `reps` dimension of the resulting layout [lib/Analysis/Allocation.cpp:54-60]().
- **Atomic operations**: `getResultBroadcastScratchSize()` determines if scratch is needed to store values for threads not participating in the atomic operation (e.g., due to broadcasting) [lib/Analysis/Allocation.cpp:75-93]().
- **NVIDIA TMA**: `ttng.TensormapCreateOp` requires exactly 128 bytes for the TMA descriptor [lib/Analysis/Allocation.cpp:139-142]().

Sources: [lib/Analysis/Allocation.cpp:41-69](), [lib/Analysis/Allocation.cpp:95-147]()

## Allocation Algorithm: Graph Coloring with Liveness Analysis

The core allocation algorithm minimizes shared memory usage through a multi-phase process executed in `Allocation::run()` [include/triton/Analysis/Allocation.h:93-97]().

### Phase 1: Liveness Analysis

The allocator determines when each buffer is live by calling `resolveLiveness()` [lib/Analysis/Allocation.cpp:254-362]().

1.  **Assigning operation IDs**: Uses a post-order traversal to assign IDs to operations [lib/Analysis/Allocation.cpp:268-285]().
2.  **Computing liveness ranges**: For explicit buffers, it uses `mlir::Liveness` to find the range of operations where a value is live [lib/Analysis/Allocation.cpp:304-337]().
3.  **Alias handling**: `resolveAliasBufferLiveness()` ensures that aliased buffers have a unified liveness range [lib/Analysis/Allocation.cpp:211-222]().
4.  **Scratch ranges**: Scratch buffers are typically live only for the duration of the single operation that created them [lib/Analysis/Allocation.cpp:290-302]().

Sources: [lib/Analysis/Allocation.cpp:254-362](), [lib/Analysis/Allocation.cpp:211-222]()

### Phase 2: Initial Offset Calculation

The `calculateStarts()` method [lib/Analysis/Allocation.cpp:438-497]() assigns preliminary offsets using a greedy algorithm. It maintains a `tripleMap` which tracks available memory regions over time intervals.

Title: calculateStarts() Greedy Offset Assignment
```mermaid
graph TB
    A["calculateStarts()<br/>Sort buffers by size DESC"]
    B["Initialize tripleMap<br/>offset -> Interval"]
    
    C["For each buffer"]
    D["Find entry in tripleMap where<br/>bufferRange ∩ entry.range == ∅"]
    
    E["offset = alignTo(entry.offset, alignment)"]
    F["Assign buffer.offset"]
    
    G["Split/Insert new tripleMap entries"]
    H["Remove consumed entry"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> C
```
Sources: [lib/Analysis/Allocation.cpp:438-497]()

### Phase 3: Graph Coloring and Offset Refinement

`colorBuffers()` [lib/Analysis/Allocation.cpp:499-539]() builds an interference graph where an edge exists between two buffers if their lifetimes overlap AND their assigned memory ranges overlap.

1.  **Interference Graph**: Created using `DenseMap<BufferT *, DenseSet<BufferT *>>` [lib/Analysis/Allocation.cpp:500-500]().
2.  **Coloring**: A greedy coloring algorithm is applied to the graph [lib/Analysis/Allocation.cpp:515-535]().
3.  **Refinement**: `updateOffsets()` [lib/Analysis/Allocation.cpp:541-587]() iteratively bumps offsets of buffers with higher color values until no conflicts remain.

Sources: [lib/Analysis/Allocation.cpp:499-539](), [lib/Analysis/Allocation.cpp:541-587]()

## Memory Barrier and Synchronization Analysis

`MembarAnalysis` ensures memory consistency by inserting barriers between operations that access shared memory.

### AllocationSlice: Tracking Memory Access

The `AllocationSlice` struct [lib/Analysis/Membar.cpp:14-31]() represents an access to a portion of an allocation. It tracks:
- `allocationInterval`: The physical memory range [lib/Analysis/Membar.cpp:15-15]().
- `subsliceOffsets`: Logical offsets if the access is a sub-region (e.g., from `ttg.MemDescSubsliceOp`) [lib/Analysis/Membar.cpp:23-30]().
- `accessTy`: The `MemDescType` providing layout information [lib/Analysis/Membar.cpp:18-19]().

Hazards are detected using `intersects()` [lib/Analysis/Membar.cpp:33-75](), which checks if physical intervals overlap and if logical subslices are disjoint across all dimensions.

Sources: [lib/Analysis/Membar.cpp:14-31](), [lib/Analysis/Membar.cpp:33-75]()

### BlockInfo and Hazard Detection

`BlockInfo` [include/triton/Analysis/Membar.h:103-176]() tracks `syncReadSlices` and `syncWriteSlices`. It detects hazards using `isIntersected()`:
- **RAW**: `syncWriteSlices` vs `other.syncReadSlices` [include/triton/Analysis/Membar.h:150-152]().
- **WAR**: `syncReadSlices` vs `other.syncWriteSlices` [include/triton/Analysis/Membar.h:154-156]().
- **WAW**: `syncWriteSlices` vs `other.syncWriteSlices` [include/triton/Analysis/Membar.h:158-160]().

The `syncIfNeeded` method [lib/Analysis/Membar.cpp:122-133]() is responsible for inserting barriers. If an intersection is detected, it inserts either a `triton::gpu::BarrierOp` or a `ttng::ClusterBarrierOp` [lib/Analysis/Membar.cpp:135-143]() depending on whether the operation involves cross-CTA synchronization.

Sources: [include/triton/Analysis/Membar.h:103-176](), [lib/Analysis/Membar.cpp:122-143]()

### TMEM Allocation and Cluster Barriers

For NVIDIA GPUs, `ttng::TMEMAllocOp` is used for Tensor Memory (TMEM) allocation. The `HoistTMEMAlloc` pass [lib/Dialect/TritonGPU/Transforms/HoistTMEMAlloc.cpp:22-23]() optimizes TMEM operations.

Cluster barriers (`ttng::ClusterBarrierOp`) are inserted for operations that involve cross-CTA shared memory access, such as `ttg.convert_layout` when its source and destination layouts have different `CGALayout` attributes [test/TritonNvidiaGPU/membar-cluster.mlir:15-21](). The `ClusterBarrierInsertion` pass [lib/Dialect/TritonNvidiaGPU/Transforms/ClusterBarrierInsertion.cpp:1-8]() handles this. A relaxed cluster barrier (`{relaxed = true}`) does not synchronize memory and still requires a strong barrier if shared memory is reused [test/TritonNvidiaGPU/membar-cluster.mlir:27-39]().

Sources: [lib/Dialect/TritonGPU/Transforms/HoistTMEMAlloc.cpp:22-23](), [lib/Dialect/TritonNvidiaGPU/Transforms/ClusterBarrierInsertion.cpp:1-8](), [test/TritonNvidiaGPU/membar-cluster.mlir:15-21](), [test/TritonNvidiaGPU/membar-cluster.mlir:27-39]()

## Proxy Fence Insertion (NVIDIA Specific)

For Hopper and later architectures, Triton performs `ProxyFenceInsertion` [lib/Dialect/TritonNvidiaGPU/Transforms/ProxyFenceInsertion.cpp:152-173](). This pass inserts `ttng.fence_async_shared` to manage consistency between the generic proxy (used by standard loads/stores) and the async proxy (used by TMA and `st.async`).

- **Hazard Detection**: The analysis tracks generic and async frontiers [lib/Dialect/TritonNvidiaGPU/Transforms/ProxyFenceInsertion.cpp:36-65]().
- **Scope**: Fences can be at `kCTAScope` or `kClusterScope` [lib/Dialect/TritonNvidiaGPU/Transforms/ProxyFenceInsertion.cpp:23-32]().
- **TMA Consistency**: TMA operations access memory through the async proxy, requiring fences when preceding generic stores target the same physical region [lib/Dialect/TritonNvidiaGPU/Transforms/ProxyFenceInsertion.cpp:113-127]().

Sources: [lib/Dialect/TritonNvidiaGPU/Transforms/ProxyFenceInsertion.cpp:23-148]()

## Shared Memory Alias Analysis

`SharedMemoryAliasAnalysis` [lib/Analysis/Alias.cpp:23-64]() tracks which values may point to the same shared memory locations.

- **LocalAllocOp**: Always creates a new buffer (unique alias) [lib/Analysis/Alias.cpp:37-39]().
- **MemDescViewTrait**: Operations like `memdesc_trans` or `memdesc_subslice` inherit the alias set of their operand [lib/Analysis/Alias.cpp:40-42]().
- **Control Flow**: `arith.select` and block arguments join alias sets from multiple paths [lib/Analysis/Alias.cpp:61-64]().

Sources: [lib/Analysis/Alias.cpp:23-64](), [lib/Analysis/Alias.cpp:10-21]()

---

# Page: Warp Specialization

# Warp Specialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/Transforms/Partition.h](include/triton/Dialect/TritonGPU/Transforms/Partition.h)
- [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/AutomaticWarpSpecialization.cpp](lib/Dialect/TritonGPU/Transforms/WarpSpecialization/AutomaticWarpSpecialization.cpp)
- [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/Partition.cpp](lib/Dialect/TritonGPU/Transforms/WarpSpecialization/Partition.cpp)
- [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionLoops.cpp](lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionLoops.cpp)
- [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionScheduling.cpp](lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionScheduling.cpp)
- [python/test/unit/language/test_warp_specialization.py](python/test/unit/language/test_warp_specialization.py)
- [test/Hopper/WarpSpecialization/ws_code_partition.mlir](test/Hopper/WarpSpecialization/ws_code_partition.mlir)
- [test/NVWS/aref-tmem-insertion.mlir](test/NVWS/aref-tmem-insertion.mlir)
- [test/NVWS/assign_stage_phase.mlir](test/NVWS/assign_stage_phase.mlir)
- [test/NVWS/insert_aref.mlir](test/NVWS/insert_aref.mlir)
- [test/NVWS/lower_aref.mlir](test/NVWS/lower_aref.mlir)
- [test/TritonGPU/partition-loops.mlir](test/TritonGPU/partition-loops.mlir)
- [test/TritonGPU/partition-scheduling.mlir](test/TritonGPU/partition-scheduling.mlir)
- [third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/CodePartitionUtility.cpp](third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/CodePartitionUtility.cpp)
- [third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/CodePartitionUtility.h](third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/CodePartitionUtility.h)
- [third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/WSBuffer.cpp](third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/WSBuffer.cpp)
- [third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/WSCodePartition.cpp](third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/WSCodePartition.cpp)
- [third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/WSLowerMem.cpp](third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/WSLowerMem.cpp)
- [third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/WSLowerToken.cpp](third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/WSLowerToken.cpp)
- [third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/WSSpecialize.cpp](third_party/nvidia/hopper/lib/Transforms/WarpSpecialization/WSSpecialize.cpp)
- [third_party/nvidia/lib/Dialect/NVWS/Transforms/AssignStagePhase.cpp](third_party/nvidia/lib/Dialect/NVWS/Transforms/AssignStagePhase.cpp)
- [third_party/nvidia/lib/Dialect/NVWS/Transforms/InsertAref.cpp](third_party/nvidia/lib/Dialect/NVWS/Transforms/InsertAref.cpp)
- [third_party/nvidia/lib/Dialect/NVWS/Transforms/InsertTmemAref.cpp](third_party/nvidia/lib/Dialect/NVWS/Transforms/InsertTmemAref.cpp)
- [third_party/nvidia/lib/Dialect/NVWS/Transforms/LowerAref.cpp](third_party/nvidia/lib/Dialect/NVWS/Transforms/LowerAref.cpp)

</details>



## Purpose and Scope

Warp Specialization is a compiler transformation and hardware-aware feature that enables different groups of warps within a CTA (Cooperative Thread Array) to execute distinct code paths with independent resource allocations. This capability is critical for modern GPU architectures like NVIDIA Hopper and Blackwell, where overlapping asynchronous memory operations (TMA) or matrix computation (TCGen5) with other tasks requires dedicated warp groups.

The specialization system partitions CTA execution into multiple **partitions**, assigning specific operations to warp groups that can have different register budgets. This transformation is handled through several passes including `PartitionScheduling`, `PartitionLoops`, and backend-specific passes like `NVWSLowerAref`.

## Partitioning and Scheduling

The compiler automatically determines how to partition operations across warp groups through dataflow analysis and heuristics.

### Partition Scheduling Pass
The `TritonGPUPartitionScheduling` pass assigns partitions to operations within each warp-specialized loop. It constructs a dataflow graph where nodes represent operations and edges represent MLIR values [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionScheduling.cpp:14-22]().

**Scheduling Logic:**
1.  **Categorization:** Operations are split into "data" ops (load, store, MMA) and "non-data" ops (index calculations) [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionScheduling.cpp:16-18]().
2.  **Initial Assignment:** Every "data" operation is initially assigned to its own unique partition [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionScheduling.cpp:24-25]().
3.  **Heuristic Merging:** The pass applies heuristics to merge partitions until a fixed point is reached. This ensures related data operations (e.g., a load and its corresponding MMA) reside in the same partition where beneficial [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionScheduling.cpp:25-29]().
4.  **Propagation:** Partition assignments are propagated to "non-data" ops. This pulls necessary index calculations into the partitions that require them, potentially duplicating calculations across multiple partitions if needed [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionScheduling.cpp:32-34]().

### Partition Attributes
Operations carry partition information via attributes:
*   `ttg.partition`: An array of integers indicating which partitions the operation belongs to [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/Partition.cpp:73-76]().
*   `ttg.partition.outputs`: For operations with regions (like `scf.for`), defines which partition produces which result [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/Partition.cpp:78-83]().

Sources: [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionScheduling.cpp:1-42](), [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/Partition.cpp:1-155]()

## Asynchronous Reference (Aref) System

To communicate data and synchronization between specialized warp groups, Triton uses an "Aref" (Asynchronous Reference) abstraction. This system manages multi-buffered shared memory and hardware barriers.

### Aref Insertion
The `NVWSInsertAref` pass identifies values produced in one partition and consumed in another. It replaces direct tensor/memdesc usage with `nvws.aref` operations [third_party/nvidia/lib/Dialect/NVWS/Transforms/InsertAref.cpp:36-62]().

**Warp Specialization Data Flow**
```mermaid
graph TD
    ["NVWS_ArefCreateOp"] -- "Aref Handle" --> ArefPutEnter["NVWS_ArefPutEnterOp"]
    ["NVWS_ArefCreateOp"] -- "Aref Handle" --> ArefGetEnter["NVWS_ArefGetEnterOp"]

    subgraph "Producer Partition (e.g. Partition 0)"
        OpA["OpA (Producer)"] --> ArefPutEnter
        ArefPutEnter --> LocalStore["TTG_LocalStoreOp"]
        LocalStore --> ArefPutExit["NVWS_ArefPutExitOp"]
    end

    subgraph "Consumer Partition (e.g. Partition 1)"
        ArefGetEnter --> LocalLoad["TTG_LocalLoadOp"]
        LocalLoad --> ArefGetExit["NVWS_ArefGetExitOp"]
        ArefGetExit --> OpB["OpB (Consumer)"]
    end

    ArefPutExit -- "mbarrier signal" --> ArefGetEnter
```
Sources: [third_party/nvidia/include/Dialect/NVWS/IR/NVWSOps.td:45-166](), [third_party/nvidia/lib/Dialect/NVWS/Transforms/InsertAref.cpp:105-158]()

### Aref Lowering (`LowerAref`)
The `NVWSLowerAref` pass transforms high-level Aref operations into low-level hardware synchronization primitives:
1.  **Barrier Initialization:** Creates `ttng.init_barrier` for both "empty" and "full" states [test/NVWS/lower_aref.mlir:14-28]().
2.  **Wait/Arrive Logic:** `aref.put.enter` is lowered to `ttng.wait_barrier` (waiting for empty space), while `aref.put.exit` is lowered to `ttng.arrive_barrier` (notifying data is ready) [test/NVWS/lower_aref.mlir:39-43]().
3.  **Phase Management:** The pass tracks "phase" bits for hardware barriers to handle loop iterations correctly [third_party/nvidia/lib/Dialect/NVWS/Transforms/LowerAref.cpp:331-350]().

Sources: [third_party/nvidia/lib/Dialect/NVWS/Transforms/InsertAref.cpp:1-170](), [third_party/nvidia/lib/Dialect/NVWS/Transforms/LowerAref.cpp:1-180](), [test/NVWS/lower_aref.mlir:1-94]()

## Loop Partitioning

The `TritonGPUPartitionLoops` pass performs the final structural transformation, splitting a single `scf.for` loop into multiple loops wrapped in a `nvws.warp_group` structure.

### Transformation Process
1.  **Classification:** For each partition, the pass classifies loop induction variables and iteration arguments as `Used`, `Unused`, or `TensorResultFromOtherPartition` [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionLoops.cpp:35-53]().
2.  **Loop Cloning:** The pass clones the original loop for each partition using `scf::ForOp::create`, keeping only the iteration arguments necessary for that partition [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionLoops.cpp:147-165]().
3.  **Warp Group Injection:** The partitioned loops are placed inside `nvws.warp_group` regions. Each region is assigned a specific number of warps via the `num_warps` attribute [test/TritonGPU/partition-loops.mlir:20-31]().

### MLIR Structure After Partitioning
```mlir
// Before: Single loop with partition attributes
scf.for %i = %lb to %ub ... { ... } {ttg.partition = array<i32: 0, 1>}

// After: Split loops in warp groups
nvws.warp_group {
  partition0 num_warps(4) {
    scf.for %i = %lb to %ub ... {
       // Ops for Partition 0
    }
    nvws.warp_group.yield
  }
  partition1 num_warps(4) {
    scf.for %i = %lb to %ub ... {
       // Ops for Partition 1
    }
    nvws.warp_group.return
  }
}
```

Sources: [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/PartitionLoops.cpp:1-180](), [test/TritonGPU/partition-loops.mlir:1-166]()

## Automatic Warp Specialization Pipeline

The `AutomaticWarpSpecialization` pass orchestrates the entire transformation sequence. It ensures that optimizations like CSE (Common Subexpression Elimination) and SCCP (Sparse Conditional Constant Propagation) are run between partitioning steps to clean up redundant index calculations and control flow [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/AutomaticWarpSpecialization.cpp:95-114]().

**Compiler Pipeline for Warp Specialization**
```mermaid
graph LR
    NormalizeWhileLoops["createTritonGPUNormalizeWSWhileLoops"] --> PartitionScheduling["createTritonGPUPartitionScheduling"]
    PartitionScheduling --> HoistTmemStore["createNVWSHoistTmemStore"]
    HoistTmemStore --> InsertAref["createNVWSInsertAref"]
    InsertAref --> InsertTmemAref["createNVWSInsertTmemAref"]
    InsertTmemAref --> LowerAref["createNVWSLowerAref"]
    LowerAref --> PartitionLoops["createTritonGPUPartitionLoops"]
    PartitionLoops --> LowerWarpGroup["createNVWSLowerWarpGroup"]
    LowerWarpGroup --> ScheduleLoops["createTritonGPUScheduleLoops"]

    subgraph "Intermediate Optimization"
        SCCP["createSCCPPass"]
        CSE["createCSEPass"]
    end

    InsertTmemAref -- "then" --> SCCP
    SCCP --> CSE
    CSE -- "then" --> LowerAref
```
Sources: [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/AutomaticWarpSpecialization.cpp:102-115]()

## Tensor Memory (TMEM) Specialization

On NVIDIA Blackwell (MMAv5), warp specialization is heavily used to manage TMEM. Since TMEM is a limited hardware resource, `InsertTmemAref` manages the asynchronous transfer of data into and out of TMEM buffers between compute and memory warp groups [third_party/nvidia/lib/Dialect/NVWS/Transforms/InsertTmemAref.cpp:28-60]().

**TMEM Access DAG:**
The pass constructs a `TmemAccessDag` to track the lifecycle of TMEM tokens. This ensures that `tc_gen5_mma` operations in one partition correctly synchronize with `tmem_store` or `tmem_load` operations in other partitions [third_party/nvidia/lib/Dialect/NVWS/Transforms/InsertTmemAref.cpp:62-80]().

Sources: [third_party/nvidia/lib/Dialect/NVWS/Transforms/InsertTmemAref.cpp:1-180](), [test/TritonGPU/partition-scheduling.mlir:48-54]()

---

# Page: Backend Compilation and Code Generation

# Backend Compilation and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Conversion/TritonGPUToLLVM/PatternTritonGPUOpToLLVM.h](include/triton/Conversion/TritonGPUToLLVM/PatternTritonGPUOpToLLVM.h)
- [lib/Conversion/TritonGPUToLLVM/CMakeLists.txt](lib/Conversion/TritonGPUToLLVM/CMakeLists.txt)
- [lib/Conversion/TritonGPUToLLVM/CanonicalizeLLVMIR.cpp](lib/Conversion/TritonGPUToLLVM/CanonicalizeLLVMIR.cpp)
- [lib/Conversion/TritonGPUToLLVM/DotOpToLLVM/FMA.cpp](lib/Conversion/TritonGPUToLLVM/DotOpToLLVM/FMA.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TritonGPUToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TritonGPUToLLVM.cpp)

</details>



## Purpose and Scope

This page describes the backend compilation stage where optimized TritonGPU IR (TTGIR) is lowered to LLVM IR and subsequently to target-specific machine code (PTX for NVIDIA, AMDGCN for AMD). This corresponds to Stage 4 (TTGIR → LLVM) and Stage 5 (Code Generation) in the project pipeline.

The backend compilation process transforms high-level tensor operations with GPU-specific layout information into efficient LLVM IR that can be compiled to native GPU instructions. This stage is responsible for:
- Converting TTGIR operations to LLVM dialect operations.
- Generating inline PTX/AMDGCN assembly for specialized instructions.
- Mapping distributed tensor layouts to register-level code using `LinearLayout` abstractions.
- Handling memory operations (loads, stores, shared memory access).
- Lowering matrix multiplication operations to hardware MMA instructions.

For details on specific operation lowering patterns, see:
- [TritonGPU to LLVM Lowering Framework](#5.1)
- [Memory Operations Lowering](#5.2)
- [Layout Conversion Lowering](#5.3)
- [Reduction and Scan Operations Lowering](#5.4)
- [MMA and Dot Operation Lowering](#5.5)
- [NVIDIA CUDA Backend](#5.6)
- [AMD HIP Backend](#5.7)

## Backend Compilation Architecture

The backend compilation system is built on MLIR's conversion infrastructure with hardware-specific customization points. The project utilizes `ConversionPatternRewriter` and `LLVMTypeConverter` to transition from Triton dialects to LLVM.

### System Flow to Code Entity Map

The following diagram maps high-level compilation steps to the specific C++ classes and files that implement them.

```mermaid
graph TB
    subgraph "Input: Optimized TTGIR"
        A["triton::gpu::ConvertLayoutOp"]
        B["triton::LoadOp / StoreOp"]
        C["triton::DotOp"]
    end
    
    subgraph "Conversion Framework [lib/Conversion/TritonGPUToLLVM]"
        E["TritonGPUToLLVMTypeConverter"]
        F["ConvertOpToLLVMPattern"]
        G["TargetInfoBase"]
        H["TritonLLVMOpBuilder"]
    end
    
    subgraph "Lowering Patterns"
        I["LoadOpConversion"]
        J["ConvertLayoutOpConversion"]
        K["LocalAllocOpConversion"]
    end
    
    subgraph "LLVM Dialect IR"
        M["LLVM::LoadOp / LLVM::StoreOp"]
        N["LLVM::InlineAsmOp"]
        O["LLVM::LLVMFuncOp"]
    end
    
    A --> J
    B --> I
    C --> F
    
    I --> H
    J --> G
    K --> E
    
    H --> M
    H --> N
    G --> O
```
Sources: [lib/Conversion/TritonGPUToLLVM/CMakeLists.txt:1-44](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TritonGPUToLLVM.cpp:108-115]()

## Type Conversion System

The `TritonGPUToLLVMTypeConverter` transforms TritonGPU types into LLVM-compatible types. Tensor types are converted into structures containing individual register values.

```mermaid
graph LR
    subgraph "Triton Dialect Space"
        A["RankedTensorType (#blocked)"]
        B["triton::PointerType"]
        C["triton::gpu::MemDescType (#shared)"]
    end
    
    subgraph "LLVM Dialect Space"
        D["LLVM::LLVMStructType (scalars)"]
        E["LLVM::LLVMPointerType"]
        F["SharedMemoryObject (Struct)"]
    end
    
    A -->|"unpackUniqueTensorElements"| D
    B -->|"convertType"| E
    C -->|"getStructFromSharedMemoryObject"| F
```

Tensors with distributed layouts are unpacked into individual scalar values, one per register held by the thread. For a tensor where each thread holds multiple elements, the converted type is an `LLVM::LLVMStructType` containing those elements. Memory descriptors for shared memory are converted to `SharedMemoryObject` structures containing a base pointer and dimension offsets.
Sources: [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TritonGPUToLLVM.cpp:115-115]()

## Target Abstraction: TargetInfoBase

The `TargetInfoBase` interface provides hardware-specific operations, allowing lowering patterns to remain largely target-independent. Backends implement this interface (e.g., `NVIDIA::TargetInfo`) to provide architecture-specific logic.

| Feature | `TargetInfoBase` Method | Purpose |
|---------|-------------------------|---------|
| **Shared Memory** | `loadDShared()` / `storeDShared()` | Generates shared memory access (e.g., `ld.shared`) |
| **Barrier** | `barrier()` | Emits threadblock-level synchronization |
| **Matrix Core** | `supportLdMatrix()` / `supportStMatrix()` | Queries hardware support for specialized matrix instructions |
| **Warp Sync** | `warpSync()` | Emits warp-level synchronization |

Sources: [include/triton/Conversion/TritonGPUToLLVM/PatternTritonGPUOpToLLVM.h:4-6](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h:4-6]()

## Key Utility Functions and Data Structures

### TritonLLVMOpBuilder
A helper struct providing shortcuts for creating common LLVM operations like `add`, `sub`, `shl`, and `bitcast` while maintaining project-specific location and builder context.
Sources: [lib/Conversion/TritonGPUToLLVM/CMakeLists.txt:24-24]()

### Index Computation with LinearLayout
The backend uses `LinearLayout` to map logical tensor coordinates to physical register and thread locations. The utility `matrixVectorProd` performs the underlying linear transformation required for layout mapping.
Sources: [lib/Conversion/TritonGPUToLLVM/CMakeLists.txt:24-24]()

### SharedMemoryObject
`SharedMemoryObject` encapsulates shared memory accesses. It tracks the base pointer (address space 3) and dimension offsets. It is often created during `LocalAllocOp` lowering.
Sources: [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TritonGPUToLLVM.cpp:70-79]()

## Operation Lowering Overview

### Memory Operations
- **Global Memory**: `triton::LoadOp` and `triton::StoreOp` are lowered to global load/store instructions. The `LoadOpConversion` handles vectorization sizes, masking, and cache policies.
- **Shared Memory**: `triton::gpu::LocalAllocOp` allocates shared memory, while `LocalLoadOp` and `LocalStoreOp` handle data movement.
- **Cache Policies**: NVIDIA-specific lowering supports `createpolicy.fractional.L2` for fine-grained cache control.
Sources: [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h:31-34](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h:54-59]()

### Layout Conversions
- **`triton::gpu::ConvertLayoutOp`**: Transforms data between different distributed layouts. The lowering framework chooses between:
    - `transferWithinThread`: Simple register reordering.
    - `transferWithinWarp`: Using warp shuffles.
    - `transferSwizzlingLocalMem`: Using shared memory for complex exchanges.
Sources: [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/PatternTritonGPUOpToLLVM.h:26-29]()

### Compute Operations
- **Matrix Multiply**: `triton::DotOp` is lowered via `convertFMADot` for basic FMA-based multiplication [lib/Conversion/TritonGPUToLLVM/DotOpToLLVM/FMA.cpp:50-57]() or specialized MMA patterns for Tensor Cores.
- **Reductions**: `triton::ReduceOp` uses multi-stage tree-based algorithms across threads and warps.
Sources: [lib/Conversion/TritonGPUToLLVM/DotOpToLLVM/FMA.cpp:50-57](), [include/triton/Conversion/TritonGPUToLLVM/PatternTritonGPUOpToLLVM.h:67-70]()

---

# Page: TritonGPU to LLVM Lowering Framework

# TritonGPU to LLVM Lowering Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Analysis/Utility.h](include/triton/Analysis/Utility.h)
- [include/triton/Conversion/TritonGPUToLLVM/Utility.h](include/triton/Conversion/TritonGPUToLLVM/Utility.h)
- [include/triton/Conversion/TritonGPUToLLVM/WarpSpecializeUtility.h](include/triton/Conversion/TritonGPUToLLVM/WarpSpecializeUtility.h)
- [lib/Analysis/Utility.cpp](lib/Analysis/Utility.cpp)
- [lib/Conversion/TritonGPUToLLVM/AllocateWarpGroups.cpp](lib/Conversion/TritonGPUToLLVM/AllocateWarpGroups.cpp)
- [lib/Conversion/TritonGPUToLLVM/AssertOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/AssertOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/ReduceScanCommon.h](lib/Conversion/TritonGPUToLLVM/ReduceScanCommon.h)
- [lib/Conversion/TritonGPUToLLVM/Utility.cpp](lib/Conversion/TritonGPUToLLVM/Utility.cpp)
- [lib/Conversion/TritonGPUToLLVM/WarpSpecializeUtility.cpp](lib/Conversion/TritonGPUToLLVM/WarpSpecializeUtility.cpp)
- [test/Conversion/allocate_warp_groups.mlir](test/Conversion/allocate_warp_groups.mlir)
- [test/Conversion/amd/tritongpu_to_llvm_gfx1250.mlir](test/Conversion/amd/tritongpu_to_llvm_gfx1250.mlir)
- [test/Conversion/tritongpu_to_llvm.mlir](test/Conversion/tritongpu_to_llvm.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-chain-dot.mlir](test/TritonGPU/amd/accelerate-amd-matmul-chain-dot.mlir)
- [test/TritonGPU/amd/amd-conditional-barrier.mlir](test/TritonGPU/amd/amd-conditional-barrier.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops-i64-offset.mlir](test/TritonGPU/amd/amd-convert-buffer-ops-i64-offset.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops-range-analysis.mlir](test/TritonGPU/amd/amd-convert-buffer-ops-range-analysis.mlir)
- [test/TritonGPU/amd/mfma-double-rate.mlir](test/TritonGPU/amd/mfma-double-rate.mlir)
- [test/TritonGPU/amd/mfma-xf32.mlir](test/TritonGPU/amd/mfma-xf32.mlir)
- [test/TritonGPU/amd/sink-setprio-mfma.mlir](test/TritonGPU/amd/sink-setprio-mfma.mlir)
- [third_party/amd/lib/TritonAMDGPUToLLVM/BarrierOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/BarrierOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/FuncOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/FuncOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/SPMDOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/SPMDOpToLLVM.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertLayoutOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertLayoutOpToLLVM.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/MemoryOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/MemoryOpToLLVM.cpp)

</details>



## Purpose and Scope

This document describes the infrastructure for converting TritonGPU IR (TTGIR) operations to LLVM IR. This lowering framework provides the core abstractions, utility classes, and pattern-based rewriting system used across all backends (NVIDIA, AMD) to transform GPU-specific operations into LLVM IR that can be compiled to machine code.

The framework provides the `TargetInfoBase` abstraction to encapsulate hardware-specific details, allowing common lowering logic for memory operations, layout conversions, and reductions to be shared across different GPU architectures.

---

## Architecture Overview

The conversion framework is built on MLIR's pattern rewriting infrastructure and provides common abstractions that all backends share. The architecture separates backend-agnostic conversion logic from hardware-specific code generation using a target info abstraction.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Input Layer"
        TTGIR["TritonGPU IR Operations<br/>(tt.load, ttg.convert_layout, ttg.local_alloc)"]
    end
    
    subgraph "Conversion Framework Core"
        TypeConverter["LLVMTypeConverter<br/>(mlir/Conversion/LLVMCommon/TypeConverter.h)"]
        PatternSet["RewritePatternSet<br/>(mlir/IR/PatternMatch.h)"]
        TritonBuilder["TritonLLVMOpBuilder<br/>(Utility.h)"]
        Utils["Utility Functions<br/>(Utility.cpp)"]
    end
    
    subgraph "Backend Abstraction"
        TargetInfoBase["TargetInfoBase Interface<br/>(TargetInfoBase.h)"]
        NVIDIATarget["NVIDIA::TargetInfo<br/>(third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.cpp)"]
        AMDTarget["AMD::TargetInfo<br/>(third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp)"]
    end
    
    subgraph "Shared Infrastructure"
        SMO["SharedMemoryObject<br/>(Utility.h)"]
        LinearLayoutLogic["LinearLayout Utilities<br/>(LinearLayout.cpp)"]
    end
    
    subgraph "Pattern Categories"
        MemoryPatterns["Memory Patterns<br/>(LoadStoreOpToLLVM.cpp)"]
        ConversionPatterns["Layout Patterns<br/>(ConvertLayoutOpToLLVM.cpp)"]
        ReduceScanPatterns["Reduce/Scan Patterns<br/>(ReduceOpToLLVM.cpp)"]
        FuncPatterns["Function Patterns<br/>(FuncOpToLLVM.cpp)"]
    end
    
    subgraph "Output Layer"
        LLVMIR["LLVM IR<br/>(llvm.load, llvm.inline_asm, nvvm.*, rocdl.*)"]
    end
    
    TTGIR --> TypeConverter
    TTGIR --> PatternSet
    
    PatternSet --> MemoryPatterns
    PatternSet --> ConversionPatterns
    PatternSet --> ReduceScanPatterns
    PatternSet --> FuncPatterns
    
    MemoryPatterns --> TargetInfoBase
    ConversionPatterns --> TargetInfoBase
    ReduceScanPatterns --> TargetInfoBase
    FuncPatterns --> TargetInfoBase
    
    TargetInfoBase --> NVIDIATarget
    TargetInfoBase --> AMDTarget
    
    Utils --> TritonBuilder
    Utils --> SMO
    
    NVIDIATarget --> LLVMIR
    AMDTarget --> LLVMIR
```

**Sources:**
- [lib/Conversion/TritonGPUToLLVM/Utility.cpp:1-20]()
- [include/triton/Conversion/TritonGPUToLLVM/Utility.h:1-25]()
- [include/triton/Conversion/TritonGPUToLLVM/TargetInfoBase.h:1-20]()
- [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:1-18]()
- [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:1-22]()
- [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp:1-6]()

---

## Core Components

### TargetInfoBase Abstraction

`TargetInfoBase` is the primary interface for hardware-specific queries and code emission. It abstracts differences in shared memory banking, warp synchronization, and specialized instructions like `ldmatrix` or `ds_read_tr`.

| Feature | NVIDIA Implementation | AMD Implementation |
|---------|-----------------------|-------------------|
| **Warp Sync** | `NVVM::SyncWarpOp` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.cpp:180-183]() | `llvm.amdgcn.wave.barrier` (implied by `barrier`) [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp:49]() |
| **Shared Memory Banks** | `getSharedMemoryBanks()` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.h:46]() | `getSharedMemoryBanks()` (32 or 64) [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp:136-144]() |
| **Shuffle** | `NVVM::VoteSyncOp` / `NVVM::ShflOp` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.cpp:142-148]() | `ROCDL::DPPUpdateOp` / `DsBpermuteOp` [third_party/amd/lib/TritonAMDGPUToLLVM/Utility.cpp:30-128]() |
| **Cluster ID** | `triton::nvgpu::ClusterCTAIdOp` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.cpp:134-140]() | `ROCDL::ClusterWorkgroupIdXOp` [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp:154-161]() |
| **Global Timer** | `llvm.nvvm.read.ptx.sreg.globaltimer` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.cpp:150-154]() | `llvm.amdgcn.s.sendmsg.rtn.i64` [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp:171-187]() |

**Sources:**
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.cpp:130-183]()
- [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp:122-190]()
- [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.h:10-160]()

### TritonLLVMOpBuilder

`TritonLLVMOpBuilder` is a helper class defined in `Utility.h` that provides a fluent API for emitting LLVM operations. It wraps a standard `OpBuilder` and provides shortcuts for common arithmetic, logical, and memory operations to reduce boilerplate in lowering patterns.

```cpp
// Example of TritonLLVMOpBuilder usage in matrixVectorProd
auto b = TritonLLVMOpBuilder(loc, rewriter);
auto masked = b.and_(x, b.i32_val(mask));
auto shifted = i >= 0 ? Value(b.lshr(masked, b.i32_val(i)))
                      : Value(b.shl(masked, b.i32_val(-i)));
```

**Sources:**
- [include/triton/Conversion/TritonGPUToLLVM/Utility.h:52-155]()
- [lib/Conversion/TritonGPUToLLVM/Utility.cpp:190-198]()

### LinearLayout Application

A key part of the lowering is applying `LinearLayout` to map logical coordinates (register, lane, warp, block) to physical memory offsets or register indices. The framework uses `matrixVectorProd` to efficiently compute these mappings in the generated LLVM IR using bitwise operations.

```mermaid
graph LR
    subgraph "Code Entities"
        LL["LinearLayout"]
        MVP["matrixVectorProd"]
        TLB["TritonLLVMOpBuilder"]
    end
    
    subgraph "Logic Flow"
        In["Input Vector (SSA Value)"]
        Bases["Get Bases from LinearLayout"]
        Diag["Iterate Diagonals in Matrix"]
        Term["Generate (x & mask) << shift"]
        Out["Result Offset (SSA Value)"]
    end
    
    LL --> Bases
    Bases --> MVP
    MVP --> TLB
    TLB --> Diag
    Diag --> Term
    In --> Term
    Term --> Out
```

**Sources:**
- [lib/Conversion/TritonGPUToLLVM/Utility.cpp:111-200]()
- [include/triton/Conversion/TritonGPUToLLVM/Utility.h:503-511]()

---

## Common Lowering Patterns

### Function Lowering (`triton.func`)

The `FuncOpConversion` pattern handles the lowering of `triton.func` operations to `LLVM.LLVMFuncOp`. This involves:
*   **Argument Handling:** Additional arguments for shared memory, global scratch memory, and profile scratch memory are added to the function signature [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp:12-25]().
*   **Kernel Attributes:** For kernel functions, attributes like `nvvm.kernel`, `nvvm.reqntid`, and `nvvm.clustermdim` are attached to the `LLVM.LLVMFuncOp` [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp:70-104]().
*   **TMA Descriptor Arguments:** For NVIDIA, `tt.nv_tma_desc` attributes on arguments are converted to `llvm.byval` and `nvvm.grid_constant` attributes for TMA descriptors [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp:33-62]().
*   **Inlining Control:** Non-kernel functions are marked with `noinline` to prevent LLVM from inlining them [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp:131-133]().

**Sources:**
- [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp:26-149]()
- [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp:12-25]()
- [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp:70-104]()
- [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp:33-62]()
- [lib/Conversion/TritonGPUToLLVM/FuncOpToLLVM.cpp:131-133]()

### Layout Conversion (ConvertLayoutOp)

`ConvertLayoutOpConversion` handles the movement of data between different layouts. It categorizes conversions based on the dimension names in the `LinearLayout`:
1.  **Transfer Within Thread (`kRegister`):** Simply reorders the elements of the source values [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:79-82]().
2.  **Transfer Within Warp (`kLane`):** Uses warp shuffles (via `TargetInfo::shuffleXor`) if profitable, otherwise falls back to shared memory [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:69-78]().
3.  **Transfer Within CTA (`kBlock` or `kWarp`):** Moves values through shared memory using swizzling to avoid bank conflicts [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:63-68](). The `transferSwizzlingLocalMemImpl` function handles the recursive transformation, including pointer type and sub-byte element handling, and determines optimal swizzling using `optimalSwizzlingLdSt` [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:94-143]().

**Sources:**
- [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:44-91]()
- [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:93-116]()
- [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:118-166]()
- [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:94-143]()

### Memory Operation Lowering

Memory operations are lowered by calculating the hardware-specific vector sizes and cache policies.

*   **Vectorization:** The framework determines the maximum possible vector size based on pointer contiguity and hardware limits (e.g., 128-bit or 256-bit on Blackwell) [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:91-106]().
*   **Cache Policies:** NVIDIA uses `createpolicy.fractional.L2` for eviction hints [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:46-79](). AMD uses `LLVM::FenceOp` and specific cache modifier flags for buffer operations [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:49-71]().
*   **Shared Memory:** `getSrcDstTiles` provides the tiles for `ld.shared`, `st.shared`, `ldmatrix`, and `stmatrix` based on the target capabilities [lib/Conversion/TritonGPUToLLVM/Utility.cpp:43-81]().
*   **Local Allocations:** `LocalAllocOpConversion` handles shared memory allocations, potentially storing initial tensor values into the allocated memory [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:115-153](). `GlobalScratchAllocOpConversion` handles global scratch memory allocations [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:77-110]().
*   **Local Gather/Scatter:** `lowerLocalScGt` handles gather/scatter operations to local memory by computing block-local offsets and materializing shared memory addresses [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:20-52]().

```mermaid
graph TB
    subgraph "Memory Lowering Pipeline"
        Op["triton.load / triton.store"]
        Vec["getVectorSize()"]
        CP["createCachePolicy()"]
        Emit["TargetInfo::llLoad() / llStore()"]
    end
    
    subgraph "Implementation Classes"
        LoadOp["LoadOpConversion"]
        StoreOp["StoreOpConversion"]
        Target["TargetInfo"]
        Axis["ModuleAxisInfoAnalysis"]
        LocalAlloc["LocalAllocOpConversion"]
        GlobalScratchAlloc["GlobalScratchAllocOpConversion"]
    end
    
    Op --> LoadOp
    Op --> StoreOp
    LoadOp --> Vec
    StoreOp --> Vec
    Vec --> Axis
    LoadOp --> CP
    LoadOp --> Emit
    Emit --> Target
    LocalAlloc --> Emit
    GlobalScratchAlloc --> Emit
```

**Sources:**
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:82-130]()
- [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:73-172]()
- [lib/Conversion/TritonGPUToLLVM/Utility.cpp:43-81]()
- [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:115-153]()
- [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:77-110]()
- [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:20-52]()

### Reduction Operations (`triton.reduce`)

The `ReduceOpConversion` pattern handles the multi-stage lowering of `triton.reduce` operations:
1.  **Within-Thread Reduction:** Values are first reduced within each thread [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:49-50]().
2.  **Within-Warp Reduction:** Values are then reduced across threads within a warp [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:52-53]().
3.  **Cross-Warp/CTA Reduction:** If further reduction is needed, values are moved to shared memory, synchronized (using `barrier` or `clusterBarrier`), and then reduced across warps or CTAs [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:57-85](). The `treeReduce` helper function is used to combine values with a specified arity, which can encourage better LLVM codegen (e.g., `v_maximum3_f32` on AMD) [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:113-136]().

**Sources:**
- [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:24-104]()
- [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:49-50]()
- [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:52-53]()
- [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:57-85]()
- [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:113-136]()
- [include/triton/Analysis/Utility.h:44-45]()

---

## Utility Functions

### External Function Management
The `appendOrGetExternFuncOp` utility ensures that external device functions (like `vprintf`, `__assertfail`, or math library calls) are declared only once at the module level before being called [lib/Conversion/TritonGPUToLLVM/Utility.cpp:88-109]().

### Masking and Fallbacks
For predicated loads, the framework handles constant fallbacks by emitting inline assembly that initializes registers before the conditional load (e.g., `mov.u32 $0, 0x0; @$2 ld.global.b32 { $0 }, [ $1 + 0 ];`) [test/Conversion/tritongpu_to_llvm.mlir:34-45]().

**Sources:**
- [lib/Conversion/TritonGPUToLLVM/Utility.cpp:88-109]()
- [test/Conversion/tritongpu_to_llvm.mlir:17-60]()
- [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp:32-84]()

---

# Page: Memory Operations Lowering

# Memory Operations Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Analysis/Utility.h](include/triton/Analysis/Utility.h)
- [include/triton/Conversion/TritonGPUToLLVM/TargetInfoBase.h](include/triton/Conversion/TritonGPUToLLVM/TargetInfoBase.h)
- [include/triton/Conversion/TritonGPUToLLVM/Utility.h](include/triton/Conversion/TritonGPUToLLVM/Utility.h)
- [lib/Analysis/Utility.cpp](lib/Analysis/Utility.cpp)
- [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/Utility.cpp](lib/Conversion/TritonGPUToLLVM/Utility.cpp)
- [test/Conversion/amd/tritongpu_to_llvm.mlir](test/Conversion/amd/tritongpu_to_llvm.mlir)
- [test/Conversion/tritongpu_to_llvm.mlir](test/Conversion/tritongpu_to_llvm.mlir)
- [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.h](third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.h)
- [third_party/amd/lib/TritonAMDGPUToLLVM/Utility.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/Utility.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/Utility.h](third_party/amd/lib/TritonAMDGPUToLLVM/Utility.h)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertLayoutOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertLayoutOpToLLVM.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/MemoryOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/MemoryOpToLLVM.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.h](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.h)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/Utility.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/Utility.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/Utility.h](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/Utility.h)

</details>



## Purpose and Scope

This page describes how memory operations (load, store, atomic, and asynchronous copy operations) are lowered from Triton IR to LLVM IR during backend compilation. The lowering process transforms high-level tensor memory operations into target-specific load/store instructions with appropriate vectorization, predication, and cache control.

For information about layout conversion operations that move data through shared memory, see [Layout Conversion Lowering](#5.3). For general lowering infrastructure, see [TritonGPU to LLVM Lowering Framework](#5.1).

---

## Memory Operation Categories

Triton supports several categories of memory operations that are lowered differently:

```mermaid
graph TB
    subgraph "Triton IR Memory Operations"
        A["tt.load"]
        B["tt.store"]
        C["tt.atomic_rmw"]
        D["tt.atomic_cas"]
        E["ttg.async_copy_global_to_local"]
        F["ttg.local_alloc"]
        G["ttg.local_load"]
    end
    
    subgraph "Lowering Patterns"
        H["LoadOpConversion"]
        I["StoreOpConversion"]
        J["AtomicRMWOpConversion"]
        K["AtomicCASOpConversion"]
        L["AsyncCopyOpConversion"]
        M["LocalAllocOpConversion"]
        N["LocalLoadOpConversion"]
    end
    
    subgraph "LLVM IR"
        O["llvm.load / inline_asm<ld.global>"]
        P["llvm.store / inline_asm<st.global>"]
        Q["llvm.atomicrmw + fences"]
        R["llvm.cmpxchg + fences"]
        S["inline_asm<cp.async> / amdgcn.raw.buffer.load"]
        T["Shared Memory Base + GEP"]
        U["Shared Memory Base + GEP"]
    end
    
    A --> H
    B --> I
    C --> J
    D --> K
    E --> L
    F --> M
    G --> N
    
    H --> O
    I --> P
    J --> Q
    K --> R
    L --> S
    M --> T
    N --> U
```

**Sources:** [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:109-115](), [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:168-172](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:132-140]()

---

## Load Operation Lowering

### Basic Load Lowering Process

The `tt.load` operation is lowered by unpacking tensor pointers and values into scalars, determining vectorization based on memory contiguity, and generating predicated LLVM loads. In the NVIDIA backend, this is often implemented via `PTXBuilder` to emit specific `ld.global` instructions with cache modifiers.

```mermaid
graph LR
    A["tt.load<br/>tensor<256x!tt.ptr<f32>>"] --> B["unpackUniqueTensorElements<br/>into scalars"]
    B --> C["getVectorSize<br/>based on contiguity"]
    C --> D["Group into vectorized<br/>loads (e.g., v4)"]
    D --> E["PTXBuilder::launch<br/>with predicates"]
    E --> F["packUniqueTensorElements<br/>into LLVM struct"]
```

The lowering implementation uses `unpackUniqueTensorElements` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:183-184]() to retrieve individual pointers and `packUniqueTensorElements` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:208-209]() to assemble the final result.

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:142-210](), [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:434-477]()

### Vectorization Strategy

The vector size for loads is determined by analyzing memory access patterns, primarily looking at the contiguity of the layout and the alignment of pointers and masks. The `LoadStoreConversionBase` class provides helpers to compute these values.

| Factor | Calculation | Code Reference |
|--------|-------------|----------------|
| **Contiguity** | Consecutive elements accessed by adjacent threads | `axisAnalysisPass.getContiguity(ptr)` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:87-89]() |
| **Vector Size** | Min of hardware limit and contiguity | `getVectorSize(ptr)` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:91-106]() |
| **Max Vector** | Hardware limit (128 bits or 256 bits on sm_100+) | `maxVecBits = 256` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:100-103]() |

Example from test showing different vector sizes:

```mlir
// Vector size 1 (basic load)
#blocked0 = #ttg.blocked<{sizePerThread = [1], threadsPerWarp = [32], warpsPerCTA = [4], order = [0]}>
// CHECK: ld.global.b32

// Vector size 2 (vectorized load)
#blocked1 = #ttg.blocked<{sizePerThread = [2], threadsPerWarp = [32], warpsPerCTA = [4], order = [0]}>
// CHECK: ld.global.b32 (emitted twice)
```

**Sources:** [test/Conversion/tritongpu_to_llvm.mlir:15-24](), [test/Conversion/tritongpu_to_llvm.mlir:65-76](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:91-106]()

### Masked Loads with Constant Fallbacks

When a load has a mask and "other" value (for out-of-bounds elements), the compiler generates predicated code. If the "other" value is a constant, the compiler can optimize the initialization of the destination register.

```mermaid
graph TD
    A["tt.load ptr, mask, zero"] --> B["mov.u32 $0, 0x0"]
    B --> C["@$2 ld.global.b32 { $0 }, [ $1 + 0 ]"]
```

For scalar masked loads with constant zero fallbacks, the code uses `mov.u32 $0, 0x0` followed by a predicated load [test/Conversion/tritongpu_to_llvm.mlir:34-36]().

**Sources:** [test/Conversion/tritongpu_to_llvm.mlir:26-51](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:187-195]()

### Cache Modifiers and Eviction Policies

Triton supports L1/L2 cache control through eviction policies. The `createCachePolicy` function generates PTX `createpolicy` instructions for hardware with compute capability 80 or higher.

```mermaid
graph LR
    A["triton::EvictionPolicy"] --> B["EVICT_FIRST"]
    A --> C["EVICT_LAST"]
    
    B --> E["PTX: createpolicy.fractional.L2::evict_first.b64"]
    C --> F["PTX: createpolicy.fractional.L2::evict_last.b64"]
```

The cache policy is typically implemented via inline assembly on NVIDIA targets:
- `createpolicy.fractional.L2::evict_last.b64` creation [test/Conversion/tritongpu_to_llvm.mlir:141]().
- Use of policy in store: `@$3 st.global.L1::evict_last.L2::cache_hint.b32 [ $1 + 0 ], { $0 }, $2` [test/Conversion/tritongpu_to_llvm.mlir:142]().

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:46-79](), [test/Conversion/tritongpu_to_llvm.mlir:138-146]()

---

## Store Operation Lowering

Store operations follow a similar pattern to loads but write data from registers to memory. The `StoreOpConversion` (implied by `LoadStoreConversionBase` usage) handles the translation.

```mermaid
graph LR
    A["tt.store<br/>ptr, value, mask"] --> B["Unpack elements"]
    B --> C["getVectorSize"]
    C --> D["PTX st.global with cache hint"]
```

### Vectorized Store Example

Stores are vectorized based on the contiguity of the pointer tensor and the layout encoding.

```mlir
// Store with cache attributes
tt.store %ptr, %val, %mask evictionPolicy = evict_last cacheModifier = ca
// CHECK: st.global.L1::evict_last.L2::cache_hint.b32
```

**Sources:** [test/Conversion/tritongpu_to_llvm.mlir:138-146](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:82-130]()

---

## Shared Memory Operations

### Local Allocation and Loading

Shared memory is managed via `ttg.local_alloc` and `ttg.local_load`. 

```mermaid
graph TB
    A["ttg.local_alloc"] --> B["getSharedMemoryBases()"]
    B --> C["SharedMemoryObject"]
    C --> D["ttg.local_load"]
    D --> E["materializeLocalAddrs()"]
```

The `LocalAllocOpConversion` handles the allocation by retrieving shared memory bases [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:125-126]() and constructing a `SharedMemoryObject` [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:131-132](). If an initial source tensor is provided, it performs a `lowerLocalStore` to initialize the memory [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:140-144]().

**Sources:** [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:109-153](), [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:168-182]()

### Local Gather and Scatter

Gather and scatter operations on shared memory are lowered using `lowerLocalScGt` [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:20-26](). This involves computing block-local offsets and materializing local addresses using the `TargetInfoBase` to emit target-specific shared memory instructions [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:29-32]().

**Sources:** [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:20-49](), [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:29-32]()

---

## Complex Memory Patterns

### Histogram Lowering

Histogram operations are lowered by initializing shared memory to zero, performing atomic adds into shared memory bins, and then loading the results back into registers.

```mermaid
graph TD
    A["tt.histogram"] --> B["Initialize Shared Memory to 0"]
    B --> C["b.barrier(Local)"]
    C --> D["Loop over srcValues: atomicAddOne(sharedMemPtr)"]
    D --> E["b.barrier(Local)"]
    E --> F["Load histogram from shared memory to registers"]
```

The `computeHistogram` function implements this multi-stage process [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:17-21](), using `LLVM::AtomicRMWOp` for the updates [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:10-15]().

**Sources:** [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:10-65](), [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:80-142]()

### Layout Conversion through Shared Memory

When converting between layouts that cannot be handled via registers or shuffles (e.g., across warps or CTAs), Triton uses shared memory as a buffer.

| Function | Role | Source |
|----------|------|--------|
| `transferSwizzlingLocalMem` | Moves data through shmem with optimal swizzling | [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:66-67]() |
| `optimalSwizzlingLdSt` | Calculates swizzling parameters to avoid bank conflicts | [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:165-166]() |
| `getSrcDstTiles` | Retrieves target-specific tiling for ld/st matrix instructions | [lib/Conversion/TritonGPUToLLVM/Utility.cpp:43-81]() |

**Sources:** [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:63-68](), [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:159-166](), [lib/Conversion/TritonGPUToLLVM/Utility.cpp:43-81]()

---

## Atomic Operations and Memory Fences

Triton's `tt.atomic_rmw` and `tt.atomic_cas` operations are lowered to LLVM's `llvm.atomicrmw` and `llvm.cmpxchg` instructions, respectively. These operations include memory ordering and synchronization scope attributes.

### Memory Ordering and Scope

The `MemSemantic` and `MemSyncScope` attributes on atomic operations dictate the memory ordering and synchronization scope.

```mermaid
graph TD
    A[tt.atomic_rmw op] --> B{MemSemantic?}
    B -- RELAXED --> C[No fences]
    B -- ACQUIRE --> D[Acquire fence after atomic]
    B -- RELEASE --> E[Release fence before atomic]
    B -- ACQUIRE_RELEASE --> F[Release fence before, Acquire fence after]

    F --> G{MemSyncScope?}
    G -- CTA --> H[syncscope("workgroup")]
    G -- GPU --> I[syncscope("agent")]
    G -- SYSTEM --> J[syncscope("system")]
```

The `emitFence` function in the AMD backend is responsible for generating `llvm.fence` operations with the correct `syncscope` and `atomic_ordering` attributes based on the `MemSemantic` and `MemSyncScope` [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:73-166](). For NVIDIA, `TargetInfo::getAtomicSyncScope` maps the scope to PTX-specific strings like "block" or "device" [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.cpp:156-166]().

**Sources:** [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:49-71](), [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:73-166](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TargetInfo.cpp:156-166]()

### AMD-Specific Atomic Lowering

For AMD GPUs, `llvm.atomicrmw` operations are used. Floating-point atomic operations like `fmax` and `fmin` are directly supported [test/Conversion/amd/tritongpu_to_llvm.mlir:86-112](). The `emitFence` function ensures proper memory ordering by inserting `llvm.fence` operations around the atomic RMW instructions [test/Conversion/amd/tritongpu_to_llvm.mlir:69-71]().

**Sources:** [test/Conversion/amd/tritongpu_to_llvm.mlir:61-77](), [test/Conversion/amd/tritongpu_to_llvm.mlir:80-114](), [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:73-166]()

---

## Global Scratch Memory

Triton manages global scratch memory for various purposes, including profiling and cross-CTA synchronization. The `GlobalScratchAllocOpConversion` handles the lowering of `ttg.global_scratch_alloc`.

```mermaid
graph LR
    A["ttg.global_scratch_alloc"] --> B{"Third Party Allocation?"}
    B -->|Yes| C["getProfileScratchPtr"]
    B -->|No| D["getGlobalScratchPtr"]
    C --> E["LLVM Pointer Result"]
    D --> E
```

The offset is retrieved from the `ttg.global_scratch_memory_offset` attribute [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:88-91]().

**Sources:** [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:73-107](), [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:97-102]()

---

# Page: Layout Conversion Lowering

# Layout Conversion Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVMBase.h](include/triton/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVMBase.h)
- [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/ScanOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ScanOpToLLVM.cpp)
- [python/test/unit/language/test_conversions.py](python/test/unit/language/test_conversions.py)
- [test/Conversion/amd/convert_layout.mlir](test/Conversion/amd/convert_layout.mlir)
- [test/Conversion/amd/dedup-by-constancy.mlir](test/Conversion/amd/dedup-by-constancy.mlir)
- [test/Conversion/amd/fp_to_fp.mlir](test/Conversion/amd/fp_to_fp.mlir)
- [test/Conversion/amd/mfma-shortcut.mlir](test/Conversion/amd/mfma-shortcut.mlir)
- [test/Conversion/scan_to_llvm.mlir](test/Conversion/scan_to_llvm.mlir)
- [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertFpCastOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/ConvertFpCastOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertLayoutOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/ConvertLayoutOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/ElementwiseOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/ElementwiseOpToLLVM.cpp)
- [third_party/amd/python/test/test_convert_op_permlane_swap.py](third_party/amd/python/test/test_convert_op_permlane_swap.py)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ElementwiseOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ElementwiseOpToLLVM.cpp)

</details>



This page documents how `ttg.convert_layout` operations are lowered to LLVM IR. Layout conversion is the process of transforming tensor data from one distributed memory layout to another, which may involve register reordering, warp shuffles, or shared memory transfers depending on the layouts involved.

For information about layout encodings and the LinearLayout system, see [Layout Encoding Attributes (3.3)]() and [LinearLayout System (3.4)](). For the high-level optimization pass that removes unnecessary conversions, see [Layout Propagation and Conversion Removal (4.1)]().

## Overview

The `ConvertLayoutOpConversion` pattern in [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:26-91]() determines the appropriate lowering strategy by analyzing the minimal conversion layout between source and destination types. The conversion is categorized based on which hardware dimensions (block, warp, lane, register) are involved.

### Conversion Decision Flow
The compiler evaluates the `LinearLayout` dimensions to choose the most efficient hardware mechanism.

```mermaid
graph TD
    Input["ttg.convert_layout op"]
    Analyze["minimalCvtLayout<br/>from srcTy to dstTy"]
    
    CheckBlock{"Contains<br/>block or warp dim?"}
    CheckLane{"Contains<br/>lane dim?"}
    CheckLaneShuffle{"cvtNeedsWarpShuffle?"}
    CheckReg{"Contains<br/>register dim?"}
    
    CaseBlock["transferSwizzlingLocalMem<br/>(Shared Memory)"]
    CaseLane["transferWithinWarp<br/>(Warp Shuffles)"]
    CaseReg["transferWithinThread<br/>(Register Reordering)"]
    CaseNoop["Equivalent Layouts<br/>(Replace with src)"]
    
    Input --> Analyze
    Analyze --> CheckBlock
    CheckBlock -->|Yes| CaseBlock
    CheckBlock -->|No| CheckLane
    CheckLane -->|Yes| CheckLaneShuffle
    CheckLane -->|No| CheckReg
    CheckLaneShuffle -->|Yes| CaseLane
    CheckLaneShuffle -->|No| CaseBlock
    CheckReg -->|Yes| CaseReg
    CheckReg -->|No| CaseNoop
```

**Sources:** [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:49-90]()

## Within-Thread Conversion (Register Reordering)

When data movement only involves reordering values within the same thread's registers (the conversion layout contains only the `register` dimension), the lowering is performed by `transferWithinThread` [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:93-116]().

### Implementation
The function unpacks the input LLVM elements, applies the register-to-register mapping defined by the `LinearLayout`, and repacks them into the destination structure.

```mermaid
graph LR
    Input["Input registers<br/>adaptor.getSrc()"]
    Unpack["unpackUniqueTensorElements"]
    Map["conversion.apply<br/>({register, i})"]
    Repack["packUniqueTensorElements"]
    Output["Output registers"]
    
    Input --> Unpack
    Unpack --> Map
    Map --> Repack
    Repack --> Output
```

This is the cheapest form of layout conversion, involving no data movement between threads or memory accesses.

**Sources:** [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:93-116]()

## Within-Warp Conversion (Warp Shuffles)

When data must be moved between lanes within the same warp (the conversion contains the `lane` dimension), the compiler attempts to use warp shuffle instructions.

### AMD Permlane Swap Optimization
On AMD hardware (specifically GFX1250/CDNA4), certain intra-warp conversions can be optimized using `v_permlane_swap` instructions instead of general shuffles. This is implemented in `ConvertLayoutOpPermlaneSwap` [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertLayoutOpToLLVM.cpp:13-220]().

| Instruction | Logic | File Reference |
| :--- | :--- | :--- |
| `llvm.amdgcn.permlane32.swap` | Swap lanes at distance 32 | [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertLayoutOpToLLVM.cpp:98]() |
| `llvm.amdgcn.permlane16.swap` | Swap lanes at distance 16 | [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertLayoutOpToLLVM.cpp:99]() |

The optimization handles patterns where a register index bit is transposed with lane index bits $l_4$ or $l_5$ [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertLayoutOpToLLVM.cpp:57-77]().

**Sources:** [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertLayoutOpToLLVM.cpp:13-220](), [third_party/amd/python/test/test_convert_op_permlane_swap.py:125-129]()

## Within-Block Conversion (Shared Memory)

When data must be moved between warps within the same CTA (the conversion contains the `warp` dimension), shared memory is used via `transferSwizzlingLocalMem` [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:118-227]().

### Swizzling and Vectorization
The lowering uses `optimalSwizzlingLdSt` to determine the best shared memory layout and access pattern to avoid bank conflicts.

```mermaid
graph TD
    subgraph "Lowering Entities"
        Cvt["invertAndComposeBlockLocal"]
        Vec["getVecBitwidthLdSt"]
        Tiles["getSharedLdStTiles"]
        SmemObj["SharedMemoryObject"]
    end
    
    subgraph "Conversion Logic"
        Store["lowerLocalStore<br/>(Store to SMEM)"]
        Barrier["targetInfo.barrier"]
        Load["lowerLocalLoad<br/>(Load from SMEM)"]
    end
    
    Vec --> Tiles
    Tiles --> Store
    SmemObj --> Store
    Store --> Barrier
    Barrier --> Load
```

**Key features:**
- **Shared Memory Tiles**: `getSrcDstTiles` [lib/Conversion/TritonGPUToLLVM/Utility.cpp:43-81]() defines valid hardware tiles for `ld.shared`, `st.shared`, and matrix instructions like `ldmatrix`.
- **Vectorization**: `getVectorSize` [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:91-106]() determines the maximum vector width based on pointer contiguity and hardware limits (e.g., 256-bit for Blackwell).
- **Recursive Handling**: `transferSwizzlingLocalMemImpl` [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:118-227]() handles pointer types and sub-byte types by casting them to larger integers (e.g., `i64` for pointers, `i8` for `i1`) before performing the memory transfer.

**Sources:** [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:118-227](), [lib/Conversion/TritonGPUToLLVM/Utility.cpp:43-81](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp:91-106]()

## Memory Operation Lowering

Local memory operations (`ttg.local_load`, `ttg.local_store`) are lowered using `lowerLocalLdSt` [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:17-71]().

### Implementation Details
1.  **Offset Calculation**: `computeBlockLocalOffsets` delinearizes indices based on the register layout and re-linearizes them according to the shared memory layout [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:29-30]().
2.  **Address Materialization**: `materializeLocalAddrs` [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:31-32]() converts offsets into hardware-specific pointers, potentially involving `ctaId` for cross-CTA transfers.
3.  **Hardware Primitives**: The `TargetInfoBase` provides `loadDShared` and `storeDShared` to emit the final backend-specific instructions (e.g., PTX or AMDGCN) [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:40-44]().

**Sources:** [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp:17-71](), [lib/Conversion/TritonGPUToLLVM/Utility.cpp:111-200]()

## Elementwise Operations Lowering

Elementwise operations (`arith.*`, `tt.fp_to_fp`, `tt.int_to_fp`, etc.) are lowered using `ElementwiseOpConversionBase` [include/triton/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVMBase.h:42-151](). This base class unpacks tensor elements, applies the scalar operation, and repacks the results.

### Deduplication
The `maybeDeduplicate` method [include/triton/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVMBase.h:58-109]() attempts to eliminate redundant computations for constant values based on `ModuleAxisInfoAnalysis`. If an operand is constant across certain dimensions, its corresponding result values can be deduplicated.

### AMD-Specific Elementwise Conversions
The AMD backend provides specialized patterns for `arith` operations and floating-point conversions.

#### Packed Arithmetic Operations
`PackedArithOpConversion` [third_party/amd/lib/TritonAMDGPUToLLVM/ElementwiseOpToLLVM.cpp:40-63]() overrides the default elementwise patterns to pack adjacent operations into vector LLVM operations, especially for `f32` and `bf16` types. For example, `FMulOpConversion` [third_party/amd/lib/TritonAMDGPUToLLVM/ElementwiseOpToLLVM.cpp:79-96]() and `FAddOpConversion` [third_party/amd/lib/TritonAMDGPUToLLVM/ElementwiseOpToLLVM.cpp:98-115]() handle `bf16` inputs by converting them to `f32`, performing the operation, and converting back to `bf16`.

#### Floating-Point Type Conversions (`tt.fp_to_fp`)
The `ConvertFpCastOpToLLVM.cpp` file [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertFpCastOpToLLVM.cpp:1-14]() handles `triton::FpToFpOp` for the AMD backend, providing:
-   **Software fallback paths**: For `FP32/FP16/BF16/FP8` variants.
-   **Hardware-accelerated packed conversions**: Selected by ISA family (CDNA3, CDNA4, GFX1250+).
-   **Rounding mode awareness**: Supports `RTNE` (round to nearest even) and `RTZ` (round towards zero).
-   **Special value handling**: Saturation, NaN/Inf, and subnormal semantics.

For example, `convertFp32ToBf16` [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertFpCastOpToLLVM.cpp:65-94]() implements `f32` to `bf16` conversion with `RTZ` or `RTNE` rounding, including a faster implementation from CK. `convertFp32ToF16rtne` [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertFpCastOpToLLVM.cpp:97-119]() leverages packed `v_cvt_pk_[b]f16_f32` instructions on CDNA4 or higher architectures.

**Sources:**
- [include/triton/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVMBase.h:42-151]()
- [include/triton/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVMBase.h:58-109]()
- [third_party/amd/lib/TritonAMDGPUToLLVM/ElementwiseOpToLLVM.cpp:40-63]()
- [third_party/amd/lib/TritonAMDGPUToLLVM/ElementwiseOpToLLVM.cpp:79-96]()
- [third_party/amd/lib/TritonAMDGPUToLLVM/ElementwiseOpToLLVM.cpp:98-115]()
- [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertFpCastOpToLLVM.cpp:1-14]()
- [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertFpCastOpToLLVM.cpp:65-94]()
- [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertFpCastOpToLLVM.cpp:97-119]()
- [test/Conversion/amd/fp_to_fp.mlir:31-37]()
- [test/Conversion/amd/fp_to_fp.mlir:46-59]()
- [test/Conversion/amd/fp_to_fp.mlir:96-118]()
- [python/test/unit/language/test_conversions.py:27-35]()
- [python/test/unit/language/test_conversions.py:91-143]()

## View Operations Lowering

View operations (`tt.view`) are typically handled by layout propagation and conversion removal passes. If a `tt.view` remains, it implies a layout change that needs to be lowered. This is generally treated as a `ttg.convert_layout` operation, and its lowering follows the same logic described above (register reordering, warp shuffles, or shared memory).

**Sources:** [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp:26-91]()

## Histogram Operations Lowering

`triton::HistogramOp` is lowered by `HistogramOpConversion` [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:68-146](). This involves:
1.  **Shared Memory Initialization**: The histogram bins in shared memory are initialized to zero. The number of elements per thread for initialization is calculated based on `numBins`, `numThreadPerWarp`, and `numWarps` [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:25-35]().
2.  **Atomic Adds**: Input values are used as indices to perform atomic increments on the corresponding bins in shared memory. A mask can be applied to conditionally update bins [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:38-53]().
3.  **Synchronization**: A barrier (`b.barrier(triton::gpu::AddrSpace::Local)`) is inserted after initialization and after atomic updates to ensure data consistency across threads [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:36](), [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:55]().
4.  **Result Loading**: The final histogram values are loaded from shared memory into registers according to the destination layout [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:56-63]().
5.  **Replication Factor**: The results are divided by a `replicationFactor` to account for potential overcounting due to data duplication across threads or warps [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:123-137]().

**Sources:**
- [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:68-146]()
- [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:25-35]()
- [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:38-53]()
- [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:36]()
- [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:55]()
- [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:56-63]()
- [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:123-137]()

## Gather Operations Lowering

`triton::GatherOp` is lowered by `GatherOpConversion` [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:10-49](). The lowering strategy depends on whether the gather is "warp-local" or requires shared memory.

### Warp-Local Gather
If `helper.isWarpLocal()` is true, `emitWarpLocalGather` [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:28-29]() is used. This implies that all necessary data for a gather operation is available within the current warp, allowing for efficient data movement using warp shuffles. The `isWarpLocal` check ensures that moving along the gather axis does not change the warp for both source and index tensors, and that gather columns align similarly with respect to the warp [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:142-169]().

### Shared Memory Gather
If the gather is not warp-local, `emitGatherInShared` [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:26-27]() is used. This involves:
1.  **Store to Shared Memory**: The source tensor elements owned by the current thread are stored into a scratch shared memory region. The indices for storing are derived from the source layout and CTA offset [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:78-104]().
2.  **Synchronization**: A barrier (`b.barrier(triton::gpu::AddrSpace::Local)`) is inserted to ensure all threads have written their data to shared memory before any thread attempts to read it [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:107]().
3.  **Gather from Shared Memory**: The destination indices are computed based on the destination layout. For each destination element, the index along the gather axis is replaced with the corresponding value from the `indices` operand. This modified index is then used to load the value from shared memory [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:110-135]().

**Sources:**
- [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:10-49]()
- [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:28-29]()
- [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:142-169]()
- [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:26-27]()
- [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:78-104]()
- [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:107]()
- [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:110-135]()

---

# Page: Reduction and Scan Operations Lowering

# Reduction and Scan Operations Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Analysis/Utility.h](include/triton/Analysis/Utility.h)
- [include/triton/Conversion/TritonGPUToLLVM/Utility.h](include/triton/Conversion/TritonGPUToLLVM/Utility.h)
- [lib/Analysis/Utility.cpp](lib/Analysis/Utility.cpp)
- [lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ConvertLayoutOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/MemoryOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/PrintOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/PrintOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/SPMDOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/SPMDOpToLLVM.cpp)
- [lib/Conversion/TritonGPUToLLVM/Utility.cpp](lib/Conversion/TritonGPUToLLVM/Utility.cpp)
- [python/test/unit/language/print_helper.py](python/test/unit/language/print_helper.py)
- [python/test/unit/language/test_subprocess.py](python/test/unit/language/test_subprocess.py)
- [test/Conversion/tritongpu_to_llvm.mlir](test/Conversion/tritongpu_to_llvm.mlir)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertLayoutOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertLayoutOpToLLVM.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/LoadStoreOpToLLVM.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/MemoryOpToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/MemoryOpToLLVM.cpp)

</details>



## Purpose and Scope

This page documents the lowering of reduction and scan operations from TritonGPU IR to LLVM IR. Reduction operations aggregate tensor values along specified dimensions using associative operations (sum, max, etc.), while scan operations compute prefix or suffix operations. The lowering process involves multi-level strategies that exploit GPU hardware hierarchy: within-thread aggregation, within-warp communication via shuffles, and cross-warp coordination via shared memory.

For general TritonGPU to LLVM lowering infrastructure, see [TritonGPU to LLVM Lowering Framework](#5.1). For memory operation lowering, see [Memory Operations Lowering](#5.2).

---

## Overview of Reduction and Scan Lowering

Reduction and scan operations require careful orchestration across the GPU memory hierarchy. The compiler decomposes these operations into multiple stages based on where data movement is required.

### Reduction and Scan Operation Flow

```mermaid
graph TB
    subgraph "Input"
        A["tt.ReduceOp / tt.ScanOp<br/>Tensor with axis attribute"]
    end
    
    subgraph "Analysis Phase"
        B["ReduceOpHelper /<br/>ScanLoweringHelper"]
        C["Determine Strategy:<br/>- Within-thread only?<br/>- Warp-synchronous?<br/>- Requires shared memory?"]
        D["Calculate Scratch Size"]
    end
    
    subgraph "Stage 1: Within-Thread"
        E["Reduce/scan values<br/>in same thread<br/>along axis"]
    end
    
    subgraph "Stage 2: Within-Warp"
        F["Warp shuffle operations<br/>to exchange data<br/>between lanes"]
    end
    
    subgraph "Stage 3: Cross-Warp"
        G["Store partial results<br/>to shared memory"]
        H["Barrier synchronization"]
        I["Accumulate across<br/>warp results"]
        J["Load final results"]
    end
    
    subgraph "Output"
        K["LLVM IR:<br/>register operations,<br/>shuffle intrinsics,<br/>shared memory access"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -->|"isWarpSynchronous()"| K
    F -->|"else"| G
    G --> H
    H --> I
    I --> J
    J --> K
```

**Sources:** [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:33-105](), [lib/Analysis/Utility.cpp:74-142]()

---

## Reduction Operations

### Helper Classes and Analysis

The `ReduceOpHelper` class provides analysis methods to determine the reduction strategy and memory requirements. It uses the `LinearLayout` system to understand how data is distributed across threads and warps.

```mermaid
graph LR
    subgraph "ReduceOpHelper Class"
        A["ReduceOpHelper<br/>(triton::ReduceOp op)"]
        B["Key Attributes:<br/>- srcTy<br/>- srcShape<br/>- srcEncoding<br/>- axis"]
    end
    
    subgraph "Analysis Methods"
        C["getIntraWarpSizeWithUniqueData()"]
        D["getInterWarpSizeWithUniqueData()"]
        E["getScratchSizeInBytes()"]
        F["isReduceWithinCTA()"]
        G["getInThreadVectorizeOpKind()"]
    end
    
    subgraph "Strategy Decisions"
        I["Threads per warp on axis?"]
        J["Warps per CTA on axis?"]
        K["Scratch memory size?"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    C --> I
    D --> J
    E --> K
    F --> I
    G --> I
```

**Key Methods:**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `getIntraWarpSizeWithUniqueData()` | Number of threads per warp on reduction axis | `unsigned` |
| `getInterWarpSizeWithUniqueData()` | Number of warps per CTA on reduction axis | `unsigned` |
| `getScratchSizeInBytes()` | Total scratch memory in bytes calculated via `LinearLayout` | `unsigned` |
| `isReduceWithinCTA()` | Checks if reduction stays within CTA (no cross-CTA) | `bool` |
| `isAssociative()` | Checks if reduction is mathematically associative (False for some F32 ops) | `bool` |
| `getInThreadVectorizeOpKind()` | Detects if reduction can be vectorized within a thread | `InThreadVectorizeOpKind` |

**Sources:** [include/triton/Analysis/Utility.h:26-112](), [lib/Analysis/Utility.cpp:74-158]()

---

### Three-Level Reduction Strategy

Reductions are performed in three hierarchical stages based on GPU thread organization. The lowering logic in `ReduceOpToLLVM.cpp` orchestrates these stages.

```mermaid
graph TB
    subgraph "Stage 1: Within-Thread Reduction"
        A["reduceWithinThreads()"]
        A1["Each thread reduces<br/>values it owns along axis"]
        A2["Uses LinearLayout to<br/>determine register distribution"]
    end
    
    subgraph "Stage 2: Within-Warp Reduction"
        B["reduceWithinWarps()"]
        B1["Uses warp shuffle<br/>instructions"]
        B2["targetInfo.shuffleUp()<br/>or shuffleXor()"]
    end
    
    subgraph "Stage 3: Cross-Warp Reduction"
        C["convertLayoutValues()"]
        D["sync() / barrier()"]
        E["Iterative rounds of<br/>warp reductions via smem"]
        
        C1["Move values to smem<br/>using source/target layouts"]
        E1["Read partial results<br/>and reduce again"]
    end
    
    A --> A1
    A1 --> A2
    A2 --> B
    
    B --> B1
    B1 --> B2
    B2 -->|"if axis reduced"| End["Done"]
    B2 -->|"else"| C
    
    C --> C1
    C1 --> D
    D --> E
    E --> E1
    E1 --> End
    
    style End fill:#90EE90
```

**Sources:** [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:44-86]()

---

### Within-Thread Reduction

Each thread first reduces values it owns along the reduction axis. This stage leverages the `LinearLayout` of the source tensor to identify register indices that belong to the same logical reduction group.

**Implementation Details:**
- **Register Packing:** The implementation can detect vectorized patterns (e.g., F16x2) to use hardware-accelerated instructions via `getInThreadVectorizeOpKind`.
- **Layout Mapping:** It uses `removeZeroBasesAlongDim` to simplify the `LinearLayout` before reduction [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:46-47]().

**Sources:** [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:49-50](), [lib/Analysis/Utility.cpp:144-158]()

---

### Within-Warp Reduction

After within-thread reduction, threads in the same warp exchange partial results using warp shuffle operations. This is a lock-free, low-latency communication mechanism.

**Implementation:**
- **Shuffle Primitives:** The `TargetInfoBase` provides architecture-specific implementations for `shuffleUp`, `shuffleDown`, and `shuffleXor`.
- **Iteration:** The process iterates until the `regLl` (register layout) shows a size of 1 for the reduction axis dimension [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:53-54]().

**Sources:** [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:53-54](), [lib/Conversion/TritonGPUToLLVM/ScanOpToLLVM.cpp:70-81]()

---

### Cross-Warp Reduction via Shared Memory

When the reduction spans multiple warps, shared memory is used as a communication medium. This involves moving data from registers to shared memory, synchronizing, and then performing another round of reduction.

**Lowering Logic:**
1. **Inter-Layout Calculation:** `ReduceOpHelper::getInterLayout` determines the intermediate layout for the transfer [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:73]().
2. **Synchronization:** `sync()` is called, which translates to a `barrier` or `clusterBarrier` depending on whether the reduction crosses CTA boundaries [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:161-168]().
3. **Layout Conversion:** `convertLayoutValues` moves data through shared memory to the new layout [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:79]().
4. **Iterative Reduction:** The loop continues until the axis dimension is fully reduced [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:72-85]().

**Sources:** [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:72-85](), [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:161-168]()

---

## Scan Operations

Scan operations (prefix/suffix sum, product, etc.) follow a similar hierarchical pattern but maintain intermediate values.

### ScanLoweringHelper

The `ScanLoweringHelper` class analyzes scan operations and determines the lowering strategy:

| Method | Purpose |
|--------|---------|
| `getAxisNumElementsPerThread()` | Elements per thread along scan axis |
| `getAxisNumThreadsPerWarpWithUniqueData()` | Threads per warp participating in scan |
| `getAxisNumWarpsWithUniqueData()` | Warps per CTA on scan axis |
| `getScratchSizeInBytes()` | Total shared memory needed for cross-warp propagation |

**Sources:** [include/triton/Analysis/Utility.h:114-165](), [lib/Analysis/Utility.cpp:160-249]()

### Scan Lowering Strategy

Scan operations are lowered in `ScanOpToLLVM.cpp` using a multi-pass approach:

1. **Thread-Contiguous Scan:** `scanThreadContiguousElements` performs a scan on elements held by a single thread [lib/Conversion/TritonGPUToLLVM/ScanOpToLLVM.cpp:29-49]().
2. **Warp-Level Scan:** `warpScan` uses `targetInfo.shuffleUp` to propagate prefix values across lanes [lib/Conversion/TritonGPUToLLVM/ScanOpToLLVM.cpp:53-84]().
3. **Cross-Warp Propagation:** 
    - `storeWarpAccumulator` writes the final value of each warp to shared memory [lib/Conversion/TritonGPUToLLVM/ScanOpToLLVM.cpp:92-126]().
    - `AddPartialReduce` reads these values and adds them as offsets to subsequent warps [lib/Conversion/TritonGPUToLLVM/ScanOpToLLVM.cpp:133-146]().

**Sources:** [lib/Conversion/TritonGPUToLLVM/ScanOpToLLVM.cpp:29-146]()

---

## Memory and Layout Considerations

### Shared Memory Allocation

Scratch memory for reductions and scans is calculated based on the `LinearLayout` and bitwidth of the operands. The `getScratchSizeInBytes` method in `ReduceOpHelper` iterates through intermediate layouts to find the maximum required buffer size [lib/Analysis/Utility.cpp:109-142]().

### Histogram and Gather Lowering

- **Histogram:** Lowered using atomic operations in shared memory. Threads initialize a shared memory buffer, perform `atomicAdd`, and then load the results back into registers [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:17-65]().
- **Gather:** Can be lowered either via shared memory (storing the source and gathering using indices) or via `warp-local` shuffles if the layout analysis permits [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:34-49]().

**Sources:** [lib/Conversion/TritonGPUToLLVM/HistogramOpToLLVM.cpp:17-65](), [lib/Conversion/TritonGPUToLLVM/GatherOpToLLVM.cpp:34-49]()

---

## Print and SPMD Operations Lowering

### Print Operations

Triton's `tt.print` operations are lowered to device-side print calls. This involves formatting the output and sending it to a host-side buffer for display. The `PrintOpToLLVM.cpp` file handles this conversion.

**Implementation Details:**
- **`PrintOpToLLVM`:** This pattern converts `tt.print` operations into LLVM IR that calls a device-side print function.
- **Formatting:** The lowering handles various data types (integers, floats, pointers) and formatting options (e.g., hexadecimal for `device_print_hex`).
- **Output Buffering:** Device print output is typically buffered and then flushed to the host.

**Example:**
The `test_print` function in `python/test/unit/language/test_subprocess.py` demonstrates various print functionalities, including scalar, tensor, and hexadecimal printing.
[python/test/unit/language/test_subprocess.py:34-144]()

**Sources:** [lib/Conversion/TritonGPUToLLVM/PrintOpToLLVM.cpp](), [python/test/unit/language/test_subprocess.py:34-144]()

### SPMD Operations

SPMD (Single Program, Multiple Data) operations, such as `tt.get_program_id` and `tt.get_num_programs`, are lowered to architecture-specific intrinsics or register reads that provide information about the current thread's ID and the total number of threads in the grid. The `SPMDOpToLLVM.cpp` file is responsible for this.

**Implementation Details:**
- **`get_program_id`:** Lowered to intrinsics that return the ID of the current program (e.g., block ID, thread ID within block).
- **`get_num_programs`:** Lowered to intrinsics that return the total number of programs (e.g., grid dimensions, block dimensions).

**Sources:** [lib/Conversion/TritonGPUToLLVM/SPMDOpToLLVM.cpp]()

---

## Code Entity Reference

### Key Lowering Patterns

| Entity | File | Purpose |
|--------|------|---------|
| `ReduceOpConversion` | [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:24-31]() | Pattern for `tt.reduce` to LLVM |
| `ScanLoweringHelper` | [lib/Analysis/Utility.cpp:160]() | Analysis logic for `tt.scan` |
| `warpScan` | [lib/Conversion/TritonGPUToLLVM/ScanOpToLLVM.cpp:53]() | Warp-level prefix sum logic |
| `accumulate` | [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:138-148]() | Applies the reduction `combineOp` |
| `sync` | [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:161-168]() | Architecture-specific barrier emission |
| `PrintOpToLLVM` | [lib/Conversion/TritonGPUToLLVM/PrintOpToLLVM.cpp]() | Pattern for `tt.print` to LLVM |
| `SPMDOpToLLVM` | [lib/Conversion/TritonGPUToLLVM/SPMDOpToLLVM.cpp]() | Pattern for SPMD ops to LLVM |

**Sources:** [lib/Conversion/TritonGPUToLLVM/ReduceOpToLLVM.cpp:24-181](), [lib/Conversion/TritonGPUToLLVM/ScanOpToLLVM.cpp:53-84](), [lib/Conversion/TritonGPUToLLVM/PrintOpToLLVM.cpp](), [lib/Conversion/TritonGPUToLLVM/SPMDOpToLLVM.cpp]()

---

# Page: MMA and Dot Operation Lowering

# MMA and Dot Operation Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.h](include/triton/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.h)
- [include/triton/Dialect/TritonNvidiaGPU/IR/TargetFeatures.h](include/triton/Dialect/TritonNvidiaGPU/IR/TargetFeatures.h)
- [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp](lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp)
- [lib/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.cpp](lib/Dialect/TritonGPU/Transforms/DecomposeScaledBlocked.cpp)
- [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp](lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp)
- [python/test/regression/test_cast_matmul.py](python/test/regression/test_cast_matmul.py)
- [python/test/unit/language/test_matmul.py](python/test/unit/language/test_matmul.py)
- [test/Conversion/tritongpu_to_llvm_blackwell.mlir](test/Conversion/tritongpu_to_llvm_blackwell.mlir)
- [test/Conversion/tritongpu_to_llvm_hopper.mlir](test/Conversion/tritongpu_to_llvm_hopper.mlir)
- [test/Conversion/tritongpu_to_llvm_rubin.mlir](test/Conversion/tritongpu_to_llvm_rubin.mlir)
- [test/TritonGPU/accelerate-matmul.mlir](test/TritonGPU/accelerate-matmul.mlir)
- [test/TritonGPU/dot-operands.mlir](test/TritonGPU/dot-operands.mlir)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAHelpers.h](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAHelpers.h)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv2.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv2.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/WGMMA.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/WGMMA.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TensorMemoryToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TensorMemoryToLLVM.cpp)

</details>



## Purpose and Scope

This page documents how Triton dot operations (`tt.dot`, `tt.dot_scaled`) are transformed and lowered to hardware matrix multiply-accumulate (MMA) instructions. This includes MMA version selection, encoding transformations, operand layout conversions, and optimizations that prepare dot operations for code generation targeting NVIDIA Tensor Cores and AMD MFMA instructions.

For information about the actual LLVM IR lowering and PTX/AMDGCN instruction emission, see [NVIDIA CUDA Backend](#5.6) and [AMD HIP Backend](#5.7). For general layout conversion mechanics, see [Layout Conversion Lowering](#5.3). For the TTIR to TTGIR conversion that introduces GPU-specific concepts, see [System Architecture and Compilation Flow](#1.1).

## Compilation Flow for Dot Operations

```mermaid
graph TB
    A["tt.dot<br/>(Triton Dialect)"]
    B["AccelerateMatmul Pass"]
    C["MMA Version Selection<br/>getMMAVersionSafe()"]
    D["Warp Distribution<br/>warpsPerTileV2/V3()"]
    E["Create MMA Encoding<br/>NvidiaMmaEncodingAttr"]
    F["Convert Operands<br/>DotOperandEncoding"]
    G["OptimizeDotOperands Pass"]
    H["Shared Memory Layout<br/>NVMMASharedEncodingAttr"]
    I["MMAv2: tt.dot with MMA encoding"]
    J["MMAv3: ttng.warp_group_dot"]
    K["MMAv5: ttng.tc_gen5_mma<br/>with TMEM"]
    L["Backend Code Generation"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    H --> K
    I --> L
    J --> L
    K --> L
```

**Sources:** [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp](), [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp]()

## AccelerateMatmul Pass

The `AccelerateMatmul` pass is the primary transformation that converts high-level `tt.dot` operations with blocked encodings into MMA-accelerated operations. This pass runs at the TritonGPU dialect level (TTGIR).

### MMA Version Selection

```mermaid
graph LR
    A["getMMAVersionSafe()"]
    B["Compute Capability"]
    C["Operand Types & Shapes"]
    D["supportMMA()"]
    E["MMA v1<br/>(SM70-74)"]
    F["MMA v2<br/>(SM75-89, 100-129)"]
    G["MMA v3<br/>(SM90-99)"]
    H["MMA v5<br/>(SM100-109)"]

    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
```

The function `getMMAVersionSafe()` determines the highest MMA version supported for a given dot operation based on hardware capability and operation characteristics. For example, `isUnsupportedMMAv5Int8Dot` checks if Int8 MMAv5 is supported for the given compute capability [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:35-41]().

**Sources:** [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:34-85]()

### Warp Distribution Strategy

The pass computes how warps should be distributed across the output tile dimensions (M, N) to optimize register usage and parallelism.

#### MMAv2 Warp Distribution

For MMAv2, `warpsPerTileV2()` balances the number of warps between M and N dimensions based on shape ratios and register pressure. It also considers chained dot operations to optimize warp assignment [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:95-120]().

**Sources:** [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:87-123]()

#### MMAv3 Warp Distribution

For MMAv3, `warpsPerTileV3()` uses a different strategy optimized for warp group operations, starting with a minimum unit of [4, 1] warps. It prioritizes assigning warps to one axis for chained dots to facilitate reductions within the same warp [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:127-136]().

**Sources:** [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:124-150]()

## Pattern Rewrite Rules

The AccelerateMatmul pass implements several pattern rewrite rules to transform dot operations for different MMA versions.

### BlockedToMMA Pattern

Handles MMAv2 and MMAv3:
1. **MMAv2 Path**: Converts operands to `DotOperandEncoding`.
2. **MMAv3 Path**: Creates shared memory allocations with `NVMMASharedEncodingAttr` and generates `ttng.warp_group_dot`.

**Sources:** [test/TritonGPU/accelerate-matmul.mlir:26-33](), [test/TritonGPU/accelerate-matmul.mlir:62-69]()

### BlockedToMMAv5 Pattern

Targets Blackwell (SM100) architecture with Gen5 Tensor Cores:
- Allocates accumulator in **Tensor Memory** (TMEM) with `TensorMemoryEncodingAttr`.
- Generates `ttng.tc_gen5_mma` operation that operates on TMEM.
- Uses `ttng.tmem_load` to read results back to registers.

**Sources:** [test/Conversion/tritongpu_to_llvm_blackwell.mlir:34-38]()

## Scaled Dot Operations

Triton supports scaled dot operations (`tt.dot_scaled`) for quantized matrix multiplication with per-block scaling factors.

### ScaledBlockedToMMA Pattern (SM120)

For Blackwell SM120, scaled dots use MMAv2 with special linear layouts for scales.

**Sources:** [python/test/unit/language/test_matmul.py:55-56]()

### ScaledBlockedToMMAv5 Pattern (SM100)

For Blackwell SM100, scaled dots use Gen5 MMA with scales stored in TMEM. `ttng.tc_gen5_mma_scaled` performs the multiplication using `TensorMemoryScalesEncodingAttr`. The `getScaleFactor` and `getScaleVecSize` functions determine properties of the scale operand [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp:104-114](). The `getScaleKind` function identifies the type of scaling (e.g., UE4M3, E8M0, UE5M3) [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp:144-151]().

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp:104-151]()

## Lowering to LLVM IR (NVIDIA)

The conversion from TritonGPU IR to LLVM IR involves translating MMA-specific operations into inline assembly or NVVM intrinsics.

### MMAv2 Lowering
MMAv2 (`tt.dot` with `NvidiaMmaEncodingAttr`) is lowered using `ValueTableV2` to manage register mapping.
- **Function**: `loadC` loads the accumulator tensor. [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv2.cpp:23-55]()
- **Function**: `getValuesFromDotOperandLayoutStruct` extracts values from the operand struct for each MMA instruction. It reorders scalar entries into MMA operand registers based on a `LinearLayout` mapping [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv2.cpp:128-138]().

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv2.cpp:21-166]()

### MMAv3 (WGMMA) Lowering
Hopper WGMMA instructions are emitted via `ttng.warp_group_dot`.
- **Type Selection**: `getMmaRetType` and `getMmaOperandType` determine the appropriate PTX types (f32, f16, bf16, etc.). [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/WGMMA.cpp:40-70]()
- **Register Loading**: `loadReg` packs/unpacks values into 32-bit registers for the `nvg.wgmma` intrinsic. It handles different element bitwidths and ensures proper packing for the WGMMA instruction [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/WGMMA.cpp:105-127](). `unpackAccumulator` performs the reverse operation for FP16 accumulators [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/WGMMA.cpp:132-149]().

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/WGMMA.cpp:40-164](), [test/Conversion/tritongpu_to_llvm_hopper.mlir:30-32]()

### MMAv5 (Blackwell) Lowering
Blackwell MMA operations utilize Tensor Memory (TMEM).
- **Descriptor Generation**: `createInstDescriptor` builds the 32-bit hardware instruction descriptor (sparsity, types, transpositions, shapes) used by `tcgen05.mma`. It uses a `TCGen5InstructionDescriptor` union to pack various instruction parameters [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp:154-171](). The `mxfpKind` and `scaleKind` enums are used to specify the mixed-precision and scaling types [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp:79-80]().
- **TMEM Loading**: `DotOpMmaV5TmemLoader` handles loading operands from TMEM using `LinearLayout` inversions to map logical coordinates to TMEM offsets. It accounts for `fp4Padded` layouts where logical K coordinates are aligned to packed storage [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp:40-48]().

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp:20-172](), [test/Conversion/tritongpu_to_llvm_blackwell.mlir:23-26]()

## Tensor Memory Operations

Blackwell introduces TMEM as a dedicated memory space for Tensor Core operations. Lowering involves packing data into 32-bit registers and emitting PTX assembly.

| Operation | LLVM Lowering Description |
|-----------|---------------------------|
| `ttng.tmem_alloc` | Lowers to `tcgen05.alloc` PTX via `TMemCopyAtom` logic. `getTMemCopyAtom` determines the appropriate copy atom based on the linear layout and bitwidth [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TensorMemoryToLLVM.cpp:54-82](). |
| `ttng.tmem_load` | Lowers to `tcgen05.ld` PTX using `createTensorMemoryLoad`, supporting optional reductions. |
| `ttng.tmem_store` | Lowers to `tcgen05.st` PTX using `createTensorMemoryStore` with `.unpack::16b` support. The `pack` and `unpack` functions handle conversion between different bitwidths and vector sizes for TMEM operations [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TensorMemoryToLLVM.cpp:85-152](). |

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/TensorMemoryToLLVM.cpp](), [test/Conversion/tritongpu_to_llvm_blackwell.mlir]()

## Shared Memory and Swizzling

For MMA operands, shared memory must be swizzled to avoid bank conflicts.
- **NVMMASharedEncodingAttr**: Describes the swizzling width (e.g., 32B, 64B, 128B) and transposition state. The `getSharedMemoryMMAOperand` function in `AccelerateMatmul.cpp` is responsible for creating shared memory allocations with appropriate `NVMMASharedEncodingAttr` [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:154-178]().
- **LdMatrix/StMatrix**: NVIDIA-specific patterns optimize loading into registers.

**Sources:** [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp:154-178](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp:82-90]()

## System Entity Map

```mermaid
graph TD
    subgraph "MLIR Dialect Space"
        T1["tt.dot"]
        T2["ttng.warp_group_dot"]
        T3["ttng.tc_gen5_mma"]
        T4["ttng.tc_gen5_mma_scaled"]
    end

    subgraph "Conversion Pattern Space"
        P1["BlockedToMMA"]
        P2["BlockedToMMAv5"]
        P3["DotOpMmaV5TmemLoader"]
        P4["createInstDescriptor"]
        P5["SwizzleShmemConvert"]
        P6["FuseTransMMAV3Plus"]
        P7["ReshapeMemDesc"]
    end

    subgraph "Hardware Instruction Space"
        H1["mma.sync.aligned (v2)"]
        H2["wgmma.mma_async (v3)"]
        H3["tcgen05.mma (v5)"]
        H4["tcgen05.mma.scaled (v5)"]
    end

    T1 -- "AccelerateMatmul" --> P1
    T1 -- "AccelerateMatmul" --> P2
    P1 -- "Lowering to LLVM" --> H1
    P1 -- "Lowering to LLVM" --> H2
    P2 -- "Lowering to LLVM" --> H3
    T2 -- "Lowering to LLVM" --> H2
    T3 -- "Lowering to LLVM" --> P4
    P4 -- "Lowering to LLVM" --> H3
    T4 -- "Lowering to LLVM" --> H4

    T1 -- "OptimizeDotOperands" --> P5
    T1 -- "OptimizeDotOperands" --> P6
    T1 -- "OptimizeDotOperands" --> P7
```

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv2.cpp](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/WGMMA.cpp](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/DotOpToLLVM/MMAv5.cpp](), [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp]()

## OptimizeDotOperands Pass

This pass refines dot operands after layout assignment.
- **SwizzleShmemConvert**: Converts `convert(trans(src))` sequences into a special, swizzled shared encoding. This involves creating a `LocalAllocOp` and `MemDescTransOp` with `SwizzledSharedEncodingAttr` [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:24-82]().
- **FuseTransMMAV3Plus**: Rewrites `alloc(trans())` to `trans(alloc())` if the dot operation is MMAv3/v5, allowing the transpose to be folded into the MMA instruction [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:91-132]().
- **ReshapeMemDesc**: Rewrites `alloc(reshape())` to `memdesc_reshape(alloc())` if the dot operation is MMAv3/v5, by inferring the source `MemDescType` [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp:141-170]().
- **UseShmemForScales**: Optimizes scale loading for Gen5 MMA by reading directly from shared memory instead of registers.

**Sources:** [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp](), [test/TritonGPU/dot-operands.mlir:43-49](), [test/TritonGPU/dot-operands.mlir:65-72]()

---

# Page: NVIDIA CUDA Backend

# NVIDIA CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.h](include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.h)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.td](include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.td)
- [lib/Dialect/TritonNvidiaGPU/Transforms/CMakeLists.txt](lib/Dialect/TritonNvidiaGPU/Transforms/CMakeLists.txt)
- [python/src/llvm.cc](python/src/llvm.cc)
- [python/test/unit/runtime/test_driver.py](python/test/unit/runtime/test_driver.py)
- [python/triton/_test_runner.py](python/triton/_test_runner.py)
- [python/triton/backends/driver.py](python/triton/backends/driver.py)
- [python/triton/language/math.py](python/triton/language/math.py)
- [python/triton/runtime/driver.py](python/triton/runtime/driver.py)
- [python/triton/tools/build_extern.py](python/triton/tools/build_extern.py)
- [third_party/amd/backend/driver.c](third_party/amd/backend/driver.c)
- [third_party/amd/backend/driver.py](third_party/amd/backend/driver.py)
- [third_party/nvidia/backend/compiler.py](third_party/nvidia/backend/compiler.py)
- [third_party/nvidia/backend/driver.c](third_party/nvidia/backend/driver.c)
- [third_party/nvidia/backend/driver.py](third_party/nvidia/backend/driver.py)
- [third_party/nvidia/triton_nvidia.cc](third_party/nvidia/triton_nvidia.cc)

</details>





## Purpose and Scope

This document describes the NVIDIA CUDA backend implementation in Triton, which handles the compilation of Triton programs to NVIDIA GPU binaries. The CUDA backend is responsible for transforming Triton IR through multiple stages—from high-level Triton IR (TTIR) to TritonGPU IR (TTGIR), then to LLVM IR, PTX assembly, and finally to CUBIN binaries executable on NVIDIA GPUs.

For details on the LLVM lowering patterns and conversion framework, see [TritonGPU to LLVM Lowering Framework](#5.1). For NVIDIA-specific optimizations like Hopper warp specialization or Blackwell TMEM, see [NVIDIA-Specific Optimizations and Passes](#5.6.1). For PTX assembly and binary generation details, see [PTX Assembly and Binary Generation](#5.6.2).

**Sources:** [third_party/nvidia/backend/compiler.py:1-551]()

## Backend Architecture

The CUDA backend is implemented by the `CUDABackend` class in [third_party/nvidia/backend/compiler.py:175-192](), which inherits from `BaseBackend` and provides NVIDIA-specific compilation logic. The backend is selected when the target GPU has backend type `'cuda'` via the `supports_target()` method [third_party/nvidia/backend/compiler.py:177-178]().

**Backend Class Hierarchy Diagram:**

```mermaid
graph TB
    BaseBackend["BaseBackend<br/>(triton.backends.compiler)"]
    CUDABackend["CUDABackend<br/>(third_party/nvidia/backend/compiler.py:175)"]
    
    BaseBackend --> CUDABackend
    
    subgraph "Core Methods"
        supports_target["supports_target(target)<br/>line 177"]
        parse_options["parse_options(opts)<br/>line 193<br/>Returns CUDAOptions"]
        add_stages["add_stages(stages, options, language)<br/>line 537<br/>Registers compilation stages"]
        get_target_name["get_target_name(options)<br/>line 189<br/>Returns 'cuda:XX'"]
    end
    
    subgraph "Compilation Stage Methods"
        make_ttir["make_ttir(mod, metadata, opt, capability)<br/>line 230<br/>Static method"]
        make_ttgir["make_ttgir(mod, metadata, opt, capability)<br/>line 247<br/>Static method"]
        make_llir["make_llir(src, metadata, options, capability)<br/>line 339"]
        make_ptx["make_ptx(src, metadata, opt, capability)<br/>line 435"]
        make_cubin["make_cubin(src, metadata, opt, capability)<br/>line 461"]
    end
    
    CUDABackend --> supports_target
    CUDABackend --> parse_options
    CUDABackend --> add_stages
    CUDABackend --> get_target_name
    add_stages --> make_ttir
    add_stages --> make_ttgir
    add_stages --> make_llir
    add_stages --> make_ptx
    add_stages --> make_cubin
    
    subgraph "Helper Functions"
        get_ptxas["get_ptxas(arch)<br/>line 41<br/>Returns ptxas tool"]
        get_ptxas_version["get_ptxas_version(arch)<br/>line 45<br/>Cached version check"]
        ptx_get_version["ptx_get_version(cuda_version)<br/>line 55<br/>Maps CUDA to PTX version"]
        get_features["get_features(options, arch)<br/>line 92<br/>LLVM target features"]
        min_dot_size["min_dot_size(target)<br/>line 22<br/>Tensor core compatibility"]
        sm_arch_from_capability["sm_arch_from_capability(capability)<br/>line 111<br/>Returns 'sm_XXa'"]
    end
    
    make_cubin --> get_ptxas
    make_cubin --> get_ptxas_version
    make_llir --> get_features
    make_llir --> sm_arch_from_capability
    parse_options --> min_dot_size
```

**Sources:** [third_party/nvidia/backend/compiler.py:22-114](), [third_party/nvidia/backend/compiler.py:175-192]()

## Compilation Options

The `CUDAOptions` dataclass [third_party/nvidia/backend/compiler.py:117-174]() defines all configurable parameters for CUDA compilation. These options control warp configuration, memory staging, debugging, and architecture-specific features.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `num_warps` | `int` | 4 | Number of warps per CTA (must be power of 2) |
| `num_ctas` | `int` | 1 | Number of CTAs (requires SM90+ for >1) |
| `num_stages` | `int` | 3 | Software pipelining stages |
| `warp_size` | `int` | 32 | Threads per warp (NVIDIA constant) |
| `maxnreg` | `Optional[int]` | None | Max 32-bit registers per thread |
| `ptx_version` | `int` | None | PTX ISA version (auto-detected) |
| `ptx_options` | `Optional[str]` | From knobs | Additional ptxas options |
| `enable_fp_fusion` | `bool` | True | Enable FP multiply-add fusion |
| `launch_cooperative_grid` | `bool` | False | Use cooperative kernel launch |
| `supported_fp8_dtypes` | `Tuple[str]` | `("fp8e5", "fp8e4b15")` | Supported FP8 formats |
| `default_dot_input_precision` | `str` | `"tf32"` | Tensor core precision mode |
| `allowed_dot_input_precisions` | `Tuple[str]` | `("tf32", "tf32x3", "ieee", "bf16x3", "bf16x6")` | Available precision modes |
| `debug` | `bool` | False | Enable debug information |
| `arch` | `str` | None | Target architecture (e.g., "sm80") |
| `instrumentation_mode` | `str` | "" | Modes like "gsan", "consan", or "iisan" |

**Sources:** [third_party/nvidia/backend/compiler.py:117-174]()

## Compilation Pipeline Stages

The CUDA backend implements a multi-stage compilation pipeline, transforming the intermediate representation from Python AST down to hardware-specific binaries.

### Stage Overview

```mermaid
graph LR
    Python["Python AST"] --> TTIR["Triton IR<br/>(TTIR)"]
    TTIR --> TTGIR["TritonGPU IR<br/>(TTGIR)"]
    TTGIR --> LLIR["LLVM IR<br/>(LLIR)"]
    LLIR --> PTX["PTX Assembly"]
    PTX --> CUBIN["CUBIN Binary"]
    
    make_ttir["make_ttir()"]
    make_ttgir["make_ttgir()"]
    make_llir["make_llir()"]
    make_ptx["make_ptx()"]
    make_cubin["make_cubin()"]
    
    TTIR -.-> make_ttir
    TTGIR -.-> make_ttgir
    LLIR -.-> make_llir
    PTX -.-> make_ptx
    CUBIN -.-> make_cubin
```

**Sources:** [third_party/nvidia/backend/compiler.py:537-548]()

### TTIR Stage: High-Level Optimization
The `make_ttir()` method [third_party/nvidia/backend/compiler.py:230-245]() applies high-level optimizations on Triton IR. This includes inlining, rewriting tensor pointers, and basic canonicalization. For architectures older than SM90, it converts tensor descriptors to pointers [third_party/nvidia/backend/compiler.py:237-238]().

### TTGIR Stage: GPU-Specific Transformation
The `make_ttgir()` stage [third_party/nvidia/backend/compiler.py:247-337]() handles layout propagation and GPU-specific optimizations. It applies different pass pipelines based on the target architecture's compute capability. For example, SM90+ (Hopper) triggers warp specialization and TMA lowering [third_party/nvidia/backend/compiler.py:273-275](), while SM100+ (Blackwell) adds TMEM-specific passes like `add_hoist_tmem_alloc` [third_party/nvidia/backend/compiler.py:285]().

### LLIR Stage: LLVM IR Generation
The `make_llir()` method [third_party/nvidia/backend/compiler.py:339-433]() converts TritonGPU IR to LLVM IR. It registers NVIDIA-specific passes such as `add_allocate_shared_memory_nv` [third_party/nvidia/triton_nvidia.cc:133-136]() and `add_to_llvmir` (TritonGPU to LLVM) [third_party/nvidia/triton_nvidia.cc:147-150](). It also handles linking external libraries like `libdevice` [third_party/nvidia/backend/compiler.py:413-415]().

### PTX and Binary Generation
The final stages translate LLVM IR into PTX assembly using the LLVM NVPTX backend and then invoke `ptxas` to generate the final CUBIN binary.
- For details on PTX translation and `ptxas` invocation, see [PTX Assembly and Binary Generation](#5.6.2).

**Sources:** [third_party/nvidia/backend/compiler.py:228-532]()

## NVIDIA-Specific Optimizations and Passes

The NVIDIA backend leverages hardware-specific features through dedicated MLIR passes. These are registered in the compilation pipeline based on the target architecture's capability.

- **Warp Specialization (SM90+)**: Partitions warps into specialized roles (e.g., producers and consumers) to overlap memory transfers with computation using `add_warp_specialize` [third_party/nvidia/backend/compiler.py:273]().
- **TMA Lowering (SM90+)**: Lowers tensor memory accelerator operations to specialized hardware instructions using `add_tma_lowering` [third_party/nvidia/backend/compiler.py:301]().
- **TMEM Optimization (SM100+)**: Optimizes Tensor Memory (TMEM) usage for Blackwell GPUs, including hoisting allocations and promoting operands to TMEM [third_party/nvidia/backend/compiler.py:278-292]().

For a detailed breakdown of these passes, see [NVIDIA-Specific Optimizations and Passes](#5.6.1).

**Sources:** [third_party/nvidia/backend/compiler.py:245-317](), [third_party/nvidia/triton_nvidia.cc:128-200]()

## PTX Assembly and Binary Generation

The final steps of the NVIDIA compilation pipeline involve generating PTX assembly and compiling it to a CUBIN binary.

- **LLVM to PTX**: The `make_ptx` method uses `llvm.translate_to_asm` with the `nvptx64-nvidia-cuda` triple [third_party/nvidia/backend/compiler.py:438-442]().
- **CUBIN Assembly**: The `make_cubin` method identifies the correct `ptxas` binary (standard or Blackwell-specific) [third_party/nvidia/backend/compiler.py:41-42]() and executes it with optimized flags such as `-lineinfo` and `--fmad` [third_party/nvidia/backend/compiler.py:461-532]().

For details on optimization flags and error handling during this stage, see [PTX Assembly and Binary Generation](#5.6.2).

**Sources:** [third_party/nvidia/backend/compiler.py:41-42](), [third_party/nvidia/backend/compiler.py:435-532]()

## NVIDIA Driver and Runtime Utilities

The backend includes a C-based driver interface [third_party/nvidia/backend/driver.c]() and a Python wrapper [third_party/nvidia/backend/driver.py]() for managing GPU resources and kernel launches.

**Driver Entity Mapping Diagram:**

```mermaid
graph LR
    subgraph "Python Driver (driver.py)"
        CudaUtils_Py["CudaUtils<br/>line 95"]
        launch_Py["launch()<br/>line 130"]
    end
    
    subgraph "C Driver (driver.c)"
        cuLaunch["launch<br/>line 537"]
        cuCtx["ensureCudaContext<br/>line 123"]
        cuProps["getDeviceProperties<br/>line 135"]
    end
    
    CudaUtils_Py -- "Wraps" --> cuProps
    launch_Py -- "Calls" --> cuLaunch
    cuLaunch -- "Depends" --> cuCtx
```

**Key Driver Functions:**
- `getDeviceProperties`: Retrieves hardware attributes like `max_shared_mem` and `multiprocessor_count` [third_party/nvidia/backend/driver.c:135-185]().
- `launch`: Handles the low-level `cuLaunchKernel` or `cuLaunchCooperativeKernel` calls [third_party/nvidia/backend/driver.c:537-640]().
- `fill_tma_descriptor`: Populates hardware TMA descriptors for Hopper+ architectures [third_party/nvidia/backend/driver.py:129-130]().

**Sources:** [third_party/nvidia/backend/driver.py:95-130](), [third_party/nvidia/backend/driver.c:123-640]()

---

# Page: NVIDIA-Specific Optimizations and Passes

# NVIDIA-Specific Optimizations and Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.h](include/triton/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.h)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.h](include/triton/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.h)
- [lib/Conversion/TritonToTritonGPU/RelayoutTritonGPU.cpp](lib/Conversion/TritonToTritonGPU/RelayoutTritonGPU.cpp)
- [lib/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.cpp](lib/Dialect/TritonGPU/Transforms/DescriptorMemoryLayouts.cpp)
- [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp](lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp)
- [lib/Dialect/TritonGPU/Transforms/WarpSpecialization/OptimizePartitionWarps.cpp](lib/Dialect/TritonGPU/Transforms/WarpSpecialization/OptimizePartitionWarps.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/TMAUtilities.cpp)
- [test/Conversion/amd/mbarrier_ops_to_llvm_gfx1250.mlir](test/Conversion/amd/mbarrier_ops_to_llvm_gfx1250.mlir)
- [test/Conversion/nvgpu_to_llvm.mlir](test/Conversion/nvgpu_to_llvm.mlir)
- [test/Conversion/relayout_tritongpu.mlir](test/Conversion/relayout_tritongpu.mlir)
- [test/Conversion/warp_specialize_to_llvm.mlir](test/Conversion/warp_specialize_to_llvm.mlir)
- [test/TritonGPU/optimize-partition-warps.mlir](test/TritonGPU/optimize-partition-warps.mlir)
- [test/TritonNvidiaGPU/optimize_descriptor_encoding.mlir](test/TritonNvidiaGPU/optimize_descriptor_encoding.mlir)
- [test/TritonNvidiaGPU/tma_lowering.mlir](test/TritonNvidiaGPU/tma_lowering.mlir)
- [third_party/amd/lib/TritonAMDGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/ScalarizePackedFOps.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/ScalarizePackedFOps.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/OptimizeDescriptorEncoding.cpp](third_party/amd/lib/TritonAMDGPUTransforms/OptimizeDescriptorEncoding.cpp)
- [third_party/amd/python/test/test_scalarize_packed_fops.py](third_party/amd/python/test/test_scalarize_packed_fops.py)
- [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td](third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td)
- [third_party/nvidia/lib/NVGPUToLLVM/NVGPUToLLVMPass.cpp](third_party/nvidia/lib/NVGPUToLLVM/NVGPUToLLVMPass.cpp)
- [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp](third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp)

</details>



## Purpose and Scope

This document describes the NVIDIA-specific optimization passes and transformations applied during compilation for CUDA targets. These passes operate on the TritonGPU IR (TTGIR) and during lowering to LLVM IR, tailoring the code for specific NVIDIA GPU architectures (Ampere, Hopper, Blackwell). The pipeline is designed to exploit hardware-specific features like the Tensor Memory Accelerator (TMA), Warp Group MMA (WGMMA), and Blackwell's Tensor Memory (TMEM).

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:1-716](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:1-208](), [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp:1-111]()

---

## Architecture Tiers and Feature Support

NVIDIA-specific optimizations are applied based on the target GPU's compute capability. The compiler recognizes three major architecture tiers:

| Architecture | Compute Capability | Key Features | Specific Optimizations |
|--------------|-------------------|--------------|------------------------|
| **Ampere and Earlier** | < 90 | MMAv2, standard async copy | Standard pipeline, tensor descriptor rewriting |
| **Hopper** | 90 | TMA (Tensor Memory Accelerator), Warp Specialization, MMAv3 (WGMMA) | Hopper warp specialization, TMA lowering, multi-stage pipelining |
| **Blackwell** | ≥ 100 | TMEM (Tensor Memory), TCGen5 (MMAv5), Enhanced TMA | TMEM allocation/optimization, LHS TMEM promotion, TMEM interleaving |

**Sources:** [test/Conversion/nvgpu_to_llvm.mlir:75](), [test/Conversion/nvgpu_to_llvm.mlir:125]()

---

## Compilation Pipeline Architecture

The following diagram shows where NVIDIA-specific passes are inserted in the overall compilation flow, highlighting the divergence between Hopper (SM90) and Blackwell (SM100+).

```mermaid
graph TB
    subgraph "TTIR Phase"
        A["Python AST"]
        B["Triton IR (TTIR)"]
        C["make_ttir()"]
    end
    
    subgraph "TTGIR Phase (make_ttgir)"
        D["Convert to TTGPUIR"]
        E["Generic TritonGPU Passes"]
        F["nvidia.passes.ttnvgpuir.add_plan_cta"]
        G["nvidia.passes.ttnvgpuir.add_optimize_descriptor_encoding"]
        H{"Arch Target"}
        I1["Hopper Path (SM90):<br/>add_hopper_warpspec<br/>add_assign_latencies<br/>add_schedule_loops<br/>add_pipeline"]
        I2["Blackwell Path (SM100+):<br/>add_optimize_accumulator_init<br/>add_hoist_tmem_alloc<br/>add_promote_lhs_to_tmem<br/>add_warp_specialize<br/>add_pipeline"]
        I3["Legacy Path:<br/>add_triton_licm"]
        J["nvidia.passes.ttnvgpuir.add_optimize_tmem_layouts"]
        K["nvidia.passes.ttnvgpuir.add_tma_lowering"]
        L["nvidia.passes.ttnvgpuir.add_interleave_tmem"]
        M["nvidia.passes.ttnvgpuir.add_fence_insertion"]
        N["nvidia.passes.ttnvgpuir.add_lower_mma"]
    end
    
    subgraph "LLIR Phase (make_llir)"
        O["nvidia.passes.ttgpuir.add_allocate_shared_memory_nv"]
        P["nvidia.passes.ttnvgpuir.add_allocate_tensor_memory"]
        Q["nvidia.passes.ttnvgpuir.add_check_matmul_two_cta"]
        R["nvidia.passes.ttnvgpuir.add_proxy_fence_insertion"]
        S["nvidia.passes.ttgpuir.add_to_llvmir"]
        T["nvidia.passes.ttnvgpuir.add_nvgpu_to_llvm"]
        U["nvidia.passes.ttnvgpuir.add_warp_specialize_to_llvm"]
    end
    
    A --> C
    C --> B
    B --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -- "sm90" --> I1
    H -- "sm100" --> I2
    H -- "sm80" --> I3
    I1 --> J
    I2 --> J
    I3 --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
    O --> P
    P --> Q
    Q --> R
    R --> S
    S --> T
    T --> U
```

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:1-716](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:1-208](), [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp:1-111]()

---

## Hopper and Blackwell Core Operations

### Warp Group Dot (WGMMA)
On Hopper (SM90), `ttng.warp_group_dot` leverages the `wgmma` instruction set. 
- **Requirements:** The number of warps must be divisible by 4 for warp-group operations.
- **Precision:** Supports `f16`, `bf16`, `tf32`, `s8`, `e5m2`, and `e4m3` operand types [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:82-95]().
- **Async Execution:** Utilizes `nvgpu.wgmma` to overlap computation with memory transfers [test/Conversion/nvgpu_to_llvm.mlir:40-52]().

### TCGen5 MMA (Blackwell)
Blackwell introduces `ttng.tc_gen5_mma`, targeting the MMAv5 architecture.
- **Tensor Memory (TMEM):** Accumulators are stored in TMEM using `#ttng.tensor_memory_encoding`.
- **Scaled MMA:** `ttng.tc_gen5_mma_scaled` provides hardware acceleration for scaled dot products, particularly for FP4/MX formats.
- **Instruction Descriptor:** The compiler generates a 32-bit `TCGen5InstructionDescriptor` to configure sparsity, data types, and negation for the `tcgen05.mma` PTX instruction.

**Sources:** [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:82-95](), [test/Conversion/nvgpu_to_llvm.mlir:40-52]()

---

## NVIDIA-Specific Passes

### Plan CTA Pass
The **Plan CTA** pass establishes Cooperative Thread Array (CTA) layouts. It is critical for multi-CTA kernels and cluster-scoped operations.

### TMA Lowering (SM90+)
The **TMA Lowering** pass (`TritonNvidiaGPUTMALoweringPass`) converts high-level tensor descriptor operations into TMA-specific instructions.
- **Implementation:** Lowers `tt.descriptor_load`, `tt.descriptor_gather`, `tt.descriptor_store`, `tt.descriptor_reduce`, and `tt.descriptor_scatter` operations into their asynchronous TMA counterparts like `ttng.async_tma_copy_global_to_local`, `ttng.async_tma_gather`, `ttng.async_tma_copy_local_to_global`, `ttng.async_tma_reduce`, and `ttng.async_tma_scatter` [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:64-157]().
- **Descriptor Management:** Manages the creation and encoding of `tensordesc` attributes, including shared memory allocation (`ttg.local_alloc`) and barrier synchronization (`ttng.init_barrier`, `ttng.wait_barrier`, `ttng.inval_barrier`) [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:27-61]().
- **Pipelining TMA Stores:** The `pipelineTMAStores` function in `TMAStoresPipeline.cpp` handles pipelining of TMA store operations within loops, creating asynchronous copies and managing shared memory allocations to overlap computation and memory transfers [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:105-150]().

### Blackwell TMEM Optimizations
- **`add_hoist_tmem_alloc`**: Hoists TMEM allocations out of loops to prevent repeated allocation overhead and maintain persistence of values in TMEM.
- **`add_promote_lhs_to_tmem`**: Moves the LHS operand of a dot operation into TMEM to utilize the higher bandwidth between TMEM and the TCGen5 MMA unit.
- **`add_interleave_tmem`**: Optimizes the scheduling of TMEM accesses to overlap with computation.

### Warp Specialization
NVIDIA targets support automatic warp specialization, where different warp groups within a CTA perform different tasks (e.g., one group for memory loading, another for MMA).
- **`add_warp_specialize`**: Partitions the kernel into specialized regions.
- **`add_optimize_partition_warps`**: Reduces the number of warps assigned to specific partitions to save registers.
- **`ConvertWarpSpecializeToLLVM`**: This pass lowers `ttg.warp_specialize` operations to LLVM IR. It handles barrier allocation and synchronization for warp groups, including dynamic register reallocation to optimize register usage between specialized warp groups [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:129-177](). It also rewrites `ttg.warp_id` operations to be relative to the start of a warp group [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:92-113]().

**Sources:** [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:27-157](), [lib/Dialect/TritonGPU/Transforms/Pipeliner/TMAStoresPipeline.cpp:105-150](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:129-177](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:92-113]()

---

## LLVM Lowering Implementation

### NVGPU-to-LLVM Conversion
The `ConvertNVGPUToLLVM` pass is responsible for lowering operations from the `nvgpu` dialect to LLVM and NVVM IR.
- **Generic Op Lowering:** It uses `NVGPUOpGenericPattern` to convert `nvgpu` operations into `nvvm.inline_asm` calls, allowing direct PTX emission [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:173-182]().
- **Operand Handling:** It unpacks struct operands and converts them to appropriate LLVM types based on constraints, then creates `PTXBuilder::Operand` objects for inline assembly [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:91-132]().
- **PTX Assembly Patching:** The `patchPtxAsm` function handles dynamic values in PTX assembly strings by replacing placeholders with integer attributes from the MLIR operation [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:134-171]().

### Memory Operations
NVIDIA lowering uses `PTXBuilder` to emit specialized instructions for different memory spaces:
- **Shared Memory:** Uses `ldmatrix` and `stmatrix` for efficient vector access.
- **TMEM Access:** Uses `tcgen05.st.sync.aligned` and `tcgen05.ld.sync.aligned`. The `TMemCopyAtom` determines the row/column shape and multicast properties for these accesses.
- **Tensor Memory Base Address:** The `nvg.tensor_memory_base` operation is lowered to allocate and manage tensor memory, using `tcgen05.alloc` and `tcgen05.dealloc` PTX instructions [test/Conversion/nvgpu_to_llvm.mlir:81-88]().

### Synchronization
- **MBarrier:** Implements `ttng.init_barrier` and `ttng.wait_barrier` using PTX `mbarrier` instructions.
- **NVVM Barriers:** Lowers synchronization points to `nvvm.barrier` and `nvvm.elect.sync` for warp-level control flow [test/Conversion/nvgpu_to_llvm.mlir:5-8]().
- **Warp Group Barriers:** `nvg.warp_group_barrier_id` is used to get a unique barrier ID for a warp group, which is then used in `nvvm.barrier` instructions [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:113-117](), [test/Conversion/warp_specialize_to_llvm.mlir:106]().

### Instruction Selection Logic

```mermaid
graph TD
    Op[Dot Operation] --> Cap{Compute Capability}
    Cap -- "80 (Ampere)" --> MMAv2["mma.sync (MMAv2)"]
    Cap -- "90 (Hopper)" --> MMAv3["wgmma.mma_async (MMAv3)"]
    Cap -- "100 (Blackwell)" --> MMAv5["tcgen05.mma (MMAv5)"]
    
    MMAv3 --> Src{Source}
    Src -- "Shared Memory" --> WGMMA_Smem["wgmma.mma_async.b64 (Descriptor)"]
    Src -- "Registers" --> WGMMA_Reg["wgmma.mma_async.b32 (Registers)"]
    
    MMAv5 --> Acc{Accumulator}
    Acc -- "TMEM" --> TCGen5_TMEM["tcgen05.mma.cta_group (TMEM-backed)"]
```

**Sources:** [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:173-182](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:91-132](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:134-171](), [test/Conversion/nvgpu_to_llvm.mlir:81-88](), [test/Conversion/nvgpu_to_llvm.mlir:5-8](), [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:113-117](), [test/Conversion/warp_specialize_to_llvm.mlir:106]()

---

## System Entities and Code Mapping

| System Concept | MLIR Op / Attribute | Implementation File |
|----------------|---------------------|---------------------|
| **TMA Descriptor** | `tt.tensordesc` | [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp]() |
| **Warp Group MMA** | `nvg.wgmma` | [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:99-106]() |
| **Tensor Memory Base Address** | `nvg.tensor_memory_base` | [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:130-137]() |
| **MBarrier** | `ttng.init_barrier`, `ttng.wait_barrier` | [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:49-58]() |
| **TCGen5 MMA** | `ttng.tc_gen5_mma` | (Not explicitly shown in provided files, but implied by Blackwell support) |
| **Warp Specialization** | `ttg.warp_specialize` | [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:131]() |
| **NVGPU to LLVM Pass** | `ConvertNVGPUToLLVM` | [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:23-24]() |
| **TMA Lowering Pass** | `TritonNvidiaGPUTMALoweringPass` | [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:21-22]() |
| **Optimize Descriptor Encoding Pass** | `TritonNvidiaGPUOptimizeDescriptorEncodingPass` | [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp:96-97]()

**Sources:** [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:21-22](), [lib/Dialect/TritonNvidiaGPU/Transforms/TMALowering.cpp:49-58](), [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:99-106](), [third_party/nvidia/include/Dialect/NVGPU/IR/NVGPUOps.td:130-137](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/ConvertWarpSpecializeToLLVM.cpp:131](), [third_party/nvidia/lib/TritonNVIDIAGPUToLLVM/NVGPUToLLVMPass.cpp:23-24](), [lib/Dialect/TritonNvidiaGPU/Transforms/OptimizeDescriptorEncoding.cpp:96-97]()

---

# Page: PTX Assembly and Binary Generation

# PTX Assembly and Binary Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [bin/triton-llvm-opt.cpp](bin/triton-llvm-opt.cpp)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.h](include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.h)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.td](include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.td)
- [lib/Dialect/TritonNvidiaGPU/Transforms/CMakeLists.txt](lib/Dialect/TritonNvidiaGPU/Transforms/CMakeLists.txt)
- [lib/Target/LLVMIR/CMakeLists.txt](lib/Target/LLVMIR/CMakeLists.txt)
- [lib/Target/LLVMIR/LLVMPasses.h](lib/Target/LLVMIR/LLVMPasses.h)
- [python/src/llvm.cc](python/src/llvm.cc)
- [python/test/unit/runtime/test_bindings.py](python/test/unit/runtime/test_bindings.py)
- [third_party/nvidia/backend/compiler.py](third_party/nvidia/backend/compiler.py)
- [third_party/nvidia/triton_nvidia.cc](third_party/nvidia/triton_nvidia.cc)

</details>



## Purpose and Scope

This page documents the final stages of the NVIDIA CUDA compilation pipeline: the translation of LLVM IR to PTX assembly and the subsequent assembly of PTX into executable cubin binaries. This covers the `make_ptx()` and `make_cubin()` methods in the CUDA backend, the invocation of LLVM's code generation machinery, and the `ptxas` assembler integration.

For information about the earlier stages that produce LLVM IR, see [TritonGPU to LLVM Lowering Framework](#5.1). For NVIDIA-specific optimizations applied before reaching LLVM IR, see [NVIDIA-Specific Optimizations and Passes](#5.6.1).

## Compilation Flow Overview

The PTX assembly and binary generation phase consists of two sequential transformations:

```mermaid
graph LR
    A["LLVM IR<br/>(string)"] --> B["make_ptx()"]
    B --> C["PTX Assembly<br/>(string)"]
    C --> D["make_cubin()"]
    D --> E["cubin Binary<br/>(bytes)"]
    
    B --> F["llvm.translate_to_asm()"]
    F --> G["LLVM CodeGen"]
    G --> H["PTX Backend"]
    
    D --> I["ptxas Assembler"]
    I --> J["Optimization"]
    J --> K["Binary Output"]
```

**Diagram: PTX Assembly and Binary Generation Pipeline**

The LLVM IR (produced by the lowering passes) is first translated to PTX assembly text, then assembled into a cubin binary that can be loaded by the CUDA driver.

Sources: [third_party/nvidia/backend/compiler.py:440-543]()

## LLVM IR to PTX Translation

### Translation Process

The `make_ptx()` method orchestrates the translation from LLVM IR to PTX assembly:

```mermaid
graph TB
    A["make_ptx(src, metadata, opt, capability)"] --> B["Determine PTX Version<br/>get_ptx_version_from_options()"]
    B --> C["Determine Target Features<br/>get_features()"]
    C --> D["Call llvm.translate_to_asm()"]
    D --> E["Extract Kernel Name<br/>regex: .visible .entry"]
    E --> F["Post-process PTX<br/>Version & Target Injection"]
    F --> G["Optional: Debug Dump<br/>NVPTX_ENABLE_DUMP"]
    G --> H["Return PTX String"]
    
    D --> I["Python/C++ Binding<br/>python/src/llvm.cc"]
    I --> J["translateLLVMIRToASM()"]
    J --> K["Create TargetMachine"]
    K --> L["Set Module Triple"]
    L --> M["Run LLVM PassManager"]
    M --> N["Emit Assembly"]
```

**Diagram: LLVM IR to PTX Translation Flow**

Sources: [third_party/nvidia/backend/compiler.py:440-464](), [python/src/llvm.cc:327-407]()

### Key Parameters and Configuration

The translation requires several configuration parameters:

| Parameter | Description | Source Function |
|-----------|-------------|-----------------|
| `triple` | Target triple (`nvptx64-nvidia-cuda`) | Hardcoded in `make_ptx()` |
| `proc` | SM architecture (e.g., `sm_80a`) | `sm_arch_from_capability()` |
| `features` | PTX version feature string (e.g., `+ptx86`) | `get_features()` |
| `flags` | LLVM flags (e.g., `nvptx-mad-wide-opt`) | Hardcoded list |
| `enable_fp_fusion` | Enable FP operation fusion | From `CUDAOptions` |

Sources: [third_party/nvidia/backend/compiler.py:440-464]()

### PTX Version Determination

PTX version selection follows a specific algorithm:

```mermaid
graph TB
    A["PTX Version Selection"] --> B{"opt.ptx_version<br/>specified?"}
    B -->|Yes| C["Use Specified Version"]
    B -->|No| D["Get CUDA Version<br/>from ptxas"]
    D --> E["ptx_get_version()"]
    E --> F{"CUDA Version?"}
    F -->|"12.x"| G["Return 80 + minor<br/>(with adjustment)"]
    F -->|"11.x"| H["Return 70 + minor"]
    F -->|"10.x"| I["Return 63 + minor"]
    F -->|"13.x+"| J["Return 90 + offset"]
    
    C --> K["LLVM PTX Cap<br/>min(90, version)"]
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Return +ptxXX feature"]
```

**Diagram: PTX Version Determination Logic**

The LLVM backend is currently capped at PTX 9.0 support [third_party/nvidia/backend/compiler.py:99](). The actual PTX version in the output is adjusted via post-processing.

Sources: [third_party/nvidia/backend/compiler.py:48-95]()

### Code Implementation Details

The `make_ptx()` method implementation:

```python
def make_ptx(self, src, metadata, opt, capability):
    ptx_version = get_ptx_version_from_options(opt, self.target.arch)
    
    triple = 'nvptx64-nvidia-cuda'
    proc = sm_arch_from_capability(capability)
    features = get_features(opt, self.target.arch)
    flags = ["nvptx-mad-wide-opt"]
    ret = llvm.translate_to_asm(src, triple, proc, features, flags, 
                                opt.enable_fp_fusion, False)
```

Key aspects:
- The `isObject` parameter is set to `False` to request assembly text rather than object code.
- The `nvptx-mad-wide-opt` flag enables multiply-add optimizations.
- The returned PTX is then post-processed.

Sources: [third_party/nvidia/backend/compiler.py:440-464]()

## PTX Post-Processing

### Metadata Extraction and Injection

After receiving raw PTX from LLVM, several post-processing steps occur:

```mermaid
graph LR
    A["Raw PTX from LLVM"] --> B["Extract Kernel Name<br/>regex pattern"]
    B --> C["Store in metadata['name']"]
    C --> D["Format PTX Version<br/>XX.Y format"]
    D --> E["Replace .version directive"]
    E --> F["Replace .target directive"]
    F --> G{"Debug Info<br/>Enabled?"}
    G -->|No| H["Strip debug flags"]
    G -->|Yes| I["Keep debug flags"]
    H --> J["Final PTX"]
    I --> J
```

**Diagram: PTX Post-Processing Steps**

Sources: [third_party/nvidia/backend/compiler.py:448-464]()

### Version and Target Rewriting

The PTX version and target SM are injected via regex replacement:

| Directive | Regex Pattern | Replacement |
|-----------|---------------|-------------|
| `.version` | `\.version \d+\.\d+` | `.version {ptx_major}.{ptx_minor}` |
| `.target` | `\.target sm_\d+` | `.target sm_{capability}` |

These replacements ensure the PTX matches the requested target configuration even if LLVM's PTX backend has version limitations.

Sources: [third_party/nvidia/backend/compiler.py:453-455]()

### Debug Information Handling

Debug information is conditionally removed based on compilation flags:

- When `TRITON_DISABLE_LINE_INFO` is not set AND `TRITON_LLVM_EXTRACT_DI_LOCAL_VARIABLES` is not set, the `debug` flag is stripped from PTX to allow `ptxas` optimizations [third_party/nvidia/backend/compiler.py:456-460]().
- When debug flags are preserved, source variable names and types remain available in `cuda-gdb`.

Sources: [third_party/nvidia/backend/compiler.py:456-460]()

## PTX to Cubin Assembly

### Ptxas Invocation

The `make_cubin()` method assembles PTX into cubin binary format using NVIDIA's `ptxas` assembler:

```mermaid
graph TB
    A["make_cubin(src, metadata, opt, capability)"] --> B["Get ptxas Path<br/>get_ptxas(arch)"]
    B --> C["Create Temp Files<br/>.ptx, .log"]
    C --> D["Write PTX to File"]
    D --> E["Build ptxas Command"]
    E --> F["Construct Debug Flags"]
    F --> G["Construct FP Fusion Flags"]
    G --> H["Construct Optimization Flags"]
    H --> I["Add Extra Options"]
    I --> J["Execute ptxas<br/>subprocess.run()"]
    J --> K{"Success?"}
    K -->|Yes| L["Read Binary Output"]
    K -->|No| M["Parse Error Log"]
    M --> N["Raise PTXASError"]
    L --> O["Cleanup Temp Files"]
    N --> P["Include Reproducer"]
    O --> Q["Return cubin bytes"]
    P --> Q
```

**Diagram: PTX to Cubin Assembly Process**

Sources: [third_party/nvidia/backend/compiler.py:466-543]()

### Ptxas Tool Selection

Different versions of `ptxas` are used based on the target architecture:

```python
def get_ptxas(arch: int) -> knobs.NvidiaTool:
    return knobs.nvidia.ptxas_blackwell if arch >= 100 else knobs.nvidia.ptxas
```

Blackwell (SM 100+) requires a specialized `ptxas` version. The tool path is obtained from the `knobs` configuration system.

Sources: [third_party/nvidia/backend/compiler.py:41-42]()

### Command-Line Construction

The `ptxas` command is constructed with multiple option categories:

```mermaid
graph LR
    A["Ptxas Command"] --> B["Base: ptxas path"]
    B --> C["Debug Info Flags"]
    B --> D["FP Fusion Flags"]
    B --> E["Verbosity: -v"]
    B --> F["Optimization Level"]
    B --> G["Register Allocation"]
    B --> H["Extra Options"]
    B --> I["GPU Architecture"]
    B --> J["Input/Output Files"]
    
    C --> C1["-lineinfo<br/>-suppress-debug-info<br/>OR -g"]
    D --> D1["--fmad=false<br/>(if disabled)"]
    F --> F1["--opt-level 0<br/>(if disabled)"]
    G --> G1["--regAllocOptLevel=2<br/>(ptxas 13.x bug fix)"]
    H --> H1["User-specified<br/>ptx_options"]
    I --> I1["--gpu-name=sm_XX"]
```

**Diagram: Ptxas Command-Line Structure**

Sources: [third_party/nvidia/backend/compiler.py:474-500]()

### Debug Information Options

Three debug information modes are supported:

| Mode | Condition | Flags | Purpose |
|------|-----------|-------|---------|
| No debug info | `TRITON_DISABLE_LINE_INFO=1` | `-lineinfo -suppress-debug-info` | Minimal metadata only |
| Line info only | Default | `-lineinfo` | Line numbers for profiling |
| Full debug info | `DISABLE_PTXAS_OPT=1` | `-g` | Complete debug symbols |

Full debug information synthesis (`-g`) is only enabled when `ptxas` optimizations are disabled, as the two are incompatible.

Sources: [third_party/nvidia/backend/compiler.py:474-483]()

### Optimization Control

`ptxas` optimization level can be controlled:

```python
disable_opt = ['--opt-level', '0'] if knobs.nvidia.disable_ptxas_opt else []
```

When `DISABLE_PTXAS_OPT` environment variable is set, `ptxas` runs with `--opt-level 0`, preventing register allocation and instruction scheduling optimizations. This is useful for debugging but produces slower code.

Sources: [third_party/nvidia/backend/compiler.py:488-489]()

### Register Allocation Workaround

A specific workaround is applied for `ptxas` 13.x:

```python
reg_alloc = ['--regAllocOptLevel=2']
```

This flag works around a register allocation bug in `ptxas` version 13.x series. The option is always included in the command line.

Sources: [third_party/nvidia/backend/compiler.py:494-495]()

## Debug Information and LLVM Pass Pipeline

The backend utilizes specialized LLVM passes to generate and preserve debug information throughout the compilation process.

### LLVM Debug Info Passes

The C++ backend initializes several passes specifically for debug information:

- **LLVMDIScopePass**: Adds debug info scopes to `LLVM::LLVMFuncOp` operations. It handles inlined functions by creating `LLVM::DISubprogramAttr` and `LLVM::DICompileUnitAttr` based on the operation's `Location` [lib/Target/LLVMIR/LLVMDIScope.cpp:26-147]().
- **LLVMDILocalVariablePass**: Fuses local variable information into the LLVM IR. It inserts `LLVM::DbgValueOp` (the `llvm.intr.dbg.value` intrinsic) after operations that define values, associating them with `LLVM::DILocalVariableAttr` [lib/Target/LLVMIR/LLVMDILocalVariable.cpp:32-96]().

Sources: [lib/Target/LLVMIR/LLVMDIScope.cpp:26-147](), [lib/Target/LLVMIR/LLVMDILocalVariable.cpp:32-96]()

### MIR Dump and Scheduling DAGs

For advanced hardware-level debugging, Triton supports dumping Machine IR (MIR) and Scheduling DAGs:

- **TRITON_DUMP_MIR**: When this environment variable is set, the compiler dumps MIR content into files, including Scheduling Units (SU) and predecessor/successor info [python/src/llvm.cc:144-153]().
- **Machine Scheduler Control**: The compiler can force LLVM to stop after the machine-scheduler and print DAGs using `ScopedLLVMOptions` for options like `stop-after` and `misched-print-dags` [python/src/llvm.cc:121-128](). The `LLVMOptionSettings` struct manages these options [python/src/llvm.cc:126-159]().
- **TritonDAGScheduler**: Triton can install a custom DAG scheduler, `createTritonDAGScheduler`, which can be configured to use `createBURRListDAGScheduler` if `scheduleForRegisters` is enabled [python/src/llvm.cc:163-170](). This allows for specific scheduling policies, particularly for NVIDIA targets.

Sources: [python/src/llvm.cc:121-170](), [lib/Target/LLVMIR/LLVMDIScope.cpp:26-147](), [lib/Target/LLVMIR/LLVMDILocalVariable.cpp:32-96]()

## Error Handling and Debugging

### PTXASError Exception

When `ptxas` fails, a detailed error report is generated:

```mermaid
graph TB
    A["ptxas Subprocess Fails"] --> B["Read Error Log File"]
    B --> C{"Return Code?"}
    C -->|255| D["Internal Triton PTX<br/>codegen error"]
    C -->|SIGSEGV| E["ptxas raised SIGSEGV"]
    C -->|Other| F["ptxas failed with<br/>error code X"]
    
    D --> G["Format Error Message"]
    E --> G
    F --> G
    
    G --> H["Include ptxas stderr"]
    H --> I["Include Reproducer Command"]
    I --> J["Include Full PTX Source"]
    K["Raise PTXASError"]
    I --> K
```

**Diagram: PTXASError Generation Flow**

The error includes:
- The error classification (internal error, segfault, or other).
- The complete `ptxas` stderr output.
- A reproducer command that can be run standalone.
- The full PTX source that caused the failure.

Sources: [third_party/nvidia/backend/compiler.py:511-537]()

### Debug Output Options

Several environment variables control debug output:

| Environment Variable | Effect | Implementation |
|---------------------|--------|----------------|
| `NVPTX_ENABLE_DUMP` | Dumps generated PTX to stdout | `knobs.nvidia.dump_nvptx` |
| `DISABLE_PTXAS_OPT` | Disables `ptxas` optimizations | `knobs.nvidia.disable_ptxas_opt` |
| `TRITON_DISABLE_LINE_INFO` | Disables line info generation | `knobs.compilation.disable_line_info` |
| `TRITON_LLVM_EXTRACT_DI_LOCAL_VARIABLES` | Keeps variable debug info | `knobs.compilation.dump_ir_extract_di_local_variables` |
| `TRITON_DUMP_PTXAS_LOG` | Dumps `ptxas` verbose output | `knobs.nvidia.dump_ptxas_log` |
| `TRITON_DUMP_MIR` | Dumps LLVM MIR and Sched DAGs | `mlir::triton::tools::getStrEnv("TRITON_DUMP_MIR")` [python/src/llvm.cc:144]() |

Sources: [third_party/nvidia/backend/compiler.py:461-463](), [third_party/nvidia/backend/compiler.py:503-505](), [python/src/llvm.cc:144]()

## Architecture-Specific Considerations

### SM Architecture Suffix

The SM architecture string includes a suffix for certain generations:

```python
def sm_arch_from_capability(capability: int):
    # TODO: Handle non-"a" sms
    suffix = "a" if capability >= 90 else ""
    return f"sm_{capability}{suffix}"
```

Hopper (SM 90) and later architectures use the "a" suffix (e.g., `sm_90a`). This distinguishes different sub-variants of the same SM generation.

Sources: [third_party/nvidia/backend/compiler.py:110-113]()

### Capability-Specific Features

PTX features are determined based on capability:

- Capabilities are passed through to determine PTX version support via `ptx_get_version()`.
- The `get_features()` function translates this to LLVM feature strings (e.g., `+ptx86`).
- LLVM's PTX backend is currently capped at version 9.0 support in the feature string [third_party/nvidia/backend/compiler.py:99]().

Sources: [third_party/nvidia/backend/compiler.py:84-95]()

## Integration with Compilation Pipeline

### Stage Registration

The PTX and cubin stages are registered in the `CUDABackend` compilation pipeline:

```python
def add_stages(self, stages, options, language):
    capability = self._parse_arch(options.arch)
    # ... other stages ...
    stages["ptx"] = lambda src, metadata: self.make_ptx(src, metadata, options, self.target.arch)
    stages["cubin"] = lambda src, metadata: self.make_cubin(src, metadata, options, self.target.arch)
```

These stages are executed sequentially after the LLVM IR stage. The `stages` dictionary allows for intermediate inspection and override via the `ir_override` option.

Sources: [third_party/nvidia/backend/compiler.py:545-557]()

### Cache Hash Contribution

The backend hash includes the `ptxas` version:

```python
@functools.lru_cache()
def hash(self):
    version = get_ptxas_version(self.target.arch)
    return f'{version}-{self.target.arch}'
```

This ensures that changing `ptxas` versions invalidates the cache, preventing binary incompatibilities.

Sources: [third_party/nvidia/backend/compiler.py:558-561]()

---

# Page: AMD HIP Backend

# AMD HIP Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/RegisterTritonDialects.h](bin/RegisterTritonDialects.h)
- [python/test/unit/runtime/test_driver.py](python/test/unit/runtime/test_driver.py)
- [python/triton/_test_runner.py](python/triton/_test_runner.py)
- [python/triton/backends/driver.py](python/triton/backends/driver.py)
- [python/triton/language/math.py](python/triton/language/math.py)
- [python/triton/runtime/driver.py](python/triton/runtime/driver.py)
- [python/triton/tools/build_extern.py](python/triton/tools/build_extern.py)
- [test/Conversion/amd/tritongpu_tdm_stride_order.mlir](test/Conversion/amd/tritongpu_tdm_stride_order.mlir)
- [test/Conversion/amd/tritongpu_tdm_to_llvm.mlir](test/Conversion/amd/tritongpu_tdm_to_llvm.mlir)
- [test/TritonGPU/amd/invalid.mlir](test/TritonGPU/amd/invalid.mlir)
- [third_party/amd/backend/compiler.py](third_party/amd/backend/compiler.py)
- [third_party/amd/backend/driver.c](third_party/amd/backend/driver.c)
- [third_party/amd/backend/driver.py](third_party/amd/backend/driver.py)
- [third_party/amd/include/Dialect/TritonAMDGPU/IR/TritonAMDGPUOps.td](third_party/amd/include/Dialect/TritonAMDGPU/IR/TritonAMDGPUOps.td)
- [third_party/amd/include/TritonAMDGPUToLLVM/Passes.h](third_party/amd/include/TritonAMDGPUToLLVM/Passes.h)
- [third_party/amd/include/TritonAMDGPUToLLVM/Passes.td](third_party/amd/include/TritonAMDGPUToLLVM/Passes.td)
- [third_party/amd/include/TritonAMDGPUTransforms/Passes.h](third_party/amd/include/TritonAMDGPUTransforms/Passes.h)
- [third_party/amd/include/TritonAMDGPUTransforms/Passes.td](third_party/amd/include/TritonAMDGPUTransforms/Passes.td)
- [third_party/amd/lib/Dialect/TritonAMDGPU/IR/Dialect.cpp](third_party/amd/lib/Dialect/TritonAMDGPU/IR/Dialect.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/CMakeLists.txt](third_party/amd/lib/TritonAMDGPUToLLVM/CMakeLists.txt)
- [third_party/amd/lib/TritonAMDGPUToLLVM/PatternTritonGPUOpToLLVM.h](third_party/amd/lib/TritonAMDGPUToLLVM/PatternTritonGPUOpToLLVM.h)
- [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h](third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h)
- [third_party/amd/lib/TritonAMDGPUToLLVM/TensorPtrOpsToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/TensorPtrOpsToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/CMakeLists.txt](third_party/amd/lib/TritonAMDGPUTransforms/CMakeLists.txt)
- [third_party/amd/python/triton_amd.cc](third_party/amd/python/triton_amd.cc)
- [third_party/nvidia/backend/driver.c](third_party/nvidia/backend/driver.c)
- [third_party/nvidia/backend/driver.py](third_party/nvidia/backend/driver.py)

</details>



## Purpose and Scope

The AMD HIP Backend is the compilation pipeline component responsible for translating Triton kernels into executable code for AMD GPUs. This backend handles the complete transformation from Triton's intermediate representations (TTIR and TTGIR) through LLVM IR to AMDGCN assembly and finally to HSACO (Heterogeneous-System Architecture Code Object) binaries that execute on AMD hardware via the ROCm runtime.

This page covers the AMD-specific compilation stages, optimization passes, code generation, and target features.

**Sources**: [third_party/amd/backend/compiler.py:1-179](), [third_party/amd/python/triton_amd.cc:1-136]()

---

## Compilation Pipeline Overview

The AMD backend implements a multi-stage compilation pipeline that progressively lowers and optimizes code from high-level Triton IR to hardware-specific machine code.

**Diagram: AMD Backend Compilation Flow**

```mermaid
graph TB
    Python["Python Kernel<br/>@triton.jit"]
    TTIR["TTIR<br/>(Triton IR)"]
    TTGIR["TTGIR<br/>(TritonGPU IR)"]
    TritonAMDGPU["TritonAMDGPU Dialect"]
    LLVMIR["LLVM IR<br/>(MLIR)"]
    LLVMModule["LLVM Module"]
    AMDGCN["AMDGCN Assembly"]
    HSACO["HSACO Binary"]
    
    Python -->|"make_ttir()"| TTIR
    TTIR -->|"make_ttgir()"| TTGIR
    TTGIR -->|"TritonAMDGPUTransforms"| TritonAMDGPU
    TritonAMDGPU -->|"TritonAMDGPUToLLVM"| LLVMIR
    LLVMIR -->|"to_module()"| LLVMModule
    LLVMModule -->|"make_amdgcn()"| AMDGCN
    AMDGCN -->|"make_hsaco()"| HSACO
    
    subgraph "TTGIR to TritonAMDGPU Passes"
        AccelMatmul["add_accelerate_matmul"]
        OptDot["add_optimize_dot_operands"]
        Pipeline["add_pipeline"]
        BufferOps["add_convert_to_buffer_ops"]
    end
    
    subgraph "TritonAMDGPU to LLVMIR Passes"
        ToLLVM["add_to_llvmir"]
    end
    
    TTGIR --> AccelMatmul
    AccelMatmul --> OptDot
    OptDot --> Pipeline
    Pipeline --> BufferOps
    BufferOps --> TritonAMDGPU
    TritonAMDGPU --> ToLLVM
    ToLLVM --> LLVMIR
```

**Sources**: [third_party/amd/backend/compiler.py:193-448](), [third_party/amd/python/triton_amd.cc:47-136]()

---

## Architecture Support and Target Features

The AMD backend supports multiple GPU architectures across the CDNA (data center) and RDNA (gaming/consumer) product lines.

### Supported Architectures

| Architecture | Example GPUs | Warp Size | Key Features |
|--------------|-------------|-----------|--------------|
| `gfx942` (CDNA3) | MI300A/X | 64 | MFMA, XF32/TF32, Block Pingpong |
| `gfx950` (CDNA4) | MI350 | 64 | MFMA, MXFP (FP4/FP8), Improved AsyncCopy |
| `gfx110x/115x` (RDNA3) | RX 7000 series | 32 | WMMA, In-thread Transpose |
| `gfx1200/1250` (RDNA4) | RX 8000 series | 32 | WMMA, Enhanced async, Coexec Scheduler |

**Architecture Detection and Configuration**:

The backend determines architecture capabilities at initialization via `HIPOptions` ([third_party/amd/backend/compiler.py:69-105]()) and the `HIPBackend` class ([third_party/amd/backend/compiler.py:131-139]()). It uses specific predicates like `is_async_copy_enabled` ([third_party/amd/backend/compiler.py:32-33]()) and `is_pingpong_schedule_enabled` ([third_party/amd/backend/compiler.py:22-24]()) to toggle features.

**Sources**: [third_party/amd/backend/compiler.py:16-57](), [third_party/amd/backend/compiler.py:108-128]()

---

## HIPBackend Class and Options

The `HIPBackend` class ([third_party/amd/backend/compiler.py:131-139]()) is the main entry point for AMD compilation.

**Diagram: HIPBackend Class Structure**

```mermaid
graph TB
    BaseBackend["BaseBackend"]
    HIPBackend["HIPBackend"]
    HIPOptions["HIPOptions<br/>dataclass"]
    
    BaseBackend -->|inherits| HIPBackend
    HIPBackend -->|uses| HIPOptions
    
    subgraph "HIPBackend Methods"
        supports_target["supports_target()"]
        parse_options["parse_options()"]
        pack_metadata["pack_metadata()"]
        get_codegen_implementation["get_codegen_implementation()"]
    end
    
    subgraph "HIPOptions Fields"
        num_warps["num_warps: int"]
        waves_per_eu["waves_per_eu: int"]
        num_stages["num_stages: int"]
        arch["arch: str"]
        supported_fp8["supported_fp8_dtypes"]
        enable_fp_fusion["enable_fp_fusion: bool"]
        schedule_hint["schedule_hint: str"]
        kpack["kpack: int"]
    end
    
    HIPBackend --> supports_target
    HIPBackend --> parse_options
    
    HIPOptions --> num_warps
    HIPOptions --> waves_per_eu
    HIPOptions --> num_stages
    HIPOptions --> arch
```

### HIPOptions Configuration

The `HIPOptions` dataclass ([third_party/amd/backend/compiler.py:69-105]()) encapsulates all compilation parameters. It handles architecture-specific warp sizes (32 for gfx10+, 64 otherwise) and loads default bitcode libraries like `ocml` and `ockl` ([third_party/amd/backend/compiler.py:106-124]()).

**Sources**: [third_party/amd/backend/compiler.py:72-132](), [third_party/amd/backend/compiler.py:150-179]()

---

## TritonAMDGPU Dialect

The `TritonAMDGPUDialect` ([third_party/amd/lib/Dialect/TritonAMDGPU/IR/Dialect.cpp:51]()) is an MLIR dialect specific to AMD GPUs. It introduces operations and attributes that represent AMD-specific hardware features and optimizations. This dialect acts as an intermediate representation between the generic TritonGPU dialect and the final LLVM IR, allowing for fine-grained control over AMD hardware.

Key operations and attributes include:
- **`amdgpu.extract_slice`**: An operation for extracting a slice of a tensor in registers, designed to work on logical tensors and avoid complex layout reinterpretation ([third_party/amd/include/Dialect/TritonAMDGPU/IR/TritonAMDGPUOps.td:60-151]()).
- **TDM-related operations**: Operations for managing shared memory access, including `tdm_load` and `tdm_store`, which handle data movement with specific layout constraints and partitioning ([third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:1-158]()).
- **Attributes for layouts**: Custom attributes like `AMDMfmaEncodingAttr` and `AMDWmmaEncodingAttr` are used to describe layouts optimized for MFMA/WMMA instructions.

**Sources**: [third_party/amd/lib/Dialect/TritonAMDGPU/IR/Dialect.cpp:51-63](), [third_party/amd/include/Dialect/TritonAMDGPU/IR/TritonAMDGPUOps.td:48-151]()

---

## TTGIR Pass Pipeline

The AMD backend applies architecture-specific optimization passes at the TTGIR (GPU-specific) level, registered in `triton_amd.cc` ([third_party/amd/python/triton_amd.cc:49-136]()). These passes transform the generic TritonGPU IR into the `TritonAMDGPU` dialect, preparing it for AMD-specific lowering.

**Diagram: TTGIR Transformation Pipeline**

```mermaid
graph TB
    InputTTGIR["Input TTGIR"]
    
    subgraph "TTGIR Passes (triton_amd.cc)"
        AccelMatmul["add_accelerate_matmul<br/>MFMA/WMMA selection"]
        OptimizeEpilogue["add_optimize_epilogue<br/>Direct register store"]
        OptimizeDotOps["add_optimize_dot_operands<br/>Layout optimization"]
        HoistLayout["add_hoist_layout_conversions<br/>LICM for layouts"]
        SinkLayout["add_sink_layout_conversions<br/>Reduce shared memory"]
        PrepareIfCombining["add_prepare_if_combining<br/>Enable if combining"]
        CanonicalizePointers["add_canonicalize_pointers<br/>BasePtr, offset pairs"]
        MoveUpPrologueLoads["add_move_up_prologue_loads<br/>Prefetching"]
        ScheduleLoops["add_schedule_loops<br/>Software pipelining prep"]
        Pipeline["add_pipeline<br/>LDS allocation & async copy"]
        BufferOps["add_convert_to_buffer_ops<br/>Hardware buffer usage"]
        OptimizeBufferPtr["add_optimize_buffer_op_ptr<br/>Buffer pointer optimization"]
        InThreadTranspose["add_in_thread_transpose<br/>Register-level transpose"]
        WarpPipeline["add_warp_pipeline<br/>Warp-level pipelining"]
        CoalesceAsyncCopy["add_coalesce_async_copy<br/>Async copy optimization"]
        UpdateAsyncWaitCount["add_update_async_wait_count<br/>Async wait management"]
        OptimizeDescriptorEncoding["add_optimize_descriptor_encoding<br/>TDM descriptor optimization"]
        FpSanitizer["add_fp_sanitizer<br/>Floating-point sanitizer"]
        ConSanCaptures["add_prepare_consan_captures<br/>Concurrency sanitizer"]
    end
    
    OutputTritonAMDGPU["Output TritonAMDGPU Dialect"]
    
    InputTTGIR --> AccelMatmul
    AccelMatmul --> OptimizeEpilogue
    OptimizeEpilogue --> OptimizeDotOps
    OptimizeDotOps --> HoistLayout
    HoistLayout --> SinkLayout
    SinkLayout --> PrepareIfCombining
    PrepareIfCombining --> CanonicalizePointers
    CanonicalizePointers --> MoveUpPrologueLoads
    MoveUpPrologueLoads --> ScheduleLoops
    ScheduleLoops --> Pipeline
    Pipeline --> BufferOps
    BufferOps --> OptimizeBufferPtr
    OptimizeBufferPtr --> InThreadTranspose
    InThreadTranspose --> WarpPipeline
    WarpPipeline --> CoalesceAsyncCopy
    CoalesceAsyncCopy --> UpdateAsyncWaitCount
    UpdateAsyncWaitCount --> OptimizeDescriptorEncoding
    OptimizeDescriptorEncoding --> FpSanitizer
    FpSanitizer --> ConSanCaptures
    ConSanCaptures --> OutputTritonAMDGPU
```

**Sources**: [third_party/amd/python/triton_amd.cc:47-148](), [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:1-200]()

---

## Key AMD-Specific Optimization Passes

For deep technical details on these passes, see the child pages.

### [AMD-Specific Optimizations and Passes](#5.7.1)
- **AccelerateMatmul**: Selects optimal matrix multiplication instructions (MFMA for CDNA, WMMA for RDNA) based on target architecture ([third_party/amd/include/TritonAMDGPUTransforms/Passes.td:41-62]()).
- **Pipelining**: Overlaps computation with memory transfers using `TritonAMDGPUPipeline` and `TritonAMDGPUScheduleLoops` ([third_party/amd/include/TritonAMDGPUTransforms/Passes.td:6-39]()).
- **Block Pingpong**: Interleaves instructions from multiple warps to maximize matrix core utilization on CDNA3/4 ([third_party/amd/python/triton_amd.cc:123-124]()).
- **LDS Optimization**: Manages Local Data Share (shared memory) allocation and access via `AllocateAMDGPUSharedMemoryPass` ([third_party/amd/python/triton_amd.cc:67-69]()).
- **Pointer Canonicalization**: Rewrites pointers to a `<basePtr, offset>` pair, pushing constant arithmetic to scalar base pointers and vector arithmetic to vector offsets ([third_party/amd/include/TritonAMDGPUTransforms/Passes.td:115-156]()).
- **In-Thread Transpose**: Optimizes register layouts for matrix operations without using shared memory ([third_party/amd/include/TritonAMDGPUTransforms/Passes.td:214-221]()).

### [AMD Load/Store and Memory Operations](#5.7.2)
- **Buffer Operations**: Converts `tt.load/store` to AMD-specific buffer intrinsics using `TritonAMDGPUConvertToBufferOps` ([third_party/amd/include/TritonAMDGPUTransforms/Passes.td:169-185]()).
- **Direct-to-LDS Async Copy**: Implements async copies that bypass registers to load data directly into shared memory ([third_party/amd/include/TritonAMDGPUTransforms/Passes.td:23-39]()).
- **TDM (Tensor Descriptor Memory)**: Utilizes tensor descriptor memory for efficient data movement, especially for gather/scatter operations, with careful consideration for shared memory layout and partitioning ([third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:1-158]()).
- **Resource Descriptors**: Manages the 128-bit TDM and buffer descriptors used by hardware ([third_party/amd/backend/driver.c:115-212]()).

### [Shuffle and Warp Reduction on AMD](#5.7.3)
- **DPP and Permlane**: Uses Data Parallel Primitives and permlane instructions for efficient cross-lane data exchange.
- **Warp ID/Target Features**: Leverages hardware features for identifying warps and targeting specific lanes for communication.
- **Builtin Function Lowering**: Lowers Triton's built-in functions to AMD-specific intrinsics for warp-level operations.

---

## LLVM IR Lowering and Binary Generation

The final stages of the pipeline involve lowering to LLVM IR and assembling the binary.

### TritonAMDGPUToLLVM Lowering

The `ConvertTritonAMDGPUToLLVM` pass ([third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:74-80]()) handles the conversion of TritonAMDGPU operations to the LLVM dialect, incorporating `ROCDL` intrinsics for hardware-specific functionality. It also manages shared memory allocation and synchronization via `ModuleAllocation` and `ModuleMembarAnalysis` ([third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:104-116]()). This pass registers various patterns for converting different TritonGPU and TritonAMDGPU operations to LLVM, including layout conversions, dot operations, and elementwise operations ([third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:156-164]()).

**Sources**: [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:74-180](), [third_party/amd/lib/TritonAMDGPUToLLVM/CMakeLists.txt:1-48]()

### Binary Production (HSACO)

The backend produces `hsaco` (HIP Shared Assembly Code Object) files ([third_party/amd/backend/compiler.py:149]()). The driver utility in `third_party/amd/backend/driver.py` and `third_party/amd/backend/driver.c` provides the low-level interface to the ROCm runtime for loading these binaries and launching kernels. The `_get_path_to_hip_runtime_dylib` function in `driver.py` is responsible for locating the `libamdhip64.so` library, which is essential for interacting with the HIP runtime ([third_party/amd/backend/driver.py:70-172]()).

**Sources**: [third_party/amd/backend/compiler.py:149](), [third_party/amd/backend/driver.py:1-181](), [third_party/amd/backend/driver.c:1-111]()

---

# Page: AMD-Specific Optimizations and Passes

# AMD-Specific Optimizations and Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/Conversion/amd/ds_transpose.mlir](test/Conversion/amd/ds_transpose.mlir)
- [test/Conversion/amd/tritongpu_wmma_dot_scaled_to_llvm.mlir](test/Conversion/amd/tritongpu_wmma_dot_scaled_to_llvm.mlir)
- [test/Conversion/amd/tritongpu_wmma_dot_to_llvm.mlir](test/Conversion/amd/tritongpu_wmma_dot_to_llvm.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-mfma-gfx950.mlir](test/TritonGPU/amd/accelerate-amd-matmul-mfma-gfx950.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-mfma.mlir](test/TritonGPU/amd/accelerate-amd-matmul-mfma.mlir)
- [test/TritonGPU/amd/amd-block-pingpong-asyncmark-multi-token.mlir](test/TritonGPU/amd/amd-block-pingpong-asyncmark-multi-token.mlir)
- [test/TritonGPU/amd/amd-block-pingpong-chained-dots.mlir](test/TritonGPU/amd/amd-block-pingpong-chained-dots.mlir)
- [test/TritonGPU/amd/amd-block-pingpong.mlir](test/TritonGPU/amd/amd-block-pingpong.mlir)
- [test/TritonGPU/amd/amd-canonicalize-pointers-different-bases.mlir](test/TritonGPU/amd/amd-canonicalize-pointers-different-bases.mlir)
- [test/TritonGPU/amd/amd-canonicalize-pointers-dont-run-mlir-canonicalizer.mlir](test/TritonGPU/amd/amd-canonicalize-pointers-dont-run-mlir-canonicalizer.mlir)
- [test/TritonGPU/amd/amd-canonicalize-pointers-no-large-tensor.mlir](test/TritonGPU/amd/amd-canonicalize-pointers-no-large-tensor.mlir)
- [test/TritonGPU/amd/amd-canonicalize-pointers.mlir](test/TritonGPU/amd/amd-canonicalize-pointers.mlir)
- [test/TritonGPU/amd/amd-fold-true-cmpi.mlir](test/TritonGPU/amd/amd-fold-true-cmpi.mlir)
- [test/TritonGPU/amd/amd-optimize-descriptor-encoding.mlir](test/TritonGPU/amd/amd-optimize-descriptor-encoding.mlir)
- [test/TritonGPU/amd/amd-pid-bounds.mlir](test/TritonGPU/amd/amd-pid-bounds.mlir)
- [test/TritonGPU/amd/amd-pipeline-asyncmark-wait-num.mlir](test/TritonGPU/amd/amd-pipeline-asyncmark-wait-num.mlir)
- [test/TritonGPU/amd/amd-pipeline-chained-dots.mlir](test/TritonGPU/amd/amd-pipeline-chained-dots.mlir)
- [test/TritonGPU/amd/amd-pipeline-padded-layout-gfx1250.mlir](test/TritonGPU/amd/amd-pipeline-padded-layout-gfx1250.mlir)
- [test/TritonGPU/amd/amd-pipeline-tdm.mlir](test/TritonGPU/amd/amd-pipeline-tdm.mlir)
- [test/TritonGPU/amd/amd-range-analysis.mlir](test/TritonGPU/amd/amd-range-analysis.mlir)
- [test/TritonGPU/amd/amd-update-async-wait-count-asyncmark.mlir](test/TritonGPU/amd/amd-update-async-wait-count-asyncmark.mlir)
- [test/TritonGPU/invalid-attributes.mlir](test/TritonGPU/invalid-attributes.mlir)
- [test/TritonGPU/loop-pipeline-combine-waits.mlir](test/TritonGPU/loop-pipeline-combine-waits.mlir)
- [test/lib/Proton/CMakeLists.txt](test/lib/Proton/CMakeLists.txt)
- [third_party/amd/include/Analysis/RangeAnalysis.h](third_party/amd/include/Analysis/RangeAnalysis.h)
- [third_party/amd/include/TritonAMDGPUTransforms/MfmaGroup.h](third_party/amd/include/TritonAMDGPUTransforms/MfmaGroup.h)
- [third_party/amd/include/TritonAMDGPUTransforms/WmmaGroup.h](third_party/amd/include/TritonAMDGPUTransforms/WmmaGroup.h)
- [third_party/amd/lib/Analysis/CMakeLists.txt](third_party/amd/lib/Analysis/CMakeLists.txt)
- [third_party/amd/lib/Analysis/RangeAnalysis.cpp](third_party/amd/lib/Analysis/RangeAnalysis.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/DotOpToLLVM/MFMA.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/DotOpToLLVM/MFMA.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/DotOpToLLVM/WMMA.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/DotOpToLLVM/WMMA.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp](third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp](third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp](third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToTensorOps.cpp](third_party/amd/lib/TritonAMDGPUTransforms/ConvertToTensorOps.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/FoldTrueCmpIOp.cpp](third_party/amd/lib/TritonAMDGPUTransforms/FoldTrueCmpIOp.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/LowerLoops.cpp](third_party/amd/lib/TritonAMDGPUTransforms/LowerLoops.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/MfmaGroup.cpp](third_party/amd/lib/TritonAMDGPUTransforms/MfmaGroup.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/Pipeline.cpp](third_party/amd/lib/TritonAMDGPUTransforms/Pipeline.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/PipelineUtility.h](third_party/amd/lib/TritonAMDGPUTransforms/PipelineUtility.h)
- [third_party/amd/lib/TritonAMDGPUTransforms/ScheduleLoops.cpp](third_party/amd/lib/TritonAMDGPUTransforms/ScheduleLoops.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/Utility.cpp](third_party/amd/lib/TritonAMDGPUTransforms/Utility.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/Utility.h](third_party/amd/lib/TritonAMDGPUTransforms/Utility.h)
- [third_party/amd/lib/TritonAMDGPUTransforms/WmmaGroup.cpp](third_party/amd/lib/TritonAMDGPUTransforms/WmmaGroup.cpp)
- [third_party/amd/test/lib/Analysis/CMakeLists.txt](third_party/amd/test/lib/Analysis/CMakeLists.txt)
- [third_party/amd/test/lib/Analysis/TestAMDRangeAnalysis.cpp](third_party/amd/test/lib/Analysis/TestAMDRangeAnalysis.cpp)

</details>



## Purpose and Scope

This page documents the AMD-specific compiler passes and optimizations in the Triton compiler backend for AMD GPUs. These passes operate on TritonGPU IR (TTGIR) and during lowering to LLVM IR, targeting CDNA (MI200/MI300 series) and RDNA (RX 7000/8000 series) architectures.

For general backend compilation and code generation concepts, see [Backend Compilation and Code Generation](). For AMD-specific memory operations like buffer loads/stores and LDS operations, see [AMD Load/Store and Memory Operations](). For AMD shuffle and reduction implementations, see [Shuffle and Warp Reduction on AMD]().

**Sources:** [third_party/amd/backend/compiler.py:1-134](), [third_party/amd/python/triton_amd.cc:47-136]()

---

## Pass Organization and Pipeline

AMD-specific passes are organized into two main stages in the compilation pipeline:

1.  **TTGIR Transformation Passes** - Operate on `TritonGPU` dialect before lowering to LLVM.
2.  **LLVMIR Conversion Passes** - Handle AMD-specific lowering and LLVM-level transformations.

### TTGIR Pass Pipeline

The following diagram maps the high-level pass sequence to the specific C++ registration names found in the backend.

```mermaid
graph TB
    subgraph "Early Layout Optimization"
        P1["ttgpuir.add_coalesce"]
        P2["ttgpuir.add_f32_dot_tc"]
        P3["ttgpuir.add_remove_layout_conversions"]
    end

    subgraph "AMD Matmul Acceleration"
        A1["add_accelerate_matmul"]
        A2["add_optimize_epilogue"]
        A3["add_optimize_dot_operands"]
    end

    subgraph "AMD Layout Management"
        L1["add_hoist_layout_conversions"]
        L2["add_sink_layout_conversions"]
        L3["add_in_thread_transpose"]
    end

    subgraph "AMD Pipelining"
        S1["add_schedule_loops"]
        S2["add_pipeline"]
        S3["add_coalesce_async_copy"]
        S4["add_block_pingpong"]
    end

    subgraph "AMD Memory Operations"
        M1["add_canonicalize_pointers"]
        M2["add_convert_to_buffer_ops"]
        M3["add_convert_to_tensor_ops"]
    end

    P1 --> P2
    P2 --> P3
    P3 --> A1
    A1 --> A2
    A2 --> A3
    A3 --> L1
    L1 --> L2
    L2 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> M3
    M3 --> L3
    L3 --> S4
    S4 --> M1
    M1 --> M2
```

**Sources:** [third_party/amd/python/triton_amd.cc:68-131](), [third_party/amd/backend/compiler.py:212-273]()

### LLVMIR Lowering Pass Pipeline

```mermaid
graph TB
    subgraph "Pre-Lowering AMD Passes"
        L1["add_update_async_wait_count"]
        L2["add_warp_pipeline_conversion"]
    end

    subgraph "Memory Allocation"
        L3["add_allocate_shared_memory"]
    end

    subgraph "Main AMD Lowering"
        L4["add_to_llvmir"]
        L5["add_warp_specialize_to_llvm"]
    end

    subgraph "Builtin Functions"
        L7["add_builtin_func_to_llvmir"]
    end

    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> L7
```

**Sources:** [third_party/amd/python/triton_amd.cc:49-135](), [third_party/amd/backend/compiler.py:297-361]()

---

## Matrix Multiplication Acceleration Passes

### TritonAMDGPUAccelerateMatmul

**Purpose:** Select and configure optimal matrix instruction layouts for AMD matrix cores (MFMA for CDNA, WMMA for RDNA).

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp]()

**Key Functions:**
- `getMfmaVersion(ISAFamily isaFamily)`: Returns 1-4 based on CDNA generation [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:36-50]().
- `getWmmaVersion(ISAFamily isaFamily)`: Returns 1-3 for RDNA3/4 and GFX1250 [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:52-65]().
- `planWarps()`: Determines the 2D grid of warps for a given `dot` operation to minimize reduction overhead. It handles chained dots (like Flash Attention) by setting `warpsPerCTA` to `{numWarps, 1}` for head dots [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:106-167]().
- `chooseMfmaInstruction()`: Selects the hardware-specific MFMA intrinsic based on input types and shapes, supporting OCP and UZ fp8 variants [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:172-230]().

**Sources:** [third_party/amd/lib/TritonAMDGPUTransforms/AccelerateAMDMatmul.cpp:36-230](), [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:41-62]()

### TritonAMDGPUOptimizeDotOperands

**Purpose:** Optimize shared memory usage and layout for matrix multiplication operands, including handling of `DotOperandEncodingAttr`.

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/OptimizeDotOperands.cpp]() (Referenced in [third_party/amd/python/triton_amd.cc:78-80]())

**Sources:** [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:301-316](), [third_party/amd/python/triton_amd.cc:78-80]()

### TritonAMDGPUOptimizeEpilogue

**Purpose:** Store dot operation accumulators directly to global memory without roundtripping through shared memory (LDS).

**Sources:** [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:64-72](), [third_party/amd/python/triton_amd.cc:71-72]()

---

## Pipelining and Scheduling Passes

### TritonAMDGPUScheduleLoops

**Purpose:** Generate software pipelining schedules for loops. This pass identifies operations that can be moved across loop iterations to hide latency.

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/ScheduleLoops.cpp]()

**Sources:** [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:6-21](), [third_party/amd/python/triton_amd.cc:113-114]()

### TritonAMDGPUPipeline

**Purpose:** Expand loops using the schedule generated by `ScheduleLoops`. It handles LDS buffer allocation and converts global loads to asynchronous copies where supported (e.g., `gfx950`, `gfx1250`).

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/Pipeline.cpp]()

**Sources:** [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:23-39](), [third_party/amd/python/triton_amd.cc:115-116](), [third_party/amd/backend/compiler.py:32-33]()

### TritonAMDGPUBlockPingpong

**Purpose:** Interleaves the execution of two warps on each SIMD unit by grouping instructions into "Dot" and "Memory" clusters. This is specifically enabled for `gfx942` and `gfx950` architectures.

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp]()

**Mechanism:**
- Inserts `rocdl.s.setprio` to control warp priority (0/1) within a SIMD [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp:94-103]().
- Uses `amdgpu-synchronize-as` local fences via `createLocalMMRAFence` to synchronize warps [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp:33-41]().
- Prevents warps from entering the dot cluster while another warp is busy to maintain the ping-pong pattern [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp:97-101]().

**Sources:** [third_party/amd/lib/TritonAMDGPUTransforms/BlockPingpong.cpp:31-103](), [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:187-204](), [third_party/amd/backend/compiler.py:22-24]()

---

## Memory Operation Passes

### TritonAMDGPUCanonicalizePointers

**Purpose:** Rewrites pointers as a `<basePtr, offset>` pair to isolate uniform and non-uniform updates. This pass is critical for revealing base pointers for buffer-op optimization.

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp]()

**Logic:**
- Associative updates to pointers are tracked in a `FatPtr` structure containing a scalar `basePtr` and a tensor `offset` [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp:59-64]().
- Uniform updates (scalar) are added to the `basePtr`, while non-uniform updates (tensor) are added to the `offset` [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp:66-76]().
- Handles "small-tensors" (<= 2GB) specially by using the `tt.pointer_range=32` attribute to allow 32-bit offset optimizations [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp:99-151]().

**Sources:** [third_party/amd/lib/TritonAMDGPUTransforms/CanonicalizePointers.cpp:48-153](), [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:114-155]()

### TritonAMDGPUConvertToBufferOps

**Purpose:** Converts standard memory operations to AMD-specific buffer instructions (e.g., `llvm.amdgcn.raw.buffer.load`).

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp]()

**Safety Checks:**
- Uses `DataFlowSolver` and `IntegerValueRangeLattice` to verify if the byte offset is within the 2GB limit for 32-bit buffer offsets [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:58-110]().
- Checks for the `tt.pointer_range=32` attribute on function arguments using `isFuncArgWith32bitPtrRange` [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:112-130]().
- If the offset is `i64` but proven safe, it inserts `arith.trunci` to convert it to `i32` via `truncateOffsetToI32` [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:178-189]().

**Sources:** [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:41-189](), [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:169-185]()

---

## LLVM Lowering and Code Generation

### TritonAMDGPUToLLVM

**Purpose:** The final conversion pass from TTGIR to the LLVM dialect, incorporating AMD-specific patterns for layouts and intrinsics.

**Implementation:** [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp]()

**Data Flow:**
1.  **Type Conversion**: Uses `TritonAMDGPUToLLVMTypeConverter` to map Triton types to LLVM types [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:101]().
2.  **Allocation Analysis**: Runs `AMDAllocationAnalysis` to determine LDS requirements [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:105-109]().
3.  **Membar Insertion**: `ModuleMembarAnalysis` determines where synchronization barriers are required based on LDS usage [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:114-116]().
4.  **Pattern Application**: Applies patterns for Layout Conversion, Dot operations (MFMA/WMMA), and Memory operations [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:166-185]().

**Sources:** [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp:78-200](), [third_party/amd/python/triton_amd.cc:49-52]()

### LDS Optimization (ds_read_tr)

**Purpose:** Lowers transpose operations in shared memory to hardware-accelerated `ds_read_tr` instructions on GFX1250 and CDNA4.

**Implementation:** [third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp]()

**Key Functions:**
- `createDsReadTr()`: Generates calls to `llvm.amdgcn.ds.load.tr*` or `ROCDL::ds_read_tr*` based on the target ISA [third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:35-80]().
- `lowerDsReadTr()`: Maps logical layouts to the hardware-specific bijective linear map required by the `ds_read_tr` instruction [third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:106-160]().

**Sources:** [third_party/amd/lib/TritonAMDGPUToLLVM/MemoryOpToLLVM.cpp:33-160]()

---

## Range Analysis

**Purpose:** The `TritonAMDGPUIRRangeAnalysis` pass performs dataflow analysis to determine the possible integer value ranges for SSA values. This information is crucial for various optimizations, such as proving the safety of 32-bit pointer offsets for buffer operations.

**Implementation:** [third_party/amd/lib/Analysis/RangeAnalysis.cpp]()

**Mechanism:**
- It extends MLIR's dataflow framework, specifically `DataFlowSolver` and `IntegerRangeAnalysis`, to Triton-specific operations.
- It tracks `ConstantIntRanges` for `arith` operations, `tt.get_program_id`, `tt.get_num_programs`, `tt.make_range`, `tt.addptr`, and `tt.gather` [third_party/amd/lib/Analysis/RangeAnalysis.cpp:102-156]().
- `llvm.intr.assume` operations are used to refine value ranges based on explicit assumptions in the IR [third_party/amd/lib/Analysis/RangeAnalysis.cpp:42-57]().
- The analysis considers loop-invariant values and loop-carried arguments within `scf.for` loops to accurately propagate ranges across iterations [third_party/amd/lib/TritonAMDGPUTransforms/Utility.cpp:86-112]().

**Sources:** [third_party/amd/lib/Analysis/RangeAnalysis.cpp:1-156](), [third_party/amd/include/Analysis/RangeAnalysis.h](), [third_party/amd/lib/TritonAMDGPUTransforms/Utility.cpp:86-112]()

---

## In-Thread Transpose

**Purpose:** The `TritonAMDGPUInThreadTranspose` pass optimizes transpose operations by performing them directly within threads, avoiding shared memory roundtrips when possible. This is particularly beneficial for certain layouts and data types.

**Implementation:** [third_party/amd/lib/TritonAMDGPUTransforms/InThreadTranspose.cpp]()

**Mechanism:**
- This pass identifies `ttg.convert_layout` operations that represent a transpose and attempts to replace them with in-thread register-level permutations.
- It leverages the `LinearLayout` system to determine if a transpose can be efficiently performed without shared memory.
- The pass is enabled for specific architectures and configurations where in-thread transposes are advantageous.

**Sources:** [third_party/amd/include/TritonAMDGPUTransforms/Passes.td:206-221](), [third_party/amd/python/triton_amd.cc:120-121]()

---

## Architecture-Specific Feature Mapping

The following diagram bridges architecture-specific configurations to the code entities that handle them.

```mermaid
graph LR
    subgraph "Hardware Targets"
        G942["gfx942 (CDNA3)"]
        G950["gfx950 (CDNA4)"]
        G1250["gfx1250 (RDNA4?)"]
    end

    subgraph "Optimization Controls"
        PP["is_pingpong_schedule_enabled"]
        AC["is_async_copy_enabled"]
        TT["is_in_thread_transpose_enabled"]
        CS["is_coexec_scheduler_enabled"]
    end

    subgraph "Pass Implementation"
        BP["TritonAMDGPUBlockPingpong"]
        PL["TritonAMDGPUPipeline"]
        IT["TritonAMDGPUInThreadTranspose"]
        SL["TritonAMDGPUScheduleLoops"]
    end

    G942 --> PP
    G942 --> TT
    G950 --> AC
    G950 --> PP
    G1250 --> AC
    G1250 --> CS

    PP --> BP
    AC --> PL
    TT --> IT
    CS --> SL
```

**Sources:** [third_party/amd/backend/compiler.py:22-45](), [third_party/amd/python/triton_amd.cc:101-131]()

---

# Page: AMD Load/Store and Memory Operations

# AMD Load/Store and Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/IR/Traits.h](include/triton/Dialect/TritonGPU/IR/Traits.h)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrBase.td](include/triton/Dialect/TritonGPU/IR/TritonGPUAttrBase.td)
- [lib/Dialect/TritonGPU/IR/Traits.cpp](lib/Dialect/TritonGPU/IR/Traits.cpp)
- [test/Conversion/amd/amdgpu_membar.mlir](test/Conversion/amd/amdgpu_membar.mlir)
- [test/Conversion/amd/async-ops-alias-scopes.mlir](test/Conversion/amd/async-ops-alias-scopes.mlir)
- [test/Conversion/amd/async_ops_to_llvm.mlir](test/Conversion/amd/async_ops_to_llvm.mlir)
- [test/Conversion/amd/async_ops_to_llvm_invalid.mlir](test/Conversion/amd/async_ops_to_llvm_invalid.mlir)
- [test/Conversion/amd/buffer_load_store.mlir](test/Conversion/amd/buffer_load_store.mlir)
- [test/Conversion/amd/buffer_load_to_local_to_llvm.mlir](test/Conversion/amd/buffer_load_to_local_to_llvm.mlir)
- [test/Conversion/amd/in_thread_transpose.mlir](test/Conversion/amd/in_thread_transpose.mlir)
- [test/Conversion/amd/invalid_async_ops_to_lllvm.mlir](test/Conversion/amd/invalid_async_ops_to_lllvm.mlir)
- [test/Conversion/amd/invalid_concat_op.mlir](test/Conversion/amd/invalid_concat_op.mlir)
- [test/Conversion/amd/invalid_extractslice_to_llvm.mlir](test/Conversion/amd/invalid_extractslice_to_llvm.mlir)
- [test/TritonGPU/amd/amd-canonicalize-extract-slice.mlir](test/TritonGPU/amd/amd-canonicalize-extract-slice.mlir)
- [test/TritonGPU/amd/amd-coalesce-async-copy.mlir](test/TritonGPU/amd/amd-coalesce-async-copy.mlir)
- [test/TritonGPU/amd/amd-concat-op.mlir](test/TritonGPU/amd/amd-concat-op.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops-small-tensor.mlir](test/TritonGPU/amd/amd-convert-buffer-ops-small-tensor.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops.mlir](test/TritonGPU/amd/amd-convert-buffer-ops.mlir)
- [test/TritonGPU/amd/amd-extractslice-op.mlir](test/TritonGPU/amd/amd-extractslice-op.mlir)
- [test/TritonGPU/amd/amd-pipeline-shared-layout-async-copy-gfx9.mlir](test/TritonGPU/amd/amd-pipeline-shared-layout-async-copy-gfx9.mlir)
- [test/TritonGPU/amd/amd-update-async-wait-count-without-token.mlir](test/TritonGPU/amd/amd-update-async-wait-count-without-token.mlir)
- [test/TritonGPU/amd/amd-update-async-wait-count.mlir](test/TritonGPU/amd/amd-update-async-wait-count.mlir)
- [test/TritonGPU/amd/in-thread-transpose.mlir](test/TritonGPU/amd/in-thread-transpose.mlir)
- [third_party/amd/include/TritonAMDGPUToLLVM/MembarUtility.h](third_party/amd/include/TritonAMDGPUToLLVM/MembarUtility.h)
- [third_party/amd/include/TritonAMDGPUToLLVM/PatternTritonAMDGPUToLLVM.h](third_party/amd/include/TritonAMDGPUToLLVM/PatternTritonAMDGPUToLLVM.h)
- [third_party/amd/include/Utils/Utility.h](third_party/amd/include/Utils/Utility.h)
- [third_party/amd/lib/TritonAMDGPUDialectToLLVM/CMakeLists.txt](third_party/amd/lib/TritonAMDGPUDialectToLLVM/CMakeLists.txt)
- [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ConcatOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUDialectToLLVM/ConcatOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ExtractSliceOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUDialectToLLVM/ExtractSliceOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUDialectToLLVM/TritonAMDGPUToLLVMPatterns.cpp](third_party/amd/lib/TritonAMDGPUDialectToLLVM/TritonAMDGPUToLLVMPatterns.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.h](third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.h)
- [third_party/amd/lib/TritonAMDGPUToLLVM/HistogramOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/HistogramOpToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/MembarUtility.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/MembarUtility.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/CoalesceAsyncCopy.cpp](third_party/amd/lib/TritonAMDGPUTransforms/CoalesceAsyncCopy.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp](third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/InThreadTranspose.cpp](third_party/amd/lib/TritonAMDGPUTransforms/InThreadTranspose.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp](third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp)
- [third_party/amd/python/test/conftest.py](third_party/amd/python/test/conftest.py)
- [third_party/amd/python/test/test_extract_slice_concat_op.py](third_party/amd/python/test/test_extract_slice_concat_op.py)
- [third_party/amd/test/lib/Analysis/TestAMDGPUMembar.cpp](third_party/amd/test/lib/Analysis/TestAMDGPUMembar.cpp)

</details>



This page documents the AMD-specific implementation of memory load and store operations during the LLVM lowering phase. It covers regular pointer-based memory operations, AMD buffer operations using resource descriptors, direct-to-LDS (Local Data Share) optimizations, and the specialized Tensor Data Mover (TDM) system for GFX1250.

For NVIDIA-specific memory operations, see [5.6.2](). For general memory operation lowering framework, see [5.2](). For AMD-specific shuffle and warp operations, see [5.7.3]().

## Overview

AMD memory operations in Triton are lowered through several specialized patterns in the `TritonAMDGPUToLLVM` conversion pass. The implementation handles:

- **Standard loads/stores**: Pointer-based global memory access with predication and cache modifiers [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:536-637]().
- **Buffer operations**: AMD-specific resource descriptor-based memory operations providing better bounds checking [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:639-721]().
- **Direct-to-LDS**: Hardware-accelerated transfers directly from global memory to Local Data Share (shared memory) bypassing registers [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:723-878]().
- **Tensor Data Mover (TDM)**: Specialized asynchronous copy system for GFX1250 that uses multi-dimensional descriptors for high-performance memory movement [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:1-130]().

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:1-50](), [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:1-130]()

## Memory Operation Architecture

```mermaid
graph TB
    subgraph "Triton IR / AMD Dialect"
        A["tt.load"]
        B["amdg.buffer_load"]
        C["amdg.async_tdm_copy_global_to_local"]
        D["ttg.async_copy_global_to_local"]
        P["amdg.buffer_load_to_local"]
        Q["amdg.extract_slice"]
        R["amdg.concat"]
    end
    
    subgraph "Conversion Patterns"
        E["LoadOpConversion"]
        F["BufferLoadOpConversion"]
        G["TDMUtility / AsyncTDMConversion"]
        H["AsyncCopyGlobalToLocalOpConversion"]
        S["BufferLoadToLocalOpConversion"]
        T["ExtractSliceOpConversion"]
        U["ConcatOpConversion"]
    end
    
    subgraph "Helper Components"
        I["LoadStoreConversionBase"]
        J["DirectToLdsLoadConversionBase"]
        K["BufferOpsEmitter"]
    end
    
    subgraph "LLVM Operations"
        L["llLoad / llStore"]
        M["rocdl.raw.ptr.buffer.load"]
        N["llvm.amdgcn.tensor.load.to.lds"]
        O["rocdl.raw.ptr.buffer.load.async.lds"]
        V["llvm.extractvalue"]
        W["llvm.insertvalue"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    P --> S
    Q --> T
    R --> U
    
    E --> I
    F --> I
    F --> K
    G --> N
    H --> J
    S --> K
    S --> O
    
    E --> L
    F --> M
    H --> O
    T --> V
    U --> W
    
    style A fill:#e1f5ff
    style B fill:#e1f5ff
    style C fill:#e1f5ff
    style D fill:#e1f5ff
    style P fill:#e1f5ff
    style Q fill:#e1f5ff
    style R fill:#e1f5ff
    style L fill:#ffe1e1
    style M fill:#ffe1e1
    style N fill:#ffe1e1
    style O fill:#ffe1e1
    style V fill:#ffe1e1
    style W fill:#ffe1e1
```

**Diagram: AMD Memory Operation Lowering Pipeline**

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:536-877](), [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:1-130](), [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ExtractSliceOpToLLVM.cpp:1-98](), [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ConcatOpToLLVM.cpp:1-100]()

## Tensor Data Mover (TDM) Operations

TDM is a feature introduced for GFX1250 that allows asynchronous, multi-dimensional tensor transfers between global memory and LDS.

### TDM Descriptors
TDM uses complex descriptors composed of multiple 32-bit words (SGPRs). These descriptors are handled as flat structs in MLIR and unpacked into vector groups for LLVM intrinsics.
- **1D-2D Descriptors**: 2 vector groups (`<4 x i32>` and `<8 x i32>`) [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:18-20]().
- **3D-5D Descriptors**: 4 vector groups (additional `<4 x i32>` groups) [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:19-20]().

### TDM Lowering Logic
The `TDMUtility` handles the generation of TDM instructions. Key functions include:
- `createTDMDescriptor`: Builds the base descriptor from tensor metadata (shape, strides, padding) [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:63-69]().
- `updateTensorDescriptor`: Implements `amdg.update_tensor_descriptor` by incrementally bumping `global_addr` or overwriting bounds [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:52-57]().
- `emitTDMLoadStore`: Emits the actual `llvm.amdgcn.tensor.load.to.lds` or `llvm.amdgcn.tensor.store.from.lds` intrinsics [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:110-120]().

### TDM Warp Distribution
To maximize throughput, TDM requires aligning warps to LDS partitions. `distributeTDMWarpsAlignToPartition` computes a warp distribution that ensures each warp's chunk stays within a single partition piece [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:81-130]().

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.cpp:52-130](), [third_party/amd/lib/TritonAMDGPUToLLVM/TDMUtility.h:52-120]()

## AMD Buffer Operations

AMD buffer operations are a key optimization for global memory access, especially for small tensors or when `tt.pointer_range` is 32-bit. The `ConvertToBufferOps` pass [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:38-39]() identifies `tt.load` and `tt.store` operations that can be converted to `amdg.buffer_load` and `amdg.buffer_store` operations.

### Resource Descriptors
AMD buffer operations use resource descriptors (4x32-bit SGPR values) that encode base pointer, stride, and bounds information. This provides hardware-enforced bounds checking [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp:37-109](). The `BufferEmitter::createResourceDescriptor` function constructs this descriptor. For RDNA architectures (RDNA2, RDNA3, RDNA4, GFX1250), specific flags are set, including a reserved bit and an out-of-bounds select field [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp:71-77]().

### Conversion Criteria
An `addptr` operation can be converted to a buffer operation if:
1. The pointer is uniform (splatted) and the offset addition is non-uniform [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:141-149]().
2. The offset is 32-bit or 64-bit [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:153-159]().
3. The base pointer has a `tt.pointer_range=32` attribute, or a range analysis confirms the byte offset is smaller than 2GB [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:161-170](). The `isByteOffsetSmallerThan2GB` function performs this check by analyzing the value range of the element index and the element type's bit width [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:58-109]().

If the offset is 64-bit but the byte offset is within 2GB, it is truncated to 32-bit using `arith.trunci` [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:178-181]().

**BufferLoadOpConversion Implementation:**
1. Create resource descriptor from base pointer and stride via `BufferOpsEmitter` [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.h]().
2. Unpack offset elements for each thread.
3. Vectorize based on contiguity and optional contiguity hint.
4. Emit `rocdl.raw_ptr_buffer_load` intrinsics [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp:111-128]().

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:639-721](), [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.h](), [third_party/amd/lib/TritonAMDGPUTransforms/ConvertToBufferOps.cpp:38-181](), [test/TritonGPU/amd/amd-convert-buffer-ops.mlir:1-101](), [test/TritonGPU/amd/amd-convert-buffer-ops-small-tensor.mlir:1-106]()

## Direct-to-LDS Operations

Direct-to-LDS allows memory loads to write directly to shared memory without using VGPRs for intermediate storage.

### Architecture Support and Scattering
| Architecture | Scattering Support | Supported Bit Widths |
|--------------|-------------------|---------------------|
| GFX9 (CDNA1) | No | Warp-coalesced only |
| CDNA3 | No | 32 |
| CDNA4 | No | 128, 32 |
| GFX1250 | Yes | 128, 64, 32 |

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp:640-698](), [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.h:107-119]()

### Async Copy Lowering
The `AsyncCopyGlobalToLocalOpConversion` pattern manages these transfers. For non-scattering architectures (CDNA3), it uses `shuffleIdx` to redistribute source pointers among lanes to ensure coalesced writes despite swizzled LDS layouts [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:723-878]().

The `amdg.buffer_load_to_local` operation is specifically designed for direct-to-LDS buffer loads. It is lowered to `rocdl.raw.ptr.buffer.load.async.lds` intrinsics [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp:131-153](). The `CoalesceAsyncCopy` pass [third_party/amd/lib/TritonAMDGPUTransforms/CoalesceAsyncCopy.cpp:20-22]() ensures that these writes are coalesced by adjusting the layout of the source, mask, and other operands. It determines the optimal `loadContig` (number of contiguous elements per thread) based on axis analysis, layout contiguity, and supported vector sizes for direct-to-LDS loads [third_party/amd/lib/TritonAMDGPUTransforms/CoalesceAsyncCopy.cpp:60-98]().

```mermaid
graph LR
    A["ttg.async_copy_global_to_local"] --> B["Compute Vectorization"]
    A["amdg.buffer_load_to_local"] --> B
    B --> C{"Is GFX1250?"}
    C -->|Yes| D["Direct LDS with Scattering"]
    C -->|No| E["Swizzle src pointers via shuffleIdx"]
    D --> F["rocdl.raw.ptr.buffer.load.async.lds"]
    E --> F
```

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:723-878](), [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:440-512](), [third_party/amd/lib/TritonAMDGPUToLLVM/BufferOpsEmitter.cpp:131-153](), [third_party/amd/lib/TritonAMDGPUTransforms/CoalesceAsyncCopy.cpp:20-147](), [test/Conversion/amd/buffer_load_to_local_to_llvm.mlir:1-102]()

## Memory Synchronization and Fences

### Fence Emission
The `emitFence` function generates `LLVM::FenceOp` based on the requested `MemSemantic` and `MemSyncScope`. It maps Triton scopes to AMD-specific strings:
- `MemSyncScope::GPU` -> `"agent"` [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:38]().
- `MemSyncScope::CTA` -> `"workgroup"` [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:40]().

### Atomic Operation Ordering
For buffer-atomic instructions, fences are emitted pre- or post-atomic based on release/acquire semantics:
- **Acquire (Agent)**: `s_waitcnt vmcnt(0)` followed by `buffer_inv sc1=1` to invalidate L1/L2 caches [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:109-117]().
- **Release (Agent)**: `buffer_wbl2 sc1=1` followed by `s_waitcnt vmcnt(0)` to ensure dirty lines are written back [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:130-141]().

### Async Wait Count Update
The `UpdateAsyncWaitCount` pass [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:51-52]() computes the number of outstanding async intrinsics that must be waited on for each `ttg.async_wait` operation.
- For waits with `AsyncToken` operands, it walks the def-use chains to sum the number of async intrinsics, taking the minimum count across possible paths [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:20-26]().
- For waits without tokens, it scans backward to find `num` `ttg.async_commit_group` operations and computes the total outstanding async intrinsics [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:26-33]().
- The number of async copy instructions is determined by `getNumberOfAsyncCopyInstructions`, considering global and shared memory layouts, contiguity, mask alignment, and target features [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:56-122]().
- On GFX9, it counts direct-to-LDS instructions, ignoring loads to registers [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:34-37]().
- On GFX1250, it counts (multicast) `async_load` and `async_store` operations [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:38-40]().

The `membarFilter` utility [third_party/amd/lib/TritonAMDGPUToLLVM/MembarUtility.cpp:90-94]() is used to filter dependencies for memory barriers, specifically for `AsyncLoad` operations and LDS memory barrier operations.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:72-172](), [third_party/amd/lib/TritonAMDGPUTransforms/UpdateAsyncWaitCount.cpp:1-136](), [test/TritonGPU/amd/amd-update-async-wait-count.mlir:1-100](), [test/TritonGPU/amd/amd-update-async-wait-count-without-token.mlir:1-139](), [third_party/amd/lib/TritonAMDGPUToLLVM/MembarUtility.cpp:90-94]()

## Multi-CTA and Cluster Operations

For architectures supporting multi-CTA launches (GFX1250), memory operations use multicast masks to broadcast data across CTAs.

```mermaid
graph TB
    A["TDM Load/Store"] --> B["Get Cluster CTA ID"]
    B --> C["emitCtaMulticastMask"]
    C --> D["Intrinsic Multicast Operand"]
    
    subgraph "TargetInfo Functions"
        B1["TargetInfo::getClusterCTAId"]
        C1["mlir::LLVM::AMD::emitCtaMulticastMask"]
    end
    
    B --- B1
    C --- C1
```

**Multicast Mask Computation:**
- Uses free bits in the block dimension of the `LinearLayout` [third_party/amd/lib/TritonAMDGPUToLLVM/Utility.cpp:336-404]().
- Determines which CTAs in a cluster access the same global memory addresses.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/Utility.cpp:336-404](), [third_party/amd/lib/TritonAMDGPUToLLVM/LoadStoreOpToLLVM.cpp:582-591](), [third_party/amd/lib/TritonAMDGPUToLLVM/TargetInfo.cpp:154-161]()

## Cache Modifiers and Control Bits

AMD GPUs control caching through System Cache (SC) and Non-Temporal (NT) bits. The mapping depends on whether the operation is a load or a store:

| Modifier | Load Bits (SC0, SC1, NT) | Store Bits (SC0, SC1, NT) |
|----------|--------------------------|---------------------------|
| CA / WB  | 0, 0, 0                  | 0, 0, 0                   |
| CG       | 1, 0, 1                  | 0, 0, 0                   |
| CS       | 1, 0, 1                  | 1, 0, 1                   |
| CV / WT  | 1, 1, x                  | 1, 1, x                   |

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/Utility.cpp:422-513]()

## Extract Slice and Concat Operations

The `amdg.extract_slice` and `amdg.concat` operations are used to manipulate tensor slices, particularly for handling memory layouts and data movement.

### `amdg.extract_slice`
This operation extracts a slice from a tensor. It is lowered to `llvm.extractvalue` operations in LLVM IR, which are used to extract individual elements or sub-structures from an aggregate type (like a vector or struct) [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ExtractSliceOpToLLVM.cpp:30-50]().

### `amdg.concat`
This operation concatenates multiple tensors into a single tensor. It is lowered to `llvm.insertvalue` operations in LLVM IR, which are used to insert individual elements or sub-structures into an aggregate type [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ConcatOpToLLVM.cpp:30-50]().

These operations are crucial for reshaping and reordering data in registers or shared memory to match hardware requirements or optimize memory access patterns.

Sources: [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ExtractSliceOpToLLVM.cpp:30-50](), [third_party/amd/lib/TritonAMDGPUDialectToLLVM/ConcatOpToLLVM.cpp:30-50](), [test/TritonGPU/amd/amd-extractslice-op.mlir:1-91](), [test/TritonGPU/amd/amd-concat-op.mlir:1-100]()

---

# Page: Shuffle and Warp Reduction on AMD

# Shuffle and Warp Reduction on AMD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/test/unit/language/test_libdevice.py](python/test/unit/language/test_libdevice.py)
- [python/triton/language/extra/libdevice.py](python/triton/language/extra/libdevice.py)
- [test/Conversion/amd/async_ops_to_llvm_gfx1250.mlir](test/Conversion/amd/async_ops_to_llvm_gfx1250.mlir)
- [test/Conversion/amd/builtin_func_to_llvm.mlir](test/Conversion/amd/builtin_func_to_llvm.mlir)
- [test/Conversion/amd/cluster_load.mlir](test/Conversion/amd/cluster_load.mlir)
- [test/Conversion/amd/load_store.mlir](test/Conversion/amd/load_store.mlir)
- [test/Conversion/amd/math-denorm-handling.mlir](test/Conversion/amd/math-denorm-handling.mlir)
- [test/Conversion/amd/minmax.mlir](test/Conversion/amd/minmax.mlir)
- [test/Conversion/amd/tritongpu_to_llvm_rdna.mlir](test/Conversion/amd/tritongpu_to_llvm_rdna.mlir)
- [test/Conversion/amd/warp_id_to_llvm.mlir](test/Conversion/amd/warp_id_to_llvm.mlir)
- [test/Conversion/amd/wmma-v1-shortcut.mlir](test/Conversion/amd/wmma-v1-shortcut.mlir)
- [test/Conversion/amd/wmma-v2-shortcut.mlir](test/Conversion/amd/wmma-v2-shortcut.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-fma.mlir](test/TritonGPU/amd/accelerate-amd-matmul-fma.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-wmma-gen1.mlir](test/TritonGPU/amd/accelerate-amd-matmul-wmma-gen1.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-wmma-gen2.mlir](test/TritonGPU/amd/accelerate-amd-matmul-wmma-gen2.mlir)
- [test/TritonGPU/amd/amd-buffer-cache-modifiers-rdna3.mlir](test/TritonGPU/amd/amd-buffer-cache-modifiers-rdna3.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops-atomic-fadd.mlir](test/TritonGPU/amd/amd-convert-buffer-ops-atomic-fadd.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops-atomic-fminmax.mlir](test/TritonGPU/amd/amd-convert-buffer-ops-atomic-fminmax.mlir)
- [test/TritonGPU/amd/amd-convert-buffer-ops-atomic-rmw.mlir](test/TritonGPU/amd/amd-convert-buffer-ops-atomic-rmw.mlir)
- [third_party/amd/include/Dialect/TritonAMDGPU/IR/TargetFeatures.h](third_party/amd/include/Dialect/TritonAMDGPU/IR/TargetFeatures.h)
- [third_party/amd/language/hip/libdevice.py](third_party/amd/language/hip/libdevice.py)
- [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp](third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/MaskedOpsToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/MaskedOpsToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUToLLVM/WarpIdOpToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/WarpIdOpToLLVM.cpp)
- [third_party/nvidia/language/cuda/libdevice.py](third_party/nvidia/language/cuda/libdevice.py)
- [third_party/nvidia/language/cuda/utils.py](third_party/nvidia/language/cuda/utils.py)

</details>





## Purpose and Scope

This page documents AMD-specific implementations of warp-level shuffle operations and reduction algorithms in the Triton compiler. These operations enable efficient inter-thread communication within a warp (wavefront) and are fundamental building blocks for collective operations like reductions and layout conversions.

For general layout conversion lowering mechanisms, see [Layout Conversion Lowering](5.3). For general reduction operation lowering, see [Reduction and Scan Operations Lowering](5.4). For other AMD-specific memory operations, see [AMD Load/Store and Memory Operations](5.7.2).

**Key Topics Covered:**
- Shuffle instruction selection and implementation (XOR, Up, Index-based).
- Warp reduction strategies using DPP and permlane instructions.
- Architecture-specific optimizations for CDNA and RDNA families.
- Layout conversion optimizations using `permlane_swap`.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp:1-13](), [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp:1-39]()

## Shuffle Operations

### Overview

AMD GPUs provide multiple instruction types for shuffling data between lanes in a warp. The Triton compiler selects the appropriate instruction based on the ISA family, shuffle type, and distance/stride parameters. The main shuffle variants are:

| Shuffle Type | Function | Purpose |
|-------------|----------|---------|
| **Butterfly (XOR)** | `shuffleXor(val, i)` | XOR-based shuffle for tree-like communication patterns |
| **Up** | `shuffleUp(val, i)` | Read from lane at `laneId - i` |
| **Index** | `shuffleIdx(val, i)` | Read from specific lane `i` |
| **Permute** | `permute(a, b, selector)` | Byte-level permutation across two values |

All shuffle operations handle data types by promoting values smaller than 32 bits to `i32`, splitting 64-bit values into two `f32` values, and recursively shuffling each part.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp:1-13]()

### Shuffle Implementation Strategy

The logic for selecting shuffle instructions is implemented in `shuffleCommonImpl`. It prioritizes Data Parallel Primitives (DPP) on modern architectures and falls back to `ds_swizzle` or `ds_bpermute` on older hardware.

**Shuffle Instruction Selection Flow**

```mermaid
graph TB
    Start["shuffleCommonImpl(val, i, strideInt, mode)"]
    
    CheckBits["Check bit width"]
    Promote32["Promote to i32<br/>if bits < 32"]
    Split64["Split to 2x f32<br/>if bits == 64"]
    Process32["Process 32-bit value"]
    
    CheckMode["Check ShflKind mode"]
    ModeBfly["mode == bfly<br/>(Butterfly XOR)"]
    ModeUp["mode == up<br/>(Shuffle Up)"]
    ModeIdx["mode == idx<br/>(Index)"]
    
    CheckStride["Check stride"]
    Stride_GT16["stride > 16"]
    Stride_EQ16["stride == 16"]
    Stride_LT16["stride < 16"]
    
    Bpermute["ds_bpermute_b32<br/>(lineId XOR 32)"]
    
    CheckArch16["Check ISA family"]
    RDNA16["RDNA / GFX1250"]
    CDNA16["CDNA/Other"]
    
    Permlane16["emitPermlaneX16Xor<br/>(cross 16-lane swap)"]
    Swizzle16["ds_swizzle<br/>(offset 0x401F)"]
    
    CheckArchLT16["Check ISA family"]
    SupportDPP["CDNA2/3/4<br/>RDNA3/4"]
    NoDPP["Other"]
    
    UseDPP["Use DPP operations<br/>(ROCDL::DPPUpdateOp)"]
    UseSwizzle["ds_swizzle<br/>with pattern masks"]
    
    CalcUp["Calculate<br/>delta = laneId - i"]
    BpermuteUp["ds_bpermute_b32<br/>(delta)"]
    
    BpermuteIdx["ds_bpermute_b32<br/>(i)"]
    
    Start --> CheckBits
    CheckBits --> Promote32
    CheckBits --> Split64
    CheckBits --> Process32
    
    Promote32 --> Process32
    Split64 --> Process32
    
    Process32 --> CheckMode
    
    CheckMode --> ModeBfly
    CheckMode --> ModeUp
    CheckMode --> ModeIdx
    
    ModeBfly --> CheckStride
    
    CheckStride --> Stride_GT16
    CheckStride --> Stride_EQ16
    CheckStride --> Stride_LT16
    
    Stride_GT16 --> Bpermute
    
    Stride_EQ16 --> CheckArch16
    CheckArch16 --> RDNA16
    CheckArch16 --> CDNA16
    
    RDNA16 --> Permlane16
    CDNA16 --> Swizzle16
    
    Stride_LT16 --> CheckArchLT16
    CheckArchLT16 --> SupportDPP
    CheckArchLT16 --> NoDPP
    
    SupportDPP --> UseDPP
    NoDPP --> UseSwizzle
    
    ModeUp --> CalcUp
    CalcUp --> BpermuteUp
    
    ModeIdx --> BpermuteIdx
```

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp:1-13]()

### DPP-Based Shuffle Patterns

For modern AMD architectures (CDNA2+, RDNA3+), the compiler uses Data Parallel Primitives (DPP) instructions for efficient intra-row shuffles. DPP operations are performed using `ROCDL::DPPUpdateOp` with specific control codes defined in `DppCtrl`.

| Stride | DPP Pattern | Row Mask | Bank Mask | Description |
|--------|------------|----------|-----------|-------------|
| 1 | `QUAD_PERM` 1,0,3,2 | 0xf | 0xf | Swap adjacent pairs in quads |
| 2 | `QUAD_PERM` 2,3,0,1 | 0xf | 0xf | Swap quad halves |
| 4 | `ROW_SHR:4` + `ROW_SHL:4` | 0xf | 0xa/0x5 | Right shift 4, combine with left shift 4 |
| 8 | `ROW_SHR:8` + `ROW_SHL:8` | 0xf | 0xc/0x3 | Right shift 8, combine with left shift 8 |

**Implementation Details:**
- `emitDpp` creates a `ROCDL::DPPUpdateOp`.
- `emitPermlaneX16Xor` uses `ROCDL::PermlaneX16Op` to perform a shuffleXor with mask `rowMask ^ 16`.
- `emitPermlaneSwapXor` uses `llvm.amdgcn.permlane32.swap` or `permlane16.swap` for power-of-2 masks.

Sources: [test/Conversion/amd/tritongpu_to_llvm_rdna.mlir:8-22]()

### Permute Operation

The `permute` function implements byte-level permutation using the `llvm.amdgcn.perm` intrinsic. The selector is transformed from nybble mask to byte mask format through bit manipulation.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp:1-13]()

## Warp Reduction

### Reduction Strategy Overview

The `TargetInfo::warpReduce` method implements warp-level reductions with architecture-specific optimizations. It prioritizes hardware-backed permlane swaps for specific small reductions and falls back to DPP trees for full warp reductions.

**Warp Reduction Dispatch Logic**

```mermaid
graph TB
    Start["TargetInfo::warpReduce"]
    
    CheckCDNA4["ISAFamily == CDNA4?"]
    TrySwap32["warpReduceSwap16or32()"]
    Swap32Success["Success?"]
    
    CheckGFX1250["ISAFamily == GFX1250?"]
    TrySwap16["warpReduceSwap16()"]
    Swap16Success["Success?"]
    
    CheckFullWarp["reduceLaneIdMask<br/>== warpSize - 1?"]
    CheckISA["Check ISA family"]
    
    Supported["CDNA2/3/4<br/>RDNA3/4/GFX1250"]
    
    CheckOp["Check reduction op"]
    SingleCombiner["Single combiner?"]
    
    DPPReduce["DPP-based<br/>full warp reduction"]
    
    ReturnTrue["Return true<br/>(specialized impl)"]
    ReturnFalse["Return false<br/>(use generic)"]
    
    Start --> CheckCDNA4
    CheckCDNA4 -->|Yes| TrySwap32
    CheckCDNA4 -->|No| CheckGFX1250
    
    TrySwap32 --> Swap32Success
    Swap32Success -->|Yes| ReturnTrue
    Swap32Success -->|No| CheckGFX1250
    
    CheckGFX1250 -->|Yes| TrySwap16
    CheckGFX1250 -->|No| CheckFullWarp
    
    TrySwap16 --> Swap16Success
    Swap16Success -->|Yes| ReturnTrue
    Swap16Success -->|No| CheckFullWarp
    
    CheckFullWarp -->|No| ReturnFalse
    CheckFullWarp -->|Yes| CheckISA
    
    CheckISA --> Supported
    CheckISA -->|Other| ReturnFalse
    
    Supported --> CheckOp
    CheckOp --> SingleCombiner
    
    SingleCombiner -->|No| ReturnFalse
    SingleCombiner -->|Yes| DPPReduce
    
    DPPReduce --> ReturnTrue
```

Sources: [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp:42-58]()

### Hardware Permlane-Based Reduction

For CDNA4 and GFX1250, specialized reduction intrinsics provide efficient warp reductions for specific interleaved patterns. These are implemented via `permuteAndReduce` which wraps the `llvm.amdgcn.permlane32.swap` and `llvm.amdgcn.permlane16.swap` intrinsics.

- **CDNA4 (`warpReduceSwap16or32`)**: Handles cases where `numLaneToReduce == 2` with `interleave == 32`, or `numLaneToReduce == 4` with `interleave == 16`.
- **GFX1250 (`warpReduceSwap16`)**: Handles cases where `numLaneToReduce == 2` with `interleave == 16`.

Sources: [test/Conversion/amd/tritongpu_to_llvm_rdna.mlir:48-54]()

### DPP-Based Full Warp Reduction

For full warp reductions on GCN/CDNA/RDNA (where `reduceLaneIdMask == warpSize - 1`), the compiler emits a tree reduction using DPP instructions.

**Reduction Steps for CDNA (64-lane warp):**
1. **Intra-row reduction**: Uses `ROW_SHR` with distances 8, 4, 2, and 1 to reduce within each 16-lane row.
2. **Cross-row reduction**:
   - Uses `BCAST15` to reduce across the first two rows.
   - Uses `BCAST31` to reduce across the 32-lane halves.
3. **Final Broadcast**: Uses `ROCDL::ReadlaneOp` to broadcast the result from lane 63 to all threads.

Sources: [test/Conversion/amd/tritongpu_to_llvm_rdna.mlir:8-22]()

## Architecture-Specific Capabilities

### Warp Size and Memory Configuration

AMD architectures supported by Triton have varying warp sizes and shared memory bank counts.

| Property | CDNA1/2/3/4 | RDNA3/4 | GFX1250 |
|----------|-------------|---------|---------|
| Warp Size | 64 | 32 | 32 |
| SMEM Banks | 32 | 32 | 64 |
| SMEM Partition Size | 64 | 32 | 64 |

Sources: [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp:123-161]()

### Feature Matrix

The `TargetInfo` class provides queries for specific ISA features that gate shuffle and reduction optimizations.

| Feature | Code Entity | Description |
|---------|-------------|-------------|
| **Permlane Swap** | `supportsPermlaneSwap()` | True for CDNA4 and GFX1250. |
| **DPP Broadcast** | `supportDppBroadcast()` | True for CDNA2+ and RDNA3+. |
| **TDM** | `supportsTDM()` | True for CDNA4 and GFX1250. |
| **Wave ID** | `supportsWaveId()` | True for RDNA4 and GFX1250. |

Sources: [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp:136-139](), [third_party/amd/lib/TritonAMDGPUToLLVM/WarpIdOpToLLVM.cpp:43-51]()

### Builtin Function Lowering

The `ConvertBuiltinFuncToLLVM` pass handles the lowering of Triton's `__triton_hip_` and `__ocml_` prefixed builtin functions to LLVM intrinsics or ROCDL operations. This includes mathematical functions like `abs`, `rint`, `fast_expf`, and `fast_tanhf`.

For example, `__triton_hip_iabs` is lowered to `LLVM::AbsOp`, `__triton_hip_fabs` to `LLVM::FAbsOp`, and `__triton_hip_fast_expf` is implemented using `ROCDL::ROCDLExp2` after scaling the input by `log2e`. The `__triton_hip_fast_tanhf` function implements a numerically stable `tanh` using `fabs`, `fmul`, `fadd`, `fdiv`, `fsub`, `fcmp`, and `select` operations to avoid overflow for large inputs.

```mermaid
graph TD
    A[LLVM::CallOp] --> B{Callee Name?};
    B -- "__triton_hip_iabs" --> C[LLVM::AbsOp];
    B -- "__triton_hip_fabs" --> D[LLVM::FAbsOp];
    B -- "__triton_hip_llrint" --> E[LLVM::RintOp -> LLVM::FPToSIOp];
    B -- "__triton_hip_rint" --> F[LLVM::RintOp];
    B -- "__triton_hip_fast_fdividef" --> G[ROCDL::ROCDLRcp -> LLVM::FMulOp];
    B -- "__triton_hip_fast_expf" --> H[createFastExpf];
    H --> H1[LLVM::FMulOp (input * log2e)];
    H1 --> H2{FTZ enabled?};
    H2 -- Yes --> H3[ROCDL::ROCDLExp2];
    H2 -- No --> H4[LLVM::Exp2Op];
    B -- "__triton_hip_fast_tanhf" --> I[Numerically Stable Tanh];
    I --> I1[LLVM::FAbsOp (abs(x))];
    I1 --> I2[LLVM::FMulOp (2 * abs(x))];
    I2 --> I3[createFastExpf (exp(2*abs(x)))];
    I3 --> I4[LLVM::FAddOp (exp(2*abs(x)) + 1)];
    I4 --> I5[LLVM::FDivOp (2 / (exp(2*abs(x)) + 1))];
    I5 --> I6[LLVM::FSubOp (1 - ratio)];
    I6 --> I7[LLVM::FCmpOp (x < 0)];
    I7 --> I8[LLVM::SelectOp (sign)];
    I8 --> I9[LLVM::FMulOp (result * sign)];
    B -- "__ocml_*" --> J[Direct ROCDL/LLVM Intrinsics];
```

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/BuiltinFuncToLLVM.cpp:19-168](), [third_party/amd/language/hip/libdevice.py:23-105]()

### Warp ID and Target Features

The `WarpIdOpPattern` is responsible for lowering the `ttg.warp_id` operation to LLVM IR.

- On architectures that support `wave_id` (RDNA4, GFX1250, as determined by `TargetFeatures::supportsWaveId()`), the `ROCDL::WaveId` intrinsic is used directly. An optional `AttrWarpIdOffsetName` attribute on the function can adjust the `warpId`.
- For other architectures (e.g., GFX9, GFX11), the `warpId` is computed by dividing the thread ID (`rocdl.workitem.id.x`) by the `threadsPerWarp`. To ensure uniformity for subsequent operations, the result is passed through `ROCDL::ReadfirstlaneOp`.
- If the operation is within a warp-specialized partition, an additional offset is applied to the `warpId`.

Sources: [third_party/amd/lib/TritonAMDGPUToLLVM/WarpIdOpToLLVM.cpp:17-73](), [third_party/amd/lib/Dialect/TritonAMDGPU/IR/TargetFeatures.cpp:136-139](), [test/Conversion/amd/warp_id_to_llvm.mlir:9-59]()

---

# Page: Build System and Infrastructure

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [bin/CMakeLists.txt](bin/CMakeLists.txt)
- [cmake/nvidia-toolchain-version.json](cmake/nvidia-toolchain-version.json)
- [python/build_helpers.py](python/build_helpers.py)
- [python/src/main.cc](python/src/main.cc)
- [python/test/unit/runtime/test_build.py](python/test/unit/runtime/test_build.py)
- [python/test/unit/runtime/test_compilation_listener.py](python/test/unit/runtime/test_compilation_listener.py)
- [python/triton/backends/__init__.py](python/triton/backends/__init__.py)
- [python/triton/knobs.py](python/triton/knobs.py)
- [setup.py](setup.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/TritonGPU/pipeline-loop-nest.mlir](test/TritonGPU/pipeline-loop-nest.mlir)
- [test/lib/CMakeLists.txt](test/lib/CMakeLists.txt)
- [test/lib/Dialect/CMakeLists.txt](test/lib/Dialect/CMakeLists.txt)
- [test/lit.site.cfg.py.in](test/lit.site.cfg.py.in)
- [third_party/proton/proton/__init__.py](third_party/proton/proton/__init__.py)

</details>



## Purpose and Scope

This document describes the build system and infrastructure that compiles Triton from source, manages dependencies (particularly LLVM), and produces distributable packages. It covers the CMake-based build configuration, CI/CD workflows for automated building and testing, and the overall architecture that ties together the C++ compiler components, Python bindings, and backend plugins.

For details on Python package installation and setup, see [Python Package Setup and Installation](#6.1). For CMake configuration specifics and LLVM integration details, see [CMake Build System and LLVM Integration](#6.2). For the backend plugin architecture, see [Backend Plugin System](#6.3).

## Build System Architecture

The Triton build system is structured as a multi-layer CMake project that orchestrates the compilation of MLIR dialects, compiler passes, backend implementations, and Python bindings.

### Build System Component Structure

```mermaid
graph TB
    Root["CMakeLists.txt<br/>(Root)"]
    
    subgraph "Core Components"
        Include["include/<br/>CMakeLists.txt"]
        Lib["lib/<br/>CMakeLists.txt"]
        Bin["bin/<br/>CMakeLists.txt"]
    end
    
    subgraph "Python Bindings"
        PythonMain["python/src/main.cc"]
        LibTriton["libtriton.so<br/>Python Extension"]
    end
    
    subgraph "Backend Plugins"
        AMD["third_party/amd/"]
        NVIDIA["third_party/nvidia/"]
        Proton["third_party/proton/"]
    end
    
    subgraph "Testing"
        Test["test/"]
        UnitTest["unittest/"]
    end
    
    subgraph "External Dependencies"
        LLVM["LLVM/MLIR<br/>Static Libraries"]
        LLD["LLD Linker"]
        Nanobind["nanobind"]
    end
    
    Root --> Include
    Root --> Lib
    Root --> Bin
    Root --> Test
    Root --> UnitTest
    
    Root --> PythonMain
    
    Root --> AMD
    Root --> NVIDIA
    Root --> Proton
    
    PythonMain --> LibTriton
    
    Lib --> LibTriton
    AMD --> LibTriton
    NVIDIA --> LibTriton
    Proton --> LibTriton
    
    LLVM --> LibTriton
    LLD --> AMD
    Nanobind --> LibTriton
```

**Sources:** [CMakeLists.txt:1-175](), [setup.py:57-126](), [python/src/main.cc:1-10](), [setup.py:23-23]()

### Build Configuration Logic

Triton uses a Python-based helper system to manage complex CMake variables and third-party dependencies, ensuring that the environment is correctly set up before the C++ compilation begins.

| Component | Logic Location | Role |
|-----------|----------------|------|
| Build Helpers | `python/build_helpers.py` | Downloads pinned dependencies (LLVM, JSON) and generates CMake variables |
| Setup Script | `setup.py` | Orchestrates the `build_ext` command and manages backend submodule initialization |
| CMake Entry | `CMakeLists.txt` | Defines targets and integrates Python-generated variable files |

**Sources:** [python/build_helpers.py:24-58](), [setup.py:195-215](), [CMakeLists.txt:121-135]()

## LLVM Dependency Management

Triton depends on a specific version of LLVM/MLIR, managed through a pinned hash system. Because LLVM does not have a stable API, Triton must build against a specific revision to ensure compatibility.

### LLVM Version Pinning

The LLVM version is controlled by metadata files in the `cmake/` directory:
- `cmake/llvm-info.json`: Contains the `llvm_hash` for standard builds [README.md:83-86]().
- `cmake/llvm-build-info.json`: Used by CI to determine the commit for automated builds [.github/workflows/llvm-build.yml:7-12]().

### LLVM Build Configuration

When building LLVM from source, Triton requires specific projects and targets to be enabled:

```mermaid
graph TB
    Config["LLVM CMake Configuration"]
    
    subgraph "Required Projects"
        MLIR["mlir"]
        LLVMCore["llvm"]
        LLD["lld"]
        Clang["clang"]
    end
    
    subgraph "Target Architectures"
        Host["host"]
        NVPTX["NVPTX"]
        AMDGPU["AMDGPU"]
    end
    
    subgraph "Build Options"
        Release["CMAKE_BUILD_TYPE=Release"]
        Assertions["LLVM_ENABLE_ASSERTIONS=ON"]
        ZstdOff["LLVM_ENABLE_ZSTD=OFF"]
    end
    
    Config --> MLIR
    Config --> LLVMCore
    Config --> LLD
    Config --> Clang
    
    Config --> Host
    Config --> NVPTX
    Config --> AMDGPU
    
    Config --> Release
    Config --> Assertions
    Config --> ZstdOff
```

**Sources:** [.github/workflows/llvm-build.yml:136-153](), [README.md:94-100]()

## Build Configuration and Options

### CMake Build Options

The root [CMakeLists.txt]() defines several build options that control the scope of the compilation:

| Option | Default | Purpose |
|--------|---------|---------|
| `TRITON_BUILD_PYTHON_MODULE` | `OFF` | Build Python Triton bindings (usually enabled by `setup.py`) |
| `TRITON_BUILD_PROTON` | `ON` | Build the Triton Proton profiler |
| `TRITON_STABLE_ABI` | `OFF` | Build with Python Stable ABI (abi3) for Python 3.12+ |
| `TRITON_BUILD_UT` | `ON` | Build C++ Triton Unit Tests |
| `TRITON_BUILD_WITH_CCACHE` | `ON` | Use ccache to speed up repeated compilations |
| `TRITON_OFFLINE_BUILD` | `OFF` | Build without downloading dependencies (requires local syspaths) |
| `TRITON_EXT_ENABLED` | `OFF` | Build with default visibility for Triton+LLVM symbol exposure to plugin extensions |

**Sources:** [CMakeLists.txt:20-27]()

### Environment Variables for Building

Users can influence the build process via environment variables, particularly for locating dependencies or optimizing build speed. These variables are often managed through the `triton.knobs.Env` class [python/triton/knobs.py:28-29]().

- `TRITON_BUILD_WITH_CLANG_LLD`: Set to `true` to use `clang` and `lld` for faster builds [README.md:119-120]().
- `TRITON_HOME`: Changes the location of the `.triton` directory for cache and downloads [README.md:124-127]().
- `MAX_JOBS`: Limits the number of concurrent compiler processes to prevent OOM [README.md:129-131]().
- `LLVM_SYSPATH`: Points to a custom LLVM installation [CMakeLists.txt:32]().
- `TRITON_PLUGIN_DIRS`: Semicolon-separated list of paths to external backend plugins [setup.py:118-121]().
- `TRITON_CACHE_PATH`: Path to the Triton cache directory [CMakeLists.txt:30]().
- `TRITON_OFFLINE_BUILD`: Boolean flag to build without downloading dependencies [CMakeLists.txt:25](), [python/build_helpers.py:72-73]().
- `TRITON_PTXAS_PATH`, `TRITON_PTXAS_BLACKWELL_PATH`, `TRITON_CUOBJDUMP_PATH`, `TRITON_NVDISASM_PATH`, `TRITON_CUDACRT_PATH`, `TRITON_CUDART_PATH`, `TRITON_CUPTI_INCLUDE_PATH`, `TRITON_CUPTI_LIB_PATH`, `TRITON_CUPTI_LIB_BLACKWELL_PATH`: Paths to specific NVIDIA toolchain components [CMakeLists.txt:34-42](), [python/triton/knobs.py:194-202]().

**Sources:** [CMakeLists.txt:30-42](), [python/triton/knobs.py:102-227](), [python/build_helpers.py:43-57]()

## CI/CD Infrastructure

The Triton project uses GitHub Actions for continuous integration, covering documentation, LLVM pre-builds, and Python wheels.

### Automated Pipelines

1.  **LLVM Build Pipeline**: Triggered by changes to `cmake/llvm-build-info.json`. It builds LLVM for Ubuntu (x64/ARM64), AlmaLinux, macOS, and Windows, then uploads the artifacts to Azure Blob Storage [.github/workflows/llvm-build.yml:1-41]().
2.  **Wheels Pipeline**: Builds binary wheels for CPython 3.10-3.14 across x86_64 and aarch64 using `cibuildwheel`. It also supports building `abi3` wheels for Python 3.12+ [.github/workflows/wheels.yml:1-114]().
3.  **Documentation Pipeline**: Automatically builds and publishes the Sphinx documentation to `gh-pages` [README.md:4]().

### Hardware Toolchain Management

Triton tracks specific versions of NVIDIA tools (ptxas, cupti, etc.) in `cmake/nvidia-toolchain-version.json` to ensure consistency across build environments [cmake/nvidia-toolchain-version.json:1-9](). The build helper `python/build_helpers.py` uses this information to download and copy the necessary binaries into the build tree [CMakeLists.txt:146-153](). The `env_nvidia_tool` class in `python/triton/knobs.py` provides a programmatic way to access these tool paths and versions [python/triton/knobs.py:176-218]().

**Sources:** [cmake/nvidia-toolchain-version.json:1-10](), [python/triton/knobs.py:176-218]()

## Development Workflow

Triton provides a `Makefile` to simplify common development tasks.

| Command | Action |
|---------|--------|
| `make dev-install` | Installs build-time dependencies and Triton in editable mode [Makefile:106-108]() |
| `make test` | Runs lit tests, C++ unit tests, and Python tests [Makefile:85-86]() |
| `make test-interpret` | Runs language tests using the Triton interpreter (no GPU required) [Makefile:63-68]() |
| `make dev-install-llvm` | Builds LLVM from source and installs Triton against it [Makefile:110-117]() |
| `make triton-opt` | Builds the `triton-opt` tool for IR inspection [Makefile:21-23]() |
| `make test-lit` | Runs MLIR LIT tests [Makefile:28-29]() |
| `make test-cpp` | Runs C++ unit tests [Makefile:31-33]() |
| `make test-unit` | Runs Python unit tests [Makefile:35-37]() |
| `make test-plugins` | Runs tests for backend plugins [Makefile:39-41]() |
| `make test-gluon` | Runs tests for the Gluon frontend [Makefile:43-45]() |
| `make test-gsan` | Runs tests for the Global Memory Sanitizer [Makefile:51-53]() |
| `make test-regression` | Runs Python regression tests [Makefile:55-57]() |
| `make test-proton` | Runs tests for the Proton profiler [Makefile:70-75]() |
| `make docs` | Builds the project documentation [Makefile:141-142]() |

**Sources:** [Makefile:1-142](), [README.md:155-171]()

---

# Page: Python Package Setup and Installation

# Python Package Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/llvm-build.yml](.github/workflows/llvm-build.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [README.md](README.md)
- [bin/CMakeLists.txt](bin/CMakeLists.txt)
- [cmake/llvm-build-info.json](cmake/llvm-build-info.json)
- [cmake/nvidia-toolchain-version.json](cmake/nvidia-toolchain-version.json)
- [docs/getting-started/installation.rst](docs/getting-started/installation.rst)
- [docs/python-api/triton.language.rst](docs/python-api/triton.language.rst)
- [python/build_helpers.py](python/build_helpers.py)
- [python/src/main.cc](python/src/main.cc)
- [python/test/unit/runtime/test_build.py](python/test/unit/runtime/test_build.py)
- [python/test/unit/runtime/test_compilation_listener.py](python/test/unit/runtime/test_compilation_listener.py)
- [python/triton/backends/__init__.py](python/triton/backends/__init__.py)
- [python/triton/knobs.py](python/triton/knobs.py)
- [scripts/build-llvm-project.sh](scripts/build-llvm-project.sh)
- [setup.py](setup.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/TritonGPU/pipeline-loop-nest.mlir](test/TritonGPU/pipeline-loop-nest.mlir)
- [test/lib/CMakeLists.txt](test/lib/CMakeLists.txt)
- [test/lib/Dialect/CMakeLists.txt](test/lib/Dialect/CMakeLists.txt)
- [test/lit.site.cfg.py.in](test/lit.site.cfg.py.in)
- [third_party/proton/proton/__init__.py](third_party/proton/proton/__init__.py)

</details>





## Purpose and Scope

This page documents the Python package structure, installation methods, and build system for Triton. It covers how users install Triton, how the Python package is configured and built, and the integration between Python's `setuptools` and the underlying CMake build system.

**Sources:** [setup.py:1-41](), [CMakeLists.txt:1-29]()

---

## Installation Methods

### Binary Installation via pip

The simplest installation method is via pip, which downloads pre-built binary wheels. Triton supports multiple Python versions and platforms, including specialized support for free-threaded Python 3.13 and stable ABI (abi3) for Python 3.12+.

*   **Stable Releases:** Available on PyPI via `pip install triton` [README.md:33-37]().
*   **Nightly Wheels:** Available for CPython 3.10-3.14 [README.md:39]().
*   **ABI Stability:** The build system supports `TRITON_STABLE_ABI` for Python 3.12+ [.github/workflows/wheels.yml:110-113]().

**Sources:** [README.md:31-40](), [CMakeLists.txt:22](), [.github/workflows/wheels.yml:105-113]()

### Source Installation

Source installation involves cloning the repository and using `pip install -e .`. This triggers the `setup.py` script, which orchestrates the compilation of C++ components.

#### Basic Source Installation

When running `pip install -e .`, the following occurs:
1. `setup.py` identifies the environment and build type [setup.py:129-140]().
2. It prepares backends (NVIDIA, AMD, etc.) by initializing submodules if necessary [setup.py:68-111]().
3. It invokes CMake to build the C++ extension `libtriton` [setup.py:202-210]().

**Sources:** [setup.py:43-111](), [setup.py:129-140](), [README.md:41-49]()

#### Building with Custom LLVM

Triton uses LLVM to generate code for GPUs and CPUs. While it defaults to downloading a prebuilt LLVM, users can specify a custom build.

*   **Helper Script:** `make dev-install-llvm` automates building the specific LLVM version Triton requires [README.md:72-75]().
*   **Environment Variables:** Custom paths are passed via `LLVM_INCLUDE_DIRS`, `LLVM_LIBRARY_DIR`, and `LLVM_SYSPATH` [README.md:110-113]().
*   **Version Pinning:** The required LLVM commit is tracked in `cmake/llvm-build-info.json` [cmake/llvm-build-info.json:1-5]().

**Sources:** [README.md:64-115](), [CMakeLists.txt:31-33](), [python/build_helpers.py:42-57](), [cmake/llvm-build-info.json:1-5]()

---

## Python Package Structure

```mermaid
graph TB
    subgraph "Python Package Layout"
        root["/"]
        setup["setup.py<br/>(setuptools entry)"]
        helpers["python/build_helpers.py<br/>(build utilities)"]
        knobs["python/triton/knobs.py<br/>(environment config)"]
        
        triton_pkg["python/triton/"]
        runtime_build["python/triton/runtime/build.py<br/>(JIT C++ builder)"]
        backends["python/triton/backends/"]
        
        c_ext["python/triton/_C/libtriton.so<br/>(Compiled extension)"]
    end
    
    subgraph "Source Files for C++ Extension"
        src_main["python/src/main.cc"]
    end
    
    subgraph "Build Artifacts"
        build_dir["build/cmake.*"]
        cache_dir[".triton/cache"]
    end
    
    root --> setup
    root --> helpers
    setup --> triton_pkg
    triton_pkg --> knobs
    triton_pkg --> runtime_build
    triton_pkg --> backends
    triton_pkg --> c_ext
    
    setup --> src_main
    src_main --> c_ext
    
    setup --> build_dir
    runtime_build --> cache_dir
    
    style c_ext fill:#f9f9f9
    style build_dir fill:#f0f0f0
```

**Diagram: Python Package Directory Structure and Code Entities**

**Sources:** [setup.py:103-106](), [python/build_helpers.py:24-39](), [python/src/main.cc:51-64]()

---

## Build System Integration

### setup.py and CMake Extension

Triton uses a custom `CMakeBuildPy` class that inherits from `setuptools.command.build_py`. This ensures that `build_ext` is run before the Python modules are packaged, allowing the compiled `libtriton` to be included. The build system also supports `MAX_JOBS` to limit memory usage during compilation [README.md:129-132]().

**Sources:** [setup.py:202-207](), [README.md:129-132]()

### Backend Installation Logic

The `BackendInstaller` class in `setup.py` manages the discovery and preparation of hardware backends. It handles:
- **In-tree backends:** Located in `third_party/`, managed via git submodules [setup.py:73-88]().
- **External backends:** Discovered via the `TRITON_PLUGIN_DIRS` environment variable, which is a semicolon-separated list of paths [setup.py:117-126]().
- **Structure Validation:** Ensures `compiler.py` and `driver.py` exist in the backend directory [setup.py:100-101]().

**Sources:** [setup.py:68-126]()

### libtriton Python Bindings

The C++ extension `libtriton` is initialized in `python/src/main.cc`. It uses `nanobind` to expose various submodules:

| Submodule | Initialization Function | Purpose |
|-----------|-------------------------|---------|
| `ir` | `init_triton_ir` | Triton IR management |
| `passes` | `init_triton_passes` | IR transformation passes |
| `llvm` | `init_triton_llvm` | LLVM lowering utilities |
| `interpreter` | `init_triton_interpreter` | Reference CPU execution |

**Sources:** [python/src/main.cc:39-64](), [setup.py:23]()

---

## Build Configuration Options

### Environment Knobs

Triton manages build and runtime configurations via environment variables defined in the build helper logic and knobs.

| Knob/Variable | Usage | Source |
|------------|-------|--------|
| `TRITON_BUILD_WITH_CLANG_LLD` | Use clang and lld for faster builds | [README.md:119-120]() |
| `TRITON_BUILD_WITH_CCACHE` | Enable ccache integration | [README.md:122]() |
| `TRITON_OFFLINE_BUILD` | Prevent dependency downloads | [setup.py:150-163]() |
| `TRITON_HOME` | Custom path for cache and downloads | [README.md:124-127]() |
| `TRITON_PTXAS_PATH` | Path to `ptxas` executable | [CMakeLists.txt:34]() |
| `TRITON_PTXAS_BLACKWELL_PATH` | Path to Blackwell `ptxas` executable | [CMakeLists.txt:35]() |
| `TRITON_CUOBJDUMP_PATH` | Path to `cuobjdump` executable | [CMakeLists.txt:36]() |
| `TRITON_NVDISASM_PATH` | Path to `nvdisasm` executable | [CMakeLists.txt:37]() |
| `TRITON_CUDACRT_PATH` | Path to CUDA CRT headers | [CMakeLists.txt:38]() |
| `TRITON_CUDART_PATH` | Path to CUDA Runtime headers | [CMakeLists.txt:39]() |
| `TRITON_CUPTI_INCLUDE_PATH` | Path to CUPTI headers | [CMakeLists.txt:40]() |
| `TRITON_CUPTI_LIB_PATH` | Path to CUPTI libraries | [CMakeLists.txt:41]() |
| `TRITON_CUPTI_LIB_BLACKWELL_PATH` | Path to Blackwell CUPTI libraries | [CMakeLists.txt:42]() |

**Sources:** [setup.py:129-140](), [python/triton/knobs.py:102-227](), [CMakeLists.txt:34-42]()

### Build Type Selection

The build type is determined by specific environment flags in the following priority order:
1. `DEBUG` -> `Debug`
2. `REL_WITH_DEB_INFO` -> `RelWithDebInfo`
3. `TRITON_REL_BUILD_WITH_ASSERTS` -> `TritonRelBuildWithAsserts`
4. `TRITON_BUILD_WITH_O1` -> `TritonBuildWithO1`

**Sources:** [setup.py:129-140]()

---

## Runtime C++ Compilation

Triton provides utilities to compile arbitrary C/C++ code at runtime, which is used for generating launcher stubs and testing custom backends.

```mermaid
graph LR
    subgraph "Natural Language Space"
        req["Compile C++ Source"]
        cache_req["Check Cache"]
    end

    subgraph "Code Entity Space"
        src_fn["compile_so_from_src()"]
        file_fn["compile_so_from_file()"]
        builder["_build()"]
        cache_mgr["_get_cache_manager()"]
        compiler_finder["_find_compiler()"]
    end

    req --> src_fn
    req --> file_fn
    src_fn --> builder
    file_fn --> builder
    
    builder --> compiler_finder
    builder --> cache_mgr
    
    cache_mgr --> cache_req
```

**Diagram: Runtime Compilation Data Flow**

### Key Functions in `python/triton/runtime/build.py`

- `_find_compiler(language)`: Searches for `CC`/`CXX` environment variables, then falls back to `gcc`/`g++` or `clang`/`clang++` [python/triton/runtime/build.py:22-48]().
- `_build(...)`: Invokes the system compiler with flags like `-O3`, `-shared`, and `-fPIC`. It also automatically includes Python headers and Triton backend directories [python/triton/runtime/build.py:60-84]().
- `_compile_so(...)`: Manages the `CacheManager` to avoid redundant compilations of the same source [python/triton/runtime/build.py:132-154]().

**Sources:** [python/triton/runtime/build.py:22-154]()

---

## External Toolchain Integration

Triton relies on several external NVIDIA tools for final binary generation. The paths for these tools can be overridden via CMake options or environment variables.

| Tool | CMake Variable | Environment Variable Override |
|------|-----------------|-------------------------------|
| `ptxas` | `TRITON_PTXAS_PATH` | `TRITON_PTXAS_PATH` |
| `ptxas-blackwell` | `TRITON_PTXAS_BLACKWELL_PATH` | `TRITON_PTXAS_BLACKWELL_PATH` |
| `cuobjdump` | `TRITON_CUOBJDUMP_PATH` | `TRITON_CUOBJDUMP_PATH` |
| `nvdisasm` | `TRITON_NVDISASM_PATH` | `TRITON_NVDISASM_PATH` |
| `cudacrt` | `TRITON_CUDACRT_PATH` | `TRITON_CUDACRT_PATH` |
| `cudart` | `TRITON_CUDART_PATH` | `TRITON_CUDART_PATH` |
| `cupti` | `TRITON_CUPTI_INCLUDE_PATH` | `TRITON_CUPTI_INCLUDE_PATH` |
| `cupti-blackwell` | `TRITON_CUPTI_LIB_BLACKWELL_PATH` | `TRITON_CUPTI_LIB_BLACKWELL_PATH` |

**Sources:** [CMakeLists.txt:34-43](), [python/build_helpers.py:49-57](), [python/triton/knobs.py:194-201]()

---

# Page: CMake Build System and LLVM Integration

# CMake Build System and LLVM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/llvm-build.yml](.github/workflows/llvm-build.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [cmake/llvm-build-info.json](cmake/llvm-build-info.json)
- [docs/getting-started/installation.rst](docs/getting-started/installation.rst)
- [docs/python-api/triton.language.rst](docs/python-api/triton.language.rst)
- [include/triton/Tools/GenericSwizzling.h](include/triton/Tools/GenericSwizzling.h)
- [lib/Tools/GenericSwizzling.cpp](lib/Tools/GenericSwizzling.cpp)
- [python/triton/experimental/gsan/src/Hash.cuh](python/triton/experimental/gsan/src/Hash.cuh)
- [scripts/build-llvm-project.sh](scripts/build-llvm-project.sh)
- [third_party/amd/CMakeLists.txt](third_party/amd/CMakeLists.txt)
- [third_party/nvidia/CMakeLists.txt](third_party/nvidia/CMakeLists.txt)
- [unittest/Analysis/CMakeLists.txt](unittest/Analysis/CMakeLists.txt)
- [unittest/CMakeLists.txt](unittest/CMakeLists.txt)
- [unittest/Dialect/TritonGPU/CMakeLists.txt](unittest/Dialect/TritonGPU/CMakeLists.txt)
- [unittest/Dialect/TritonGPU/PaddedTest.cpp](unittest/Dialect/TritonGPU/PaddedTest.cpp)
- [unittest/Dialect/TritonGPU/SwizzleTest.cpp](unittest/Dialect/TritonGPU/SwizzleTest.cpp)

</details>



**Purpose and Scope**: This page documents the CMake build system infrastructure and how Triton integrates with LLVM/MLIR as a critical dependency. It covers LLVM version management, CMake configuration, build options, plugin integration, and the compilation pipeline for the C++ components and Python extension module.

## Overview

Triton's build system is based on CMake and requires LLVM/MLIR as an external dependency pinned to a specific commit. The build system:

- Manages LLVM/MLIR at a specific commit hash for API stability. [README.md:69-71]()
- Configures compilation of C++ MLIR dialects, passes, and transformations.
- Builds the Python extension module using `nanobind`.
- Supports multiple backend plugins (NVIDIA, AMD).
- Provides build options for optimization, caching, and debugging.

**Sources**: [README.md:69-71]()

## LLVM Dependency Management

### Version Pinning

Triton pins to a specific LLVM commit hash stored in `cmake/llvm-build-info.json`. This ensures deterministic builds across platforms since LLVM does not maintain a stable API:

```json
{
  "llvm_hash": "1df311a6f7d8af05d068ce835b60dfa5b199d2f8",
  "repository": "triton-lang/llvm-project",
  "build_number": 1
}
```

This hash is used by:
- Build scripts to checkout the correct LLVM revision. [README.md:83-89]()
- CI workflows to build precompiled LLVM binaries. [.github/workflows/llvm-build.yml:61-64]()
- Setup scripts to download matching prebuilt artifacts via `build_helpers.py`.

**Sources**: [cmake/llvm-build-info.json:1-5](), [README.md:83-89](), [.github/workflows/llvm-build.yml:61-64]()

### LLVM Acquisition Methods

```mermaid
graph TB
    A["Build Process (pip install -e .)"] --> B{"LLVM_BUILD_DIR / LLVM_SYSPATH<br/>set?"}
    B -->|"Yes"| C["Use Custom LLVM Build"]
    B -->|"No"| D["Download Prebuilt from Azure Storage"]
    
    C --> G["Link against provided LLVM"]
    D --> G
    
    D --> I["Azure Blob:<br/>oaitriton.blob.core.windows.net/public/llvm-builds"]
    C --> J["User provides:<br/>LLVM_INCLUDE_DIRS<br/>LLVM_LIBRARY_DIR<br/>LLVM_SYSPATH"]
```

Triton supports several methods for LLVM acquisition:
1. **Custom LLVM**: User provides `LLVM_BUILD_DIR`, `LLVM_INCLUDE_DIRS`, `LLVM_LIBRARY_DIR`, and `LLVM_SYSPATH` environment variables. [README.md:104-113]()
2. **Prebuilt Binary**: Downloaded from Azure for the current platform during the build. This is the default behavior if a custom LLVM is not specified.
3. **Manual Source Build**: Encouraged via `make dev-install-llvm` which executes `scripts/build-llvm-project.sh`. [README.md:75-76]()

**Sources**: [README.md:64-114](), [scripts/build-llvm-project.sh:1-68]()

### Prebuilt LLVM Artifacts

CI workflows build LLVM for multiple platforms and architectures. The `llvm-build.yml` workflow defines the matrix of configurations:

| Platform | Runner | Target OS | Architecture |
|----------|--------|-----------|--------------|
| Ubuntu 22.04 | `ubuntu-22.04` | `ubuntu` | `x64`, `arm64` |
| AlmaLinux 8 | `ubuntu-22.04` (Container) | `almalinux` | `x64`, `arm64` |
| MacOS | `macos-15` | `macos` | `x64`, `arm64` |
| Windows | `windows-2022` | `windows` | `x64`, `arm64` |

The workflow builds a specific set of `LLVM_DISTRIBUTION_COMPONENTS` including `mlir-headers`, `mlir-libraries`, `clang`, and `lld`. [.github/workflows/llvm-build.yml:17]()

**Sources**: [.github/workflows/llvm-build.yml:17-41](), [.github/workflows/llvm-build.yml:135-175]()

## Main CMake Configuration

### Build Options

Key CMake cache variables can be influenced by environment variables during the `pip install -e .` command.

| Option | Description |
|--------|-------------|
| `TRITON_BUILD_WITH_CLANG_LLD` | Set to `true` to use `clang` and `lld` for faster builds. [README.md:119-120]() |
| `TRITON_BUILD_WITH_CCACHE` | Set to `true` to enable `ccache` integration. [README.md:122]() |
| `MAX_JOBS` | Limits parallel compilation jobs. [README.md:129-132]() |
| `TRITON_HOME` | Changes the location of the `.triton` directory for cache and downloads. [README.md:124-128]()
| `TRITON_STABLE_ABI` | Used in wheel builds to enable Python Stable ABI (abi3). [.github/workflows/wheels.yml:112]() |

**Sources**: [README.md:117-132](), [.github/workflows/wheels.yml:112]()

### Build Types and Optimization

The `scripts/build-llvm-project.sh` script uses `LLVM_BUILD_TYPE` which defaults to `RelWithDebInfo`. It also sets `LLVM_ENABLE_ASSERTIONS=ON` by default. [scripts/build-llvm-project.sh:8](), [scripts/build-llvm-project.sh:35]()

## Build Helper System

Triton uses a Python script `python/build_helpers.py` (not provided in full) to bridge CMake and the environment. It handles:
- Downloading LLVM and JSON dependencies.
- Resolving paths for NVIDIA tools like `ptxas` and `cuobjdump`.
- Writing CMake variable files for third-party dependencies.

```mermaid
graph LR
    subgraph "Code Entity Space"
        BH["python/build_helpers.py"]
        CML["CMakeLists.txt"]
        LINFO["cmake/llvm-build-info.json"]
    end

    CML -- "execute_process" --> BH
    BH -- "read" --> LINFO
    BH -- "write" --> VARS["triton-third-party-vars.cmake"]
    CML -- "include" --> VARS
```

**Sources**: [cmake/llvm-build-info.json:1-5]()

## LLVM/MLIR Integration

### Inclusion and Discovery

The build locates MLIR using paths provided by environment variables (`LLVM_SYSPATH`, `LLVM_BUILD_DIR`) or by downloading prebuilt artifacts. The `scripts/build-llvm-project.sh` script configures LLVM with specific projects: `mlir;llvm;lld;clang`. [scripts/build-llvm-project.sh:6]

Triton links against core MLIR libraries and uses MLIR's CMake infrastructure.

**Sources**: [scripts/build-llvm-project.sh:6](), [README.md:104-113]()

### Executables and Tools

The `scripts/build-llvm-project.sh` script builds LLVM with `LLVM_BUILD_UTILS=ON` and `LLVM_INSTALL_UTILS=ON`, which includes tools like `FileCheck`, `not`, `split-file`, `llc`, `opt`, `llvm-config`, `mlir-tblgen`, and `mlir-translate`. [scripts/build-llvm-project.sh:43-45](), [scripts/build-llvm-project.sh:7]()

**Sources**: [scripts/build-llvm-project.sh:7](), [scripts/build-llvm-project.sh:43-45]()

## Backend Plugin System

Triton's backend plugins are configured through CMake. For example, the NVIDIA backend's `CMakeLists.txt` shows how a plugin is added:

```cmake
add_triton_plugin(TritonNVIDIA ${CMAKE_CURRENT_SOURCE_DIR}/triton_nvidia.cc LINK_LIBS TritonNVIDIAGPUToLLVM NVGPUToLLVM)
target_link_libraries(TritonNVIDIA PRIVATE Python3::Module nanobind-static)
```
[third_party/nvidia/CMakeLists.txt:50-51]()

Similarly, the AMD backend is added:
```cmake
add_triton_plugin(TritonAMD ${CMAKE_CURRENT_SOURCE_DIR}/python/triton_amd.cc LINK_LIBS TritonAMDGPUToLLVM TritonAMDGPUTransforms TritonAMDGPUDialectToLLVM)
target_link_libraries(TritonAMD PRIVATE Python3::Module nanobind-static lldCommon lldELF)
```
[third_party/amd/CMakeLists.txt:9-10]()

### GSan Runtime Compilation

The NVIDIA backend also includes a custom build step for the GSan (Global Memory Sanitizer) runtime. This involves compiling `GSanLibrary.cu` into LLVM IR (`gsan.ll`) using `clang++` with specific CUDA device-only flags. [third_party/nvidia/CMakeLists.txt:28-45]()

```mermaid
graph TD
    A["GSanLibrary.cu"] --> B["clang++ (CUDA device-only)"]
    B --> C["gsan.ll (LLVM IR)"]
    C --> D["TritonNVIDIA Plugin"]
```

**Sources**: [third_party/nvidia/CMakeLists.txt:50-51](), [third_party/amd/CMakeLists.txt:9-10](), [third_party/nvidia/CMakeLists.txt:28-45]()

## Build Environment Variables

| Variable | Description |
|----------|-------------|
| `TRITON_BUILD_WITH_CLANG_LLD` | Uses `clang` and `lld` for faster builds. [README.md:119-120]() |
| `TRITON_BUILD_WITH_CCACHE` | Enables `ccache` integration. [README.md:122]() |
| `TRITON_HOME` | Changes the location of `.triton` cache and downloads. [README.md:124-128]() |
| `MAX_JOBS` | Limits parallel compilation jobs. [README.md:129-132]() |
| `LLVM_BUILD_DIR` | Path to a custom LLVM build directory. [README.md:107]() |
| `LLVM_INCLUDE_DIRS` | Path to custom LLVM include directories. [README.md:110]() |
| `LLVM_LIBRARY_DIR` | Path to custom LLVM library directories. [README.md:111]() |
| `LLVM_SYSPATH` | Base path for custom LLVM installation. [README.md:112]() |

**Sources**: [README.md:117-132]()

## Testing Infrastructure

Triton's testing infrastructure is primarily driven by `make` commands, which in turn invoke `ninja` targets for C++ components.

- `make dev-install`: Performs a one-time setup including installing Triton locally. [README.md:163]()
- `make test`: Runs all tests, requiring a GPU. [README.md:166]()
- `make test-nogpu`: Runs tests that do not require a GPU. [README.md:169]()

C++ unit tests are defined in `unittest/` directories, for example, `unittest/Dialect/TritonGPU/SwizzleTest.cpp` contains tests for layout swizzling logic. [unittest/Dialect/TritonGPU/SwizzleTest.cpp:1-28]()

**Sources**: [README.md:161-170](), [unittest/Dialect/TritonGPU/SwizzleTest.cpp:1-28]()

---

# Page: Backend Plugin System

# Backend Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [bin/CMakeLists.txt](bin/CMakeLists.txt)
- [cmake/nvidia-toolchain-version.json](cmake/nvidia-toolchain-version.json)
- [include/triton/Dialect/TritonGPU/Transforms/Passes.h](include/triton/Dialect/TritonGPU/Transforms/Passes.h)
- [include/triton/Dialect/TritonGPU/Transforms/Passes.td](include/triton/Dialect/TritonGPU/Transforms/Passes.td)
- [lib/Dialect/TritonGPU/Transforms/CMakeLists.txt](lib/Dialect/TritonGPU/Transforms/CMakeLists.txt)
- [python/build_helpers.py](python/build_helpers.py)
- [python/src/main.cc](python/src/main.cc)
- [python/src/passes.cc](python/src/passes.cc)
- [python/test/unit/runtime/test_build.py](python/test/unit/runtime/test_build.py)
- [python/test/unit/runtime/test_compilation_listener.py](python/test/unit/runtime/test_compilation_listener.py)
- [python/triton/backends/__init__.py](python/triton/backends/__init__.py)
- [python/triton/knobs.py](python/triton/knobs.py)
- [setup.py](setup.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/TritonGPU/pipeline-loop-nest.mlir](test/TritonGPU/pipeline-loop-nest.mlir)
- [test/lib/CMakeLists.txt](test/lib/CMakeLists.txt)
- [test/lib/Dialect/CMakeLists.txt](test/lib/Dialect/CMakeLists.txt)
- [test/lit.site.cfg.py.in](test/lit.site.cfg.py.in)
- [third_party/proton/proton/__init__.py](third_party/proton/proton/__init__.py)

</details>



## Purpose and Scope

This page documents Triton's plugin system for integrating GPU backends and custom MLIR passes. The architecture allows third-party backends and out-of-tree passes to be dynamically discovered, built, and registered. Plugins provide backend-specific compilation pipelines, hardware-specific dialects, and optimization passes while leveraging Triton's core infrastructure (e.g., `BaseBackend`).

This page covers:
*   Plugin discovery and registration via CMake and environment variables.
*   The implementation of `BaseBackend` and `CUDAOptions` for the NVIDIA plugin.
*   The out-of-tree MLIR pass plugin system for inserting custom passes into `mlir::PassManager`.

## Plugin System Architecture

Triton uses a plugin-based architecture where GPU backends are treated as modular components. The system distinguishes between core abstractions and hardware-specific implementations.

**Backend Implementation Space to Code Entity Space**

```mermaid
graph TB
    subgraph "Python Abstractions [python/triton/backends/]"
        BaseBackend["BaseBackend<br/>(compiler.py)"]
        GPUTarget["GPUTarget<br/>(compiler.py)"]
    end

    subgraph "NVIDIA Plugin [third_party/nvidia/]"
        CUDABackend["CUDABackend<br/>(backend/compiler.py)"]
        CUDAOptions["CUDAOptions<br/>(backend/compiler.py)"]
        NvidiaLib["libtriton_nvidia<br/>(C++ bindings)"]
    end

    subgraph "Pass Extension System [python/src/passes.cc]"
        PluginLoad["TritonPlugin::load()"]
        ExtendWith["extend_with()"]
    end

    GPUTarget --> CUDABackend
    BaseBackend <|-- CUDABackend
    CUDABackend --> CUDAOptions
    CUDABackend --> NvidiaLib
    ExtendWith --> PluginLoad
```

Sources: [python/triton/backends/compiler.py:23-23](), [third_party/nvidia/backend/compiler.py:109-138](), [third_party/nvidia/backend/compiler.py:166-171](), [python/src/passes.cc:120-147]()

## Backend Registration and Options

Each backend defines a set of unique compilation options and a backend class. For instance, the NVIDIA backend defines `CUDAOptions` to configure hardware-specific parameters such as `num_warps`, `num_stages`, and `maxnreg` [third_party/nvidia/backend/compiler.py:109-124]().

### NVIDIA Backend Implementation Example
The `CUDABackend` class identifies its compatibility via `supports_target` by checking if `target.backend == 'cuda'` [third_party/nvidia/backend/compiler.py:170-171](). It translates high-level targets into specific compute capabilities, e.g., `sm_80` [third_party/nvidia/backend/compiler.py:102-105]().

**Key Configuration Parameters (`CUDAOptions`):**
| Parameter | Default | Role |
| :--- | :--- | :--- |
| `num_warps` | 4 | Sets the number of warps per CTA [third_party/nvidia/backend/compiler.py:110-110]() |
| `num_stages` | 3 | Controls software pipelining depth [third_party/nvidia/backend/compiler.py:112-112]() |
| `ptx_version` | None | Overrides the detected PTX ISA version [third_party/nvidia/backend/compiler.py:117-117]() |
| `extern_libs` | None | Maps library names (e.g., `libdevice`) to bitcode paths [third_party/nvidia/backend/compiler.py:130-130]() |

Sources: [third_party/nvidia/backend/compiler.py:109-164](), [third_party/nvidia/backend/compiler.py:166-200]()

### Backend Discovery and Installation

Triton's `setup.py` script handles the discovery and installation of backends. It distinguishes between in-tree backends (located under `third_party/`) and external plugins.

**Backend Installation Flow**

```mermaid
graph TD
    A[Start setup.py] --> B{Is backend in-tree?};
    B -- Yes --> C[Initialize Git Submodule (if applicable) for third_party/<backend_name>]
    B -- No --> D[Check TRITON_PLUGIN_DIRS environment variable]
    C --> E[Construct Backend object for in-tree backend]
    D --> F{TRITON_PLUGIN_DIRS set?}
    F -- Yes --> G[Parse TRITON_PLUGIN_DIRS (semicolon-separated paths)]
    G --> H[Read backend name from dir/backend/name.conf for each external plugin]
    H --> I[Construct Backend object for external backend]
    E --> J[Copy backend files to python/triton/backends/<backend_name>]
    I --> J
    J --> K[Ensure compiler.py and driver.py exist in backend/ directory]
    K --> L[Backend ready for use]
```

Sources: [setup.py:70-127]()

The `BackendInstaller.prepare` method is central to this process. For in-tree backends, it checks `third_party/<backend_name>` and initializes any git submodules if the project is a git repository [setup.py:71-87](). For external plugins, it reads the `TRITON_PLUGIN_DIRS` environment variable, which is a semicolon-separated list of paths. For each path, it expects to find a `name.conf` file within a `backend/` subdirectory to determine the plugin's name [setup.py:117-127]().

Regardless of whether it's an in-tree or external backend, the installer verifies the existence of `compiler.py` and `driver.py` within the backend's `backend/` directory [setup.py:100-102]() and sets up the `install_dir` to `python/triton/backends/<backend_name>` [setup.py:103-103]().

### CMake Integration for Backends

The `CMakeLists.txt` file plays a crucial role in configuring the build system to include backend-specific components. The `TRITON_CODEGEN_BACKENDS` CMake option allows specifying which backends to enable [CMakeLists.txt:27-27]().

**CMake Backend Configuration**

```mermaid
graph TD
    A[CMake Configuration Start] --> B[Read TRITON_CODEGEN_BACKENDS]
    B --> C{Backend specified?}
    C -- Yes --> D[Define TRITON_BACKENDS_TUPLE for C++ bindings]
    D --> E[Configure Triton C++ libraries for backend]
    E --> F[Link backend libraries to triton-opt, triton-reduce, etc.]
    C -- No --> G[Default to no specific backend]
    F --> H[Build Triton Python module with backend support]
    H --> I[End CMake Configuration]
```

Sources: [CMakeLists.txt:27-27](), [python/src/main.cc:53-54](), [python/src/main.cc:74-74](), [bin/CMakeLists.txt:6-19]()

The `TRITON_BACKENDS_TUPLE` macro in `python/src/main.cc` is used to declare and initialize backend-specific C++ modules, which are then exposed to Python via `nanobind` [python/src/main.cc:53-54](), [python/src/main.cc:74-74](). This allows the Python frontend to interact with the C++ backend implementations.

## Out-of-Tree Pass Plugin System

Triton supports an extensible pass system that allows users to load external C++ libraries containing MLIR passes and expose them to the Python compilation pipeline.

### Registration Mechanism (`extend_with`)
The function `init_plugin_passes` in the C++ bindings defines `extend_with(path)`, which uses `mlir::triton::plugin::TritonPlugin::load(path)` to dynamically load a shared library [python/src/passes.cc:120-131]().

**Pass Discovery Flow:**
1.  **Load Library**: The plugin library is opened, and the system retrieves a list of available passes via `plugin.listPasses()` [python/src/passes.cc:135-135]().
2.  **Generate Python Bindings**: For each pass found in the plugin, a new function named `add_<pass_name>` is added to the Triton Python module [python/src/passes.cc:136-137]().
3.  **Pipeline Integration**: These functions take an `mlir::PassManager` and a vector of arguments, allowing custom passes to be inserted into any stage of the backend pipeline [python/src/passes.cc:138-143]().

**Pass Plugin Data Flow**

```mermaid
graph LR
    subgraph "External Shared Lib (.so)"
        CPass["CustomMLIRPass"]
        Registry["TritonPlugin Registration"]
    end

    subgraph "Triton Core (C++) [python/src/passes.cc]"
        PluginMgr["init_plugin_passes"]
        Wrap["ADD_PASS_WRAPPER"]
    end

    subgraph "Triton Python"
        ExtWith["triton._C.libtriton.passes.extend_with(path)"]
        AddPass["triton._C.libtriton.passes.add_custom_pass(pm, args)"]
    end

    ExtWith --> PluginMgr
    PluginMgr --> Registry
    Registry -- "listPasses()" --> PluginMgr
    PluginMgr -- "defines" --> AddPass
    AddPass -- "calls" --> CPass
```

Sources: [python/src/passes.cc:120-147](), [python/src/passes.cc:34-43]()

## Backend Internal Tooling and Knobs

Backends often require external toolchains (e.g., `ptxas` for NVIDIA). The plugin system leverages `triton.knobs` to discover these tools and manage environmental overrides.

*   **Tool Discovery**: Tools like `ptxas` are located via `env_nvidia_tool`, which searches paths like `TRITON_PTXAS_PATH` [python/triton/knobs.py:194-201](). The `cmake/nvidia-toolchain-version.json` file specifies the expected versions for these tools [cmake/nvidia-toolchain-version.json:1-9]().
*   **Version Management**: The NVIDIA backend includes logic to select the correct `ptxas` binary (e.g., `ptxas_blackwell` for arch >= 100) [third_party/nvidia/backend/compiler.py:38-39]().
*   **Feature Detection**: `get_features` calculates the `+ptx` feature string based on the current LLVM support and driver capabilities [third_party/nvidia/backend/compiler.py:82-93]().

Sources: [python/triton/knobs.py:177-219](), [third_party/nvidia/backend/compiler.py:38-49](), [third_party/nvidia/backend/compiler.py:82-95](), [cmake/nvidia-toolchain-version.json:1-9]()

## Testing and Debugging Plugins

Plugins can be tested by injecting them into the compilation lifecycle or using specialized debug modes.

*   **IR Overrides**: The `CUDAOptions` class supports `ir_override`, allowing developers to bypass the standard pipeline and inject user-defined `.ttir`, `.ttgir`, `.llir`, or `.ptx` files [third_party/nvidia/backend/compiler.py:119-119]().
*   **Instrumentation**: Backends can enable sanitizers like `gsan` (Global Sanitizer) or `iisan` by modifying the `instrumentation_mode` in the backend options [third_party/nvidia/backend/compiler.py:135-150](), [third_party/nvidia/backend/compiler.py:162-164]().
*   **LLVM Options**: The system provides RAII guards like `ScopedLLVMOption` in `python/src/llvm.cc` to safely set and restore global LLVM flags during backend compilation stages [python/src/llvm.cc:175-188]().
*   **Python Test Suite**: The `Makefile` includes a `test-plugins` target that runs `pytest` on `python/test/unit/plugins`, specifically designed for testing plugin functionality [Makefile:39-42]().

Sources: [third_party/nvidia/backend/compiler.py:144-150](), [python/src/llvm.cc:122-188](), [python/test/unit/test_debug.py:10-25](), [Makefile:39-42]()

---

# Page: Ahead-of-Time Compilation Tools

# Ahead-of-Time Compilation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/src/specialize.cc](python/src/specialize.cc)
- [python/test/unit/cuda/test_tma_descriptor.py](python/test/unit/cuda/test_tma_descriptor.py)
- [python/test/unit/runtime/test_specialize.py](python/test/unit/runtime/test_specialize.py)
- [python/test/unit/runtime/test_subproc.py](python/test/unit/runtime/test_subproc.py)
- [python/test/unit/tools/test_aot.py](python/test/unit/tools/test_aot.py)
- [python/triton/experimental/gluon/nvidia/hopper.py](python/triton/experimental/gluon/nvidia/hopper.py)
- [python/triton/tools/compile.py](python/triton/tools/compile.py)
- [python/triton/tools/link.py](python/triton/tools/link.py)
- [python/triton/tools/ragged_tma.py](python/triton/tools/ragged_tma.py)
- [python/triton/tools/tensor_descriptor.py](python/triton/tools/tensor_descriptor.py)
- [third_party/amd/tools/hip/compile.c](third_party/amd/tools/hip/compile.c)
- [third_party/amd/tools/hip/compile.h](third_party/amd/tools/hip/compile.h)
- [third_party/amd/tools/hip/link.h](third_party/amd/tools/hip/link.h)
- [third_party/nvidia/tools/cuda/compile.c](third_party/nvidia/tools/cuda/compile.c)
- [third_party/nvidia/tools/cuda/compile.h](third_party/nvidia/tools/cuda/compile.h)
- [third_party/nvidia/tools/cuda/link.h](third_party/nvidia/tools/cuda/link.h)
- [third_party/proton/csrc/include/Utility/String.h](third_party/proton/csrc/include/Utility/String.h)
- [third_party/proton/csrc/lib/Context/Python.cpp](third_party/proton/csrc/lib/Context/Python.cpp)
- [third_party/proton/csrc/lib/Profiler/Cupti/CuptiPCSampling.cpp](third_party/proton/csrc/lib/Profiler/Cupti/CuptiPCSampling.cpp)

</details>



This page details Triton's ahead-of-time (AOT) compilation and linking tools, `triton.tools.compile` and `triton.tools.link`. These utilities allow users to compile Triton kernels into self-contained C source code, embedding the GPU binary (CUBIN for NVIDIA, HSACO for AMD) along with C-based launchers and helper functions. This enables integration of Triton kernels into larger C/C++ projects without requiring the Python JIT environment at runtime.

## AOT Compilation (`triton.tools.compile`)

The `triton.tools.compile` script takes a Python file containing a Triton kernel, along with its signature and launch grid, and produces C source and header files. These generated files include the compiled GPU binary and C functions to load, unload, and launch the kernel.

### Usage and Arguments

The `compile.py` script is invoked from the command line.
```bash
python -m triton.tools.compile <path_to_kernel.py> --kernel-name <name> --signature <sig> --grid <grid> [options]
```

Key arguments for `triton.tools.compile`:
*   `path`: Path to the Python source file containing the Triton kernel.
*   `--kernel-name` (`-n`): The name of the `@triton.jit` decorated function to compile.
*   `--signature` (`-s`): A comma-separated list of argument types and optional divisibility hints. For example, `"*fp32:16, i32:16, 1024, i32"` indicates that the first two arguments are pointers to `fp32` and `i32` respectively, both divisible by 16. The third argument is a compile-time constant `1024`, and the fourth is an `i32`. Constant arguments are not part of the generated C function prototype.
*   `--grid` (`-g`): The launch grid for the kernel, specified as `gX,gY,gZ`.
*   `--target` (`-t`): Specifies the GPU target, e.g., `cuda:80:32` for NVIDIA Ampere with 32 warps, or `hip:gfx942:64` for AMD CDNA3 with 64 warps. If not specified, it defaults to the current machine's GPU target.
*   `--num-warps` (`-w`): Number of warps to launch the kernel with.
*   `--num-stages` (`-ns`): Number of stages (a meta-parameter for some kernels, e.g., software pipelining).
*   `--out-name` (`-on`): Base name for the output C files. Defaults to the kernel name.
*   `--out-path` (`-o`): Directory for output files. Defaults to the current directory.

### Compilation Process

1.  **Argument Parsing**: Command-line arguments are parsed into a `CompileArgs` dataclass [python/triton/tools/compile.py:14-28]().
2.  **Kernel Loading**: The specified Python file is executed, and the target kernel function (decorated with `@triton.jit`) is extracted [python/triton/tools/compile.py:86-90]().
3.  **Signature and Constant Processing**:
    *   The `--signature` string is parsed to identify argument types, divisibility hints (e.g., `:16`), and compile-time constants [python/triton/tools/compile.py:95-128]().
    *   Compile-time constants are removed from the C function prototype, as their values are baked into the kernel.
    *   Divisibility hints (e.g., `16`) are passed as attributes to the compiler to enable optimizations [python/triton/tools/compile.py:133-134]().
4.  **Kernel Compilation**:
    *   A `triton.compiler.ASTSource` object is created from the kernel function, constants, and signature [python/triton/tools/compile.py:135-136]().
    *   The `triton.compile` function is invoked with the `ASTSource`, target, and options (including `num_warps` and `num_stages`) [python/triton/tools/compile.py:137-142](). This performs the full Triton compilation pipeline, generating the GPU binary (CUBIN/HSACO).
    *   The `triton.compile` function internally uses `triton._C.libtriton.native_specialize_impl` to specialize arguments based on their types and values [python/src/specialize.cc:35-37](). This is crucial for generating efficient code by baking in known properties.
5.  **C Stub Generation**:
    *   The compiled GPU binary is embedded as a byte array within a generated C source file.
    *   C functions are generated for loading the binary, launching the kernel, and unloading the binary.
    *   The generated C function prototype reflects the non-constant arguments from the original Python kernel signature.
    *   For NVIDIA targets, the generated C code includes CUDA driver API calls (`cuModuleLoadData`, `cuLaunchKernel`, `cuModuleUnload`) [third_party/nvidia/tools/cuda/compile.c]().
    *   For AMD HIP targets, the generated C code includes HIP runtime API calls (`hipModuleLoadData`, `hipModuleLaunchKernel`, `hipModuleUnload`) [third_party/amd/tools/hip/compile.c]().
    *   The generated header file (`.h`) contains declarations for these functions and metadata for the linker [third_party/nvidia/tools/cuda/compile.h](), [third_party/amd/tools/hip/compile.h]().

### Example
Consider the `kernel_src` from the test suite [python/test/unit/tools/test_aot.py:40-80]().
If compiled with:
```bash
python -m triton.tools.compile kernel.py -n kernel -s "*fp32:16, *fp32:16, *fp32:16, i32, i32, i32, i32, i32, i32, i32, i32, i32" -g "1,1,1" --num-warps 4 --num-stages 3
```
The generated C launcher function might look like:
```c
// In generated_kernel.h
TT_ResultTy kernel_default(TT_StreamTy stream, float* C, float* A, float* B, int32_t M, int32_t N, int32_t K, int32_t stride_cm, int32_t stride_cn, int32_t stride_am, int32_t stride_ak, int32_t stride_bk, int32_t stride_bn);
void load_kernel();
void unload_kernel();

// In generated_kernel.c
// ... (cubin data) ...
TT_ResultTy kernel_default(TT_StreamTy stream, float* C, float* A, float* B, int32_t M, int32_t N, int32_t K, int32_t stride_cm, int32_t stride_cn, int32_t stride_am, int32_t stride_ak, int32_t stride_bk, int32_t stride_bn) {
    // ... CUDA/HIP API calls to launch the embedded kernel ...
}
// ... load_kernel and unload_kernel implementations ...
```
Note that `BLOCK_M`, `BLOCK_N`, `BLOCK_K` are `tl.constexpr` in the original kernel and are therefore not part of the C signature.

### Diagram: AOT Compilation Flow
```mermaid
graph TD
    A[Python Kernel Source File] --> B{triton.tools.compile}
    B -- "--kernel-name, --signature, --grid, --target, --num-warps, --num-stages" --> C[CompileArgs]
    C --> D{Load Python Module & Extract JITFunction}
    D --> E[Parse Signature & Constants]
    E --> F{triton.compile(ASTSource, target, options)}
    F -- "MLIR -> LLVM IR -> PTX/AMDGCN -> CUBIN/HSACO" --> G[GPU Binary (CUBIN/HSACO)]
    G --> H{Generate C Source & Header Files}
    H -- "Embeds GPU Binary, Creates C Launchers" --> I[Generated C Source (.c)]
    H -- "Function Declarations, Linker Metadata" --> J[Generated C Header (.h)]

    subgraph Triton Internal Compilation
        F
    end

    subgraph Python Environment
        A
        B
        C
        D
        E
    end

    subgraph Output Files
        I
        J
    end
```
Sources: [python/triton/tools/compile.py:14-28](), [python/triton/tools/compile.py:86-90](), [python/triton/tools/compile.py:95-128](), [python/triton/tools/compile.py:133-134](), [python/triton/tools/compile.py:135-142](), [python/src/specialize.cc:35-37](), [third_party/nvidia/tools/cuda/compile.c](), [third_party/amd/tools/hip/compile.c](), [third_party/nvidia/tools/cuda/compile.h](), [third_party/amd/tools/hip/compile.h]()

## AOT Linking (`triton.tools.link`)

The `triton.tools.link` script combines multiple generated C header files (from `triton.tools.compile`) into a single C header and source file. This is particularly useful for creating a single library that can launch different specializations or versions of a kernel. The linker also generates a dispatcher function that can select the appropriate kernel specialization at runtime based on an `algo_id`.

### Usage and Arguments

The `link.py` script is invoked from the command line.
```bash
python -m triton.tools.link <header1.h> <header2.h> ... --out-name <name> [options]
```

Key arguments for `triton.tools.link`:
*   `headers`: One or more paths to the C header files generated by `triton.tools.compile`.
*   `--out-name` (`-on`): Base name for the output linked C files.
*   `--out-path` (`-o`): Directory for output files. Defaults to the current directory.

### Linking Process

1.  **Header Parsing**: The `LinkerParser` class [python/triton/tools/link.py:29-47]() reads each input header file and extracts metadata embedded as comments. These comments follow a specific format:
    *   `// tt-linker:<kernel_name>:<c_signature>:<algo_info>`: Provides the original kernel name, its C signature, and additional algorithm information.
    *   `// tt-linker-backend:<backend_name>`: Specifies the backend (e.g., `cuda`, `hip`). The linker ensures all headers are for the same backend [python/triton/tools/link.py:71-77]().
2.  **Metadata Extraction**: For each kernel specialization found, a `KernelLinkerMeta` object is created [python/triton/tools/link.py:17-27](). This object stores:
    *   `orig_kernel_name`: The base name of the Triton kernel.
    *   `arg_names`, `arg_ctypes`: Names and C types of the arguments.
    *   `sizes`: Information about argument divisibility hints (e.g., `1` for constant, `16` for 16-byte aligned).
    *   `sig_hash`: A hash of the signature, used to uniquely identify specializations.
    *   `triton_suffix`, `suffix`: Suffixes derived from specialization details.
    *   `num_specs`: Number of specialized arguments.
3.  **Kernel Grouping**: Kernels are grouped by their `orig_kernel_name`. For each group, the linker verifies that the C signatures are consistent across specializations [python/triton/tools/link.py:123-131]().
4.  **Dispatcher Generation**: For each unique `orig_kernel_name`, the linker generates:
    *   A default launcher function (e.g., `kernel_default`) that calls the main dispatcher with `algo_id = 0` [python/triton/tools/link.py:166-170]().
    *   A main dispatcher function (e.g., `kernel`) that takes an `algo_id` as an argument. This function uses a `switch` statement to call the appropriate specialized kernel based on `algo_id` [python/triton/tools/link.py:174-181]().
    *   `load_` and `unload_` functions that iterate through all specialized kernels and call their respective `load_` and `unload_` functions.
5.  **Output Generation**: A single C header file (`.h`) and a single C source file (`.c`) are generated.
    *   The header file contains declarations for the dispatcher functions and `load`/`unload` functions [python/triton/tools/link.py:147-151](), [python/triton/tools/link.py:157-162]().
    *   The source file includes all the generated C source files from the `compile` step and implements the dispatcher logic.

### Diagram: AOT Linking Flow
```mermaid
graph TD
    A[Generated C Header 1 (.h)] --> B{triton.tools.link}
    C[Generated C Header 2 (.h)] --> B
    D[...] --> B

    B -- "Parse Linker Directives & Metadata" --> E[KernelLinkerMeta Objects]
    E --> F{Group Kernels by Original Name}
    F --> G{Generate Dispatcher Functions}
    G -- "Includes all specialized kernel declarations" --> H[Linked C Header (.h)]
    G -- "Includes all specialized kernel C files, Implements Dispatcher Logic" --> I[Linked C Source (.c)]

    subgraph Input Headers
        A
        C
        D
    end

    subgraph Linker Internal
        E
        F
        G
    end

    subgraph Output Files
        H
        I
    end
```
Sources: [python/triton/tools/link.py:29-47](), [python/triton/tools/link.py:17-27](), [python/triton/tools/link.py:71-77](), [python/triton/tools/link.py:123-131](), [python/triton/tools/link.py:166-170](), [python/triton/tools/link.py:174-181](), [python/triton/tools/link.py:147-151](), [python/triton/tools/link.py:157-162]()

## Generated C Launchers for CUDA and HIP

The AOT compilation process generates C code that interacts directly with the respective GPU driver APIs.

### CUDA Launchers (NVIDIA)

For NVIDIA GPUs, the generated C code uses the CUDA Driver API.
*   **Kernel Loading**: `cuModuleLoadData` is used to load the embedded CUBIN binary into a `CUmodule`.
*   **Kernel Launching**: `cuLaunchKernel` is used to launch the kernel. This function requires:
    *   `CUfunction`: Obtained via `cuModuleGetFunction` from the loaded module.
    *   Grid dimensions (`gX`, `gY`, `gZ`).
    *   Shared memory size.
    *   Stream (`CUstream`).
    *   Kernel arguments (pointers to device memory).
*   **Kernel Unloading**: `cuModuleUnload` is used to release the module resources.

The generated C functions typically have prototypes like:
`CUresult kernel_name_hash_suffix(CUstream stream, unsigned gX, unsigned gY, unsigned gZ, <arg_types>...)`
where `kernel_name_hash_suffix` is the mangled name of the specialized kernel.

### HIP Launchers (AMD)

For AMD GPUs, the generated C code uses the HIP Runtime API.
*   **Kernel Loading**: `hipModuleLoadData` is used to load the embedded HSACO binary into a `hipModule_t`.
*   **Kernel Launching**: `hipModuleLaunchKernel` is used to launch the kernel. This function requires:
    *   `hipFunction_t`: Obtained via `hipModuleGetFunction` from the loaded module.
    *   Grid dimensions.
    *   Block dimensions.
    *   Shared memory size.
    *   Stream (`hipStream_t`).
    *   Kernel arguments (pointers to device memory).
*   **Kernel Unloading**: `hipModuleUnload` is used to release the module resources.

The generated C functions typically have prototypes like:
`hipError_t kernel_name_hash_suffix(hipStream_t stream, unsigned gX, unsigned gY, unsigned gZ, <arg_types>...)`
where `kernel_name_hash_suffix` is the mangled name of the specialized kernel.

The `test_aot.py` unit test demonstrates the usage of these generated C launchers by compiling a Triton kernel, linking it, and then compiling a C host program that calls the generated functions [python/test/unit/tools/test_aot.py:154-167](), [python/test/unit/tools/test_aot.py:170-223](), [python/test/unit/tools/test_aot.py:225-278]().

Sources: [third_party/nvidia/tools/cuda/compile.c](), [third_party/amd/tools/hip/compile.c](), [python/test/unit/tools/test_aot.py:154-167](), [python/test/unit/tools/test_aot.py:170-223](), [python/test/unit/tools/test_aot.py:225-278]()

---

# Page: Testing, Development, and Debugging

# Testing, Development, and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [pytest.ini](pytest.ini)
- [python/test-requirements.txt](python/test-requirements.txt)
- [python/test/conftest.py](python/test/conftest.py)
- [python/test/unit/instrumentation/test_gpuhello.py](python/test/unit/instrumentation/test_gpuhello.py)
- [python/test/unit/test_debug.py](python/test/unit/test_debug.py)
- [python/triton_kernels/tests/conftest.py](python/triton_kernels/tests/conftest.py)
- [python/triton_kernels/tests/test_specialize.py](python/triton_kernels/tests/test_specialize.py)
- [python/triton_kernels/triton_kernels/specialize.py](python/triton_kernels/triton_kernels/specialize.py)

</details>



This page provides an overview of Triton's testing infrastructure, development workflows, debugging capabilities, and configuration system. Triton includes comprehensive testing facilities spanning Python unit tests, MLIR-level IR verification, performance benchmarking, and specialized tools for memory sanitization and profiling.

For detailed information on specific topics, see:
- [Testing Framework and Test Structure](#7.1) — Describe the testing organization including unit tests, MLIR lit tests, and integration tests.
- [CI/CD Pipeline and Integration Tests](#7.2) — Document GitHub Actions workflows for building LLVM, creating wheels, and running tests.
- [Debugging and Profiling Tools](#7.3) — Explain debugging tools including proton profiler, IR dumping, MIR inspection, kernel override mechanisms, the GSan global memory sanitizer, and the triton-to-gluon translator tool.
- [Configuration System and Environment Variables](#7.4) — Document environment variables for controlling compilation, caching, debugging, and optimization behavior.
- [Tutorials and Examples](#7.5) — Guide to the Python tutorials, Gluon tutorials, and examples/plugins directory as learning entry points.

## Testing Infrastructure Overview

Triton's testing infrastructure operates at multiple abstraction levels: Python unit tests in `python/test/unit/`, regression tests in `python/test/regression/`, and MLIR FileCheck tests in `test/`. The primary test utilities are provided by the `triton._internal_testing` module, while the execution is managed by `pytest` for Python and `lit` for MLIR.

**Testing Infrastructure Architecture**

```mermaid
graph TB
    subgraph "Test_Layers"
        PythonTests["python/test/unit/<br/>language/test_core.py<br/>language/test_standard.py<br/>runtime/test_cache.py"]
        MLIRTests["test/<br/>Conversion/cvt_to_llvm.mlir<br/>TritonGPU/allocate_shared_memory.mlir"]
        GSanTests["python/test/gsan/<br/>test_gsan.py"]
        GluonTests["python/test/gluon/<br/>test_gluon.py"]
    end
    
    subgraph "Test_Runners"
        pytest["pytest"]
        lit["lit + FileCheck"]
        make_test["Makefile targets:<br/>test-unit, test-lit, test-interpret, test-cpp"]
    end
    
    subgraph "Validation_Engines"
        interpreter["triton.runtime.interpreter<br/>(NumPy-based CPU execution)"]
        torch_ref["PyTorch Reference Ops<br/>(GPU execution)"]
        filecheck["FileCheck<br/>(IR Pattern Matching)"]
    end
    
    PythonTests --> pytest
    GSanTests --> pytest
    GluonTests --> pytest
    MLIRTests --> lit
    
    pytest --> interpreter
    pytest --> torch_ref
    lit --> filecheck
```

Sources: [.github/workflows/integration-tests-amd.yml:119-122](), [.github/workflows/integration-tests-nvidia.yml:92-115](), [python/test/unit/test_debug.py:1-5]()

## Development Workflow and Testing Patterns

The standard Triton development cycle utilizes several testing modes to ensure correctness across backends and compilation stages.

### Correctness Testing and Assertions
Triton supports various assertion mechanisms for debugging. `tl.static_assert` validates conditions during compilation [python/test/unit/test_debug.py:88](), while `tl.device_assert` inserts runtime checks into the generated kernel code [python/test/unit/test_debug.py:16](), which can be enabled via `TRITON_DEBUG=1` [python/test/unit/test_debug.py:69]().

Sources: [python/test/unit/test_debug.py:14-16](), [python/test/unit/test_debug.py:84-88](), [python/test/unit/test_debug.py:57-57]()

### Parameterized Unit Testing
Triton uses extensive parameterization in `pytest` to test across different data types, shapes, and hardware capabilities. The `triton._internal_testing` module provides helpers like `run_in_process` [python/test/unit/test_debug.py:5]() to isolate test executions. Test files like `python/test/unit/test_debug.py` demonstrate the use of `@pytest.mark.parametrize` for comprehensive testing of features like `tl.device_assert` and integer overflow sanitization [python/test/unit/test_debug.py:61-66](), [python/test/unit/test_debug.py:146-156]().

Sources: [python/test/unit/test_debug.py:61-66](), [python/test/unit/test_debug.py:146-156]()

## Debugging and Profiling Tools

Triton provides several specialized tools for inspecting the compilation pipeline and runtime behavior.

### IR Dumping and Inspection
Compilation stages can be inspected by dumping IR at various levels (TTIR, TTGIR, LLIR). The `ASTSource` and `IRSource` classes in the compiler manage the generation and hashing of these representations. Line information is preserved during specialization and compilation, allowing for accurate source-level debugging even with dynamically generated kernels [python/triton_kernels/triton_kernels/specialize.py:160-174]().

**Compilation Debugging Flow**

```mermaid
graph TD
    subgraph "Frontend_IR"
        AST["Python AST"]
        TTIR["Triton IR (tt.*)"]
    end
    
    subgraph "Middle_End_IR"
        TTGIR["TritonGPU IR (ttg.*)"]
    end
    
    subgraph "Backend_IR"
        LLVM["LLVM IR"]
        ASM["PTX / AMDGCN"]
    end
    
    subgraph "Tools"
        CG["CodeGenerator"]
        Compiler["compiler.py"]
        Opt["triton-opt"]
    end

    AST -- "CodeGenerator" --> TTIR
    TTIR -- "Passes" --> TTGIR
    TTGIR -- "Lowering" --> LLVM
    LLVM -- "ptxas / llc" --> ASM

    CG -- "implements" --> AST
    Compiler -- "manages" --> TTIR
    Compiler -- "manages" --> TTGIR
    Opt -- "debugs" --> TTGIR
```

Sources: [python/triton/knobs.py:21-21](), [python/triton_kernels/triton_kernels/specialize.py:117-129]()

### Specialized Sanitizers and Profilers
*   **GSan (Global Sanitizer):** Detects out-of-bounds global memory accesses.
*   **Proton:** A lightweight profiler for Triton kernels that captures performance metrics and hardware traces.
*   **Interpreter:** Provides a CPU-based execution environment for debugging logic errors without GPU hardware.
*   **Overflow Sanitization:** Triton can detect integer overflows (add, mul, sub) when debug mode is enabled [python/test/unit/test_debug.py:146-187](). This is tested using `_run_overflow` [python/test/unit/test_debug.py:98-128]() and `_assert_overflow_result` [python/test/unit/test_debug.py:130-141]().

Sources: [.github/workflows/integration-tests-nvidia.yml:107-117](), [python/test/unit/test_debug.py:98-128]()

## Configuration System and "Knobs"

Triton's behavior is heavily influenced by environment variables and the "knobs" system defined in `triton.knobs`. These control caching, optimization levels, and debug output. The `env_base` and its subclasses (e.g., `env_bool`, `env_str`, `env_int`) provide a structured way to interface with environment variables. The `triton.knobs.refresh_knobs()` function [python/test/unit/test_debug.py:11]() ensures that environment variable changes are picked up.

| Category | Key Variables / Symbols | File Reference |
|----------|-------------------------|----------------|
| **Caching** | `TRITON_CACHE_DIR`, `TRITON_HOME` | [python/triton/knobs.py:109-110](), [python/test/unit/test_knobs.py:109-112]() |
| **Compilation** | `TRITON_ALWAYS_COMPILE`, `TRITON_DEBUG` | [.github/workflows/integration-tests-amd.yml:164-164](), [python/test/unit/test_debug.py:69-69]() |
| **Debugging** | `TRITON_DISABLE_LINE_INFO`, `TRITON_USE_ASSERT_ENABLED_LLVM` | [.github/workflows/integration-tests-amd.yml:46-47]() |
| **Backend Tools** | `TRITON_PTXAS_PATH`, `TRITON_LLC_PATH` | [python/triton/knobs.py:194-201]() |

Sources: [python/triton/knobs.py:24-150](), [python/test/unit/test_knobs.py:10-42]()

## Summary of Testing Utilities

The `Makefile` and GitHub Actions workflows provide a centralized interface for running the various test suites:

*   **LIT Tests:** MLIR regression tests using `lit`.
*   **Unit Tests:** Python-based unit tests for core language and runtime. `pytest` is the primary runner [pytest.ini:2-2](), with `pytest-instafail` and `pytest-xdist` for improved reporting and parallel execution [python/test-requirements.txt:6-7]().
*   **Integration Tests:** End-to-end tests running on specific hardware (NVIDIA A100/H100/GB200, AMD GFX90a/942/950).
*   **Warmup Runner:** `triton._test_runner` is used to warm up the Triton compile cache to speed up subsequent CI steps.

Sources: [.github/workflows/integration-tests-amd.yml:119-144](), [.github/workflows/integration-tests-nvidia.yml:92-121]()

---

# Page: Testing Framework and Test Structure

# Testing Framework and Test Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/requirements.txt](docs/requirements.txt)
- [pytest.ini](pytest.ini)
- [python/test-requirements.txt](python/test-requirements.txt)
- [python/test/conftest.py](python/test/conftest.py)
- [python/test/unit/instrumentation/test_gpuhello.py](python/test/unit/instrumentation/test_gpuhello.py)
- [python/test/unit/test_debug.py](python/test/unit/test_debug.py)
- [python/triton/_compile_warmup.py](python/triton/_compile_warmup.py)
- [python/triton/_compile_warmup_state.py](python/triton/_compile_warmup_state.py)
- [python/triton/_internal_testing.py](python/triton/_internal_testing.py)
- [python/triton_kernels/tests/conftest.py](python/triton_kernels/tests/conftest.py)
- [python/triton_kernels/tests/test_specialize.py](python/triton_kernels/tests/test_specialize.py)
- [python/triton_kernels/triton_kernels/specialize.py](python/triton_kernels/triton_kernels/specialize.py)
- [python/triton_kernels/triton_kernels/tensor_details/layout_details/scale.py](python/triton_kernels/triton_kernels/tensor_details/layout_details/scale.py)
- [python/triton_kernels/triton_kernels/testing.py](python/triton_kernels/triton_kernels/testing.py)
- [test/TritonGPU/loop-pipeline-async-latencies.mlir](test/TritonGPU/loop-pipeline-async-latencies.mlir)
- [test/TritonGPU/loop-pipeline-cuda.mlir](test/TritonGPU/loop-pipeline-cuda.mlir)
- [test/TritonGPU/samples/descriptor-matmul-pipeline.mlir](test/TritonGPU/samples/descriptor-matmul-pipeline.mlir)
- [test/TritonGPU/samples/descriptor-matmul-pipeline.mlir.in](test/TritonGPU/samples/descriptor-matmul-pipeline.mlir.in)
- [test/TritonGPU/samples/simulated-grouped-gemm.mlir](test/TritonGPU/samples/simulated-grouped-gemm.mlir)
- [test/TritonGPU/samples/simulated-grouped-gemm.mlir.in](test/TritonGPU/samples/simulated-grouped-gemm.mlir.in)
- [utils/generate-test-checks.py](utils/generate-test-checks.py)

</details>



This document covers Triton's testing infrastructure, including unit tests, MLIR lit tests, and integration tests. The testing framework ensures correctness across the compiler pipeline—from Python AST to MLIR dialects (TTIR, TTGIR) and finally to GPU binaries—while providing utilities for performance benchmarking and autotuning validation.

## Test Organization and Structure

Triton's test suite is organized into Python-based unit/integration tests and C++-based MLIR regression tests.

### Directory Structure

```mermaid
graph TD
    subgraph "Triton Repository Root"
        TRITON_ROOT["/"]

        PYTHON_TESTS["python/test/"]
        MLIR_TESTS["test/"]
        TRITON_KERNELS_TESTS["python/triton_kernels/tests/"]
        TUTORIALS["python/tutorials/"]

        TRITON_ROOT --> PYTHON_TESTS
        TRITON_ROOT --> MLIR_TESTS
        TRITON_ROOT --> TRITON_KERNELS_TESTS
        TRITON_ROOT --> TUTORIALS

        subgraph "Python Test Suite"
            PYTHON_TESTS --> UNIT["unit/"]
            UNIT --> LANG["language/"]
            UNIT --> RUNTIME["runtime/"]
            PYTHON_TESTS --> INT["integration/"]
        end

        subgraph "MLIR Lit Suite"
            MLIR_TESTS --> TTIR["Triton/"]
            MLIR_TESTS --> TTGIR["TritonGPU/"]
            MLIR_TESTS --> CONV["Conversion/"]
        end
    end
```
Sources: [python/test/unit/runtime/test_autotuner.py:1-9](), [test/CMakeLists.txt:1-20](), [python/triton_kernels/tests/conftest.py:1-11]()

### Test Categories

| Test Category | Location | Purpose |
|---------------|----------|---------|
| **Language Tests** | `python/test/unit/language/` | Validates `triton.language` ops, type annotations, and broadcasting. |
| **Runtime Tests** | `python/test/unit/runtime/` | Tests `JITFunction`, `Autotuner`, and compilation caching. |
| **MLIR Lit Tests** | `test/` | C++ regression tests using `triton-opt` and `FileCheck` for IR transformations. |
| **Triton Kernels Tests** | `python/triton_kernels/tests/` | Tests for the `triton_kernels` library, including specialization and numerics. |
| **Tutorial Tests** | `python/tutorials/` | Serves as both documentation and functional integration tests for major kernels. |

Sources: [python/test/unit/language/test_annotations.py:1-5](), [python/test/unit/runtime/test_autotuner.py:1-8](), [test/CMakeLists.txt:24-32](), [python/triton_kernels/tests/test_specialize.py:43-64]()

## Python Testing Framework

Triton utilizes `pytest` for its Python test suite, integrating hardware-specific markers and deep integration with the JIT runtime.

### Internal Testing Helpers (`triton._internal_testing`)

The `triton._internal_testing` module provides a collection of utilities and environment checks used across the Python test suite.

```mermaid
graph TD
    subgraph "triton._internal_testing"
        A[is_interpreter()] --> B{Environment Check}
        C[random_int()] --> D{Compile Warmup Check}
        E[random_float()] --> D
        F[get_current_target()] --> G{Backend/Target Info}
        G --> H[is_cuda()]
        G --> I[is_hip()]
        G --> J[is_xpu()]
        H --> H1[is_ampere_or_newer()]
        H --> H2[is_hopper_or_newer()]
        H --> H3[is_blackwell()]
        I --> I1[is_hip_cdna2()]
        I --> I2[is_hip_cdna3()]
        I --> I3[is_hip_rdna3()]
        K[numpy_random()] --> L{Generate Random Data}
        M[to_triton()] --> N{Convert to Triton Tensor}
        O[str_to_triton_dtype()] --> P{Convert String to Triton Dtype}
        Q[run_in_process()] --> R{Execute in Subprocess}
    end
```
The `_internal_testing` module provides:
*   **Environment and Hardware Checks**: Functions like `is_interpreter()` [python/triton/_internal_testing.py:36-37](), `is_cuda()` [python/triton/_internal_testing.py:60-62](), `is_hip()` [python/triton/_internal_testing.py:93-95](), and `is_xpu()` [python/triton/_internal_testing.py:150-152]() determine the current execution environment and target hardware, allowing tests to adapt behavior or skip based on platform capabilities. Specific architecture checks like `is_ampere_or_newer()` [python/triton/_internal_testing.py:66-67]() and `is_hip_cdna3()` [python/triton/_internal_testing.py:103-105]() are also available.
*   **Random Data Generation**: `random_int()` [python/triton/_internal_testing.py:40-43](), `random_float()` [python/triton/_internal_testing.py:46-49](), and `numpy_random()` [python/triton/_internal_testing.py:155-182]() generate test data, with special handling for compile warmup states via `is_compile_warmup()` [python/triton/_internal_testing.py:17-17]().
*   **Type Conversion**: `to_triton()` [python/triton/_internal_testing.py:185-201]() converts NumPy arrays to Triton-compatible `torch.Tensor` or `TensorWrapper` objects, handling various data types including `bfloat16` and `float8`. `str_to_triton_dtype()` [python/triton/_internal_testing.py:204-205]() converts string representations to Triton `tl.dtype`.
*   **Subprocess Execution**: `run_in_process()` [python/triton/_internal_testing.py:400-419]() executes a given function in a separate process, which is crucial for isolating tests that modify global state or require specific environment variables, such as `TRITON_DEBUG` [python/test/unit/test_debug.py:68-69]().

Sources: [python/triton/_internal_testing.py:1-498](), [python/test/unit/test_debug.py:5-5]()

### The `triton_kernels.testing` Module
The `triton_kernels.testing` module provides the core utilities for performance measurement and correctness verification within the `triton_kernels` library.

*   **`assert_equal`**: Compares two values or tensors for exact equality, skipping during compile warmup [python/triton_kernels/triton_kernels/testing.py:17-24]().
*   **`assert_close`**: A specialized utility to compare Triton outputs against PyTorch references, handling specific nuances of `bfloat16` and `float8`, and providing detailed error reporting for mismatches [python/triton_kernels/triton_kernels/testing.py:26-88]().
*   **`compute_sanitizer`**: A decorator to run tests with NVIDIA Compute Sanitizer tools (e.g., `memcheck`, `racecheck`) enabled. This helps expose memory access errors and race conditions by launching the test in a subprocess with specific environment variables and `compute-sanitizer` flags [python/triton_kernels/triton_kernels/testing.py:97-172]().

### Autotuner Testing
Tests for the `Autotuner` class ensure that meta-parameter configurations are correctly explored and cached.

```mermaid
graph TD
    subgraph "Autotuning Test Flow"
        CONFIGS["triton.Config(kwargs=...)"] --> AT_DEC["@triton.autotune"]
        AT_DEC --> KERNEL_RUN["_kernel[grid](...)"]
        KERNEL_RUN --> BENCH["do_bench()"]
        BENCH --> CACHE_CHECK["Verify _kernel.cache size"]
    end
```
Sources: [python/test/unit/runtime/test_autotuner.py:26-41](), [python/triton/runtime/autotuner.py:19-39]()

### Specialization Testing (`triton_kernels.specialize`)
The `triton_kernels.specialize` module provides utilities for dynamic kernel specialization, which is tested to ensure correctness and cacheability.

```mermaid
graph TD
    subgraph "Kernel Specialization Flow"
        A[Original JITFunction] --> B{inspect.getsource()}
        B --> C{Parse Source Code}
        C --> D{Extract Header & Body}
        D --> E{Identify Arguments}
        E --> F{Apply Constants & Tuples}
        F --> G{Generate New Source Code}
        G --> H[define_kernel()]
        H --> I[New Specialized JITFunction]
        I --> J{Adjust Line Info}
        J --> K[Return Specialized Kernel]
    end
    subgraph "Cacheable Kernel"
        CK[cacheable(f)] --> CK1{Call f()}
        CK1 --> CK2{Set __name__, __module__, __qualname__}
        CK2 --> CK3{Return JITFunction}
    end
```
The `specialize()` function [python/triton_kernels/triton_kernels/specialize.py:81-175]() takes an existing `JITFunction`, a module, constants, and tuples to generate a new, specialized kernel. It dynamically constructs new source code by injecting `tl.constexpr` definitions and adjusting the function signature. The `define_kernel()` helper [python/triton_kernels/triton_kernels/specialize.py:32-65]() is used to compile this new source. Crucially, `specialize()` also adjusts line number metadata to ensure debugging and profiling tools correctly map back to the original source [python/triton_kernels/triton_kernels/specialize.py:162-174]().

The `@cacheable` decorator [python/triton_kernels/triton_kernels/specialize.py:11-29]() is used to make dynamically generated kernels compatible with Triton's caching mechanism. Tests like `test_cacheable` [python/triton_kernels/tests/test_specialize.py:93-150]() verify that specialized kernels are correctly cached and preloaded, and that line information is preserved for debugging.

Sources: [python/triton_kernels/triton_kernels/specialize.py:1-212](), [python/triton_kernels/tests/test_specialize.py:11-150]()

## MLIR Lit Tests

The MLIR-based tests reside in the `test/` directory and are driven by LLVM's `lit` tool. These tests verify the IR transformation passes (e.g., layout conversion, pipelining).

### Build System Integration
The C++ test suite is configured via CMake. It defines `check-triton-lit-tests` which depends on compiler tools like `triton-opt` and `triton-llvm-opt` [test/CMakeLists.txt:15-28]().

### FileCheck Verification
Tests use `FileCheck` to scan the output of `triton-opt` for expected IR patterns. For example, `test_int_annotation` in the Python suite also inspects generated TTIR for specific `arith` instructions [python/test/unit/language/test_annotations.py:34-38]().

MLIR lit tests often use `.mlir.in` files as input, which are then processed by `triton-opt` and checked against `.mlir` files containing `CHECK` directives. This is evident in samples like `descriptor-matmul-pipeline.mlir.in` [test/TritonGPU/samples/descriptor-matmul-pipeline.mlir.in:1-57]() and its corresponding `descriptor-matmul-pipeline.mlir` [test/TritonGPU/samples/descriptor-matmul-pipeline.mlir:1-73](), which verify the output of passes like `-tritongpu-assign-latencies`, `-tritongpu-schedule-loops`, and `-tritongpu-pipeline`.

Sources: [test/TritonGPU/samples/descriptor-matmul-pipeline.mlir:1-73](), [test/TritonGPU/samples/descriptor-matmul-pipeline.mlir.in:1-57](), [test/TritonGPU/samples/simulated-grouped-gemm.mlir:1-78]()

## Performance and Tutorial Tests

Triton kernels in the `tutorials/` directory act as high-level integration tests. They demonstrate best practices and are often used for benchmarking against vendor libraries (cuBLAS/rocBLAS).

*   **Vector Add**: Basic SPMD programming model test [python/tutorials/01-vector-add.py:29-55]().
*   **Fused Softmax**: Tests SRAM-resident reductions and kernel fusion benefits [python/tutorials/02-fused-softmax.py:84-110]().
*   **Matrix Multiplication**: Validates block-level tiling, pointer arithmetic, and L2 cache optimization via `GROUP_SIZE_M` [python/tutorials/03-matrix-multiplication.py:164-178]().
*   **Fused Attention**: A complex test case for Flash Attention v2, testing warp specialization and hardware-specific TMA descriptors on Hopper/Blackwell [python/tutorials/06-fused-attention.py:47-53](), [python/tutorials/06-fused-attention.py:178-188]().

## Code Quality and CI Infrastructure

Triton enforces strict code quality through a `pre-commit` configuration that orchestrates several tools:

*   **Ruff**: Used for linting Python code across the core library and backend directories [.pre-commit-config.yaml:20-25]().
*   **Clang-Format**: Ensures consistent C++ style for the compiler core [.pre-commit-config.yaml:37-40]().
*   **MyPy**: Performs static type checking on runtime components like `knobs.py` and `driver.py` [pyproject.toml:5-15]().
*   **YAML Anchor Expansion**: A custom hook to manage complex GitHub Action workflows by exploding YAML anchors [.pre-commit-config.yaml:50-64]().

Sources: [.pre-commit-config.yaml:1-77](), [pyproject.toml:1-40]()

---

# Page: CI/CD Pipeline and Integration Tests

# CI/CD Pipeline and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.github/workflows/integration-tests-amd.yml](.github/workflows/integration-tests-amd.yml)
- [.github/workflows/integration-tests-nvidia.yml](.github/workflows/integration-tests-nvidia.yml)
- [.github/workflows/llvm-build.yml](.github/workflows/llvm-build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/runner-preparation.yml](.github/workflows/runner-preparation.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [cmake/llvm-build-info.json](cmake/llvm-build-info.json)
- [docs/getting-started/installation.rst](docs/getting-started/installation.rst)
- [docs/python-api/triton.language.rst](docs/python-api/triton.language.rst)
- [python/test/microbenchmark/consan_performance.py](python/test/microbenchmark/consan_performance.py)
- [python/test/microbenchmark/consan_performance_baselines.json](python/test/microbenchmark/consan_performance_baselines.json)
- [scripts/build-llvm-project.sh](scripts/build-llvm-project.sh)

</details>



## Purpose and Scope

This page documents Triton's GitHub Actions-based CI/CD infrastructure, covering LLVM compilation, Python wheel distribution, documentation generation, and test execution. The CI/CD system manages dependencies across multiple platforms, automates binary artifact generation, and validates compiler correctness through integration testing on NVIDIA and AMD hardware.

For information about local test execution and test structure, see page 7.1. For debugging environment variables and profiling utilities, see page 7.3 and 7.4.

## CI/CD Infrastructure Overview

Triton's CI/CD consists of several primary workflows implemented as GitHub Actions YAML files:

**Main CI/CD Workflows**

| Workflow File | Primary Purpose | Trigger Conditions |
|--------------|----------------|-------------------|
| `llvm-build.yml` | Build LLVM/MLIR binaries for multiple platforms | Push to `main` with changes to `cmake/llvm-build-info.json` |
| `wheels.yml` | Build Python wheels with manylinux compatibility | Daily at 08:00 UTC, manual dispatch, or PRs affecting the workflow |
| `ci.yml` | Main integration test driver | Pull requests, pushes to main |

The workflows execute on a variety of runners: GitHub-hosted Ubuntu/macOS/Windows, and self-hosted GPU nodes (NVIDIA A100, H100, GB200; AMD gfx90a, gfx942, gfx950).

**CI/CD Workflow Architecture Diagram**

```mermaid
graph TB
    subgraph "Trigger_Sources"
        trigger_llvm["cmake/llvm-build-info.json change"]
        trigger_wheels["Cron: 0 8 * * *<br/>workflow_dispatch"]
        trigger_ci["Pull Request<br/>Push to main"]
    end
    
    subgraph "llvm-build.yml"
        llvm_matrix["Build Matrix Job<br/>Ubuntu/AlmaLinux/macOS/Windows"]
        llvm_build["cmake + ninja build<br/>LLVM_TARGETS_TO_BUILD=host;NVPTX;AMDGPU"]
        llvm_upload["Upload to Azure Blob Storage<br/>oaitriton/public/llvm-builds"]
    end
    
    subgraph "ci.yml_&_Integration_Tests"
        prep["Runner Preparation<br/>detect-change & detect-time"]
        cuda_test["integration-tests-nvidia.yml<br/>A100, H100, GB200"]
        amd_test["integration-tests-amd.yml<br/>gfx90a, gfx942, gfx950"]
        macos_build["build-macos.yml"]
    end
    
    subgraph "Artifacts_&_Feeds"
        llvm_tarballs["llvm-{hash}-{os}-{arch}.tar.gz"]
        wheel_files["triton-*.whl<br/>Azure DevOps Triton-Nightly"]
        test_reports["Pytest/Lit results"]
    end
    
    trigger_llvm --> llvm_matrix
    llvm_matrix --> llvm_build
    llvm_build --> llvm_upload
    llvm_upload --> llvm_tarballs
    
    trigger_ci --> prep
    prep --> cuda_test
    prep --> amd_test
    prep --> macos_build
    
    cuda_test --> test_reports
    amd_test --> test_reports
    
    trigger_wheels --> wheel_files
```
Sources: [.github/workflows/llvm-build.yml:1-13](), [.github/workflows/wheels.yml:1-9](), [.github/workflows/runner-preparation.yml:1-111]()

## LLVM Build Pipeline

The LLVM build pipeline (`llvm-build.yml`) builds LLVM, MLIR, and lld from a pinned commit hash. This workflow produces platform-specific LLVM binaries that are consumed during wheel builds and integration tests.

### LLVM Build Matrix

The workflow builds LLVM for 8 platform configurations:

| Platform | Runner | Architecture | Container |
|----------|--------|--------------|-----------|
| Ubuntu 22.04 | `ubuntu-22.04` | x64 | None |
| Ubuntu 22.04 ARM64 | `ubuntu-22.04-arm` | arm64 | None |
| AlmaLinux 8 | `ubuntu-22.04` | x64 | `almalinux:8.10` |
| AlmaLinux 8 ARM64 | `ubuntu-22.04-arm` | arm64 | `almalinux:8.10` |
| MacOS X64 | `macos-15-intel` | x64 | None |
| MacOS ARM64 | `macos-15` | arm64 | None |
| Windows 2022 | `windows-2022` | x64 | None |
| Windows 11 ARM64 | `windows-11-arm` | arm64 | None |

Sources: [.github/workflows/llvm-build.yml:33-41]()

### LLVM Build Configuration

The workflow configures LLVM with specific components required by Triton. The distribution components are defined in the environment:

```bash
LLVM_DISTRIBUTION_COMPONENTS="llvm-headers;llvm-libraries;cmake-exports;mlir-headers;mlir-libraries;mlir-cmake-exports;lld-headers;lld-libraries;lld-cmake-exports;clang;clang-resource-headers;FileCheck;not;split-file;llc;opt;llvm-config;mlir-tblgen;mlir-translate"
```

Key CMake flags include:
- `-DLLVM_ENABLE_PROJECTS="mlir;llvm;lld;clang"` [.github/workflows/llvm-build.yml:148]()
- `-DLLVM_TARGETS_TO_BUILD="host;NVPTX;AMDGPU"` [.github/workflows/llvm-build.yml:151]()
- `-DLLVM_ENABLE_ASSERTIONS=ON` [.github/workflows/llvm-build.yml:146]()
- `-DCMAKE_INSTALL_PREFIX="${{ env.llvm_install_dir }}"` [.github/workflows/llvm-build.yml:142]()

Sources: [.github/workflows/llvm-build.yml:17-17](), [.github/workflows/llvm-build.yml:138-154]()

### LLVM Commit Hash Management

The LLVM version is tracked in `cmake/llvm-build-info.json`. The workflow extracts the hash using `jq` to determine the checkout revision:

```bash
LLVM_COMMIT_HASH="$(jq -r '.llvm_hash' llvm-build/cmake/llvm-build-info.json)"
```
Sources: [cmake/llvm-build-info.json:1-5](), [.github/workflows/llvm-build.yml:61-63]()

## Integration Testing Pipeline

Triton uses a multi-stage integration testing pipeline triggered on pull requests and post-submit.

### Runner Preparation

The `runner-preparation.yml` workflow determines whether to run integration tests based on the event type and file changes.
- **Pre-submit**: Always enabled for PRs [.github/workflows/runner-preparation.yml:23-25]().
- **Post-submit**: Enabled if `cmake/` files changed or if >=4 hours have passed since the last successful run [.github/workflows/runner-preparation.yml:92-98]().
- **Matrix Generation**: It outputs matrices for NVIDIA, AMD, and MacOS runners based on the repository path [.github/workflows/runner-preparation.yml:103-111]().

Sources: [.github/workflows/runner-preparation.yml:21-111]()

### NVIDIA Integration Tests

The `integration-tests-nvidia.yml` workflow runs on A100, H100, and GB200 runners.

**NVIDIA Test Suite Execution**
1. **`make dev-install`**: Performs one-time setup and local installation [.github/workflows/integration-tests-nvidia.yml:89]().
2. **`make test-lit`**: Runs MLIR-based lit tests [.github/workflows/integration-tests-nvidia.yml:93]().
3. **`make test-warmup`**: Warms the Triton compile cache to speed up subsequent tests [.github/workflows/integration-tests-nvidia.yml:104]().
4. **`make test-unit`**: Runs Python unit tests with `NUM_PROCS=24` [.github/workflows/integration-tests-nvidia.yml:111]().
5. **`make test-gsan test-interpret`**: Runs Global Memory Sanitizer and interpreter tests [.github/workflows/integration-tests-nvidia.yml:113]().
6. **`make test-regression`**: Validates against known regressions [.github/workflows/integration-tests-nvidia.yml:115]().
7. **`make test-gluon`**: Runs experimental Gluon frontend tests [.github/workflows/integration-tests-nvidia.yml:119]().

Sources: [.github/workflows/integration-tests-nvidia.yml:89-119]()

### AMD Integration Tests

The `integration-tests-amd.yml` workflow targets AMD GPUs including `gfx90a`, `gfx942`, and `gfx950`.

**AMD Specific Test Logic**
- Uses `rocm/pytorch` Docker containers with specific device mappings [.github/workflows/integration-tests-amd.yml:19-40]().
- **Warmup**: Uses `python3 -m triton._test_runner warmup` for specific targets like `python/test/gluon` and `python/triton_kernels/tests` [.github/workflows/integration-tests-amd.yml:135-144]().
- **HIP Integration**: Installs `hip-python` from test PyPI [.github/workflows/integration-tests-amd.yml:153]().
- **Test Execution**: Runs `pytest` on `third_party/amd/python/test/` while ignoring specific flaky or architecture-incompatible tests [.github/workflows/integration-tests-amd.yml:159-163]().

Sources: [.github/workflows/integration-tests-amd.yml:11-166]()

## Python Wheel Build Pipeline

The wheel build pipeline (`wheels.yml`) creates distributable Python packages for multiple architectures.

### Wheel Build Matrix

| Configuration | Runner | Architecture |
|--------------|--------|--------------|
| x86_64 | `self-hosted, CPU` | x86_64 |
| ARM64 | `ubuntu-22.04-arm` | aarch64 |

Sources: [.github/workflows/wheels.yml:21-23]()

### Build Process and cibuildwheel

Triton uses `cibuildwheel` to generate manylinux-compatible wheels:
- **Environment**: `MAX_JOBS=4` is used to prevent OOM during compilation [.github/workflows/wheels.yml:81]().
- **Stable ABI**: Builds a single abi3 wheel on Python 3.12+ using `TRITON_STABLE_ABI=ON` [.github/workflows/wheels.yml:110-113]().
- **Toolchain**: Uses `dnf install clang lld -y` inside the `manylinux_2_28` image [.github/workflows/wheels.yml:91]().
- **Repair**: `auditwheel repair` is configured to exclude `libtriton.so` to keep wheel size manageable [.github/workflows/wheels.yml:97]().

Sources: [.github/workflows/wheels.yml:72-113]()

## Code Entity Association

The following diagrams bridge the natural language workflow names with the actual code entities (Make targets, environment variables, and scripts) they invoke.

**Workflow to Code Entity Mapping**

```mermaid
graph LR
    subgraph "GitHub_Actions_Workflows"
        W_CUDA[".github/workflows/integration-tests-nvidia.yml"]
        W_AMD[".github/workflows/integration-tests-amd.yml"]
        W_WHEEL[".github/workflows/wheels.yml"]
        W_LLVM[".github/workflows/llvm-build.yml"]
        W_MACOS[".github/workflows/build-macos.yml"]
    end

    subgraph "Code_Entities_(Makefile_/_Scripts)"
        M_DEV["make dev-install"]
        M_LIT["make test-lit"]
        M_UNIT["make test-unit"]
        M_WARM["make test-warmup"]
        S_LLVM["scripts/build-llvm-project.sh"]
        S_SETUP["python/setup.py"]
    end

    W_CUDA --> M_DEV
    W_CUDA --> M_LIT
    W_CUDA --> M_UNIT
    W_CUDA --> M_WARM
    
    W_AMD --> M_DEV
    W_AMD --> M_LIT
    
    W_MACOS --> M_DEV
    
    W_LLVM --> S_LLVM
    W_WHEEL --> S_SETUP
```
Sources: [.github/workflows/integration-tests-nvidia.yml:89-106](), [.github/workflows/integration-tests-amd.yml:116-120](), [scripts/build-llvm-project.sh:1-47](), [.github/workflows/wheels.yml:108-108](), [.github/workflows/build-macos.yml:114]()

**Build Configuration Environment Variables**

```mermaid
graph TD
    subgraph "Environment_Variables"
        ENV_LLD["TRITON_BUILD_WITH_CLANG_LLD"]
        ENV_CCACHE["TRITON_BUILD_WITH_CCACHE"]
        ENV_ASSERT["TRITON_USE_ASSERT_ENABLED_LLVM"]
        ENV_JOBS["MAX_JOBS"]
        ENV_O1["TRITON_BUILD_WITH_O1"]
    end

    subgraph "Build_Logic"
        S_LLVM_SH["scripts/build-llvm-project.sh"]
        P_SETUP["python/setup.py"]
        C_MAKE["CMakeLists.txt"]
    end

    ENV_LLD --> S_LLVM_SH
    ENV_LLD --> P_SETUP
    ENV_CCACHE --> P_SETUP
    ENV_JOBS --> P_SETUP
    ENV_ASSERT --> C_MAKE
    ENV_O1 --> P_SETUP
```
Sources: [scripts/build-llvm-project.sh:18-27](), [.github/workflows/integration-tests-nvidia.yml:24-26](), [README.md:119-131](), [.github/workflows/build-macos.yml:97-97]()

## Caching Strategy

To maintain fast CI cycles, Triton utilizes several caching mechanisms:
- **Dependency Cache**: Build dependencies (LLVM, NVIDIA toolchain, JSON) are cached based on SHA256 hashes of configuration files like `cmake/llvm-info.json` [.github/workflows/integration-tests-nvidia.yml:37-65]().
- **ccache**: Enabled via `TRITON_BUILD_WITH_CCACHE: "true"` to speed up C++ compilation across workflow runs [.github/workflows/integration-tests-nvidia.yml:24]().
- **sccache**: Specifically used during the LLVM build pipeline for distributed compilation caching [.github/workflows/llvm-build.yml:141]().
- **Compile Trace Cache**: The `TRITON_CI_COMPILE_TRACE_DIR` is used during warmup to track and report on compile cache completeness [.github/workflows/integration-tests-nvidia.yml:97-104]().

Sources: [.github/workflows/integration-tests-nvidia.yml:24-65](), [.github/workflows/llvm-build.yml:141-141](), [.github/workflows/integration-tests-amd.yml:127-130]()

---

# Page: Debugging and Profiling Tools

# Debugging and Profiling Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/test/unit/language/test_line_info.py](python/test/unit/language/test_line_info.py)
- [python/test/unit/tools/test_slice_kernel.py](python/test/unit/tools/test_slice_kernel.py)
- [python/test/unit/tools/test_stable_toposort.py](python/test/unit/tools/test_stable_toposort.py)
- [python/test/unit/tools/test_triton_to_gluon.py](python/test/unit/tools/test_triton_to_gluon.py)
- [python/triton/tools/triton_to_gluon_translator/amd_helpers.py](python/triton/tools/triton_to_gluon_translator/amd_helpers.py)
- [python/triton/tools/triton_to_gluon_translator/blackwell_helpers.py](python/triton/tools/triton_to_gluon_translator/blackwell_helpers.py)
- [python/triton/tools/triton_to_gluon_translator/common_helpers.py](python/triton/tools/triton_to_gluon_translator/common_helpers.py)
- [python/triton/tools/triton_to_gluon_translator/hopper_helpers.py](python/triton/tools/triton_to_gluon_translator/hopper_helpers.py)
- [python/triton/tools/triton_to_gluon_translator/inline_helpers.py](python/triton/tools/triton_to_gluon_translator/inline_helpers.py)
- [python/triton/tools/triton_to_gluon_translator/nvidia_helpers.py](python/triton/tools/triton_to_gluon_translator/nvidia_helpers.py)
- [python/triton/tools/triton_to_gluon_translator/slice_kernel.py](python/triton/tools/triton_to_gluon_translator/slice_kernel.py)
- [python/triton/tools/triton_to_gluon_translator/target.py](python/triton/tools/triton_to_gluon_translator/target.py)
- [python/triton/tools/triton_to_gluon_translator/translator.py](python/triton/tools/triton_to_gluon_translator/translator.py)
- [python/triton_kernels/pyproject.toml](python/triton_kernels/pyproject.toml)
- [test/Conversion/cvt_to_llvm.mlir](test/Conversion/cvt_to_llvm.mlir)
- [third_party/proton/README.md](third_party/proton/README.md)
- [third_party/proton/csrc/Proton.cpp](third_party/proton/csrc/Proton.cpp)
- [third_party/proton/csrc/include/Data/Metric.h](third_party/proton/csrc/include/Data/Metric.h)
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h](third_party/proton/csrc/include/Profiler/GPUProfiler.h)
- [third_party/proton/csrc/include/Profiler/Graph.h](third_party/proton/csrc/include/Profiler/Graph.h)
- [third_party/proton/csrc/include/Session/Session.h](third_party/proton/csrc/include/Session/Session.h)
- [third_party/proton/csrc/lib/Data/Data.cpp](third_party/proton/csrc/lib/Data/Data.cpp)
- [third_party/proton/csrc/lib/Data/Metric.cpp](third_party/proton/csrc/lib/Data/Metric.cpp)
- [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp](third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp)
- [third_party/proton/csrc/lib/Profiler/Graph.cpp](third_party/proton/csrc/lib/Profiler/Graph.cpp)
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp](third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp)
- [third_party/proton/csrc/lib/Session/Session.cpp](third_party/proton/csrc/lib/Session/Session.cpp)
- [third_party/proton/proton/flags.py](third_party/proton/proton/flags.py)
- [third_party/proton/proton/metric.py](third_party/proton/proton/metric.py)
- [third_party/proton/proton/profile.py](third_party/proton/proton/profile.py)
- [third_party/proton/proton/proton.py](third_party/proton/proton/proton.py)
- [third_party/proton/proton/scope.py](third_party/proton/proton/scope.py)
- [third_party/proton/proton/specs.py](third_party/proton/proton/specs.py)
- [third_party/proton/proton/viewer.py](third_party/proton/proton/viewer.py)
- [third_party/proton/test/examples/cuda.json](third_party/proton/test/examples/cuda.json)
- [third_party/proton/test/examples/hip.json](third_party/proton/test/examples/hip.json)
- [third_party/proton/test/helper.py](third_party/proton/test/helper.py)
- [third_party/proton/test/helper_kernels.py](third_party/proton/test/helper_kernels.py)
- [third_party/proton/test/subprocess_utils.py](third_party/proton/test/subprocess_utils.py)
- [third_party/proton/test/test_api.py](third_party/proton/test/test_api.py)
- [third_party/proton/test/test_cmd.py](third_party/proton/test/test_cmd.py)
- [third_party/proton/test/test_lib.py](third_party/proton/test/test_lib.py)
- [third_party/proton/test/test_profile.py](third_party/proton/test/test_profile.py)
- [third_party/proton/test/test_viewer.py](third_party/proton/test/test_viewer.py)

</details>



This page provides technical details on the debugging and profiling tools integrated into the Triton compiler. It covers the Proton profiler, Concurrency Sanitizer (ConSan), Floating-Point Sanitizer (FPSan), Global Memory Sanitizer (GSan), and various IR inspection mechanisms.

## Proton Profiler

Proton is a lightweight profiling framework for Triton that records Python context, user annotations, Triton launch metadata, and GPU kernel metrics.

### System Architecture and Data Flow

Proton operates by intercepting kernel launches and collecting hardware metrics via backend-specific APIs (CUPTI for NVIDIA, RocTracer/RocprofSDK for AMD).

```mermaid
graph TD
    subgraph "Python Frontend"
        PStart["proton.start()"]
        PScope["proton.scope()"]
        PLaunch["triton.jit launch hook"]
    end

    subgraph "C++ Core (libproton)"
        Session["proton::Session"]
        Data["proton::Data (TreeData/TraceData)"]
        Profiler["proton::GPUProfiler"]
    end

    subgraph "Backend APIs"
        CUPTI["CUPTI (NVIDIA)"]
        RocT["RocTracer (AMD)"]
        RocProfSDK["RocprofSDK (AMD)"]
    end

    PStart --> Session
    PScope --> Data
    PLaunch --> Profiler
    Profiler --> CUPTI
    Profiler --> RocT
    Profiler --> RocProfSDK
    CUPTI --> Data
    RocT --> Data
    RocProfSDK --> Data
    Data --> Output["profile.hatchet / profile.chrome_trace"]
```
Sources: [third_party/proton/proton/profile.py:33-58](), [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:39-168](), [third_party/proton/csrc/lib/Data/Data.cpp:147-183]()

### Implementation Details
*   **Context Tracking**: Proton uses a `TreeData` structure to maintain a calling context tree (CCT). Each node in the tree represents a unique stack trace or logical scope defined via `proton.scope`.
    *   `SessionManager::enterScope` and `SessionManager::exitScope` manage the current context ID [third_party/proton/csrc/lib/Session/Session.cpp:170-181]().
*   **Kernel Correlation**: Proton correlates host-side launches with device-side activity using Correlation IDs provided by the driver.
    *   In `CuptiProfiler.cpp`, `processActivityKernel` matches `correlationId` to an `externId` (the context ID) to attribute metrics to the correct tree node [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:55-100]().
    *   Similarly, `processActivityKernel` in `RoctracerProfiler.cpp` handles correlation for HIP kernels [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:94-142]().
*   **Metrics**: Supports time (ns), FLOPS, and memory bandwidth. The `proton-viewer` utility derives utilization metrics like "util" (roofline percentage) [third_party/proton/proton/viewer.py:77-105]().
*   **Session Management**: Multiple profiling sessions can be active concurrently, each with its own configuration and output file [third_party/proton/test/test_api.py:71-90]().
*   **CUDAGraph Support**: Proton can profile kernels launched within CUDA graphs, correctly attributing metrics to the graph replay events [third_party/proton/test/test_profile.py:101-179]().

For details, see [Proton Profiler Architecture](#7.3.1).
Sources: [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:55-100](), [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:94-142](), [third_party/proton/proton/viewer.py:77-105](), [third_party/proton/test/test_api.py:71-90](), [third_party/proton/test/test_profile.py:101-179](), [third_party/proton/csrc/lib/Session/Session.cpp:170-181]()

## Sanitizers: ConSan, FpSan, and GSan

Triton includes several sanitizers to help detect common programming errors in GPU kernels. These are implemented as MLIR passes that instrument the Triton IR.

### Concurrency Sanitizer (ConSan)

ConSan is an instrumentation-based tool designed to detect race conditions and synchronization errors in Triton kernels, particularly for advanced features like Hopper/Blackwell Warp Specialization and TMA.

```mermaid
graph TD
    subgraph "MLIR Pass: TritonInstrumentConcurrencySanitizer"
        Detect["Detect Shared Mem Ops"]
        Plan["BufferStatePlan Generation"]
        Insert["Insert Lock/Release Ops"]
        Alloc["ttg.global_scratch_alloc"]
    end

    subgraph "Runtime Verification Logic"
        Lock["tti.experimental_lock_acquire"]
        Verify["Verify Visibility Bitsets"]
        Release["tti.experimental_lock_release"]
    end

    Detect --> Plan
    Plan --> Insert
    Insert --> Lock
    Lock --> Verify
    Verify --> Release
```
Sources: [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:48-70](), [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:163-188](), [lib/Dialect/TritonInstrument/IR/Utility.cpp:80-114]()

### Floating-Point Sanitizer (FPSan)

FPSan detects numerical instabilities such as NaNs or Infs by emulating high-precision arithmetic or inserting checks during kernel execution.

### Global Memory Sanitizer (GSan)

GSan (Global Sanitizer) is a tool for detecting out-of-bounds (OOB) accesses in global memory.

For details, see [Sanitizers: ConSan, FpSan, and GSan](#7.3.2).
Sources: [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:48-70](), [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:163-188](), [lib/Dialect/TritonInstrument/IR/Utility.cpp:80-114]()

## IR Dumping and Inspection

The Triton compiler provides several mechanisms to inspect the Intermediate Representation (IR) at different stages of the pipeline.

### Dumping Mechanisms
| Tool | Environment Variable | Description |
| :--- | :--- | :--- |
| **MLIR Dump** | `MLIR_ENABLE_DUMP=1` | Dumps IR before/after every MLIR pass to stderr or `MLIR_DUMP_PATH`. |
| **LLVM Dump** | `LLVM_IR_ENABLE_DUMP=1` | Dumps the generated LLVM IR before backend compilation. |
| **Kernel Dump** | `TRITON_KERNEL_DUMP=1` | Saves all IR stages (`.ttir`, `.ttgir`, `.llir`) and assembly (`.ptx`, `.amdgcn`) to `TRITON_DUMP_DIR`. |

### Kernel Override Mechanism
Users can override the compiler's generated code by providing custom IR files in a specific directory.
1.  Set `TRITON_KERNEL_OVERRIDE=1`.
2.  Place a modified IR file (e.g., `kernel.ttgir`) in the directory specified by `TRITON_OVERRIDE_DIR`.
3.  The compiler will detect the file matching the kernel's hash and use it instead of proceeding with the standard compilation flow.

### Line Information
Triton preserves Python source line information through the compilation process, making it possible to debug generated assembly code with references back to the original Python kernel. This is crucial for understanding where performance bottlenecks or errors originate. The `get_disassembler_command_and_debug_line_format` function helps retrieve backend-specific disassembler tools and debug line formats [python/test/unit/language/test_line_info.py:77-97](). The `extract_file_lines` function then parses the disassembler output to extract file and line number information [python/test/unit/language/test_line_info.py:100-113]().

Sources: [python/test/unit/language/test_line_info.py:77-97](), [python/test/unit/language/test_line_info.py:100-113]()

## Triton-to-Gluon Translator
The `triton-to-gluon` tool is a translator utility that helps migrate standard Triton kernels to the experimental Gluon frontend, which offers more hardware-explicit control. It performs slicing and transformation of the Python AST to map high-level `triton.language` calls to `triton.experimental.gluon` primitives. This tool is particularly useful for developers looking to leverage advanced hardware features exposed by Gluon.
Sources: [python/triton/tools/triton_to_gluon_translator/translator.py](), [python/triton/tools/triton_to_gluon_translator/slice_kernel.py]()

## Summary Table of Debugging Tools

| Tool | Primary Use Case | Key Environment Variables |
| :--- | :--- | :--- |
| **Proton** | Performance profiling & roofline analysis | `TRITON_PROTON_PROFILE=1` |
| **ConSan** | Detecting race conditions in WS/TMA | `TRITON_INSTRUMENTATION_MODE=consan` |
| **FPSan** | Numerical stability and NaN detection | `TRITON_INSTRUMENTATION_MODE=fpsan` |
| **GSan** | Global memory out-of-bounds detection | `TRITON_GSAN=1` |
| **Interpreter** | Functional debugging with Python breakpoints | `TRITON_INTERPRET=1` |

Sources: [python/test/gluon/test_consan.py:121-131](), [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:14-15]()

---

# Page: Proton Profiler Architecture

# Proton Profiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/amd/backend/include/rocprofiler-sdk/callback_tracing.h](third_party/amd/backend/include/rocprofiler-sdk/callback_tracing.h)
- [third_party/proton/CMakeLists.txt](third_party/proton/CMakeLists.txt)
- [third_party/proton/common/include/TraceDataIO/CircularLayoutParser.h](third_party/proton/common/include/TraceDataIO/CircularLayoutParser.h)
- [third_party/proton/common/include/TraceDataIO/EntryDecoder.h](third_party/proton/common/include/TraceDataIO/EntryDecoder.h)
- [third_party/proton/common/include/TraceDataIO/TraceWriter.h](third_party/proton/common/include/TraceDataIO/TraceWriter.h)
- [third_party/proton/common/lib/TraceDataIO/CircularLayoutParser.cpp](third_party/proton/common/lib/TraceDataIO/CircularLayoutParser.cpp)
- [third_party/proton/common/lib/TraceDataIO/EntryDecoder.cpp](third_party/proton/common/lib/TraceDataIO/EntryDecoder.cpp)
- [third_party/proton/common/lib/TraceDataIO/TraceWriter.cpp](third_party/proton/common/lib/TraceDataIO/TraceWriter.cpp)
- [third_party/proton/csrc/Proton.cpp](third_party/proton/csrc/Proton.cpp)
- [third_party/proton/csrc/include/Data/Data.h](third_party/proton/csrc/include/Data/Data.h)
- [third_party/proton/csrc/include/Data/Metric.h](third_party/proton/csrc/include/Data/Metric.h)
- [third_party/proton/csrc/include/Data/TraceData.h](third_party/proton/csrc/include/Data/TraceData.h)
- [third_party/proton/csrc/include/Data/TreeData.h](third_party/proton/csrc/include/Data/TreeData.h)
- [third_party/proton/csrc/include/Driver/GPU/RocprofApi.h](third_party/proton/csrc/include/Driver/GPU/RocprofApi.h)
- [third_party/proton/csrc/include/Profiler/Cupti/CuptiProfiler.h](third_party/proton/csrc/include/Profiler/Cupti/CuptiProfiler.h)
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h](third_party/proton/csrc/include/Profiler/GPUProfiler.h)
- [third_party/proton/csrc/include/Profiler/Graph.h](third_party/proton/csrc/include/Profiler/Graph.h)
- [third_party/proton/csrc/include/Profiler/Instrumentation/InstrumentationProfiler.h](third_party/proton/csrc/include/Profiler/Instrumentation/InstrumentationProfiler.h)
- [third_party/proton/csrc/include/Profiler/Profiler.h](third_party/proton/csrc/include/Profiler/Profiler.h)
- [third_party/proton/csrc/include/Profiler/RocprofSDK/RocprofSDKPCSampling.h](third_party/proton/csrc/include/Profiler/RocprofSDK/RocprofSDKPCSampling.h)
- [third_party/proton/csrc/include/Profiler/RocprofSDK/RocprofSDKProfiler.h](third_party/proton/csrc/include/Profiler/RocprofSDK/RocprofSDKProfiler.h)
- [third_party/proton/csrc/include/Profiler/Roctracer/RoctracerProfiler.h](third_party/proton/csrc/include/Profiler/Roctracer/RoctracerProfiler.h)
- [third_party/proton/csrc/include/Session/Session.h](third_party/proton/csrc/include/Session/Session.h)
- [third_party/proton/csrc/lib/Data/Data.cpp](third_party/proton/csrc/lib/Data/Data.cpp)
- [third_party/proton/csrc/lib/Data/Metric.cpp](third_party/proton/csrc/lib/Data/Metric.cpp)
- [third_party/proton/csrc/lib/Data/TraceData.cpp](third_party/proton/csrc/lib/Data/TraceData.cpp)
- [third_party/proton/csrc/lib/Data/TreeData.cpp](third_party/proton/csrc/lib/Data/TreeData.cpp)
- [third_party/proton/csrc/lib/Driver/GPU/RocprofApi.cpp](third_party/proton/csrc/lib/Driver/GPU/RocprofApi.cpp)
- [third_party/proton/csrc/lib/Profiler/CMakeLists.txt](third_party/proton/csrc/lib/Profiler/CMakeLists.txt)
- [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp](third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp)
- [third_party/proton/csrc/lib/Profiler/GPUProfiler.cpp](third_party/proton/csrc/lib/Profiler/GPUProfiler.cpp)
- [third_party/proton/csrc/lib/Profiler/Graph.cpp](third_party/proton/csrc/lib/Profiler/Graph.cpp)
- [third_party/proton/csrc/lib/Profiler/Instrumentation/InstrumentationProfiler.cpp](third_party/proton/csrc/lib/Profiler/Instrumentation/InstrumentationProfiler.cpp)
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp](third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp)
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKPCSampling.cpp](third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKPCSampling.cpp)
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKPCSamplingSourceLocations.cpp](third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKPCSamplingSourceLocations.cpp)
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp](third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp)
- [third_party/proton/csrc/lib/Session/Session.cpp](third_party/proton/csrc/lib/Session/Session.cpp)
- [third_party/proton/proton/metric.py](third_party/proton/proton/metric.py)
- [third_party/proton/proton/profile.py](third_party/proton/proton/profile.py)
- [third_party/proton/proton/scope.py](third_party/proton/proton/scope.py)
- [third_party/proton/test/test_api.py](third_party/proton/test/test_api.py)
- [third_party/proton/test/test_instrumentation.py](third_party/proton/test/test_instrumentation.py)
- [third_party/proton/test/test_lib.py](third_party/proton/test/test_lib.py)
- [third_party/proton/test/test_profile.py](third_party/proton/test/test_profile.py)
- [third_party/proton/test/unittest/TraceDataIO/ChromeTraceWriterTest.cpp](third_party/proton/test/unittest/TraceDataIO/ChromeTraceWriterTest.cpp)
- [third_party/proton/test/unittest/TraceDataIO/CircularLayoutParserTest.cpp](third_party/proton/test/unittest/TraceDataIO/CircularLayoutParserTest.cpp)

</details>



This page details the architecture of Proton, Triton's profiling tool. It covers Proton's session and data model, its integration with GPU profiling backends like CUPTI, RocTracer, and RocprofSDK, the instrumentation profiler, trace data input/output, and the viewer CLI. The goal is to provide a comprehensive understanding of how Proton collects, processes, and presents performance data.

## Session and Data Model

Proton organizes profiling activities into sessions, each associated with a specific output file, context source, data structure, and profiling backend. A session is initiated using `proton.start()` [third_party/proton/proton/profile.py:52-130]() and can be activated, deactivated, and finalized.

### Session Management

The `SessionManager` class [third_party/proton/csrc/include/Session/Session.h]() is responsible for managing multiple profiling sessions. It allows starting, activating, deactivating, and finalizing sessions.

-   **`start(name, context, data, backend, mode, hook)`**: Initializes a new profiling session.
    -   `name`: Output file path.
    -   `context`: Specifies how call stack information is captured.
        -   `"shadow"`: Uses a shadow stack to track Python function calls.
        -   `"python"`: Directly uses Python's `inspect` module to get frame information [third_party/proton/test/test_profile.py:44-75]().
    -   `data`: Determines the data structure for storing profiling results.
        -   `"tree"`: Stores data in a hierarchical tree structure, suitable for call graphs [third_party/proton/csrc/lib/Data/TreeData.cpp:31-137]().
        -   `"trace"`: Stores data as a flat list of events, suitable for timeline views [third_party/proton/csrc/lib/Data/TraceData.cpp]().
    -   `backend`: The GPU profiling backend to use (e.g., `"cupti"`, `"rocprofiler"`, `"roctracer"`, `"instrumentation"`).
    -   `mode`: Backend-specific profiling mode (e.g., `"pcsampling"`, `"periodic_flushing"`, `"mma"`).
    -   `hook`: Mechanism to inject custom logic during profiling events (e.g., `"triton"` for kernel launch metadata).
-   **`activate(sessionId)`**: Enables data collection for a specific session [third_party/proton/proton/profile.py:133-149]().
-   **`deactivate(sessionId, flushing)`**: Disables data collection for a session. If `flushing` is true, pending data is written [third_party/proton/proton/profile.py:152-164]().
-   **`finalize(sessionId, outputFormat)`**: Stops profiling for a session, flushes all collected data, and writes it to the specified output format [third_party/proton/proton/profile.py:167-179]().

### Data Structures

Proton uses two primary data structures for storing profiling information:

1.  **`TreeData`**: Represents profiling data as a call tree.
    -   Each node in the tree (`TreeNode`) [third_party/proton/csrc/lib/Data/TreeData.cpp:33-68]() corresponds to a scope or operation.
    -   Metrics are associated with these nodes [third_party/proton/csrc/lib/Data/TreeData.cpp:66]().
    -   `addNode()` [third_party/proton/csrc/lib/Data/TreeData.cpp:72-88]() adds new nodes to the tree, handling parent-child relationships.
    -   `upsertFlexibleMetric()` [third_party/proton/csrc/lib/Data/TreeData.cpp:101-112]() adds or updates metrics for a given node.
    -   Output formats include Hatchet and Hatchet MsgPack [third_party/proton/csrc/lib/Data/TreeData.cpp:188-197]().

2.  **`TraceData`**: Represents profiling data as a sequence of events, suitable for timeline visualizations.
    -   Events are stored in a `TraceWriter` [third_party/proton/common/include/TraceDataIO/TraceWriter.h]().
    -   Supports Chrome Trace format output.

### Context Sources

Context sources provide information about the execution context, such as function names and call stacks.

-   **`ShadowContextSource`**: Maintains a shadow stack to track Python function calls.
-   **`PythonContextSource`**: Uses Python's `inspect` module to retrieve call stack information.

### Core Data Flow

```mermaid
graph TD
    A[Python Application] --> B{proton.start()}
    B --> C[SessionManager::addSession()]
    C --> D{makeProfiler(backend)}
    C --> E{makeContextSource(context)}
    C --> F{makeData(data, path, contextSource, profiler)}
    D -- "Profiler instance" --> G[Session]
    E -- "ContextSource instance" --> G
    F -- "Data instance" --> G
    G --> H{proton.activate()}
    H --> I[Profiler::start()]
    H --> J[Profiler::registerData()]
    K[GPU Operations/Triton Kernels] --> L[Profiler Backend (CUPTI/RocTracer/RocprofSDK/Instrumentation)]
    L -- "Activity Records/Metrics" --> M[GPUProfiler::correlation]
    M -- "Correlate with Python scopes" --> N[Data::addOp()/upsertMetric()]
    N --> O[TreeData/TraceData]
    P{proton.finalize()} --> Q[Profiler::flush()]
    Q --> R[Profiler::stop()]
    R --> S[Data::dump(outputFormat)]
    S --> T[Output File (Hatchet/Chrome Trace)]

```
Sources:
- [third_party/proton/proton/profile.py:52-130]()
- [third_party/proton/csrc/lib/Session/Session.cpp:110-113]()
- [third_party/proton/csrc/lib/Session/Session.cpp:115-118]()
- [third_party/proton/csrc/lib/Session/Session.cpp:120-123]()
- [third_party/proton/csrc/lib/Session/Session.cpp:25-36]()
- [third_party/proton/csrc/lib/Session/Session.cpp:38-52]()
- [third_party/proton/csrc/lib/Session/Session.cpp:54-63]()
- [third_party/proton/csrc/lib/Data/TreeData.cpp:31-137]()
- [third_party/proton/csrc/lib/Data/TreeData.cpp:188-197]()
- [third_party/proton/csrc/lib/Data/TraceData.cpp]()
- [third_party/proton/common/include/TraceDataIO/TraceWriter.h]()
- [third_party/proton/test/test_profile.py:44-75]()

## GPU Profiling Backends

Proton supports multiple GPU profiling backends, each tailored to specific hardware and APIs.

### CUPTI Backend (NVIDIA GPUs)

The CUPTI backend [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp]() leverages NVIDIA's CUDA Profiling Tools Interface (CUPTI) to collect GPU activity data.

-   **`CuptiProfiler`**: Inherits from `GPUProfiler` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]() and implements NVIDIA-specific logic.
-   **Activity Collection**: CUPTI provides activity records for kernel launches (`CUpti_ActivityKernel5`) [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:42-53]().
-   **Correlation**: `CorrIdToExternIdMap` and `ExternIdToStateMap` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:29-50]() are used to correlate CUPTI activity records (identified by `correlationId`) with Proton's internal `externId` and `ExternIdState` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:33-46]().
-   **Graph Kernels**: Special handling for CUDA Graph kernels, where a single graph launch can trigger multiple kernel activities [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:104-171]().
-   **PC Sampling**: Supports PC sampling mode for detailed instruction-level profiling.

```mermaid
graph TD
    A[CUDA Application] --> B[CUDA Driver API Calls]
    B -- "Intercepted by CUPTI" --> C[CUPTI Activity Records]
    C --> D[CuptiProfiler::processActivity()]
    D -- "correlationId" --> E[CorrIdToExternIdMap]
    D -- "externId" --> F[ExternIdToStateMap]
    E & F --> G[ExternIdState]
    G -- "DataToEntryMap" --> H[Data::addOp()/upsertMetric()]
    H --> I[TreeData/TraceData]
    J[CUDA Graph Launch] --> K[CUpti_ActivityKernel5 (graphId != 0)]
    K --> D
```
Sources:
- [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]()
- [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:42-53]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:29-50]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:33-46]()
- [third_party/proton/csrc/lib/Profiler/Cupti/CuptiProfiler.cpp:104-171]()

### RocTracer Backend (AMD GPUs)

The RocTracer backend [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp]() uses AMD's RocTracer API to collect HIP activity data.

-   **`RoctracerProfiler`**: Inherits from `GPUProfiler` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]() and handles AMD-specific profiling.
-   **Activity Collection**: RocTracer provides activity records (`roctracer_record_t`) for HIP API calls and kernel dispatches [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:71-92]().
-   **Correlation**: Similar to CUPTI, it uses `CorrIdToExternIdMap` and `ExternIdToStateMap` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:29-50]() to link RocTracer activities to Proton's internal state.
-   **HIP Graph Support**: Handles HIP graph launches, where a single graph launch can result in multiple kernel dispatches [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:117-134]().
-   **Device ID Mapping**: `DeviceInfo` [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:32-69]() maps RocTracer device IDs to a consistent internal representation.

```mermaid
graph TD
    A[HIP Application] --> B[HIP API Calls]
    B -- "Intercepted by RocTracer" --> C[RocTracer Activity Records]
    C --> D[RoctracerProfiler::processActivity()]
    D -- "correlation_id" --> E[CorrIdToExternIdMap]
    D -- "externId" --> F[ExternIdToStateMap]
    E & F --> G[ExternIdState]
    G -- "DataToEntryMap" --> H[Data::addOp()/upsertMetric()]
    H --> I[TreeData/TraceData]
    J[HIP Graph Launch] --> K[roctracer_record_t (graph)]
    K --> D
```
Sources:
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]()
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:71-92]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:29-50]()
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:117-134]()
- [third_party/proton/csrc/lib/Profiler/RocTracer/RoctracerProfiler.cpp:32-69]()

### RocprofSDK Backend (AMD GPUs)

The RocprofSDK backend [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp]() utilizes the newer Rocprofiler-SDK for AMD GPU profiling, offering more advanced features like PC sampling and code object address translation.

-   **`RocprofSDKProfiler`**: Inherits from `GPUProfiler` [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]() and integrates with Rocprofiler-SDK.
-   **SDK Integration**: Uses `rocprofiler_context_id_t`, `rocprofiler_buffer_id_t`, and `rocprofiler_callback_thread_t` [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:142-145]() for managing profiling contexts and buffers.
-   **HIP Graph Support**: Includes specific structures like `GraphDispatchCorrelation` [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:114-121]() and `ActiveGraphLaunch` [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:126-130]() for correlating graph replays with profiling data.
-   **PC Sampling**: Supports PC sampling mode, which can provide source location information if `PROTON_ROCPROFILER_SDK_HAS_CODEOBJ_ADDRESS_TRANSLATE` is enabled [third_party/proton/CMakeLists.txt:66-75]().
-   **ROCm Library Promotion**: `promoteRocprofilerLibraries()` [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:75-107]() ensures correct loading of Rocprofiler-SDK libraries.

```mermaid
graph TD
    A[HIP Application] --> B[HIP API Calls]
    B -- "Intercepted by Rocprofiler-SDK" --> C[SDK Callback Events/Buffer Tracing]
    C --> D[RocprofSDKProfiler::processActivity()]
    D -- "correlation_id" --> E[CorrIdToExternIdMap]
    D -- "externId" --> F[ExternIdToStateMap]
    E & F --> G[ExternIdState]
    G -- "DataToEntryMap" --> H[Data::addOp()/upsertMetric()]
    H --> I[TreeData/TraceData]
    J[HIP Graph Launch] --> K[GraphDispatchCorrelation]
    K --> D
    L[PC Sampling] --> M[RocprofSDKPCSampling]
    M --> D
```
Sources:
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp]()
- [third_party/proton/csrc/include/Profiler/GPUProfiler.h:101-102]()
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:142-145]()
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:114-121]()
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:126-130]()
- [third_party/proton/CMakeLists.txt:66-75]()
- [third_party/proton/csrc/lib/Profiler/RocprofSDK/RocprofSDKProfiler.cpp:75-107]()

## Instrumentation Profiler

The instrumentation profiler [third_party/proton/csrc/lib/Profiler/Instrumentation/InstrumentationProfiler.cpp]() allows for fine-grained, user-defined profiling within Triton kernels. This is achieved by injecting special `proton.record` operations directly into the Triton IR.

-   **`InstrumentationProfiler`**: Manages the instrumentation process.
-   **`pl.scope()` and `pl.enter_scope()`/`pl.exit_scope()`**: Python APIs [third_party/proton/test/test_instrumentation.py:117-124]() that translate into `proton.record` operations in the Triton IR.
-   **`InstrumentationHook`**: A Python hook [third_party/proton/proton/profile.py:128]() that enables host-side buffer management for collecting instrumented data.
-   **Data Collection**: When an instrumented kernel executes, it writes timestamp and tag information into a circular buffer on the GPU. This buffer is then copied back to the host.
-   **Decoding**: The host-side `InstrumentationHook` decodes the raw buffer data to reconstruct the timing and scope information [third_party/proton/test/test_instrumentation.py:136-155]().
-   **IR Transformation**: The Triton compiler inserts `proton.record` instructions into the TTIR and LLIR, which are then lowered to hardware-specific clock instructions (e.g., `clock` on CUDA, `readcyclecounter` on HIP) [third_party/proton/test/test_instrumentation.py:178-185]().

```mermaid
graph TD
    A[Triton Kernel Python Code] --> B[pl.scope() / pl.enter_scope() / pl.exit_scope()]
    B --> C[Triton Compiler]
    C -- "Injects proton.record ops" --> D[Triton IR (TTIR, LLIR)]
    D -- "Lowered to hardware clock instructions" --> E[GPU Binary]
    E --> F[GPU Execution]
    F -- "Writes timestamps/tags to circular buffer" --> G[GPU Memory Buffer]
    G -- "Copied to host" --> H[InstrumentationHook::host_buffer]
    H -- "Decoded by InstrumentationHook" --> I[Profiling Data (timestamps, scope IDs)]
    I --> J[Data::addOp()/upsertMetric()]
    J --> K[TreeData/TraceData]
```
Sources:
- [third_party/proton/csrc/lib/Profiler/Instrumentation/InstrumentationProfiler.cpp]()
- [third_party/proton/test/test_instrumentation.py:117-124]()
- [third_party/proton/proton/profile.py:128]()
- [third_party/proton/test/test_instrumentation.py:136-155]()
- [third_party/proton/test/test_instrumentation.py:178-185]()

## Trace Data IO and Viewer CLI

Proton provides mechanisms for writing collected profiling data to various formats and a command-line interface for viewing.

### Data Output Formats

-   **Hatchet**: A Python library for analyzing hierarchical performance data. Proton can output data in a JSON format compatible with Hatchet [third_party/proton/csrc/lib/Data/TreeData.cpp:190-191]().
-   **Hatchet MsgPack**: A more compact MessagePack serialization of the Hatchet format [third_party/proton/csrc/lib/Data/TreeData.cpp:192-193]().
-   **Chrome Trace**: A JSON format compatible with Chrome's `chrome://tracing` tool, ideal for visualizing timeline-based events [third_party/proton/common/lib/TraceDataIO/TraceWriter.cpp]().

### Trace Data IO Components

-   **`TraceWriter`**: An abstract base class for writing trace data [third_party/proton/common/include/TraceDataIO/TraceWriter.h]().
-   **`ChromeTraceWriter`**: Implements `TraceWriter` to output data in Chrome Trace format.
-   **`CircularLayoutParser`**: Used by the instrumentation profiler to parse data from the circular buffer [third_party/proton/common/include/TraceDataIO/CircularLayoutParser.h]().
-   **`EntryDecoder`**: Decodes raw entries from the circular buffer into structured data [third_party/proton/common/include/TraceDataIO/EntryDecoder.h]().

### Viewer CLI

While not explicitly detailed in the provided files, the `triton.profiler.viewer` module [third_party/proton/test/test_profile.py:21]() suggests the existence of a viewer component. This would typically involve:

-   Loading the generated Hatchet or Chrome Trace files.
-   Providing a command-line interface to navigate and display profiling results.
-   Potentially integrating with external tools for visualization.

```mermaid
graph TD
    A[Profiling Data (TreeData/TraceData)] --> B{Data::dump(outputFormat)}
    B -- "OutputFormat::Hatchet" --> C[Hatchet JSON File]
    B -- "OutputFormat::HatchetMsgPack" --> D[Hatchet MsgPack File]
    B -- "OutputFormat::ChromeTrace" --> E[Chrome Trace JSON File]
    E --> F[Chrome Trace Viewer (e.g., chrome://tracing)]
    C & D --> G[Hatchet Python Library]
    G --> H[Profiling Analysis/Visualization]
    I[Raw Instrumentation Buffer] --> J[CircularLayoutParser]
    J --> K[EntryDecoder]
    K --> A
```
Sources:
- [third_party/proton/csrc/lib/Data/TreeData.cpp:190-191]()
- [third_party/proton/csrc/lib/Data/TreeData.cpp:192-193]()
- [third_party/proton/common/lib/TraceDataIO/TraceWriter.cpp]()
- [third_party/proton/common/include/TraceDataIO/TraceWriter.h]()
- [third_party/proton/common/include/TraceDataIO/CircularLayoutParser.h]()
- [third_party/proton/common/include/TraceDataIO/EntryDecoder.h]()
- [third_party/proton/test/test_profile.py:21]()

---

# Page: Sanitizers: ConSan, FpSan, and GSan

# Sanitizers: ConSan, FpSan, and GSan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/programming-guide/chapter-3/fpsan.rst](docs/programming-guide/chapter-3/fpsan.rst)
- [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h](include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h)
- [include/triton/Dialect/TritonInstrument/IR/TritonInstrument.md](include/triton/Dialect/TritonInstrument/IR/TritonInstrument.md)
- [include/triton/Dialect/TritonInstrument/IR/TritonInstrumentOps.td](include/triton/Dialect/TritonInstrument/IR/TritonInstrumentOps.td)
- [include/triton/Dialect/TritonInstrument/IR/Utility.h](include/triton/Dialect/TritonInstrument/IR/Utility.h)
- [include/triton/Dialect/TritonInstrument/Transforms/ConSanTargetHooks.h](include/triton/Dialect/TritonInstrument/Transforms/ConSanTargetHooks.h)
- [include/triton/Dialect/TritonInstrument/Transforms/Passes.td](include/triton/Dialect/TritonInstrument/Transforms/Passes.td)
- [lib/Conversion/TritonInstrumentToLLVM/FpSanToLLVM.cpp](lib/Conversion/TritonInstrumentToLLVM/FpSanToLLVM.cpp)
- [lib/Conversion/TritonInstrumentToLLVM/GSanToLLVM.cpp](lib/Conversion/TritonInstrumentToLLVM/GSanToLLVM.cpp)
- [lib/Conversion/TritonInstrumentToLLVM/InstrumentationToLLVM.cpp](lib/Conversion/TritonInstrumentToLLVM/InstrumentationToLLVM.cpp)
- [lib/Dialect/TritonInstrument/IR/FunctionBuilder.cpp](lib/Dialect/TritonInstrument/IR/FunctionBuilder.cpp)
- [lib/Dialect/TritonInstrument/IR/Utility.cpp](lib/Dialect/TritonInstrument/IR/Utility.cpp)
- [lib/Dialect/TritonInstrument/Transforms/CMakeLists.txt](lib/Dialect/TritonInstrument/Transforms/CMakeLists.txt)
- [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp](lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp)
- [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp](lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp)
- [lib/Dialect/TritonInstrument/Transforms/GlobalSanitizer.cpp](lib/Dialect/TritonInstrument/Transforms/GlobalSanitizer.cpp)
- [lib/Dialect/TritonNvidiaGPU/IR/TensorMemoryUtils.cpp](lib/Dialect/TritonNvidiaGPU/IR/TensorMemoryUtils.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/CheckMatmulTwoCTAs.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/CheckMatmulTwoCTAs.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp)
- [python/examples/gluon/05-moe-bmm1-fused-gather.py](python/examples/gluon/05-moe-bmm1-fused-gather.py)
- [python/examples/gluon/06-overlapping-accumulator.py](python/examples/gluon/06-overlapping-accumulator.py)
- [python/test/gluon/test_consan.py](python/test/gluon/test_consan.py)
- [python/test/gluon/test_fpsan.py](python/test/gluon/test_fpsan.py)
- [python/test/gsan/test_allocator.py](python/test/gsan/test_allocator.py)
- [python/test/gsan/test_gsan.py](python/test/gsan/test_gsan.py)
- [python/test/gsan/test_gsan_failures.py](python/test/gsan/test_gsan_failures.py)
- [python/test/gsan/test_symmetric_memory.py](python/test/gsan/test_symmetric_memory.py)
- [python/test/gsan/test_utils.py](python/test/gsan/test_utils.py)
- [python/triton/experimental/gsan/__init__.py](python/triton/experimental/gsan/__init__.py)
- [python/triton/experimental/gsan/_allocator.py](python/triton/experimental/gsan/_allocator.py)
- [python/triton/experimental/gsan/_stream_sync.py](python/triton/experimental/gsan/_stream_sync.py)
- [python/triton/experimental/gsan/_utils.py](python/triton/experimental/gsan/_utils.py)
- [python/triton/experimental/gsan/src/GSan.h](python/triton/experimental/gsan/src/GSan.h)
- [python/triton/experimental/gsan/src/GSanAllocator.cc](python/triton/experimental/gsan/src/GSanAllocator.cc)
- [python/triton/experimental/gsan/src/GSanLibrary.cu](python/triton/experimental/gsan/src/GSanLibrary.cu)
- [python/triton/experimental/gsan/src/gsan_testing.cc](python/triton/experimental/gsan/src/gsan_testing.cc)
- [python/triton/experimental/gsan/symmetric_memory.py](python/triton/experimental/gsan/symmetric_memory.py)
- [test/Conversion/atomic_ldst.mlir](test/Conversion/atomic_ldst.mlir)
- [test/Conversion/tritongpu_to_llvm_gsan.mlir](test/Conversion/tritongpu_to_llvm_gsan.mlir)
- [test/Conversion/tritoninstrument_to_llvm.mlir](test/Conversion/tritoninstrument_to_llvm.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-mfma-decompose-scaled-dot.mlir](test/TritonGPU/amd/accelerate-amd-matmul-mfma-decompose-scaled-dot.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-wmma-gfx1250.mlir](test/TritonGPU/amd/accelerate-amd-matmul-wmma-gfx1250.mlir)
- [test/TritonGPU/amd/amd-consan.mlir](test/TritonGPU/amd/amd-consan.mlir)
- [test/TritonGPU/amd/amd-fpsan.mlir](test/TritonGPU/amd/amd-fpsan.mlir)
- [test/TritonGPU/consan.mlir](test/TritonGPU/consan.mlir)
- [test/TritonGPU/fpsan.mlir](test/TritonGPU/fpsan.mlir)
- [test/TritonGPU/gsan.mlir](test/TritonGPU/gsan.mlir)
- [test/TritonGPU/nvidia-fpsan.mlir](test/TritonGPU/nvidia-fpsan.mlir)
- [third_party/amd/lib/TritonAMDGPUTransforms/FpSanitizer.cpp](third_party/amd/lib/TritonAMDGPUTransforms/FpSanitizer.cpp)

</details>



This page documents the TritonInstrument dialect and its associated sanitizer passes: the Concurrency Sanitizer (ConSan), the Floating-Point Sanitizer (FpSan), and the Global Memory Sanitizer (GSan). These tools are designed to help developers identify and debug common issues in GPU kernels, such as data races, floating-point inaccuracies, and memory errors.

## TritonInstrument Dialect

The TritonInstrument dialect provides operations and attributes specifically for instrumentation purposes. These operations are inserted into the MLIR IR by the sanitizer passes to track and verify program behavior at runtime.

Sources:
* [include/triton/Dialect/TritonInstrument/IR/TritonInstrumentOps.td]()
* [include/triton/Dialect/TritonInstrument/IR/TritonInstrument.md]()

## Concurrency Sanitizer (ConSan)

The Concurrency Sanitizer (ConSan) is designed to detect data races and other concurrency-related issues in Triton GPU kernels. It instruments shared memory accesses and barrier operations to verify correct synchronization and visibility.

### ConSan Architecture and Data Flow

ConSan operates by inserting instrumentation calls around memory accesses and synchronization primitives. It tracks the "visibility" of writes and reads across threads and CTAs (Cooperative Thread Arrays) to ensure that memory operations are correctly ordered and synchronized.

The core idea is to maintain state for each memory region, indicating which threads have written to it and which threads have read from it. When a thread performs a memory operation, ConSan checks this state against expected visibility rules. If a violation is detected (e.g., a thread reads data that hasn't been "published" by a writer, or multiple threads write to the same location without proper synchronization), an assertion is triggered.

ConSan uses a `FunctionBuilder` to create helper functions for instrumentation. These functions are called from the instrumented kernel to perform checks and update state.

```mermaid
graph TD
    A[Triton MLIR Module] --> B{TritonInstrumentPrepareConSanCaptures Pass};
    B --> C{ConcurrencySanitizer Pass};
    C --> D[Instrumented MLIR Module];

    subgraph ConSan Pass
        C1[Identify Memory Accesses] --> C2[Identify Barrier Operations];
        C2 --> C3[Allocate Global Scratch Memory for State];
        C3 --> C4[Insert Instrumentation Calls];
        C4 --> C5[Generate Helper Functions];
    end

    subgraph Runtime Checks
        R1[Instrumented Load/Store] --> R2{Check Write Visibility};
        R1 --> R3{Check Read Visibility};
        R2 -- Violation --> R4[Trigger Assertion];
        R3 -- Violation --> R4;
        R5[Instrumented Barrier] --> R6{Update Barrier State};
        R6 --> R7{Check for Deadlock};
        R7 -- Deadlock --> R4;
    end

    D --> R1;
    D --> R5;
```
**Diagram 1: Concurrency Sanitizer Data Flow**

Sources:
* [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:1-178]()
* [lib/Dialect/TritonInstrument/IR/FunctionBuilder.cpp:1-188]()
* [include/triton/Dialect/TritonInstrument/IR/Utility.h:1-170]()
* [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:1-76]()

### Key Components

*   **`ConcurrencySanitizer.cpp`**: This file contains the main implementation of the Concurrency Sanitizer pass. It walks the MLIR module, identifies memory operations (`tt.load`, `tt.store`), and synchronization primitives (`ttng.init_barrier`, `ttng.wait_barrier`, `ttng.inval_barrier`, `ttng.cluster_barrier`), and inserts instrumentation calls.
    *   `isTensorCoreOp(Operation *op)`: Checks if an operation is a Tensor Core operation, which might have special synchronization requirements. [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:81-83]()
    *   `maybeGetPartitionIdx(Operation *op)`: Determines the warp specialization partition index for an operation. [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:86-94]()
    *   `getCurrentThread(...)`: Calculates a unique thread identifier based on warp specialization partition and thread class (TMA, TC, CLC). [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:96-118]()
    *   `getThreadPeersMask(...)`: Generates a bitmask representing peer threads for a given thread. [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:128-140]()
    *   `createBufferStateMask(...)`: Creates a mask for buffer state based on memory type and candidates. [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:167-178]()
*   **`ConSanTargetHooks.h` / `ConSanNVIDIA.cpp`**: These files define an interface (`ConSanTargetHooks`) for target-specific ConSan instrumentation. The NVIDIA implementation (`NVIDIAConSanHooks`) provides details on how to instrument NVIDIA-specific operations like TMA, CLC, and mbarrier.
    *   `isTMAOp(Operation *op)`: Checks if an operation is a TMA (Tensor Memory Accelerator) operation. [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp:43-45]()
    *   `isCLCOp(Operation *op)`: Checks if an operation is a CLC (Cluster Launch Control) operation. [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp:47-49]()
    *   `getBarrierInitInfo(Operation *op)`: Extracts information for barrier initialization. [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp:51-61]()
    *   `getBarrierWaitInfo(Operation *op)`: Extracts information for barrier wait operations. [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp:63-68]()
    *   `getIssuerCTAPred(ImplicitLocOpBuilder &b, Operation *op)`: Determines the predicate for the CTA that issues an operation, used for broadcast masks. [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp:103-146]()
*   **`FunctionBuilder.h` / `FunctionBuilder.cpp`**: This utility class helps in generating the instrumentation helper functions. It provides methods to create calls to functions like `fill_global_tensor`, `verify_write_visibility`, `set_waiting`, etc.
    *   `mangleType(Type t)`: Generates a mangled string representation of an MLIR type, used for function naming. [lib/Dialect/TritonInstrument/IR/FunctionBuilder.cpp:28-49]()
    *   `ManglingArgs`: A helper class for constructing mangled function names. [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:27-71]()
    *   `createFillGlobalTensorCall(...)`: Creates a call to a helper function that fills a global tensor with a scalar value. [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:83-85]()
    *   `createVerifyLocalScatterDestinationsCall(...)`: Verifies local scatter destinations. [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:87-90]()
    *   `createSetWaitingCall(...)`: Marks a base thread as waiting on a barrier. [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:92-94]()
    *   `createClusterBarrierRendezvousCall(...)`: Models a cluster barrier as a virtual entry in ConSan barrier tables. [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:105-115]()
*   **`Utility.h` / `Utility.cpp`**: Provides common utility functions for ConSan, such as creating scratch memory allocations and estimating capture counts.
    *   `estimateConSanCaptureCount(...)`: Estimates the number of `WarpSpecialize` captures required by ConSan. [include/triton/Dialect/TritonInstrument/IR/Utility.h:55-77]()
    *   `createThirdPartyScratchAlloc(...)`: Allocates global scratch memory for instrumentation state. [include/triton/Dialect/TritonInstrument/IR/Utility.h:90-93]()
    *   `createInitStateTensor(...)`: Creates and initializes a tensor in global scratch memory. [lib/Dialect/TritonInstrument/IR/Utility.cpp:83-116]()
    *   `AuxDataMap`: Stores auxiliary data for ConSan, including thread layout information and mappings from regions to instrumentation values. [include/triton/Dialect/TritonInstrument/IR/Utility.h:146-170]()

### ConSan in Action

The `test/TritonGPU/consan.mlir` file demonstrates how ConSan instruments a simple kernel with local allocations and calls.
For example, a `ttg.local_alloc` operation will be preceded by `ttg.global_scratch_alloc` calls to set up the necessary tracking buffers.
The `tt.func public @single_local_alloc()` example shows the insertion of `ttg.global_scratch_alloc` and `fill_global_tensor` calls for `WRITE_VISIBILITY_GLOB`, `READ_VISIBILITY_GLOB`, `WRITE_TRACKING_GLOB`, and `READ_TRACKING_GLOB`. [test/TritonGPU/consan.mlir:21-31]()

The `test/gluon/test_consan.py` file contains Python tests for ConSan, including scenarios that are expected to fail due to concurrency issues.
For instance, `test_cache_miss_knob` and `test_cache_miss_env` verify that a kernel with a data race (double `async_load` without proper `wait_group`) fails when ConSan is enabled. [python/test/gluon/test_consan.py:134-159]()

Sources:
* [test/TritonGPU/consan.mlir:21-31]()
* [python/test/gluon/test_consan.py:134-159]()

## Floating-Point Sanitizer (FpSan)

The Floating-Point Sanitizer (FpSan) is designed to detect and diagnose floating-point inaccuracies and non-determinism. It works by replacing floating-point operations with instrumented versions that track additional "payload" bits alongside the numerical value. These payload bits encode information about the origin and transformations of the floating-point numbers, allowing FpSan to identify when precision is lost or when non-deterministic behavior occurs.

### FpSan Architecture and Data Flow

FpSan transforms floating-point types into integer types of a larger bitwidth. For example, `f32` might become `i64`. The lower bits of this integer store the original floating-point value (bit-casted to an integer), while the higher bits store the "payload" information. When a floating-point operation is encountered, FpSan:
1.  **Unembeds**: Extracts the payload and the original floating-point bits.
2.  **Performs Operation**: Executes the floating-point operation on the original bits.
3.  **Mixes Payload**: Updates the payload based on the operation and its inputs.
4.  **Embeds**: Combines the result and the new payload back into the larger integer type.

This process allows FpSan to track the "taint" of floating-point values and report issues like:
*   **Loss of precision**: When a high-precision value is cast to a lower-precision type.
*   **Non-determinism**: When the payload indicates that the value's origin is ambiguous or has been affected by non-deterministic operations.

```mermaid
graph TD
    A[Triton MLIR Module] --> B{FpSanitizer Pass};
    B --> C[Instrumented MLIR Module];

    subgraph FpSan Pass
        B1[Identify Floating-Point Operations] --> B2[Replace FP Types with Instrumented Types];
        B2 --> B3[Insert Embed/Unembed Operations];
        B3 --> B4[Instrument Arithmetic Operations];
        B4 --> B5[Instrument Casts and Conversions];
    end

    subgraph Instrumented FP Operation (e.g., `arith.addf`)
        I1[Input Value (Instrumented Type)] --> I2[tti.experimental_fpsan_unembed];
        I2 --> I3[Original FP Bits];
        I2 --> I4[Payload Bits];
        I3 --> I5[Original FP Operation (e.g., `arith.addf`)];
        I5 --> I6[Result FP Bits];
        I4 --> I7[Payload Mixing Logic];
        I7 --> I8[New Payload Bits];
        I6 --> I9[tti.experimental_fpsan_embed];
        I8 --> I9;
        I9 --> I10[Output Value (Instrumented Type)];
    end

    C --> I1;
```
**Diagram 2: Floating-Point Sanitizer Data Flow**

Sources:
* [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp:1-185]()
* [python/test/gluon/test_fpsan.py:1-176]()

### Key Components

*   **`FpSanitizer.cpp`**: This file contains the main implementation of the Floating-Point Sanitizer pass. It defines patterns to rewrite floating-point operations (`arith.addf`, `arith.mulf`, `tt.dot`, `ttng.packed_arith`, etc.) into their instrumented equivalents.
    *   `isFloatLike(Type ty)`: Checks if a type is a floating-point type. [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp:33]()
    *   `getMmaEmulationTileShape(...)`: Determines the tile shape for MMA emulation, which is relevant for instrumenting dot products. [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp:78-104]()
    *   `createGlobalScratchBarrier(...)`: Creates a global scratch barrier, used for synchronization in some instrumentation scenarios. [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp:106-114]()
    *   `UnaryOpId`: Enum for identifying unary floating-point operations. [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp:125-138]()
*   **`test_fpsan.py`**: This Python test file contains various tests for FpSan, including:
    *   `_mix_float_bits_to_payload_u64` and `_unmix_payload_u64_to_float_bits`: Functions that simulate the embedding and unembedding of payload bits into floating-point values. These are crucial for verifying the correctness of the FpSan logic. [python/test/gluon/test_fpsan.py:93-114]()
    *   `test_float_payload_common_constant_valuation`: Tests the payload mixing for common floating-point constants. [python/test/gluon/test_fpsan.py:137-142]()
    *   `test_float_payload_upcast_downcast_identity`: Verifies that payload bits are preserved correctly during upcasting and downcasting. [python/test/gluon/test_fpsan.py:167-175]()

### FpSan in Action

The `test/TritonGPU/fpsan.mlir` file shows examples of how FpSan transforms MLIR code.
For example, a simple `arith.addf` operation is replaced with `tti.experimental_fpsan_embed`, `arith.addi` (on the payload), and `tti.experimental_fpsan_unembed` calls. [test/TritonGPU/fpsan.mlir:18-21]()
Similarly, `tt.dot` operations are replaced with `scf.for` loops and `ttg.convert_layout` operations, indicating an emulation strategy. [test/TritonGPU/fpsan.mlir:35-41]()
`ttng.packed_arith` operations are also rewritten to use `tti.experimental_fpsan_embed` and `arith.addi`/`arith.muli` on the payload. [test/TritonGPU/fpsan.mlir:57-65]()

Sources:
* [test/TritonGPU/fpsan.mlir:18-21]()
* [test/TritonGPU/fpsan.mlir:35-41]()
* [test/TritonGPU/fpsan.mlir:57-65]()

## Global Memory Sanitizer (GSan)

The Global Memory Sanitizer (GSan) is a runtime tool designed to detect memory errors in global memory accesses, such as out-of-bounds accesses, use-after-free, and double-free. It achieves this by instrumenting memory allocations and accesses, maintaining metadata about allocated memory regions, and performing checks at runtime.

### GSan Architecture and Data Flow

GSan consists of two main parts:
1.  **Compiler Pass**: Instruments memory allocation and access operations in the Triton MLIR. This involves replacing `tt.alloc` and `tt.free` with GSan-specific allocation/deallocation calls and wrapping `tt.load` and `tt.store` with bounds checking logic.
2.  **Runtime Library**: Provides the actual memory management and checking functions. This library intercepts memory requests, allocates extra memory for metadata (redzones), and performs checks during memory operations.

When a `tt.alloc` is encountered, GSan allocates a larger block of memory than requested, including "redzones" before and after the user-requested buffer. These redzones are filled with a magic value. When a `tt.load` or `tt.store` occurs, GSan checks if the access falls within the allocated buffer and does not touch the redzones. If a redzone is corrupted or an access is out-of-bounds, an error is reported.

```mermaid
graph TD
    A[Triton MLIR Module] --> B{GlobalSanitizer Pass};
    B --> C[Instrumented MLIR Module];

    subgraph GSan Pass
        B1[Identify Memory Allocations] --> B2[Replace `tt.alloc`/`tt.free` with GSan Calls];
        B2 --> B3[Identify Memory Accesses] --> B4[Insert Bounds Checking Logic];
    end

    subgraph GSan Runtime Library
        R1[GSan Allocator (`GSanAllocator.cc`)] --> R2[Allocate Memory with Redzones];
        R2 --> R3[Store Metadata (Size, State)];
        R4[GSan Access Check] --> R5{Check Bounds};
        R5 -- Out-of-Bounds --> R6[Report Error];
        R5 -- Redzone Corruption --> R6;
        R7[GSan Deallocator] --> R8[Check Redzones on Free];
        R8 -- Corruption --> R6;
        R8 --> R9[Mark Memory as Freed];
    end

    C -- `tt.alloc` --> R1;
    C -- `tt.load`/`tt.store` --> R4;
    C -- `tt.free` --> R7;
```
**Diagram 3: Global Memory Sanitizer Data Flow**

Sources:
* [lib/Dialect/TritonInstrument/Transforms/GlobalSanitizer.cpp]()
* [python/triton/experimental/gsan/src/GSanAllocator.cc]()
* [python/triton/experimental/gsan/src/GSanLibrary.cu]()

### Key Components

*   **`GlobalSanitizer.cpp`**: This file implements the MLIR pass that instruments global memory operations. It rewrites `tt.alloc`, `tt.free`, `tt.load`, and `tt.store` operations to interact with the GSan runtime.
*   **`GSanAllocator.cc`**: This C++ file implements the core GSan allocator logic. It manages memory allocations, inserts redzones, and stores metadata about each allocated block.
    *   `GSanAllocator::allocate(...)`: Allocates memory, including redzones, and initializes metadata. [python/triton/experimental/gsan/src/GSanAllocator.cc]()
    *   `GSanAllocator::free(...)`: Deallocates memory, performs redzone checks, and updates metadata. [python/triton/experimental/gsan/src/GSanAllocator.cc]()
*   **`GSanLibrary.cu`**: This CUDA C++ file contains the device-side runtime functions for GSan, including the actual bounds checking logic that is called from the instrumented kernels.
    *   `__gsan_check_load(...)`: Device-side function to check memory bounds before a load. [python/triton/experimental/gsan/src/GSanLibrary.cu]()
    *   `__gsan_check_store(...)`: Device-side function to check memory bounds before a store. [python/triton/experimental/gsan/src/GSanLibrary.cu]()
*   **`test_gsan.py`**: This Python test file contains tests for GSan, verifying its ability to detect various memory errors.
    *   `test_gsan_oob_load_failure`: Tests for out-of-bounds load detection. [python/test/gsan/test_gsan.py]()
    *   `test_gsan_oob_store_failure`: Tests for out-of-bounds store detection. [python/test/gsan/test_gsan.py]()
    *   `test_gsan_use_after_free_failure`: Tests for use-after-free detection. [python/test/gsan/test_gsan.py]()
    *   `test_gsan_double_free_failure`: Tests for double-free detection. [python/test/gsan/test_gsan.py]()

### GSan in Action

The `test/TritonGPU/gsan.mlir` file shows how GSan instruments a kernel.
For example, a `tt.alloc` operation will be replaced by a call to a GSan allocation function, and `tt.load`/`tt.store` operations will be wrapped with GSan checking calls.

Sources:
* [test/TritonGPU/gsan.mlir]()
* [python/test/gsan/test_gsan.py]()

---

# Page: Configuration System and Environment Variables

# Configuration System and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [bin/CMakeLists.txt](bin/CMakeLists.txt)
- [cmake/nvidia-toolchain-version.json](cmake/nvidia-toolchain-version.json)
- [python/build_helpers.py](python/build_helpers.py)
- [python/src/main.cc](python/src/main.cc)
- [python/test/unit/runtime/test_build.py](python/test/unit/runtime/test_build.py)
- [python/test/unit/runtime/test_compilation_listener.py](python/test/unit/runtime/test_compilation_listener.py)
- [python/test/unit/runtime/test_launch.py](python/test/unit/runtime/test_launch.py)
- [python/test/unit/test_stages_inspection.py](python/test/unit/test_stages_inspection.py)
- [python/triton/_instrumentation.py](python/triton/_instrumentation.py)
- [python/triton/backends/__init__.py](python/triton/backends/__init__.py)
- [python/triton/knobs.py](python/triton/knobs.py)
- [setup.py](setup.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/TritonGPU/pipeline-loop-nest.mlir](test/TritonGPU/pipeline-loop-nest.mlir)
- [test/lib/CMakeLists.txt](test/lib/CMakeLists.txt)
- [test/lib/Dialect/CMakeLists.txt](test/lib/Dialect/CMakeLists.txt)
- [test/lit.site.cfg.py.in](test/lit.site.cfg.py.in)
- [third_party/proton/proton/__init__.py](third_party/proton/proton/__init__.py)
- [third_party/proton/proton/hooks/hook.py](third_party/proton/proton/hooks/hook.py)
- [third_party/proton/proton/hooks/instrumentation.py](third_party/proton/proton/hooks/instrumentation.py)

</details>



## Purpose and Scope

The Configuration System in Triton provides a comprehensive framework for controlling compilation, caching, debugging, kernel launch behavior, and optimization parameters through environment variables, Python runtime knobs, and build-time flags. These facilities enable fine-grained customization of the compiler and runtime behavior without changing source code, essential for both users tuning execution and developers diagnosing the compiler.

This page documents the environment variables that Triton responds to, the Python-based knobs system (`triton.knobs`), and build configuration variables, describing their intended effects, implementation details, and interaction with the compilation and runtime pipeline.

For detailed discussion on JIT compilation and caching, including cache invalidation based on configuration, see [JIT Compilation and Caching (2.2)]().

## Overview

Triton’s configuration system is composed of three main components:

1. **Environment Variables**: Read during runtime and compilation to control behavior such as debug flags, device architecture overrides, tooling paths, and logging verbosity.
2. **Python Knobs (`triton.knobs`) Module**: A typed descriptor system for environment variables providing Pythonic access with coercions to booleans, integers, strings, class types, and custom objects.
3. **Build-Time Configuration**: CMake options and setup.py environment flags used to configure compilation of Triton and its LLVM dependency, affecting optimization levels, external tools, and caching paths.

This layered structure allows configuration to flow from external environment through binary build parameters to Python API runtime knobs.

### Configuration Data Flow

```mermaid
graph TB
    subgraph "Config_Sources"
        ENV_VAR[("Environment Variables")]
        KNOBS_PY["python/triton/knobs.py"]
        BUILD_SYS["Build-Time Flags (CMake, setup.py)"]
    end

    subgraph "Configuration_Manager"
        ENV_MANAGER["Triton Env Manager (getenv / getenv_bool API)"]
    end

    subgraph "Compiler_and_Runtime"
        COMPILER_LOGIC["Compiler Logic (pass selection, codegen)"]
        JIT_CACHE["JIT Cache System"]
        DEBUG_TOOLS["Debugging Profiler, IR Dumping"]
        LAUNCH_HOOKS["Kernel Launch Hooks"]
    end

    ENV_VAR --> |"access via getenv / getenv_bool"| ENV_MANAGER
    KNOBS_PY --> |"Python descriptor access"| ENV_MANAGER
    BUILD_SYS --> |"Sets compilation environment"| COMPILER_LOGIC

    ENV_MANAGER --> COMPILER_LOGIC

    COMPILER_LOGIC --> |"Invalidates compiled key"| JIT_CACHE
    COMPILER_LOGIC --> |"Controls optimization passes"| COMPILER_LOGIC
    COMPILER_LOGIC --> |"Controls debug tooling"| DEBUG_TOOLS
    COMPILER_LOGIC --> |"Modifies launch hooks"| LAUNCH_HOOKS

    ENV_VAR -. "cache invalidating variables" .-> JIT_CACHE
```

**Sources:** [python/triton/knobs.py:15-150](), [setup.py:130-165](), [CMakeLists.txt:16-90]()

## Environment Variable System

### Python Knobs (`triton.knobs`)

The `python/triton/knobs.py` module implements a descriptor-based abstraction `env_base` which encapsulates environment variable access with caching, default values, and type conversions. This enables safe and typed access to environment settings.

Key classes and types include:

| Class | Purpose | Implementation Range |
|-------|----------|---------------------|
| `env_base[SetType, GetType]` | Generic descriptor base for typed environment variables. Defines `__get__` and `__set__` methods that read/write Python env vars and propagate to `os.environ`. | [python/triton/knobs.py:68-100]() |
| `env_bool` | Boolean-valued environment variable using `getenv_bool` C++ API to interpret common truthy/falsy strings. | [python/triton/knobs.py:125-133]() |
| `env_int` | Integer-valued environment variable with error-checking on string cast to `int`. | [python/triton/knobs.py:135-149]() |
| `env_str` | String-valued environment variable with a default fallback value. | [python/triton/knobs.py:102-110]() |
| `env_nvidia_tool` | Special class that locates NVIDIA tool binaries (e.g., `ptxas`) and fetches versions by executing subprocesses on the path(s). Falls back to bundled defaults. | [python/triton/knobs.py:194-219]() |
| `env_class` | Dynamically loads a class by module and name from an environment variable and verifies it conforms to a specified interface/type. Useful to specify backend compilers or plugins. | [python/triton/knobs.py:154-174]() |

Knobs are then exposed via `triton.knobs` attributes, interconnected with underlying environment variables allowing runtime switching and inspection.

### Cache-Invalidating Environment Variables

Certain environment variables modify the semantics of the compiled output and so must cause cache invalidation to ensure correctness. The compiler reads these during cache key generation.

Examples include:

| Variable               | Purpose                                                                                   |
|------------------------|-------------------------------------------------------------------------------------------|
| `TRITON_DEBUG`         | Enables debug mode, including device asserts (`tl.device_assert`), extra diagnostics.     |
| `TRITON_F32_DEFAULT`   | Sets default behavior for float32 precision modes (`ieee`, `tf32`, `tf32x3`).             |
| `TRITON_OVERRIDE_ARCH` | Overrides GPU architecture used for code generation (useful for cross-compiling or testing)|

These variables are accessed through the knobs system and propagate to compilation passes and JIT key computation.

### Cache-Neutral Environment Variables

Some environment variables only affect tooling, debugging verbosity, or runtime paths but do not alter compiled code. Changing these does not invalidate caches.

Selected examples:

| Variable                  | Purpose                                                        |
|---------------------------|----------------------------------------------------------------|
| `TRITON_HOME`             | Changes the base directory for cache, downloaded dependencies, and artifacts. Defaults to `~/.triton/`. |
| `TRITON_BUILD_WITH_CLANG_LLD` | Controls which linker/compiler is used during the build process; no runtime effect.          |
| `TRITON_BUILD_WITH_CCACHE` | Enables or disables using `ccache` during C++ compilation.                  |
| `LLVM_BUILD_DIR`          | Custom LLVM build directory for compilation. No effect on runtime cache keys. |

## Build-Time Configuration System

### CMake Options and Build Helpers

Triton's build system controlled by CMake exposes options primarily configured in `CMakeLists.txt` and `python/build_helpers.py`. These control compilation flags, dependency versions, cache paths, and third-party tool locations.

Key build options include:

| Option Name                      | Description                                              | Default / Behavior                              |
|---------------------------------|----------------------------------------------------------|------------------------------------------------|
| `TRITON_BUILD_PYTHON_MODULE`    | Whether to build the Python bindings module.             | Off by default                                  |
| `TRITON_BUILD_PROTON`            | Build Proton profiler subcomponent.                       | On by default                                   |
| `TRITON_BUILD_WITH_CCACHE`       | Use `ccache` for compiler driver cache, if available.    | On by default                                   |
| `TRITON_CACHE_PATH`              | Filesystem base path for Triton cache files.             | Fail if unset; commonly `~/.triton`             |
| `TRITON_LLVM_SYSTEM_SUFFIX`     | Path suffix appended for system LLVM installation.       | Empty string by default                          |
| `TRITON_PTXAS_PATH` and variants| Paths to NVidia tools like `ptxas`, `cuobjdump`.          | Set explicitly or use bundled defaults          |

These options are passed and normalized in `build_helpers.py` before invoking CMake. Environment variables such as `TRITON_OFFLINE_BUILD` are considered to restrict network access during build.

### Example: Build Helper Arguments Flow

```mermaid
flowchart TD
    A[User Environment Variables / Arguments] --> B[python/build_helpers.py]
    B --> C[CMake Invocation with normalized flags]
    C --> D[CMakeLists.txt processes and sets build flags]
    D --> E[Build System compiles Triton and dependencies]
    E --> F[Triton binary with configured paths and features]
```

**Sources:** [CMakeLists.txt:16-90](), [python/build_helpers.py:20-63]()

### Tool Version Management

The versions of NVIDIA tools such as `ptxas`, `cuobjdump`, `nvdisasm` are managed via default JSON records (`cmake/nvidia-toolchain-version.json`) and may be overridden by environment variable paths accessed through the `env_nvidia_tool` class.

This ensures consistent tooling across builds and enables runtime checks for tool presence.

## Integration with Compiler and Runtime

### Kernel Launch Hooks and Debugging Instruments

Triton supports hooks invoked before and after kernel launches, enabled and configured through environment variables and knobs. For example, hooks registered on `runtime.launch_enter_hook` or `runtime.kernel_load_start_hook` facilitate profiling, caching notifications, or runtime diagnostics.

The hook system is implemented as a Python API (`triton.knobs.runtime`), but internally the hooks are triggered by the compiled kernel execution managed by the environment.

### Debugging Control and Profiling

`TRITON_DEBUG` enables diagnostic instrumentation during device execution, typically inserting checks like `device_assert`. Additional environment variables exist to configure the proton profiler and sanitizers (ConcurrencySanitizer, FloatingPointSanitizer, GlobalMemorySanitizer) integrated within the LLVM pipeline.

### JIT Cache Invalidation

Compilation caching keys incorporate the values of specific environment variables, ensuring re-compilation occurs when relevant flags are changed. This includes flags affecting the architecture, enabled optimizations, or floating-point modes.

Non-cache-influencing environment changes do not trigger recompilation but can activate features like more verbose tracing.

```mermaid
graph TB
    subgraph "Compilation Pipeline"
        KERNEL_SRC["Kernel Source Code"]
        CONFIG_VARS["Env Vars & Knobs (cache-influencing)"]
        COMPILE["Compiler Logic"]
        CACHE["JIT Cache"]
    end
    
    CONFIG_VARS --> COMPILE
    KERNEL_SRC --> COMPILE
    COMPILE --> CACHE

    subgraph "Runtime Control"
        CONFIG_VARS2["Env Vars (cache-neutral)"]
        DEBUG_TOOLS["Debug / Profiling / Hooks"]
    end
    CONFIG_VARS2 --> DEBUG_TOOLS
    DEBUG_TOOLS --> COMPILE
```

**Sources:** [python/triton/knobs.py:15-150](), [python/test/unit/runtime/test_launch.py:14-149](), [third_party/proton/proton/hooks/instrumentation.py:1-152]()

## Summary Table of Notable Environment Variables and Knobs

| Variable / Knob               | Category              | Effect                                                              | Cache Affects? | Default                  |
|------------------------------|-----------------------|---------------------------------------------------------------------|---------------|--------------------------|
| `TRITON_DEBUG`               | Debugging             | Enables device assertions and debug features                        | Yes           | False                    |
| `TRITON_F32_DEFAULT`         | Optimization          | Select float32 precision behaviour (`ieee`, `tf32`, `tf32x3`)       | Yes           | `"ieee"`                 |
| `TRITON_OVERRIDE_ARCH`       | Compilation Override  | Manually specify target GPU architecture                            | Yes           | None                     |
| `TRITON_HOME`                | Runtime/Cache Path    | Base directory for cache and runtime data                           | No            | `~/.triton`              |
| `TRITON_BUILD_WITH_CCACHE`   | Build Configuration  | Enables/Disables `ccache` for compilation                           | No*           | True                     |
| `TRITON_PTXAS_PATH`          | Toolchain Path        | Path to `ptxas` binary used for backend compilation                 | No            | Defaults via env_nvidia_tool |
| `TRITON_OFFLINE_BUILD`       | Build Flag            | Disables network fetches for dependencies during build              | No            | False                    |
| `TRITON_INTERPRET`           | Debugging/Mode        | Enables interpreter mode for kernel debugging                       | No            | False                    |

(*`ccache` is a build-time setting; changes require rerunning build.)

**Sources:** [python/triton/knobs.py:100-150](), [setup.py:130-165](), [python/test/unit/runtime/test_launch.py:14-149](), [CMakeLists.txt:20-90]()

## Conclusion

The Triton configuration system effectively manages the complexity of compilation and runtime options by a unified environment and Python knobs interface, combined with build-time settings. Cache-invalidating environment variables are explicitly distinguished, ensuring consistency of compiled kernels across runs. Toolchain paths and debugging hooks are externally configurable, supporting extensibility and developer diagnostics.

Careful use of these environment variables and knobs allows users to tune kernel generation and runtime behavior in Trtion with precision and transparency.

---

**Sources:**

- python/triton/knobs.py:15-150, 194-219
- setup.py:130-191
- CMakeLists.txt:16-90
- python/build_helpers.py:20-63
- python/test/unit/runtime/test_launch.py:14-149
- third_party/proton/proton/hooks/instrumentation.py:1-152
- cmake/nvidia-toolchain-version.json:1-10

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started/tutorials/parallel_reduction.png](docs/getting-started/tutorials/parallel_reduction.png)
- [python/examples/gluon/01-attention-forward.py](python/examples/gluon/01-attention-forward.py)
- [python/test/unit/runtime/test_blaslt.py](python/test/unit/runtime/test_blaslt.py)
- [python/triton_kernels/tests/test_roofline.py](python/triton_kernels/tests/test_roofline.py)
- [python/triton_kernels/triton_kernels/roofline.py](python/triton_kernels/triton_kernels/roofline.py)
- [python/tutorials/01-vector-add.py](python/tutorials/01-vector-add.py)
- [python/tutorials/02-fused-softmax.py](python/tutorials/02-fused-softmax.py)
- [python/tutorials/03-matrix-multiplication.py](python/tutorials/03-matrix-multiplication.py)
- [python/tutorials/04-low-memory-dropout.py](python/tutorials/04-low-memory-dropout.py)
- [python/tutorials/05-layer-norm.py](python/tutorials/05-layer-norm.py)
- [python/tutorials/06-fused-attention.py](python/tutorials/06-fused-attention.py)
- [python/tutorials/09-persistent-matmul.py](python/tutorials/09-persistent-matmul.py)
- [python/tutorials/gluon/04-tma.py](python/tutorials/gluon/04-tma.py)
- [python/tutorials/gluon/06-tcgen05.py](python/tutorials/gluon/06-tcgen05.py)
- [python/tutorials/gluon/07-persistence.py](python/tutorials/gluon/07-persistence.py)
- [python/tutorials/gluon/08-warp-specialization.py](python/tutorials/gluon/08-warp-specialization.py)
- [python/tutorials/gluon/09-tma-gather-scatter.py](python/tutorials/gluon/09-tma-gather-scatter.py)
- [python/tutorials/gluon/10-tcgen05-copy.py](python/tutorials/gluon/10-tcgen05-copy.py)
- [python/tutorials/gluon/11-tcgen05-mma-scaled.py](python/tutorials/gluon/11-tcgen05-mma-scaled.py)
- [test/lib/Instrumentation/CMakeLists.txt](test/lib/Instrumentation/CMakeLists.txt)
- [third_party/amd/include/hipblas_instance.h](third_party/amd/include/hipblas_instance.h)
- [third_party/amd/include/hipblas_types.h](third_party/amd/include/hipblas_types.h)
- [third_party/amd/python/test/cdna5_consan_helper.py](third_party/amd/python/test/cdna5_consan_helper.py)
- [third_party/amd/python/test/test_gluon_cdna5_consan.py](third_party/amd/python/test/test_gluon_cdna5_consan.py)
- [third_party/nvidia/include/cublas_instance.h](third_party/nvidia/include/cublas_instance.h)
- [third_party/nvidia/include/cublas_types.h](third_party/nvidia/include/cublas_types.h)
- [third_party/proton/test/conftest.py](third_party/proton/test/conftest.py)

</details>



This page serves as a guide to the various tutorials and examples available within the Triton codebase. These resources are designed to help users understand Triton's programming model, explore its capabilities, and learn how to implement high-performance GPU kernels. The tutorials cover fundamental concepts, advanced optimization techniques, and hardware-specific features, while the `examples/plugins` directory showcases practical applications and extensions.

## Python Tutorials

The `python/tutorials` directory contains a series of examples demonstrating core Triton features and common GPU programming patterns. Each tutorial focuses on a specific concept, building up from basic vector operations to complex algorithms like fused attention.

### 01-vector-add.py: Basic Vector Addition

This tutorial introduces the fundamental programming model of Triton by implementing a simple vector addition. It covers the use of the `@triton.jit` decorator to define Triton kernels and best practices for validating and benchmarking custom operations against native reference implementations.

The `add_kernel` function [python/tutorials/01-vector-add.py:29-55]() demonstrates how to:
*   Define a kernel using `@triton.jit` [python/tutorials/01-vector-add.py:29]().
*   Access program IDs (`tl.program_id`) to distribute work across parallel instances [python/tutorials/01-vector-add.py:39]().
*   Perform pointer arithmetic with `tl.arange` to access memory blocks [python/tutorials/01-vector-add.py:45]().
*   Use masks (`mask = offsets < n_elements`) to handle out-of-bounds accesses [python/tutorials/01-vector-add.py:47]().
*   Load (`tl.load`) and store (`tl.store`) data from/to global memory [python/tutorials/01-vector-add.py:50-54]().

The `add` function [python/tutorials/01-vector-add.py:62-79]() shows how to launch a Triton kernel from Python, specifying the grid dimensions and passing arguments. The `grid` function [python/tutorials/01-vector-add.py:70]() dynamically determines the number of parallel program instances based on the input size and `BLOCK_SIZE`.

#### Vector Add Kernel Structure

```mermaid
graph TD
    A[Python Host Code] --> B{triton.jit(add_kernel)};
    B --> C[add(x, y)];
    C --> D{add_kernel[grid](x, y, output, n_elements, BLOCK_SIZE)};
    D -- "Launch grid: (num_blocks,)" --> E[GPU Kernel Execution];
    E --> F[Each Program Instance (pid)];
    F -- "Calculates offsets" --> G[Load x_ptr + offsets];
    F -- "Calculates offsets" --> H[Load y_ptr + offsets];
    G --> I[x];
    H --> J[y];
    I & J --> K[output = x + y];
    K --> L[Store output_ptr + offsets];
    L --> M[Output Tensor];
```
Sources:
- [python/tutorials/01-vector-add.py:29-55]()
- [python/tutorials/01-vector-add.py:62-79]()
- [python/tutorials/01-vector-add.py:70]()

### 02-fused-softmax.py: Fused Softmax

This tutorial demonstrates the benefits of kernel fusion for bandwidth-bound operations by implementing a fused softmax. It also introduces reduction operators in Triton. The motivation highlights how a naive PyTorch implementation involves multiple memory reads and writes, which can be optimized by fusing operations into a single kernel.

The `softmax_kernel` [python/tutorials/02-fused-softmax.py:84-110]() performs the following steps for each row:
1.  Loads a row of the input matrix `X` into SRAM [python/tutorials/02-fused-softmax.py:99]().
2.  Subtracts the maximum element for numerical stability (`row - tl.max(row, axis=0)`) [python/tutorials/02-fused-softmax.py:101]().
3.  Computes the exponential (`tl.exp`) [python/tutorials/02-fused-softmax.py:103]().
4.  Calculates the sum of exponentials (`tl.sum`) [python/tutorials/02-fused-softmax.py:104]().
5.  Divides to get the softmax output [python/tutorials/02-fused-softmax.py:105]().
6.  Writes the result back to global memory `Y` [python/tutorials/02-fused-softmax.py:109]().

The `softmax` function [python/tutorials/02-fused-softmax.py:124-140]() sets up the kernel launch, including determining `BLOCK_SIZE` and `num_warps`. It also includes logic to pre-compile the kernel to get register usage and compute thread occupancy [python/tutorials/02-fused-softmax.py:143-144]().

#### Fused Softmax Data Flow

```mermaid
graph TD
    A[Input Tensor X] --> B{softmax(x)};
    B --> C{softmax_kernel[grid](...)};
    C -- "Each program instance processes a row" --> D[Load row into SRAM];
    D --> E[Subtract max for stability];
    E --> F[Compute exp(row_minus_max)];
    F --> G[Sum(numerator)];
    G --> H[Divide: numerator / denominator];
    H --> I[Write softmax_output to DRAM];
    I --> J[Output Tensor Y];
```
Sources:
- [python/tutorials/02-fused-softmax.py:84-110]()
- [python/tutorials/02-fused-softmax.py:99]()
- [python/tutorials/02-fused-softmax.py:101]()
- [python/tutorials/02-fused-softmax.py:103]()
- [python/tutorials/02-fused-softmax.py:104]()
- [python/tutorials/02-fused-softmax.py:105]()
- [python/tutorials/02-fused-softmax.py:109]()
- [python/tutorials/02-fused-softmax.py:124-140]()
- [python/tutorials/02-fused-softmax.py:143-144]()

### 03-matrix-multiplication.py: Matrix Multiplication

This tutorial details the implementation of a high-performance FP16 matrix multiplication kernel. It covers block-level matrix multiplications, multi-dimensional pointer arithmetic, program re-ordering for improved L2 cache hit rate, and automatic performance tuning.

The core idea is to divide the matrices into blocks and compute the output block by block. Each program instance computes a `[BLOCK_SIZE_M, BLOCK_SIZE_N]` block of the output matrix `C` [python/tutorials/03-matrix-multiplication.py:95-97]().

Key concepts demonstrated:
*   **Pointer Arithmetic**: Calculating memory locations for blocks of `A` and `B` using strides and `tl.arange` [python/tutorials/03-matrix-multiplication.py:78-83]().
*   **L2 Cache Optimizations**: Using a "grouped" launch order to improve data reuse and L2 cache hit rates [python/tutorials/03-matrix-multiplication.py:111-135](). This involves a custom `pid` calculation to group `BLOCK_SIZE_M` rows before moving to the next column.
*   **Autotuning**: The tutorial uses `@triton.autotune` to automatically find optimal `BLOCK_SIZE_M`, `BLOCK_SIZE_N`, `BLOCK_SIZE_K`, `GROUP_SIZE_M`, `num_stages`, and `num_warps` configurations [python/tutorials/03-matrix-multiplication.py:164-170]().

The `matmul_kernel` function [python/tutorials/09-persistent-matmul.py:113-165]() (from a related persistent matmul tutorial, but illustrating the same core logic) shows the inner loop where blocks of `A` and `B` are loaded, multiplied using `tl.dot`, and accumulated.

#### Matrix Multiplication Blocked Algorithm

```mermaid
graph TD
    A[Input A (M, K)] --> B{matmul(A, B)};
    C[Input B (K, N)] --> B;
    B --> D{matmul_kernel[grid](...)};
    D -- "Each program instance computes a C[BLOCK_M, BLOCK_N] block" --> E[Initialize accumulator (BLOCK_M, BLOCK_N)];
    E --> F{For k in range(0, K, BLOCK_K)};
    F --> G[Load A_block (BLOCK_M, BLOCK_K)];
    F --> H[Load B_block (BLOCK_K, BLOCK_N)];
    G & H --> I[accumulator += tl.dot(A_block, B_block)];
    I --> F;
    F -- "Loop ends" --> J[Store accumulator to C_block];
    J --> K[Output C (M, N)];
```
Sources:
- [python/tutorials/03-matrix-multiplication.py:95-97]()
- [python/tutorials/03-matrix-multiplication.py:78-83]()
- [python/tutorials/03-matrix-multiplication.py:111-135]()
- [python/tutorials/03-matrix-multiplication.py:164-170]()
- [python/tutorials/09-persistent-matmul.py:113-165]()

### 04-low-memory-dropout.py: Low-Memory Dropout

This tutorial presents a memory-efficient implementation of dropout that uses a single `int32` seed instead of a large bit mask tensor. It highlights the limitations of naive dropout implementations and introduces parallel pseudo-random number generation in Triton.

The `_seeded_dropout` kernel [python/tutorials/04-low-memory-dropout.py:111-131]() demonstrates:
*   Generating random numbers using `tl.rand(seed, offsets)` [python/tutorials/04-low-memory-dropout.py:127]().
*   Applying the dropout mask based on the generated random numbers [python/tutorials/04-low-memory-dropout.py:128]().
*   Conditional assignment using `tl.where` to apply the dropout logic [python/tutorials/04-low-memory-dropout.py:130]().

This approach significantly reduces memory footprint and data movement compared to traditional dropout implementations that require storing a full bit mask.

Sources:
- [python/tutorials/04-low-memory-dropout.py:111-131]()
- [python/tutorials/04-low-memory-dropout.py:127]()
- [python/tutorials/04-low-memory-dropout.py:128]()
- [python/tutorials/04-low-memory-dropout.py:130]()

### 05-layer-norm.py: Layer Normalization

This tutorial focuses on implementing a high-performance layer normalization kernel, including its backward pass. It delves into parallel reduction strategies in Triton.

The `_layer_norm_fwd_fused` kernel [python/tutorials/05-layer-norm.py:49-96]() computes the forward pass:
1.  Calculates the mean of each row [python/tutorials/05-layer-norm.py:66-72]().
2.  Calculates the variance and reciprocal standard deviation (`rstd`) [python/tutorials/05-layer-norm.py:74-81]().
3.  Normalizes the input and applies learnable weights and biases [python/tutorials/05-layer-norm.py:86-94]().

The backward pass is more complex, involving the computation of Vector-Jacobian Products (VJPs) for `x`, `w`, and `b`. The tutorial explains a parallel reduction strategy for `dw` and `db` using `GROUP_SIZE_M` independent buffers and locks to ensure thread safety [python/tutorials/05-layer-norm.py:118-129](). The `_layer_norm_bwd_dx_fused` kernel [python/tutorials/05-layer-norm.py:132-158]() implements the first stage of this backward pass.

#### Parallel Reduction for LayerNorm Backward Pass

```mermaid
graph TD
    A[Input X (M rows)] --> B{_layer_norm_bwd_dx_fused};
    B -- "Each program instance processes a row" --> C[Compute partial dW, dB for its row];
    C --> D{Accumulate partial dW, dB into shared buffers};
    D -- "Uses locks for thread safety" --> E[GROUP_SIZE_M independent buffers];
    E --> F{_layer_norm_bwd_dwdb (Stage 2)};
    F -- "Further reduces buffers" --> G[Final dW, dB];
```
Sources:
- [python/tutorials/05-layer-norm.py:49-96]()
- [python/tutorials/05-layer-norm.py:66-72]()
- [python/tutorials/05-layer-norm.py:74-81]()
- [python/tutorials/05-layer-norm.py:86-94]()
- [python/tutorials/05-layer-norm.py:118-129]()
- [python/tutorials/05-layer-norm.py:132-158]()

### 06-fused-attention.py: Fused Attention

This tutorial provides a Triton implementation of the Flash Attention v2 algorithm. It showcases advanced Triton features for optimizing complex deep learning operations.

The `_attn_fwd_inner` kernel [python/tutorials/06-fused-attention.py:47-110]() implements the core attention forward pass logic, including:
*   Loading query (`q`), key (`k`), and value (`v`) blocks using `TensorDescriptor` [python/tutorials/06-fused-attention.py:72-73](), [python/tutorials/06-fused-attention.py:98-100]().
*   Computing `qk` dot product (`tl.dot`) [python/tutorials/06-fused-attention.py:73]().
*   Applying causal masking and scaling [python/tutorials/06-fused-attention.py:74-81]().
*   Computing softmax (`tl.math.exp2`) [python/tutorials/06-fused-attention.py:82]().
*   Updating the output accumulator (`acc`) with `tl.dot(p, v, acc)` [python/tutorials/06-fused-attention.py:103]().
*   Handling different stages of the attention computation (e.g., causal vs. non-causal) [python/tutorials/06-fused-attention.py:54-62]().
*   Utilizing `warp_specialize` for potential performance gains on Hopper architecture [python/tutorials/06-fused-attention.py:69](), [python/tutorials/06-fused-attention.py:87-93]().

The tutorial also uses `@triton.autotune` with a `pre_hook` function `_host_descriptor_pre_hook` [python/tutorials/06-fused-attention.py:113-126]() to configure `TensorDescriptor` block shapes for optimal performance [python/tutorials/06-fused-attention.py:176-178]().

Sources:
- [python/tutorials/06-fused-attention.py:47-110]()
- [python/tutorials/06-fused-attention.py:72-73]()
- [python/tutorials/06-fused-attention.py:98-100]()
- [python/tutorials/06-fused-attention.py:73]()
- [python/tutorials/06-fused-attention.py:74-81]()
- [python/tutorials/06-fused-attention.py:82]()
- [python/tutorials/06-fused-attention.py:103]()
- [python/tutorials/06-fused-attention.py:54-62]()
- [python/tutorials/06-fused-attention.py:69]()
- [python/tutorials/06-fused-attention.py:87-93]()
- [python/tutorials/06-fused-attention.py:113-126]()
- [python/tutorials/06-fused-attention.py:176-178]()

### 09-persistent-matmul.py: Persistent Matmul

This tutorial explores persistent kernel implementations of matrix multiplication, where programs "persist" on the GPU and handle multiple blocks of work. It covers naive, persistent, TMA (Tensor Memory Accelerator), and CLC TMA based approaches, and benchmarks them against cuBLAS/hipBLAS.

Key aspects include:
*   **Persistent Kernel Concept**: Assigning multiple blocks of work to each program instance to reduce scheduling overhead and enable overlap [python/tutorials/gluon/07-persistence.py:14-19]().
*   **TMA and CLC TMA**: Utilizing hardware features like TMA for efficient memory transfers and Cluster Launch Control (CLC) for advanced scheduling on NVIDIA GPUs (compute capability >= 10.0) [python/tutorials/09-persistent-matmul.py:5-6]().
*   **Benchmarking**: The tutorial uses the `proton` profiler to evaluate performance [python/tutorials/09-persistent-matmul.py:9](). The `_matmul_launch_metadata` function [python/tutorials/09-persistent-matmul.py:76-87]() provides metadata for profiling.
*   **Autotuning**: Similar to `03-matrix-multiplication.py`, it uses `@triton.autotune` to find optimal configurations [python/tutorials/09-persistent-matmul.py:108-111]().
*   **BLAS Integration**: Demonstrates how to compare Triton kernels with highly optimized vendor libraries like cuBLAS [python/tutorials/09-persistent-matmul.py:45-51]().

Sources:
- [python/tutorials/gluon/07-persistence.py:14-19]()
- [python/tutorials/09-persistent-matmul.py:5-6]()
- [python/tutorials/09-persistent-matmul.py:9]()
- [python/tutorials/09-persistent-matmul.py:76-87]()
- [python/tutorials/09-persistent-matmul.py:108-111]()
- [python/tutorials/09-persistent-matmul.py:45-51]()

## Gluon Tutorials

The `python/tutorials/gluon` directory contains tutorials specifically for the experimental Gluon language frontend. Gluon offers hardware-aware types, explicit memory descriptors, and support for advanced GPU features.

### 04-tma.py: TMA (Tensor Memory Accelerator)

This tutorial introduces the Tensor Memory Accelerator (TMA) for efficient asynchronous memory transfers on Hopper and newer NVIDIA GPUs. It demonstrates how to use TMA to overlap computation with memory operations.

Key concepts:
*   **`tma.async_load`**: Initiating asynchronous loads from global memory to shared memory [python/examples/gluon/01-attention-forward.py:192]().
*   **`mbarrier`**: Using memory barriers for synchronization between asynchronous operations and computation [python/examples/gluon/01-attention-forward.py:191]().
*   **`TensorDescriptor`**: Describing the layout and properties of tensors for TMA operations [python/examples/gluon/01-attention-forward.py:12]().

Sources:
- [python/examples/gluon/01-attention-forward.py:192]()
- [python/examples/gluon/01-attention-forward.py:191]()
- [python/examples/gluon/01-attention-forward.py:12]()

### 06-tcgen05.py: TCGen5 (Tensor Core Generation 5)

This tutorial focuses on using the Tensor Core Generation 5 (TCGen5) instructions available on Blackwell GPUs for highly efficient matrix multiplications.

Key concepts:
*   **`tcgen05_mma`**: Performing matrix multiplication using TCGen5 instructions [python/examples/gluon/01-attention-forward.py:21]().
*   **`tcgen05_commit`**: Committing the results of TCGen5 operations [python/examples/gluon/01-attention-forward.py:22]().
*   **`TensorMemoryLayout`**: Defining memory layouts optimized for TCGen5 operations [python/examples/gluon/01-attention-forward.py:17]().

Sources:
- [python/examples/gluon/01-attention-forward.py:21]()
- [python/examples/gluon/01-attention-forward.py:22]()
- [python/examples/gluon/01-attention-forward.py:17]()

### 07-persistence.py: Persistent Kernels

This tutorial expands on the concept of persistent kernels introduced in `09-persistent-matmul.py`, specifically within the Gluon context. It demonstrates how to pipeline both MMA and TMA loads to achieve greater overlap and throughput.

The tutorial introduces an `MMA` wrapper (`WGMMA` for Hopper, `MMAv5` for Blackwell) [python/tutorials/gluon/07-persistence.py:93-159]() to abstract away hardware-specific tensor core operations. This wrapper provides methods like `initialize`, `issue_async_mma`, `wait_num_outstanding`, and `take_result`. The `issue_loads` function [python/tutorials/gluon/07-persistence.py:180-181]() shows how to pipeline TMA loads.

Sources:
- [python/tutorials/gluon/07-persistence.py:93-159]()
- [python/tutorials/gluon/07-persistence.py:180-181]()

### 08-warp-specialization.py: Warp Specialization

This tutorial covers warp specialization, a technique where different warps within a kernel perform distinct tasks. This can improve performance by overlapping independent operations and minimizing critical paths.

Key concepts:
*   **Partitions**: Dividing warps into groups, each performing a specific task (e.g., load, compute, store) [python/tutorials/gluon/08-warp-specialization.py:69-72]().
*   **`load_partition`**: A partition responsible for fetching inputs to shared memory using TMA [python/tutorials/gluon/08-warp-specialization.py:123-153]().
*   **`store_partition`**: A partition responsible for consuming results from shared memory and storing them to global memory [python/tutorials/gluon/08-warp-specialization.py:156-167]().
*   **Synchronization**: Using `mbarrier` and `fence_async_shared` to coordinate between partitions [python/tutorials/gluon/08-warp-specialization.py:98-121]().

Sources:
- [python/tutorials/gluon/08-warp-specialization.py:69-72]()
- [python/tutorials/gluon/08-warp-specialization.py:123-153]()
- [python/tutorials/gluon/08-warp-specialization.py:156-167]()
- [python/tutorials/gluon/08-warp-specialization.py:98-121]()

### 09-tma-gather-scatter.py: TMA Gather/Scatter

This tutorial demonstrates how to use TMA for gather and scatter operations, which are crucial for irregular memory access patterns.

### 10-tcgen05-copy.py: TCGen5 Copy

This tutorial focuses on using TCGen5 for efficient data copy operations, leveraging the capabilities of Blackwell GPUs.

### 11-tcgen05-mma-scaled.py: TCGen5 MMA Scaled

This tutorial explores scaled matrix multiplication using TCGen5 instructions, which can be important for mixed-precision computations.

## Examples/Plugins Directory

The `examples/plugins` directory contains various examples and plugins that extend Triton's functionality or demonstrate specific use cases. These can serve as starting points for developing custom backends, passes, or specialized kernels.

### `python/examples/gluon/01-attention-forward.py`

This file is a comprehensive example of a fused attention forward pass implemented using the Gluon frontend. It showcases many advanced Gluon features, including:
*   **`@gluon.constexpr_function`**: For defining functions that can be evaluated at compile time [python/examples/gluon/01-attention-forward.py:31]().
*   **`@gluon.aggregate`**: For defining data structures that can be passed between Gluon JIT functions [python/examples/gluon/01-attention-forward.py:64]().
*   **`BarrierCounter`**: A custom aggregate for managing `mbarrier` synchronization [python/examples/gluon/01-attention-forward.py:64-81]().
*   **`Channel`**: A generic mechanism for inter-CTA communication using shared memory or tensor memory, built on `mbarrier` [python/examples/gluon/01-attention-forward.py:83-174](). This includes `SharedMemoryChannel` and `TensorMemoryChannel` [python/examples/gluon/01-attention-forward.py:176-179]().
*   **`issue_async_tma_load`**: A helper function for initiating TMA loads [python/examples/gluon/01-attention-forward.py:190-193]().
*   **Blackwell-specific features**: `TensorMemoryLayout`, `allocate_tensor_memory`, `tcgen05_mma`, `tcgen05_commit` [python/examples/gluon/01-attention-forward.py:17-22]().

This example provides a rich illustration of how to combine various Gluon features to build complex, high-performance kernels.

#### Gluon Channel Communication

```mermaid
graph TD
    subgraph Producer CTA
        P1[Producer.acquire()] --> P2[mem, ready_bar];
        P2 --> P3[Write data to mem];
        P3 --> P4[mbarrier.arrive(ready_bar)];
        P4 --> P5[Producer.increment_counter()];
    end

    subgraph Consumer CTA
        C1[Consumer.acquire()] --> C2[mem, empty_bar];
        C2 --> C3[mbarrier.wait(mem.ready_bar)];
        C3 --> C4[Read data from mem];
        C4 --> C5[mbarrier.arrive(empty_bar)];
        C5 --> C6[Consumer.increment_counter()];
    end

    P4 -- "Signals data ready" --> C3;
    C5 -- "Signals buffer empty" --> P1;
```
Sources:
- [python/examples/gluon/01-attention-forward.py:31]()
- [python/examples/gluon/01-attention-forward.py:64]()
- [python/examples/gluon/01-attention-forward.py:64-81]()
- [python/examples/gluon/01-attention-forward.py:83-174]()
- [python/examples/gluon/01-attention-forward.py:176-179]()
- [python/examples/gluon/01-attention-forward.py:190-193]()
- [python/examples/gluon/01-attention-forward.py:17-22]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/RegisterTritonDialects.h](bin/RegisterTritonDialects.h)
- [docs/python-api/triton-semantics.rst](docs/python-api/triton-semantics.rst)
- [include/triton/Dialect/TritonGPU/IR/Dialect.h](include/triton/Dialect/TritonGPU/IR/Dialect.h)
- [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h](include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td](include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td)
- [include/triton/Dialect/TritonGPU/Transforms/Utility.h](include/triton/Dialect/TritonGPU/Transforms/Utility.h)
- [lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp)
- [lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp](lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp)
- [lib/Dialect/TritonGPU/IR/Dialect.cpp](lib/Dialect/TritonGPU/IR/Dialect.cpp)
- [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp](lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp](lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/Utility.cpp](lib/Dialect/TritonGPU/Transforms/Utility.cpp)
- [python/src/ir.cc](python/src/ir.cc)
- [python/test/unit/language/test_compile_errors.py](python/test/unit/language/test_compile_errors.py)
- [python/test/unit/language/test_core.py](python/test/unit/language/test_core.py)
- [python/test/unit/language/test_frontend.py](python/test/unit/language/test_frontend.py)
- [python/test/unit/runtime/test_cache.py](python/test/unit/runtime/test_cache.py)
- [python/triton/compiler/code_generator.py](python/triton/compiler/code_generator.py)
- [python/triton/compiler/compiler.py](python/triton/compiler/compiler.py)
- [python/triton/language/__init__.py](python/triton/language/__init__.py)
- [python/triton/language/core.py](python/triton/language/core.py)
- [python/triton/language/semantic.py](python/triton/language/semantic.py)
- [python/triton/runtime/interpreter.py](python/triton/runtime/interpreter.py)
- [python/triton/runtime/jit.py](python/triton/runtime/jit.py)
- [test/TritonGPU/combine.mlir](test/TritonGPU/combine.mlir)
- [third_party/amd/backend/compiler.py](third_party/amd/backend/compiler.py)
- [third_party/amd/include/TritonAMDGPUToLLVM/Passes.h](third_party/amd/include/TritonAMDGPUToLLVM/Passes.h)
- [third_party/amd/include/TritonAMDGPUToLLVM/Passes.td](third_party/amd/include/TritonAMDGPUToLLVM/Passes.td)
- [third_party/amd/include/TritonAMDGPUTransforms/Passes.h](third_party/amd/include/TritonAMDGPUTransforms/Passes.h)
- [third_party/amd/include/TritonAMDGPUTransforms/Passes.td](third_party/amd/include/TritonAMDGPUTransforms/Passes.td)
- [third_party/amd/lib/TritonAMDGPUToLLVM/CMakeLists.txt](third_party/amd/lib/TritonAMDGPUToLLVM/CMakeLists.txt)
- [third_party/amd/lib/TritonAMDGPUToLLVM/PatternTritonGPUOpToLLVM.h](third_party/amd/lib/TritonAMDGPUToLLVM/PatternTritonGPUOpToLLVM.h)
- [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/CMakeLists.txt](third_party/amd/lib/TritonAMDGPUTransforms/CMakeLists.txt)
- [third_party/amd/python/triton_amd.cc](third_party/amd/python/triton_amd.cc)
- [unittest/Dialect/TritonGPU/DialectTest.cpp](unittest/Dialect/TritonGPU/DialectTest.cpp)
- [unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp](unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp)

</details>





This page provides definitions for codebase-specific terms, hardware-specific jargon, and architectural concepts used within the Triton compiler.

## IR Stages and Dialects

Triton uses a multi-stage compilation pipeline based on MLIR. Each stage lowers the abstraction level closer to the hardware.

| Stage | Name | Description |
| :--- | :--- | :--- |
| **TTIR** | Triton Dialect | The highest-level IR, directly generated from Python AST. Represents operations on infinite-precision tensors without hardware-specific layouts. [python/triton/compiler/code_generator.py:15-16]() |
| **TTGIR** | TritonGPU Dialect | Extends TTIR with **Layout Encoding Attributes**. This stage is where most optimizations (pipelining, coalescing, layout propagation) occur. [lib/Dialect/TritonGPU/IR/Dialect.cpp:14-18]() |
| **LLIR** | LLVM IR | The final software IR stage before being handed off to backend-specific assemblers (PTX for NVIDIA, GCN for AMD). [third_party/amd/backend/compiler.py:2-3]() |

### Compilation Data Flow
```mermaid
graph TD
    subgraph "Frontend"
        A["Python AST"] -- "CodeGenerator" --> B["TTIR (tt.load, tt.dot)"]
    end
    subgraph "Middle-end"
        B -- "TritonToTritonGPUPass" --> C["TTGIR (ttg.convert_layout)"]
        C -- "Optimization Passes" --> D["Optimized TTGIR"]
    end
    subgraph "Backend"
        D -- "TritonGPUToLLVM" --> E["LLVM IR"]
        E -- "NVPTX / AMDGPU" --> F["Binary (cubin / hsaco)"]
    end

    style B stroke-width:2px
    style C stroke-width:2px
    style E stroke-width:2px
```
*Sources: [python/triton/compiler/code_generator.py:15-16](), [lib/Dialect/TritonGPU/IR/Dialect.cpp:46-59](), [third_party/amd/backend/compiler.py:140-150]()*

---

## Layout Concepts

Layouts define how tensor elements are distributed across threads, warps, and memory.

*   **LinearLayout**: A canonical representation for layout conversions using a matrix-based mapping of input dimensions to output dimensions. It is the core abstraction for the `ttg.convert_layout` operation. [lib/Dialect/TritonGPU/IR/Dialect.cpp:46-59](), [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:10-12]()
*   **BlockedEncoding**: Distributes a tensor across a grid of threads. Defined by `sizePerThread`, `threadsPerWarp`, and `warpsPerCTA`. [test/TritonGPU/combine.mlir:3-4]()
*   **SwizzledShared**: A shared memory layout that applies a XOR-based swizzle pattern to avoid bank conflicts during matrix operand loading. [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:50-51]()
*   **DotOperand**: A specialized encoding for tensors that are used as inputs to a `tt.dot` operation, often matching the specific hardware requirements of MMA or MFMA instructions. [lib/Dialect/TritonGPU/IR/Dialect.cpp:96-97]()

---

## Hardware Terms

### General & NVIDIA
*   **CTA (Cooperative Thread Array)**: Equivalent to a CUDA Thread Block. Triton kernels can launch multiple CTAs per grid. [python/test/unit/language/test_core.py:69-70]()
*   **SM (Streaming Multiprocessor)**: The hardware unit that executes CTAs.
*   **TMA (Tensor Memory Accelerator)**: Hardware in NVIDIA Hopper (sm_90+) for asynchronous multidimensional memory copies between global and shared memory.
*   **TMEM (Tensor Memory)**: A specialized high-bandwidth memory buffer in NVIDIA Blackwell (sm_100+) used by the TCGen5 engine.
*   **mbarrier**: Hardware synchronization primitive used to track the completion of asynchronous TMA operations.
*   **WGMMA (Warp Group MMA)**: Large-scale matrix-multiply-accumulate instructions that operate at the warp-group level (128 threads) on Hopper GPUs.
*   **TCGen5**: Tensor Core Generation 5, a feature on NVIDIA Blackwell GPUs for accelerated matrix operations.

### AMD Specific
*   **MFMA / WMMA**: Matrix-fused-multiply-add instructions. MFMA is used on CDNA (gfx9) architectures, while WMMA is used on RDNA (gfx11/12). [python/test/unit/language/test_core.py:82-86]()
*   **LDS (Local Data Share)**: The AMD term for on-chip shared memory.
*   **HSACO**: The binary executable format for AMD GPU kernels. [third_party/amd/backend/compiler.py:167]()
*   **VGPR / SGPR**: Vector and Scalar General Purpose Registers.
*   **Buffer Ops**: AMD-specific memory operations for efficient data access.
*   **TDM (Tensor Data Movement)**: AMD-specific hardware features for efficient data movement, particularly on `gfx1250`.
*   **Block Pingpong**: A scheduling strategy on AMD GPUs to overlap memory loads and computation by alternating between two sets of buffers. [third_party/amd/backend/compiler.py:25-26]()
*   **CDNA**: AMD's architecture for data center GPUs (e.g., CDNA2, CDNA3, CDNA4). [python/test/unit/language/test_core.py:35-38]()
*   **RDNA**: AMD's architecture for consumer GPUs (e.g., RDNA3, RDNA4). [python/test/unit/language/test_core.py:39-41]()
*   **GFX1250**: The architecture identifier for AMD CDNA5 GPUs. [python/test/unit/language/test_core.py:42]()

---

## Compiler Concepts

*   **constexpr**: A value known at compile-time. In Triton, `tl.constexpr` allows for meta-programming, such as specialization and compile-time branching. [python/triton/language/core.py:143-146](), [python/triton/compiler/code_generator.py:60-61]()
*   **Specialization**: The process of generating a specific version of a kernel based on the values of `constexpr` arguments or the alignment/type of pointer arguments. [python/triton/runtime/jit.py:22-23]()
*   **Mangling**: The generation of unique strings for function names based on their argument types and `constexpr` values to prevent collisions in the kernel cache. [python/triton/compiler/code_generator.py:32-41]()
*   **CGA (Cooperative Grid Array)**: A mechanism for CTAs to communicate and synchronize across the entire grid. [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:30]()

### Code Entity Mapping: Semantic Analysis
```mermaid
classDiagram
    class JITFunction {
        +fn: Callable
        +src: str
        +arg_names: List[str]
        +run(*args, **kwargs)
    }
    class TritonSemantic {
        +builder: ir.builder
        +to_tensor(x)
        +computation_type_impl(a_ty, b_ty)
    }
    class CodeGenerator {
        +visit_Module(node)
        +visit_BinOp(node)
        +scf_stack: List
    }
    JITFunction --> CodeGenerator : triggers
    CodeGenerator --> TritonSemantic : uses for MLIR creation
    TritonSemantic --> ir_builder : calls create_*
```
*Sources: [python/triton/runtime/jit.py:136-140](), [python/triton/compiler/code_generator.py:129-140](), [python/triton/language/semantic.py:26-34]()*

---

## Tools and Sanitizers

*   **Proton**: A lightweight profiling tool for Triton kernels.
*   **GSan (Global Sanitizer)**: A tool for detecting out-of-bounds accesses in global memory.
*   **ConSan (Control Flow Sanitizer)**: Detects divergent control flow issues that might lead to deadlocks or incorrect results in synchronized blocks. [third_party/amd/backend/compiler.py:70-71]()
*   **FpSan (Floating Point Sanitizer)**: Detects numerical issues like NaNs or Infs during kernel execution. [third_party/amd/backend/compiler.py:66-67]()
*   **triton_kernels**: A reference library of high-performance kernels (matmul, reduce, etc.) implemented in Triton.
*   **triton-to-gluon translator**: A tool for converting standard Triton kernels to the hardware-aware Gluon IR.

### Code Entity Mapping: Runtime and Backend
```mermaid
graph LR
    subgraph "Runtime"
        JIT["JITFunction (jit.py)"]
        Cache["CacheManager (cache.py)"]
    end
    subgraph "Compiler Backend"
        CUDAB["CUDABackend (nvidia/compiler.py)"]
        HIPB["HIPBackend (amd/compiler.py)"]
    end
    JIT --> Cache
    JIT -- "compile" --> CUDAB
    JIT -- "compile" --> HIPB
    CUDAB -- "ptxas" --> Bin["Binary (cubin)"]
    HIPB -- "llvm" --> HSACO["Binary (hsaco)"]
```
*Sources: [python/triton/runtime/jit.py:15-23](), [third_party/amd/backend/compiler.py:149]()*