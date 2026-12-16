# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [detours-sys/build.rs](detours-sys/build.rs)
- [docs/.gitignore](docs/.gitignore)
- [docs/.readthedocs.yaml](docs/.readthedocs.yaml)
- [docs/book.toml](docs/book.toml)
- [docs/src/SUMMARY.md](docs/src/SUMMARY.md)
- [docs/src/building.md](docs/src/building.md)
- [docs/src/faq.md](docs/src/faq.md)
- [docs/src/llama_cpp.md](docs/src/llama_cpp.md)
- [docs/src/precompiling.md](docs/src/precompiling.md)
- [docs/src/quick_start.md](docs/src/quick_start.md)
- [docs/src/troubleshooting.md](docs/src/troubleshooting.md)
- [geekbench.svg](geekbench.svg)
- [ptx/Cargo.toml](ptx/Cargo.toml)
- [ptx/src/lib.rs](ptx/src/lib.rs)
- [ptx/src/test/mod.rs](ptx/src/test/mod.rs)
- [zluda/Cargo.toml](zluda/Cargo.toml)
- [zluda_inject/Cargo.toml](zluda_inject/Cargo.toml)
- [zluda_inject/src/bin.rs](zluda_inject/src/bin.rs)
- [zluda_redirect/Cargo.toml](zluda_redirect/Cargo.toml)
- [zluda_redirect/src/lib.rs](zluda_redirect/src/lib.rs)

</details>



## Purpose and Scope

ZLUDA is a compatibility layer that enables unmodified CUDA applications to run on non-NVIDIA GPUs. It allows running NVIDIA-compiled binaries on AMD hardware with near-native performance by translating NVIDIA's Parallel Thread Execution (PTX) assembly into AMD GPU machine code and intercepting CUDA Driver and Library API calls. [README.md:1-1]().

This document introduces the system architecture, the 42-crate workspace organization, and the core subsystems. For detailed technical information, refer to:

- **PTX Translation mechanics**: [PTX Translation System](#3)
- **API Interception mechanisms**: [CUDA API Interception](#4)
- **Runtime implementation details**: [Core Runtime Implementation](#5)
- **Library emulation specifics**: [Library Emulation](#6)
- **Build and development processes**: [Development Infrastructure](#8)

**Sources:** [README.md:1-1](), [Cargo.toml:1-72]()

## System Architecture

ZLUDA acts as a "man-in-the-middle" between a CUDA application and the AMD ROCm software stack. It provides replacement libraries (`.dll` or `.so`) that export the same symbols as NVIDIA's official drivers and libraries.

### System Flow Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        CudaApp["CUDA Application<br/>(e.g., llama.cpp, Geekbench)"]
    end
    
    subgraph "ZLUDA Runtime Layer (The Interceptors)"
        NvCuda["zluda crate<br/>nvcuda.dll / libcuda.so.1"]
        CuBLAS["zluda_blas<br/>cublas64_*.dll"]
        CuDNN["zluda_dnn*<br/>cudnn64_*.dll"]
        NVML["zluda_ml<br/>nvml.dll / libnvidia-ml.so"]
    end
    
    subgraph "Translation Subsystem"
        PtxParser["ptx_parser crate<br/>parse_module_checked()"]
        PtxPasses["ptx crate<br/>to_llvm_module()"]
        LLVM["llvm_zluda<br/>LLVM IR → AMD GPU ELF"]
        Cache["zluda_cache<br/>Blake3 hashed binaries"]
    end
    
    subgraph "AMD ROCm Backend"
        HIP["HIP Runtime<br/>hipModuleLoadData()"]
        rocBLAS["rocBLAS / hipBLASLt"]
        MIOpen["MIOpen (for DNN)"]
        RSMI["ROCm-SMI (for ML)"]
    end
    
    CudaApp --> NvCuda
    CudaApp --> CuBLAS
    CudaApp --> CuDNN
    
    NvCuda --> PtxParser
    PtxParser --> PtxPasses
    PtxPasses --> LLVM
    LLVM --> Cache
    Cache --> NvCuda
    
    NvCuda --> HIP
    CuBLAS --> rocBLAS
    CuDNN --> MIOpen
    NVML --> RSMI
```

**Sources:** [Cargo.toml:5-50](), [zluda/Cargo.toml:7-32](), [ptx/src/lib.rs:5-7]()

## Core Components

### 1. Runtime and Library Emulation
ZLUDA implements several major CUDA libraries. Each crate maps CUDA-specific calls to the equivalent ROCm/HIP library calls.

| CUDA Library | ZLUDA Crate | ROCm Backend | Primary Functions |
| :--- | :--- | :--- | :--- |
| **Driver API** | `zluda` | `hip_runtime-sys` | `cuModuleLoad`, `cuLaunchKernel` |
| **cuBLAS** | `zluda_blas` | `rocblas-sys` | Matrix multiplications |
| **cuBLASLt** | `zluda_blaslt` | `hipblaslt-sys` | Optimized GEMM |
| **cuDNN** | `zluda_dnn*` | `miopen-sys` | Deep learning primitives |
| **NVML** | `zluda_ml` | `rocm_smi-sys` | Device monitoring |

The `zluda` crate specifically targets `nvcuda` as its library name [zluda/Cargo.toml:8-9]().

### 2. PTX Translation Pipeline
When an application calls `cuModuleLoad` or `cuLaunchKernel`, ZLUDA intercepts the PTX (Parallel Thread Execution) assembly code.

1.  **Parsing**: `ptx_parser` converts the PTX text into an AST [ptx/src/test/mod.rs:33-33]().
2.  **Transformation**: The `ptx` crate applies 15+ transformation passes (e.g., identifier normalization, operand expansion) to prepare the code for LLVM [ptx/src/lib.rs:1-7]().
3.  **Code Generation**: `llvm_zluda` (using LLVM 18/19) consumes the PTX IR and emits AMD-specific GPU binaries (ELF) [ptx/Cargo.toml:11-12]().
4.  **Caching**: To avoid translation overhead on subsequent runs, `zluda_cache` stores the resulting binaries indexed by a `blake3` hash of the input PTX [zluda/Cargo.toml:19-28]().

### 3. Injection and Redirection
On Windows, applications often expect `nvcuda.dll` in the system path. ZLUDA provides tools to force applications to use its libraries:
- **`zluda_inject`**: A launcher that uses Microsoft Detours to inject ZLUDA into a process [zluda_inject/Cargo.toml:25-27]().
- **`zluda_redirect`**: A DLL that hooks `LoadLibrary` calls to redirect requests for NVIDIA DLLs to ZLUDA DLLs [zluda_redirect/src/lib.rs:46-66]().
- **`zluda_ld`**: (Linux) A linker audit tool to intercept library loading via `LD_AUDIT`.

**Sources:** [zluda_redirect/src/lib.rs:1-40](), [zluda_inject/src/bin.rs:1-10](), [Cargo.toml:34-38]()

## Workspace Organization

The project is organized as a large Rust workspace with 50 members [Cargo.toml:5-50]().

### Crate Categories
- **FFI Bindings**: Located in `ext/`, these crates (e.g., `hip_runtime-sys`, `rocblas-sys`) provide the raw interface to the AMD ROCm stack [Cargo.toml:13-16]().
- **Tracing**: Crates prefixed with `zluda_trace_` are used to log API calls for debugging application failures [Cargo.toml:40-48]().
- **Utilities**: `zluda_common` and `cuda_types` provide shared error handling, types, and macros used across the entire workspace [zluda/Cargo.toml:15-27]().

### Build Profiles
ZLUDA uses custom profiles to manage the complexity of building LLVM:
- **`release-lto`**: Optimized for performance with Link Time Optimization [Cargo.toml:54-57]().
- **`dev-llvm`**: Specifically allows building LLVM in debug mode if needed, though by default LLVM is built in Release to maintain developer productivity [Cargo.toml:63-71]().

**Sources:** [Cargo.toml:1-74](), [zluda/Cargo.toml:1-32]()

## Capabilities and Performance
ZLUDA aims for "near-native" performance by ensuring that the translation from PTX to AMD machine code does not introduce significant overhead compared to NVIDIA's own `ptxas`.
- **Drop-in**: No source code changes are required for the target application.
- **Hardware Support**: Primarily targets AMD GPUs via ROCm/HIP, though the architecture is designed to be extensible.
- **Application Support**: Used successfully with tools like `llama.cpp` and Geekbench [docs/src/llama_cpp.md:1-12]().

**Sources:** [README.md:1-1](), [docs/src/quick_start.md:14-46]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [ptx/Cargo.toml](ptx/Cargo.toml)
- [ptx/src/lib.rs](ptx/src/lib.rs)
- [ptx/src/test/mod.rs](ptx/src/test/mod.rs)
- [zluda/Cargo.toml](zluda/Cargo.toml)
- [zluda/src/impl/context.rs](zluda/src/impl/context.rs)
- [zluda/src/impl/device.rs](zluda/src/impl/device.rs)
- [zluda/src/impl/function.rs](zluda/src/impl/function.rs)
- [zluda/src/impl/memory.rs](zluda/src/impl/memory.rs)
- [zluda/src/impl/mod.rs](zluda/src/impl/mod.rs)
- [zluda/src/impl/module.rs](zluda/src/impl/module.rs)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of ZLUDA's system architecture, describing how its major components work together to translate CUDA API calls into AMD ROCm equivalents. It covers the core runtime system, PTX compilation pipeline, state management, and module loading mechanisms.

For detailed information about specific subsystems:
- Workspace organization and crate structure: see [Workspace Organization](#2.1)
- Platform-specific abstractions: see [Platform Abstraction Layer](#2.2)
- PTX translation internals: see [PTX Translation System](#3)
- API interception mechanisms: see [CUDA API Interception](#4)
- Runtime API implementations: see [Core Runtime Implementation](#5)
- Library emulation details: see [Library Emulation](#6)

## Architectural Overview

ZLUDA operates as a **drop-in replacement** for NVIDIA's CUDA driver (`nvcuda.dll`/`libcuda.so`). Applications link against ZLUDA's libraries instead of NVIDIA's, and ZLUDA translates all CUDA operations to AMD ROCm at runtime without requiring application modification or recompilation.

The system consists of four major layers:

1. **API Layer**: Exports CUDA Driver API functions that applications call.
2. **Translation Layer**: Converts PTX (NVIDIA's intermediate representation) to AMD-compatible binaries via LLVM.
3. **Runtime Layer**: Manages devices, contexts, memory, and kernel execution.
4. **Backend Layer**: Interfaces with AMD's HIP runtime and ROCm libraries.

```mermaid
graph TB
    subgraph "Application"
        App["CUDA Application"]
    end
    
    subgraph "ZLUDA API Layer"
        API["Exported CUDA Functions<br/>cuModuleLoad, cuLaunchKernel, etc."]
    end
    
    subgraph "ZLUDA Translation Layer"
        Parser["ptx_parser<br/>PTX → AST"]
        PTX["ptx<br/>Transformation passes"]
        LLVM["llvm_zluda<br/>LLVM IR → AMD binary"]
    end
    
    subgraph "ZLUDA Runtime Layer"
        Driver["driver::GlobalState<br/>Device + allocation tracking"]
        Context["context::Context<br/>Thread-local stack"]
        Module["module::Module<br/>Compiled code wrapper"]
        Memory["memory allocation tracking<br/>BTreeMap of allocations"]
    end
    
    subgraph "AMD ROCm Backend"
        HIP["HIP Runtime<br/>hipModuleLoad, hipLaunchKernel"]
        ROCm["ROCm Libraries<br/>rocBLAS, MIOpen, rocFFT"]
    end
    
    App -->|"cuModuleLoad(ptx)"| API
    API --> Parser
    Parser --> PTX
    PTX --> LLVM
    LLVM -->|"AMD ELF binary"| Module
    
    App -->|"cuLaunchKernel"| API
    API --> Driver
    Driver --> Context
    Context --> Module
    Module --> HIP
    
    App -->|"cuMemAlloc"| API
    API --> Memory
    Memory --> HIP
    
    HIP --> ROCm
```

**Sources:** [zluda/src/lib.rs:1-180](), [zluda/src/impl/mod.rs:1-31](), [zluda/src/impl/driver.rs:1-130]()

## Component Architecture

### API Entry Points

ZLUDA exports CUDA Driver API functions via macros that normalize function signatures and perform error handling. The `zluda/src/lib.rs` file defines the exported symbols using the `cuda_function_declarations!` macro [zluda/src/lib.rs:67-211]().

```mermaid
graph LR
    subgraph "CUDA Application"
        AppCall["cuModuleLoadData()"]
    end
    
    subgraph "zluda/lib.rs"
        Macro["implemented! macro<br/>generates extern C functions"]
        Normalize["cuda_normalize_fn!<br/>FromCuda trait conversion"]
        Init["initialized() check"]
    end
    
    subgraph "zluda/impl/"
        Impl["r#impl::module::cuModuleLoadData()"]
    end
    
    AppCall --> Macro
    Macro --> Init
    Init --> Normalize
    Normalize --> Impl
```

The macro system performs:
- **Initialization check**: Returns `CUerror::DEINITIALIZED` if ZLUDA has been shut down [zluda/src/lib.rs:40-42]().
- **Type conversion**: Uses the `FromCuda` trait to convert C-style handles to internal Rust objects [zluda/src/lib.rs:43]().
- **Error normalization**: Wraps implementation results in `CUresult` [zluda/src/lib.rs:44-45]().

**Sources:** [zluda/src/lib.rs:33-65](), [zluda/src/lib.rs:67-211](), [zluda_common/src/lib.rs:94-133]()

### Global State Management

The runtime maintains a singleton `GlobalState` structure initialized on first API call. It tracks all AMD GPUs and active memory allocations.

```mermaid
graph TD
    subgraph "driver::global_state()"
        OnceLock["OnceLock&lt;GlobalState&gt;<br/>Thread-safe lazy init"]
    end
    
    subgraph "GlobalState"
        Devices["devices: Vec&lt;Device&gt;<br/>One per AMD GPU"]
        Cache["cache_path: Option&lt;String&gt;<br/>Compiled module cache"]
        Allocs["allocations: Mutex&lt;Allocations&gt;<br/>Tracks all memory allocations"]
    end
    
    subgraph "Device"
        ISA["_comgr_isa: CString<br/>e.g., 'gfx1030'"]
        PrimaryCtx["primary_context: LiveCheck&lt;Context&gt;<br/>Per-device default context"]
    end
    
    subgraph "Allocations"
        BTree["pointers: BTreeMap&lt;usize, AllocationInfo&gt;<br/>Maps base address → size + context"]
    end
    
    OnceLock --> Devices
    OnceLock --> Cache
    OnceLock --> Allocs
    
    Devices --> ISA
    Devices --> PrimaryCtx
    Allocs --> BTree
```

**Key responsibilities:**
- **Allocation tracking**: Maintains a `BTreeMap` in `Allocations` to support pointer queries via `cuPointerGetAttribute` [zluda/src/impl/memory.rs:184-196]().
- **Cache management**: Manages the `zluda_cache::ModuleCache` for storing compiled AMD binaries [zluda/src/impl/module.rs:162-170]().

**Sources:** [zluda/src/impl/driver.rs:18-117](), [zluda/src/impl/memory.rs:184-206](), [zluda/src/impl/module.rs:162-177]()

### Context and Device Management

ZLUDA implements CUDA's context model using a **thread-local context stack** [zluda/src/impl/context.rs:9]().

```mermaid
graph TB
    subgraph "Thread A"
        StackA["STACK: RefCell&lt;Vec&lt;(CUcontext, hipDevice_t)&gt;&gt;"]
        TopA["Top: (CUcontext, hipDevice_t)"]
    end
    
    subgraph "Context Object"
        CtxObj["Context"]
        Device["device: hipDevice_t"]
        State["state: Mutex&lt;ContextState&gt;"]
    end
    
    subgraph "ContextState"
        Modules["modules: FxHashSet&lt;CUmodule&gt;"]
        Storage["storage: FxHashMap&lt;usize, StorageData&gt;"]
    end
    
    StackA --> TopA
    TopA -.-> CtxObj
    CtxObj --> State
    State --> Modules
    State --> Storage
```

**Context operations:**
- `set_current`: Pushes a `CUcontext` onto the thread-local stack and calls `hipSetDevice` if the target device differs from the current one [zluda/src/impl/context.rs:180-211]().
- `synchronize_v2`: Ensures the correct HIP device is active before calling `hipDeviceSynchronize` [zluda/src/impl/context.rs:160-170]().

**Sources:** [zluda/src/impl/context.rs:8-39](), [zluda/src/impl/context.rs:128-146](), [zluda/src/impl/context.rs:180-211]()

## Module Loading and PTX Compilation

### Module Loading Pipeline

When an application calls `cuModuleLoadData`, ZLUDA finds the best available PTX version in the provided image and compiles it for the target AMD GPU [zluda/src/impl/module.rs:80-102]().

```mermaid
graph TD
    App["Application calls<br/>cuModuleLoadData"]
    
    subgraph "module::load_hip_module()"
        FindPTX["get_best_ptx_and_compile()<br/>Find highest SM version PTX"]
        CheckCache["ModuleCache::open()<br/>Check for existing binary"]
    end
    
    subgraph "PTX Compilation"
        ParsePTX["ptx_parser::parse_module_checked()"]
        Transform["ptx::to_llvm_module()"]
        LLVM["hipModuleLoadData()"]
    end
    
    App --> FindPTX
    FindPTX --> CheckCache
    CheckCache -->|"Cache miss"| ParsePTX
    ParsePTX --> Transform
    Transform --> LLVM
```

**Key steps:**
1. **PTX selection**: Iterates through the `CodeLibraryRef` to find the most suitable PTX text [zluda/src/impl/module.rs:86-102]().
2. **LLVM Generation**: Converts PTX AST to an LLVM module using `ptx::to_llvm_module` [ptx/src/lib.rs:5]().
3. **HIP Loading**: Loads the final binary data via `hipModuleLoadData` [zluda/src/impl/module.rs:175]().

**Sources:** [zluda/src/impl/module.rs:80-177](), [ptx/src/lib.rs:1-8](), [zluda/src/impl/module.rs:186-189]()

### Module Object Lifecycle

The `Module` structure wraps a `hipModule_t` and caches its functions [zluda/src/impl/module.rs:17-21]().

| Field | Type | Purpose |
|-------|------|---------|
| `base` | `hipModule_t` | Underlying HIP module handle [zluda/src/impl/module.rs:18]() |
| `sm_version` | `u32` | PTX SM version the module was compiled for [zluda/src/impl/module.rs:19]() |
| `mutable` | `Mutex<ModuleMutable>` | Cache for `Function` objects [zluda/src/impl/module.rs:20-25]() |

**Sources:** [zluda/src/impl/module.rs:17-59](), [zluda/src/impl/module.rs:72-78]()

## Memory Management

ZLUDA tracks all device and host allocations to support CUDA's unified memory addressing and pointer attribute queries.

**Key operations:**
- `alloc_v2`: Allocates memory via `hipMalloc` and registers it in the global allocation tracker [zluda/src/impl/memory.rs:18-24]().
- `free_v2`: Frees memory via `hipFree` and removes it from the tracker [zluda/src/impl/memory.rs:46-50]().
- `copy_dto_h_v2`: Forwards device-to-host copies to `hipMemcpyDtoH` [zluda/src/impl/memory.rs:52-58]().

**Sources:** [zluda/src/impl/memory.rs:18-50](), [zluda/src/impl/memory.rs:184-206]()

## Kernel Execution Flow

Launching a kernel involves translating CUDA dimensions and parameters to HIP's launch interface.

```mermaid
sequenceDiagram
    participant App as Application
    participant API as zluda lib.rs
    participant Func as function::launch_kernel
    participant HIP as HIP Runtime
    
    App->>API: cuLaunchKernel(func, ...)
    API->>API: initialized() check
    API->>Func: launch_kernel(f, grid, block, ...)
    Func->>HIP: hipModuleLaunchKernel(f.base, ...)
    HIP-->>Func: hipSuccess
    Func-->>API: Ok(())
    API-->>App: CUresult::SUCCESS
```

**Function management:**
- `Function` objects wrap `hipFunction_t` and store the module's SM version [zluda/src/impl/function.rs:5-8]().
- `cuLaunchKernel` implementation forwards to `hipModuleLaunchKernel` [zluda/src/impl/function.rs:74-106]().
- `get_attribute` handles CUDA-specific attributes like `CU_FUNC_ATTRIBUTE_PTX_VERSION` [zluda/src/impl/function.rs:42-72]().

**Sources:** [zluda/src/impl/function.rs:5-106](), [zluda/src/lib.rs:210]()

## Device Attribute Translation

ZLUDA translates CUDA device attributes to HIP equivalents using a mapping system [zluda/src/impl/device.rs:51-67]().

| CUDA Attribute | ZLUDA Behavior |
|----------------|----------------|
| `WARP_SIZE` | Hardcoded to 32 [zluda/src/impl/device.rs:85-88]() |
| `MAXIMUM_TEXTURE2D_LAYERED_WIDTH` | Fetched from `hipDeviceProp_t` [zluda/src/impl/device.rs:111-113]() |
| `TCC_DRIVER` | Hardcoded to 0 (unsupported) [zluda/src/impl/device.rs:94-106]() |

**Sources:** [zluda/src/impl/device.rs:69-150](), [zluda/src/impl/device.rs:18-50]()

## Child Pages

For more technical depth, see the following sub-pages:
- [Workspace Organization](#2.1) — Detailed look at the 42-crate structure and dependencies.
- [Platform Abstraction Layer](#2.2) — How ZLUDA handles OS-specific logic (Windows vs. Unix).

---

# Page: Workspace Organization

# Workspace Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rocm_setup_build.sh](.github/workflows/rocm_setup_build.sh)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [compiler/Cargo.toml](compiler/Cargo.toml)
- [cuda_types/Cargo.toml](cuda_types/Cargo.toml)
- [cuda_types/src/cusparse.rs](cuda_types/src/cusparse.rs)
- [ptx/Cargo.toml](ptx/Cargo.toml)
- [ptx/src/lib.rs](ptx/src/lib.rs)
- [ptx/src/test/mod.rs](ptx/src/test/mod.rs)
- [ptxas/Cargo.toml](ptxas/Cargo.toml)
- [ptxas/src/main.rs](ptxas/src/main.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/main.rs](xtask/src/main.rs)
- [zluda/Cargo.toml](zluda/Cargo.toml)
- [zluda_bindgen/src/main.rs](zluda_bindgen/src/main.rs)
- [zluda_common/Cargo.toml](zluda_common/Cargo.toml)
- [zluda_precompile/Cargo.toml](zluda_precompile/Cargo.toml)
- [zluda_precompile/src/main.rs](zluda_precompile/src/main.rs)

</details>



This page documents the structure of the ZLUDA workspace, which contains 50 Rust crates organized into functional groups. The workspace uses Cargo's workspace feature to manage dependencies and build profiles across all crates.

For information about build tools and automation, see [Build System (xtask)](#8.2). For CI/CD configuration, see [CI/CD Pipelines](#8.3).

---

## Workspace Structure Overview

The ZLUDA workspace is defined in [Cargo.toml:1-50]() and contains 50 member crates organized into functional categories. The workspace uses Cargo's `resolver = "2"` ([Cargo.toml:3]()) for improved dependency resolution and defines default members for common build operations ([Cargo.toml:52]()).

| Category | Number of Crates | Purpose |
|----------|------------------|---------|
| Core Infrastructure | 5 | Type definitions, macros, dark API support, and binary formats |
| PTX Compilation System | 6 | Parser, transformation passes, and compiler tools |
| Runtime Libraries | 10 | CUDA API implementations (BLAS, DNN, FFT, etc.) |
| Tracing Suite | 9 | API call logging and debugging tools |
| Injection/Redirection | 3 | Library interception and process injection |
| External Bindings | 6 | FFI bindings to ROCm and other libraries |
| Common Utilities | 2 | Shared error handling and caching |
| Build Tools | 2 | Code generation and build automation |

**Sources:** [Cargo.toml:1-52]()

---

## Crate Dependency Graph

The following diagram illustrates the relationship between the primary components of the workspace. All runtime libraries depend on `cuda_types` for type definitions, and tracing crates depend on `zluda_trace_common` for shared functionality.

```mermaid
graph TB
    subgraph "Core Infrastructure"
        cuda_types["cuda_types"]
        cuda_macros["cuda_macros"]
        dark_api["dark_api"]
        format["format"]
    end
    
    subgraph "PTX Compilation"
        ptx_parser["ptx_parser"]
        ptx_parser_macros["ptx_parser_macros"]
        ptx_parser_macros_impl["ptx_parser_macros_impl"]
        ptx["ptx"]
        llvm_zluda["llvm_zluda"]
    end
    
    subgraph "Runtime Libraries"
        zluda["zluda<br/>(nvcuda.so/dll)"]
        zluda_blas["zluda_blas"]
        zluda_blaslt["zluda_blaslt"]
        zluda_dnn["zluda_dnn"]
        zluda_dnn8["zluda_dnn8"]
        zluda_dnn9["zluda_dnn9"]
        zluda_fft["zluda_fft"]
        zluda_ml["zluda_ml"]
        zluda_sparse["zluda_sparse"]
    end
    
    subgraph "Common Utilities"
        zluda_common["zluda_common"]
        zluda_cache["zluda_cache"]
    end
    
    subgraph "Tracing Suite"
        zluda_trace["zluda_trace"]
        zluda_trace_blas["zluda_trace_blas"]
        zluda_trace_blaslt["zluda_trace_blaslt"]
        zluda_trace_dnn8["zluda_trace_dnn8"]
        zluda_trace_dnn9["zluda_trace_dnn9"]
        zluda_trace_fft["zluda_trace_fft"]
        zluda_trace_nvml["zluda_trace_nvml"]
        zluda_trace_sparse["zluda_trace_sparse"]
        zluda_trace_common["zluda_trace_common"]
    end
    
    subgraph "External Bindings"
        hip_runtime_sys["hip_runtime-sys"]
        hipblaslt_sys["hipblaslt-sys"]
        miopen_sys["miopen-sys"]
        rocblas_sys["rocblas-sys"]
        rocm_smi_sys["rocm_smi-sys"]
    end
    
    subgraph "Build Tools"
        xtask["xtask"]
        compiler["compiler"]
        ptxas["ptxas"]
        zluda_bindgen["zluda_bindgen"]
    end
    
    cuda_macros --> cuda_types
    cuda_types --> hip_runtime_sys
    cuda_types --> hipblaslt_sys
    cuda_types --> miopen_sys
    cuda_types --> rocblas_sys
    
    dark_api --> cuda_types
    format --> cuda_types
    
    ptx_parser --> ptx_parser_macros
    ptx_parser_macros --> ptx_parser_macros_impl
    ptx --> ptx_parser
    ptx --> llvm_zluda
    
    zluda --> cuda_types
    zluda --> ptx
    zluda --> dark_api
    zluda --> zluda_cache
    zluda --> zluda_common
    zluda --> hip_runtime_sys
    
    zluda_blas --> cuda_types
    zluda_blas --> rocblas_sys
    zluda_blaslt --> cuda_types
    zluda_blaslt --> hipblaslt_sys
    zluda_dnn --> cuda_types
    zluda_dnn --> miopen_sys
    zluda_ml --> cuda_types
    zluda_sparse --> cuda_types
    
    zluda_trace_common --> cuda_types
    zluda_trace --> zluda_trace_common
    zluda_trace_blas --> zluda_trace_common
    zluda_trace_blaslt --> zluda_trace_common
    zluda_trace_dnn8 --> zluda_trace_common
    zluda_trace_dnn9 --> zluda_trace_common
    zluda_trace_fft --> zluda_trace_common
    zluda_trace_nvml --> zluda_trace_common
    zluda_trace_sparse --> zluda_trace_common
    
    compiler --> ptx
    compiler --> ptx_parser
    compiler --> llvm_zluda
```

**Sources:** [Cargo.toml:5-50](), [zluda/Cargo.toml:11-30](), [ptx/Cargo.toml:10-12]()

---

## Core Infrastructure Crates

These crates provide foundational types, macros, and utilities used throughout ZLUDA:

### cuda_types
Located at [cuda_types/](), this crate defines all CUDA API types, structures, and enumerations. It serves as the bridge between CUDA's C types and Rust, with dependencies on ROCm binding crates like `hip_runtime-sys`, `rocblas-sys`, and `miopen-sys` ([cuda_types/Cargo.toml:9-14]()).

### cuda_macros
Procedural macros for code generation, including derive macros for CUDA type conversions and display implementations ([Cargo.toml:8]()).

### dark_api
Implements CUDA's undocumented internal APIs, including export tables and compressed module formats ([Cargo.toml:10]()).

### format
Provides utilities for parsing CUDA binary formats, particularly fatbin structures ([Cargo.toml:17]()).

**Sources:** [Cargo.toml:8-17](), [cuda_types/Cargo.toml:1-18]()

---

## PTX Compilation System

The PTX compilation pipeline transforms PTX assembly into AMD GPU binaries:

```mermaid
graph TD
    ptx_source["PTX Source Code"]
    
    ptx_parser["ptx_parser<br/>Lexer & AST"]
    ptx_parser_macros["ptx_parser_macros"]
    ptx_parser_macros_impl["ptx_parser_macros_impl"]
    
    ptx["ptx<br/>Transformation Passes"]
    
    llvm_zluda["llvm_zluda<br/>LLVM IR emission"]
    
    amd_binary["AMD GPU Binary"]
    
    ptx_source --> ptx_parser
    ptx_parser_macros_impl --> ptx_parser_macros
    ptx_parser_macros --> ptx_parser
    
    ptx_parser --> ptx
    ptx --> llvm_zluda
    llvm_zluda --> amd_binary
```

### ptx_parser
Lexical analysis and parsing of PTX code ([Cargo.toml:21]()). It uses macro-generated code from `ptx_parser_macros` ([ptx/Cargo.toml:10]()).

### ptx
The main transformation crate containing the compiler passes that normalize and translate PTX to LLVM IR. It exports `to_llvm_module` for use in the runtime ([ptx/src/lib.rs:5]()).

### llvm_zluda
LLVM bindings and code generation infrastructure ([Cargo.toml:6]()).

**Sources:** [Cargo.toml:6-22](), [ptx/Cargo.toml:10-12](), [ptx/src/lib.rs:1-8]()

---

## Runtime Library Implementations

ZLUDA provides runtime libraries that implement different CUDA APIs by mapping them to ROCm backends:

| Crate | Shared Library | CUDA API | ROCm Backend |
|-------|----------------|----------|--------------|
| `zluda` | `nvcuda.so/dll` | CUDA Driver API | HIP Runtime |
| `zluda_blas` | `cublas.so/dll` | cuBLAS | rocBLAS |
| `zluda_blaslt` | `cublaslt.so/dll` | cuBLASLt | hipBLASLt |
| `zluda_dnn` | `cudnn.so/dll` | cuDNN | MIOpen |
| `zluda_ml` | `nvml.so/dll` | NVML | ROCm SMI |
| `zluda_sparse` | `cusparse.so/dll` | cuSPARSE | rocSPARSE |

### zluda (Main Driver)

The primary runtime library is configured to build as a cdylib named `nvcuda` ([zluda/Cargo.toml:8-9]()). It depends on the PTX compiler, caching, and platform-specific modules ([zluda/Cargo.toml:12-34]()).

Platform-specific code is conditionally compiled:
- Windows: Uses `zluda_windows` ([zluda/Cargo.toml:34]())
- Linux: Uses `libc` and `dtor` for destructor handling ([zluda/Cargo.toml:42-43]())

**Sources:** [zluda/Cargo.toml:1-58](), [Cargo.toml:49]()

---

## Build and Infrastructure Tools

### xtask
Custom build automation using the `xtask` pattern ([Cargo.toml:24]()). It handles building, packaging (zip), and symlink creation for Linux/Windows ([xtask/src/main.rs:8-15]()).

### zluda_bindgen
A utility to generate Rust FFI bindings for ROCm libraries (HIP, rocBLAS, MIOpen, etc.) and CUDA libraries using `bindgen` ([zluda_bindgen/src/main.rs:26-51]()). It specifically handles ROCm header locations like `/opt/rocm/include/miopen/miopen.h` ([zluda_bindgen/src/main.rs:102]()).

### ROCm Setup
Environment setup is handled via shell scripts like `rocm_setup_build.sh`, which pins ROCm versions and installs necessary development packages like `hip-runtime-amd` and `rocblas-dev` ([.github/workflows/rocm_setup_build.sh:3-14]()).

**Sources:** [xtask/src/main.rs:1-212](), [zluda_bindgen/src/main.rs:26-102](), [.github/workflows/rocm_setup_build.sh:1-18]()

---

## Build Profiles

The workspace defines custom build profiles to optimize the compilation of heavy dependencies like LLVM:

```toml
[profile.release-lto]
inherits = "release"
codegen-units = 1
lto = true

[profile.dev-llvm]
inherits = "dev"

[profile.dev-llvm.package.xtask]
opt-level = 2
```

- **release-lto**: Production release profile with full Link-Time Optimization ([Cargo.toml:54-57]()).
- **dev-llvm**: Used when LLVM needs to be built in Debug mode, while keeping the `xtask` tool optimized ([Cargo.toml:63-67]()).

**Sources:** [Cargo.toml:54-71]()

---

# Page: Platform Abstraction Layer

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [cuda_macros/src/nvml.rs](cuda_macros/src/nvml.rs)
- [ext/rocm_smi-sys/src/lib.rs](ext/rocm_smi-sys/src/lib.rs)
- [format/src/format_generated_nvml.rs](format/src/format_generated_nvml.rs)
- [zluda/src/impl/os_unix.rs](zluda/src/impl/os_unix.rs)
- [zluda/src/impl/os_win.rs](zluda/src/impl/os_win.rs)
- [zluda/src/os_unix.rs](zluda/src/os_unix.rs)
- [zluda/src/os_win.rs](zluda/src/os_win.rs)
- [zluda_dnn8/build.rs](zluda_dnn8/build.rs)
- [zluda_dnn8/src/lib.rs](zluda_dnn8/src/lib.rs)
- [zluda_dnn9/build.rs](zluda_dnn9/build.rs)
- [zluda_dnn9/src/lib.rs](zluda_dnn9/src/lib.rs)
- [zluda_ml/Cargo.toml](zluda_ml/Cargo.toml)

</details>



## Purpose and Scope

The Platform Abstraction Layer provides OS-specific implementations that abstract platform differences between Unix-like systems and Windows. ZLUDA uses Rust's conditional compilation features extensively to maintain separate implementations for each platform, enabling the same codebase to compile and function correctly on both Linux and Windows.

The abstraction covers multiple areas:
- **Library redirection mechanisms**: Windows uses DLL injection via `detours-sys` and delay-load hooks, while Linux uses library path interception.
- **CUDA library implementations**: Different backends for NVML and other libraries based on available system APIs (ROCm SMI on Linux vs stubbed/basic implementations on Windows).
- **Thread management**: Platform-specific thread identification APIs for tracing and context management.
- **Dynamic linking**: Platform-specific library loading, symbol resolution, and delay-loading logic.
- **Process injection**: Windows-only functionality for injecting ZLUDA into child processes.

Sources: [zluda/src/impl/os_unix.rs:1-9](), [zluda/src/impl/os_win.rs:1-9](), [zluda/src/os_win.rs:1-17](), [zluda_ml/Cargo.toml:16-17]()

## Conditional Compilation Patterns

ZLUDA employs several Rust conditional compilation patterns to implement platform abstraction:

### Pattern 1: cfg-Gated Modules and Functions
In the main `zluda` runtime and library wrappers, platform-specific code is isolated into dedicated files that are conditionally included. For example, thread identification is split between `os_unix.rs` and `os_win.rs`.

```rust
// In zluda/src/impl/mod.rs (conceptual)
#[cfg(unix)]
pub mod os_unix;
#[cfg(windows)]
pub mod os_win;
```

Sources: [zluda/src/impl/os_unix.rs:7-9](), [zluda/src/impl/os_win.rs:7-9]()

### Pattern 2: Delay-Load and DLL Hooks (Windows Only)
On Windows, ZLUDA uses specific hooks to handle the loading of ROCm/HIP dependencies, especially when the library name might vary (e.g., `amdhip64_7.dll` vs `amdhip64_6.dll`).

```rust
#[cfg(windows)]
mod windows {
    #[no_mangle]
    static __pfnDliNotifyHook2: zluda_windows::PfnDliHook =
        zluda_windows::open_already_loaded_amdhip;
}
```

Sources: [zluda_dnn9/src/lib.rs:16-23](), [zluda/src/os_win.rs:32-34]()

### Pattern 3: Target-Specific Dependencies
The workspace uses `Cargo.toml` to restrict heavy platform-specific dependencies. For example, `rocm_smi-sys` is only pulled in on Unix targets.

Sources: [zluda_ml/Cargo.toml:16-17]()

**Platform Abstraction Architecture**

```mermaid
graph TB
    subgraph "Platform-Agnostic Interface"
        ZLUDA_CORE["zluda core runtime"]
        CUR_THREAD["current_thread()"]
    end
    
    subgraph "Conditional Compilation Layer"
        CFG_UNIX["#[cfg(unix)]"]
        CFG_WIN["#[cfg(windows)]"]
    end
    
    subgraph "Unix Implementation"
        OS_UNIX["zluda/src/impl/os_unix.rs"]
        PTHREAD["pthread_self()"]
        RSMI["rocm_smi-sys"]
    end
    
    subgraph "Windows Implementation"
        OS_WIN["zluda/src/impl/os_win.rs"]
        K32["GetCurrentThreadId()"]
        WIN_MOD["zluda/src/os_win.rs"]
        DLI_HOOKS["__pfnDliNotifyHook2"]
    end
    
    ZLUDA_CORE --> CUR_THREAD
    CUR_THREAD --> CFG_UNIX
    CUR_THREAD --> CFG_WIN
    
    CFG_UNIX --> OS_UNIX
    OS_UNIX --> PTHREAD
    
    CFG_WIN --> OS_WIN
    OS_WIN --> K32
    
    WIN_MOD --> DLI_HOOKS
```

Sources: [zluda/src/impl/os_unix.rs:3-9](), [zluda/src/impl/os_win.rs:3-9](), [zluda/src/os_win.rs:32-37](), [zluda_ml/Cargo.toml:16-17]()

## Platform-Specific Library Implementations

### Thread Identification
Thread IDs are essential for ZLUDA's context management and API tracing. The implementation differs by OS but provides a unified `u32` identifier.

| OS | Underlying Call | File |
| :--- | :--- | :--- |
| **Unix** | `pthread_self()` | [zluda/src/impl/os_unix.rs:7-9]() |
| **Windows** | `GetCurrentThreadId()` | [zluda/src/impl/os_win.rs:7-9]() |

### NVML (GPU Management Library)
The `zluda_ml` crate acts as a bridge to ROCm's SMI library.
- **Unix**: Directly links against `rocm_smi-sys` to provide real GPU metrics. [zluda_ml/Cargo.toml:16-17]()
- **Linux Symlinks**: The build system generates symlinks for `libnvidia-ml.so` and `libnvidia-ml.so.1` to intercept CUDA applications. [zluda_ml/Cargo.toml:20-23]()

### Windows Dynamic Loading and Injection
Windows requires specialized handling for library loading to ensure ZLUDA can intercept calls even in complex application environments.

#### Delay-Load Mechanism
In crates like `zluda_dnn8` and `zluda_dnn9`, the build script forces a delay-load of the HIP runtime. This allows ZLUDA to initialize itself or search for alternative library versions before the OS attempts to resolve the HIP symbols.

Sources: [zluda_dnn9/build.rs:7-8](), [zluda_dnn8/build.rs:7-8]()

#### Library Probing
ZLUDA implements a fallback mechanism for loading libraries on Windows, checking the application directory if the standard `libloading` search fails.

Sources: [zluda/src/os_win.rs:19-22](), [zluda/src/os_win.rs:24-30]()

#### Version Downgrade Hook
A specific failure hook `delay_load_downgrade_amdhip` is used to handle environments where a newer HIP version (e.g., `amdhip64_7.dll`) is requested but only an older one (e.g., `amdhip64_6.dll`) is available.

Sources: [zluda/src/os_win.rs:37-58]()

**Windows Delay-Load Hook Flow**

```mermaid
graph TD
    subgraph "OS Library Loader"
        LOAD_REQ["Request amdhip64_7.dll"]
    end

    subgraph "zluda/src/os_win.rs"
        FAIL_HOOK["delay_load_downgrade_amdhip"]
        CHECK_FAIL["DliNotify::FailLoadLib?"]
        LOAD_ALT["LoadLibraryW('amdhip64_6.dll')"]
    end

    subgraph "zluda_windows"
        DL_CHECK["delay_load_check"]
    end

    LOAD_REQ --> FAIL_HOOK
    FAIL_HOOK --> DL_CHECK
    DL_CHECK --> CHECK_FAIL
    CHECK_FAIL -- "Yes" --> LOAD_ALT
    LOAD_ALT -- "Success" --> OS_RETURN["Return HMODULE"]
```

Sources: [zluda/src/os_win.rs:39-58](), [zluda/src/os_win.rs:37]()

## Build Environment Abstraction

ZLUDA provides a consistent development environment across platforms using Docker/Devcontainers. The `Dockerfile` serves as a reference for the required platform-specific packages:

- **Linux (Ubuntu)**: Requires `rocminfo`, `rocm-smi-lib`, `hip-runtime-amd`, and various `roc*` development headers. [Dockerfile:48-60]()
- **Pathing**: The environment sets `LD_LIBRARY_PATH` equivalents via `/etc/ld.so.conf.d/rocm.conf`. [Dockerfile:61-62]()

Sources: [.devcontainer/Dockerfile:42-66]()

## Implementation Details

### Unmangled Exports
Library wrappers (e.g., `zluda_dnn9`) use a macro `export_dnn9_unmangled` to generate `no_mangle` functions. This ensures that the platform's dynamic linker can find the CUDA-compatible symbols regardless of the Rust name mangling scheme.

Sources: [zluda_dnn9/src/lib.rs:1-9](), [zluda_dnn8/src/lib.rs:1-9]()

### Thread Identification Details
- **Unix**: Uses `pthread_self` from the `pthread` library. [zluda/src/impl/os_unix.rs:2-5]()
- **Windows**: Uses `GetCurrentThreadId` from `kernel32`. [zluda/src/impl/os_win.rs:2-5]()

Sources: [zluda/src/impl/os_unix.rs:1-9](), [zluda/src/impl/os_win.rs:1-9]()

---

# Page: PTX Translation System

# PTX Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [ptx/Cargo.toml](ptx/Cargo.toml)
- [ptx/lib/zluda_ptx_impl.bc](ptx/lib/zluda_ptx_impl.bc)
- [ptx/lib/zluda_ptx_impl.cpp](ptx/lib/zluda_ptx_impl.cpp)
- [ptx/src/lib.rs](ptx/src/lib.rs)
- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/pass/mod.rs](ptx/src/pass/mod.rs)
- [ptx/src/pass/replace_instructions_with_functions.rs](ptx/src/pass/replace_instructions_with_functions.rs)
- [ptx/src/test/mod.rs](ptx/src/test/mod.rs)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)
- [zluda/Cargo.toml](zluda/Cargo.toml)

</details>



The PTX Translation System is ZLUDA's compilation pipeline that translates NVIDIA's PTX (Parallel Thread Execution) assembly language into AMD GPU-compatible LLVM IR and machine code. This system forms the core translation layer that enables CUDA applications to run on AMD hardware.

For information about the broader runtime system that loads and executes compiled PTX modules, see [Core Runtime Implementation](#5). For details on specific library implementations that use PTX, see [Library Emulation](#6).

## System Architecture

The PTX translation pipeline consists of four major components: parsing, transformation passes, LLVM code generation, and runtime library linkage.

```mermaid
graph TB
    subgraph "Input"
        PTXSource["PTX Source Code<br/>.ptx text or embedded"]
    end
    
    subgraph "Parser (ptx_parser crate)"
        Lexer["Token::lexer()<br/>logos-based tokenizer"]
        Parser["module parser<br/>winnow combinators"]
        AST["ast::Module<br/>Statement, Instruction"]
    end
    
    subgraph "Transformation Pipeline (ptx crate)"
        Pass1["normalize_identifiers"]
        Pass2["replace_known_functions"]
        Pass3["normalize_predicates"]
        Pass4["resolve_function_pointers"]
        Pass5["fix_special_registers"]
        Pass6["expand_operands"]
        Pass7["insert_post_saturation"]
        Pass8["deparamize_functions"]
        Pass9["replace_instructions_with_functions_fp_required"]
        Pass10["normalize_basic_blocks"]
        Pass11["remove_unreachable_basic_blocks"]
        Pass12["instruction_mode_to_global_mode"]
        Pass13["insert_explicit_load_store"]
        Pass14["insert_implicit_conversions"]
        Pass15["replace_instructions_with_functions"]
        Pass16["hoist_globals"]
    end
    
    subgraph "LLVM Backend"
        Emit["llvm::emit::run()<br/>ModuleEmitContext"]
        Attributes["llvm::attributes::run()"]
        Link["Link zluda_ptx_impl.bc"]
    end
    
    subgraph "Output"
        Module["Module<br/>llvm_ir + attributes_ir"]
        Binary["AMD GPU Binary<br/>ELF/code object"]
    end
    
    PTXSource --> Lexer
    Lexer --> Parser
    Parser --> AST
    
    AST --> Pass1 --> Pass2 --> Pass3 --> Pass4
    Pass4 --> Pass5 --> Pass6 --> Pass7 --> Pass8
    Pass8 --> Pass9 --> Pass10 --> Pass11 --> Pass12
    Pass12 --> Pass13 --> Pass14 --> Pass15 --> Pass16
    
    Pass16 --> Emit
    Pass16 --> Attributes
    Emit --> Link
    Attributes --> Link
    Link --> Module
    Module --> Binary
```

**Sources:** [ptx/src/pass/mod.rs:60-111]()

The pipeline is orchestrated by the `to_llvm_module` function which applies each transformation pass in sequence, with optional callbacks after each pass for debugging and profiling.

## Parser Implementation (ptx_parser)

The parser transforms raw PTX text into a typed Abstract Syntax Tree using a two-stage process: lexical analysis followed by syntax analysis. For details, see [PTX Parser and AST](#3.1).

### Lexer (Token Generation)

The lexer uses the `logos` crate to generate efficient tokenization code from token definitions. Key token types include:

| Token Type | Example | Purpose |
|------------|---------|---------|
| `Token::DotVersion` | `.version` | Directive keywords |
| `Token::Ident(&str)` | `%r0`, `func` | Identifiers |
| `Token::Decimal(&str)` | `42`, `0123` | Numeric literals |
| `Token::Hex(&str)` | `0x2A`, `0x2AU` | Hex literals |
| `Token::F32Hex(&str)` | `0f3F800000` | Float as hex bits |
| `Token::F64(&str)` | `3.14` | Float literals |

**Sources:** [ptx_parser/src/lib.rs:155-209]()

### Parser (AST Construction)

The parser uses `winnow` parser combinators to build the AST incrementally. The core data structure is `PtxParser`:

```mermaid
graph TB
    PtxParser["PtxParser<br/>Stateful&lt;tokens, PtxParserState&gt;"]
    State["PtxParserState<br/>- text: &str<br/>- errors: Vec&lt;PtxError&gt;<br/>- function_declarations: FxHashMap"]
    
    Combinators["Parser Combinators"]
    module["module parser"]
    directive["directive parser"]
    function["function parser"]
    instruction["instruction parser"]
    
    PtxParser --> State
    PtxParser --> Combinators
    Combinators --> module
    module --> directive
    directive --> function
    function --> instruction
```

**Sources:** [ptx_parser/src/lib.rs:108-122](), [ptx_parser/src/lib.rs:152-153]()

### AST Structure

The core AST types are organized hierarchically in `ptx_parser/src/ast.rs`. The `Instruction` enum is generated by a macro that provides automatic visitor support for traversing and transforming operands.

**Sources:** [ptx_parser/src/ast.rs:14-19](), [ptx_parser/src/ast.rs:21-34]()

## Transformation Passes

The transformation pipeline applies 16 sequential passes to normalize, optimize, and prepare PTX code for LLVM emission. Each pass operates on `Vec<Directive2<ast::Instruction<SpirvWord>, SpirvWord>>`. For a deep dive, see [Compiler Passes and Transformations](#3.2).

### Pass Execution Order

| Order | Pass Name | Primary Function |
|-------|-----------|------------------|
| 1 | `normalize_identifiers` | Convert string identifiers to numeric `SpirvWord` IDs |
| 5 | `fix_special_registers` | Replace special registers (`%tid`, `%ntid`, etc.) with calls |
| 7 | `insert_post_saturation` | Split saturating operations into operation + saturate |
| 12 | `instruction_mode_to_global_mode` | Compute global FP modes via control flow analysis |
| 15 | `replace_instructions_with_functions` | Replace complex instructions with runtime calls |

**Sources:** [ptx/src/pass/mod.rs:68-100](), [ptx/src/pass/insert_post_saturation.rs:4-7](), [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:106-118]()

### Key Pass: instruction_mode_to_global_mode

This pass computes global floating-point modes (denormal handling, rounding) via control flow analysis. PTX allows per-instruction modes, but LLVM/AMDGPU prefer global modes. It uses the **HiGHS** linear programming solver to minimize mode switches.

**Sources:** [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:11](), [ptx/Cargo.toml:22]()

### Key Pass: replace_instructions_with_functions

Certain PTX instructions (like `shfl.sync`) have no direct LLVM equivalent and are replaced with calls to the ZLUDA runtime library (`zluda_ptx_impl.bc`).

**Sources:** [ptx/src/pass/replace_instructions_with_functions.rs:105-175]()

## LLVM Code Generation

The LLVM backend transforms the normalized PTX AST into LLVM IR. For details, see [LLVM Code Generation](#3.3).

### Module Emission Context

```mermaid
graph TB
    ModuleEmitContext["ModuleEmitContext (ptx/src/pass/llvm/emit.rs)"]
    ModuleEmitContext --> EmitGlobal["emit_global()"]
    ModuleEmitContext --> EmitMethod["emit_method()"]
    
    EmitMethod --> MethodEmitContext["MethodEmitContext"]
    MethodEmitContext --> EmitStatement["emit_statement()"]
    EmitStatement --> EmitInstruction["emit_instruction()"]
```

**Sources:** [ptx/src/pass/llvm/emit.rs:86-107](), [ptx/src/pass/llvm/emit.rs:117-120]()

### Raw LLVM C API Usage

ZLUDA uses raw LLVM-C bindings (via `llvm_zluda`) rather than safe wrappers like Inkwell to avoid the overhead of complex type-checking logic for instruction builders.

**Sources:** [ptx/src/pass/llvm/emit.rs:1-19]()

## PTX Runtime Library (zluda_ptx_impl)

The runtime library, written in C++/HIP, provides implementations for special registers and complex instructions. For details, see [PTX Runtime Implementation](#3.4).

### Key Runtime Functions

Special register implementations use HIP/AMDGPU intrinsics:

| PTX Register | Runtime Function | HIP/AMDGPU Implementation |
|--------------|------------------|-------------------|
| `%tid` | `__zluda_ptx_impl_sreg_tid` | `__ockl_get_local_id` |
| `%laneid` | `__zluda_ptx_impl_sreg_laneid` | `__lane_id()` |
| `activemask` | `__zluda_ptx_impl_activemask` | `__builtin_amdgcn_read_exec_lo()` |

**Sources:** [ptx/lib/zluda_ptx_impl.cpp:92-101](), [ptx/lib/zluda_ptx_impl.cpp:121-124]()

## Testing Framework

ZLUDA includes a robust testing framework using the `test_ptx!` macro to compare ZLUDA/AMDGPU output against NVIDIA/CUDA baselines. For details, see [PTX Testing Framework](#3.5).

```mermaid
graph LR
    subgraph "Test Execution (ptx/src/test/spirv_run/mod.rs)"
        test_ptx["test_ptx! macro"]
        AMDGPU["[name]_amdgpu"]
        CUDA["[name]_cuda"]
        LLVM["[name]_llvm"]
    end
    
    test_ptx --> AMDGPU
    test_ptx --> CUDA
    test_ptx --> LLVM
    
    AMDGPU -->|test_hip_assert| HIP["HIP Runtime"]
    CUDA -->|test_cuda_assert| NV["CUDA Runtime"]
    LLVM -->|test_llvm_assert| IR["LLVM IR Comparison"]
```

**Sources:** [ptx/src/test/spirv_run/mod.rs:35-58]()

---

# Page: PTX Parser and AST

# PTX Parser and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)
- [ptx_parser_macros/src/lib.rs](ptx_parser_macros/src/lib.rs)
- [ptx_parser_macros_impl/src/parser.rs](ptx_parser_macros_impl/src/parser.rs)

</details>



## Purpose and Scope

This page documents the PTX (Parallel Thread Execution) lexer, parser, and Abstract Syntax Tree (AST) implementation in the `ptx_parser` crate. This is the first stage of the PTX compilation pipeline, responsible for converting PTX assembly text into a structured representation that can be processed by subsequent transformation passes.

For information about the transformation passes that consume this AST, see [3.2. Compiler Passes and Transformations](). For the final code generation stage, see [3.3. LLVM Code Generation]().

## Parser Architecture Overview

The PTX parser uses a two-phase architecture: lexical analysis (tokenization) followed by syntactic analysis (parsing). The lexer uses the `logos` crate for efficient token recognition, while the parser uses the `winnow` combinator library for composable parsing logic.

**Parsing Pipeline Flow**

```mermaid
graph LR
    PTXText["PTX Source Text<br/>.ptx file"]
    Lexer["Lexer<br/>Token::lexer()"]
    TokenStream["Token Stream<br/>Vec<(Token, Span)>"]
    Parser["Parser<br/>winnow combinators"]
    AST["AST<br/>Module<'input>"]
    Errors["Error Collection<br/>Vec<PtxError>"]
    
    PTXText -->|"Raw text"| Lexer
    Lexer -->|"Tokens with spans"| TokenStream
    TokenStream -->|"PtxParser"| Parser
    Parser -->|"Success"| AST
    Parser -->|"Failure"| Errors
    Lexer -->|"Lex errors"| Errors
    
    Parser -->|"Stateful parsing"| State["PtxParserState<br/>- errors: Vec<PtxError><br/>- function_declarations"]
```

Sources: [ptx_parser/src/lib.rs:374-387](), [ptx_parser/src/lib.rs:389-429]()

The parser supports both checked and unchecked modes. The checked mode (`parse_module_checked`) returns errors for invalid PTX [ptx_parser/src/lib.rs:389-408](), while the unchecked mode (`parse_module_unchecked`) attempts to recover and return a partial AST [ptx_parser/src/lib.rs:410-429]().

## Lexical Analysis (Tokenization)

### Token Definition and Lexer

The lexer uses the `logos` crate to define tokens through a `Token` enum. Each token variant represents a PTX language element (keywords, identifiers, literals, operators, etc.).

**Token Categories**

| Category | Examples | Token Variants |
|----------|----------|----------------|
| Keywords | `.version`, `.target`, `.entry`, `.func` | `Token::DotVersion`, `Token::DotTarget`, `Token::DotEntry`, `Token::DotFunc` |
| Identifiers | `%r0`, `label1` | `Token::Ident(&str)`, `Token::DotIdent(&str)` |
| Literals | `0x1234`, `3.14`, `"string"` | `Token::Hex(&str)`, `Token::F64(&str)`, `Token::String` |
| Operators | `+`, `-`, `*`, `/` | `Token::Add`, `Token::Minus`, `Token::Mul`, `Token::Div` |
| Special | `WARP_SZ` | `Token::WarpSz` |

Sources: [ptx_parser/src/lib.rs:1-2](), [ptx_parser/src/lib.rs:377-387]()

The lexer produces a stream of `(Token, logos::Span)` pairs, where `Span` tracks the source location for error reporting [ptx_parser/src/lib.rs:392-407]().

## Syntactic Analysis (Parsing)

### Parser State and Context

The parser uses `PtxParserState` to maintain parsing context and collect errors during parsing. The state is threaded through all parser combinators using `Stateful` from `winnow` [ptx_parser/src/lib.rs:151-153]().

**Parser State Structure**

```mermaid
graph TB
    PtxParser["PtxParser<'a, 'input><br/>Stateful wrapper"]
    
    subgraph State["PtxParserState<'a, 'input>"]
        Text["text: &'input str<br/>Original source"]
        Errors["errors: &'a mut Vec<PtxError><br/>Error accumulation"]
        FnDecls["function_declarations<br/>FxHashMap<name, (returns, inputs)>"]
    end
    
    subgraph Input["Input Stream"]
        Tokens["&'a [(Token<'input>, Span)]<br/>Token slice"]
    end
    
    PtxParser --> State
    PtxParser --> Input
```

Sources: [ptx_parser/src/lib.rs:108-113](), [ptx_parser/src/lib.rs:151-153]()

The `PtxParserState` tracks:
- **text**: The original source text for error reporting [ptx_parser/src/lib.rs:109-109]()
- **errors**: Accumulated errors during parsing [ptx_parser/src/lib.rs:110-110]()
- **function_declarations**: Map of function signatures for type checking function calls [ptx_parser/src/lib.rs:111-112]()

Sources: [ptx_parser/src/lib.rs:108-142]()

### Parser Combinators

The parser is built using `winnow` combinators. Key parsing functions include:

**Core Parser Functions**

| Function | Purpose | Returns |
|----------|---------|---------|
| `module` | Parse complete PTX module | `ast::Module<'input>` |
| `directive` | Parse top-level directive | `Option<Option<ast::Directive>>` |
| `function` | Parse function definition | `(LinkingDirective, Function)` |
| `method_declaration` | Parse function signature | `MethodDeclaration<'input, &'input str>` |
| `instruction` | Parse PTX instruction | `ast::Instruction` |
| `ident` | Parse identifier | `&'input str` |

Sources: [ptx_parser/src/lib.rs:464-483](), [ptx_parser/src/lib.rs:525-563](), [ptx_parser/src/lib.rs:638-666](), [ptx_parser/src/lib.rs:155-209]()

### Error Recovery

The parser uses `with_recovery` to handle parse errors gracefully. When a directive fails to parse, the parser skips tokens until it finds the start of the next directive [ptx_parser/src/lib.rs:525-563]().

## Abstract Syntax Tree (AST)

### Module Structure

The top-level AST node is `Module`, which contains the parsed PTX program:

```rust
pub struct Module<'input> {
    pub ptx_version: (u8, u8),           // e.g., (8, 5) for .version 8.5
    pub directives: Vec<Directive<'input, ParsedOperand<&'input str>>>,
    pub invalid_directives: usize,       // Count of parse failures
}
```

Sources: [ptx_parser/src/lib.rs:464-483]()

### Directive Types

A `Directive` represents a top-level declaration in PTX:

**Directive Taxonomy**

```mermaid
graph TB
    Directive["Directive<'input, Operand>"]
    
    Method["Method(LinkingDirective, Function)<br/>Function/kernel definition"]
    Variable["Variable(LinkingDirective, Variable)<br/>Global/const/shared variable"]
    
    Directive --> Method
    Directive --> Variable
    
    Method --> EntryKernel["Kernel<br/>.entry name(...)"]
    Method --> Function["Function<br/>.func name(...)"]
    
    Variable --> Global[".global"]
    Variable --> Const[".const"]
    Variable --> Shared[".shared"]
```

Sources: [ptx_parser/src/lib.rs:525-563](), [ptx_parser/src/lib.rs:565-581]()

### Statement and Instruction Hierarchy

PTX code within functions is represented as statements. The `Statement` enum provides categorization [ptx_parser/src/ast.rs:14-19]():

```rust
pub enum Statement<P: Operand> {
    Label(P::Ident),
    Variable(MultiVariable<P::Ident>),
    Instruction(Option<PredAt<P::Ident>>, Instruction<P>),
    Block(Vec<Statement<P>>),
}
```

Sources: [ptx_parser/src/ast.rs:14-19]()

### Instruction Representation

The `Instruction` enum is generated by the `ptx_parser_macros::generate_instruction_type!` macro [ptx_parser/src/ast.rs:36-37](). Each instruction variant contains properties that define semantics and arguments that evolve during compilation [ptx_parser/src/ast.rs:21-29]().

**Instruction Structure Example**

```mermaid
graph LR
    Instruction["Instruction<T: Operand>"]
    
    subgraph "Example: Add"
        Data["data: ArithDetails<br/>- type: ScalarType<br/>- saturate: bool<br/>- rounding: RoundingMode"]
        Args["arguments: AddArgs<T><br/>- dst: T<br/>- src1: T<br/>- src2: T"]
    end
    
    Instruction --> Data
    Instruction --> Args
    
    subgraph "Operand Type T"
        ParsedOp["ParsedOperand<&str><br/>(post-parsing)"]
        SpirvWord["SpirvWord<br/>(post-normalization)"]
    end
    
    Args -.evolves during passes.-> ParsedOp
    ParsedOp -.evolves during passes.-> SpirvWord
```

Sources: [ptx_parser/src/ast.rs:21-35](), [ptx_parser/src/ast.rs:52-61]()

The macro-generated instruction type supports visitor patterns for compiler passes: `visit`, `visit_mut`, and `map` [ptx_parser/src/ast.rs:27-31]().

**Sample Instruction Variants**

| Instruction | Data Fields | Argument Fields |
|-------------|-------------|-----------------|
| `Add` | `ArithDetails` | `dst, src1, src2` |
| `Ld` | `LdDetails` | `dst, src` |
| `Call` | `CallDetails` | `CallArgs` |
| `Mov` | `MovDetails` | `dst, src` |
| `Cvt` | `CvtDetails` | `dst, src, src2` |

Sources: [ptx_parser/src/ast.rs:52-61](), [ptx_parser/src/ast.rs:330-359](), [ptx_parser/src/ast.rs:216-224](), [ptx_parser/src/ast.rs:405-413](), [ptx_parser/src/ast.rs:232-252]()

### Type System

PTX has a rich type system represented in the AST:

**Type Hierarchy**

```mermaid
graph TB
    Type["Type"]
    
    Scalar["Scalar(ScalarType)"]
    Vector["Vector(len, ScalarType)"]
    Array["Array(Option<String>, ScalarType, Vec<u32>)"]
    Pointer["Pointer(ScalarType, StateSpace)"]
    
    Type --> Scalar
    Type --> Vector
    Type --> Array
    Type --> Pointer
    
    subgraph "ScalarType variants"
        B8["B8/U8/S8"]
        B16["B16/U16/S16/F16/BF16"]
        B32["B32/U32/S32/F32"]
        B64["B64/U64/S64/F64"]
        Pred["Pred (boolean)"]
    end
    
    Scalar --> B8
    Scalar --> B16
    Scalar --> B32
    Scalar --> B64
    Scalar --> Pred
```

Sources: [ptx_parser/src/lib.rs:1-26](), [ptx_parser/src/ast.rs:1-9]()

## Operand System

PTX operands can be registers, immediates, or complex expressions. The parser represents operands with a generic `Operand` trait [ptx_parser/src/ast.rs:14]().

**Operand Evolution Through Pipeline**

```mermaid
graph LR
    Parse["ParsedOperand<&str><br/>Parser output"]
    Norm["SpirvWord<br/>Normalized identifiers"]
    Typed["TypedOperand<br/>With type info"]
    
    Parse -->|"normalize_identifiers"| Norm
    Norm -->|"subsequent passes"| Typed
    
    subgraph "ParsedOperand variants"
        Reg1["Reg(id: &str)"]
        Imm1["Imm(val)"]
        RegOffset1["RegOffset(reg, offset)"]
        VecMember1["VecMember(vec, member)"]
    end
    
    Parse --> Reg1
    Parse --> Imm1
    Parse --> RegOffset1
    Parse --> VecMember1
```

Sources: [ptx_parser/src/lib.rs:340-351](), [ptx/src/pass/mod.rs:68-69]()

## Entry Points and Usage

### Primary Parsing Functions

The `ptx_parser` crate exposes three main entry points:

**Entry Point Functions**

| Function | Purpose | Error Handling |
|----------|---------|----------------|
| `parse_module_checked` | Parse and validate PTX | Returns `Result<Module, Vec<PtxError>>` |
| `parse_module_unchecked` | Best-effort parsing | Returns `Module` |
| `parse_for_errors` | Error detection only | Returns `Vec<PtxError>` |

Sources: [ptx_parser/src/lib.rs:389-408](), [ptx_parser/src/lib.rs:410-429](), [ptx_parser/src/lib.rs:353-372]()

### Integration with Compilation Pipeline

The parser output feeds into the PTX transformation pipeline [ptx/src/pass/mod.rs:60-111](). The `run` function in `ptx/src/pass/llvm/emit.rs` takes the normalized AST and emits LLVM IR [ptx/src/pass/llvm/emit.rs:65-84]().

## Error Handling

### PtxError Type

The parser uses `PtxError` to represent both lexer and parser errors [ptx_parser/src/lib.rs:353-372](). Errors are accumulated during parsing in `PtxParserState::errors` [ptx_parser/src/lib.rs:110-110](), implemented via the `take_error` combinator [ptx_parser/src/lib.rs:211-223]().

### Error Recovery Strategy

When parsing directives, the parser uses `with_recovery` to skip unparseable content until it finds the next directive start token [ptx_parser/src/lib.rs:525-563]().

Sources:
- `ptx_parser/src/lib.rs`
- `ptx_parser/src/ast.rs`
- `ptx/src/pass/llvm/emit.rs`
- `ptx_parser_macros/src/lib.rs`
- `ptx_parser_macros_impl/src/parser.rs`

---

# Page: Compiler Passes and Transformations

# Compiler Passes and Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptx/lib/zluda_ptx_impl.bc](ptx/lib/zluda_ptx_impl.bc)
- [ptx/lib/zluda_ptx_impl.cpp](ptx/lib/zluda_ptx_impl.cpp)
- [ptx/src/pass/deparamize_functions.rs](ptx/src/pass/deparamize_functions.rs)
- [ptx/src/pass/expand_operands.rs](ptx/src/pass/expand_operands.rs)
- [ptx/src/pass/fix_special_registers.rs](ptx/src/pass/fix_special_registers.rs)
- [ptx/src/pass/hoist_globals.rs](ptx/src/pass/hoist_globals.rs)
- [ptx/src/pass/insert_explicit_load_store.rs](ptx/src/pass/insert_explicit_load_store.rs)
- [ptx/src/pass/insert_implicit_conversions.rs](ptx/src/pass/insert_implicit_conversions.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/test.rs](ptx/src/pass/instruction_mode_to_global_mode/test.rs)
- [ptx/src/pass/mod.rs](ptx/src/pass/mod.rs)
- [ptx/src/pass/normalize_basic_blocks.rs](ptx/src/pass/normalize_basic_blocks.rs)
- [ptx/src/pass/normalize_identifiers.rs](ptx/src/pass/normalize_identifiers.rs)
- [ptx/src/pass/normalize_predicates.rs](ptx/src/pass/normalize_predicates.rs)
- [ptx/src/pass/replace_instructions_with_functions.rs](ptx/src/pass/replace_instructions_with_functions.rs)
- [ptx/src/pass/replace_instructions_with_functions_fp_required.rs](ptx/src/pass/replace_instructions_with_functions_fp_required.rs)
- [ptx/src/pass/replace_known_functions.rs](ptx/src/pass/replace_known_functions.rs)
- [ptx/src/pass/test/expand_operands/immediate_conversion.ptx](ptx/src/pass/test/expand_operands/immediate_conversion.ptx)
- [ptx/src/pass/test/expand_operands/immediates.ptx](ptx/src/pass/test/expand_operands/immediates.ptx)
- [ptx/src/pass/test/expand_operands/mod.rs](ptx/src/pass/test/expand_operands/mod.rs)
- [ptx/src/pass/test/expand_operands/vector_extract.ptx](ptx/src/pass/test/expand_operands/vector_extract.ptx)
- [ptx/src/pass/test/expand_operands/vector_operand.ptx](ptx/src/pass/test/expand_operands/vector_operand.ptx)
- [ptx/src/pass/test/expand_operands/vector_operand_convert.ptx](ptx/src/pass/test/expand_operands/vector_operand_convert.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default.ptx](ptx/src/pass/test/insert_implicit_conversions/default.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_f16x2.ptx](ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_f16x2.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_v2_b16.ptx](ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_v2_b16.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx](ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/mod.rs](ptx/src/pass/test/insert_implicit_conversions/mod.rs)
- [ptx/src/pass/test/mod.rs](ptx/src/pass/test/mod.rs)
- [ptx/src/pass/test/normalize_basic_blocks/mod.rs](ptx/src/pass/test/normalize_basic_blocks/mod.rs)
- [ptx/src/test/ll/createpolicy.ll](ptx/src/test/ll/createpolicy.ll)
- [ptx/src/test/ll/noreturn.ll](ptx/src/test/ll/noreturn.ll)
- [ptx/src/test/ll/vector8.ll](ptx/src/test/ll/vector8.ll)
- [ptx/src/test/spirv_run/vector8.ptx](ptx/src/test/spirv_run/vector8.ptx)

</details>



This document covers the 16+ transformation passes that convert PTX Abstract Syntax Tree (AST) into LLVM-ready intermediate representation. These passes form the core of ZLUDA's PTX-to-LLVM translation pipeline, handling everything from identifier normalization to instruction replacement and optimization.

For information about the initial PTX parsing and AST generation, see [PTX Parser and AST](#3.1). For details about the final LLVM IR generation, see [LLVM Code Generation](#3.3).

## Pass Pipeline Overview

The compiler executes 17 transformation passes in a fixed order defined in `to_llvm_module` function. Each pass transforms a `Vec<Directive2<Instruction, SpirvWord>>` representation.

**Pass Execution Sequence**:

```mermaid
graph TD
    AST["ast::Module"] --> P1["normalize_identifiers"]
    P1 --> P2["replace_known_functions"]
    P2 --> P3["normalize_predicates"]
    P3 --> P4["resolve_function_pointers"]
    P4 --> P5["fix_special_registers"]
    P5 --> P6["expand_operands"]
    P6 --> P7["insert_post_saturation"]
    P7 --> P8["deparamize_functions"]
    P8 --> P9["replace_instructions_with_functions_fp_required"]
    P9 --> P10["normalize_basic_blocks"]
    P10 --> P11["remove_unreachable_basic_blocks"]
    P11 --> P12["instruction_mode_to_global_mode"]
    P12 --> P13["insert_explicit_load_store"]
    P13 --> P14["insert_implicit_conversions"]
    P14 --> P15["replace_instructions_with_functions"]
    P15 --> P16["hoist_globals"]
    P16 --> P17["llvm::emit::run"]
    P17 --> MODULE["llvm_zluda::utils::Module"]
```

**State Threading**: `GlobalStringIdentResolver2` is passed mutably through all passes to maintain identifier mappings. Some passes also use `SpecialRegistersMap` for special register handling.

Sources: [ptx/src/pass/mod.rs:60-111]()

## Core Data Structures

**Primary Pass Data Types**:

```mermaid
graph TD
    subgraph "Type Parameters"
        I["Instruction Type<br/>Generic Parameter"]
        P["Operand Type<br/>Generic Parameter"]
    end
    
    subgraph "Core Types"
        DIR["Directive2&lt;I, P&gt;"]
        FN["Function2&lt;I, P&gt;"]
        STMT["Statement&lt;I, P&gt;"]
        SW["SpirvWord(u32)"]
    end
    
    subgraph "Resolver Types"
        GSI["GlobalStringIdentResolver2"]
        SR["ScopedResolver"]
        SRM["SpecialRegistersMap"]
    end
    
    DIR --> FN
    FN --> STMT
    STMT --> SW
    GSI --> SR
    SR --> SRM
```

| Structure | Definition Location | Purpose |
|-----------|-------------------|---------|
| `Directive2<I, P>` | [ptx/src/pass/mod.rs:40-60]() | Enum with `Method(Function2<I,P>)` and `Variable(LinkingDirective, Variable<P>)` variants |
| `Function2<I, P>` | [ptx/src/pass/mod.rs:60-100]() | Contains `body: Option<Vec<Statement<I,P>>>`, `name: SpirvWord`, `is_kernel: bool`, rounding/denormal modes |
| `Statement<I, P>` | [ptx/src/pass/mod.rs:100-150]() | Enum with `Instruction(I)`, `Label(P)`, `Conditional(BrachCondition)`, `Conversion(ImplicitConversion)`, etc. |
| `SpirvWord` | [ptx/src/pass/mod.rs:150-160]() | Newtype wrapper around `u32` used as universal identifier |
| `GlobalStringIdentResolver2` | [ptx/src/pass/mod.rs:160-200]() | Maps `SpirvWord` to `(Option<Cow<str>>, Option<(Type, StateSpace)>)` |

**Type Evolution**: Early passes use `ast::Instruction<SpirvWord>`, later passes transform to intermediate representations before final LLVM emission.

Sources: [ptx/src/pass/mod.rs:1-462]()

## Pass Categories

### Normalization and Identifier Resolution Passes

**normalize_identifiers** ([ptx/src/pass/normalize_identifiers.rs]()):
- Converts string identifiers to `SpirvWord` identifiers
- Uses `ScopedResolver` to handle nested scopes
- Maps function names, variable names, and labels to unique IDs

**normalize_predicates** ([ptx/src/pass/normalize_predicates.rs]()):
- Transforms predicated instructions into explicit control flow
- Converts `@p instruction` into conditional branches
- Generates `BrachCondition` statements with `if_true` and `if_false` labels
- Folds predicated branches: `@p bra label` becomes single conditional branch

**normalize_basic_blocks** ([ptx/src/pass/normalize_basic_blocks.rs]()):
- Ensures each function starts with a label [ptx/src/pass/normalize_basic_blocks.rs:6-10]()
- Inserts explicit jumps before labels to simplify control flow [ptx/src/pass/normalize_basic_blocks.rs:10-15]()
- Converts multiple returns into a single `ret;` exit point for mode computation [ptx/src/pass/normalize_basic_blocks.rs:11-17]()

Sources: [ptx/src/pass/mod.rs:60-90](), [ptx/src/pass/normalize_predicates.rs:1-91](), [ptx/src/pass/normalize_basic_blocks.rs:1-141]()

### Instruction-to-Function Replacement Passes

**replace_instructions_with_functions** ([ptx/src/pass/replace_instructions_with_functions.rs]()):

Replaces PTX instructions with calls to runtime library functions defined in `zluda_ptx_impl.bc`. Uses `ZLUDA_PTX_PREFIX = "__zluda_ptx_impl_"` for function names [ptx/src/pass/mod.rs:37]().

**Instruction Mapping**:

```mermaid
graph LR
    subgraph "PTX_Instructions"
        ACT["Activemask"]
        BFE["Bfe"]
        BFI["Bfi"]
        BAR["Bar/BarRed"]
        SHFL["ShflSync"]
        SLEEP["Nanosleep"]
        CVT["Cvt (e4m3x2, e5m2x2)"]
    end
    
    subgraph "Runtime_Functions"
        ACT_F["__zluda_ptx_impl_activemask"]
        BFE_F["__zluda_ptx_impl_bfe_u32/u64/s32/s64"]
        BFI_F["__zluda_ptx_impl_bfi_b32/b64"]
        BAR_F["__zluda_ptx_impl_bar_sync"]
        SHFL_F["__zluda_ptx_impl_shfl_sync_*_b32"]
        SLEEP_F["__zluda_ptx_impl_nanosleep_u32"]
        CVT_F["__zluda_ptx_impl_cvt_rn_f16x2_*"]
    end
    
    ACT --> ACT_F
    BFE --> BFE_F
    BFI --> BFI_F
    BAR --> BAR_F
    SHFL --> SHFL_F
    SLEEP --> SLEEP_F
    CVT --> CVT_F
```

**Replacement Strategy**:
1. Match instruction pattern in `run_statements` [ptx/src/pass/replace_instructions_with_functions.rs:90-105]()
2. Generate `CallDetails` with return/input argument types [ptx/src/pass/replace_instructions_with_functions.rs:164-168]()
3. Call `get_or_declare_function` to register function declaration [ptx/src/pass/replace_instructions_with_functions.rs:59-88]()
4. Emit `Statement::Instruction(ast::Instruction::Call { ... })` [ptx/src/pass/replace_instructions_with_functions.rs:163-175]()
5. For complex returns (e.g., `shfl.sync` with predicate), unpack via `RepackVector` [ptx/src/pass/replace_instructions_with_functions.rs:176-180]()

**ShflSync Special Handling**: `shfl.sync` with predicate output returns packed `<2 x i32>` which is unpacked into result and predicate [ptx/src/pass/replace_instructions_with_functions.rs:124-154]():
- Step 1: Call `shfl_sync_*_b32_pred` → returns `v2u32`
- Step 2: `RepackVector` extracts `dst` and `dst_pred_wide`
- Step 3: `Cvt` narrows `dst_pred_wide` (u32) to `dst_pred` (pred)

**replace_instructions_with_functions_fp_required** ([ptx/src/pass/replace_instructions_with_functions_fp_required.rs]()):

Specifically replaces `div.rn.ftz.f32` with a function call sequence [ptx/src/pass/replace_instructions_with_functions_fp_required.rs:1-10](). Since the division implementation requires different FTZ modes for its internal parts, it is split into two functions prefixed with a `FpModeRequired` noop to carry FTZ metadata [ptx/src/pass/replace_instructions_with_functions_fp_required.rs:5-10]().

Sources: [ptx/src/pass/replace_instructions_with_functions.rs:1-411](), [ptx/src/pass/replace_instructions_with_functions_fp_required.rs:1-150](), [ptx/src/pass/mod.rs:34-36]()

### Special Register and Function Resolution

**fix_special_registers** ([ptx/src/pass/fix_special_registers.rs]()):
- Replaces PTX special registers (`%tid`, `%ntid`, `%ctaid`, `%nctaid`, `%clock`, `%laneid`, `%lanemask_lt`, `%lanemask_ge`) with function calls [ptx/src/pass/mod.rs:142-152]()
- Uses `SpecialRegistersMap` to track register usage
- Example: `%tid.x` → `call @__zluda_ptx_impl_sreg_tid(i8 0)` [ptx/src/pass/mod.rs:157-160]()
- Creates vector reads for multi-dimensional registers [ptx/src/pass/mod.rs:169-177]()

**resolve_function_pointers** ([ptx/src/pass/resolve_function_pointers.rs]()):
- Resolves function pointer references to concrete function identifiers [ptx/src/pass/mod.rs:78-79]()

**replace_known_functions** ([ptx/src/pass/replace_known_functions.rs]()):
- Substitutes known function patterns with optimized implementations [ptx/src/pass/mod.rs:72-73]()

Sources: [ptx/src/pass/mod.rs:74-77](), [ptx/src/pass/fix_special_registers.rs]()

### Operand Expansion and Type Handling

**expand_operands** ([ptx/src/pass/expand_operands.rs]()):
- Flattens complex operand expressions into simpler forms [ptx/src/pass/mod.rs:82-83]()
- Expands vector operands and handles immediate conversions [ptx/src/pass/test/expand_operands/mod.rs:21-26]()

**deparamize_functions** ([ptx/src/pass/deparamize_functions.rs]()):
- Converts `.param` space variables to `.reg` space where possible [ptx/src/pass/mod.rs:86-87]()

Sources: [ptx/src/pass/mod.rs:78-82](), [ptx/src/pass/expand_operands.rs]()

### Saturation and Conversion Insertion

**insert_post_saturation** ([ptx/src/pass/insert_post_saturation.rs]()):
- Splits saturating arithmetic into computation + saturation [ptx/src/pass/mod.rs:84-85]()
- Handles `Cvt`, `Fma`, `Add`, `Mul`, `Mad` instructions with `saturate: true`

**insert_implicit_conversions** ([ptx/src/pass/insert_implicit_conversions.rs]()):
- Inserts type conversions required by PTX semantic rules [ptx/src/pass/insert_implicit_conversions.rs:7-19]()
- Handles "auto-bitcast" and special `ld`/`st`/`cvt` conversion rules [ptx/src/pass/insert_implicit_conversions.rs:8-15]()
- Inserts `Statement::Conversion(ImplicitConversion)` where needed [ptx/src/pass/insert_implicit_conversions.rs:124-132]()

**insert_explicit_load_store** ([ptx/src/pass/insert_explicit_load_store.rs]()):
- Converts stateful memory operations to explicit load/store [ptx/src/pass/mod.rs:97-98]()

Sources: [ptx/src/pass/insert_post_saturation.rs:1-195](), [ptx/src/pass/insert_implicit_conversions.rs:1-540]()

### Floating-Point Mode Management

**instruction_mode_to_global_mode** ([ptx/src/pass/instruction_mode_to_global_mode/mod.rs]()):

Converts per-instruction floating-point modes to function-scoped modes via control flow analysis.

**Mode Conversion Algorithm**:

```mermaid
graph TD
    BUILD["Build ControlFlowGraph<br/>entry_points, basic_blocks, graph"]
    EXTRACT["Extract InstructionModes<br/>denormal_f32, denormal_f16f64<br/>rounding_f32, rounding_f16f64"]
    COMPUTE["compute_single_mode_insertions<br/>Per-mode optimization"]
    LP["Linear Programming Optimization<br/>highs solver, minimize insertions"]
    RESOLVE["Build ResolvedControlFlowGraph<br/>Merge optimization results"]
    EMIT["Emit Statement::SetMode<br/>ModeRegister operations"]
    
    BUILD --> EXTRACT
    EXTRACT --> COMPUTE
    COMPUTE --> LP
    LP --> RESOLVE
    RESOLVE --> EMIT
```

**Optimization Process**:
1. Build CFG from basic blocks and branches [ptx/src/pass/instruction_mode_to_global_mode/test.rs:41-54]()
2. Compute mode requirements at each basic block entry/exit [ptx/src/pass/instruction_mode_to_global_mode/test.rs:55-56]()
3. Identify optimal kernel-level vs basic-block-level mode settings [ptx/src/pass/instruction_mode_to_global_mode/test.rs:65-70]()
4. Emit `Statement::SetMode` at insertion points.

Sources: [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:1-1124](), [ptx/src/pass/instruction_mode_to_global_mode/test.rs:1-188](), [ptx/src/pass/mod.rs:95-96]()

### Control Flow and Optimization Passes

**remove_unreachable_basic_blocks** ([ptx/src/pass/remove_unreachable_basic_blocks.rs]()):
- Removes basic blocks unreachable from function entry [ptx/src/pass/mod.rs:93-94]()

**hoist_globals** ([ptx/src/pass/hoist_globals.rs]()):
- Moves global variable declarations to module level [ptx/src/pass/mod.rs:112-113]()

Sources: [ptx/src/pass/mod.rs:89-113]()

## Runtime Library Integration

The passes integrate with `zluda_ptx_impl.bc`, a pre-compiled LLVM bitcode library containing HIP/ROCm implementations of PTX operations [ptx/src/pass/mod.rs:36]().

**Runtime Library Construction**:

```mermaid
graph LR
    CPP["zluda_ptx_impl.cpp<br/>C++ source with HIP intrinsics"]
    BC["zluda_ptx_impl.bc<br/>LLVM bitcode"]
    LINK["Linked at LLVM level<br/>during compilation"]
    
    CPP -->|"clang -emit-llvm"| BC
    BC --> LINK
```

**Function Categories in zluda_ptx_impl.cpp**:

| Category | Implementation Example | AMD Intrinsic |
|----------|----------------------|---------------|
| Warp Operations | `activemask()` [ptx/lib/zluda_ptx_impl.cpp:92]() | `__builtin_amdgcn_read_exec_lo()` |
| Thread Indexing | `sreg_tid(member)` [ptx/lib/zluda_ptx_impl.cpp:98]() | `__ockl_get_local_id(member)` |
| Bitfield Ops | `bfe_u32(base, pos, len)` [ptx/lib/zluda_ptx_impl.cpp:145]() | `__ockl_bfe_u32(base, pos, len)` |
| Warp Masking | `sreg_lanemask_le()` [ptx/lib/zluda_ptx_impl.cpp:126]() | Custom logic using `laneid` |

Sources: [ptx/lib/zluda_ptx_impl.cpp:1-215](), [ptx/src/pass/mod.rs:35-37](), [ptx/src/pass/replace_instructions_with_functions.rs:62-91]()

## Testing Infrastructure

Each pass includes comprehensive test infrastructure using the `test_pass!` macro [ptx/src/pass/test/mod.rs:16-35]().

**Test Execution**:
1. `test_pass!` macro reads a `.ptx` file [ptx/src/pass/test/mod.rs:22]()
2. Splits content into input and expected output [ptx/src/pass/test/mod.rs:23-26]()
3. Runs the specific pass and serializes the AST using `StatementFormatter` [ptx/src/pass/test/mod.rs:163-195]()
4. Asserts equality between serialized output and expected PTX [ptx/src/pass/test/mod.rs:31]()

**Test Serialization**: The `function_to_string` [ptx/src/pass/test/mod.rs:70-161]() and `statement_to_string` functions allow verifying pass results by converting the transformed AST back into readable PTX text.

Sources: [ptx/src/pass/test/mod.rs:1-250](), [ptx/src/pass/test/insert_implicit_conversions/mod.rs:1-21](), [ptx/src/pass/test/expand_operands/mod.rs:1-19]()

## Pass Data Flow Summary

**Type Evolution Through Passes**:

```mermaid
graph LR
    AST["ast::Module&lt;'input&gt;<br/>string identifiers"]
    DIR1["Vec&lt;Directive2&lt;ast::Instruction&lt;SpirvWord&gt;, SpirvWord&gt;&gt;"]
    DIR2["Vec&lt;Directive2&lt;ExpandedInstruction, SpirvWord&gt;&gt;"]
    LLVM["llvm_zluda::utils::Module"]
    
    AST -->|"normalize_identifiers"| DIR1
    DIR1 -->|"15 transformation passes"| DIR2
    DIR2 -->|"llvm::emit::run"| LLVM
```

**Resolver Threading**:
- `GlobalStringIdentResolver2<'input>`: Created once, passed mutably through all passes [ptx/src/pass/mod.rs:67]()
- `ScopedResolver`: Used only in `normalize_identifiers` for scope tracking [ptx/src/pass/mod.rs:68-70]()

Sources: [ptx/src/pass/mod.rs:60-111]()

---

# Page: LLVM Code Generation

# LLVM Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [llvm_zluda/Cargo.toml](llvm_zluda/Cargo.toml)
- [llvm_zluda/build.rs](llvm_zluda/build.rs)
- [llvm_zluda/src/compile.rs](llvm_zluda/src/compile.rs)
- [llvm_zluda/src/device-libs/ockl.bc](llvm_zluda/src/device-libs/ockl.bc)
- [llvm_zluda/src/device-libs/ocml.bc](llvm_zluda/src/device-libs/ocml.bc)
- [llvm_zluda/src/lib.cpp](llvm_zluda/src/lib.cpp)
- [llvm_zluda/src/utils.rs](llvm_zluda/src/utils.rs)
- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/attributes.rs](ptx/src/pass/llvm/attributes.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/pass/llvm/mod.rs](ptx/src/pass/llvm/mod.rs)
- [ptx/src/test/ll/uint_to_fp_bf16.ll](ptx/src/test/ll/uint_to_fp_bf16.ll)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx/src/test/spirv_run/uint_to_fp_bf16.ptx](ptx/src/test/spirv_run/uint_to_fp_bf16.ptx)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)

</details>



ZLUDA converts transformed PTX ASTs into LLVM IR and compiles them to AMD GPU ELF executables. This occurs after PTX parsing ([PTX Parser and AST](#3.1)) and transformation passes ([Compiler Passes and Transformations](#3.2)).

## Entry Point and Pipeline

The `run` function in `ptx/src/pass/llvm/emit.rs` is the primary entry point for emitting LLVM IR from the PTX IR representation. It accepts a `GlobalStringIdentResolver2` and a vector of `Directive2` objects, producing an `llvm::Module`.

**LLVM IR Generation and Compilation Pipeline**

```mermaid
graph TB
    subgraph "ptx crate (Code Generation)"
        emit_run["emit::run()<br/>ptx/src/pass/llvm/emit.rs"]
        ModuleEmitContext["ModuleEmitContext::new()<br/>ptx/src/pass/llvm/emit.rs"]
        emit_method["emit_method()<br/>ptx/src/pass/llvm/emit.rs"]
        LLVMAddFunction["LLVMAddFunction()"]
        LLVMCreateBuilder["LLVMCreateBuilderInContext()"]
        emit_inst["emit_instruction()<br/>ptx/src/pass/llvm/emit.rs"]
    end
    
    subgraph "llvm_zluda crate (Compilation)"
        compile["compile()<br/>llvm_zluda/src/compile.rs"]
        LLVMRunPasses["LLVMRunPasses(O3)"]
        TargetMachine["TargetMachine::emit_to_memory_buffer()"]
        LLDLink["LLVMZludaLinkWithLLD()"]
        ELF["Vec<u8> ELF binary"]
    end
    
    emit_run --> ModuleEmitContext
    ModuleEmitContext --> emit_method
    emit_method --> LLVMAddFunction
    emit_method --> LLVMCreateBuilder
    emit_method --> emit_inst
    emit_run -- "Result<llvm::Module>" --> compile
    
    compile --> LLVMRunPasses
    LLVMRunPasses --> TargetMachine
    TargetMachine --> LLDLink
    LLDLink --> ELF
```

**Sources:** [ptx/src/pass/llvm/emit.rs:65-84](), [ptx/src/pass/llvm/emit.rs:117-128](), [llvm_zluda/src/compile.rs:91-180]()

## LLVM Wrapper Types

ZLUDA defines RAII wrappers around LLVM C API types in `llvm_zluda/src/utils.rs`. These wrappers manage the lifecycle of LLVM objects and provide a Rust-friendly interface for module verification and bitcode handling.

**LLVM Wrapper Type Hierarchy**

```mermaid
graph TB
    subgraph "Wrapper Structs (llvm_zluda/src/utils.rs)"
        Context["Context(LLVMContextRef)<br/>lines 22-44"]
        Module["Module(LLVMModuleRef)<br/>lines 46-128"]
        MemoryBuffer["MemoryBuffer(LLVMMemoryBufferRef)<br/>lines 173-197<br/>impl Deref: &[u8]"]
        TargetMachine["TargetMachine(LLVMTargetMachineRef)<br/>lines 199-251"]
    end
    
    subgraph "LLVM C API"
        LLVMContextCreate["LLVMContextCreate()"]
        LLVMModuleCreateWithName["LLVMModuleCreateWithNameInContext()"]
        LLVMWriteBitcode["LLVMWriteBitcodeToMemoryBuffer()"]
        LLVMVerifyModule["LLVMVerifyModule()"]
        LLVMCreateTargetMachine["LLVMCreateTargetMachine()"]
    end
    
    Context -->|"Context::new()"| LLVMContextCreate
    Module -->|"Module::new(ctx, name)"| LLVMModuleCreateWithName
    Module -->|"verify()"| LLVMVerifyModule
    Module -->|"write_bitcode_to_memory()"| LLVMWriteBitcode
    TargetMachine -->|"new()"| LLVMCreateTargetMachine
```

| Type | Purpose | Drop Behavior |
|------|---------|---------------|
| `Context` | Wraps `LLVMContextRef` | Calls `LLVMContextDispose` [llvm_zluda/src/utils.rs:38-44]() |
| `Module` | Wraps `LLVMModuleRef`, provides verification and linking | Calls `LLVMDisposeModule` [llvm_zluda/src/utils.rs:122-128]() |
| `MemoryBuffer` | Wraps `LLVMMemoryBufferRef`, implements `Deref<Target=[u8]>` | Calls `LLVMDisposeMemoryBuffer` [llvm_zluda/src/utils.rs:180-187]() |
| `TargetMachine` | Wraps `LLVMTargetMachineRef` for code generation | Calls `LLVMDisposeTargetMachine` (via auto-generated FFI) |

**Sources:** [llvm_zluda/src/utils.rs:22-251]()

## Address Space Mapping

The `get_state_space` function at `ptx/src/pass/llvm/mod.rs:49-66` maps PTX state spaces to AMDGPU LLVM address space constants.

**Address Space Constants and Mapping**

```mermaid
graph LR
    subgraph "PTX State Spaces (ast::StateSpace)"
        Reg["Reg"]
        Generic["Generic"]
        Local["Local"]
        Global["Global"]
        Const["Const"]
        Shared["Shared"]
        ParamEntry["ParamEntry"]
    end
    
    subgraph "AMDGPU Address Spaces (u32 constants)"
        PRIVATE["PRIVATE_ADDRESS_SPACE = 5"]
        GENERIC_AS["GENERIC_ADDRESS_SPACE = 0"]
        GLOBAL["GLOBAL_ADDRESS_SPACE = 1"]
        CONSTANT["CONSTANT_ADDRESS_SPACE = 4"]
        SHARED_AS["SHARED_ADDRESS_SPACE = 3"]
    end
    
    Reg --> PRIVATE
    Generic --> GENERIC_AS
    Local --> PRIVATE
    Global --> GLOBAL
    Const --> CONSTANT
    Shared --> SHARED_AS
    ParamEntry --> CONSTANT
```

| PTX `ast::StateSpace` | AMDGPU Address Space Constant | Value |
|----------------------|------------------------------|-------|
| `Reg` | `PRIVATE_ADDRESS_SPACE` | 5 |
| `Generic` | `GENERIC_ADDRESS_SPACE` | 0 |
| `ParamEntry` | `CONSTANT_ADDRESS_SPACE` | 4 |
| `Local` | `PRIVATE_ADDRESS_SPACE` | 5 |
| `Global` | `GLOBAL_ADDRESS_SPACE` | 1 |
| `Const` | `CONSTANT_ADDRESS_SPACE` | 4 |
| `Shared` | `SHARED_ADDRESS_SPACE` | 3 |

**Sources:** [ptx/src/pass/llvm/mod.rs:12-17](), [ptx/src/pass/llvm/mod.rs:49-66]()

## Scalar Type Conversion

The `get_scalar_type` function converts PTX scalar types to their LLVM equivalents.

**PTX to LLVM Type Mapping**

| `ast::ScalarType` | LLVM Type Function | LLVM Type |
|-------------------|-------------------|-----------|
| `Pred` | `LLVMInt1TypeInContext` | i1 |
| `S8`, `B8`, `U8` | `LLVMInt8TypeInContext` | i8 |
| `S32`, `B32`, `U32` | `LLVMInt32TypeInContext` | i32 |
| `S64`, `B64`, `U64` | `LLVMInt64TypeInContext` | i64 |
| `F16` | `LLVMHalfTypeInContext` | half |
| `F32` | `LLVMFloatTypeInContext` | float |
| `F64` | `LLVMDoubleTypeInContext` | double |
| `BF16` | `LLVMBFloatTypeInContext` | bfloat |
| `F16x2` | `LLVMVectorType(LLVMHalf, 2)` | <2 x half> |

**Sources:** [ptx/src/pass/llvm/mod.rs:19-47]()

## AMDGPU Backend Compilation

The `compile` function in `llvm_zluda/src/compile.rs` performs the final transformation from LLVM IR to an AMD GPU executable (ELF).

**Compilation Flow (llvm_zluda/src/compile.rs)**

1.  **Linking**: Links the main module with `ptx_impl.bc` (ZLUDA PTX runtime), `ockl.bc`, and `ocml.bc` (ROCm device libraries) [llvm_zluda/src/compile.rs:103-116]().
2.  **Optimization**: Runs the LLVM pass builder with `default<O3>` optimization level [llvm_zluda/src/compile.rs:149-163]().
3.  **Code Generation**: Uses `LLVMTargetMachineEmitToMemoryBuffer` to generate an object file [llvm_zluda/src/compile.rs:178-180]().
4.  **Final Linking**: Invokes `LLVMZludaLinkWithLLD` to link the object file into a final ELF executable, incorporating kernel metadata [llvm_zluda/src/compile.rs:215-225]().

**Special Features and Attributes**
ZLUDA sets specific AMDGPU target features: `-wavefrontsize64,+cumode` [llvm_zluda/src/compile.rs:129](). It also injects ROCm-specific constants like `__oclc_ISA_version` based on the target `gcn_arch` [llvm_zluda/src/compile.rs:70-89]().

**Sources:** [llvm_zluda/src/compile.rs:70-225](), [llvm_zluda/src/utils.rs:106-113]()

## Testing and Verification

ZLUDA uses a comprehensive testing framework to ensure parity between PTX and LLVM IR generation. The `test_ptx!` and `test_ptx_llvm!` macros in `ptx/src/test/spirv_run/mod.rs` compare PTX execution against reference LLVM IR.

**Test Macros**
- `test_ptx_llvm!`: Compares emitted LLVM IR against a reference `.ll` file [ptx/src/test/spirv_run/mod.rs:22-33]().
- `test_ptx!`: Runs the kernel on both AMDGPU (via HIP) and CUDA to verify numerical results [ptx/src/test/spirv_run/mod.rs:35-63]().

**Sources:** [ptx/src/test/spirv_run/mod.rs:22-127]()

---

# Page: PTX Runtime Implementation

# PTX Runtime Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptx/lib/zluda_ptx_impl.bc](ptx/lib/zluda_ptx_impl.bc)
- [ptx/lib/zluda_ptx_impl.cpp](ptx/lib/zluda_ptx_impl.cpp)
- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/pass/mod.rs](ptx/src/pass/mod.rs)
- [ptx/src/pass/replace_instructions_with_functions.rs](ptx/src/pass/replace_instructions_with_functions.rs)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)

</details>



This page describes the PTX runtime implementation layer in ZLUDA, focusing on three key components: special register handling, the floating-point mode register system, and the runtime library functions provided by `zluda_ptx_impl.bc`. For information about the LLVM code generation that consumes this runtime, see [3.3](). For details on the transformation passes that prepare code for runtime integration, see [3.2]().

## Overview

ZLUDA's PTX runtime implementation bridges the gap between PTX semantics and AMD GPU capabilities. It provides:

1.  **Runtime Library**: Pre-compiled LLVM bitcode (`zluda_ptx_impl.bc`) containing implementations of PTX operations that don't map directly to LLVM or AMD instructions [ptx/src/pass/mod.rs:36-37]().
2.  **Special Register Handlers**: Functions that access GPU thread/block IDs and other special values [ptx/src/pass/mod.rs:142-152]().
3.  **Mode Register System**: Infrastructure for managing floating-point denormal and rounding modes at function level rather than instruction level [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:106-118]().

The runtime is implemented in C++/HIP, compiled to LLVM bitcode, and linked into each translated PTX module during compilation [ptx/src/pass/mod.rs:136-139]().

Sources: [ptx/src/pass/mod.rs:1-139](), [ptx/lib/zluda_ptx_impl.cpp:1-50]()

## PTX Runtime Library Architecture

### Integration Flow
The runtime library follows a specific compilation and integration pattern:

1.  **Source**: [ptx/lib/zluda_ptx_impl.cpp]() contains C++/HIP implementations.
2.  **Compilation**: Compiled with Clang to LLVM bitcode targeting AMD GPUs (e.g., `gfx1030`) [ptx/lib/zluda_ptx_impl.cpp:18-31]().
3.  **Embedding**: Bitcode is embedded in the binary at [ptx/src/pass/mod.rs:36]() as `ZLUDA_PTX_IMPL`.
4.  **Linking**: Linked with generated LLVM IR during module compilation [ptx/src/pass/mod.rs:136-139]().

### Function Naming Convention
All runtime functions use the prefix `__zluda_ptx_impl_` defined at [ptx/src/pass/mod.rs:37](). In the C++ source, functions are declared with the `FUNC` macro:
`#define FUNC(NAME) __device__ __attribute__((retain)) __zluda_ptx_impl_##NAME` [ptx/lib/zluda_ptx_impl.cpp:81]().

**Diagram: Runtime Library Integration Flow**
```mermaid
graph TB
    subgraph "Compilation Pipeline"
        PTXSource["PTX Source Code"]
        Passes["Transformation Passes"]
        ReplaceFunc["replace_instructions_with_functions.rs"]
        EmitLLVM["llvm::emit::run"]
    end
    
    subgraph "Runtime Library"
        CPPSource["zluda_ptx_impl.cpp"]
        Bitcode["zluda_ptx_impl.bc"]
        Functions["__zluda_ptx_impl_*"]
    end
    
    subgraph "Linking"
        ModuleLLVM["Module LLVM IR"]
        Linked["Linked Module"]
        AMDBinary["AMD GPU Binary"]
    end
    
    PTXSource --> Passes
    Passes --> ReplaceFunc
    ReplaceFunc --> EmitLLVM
    
    CPPSource -->|"Clang -emit-llvm"| Bitcode
    Bitcode --> Functions
    
    EmitLLVM --> ModuleLLVM
    ModuleLLVM --> Linked
    Functions --> Linked
    Linked --> AMDBinary
```
Sources: [ptx/src/pass/mod.rs:36-37](), [ptx/lib/zluda_ptx_impl.cpp:1-82](), [ptx/src/pass/llvm/emit.rs:65-84]()

## Special Registers

ZLUDA maps PTX special registers to runtime function calls that wrap ROCm device library calls or AMDGCN builtins.

### Special Register Enumeration
The `PtxSpecialRegister` enum at [ptx/src/pass/mod.rs:142-152]() defines supported registers:

| PTX Register | Enum Variant | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `%tid` | `Tid` | `Vector(4, U32)` | Thread ID within block |
| `%ntid` | `Ntid` | `Vector(4, U32)` | Block dimension |
| `%ctaid` | `Ctaid` | `Vector(4, U32)` | Block ID within grid |
| `%nctaid` | `Nctaid` | `Vector(4, U32)` | Grid dimension |
| `%clock` | `Clock` | `U32` | Clock counter |
| `%lanemask_lt` | `LanemaskLt` | `U32` | Lane mask less than current lane |
| `%laneid` | `Laneid` | `U32` | Lane ID within warp |

Sources: [ptx/src/pass/mod.rs:142-191]()

### Implementation Mappings
Vector registers return a scalar `u32` for a specific component (x, y, z) passed as a `u8` argument [ptx/src/pass/mod.rs:193-205]().

**Diagram: Special Register Code Entity Mapping**
```mermaid
graph LR
    subgraph "PTX Register Space"
        PTXTid["%tid.x"]
        PTXLaneid["%laneid"]
        PTXExec["%activemask"]
    end
    
    subgraph "ZLUDA Runtime (zluda_ptx_impl.cpp)"
        SregTid["FUNC(sreg_tid)"]
        SregLaneid["FUNC(sreg_laneid)"]
        Activemask["FUNC(activemask)"]
    end
    
    subgraph "ROCm / AMD Builtins"
        OcklLocalId["__ockl_get_local_id"]
        LaneId["__lane_id()"]
        ReadExec["__builtin_amdgcn_read_exec_lo()"]
    end
    
    PTXTid --> SregTid
    PTXLaneid --> SregLaneid
    PTXExec --> Activemask
    
    SregTid --> OcklLocalId
    SregLaneid --> LaneId
    Activemask --> ReadExec
```
Sources: [ptx/lib/zluda_ptx_impl.cpp:92-124](), [ptx/src/pass/mod.rs:142-205]()

## Mode Register System

PTX allows per-instruction modifiers for denormals and rounding. ZLUDA's `instruction_mode_to_global_mode` pass converts these to function-level LLVM attributes.

### Mode State Representation
The `InstructionModes` struct tracks requirements for a block or instruction [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:106-111]():
*   `denormal_f32` / `denormal_f16f64`: `FlushToZero` or `Preserve` [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:28-32]().
*   `rounding_f32` / `rounding_f16f64`: `NearestEven`, `Zero`, `NegativeInf`, `PositiveInf` [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:66-72]().

### Analysis and Optimization
The pass builds a `Graph` of basic blocks [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:305-307]() and solves for optimal mode placement to minimize transitions. It inserts `Statement::SetMode` instructions where changes are required [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:647-655]().

### LLVM Attribute Mapping
During emission, modes are mapped to AMDGPU-specific attributes [ptx/src/pass/llvm/emit.rs:144-158]():
*   `denormal-fp-math-f32`: Maps to `llvm_ftz` values [ptx/src/pass/llvm/emit.rs:144-148]().
*   `amdgpu-ieee`: Set to `false` [ptx/src/pass/llvm/emit.rs:159]().

Sources: [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:25-150](), [ptx/src/pass/llvm/emit.rs:142-159]()

## Runtime Function Categories

### Bit Field Operations
PTX `bfe` and `bfi` instructions are replaced by calls to `__zluda_ptx_impl_bfe_*` and `__zluda_ptx_impl_bfi_*` [ptx/lib/zluda_ptx_impl.cpp:145-221](). These handle edge cases like out-of-bounds `pos` or `len` which differ between NVIDIA and standard AMD builtins [ptx/lib/zluda_ptx_impl.cpp:160-170]().

### Shuffle and Barrier Operations
*   **Shuffle**: `shfl.sync` is lowered to `__zluda_ptx_impl_shfl_sync_*` [ptx/src/pass/replace_instructions_with_functions.rs:106-117](). The implementation uses `__builtin_amdgcn_ds_bpermute` [ptx/lib/zluda_ptx_impl.cpp:242-254]().
*   **Barrier**: `bar.sync` maps to `__builtin_amdgcn_s_barrier()` [ptx/lib/zluda_ptx_impl.cpp:223-227]().

### Math Approximations
Approximate math functions (e.g., `sqrt.approx.f32`) are implemented in the runtime library to handle denormal scaling factors manually, ensuring consistency regardless of the hardware's FTZ mode [ptx/lib/zluda_ptx_impl.cpp:332-343]().

### Matrix Multiply-Accumulate (MMA)
MMA instructions are replaced with dimension-specific runtime functions like `mma_sync_aligned_m16n8k16_*` [ptx/src/pass/replace_instructions_with_functions.rs:357-360](). These wrap AMD's WMMA builtins [ptx/lib/zluda_ptx_impl.cpp:431-450]().

Sources: [ptx/lib/zluda_ptx_impl.cpp:124-450](), [ptx/src/pass/replace_instructions_with_functions.rs:106-394]()

## Saturation Handling

The `insert_post_saturation` pass identifies instructions with the `.sat` modifier (e.g., `add.sat.f32`) [ptx/src/pass/insert_post_saturation.rs:63-67](). It decomposes them into a standard operation followed by a `Statement::FpSaturate` [ptx/src/pass/insert_post_saturation.rs:230-240](), which the LLVM emitter then lowers to a clamp operation.

Sources: [ptx/src/pass/insert_post_saturation.rs:1-240]()

---

# Page: PTX Testing Framework

# PTX Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda_check/src/win.rs](cuda_check/src/win.rs)
- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/pass/test/expand_operands/vector_extract.ptx](ptx/src/pass/test/expand_operands/vector_extract.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default.ptx](ptx/src/pass/test/insert_implicit_conversions/default.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_f16x2.ptx](ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_f16x2.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_v2_b16.ptx](ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_v2_b16.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx](ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/mod.rs](ptx/src/pass/test/insert_implicit_conversions/mod.rs)
- [ptx/src/pass/test/mod.rs](ptx/src/pass/test/mod.rs)
- [ptx/src/test/ll/assertfail.ll](ptx/src/test/ll/assertfail.ll)
- [ptx/src/test/ll/extern_func.ll](ptx/src/test/ll/extern_func.ll)
- [ptx/src/test/ll/lanemask_lt.ll](ptx/src/test/ll/lanemask_lt.ll)
- [ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32.ll](ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32.ll)
- [ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32_2x.ll](ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32_2x.ll)
- [ptx/src/test/ll/mma_m16n8k16_f32_f16_f16_f32.ll](ptx/src/test/ll/mma_m16n8k16_f32_f16_f16_f32.ll)
- [ptx/src/test/ll/mma_m16n8k32_s32_s8_s8_s32.ll](ptx/src/test/ll/mma_m16n8k32_s32_s8_s8_s32.ll)
- [ptx/src/test/ll/set_gt_f16x2.ll](ptx/src/test/ll/set_gt_f16x2.ll)
- [ptx/src/test/spirv_run/mma_m16n8k16_f32_bf16_bf16_f32.ptx](ptx/src/test/spirv_run/mma_m16n8k16_f32_bf16_bf16_f32.ptx)
- [ptx/src/test/spirv_run/mma_m16n8k16_f32_bf16_bf16_f32_2x.ptx](ptx/src/test/spirv_run/mma_m16n8k16_f32_bf16_bf16_f32_2x.ptx)
- [ptx/src/test/spirv_run/mma_m16n8k16_f32_f16_f16_f32.ptx](ptx/src/test/spirv_run/mma_m16n8k16_f32_f16_f16_f32.ptx)
- [ptx/src/test/spirv_run/mma_m16n8k32_s32_s8_s8_s32.ptx](ptx/src/test/spirv_run/mma_m16n8k32_s32_s8_s8_s32.ptx)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx/src/test/spirv_run/set_gt_f16x2.ptx](ptx/src/test/spirv_run/set_gt_f16x2.ptx)
- [ptx/src/test/spirv_run/verify.py](ptx/src/test/spirv_run/verify.py)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)

</details>



## Purpose and Scope

The PTX Testing Framework provides comprehensive testing infrastructure for validating the PTX-to-LLVM compilation pipeline and runtime behavior. This framework tests both individual compiler passes in isolation and end-to-end execution of PTX kernels on multiple backends (AMDGPU, CUDA, and LLVM IR verification).

For information about the overall PTX compilation pipeline, see [PTX Translation System](#3). For details on individual compiler passes, see [Compiler Passes and Transformations](#3.2).

## Testing Architecture Overview

The testing framework consists of three distinct testing strategies, each targeting different validation goals:

```mermaid
graph TB
    PTXSource["PTX Source<br/>(.ptx files)"]
    
    subgraph "Test Variants"
        AMDGPU["AMDGPU Test<br/>test_ptx!<br/>_amdgpu suffix"]
        CUDA["CUDA Test<br/>test_ptx!<br/>_cuda suffix"]
        LLVM["LLVM IR Test<br/>test_ptx_llvm!<br/>_llvm suffix"]
        AMDGPU32["AMDGPU 32-bit Test<br/>test_ptx_with_32!<br/>_amdgpu32 suffix"]
    end
    
    subgraph "Pass Testing"
        PassTest["Compiler Pass Test<br/>test_pass! macro<br/>StatementFormatter"]
    end
    
    subgraph "Execution Backends"
        HIPRuntime["HIP Runtime<br/>test_hip_assert"]
        CUDARuntime["CUDA Runtime<br/>test_cuda_assert"]
        LLVMVerify["LLVM IR Verification<br/>test_llvm_assert"]
        ZLUDA32["ZLUDA 32-bit Runtime<br/>test_zluda32_assert"]
    end
    
    PTXSource --> AMDGPU
    PTXSource --> CUDA
    PTXSource --> LLVM
    PTXSource --> AMDGPU32
    PTXSource --> PassTest
    
    AMDGPU --> HIPRuntime
    CUDA --> CUDARuntime
    LLVM --> LLVMVerify
    AMDGPU32 --> ZLUDA32
    
    PassTest --> PassValidation["Text-based AST<br/>Comparison"]
```

**Testing Strategy Diagram**

The framework generates multiple test functions for each PTX kernel to ensure cross-platform consistency and IR correctness.

Sources: [ptx/src/test/spirv_run/mod.rs:22-103](), [ptx/src/pass/test/mod.rs:16-35]()

## Test Macro System

### test_ptx! Macro

The `test_ptx!` macro is the primary entry point for defining end-to-end kernel tests. It generates three test variants automatically: AMDGPU execution, CUDA reference execution, and LLVM IR validation.

**Macro Variants:**

```mermaid
graph LR
    TestPTX["test_ptx!<br/>(fn_name, input, output)"]
    
    TestPTX --> GenAMDGPU["Generate:<br/>fn_name_amdgpu()"]
    TestPTX --> GenCUDA["Generate:<br/>fn_name_cuda()"]
    TestPTX --> GenLLVM["Generate:<br/>fn_name_llvm()"]
    
    GenAMDGPU --> AMDCall["test_hip_assert"]
    GenCUDA --> CUDACall["test_cuda_assert"]
    GenLLVM --> LLVMCall["test_llvm_assert"]
    
    AMDCall --> ReadFile["read_test_file!<br/>fn_name.ptx"]
    CUDACall --> ReadFile
    GenLLVM --> ReadLLFile["read_test_file!<br/>../ll/fn_name.ll"]
```

**test_ptx! Macro Expansion**

**Usage Pattern:**
```rust
test_ptx!(ld_st, [1u64], [1u64]);
test_ptx!(mov, [1u64], [1u64]);
test_ptx!(mul_lo, [1u64], [2u64]);
```

The macro expects:
- **fn_name**: Test name (also the PTX file name).
- **input**: Input data array passed to the kernel.
- **output**: Expected output data array for verification.

Sources: [ptx/src/test/spirv_run/mod.rs:35-63](), [ptx/src/test/spirv_run/mod.rs:129-132]()

### test_ptx_with_32! Macro

This variant extends `test_ptx!` by adding a 32-bit AMDGPU test case. It is used for instructions where 32-bit addressing or specific 32-bit behaviors must be verified.

```rust
test_ptx_with_32!(add, [1u64], [2u64]);
```

It reads PTX from a `32/` subdirectory and invokes `test_zluda32_assert` to validate execution on the ZLUDA 32-bit runtime implementation.

Sources: [ptx/src/test/spirv_run/mod.rs:65-98](), [ptx/src/test/spirv_run/mod.rs:134-134]()

### test_ptx_warp! Macro

Specialized macro for warp-level operations that execute with a thread count of 64 (representing two wavefronts on most AMD hardware).

```rust
test_ptx_warp!(tid, [0u8, 1u8, 2u8, ..., 63u8]);
```

**Key Differences:**
- Launches with `thread_count = 64` instead of `1`.
- Uses `None::<&[u8]>` for input as these tests typically rely on special registers (like `%tid`).
- Validates collective operations such as shuffles, votes, and barriers.

Sources: [ptx/src/test/spirv_run/mod.rs:105-127]()

## Test Execution Functions

### LLVM IR Verification

The `test_llvm_assert` function validates that the PTX compiler produces the exact expected LLVM IR.

```rust
fn test_llvm_assert(name: &str, ptx: &str, expected_ll: &str) -> Result<(), Box<dyn error::Error>> {
    // ... logic to compile ptx and compare trimmed strings ...
}
```

This is critical for ensuring that ZLUDA-specific intrinsics (like `__zluda_ptx_impl_sreg_tid`) are correctly emitted.

Sources: [ptx/src/test/spirv_run/mod.rs:26-30]()

### MMA Instruction Testing

Matrix-Multiply-Accumulate (MMA) instructions are tested using specific PTX files and verified against LLVM IR references. These tests are complex because they involve packing scalar values into vector registers (e.g., `bf16x2`) and verifying the layout of the output across the warp.

**MMA Test Files:**
- `mma_m16n8k16_f32_bf16_bf16_f32.ptx`: Standard BF16 MMA.
- `mma_m16n8k16_f32_bf16_bf16_f32_2x.ptx`: Verifies back-to-back MMA operations.
- `mma_m16n8k32_s32_s8_s8_s32.ptx`: Integer MMA variant.

The LLVM reference files (e.g., `mma_m16n8k16_f32_bf16_bf16_f32.ll`) verify that the compiler correctly maps these to ZLUDA implementation functions like `@__zluda_ptx_impl_mma_sync_aligned_m16n8k16_row_col_f32_bf16_bf16_f32`.

Sources: [ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32.ll:1-132](), [ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32_2x.ll:1-150]()

## Compiler Pass Testing Framework

The pass testing framework validates individual transformation passes in isolation using text-based AST comparison.

```mermaid
graph TB
    TestPass["test_pass! macro"]
    
    TestPass --> ReadInput["Read PTX input<br/>before %%% output %%%"]
    TestPass --> ReadExpected["Read expected output<br/>after %%% output %%%"]
    
    ReadInput --> ParseIn["ptx_parser::parse_module"]
    ParseIn --> ApplyPass["Apply pass under test"]
    ApplyPass --> Format["directive2_vec_to_string"]
    
    ReadExpected --> Normalize["Normalize whitespace"]
    Format --> Compare["assert_eq!"]
    Normalize --> Compare
```

**Pass Test Execution Flow**

### test_pass! Macro

The `test_pass!` macro reads a PTX file containing both input and expected output separated by a `// %%% output %%%` marker.

```rust
test_pass!(run_insert_implicit_conversions, default);
```

Sources: [ptx/src/pass/test/mod.rs:16-35](), [ptx/src/pass/test/insert_implicit_conversions/mod.rs:5-9]()

### StatementFormatter

The `StatementFormatter` is a critical utility that converts the internal AST representation (after passes have been applied) back into a string format for comparison. It implements `ast::VisitorMap` to traverse instructions.

| Component | Purpose |
|-----------|---------|
| `resolver` | Resolves `SpirvWord` identifiers back to names. |
| `dst_strings` | Collects destination operand strings (including type/space annotations). |
| `format()` | Joins destinations and arguments into a standard PTX instruction string. |

Sources: [ptx/src/pass/test/mod.rs:163-195](), [ptx/src/pass/test/mod.rs:197-224]()

### Implicit Conversion Testing

Tests for implicit conversions verify that the compiler correctly inserts ZLUDA-specific conversion instructions (e.g., `zluda.convert_implicit.bit_to_ptr`) when PTX types do not match the expected state space or register width.

Example output from `default_relaxed.ptx`:
```ptx
.generic.b64 %12 = zluda.convert_implicit.bit_to_ptr.b64.reg.b64 %4;
.reg.b64 %11 = ld.b64 %12;
```

Sources: [ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx:23-34](), [ptx/src/pass/test/insert_implicit_conversions/mod.rs:11-21]()

## Key Test Categories

| Category | Examples | Purpose |
|----------|----------|---------|
| **Arithmetic** | `add`, `mul_hi`, `mad_extended` | Validates precision and carry/overflow handling. |
| **Logic/Pred** | `setp`, `not`, `shl` | Validates predicate register logic and bitwise ops. |
| **MMA** | `mma_m16n8k16...` | Validates tensor core emulation on AMD. |
| **Vector** | `set_gt_f16x2` | Validates SIMD2/packed instruction handling. |
| **Conversions** | `cvt_pack`, `cvta` | Validates address space and type packing. |

Sources: [ptx/src/test/spirv_run/mod.rs:129-224](), [ptx/src/test/ll/set_gt_f16x2.ll:1-49]()

---

# Page: CUDA API Interception

# CUDA API Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [detours-sys/build.rs](detours-sys/build.rs)
- [geekbench.svg](geekbench.svg)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)
- [zluda_inject/Cargo.toml](zluda_inject/Cargo.toml)
- [zluda_inject/src/bin.rs](zluda_inject/src/bin.rs)
- [zluda_redirect/Cargo.toml](zluda_redirect/Cargo.toml)
- [zluda_redirect/src/lib.rs](zluda_redirect/src/lib.rs)
- [zluda_trace/Cargo.toml](zluda_trace/Cargo.toml)
- [zluda_trace/src/lib.rs](zluda_trace/src/lib.rs)
- [zluda_trace/src/log.rs](zluda_trace/src/log.rs)
- [zluda_trace/src/trace.rs](zluda_trace/src/trace.rs)
- [zluda_trace_common/src/lib.rs](zluda_trace_common/src/lib.rs)

</details>



This page provides an overview of ZLUDA's API interception system, which redirects CUDA API calls from applications to ZLUDA's implementations. The interception layer operates transparently at the library loading and function call level, requiring no modifications to target applications.

**Scope**: This page covers the high-level architecture of API interception, including library redirection mechanisms and the interaction between injection, redirection, and tracing components. For detailed information about specific subsystems:
- API tracing and logging infrastructure: see [API Tracing and Logging](#4.1)
- Library redirection implementation details: see [Library Redirection and Process Injection](#4.2)
- CUDA dark API handling: see [Dark API and Export Tables](#4.3)
- Type system and code generation: see [Type System and Code Generation](#4.4)

## System Architecture

ZLUDA's API interception operates through a layered architecture that intercepts library loading, redirects API calls, and optionally traces execution for debugging purposes.

Title: ZLUDA Interception Flow
```mermaid
graph TB
    subgraph "Application Process"
        [App] --> [AppLib]
        [AppLib] -- "LoadLibrary('nvcuda.dll')<br/>or dlopen('libcuda.so')" --> [Hooks]
    end
    
    subgraph "Interception Layer [zluda_redirect]"
        [Hooks] --> [Lookup]
        [Lookup] -- "DetourPaths / DllLookup" --> [ZLUDA]
    end
    
    subgraph "Optional Tracing [zluda_trace]"
        [Lookup] -. "Optional" .-> [Trace]
        [Trace] --> [GlobalState2]
        [GlobalState2] --> [FnCallLog]
        [Trace] -- "Wraps calls to" --> [ZLUDA]
    end
    
    subgraph "ZLUDA Implementation [zluda]"
        [ZLUDA] -- "nvcuda.dll / cublas.dll" --> [Backend]
    end
    
    [Hooks] -- "Recursive injection<br/>for child processes" --> [Redirect]
```

**Sources**: [zluda_redirect/src/lib.rs:1-112](), [zluda_inject/src/bin.rs:43-79](), [zluda_trace/src/lib.rs:1-165]()

## Interception Mechanisms

ZLUDA uses platform-specific mechanisms to intercept library loading and function calls:

| Platform | Mechanism | Implementation | Key Functions |
|----------|-----------|----------------|---------------|
| **Windows** | Microsoft Detours library | `zluda_redirect.dll` | `ZludaLoadLibraryA/W`, `ZludaLoadLibraryExA/W`, `ZludaCreateProcessA/W` |
| **Linux** | LD_PRELOAD / Linker API | `zluda` crate | `implemented!` macro for `no_mangle` exports |

In the core `zluda` crate, API functions are defined using macros like `implemented!` [zluda/src/lib.rs:33-48]() and `unimplemented!` [zluda/src/lib.rs:19-31](). These macros generate the actual FFI exports that an application links against.

**Sources**: [zluda/src/lib.rs:19-211](), [zluda_redirect/src/lib.rs:131-173](), [zluda_redirect/Cargo.toml:10-23]()

### Windows: Detours-Based Interception

On Windows, ZLUDA uses the Microsoft Detours library to hook system API functions. The core interception logic resides in `zluda_redirect.dll`, which is injected into the target process.

Title: Windows Injection Logic
```mermaid
graph LR
    subgraph "Process Creation [zluda_inject]"
        [main_impl] -- "detours_sys::<br/>DetourCreateProcessWithDllsW" --> [Child]
    end
    
    subgraph "DLL Injection [zluda_redirect]"
        [Child] --> [DllMain]
        [DllMain] --> [DetourAttach]
        [DetourAttach] -- "Redirects" --> [LoadLibraryW]
        [DetourAttach] -- "Redirects" --> [CreateProcessW]
    end
    
    [LoadLibraryW] -. "Now calls" .-> [ZludaLoadLibraryW]
    [CreateProcessW] -. "Now calls" .-> [ZludaCreateProcessW]
```

**Sources**: [zluda_redirect/src/lib.rs:707-736](), [zluda_inject/src/bin.rs:43-79]()

## Library Redirection Flow

When an application attempts to load a CUDA library, ZLUDA's interception layer redirects it to the corresponding ZLUDA implementation. This is managed by the `DetourPaths` structure [zluda_redirect/src/lib.rs:46-50]().

Title: DetourPaths Redirection
```mermaid
graph TB
    [App] -- "LoadLibraryW('nvcuda.dll')" --> [Hook]
    [Hook] -- "ZludaLoadLibraryW" --> [DetourPaths]
    [DetourPaths] -- "utf16_override()" --> [DllLookup]
    [DllLookup] -- "lookup_utf16()" --> [Check]
    
    [Check] -- "Library in LIBRARIES?" --> [Override]
    [Check] -- "No" --> [Original]
    [Override] -- "Returns ZLUDA path" --> [Original]
    [Original] -- "Call LoadLibraryExW" --> [HMODULE]
```

**Sources**: [zluda_redirect/src/lib.rs:46-112](), [zluda_windows/src/lib.rs:1-100]() (Note: `zluda_windows` referenced in [zluda_redirect/src/lib.rs:40]())

## Process Injection and Recursive Propagation

ZLUDA ensures that child processes spawned by the application also receive the interception layer. This is achieved by hooking process creation functions (like `CreateProcessW` [zluda_redirect/src/lib.rs:162-173]()) and injecting `zluda_redirect.dll` into child processes.

The `InjectionConfig` struct in `zluda_inject` manages the environment variables and DLL paths required for the initial launch [zluda_inject/src/bin.rs:82-86]().

| Component | Purpose | Location |
|-----------|---------|----------|
| `DetourCreateProcessWithDllsW` | Creates process with specified DLLs injected | [zluda_inject/src/bin.rs:56-71]() |
| `DetourUpdateProcessWithDll` | Injects a DLL into an existing process handle | [zluda_redirect/src/lib.rs:262-351]() |
| `DetourCopyPayloadToProcess` | Copies configuration data to child process memory | [zluda_inject/src/bin.rs:73]() |

**Sources**: [zluda_inject/src/bin.rs:43-185](), [zluda_redirect/src/lib.rs:262-351]()

## Key Components

### zluda_redirect Module
The core redirection logic is implemented in `zluda_redirect`. It maintains a list of `LIBRARIES` to intercept [zluda_redirect/src/lib.rs:40]() and uses `DllLookup` to match library names against this list [zluda_redirect/src/lib.rs:53]().

### zluda_trace Module
The `zluda_trace` module provides a wrapping layer for the CUDA Driver API. It uses a `GlobalState2` singleton to manage logging state [zluda_trace/src/lib.rs:117-126](). It also includes a `StateTracker` for recording loaded modules and kernels [zluda_trace/src/trace.rs:21-36]().

### Type Normalization
ZLUDA uses the `FromCuda` trait to convert raw FFI types into internal ZLUDA types during interception [zluda_common/src/lib.rs:94-97](). The `implemented!` macro in the main `zluda` crate uses this trait to normalize arguments before passing them to the implementation layer [zluda/src/lib.rs:43]().

**Sources**: [zluda/src/lib.rs:33-48](), [zluda_common/src/lib.rs:94-193](), [zluda_trace/src/lib.rs:143-165]()

## Integration with ZLUDA Runtime

The interception layer eventually calls into the core ZLUDA implementation. For example, `cuLaunchKernel` is explicitly redirected to the implementation in the `function` module [zluda/src/lib.rs:210]().

For details on how these intercepted calls are processed by the core runtime, see [Core Runtime Implementation](#5).

---

# Page: API Tracing and Logging

# API Tracing and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [format/src/format_generated.rs](format/src/format_generated.rs)
- [format/src/lib.rs](format/src/lib.rs)
- [ptx/src/pass/test/normalize_basic_blocks/trap.ptx](ptx/src/pass/test/normalize_basic_blocks/trap.ptx)
- [ptx/src/test/ll/trap.ll](ptx/src/test/ll/trap.ll)
- [zluda_trace/Cargo.toml](zluda_trace/Cargo.toml)
- [zluda_trace/src/lib.rs](zluda_trace/src/lib.rs)
- [zluda_trace/src/log.rs](zluda_trace/src/log.rs)
- [zluda_trace/src/os_unix.rs](zluda_trace/src/os_unix.rs)
- [zluda_trace/src/os_win.rs](zluda_trace/src/os_win.rs)
- [zluda_trace/src/trace.rs](zluda_trace/src/trace.rs)
- [zluda_trace_blas/src/lib.rs](zluda_trace_blas/src/lib.rs)
- [zluda_trace_blaslt/src/lib.rs](zluda_trace_blaslt/src/lib.rs)
- [zluda_trace_common/Cargo.toml](zluda_trace_common/Cargo.toml)
- [zluda_trace_common/src/lib.rs](zluda_trace_common/src/lib.rs)

</details>



This document describes the ZLUDA trace system (`zluda_trace` crate), which intercepts and logs all CUDA API calls with their arguments, results, and hierarchical call structure. This system is primarily used for debugging, understanding application behavior, and dumping GPU modules.

For information about library redirection and process injection that enables this tracing, see [Library Redirection and Process Injection](#4.2). For details on the Dark API functions being traced, see [Dark API and Export Tables](#4.3).

## Overview

The `zluda_trace` library acts as a transparent wrapper around the actual CUDA driver implementation. When loaded, it:

1.  Dynamically loads the real CUDA library (either ZLUDA or NVIDIA's driver) [zluda_trace/src/lib.rs:57-64]()
2.  Intercepts all CUDA API calls before forwarding them [zluda_trace/src/lib.rs:100-128]()
3.  Logs function names, arguments, return values, and errors hierarchically [zluda_trace/src/log.rs:72-80]()
4.  Tracks CUDA state changes (module loading, device attributes) [zluda_trace/src/trace.rs:17-26]()
5.  Optionally dumps GPU modules (PTX, ELF, fatbins) to disk [zluda_trace/src/trace.rs:118-129]()

Sources: [zluda_trace/src/lib.rs:1-128](), [zluda_trace/src/trace.rs:17-129](), [zluda_trace/src/log.rs:1-100]()

## Core Architecture

### GlobalState2 and Logging Infrastructure

The tracing system uses a global singleton `GLOBAL_STATE2` to maintain state across intercepted calls.

**Global Architecture Diagram**
```mermaid
graph TB
    subgraph "Static Global State"
        GLOBAL_STATE2["GLOBAL_STATE2<br/>ReentrantMutex&lt;RefCell&lt;GlobalState2&gt;&gt;"]
        DARK_API_STATE["DARK_API_STATE<br/>Mutex&lt;DarkApiState2&gt;"]
    end
    
    subgraph "GlobalState2 Structure"
        LogWriter["log_writer: Writer<br/>Output management"]
        LogStack["log_stack: RefCell&lt;FnCallLogStack&gt;<br/>Hierarchical call tracking"]
        DelayedState["delayed_state: LateInit&lt;GlobalDelayedState&gt;<br/>Lazy-initialized CUDA library"]
    end
    
    subgraph "GlobalDelayedState"
        LibCuda["libcuda: CudaDynamicFns<br/>Dynamic function table"]
        CudaState["cuda_state: StateTracker<br/>Module tracking"]
    end
    
    subgraph "FnCallLogStack"
        Depth["depth: usize<br/>Current nesting level"]
        LogRoot["log_root: FnCallLog<br/>Root call entry"]
    end
    
    GLOBAL_STATE2 --> LogWriter
    GLOBAL_STATE2 --> LogStack
    GLOBAL_STATE2 --> DelayedState
    DelayedState --> LibCuda
    DelayedState --> CudaState
    LogStack --> Depth
    LogStack --> LogRoot
```

**Global State Components**

The tracing system centers on `GlobalState2`, which contains:

*   **`log_writer`**: Manages output to file and stderr/debug console [zluda_trace/src/log.rs:18-28]()
*   **`log_stack`**: Maintains hierarchical call structure with depth tracking [zluda_trace/src/lib.rs:17-22]()
*   **`delayed_state`**: Lazily initialized when the first CUDA function is called, containing the `CudaDynamicFns` and `StateTracker` [zluda_trace/src/lib.rs:885-895]()

Sources: [zluda_trace/src/lib.rs:876-895](), [zluda_trace/src/log.rs:18-28]()

### FnCallLog Hierarchy

Each CUDA function call creates a `FnCallLog` that can contain nested calls and errors.

**Code Entity Space: Log Data Structures**
```mermaid
graph TB
    subgraph "FnCallLog Structure"
        Name["name: CudaFunctionName<br/>Function identifier"]
        Args["args: Option&lt;Vec&lt;u8&gt;&gt;<br/>Formatted arguments"]
        Output["output: Option&lt;Vec&lt;u8&gt;&gt;<br/>Formatted return value"]
        Subcalls["subcalls: Vec&lt;LogEntry&gt;<br/>Nested calls and errors"]
    end
    
    subgraph "LogEntry Enum"
        FnCallEntry["FnCall(FnCallLog)<br/>Nested function call"]
        ErrorEntry["Error(ErrorEntry)<br/>Error or warning"]
    end
    
    subgraph "CudaFunctionName Enum"
        Normal["Normal(&'static str)<br/>Standard CUDA function"]
        Dark["Dark { guid, index }<br/>Dark API function"]
    end

    FnCallLog --> LogEntry
    LogEntry --> ErrorEntry
    FnCallLog --> CudaFunctionName
```

Each `FnCallLog` tracks:
*   Function name (normal or dark API) [zluda_trace/src/log.rs:235-245]()
*   Formatted arguments (generated via `CudaDisplay` trait) [format/src/lib.rs:9-16]()
*   Formatted output/return value [zluda_trace/src/log.rs:94-98]()
*   Subcalls array containing nested function calls and errors [zluda_trace/src/log.rs:254-262]()

Sources: [zluda_trace/src/log.rs:235-262](), [format/src/lib.rs:9-16]()

## Function Interception Flow

### The under_lock Mechanism

The `under_lock` method handles reentrancy and thread-safety during interception.

**Interception Sequence**
```mermaid
sequenceDiagram
    participant App as Application
    participant Wrapper as Traced Function
    participant UnderLock as GlobalState2::under_lock
    participant State as GlobalState2
    participant RealFn as Real CUDA Function
    
    App->>Wrapper: cuMemAlloc_v2(args)
    Wrapper->>UnderLock: Call with formatters
    
    Note over UnderLock,State: Phase 1: Pre-Call
    UnderLock->>State: Lock GLOBAL_STATE2
    UnderLock->>State: Enter call in log_stack
    UnderLock->>State: Format arguments
    
    Note over UnderLock,RealFn: Phase 2: Call
    UnderLock->>RealFn: Execute actual function
    RealFn-->>UnderLock: Return result
    
    Note over UnderLock,State: Phase 3: Post-Call
    UnderLock->>State: Re-acquire lock
    UnderLock->>State: Format output
    UnderLock->>State: Exit call in log_stack
    
    UnderLock-->>Wrapper: Return result
    Wrapper-->>App: Return result
```

**Three-Phase Design**

1.  **Pre-call Phase**: Acquires lock, enters logging stack, formats arguments using the `CudaDisplay` trait [zluda_trace/src/lib.rs:908-920]().
2.  **Call Phase**: Drops all `RefMut` references to enable reentrancy, then calls the actual CUDA function pointer [zluda_trace/src/lib.rs:922-929]().
3.  **Post-call Phase**: Re-acquires lock, formats output, runs optional post-call hooks for state tracking, and exits the logging stack [zluda_trace/src/lib.rs:931-943]().

Sources: [zluda_trace/src/lib.rs:897-970](), [format/src/lib.rs:9-16]()

### Function Interception Macros

ZLUDA uses several macros to generate wrapper functions:

| Macro | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `extern_redirect!` | Standard API redirection | Calls `under_lock` with default formatters [zluda_trace/src/lib.rs:770-804]() |
| `dark_api_fn_redirect_log!` | Intercepts undocumented CUDA functions | Maps dark API index to GUID [zluda_trace/src/lib.rs:170-223]() |
| `override_fn_core!` | Overrides function with custom implementation | Uses `under_lock` with custom impl logic [zluda_trace/src/lib.rs:99-129]() |

Sources: [zluda_trace/src/lib.rs:99-129](), [zluda_trace/src/lib.rs:170-223](), [zluda_trace/src/lib.rs:770-804]()

### Dynamic Function Loading

`CudaDynamicFns` loads function pointers on-demand from the real CUDA driver.

**Function Resolution Flow**
```mermaid
graph TB
    subgraph "DynamicFn&lt;T&gt; Cache"
        Pointer["pointer: usize<br/>0 = uninitialized<br/>1 = not found<br/>other = cached address"]
    end
    
    subgraph "CudaFnTable"
        FnPtr["cuMemAlloc: DynamicFn&lt;extern fn(...)&gt;"]
    end

    subgraph "Resolution Logic"
        Check{pointer value?}
        LoadSym["os::get_proc_address"]
        Return["Return cached fn"]
    end
    
    FnPtr --> Check
    Check -->|0| LoadSym
    Check -->|1| ReturnNone[Return None]
    Check -->|other| Return
    LoadSym --> CacheFn[Cache result]
```

`DynamicFn<T>` uses a `usize` to store state: `0` means uninitialized, `1` means the symbol was not found in the library, and any other value is the actual function address [zluda_trace/src/lib.rs:18-49]().

Sources: [zluda_trace/src/lib.rs:18-49](), [zluda_trace/src/lib.rs:69-97]()

## State Tracking and Module Dumping

### StateTracker Architecture

The `StateTracker` is responsible for monitoring module loading and dumping binary artifacts.

**Module Recording Flow**
```mermaid
graph TB
    subgraph "StateTracker Entities"
        Writer["writer: DumpWriter"]
        SavedModules["saved_modules: FxHashSet&lt;CUmodule&gt;"]
    end
    
    subgraph "Processing Steps"
        RecordLib["record_new_library"]
        CodeRef["CodeLibraryRef::try_load"]
        IterMods["iterate_modules"]
        SaveMod["DumpWriter::save_module"]
    end
    
    RecordLib --> CodeRef
    CodeRef --> IterMods
    IterMods --> SaveMod
```

**Module Dumping Process**

1.  **Intercept Load**: When `cuModuleLoadData` or equivalent is called, the post-call hook triggers `record_new_library` [zluda_trace/src/trace.rs:70-75]().
2.  **Parse Container**: It uses `CodeLibraryRef` to parse fatbins, ELF files, or PTX text [zluda_trace/src/trace.rs:78-83]().
3.  **Iterate Submodules**: It iterates through all modules contained in the binary (e.g., multiple architectures in a fatbin) [zluda_trace/src/trace.rs:84-115]().
4.  **Save to Disk**: `DumpWriter` writes the extracted binary to the configured dump directory with sequential naming [zluda_trace/src/trace.rs:118-129]().

Sources: [zluda_trace/src/trace.rs:17-165](), [zluda_trace/src/trace.rs:70-115]()

## Log Output Management

### Writer and Output Pipeline

The `Writer` manages two separate output streams to handle platform-specific logging constraints.

**Output Logic**
```mermaid
graph TB
    subgraph "Writer Structure"
        FallibleEmitter["fallible_emitter: Option&lt;File&gt;"]
        InfallibleEmitter["infallible_emitter: Stderr/DebugConsole"]
    end
    
    subgraph "WriteBuffer"
        PrefixedBuf["prefixed_buffer: Vec&lt;u8&gt;<br/>[ZLUDA_TRACE] prefix"]
        UnprefixedBuf["unprefixed_buffer: Vec&lt;u8&gt;<br/>No prefix"]
    end

    Accumulate["Accumulate logs"] --> Finish["Append null terminator"]
    Finish --> SendFallible["Write to log.txt"]
    Finish --> SendInfallible["Write to stderr/Debugger"]
```

*   **Prefixed Buffer**: Used for emitters that require a prefix on every line (like `OutputDebugStringA` on Windows) [zluda_trace/src/log.rs:161-170]().
*   **Unprefixed Buffer**: Used for file logging where prefixes are redundant [zluda_trace/src/log.rs:141-150]().
*   **Null Termination**: The `finish()` method appends `\0` for Windows debug APIs [zluda_trace/src/log.rs:178-182]().

Sources: [zluda_trace/src/log.rs:18-114](), [zluda_trace/src/log.rs:121-217]()

### Platform-Specific Emitters

*   **Windows**: Uses `OutputDebugStringA` if no stderr is attached, otherwise uses `stderr` [zluda_trace/src/os_win.rs:65-76]().
*   **Unix**: Uses `eprintln!` to write to `stderr` [zluda_trace/src/os_unix.rs:21-33]().

Sources: [zluda_trace/src/os_win.rs:65-76](), [zluda_trace/src/os_unix.rs:21-33]()

## Error Handling

### ErrorEntry Categories

The `ErrorEntry` enum categorizes various failures during tracing and state tracking [zluda_trace/src/log.rs:264-430]().

| Category | Examples | Purpose |
| :--- | :--- | :--- |
| **I/O Errors** | `IoError`, `MalformedModulePath` | File system or path parsing failures [zluda_trace/src/log.rs:265-271]() |
| **Module Errors** | `UnsupportedModule`, `ModuleParsingError` | Failure to parse or extract GPU code [zluda_trace/src/log.rs:280-305]() |
| **Validation** | `UnexpectedArgument`, `UnexpectedBinaryField` | Inconsistencies in intercepted API parameters [zluda_trace/src/log.rs:320-335]() |
| **Info** | `SavedModule`, `CreatedDumpDirectory` | Non-error status updates for the user [zluda_trace/src/log.rs:350-365]() |

Sources: [zluda_trace/src/log.rs:264-430]()

### Panic Safety

The system uses `OuterCallGuard` to ensure that if ZLUDA or the application panics during a traced call, the log buffer is still flushed to disk/stderr [zluda_trace/src/lib.rs:971-1006]().

Sources: [zluda_trace/src/lib.rs:971-1006]()

---

# Page: Library Redirection and Process Injection

# Library Redirection and Process Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [detours-sys/Cargo.toml](detours-sys/Cargo.toml)
- [detours-sys/LICENSE-APACHE](detours-sys/LICENSE-APACHE)
- [detours-sys/LICENSE-MIT](detours-sys/LICENSE-MIT)
- [detours-sys/README.md](detours-sys/README.md)
- [detours-sys/build.rs](detours-sys/build.rs)
- [detours-sys/build/wrapper.h](detours-sys/build/wrapper.h)
- [detours-sys/src/bundled_bindings.rs](detours-sys/src/bundled_bindings.rs)
- [detours-sys/src/lib.rs](detours-sys/src/lib.rs)
- [geekbench.svg](geekbench.svg)
- [zluda_inject/Cargo.toml](zluda_inject/Cargo.toml)
- [zluda_inject/build.rs](zluda_inject/build.rs)
- [zluda_inject/src/bin.rs](zluda_inject/src/bin.rs)
- [zluda_inject/src/main.rs](zluda_inject/src/main.rs)
- [zluda_inject/src/win.rs](zluda_inject/src/win.rs)
- [zluda_inject/tests/helpers/direct_cuinit.rs](zluda_inject/tests/helpers/direct_cuinit.rs)
- [zluda_inject/tests/helpers/do_cuinit.rs](zluda_inject/tests/helpers/do_cuinit.rs)
- [zluda_inject/tests/helpers/do_cuinit_early.rs](zluda_inject/tests/helpers/do_cuinit_early.rs)
- [zluda_inject/tests/helpers/do_cuinit_late.rs](zluda_inject/tests/helpers/do_cuinit_late.rs)
- [zluda_inject/tests/helpers/do_cuinit_late_clr.cs](zluda_inject/tests/helpers/do_cuinit_late_clr.cs)
- [zluda_inject/tests/helpers/do_cuinit_late_clr.exe](zluda_inject/tests/helpers/do_cuinit_late_clr.exe)
- [zluda_inject/tests/helpers/indirect_cuinit.rs](zluda_inject/tests/helpers/indirect_cuinit.rs)
- [zluda_inject/tests/helpers/subprocess.rs](zluda_inject/tests/helpers/subprocess.rs)
- [zluda_inject/tests/inject.rs](zluda_inject/tests/inject.rs)
- [zluda_ld/src/lib.rs](zluda_ld/src/lib.rs)
- [zluda_redirect/Cargo.toml](zluda_redirect/Cargo.toml)
- [zluda_redirect/src/lib.rs](zluda_redirect/src/lib.rs)

</details>



## Purpose and Scope

This document explains how ZLUDA intercepts and redirects calls to NVIDIA's CUDA libraries using platform-specific mechanisms. On Linux, ZLUDA uses the GNU linker audit API (`LD_AUDIT`) to intercept dynamic library loading via `zluda_ld`. On Windows, ZLUDA uses Microsoft's Detours library for DLL injection and API hooking through `zluda_redirect` and `zluda_inject`. These systems allow ZLUDA to substitute its own implementation of CUDA APIs while maintaining compatibility with applications expecting NVIDIA's libraries.

Sources: [zluda_redirect/src/lib.rs:1-21](), [zluda_inject/src/bin.rs:1-50](), [zluda_ld/src/lib.rs:1-43]()

## Overview

ZLUDA implements platform-specific library redirection to intercept CUDA library loading requests transparently:

- **Linux**: Uses GNU linker audit API (`LD_AUDIT`) through `zluda_ld.so` to intercept `dlopen()` and path resolution calls.
- **Windows**: Uses Microsoft Detours to hook `LoadLibrary*()` and `CreateProcess*()` APIs through `zluda_redirect.dll` and the `zluda_with.exe` (from `zluda_inject`) launcher.

### Platform Architecture Comparison

| Aspect | Linux (zluda_ld) | Windows (zluda_redirect) |
|--------|------------------|--------------------------|
| Mechanism | GNU linker audit API | Microsoft Detours library |
| Entry Point | `LD_AUDIT` environment variable | DLL injection via `DetourCreateProcessWithDllsW` |
| Hook Functions | `la_objsearch`, `la_objopen` | `LoadLibrary*`, `CreateProcess*`, `LdrLoadDll` |
| Thread Safety | Single-threaded audit callbacks | Thread suspension during hook installation |
| Child Processes | Automatic propagation via environment | Explicit injection via `DetourUpdateProcessWithDll` |
| State Storage | Cookie mechanism | Payload GUIDs |

### High-Level Architecture

```mermaid
flowchart TB
    subgraph Linux["Linux Platform (zluda_ld)"]
        LinkerAudit["LD_AUDIT=zluda_ld.so"]
        LaObjsearch["la_objsearch callback"]
        LaObjopen["la_objopen callback"]
    end
    
    subgraph Windows["Windows Platform (zluda_redirect & zluda_inject)"]
        ZludaWith["zluda_with.exe (zluda_inject)"]
        ZludaRedirect["zluda_redirect.dll"]
        DetourHooks["Detours API Hooks"]
    end
    
    subgraph Application["CUDA Application"]
        AppLoad["Library Load Request"]
        AppProcess["Process Creation"]
    end
    
    subgraph ZludaLibs["ZLUDA Libraries"]
        LibCuda["nvcuda.so / nvcuda.dll"]
        LibBlas["libcublas.so / cublas.dll"]
        LibDnn["libcudnn.so / cudnn.dll"]
        LibML["libnvidia-ml.so / nvml.dll"]
    end
    
    LinkerAudit --> LaObjsearch
    LaObjsearch --> LibCuda
    LaObjsearch --> LibBlas
    LaObjopen --> LibCuda
    
    ZludaWith --> ZludaRedirect
    ZludaRedirect --> DetourHooks
    DetourHooks --> LibCuda
    DetourHooks --> LibML
    
    AppLoad --> LinkerAudit
    AppLoad --> DetourHooks
    AppProcess --> DetourHooks
```

Sources: [zluda_redirect/src/lib.rs:50-57](), [zluda_ld/src/lib.rs:102-151](), [zluda_inject/src/bin.rs:43-79]()

## Linux Implementation (GNU Linker Audit API)

On Linux, ZLUDA uses the GNU linker audit API to intercept dynamic library loading. The system is activated by setting the `LD_AUDIT` environment variable to point to `zluda_ld.so`.

### Files Eligible for Redirection

The `FILES_FOR_REDIRECT` array defines the library names that ZLUDA intercepts. When the linker attempts to load any of these libraries, `zluda_ld` redirects to ZLUDA's implementations.

| Library Pattern | Versions | Purpose |
|-----------------|----------|---------|
| `libcuda.so*` | 1, unversioned | CUDA Driver API |
| `libcublas.so*` | 11, 12, 13 | CUDA Linear Algebra |
| `libcudnn.so*` | 8, 9 | Deep Neural Networks |
| `libcufft.so*` | 10, 11, 12 | Fast Fourier Transform |
| `libnvidia-ml.so*` | 1 | Management Library |

Sources: [zluda_ld/src/lib.rs:22-46]()

### Global State and Cookie Mechanism

The `GlobalState` struct maintains state for the redirection system to prevent infinite recursion (e.g., when a ZLUDA library needs to load another library).

```mermaid
classDiagram
    class GlobalState {
        +Option replacement_paths
        +Mutex cookies
    }
    class link_map {
        +usize l_addr
        +*const c_char l_name
        +*mut link_map l_next
    }
    GlobalState -- link_map : tracks
```

- **`replacement_paths`**: Full paths to the ZLUDA replacement libraries [zluda_ld/src/lib.rs:51]().
- **`cookies`**: A list of cookies saved for each redirected file to avoid self-redirecting [zluda_ld/src/lib.rs:54]().
- **`la_objsearch`**: Intercepts the search for a shared object and returns the replacement path if the requester is not already a ZLUDA library [zluda_ld/src/lib.rs:113-122]().
- **`la_objopen`**: Called when a new object is loaded; ZLUDA uses `save_cookie` to record the library's cookie [zluda_ld/src/lib.rs:160-163]().

Sources: [zluda_ld/src/lib.rs:49-73](), [zluda_ld/src/lib.rs:113-155](), [zluda_ld/src/lib.rs:160-186]()

## Windows Implementation (Microsoft Detours)

On Windows, ZLUDA uses the Microsoft Detours library to intercept API calls. This involves two main components: `zluda_inject` (the launcher) and `zluda_redirect` (the hook provider).

### zluda_inject (zluda_with.exe)

The `zluda_inject` crate produces the `zluda` (renamed to `zluda_with.exe` in tests) binary. It is responsible for launching a process with the necessary DLLs injected.

- **`main_impl`**: The entry point that parses arguments and uses `detours_sys::DetourCreateProcessWithDllsW` to launch the target application in a suspended state with `zluda_redirect.dll` and other ZLUDA libraries injected [zluda_inject/src/bin.rs:43-71]().
- **`InjectionConfig`**: Manages the configuration of which DLLs to inject and what environment variables to set (e.g., `ZLUDA_LOG_DIR`) [zluda_inject/src/bin.rs:82-86]().
- **`copy_payloads_to_process`**: Uses `DetourCopyPayloadToProcess` to send library path information to the child process using specific GUIDs [zluda_inject/src/bin.rs:239-254]().

Sources: [zluda_inject/src/bin.rs:43-79](), [zluda_inject/src/bin.rs:88-118](), [zluda_inject/src/bin.rs:239-254]()

### zluda_redirect (zluda_redirect.dll)

This DLL is injected into the target process and performs the actual API hooking.

- **Hooking Logic**: In `DllMain`, ZLUDA begins a Detours transaction and attaches hooks to critical Windows APIs [zluda_redirect/src/lib.rs:642-665]().
- **Intercepted APIs**:
    - **Library Loading**: `LoadLibraryA`, `LoadLibraryW`, `LoadLibraryExA`, `LoadLibraryExW`, and the low-level `LdrLoadDll` [zluda_redirect/src/lib.rs:131-147](), [zluda_redirect/src/lib.rs:124-129]().
    - **Process Creation**: `CreateProcessA`, `CreateProcessW`, and variants like `CreateProcessAsUserW` to ensure recursive injection into child processes [zluda_redirect/src/lib.rs:149-218]().

```mermaid
flowchart LR
    subgraph "zluda_redirect Code Entities"
        LDR_LOAD_DLL["static mut LDR_LOAD_DLL"]
        CREATE_PROCESS_W["static mut CREATE_PROCESS_W"]
        DetourPaths["struct DetourPaths"]
        ZludaLdrLoadDll["fn ZludaLdrLoadDll"]
        ZludaCreateProcessW["fn ZludaCreateProcessW"]
    end

    AppCall["App calls CreateProcessW"] --> ZludaCreateProcessW
    ZludaCreateProcessW -->|Injects ZLUDA| Child["Child Process"]
    AppLoad["App calls LdrLoadDll"] --> ZludaLdrLoadDll
    ZludaLdrLoadDll -->|Consults| DetourPaths
    DetourPaths -->|Redirects to| ZludaLib["ZLUDA DLL Path"]
```

Sources: [zluda_redirect/src/lib.rs:124-218](), [zluda_redirect/src/lib.rs:529-576](), [zluda_redirect/src/lib.rs:578-638]()

### Recursive Injection

To handle child processes, `zluda_redirect` hooks the `CreateProcess*` family of functions.

1. **`continue_create_process_hook`**: The shared implementation for all `CreateProcess` hooks.
2. It ensures the process is created with `CREATE_SUSPENDED` [zluda_redirect/src/lib.rs:247]().
3. It uses `DetourUpdateProcessWithDll` to inject `zluda_redirect.dll` into the new child [zluda_redirect/src/lib.rs:271]().
4. It copies the current ZLUDA library paths to the child using `DetourCopyPayloadToProcess` [zluda_redirect/src/lib.rs:280-293]().
5. Finally, it resumes the child process [zluda_redirect/src/lib.rs:352]().

Sources: [zluda_redirect/src/lib.rs:220-360]()

### DetourDetachGuard and Thread Safety

Installing hooks requires suspending other threads to prevent race conditions during function preamble modification.

- **`DetourDetachGuard`**: An RAII guard that handles the transaction lifecycle [zluda_redirect/src/lib.rs:367-375]().
- **`suspend_all_threads_except_current`**: Uses `CreateToolhelp32Snapshot` and `Thread32First/Next` to find and suspend all other threads in the process before committing the Detours transaction [zluda_redirect/src/lib.rs:454-502]().

Sources: [zluda_redirect/src/lib.rs:367-452](), [zluda_redirect/src/lib.rs:454-502]()

## Testing Infrastructure

ZLUDA includes a set of "helper" binaries to verify injection and redirection.

- **`direct_cuinit.rs`**: A simple binary that links against `nvcuda` and calls `cuInit` [zluda_inject/tests/helpers/direct_cuinit.rs:1-10]().
- **`subprocess.rs`**: Tests if injection correctly propagates from a parent to a child process [zluda_inject/tests/helpers/subprocess.rs]().
- **`inject.rs`**: Integration tests that run these helpers through `zluda_with.exe` and check for the `ZLUDA_TRACE` string in stderr to confirm the `zluda_trace` DLL was correctly loaded [zluda_inject/tests/inject.rs:34-51]().

Sources: [zluda_inject/tests/inject.rs:1-51](), [zluda_inject/tests/helpers/direct_cuinit.rs:1-11](), [zluda_inject/build.rs:28-56]()

---

# Page: Dark API and Export Tables

# Dark API and Export Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda_types/src/dark_api.rs](cuda_types/src/dark_api.rs)
- [dark_api/Cargo.toml](dark_api/Cargo.toml)
- [dark_api/src/fatbin.rs](dark_api/src/fatbin.rs)
- [dark_api/src/lib.rs](dark_api/src/lib.rs)
- [zluda/src/impl/driver.rs](zluda/src/impl/driver.rs)
- [zluda/src/impl/library.rs](zluda/src/impl/library.rs)

</details>



This document covers ZLUDA's implementation for accessing NVIDIA's internal CUDA APIs and parsing CUDA binary formats. The dark API system provides access to undocumented CUDA driver functionality through UUID-identified function tables, while the fatbin parsing system handles NVIDIA's binary format for compiled kernels and modules.

For information about standard CUDA API interception, see [4.1 API Tracing and Logging](). For details about PTX compilation and execution, see [3. PTX Translation System]().

## Overview

NVIDIA's CUDA driver exposes both public APIs and internal "dark APIs" that are used by CUDA libraries and runtime components. These dark APIs provide access to low-level functionality not available through standard CUDA APIs, including:

- Internal module loading from binary formats
- Context local storage management  
- Device attribute extensions
- Heap allocation interfaces
- Integrity checking mechanisms

ZLUDA implements these dark APIs to maintain compatibility with CUDA applications that rely on internal driver functionality.

Title: Dark API Interaction Flow
```mermaid
graph TB
    subgraph "CUDA Applications"
        CudaApp["CUDA Application"]
        CudaRuntime["CUDA Runtime"]
        CudaLibs["CUDA Libraries<br/>(cuBLAS, cuDNN, etc.)"]
    end
    
    subgraph "ZLUDA Dark API System"
        DarkApiTables["CudaDarkApiGlobalTable<br/>UUID-indexed function tables"]
        FatbinParser["Fatbin Parser<br/>Binary format handling"]
        IntegrityCheck["Integrity Check<br/>Driver validation"]
    end
    
    subgraph "Function Table Categories"
        CudartInterface["CUDART_INTERFACE<br/>Module loading from fatbins"]
        ContextStorage["CONTEXT_LOCAL_STORAGE<br/>Per-context data management"]
        DeviceExtended["DEVICE_EXTENDED_RT<br/>Extended device attributes"]
        HeapAccess["HEAP_ACCESS<br/>Internal memory management"]
    end
    
    CudaApp --> DarkApiTables
    CudaRuntime --> DarkApiTables  
    CudaLibs --> DarkApiTables
    
    DarkApiTables --> CudartInterface
    DarkApiTables --> ContextStorage
    DarkApiTables --> DeviceExtended
    DarkApiTables --> HeapAccess
    
    CudartInterface --> FatbinParser
    FatbinParser --> IntegrityCheck
```

Sources: [dark_api/src/lib.rs:90-333](), [dark_api/src/fatbin.rs:1-260]()

## Function Table Structure and Management

The dark API system organizes internal CUDA functions into tables identified by UUIDs. Each table contains function pointers at specific indices, allowing applications to access internal driver functionality.

### Table Definition and Registration

Title: Dark API Table Code Entities
```mermaid
graph LR
    subgraph "Table Definition Process"
        MacroDefinition["dark_api! macro<br/>dark_api/src/lib.rs"]
        GlobalTable["CudaDarkApiGlobalTable<br/>Static function table registry"]
        TableLookup["get() method<br/>UUID-based table lookup"]
        DarkApiTable["DarkApiTable<br/>Runtime function access"]
    end
    
    subgraph "Function Categories"
        ModuleLoading["get_module_from_cubin<br/>Index [1], [6], [8]"]
        ContextOps["context_local_storage_*<br/>Index [0], [1], [2]"]
        DeviceQuery["device_get_attribute_ext<br/>Index [5]"]
        IntegrityOps["integrity_check<br/>Index [1]"]
    end
    
    MacroDefinition --> GlobalTable
    GlobalTable --> TableLookup
    TableLookup --> DarkApiTable
    
    DarkApiTable --> ModuleLoading
    DarkApiTable --> ContextOps
    DarkApiTable --> DeviceQuery
    DarkApiTable --> IntegrityOps
```

Sources: [dark_api/src/lib.rs:90-151](), [dark_api/src/lib.rs:200-221]()

The `CudaDarkApiGlobalTable` structure maintains arrays of function pointers for each API category:

- **CUDART_INTERFACE** - Module loading and context creation functions [dark_api/src/lib.rs:225-250]()
- **CONTEXT_LOCAL_STORAGE_INTERFACE_V0301** - Per-context data storage [dark_api/src/lib.rs:259-280]()
- **DEVICE_EXTENDED_RT** - Extended device attribute queries [dark_api/src/lib.rs:301-314]()
- **HEAP_ACCESS** - Internal memory allocation interfaces [dark_api/src/lib.rs:289-299]()
- **INTEGRITY_CHECK** - Driver validation and security checks [dark_api/src/lib.rs:326-333]()

### Function Table Access Pattern

Function tables are accessed through a two-step process: UUID lookup followed by index-based function retrieval. The `DarkApiTable` struct provides safe access to function pointers with validation.

Title: Dark API Table Access Sequence
```mermaid
sequenceDiagram
    participant App as "CUDA Application"
    participant GlobalTable as "CudaDarkApiGlobalTable"
    participant DarkTable as "DarkApiTable"
    participant ValidFns as "BitVec validation"
    
    App->>GlobalTable: get(uuid)
    GlobalTable->>GlobalTable: match UUID to table
    GlobalTable->>DarkTable: create with function array
    DarkTable->>ValidFns: check function validity
    ValidFns-->>DarkTable: validation result
    DarkTable-->>App: function pointer or None
    App->>App: call function if valid
```

Sources: [dark_api/src/lib.rs:127-144](), [dark_api/src/lib.rs:210-216]()

## Fatbin Binary Format Parsing

The fatbin system handles NVIDIA's proprietary binary format used to store compiled CUDA kernels, PTX code, and metadata. ZLUDA parses these binaries to extract executable code for translation to AMD GPU formats.

### Fatbin Structure Hierarchy

Title: Fatbin Data Structures
```mermaid
graph TD
    subgraph "Fatbin Format Structure"
        FatbincWrapper["FatbincWrapper<br/>cuda_types/src/dark_api.rs"]
        FatbinHeader["FatbinHeader<br/>cuda_types/src/dark_api.rs"]
        FatbinFileHeader["FatbinFileHeader<br/>cuda_types/src/dark_api.rs"]
        PayloadData["Payload Data<br/>Binary content"]
    end
    
    subgraph "Version Support"
        V1["VERSION_V1<br/>Single fatbin header"]
        V2["VERSION_V2<br/>Array of fatbin pointers"]
    end
    
    subgraph "Compression Support"
        LZ4["decompress_lz4()<br/>dark_api/src/fatbin.rs"]
        ZSTD["decompress_zstd()<br/>dark_api/src/fatbin.rs"]
        Uncompressed["Raw Payload<br/>No decompression"]
    end
    
    FatbincWrapper --> V1
    FatbincWrapper --> V2
    V1 --> FatbinHeader
    V2 --> FatbinHeader
    FatbinHeader --> FatbinFileHeader
    FatbinFileHeader --> PayloadData
    
    PayloadData --> LZ4
    PayloadData --> ZSTD
    PayloadData --> Uncompressed
```

Sources: [dark_api/src/fatbin.rs:66-98](), [dark_api/src/fatbin.rs:222-259](), [cuda_types/src/dark_api.rs:32-64]()

### Parsing and Iteration Process

The fatbin parser provides iterator-based access to binary contents, supporting both version 1 and version 2 formats:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Fatbin` | Top-level parser | `new()`, `get_submodules()` [dark_api/src/fatbin.rs:80-107]() |
| `FatbinIter` | Version-aware iteration | `next()` for submodules [dark_api/src/fatbin.rs:132-143]() |
| `FatbinSubmodule` | Individual module access | `get_files()` [dark_api/src/fatbin.rs:117-125]() |
| `FatbinFileIterator` | File-level iteration | `next()` for files [dark_api/src/fatbin.rs:271-286]() |
| `FatbinFile` | Binary content access | `get_or_decompress_content()` [dark_api/src/fatbin.rs:199-215]() |

Sources: [dark_api/src/fatbin.rs:100-220]()

## Integrity Checking System

NVIDIA's driver includes integrity checking mechanisms to validate driver authenticity and prevent tampering. ZLUDA implements these checks to maintain compatibility with applications that rely on driver validation.

### Integrity Check Algorithm

Title: Integrity Hash Computation
```mermaid
graph TB
    subgraph "Integrity Check Pipeline"
        Input["Input Parameters<br/>version, timestamp, driver_version"]
        Pass1["Pass 1<br/>Static computation"]
        Pass2["Pass 2<br/>Hash with XOR mask 0x36"]
        Pass3["Pass 3<br/>Driver metadata mixing"]
        Pass4["Pass 4<br/>Device information hashing"]
        Pass5_1["Pass 5<br/>First hash finalization"]
        ZeroResult["Zero intermediate results"]
        Pass6["Pass 6<br/>Hash with XOR mask 0x5c"]
        Pass7["Pass 7<br/>Final mixing"]
        Pass5_2["Pass 5<br/>Final hash computation"]
        Output["Output [u64; 2]<br/>Integrity hash"]
    end
    
    Input --> Pass1
    Pass1 --> Pass2
    Pass2 --> Pass3
    Pass3 --> Pass4
    Pass4 --> Pass5_1
    Pass5_1 --> ZeroResult
    ZeroResult --> Pass6
    Pass6 --> Pass7
    Pass7 --> Pass5_2
    Pass5_2 --> Output
```

Sources: [dark_api/src/lib.rs:400-441]()

The integrity check uses device-specific information including PCI bus details and GPU UUIDs to generate validation hashes:

```mermaid
graph LR
    subgraph "Device Information"
        DeviceHashinfo["DeviceHashinfo struct"]
        GUID["CUuuid guid"]
        PCIDomain["i32 pci_domain"] 
        PCIBus["i32 pci_bus"]
        PCIDevice["i32 pci_device"]
    end
    
    subgraph "Hash Input Components"
        DriverVersion["Driver version"]
        ProcessID["Current process ID"]
        ThreadID["Current thread ID"]
        Timestamp["Unix timestamp"]
        TableAddresses["Function table addresses"]
    end
    
    DeviceHashinfo --> GUID
    DeviceHashinfo --> PCIDomain
    DeviceHashinfo --> PCIBus
    DeviceHashinfo --> PCIDevice
    
    GUID --> HashComputation["Hash Computation Pipeline"]
    PCIDomain --> HashComputation
    PCIBus --> HashComputation
    PCIDevice --> HashComputation
    DriverVersion --> HashComputation
    ProcessID --> HashComputation
    ThreadID --> HashComputation
    Timestamp --> HashComputation
    TableAddresses --> HashComputation
```

Sources: [dark_api/src/lib.rs:492-526](), [dark_api/src/lib.rs:494-499]()

## API Categories and Implementation

### CUDART Interface Functions

The CUDART_INTERFACE table provides access to internal module loading functionality. ZLUDA maps these to its internal `module::load_data` implementation.

| Index | Function | Implementation | Purpose |
|-------|----------|----------------|---------|
| 1 | `get_module_from_cubin` | `module::load_data` | Load module from fatbin wrapper [zluda/src/impl/driver.rs:148-161]() |
| 2 | `cudart_interface_fn2` | `device::get_primary_context` | Context creation bypass [zluda/src/impl/driver.rs:163-175]() |
| 6 | `get_module_from_cubin_ext1` | `module::load_data` | Extended module loading [zluda/src/impl/driver.rs:177-196]() |
| 8 | `get_module_from_cubin_ext2` | `module::load_data` | Module loading from fatbin header [zluda/src/impl/driver.rs:202-221]() |

Sources: [zluda/src/impl/driver.rs:145-221](), [dark_api/src/lib.rs:225-250]()

### Context Local Storage Interface

Provides per-context data storage similar to thread-local storage:

| Index | Function | Purpose |
|-------|----------|---------|
| 0 | `context_local_storage_put` | Store context-associated data [dark_api/src/lib.rs:260-265]() |
| 1 | `context_local_storage_delete` | Remove context data [dark_api/src/lib.rs:266-271]() |
| 2 | `context_local_storage_get` | Retrieve context data [dark_api/src/lib.rs:272-277]() |

Sources: [dark_api/src/lib.rs:259-280]()

### Device Extended Runtime

Extends standard device attribute queries with internal functionality:

| Index | Function | Purpose |
|-------|----------|---------|
| 5 | `device_get_attribute_ext` | Extended device attributes [dark_api/src/lib.rs:307-310]() |
| 13 | `device_get_something` | Device-specific queries [dark_api/src/lib.rs:311-313]() |

Sources: [dark_api/src/lib.rs:301-314]()

### Specialized Function Tables

Additional tables provide access to heap allocation (`HEAP_ACCESS`), integrity checking (`INTEGRITY_CHECK`), and various internal validation mechanisms (`UNKNOWN_CHECKS`, `TOOLS_RUNTIME_CALLBACK_HOOKS`).

The dark API system also includes a specialized table for ZLUDA's internal tracing functionality (`ZLUDA_TRACE_INTERNAL`) that integrates with the logging and debugging infrastructure.

Sources: [dark_api/src/lib.rs:289-333](), [dark_api/src/lib.rs:336-348]()

---

# Page: Type System and Code Generation

# Type System and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rocm_setup_build.sh](.github/workflows/rocm_setup_build.sh)
- [cuda_macros/src/lib.rs](cuda_macros/src/lib.rs)
- [cuda_types/Cargo.toml](cuda_types/Cargo.toml)
- [cuda_types/src/cuda.rs](cuda_types/src/cuda.rs)
- [cuda_types/src/cufft.rs](cuda_types/src/cufft.rs)
- [cuda_types/src/cusparse.rs](cuda_types/src/cusparse.rs)
- [cuda_types/src/nvml.rs](cuda_types/src/nvml.rs)
- [ext/rocblas-sys/src/lib.rs](ext/rocblas-sys/src/lib.rs)
- [format/src/format_generated_blas.rs](format/src/format_generated_blas.rs)
- [format/src/format_generated_fft.rs](format/src/format_generated_fft.rs)
- [format/src/format_generated_sparse.rs](format/src/format_generated_sparse.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_bindgen/src/main.rs](zluda_bindgen/src/main.rs)
- [zluda_common/Cargo.toml](zluda_common/Cargo.toml)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)
- [zluda_sparse/Cargo.toml](zluda_sparse/Cargo.toml)
- [zluda_sparse/src/impl.rs](zluda_sparse/src/impl.rs)
- [zluda_sparse/src/lib.rs](zluda_sparse/src/lib.rs)

</details>



ZLUDA implements a type-safe abstraction layer over CUDA's C-based API through four key systems: the `ZludaObject` pattern for handle management, the `FromCuda` trait for type conversion, the `CudaDisplay` trait for formatting, and the `zluda_bindgen` code generator that automatically creates these bindings.

## Overview

ZLUDA's type system bridges CUDA's C API with Rust's type safety through multiple complementary mechanisms:

**High-Level Type System Architecture**

```mermaid
graph TB
    subgraph "CUDA API Layer"
        CudaHandle["CUcontext, CUstream<br/>cublasHandle_t, etc.<br/>Opaque C pointers"]
    end
    
    subgraph "ZLUDA Type System"
        ZludaObject["ZludaObject trait<br/>Runtime validation"]
        LiveCheck["LiveCheck&lt;T&gt;<br/>Cookie + lifetime checking"]
        FromCuda["FromCuda trait<br/>Type conversion"]
        CudaDisplay["CudaDisplay trait<br/>Debug formatting"]
    end
    
    subgraph "Implementation Layer"
        Handle["struct Handle<br/>zluda_blas::Handle"]
        Context["struct Context<br/>zluda::Context"]
        Module["struct Module<br/>zluda::Module"]
    end
    
    subgraph "Code Generation"
        Bindgen["zluda_bindgen<br/>Automatic generation"]
    end
    
    CudaHandle -->|"wrap()"| LiveCheck
    LiveCheck -->|"implements"| ZludaObject
    ZludaObject -->|"wraps"| Handle
    ZludaObject -->|"wraps"| Context
    ZludaObject -->|"wraps"| Module
    
    CudaHandle -->|"from_cuda()"| FromCuda
    FromCuda -->|"validates"| Handle
    
    Handle -->|"format via"| CudaDisplay
    
    Bindgen -->|"generates"| ZludaObject
    Bindgen -->|"generates"| FromCuda
    Bindgen -->|"generates"| CudaDisplay
```

**Sources:** [zluda_common/src/lib.rs:755-868](), [zluda_common/src/lib.rs:94-132]()

## ZludaObject Pattern

The `ZludaObject` trait defines the core pattern for wrapping C API handles with runtime type and lifetime validation. Each CUDA handle type (e.g., `CUcontext`, `cublasHandle_t`) is wrapped in a Rust struct that implements `ZludaObject`.

**ZludaObject Trait Definition**

```mermaid
graph TB
    subgraph "ZludaObject Trait"
        Cookie["const COOKIE: usize<br/>Random 64-bit identifier"]
        Error["type Error<br/>Library error type"]
        CudaHandle["type CudaHandle<br/>Opaque CUDA handle type"]
        DropChecked["fn drop_checked(&mut self)<br/>Cleanup with error handling"]
        Wrap["fn wrap(self) -> CudaHandle<br/>Box + transmute"]
    end
    
    subgraph "Example: zluda_sparse::Handle"
        HandleStruct["struct Handle {<br/>  handle: rocsparse_handle<br/>}"]
        Cookie19["COOKIE = 0x2e3b96c78e5f1a4d"]
        ErrorType["Error = cusparseError_t"]
        CudaHandleType["CudaHandle = cusparseHandle_t"]
    end
    
    Cookie -.defines.-> Cookie19
    Error -.defines.-> ErrorType
    CudaHandle -.defines.-> CudaHandleType
    HandleStruct -.implements.-> ZludaObject
```

**Sources:** [zluda_common/src/lib.rs:755-791](), [zluda_common/src/lib.rs:849-868]()

**Key Components:**

| Component | Purpose | Example |
|-----------|---------|---------|
| `COOKIE` | Random 64-bit identifier for runtime type checking | `0x2e3b96c78e5f1a4d` |
| `Error` | Library-specific error type implementing `CudaErrorType` | `cusparseError_t`, `CUerror` |
| `CudaHandle` | Opaque C handle type exposed to callers | `cusparseHandle_t`, `CUcontext` |
| `drop_checked()` | Cleanup method that can return errors | Returns `Result<(), Self::Error>` |
| `wrap()` | Converts internal type to opaque handle | Allocates `LiveCheck<T>` wrapper |

**Sources:** [zluda_common/src/lib.rs:760-791]()

## LiveCheck Wrapper

`LiveCheck<T>` wraps `ZludaObject` instances to provide runtime validation. It stores a cookie value alongside the wrapped data to detect type confusion and use-after-free errors.

**LiveCheck Memory Layout**

```mermaid
graph TB
    subgraph "Memory Layout: LiveCheck&lt;T&gt;"
        Cookie["usize cookie<br/>T::COOKIE or 0"]
        Data["MaybeUninit&lt;T&gt; data<br/>Wrapped ZludaObject"]
    end
    
    subgraph "State Machine"
        Init["Initialized<br/>cookie = T::COOKIE"]
        Dropped["Dropped<br/>cookie = 0"]
        Invalid["Invalid<br/>cookie = garbage"]
    end
    
    Init -->|"drop_checked()"| Dropped
    Dropped -->|"as_result()"| Error["Returns LIVENESS_FAIL"]
    Invalid -->|"as_result()"| Error
    Init -->|"as_result()"| OK["Returns &T"]
```

**Sources:** [zluda_common/src/lib.rs:793-847]()

**Core Operations:**

| Function | Purpose | Behavior |
|----------|---------|----------|
| `LiveCheck::new(data: T)` | Creates initialized wrapper | Sets `cookie = T::COOKIE` [zluda_common/src/lib.rs:804-807]() |
| `as_result(&self) -> Result<&T, E>` | Validates and unwraps | Checks cookie, returns `INVALID_VALUE` if invalid [zluda_common/src/lib.rs:814-822]() |
| `drop_checked(&mut self)` | Safe destruction | Zeroes cookie, calls `T::drop_checked()` [zluda_common/src/lib.rs:832-842]() |
| `wrap(data: T) -> *mut Self` | Allocates on heap | `Box::into_raw(Box::new(...))` [zluda_common/src/lib.rs:844-846]() |

**Sources:** [zluda_common/src/lib.rs:804-847]()

## FromCuda Trait System

The `FromCuda` trait handles type conversion from CUDA API types to internal Rust representations. It provides fallible conversion with library-specific error handling.

**FromCuda Trait Architecture**

```mermaid
graph TB
    subgraph "FromCuda Trait"
        Definition["trait FromCuda&lt;'a, T, E: CudaErrorType&gt;<br/>fn from_cuda(t: &'a T) -> Result&lt;Self, E&gt;"]
    end
    
    subgraph "Implementation Categories"
        NoOp["from_cuda_nop!<br/>Copy types: i32, u64, etc."]
        Transmute["from_cuda_transmute!<br/>ABI-compatible types"]
        Objects["from_cuda_object!<br/>ZludaObject handles"]
    end
    
    subgraph "Error Handling"
        CudaErrorType["CudaErrorType trait<br/>INVALID_VALUE, NOT_SUPPORTED"]
    end
    
    Definition --> NoOp
    Definition --> Transmute
    Definition --> Objects
    
    NoOp --> CudaErrorType
    Transmute --> CudaErrorType
    Objects --> CudaErrorType
```

**Sources:** [zluda_common/src/lib.rs:94-97](), [zluda_common/src/lib.rs:46-49]()

**Implementation Macros:**

| Macro | Purpose | Example |
|-------|---------|---------|
| `from_cuda_nop!` | Simple copy or pointer validation | `i32`, `u32`, `*mut i8` [zluda_common/src/lib.rs:99-132]() |
| `from_cuda_transmute!` | ABI-compatible type conversions | `CUstream` → `hipStream_t` [zluda_common/src/lib.rs:135-172]() |
| `from_cuda_object!` | `ZludaObject` handle unwrapping | `cusparseHandle_t` → `&Handle` [zluda_common/src/lib.rs:175-193]() |

**Sources:** [zluda_common/src/lib.rs:99-193]()

**Integration with API Functions:**

```rust
// From zluda_sparse/src/lib.rs
pub unsafe extern "C" fn cusparseCreate(
    handle: *mut cusparseHandle_t,
) -> cusparseStatus_t {
    cuda_macros::cusparse_normalize_fn!( crate::r#impl::create ) (
        zluda_common::FromCuda::<_, cusparseError_t>::from_cuda(&handle)?
    )?;
    Ok(())
}
```

**Sources:** [zluda_sparse/src/lib.rs:23-26](), [zluda/src/lib.rs:39-45]()

## CudaDisplay Trait

The `CudaDisplay` trait provides structured formatting for CUDA types, enabling debug output and API call tracing.

**CudaDisplay Trait Definition**

```mermaid
graph TB
    subgraph "CudaDisplay Trait"
        Definition["pub trait CudaDisplay {<br/>  fn write(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result<br/>}"]
    end
    
    subgraph "Implementation Categories"
        Primitives["Primitives<br/>u32, i32, f32, etc."]
        Pointers["Pointers<br/>*const T, *mut T"]
        Structs["Structs<br/>CUdevprop, etc."]
    end
    
    Definition --> Primitives
    Definition --> Pointers
    Definition --> Structs
```

**Sources:** [format/src/lib.rs:9-16]()

## zluda_bindgen Code Generator

The `zluda_bindgen` tool automatically generates all type system components from C/C++ headers. It produces `cuda_types` definitions and `cuda_macros` function declarations.

**zluda_bindgen Architecture**

```mermaid
graph TB
    subgraph "Input Sources"
        CudaHeaders["/usr/local/cuda/include/<br/>cuda.h, cusparse.h, etc."]
        HipHeaders["/opt/rocm/include/<br/>hip_runtime.h, rocsparse.h"]
    end
    
    subgraph "zluda_bindgen/src/main.rs"
        MainEntry["main()<br/>Orchestrates generation"]
        LibraryGen["generate_cuda()<br/>generate_cusparse()<br/>etc."]
        Bindgen["bindgen::Builder<br/>C++ → Rust AST"]
        TypeProcessor["ConvertIntoRustResult<br/>Error handling"]
    end
    
    subgraph "Generated Outputs"
        CudaTypes["cuda_types/src/<br/>Type definitions"]
        CudaMacros["cuda_macros/src/<br/>Function macros"]
    end
    
    CudaHeaders --> Bindgen
    HipHeaders --> Bindgen
    Bindgen --> LibraryGen
    
    LibraryGen --> TypeProcessor
    TypeProcessor --> CudaTypes
    MainEntry --> LibraryGen
```

**Sources:** [zluda_bindgen/src/main.rs:26-51]()

**Library Generation Pipeline:**

Each `generate_*()` function (e.g., `generate_rocsparse`) configures a bindgen builder with specific allowlists and clang arguments [zluda_bindgen/src/main.rs:53-65](). It then uses a `ConvertIntoRustResult` visitor to transform C status codes into Rust `Result` types [zluda_bindgen/src/main.rs:71-81]().

**Sources:** [zluda_bindgen/src/main.rs:53-98]()

**CudaMacros Generation:**

The `cuda_macros` crate uses `cuda_function_declarations!` to parse the generated `cuda.rs` and distribute functions into `implemented` or `unimplemented` categories [cuda_macros/src/lib.rs:45-47](). This macro performs fixups on CUDA types to ensure they are correctly namespaced [cuda_macros/src/lib.rs:30-43]().

**Sources:** [cuda_macros/src/lib.rs:45-158](), [zluda/src/lib.rs:67-211]()

---

# Page: Core Runtime Implementation

# Core Runtime Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dark_api/src/lib.rs](dark_api/src/lib.rs)
- [zluda/src/impl/context.rs](zluda/src/impl/context.rs)
- [zluda/src/impl/device.rs](zluda/src/impl/device.rs)
- [zluda/src/impl/driver.rs](zluda/src/impl/driver.rs)
- [zluda/src/impl/function.rs](zluda/src/impl/function.rs)
- [zluda/src/impl/library.rs](zluda/src/impl/library.rs)
- [zluda/src/impl/memory.rs](zluda/src/impl/memory.rs)
- [zluda/src/impl/mod.rs](zluda/src/impl/mod.rs)
- [zluda/src/impl/module.rs](zluda/src/impl/module.rs)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)

</details>



The Core Runtime Implementation is the main ZLUDA runtime that provides the CUDA-compatible API implementation. Located in the `zluda` crate, this component serves as the primary interface between CUDA applications and AMD's HIP/ROCm infrastructure. It implements the core CUDA Driver API functions, manages device resources, handles module loading and compilation, and provides the foundational abstractions that enable CUDA applications to run on AMD GPUs.

## Core Runtime Architecture

ZLUDA Core Runtime Architecture

```mermaid
graph TD
    subgraph "zluda_crate" ["zluda crate"]
        lib_rs["lib.rs<br/>API entry points"]
        
        subgraph "impl_module" ["impl module"]
            mod_rs["mod.rs<br/>Core abstractions"]
            driver_rs["driver.rs<br/>GlobalState & Device"]
            module_rs["module.rs<br/>Module loading"]
            function_rs["function.rs<br/>Kernel execution"]
            memory_rs["memory.rs<br/>Memory operations"]
            context_rs["context.rs<br/>Context management"]
            device_rs["device.rs<br/>Device management"]
            pointer_rs["pointer.rs<br/>Pointer operations"]
            stream_rs["stream.rs<br/>Stream operations"]
            library_rs["library.rs<br/>Library management"]
        end
    end
    
    subgraph "external_deps" ["External Dependencies"]
        hip_runtime_sys["hip_runtime_sys<br/>HIP bindings"]
        zluda_cache["zluda_cache<br/>Binary caching"]
        ptx_parser["ptx_parser<br/>PTX AST"]
        cuda_types["cuda_types<br/>CUDA API types"]
    end
    
    lib_rs --> mod_rs
    lib_rs --> function_rs
    
    driver_rs --> hip_runtime_sys
    module_rs --> ptx_parser
    module_rs --> zluda_cache
    module_rs --> hip_runtime_sys
    
    mod_rs --> cuda_types
    function_rs --> hip_runtime_sys
    memory_rs --> hip_runtime_sys
    context_rs --> hip_runtime_sys
    device_rs --> hip_runtime_sys
    pointer_rs --> hip_runtime_sys
    stream_rs --> hip_runtime_sys
    library_rs --> hip_runtime_sys
```

Sources: [zluda/src/lib.rs:4-17](), [zluda/src/impl/mod.rs:4-18](), [zluda/src/impl/driver.rs:18-23](), [zluda/src/impl/module.rs:80-177]()

## Core Runtime Abstractions

The ZLUDA Core Runtime is built around key abstractions that provide type-safe CUDA object management and seamless integration with HIP:

### ZludaObject and LiveCheck System

ZLUDA utilizes the `ZludaObject` trait to wrap HIP handles into CUDA-compatible objects. This system ensures that every handle passed from the application is valid and belongs to the expected type.

- **Cookie-based validation**: Each implementation has a unique `COOKIE` constant (e.g., `Module::COOKIE = 0xe9138bd040487d4a` at [zluda/src/impl/module.rs:50]()).
- **Type-safe handles**: The `CudaHandle` associated type maps to the corresponding CUDA API handle (e.g., `CUcontext` for `Context` at [zluda/src/impl/context.rs:97]()).
- **Resource management**: `drop_checked()` ensures proper cleanup with error propagation.

### FromCuda Trait System

The `FromCuda` trait at [zluda_common/src/lib.rs:94-97]() enables safe conversion from CUDA API parameters to internal ZLUDA representations. It is used extensively in the API entry points to validate and transform incoming pointers and handles.

- **`from_cuda_nop!`**: Direct mappings for primitive types like `i32` or `f32` [zluda_common/src/lib.rs:99-133]().
- **`from_cuda_transmute!`**: Type transmutations for handles that are binary-compatible [zluda_common/src/lib.rs:135-172]().
- **`from_cuda_object!`**: Unwraps `ZludaObject` handles into internal Rust references [zluda_common/src/lib.rs:176-193]().

Sources: [zluda_common/src/lib.rs:94-193](), [zluda/src/impl/mod.rs:2-30](), [zluda/src/impl/module.rs:49-59]()

## Global State and Driver Initialization

The runtime maintains global state through the `GlobalState` singleton, which is lazily initialized via `OnceLock` [zluda/src/impl/driver.rs:86-117]().

### Global State Management

The `GlobalState` struct at [zluda/src/impl/driver.rs:18-23]() manages:
- **Device enumeration**: A vector of `Device` objects representing available AMD GPUs [zluda/src/impl/driver.rs:19]().
- **Memory Tracking**: A `Mutex<Allocations>` containing a `BTreeMap` of all active memory pointers [zluda/src/impl/driver.rs:21-27]().
- **Binary Cache**: The path to the `zluda_cache` directory for storing compiled GPU binaries [zluda/src/impl/driver.rs:20]().

For details on how devices are managed, see [Device and Context Management](#5.2).

Sources: [zluda/src/impl/driver.rs:18-117]()

## Module Loading and Compilation Pipeline

Module loading handles PTX assembly and Fatbin binary formats, translating them to AMD-compatible ELF binaries.

### Compilation Pipeline

The core logic resides in `get_best_ptx_and_compile` [zluda/src/impl/module.rs:80-177]():
1. **Extraction**: Iterates through the `CodeLibraryRef` to find PTX modules [zluda/src/impl/module.rs:86-102]().
2. **Parsing**: Uses `ptx_parser` to create an AST and selects the best version for the current hardware [zluda/src/impl/module.rs:103-134]().
3. **Caching**: Checks `zluda_cache` for a pre-compiled binary using a key derived from the GPU architecture and PTX source [zluda/src/impl/module.rs:162-170]().
4. **Loading**: Loads the resulting ELF into the HIP runtime via `hipModuleLoadData` [zluda/src/impl/module.rs:175]().

For details, see [Module and Library Management](#5.1).

Sources: [zluda/src/impl/module.rs:80-189]()

## API Implementation Structure

The core runtime provides the main CUDA Driver API implementation through a structured macro system in `lib.rs`.

### Implementation Categories

The `cuda_function_declarations!` macro at [zluda/src/lib.rs:67-211]() categorizes API functions:

- **`implemented`**: Standard API functions that are fully mapped to ZLUDA implementations (e.g., `cuCtxCreate_v2`, `cuMemAlloc_v2`) [zluda/src/lib.rs:69-209]().
- **`implemented_in_function`**: Specialized functions like `cuLaunchKernel` that require custom handling in the `function` module [zluda/src/lib.rs:210]().
- **`unimplemented`**: Functions that return `CUerror::NOT_SUPPORTED` [zluda/src/lib.rs:68]().

### API Normalization

ZLUDA uses `cuda_macros::cuda_normalize_fn!` to automatically convert CUDA arguments using the `FromCuda` trait before calling the internal implementation [zluda/src/lib.rs:43]().

Sources: [zluda/src/lib.rs:1-211]()

## Memory and Stream Operations

Memory management tracks allocations in a global `BTreeMap` to support pointer queries (e.g., `cuPointerGetAttribute`).

- **Allocation**: `alloc_v2` uses `hipMalloc` and then registers the pointer in the global `Allocations` map [zluda/src/impl/memory.rs:18-24]().
- **Synchronization**: `synchronize_v2` ensures the correct device is set before calling `hipDeviceSynchronize` [zluda/src/impl/context.rs:160-170]().

For details, see [Memory and Stream Operations](#5.3).

Sources: [zluda/src/impl/memory.rs:18-44](), [zluda/src/impl/driver.rs:25-54]()

## Kernel Execution

Kernel execution translates CUDA launch parameters into `hipModuleLaunchKernel` calls.

- **Function Attributes**: `get_attribute` at [zluda/src/impl/function.rs:42-72]() maps CUDA function attributes to HIP, including special handling for PTX and binary versions.
- **Launch**: `launch_kernel` handles the grid/block dimensions and passes `kernel_params` directly to the HIP runtime [zluda/src/impl/function.rs:74-106]().

For details, see [Kernel Execution](#5.4).

Sources: [zluda/src/impl/function.rs:5-106]()

## Dark API and Export Table Support

ZLUDA implements CUDA's undocumented "Dark API" to support high-level libraries like cuDNN.

- **Export Tables**: `cuGetExportTable` provides access to internal function tables [zluda/src/impl/driver.rs:322-332]().
- **DarkApi Implementation**: The `DarkApi` struct at [zluda/src/impl/driver.rs:147-277]() implements the `CudaDarkApi` trait, providing functions like `get_module_from_cubin` which routes back to ZLUDA's module loading system [zluda/src/impl/driver.rs:148-161]().

Sources: [zluda/src/impl/driver.rs:145-332](), [dark_api/src/lib.rs:223-230]()

---

# Page: Module and Library Management

# Module and Library Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/main.rs](compiler/src/main.rs)
- [dark_api/src/lib.rs](dark_api/src/lib.rs)
- [ext/hip_runtime-sys/build.rs](ext/hip_runtime-sys/build.rs)
- [ext/hip_runtime-sys/src/lib.rs](ext/hip_runtime-sys/src/lib.rs)
- [zluda/build.rs](zluda/build.rs)
- [zluda/src/impl/context.rs](zluda/src/impl/context.rs)
- [zluda/src/impl/device.rs](zluda/src/impl/device.rs)
- [zluda/src/impl/driver.rs](zluda/src/impl/driver.rs)
- [zluda/src/impl/function.rs](zluda/src/impl/function.rs)
- [zluda/src/impl/library.rs](zluda/src/impl/library.rs)
- [zluda/src/impl/memory.rs](zluda/src/impl/memory.rs)
- [zluda/src/impl/mod.rs](zluda/src/impl/mod.rs)
- [zluda/src/impl/module.rs](zluda/src/impl/module.rs)

</details>



## Purpose and Scope

This document describes ZLUDA's module and library management system, which handles loading, compiling, and caching GPU code from CUDA applications. The system is responsible for:

- Loading CUDA modules (fatbins containing PTX/SASS) via the `cuModuleLoad*` APIs [zluda/src/impl/module.rs:207-213]().
- Loading CUDA libraries via the `cuLibraryLoadData` API [zluda/src/impl/library.rs:61-79]().
- Extracting PTX code from various binary formats using `CodeLibraryRef` [zluda/src/impl/module.rs:84-102]().
- Compiling PTX to AMD GPU binaries through the compilation pipeline [zluda/src/impl/module.rs:171-173]().
- Caching compiled binaries to avoid recompilation using `zluda_cache` [zluda/src/impl/module.rs:162-170]().
- Managing per-device module instances for libraries via `OnceLock` [zluda/src/impl/library.rs:14-29]().
- Retrieving functions (`CUfunction`) and globals from loaded modules [zluda/src/impl/module.rs:72-78]().

---

## System Architecture

### Module Loading Pipeline

The following diagram illustrates the path from a CUDA API call to a loaded HIP module.

```mermaid
graph TB
    subgraph "Application Layer"
        App["cuModuleLoadData()<br/>cuModuleLoadDataEx()<br/>cuModuleLoadFatBinary()"]
    end
    
    subgraph "zluda/src/impl/module.rs"
        LoadData["load_data()"]
        LoadHip["load_hip_module()"]
        GetBest["get_best_ptx_and_compile()"]
    end
    
    subgraph "Binary Format Handling"
        CodeLib["CodeLibraryRef::try_load()"]
        IterMods["CodeLibraryRef::iterate_modules()"]
        Extract["Extract PTX text"]
    end
    
    subgraph "Compilation & Caching"
        Cache["zluda_cache::ModuleCache"]
        CacheKey["get_cache_key()<br/>(blake3 hash, gcn_arch, git_sha)"]
        Compile["compile_and_cache()"]
    end
    
    subgraph "HIP Runtime"
        HipLoad["hipModuleLoadData()"]
        HipModule["hipModule_t"]
    end
    
    subgraph "Result"
        ModuleStruct["Module struct<br/>(wraps hipModule_t)"]
        CUModule["CUmodule handle"]
    end
    
    App --> LoadData
    LoadData --> CodeLib
    LoadData --> LoadHip
    LoadHip --> GetBest
    GetBest --> IterMods
    IterMods --> Extract
    Extract --> Cache
    Cache -->|"miss"| Compile
    Cache -->|"hit"| HipLoad
    Compile --> HipLoad
    HipLoad --> HipModule
    HipModule --> ModuleStruct
    ModuleStruct --> CUModule
```

**Sources:** [zluda/src/impl/module.rs:80-177](), [zluda/src/impl/module.rs:186-189](), [zluda/src/impl/module.rs:207-223]()

---

## Core Data Structures

### Module Structure
The `Module` struct is the fundamental wrapper around a HIP module handle and manages its associated functions.

```mermaid
classDiagram
    class Module {
        +hipModule_t base
        +u32 sm_version
        +Mutex~ModuleMutable~ mutable
        +COOKIE: 0xe9138bd040487d4a
        +get_function(name: CStr) Result
        +drop_checked() CUresult
    }
    
    class ModuleMutable {
        +FxHashMap~CString, Box~Function~~ functions
        +get_function(module, sm, name)
    }
    
    class Function {
        +hipFunction_t base
        +u32 sm_version
    }
    
    Module *-- ModuleMutable
    ModuleMutable o-- Function
    Module ..|> ZludaObject
```

The `Module` struct implements the `ZludaObject` trait [zluda/src/impl/module.rs:49-59](), which provides:
- Type safety through a unique `COOKIE` validation [zluda/src/impl/module.rs:50]().
- Thread-safe lazy function retrieval via `Mutex<ModuleMutable>` [zluda/src/impl/module.rs:20-25]().
- Automatic cleanup of the underlying HIP module in `drop_checked()` [zluda/src/impl/module.rs:55-58]().

**Sources:** [zluda/src/impl/module.rs:17-47](), [zluda/src/impl/function.rs:5-8]()

---

### Library Structure
The `Library` struct manages multi-device module instances, allowing a single CUDA library to be shared across multiple GPU contexts.

```mermaid
classDiagram
    class Library {
        +LibraryData data
        +Vec~OnceLock~Result~CUmodule, CUerror~~~ modules
        +get_module_for_device(device: usize) Result
        +COOKIE: 0xb328a916cc234d7c
    }
    
    class LibraryData {
        <<enum>>
        Lazy(CodeLibraryRef)
        Eager(())
    }
    
    Library --> LibraryData
    Library --> OnceLock
```

Key characteristics:
- **Lazy compilation**: Each device's module is compiled on first access via `OnceLock` [zluda/src/impl/library.rs:20-29]().
- **Per-device modules**: Libraries maintain a vector of modules corresponding to the number of devices in `GlobalState` [zluda/src/impl/library.rs:75]().
- **Binary preservation**: `LibraryData::Lazy` keeps a reference to the original binary for deferred compilation [zluda/src/impl/library.rs:33]().

**Sources:** [zluda/src/impl/library.rs:14-46]()

---

## PTX Extraction and Selection

### Binary Format Iteration
The system extracts PTX from various formats (Fatbins, ELF, or raw text) by iterating through embedded modules in a `CodeLibraryRef`.

| Module Type | Extraction Method | Notes |
|-------------|------------------|-------|
| `CodeModuleRef::Text` | Direct string reference | Raw PTX text [zluda/src/impl/module.rs:87-89](). |
| `CodeModuleRef::File` | Decompress and parse | Checks for `HEADER_KIND_PTX` [zluda/src/impl/module.rs:90-99](). |

**Sources:** [zluda/src/impl/module.rs:84-102]()

---

### Best PTX Selection Algorithm
ZLUDA attempts to find the PTX module that is most compatible with its internal parser.

1. **Iteration**: Iterates through available PTX modules in reverse order (typically highest SM version first) [zluda/src/impl/module.rs:103-106]().
2. **Validation**: Parses each module using `ptx_parser`. In debug builds, it uses `parse_module_checked` [zluda/src/impl/module.rs:109-113]().
3. **Selection**:
   - A module with `invalid_directives == 0` is considered a perfect match and selection stops [zluda/src/impl/module.rs:117-118]().
   - Otherwise, it tracks the module with the minimum number of `invalid_directives` [zluda/src/impl/module.rs:120-130]().
4. **Fallback**: If no valid PTX is found in a release build, it creates a placeholder module with `sm_version: 0` to attempt execution [zluda/src/impl/module.rs:143-152]().

**Sources:** [zluda/src/impl/module.rs:103-154]()

---

## Compilation and Caching

### Cache Key Generation
The cache key is generated based on the target architecture, the PTX source, and build-time metadata.

- **Hash**: A `blake3` hash of the PTX source text [zluda/src/impl/module.rs:165]().
- **Device**: The GCN architecture name (e.g., `gfx1100`) [zluda/src/impl/module.rs:157]().
- **Attributes**: Serialized `ExtraCacheAttributes` including `is_debug` and `clock_rate` [zluda/src/impl/module.rs:158-161]().
- **ZLUDA Version**: Incorporates the Git SHA from the build environment [zluda/src/impl/module.rs:165]().

**Sources:** [zluda/src/impl/module.rs:156-169](), [zluda/src/impl/module.rs:191-195]()

### Compilation Flow
When a cache miss occurs, the system triggers `compile_and_cache`:

1. **PTX to LLVM**: The PTX AST is lowered to LLVM IR via `ptx::to_llvm_module` [compiler/src/main.rs:110-118]().
2. **Target Compilation**: The LLVM IR is compiled to an AMD ELF binary using `llvm_zluda::compile` [compiler/src/main.rs:88-97]().
3. **Storage**: The resulting ELF is stored in the `zluda_cache` [zluda/src/impl/module.rs:173]().
4. **Loading**: The binary is passed to `hipModuleLoadData` to create a `hipModule_t` [zluda/src/impl/module.rs:175]().

**Sources:** [zluda/src/impl/module.rs:170-176](), [compiler/src/main.rs:78-97]()

---

## Library Management Implementation

### Per-Device Module Access
Libraries implement lazy compilation per GPU device. When `get_module_for_device` is called:

1. It identifies the current device index [zluda/src/impl/library.rs:119]().
2. It accesses the `OnceLock` for that device [zluda/src/impl/library.rs:21]().
3. If uninitialized, it calls `module::load_hip_module` to compile the library's PTX for that specific GPU [zluda/src/impl/library.rs:24]().
4. The resulting `CUmodule` is cached in the `OnceLock` [zluda/src/impl/library.rs:22]().

**Sources:** [zluda/src/impl/library.rs:20-29](), [zluda/src/impl/library.rs:118-123]()

### Function and Global Lookup
The library API proxies function and global lookups to the device-specific module:

- **`cuLibraryGetKernel`**: Retrieves the device module, then calls `module.get_function(name)` [zluda/src/impl/library.rs:125-137]().
- **`cuLibraryGetGlobal`**: Retrieves the device module, then calls `hipModuleGetGlobal` [zluda/src/impl/library.rs:139-152]().

**Sources:** [zluda/src/impl/library.rs:125-152]()

---

## Context Integration

Modules are tracked within the `ContextState` to ensure they are cleaned up when a context is destroyed or reset.

- **Tracking**: When a module is loaded, its handle is added to the context's `modules` set [zluda/src/impl/context.rs:21]().
- **Cleanup**: `ContextState::reset()` iterates through the `modules` set and calls `zluda_common::drop_checked::<Module>(hmod)` for each [zluda/src/impl/context.rs:52-58]().
- **HIP Unload**: This eventually triggers `hipModuleUnload` for the underlying AMD binary [zluda/src/impl/module.rs:56]().

**Sources:** [zluda/src/impl/context.rs:18-62](), [zluda/src/impl/module.rs:55-58]()

---

## Implementation Reference

### Key Functions

| Entity | Role | Location |
|--------|------|----------|
| `load_hip_module` | Entry point for compiling a `CodeLibraryRef` into a HIP module | [zluda/src/impl/module.rs:186-189]() |
| `get_best_ptx_and_compile` | Handles PTX selection, caching, and the compilation call | [zluda/src/impl/module.rs:80-177]() |
| `Module::get_function` | Thread-safe retrieval of `Function` objects from a module | [zluda/src/impl/module.rs:72-78]() |
| `Library::get_module_for_device` | Manages per-device `OnceLock` for library modules | [zluda/src/impl/library.rs:20-30]() |
| `ptx_to_llvm` | Lowering phase of the compiler | [compiler/src/main.rs:103-132]() |

### Data Flow: Module Loading

```mermaid
graph LR
    subgraph "Code Entity Space"
        API["cuModuleLoadData"]
        L_Data["module::load_data"]
        L_HIP["module::load_hip_module"]
        G_Best["module::get_best_ptx_and_compile"]
        C_Cache["module::compile_and_cache"]
        HIP["hipModuleLoadData"]
    end

    API --> L_Data
    L_Data --> L_HIP
    L_HIP --> G_Best
    G_Best --> C_Cache
    C_Cache --> HIP
```

**Sources:** [zluda/src/impl/module.rs:80-223]()

---

# Page: Device and Context Management

# Device and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dark_api/src/lib.rs](dark_api/src/lib.rs)
- [zluda/src/impl/context.rs](zluda/src/impl/context.rs)
- [zluda/src/impl/device.rs](zluda/src/impl/device.rs)
- [zluda/src/impl/driver.rs](zluda/src/impl/driver.rs)
- [zluda/src/impl/function.rs](zluda/src/impl/function.rs)
- [zluda/src/impl/library.rs](zluda/src/impl/library.rs)
- [zluda/src/impl/memory.rs](zluda/src/impl/memory.rs)
- [zluda/src/impl/mod.rs](zluda/src/impl/mod.rs)
- [zluda/src/impl/module.rs](zluda/src/impl/module.rs)

</details>



This document describes how ZLUDA manages AMD GPU devices and CUDA contexts. It covers device enumeration, context creation and lifecycle, the global state singleton, primary contexts, and device attribute translation from CUDA to HIP.

For information about memory allocation and pointer tracking, see [Memory and Stream Operations](#5.3). For module loading and PTX compilation, see [Module and Library Management](#5.1).

## Overview

ZLUDA's device and context management system provides compatibility with CUDA's device and context APIs by maintaining a global singleton (`GlobalState`) that tracks all AMD GPU devices and their associated contexts. Each device has a lazily-initialized primary context, and active contexts are managed via a thread-local stack that controls which device is currently active for each thread.

### Code Entity Space: Object Hierarchy

The following diagram associates ZLUDA's internal management structures with their corresponding code entities.

```mermaid
graph TB
    subgraph "Global Singleton (Once)"
        GS["GlobalState (driver.rs:18)<br/>- devices: Vec&lt;Device&gt;<br/>- allocations: Mutex&lt;Allocations&gt;<br/>- cache_path: Option&lt;String&gt;"]
    end
    
    subgraph "Per-Device"
        D1["Device (driver.rs:62)<br/>- _comgr_isa: CString<br/>- primary_context: LiveCheck&lt;Context&gt;"]
        D2["Device[1]<br/>..."]
    end
    
    subgraph "Per-Context"
        CTX["Context (context.rs:12)<br/>- device: hipDevice_t<br/>- state: Mutex&lt;ContextState&gt;"]
        
        STATE["ContextState (context.rs:18)<br/>- ref_count: u32<br/>- modules: FxHashSet&lt;CUmodule&gt;<br/>- storage: FxHashMap&lt;usize, StorageData&gt;"]
    end
    
    subgraph "Thread-Local"
        STACK["STACK (context.rs:9)<br/>RefCell&lt;Vec&lt;(CUcontext, hipDevice_t)&gt;&gt;"]
    end
    
    GS -->|"contains"| D1
    GS -->|"contains"| D2
    
    D1 -->|"owns"| CTX
    CTX -->|"contains"| STATE
    
    STACK -->|"references"| CTX
```

**Sources:** [zluda/src/impl/driver.rs:18-76](), [zluda/src/impl/context.rs:8-98]()

## GlobalState Singleton

The `GlobalState` structure is initialized once on the first call to `cuInit()` and provides centralized management of all devices and allocations in the process.

| Field | Type | Purpose |
|-------|------|---------|
| `devices` | `Vec<Device>` | All detected AMD GPU devices |
| `cache_path` | `Option<String>` | Directory path for caching compiled PTX modules |
| `allocations` | `Mutex<Allocations>` | Global tracking of all memory allocations (BTreeMap) |
| `compute_capability` | `(i32, i32)` | Reported CUDA version (e.g., 7.5) |

The singleton is accessed via `global_state()` which uses `OnceLock` for thread-safe lazy initialization:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "cuInit() (driver.rs:119)"
    participant GS as "global_state() (driver.rs:85)"
    participant HIP as "HIP Runtime"
    
    App->>Init: cuInit(0)
    Init->>HIP: hipInit(flags)
    Init->>GS: global_state()
    
    alt First call
        GS->>HIP: hipGetDeviceCount()
        loop For each device
            GS->>HIP: hipGetDevicePropertiesR0600()
            GS->>GS: Create Device with primary_context (driver.rs:107)
        end
        GS->>GS: Create ModuleCache path
        GS-->>Init: &'static GlobalState
    else Subsequent calls
        GS-->>Init: &'static GlobalState (cached)
    end
```

**Sources:** [zluda/src/impl/driver.rs:85-117](), [zluda/src/impl/driver.rs:119-123]()

## Device and Primary Context Relationship

Each physical AMD GPU is represented by a `Device` struct. ZLUDA uses a `LiveCheck` wrapper to ensure the safety of `Context` handles.

```mermaid
classDiagram
    class Device {
        +_comgr_isa: CString
        +primary_context: LiveCheck~Context~
        +primary_context() (&Context, CUcontext)
    }
    
    class LiveCheck~Context~ {
        +data: MaybeUninit~Context~
        +cookie: usize
        +as_handle() CUcontext
    }
    
    class Context {
        +device: hipDevice_t
        +alloc_stream: hipStream_t
        +state: Mutex~ContextState~
    }
    
    Device --> LiveCheck~Context~
    LiveCheck~Context~ --> Context
```

**Sources:** [zluda/src/impl/driver.rs:62-76](), [zluda/src/impl/context.rs:12-16]()

## Context Management

### Context State and Reset
The `ContextState` tracks loaded modules and context-local storage (used for CUDA "dark API" functions). The `reset()` method is responsible for cleaning up these resources:

1.  **Storage Callbacks**: Executes `reset_cb` for all items in `storage` [zluda/src/impl/context.rs:42-48]().
2.  **Module Unloading**: Drains the `modules` set and calls `zluda_common::drop_checked::<module::Module>` for each [zluda/src/impl/context.rs:52-58]().

### The Context Stack
Active contexts are managed via a thread-local `STACK`. The top entry determines the current `hipDevice_t` via `hipSetDevice`.

*   **get_current_device()**: Returns the `hipDevice_t` from the top of the stack [zluda/src/impl/context.rs:128-139]().
*   **set_current(raw_ctx)**: Pushes a new context or pops the current one (if `raw_ctx` is null). It triggers `hipSetDevice` only if the device changes [zluda/src/impl/context.rs:180-211]().

**Sources:** [zluda/src/impl/context.rs:8-10](), [zluda/src/impl/context.rs:41-61](), [zluda/src/impl/context.rs:180-211]()

## Device Attribute Translation

ZLUDA translates CUDA `CUdevice_attribute` values to HIP `hipDeviceAttribute_t` or manual calculations in `device::get_attribute`.

### Attribute Mapping Flow

```mermaid
graph TD
    A["cuDeviceGetAttribute (device.rs:69)"] --> B{Attribute Type}
    
    B -->|"Hardcoded"| C["WARP_SIZE = 32<br/>SINGLE_TO_DOUBLE_RATIO = 32"]
    B -->|"Unsupported"| D["TCC_DRIVER = 0<br/>NUMA_ID = -1"]
    B -->|"Property-based"| E["get_device_prop (device.rs:74)"]
    B -->|"Macro-mapped"| F["remap_attribute! (device.rs:51)"]
    
    E -->|"Texture Layered"| G["props.maxTexture2DLayered"]
    F -->|"Standard"| H["hipDeviceGetAttribute"]
```

**Sources:** [zluda/src/impl/device.rs:51-148](), [zluda/src/impl/device.rs:215-222]()

## Memory Allocation Tracking

The `GlobalState` includes a `Mutex<Allocations>` to track every pointer allocated through ZLUDA. This is critical for implementing `cuPointerGetAttribute` and similar queries.

| Function | File:Line | Action |
|----------|-----------|--------|
| `alloc_v2` | [zluda/src/impl/memory.rs:18-24]() | Calls `hipMalloc` and `add_allocation` |
| `free_v2` | [zluda/src/impl/memory.rs:46-50]() | Calls `hipFree` and `remove_allocation` |
| `host_alloc` | [zluda/src/impl/memory.rs:159-168]() | Calls `hipHostMalloc` and `add_allocation` |
| `add_allocation` | [zluda/src/impl/memory.rs:184-196]() | Inserts `(ptr, size, context)` into `BTreeMap` |

**Sources:** [zluda/src/impl/driver.rs:25-54](), [zluda/src/impl/memory.rs:184-206]()

## Dark API Integration

ZLUDA implements several undocumented CUDA functions via the `DarkApi` struct, which implements `dark_api::cuda::CudaDarkApi`. These functions allow the CUDA Runtime (CUDART) to interact with the Driver API for module loading and context retrieval.

*   **get_module_from_cubin**: Intercepts fatbin loading and routes it to ZLUDA's module loading pipeline [zluda/src/impl/driver.rs:148-161]().
*   **cudart_interface_fn2**: Retrieves the ZLUDA context associated with a HIP device [zluda/src/impl/driver.rs:163-175]().

**Sources:** [zluda/src/impl/driver.rs:145-220](), [dark_api/src/lib.rs:223-230]()

---

# Page: Memory and Stream Operations

# Memory and Stream Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zluda/src/impl/context.rs](zluda/src/impl/context.rs)
- [zluda/src/impl/device.rs](zluda/src/impl/device.rs)
- [zluda/src/impl/event.rs](zluda/src/impl/event.rs)
- [zluda/src/impl/function.rs](zluda/src/impl/function.rs)
- [zluda/src/impl/kernel.rs](zluda/src/impl/kernel.rs)
- [zluda/src/impl/memory.rs](zluda/src/impl/memory.rs)
- [zluda/src/impl/mod.rs](zluda/src/impl/mod.rs)
- [zluda/src/impl/module.rs](zluda/src/impl/module.rs)
- [zluda/src/impl/pointer.rs](zluda/src/impl/pointer.rs)
- [zluda/src/impl/stream.rs](zluda/src/impl/stream.rs)

</details>



This document describes ZLUDA's memory management and stream operation systems. It covers memory allocation tracking using a `BTreeMap`-based registry, pointer query mechanisms, synchronous and asynchronous memory operations, stream lifecycle management, and event synchronization primitives.

For module loading and code compilation, see [Module and Library Management](5.1). For context management and device switching, see [Device and Context Management](5.2). For kernel execution, see [Kernel Execution](5.4).

## Memory Allocation Tracking System

ZLUDA maintains a centralized registry of all GPU memory allocations to support CUDA's pointer query APIs. This registry uses a `BTreeMap` to enable efficient lookups for arbitrary pointers that may fall within an allocation range.

### GlobalState Allocations Structure

The `GlobalState` struct holds a thread-safe allocation registry:

```mermaid
graph TB
    subgraph "GlobalState [zluda/src/impl/driver.rs]"
        Allocations["allocations: Mutex&lt;Allocations&gt;"]
        Devices["devices: Vec&lt;Device&gt;"]
        CachePath["cache_path: Option&lt;String&gt;"]
        ShouldZero["should_zero_allocations: bool"]
    end
    
    subgraph "Allocations [zluda/src/impl/driver.rs]"
        Pointers["pointers: BTreeMap&lt;usize, AllocationInfo&gt;"]
    end
    
    subgraph "AllocationInfo [zluda/src/impl/driver.rs]"
        Size["size: usize"]
        Context["context: CUcontext"]
    end
    
    GlobalState --> Allocations
    Allocations --> Pointers
    Pointers --> AllocationInfo
    
    API["alloc_v2 [zluda/src/impl/memory.rs]"] -->|"add_allocation"| Pointers
    API2["free_v2 [zluda/src/impl/memory.rs]"] -->|"remove_allocation"| Pointers
    API3["get_context [zluda/src/impl/pointer.rs]"] -->|"get_offset_and_info"| Pointers
```

**Sources:** [zluda/src/impl/driver.rs:18-60](), [zluda/src/impl/memory.rs:184-207]()

The `Allocations` struct provides three core operations:

| Method | Purpose | Complexity |
|--------|---------|------------|
| `insert(ptr, size, context)` | Register new allocation | O(log n) |
| `get_offset_and_info(ptr)` | Find allocation containing pointer | O(log n) |
| `remove(ptr)` | Unregister allocation | O(log n) |

The `get_offset_and_info` method uses `BTreeMap::range(..=ptr)` to find the last allocation that starts at or before the query pointer, then verifies the pointer falls within the allocation's size range.

**Sources:** [zluda/src/impl/driver.rs:29-54]()

### Special Allocation Behavior

ZLUDA implements application-specific zero-initialization for certain executables (e.g., Geekbench, GPT training). This is controlled by `GlobalState::should_zero_allocations`. During `alloc_v2`, ZLUDA checks if a stream is currently capturing; if not, it performs a `hipMemsetD8Async` followed by a synchronization on a dedicated `alloc_stream` associated with the `Context`.

**Sources:** [zluda/src/impl/driver.rs:119-128](), [zluda/src/impl/memory.rs:18-44](), [zluda/src/impl/context.rs:14-16]()

## Memory Allocation and Deallocation

### Device Memory Allocation

The `alloc_v2` (implementing `cuMemAlloc_v2`) implementation performs the following steps:

```mermaid
graph TD
    Start["alloc_v2 [zluda/src/impl/memory.rs]"]
    GetContext["context::get_current_context"]
    HipMalloc["hipMalloc"]
    FillZero["fill_with_zero_and_register"]
    StreamCap["hipStreamIsCapturing"]
    Memset["hipMemsetD8Async"]
    Sync["hipStreamSynchronize(context.alloc_stream)"]
    AddAlloc["add_allocation"]
    End["Return dptr"]
    
    Start --> GetContext
    GetContext --> HipMalloc
    HipMalloc --> FillZero
    FillZero --> StreamCap
    StreamCap -->|None| Memset
    Memset --> Sync
    Sync --> AddAlloc
    StreamCap -->|Capturing| AddAlloc
    AddAlloc --> End
```

**Sources:** [zluda/src/impl/memory.rs:18-44]()

### Memory Deallocation

Both device and host memory deallocation follow the same pattern:

| Function | HIP Backend | Tracking Update |
|----------|-------------|-----------------|
| `free_v2` | `hipFree` | `remove_allocation` |
| `free_host` | `hipFreeHost` | `remove_allocation` |

The implementation ensures allocation tracking is updated even if the HIP free call fails by capturing the result and proceeding to registry removal.

**Sources:** [zluda/src/impl/memory.rs:46-50](), [zluda/src/impl/memory.rs:153-157]()

### Host Memory Allocation

Host memory allocated via `host_alloc` (implementing `cuMemHostAlloc`) is registered in the global allocations map, allowing it to be queried by pointer value just like device memory.

**Sources:** [zluda/src/impl/memory.rs:159-168]()

## Pointer Query Operations

ZLUDA provides mechanisms to query pointer metadata by mapping CUDA attributes to HIP attributes or using the internal registry.

### cuMemGetAddressRange_v2

This API directly forwards to HIP's `hipMemGetAddressRange`.

**Sources:** [zluda/src/impl/memory.rs:98-104]()

### Pointer Attribute Queries

The `get_attribute` and `get_attributes` functions in `zluda/src/impl/pointer.rs` handle translation between `CUpointer_attribute` and `hipPointer_attribute`.

1. **Context Lookup**: Uses `get_offset_and_info` from the global registry to find the `CUcontext` associated with a pointer. [zluda/src/impl/pointer.rs:47-54]()
2. **Memory Type Translation**: Maps HIP memory types (Host, Device, Array, Managed) to CUDA memory types. [zluda/src/impl/pointer.rs:8-18]()
3. **Attribute Correction**: For attributes like `HIP_POINTER_ATTRIBUTE_HOST_POINTER`, ZLUDA may fallback to returning the input pointer if HIP returns null. [zluda/src/impl/pointer.rs:72-76]()

**Sources:** [zluda/src/impl/pointer.rs:20-89]()

## Memory Copy Operations

ZLUDA implements multiple memory copy variants, categorized by synchronization model and direction.

### Synchronous Copy Operations

Synchronous copies block the host until completion.

| ZLUDA Function | HIP Backend | Type |
|----------------|-------------|------|
| `copy_dto_h_v2` | `hipMemcpyDtoH` | Device to Host |
| `copy_hto_d_v2` | `hipMemcpyHtoD` | Host to Device |
| `copy_hto_d_v2_ptds` | `hipMemcpy_spt` | HtoD (Per-thread stream) |
| `copy_dto_h_v2_ptds` | `hipMemcpy_spt` | DtoH (Per-thread stream) |

**Sources:** [zluda/src/impl/memory.rs:52-96]()

### Asynchronous Copy Operations

Async operations take an explicit `hipStream_t` parameter and return immediately.

| Function | HIP Backend | Direction |
|----------|-------------|-----------|
| `copy_hto_d_async_v2` | `hipMemcpyHtoDAsync` | Host → Device |
| `copy_dto_h_async_v2` | `hipMemcpyDtoHAsync` | Device → Host |
| `copy_dto_d_async_v2` | `hipMemcpyDtoDAsync` | Device → Device |
| `copy_async` | `hipMemcpyAsync` | Default (Auto-detect) |

**Sources:** [zluda/src/impl/memory.rs:215-253]()

## Memory Set Operations

Memory initialization operations are provided for 8-bit, 16-bit, and 32-bit values.

| Bit Width | Sync Function | Async Function |
|-----------|---------------|----------------|
| 8-bit | `set_d8_v2` | `set_d8_async` |
| 16-bit | `set_d16_v2` | `set_d16_async` |
| 32-bit | `set_d32_v2` | `set_d32_async` |

**Sources:** [zluda/src/impl/memory.rs:106-147]()

## Stream and Event Management

### Stream Lifecycle

ZLUDA provides thin wrappers around HIP stream management:
- **Creation**: `create` and `create_with_priority` map to `hipStreamCreateWithFlags` and `hipStreamCreateWithPriority`. [zluda/src/impl/stream.rs:7-17]()
- **Synchronization**: `synchronize` calls `hipStreamSynchronize`. [zluda/src/impl/stream.rs:3-5]()
- **Destruction**: `destroy_v2` calls `hipStreamDestroy`. [zluda/src/impl/stream.rs:19-21]()

### Stream Capture

ZLUDA supports CUDA's stream capture (Graph API) by forwarding to HIP's capture implementation.
- `begin_capture_v2` / `end_capture`: Start/stop recording. [zluda/src/impl/stream.rs:23-29]()
- `get_capture_info_v2` / `v3`: Retrieve the `hipGraph_t` and dependency nodes. [zluda/src/impl/stream.rs:38-80]()

### Event Handling

Events are used for timing and cross-stream synchronization.
- **Creation**: `create` uses `hipEventCreateWithFlags`. [zluda/src/impl/event.rs:3-6]()
- **Recording**: `record` and `record_with_flags` (limited to default flags) place the event in a stream. [zluda/src/impl/event.rs:33-51]()
- **Wait**: `wait_event` makes a stream wait for an event. [zluda/src/impl/stream.rs:82-88]()
- **Timing**: `elapsed_time` uses `hipEventElapsedTime`. [zluda/src/impl/event.rs:8-15]()

## Unsupported Operations

- **Generic Allocation Handles**: `retain_allocation_handle` returns `ERROR_NOT_SUPPORTED`. [zluda/src/impl/memory.rs:208-213]()
- **Advanced Graph Edge Data**: `get_capture_info_v3` returns `ErrorNotSupported` if `edge_data_out` is requested. [zluda/src/impl/stream.rs:58-80]()
- **Kernel Launch Extras**: `launch_kernel` returns `ErrorNotSupported` if the `extra` parameter is provided. [zluda/src/impl/function.rs:87-90]()

**Sources:** [zluda/src/impl/memory.rs:208-213](), [zluda/src/impl/stream.rs:67-69](), [zluda/src/impl/function.rs:87-90]()

---

# Page: Kernel Execution

# Kernel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zluda/src/impl/context.rs](zluda/src/impl/context.rs)
- [zluda/src/impl/device.rs](zluda/src/impl/device.rs)
- [zluda/src/impl/event.rs](zluda/src/impl/event.rs)
- [zluda/src/impl/function.rs](zluda/src/impl/function.rs)
- [zluda/src/impl/graph.rs](zluda/src/impl/graph.rs)
- [zluda/src/impl/kernel.rs](zluda/src/impl/kernel.rs)
- [zluda/src/impl/memory.rs](zluda/src/impl/memory.rs)
- [zluda/src/impl/mod.rs](zluda/src/impl/mod.rs)
- [zluda/src/impl/module.rs](zluda/src/impl/module.rs)
- [zluda/src/impl/stream.rs](zluda/src/impl/stream.rs)

</details>



This document describes how ZLUDA handles GPU kernel launches, including the entry points for `cuLaunchKernel` and `cuLaunchKernelEx`, parameter marshalling, and translation to HIP runtime calls. For module loading and PTX compilation that precedes kernel execution, see [Module and Library Management](5.1). For stream synchronization after kernel execution, see [Memory and Stream Operations](5.3).

## Overview

Kernel execution in ZLUDA involves intercepting CUDA kernel launch APIs, validating launch configurations, and translating the request to HIP's `hipModuleLaunchKernel`. ZLUDA maintains internal representations of CUDA functions via the `Function` struct, which wraps the underlying HIP function handles.

**Sources:** [zluda/src/impl/function.rs:5-8](), [zluda/src/impl/function.rs:74-86]()

## Kernel Launch Entry Points

ZLUDA implements the standard CUDA Driver API launch functions. These functions are exposed via the `implemented!` and `implemented_in_function!` macros in `zluda/src/lib.rs`.

| Entry Point | Implementation | Purpose |
|------------|----------------|---------|
| `cuLaunchKernel` | [zluda/src/impl/function.rs:74-106]() | Standard kernel launch with explicit parameters |
| `cuLaunchKernelEx` | [zluda/src/impl/driver.rs:514-541]() | Extended launch with attribute configuration |

### Kernel Launch Flow

The following diagram illustrates the path from a CUDA application call to the actual HIP runtime execution.

```mermaid
sequenceDiagram
    participant App as "CUDA Application"
    participant Entry as "cuLaunchKernel<br/>(lib.rs)"
    participant Func as "function::launch_kernel<br/>(function.rs)"
    participant HIP as "hipModuleLaunchKernel<br/>(HIP Runtime)"
    participant GPU as "AMD GPU"

    App->>Entry: "cuLaunchKernel(f, gridDim, blockDim, args, ...)"
    Entry->>Entry: "Check initialized()<br/>[lib.rs:39-40]"
    Entry->>Entry: "FromCuda conversions<br/>[lib.rs:42]"
    Entry->>Func: "launch_kernel(f, grid_dim_x, grid_dim_y, ...)"
    Note over Func: "Validates extra params [function.rs:88]"
    Func->>HIP: "hipModuleLaunchKernel(f.base, ...)"
    HIP->>GPU: "Execute Kernel"
    GPU-->>HIP: "Async completion"
    HIP-->>Func: "hipError_t"
    Func-->>Entry: "Result<(), hipError_t>"
    Entry-->>App: "CUresult"
```

**Sources:** [zluda/src/impl/function.rs:74-106](), [zluda/src/lib.rs:32-47]()

## Launch Configuration and Parameters

### Standard Launch (cuLaunchKernel)

The `function::launch_kernel` implementation accepts the following parameters and maps them to the HIP equivalent:

```rust
pub(crate) fn launch_kernel(
    f: &Function,
    grid_dim_x: ::core::ffi::c_uint,
    grid_dim_y: ::core::ffi::c_uint,
    grid_dim_z: ::core::ffi::c_uint,
    block_dim_x: ::core::ffi::c_uint,
    block_dim_y: ::core::ffi::c_uint,
    block_dim_z: ::core::ffi::c_uint,
    shared_mem_bytes: ::core::ffi::c_uint,
    stream: hipStream_t,
    kernel_params: *mut *mut ::core::ffi::c_void,
    extra: *mut *mut ::core::ffi::c_void,
) -> hipError_t
```

**Key Implementation Details:**
*   **Extra Parameters:** ZLUDA currently does not support the `extra` parameter for constants or alternative argument passing. If `extra` is not null, it returns `hipError_t::ErrorNotSupported` [zluda/src/impl/function.rs:88-90]().
*   **HIP Delegation:** The function invokes `hipModuleLaunchKernel` using the `base` handle stored in the `Function` struct [zluda/src/impl/function.rs:92-104]().

**Sources:** [zluda/src/impl/function.rs:74-106]()

### Extended Launch (cuLaunchKernelEx)

The `driver::launch_kernel_ex` function handles the `CUlaunchConfig` structure, which allows for additional launch attributes.

```mermaid
graph TB
    subgraph "CUlaunchConfig Structure"
        Config["CUlaunchConfig"]
        GridDim["gridDimX/Y/Z"]
        BlockDim["blockDimX/Y/Z"]
        SharedMem["sharedMemBytes"]
        Stream["hStream"]
        Attrs["attrs[numAttrs]"]
    end
    
    subgraph "Attribute Processing"
        AttrCheck["Attribute Validation<br/>[driver.rs:521-526]"]
        OnlySupported["Only CU_LAUNCH_ATTRIBUTE_<br/>PROGRAMMATIC_STREAM_<br/>SERIALIZATION == 0"]
        Unsupported["Other attributes:<br/>ERROR_NOT_SUPPORTED"]
    end
    
    subgraph "Execution Path"
        ExtractParams["Extract dimensions<br/>from config"]
        CallLaunch["function::launch_kernel"]
    end
    
    Config --> GridDim
    Config --> BlockDim
    Config --> SharedMem
    Config --> Stream
    Config --> Attrs
    
    Attrs --> AttrCheck
    AttrCheck --> OnlySupported
    AttrCheck --> Unsupported
    
    OnlySupported --> ExtractParams
    ExtractParams --> CallLaunch
```

**Sources:** [zluda/src/impl/driver.rs:514-541]()

## Function and Kernel Attributes

ZLUDA provides mechanisms to query and set attributes for kernel functions, bridging CUDA's `CUfunction_attribute` to HIP's `hipFuncAttribute`.

### Attribute Querying (cuFuncGetAttribute)

The `function::get_attribute` implementation handles several special cases:
*   **PTX_VERSION:** Returns the `sm_version` associated with the function [zluda/src/impl/function.rs:48-51]().
*   **BINARY_VERSION:** Hardcoded to return 120 (CUDA 12.0) [zluda/src/impl/function.rs:52-55]().
*   **Cluster Attributes:** Returns 0 for unsupported NVIDIA-specific cluster attributes [zluda/src/impl/function.rs:56-64]().
*   **NUM_REGS:** Forwards to HIP but ensures a minimum value of 1 [zluda/src/impl/function.rs:68-70]().

### Attribute Setting (cuFuncSetAttribute)

The `function::set_attribute` implementation [zluda/src/impl/function.rs:108-121]() prevents modification of version attributes (PTX/Binary) and forwards other requests to `hipFuncSetAttribute`.

### Kernel vs Function Handles

In CUDA, `CUkernel` and `CUfunction` are often interchangeable. ZLUDA reflects this by implementing `FromCuda` for both types, allowing them to resolve to the same internal `Function` struct [zluda/src/impl/function.rs:10-40](). The `kernel.rs` module provides thin wrappers that delegate to the `function.rs` implementation [zluda/src/impl/kernel.rs:10-26]().

**Sources:** [zluda/src/impl/function.rs:42-72](), [zluda/src/impl/function.rs:108-121](), [zluda/src/impl/kernel.rs:1-27]()

## Function Handle Acquisition

Before a kernel can be launched, the application must obtain a handle from a loaded module. This is managed by the `Module` struct.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Mod as "Module (module.rs)"
    participant Cache as "ModuleMutable (HashMap)"
    participant HIP as "hipModuleGetFunction"
    
    App->>Mod: "get_function(name)"
    Mod->>Cache: "get_function(module, sm, name)"
    alt Function not in cache
        Cache->>HIP: "hipModuleGetFunction(&handle, ...)"
        HIP-->>Cache: "hipFunction_t"
        Cache->>Cache: "Insert Box<Function> into functions map"
    end
    Cache-->>Mod: "&Function"
    Mod-->>App: "Result<&Function>"
```

The `ModuleMutable` struct caches functions in an `FxHashMap<CString, Box<Function>>` to avoid repeated calls to the HIP runtime for the same kernel name [zluda/src/impl/module.rs:23-47]().

**Sources:** [zluda/src/impl/module.rs:23-47](), [zluda/src/impl/module.rs:72-78]()

## Error Handling

Kernel execution follows ZLUDA's standard error propagation pattern:
1.  **Initialization Check:** Every entry point checks if the global state is initialized [zluda/src/lib.rs:39-40]().
2.  **Type Conversion:** Handles are validated and converted using the `FromCuda` trait [zluda/src/lib.rs:42]().
3.  **HIP Call:** The internal implementation calls the HIP runtime and receives a `hipError_t`.
4.  **Result Conversion:** The `hipError_t` is automatically converted to a `CUresult` via ZLUDA's error mapping logic [zluda/src/impl/function.rs:105]().

**Sources:** [zluda/src/lib.rs:32-47](), [zluda/src/impl/function.rs:105]()

---

# Page: Library Emulation

# Library Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext/miopen-sys/src/lib.rs](ext/miopen-sys/src/lib.rs)
- [zluda_blas/Cargo.toml](zluda_blas/Cargo.toml)
- [zluda_blas/src/impl.rs](zluda_blas/src/impl.rs)
- [zluda_blas/src/lib.rs](zluda_blas/src/lib.rs)
- [zluda_blaslt/Cargo.toml](zluda_blaslt/Cargo.toml)
- [zluda_blaslt/src/impl.rs](zluda_blaslt/src/impl.rs)
- [zluda_blaslt/src/lib.rs](zluda_blaslt/src/lib.rs)
- [zluda_common/src/constants.rs](zluda_common/src/constants.rs)
- [zluda_dnn/Cargo.toml](zluda_dnn/Cargo.toml)
- [zluda_dnn/src/impl.rs](zluda_dnn/src/impl.rs)
- [zluda_dnn/src/lib.rs](zluda_dnn/src/lib.rs)
- [zluda_ml/src/impl_common.rs](zluda_ml/src/impl_common.rs)
- [zluda_ml/src/impl_unix.rs](zluda_ml/src/impl_unix.rs)
- [zluda_ml/src/impl_win.rs](zluda_ml/src/impl_win.rs)
- [zluda_ml/src/lib.rs](zluda_ml/src/lib.rs)
- [zluda_windows/src/lib.rs](zluda_windows/src/lib.rs)

</details>



This document describes ZLUDA's emulation layer for CUDA specialized libraries. ZLUDA provides drop-in replacements for cuBLAS, cuDNN, NVML, and other CUDA libraries by translating their API calls to equivalent ROCm library operations. For core CUDA driver API emulation, see [Core Runtime Implementation](#5). For library interception mechanisms, see [Library Redirection and Process Injection](#4.2).

## Overview

The library emulation layer consists of separate crates that implement CUDA library APIs:

| Library | Crate | ROCm Backend | Purpose |
|---------|-------|--------------|---------|
| cuBLAS | `zluda_blas` | rocBLAS | Linear algebra operations |
| cuBLASLt | `zluda_blaslt` | hipBLASLt | Low-level matrix multiplication |
| cuDNN | `zluda_dnn` | MIOpen | Deep learning primitives |
| NVML | `zluda_ml` | ROCm SMI / Windows APIs | Device management and monitoring |
| cuFFT | `zluda_fft` | rocFFT | Fast Fourier transforms |
| cuSPARSE | `zluda_sparse` | rocSPARSE | Sparse matrix operations |

All library emulation crates share common infrastructure provided by `zluda_common`, including handle management, type conversions, and error handling patterns.

Sources: [zluda_blas/Cargo.toml:1-16](), [zluda_blaslt/Cargo.toml:1-15](), [zluda_dnn/Cargo.toml:1-15](), [zluda_ml/src/lib.rs:1-4]()

## Library Emulation Architecture

```mermaid
graph TB
    subgraph "CUDA Application"
        APP["Application Code"]
    end
    
    subgraph "ZLUDA Library Emulation Layer"
        BLAS["zluda_blas<br/>(cublas.dll / libcublas.so)"]
        BLASLT["zluda_blaslt<br/>(cublasLt.dll / libcublaslt.so)"]
        DNN["zluda_dnn<br/>(cudnn.dll / libcudnn.so)"]
        ML["zluda_ml<br/>(nvml.dll / libnvml.so)"]
        
        COMMON["zluda_common<br/>Shared Infrastructure"]
        
        BLAS --> COMMON
        BLASLT --> COMMON
        DNN --> COMMON
        ML --> COMMON
    end
    
    subgraph "ROCm Backend Systems"
        ROCBLAS["rocBLAS<br/>(RocblasVtable)"]
        HIPBLASLT["hipBLASLt<br/>(HipblasltVtable)"]
        MIOPEN["MIOpen<br/>(MIOpenVtable)"]
        OS_ML["OS Implementation<br/>(impl_win.rs / impl_unix.rs)"]
    end
    
    APP -->|"cuBLAS API"| BLAS
    APP -->|"cuBLASLt API"| BLASLT
    APP -->|"cuDNN API"| DNN
    APP -->|"NVML API"| ML
    
    BLAS -->|"dynamic load"| ROCBLAS
    BLASLT -->|"dynamic load"| HIPBLASLT
    DNN -->|"dynamic load"| MIOPEN
    ML --> OS_ML
```

Sources: [zluda_blas/src/lib.rs:81-109](), [zluda_blaslt/src/lib.rs:78-106](), [zluda_dnn/src/lib.rs:130-158](), [zluda_ml/src/lib.rs:1-4]()

## Common Infrastructure (zluda_common)

The `zluda_common` crate provides shared utilities for all library implementations. It defines core traits and types for handle management, type conversions, and error handling.

### ZludaObject Trait and Handle Wrapping

The `ZludaObject` trait enables runtime type and lifetime checking for opaque handles passed across the API boundary.

```mermaid
graph TB
    subgraph "Code Entity Space"
        ZO_TRAIT["ZludaObject Trait"]
        COOKIE_DEF["COOKIE: usize"]
        DROP_CHK["drop_checked()"]
        WRAP_FN["wrap()"]
    end

    subgraph "Library Implementations"
        BLAS_H["zluda_blas::Handle"]
        DNN_H["zluda_dnn::Context"]
        LT_H["zluda_blaslt::Handle"]
    end

    ZO_TRAIT --> BLAS_H
    ZO_TRAIT --> DNN_H
    ZO_TRAIT --> LT_H
    
    BLAS_H -.->|"COOKIE"| B_VAL["0x57c3fdb0fd72b08e"]
    DNN_H -.->|"COOKIE"| D_VAL["0x575f48767c76029a"]
    LT_H -.->|"COOKIE"| L_VAL["0xd1d9cb43416c9620"]
```

- **`ZludaObject` trait**: Defines the protocol for wrapping ROCm handles into CUDA-compatible opaque pointers. [zluda_blas/src/impl.rs:25-40](), [zluda_dnn/src/impl.rs:45-62]()
- **`from_cuda_object!`**: Macro to implement the `FromCuda` trait for handle types, enabling automatic validation when a CUDA application passes a handle back to ZLUDA. [zluda_blas/src/impl.rs:42-42](), [zluda_dnn/src/impl.rs:30-30]()

Sources: [zluda_blas/src/impl.rs:25-42](), [zluda_dnn/src/impl.rs:45-62](), [zluda_blaslt/src/impl.rs:24-32]()

## cuBLAS and cuBLASLt (Linear Algebra)

The `zluda_blas` and `zluda_blaslt` crates map CUDA linear algebra calls to ROCm's `rocBLAS` and `hipBLASLt`.

- **Handle Management**: cuBLAS handles are implemented as a `Handle` struct wrapping a `rocblas_handle`. [zluda_blas/src/impl.rs:19-23]()
- **cuBLASLt Integration**: `zluda_blas` handles contain an embedded `blas_lt` handle and its associated library to support applications that mix standard and "Light" BLAS operations. [zluda_blas/src/impl.rs:69-92]()
- **GEMM Operations**: Implements standard matrix multiplication such as `sgemm_v2` by forwarding to `rocblas_sgemm`. [zluda_blas/src/impl.rs:175-210]()

For details, see [cuBLAS and cuBLASLt (Linear Algebra)](#6.1).

Sources: [zluda_blas/src/impl.rs:19-92](), [zluda_blas/src/impl.rs:175-210](), [zluda_blaslt/src/impl.rs:14-22]()

## cuDNN (Deep Learning)

The `zluda_dnn` crate maps cuDNN v8/v9 APIs to AMD's `MIOpen` library.

- **Context and Stream Management**: The `Context` struct wraps a `miopenHandle_t` and manages an `AtomicPtr` to the associated HIP stream. [zluda_dnn/src/impl.rs:24-28]()
- **Algorithm Caching**: Includes a `SearchCache` to store optimized convolution solutions, reducing the overhead of repeated algorithm searches. [zluda_dnn/src/impl.rs:69-121]()
- **Beta Buffer Workaround**: MIOpen often lacks direct support for the `beta` parameter in operations; ZLUDA manages temporary buffers to emulate this behavior. [zluda_dnn/src/impl.rs:64-67]()

For details, see [cuDNN (Deep Learning)](#6.2).

Sources: [zluda_dnn/src/impl.rs:24-28](), [zluda_dnn/src/impl.rs:69-121]()

## NVML (Management Library)

The `zluda_ml` crate provides a subset of the NVIDIA Management Library.

- **Platform Specifics**: The implementation is split between `impl_win.rs` for Windows and `impl_unix.rs` for Linux. [zluda_ml/src/lib.rs:1-3]()
- **Common Logic**: `impl_common.rs` provides shared functionality like driver version reporting and compute capability queries. [zluda_ml/src/impl_common.rs:17-43]()
- **Device Queries**: Implements basic device enumeration and attribute retrieval, such as `nvmlDeviceGetCount_v2` and `nvmlDeviceGetMemoryInfo`. [zluda_ml/src/impl_win.rs:22-69]()

For details, see [NVML (Management Library)](#6.3).

Sources: [zluda_ml/src/lib.rs:1-4](), [zluda_ml/src/impl_common.rs:1-48](), [zluda_ml/src/impl_win.rs:1-77]()

## Other Libraries and Utilities

Additional CUDA libraries are emulated using their ROCm counterparts:
- **cuFFT**: Mapped to `rocFFT`.
- **cuSPARSE**: Mapped to `rocSPARSE`.

For details, see [Other Libraries (cuFFT, cuSPARSE, etc.)](#6.4).

### Error Handling and FFI Helpers

ZLUDA uses a consistent error handling pattern across all emulated libraries.
- **Normalization Macros**: Macros like `cublas_normalize_fn!` are used to wrap implementation calls, ensuring arguments are converted from CUDA types and results are returned as CUDA status codes. [zluda_blas/src/lib.rs:19-31]()
- **Unimplemented Stubs**: Functions not yet supported are generated with a standard stub that returns `ERROR_NOT_SUPPORTED`. [zluda_blas/src/impl.rs:44-52](), [zluda_ml/src/impl_common.rs:7-15]()

For details, see [Common Utilities and Error Handling](#6.5).

Sources: [zluda_blas/src/lib.rs:19-31](), [zluda_blas/src/impl.rs:44-52](), [zluda_ml/src/impl_common.rs:7-15]()

---

# Page: cuBLAS and cuBLASLt (Linear Algebra)

# cuBLAS and cuBLASLt (Linear Algebra)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda_macros/src/cublaslt.rs](cuda_macros/src/cublaslt.rs)
- [cuda_types/src/cublas.rs](cuda_types/src/cublas.rs)
- [cuda_types/src/cublaslt.rs](cuda_types/src/cublaslt.rs)
- [ext/hipblaslt-sys/.rustfmt.toml](ext/hipblaslt-sys/.rustfmt.toml)
- [ext/hipblaslt-sys/Cargo.toml](ext/hipblaslt-sys/Cargo.toml)
- [ext/hipblaslt-sys/build.rs](ext/hipblaslt-sys/build.rs)
- [ext/hipblaslt-sys/src/lib.rs](ext/hipblaslt-sys/src/lib.rs)
- [ext/rocm_smi-sys/.rustfmt.toml](ext/rocm_smi-sys/.rustfmt.toml)
- [format/src/format_generated_blaslt.rs](format/src/format_generated_blaslt.rs)
- [zluda_blas/Cargo.toml](zluda_blas/Cargo.toml)
- [zluda_blas/src/impl.rs](zluda_blas/src/impl.rs)
- [zluda_blas/src/lib.rs](zluda_blas/src/lib.rs)
- [zluda_blas/src/tests.rs](zluda_blas/src/tests.rs)
- [zluda_blaslt/Cargo.toml](zluda_blaslt/Cargo.toml)
- [zluda_blaslt/src/impl.rs](zluda_blaslt/src/impl.rs)
- [zluda_blaslt/src/lib.rs](zluda_blaslt/src/lib.rs)
- [zluda_windows/src/lib.rs](zluda_windows/src/lib.rs)

</details>



This document describes ZLUDA's implementation of NVIDIA's **cuBLAS** (CUDA Basic Linear Algebra Subprograms) and **cuBLASLt** (lightweight BLAS) libraries. These implementations provide a compatibility layer that translates cuBLAS API calls to AMD's rocBLAS and hipBLASLt, enabling CUDA applications using linear algebra operations to run on AMD GPUs.

## System Overview

The ZLUDA cuBLAS implementation intercepts calls to the cuBLAS API and translates them to equivalent rocBLAS operations. The library is built as `cublas.so` (Linux) or `cublas64_11.dll`/`cublas64_12.dll`/`cublas64_13.dll` (Windows) and replaces the NVIDIA cuBLAS library at runtime.

### Natural Language to Code Entity Mapping (cuBLAS)

The following diagram bridges the high-level cuBLAS concepts to the specific ZLUDA code entities that implement them.

```mermaid
graph TB
    subgraph "Application Space"
        AppCall["cublasSgemm_v2()"]
    end

    subgraph "ZLUDA Code Space (zluda_blas)"
        Entry["lib.rs<br/>implemented! macro"]
        Impl["impl.rs<br/>sgemm_v2()"]
        HandleObj["impl.rs<br/>Handle struct"]
        VTable["lib.rs<br/>RocblasVtable"]
    end

    subgraph "ROCm Backend Space"
        RocHandle["rocblas_handle"]
        RocSgemm["rocblas_sgemm()"]
    end

    AppCall -- "Intercepted by" --> Entry
    Entry -- "Calls" --> Impl
    Impl -- "Uses" --> HandleObj
    HandleObj -- "Wraps" --> RocHandle
    Impl -- "Invokes via VTable" --> RocSgemm
    VTable -- "Loads" --> RocSgemm
```
**Sources:** [zluda_blas/src/lib.rs:19-30](), [zluda_blas/src/impl.rs:175-210](), [zluda_blas/src/impl.rs:18-23](), [zluda_blas/src/lib.rs:84-108]()

## Handle Management

The cuBLAS handle is the central object for all cuBLAS operations. ZLUDA wraps the rocBLAS handle using the `ZludaObject` pattern for type-safe, validated handle management.

### The Handle Structure
The `Handle` struct in `zluda_blas` is `repr(C)` to ensure compatibility when passed between different ZLUDA crates (like `zluda_blaslt`). It maintains an internal `rocblas_handle` and an embedded `cublasLt` handle for interoperability.

```rust
#[repr(C)]
pub struct Handle {
    blas_lt: usize,
    blas_lt_library: Library,
    rocm_handle: rocblas_handle,
}
```
**Sources:** [zluda_blas/src/impl.rs:18-23]()

### Handle Creation and Destruction
- **`create_v2`**: Initializes a new handle. It dynamically loads the `cublasLt` library from the same directory as `cublas`, creates a `cublasLt` handle, and then creates a `rocblas_handle` via `rocblas_create_handle`. [zluda_blas/src/impl.rs:69-92]()
- **`drop_checked`**: Implements the `ZludaObject` trait logic. It attempts to destroy the embedded `cublasLt` handle by looking up `cublasLtDestroy` in its loaded library, then calls `rocblas_destroy_handle`. [zluda_blas/src/impl.rs:25-40]()

### Validation Pattern
ZLUDA uses a "Cookie" system to ensure that pointers passed from applications are valid ZLUDA-managed objects.
- **Cookie**: `constants::BLAS_HANDLE_COOKIE`. [zluda_blas/src/impl.rs:26-26]()
- **Trait Implementation**: `impl ZludaObject for Handle`. [zluda_blas/src/impl.rs:25-40]()

## cuBLASLt Implementation

cuBLASLt is NVIDIA's lightweight BLAS API. ZLUDA implements this in the `zluda_blaslt` crate, mapping it to AMD's `hipBLASLt`.

### Natural Language to Code Entity Mapping (cuBLASLt)

```mermaid
graph TB
    subgraph "Application Space"
        LtApp["cublasLtMatmul()"]
    end

    subgraph "ZLUDA Code Space (zluda_blaslt)"
        LtEntry["lib.rs<br/>implemented! macro"]
        LtImpl["impl.rs<br/>matmul()"]
        LtHandle["impl.rs<br/>Handle struct"]
        LtVTable["lib.rs<br/>HipblasltVtable"]
    end

    subgraph "ROCm Backend Space"
        HipLtHandle["hipblasLtHandle_t"]
        HipLtMatmul["hipblasLtMatmul()"]
    end

    LtApp -- "Intercepted" --> LtEntry
    LtEntry -- "Calls" --> LtImpl
    LtImpl -- "Uses" --> LtHandle
    LtHandle -- "Wraps" --> HipLtHandle
    LtImpl -- "Invokes" --> HipLtMatmul
    LtVTable -- "Loads" --> HipLtMatmul
```
**Sources:** [zluda_blaslt/src/lib.rs:17-29](), [zluda_blaslt/src/impl.rs:157-196](), [zluda_blaslt/src/impl.rs:14-16](), [zluda_blaslt/src/lib.rs:81-105]()

### Handle Interoperability
A unique challenge in ZLUDA is that `cublasLt` functions can be called with handles created by `cublasCreate`. ZLUDA handles this via a fallback mechanism in the `FromCuda` implementation for `&Handle` in `zluda_blaslt`.

- **Direct Handle**: Tries to interpret the pointer as a `zluda_blaslt::Handle`. [zluda_blaslt/src/impl.rs:59-63]()
- **Fallback Handle**: If direct check fails, it interprets the pointer as a `zluda_blas::Handle` (aliased as `BlasHandle`) and extracts the embedded `blas_lt` handle. [zluda_blaslt/src/impl.rs:65-72]()

## GEMM Operations

GEMM (General Matrix Multiply) is the primary workload for these libraries.

### cuBLAS GEMM Mapping
ZLUDA implements several GEMM variants by mapping them to rocBLAS:

| CUDA Function | ZLUDA Implementation | ROCm Backend |
|---|---|---|
| `cublasSgemm_v2` | `sgemm_v2` | `rocblas_sgemm` |
| `cublasSgemmStridedBatched` | `sgemm_strided_batched` | `rocblas_sgemm_strided_batched` |
| `cublasGemmEx` | `gemm_ex` | `rocblas_gemm_ex` |

**Sources:** [zluda_blas/src/impl.rs:175-210](), [zluda_blas/src/impl.rs:130-173](), [zluda_blas/src/lib.rs:46-65]()

### cuBLASLt Matmul
The `cublasLtMatmul` operation is more complex as it involves semi-opaque descriptors for matrix layouts and algorithms. ZLUDA performs data transformation between CUDA's opaque structures and HIP's.

- **Algorithm Conversion**: `cuda_algo_from_hip` converts `hipblasLtMatmulAlgo_t` to `cublasLtMatmulAlgo_t` by packing data into the 8-u64 array. [zluda_blaslt/src/impl.rs:148-155]()
- **Matmul Execution**: The `matmul` function in `zluda_blaslt/src/impl.rs` forwards the descriptors and pointers to `hipblasLtMatmul`. [zluda_blaslt/src/impl.rs:157-196]()

## Dynamic Loading and VTables

ZLUDA avoids hard dependencies on ROCm libraries at compile time. Instead, it uses a VTable pattern to load ROCm symbols at runtime.

### rocBLAS VTable (zluda_blas)
On Windows, `zluda_windows::try_load_from_self_or_hip_with_message` is used to find `rocblas.dll`. Symbols are then loaded into the `RocblasVtable` struct.
**Sources:** [zluda_blas/src/lib.rs:81-108]()

### hipBLASLt VTable (zluda_blaslt)
Similarly, `zluda_blaslt` uses a `HipblasltVtable` to load `hipblaslt.dll` or `libhipblaslt.dll`.
**Sources:** [zluda_blaslt/src/lib.rs:78-107]()

## Status and Error Translation

Both crates provide functions to translate internal status codes to CUDA-compatible strings.

- **`get_status_string`**: If a ROCm library (like `rocblas.dll`) is missing on Windows, ZLUDA returns a specific error message directing the user to install the HIP SDK. [zluda_blas/src/impl.rs:110-115](), [zluda_blaslt/src/impl.rs:105-110]()
- **`get_status_name`**: Returns the standard CUDA string representation of the error (e.g., `"CUBLAS_STATUS_SUCCESS"`). [zluda_blas/src/impl.rs:94-108](), [zluda_blaslt/src/impl.rs:89-103]()

## Summary of Implementation Macros

The library uses several macros to reduce boilerplate for the hundreds of BLAS functions:

1.  **`unimplemented!`**: Generates a stub that returns `ERROR_NOT_SUPPORTED`. [zluda_blas/src/lib.rs:5-16]()
2.  **`implemented!`**: Generates a wrapper that uses `FromCuda` to convert arguments and calls the internal implementation. [zluda_blas/src/lib.rs:19-30]()
3.  **`implemented_and_always_succeeds!`**: For utility functions that don't return `cublasStatus_t`. [zluda_blas/src/lib.rs:33-44]()

**Sources:** [zluda_blas/src/lib.rs:1-73]()

---

# Page: cuDNN (Deep Learning)

# cuDNN (Deep Learning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda_types/src/cudnn8.rs](cuda_types/src/cudnn8.rs)
- [cuda_types/src/cudnn9.rs](cuda_types/src/cudnn9.rs)
- [ext/miopen-sys/.rustfmt.toml](ext/miopen-sys/.rustfmt.toml)
- [ext/miopen-sys/Cargo.toml](ext/miopen-sys/Cargo.toml)
- [ext/miopen-sys/build.rs](ext/miopen-sys/build.rs)
- [ext/miopen-sys/src/lib.rs](ext/miopen-sys/src/lib.rs)
- [zluda/src/os_win.rs](zluda/src/os_win.rs)
- [zluda_dnn/Cargo.toml](zluda_dnn/Cargo.toml)
- [zluda_dnn/src/impl.rs](zluda_dnn/src/impl.rs)
- [zluda_dnn/src/lib.rs](zluda_dnn/src/lib.rs)
- [zluda_dnn8/build.rs](zluda_dnn8/build.rs)
- [zluda_dnn8/src/lib.rs](zluda_dnn8/src/lib.rs)
- [zluda_dnn9/build.rs](zluda_dnn9/build.rs)
- [zluda_dnn9/src/lib.rs](zluda_dnn9/src/lib.rs)

</details>



## Purpose and Scope

This document describes the `zluda_dnn` library, which provides CUDA cuDNN (Deep Neural Network library) emulation on AMD GPUs by mapping cuDNN API calls to AMD's MIOpen library. The implementation supports both cuDNN version 8 and version 9 APIs, focusing primarily on convolution operations with solution search, caching, and temporary buffer management.

For information about other CUDA library emulations, see [cuBLAS and cuBLASLt (Linear Algebra)](#6.1) for linear algebra operations and [NVML (Management Library)](#6.3) for device management. For the core driver implementation, see [Core Runtime Implementation](#5).

## Architecture Overview

The `zluda_dnn` library sits between CUDA applications using cuDNN and AMD's MIOpen library. It intercepts cuDNN function calls, translates data types and parameters, manages algorithm caching, and handles MIOpen-specific workarounds.

```mermaid
graph TB
    APP["CUDA Application<br/>cuDNN API calls"]
    LIB["zluda_dnn Library<br/>cudnn.so / cudnn64_*.dll"]
    IMPL["impl.rs<br/>Core Implementation"]
    CACHE["ContextCache<br/>Algorithm & Buffer Caching"]
    CONV["Type Conversion<br/>FromCuda trait"]
    MIOPEN["MIOpen Library<br/>miopen-sys FFI"]
    GPU["AMD GPU Hardware"]
    
    APP -->|"cudnnCreate<br/>cudnnConvolutionForward"| LIB
    LIB -->|"Macro dispatch"| IMPL
    IMPL --> CACHE
    IMPL --> CONV
    CONV -->|"miopenConvolutionForward<br/>miopenFindSolutions"| MIOPEN
    CACHE -->|"Temporary buffers"| MIOPEN
    MIOPEN --> GPU
    
    style LIB fill:none
    style IMPL fill:none
    style CACHE fill:none
    style MIOPEN fill:none
```

**Architecture: zluda_dnn maps cuDNN to MIOpen with caching layer**

Sources: [zluda_dnn/src/lib.rs:1-122](), [zluda_dnn/src/impl.rs:17-43]()

## Module Organization

The library is organized into several key modules:

| Module | Purpose | Key Types |
|--------|---------|-----------|
| `zluda_dnn/src/lib.rs` | API surface with macro-generated function declarations | `MIOpenVtable` |
| `zluda_dnn/src/impl.rs` | Core implementation mapping cuDNN to MIOpen | `Context`, `ContextCache`, `SearchCache` |
| `zluda_dnn8/src/lib.rs` | cuDNN 8 unmanaged exports | `export_dnn8_unmangled!` macro |
| `zluda_dnn9/src/lib.rs` | cuDNN 9 unmanaged exports | `export_dnn9_unmangled!` macro |
| `zluda_common` | Shared utilities and type conversions | `FromCuda` trait, `ZludaObject` trait |

Sources: [zluda_dnn/src/lib.rs:1-10](), [zluda_dnn/Cargo.toml:1-15](), [zluda_dnn9/src/lib.rs:1-14]()

## Context Management

### Context Structure

The `Context` struct is the main handle object that wraps MIOpen's handle and maintains caching infrastructure:

```mermaid
graph TB
    CTX["Context<br/>ZludaObject"]
    BASE["base: miopenHandle_t<br/>MIOpen handle"]
    STRM["stream: AtomicPtr&lt;ihipStream_t&gt;"]
    WORKSPACE["search_workspace: Mutex&lt;ContextCache&gt;<br/>Thread-safe cache"]
    
    CTX --> BASE
    CTX --> STRM
    CTX --> WORKSPACE
    
    CACHE["ContextCache"]
    BUFALLOC["beta_buffer_cache<br/>TemporaryBufferAllocator"]
    ALGOCACHE["search_cache<br/>SearchCache"]
    
    WORKSPACE --> CACHE
    CACHE --> BUFALLOC
    CACHE --> ALGOCACHE
    
    BUFS["buffers: VecDeque&lt;BetaBuffer&gt;"]
    BUFALLOC --> BUFS
```

**Context Structure: Handle with algorithm and buffer caching**

The `Context` implements the `ZludaObject` trait for lifecycle management with cookie-based type checking (cookie value `0x575f48767c76029a`). It contains:
- `base`: The underlying `miopenHandle_t` from MIOpen. [zluda_dnn/src/impl.rs:25-25]()
- `stream`: An atomic pointer to the current HIP stream. [zluda_dnn/src/impl.rs:26-26]()
- `search_workspace`: A mutex-protected cache for solutions and temporary buffers. [zluda_dnn/src/impl.rs:27-27]()

Sources: [zluda_dnn/src/impl.rs:24-46]()

### Context Lifecycle

Context creation and destruction follow the standard cuDNN pattern:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as cudnnCreate
    participant Impl as impl::create
    participant MIO as miopenCreate
    participant Obj as Context::new
    
    App->>API: cudnnCreate(&handle)
    API->>Impl: create(&mut handle)
    Impl->>MIO: miopenCreate(&mut miopen_handle)
    MIO-->>Impl: Success
    Impl->>Obj: Context::new(miopen_handle)
    Obj-->>App: cudnnHandle_t
```

**Context Lifecycle: Creation flow from cuDNN to MIOpen**

The `create` function at [zluda_dnn/src/impl.rs:214-219]() creates a MIOpen handle and wraps it in a `Context` object. The `destroy` function at [zluda_dnn/src/impl.rs:221-224]() uses `zluda_common::drop_checked` to safely destroy the context and free resources.

Sources: [zluda_dnn/src/impl.rs:214-224](), [zluda_dnn/src/impl.rs:51-62]()

## Descriptor Management

zluda_dnn manages three types of descriptors, all mapped to MIOpen equivalents:

### Descriptor Type Mapping

| cuDNN Type | MIOpen Type | Purpose |
|------------|-------------|---------|
| `cudnnTensorDescriptor_t` | `miopenTensorDescriptor_t` | Input/output tensor layout and type |
| `cudnnFilterDescriptor_t` | `miopenTensorDescriptor_t` | Convolution filter/weights layout |
| `cudnnConvolutionDescriptor_t` | `miopenConvolutionDescriptor_t` | Convolution operation parameters |

The type transmutation is handled via the `FromCuda` trait:
- `cudnn9::cudnnTensorDescriptor_t` => `miopenTensorDescriptor_t`
- `cudnn9::cudnnFilterDescriptor_t` => `miopenTensorDescriptor_t`
- `cudnn9::cudnnConvolutionDescriptor_t` => `miopenConvolutionDescriptor_t`

Sources: [zluda_dnn/src/impl.rs:226-268](), [zluda_dnn/src/lib.rs:45-54]()

### Tensor and Filter Descriptors

Tensor descriptors specify the layout, data type, and dimensions of tensors. The `set_tensor4d_descriptor` function at [zluda_dnn/src/impl.rs:238-256]() handles the conversion:
- Maps `cudnnTensorFormat_t` to `miopenTensorLayout_t`.
- Maps `cudnnDataType_t` to `miopenDataType_t`.
- Uses `miopenSetNdTensorDescriptorWithLayout` which expects NCHW dimension order regardless of actual layout.

Filter descriptors use the same underlying MIOpen tensor descriptor type with identical setup via `set_filter4d_descriptor` at [zluda_dnn/src/impl.rs:258-268]().

Sources: [zluda_dnn/src/impl.rs:226-268]()

### Convolution Descriptors

Convolution descriptors specify padding, stride, dilation, and convolution mode. The `set_convolution2d_descriptor` function at [zluda_dnn/src/impl.rs:276-288]() maps parameters directly to `miopenInitConvolutionDescriptor`.

The math type setting via `set_convolution_math_type` at [zluda_dnn/src/impl.rs:290-296]() is a no-op since MIOpen does not have an equivalent configuration.

Sources: [zluda_dnn/src/impl.rs:270-296]()

## Algorithm Selection and Caching

### Algorithm Search Flow

Algorithm selection is a critical performance optimization. cuDNN applications request the best algorithm for a convolution operation, which zluda_dnn caches to avoid repeated searches:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as cudnnGetConvolutionForwardAlgorithm_v7
    participant Get as get_or_search_convolution_forward_algorithm
    participant Cache as SearchCache
    participant MIO as miopenFindSolutions
    
    App->>API: Request algorithm
    API->>Get: Check cache
    Get->>Cache: get_or_insert(...)
    
    alt Cache Hit
        Cache-->>Get: Cached SolutionWithProperties
    else Cache Miss
        Cache->>MIO: miopenFindSolutions
        MIO-->>Cache: solutions_count
        Cache-->>Cache: remove_duplicates(solutions)
        Cache-->>Get: New SolutionWithProperties
    end
    
    Get-->>App: cudnnConvolutionFwdAlgoPerf_t
```

**Algorithm Selection: Cache-first search with MIOpen fallback**

Sources: [zluda_dnn/src/impl.rs:112-172](), [zluda_dnn/src/impl.rs:298-359]()

### Cache Key Structure

The algorithm cache uses `ConvolutionOpCacheKey` as the key, which comprises:

```mermaid
graph LR
    KEY["ConvolutionOpCacheKey"]
    DIR["direction: miopenProblemDirection_t"]
    X["x: TensorCacheKey"]
    W["w: TensorCacheKey"]
    CONV["conv: ConvolutionDescriptorCacheKey"]
    Y["y: TensorCacheKey"]
    
    KEY --> DIR
    KEY --> X
    KEY --> W
    KEY --> CONV
    KEY --> Y
    
    TKEY["TensorCacheKey"]
    DT["data_type: miopenDataType_t"]
    DIMS["dimensions: [i32; 5]"]
    STRIDES["strides: [i32; 5]"]
    
    X -.-> TKEY
    TKEY --> DT
    TKEY --> DIMS
    TKEY --> STRIDES
```

**Cache Key Composition: Unique identifier for convolution configuration**

The cache key implements `Hash` and `Eq` to enable efficient lookup in the `FxHashMap`. [zluda_dnn/src/impl.rs:206-212]().

Sources: [zluda_dnn/src/impl.rs:418-512]()

### Algorithm Search Implementation

The `SearchCache::get_or_insert` function at [zluda_dnn/src/impl.rs:112-172]() performs the actual search:
1. Creates a `miopenProblem_t` using `miopenCreateConvProblem`.
2. Sets tensor descriptors for X, W, and Y arguments.
3. Calls `miopenFindSolutions` to benchmark algorithms.
4. Returns the best performing solutions, filtered for duplicates via `remove_duplicates`. [zluda_dnn/src/impl.rs:175-195]()

Sources: [zluda_dnn/src/impl.rs:107-196]()

## Temporary Buffer Management

### Buffer Allocation Strategy

MIOpen requires workarounds for operations with non-zero beta values in convolution operations. The `TemporaryBufferAllocator` manages a pool of reusable device buffers tracked by HIP events.

```mermaid
graph TB
    ALLOC["TemporaryBufferAllocator"]
    QUEUE["buffers: VecDeque&lt;BetaBuffer&gt;"]
    
    ALLOC --> QUEUE
    
    B1["BetaBuffer #1<br/>size: usize<br/>data: *mut c_void<br/>free: Some(hipEvent_t)"]
    
    QUEUE --> B1
```

**Buffer Pool: Event-tracked reusable device memory**

Each `BetaBuffer` contains:
- `size`: Buffer capacity in bytes.
- `data`: Device memory pointer from `hipMalloc`.
- `free`: Optional `hipEvent_t` indicating when buffer becomes available.

Sources: [zluda_dnn/src/impl.rs:66-189]()

### Asynchronous Buffer Usage

The `with_async_buffer` method at [zluda_dnn/src/impl.rs:130-156]() enables asynchronous buffer operations:
1. Acquires a buffer via scavenging or new allocation.
2. Creates a `hipEvent_t` for synchronization.
3. Executes a closure with the buffer pointer.
4. Records the event on the stream and returns the buffer to the pool.

Sources: [zluda_dnn/src/impl.rs:130-156]()

## Convolution Operations

### Convolution Forward Execution

The `convolution_forward` function at [zluda_dnn/src/impl.rs:563-653]() implements the main convolution operation with special handling for non-zero beta values:

```mermaid
sequenceDiagram
    participant App as Application
    participant Fwd as convolution_forward
    participant Algo as get_or_search_convolution_forward_algorithm
    participant Buf as TemporaryBufferAllocator
    participant MIO as miopenConvolutionForward
    participant Op as miopenOpTensor
    
    App->>Fwd: Execute convolution
    Fwd->>Algo: Get cached algorithm
    Algo-->>Fwd: Algorithm + workspace size
    
    alt beta == 0
        Fwd->>MIO: miopenConvolutionForward(beta=0)
        MIO-->>App: Result
    else beta != 0
        Fwd->>Buf: with_async_buffer(y_size)
        Buf->>MIO: hipMemcpyDtoDAsync(y -> temp)
        Buf->>MIO: miopenConvolutionForward(beta=0)
        Buf->>Op: miopenOpTensor(temp + result)
        Op-->>App: Result with beta applied
    end
```

**Convolution Forward: Beta handling via temporary buffer**

Sources: [zluda_dnn/src/impl.rs:563-653]()

### Beta Value Handling

MIOpen does not properly support non-zero beta in `miopenConvolutionForward`, requiring a workaround at [zluda_dnn/src/impl.rs:578-652]():
1. **Beta == 0 case** (lines 650-652): Direct call to `miopenConvolutionForward` with `beta=0`.
2. **Beta != 0 case** (lines 629-649):
   - Save original output buffer `y` to a temporary buffer.
   - Execute convolution with `beta=0`.
   - Use `miopenOpTensor` to add: `result = beta * saved_y + 1.0 * result`.

Sources: [zluda_dnn/src/impl.rs:563-653]()

## Multi-version Support

### cuDNN 8 and cuDNN 9 Compatibility

zluda_dnn supports both cuDNN 8 and cuDNN 9 APIs through versioned submodules:

```mermaid
graph TB
    APP8["cuDNN 8 Application"]
    APP9["cuDNN 9 Application"]
    
    MOD8["dnn8 module<br/>zluda_dnn/src/lib.rs::dnn8"]
    MOD9["dnn9 module<br/>zluda_dnn/src/lib.rs::dnn9"]
    
    IMPL8["impl::dnn8"]
    IMPL9["impl::dnn9"]
    
    COMMON["Common Implementation<br/>impl.rs functions"]
    
    APP8 --> MOD8
    APP9 --> MOD9
    
    MOD8 --> IMPL8
    MOD9 --> IMPL9
    
    IMPL8 --> COMMON
    IMPL9 --> COMMON
```

**Multi-version Support: Shared implementation with version-specific adapters**

The library exports both `dnn8` and `dnn9` modules defined at [zluda_dnn/src/lib.rs:55-77]() using the `dual_function_declarations!` macro.

Sources: [zluda_dnn/src/lib.rs:55-122]()

### Version-Specific Adaptations

**cuDNN 8 specific** (`impl::dnn8` at [zluda_dnn/src/impl.rs:669-870]()):
- `get_error_string`: Converts status codes between cuDNN 8 and 9 formats.
- `get_convolution_forward_algorithm_v7`: Adapts algorithm result structure.
- Status code bidirectional conversion via `status8_to_9` and `status9_to_8`.

**cuDNN 9 specific** (`impl::dnn9` at [zluda_dnn/src/impl.rs:872-1027]()):
- `get_error_string`: Returns error message strings for cuDNN 9 error codes.

Sources: [zluda_dnn/src/impl.rs:669-1027]()

## Error Handling

### Error Code Mapping

zluda_dnn uses the `CudaErrorType` trait to map between MIOpen and cuDNN error codes. The `?` operator automatically converts MIOpen errors to cuDNN errors through the `FromCuda` conversion layer. [zluda_dnn/src/impl.rs:191-199]().

### Unimplemented Functions

Functions not yet implemented return appropriate error codes via the `unimplemented` function at [zluda_dnn/src/impl.rs:191-199]():
- **Debug builds**: Panics with `unimplemented!()` for immediate feedback.
- **Release builds**: Returns `cudnnStatus_t::ERROR_NOT_SUPPORTED`.

Sources: [zluda_dnn/src/impl.rs:191-199]()

---

# Page: NVML (Management Library)

# NVML (Management Library)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [cuda_macros/src/nvml.rs](cuda_macros/src/nvml.rs)
- [ext/rocm_smi-sys/src/lib.rs](ext/rocm_smi-sys/src/lib.rs)
- [format/src/format_generated_nvml.rs](format/src/format_generated_nvml.rs)
- [zluda/src/os_unix.rs](zluda/src/os_unix.rs)
- [zluda_common/src/constants.rs](zluda_common/src/constants.rs)
- [zluda_ml/Cargo.toml](zluda_ml/Cargo.toml)
- [zluda_ml/src/impl_common.rs](zluda_ml/src/impl_common.rs)
- [zluda_ml/src/impl_unix.rs](zluda_ml/src/impl_unix.rs)
- [zluda_ml/src/impl_win.rs](zluda_ml/src/impl_win.rs)
- [zluda_ml/src/lib.rs](zluda_ml/src/lib.rs)

</details>



The `zluda_ml` crate provides NVML (NVIDIA Management Library) compatibility by emulating device monitoring and management APIs. This library enables CUDA applications that query GPU information, driver versions, and system status to function on AMD hardware. The implementation uses a platform-specific approach: on Linux, it maps calls to the `rocm_smi-sys` library, while on Windows, most functions remain unimplemented stubs.

## Architecture Overview

The `zluda_ml` crate translates NVML API calls into ROCm SMI (System Management Interface) equivalents on Unix platforms. It uses the `rocm_smi-sys` FFI bindings to access AMD GPU management functionality directly.

**NVML to ROCm SMI Architecture**

```mermaid
graph TB
    subgraph "CUDA Application"
        App["Application Code"]
        NVMLCalls["NVML API Calls<br/>nvmlInit_v2()<br/>nvmlDeviceGetMemoryInfo()"]
    end
    
    subgraph "zluda_ml Crate"
        LibNVML["nvml.dll / libnvidia-ml.so.1"]
        Common["impl_common.rs<br/>(Driver Version, Capability)"]
        UnixImpl["impl_unix.rs<br/>(ROCm-SMI Mapping)"]
        WinImpl["impl_win.rs<br/>(Stubs)"]
    end
    
    subgraph "ROCm Backend (Unix)"
        RocmSMISys["rocm_smi-sys<br/>(FFI bindings)"]
        RocmSMI["librocm_smi64.so"]
    end
    
    subgraph "Hardware Layer"
        GPU["AMD GPU Device"]
    end
    
    App --> NVMLCalls
    NVMLCalls --> LibNVML
    LibNVML --> Common
    LibNVML -- "cfg(unix)" --> UnixImpl
    LibNVML -- "cfg(windows)" --> WinImpl
    UnixImpl --> RocmSMISys
    RocmSMISys --> RocmSMI
    RocmSMI --> GPU
```

Sources: [zluda_ml/src/lib.rs:1-4](), [zluda_ml/Cargo.toml:16-17](), [zluda_ml/src/impl_unix.rs:26-44]()

## Device Management and Enumeration

Device handles in `zluda_ml` are managed via the `Device` struct, which implements the `ZludaObject` trait. This allows for safe wrapping and unwrapping of opaque `nvmlDevice_t` handles.

**Device Entity Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space"
        ZObj["trait ZludaObject"]
        DevStruct["struct Device { _index: u32 }"]
        Cookie["COOKIE: 0x79443851e7cee0d9"]
    end

    subgraph "NVML System Space"
        Handle["nvmlDevice_t<br/>(Opaque Pointer)"]
        GetCount["nvmlDeviceGetCount_v2"]
        GetHandle["nvmlDeviceGetHandleByIndex_v2"]
    end

    DevStruct -- "implements" --> ZObj
    DevStruct -- "associated with" --> Cookie
    DevStruct -- "wrapped into" --> Handle
    Handle -- "returned by" --> GetHandle
    GetCount -- "returns monitor count" --> Handle
```

On Unix, `nvmlDeviceGetCount_v2` calls `rsmi_num_monitor_devices` to determine the number of available AMD GPUs [zluda_ml/src/impl_unix.rs:42-44](). Handles are retrieved by index [zluda_ml/src/impl_unix.rs:145-151]() or by parsing PCI Bus IDs.

### PCI Bus ID Parsing
ZLUDA implements a custom parser for PCI Bus IDs (e.g., `0000:01:00.0`) to match NVML requests with ROCm devices. The `parse_pci_bus_id` function handles various formats (with or without domain/function) [zluda_ml/src/impl_unix.rs:81-110](). Once parsed, the ID is converted to a `bdfid` and compared against devices reported by `rsmi_dev_pci_id_get` [zluda_ml/src/impl_unix.rs:46-63]().

Sources: [zluda_ml/src/impl_unix.rs:9-24](), [zluda_ml/src/impl_unix.rs:46-63](), [zluda_ml/src/impl_unix.rs:145-151]()

## Memory and System Information

`zluda_ml` provides critical system information that applications use to verify compatibility and resource availability.

### Memory Info (Unix)
The `device_get_memory_info` function queries ROCm-SMI for VRAM statistics. It maps `RSMI_MEM_TYPE_VRAM` to the NVML memory structure, calculating free memory as the difference between total and used bytes [zluda_ml/src/impl_unix.rs:162-188]().

### Compute Capability and Driver Version
Common implementations shared across platforms include:
*   **Driver Version**: Returns a hardcoded version string (currently `"550.77"`) to satisfy application requirements [zluda_ml/src/impl_common.rs:5-32]().
*   **Compute Capability**: Returns a value (defaulting to 8.8) which can be overridden via `ZLUDA_CC` or `ZLUDA_SM` environment variables [zluda_common/src/constants.rs:7-18]().
*   **Device Name**: Queries the ROCm device name and appends the ` [ZLUDA]` suffix [zluda_ml/src/impl_unix.rs:190-198]().

Sources: [zluda_ml/src/impl_unix.rs:162-188](), [zluda_ml/src/impl_common.rs:17-43](), [zluda_common/src/constants.rs:7-18]()

## Implementation Status and Stub System

The library uses a macro-based system defined in `zluda_ml/src/lib.rs` to categorize functions into `implemented_fn`, `unimplemented_fn`, and `implemented_in_common` [zluda_ml/src/lib.rs:6-77]().

| Category | Behavior | Key Functions |
| :--- | :--- | :--- |
| **Implemented** | Full logic in `impl_unix.rs` or `impl_win.rs` | `nvmlInit`, `nvmlDeviceGetMemoryInfo`, `nvmlDeviceGetHandleByIndex` |
| **Common** | Shared logic in `impl_common.rs` | `nvmlDeviceGetCudaComputeCapability` |
| **Unimplemented** | Returns error or panics in debug | `nvmlDeviceGetPowerUsage`, `nvmlDeviceGetTemperature` |

### Error Handling
In debug builds, calling an `unimplemented_fn` will trigger a panic [zluda_ml/src/impl_common.rs:7-10](). In release builds, it returns `NVML_ERROR_NOT_SUPPORTED` [zluda_ml/src/impl_common.rs:12-15]().

Sources: [zluda_ml/src/lib.rs:57-77](), [zluda_ml/src/impl_common.rs:7-15]()

## ROCm SMI FFI Bindings

The `rocm_smi-sys` crate (located in `ext/rocm_smi-sys`) provides the low-level FFI interface to the AMD ROCm SMI library. It includes definitions for:
*   **Initialization**: `rsmi_init` and `rsmi_shut_down` [zluda_ml/src/impl_unix.rs:26-40]().
*   **Performance Levels**: `rsmi_dev_perf_level_t` [ext/rocm_smi-sys/src/lib.rs:43-114]().
*   **Memory Metrics**: `rsmi_dev_memory_total_get` and `rsmi_dev_memory_usage_get` [zluda_ml/src/impl_unix.rs:168-179]().

Sources: [ext/rocm_smi-sys/src/lib.rs:1-114](), [zluda_ml/src/impl_unix.rs:26-40](), [zluda_ml/src/impl_unix.rs:168-179]()

---

# Page: Other Libraries (cuFFT, cuSPARSE, etc.)

# Other Libraries (cuFFT, cuSPARSE, etc.)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda_macros/src/lib.rs](cuda_macros/src/lib.rs)
- [ext/rocsparse-sys/.rustfmt.toml](ext/rocsparse-sys/.rustfmt.toml)
- [ext/rocsparse-sys/Cargo.toml](ext/rocsparse-sys/Cargo.toml)
- [ext/rocsparse-sys/build.rs](ext/rocsparse-sys/build.rs)
- [ext/rocsparse-sys/src/lib.rs](ext/rocsparse-sys/src/lib.rs)
- [zluda_fft/src/lib.rs](zluda_fft/src/lib.rs)
- [zluda_sparse/Cargo.toml](zluda_sparse/Cargo.toml)
- [zluda_sparse/build.rs](zluda_sparse/build.rs)
- [zluda_sparse/src/impl.rs](zluda_sparse/src/impl.rs)
- [zluda_sparse/src/lib.rs](zluda_sparse/src/lib.rs)

</details>



## Purpose and Scope

This document describes ZLUDA's support infrastructure for CUDA's Fast Fourier Transform library (cuFFT) and sparse matrix operations library (cuSPARSE). These libraries are implemented as drop-in replacements that map CUDA API calls to their respective ROCm equivalents: **rocFFT** and **rocSPARSE**.

The implementation utilizes ZLUDA's common library emulation patterns: automated binding generation, VTable-based dispatch for OS abstraction, and error type normalization.

## Workspace Organization

The library emulation system includes specific crates for FFT and sparse operations, linked to their ROCm backend counterparts via system-specific FFI crates.

```mermaid
graph TB
    subgraph "ZLUDA Implementation"
        ZLUDA_FFT["zluda_fft"]
        ZLUDA_SPARSE["zluda_sparse"]
    end
    
    subgraph "ROCm Backend (FFI)"
        ROCFFT_SYS["rocfft-sys<br/>(ext/rocfft-sys)"]
        ROCSPARSE_SYS["rocsparse-sys<br/>(ext/rocsparse-sys)"]
    end
    
    subgraph "Support Crates"
        CUDA_MACROS["cuda_macros"]
        CUDA_TYPES["cuda_types"]
        ZLUDA_COMMON["zluda_common"]
        ZLUDA_WINDOWS["zluda_windows"]
    end

    ZLUDA_FFT --> CUDA_MACROS
    ZLUDA_FFT --> ZLUDA_COMMON
    
    ZLUDA_SPARSE --> CUDA_MACROS
    ZLUDA_SPARSE --> CUDA_TYPES
    ZLUDA_SPARSE --> ROCSPARSE_SYS
    ZLUDA_SPARSE --> ZLUDA_COMMON
    
    ZLUDA_SPARSE -- "Windows Only" --> ZLUDA_WINDOWS
```

| Crate | Purpose | Mapping |
|-------|---------|---------|
| `zluda_fft` | cuFFT implementation | cuFFT → rocFFT |
| `zluda_sparse` | cuSPARSE implementation | cuSPARSE → rocSPARSE |
| `rocsparse-sys` | Raw FFI for rocSPARSE | Bindings to `rocsparse.dll`/`librocsparse.so` |

Sources: [zluda_sparse/Cargo.toml:8-14](), [zluda_sparse/Cargo.toml:21-22](), [ext/rocsparse-sys/Cargo.toml:1-11]()

## cuSPARSE Implementation Details

The `zluda_sparse` crate provides the emulation layer for sparse matrix operations. It uses a VTable approach to handle the differences between Windows (dynamic loading) and Linux (direct linking) environments.

### Code Entity Mapping

The following diagram bridges the CUDA API names to the internal ZLUDA implementation entities and the underlying ROCm functions.

```mermaid
graph LR
    subgraph "CUDA API Space"
        CUSPARSE_CREATE["cusparseCreate"]
        CUSPARSE_SPMM["cusparseSpMM"]
        CUSPARSE_ERR["cusparseGetErrorString"]
    end

    subgraph "ZLUDA Implementation (zluda_sparse)"
        IMPL_CREATE["crate::impl::create"]
        IMPL_SPMM["crate::impl::sp_m_m"]
        VTABLE["RocsparseVtable"]
        NORM_MACRO["cusparse_normalize_fn!"]
    end

    subgraph "ROCm Space (rocsparse-sys)"
        ROC_CREATE["rocsparse_create_handle"]
        ROC_SPMM["rocsparse_spmm"]
    end

    CUSPARSE_CREATE --> NORM_MACRO
    NORM_MACRO --> IMPL_CREATE
    IMPL_CREATE --> VTABLE
    VTABLE --> ROC_CREATE

    CUSPARSE_SPMM --> IMPL_SPMM
    IMPL_SPMM --> ROC_SPMM
```

Sources: [zluda_sparse/src/lib.rs:75-87](), [zluda_sparse/src/impl.rs:92-94](), [zluda_sparse/src/impl.rs:222-243]()

### OS Abstraction: RocsparseVtable

Because ROCm libraries are often not in the standard system path on Windows, ZLUDA uses a VTable to dynamically load `rocsparse.dll`.

- **Windows**: The `RocsparseVtable` struct uses `zluda_windows::try_load_from_self_or_hip_with_message` to locate the ROCm binaries and `libloading` to resolve function pointers at runtime [zluda_sparse/src/lib.rs:94-126]().
- **Linux**: The VTable simply wraps direct calls to the `rocsparse-sys` functions, as the library is typically linked via `ld` [zluda_sparse/src/lib.rs:128-152]().

### Implementation Macros

ZLUDA uses four primary macros to define the exported cuSPARSE symbols:

1.  **`unimplemented!`**: Stubs out functions that return `CUSPARSE_STATUS_NOT_SUPPORTED` [zluda_sparse/src/lib.rs:3-15]().
2.  **`implemented!`**: Standard mapping that uses `FromCuda` to translate arguments and `cusparse_normalize_fn!` to wrap the internal implementation [zluda_sparse/src/lib.rs:17-29]().
3.  **`implemented_unmapped!`**: Used for functions like `cusparseGetErrorString` where no type conversion is needed [zluda_sparse/src/lib.rs:31-42]().
4.  **`implemented_no_error!`**: Used for getter functions (e.g., `cusparseGetMatType`) that return values directly rather than a status code [zluda_sparse/src/lib.rs:44-63]().

Sources: [zluda_sparse/src/lib.rs:65-88]()

## cuFFT Implementation Details

The `zluda_fft` crate follows a similar structure but is currently focused on providing the necessary function declarations for the ZLUDA ecosystem.

```mermaid
graph LR
    subgraph "zluda_fft/src/lib.rs"
        FFT_DECL["cuda_macros::cufft_function_declarations!"]
        FFT_UNIMPL["macro_rules! unimplemented"]
    end

    subgraph "cuda_macros/src/lib.rs"
        FFT_MACRO_DEF["cufft_function_declarations"]
        FFT_RS["cufft.rs (included)"]
    end

    FFT_DECL --> FFT_MACRO_DEF
    FFT_MACRO_DEF --> FFT_RS
```

The `zluda_fft` implementation currently stubs out the API using the `unimplemented!` macro, which routes all calls to `crate::impl::unimplemented()` [zluda_fft/src/lib.rs:3-18]().

Sources: [zluda_fft/src/lib.rs:1-18](), [cuda_macros/src/lib.rs:65-67]()

## Binding Generation Infrastructure

ZLUDA uses `cuda_macros` to maintain synchronization between CUDA headers and ROCm implementations. The `function_declarations` macro parses the included CUDA header definitions and generates the necessary boilerplate.

### Supported Library Declarations in `cuda_macros`

| Macro | Source Header | Target Crate |
|-------|---------------|--------------|
| `cufft_function_declarations` | `cufft.rs` | `zluda_fft` |
| `cusparse_function_declarations` | `cusparse.rs` | `zluda_sparse` |
| `rocsparse_function_declarations` | `rocsparse-sys/src/lib.rs` | `zluda_sparse` (VTable) |

Sources: [cuda_macros/src/lib.rs:21-22](), [cuda_macros/src/lib.rs:65-72](), [cuda_macros/src/lib.rs:90-92]()

### Normalization Pattern

The `cusparse_normalize_fn!` macro (and its FFT equivalent) is critical for handling the return type difference between CUDA (often returning an enum) and ZLUDA's internal Result-based error handling.

- **CUDA**: `cusparseStatus_t cusparseCreate(...)`
- **ZLUDA Internal**: `Result<(), cusparseError_t> create(...)`

The implementation in `zluda_sparse/src/impl.rs` maps `rocsparse_status` back to `cusparseStatus_t` via `FromCuda` or manual mapping in the case of error strings [zluda_sparse/src/impl.rs:23-54]().

## Summary of ROCm Mappings

### cuSPARSE to rocSPARSE

| CUDA Function | ROCm Function |
|---------------|---------------|
| `cusparseCreate` | `rocsparse_create_handle` |
| `cusparseDestroy` | `rocsparse_destroy_handle` |
| `cusparseCreateDnMat` | `rocsparse_create_dnmat_descr` |
| `cusparseSpMM` | `rocsparse_spmm` |
| `cusparseGetMatType` | `rocsparse_get_mat_type` |

Sources: [zluda_sparse/src/impl.rs:92-94](), [zluda_sparse/src/impl.rs:142-160](), [zluda_sparse/src/impl.rs:222-243]()

### cuFFT to rocFFT

The mapping infrastructure is defined in `cuda_macros`, but specific function-to-function mapping in `zluda_fft` is currently initialized as `unimplemented` in the provided source snippets, pending full backend integration [zluda_fft/src/lib.rs:17]().

---

# Page: Common Utilities and Error Handling

# Common Utilities and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_blas/Cargo.toml](zluda_blas/Cargo.toml)
- [zluda_blas/src/impl.rs](zluda_blas/src/impl.rs)
- [zluda_blas/src/lib.rs](zluda_blas/src/lib.rs)
- [zluda_blaslt/Cargo.toml](zluda_blaslt/Cargo.toml)
- [zluda_blaslt/src/impl.rs](zluda_blaslt/src/impl.rs)
- [zluda_blaslt/src/lib.rs](zluda_blaslt/src/lib.rs)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)
- [zluda_windows/src/lib.rs](zluda_windows/src/lib.rs)

</details>



This page documents the common utility functions and error handling patterns used across ZLUDA's library implementations. These utilities provide type-safe conversions between CUDA and ROCm types, runtime validation of opaque handles, and standardized error handling patterns. For information about the Dark API export tables and CUDA function binding generation, see [4.3 Dark API and Export Tables](). For library-specific implementations using these utilities, see [6. Library Emulation]().

## Error Type System

ZLUDA defines a unified error handling pattern through the `CudaErrorType` trait, which establishes common error codes across different CUDA libraries. Each library (cuBLAS, cuDNN, NVML, etc.) implements this trait to map its error types to standard error conditions.

### CudaErrorType Trait

The `CudaErrorType` trait requires implementors to define `INVALID_VALUE` and `NOT_SUPPORTED` error codes, which are the two most commonly needed error conditions when validating API inputs:

```mermaid
classDiagram
    class CudaErrorType {
        <<trait>>
        +INVALID_VALUE: Self
        +NOT_SUPPORTED: Self
    }
    
    class CUerror {
        +INVALID_VALUE
        +NOT_SUPPORTED
    }
    
    class cublasError_t {
        +INVALID_VALUE
        +NOT_SUPPORTED
    }
    
    class nvmlError_t {
        +INVALID_ARGUMENT
        +NOT_SUPPORTED
    }
    
    class rocblas_error {
        +invalid_value
        +not_implemented
    }
    
    class miopenError_t {
        +InvalidValue
        +NotImplemented
    }
    
    class cudnnError_t {
        +INVALID_VALUE
        +NOT_SUPPORTED
    }
    
    CudaErrorType <|.. CUerror
    CudaErrorType <|.. cublasError_t
    CudaErrorType <|.. nvmlError_t
    CudaErrorType <|.. rocblas_error
    CudaErrorType <|.. miopenError_t
    CudaErrorType <|.. cudnnError_t
```

Sources: [zluda_common/src/lib.rs:46-49](), [zluda_common/src/lib.rs:51-89]()

### Error Code Implementations

Each CUDA library error type implements the `CudaErrorType` trait with appropriate mappings. ROCm error types are also included to enable seamless conversions:

| Library | CUDA Type | ROCm Type | INVALID_VALUE | NOT_SUPPORTED |
|---------|-----------|-----------|---------------|---------------|
| Driver API | `CUerror` | - | `INVALID_VALUE` | `NOT_SUPPORTED` |
| cuBLAS | `cublasError_t` | `rocblas_error` | `INVALID_VALUE` | `NOT_SUPPORTED` |
| NVML | `nvmlError_t` | - | `INVALID_ARGUMENT` | `NOT_SUPPORTED` |
| cuDNN | `cudnnError_t` | `miopenError_t` | `INVALID_VALUE` | `NOT_SUPPORTED` |

Sources: [zluda_common/src/lib.rs:51-89]()

## Type Conversion System

The `FromCuda` trait provides type-safe conversions between CUDA and ROCm types, including pointer-to-reference conversions and enum translations. This trait is parameterized by the error type to enable library-specific error handling.

### FromCuda Trait

The `FromCuda` trait signature allows conversions with lifetime constraints and generic error types:

```rust
pub trait FromCuda<'a, T, E: CudaErrorType>: Sized {
    /// Tries to convert to this type.
    fn from_cuda(t: &'a T) -> Result<Self, E>;
}
```

**Conversion Categories:**

1. **No-op conversions** (`from_cuda_nop!` macro) - For simple types that pass through unchanged.
2. **Transmute conversions** (`from_cuda_transmute!` macro) - For types with identical memory layouts.
3. **Object conversions** (`from_cuda_object!` macro) - Specifically for `ZludaObject` handles.

Sources: [zluda_common/src/lib.rs:94-97](), [zluda_common/src/lib.rs:99-172]()

### Pointer-to-Reference Conversions

The `from_cuda_nop!` macro generates implementations that safely convert raw pointers to references with null checking:

```mermaid
graph LR
    subgraph "Generated Implementations"
        PtrToRef["*mut T → &mut T<br/>Null check via as_mut()"]
        ConstPtrToRef["*const T → &T<br/>Null check via as_ref()"]
        OptionalRef["*mut T → Option<&mut T><br/>Returns Ok(None) for null"]
    end
    
    NullPointer["null pointer"] -->|Returns| InvalidValueError["Err(E::INVALID_VALUE)"]
    ValidPointer["valid pointer"] -->|Returns| SafeReference["Ok(&T) or Ok(&mut T)"]
```

Sources: [zluda_common/src/lib.rs:108-131]()

### Enum and Primitive Conversions

`zluda_common` implements `FromCuda` for a wide variety of CUDA types, including `CUdevice_attribute`, `CUjit_option`, and various `cublas` enums, mapping them to their ROCm equivalents or internal representations.

Sources: [zluda_common/src/lib.rs:195-225]()

## Handle Validation System

ZLUDA's handle validation system prevents type confusion and use-after-free bugs by wrapping opaque handles with runtime type checking. This system uses the `ZludaObject` trait and `LiveCheck<T>` wrapper.

### ZludaObject Trait

Objects that cross the API boundary implement `ZludaObject` to gain automatic validation:

```mermaid
classDiagram
    class ZludaObject {
        <<trait>>
        +COOKIE: usize
        +LIVENESS_FAIL: Error
        +Error: CudaErrorType
        +CudaHandle: Sized
        +drop_checked(&mut self) Result~(), Error~
        +wrap(self) CudaHandle
    }
    
    class Handle {
        -rocm_handle: rocblas_handle
        +COOKIE: BLAS_HANDLE_COOKIE
        +Error: cublasError_t
        +CudaHandle: cublasHandle_t
        +drop_checked(&mut self) Result
    }
    
    ZludaObject <|.. Handle
    
    note for Handle "Each handle type has a unique<br/>random cookie for validation"
```

Sources: [zluda_common/src/lib.rs:755-791](), [zluda_blas/src/impl.rs:25-40]()

### LiveCheck Wrapper

`LiveCheck<T>` wraps a `ZludaObject` with a cookie header for runtime validation. When a CUDA handle is passed back to ZLUDA, it is cast to a `LiveCheck` pointer to verify the cookie.

```mermaid
graph TB
    subgraph "Memory Layout of LiveCheck&lt;T&gt;"
        Cookie["cookie: usize<br/>Value: T::COOKIE"]
        Data["data: MaybeUninit&lt;T&gt;<br/>The wrapped object"]
    end
    
    Cookie --> Data
    
    subgraph "Validation Logic in as_result()"
        AsResult["as_result(&self)"]
        CheckCookie{"cookie == T::COOKIE?"}
        ValidObject["Ok(&T)"]
        InvalidObject["Err(T::LIVENESS_FAIL)"]
    end
    
    AsResult --> CheckCookie
    CheckCookie -->|Yes| ValidObject
    CheckCookie -->|No| InvalidObject
```

Sources: [zluda_common/src/lib.rs:793-810](), [zluda_common/src/lib.rs:812-822]()

### Handle Lifecycle

The lifecycle of a handle (e.g., `cublasHandle_t`) involves wrapping the internal `ZludaObject` into a `LiveCheck` allocated on the heap.

1.  **Creation**: The internal object is created, wrapped via `Handle::wrap()`, which boxes it inside a `LiveCheck`.
2.  **Usage**: API calls receive the `CudaHandle` (a pointer). ZLUDA calls `zluda_common::as_ref(handle)` to get a `&LiveCheck`, then `as_result()` to validate the cookie and get the inner `&T`.
3.  **Destruction**: `zluda_common::drop_checked::<T>(handle)` is called. It validates the cookie, calls the object's `drop_checked` method, and then deallocates the box.

Sources: [zluda_common/src/lib.rs:850-868](), [zluda_blas/src/impl.rs:86-91](), [zluda_blas/src/impl.rs:212-214]()

## FFI Helper Functions

### String Utilities

The `append_suffix` function is used to modify strings returned to the application (like device names), appending a suffix while ensuring no buffer overflows occur.

Sources: [zluda_common/src/lib.rs:29-44]()

### Library Redirection (Windows)

On Windows, ZLUDA provides `zluda_windows` to handle the complexity of locating and loading the correct ROCm/HIP DLLs. It defines `LibraryInfo` for all major CUDA libraries (nvcuda, nvml, cublas, etc.) and provides `DllLookup` to map requested DLL names to ZLUDA implementations.

Sources: [zluda_windows/src/lib.rs:33-36](), [zluda_windows/src/lib.rs:198-207](), [zluda_windows/src/lib.rs:209-213]()

## Macro-Based API Implementation

ZLUDA uses macros to generate the boilerplate for FFI exports. These macros handle the `FromCuda` conversion for every argument and translate Rust `Result` back to CUDA error codes.

### `implemented!` Macro

The `implemented!` macro is used in the top-level crate (e.g., `zluda_blas/src/lib.rs`) to export functions. It uses `cuda_normalize_fn!` (or library equivalents) to call the internal implementation.

```rust
macro_rules! implemented {
    ($($abi:literal fn $fn_name:ident( $($arg_id:ident : $arg_type:ty),* ) -> $ret_type:ty;)*) => {
        $(
            pub unsafe extern $abi fn $fn_name ( $( $arg_id : $arg_type),* ) -> $ret_type {
                // 1. Normalize arguments using FromCuda
                // 2. Call internal implementation
                // 3. Return Ok(()) or Error
                cuda_macros::cublas_normalize_fn!( crate::r#impl::$fn_name ) ($(zluda_common::FromCuda::<_, cublasError_t>::from_cuda(&$arg_id)?),*)?;
                Ok(())
            }
        )*
    };
}
```

Sources: [zluda_blas/src/lib.rs:19-31](), [zluda/src/lib.rs:33-48]()

### Handle Fallback (cuBLASLt)

In some cases, like `cublasLt`, a handle might be either a direct `BlasLtHandle` or a standard `BlasHandle` containing an embedded `BlasLtHandle`. The `FromCuda` implementation for `&Handle` in `zluda_blaslt` handles this by attempting multiple `as_ref` checks.

Sources: [zluda_blaslt/src/impl.rs:57-73]()

## Summary of Key Entities

| Entity | Role | Source |
| :--- | :--- | :--- |
| `CudaErrorType` | Trait for defining standard error constants (`INVALID_VALUE`). | [zluda_common/src/lib.rs:46]() |
| `FromCuda` | Trait for type-safe conversion of FFI arguments. | [zluda_common/src/lib.rs:94]() |
| `ZludaObject` | Trait for objects that need runtime liveness/type validation. | [zluda_common/src/lib.rs:755]() |
| `LiveCheck<T>` | Container that stores a `COOKIE` alongside object `T`. | [zluda_common/src/lib.rs:793]() |
| `as_ref<T>` | Helper to convert a raw handle back to a `&LiveCheck<T>`. | [zluda_common/src/lib.rs:850]() |
| `implemented!` | Macro that generates FFI exports with automatic `FromCuda` calls. | [zluda/src/lib.rs:33]() |

Sources: [zluda_common/src/lib.rs:46-850](), [zluda/src/lib.rs:33]()

---

# Page: Binary Format Handling

# Binary Format Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda_types/src/dark_api.rs](cuda_types/src/dark_api.rs)
- [dark_api/Cargo.toml](dark_api/Cargo.toml)
- [dark_api/src/fatbin.rs](dark_api/src/fatbin.rs)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)

</details>



## Purpose and Scope

This page explains how ZLUDA handles CUDA binary formats including fatbins, PTX text, and compiled GPU binaries. Binary format handling provides the infrastructure for parsing GPU code containers and extracting executable modules. For details on how PTX code is compiled after extraction, see [PTX Translation System](#3). For the module loading pipeline that uses these abstractions, see [Module and Library Management](#5.1).

## CUDA Binary Format Overview

CUDA applications provide GPU code in several formats that ZLUDA must parse and process:

| Format | Type | Description | Handling in ZLUDA |
|--------|------|-------------|-------------------|
| **PTX** | Text | Intermediate assembly language | Identified by `HEADER_KIND_PTX`, compiled via LLVM |
| **CUBIN** | Binary | Compiled code for specific GPU architectures | Identified by `HEADER_KIND_ELF`; not directly executable on AMD |
| **Fatbin** | Container | Bundles multiple code variants (PTX, CUBIN) | Parsed via `FatbincWrapper` and `FatbinHeader` |
| **ELF** | Binary | Standard executable format | Handled via `HEADER_KIND_ELF` logic in fatbin files |

The primary entry point for binary handling is when CUDA applications call functions like `cuModuleLoadData` or `cuLibraryLoadData` [zluda/src/lib.rs:142-181](). ZLUDA must identify the format and extract usable code.

**Sources:** [zluda/src/lib.rs:142-181](), [cuda_types/src/dark_api.rs:93-94]()

## Fatbin Container Format

### Structure and Components

Fatbin is NVIDIA's container format for bundling multiple GPU code variants. A fatbin can contain PTX source code, compiled CUBIN binaries for different SM architectures, or both. ZLUDA provides a high-level parsing interface in `dark_api::fatbin` [dark_api/src/fatbin.rs:1-10]().

```mermaid
graph TD
    Binary["Binary Data<br/>(void* in memory)"]
    
    subgraph "Fatbin Container Structure"
        Wrapper["FatbincWrapper<br/>(magic: 0x466243B1)"]
        Header["FatbinHeader<br/>(magic: 0xBA55ED50)"]
        Submodules["FatbinSubmodule Iterator"]
        
        Wrapper -->|"data"| Header
        Wrapper -->|"v2: filename_or_fatbins"| Submodules
    end
    
    subgraph "Fatbin Modules"
        File1["FatbinFile<br/>(PTX)"]
        File2["FatbinFile<br/>(ELF/CUBIN)"]
    end
    
    Binary --> Wrapper
    Submodules -->|"contains"| Header
    Header -->|"contains"| File1
    Header -->|"contains"| File2
    
    subgraph "Code Entity Space"
        Parser["Fatbin::new()"]
        Iter["FatbinIter"]
        Decompress["get_or_decompress_content()"]
    end
    
    Wrapper -.->|"parsed by"| Parser
    Submodules -.->|"traversed by"| Iter
    File1 -.->|"extracted by"| Decompress
```

**Sources:** [dark_api/src/fatbin.rs:75-143](), [cuda_types/src/dark_api.rs:32-45](), [cuda_types/src/dark_api.rs:81-90]()

### Key Data Structures

The fatbin parsing infrastructure uses several types to navigate the binary hierarchy:

- **`FatbincWrapper`**: The outermost structure containing magic bytes (`0x466243B1`) and versioning [cuda_types/src/dark_api.rs:32-37]().
- **`FatbinHeader`**: Inner header describing the size of the fatbin contents [cuda_types/src/dark_api.rs:40-45]().
- **`FatbinFileHeader`**: Metadata for individual modules, including architecture (`sm_version`), bit width, and compression flags [cuda_types/src/dark_api.rs:49-64]().
- **`Fatbin`**: A high-level wrapper used to initiate parsing [dark_api/src/fatbin.rs:75-77]().
- **`FatbinFile`**: Represents an individual file (PTX or ELF) within the fatbin, providing methods for decompression [dark_api/src/fatbin.rs:168-170]().

ZLUDA supports decompression for modules compressed with **LZ4** or **Zstd** [dark_api/src/fatbin.rs:199-214]().

```mermaid
classDiagram
    class FatbincWrapper {
        +magic: u32
        +version: u32
        +data: *const FatbinHeader
    }
    
    class FatbinHeader {
        +magic: u32
        +version: u16
        +header_size: u16
        +files_size: u64
    }
    
    class FatbinFileHeader {
        +kind: u16
        +payload_size: u32
        +compressed_size: u32
        +flags: FatbinFileHeaderFlags
    }
    
    class Fatbin {
        +new(ptr) Result
        +get_submodules() FatbinIter
    }
    
    class FatbinFile {
        +kind() str
        +get_or_decompress_content() Cow~[u8]~
    }
    
    FatbincWrapper --> FatbinHeader
    Fatbin --> FatbincWrapper
    FatbinFile --> FatbinFileHeader
```

**Sources:** [cuda_types/src/dark_api.rs:32-64](), [dark_api/src/fatbin.rs:75-107](), [dark_api/src/fatbin.rs:199-214]()

## Code Library Abstraction

For details, see [Code Library Abstraction](#7.2).

### CodeLibraryRef Type

`CodeLibraryRef` (referenced via `dark_api::fatbin`) provides a safe interface for loading and validating binary data. It is used to identify whether a binary blob is a raw PTX string, a fatbin, or an ELF file.

In the `Library` implementation, binary data handling is often deferred. ZLUDA uses a `LibraryData` enum to manage how the code is stored before compilation:

```rust
// Logic referenced from zluda/src/impl/library.rs
enum LibraryData {
    Lazy(CodeLibraryRef<'static>),  // Pointer to existing binary data
    Eager(()),                       // Not currently implemented
}
```

**Sources:** [zluda_common/src/lib.rs:10](), [dark_api/src/fatbin.rs:42-58]()

### Library Management and Lazy Compilation

The `Library` struct manages compiled modules across multiple AMD devices. Each CUDA binary may need to be compiled separately for each physical GPU in the system. ZLUDA uses `OnceLock` to ensure that compilation for a specific device happens exactly once, triggered by the first access.

```mermaid
graph TB
    subgraph "Binary Loading"
        API["cuLibraryLoadData"]
        Wrap["Fatbin::new"]
    end
    
    subgraph "Library Type"
        Lib["Library"]
        Data["LibraryData::Lazy"]
        Cache["modules: Vec~OnceLock~"]
    end
    
    subgraph "Device Execution"
        Dev0["Device 0 Compilation"]
        Dev1["Device 1 Compilation"]
    end
    
    API --> Wrap
    Wrap --> Lib
    Lib --> Data
    Lib --> Cache
    Cache -->|"index 0"| Dev0
    Cache -->|"index 1"| Dev1
```

**Sources:** [zluda/src/lib.rs:142](), [dark_api/src/fatbin.rs:80-85]()

## Library API Functions

The ZLUDA runtime implements several CUDA Driver API functions for library and module management:

| Function | Code Implementation | Purpose |
|----------|---------------------|---------|
| `cuLibraryLoadData` | `implemented!` macro | Loads binary data into a `Library` object |
| `cuModuleLoadData` | `implemented!` macro | Loads binary data into a `Module` object |
| `cuLibraryUnload` | `implemented!` macro | Frees the library and associated compiled modules |
| `cuModuleGetFunction`| `implemented!` macro | Retrieves a kernel handle from a loaded module |

For details on the module loading pipeline and how these functions interact with the device context, see [Module and Library Management](#5.1).

**Sources:** [zluda/src/lib.rs:142-183](), [zluda/src/lib.rs:33-48]()

---

# Page: Fatbin Parsing and Structure

# Fatbin Parsing and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda_types/src/dark_api.rs](cuda_types/src/dark_api.rs)
- [dark_api/Cargo.toml](dark_api/Cargo.toml)
- [dark_api/src/fatbin.rs](dark_api/src/fatbin.rs)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)

</details>



## Purpose and Scope

This page explains how ZLUDA parses and processes NVIDIA fatbin (fat binary) container files. Fatbins bundle multiple GPU code modules (PTX, ELF, archives) targeting different architectures and compilation settings into a single binary blob. This page covers the low-level parsing mechanics, magic byte detection, and hierarchical module iteration.

For information about how parsed fatbin data is used in runtime module loading and caching, see [7.2 Code Library Abstraction](). For the compilation pipeline that processes extracted PTX modules, see [3. PTX Translation System]().

## Fatbin Format Hierarchy

Fatbins use a nested container structure with multiple levels of headers and magic bytes. ZLUDA supports both wrapped and unwrapped fatbin formats.

### Hierarchical Structure

```mermaid
graph TD
    FatbincWrapper["FatbincWrapper<br/>(Magic: 0x466243B1)"]
    Submodule1["FatbinSubmodule 1<br/>(FatbinHeader)"]
    Submodule2["FatbinSubmodule 2<br/>(FatbinHeader)"]
    SubmoduleN["FatbinSubmodule N<br/>(FatbinHeader)"]
    File1["FatbinFile 1<br/>(PTX/ELF)"]
    File2["FatbinFile 2<br/>(PTX/ELF)"]
    File3["FatbinFile 3<br/>(PTX/ELF)"]
    File4["FatbinFile 4<br/>(PTX/ELF)"]
    
    FatbincWrapper -->|"filename_or_fatbins"| Submodule1
    FatbincWrapper -->|"filename_or_fatbins"| Submodule2
    FatbincWrapper -->|"filename_or_fatbins"| SubmoduleN
    Submodule1 --> File1
    Submodule1 --> File2
    Submodule2 --> File3
    Submodule2 --> File4
```

**Structure Levels:**

| Level | Type | Magic Bytes | Purpose |
|-------|------|-------------|---------|
| 1 | `FatbincWrapper` | `0x466243B1` | Outermost container (V1 or V2) |
| 2 | `FatbinHeader` | `0xBA55ED50` | Submodule container header |
| 3 | `FatbinFileHeader` | None (kind based) | Individual code module metadata |

Sources: [cuda_types/src/dark_api.rs:32-45](), [cuda_types/src/dark_api.rs:81-96](), [dark_api/src/fatbin.rs:75-107]()

### Alternative Binary Formats

ZLUDA also detects and handles non-fatbin formats that may be passed as module data:

```mermaid
graph LR
    Input["Binary Input<br/>(void*)"]
    Check{"Magic Byte<br/>Detection"}
    Fatbin["FatbincWrapper"]
    Header["FatbinHeader"]
    Elf["ELF Binary<br/>(0x7F 'ELF')"]
    Archive["Archive<br/>('!<arch>')"]
    Text["PTX Text<br/>(null-terminated)"]
    
    Input --> Check
    Check -->|"FatbincWrapper::MAGIC"| Fatbin
    Check -->|"FatbinHeader::MAGIC"| Header
    Check -->|"ELFMAG"| Elf
    Check -->|"AR_MAGIC"| Archive
    Check -->|"C string"| Text
```

**Magic Byte Constants:**

| Format | Magic Bytes | Constant |
|--------|-------------|----------|
| FatbincWrapper | `0xB1, 0x43, 0x62, 0x46` | `FatbincWrapper::MAGIC` |
| FatbinHeader | `0x50, 0xED, 0x55, 0xBA` | `FatbinHeader::MAGIC` |
| ELF | `\x7FELF` | `ELFMAG` |
| Archive | `!<arch>\x0A` | `AR_MAGIC` |

Sources: [cuda_types/src/dark_api.rs:81-90](), [zluda_common/src/lib.rs:935-949]()

## Core Types and Structures

### FatbincWrapper and FatbinHeader
The `FatbincWrapper` [cuda_types/src/dark_api.rs:32-37]() is the standard container used by CUDA's "dark API" (undocumented driver functions). It can exist in two versions:
- **Version 1**: Contains a single `FatbinHeader` in the `data` field [dark_api/src/fatbin.rs:93-97]().
- **Version 2**: Contains an array of pointers to `FatbinHeader` submodules in the `filename_or_fatbins` field [dark_api/src/fatbin.rs:89-92]().

The `FatbinHeader` [cuda_types/src/dark_api.rs:40-45]() defines a submodule which contains one or more `FatbinFile` entries.

### FatbinFile and Decompression
Each `FatbinFile` [dark_api/src/fatbin.rs:168-170]() consists of a `FatbinFileHeader` followed by a payload. ZLUDA supports on-the-fly decompression of these payloads.

```mermaid
graph TD
    File["FatbinFile"]
    Flags{"Check Flags"}
    LZ4["decompress_lz4()"]
    ZSTD["decompress_zstd()"]
    Raw["Raw Payload"]
    Result["Cow&lt;[u8]&gt;"]

    File --> Flags
    Flags -->|"CompressedLz4"| LZ4
    Flags -->|"CompressedZstd"| ZSTD
    Flags -->|"None"| Raw
    LZ4 --> Result
    ZSTD --> Result
    Raw --> Result
```

Payloads can be compressed using **LZ4** [dark_api/src/fatbin.rs:203-205]() or **Zstandard** [dark_api/src/fatbin.rs:208-210](). For PTX files, ZLUDA automatically strips trailing null bytes [dark_api/src/fatbin.rs:217-224]().

Sources: [dark_api/src/fatbin.rs:199-227](), [cuda_types/src/dark_api.rs:66-79]()

## Parsing and Iteration

### Fatbin Initialization
Parsing begins with `Fatbin::new()`, which validates the magic bytes and version of the `FatbincWrapper` [dark_api/src/fatbin.rs:80-85]().

### Hierarchical Iteration
ZLUDA provides an iterator-based approach to traverse the fatbin hierarchy:

1.  **Submodule Iteration**: `Fatbin::get_submodules()` returns a `FatbinIter` [dark_api/src/fatbin.rs:87-106]().
    - For V1, it yields a single submodule [dark_api/src/fatbin.rs:93-97]().
    - For V2, it iterates through the null-terminated array of pointers [dark_api/src/fatbin.rs:151-164]().
2.  **File Iteration**: `FatbinSubmodule::get_files()` returns a `FatbinFileIterator` [dark_api/src/fatbin.rs:122-124](). This iterator moves through the memory block following the `FatbinHeader`, reading `FatbinFileHeader` structures until the total `files_size` is reached.

### Indexing Scheme
When iterating modules via `zluda_common`, a hierarchical index is used:
- `Some((idx, None))`: Represents the `idx`-th submodule.
- `Some((idx, Some(sub_idx)))`: Represents the `sub_idx`-th file within the `idx`-th submodule.

Sources: [zluda_common/src/lib.rs:951-996](), [dark_api/src/fatbin.rs:127-143]()

## Integration with CUDA API

The fatbin parsing logic is primarily triggered by the following CUDA Driver API functions:
- `cuModuleLoadFatBinary`: Loads a fatbin from a pointer [zluda/src/lib.rs:182]().
- `cuModuleLoadData` / `cuModuleLoadDataEx`: Loads PTX or fatbin data [zluda/src/lib.rs:180-181]().
- `cuLibraryLoadData`: Newest API for loading library containers [zluda/src/lib.rs:142]().

These functions utilize `zluda_common::FromCuda` to normalize input pointers into `CodeLibraryRef` or similar internal representations before invoking the parsing pipeline [zluda/src/lib.rs:43]().

Sources: [zluda/src/lib.rs:139-143](), [zluda/src/lib.rs:179-183](), [zluda_common/src/lib.rs:935-949]()

---

# Page: Code Library Abstraction

# Code Library Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dark_api/src/lib.rs](dark_api/src/lib.rs)
- [zluda/src/impl/driver.rs](zluda/src/impl/driver.rs)
- [zluda/src/impl/library.rs](zluda/src/impl/library.rs)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)

</details>



## Purpose and Scope

This document describes the code library abstraction layer that ZLUDA provides for managing compiled GPU code across different binary formats. While [7.1 Fatbin Parsing and Structure]() covers the low-level binary parsing, this page focuses on the higher-level `CodeLibraryRef` type and the `Library` struct that manages per-device module instances.

The abstraction layer enables ZLUDA to:
- Load code from multiple binary formats (PTX text, fatbin, ELF, archives) [zluda_common/src/lib.rs:870-933]()
- Extract architecture-specific modules from multi-architecture binaries [zluda_common/src/lib.rs:934-1286]()
- Lazily compile and cache modules per GPU device [zluda/src/impl/library.rs:19-30]()
- Provide a uniform interface for kernel and symbol lookup [zluda/src/impl/library.rs:125-152]()

**Sources:** [zluda_common/src/lib.rs:870-1286](), [zluda/src/impl/library.rs:1-152]()

## Architecture Overview

The code library abstraction consists of three primary layers that work together to provide compiled GPU code to the runtime:

### System Entity Mapping

| System Concept | Code Entity | File Path |
|:---|:---|:---|
| Library Handle | `CUlibrary` | [zluda/src/impl/library.rs:52]() |
| Library Object | `Library` | [zluda/src/impl/library.rs:14-17]() |
| Module Cache | `Library.modules` | [zluda/src/impl/library.rs:16]() |
| Format Dispatcher | `CodeLibraryRef` | [zluda_common/src/lib.rs:870-875]() |
| Option Parsing | `LibraryOptions` | [zluda/src/impl/library.rs:81-83]() |

### Data Flow Diagram

Title: Library Loading and Module Extraction Flow
```mermaid
graph TB
    subgraph "CUDA API Layer"
        cuLibraryLoadData["cuLibraryLoadData"]
        cuLibraryGetModule["cuLibraryGetModule"]
        cuLibraryGetKernel["cuLibraryGetKernel"]
    end
    
    subgraph "Library Management (zluda/impl/library.rs)"
        Library["Library struct<br/>Per-device module cache"]
        LibraryData["LibraryData enum<br/>Lazy(CodeLibraryRef)"]
        load_data["load_data()"]
        get_module_for_device["get_module_for_device()"]
    end
    
    subgraph "Code Module Abstraction (zluda_common)"
        CodeLibraryRef["CodeLibraryRef enum<br/>Format dispatcher"]
        CodeModule["CodeModule trait<br/>get_module_for_arch()"]
        
        subgraph "Format Implementations"
            FatbinModule["FatbinModule"]
            PtxModule["PtxModule"]
            ElfModule["ElfModule"]
            ArchiveModule["ArchiveModule"]
        end
    end
    
    subgraph "HIP Runtime"
        hipModule["hipModule_t"]
        hipModuleGetFunction["hipModuleGetFunction"]
    end
    
    cuLibraryLoadData --> load_data
    load_data --> Library
    Library --> LibraryData
    LibraryData --> CodeLibraryRef
    
    cuLibraryGetModule --> get_module_for_device
    get_module_for_device --> CodeLibraryRef
    CodeLibraryRef --> CodeModule
    
    CodeModule --> FatbinModule
    CodeModule --> PtxModule
    CodeModule --> ElfModule
    CodeModule --> ArchiveModule
    
    FatbinModule --> hipModule
    cuLibraryGetKernel --> hipModuleGetFunction
```

**Sources:** [zluda_common/src/lib.rs:870-1286](), [zluda/src/impl/library.rs:1-140]()

## CodeLibraryRef Type

`CodeLibraryRef<'a>` is an enum that acts as a format dispatcher, providing a unified interface for accessing code modules regardless of the underlying binary format [zluda_common/src/lib.rs:870-875]():

```rust
pub enum CodeLibraryRef<'a> {
    Fatbin(FatbinModule<'a>),
    Ptx(PtxModule<'a>),
    Elf(ElfModule<'a>),
    Archive(ArchiveModule<'a>),
}
```

### Format Detection and Loading

Title: Binary Format Detection Logic
```mermaid
graph TB
    TryLoad["CodeLibraryRef::try_load(ptr)"]
    CheckMagic{"Inspect magic bytes"}
    
    TryLoad --> CheckMagic
    
    CheckMagic -->|"0x466243B1"| Fatbin["FatbinModule::try_load()"]
    CheckMagic -->|".version"| Ptx["PtxModule::try_load()"]
    CheckMagic -->|"0x7F454C46 (ELF)"| Elf["ElfModule::try_load()"]
    CheckMagic -->|"!<arch>"| Archive["ArchiveModule::try_load()"]
    CheckMagic -->|"Unknown"| Error["Err(FatbinError)"]
    
    Fatbin --> WrapRef["CodeLibraryRef::Fatbin(module)"]
    Ptx --> WrapRef2["CodeLibraryRef::Ptx(module)"]
    Elf --> WrapRef3["CodeLibraryRef::Elf(module)"]
    Archive --> WrapRef4["CodeLibraryRef::Archive(module)"]
```

The `try_load()` method performs format detection by inspecting the first few bytes of the binary data and delegates to the appropriate format-specific loader [zluda_common/src/lib.rs:877-933]().

**Sources:** [zluda_common/src/lib.rs:870-933]()

## CodeModule Trait

All format-specific module types implement the `CodeModule` trait, which provides methods for querying module metadata and extracting architecture-specific code [zluda_common/src/lib.rs:934-941]():

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `try_load(ptr)` | Construct module from raw pointer | `Result<Self, FatbinError>` |
| `kind()` | Report module type | `CodeModuleKind` |
| `iterate_modules()` | Get iterator over submodules | `Box<dyn Iterator>` |
| `get_module_for_arch()` | Extract code for specific SM architecture | `Option<Cow<[u8]>>` |

### Architecture-Specific Module Selection

The `get_module_for_arch()` method is critical for multi-architecture fatbins, which may contain code for multiple GPU compute capabilities [zluda_common/src/lib.rs:940]().

Title: Architecture Selection Logic
```mermaid
graph TB
    GetModule["get_module_for_arch(sm_major, sm_minor)"]
    CheckFormat{"CodeLibraryRef variant?"}
    
    GetModule --> CheckFormat
    
    CheckFormat -->|"Fatbin"| IterateSubmodules["Iterate over submodules"]
    CheckFormat -->|"Ptx"| ReturnPtx["Return PTX text<br/>(architecture-agnostic)"]
    CheckFormat -->|"Elf"| CheckElfArch["Check ELF e_flags<br/>for SM version"]
    CheckFormat -->|"Archive"| IterateArchive["Search archive entries"]
    
    IterateSubmodules --> CheckHeader["Check FatbinHeader.sm"]
    CheckHeader -->|"Match"| ExtractFiles["Extract PTX/ELF files"]
    CheckHeader -->|"No match"| IterateSubmodules
    
    CheckElfArch -->|"Match"| ReturnElf["Return ELF data"]
    CheckElfArch -->|"No match"| None["None"]
    
    ExtractFiles --> DecompressIfNeeded["Decompress if needed"]
    DecompressIfNeeded --> ReturnData["Some(Cow<[u8]>)"]
```

This enables runtime selection of the appropriate binary for the target GPU without recompilation.

**Sources:** [zluda_common/src/lib.rs:934-1286]()

## Library Type for Per-Device Management

The `Library` struct in `zluda/src/impl/library.rs` manages compiled modules on a per-device basis, enabling lazy compilation and caching [zluda/src/impl/library.rs:14-17]():

```rust
pub(crate) struct Library {
    data: LibraryData,
    modules: Vec<OnceLock<Result<CUmodule, CUerror>>>,
}

enum LibraryData {
    Lazy(CodeLibraryRef<'static>),
    Eager(()),
}
```

### Per-Device Module Caching

Each device maintains its own compiled module instance, stored in a `Vec<OnceLock<...>>` indexed by device ID [zluda/src/impl/library.rs:21]().

Title: Per-Device Lazy Initialization
```mermaid
graph TB
    Library["Library struct"]
    Data["LibraryData::Lazy(CodeLibraryRef)"]
    DeviceModules["modules: Vec<OnceLock<Result<CUmodule, CUerror>>>"]
    
    Library --> Data
    Library --> DeviceModules
    
    DeviceModules -->|"[0]"| Module0["OnceLock<br/>GPU 0 module"]
    DeviceModules -->|"[1]"| Module1["OnceLock<br/>GPU 1 module"]
    
    Module0 -->|"get_or_init()"| Compile0["module::load_hip_module()"]
    Module1 -->|"get_or_init()"| Compile1["module::load_hip_module()"]
    
    Data -->|"get_module_for_arch()"| PTX["PTX code for device SM version"]
    PTX --> Compile0
    PTX --> Compile1
```

### Lazy Compilation Flow

The `get_module_for_device()` method uses `OnceLock::get_or_init()` to ensure each module is compiled exactly once for a specific device [zluda/src/impl/library.rs:22-29]().

Title: Module Compilation Sequence
```mermaid
sequenceDiagram
    participant API as "cuLibraryGetModule"
    participant Lib as "Library"
    participant Lock as "OnceLock<Result<CUmodule, CUerror>>"
    participant ModLoad as "module::load_hip_module"
    participant HIP as "HIP Runtime"
    
    API->>Lib: get_module_for_device(device_id)
    Lib->>Lock: get_or_init(|| ...)
    
    alt First call for device
        Lock->>ModLoad: load_hip_module(lib)
        ModLoad->>HIP: hipModuleLoadData()
        HIP-->>ModLoad: hipModule_t
        ModLoad-->>Lock: Ok(Module::new().wrap())
    else Already compiled
        Lock-->>Lib: Cached CUmodule
    end
    
    Lib-->>API: CUmodule
```

**Sources:** [zluda/src/impl/library.rs:14-30]()

## Library Loading API

The `library` module exposes functions that implement the CUDA Library Management API:

### Key Functions

| Function | Purpose | Implementation Detail |
|----------|---------|----------------|
| `load_data()` | Create `Library` from binary data | [zluda/src/impl/library.rs:61-79]() |
| `get_module()` | Get module for current device | [zluda/src/impl/library.rs:118-123]() |
| `get_kernel()` | Get function pointer by name | [zluda/src/impl/library.rs:125-137]() |
| `get_global()` | Get global variable pointer | [zluda/src/impl/library.rs:139-152]() |
| `unload()` | Destroy library handle | [zluda/src/impl/library.rs:114-116]() |

### Library Creation

The `load_data()` function is the entry point for loading a library from CUDA API calls [zluda/src/impl/library.rs:61-79]().

Title: Library Creation Logic
```mermaid
graph TB
    cuLibraryLoadData["cuLibraryLoadData(code, options)"]
    ParseOptions["LibraryOptions::load()"]
    CreateLibraryData["LibraryData::new(code)"]
    CreateLibrary["Library { data, modules }"]
    WrapHandle["library.wrap() -> CUlibrary"]
    
    cuLibraryLoadData --> ParseOptions
    ParseOptions -->|"preserve_binary flag"| CreateLibraryData
    CreateLibraryData -->|"CodeLibraryRef::try_load()"| CreateLibrary
    CreateLibrary --> WrapHandle
    
    ParseOptions -->|"Checks options"| Check["CU_LIBRARY_BINARY_IS_PRESERVED"]
    Check -->|"true"| Static["Static lifetime (no copy)"]
    Check -->|"false"| Eager["Eager mode (not implemented)"]
```

The `preserve_binary` option (controlled by `CU_LIBRARY_BINARY_IS_PRESERVED`) determines if ZLUDA can avoid copying the binary data by assuming it outlives the library [zluda/src/impl/library.rs:82, 104-106]().

**Sources:** [zluda/src/impl/library.rs:61-112]()

### Module and Kernel Retrieval

Retrieval functions automatically target the current context's device [zluda/src/impl/library.rs:119, 130, 145]().

Title: Kernel Retrieval Sequence
```mermaid
sequenceDiagram
    participant App as "Application"
    participant GetKern as "library::get_kernel"
    participant Library as "Library"
    participant Mod as "Module"
    participant HIP as "HIP Runtime"
    
    App->>GetKern: cuLibraryGetKernel(&kernel, library, "name")
    GetKern->>Library: get_module_for_device(current_device)
    Library-->>GetKern: CUmodule
    GetKern->>Mod: zluda_common::as_ref(&module)
    Mod-->>GetKern: &Module
    GetKern->>Mod: module.get_function("name")
    Mod-->>GetKern: &Function
    GetKern-->>App: &Function
```

**Sources:** [zluda/src/impl/library.rs:125-137]()

## Lifetime and Safety Considerations

### Static Lifetime Assumption

When `CU_LIBRARY_BINARY_IS_PRESERVED` is set, ZLUDA performs zero-copy loading [zluda/src/impl/library.rs:39-41]():

```rust
unsafe fn new(ptr: *mut c_void, static_lifetime: bool) -> Result<Self, CUerror> {
    if static_lifetime {
        let lib = CodeLibraryRef::try_load(ptr).map_err(|_| CUerror::INVALID_VALUE)?;
        Ok(LibraryData::Lazy(lib))
    } else {
        Ok(LibraryData::Eager(()))
    }
}
```

**Sources:** [zluda/src/impl/library.rs:38-46]()

### ZludaObject Implementation

The `Library` type implements `ZludaObject` for handle validation and resource management [zluda/src/impl/library.rs:48-59]():

| Property | Value |
|:---|:---|
| `COOKIE` | `0xb328a916cc234d7c` |
| `CudaHandle` | `CUlibrary` |
| `Error` | `CUerror` |

**Sources:** [zluda/src/impl/library.rs:48-52](), [zluda_common/src/lib.rs:755-869]()

## Integration with Dark API

ZLUDA's implementation of the CUDA "Dark API" (undocumented internal functions) relies on the same module loading infrastructure [zluda/src/impl/driver.rs:147-220]().

Title: Dark API to Module Loading Mapping
```mermaid
graph LR
    subgraph "DarkApi Implementation"
        get_module_from_cubin["get_module_from_cubin"]
        get_module_from_cubin_ext2["get_module_from_cubin_ext2"]
    end
    
    subgraph "Module System"
        module_load_data["module::load_data"]
    end
    
    get_module_from_cubin --> module_load_data
    get_module_from_cubin_ext2 --> module_load_data
```

The `get_module_from_cubin` functions in `DarkApi` cast raw pointers to `FatbincWrapper` or `FatbinHeader` and pass them to `module::load_data`, which eventually utilizes the `CodeLibraryRef` logic [zluda/src/impl/driver.rs:160, 220]().

**Sources:** [zluda/src/impl/driver.rs:147-220](), [dark_api/src/lib.rs:223-235]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly_tests.yml](.github/workflows/nightly_tests.yml)
- [.github/workflows/pr_master.yml](.github/workflows/pr_master.yml)
- [.github/workflows/push_master.yml](.github/workflows/push_master.yml)
- [.github/workflows/rocm_setup_build.sh](.github/workflows/rocm_setup_build.sh)
- [.github/workflows/rocm_setup_run.sh](.github/workflows/rocm_setup_run.sh)
- [.github/workflows/trigger_nightly_tests.yml](.github/workflows/trigger_nightly_tests.yml)
- [compiler/Cargo.toml](compiler/Cargo.toml)
- [cuda_types/Cargo.toml](cuda_types/Cargo.toml)
- [cuda_types/src/cusparse.rs](cuda_types/src/cusparse.rs)
- [ptxas/Cargo.toml](ptxas/Cargo.toml)
- [ptxas/src/main.rs](ptxas/src/main.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/main.rs](xtask/src/main.rs)
- [zluda_bindgen/src/main.rs](zluda_bindgen/src/main.rs)
- [zluda_common/Cargo.toml](zluda_common/Cargo.toml)
- [zluda_precompile/Cargo.toml](zluda_precompile/Cargo.toml)
- [zluda_precompile/src/main.rs](zluda_precompile/src/main.rs)

</details>



This page describes ZLUDA's development infrastructure, including workspace organization, build system, CI/CD pipelines, and environment setup. For detailed information about specific subsystems, see [Workspace Organization](#8.1), [Build System (xtask)](#8.2), [CI/CD Pipelines](#8.3), [ROCm Environment Setup](#8.4), and [Platform Abstraction Layer](#8.5).

The development infrastructure supports building, testing, and packaging ZLUDA across Linux and Windows platforms with AMD GPU hardware. It manages a 42-crate workspace, multiple build profiles optimized for different use cases, automated testing with parallel execution, and platform-specific environment configuration.

## Workspace Organization

ZLUDA uses a Cargo workspace containing 42 crates organized into functional categories. The workspace is defined in `Cargo.toml` with a unified dependency resolution strategy.

### Code Entity Map: Crate Categories
The following diagram maps the high-level functional categories to the specific crates found in the filesystem.

```mermaid
graph TD
    subgraph "Core & API (zluda, zluda_common, etc)"
        zluda["zluda (nvcuda.so/dll)"]
        zluda_common["zluda_common"]
        cuda_types["cuda_types"]
        dark_api["dark_api"]
    end
    
    subgraph "PTX Pipeline (ptx, ptx_parser)"
        ptx["ptx (Transformation Passes)"]
        ptx_parser["ptx_parser (Lexer/Parser)"]
        compiler["compiler (zoc)"]
    end
    
    subgraph "Library Emulation (zluda_blas, zluda_dnn, etc)"
        zluda_blas["zluda_blas"]
        zluda_dnn["zluda_dnn"]
        zluda_ml["zluda_ml"]
        zluda_sparse["zluda_sparse"]
    end
    
    subgraph "External Bindings (ext/)"
        hip_sys["hip_runtime-sys"]
        rocblas_sys["rocblas-sys"]
        miopen_sys["miopen-sys"]
    end

    zluda --> ptx
    zluda --> cuda_types
    zluda_blas --> rocblas_sys
    zluda_dnn --> miopen_sys
    compiler --> ptx
```

**Workspace Members by Category**

| Category | Crates | Purpose |
|----------|--------|---------|
| Core Infrastructure | `zluda`, `zluda_common`, `cuda_types`, `cuda_macros` | Main driver implementation and shared utilities [cuda_types/Cargo.toml:1-15](), [zluda_common/Cargo.toml:1-15]() |
| PTX Compilation | `ptx`, `ptx_parser`, `ptx_parser_macros`, `compiler` | PTX to LLVM IR translation pipeline and `zoc` binary [compiler/Cargo.toml:1-20]() |
| API Libraries | `zluda_blas`, `zluda_dnn`, `zluda_ml`, `zluda_sparse`, `zluda_fft` | CUDA library implementations mapping to ROCm [cuda_types/src/cusparse.rs:1-30]() |
| FFI Bindings | `hip_runtime-sys`, `rocblas-sys`, `miopen-sys`, `rocsparse-sys` | Raw bindings to ROCm components [zluda_bindgen/src/main.rs:28-42]() |
| Tracing | `zluda_trace`, `zluda_trace_common`, `zluda_trace_blas` | API call logging infrastructure |
| Build & Support | `xtask`, `zluda_bindgen`, `zluda_inject`, `zluda_redirect` | Automation and injection tools [xtask/Cargo.toml:1-12]() |

**Sources:** [cuda_types/Cargo.toml:1-18](), [zluda_common/Cargo.toml:1-18](), [compiler/Cargo.toml:1-23](), [xtask/Cargo.toml:1-21]()

## Build Configuration

### Build Profiles

ZLUDA defines specific build profiles to balance compilation speed and runtime performance. Notably, the `dev` profile uses Release-mode LLVM to ensure development isn't hindered by LLVM's debug performance.

| Profile | Configuration | Use Case |
|---------|---------------|----------|
| `dev` | LLVM in Release mode | Default development |
| `release` | Standard optimizations | Testing and PR validation [.github/workflows/pr_master.yml:8]() |
| `release-lto` | `lto = true`, `codegen-units = 1` | Production builds via GitHub Actions [.github/workflows/push_master.yml:9]() |

### xtask Build Automation

The `xtask` crate provides custom build automation through the `cargo xtask` command. It handles complex packaging requirements like creating Linux symlinks and bundling Windows-specific DLLs.

```mermaid
graph TD
    subgraph "xtask Command Flow"
        entry["xtask/src/main.rs: main()"]
        build_cmd["Build(Build)"]
        zip_cmd["Zip(Build)"]
        
        metadata["Project::try_new(Package)"]
        zluda_meta["ZludaMetadata (from Cargo.toml)"]
    end
    
    subgraph "Platform Logic"
        linux_links["Project::linux_symlinks()"]
        win_paths["Project::additional_windows_paths()"]
    end

    entry --> build_cmd
    entry --> zip_cmd
    zip_cmd --> metadata
    metadata --> zluda_meta
    zluda_meta --> linux_links
    zluda_meta --> win_paths
```

**Sources:** [xtask/src/main.rs:6-15](), [xtask/src/main.rs:53-81](), [xtask/src/main.rs:122-135](), [xtask/src/main.rs:137-180]()

## CI/CD Pipeline Architecture

ZLUDA uses GitHub Actions for continuous integration. The pipeline is split into PR validation, master branch builds (which create pre-releases), and scheduled nightly tests.

### Workflow Summary

| Workflow | Trigger | Key Tasks |
|----------|---------|-----------|
| `pr_master.yml` | Pull Request | Whitespace/Format check, Linux/Windows build, AMD GPU unit tests [.github/workflows/pr_master.yml:1-5]() |
| `push_master.yml` | Push to master | Release-LTO builds, GitHub Pre-release creation, Version tagging [.github/workflows/push_master.yml:1-10]() |
| `nightly_tests.yml` | Scheduled/Call | 24-shard parallel execution against `ptx_tests` repository [.github/workflows/nightly_tests.yml:1-15]() |

**Automated Versioning:**
On every push to master, ZLUDA calculates a preview version based on the last tag and commit offset:
`VERSION=$next_version-preview.$offset` [.github/workflows/push_master.yml:49-55]()

**Sources:** [.github/workflows/pr_master.yml:16-45](), [.github/workflows/push_master.yml:41-65](), [.github/workflows/nightly_tests.yml:33-54]()

## ROCm Environment Setup

The infrastructure includes scripts to pin ROCm and AMDGPU driver versions, ensuring reproducibility across CI runners and developer machines.

### Build vs. Runtime Setup
- **Build (`rocm_setup_build.sh`):** Installs development headers (`hip-dev`, `rocblas-dev`, `miopen-hip-dev`) required for `zluda_bindgen` and compilation [.github/workflows/rocm_setup_build.sh:14]().
- **Runtime (`rocm_setup_run.sh`):** Installs minimal runtime libraries and configures `udev` rules for GPU access (`/dev/kfd` and `/dev/dri/renderD*`) [.github/workflows/rocm_setup_run.sh:25-28]().

**Sources:** [.github/workflows/rocm_setup_build.sh:1-18](), [.github/workflows/rocm_setup_run.sh:1-29]()

## Platform Abstraction Layer

ZLUDA manages platform differences (Windows vs. Unix) primarily through conditional compilation in `Cargo.toml` and `zluda_common`.

- **Windows:** Uses `zluda_windows` for platform-specific utilities and `zip` for packaging [zluda_common/Cargo.toml:16-17](), [xtask/Cargo.toml:18-20]().
- **Unix:** Uses `rocm_smi-sys` for management and `tar/flate2` for packaging [cuda_types/Cargo.toml:16-17](), [xtask/Cargo.toml:14-16]().

The binding generator `zluda_bindgen` also accounts for platform differences, such as excluding certain foreign modules on Windows [zluda_bindgen/src/main.rs:83-86]().

**Sources:** [zluda_bindgen/src/main.rs:26-51](), [cuda_types/Cargo.toml:16-18](), [zluda_common/Cargo.toml:16-18](), [xtask/Cargo.toml:14-20]()

---

# Page: Workspace Organization

# Workspace Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [compiler/Cargo.toml](compiler/Cargo.toml)
- [ptx/Cargo.toml](ptx/Cargo.toml)
- [ptx/src/lib.rs](ptx/src/lib.rs)
- [ptx/src/test/mod.rs](ptx/src/test/mod.rs)
- [ptxas/Cargo.toml](ptxas/Cargo.toml)
- [ptxas/src/main.rs](ptxas/src/main.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [zluda/Cargo.toml](zluda/Cargo.toml)
- [zluda_precompile/Cargo.toml](zluda_precompile/Cargo.toml)
- [zluda_precompile/src/main.rs](zluda_precompile/src/main.rs)

</details>



This page documents the structure of the ZLUDA workspace, which contains 42 Rust crates organized into functional groups. The workspace uses Cargo's workspace feature to manage dependencies and build profiles across all crates.

For information about build tools and automation, see [Build System (xtask)](#8.2). For CI/CD configuration, see [CI/CD Pipelines](#8.3).

---

## Workspace Structure Overview

The ZLUDA workspace is defined in [Cargo.toml:1-74]() and contains member crates organized into functional categories. The workspace uses Cargo's `resolver = "2"` ([Cargo.toml:3]()) for improved dependency resolution and defines default members for common build operations, including the main driver, management library, and injection tools ([Cargo.toml:52]()).

| Category | Member Crates (Examples) | Purpose |
|----------|------------------|---------|
| **Core Infrastructure** | `cuda_types`, `cuda_macros`, `dark_api` | Type definitions, procedural macros, and undocumented API support. |
| **PTX Compilation** | `ptx`, `ptx_parser`, `llvm_zluda` | The pipeline for translating PTX assembly to AMD GPU binaries. |
| **Runtime Libraries** | `zluda`, `zluda_blas`, `zluda_dnn` | Implementations of CUDA APIs (Driver, BLAS, DNN, etc.). |
| **Tracing Suite** | `zluda_trace`, `zluda_trace_common` | API call interception and logging infrastructure. |
| **Injection/Redirection** | `zluda_inject`, `zluda_redirect`, `zluda_ld` | Library interception and process injection for Windows/Linux. |
| **External Bindings** | `hip_runtime-sys`, `miopen-sys` | FFI bindings to ROCm and third-party libraries. |
| **Build & Offline Tools** | `xtask`, `compiler` (zoc), `ptxas`, `zluda_precompile` | Build automation and offline compilation utilities. |

**Sources:** [Cargo.toml:5-50](), [Cargo.toml:52]()

---

## Crate Dependency Graph

```mermaid
graph TB
    subgraph "Core Infrastructure"
        cuda_types["cuda_types"]
        cuda_macros["cuda_macros"]
        dark_api["dark_api"]
    end
    
    subgraph "PTX Compilation"
        ptx_parser["ptx_parser"]
        ptx["ptx"]
        llvm_zluda["llvm_zluda"]
        kernel_metadata["kernel_metadata"]
    end
    
    subgraph "Runtime Libraries"
        zluda["zluda<br/>(nvcuda.dll/so)"]
        zluda_blas["zluda_blas"]
        zluda_dnn["zluda_dnn"]
        zluda_ml["zluda_ml"]
    end
    
    subgraph "Tracing Suite"
        zluda_trace["zluda_trace"]
        zluda_trace_common["zluda_trace_common"]
    end
    
    subgraph "External Bindings"
        hip_runtime_sys["hip_runtime-sys"]
        miopen_sys["miopen-sys"]
        rocblas_sys["rocblas-sys"]
    end
    
    subgraph "Build & Offline Tools"
        xtask["xtask"]
        compiler["compiler (zoc)"]
        ptxas["ptxas"]
        zluda_precompile["zluda_precompile"]
    end
    
    cuda_macros --> cuda_types
    cuda_types --> hip_runtime_sys
    
    ptx --> ptx_parser
    ptx --> llvm_zluda
    ptx --> kernel_metadata
    
    zluda --> cuda_types
    zluda --> ptx
    zluda --> dark_api
    zluda --> hip_runtime_sys
    
    zluda_blas --> cuda_types
    zluda_blas --> rocblas_sys
    zluda_dnn --> miopen_sys
    
    zluda_trace --> zluda_trace_common
    zluda_trace_common --> cuda_types
    
    compiler --> ptx
    compiler --> ptx_parser
    ptxas --> ptx
    zluda_precompile --> cuda_types
```

This diagram illustrates the flow from foundational types and parsers up to the final runtime libraries and specialized tools.

**Sources:** [Cargo.toml:5-50](), [ptx/Cargo.toml:10-26](), [zluda/Cargo.toml:11-30](), [compiler/Cargo.toml:13-19]()

---

## PTX Compilation System

The PTX compilation system is responsible for the heavy lifting of translating NVIDIA's Parallel Thread Execution (PTX) IR into executable AMD GPU code.

### ptx_parser
Responsible for lexical analysis and AST generation. It utilizes `ptx_parser_macros` for generating repetitive parsing logic.

### ptx
The core of the translation engine. It implements the `to_llvm_module` function which drives the conversion of a PTX AST into an LLVM module.
- **Key Functions**: `pass::to_llvm_module` [ptx/src/lib.rs:5]().
- **Data Flow**: Takes `ast` from `ptx_parser` and `Attributes` (like `clock_rate`), then emits LLVM IR via `llvm_zluda` [ptx/src/test/mod.rs:36-43]().

### llvm_zluda
Provides the LLVM backend. It is a critical dependency for both the `ptx` crate and the `zluda` runtime [ptx/Cargo.toml:11](), [zluda/Cargo.toml:12]().

**Sources:** [ptx/Cargo.toml:1-38](), [ptx/src/lib.rs:1-8](), [ptx/src/test/mod.rs:36-43]()

---

## Runtime Library Implementations

### zluda (Main Driver)
The `zluda` crate is the heart of the project, acting as a drop-in replacement for `nvcuda.dll` (Windows) or `libcuda.so` (Linux).

- **Library Identity**: It is compiled as a `cdylib` named `nvcuda` [zluda/Cargo.toml:7-9]().
- **Caching**: Uses `zluda_cache` to store compiled GPU binaries [zluda/Cargo.toml:19]().
- **Platform Abstraction**: 
    - On Windows, it depends on `zluda_windows` and the `windows` crate for system calls [zluda/Cargo.toml:33-38]().
    - On Unix, it utilizes `libc` and `dtor` for library lifecycle management [zluda/Cargo.toml:41-43]().
- **Metadata**: Specifies symlinks for Linux (e.g., `libcuda.so.1`) to ensure the loader finds ZLUDA when an application requests CUDA [zluda/Cargo.toml:51-55]().

**Sources:** [zluda/Cargo.toml:1-58]()

---

## Offline Tools and Infrastructure

ZLUDA provides several standalone binaries for development and deployment.

### compiler (zoc)
An offline compiler tool (`zoc`) that allows users to compile PTX files to LLVM IR or AMD GPU binaries without running a full CUDA application.
- **Dependencies**: `ptx`, `ptx_parser`, `llvm_zluda` [compiler/Cargo.toml:14-17]().

### ptxas
A replacement for NVIDIA's `ptxas` tool. It accepts standard CUDA compiler flags (like `-arch`, `-O`, `-lineinfo`) and routes the input through the ZLUDA translation pipeline [ptxas/src/main.rs:3-20]().

### zluda_precompile
A utility for scanning directories to find and pre-compile CUDA fatbins embedded in ELF or PE (Windows) binaries.
- **Functionality**: Uses `goblin` to parse ELF/PE headers and locate the `.nv_fatbin` or `.nv_fatb` sections [zluda_precompile/src/main.rs:137-184]().
- **Parallelism**: Uses `rayon` to parallelize the extraction and compilation process [zluda_precompile/src/main.rs:57-64]().

**Sources:** [compiler/Cargo.toml:1-23](), [ptxas/src/main.rs:1-51](), [zluda_precompile/src/main.rs:1-184]()

---

## Build Profiles and Optimization

The workspace defines specific profiles to balance build speed and runtime performance:

| Profile | Purpose | Configuration |
|---------|---------|---------------|
| `release-lto` | Maximum performance production builds | `lto = true`, `codegen-units = 1` [Cargo.toml:54-57]() |
| `dev-llvm` | Debugging the compiler backend | Inherits `dev`, allows LLVM debug symbols [Cargo.toml:63-64]() |
| `xtask` (dev) | Fast build automation | `opt-level = 2` even in development [Cargo.toml:69-70]() |

The `xtask` crate is a dedicated build tool that handles complex tasks like zipping releases and managing the LLVM build environment [xtask/Cargo.toml:1-21]().

**Sources:** [Cargo.toml:54-71](), [xtask/Cargo.toml:1-21]()

---

# Page: Build System (xtask)

# Build System (xtask)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rocm_setup_build.sh](.github/workflows/rocm_setup_build.sh)
- [compiler/Cargo.toml](compiler/Cargo.toml)
- [compiler/src/main.rs](compiler/src/main.rs)
- [cuda_types/Cargo.toml](cuda_types/Cargo.toml)
- [cuda_types/src/cusparse.rs](cuda_types/src/cusparse.rs)
- [ext/hip_runtime-sys/build.rs](ext/hip_runtime-sys/build.rs)
- [ext/hip_runtime-sys/src/lib.rs](ext/hip_runtime-sys/src/lib.rs)
- [ptxas/Cargo.toml](ptxas/Cargo.toml)
- [ptxas/src/main.rs](ptxas/src/main.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/main.rs](xtask/src/main.rs)
- [zluda/build.rs](zluda/build.rs)
- [zluda_bindgen/src/main.rs](zluda_bindgen/src/main.rs)
- [zluda_common/Cargo.toml](zluda_common/Cargo.toml)
- [zluda_precompile/Cargo.toml](zluda_precompile/Cargo.toml)
- [zluda_precompile/src/main.rs](zluda_precompile/src/main.rs)

</details>



This document describes ZLUDA's custom build automation system implemented in the `xtask` crate, the build profile configurations, and the compiler tools (`zoc`, `ptxas`) that support offline compilation and development workflows.

For information about the workspace organization and crate structure, see [Workspace Organization](#8.1). For CI/CD pipeline configuration, see [CI/CD Pipelines](#8.3).

## Overview

ZLUDA uses the **xtask pattern**, a Rust convention for custom build automation that avoids external build scripts or make files. The `xtask` crate provides a `cargo xtask` command that handles:

- Building all workspace crates with appropriate configurations [xtask/src/main.rs:11-15]()
- Packaging binaries and libraries into distribution archives [xtask/src/main.rs:14-15]()
- Generating platform-specific artifacts (`.tar.gz` for Linux, `.zip` for Windows) [xtask/Cargo.toml:14-21]()
- Managing symlinks and metadata-driven file mappings [xtask/src/main.rs:122-135]()

Sources: [xtask/src/main.rs:1-15](), [xtask/Cargo.toml:1-21]()

Title: xtask Build Automation Flow
```mermaid
graph TB
    Developer["Developer"]
    CargoXtask["cargo xtask"]
    XtaskCrate["xtask crate"]
    CargoMetadata["cargo_metadata"]
    WorkspaceManifest["Cargo.toml workspace"]
    BuildProcess["cargo build"]
    Artifacts["Distribution Artifacts"]
    
    Developer -->|"cargo xtask zip"| CargoXtask
    CargoXtask -->|"executes"| XtaskCrate
    XtaskCrate -->|"reads workspace metadata"| CargoMetadata
    CargoMetadata -->|"parses"| WorkspaceManifest
    XtaskCrate -->|"invokes"| BuildProcess
    BuildProcess -->|"produces"| Artifacts
    
    Artifacts --> LinuxTar["zluda-linux-*.tar.gz"]
    Artifacts --> WindowsZip["zluda-windows-*.zip"]
```
Sources: [xtask/src/main.rs:1-81](), [xtask/Cargo.toml:1-21]()

## xtask Crate Architecture

The `xtask` crate is a standard Rust binary that provides build automation functionality. It uses several key dependencies:

| Dependency | Purpose |
|------------|---------|
| `bpaf` | Command-line argument parsing with derive macros [xtask/Cargo.toml:8]() |
| `cargo_metadata` | Introspecting workspace structure and crate metadata [xtask/Cargo.toml:9]() |
| `serde_json` | Reading/writing JSON configuration [xtask/Cargo.toml:11]() |
| `pathdiff` | Computing relative paths between directories [xtask/Cargo.toml:12]() |
| `flate2` + `tar` | Creating `.tar.gz` archives (Unix) [xtask/Cargo.toml:14-16]() |
| `zip` + `time` | Creating `.zip` archives (Windows) [xtask/Cargo.toml:18-20]() |

The crate reads custom metadata from `Cargo.toml` files using the `[package.metadata.zluda]` section to determine:
- Which symlinks to create for Linux shared libraries [xtask/src/main.rs:122-135]()
- Additional files to include in distributions [xtask/src/main.rs:162-179]()
- Debug-only binaries that shouldn't be included in release builds [compiler/Cargo.toml:21-22]()

Sources: [xtask/Cargo.toml:1-21](), [xtask/src/main.rs:44-81]()

Title: xtask Metadata Processing Pipeline
```mermaid
graph LR
    XtaskBinary["xtask binary"]
    BpafParser["bpaf CLI parser"]
    MetadataReader["cargo_metadata API"]
    PackageToml["package.metadata.zluda"]
    Archiver["Platform archiver"]
    
    XtaskBinary -->|"parses arguments"| BpafParser
    XtaskBinary -->|"reads workspace"| MetadataReader
    MetadataReader -->|"extracts"| PackageToml
    PackageToml -->|"linux_symlinks"| Archiver
    PackageToml -->|"windows_extra_files"| Archiver
    PackageToml -->|"debug_only flag"| Archiver
    
    Archiver --> TarGz["tar + gzip (Linux)"]
    Archiver --> Zip["zip (Windows)"]
```
Sources: [xtask/src/main.rs:53-81](), [xtask/Cargo.toml:1-21]()

## Build Profiles

ZLUDA defines four build profiles to handle different development and optimization scenarios. The `xtask` binary itself is always optimized to ensure build automation remains fast.

Title: Build Profile Hierarchy
```mermaid
graph TB
    subgraph "Build Profiles"
        Dev["dev (default)<br/>LLVM: Release<br/>Rust: Debug"]
        DevLLVM["dev-llvm<br/>LLVM: Debug<br/>Rust: Debug"]
        Release["release<br/>Standard optimizations"]
        ReleaseLTO["release-lto<br/>LTO enabled<br/>codegen-units = 1"]
    end
    
    Dev -->|"Fast iteration"| UseCase1["Development"]
    DevLLVM -->|"LLVM debugging"| UseCase2["PTX compiler debugging"]
    Release -->|"Standard release"| UseCase3["Testing"]
    ReleaseLTO -->|"CI/Release artifacts"| UseCase4["Distribution"]
    
    Note["xtask is always opt-level=2<br/>for fast build times"]
```
Sources: [xtask/src/main.rs:34-42](), [compiler/Cargo.toml:21-22]()

### Profile Configurations

#### `dev` (default)
- **Purpose**: Fast iteration during development.
- **LLVM**: Built in Release mode (controlled by CMake, not Cargo).
- **Rust**: Debug mode with standard settings.
- **Rationale**: LLVM in debug mode is prohibitively slow, making development impossible.

#### `dev-llvm`
- **Purpose**: Debugging LLVM code generation issues.
- **LLVM**: Built in Debug mode with debug symbols.
- **Rust**: Debug mode.
- **Usage**: `cargo build --profile dev-llvm`.

#### `release`
- **Purpose**: Standard release builds for testing.
- **Optimizations**: Standard Rust release optimizations.

#### `release-lto`
- **Purpose**: Maximum optimization for distribution artifacts.
- **LTO**: Enabled.
- **Code generation**: Single compilation unit (`codegen-units = 1`).

Sources: [xtask/src/main.rs:34-42]()

## Compiler Tools

ZLUDA includes specialized compiler-related tools in the workspace for both JIT and offline compilation.

Title: Compiler Tool Relationships
```mermaid
graph TB
    subgraph "Compiler Tools"
        ZOC["zoc (compiler/src/main.rs)<br/>Offline PTX compiler"]
        PTXAS["ptxas (ptxas/src/main.rs)<br/>PTX assembler stub"]
        Precompile["zluda_precompile (zluda_precompile/src/main.rs)<br/>Batch precompiler"]
    end
    
    PTX["PTX source code"]
    AMDBinary["AMD GPU binary"]
    AppBinary["Application binary (ELF/PE)"]
    
    PTX -->|"compiles"| ZOC
    ZOC -->|"produces"| AMDBinary
    
    PTX -->|"assembles"| PTXAS
    PTXAS -->|"pass-through (copies input)"| AMDBinary
    
    AppBinary -->|"scans for fatbins"| Precompile
    Precompile -->|"uses cuModuleLoadData"| ZLUDARuntime["ZLUDA runtime"]
    ZLUDARuntime -->|"compiles & caches"| AMDBinary
```
Sources: [compiler/src/main.rs:37-101](), [ptxas/src/main.rs:1-51](), [zluda_precompile/src/main.rs:1-299]()

### zoc - ZLUDA Offline Compiler

The `zoc` binary (`compiler` crate) compiles PTX source code to AMD GPU binaries outside of the ZLUDA runtime [compiler/src/main.rs:9-10]().

- **Target Architecture**: Defaults to `gfx1100` if not specified or detected via HIP [compiler/src/main.rs:14, 150-157]().
- **Pipeline**: PTX -> AST -> LLVM IR -> Linked Bitcode -> AMDGPU Binary [compiler/src/main.rs:78-97, 103-132]().
- **HIP Integration**: Uses `libloading` to dynamically load `amdhip64` to detect the current GPU architecture [compiler/src/main.rs:172-218]().

Sources: [compiler/src/main.rs:37-157](), [compiler/Cargo.toml:1-20]()

### ptxas - Stub Assembler

The `ptxas` binary provides a command-line interface compatible with NVIDIA's `ptxas` tool but simply copies the input to output [ptxas/src/main.rs:1-51](). This allows ZLUDA to be used as a drop-in replacement in build systems that invoke `ptxas` directly, deferring actual compilation to JIT time.

Sources: [ptxas/src/main.rs:1-51](), [ptxas/Cargo.toml:1-18]()

### zluda_precompile - Batch Precompiler

The `zluda_precompile` tool scans directories for binaries containing CUDA fatbins and forces their compilation by loading them through ZLUDA [zluda_precompile/src/main.rs:1-299]().

- **Binary Detection**: Supports ELF and PE (Windows) binary formats [zluda_precompile/src/main.rs:1-299]().
- **Compilation Trigger**: Uses `cuModuleLoadData` to trigger the ZLUDA JIT compiler and populate the cache [zluda_precompile/src/main.rs:1-299]().

Sources: [zluda_precompile/src/main.rs:1-299](), [zluda_precompile/Cargo.toml:1-23]()

## Artifact Generation

The `xtask` crate generates platform-specific distribution archives.

### Linux Artifacts
- **Archive format**: `.tar.gz` [xtask/Cargo.toml:14-16]()
- **Shared libraries**: Includes `libnvcuda.so`, `libcublas.so`, etc. [xtask/src/main.rs:105]()
- **Symlinks**: Automatically created based on crate metadata (e.g., `libcuda.so.1` -> `libnvcuda.so`) [xtask/src/main.rs:122-135]().

### Windows Artifacts
- **Archive format**: `.zip` [xtask/Cargo.toml:18-20]()
- **DLLs**: Includes `nvcuda.dll`, `cublas.dll`, etc. [xtask/src/main.rs:114]()
- **Delay Loading**: Windows builds use delay loading for `amdhip64_7.dll` to allow ZLUDA to start even if ROCm is missing [zluda/build.rs:4-10]().

Sources: [xtask/src/main.rs:83-115](), [zluda/build.rs:1-17]()

## Usage Examples

### Creating Distribution Archives
```bash
# Create platform-specific archives
cargo xtask zip
```
Sources: [xtask/src/main.rs:14-15]()

### Using the Offline Compiler
```bash
# Compile PTX to AMDGPU bitcode
zoc --arch gfx1100 --output ./output kernel.ptx
```
Sources: [compiler/src/main.rs:16-35]()

### Setting up ROCm Environment
The build system expects a standard ROCm installation on Linux, typically in `/opt/rocm` [.github/workflows/rocm_setup_build.sh:14-16]().
```bash
# Example installation of build dependencies
apt install rocm-llvm-dev hip-dev rocblas-dev miopen-hip-dev
```
Sources: [.github/workflows/rocm_setup_build.sh:1-18]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/zluda_dump.yml](.github/ISSUE_TEMPLATE/zluda_dump.yml)
- [.github/workflows/nightly_tests.yml](.github/workflows/nightly_tests.yml)
- [.github/workflows/pr_master.yml](.github/workflows/pr_master.yml)
- [.github/workflows/push_master.yml](.github/workflows/push_master.yml)
- [.github/workflows/rocm_setup_run.sh](.github/workflows/rocm_setup_run.sh)
- [.github/workflows/trigger_nightly_tests.yml](.github/workflows/trigger_nightly_tests.yml)

</details>



This document describes ZLUDA's continuous integration and continuous deployment infrastructure implemented using GitHub Actions. The CI/CD system consists of four main workflows that handle code quality checks, build automation, artifact generation, and comprehensive testing across both Linux and Windows platforms.

For information about the build system and tools like `xtask`, see [Build System (8.2)](). For details about the test frameworks themselves, see [Testing and Validation (9)]().

## Workflow Architecture

ZLUDA's CI/CD infrastructure consists of four GitHub Actions workflows that execute different stages of validation, building, and testing:

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>to master"]
        Push["Push to<br/>master"]
        Schedule["Daily Cron<br/>08:00 UTC"]
        Manual["workflow_dispatch<br/>(manual trigger)"]
    end
    
    subgraph "Workflows"
        PRWorkflow["pr_master.yml<br/>Code Quality + Build"]
        PushWorkflow["push_master.yml<br/>Build + Release"]
        TriggerWorkflow["trigger_nightly_tests.yml<br/>Nightly Scheduler"]
        NightlyWorkflow["nightly_tests.yml<br/>PTX Test Suite"]
    end
    
    subgraph "Jobs"
        Whitespace["check_whitespace"]
        Formatting["formatting"]
        BuildLinux["build_linux"]
        BuildWindows["build_windows"]
        BuildTests["build_tests"]
        RunTests["run_tests"]
        CheckLastRun["check_last_nightly_run"]
        NightlyRun["run_tests (24 shards)"]
    end
    
    subgraph "Outputs"
        Artifacts["Workflow Artifacts<br/>zluda-linux-*, zluda-windows-*"]
        PreRelease["GitHub Pre-Release<br/>v*-preview.*"]
        TestLogs["Test Logs<br/>output_*.log"]
    end
    
    PR --> PRWorkflow
    Push --> PushWorkflow
    Schedule --> TriggerWorkflow
    Manual --> NightlyWorkflow
    
    PRWorkflow --> Whitespace
    PRWorkflow --> Formatting
    PRWorkflow --> BuildLinux
    PRWorkflow --> BuildWindows
    PRWorkflow --> BuildTests
    PRWorkflow --> RunTests
    
    PushWorkflow --> BuildLinux
    PushWorkflow --> BuildWindows
    PushWorkflow --> BuildTests
    PushWorkflow --> RunTests
    
    TriggerWorkflow --> CheckLastRun
    CheckLastRun --> NightlyWorkflow
    
    NightlyWorkflow --> NightlyRun
    
    BuildLinux --> Artifacts
    BuildWindows --> Artifacts
    BuildLinux --> PreRelease
    BuildWindows --> PreRelease
    NightlyRun --> TestLogs
```

**Workflow Triggers and Job Matrix**

| Workflow | Trigger | Linux Build | Windows Build | Unit Tests | PTX Tests | Artifacts |
|----------|---------|-------------|---------------|------------|-----------|-----------|
| `pr_master.yml` | Pull Request | ✓ | ✓ | ✓ | ✗ | Temporary |
| `push_master.yml` | Push to master | ✓ | ✓ | ✓ | ✗ | Pre-release |
| `trigger_nightly_tests.yml` | Daily 08:00 UTC | ✗ | ✗ | ✗ | Triggers | N/A |
| `nightly_tests.yml` | workflow_call | ✗ | ✗ | ✗ | ✓ (24 shards) | Test logs |

**Sources:** [.github/workflows/pr_master.yml:1-158](), [.github/workflows/push_master.yml:1-175](), [.github/workflows/trigger_nightly_tests.yml:1-23](), [.github/workflows/nightly_tests.yml:1-60]()

## Pull Request Validation

The `pr_master.yml` workflow runs on every pull request to the `master` branch, performing code quality checks and validating that the code builds successfully on both platforms.

### Quality Gates

The workflow begins with two quality check jobs that run in parallel:

1.  **Whitespace Check (`check_whitespace`)**: Uses `fdfind` to scan all files (excluding binaries like `.bc`, `.exe`, `.lib` and external dependencies in `ext/detours`) and ensures no trailing whitespace exists. The check uses `diff` to compare files before and after applying `sed` transformations [.github/workflows/pr_master.yml:16-36]().
2.  **Formatting Check (`formatting`)**: Validates Rust code formatting using `rustfmt`. Uses the `actions-rust-lang/rustfmt` action with `rustfmt` component [.github/workflows/pr_master.yml:37-45]().

### Build Matrix

After quality checks pass, the workflow executes parallel build jobs:

```mermaid
graph LR
    subgraph "Build Jobs"
        Linux["build_linux<br/>ubuntu-22.04"]
        Windows["build_windows<br/>windows-2022"]
        Tests["build_tests<br/>gpu_small runner"]
    end
    
    subgraph "Build Steps"
        Linux --> LinuxROCm["Install ROCm<br/>rocm_setup_build.sh"]
        Linux --> LinuxBuild["cargo xtask zip<br/>--profile release"]
        Linux --> LinuxArtifact["Upload Artifact<br/>zluda-linux-SHA"]
        
        Windows --> WinBuild["cargo xtask zip<br/>--profile release"]
        Windows --> WinArtifact["Upload Artifact<br/>zluda-windows-SHA"]
        
        Tests --> TestsROCm["Install ROCm<br/>rocm_setup_build.sh"]
        Tests --> TestsBuild["cargo export<br/>--features ci_build"]
        Tests --> TestsArtifact["Upload Artifact<br/>tests"]
    end
    
    subgraph "Run Tests"
        RunTests["run_tests<br/>gpu_small runner"]
        RunTests --> Download["Download test artifacts"]
        RunTests --> Execute["Execute all test binaries"]
    end
    
    TestsArtifact --> RunTests
```

**Build Configuration**

| Environment Variable | PR Value | Purpose |
|---------------------|----------|---------|
| `CARGO_PROFILE` | `release` | Build profile to use [.github/workflows/pr_master.yml:8]() |
| `SCCACHE_GHA_ENABLED` | `"true"` | Enable sccache caching [.github/workflows/pr_master.yml:9]() |
| `RUSTC_WRAPPER` | `"sccache"` | Use sccache for compilation caching [.github/workflows/pr_master.yml:10]() |
| `ROCM_VERSION` | `"6.3.4"` | ROCm version for AMD GPU support [.github/workflows/pr_master.yml:12]() |
| `AMDGPU_VERSION` | `"31.20"` | AMDGPU driver version [.github/workflows/pr_master.yml:13]() |

**Sources:** [.github/workflows/pr_master.yml:6-14](), [.github/workflows/pr_master.yml:46-92]()

### AMD GPU Unit Tests

The `build_tests` job compiles unit tests for AMD GPU execution:

1.  **Test Compilation**: Uses `cargo export` to build test binaries with the `ci_build` feature flag [.github/workflows/pr_master.yml:118-120]().
2.  **Exclusions**: Excludes crates that don't need testing: `cuda_macros`, `ptx_parser_macros`, `zluda_inject`, `zluda_redirect` [.github/workflows/pr_master.yml:121-124]().
3.  **Binary Extraction**: Runs `move_tests.sh` script to organize test executables into `target/amdgpu` directory [.github/workflows/pr_master.yml:126]().
4.  **Stripping**: Strips debug symbols to reduce artifact size [.github/workflows/pr_master.yml:127]().

The `run_tests` job executes on a `gpu_small` runner with AMD GPU access. It downloads the artifacts and iterates through all executables, passing `_amdgpu` as an argument to select the AMD GPU backend variant of the tests [.github/workflows/pr_master.yml:151-157]().

**Sources:** [.github/workflows/pr_master.yml:93-158]()

## Master Branch Pipeline

The `push_master.yml` workflow executes on every push to the `master` branch, building release artifacts and publishing them as GitHub pre-releases.

### Build Profile and Optimization

Unlike PR validation, master builds use the `release-lto` profile for maximum optimization [.github/workflows/push_master.yml:9](). This enables Link-Time Optimization (LTO) for smaller binaries and better performance.

### Linux Build and Release

The Linux build job performs several additional steps beyond the PR workflow:

1.  **Checkout**: Fetches full depth and tags to properly calculate versions [.github/workflows/push_master.yml:26-28]().
2.  **Build**: Executes `cargo xtask zip --profile release-lto` [.github/workflows/push_master.yml:38]().
3.  **Version Calculation**: Calculates the next preview version based on the latest tag and commit offset [.github/workflows/push_master.yml:51-54]().
4.  **Release**: Uses `ncipollo/release-action` to create a GitHub pre-release [.github/workflows/push_master.yml:56-64]().

**Version Calculation Logic**
```bash
latest_tag=$(git tag -l "v*" | grep -E "^v[0-9]+$" | sort -V | tail -n 1)
next_version="$((${latest_tag:1} + 1))"
offset=$(git rev-list $latest_tag..HEAD --count)
echo "VERSION=$next_version-preview.$offset" >> $GITHUB_OUTPUT
```
This generates version strings like `v5-preview.113` where `5` is the next version and `113` is the commit offset [.github/workflows/push_master.yml:51-54]().

**Sources:** [.github/workflows/push_master.yml:17-64]()

### Windows Build and Release

The Windows build follows a similar pattern but uses PowerShell for path manipulation and SHA extraction [.github/workflows/push_master.yml:83-85](). It also creates a pre-release with the calculated version string [.github/workflows/push_master.yml:91-109]().

**Sources:** [.github/workflows/push_master.yml:65-109]()

## Nightly Test Suite

The nightly test infrastructure executes comprehensive PTX compatibility tests from the separate `vosen/ptx_tests` repository against the latest ZLUDA build.

### Trigger Mechanism

The `trigger_nightly_tests.yml` workflow runs on a daily schedule (cron: `0 8 * * *`) [.github/workflows/trigger_nightly_tests.yml:1-5]().

**Deduplication Logic**
The workflow queries the GitHub API to check the SHA of the last completed nightly run [.github/workflows/trigger_nightly_tests.yml:12-18](). It only triggers a new run if the current `master` SHA differs from the last tested SHA [.github/workflows/trigger_nightly_tests.yml:21-22]().

**Sources:** [.github/workflows/trigger_nightly_tests.yml:1-23]()

### Parallel Test Execution

The `nightly_tests.yml` workflow executes PTX tests in 24 parallel shards on a `gpu_large` runner [.github/workflows/nightly_tests.yml:9-13]().

1.  **Environment Setup**: Installs ROCm using `rocm_setup_run.sh` [.github/workflows/nightly_tests.yml:21-22]().
2.  **ZLUDA Retrieval**: Downloads the latest Linux pre-release artifact using `robinraju/release-downloader` [.github/workflows/nightly_tests.yml:26-32]().
3.  **Sharding Logic**: Spawns 24 background processes, each running a subset of tests [.github/workflows/nightly_tests.yml:40-43]().
    ```bash
    for i in $(seq 0 $((${{ env.TEST_THREADS }} - 1))); do
      cargo run -r -- zluda/libcuda.so.1 --shard-index $i --shard-count ${{ env.TEST_THREADS }} > output_$i.log 2>&1 &
      pids+=($!)
    done
    ```
4.  **Log Collection**: Collects `output_*.log` from all shards and uploads them as artifacts [.github/workflows/nightly_tests.yml:55-60]().

**Sources:** [.github/workflows/nightly_tests.yml:1-60]()

## ROCm Environment Setup

ZLUDA requires AMD ROCm software stack for both build-time and runtime. Two separate scripts handle different dependency sets.

### Runtime ROCm Installation

The `rocm_setup_run.sh` script installs minimal runtime dependencies for test execution:

```mermaid
graph TB
    InstallPrereqs["Install Prerequisites<br/>gpg, zstd, unzip, linux-headers"]
    AddROCmRepo["Add ROCm Repository<br/>repo.radeon.com GPG key"]
    AddRepos["Configure APT Sources<br/>rocm.list, amdgpu.list"]
    PinPriority["Set APT Priority<br/>Pin-Priority: 600"]
    InstallPackages["Install Runtime Packages<br/>amdgpu-dkms, hip-runtime-amd, rocm-smi-lib"]
    ConfigurePath["Configure Environment<br/>PATH, LD_LIBRARY_PATH"]
    SetupUdev["Setup udev Rules<br/>GPU device permissions"]
    LoadModule["Load amdgpu Module<br/>modprobe amdgpu"]
    
    InstallPrereqs --> AddROCmRepo
    AddROCmRepo --> AddRepos
    AddRepos --> PinPriority
    PinPriority --> InstallPackages
    InstallPackages --> ConfigurePath
    ConfigurePath --> SetupUdev
    SetupUdev --> LoadModule
```

**Package Installation**
The script installs `amdgpu-dkms`, `hip-runtime-amd`, and `rocm-smi-lib` [.github/workflows/rocm_setup_run.sh:18](). It also configures udev rules to grant access to `/dev/kfd` and `/dev/dri/renderD*` to all users [.github/workflows/rocm_setup_run.sh:24-27]().

**Sources:** [.github/workflows/rocm_setup_run.sh:1-29]()

## Artifact Management

### Naming and Retention

All artifacts include the short commit SHA for traceability.

| Artifact Type | Retention | Source |
|---------------|-----------|--------|
| `zluda-linux-{SHA}` | Default | `push_master.yml` [.github/workflows/push_master.yml:46]() |
| `zluda-windows-{SHA}` | Default | `push_master.yml` [.github/workflows/push_master.yml:89]() |
| `tests` | 7 days | `pr_master.yml` [.github/workflows/pr_master.yml:134]() |
| `output_logs` | Default | `nightly_tests.yml` [.github/workflows/nightly_tests.yml:59]() |

**Sources:** [.github/workflows/pr_master.yml:128-134](), [.github/workflows/push_master.yml:43-47](), [.github/workflows/nightly_tests.yml:55-60]()

---

# Page: ROCm Environment Setup

# ROCm Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/workflows/nightly_tests.yml](.github/workflows/nightly_tests.yml)
- [.github/workflows/pr_master.yml](.github/workflows/pr_master.yml)
- [.github/workflows/push_master.yml](.github/workflows/push_master.yml)
- [.github/workflows/rocm_setup_run.sh](.github/workflows/rocm_setup_run.sh)
- [.github/workflows/trigger_nightly_tests.yml](.github/workflows/trigger_nightly_tests.yml)
- [cuda_macros/src/nvml.rs](cuda_macros/src/nvml.rs)
- [ext/rocm_smi-sys/src/lib.rs](ext/rocm_smi-sys/src/lib.rs)
- [format/src/format_generated_nvml.rs](format/src/format_generated_nvml.rs)
- [zluda/src/os_unix.rs](zluda/src/os_unix.rs)
- [zluda_bindgen/build/cuda_wrapper.h](zluda_bindgen/build/cuda_wrapper.h)
- [zluda_ml/Cargo.toml](zluda_ml/Cargo.toml)

</details>



## Purpose and Scope

This document describes how ZLUDA configures ROCm (AMD's GPU computing platform) in development and CI environments. It covers version pinning, package installation scripts, build vs runtime dependencies, and GPU device access configuration. For information about the CI pipelines that use these setups, see [CI/CD Pipelines](#8.3). For details on the build tools themselves, see [Build System (xtask)](#8.2).

## Version Pinning Strategy

ZLUDA pins specific ROCm and AMDGPU driver versions across all CI workflows to ensure reproducible builds and test results.

```mermaid
graph LR
    subgraph "CI Workflows"
        Nightly[".github/workflows/nightly_tests.yml"]
        Push[".github/workflows/push_master.yml"]
        PR[".github/workflows/pr_master.yml"]
    end
    
    subgraph "Version Constants"
        ROCM["ROCM_VERSION: 6.3.4"]
        AMDGPU["AMDGPU_VERSION: 31.20"]
    end
    
    subgraph "Setup Scripts"
        BuildScript["rocm_setup_build.sh"]
        RunScript["rocm_setup_run.sh"]
    end
    
    Nightly --> ROCM
    Nightly --> AMDGPU
    Push --> ROCM
    Push --> AMDGPU
    PR --> ROCM
    PR --> AMDGPU
    
    ROCM --> BuildScript
    ROCM --> RunScript
    AMDGPU --> RunScript
```

**Version Configuration**

| Workflow | ROCm Version | AMDGPU Version | Purpose |
|----------|--------------|----------------|---------|
| `nightly_tests.yml` | 6.3.4 | 31.20 | Test execution with runtime |
| `push_master.yml` | 6.3.4 | 31.20 | Build artifacts + unit tests |
| `pr_master.yml` | 6.3.4 | 31.20 | PR validation builds + tests |

Sources: [.github/workflows/nightly_tests.yml:7-8](), [.github/workflows/push_master.yml:13-14](), [.github/workflows/pr_master.yml:12-13]()

## Build Environment Setup

The `rocm_setup_build.sh` script installs the minimal set of ROCm packages required to **compile** ZLUDA but not necessarily run it.

```mermaid
graph TB
    Script["rocm_setup_build.sh"]
    
    subgraph "Repository Configuration"
        GPG["GPG key installation"]
        AptSource["Add ROCm apt repository"]
        PinPriority["Set pin priority 600"]
    end
    
    subgraph "Build Dependencies"
        SMI["rocm-smi-lib<br/>GPU management"]
        LLVM["rocm-llvm-dev<br/>LLVM compiler"]
        HIPRuntime["hip-runtime-amd<br/>HIP runtime"]
        HIPDev["hip-dev<br/>HIP headers"]
        ROCBlas["rocblas-dev<br/>BLAS headers"]
        HIPBlasLt["hipblaslt-dev<br/>GEMM headers"]
        MIOpen["miopen-hip-dev<br/>DNN headers"]
    end
    
    subgraph "System Configuration"
        Path["PATH=/opt/rocm/bin"]
        LDConfig["ld.so.conf.d/rocm.conf"]
    end
    
    Script --> GPG
    Script --> AptSource
    Script --> PinPriority
    
    Script --> SMI
    Script --> LLVM
    Script --> HIPRuntime
    Script --> HIPDev
    Script --> ROCBlas
    Script --> HIPBlasLt
    Script --> MIOpen
    
    Script --> Path
    Script --> LDConfig
```

**Installation Process**

1. **Repository Setup** ([.github/workflows/rocm_setup_run.sh:8-14]())
   - Downloads and installs ROCm GPG key to `/etc/apt/keyrings/rocm.gpg`
   - Adds ROCm apt repository pointing to `https://repo.radeon.com/rocm/apt/$ROCM_VERSION`
   - Sets package priority to 600 via `/etc/apt/preferences.d/rocm-pin-600`

2. **Package Installation** ([.github/workflows/rocm_setup_run.sh:18]())
   ```bash
   apt install -y amdgpu-dkms hip-runtime-amd rocm-smi-lib
   ```

3. **System Configuration** ([.github/workflows/rocm_setup_run.sh:19-21]())
   - Adds `/opt/rocm/bin` to system PATH via `/etc/profile.d/rocm.sh`
   - Registers `/opt/rocm/lib` in dynamic linker via `/etc/ld.so.conf.d/rocm.conf`
   - Runs `ldconfig` to update shared library cache

**Usage in CI**

| Workflow | Invocation | Context |
|----------|-----------|---------|
| `pr_master.yml` | Line 56 | Linux build job |
| `push_master.yml` | Line 32 | Linux build job |
| `push_master.yml` | Line 129 | AMD GPU test build |

Sources: [.github/workflows/rocm_setup_run.sh:1-21](), [.github/workflows/pr_master.yml:55-56](), [.github/workflows/push_master.yml:31-32]()

## Runtime Environment Setup

The `rocm_setup_run.sh` script installs ROCm packages plus kernel drivers needed to **execute** GPU code during testing.

```mermaid
graph TB
    Script["rocm_setup_run.sh"]
    
    subgraph "Additional Prerequisites"
        Headers["linux-headers-$(uname -r)"]
        Modules["linux-modules-extra-$(uname -r)"]
        Utils["gpg, zstd, unzip"]
    end
    
    subgraph "Repository Configuration"
        ROCMRepo["ROCm apt repository<br/>noble main"]
        AMDGPURepo["AMDGPU apt repository<br/>$AMDGPU_VERSION"]
    end
    
    subgraph "Runtime Packages"
        DKMS["amdgpu-dkms<br/>Kernel driver"]
        HIPRt["hip-runtime-amd<br/>Runtime only"]
        SMILib["rocm-smi-lib<br/>Management"]
    end
    
    subgraph "GPU Access Configuration"
        UdevRules["/etc/udev/rules.d/70-amdgpu.rules"]
        KFDAccess["kfd device MODE=0666"]
        RenderAccess["renderD* MODE=0666"]
        ModProbe["modprobe amdgpu"]
    end
    
    Script --> Headers
    Script --> Modules
    Script --> Utils
    
    Script --> ROCMRepo
    Script --> AMDGPURepo
    
    Script --> DKMS
    Script --> HIPRt
    Script --> SMILib
    
    Script --> UdevRules
    UdevRules --> KFDAccess
    UdevRules --> RenderAccess
    Script --> ModProbe
```

**Key Differences from Build Setup**

1. **Dual Repository Configuration** ([.github/workflows/rocm_setup_run.sh:11-12]())
   - ROCm repository: For runtime libraries (ROCm 6.3.4)
   - AMDGPU repository: For kernel drivers (AMDGPU 31.20)
   - Both use Ubuntu "noble" (24.04) distribution

2. **Kernel Driver Installation** ([.github/workflows/rocm_setup_run.sh:6,18]())
   - Installs `linux-headers` and `linux-modules-extra` for current kernel
   - Installs `amdgpu-dkms` package (Dynamic Kernel Module Support)
   - Loads driver via `modprobe amdgpu`

3. **GPU Device Access** ([.github/workflows/rocm_setup_run.sh:24-29]())
   ```bash
   # /etc/udev/rules.d/70-amdgpu.rules
   KERNEL=="kfd", MODE="0666"
   SUBSYSTEM=="drm", KERNEL=="renderD*", MODE="0666"
   ```
   - Grants world-readable/writable access to KFD (Kernel Fusion Driver) device
   - Grants access to DRM render nodes for compute workloads
   - Triggers `udevadm control --reload-rules && udevadm trigger`

**Runtime-Only Packages**

The runtime setup deliberately omits development headers (`-dev` packages) since tests run against pre-compiled binaries:

- ✅ `hip-runtime-amd` (runtime library)
- ❌ `hip-dev` (headers, not needed)
- ✅ `amdgpu-dkms` (kernel driver)
- ❌ `rocm-llvm-dev` (compiler, not needed)

Sources: [.github/workflows/rocm_setup_run.sh:1-29](), [.github/workflows/nightly_tests.yml:22](), [.github/workflows/push_master.yml:162]()

## Rust FFI Bindings to ROCm

ZLUDA interfaces with ROCm through several Rust FFI binding crates located in the `ext/` directory.

```mermaid
graph TD
    subgraph "ZLUDA Core Crates"
        ZLUDA["zluda"]
        BLAS["zluda_blas"]
        DNN["zluda_dnn"]
        FFT["zluda_fft"]
        Types["cuda_types"]
        ML["zluda_ml"]
    end
    
    subgraph "FFI Binding Crates"
        HIP["hip_runtime-sys"]
        ROCBlas["rocblas-sys"]
        HIPBlasLt["hipblaslt-sys"]
        MIOpen["miopen-sys"]
        RSMI["rocm_smi-sys"]
    end
    
    subgraph "ROCm Libraries"
        LibHIP["/opt/rocm/lib/libamdhip64.so"]
        LibROCBlas["/opt/rocm/lib/librocblas.so"]
        LibHIPBlasLt["/opt/rocm/lib/libhipblaslt.so"]
        LibMIOpen["/opt/rocm/lib/libMIOpen.so"]
        LibRSMI["/opt/rocm/lib/librocm_smi64.so"]
    end
    
    ZLUDA --> HIP
    BLAS --> HIP
    BLAS --> ROCBlas
    BLAS --> HIPBlasLt
    DNN --> HIP
    DNN --> MIOpen
    ML --> RSMI
    Types --> HIP
    Types --> ROCBlas
    Types --> HIPBlasLt
    Types --> MIOpen
    
    RSMI --> LibRSMI
```

**Binding Crate Configuration**

Each `-sys` crate links dynamically to its corresponding ROCm library:

| Crate | ROCm Library | Source File | Purpose |
|-------|--------------|-------------|---------|
| `rocm_smi-sys` | `librocm_smi64.so` | [ext/rocm_smi-sys/src/lib.rs:1-15]() | GPU management API |
| `zluda_ml` | `libnvidia-ml.so` (symlink) | [zluda_ml/Cargo.toml:20-23]() | NVML emulation via ROCm SMI |

**NVML Emulation via ROCm SMI**

The `zluda_ml` crate emulates the NVIDIA Management Library (NVML) by mapping it to `rocm_smi-sys` on Unix platforms ([zluda_ml/Cargo.toml:16-17]()):

```toml
[target.'cfg(unix)'.dependencies]
rocm_smi-sys = { path = "../ext/rocm_smi-sys" }
```

The `rocm_smi-sys` crate contains automatically generated bindings for constants like `RSMI_MAX_NUM_FREQUENCIES` and types like `rsmi_init_flags_t` ([ext/rocm_smi-sys/src/lib.rs:4,42]()).

Sources: [zluda_ml/Cargo.toml:16-23](), [ext/rocm_smi-sys/src/lib.rs:1-42]()

## CI Workflow Integration

The ROCm setup scripts are invoked at specific stages of CI workflows with different parameter combinations.

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant BuildScript as rocm_setup_build.sh
    participant RunScript as rocm_setup_run.sh
    participant Cargo as Cargo Build
    participant Tests as Test Execution
    
    Note over GHA,Tests: PR/Push Build Jobs (Linux)
    GHA->>BuildScript: sudo bash rocm_setup_build.sh 6.3.4
    BuildScript-->>GHA: Build dependencies installed
    GHA->>Cargo: cargo xtask zip
    Cargo-->>GHA: ZLUDA binaries
    
    Note over GHA,Tests: Test Build Jobs (AMD GPU)
    GHA->>BuildScript: sudo bash rocm_setup_build.sh 6.3.4 31.20
    BuildScript-->>GHA: Build dependencies installed
    GHA->>Cargo: cargo export target/tests
    Cargo-->>GHA: Test binaries
    
    Note over GHA,Tests: Test Run Jobs (AMD GPU)
    GHA->>RunScript: sudo bash rocm_setup_run.sh 6.3.4 31.20
    RunScript-->>GHA: Runtime + drivers installed
    GHA->>Tests: Execute test binaries
    Tests-->>GHA: Test results
    
    Note over GHA,Tests: Nightly Tests (AMD GPU)
    GHA->>RunScript: sudo bash rocm_setup_run.sh 6.3.4 31.20
    RunScript-->>GHA: Runtime + drivers installed
    GHA->>Tests: cargo run PTX tests
    Tests-->>GHA: Test results
```

**Workflow Invocation Patterns**

| Workflow | Script | Parameters | Runner | Purpose |
|----------|--------|-----------|--------|---------|
| `pr_master.yml` | `rocm_setup_build.sh` | `$ROCM_VERSION` | `ubuntu-22.04` | Compile ZLUDA |
| `pr_master.yml` | `rocm_setup_build.sh` | `$ROCM_VERSION` | `gpu_small` | Compile tests |
| `pr_master.yml` | `rocm_setup_run.sh` | `$ROCM_VERSION $AMDGPU_VERSION` | `gpu_small` | Run unit tests |
| `push_master.yml` | `rocm_setup_build.sh` | `$ROCM_VERSION` | `ubuntu-22.04` | Release build |
| `push_master.yml` | `rocm_setup_build.sh` | `$ROCM_VERSION $AMDGPU_VERSION` | `gpu_small` | Test build |
| `push_master.yml` | `rocm_setup_run.sh` | `$ROCM_VERSION $AMDGPU_VERSION` | `gpu_small` | Run unit tests |
| `nightly_tests.yml` | `rocm_setup_run.sh` | `$ROCM_VERSION $AMDGPU_VERSION` | `gpu_large` | PTX test suite |

**Parameter Usage**

Both scripts accept positional parameters:

- **rocm_setup_build.sh**: `$1 = ROCM_VERSION`
- **rocm_setup_run.sh**: `$1 = ROCM_VERSION`, `$2 = AMDGPU_VERSION` (both required)

**GPU Runner Types**

- `gpu_small`: Used for unit tests and test builds ([.github/workflows/push_master.yml:112]()).
- `gpu_large`: Used for nightly PTX tests with 24-shard parallelism ([.github/workflows/nightly_tests.yml:9,13]()).

Sources: [.github/workflows/nightly_tests.yml:21-22](), [.github/workflows/push_master.yml:32,129,162](), [.github/workflows/pr_master.yml:56,112,145]()

## Environment Variables and Paths

Post-installation, the ROCm environment is configured via environment variables and system paths.

**System PATH Configuration**

```mermaid
graph LR
    subgraph "Setup Scripts"
        Build["rocm_setup_build.sh"]
        Run["rocm_setup_run.sh"]
    end
    
    subgraph "System Configuration"
        ProfileD["/etc/profile.d/rocm.sh<br/>export PATH=$PATH:/opt/rocm/bin"]
        LDConf["/etc/ld.so.conf.d/rocm.conf<br/>/opt/rocm/lib"]
    end
    
    subgraph "ROCm Tools"
        LLVM["/opt/rocm/bin/clang++"]
        ROCProf["/opt/rocm/bin/rocprof"]
        ROCMSMI["/opt/rocm/bin/rocm-smi"]
    end
    
    subgraph "ROCm Libraries"
        LibPath["/opt/rocm/lib/*.so"]
    end
    
    Build --> ProfileD
    Build --> LDConf
    Run --> ProfileD
    Run --> LDConf
    
    ProfileD --> LLVM
    ProfileD --> ROCProf
    ProfileD --> ROCMSMI
    
    LDConf --> LibPath
```

**Key Paths**

| Path | Purpose | Set By |
|------|---------|--------|
| `/opt/rocm/bin` | ROCm executables (compiler, profiler) | `/etc/profile.d/rocm.sh` |
| `/opt/rocm/lib` | Shared libraries (`.so` files) | `/etc/ld.so.conf.d/rocm.conf` |
| `/opt/rocm/include` | C/C++ header files | Searched by compiler |
| `/etc/apt/keyrings/rocm.gpg` | ROCm package signing key | Setup scripts |
| `/etc/udev/rules.d/70-amdgpu.rules` | GPU device permissions | Runtime setup |

**Runtime Dependency Notes**

The comment in `rocm_setup_run.sh` ([.github/workflows/rocm_setup_run.sh:16-17]()) indicates:
```bash
# rocm-smi-lib shouldn't be necessary, but somehow ptx tests started linking to it.
# Result of Rust 1.90 linker change?
```

This suggests the runtime script includes `rocm-smi-lib` to satisfy unexpected dynamic linking requirements introduced by a Rust toolchain update.

Sources: [.github/workflows/rocm_setup_run.sh:16-21](), [.github/workflows/rocm_setup_run.sh:24-27]()

---

# Page: Platform Abstraction Layer

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [cuda_macros/src/nvml.rs](cuda_macros/src/nvml.rs)
- [ext/rocm_smi-sys/src/lib.rs](ext/rocm_smi-sys/src/lib.rs)
- [format/src/format_generated_nvml.rs](format/src/format_generated_nvml.rs)
- [zluda/src/impl/os_unix.rs](zluda/src/impl/os_unix.rs)
- [zluda/src/impl/os_win.rs](zluda/src/impl/os_win.rs)
- [zluda/src/os_unix.rs](zluda/src/os_unix.rs)
- [zluda/src/os_win.rs](zluda/src/os_win.rs)
- [zluda_dnn8/build.rs](zluda_dnn8/build.rs)
- [zluda_dnn8/src/lib.rs](zluda_dnn8/src/lib.rs)
- [zluda_dnn9/build.rs](zluda_dnn9/build.rs)
- [zluda_dnn9/src/lib.rs](zluda_dnn9/src/lib.rs)
- [zluda_ml/Cargo.toml](zluda_ml/Cargo.toml)

</details>



## Purpose and Scope

The Platform Abstraction Layer provides OS-specific implementations that abstract platform differences between Unix-like systems and Windows. ZLUDA uses Rust's conditional compilation features extensively to maintain separate implementations for each platform, enabling the same codebase to compile and function correctly on both Linux and Windows.

The abstraction covers multiple areas:
- **Library redirection mechanisms**: Windows uses DLL injection via `detours-sys`, while Linux uses `LD_AUDIT` linker interception.
- **CUDA library implementations**: Different backends for NVML and other libraries based on available system APIs (ROCm SMI on Linux vs stubbed/basic implementations on Windows).
- **Thread management**: Platform-specific thread identification APIs for tracing and context management [zluda/src/impl/os_unix.rs:7-9](), [zluda/src/impl/os_win.rs:7-9]().
- **Dynamic linking**: Platform-specific library loading and symbol resolution [zluda/src/os_win.rs:19-30]().
- **Process injection**: Windows-only functionality for injecting ZLUDA into child processes.

Sources: [zluda/src/impl/os_unix.rs:1-9](), [zluda/src/impl/os_win.rs:1-9](), [zluda_ml/Cargo.toml:16-18](), [zluda/src/os_win.rs:1-58]()

## Conditional Compilation Patterns

ZLUDA employs several Rust conditional compilation patterns to implement platform abstraction:

### Pattern 1: cfg_attr Path Selection
This pattern is used to provide different implementation files based on the target platform. While commonly used in `zluda_ml`, it is also supported by the workspace structure where crates like `zluda_ml` target specific dependencies like `rocm_smi-sys` only on Unix [zluda_ml/Cargo.toml:16-17]().

### Pattern 2: cfg-Gated Module Includes
Some modules are only compiled on specific platforms to handle OS-specific FFI or behavior. For example, `zluda_dnn8` and `zluda_dnn9` include a `windows` module only when compiling for Windows to handle DLL notification hooks [zluda_dnn9/src/lib.rs:16-23](), [zluda_dnn8/src/lib.rs:16-23]().

### Pattern 3: Build-time Linker Arguments
Platform differences are also managed at the build script level. For Windows, ZLUDA uses `build.rs` to link `delayimp.lib` and configure `/DELAYLOAD` for AMD HIP libraries, ensuring the binary can start even if the ROCm runtime is not immediately found [zluda_dnn9/build.rs:1-9](), [zluda_dnn8/build.rs:1-9]().

**Platform Abstraction Architecture**

```mermaid
graph TB
    subgraph "Platform-Agnostic Interface"
        ZLUDA_CORE["zluda core"]
        OS_COMMON["current_thread()"]
    end
    
    subgraph "Conditional Compilation Layer"
        CFG_WIN["#[cfg(windows)]"]
        CFG_UNIX["#[cfg(unix)]"]
    end
    
    subgraph "Windows Implementation"
        OS_WIN["zluda/src/impl/os_win.rs"]
        WIN_API["GetCurrentThreadId()"]
        WIN_LOADER["zluda/src/os_win.rs"]
        DELAY_LOAD["delay_load_downgrade_amdhip"]
    end
    
    subgraph "Unix Implementation"
        OS_UNIX["zluda/src/impl/os_unix.rs"]
        PTHREAD_API["pthread_self()"]
        ROCM_SMI["rocm_smi-sys"]
    end
    
    ZLUDA_CORE --> CFG_WIN
    ZLUDA_CORE --> CFG_UNIX
    
    CFG_WIN --> OS_WIN
    CFG_WIN --> WIN_LOADER
    OS_WIN --> WIN_API
    WIN_LOADER --> DELAY_LOAD
    
    CFG_UNIX --> OS_UNIX
    CFG_UNIX --> ROCM_SMI
    OS_UNIX --> PTHREAD_API
```

Sources: [zluda/src/impl/os_unix.rs:1-9](), [zluda/src/impl/os_win.rs:1-9](), [zluda/src/os_win.rs:32-58](), [zluda_ml/Cargo.toml:16-17]()

## Platform-Specific Library Implementations

### NVML (GPU Management Library)

The `zluda_ml` crate provides a cross-platform implementation of NVIDIA's Management Library (NVML). The implementation strategy differs significantly between platforms:

| Platform | Implementation Approach | Backend |
|----------|------------------------|---------|
| **Unix** | Full implementation using ROCm SMI | `rocm_smi-sys` crate [zluda_ml/Cargo.toml:17]() |
| **Windows** | Minimal/Stubbed | Standard Win32/Stubbed [zluda_ml/Cargo.toml:1-15]() |

#### Unix Implementation Details
The Unix implementation relies on `rocm_smi-sys`, which provides bindings to the AMD ROCm System Management Interface. This allows ZLUDA to report actual hardware metrics like fan speed (`RSMI_MAX_FAN_SPEED`) and frequency ranges (`RSMI_MAX_NUM_FREQUENCIES`) [ext/rocm_smi-sys/src/lib.rs:4-5]().

#### Windows Implementation Details
On Windows, ZLUDA often needs to handle specific DLL naming conventions for the AMD HIP runtime. The `zluda_windows` crate provides helpers like `open_already_loaded_amdhip_probe_perflibs` to locate the AMD backend [zluda/src/os_win.rs:32-34](). It also includes logic to downgrade from `amdhip64_7.dll` to `amdhip64_6.dll` if the newer version is missing [zluda/src/os_win.rs:39-58]().

### Thread Identification

ZLUDA requires a consistent way to identify the calling thread for logging and context management.

| OS | Function | Source |
|----|----------|--------|
| **Unix** | `pthread_self()` | [zluda/src/impl/os_unix.rs:3-9]() |
| **Windows** | `GetCurrentThreadId()` | [zluda/src/impl/os_win.rs:3-9]() |

In both cases, the value is cast to a `u32` to provide a uniform internal representation for the rest of the runtime [zluda/src/impl/os_unix.rs:8](), [zluda/src/impl/os_win.rs:8]().

## Dynamic Loading Abstractions

ZLUDA abstracts the loading of backend libraries (like `amdhip64.dll` or `libhipamd.so`) to ensure it can find them even if they are not in the standard system path.

### Windows Library Loading
On Windows, ZLUDA uses `libloading` but adds a fallback to the directory where the ZLUDA DLL itself is located [zluda/src/os_win.rs:19-22]().
1. **Standard Load**: Attempts to load via `libloading::Library::new(name)`.
2. **Self-Dir Load**: If the standard load fails, it uses `zluda_windows::try_load_from_self_dir` to look in the same folder as the current module [zluda/src/os_win.rs:24-30]().

### Delay Loading (Windows)
To improve compatibility across different ROCm versions on Windows, ZLUDA implements a delay-load failure hook. If the application attempts to load `amdhip64_7.dll` and fails, ZLUDA intercepts the failure and attempts to load `amdhip64_6.dll` instead [zluda/src/os_win.rs:39-58]().

**Windows Library Redirection and Fallback**

```mermaid
graph TD
    subgraph "try_load_library(name)"
        START["Call try_load_library"]
        STD_LOAD["libloading::Library::new(name)"]
        SELF_DIR["load_from_self_dir(name)"]
        WIN_HELPER["zluda_windows::try_load_from_self_dir"]
    end
    
    subgraph "Delay Load Hook"
        HOOK["delay_load_downgrade_amdhip"]
        CHECK["Check if 'amdhip64_7.dll' failed"]
        LOAD_ALT["LoadLibraryW('amdhip64_6.dll')"]
    end
    
    START --> STD_LOAD
    STD_LOAD -- "Error" --> SELF_DIR
    SELF_DIR --> WIN_HELPER
    
    HOOK --> CHECK
    CHECK -- "Yes" --> LOAD_ALT
```

Sources: [zluda/src/os_win.rs:19-58]()

## Design Notes

### Duplication and Tracing
Both `os_unix.rs` and `os_win.rs` contain a note about duplication with `zluda_trace` [zluda/src/impl/os_unix.rs:1](), [zluda/src/impl/os_win.rs:1](). This refers to the fact that the tracing infrastructure also needs thread IDs to attribute API calls to specific threads in the log.

### Development Environment (Devcontainer)
The cross-platform nature is reflected in the `.devcontainer/Dockerfile`, which sets up a Linux environment with both NVIDIA CUDA headers (for building against the CUDA API) and ROCm libraries (for the AMD backend) [ .devcontainer/Dockerfile:1-62](). It specifically pins ROCm versions and sets up `ldconfig` for `/opt/rocm/lib` to ensure the Unix-specific `rocm_smi` and `hip` libraries are discoverable [.devcontainer/Dockerfile:42-62]().

Sources: [zluda/src/impl/os_unix.rs:1-9](), [zluda/src/impl/os_win.rs:1-9](), [zluda/src/os_win.rs:1-58](), [.devcontainer/Dockerfile:1-62]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly_tests.yml](.github/workflows/nightly_tests.yml)
- [.github/workflows/pr_master.yml](.github/workflows/pr_master.yml)
- [.github/workflows/push_master.yml](.github/workflows/push_master.yml)
- [.github/workflows/rocm_setup_run.sh](.github/workflows/rocm_setup_run.sh)
- [.github/workflows/trigger_nightly_tests.yml](.github/workflows/trigger_nightly_tests.yml)
- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/pass/test/expand_operands/vector_extract.ptx](ptx/src/pass/test/expand_operands/vector_extract.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default.ptx](ptx/src/pass/test/insert_implicit_conversions/default.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_f16x2.ptx](ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_f16x2.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_v2_b16.ptx](ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_v2_b16.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx](ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/mod.rs](ptx/src/pass/test/insert_implicit_conversions/mod.rs)
- [ptx/src/pass/test/mod.rs](ptx/src/pass/test/mod.rs)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)

</details>



This document describes ZLUDA's comprehensive testing infrastructure that validates PTX-to-LLVM compilation correctness and ensures binary compatibility between NVIDIA CUDA and AMD ROCm execution. The testing system operates at multiple levels: unit tests for individual PTX instructions, integration tests on actual GPU hardware, and nightly validation against extensive test suites.

For information about the PTX translation pipeline being tested, see [PTX Translation System](#3). For CI/CD build infrastructure, see [CI/CD Pipelines](#8.3).

## Test Architecture Overview

ZLUDA's testing strategy validates three critical aspects of the system:

1.  **Functional Correctness**: PTX instructions produce identical results on AMD GPUs as they would on NVIDIA GPUs.
2.  **Compilation Correctness**: PTX code compiles to valid LLVM IR that matches expected structure.
3.  **Binary Compatibility**: Unmodified CUDA applications execute correctly through ZLUDA's interception layer.

The testing infrastructure uses parallel test generation to validate both NVIDIA CUDA execution (ground truth) and ZLUDA/AMD execution (implementation under test), comparing results to detect discrepancies.

Sources: [ptx/src/test/spirv_run/mod.rs:1-127]()

## Unit Testing Framework

For detailed information on the unit testing methodology, including pass validation and the statement formatter, see [Unit Testing Framework](#9.1).

### Test Generation Macros

The core of ZLUDA's unit testing is the `test_ptx!` macro system defined in [ptx/src/test/spirv_run/mod.rs:35-63](). This macro generates three distinct test functions from a single test specification:

```mermaid
graph TB
    TestSpec["Test Specification<br/>(PTX code + input/output data)"]
    Macro["test_ptx! Macro"]
    
    TestSpec --> Macro
    
    Macro --> TestAMD["[test_name]_amdgpu()<br/>HIP Execution Test"]
    Macro --> TestCUDA["[test_name]_cuda()<br/>CUDA Execution Test"]
    Macro --> TestLLVM["[test_name]_llvm()<br/>LLVM IR Validation"]
    
    TestAMD --> RunHIP["test_hip_assert()<br/>Compile PTX to LLVM IR<br/>Compile LLVM to GCN<br/>Execute on AMD GPU"]
    TestCUDA --> RunCUDA["test_cuda_assert()<br/>Load PTX directly<br/>Execute on NVIDIA GPU"]
    TestLLVM --> CompLLVM["test_llvm_assert()<br/>Generate LLVM IR<br/>Compare against expected"]
```

**Test Generation Pattern**

The macro accepts PTX code and input/output data, generating parallel test functions:

```rust
test_ptx!(mul_lo, [1u64], [2u64]);
```

This expands to:
*   `mul_lo_amdgpu()`: Executes PTX through ZLUDA's compilation pipeline on AMD GPU [ptx/src/test/spirv_run/mod.rs:39-44]().
*   `mul_lo_cuda()`: Executes same PTX on NVIDIA CUDA as ground truth [ptx/src/test/spirv_run/mod.rs:49-54]().
*   `mul_lo_llvm()`: Validates generated LLVM IR structure [ptx/src/test/spirv_run/mod.rs:57]().

The `test_ptx_with_32!` macro variant also generates tests for 32-bit ZLUDA environments [ptx/src/test/spirv_run/mod.rs:65-98]().

Sources: [ptx/src/test/spirv_run/mod.rs:22-127]()

### LLVM IR Validation

LLVM IR validation tests verify that the generated LLVM IR matches expected structure and semantics. The system uses a `StatementFormatter` to convert the internal `SpirvWord` representations back into readable strings for comparison [ptx/src/pass/test/mod.rs:163-195]().

**Example Test Cases**

The test suite includes comprehensive coverage:

| Test Category | Example Tests | Description |
| :--- | :--- | :--- |
| Arithmetic | `add`, `mul_lo`, `mul_hi` | Integer/FP arithmetic operations [ptx/src/test/spirv_run/mod.rs:131-134]() |
| Extended Math | `add_extended`, `mad_extended` | Carry/overflow handling [ptx/src/test/spirv_run/mod.rs:136-181]() |
| Control Flow | `bra`, `setp`, `exit` | Branching and predication [ptx/src/test/spirv_run/mod.rs:208-212]() |
| Logic | `not`, `shl`, `and` | Bitwise operations [ptx/src/test/spirv_run/mod.rs:213-214]() |

Sources: [ptx/src/test/spirv_run/mod.rs:129-224](), [ptx/src/pass/test/mod.rs:163-224]()

## Integration Testing

For details on SPIR-V run tests and HIP runtime integration, see [Integration Testing](#9.2).

### GPU Hardware Tests

Integration tests validate ZLUDA on actual AMD GPU hardware. The GitHub Actions infrastructure uses self-hosted runners with the label `gpu_small` or `gpu_large` that have AMD GPUs configured with ROCm drivers.

```mermaid
graph LR
    Runner["GitHub Runner<br/>gpu_small"]
    ROCm["ROCm Installation<br/>6.3.4"]
    ZLUDA["ZLUDA Binaries<br/>libcuda.so.1"]
    Tests["Test Suite<br/>cargo export"]
    
    Runner --> ROCm
    Runner --> ZLUDA
    Runner --> Tests
    
    ROCm --> GPU["AMD GPU Hardware"]
    ZLUDA --> GPU
    Tests --> GPU
```

The test environment includes:
*   **ROCm Version**: 6.3.4 [.github/workflows/push_master.yml:13]().
*   **AMDGPU Version**: 31.20 [.github/workflows/push_master.yml:14]().
*   **Test Export**: Tests are bundled using `cargo export` for execution on GPU runners [.github/workflows/push_master.yml:137-141]().

Sources: [.github/workflows/push_master.yml:111-175](), [.github/workflows/pr_master.yml:136-158]()

## Nightly Test Suite

For details on the 24-shard parallel testing and `ptx_tests` repository integration, see [Nightly Test Suite](#9.3).

### Comprehensive Validation

The nightly test workflow provides extensive validation against the `vosen/ptx_tests` repository.

**Test Sharding**

The `TEST_THREADS=24` configuration [.github/workflows/nightly_tests.yml:9]() divides the test suite into 24 independent shards. Each shard:
*   Receives a unique `--shard-index` parameter.
*   Processes a subset of tests determined by `--shard-count`.
*   Writes output to a dedicated log file (`output_$i.log`) [.github/workflows/nightly_tests.yml:41]().

Sources: [.github/workflows/nightly_tests.yml:1-60]()

## CI/CD Testing Workflows

### Pull Request Validation

The PR workflow (`pr_master.yml`) performs quality checks and builds:

| Job | Purpose | Key Steps |
| :--- | :--- | :--- |
| `check_whitespace` | Code quality | Verify no trailing whitespace using `fdfind` [.github/workflows/pr_master.yml:16-36]() |
| `formatting` | Code style | Run `rustfmt` [.github/workflows/pr_master.yml:37-45]() |
| `build_linux` | Compilation | Build with `cargo xtask zip` [.github/workflows/pr_master.yml:46-71]() |

Sources: [.github/workflows/pr_master.yml:1-158]()

### Release Pipeline

The push-to-master workflow (`push_master.yml`) performs comprehensive builds:

*   **Profile**: `release-lto` for link-time optimization [.github/workflows/push_master.yml:9]().
*   **Caching**: `sccache` for incremental compilation [.github/workflows/push_master.yml:10-11]().
*   **Versioning**: Calculates versions like `vX-preview.Y` based on git tags and commit offset [.github/workflows/push_master.yml:51-54]().

Sources: [.github/workflows/push_master.yml:1-110]()

## Error Handling and Debugging

### Compiler Verification

In debug builds, the compiler verifies LLVM module correctness before emission using `module.verify()` [ptx/src/pass/llvm/emit.rs:79-82]().

### Pass Testing Framework

ZLUDA uses a `test_pass!` macro to validate individual transformation passes [ptx/src/pass/test/mod.rs:16-35](). This allows developers to provide an input PTX snippet and compare the output of a specific pass against an expected PTX string, delimited by `// %%% output %%%` [ptx/src/pass/test/mod.rs:23-25]().

Example of a pass test input:
[ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx:1-47]()

Sources: [ptx/src/pass/llvm/emit.rs:65-84](), [ptx/src/pass/test/mod.rs:1-35]()

---

# Page: Unit Testing Framework

# Unit Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptx/src/pass/expand_operands.rs](ptx/src/pass/expand_operands.rs)
- [ptx/src/pass/fix_special_registers.rs](ptx/src/pass/fix_special_registers.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/test.rs](ptx/src/pass/instruction_mode_to_global_mode/test.rs)
- [ptx/src/pass/normalize_basic_blocks.rs](ptx/src/pass/normalize_basic_blocks.rs)
- [ptx/src/pass/replace_instructions_with_functions_fp_required.rs](ptx/src/pass/replace_instructions_with_functions_fp_required.rs)
- [ptx/src/pass/test/expand_operands/immediate_conversion.ptx](ptx/src/pass/test/expand_operands/immediate_conversion.ptx)
- [ptx/src/pass/test/expand_operands/immediates.ptx](ptx/src/pass/test/expand_operands/immediates.ptx)
- [ptx/src/pass/test/expand_operands/mod.rs](ptx/src/pass/test/expand_operands/mod.rs)
- [ptx/src/pass/test/expand_operands/vector_extract.ptx](ptx/src/pass/test/expand_operands/vector_extract.ptx)
- [ptx/src/pass/test/expand_operands/vector_operand.ptx](ptx/src/pass/test/expand_operands/vector_operand.ptx)
- [ptx/src/pass/test/expand_operands/vector_operand_convert.ptx](ptx/src/pass/test/expand_operands/vector_operand_convert.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default.ptx](ptx/src/pass/test/insert_implicit_conversions/default.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_f16x2.ptx](ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_f16x2.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_v2_b16.ptx](ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_v2_b16.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx](ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/mod.rs](ptx/src/pass/test/insert_implicit_conversions/mod.rs)
- [ptx/src/pass/test/mod.rs](ptx/src/pass/test/mod.rs)

</details>



This document describes the PTX compiler pass testing framework, which validates the correctness of individual transformation passes in the PTX compilation pipeline. This framework enables developers to write unit tests for compiler passes by comparing expected and actual PTX output after transformations.

For information about integration testing with complete PTX programs, see [Integration Testing](#9.2). For details on the PTX transformation passes themselves, see [Compiler Passes and Transformations](#3.2).

## Purpose and Scope

The unit testing framework provides infrastructure for testing individual PTX compiler passes in isolation. It operates on PTX source code, applies a single transformation pass, and validates that the output matches expected results. The framework handles:

- Parsing PTX source code into AST representations.
- Executing individual transformation passes.
- Converting transformed AST back to human-readable PTX text using `StatementFormatter`.
- Comparing actual output against expected output using `test_pass_assert`.
- Generating helpful test failure reports with diffs.

## Test File Format

Test files follow a standardized format that embeds both input and expected output in a single `.ptx` file. The format uses a special separator to distinguish input from expected output.

**Structure:**

```ptx
<PTX input code>

// %%% output %%%

<Expected PTX output>
```

The framework splits test files on the `// %%% output %%%` marker, using everything before as input and everything after as the expected output [ptx/src/pass/test/mod.rs:22-26]().

**Example from default_relaxed.ptx:**
[ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx:1-47]()

Sources: [ptx/src/pass/test/mod.rs:15-35](), [ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx:1-47]()

## The test_pass! Macro

The `test_pass!` macro generates complete test functions that load test files, execute passes, and validate output. It provides a declarative syntax for creating unit tests.

**Macro Logic Flow:**

```mermaid
graph TB
    MacroInvocation["test_pass! macro invocation<br/>(pass function, test name)"]
    GenerateTest["Generate #[test] function"]
    ReadTestFile["read_test_file!() reads .ptx"]
    SplitContent["Split on '// %%% output %%%'"]
    CallFramework["Call test_pass_assert()"]
    
    MacroInvocation --> GenerateTest
    GenerateTest --> ReadTestFile
    ReadTestFile --> SplitContent
    SplitContent --> CallFramework
    
    style MacroInvocation fill:#f9f9f9
    style GenerateTest fill:#f9f9f9
```

**Implementation:**
[ptx/src/pass/test/mod.rs:15-35]()

The macro uses `paste::item!` to generate function names. Each generated test function:
1. Reads the corresponding `.ptx` file using `read_test_file!` [ptx/src/pass/test/mod.rs:22]().
2. Splits content on `// %%% output %%%` separator [ptx/src/pass/test/mod.rs:23]().
3. Determines the parent directory name as a suffix for identification [ptx/src/pass/test/mod.rs:27-30]().
4. Calls `crate::pass::test::test_pass_assert` to perform the actual validation [ptx/src/pass/test/mod.rs:31]().

**Usage Example in expand_operands:**
[ptx/src/pass/test/expand_operands/mod.rs:5-9]()

Sources: [ptx/src/pass/test/mod.rs:15-35](), [ptx/src/pass/test/expand_operands/mod.rs:1-9]()

## Statement Formatting System

The `StatementFormatter` converts transformed AST statements back into human-readable PTX text for comparison. It implements the `ast::VisitorMap` trait to traverse statements and format operands.

### StatementFormatter Architecture

```mermaid
graph TB
    Statement["Statement&lt;Instruction, SpirvWord&gt;"]
    Formatter["StatementFormatter"]
    Resolver["GlobalStringIdentResolver2"]
    VisitorMap["ast::VisitorMap trait"]
    
    subgraph "StatementFormatter Fields"
        DstStrings["dst_strings: Vec&lt;String&gt;<br/>(destination operands with types)"]
        OtherArgs["other_args: Vec&lt;SpirvWord&gt;<br/>(source operands)"]
        ResolverRef["resolver: &amp;GlobalStringIdentResolver2"]
    end
    
    Statement --> VisitorMap
    VisitorMap --> Formatter
    Formatter --> DstStrings
    Formatter --> OtherArgs
    Formatter --> ResolverRef
    ResolverRef --> Resolver
    
    Formatter --> FormatOutput["format() method<br/>produces final string"]
    
    style Formatter fill:#f9f9f9
```

**Core Structure:**
[ptx/src/pass/test/mod.rs:163-176]()

The formatter maintains state for destination and source operands during traversal:
- `resolver`: Access to identifier name and type information [ptx/src/pass/test/mod.rs:164]().
- `dst_strings`: Formatted destination operands with type annotations [ptx/src/pass/test/mod.rs:165]().
- `other_args`: Source operands [ptx/src/pass/test/mod.rs:166]().

### Visitor Implementation

The `visit()` method differentiates between destination and source operands to handle PTX syntax correctly:
[ptx/src/pass/test/mod.rs:197-233]() (Note: full logic in truncated code).

**For destination operands (`is_dst=true`):**
- It retrieves the `IdentEntry` from the `resolver` [ptx/src/pass/test/mod.rs:206-209]().
- It constructs a type string including state space (e.g., `.generic`) and scalar type [ptx/src/pass/test/mod.rs:211-220]().
- The formatted string is pushed to `dst_strings` [ptx/src/pass/test/mod.rs:222]().

**Output Generation:**
The `format()` method assembles the final instruction string [ptx/src/pass/test/mod.rs:178-195]():
- Destination operands are joined with commas and prefixed with `=` [ptx/src/pass/test/mod.rs:179-184]().
- Source arguments are joined and appended to the operation name [ptx/src/pass/test/mod.rs:186-191]().

Sources: [ptx/src/pass/test/mod.rs:163-233]()

## Pass Validation Methodology

The validation process involves parsing, transforming, and comparing the resulting PTX string.

### Test Execution Flow

```mermaid
graph TB
    InputPTX["Input PTX String"]
    Parse["ast::parse_module_checked()"]
    AST["ast::Module"]
    PassFn["Pass Function (e.g. run_expand_operands)"]
    TransformedAST["Transformed AST / String Result"]
    Compare["compare_ptx()"]
    Expected["Expected PTX Output"]

    InputPTX --> Parse
    Parse --> AST
    AST --> PassFn
    PassFn --> TransformedAST
    TransformedAST --> Compare
    Expected --> Compare
    
    Compare --> Success["Pass"]
    Compare --> Failure["Panic with Diff"]
```

**Implementation in Submodules:**
Pass submodules often wrap the `test_pass!` macro in a local macro to define the specific pass function to run.

- **expand_operands**: Runs `normalize_identifiers`, `normalize_predicates`, and then `expand_operands` before converting back to string [ptx/src/pass/test/expand_operands/mod.rs:11-19]().
- **insert_implicit_conversions**: Runs a chain of four passes to reach the required state for testing [ptx/src/pass/test/insert_implicit_conversions/mod.rs:11-21]().

**Formatting Directives:**
To convert the final vector of `Directive2` back to a string, the framework uses `directive2_vec_to_string` [ptx/src/pass/test/mod.rs:42-51](), which iterates through directives and calls `directive_to_string` [ptx/src/pass/test/mod.rs:53-68]().

### Function Reconstruction
The `function_to_string` function [ptx/src/pass/test/mod.rs:70-161]() handles the complex task of rebuilding PTX function syntax:
- Handles `.func` vs `.entry` (kernel) distinction [ptx/src/pass/test/mod.rs:84-88]().
- Appends ZLUDA-specific pragmas for floating-point modes like FTZ and rounding [ptx/src/pass/test/mod.rs:103-129]().
- Formats function body statements with proper indentation [ptx/src/pass/test/mod.rs:138-155]().

Sources: [ptx/src/pass/test/mod.rs:42-161](), [ptx/src/pass/test/expand_operands/mod.rs:11-19](), [ptx/src/pass/test/insert_implicit_conversions/mod.rs:11-21]()

## Representative Test Examples

### Expand Operands Pass
This pass simplifies complex operands into explicit instructions.
- **Vector Extract**: Validates that `ld.b64 { output1, output2 }, [input]` is expanded into a load and a `zluda.repack_vector.extract` call [ptx/src/pass/test/expand_operands/vector_extract.ptx:1-23]().
- **Vector Composite**: Validates that vector literals like `{0x5678, input}` are converted to `zluda.repack_vector.composite` [ptx/src/pass/test/expand_operands/vector_operand.ptx:1-24]().

### Normalize Basic Blocks Pass
This pass prepares the CFG for mode computation by:
- Inserting labels at function starts [ptx/src/pass/normalize_basic_blocks.rs:6-9]().
- Inserting explicit jumps before labels [ptx/src/pass/normalize_basic_blocks.rs:10]().
- Consolidating multiple `ret` points into a single exit for non-kernel methods [ptx/src/pass/normalize_basic_blocks.rs:11-17]().

Sources: [ptx/src/pass/test/expand_operands/vector_extract.ptx:1-23](), [ptx/src/pass/test/expand_operands/vector_operand.ptx:1-24](), [ptx/src/pass/normalize_basic_blocks.rs:1-17]()

---

# Page: Integration Testing

# Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda_check/src/win.rs](cuda_check/src/win.rs)
- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/test/ll/assertfail.ll](ptx/src/test/ll/assertfail.ll)
- [ptx/src/test/ll/extern_func.ll](ptx/src/test/ll/extern_func.ll)
- [ptx/src/test/ll/lanemask_lt.ll](ptx/src/test/ll/lanemask_lt.ll)
- [ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32.ll](ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32.ll)
- [ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32_2x.ll](ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32_2x.ll)
- [ptx/src/test/ll/mma_m16n8k16_f32_f16_f16_f32.ll](ptx/src/test/ll/mma_m16n8k16_f32_f16_f16_f32.ll)
- [ptx/src/test/ll/mma_m16n8k32_s32_s8_s8_s32.ll](ptx/src/test/ll/mma_m16n8k32_s32_s8_s8_s32.ll)
- [ptx/src/test/ll/set_gt_f16x2.ll](ptx/src/test/ll/set_gt_f16x2.ll)
- [ptx/src/test/spirv_run/mma_m16n8k16_f32_bf16_bf16_f32.ptx](ptx/src/test/spirv_run/mma_m16n8k16_f32_bf16_bf16_f32.ptx)
- [ptx/src/test/spirv_run/mma_m16n8k16_f32_bf16_bf16_f32_2x.ptx](ptx/src/test/spirv_run/mma_m16n8k16_f32_bf16_bf16_f32_2x.ptx)
- [ptx/src/test/spirv_run/mma_m16n8k16_f32_f16_f16_f32.ptx](ptx/src/test/spirv_run/mma_m16n8k16_f32_f16_f16_f32.ptx)
- [ptx/src/test/spirv_run/mma_m16n8k32_s32_s8_s8_s32.ptx](ptx/src/test/spirv_run/mma_m16n8k32_s32_s8_s8_s32.ptx)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx/src/test/spirv_run/set_gt_f16x2.ptx](ptx/src/test/spirv_run/set_gt_f16x2.ptx)
- [ptx/src/test/spirv_run/verify.py](ptx/src/test/spirv_run/verify.py)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)

</details>



## Purpose and Scope

Integration testing in ZLUDA validates the PTX translation pipeline and runtime integration by executing compiled kernels on actual hardware. This level of testing focuses on the `test_ptx!` macro suite, which verifies that PTX instructions are correctly parsed, transformed through LLVM, and executed on AMD GPUs (via HIP) or NVIDIA GPUs (via CUDA) to produce identical results. It serves as the primary mechanism for verifying the correctness of the [PTX Translation System](#3).

---

## Test Macro Architecture

The integration testing framework centers around a set of Rust macros defined in the `ptx` crate. these macros automate the process of reading PTX source files, compiling them through the ZLUDA pipeline, and asserting output parity across different backends.

### `test_ptx!` Macro
The `test_ptx!` macro is the primary entry point for instruction-level integration tests. It generates multiple test variants for a single PTX source file:
*   **AMDGPU Variant (`_amdgpu`)**: Compiles PTX to AMDGPU binaries and runs them via the HIP runtime [ptx/src/test/spirv_run/mod.rs:39-44]().
*   **CUDA Variant (`_cuda`)**: Runs the same PTX on an NVIDIA GPU (if available) to establish a ground-truth baseline [ptx/src/test/spirv_run/mod.rs:49-54]().
*   **LLVM Variant (`_llvm`)**: Compiles PTX to LLVM IR and compares it against a reference `.ll` file to ensure stable code generation [ptx/src/test/spirv_run/mod.rs:26-30]().

### Macro Variants and Specializations
| Macro | Usage | Behavior |
| :--- | :--- | :--- |
| `test_ptx!` | Standard instructions | Generates AMDGPU, CUDA, and LLVM tests [ptx/src/test/spirv_run/mod.rs:35-63](). |
| `test_ptx_with_32!` | Address-size testing | Adds a `_amdgpu32` variant to test 32-bit address space translation [ptx/src/test/spirv_run/mod.rs:65-103](). |
| `test_ptx_warp!` | Warp-level ops | Configures execution for 64-thread wavefronts (AMD) or 32-thread warps (NVIDIA) [ptx/src/test/spirv_run/mod.rs:105-127](). |
| `test_ptx_llvm!` | IR-only testing | Only generates the LLVM IR comparison test [ptx/src/test/spirv_run/mod.rs:22-33](). |

**Sources:** [ptx/src/test/spirv_run/mod.rs:22-127]()

---

## Execution and Data Flow

The integration tests follow a strict data flow: input buffers are initialized on the host, copied to the GPU, processed by the translated kernel, and the results are copied back for assertion.

**Diagram: Integration Test Execution Flow**

```mermaid
graph TD
    subgraph "Host Environment"
        PTX_FILE["PTX Source File<br/>(.ptx)"]
        INPUT_DATA["Input Buffer<br/>(Rust Slice)"]
        EXPECTED["Expected Output<br/>(Rust Slice)"]
    end

    subgraph "ZLUDA Translation Pipeline"
        PARSER["ptx_parser::run<br/>AST Generation"]
        PASSES["Compiler Passes<br/>(Normalizations, Modes)"]
        LLVM_EMIT["ptx::pass::llvm::emit<br/>LLVM IR Generation"]
    end

    subgraph "Backend Execution"
        HIP_RUN["test_hip_assert<br/>(AMD GPU)"]
        CUDA_RUN["test_cuda_assert<br/>(NVIDIA GPU)"]
    end

    PTX_FILE --> PARSER
    PARSER --> PASSES
    PASSES --> LLVM_EMIT
    
    LLVM_EMIT --> HIP_RUN
    LLVM_EMIT --> CUDA_RUN
    
    INPUT_DATA --> HIP_RUN
    INPUT_DATA --> CUDA_RUN
    
    HIP_RUN --> ACTUAL["Actual Result"]
    CUDA_RUN --> ACTUAL
    
    ACTUAL --- EXPECTED
    EXPECTED --> ASSERT["pretty_assertions::assert_eq!"]
```

**Sources:** [ptx/src/test/spirv_run/mod.rs:39-54](), [ptx/src/pass/llvm/emit.rs:65-84](), [ptx/src/test/spirv_run/mod.rs:7]()

---

## Key Test Components

### LLVM IR Verification
For every instruction test, ZLUDA maintains a reference `.ll` file. The `test_ptx_llvm!` macro invokes `test_llvm_assert`, which compares the output of `ptx::pass::llvm::emit::run` against the stored reference [ptx/src/test/spirv_run/mod.rs:26-30](). This ensures that changes to the compiler passes do not cause unexpected regressions in the emitted LLVM IR.

Example reference files:
*   `set_gt_f16x2.ll`: Validates half-precision vector comparisons [ptx/src/test/ll/set_gt_f16x2.ll:1-49]().
*   `extern_func.ll`: Validates external function declarations and calls [ptx/src/test/ll/extern_func.ll:1-40]().

### Matrix Multiply-Accumulate (MMA) Tests
Integration tests for Tensor Core instructions (MMA) are highly specialized. They verify complex layouts (e.g., `m16n8k16`) and data types like `bf16` and `f16`.
*   **Source:** `mma_m16n8k16_f32_bf16_bf16_f32.ptx` [ptx/src/test/spirv_run/mma_m16n8k16_f32_bf16_bf16_f32.ptx:1-132]().
*   **Implementation:** These kernels rely on the PTX implementation library (`__zluda_ptx_impl_...`) which is linked during the translation phase [ptx/src/test/ll/mma_m16n8k16_f32_bf16_bf16_f32.ll:1-3]().

### Instruction Mode Handling
Tests like `set_gt_f16x2` verify that the translation correctly handles instruction-specific modes and attributes, such as `denormal-fp-math` and `target-features` (e.g., `+wavefrontsize32`) [ptx/src/test/ll/set_gt_f16x2.ll:51]().

**Sources:** [ptx/src/test/spirv_run/mod.rs:129-224](), [ptx/src/pass/llvm/emit.rs:137-142](), [ptx/src/test/ll/set_gt_f16x2.ll:51]()

---

## HIP Runtime Integration

The `test_hip_assert` function provides the glue between the translated LLVM IR and the AMD hardware. It performs the following steps:
1.  **Module Loading**: Uses the HIP runtime to load the compiled AMDGPU binary.
2.  **Memory Management**: Allocates device memory via `hipMalloc` and transfers input data [ptx/src/test/spirv_run/mod.rs:4-5]().
3.  **Kernel Launch**: Executes the kernel on a `hipStream_t` [ptx/src/test/spirv_run/mod.rs:5]().
4.  **Synchronization**: Waits for completion and copies results back for validation.

**Diagram: Code Entity Space - Runtime Integration**

```mermaid
classDiagram
    class test_ptx_macro {
        <<macro>>
        +fn_amdgpu()
        +fn_cuda()
        +fn_llvm()
    }
    class ModuleEmitContext {
        +emit_method(method)
        +emit_global(linking, variable)
        -builder: Builder
    }
    class hip_runtime_sys {
        +hipStream_t
        +hipError_t
        +hipLaunchKernel()
    }
    class GlobalStringIdentResolver2 {
        +ident_map: FxHashMap
        +ident_to_word()
    }

    test_ptx_macro ..> ModuleEmitContext : invokes translation
    ModuleEmitContext --> GlobalStringIdentResolver2 : resolves PTX idents
    test_ptx_macro ..> hip_runtime_sys : executes via HIP
```

**Sources:** [ptx/src/test/spirv_run/mod.rs:4-12](), [ptx/src/pass/llvm/emit.rs:86-107](), [ptx/src/pass/llvm/emit.rs:117-120]()

---

## Validation Suites

ZLUDA's integration tests cover a wide range of PTX functionality:
*   **Arithmetic**: `add`, `sub`, `mul_lo`, `mul_hi`, `mad_extended` [ptx/src/test/spirv_run/mod.rs:131-181]().
*   **Bitwise**: `and`, `or`, `not`, `shl`, `shr`, `brev` [ptx/src/test/spirv_run/mod.rs:213-214]().
*   **Comparison/Selection**: `setp`, `selp`, `set.gt` [ptx/src/test/spirv_run/mod.rs:208-211]().
*   **Control Flow**: `bra`, `call`, `ret`, `exit` [ptx/src/test/spirv_run/mod.rs:212,224]().
*   **Memory**: `ld`, `st`, `cvta` (address space conversion) [ptx/src/test/spirv_run/mod.rs:129-130,221]().
*   **Conversion**: `cvt_pack`, `cvt_sat` [ptx/src/test/spirv_run/mod.rs:216-220]().

**Sources:** [ptx/src/test/spirv_run/mod.rs:129-224]()

---

# Page: Nightly Test Suite

# Nightly Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly_tests.yml](.github/workflows/nightly_tests.yml)
- [.github/workflows/pr_master.yml](.github/workflows/pr_master.yml)
- [.github/workflows/push_master.yml](.github/workflows/push_master.yml)
- [.github/workflows/rocm_setup_run.sh](.github/workflows/rocm_setup_run.sh)
- [.github/workflows/trigger_nightly_tests.yml](.github/workflows/trigger_nightly_tests.yml)
- [zluda_inject/build.rs](zluda_inject/build.rs)
- [zluda_inject/tests/helpers/direct_cuinit.rs](zluda_inject/tests/helpers/direct_cuinit.rs)
- [zluda_inject/tests/helpers/do_cuinit.rs](zluda_inject/tests/helpers/do_cuinit.rs)
- [zluda_inject/tests/helpers/indirect_cuinit.rs](zluda_inject/tests/helpers/indirect_cuinit.rs)
- [zluda_inject/tests/inject.rs](zluda_inject/tests/inject.rs)

</details>



The Nightly Test Suite provides comprehensive validation of ZLUDA against an extensive external test repository. It runs daily against the `vosen/ptx_tests` repository using 24-way parallel sharding to execute thousands of PTX-level tests on AMD GPU hardware. This suite complements the unit tests ([9.1]()) and integration tests ([9.2]()) by providing end-to-end validation of ZLUDA's PTX compilation and execution capabilities.

## Purpose and Scope

The nightly test suite validates ZLUDA's ability to correctly compile and execute PTX code from real-world CUDA applications. It tests against the external `ptx_tests` repository, which contains a large corpus of PTX test cases extracted from actual CUDA binaries. The suite runs automatically on new commits and provides extensive logging for debugging failures.

For information about unit-level testing within the ZLUDA codebase, see [Unit Testing Framework](). For AMD GPU integration tests, see [Integration Testing]().

## Workflow Architecture

The nightly test system consists of two GitHub Actions workflows that coordinate automated testing:

### Nightly Test Workflow

```mermaid
graph TB
    subgraph "Triggering (trigger_nightly_tests.yml)"
        SCHEDULE["Daily Schedule<br/>08:00 UTC"]
        CHECK_LAST["check_last_nightly_run<br/>GET /actions/workflows/nightly_tests.yml/runs"]
        COMPARE["Compare last_sha<br/>vs current HEAD"]
        TRIGGER["Trigger nightly_tests.yml<br/>if new commits"]
    end
    
    subgraph "Execution (nightly_tests.yml)"
        START["run_tests job<br/>gpu_large runner"]
        CHECKOUT_ZLUDA["Checkout ZLUDA<br/>sparse: rocm_setup_run.sh"]
        INSTALL_ROCM["Install ROCm<br/>6.3.4 + AMDGPU 31.20"]
        CHECKOUT_PTX["Checkout vosen/ptx_tests"]
        DOWNLOAD["Download Latest<br/>zluda-linux-*.tar.gz"]
        EXTRACT["Extract ZLUDA<br/>zluda/libcuda.so.1"]
    end
    
    subgraph "Test Execution"
        RUSTUP["Install Rust<br/>nightly toolchain"]
        PARALLEL["Launch 24 Parallel Shards<br/>cargo run --shard-index i"]
        COLLECT["Wait for all PIDs<br/>aggregate exit codes"]
        UPLOAD["Upload Logs<br/>output_*.log artifacts"]
    end
    
    SCHEDULE --> CHECK_LAST
    CHECK_LAST --> COMPARE
    COMPARE -->|"new commits"| TRIGGER
    TRIGGER --> START
    
    START --> CHECKOUT_ZLUDA
    CHECKOUT_ZLUDA --> INSTALL_ROCM
    INSTALL_ROCM --> CHECKOUT_PTX
    CHECKOUT_PTX --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> RUSTUP
    
    RUSTUP --> PARALLEL
    PARALLEL --> COLLECT
    COLLECT --> UPLOAD
```

**Sources:** [.github/workflows/trigger_nightly_tests.yml:1-23](), [.github/workflows/nightly_tests.yml:1-60]()

The workflow uses a two-stage design where `trigger_nightly_tests.yml` checks for new commits and invokes `nightly_tests.yml` only when there are changes since the last successful run.

## Configuration and Environment

The nightly test environment is defined by several key parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `ROCM_VERSION` | 6.3.4 | ROCm runtime version for GPU operations |
| `AMDGPU_VERSION` | 31.20 | AMD GPU driver version |
| `TEST_THREADS` | 24 | Number of parallel shards |
| `runs-on` | `gpu_large` | GitHub runner with AMD GPU |

**Sources:** [.github/workflows/nightly_tests.yml:7-9](), [.github/workflows/nightly_tests.yml:13]()

The `gpu_large` runner provides access to AMD GPU hardware capable of executing the full test suite. This differs from the `gpu_small` runner used for standard CI unit tests [.github/workflows/push_master.yml:112](), which handles lighter workloads.

## Test Repository Integration

The nightly tests execute against the `vosen/ptx_tests` repository, which is a separate collection of PTX test cases:

```mermaid
graph LR
    subgraph "ZLUDA Repository"
        ZLUDA_SRC["vosen/ZLUDA<br/>Source Code"]
        WORKFLOWS[".github/workflows<br/>nightly_tests.yml"]
        ROCM_SCRIPT["rocm_setup_run.sh<br/>Environment Setup"]
    end
    
    subgraph "Test Repository"
        PTX_TESTS["vosen/ptx_tests<br/>Test Cases"]
        CARGO_RUN["cargo run -r<br/>Test Runner"]
        SHARD_ARGS["--shard-index i<br/>--shard-count 24"]
    end
    
    subgraph "ZLUDA Pre-Release"
        GITHUB_RELEASE["Latest Pre-Release<br/>zluda-linux-*.tar.gz"]
        LIBCUDA["zluda/libcuda.so.1<br/>CUDA Driver Emulation"]
    end
    
    WORKFLOWS -->|"Sparse checkout"| ROCM_SCRIPT
    WORKFLOWS -->|"Full checkout"| PTX_TESTS
    WORKFLOWS -->|"Download via robinraju/release-downloader"| GITHUB_RELEASE
    
    PTX_TESTS --> CARGO_RUN
    CARGO_RUN -->|"Pass path"| LIBCUDA
    CARGO_RUN --> SHARD_ARGS
```

**Sources:** [.github/workflows/nightly_tests.yml:23-32]()

The workflow checks out the `ptx_tests` repository at [.github/workflows/nightly_tests.yml:23-25]() and downloads the latest ZLUDA pre-release build at [.github/workflows/nightly_tests.yml:26-32](). This ensures tests run against the most recent ZLUDA build from the `push_master` workflow.

## Parallel Sharding Mechanism

The nightly tests use 24-way parallel sharding to reduce execution time:

```mermaid
graph TB
    subgraph "Shard Distribution"
        RUNNER["Test Runner<br/>cargo run -r"]
        ARGS["Arguments:<br/>zluda/libcuda.so.1<br/>--shard-index $i<br/>--shard-count 24"]
    end
    
    subgraph "Parallel Execution"
        S0["Shard 0<br/>PID 1001<br/>output_0.log"]
        S1["Shard 1<br/>PID 1002<br/>output_1.log"]
        S2["Shard 2<br/>PID 1003<br/>output_2.log"]
        SDOTS["..."]
        S23["Shard 23<br/>PID 1024<br/>output_23.log"]
    end
    
    subgraph "Synchronization"
        WAIT["wait for all PIDs<br/>collect exit codes"]
        CHECK["Check all exit codes<br/>error_occurred=0/1"]
        EXIT["exit $error_occurred"]
    end
    
    RUNNER --> ARGS
    ARGS --> S0
    ARGS --> S1
    ARGS --> S2
    ARGS --> SDOTS
    ARGS --> S23
    
    S0 --> WAIT
    S1 --> WAIT
    S2 --> WAIT
    SDOTS --> WAIT
    S23 --> WAIT
    
    WAIT --> CHECK
    CHECK --> EXIT
```

**Sources:** [.github/workflows/nightly_tests.yml:38-54]()

The sharding implementation uses bash arrays and background processes:

```bash
pids=()
exit_codes=()
for i in $(seq 0 $((${{ env.TEST_THREADS }} - 1))); do
  cargo run -r -- zluda/libcuda.so.1 --shard-index $i --shard-count ${{ env.TEST_THREADS }} > output_$i.log 2>&1 &
  pids+=($!)
done
for pid in "${pids[@]}"; do
  wait $pid
  exit_codes+=($?)
done
```

Each shard executes independently with its own log file, and the workflow aggregates all exit codes to determine overall success.

**Sources:** [.github/workflows/nightly_tests.yml:38-54]()

## Scheduling and Trigger Logic

The nightly tests use a smart triggering mechanism to avoid redundant runs:

```mermaid
sequenceDiagram
    participant Cron as "GitHub Cron<br/>08:00 UTC Daily"
    participant Check as "check_last_nightly_run"
    participant API as "GitHub API<br/>/actions/workflows/.../runs"
    participant Compare as "Comparison Logic"
    participant Nightly as "nightly_tests.yml"
    
    Cron->>Check: Trigger workflow_dispatch
    Check->>API: GET last completed run
    API-->>Check: workflow_runs[0].head_sha
    Check->>Compare: Set last_sha output
    Compare->>Compare: if last_sha != github.sha
    alt New commits exist
        Compare->>Nightly: Invoke via uses: ./.github/workflows/
        Nightly->>Nightly: Execute full test suite
    else No new commits
        Compare->>Compare: Skip execution
    end
```

**Sources:** [.github/workflows/trigger_nightly_tests.yml:1-23]()

The trigger workflow queries the GitHub API at [.github/workflows/trigger_nightly_tests.yml:12-17]() to retrieve the SHA of the last completed nightly test run. It compares this against the current HEAD SHA at [.github/workflows/trigger_nightly_tests.yml:21]() and only invokes the nightly test workflow if new commits exist.

### API Request Details

The workflow uses the `octokit/request-action` to query the GitHub REST API:

```yaml
route: GET /repos/${{github.repository}}/actions/workflows/nightly_tests.yml/runs?per_page=1&status=completed
```

This retrieves only the most recent completed run, extracting its `head_sha` via JSONPath: `fromJson(steps.check_last_run.outputs.data).workflow_runs[0].head_sha`.

**Sources:** [.github/workflows/trigger_nightly_tests.yml:12-18]()

## Test Execution Flow

The complete execution sequence includes environment setup, test running, and artifact collection:

### Environment Setup

1. **Sparse Checkout**: The workflow checks out only the ROCm setup script from the ZLUDA repository to minimize disk usage [.github/workflows/nightly_tests.yml:16-20]()
2. **ROCm Installation**: Executes `rocm_setup_run.sh` which configures apt repositories for ROCm and AMDGPU, installs `hip-runtime-amd` and `amdgpu-dkms`, and sets up `udev` rules for GPU access [.github/workflows/rocm_setup_run.sh:1-29]()
3. **Test Repository**: Full checkout of `vosen/ptx_tests` [.github/workflows/nightly_tests.yml:23-25]()
4. **ZLUDA Binary**: Downloads and extracts the latest pre-release build [.github/workflows/nightly_tests.yml:26-32]()

### Test Runner Invocation

Each shard invokes the `ptx_tests` runner with three key arguments:

| Argument | Example Value | Purpose |
|----------|---------------|---------|
| Library path | `zluda/libcuda.so.1` | Path to ZLUDA's CUDA driver emulation |
| `--shard-index` | `0` to `23` | Which subset of tests to run |
| `--shard-count` | `24` | Total number of shards |

**Sources:** [.github/workflows/nightly_tests.yml:41]()

The test runner distributes tests across shards using a deterministic algorithm, ensuring each test runs exactly once across all shards.

### Log Collection

Each shard writes to a separate log file:

```bash
cargo run -r -- zluda/libcuda.so.1 --shard-index $i --shard-count 24 > output_$i.log 2>&1 &
```

After all shards complete, the workflow uploads all logs as a single artifact named `output_logs` [.github/workflows/nightly_tests.yml:55-60](). The `if: always()` condition ensures logs are uploaded even if tests fail, facilitating debugging.

**Sources:** [.github/workflows/nightly_tests.yml:41](), [.github/workflows/nightly_tests.yml:55-60]()

## Error Handling and Aggregation

The workflow implements robust error aggregation across all parallel shards:

```bash
error_occurred=0
for i in "${!exit_codes[@]}"; do
  if [ ${exit_codes[$i]} -ne 0 ]; then
    error_occurred=1
  fi
done
exit $error_occurred
```

**Sources:** [.github/workflows/nightly_tests.yml:48-54]()

This logic ensures the workflow reports failure if any shard fails, while still allowing all shards to complete and upload their logs. The workflow tracks individual process exit codes in the `exit_codes` array and sets `error_occurred=1` if any non-zero exit code is detected.

## Workflow Relationship to Release Pipeline

The nightly tests depend on artifacts produced by the release pipeline:

```mermaid
graph TB
    subgraph "Push to Master"
        PUSH["git push origin master"]
        BUILD_WORKFLOW["push_master.yml<br/>Build (Linux)"]
        RELEASE["GitHub Pre-Release<br/>zluda-linux-*.tar.gz"]
    end
    
    subgraph "Nightly Trigger"
        CRON["Daily 08:00 UTC"]
        CHECK["Check for new commits<br/>compare HEAD vs last run"]
        TRIGGER_COND["If new commits exist"]
    end
    
    subgraph "Nightly Execution"
        DOWNLOAD["robinraju/release-downloader<br/>latest: true<br/>preRelease: true"]
        EXTRACT["Extract zluda/libcuda.so.1"]
        RUN_TESTS["Run 24 parallel shards<br/>against ptx_tests"]
    end
    
    PUSH --> BUILD_WORKFLOW
    BUILD_WORKFLOW --> RELEASE
    
    CRON --> CHECK
    CHECK --> TRIGGER_COND
    TRIGGER_COND -->|"Yes"| DOWNLOAD
    RELEASE -.->|"Downloads latest"| DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> RUN_TESTS
```

**Sources:** [.github/workflows/push_master.yml:54-64](), [.github/workflows/nightly_tests.yml:26-32](), [.github/workflows/trigger_nightly_tests.yml:19-22]()

The `push_master.yml` workflow creates a pre-release with each push to master [.github/workflows/push_master.yml:56-64](). The nightly test workflow downloads this latest pre-release using `robinraju/release-downloader@v1` with `latest: true` and `preRelease: true` parameters [.github/workflows/nightly_tests.yml:26-32](). This ensures nightly tests always validate the most recent build.

## Comparison with Standard CI Tests

The nightly test suite differs from the standard unit/integration tests defined in `pr_master.yml` and `push_master.yml`:

| Aspect | Standard CI Tests | Nightly Tests |
|--------|----------------------|---------------|
| **Repository** | `vosen/ZLUDA` codebase | External `vosen/ptx_tests` |
| **Frequency** | Every PR and push | Daily (if new commits) |
| **Parallelism** | Sequential per binary | 24-way sharding |
| **Runner** | `gpu_small` | `gpu_large` |
| **Build** | `cargo export` from source | Downloads pre-release |
| **Test Source** | `test_ptx!` macro in-crate | External PTX corpus |

**Sources:** [.github/workflows/nightly_tests.yml:9](), [.github/workflows/nightly_tests.yml:13](), [.github/workflows/pr_master.yml:94-95](), [.github/workflows/pr_master.yml:120-124]()

Standard CI tests use `cargo export` to prepare test binaries for execution on `gpu_small` runners [.github/workflows/pr_master.yml:120-134](). Nightly tests instead download the compiled ZLUDA driver and use it to run the external `ptx_tests` suite on a more powerful `gpu_large` runner [.github/workflows/nightly_tests.yml:13-32]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rocm_setup_build.sh](.github/workflows/rocm_setup_build.sh)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [cuda_types/Cargo.toml](cuda_types/Cargo.toml)
- [cuda_types/src/cusparse.rs](cuda_types/src/cusparse.rs)
- [cuda_types/src/dark_api.rs](cuda_types/src/dark_api.rs)
- [dark_api/Cargo.toml](dark_api/Cargo.toml)
- [dark_api/src/fatbin.rs](dark_api/src/fatbin.rs)
- [dark_api/src/lib.rs](dark_api/src/lib.rs)
- [detours-sys/build.rs](detours-sys/build.rs)
- [geekbench.svg](geekbench.svg)
- [ptx/Cargo.toml](ptx/Cargo.toml)
- [ptx/lib/zluda_ptx_impl.bc](ptx/lib/zluda_ptx_impl.bc)
- [ptx/lib/zluda_ptx_impl.cpp](ptx/lib/zluda_ptx_impl.cpp)
- [ptx/src/lib.rs](ptx/src/lib.rs)
- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/pass/mod.rs](ptx/src/pass/mod.rs)
- [ptx/src/pass/replace_instructions_with_functions.rs](ptx/src/pass/replace_instructions_with_functions.rs)
- [ptx/src/test/mod.rs](ptx/src/test/mod.rs)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [zluda/Cargo.toml](zluda/Cargo.toml)
- [zluda/src/impl/driver.rs](zluda/src/impl/driver.rs)
- [zluda/src/impl/library.rs](zluda/src/impl/library.rs)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_bindgen/src/main.rs](zluda_bindgen/src/main.rs)
- [zluda_common/Cargo.toml](zluda_common/Cargo.toml)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)
- [zluda_inject/Cargo.toml](zluda_inject/Cargo.toml)
- [zluda_inject/src/bin.rs](zluda_inject/src/bin.rs)
- [zluda_redirect/Cargo.toml](zluda_redirect/Cargo.toml)
- [zluda_redirect/src/lib.rs](zluda_redirect/src/lib.rs)

</details>



This page provides definitions and technical details for terms, jargon, and architectural patterns used throughout the ZLUDA codebase.

## Core Domain Concepts

### PTX (Parallel Thread Execution)
The low-level virtual machine and instruction set architecture (ISA) used by NVIDIA CUDA. ZLUDA consumes PTX text or binaries and translates them into executable code for non-NVIDIA GPUs [README.md:1-1](). In ZLUDA, PTX is parsed into an AST defined in `ptx_parser` [ptx_parser/src/lib.rs:21-22]() and then lowered to LLVM IR [ptx/src/pass/llvm/emit.rs:65-70]().

### HIP & ROCm
**ROCm** (Radeon Open Compute) is AMD's open-source software stack for GPU computing. **HIP** (Heterogeneous-compute Interface for Portability) is a C++ runtime API that allows developers to write portable code for both NVIDIA and AMD. ZLUDA often targets ROCm libraries (like `rocBLAS` or `MIOpen`) as backends for CUDA library emulation [zluda_common/src/lib.rs:11-15]().

### SASS, GCN, and RDNA
*   **SASS**: The actual hardware-specific ISA (Streaming Assembler) for NVIDIA GPUs. Unlike PTX (virtual), SASS is what runs on the hardware.
*   **GCN / RDNA**: Architectural generations of AMD GPUs (Graphics Core Next and Radeon DNA). ZLUDA translates PTX into LLVM IR, which the AMDGPU LLVM backend then compiles into GCN/RDNA machine code [ptx/src/pass/llvm/emit.rs:109-111]().

### Wavefront vs. Warp
*   **Warp**: A group of 32 threads in NVIDIA hardware that execute in lock-step.
*   **Wavefront**: The AMD equivalent of a warp. On GCN/RDNA, a wavefront typically consists of 64 threads (though some newer RDNA hardware supports 32) [ptx/src/test/spirv_run/mod.rs:112-112]().

### Fatbin (Fat Binary)
A container format used by CUDA to store multiple versions of GPU code (PTX and SASS) for different GPU architectures within a single host executable. ZLUDA parses these using `FatbincWrapper` and `FatbinHeader` [zluda_common/src/lib.rs:7-7]() to extract PTX code for translation [dark_api/src/fatbin.rs:1-10]().

### Dark API
Undocumented or internal CUDA Driver API functions that are not part of the public headers but are used by NVIDIA's own libraries (like `cuBLAS`). ZLUDA implements these to ensure compatibility with unmodified NVIDIA binaries [cuda_types/src/dark_api.rs:1-10]().

---

## ZLUDA-Specific Patterns

### ZludaObject
A trait used to wrap raw CUDA handles into Rust types. It facilitates the mapping between the opaque handles expected by the CUDA API and the internal ZLUDA implementation objects [zluda_common/src/lib.rs:176-185]().

### LiveCheck & COOKIE
A safety mechanism used to validate that a pointer passed from the application is a valid ZLUDA-allocated object.
*   **COOKIE**: A specific bit pattern stored at the start of ZLUDA objects.
*   **LiveCheck**: A utility that checks for this magic cookie before dereferencing a handle to prevent crashes from invalid API usage [zluda_common/src/lib.rs:183-183]().

### SpirvWord
Despite the name, in the current ZLUDA architecture, this type is used as a generic identifier/operand representation during PTX translation passes, even when the target is LLVM rather than SPIR-V [ptx/src/pass/llvm/emit.rs:68-68]().

### Directive2
An intermediate representation (IR) element used during PTX transformation passes. It represents either a global variable declaration or a method (function/kernel) [ptx/src/pass/llvm/emit.rs:72-76]().

### Code Entity Mapping: API Interception
The following diagram shows how CUDA API calls are mapped from the application space into ZLUDA's implementation using the `implemented!` macro and `FromCuda` trait.

**API Mapping Flow**
```mermaid
graph TD
    App["Application Call (e.g., cuCtxCreate)"] -- "Library Redirection" --> ZL["zluda/src/lib.rs"]
    ZL -- "macro: implemented!" --> NC["cuda_normalize_fn!"]
    NC -- "trait: FromCuda" --> FC["zluda_common/src/lib.rs"]
    FC -- "Validation" --> Impl["zluda/src/impl/driver.rs"]
    
    subgraph "Code Entities"
        ZL_File["zluda/src/lib.rs:74-75"]
        FC_Trait["zluda_common/src/lib.rs:94-97"]
        Driver_Impl["zluda/src/impl/driver.rs"]
    end
```
Sources: [zluda/src/lib.rs:33-48](), [zluda/src/lib.rs:74-75](), [zluda_common/src/lib.rs:94-97]()

---

## Key Crate Names

| Crate | Purpose |
| :--- | :--- |
| `zluda` | The main implementation of the CUDA Driver API (`nvcuda.dll` / `libcuda.so`) [zluda/src/lib.rs:1-10](). |
| `ptx_parser` | A Winnow-based parser that converts PTX text into an AST [ptx_parser/src/lib.rs:152-155](). |
| `ptx` | The compiler backend that transforms PTX AST into LLVM IR and manages compilation passes [ptx/src/lib.rs:1-10](). |
| `zluda_common` | Shared utilities, error types (`CudaErrorType`), and the `FromCuda` trait [zluda_common/src/lib.rs:46-49](). |
| `zluda_inject` | Utility for injecting ZLUDA into existing processes [zluda_inject/src/bin.rs:1-5](). |
| `zluda_redirect` | Handles library call redirection for different OS platforms [zluda_redirect/src/lib.rs:1-10](). |
| `cuda_types` | Rust FFI bindings for CUDA types and undocumented Dark API structures [cuda_types/src/dark_api.rs:1-5](). |

---

## PTX Translation Pipeline

The translation from PTX to executable code involves several stages, moving from raw text to an AST, then through various passes, and finally to LLVM IR.

**Translation Data Flow**
```mermaid
graph LR
    PTX_Text["PTX Source Text"] -- "ptx_parser" --> AST["AST (ptx_parser/src/ast.rs)"]
    AST -- "ptx/src/pass/mod.rs" --> D2["Directive2 IR"]
    D2 -- "Transformation Passes" --> D2_Opt["Normalized Directive2"]
    D2_Opt -- "ptx/src/pass/llvm/emit.rs" --> LLVM_IR["LLVM Module"]
    LLVM_IR -- "LLVM AMDGPU Backend" --> Binary["GPU Binary (GCN/RDNA)"]

    subgraph "Transformation Passes"
        P1["insert_post_saturation.rs"]
        P2["instruction_mode_to_global_mode"]
        P3["replace_instructions_with_functions"]
    end
```
Sources: [ptx_parser/src/ast.rs:14-19](), [ptx/src/pass/llvm/emit.rs:65-70](), [ptx/src/pass/insert_post_saturation.rs:4-7](), [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:106-111]()

### PTX Runtime Implementation
Certain PTX instructions or special registers (like `%clock`) cannot be directly mapped to single LLVM instructions. ZLUDA uses a pre-compiled LLVM bitcode library, `zluda_ptx_impl.bc`, which contains implementations for these complex operations [ptx/lib/zluda_ptx_impl.bc:1-4]().

### Mode Register System
PTX instructions often have implicit state (e.g., floating-point rounding modes). ZLUDA's `instruction_mode_to_global_mode` pass resolves these modes and ensures the GPU's mode registers are correctly configured or that instructions are emitted with the correct explicit flags [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:113-118]().

Sources: [ptx/src/pass/llvm/emit.rs:1-20](), [ptx/src/pass/instruction_mode_to_global_mode/mod.rs:25-32](), [zluda_common/src/lib.rs:1-20](), [Cargo.toml:5-50]()