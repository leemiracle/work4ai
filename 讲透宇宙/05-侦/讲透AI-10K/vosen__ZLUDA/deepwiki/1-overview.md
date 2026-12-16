<!-- source: DeepWiki mcp.deepwiki.com · repo vosen/ZLUDA · page 1 Overview · fetched 2026-11-19 -->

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

