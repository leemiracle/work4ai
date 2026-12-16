<!-- source: DeepWiki mcp.deepwiki.com · repo vosen/ZLUDA · page 5 Core Runtime Implementation · fetched 2026-11-19 -->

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

