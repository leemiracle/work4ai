<!-- source: DeepWiki mcp.deepwiki.com · repo vosen/ZLUDA · page 2 System Architecture · fetched 2026-11-19 -->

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

