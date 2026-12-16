# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer.json](.devcontainer.json)
- [.github/workflows/ci_linux.yml](.github/workflows/ci_linux.yml)
- [.github/workflows/ci_windows.yml](.github/workflows/ci_windows.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/cudnn-sys/build/cudnn_sdk.rs](crates/cudnn-sys/build/cudnn_sdk.rs)
- [guide/src/cuda/pipeline.md](guide/src/cuda/pipeline.md)
- [guide/src/features.md](guide/src/features.md)
- [guide/src/guide/getting_started.md](guide/src/guide/getting_started.md)
- [guide/src/guide/safety.md](guide/src/guide/safety.md)
- [guide/src/guide/tips.md](guide/src/guide/tips.md)
- [guide/src/introduction.md](guide/src/introduction.md)

</details>



**Purpose**: This document provides a high-level introduction to the Rust-CUDA project, explaining its goals, architecture, and core components. It serves as an entry point for understanding how Rust code is compiled to run on NVIDIA GPUs using the CUDA toolkit.

**Scope**: This page covers the project's purpose, compilation pipeline, and major components at a conceptual level. For detailed information about the layered architecture and component interactions, see [Project Architecture](#1.1). For a complete catalog of all crates and their specific roles, see [Crate Ecosystem](#1.2).

## What is Rust-CUDA

Rust-CUDA is an ecosystem of libraries and tools for writing and executing GPU code fully in Rust [README.md:1-8](). The project enables Rust as a first-class language for GPU computing by providing a custom compiler backend that generates highly optimized PTX code and safe host-side libraries to execute it.

The project is currently being rebooted and is in active development [README.md:10-17](). It addresses the need for a modern, memory-safe alternative to CUDA C++ by leveraging Rust's ownership model and type system to catch common GPU programming errors at compile time.

**Key Benefits:**
- **Memory Safety:** Rust's ownership system prevents many data races and memory errors common in CUDA C++ [guide/src/guide/safety.md:3-8]().
- **Performance:** Automatic application of `noalias` (similar to `__restrict__`) to kernel parameters [guide/src/features.md:129]().
- **Modern Tooling:** Use Cargo for managing both host and device dependencies [guide/src/guide/getting_started.md:73-104]().
- **Integrated Pipeline:** A single build command can compile GPU kernels and link them into the host binary [guide/src/cuda/pipeline.md:37-64]().

Sources: [README.md:1-17](), [guide/src/guide/safety.md:3-8](), [guide/src/features.md:129](), [guide/src/guide/getting_started.md:73-104]()

## Compilation Pipeline

Rust-CUDA replaces the traditional NVIDIA `nvcc` workflow with a custom `rustc` backend. This allows standard Rust code to be compiled directly into PTX (Parallel Thread Execution) assembly.

### End-to-End Flow

```mermaid
graph LR
    RustSource["Rust Source<br/>(cuda_std)"]
    BuildScript["build.rs<br/>(CudaBuilder)"]
    Rustc["rustc compiler"]
    NvvmBackend["rustc_codegen_nvvm<br/>(Backend)"]
    LibNVVM["libnvvm<br/>(NVIDIA)"]
    PTX["PTX Assembly<br/>(.ptx)"]
    HostApp["Host Application<br/>(cust)"]
    GPU["NVIDIA GPU"]
    
    RustSource --> BuildScript
    BuildScript --> Rustc
    Rustc --> NvvmBackend
    NvvmBackend --> LibNVVM
    LibNVVM --> PTX
    PTX --> HostApp
    HostApp --> GPU
```

**Compilation (build time):**
1. **Source**: Kernels are written in Rust using the `cuda_std` library [guide/src/guide/getting_started.md:113-128]().
2. **Orchestration**: A `build.rs` script uses `CudaBuilder` to invoke the compiler [guide/src/cuda/pipeline.md:70-72]().
3. **Backend**: `rustc_codegen_nvvm` translates Rust MIR into NVVM IR (a subset of LLVM IR) [guide/src/cuda/pipeline.md:66-67]().
4. **NVIDIA libNVVM**: The IR is passed to NVIDIA's `libnvvm` to generate optimized PTX [guide/src/cuda/pipeline.md:22-23]().

**Runtime (execution time):**
1. **Loading**: The host application loads the generated PTX using the `cust` library [guide/src/guide/safety.md:72-79]().
2. **JIT**: The CUDA driver JIT-compiles PTX into SASS (machine code) for the specific GPU [guide/src/cuda/pipeline.md:58-60]().
3. **Execution**: Kernels are launched across grids and blocks [guide/src/guide/getting_started.md:35-43]().

Sources: [guide/src/cuda/pipeline.md:1-72](), [guide/src/guide/getting_started.md:113-128](), [guide/src/guide/safety.md:72-79]()

## Major Components

The repository is organized into several functional layers, from low-level compiler internals to high-level domain libraries.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Compiler Layer"
        rustc_codegen_nvvm["rustc_codegen_nvvm"]
        nvvm_ffi["nvvm (FFI)"]
    end
    
    subgraph "Build Layer"
        cuda_builder["cuda_builder"]
        ptx_compiler["ptx_compiler"]
    end
    
    subgraph "Device Layer"
        cuda_std["cuda_std"]
        cuda_std_macros["cuda_std_macros"]
    end
    
    subgraph "Host Layer"
        cust["cust (Safe Wrapper)"]
        cust_raw["cust_raw (FFI)"]
        cust_core["cust_core"]
    end
    
    subgraph "Specialized"
        blastoff["blastoff (cuBLAS)"]
        cudnn["cudnn"]
        gpu_rand["gpu_rand"]
    end
    
    cuda_builder --> rustc_codegen_nvvm
    rustc_codegen_nvvm --> nvvm_ffi
    cuda_std --> cuda_std_macros
    cust --> cust_raw
    cust --> cust_core
    blastoff --> cust
    cudnn --> cust_raw
```

Sources: [Cargo.toml:1-64](), [guide/src/cuda/pipeline.md:65-73]()

### Core Component Summary

| Component | Role | Description |
|-----------|------|-------------|
| `rustc_codegen_nvvm` | **Compiler** | The custom backend that plugs into `rustc` to generate GPU code [Cargo.toml:18](). |
| `cuda_builder` | **Build Tool** | Simplifies the process of compiling kernel crates from a `build.rs` [Cargo.toml:5](). |
| `cuda_std` | **Standard Library** | Provides `no_std` compatible primitives for GPU threads, memory, and math [Cargo.toml:6](). |
| `cust` | **Host Runtime** | High-level, safe Rust wrapper for the CUDA Driver API [Cargo.toml:10](). |
| `cust_raw` | **FFI** | Low-level unsafe bindings to the CUDA Driver API [Cargo.toml:13](). |

Sources: [Cargo.toml:1-20](), [guide/src/cuda/pipeline.md:65-73]()

## Development Workflow

A project typically splits into a **host crate** (CPU) and a **kernel crate** (GPU).

1. **Kernel Crate**: Uses `cuda_std` and marks entry points with `#[kernel]` [guide/src/guide/getting_started.md:113-128]().
2. **Build Script**: The host's `build.rs` uses `cuda_builder` to compile the kernel crate [guide/src/guide/getting_started.md:86-88]().
3. **Host Execution**: The host uses `cust` to allocate memory (`DeviceBuffer`), transfer data, and `launch!` kernels [guide/src/guide/safety.md:72-79]().

For a detailed walkthrough, see [Project Architecture](#1.1).

## Infrastructure and Testing

The project maintains rigorous CI/CD to ensure compatibility across CUDA versions and OS platforms.

- **Docker Images**: Provided for Ubuntu and RockyLinux, containing pre-configured CUDA, Rust, and LLVM 7 [guide/src/guide/getting_started.md:20-25](), [.github/workflows/ci_linux.yml:25-42]().
- **Cross-Platform**: CI runs on both Linux and Windows [.github/workflows/ci_linux.yml:1](), [.github/workflows/ci_windows.yml:1]().
- **Compiletests**: A custom testing framework validates that Rust code correctly compiles to PTX for various compute capabilities [tests/compiletests/Cargo.toml:1-10](), [.github/workflows/ci_linux.yml:174-191]().

Sources: [.github/workflows/ci_linux.yml:25-42, 174-191](), [guide/src/guide/getting_started.md:20-25]()

## Current Status

- **Rust Support**: Supports closures, enums, loops, match, and 128-bit integer emulation [guide/src/features.md:19-32]().
- **CUDA Support**: Integrated with Driver API, cuDNN, and cuBLAS (via `blastoff`) [guide/src/features.md:45-53]().
- **Requirements**: Requires NVIDIA GPU (Maxwell+), CUDA 12.0+, and LLVM 7.x [guide/src/guide/getting_started.md:5-18]().

For details on supported features, see the [Supported Features Guide](guide/src/features.md).

---

# Page: Project Architecture

# Project Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer.json](.devcontainer.json)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [crates/cuda_builder/src/lib.rs](crates/cuda_builder/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/allocator.rs](crates/rustc_codegen_nvvm/src/allocator.rs)
- [crates/rustc_codegen_nvvm/src/back.rs](crates/rustc_codegen_nvvm/src/back.rs)
- [crates/rustc_codegen_nvvm/src/const_ty.rs](crates/rustc_codegen_nvvm/src/const_ty.rs)
- [crates/rustc_codegen_nvvm/src/context.rs](crates/rustc_codegen_nvvm/src/context.rs)
- [crates/rustc_codegen_nvvm/src/lib.rs](crates/rustc_codegen_nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/link.rs](crates/rustc_codegen_nvvm/src/link.rs)
- [crates/rustc_codegen_nvvm/src/mono_item.rs](crates/rustc_codegen_nvvm/src/mono_item.rs)
- [crates/rustc_codegen_nvvm/src/nvvm.rs](crates/rustc_codegen_nvvm/src/nvvm.rs)
- [crates/rustc_codegen_nvvm/src/ty.rs](crates/rustc_codegen_nvvm/src/ty.rs)
- [guide/src/introduction.md](guide/src/introduction.md)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



## Purpose and Scope

This document provides an overview of the Rust-CUDA project's layered architecture, describing how the major components are organized and how they interact to enable GPU programming in Rust. It focuses on the high-level structure, the five primary architectural layers, and the data flow from source code to GPU execution.

For detailed information about individual crates, see [Crate Ecosystem](#1.2). For build system specifics, see [Build System](#4). For compiler implementation details, see [NVVM Compiler Backend](#3). For host-side and device-side programming guides, see [Host-Side Programming](#6) and [Device-Side Programming](#5).

## Layered Architecture Overview

The Rust-CUDA project is organized into five distinct architectural layers, each with specific responsibilities and well-defined interfaces:

```mermaid
graph TB
    subgraph Layer5["Supporting Infrastructure Layer"]
        CI["CI/CD Workflows<br/>.github/workflows"]
        Containers["Docker Containers<br/>container/"]
        Tests["Compile Tests<br/>tests/compiletests"]
        PTXParser["PTX Analysis<br/>crates/ptx"]
    end
    
    subgraph Layer4["Specialized Libraries Layer"]
        Optix["optix<br/>Ray Tracing API"]
        CuDNN["cudnn<br/>Deep Learning"]
        Blastoff["blastoff<br/>Linear Algebra"]
        GpuRand["gpu_rand<br/>RNG on GPU"]
    end
    
    subgraph Layer3["Host Runtime Layer"]
        Cust["cust<br/>Safe High-Level API"]
        CustCore["cust_core<br/>no_std Core Types"]
        CustRaw["cust_raw<br/>FFI Bindings"]
        CustDerive["cust_derive<br/>Procedural Macros"]
    end
    
    subgraph Layer2["Device Code Layer"]
        CudaStd["cuda_std<br/>GPU Standard Library"]
        CudaStdMacros["cuda_std_macros<br/>@kernel, @gpu_only"]
    end
    
    subgraph Layer1["Build Tools Layer"]
        CudaBuilder["cuda_builder<br/>Build Orchestration"]
        FindCuda["find_cuda_helper<br/>SDK Discovery"]
    end
    
    subgraph Layer0["Compiler Backend Layer"]
        RustcNVVM["rustc_codegen_nvvm<br/>NVVM Backend"]
        NVVMMacros["rustc_codegen_nvvm_macros<br/>Proc Macros"]
        NVVM["nvvm<br/>libnvvm Bindings"]
    end
    
    CudaBuilder --> RustcNVVM
    CudaBuilder --> FindCuda
    CudaBuilder --> CudaStd
    
    CudaStd --> CudaStdMacros
    
    Cust --> CustCore
    Cust --> CustRaw
    Cust --> CustDerive
    
    Optix --> Cust
    CuDNN --> CustRaw
    Blastoff --> Cust
    GpuRand --> CudaStd
    
    RustcNVVM --> NVVM
    RustcNVVM --> NVVMMacros
    
    Tests --> RustcNVVM
    PTXParser -.-> RustcNVVM
```

**Sources:** [README.md:1-17](), [crates/rustc_codegen_nvvm/src/lib.rs:1-53](), [crates/cuda_builder/src/lib.rs:1-11]()

## Complete Compilation and Execution Pipeline

The Rust-CUDA system transforms Rust source code into executable GPU kernels through a multi-stage pipeline:

```mermaid
graph LR
    RustSrc["Rust Source<br/>with cuda_std"]
    BuildScript["build.rs<br/>CudaBuilder"]
    Rustc["rustc compiler"]
    Backend["rustc_codegen_nvvm.so<br/>NVVM Backend"]
    LibNVVM["libnvvm<br/>NVIDIA Compiler"]
    PTX["PTX Assembly<br/>.ptx file"]
    HostApp["Host Application<br/>using cust"]
    CudaDriver["CUDA Driver API<br/>cust_raw"]
    GPU["GPU Execution"]
    
    RustSrc --> BuildScript
    BuildScript -->|"invokes with<br/>-Zcodegen-backend"| Rustc
    Rustc --> Backend
    Backend -->|"generates LLVM IR"| LibNVVM
    LibNVVM -->|"produces"| PTX
    PTX -->|"loaded by<br/>Module::from_ptx()"| HostApp
    HostApp -->|"launches kernels<br/>via launch!()"| CudaDriver
    CudaDriver --> GPU
```

**Sources:** [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179](), [crates/cuda_builder/src/lib.rs:59-164]()

## Layer 0: Compiler Backend Layer

The **Compiler Backend Layer** is the foundation of Rust-CUDA, responsible for translating Rust code to PTX assembly. It operates as a custom `rustc` codegen backend via the `NvvmCodegenBackend` struct [crates/rustc_codegen_nvvm/src/lib.rs:100-105]().

### Key Components

| Crate | Purpose | Key Files |
|-------|---------|-----------|
| `rustc_codegen_nvvm` | Main codegen backend implementing rustc interfaces | `crates/rustc_codegen_nvvm/src/lib.rs` |
| `nvvm` | FFI bindings to NVIDIA's libnvvm library | `crates/rustc_codegen_nvvm/src/nvvm.rs` |

### Architecture

```mermaid
graph TB
    RustcInterface["NvvmCodegenBackend<br/>CodegenBackend trait"]
    CodegenCx["CodegenCx<br/>Compilation Context"]
    Builder["Builder<br/>LLVM IR Generation"]
    TypeSystem["Type System<br/>ty.rs"]
    Intrinsics["Intrinsics Handler<br/>intrinsic.rs"]
    NVVMLib["NvvmProgram<br/>libnvvm API"]
    
    RustcInterface --> CodegenCx
    CodegenCx --> Builder
    CodegenCx --> TypeSystem
    Builder --> Intrinsics
    Builder -->|"feeds LLVM IR to"| NVVMLib
    NVVMLib -->|"produces"| PTXOutput["PTX Assembly"]
```

The backend intercepts normal Rust compilation at the codegen phase [crates/rustc_codegen_nvvm/src/lib.rs:179-184](). It generates LLVM IR using a `CodegenCx` context [crates/rustc_codegen_nvvm/src/context.rs:48-108](), manages GPU-specific types [crates/rustc_codegen_nvvm/src/ty.rs:56-192](), and passes bitcode to `libnvvm` via `codegen_bitcode_modules` for final PTX generation [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179]().

**Sources:** [crates/rustc_codegen_nvvm/src/lib.rs:84-105](), [crates/rustc_codegen_nvvm/src/context.rs:111-173](), [crates/rustc_codegen_nvvm/src/nvvm.rs:92-132]()

## Layer 1: Build Tools Layer

The **Build Tools Layer** provides the developer-facing API for integrating GPU kernel compilation into Rust build processes.

### Key Components

| Crate | Purpose |
|-------|---------|
| `cuda_builder` | High-level API for configuring and invoking the NVVM backend |
| `find_cuda_helper` | Locates CUDA SDK installations across different platforms |

### Build Process Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer build.rs"
    participant CB as "CudaBuilder"
    participant Rustc as "rustc + nvvm backend"
    participant OutDir as "OUT_DIR"
    
    Dev->>CB: "CudaBuilder::new()"
    CB->>Rustc: "invoke with -Zcodegen-backend"
    Rustc->>Rustc: "compile device crates"
    Rustc-->>CB: "PTX output"
    CB->>OutDir: "copy PTX files"
```

The `CudaBuilder` allows configuration of architecture (e.g., `Compute70`), optimization levels, and floating-point behaviors like `ftz` (flush-to-zero) [crates/cuda_builder/src/lib.rs:60-154]().

**Sources:** [crates/cuda_builder/src/lib.rs:13-164]()

## Layer 2: Device Code Layer

The **Device Code Layer** provides the standard library for GPU kernels, enabling developers to write device-side code in Rust.

### Key Components

| Crate | Purpose | Key Features |
|-------|---------|--------------|
| `cuda_std` | GPU standard library | Thread intrinsics, shared memory, warp operations |
| `cuda_std_macros` | Attribute macros | `#[kernel]`, `#[gpu_only]` |

The backend handles the `kernel` attribute by adding it to `nvvm.annotations` metadata, which informs `libnvvm` that the function is a GPU entry point [crates/rustc_codegen_nvvm/src/mono_item.rs:102-115]().

**Sources:** [crates/rustc_codegen_nvvm/src/mono_item.rs:56-130]()

## Layer 3: Host Runtime Layer

The **Host Runtime Layer** provides safe, ergonomic Rust wrappers around the CUDA Driver API for managing GPU resources and launching kernels from the CPU.

### Key Components

| Crate | Purpose | Design |
|-------|---------|--------|
| `cust` | High-level safe API | RAII-based resource management |
| `cust_raw` | Low-level FFI bindings | Raw unsafe bindings generated from CUDA headers |

**Sources:** [README.md:1-17]()

## Layer 5: Supporting Infrastructure Layer

The **Supporting Infrastructure Layer** provides development tools and testing frameworks.

### Components

```mermaid
graph TB
    subgraph CI["CI/CD Workflows"]
        BuildJob["build.yml"]
        TestJob["test.yml"]
    end
    
    subgraph Testing["Testing"]
        Framework["compiletest"]
    end
    
    subgraph Toolchain["Toolchain"]
        TC["rust-toolchain.toml"]
    end
```

The project uses a specific nightly toolchain (e.g., `nightly-2026-04-02`) and requires components like `rustc-dev` and `llvm-tools-preview` to build the custom backend [rust-toolchain.toml:1-4]().

**Sources:** [rust-toolchain.toml:1-4]()

## Complete Data Flow: Source to Execution

The following diagram shows the complete journey of code through the system:

```mermaid
flowchart TB
    Start["Rust Source Files<br/>(device code)"]
    BuildRS["build.rs<br/>CudaBuilder"]
    
    Compile["rustc invocation<br/>-Zcodegen-backend=nvvm"]
    Backend["rustc_codegen_nvvm<br/>generates LLVM IR"]
    LibNVVM["libnvvm compilation<br/>LLVM IR → PTX"]
    
    PTXFile["kernels.ptx"]
    
    HostMain["main.rs<br/>(Host application)"]
    ModuleLoad["Module::from_ptx()"]
    KernelLaunch["launch!() macro"]
    
    Start --> BuildRS
    BuildRS --> Compile
    Compile --> Backend
    Backend --> LibNVVM
    LibNVVM --> PTXFile
    PTXFile --> ModuleLoad
    HostMain --> ModuleLoad
    ModuleLoad --> KernelLaunch
```

**Sources:** [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179](), [crates/cuda_builder/src/lib.rs:60-154]()

## Design Principles

The architecture follows several key principles:

1. **Layered Separation**: Clear boundaries between the compiler backend, build tools, and runtime libraries.
2. **NVVM Compatibility**: The backend ensures that generated LLVM IR satisfies `libnvvm` requirements, including specific IR versions [crates/rustc_codegen_nvvm/src/nvvm.rs:103-115]().
3. **Dead Code Elimination**: The backend performs internalization and DCE passes before passing code to `libnvvm` to minimize PTX size [crates/rustc_codegen_nvvm/src/nvvm.rs:96-97]().
4. **Rust Integration**: Leverages `rustc_codegen_ssa` to integrate deeply with the standard Rust compiler pipeline [crates/rustc_codegen_nvvm/src/lib.rs:105-179]().

**Sources:** [crates/rustc_codegen_nvvm/src/nvvm.rs:84-115](), [crates/rustc_codegen_nvvm/src/lib.rs:105-135]()

---

# Page: Crate Ecosystem

# Crate Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_linux.yml](.github/workflows/ci_linux.yml)
- [.github/workflows/ci_windows.yml](.github/workflows/ci_windows.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/blastoff/Cargo.toml](crates/blastoff/Cargo.toml)
- [crates/cuda_builder/Cargo.toml](crates/cuda_builder/Cargo.toml)
- [crates/cuda_std/Cargo.toml](crates/cuda_std/Cargo.toml)
- [crates/cuda_std_macros/Cargo.toml](crates/cuda_std_macros/Cargo.toml)
- [crates/cudnn-sys/Cargo.toml](crates/cudnn-sys/Cargo.toml)
- [crates/cudnn-sys/build/cudnn_sdk.rs](crates/cudnn-sys/build/cudnn_sdk.rs)
- [crates/cust_derive/Cargo.toml](crates/cust_derive/Cargo.toml)
- [crates/gpu_rand/Cargo.toml](crates/gpu_rand/Cargo.toml)
- [crates/nvvm/Cargo.toml](crates/nvvm/Cargo.toml)
- [crates/optix-sys/Cargo.toml](crates/optix-sys/Cargo.toml)
- [crates/optix/Cargo.toml](crates/optix/Cargo.toml)
- [crates/ptx/Cargo.toml](crates/ptx/Cargo.toml)
- [crates/ptx_compiler/Cargo.toml](crates/ptx_compiler/Cargo.toml)
- [crates/rustc_codegen_nvvm_macros/Cargo.toml](crates/rustc_codegen_nvvm_macros/Cargo.toml)

</details>



This page catalogs all crates in the Rust-CUDA repository, describing their roles, dependencies, and organization. The crates are organized into functional layers that work together to enable Rust programming on NVIDIA GPUs.

For information about how these layers interact in the overall architecture, see [Project Architecture](#1.1). For details on using specific crates, consult their respective detailed sections later in this guide.

---

## Layered Architecture

The Rust-CUDA ecosystem is structured in five primary layers, each serving a distinct purpose in the compilation and execution pipeline.

```mermaid
graph TB
    subgraph Compiler["Compiler Backend Layer"]
        rustc_codegen_nvvm["rustc_codegen_nvvm"]
        nvvm["nvvm"]
        rustc_macros["rustc_codegen_nvvm_macros"]
    end
    
    subgraph Build["Build Tools Layer"]
        cuda_builder["cuda_builder"]
        find_cuda["find_cuda_helper"]
    end
    
    subgraph Device["Device Code Layer"]
        cuda_std["cuda_std"]
        cuda_std_macros["cuda_std_macros"]
        gpu_rand["gpu_rand"]
    end
    
    subgraph Host["Host Runtime Layer"]
        cust["cust"]
        cust_core["cust_core"]
        cust_raw["cust_raw"]
        cust_derive["cust_derive"]
    end
    
    subgraph Specialized["Specialized Libraries"]
        optix["optix"]
        optix_sys["optix-sys"]
        cudnn["cudnn"]
        cudnn_sys["cudnn-sys"]
        blastoff["blastoff"]
    end
    
    subgraph Support["Supporting Infrastructure"]
        ptx["ptx"]
        ptx_compiler["ptx_compiler"]
    end
    
    rustc_codegen_nvvm --> nvvm
    rustc_codegen_nvvm --> rustc_macros
    
    cuda_builder --> rustc_codegen_nvvm
    cuda_builder --> find_cuda
    
    cuda_std --> cuda_std_macros
    gpu_rand --> cuda_std
    
    cust --> cust_core
    cust --> cust_raw
    cust --> cust_derive
    
    optix --> cust
    optix --> optix_sys
    cudnn --> cust_raw
    cudnn --> cudnn_sys
    blastoff --> cust
    
    ptx_compiler --> cust_raw
```

**Layered Organization of Rust-CUDA Crates**

Sources: [Cargo.toml:3-64](), [crates/cuda_std/Cargo.toml:1-17](), [crates/optix/Cargo.toml:1-29]()

---

## Crate Catalog

The following table provides a comprehensive listing of all crates, their types, and primary purposes.

| Crate Name | Type | Layer | Primary Purpose |
|------------|------|-------|-----------------|
| `rustc_codegen_nvvm` | dylib | Compiler Backend | Rustc backend that compiles Rust to PTX via LLVM/NVVM |
| `nvvm` | Library | Compiler Backend | FFI bindings to NVIDIA's libnvvm compiler library |
| `rustc_codegen_nvvm_macros` | Proc-macro | Compiler Backend | Procedural macros for the NVVM backend implementation |
| `cuda_builder` | Library | Build Tools | Orchestrates PTX compilation in build scripts |
| `find_cuda_helper` | Library | Build Tools | Locates CUDA SDK installations across platforms |
| `cuda_std` | Library | Device Code | Standard library for GPU kernels (thread ops, warp intrinsics, shared memory) |
| `cuda_std_macros` | Proc-macro | Device Code | `#[kernel]`, `#[gpu_only]`, and other device-side attributes |
| `gpu_rand` | Library | Device Code | Random number generation for device code (xoroshiro RNGs) |
| `cust` | Library | Host Runtime | High-level safe wrapper around CUDA Driver API |
| `cust_core` | Library | Host Runtime | `no_std` core types shared between host and device |
| `cust_raw` | Library | Host Runtime | Low-level FFI bindings to CUDA Driver API |
| `cust_derive` | Proc-macro | Host Runtime | `DeviceCopy` derive macro and related procedural macros |
| `optix` | Library | Specialized | Safe wrapper for NVIDIA OptiX ray tracing API |
| `optix-sys` | Library | Specialized | Raw FFI bindings to OptiX library |
| `cudnn` | Library | Specialized | Safe wrapper for cuDNN deep learning primitives |
| `cudnn-sys` | Library | Specialized | Raw FFI bindings to cuDNN library |
| `blastoff` | Library | Specialized | Safe wrapper for cuBLAS linear algebra operations |
| `ptx` | Library | Supporting | Parser and analyzer for PTX assembly |
| `ptx_compiler` | Library | Supporting | PTX compilation utilities |

Sources: [Cargo.toml:3-64](), [crates/cuda_builder/Cargo.toml:1-9](), [crates/cuda_std/Cargo.toml:1-17](), [crates/cust_derive/Cargo.toml:1-18](), [crates/gpu_rand/Cargo.toml:1-20](), [crates/nvvm/Cargo.toml:1-10]()

---

## Layer 1: Compiler Backend

### rustc_codegen_nvvm

**Location**: `crates/rustc_codegen_nvvm/`  
**Crate Type**: Dynamic library (`dylib`)

The core compiler backend that implements a custom codegen backend for `rustc`. It intercepts the normal Rust compilation pipeline and redirects it through NVIDIA's `libnvvm` to produce PTX assembly suitable for GPU execution.

**Key responsibilities**:
- LLVM IR generation via `Builder` trait
- Intrinsic translation (math, atomics, thread operations)
- Type layout computation for GPU memory model
- i128 emulation via vector operations
- Debug info (DWARF) generation
- NVVM metadata and attribute management

**Dependencies**: `nvvm`, `rustc_codegen_nvvm_macros`, various `rustc_*` crates (private)

Sources: [Cargo.toml:18-19](), [Cargo.toml:66-67]()

### nvvm

**Location**: `crates/nvvm/`  
**Crate Type**: Library

FFI bindings to NVIDIA's `libnvvm` library, which compiles LLVM IR (NVVM IR subset) into PTX assembly. Provides raw access to functions like `nvvmCreateProgram`, `nvvmCompileProgram`, and `nvvmGetCompiledResult`.

**Key types**:
- `NvvmProgram` - Wrapper around `libnvvm` compilation unit
- `NvvmArch` - Target architecture selection (e.g., Blackwell/Compute100 support via `llvm19` feature) [crates/nvvm/Cargo.toml:13-17]()

Sources: [crates/nvvm/Cargo.toml:1-10](), [crates/nvvm/Cargo.toml:20]()

### rustc_codegen_nvvm_macros

**Location**: `crates/rustc_codegen_nvvm_macros/`  
**Crate Type**: Procedural macro library

Provides procedural macros used internally by the NVVM backend for code generation and boilerplate reduction.

Sources: [Cargo.toml:19]()

---

## Layer 2: Build Tools

### cuda_builder

**Location**: `crates/cuda_builder/`  
**Crate Type**: Library

Orchestrates the compilation of Rust code to PTX within `build.rs` scripts. Discovers or builds the `rustc_codegen_nvvm` backend, invokes `rustc` with appropriate flags, and manages architecture-specific compilation.

**Key features**:
- `llvm19` feature propagates to `nvvm` and `rustc_codegen_nvvm` to support newer architectures [crates/cuda_builder/Cargo.toml:20-24]()
- Optional `rustc_codegen_nvvm` dependency for direct backend integration [crates/cuda_builder/Cargo.toml:18]()

Sources: [crates/cuda_builder/Cargo.toml:1-9](), [Cargo.toml:71]()

---

## Layer 3: Device Code

### cuda_std

**Location**: `crates/cuda_std/`  
**Crate Type**: Library (`no_std`)

The standard library for GPU kernel code, providing device-side functionality. This is the primary API used when writing GPU kernels in Rust.

**Key modules**:
- Thread/block/grid index queries
- Warp-level primitives (shuffles, votes, reductions)
- Shared memory allocation and synchronization
- Math intrinsics via `glam` and `vek` integration [crates/cuda_std/Cargo.toml:11-12]()

Sources: [crates/cuda_std/Cargo.toml:1-17](), [Cargo.toml:70]()

### cuda_std_macros

**Location**: `crates/cuda_std_macros/`  
**Crate Type**: Procedural macro library

Provides attribute macros for annotating device code:
- `#[kernel]` - Marks functions as GPU kernel entry points
- `#[gpu_only]` - Ensures code only compiles for GPU targets

Sources: [crates/cuda_std/Cargo.toml:13]()

### gpu_rand

**Location**: `crates/gpu_rand/`  
**Crate Type**: Library

Provides GPU-friendly random number generation based on the xoroshiro family of RNGs. Implements the `rand_core` traits for compatibility.

**Dependencies**:
- `cust_core` for host/device shared types [crates/gpu_rand/Cargo.toml:13]()
- `cuda_std` when targeting `os = "cuda"` [crates/gpu_rand/Cargo.toml:15-16]()

Sources: [crates/gpu_rand/Cargo.toml:1-20]()

---

## Layer 4: Host Runtime

### cust

**Location**: `crates/cust/`  
**Crate Type**: Library

High-level, safe Rust wrapper around the CUDA Driver API. Provides RAII types, Result-based error handling, and ergonomic APIs for GPU programming from the host.

Sources: [Cargo.toml:10](), [crates/optix/Cargo.toml:11]()

### cust_core

**Location**: `crates/cust_core/`  
**Crate Type**: Library (`no_std`)

Core types and traits shared between host and device code. Enables types to be used in both contexts.

Sources: [Cargo.toml:11](), [crates/gpu_rand/Cargo.toml:13]()

### cust_raw

**Location**: `crates/cust_raw/`  
**Crate Type**: Library

Raw FFI bindings to the CUDA Driver API, generated via `bindgen` from CUDA SDK headers.

**Build features**:
- `nvvm` feature for linking against the NVVM compiler library [crates/nvvm/Cargo.toml:20]()
- `cublas` and `driver` features for specialized API access [crates/blastoff/Cargo.toml:11](), [crates/optix/Cargo.toml:12]()

Sources: [.github/workflows/ci_linux.yml:128-129](), [Cargo.toml:13]()

### cust_derive

**Location**: `crates/cust_derive/`  
**Crate Type**: Procedural macro library

Provides derive macros for `cust`, such as `DeviceCopy`.

Sources: [crates/cust_derive/Cargo.toml:1-18]()

---

## Layer 5: Specialized Libraries

### optix

**Location**: `crates/optix/`  
**Crate Type**: Library

Safe Rust wrapper for NVIDIA OptiX ray tracing API.

**Note**: OptiX-related crates are often disabled in CI due to SDK installation complexity [Cargo.toml:21-31]().

Sources: [crates/optix/Cargo.toml:1-29]()

### cudnn-sys

**Location**: `crates/cudnn-sys/`  
**Crate Type**: Library

Raw FFI bindings to cuDNN library. The build script includes a `CudnnSdk` helper to locate headers and parse versions (e.g., `CUDNN_MAJOR`, `CUDNN_MINOR`) [crates/cudnn-sys/build/cudnn_sdk.rs:7-24]().

Sources: [crates/cudnn-sys/build/cudnn_sdk.rs:1-162]()

### blastoff

**Location**: `crates/blastoff/`  
**Crate Type**: Library

Safe wrapper for cuBLAS (CUDA Basic Linear Algebra Subprograms).

Sources: [crates/blastoff/Cargo.toml:1-17]()

---

## Supporting Infrastructure

### ptx

**Location**: `crates/ptx/`  
**Crate Type**: Library

Parser and analyzer for PTX (Parallel Thread Execution) assembly.

Sources: [Cargo.toml:16]()

### ptx_compiler

**Location**: `crates/ptx_compiler/`  
**Crate Type**: Library

Utilities for PTX compilation.

Sources: [Cargo.toml:17]()

---

## Dependency Relationships

```mermaid
graph LR
    subgraph host["Host Side"]
        cust["cust"]
        cust_raw["cust_raw"]
        cust_core["cust_core"]
    end
    
    subgraph device["Device Side"]
        cuda_std["cuda_std"]
        gpu_rand["gpu_rand"]
    end
    
    subgraph build["Build Pipeline"]
        cuda_builder["cuda_builder"]
        rcn["rustc_codegen_nvvm"]
        nvvm_lib["nvvm"]
    end

    cuda_builder --> rcn
    rcn --> nvvm_lib
    nvvm_lib --> cust_raw
    
    gpu_rand --> cuda_std
    gpu_rand --> cust_core
    
    cust --> cust_raw
    cust --> cust_core
```

**Dependency Flow between Primary Ecosystem Components**

Sources: [crates/nvvm/Cargo.toml:20](), [crates/gpu_rand/Cargo.toml:11-16](), [crates/cuda_builder/Cargo.toml:27-28]()

---

## Procedural Macro Crates

Three crates provide procedural macros for different layers of the system:

| Macro Crate | Serves | Primary File |
|-------------|--------|--------------|
| `rustc_codegen_nvvm_macros` | Compiler backend | `crates/rustc_codegen_nvvm_macros` |
| `cuda_std_macros` | Device code | `crates/cuda_std_macros` |
| `cust_derive` | Host runtime | `crates/cust_derive` |

All three follow the standard procedural macro crate structure with `proc-macro = true` in their `Cargo.toml`.

Sources: [crates/cust_derive/Cargo.toml:12](), [Cargo.toml:7](), [Cargo.toml:19]()

---

## Cross-Platform Considerations

The ecosystem handles platform-specific paths for CUDA and cuDNN:

- **Windows**: Searches `C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA` and handles `vX.Y` directory patterns [crates/cudnn-sys/build/cudnn_sdk.rs:114-131]().
- **Linux**: Searches `/usr/local/cuda` and arch-specific paths like `/usr/include/x86_64-linux-gnu` [crates/cudnn-sys/build/cudnn_sdk.rs:96-105]().

Sources: [crates/cudnn-sys/build/cudnn_sdk.rs:93-142](), [.github/workflows/ci_linux.yml:25-42](), [.github/workflows/ci_windows.yml:27-61]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/container_images.yml](.github/workflows/container_images.yml)
- [.github/workflows/deploy_guide.yml](.github/workflows/deploy_guide.yml)
- [container/rockylinux9-cuda12/Dockerfile](container/rockylinux9-cuda12/Dockerfile)
- [container/rockylinux9-cuda13/Dockerfile](container/rockylinux9-cuda13/Dockerfile)
- [container/ubuntu24-cuda12-llvmdebug/Dockerfile](container/ubuntu24-cuda12-llvmdebug/Dockerfile)
- [container/ubuntu24-cuda12/Dockerfile](container/ubuntu24-cuda12/Dockerfile)
- [container/ubuntu24-cuda13/Dockerfile](container/ubuntu24-cuda13/Dockerfile)
- [guide/src/cuda/pipeline.md](guide/src/cuda/pipeline.md)
- [guide/src/features.md](guide/src/features.md)
- [guide/src/guide/getting_started.md](guide/src/guide/getting_started.md)
- [guide/src/guide/safety.md](guide/src/guide/safety.md)
- [guide/src/guide/tips.md](guide/src/guide/tips.md)

</details>



This page provides a practical introduction to developing GPU kernels with Rust-CUDA. It covers the basic development workflow, prerequisites, and walks through setting up and running your first GPU kernel. For detailed environment setup instructions, see [Environment Setup](#2.1). For a comprehensive step-by-step tutorial, see [Hello World Kernel](#2.2).

## Overview

Rust-CUDA enables GPU programming by providing:
- A custom rustc backend (`rustc_codegen_nvvm`) that compiles Rust to PTX via NVVM IR [guide/src/cuda/pipeline.md:37-64]().
- A build tool (`cuda_builder`) that orchestrates compilation in build scripts [guide/src/cuda/pipeline.md:71-71]().
- A device-side standard library (`cuda_std`) for writing GPU kernels [guide/src/cuda/pipeline.md:68-70]().
- A host-side runtime library (`cust`) for launching kernels and managing GPU resources [guide/src/cuda/pipeline.md:72-74]().

Sources: [guide/src/cuda/pipeline.md:37-74]()

## Prerequisites

### Required Software

| Component | Purpose | Version Requirement |
|-----------|---------|-----------------|
| NVIDIA GPU | Execution hardware | Compute Capability 5.0 (Maxwell) or later [guide/src/guide/getting_started.md:7-7]() |
| NVIDIA Driver | Hardware interface | Version 525+ for CUDA 12; 580+ for CUDA 13 [guide/src/guide/getting_started.md:9-11]() |
| CUDA Toolkit | `libnvvm` access | Version 12.0 or later [guide/src/guide/getting_started.md:8-8]() |
| Rust Toolchain | Compiler | Specific nightly (see `rust-toolchain.toml`) [guide/src/guide/getting_started.md:64-71]() |
| LLVM 7.x | Backend requirement | Version 7.0 to 7.4 [guide/src/guide/getting_started.md:12-18]() |

Sources: [guide/src/guide/getting_started.md:3-18](), [guide/src/guide/getting_started.md:64-71]()

## Development Approaches

### Local Development
Manual installation of LLVM 7.x and CUDA. The backend searches for `llvm-config` or `LLVM_CONFIG` to locate the correct LLVM version [guide/src/guide/getting_started.md:12-18]().

### Container-Based Development
Pre-built Docker images are provided to simplify the complex environment setup, containing both CUDA and LLVM 7 [guide/src/guide/getting_started.md:20-25]().

**Available Images:**
- `ghcr.io/rust-gpu/rust-cuda-ubuntu24-cuda12` [container/ubuntu24-cuda12/Dockerfile:1-90]()
- `ghcr.io/rust-gpu/rust-cuda-ubuntu24-cuda13` [container/ubuntu24-cuda13/Dockerfile:1-90]()
- `ghcr.io/rust-gpu/rust-cuda-rockylinux9-cuda12` [container/rockylinux9-cuda12/Dockerfile:1-93]()
- `ghcr.io/rust-gpu/rust-cuda-rockylinux9-cuda13` [container/rockylinux9-cuda13/Dockerfile:1-93]()

Sources: [guide/src/guide/getting_started.md:20-25](), [.github/workflows/container_images.yml:33-44]()

## Project Structure

A typical Rust-CUDA project consists of a workspace containing a device crate for kernels and a host crate for CPU logic.

```mermaid
graph TB
    subgraph "Project_Workspace"
        Toolchain["rust-toolchain.toml<br/>(Pin nightly version)"]
        
        subgraph "kernels/ (Device_Crate)"
            KernelCargo["Cargo.toml<br/>(crate-type = ['cdylib', 'rlib'])"]
            KernelSrc["src/lib.rs<br/>(#[kernel] unsafe fn)"]
        end
        
        subgraph "src/ (Host_Crate)"
            HostCargo["Cargo.toml<br/>(deps: cust, cuda_builder)"]
            BuildRs["build.rs<br/>(CudaBuilder::new)"]
            HostMain["main.rs<br/>(launch! macro)"]
        end
    end
    
    BuildRs -->|"compiles"| KernelSrc
    KernelSrc -->|"produces"| PTX["OUT_DIR/kernels.ptx"]
    HostMain -->|"includes"| PTX
    KernelCargo -->|"uses"| CudaStd["cuda_std"]
```

Sources: [guide/src/guide/getting_started.md:50-104]()

## Compilation Workflow

The compilation process transforms Rust kernel code into PTX through several stages:

```mermaid
graph LR
    subgraph "Host_Build_Phase"
        B["build.rs"] -->|"calls"| CB["CudaBuilder::build()"]
    end
    
    subgraph "Codegen_Phase"
        CB -->|"spawns"| R["rustc"]
        R -->|"uses"| NVVM_BE["rustc_codegen_nvvm"]
        NVVM_BE -->|"emits"| IR["NVVM IR (.bc)"]
    end
    
    subgraph "NVIDIA_Phase"
        IR -->|"optimized by"| LNV["libNVVM"]
        LNV -->|"outputs"| P["PTX (.ptx)"]
    end
    
    P -->|"embedded in"| HB["Host Binary"]
```

**Key Entities:**
- `rustc_codegen_nvvm`: The custom backend [guide/src/cuda/pipeline.md:66-67]().
- `CudaBuilder`: Helper to drive the backend from `build.rs` [guide/src/cuda/pipeline.md:71-71]().
- `libNVVM`: Closed-source NVIDIA library that generates PTX [guide/src/cuda/pipeline.md:22-24]().

Sources: [guide/src/cuda/pipeline.md:37-74]()

## Runtime Workflow

At runtime, the host application manages the GPU lifecycle using the `cust` crate:

```mermaid
sequenceDiagram
    participant H as "Host (main.rs)"
    participant C as "cust API"
    participant G as "GPU Driver"
    
    H->>C: cust::quick_init()
    C->>G: cuInit + Context Creation
    H->>C: Module::from_ptx(PTX_STR)
    C->>G: cuModuleLoadData (JIT to SASS)
    H->>C: slice.as_dbuf()
    C->>G: cuMemAlloc + cuMemcpyHtoD
    H->>C: launch!(kernel<<<grid, block, 0, stream>>>(...))
    C->>G: cuLaunchKernel
    H->>C: stream.synchronize()
    G-->>H: Execution Complete
```

Sources: [guide/src/cuda/pipeline.md:37-74](), [guide/src/guide/safety.md:69-79]()

## Safety and Undefined Behavior

Developing for GPUs in Rust introduces specific safety constraints due to the parallel execution model.

### Behavior Considered Undefined
- **Data Races:** Multiple threads writing to the same memory without synchronization [guide/src/guide/safety.md:31-35]().
- **Aliasing Violations:** Passing overlapping mutable pointers or mixing immutable references with mutable pointers for the same data [guide/src/guide/safety.md:106-114]().
- **Context Violations:** Accessing memory from a different CUDA context [guide/src/guide/safety.md:83-84]().

### Kernel Invariants
The caller must ensure:
- Parameter count and types match the kernel definition [guide/src/guide/safety.md:99-105]().
- Buffers are large enough for the kernel's access patterns [guide/src/guide/safety.md:115-116]().
- Dynamic shared memory allocation matches kernel expectations [guide/src/guide/safety.md:117-117]().

Sources: [guide/src/guide/safety.md:1-118]()

## Performance Tips

- **Dead Code Elimination (DCE):** Avoid deriving `Debug` in GPU crates, as the backend currently has limited global DCE, leading to large PTX files [guide/src/guide/tips.md:7-9]().
- **Recursion:** Do not use recursion. GPU stacks (local memory) are very limited; overflows cause `InvalidAddress` errors [guide/src/guide/tips.md:11-15]().
- **Memory Type:** Use Unified Memory (`as_unified_ptr()`) for ease of use across GPU/CPU boundaries [guide/src/guide/safety.md:89-92]().

Sources: [guide/src/guide/tips.md:1-15](), [guide/src/guide/safety.md:89-92]()

## Next Steps

- **[Environment Setup](#2.1)** — Detailed guide on installing CUDA, LLVM 7, and using Docker containers.
- **[Hello World Kernel](#2.2)** — Step-by-step tutorial building a vector addition kernel.
- **[Device-Side Programming](#5)** — Detailed documentation on using `cuda_std` and the `#[kernel]` macro.
- **[Host-Side Programming](#6)** — Detailed documentation on using `cust` for resource management.

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/container_images.yml](.github/workflows/container_images.yml)
- [.github/workflows/deploy_guide.yml](.github/workflows/deploy_guide.yml)
- [container/rockylinux9-cuda12/Dockerfile](container/rockylinux9-cuda12/Dockerfile)
- [container/rockylinux9-cuda13/Dockerfile](container/rockylinux9-cuda13/Dockerfile)
- [container/ubuntu24-cuda12-llvmdebug/Dockerfile](container/ubuntu24-cuda12-llvmdebug/Dockerfile)
- [container/ubuntu24-cuda12/Dockerfile](container/ubuntu24-cuda12/Dockerfile)
- [container/ubuntu24-cuda13/Dockerfile](container/ubuntu24-cuda13/Dockerfile)
- [crates/rustc_codegen_nvvm/CHANGELOG.md](crates/rustc_codegen_nvvm/CHANGELOG.md)
- [crates/rustc_codegen_nvvm/Cargo.toml](crates/rustc_codegen_nvvm/Cargo.toml)
- [crates/rustc_codegen_nvvm/build.rs](crates/rustc_codegen_nvvm/build.rs)
- [flake.nix](flake.nix)

</details>



## Purpose and Scope

This document describes how to set up a development environment for building and running Rust-CUDA projects. It covers installation of the CUDA SDK, LLVM 7.1 (or 19) with NVPTX support, Rust toolchain configuration, and environment variables. For information about using the build system after setup, see [Build System](#4). For details on the compiler backend itself, see [NVVM Compiler Backend](#3).

## Prerequisites

Rust-CUDA requires specific versions of several components to function correctly:

| Component | Version Required | Purpose |
|-----------|-----------------|---------|
| CUDA Toolkit | 11.8.0+ / 12.x / 13.x | Provides `libnvvm.so` for PTX compilation |
| LLVM | 7.1.0 or 19.x | Must be built with NVPTX target enabled |
| Rust | nightly | Uses unstable compiler features (rustc-private) |
| Operating System | Linux (Ubuntu 24.04, RockyLinux 9) | Native CUDA support |

```mermaid
graph TB
    subgraph "Host System Requirements"
        OS["Linux OS<br/>(Ubuntu/RockyLinux)"]
        NvidiaDriver["NVIDIA GPU Driver"]
        NvidiaGPU["NVIDIA GPU<br/>(Compute Capability 6.1+)"]
    end
    
    subgraph "Build Dependencies"
        CudaSDK["CUDA Toolkit 12.x/13.x<br/>libnvvm.so in nvvm/lib64"]
        LLVM7["LLVM 7.1.0 / 19.x<br/>Built with NVPTX target"]
        RustNightly["Rust Nightly Toolchain<br/>rust-toolchain.toml"]
        BuildTools["Build Tools<br/>clang, cmake, ninja"]
    end
    
    subgraph "Environment Configuration"
        LLVMConfig["LLVM_LINK_STATIC=1"]
        LibPath["LD_LIBRARY_PATH<br/>/usr/local/cuda/nvvm/lib64"]
        RustLog["RUST_LOG=info"]
    end
    
    OS --> CudaSDK
    NvidiaDriver --> NvidiaGPU
    CudaSDK --> LibPath
    LLVM7 --> LLVMConfig
    RustNightly --> BuildTools
    
    LLVMConfig --> RustCudaBuild["rust-cuda build"]
    LibPath --> RustCudaBuild
    RustLog --> RustCudaBuild
```

**Diagram: Environment Dependencies**

Sources: [container/ubuntu24-cuda12/Dockerfile:1-93](), [container/ubuntu24-cuda13/Dockerfile:1-93](), [container/rockylinux9-cuda12/Dockerfile:1-93](), [container/rockylinux9-cuda13/Dockerfile:1-93]()

## Supported Platforms

The project provides pre-built Docker images for multiple platform combinations:

| OS | CUDA Version | Architectures | Container Image |
|----|--------------|---------------|-----------------|
| Ubuntu 24.04 | 12.8.1 | amd64, arm64 | `ghcr.io/rust-gpu/rust-cuda-ubuntu24-cuda12` |
| Ubuntu 24.04 | 13.0.2 | amd64, arm64 | `ghcr.io/rust-gpu/rust-cuda-ubuntu24-cuda13` |
| RockyLinux 9 | 12.8.1 | amd64, arm64 | `ghcr.io/rust-gpu/rust-cuda-rockylinux9-cuda12` |
| RockyLinux 9 | 13.0.2 | amd64, arm64 | `ghcr.io/rust-gpu/rust-cuda-rockylinux9-cuda13` |

Sources: [.github/workflows/container_images.yml:32-44]()

## Installation Methods

### Method 1: Docker Container (Recommended)

Using a pre-built Docker container is the fastest way to get started, as all dependencies are pre-configured.

```bash
# Pull the container
docker pull ghcr.io/rust-gpu/rust-cuda-ubuntu24-cuda12:latest

# Run with GPU support
docker run --gpus all -it ghcr.io/rust-gpu/rust-cuda-ubuntu24-cuda12:latest
```

The container includes:
- CUDA Toolkit at `/usr/local/cuda`
- LLVM 7.1.0 installed to `/opt/llvm-7` with `llvm-config` symlink
- Rust nightly toolchain (configured via `rust-toolchain.toml`)
- Environment variables: `LD_LIBRARY_PATH`, `LLVM_LINK_STATIC=1`, and `RUST_LOG=info`

Sources: [container/ubuntu24-cuda12/Dockerfile:73-93](), [.github/workflows/container_images.yml:18-103]()

### Method 2: Nix Flake

The repository includes a `flake.nix` that provides a complete development environment for both LLVM 7 and LLVM 19.

```bash
# For LLVM 19 (Modern CUDA 13.2)
nix develop .#v19

# For LLVM 7 (CUDA 12.9)
nix develop .#v7
```

The Nix shell handles symlinking NVIDIA driver libraries from the host into a local `.nix-driver-libs` directory to satisfy runtime dependencies like `libcuda.so.1`.

Sources: [flake.nix:118-175]()

### Method 3: Manual Installation

#### Step 1: Install CUDA Toolkit

Download and install the CUDA Toolkit (12.x or 13.x recommended). The installation provides `libnvvm.so` and `libdevice.10.bc`, which are critical for the [NVVM Compiler Backend](#3).

#### Step 2: Build LLVM 7.1.0 with NVPTX

The [rustc_codegen_nvvm:16-18]() build script attempts to find an existing LLVM installation using `llvm-config`. If not found, it can download a pre-built LLVM for specific targets.

```mermaid
graph LR
    Download["Download llvm-7.1.0.src.tar.xz<br/>from GitHub releases"]
    Extract["Extract source"]
    Configure["Configure with cmake<br/>LLVM_TARGETS_TO_BUILD"]
    Build["Build with ninja/make"]
    Install["Install to /opt/llvm-7"]
    Symlink["Create llvm-config-7 symlink"]
    
    Download --> Extract
    Extract --> Configure
    Configure --> Build
    Build --> Install
    Install --> Symlink
    
    subgraph "CMake Configuration"
        TargetX86["X86 target for amd64"]
        TargetARM["AArch64 target for arm64"]
        TargetNVPTX["NVPTX target (required)"]
        BuildType["CMAKE_BUILD_TYPE=Release"]
        SharedLib["LLVM_BUILD_LLVM_DYLIB=ON"]
        LinkShared["LLVM_LINK_LLVM_DYLIB=ON"]
    end
    
    Configure --> TargetX86
    Configure --> TargetARM
    Configure --> TargetNVPTX
    Configure --> BuildType
    Configure --> SharedLib
    Configure --> LinkShared
```

**Diagram: LLVM Build Process**

Sources: [container/ubuntu24-cuda12/Dockerfile:23-51](), [crates/rustc_codegen_nvvm/build.rs:132-155]()

#### Step 3: Install Rust Toolchain

The project uses a nightly Rust toolchain. The `rustc_codegen_nvvm` crate requires `rustc_private = true` to access internal compiler APIs.

```bash
rustup show  # Reads rust-toolchain.toml and installs nightly
```

Sources: [crates/rustc_codegen_nvvm/Cargo.toml:45-47](), [container/ubuntu24-cuda12/Dockerfile:77-84]()

## Environment Variable Reference

The following variables control the behavior of the build scripts and the runtime linker.

| Variable | Value | Purpose |
|----------|-------|---------|
| `LD_LIBRARY_PATH` | `/usr/local/cuda/nvvm/lib64` | Locate `libnvvm.so` for PTX generation |
| `LLVM_LINK_STATIC` | `1` | Link LLVM statically into the codegen backend |
| `LLVM_CONFIG` | `/path/to/llvm-config` | Used by `build.rs` to find LLVM 7 |
| `LLVM_CONFIG_19` | `/path/to/llvm-config-19` | Used by `build.rs` to find LLVM 19 |
| `CUDA_HOME` | `/usr/local/cuda` | Base path for CUDA SDK discovery |

```mermaid
graph TB
    subgraph "Code Entities"
        BRS["crates/rustc_codegen_nvvm/build.rs"]
        FLLVM["find_llvm_config()"]
        FLLVM19["find_llvm_config_llvm19()"]
        FLLVM7["find_llvm_config_llvm7()"]
    end

    subgraph "Environment Variables"
        EV19["LLVM_CONFIG_19"]
        EV7["LLVM_CONFIG"]
        EVC["CUDA_HOME"]
    end

    EV19 --> FLLVM19
    EV7 --> FLLVM7
    EVC --> FLLVM19
    FLLVM19 --> FLLVM
    FLLVM7 --> FLLVM
    FLLVM --> BRS
```

**Diagram: LLVM Discovery Logic in build.rs**

Sources: [crates/rustc_codegen_nvvm/build.rs:89-130](), [container/ubuntu24-cuda12/Dockerfile:87-92]()

## Verification

### Check LLVM and CUDA

```bash
# Verify LLVM version
llvm-config --version

# Verify NVPTX target is available
llvm-config --targets-built | grep NVPTX

# Verify libnvvm exists
ls $LD_LIBRARY_PATH/libnvvm.so
```

### Build the Project

Clone the repository and build the codegen backend:

```bash
git clone https://github.com/Rust-GPU/rust-cuda.git
cd rust-cuda
cargo build -p rustc_codegen_nvvm
```

If the build succeeds, the `rustc_codegen_nvvm` dynamic library is ready to be used as a compiler backend.

Sources: [crates/rustc_codegen_nvvm/Cargo.toml:14-15](), [crates/rustc_codegen_nvvm/build.rs:16-18]()

## Next Steps

- Continue to [Hello World Kernel](#2.2) to write your first GPU kernel.
- Read [CudaBuilder API](#4.1) to understand how the build system invokes the backend.
- Explore [cuda_std Library Overview](#5.1) for device-side programming.

Sources: [crates/rustc_codegen_nvvm/CHANGELOG.md:32-35]()

---

# Page: Hello World Kernel

# Hello World Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/vecadd/Cargo.toml](examples/vecadd/Cargo.toml)
- [examples/vecadd/build.rs](examples/vecadd/build.rs)
- [examples/vecadd/src/main.rs](examples/vecadd/src/main.rs)
- [guide/src/cuda/pipeline.md](guide/src/cuda/pipeline.md)
- [guide/src/features.md](guide/src/features.md)
- [guide/src/guide/getting_started.md](guide/src/guide/getting_started.md)
- [guide/src/guide/safety.md](guide/src/guide/safety.md)
- [guide/src/guide/tips.md](guide/src/guide/tips.md)
- [samples/introduction/async_api/src/main.rs](samples/introduction/async_api/src/main.rs)
- [samples/introduction/matmul/Cargo.toml](samples/introduction/matmul/Cargo.toml)
- [samples/introduction/matmul/kernels/Cargo.toml](samples/introduction/matmul/kernels/Cargo.toml)
- [samples/introduction/matmul/kernels/src/lib.rs](samples/introduction/matmul/kernels/src/lib.rs)
- [samples/introduction/matmul/src/main.rs](samples/introduction/matmul/src/main.rs)

</details>



This page provides a step-by-step tutorial for creating and launching a simple GPU kernel using the Rust-CUDA ecosystem. It covers both device-side kernel code (written with `cuda_std`) and host-side launch code (using `cust`).

## Overview

A complete GPU program in Rust-CUDA consists of three components:

1.  **Device Code**: GPU kernel functions marked with `#[kernel]` from `cuda_std`.
2.  **Build Configuration**: A `build.rs` script using `CudaBuilder` to compile the device crate to PTX.
3.  **Host Code**: A CPU application using `cust` to manage GPU resources and launch kernels.

The project structure typically separates these into a host crate and a sub-crate for kernels [guide/src/guide/getting_started.md:50-62]().

## Component Structure

The following diagram bridges the conceptual "Natural Language Space" to the "Code Entity Space" by showing how specific files and crates interact.

**System Architecture and Data Flow**

```mermaid
graph TB
    subgraph "Device Code (GPU) - kernels/src/lib.rs"
        KernelFn["#[kernel] Function<br/>add(a: &[T], b: &[T], c: *mut T)"]
        CudaStd["cuda_std library<br/>thread::index_1d()"]
    end
    
    subgraph "Build Process - build.rs"
        BuildRs["CudaBuilder::new('kernels')"]
        RustcNVVM["rustc_codegen_nvvm<br/>(Custom Backend)"]
        PTXFile["kernels.ptx<br/>(Embedded via include_str!)"]
    end
    
    subgraph "Host Code (CPU) - src/main.rs"
        QuickInit["cust::quick_init()"]
        Module["Module::from_ptx(PTX)"]
        Launch["launch!() macro"]
        DeviceBuffer["DeviceBuffer&lt;T&gt;"]
    end
    
    KernelFn -->|compiled by| BuildRs
    CudaStd -->|linked into| KernelFn
    BuildRs -->|invokes| RustcNVVM
    RustcNVVM -->|produces| PTXFile
    
    PTXFile -->|loaded by| Module
    QuickInit -->|creates context for| Module
    Module -->|provides function to| Launch
    DeviceBuffer -->|passed as ptr to| Launch
```

**Sources**: [guide/src/guide/getting_started.md:45-62](), [guide/src/cuda/pipeline.md:37-64]()

## Device-Side Kernel Definition

### The `#[kernel]` Attribute
GPU kernels are marked with the `#[kernel]` attribute. This macro enforces specific constraints to ensure compatibility with the NVPTX target and CUDA execution model [guide/src/guide/getting_started.md:134-145]():

| Requirement | Reason |
| :--- | :--- |
| **`unsafe`** | GPU parallel execution and data sharing are incompatible with safe Rust [guide/src/guide/getting_started.md:141-142](). |
| **`no_mangle`** | Ensures the function name is preserved for lookup by the host [guide/src/guide/getting_started.md:137-138](). |
| **`Copy` Parameters** | Kernel parameters are passed via the PTX calling convention [guide/src/guide/getting_started.md:139](). |
| **No Return Value** | Kernels write results into mutable buffers passed as pointers [guide/src/guide/getting_started.md:129-133](). |

### Example Kernel Implementation
A standard vector addition kernel uses `cuda_std::thread` to determine its unique workload.

```rust
// kernels/src/lib.rs
use cuda_std::prelude::*;

#[kernel]
#[allow(improper_ctypes_definitions)]
pub unsafe fn add(a: &[f32], b: &[f32], c: *mut f32) {
    let i = thread::index_1d() as usize;
    if i < a.len() {
        let elem = unsafe { &mut *c.add(i) };
        *elem = a[i] + b[i];
    }
}
```
**Sources**: [guide/src/guide/getting_started.md:113-128]()

### Thread Indexing
Kernels are executed in a grid of blocks. `cuda_std` provides intrinsics to calculate global indices:
*   `thread::index_1d()`: Returns the globally unique 1D thread index [guide/src/guide/getting_started.md:153]().
*   `thread::block_idx()` and `thread::thread_idx()`: Provide 3D coordinates for more complex data layouts [samples/introduction/matmul/kernels/src/lib.rs:11-15]().

## Build Configuration with CudaBuilder

The `build.rs` script uses `cuda_builder::CudaBuilder` to drive the `rustc_codegen_nvvm` backend.

```rust
// build.rs
use cuda_builder::CudaBuilder;

fn main() {
    CudaBuilder::new("kernels")
        .copy_to("kernels.ptx")
        .build()
        .unwrap();
}
```
**Sources**: [examples/vecadd/build.rs:24-35](), [guide/src/cuda/pipeline.md:70-72]()

## Host-Side Kernel Launch

### Memory and Execution Flow
The host must initialize the CUDA Driver API, load the PTX, allocate device memory, and launch the kernel.

**Host-to-Device Interaction**

```mermaid
sequenceDiagram
    participant Host as "Host (CPU)"
    participant Mem as "DeviceBuffer"
    participant Mod as "Module/Function"
    participant GPU as "GPU Execution"

    Host->>Host: cust::quick_init()
    Host->>Mod: Module::from_ptx(PTX)
    Host->>Mem: DeviceBuffer::from_slice(&host_data)
    Host->>Mod: module.get_function("add")
    Host->>GPU: launch!(function<<<grid, block, 0, stream>>>(...))
    GPU-->>Host: Asynchronous Return
    Host->>Host: stream.synchronize()
    Mem->>Host: device_buffer.copy_to(&mut host_data)
```

**Sources**: [samples/introduction/async_api/src/main.rs:31-104](), [guide/src/guide/safety.md:72-79]()

### Key Host APIs in `cust`

| API Entity | Role | File Reference |
| :--- | :--- | :--- |
| `cust::quick_init()` | Initializes the driver and creates a primary context. | [samples/introduction/async_api/src/main.rs:33]() |
| `Module::from_ptx()` | Loads the compiled PTX string into the GPU. | [samples/introduction/async_api/src/main.rs:37]() |
| `DeviceBuffer` | Allocates and manages GPU-resident memory. | [samples/introduction/async_api/src/main.rs:55]() |
| `launch!` | Macro for configuring and executing kernels. | [samples/introduction/async_api/src/main.rs:81]() |
| `Stream` | Manages a queue of asynchronous GPU operations. | [samples/introduction/async_api/src/main.rs:41]() |

## Safety and Invariants

Kernel launches are the most unsafe part of CUDA programming. The caller must uphold several invariants to avoid Undefined Behavior (UB):

1.  **Parameter Matching**: The number and types of arguments in `launch!` must match the kernel definition [guide/src/guide/safety.md:99-103]().
2.  **Aliasing Rules**: Immutable references (`&T`) can be aliased, but mutable access through pointers (`*mut T`) must not violate Rust's exclusivity rules if converted to `&mut T` [guide/src/guide/safety.md:106-114]().
3.  **Buffer Bounds**: The caller must ensure the `DeviceBuffer` is large enough for all accesses the kernel will perform [guide/src/guide/safety.md:115-116]().
4.  **Synchronization**: GPU operations are asynchronous. The CPU must call `stream.synchronize()` or wait on an `Event` before reading results from a buffer modified by a kernel [guide/src/guide/safety.md:69-79]().

**Sources**: [guide/src/guide/safety.md:94-118]()

---

# Page: NVVM Compiler Backend

# NVVM Compiler Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_builder/src/lib.rs](crates/cuda_builder/src/lib.rs)
- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp)
- [crates/rustc_codegen_nvvm/src/allocator.rs](crates/rustc_codegen_nvvm/src/allocator.rs)
- [crates/rustc_codegen_nvvm/src/back.rs](crates/rustc_codegen_nvvm/src/back.rs)
- [crates/rustc_codegen_nvvm/src/builder.rs](crates/rustc_codegen_nvvm/src/builder.rs)
- [crates/rustc_codegen_nvvm/src/const_ty.rs](crates/rustc_codegen_nvvm/src/const_ty.rs)
- [crates/rustc_codegen_nvvm/src/context.rs](crates/rustc_codegen_nvvm/src/context.rs)
- [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs](crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs)
- [crates/rustc_codegen_nvvm/src/intrinsic.rs](crates/rustc_codegen_nvvm/src/intrinsic.rs)
- [crates/rustc_codegen_nvvm/src/lib.rs](crates/rustc_codegen_nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/link.rs](crates/rustc_codegen_nvvm/src/link.rs)
- [crates/rustc_codegen_nvvm/src/llvm.rs](crates/rustc_codegen_nvvm/src/llvm.rs)
- [crates/rustc_codegen_nvvm/src/mono_item.rs](crates/rustc_codegen_nvvm/src/mono_item.rs)
- [crates/rustc_codegen_nvvm/src/nvvm.rs](crates/rustc_codegen_nvvm/src/nvvm.rs)
- [crates/rustc_codegen_nvvm/src/ty.rs](crates/rustc_codegen_nvvm/src/ty.rs)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



## Purpose and Scope

This page provides a deep dive into the `rustc_codegen_nvvm` compiler backend, which translates Rust code to PTX (Parallel Thread Execution) assembly for NVIDIA GPUs. The backend integrates with the Rust compiler (`rustc`) as a custom codegen backend and uses LLVM IR as an intermediate representation before feeding it to NVIDIA's `libnvvm` library for PTX generation.

For information about:
- Building and configuring GPU code, see [Build System](#4)
- Writing device-side GPU kernels, see [Device-Side Programming](#5)
- Host-side runtime execution, see [Host-Side Programming](#6)

## Overview

The NVVM compiler backend serves as a bridge between Rust's compiler infrastructure and NVIDIA's compilation toolchain. It intercepts the normal Rust compilation process and redirects it through a specialized path that generates GPU-compatible code.

**Key Design Constraints:**

- **LLVM 7 Requirement**: The backend primarily targets LLVM 7 bitcode because `libnvvm` expects this format for its input. While the project has added support for newer LLVM versions (like LLVM 19), the core integration remains focused on compatibility with the NVVM IR dialect. [crates/rustc_codegen_nvvm/src/nvvm.rs:46-51](), [crates/rustc_codegen_nvvm/src/llvm.rs:3-5]()
- **Typed Pointers**: Due to the LLVM 7 baseline, the backend handles typed pointers (e.g., `i32*` vs `i8*`), requiring extra casting logic compared to modern LLVM's opaque pointers. [crates/rustc_codegen_nvvm/src/ty.rs:128-158]()
- **No Exception Handling**: GPU code doesn't support standard Rust exceptions. The backend provides an empty `__rust_eh_personality` function to satisfy rustc requirements. [crates/rustc_codegen_nvvm/src/context.rs:122-129]()
- **Limited Standard Library**: Many Rust standard library features aren't available on the GPU. The backend uses `libdevice` and a custom `libintrinsics` to provide GPU-specific implementations of math and core operations. [crates/rustc_codegen_nvvm/src/nvvm.rs:17-18](), [crates/rustc_codegen_nvvm/src/nvvm.rs:130-131]()

The backend is implemented as a dynamically loaded library that rustc loads via the codegen-backend entry point. [crates/rustc_codegen_nvvm/src/lib.rs:84-97]()

Sources: [crates/rustc_codegen_nvvm/src/lib.rs:1-121](), [rust-toolchain.toml:1-4](), [crates/rustc_codegen_nvvm/src/context.rs:122-129](), [crates/rustc_codegen_nvvm/src/nvvm.rs:1-131]()

## Backend Architecture

```mermaid
graph TB
    subgraph "Rustc Compilation Pipeline"
        MIR["MIR<br/>(Mid-level IR)"]
        Backend["NvvmCodegenBackend"]
    end
    
    subgraph "NVVM Backend Core"
        CodegenCx["CodegenCx<br/>Compilation Context"]
        Builder["Builder<br/>LLVM IR Generator"]
        LlvmMod["LlvmMod<br/>LLVM Module Wrapper"]
    end
    
    subgraph "LLVM Infrastructure"
        LLVMContext["llvm::Context"]
        LLVMModule["llvm::Module"]
        LLVMBuilder["llvm::Builder"]
    end
    
    subgraph "Supporting Systems"
        TypeSystem["Type System<br/>LayoutLlvmExt"]
        Intrinsics["Intrinsics Map<br/>LLVM/NVVM Functions"]
        DebugInfo["Debug Info<br/>DWARF Generation"]
        Attributes["Attributes<br/>NVVM Metadata"]
    end
    
    MIR -->|codegen_crate| Backend
    Backend -->|creates| CodegenCx
    CodegenCx -->|contains| LlvmMod
    CodegenCx -->|uses| TypeSystem
    CodegenCx -->|uses| Intrinsics
    CodegenCx -->|uses| DebugInfo
    
    Builder -->|builds with| CodegenCx
    Builder -->|generates IR via| LLVMBuilder
    
    LlvmMod -->|wraps| LLVMContext
    LlvmMod -->|wraps| LLVMModule
    
    TypeSystem -->|queries| CodegenCx
    Attributes -->|applies to| LLVMModule
```

**Diagram: Backend Architecture - Core Components**

The backend architecture consists of three main layers:

1. **Backend Entry Point** (`NvvmCodegenBackend`): Implements rustc's `CodegenBackend` trait. [crates/rustc_codegen_nvvm/src/lib.rs:100-105]()
2. **Compilation Context** (`CodegenCx`): Maintains state during compilation of a codegen unit. [crates/rustc_codegen_nvvm/src/context.rs:48-108]()
3. **IR Generation** (`Builder`): Generates LLVM IR instructions. [crates/rustc_codegen_nvvm/src/builder.rs:44-47]()

Sources: [crates/rustc_codegen_nvvm/src/lib.rs:84-213](), [crates/rustc_codegen_nvvm/src/context.rs:48-108](), [crates/rustc_codegen_nvvm/src/builder.rs:44-132]()

### CodegenCx: The Compilation Context

`CodegenCx` is the central data structure that maintains all state needed during compilation of a single codegen unit (CGU).

```mermaid
graph LR
    CodegenCx["CodegenCx<'ll, 'tcx>"]
    
    CodegenCx -->|"llcx"| LLVMContext["&'ll llvm::Context"]
    CodegenCx -->|"llmod"| LLVMModule["&'ll llvm::Module"]
    CodegenCx -->|"lltypes"| TypeMap["lltypes (Rust→LLVM types)"]
    CodegenCx -->|"instances"| InstanceMap["RefCell<FxHashMap<Instance, Value>>"]
    CodegenCx -->|"intrinsics_map"| IntrinsicsMap["RefCell<FxHashMap<&str, (Vec<Type>, Type)>>"]
    CodegenCx -->|"dbg_cx"| DebugContext["Option<CodegenUnitDebugContext>"]
    CodegenCx -->|"symbols"| Symbols["Symbols (kernel, nvvm_internal, etc.)"]
```

**Diagram: CodegenCx Structure**

Key components of `CodegenCx`:
- **LLVM Module Management**: Holds references to `llmod` and `llcx`. [crates/rustc_codegen_nvvm/src/context.rs:51-52]()
- **Type Caching**: Maps Rust types and variants to LLVM types in `lltypes`. [crates/rustc_codegen_nvvm/src/context.rs:81]()
- **Instance Tracking**: Maps MIR function instances to LLVM function values in `instances`. [crates/rustc_codegen_nvvm/src/context.rs:56]()
- **Intrinsics Registry**: Maintains `intrinsics_map` for available but undeclared functions and `intrinsics` for active ones. [crates/rustc_codegen_nvvm/src/context.rs:89-91]()

Sources: [crates/rustc_codegen_nvvm/src/context.rs:48-108]()

### Builder: LLVM IR Generation

The `Builder` is responsible for generating LLVM IR instructions. It wraps an `llvm::Builder` and implements various rustc `BuilderMethods`. [crates/rustc_codegen_nvvm/src/builder.rs:44-47]()

```mermaid
graph TB
    Builder["Builder<'a, 'll, 'tcx>"]
    BuilderMethods["BuilderMethods Trait"]
    IntrinsicMethods["IntrinsicCallBuilderMethods Trait"]
    AsmMethods["AsmBuilderMethods Trait"]
    DebugMethods["CoverageInfoBuilderMethods Trait"]
    
    Builder -.implements.-> BuilderMethods
    Builder -.implements.-> IntrinsicMethods
    Builder -.implements.-> AsmMethods
    Builder -.implements.-> DebugMethods
    
    BuilderMethods -->|"ret_void(), br(), cond_br()"| ControlFlow["Control Flow"]
    BuilderMethods -->|"add(), mul(), icmp()"| Arithmetic["Arithmetic/Logic"]
    BuilderMethods -->|"load(), store(), alloca()"| Memory["Memory Operations"]
    
    IntrinsicMethods -->|"call_intrinsic()"| LLVMIntrinsics["LLVM/NVVM Intrinsics"]
    
    AsmMethods -->|"codegen_inline_asm()"| InlineAsm["Inline PTX Assembly"]
```

**Diagram: Builder Methods Organization**

The `Builder` handles complex operations such as:
- **i128 Emulation**: Intercepts arithmetic on 128-bit integers to use vector-based emulation. [crates/rustc_codegen_nvvm/src/builder.rs:135-148]()
- **Intrinsic Translation**: Maps Rust intrinsics like `sqrtf32` to NVVM-specific `__nv_sqrtf`. [crates/rustc_codegen_nvvm/src/intrinsic.rs:162-182]()

Sources: [crates/rustc_codegen_nvvm/src/builder.rs:1-226](), [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]()

## Compilation Flow

The compilation process concludes in the `codegen_bitcode_modules` function, which merges generated bitcode and invokes `libnvvm`. [crates/rustc_codegen_nvvm/src/nvvm.rs:69-74]()

1. **Merging**: LLVM modules from different CGUs are merged into a single module. [crates/rustc_codegen_nvvm/src/nvvm.rs:94]()
2. **Passes**: Runs internalization and Dead Code Elimination (DCE) passes to prune unused code before PTX generation. [crates/rustc_codegen_nvvm/src/nvvm.rs:96-97]()
3. **Dependency Injection**: Adds `libdevice` and `libintrinsics` bitcode to the `NvvmProgram`. [crates/rustc_codegen_nvvm/src/nvvm.rs:130-131]()
4. **Verification**: Invokes `prog.verify()` to ensure IR validity before compilation. [crates/rustc_codegen_nvvm/src/nvvm.rs:144-148]()
5. **PTX Generation**: Calls `prog.compile()` with user-specified `NvvmOption` (architecture, FTZ, etc.). [crates/rustc_codegen_nvvm/src/nvvm.rs:170-176]()

Sources: [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179]()

## LLVM Interop

The backend interfaces with LLVM through a custom FFI layer in `llvm.rs` and a C++ shim `RustWrapper.cpp`. [crates/rustc_codegen_nvvm/src/llvm.rs:1-7]()

Key interop features:
- **Custom FFI**: Avoids `llvm-sys` to prevent version conflicts with rustc's internal LLVM. [crates/rustc_codegen_nvvm/src/llvm.rs:3-5]()
- **Target Machine**: Created via `llvm::create_target_machine` using the NVPTX triple. [crates/rustc_codegen_nvvm/src/back.rs:106-121]()
- **Optimization Mapping**: Rust optimization levels are mapped to LLVM levels (e.g., `OptLevel::Aggressive` to `CodeGenOptLevel::Aggressive`). [crates/rustc_codegen_nvvm/src/back.rs:38-53]()

Sources: [crates/rustc_codegen_nvvm/src/llvm.rs:1-125](), [crates/rustc_codegen_nvvm/src/back.rs:78-128]()

## Key Subsystems Overview

The NVVM backend contains several specialized subsystems, each documented in detail in child pages:

| Subsystem | Page | Description |
|-----------|------|-------------|
| **Backend Architecture** | [Backend Architecture](#3.1) | Detailed structure of `CodegenCx` and its integration with rustc queries. |
| **LLVM IR Generation** | [LLVM IR Generation](#3.2) | Implementation of `BuilderMethods` for generating NVPTX-compatible IR. |
| **Type System** | [Type System and Layouts](#3.3) | Mapping Rust types to LLVM, including `LayoutLlvmExt` and address space handling. |
| **Intrinsics** | [Intrinsics and Special Operations](#3.4) | Mapping Rust math and atomic intrinsics to `libdevice` and NVVM. |
| **i128 Emulation** | [i128 Emulation](#3.5) | Emulating 128-bit integers using `<2 x i64>` vectors for LLVM 7 compatibility. |
| **Debug Information** | [Debug Information Generation](#3.6) | Generating DWARF metadata for GPU kernels. |
| **Attributes & Metadata** | [Attributes and Metadata](#3.7) | Handling `#[kernel]` and other NVVM-specific function attributes. |

### Special Considerations

**i128 Operations**: Since LLVM 7's NVPTX target lacks native i128 support, the backend emulates these via vector transformations. [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]()

**Address Spaces**: The backend must track CUDA address spaces (Global, Shared, Constant, Local). Constant memory is specifically monitored to ensure it doesn't exceed the 64KB hardware limit. [crates/rustc_codegen_nvvm/src/context.rs:41-46]()

**Target Features**: The backend synthesizes `target_feature` attributes (like `compute_70`) based on the selected architecture, enabling conditional compilation in Rust code. [crates/rustc_codegen_nvvm/src/lib.rs:135-155]()

Sources: [crates/rustc_codegen_nvvm/src/context.rs:41-46](), [crates/rustc_codegen_nvvm/src/lib.rs:135-155](), [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_nvvm/CHANGELOG.md](crates/rustc_codegen_nvvm/CHANGELOG.md)
- [crates/rustc_codegen_nvvm/Cargo.toml](crates/rustc_codegen_nvvm/Cargo.toml)
- [crates/rustc_codegen_nvvm/build.rs](crates/rustc_codegen_nvvm/build.rs)
- [crates/rustc_codegen_nvvm/src/allocator.rs](crates/rustc_codegen_nvvm/src/allocator.rs)
- [crates/rustc_codegen_nvvm/src/const_ty.rs](crates/rustc_codegen_nvvm/src/const_ty.rs)
- [crates/rustc_codegen_nvvm/src/context.rs](crates/rustc_codegen_nvvm/src/context.rs)
- [crates/rustc_codegen_nvvm/src/lib.rs](crates/rustc_codegen_nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/mono_item.rs](crates/rustc_codegen_nvvm/src/mono_item.rs)
- [crates/rustc_codegen_nvvm/src/ty.rs](crates/rustc_codegen_nvvm/src/ty.rs)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



## Purpose and Scope

This page describes the core architecture of the `rustc_codegen_nvvm` backend, focusing on the two primary structures (`CodegenCx` and `Builder`) and how they integrate with rustc's codegen infrastructure. This covers the overall organizational structure and responsibilities of major components.

For details on specific subsystems, see:
- LLVM IR generation mechanisms: [LLVM IR Generation](#3.2)
- Type system and layout handling: [Type System and Layouts](#3.3)
- Intrinsic translation: [Intrinsics and Special Operations](#3.4)
- Debug information generation: [Debug Information Generation](#3.6)

## Backend Entry Point and Registration

The backend is registered as a rustc codegen backend through the `__rustc_codegen_backend` entry point, which returns a `NvvmCodegenBackend` instance implementing the `CodegenBackend` trait.

**Main Backend Structure**

```mermaid
graph TB
    EntryPoint["__rustc_codegen_backend()<br/>(lib.rs:84-97)"]
    Backend["NvvmCodegenBackend<br/>(lib.rs:99-100)"]
    CodegenBackend["trait CodegenBackend<br/>(rustc_codegen_ssa)"]
    WriteBackend["trait WriteBackendMethods<br/>(rustc_codegen_ssa)"]
    ExtraBackend["trait ExtraBackendMethods<br/>(rustc_codegen_ssa)"]
    
    EntryPoint -->|"returns Box&lt;dyn&gt;"| Backend
    Backend -.->|implements| CodegenBackend
    Backend -.->|implements| WriteBackend
    Backend -.->|implements| ExtraBackend
    
    CodegenBackend -->|"codegen_crate()"| CrateCodegen["rustc_codegen_ssa::base::codegen_crate"]
    CodegenBackend -->|"join_codegen()"| JoinCGU["NvvmCodegenBackend::join_codegen<br/>(lib.rs:186-199)"]
    
    Backend -->|"link()"| LinkModule["link::link<br/>(lib.rs:201-209)"]
```

Sources: [crates/rustc_codegen_nvvm/src/lib.rs:84-97](), [crates/rustc_codegen_nvvm/src/lib.rs:99-108](), [crates/rustc_codegen_nvvm/src/lib.rs:179-184](), [crates/rustc_codegen_nvvm/src/lib.rs:186-199](), [crates/rustc_codegen_nvvm/src/lib.rs:201-210]()

## CodegenCx: The Central Context

`CodegenCx<'ll, 'tcx>` is the primary context structure that maintains all state during codegen for a single codegen unit. It holds references to LLVM contexts, type information, debug info, and various caches.

**CodegenCx Structure and Key Fields**

| Field Category | Key Fields | Purpose |
|---------------|------------|---------|
| **Core Context** | `tcx: TyCtxt<'tcx>` | Rust type context [crates/rustc_codegen_nvvm/src/context.rs:49]() |
| | `llmod: &'ll llvm::Module` | LLVM module being generated [crates/rustc_codegen_nvvm/src/context.rs:51]() |
| | `llcx: &'ll llvm::Context` | LLVM context [crates/rustc_codegen_nvvm/src/context.rs:52]() |
| | `codegen_unit: &'tcx CodegenUnit<'tcx>` | Current codegen unit [crates/rustc_codegen_nvvm/src/context.rs:53]() |
| **Caches** | `instances: RefCell<FxHashMap<Instance, &'ll Value>>` | MIR instance → LLVM function [crates/rustc_codegen_nvvm/src/context.rs:56]() |
| | `lltypes: RefCell<FxHashMap<(Ty, Option<VariantIdx>), &'ll Type>>` | Rust type → LLVM type [crates/rustc_codegen_nvvm/src/context.rs:81]() |
| | `const_cstr_cache: RefCell<FxHashMap<String, &'ll Value>>` | Cached constant strings [crates/rustc_codegen_nvvm/src/context.rs:60]() |
| | `intrinsics: RefCell<FxHashMap<String, (&'ll Type, &'ll Value)>>` | Declared intrinsics [crates/rustc_codegen_nvvm/src/context.rs:89]() |
| **Type System** | `scalar_lltypes`, `pointee_infos` | Type layout caches [crates/rustc_codegen_nvvm/src/context.rs:82-83]() |
| | `isize_ty: &'ll Type` | Cached isize type [crates/rustc_codegen_nvvm/src/context.rs:84]() |
| **GPU-Specific** | `nvptx_data_layout: TargetDataLayout` | NVPTX data layout [crates/rustc_codegen_nvvm/src/context.rs:95]() |
| | `remapped_integer_args` | i128 → vector type remapping [crates/rustc_codegen_nvvm/src/context.rs:64-65]() |
| | `codegen_args: CodegenArgs` | NVVM-specific arguments [crates/rustc_codegen_nvvm/src/context.rs:102]() |
| **Debug Info** | `dbg_cx: Option<CodegenUnitDebugContext>` | Debug metadata builder [crates/rustc_codegen_nvvm/src/context.rs:86]() |

Sources: [crates/rustc_codegen_nvvm/src/context.rs:48-108]()

**CodegenCx Component Relationships**

```mermaid
graph TB
    subgraph "CodegenCx Structure"
        CodegenCx["CodegenCx&lt;'ll, 'tcx&gt;<br/>(context.rs:48)"]
        
        CoreFields["Core Fields<br/>tcx, llmod, llcx<br/>(context.rs:49-53)"]
        
        Caches["Caches<br/>instances, lltypes,<br/>const_cstr_cache, intrinsics<br/>(context.rs:56-91)"]
        
        TypeSystem["Type System<br/>scalar_lltypes, pointee_infos<br/>isize_ty<br/>(context.rs:82-84)"]
        
        GpuSpecific["GPU-Specific<br/>nvptx_data_layout,<br/>remapped_integer_args,<br/>codegen_args<br/>(context.rs:64-65, 95-102)"]
        
        DebugInfo["Debug Info<br/>dbg_cx<br/>(context.rs:86)"]
    end
    
    CodegenCx -->|contains| CoreFields
    CodegenCx -->|contains| Caches
    CodegenCx -->|contains| TypeSystem
    CodegenCx -->|contains| GpuSpecific
    CodegenCx -->|contains| DebugInfo
    
    CodegenCx -.->|"implements"| BackendTypes["BackendTypes<br/>(context.rs:637-652)"]
    CodegenCx -.->|"implements"| LayoutOfHelpers["LayoutOfHelpers<br/>(context.rs:678-692)"]
    CodegenCx -.->|"implements"| MiscMethods["MiscCodegenMethods<br/>(context.rs:213-256)"]
```

Sources: [crates/rustc_codegen_nvvm/src/context.rs:48-108](), [crates/rustc_codegen_nvvm/src/context.rs:213-256](), [crates/rustc_codegen_nvvm/src/context.rs:637-652](), [crates/rustc_codegen_nvvm/src/context.rs:678-692]()

### CodegenCx Initialization

The `CodegenCx::new()` method initializes all context state, including:

1. Creating empty LLVM module and context references.
2. Building the `eh_personality` shim, which is a void function on GPU [crates/rustc_codegen_nvvm/src/context.rs:124-129]().
3. Initializing debug info context if requested by the session [crates/rustc_codegen_nvvm/src/context.rs:131-137]().
4. Parsing codegen arguments from session options [crates/rustc_codegen_nvvm/src/context.rs:175]().
5. Building the intrinsics map for libdevice functions [crates/rustc_codegen_nvvm/src/context.rs:156-160]().

```mermaid
graph LR
    New["CodegenCx::new()<br/>(context.rs:111)"]
    
    New -->|1| CreateLLVM["Set up llcx, llmod<br/>(context.rs:117-119)"]
    New -->|2| CreateEH["Create eh_personality<br/>(context.rs:124-129)"]
    New -->|3| InitDebug["Initialize dbg_cx<br/>(context.rs:131-137)"]
    New -->|4| ParseArgs["Parse CodegenArgs<br/>(context.rs:175)"]
    New -->|5| BuildIntrinsics["Build intrinsics_map<br/>(context.rs:156-160)"]
    
    CreateEH -.->|"empty function"| EHPersonality["__rust_eh_personality"]
    InitDebug -.->|if debuginfo enabled| DebugContext["CodegenUnitDebugContext"]
    ParseArgs -.->|from session| LLVMArgs["CodegenArgs::from_session"]
    BuildIntrinsics -.->|populates| IntrinsicsMap["~350 libdevice intrinsics"]
```

Sources: [crates/rustc_codegen_nvvm/src/context.rs:111-180]()

## Builder: LLVM IR Construction

The `Builder` structure is responsible for actually constructing LLVM IR instructions. It implements the `BuilderMethods` traits from `rustc_codegen_ssa`.

The Builder handles:
- **Basic operations**: Arithmetic, memory access, and control flow.
- **Intrinsic handling**: Mapping Rust intrinsics to NVVM or LLVM counterparts [crates/rustc_codegen_nvvm/src/intrinsic.rs:215-630]().
- **Inline Assembly**: Translating Rust `asm!` blocks into PTX assembly [crates/rustc_codegen_nvvm/src/asm.rs:24-222]().
- **i128 Emulation**: On LLVM 7, i128 operations are emulated using vector types and specific remapping logic [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]().

Sources: [crates/rustc_codegen_nvvm/src/intrinsic.rs:214-666](), [crates/rustc_codegen_nvvm/src/asm.rs:23-223]()

## Type System Integration

The backend implements several traits to integrate Rust's type system with LLVM types. The `LayoutLlvmExt` trait provides the core translation logic.

**Type Translation Flow**

```mermaid
graph TB
    RustTy["Rust Ty&lt;'tcx&gt;"]
    TyAndLayout["TyAndLayout&lt;'tcx&gt;"]
    LLVMType["LLVM &'ll Type"]
    
    RustTy -->|"layout_of()"| TyAndLayout
    TyAndLayout -->|"llvm_type(cx)"| LLVMType
    
    subgraph "LayoutLlvmExt trait (ty.rs:287)"
        LlvmType["llvm_type(cx)<br/>(ty.rs:331)"]
        ImmediateType["immediate_llvm_type(cx)<br/>(ty.rs:400)"]
        ScalarType["scalar_llvm_type_at(cx, scalar)<br/>(ty.rs:423)"]
    end
    
    TyAndLayout -.->|uses| LlvmType
    LlvmType -->|"checks cache"| TypeCache["lltypes cache<br/>(context.rs:81)"]
    LlvmType -->|"or creates"| UncachedType["uncached_llvm_type<br/>(ty.rs:504)"]
```

Sources: [crates/rustc_codegen_nvvm/src/ty.rs:287-502](), [crates/rustc_codegen_nvvm/src/ty.rs:504-636](), [crates/rustc_codegen_nvvm/src/context.rs:81]()

Key type mapping methods:
- **`llvm_type()`**: Main entry point, returns the LLVM type for memory representation [crates/rustc_codegen_nvvm/src/ty.rs:331-398]().
- **`immediate_llvm_type()`**: Returns type for immediate values (e.g., i1 for bool) [crates/rustc_codegen_nvvm/src/ty.rs:400-421]().
- **`scalar_llvm_type_at()`**: Converts scalar primitives to LLVM types [crates/rustc_codegen_nvvm/src/ty.rs:423-442]().

## Compilation Pipeline

The complete compilation flow involves multiple stages coordinated by the backend.

### Per-Item Codegen
For each monomorphized item, the backend:
1. **Pre-defines** the item with `predefine_fn()` or `predefine_static()` [crates/rustc_codegen_nvvm/src/mono_item.rs:56-131]().
2. **Marks Kernels**: If a function is marked as a kernel, it is added to the `nvvm.annotations` metadata [crates/rustc_codegen_nvvm/src/mono_item.rs:104-115]().
3. **Applies Attributes**: Translates Rust attributes to LLVM attributes [crates/rustc_codegen_nvvm/src/mono_item.rs:91]().

Sources: [crates/rustc_codegen_nvvm/src/mono_item.rs:25-131]()

### Allocator Shim
The backend generates an allocator shim to handle global allocation requests on the GPU, typically by generating calls to `__rust_alloc` and related symbols [crates/rustc_codegen_nvvm/src/allocator.rs:12-117]().

Sources: [crates/rustc_codegen_nvvm/src/allocator.rs:1-118]()

## Trait Implementation Architecture

The backend implements multiple trait hierarchies from `rustc_codegen_ssa`:

- **`BackendTypes`**: Defines associated types like `Value`, `Type`, and `BasicBlock` [crates/rustc_codegen_nvvm/src/context.rs:637-652]().
- **`BaseTypeCodegenMethods`**: Basic type creation (i8, i32, f64, etc.) [crates/rustc_codegen_nvvm/src/ty.rs:194-249]().
- **`ConstCodegenMethods`**: Constant value creation (null, undef, int, etc.) [crates/rustc_codegen_nvvm/src/const_ty.rs:17-288]().
- **`PreDefineCodegenMethods`**: Handles the initial declaration of functions and statics [crates/rustc_codegen_nvvm/src/mono_item.rs:25-131]().

Sources: [crates/rustc_codegen_nvvm/src/context.rs:637-652](), [crates/rustc_codegen_nvvm/src/ty.rs:194-249](), [crates/rustc_codegen_nvvm/src/const_ty.rs:17-288](), [crates/rustc_codegen_nvvm/src/mono_item.rs:25-131]()

---

# Page: LLVM IR Generation

# LLVM IR Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/PassWrapper.cpp](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/PassWrapper.cpp)
- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp)
- [crates/rustc_codegen_nvvm/src/builder.rs](crates/rustc_codegen_nvvm/src/builder.rs)
- [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs](crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs)
- [crates/rustc_codegen_nvvm/src/intrinsic.rs](crates/rustc_codegen_nvvm/src/intrinsic.rs)
- [crates/rustc_codegen_nvvm/src/llvm.rs](crates/rustc_codegen_nvvm/src/llvm.rs)

</details>



## Purpose and Scope

This page describes how the `Builder` struct in the NVVM codegen backend generates LLVM IR instructions. It covers the implementation of arithmetic operations, memory access, control flow, function calls, type conversions, and pointer manipulations. This page focuses on the mechanics of IR generation itself.

For information about the overall backend architecture and how the `Builder` fits into the compilation pipeline, see [Backend Architecture](#3.1). For details about how Rust types are mapped to LLVM types, see [Type System and Layouts](#3.3). For intrinsic handling and special operations, see [Intrinsics and Special Operations](#3.4). For 128-bit integer operation emulation, see [i128 Emulation](#3.5).

## Builder Structure

The `Builder` is the primary interface for generating LLVM IR instructions. It implements the `BuilderMethods` trait from `rustc_codegen_ssa`, providing a bridge between Rust's MIR (Mid-level Intermediate Representation) and LLVM IR.

### Builder Entity Relationship

```mermaid
graph TB
    subgraph "Rust Compiler Infrastructure"
        MIR["MIR<br/>(Mid-level IR)"]
        BuilderMethods["BuilderMethods Trait<br/>from rustc_codegen_ssa"]
    end
    
    subgraph "NVVM Backend"
        Builder["Builder<'a, 'll, 'tcx><br/>crates/rustc_codegen_nvvm/src/builder.rs"]
        CodegenCx["CodegenCx<br/>Context and state"]
    end
    
    subgraph "LLVM C API"
        LLVMBuilder["llvm::Builder<'ll><br/>LLVM builder handle"]
        LLVMAPI["LLVM C API Functions<br/>LLVMBuild*, LLVMGet*"]
    end
    
    MIR -->|"translated by"| BuilderMethods
    BuilderMethods -->|"implemented by"| Builder
    Builder -->|"holds reference to"| CodegenCx
    Builder -->|"wraps"| LLVMBuilder
    Builder -->|"calls"| LLVMAPI
    LLVMBuilder -->|"underlying handle"| LLVMAPI
```

**Key Components:**
- `Builder<'a, 'll, 'tcx>`: The main builder struct with lifetime parameters for the context, LLVM values, and Rust type context [crates/rustc_codegen_nvvm/src/builder.rs:44-47]().
- `llbuilder`: A mutable reference to the underlying `llvm::Builder` [crates/rustc_codegen_nvvm/src/builder.rs:45]().
- `cx`: A reference to the `CodegenCx` containing the compilation context [crates/rustc_codegen_nvvm/src/builder.rs:46]().

The `Builder` is constructed with a specific basic block and maintains a position within the LLVM IR generation process using `LLVMPositionBuilderAtEnd` [crates/rustc_codegen_nvvm/src/builder.rs:185-191]().

Sources: [crates/rustc_codegen_nvvm/src/builder.rs:42-47](), [crates/rustc_codegen_nvvm/src/builder.rs:182-191]()

## Arithmetic Operations

Arithmetic operations are generated through the `BuilderMethods` trait implementation. The builder provides separate methods for integer and floating-point arithmetic, with special handling for 128-bit integers on LLVM 7.

### Integer Arithmetic

Integer arithmetic operations use the `imath_builder_methods!` macro to generate methods that dispatch to either LLVM instructions or i128 emulation [crates/rustc_codegen_nvvm/src/builder.rs:134-148]().

```mermaid
graph TB
    Operation["Arithmetic Operation<br/>(add, sub, mul, etc.)"]
    Check{"is_i128()?"}
    Emulation["i128 Emulation<br/>emulate_i128_* or<br/>call_intrinsic"]
    LLVM["LLVM Instruction<br/>LLVMBuild*"]
    
    Operation --> Check
    Check -->|"Yes"| Emulation
    Check -->|"No"| LLVM
    
    LLVM --> AddInst["LLVMBuildAdd<br/>LLVMBuildSub<br/>LLVMBuildMul<br/>etc."]
```

**Integer Operations Table:**

| Operation | LLVM Instruction | i128 Handling |
|-----------|------------------|---------------|
| Addition | `LLVMBuildAdd` | `emulate_i128_add()` |
| Subtraction | `LLVMBuildSub` | `emulate_i128_sub()` |
| Multiplication | `LLVMBuildMul` | `__nvvm_multi3` intrinsic |
| Bitwise | `LLVMBuildAnd/Or/Xor` | `emulate_i128_and/or/xor()` |

Sources: [crates/rustc_codegen_nvvm/src/builder.rs:134-148](), [crates/rustc_codegen_nvvm/src/builder.rs:35-40]()

### Floating-Point Arithmetic

Floating-point operations map directly to LLVM instructions using the `fmath_builder_methods!` and `set_fmath_builder_methods!` macros [crates/rustc_codegen_nvvm/src/builder.rs:150-171]().

```mermaid
graph LR
    FAdd["fadd()"] --> LLVMBuildFAdd
    FastMath["fadd_fast"] --> LLVMRustSetFastMath
    AlgebraicMath["fadd_algebraic"] --> LLVMRustSetAlgebraicMath
```

Fast math and algebraic math variants set special flags on the generated instructions to enable additional optimizations via `LLVMRustSetFastMath` [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:91-97]() and `LLVMRustSetAlgebraicMath` [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:99-110]().

Sources: [crates/rustc_codegen_nvvm/src/builder.rs:150-171](), [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:91-110]()

### Checked Arithmetic

Checked arithmetic operations return both the result and an overflow flag. The backend uses specific intrinsics for different widths:
- **i8**: Custom `__nvvm_i8_addo` etc. [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:79-84]().
- **i16-i64**: Standard `llvm.{s,u}{add,sub,mul}.with.overflow` [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:50-73]().

Sources: [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:50-85]()

## Memory Operations

Memory operations handle reading from and writing to memory, as well as allocation and bulk operations.

### Load and Store

Loads and stores respect alignment and address space constraints. The `load` method uses `LLVMBuildLoad` [crates/rustc_codegen_nvvm/src/builder.rs:494-512](). Volatile loads are marked using `LLVMSetVolatile` [crates/rustc_codegen_nvvm/src/builder.rs:514-523]().

### Allocation

Stack allocation (`alloca`) is performed at the beginning of a function. The builder ensures the alloca is placed in the entry block [crates/rustc_codegen_nvvm/src/builder.rs:473-492]().

```mermaid
graph TB
    Alloca["alloca(size, align)"]
    EntryBlock["LLVMGetFirstBasicBlock"]
    BuildAlloca["LLVMBuildAlloca"]
    
    Alloca --> EntryBlock
    EntryBlock --> BuildAlloca
    BuildAlloca --> SetAlignment["LLVMSetAlignment"]
```

Sources: [crates/rustc_codegen_nvvm/src/builder.rs:473-523]()

### Bulk Memory Operations

Bulk operations utilize specialized wrappers in `RustWrapper.cpp`:
- `memcpy`: `LLVMRustBuildMemCpy` [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:112-128]().
- `memmove`: `LLVMRustBuildMemMove` [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:130-146]().
- `memset`: `LLVMRustBuildMemSet` [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:148-160]().

Sources: [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:112-160]()

## Control Flow

Control flow operations generate basic block terminators.

- `ret_void`: `LLVMBuildRetVoid` [crates/rustc_codegen_nvvm/src/builder.rs:218-223]().
- `ret`: `LLVMBuildRet` [crates/rustc_codegen_nvvm/src/builder.rs:225-285]().
- `br`: `LLVMBuildBr` [crates/rustc_codegen_nvvm/src/builder.rs:306-311]().
- `cond_br`: `LLVMBuildCondBr`.
- `switch`: `LLVMBuildSwitch` with cases added via `LLVMAddCase`.

GPU code does not support exceptions, so `invoke` is implemented as a regular call followed by an unconditional branch [crates/rustc_codegen_nvvm/src/builder.rs:287-304]().

Sources: [crates/rustc_codegen_nvvm/src/builder.rs:218-311]()

## Function Calls

Function calls are generated using `LLVMRustBuildCall`. The builder handles argument transformations, especially for i128 types which are transmuted to vectors in LLVM 7 [crates/rustc_codegen_nvvm/src/builder.rs:31-33]().

```mermaid
graph TB
    Call["call(llfn, args)"]
    Transmute["transmute_llval_if_needed"]
    BuildCall["LLVMRustBuildCall"]
    
    Call --> Transmute
    Transmute --> BuildCall
    BuildCall --> ApplyAttrs["apply_fn_attrs"]
```

Sources: [crates/rustc_codegen_nvvm/src/builder.rs:31-33](), [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:214-225]()

## Intrinsics Handling

The backend maps Rust intrinsics to NVVM/LLVM equivalents.

### 128-bit Intrinsics Emulation

Because LLVM 7.1 lacks certain 128-bit intrinsics (like `ctlz`, `cttz`, `ctpop`, `bswap`), the builder provides emulation via `handle_128_bit_intrinsic` [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]().

| Rust Intrinsic | Emulation Function |
|----------------|-------------------|
| `ctlz` / `cttz` | `emulate_i128_count_zeros` |
| `ctpop` | `emulate_i128_ctpop` |
| `bswap` | `emulate_i128_bswap` |
| `bitreverse` | `emulate_i128_bitreverse` |
| `rotate_left` | `emulate_i128_rotate` |

Sources: [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]()

### Saturating Arithmetic

LLVM 7 does not have saturating intrinsics. These are re-implemented in `saturating_intrinsic_impl` using `checked_binop` and conditional selection [crates/rustc_codegen_nvvm/src/intrinsic.rs:85-160]().

Sources: [crates/rustc_codegen_nvvm/src/intrinsic.rs:85-160]()

## Atomic Operations

Atomic operations are implemented using `LLVMBuildAtomicRMW` and `LLVMRustBuildAtomicCmpXchg`.

### Atomic Compare-Exchange

The `atomic_cmpxchg` method validates memory ordering before calling `LLVMRustBuildAtomicCmpXchg` [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:258-278]().

```mermaid
graph LR
    Cmpxchg["atomic_cmpxchg"]
    OrderCheck["Validate AtomicOrdering"]
    LLVMCmpXchg["LLVMRustBuildAtomicCmpXchg"]
    
    Cmpxchg --> OrderCheck
    OrderCheck --> LLVMCmpXchg
```

Sources: [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:48-69](), [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:258-278]()

## Summary of LLVM FFI usage

The builder relies on a set of FFI wrappers in `llvm.rs` and `RustWrapper.cpp` to interact with the LLVM 7 C++ API safely.

| FFI Function | Purpose |
|--------------|---------|
| `LLVMRustSetFastMath` | Enables fast-math flags on instructions [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:91]() |
| `LLVMRustBuildMemCpy` | Emits a memcpy intrinsic call [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:112]() |
| `LLVMRustGetNamedValue` | Retrieves a global value by name [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:209]() |
| `LLVMVerifyModule` | Validates the generated IR [crates/rustc_codegen_nvvm/src/llvm.rs:172]() |

Sources: [crates/rustc_codegen_nvvm/src/llvm.rs:1-200](), [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:1-300]()

---

# Page: Type System and Layouts

# Type System and Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_nvvm/src/abi.rs](crates/rustc_codegen_nvvm/src/abi.rs)
- [crates/rustc_codegen_nvvm/src/allocator.rs](crates/rustc_codegen_nvvm/src/allocator.rs)
- [crates/rustc_codegen_nvvm/src/const_ty.rs](crates/rustc_codegen_nvvm/src/const_ty.rs)
- [crates/rustc_codegen_nvvm/src/consts.rs](crates/rustc_codegen_nvvm/src/consts.rs)
- [crates/rustc_codegen_nvvm/src/context.rs](crates/rustc_codegen_nvvm/src/context.rs)
- [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs](crates/rustc_codegen_nvvm/src/debug_info/metadata.rs)
- [crates/rustc_codegen_nvvm/src/debug_info/mod.rs](crates/rustc_codegen_nvvm/src/debug_info/mod.rs)
- [crates/rustc_codegen_nvvm/src/lib.rs](crates/rustc_codegen_nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/lto.rs](crates/rustc_codegen_nvvm/src/lto.rs)
- [crates/rustc_codegen_nvvm/src/mono_item.rs](crates/rustc_codegen_nvvm/src/mono_item.rs)
- [crates/rustc_codegen_nvvm/src/ty.rs](crates/rustc_codegen_nvvm/src/ty.rs)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



## Purpose and Scope

This document describes how the NVVM compiler backend maps Rust types to LLVM types and manages type layouts for GPU code generation. The type system is responsible for translating Rust's rich type system (including structs, enums, tuples, references, and raw pointers) into LLVM IR types that can be compiled to PTX assembly for execution on NVIDIA GPUs.

The implementation relies heavily on the `LayoutLlvmExt` trait and a set of caching mechanisms within the `CodegenCx` to ensure consistent and efficient type translation across the codegen unit.

## Type System Architecture

The type system consists of three primary components: type conversion, layout computation, and type caching. It bridges the high-level Rust `Ty` representation with the low-level LLVM `Type` used by the backend.

```mermaid
graph TB
    subgraph "Rust Type Space"
        RustTy["rustc_middle::ty::Ty<'tcx>"]
        TyAndLayout["TyAndLayout<'tcx><br/>layout + type info"]
        RustAbi["rustc_abi traits<br/>HasDataLayout, Size, Align"]
    end
    
    subgraph "Type Conversion Layer"
        LayoutLlvmExt["LayoutLlvmExt trait<br/>ty.rs:287-502"]
        TypeCache["Type Caches<br/>context.rs:81-83"]
        UncachedLlvm["uncached_llvm_type()<br/>ty.rs:504-580"]
    end
    
    subgraph "LLVM Type Space"
        LlvmType["LLVM Type<br/>wrapper type"]
        BasicTypes["Basic Types<br/>i1, i8, i32, f32, etc"]
        StructTypes["Struct Types<br/>packed/unpacked"]
        PtrTypes["Pointer Types<br/>address space aware"]
        FuncTypes["Function Types"]
        ArrayTypes["Array Types"]
    end
    
    subgraph "Backend Methods"
        BaseTypeMethods["BaseTypeCodegenMethods<br/>ty.rs:194-249"]
        LayoutTypeMethods["LayoutTypeCodegenMethods<br/>ty.rs:251-284"]
    end
    
    RustTy -->|"layout_of()"| TyAndLayout
    TyAndLayout -->|"llvm_type()"| LayoutLlvmExt
    LayoutLlvmExt -->|"check"| TypeCache
    TypeCache -->|"miss"| UncachedLlvm
    UncachedLlvm -->|"generate"| LlvmType
    
    LayoutLlvmExt --> BaseTypeMethods
    BaseTypeMethods --> BasicTypes
    BaseTypeMethods --> PtrTypes
    BaseTypeMethods --> FuncTypes
    BaseTypeMethods --> ArrayTypes
    
    UncachedLlvm --> StructTypes
    
    LayoutTypeMethods -->|"uses"| LayoutLlvmExt
```

**Sources:** [crates/rustc_codegen_nvvm/src/ty.rs:1-666](), [crates/rustc_codegen_nvvm/src/context.rs:81-83]()

## The LayoutLlvmExt Trait

The `LayoutLlvmExt` trait is the core abstraction for converting Rust type layouts to LLVM types. It is implemented on `TyAndLayout<'tcx>` and provides methods to determine type representations and generate corresponding LLVM types based on the `BackendRepr`.

```mermaid
graph LR
    subgraph "LayoutLlvmExt Methods"
        IsImmediate["is_llvm_immediate()<br/>ty.rs:303-308"]
        IsScalarPair["is_llvm_scalar_pair()<br/>ty.rs:311-318"]
        LlvmType["llvm_type()<br/>ty.rs:331-398"]
        ImmediateLlvmType["immediate_llvm_type()<br/>ty.rs:400-421"]
        ScalarLlvmType["scalar_llvm_type_at()<br/>ty.rs:423-442"]
        ScalarPairElement["scalar_pair_element_llvm_type()<br/>ty.rs:444-488"]
        PointeeInfo["pointee_info_at()<br/>ty.rs:490-502"]
    end
    
    IsImmediate -->|"checks BackendRepr"| Decisions
    IsScalarPair -->|"checks BackendRepr"| Decisions
    
    LlvmType -->|"Scalar types"| ScalarLlvmType
    LlvmType -->|"Complex types"| UncachedLlvm["uncached_llvm_type()"]
    
    ImmediateLlvmType -->|"bools"| BoolConversion["i1 conversion"]
    ImmediateLlvmType -->|"pairs"| ScalarPairElement
    
    ScalarLlvmType -->|"Int"| IntTypes["type_from_integer()"]
    ScalarLlvmType -->|"Float"| FloatTypes["type_from_float()"]
    ScalarLlvmType -->|"Pointer"| PtrTypes["type_ptr_to_ext()"]
    
    Decisions{{"BackendRepr variant"}}
```

**Sources:** [crates/rustc_codegen_nvvm/src/ty.rs:287-502]()

### Key LayoutLlvmExt Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `is_llvm_immediate()` | Determines if type should be passed as immediate value | `bool` |
| `is_llvm_scalar_pair()` | Checks if type is represented as two scalar values | `bool` |
| `llvm_type()` | Generates main LLVM type for memory representation | `&'ll Type` |
| `immediate_llvm_type()` | Generates LLVM type for immediate values (e.g., i1 for bool) | `&'ll Type` |
| `scalar_llvm_type_at()` | Generates LLVM type for a scalar at specific layout | `&'ll Type` |
| `scalar_pair_element_llvm_type()` | Generates LLVM type for one element of a scalar pair | `&'ll Type` |
| `pointee_info_at()` | Retrieves pointer metadata at given offset | `Option<PointeeInfo>` |

**Sources:** [crates/rustc_codegen_nvvm/src/ty.rs:287-502]()

## Rust to LLVM Type Mapping

The type conversion process handles various Rust type categories differently based on their `BackendRepr` (Scalar, ScalarPair, SimdVector, or Memory).

```mermaid
graph TD
    RustType["Rust Type Ty&lt;'tcx&gt;"]
    
    RustType --> BackendRepr{{"BackendRepr"}}
    
    BackendRepr -->|"Scalar"| ScalarPath["Scalar Path<br/>ty.rs:335-356"]
    BackendRepr -->|"ScalarPair"| PairPath["ScalarPair Path<br/>ty.rs:516-524"]
    BackendRepr -->|"SimdVector"| SimdPath["SIMD Vector Path<br/>ty.rs:512-515"]
    BackendRepr -->|"Memory"| MemoryPath["Memory Path<br/>ty.rs:525-580"]
    
    ScalarPath --> ScalarCache["scalar_lltypes cache<br/>context.rs:82"]
    ScalarPath --> SpecialScalar["Special handling for:<br/>Ref, RawPtr, Box, FnPtr<br/>ty.rs:342-353"]
    
    PairPath --> PairStruct["Two-element struct<br/>unpacked"]
    
    SimdPath --> VectorType["LLVMVectorType<br/>element × count"]
    
    MemoryPath --> FieldsShape{{"FieldsShape"}}
    
    FieldsShape -->|"Primitive"| Padding["Padding filler<br/>ty.rs:556-566"]
    FieldsShape -->|"Union"| UnionLayout["Union layout<br/>ty.rs:556-566"]
    FieldsShape -->|"Array"| ArrayLayout["Array of elements<br/>ty.rs:567"]
    FieldsShape -->|"Arbitrary"| StructLayout["Struct layout<br/>ty.rs:568-578"]
    
    StructLayout --> StructLlfields["struct_llfields()<br/>ty.rs:582-636"]
    StructLlfields --> FieldPadding["Field padding<br/>computation"]
```

**Sources:** [crates/rustc_codegen_nvvm/src/ty.rs:302-636]()

### Scalar Type Mapping

Basic scalar types are mapped directly to LLVM types through the `BaseTypeCodegenMethods` trait implementation in `CodegenCx`.

| Rust Type | LLVM Type | Method |
|-----------|-----------|--------|
| `bool` | `i1` (immediate) or `i8` (memory) | `type_i1()` / `type_i8()` |
| `i8`, `u8` | `i8` | `type_i8()` |
| `i16`, `u16` | `i16` | `type_i16()` |
| `i32`, `u32` | `i32` | `type_i32()` |
| `i64`, `u64` | `i64` | `type_i64()` |
| `i128`, `u128` | `i128` | `type_i128()` |
| `isize`, `usize` | pointer-sized int | `type_isize()` |
| `f16` | `half` | `type_f16()` |
| `f32` | `float` | `type_f32()` |
| `f64` | `double` | `type_f64()` |

**Sources:** [crates/rustc_codegen_nvvm/src/ty.rs:194-249]()

### Struct Layout Generation

Struct layouts are computed by `struct_llfields()` which iterates through fields, handles alignment constraints, and inserts padding where necessary to match Rust's layout.

```mermaid
graph TD
    StructLayout["Struct Layout Request"]
    
    StructLayout --> IndexByOffset["fields.index_by_increasing_offset()<br/>ty.rs:592"]
    
    IndexByOffset --> FieldLoop["For each field"]
    
    FieldLoop --> ComputeAlign["Compute effective_field_align<br/>ty.rs:595-600"]
    ComputeAlign --> CheckPadding["Check if padding needed<br/>ty.rs:602-608"]
    
    CheckPadding -->|"yes"| AddPadding["Add padding via<br/>type_padding_filler()<br/>ty.rs:177-183"]
    CheckPadding -->|"no"| AddField["Add field type<br/>ty.rs:609-613"]
    
    AddPadding --> AddField
    AddField --> NextField["Next field"]
    
    NextField --> FieldLoop
    NextField --> FinalPadding["Add final padding<br/>if needed<br/>ty.rs:618-633"]
    
    FinalPadding --> Result["Vec of field types<br/>+ packed flag"]
    
    ComputeAlign -.->|"packed |="| PackedFlag["packed flag<br/>ty.rs:600"]
```

**Sources:** [crates/rustc_codegen_nvvm/src/ty.rs:582-636](), [crates/rustc_codegen_nvvm/src/ty.rs:177-183]()

## Type Caching Mechanisms

The `CodegenCx` maintains multiple caches to avoid redundant LLVM type generation and ensure type pointer equality where required.

```mermaid
graph TB
    subgraph "Type Cache Structure"
        LLTypes["lltypes<br/>RefCell&lt;FxHashMap&gt;<br/>(Ty, Option&lt;VariantIdx&gt;) → Type<br/>context.rs:81"]
        ScalarTypes["scalar_lltypes<br/>RefCell&lt;FxHashMap&gt;<br/>Ty → Type<br/>context.rs:82"]
        PointeeInfos["pointee_infos<br/>RefCell&lt;FxHashMap&gt;<br/>(Ty, Size) → Option&lt;PointeeInfo&gt;<br/>context.rs:83"]
    end
    
    subgraph "Cache Usage Pattern"
        Request["Type Lookup Request"]
        Request --> CheckCache["Check appropriate cache"]
        CheckCache -->|"hit"| Return["Return cached Type"]
        CheckCache -->|"miss"| Generate["Generate new Type"]
        Generate --> Insert["Insert into cache"]
        Insert --> Return
    end
    
    LLTypes -.->|"for complex types"| CheckCache
    ScalarTypes -.->|"for scalar types"| CheckCache
    PointeeInfos -.->|"for pointer info"| CheckCache
```

The caching strategy is implemented in `llvm_type()`:
1. **Scalar types** use the `scalar_lltypes` cache [crates/rustc_codegen_nvvm/src/ty.rs:338-340]().
2. **Complex types** check `lltypes` with or without a variant index [crates/rustc_codegen_nvvm/src/ty.rs:359-365]().
3. **Region normalization** is performed before lookup to ensure stability [crates/rustc_codegen_nvvm/src/ty.rs:375-386]().

**Sources:** [crates/rustc_codegen_nvvm/src/context.rs:81-83](), [crates/rustc_codegen_nvvm/src/ty.rs:331-398]()

## Wide Pointer Representation

Wide pointers (fat pointers) for slices and trait objects are represented as two-element structs containing the address and extra metadata (length or vtable).

```mermaid
graph TB
    subgraph "Wide Pointer Types"
        SliceRef["&[T] or &str"]
        TraitRef["&dyn Trait"]
    end
    
    subgraph "LLVM Representation"
        WideStruct["struct { ptr, metadata }"]
        
        DataPtr["Field 0: data_ptr<br/>or pointer<br/>WIDE_PTR_ADDR = 0<br/>abi.rs:14"]
        Extra["Field 1: length<br/>or vtable<br/>WIDE_PTR_EXTRA = 1<br/>abi.rs:14"]
    end
    
    SliceRef --> WideStruct
    TraitRef --> WideStruct
    
    WideStruct --> DataPtr
    WideStruct --> Extra
    
    DataPtr --> PtrType["Thin pointer type<br/>to element/trait object"]
    Extra --> ExtraType["usize (slice)<br/>or ptr (vtable)"]
```

Wide pointer handling is critical for debug info and ABI readjustment. For example, `readjust_fn_abi` converts slice references to `PassMode::Pair` [crates/rustc_codegen_nvvm/src/abi.rs:46-54]().

**Sources:** [crates/rustc_codegen_nvvm/src/abi.rs:14](), [crates/rustc_codegen_nvvm/src/abi.rs:46-54](), [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:146-272]()

## Address Space Handling in Types

NVVM supports multiple address spaces (global, shared, constant, etc.). The backend must correctly encode these in LLVM pointer types.

```mermaid
graph LR
    subgraph "Address Space Enum"
        AS0["AddressSpace::ZERO<br/>Generic (0)"]
        AS1["AddressSpace(1)<br/>Global memory"]
        AS3["AddressSpace(3)<br/>Shared memory"]
        AS4["AddressSpace(4)<br/>Constant memory"]
    end
    
    subgraph "Pointer Type Creation"
        PtrTo["type_ptr_to()<br/>ty.rs:128-145"]
        PtrToExt["type_ptr_to_ext()<br/>ty.rs:147-158"]
        
        LLVMPtrType["LLVMPointerType(ty, addrspace)"]
    end
    
    subgraph "Static Address Space Computation"
        StaticAddrspace["static_addrspace()<br/>context.rs:260-298"]
        CheckMutable["Check is_mutable"]
        CheckFreeze["Check type_is_freeze"]
        CheckAttr["Check nvvm_attrs.addrspace"]
        CheckSize["Check size vs<br/>CONSTANT_MEMORY_SIZE_LIMIT<br/>64 KB constant"]
    end
    
    AS0 --> PtrTo
    AS1 --> PtrToExt
    AS3 --> PtrToExt
    AS4 --> PtrToExt
    
    PtrTo --> LLVMPtrType
    PtrToExt --> LLVMPtrType
    
    StaticAddrspace --> CheckAttr
    CheckAttr -->|"specified"| UseAttr["Use attribute value"]
    CheckAttr -->|"not specified"| CheckMutable
    CheckMutable -->|"immutable"| CheckFreeze
    CheckFreeze -->|"freeze"| CheckSize
    CheckSize -->|"fits"| UseConstant["Use constant (4)"]
    CheckSize -->|"too large"| UseGlobal["Use global (1)"]
    CheckMutable -->|"mutable"| UseGeneric["Use generic (0)"]
```

The address space for static variables is determined in `static_addrspace()` based on mutability, "freeze" status, and the 64KB constant memory limit [crates/rustc_codegen_nvvm/src/context.rs:260-298]().

**Sources:** [crates/rustc_codegen_nvvm/src/context.rs:260-298](), [crates/rustc_codegen_nvvm/src/ty.rs:128-158]()

## Debug Information Type Nodes

Debug information generation creates separate DWARF type metadata nodes using the `TypeMap` in `CodegenUnitDebugContext`.

```mermaid
graph TB
    subgraph "Debug Type Generation"
        TypeDiNode["type_di_node()<br/>metadata.rs:429-507"]
        UniqueTypeId["UniqueTypeId::for_ty()<br/>type_map.rs"]
        CheckCache["Check type_map cache"]
    end
    
    subgraph "Type-Specific Builders"
        BasicType["build_basic_type_di_node()<br/>metadata.rs:698-728"]
        ArrayType["build_fixed_size_array_di_node()<br/>metadata.rs:94-136"]
        PointerType["build_pointer_or_reference_di_node()<br/>metadata.rs:146-272"]
        StructType["build_struct_type_di_node()<br/>metadata.rs:922-990"]
    end
    
    TypeDiNode --> UniqueTypeId
    UniqueTypeId --> CheckCache
    CheckCache -->|"miss"| MatchKind["Match type kind"]
    
    MatchKind -->|"Never, Bool, Int, etc"| BasicType
    MatchKind -->|"Array"| ArrayType
    MatchKind -->|"Ref, RawPtr, Box"| PointerType
    MatchKind -->|"Adt (struct)"| StructType
    
    BasicType --> DIType["DIType metadata node"]
    ArrayType --> DIType
    PointerType --> DIType
    StructType --> DIType
```

Debug types are built recursively. For example, `build_fixed_size_array_di_node` creates subranges and array metadata [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:94-136]().

**Sources:** [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:429-507](), [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:94-136](), [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:51-61]()

## Type System Integration

The type system is a foundational layer used by constant generation and ABI handling.

| Subsystem | Integration Point | Purpose |
|-----------|------------------|---------|
| **Constant Generation** | `scalar_to_backend()` | Converts `Scalar` to typed LLVM values [crates/rustc_codegen_nvvm/src/const_ty.rs:128-149]() |
| **ABI Handling** | `readjust_fn_abi()` | Modifies `PassMode` based on layout (e.g., passing ADTs directly) [crates/rustc_codegen_nvvm/src/abi.rs:27-99]() |
| **Static Predefinition** | `predefine_static()` | Computes LLVM type and address space for globals [crates/rustc_codegen_nvvm/src/mono_item.rs:26-54]() |
| **Allocation** | `const_alloc_to_llvm()` | Maps Rust allocations to LLVM constant structs [crates/rustc_codegen_nvvm/src/consts.rs:45-147]() |

**Sources:** [crates/rustc_codegen_nvvm/src/const_ty.rs:128-149](), [crates/rustc_codegen_nvvm/src/abi.rs:27-99](), [crates/rustc_codegen_nvvm/src/mono_item.rs:26-54](), [crates/rustc_codegen_nvvm/src/consts.rs:45-147]()

---

# Page: Intrinsics and Special Operations

# Intrinsics and Special Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_nvvm/libintrinsics.bc](crates/rustc_codegen_nvvm/libintrinsics.bc)
- [crates/rustc_codegen_nvvm/libintrinsics.ll](crates/rustc_codegen_nvvm/libintrinsics.ll)
- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp)
- [crates/rustc_codegen_nvvm/src/builder.rs](crates/rustc_codegen_nvvm/src/builder.rs)
- [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs](crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs)
- [crates/rustc_codegen_nvvm/src/intrinsic.rs](crates/rustc_codegen_nvvm/src/intrinsic.rs)
- [crates/rustc_codegen_nvvm/src/llvm.rs](crates/rustc_codegen_nvvm/src/llvm.rs)
- [crates/rustc_codegen_nvvm/src/override_fns.rs](crates/rustc_codegen_nvvm/src/override_fns.rs)
- [crates/rustc_codegen_nvvm/src/target.rs](crates/rustc_codegen_nvvm/src/target.rs)

</details>



This document describes how Rust compiler intrinsics are translated to LLVM IR and NVVM-compatible intrinsics in the `rustc_codegen_nvvm` backend. It covers the intrinsic mapping architecture, math function translation, 128-bit integer emulation, saturating operations, and special intrinsic handling.

For information about general LLVM IR generation, see [LLVM IR Generation](#3.2). For detailed coverage of 128-bit integer emulation beyond intrinsics, see [i128 Emulation](#3.5).

## Overview of Intrinsic Translation

The NVVM backend implements the `IntrinsicCallBuilderMethods` trait to handle Rust compiler intrinsics. Since NVVM uses LLVM 7 and has restrictions on which LLVM intrinsics are supported, the backend must:

1. Map Rust intrinsics to LLVM intrinsics where possible.
2. Redirect math intrinsics to NVIDIA's libdevice functions (prefixed with `__nv_`).
3. Emulate unsupported operations (e.g., i128 intrinsics, saturating ops) via custom logic or helper functions.
4. Handle special intrinsics with custom implementations (e.g., `black_box`).

The main intrinsic handling logic is in `codegen_intrinsic_call` method which dispatches based on intrinsic name and implements custom behavior for operations unsupported by NVVM.

```mermaid
graph TB
    RustCode["Rust Code<br/>num.sqrt()"]
    RustcMIR["rustc MIR<br/>Intrinsic Call"]
    CodegenIntrinsic["codegen_intrinsic_call()<br/>crates/rustc_codegen_nvvm/src/intrinsic.rs"]
    
    GetSimple["get_simple_intrinsic()<br/>Check mapping table"]
    LLVMIntrinsic["LLVM Intrinsic<br/>llvm.ctpop.i64"]
    LibdeviceFunc["libdevice Function<br/>__nv_sqrt"]
    EmulatedOp["Emulated Operation<br/>i128 handling"]
    CustomImpl["Custom Implementation<br/>black_box, etc"]
    
    LLVMGen["LLVM IR Generation<br/>Builder methods"]
    
    RustCode --> RustcMIR
    RustcMIR --> CodegenIntrinsic
    
    CodegenIntrinsic --> GetSimple
    CodegenIntrinsic --> LLVMIntrinsic
    CodegenIntrinsic --> LibdeviceFunc
    CodegenIntrinsic --> EmulatedOp
    CodegenIntrinsic --> CustomImpl
    
    GetSimple --> LibdeviceFunc
    LLVMIntrinsic --> LLVMGen
    LibdeviceFunc --> LLVMGen
    EmulatedOp --> LLVMGen
    CustomImpl --> LLVMGen
```

**Diagram: Intrinsic Translation Pipeline**

Sources: [crates/rustc_codegen_nvvm/src/intrinsic.rs:1-1126](), [crates/rustc_codegen_nvvm/src/builder.rs:44-100]()

## Intrinsics Map Architecture

The backend maintains a pre-built intrinsics map that associates intrinsic names with their LLVM function signatures. This map is constructed during `CodegenCx` initialization via `build_intrinsics_map` and contains approximately 350 intrinsics from LLVM and libdevice.

```mermaid
graph TB
    CodegenCxNew["CodegenCx::new()"]
    BuildMap["build_intrinsics_map()<br/>crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs"]
    IntrinsicsMap["intrinsics_map<br/>RefCell&lt;FxHashMap&lt;&str, Vec&lt;Type&gt;, Type&gt;&gt;"]
    Intrinsics["intrinsics<br/>RefCell&lt;FxHashMap&lt;String, Type, Value&gt;&gt;"]
    
    GetIntrinsic["get_intrinsic(key)"]
    DeclareIntrinsic["declare_intrinsic(key)"]
    InsertIntrinsic["insert_intrinsic(name, args, ret)"]
    
    CodegenCxNew --> BuildMap
    BuildMap --> IntrinsicsMap
    
    GetIntrinsic --> |"checks first"| Intrinsics
    GetIntrinsic --> |"if not found"| DeclareIntrinsic
    DeclareIntrinsic --> |"looks up"| IntrinsicsMap
    DeclareIntrinsic --> InsertIntrinsic
    InsertIntrinsic --> |"declares & caches"| Intrinsics
```

**Diagram: Intrinsics Map Lazy Declaration System**

The intrinsics map uses a two-tier caching system:
- `intrinsics_map`: Contains function signatures for all available intrinsics [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:15-16]().
- `intrinsics`: Contains actually declared LLVM function values in the current module.

This lazy declaration pattern avoids creating unused intrinsics while allowing fast lookup when needed via `declare_intrinsic` [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:8-12]().

Sources: [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:1-152](), [crates/rustc_codegen_nvvm/src/context.rs:393-421]()

## LLVM to NVVM Intrinsic Mapping

### Supported LLVM Intrinsics

The backend declares LLVM intrinsics that NVVM directly supports or those required for basic operations:

| Category | Intrinsics | Example |
|----------|-----------|---------|
| Bit Counting | `llvm.ctpop`, `llvm.ctlz`, `llvm.cttz` | `llvm.ctpop.i64` |
| Bit Manipulation | `llvm.bswap`, `llvm.bitreverse` | `llvm.bswap.i32` |
| Funnel Shifts | `llvm.fshl`, `llvm.fshr` | `llvm.fshl.i64` |
| Overflow Checks | `llvm.sadd.with.overflow`, `llvm.umul.with.overflow` | `llvm.sadd.with.overflow.i32` |
| Saturating Ops | `llvm.sadd.sat`, `llvm.usub.sat` | `llvm.uadd.sat.i64` |
| Memory Intrinsics | `llvm.lifetime.start`, `llvm.prefetch` | `llvm.lifetime.start.p0i8` |
| Control Flow | `llvm.expect`, `llvm.assume`, `llvm.trap` | `llvm.expect.i1` |

These are declared in `build_intrinsics_map` with appropriate signatures [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:116-138]().

Sources: [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:46-152]()

## Math Functions and libdevice

NVVM does not support LLVM's standard math intrinsics (e.g., `llvm.sqrt`). Instead, it requires explicit use of NVIDIA's libdevice library functions. The backend automatically maps Rust math intrinsics to libdevice equivalents.

```mermaid
graph LR
    subgraph "Rust Math Intrinsics"
        sqrtf32["sqrtf32"]
        sinf64["sinf64"]
        powf32["powf32"]
        logf64["logf64"]
    end
    
    subgraph "get_simple_intrinsic() Mapping<br/>crates/rustc_codegen_nvvm/src/intrinsic.rs"
        MapTable["Symbol → libdevice name"]
    end
    
    subgraph "libdevice Functions"
        nv_sqrtf["__nv_sqrtf"]
        nv_sin["__nv_sin"]
        nv_powf["__nv_powf"]
        nv_log["__nv_log"]
    end
    
    sqrtf32 --> MapTable
    sinf64 --> MapTable
    powf32 --> MapTable
    logf64 --> MapTable
    
    MapTable --> nv_sqrtf
    MapTable --> nv_sin
    MapTable --> nv_powf
    MapTable --> nv_log
```

**Diagram: Math Intrinsic to libdevice Mapping**

### libdevice Mapping Table

The `get_simple_intrinsic` function provides a comprehensive mapping [crates/rustc_codegen_nvvm/src/intrinsic.rs:162-212]():

| Rust Intrinsic | libdevice Function |
|----------------|-------------------|
| `sqrtf32` | `__nv_sqrtf` |
| `sqrtf64` | `__nv_sqrt` |
| `powif32` | `__nv_powif` |
| `sinf32` | `__nv_sinf` |
| `expf32` | `__nv_expf` |
| `logf32` | `__nv_logf` |
| `fmaf32` | `__nv_fmaf` |

If `override_libm` is enabled, standard library math functions from the `libm` crate are also redirected to these intrinsics in `override_libm_function` [crates/rustc_codegen_nvvm/src/override_fns.rs:79-99]().

Sources: [crates/rustc_codegen_nvvm/src/intrinsic.rs:162-212](), [crates/rustc_codegen_nvvm/src/override_fns.rs:1-100]()

## 128-bit Integer Intrinsics

LLVM 7 (the base for libnvvm) lacks native support for many i128 operations. The backend provides emulation functions in the `Builder`.

### Emulated Bit Operations

For bit manipulation intrinsics on i128, the backend implements emulation logic:

| Intrinsic | Emulation Function |
|-----------|-------------------|
| `ctlz` / `cttz` | `emulate_i128_count_zeros` [crates/rustc_codegen_nvvm/src/intrinsic.rs:39]() |
| `ctpop` | `emulate_i128_ctpop` [crates/rustc_codegen_nvvm/src/intrinsic.rs:54]() |
| `bswap` | `emulate_i128_bswap` [crates/rustc_codegen_nvvm/src/intrinsic.rs:60]() |
| `bitreverse` | `emulate_i128_bitreverse` [crates/rustc_codegen_nvvm/src/intrinsic.rs:65]() |
| `rotate_left` / `rotate_right` | `emulate_i128_rotate` [crates/rustc_codegen_nvvm/src/intrinsic.rs:73]() |

These are dispatched through `handle_128_bit_intrinsic` [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]().

Sources: [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]()

## Saturating and Overflow Operations

### Overflow Detection

The `checked_binop` method in `Builder` generates overflow-checking arithmetic [crates/rustc_codegen_nvvm/src/builder.rs:117](). NVVM lacks overflow intrinsics for i8, so the project provides `libintrinsics.ll` which defines wrappers like `__nvvm_i8_addo` [crates/rustc_codegen_nvvm/libintrinsics.ll:71-82](). These wrappers sign-extend operands to i16, use the i16 LLVM intrinsic, and truncate back.

### Saturating Arithmetic

Since LLVM 7 does not have saturating arithmetic intrinsics, the backend implements them manually in `saturating_intrinsic_impl` [crates/rustc_codegen_nvvm/src/intrinsic.rs:85-160]():

1. Performs `checked_binop` to get the result and an overflow flag [crates/rustc_codegen_nvvm/src/intrinsic.rs:117-126]().
2. For unsigned: Clamps to `!0` (all ones) on add overflow, or `0` on sub overflow [crates/rustc_codegen_nvvm/src/intrinsic.rs:131-135]().
3. For signed: Computes `INT_MIN` and `INT_MAX` and selects based on the sign of the first operand [crates/rustc_codegen_nvvm/src/intrinsic.rs:137-156]().

Sources: [crates/rustc_codegen_nvvm/src/intrinsic.rs:85-160](), [crates/rustc_codegen_nvvm/libintrinsics.ll:71-153]()

## Special Operations

### Black Box

The `black_box` intrinsic prevents LLVM optimizations from removing code by using a "dummy" inline assembly block. It is implemented in `codegen_intrinsic_call` by creating a volatile store to a temporary place and then using `asm!` to create a dependency [crates/rustc_codegen_nvvm/src/intrinsic.rs:565-597]().

### Warp-Level Intrinsics

NVIDIA specific warp operations (shuffles, barriers) are mapped to `llvm.nvvm` intrinsics. Some require custom wrappers in `libintrinsics.ll` to handle type conversions that `libnvvm` expects, such as converting `i1` (boolean) flags to `i8` for PTX compatibility [crates/rustc_codegen_nvvm/libintrinsics.ll:158-167]().

### Fast Math and Algebraic Math

The backend provides specific C++ wrappers in `RustWrapper.cpp` to set LLVM fast-math flags:
- `LLVMRustSetFastMath`: Sets the `fast` flag on instructions [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:91-97]().
- `LLVMRustSetAlgebraicMath`: Enables reassoc, reciprocal, and no-signed-zeros [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:99-110]().

Sources: [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:91-110](), [crates/rustc_codegen_nvvm/src/intrinsic.rs:565-597]()

## Atomic Operations

Atomic operations are handled through `LLVMBuildAtomicRMW` and `LLVMBuildAtomicCmpXchg`. 

```mermaid
graph TB
    AtomicRMW["atomic_rmw(op, ptr, val, order)"]
    BinOpMapping["AtomicRmwBinOp → LLVMAtomicRmwBinOp"]
    LLVMCAPI["LLVMBuildAtomicRMW<br/>crates/rustc_codegen_nvvm/src/builder.rs"]
    
    AtomicRMW --> BinOpMapping
    BinOpMapping --> LLVMCAPI
```

**Diagram: Atomic RMW Data Flow**

The `Builder` implementation of `atomic_rmw` translates Rust's `AtomicRmwBinOp` and `AtomicOrdering` into LLVM-compatible enums [crates/rustc_codegen_nvvm/src/builder.rs:1027-1084](). Note that atomic operations on the GPU are sensitive to the address space of the pointer (e.g., Global vs Shared memory).

Sources: [crates/rustc_codegen_nvvm/src/builder.rs:1027-1084](), [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:48-69]()

---

# Page: i128 Emulation

# i128 Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp)
- [crates/rustc_codegen_nvvm/src/builder.rs](crates/rustc_codegen_nvvm/src/builder.rs)
- [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs](crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs)
- [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs](crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs)
- [crates/rustc_codegen_nvvm/src/int_replace.rs](crates/rustc_codegen_nvvm/src/int_replace.rs)
- [crates/rustc_codegen_nvvm/src/intrinsic.rs](crates/rustc_codegen_nvvm/src/intrinsic.rs)
- [crates/rustc_codegen_nvvm/src/llvm.rs](crates/rustc_codegen_nvvm/src/llvm.rs)

</details>



## Purpose and Scope

This page documents how 128-bit integer operations (`i128`/`u128`) are emulated in the NVVM compiler backend. LLVM 7's NVPTX target does not natively support 128-bit integer operations, requiring the backend to transform `i128` types into vectors and emulate operations through intrinsics and custom implementations.

For information about other intrinsic handling, see [Intrinsics and Special Operations](). For general LLVM IR generation, see [LLVM IR Generation]().

## Background: Why i128 Emulation is Required

LLVM 7, which forms the basis of NVIDIA's `libnvvm` compiler, lacks native support for 128-bit integer operations on the NVPTX target. When Rust code uses `i128` or `u128` types, the compiler backend must:

1.  **Transform the type representation**: Convert `i128` from a scalar type to a `<2 x i64>` vector type [crates/rustc_codegen_nvvm/src/int_replace.rs:40-57]().
2.  **Emulate operations**: Implement arithmetic, logical, and bitwise operations using either vector operations or calls to compiler-builtins intrinsics [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:137-175]().
3.  **Handle function signatures**: Remap function signatures that use `i128` to use the transformed vector types [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:133-141]().

This emulation is transparent to Rust code but requires careful handling throughout the compilation pipeline to maintain correct semantics.

Sources: [crates/rustc_codegen_nvvm/src/int_replace.rs:40-57](), [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:8-19](), [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:133-141]()

## Type Representation Strategy

```mermaid
graph TB
    RustI128["Rust i128/u128 Type"]
    RealI128["real_t_i128<br/>LLVM i128 Type"]
    VectorI128["t_i128<br/>LLVM &lt;2 x i64&gt; Vector"]
    
    RustI128 -->|"Frontend"| RealI128
    RealI128 -->|"get_transformed_type"| VectorI128
    
    RealI128Struct["real_t_i128_i1<br/>{i128, i1} struct"]
    VectorI128Struct["t_i128_i1<br/>{&lt;2 x i64&gt;, i1} struct"]
    
    RealI128Struct -->|"Transform for<br/>overflow checking"| VectorI128Struct
    
    note1["Used in SSA passes<br/>and type checking"]
    note2["Used in LLVM IR generation<br/>and PTX output"]
    
    RealI128 -.-> note1
    VectorI128 -.-> note2
```

**Diagram: i128 Type Transformation Strategy**

The emulation strategy uses two parallel type representations:

| Type | Purpose | LLVM Representation | Usage |
|------|---------|-------------------|--------|
| `real_t_i128` | Compiler internal | `i128` scalar | Type checking, SSA passes [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:36]() |
| `t_i128` | Code generation | `<2 x i64>` vector | LLVM IR, PTX output [crates/rustc_codegen_nvvm/src/int_replace.rs:56]() |
| `real_t_i128_i1` | Overflow results | `{i128, i1}` struct | Checked arithmetic returns |
| `t_i128_i1` | Overflow results (transformed) | `{<2 x i64>, i1}` struct | LLVM IR overflow ops |

The transformation is managed by the `int_replace.rs` module, which provides:
*   `get_transformed_type()`: Converts types containing `i128` to their vector equivalents [crates/rustc_codegen_nvvm/src/int_replace.rs:40-74]().
*   `transmute_llval()`: Converts LLVM values between representations using `LLVMBuildBitCast` or struct extraction/insertion [crates/rustc_codegen_nvvm/src/int_replace.rs:88-112]().

Sources: [crates/rustc_codegen_nvvm/src/int_replace.rs:40-112](), [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:27-44]()

## Operation Dispatching Mechanism

```mermaid
graph TB
    subgraph "Builder Methods"
        Add["add(a, b)"]
        Mul["mul(a, b)"]
        Shl["shl(a, b)"]
        And["and(a, b)"]
    end
    
    subgraph "Dispatch Logic"
        IsI128Check["is_i128(a) || is_i128(b)"]
        VectorPath["Vector Emulation Path"]
        LLVMPath["Standard LLVM Path"]
    end
    
    subgraph "Emulation Implementations"
        EmuAdd["emulate_i128_add()"]
        CallIntrinsic["call_intrinsic(__nvvm_multi3)"]
        EmuAnd["emulate_i128_and()"]
    end
    
    subgraph "LLVM IR Generation"
        VecOps["Vector Operations<br/>(LLVMBuildExtractElement)"]
        IntrinsicCall["Call to __nvvm_* function"]
        StandardOp["LLVMBuildAdd, etc."]
    end
    
    Add --> IsI128Check
    Mul --> IsI128Check
    Shl --> IsI128Check
    And --> IsI128Check
    
    IsI128Check -->|"true"| VectorPath
    IsI128Check -->|"false"| LLVMPath
    
    VectorPath --> EmuAdd
    VectorPath --> CallIntrinsic
    VectorPath --> EmuAnd
    
    LLVMPath --> StandardOp
    
    EmuAdd --> VecOps
    CallIntrinsic --> IntrinsicCall
    EmuAnd --> VecOps
```

**Diagram: Operation Dispatching Flow**

The `imath_builder_methods!` macro in `builder.rs` generates dispatch logic for each arithmetic operation. The macro expands to check if any operand is 128 bits wide using `is_i128()` [crates/rustc_codegen_nvvm/src/builder.rs:134-148]().

### Operation Categories

**Simple Operations (Vector-Based)**:
*   Addition/Subtraction: `emulate_i128_add()`, `emulate_i128_sub()` [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:137-146]().
*   Bitwise: `emulate_i128_and()`, `emulate_i128_or()`, `emulate_i128_xor()` [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:149-175]().

**Complex Operations (Intrinsic-Based)**:
*   Multiplication: `__nvvm_multi3` [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:118]()
*   Division/Remainder: `__nvvm_divti3`, `__nvvm_udivti3`, `__nvvm_modti3`, `__nvvm_umodti3` [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:119-122]()
*   Shifts: `__nvvm_ashlti3`, `__nvvm_ashrti3`, `__nvvm_lshrti3` [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:123-125]()

Sources: [crates/rustc_codegen_nvvm/src/builder.rs:134-148](), [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:137-175](), [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:118-125]()

## Simple Operation Emulation

Simple bitwise and arithmetic operations are emulated using LLVM vector operations. The implementation splits the 128-bit value into two 64-bit components using `split_i128`, performs operations, and reassembles the result using `combine_i128` [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:22-33](), [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:78-88]().

### Example: Bitwise AND
For bitwise `and`, the implementation:
1.  Calls `split_i128` to get `lo` and `hi` `i64` values via `LLVMBuildExtractElement` [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:22-33]().
2.  Performs `LLVMBuildAnd` on both `lo` and `hi` pairs [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:153-154]().
3.  Calls `combine_i128` to reassemble the vector and bitcast it back to `i128` [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:156]().

Sources: [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:22-33](), [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:149-157]()

## Complex Intrinsic Emulation (LLVM 7.1 Limitations)

Because LLVM 7.1 lacks certain `i128` intrinsics, the backend provides manual emulation for several common integer operations in `intrinsic.rs`.

| Operation | Emulation Function | File Reference |
|-----------|--------------------|----------------|
| `ctlz` / `cttz` | `emulate_i128_count_zeros` | [crates/rustc_codegen_nvvm/src/intrinsic.rs:31-50]() |
| `ctpop` | `emulate_i128_ctpop` | [crates/rustc_codegen_nvvm/src/intrinsic.rs:51-55]() |
| `bswap` | `emulate_i128_bswap` | [crates/rustc_codegen_nvvm/src/intrinsic.rs:56-61]() |
| `bitreverse` | `emulate_i128_bitreverse` | [crates/rustc_codegen_nvvm/src/intrinsic.rs:62-66]() |
| `rotate` | `emulate_i128_rotate` | [crates/rustc_codegen_nvvm/src/intrinsic.rs:67-74]() |

### Saturating Arithmetic
LLVM 7 does not have saturating intrinsics. These are implemented manually in `saturating_intrinsic_impl` [crates/rustc_codegen_nvvm/src/intrinsic.rs:85-160](). The implementation:
1.  Performs a checked binary operation (add/sub) [crates/rustc_codegen_nvvm/src/intrinsic.rs:117-126]().
2.  Computes saturation limits (`INT_MIN`/`INT_MAX`) [crates/rustc_codegen_nvvm/src/intrinsic.rs:138-141]().
3.  Uses `LLVMBuildSelect` to choose between the result and the saturation value based on the overflow flag [crates/rustc_codegen_nvvm/src/intrinsic.rs:159]().

Sources: [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-160]()

## Multi-word Multiplication (`mul_u64_to_u128`)

For operations like multiplication that produce carries, the backend implements a 32-bit decomposition strategy to compute a full 128-bit product from two 64-bit values [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:91-134]().

1.  **Split**: Each 64-bit operand is split into two 32-bit halves using `trunc` and `lshr` [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:98-103]().
2.  **Partial Products**: Four partial products are computed (32-bit x 32-bit -> 64-bit) using `LLVMBuildMul` [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:112-115]().
3.  **Carry Propagation**: Partial products are summed using `uadd_with_overflow_i64` (calling `llvm.uadd.with.overflow.i64`) to track carries across the 64-bit boundary [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:118-132]().

Sources: [crates/rustc_codegen_nvvm/src/builder/emulate_i128.rs:91-134]()

## Function Signature Remapping

Function signatures involving `i128` must be remapped to use the transformed vector types. This is registered in the `intrinsics_map` [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:15-24]().

```mermaid
graph TB
    subgraph "Signature Definition"
        IFN["ifn! macro"]
        RemapTable["remapped_integer_args"]
    end
    
    subgraph "Remapping Logic"
        TypeFunc["self.type_func([t_i128, t_i128], t_i128)"]
        InsertMap["remapped.insert(llfn_ty, (Some(real_t_i128), ...))"]
    end
    
    IFN --> TypeFunc
    TypeFunc --> InsertMap
    InsertMap --> RemapTable
```

**Diagram: Intrinsic Signature Remapping**

Intrinsics like `__nvvm_multi3` are declared with vector types (`t_i128`) but mapped to the "real" `i128` type for high-level codegen logic [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:133-141]().

Sources: [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:15-141]()

---

# Page: Debug Information Generation

# Debug Information Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_nvvm/src/abi.rs](crates/rustc_codegen_nvvm/src/abi.rs)
- [crates/rustc_codegen_nvvm/src/consts.rs](crates/rustc_codegen_nvvm/src/consts.rs)
- [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs](crates/rustc_codegen_nvvm/src/debug_info/metadata.rs)
- [crates/rustc_codegen_nvvm/src/debug_info/metadata/enums.rs](crates/rustc_codegen_nvvm/src/debug_info/metadata/enums.rs)
- [crates/rustc_codegen_nvvm/src/debug_info/mod.rs](crates/rustc_codegen_nvvm/src/debug_info/mod.rs)
- [crates/rustc_codegen_nvvm/src/lto.rs](crates/rustc_codegen_nvvm/src/lto.rs)

</details>



## Purpose and Scope

The Debug Information Generation subsystem is responsible for creating DWARF debug metadata for GPU code compiled through the NVVM backend. This metadata enables source-level debugging of Rust kernels running on NVIDIA GPUs, allowing debuggers to map machine code back to Rust source locations, types, and variables.

This page covers the generation of debug metadata (`DINode` structures), including type information, source file mappings, and variable/function descriptors.

---

## Debug Context Architecture

The debug information system is organized around per-codegen-unit contexts that maintain state during debug metadata generation.

```mermaid
graph TB
    CodegenCx["CodegenCx<'ll, 'tcx>"]
    DbgCx["dbg_cx: Option<CodegenUnitDebugContext>"]
    DIBuilder["DIBuilder (LLVM)"]
    TypeMap["TypeMap"]
    CreatedFiles["created_files: UnordMap"]
    
    CodegenCx -->|contains| DbgCx
    DbgCx -->|contains| DIBuilder
    DbgCx -->|contains| TypeMap
    DbgCx -->|contains| CreatedFiles
    
    DIBuilder -->|creates| DINodes["DIType, DIFile, DIScope nodes"]
    TypeMap -->|caches| DINodes
    CreatedFiles -->|caches| DIFile["DIFile metadata"]
    
    CompileUnit["DICompileUnit"]
    DIBuilder -->|builds| CompileUnit
```

**Codegen Context Integration**

Sources: [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:51-61](), [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:72-85]()

The `CodegenUnitDebugContext` structure maintains the state for a single codegen unit:

- **Initialization**: Created via `CodegenUnitDebugContext::new(llmod)` which calls `LLVMRustDIBuilderCreate` [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:73]().
- **Components**: Contains the `DIBuilder`, a `TypeMap` for deduplicating type metadata [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:58](), and `created_files` to cache `DIFile` nodes [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:56]().
- **Lifecycle**: When dropped, it disposes of the LLVM builder using `LLVMRustDIBuilderDispose` [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:66]().

The context is finalized by calling `finalize()`, which triggers `LLVMRustDIBuilderFinalize` and adds the "Debug Info Version" module flag [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:87-98]().

---

## Type Debug Information

Type metadata generation converts Rust types into DWARF type descriptors through a mapping system centered on the `TypeMap`.

### Type Mapping System

```mermaid
graph TB
    TypeDiNode["type_di_node(cx, ty)"]
    UniqueTypeId["UniqueTypeId::for_ty(tcx, ty)"]
    TypeMap["TypeMap cache"]
    
    TypeDiNode -->|generates| UniqueTypeId
    TypeDiNode -->|checks| TypeMap
    
    TypeMap -->|cache hit| Return["Return cached DIType"]
    TypeMap -->|cache miss| Dispatch["Dispatch to builder"]
    
    Dispatch --> BasicType["build_basic_type_di_node"]
    Dispatch --> Array["build_fixed_size_array_di_node"]
    Dispatch --> Pointer["build_pointer_or_reference_di_node"]
    Dispatch --> Enum["enums::build_enum_type_di_node"]
    
    BasicType --> Store["Store in TypeMap"]
    Array --> Store
    Pointer --> Store
    Enum --> Store
    
    Store --> ReturnNew["Return new DIType"]
```

**Type Resolution Entry Point**

Sources: [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:429-507]() (referenced in previous context), [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:23-29]()

The system uses `UniqueTypeId` to ensure that types are only generated once per codegen unit. If a type is already in the `TypeMap`, the existing `DIType` is returned.

### Array and Pointer Types

**Fixed Size Arrays**
Sources: [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:94-136]()

The `build_fixed_size_array_di_node` function creates `DW_TAG_array_type` nodes. It uses `LLVMRustDIBuilderGetOrCreateSubrange` to define the array bounds [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:117]() and `LLVMRustDIBuilderCreateArrayType` for the final node [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:126]().

**Pointers and References**
Sources: [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:146-203]()

Rust pointers are handled by `build_pointer_or_reference_di_node`.
- **Thin Pointers**: Generated using `LLVMRustDIBuilderCreatePointerType` [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:176]().
- **Wide Pointers**: Represented as structs via `type_map::build_type_with_children` [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:191]().

### Enum and Coroutine Types

Sources: [crates/rustc_codegen_nvvm/src/debug_info/metadata/enums.rs:50-130](), [crates/rustc_codegen_nvvm/src/debug_info/metadata/enums.rs:149-170]()

Enums are mapped to DWARF `DW_TAG_variant_part` structures.

```mermaid
graph TB
    EnumNode["build_enum_type_di_node"]
    Stub["type_map::stub (DW_TAG_structure_type)"]
    VariantPart["build_enum_variant_part_di_node"]
    VariantStruct["build_enum_variant_struct_type_di_node"]
    
    EnumNode --> Stub
    EnumNode -->|Children| VariantPart
    VariantPart -->|Contains| VariantStruct
```

**Structure**:
- The top-level type is a `DW_TAG_structure_type` [crates/rustc_codegen_nvvm/src/debug_info/metadata/enums.rs:39]().
- It contains a `DW_TAG_variant_part` [crates/rustc_codegen_nvvm/src/debug_info/metadata/enums.rs:40]().
- Each variant is a `DW_TAG_variant` referencing a nested struct type [crates/rustc_codegen_nvvm/src/debug_info/metadata/enums.rs:43-46]().

Coroutines follow a similar pattern to enums, mapping their state machine to a variant-based structure [crates/rustc_codegen_nvvm/src/debug_info/metadata/enums.rs:132-148]().

---

## Variable Debug Information

Variable metadata associates source-level names with LLVM values (allocas or registers).

**Variable Addresses**
Sources: [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:109-153]()

The `dbg_var_addr` function (implementing `DebugInfoBuilderMethods`) emits location information for variables:
- It constructs DWARF address operations such as `DW_OP_plus_uconst`, `DW_OP_deref`, and `DW_OP_LLVM_fragment` [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:122-140]().
- It calls `LLVMRustDIBuilderInsertDeclareAtEnd` to link the LLVM value (`variable_alloca`) with the debug variable metadata (`dbg_var`) [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:143-151]().

**Variable Names**
Sources: [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:182-203]()

The `set_var_name` function applies names to LLVM values (arguments or instructions) using `llvm::set_value_name`, provided the value does not already have a name [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:199-201]().

---

## Source File and Location Metadata

**File Metadata**
Sources: [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:545-671]() (referenced logic), [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:217-230]()

Source locations are resolved using `lookup_debug_loc`, which queries the `rustc` source map [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:218](). This provides the `SourceFile`, line, and column required for `DILocation` nodes.

**Debug Locations**
Sources: [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:155-159](), [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:172-176]()

The `Builder` manages the current debug location during codegen:
- `set_dbg_loc` calls `llvm::set_current_debug_location` to attach a `DILocation` to subsequent instructions [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:157]().
- `clear_dbg_loc` resets the location to `None` [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:174]().

---

## Recursion and Markers

Sources: [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:60](), [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:510-535]() (referenced logic)

To handle recursive types in LLVM 7, the `CodegenUnitDebugContext` uses a `recursion_marker_type` [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:60](). This acts as a placeholder during the construction of complex types that might reference themselves (e.g., recursive structs or certain function pointers).

---

## Summary of LLVM FFI Integration

The backend interacts with LLVM's C++ `DIBuilder` through a set of FFI wrappers:

| FFI Function | Purpose |
|--------------|---------|
| `LLVMRustDIBuilderCreate` | Initializes the builder for a module [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:73]() |
| `LLVMRustDIBuilderFinalize` | Finalizes all deferred metadata [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:89]() |
| `LLVMRustDIBuilderDispose` | Frees the builder resources [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:66]() |
| `LLVMRustDIBuilderInsertDeclareAtEnd` | Associates a variable with an alloca [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:143]() |
| `LLVMRustDIBuilderCreateArrayType` | Generates array metadata [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:126]() |

Sources: [crates/rustc_codegen_nvvm/src/debug_info/mod.rs:63-99](), [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs:116-133]()

---

# Page: Attributes and Metadata

# Attributes and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/CHANGELOG.md](crates/cuda_std/CHANGELOG.md)
- [crates/cuda_std/src/shared.rs](crates/cuda_std/src/shared.rs)
- [crates/cuda_std_macros/src/lib.rs](crates/cuda_std_macros/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/allocator.rs](crates/rustc_codegen_nvvm/src/allocator.rs)
- [crates/rustc_codegen_nvvm/src/attributes.rs](crates/rustc_codegen_nvvm/src/attributes.rs)
- [crates/rustc_codegen_nvvm/src/const_ty.rs](crates/rustc_codegen_nvvm/src/const_ty.rs)
- [crates/rustc_codegen_nvvm/src/context.rs](crates/rustc_codegen_nvvm/src/context.rs)
- [crates/rustc_codegen_nvvm/src/lib.rs](crates/rustc_codegen_nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/mono_item.rs](crates/rustc_codegen_nvvm/src/mono_item.rs)
- [crates/rustc_codegen_nvvm/src/ty.rs](crates/rustc_codegen_nvvm/src/ty.rs)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/compiletests/ui/shared/shared_memory.rs](tests/compiletests/ui/shared/shared_memory.rs)

</details>



## Purpose and Scope

This page documents the attributes and metadata system in the NVVM compiler backend. It covers how Rust function attributes (like `#[inline]`, `#[cold]`) are translated to LLVM function attributes, how NVVM-specific attributes (like kernel markers) are handled, and how metadata is attached to LLVM IR to communicate with the NVIDIA compiler.

For information about debug metadata and DWARF generation, see [Debug Information Generation](#3.6). For address space handling in types, see [Address Spaces](#10.2).

## LLVM Function Attributes System

The compiler translates Rust function attributes into LLVM function attributes through the `LLVMRustAttribute` enum and associated application functions. These attributes control inlining, optimization, and calling conventions.

### Attribute Enumeration and Translation

```mermaid
graph TB
    subgraph "Rust Attributes"
        RustInline["#[inline]<br/>InlineAttr"]
        RustOptimize["#[optimize]<br/>OptimizeAttr"]
        RustCold["#[cold]"]
        RustFFI["#[ffi_pure]<br/>#[ffi_const]"]
    end
    
    subgraph "LLVMRustAttribute Enum"
        AlwaysInline["AlwaysInline"]
        InlineHint["InlineHint"]
        NoInline["NoInline"]
        OptimizeNone["OptimizeNone"]
        MinSize["MinSize"]
        OptimizeForSize["OptimizeForSize"]
        Cold["Cold"]
        ReadOnly["ReadOnly"]
        ReadNone["ReadNone"]
    end
    
    subgraph "LLVM IR Attributes"
        LLVMInline["alwaysinline"]
        LLVMHint["inlinehint"]
        LLVMNoInline["noinline"]
        LLVMOptnone["optnone"]
        LLVMMinsize["minsize"]
        LLVMOptsize["optsize"]
        LLVMCold["cold"]
        LLVMReadonly["readonly"]
        LLVMReadnone["readnone"]
    end
    
    RustInline -->|"Always"| AlwaysInline
    RustInline -->|"Hint"| InlineHint
    RustInline -->|"Never"| NoInline
    RustOptimize -->|"DoNotOptimize"| OptimizeNone
    RustOptimize -->|"Size"| MinSize
    RustOptimize -->|"Size"| OptimizeForSize
    RustCold --> Cold
    RustFFI -->|"pure"| ReadOnly
    RustFFI -->|"const"| ReadNone
    
    AlwaysInline --> LLVMInline
    InlineHint --> LLVMHint
    NoInline --> LLVMNoInline
    OptimizeNone --> LLVMOptnone
    MinSize --> LLVMMinsize
    OptimizeForSize --> LLVMOptsize
    Cold --> LLVMCold
    ReadOnly --> LLVMReadonly
    ReadNone --> LLVMReadnone
```

Sources: [crates/rustc_codegen_nvvm/src/attributes.rs:1-98](), [crates/rustc_codegen_nvvm/src/context.rs:169-173]()

### Attribute Application Mechanism

Attributes are applied at three distinct points in the compilation pipeline:

| Application Point | Function | Purpose |
|------------------|----------|---------|
| Function Declaration | `default_optimisation_attrs` | Sets base optimization attributes based on session opt level |
| Function Definition | `from_fn_attrs` | Applies attributes from `CodegenFnAttrs` based on source annotations |
| Call Sites | `LLVMRustAddCallSiteAttribute` | Applies attributes to specific call instructions |

The `from_fn_attrs` function in [crates/rustc_codegen_nvvm/src/attributes.rs:46-98]() processes `CodegenFnAttrs` and applies corresponding LLVM attributes:

```rust
// Key logic from from_fn_attrs
match codegen_fn_attrs.optimize {
    OptimizeAttr::Speed => { /* remove size attributes */ }
    OptimizeAttr::Size => { /* add minsize, optsize */ }
    OptimizeAttr::DoNotOptimize => { /* add optnone */ }
}

let inline_attr = if codegen_fn_attrs.flags.contains(CodegenFnAttrFlags::NAKED) {
    InlineAttr::Never
} else if codegen_fn_attrs.inline == InlineAttr::None && instance.def.requires_inline(cx.tcx) {
    InlineAttr::Hint
} else {
    codegen_fn_attrs.inline
};
```

Sources: [crates/rustc_codegen_nvvm/src/attributes.rs:46-98]()

## NVVM-Specific Attributes

The NVVM backend recognizes custom attributes in the `nvvm_internal` namespace for GPU-specific functionality. These are parsed from Rust attribute syntax and stored in the `NvvmAttributes` struct.

### NvvmAttributes Structure

```mermaid
graph LR
    subgraph "Rust Attribute Syntax"
        KernelAttr["#[nvvm_internal::kernel]"]
        UsedAttr["#[nvvm_internal::used]"]
        AddrspaceAttr["#[nvvm_internal::addrspace(N)]"]
    end
    
    subgraph "NvvmAttributes Struct"
        KernelField["kernel: bool"]
        UsedField["used: bool"]
        AddrspaceField["addrspace: Option&lt;u8&gt;"]
    end
    
    subgraph "Effects"
        KernelMD["nvvm.annotations metadata"]
        UsedMD["cg_nvvm_used metadata"]
        AddrspaceAS["Address space override"]
    end
    
    KernelAttr --> KernelField
    UsedAttr --> UsedField
    AddrspaceAttr --> AddrspaceField
    
    KernelField --> KernelMD
    UsedField --> UsedMD
    AddrspaceField --> AddrspaceAS
```

Sources: [crates/rustc_codegen_nvvm/src/attributes.rs:100-138](), [crates/rustc_codegen_nvvm/src/context.rs:169-173]()

### Attribute Parsing

The `NvvmAttributes::parse` method in [crates/rustc_codegen_nvvm/src/attributes.rs:115-138]() walks the attribute list and extracts NVVM-specific annotations:

```rust
pub fn parse<'tcx>(cx: &CodegenCx<'_, 'tcx>, attrs: &'tcx [Attribute]) -> Self {
    let mut nvvm_attrs = Self::default();
    
    for attr in attrs {
        if attr.path_matches(&[cx.symbols.nvvm_internal, cx.symbols.kernel]) {
            nvvm_attrs.kernel = true;
        } else if attr.path_matches(&[cx.symbols.nvvm_internal, sym::used]) {
            nvvm_attrs.used = true;
        } else if attr.path_matches(&[cx.symbols.nvvm_internal, cx.symbols.addrspace]) {
            // Extract integer literal for address space
            let args = attr.meta_item_list().unwrap_or_default();
            if let Some(MetaItemInner::Lit(MetaItemLit { kind: LitKind::Int(val, _), .. })) = args.first() {
                nvvm_attrs.addrspace = Some(val.get() as u8);
            }
        }
    }
    nvvm_attrs
}
```

The `Symbols` struct caches `Symbol` instances for frequently-used attribute names to avoid repeated string interning:

```rust
pub struct Symbols {
    pub nvvm_internal: Symbol,
    pub kernel: Symbol,
    pub addrspace: Symbol,
}
```

Sources: [crates/rustc_codegen_nvvm/src/attributes.rs:100-138](), [crates/rustc_codegen_nvvm/src/context.rs:169-173]()

## nvvm.annotations Metadata

NVVM uses special LLVM named metadata to convey kernel properties and other GPU-specific information. The most important is `nvvm.annotations`, which marks functions as GPU kernels.

### Kernel Annotation Structure

When a function is marked with `#[nvvm_internal::kernel]`, the backend creates an entry in the `nvvm.annotations` named metadata node:

```mermaid
graph TB
    subgraph "Rust Source"
        KernelFn["#[nvvm_internal::kernel]<br/>fn my_kernel(...)"]
    end
    
    subgraph "LLVM IR Module"
        FunctionDef["define void @my_kernel(...)"]
        NamedMD["!nvvm.annotations = !{...}"]
    end
    
    subgraph "Annotation Metadata Node"
        MDNode["!N = !{<br/>  @my_kernel,<br/>  !\"kernel\",<br/>  i32 1<br/>}"]
    end
    
    KernelFn -->|"codegen"| FunctionDef
    KernelFn -->|"creates"| MDNode
    MDNode -->|"added to"| NamedMD
```

Sources: [crates/rustc_codegen_nvvm/src/mono_item.rs:93-115]()

The metadata creation happens in `predefine_fn` in [crates/rustc_codegen_nvvm/src/mono_item.rs:101-115]():

```rust
if nvvm_attrs.kernel {
    trace!("Marking function `{:?}` as a kernel", symbol_name);
    let kernel = llvm::LLVMMDStringInContext(self.llcx, "kernel".as_ptr().cast(), 6);
    let mdvals = &[lldecl, kernel, self.const_i32(1)];
    let node =
        llvm::LLVMMDNodeInContext(self.llcx, mdvals.as_ptr(), mdvals.len() as u32);
    llvm::LLVMAddNamedMetadataOperand(
        self.llmod,
        c"nvvm.annotations".as_ptr().cast(),
        node,
    );
}
```

The metadata node contains:
1. A reference to the function value (`lldecl`)
2. A metadata string `"kernel"`
3. An i32 constant `1` (enabled flag)

### Custom Used Metadata

The backend also tracks functions marked with `#[nvvm_internal::used]` via a custom `cg_nvvm_used` metadata node:

```rust
if nvvm_attrs.used {
    trace!("Marking function `{:?}` as used", symbol_name);
    let mdvals = &[lldecl];
    let node =
        llvm::LLVMMDNodeInContext(self.llcx, mdvals.as_ptr(), mdvals.len() as u32);
    llvm::LLVMAddNamedMetadataOperand(
        self.llmod,
        c"cg_nvvm_used".as_ptr().cast(),
        node,
    );
}
```

This prevents functions from being eliminated during linking and optimization passes.

Sources: [crates/rustc_codegen_nvvm/src/mono_item.rs:116-126]()

## Attribute Application Pipeline

The following diagram shows the complete flow from source-level attributes through to LLVM IR attributes:

```mermaid
graph TB
    subgraph "Source Code"
        RustFn["#[inline(always)]<br/>#[cold]<br/>#[kernel]<br/>fn my_fn()"]
    end
    
    subgraph "rustc Type Checking"
        CodegenFnAttrs["CodegenFnAttrs<br/>- inline: Always<br/>- flags: COLD"]
        HirAttrs["HIR Attributes<br/>nvvm_internal"]
    end
    
    subgraph "Monomorphization"
        PredefineFn["PreDefineCodegenMethods::<br/>predefine_fn"]
    end
    
    subgraph "NVVM Backend Processing"
        ParseNvvm["NvvmAttributes::parse"]
        ApplyOptim["default_optimisation_attrs"]
        ApplyFnAttrs["from_fn_attrs"]
        ApplyKernelMD["Add nvvm.annotations"]
    end
    
    subgraph "LLVM IR"
        FnDecl["define void @my_fn()<br/>  #0 #1"]
        AttrGroup["attributes #0 = {<br/>  alwaysinline cold<br/>}"]
        Metadata["!nvvm.annotations = !{<br/>  !{@my_fn, !\"kernel\", i32 1}<br/>}"]
    end
    
    RustFn --> CodegenFnAttrs
    RustFn --> HirAttrs
    
    CodegenFnAttrs --> PredefineFn
    HirAttrs --> PredefineFn
    
    PredefineFn --> ParseNvvm
    PredefineFn --> ApplyOptim
    PredefineFn --> ApplyFnAttrs
    
    ParseNvvm --> ApplyKernelMD
    
    ApplyOptim --> FnDecl
    ApplyFnAttrs --> FnDecl
    ApplyFnAttrs --> AttrGroup
    ApplyKernelMD --> Metadata
    
    FnDecl --> AttrGroup
```

Sources: [crates/rustc_codegen_nvvm/src/mono_item.rs:56-131](), [crates/rustc_codegen_nvvm/src/attributes.rs:46-98]()

### Application Sequence

1. **Type Checking Phase**: Rustc processes attribute syntax and stores them in `CodegenFnAttrs`.
2. **Monomorphization**: `predefine_fn` is called for each instantiated function [crates/rustc_codegen_nvvm/src/mono_item.rs:56-131]().
3. **Attribute Parsing**: `NvvmAttributes::parse` extracts NVVM-specific attributes [crates/rustc_codegen_nvvm/src/attributes.rs:115-138]().
4. **Base Attributes**: `default_optimisation_attrs` sets optimization-level-based attributes [crates/rustc_codegen_nvvm/src/attributes.rs:23-42]().
5. **Specialized Attributes**: `from_fn_attrs` applies inline, cold, and FFI attributes [crates/rustc_codegen_nvvm/src/attributes.rs:46-98]().
6. **Metadata Creation**: Kernel and used annotations are added as LLVM metadata [crates/rustc_codegen_nvvm/src/mono_item.rs:101-126]().

## Address Space Attributes for Statics

The `addrspace` attribute allows explicit control over where static variables are placed in GPU memory. The `static_addrspace` method determines the address space based on mutability, freezability, and explicit annotations.

### Address Space Selection Logic

```mermaid
graph TD
    Start["static_addrspace(instance)"]
    CheckExplicit{"Explicit<br/>addrspace<br/>attribute?"}
    ReturnExplicit["Return AddressSpace(N)"]
    
    CheckMutable{"Is<br/>mutable?"}
    ReturnGeneric["Return AddressSpace(0)<br/>(Generic)"]
    
    CheckFreeze{"Is type<br/>Freeze?"}
    
    CheckConstMem{"use_constant_<br/>memory_space<br/>enabled?"}
    ReturnGlobal["Return AddressSpace(1)<br/>(Global)"]
    
    CheckSize{"Size &gt; 64KB?"}
    WarnSpill["Warn: spilling to global"]
    ReturnConstant["Return AddressSpace(4)<br/>(Constant)"]
    
    Start --> CheckExplicit
    CheckExplicit -->|"Yes"| ReturnExplicit
    CheckExplicit -->|"No"| CheckMutable
    
    CheckMutable -->|"Yes"| ReturnGeneric
    CheckMutable -->|"No"| CheckFreeze
    
    CheckFreeze -->|"No"| ReturnGeneric
    CheckFreeze -->|"Yes"| CheckConstMem
    
    CheckConstMem -->|"No"| ReturnGlobal
    CheckConstMem -->|"Yes"| CheckSize
    
    CheckSize -->|"Yes"| WarnSpill
    WarnSpill --> ReturnGlobal
    CheckSize -->|"No"| ReturnConstant
```

Sources: [crates/rustc_codegen_nvvm/src/context.rs:259-298]()

The implementation in [crates/rustc_codegen_nvvm/src/context.rs:259-298]() determines the physical storage of globals:

```rust
pub fn static_addrspace(&self, instance: Instance<'tcx>) -> AddressSpace {
    // Logic for determining constant vs global vs shared vs generic
    // ...
}
```

The constant `CONSTANT_MEMORY_SIZE_LIMIT_BYTES` is defined as `64 * 1024` per NVIDIA documentation [crates/rustc_codegen_nvvm/src/context.rs:43]().

### Address Space Mapping

| Address Space | Value | Use Case |
|--------------|-------|----------|
| Generic | 0 | Default; mutable statics |
| Global | 1 | Large immutable data or when constant memory disabled |
| Shared | 3 | Block-local shared memory |
| Constant | 4 | Immutable data ≤ 64KB when constant memory enabled |
| Explicit | N | User-specified via `#[nvvm_internal::addrspace(N)]` |

Sources: [crates/rustc_codegen_nvvm/src/context.rs:259-298](), [crates/cuda_std/src/shared.rs:19]()

## Optimization Attribute Handling

The backend provides fine-grained control over optimization attributes based on the compilation session's optimization level and per-function annotations.

### Optimization Level Mapping

```rust
pub(crate) fn default_optimisation_attrs(sess: &Session, llfn: &'_ Value) {
    match sess.opts.optimize {
        OptLevel::Size => {
            llvm::Attribute::MinSize.unapply_llfn(Function, llfn);
            llvm::Attribute::OptimizeForSize.apply_llfn(Function, llfn);
            llvm::Attribute::OptimizeNone.unapply_llfn(Function, llfn);
        }
        OptLevel::SizeMin => {
            llvm::Attribute::MinSize.apply_llfn(Function, llfn);
            llvm::Attribute::OptimizeForSize.apply_llfn(Function, llfn);
            llvm::Attribute::OptimizeNone.unapply_llfn(Function, llfn);
        }
        OptLevel::No => {
            llvm::Attribute::MinSize.unapply_llfn(Function, llfn);
            llvm::Attribute::OptimizeForSize.unapply_llfn(Function, llfn);
            llvm::Attribute::OptimizeNone.unapply_llfn(Function, llfn);
        }
        _ => {}
    }
}
```

| Opt Level | MinSize | OptimizeForSize | OptimizeNone |
|-----------|---------|-----------------|--------------|
| No | Removed | Removed | Removed |
| Size | Removed | **Applied** | Removed |
| SizeMin | **Applied** | **Applied** | Removed |
| Speed (1-3) | - | - | - |

The `from_fn_attrs` function can override these defaults based on per-function `#[optimize]` attributes [crates/rustc_codegen_nvvm/src/attributes.rs:53-72]().

Sources: [crates/rustc_codegen_nvvm/src/attributes.rs:23-42](), [crates/rustc_codegen_nvvm/src/attributes.rs:46-98]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_builder/src/lib.rs](crates/cuda_builder/src/lib.rs)
- [crates/nvvm/src/lib.rs](crates/nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/back.rs](crates/rustc_codegen_nvvm/src/back.rs)
- [crates/rustc_codegen_nvvm/src/init.rs](crates/rustc_codegen_nvvm/src/init.rs)
- [crates/rustc_codegen_nvvm/src/link.rs](crates/rustc_codegen_nvvm/src/link.rs)
- [crates/rustc_codegen_nvvm/src/nvvm.rs](crates/rustc_codegen_nvvm/src/nvvm.rs)
- [guide/src/guide/compute_capabilities.md](guide/src/guide/compute_capabilities.md)
- [tests/compiletests/Cargo.toml](tests/compiletests/Cargo.toml)
- [tests/compiletests/README.md](tests/compiletests/README.md)
- [tests/compiletests/src/main.rs](tests/compiletests/src/main.rs)
- [tests/compiletests/ui/lang/compile_fail.stderr](tests/compiletests/ui/lang/compile_fail.stderr)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



The Build System orchestrates the compilation of Rust code into PTX (Parallel Thread Execution) assembly that can run on NVIDIA GPUs. This page covers the `cuda_builder` crate, which provides `CudaBuilder` for use in `build.rs` scripts, and the underlying compilation pipeline that transforms Rust source into GPU-executable PTX.

For information about the compiler backend itself, see [NVVM Compiler Backend](#3). For device-side programming with `cuda_std`, see [Device-Side Programming](#5). For host-side runtime kernel loading, see [Module Loading and Kernel Launching](#6.6).

## Overview

The build system operates at compile-time through Cargo's build script mechanism. A typical workflow:

1. Developer creates a `build.rs` script using `CudaBuilder`.
2. `CudaBuilder` locates or builds the `rustc_codegen_nvvm` backend [crates/cuda_builder/src/lib.rs:414-617]().
3. Invokes `rustc` with the NVVM backend to compile the kernel crate [crates/cuda_builder/src/lib.rs:715-850]().
4. Backend generates LLVM IR, feeds it to `libnvvm` [crates/rustc_codegen_nvvm/src/nvvm.rs:69-92]().
5. `libnvvm` produces PTX assembly [crates/rustc_codegen_nvvm/src/nvvm.rs:170-178]().
6. PTX file is copied to `OUT_DIR` for runtime loading [crates/cuda_builder/src/lib.rs:858-882]().

Sources: [crates/cuda_builder/src/lib.rs:1-883](), [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179]()

## CudaBuilder API

### Core Structure

The `CudaBuilder` struct provides a fluent API for configuring GPU code compilation:

```mermaid
graph TB
    CudaBuilder["CudaBuilder"]
    
    CudaBuilder --> path_to_crate["path_to_crate: PathBuf"]
    CudaBuilder --> release["release: bool<br/>(default: true)"]
    CudaBuilder --> arch["arch: NvvmArch<br/>(default: Compute61)"]
    CudaBuilder --> nvvm_opts["nvvm_opts: bool<br/>(default: true)"]
    CudaBuilder --> debug["debug: DebugInfo<br/>(default: None)"]
    CudaBuilder --> ftz["ftz: bool<br/>(default: false)"]
    CudaBuilder --> fast_sqrt["fast_sqrt: bool<br/>(default: false)"]
    CudaBuilder --> fast_div["fast_div: bool<br/>(default: false)"]
    CudaBuilder --> fma_contraction["fma_contraction: bool<br/>(default: true)"]
    CudaBuilder --> override_libm["override_libm: bool<br/>(default: true)"]
    CudaBuilder --> use_constant_memory_space["use_constant_memory_space: bool<br/>(default: false)"]
    CudaBuilder --> emit["emit: Option&lt;EmitOption&gt;<br/>(default: None)"]
    CudaBuilder --> optix["optix: bool<br/>(default: false)"]
    CudaBuilder --> build_args["build_args: Vec&lt;String&gt;<br/>(default: empty)"]
```

Sources: [crates/cuda_builder/src/lib.rs:60-200]()

### Configuration Methods

Each field has a corresponding builder method defined in `crates/cuda_builder/src/lib.rs`:

| Method | Description | Default |
|--------|-------------|---------|
| `new(path)` | Create builder for crate at path | - |
| `release(bool)` | Enable release mode compilation | `true` |
| `arch(NvvmArch)` | Set target compute capability | `Compute61` |
| `nvvm_opts(bool)` | Enable libnvvm optimizations | `true` |
| `debug(DebugInfo)` | Generate debug information | `None` |
| `ftz(bool)` | Flush denormals to zero | `false` |
| `fast_sqrt(bool)` | Fast square root approximation | `false` |
| `fast_div(bool)` | Fast division approximation | `false` |
| `fma_contraction(bool)` | Enable FMA contraction | `true` |
| `override_libm(bool)` | Replace libm with libdevice | `true` |
| `use_constant_memory_space(bool)` | Place statics in constant memory | `false` |
| `emit_llvm_ir(bool)` | Emit LLVM IR files | `false` |
| `emit_llvm_bitcode(bool)` | Emit LLVM bitcode files | `false` |
| `copy_to(path)` | Copy final PTX to location | `None` |
| `optix(bool)` | Enable OptiX-specific settings | `false` |
| `build_args(&[str])` | Additional cargo arguments | `[]` |
| `final_module_path(path)` | Dump final LLVM IR module | `None` |
| `build()` | Execute compilation | - |

Sources: [crates/cuda_builder/src/lib.rs:202-386]()

## Compilation Pipeline

### High-Level Flow

The following diagram maps the high-level build steps to specific functions and entities in the codebase.

```mermaid
graph TB
    BuildScript["build.rs<br/>CudaBuilder::build()"]
    FindBackend["find_rustc_codegen_nvvm()"]
    InvokeRustc["invoke_rustc()"]
    Cargo["cargo build --target nvptx64-nvidia-cuda"]
    RustcCodegenNvvm["rustc_codegen_nvvm.so"]
    LlvmIrGen["LLVM IR Generation"]
    MergeModules["merge_llvm_modules()"]
    InternalizePass["internalize_pass()"]
    DcePass["dce_pass()"]
    NvvmProg["NvvmProgram::new()"]
    LibnvvmCompile["prog.compile()"]
    PtxOutput["PTX Assembly"]
    CopyToOutDir["Copy to OUT_DIR"]
    
    BuildScript --> FindBackend
    FindBackend --> InvokeRustc
    InvokeRustc --> Cargo
    Cargo --> RustcCodegenNvvm
    RustcCodegenNvvm --> LlvmIrGen
    LlvmIrGen --> MergeModules
    MergeModules --> InternalizePass
    InternalizePass --> DcePass
    DcePass --> NvvmProg
    NvvmProg --> LibnvvmCompile
    LibnvvmCompile --> PtxOutput
    PtxOutput --> CopyToOutDir
```

Sources: [crates/cuda_builder/src/lib.rs:715-850](), [crates/rustc_codegen_nvvm/src/nvvm.rs:52-137]()

### Backend Discovery

The `find_rustc_codegen_nvvm()` function searches for the backend library in multiple locations, including workspace `target/` directories and dynamic library paths [crates/cuda_builder/src/lib.rs:414-617]().

### Rustc Invocation

The `invoke_rustc()` function constructs the complete compilation command, passing NVVM options via `-Cllvm-args` and setting target features for the `nvptx64-nvidia-cuda` target [crates/cuda_builder/src/lib.rs:715-850]().

## Compute Capabilities and Target Features

### Architecture Selection

The `arch` field accepts `NvvmArch` enum values. Starting with CUDA 12.9, architectures can have suffixes ('f' for family, 'a' for architecture-specific) that dictate forward and backward compatibility [crates/cuda_builder/src/lib.rs:96-108]().

For details, see [Compute Capabilities and Target Features](#4.4).

### Target Feature Synthesis

The backend automatically synthesizes `target_feature` flags based on the selected architecture [crates/nvvm/src/lib.rs:433-500](). These enable conditional compilation via `#[cfg(target_feature = "compute_XX")]`.

Sources: [guide/src/guide/compute_capabilities.md:31-53]()

## NvvmProgram and PTX Compilation

### NvvmProgram Wrapper

The `NvvmProgram` struct in `crates/nvvm/src/lib.rs` provides safe Rust bindings to `libnvvm`.

```mermaid
graph TB
    NvvmProgram["NvvmProgram"]
    Create["new() -> Result&lt;Self, NvvmError&gt;"]
    AddModule["add_module(bitcode: &[u8], name: String)"]
    AddLazy["add_lazy_module(bitcode: &[u8], name: String)"]
    Verify["verify() -> Result&lt;(), NvvmError&gt;"]
    Compile["compile(options: &[NvvmOption]) -> Result&lt;Vec&lt;u8&gt;, NvvmError&gt;"]
    Log["compiler_log() -> Result&lt;Option&lt;String&gt;, NvvmError&gt;"]
    
    NvvmProgram --> Create
    NvvmProgram --> AddModule
    NvvmProgram --> AddLazy
    NvvmProgram --> Verify
    NvvmProgram --> Compile
    NvvmProgram --> Log
```

Sources: [crates/nvvm/src/lib.rs:591-699]()

### Internalization and DCE

The `internalize_pass` prepares code for dead code elimination by marking non-kernel and non-external functions as internal linkage [crates/rustc_codegen_nvvm/src/nvvm.rs:235-321](). This is followed by a `dce_pass` (Global Dead Code Elimination) to minimize PTX size [crates/rustc_codegen_nvvm/src/nvvm.rs:97-97]().

For details on PTX generation, see [NvvmProgram and PTX Compilation](#4.2).

## Build Script Integration

### Standard Pattern

Developers use `CudaBuilder` in a `build.rs` file to automate kernel compilation.

```rust
// In build.rs
use cuda_builder::CudaBuilder;

fn main() {
    CudaBuilder::new("path/to/kernel")
        .copy_to("output/path.ptx")
        .build()
        .unwrap();
}
```

For details, see [Build Scripts](#4.3).

## Error Handling

### CudaBuilderError

The `CudaBuilder::build()` method returns a `Result<PathBuf, CudaBuilderError>` [crates/cuda_builder/src/lib.rs:15-19]().

| Error Variant | Description |
|---------------|-------------|
| `CratePathDoesntExist` | The provided crate path is invalid [crates/cuda_builder/src/lib.rs:16-16](). |
| `FailedToCopyPtxFile` | I/O error when moving the resulting PTX [crates/cuda_builder/src/lib.rs:17-17](). |
| `BuildFailed` | The `rustc` invocation returned a non-zero exit code [crates/cuda_builder/src/lib.rs:18-18](). |

### NVVM Errors

The `NvvmError` enum maps `nvvmResult` codes to Rust variants like `InvalidIr` or `CompilationError` [crates/nvvm/src/lib.rs:69-86](). If compilation fails, the build system panics and dumps the `compiler_log()` [crates/rustc_codegen_nvvm/src/nvvm.rs:172-175]().

Sources: [crates/nvvm/src/lib.rs:64-126](), [crates/rustc_codegen_nvvm/src/nvvm.rs:170-176]()

---

# Page: CudaBuilder API

# CudaBuilder API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_builder/Cargo.toml](crates/cuda_builder/Cargo.toml)
- [crates/cuda_builder/src/lib.rs](crates/cuda_builder/src/lib.rs)
- [crates/nvvm/Cargo.toml](crates/nvvm/Cargo.toml)
- [crates/rustc_codegen_nvvm/src/back.rs](crates/rustc_codegen_nvvm/src/back.rs)
- [crates/rustc_codegen_nvvm/src/link.rs](crates/rustc_codegen_nvvm/src/link.rs)
- [crates/rustc_codegen_nvvm/src/nvvm.rs](crates/rustc_codegen_nvvm/src/nvvm.rs)

</details>



This page documents the `CudaBuilder` API, which provides a high-level interface for compiling Rust GPU kernels to PTX assembly. The API follows the builder pattern, allowing you to configure compilation options before invoking the build process.

For information about writing build scripts that use `CudaBuilder`, see [Build Scripts](#4.3). For details about the underlying PTX compilation process via libnvvm, see [NvvmProgram and PTX Compilation](#4.2). For understanding compute capabilities and target features, see [Compute Capabilities and Target Features](#4.4).

## Overview

The `CudaBuilder` struct is the primary entry point for compiling GPU kernels during the build process. It orchestrates the entire compilation pipeline:

1. Invokes `rustc` with the NVVM codegen backend
2. Configures target architecture and optimization flags
3. Locates or builds the `rustc_codegen_nvvm` backend
4. Collects LLVM bitcode modules
5. Feeds them to libnvvm for PTX generation
6. Returns the path to the generated PTX file

**CudaBuilder Compilation Pipeline**

```mermaid
graph TB
    User["User Code in build.rs"]
    Builder["CudaBuilder::new(path)"]
    Config["Configuration Methods<br/>.arch() .release()<br/>.nvvm_opts() etc."]
    Build["build()"]
    FindBackend["find_rustc_codegen_nvvm()"]
    InvokeRustc["invoke_rustc()"]
    Cargo["cargo build"]
    Backend["rustc_codegen_nvvm"]
    LLVM["LLVM IR Generation"]
    Libnvvm["libnvvm Compilation"]
    PTX["PTX File"]
    
    User --> Builder
    Builder --> Config
    Config --> Build
    Build --> FindBackend
    FindBackend --> InvokeRustc
    InvokeRustc --> Cargo
    Cargo --> Backend
    Backend --> LLVM
    LLVM --> Libnvvm
    Libnvvm --> PTX
    Build --> PTX
```

Sources: [crates/cuda_builder/src/lib.rs:59-386]()

## CudaBuilder Structure

The `CudaBuilder` struct contains all configuration options for the compilation:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `path_to_crate` | `PathBuf` | - | Path to the crate to compile |
| `release` | `bool` | `true` | Build in release mode |
| `ptx_file_copy_path` | `Option<PathBuf>` | `None` | Optional destination for PTX file |
| `generate_line_info` | `bool` | `true` | Generate debug line information |
| `nvvm_opts` | `bool` | `true` | Enable libnvvm optimizations |
| `arch` | `NvvmArch` | `Compute61` | Target virtual architecture |
| `ftz` | `bool` | `false` | Flush denormals to zero (FP32) |
| `fast_sqrt` | `bool` | `false` | Fast sqrt approximation (FP32) |
| `fast_div` | `bool` | `false` | Fast division approximation (FP32) |
| `fma_contraction` | `bool` | `true` | Enable FMA contraction |
| `emit` | `Option<EmitOption>` | `None` | Emit LLVM IR or bitcode |
| `optix` | `bool` | `false` | OptiX raytracing mode |
| `override_libm` | `bool` | `true` | Override libm with libdevice |
| `use_constant_memory_space` | `bool` | `false` | Place statics in constant memory |
| `debug` | `DebugInfo` | `None` | Debug information level |
| `build_args` | `Vec<String>` | `[]` | Additional cargo arguments |
| `final_module_path` | `Option<PathBuf>` | `None` | Dump final LLVM module |

Sources: [crates/cuda_builder/src/lib.rs:60-200]()

## Creating a Builder

### CudaBuilder::new()

```rust
pub fn new(path_to_crate_root: impl AsRef<Path>) -> Self
```

Creates a new `CudaBuilder` with default settings. The path should point to the root directory of the crate containing GPU kernels.

**Defaults:**
- Release mode enabled (`release: true`)
- Optimizations enabled (`nvvm_opts: true`)
- Target architecture: Compute 6.1 (`arch: Compute61`)
- FMA contraction enabled (`fma_contraction: true`)
- Libm override enabled (`override_libm: true`)
- Line info generation enabled (`generate_line_info: true`)

Sources: [crates/cuda_builder/src/lib.rs:203-223]()

## Architecture Configuration

### arch()

```rust
pub fn arch(mut self, arch: NvvmArch) -> Self
```

Sets the target virtual compute architecture for PTX generation. The architecture determines:
- Available PTX instructions
- Which GPUs can execute the code
- Enabled `target_feature` flags for conditional compilation

**Architecture Selection Strategy:**

```mermaid
graph TD
    Start["Choose Architecture"]
    Question1{"Need specific<br/>GPU features?"}
    Question2{"Need forward<br/>compatibility?"}
    Question3{"Need tensor cores<br/>or arch-specific?"}
    
    BaseArch["Base Architecture<br/>e.g., Compute70<br/>Maximum compatibility"]
    FamilyArch["Family Architecture<br/>e.g., Compute100f<br/>Family compatibility"]
    ArchSpecific["Architecture-Specific<br/>e.g., Compute100a<br/>Single arch only"]
    
    Start --> Question1
    Question1 -->|No| BaseArch
    Question1 -->|Yes| Question2
    Question2 -->|Yes| Question3
    Question2 -->|No| BaseArch
    Question3 -->|Yes| ArchSpecific
    Question3 -->|No| FamilyArch
```

The `NvvmArch` enum provides variants for each compute capability:
- **Base variants** (e.g., `Compute35`, `Compute61`, `Compute70`): Forward-compatible across all future GPUs.
- **Family variants** (e.g., `Compute100f`): Family-specific features, forward-compatible within same major version but NOT across major versions.
- **Architecture-specific** (e.g., `Compute90a`, `Compute100a`): Exact capability only; code only runs on that exact compute capability.

The chosen architecture enables corresponding `target_feature` flags for conditional compilation. For example, building for `Compute61` allows code blocks gated by `#[cfg(target_feature = "compute_61")]` or any lower capability like `compute_51`.

Sources: [crates/cuda_builder/src/lib.rs:76-137](), [crates/cuda_builder/src/lib.rs:278-281]()

## Build Mode Configuration

### release()

```rust
pub fn release(mut self, release: bool) -> Self
```

Controls whether the GPU crate is built in release or debug mode. Setting to `true` automatically enables `nvvm_opts`.

- **Release mode (`true`)**: Enables LLVM optimizations and libnvvm optimizations.
- **Debug mode (`false`)**: Disables optimizations for faster builds and easier debugging.

Sources: [crates/cuda_builder/src/lib.rs:238-243]()

### nvvm_opts()

```rust
pub fn nvvm_opts(mut self, nvvm_opts: bool) -> Self
```

Controls whether libnvvm runs optimizations on the LLVM IR. Independent of the `release()` setting, though `release(true)` sets this automatically.

When `false`, the builder passes `-opt=0` to libnvvm, disabling all optimizations during the final PTX generation stage.

Sources: [crates/cuda_builder/src/lib.rs:253-258](), [crates/cuda_builder/src/lib.rs:740-742]()

## Debug Information

### debug()

```rust
pub fn debug(mut self, debug: DebugInfo) -> Self
```

Configures debug information generation. Available levels:

| Level | Description | NVVM Flag | Rustc Flag |
|-------|-------------|-----------|------------|
| `DebugInfo::None` | No debug info | - | - |
| `DebugInfo::LineTables` | Line number info only | `-generate-line-info` | `-Cdebuginfo=1` |

Full debug info (`DebugInfo::Full`) is currently unimplemented because it has been observed to cause segfaults in `libnvvm`.

Sources: [crates/cuda_builder/src/lib.rs:35-52](), [crates/cuda_builder/src/lib.rs:232-236]()

### generate_line_info()

```rust
pub fn generate_line_info(mut self, generate_line_info: bool) -> Self
```

Deprecated alternative to `debug()`. When `true` and in debug mode, generates line number information.

Sources: [crates/cuda_builder/src/lib.rs:245-251]()

## Floating-Point Behavior

### ftz()

```rust
pub fn ftz(mut self, ftz: bool) -> Self
```

Flush denormal (subnormal) single-precision floating-point values to zero. This can improve performance on some GPUs at the cost of numerical accuracy for very small values.

When `true`, passes `-ftz=1` to libnvvm.

Sources: [crates/cuda_builder/src/lib.rs:142-144](), [crates/cuda_builder/src/lib.rs:283-287]()

### fast_sqrt()

```rust
pub fn fast_sqrt(mut self, fast_sqrt: bool) -> Self
```

Use fast approximation for single-precision floating-point square root instead of IEEE round-to-nearest mode.

When `true`, passes `-prec-sqrt=0` to libnvvm.

Sources: [crates/cuda_builder/src/lib.rs:145-146](), [crates/cuda_builder/src/lib.rs:289-293]()

### fast_div()

```rust
pub fn fast_div(mut self, fast_div: bool) -> Self
```

Use fast approximation for single-precision floating-point division instead of IEEE round-to-nearest mode.

When `true`, passes `-prec-div=0` to libnvvm.

Sources: [crates/cuda_builder/src/lib.rs:148-150](), [crates/cuda_builder/src/lib.rs:295-299]()

### fma_contraction()

```rust
pub fn fma_contraction(mut self, fma_contraction: bool) -> Self
```

Enable fused multiply-add (FMA) contraction. When `true` (default), the compiler may combine multiply and add operations into a single FMA instruction.

When `false`, passes `-fma=0` to libnvvm.

Sources: [crates/cuda_builder/src/lib.rs:151-153](), [crates/cuda_builder/src/lib.rs:301-305]()

## Output and Emission

### emit_llvm_ir()

```rust
pub fn emit_llvm_ir(mut self, emit_llvm_ir: bool) -> Self
```

Emit LLVM IR (`.ll` files) alongside the PTX output. Useful for debugging codegen issues. Equivalent to rustc's `--emit=llvm-ir` flag.

Sources: [crates/cuda_builder/src/lib.rs:307-311]()

### emit_llvm_bitcode()

```rust
pub fn emit_llvm_bitcode(mut self, emit_llvm_bitcode: bool) -> Self
```

Emit LLVM bitcode (`.bc` files) alongside the PTX output. Equivalent to rustc's `--emit=llvm-bc` flag.

Sources: [crates/cuda_builder/src/lib.rs:313-317]()

### copy_to()

```rust
pub fn copy_to(mut self, path: impl AsRef<Path>) -> Self
```

Copy the final PTX file to the specified path after successful compilation.

Sources: [crates/cuda_builder/src/lib.rs:319-323]()

### final_module_path()

```rust
pub fn final_module_path(mut self, path: impl AsRef<Path>) -> Self
```

Dump the final merged LLVM IR module (before feeding to libnvvm) to the specified path. This is performed inside `codegen_bitcode_modules` in the backend.

The dumped module shows the result after:
- Module merging via `merge_llvm_modules`
- Internalization pass via `internalize_pass`
- Dead code elimination via `dce_pass`
- Debug metadata cleanup via `cleanup_dicompileunit`

Sources: [crates/cuda_builder/src/lib.rs:367-372](), [crates/rustc_codegen_nvvm/src/nvvm.rs:94-125]()

## Library and Memory Configuration

### override_libm()

```rust
pub fn override_libm(mut self, override_libm: bool) -> Self
```

Automatically replace calls to `libm` functions (e.g., `sin`, `cos`, `fabs`) with GPU-optimized `libdevice` intrinsics. Enabled by default. This significantly improves performance of math operations in `no_std` environments.

Sources: [crates/cuda_builder/src/lib.rs:168-177](), [crates/cuda_builder/src/lib.rs:337-347]()

### use_constant_memory_space()

```rust
pub fn use_constant_memory_space(mut self, use_constant_memory_space: bool) -> Self
```

Controls automatic placement of `static` variables in CUDA's constant memory space (`__constant__`). Default is `false`.

- **When enabled (`true`)**: Statics are placed in fast constant memory (limited to ~64KB total). Exceeding this limit causes `IllegalAddress` runtime errors.
- **When disabled (`false`)**: Statics go to global memory.

Sources: [crates/cuda_builder/src/lib.rs:178-192](), [crates/cuda_builder/src/lib.rs:349-365]()

## OptiX Configuration

### optix()

```rust
pub fn optix(mut self, optix: bool) -> Self
```

Configures compilation for use with NVIDIA OptiX hardware raytracing library. When enabled:
- Panics abort immediately without going through panic machinery.
- Sets the `optix` cfg flag for conditional compilation.
- Aggressively inlines all functions.

Sources: [crates/cuda_builder/src/lib.rs:158-167](), [crates/cuda_builder/src/lib.rs:325-335]()

## Build Execution

### build()

```rust
pub fn build(self) -> Result<PathBuf, CudaBuilderError>
```

Executes the build process and returns the path to the generated PTX file.

**Build Process Flow**

```mermaid
graph TB
    Build["CudaBuilder::build()"]
    Rerun["cargo:rerun-if-changed"]
    FindBackend["find_rustc_codegen_nvvm()"]
    SearchArtifact["search_backend_artifact()"]
    LibPath["find_in_library_path()"]
    BuildBackend["build_backend_and_find()"]
    InvokeRustc["invoke_rustc()"]
    SetupRustflags["Setup RUSTFLAGS"]
    SetupLLVMArgs["Setup LLVM Args"]
    RunCargo["cargo build"]
    ParseOutput["get_last_artifact()"]
    Copy["Copy to destination?"]
    Return["Return PTX path"]
    
    Build --> Rerun
    Rerun --> FindBackend
    FindBackend --> SearchArtifact
    SearchArtifact -->|Not found| LibPath
    LibPath -->|Not found| BuildBackend
    SearchArtifact -->|Found| InvokeRustc
    LibPath -->|Found| InvokeRustc
    BuildBackend -->|Success| InvokeRustc
    
    InvokeRustc --> SetupRustflags
    SetupRustflags --> SetupLLVMArgs
    SetupLLVMArgs --> RunCargo
    RunCargo --> ParseOutput
    ParseOutput --> Copy
    Copy -->|Yes| Return
    Copy -->|No| Return
```

**Error Handling:**

The method returns `Result<PathBuf, CudaBuilderError>` where errors include:

| Error | Description |
|-------|-------------|
| `CratePathDoesntExist` | The specified crate path doesn't exist |
| `BuildFailed` | Compilation failed (cargo returned non-zero) |
| `FailedToCopyPtxFile` | Could not copy PTX to destination |

Sources: [crates/cuda_builder/src/lib.rs:374-385](), [crates/cuda_builder/src/lib.rs:13-33]()

## Backend Discovery Process

The build process needs the `rustc_codegen_nvvm` shared library. `find_rustc_codegen_nvvm()` searches in order:

1. **Search artifact directories** (`search_backend_artifact()`):
   - `DEP_RUSTC_CODEGEN_NVVM_OUT_DIR` environment variable.
   - Standard cargo `target/` directories.
2. **Search library path** (`find_in_library_path()`):
   - `LD_LIBRARY_PATH` (Linux), `DYLD_FALLBACK_LIBRARY_PATH` (macOS), or `PATH` (Windows).
3. **Build from source** (`build_backend_and_find()`):
   - Runs `cargo build -p rustc_codegen_nvvm` if the backend is not found elsewhere.

Sources: [crates/cuda_builder/src/lib.rs:406-432](), [crates/cuda_builder/src/lib.rs:515-587]()

## Rustc Invocation Details

The `invoke_rustc()` function configures the environment to use the custom backend.

**RUSTFLAGS Configuration:**
- `-Zcodegen-backend=<path>`: Points to the NVVM backend.
- `-Zcrate-attr=no_std`: Enforces `no_std` for GPU crates.
- `-Ctarget-cpu=sm_XX`: Sets the target GPU architecture.

**LLVM Args (via -Cllvm-args):**
- `-arch=<compute_XX>`: Sets the PTX virtual architecture.
- `-ftz=1`: If flush-to-zero is enabled.
- `-prec-sqrt=0` / `-prec-div=0`: For fast approximations.
- `--override-libm`: If libm replacement is enabled.

Sources: [crates/cuda_builder/src/lib.rs:715-850]()

---

# Page: NvvmProgram and PTX Compilation

# NvvmProgram and PTX Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_builder/src/lib.rs](crates/cuda_builder/src/lib.rs)
- [crates/nvvm/src/lib.rs](crates/nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/back.rs](crates/rustc_codegen_nvvm/src/back.rs)
- [crates/rustc_codegen_nvvm/src/init.rs](crates/rustc_codegen_nvvm/src/init.rs)
- [crates/rustc_codegen_nvvm/src/link.rs](crates/rustc_codegen_nvvm/src/link.rs)
- [crates/rustc_codegen_nvvm/src/nvvm.rs](crates/rustc_codegen_nvvm/src/nvvm.rs)
- [guide/src/guide/compute_capabilities.md](guide/src/guide/compute_capabilities.md)
- [tests/compiletests/Cargo.toml](tests/compiletests/Cargo.toml)
- [tests/compiletests/README.md](tests/compiletests/README.md)
- [tests/compiletests/src/main.rs](tests/compiletests/src/main.rs)
- [tests/compiletests/ui/lang/compile_fail.stderr](tests/compiletests/ui/lang/compile_fail.stderr)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



## Purpose and Scope

This document describes the `NvvmProgram` type and the PTX compilation process in rust-cuda. It covers how the `nvvm` crate provides safe Rust bindings to NVIDIA's `libnvvm` compiler library, how LLVM bitcode modules are transformed into PTX assembly, and the compilation options available for controlling code generation.

For information about the high-level `CudaBuilder` API used in build scripts, see [CudaBuilder API](#4.1). For details on the NVVM compiler backend's LLVM IR generation, see [NVVM Compiler Backend](#3).

## NvvmProgram Overview

The `NvvmProgram` type is a safe Rust wrapper around `libnvvm`'s program handle. It represents a compilation unit that can contain multiple LLVM bitcode modules and is responsible for compiling them into PTX assembly. The type is defined in the `nvvm` crate and provides resource management through Rust's ownership system.

```mermaid
graph TB
    User["User Code<br/>(build.rs or codegen)"]
    NvvmProgram["NvvmProgram<br/>nvvm crate"]
    LibNVVM["libnvvm<br/>(NVIDIA library)"]
    RawFFI["nvvm_sys<br/>(FFI bindings)"]
    
    User -->|"creates and uses"| NvvmProgram
    NvvmProgram -->|"wraps"| RawFFI
    RawFFI -->|"calls"| LibNVVM
    
    NvvmProgram -->|"manages<br/>nvvmProgram handle"| Handle["Raw Handle<br/>lifecycle"]
    Handle -->|"Drop trait<br/>cleanup"| NvvmProgram
```

**Core Type**:
- `NvvmProgram` [crates/nvvm/src/lib.rs:591-603]() - Wraps `nvvm_sys::nvvmProgram` and implements `Drop` for automatic cleanup.

**Sources**: [crates/nvvm/src/lib.rs:591-603]()

## PTX Compilation Pipeline

The transformation from LLVM bitcode to PTX assembly involves multiple stages, coordinated by the codegen backend and executed through `NvvmProgram`.

### High-Level Compilation Flow

```mermaid
graph TB
    Bitcode["LLVM Bitcode Modules<br/>(Vec&lt;Vec&lt;u8&gt;&gt;)"]
    Merge["merge_llvm_modules()<br/>Combine into single module"]
    Internalize["internalize_pass()<br/>Mark non-kernels as internal"]
    DCE["dce_pass()<br/>Dead Code Elimination"]
    NvvmProg["NvvmProgram::new()"]
    AddMerged["add_module(merged)"]
    AddLibs["add_lazy_module(libdevice)<br/>add_lazy_module(libintrinsics)"]
    Verify["verify()"]
    Compile["compile(options)"]
    PTX["PTX Assembly<br/>(Vec&lt;u8&gt;)"]
    
    Bitcode --> Merge
    Merge --> Internalize
    Internalize --> DCE
    DCE --> NvvmProg
    NvvmProg --> AddMerged
    AddMerged --> AddLibs
    AddLibs --> Verify
    Verify --> Compile
    Compile --> PTX
```

**Key Functions**:
- `codegen_bitcode_modules()` [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179]() - Main entry point for PTX generation.
- `merge_llvm_modules()` [crates/rustc_codegen_nvvm/src/nvvm.rs:188-204]() - Combines multiple bitcode modules into one.
- `internalize_pass()` [crates/rustc_codegen_nvvm/src/nvvm.rs:264-339]() - Marks non-kernel functions as internal linkage.
- `dce_pass()` [crates/rustc_codegen_nvvm/src/nvvm.rs:341-350]() - Removes dead code using LLVM's GlobalDCE pass.

**Sources**: [crates/rustc_codegen_nvvm/src/nvvm.rs:69-350]()

### Module Addition and Linking

The codegen adds three types of modules to the `NvvmProgram`:

| Module Type | Method | Purpose | Lazy Loading |
|------------|--------|---------|--------------|
| **Merged Module** | `add_module()` | Combined user code from all crates | No |
| **libdevice** | `add_lazy_module()` | NVIDIA's GPU math library | Yes |
| **libintrinsics** | `add_lazy_module()` | Custom intrinsics (i128, etc.) | Yes |

Lazy modules are only linked if their symbols are referenced by the merged module, enabling better optimization and smaller PTX output [crates/nvvm/src/lib.rs:655-672]().

**Sources**: [crates/nvvm/src/lib.rs:642-672](), [crates/rustc_codegen_nvvm/src/nvvm.rs:129-131]()

## NvvmProgram Lifecycle

The typical usage pattern for `NvvmProgram` follows these stages:

```mermaid
stateDiagram-v2
    [*] --> Created: new()
    Created --> ModulesAdded: add_module() /<br/>add_lazy_module()
    ModulesAdded --> ModulesAdded: add more modules
    ModulesAdded --> Verified: verify()
    Verified --> Compiled: compile(options)
    Compiled --> LogRetrieved: compiler_log()
    Compiled --> [*]: Drop (cleanup)
    Verified --> LogRetrieved: compiler_log()
    LogRetrieved --> [*]: Drop (cleanup)
    
    Created --> Error: Error
    ModulesAdded --> Error: Error
    Verified --> Error: Error
    Compiled --> Error: Error
    Error --> LogRetrieved: compiler_log()
    LogRetrieved --> Error
    Error --> [*]: Drop (cleanup)
```

### Creation

The `new()` method calls `nvvmCreateProgram()` and returns `Err(NvvmError::ProgramCreationFailure)` if creation fails [crates/nvvm/src/lib.rs:607-615]().

### Adding Modules

**Regular Module** [crates/nvvm/src/lib.rs:642-652]():
Adds a bitcode module that is always linked into the program. Used for the merged user code.

**Lazy Module** [crates/nvvm/src/lib.rs:661-672]():
Adds a module whose symbols are only linked if referenced. According to the NVIDIA documentation, lazy modules also have their symbols marked as internal, enabling more aggressive optimization [crates/nvvm/src/lib.rs:657]().

**Important**: Lazy modules must be bitcode, not LLVM IR. LLVM IR appears to parse but produces empty PTX output [crates/nvvm/src/lib.rs:659-660]().

**Sources**: [crates/nvvm/src/lib.rs:642-672]()

### Verification

Before compilation, the program is verified to catch malformed IR. The codegen always runs verification before compilation to provide better error messages, as `libnvvm` may infinite-loop or segfault on invalid IR [crates/rustc_codegen_nvvm/src/nvvm.rs:133-168]().

On the LLVM 19 path, `verify_with_options` is used to ensure the verifier uses the same arch-specific parser as the compiler [crates/rustc_codegen_nvvm/src/nvvm.rs:144-145]().

**Sources**: [crates/nvvm/src/lib.rs:696-701](), [crates/rustc_codegen_nvvm/src/nvvm.rs:133-168]()

### Compilation

The `compile()` method takes compilation options and produces PTX bytes. The returned `Vec<u8>` contains ASCII PTX assembly with the trailing null byte removed [crates/nvvm/src/lib.rs:619-639]().

**Sources**: [crates/nvvm/src/lib.rs:619-639]()

### Cleanup

`NvvmProgram` implements `Drop` to automatically call `nvvmDestroyProgram()` when the program goes out of scope [crates/nvvm/src/lib.rs:595-603]().

## Compilation Options

Compilation behavior is controlled through `NvvmOption` variants. These map directly to `libnvvm` command-line flags.

### NvvmOption Enum

```mermaid
graph LR
    NvvmOption["NvvmOption"]
    
    NvvmOption --> GenDebugInfo["-g<br/>GenDebugInfo"]
    NvvmOption --> GenLineInfo["-generate-line-info<br/>GenLineInfo"]
    NvvmOption --> NoOpts["-opt=0<br/>NoOpts"]
    NvvmOption --> Arch["-arch=compute_XX<br/>Arch(NvvmArch)"]
    NvvmOption --> Ftz["-ftz=1<br/>Ftz"]
    NvvmOption --> FastSqrt["-prec-sqrt=0<br/>FastSqrt"]
    NvvmOption --> FastDiv["-prec-div=0<br/>FastDiv"]
    NvvmOption --> NoFmaContraction["-fma=0<br/>NoFmaContraction"]
```

### Option Details

| Option | libnvvm Flag | Description | Default |
|--------|--------------|-------------|---------|
| `GenDebugInfo` | `-g` | Generate full debug info (requires opt-level 0) | Off |
| `GenLineInfo` | `-generate-line-info` | Generate line number info only | Off |
| `NoOpts` | `-opt=0` | Disable all optimizations | Off (opt=3) |
| `Arch(NvvmArch)` | `-arch=compute_XX` | Target compute capability | Varies |
| `Ftz` | `-ftz=1` | Flush denormals to zero for fp32 | Off |
| `FastSqrt` | `-prec-sqrt=0` | Fast sqrt approximation for fp32 | Off |
| `FastDiv` | `-prec-div=0` | Fast division approximation for fp32 | Off |
| `NoFmaContraction` | `-fma=0` | Disable FMA contraction | Off (enabled) |

**Sources**: [crates/nvvm/src/lib.rs:145-181]()

### Debug Information

Two levels of debug information are supported:

**Line Tables** (`GenLineInfo`):
- Generates line number mappings between PTX and source.
- Compatible with any optimization level.
- Used when `DebugInfo::LineTables` is set in `CudaBuilder` [crates/cuda_builder/src/lib.rs:48]().

**Full Debug Info** (`GenDebugInfo`):
- Generates complete DWARF debug metadata.
- Currently unimplemented in `CudaBuilder` because it causes segfaults in LLVM or libnvvm [crates/cuda_builder/src/lib.rs:39-41]().

**Sources**: [crates/cuda_builder/src/lib.rs:36-52]()

## Architecture Selection

The `NvvmArch` enum specifies the target GPU compute capability. This affects both PTX generation and conditional compilation features.

### Architecture Suffixes (CUDA 12.9+)

| Suffix | Example | Forward Compatibility | Use Case |
|--------|---------|----------------------|----------|
| **None** | `Compute70` | All future GPUs | General compatibility (default) |
| **`f`** | `Compute100f` | Same major version family | Family-specific features |
| **`a`** | `Compute100a` | Exact architecture only | Architecture-specific features (Tensor Cores) |

**Sources**: [crates/cuda_builder/src/lib.rs:96-108](), [guide/src/guide/compute_capabilities.md:56-143]()

### NvvmArch API

The `NvvmArch` enum provides several utility methods:

- `capability_value()` [crates/nvvm/src/lib.rs:347-383]() - Returns numeric value (e.g., 70 for Compute70).
- `target_feature()` [crates/nvvm/src/lib.rs:395-431]() - Returns the feature string (e.g., `"compute_70"`).
- `all_target_features()` [crates/nvvm/src/lib.rs:451-500]() - Returns all enabled target features based on forward-compatibility rules.
- `is_base_variant()`, `is_family_variant()`, `is_architecture_variant()` [crates/nvvm/src/lib.rs:509-528]().

**Sources**: [crates/nvvm/src/lib.rs:289-589]()

## Error Handling

### NvvmError

The `NvvmError` enum covers error cases returned by `libnvvm` [crates/nvvm/src/lib.rs:69-86](). It implements `Display` by calling `nvvmGetErrorString()` [crates/nvvm/src/lib.rs:88-95]().

### Compiler Log Retrieval

When verification or compilation fails, detailed diagnostics are available through the compiler log. The `compiler_log()` method returns an `Option<String>`, stripping the trailing null byte [crates/nvvm/src/lib.rs:679-692]().

### Codegen Error Handling

The codegen backend uses `CodegenErr` to wrap `NvvmError` and `std::io::Error` [crates/rustc_codegen_nvvm/src/nvvm.rs:20-44](). It performs a fatal check to ensure `libnvvm` version is at least 2.0 (CUDA 12.0) [crates/rustc_codegen_nvvm/src/nvvm.rs:86-89]().

## Integration with Codegen Backend

The `rustc_codegen_nvvm` backend uses `NvvmProgram` as the final stage of code generation.

### Codegen to PTX Flow

```mermaid
graph TB
    BitcodeModules["modules: Vec&lt;Vec&lt;u8&gt;&gt;"]
    Merge["merge_llvm_modules()"]
    Passes["internalize_pass()<br/>dce_pass()"]
    Metadata["Add nvvmir.version metadata"]
    NvvmProg["NvvmProgram::new()"]
    AddModules["add_module(merged)<br/>add_lazy_module(libdevice)<br/>add_lazy_module(libintrinsics)"]
    Verify["prog.verify()"]
    Compile["prog.compile()"]
    
    BitcodeModules --> Merge
    Merge --> Passes
    Passes --> Metadata
    Metadata --> NvvmProg
    NvvmProg --> AddModules
    AddModules --> Verify
    Verify --> Compile
```

**Sources**: [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179]()

### NVVM Metadata Injection

Before compiling, the codegen injects version metadata required by libnvvm [crates/rustc_codegen_nvvm/src/nvvm.rs:103-115](). This node includes the IR version and debug metadata version to prevent version mismatch errors [crates/rustc_codegen_nvvm/src/nvvm.rs:105-106]().

### LibDevice and LibIntrinsics

- **libdevice**: NVIDIA's math library, provided as `LIBDEVICE_BITCODE` [crates/nvvm/src/lib.rs:14]().
- **libintrinsics**: Custom bitcode containing emulated operations like `i128`, included via `NVVM_LIBINTRINSICS_BC_PATH` [crates/rustc_codegen_nvvm/src/nvvm.rs:18]().

Both are added as lazy modules [crates/rustc_codegen_nvvm/src/nvvm.rs:130-131]().

**Sources**: [crates/rustc_codegen_nvvm/src/nvvm.rs:18-131]()

---

# Page: Build Scripts

# Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_builder/src/lib.rs](crates/cuda_builder/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/back.rs](crates/rustc_codegen_nvvm/src/back.rs)
- [crates/rustc_codegen_nvvm/src/link.rs](crates/rustc_codegen_nvvm/src/link.rs)
- [crates/rustc_codegen_nvvm/src/nvvm.rs](crates/rustc_codegen_nvvm/src/nvvm.rs)
- [examples/vecadd/Cargo.toml](examples/vecadd/Cargo.toml)
- [examples/vecadd/build.rs](examples/vecadd/build.rs)
- [examples/vecadd/src/main.rs](examples/vecadd/src/main.rs)
- [samples/introduction/matmul/build.rs](samples/introduction/matmul/build.rs)

</details>



## Purpose and Scope

This page explains how to write `build.rs` scripts that compile CUDA kernels using `CudaBuilder`. It covers the build script lifecycle, backend discovery mechanisms, and integration with Cargo's build system. For details on configuring compilation options, see [CudaBuilder API](4.1). For information about the PTX compilation process, see [NvvmProgram and PTX Compilation](4.2).

## Build Script Fundamentals

Build scripts in rust-cuda serve to compile GPU kernel crates at build time using the `rustc_codegen_nvvm` backend. The typical workflow involves:

1. Creating a `CudaBuilder` instance pointing to a kernel crate.
2. Configuring compilation options (architecture, optimizations, etc.).
3. Invoking the build process, which produces a PTX file.
4. Making the PTX file available to the host application.

A minimal build script requires only basic configuration:

```rust
use cuda_builder::CudaBuilder;

fn main() {
    CudaBuilder::new("kernels")
        .build()
        .unwrap();
}
```

This compiles the `kernels` crate directory relative to the current manifest directory and places the resulting PTX file in `$OUT_DIR`.

**Sources:** [crates/cuda_builder/src/lib.rs:59-61](), [examples/vecadd/build.rs:24-35]()

## CudaBuilder Workflow

The following diagram illustrates the complete build script execution flow and how the `CudaBuilder` struct orchestrates the compilation:

**Build Execution Flow**
```mermaid
graph TB
    BuildScript["build.rs execution"]
    CreateBuilder["CudaBuilder::new(path)"]
    ConfigureOptions["Configure options<br/>.arch(), .release(), etc."]
    InvokeBuild["builder.build()"]
    
    subgraph "Backend Discovery"
        SearchArtifact["search_backend_artifact()"]
        SearchLibPath["find_in_library_path()"]
        BuildBackend["build_backend_and_find()"]
    end
    
    subgraph "Rustc Invocation"
        FindBackend["find_rustc_codegen_nvvm()"]
        PrepareFlags["Prepare RUSTFLAGS<br/>-Zcodegen-backend=<br/>-Zcrate-attr=no_std<br/>etc."]
        InvokeRustc["invoke_rustc()"]
        CargoExec["cargo build<br/>--target nvptx64-nvidia-cuda<br/>-Zbuild-std=core,alloc"]
    end
    
    subgraph "Output"
        ParseOutput["Parse JSON output<br/>get_last_artifact()"]
        PTXFile["PTX file in $OUT_DIR"]
        OptionalCopy["Optional copy_to path"]
    end
    
    BuildScript --> CreateBuilder
    CreateBuilder --> ConfigureOptions
    ConfigureOptions --> InvokeBuild
    InvokeBuild --> FindBackend
    
    FindBackend --> SearchArtifact
    SearchArtifact -->|Not Found| SearchLibPath
    SearchLibPath -->|Not Found| BuildBackend
    SearchArtifact -->|Found| PrepareFlags
    SearchLibPath -->|Found| PrepareFlags
    BuildBackend -->|Found| PrepareFlags
    
    PrepareFlags --> InvokeRustc
    InvokeRustc --> CargoExec
    CargoExec --> ParseOutput
    ParseOutput --> PTXFile
    PTXFile --> OptionalCopy
```

**Sources:** [crates/cuda_builder/src/lib.rs:376-385](), [crates/cuda_builder/src/lib.rs:715-849]()

## Backend Discovery Mechanism

`CudaBuilder` must locate the `rustc_codegen_nvvm` dynamic library before compilation. The discovery process follows a multi-stage strategy to ensure it works both in local development and in user projects.

**Discovery Logic**
```mermaid
graph TD
    Start["find_rustc_codegen_nvvm()"]
    
    Stage1["Stage 1: search_backend_artifact()"]
    CheckDepOut["Check DEP_RUSTC_CODEGEN_NVVM_OUT_DIR"]
    CheckWorkspace["Check workspace target/<br/>profiles: debug, release"]
    CheckCustom["Check target/cuda-builder-codegen/"]
    
    Stage2["Stage 2: find_in_library_path()"]
    CheckDylibPath["Check PATH/LD_LIBRARY_PATH/<br/>DYLD_FALLBACK_LIBRARY_PATH"]
    
    Stage3["Stage 3: build_backend_and_find()"]
    FindWorkspace["Find workspace root<br/>via CARGO_WORKSPACE_DIR"]
    BuildCodegen["cargo build -p rustc_codegen_nvvm<br/>--target-dir target/cuda-builder-codegen"]
    RetrySearch["Retry search_backend_artifact()"]
    
    Found["Backend found:<br/>librustc_codegen_nvvm.so/.dylib/.dll"]
    Panic["Panic: Could not find backend"]
    
    Start --> Stage1
    Stage1 --> CheckDepOut
    Stage1 --> CheckWorkspace
    Stage1 --> CheckCustom
    
    CheckDepOut -->|Found| Found
    CheckWorkspace -->|Found| Found
    CheckCustom -->|Found| Found
    
    CheckDepOut -->|Not Found| Stage2
    CheckWorkspace -->|Not Found| Stage2
    CheckCustom -->|Not Found| Stage2
    
    Stage2 --> CheckDylibPath
    CheckDylibPath -->|Found| Found
    CheckDylibPath -->|Not Found| Stage3
    
    Stage3 --> FindWorkspace
    FindWorkspace -->|Found| BuildCodegen
    FindWorkspace -->|Not Found| Panic
    BuildCodegen --> RetrySearch
    RetrySearch -->|Found| Found
    RetrySearch -->|Not Found| Panic
```

The backend discovery searches multiple locations in order:

| Stage | Method | Locations Searched |
|-------|--------|-------------------|
| 1 | `search_backend_artifact()` | `$DEP_RUSTC_CODEGEN_NVVM_OUT_DIR`, `target/$TARGET/$PROFILE`, `target/$PROFILE`, `target/cuda-builder-codegen/$PROFILE` |
| 2 | `find_in_library_path()` | System library path (`$PATH`, `$LD_LIBRARY_PATH`, `$DYLD_FALLBACK_LIBRARY_PATH`) |
| 3 | `build_backend_and_find()` | Builds backend if in workspace, searches again |

**Sources:** [crates/cuda_builder/src/lib.rs:414-432](), [crates/cuda_builder/src/lib.rs:515-565](), [crates/cuda_builder/src/lib.rs:567-587]()

## Rustc Invocation Details

When `CudaBuilder` invokes the compiler, it constructs a specialized command line that redirects compilation through the NVVM backend using `CARGO_ENCODED_RUSTFLAGS`.

**Compiler Flag Generation**
```mermaid
graph LR
    subgraph "Rustflags Generation"
        Backend["-Zcodegen-backend=<br/>$backend_path"]
        CrateAttr["-Zcrate-attr=<br/>feature(register_tool)<br/>register_tool(nvvm_internal)<br/>no_std"]
        Saturating["-Zsaturating_float_casts=false"]
        LLVMArgs["-Cllvm-args=<br/>-arch=compute_XX<br/>-ftz=1<br/>etc."]
        DebugInfo["-Cdebuginfo=1"]
    end
    
    subgraph "Cargo Invocation"
        BuildStd["-Zbuild-std=core,alloc"]
        Target["--target nvptx64-nvidia-cuda"]
        Profile["--release (if configured)"]
        PanicAbort["-Zbuild-std-features=<br/>panic_immediate_abort"]
    end
    
    subgraph "Environment"
        EncodedFlags["CARGO_ENCODED_RUSTFLAGS"]
        CudaArch["CUDA_ARCH=XX"]
        TargetDir["--target-dir<br/>(avoid deadlock)"]
    end
    
    Backend --> EncodedFlags
    CrateAttr --> EncodedFlags
    Saturating --> EncodedFlags
    LLVMArgs --> EncodedFlags
    DebugInfo --> EncodedFlags
```

The flags serve specific purposes:

| Flag | Purpose |
|------|---------|
| `-Zcodegen-backend` | Redirects compilation to `rustc_codegen_nvvm` [crates/cuda_builder/src/lib.rs:722-724]() |
| `-Zcrate-attr=no_std` | Ensures kernel crate is `#![no_std]` [crates/cuda_builder/src/lib.rs:732-734]() |
| `-Zcrate-attr=register_tool(nvvm_internal)` | Enables internal tool attributes [crates/cuda_builder/src/lib.rs:726-731]() |
| `-Zbuild-std=core,alloc` | Rebuilds std libs for `nvptx64-nvidia-cuda` [crates/cuda_builder/src/lib.rs:786-786]() |
| `-Cllvm-args` | Passes NVVM options (arch, ftz, etc.) to the backend [crates/cuda_builder/src/lib.rs:756-778]() |
| `-Zbuild-std-features=panic_immediate_abort` | Removes panic machinery for device code [crates/cuda_builder/src/lib.rs:787-789]() |

**Sources:** [crates/cuda_builder/src/lib.rs:722-778](), [crates/cuda_builder/src/lib.rs:780-826]()

## Cargo Integration and Output Handling

Build scripts integrate with Cargo through standard output instructions and environment variables.

### Rerun Conditions
Build scripts should specify when they need to re-execute to avoid stale PTX artifacts:
```rust
println!("cargo::rerun-if-changed=build.rs");
println!("cargo::rerun-if-changed=kernels");
println!("cargo::rerun-if-env-changed=RUST_CUDA_EMIT_LLVM_IR");
```
**Sources:** [examples/vecadd/build.rs:13-16]()

### Output Handling
The PTX file is generated in `$OUT_DIR` by default. `CudaBuilder` parses Cargo's JSON output to locate the generated PTX file via `get_last_artifact()`:
1. It filters Cargo messages for `reason = "compiler-artifact"`.
2. It extracts the path to files ending in `.ptx`.
3. It optionally copies this file to a user-specified path via `.copy_to()`.

**Sources:** [crates/cuda_builder/src/lib.rs:852-882](), [crates/cuda_builder/src/lib.rs:65-66]()

## Common Build Script Patterns

### Basic Example (VecAdd)
The standard pattern used in project examples:
```rust
fn main() {
    let out_path = path::PathBuf::from(env::var("OUT_DIR").unwrap());
    let manifest_dir = path::PathBuf::from(env::var("CARGO_MANIFEST_DIR").unwrap());

    let mut builder = CudaBuilder::new(manifest_dir.join("kernels"));
    builder = builder.copy_to(out_path.join("kernels.ptx"));
    
    // Optional IR dumping for debugging
    if env::var_os("RUST_CUDA_EMIT_LLVM_IR").is_some() {
        builder = builder.emit_llvm_ir(true);
    }

    builder.build().unwrap();
}
```
**Sources:** [examples/vecadd/build.rs:18-35]()

### Host-Side PTX Inclusion
Once the build script finishes, the host code typically includes the PTX using `include_str!`:
```rust
static PTX: &str = include_str!(concat!(env!("OUT_DIR"), "/kernels.ptx"));
```
**Sources:** [examples/vecadd/src/main.rs:13-13]()

## Library Path Management

`CudaBuilder` manages library paths to ensure the backend and its dependencies (like `libnvvm`) are accessible during compilation. It collects directories via `backend_library_dirs()` and prepends them to the environment's library path (`LD_LIBRARY_PATH`, `PATH`, etc.) before spawning the Cargo process.

**Sources:** [crates/cuda_builder/src/lib.rs:628-671](), [crates/cuda_builder/src/lib.rs:679-713]()

## Target Directory Isolation

To prevent deadlocks when a build script triggers another Cargo build (nested compilation), `CudaBuilder` uses a separate target directory (`cuda-builder`) if it detects it is running inside a parent Cargo process.

**Sources:** [crates/cuda_builder/src/lib.rs:807-826]()

## Error Handling

`CudaBuilder` provides specific error variants for common failure modes:

| Error Variant | Cause |
|---------------|-------|
| `CratePathDoesntExist` | The provided path to the kernel crate is invalid. |
| `BuildFailed` | The `cargo build` command for the kernel crate returned a non-zero exit code. |
| `FailedToCopyPtxFile` | The builder could not copy the final PTX to the destination specified in `copy_to`. |

**Sources:** [crates/cuda_builder/src/lib.rs:13-33]()

---

# Page: Compute Capabilities and Target Features

# Compute Capabilities and Target Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nvvm/src/lib.rs](crates/nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/libintrinsics.bc](crates/rustc_codegen_nvvm/libintrinsics.bc)
- [crates/rustc_codegen_nvvm/libintrinsics.ll](crates/rustc_codegen_nvvm/libintrinsics.ll)
- [crates/rustc_codegen_nvvm/src/allocator.rs](crates/rustc_codegen_nvvm/src/allocator.rs)
- [crates/rustc_codegen_nvvm/src/const_ty.rs](crates/rustc_codegen_nvvm/src/const_ty.rs)
- [crates/rustc_codegen_nvvm/src/context.rs](crates/rustc_codegen_nvvm/src/context.rs)
- [crates/rustc_codegen_nvvm/src/init.rs](crates/rustc_codegen_nvvm/src/init.rs)
- [crates/rustc_codegen_nvvm/src/lib.rs](crates/rustc_codegen_nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/mono_item.rs](crates/rustc_codegen_nvvm/src/mono_item.rs)
- [crates/rustc_codegen_nvvm/src/target.rs](crates/rustc_codegen_nvvm/src/target.rs)
- [crates/rustc_codegen_nvvm/src/ty.rs](crates/rustc_codegen_nvvm/src/ty.rs)
- [guide/src/guide/compute_capabilities.md](guide/src/guide/compute_capabilities.md)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/compiletests/Cargo.toml](tests/compiletests/Cargo.toml)
- [tests/compiletests/README.md](tests/compiletests/README.md)
- [tests/compiletests/src/main.rs](tests/compiletests/src/main.rs)
- [tests/compiletests/ui/lang/compile_fail.stderr](tests/compiletests/ui/lang/compile_fail.stderr)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



This document explains how CUDA compute capabilities are represented in the Rust-CUDA codebase, how they map to Rust target features, and how the codegen synthesizes these features to enable conditional compilation based on GPU architecture requirements.

For practical usage examples and build configuration, see [CudaBuilder API](#4.1). For information about writing device-side code that uses these features, see [Device-Side Programming](#5).

---

## Overview of Compute Capabilities

CUDA compute capabilities are version numbers (e.g., 3.5, 6.1, 7.0, 10.0) that identify the features and instruction sets available on different GPU hardware generations. In Rust-CUDA, these are represented by the `NvvmArch` enum in the `nvvm` crate, which corresponds to CUDA's virtual architectures used for PTX generation.

```mermaid
graph TB
    subgraph "Build Configuration"
        Builder["CudaBuilder::arch()"]
        ArchField["CudaBuilder.arch: NvvmArch"]
    end
    
    subgraph "NvvmArch Enum"
        BaseVariants["Base Variants<br/>Compute35, Compute61, Compute70, etc."]
        FamilyVariants["Family Variants (f)<br/>Compute100f, Compute101f, etc."]
        ArchVariants["Architecture Variants (a)<br/>Compute90a, Compute100a, etc."]
    end
    
    subgraph "Codegen Processing"
        NvvmOption["NvvmOption::Arch(arch)"]
        LLVMArgs["-Cllvm-args=-arch=compute_XX"]
        TargetFeatures["Target Features Synthesis"]
    end
    
    subgraph "Generated Features"
        Features["#[cfg(target_feature = 'compute_XX')]"]
        Compilation["Conditional Compilation"]
    end
    
    Builder --> ArchField
    ArchField --> BaseVariants
    ArchField --> FamilyVariants
    ArchField --> ArchVariants
    
    BaseVariants --> NvvmOption
    FamilyVariants --> NvvmOption
    ArchVariants --> NvvmOption
    
    NvvmOption --> LLVMArgs
    LLVMArgs --> TargetFeatures
    TargetFeatures --> Features
    Features --> Compilation
```

**Sources:**
- [crates/nvvm/src/lib.rs:289-324]()
- [guide/src/guide/compute_capabilities.md:22-30]()

---

## NvvmArch Enum and Architecture Types

The `NvvmArch` enum defines all supported compute capabilities as variants. Starting with CUDA 12.9, NVIDIA introduced architecture suffixes that affect forward compatibility and feature availability [guide/src/guide/compute_capabilities.md:56-57]().

### Architecture Variant Types

| Variant Type | Suffix | Example | Purpose |
|--------------|--------|---------|---------|
| **Base** | None | `Compute70` | Maximum forward compatibility across all future GPUs [guide/src/guide/compute_capabilities.md:59-65]() |
| **Family** | `f` | `Compute101f` | Features for same major version family (e.g., 10.x) [guide/src/guide/compute_capabilities.md:82-91]() |
| **Architecture** | `a` | `Compute100a` | Architecture-specific features (Tensor Cores), exact GPU only [guide/src/guide/compute_capabilities.md:111-121]() |

```mermaid
graph LR
    subgraph "NvvmArch Methods"
        CapValue["capability_value()<br/>Returns: u32"]
        MajorVer["major_version()<br/>Returns: u32"]
        MinorVer["minor_version()<br/>Returns: u32"]
        TargetFeat["target_feature()<br/>Returns: String"]
        AllFeats["all_target_features()<br/>Returns: Vec&lt;NvvmArch&gt;"]
    end
    
    subgraph "Variant Checks"
        IsBase["is_base_variant()"]
        IsFamily["is_family_variant()"]
        IsArch["is_architecture_variant()"]
    end
    
    subgraph "Example: Compute101f"
        Ex1["capability_value() = 101"]
        Ex2["major_version() = 10"]
        Ex3["minor_version() = 1"]
        Ex4["target_feature() = 'compute_101f'"]
        Ex5["is_family_variant() = true"]
    end
    
    CapValue -.-> Ex1
    MajorVer -.-> Ex2
    MinorVer -.-> Ex3
    TargetFeat -.-> Ex4
    IsFamily -.-> Ex5
```

**Sources:**
- [crates/nvvm/src/lib.rs:346-431]()
- [crates/nvvm/src/lib.rs:509-571]()

### Key Methods on NvvmArch

The `NvvmArch` enum provides several methods for querying architecture properties:

- **`capability_value()`**: Returns the numeric capability (e.g., 61 for `Compute61`) [crates/nvvm/src/lib.rs:346-377]().
- **`major_version()` / `minor_version()`**: Extract version components [crates/nvvm/src/lib.rs:379-412]().
- **`target_feature()`**: Returns the feature string (e.g., "compute_61") [crates/nvvm/src/lib.rs:414-431]().
- **`all_target_features()`**: Returns all enabled target features for this architecture as a vector of `NvvmArch` [crates/nvvm/src/lib.rs:451-500]().
- **`is_base_variant()` / `is_family_variant()` / `is_architecture_variant()`**: Check variant type [crates/nvvm/src/lib.rs:509-545]().

---

## Target Feature Synthesis

The `NvvmCodegenBackend` automatically synthesizes Rust target features based on the selected `NvvmArch` during the compilation process. This logic is implemented in the `provide` method of the backend [crates/rustc_codegen_nvvm/src/lib.rs:135-155]().

### Target Feature Generation Logic

```mermaid
graph TB
    Start["NvvmCodegenBackend::provide"]
    GetArgs["context::CodegenArgs::from_session"]
    FindArch["Find NvvmOption::Arch(arch)"]
    
    subgraph "Synthesis Logic in NvvmArch::all_target_features"
        BaseLogic["Base Variant:<br/>Enable all base variants<br/>with capability ≤ self"]
        FamilyLogic["Family Variant (f):<br/>Enable base variants same major,<br/>minor ≥ self + self"]
        ArchLogic["Architecture Variant (a):<br/>Enable all base ≤ self<br/>+ family same major, minor ≤ self<br/>+ self"]
    end
    
    MapStrings["Map to Strings (e.g., 'compute_70')"]
    Register["Register in global_backend_features"]
    
    Start --> GetArgs
    GetArgs --> FindArch
    FindArch --> BaseLogic
    FindArch --> FamilyLogic
    FindArch --> ArchLogic
    
    BaseLogic --> MapStrings
    FamilyLogic --> MapStrings
    ArchLogic --> MapStrings
    
    MapStrings --> Register
```

**Sources:**
- [crates/rustc_codegen_nvvm/src/lib.rs:135-155]()
- [crates/nvvm/src/lib.rs:451-500]()

### Target Feature Table by Variant Type

The synthesis logic implements NVIDIA's PTX compatibility rules:

| Building for | Base Features Enabled | Family Features Enabled | Architecture Features Enabled |
|--------------|----------------------|------------------------|------------------------------|
| `Compute70` (base) | All base ≤ 7.0 (`compute_35` to `compute_70`) | None | None |
| `Compute101f` (family) | Base variants same major, minor ≥ 1 (`compute_101`, `compute_103`) | `compute_101f` | None |
| `Compute100a` (arch) | All base ≤ 10.0 | `compute_100f` | `compute_100a` |

**Sources:**
- [crates/nvvm/src/lib.rs:451-500]()
- [guide/src/guide/compute_capabilities.md:67-143]()

---

## Using Target Features in Conditional Compilation

Target features are made available to device code through Rust's `#[cfg(target_feature = "...")]` attribute. This enables writing architecture-specific code paths that are validated at compile time.

### Common Conditional Compilation Patterns

| Pattern | Code Snippet | Use Case |
|---------|--------------|----------|
| **Minimum capability** | `#[cfg(target_feature = "compute_60")]` | Features like `f64` atomics [guide/src/guide/compute_capabilities.md:171-177]() |
| **Exact capability** | `#[cfg(all(target_feature = "compute_61", not(target_feature = "compute_62")))]` | Features unique to one version [guide/src/guide/compute_capabilities.md:181-187]() |
| **Up to maximum** | `#[cfg(not(target_feature = "compute_61"))]` | Fallback for older hardware [guide/src/guide/compute_capabilities.md:191-197]() |
| **Architecture Range**| `#[cfg(all(target_feature = "compute_60", not(target_feature = "compute_80")))]` | Targeting specific GPU families [guide/src/guide/compute_capabilities.md:201-205]() |

**Sources:**
- [guide/src/guide/compute_capabilities.md:165-208]()
- [crates/rustc_codegen_nvvm/src/lib.rs:131-134]()

---

## Integration with the Build System

The `NvvmCodegenBackend` integrates with `rustc` by providing a query for `global_backend_features`.

### Implementation Flow

1. **Initialization**: The backend is initialized via `__rustc_codegen_backend` [crates/rustc_codegen_nvvm/src/lib.rs:85-97]().
2. **Feature Query**: `rustc` calls the `global_backend_features` provider [crates/rustc_codegen_nvvm/src/lib.rs:135]().
3. **Option Parsing**: The backend parses `CodegenArgs` from the session to find the `-arch` flag passed via `-C llvm-args` [crates/rustc_codegen_nvvm/src/lib.rs:139-142]().
4. **Synthesis**: It calls `arch.all_target_features()` to get the full list of implied capabilities [crates/rustc_codegen_nvvm/src/lib.rs:146]().
5. **Registration**: These features are returned to `rustc`, making them available for `cfg` evaluation in the crate being compiled [crates/rustc_codegen_nvvm/src/lib.rs:154]().

### Testing Architecture Features

The `compiletests` framework validates this behavior by running UI tests across multiple target architectures. It uses the `target_arch` flag to specify which capabilities to test [tests/compiletests/src/main.rs:15-19]().

```mermaid
graph LR
    subgraph "compiletest Runner"
        Opt["Opt.target_arch"]
        BuildDeps["build_deps(arch)"]
        RustcFlags["test_rustc_flags(arch)"]
    end
    
    subgraph "Rustc Invocation"
        Cmd["rustc --target nvptx64..."]
        LLVMArg["-C llvm-args=-arch=compute_XX"]
    end
    
    Opt --> BuildDeps
    Opt --> RustcFlags
    RustcFlags --> Cmd
    Cmd --> LLVMArg
```

**Sources:**
- [tests/compiletests/src/main.rs:141-165]()
- [tests/compiletests/src/main.rs:100-130]()

---

## Runtime Behavior and JIT

Rust-CUDA generates PTX (Parallel Thread Execution) code. The `NvvmArch` selected during compilation determines the virtual architecture of this PTX [guide/src/guide/compute_capabilities.md:28-29]().

1. **Virtual Architecture**: Defined by `compute_XX`, determines the PTX instruction set.
2. **Real Architecture**: Defined by `sm_XX`, represents the actual hardware.
3. **JIT Compilation**: The CUDA driver JIT-compiles PTX to SASS (native instructions) at runtime. The driver ensures that the hardware (`sm_XX`) supports the features requested by the PTX virtual architecture (`compute_XX`).

**Sources:**
- [guide/src/guide/compute_capabilities.md:20-30]()
- [crates/nvvm/src/lib.rs:152-153]()

---

# Page: Device-Side Programming

# Device-Side Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/CHANGELOG.md](crates/cuda_std/CHANGELOG.md)
- [crates/cuda_std/src/atomic.rs](crates/cuda_std/src/atomic.rs)
- [crates/cuda_std/src/atomic/intrinsics.rs](crates/cuda_std/src/atomic/intrinsics.rs)
- [crates/cuda_std/src/atomic/mid.rs](crates/cuda_std/src/atomic/mid.rs)
- [crates/cuda_std/src/lib.rs](crates/cuda_std/src/lib.rs)
- [crates/cuda_std/src/shared.rs](crates/cuda_std/src/shared.rs)
- [crates/cuda_std/src/thread.rs](crates/cuda_std/src/thread.rs)
- [crates/cuda_std_macros/src/lib.rs](crates/cuda_std_macros/src/lib.rs)
- [crates/gpu_rand/src/lib.rs](crates/gpu_rand/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/attributes.rs](crates/rustc_codegen_nvvm/src/attributes.rs)
- [tests/compiletests/ui/shared/shared_memory.rs](tests/compiletests/ui/shared/shared_memory.rs)

</details>



This page provides an overview of writing GPU kernel code using the `cuda_std` library, which serves as the standard library for CUDA device code in Rust. It covers the structure of `cuda_std`, its module organization, the device execution model, and the distinctions between device-side and host-side code.

For detailed information on specific aspects of device programming, see:
- [cuda_std Library Overview](#5.1) - Detailed structure and API reference
- [Kernel Development](#5.2) - Using the `#[kernel]` macro and kernel function requirements
- [Shared Memory](#5.3) - Static and dynamic shared memory allocation
- [Warp-Level Operations](#5.4) - Warp shuffles, votes, and reductions
- [Atomic Operations](#5.5) - GPU atomic operations and memory ordering
- [Device-Side Macros](#5.6) - `#[gpu_only]`, `#[address_space]`, and other procedural macros

For host-side programming (launching kernels, managing memory, etc.), see [Host-Side Programming](#6).

## Purpose and Scope

The `cuda_std` crate provides device-side abstractions for writing GPU kernels that execute on NVIDIA GPUs. It is analogous to Rust's `std` library but designed specifically for the GPU execution environment. The library:

- Requires the `rustc_codegen_nvvm` backend for compilation to PTX [crates/cuda_std/src/lib.rs:4-7]()
- Only functions on `nvptx64` targets [crates/cuda_std/src/lib.rs:8-9]()
- Provides thread/block intrinsics, synchronization primitives, warp operations, and memory management
- Builds on non-NVPTX targets but functions will panic or produce linker errors if called [crates/cuda_std/src/lib.rs:6-7]()

The library will produce errors if used with the LLVM PTX backend, as it relies on external functions and attributes specific to the NVVM backend [crates/cuda_std/src/lib.rs:11-12]().

**Sources:** [crates/cuda_std/src/lib.rs:1-23]()

## Library Architecture

The `cuda_std` crate is organized into modules that mirror common GPU programming patterns. The overall structure follows Rust's standard library organization where different concepts are separated into their own modules [crates/cuda_std/src/lib.rs:14-17]().

### Module Organization

```mermaid
graph TB
    subgraph "cuda_std Crate Structure"
        Root["cuda_std::lib"]
        Prelude["prelude"]
        
        Thread["thread"]
        Warp["warp"]
        Shared["shared"]
        Atomic["atomic"]
        
        Mem["mem"]
        Ptr["ptr"]
        Float["float"]
        
        Intrinsics["intrinsics"]
        IO["io"]
        Misc["misc"]
        
        Macros["cuda_std_macros"]
        KernelMacro["#[kernel]"]
        GpuOnly["#[gpu_only]"]
        AddrSpace["#[address_space]"]
        ExternVisible["#[externally_visible]"]
    end
    
    Root --> Prelude
    Root --> Thread
    Root --> Warp
    Root --> Shared
    Root --> Atomic
    Root --> Mem
    Root --> Ptr
    Root --> Float
    Root --> Intrinsics
    Root --> IO
    Root --> Misc
    
    Root --> Macros
    Macros --> KernelMacro
    Macros --> GpuOnly
    Macros --> AddrSpace
    Macros --> ExternVisible
    
    Prelude -.-> Thread
    Prelude -.-> KernelMacro
```

**Module Descriptions:**

| Module | Purpose | Key Types/Functions |
|--------|---------|---------------------|
| `thread` | Thread and block indexing, synchronization | `thread_idx()`, `block_idx()`, `sync_threads()` |
| `warp` | Warp-level primitives | `shuffle()`, `vote()`, `reduce()`, `match_any()` |
| `shared` | Shared memory allocation | `dynamic_shared_mem()` |
| `atomic` | Atomic operations | Address-space aware atomics (e.g., `AtomicF32`) |
| `mem` | Memory utilities | Device memory operations |
| `ptr` | Pointer utilities | Address space predicates and conversions |
| `float` | Floating-point operations | `GpuFloat` trait, math intrinsics |
| `intrinsics` | Low-level GPU intrinsics | Direct hardware access |
| `io` | Formatted output | `print!`, `println!` macros |

**Sources:** [crates/cuda_std/src/lib.rs:37-76](), [crates/cuda_std/CHANGELOG.md:1-33]()

### Prelude Module

The `cuda_std::prelude` module provides commonly-used imports to simplify kernel code. It includes:

- The `kernel` macro for marking GPU kernel functions
- The `thread` module for thread/block operations
- Assertion macros (`assert_eq!`, `assert_ne!`)
- Formatted output macros (`print!`, `println!`)
- Common allocation types from `alloc` (`Box`, `Vec`, `String`, etc.)

This allows typical kernel code to import the prelude with `use cuda_std::prelude::*;` rather than importing individual items [crates/cuda_std/src/lib.rs:63-76]().

**Sources:** [crates/cuda_std/src/lib.rs:63-76]()

## Device vs Host Code Separation

Device-side code compiled with `cuda_std` must be clearly distinguished from host-side code. The library uses target-specific compilation to ensure device code only compiles for NVPTX targets.

### Target Architecture Gating

```mermaid
graph LR
    subgraph "Compilation Targets"
        NVPTX["nvptx64 target"]
        HostTarget["x86_64/aarch64/etc"]
    end
    
    subgraph "Code Paths"
        DeviceImpl["Device Implementation"]
        HostPanic["Host Panic Stub"]
    end
    
    subgraph "Attributes"
        CfgNvptx["#[cfg(target_arch=\"nvptx64\")]"]
        CfgNotNvptx["#[cfg(not(target_arch=\"nvptx64\"))]"]
        GpuOnlyMacro["#[gpu_only]"]
        KernelMacro2["#[kernel]"]
    end
    
    NVPTX --> CfgNvptx
    HostTarget --> CfgNotNvptx
    
    CfgNvptx --> DeviceImpl
    CfgNotNvptx --> HostPanic
    
    GpuOnlyMacro --> CfgNvptx
    GpuOnlyMacro --> CfgNotNvptx
    
    KernelMacro2 -.-> CfgNvptx
```

The `#[gpu_only]` macro creates two versions of a function:
- **NVPTX version**: Compiles the actual implementation for GPU execution [crates/cuda_std_macros/src/lib.rs:102-105]()
- **Host version**: Generates a stub that panics with a descriptive error message [crates/cuda_std_macros/src/lib.rs:96-100]()

This pattern allows device functions to be analyzed by IDEs and type-checked on host platforms while preventing accidental execution on the CPU [crates/cuda_std_macros/src/lib.rs:77-109]().

**Sources:** [crates/cuda_std_macros/src/lib.rs:77-109](), [crates/cuda_std/src/lib.rs:8-9]()

## Kernel Functions

GPU kernels are functions marked with the `#[kernel]` attribute macro. These functions serve as entry points for GPU execution and have specific requirements enforced by the macro.

### Kernel Requirements

The `#[kernel]` macro enforces the following constraints:

1. **Must be `unsafe`**: All kernels must be marked `unsafe` [crates/cuda_std_macros/src/lib.rs:61-67]()
2. **No return value**: Kernels cannot return values (must return `()`) [crates/cuda_std_macros/src/lib.rs:52-59]()
3. **Copy parameters**: All parameters must implement `Copy` [crates/cuda_std_macros/src/lib.rs:34-50]()
4. **No methods**: Kernels cannot be struct methods [crates/cuda_std_macros/src/lib.rs:41-43]()
5. **`extern "C"` ABI**: The macro enforces C calling convention [crates/cuda_std_macros/src/lib.rs:32]()
6. **`#[no_mangle]`**: Kernel names are not mangled [crates/cuda_std_macros/src/lib.rs:26-27]()

### Kernel Attribute Processing

```mermaid
graph TB
    UserKernel["User writes<br/>#[kernel]<br/>unsafe fn my_kernel(...)"]
    
    MacroProcessing["kernel macro processing"]
    
    AddNoMangle["Add #[no_mangle]"]
    AddInternalAttr["Add #[nvvm_internal::kernel]"]
    SetExternC["Set extern \"C\" ABI"]
    InsertChecks["Insert compile-time checks"]
    
    ValidationChecks["Validation Checks"]
    CheckUnsafe["Verify unsafe keyword"]
    CheckReturn["Verify no return value"]
    CheckCopy["Verify params are Copy"]
    CheckMethod["Verify not a method"]
    
    FinalKernel["Final kernel function<br/>visible to NVVM backend"]
    
    UserKernel --> MacroProcessing
    MacroProcessing --> AddNoMangle
    MacroProcessing --> AddInternalAttr
    MacroProcessing --> SetExternC
    MacroProcessing --> InsertChecks
    
    InsertChecks --> ValidationChecks
    ValidationChecks --> CheckUnsafe
    ValidationChecks --> CheckReturn
    ValidationChecks --> CheckCopy
    ValidationChecks --> CheckMethod
    
    AddNoMangle --> FinalKernel
    AddInternalAttr --> FinalKernel
    SetExternC --> FinalKernel
    ValidationChecks --> FinalKernel
```

The macro also passes metadata to the NVVM backend via the `#[nvvm_internal::kernel]` attribute, which is applied specifically when targeting `nvptx64` [crates/cuda_std_macros/src/lib.rs:28-29]().

**Sources:** [crates/cuda_std_macros/src/lib.rs:7-70]()

## GPU Execution Model

Understanding the GPU execution model is essential for effective device-side programming. CUDA organizes work hierarchically into grids, blocks, and threads [crates/cuda_std/src/thread.rs:5-8]().

### Thread Hierarchy

```mermaid
graph TB
    subgraph "Grid"
        direction TB
        Block0["Block (0,0)"]
        Block1["Block (1,0)"]
        Block2["Block (0,1)"]
        BlockN["Block (N,M)"]
    end
    
    subgraph "Block Detail"
        direction TB
        Thread0["Thread (0,0)"]
        Thread1["Thread (1,0)"]
        Thread2["Thread (0,1)"]
        ThreadN["Thread (X,Y)"]
    end
    
    subgraph "Thread Access"
        ThreadIdx["thread::thread_idx()<br/>Returns thread position<br/>within block"]
        BlockIdx["thread::block_idx()<br/>Returns block position<br/>within grid"]
        BlockDim["thread::block_dim()<br/>Returns block size"]
        GridDim["thread::grid_dim()<br/>Returns grid size"]
    end
    
    Block0 --> Thread0
    Block0 --> Thread1
    Block0 --> Thread2
    Block0 --> ThreadN
    
    Thread0 -.-> ThreadIdx
    Block0 -.-> BlockIdx
    Block0 -.-> BlockDim
    Grid -.-> GridDim
```

Each thread can query its position using intrinsics from the `thread` module, such as `thread_idx_x`, `block_idx_x`, and `block_dim_x` [crates/cuda_std/src/thread.rs:102-182](). These functions often use `core::hint::unreachable_unchecked()` to hint at valid hardware ranges to LLVM for better optimization [crates/cuda_std/src/thread.rs:84-98]().

**Sources:** [crates/cuda_std/src/thread.rs:1-182]()

## Memory Hierarchy

GPU memory is organized into multiple address spaces, each with different characteristics and performance implications.

### Address Spaces

| Address Space | Scope | Lifetime | Access Speed | Declaration |
|---------------|-------|----------|--------------|-------------|
| **Register** | Per-thread | Thread execution | Fastest | Local variables |
| **Shared** | Per-block | Block execution | Fast (on-chip) | `#[address_space(shared)]` |
| **Global** | All threads | Program/explicit | Slow | Device pointers |
| **Constant** | All threads | Program | Fast (cached) | `#[address_space(constant)]` |

The `#[address_space]` macro allows explicit placement of static variables into specific address spaces, such as `shared` (address space 3) or `constant` (address space 4) [crates/cuda_std_macros/src/lib.rs:140-191]().

### Shared Memory

Shared memory is shared across a single thread block [crates/cuda_std_macros/src/lib.rs:163-164]().
- **Static**: Declared via `#[address_space(shared)] static mut ...` [crates/cuda_std/src/shared.rs:3]().
- **Dynamic**: Accessed via `dynamic_shared_mem<T>()`, which retrieves a pointer to memory allocated at kernel launch [crates/cuda_std/src/shared.rs:12-29]().

**Sources:** [crates/cuda_std_macros/src/lib.rs:135-191](), [crates/cuda_std/src/shared.rs:1-29]()

## Synchronization and Communication

Device code requires explicit synchronization when threads need to coordinate.

### Synchronization Primitives

- **Block-level**: `thread::sync_threads()` (via `__nvvm_block_barrier`) creates a barrier where all threads in a block must reach before any proceed [crates/cuda_std/src/thread.rs:76]().
- **Memory Fences**: `membar_device`, `membar_block`, and `membar_system` ensure memory visibility across different scopes [crates/cuda_std/src/atomic/intrinsics.rs:8-21]().
- **Warp-level**: `warp` module provides shuffles and votes for high-speed communication within a warp (32 threads) [crates/cuda_std/CHANGELOG.md:7-9]().

**Sources:** [crates/cuda_std/src/thread.rs:72-81](), [crates/cuda_std/src/atomic/intrinsics.rs:1-51](), [crates/cuda_std/CHANGELOG.md:7-9]()

## Atomic Operations

`cuda_std::atomic` provides types like `AtomicF32` and `AtomicU32` that support GPU-specific scopes (block, device, system) [crates/cuda_std/src/atomic.rs:9-13](). Standard `core::sync::atomic` types are currently not supported on GPU due to scope and ordering differences [crates/cuda_std/src/atomic.rs:5-7]().

**Sources:** [crates/cuda_std/src/atomic.rs:1-20]()

## Error Handling on Device

### Panic Handler

The device panic handler for `nvptx64` traps execution using `__nvvm_trap()`. Detailed panic strings are currently disabled to avoid `InvalidAddress` errors [crates/cuda_std/src/lib.rs:87-133]().

### Allocation Error Handler

When a memory allocation fails on the device, the `alloc_error_handler` triggers a core panic [crates/cuda_std/src/lib.rs:78-82]().

**Sources:** [crates/cuda_std/src/lib.rs:78-133]()

## Related Topics

- [cuda_std Library Overview](#5.1) — Detailed structure and API reference
- [Kernel Development](#5.2) — Using the `#[kernel]` macro and execution model
- [Shared Memory](#5.3) — Static and dynamic shared memory patterns
- [Warp-Level Operations](#5.4) — Warp shuffles and votes
- [Atomic Operations](#5.5) — GPU atomic operations and scopes
- [Device-Side Macros](#5.6) — Macro reference for `#[gpu_only]`, etc.

**Sources:** [crates/cuda_std/src/lib.rs:1-76](), [crates/cuda_std_macros/src/lib.rs:1-191]()

---

# Page: cuda_std Library Overview

# cuda_std Library Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/Cargo.toml](crates/cuda_std/Cargo.toml)
- [crates/cuda_std/src/atomic.rs](crates/cuda_std/src/atomic.rs)
- [crates/cuda_std/src/atomic/intrinsics.rs](crates/cuda_std/src/atomic/intrinsics.rs)
- [crates/cuda_std/src/atomic/mid.rs](crates/cuda_std/src/atomic/mid.rs)
- [crates/cuda_std/src/intrinsics.rs](crates/cuda_std/src/intrinsics.rs)
- [crates/cuda_std/src/lib.rs](crates/cuda_std/src/lib.rs)
- [crates/cuda_std/src/thread.rs](crates/cuda_std/src/thread.rs)
- [crates/cuda_std_macros/Cargo.toml](crates/cuda_std_macros/Cargo.toml)
- [crates/cust/build.rs](crates/cust/build.rs)
- [crates/cust/src/device.rs](crates/cust/src/device.rs)
- [crates/cust/src/memory/unified.rs](crates/cust/src/memory/unified.rs)
- [crates/cust/src/prelude.rs](crates/cust/src/prelude.rs)
- [crates/cust/src/util.rs](crates/cust/src/util.rs)
- [crates/cust_derive/Cargo.toml](crates/cust_derive/Cargo.toml)
- [crates/gpu_rand/Cargo.toml](crates/gpu_rand/Cargo.toml)
- [crates/gpu_rand/src/lib.rs](crates/gpu_rand/src/lib.rs)
- [crates/ptx/Cargo.toml](crates/ptx/Cargo.toml)
- [crates/ptx_compiler/src/lib.rs](crates/ptx_compiler/src/lib.rs)
- [crates/rustc_codegen_nvvm_macros/Cargo.toml](crates/rustc_codegen_nvvm_macros/Cargo.toml)

</details>



## Purpose and Scope

The `cuda_std` library is the device-side standard library for writing GPU kernels in Rust using the NVVM backend. It provides a curated set of abstractions for performant, reliable GPU code execution. This page describes the library's structure, module organization, prelude, and integration points with the broader Rust ecosystem.

For information about writing kernels using `cuda_std`, see [Kernel Development](#5.2). For host-side CUDA interactions, see [cust Library Overview](#6.1). For compilation details, see [CudaBuilder API](#4.1).

The library is target-specific: it compiles on non-NVPTX targets but will cause linker errors if used [crates/cuda_std/src/lib.rs:6-7](). The `#[kernel]` macro automatically gates functions for `nvptx64`, preventing accidental usage on CPU targets [crates/cuda_std/src/lib.rs:8-9]().

Sources: [crates/cuda_std/src/lib.rs:1-12]()

## Library Architecture

The `cuda_std` crate follows a modular architecture inspired by Rust's standard library, with domain-specific modules for GPU programming concepts. The library depends on the `alloc` crate for heap allocation support [crates/cuda_std/src/lib.rs:35]() and exports procedural macros from `cuda_std_macros` [crates/cuda_std/src/lib.rs:53]().

**Module Organization**

```mermaid
graph TB
    subgraph cuda_std["cuda_std crate"]
        lib["lib.rs<br/>Main Library"]
        prelude["prelude module"]
        
        thread["thread module<br/>Block/Thread indices"]
        warp["warp module<br/>Warp operations"]
        shared["shared module<br/>Shared memory"]
        atomic["atomic module<br/>Atomic operations"]
        mem["mem module<br/>Memory utilities"]
        ptr["ptr module<br/>Pointer utilities"]
        float["float module<br/>GpuFloat trait"]
        intrinsics["intrinsics module<br/>Low-level intrinsics"]
        io["io module<br/>Printing support"]
        misc["misc module<br/>Miscellaneous"]
    end
    
    subgraph external["External Dependencies"]
        alloc["alloc crate"]
        half["half crate<br/>f16/bf16 support"]
        glam["glam crate<br/>Linear algebra"]
        macros["cuda_std_macros<br/>Procedural macros"]
    end
    
    lib --> prelude
    lib --> thread
    lib --> warp
    lib --> shared
    lib --> atomic
    lib --> mem
    lib --> ptr
    lib --> float
    lib --> intrinsics
    lib --> io
    lib --> misc
    
    lib -.->|"depends on"| alloc
    lib -.->|"re-exports"| half
    lib -.->|"re-exports"| glam
    lib -.->|"re-exports"| macros
    
    prelude -.->|"re-exports from"| thread
    prelude -.->|"re-exports from"| alloc
    prelude -.->|"re-exports from"| macros
```

Sources: [crates/cuda_std/src/lib.rs:24-56]()

## Module Catalog

The following table lists all modules provided by `cuda_std` and their primary responsibilities:

| Module | Description | Key Types/Functions |
|--------|-------------|---------------------|
| `thread` | Thread and block indexing intrinsics | `thread_idx()`, `block_idx()`, `block_dim()`, `sync_threads()` |
| `warp` | Warp-level collective operations | Shuffles, votes, reductions, matches, `activemask()` |
| `shared` | Static and dynamic shared memory allocation | `shared_array!` macro, `dynamic_shared_mem()` |
| `atomic` | Atomic memory operations | `AtomicF32`, `AtomicU32`, `AtomicU64`, `AtomicI32`, `AtomicI64` |
| `mem` | Memory manipulation utilities | Memory layout and manipulation functions |
| `ptr` | Pointer utilities and address space operations | `is_in_address_space()`, address space conversions |
| `float` | Floating-point utilities | `GpuFloat` trait for f32/f64/f16/bf16 |
| `intrinsics` | Low-level NVVM math intrinsics | `abs`, `acos`, `asin`, `atan2`, `ceil`, `cos`, `exp`, `log` |
| `io` | Input/output operations | `print!`, `println!` macros for device-side printing |
| `misc` | Miscellaneous utilities | Helper functions and utilities |
| `prelude` | Common imports | Re-exports frequently used items |

Sources: [crates/cuda_std/src/lib.rs:37-76](), [crates/cuda_std/src/intrinsics.rs:17-191](), [crates/cuda_std/src/atomic.rs:76-160]()

## Prelude Module

The `prelude` module provides commonly-used items to simplify imports in kernel code. It includes GPU-specific types, kernel annotations, thread utilities, and assertion macros.

**Prelude Contents Diagram**

```mermaid
graph LR
    subgraph prelude["cuda_std::prelude"]
        direction TB
        kernel_macro["kernel macro"]
        thread_mod["thread module"]
        f16_type["f16 type"]
        assertions["assert_eq, assert_ne,<br/>print, println"]
        
        subgraph alloc_items["From alloc crate"]
            box_type["Box"]
            vec_type["Vec"]
            string_type["String"]
            rc_type["Rc"]
            format_mac["format! macro"]
            toowned["ToOwned"]
            tostring["ToString"]
        end
    end
    
    prelude --> kernel_macro
    prelude --> thread_mod
    prelude --> f16_type
    prelude --> assertions
    prelude --> alloc_items
```

**Usage Pattern:**
```rust
use cuda_std::prelude::*;

#[kernel]
pub unsafe fn my_kernel(data: *mut f32) {
    let tid = thread::thread_idx_x();
    // kernel implementation
}
```

Sources: [crates/cuda_std/src/lib.rs:63-76]()

## Procedural Macros

The library re-exports procedural macros from `cuda_std_macros` that provide essential GPU programming functionality. These macros handle target-specific code generation and validation.

**Macro-to-Attribute Mapping**

```mermaid
graph TB
    subgraph rust_source["Rust Source"]
        kernel_fn["#[kernel] fn..."]
        gpu_fn["#[gpu_only] fn..."]
        ext_fn["#[externally_visible] fn..."]
        addr_static["#[address_space(shared)] static..."]
    end
    
    subgraph macro_expansion["cuda_std_macros Expansion"]
        kernel_exp["Adds #[no_mangle], extern 'C',<br/>#[nvvm_internal::kernel]"]
        gpu_exp["Generates CPU panic stub<br/>vs GPU implementation"]
        ext_exp["Ensures #[no_mangle] and<br/>internal preservation"]
        addr_exp["Maps to #[nvvm_internal::addrspace(N)]"]
    end
    
    kernel_fn --> kernel_exp
    gpu_fn --> gpu_exp
    ext_fn --> ext_exp
    addr_static --> addr_exp
```

### @kernel Macro
The `#[kernel]` attribute marks functions as GPU entry points. It enforces an `unsafe` signature and `extern "C"` ABI, ensuring parameters are compatible with the CUDA launch model [crates/cuda_std/src/lib.rs:8-9]().

### @gpu_only Macro
The `#[gpu_only]` attribute creates target-specific implementations. On non-NVPTX targets, it generates a stub that panics, while on `nvptx64` it preserves the GPU-specific logic [crates/cuda_std/src/atomic/intrinsics.rs:8-9]().

### @address_space Macro
Explicitly places `static` variables in specific memory address spaces. This is used extensively for shared memory and constant memory allocation [crates/cuda_std/src/lib.rs:53]().

Sources: [crates/cuda_std/src/lib.rs:53](), [crates/cuda_std/src/atomic/intrinsics.rs:8-21]()

## Platform-Specific Behavior

The library uses conditional compilation to provide different behaviors on GPU and CPU targets.

**Conditional Execution Flow**

```mermaid
graph TD
    subgraph execution["Runtime Execution"]
        call["Call cuda_std Function"]
        
        target_check{"Is target_arch == 'nvptx64'?"}
        
        subgraph gpu_path["GPU Path"]
            intrinsics["Execute PTX/NVVM Intrinsics<br/>(e.g., __nvvm_trap)"]
        end
        
        subgraph cpu_path["CPU Path"]
            panic_stub["Panic with 'GPU-only function'<br/>or CAS emulation"]
        end
    end
    
    call --> target_check
    target_check -- Yes --> gpu_path
    target_check -- No --> cpu_path
```

- **Allocation Error Handler**: On `nvptx64`, a custom handler triggers a core panic [crates/cuda_std/src/lib.rs:79-82]().
- **Panic Handler**: Invokes `__nvvm_trap()` on the GPU to abort the kernel execution immediately [crates/cuda_std/src/lib.rs:87-133]().
- **Atomic Operations**: On the GPU, these map to PTX `atom` or `red` instructions [crates/cuda_std/src/atomic/intrinsics.rs:215-223](). On the CPU, they are emulated using Compare-And-Swap (CAS) loops [crates/cuda_std/src/atomic.rs:117-125]().

Sources: [crates/cuda_std/src/lib.rs:78-133](), [crates/cuda_std/src/atomic.rs:109-125](), [crates/cuda_std/src/atomic/intrinsics.rs:211-228]()

## Integration with Rust Ecosystem

The library integrates with several Rust crates to provide comprehensive GPU programming capabilities:

| Crate | Purpose | Export Status |
|-------|---------|---------------|
| `alloc` | Heap allocation support (Box, Vec, String, etc.) | Items re-exported in prelude [crates/cuda_std/src/lib.rs:68-75]() |
| `half` | 16-bit floating point types (`f16`, `bf16`) | Types re-exported at crate root [crates/cuda_std/src/lib.rs:61]() |
| `glam` | SIMD-optimized linear algebra | Re-exported at crate root [crates/cuda_std/src/lib.rs:56]() |
| `vek` | Legacy vector math (deprecated) | Re-exported but deprecated [crates/cuda_std/src/lib.rs:58-59]() |

The library provides a `GpuFloat` trait for unified floating-point operations across `f32`, `f64`, `f16`, and `bf16` types [crates/cuda_std/src/lib.rs:54]().

Sources: [crates/cuda_std/src/lib.rs:53-76](), [crates/cuda_std/Cargo.toml:11-17]()

## Thread Model and Indexing

`cuda_std::thread` provides functions to access the CUDA hierarchical execution model (Threads -> Blocks -> Grids) [crates/cuda_std/src/thread.rs:5-9]().

**Entity Mapping: Code to Hardware**

| Rust Function | PTX / Hardware Entity | Typical Range |
|---------------|------------------------|---------------|
| `thread_idx_x()` | `core::arch::nvptx::_thread_idx_x` | 0..1024 [crates/cuda_std/src/thread.rs:104]() |
| `block_idx_x()` | `core::arch::nvptx::_block_idx_x` | 0..2^31-1 [crates/cuda_std/src/thread.rs:125]() |
| `block_dim_x()` | `core::arch::nvptx::_block_dim_x` | 1..1024 [crates/cuda_std/src/thread.rs:146]() |
| `grid_dim_x()` | `core::arch::nvptx::_grid_dim_x` | 1..2^31-1 [crates/cuda_std/src/thread.rs:167]() |

The library uses `glam::UVec3` to provide high-level accessors like `thread_idx()` and `block_idx()` [crates/cuda_std/src/thread.rs:187-196]().

Sources: [crates/cuda_std/src/thread.rs:100-204]()

---

# Page: Kernel Development

# Kernel Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/CHANGELOG.md](crates/cuda_std/CHANGELOG.md)
- [crates/cuda_std/src/shared.rs](crates/cuda_std/src/shared.rs)
- [crates/cuda_std_macros/src/lib.rs](crates/cuda_std_macros/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/attributes.rs](crates/rustc_codegen_nvvm/src/attributes.rs)
- [guide/src/cuda/pipeline.md](guide/src/cuda/pipeline.md)
- [guide/src/features.md](guide/src/features.md)
- [guide/src/guide/getting_started.md](guide/src/guide/getting_started.md)
- [guide/src/guide/safety.md](guide/src/guide/safety.md)
- [guide/src/guide/tips.md](guide/src/guide/tips.md)
- [tests/compiletests/ui/shared/shared_memory.rs](tests/compiletests/ui/shared/shared_memory.rs)

</details>



This page covers writing GPU kernel functions using the `cuda_std` library. It explains the `#[kernel]` attribute macro, parameter constraints, thread indexing, and the CUDA execution model from a Rust perspective. For information about launching kernels from the host side, see [Module Loading and Kernel Launching](#6.6). For device-side shared memory usage, see [Shared Memory](#5.3).

## Overview

A kernel is a function that executes on the GPU and is called from host code. In Rust-CUDA, kernels are defined using the `#[kernel]` attribute macro from `cuda_std_macros`. The macro enforces CUDA's requirements for kernel functions and coordinates with `rustc_codegen_nvvm` to mark the function as a kernel entry point in the generated PTX.

```mermaid
graph TB
    RustKernel["Rust Kernel Function<br/>with #[kernel] attribute"]
    KernelMacro["cuda_std_macros::kernel<br/>Procedural Macro"]
    Checks["Compile-Time Checks<br/>unsafe, Copy params, no return"]
    NoMangle["#[unsafe(no_mangle)] attribute"]
    NvvmKernel["#[nvvm_internal::kernel]<br/>Backend marker"]
    Codegen["rustc_codegen_nvvm"]
    PTX["PTX with .entry directive"]
    HostLaunch["Host launches via<br/>cust::launch! macro"]
    
    RustKernel -->|"expands to"| KernelMacro
    KernelMacro -->|"inserts"| Checks
    KernelMacro -->|"adds"| NoMangle
    KernelMacro -->|"adds"| NvvmKernel
    NoMangle -->|"processed by"| Codegen
    NvvmKernel -->|"processed by"| Codegen
    Codegen -->|"generates"| PTX
    PTX -->|"loaded by"| HostLaunch
```

**Diagram: Kernel Attribute Processing Pipeline**

Sources: [crates/cuda_std_macros/src/lib.rs:7-30](), [guide/src/cuda/pipeline.md:37-72]()

## The `#[kernel]` Attribute

The `#[kernel]` attribute is a procedural macro that must be placed on all GPU kernel functions. It performs several transformations and validations at compile time to ensure the function is compatible with the NVVM backend and PTX calling conventions.

### Macro Functionality

The kernel macro performs the following operations:

1.  **Marks the function as `#[unsafe(no_mangle)]`**: Preserves the function name in the PTX output so the host can reference it. [crates/cuda_std_macros/src/lib.rs:26-27]()
2.  **Adds `#[nvvm_internal::kernel]`**: Signals to `rustc_codegen_nvvm` that this is a kernel entry point (similar to `__global__` in CUDA C++). [crates/cuda_std_macros/src/lib.rs:28-29](), [guide/src/guide/getting_started.md:134-136]()
3.  **Sets `extern "C"` ABI**: Ensures correct parameter passing conventions. [crates/cuda_std_macros/src/lib.rs:32]()
4.  **Validates function is `unsafe`**: Enforces that kernels acknowledge their inherent unsafety. [crates/cuda_std_macros/src/lib.rs:61-67]()
5.  **Validates all parameters are `Copy`**: Ensures parameters can be passed by value to the GPU. [crates/cuda_std_macros/src/lib.rs:34-50]()
6.  **Validates function returns `()`**: CUDA kernels cannot return values. [crates/cuda_std_macros/src/lib.rs:52-59]()

```mermaid
graph LR
    Input["Original Function Signature"]
    
    subgraph "cuda_std_macros::kernel Transformations"
        AddNoMangle["Add #[unsafe(no_mangle)]"]
        AddNvvm["Add #[nvvm_internal::kernel]"]
        SetABI["Set extern C ABI"]
        CheckUnsafe["Error if not unsafe"]
        CheckCopy["Error if params not Copy"]
        CheckReturn["Error if returns != ()"]
    end
    
    Output["PTX Entry Point (.entry)"]
    
    Input --> AddNoMangle
    AddNoMangle --> AddNvvm
    AddNvvm --> SetABI
    SetABI --> CheckUnsafe
    CheckUnsafe --> CheckCopy
    CheckCopy --> CheckReturn
    CheckReturn --> Output
```

**Diagram: Kernel Macro Transformation Steps**

Sources: [crates/cuda_std_macros/src/lib.rs:22-70](), [crates/rustc_codegen_nvvm/src/attributes.rs:118-121]()

### Parameter Constraints

All kernel parameters must implement the `Copy` trait. This is enforced by inserting compile-time assertions into the function body:

```rust
fn assert_kernel_parameter_is_copy<T: Copy>() {}
assert_kernel_parameter_is_copy::<ParamType>();
```

This requirement exists because:
- CUDA passes kernel arguments by value to the GPU.
- The GPU receives a copy of the data, not a reference.
- Types must be safely bit-copyable across the host-device boundary.

Note: Mutable references (`&mut T`) are not allowed as kernel arguments because they imply non-shared mutable state, which contradicts the GPU execution model where multiple threads access memory concurrently. Raw pointers (`*mut T`) are used instead. [guide/src/guide/getting_started.md:142-147]()

Sources: [crates/cuda_std_macros/src/lib.rs:34-50](), [guide/src/guide/getting_started.md:138-140]()

### Safety Requirements

The kernel macro requires functions to be marked `unsafe`. This is because parallel execution and data sharing in GPU kernels are fundamentally incompatible with safe Rust's aliasing rules. [guide/src/guide/getting_started.md:139-141]()

```rust
#[kernel]
pub unsafe fn add(a: &[f32], b: &[f32], c: *mut f32) {
    // ...
}
```

Sources: [crates/cuda_std_macros/src/lib.rs:61-67](), [guide/src/guide/getting_started.md:121-128]()

## Thread and Block Indexing

The CUDA execution model organizes threads into a hierarchy. The `cuda_std` library provides functions to query a thread's position.

### Global Indexing Pattern

A common pattern in 1D kernels is calculating a unique global index:

```rust
let i = thread::index_1d() as usize;
if i < a.len() {
    // ...
}
```

Sources: [guide/src/guide/getting_started.md:122-126]()

### 1D, 2D, and 3D Dimensions

The caller decides launch dimensions. Both threads and blocks can be 1D, 2D, or 3D (e.g., `6x6` threads). This simplifies indexing for image processing or matrix operations. [guide/src/guide/getting_started.md:35-43]()

| Hierarchy Level | Description | Index Access |
| :--- | :--- | :--- |
| **Thread** | A single execution unit. | `thread::thread_idx_x()` |
| **Block** | A group of threads executing on the same multiprocessor. | `thread::block_idx_x()` |
| **Grid** | The collection of all blocks for a kernel launch. | `thread::grid_dim_x()` |

Sources: [guide/src/guide/getting_started.md:36-43](), [crates/cuda_std/CHANGELOG.md:14-15]()

## Memory Address Spaces

Rust-CUDA handles memory spaces implicitly, but advanced users can specify them for statics.

| Attribute | Space | Description |
| :--- | :--- | :--- |
| `#[address_space(global)]` | Global | Persistent across kernel launches, accessible by all threads. |
| `#[address_space(shared)]` | Shared | Shared within a **thread block**. Fast but uninitialized. |
| `#[address_space(constant)]` | Constant | Read-only, cached memory. |
| `#[address_space(local)]` | Local | Private to a single thread. |

Sources: [crates/cuda_std_macros/src/lib.rs:135-144](), [crates/rustc_codegen_nvvm/src/attributes.rs:122-134]()

### Static Shared Memory

Static shared memory is allocated using `static mut` with the `#[address_space(shared)]` attribute. It must use `MaybeUninit` because the hardware does not initialize shared memory. [crates/cuda_std_macros/src/lib.rs:145-158]()

```rust
#[address_space(shared)]
static mut S: [MaybeUninit<u32>; 64] = [const { MaybeUninit::uninit() }; 64];
```

### Dynamic Shared Memory

Dynamic shared memory is allocated at launch time by the host and accessed via `dynamic_shared_mem<T>()`. [crates/cuda_std/src/shared.rs:7-12]()

```rust
let shared_ptr = shared::dynamic_shared_mem::<f32>();
```

Sources: [crates/cuda_std/src/shared.rs:12-29](), [crates/cuda_std/CHANGELOG.md:20-21]()

## Kernel Development Tips

*   **Avoid Recursion**: Threads have very limited stacks (local memory). Stack overflows often result in `InvalidAddress` errors. [guide/src/guide/tips.md:11-14]()
*   **Debug Derives**: Avoid deriving `Debug` for structs in GPU crates. The backend currently has limited global dead code elimination, leading to bloated PTX and slow compile times. [guide/src/guide/tips.md:7-9]()
*   **Improper Ctypes**: Kernels often require `#[allow(improper_ctypes_definitions)]` because slices (`&[T]`) are used at the kernel boundary. While normally discouraged in FFI, `rustc_codegen_nvvm` guarantees a specific ABI for these types. [guide/src/guide/getting_started.md:148-152]()
*   **Syncing**: Always use `thread::sync_threads()` when sharing data through shared memory to avoid data races. [crates/cuda_std_macros/src/lib.rs:168-170]()

Sources: [guide/src/guide/tips.md:1-15](), [guide/src/guide/getting_started.md:148-152]()

---

# Page: Shared Memory

# Shared Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/CHANGELOG.md](crates/cuda_std/CHANGELOG.md)
- [crates/cuda_std/src/atomic.rs](crates/cuda_std/src/atomic.rs)
- [crates/cuda_std/src/atomic/intrinsics.rs](crates/cuda_std/src/atomic/intrinsics.rs)
- [crates/cuda_std/src/atomic/mid.rs](crates/cuda_std/src/atomic/mid.rs)
- [crates/cuda_std/src/lib.rs](crates/cuda_std/src/lib.rs)
- [crates/cuda_std/src/shared.rs](crates/cuda_std/src/shared.rs)
- [crates/cuda_std/src/thread.rs](crates/cuda_std/src/thread.rs)
- [crates/cuda_std_macros/src/lib.rs](crates/cuda_std_macros/src/lib.rs)
- [crates/gpu_rand/src/lib.rs](crates/gpu_rand/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/attributes.rs](crates/rustc_codegen_nvvm/src/attributes.rs)
- [tests/compiletests/ui/shared/shared_memory.rs](tests/compiletests/ui/shared/shared_memory.rs)

</details>



## Purpose and Scope

This page describes the shared memory facilities provided by the `cuda_std` library for device-side GPU programming. Shared memory is a low-latency, per-thread-block memory space that enables efficient data sharing and communication between threads within the same block.

In the Rust-CUDA ecosystem, shared memory is primarily managed through the `#[address_space(shared)]` attribute for static allocations and the `dynamic_shared_mem` function for runtime-sized allocations.

**Sources:** [crates/cuda_std/src/shared.rs:1-4](), [crates/cuda_std/src/lib.rs:47]()

---

## CUDA Memory Hierarchy

Shared memory occupies a specific position in CUDA's memory hierarchy, providing fast, low-latency access for threads within a block.

```mermaid
graph TB
    subgraph "Per-Thread Memory"
        Registers["Registers<br/>Per-thread private<br/>Fastest"]
        LocalMem["Local Memory<br/>Per-thread spillover<br/>Address space 5"]
    end
    
    subgraph "Per-Block Memory"
        SharedMem["Shared Memory<br/>Block-shared<br/>Address space 3<br/>Low latency"]
    end
    
    subgraph "Device-Wide Memory"
        GlobalMem["Global Memory<br/>Device-wide<br/>Address space 1<br/>High latency"]
        ConstantMem["Constant Memory<br/>Read-only cached<br/>Address space 4"]
    end
    
    Registers -->|"spills to"| LocalMem
    SharedMem -->|"threads in block<br/>can access"| SharedMem
    GlobalMem -->|"all threads<br/>can access"| GlobalMem
    
    SharedMem -.->|"requires sync_threads()"| SharedMem
```

**Diagram: CUDA Memory Hierarchy and Address Spaces**

Shared memory (address space 3) provides fast, block-local storage with latency comparable to registers. Unlike global memory, shared memory requires explicit synchronization between threads.

**Sources:** [crates/cuda_std/src/shared.rs:1-30](), [crates/cuda_std_macros/src/lib.rs:135-157]()

---

## Static Shared Memory

Static shared memory is allocated at compile-time using the `#[address_space(shared)]` attribute on a `static mut` variable.

### Implementation with Address Space Attribute

```mermaid
graph LR
    Code["#[address_space(shared)]<br/>static mut S: [MaybeUninit&lt;T&gt;; N]"]
    Macro["address_space macro<br/>(src/lib.rs)"]
    Internal["#[nvvm_internal::addrspace(3)]"]
    Codegen["rustc_codegen_nvvm<br/>(attributes.rs)"]
    PTX[".shared variable in PTX"]

    Code -->|"parsed by"| Macro
    Macro -->|"emits"| Internal
    Internal -->|"read by"| Codegen
    Codegen -->|"generates"| PTX
```

**Diagram: Static Shared Memory Attribute Flow**

The attribute instructs the NVVM backend to place the variable in address space 3. Note that `shared_array!` was removed in recent versions due to unsoundness [crates/cuda_std/CHANGELOG.md:10]().

### Usage Example

From the documentation in [crates/cuda_std_macros/src/lib.rs:176-190]():

```rust
use core::mem::MaybeUninit;
use cuda_std::*;

#[kernel]
pub unsafe fn reverse_array(d: *mut u32, n: usize) {
    #[address_space(shared)]
    static mut S: [MaybeUninit<u32>; 64] = [const { MaybeUninit::uninit() }; 64];
    
    let i = thread::thread_idx_x() as usize;
    let ir = n - i - 1;
    
    // Safety: Write before read
    unsafe { S[i].write(*d.add(i)); };
    
    // Mandatory synchronization
    thread::sync_threads();
    
    // Safety: assume_init after sync
    unsafe { *d.add(i) = S[ir].assume_init(); }
}
```

**Key Points:**
- **Static Allocation:** Memory is allocated statically in the PTX. Multiple calls to the kernel will use the same shared memory buffer [crates/cuda_std_macros/src/lib.rs:151-153]().
- **MaybeUninit:** Because shared memory is uninitialized by default, types must be wrapped in `MaybeUninit` [crates/cuda_std_macros/src/lib.rs:155-157]().

**Sources:** [crates/cuda_std_macros/src/lib.rs:135-190](), [tests/compiletests/ui/shared/shared_memory.rs:10-26]()

---

## Dynamic Shared Memory

Dynamic shared memory is allocated by the host-side kernel launcher at runtime. The size is not known at compile-time.

### The `dynamic_shared_mem<T>` Function

The `dynamic_shared_mem<T>()` function provides a pointer to this runtime-allocated block [crates/cuda_std/src/shared.rs:7-12]().

```mermaid
graph TB
    Kernel["Kernel Function"]
    DynFunc["dynamic_shared_mem&lt;T&gt;()"]
    ExternStatic["extern static DYN_SHARED"]
    Addrspace["addrspace(3)"]
    Mangled["_Zcuda_std_dyn_shared"]

    Kernel -->|"calls"| DynFunc
    DynFunc -->|"accesses"| ExternStatic
    ExternStatic -.->|"annotated with"| Addrspace
    ExternStatic -.->|"linked as"| Mangled
```

**Diagram: Dynamic Shared Memory Access Architecture**

### Implementation Details

The function is implemented in [crates/cuda_std/src/shared.rs:12-29]():

1. **Extern Declaration:** It declares an `extern "C"` static named `DYN_SHARED` [crates/cuda_std/src/shared.rs:16-24]().
2. **Address Space:** It uses `#[nvvm_internal::addrspace(3)]` to target the shared memory space [crates/cuda_std/src/shared.rs:19]().
3. **Alignment:** It uses a `u128` (16-byte alignment) to match `nvcc` behavior [crates/cuda_std/src/shared.rs:23]().
4. **Pointer Stability:** Calling this multiple times within the same kernel execution will yield the same pointer [crates/cuda_std/src/shared.rs:10-11]().

**Sources:** [crates/cuda_std/src/shared.rs:7-30]()

---

## Synchronization Patterns

Shared memory requires explicit barriers to prevent data races between threads in a block.

### `sync_threads` and Memory Barriers

| Function | PTX Instruction | Scope | Description |
|----------|-----------------|-------|-------------|
| `thread::sync_threads()` | `bar.sync 0` | Block | Synchronizes all threads in a block and acts as a memory fence [crates/cuda_std/src/thread.rs:76](). |
| `atomic::intrinsics::membar_block()` | `membar.cta` | Block | Memory fence for the thread block [crates/cuda_std/src/atomic/intrinsics.rs:14-16](). |
| `atomic::mid::block_thread_fence(ord)` | `fence.sc.cta` or `membar.cta` | Block | Higher-level fence based on compute capability [crates/cuda_std/src/atomic/mid.rs:34-50](). |

### Proper Usage Pattern

Threads must reach a barrier before reading data written by other threads in the same block [crates/cuda_std_macros/src/lib.rs:167-169]().

```mermaid
sequenceDiagram
    participant T1 as Thread 1
    participant S as Shared Memory
    participant T2 as Thread 2
    
    T1->>S: Write data to S[index1]
    T2->>S: Write data to S[index2]
    Note over T1, T2: sync_threads()
    T1-->>T2: Barrier
    T2-->>T1: Barrier
    T1->>S: Read data from S[index2]
    T2->>S: Read data from S[index1]
```

**Sources:** [crates/cuda_std/src/thread.rs:76-81](), [crates/cuda_std_macros/src/lib.rs:161-172]()

---

## Safety Considerations

Shared memory is fundamentally unsafe in Rust-CUDA for the following reasons:

1. **Block Scoping:** It is only shared within a single thread block (CTA). Relying on sharing across different blocks is unsound [crates/cuda_std_macros/src/lib.rs:163-165]().
2. **Uninitialized State:** Data is uninitialized by default. Reading before writing is undefined behavior [crates/cuda_std_macros/src/lib.rs:166]().
3. **Race Conditions:** Users must manually ensure synchronization via `sync_threads`. The compiler does not enforce memory safety for shared statics [crates/cuda_std_macros/src/lib.rs:167-170]().
4. **Static Lifetime:** `static mut` shared memory persists across kernel launches if not carefully managed, though usually, it is treated as transient per-block storage [crates/cuda_std_macros/src/lib.rs:151-153]().

**Sources:** [crates/cuda_std_macros/src/lib.rs:159-172](), [crates/cuda_std/src/shared.rs:7-11]()

---

## Address Space Mapping

The `#[address_space(name)]` macro maps human-readable names to internal NVVM address space numbers.

| Name | Address Space | Usage |
|------|---------------|-------|
| `global` | 1 | Global GPU memory |
| `shared` | 3 | **Shared Memory (SRAM)** |
| `constant` | 4 | Constant cache |
| `local` | 5 | Thread-local stack/spill |

The macro is implemented in `crates/cuda_std_macros/src/lib.rs` and processes the input to apply `nvvm_internal::addrspace(N)` [crates/cuda_std_macros/src/lib.rs:135-142]().

**Sources:** [crates/cuda_std_macros/src/lib.rs:135-142](), [crates/rustc_codegen_nvvm/src/attributes.rs:100-112]()

---

# Page: Warp-Level Operations

# Warp-Level Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/src/mem.rs](crates/cuda_std/src/mem.rs)
- [crates/cuda_std/src/misc.rs](crates/cuda_std/src/misc.rs)
- [crates/cuda_std/src/ptr.rs](crates/cuda_std/src/ptr.rs)
- [crates/cuda_std/src/warp.rs](crates/cuda_std/src/warp.rs)
- [tests/compiletests/ui/warp/warp_shuffle.rs](tests/compiletests/ui/warp/warp_shuffle.rs)

</details>



This page documents warp-level operations provided by the `warp` module in `cuda_std`. Warps are fundamental execution units in NVIDIA GPUs where 32 threads execute in lockstep (SIMT - Single Instruction, Multiple Thread) [crates/cuda_std/src/warp.rs:1-4](). The warp module provides low-level primitives for efficient inter-thread communication within a warp, including shuffles, votes, matches, and reductions.

For thread-level operations like thread indexing and block synchronization, see [Kernel Development](#5.2). For atomic operations across warps or blocks, see [Atomic Operations](#5.5).

**Sources:** [crates/cuda_std/src/warp.rs:1-4](), [crates/cuda_std/src/lib.rs:45]()

## Overview of Warp Execution

In CUDA's execution model, threads are organized into warps of 32 threads that execute instructions simultaneously. Warp-level operations exploit this SIMT execution pattern to enable high-bandwidth communication between threads in the same warp without requiring synchronization barriers or shared memory.

```mermaid
graph TB
    subgraph Block["Thread Block"]
        subgraph Warp0["Warp 0 (Threads 0-31)"]
            T0["Thread 0<br/>Lane 0"]
            T1["Thread 1<br/>Lane 1"]
            T2["..."]
            T31["Thread 31<br/>Lane 31"]
        end
        subgraph Warp1["Warp 1 (Threads 32-63)"]
            T32["Thread 32<br/>Lane 0"]
            T33["Thread 33<br/>Lane 1"]
            T34["..."]
            T63["Thread 63<br/>Lane 31"]
        end
        Warp2["Warp N..."]
    end
    
    T0 -.->|"Shuffle/Vote/Match"| T1
    T1 -.->|"Same Warp"| T31
    T31 -.->|"Operations"| T0
    
    T32 x--x|"Cannot Communicate<br/>Directly"| T0
```

**Diagram: Warp Organization in Thread Blocks**

Each warp contains 32 consecutive threads. Operations like shuffles and votes only work within a single warp and do not cross warp boundaries.

**Sources:** [crates/cuda_std/src/lib.rs:45](), [crates/cuda_std/src/warp.rs:34-35]()

## The warp Module Structure

The `warp` module is part of `cuda_std` and provides device-side functions for warp-level primitives. All functions in this module are GPU-only and will panic if called from host code via the `#[gpu_only]` attribute [crates/cuda_std/src/warp.rs:21]().

```mermaid
graph LR
    subgraph "cuda_std Crate"
        Lib["lib.rs<br/>pub mod warp"]
        WarpMod["warp module"]
    end
    
    subgraph "Warp Operations Categories"
        Shuffle["Shuffle Operations<br/>warp_shuffle_*"]
        Vote["Vote Operations<br/>warp_vote_*"]
        Match["Match Operations<br/>warp_match_*"]
        Reduce["Reduce Operations<br/>warp_reduce"]
        Identity["Thread Identification<br/>lane_id, activemask"]
        Sync["Synchronization<br/>sync_warp"]
    end
    
    Lib --> WarpMod
    WarpMod --> Shuffle
    WarpMod --> Vote
    WarpMod --> Match
    WarpMod --> Reduce
    WarpMod --> Identity
    WarpMod --> Sync
```

**Diagram: Structure of the warp Module**

**Sources:** [crates/cuda_std/src/lib.rs:45](), [crates/cuda_std/src/warp.rs:6-9]()

## Warp Synchronization

The `sync_warp(mask: u32)` function synchronizes all threads specified in the mask [crates/cuda_std/src/warp.rs:23](). It maps to the `llvm.nvvm.bar.warp.sync` intrinsic [crates/cuda_std/src/warp.rs:25]().

**Safety Requirements:**
*   Any thread inside `mask` must not have exited [crates/cuda_std/src/warp.rs:16]().
*   The executing thread must be inside the `mask` [crates/cuda_std/src/warp.rs:17]().
*   On Compute Capability 6.2 and below, all threads in the mask must call `sync_warp` with the **exact same** mask [crates/cuda_std/src/warp.rs:19-20]().

**Sources:** [crates/cuda_std/src/warp.rs:11-32]()

## Warp Shuffle Operations

Shuffle operations allow threads within a warp to directly read values from registers of other threads in the same warp. `cuda_std` supports shuffles for various types including `i8`, `u8`, `i16`, `u16`, `i32`, `u32`, `f32`, `i64`, `u64`, `f64`, `i128`, and `u128` [tests/compiletests/ui/warp/warp_shuffle.rs:15-53]().

### Shuffle Variants

| Function | PTX Instruction | Description |
|-----------|-------------|----------|
| `warp_shuffle_idx` | `shfl.sync.idx` | Read from arbitrary lane index [tests/compiletests/ui/warp/warp_shuffle.rs:102-123]() |
| `warp_shuffle_up` | `shfl.sync.up` | Read from lane with lower ID (relative shift) [tests/compiletests/ui/warp/warp_shuffle.rs:79-100]() |
| `warp_shuffle_down` | `shfl.sync.down` | Read from lane with higher ID (relative shift) [tests/compiletests/ui/warp/warp_shuffle.rs:56-77]() |
| `warp_shuffle_xor` | `shfl.sync.bfly` | Read from lane via XOR pattern (butterfly) [tests/compiletests/ui/warp/warp_shuffle.rs:12-54]() |

All shuffle functions return a tuple `(T, bool)`, where the boolean indicates if the source lane was valid [tests/compiletests/ui/warp/warp_shuffle.rs:16]().

**Sources:** [tests/compiletests/ui/warp/warp_shuffle.rs:1-213]()

## Warp Vote Operations

Vote operations evaluate a predicate across the warp.

| Function | Description |
|-----------|-------------|
| `warp_vote_all` | Returns true if ALL threads in mask have predicate true. |
| `warp_vote_any` | Returns true if ANY thread in mask has predicate true. |
| `warp_vote_ballot` | Returns a 32-bit mask where each bit represents the predicate of the corresponding lane. |

**Sources:** [crates/cuda_std/src/warp.rs:241-260]() (Referencing similar patterns to match/reduce)

## Warp Match Operations

Match operations compare values across all threads in a warp and identify threads that have matching values. This is available on Compute Capability 7.x (Volta) and above [crates/cuda_std/src/warp.rs:227]().

*   `warp_match_any<T>(mask: u32, value: T) -> u32`: Returns a mask of all threads in `mask` that have the same `value` as the caller [crates/cuda_std/src/warp.rs:235]().
*   `warp_match_all<T>(mask: u32, value: T) -> (u32, bool)`: Returns a mask of matching threads and a boolean indicating if all threads in the mask have the same value [crates/cuda_std/src/warp.rs:241-260]().

**Sources:** [crates/cuda_std/src/warp.rs:221-260]()

## Warp Reduction Operations

The `warp_reduce<T>(mask: u32, value: T, op: WarpReductionOp)` function performs collective computations [crates/cuda_std/src/warp.rs:76](). This intrinsic requires Compute Capability 8.x (Ampere) or higher [crates/cuda_std/src/warp.rs:68]().

### Supported Operations (`WarpReductionOp`)
*   `Add`, `Min`, `Max`, `And`, `Or`, `Xor` [crates/cuda_std/src/warp.rs:83-90]().

### Implementation
Reductions are implemented via the `redux.sync` PTX instructions [crates/cuda_std/src/warp.rs:122-143](). The trait `WarpReduceValue` allows the operation to be generic over `i32` and `u32` [crates/cuda_std/src/warp.rs:111-114]().

**Sources:** [crates/cuda_std/src/warp.rs:63-219]()

## Thread Identification and Active Masks

### Lane ID
`lane_id()` returns the thread's index within the warp (0-31) [crates/cuda_std/src/warp.rs:38](). It uses the PTX `%laneid` register [crates/cuda_std/src/warp.rs:42]().

### Active Mask
`activemask()` returns a 32-bit mask of all currently active threads in the warp [crates/cuda_std/src/warp.rs:52](). It uses the `activemask.b32` PTX instruction [crates/cuda_std/src/warp.rs:56]().

**Sources:** [crates/cuda_std/src/warp.rs:34-61]()

## Code Entity Mapping

```mermaid
graph TD
    subgraph "Rust Code Space"
        API_Sync["warp::sync_warp(mask)"]
        API_Lane["warp::lane_id()"]
        API_Reduce["warp::warp_reduce(mask, val, op)"]
        API_Match["warp::warp_match_any(mask, val)"]
    end

    subgraph "PTX / Hardware Space"
        PTX_Sync["bar.warp.sync"]
        PTX_Lane["%laneid"]
        PTX_Redux["redux.sync"]
        PTX_Match["match.any.sync"]
    end

    API_Sync --> PTX_Sync
    API_Lane --> PTX_Lane
    API_Reduce --> PTX_Redux
    API_Match --> PTX_Match
```

**Diagram: Mapping Warp API to PTX Instructions**

**Sources:** [crates/cuda_std/src/warp.rs:25,42,123,235]()

## Usage Patterns and Best Practices

### Butterfly Reduction Pattern
Using `warp_shuffle_xor` for efficient reduction without Compute 8.x requirements:

```rust
// [tests/compiletests/ui/warp/warp_shuffle.rs:207-213]()
let mut val = lane_id as i32;
// Stage 1: XOR with distance 16
let (shuffled, _) = warp::warp_shuffle_xor(mask, val, 16, 32);
val += shuffled;
// Repeat for 8, 4, 2, 1...
```

### Best Practices
1.  **Mask Management**: Always use a mask that reflects the active threads. Using `0xFFFFFFFF` is common for full-warp operations [tests/compiletests/ui/warp/warp_shuffle.rs:9]().
2.  **Width Constraints**: For shuffle operations, `width` must be a power of 2 and $\le 32$ [tests/compiletests/ui/warp/warp_shuffle.rs:132]().
3.  **Address Spaces**: Warp operations work on registers. If you need to communicate data in memory, ensure you are aware of the `AddressSpace` (Global, Shared, Local, Constant) [crates/cuda_std/src/ptr.rs:9-18]().

**Sources:** [crates/cuda_std/src/warp.rs:1-260](), [tests/compiletests/ui/warp/warp_shuffle.rs:1-213](), [crates/cuda_std/src/ptr.rs:7-18]()

---

# Page: Atomic Operations

# Atomic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/src/atomic.rs](crates/cuda_std/src/atomic.rs)
- [crates/cuda_std/src/atomic/intrinsics.rs](crates/cuda_std/src/atomic/intrinsics.rs)
- [crates/cuda_std/src/atomic/mid.rs](crates/cuda_std/src/atomic/mid.rs)
- [crates/cuda_std/src/lib.rs](crates/cuda_std/src/lib.rs)
- [crates/cuda_std/src/thread.rs](crates/cuda_std/src/thread.rs)
- [crates/gpu_rand/src/lib.rs](crates/gpu_rand/src/lib.rs)
- [tests/compiletests/ui/atomic/std_atomic_ops.rs](tests/compiletests/ui/atomic/std_atomic_ops.rs)

</details>



## Purpose and Scope

This page describes GPU atomic operations in the Rust-CUDA ecosystem, covering how to perform thread-safe memory access within GPU kernels. Atomic operations are critical for coordination between threads when multiple threads may read and modify the same memory location concurrently.

This page focuses on device-side atomic operations used within kernels. For host-side memory management and synchronization, see [Memory Management](#6.3). For thread coordination primitives like barriers, see [Kernel Development](#5.2).

## Overview

Atomic operations ensure that read-modify-write operations on memory are indivisible, preventing race conditions when multiple GPU threads access the same memory location. The Rust-CUDA implementation supports both standard Rust atomics and CUDA-specific atomic types with additional capabilities like floating-point atomics and address-space scoping.

Every atomic type in `cuda_std` is designed to work on both the CPU (for cross-platform compatibility) and the GPU. However, standard `core::sync::atomic` types are not fully supported on the GPU because they cannot represent CUDA's scope distinctions or hardware-specific float atomics [crates/cuda_std/src/atomic.rs:5-19]().

### Atomic Type Hierarchy

```mermaid
graph TB
    subgraph "Standard Library Atomics"
        StdAtomic["core::sync::atomic"]
        AtomicU32["AtomicU32"]
        AtomicU64["AtomicU64"]
        AtomicUsize["AtomicUsize"]
        AtomicI32["AtomicI32"]
        
        StdAtomic --> AtomicU32
        StdAtomic --> AtomicU64
        StdAtomic --> AtomicUsize
        StdAtomic --> AtomicI32
    end
    
    subgraph "CUDA-Specific Atomics"
        CudaAtomic["cuda_std::atomic"]
        
        GenericScope["Generic Address Space (device)"]
        BlockScope["Block Scope (cta)"]
        SystemScope["System Scope (sys)"]
        
        AtomicF32["AtomicF32"]
        AtomicF64["AtomicF64"]
        BlockAtomicF32["BlockAtomicF32"]
        BlockAtomicF64["BlockAtomicF64"]
        SystemAtomicF32["SystemAtomicF32"]
        SystemAtomicF64["SystemAtomicF64"]
        
        CudaAtomic --> GenericScope
        CudaAtomic --> BlockScope
        CudaAtomic --> SystemScope
        
        GenericScope --> AtomicF32
        GenericScope --> AtomicF64
        BlockScope --> BlockAtomicF32
        BlockScope --> BlockAtomicF64
        SystemScope --> SystemAtomicF32
        SystemScope --> SystemAtomicF64
    end
```

Sources: [crates/cuda_std/src/atomic.rs:76-210](), [tests/compiletests/ui/atomic/std_atomic_ops.rs:1-50]()

### Supported Operations

The following table lists atomic operations available on both standard and CUDA-specific atomic types:

| Operation | Description | Return Value |
|-----------|-------------|--------------|
| `load(order)` | Atomically read value | Current value |
| `store(val, order)` | Atomically write value | None |
| `swap(val, order)` | Exchange value | Previous value |
| `compare_exchange(current, new, success_order, failure_order)` | Conditional exchange | `Result<T, T>` |
| `fetch_add(val, order)` | Add and return old value | Previous value |
| `fetch_sub(val, order)` | Subtract and return old value | Previous value |
| `fetch_and(val, order)` | Bitwise AND and return old value | Previous value |
| `fetch_or(val, order)` | Bitwise OR and return old value | Previous value |
| `fetch_xor(val, order)` | Bitwise XOR and return old value | Previous value |
| `fetch_max(val, order)` | Take maximum and return old value | Previous value |
| `fetch_min(val, order)` | Take maximum and return old value | Previous value |

**Note**: `fetch_nand` is not currently supported on GPU atomics [tests/compiletests/ui/atomic/std_atomic_ops.rs:46-48]().

Sources: [crates/cuda_std/src/atomic.rs:130-180](), [tests/compiletests/ui/atomic/std_atomic_ops.rs:15-48]()

## Address Space Considerations

GPU memory is divided into distinct address spaces. Atomic operations in `cuda_std` allow developers to specify the scope of synchronization, mapping to PTX `.gpu`, `.cta`, and `.sys` scopes [crates/cuda_std/src/atomic/intrinsics.rs:54-108]().

### Address Space Scoping

```mermaid
graph TB
    subgraph "Thread Hierarchy"
        Thread["Individual Thread"]
        Block["Thread Block (CTA)"]
        Device["Device (GPU)"]
        System["System (Host + GPU)"]
        
        Thread --> Block
        Block --> Device
        Device --> System
    end
    
    subgraph "PTX Scopes"
        CTA_Scope[".cta"]
        GPU_Scope[".gpu"]
        SYS_Scope[".sys"]
        
        Block -.-> CTA_Scope
        Device -.-> GPU_Scope
        System -.-> SYS_Scope
    end
    
    subgraph "Atomic Scope Types"
        GenericAtomic["AtomicF32/F64<br/>(Device Scope)"]
        BlockAtomic["BlockAtomicF32/F64<br/>(CTA Scope)"]
        SystemAtomic["SystemAtomicF32/F64<br/>(System Scope)"]
        
        GenericAtomic -.-> GPU_Scope
        BlockAtomic -.-> CTA_Scope
        SystemAtomic -.-> SYS_Scope
    end
```

Sources: [crates/cuda_std/src/atomic/intrinsics.rs:84-108](), [crates/cuda_std/src/atomic.rs:40-50]()

### Generic vs. Scoped Atomics

**Generic/Device atomics** (e.g., `AtomicF32`) synchronize across a single GPU [crates/cuda_std/src/atomic.rs:41-42]().

**Block-scoped atomics** (e.g., `BlockAtomicF32`) are restricted to a single thread block (CTA). These are unsafe because they do not synchronize across the entire GPU, which can lead to data races if used incorrectly [crates/cuda_std/src/atomic.rs:44-46]().

**System-scoped atomics** (e.g., `SystemAtomicF32`) enable synchronization across the entire system, including the host CPU [crates/cuda_std/src/atomic.rs:47-49]().

## Memory Ordering and Fences

Atomic operations follow Rust's `Ordering` semantics. On modern GPUs (Compute Capability 7.0+), these map to specialized instructions like `fence.sc` or `fence.acq_rel`. On older hardware, they are emulated using `membar` instructions [crates/cuda_std/src/atomic/mid.rs:15-69]().

### Fence Implementation

The library provides mid-level fence functions that adapt to the target architecture:

*   **`device_thread_fence(ordering)`**: Synchronizes at the device level [crates/cuda_std/src/atomic/mid.rs:15-31]().
*   **`block_thread_fence(ordering)`**: Synchronizes at the block (CTA) level [crates/cuda_std/src/atomic/mid.rs:34-50]().
*   **`system_thread_fence(ordering)`**: Synchronizes across the whole system [crates/cuda_std/src/atomic/mid.rs:53-69]().

Sources: [crates/cuda_std/src/atomic/mid.rs:15-69](), [crates/cuda_std/src/atomic/intrinsics.rs:9-51]()

## Implementation Architecture

### Data Flow: From Mid-level to Intrinsics

The system uses a layered approach where mid-level functions handle ordering logic and hardware feature detection, calling raw PTX intrinsics.

```mermaid
graph TD
    MidLevel["Mid-level API<br/>(mid.rs: atomic_fetch_add_f32_device)"]
    OrderingCheck{"Check Ordering<br/>& Compute Capability"}
    
    IntrAcqRel["intrinsics.rs:<br/>atomic_fetch_add_acqrel_f32_gpu"]
    IntrRelaxed["intrinsics.rs:<br/>atomic_fetch_add_relaxed_f32_gpu"]
    IntrVolatile["intrinsics.rs:<br/>atomic_fetch_add_volatile_f32_gpu"]
    
    PTX_ASM["asm! macro<br/>(atom.acq_rel.gpu.add.f32)"]
    
    MidLevel --> OrderingCheck
    OrderingCheck -- "AcqRel" --> IntrAcqRel
    OrderingCheck -- "Relaxed" --> IntrRelaxed
    OrderingCheck -- "Legacy/Volatile" --> IntrVolatile
    
    IntrAcqRel --> PTX_ASM
    IntrRelaxed --> PTX_ASM
    IntrVolatile --> PTX_ASM
```

Sources: [crates/cuda_std/src/atomic/mid.rs:182-200](), [crates/cuda_std/src/atomic/intrinsics.rs:200-232]()

### Raw PTX Intrinsics

The `intrinsics.rs` module uses macros to generate raw wrappers around PTX assembly. For example, the `atomic_fetch_op_2_reg!` macro generates functions that map directly to the `atom` PTX instruction [crates/cuda_std/src/atomic/intrinsics.rs:200-232]().

## Usage Patterns

### Standard Atomic Operations

Standard `core::sync::atomic` types can be used in kernels, but they map to generic device-scoped atomics.

```rust
use core::sync::atomic::{AtomicUsize, Ordering};
static GLOBAL: AtomicUsize = AtomicUsize::new(0);

#[kernel]
pub unsafe fn test_kernel() {
    GLOBAL.fetch_add(1, Ordering::Relaxed);
}
```

Sources: [tests/compiletests/ui/atomic/std_atomic_ops.rs:10-26]()

### Floating-Point Atomics

CUDA hardware supports atomic floating-point addition and bitwise operations on floats, which are exposed via `AtomicF32` and `AtomicF64`.

```rust
use cuda_std::atomic::AtomicF32;
use core::sync::atomic::Ordering;

let atomic = AtomicF32::new(0.0);
atomic.fetch_add(1.0, Ordering::Relaxed);
```

Sources: [crates/cuda_std/src/atomic.rs:130-138](), [tests/compiletests/ui/atomic/std_atomic_ops.rs:12-49]()

### Address Space Scoped Atomics

To synchronize only within a block (using Shared Memory), use `BlockAtomic` types.

```rust
use cuda_std::atomic::BlockAtomicF32;
// This will map to PTX: atom.cta.add.f32
```

Sources: [crates/cuda_std/src/atomic.rs:77-210](), [crates/cuda_std/src/atomic/intrinsics.rs:249-253]()

## Limitations and Considerations

1.  **Bit Widths**: CUDA primarily supports 32-bit and 64-bit atomics. While the Rust `nvptx` target may imply support for 8 or 16-bit atomics, using them may lead to traps or bugs [crates/cuda_std/src/atomic.rs:15-17]().
2.  **Hardware Support**: Some operations (like `SeqCst` ordering) require Compute Capability 7.0 or higher for native support; otherwise, they are emulated with fences [crates/cuda_std/src/atomic/mid.rs:17-29]().
3.  **Safety**: Scoped atomics (Block/System) are marked `unsafe` in certain contexts or require careful management to avoid data races across the unsynchronized scopes [crates/cuda_std/src/atomic.rs:52-62]().
4.  **NAND**: `fetch_nand` is not supported [tests/compiletests/ui/atomic/std_atomic_ops.rs:46-48]().

Sources: [crates/cuda_std/src/atomic.rs:5-20](), [crates/cuda_std/src/atomic/mid.rs:15-69]()

---

# Page: Device-Side Macros

# Device-Side Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/CHANGELOG.md](crates/cuda_std/CHANGELOG.md)
- [crates/cuda_std/src/mem.rs](crates/cuda_std/src/mem.rs)
- [crates/cuda_std/src/misc.rs](crates/cuda_std/src/misc.rs)
- [crates/cuda_std/src/ptr.rs](crates/cuda_std/src/ptr.rs)
- [crates/cuda_std/src/shared.rs](crates/cuda_std/src/shared.rs)
- [crates/cuda_std/src/warp.rs](crates/cuda_std/src/warp.rs)
- [crates/cuda_std_macros/src/lib.rs](crates/cuda_std_macros/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/attributes.rs](crates/rustc_codegen_nvvm/src/attributes.rs)
- [tests/compiletests/ui/shared/shared_memory.rs](tests/compiletests/ui/shared/shared_memory.rs)
- [tests/compiletests/ui/warp/warp_shuffle.rs](tests/compiletests/ui/warp/warp_shuffle.rs)

</details>



This document describes the procedural macros provided by `cuda_std` for device-side programming. These macros enable special GPU functionality, enforce constraints, and provide dual-compilation support for functions that can only execute on the GPU.

For information about writing GPU kernels and using kernel attributes, see [Kernel Development](5.2). For details about shared memory allocation macros, see [Shared Memory](5.3).

## Purpose and Scope

Device-side macros are compile-time attributes that transform function and variable declarations to work correctly with the NVVM compiler backend. They serve four primary purposes:

1.  **Kernel Registration**: Mark functions as GPU entry points (`#[kernel]`).
2.  **Platform Gating**: Create dual implementations for GPU-only functions (`#[gpu_only]`).
3.  **Linker Control**: Prevent dead code elimination of externally-referenced functions (`#[externally_visible]`).
4.  **Memory Management**: Explicitly control address space placement for static variables (`#[address_space]`).

All macros are re-exported from `cuda_std_macros` and available through the `cuda_std` crate [crates/cuda_std/src/lib.rs:1-130]().

## Available Macros

The following table summarizes the device-side macros:

| Macro | Purpose | Target | Required Conditions |
| :--- | :--- | :--- | :--- |
| `#[kernel]` | Marks a function as a GPU kernel entry point | Functions | Must be `unsafe`, no return type, `Copy` parameters |
| `#[gpu_only]` | Creates CPU panic stub, cfg-gates for nvptx64 | Functions | None |
| `#[externally_visible]` | Prevents DCE for externally-linked functions | Functions | Must also have `#[no_mangle]` |
| `#[address_space(...)]` | Places static in specific memory address space | `static`/`static mut` | None |

## Macro Processing Pipeline

```mermaid
graph TB
    RustSource["Rust Source Code<br/>with macro attributes"]
    ProcMacroExpansion["Procedural Macro Expansion<br/>cuda_std_macros/lib.rs"]
    AttributeTransform["Attribute Transformation<br/>nvvm_internal attributes"]
    RustcCompile["rustc Compilation<br/>MIR generation"]
    NvvmBackend["NVVM Backend Processing<br/>rustc_codegen_nvvm/attributes.rs"]
    PTXOutput["PTX Output<br/>with kernel metadata"]
    
    RustSource -->|"parse"| ProcMacroExpansion
    ProcMacroExpansion -->|"generates"| AttributeTransform
    AttributeTransform -->|"feeds"| RustcCompile
    RustcCompile -->|"lowers to LLVM IR"| NvvmBackend
    NvvmBackend -->|"reads NvvmAttributes"| PTXOutput
    
    subgraph "Macro Effects"
        KernelEffect["#[kernel]<br/>→ adds #[unsafe(no_mangle)]<br/>→ adds nvvm_internal::kernel<br/>→ validates Copy params"]
        GpuOnlyEffect["#[gpu_only]<br/>→ creates CPU panic stub<br/>→ cfg gates GPU impl"]
        ExternEffect["#[externally_visible]<br/>→ adds nvvm_internal::used<br/>→ prevents DCE"]
        AddrSpaceEffect["#[address_space]<br/>→ adds nvvm_internal::addrspace<br/>→ controls memory placement"]
    end
    
    ProcMacroExpansion -.->|"implements"| KernelEffect
    ProcMacroExpansion -.->|"implements"| GpuOnlyEffect
    ProcMacroExpansion -.->|"implements"| ExternEffect
    ProcMacroExpansion -.->|"implements"| AddrSpaceEffect
```

**Diagram: Macro Processing Pipeline** - Shows how device-side macros transform source code through procedural macro expansion, adding internal attributes that guide the NVVM backend.

Sources: [crates/cuda_std_macros/src/lib.rs:1-233](), [crates/rustc_codegen_nvvm/src/attributes.rs:107-138]()

## The `#[kernel]` Macro

The `#[kernel]` attribute registers a function as a GPU kernel entry point. It performs several transformations and validations to ensure the function meets CUDA kernel requirements.

### Transformations Applied

| Transformation | Purpose |
| :--- | :--- |
| Adds `#[unsafe(no_mangle)]` | Ensures kernel has predictable symbol name for loading [crates/cuda_std_macros/src/lib.rs:26-27]() |
| Adds `nvvm_internal::kernel` | Signals NVVM backend to emit kernel metadata [crates/cuda_std_macros/src/lib.rs:28-29]() |
| Sets `extern "C"` ABI | Guarantees parameter passing convention [crates/cuda_std_macros/src/lib.rs:32]() |
| Injects `Copy` check | Ensures all parameters implement `Copy` [crates/cuda_std_macros/src/lib.rs:34-50]() |

### Validation Rules

The macro enforces these constraints at compile time [crates/cuda_std_macros/src/lib.rs:34-68]():

```rust
// Inserted into kernel function body to check parameters:
fn assert_kernel_parameter_is_copy<T: Copy>() {}
assert_kernel_parameter_is_copy::<ParamType>();

// Error if function is not unsafe
// "Kernel functions must be marked as unsafe"

// Error if function returns a value
// "Kernel functions should not return anything"

// Error if method receiver (self)
// "Kernel functions may not be struct methods"
```

Sources: [crates/cuda_std_macros/src/lib.rs:22-70]()

## The `#[gpu_only]` Macro

The `#[gpu_only]` attribute enables dual-compilation: it creates a panic stub for CPU targets and preserves the original implementation for GPU targets. This allows GPU-specific functions to exist in codebases that compile for both CPU and GPU.

### Dual Implementation Strategy

```mermaid
graph LR
    OriginalFn["Original Function<br/>with #[gpu_only]"]
    
    subgraph "After Macro Expansion"
        CPUStub["CPU Implementation<br/>#[cfg(not(target_arch=nvptx64))]<br/>fn name() { unimplemented!(...) }"]
        GPUImpl["GPU Implementation<br/>#[cfg(target_arch=nvptx64)]<br/>fn name() { /* original body */ }"]
    end
    
    OriginalFn -->|"expands to"| CPUStub
    OriginalFn -->|"expands to"| GPUImpl
    
    CPUBuild["CPU Build<br/>(host code)"]
    GPUBuild["GPU Build<br/>(device code)"]
    
    CPUBuild -.->|"compiles"| CPUStub
    GPUBuild -.->|"compiles"| GPUImpl
```

**Diagram: Dual-Compilation with `#[gpu_only]`** - Shows how the macro creates two conditional implementations.

### Usage Example

Most intrinsics in `cuda_std` use this macro to provide a consistent interface across targets [crates/cuda_std/src/warp.rs:21-23]():

```rust
#[gpu_only]
#[inline(always)]
pub unsafe fn sync_warp(mask: u32) {
    // ... PTX implementation ...
}
```

On CPU, this expands to a function that panics with: `unimplemented!("sync_warp can only be used on the GPU with rustc_codegen_nvvm")` [crates/cuda_std_macros/src/lib.rs:99]().

Sources: [crates/cuda_std_macros/src/lib.rs:77-109](), [crates/cuda_std/src/warp.rs:21-32]()

## The `#[externally_visible]` Macro

The `#[externally_visible]` attribute prevents dead code elimination (DCE) for functions that are referenced by external PTX/CUBIN modules. This was introduced in version 0.2.0 to support linking with other PTX files [crates/cuda_std/CHANGELOG.md:23-25]().

### Requirements and Behavior

The macro enforces that the function is also `#[no_mangle]` [crates/cuda_std_macros/src/lib.rs:124-127]():

```rust
assert!(
    func.attrs.iter().any(|a| a.path().is_ident("no_mangle")),
    "#[externally_visible] function should also be #[no_mangle]"
);
```

It adds the internal attribute [crates/cuda_std_macros/src/lib.rs:129]():
```rust
#[cfg_attr(target_os = "cuda", nvvm_internal::used)]
```

This is parsed by `NvvmAttributes::parse` in the codegen backend to set the `used` flag [crates/rustc_codegen_nvvm/src/attributes.rs:121-122]().

Sources: [crates/cuda_std_macros/src/lib.rs:118-133](), [crates/rustc_codegen_nvvm/src/attributes.rs:121-122]()

## The `#[address_space]` Macro

The `#[address_space]` attribute explicitly controls which memory address space a static variable is placed in. While the NVVM backend handles address space placement implicitly for most cases, this macro enables advanced users to override the default behavior [crates/cuda_std_macros/src/lib.rs:207-209]().

### CUDA Address Spaces

The macro maps keywords to specific LLVM address space integers [crates/cuda_std_macros/src/lib.rs:219-226]():

| Keyword | Address Space ID | Purpose |
| :--- | :--- | :--- |
| `global` | 1 | Device-wide accessible memory |
| `shared` | 3 | Thread block-local fast memory |
| `constant` | 4 | Read-only device memory |
| `local` | 5 | Thread-local memory |

### Usage in Shared Memory

The primary use case is for static shared memory allocations [crates/cuda_std_macros/src/lib.rs:145-157]():

```rust
#[kernel]
pub unsafe fn reverse_array(d: *mut u32, n: usize) {
    #[address_space(shared)]
    static mut S: [MaybeUninit<u32>; 64] = [const { MaybeUninit::uninit() }; 64];
    // ...
}
```

This expands to `#[cfg_attr(target_os = "cuda", nvvm_internal::addrspace(3))]` [crates/cuda_std_macros/src/lib.rs:228-229](), which the codegen uses to place the static in the `.shared` PTX section [crates/rustc_codegen_nvvm/src/attributes.rs:123-134]().

### Dynamic Shared Memory

For dynamic shared memory, the `dynamic_shared_mem<T>()` function uses the `nvvm_internal::addrspace(3)` attribute directly on an `extern "C"` block [crates/cuda_std/src/shared.rs:12-24]():

```rust
#[gpu_only]
pub fn dynamic_shared_mem<T>() -> *mut T {
    unsafe extern "C" {
        #[nvvm_internal::addrspace(3)]
        #[link_name = "_Zcuda_std_dyn_shared"]
        static DYN_SHARED: ::core::cell::UnsafeCell<u128>;
    }
    unsafe { DYN_SHARED.get() as *mut T }
}
```

Sources: [crates/cuda_std_macros/src/lib.rs:207-233](), [crates/cuda_std/src/shared.rs:1-29](), [crates/rustc_codegen_nvvm/src/attributes.rs:123-134]()

## Macro Implementation Architecture

```mermaid
graph TB
    CudaStdMacros["cuda_std_macros crate<br/>crates/cuda_std_macros/src/lib.rs"]
    Syn["syn crate<br/>AST parsing"]
    Quote["quote crate<br/>Code generation"]
    
    CodegenAttr["Codegen Attributes<br/>rustc_codegen_nvvm/src/attributes.rs"]
    NvvmAttrs["NvvmAttributes struct"]
    
    CudaStdMacros -->|"uses"| Syn
    CudaStdMacros -->|"uses"| Quote
    
    CudaStdMacros -->|"emits"| InternalAttr["nvvm_internal::* attributes"]
    InternalAttr -->|"parsed by"| NvvmAttrs
    NvvmAttrs -->|"consumed by"| CodegenAttr
    
    subgraph "Macro Logic"
        KernelFn["kernel() [L22]"]
        GpuOnlyFn["gpu_only() [L77]"]
        ExternFn["externally_visible() [L118]"]
        AddrSpaceFn["address_space() [L207]"]
    end
    
    CudaStdMacros -.->|"implements"| KernelFn
    CudaStdMacros -.->|"implements"| GpuOnlyFn
    CudaStdMacros -.->|"implements"| ExternFn
    CudaStdMacros -.->|"implements"| AddrSpaceFn
```

**Diagram: Macro Implementation Architecture** - Shows the flow from procedural macro definition to backend consumption.

Sources: [crates/cuda_std_macros/src/lib.rs:1-233](), [crates/rustc_codegen_nvvm/src/attributes.rs:107-138]()

---

# Page: Host-Side Programming

# Host-Side Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust/CHANGELOG.md](crates/cust/CHANGELOG.md)
- [crates/cust/Cargo.toml](crates/cust/Cargo.toml)
- [crates/cust/src/context/legacy.rs](crates/cust/src/context/legacy.rs)
- [crates/cust/src/context/mod.rs](crates/cust/src/context/mod.rs)
- [crates/cust/src/event.rs](crates/cust/src/event.rs)
- [crates/cust/src/graph.rs](crates/cust/src/graph.rs)
- [crates/cust/src/link.rs](crates/cust/src/link.rs)
- [crates/cust/src/memory/array.rs](crates/cust/src/memory/array.rs)
- [crates/cust/src/memory/mod.rs](crates/cust/src/memory/mod.rs)
- [crates/cust/src/module.rs](crates/cust/src/module.rs)
- [crates/cust/src/stream.rs](crates/cust/src/stream.rs)

</details>



This page provides an overview of host-side programming using the `cust` library. Host-side programming refers to code that runs on the CPU and orchestrates GPU work by managing CUDA contexts, allocating device memory, loading compiled kernels, and launching GPU operations.

For information about writing GPU kernels themselves, see [Device-Side Programming](#5). For information about compiling Rust code to PTX, see [Build System](#4).

## Purpose and Scope

The `cust` library provides safe, ergonomic Rust bindings to the CUDA Driver API, enabling host applications to:

- Initialize CUDA contexts and manage GPU devices [crates/cust/src/context/mod.rs:1-32]()
- Allocate and transfer memory between host and device [crates/cust/src/memory/mod.rs:1-14]()
- Load compiled PTX/CUBIN modules containing GPU kernels [crates/cust/src/module.rs:131-167]()
- Launch kernels asynchronously on GPU streams [crates/cust/src/stream.rs:1-12]()
- Synchronize operations using events [crates/cust/src/event.rs:1-12]()
- Manage specialized memory types (textures, surfaces, arrays) [crates/cust/src/memory/array.rs:1-5]()

This page introduces the architecture and key concepts. Detailed information about specific subsystems is available in the child pages ([cust Library Overview](#6.1) through [Textures, Surfaces, and Arrays](#6.7)).

Sources: [crates/cust/src/lib.rs](), [crates/cust/CHANGELOG.md:1-163](), [crates/cust/src/context/mod.rs:1-32](), [crates/cust/src/memory/mod.rs:1-14](), [crates/cust/src/module.rs:131-167](), [crates/cust/src/stream.rs:1-12](), [crates/cust/src/event.rs:1-12](), [crates/cust/src/memory/array.rs:1-5]()

## Library Architecture

The host-side functionality is organized into three layered crates:

```mermaid
graph TB
    UserCode["User Application<br/>(main.rs)"]
    Cust["cust<br/>Safe high-level API"]
    CustCore["cust_core<br/>Shared traits (no_std)"]
    CustRaw["cust_raw<br/>Raw FFI bindings"]
    DriverAPI["CUDA Driver API<br/>(libcuda.so / nvcuda.dll)"]
    
    UserCode -->|uses| Cust
    Cust -->|depends on| CustCore
    Cust -->|wraps| CustRaw
    CustRaw -->|FFI calls| DriverAPI
    
    CustCore -.->|shared by<br/>device code| DeviceCode["Device Kernels<br/>(cuda_std)"]
```

**Diagram: The three-layer architecture of host-side CUDA support**

Sources: [crates/cust/Cargo.toml:1-42](), [crates/cust/Cargo.toml:15-17](), [crates/cust/src/memory/mod.rs:95-96]()

### Layer Descriptions

| Layer | Purpose | Key Features |
|-------|---------|-------------|
| **`cust`** | Safe high-level API | Memory safety, RAII wrappers, ergonomic types like `DeviceBox<T>`, `Stream`, `Module` [crates/cust/Cargo.toml:11-12]() |
| **`cust_core`** | Shared core traits | `DeviceCopy` trait, `#![no_std]` compatible, usable in both host and device code [crates/cust/CHANGELOG.md:50-54]() |
| **`cust_raw`** | Raw FFI bindings | Direct bindings to `cuMemAlloc`, `cuLaunchKernel`, etc., generated via bindgen [crates/cust/Cargo.toml:17-17]() |

Sources: [crates/cust/Cargo.toml:11-17](), [crates/cust/CHANGELOG.md:50-54](), [crates/cust/src/memory/mod.rs:1-97]()

## Core Subsystems

The `cust` library is organized into several key modules, each managing a distinct aspect of GPU interaction:

```mermaid
graph LR
    subgraph "cust Library"
        Context["context<br/>Context, CurrentContext"]
        Memory["memory<br/>DeviceBox, DeviceBuffer<br/>UnifiedBuffer, LockedBuffer"]
        Stream["stream<br/>Stream, StreamFlags"]
        Event["event<br/>Event, EventFlags"]
        Module["module<br/>Module, Function"]
        Array["memory::array<br/>ArrayObject"]
        Texture["texture<br/>Texture"]
        Surface["surface<br/>Surface"]
    end
    
    Context -->|provides execution environment for| Stream
    Context -->|owns allocations in| Memory
    Stream -->|launches functions from| Module
    Stream -->|synchronized by| Event
    Memory -->|can be bound as| Texture
    Array -->|backs| Texture
    Array -->|backs| Surface
```

**Diagram: Key modules in the cust library and their relationships**

Sources: [crates/cust/src/lib.rs](), [crates/cust/src/memory/mod.rs:1-97](), [crates/cust/src/stream.rs:1-60](), [crates/cust/src/context/mod.rs:1-35]()

### Subsystem Overview

| Module | Primary Types | Purpose |
|--------|--------------|---------|
| **`context`** | `Context`, `ContextFlags` | Manage CUDA execution contexts (similar to CPU processes) [crates/cust/src/context/mod.rs:1-32]() |
| **`memory`** | `DeviceBox<T>`, `DeviceBuffer<T>`, `UnifiedBuffer<T>`, `LockedBuffer<T>` | Allocate and transfer memory between host and device [crates/cust/src/memory/mod.rs:1-50]() |
| **`stream`** | `Stream`, `StreamFlags` | Create asynchronous work queues for the GPU [crates/cust/src/stream.rs:1-12]() |
| **`event`** | `Event`, `EventFlags`, `EventStatus` | Track completion and measure timing of GPU operations [crates/cust/src/event.rs:1-12]() |
| **`module`** | `Module`, `Function`, `ModuleJitOption` | Load compiled kernels and access device functions [crates/cust/src/module.rs:1-20]() |
| **`link`** | `Linker` | Link multiple PTX/CUBIN files into a single module [crates/cust/src/link.rs:1-12]() |
| **`memory::array`** | `ArrayObject`, `ArrayDescriptor`, `ArrayFormat` | Create multi-dimensional arrays for texture/surface binding [crates/cust/src/memory/array.rs:1-26]() |
| **`graph`** | `KernelInvocation`, `GraphNode` | Manage CUDA Graphs for deterministic execution [crates/cust/src/graph.rs:1-16]() |

Sources: [crates/cust/src/context/mod.rs:1-32](), [crates/cust/src/memory/mod.rs:1-50](), [crates/cust/src/stream.rs:1-12](), [crates/cust/src/event.rs:1-12](), [crates/cust/src/module.rs:1-20](), [crates/cust/src/link.rs:1-12](), [crates/cust/src/memory/array.rs:1-26](), [crates/cust/src/graph.rs:1-16]()

## Typical Workflow

A typical host application follows this lifecycle:

```mermaid
sequenceDiagram
    participant App as Host Application
    participant Init as cust::init / quick_init
    participant Ctx as Context
    participant Mem as DeviceBuffer<T>
    participant Mod as Module
    participant Func as Function
    participant Stream as Stream
    participant Event as Event
    
    App->>Init: Initialize CUDA driver
    Init-->>App: Ok(())
    
    App->>Ctx: Context::new(device)
    Ctx-->>App: Context handle
    
    App->>Mem: DeviceBuffer::from_slice(&host_data)
    Mem-->>App: DeviceBuffer<T>
    
    App->>Mod: Module::from_ptx(ptx_string, &[])
    Mod-->>App: Module handle
    
    App->>Mod: module.get_function("kernel_name")
    Mod-->>Func: Function handle
    
    App->>Stream: Stream::new(StreamFlags::NON_BLOCKING, None)
    Stream-->>App: Stream handle
    
    App->>Event: Event::new(EventFlags::DEFAULT)
    Event-->>App: Event handle
    
    App->>Event: event.record(&stream)
    App->>Func: launch!(kernel<<<grid, block, 0, stream>>>(...))
    App->>Event: event.synchronize()
    
    App->>Mem: buffer.copy_to(&mut host_result)
    Mem-->>App: Results copied back
    
    Note over App,Event: Resources cleaned up automatically<br/>via RAII when dropped
```

**Diagram: Typical lifecycle of a CUDA application using cust**

Sources: [crates/cust/src/lib.rs](), [crates/cust/src/context/mod.rs:33-44](), [crates/cust/src/memory/mod.rs:1-14](), [crates/cust/src/module.rs:131-151](), [crates/cust/src/stream.rs:69-110]()

### Initialization Pattern

The most common initialization pattern uses `quick_init()` [crates/cust/CHANGELOG.md:47-48]().

For more control:

```rust
// Manual initialization with specific device and flags
cust::init(CudaFlags::empty())?;
let device = Device::get_device(0)?;
let context = Context::new(device)?;
```

Sources: [crates/cust/src/context/mod.rs:33-44](), [crates/cust/CHANGELOG.md:47-48]()

## Key Design Patterns

### RAII Resource Management

All GPU resources implement RAII. When a `Context`, `Module`, `Stream`, or `DeviceBuffer` is dropped, it automatically cleans up the underlying CUDA resource:

- `Context` manages reference counting for primary contexts [crates/cust/src/context/mod.rs:17-31]()
- `Module` wraps `CUmodule` [crates/cust/src/module.rs:18-21]()
- `Stream` wraps `CUstream` [crates/cust/src/stream.rs:61-64]()
- `Linker` wraps `CUlinkState` and calls `cuLinkDestroy` on drop [crates/cust/src/link.rs:138-144]()

Sources: [crates/cust/src/context/mod.rs:17-31](), [crates/cust/src/module.rs:18-21](), [crates/cust/src/stream.rs:61-64](), [crates/cust/src/link.rs:138-144]()

### Thread Safety

Most cust types implement `Send` and `Sync`, enabling safe multi-threaded access [crates/cust/CHANGELOG.md:113-115]():

```rust
unsafe impl Send for Module {}
unsafe impl Sync for Module {}

unsafe impl Send for Stream {}
unsafe impl Sync for Stream {}
```

Sources: [crates/cust/src/module.rs:23-24](), [crates/cust/src/stream.rs:66-67](), [crates/cust/src/link.rs:18-19](), [crates/cust/src/event.rs:71-72](), [crates/cust/CHANGELOG.md:113-115]()

## Memory Model

```mermaid
graph TB
    subgraph Host["Host Memory Space"]
        HostVec["Vec<T><br/>(pageable)"]
        LockedBuf["LockedBuffer<T><br/>(page-locked)"]
    end
    
    subgraph Device["Device Memory Space"]
        DevBox["DeviceBox<T><br/>(single value)"]
        DevBuf["DeviceBuffer<T><br/>(array)"]
        DevSlice["DeviceSlice<T><br/>(borrowed slice)"]
    end
    
    subgraph Unified["Unified Memory Space"]
        UniBuf["UnifiedBuffer<T><br/>(accessible from both)"]
    end
    
    subgraph Specialized["Specialized GPU Memory"]
        Arr["ArrayObject<br/>(multi-dimensional)"]
        Tex["Texture<br/>(sampled access)"]
        Surf["Surface<br/>(read/write access)"]
    end
    
    HostVec -->|"copy_to/from"| DevBuf
    LockedBuf -->|"copy_to/from"| DevBuf
    DevBuf -.->|"as_slice()"| DevSlice
    Arr -->|"bind"| Tex
    Arr -->|"bind"| Surf
```

**Diagram: Memory types and their relationships in cust**

Sources: [crates/cust/src/memory/mod.rs:1-58](), [crates/cust/src/memory/array.rs:1-26](), [crates/cust/CHANGELOG.md:9-16]()

### Memory Type Selection Guide

| Use Case | Recommended Type | Reason |
|----------|-----------------|--------|
| Single GPU value | `DeviceBox<T>` | Allocation for one element [crates/cust/src/memory/mod.rs:8-14]() |
| Array of GPU values | `DeviceBuffer<T>` | Contiguous allocation for arrays [crates/cust/src/memory/mod.rs:8-14]() |
| Borrowing GPU memory | `DeviceSlice<T>` | Represented as `[()]` for safety [crates/cust/CHANGELOG.md:9-10]() |
| Host/Device shared | `UnifiedBuffer<T>` | Seamless migration between RAM and VRAM [crates/cust/src/memory/mod.rs:15-25]() |
| Optimized transfers | `LockedBuffer<T>` | Page-locked for direct DMA [crates/cust/src/memory/mod.rs:40-49]() |
| Texture/Surface data | `ArrayObject` | Specialized format for hardware units [crates/cust/src/memory/array.rs:1-5]() |

Sources: [crates/cust/src/memory/mod.rs:1-58](), [crates/cust/CHANGELOG.md:9-10]()

## Asynchronous Execution Model

CUDA operations can execute asynchronously on streams, allowing overlapping of computation and data transfer [crates/cust/src/stream.rs:1-12]():

### Stream Ordering Guarantees

- Operations within a single stream execute in order [crates/cust/src/stream.rs:7-8]()
- Operations across different streams may execute concurrently [crates/cust/src/stream.rs:8-9]()
- `Event` objects provide synchronization and timing [crates/cust/src/event.rs:1-9]()
- `Stream::add_callback` executes host code after stream work [crates/cust/src/stream.rs:149-159]()

Sources: [crates/cust/src/stream.rs:1-12](), [crates/cust/src/stream.rs:149-159](), [crates/cust/src/event.rs:1-9]()

## Module and Kernel Management

PTX or CUBIN modules are loaded and managed through the `Module` type:

```mermaid
graph TB
    PTXFile["PTX String<br/>or File"]
    CubinFile["CUBIN Bytes"]
    FatbinFile["Fatbin Bytes"]
    
    PTXFile -->|"Module::from_ptx()"| ModLoad["Module Loading"]
    CubinFile -->|"Module::from_cubin()"| ModLoad
    FatbinFile -->|"Module::from_fatbin()"| ModLoad
    
    ModLoad --> Module["Module<br/>(CUmodule)"]
    
    Module -->|"get_function(name)"| Func["Function<br/>(CUfunction)"]
    
    Func -->|"launch! macro"| Kernel["cuLaunchKernel"]
```

**Diagram: Module loading and kernel retrieval flow**

Sources: [crates/cust/src/module.rs:131-167](), [crates/cust/src/module.rs:169-183](), [crates/cust/src/module.rs:205-220](), [crates/cust/CHANGELOG.md:110-112]()

### JIT Compilation Options

When loading PTX, the driver performs Just-In-Time (JIT) compilation. Options are specified via `ModuleJitOption` [crates/cust/src/module.rs:49-69]():

| Option | Purpose |
|--------|---------|
| `MaxRegisters(u32)` | Limit register usage per thread [crates/cust/src/module.rs:53-54]() |
| `OptLevel(OptLevel)` | Set optimization level (O0-O4) [crates/cust/src/module.rs:29-35]() |
| `Target(CUjit_target)` | Specify target architecture [crates/cust/src/module.rs:60-61]() |
| `Fallback(JitFallback)` | Control compatibility fallback strategy [crates/cust/src/module.rs:41-47]() |

Sources: [crates/cust/src/module.rs:29-69]()

## Context Management

The `cust` library uses **primary context management** by default, which simplifies interoperability with runtime API libraries like cuBLAS [crates/cust/src/context/mod.rs:17-31]():

- `Context::new(device)` retains the primary context [crates/cust/CHANGELOG.md:43-44]().
- Primary contexts are reference-counted [crates/cust/src/context/mod.rs:18-20]().
- Legacy stack-based management is available in `cust::context::legacy` [crates/cust/src/context/mod.rs:33-34]().

Sources: [crates/cust/src/context/mod.rs:1-44](), [crates/cust/src/context/legacy.rs:1-15](), [crates/cust/CHANGELOG.md:38-48]()

## Summary

The `cust` library provides a safe, ergonomic interface to the CUDA Driver API, organized into specialized modules for:

- **Context management**: Initialize execution environments [Context Management](#6.2)
- **Memory management**: Type-safe allocation and transfer [Memory Management](#6.3)
- **Stream management**: Asynchronous work queues [Streams and Asynchronous Execution](#6.4)
- **Event synchronization**: Dependency tracking and timing [Events and Synchronization](#6.5)
- **Module loading**: JIT compilation and kernel access [Module Loading and Kernel Launching](#6.6)
- **Specialized memory**: Arrays, textures, and surfaces [Textures, Surfaces, and Arrays](#6.7)

For detailed information about each subsystem, see the child pages:
- [cust Library Overview](#6.1)
- [Context Management](#6.2)
- [Memory Management](#6.3)
- [Streams and Asynchronous Execution](#6.4)
- [Events and Synchronization](#6.5)
- [Module Loading and Kernel Launching](#6.6)
- [Textures, Surfaces, and Arrays](#6.7)

Sources: [crates/cust/src/lib.rs](), [crates/cust/CHANGELOG.md:1-163]()

---

# Page: cust Library Overview

# cust Library Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust/CHANGELOG.md](crates/cust/CHANGELOG.md)
- [crates/cust/Cargo.toml](crates/cust/Cargo.toml)
- [crates/cust/resources/add.cubin](crates/cust/resources/add.cubin)
- [crates/cust/resources/add.fatbin](crates/cust/resources/add.fatbin)
- [crates/cust/src/error.rs](crates/cust/src/error.rs)
- [crates/cust/src/function.rs](crates/cust/src/function.rs)
- [crates/cust/src/lib.rs](crates/cust/src/lib.rs)
- [crates/cust/src/memory/mod.rs](crates/cust/src/memory/mod.rs)
- [crates/cust/src/memory/pointer.rs](crates/cust/src/memory/pointer.rs)
- [crates/cust_core/Cargo.toml](crates/cust_core/Cargo.toml)
- [crates/cust_core/src/lib.rs](crates/cust_core/src/lib.rs)
- [crates/cust_raw/Cargo.toml](crates/cust_raw/Cargo.toml)
- [crates/cust_raw/build/callbacks.rs](crates/cust_raw/build/callbacks.rs)
- [crates/cust_raw/build/main.rs](crates/cust_raw/build/main.rs)

</details>



## Purpose and Scope

The `cust` library is the primary host-side runtime for interacting with NVIDIA GPUs through the CUDA Driver API. It provides safe, ergonomic Rust wrappers around low-level CUDA operations including device context management, memory allocation and transfer, kernel launching, and asynchronous execution control [crates/cust/src/lib.rs:1-11]().

This page covers the overall architecture of `cust` and its relationship to the underlying `cust_raw` FFI bindings and `cust_core` shared types. For specific functionality:
- Context initialization and management: see [6.2 Context Management]()
- Memory types and operations: see [6.3 Memory Management]()
- Asynchronous execution: see [6.4 Streams and Asynchronous Execution]()
- Module and kernel operations: see [6.6 Module Loading and Kernel Launching]()

**Sources:** [crates/cust/Cargo.toml:1-42](), [crates/cust/src/lib.rs:1-11](), [crates/cust/src/memory/mod.rs:1-75]()

---

## Layered Architecture

The `cust` ecosystem is organized into three layers, each serving a distinct purpose in the abstraction hierarchy:

### Diagram: Layered Architecture
```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["User Application Code"]
    end
    
    subgraph "High-Level Safe API - [cust]"
        QuickInit["quick_init()"]
        Context["Context"]
        Module["Module"]
        Function["Function"]
        Stream["Stream"]
        Event["Event"]
        DeviceBox["DeviceBox<T>"]
        DeviceBuffer["DeviceBuffer<T>"]
        UnifiedBox["UnifiedBox<T>"]
        LockedBuffer["LockedBuffer<T>"]
        ArrayObject["ArrayObject"]
        LaunchMacro["launch! macro"]
    end
    
    subgraph "Shared Core - [cust_core]"
        DeviceCopy["DeviceCopy trait"]
        DeviceCopyDerive["#[derive(DeviceCopy)]"]
    end
    
    subgraph "Low-Level FFI - [cust_raw]"
        DriverSys["driver_sys module"]
        CUresult["CUresult"]
        CUdevice["CUdevice"]
        CUcontext["CUcontext"]
        CUmodule["CUmodule"]
        CUfunction["CUfunction"]
        CUstream["CUstream"]
        CUdeviceptr["CUdeviceptr"]
        BindgenBindings["bindgen-generated bindings"]
    end
    
    subgraph "CUDA Driver API"
        LibCuda["libcuda.so / nvcuda.dll"]
    end
    
    UserCode -->|uses| QuickInit
    UserCode -->|uses| Context
    UserCode -->|uses| DeviceBox
    UserCode -->|uses| LaunchMacro
    UserCode -->|derives| DeviceCopyDerive
    
    QuickInit -->|calls| Context
    Context -->|wraps| CUcontext
    Module -->|wraps| CUmodule
    Function -->|wraps| CUfunction
    Stream -->|wraps| CUstream
    DeviceBox -->|contains| CUdeviceptr
    
    DeviceCopy -.->|used by| DeviceBox
    DeviceCopy -.->|used by| DeviceBuffer
    
    DriverSys -->|links to| LibCuda
    CUresult -->|defined in| DriverSys
    CUcontext -->|defined in| DriverSys
    BindgenBindings -->|generates| DriverSys
```
**Sources:** [crates/cust/Cargo.toml:15-19](), [crates/cust/src/lib.rs:77-123](), [crates/cust_raw/build/main.rs:111-159](), [crates/cust_core/src/lib.rs:1-71]()

### cust - High-Level Safe API
The `cust` crate provides the user-facing API with Rust's safety guarantees [crates/cust/src/lib.rs:1-2](). It wraps raw CUDA handles in types that implement RAII (Resource Acquisition Is Initialization), provide lifetime management, and expose idiomatic Rust interfaces [crates/cust/CHANGELOG.md:113-115](). All public APIs perform error checking and return `Result` types [crates/cust/src/error.rs:118-120]().

### cust_core - Shared Core Types
The `cust_core` crate is a `#![no_std]` library that defines types and traits usable in both host and device code [crates/cust/CHANGELOG.md:50-53](). Its primary export is the `DeviceCopy` trait, which marks types as safe to transfer between host and device memory [crates/cust_core/src/lib.rs:10-14](). This separation allows GPU kernel crates to derive `DeviceCopy` without depending on the full `cust` library [crates/cust/CHANGELOG.md:52-53]().

### cust_raw - FFI Bindings
The `cust_raw` crate contains low-level foreign function interface bindings to the CUDA Driver API, generated at build time using `bindgen` [crates/cust_raw/build/main.rs:1-11](). It exposes raw C types (e.g., `CUdeviceptr`, `CUfunction`) and function pointers without safety wrappers [crates/cust_raw/build/main.rs:119-159](). Most users interact with `cust_raw` only indirectly through `cust`.

---

## Core Module Structure

The `cust` library organizes functionality into several key modules:

### Diagram: Code Entity Map
```mermaid
graph LR
    subgraph "cust crate modules"
        context["context"]
        device["device"]
        module_mod["module"]
        stream["stream"]
        event["event"]
        memory["memory"]
        function["function"]
        error["error"]
        link["link"]
    end
    
    subgraph "memory submodules"
        device_mem["device::DeviceBox, DeviceBuffer, DeviceSlice"]
        unified["unified::UnifiedBox, UnifiedBuffer"]
        locked["locked::LockedBuffer, LockedBox"]
        malloc["malloc::cuda_malloc, cuda_free"]
        pointer["pointer::DevicePointer, UnifiedPointer"]
        array["array::ArrayObject"]
    end
    
    subgraph "Key Types"
        Context["Context"]
        Device["Device"]
        Module["Module"]
        Function["Function"]
        Stream["Stream"]
        Event["Event"]
        CudaError["CudaError"]
        Linker["Linker"]
    end
    
    memory -->|contains| device_mem
    memory -->|contains| unified
    memory -->|contains| locked
    memory -->|contains| malloc
    memory -->|contains| pointer
    memory -->|contains| array
    
    context -->|exports| Context
    device -->|exports| Device
    module_mod -->|exports| Module
    function -->|exports| Function
    stream -->|exports| Stream
    event -->|exports| Event
    error -->|exports| CudaError
    link -->|exports| Linker
```
**Sources:** [crates/cust/src/lib.rs:58-75](), [crates/cust/src/memory/mod.rs:76-88]()

| Module | Primary Types | Purpose |
|--------|---------------|---------|
| `context` | `Context` | Manages CUDA execution contexts using primary context model [crates/cust/src/lib.rs:79]() |
| `device` | `Device` | Represents physical GPU devices and their properties [crates/cust/src/lib.rs:80]() |
| `module` | `Module` | Loads PTX/CUBIN/Fatbin code and manages kernel functions [crates/cust/src/lib.rs:69]() |
| `function` | `Function` | Represents individual GPU kernel functions [crates/cust/src/function.rs:7-11]() |
| `stream` | `Stream` | Manages asynchronous execution queues [crates/cust/src/lib.rs:71]() |
| `event` | `Event` | Synchronization primitives and timing [crates/cust/src/lib.rs:60]() |
| `memory` | `DeviceBox`, `DeviceBuffer`, etc. | Memory allocation and transfer operations [crates/cust/src/memory/mod.rs:10-22]() |
| `error` | `CudaError` | Error types and result handling [crates/cust/src/error.rs:21-91]() |
| `link` | `Linker` | Links multiple modules together at runtime [crates/cust/src/lib.rs:67]() |

---

## Initialization Patterns

### Quick Initialization with quick_init()
The simplest way to start using `cust` is through `quick_init()`, which initializes the CUDA Driver API and returns a `Context` for device 0 [crates/cust/src/lib.rs:117-123]():

```rust
// Typical usage pattern
let _context = cust::quick_init()?;
// Context is now active and will be cleaned up on drop
```

This function:
1. Calls `init(CudaFlags::empty())` which invokes `cuInit(0)` [crates/cust/src/lib.rs:103-105]().
2. Selects device 0 via `Device::get_device(0)` [crates/cust/src/lib.rs:119]().
3. Creates and activates a primary context via `Context::new(device)` [crates/cust/src/lib.rs:120]().
4. Sets default scheduler flags (`SCHED_AUTO`) [crates/cust/src/lib.rs:121]().

**Sources:** [crates/cust/src/lib.rs:103-123]()

### Manual Initialization
For more control (multi-GPU scenarios, specific device selection, context flags), manual initialization provides full control:

### Diagram: Initialization Sequence
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "cust::init()"
    participant Device as "Device"
    participant Context as "Context"
    participant Driver as "CUDA Driver (cust_raw)"
    
    App->>Init: "init(CudaFlags::empty())"
    Init->>Driver: "cuInit(0)"
    Driver-->>Init: "success"
    Init-->>App: "Ok(())"
    
    App->>Device: "Device::get_device(n)"
    Device->>Driver: "cuDeviceGet()"
    Driver-->>Device: "device handle"
    Device-->>App: "Device"
    
    App->>Context: "Context::new(device)"
    Context->>Driver: "cuDevicePrimaryCtxRetain()"
    Driver-->>Context: "context handle"
    Context->>Driver: "cuCtxSetCurrent()"
    Context-->>App: "Context"
```
**Sources:** [crates/cust/src/lib.rs:103-123](), [crates/cust/CHANGELOG.md:34-48]()

---

## Primary Context Model

Starting in version 0.3.0, `cust` uses CUDA's primary context APIs instead of the legacy `cuCtxCreate` APIs [crates/cust/CHANGELOG.md:37-41](). This change was made to:

1. **Improve library interoperability** - Primary contexts are shared across libraries (cuBLAS, cuFFT, etc.), preventing conflicts [crates/cust/CHANGELOG.md:40-41]().
2. **Simplify context management** - No need for manual context stack manipulation [crates/cust/CHANGELOG.md:41-42]().
3. **Align with NVIDIA's recommendations** - Modern Driver API documentation recommends primary contexts for application-level state [crates/cust/CHANGELOG.md:39-40]().

Legacy context APIs remain available in `cust::context::legacy` for specific use cases [crates/cust/CHANGELOG.md:47-48]().

**Sources:** [crates/cust/CHANGELOG.md:37-48]()

---

## Memory Type Overview

`cust` provides multiple memory types for different use cases [crates/cust/src/memory/mod.rs:6-58]():

### Diagram: Memory Type Relationships
```mermaid
graph TB
    subgraph "Device-Only Memory"
        DeviceBox["DeviceBox&lt;T&gt;<br/>Single value on device"]
        DeviceBuffer["DeviceBuffer&lt;T&gt;<br/>Contiguous array on device"]
        DeviceSlice["DeviceSlice&lt;T&gt;<br/>Borrowed slice view"]
        DevicePointer["DevicePointer&lt;T&gt;<br/>Raw device pointer"]
    end
    
    subgraph "Unified Memory"
        UnifiedBox["UnifiedBox&lt;T&gt;<br/>Accessible from host and device"]
        UnifiedBuffer["UnifiedBuffer&lt;T&gt;<br/>Array accessible from both"]
    end
    
    subgraph "Page-Locked Host Memory"
        LockedBuffer["LockedBuffer&lt;T&gt;<br/>Pinned host memory"]
        LockedBox["LockedBox&lt;T&gt;<br/>Single pinned value"]
    end
    
    DeviceBuffer -->|"as_slice()"| DeviceSlice
    DeviceSlice -->|"as_device_ptr()"| DevicePointer
    DeviceBox -->|"as_device_ptr()"| DevicePointer
    
    UnifiedBox -.->|"can be passed to kernels"| DevicePointer
    UnifiedBuffer -.->|"can be passed to kernels"| DevicePointer
```
**Sources:** [crates/cust/src/memory/mod.rs:6-58](), [crates/cust/src/memory/pointer.rs:26-56]()

| Type | Accessible From | Use Case |
|------|-----------------|----------|
| `DeviceBox<T>` | GPU only | Single values in device memory [crates/cust/src/memory/mod.rs:10-11]() |
| `DeviceBuffer<T>` | GPU only | Arrays in device memory (most common) [crates/cust/src/memory/mod.rs:11-12]() |
| `DeviceSlice<T>` | GPU only | Borrowed view of device memory [crates/cust/src/memory/mod.rs:12-13]() |
| `UnifiedBox<T>` | CPU and GPU | Single values with automatic migration [crates/cust/src/memory/mod.rs:20-22]() |
| `UnifiedBuffer<T>` | CPU and GPU | Arrays with automatic migration [crates/cust/src/memory/mod.rs:20-22]() |
| `LockedBuffer<T>` | CPU (pinned) | Fast host-to-device transfers [crates/cust/src/memory/mod.rs:48-49]() |

All device memory types require `T: DeviceCopy`, a marker trait indicating the type is safe for bitwise copying to GPU memory [crates/cust_core/src/lib.rs:10-14]().

**Sources:** [crates/cust/src/memory/mod.rs:1-89](), [crates/cust/CHANGELOG.md:124-129]()

---

## Feature Flags and Optional Dependencies

`cust` provides several optional features for integration with common Rust math libraries [crates/cust/Cargo.toml:26-32]():

| Feature | Dependency | Purpose |
|---------|------------|---------|
| `bytemuck` | `bytemuck` | Enables `Zeroable` trait for memory initialization [crates/cust/CHANGELOG.md:118-119]() |
| `impl_glam` | `glam` | Implements `DeviceCopy` for `glam` vector types [crates/cust_core/src/lib.rs:173-191]() |
| `impl_mint` | `mint` | Implements `DeviceCopy` for `mint` math types [crates/cust_core/src/lib.rs:193-198]() |
| `impl_vek` | `vek` | Implements `DeviceCopy` for `vek` vector types [crates/cust_core/src/lib.rs:162-171]() |
| `impl_half` | `half` | Adds `DeviceCopy` for `f16` and `bf16` types [crates/cust_core/src/lib.rs:200-203]() |
| `impl_num_complex`| `num-complex`| Adds `DeviceCopy` for complex numbers [crates/cust_core/src/lib.rs:205-208]() |

**Sources:** [crates/cust/Cargo.toml:26-32](), [crates/cust_core/src/lib.rs:162-208]()

---

## Thread Safety and Multi-GPU Support

As of version 0.3.0, all major `cust` types implement `Send` and `Sync`, making them safe to use across threads [crates/cust/CHANGELOG.md:113-115](). This enables multi-GPU programming patterns where different threads manage different devices:

- `Context`, `Module`, `Function`, `Stream`, `Event` are thread-safe [crates/cust/CHANGELOG.md:113-114]().
- `DeviceBox`, `DeviceBuffer`, `DeviceSlice` are thread-safe [crates/cust/CHANGELOG.md:113-114]().
- `UnifiedBox`, `LockedBuffer`, `LockedBox` are thread-safe [crates/cust/CHANGELOG.md:113-114]().

The CUDA Driver API itself is fully thread-safe except for graph objects [crates/cust/CHANGELOG.md:114-115]().

**Sources:** [crates/cust/CHANGELOG.md:113-115]()

---

## Error Handling

All fallible operations in `cust` return `CudaResult<T>`, which is a type alias for `Result<T, CudaError>` [crates/cust/src/error.rs:118-120](). The `CudaError` enum wraps CUDA driver error codes and provides descriptive error messages via `cuGetErrorString` [crates/cust/src/error.rs:92-110]().

```rust
pub enum CudaError {
    InvalidValue = 1,
    OutOfMemory = 2,
    NotInitialized = 3,
    // ... and many more
    InvalidMemoryAllocation = 100_100, // Custom cust error
}
```

**Sources:** [crates/cust/src/error.rs:21-91]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust/src/context/legacy.rs](crates/cust/src/context/legacy.rs)
- [crates/cust/src/context/mod.rs](crates/cust/src/context/mod.rs)
- [crates/cust/src/event.rs](crates/cust/src/event.rs)
- [crates/cust/src/graph.rs](crates/cust/src/graph.rs)
- [crates/cust/src/legacy.rs](crates/cust/src/legacy.rs)
- [crates/cust/src/link.rs](crates/cust/src/link.rs)
- [crates/cust/src/memory/array.rs](crates/cust/src/memory/array.rs)
- [crates/cust/src/module.rs](crates/cust/src/module.rs)
- [crates/cust/src/stream.rs](crates/cust/src/stream.rs)

</details>



This document describes CUDA context management in the `cust` library, covering the primary context model (default and recommended) and the legacy context model. A CUDA context is analogous to a CPU process - it's an isolated container for runtime state, configuration settings, and memory allocations. For information about memory allocation and management within a context, see [Memory Management](#6.3). For launching kernels on a context, see [Streams and Asynchronous Execution](#6.4).

**Sources:** [crates/cust/src/context/mod.rs:1-35]()

## Primary Context Model vs Legacy Context Model

CUDA provides two approaches to context management. The primary context model is the default in `cust` and is recommended for almost all use cases.

### Diagram: Context Architecture Comparison
```mermaid
graph TB
    subgraph "Primary Context Model (Recommended)"
        P1["Device 0"]
        P2["Primary Context (Reference Count = 3)"]
        P3["Thread 1: Context::new(device)"]
        P4["Thread 2: Context::new(device)"]
        P5["Thread 3: Context::new(device)"]
        
        P1 --> P2
        P2 --> P3
        P2 --> P4
        P2 --> P5
    end
    
    subgraph "Legacy Context Model"
        L1["Device 0"]
        L2["Context 1 (Thread Stack)"]
        L3["Context 2 (Thread Stack)"]
        L4["Thread 1: Context::create_and_push()"]
        L5["Thread 2: ContextStack::push()"]
        
        L1 -.-> L2
        L1 -.-> L3
        L2 --> L4
        L3 --> L5
    end
```

**Key Differences:**

| Aspect | Primary Context | Legacy Context |
|--------|----------------|----------------|
| **Model** | Reference-counted, one per device | Explicit stack per thread |
| **API Compatibility** | Compatible with Runtime API (cuBLAS, cuFFT) | Can cause conflicts with Runtime API |
| **Context Creation** | `Context::new(device)` | `Context::create_and_push(flags, device)` |
| **Multiple Contexts** | Same context reused, ref count incremented | Creates separate context instances |
| **Thread Safety** | Simpler, automatic ref counting | Manual stack management required |
| **Location** | `cust::context::Context` | `cust::context::legacy::Context` |

**Sources:** [crates/cust/src/context/mod.rs:1-35](), [crates/cust/src/context/legacy.rs:1-35]()

## Primary Context Management

### Context Structure and Lifecycle

The `Context` struct represents a handle to the primary context for a device. It uses reference counting internally through CUDA's primary context APIs.

### Diagram: Primary Context Lifecycle
```mermaid
stateDiagram-v2
    [*] --> Created: "Context::new(device)"
    Created --> CurrentAndActive: "cuDevicePrimaryCtxRetain + cuCtxSetCurrent"
    CurrentAndActive --> CurrentAndActive: "Context::clone() (ref count++)"
    CurrentAndActive --> Released: "Context::drop() (ref count--)"
    Released --> [*]: "ref count == 0"
    Released --> CurrentAndActive: "ref count > 0"
```

**Core Functions:**

- **`Context::new(device: Device) -> CudaResult<Context>`** [crates/cust/src/context/mod.rs:194-206](): Retains the primary context for a device and makes it current. Increments internal reference count.
- **`Context::set_flags(&self, flags: ContextFlags) -> CudaResult<()>`** [crates/cust/src/context/mod.rs:223-225](): Sets flags that apply to all users of this device's primary context.
- **`Context::clone(&self) -> Context`** [crates/cust/src/context/mod.rs:175-185](): Creates another handle to the same context, incrementing the reference count.
- **`Context::drop(ctx: Context) -> DropResult<Context>`** [crates/cust/src/context/mod.rs:287-308](): Explicitly destroys a context handle, returning errors from asynchronous work.
- **`Context::reset(device: &Device) -> CudaResult<()>`** [crates/cust/src/context/mod.rs:217-219](): **UNSAFE** - Resets the primary context, freeing all allocations. Requires no other code is using the context.

**Sources:** [crates/cust/src/context/mod.rs:166-322]()

### Context Flags

`ContextFlags` configure context behavior. Flags must be set using `Context::set_flags()` **before** the context is used.

```rust
bitflags::bitflags! {
    pub struct ContextFlags: u32 {
        const SCHED_SPIN = 0x01;              // Active spinning
        const SCHED_YIELD = 0x02;             // Yield to other threads
        const SCHED_BLOCKING_SYNC = 0x04;     // Block on sync primitives
        const SCHED_AUTO = 0x00;              // Automatic (default)
        const MAP_HOST = 0x08;                // Enable pinned memory
        const LMEM_RESIZE_TO_MAX = 0x10;      // Prevent local memory thrashing
    }
}
```

**Recommended Default:** `ContextFlags::MAP_HOST | ContextFlags::SCHED_AUTO` [crates/cust/src/context/mod.rs:135-157]()

**Sources:** [crates/cust/src/context/mod.rs:132-164]()

### Multi-Threading with Primary Contexts

Primary contexts simplify multi-threaded code because multiple `Context` instances on the same thread or across threads all refer to the same underlying context.

### Diagram: Multi-Threaded Primary Context Sharing
```mermaid
sequenceDiagram
    participant MainThread
    participant Worker1
    participant Worker2
    participant PrimaryContext["Device 0 Primary Context<br/>(Ref Count)"]
    
    MainThread->>PrimaryContext: "Context::new(device) [Count: 1]"
    MainThread->>PrimaryContext: "context.clone() [Count: 2]"
    MainThread->>Worker1: Send cloned context
    
    MainThread->>PrimaryContext: "context.clone() [Count: 3]"
    MainThread->>Worker2: Send cloned context
    
    Worker1->>PrimaryContext: Use context (launches, memory ops)
    Worker2->>PrimaryContext: Use context (launches, memory ops)
    
    Worker1->>PrimaryContext: "Drop [Count: 2]"
    Worker2->>PrimaryContext: "Drop [Count: 1]"
    MainThread->>PrimaryContext: "Drop [Count: 0]"
    PrimaryContext-->>PrimaryContext: Context destroyed
```

**Sources:** [crates/cust/src/context/mod.rs:172-185]()

## Current Context Operations

`CurrentContext` is a zero-sized type providing static methods to query and configure the thread's current context.

### Query Operations

```mermaid
graph LR
    CurrentContext["CurrentContext (ZST)"]
    
    CurrentContext -->|"get_device()"| D["Device"]
    CurrentContext -->|"get_flags()"| F["ContextFlags"]
    CurrentContext -->|"get_api_version()"| V["CudaApiVersion"]
    CurrentContext -->|"get_cache_config()"| CC["CacheConfig"]
    CurrentContext -->|"get_shared_memory_config()"| SM["SharedMemoryConfig"]
    CurrentContext -->|"get_resource_limit()"| RL["usize"]
    CurrentContext -->|"get_stream_priority_range()"| SPR["StreamPriorityRange"]
```

**Key Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `get_device()` | `Device` | Device handle for current context [crates/cust/src/context/mod.rs:378-385]() |
| `get_flags()` | `ContextFlags` | Flags used to create context [crates/cust/src/context/mod.rs:404-410]() |
| `get_api_version()` | `CudaApiVersion` | API version of context [crates/cust/src/context/mod.rs:387-393]() |
| `get_cache_config()` | `CacheConfig` | L1 cache vs shared memory preference [crates/cust/src/context/mod.rs:519-525]() |
| `get_shared_memory_config()` | `SharedMemoryConfig` | Shared memory bank size [crates/cust/src/context/mod.rs:602-608]() |
| `get_resource_limit(resource)` | `usize` | Limit for specific resource [crates/cust/src/context/mod.rs:569-577]() |
| `get_stream_priority_range()` | `StreamPriorityRange` | Valid stream priority range [crates/cust/src/context/mod.rs:412-421]() |

**Sources:** [crates/cust/src/context/mod.rs:324-503]()

### Configuration Operations

```rust
// Cache configuration for L1 cache vs shared memory trade-off
pub enum CacheConfig {
    PreferNone = 0,    // No preference (default)
    PreferShared = 1,  // Larger shared memory, smaller L1
    PreferL1 = 2,      // Larger L1, smaller shared memory
    PreferEqual = 3,   // Equal-sized L1 and shared memory
}

// Shared memory bank size
pub enum SharedMemoryConfig {
    DefaultBankSize = 0,   // Default
    FourByteBankSize = 1,  // 4-byte banks
    EightByteBankSize = 2, // 8-byte banks
}
```

**Setter Methods:**
- **`CurrentContext::set_cache_config(cfg: CacheConfig)`** [crates/cust/src/context/mod.rs:530-536]()
- **`CurrentContext::set_shared_memory_config(cfg: SharedMemoryConfig)`** [crates/cust/src/context/mod.rs:613-621]()
- **`CurrentContext::set_resource_limit(resource: ResourceLimit, limit: usize)`** [crates/cust/src/context/mod.rs:582-591]()

**Sources:** [crates/cust/src/context/mod.rs:64-131](), [crates/cust/src/context/mod.rs:327-621]()

## Legacy Context Model

The legacy context model is available in `cust::context::legacy` and uses explicit context stacks.

### Context Stack Architecture
```mermaid
graph TB
    subgraph "Thread-Local Context Stack"
        Top["Top (Current Context)"]
        Mid["Context 2"]
        Bot["Context 1"]
        
        Top -.push/pop.-> Mid
        Mid -.push/pop.-> Bot
    end
    
    subgraph "Operations"
        Create["Context::create_and_push(flags, device)"]
        Push["ContextStack::push(ctx)"]
        Pop["ContextStack::pop()"]
        SetCurrent["CurrentContext::set_current(ctx)"]
        
        Create -->|"Creates + Pushes"| Top
        Push -->|"Pushes to top"| Top
        Pop -->|"Pops from top"| Top
        SetCurrent -->|"Replaces top"| Top
    end
```

**Key Types:**

- **`legacy::Context`** [crates/cust/src/context/legacy.rs:232-378](): Owned context handle, destroyed when dropped.
- **`legacy::UnownedContext`** [crates/cust/src/context/legacy.rs:393-431](): Non-owning handle for sharing across threads.
- **`legacy::ContextStack`** [crates/cust/src/context/legacy.rs:433-488](): Thread-local stack management.

**Sources:** [crates/cust/src/context/legacy.rs:1-116]()

### Legacy Context Lifecycle
```mermaid
sequenceDiagram
    participant App
    participant ContextStack
    participant LegacyContext["Context (Owned)"]
    participant UnownedContext
    participant CUDA["CUDA Driver"]
    
    App->>CUDA: "Context::create_and_push(flags, device)"
    CUDA-->>LegacyContext: Created + Pushed to stack
    
    App->>ContextStack: "ContextStack::pop()"
    ContextStack-->>UnownedContext: Returns UnownedContext
    
    Note over App,UnownedContext: Context off stack but still valid
    
    App->>ContextStack: "ContextStack::push(&unowned)"
    ContextStack->>CUDA: Context back on stack
    
    App->>LegacyContext: Drop Context
    LegacyContext->>CUDA: cuCtxDestroy()
    Note over CUDA: Context destroyed<br/>(even if on other threads!)
```

**Important Safety Note:** When a `legacy::Context` is dropped, the underlying CUDA context is destroyed immediately via `cuCtxDestroy`, even if other threads are using it [crates/cust/src/context/legacy.rs:324-378](). The programmer must ensure no other threads are using the context when it's dropped [crates/cust/src/context/legacy.rs:16-35]().

**Sources:** [crates/cust/src/context/legacy.rs:16-56](), [crates/cust/src/context/legacy.rs:324-378]()

## Multi-GPU Programming

Each GPU device requires its own context. Pointers from one context do not work in another [crates/cust/src/context/legacy.rs:7-8]().

### Primary Context Multi-GPU Pattern
```rust
use cust::device::Device;
use cust::context::Context;

// Create context for each device
let mut contexts = vec![];
for device in Device::devices()? {
    let device = device?;
    let ctx = Context::new(device)?;
    contexts.push(ctx);
}
```

### Legacy Context Multi-GPU Pattern
```rust
use cust::device::Device;
use cust::context::legacy::{Context, ContextFlags, ContextStack};

let mut contexts = vec![];
for device in Device::devices()? {
    let device = device?;
    let ctx = Context::create_and_push(
        ContextFlags::MAP_HOST | ContextFlags::SCHED_AUTO,
        device
    )?;
    ContextStack::pop()?; // Pop so not all contexts are on stack
    contexts.push(ctx);
}
```

**Sources:** [crates/cust/src/context/legacy.rs:91-115]()

## Code Entity Map

### Diagram: Context Entity Relationships
```mermaid
graph TB
    subgraph "Primary Context API"
        ContextStruct["Context struct<br/>[context/mod.rs:166-322]"]
        ContextNew["Context::new()<br/>[context/mod.rs:194-206]"]
        ContextSetFlags["Context::set_flags()<br/>[context/mod.rs:223-225]"]
        ContextDrop["Context::drop()<br/>[context/mod.rs:287-308]"]
        ContextClone["Context::clone()<br/>[context/mod.rs:175-185]"]
        
        ContextStruct --> ContextNew
        ContextStruct --> ContextSetFlags
        ContextStruct --> ContextDrop
        ContextStruct --> ContextClone
    end
    
    subgraph "Current Context API"
        CurrentContextType["CurrentContext struct<br/>[context/mod.rs:325-326]"]
        GetDevice["get_device()<br/>[context/mod.rs:378-385]"]
        GetFlags["get_flags()<br/>[context/mod.rs:404-410]"]
        SetCacheConfig["set_cache_config()<br/>[context/mod.rs:530-536]"]
        SetResourceLimit["set_resource_limit()<br/>[context/mod.rs:582-591]"]
        
        CurrentContextType --> GetDevice
        CurrentContextType --> GetFlags
        CurrentContextType --> SetCacheConfig
        CurrentContextType --> SetResourceLimit
    end
    
    subgraph "Legacy Context API"
        LegacyContext["legacy::Context<br/>[context/legacy.rs:232-378]"]
        CreateAndPush["create_and_push()<br/>[context/legacy.rs:259-269]"]
        GetUnowned["get_unowned()<br/>[context/legacy.rs:320-322]"]
        UnownedCtx["UnownedContext<br/>[context/legacy.rs:393-431]"]
        ContextStackType["ContextStack<br/>[context/legacy.rs:433-488]"]
        StackPush["ContextStack::push()<br/>[context/legacy.rs:482-487]"]
        StackPop["ContextStack::pop()<br/>[context/legacy.rs:456-462]"]
        
        LegacyContext --> CreateAndPush
        LegacyContext --> GetUnowned
        GetUnowned --> UnownedCtx
        ContextStackType --> StackPush
        ContextStackType --> StackPop
    end
    
    subgraph "Configuration Enums"
        ContextFlagsEnum["ContextFlags<br/>[context/mod.rs:132-164]"]
        CacheConfigEnum["CacheConfig<br/>[context/mod.rs:74-86]"]
        ResourceLimitEnum["ResourceLimit<br/>[context/mod.rs:88-112]"]
        SharedMemoryConfigEnum["SharedMemoryConfig<br/>[context/mod.rs:114-130]"]
    end
    
    ContextSetFlags -.uses.-> ContextFlagsEnum
    SetCacheConfig -.uses.-> CacheConfigEnum
    SetResourceLimit -.uses.-> ResourceLimitEnum
```

**Sources:** [crates/cust/src/context/mod.rs:1-703](), [crates/cust/src/context/legacy.rs:1-900]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/src/intrinsics.rs](crates/cuda_std/src/intrinsics.rs)
- [crates/cust/CHANGELOG.md](crates/cust/CHANGELOG.md)
- [crates/cust/Cargo.toml](crates/cust/Cargo.toml)
- [crates/cust/build.rs](crates/cust/build.rs)
- [crates/cust/src/device.rs](crates/cust/src/device.rs)
- [crates/cust/src/memory/device/device_box.rs](crates/cust/src/memory/device/device_box.rs)
- [crates/cust/src/memory/device/device_buffer.rs](crates/cust/src/memory/device/device_buffer.rs)
- [crates/cust/src/memory/device/device_slice.rs](crates/cust/src/memory/device/device_slice.rs)
- [crates/cust/src/memory/device/mod.rs](crates/cust/src/memory/device/mod.rs)
- [crates/cust/src/memory/locked.rs](crates/cust/src/memory/locked.rs)
- [crates/cust/src/memory/locked/locked_box.rs](crates/cust/src/memory/locked/locked_box.rs)
- [crates/cust/src/memory/locked/locked_buffer.rs](crates/cust/src/memory/locked/locked_buffer.rs)
- [crates/cust/src/memory/malloc.rs](crates/cust/src/memory/malloc.rs)
- [crates/cust/src/memory/mod.rs](crates/cust/src/memory/mod.rs)
- [crates/cust/src/memory/unified.rs](crates/cust/src/memory/unified.rs)
- [crates/cust/src/prelude.rs](crates/cust/src/prelude.rs)
- [crates/cust/src/util.rs](crates/cust/src/util.rs)
- [crates/ptx_compiler/src/lib.rs](crates/ptx_compiler/src/lib.rs)

</details>



This page documents the memory management facilities provided by the `cust` library for allocating, transferring, and managing memory between the host (CPU) and device (GPU). It covers the different types of memory allocations available in CUDA (device memory, unified memory, and page-locked host memory), the safe abstractions provided by `cust`, and the operations available for transferring data.

For information about context management that underlies memory operations, see [Context Management](#6.2). For asynchronous memory operations using streams, see [Streams and Asynchronous Execution](#6.4). For specialized array-based memory used with textures and surfaces, see [Textures, Surfaces, and Arrays](#6.7).

**Scope**: This page focuses on host-side memory management APIs in the `cust` library. It does not cover device-side memory operations (such as shared memory within kernels), which are documented in [Shared Memory](#5.3) and [Atomic Operations](#5.5).

Sources: [crates/cust/src/memory/mod.rs:1-75]()

## Memory Type Overview

The `cust` library provides three distinct categories of memory allocation, each with different performance characteristics and access patterns:

```mermaid
graph TB
    subgraph HostCode["Host Application Code"]
        HostLogic["Host Logic"]
    end
    
    subgraph DeviceMemory["Device Memory Types"]
        DeviceBox["DeviceBox&lt;T&gt;<br/>Single element"]
        DeviceBuffer["DeviceBuffer&lt;T&gt;<br/>Dynamic array"]
        DeviceSlice["DeviceSlice&lt;T&gt;<br/>Borrowed slice"]
        DevicePointer["DevicePointer&lt;T&gt;<br/>Raw pointer"]
    end
    
    subgraph UnifiedMemory["Unified Memory Types"]
        UnifiedBox["UnifiedBox&lt;T&gt;<br/>Single element"]
        UnifiedBuffer["UnifiedBuffer&lt;T&gt;<br/>Dynamic array"]
        UnifiedPointer["UnifiedPointer&lt;T&gt;<br/>Raw pointer"]
    end
    
    subgraph LockedMemory["Page-Locked Host Memory"]
        LockedBox["LockedBox&lt;T&gt;<br/>Single element"]
        LockedBuffer["LockedBuffer&lt;T&gt;<br/>Dynamic array"]
    end
    
    subgraph GPU["GPU Device"]
        Kernels["CUDA Kernels"]
    end
    
    HostLogic -->|"Explicit copy required<br/>cuMemcpyHtoD/DtoH"| DeviceMemory
    DeviceMemory -->|"Passed as arguments"| Kernels
    
    HostLogic -->|"Direct access<br/>Automatic migration"| UnifiedMemory
    UnifiedMemory -->|"Direct access<br/>Automatic migration"| Kernels
    
    HostLogic -->|"Direct access<br/>Optimized for transfers"| LockedMemory
    LockedMemory -->|"Fast DMA transfer"| DeviceMemory
    
    DevicePointer -.->|"Owned by"| DeviceBox
    DevicePointer -.->|"Owned by"| DeviceBuffer
    DeviceSlice -.->|"Borrows from"| DeviceBuffer
```

**Memory Type Comparison**:

| Memory Type | Host Access | Device Access | Use Case |
|-------------|-------------|---------------|----------|
| Device Memory | No (explicit copy) | Yes | Optimal performance when CPU doesn't need direct access |
| Unified Memory | Yes (automatic) | Yes (automatic) | Convenience when both CPU/GPU need access |
| Locked Host Memory | Yes (direct) | Via DMA transfer | Optimizing host-to-device transfers |

Sources: [crates/cust/src/memory/mod.rs:1-75]()

## Device Memory

Device memory resides in the GPU's VRAM and cannot be directly accessed by the host CPU. Data must be explicitly copied between host and device using memory transfer operations. Device memory provides the best performance for GPU computations.

### Core Device Memory Types

```mermaid
graph LR
    DevicePointer["DevicePointer&lt;T&gt;<br/>repr(transparent)<br/>wraps CUdeviceptr"]
    DeviceBox["DeviceBox&lt;T&gt;<br/>Owns single element<br/>Similar to Box&lt;T&gt;"]
    DeviceBuffer["DeviceBuffer&lt;T&gt;<br/>repr(C): ptr + len<br/>Similar to Vec&lt;T&gt;"]
    DeviceSlice["DeviceSlice&lt;T&gt;<br/>repr(C): ptr + len<br/>Copy + Clone<br/>Similar to &[T]"]
    
    DeviceBox -->|"Contains"| DevicePointer
    DeviceBuffer -->|"Contains"| DeviceSlice
    DeviceSlice -->|"Contains"| DevicePointer
```

Sources: [crates/cust/src/memory/mod.rs:76-88](), [crates/cust/CHANGELOG.md:128-133]()

### DevicePointer

`DevicePointer<T>` is the fundamental building block representing a raw pointer to device memory. It is `repr(transparent)` and wraps a `CUdeviceptr`, making it FFI-safe.

**Key Operations**:
- `DevicePointer::from_raw(ptr: CUdeviceptr) -> DevicePointer<T>` [crates/cust/CHANGELOG.md:104]()
- `as_raw() -> CUdeviceptr` [crates/cust/CHANGELOG.md:122]()
- `as_ptr() -> *const T` [crates/cust/CHANGELOG.md:103]()
- `as_mut_ptr() -> *mut T` [crates/cust/CHANGELOG.md:103]()
- `cast<U>() -> DevicePointer<U>` [crates/cust/CHANGELOG.md:105]()

**Important**: `DevicePointer` cannot be dereferenced on the host. Attempting to do so will cause a segmentation fault [crates/cust/src/memory/mod.rs:62-65]().

### DeviceBox

`DeviceBox<T>` owns a single element of type `T` on the device, analogous to Rust's `Box<T>`.

**Structure**: [crates/cust/src/memory/device/device_box.rs:18-21]()
- Contains a `DevicePointer<T>`
- Requires `T: DeviceCopy` [crates/cust/CHANGELOG.md:124]()
- Implements `Drop` to automatically free memory.

**Key Operations**:
- `DeviceBox::new(val: &T) -> CudaResult<Self>` [crates/cust/src/memory/device/device_box.rs:42-46]()
- `DeviceBox::uninitialized() -> CudaResult<Self>` [crates/cust/src/memory/device/device_box.rs:200-210]()
- `DeviceBox::zeroed() -> CudaResult<Self>` [crates/cust/src/memory/device/device_box.rs:165-174]()
- `DeviceBox::new_async(val: &T, stream: &Stream) -> CudaResult<Self>` [crates/cust/src/memory/device/device_box.rs:88-94]()
- `DeviceBox::drop_async(self, stream: &Stream) -> CudaResult<()>` [crates/cust/src/memory/device/device_box.rs:126-135]()

Sources: [crates/cust/src/memory/device/device_box.rs:15-146](), [crates/cust/CHANGELOG.md:78-82]()

### DeviceBuffer

`DeviceBuffer<T>` is an owning dynamic array on the device, analogous to Rust's `Vec<T>`.

**Structure**: [crates/cust/src/memory/device/device_buffer.rs:20-23]()
- `repr(C)` with `DevicePointer<T>` and `usize` (length).
- Requires `T: DeviceCopy` [crates/cust/CHANGELOG.md:127]().
- Implements `Deref` to `DeviceSlice<T>`.

**Key Operations**:
- `DeviceBuffer::from_slice(slice: &[T]) -> CudaResult<Self>` [crates/cust/src/memory/device/device_buffer.rs:215-220]()
- `DeviceBuffer::uninitialized(size: usize) -> CudaResult<Self>` [crates/cust/src/memory/device/device_buffer.rs:50-61]()
- `DeviceBuffer::uninitialized_async(size: usize, stream: &Stream) -> CudaResult<Self>` [crates/cust/src/memory/device/device_buffer.rs:75-85]()
- `DeviceBuffer::zeroed(size: usize) -> CudaResult<Self>` [crates/cust/src/memory/device/device_buffer.rs:242-251]()
- `DeviceBuffer::drop_async(self, stream: &Stream) -> CudaResult<()>` [crates/cust/src/memory/device/device_buffer.rs:118-127]()

Sources: [crates/cust/src/memory/device/device_buffer.rs:17-170](), [crates/cust/CHANGELOG.md:83-88]()

### DeviceSlice

`DeviceSlice<T>` represents a borrowed slice of device memory, analogous to Rust's `&[T]`. It is `Copy` and `Clone`.

**Structure**: [crates/cust/src/memory/device/device_slice.rs:23-26]()
- `repr(transparent)` wrapping `[()]`.
- Requires `T: DeviceCopy` [crates/cust/CHANGELOG.md:129]().

**Key Operations**:
- `DeviceSlice::from_raw_parts(ptr: DevicePointer<T>, len: usize) -> &DeviceSlice<T>` [crates/cust/CHANGELOG.md:12]()
- `as_device_ptr(&self) -> DevicePointer<T>` [crates/cust/src/memory/device/device_slice.rs:88-90]()
- `len(&self) -> usize` [crates/cust/src/memory/device/device_slice.rs:56-58]()
- `set_zero(&mut self) -> CudaResult<()>` [crates/cust/CHANGELOG.md:92]()
- `set_8/16/32(&mut self, value: u8/u16/u32) -> CudaResult<()>` [crates/cust/CHANGELOG.md:89-91]()

Sources: [crates/cust/src/memory/device/device_slice.rs:21-101](), [crates/cust/CHANGELOG.md:9-16, 89-92, 129-132]()

### DeviceVariable

`DeviceVariable<T>` is a convenience wrapper that maintains both a CPU copy and a GPU copy of a value, automatically synchronizing between them.

Sources: [crates/cust/CHANGELOG.md:99]()

## Unified Memory

Unified memory is accessible from both the host and device, with automatic page migration managed by the CUDA driver. It simplifies programming but may have performance implications.

⚠️ **Warning**: On some systems/OSes/GPUs, accessing unified memory from the CPU while the GPU is using it (before stream synchronization) can cause a page error or segmentation fault [crates/cust/src/memory/mod.rs:33-35]().

```mermaid
graph TB
    subgraph HostSide["Host Side"]
        HostCode["Host Code<br/>Direct deref via UnifiedPointer"]
    end
    
    subgraph UnifiedMem["Unified Memory Region"]
        UnifiedBox["UnifiedBox&lt;T&gt;<br/>Single element"]
        UnifiedBuffer["UnifiedBuffer&lt;T&gt;<br/>Array with Deref to &[T]"]
        UnifiedPointer["UnifiedPointer&lt;T&gt;<br/>Can deref to &T"]
    end
    
    subgraph DeviceSide["Device Side"]
        Kernel["Kernel Code<br/>Accesses via DevicePointer"]
    end
    
    subgraph Migration["CUDA Driver"]
        AutoMigration["Automatic Page Migration"]
        Prefetch["Optional Prefetch APIs"]
    end
    
    HostCode <-->|"Direct access"| UnifiedMem
    UnifiedMem <-->|"Direct access"| Kernel
    AutoMigration -.->|"Migrates pages"| UnifiedMem
    Prefetch -.->|"Hints for optimization"| AutoMigration
```

Sources: [crates/cust/src/memory/mod.rs:15-38]()

### UnifiedPointer

`UnifiedPointer<T>` wraps a pointer to unified memory that can be dereferenced on the host.

Sources: [crates/cust/src/memory/mod.rs:22-23]()

### UnifiedBox

`UnifiedBox<T>` owns a single element in unified memory, providing both host and device access.

**Structure**: [crates/cust/src/memory/unified.rs:28-30]()
- Contains a `UnifiedPointer<T>`.
- Implements `Deref<Target=T>` and `DerefMut` for host access.
- Implements `GpuBox<T>` for device access [crates/cust/src/memory/mod.rs:142-146]().

**Key Operations**:
- `UnifiedBox::new(val: T) -> CudaResult<Self>` [crates/cust/src/memory/unified.rs:51-61]()
- `UnifiedBox::uninitialized() -> CudaResult<Self>` [crates/cust/src/memory/unified.rs:85-94]()
- `as_unified_ptr(&self) -> UnifiedPointer<T>` [crates/cust/src/memory/unified.rs:189-191]()

Sources: [crates/cust/src/memory/unified.rs:22-191](), [crates/cust/CHANGELOG.md:113]()

### UnifiedBuffer

`UnifiedBuffer<T>` is a dynamic array in unified memory.

**Structure**: [crates/cust/src/memory/unified.rs]()
- Implements `Deref<Target=[T]>` and `DerefMut` for host access as slice.
- Implements `GpuBuffer<T>` for device access [crates/cust/src/memory/mod.rs:120-128]().

Sources: [crates/cust/src/memory/mod.rs:20-23](), [crates/cust/CHANGELOG.md:113]()

## Page-Locked Host Memory

Page-locked (or pinned) host memory is host memory that the OS will not page to disk. This enables faster DMA transfers between host and device by eliminating an intermediate copy operation.

```mermaid
graph LR
    subgraph Regular["Regular Host Memory Transfer"]
        RegularMem["Pageable Memory<br/>malloc/Vec"]
        TempBuffer["Temporary Pinned Buffer<br/>(Driver-managed)"]
        Device1["Device Memory"]
        
        RegularMem -->|"1. Copy to temp"| TempBuffer
        TempBuffer -->|"2. DMA transfer"| Device1
    end
    
    subgraph Optimized["Page-Locked Memory Transfer"]
        LockedMem["LockedBuffer/LockedBox<br/>Page-locked"]
        Device2["Device Memory"]
        
        LockedMem -->|"Direct DMA transfer"| Device2
    end
```

Sources: [crates/cust/src/memory/mod.rs:40-58]()

### LockedBuffer

`LockedBuffer<T>` is a page-locked array in host memory.

Sources: [crates/cust/src/memory/mod.rs:49](), [crates/cust/CHANGELOG.md:75]()

### LockedBox

`LockedBox<T>` is a page-locked single element in host memory.

Sources: [crates/cust/CHANGELOG.md:75]()

## The DeviceCopy Trait

The `DeviceCopy` trait marks types that can be safely copied between host and device memory. It is defined in the `cust_core` crate [crates/cust/CHANGELOG.md:52-53]().

```mermaid
graph TB
    DeviceCopy["trait DeviceCopy<br/>Marker trait from cust_core"]
    
    Primitives["Primitive Types<br/>u8, u16, u32, u64, i8, ...<br/>f32, f64, bool"]
    Arrays["Fixed-size Arrays<br/>[T; N] where T: DeviceCopy"]
    Tuples["Tuples<br/>(T, U, ...) where T,U: DeviceCopy"]
    
    CustomDerive["Custom Types<br/>#[derive(DeviceCopy)]"]
    
    IntegrationTypes["Integration Types<br/>glam, mint, vek, half<br/>num-complex"]
    
    DeviceCopy -.->|"Implemented for"| Primitives
    DeviceCopy -.->|"Implemented for"| Arrays
    DeviceCopy -.->|"Implemented for"| Tuples
    DeviceCopy -.->|"Auto-derived for"| CustomDerive
    DeviceCopy -.->|"Feature-gated for"| IntegrationTypes
    
    DeviceBox["DeviceBox&lt;T&gt;"]
    DeviceBuffer["DeviceBuffer&lt;T&gt;"]
    UnifiedBox["UnifiedBox&lt;T&gt;"]
    
    DeviceCopy -->|"Required by"| DeviceBox
    DeviceCopy -->|"Required by"| DeviceBuffer
    DeviceCopy -->|"Required by"| UnifiedBox
```

**Feature-gated Implementations**:
- `impl_glam` [crates/cust/Cargo.toml:28]()
- `impl_mint` [crates/cust/Cargo.toml:29]()
- `impl_vek` [crates/cust/Cargo.toml:30]()
- `impl_half` [crates/cust/Cargo.toml:31]()
- `impl_num_complex` [crates/cust/Cargo.toml:32]()

Sources: [crates/cust/src/memory/mod.rs:95-96](), [crates/cust/Cargo.toml:26-32]()

## Memory Allocation Functions

### Basic Allocation

```rust
// Synchronous allocation
pub unsafe fn cuda_malloc<T: DeviceCopy>(count: usize) -> CudaResult<DevicePointer<T>> [crates/cust/src/memory/malloc.rs:44-53]()

// Async allocation
pub unsafe fn cuda_malloc_async<T: DeviceCopy>(stream: &Stream, count: usize) -> CudaResult<DevicePointer<T>> [crates/cust/src/memory/malloc.rs:64-84]()

// Free
pub unsafe fn cuda_free_async<T: DeviceCopy>(stream: &Stream, p: DevicePointer<T>) -> CudaResult<()> [crates/cust/src/memory/malloc.rs:94-103]()
```

### Pitched (2D) Allocation

For 2D arrays, pitched allocation ensures optimal alignment:

```rust
pub unsafe fn cuda_malloc_pitched<T: DeviceCopy>(width: usize, height: usize) -> CudaResult<(DevicePointer<T>, usize)> [crates/cust/src/memory/malloc.rs:184-189]()
```

Sources: [crates/cust/src/memory/malloc.rs:13-189]()

## Memory Transfer Operations

### Basic Host-Device Transfers

```rust
pub unsafe fn memcpy_htod(d_ptr: driver_sys::CUdeviceptr, src_ptr: *const c_void, size: usize) -> CudaResult<()> [crates/cust/src/memory/mod.rs:214-222]()
```

### 2D Memory Transfers

Handled via `cuMemcpy2D_v2` wrappers to manage row pitch [crates/cust/CHANGELOG.md:17]().

## Generic Traits

### GpuBuffer Trait

Abstracts over `DeviceBuffer<T>` and `UnifiedBuffer<T>` [crates/cust/src/memory/mod.rs:105-108]().

### GpuBox Trait

Abstracts over `DeviceBox<T>` and `UnifiedBox<T>` [crates/cust/src/memory/mod.rs:132-134]().

### DeviceMemory Trait

Describes any region of device memory with a pointer and size [crates/cust/src/memory/mod.rs:150-156]().

## Memory Querying

Query the current free and total memory on the device:

```rust
pub fn mem_get_info() -> CudaResult<(usize, usize)> [crates/cust/src/memory/mod.rs:408-415]()
```

Sources: [crates/cust/src/memory/mod.rs:402-415]()

## FFI Guarantees

The memory module provides FFI guarantees for interoperability:

**FFI-Safe Types**:
- `DevicePointer<T>` - Same layout as `CUdeviceptr` [crates/cust/src/memory/mod.rs:62-65]().
- `UnifiedPointer<T>` - Same layout as `*mut T` [crates/cust/src/memory/mod.rs:62-65]().
- `DeviceBuffer<T>` - `repr(C)` with `DevicePointer<T>` and `usize` [crates/cust/CHANGELOG.md:128]().
- `DeviceSlice<T>` - `repr(C)` with `DevicePointer<T>` and `usize` [crates/cust/CHANGELOG.md:130]().

Sources: [crates/cust/src/memory/mod.rs:60-74](), [crates/cust/CHANGELOG.md:128-133]()

## Thread Safety

As of version 0.3.0, all memory types implement `Send` and `Sync` when appropriate [crates/cust/CHANGELOG.md:113-114]().

**Implementations**:
- `unsafe impl<T: Send + DeviceCopy> Send for DeviceBuffer<T> {}` [crates/cust/src/memory/device/device_buffer.rs:25]()
- `unsafe impl<T: Send + DeviceCopy> Send for DeviceBox<T> {}` [crates/cust/src/memory/device/device_box.rs:23]()
- `unsafe impl<T: Send + DeviceCopy> Send for UnifiedBox<T> {}` [crates/cust/src/memory/unified.rs:32]()

Sources: [crates/cust/src/memory/device/device_buffer.rs:25-26](), [crates/cust/src/memory/device/device_box.rs:23-24](), [crates/cust/src/memory/unified.rs:32-33]()

---

# Page: Streams and Asynchronous Execution

# Streams and Asynchronous Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust/src/context/legacy.rs](crates/cust/src/context/legacy.rs)
- [crates/cust/src/context/mod.rs](crates/cust/src/context/mod.rs)
- [crates/cust/src/event.rs](crates/cust/src/event.rs)
- [crates/cust/src/graph.rs](crates/cust/src/graph.rs)
- [crates/cust/src/link.rs](crates/cust/src/link.rs)
- [crates/cust/src/memory/array.rs](crates/cust/src/memory/array.rs)
- [crates/cust/src/module.rs](crates/cust/src/module.rs)
- [crates/cust/src/stream.rs](crates/cust/src/stream.rs)
- [samples/introduction/async_api/Cargo.toml](samples/introduction/async_api/Cargo.toml)
- [samples/introduction/async_api/build.rs](samples/introduction/async_api/build.rs)
- [samples/introduction/async_api/kernels/Cargo.toml](samples/introduction/async_api/kernels/Cargo.toml)
- [samples/introduction/async_api/kernels/src/lib.rs](samples/introduction/async_api/kernels/src/lib.rs)
- [samples/introduction/async_api/src/main.rs](samples/introduction/async_api/src/main.rs)
- [samples/introduction/matmul/Cargo.toml](samples/introduction/matmul/Cargo.toml)
- [samples/introduction/matmul/kernels/Cargo.toml](samples/introduction/matmul/kernels/Cargo.toml)
- [samples/introduction/matmul/kernels/src/lib.rs](samples/introduction/matmul/kernels/src/lib.rs)
- [samples/introduction/matmul/src/main.rs](samples/introduction/matmul/src/main.rs)

</details>



This page describes the `Stream` API in cust for managing asynchronous GPU work. A stream represents an ordered queue of operations that execute on the GPU. Work submitted to a stream executes in the order it was submitted, but multiple streams can execute work concurrently, enabling overlap of computation and data transfer operations.

For information about Events and timing GPU work, see [Events and Synchronization](#6.5). For information about launching kernels on streams, see [Module Loading and Kernel Launching](#6.6). For context setup required before using streams, see [Context Management](#6.2).

## Stream Fundamentals

In CUDA, most operations are asynchronous—they are scheduled by the host CPU and executed later by the GPU. Streams provide a mechanism to manage the ordering and concurrency of these asynchronous operations.

### Execution Model

**Diagram: Stream Execution Model**

```mermaid
graph TB
    subgraph "Stream0 [CUstream]"
        S0T1["Task 1"]
        S0T2["Task 2"]
        S0T3["Task 3"]
        S0T1 --> S0T2 --> S0T3
    end
    
    subgraph "Stream1 [CUstream]"
        S1T1["Task A"]
        S1T2["Task B"]
        S1T3["Task C"]
        S1T1 --> S1T2 --> S1T3
    end
    
    subgraph "Stream2 [CUstream]"
        S2T1["Task X"]
        S2T2["Task Y"]
        S2T1 --> S2T2
    end
    
    Host["Host Thread"]
    Host -->|"submit async"| S0T1
    Host -->|"submit async"| S1T1
    Host -->|"submit async"| S2T1
    
    Note1["Tasks within a stream<br/>execute sequentially"]
    Note2["Tasks across streams<br/>may execute concurrently"]
```

Sources: [crates/cust/src/stream.rs:1-11]()

Key execution properties:
- **Sequential within stream**: Tasks in a single stream execute in submission order and cannot overlap [crates/cust/src/stream.rs:7-8]().
- **Concurrent across streams**: Tasks in different streams may execute concurrently if hardware permits [crates/cust/src/stream.rs:8-9]().
- **Asynchronous submission**: Host thread continues immediately after submitting work to a stream [crates/cust/src/stream.rs:3-5]().

### Core Stream Type

The `Stream` struct represents a stream of GPU work:

| Type | Location | Description |
|------|----------|-------------|
| `Stream` | [crates/cust/src/stream.rs:62-64]() | Owned handle to a CUDA `CUstream` |
| `StreamFlags` | [crates/cust/src/stream.rs:25-46]() | Configuration flags for stream creation |
| `StreamWaitEventFlags` | [crates/cust/src/stream.rs:48-56]() | Flags for stream-event synchronization |

Sources: [crates/cust/src/stream.rs:58-68](), [crates/cust/src/stream.rs:18-19]()

## Creating and Configuring Streams

### Stream Creation

Streams are created using `Stream::new()` which accepts configuration flags and an optional priority:

**Method Signature:**
```rust
pub fn new(mut flags: StreamFlags, priority: Option<i32>) -> CudaResult<Self>
```

**Example:**
```rust
use cust::stream::{Stream, StreamFlags};

// Create with default priority
let stream = Stream::new(StreamFlags::NON_BLOCKING, None)?;

// Create with specific priority (lower = higher priority)
let high_priority = Stream::new(StreamFlags::NON_BLOCKING, 1i32.into())?;
```

Sources: [crates/cust/src/stream.rs:95-110](), [crates/cust/src/stream.rs:85-92]()

### Stream Flags

The `StreamFlags` bitflags control stream behavior:

| Flag | Value | Description |
|------|-------|-------------|
| `DEFAULT` | `0x00` | No special behavior |
| `NON_BLOCKING` | `0x01` | Stream does not synchronize with the NULL stream |

**Important Note**: The `NON_BLOCKING` flag is currently disabled in the implementation due to soundness concerns (see issue #15). The implementation explicitly removes this flag during creation at [crates/cust/src/stream.rs:96-97]().

Sources: [crates/cust/src/stream.rs:25-46](), [crates/cust/src/stream.rs:32-44]()

### Stream Priorities

Stream priorities control scheduling order when multiple streams compete for GPU resources:

- **Convention**: Lower numbers represent higher priorities [crates/cust/src/stream.rs:72-74]().
- **Range**: Use `Context::get_stream_priority_range` to determine valid range [crates/cust/src/stream.rs:74-75]().
- **Clamping**: Priorities outside valid range are automatically clamped by the driver [crates/cust/src/stream.rs:75-76]().

The priority can be queried after creation using `get_priority()` [crates/cust/src/stream.rs:141-147]().

Sources: [crates/cust/src/stream.rs:70-77](), [crates/cust/src/stream.rs:141-147]()

## Asynchronous Execution and Data Transfer

Asynchronous operations allow the CPU to remain free for other work while the GPU processes tasks [samples/introduction/async_api/src/main.rs:4-5]().

### Asynchronous Memory Transfers

Memory can be copied asynchronously between host and device using `async_copy_from` and `async_copy_to`.

**Example:**
```rust
unsafe {
    device_a.async_copy_from(&host_a, &stream)?;
}
```

Sources: [samples/introduction/async_api/src/main.rs:70-74](), [samples/introduction/async_api/src/main.rs:95-99]()

### Kernel Launches

Kernels are launched asynchronously on streams using the `launch!` macro.

**Diagram: Kernel Launch Flow**

```mermaid
graph LR
    Module["Module [CUmodule]"]
    Function["Function [CUfunction]"]
    Stream["Stream [CUstream]"]
    LaunchMacro["launch! macro"]
    InternalLaunch["Stream::launch()"]
    CUDADriver["cuLaunchKernel<br/>CUDA Driver API"]
    GPU["GPU Execution"]
    
    Module -->|"get_function()"| Function
    LaunchMacro -->|"expands to"| InternalLaunch
    InternalLaunch -->|"parameters:<br/>func, grid, block,<br/>shared_mem, args"| CUDADriver
    Function -.->|"passed to"| InternalLaunch
    Stream -.->|"used by"| InternalLaunch
    CUDADriver -->|"enqueues"| GPU
```

Sources: [crates/cust/src/stream.rs:258-288](), [crates/cust/src/module.rs:17-21]()

### Using the launch! Macro

The `launch!` macro provides an ergonomic interface for kernel execution [samples/introduction/async_api/src/main.rs:81-86]().

**Example:**
```rust
unsafe {
    let result = launch!(increment<<<grids, blocks, 0, stream>>>(
        device_a.as_device_ptr(),
        value
    ));
}
```

Sources: [samples/introduction/async_api/src/main.rs:81-86](), [samples/introduction/matmul/src/main.rs:68-76]()

## Stream Synchronization and Callbacks

### Host Synchronization

The `synchronize()` method blocks the host thread until all work in the stream completes [crates/cust/src/stream.rs:195-219]().

**Method:**
```rust
pub fn synchronize(&self) -> CudaResult<()>
```

Sources: [crates/cust/src/stream.rs:215-219](), [samples/introduction/async_api/src/main.rs:123]()

### Cross-Stream Synchronization with Events

Streams can wait for events to establish dependencies between different streams [crates/cust/src/stream.rs:8-10]().

**Method:**
```rust
pub fn wait_event(&self, event: &Event, flags: StreamWaitEventFlags) -> CudaResult<()>
```

Sources: [crates/cust/src/stream.rs:221-255](), [crates/cust/src/event.rs:99-137]()

### Stream Callbacks

Callbacks allow host code to execute after all previously queued items in the stream have been completed [crates/cust/src/stream.rs:149-153]().

**Method Signature:**
```rust
pub fn add_callback<T>(&self, callback: Box<T>) -> CudaResult<()>
where
    T: FnOnce(CudaResult<()>) + Send,
```

**Callback Constraints:**
- Callbacks **must not** make any CUDA API calls [crates/cust/src/stream.rs:155]().
- Subsequent items in the stream will not execute until the callback is finished [crates/cust/src/stream.rs:152-153]().

Sources: [crates/cust/src/stream.rs:149-193](), [crates/cust/src/stream.rs:351-363]()

## Lifecycle and Resource Management

### Stream Destruction

Streams implement `Drop` and are automatically destroyed when they go out of scope [crates/cust/src/stream.rs:338-350](). For explicit control with error handling, `Stream::drop()` can be used [crates/cust/src/stream.rs:296-337]().

**Explicit Drop:**
```rust
pub fn drop(stream: Stream) -> DropResult<Stream>
```

Sources: [crates/cust/src/stream.rs:296-337](), [crates/cust/src/stream.rs:338-350]()

### Code Entity Relationships

**Diagram: Stream API Structure**

```mermaid
graph TB
    Stream["Stream [stream.rs:62]"]
    StreamFlags["StreamFlags [stream.rs:25]"]
    Event["Event [event.rs:69]"]
    Function["Function [function.rs]"]
    Module["Module [module.rs:19]"]
    CUstream["CUstream [driver_sys]"]
    
    Stream -->|"configured with"| StreamFlags
    Stream -->|"contains"| CUstream
    Stream -->|"synchronizes with"| Event
    Stream -->|"launches"| Function
    Module -->|"provides"| Function
    Event -->|"recorded on"| Stream
    
    Stream -->|"new()"| Stream
    Stream -->|"synchronize()"| Stream
    Stream -->|"wait_event()"| Stream
    Stream -->|"add_callback()"| Stream
    Stream -->|"launch()"| Stream
```

Sources: [crates/cust/src/stream.rs:1-364](), [crates/cust/src/event.rs:1-137](), [crates/cust/src/module.rs:1-21]()

---

# Page: Events and Synchronization

# Events and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust/src/context/legacy.rs](crates/cust/src/context/legacy.rs)
- [crates/cust/src/context/mod.rs](crates/cust/src/context/mod.rs)
- [crates/cust/src/event.rs](crates/cust/src/event.rs)
- [crates/cust/src/graph.rs](crates/cust/src/graph.rs)
- [crates/cust/src/link.rs](crates/cust/src/link.rs)
- [crates/cust/src/memory/array.rs](crates/cust/src/memory/array.rs)
- [crates/cust/src/module.rs](crates/cust/src/module.rs)
- [crates/cust/src/stream.rs](crates/cust/src/stream.rs)

</details>



This page describes event-based synchronization mechanisms in the `cust` library for coordinating GPU work and measuring execution time. Events provide fine-grained control over execution ordering across streams and enable precise timing of asynchronous operations.

For information about streams and asynchronous execution, see [Streams and Asynchronous Execution](#6.4). For context-level operations, see [Context Management](#6.2).

## Overview

CUDA events are markers that can be recorded on streams to track the completion status of GPU work. The `cust` library provides the `Event` type as a safe wrapper around the CUDA Driver API's event functionality. Events serve two primary purposes:

1.  **Synchronization**: Coordinate work across multiple streams or between host and device.
2.  **Timing**: Measure the duration of GPU operations with sub-millisecond precision.

The core types for event operations are defined in [crates/cust/src/event.rs:1-73]().

**Event Lifecycle Diagram**

```mermaid
graph TB
    Create["Event::new(EventFlags)"]
    Record["Event::record(&Stream)"]
    Query["Event::query()"]
    Sync["Event::synchronize()"]
    Time["Event::elapsed_time_f32(&Event)"]
    Wait["Stream::wait_event(&Event, StreamWaitEventFlags)"]
    Drop["Drop (cuEventDestroy)"]
    
    Create --> Record
    Record --> Query
    Record --> Sync
    Record --> Time
    Record --> Wait
    Query --> Record
    Sync --> Drop
    Time --> Drop
    Wait --> Drop
    Record --> Drop
    
    Query -.->|"EventStatus::NotReady"| Query
    Query -.->|"EventStatus::Ready"| Time
```

Sources: [crates/cust/src/event.rs:74-346](), [crates/cust/src/stream.rs:251-255]()

## Event Creation

Events are created using the `Event::new` constructor with configuration flags. The `Event` struct wraps a `CUevent` handle and provides safe RAII semantics.

```rust
pub struct Event(CUevent);

impl Event {
    pub fn new(flags: EventFlags) -> CudaResult<Self>
}
```

**Event Configuration Flags**

| Flag | Value | Description |
| :--- | :--- | :--- |
| `DEFAULT` | 0x0 | Default event creation. |
| `BLOCKING_SYNC` | 0x1 | Busy-wait on blocking calls (lower latency). |
| `DISABLE_TIMING` | 0x2 | Event cannot record timing data (better performance for `query()` and `stream.wait_event()`). |
| `INTERPROCESS` | 0x4 | Event can be used as interprocess event (requires `DISABLE_TIMING`). |

Sources: [crates/cust/src/event.rs:28-49](), [crates/cust/src/event.rs:91-97]()

The CUDA documentation recommends using `DISABLE_TIMING | BLOCKING_SYNC` for optimal performance when timing is not needed, as stated in [crates/cust/src/event.rs:31-33]().

## Recording Events

Events are recorded on streams using the `record` method. This inserts the event into the stream's work queue. The event becomes "ready" when all work submitted to the stream before the `record` call has completed.

```rust
impl Event {
    pub fn record(&self, stream: &Stream) -> CudaResult<()>
}
```

If the event is created with `EventFlags::BLOCKING_SYNC`, the `record` call blocks until the event is actually recorded. Otherwise, it returns immediately [crates/cust/src/event.rs:105-106]().

**Event Recording Flow**

```mermaid
sequenceDiagram
    participant Host as "Host Thread"
    participant Stream as "Stream (CUstream)"
    participant Event as "Event (CUevent)"
    participant GPU as "GPU Hardware"
    
    Host->>Stream: "launch! kernel_1"
    Host->>Stream: "launch! kernel_2"
    Host->>Event: "Event::record(&stream)"
    Event->>Stream: "cuEventRecord()"
    Note over Stream,GPU: "Event inserted in queue"
    Host->>Stream: "launch! kernel_3"
    
    GPU->>GPU: "Execute kernel_1"
    GPU->>GPU: "Execute kernel_2"
    GPU->>Event: "Set CUevent status to Ready"
    GPU->>GPU: "Execute kernel_3"
```

Sources: [crates/cust/src/event.rs:99-137](), [crates/cust/src/stream.rs:1-11]()

## Synchronization Patterns

### Event Synchronization

The `Event::synchronize` method blocks the host thread until all work submitted before the event was recorded has completed.

```rust
impl Event {
    pub fn synchronize(&self) -> CudaResult<()>
}
```

The blocking behavior depends on the event's flags:
*   `BLOCKING_SYNC`: Thread sleeps (CPU-friendly).
*   Without `BLOCKING_SYNC`: Thread busy-waits (lower latency).

Sources: [crates/cust/src/event.rs:180-215]()

### Event Query (Non-blocking)

The `Event::query` method provides non-blocking status checking:

```rust
pub enum EventStatus {
    Ready,
    NotReady,
}

impl Event {
    pub fn query(&self) -> CudaResult<EventStatus>
}
```

Returns `EventStatus::Ready` if all work before the event has completed, or `EventStatus::NotReady` otherwise. This enables polling patterns without blocking the host thread.

Sources: [crates/cust/src/event.rs:51-63](), [crates/cust/src/event.rs:170-178]()

### Stream Synchronization

Streams provide their own synchronization primitive:

```rust
impl Stream {
    pub fn synchronize(&self) -> CudaResult<()>
}
```

This blocks until all work scheduled on the stream has completed. It is internally managed by the CUDA driver to ensure the stream is idle [crates/cust/src/stream.rs:195-219]().

### Context Synchronization

The `CurrentContext::synchronize` method blocks until all work in all streams in the current context has completed:

```rust
impl CurrentContext {
    pub fn synchronize() -> CudaResult<()>
}
```

Sources: [crates/cust/src/context/mod.rs:647-654]()

**Synchronization Scope Hierarchy**

```mermaid
graph TB
    Context["CurrentContext::synchronize()"]
    Stream1["Stream::synchronize() (stream_1)"]
    Stream2["Stream::synchronize() (stream_2)"]
    Event1["Event::synchronize() (event_1)"]
    Event2["Event::synchronize() (event_2)"]
    Event3["Event::synchronize() (event_3)"]
    
    Context -->|"Waits for all streams"| Stream1
    Context --> Stream2
    Stream1 -->|"Waits for all events in stream_1"| Event1
    Stream1 --> Event2
    Stream2 --> Event3
```

Sources: [crates/cust/src/event.rs:210-214](), [crates/cust/src/stream.rs:217-219](), [crates/cust/src/context/mod.rs:648-652]()

## Timing GPU Workloads

Events provide high-precision timing capabilities through the `elapsed_time_f32` and `elapsed` methods:

```rust
impl Event {
    pub fn elapsed_time_f32(&self, start: &Self) -> CudaResult<f32>
    pub fn elapsed(&self, start: &Self) -> CudaResult<Duration>
}
```

The `elapsed_time_f32` method returns the duration in milliseconds with approximately 0.5 microsecond resolution. The `elapsed` method converts this to a Rust `Duration` type.

**Timing Requirements and Errors**

| Condition | Result |
| :--- | :--- |
| Both events recorded and complete | Returns elapsed time. |
| Either event not complete | `CudaError::NotReady`. |
| Events from different contexts | `CudaError::InvalidHandle`. |
| `record` not called on either event | `CudaError::InvalidHandle`. |
| Either event has `DISABLE_TIMING` | `CudaError::InvalidHandle`. |

Sources: [crates/cust/src/event.rs:217-294]()

## Cross-Stream Synchronization

Events enable fine-grained dependencies between streams using the `Stream::wait_event` method:

```rust
impl Stream {
    pub fn wait_event(&self, event: &Event, flags: StreamWaitEventFlags) -> CudaResult<()>
}
```

This makes all future work on the stream wait for the event to complete. The synchronization is performed on the device when possible, avoiding host involvement.

**Cross-Stream Dependency Pattern**

```mermaid
sequenceDiagram
    participant Stream0 as "stream_0 (CUstream)"
    participant Event as "sync_event (CUevent)"
    participant Stream1 as "stream_1 (CUstream)"
    participant GPU as "GPU Scheduler"
    
    Note over Stream0: "Work Phase A"
    Stream0->>Event: "sync_event.record(&stream_0)"
    
    Stream1->>Event: "stream_1.wait_event(&sync_event, DEFAULT)"
    Note over Stream1,Event: "stream_1 future work blocked on device"
    
    GPU->>GPU: "Complete Phase A on stream_0"
    GPU->>Event: "Set Ready"
    
    Note over Stream1: "Work Phase B starts"
    GPU->>GPU: "Execute Phase B on stream_1"
```

Sources: [crates/cust/src/stream.rs:48-56](), [crates/cust/src/stream.rs:221-255]()

## Stream Callbacks

Streams support callback functions that execute on the host when work reaches a certain point:

```rust
impl Stream {
    pub fn add_callback<T>(&self, callback: Box<T>) -> CudaResult<()>
    where
        T: FnOnce(CudaResult<()>) + Send
}
```

The callback is inserted into the stream's work queue and executes after all previously queued work completes. Subsequently queued work will not execute until the callback finishes. Callbacks must not make any CUDA API calls [crates/cust/src/stream.rs:155]().

Sources: [crates/cust/src/stream.rs:149-193](), [crates/cust/src/stream.rs:351-363]()

## Event Lifecycle Management

Events implement RAII semantics and are automatically destroyed when dropped:

```rust
impl Drop for Event {
    fn drop(&mut self) {
        unsafe {
            let _ = cuEventDestroy(self.0);
        }
    }
}
```

For explicit error handling during destruction, use the `Event::drop` static method:

```rust
impl Event {
    pub fn drop(event: Event) -> DropResult<Event>
}
```

Sources: [crates/cust/src/event.rs:304-346](), [crates/cust/src/event.rs:348-354]()

## Code Entity Reference

**Primary Types and Methods**

| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `Event` | [crates/cust/src/event.rs:69]() | Event wrapper struct. |
| `Event::new` | [crates/cust/src/event.rs:91]() | Create new event. |
| `Event::record` | [crates/cust/src/event.rs:132]() | Record event on stream. |
| `Event::query` | [crates/cust/src/event.rs:170]() | Non-blocking status check. |
| `Event::synchronize` | [crates/cust/src/event.rs:210]() | Block until event complete. |
| `Event::elapsed_time_f32` | [crates/cust/src/event.rs:281]() | Time between events (ms). |
| `Stream::wait_event` | [crates/cust/src/stream.rs:251]() | Stream waits for event. |
| `Stream::add_callback` | [crates/cust/src/stream.rs:180]() | Add host callback to stream. |
| `EventFlags` | [crates/cust/src/event.rs:28]() | Event configuration bitflags. |
| `EventStatus` | [crates/cust/src/event.rs:52]() | Event completion status enum. |

Sources: [crates/cust/src/event.rs:1-404](), [crates/cust/src/stream.rs:1-364]()

---

# Page: Module Loading and Kernel Launching

# Module Loading and Kernel Launching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust/resources/add.cubin](crates/cust/resources/add.cubin)
- [crates/cust/resources/add.fatbin](crates/cust/resources/add.fatbin)
- [crates/cust/src/context/legacy.rs](crates/cust/src/context/legacy.rs)
- [crates/cust/src/context/mod.rs](crates/cust/src/context/mod.rs)
- [crates/cust/src/error.rs](crates/cust/src/error.rs)
- [crates/cust/src/event.rs](crates/cust/src/event.rs)
- [crates/cust/src/function.rs](crates/cust/src/function.rs)
- [crates/cust/src/graph.rs](crates/cust/src/graph.rs)
- [crates/cust/src/lib.rs](crates/cust/src/lib.rs)
- [crates/cust/src/link.rs](crates/cust/src/link.rs)
- [crates/cust/src/memory/array.rs](crates/cust/src/memory/array.rs)
- [crates/cust/src/memory/pointer.rs](crates/cust/src/memory/pointer.rs)
- [crates/cust/src/module.rs](crates/cust/src/module.rs)
- [crates/cust/src/stream.rs](crates/cust/src/stream.rs)

</details>



This page covers loading compiled GPU code into CUDA modules and launching kernels on the GPU using the `cust` library. This includes understanding module formats (PTX, CUBIN, Fatbin), configuring JIT compilation, retrieving kernel functions, and using the `launch!` macro to execute kernels with proper grid and block configurations.

For information about memory allocation and transfers needed for kernel parameters, see [Memory Management](#6.3). For information about streams used to queue kernel launches, see [Streams and Asynchronous Execution](#6.4).

## Module Formats and Loading

### Supported Module Formats

CUDA modules can be loaded from three different formats, each with specific use cases:

| Format | Description | File Extension | Portability |
|--------|-------------|----------------|-------------|
| **PTX** | Parallel Thread Execution - LLVM IR-like text assembly | `.ptx` | Portable across architectures, JIT compiled at load time |
| **CUBIN** | CUDA Binary - Architecture-specific binary code | `.cubin` | Architecture-specific (e.g., sm_70 only works on compute_70) |
| **Fatbin** | Fat Binary - Contains multiple PTX/CUBIN variants | `.fatbin` | Contains multiple architectures, driver selects best match |

**PTX** is generated by the `rustc_codegen_nvvm` backend and is the most flexible format since it can be JIT-compiled for any compatible architecture. **CUBIN** is faster to load but must match the device's compute capability exactly. **Fatbin** files contain multiple versions (PTX and/or CUBIN) for different architectures, allowing a single module to work across different GPU generations.

Sources: [crates/cust/src/module.rs:134-135](), [crates/cust/src/module.rs:170-172]()

### Module Type Selection

```mermaid
graph TB
    CompileTime["Compile Time<br/>(rustc_codegen_nvvm)"]
    PTXFile["PTX File<br/>(.ptx)"]
    PTXCompiler["PTX Compiler<br/>(ptx_compiler crate)"]
    CUBINFile["CUBIN File<br/>(.cubin)"]
    Linker["Linker<br/>(cust::link::Linker)"]
    FatbinFile["Fatbin File<br/>(.fatbin)"]
    
    Runtime["Runtime"]
    ModuleFromFile["Module::from_file()"]
    ModuleFromPTX["Module::from_ptx()"]
    ModuleFromCUBIN["Module::from_cubin()"]
    ModuleFromFatbin["Module::from_fatbin()"]
    JITCompile["JIT Compilation<br/>(libnvvm in driver)"]
    LoadedModule["Loaded Module<br/>(Module struct)"]
    
    CompileTime -->|"generates"| PTXFile
    PTXFile -->|"input to"| PTXCompiler
    PTXCompiler -->|"produces"| CUBINFile
    PTXFile -->|"input to"| Linker
    CUBINFile -->|"input to"| Linker
    Linker -->|"produces"| FatbinFile
    
    PTXFile -.->|"load at runtime"| Runtime
    CUBINFile -.->|"load at runtime"| Runtime
    FatbinFile -.->|"load at runtime"| Runtime
    
    Runtime --> ModuleFromFile
    Runtime --> ModuleFromPTX
    Runtime --> ModuleFromCUBIN
    Runtime --> ModuleFromFatbin
    
    ModuleFromPTX -->|"triggers"| JITCompile
    JITCompile --> LoadedModule
    ModuleFromFile -->|"via cuModuleLoad"| LoadedModule
    ModuleFromCUBIN --> LoadedModule
    ModuleFromFatbin -->|"may trigger"| JITCompile
    ModuleFromFatbin --> LoadedModule
```

Sources: [crates/cust/src/module.rs:131-302](), [crates/cust/src/link.rs:12-119]()

### Loading PTX Modules

The most common approach is loading PTX directly, which triggers JIT compilation by the CUDA driver:

```rust
// From a string (most common with include_str!)
let ptx_string = include_str!("path/to/kernel.ptx");
let module = Module::from_ptx(ptx_string, &[])?;

// With JIT options
let module = Module::from_ptx(ptx_string, &[
    ModuleJitOption::OptLevel(OptLevel::O4),
    ModuleJitOption::Target(JitTarget::Compute70),
])?;

// From a CStr (zero-copy)
let ptx_cstr = CString::new(ptx_string)?;
let module = Module::from_ptx_cstr(&ptx_cstr, &[])?;
```

The `Module::from_ptx()` method [crates/cust/src/module.rs:298-302]() accepts PTX code as a string and an array of `ModuleJitOption` for controlling JIT compilation behavior. Under the hood, it calls `cuModuleLoadDataEx` which invokes NVIDIA's PTX JIT compiler to generate architecture-specific machine code.

Sources: [crates/cust/src/module.rs:269-302]()

### Loading CUBIN and Fatbin Modules

CUBIN files are pre-compiled for specific architectures and load faster than PTX:

```rust
// Load CUBIN (must match device architecture)
let cubin_bytes = std::fs::read("kernel.cubin")?;
let module = Module::from_cubin(&cubin_bytes, &[])?;
```

Fatbin files contain multiple variants and allow the driver to select the best match:

```rust
// Load Fatbin (driver picks best variant)
let fatbin_bytes = std::fs::read("kernel.fatbin")?;
let module = Module::from_fatbin(&fatbin_bytes, &[])?;
```

The driver will prefer CUBIN if an exact architecture match exists, otherwise it falls back to JIT-compiling PTX if available in the fatbin [crates/cust/src/module.rs:170-172]().

Sources: [crates/cust/src/module.rs:193-220](), [crates/cust/src/module.rs:242-251]()

### JIT Compilation Options

The `ModuleJitOption` enum [crates/cust/src/module.rs:52-69]() provides control over PTX JIT compilation:

| Option | Description | Values |
|--------|-------------|--------|
| `MaxRegisters(u32)` | Limits register usage per thread | Any valid register count |
| `OptLevel(OptLevel)` | Optimization level | `O0` to `O4` (default) |
| `Target(CUjit_target)` | Target compute capability | e.g. `CU_TARGET_COMPUTE_70` |
| `DetermineTargetFromContext` | Auto-detect from current device | N/A |
| `Fallback(JitFallback)` | Strategy for architecture mismatch | `PreferPtx` or `PreferCompatibleBinary` |
| `GenerateDebugInfo(bool)` | Include debug information | `true`/`false` |
| `GenerateLineInfo(bool)` | Include line number information | `true`/`false` |

**Important implementation detail**: The CUDA driver API has an unusual quirk where `cuModuleLoadDataEx` expects option values to be passed by value (cast to `*mut c_void`) rather than by pointer when the value fits in a pointer. This is handled internally by `ModuleJitOption::into_raw()` [crates/cust/src/module.rs:72-118]().

Sources: [crates/cust/src/module.rs:26-118]()

## Retrieving Kernel Functions

### The Function Handle

After loading a module, kernel functions must be retrieved by name. The `Module::get_function()` method [crates/cust/src/module.rs:426-440]() returns a `Function` handle:

```rust
let module = Module::from_ptx(ptx_code, &[])?;
let kernel = module.get_function("my_kernel_name")?;
```

The function name must exactly match the symbol name in the compiled PTX. The `Function` struct [crates/cust/src/function.rs]() is a wrapper around `CUfunction` [crates/cust/src/function.rs:7](). It holds a `PhantomData` reference to the parent `Module` to ensure the module outlives any function handles [crates/cust/src/function.rs:239-242]().

Sources: [crates/cust/src/module.rs:426-440](), [crates/cust/src/function.rs:238-242]()

### Function Properties

The `Function` handle provides methods to query kernel properties and determine optimal launch configurations:

```rust
// Query occupancy for optimal launch config
let (min_grid_size, block_size) = kernel.suggested_launch_configuration(
    0,                    // dynamic shared memory per block
    0.into()             // block size limit (0 = no limit)
)?;

// Get function attributes
let max_threads = kernel.get_attribute(FunctionAttribute::MaxThreadsPerBlock)?;
```

The occupancy API [crates/cust/src/function.rs:313-343]() calculates the launch configuration that maximizes GPU utilization by considering hardware limits.

Sources: [crates/cust/src/function.rs:225-236](), [crates/cust/src/function.rs:313-343]()

## Kernel Launch Configuration

### Grid and Block Dimensions

CUDA organizes threads into a hierarchy. **Grid dimensions** specify how many blocks to launch, and **Block dimensions** specify how many threads per block.

Grid and block sizes are specified using the `GridSize` [crates/cust/src/function.rs:19-26]() and `BlockSize` [crates/cust/src/function.rs:124-131]() types, which can be constructed from:
- A single `u32` (1D: `GridSize::x(n)`)
- A tuple `(u32, u32)` (2D: `GridSize::xy(x, y)`)
- A tuple `(u32, u32, u32)` (3D: `GridSize::xyz(x, y, z)`)

Sources: [crates/cust/src/function.rs:19-150]()

### Launch Configuration Pattern

```mermaid
graph LR
    ProblemSize["Problem Size<br/>(e.g., array length)"]
    OccupancyAPI["suggested_launch_configuration()"]
    BlockSize["Block Size<br/>(threads per block)"]
    GridSize["Grid Size<br/>(blocks per grid)"]
    Launch["launch! macro"]
    
    ProblemSize -->|"input"| GridSize
    OccupancyAPI -->|"returns"| BlockSize
    BlockSize -->|"input"| GridSize
    BlockSize -->|"used in"| Launch
    GridSize -->|"used in"| Launch
```

Common pattern for 1D problems:

```rust
// Get optimal block size from occupancy API
let (_, block_size) = kernel.suggested_launch_configuration(0, 0.into())?;

// Calculate grid size to cover all elements
let grid_size = (ARRAY_LEN as u32 + block_size - 1) / block_size;

// Launch with calculated configuration
unsafe {
    launch!(kernel<<<grid_size, block_size, 0, stream>>>(/* args */))?;
}
```

Sources: [crates/cust/src/function.rs:313-343](), [crates/cust/src/stream.rs:257-288]()

## The launch! Macro

### Macro Syntax and Parameters

The `launch!` macro provides a syntax similar to CUDA C++:

```rust
unsafe {
    launch!(
        function<<<grid_size, block_size, shared_mem_bytes, stream>>>(
            param1,
            param2
        )
    )?;
}
```

This expands to a call to `Stream::launch()` [crates/cust/src/stream.rs:257-288](), which internally calls `cuLaunchKernel`. Parameters are passed as a slice of `*mut c_void` [crates/cust/src/stream.rs:282]().

The `launch!` macro is `unsafe` because it bypasses Rust's type system for kernel parameters. The programmer must ensure:
- Parameter types match the kernel's expectations.
- Device pointers (e.g., `DevicePointer<T>` [crates/cust/src/memory/pointer.rs:26]()) are valid.
- Grid/Block dimensions are within device limits.

Sources: [crates/cust/src/stream.rs:257-288](), [crates/cust/src/memory/pointer.rs:13-29]()

## Global Symbols

Modules can export global variables that can be accessed from the host:

```rust
// Get a symbol representing a global variable
let symbol = module.get_global::<u32>(&CString::new("my_constant")?)?;

// Read/Write to the global variable
symbol.copy_to(&mut host_value)?;
symbol.copy_from(&42u32)?;
```

The `Module::get_global()` method [crates/cust/src/module.rs:388-406]() returns a `Symbol<T>` handle. It verifies that the size of type `T` matches the symbol's size in the module [crates/cust/src/module.rs:399-401]().

Sources: [crates/cust/src/module.rs:388-406](), [crates/cust/src/module.rs:499-533]()

## Lifetime and Error Management

### Ownership

```mermaid
graph TB
    Module["Module<br/>(owns CUmodule)"]
    Function["Function<'a><br/>(borrows Module)"]
    Symbol["Symbol<'a, T><br/>(borrows Module)"]
    
    Module -->|"lifetime 'a"| Function
    Module -->|"lifetime 'a"| Symbol
```

The `Module` struct owns the `CUmodule` handle and calls `cuModuleUnload` when dropped [crates/cust/src/module.rs:486-497](). `Function` [crates/cust/src/function.rs:238]() and `Symbol` [crates/cust/src/module.rs:499]() carry a lifetime bound to the module.

### Error Handling

CUDA operations return `CudaResult<T>` [crates/cust/src/error.rs:119](). Kernel launches are asynchronous; errors in the kernel itself are often reported during subsequent synchronization calls like `stream.synchronize()` [crates/cust/src/stream.rs:338-350]().

Sources: [crates/cust/src/module.rs:486-497](), [crates/cust/src/error.rs:119](), [crates/cust/src/stream.rs:338-350]()

---

# Page: Textures, Surfaces, and Arrays

# Textures, Surfaces, and Arrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust/src/context/legacy.rs](crates/cust/src/context/legacy.rs)
- [crates/cust/src/context/mod.rs](crates/cust/src/context/mod.rs)
- [crates/cust/src/event.rs](crates/cust/src/event.rs)
- [crates/cust/src/graph.rs](crates/cust/src/graph.rs)
- [crates/cust/src/link.rs](crates/cust/src/link.rs)
- [crates/cust/src/memory/array.rs](crates/cust/src/memory/array.rs)
- [crates/cust/src/module.rs](crates/cust/src/module.rs)
- [crates/cust/src/stream.rs](crates/cust/src/stream.rs)
- [crates/cust/src/surface.rs](crates/cust/src/surface.rs)
- [crates/cust/src/texture.rs](crates/cust/src/texture.rs)

</details>



This page documents CUDA array objects, textures, and surfaces in the `cust` library. These specialized memory objects provide hardware-accelerated access patterns for multi-dimensional data, including texture filtering and surface writes. Arrays serve as the underlying storage, while textures and surfaces provide different access semantics on top of that storage.

For general GPU memory management (device buffers, unified memory, etc.), see [Memory Management](#6.3). For loading PTX modules that use these objects, see [Module Loading and Kernel Launching](#6.6).

## Overview of Arrays, Textures, and Surfaces

Arrays, textures, and surfaces form a three-tier system for specialized GPU memory access:

**Diagram: Relationship Between Arrays, Textures, and Surfaces**

```mermaid
graph TB
    subgraph "Host Code (cust)"
        ArrayObject["ArrayObject<br/>crates/cust/src/memory/array.rs"]
        Texture["Texture<br/>crates/cust/src/texture.rs"]
        Surface["Surface<br/>crates/cust/src/surface.rs"]
    end
    
    subgraph "Resource Binding"
        ResourceDescriptor["ResourceDescriptor<br/>ty: ResourceType::Array"]
        TextureDescriptor["TextureDescriptor<br/>filtering, addressing modes"]
        ResourceViewDescriptor["ResourceViewDescriptor<br/>format interpretation"]
    end
    
    subgraph "Kernel Usage"
        TextureHandle["TextureHandle (c_ulonglong)<br/>passed to kernel"]
        SurfaceHandle["SurfaceHandle (c_ulonglong)<br/>passed to kernel"]
    end
    
    subgraph "CUDA Hardware"
        TextureCache["Texture Cache<br/>hardware filtering"]
        SurfaceCache["Surface Cache<br/>hardware writes"]
    end
    
    ArrayObject -->|"stores data"| ResourceDescriptor
    ResourceDescriptor -->|"new()"| Texture
    ResourceDescriptor -->|"new()"| Surface
    TextureDescriptor -->|"configures"| Texture
    ResourceViewDescriptor -->|"optional view"| Texture
    
    Texture -->|"handle()"| TextureHandle
    Surface -->|"handle()"| SurfaceHandle
    
    TextureHandle -->|"tex1D/tex2D/tex3D"| TextureCache
    SurfaceHandle -->|"surf1Dwrite/surf2Dwrite"| SurfaceCache
```

Sources: [crates/cust/src/memory/array.rs:308-320](), [crates/cust/src/texture.rs:399-509](), [crates/cust/src/surface.rs:17-83]()

| Type | Purpose | Access Pattern | Primary Use Case |
|------|---------|----------------|------------------|
| `ArrayObject` | Multi-dimensional storage | Direct or via texture/surface | Foundation for textures and surfaces |
| `Texture` | Read-only access with filtering | Hardware-interpolated reads | Image processing, sampling |
| `Surface` | Write access to arrays | Unfiltered writes | Render targets, compute outputs |

## ArrayObject: Multi-Dimensional Storage

`ArrayObject` represents a CUDA array - multi-dimensional memory optimized for spatial locality. Arrays can be 1D, 2D, or 3D, and support specialized variants like layered arrays and cubemaps.

### Array Format and Descriptor

Arrays are described by `ArrayFormat` and `ArrayDescriptor`:

**Diagram: ArrayDescriptor Configuration**

```mermaid
graph TB
    ArrayDescriptor["ArrayDescriptor<br/>from_dims_format/new"]
    
    Dims["dims: [usize; 3]<br/>width, height, depth"]
    Format["format: ArrayFormat<br/>U8/U16/U32/I8/I16/I32/F32/F64"]
    NumChannels["num_channels: c_uint<br/>1, 2, or 4"]
    Flags["flags: ArrayObjectFlags<br/>LAYERED/SURFACE_LDST/CUBEMAP/TEXTURE_GATHER"]
    
    ArrayDescriptor --> Dims
    ArrayDescriptor --> Format
    ArrayDescriptor --> NumChannels
    ArrayDescriptor --> Flags
    
    Dims -->|"validates"| Checks["Validation Rules:<br/>width > 0<br/>if depth > 0 then height > 0<br/>cubemap: width == height"]
    Format -->|"determines"| MemSize["Memory Size Per Element<br/>1/2/4/8 bytes"]
    NumChannels -->|"multiplies"| TotalSize["Total Element Size<br/>format.mem_size() * num_channels"]
    Flags -->|"modifies"| Behavior["Array Behavior:<br/>LAYERED: depth = layers<br/>SURFACE_LDST: bindable to surface<br/>CUBEMAP: depth = 6 or 6*layers"]
```

Sources: [crates/cust/src/memory/array.rs:190-306](), [crates/cust/src/memory/array.rs:27-60]()

The `ArrayFormat` enum specifies the data type:

```rust
ArrayFormat::U8    // Unsigned 8-bit integer (1 byte)
ArrayFormat::U16   // Unsigned 16-bit integer (2 bytes)
ArrayFormat::U32   // Unsigned 32-bit integer (4 bytes)
ArrayFormat::I8    // Signed 8-bit integer (1 byte)
ArrayFormat::I16   // Signed 16-bit integer (2 bytes)
ArrayFormat::I32   // Signed 32-bit integer (4 bytes)
ArrayFormat::F32   // 32-bit floating point (4 bytes)
ArrayFormat::F64   // 64-bit floating point (8 bytes)
```

Sources: [crates/cust/src/memory/array.rs:27-159]()

### Creating Arrays

`ArrayObject` provides multiple constructors for different array types:

**Diagram: ArrayObject Creation Methods**

```mermaid
graph LR
    subgraph "Creation Methods"
        new["new(dims, format, channels)<br/>Generic 1D/2D/3D"]
        new_1d["new_1d(width, format, channels)<br/>1D array"]
        new_2d["new_2d([w,h], format, channels)<br/>2D array"]
        new_layered["new_layered([w,h], layers, fmt, ch)<br/>Layered 1D/2D"]
        new_layered_1d["new_layered_1d(w, layers, fmt, ch)<br/>Layered 1D"]
        new_cubemap["new_cubemap(side, format, channels)<br/>Cubemap (6 faces)"]
        new_layered_cubemap["new_layered_cubemap(side, layers, fmt, ch)<br/>Layered cubemap"]
        from_descriptor["from_descriptor(&ArrayDescriptor)<br/>Custom configuration"]
    end
    
    subgraph "Internal Process"
        Validate["Validate Dimensions<br/>Against Device Limits"]
        Allocate["cuArray3DCreate()<br/>CUDA Driver API"]
        Handle["ArrayObject { handle }"]
    end
    
    new --> from_descriptor
    new_1d --> from_descriptor
    new_2d --> from_descriptor
    new_layered --> from_descriptor
    new_layered_1d --> from_descriptor
    new_cubemap --> from_descriptor
    new_layered_cubemap --> from_descriptor
    
    from_descriptor --> Validate
    Validate --> Allocate
    Allocate --> Handle
```

Sources: [crates/cust/src/memory/array.rs:489-728](), [crates/cust/src/memory/array.rs:316-487]()

Example dimensions validation rules enforced in debug mode:

| Array Type | Width | Height | Depth | Constraints |
|------------|-------|--------|-------|-------------|
| 1D | > 0 | 0 | 0 | Width ≤ MaxTexture1DWidth |
| 2D | > 0 | > 0 | 0 | Width ≤ MaxTexture2DWidth, Height ≤ MaxTexture2DHeight |
| 3D | > 0 | > 0 | > 0 | All dimensions within MaxTexture3D limits |
| Layered 1D | > 0 | 0 | layers | Depth = number of layers |
| Layered 2D | > 0 | > 0 | layers | Depth = number of layers |
| Cubemap | side | side | 6 | Width == Height, Depth == 6 |
| Layered Cubemap | side | side | 6×layers | Width == Height, Depth % 6 == 0 |

Sources: [crates/cust/src/memory/array.rs:322-479]()

### Copying Data To and From Arrays

Arrays support copying data between host and device:

**Diagram: Array Data Transfer Operations**

```mermaid
graph TB
    HostMem["Host Memory<br/>T: ArrayPrimitive"]
    ArrayObj["ArrayObject"]
    
    subgraph "Copy Operations"
        copy_from["copy_from(&[T])<br/>Host → Device"]
        copy_to["copy_to(&mut [T])<br/>Device → Host"]
    end
    
    subgraph "CUDA API Calls"
        cuMemcpyHtoA["cuMemcpyHtoA<br/>1D arrays"]
        cuMemcpy2D["cuMemcpy2D<br/>2D arrays"]
        cuMemcpyAtoH["cuMemcpyAtoH<br/>1D arrays from device"]
        cuMemcpy2D_DtoH["cuMemcpy2D<br/>2D arrays from device"]
    end
    
    HostMem -->|"array.copy_from(data)"| copy_from
    copy_from -->|"height == 0 && depth == 0"| cuMemcpyHtoA
    copy_from -->|"depth == 0"| cuMemcpy2D
    
    ArrayObj -->|"array.copy_to(&mut data)"| copy_to
    copy_to -->|"height == 0 && depth == 0"| cuMemcpyAtoH
    copy_to -->|"depth == 0"| cuMemcpy2D_DtoH
    
    copy_from -->|"validates size match"| ArrayObj
    copy_to -->|"validates size match"| HostMem
```

Sources: [crates/cust/src/memory/array.rs:751-835]()

The `ArrayPrimitive` trait restricts types to CUDA-compatible primitives (u8, u16, u32, i8, i16, i32, f32, f64). Copy operations validate that the total memory size matches:

```rust
array_size = width × max(height, 1) × max(depth, 1) × num_channels × format.mem_size()
```

Sources: [crates/cust/src/memory/array.rs:66-125](), [crates/cust/src/memory/array.rs:755-793]()

## Textures: Hardware-Accelerated Reads

`Texture` objects provide read-only access to arrays with hardware-accelerated filtering and addressing modes. Textures are created from arrays and configured with `TextureDescriptor` and optional `ResourceViewDescriptor`.

### Texture Configuration

**Diagram: Texture Creation Pipeline**

```mermaid
graph TB
    subgraph "Input Components"
        Array["ArrayObject<br/>underlying storage"]
        TexDesc["TextureDescriptor<br/>filtering and addressing"]
        ResDesc["ResourceDescriptor<br/>ResourceType::Array"]
        ViewDesc["ResourceViewDescriptor<br/>optional format reinterpretation"]
    end
    
    subgraph "TextureDescriptor Fields"
        AddrMode["address_modes: [TextureAdressingMode; 3]<br/>Wrap/Clamp/Mirror/Border per dimension"]
        FilterMode["filter_mode: TextureFilterMode<br/>Point/Linear"]
        Flags["flags: TextureDescriptorFlags<br/>READ_AS_INTEGER/NORMALIZED_COORDINATES"]
        Anisotropy["max_anisotropy: u32<br/>1-16 for anisotropic filtering"]
        MipMap["mipmap_filter_mode: TextureFilterMode<br/>mipmap_level_bias: f32<br/>min/max_mipmap_level_clamp: f32"]
        BorderColor["border_color: [f32; 4]<br/>RGBA for Border addressing"]
    end
    
    subgraph "Creation"
        TexNew["Texture::new(resource_desc, texture_desc, view_desc)"]
        TexFromArray["Texture::from_array(array)<br/>uses default descriptors"]
    end
    
    subgraph "Result"
        TexHandle["Texture { handle: CUtexObject }<br/>handle() → TextureHandle"]
    end
    
    Array -->|"into ResourceDescriptor"| ResDesc
    ResDesc --> TexNew
    TexDesc --> TexNew
    ViewDesc -->|"optional"| TexNew
    
    TexDesc --> AddrMode
    TexDesc --> FilterMode
    TexDesc --> Flags
    TexDesc --> Anisotropy
    TexDesc --> MipMap
    TexDesc --> BorderColor
    
    Array --> TexFromArray
    TexFromArray --> TexHandle
    TexNew --> TexHandle
```

Sources: [crates/cust/src/texture.rs:60-133](), [crates/cust/src/texture.rs:425-464]()

Key texture configuration options:

| Field | Type | Purpose |
|-------|------|---------|
| `address_modes` | `[TextureAdressingMode; 3]` | Out-of-bounds behavior per dimension (X, Y, Z) |
| `filter_mode` | `TextureFilterMode` | Point (nearest) or Linear interpolation |
| `flags` | `TextureDescriptorFlags` | READ_AS_INTEGER, NORMALIZED_COORDINATES, etc. |
| `max_anisotropy` | `u32` | Anisotropic filtering ratio (1-16) |
| `border_color` | `[f32; 4]` | RGBA color when using Border addressing mode |

Sources: [crates/cust/src/texture.rs:62-96]()

`TextureAdressingMode` options:

```rust
Wrap   = 0  // Wraps coordinates (repeating texture)
Clamp  = 1  // Clamps to edge values
Mirror = 2  // Mirrors at boundaries
Border = 3  // Uses border_color for out-of-bounds access
```

Sources: [crates/cust/src/texture.rs:21-33]()

### Resource Views and Format Reinterpretation

`ResourceViewDescriptor` allows reinterpreting array data with different formats, useful for block-compressed textures:

**Diagram: ResourceViewDescriptor Usage**

```mermaid
graph TB
    subgraph "Original Array"
        OrigArray["ArrayObject<br/>format: U32, channels: 2<br/>100x100"]
    end
    
    subgraph "Resource View"
        ViewDesc["ResourceViewDescriptor<br/>format: BC1 (block compressed)<br/>width: 400, height: 400"]
    end
    
    subgraph "Interpreted Texture"
        Texture["Texture with BC1 interpretation<br/>reads as compressed data"]
    end
    
    OrigArray -->|"raw data"| ViewDesc
    ViewDesc -->|"reinterprets format"| Texture
    
    Note["Note: BC1/BC4 require U32x2<br/>BC2/BC3/BC5-7 require U32x4"]
```

Sources: [crates/cust/src/texture.rs:136-315]()

`ResourceViewFormat` supports numerous formats including:

- Scalar types: `U8x1`, `U16x1`, `U32x1`, `I8x1`, `I16x1`, `I32x1`, `F16x1`, `F32x1`
- Vector types: `U8x2`, `U8x4`, `U16x2`, `U16x4`, etc.
- Block-compressed: `BC1` through `BC7`, `BC4U`, `BC4S`, `BC5U`, `BC5S`, `BC6HU`, `BC6HS`

Sources: [crates/cust/src/texture.rs:141-248]()

### Using Textures in Kernels

Textures are passed to kernels as `TextureHandle` (a `c_ulonglong`):

```rust
let texture = Texture::from_array(array)?;
let handle: TextureHandle = texture.handle();

// In kernel launch:
launch!(kernel<<<grid, block, 0, stream>>>(handle, ...))?;
```

In device code, use CUDA's texture intrinsics:
- `tex1D()`, `tex2D()`, `tex3D()` for reading
- Hardware performs interpolation based on `TextureDescriptor` settings

Sources: [crates/cust/src/texture.rs:423-429](), [crates/cust/src/texture.rs:465-472]()

## Surfaces: Write Access to Arrays

`Surface` objects provide write access to arrays from kernels. Unlike textures, surfaces do not provide filtering but enable direct writes to array storage.

**Diagram: Surface Creation and Usage**

```mermaid
graph TB
    subgraph "Host-Side Creation"
        Array["ArrayObject<br/>must have SURFACE_LDST flag"]
        ResDesc["ResourceDescriptor<br/>flags: empty<br/>ty: ResourceType::Array"]
        SurfNew["Surface::new(resource_desc)"]
        SurfFromArray["Surface::from_array(array)"]
    end
    
    subgraph "Kernel Usage"
        SurfHandle["SurfaceHandle (c_ulonglong)<br/>surface.handle()"]
        SurfWrite["Device code:<br/>surf1Dwrite()<br/>surf2Dwrite()<br/>surf3Dwrite()"]
    end
    
    Array -->|"with SURFACE_LDST"| ResDesc
    Array --> SurfFromArray
    ResDesc --> SurfNew
    SurfFromArray --> SurfHandle
    SurfNew --> SurfHandle
    SurfHandle -->|"passed to kernel"| SurfWrite
```

Sources: [crates/cust/src/surface.rs:17-83](), [crates/cust/src/memory/array.rs:161-180]()

Key differences from textures:

| Aspect | Texture | Surface |
|--------|---------|---------|
| Access | Read-only | Write-only (typically) |
| Filtering | Hardware interpolation | None |
| Array Flag | None required | `SURFACE_LDST` required |
| Device Functions | `tex1D/2D/3D()` | `surf1Dwrite/2Dwrite/3Dwrite()` |

The `ArrayObjectFlags::SURFACE_LDST` flag must be set when creating arrays that will be bound to surfaces:

```rust
let flags = ArrayObjectFlags::SURFACE_LDST;
let descriptor = ArrayDescriptor::new(dims, format, num_channels, flags);
let array = ArrayObject::from_descriptor(&descriptor)?;
let surface = Surface::from_array(array)?;
```

Sources: [crates/cust/src/memory/array.rs:169-170](), [crates/cust/src/surface.rs:58-64]()

## Resource Ownership and Lifetime

Both `Texture` and `Surface` objects take ownership of the underlying `ArrayObject`. The array can be recovered using `into_array()`:

**Diagram: Resource Ownership Flow**

```mermaid
graph LR
    subgraph "Creation Phase"
        Array1["ArrayObject<br/>owns CUDA array"]
        TexCreate["Texture::from_array(array)"]
        SurfCreate["Surface::from_array(array)"]
    end
    
    subgraph "Usage Phase"
        TexObj["Texture<br/>owns array internally"]
        SurfObj["Surface<br/>owns array internally"]
        HandleUse["Use handle() in kernels"]
    end
    
    subgraph "Recovery Phase"
        IntoArray["into_array()"]
        Array2["Option<ArrayObject><br/>array ownership returned"]
    end
    
    Array1 -->|"moves ownership"| TexCreate
    Array1 -->|"moves ownership"| SurfCreate
    TexCreate --> TexObj
    SurfCreate --> SurfObj
    TexObj --> HandleUse
    SurfObj --> HandleUse
    TexObj -->|"consumes self"| IntoArray
    SurfObj -->|"consumes self"| IntoArray
    IntoArray --> Array2
```

Sources: [crates/cust/src/texture.rs:474-480](), [crates/cust/src/surface.rs:66-72]()

When `Texture` or `Surface` is dropped without calling `into_array()`, the underlying array is destroyed via the CUDA driver API (`cuTexObjectDestroy`/`cuSurfObjectDestroy` followed by `cuArrayDestroy`).

Sources: [crates/cust/src/texture.rs:407-421](), [crates/cust/src/surface.rs:22-36]()

## Common Usage Patterns

### Pattern 1: Simple Texture for Image Sampling

```rust
// Create 2D array for an image
let width = 512;
let height = 512;
let array = ArrayObject::new_2d([width, height], ArrayFormat::F32, 4)?; // RGBA

// Copy image data from host
let image_data: Vec<f32> = vec![0.0; width * height * 4];
array.copy_from(&image_data)?;

// Create texture with linear filtering
let mut tex_desc = TextureDescriptor::default();
tex_desc.filter_mode = TextureFilterMode::Linear;
tex_desc.adress_modes = [TextureAdressingMode::Clamp; 3];

let texture = Texture::new(
    ResourceDescriptor {
        flags: ResourceDescriptorFlags::empty(),
        ty: ResourceType::Array { array },
    },
    tex_desc,
    None,
)?;

// Pass to kernel
let tex_handle = texture.handle();
```

Sources: [crates/cust/src/memory/array.rs:571-578](), [crates/cust/src/texture.rs:83-96](), [crates/cust/src/texture.rs:431-463]()

### Pattern 2: Surface for Render Target

```rust
// Create array with SURFACE_LDST flag
let descriptor = ArrayDescriptor::new(
    [width, height, 0],
    ArrayFormat::U8,
    4, // RGBA
    ArrayObjectFlags::SURFACE_LDST,
);
let array = ArrayObject::from_descriptor(&descriptor)?;

// Create surface for writing
let surface = Surface::from_array(array)?;
let surf_handle = surface.handle();

// Launch kernel that writes to surface
launch!(render_kernel<<<grid, block, 0, stream>>>(surf_handle, ...))?;

// Recover array and copy result to host
let array = surface.into_array()?.unwrap();
let mut output = vec![0u8; width * height * 4];
array.copy_to(&mut output)?;
```

Sources: [crates/cust/src/memory/array.rs:202-219](), [crates/cust/src/surface.rs:58-64](), [crates/cust/src/memory/array.rs:800-835]()

### Pattern 3: Cubemap Texture

```rust
// Create cubemap array (6 faces)
let face_size = 256;
let cubemap = ArrayObject::new_cubemap(face_size, ArrayFormat::F32, 3)?; // RGB

// Copy face data (6 faces × face_size × face_size × 3 channels)
let face_data: Vec<f32> = vec![0.0; 6 * face_size * face_size * 3];
cubemap.copy_from(&face_data)?;

// Create texture for cubemap sampling
let texture = Texture::from_array(cubemap)?;
```

Sources: [crates/cust/src/memory/array.rs:679-686]()

## Implementation Details

### Driver API Mapping

The implementation wraps CUDA Driver API functions:

| Rust Function | CUDA Driver API |
|---------------|-----------------|
| `ArrayObject::from_descriptor()` | `cuArray3DCreate()` |
| `ArrayObject::copy_from()` | `cuMemcpyHtoA()`, `cuMemcpy2D()` |
| `ArrayObject::copy_to()` | `cuMemcpyAtoH()`, `cuMemcpy2D()` |
| `Texture::new()` | `cuTexObjectCreate()` |
| `Surface::new()` | `cuSurfObjectCreate()` |
| `ArrayObject::drop()` | `cuArrayDestroy()` |
| `Texture::drop()` | `cuTexObjectDestroy()` |
| `Surface::drop()` | `cuSurfObjectDestroy()` |

Sources: [crates/cust/src/memory/array.rs:481-487](), [crates/cust/src/memory/array.rs:766-793](), [crates/cust/src/texture.rs:437-459](), [crates/cust/src/surface.rs:46-55]()

### Memory Layout Considerations

CUDA arrays use opaque internal layouts optimized for spatial locality. This differs from linear `DeviceBuffer` memory:

- Arrays may use tiling or swizzling for cache efficiency
- Layout is not directly accessible to user code
- Must use copy operations or texture/surface access
- No pointer arithmetic or direct addressing

Sources: [crates/cust/src/memory/array.rs:1-5]()

### Thread Safety

All array, texture, and surface types implement `Send` and `Sync`, allowing safe transfer between threads. However, the underlying CUDA resources are tied to the context in which they were created.

Sources: [crates/cust/src/memory/array.rs:313-314](), [crates/cust/src/texture.rs:406](), [crates/cust/src/surface.rs:17]()

---

# Page: FFI and Low-Level Bindings

# FFI and Low-Level Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust_core/Cargo.toml](crates/cust_core/Cargo.toml)
- [crates/cust_core/src/lib.rs](crates/cust_core/src/lib.rs)
- [crates/cust_raw/Cargo.toml](crates/cust_raw/Cargo.toml)
- [crates/cust_raw/build/callbacks.rs](crates/cust_raw/build/callbacks.rs)
- [crates/cust_raw/build/cuda_sdk.rs](crates/cust_raw/build/cuda_sdk.rs)
- [crates/cust_raw/build/main.rs](crates/cust_raw/build/main.rs)

</details>



## Purpose and Scope

This document covers the Foreign Function Interface (FFI) layer that bridges Rust code with NVIDIA's CUDA C libraries. The core of this layer is the `cust_raw` crate, which provides automatically-generated Rust bindings to CUDA's C APIs through the `bindgen` tool.

This page provides a high-level overview of the FFI architecture and binding generation system. For detailed information about specific subsystems, see:
- [cust_raw Architecture](#7.1) for internal architecture and feature flags.
- [CUDA SDK Discovery](#7.2) for the `CudaSdk` discovery mechanisms.
- [Build-Time Binding Generation](#7.3) for the build-time binding generation process.
- [Host-Side Programming](#6) for host-side programming using the safe `cust` wrapper over `cust_raw`.

**Sources:** [crates/cust_raw/build/main.rs:1-106](), [crates/cust_raw/Cargo.toml:1-40]()

## The FFI Layer Architecture

The rust-cuda project uses a layered approach to CUDA integration, with `cust_raw` serving as the foundational FFI layer:

```mermaid
graph TB
    subgraph "Rust Application Layer"
        UserApp["User Application"]
        Cust["cust<br/>(Safe Wrapper)"]
        NVVM["nvvm<br/>(High-level libnvvm)"]
        PTXComp["ptx_compiler<br/>(High-level PTX compiler)"]
        Blastoff["blastoff, cudnn<br/>(Specialized Libraries)"]
    end
    
    subgraph "FFI Boundary"
        CustRaw["cust_raw<br/>(Raw FFI Bindings)"]
    end
    
    subgraph "CUDA C Libraries"
        DriverAPI["libcuda.so<br/>(Driver API)"]
        RuntimeAPI["libcudart.so<br/>(Runtime API)"]
        LibNVVM["libnvvm.so<br/>(NVVM Compiler)"]
        CuBLAS["libcublas.so<br/>(Linear Algebra)"]
        PTXCompiler["libnvptxcompiler.so<br/>(PTX Compiler)"]
    end
    
    UserApp -->|uses| Cust
    UserApp -->|uses| NVVM
    UserApp -->|uses| PTXComp
    UserApp -->|uses| Blastoff
    
    Cust -->|depends on<br/>feature: driver| CustRaw
    NVVM -->|depends on<br/>feature: nvvm| CustRaw
    PTXComp -->|depends on<br/>feature: nvptx-compiler| CustRaw
    Blastoff -->|depends on<br/>feature: cublas| CustRaw
    
    CustRaw -->|FFI calls| DriverAPI
    CustRaw -->|FFI calls| RuntimeAPI
    CustRaw -->|FFI calls| LibNVVM
    CustRaw -->|FFI calls| CuBLAS
    CustRaw -->|FFI calls| PTXCompiler
```

**Diagram: FFI Layer Architecture**

The `cust_raw` crate acts as a thin, unsafe FFI layer that exposes CUDA's C APIs to Rust. Higher-level crates build safe, ergonomic abstractions on top of these raw bindings. This separation allows:

- **Type safety**: Raw bindings maintain exact C ABI compatibility.
- **Selective compilation**: Feature flags control which libraries are bound [crates/cust_raw/Cargo.toml:29-39]().
- **Zero overhead**: No runtime cost for the FFI boundary itself.
- **Flexibility**: Multiple high-level crates can share the same FFI foundation.

**Sources:** [crates/cust_raw/Cargo.toml:1-40](), [crates/cust_raw/build/main.rs:76-108]()

## Feature-Based Binding Generation

The `cust_raw` crate uses Cargo features to control which CUDA libraries are bound at build time. This modular approach minimizes compilation time and binary size by only generating bindings for required libraries.

| Feature Flag | CUDA Library | C Header | Generated Module | Link Library |
|--------------|--------------|----------|------------------|--------------|
| `driver` (default) | CUDA Driver API | `driver_wrapper.h` | `driver_sys.rs` | `libcuda` |
| `runtime` | CUDA Runtime API | `runtime_wrapper.h` | `runtime_sys.rs` | `libcudart` |
| `cublas` | cuBLAS | `cublas_wrapper.h` | `cublas_sys.rs` | `libcublas` |
| `cublaslt` | cuBLAS LT | `cublas_wrapper.h` | `cublas_sys.rs` | `libcublaslt` |
| `cublasxt` | cuBLAS XT | `cublas_wrapper.h` | `cublas_sys.rs` | `libcublas` |
| `cudnn` | cuDNN | (N/A) | (N/A) | (N/A) |
| `nvptx-compiler` | PTX Compiler | `nvptx_compiler_wrapper.h` | `nvptx_compiler_sys.rs` | (none) |
| `nvvm` | libnvvm | `nvvm_wrapper.h` | `nvvm_sys.rs` | `libnvvm` |

The build script [crates/cust_raw/build/main.rs:76-108]() conditionally generates bindings and emits linker directives based on enabled features:

```rust
// Example: NVVM feature enables binding generation and linking
if cfg!(feature = "nvvm") {
    for libdir in sdk.nvvm_library_paths() {
        println!("cargo::rustc-link-search=native={}", libdir.display());
    }
    println!("cargo::rustc-link-lib=dylib=nvvm");
    // Also copies libdevice.bc for GPU standard library functions
    let dest = outdir.join("libdevice.bc");
    let _ = fs::remove_file(&dest);
    fs::copy(sdk.libdevice_bitcode_path(), &dest).expect("Cannot copy libdevice bitcode file.");
}
```

**Sources:** [crates/cust_raw/Cargo.toml:30-39](), [crates/cust_raw/build/main.rs:76-108]()

## Build-Time Binding Generation Pipeline

The `cust_raw` crate generates FFI bindings at build time using the `bindgen` tool, which parses C headers and produces corresponding Rust declarations:

```mermaid
graph LR
    subgraph "Build Environment"
        BuildScript["build/main.rs<br/>main()"]
        SDK["CudaSdk<br/>(cuda_sdk.rs)"]
    end
    
    subgraph "Per-Feature Pipeline"
        Header["C Header Wrapper<br/>(e.g., driver_wrapper.h)"]
        Bindgen["bindgen::Builder"]
        Clang["Clang Parser"]
        Callbacks["BindgenCallbacks<br/>(callbacks.rs)"]
        Output["Generated .rs<br/>(e.g., driver_sys.rs)"]
    end
    
    subgraph "Cargo Integration"
        Metadata["cargo::metadata=*<br/>(SDK paths, versions)"]
        LinkSearch["cargo::rustc-link-search"]
        LinkLib["cargo::rustc-link-lib"]
    end
    
    BuildScript -->|locates| SDK
    BuildScript -->|for each feature| Header
    
    Header -->|input to| Bindgen
    SDK -->|provides include paths| Bindgen
    Bindgen -->|uses| Clang
    Bindgen -->|callbacks| Callbacks
    Callbacks -->|function renames| Bindgen
    Bindgen -->|generates| Output
    
    BuildScript -->|emits| Metadata
    BuildScript -->|emits| LinkSearch
    BuildScript -->|emits| LinkLib
    
    Output -->|included by| CustRaw["cust_raw crate"]
    LinkLib -->|links| CUDALibs["CUDA shared libraries"]
```

**Diagram: Build-Time Binding Generation Pipeline**

Key aspects of the binding generation process:

1. **SDK Discovery**: The build script first locates the CUDA SDK installation using `CudaSdk::new()` [crates/cust_raw/build/main.rs:43]().
2. **Feature-Based Selection**: Only enabled features trigger binding generation (e.g., `create_cuda_driver_bindings`) [crates/cust_raw/build/main.rs:70-74]().
3. **Bindgen Configuration**: Each library uses a customized `bindgen::Builder` with:
   - Include paths from the SDK [crates/cust_raw/build/main.rs:132-136]().
   - Allowlists for types, functions, and variables [crates/cust_raw/build/main.rs:137-143]().
   - Custom callbacks for function renaming and cargo metadata [crates/cust_raw/build/main.rs:124-131]().
   - Derive traits (`Default`, `Eq`, `Hash`, `Ord`) [crates/cust_raw/build/main.rs:153-156]().
4. **Output Generation**: Bindings are written to the directory specified by the `OUT_DIR` environment variable [crates/cust_raw/build/main.rs:35-37]().
5. **Metadata Emission**: SDK paths and version information are exposed to dependent crates [crates/cust_raw/build/main.rs:45-63]().

**Sources:** [crates/cust_raw/build/main.rs:34-108](), [crates/cust_raw/build/main.rs:111-161]()

## Bindgen Customization

Each CUDA library requires specific bindgen configuration. For example, the CUDA Driver API binding generation [crates/cust_raw/build/main.rs:111-161]() includes:

**Type Filtering:**
```rust
.allowlist_type("^CU.*")           // CUDA types (CUdevice, CUcontext, etc.)
.allowlist_type("^cuuint(32|64)_t") // Integer types
.allowlist_type("^cudaError_enum")  // Error enumerations
.allowlist_var("^CU.*")             // Constants
.allowlist_function("^cu.*")        // Functions (cuInit, cuMemAlloc, etc.)
```

**Special Handling:**
```rust
.no_partialeq("CUDA_HOST_NODE_PARAMS.*")  // Disable trait for complex types
.no_hash("CUDA_HOST_NODE_PARAMS.*")
.no_copy("CUDA_HOST_NODE_PARAMS.*")
.must_use_type("CUresult")                // Force error checking
```

**Custom Callbacks:**
The `BindgenCallbacks` implementation [crates/cust_raw/build/callbacks.rs:10-20]() provides custom processing, including `FunctionRenames` to handle macro-based function aliasing in CUDA headers [crates/cust_raw/build/callbacks.rs:103-112]().

**Sources:** [crates/cust_raw/build/main.rs:119-161](), [crates/cust_raw/build/callbacks.rs:10-112]()

## Metadata Export for Dependent Crates

The `cust_raw` build script exports metadata that dependent crates can consume in their own build scripts via `DEP_CUDA_*` variables:

```mermaid
graph TB
    subgraph "cust_raw build/main.rs"
        Discovery["CudaSdk Discovery"]
        MetadataEmit["Metadata Emission<br/>cargo::metadata=*"]
    end
    
    subgraph "Exported Metadata"
        Root["DEP_CUDA_ROOT<br/>(SDK install path)"]
        DriverVer["DEP_CUDA_DRIVER_VERSION<br/>(e.g., 12080)"]
        DriverMajor["DEP_CUDA_DRIVER_VERSION_MAJOR"]
        DriverMinor["DEP_CUDA_DRIVER_VERSION_MINOR"]
        RuntimeVer["DEP_CUDA_RUNTIME_VERSION"]
        Includes["DEP_CUDA_INCLUDES<br/>(platform-specific separator)"]
        NVVMIncludes["DEP_CUDA_NVVM_INCLUDES<br/>(NVVM header paths)"]
    end
    
    subgraph "Dependent Crates"
        CudaBuilder["cuda_builder<br/>build script"]
        RustcNVVM["rustc_codegen_nvvm<br/>build script"]
        UserBuildScript["User project<br/>build.rs"]
    end
    
    Discovery --> MetadataEmit
    
    MetadataEmit --> Root
    MetadataEmit --> DriverVer
    MetadataEmit --> DriverMajor
    MetadataEmit --> DriverMinor
    MetadataEmit --> RuntimeVer
    MetadataEmit --> Includes
    MetadataEmit --> NVVMIncludes
    
    Root -.->|read by| CudaBuilder
    Includes -.->|read by| RustcNVVM
    NVVMIncludes -.->|read by| RustcNVVM
    DriverVer -.->|read by| UserBuildScript
```

**Diagram: Metadata Export and Consumption**

The exported metadata enables:

- **SDK Location**: Dependent build scripts can locate CUDA headers and libraries without reimplementing discovery logic.
- **Version Detection**: Crates can conditionally enable features based on CUDA version.
- **Include Paths**: Compiler backends can find CUDA headers for compilation.
- **NVVM Support**: The `rustc_codegen_nvvm` backend can locate libnvvm headers and `libdevice.10.bc` [crates/cust_raw/build/main.rs:97-108]().

Example metadata emission [crates/cust_raw/build/main.rs:44-63]():

```rust
println!("cargo::metadata=root={}", sdk.cuda_root().display());
println!("cargo::metadata=driver_version={}", sdk.driver_version());
println!("cargo::metadata=includes={metadata_cuda_include}");
println!("cargo::metadata=nvvm_includes={metadata_nvvm_include}");
```

**Sources:** [crates/cust_raw/build/main.rs:13-25](), [crates/cust_raw/build/main.rs:44-63]()

## Shared Core Components

While `cust_raw` handles FFI, `cust_core` provides shared definitions that must be consistent across the FFI boundary and between CPU and GPU code. The most significant entity is the `DeviceCopy` trait [crates/cust_core/src/lib.rs:71-71](), which marks types that can be safely copied to or from a CUDA device.

- **Safety**: Types implementing `DeviceCopy` must hold no references to CPU data [crates/cust_core/src/lib.rs:70-70]().
- **Implementations**: Provided for scalars, arrays, and common math libraries like `glam` or `vek` when features are enabled [crates/cust_core/src/lib.rs:81-209]().

**Sources:** [crates/cust_core/src/lib.rs:10-71](), [crates/cust_core/Cargo.toml:11-15]()

## Summary

The FFI layer in rust-cuda provides:

1. **Modular bindings** via feature flags for selective compilation [crates/cust_raw/Cargo.toml:29-39]().
2. **Automatic generation** using `bindgen` to track CUDA API evolution [crates/cust_raw/build/main.rs:122-161]().
3. **Metadata export** for dependent crates to access SDK information [crates/cust_raw/build/main.rs:44-63]().
4. **Zero-overhead abstraction** maintaining exact C ABI compatibility.
5. **Foundation** for safe, high-level Rust APIs in crates like `cust`.

**Sources:** [crates/cust_raw/build/main.rs:1-108](), [crates/cust_raw/Cargo.toml:1-40]()

---

# Page: cust_raw Architecture

# cust_raw Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust_core/Cargo.toml](crates/cust_core/Cargo.toml)
- [crates/cust_core/src/lib.rs](crates/cust_core/src/lib.rs)
- [crates/cust_raw/Cargo.toml](crates/cust_raw/Cargo.toml)
- [crates/cust_raw/build/callbacks.rs](crates/cust_raw/build/callbacks.rs)
- [crates/cust_raw/build/cublasLt_wrapper.h](crates/cust_raw/build/cublasLt_wrapper.h)
- [crates/cust_raw/build/cublasXt_wrapper.h](crates/cust_raw/build/cublasXt_wrapper.h)
- [crates/cust_raw/build/main.rs](crates/cust_raw/build/main.rs)
- [crates/cust_raw/src/cublaslt_sys.rs](crates/cust_raw/src/cublaslt_sys.rs)
- [crates/cust_raw/src/cublasxt_sys.rs](crates/cust_raw/src/cublasxt_sys.rs)

</details>



## Purpose and Scope

This document describes the architecture of `cust_raw`, the foundational FFI (Foreign Function Interface) layer that provides low-level Rust bindings to CUDA libraries. The `cust_raw` crate is the bottom layer of the host runtime stack, directly wrapping C APIs from NVIDIA's CUDA SDK through automatically generated bindings.

This page focuses on the feature flag system, the bindgen-based code generation architecture, and the organization of the FFI layer. For information about how CUDA SDK installations are discovered at build time, see [CUDA SDK Discovery](#7.2). For details about the build script that orchestrates binding generation, see [Build-Time Binding Generation](#7.3). For higher-level safe wrappers built on top of `cust_raw`, see [cust Library Overview](#6.1).

**Sources:** [crates/cust_raw/Cargo.toml:1-40](), [crates/cust_raw/build/main.rs:1-25]()

## Overview

`cust_raw` serves as the direct interface between Rust code and CUDA's C APIs. Rather than manually writing FFI declarations for thousands of CUDA functions, the crate uses `bindgen` at build time to automatically generate Rust bindings from CUDA's C header files. The crate is organized around a feature flag system that allows downstream crates to selectively enable only the CUDA libraries they need, reducing compilation time and binary size.

```mermaid
graph TB
    subgraph "Downstream Crates"
        cust["cust<br/>(Safe wrapper)"]
        cust_core["cust_core<br/>(no_std core)"]
        nvvm_crate["nvvm<br/>(libnvvm bindings)"]
        ptx_compiler["ptx_compiler<br/>(PTX compilation)"]
    end
    
    subgraph "cust_raw Features"
        driver_feat["driver feature<br/>(default)"]
        runtime_feat["runtime feature"]
        cublas_feat["cublas feature"]
        cublaslt_feat["cublaslt feature"]
        cublasxt_feat["cublasxt feature"]
        nvptx_feat["nvptx-compiler feature"]
        nvvm_feat["nvvm feature"]
    end
    
    subgraph "Generated FFI Modules"
        driver_sys["driver_sys.rs"]
        runtime_sys["runtime_sys.rs"]
        cublas_sys["cublas_sys.rs"]
        cublaslt_sys["cublaslt_sys.rs"]
        cublasxt_sys["cublasxt_sys.rs"]
        nvptx_sys["nvptx_compiler_sys.rs"]
        nvvm_sys["nvvm_sys.rs"]
    end
    
    cust -->|uses| driver_feat
    cust_core -->|uses| driver_feat
    nvvm_crate -->|uses| nvvm_feat
    ptx_compiler -->|uses| nvptx_feat
    
    driver_feat -.->|gates| driver_sys
    runtime_feat -.->|gates| runtime_sys
    cublas_feat -.->|gates| cublas_sys
    cublaslt_feat -.->|gates| cublaslt_sys
    cublasxt_feat -.->|gates| cublasxt_sys
    nvptx_feat -.->|gates| nvptx_sys
    nvvm_feat -.->|gates| nvvm_sys
```

**Diagram: cust_raw Feature Flag System and Downstream Dependencies**

**Sources:** [crates/cust_raw/Cargo.toml:29-39](), [crates/cust_raw/build/main.rs:70-74](), [crates/cust_raw/src/cublaslt_sys.rs:5-5](), [crates/cust_raw/src/cublasxt_sys.rs:5-5]()

## Feature Flag System

The `cust_raw` crate uses Cargo features to provide modular access to different CUDA libraries. Each feature corresponds to a separate CUDA API or library, and enabling a feature causes the build script to generate bindings for that specific API.

### Available Features

| Feature Flag | Purpose | Default | Generated Bindings |
|--------------|---------|---------|-------------------|
| `driver` | CUDA Driver API | Yes | Functions prefixed with `cu*` for low-level device management |
| `runtime` | CUDA Runtime API | No | Functions prefixed with `cuda*` for higher-level runtime operations |
| `cublas` | cuBLAS linear algebra | No | Dense linear algebra operations |
| `cublaslt` | cuBLAS LT (low-level tensors) | No | Low-level tensor operations |
| `cublasxt` | cuBLAS XT (multi-GPU) | No | Multi-GPU linear algebra |
| `cudnn` | cuDNN deep learning | No | Convolutions, activations, normalization |
| `nvptx-compiler` | NVPTX compiler API | No | PTX compilation and linking |
| `nvvm` | libnvvm compiler | No | LLVM IR to PTX compilation |

The default configuration only includes the `driver` feature, as this is the most commonly used API and forms the foundation for the `cust` safe wrapper library.

**Sources:** [crates/cust_raw/Cargo.toml:29-39](), [crates/cust_raw/build/main.rs:116-118]()

### Feature Flag Design Rationale

The modular feature system provides several benefits:

1. **Reduced Build Times**: Only generating bindings for required APIs minimizes build script execution time.
2. **Smaller Binary Size**: Unused APIs are not linked into the final binary.
3. **Selective Dependencies**: Downstream crates can depend on specific features without pulling in unneeded functionality.
4. **Documentation Control**: The `docs.rs` metadata specifies all features to generate comprehensive API documentation.

**Sources:** [crates/cust_raw/Cargo.toml:17-27](), [crates/cust_raw/build/main.rs:76-87]()

## FFI Layer Structure

The FFI layer consists of automatically generated Rust bindings that mirror the C APIs provided by CUDA headers. The `bindgen` tool parses C header files and generates corresponding Rust `extern "C"` function declarations, type definitions, and constants.

### Code Generation Process

```mermaid
sequenceDiagram
    participant cargo as "Cargo Build"
    participant main as "build/main.rs"
    participant sdk as "cuda_sdk::CudaSdk"
    participant bindgen as "bindgen::Builder"
    participant cb as "callbacks::BindgenCallbacks"
    participant output as "OUT_DIR/*.rs"
    
    cargo->>main: Execute build script
    main->>sdk: CudaSdk::new()
    sdk-->>main: SDK paths & versions
    
    main->>main: create_cuda_driver_bindings()
    main->>cb: with_function_renames("cu", ...)
    main->>bindgen: Generate bindings
    bindgen->>cb: item_name() / will_parse_macro()
    cb->>cb: expand() macros via cc
    bindgen-->>output: Write driver_sys.rs
    
    main->>main: create_nvvm_bindings()
    main->>cb: simple()
    main->>bindgen: Generate bindings
    bindgen-->>output: Write nvvm_sys.rs
    
    main->>cargo: cargo:rustc-link-lib=cuda
```

**Diagram: Build-Time Binding Generation Sequence**

**Sources:** [crates/cust_raw/build/main.rs:34-75](), [crates/cust_raw/build/main.rs:111-131](), [crates/cust_raw/build/callbacks.rs:22-35]()

### Function Renaming and Macro Expansion

One complex aspect of CUDA bindings is that NVIDIA often uses C macros to handle API versioning (e.g., `cuMemAlloc` might be a macro expanding to `cuMemAlloc_v2`). To handle this, `cust_raw` implements a custom `bindgen::callbacks::ParseCallbacks` logic.

The `FunctionRenames` struct in `build/callbacks.rs` performs the following:
1. **Macro Recording**: During the initial parse, it records all macros starting with a specific prefix (like `cu`). [crates/cust_raw/build/callbacks.rs:199-204]()
2. **C Expansion**: It generates a temporary `.c` file containing these macros and uses the `cc` crate to expand them. [crates/cust_raw/build/callbacks.rs:141-172]()
3. **Mapping**: It creates a `bimap::BiHashMap` to map the original macro name to the expanded C function name. [crates/cust_raw/build/callbacks.rs:175-191]()
4. **Renaming**: It tells `bindgen` to use the original name in Rust but link against the expanded name in the library. [crates/cust_raw/build/callbacks.rs:207-210]()

**Sources:** [crates/cust_raw/build/callbacks.rs:105-135](), [crates/cust_raw/build/callbacks.rs:141-194]()

## Integration with Build Tools

The `cust_raw` build script emits Cargo metadata that dependent crates can use to locate CUDA resources.

### Emitted Metadata

| Metadata Key | Environment Variable | Description |
|--------------|----------------------|-------------|
| `root` | `DEP_CUDA_ROOT` | The root directory of the CUDA SDK |
| `driver_version` | `DEP_CUDA_DRIVER_VERSION` | Full driver version (e.g., 12080) |
| `includes` | `DEP_CUDA_INCLUDES` | Platform-specific path string for headers |
| `nvvm_includes`| `DEP_CUDA_NVVM_INCLUDES` | Path string for NVVM-specific headers |

**Sources:** [crates/cust_raw/build/main.rs:13-25](), [crates/cust_raw/build/main.rs:45-63]()

### Linking Logic

The build script determines which libraries to link based on the enabled features:
- If `driver`, `runtime`, or `cublas` features are enabled, it links `cuda`. [crates/cust_raw/build/main.rs:76-87]()
- If `runtime` is enabled, it links `cudart`. [crates/cust_raw/build/main.rs:88-90]()
- If `nvvm` is enabled, it links `nvvm` and copies `libdevice.bc` to the output directory for use by the compiler backend. [crates/cust_raw/build/main.rs:97-108]()

**Sources:** [crates/cust_raw/build/main.rs:88-101]()

## Package Metadata

The `cust_raw` crate includes a `links` key in its Cargo manifest:

```toml
links = "cuda"
```

This ensures that only one version of `cust_raw` can exist in a dependency graph, preventing conflicting linker directives for the CUDA shared libraries.

**Sources:** [crates/cust_raw/Cargo.toml:9-9]()

## Relationship to cust_core

While `cust_raw` provides the raw FFI, `cust_core` defines the `DeviceCopy` trait, which is essential for type safety when passing data through the FFI layer. `DeviceCopy` is a marker trait indicating a type can be safely copied to/from a GPU.

```mermaid
classDiagram
    class DeviceCopy {
        <<unsafe trait>>
    }
    class cust_raw {
        <<crate>>
        +cuMemcpyHtoD()
        +cuLaunchKernel()
    }
    class cust_core {
        <<crate>>
        +DeviceCopy
    }
    cust_core ..> DeviceCopy : defines
    cust_raw <.. cust_core : foundation
```

**Sources:** [crates/cust_core/src/lib.rs:71-71](), [crates/cust_core/src/lib.rs:1-3]()

## Key Design Principles

1. **Zero-Cost Abstraction**: The FFI layer directly exposes C function signatures with no runtime overhead.
2. **Feature Modularity**: Downstream crates only pay for the bindings they use.
3. **Automated Maintenance**: Using `bindgen` allows the project to support new CUDA versions by simply updating the SDK and re-running the build.
4. **Transparent Metadata**: By emitting `cargo::metadata`, `cust_raw` acts as a central discovery hub for the entire Rust-CUDA ecosystem.

**Sources:** [crates/cust_raw/build/main.rs:1-11](), [crates/cust_raw/Cargo.toml:29-39]()

---

# Page: CUDA SDK Discovery

# CUDA SDK Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_linux.yml](.github/workflows/ci_linux.yml)
- [.github/workflows/ci_windows.yml](.github/workflows/ci_windows.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/cudnn-sys/build/cudnn_sdk.rs](crates/cudnn-sys/build/cudnn_sdk.rs)
- [crates/cust_raw/build/cuda_sdk.rs](crates/cust_raw/build/cuda_sdk.rs)

</details>



## Purpose and Scope

This document describes how the Rust-CUDA project locates NVIDIA CUDA SDK installations on the build system. The CUDA SDK discovery mechanism is primarily implemented in the `cust_raw` and `cudnn-sys` crates. It is responsible for finding CUDA libraries, headers, and tools needed to compile and link CUDA applications. This discovery process runs at build time and emits metadata that dependent crates can use in their own build scripts.

The system is designed to work across Linux and Windows, supporting both standard installation paths and environment-based overrides.

---

## Discovery Process Overview

The CUDA SDK discovery process follows a hierarchical search strategy implemented in the `cust_raw` and `cudnn-sys` build logic.

### Discovery Algorithm

```mermaid
flowchart TD
    Start["Build Process Starts"]
    CheckEnv["Check Environment Variables<br/>in Priority Order"]
    CUDA_PATH{"CUDA_PATH<br/>set?"}
    CUDA_ROOT{"CUDA_ROOT<br/>set?"}
    CUDA_TOOLKIT{"CUDA_TOOLKIT_ROOT_DIR<br/>set?"}
    ValidateEnv["Validate Path is Valid<br/>CUDA Installation"]
    SearchDefault["Search Default Platform<br/>Installation Locations"]
    
    subgraph "Linux Search"
        LinuxPaths["/usr/local/cuda<br/>/usr/lib/cuda<br/>/opt/cuda"]
    end
    
    subgraph "Windows Search"
        WinPaths["C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v*<br/>C:/CUDA/v*"]
    end
    
    ValidateDefault["Validate Found Path"]
    CreateSDK["Create CudaSdk Instance"]
    QueryPaths["Query Include/Library Paths"]
    QueryVersions["Query Driver/Runtime Versions"]
    EmitMetadata["Emit Cargo Metadata<br/>DEP_CUDA_*"]
    
    Start --> CheckEnv
    CheckEnv --> CUDA_PATH
    CUDA_PATH -->|Yes| ValidateEnv
    CUDA_PATH -->|No| CUDA_ROOT
    CUDA_ROOT -->|Yes| ValidateEnv
    CUDA_ROOT -->|No| CUDA_TOOLKIT
    CUDA_TOOLKIT -->|Yes| ValidateEnv
    CUDA_TOOLKIT -->|No| SearchDefault
    
    ValidateEnv -->|Valid| CreateSDK
    ValidateEnv -->|Invalid| SearchDefault
    
    SearchDefault -->|Windows| WinPaths
    SearchDefault -->|Linux| LinuxPaths
    WinPaths --> ValidateDefault
    LinuxPaths --> ValidateDefault
    
    ValidateDefault -->|Found| CreateSDK
    ValidateDefault -->|Not Found| Error["Panic: Cannot Find CUDA SDK"]
    
    CreateSDK --> QueryPaths
    QueryPaths --> QueryVersions
    QueryVersions --> EmitMetadata
```

**Sources:** [crates/cust_raw/build/cuda_sdk.rs:129-161](), [crates/cudnn-sys/build/cudnn_sdk.rs:93-142]()

### Environment Variable Priority

The discovery process checks environment variables in the following order:

| Priority | Environment Variable | Purpose |
|----------|---------------------|---------|
| 1 | `CUDA_PATH` | Primary SDK location variable used by NVIDIA installers |
| 2 | `CUDA_ROOT` | Alternative SDK location variable |
| 3 | `CUDA_TOOLKIT_ROOT_DIR` | CMake-style SDK location variable |
| 4 | `CUDNN_INCLUDE_DIR` | Override for cuDNN headers (specific to `cudnn-sys`) |

**Sources:** [crates/cust_raw/build/cuda_sdk.rs:8-9](), [crates/cudnn-sys/build/cudnn_sdk.rs:94-94]()

---

## CudaSdk Entity Space

The `CudaSdk` struct (and its sibling `CudnnSdk`) are the central entities representing a discovered installation.

### Code Entity Mapping

```mermaid
classDiagram
    class CudaSdk {
        +PathBuf cuda_root
        +Vec~PathBuf~ cuda_include_paths
        +Vec~PathBuf~ cuda_library_paths
        +u32 driver_version
        +u32 runtime_version
        +PathBuf libdevice_bitcode_path
        +new() Result~Self~
        +cuda_root() Path
        +driver_version_major() u32
    }
    class CudnnSdk {
        +PathBuf cudnn_include_path
        +u32[3] cudnn_version
        +new() Result~Self~
        +cudnn_version() u32
    }
    class DiscoveryLogic {
        +find_cuda_root() Option~PathBuf~
        +find_cuda_library_dirs(Path) Vec~PathBuf~
        +find_cudnn_include_dir() Result~PathBuf~
    }
    CudaSdk ..> DiscoveryLogic : uses
    CudnnSdk ..> DiscoveryLogic : uses
```

**Sources:** [crates/cust_raw/build/cuda_sdk.rs:13-25](), [crates/cudnn-sys/build/cudnn_sdk.rs:9-13]()

### Version Parsing
The SDKs determine versions by reading and parsing C header files directly from the discovered include directories:
- **CUDA Driver**: Parsed from `cuda.h` [crates/cust_raw/build/cuda_sdk.rs:36-38]().
- **CUDA Runtime**: Parsed from `cuda_runtime_api.h` [crates/cust_raw/build/cuda_sdk.rs:39-41]().
- **cuDNN**: Parsed from `cudnn_version.h` by looking for `#define CUDNN_MAJOR` etc. [crates/cudnn-sys/build/cudnn_sdk.rs:22-24](), [crates/cudnn-sys/build/cudnn_sdk.rs:144-161]().

---

## Platform-Specific Implementation

### Windows Discovery
On Windows, the discovery logic handles versioned subdirectories (e.g., `v11.8`, `v12.0`) commonly found in `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA`.

- **Function**: `is_vxy_dir_name` validates directory names starting with 'v' followed by digits and dots [crates/cudnn-sys/build/cudnn_sdk.rs:62-67]().
- **Function**: `collect_windows_cudnn_include_paths` iterates through base directories to find all valid versioned installs [crates/cudnn-sys/build/cudnn_sdk.rs:70-91]().

### Linux Discovery
On Linux, the search focuses on standard filesystem hierarchy locations and architecture-specific stubs.

- **Paths**: Includes `/usr/local/cuda`, `/usr/lib/cuda`, and `/opt/cuda` [crates/cust_raw/build/cuda_sdk.rs:155-155]().
- **Architecture Stubs**: The search logic specifically looks for `stubs` and `targets/x86_64-linux/lib` to ensure linking works in environments without a full GPU driver (like CI containers) [crates/cust_raw/build/cuda_sdk.rs:179-187]().

---

## Metadata and Linking

The `cust_raw` build script emits Cargo metadata that dependent crates can access through `DEP_*` environment variables.

### Linking Logic Flow

```mermaid
graph LR
    subgraph "Search Path Selection"
        Triple["Target Triple Detection"]
        EnvPaths["CUDA_LIBRARY_PATH Env"]
        DefaultPaths["SDK Lib Dirs"]
    end

    subgraph "Link Directives"
        SearchDir["cargo:rustc-link-search=native={path}"]
        LinkLib["cargo:rustc-link-lib=dylib={lib}"]
    end

    Triple --> DefaultPaths
    EnvPaths --> SearchDir
    DefaultPaths --> SearchDir
    SearchDir --> LinkLib
```

**Sources:** [crates/cust_raw/build/cuda_sdk.rs:163-193]()

### Library Paths by Target
The discovery system maps target triples to specific library subdirectories:
- **x86_64-pc-windows-msvc**: `lib/x64` [crates/cust_raw/build/cuda_sdk.rs:170-172]().
- **Linux (General)**: `lib`, `lib64`, and architecture-specific target paths [crates/cust_raw/build/cuda_sdk.rs:179-187]().

### libdevice Discovery
A critical part of SDK discovery is locating `libdevice.10.bc`. This bitcode file is required for the NVVM compiler backend to provide math intrinsics. The discovery logic expects this at `nvvm/libdevice/libdevice.10.bc` relative to the CUDA root [crates/cust_raw/build/cuda_sdk.rs:48-51]().

---

## Summary Table: SDK Components

| Component | Search Logic | Primary Code Entity |
|-----------|--------------|---------------------|
| **CUDA Root** | Env vars then platform defaults | `CudaSdk::cuda_root` [crates/cust_raw/build/cuda_sdk.rs:16]() |
| **Includes** | `include` subdir of root | `CudaSdk::cuda_include_paths` [crates/cust_raw/build/cuda_sdk.rs:17]() |
| **Libraries** | Target-specific subdirs + `stubs` | `CudaSdk::cuda_library_paths` [crates/cust_raw/build/cuda_sdk.rs:18]() |
| **NVVM** | `nvvm` subdir of root | `CudaSdk::nvvm_library_paths` [crates/cust_raw/build/cuda_sdk.rs:23]() |
| **cuDNN** | Default paths + `vX.Y` scanning | `CudnnSdk::cudnn_include_path` [crates/cudnn-sys/build/cudnn_sdk.rs:11]() |

**Sources:** [crates/cust_raw/build/cuda_sdk.rs:12-25](), [crates/cudnn-sys/build/cudnn_sdk.rs:93-142]()

---

# Page: Build-Time Binding Generation

# Build-Time Binding Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cust_core/Cargo.toml](crates/cust_core/Cargo.toml)
- [crates/cust_core/src/lib.rs](crates/cust_core/src/lib.rs)
- [crates/cust_raw/Cargo.toml](crates/cust_raw/Cargo.toml)
- [crates/cust_raw/build/callbacks.rs](crates/cust_raw/build/callbacks.rs)
- [crates/cust_raw/build/main.rs](crates/cust_raw/build/main.rs)

</details>



## Purpose and Scope

This document describes how the `cust_raw` crate generates Rust FFI bindings to CUDA C libraries at build time. The build script [crates/cust_raw/build/main.rs:34-109]() uses the `bindgen` tool to automatically parse CUDA C headers and generate safe Rust interface code for multiple CUDA APIs including the Driver API, Runtime API, cuBLAS, NVPTX Compiler, and NVVM.

For information about how the CUDA SDK is located on the filesystem, see [7.2 CUDA SDK Discovery](). For information about the higher-level safe wrappers built on these bindings, see [6.1 cust Library Overview]().

---

## Build Script Overview

The `cust_raw` build script executes during the compilation of the `cust_raw` crate and performs three primary functions:

1. **CUDA SDK Discovery** - Locates the CUDA Toolkit installation on the host system using the `cuda_sdk::CudaSdk` helper [crates/cust_raw/build/main.rs:43-43]().
2. **Binding Generation** - Parses C headers and generates Rust FFI code using `bindgen`.
3. **Metadata Emission** - Publishes information about the CUDA installation for downstream crates.

The entry point is the `main()` function at [crates/cust_raw/build/main.rs:34-109]().

**Build Script Execution Flow**

```mermaid
graph TD
    Start["main()"] --> CreateSDK["cuda_sdk::CudaSdk::new()"]
    CreateSDK --> EmitMeta["Emit Cargo metadata"]
    EmitMeta --> Driver["create_cuda_driver_bindings()"]
    Driver --> Runtime["create_cuda_runtime_bindings()"]
    Runtime --> Cublas["create_cublas_bindings()"]
    Cublas --> NPTX["create_nvptx_compiler_bindings()"]
    NPTX --> NVVM["create_nvvm_bindings()"]
    NVVM --> LinkSearch["Configure rustc-link-search"]
    LinkSearch --> LinkLibs["Configure rustc-link-lib"]
    LinkLibs --> Libdevice["Copy libdevice.bc (if nvvm feature)"]
    Libdevice --> End["Build complete"]
```

Sources: [crates/cust_raw/build/main.rs:34-109]()

---

## Cargo Metadata Emission

The build script emits metadata that downstream crates can access via `DEP_CUDA_*` environment variables in their own build scripts. This allows crates that depend on `cust_raw` (like `cust`) to discover the CUDA installation without duplicating discovery logic.

| Metadata Variable | Description | Source |
|-------------------|-------------|--------|
| `DEP_CUDA_ROOT` | Root directory of CUDA Toolkit | [crates/cust_raw/build/main.rs:45-45]() |
| `DEP_CUDA_DRIVER_VERSION` | Driver API version (e.g., 12080) | [crates/cust_raw/build/main.rs:46-46]() |
| `DEP_CUDA_DRIVER_VERSION_MAJOR` | Driver API major version | [crates/cust_raw/build/main.rs:48-50]() |
| `DEP_CUDA_DRIVER_VERSION_MINOR` | Driver API minor version | [crates/cust_raw/build/main.rs:51-54]() |
| `DEP_CUDA_RUNTIME_VERSION` | Runtime API version | [crates/cust_raw/build/main.rs:55-55]() |
| `DEP_CUDA_INCLUDES` | CUDA include directories | [crates/cust_raw/build/main.rs:56-58]() |
| `DEP_CUDA_NVVM_INCLUDES` | NVVM include directories | [crates/cust_raw/build/main.rs:59-63]() |

Sources: [crates/cust_raw/build/main.rs:14-25](), [crates/cust_raw/build/main.rs:44-63]()

---

## Bindgen Configuration

Each CUDA API requires separate binding generation with specific configuration. The build script uses the `bindgen::Builder` API to configure header parsing and code generation.

**Common Bindgen Configuration Pattern**

```mermaid
graph LR
    Builder["bindgen::Builder::default()"] --> Header["header(wrapper.h)"]
    Header --> Callbacks["parse_callbacks(BindgenCallbacks)"]
    Callbacks --> ClangArgs["clang_args(-I{include_paths})"]
    ClangArgs --> Allowlist["allowlist_type / allowlist_function"]
    Allowlist --> Derives["derive_default / derive_eq / derive_hash"]
    Derives --> EnumStyle["default_enum_style(Rust)"]
    EnumStyle --> SizeT["size_t_is_usize(true)"]
    SizeT --> MustUse["must_use_type(CUresult)"]
    MustUse --> Generate["generate()"]
```

Sources: [crates/cust_raw/build/main.rs:122-160]()

### Key Configuration Options

*   **Allowlists**: Regular expressions filter symbols to prevent namespace pollution. For example, the Driver API allowlists `^CU.*`, `^cu.*`, and `^cuda.*` [crates/cust_raw/build/main.rs:137-143]().
*   **Derive Macros**: Generated types derive `Default`, `Eq`, `Hash`, and `Ord` [crates/cust_raw/build/main.rs:153-156]().
*   **Exceptions**: Certain structs like `CUDA_HOST_NODE_PARAMS` are explicitly excluded from `PartialEq`, `Hash`, and `Copy` derivation to avoid compilation errors on complex C unions [crates/cust_raw/build/main.rs:144-149]().
*   **Must-Use Types**: The `CUresult` type is marked as `must_use` to ensure error codes from the Driver API are not ignored [crates/cust_raw/build/main.rs:159-159]().

Sources: [crates/cust_raw/build/main.rs:137-160]()

---

## Function Renaming and Callbacks

The CUDA APIs often use macros or naming conventions that don't map directly to clean Rust symbols. `cust_raw` uses a custom `BindgenCallbacks` implementation to handle these cases.

### Callback Architecture

The `BindgenCallbacks` enum [crates/cust_raw/build/callbacks.rs:10-20]() handles two modes:
1.  **Simple**: Standard `bindgen::CargoCallbacks` for NVVM and NVPTX [crates/cust_raw/build/callbacks.rs:30-34]().
2.  **WithFunctionRenames**: Uses a `FunctionRenames` struct to handle complex macro expansions found in CUDA headers [crates/cust_raw/build/callbacks.rs:23-28]().

**Function Renaming Flow**

```mermaid
graph TD
    BCB["BindgenCallbacks::WithFunctionRenames"] --> FR["FunctionRenames"]
    FR --> WillParse["will_parse_macro(name)"]
    WillParse --> Record["record_macro(name)"]
    FR --> Override["generated_name_override(item_info)"]
    Override --> Expand["expand()"]
    Expand --> TempFile["Create expand_macros.c"]
    TempFile --> CC["cc::Build::try_expand()"]
    CC --> BiMap["Populate BiHashMap with renames"]
    BiMap --> Return["Return renamed symbol"]
```

The `FunctionRenames` logic [crates/cust_raw/build/callbacks.rs:105-112]() works by creating a temporary C file that includes the CUDA headers and uses `STRINGIFY` macros to capture the result of macro-based function renaming (common in CUDA for versioning, e.g., `cuMemAlloc` vs `cuMemAlloc_v2`).

Sources: [crates/cust_raw/build/callbacks.rs:10-196]()

---

## API Binding Generation Matrix

Binding generation is gated by Cargo features [crates/cust_raw/Cargo.toml:29-38]().

| API | Feature Flag | Build Script Function | Output File |
|-----|--------------|-----------------------|-------------|
| CUDA Driver | `driver` | `create_cuda_driver_bindings` | `driver_sys.rs` |
| CUDA Runtime | `runtime` | `create_cuda_runtime_bindings` | `runtime_sys.rs` |
| cuBLAS | `cublas` | `create_cublas_bindings` | `cublas_sys.rs` |
| NVPTX Compiler| `nvptx-compiler`| `create_nvptx_compiler_bindings` | `nvptx_compiler_sys.rs` |
| NVVM | `nvvm` | `create_nvvm_bindings` | `nvvm_sys.rs` |

When the `nvvm` feature is enabled, the build script also locates `libdevice.10.bc` and copies it to the `OUT_DIR` as `libdevice.bc` [crates/cust_raw/build/main.rs:105-107]().

Sources: [crates/cust_raw/build/main.rs:70-74](), [crates/cust_raw/build/main.rs:105-107](), [crates/cust_raw/Cargo.toml:29-38]()

---

## Library Linking Configuration

After generation, the script instructs Cargo to link the native libraries.

*   **Search Paths**: Library paths provided by the SDK are added via `cargo::rustc-link-search=native` [crates/cust_raw/build/main.rs:83-85]().
*   **Driver/Runtime/cuBLAS**: If any of these features are enabled, it links `dylib=cuda` [crates/cust_raw/build/main.rs:86-87]().
*   **Specific Libs**:
    *   `runtime` -> `dylib=cudart` [crates/cust_raw/build/main.rs:89-90]()
    *   `cublas` -> `dylib=cublas` [crates/cust_raw/build/main.rs:92-93]()
    *   `nvvm` -> `dylib=nvvm` [crates/cust_raw/build/main.rs:101-101]()

Sources: [crates/cust_raw/build/main.rs:76-108]()

---

## Rerun Conditions

To ensure bindings are updated when the environment or headers change, the script emits `rerun-if` instructions:
*   `cargo::rerun-if-changed=build`: Watches the build directory [crates/cust_raw/build/main.rs:65-65]().
*   `cargo::rerun-if-env-changed`: Watches `CUDA_PATH`, `CUDA_ROOT`, etc., via `sdk.related_cuda_envs()` [crates/cust_raw/build/main.rs:66-68]().
*   `cargo::rerun-if-changed={header}`: Watches the specific wrapper header (e.g., `driver_wrapper.h`) used for each API [crates/cust_raw/build/main.rs:121-121]().

Sources: [crates/cust_raw/build/main.rs:64-68](), [crates/cust_raw/build/main.rs:121-121]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_linux.yml](.github/workflows/ci_linux.yml)
- [.github/workflows/ci_windows.yml](.github/workflows/ci_windows.yml)
- [.github/workflows/container_images.yml](.github/workflows/container_images.yml)
- [.github/workflows/deploy_guide.yml](.github/workflows/deploy_guide.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [container/rockylinux9-cuda12/Dockerfile](container/rockylinux9-cuda12/Dockerfile)
- [container/rockylinux9-cuda13/Dockerfile](container/rockylinux9-cuda13/Dockerfile)
- [container/ubuntu24-cuda12-llvmdebug/Dockerfile](container/ubuntu24-cuda12-llvmdebug/Dockerfile)
- [container/ubuntu24-cuda12/Dockerfile](container/ubuntu24-cuda12/Dockerfile)
- [container/ubuntu24-cuda13/Dockerfile](container/ubuntu24-cuda13/Dockerfile)
- [crates/cudnn-sys/build/cudnn_sdk.rs](crates/cudnn-sys/build/cudnn_sdk.rs)
- [crates/nvvm/src/lib.rs](crates/nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/init.rs](crates/rustc_codegen_nvvm/src/init.rs)
- [guide/src/guide/compute_capabilities.md](guide/src/guide/compute_capabilities.md)
- [tests/compiletests/Cargo.toml](tests/compiletests/Cargo.toml)
- [tests/compiletests/README.md](tests/compiletests/README.md)
- [tests/compiletests/src/main.rs](tests/compiletests/src/main.rs)
- [tests/compiletests/ui/lang/compile_fail.stderr](tests/compiletests/ui/lang/compile_fail.stderr)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



This document describes the continuous integration, deployment, and testing infrastructure for the Rust-CUDA project. It covers the GitHub Actions workflows that build and test the codebase across multiple platforms, the Docker container images that provide consistent build environments, and the compile-test framework that validates compiler output. For information about the compiler backend itself, see [NVVM Compiler Backend](#3). For details on building projects with `CudaBuilder`, see [Build System](#4).

## Overview

The CI/CD infrastructure serves three primary functions:

1.  **Code Quality Validation** - Running `rustfmt`, `clippy`, and documentation checks on every pull request and push to main.
2.  **Cross-Platform Testing** - Building and testing across multiple OS distributions (Ubuntu 24.04, Rocky Linux 9) and architectures (x86_64, ARM64) with different CUDA versions (12.8.1, 13.0.2).
3.  **Compiler Output Validation** - Using the `compiletests` framework to verify that `rustc_codegen_nvvm` generates correct PTX code for various compute capabilities.

The infrastructure uses GitHub Actions for orchestration and custom Docker containers that include CUDA, LLVM 7.1.0 (with NVPTX target), and the Rust toolchain.

## CI Workflow Structure

The main CI workflow for Linux is defined in `.github/workflows/ci_linux.yml` and utilizes Docker containers to provide a reproducible environment.

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>(paths-ignore: **.md)"]
        Push["Push to main<br/>(paths-ignore: **.md)"]
    end
    
    subgraph "Build Job (Matrix)"
        Variance["Strategy Matrix:<br/>Ubuntu 24 / Rocky 9<br/>CUDA 12 / CUDA 13<br/>x86_64 / ARM64"]
        StartCont["Start Docker Container<br/>(ghcr.io/rust-gpu/...)"]
        Verify["Verify CUDA + Rust<br/>nvcc --version"]
        Rustfmt["cargo fmt --check"]
        BuildRaw["cargo build -p cust_raw<br/>--all-features"]
        BuildWS["cargo build --workspace"]
        Clippy["cargo clippy"]
        Test["cargo test --workspace<br/>(exclude GPU-dependent)"]
        Doc["cargo doc --workspace<br/>(exclude llvm19 crates)"]
        
        Variance --> StartCont
        StartCont --> Verify
        Verify --> Rustfmt
        Rustfmt --> BuildRaw
        BuildRaw --> BuildWS
        BuildWS --> Clippy
        Clippy --> Test
        Test --> Doc
    end
    
    subgraph "Compiletest Job"
        Image["Image: Ubuntu 24 / CUDA 12"]
        FmtUI["rustfmt --check<br/>tests/compiletests/ui/**/*.rs"]
        RunCT["cargo run -p compiletests<br/>--target-arch compute_61,75,90"]
        
        Image --> FmtUI
        FmtUI --> RunCT
    end
    
    PR --> Variance
    Push --> Variance
    PR --> Image
    Push --> Image
```

**Build Job Matrix Strategy**
The build job runs across several platform configurations to ensure compatibility:
*   **Ubuntu 24.04** with CUDA 12.8.1 and 13.0.2 (x86_64 and ARM64).
*   **RockyLinux 9** with CUDA 12.8.1 and 13.0.2 (x86_64).

**Sources:** [.github/workflows/ci_linux.yml:17-42](), [.github/workflows/ci_linux.yml:174-191]()

### Build and Test Job Details

The build job performs the following checks:
1.  **Environment Verification**: Confirms `nvcc` and `rustup` are correctly configured within the container [.github/workflows/ci_linux.yml:112-117]().
2.  **Code Formatting**: Runs `cargo fmt` across the entire workspace [.github/workflows/ci_linux.yml:119-123]().
3.  **Binding Generation**: Specifically builds `cust_raw` with all features to ensure FFI bindings compile [.github/workflows/ci_linux.yml:125-129]().
4.  **Workspace Test**: Runs `cargo test` while excluding crates that require a physical NVIDIA GPU (`blastoff`, `cudnn`, `cust`) [.github/workflows/ci_linux.yml:145-153]().
5.  **Documentation**: Checks that documentation builds without warnings, handling crates with optional LLVM 19 features separately [.github/workflows/ci_linux.yml:160-168]().

For details, see [CI Workflows](#8.1).

## Windows CI Workflow

The Windows CI workflow in `.github/workflows/ci_windows.yml` runs on native runners and manages CUDA installation dynamically.

| Difference | Linux CI | Windows CI |
| :--- | :--- | :--- |
| **Environment** | Docker Containers | Native `windows-latest` |
| **CUDA Install** | Pre-installed in Image | `Jimver/cuda-toolkit` action |
| **LLVM** | Pre-installed (LLVM 7) | Static Link (`LLVM_LINK_STATIC: 1`) |
| **Exclusions** | `blastoff`, `cudnn`, `cust` | `cudnn`, `cudnn-sys`, `cust` |

**Sources:** [.github/workflows/ci_windows.yml:18-61](), [.github/workflows/ci_windows.yml:118-124]()

## Container Images

The project maintains custom Docker images to ensure a consistent environment containing CUDA, LLVM 7.1.0, and the required Rust toolchain.

```mermaid
graph TB
    subgraph "Container Layers"
        Base["NVIDIA CUDA Devel Base<br/>(Ubuntu 24.04 / Rocky 9)"]
        LLVMBuild["LLVM 7.1.0 Source Build<br/>(Target: X86/AArch64;NVPTX)"]
        RustInstall["Rustup + Toolchain<br/>(rust-toolchain.toml)"]
        EnvConfig["ENV LLVM_LINK_STATIC=1<br/>LD_LIBRARY_PATH=.../nvvm/lib64"]
        
        Base --> LLVMBuild
        LLVMBuild --> RustInstall
        RustInstall --> EnvConfig
    end
```

**Sources:** [container/ubuntu24-cuda12/Dockerfile:1-90](), [container/rockylinux9-cuda12/Dockerfile:1-93]()

For details, see [Container Images](#8.2).

## Compile Tests Framework

The `compiletests` framework validates the PTX generated by `rustc_codegen_nvvm`. It uses UI tests to compare compiler output against expected `.stderr` files and validates the generated PTX against specific CUDA compute capabilities.

### Test Execution Flow
1.  **Backend Discovery**: Locates the `rustc_codegen_nvvm` library in `target/debug` or `target/release` [.tests/compiletests/src/main.rs:65-66]().
2.  **Dependency Building**: Builds `cuda-std` and other core dependencies for the `nvptx64-nvidia-cuda` target [.tests/compiletests/src/main.rs:204-205]().
3.  **Architecture Matrix**: Runs the test suite for multiple architectures (e.g., `compute_61`, `compute_75`, `compute_90`) [.tests/compiletests/src/main.rs:190]().

**Sources:** [tests/compiletests/src/main.rs:15-19](), [tests/compiletests/src/main.rs:160-165]()

For details, see [Compile Tests](#8.3).

## Running Tests Locally

Developers can run the same test suite locally by setting up the environment variables and using the `compiletests` crate.

| Step | Command / Action |
| :--- | :--- |
| **Build Backend** | `cargo build -p rustc_codegen_nvvm` |
| **Run UI Tests** | `cargo run -p compiletests --release -- --target-arch compute_75` |
| **Bless Tests** | Add `--bless` to update expected output files |

For details, see [Running Tests Locally](#8.4).

## Documentation Deployment

The user guide is automatically deployed to GitHub Pages via `.github/workflows/deploy_guide.yml`. It uses `mdbook` to compile the contents of the `guide/` directory whenever changes are pushed to the `main` branch [.github/workflows/deploy_guide.yml:4-6]().

**Sources:** [.github/workflows/deploy_guide.yml:28-37]()

---

# Page: CI Workflows

# CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_linux.yml](.github/workflows/ci_linux.yml)
- [.github/workflows/ci_windows.yml](.github/workflows/ci_windows.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/cudnn-sys/build/cudnn_sdk.rs](crates/cudnn-sys/build/cudnn_sdk.rs)

</details>



This document describes the continuous integration (CI) workflows that validate code quality, build the project across multiple platforms, and test compiler correctness. These workflows are defined in GitHub Actions YAML files and execute on pull requests and pushes to the main branch. For information about the Docker container images used by these workflows, see [Container Images](#8.2). For details about the compile test framework's internal implementation, see [Compile Tests](#8.3).

## Overview

The Rust-CUDA project uses GitHub Actions for continuous integration with two primary workflow files:

- [.github/workflows/ci_linux.yml]() - Main Linux CI workflow with build and compiletest jobs.
- [.github/workflows/ci_windows.yml]() - Windows CI workflow with build validation.

The Linux CI workflow is the most comprehensive, providing full validation across multiple Linux distributions (Ubuntu, RockyLinux), CUDA versions (12.8.1, 13.0.2), and CPU architectures (x86_64, ARM64). The Windows workflow provides build validation for both CUDA 12 and 13 environments.

**Sources:** [.github/workflows/ci_linux.yml:1-191](), [.github/workflows/ci_windows.yml:1-146]()

## Workflow Triggers

Both Linux and Windows CI workflows are triggered by:

1. **Pull Requests** - Runs on PRs to any branch, but ignores changes to Markdown files (`**.md`) [.github/workflows/ci_linux.yml:4-6](), [.github/workflows/ci_windows.yml:4-6]().
2. **Push to Main** - Runs on every merge to the `main` branch, ignoring Markdown changes [.github/workflows/ci_linux.yml:7-11](), [.github/workflows/ci_windows.yml:7-11]().

**Sources:** [.github/workflows/ci_linux.yml:3-11](), [.github/workflows/ci_windows.yml:3-11]()

## Workflow Execution Flow

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>(*.rs, Cargo.toml, etc.)"]
        Push["Push to main"]
    end
    
    subgraph "Linux CI Workflow"
        LBuild["build job<br/>Matrix: 6 variants"]
        LCompile["compiletest job<br/>Ubuntu-24.04 / CUDA-12"]
    end
    
    subgraph "Windows CI Workflow"
        WBuild["build job<br/>Matrix: 2 variants"]
    end
    
    PR -->|triggers| LBuild
    PR -->|triggers| LCompile
    PR -->|triggers| WBuild
    Push -->|triggers| LBuild
    Push -->|triggers| LCompile
    Push -->|triggers| WBuild
```

**Diagram: CI Workflow Trigger and Execution Flow**

**Sources:** [.github/workflows/ci_linux.yml:3-17](), [.github/workflows/ci_windows.yml:3-11]()

## Build Job (Linux)

### Build Matrix Configuration

The Linux build job runs across 6 platform variants using Docker containers to ensure environment consistency:

| Variant Name | Container Image | Runner | Arch | CUDA |
|--------------|----------------|---------|------|------|
| Ubuntu-24.04 / CUDA-12 / x86_64 | `rust-cuda-ubuntu24-cuda12:latest` | `ubuntu-latest` | x86_64 | 12.8.1 |
| Ubuntu-24.04 / CUDA-12 / ARM64 | `rust-cuda-ubuntu24-cuda12:latest` | `ubuntu-24.04-arm` | ARM64 | 12.8.1 |
| Ubuntu-24.04 / CUDA-13 / x86_64 | `rust-cuda-ubuntu24-cuda13:latest` | `ubuntu-latest` | x86_64 | 13.0.2 |
| Ubuntu-24.04 / CUDA-13 / ARM64 | `rust-cuda-ubuntu24-cuda13:latest` | `ubuntu-24.04-arm` | ARM64 | 13.0.2 |
| RockyLinux-9 / CUDA-12 / x86_64 | `rust-cuda-rockylinux9-cuda12:latest` | `ubuntu-latest` | x86_64 | 12.8.1 |
| RockyLinux-9 / CUDA-13 / x86_64 | `rust-cuda-rockylinux9-cuda13:latest` | `ubuntu-latest` | x86_64 | 13.0.2 |

The matrix uses `fail-fast: false` [.github/workflows/ci_linux.yml:22]() to ensure all variants complete even if one fails.

**Sources:** [.github/workflows/ci_linux.yml:18-42]()

### Build Job Steps

The build job executes inside the specified Docker container to isolate dependencies:

1. **Free up space** - Removes large unused toolsets (Java, .NET, Android SDK, etc.) from the GitHub runner to prevent disk exhaustion [.github/workflows/ci_linux.yml:45-86]().
2. **Docker Setup** - Pulls the target image and starts a container named with the run ID [.github/workflows/ci_linux.yml:90-110]().
3. **Verify Installation** - Executes `nvcc --version` and `rustup show` inside the container [.github/workflows/ci_linux.yml:112-118]().
4. **Rustfmt** - Checks code formatting with `cargo fmt --all -- --check` [.github/workflows/ci_linux.yml:119-123]().
5. **Build Bindings** - Explicitly builds `cust_raw` with all features to ensure FFI generation works [.github/workflows/ci_linux.yml:125-129]().
6. **Build Workspace** - Compiles the entire workspace [.github/workflows/ci_linux.yml:131-135]().
7. **Clippy** - Runs lints with `RUSTFLAGS=-Dwarnings` to treat all warnings as errors [.github/workflows/ci_linux.yml:137-142]().
8. **Test** - Runs `cargo test` for the workspace, excluding crates that require a physical NVIDIA GPU (`blastoff`, `cudnn`, `cust`) [.github/workflows/ci_linux.yml:145-153]().
9. **Check Documentation** - Validates `cargo doc` output. Note that crates using the `llvm19` feature (`rustc_codegen_nvvm`, `cuda_builder`, `nvvm`) are documented separately with default features because CI images lack LLVM 19 [.github/workflows/ci_linux.yml:160-168]().

**Sources:** [.github/workflows/ci_linux.yml:44-173]()

## Compiletest Job (Linux)

The `compiletest` job validates the compiler backend's output by running UI tests. It runs on `ubuntu-latest` using the Ubuntu 24.04 / CUDA 12 image [.github/workflows/ci_linux.yml:174-178]().

### Compiletest Execution Flow

```mermaid
graph TB
    subgraph "CI Steps"
        CStart["compiletest job start"]
        CRustfmt["rustfmt --check tests/compiletests/ui/**/*.rs"]
        CRun["cargo run -p compiletests --release"]
    end

    subgraph "compiletests Crate"
        TMain["tests/compiletests/src/main.rs"]
        TBackend["find_rustc_codegen_nvvm()"]
        TDeps["build_deps()"]
        TRun["compiletest_rs::run_tests()"]
    end

    CRun --> TMain
    TMain --> TBackend
    TBackend --> TDeps
    TDeps --> TRun
```

**Diagram: Compiletest Execution Flow**

- **Format Check**: Unlike the main workspace, compiletest files are checked using `rustfmt` directly (via `shopt -s globstar`) because they are not part of a standard package structure [.github/workflows/ci_linux.yml:184-188]().
- **Execution**: Runs the `compiletests` package targeting multiple compute capabilities: `compute_61`, `compute_75`, and `compute_90` [.github/workflows/ci_linux.yml:189-190]().

**Sources:** [.github/workflows/ci_linux.yml:174-190]()

## Build Job (Windows)

The Windows CI ensures compatibility with the MSVC toolchain and Windows-specific CUDA paths.

### Windows Matrix Configuration

| OS | CUDA Version | Target | NVVM DLL Path |
|----|--------------|--------|---------------|
| `windows-latest` | 12.8.1 | `x86_64-pc-windows-msvc` | `nvvm\bin` |
| `windows-latest` | 13.0.2 | `x86_64-pc-windows-msvc` | `nvvm\bin\x64` |

**Sources:** [.github/workflows/ci_windows.yml:18-61]()

### Windows Build Steps

1. **CUDA Installation**: Uses `Jimver/cuda-toolkit` to install specific sub-packages (nvcc, nvrtc, cublas, etc.) [.github/workflows/ci_windows.yml:67-75]().
2. **PATH Update**: The `nvvm` DLL directory is added to `GITHUB_PATH` so the compiler backend can find `nvvm.dll` at runtime [.github/workflows/ci_windows.yml:87-90]().
3. **Rust Cache**: Uses `Swatinem/rust-cache` to speed up subsequent builds [.github/workflows/ci_windows.yml:97-100]().
4. **Workspace Build**: Compiles the workspace, excluding `cudnn` and `cudnn-sys` which are not available on Windows CI [.github/workflows/ci_windows.yml:109-110]().
5. **Testing**: Runs workspace tests, excluding those requiring GPUs (`blastoff`, `cust`) or `cudnn` [.github/workflows/ci_windows.yml:120-123]().

**Sources:** [.github/workflows/ci_windows.yml:63-146]()

## Crate Exclusions and Features

The CI workflows must navigate complex dependency requirements:

| Crate | CI Status | Reason |
|-------|-----------|--------|
| `optix` | Disabled | OptiX SDK is difficult to install in CI; code is commented out with `OPTIX_DISABLED` [Cargo.toml:21-44](). |
| `cudnn` | Excluded | Requires cuDNN SDK; excluded on Windows CI [.github/workflows/ci_windows.yml:109]() and Linux tests [.github/workflows/ci_linux.yml:151](). |
| `cust` | Test Excluded | Tests require a physical NVIDIA GPU, which standard GitHub runners lack [.github/workflows/ci_linux.yml:152](). |
| `rustc_codegen_nvvm` | Special Doc | Documentation check uses default features (LLVM 7) as CI lacks LLVM 19 [.github/workflows/ci_linux.yml:155-168](). |

**Sources:** [Cargo.toml:21-64](), [.github/workflows/ci_linux.yml:144-168](), [.github/workflows/ci_windows.yml:108-140]()

## Implementation Details: SDK Discovery

During CI, several crates perform discovery of CUDA/cuDNN components:

- **cuDNN Discovery**: `CudnnSdk::find_cudnn_include_dir` searches standard Linux paths (`/usr/include/x86_64-linux-gnu`) and Windows paths (`C:/Program Files/NVIDIA/CUDNN/v9.x/include`) [crates/cudnn-sys/build/cudnn_sdk.rs:93-142]().
- **Version Parsing**: `CudnnSdk::parse_cudnn_version` reads `cudnn_version.h` to extract `CUDNN_MAJOR`, `MINOR`, and `PATCHLEVEL` [crates/cudnn-sys/build/cudnn_sdk.rs:144-161]().

**Sources:** [crates/cudnn-sys/build/cudnn_sdk.rs:7-162]()

---

# Page: Container Images

# Container Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/container_images.yml](.github/workflows/container_images.yml)
- [.github/workflows/deploy_guide.yml](.github/workflows/deploy_guide.yml)
- [container/rockylinux9-cuda12/Dockerfile](container/rockylinux9-cuda12/Dockerfile)
- [container/rockylinux9-cuda13/Dockerfile](container/rockylinux9-cuda13/Dockerfile)
- [container/ubuntu24-cuda12-llvmdebug/Dockerfile](container/ubuntu24-cuda12-llvmdebug/Dockerfile)
- [container/ubuntu24-cuda12/Dockerfile](container/ubuntu24-cuda12/Dockerfile)
- [container/ubuntu24-cuda13/Dockerfile](container/ubuntu24-cuda13/Dockerfile)

</details>



This document describes the Docker container images used for building and testing rust-cuda. These images provide pre-configured development environments with CUDA SDK, LLVM 7.1.0 (compiled with NVPTX target support), and the Rust toolchain. The images are built for multiple operating systems and architectures to support cross-platform development and continuous integration.

For information about how these containers are used in CI workflows, see [CI Workflows](#8.1). For information about running tests locally using these containers, see [Running Tests Locally](#8.4).

## Overview

The rust-cuda project maintains several container variants, each available for both `amd64` (x86_64) and `arm64` (aarch64) architectures. These containers are built automatically when changes are pushed to the `container/` directory or the workflow file and are published to GitHub Container Registry at `ghcr.io/rust-gpu/rust-cuda-*`.

### Container Variants

| Variant | Base Image | CUDA Version | OS Version | Image Name |
|---------|------------|--------------|------------|------------|
| Ubuntu 24.04 + CUDA 12 | `nvidia/cuda:12.8.1-cudnn-devel-ubuntu24.04` | 12.8.1 | Ubuntu 24.04 | `rust-cuda-ubuntu24-cuda12` |
| Ubuntu 24.04 + CUDA 13 | `nvidia/cuda:13.0.2-cudnn-devel-ubuntu24.04` | 13.0.2 | Ubuntu 24.04 | `rust-cuda-ubuntu24-cuda13` |
| RockyLinux 9 + CUDA 12 | `nvidia/cuda:12.8.1-cudnn-devel-rockylinux9` | 12.8.1 | RockyLinux 9 | `rust-cuda-rockylinux9-cuda12` |
| RockyLinux 9 + CUDA 13 | `nvidia/cuda:13.0.2-cudnn-devel-rockylinux9` | 13.0.2 | RockyLinux 9 | `rust-cuda-rockylinux9-cuda13` |

Sources: [.github/workflows/container_images.yml:33-44]()

## Build Pipeline Architecture

The container build process uses a multi-stage pipeline to produce multi-architecture images efficiently.

### CI Build Workflow

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["push to main<br/>container/** changes"]
        PullRequest["pull_request<br/>container/** changes"]
        ManualDispatch["workflow_dispatch<br/>manual trigger"]
    end
    
    subgraph "build-images Job"
        MatrixStrategy["Matrix Strategy<br/>4 variants × 2 arches"]
        
        subgraph "amd64 Builds"
            U24C12_amd["ubuntu24-cuda12<br/>amd64"]
            U24C13_amd["ubuntu24-cuda13<br/>amd64"]
            R9C12_amd["rockylinux9-cuda12<br/>amd64"]
            R9C13_amd["rockylinux9-cuda13<br/>amd64"]
        end
        
        subgraph "arm64 Builds"
            U24C12_arm["ubuntu24-cuda12<br/>arm64"]
            U24C13_arm["ubuntu24-cuda13<br/>arm64"]
            R9C12_arm["rockylinux9-cuda12<br/>arm64"]
            R9C13_arm["rockylinux9-cuda13<br/>arm64"]
        end
        
        MatrixStrategy --> U24C12_amd
        MatrixStrategy --> U24C13_amd
        MatrixStrategy --> R9C12_amd
        MatrixStrategy --> R9C13_amd
        MatrixStrategy --> U24C12_arm
        MatrixStrategy --> U24C13_arm
        MatrixStrategy --> R9C12_arm
        MatrixStrategy --> R9C13_arm
        
        U24C12_amd --> Digest1["Export digest"]
        U24C13_amd --> Digest2["Export digest"]
        R9C12_amd --> Digest3["Export digest"]
        R9C13_amd --> Digest4["Export digest"]
        U24C12_arm --> Digest5["Export digest"]
        U24C13_arm --> Digest6["Export digest"]
        R9C12_arm --> Digest7["Export digest"]
        R9C13_arm --> Digest8["Export digest"]
    end
    
    subgraph "merge-manifests Job"
        Download["Download all digests<br/>per variant"]
        Merge1["Create manifest<br/>ubuntu24-cuda12"]
        Merge2["Create manifest<br/>ubuntu24-cuda13"]
        Merge3["Create manifest<br/>rockylinux9-cuda12"]
        Merge4["Create manifest<br/>rockylinux9-cuda13"]
        
        Download --> Merge1
        Download --> Merge2
        Download --> Merge3
        Download --> Merge4
    end
    
    subgraph "GitHub Container Registry"
        GHCR["ghcr.io/rust-gpu/<br/>rust-cuda-*<br/>Multi-arch manifests"]
    end
    
    PushMain --> MatrixStrategy
    PullRequest --> MatrixStrategy
    ManualDispatch --> MatrixStrategy
    
    Digest1 --> Download
    Digest2 --> Download
    Digest3 --> Download
    Digest4 --> Download
    Digest5 --> Download
    Digest6 --> Download
    Digest7 --> Download
    Digest8 --> Download
    
    Merge1 --> GHCR
    Merge2 --> GHCR
    Merge3 --> GHCR
    Merge4 --> GHCR
```

**Pipeline Workflow**

The build pipeline consists of two dependent jobs: `build-images` and `merge-manifests`.

Sources: [.github/workflows/container_images.yml:17-205]()

### build-images Job

The `build-images` job executes 8 parallel builds (4 variants × 2 architectures) using a matrix strategy.

1. **Space Cleanup** - To avoid running out of disk space on runners, various toolcaches (Java, .NET, Haskell, etc.) are removed [.github/workflows/container_images.yml:46-86]().
2. **Platform Validation** - Ensures the runner matches the expected `matrix.platform.arch` using `uname -m` [.github/workflows/container_images.yml:89-100]().
3. **Build and Push by Digest** - Uses `docker/build-push-action@v6` with `push-by-digest=true` [.github/workflows/container_images.yml:114-124]().
4. **Export Digest** - The image digest is saved as an artifact for the subsequent manifest merging job [.github/workflows/container_images.yml:131-144]().

Sources: [.github/workflows/container_images.yml:18-145]()

### merge-manifests Job

The `merge-manifests` job creates multi-architecture manifests after all individual architecture builds complete.

1. **Download Digests** - Retrieves digest artifacts from both `amd64` and `arm64` builds for a specific variant [.github/workflows/container_images.yml:174-179]().
2. **Create Manifest List** - Combines the architecture-specific digests into a single taggable manifest [.github/workflows/container_images.yml:201-205]().

Sources: [.github/workflows/container_images.yml:146-205]()

## Container Contents and Build Process

Each container is built through multiple stages: installing system dependencies, compiling LLVM 7.1.0 from source, and setting up the Rust toolchain.

### Dockerfile Internal Logic

```mermaid
graph TB
    BaseImage["Base Image<br/>nvcr.io/nvidia/cuda:*-cudnn-devel"]
    
    subgraph "llvm-builder Stage"
        SysDeps["Install Build Tools<br/>cmake, clang, ninja/make"]
        GetLLVM["Download LLVM 7.1.0 Source"]
        ArchDetect["Detect Architecture<br/>(amd64 vs arm64)"]
        CompileLLVM["Compile LLVM 7.1.0<br/>Target: NVPTX + Host"]
        InstallLLVM["Install to /opt/llvm-7"]
    end
    
    subgraph "Final Image Stage"
        RuntimeDeps["Install Runtime Libraries<br/>libssl, zlib, X11 libs"]
        CopyLLVM["COPY --from=llvm-builder<br/>/opt/llvm-7"]
        Rustup["Install rustup<br/>minimal profile"]
        Toolchain["rustup show<br/>(via rust-toolchain.toml mount)"]
        EnvConfig["Set LD_LIBRARY_PATH<br/>LLVM_LINK_STATIC=1"]
    end
    
    BaseImage --> SysDeps
    SysDeps --> GetLLVM
    GetLLVM --> ArchDetect
    ArchDetect --> CompileLLVM
    CompileLLVM --> InstallLLVM
    InstallLLVM --> RuntimeDeps
    RuntimeDeps --> CopyLLVM
    CopyLLVM --> Rustup
    Rustup --> Toolchain
    Toolchain --> EnvConfig
```

Sources: [container/ubuntu24-cuda12/Dockerfile:1-90](), [container/rockylinux9-cuda12/Dockerfile:1-93]()

### Stage 1: LLVM 7.1.0 Compilation (`llvm-builder`)

The project requires a specific version of LLVM (7.1.0) compiled with NVPTX support. This is handled in the `llvm-builder` stage.

**Architecture-Specific Targets**:
- **Ubuntu**: Uses `dpkg --print-architecture` to set `TARGETS` to `X86;NVPTX` (for `amd64`) or `AArch64;NVPTX` (for `arm64`) [container/ubuntu24-cuda12/Dockerfile:28-33]().
- **RockyLinux**: Uses `uname -m` to set `TARGETS` to `X86;NVPTX` (for `x86_64`) or `AArch64;NVPTX` (for others) [container/rockylinux9-cuda12/Dockerfile:28-33]().

**CMake Configuration**:
Key flags used for the LLVM build include:
- `-DLLVM_TARGETS_TO_BUILD="$TARGETS"`
- `-DLLVM_BUILD_LLVM_DYLIB=ON`
- `-DLLVM_LINK_LLVM_DYLIB=ON`
- `-DCMAKE_INSTALL_PREFIX=/opt/llvm-7`

Sources: [container/ubuntu24-cuda12/Dockerfile:24-51](), [container/rockylinux9-cuda12/Dockerfile:24-52]()

### Stage 2: Final Image Assembly

The final stage copies the compiled LLVM and sets up the development environment.

1. **Runtime Dependencies**: Installs development libraries for SSL, XML, and various X11 components required for GUI samples [container/ubuntu24-cuda12/Dockerfile:55-71]().
2. **LLVM Integration**: Copies `/opt/llvm-7` from the builder and creates symlinks for `llvm-config` in `/usr/bin` [container/ubuntu24-cuda12/Dockerfile:73-75]().
3. **Rust Toolchain**: Installs `rustup` and uses a bind mount of `rust-toolchain.toml` to ensure the correct nightly version is active [container/ubuntu24-cuda12/Dockerfile:78-84]().
4. **Environment Variables**:
    - `LD_LIBRARY_PATH`: Includes `/usr/local/cuda/nvvm/lib64` for `libnvvm` access [container/ubuntu24-cuda12/Dockerfile:87]().
    - `LLVM_LINK_STATIC=1`: Forces static linking against LLVM [container/ubuntu24-cuda12/Dockerfile:88]().
    - `RUST_LOG=info`: Sets default log level [container/ubuntu24-cuda12/Dockerfile:89]().

Sources: [container/ubuntu24-cuda12/Dockerfile:53-90](), [container/rockylinux9-cuda12/Dockerfile:54-93]()

## Multi-Arch Support Implementation

The build system handles multi-arch by using architecture-aware base images and conditional target selection during LLVM compilation.

| Component | amd64 (x86_64) | arm64 (aarch64) |
|-----------|----------------|-----------------|
| Runner | `ubuntu-latest` | `ubuntu-24.04-arm` |
| LLVM Host Target | `X86` | `AArch64` |
| LLVM GPU Target | `NVPTX` | `NVPTX` |
| Docker Platform | `linux/amd64` | `linux/arm64` |

Sources: [.github/workflows/container_images.yml:28-31](), [container/ubuntu24-cuda12/Dockerfile:29-33]()

## Usage and Deployment

### Pulling and Running
Images are hosted at `ghcr.io`. Because they are published as manifest lists, a simple pull will fetch the correct architecture:

```bash
docker pull ghcr.io/rust-gpu/rust-cuda-ubuntu24-cuda12:latest
```

### LLVM Debug Variant
A specialized variant `ubuntu24-cuda12-llvmdebug` is available. It compiles LLVM with `-DCMAKE_BUILD_TYPE=Debug` to assist in debugging backend codegen issues.

Sources: [container/ubuntu24-cuda12-llvmdebug/Dockerfile:35]()

### Deployment to GitHub Pages
While not a container image, the project documentation (the guide) is deployed via a separate workflow using `mdbook`.

Sources: [.github/workflows/deploy_guide.yml:1-50]()

---

# Page: Compile Tests

# Compile Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nvvm/src/lib.rs](crates/nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/init.rs](crates/rustc_codegen_nvvm/src/init.rs)
- [guide/src/guide/compute_capabilities.md](guide/src/guide/compute_capabilities.md)
- [tests/compiletests/Cargo.toml](tests/compiletests/Cargo.toml)
- [tests/compiletests/README.md](tests/compiletests/README.md)
- [tests/compiletests/src/main.rs](tests/compiletests/src/main.rs)
- [tests/compiletests/ui/atomic/atomic_operations.rs](tests/compiletests/ui/atomic/atomic_operations.rs)
- [tests/compiletests/ui/core/ops/range_contains.rs](tests/compiletests/ui/core/ops/range_contains.rs)
- [tests/compiletests/ui/dis/simple_add.rs](tests/compiletests/ui/dis/simple_add.rs)
- [tests/compiletests/ui/dis/simple_add.stderr](tests/compiletests/ui/dis/simple_add.stderr)
- [tests/compiletests/ui/glam/mat3_vec3_multiply.rs](tests/compiletests/ui/glam/mat3_vec3_multiply.rs)
- [tests/compiletests/ui/glam/mat4_operations.rs](tests/compiletests/ui/glam/mat4_operations.rs)
- [tests/compiletests/ui/glam/vec3_operations.rs](tests/compiletests/ui/glam/vec3_operations.rs)
- [tests/compiletests/ui/hello_world.rs](tests/compiletests/ui/hello_world.rs)
- [tests/compiletests/ui/lang/compile_fail.stderr](tests/compiletests/ui/lang/compile_fail.stderr)
- [tests/compiletests/ui/lang/consts/constant_memory_overflow.rs](tests/compiletests/ui/lang/consts/constant_memory_overflow.rs)
- [tests/compiletests/ui/lang/consts/constant_memory_overflow.stderr](tests/compiletests/ui/lang/consts/constant_memory_overflow.stderr)
- [tests/compiletests/ui/lang/consts/shallow-ref.rs](tests/compiletests/ui/lang/consts/shallow-ref.rs)
- [tests/compiletests/ui/lang/core/array/init_array_i16.rs](tests/compiletests/ui/lang/core/array/init_array_i16.rs)
- [tests/compiletests/ui/lang/core/array/init_array_i32.rs](tests/compiletests/ui/lang/core/array/init_array_i32.rs)
- [tests/compiletests/ui/lang/core/array/init_array_i64.rs](tests/compiletests/ui/lang/core/array/init_array_i64.rs)
- [tests/compiletests/ui/lang/core/array/init_array_i8.rs](tests/compiletests/ui/lang/core/array/init_array_i8.rs)
- [tests/compiletests/ui/lang/core/intrinsics/log10.rs](tests/compiletests/ui/lang/core/intrinsics/log10.rs)
- [tests/compiletests/ui/lang/core/unwrap_or.rs](tests/compiletests/ui/lang/core/unwrap_or.rs)
- [tests/compiletests/ui/lang/f32/signum.rs](tests/compiletests/ui/lang/f32/signum.rs)
- [tests/compiletests/ui/lang/u32/bit_reverse.rs](tests/compiletests/ui/lang/u32/bit_reverse.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



The compile tests subsystem validates that the `rustc_codegen_nvvm` backend correctly translates Rust code to PTX assembly across different CUDA compute capabilities. This system uses the `compiletest-rs` framework to run UI tests that check both successful compilation and expected compilation failures, comparing generated compiler output against expected results. For details on the NVVM backend being tested, see [NVVM Compiler Backend](#3).

## Purpose and Scope

The compile tests serve three primary functions:

1. **Backend Validation**: Verify that `rustc_codegen_nvvm` generates correct PTX code for various Rust language constructs (e.g., intrinsics, arrays, math operations).
2. **Error Checking**: Ensure that invalid GPU code (like exceeding constant memory limits) produces appropriate compiler errors with helpful diagnostics [tests/compiletests/ui/lang/consts/constant_memory_overflow.stderr:1-12]().
3. **Architecture Coverage**: Test compilation across multiple compute capabilities (`compute_61`, `compute_70`, `compute_90`) to catch architecture-specific issues [tests/compiletests/src/main.rs:15-19]().

The test suite is implemented in the `compiletests` crate [tests/compiletests/Cargo.toml:1-4]() and executed as part of the CI pipeline.

Sources: [tests/compiletests/src/main.rs:1-24](), [tests/compiletests/ui/lang/consts/constant_memory_overflow.stderr:1-12]()

## Test Framework Architecture

The compile tests are built on `compiletest-rs`, a Rust testing framework that compiles test files using the NVVM backend and compares the resulting output (PTX, errors, warnings) against expected files.

### Core Components

```mermaid
graph TB
    Main["main()<br/>tests/compiletests/src/main.rs"]
    Opt["Opt struct<br/>CLI argument parser"]
    Runner["Runner struct<br/>Test orchestrator"]
    
    FindBackend["find_rustc_codegen_nvvm()<br/>Locate/build backend"]
    BuildDeps["build_deps()<br/>Build cuda_std & deps"]
    RunMode["run_mode()<br/>Execute test suite"]
    
    Backend["rustc_codegen_nvvm.so<br/>NVVM codegen backend"]
    TestDeps["TestDeps struct<br/>core, cuda_std, etc."]
    CompiletestRs["compiletest_rs::run_tests()<br/>Framework execution"]
    
    UITests["tests/compiletests/ui/<br/>Test source files"]
    ExpectedOutputs[".stderr/.stdout files<br/>Expected outputs"]
    
    Main --> Opt
    Main --> FindBackend
    Main --> Runner
    
    Runner --> BuildDeps
    Runner --> RunMode
    
    FindBackend --> Backend
    BuildDeps --> TestDeps
    
    RunMode --> CompiletestRs
    CompiletestRs --> UITests
    CompiletestRs --> ExpectedOutputs
    
    TestDeps -.-> UITests
    Backend -.-> UITests
```

**Core Component Diagram: Compile Test System Structure**

The `Runner` struct [tests/compiletests/src/main.rs:86-92]() coordinates test execution, holding references to:
- `opt`: Command-line options including target architectures (`NvvmArch`) [tests/compiletests/src/main.rs:10-24]().
- `tests_dir`: Path to test files (`tests/compiletests/ui/`).
- `compiletest_build_dir`: Build output directory.
- `deps_target_dir`: Where dependencies are built.
- `codegen_backend_path`: Location of the compiled codegen backend.

Sources: [tests/compiletests/src/main.rs:8-30](), [tests/compiletests/src/main.rs:86-92]()

## Test Organization and Structure

Tests are organized in the `tests/compiletests/ui/` directory. Each test consists of:

| File Type | Purpose | Example |
|-----------|---------|---------|
| `.rs` | Test source code | `constant_memory_overflow.rs` [tests/compiletests/ui/lang/consts/constant_memory_overflow.rs:1-21]() |
| `.stderr` | Expected compiler errors/warnings | `constant_memory_overflow.stderr` [tests/compiletests/ui/lang/consts/constant_memory_overflow.stderr:1-14]() |

Tests can specify directives in comments to control execution:

```rust
// only-compute_70     // Only run on compute_70 architecture
// ignore-compute_61   // Skip on compute_61 architecture
// build-pass          // Expect successful compilation [tests/compiletests/ui/lang/core/intrinsics/log10.rs:2]()
```

### Test Execution Flow

```mermaid
sequenceDiagram
    participant CLI as "cargo run -p compiletests"
    participant Runner as "Runner::run_mode()"
    participant BuildDeps as "build_deps()"
    participant Cargo as "cargo build"
    participant Compiletest as "compiletest_rs"
    participant Rustc as "rustc + nvvm backend"
    
    CLI->>Runner: Parse args (--target-arch, --bless)
    Runner->>BuildDeps: For each architecture
    BuildDeps->>Cargo: Build compiletests-deps-helper
    Cargo-->>BuildDeps: core.rlib, cuda_std.rlib, etc.
    BuildDeps-->>Runner: TestDeps paths
    
    loop For each (arch, variation)
        Runner->>Runner: Construct test_rustc_flags()
        Runner->>Compiletest: Create Config with flags
        Compiletest->>Compiletest: Iterate ui/*.rs files
        
        loop For each test file
            Compiletest->>Rustc: Compile with NVVM backend
            Rustc-->>Compiletest: PTX or errors
            Compiletest->>Compiletest: Compare vs .stderr/.stdout
            alt Output matches
                Compiletest->>Compiletest: Test passes
            else Output differs
                Compiletest->>Compiletest: Test fails
            end
        end
    end
    
    Compiletest-->>Runner: Test results
    Runner-->>CLI: Exit code (0 or 1)
```

**Test Execution Sequence Diagram**

The flow begins at [tests/compiletests/src/main.rs:56-84]() where command-line arguments are parsed. For each architecture specified in `--target-arch`, the system:

1. Builds dependencies with `build_deps()` [tests/compiletests/src/main.rs:204]().
2. Constructs compiler flags with `test_rustc_flags()` [tests/compiletests/src/main.rs:100-130]().
3. Configures `compiletest_rs::Config` [tests/compiletests/src/main.rs:181-191]().
4. Runs tests with `compiletest_rs::run_tests()` [tests/compiletests/src/main.rs:198]().

Sources: [tests/compiletests/src/main.rs:98-201]()

## Dependency Building Process

Before tests can run, the system must build `cuda_std` and its dependencies for the target GPU architecture (`nvptx64-nvidia-cuda`).

### Dependency Build Architecture

```mermaid
graph TB
    BuildDeps["build_deps()<br/>Main orchestrator"]
    
    CargoCmd["cargo build command<br/>compiletests-deps-helper"]
    RustFlags["CARGO_ENCODED_RUSTFLAGS<br/>Backend + target config"]
    
    BuildStd["-Zbuild-std=core,alloc<br/>Build standard library"]
    
    Artifacts["Build artifacts in<br/>deps_target_dir"]
    
    FindCore["find_lib('core')<br/>DepKind::CudaLib"]
    FindCudaStd["find_lib('cuda_std')<br/>DepKind::CudaLib"]
    
    TestDepsStruct["TestDeps struct<br/>Paths to all .rlib files"]
    
    BuildDeps --> CargoCmd
    CargoCmd --> RustFlags
    CargoCmd --> BuildStd
    
    BuildStd --> Artifacts
    
    Artifacts --> FindCore
    Artifacts --> FindCudaStd
    
    FindCore --> TestDepsStruct
    FindCudaStd --> TestDepsStruct
```

**Dependency Build Process Diagram**

The `build_deps()` function performs the following:

1. **Construct RUSTFLAGS**: A set of flags is assembled including `-Zcodegen-backend` and `-Cllvm-args=-arch=compute_XX` to target the specific GPU generation.
2. **Invoke Cargo**: Execute `cargo build` on `compiletests-deps-helper` with `-Zbuild-std=core`.
3. **Locate Artifacts**: Use `find_lib()` to locate built libraries like `libcore.rlib` and `libcuda_std.rlib`.

The `DepKind` enum [tests/compiletests/src/main.rs:34-54]() distinguishes between:

| DepKind | Prefix | Extension | Target Dir | Purpose |
|---------|--------|-----------|------------|---------|
| `CudaLib` | `lib` | `rlib` | `<target>/release/deps` | Device-side libraries |
| `ProcMacro` | (platform) | `.so`/`.dll` | `release/deps` | Host-side proc macros |

Sources: [tests/compiletests/src/main.rs:34-54](), [tests/compiletests/src/main.rs:204-206]()

## Architecture-Specific Testing

A key feature of the framework is testing across different CUDA compute capabilities.

### Compute Capability Gating

Rust-CUDA uses `target_feature` flags to conditionally compile code for specific GPU architectures [guide/src/guide/compute_capabilities.md:31-35]().

- **Virtual Architectures**: The tests use `compute_XX` (e.g., `compute_70`) which define the PTX instruction set [guide/src/guide/compute_capabilities.md:24-29]().
- **Suffixes**: Newer CUDA versions support suffixes like `f` (family) or `a` (architecture-specific) [guide/src/guide/compute_capabilities.md:82-113]().

### Stage IDs and Variations

The test runner uses "stage IDs" to allow tests to have separate output for different variations [tests/compiletests/src/main.rs:146-156]().
- For the `default` variation, the stage ID is the architecture name (e.g., `compute_70`).
- This allows the use of `// only-compute_70` or `// ignore-compute_61` directives within test files to gate them by architecture [tests/compiletests/README.md:30-38]().

Sources: [guide/src/guide/compute_capabilities.md:20-143](), [tests/compiletests/src/main.rs:141-158](), [tests/compiletests/README.md:30-49]()

## Writing and Updating Tests

### Test File Categories

| Category | Location | Purpose |
|----------|----------|---------|
| Core Lib | `ui/lang/core/` | Tests for `core` types like arrays [tests/compiletests/ui/lang/core/array/init_array_i16.rs:1-12]() |
| Intrinsics | `ui/lang/core/intrinsics/` | Tests for math and bitwise intrinsics [tests/compiletests/ui/lang/core/intrinsics/log10.rs:1-16]() |
| Constants | `ui/lang/consts/` | Tests for static and constant memory behavior [tests/compiletests/ui/lang/consts/constant_memory_overflow.rs:1-21]() |
| External Crates | `ui/glam/` | Verifies compatibility with ecosystem crates like `glam` |

### Blessing Tests

When compiler output changes intentionally (e.g., updated error messages), tests can be updated using the `--bless` flag [tests/compiletests/src/main.rs:11-13]():

```bash
cargo compiletest --bless
```

This updates the `.stderr` files with the actual output from the compiler.

Sources: [tests/compiletests/src/main.rs:10-24](), [tests/compiletests/README.md:10-24]()

## Environment and Discovery

The framework must ensure that the NVVM compiler (`libnvvm`) and the codegen backend are available.

### Backend Discovery

The system locates the `rustc_codegen_nvvm` backend before executing tests [tests/compiletests/src/main.rs:66](). It also ensures the CUDA environment is set up [tests/compiletests/src/main.rs:196]().

### NVVM Integration

The `nvvm` crate provides safe bindings to `libnvvm` [crates/nvvm/src/lib.rs:1-12](). It handles:
- **Version checks**: IR version [crates/nvvm/src/lib.rs:17-32](), Debug version [crates/nvvm/src/lib.rs:35-50](), and NVVM version [crates/nvvm/src/lib.rs:53-61]().
- **Options**: Mapping Rust enums like `NvvmOption::GenDebugInfo` to CLI flags like `-g` [crates/nvvm/src/lib.rs:145-181]().
- **Errors**: Translating `nvvmResult` codes into Rust `NvvmError` variants [crates/nvvm/src/lib.rs:69-128]().

Sources: [crates/nvvm/src/lib.rs:1-181](), [tests/compiletests/src/main.rs:66-196]()

---

# Page: Running Tests Locally

# Running Tests Locally

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [crates/nvvm/src/lib.rs](crates/nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/init.rs](crates/rustc_codegen_nvvm/src/init.rs)
- [guide/src/guide/compute_capabilities.md](guide/src/guide/compute_capabilities.md)
- [tests/compiletests/Cargo.toml](tests/compiletests/Cargo.toml)
- [tests/compiletests/README.md](tests/compiletests/README.md)
- [tests/compiletests/src/main.rs](tests/compiletests/src/main.rs)
- [tests/compiletests/ui/lang/compile_fail.stderr](tests/compiletests/ui/lang/compile_fail.stderr)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



This document explains how to set up and run the compile test suite locally on your development machine. The compile tests validate that the `rustc_codegen_nvvm` backend generates correct PTX code for various Rust language constructs and CUDA-specific features across different compute capabilities.

## Prerequisites

Before running tests locally, you must have a working development environment with the following components:

### Required Components

*   **CUDA Toolkit**: The CUDA SDK must be installed with the NVVM library accessible. The tests require `libnvvm` to compile PTX code [CONTRIBUTING.md:17-18]().
*   **LLVM 7.1.0 with NVPTX Support**: The `rustc_codegen_nvvm` backend requires LLVM 7.1.0 compiled with the NVPTX target enabled [CONTRIBUTING.md:22-23]().
*   **Rust Nightly Toolchain**: The project uses nightly Rust features. The correct toolchain version is specified in `rust-toolchain.toml` [CONTRIBUTING.md:19-21]().
*   **CUDA-capable GPU**: A GPU with compute capability >= 3.0 is required for running non-compile tests [CONTRIBUTING.md:24-24]().

### Environment Variables

The following environment variables should be configured:

| Variable | Purpose | Typical Value |
|----------|---------|---------------|
| `CUDA_PATH` | Location of CUDA installation | `/usr/local/cuda` or auto-detected [tests/compiletests/src/main.rs:574-622]() |
| `LD_LIBRARY_PATH` | Must include NVVM libraries | `$CUDA_PATH/nvvm/lib64` (Linux) [CONTRIBUTING.md:46-48]() |
| `PATH` | Must include NVVM DLLs | `%CUDA_PATH%\nvvm\lib\x64` (Windows) [CONTRIBUTING.md:35-36]() |

Sources: [CONTRIBUTING.md:15-48](), [tests/compiletests/src/main.rs:574-622]()

## The Compiletests Framework Architecture

The `compiletests` crate implements a specialized test harness that orchestrates the compilation of `cuda_std` and the execution of UI tests.

```mermaid
graph TB
    subgraph "Test Execution Flow"
        Main["main()<br/>tests/compiletests/src/main.rs"]
        Opt["Opt<br/>tests/compiletests/src/main.rs:10"]
        Runner["Runner<br/>tests/compiletests/src/main.rs:86"]
        FindBackend["find_rustc_codegen_nvvm()<br/>tests/compiletests/src/main.rs:516"]
        BuildDeps["build_deps()<br/>tests/compiletests/src/main.rs:204"]
        RunMode["run_mode('ui')<br/>tests/compiletests/src/main.rs:98"]
    end
    
    subgraph "Dependency Building"
        CargoCmd["cargo build<br/>compiletests-deps-helper"]
        FindLib["find_lib()<br/>tests/compiletests/src/main.rs:414"]
        TestDeps["TestDeps struct<br/>tests/compiletests/src/main.rs:366"]
    end
    
    subgraph "Test Configuration"
        RustFlags["rust_flags()<br/>tests/compiletests/src/main.rs:375"]
        TestRustcFlags["test_rustc_flags()<br/>tests/compiletests/src/main.rs:100"]
        CompiletestConfig["compiletest_rs::Config"]
    end
    
    subgraph "Test Execution"
        CompiletestRS["compiletest_rs::run_tests()"]
        UITests["tests/compiletests/ui/**/*.rs"]
    end
    
    Main --> Opt
    Opt --> FindBackend
    Main --> Runner
    Runner --> BuildDeps
    BuildDeps --> CargoCmd
    CargoCmd --> FindLib
    FindLib --> TestDeps
    Runner --> RunMode
    RunMode --> RustFlags
    RustFlags --> TestRustcFlags
    TestRustcFlags --> CompiletestConfig
    CompiletestConfig --> CompiletestRS
    CompiletestRS --> UITests
    
    FindBackend -.-> TestRustcFlags
    TestDeps -.-> TestRustcFlags
```

Sources: [tests/compiletests/src/main.rs:56-201](), [tests/compiletests/src/main.rs:366-411]()

## Running the Test Suite

### Basic Test Execution

To run all compile tests using the cargo alias [tests/compiletests/README.md:10-14]():

```bash
cargo compiletest
```

Or run directly from the directory [tests/compiletests/README.md:16-20]():

```bash
cargo run --release
```

### Targeting Specific Compute Capabilities

The test suite can validate PTX generation for multiple GPU architectures using the `--target-arch` flag [tests/compiletests/src/main.rs:15-19]():

```bash
# Test against multiple architectures
cargo compiletest -- --target-arch=compute_61,compute_70,compute_90
```

Each architecture is tested independently, and the framework uses stage IDs to differentiate them [tests/compiletests/src/main.rs:150-156]().

### Filtering Tests

Run only tests matching a specific pattern [tests/compiletests/src/main.rs:22-23]():

```bash
cargo compiletest <FILTER>
```

### Blessing Test Output

When intentionally changing compiler output, use `--bless` to update the expected `.stderr` or `.stdout` files [tests/compiletests/src/main.rs:12-13]():

```bash
cargo compiletest -- --bless
```

Sources: [tests/compiletests/src/main.rs:10-30](), [tests/compiletests/README.md:8-55]()

## Test Dependency Build Process

The `build_deps()` function ensures that the GPU-side standard library is available for the tests [tests/compiletests/src/main.rs:204-205]().

```mermaid
graph LR
    subgraph "Build Process"
        Start["build_deps()<br/>tests/compiletests/src/main.rs:204"]
        Backend["rustc_codegen_nvvm"]
        CargoFlags["CARGO_ENCODED_RUSTFLAGS"]
        CargoBuild["cargo build -p compiletests-deps-helper"]
    end
    
    subgraph "Built Artifacts"
        Core["core.rlib"]
        CudaStd["cuda_std.rlib"]
        CudaStdMacros["cuda_std_macros"]
    end
    
    subgraph "Artifact Discovery"
        FindLib["find_lib()<br/>tests/compiletests/src/main.rs:414"]
        TestDeps["TestDeps struct<br/>tests/compiletests/src/main.rs:366"]
    end
    
    Start --> Backend
    Start --> CargoFlags
    CargoFlags --> CargoBuild
    
    CargoBuild --> Core
    CargoBuild --> CudaStd
    CargoBuild --> CudaStdMacros
    
    Core --> FindLib
    CudaStd --> FindLib
    CudaStdMacros --> FindLib
    
    FindLib --> TestDeps
```

Sources: [tests/compiletests/src/main.rs:204-290](), [tests/compiletests/src/main.rs:366-414]()

## RUSTFLAGS Configuration for Tests

The test framework configures RUSTFLAGS to use the custom backend and the pre-built GPU dependencies.

### Test-Specific RUSTFLAGS
The `test_rustc_flags` function [tests/compiletests/src/main.rs:100-130]() generates the flags for each test file, including:
*   `--extern noprelude:core`: Path to the GPU core library [tests/compiletests/src/main.rs:113]().
*   `--extern cuda_std`: Path to the GPU standard library [tests/compiletests/src/main.rs:122]().
*   `-Zcrate-attr=feature(abi_ptx)`: Enables the PTX ABI [tests/compiletests/src/main.rs:126]().
*   `-Zui-testing`: Enables UI testing mode [tests/compiletests/src/main.rs:127]().

Sources: [tests/compiletests/src/main.rs:100-130]()

## Backend Discovery and Building

The `find_rustc_codegen_nvvm()` function [tests/compiletests/src/main.rs:516]() locates the backend dynamic library. If it is not found in `target/debug` or `target/release`, the runner will attempt to build it using `cargo build -p rustc_codegen_nvvm` [tests/compiletests/src/main.rs:543-547]().

On Windows, the runner also sets up the DLL path to include LLVM binaries [tests/compiletests/src/main.rs:442-514]().

Sources: [tests/compiletests/src/main.rs:442-572]()

## Understanding Test Output

### UI Test Structure
UI tests are located in `tests/compiletests/ui/` [tests/compiletests/src/main.rs:186](). They consist of:
*   `.rs` files: The test source code.
*   `.stderr` files: The expected error output from `rustc` [tests/compiletests/ui/lang/compile_fail.stderr:1-12]().

### Test Failure Example
If a test fails, `compiletest_rs` will show a diff between the expected `.stderr` and the actual output.

```text
error[E0433]: cannot find module or crate `std` in this scope
  --> $DIR/compile_fail.rs:5:14
   |
LL |     let _s = std::fs::File::create("foo.txt");
   |              ^^^ use of unresolved module or unlinked crate `std`
```
Sources: [tests/compiletests/ui/lang/compile_fail.stderr:1-12]()

## CUDA Environment Setup

The `setup_cuda_environment()` function [tests/compiletests/src/main.rs:574]() ensures that the environment is correctly configured for `libnvvm`. It searches for the CUDA installation path and updates the library path (`LD_LIBRARY_PATH` on Linux, `PATH` on Windows) to include the NVVM directory [tests/compiletests/src/main.rs:574-622]().

Sources: [tests/compiletests/src/main.rs:574-622]()

## Debugging Test Failures

1.  **Check Logs**: Use `RUST_LOG=debug` to see detailed execution steps of the test runner [tests/compiletests/README.md:28-28]().
2.  **Inspect PTX**: Generated PTX can be found in `target/compiletest-results/` [tests/compiletests/README.md:53-53]().
3.  **Check Backend Version**: Ensure `nvvm_version()` matches expectations if linking fails [crates/nvvm/src/lib.rs:53-61]().

Sources: [tests/compiletests/README.md:50-55](), [crates/nvvm/src/lib.rs:53-61]()

---

# Page: Specialized Libraries

# Specialized Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [crates/blastoff/src/context.rs](crates/blastoff/src/context.rs)
- [crates/blastoff/src/error.rs](crates/blastoff/src/error.rs)
- [crates/blastoff/src/level1.rs](crates/blastoff/src/level1.rs)
- [crates/blastoff/src/level3.rs](crates/blastoff/src/level3.rs)
- [crates/blastoff/src/lib.rs](crates/blastoff/src/lib.rs)
- [crates/blastoff/src/raw/level1.rs](crates/blastoff/src/raw/level1.rs)
- [crates/blastoff/src/raw/level3.rs](crates/blastoff/src/raw/level3.rs)
- [crates/blastoff/src/raw/mod.rs](crates/blastoff/src/raw/mod.rs)
- [crates/cudnn/Cargo.toml](crates/cudnn/Cargo.toml)
- [crates/cudnn/src/context.rs](crates/cudnn/src/context.rs)
- [crates/cudnn/src/determinism.rs](crates/cudnn/src/determinism.rs)
- [crates/cudnn/src/error.rs](crates/cudnn/src/error.rs)
- [crates/cudnn/src/math_type.rs](crates/cudnn/src/math_type.rs)
- [crates/cudnn/src/nan_propagation.rs](crates/cudnn/src/nan_propagation.rs)
- [crates/optix/src/acceleration.rs](crates/optix/src/acceleration.rs)
- [crates/optix/src/context.rs](crates/optix/src/context.rs)
- [crates/optix/src/denoiser.rs](crates/optix/src/denoiser.rs)
- [crates/optix/src/error.rs](crates/optix/src/error.rs)
- [crates/optix/src/lib.rs](crates/optix/src/lib.rs)
- [crates/optix/src/pipeline.rs](crates/optix/src/pipeline.rs)
- [katex-header.html](katex-header.html)

</details>



## Purpose and Scope

This page provides an overview of domain-specific libraries built on top of the Rust-CUDA foundation. These specialized libraries leverage the core compilation and runtime infrastructure to provide high-level APIs for specific GPU computing domains such as ray tracing, random number generation, linear algebra, and deep learning.

For information about the core compilation infrastructure, see [NVVM Compiler Backend](#3). For host-side runtime APIs, see [Host-Side Programming](#6). For device-side programming primitives, see [Device-Side Programming](#5).

## Overview

Specialized libraries represent the top layer of the Rust-CUDA ecosystem. They build on the foundational components—`rustc_codegen_nvvm` for compilation, `cuda_std` for device-side code, and `cust` for host-side runtime management—to provide domain-specific functionality without requiring users to interact directly with low-level CUDA APIs.

These libraries follow a common architectural pattern: they provide safe Rust abstractions over CUDA libraries (OptiX, cuBLAS, cuDNN) or implement GPU-optimized algorithms in pure Rust (`gpu_rand`). All specialized libraries integrate seamlessly with the `cust` memory management and stream execution model.

## Available Libraries

The Rust-CUDA project includes the following specialized libraries:

| Library | Purpose | CUDA Dependency | Primary Use Case |
|---------|---------|-----------------|------------------|
| `optix` | Hardware-accelerated ray tracing and denoising | NVIDIA OptiX SDK | Rendering, path tracing, ray-based simulations |
| `gpu_rand` | GPU-friendly random number generation | None (pure Rust) | Monte Carlo simulations, sampling algorithms |
| `blastoff` | High-performance linear algebra operations | cuBLAS library | Matrix operations, neural network layers |
| `cudnn` | Deep neural network primitives | cuDNN library | Convolutions, pooling, activation functions |

Each library is designed to work independently but can be composed together in complex GPU applications.

**Sources:** [crates/optix/src/lib.rs:11-39](), [crates/blastoff/src/lib.rs:1-8](), [crates/cudnn/Cargo.toml:4-10]()

## Dependency Architecture

### Specialized Library Dependency Hierarchy

```mermaid
graph TB
    subgraph "Application Layer"
        UserApp["User Application"]
    end
    
    subgraph "Specialized Libraries Layer"
        Optix["optix<br/>Ray Tracing"]
        GpuRand["gpu_rand<br/>RNG"]
        Blastoff["blastoff<br/>cuBLAS wrapper"]
        CuDNN["cudnn<br/>Deep Learning"]
    end
    
    subgraph "Runtime Layer"
        Cust["cust<br/>Safe CUDA API"]
        CustRaw["cust_raw<br/>FFI bindings"]
    end
    
    subgraph "External Libraries"
        OptixSys["optix-sys<br/>OptiX FFI"]
        CuDNNSys["cudnn-sys<br/>cuDNN FFI"]
        CuBLASLib["libcublas.so"]
        OptixLib["liboptix.so"]
    end
    
    UserApp --> Optix
    UserApp --> GpuRand
    UserApp --> Blastoff
    UserApp --> CuDNN
    
    Optix --> Cust
    Optix --> OptixSys
    Blastoff --> Cust
    Blastoff --> CustRaw
    CuDNN --> Cust
    CuDNN --> CuDNNSys
    
    OptixSys --> OptixLib
    CustRaw --> CuBLASLib
    CuDNNSys --> CuBLASLib
```

The dependency architecture shows clear separation of concerns. `optix` and `blastoff` use `cust` for high-level memory and stream management, while directly accessing raw FFI for library-specific operations. `cudnn` maps its internal `CudnnError` variants to `cudnn_sys` status codes [crates/cudnn/src/error.rs:71-102]().

**Sources:** [crates/optix/src/lib.rs:68-70](), [crates/blastoff/src/lib.rs:13-16](), [crates/cudnn/Cargo.toml:7-11](), [crates/cudnn/src/error.rs:121-127]()

## Library Integration Patterns

### Host-Side Integration: blastoff cuBLAS Example

The `blastoff` library demonstrates typical host-side integration with CUDA libraries. It provides a `CublasContext` that manages cuBLAS internal state [crates/blastoff/src/context.rs:75-77]().

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Blastoff as "blastoff::CublasContext"
    participant Cust as "cust::Stream"
    participant CuBLAS as "cublas_sys<br/>(cuBLAS Library)"
    
    App->>Blastoff: CublasContext::new()
    Blastoff->>CuBLAS: cublasCreate()
    CuBLAS-->>Blastoff: cublasHandle_t
    
    App->>Blastoff: gemm(stream, ...)
    Blastoff->>Blastoff: with_stream(stream, func)
    Blastoff->>CuBLAS: cublasSetStream()
    Blastoff->>CuBLAS: cublasSgemm()
    
    App->>Cust: stream.synchronize()
```

This pattern is implemented in `CublasContext::new` [crates/blastoff/src/context.rs:92-105]() and the `with_stream` helper [crates/blastoff/src/context.rs:141-158](), which ensures the cuBLAS handle is bound to the correct `cust::Stream` during operation.

**Sources:** [crates/blastoff/src/context.rs:75-105](), [crates/blastoff/src/context.rs:141-158](), [crates/blastoff/src/level1.rs:45-55]()

## OptiX Ray Tracing Library

The `optix` crate provides Rust bindings to NVIDIA's OptiX ray tracing engine. It manages hardware-accelerated acceleration structures and ray-tracing pipelines.

### OptiX Acceleration Structures

The `Accel` struct wraps the storage and handle for acceleration structures [crates/optix/src/acceleration.rs:82-86](). It provides a high-level `build` method that handles memory allocation for temporary and output buffers [crates/optix/src/acceleration.rs:150-181]().

```mermaid
graph TB
    subgraph "OptiX Context"
        DeviceContext["optix::DeviceContext"]
    end
    
    subgraph "Pipeline Management"
        Pipeline["optix::Pipeline"]
        Module["optix::Module"]
    end
    
    subgraph "Acceleration"
        Accel["optix::Accel"]
        BuildInput["optix::BuildInput"]
    end
    
    DeviceContext --> Pipeline
    Pipeline --> Module
    Accel --> BuildInput
```

**Sources:** [crates/optix/src/acceleration.rs:82-86](), [crates/optix/src/acceleration.rs:150-181](), [crates/optix/src/pipeline.rs:8-10](), [crates/optix/src/context.rs:58-60]()

## cuDNN Deep Learning Library

The `cudnn` crate provides Rust bindings to NVIDIA's cuDNN library. It encapsulates library statuses in the `CudnnError` enum [crates/cudnn/src/error.rs:9-67]().

### cuDNN Error Handling

The library maps raw `cudnnStatus_t` values to idiomatic Rust `Result` types using the `IntoResult` trait [crates/cudnn/src/error.rs:117-127]().

**Sources:** [crates/cudnn/src/error.rs:9-67](), [crates/cudnn/src/error.rs:117-152]()

## Usage Patterns and Best Practices

### Pattern 1: Context Initialization

Specialized libraries require a context that wraps a raw CUDA library handle.
- `CublasContext` wraps `cublasHandle_t` [crates/blastoff/src/context.rs:75-77]().
- `DeviceContext` wraps `OptixDeviceContext` [crates/optix/src/context.rs:58-60]().

### Pattern 2: Scalar and Vector Operations

The `blastoff` library categorizes operations into levels (matching BLAS). Level 1 operations include vector scaling (`scal`) and dot products [crates/blastoff/src/raw/level1.rs:8-96]().

```rust
// Example: Scaling a vector using Level 1 BLAS
ctx.scal(&stream, &alpha, &mut x)?;
```

### Pattern 3: Matrix Operations

Level 3 operations, such as General Matrix Multiplication (`gemm`), are exposed via `CublasContext` [crates/blastoff/src/context.rs:72-73]().

**Sources:** [crates/blastoff/src/context.rs:75-77](), [crates/blastoff/src/raw/level1.rs:8-96](), [crates/optix/src/context.rs:58-60]()

## Performance Considerations

1. **Context Reuse**: cuBLAS contexts hold internal memory allocations and synchronize the device on drop. Users should minimize context creation/destruction [crates/blastoff/src/context.rs:48-52]().
2. **Stream Integration**: Operations are executed within specific `cust::Stream` contexts to allow for overlapping computation and data transfer [crates/blastoff/src/context.rs:141-145]().
3. **Math Precision**: `blastoff` allows configuring `MathMode` for precision vs. performance trade-offs, including TF32 Tensor Core acceleration [crates/blastoff/src/context.rs:15-34]().

**Sources:** [crates/blastoff/src/context.rs:15-52](), [crates/blastoff/src/context.rs:141-145]()

## Detailed Child Pages

For more information on specific specialized libraries, see:
- [OptiX Ray Tracing](#9.1) — Detailed guide on `optix` pipelines and acceleration structures.
- [GPU Random Number Generation](#9.2) — Documentation for `gpu_rand` and device-side RNG.
- [cuBLAS Integration](#9.3) — Complete API reference for `blastoff` linear algebra.

---

# Page: OptiX Ray Tracing

# OptiX Ray Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/src/rt/mod.rs](crates/cuda_std/src/rt/mod.rs)
- [crates/optix/examples/denoiser/Cargo.toml](crates/optix/examples/denoiser/Cargo.toml)
- [crates/optix/examples/denoiser/README.md](crates/optix/examples/denoiser/README.md)
- [crates/optix/examples/denoiser/noisy.png](crates/optix/examples/denoiser/noisy.png)
- [crates/optix/examples/denoiser/src/main.rs](crates/optix/examples/denoiser/src/main.rs)
- [crates/optix/examples/path_tracer/kernels/src/material.rs](crates/optix/examples/path_tracer/kernels/src/material.rs)
- [crates/optix/examples/path_tracer/kernels/src/render_kernels.rs](crates/optix/examples/path_tracer/kernels/src/render_kernels.rs)
- [crates/optix/examples/path_tracer/src/cpu/mod.rs](crates/optix/examples/path_tracer/src/cpu/mod.rs)
- [crates/optix/examples/path_tracer/src/cuda/data.rs](crates/optix/examples/path_tracer/src/cuda/data.rs)
- [crates/optix/examples/path_tracer/src/main.rs](crates/optix/examples/path_tracer/src/main.rs)
- [crates/optix/src/acceleration.rs](crates/optix/src/acceleration.rs)
- [crates/optix/src/context.rs](crates/optix/src/context.rs)
- [crates/optix/src/denoiser.rs](crates/optix/src/denoiser.rs)
- [crates/optix/src/error.rs](crates/optix/src/error.rs)
- [crates/optix/src/lib.rs](crates/optix/src/lib.rs)
- [crates/optix/src/pipeline.rs](crates/optix/src/pipeline.rs)
- [crates/optix_device/Cargo.toml](crates/optix_device/Cargo.toml)
- [crates/optix_device/src/hit.rs](crates/optix_device/src/hit.rs)
- [crates/optix_device/src/intersect.rs](crates/optix_device/src/intersect.rs)
- [crates/optix_device/src/lib.rs](crates/optix_device/src/lib.rs)
- [crates/optix_device/src/ray.rs](crates/optix_device/src/ray.rs)
- [crates/optix_device/src/sys.rs](crates/optix_device/src/sys.rs)
- [crates/optix_device/src/trace.rs](crates/optix_device/src/trace.rs)
- [crates/optix_device/src/util.rs](crates/optix_device/src/util.rs)

</details>



## Purpose and Scope

This page documents the `optix` crate, which provides safe Rust bindings to NVIDIA's OptiX ray tracing library for hardware-accelerated ray tracing and AI-powered denoising. The `optix` crate handles host-side OptiX API interactions, including pipeline setup, acceleration structure management, and denoiser configuration. For general CUDA runtime operations like memory management and kernel launching, see [Host-Side Programming](#6). For device-side kernel development, see [Device-Side Programming](#5).

Sources: [crates/optix/src/lib.rs:1-44](), [crates/optix_device/Cargo.toml:1-16]()

## Architecture Overview

The OptiX integration consists of multiple layers that bridge Rust code to NVIDIA's OptiX library:

### Layer Structure

```mermaid
graph TB
    UserCode["User Application"]
    OptixCrate["optix crate<br/>Safe Rust wrappers"]
    OptixSys["optix-sys crate<br/>Raw FFI bindings"]
    OptixLib["NVIDIA OptiX SDK<br/>C/C++ library"]
    
    CustCrate["cust crate<br/>CUDA runtime"]
    CustRaw["cust_raw crate<br/>CUDA Driver API"]
    
    DeviceCode["Device Code<br/>optix_device"]
    CudaStd["cuda_std<br/>GPU stdlib"]
    
    UserCode --> OptixCrate
    UserCode --> CustCrate
    UserCode --> DeviceCode
    
    OptixCrate --> OptixSys
    OptixCrate --> CustCrate
    
    CustCrate --> CustRaw
    
    OptixSys --> OptixLib
    CustRaw --> OptixLib
    
    DeviceCode --> CudaStd
    
    OptixLib -.->|loads| DeviceCode
```

**Diagram: OptiX Crate Architecture**

The architecture separates concerns into three primary areas:

1. **Host-Side OptiX API**: The `optix` crate provides safe wrappers around `optix-sys` FFI bindings.
2. **CUDA Integration**: Relies on `cust` for memory management, streams, and module loading [crates/optix/src/lib.rs:68-71]().
3. **Device-Side Code**: Uses `optix_device` for GPU ray tracing kernels, compiled via `cuda_std` [crates/optix_device/src/lib.rs:17-18]().

Sources: [crates/optix/src/lib.rs:68-71](), [crates/optix_device/src/lib.rs:1-18]()

### Host-Device Entity Mapping

```mermaid
graph LR
    subgraph "Host Space (optix crate)"
        H_Ctx["DeviceContext"]
        H_Pipe["Pipeline"]
        H_Accel["Accel"]
        H_Denoiser["Denoiser"]
    end

    subgraph "Device Space (optix_device crate)"
        D_Trace["trace_n()"]
        D_Ray["ray_world_origin()"]
        D_Hit["hit_kind()"]
        D_Payload["set_payload()"]
    end

    H_Ctx -- "Manages" --> H_Pipe
    H_Pipe -- "Launches" --> D_Trace
    H_Accel -- "Traversed by" --> D_Trace
    D_Trace -- "Populates" --> D_Payload
```

**Diagram: Host-Device Code Entity Space**

Sources: [crates/optix/src/context.rs:58-60](), [crates/optix/src/pipeline.rs:8-10](), [crates/optix_device/src/sys.rs:74-160](), [crates/optix_device/src/lib.rs:26-40]()

## Core Host-Side Components

### Device Context and Pipeline
The `DeviceContext` is the root object for managing OptiX state on a specific CUDA device [crates/optix/src/context.rs:58-60](). It is created from a `cust` `ContextHandle` [crates/optix/src/context.rs:73-79](). The `Pipeline` encapsulates the full ray tracing state, including compiled modules and program groups [crates/optix/src/pipeline.rs:8-10]().

### Acceleration Structures
The `Accel` struct manages the storage and handles for Bounding Volume Hierarchies (BVH) [crates/optix/src/acceleration.rs:82-86](). It provides a high-level `build` method that handles memory allocation, temporary buffer management, and optional compaction [crates/optix/src/acceleration.rs:150-181]().

| Method | Description |
|--------|-------------|
| `Accel::build` | Builds a GAS or IAS from inputs [crates/optix/src/acceleration.rs:150-156]() |
| `Accel::handle` | Returns a `TraversableHandle` for use in device-side `trace` [crates/optix/src/acceleration.rs:88-93]() |
| `accel_compute_memory_usage` | Queries required memory for a build [crates/optix/src/acceleration.rs:157-157]() |

### AI Denoiser
The `Denoiser` provides GPU-accelerated image denoising using OptiX AI models [crates/optix/src/denoiser.rs:114-121](). It supports various models including LDR, HDR, and Temporal [crates/optix/src/denoiser.rs:33-42]().

Sources: [crates/optix/src/context.rs:58-98](), [crates/optix/src/acceleration.rs:82-204](), [crates/optix/src/denoiser.rs:1-121]()

## Device-Side Programming Model

The `optix_device` crate provides the API for writing ray tracing programs (RayGen, Miss, ClosestHit, etc.) in Rust.

### Program Intrinsic Mapping

```mermaid
graph TD
    subgraph "Rust Device Function"
        R_Idx["get_launch_index()"]
        R_Trace["trace_1()"]
        R_Origin["ray_world_origin()"]
    end

    subgraph "PTX / OptiX Intrinsics"
        P_Idx["_optix_get_launch_index_x"]
        P_Trace["_optix_trace_typed_32"]
        P_Origin["_optix_get_world_ray_origin_x"]
    end

    R_Idx -- "asm! call" --> P_Idx
    R_Trace -- "asm! call" --> P_Trace
    R_Origin -- "asm! call" --> P_Origin
```

**Diagram: Mapping Rust Device Functions to OptiX Intrinsics**

### Ray Traversal and Payloads
Rays are cast using the `trace` functions, which are generated via macros to support varying numbers of payload registers (up to 32) [crates/optix_device/src/sys.rs:74-160](). Payloads are used to pass data between the RayGen program and hit/miss programs [crates/optix_device/src/sys.rs:10-39]().

```rust
// Example of payload access in device code
unsafe {
    let p0 = get_payload(0); // [crates/optix_device/src/sys.rs:58-65]
    set_payload(0, p0 + 1);  // [crates/optix_device/src/sys.rs:25-32]
}
```

### Hit Information
During intersection or hit programs, the device can query information about the hit:
- `hit_kind()`: Returns whether the hit was a triangle or custom primitive [crates/optix_device/src/hit.rs:68-70]().
- `triangle_barycentrics()`: Returns the UV coordinates on a triangle [crates/optix_device/src/hit.rs:107-118]().
- `is_back_face_hit()`: Determines if the ray hit the rear of the surface [crates/optix_device/src/hit.rs:73-80]().

Sources: [crates/optix_device/src/sys.rs:10-160](), [crates/optix_device/src/hit.rs:1-118](), [crates/optix_device/src/lib.rs:26-56]()

## Data Flow: Host to Device Launch

The following diagram illustrates the lifecycle of a ray tracing launch, from host-side preparation to device-side execution.

```mermaid
sequenceDiagram
    participant Host as "Host (optix)"
    participant Mem as "CUDA Memory (cust)"
    participant GPU as "GPU (optix_device)"

    Host->>Mem: Allocate LaunchParams [crates/optix/src/lib.rs:168-171]
    Host->>Mem: Build Accel Structure [crates/optix/src/acceleration.rs:150-156]
    Host->>Host: Create SBT (Shader Binding Table) [crates/optix/src/lib.rs:172-172]
    Host->>GPU: optix::launch(pipeline, stream, params, sbt) [crates/optix/src/lib.rs:168-175]
    
    Note over GPU: RayGen Program Starts
    GPU->>GPU: get_launch_index() [crates/optix_device/src/lib.rs:28-40]
    GPU->>GPU: trace_n(accel_handle, ...) [crates/optix_device/src/sys.rs:80-95]
    
    Note over GPU: Traversal / Hit / Miss
    GPU->>GPU: set_payload() [crates/optix_device/src/sys.rs:25-32]
    
    Note over GPU: RayGen Resumes
    GPU->>Mem: Write result to Output Buffer
```

**Diagram: OptiX Launch Data Flow**

Sources: [crates/optix/src/lib.rs:122-175](), [crates/optix/src/acceleration.rs:150-181](), [crates/optix_device/src/lib.rs:26-40](), [crates/optix_device/src/sys.rs:74-160]()

## Error Handling
The `optix` crate maps raw `OptixResult` codes to a structured `OptixError` enum [crates/optix/src/error.rs:11-51](). Errors include pipeline link failures, invalid PTX, and CUDA-related issues [crates/optix/src/error.rs:25-32](). The `optix_call!` macro is used internally to ensure the library is initialized before any FFI call is made [crates/optix/src/lib.rs:112-120]().

Sources: [crates/optix/src/error.rs:1-150](), [crates/optix/src/lib.rs:108-120]()

---

# Page: GPU Random Number Generation

# GPU Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/src/atomic.rs](crates/cuda_std/src/atomic.rs)
- [crates/cuda_std/src/atomic/intrinsics.rs](crates/cuda_std/src/atomic/intrinsics.rs)
- [crates/cuda_std/src/atomic/mid.rs](crates/cuda_std/src/atomic/mid.rs)
- [crates/cuda_std/src/lib.rs](crates/cuda_std/src/lib.rs)
- [crates/cuda_std/src/thread.rs](crates/cuda_std/src/thread.rs)
- [crates/gpu_rand/src/gpurng.rs](crates/gpu_rand/src/gpurng.rs)
- [crates/gpu_rand/src/lib.rs](crates/gpu_rand/src/lib.rs)
- [crates/gpu_rand/src/xoroshiro/xoroshiro128plus.rs](crates/gpu_rand/src/xoroshiro/xoroshiro128plus.rs)
- [crates/gpu_rand/src/xoroshiro/xoroshiro128plusplus.rs](crates/gpu_rand/src/xoroshiro/xoroshiro128plusplus.rs)
- [crates/gpu_rand/src/xoroshiro/xoroshiro128starstar.rs](crates/gpu_rand/src/xoroshiro/xoroshiro128starstar.rs)
- [crates/gpu_rand/src/xoroshiro/xoshiro128plus.rs](crates/gpu_rand/src/xoroshiro/xoshiro128plus.rs)
- [crates/gpu_rand/src/xoroshiro/xoshiro128plusplus.rs](crates/gpu_rand/src/xoroshiro/xoshiro128plusplus.rs)
- [crates/gpu_rand/src/xoroshiro/xoshiro128starstar.rs](crates/gpu_rand/src/xoroshiro/xoshiro128starstar.rs)
- [crates/gpu_rand/src/xoroshiro/xoshiro256plus.rs](crates/gpu_rand/src/xoroshiro/xoshiro256plus.rs)
- [crates/gpu_rand/src/xoroshiro/xoshiro256plusplus.rs](crates/gpu_rand/src/xoroshiro/xoshiro256plusplus.rs)
- [crates/gpu_rand/src/xoroshiro/xoshiro256starstar.rs](crates/gpu_rand/src/xoroshiro/xoshiro256starstar.rs)
- [crates/gpu_rand/src/xoroshiro/xoshiro512plus.rs](crates/gpu_rand/src/xoroshiro/xoshiro512plus.rs)
- [crates/gpu_rand/src/xoroshiro/xoshiro512plusplus.rs](crates/gpu_rand/src/xoroshiro/xoshiro512plusplus.rs)

</details>



## Purpose and Scope

This document describes the `gpu_rand` crate, the Rust-CUDA Project's equivalent to NVIDIA's cuRAND library. The crate provides GPU-centric random number generators (RNGs) specifically optimized for device-side execution using PTX assembly and the `xoroshiro` family of algorithms. It is designed to be compatible with both host (CPU) and device (GPU) code, allowing for shared random states across execution contexts.

Sources: [crates/gpu_rand/src/lib.rs:1-7]()

---

## Overview

The `gpu_rand` crate reimplements and extends common RNG algorithms because the standard cuRAND library does not interoperate with the CUDA Driver API used by `cust`. It leverages the `rand_core` ecosystem while ensuring all internal state structures are safe for GPU memory transfers.

### Supported Algorithms

The crate implements a wide variety of generators from the `xoshiro` and `xoroshiro` families, providing both 32-bit and 64-bit outputs:

| Output Width | Algorithms Implemented |
| :--- | :--- |
| **32-bit** | `Xoroshiro64**`, `Xoroshiro64*`, `Xoroshiro128+`, `Xoroshiro128++`, `Xoroshiro128**` |
| **64-bit** | `Xoroshiro128+`, `Xoroshiro128++`, `Xoroshiro128**`, `Xoshiro256+`, `Xoshiro256++`, `Xoshiro256**`, `Xoshiro512+`, `Xoshiro512++`, `Xoshiro512**`, `SplitMix64` |

A default 64-bit generator is provided (currently `Xoroshiro128**`), which is sufficient for most general-purpose applications.

Sources: [crates/gpu_rand/src/lib.rs:13-38]()

---

## Architecture and Implementation

### Core Traits and Compatibility
The crate integrates with the broader Rust ecosystem by implementing `RngCore` and `SeedableRng`. On non-CUDA targets, RNG states derive `cust_core::DeviceCopy`, allowing them to be stored in `DeviceBuffer` or `DeviceBox` for transfer to the GPU.

```mermaid
graph TD
    subgraph "Trait Space"
        RngCore["RngCore (rand_core)"]
        SeedableRng["SeedableRng (rand_core)"]
        DeviceCopy["DeviceCopy (cust_core)"]
    end

    subgraph "Entity Space: gpu_rand"
        Xoshiro256SS["struct Xoshiro256StarStar"]
        Xoshiro256P["struct Xoshiro256Plus"]
        Xoshiro512P["struct Xoshiro512Plus"]
        DefaultGen["type DefaultGpuRng"]
    end

    Xoshiro256SS -.->|implements| RngCore
    Xoshiro256SS -.->|implements| SeedableRng
    Xoshiro256SS -.->|implements| DeviceCopy
    
    Xoshiro256P -.->|implements| RngCore
    Xoshiro512P -.->|implements| RngCore
    
    DefaultGen --- Xoshiro256SS
```
**Relationship between RNG Implementations and Core Traits**

Sources: [crates/gpu_rand/src/xoroshiro/xoshiro256starstar.rs:13-18](), [crates/gpu_rand/src/xoroshiro/xoshiro256plus.rs:14-19](), [crates/gpu_rand/src/xoroshiro/xoshiro512plus.rs:16-21](), [crates/gpu_rand/src/lib.rs:48-49]()

### Seeding and Parallel Independence
To ensure statistical independence across thousands of GPU threads, the crate provides "jump" functions. These functions advance the RNG state by a massive number of steps (e.g., $2^{128}$), effectively creating non-overlapping subsequences for parallel computation.

| Method | Advancement (Steps) | Use Case |
| :--- | :--- | :--- |
| `jump()` | $2^{128}$ (for 256-bit) | Independent threads in a kernel |
| `long_jump()` | $2^{192}$ (for 256-bit) | Independent blocks or grid launches |
| `initialize_states()` | Varies | Batch initialization of RNG states on the host |

Sources: [crates/gpu_rand/src/xoroshiro/xoshiro256starstar.rs:21-65](), [crates/gpu_rand/src/xoroshiro/xoshiro128plus.rs:22-47]()

---

## Device-Side Execution

When executing inside a kernel, `gpu_rand` interacts with `cuda_std` primitives to manage state.

### Thread-Safe State Management
Because GPU threads execute in parallel, each thread must manage its own instance of an RNG struct. Typically, a kernel will load a state from a global `DeviceSlice`, perform operations, and store the updated state back.

```mermaid
graph LR
    subgraph "Global Memory"
        States["[Xoshiro256StarStar; N]"]
    end

    subgraph "Kernel Execution (Thread i)"
        TID["cuda_std::thread::thread_idx_x()"]
        Load["Load State[i]"]
        Next["rng.next_u64()"]
        Compute["Logic using Random Value"]
        Store["Store State[i]"]
    end

    States -->|Read| Load
    TID -->|Index| Load
    Load --> Next
    Next --> Compute
    Compute --> Store
    Store -->|Write| States
```
**Data Flow for Per-Thread RNG in a GPU Kernel**

Sources: [crates/cuda_std/src/thread.rs:102-105](), [crates/gpu_rand/src/xoroshiro/xoshiro256starstar.rs:104-108]()

### PTX and Atomics
While the RNGs themselves are deterministic and do not require synchronization, the surrounding `cuda_std` infrastructure provides atomic primitives for cases where multiple threads might update a shared seed or counter. These map directly to PTX instructions like `atom.gpu.inc` or `fence.sc.gl`.

Sources: [crates/cuda_std/src/atomic/intrinsics.rs:211-228](), [crates/cuda_std/src/atomic/mid.rs:15-31]()

---

## Technical Implementation Details

### Bit Manipulation Macros
The crate uses internal macros to implement the core xoroshiro logic efficiently. For example, `impl_xoshiro_u64!` and `starstar_u64!` handle the bitwise rotations and shifts required by the algorithms.

### Memory Layout
All RNG structs use `#[repr(C)]` to ensure a stable memory layout between the Rust host and the NVPTX device. This is critical for `DeviceCopy` compatibility.

```rust
#[repr(C)]
pub struct Xoshiro256StarStar {
    s: [u64; 4], // 256 bits of state
}
```

Sources: [crates/gpu_rand/src/xoroshiro/xoshiro256starstar.rs:15-18](), [crates/gpu_rand/src/xoroshiro/xoshiro128plus.rs:17-19]()

### Host-Side Initialization
The `initialize_states` function (available only on `not(target_os = "cuda")`) allows the host to pre-calculate a vector of independent RNG states. This avoids the overhead of performing expensive "jumps" inside the GPU kernel.

Sources: [crates/gpu_rand/src/xoroshiro/xoshiro256starstar.rs:70-73](), [crates/gpu_rand/src/xoroshiro/xoshiro128plus.rs:44-47]()

---

# Page: cuBLAS Integration

# cuBLAS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [crates/blastoff/src/context.rs](crates/blastoff/src/context.rs)
- [crates/blastoff/src/error.rs](crates/blastoff/src/error.rs)
- [crates/blastoff/src/level1.rs](crates/blastoff/src/level1.rs)
- [crates/blastoff/src/level3.rs](crates/blastoff/src/level3.rs)
- [crates/blastoff/src/lib.rs](crates/blastoff/src/lib.rs)
- [crates/blastoff/src/raw/level1.rs](crates/blastoff/src/raw/level1.rs)
- [crates/blastoff/src/raw/level3.rs](crates/blastoff/src/raw/level3.rs)
- [crates/blastoff/src/raw/mod.rs](crates/blastoff/src/raw/mod.rs)
- [katex-header.html](katex-header.html)

</details>



## Purpose and Scope

This document describes how the Rust-CUDA project integrates with NVIDIA's cuBLAS library for GPU-accelerated linear algebra operations. The integration is provided through the `blastoff` crate, which wraps cuBLAS functionality with safe Rust abstractions that work seamlessly with the `cust` memory management system. `blastoff` provides high-level bindings for BLAS (Basic Linear Algebra Subroutines) including scalar, vector, and matrix-based operations.

Sources: [crates/blastoff/src/lib.rs:1-8](), [crates/blastoff/src/context.rs:56-73]()

## Architecture Overview

The cuBLAS integration consists of three layers that bridge Rust code to NVIDIA's optimized linear algebra routines:

```mermaid
graph TB
    UserCode["User Application"]
    Blastoff["blastoff crate<br/>High-level cuBLAS wrapper"]
    Cust["cust crate<br/>Memory types and streams"]
    CustRaw["cust_raw crate<br/>cublas_sys module"]
    CuBLAS["NVIDIA cuBLAS Library<br/>libcublas.so"]
    
    UserCode -->|"CublasContext::new()"| Blastoff
    UserCode -->|"GpuBuffer, Stream"| Cust
    Blastoff -->|"cublasSgemm, etc."| CustRaw
    Blastoff -->|"GpuBuffer, GpuBox"| Cust
    Cust -->|"DevicePointer"| CustRaw
    CustRaw -->|"FFI bindings"| CuBLAS
    
    subgraph "Safe Abstractions"
        Blastoff
        Cust
    end
    
    subgraph "FFI Layer"
        CustRaw
    end
```

**Diagram: cuBLAS Integration Architecture**

The `cust_raw` crate provides low-level FFI bindings to cuBLAS through the `cublas_sys` module [crates/blastoff/src/lib.rs:13-13](). `blastoff` provides a type-safe interface that integrates with `cust`'s memory management [crates/blastoff/src/level1.rs:9-10]() and stream model [crates/blastoff/src/context.rs:141-145]().

Sources: [crates/blastoff/src/lib.rs:13-22](), [crates/blastoff/src/context.rs:6-8](), [crates/blastoff/src/level1.rs:9-10]()

## Type System and Datatypes

`blastoff` uses traits to map Rust types to cuBLAS datatypes. The `BlasDatatype` trait defines the mapping to `cudaDataType` [crates/blastoff/src/lib.rs:38-43]().

| Rust Type | `cudaDataType` | cuBLAS Category |
|-----------|----------------|-----------------|
| `f32` | `CUDA_R_32F` | Real Single [crates/blastoff/src/lib.rs:45-50]() |
| `f64` | `CUDA_R_64F` | Real Double [crates/blastoff/src/lib.rs:52-57]() |
| `Complex32` | `CUDA_C_32F` | Complex Single [crates/blastoff/src/lib.rs:59-64]() |
| `Complex64` | `CUDA_C_64F` | Complex Double [crates/blastoff/src/lib.rs:66-71]() |
| `half::f16` | (Optional) | Half Precision [crates/blastoff/src/lib.rs:28-32]() |

The `GemmDatatype` trait is specifically used for matrix multiplication operations [crates/blastoff/src/lib.rs:24-36]().

Sources: [crates/blastoff/src/lib.rs:24-71]()

## CublasContext Management

The `CublasContext` structure is the central entity for cuBLAS operations. It manages the underlying `cublasHandle_t` [crates/blastoff/src/context.rs:75-77]().

```mermaid
graph LR
    subgraph "Context Management"
        New["CublasContext::new()"]
        SetPtr["cublasSetPointerMode<br/>CUBLAS_POINTER_MODE_DEVICE"]
        Handle["cublasHandle_t"]
        DropCtx["CublasContext::drop()"]
    end
    
    New -->|"Calls"| Handle
    Handle -->|"Configures"| SetPtr
    Handle -->|"Cleanup"| DropCtx
```

**Diagram: CublasContext Lifecycle**

- **Creation**: `CublasContext::new()` initializes the library and sets the pointer mode to `DEVICE`, meaning scalars like alpha/beta are expected to reside in GPU memory [crates/blastoff/src/context.rs:92-105]().
- **Thread Safety**: Contexts should be created per-thread [crates/blastoff/src/context.rs:38-41]().
- **Cleanup**: Dropping a context synchronizes the device and frees internal allocations [crates/blastoff/src/context.rs:48-52](). Explicit destruction is available via `CublasContext::drop()` [crates/blastoff/src/context.rs:108-123]().

Sources: [crates/blastoff/src/context.rs:36-123]()

## Level 1 Operations (Vector/Scalar)

Level 1 operations involve vector and scalar manipulations. These are implemented via the `Level1` trait [crates/blastoff/src/raw/level1.rs:8-96]().

### Common Methods
- **`amin` / `amax`**: Finds the index (1-based) of the smallest/largest element by absolute value [crates/blastoff/src/level1.rs:57-151]().
- **`axpy`**: Computes $\alpha \boldsymbol{x} + \boldsymbol{y}$ [crates/blastoff/src/level1.rs:158-223]().
- **`scal`**: Scales a vector by a scalar [crates/blastoff/src/level1.rs:69-69]().

### Strided Access
Most operations support strided access via `_strided` variants (e.g., `axpy_strided`), allowing operations on non-contiguous memory layouts [crates/blastoff/src/level1.rs:158-183]().

Sources: [crates/blastoff/src/level1.rs:27-223](), [crates/blastoff/src/raw/level1.rs:8-96]()

## Level 3 Operations (Matrix-Matrix)

Level 3 operations involve matrix-matrix computations, primarily General Matrix Multiplication (GEMM).

```mermaid
graph TD
    subgraph "GEMM Data Flow"
        A["Matrix A<br/>GpuBuffer"]
        B["Matrix B<br/>GpuBuffer"]
        C["Matrix C<br/>GpuBuffer"]
        Alpha["Alpha<br/>GpuBox"]
        Beta["Beta<br/>GpuBox"]
        
        Check["check_gemm()<br/>Validation"]
        WithStream["with_stream()"]
        RawGemm["GemmOps::gemm()"]
        
        A & B & C & Alpha & Beta --> Check
        Check --> WithStream
        WithStream --> RawGemm
    end
```

**Diagram: GEMM Operation Logic**

### Matrix Layout and Transposition
`blastoff` provides the `MatrixOp` enum to specify if matrices should be transposed or conjugate-transposed before the operation [crates/blastoff/src/lib.rs:97-105]().

- **`MatrixOp::None`**: `CUBLAS_OP_N`
- **`MatrixOp::Transpose`**: `CUBLAS_OP_T`
- **`MatrixOp::ConjugateTranspose`**: `CUBLAS_OP_C`

Sources: [crates/blastoff/src/lib.rs:97-116](), [crates/blastoff/src/level3.rs:13-131]()

### GEMM Implementation
The `gemm` method validates buffer lengths and leading dimensions [crates/blastoff/src/level3.rs:13-66]() before dispatching to the type-specific raw FFI call [crates/blastoff/src/level3.rs:113-129]().

Sources: [crates/blastoff/src/level3.rs:68-132](), [crates/blastoff/src/raw/level3.rs:8-25]()

## Stream Integration

`blastoff` integrates with `cust::stream::Stream` for asynchronous execution. The `with_stream` method sets the active stream for the cuBLAS handle before executing a closure [crates/blastoff/src/context.rs:141-155]().

```rust
pub fn with_stream<T, F: FnOnce(&mut Self) -> Result<T>>(
    &mut self,
    stream: &Stream,
    func: F,
) -> Result<T> {
    // ... sets cublasSetStream ...
    let res = func(self)?;
    // ... resets stream to NULL ...
    Ok(res)
}
```

Sources: [crates/blastoff/src/context.rs:139-158]()

## Error Handling

`blastoff` maps `cublasStatus_t` codes to a specialized `CublasError` enum [crates/blastoff/src/error.rs:11-21]().

| `CublasError` | `cublasStatus_t` |
|---------------|------------------|
| `NotInitialized` | `CUBLAS_STATUS_NOT_INITIALIZED` [crates/blastoff/src/error.rs:46-46]() |
| `AllocFailed` | `CUBLAS_STATUS_ALLOC_FAILED` [crates/blastoff/src/error.rs:47-47]() |
| `InvalidValue` | `CUBLAS_STATUS_INVALID_VALUE` [crates/blastoff/src/error.rs:48-48]() |
| `ExecutionFailed` | `CUBLAS_STATUS_EXECUTION_FAILED` [crates/blastoff/src/error.rs:51-51]() |

The crate provides a unified `Error` type that can wrap either `CublasError` or `CudaError` [crates/blastoff/src/error.rs:79-82]().

Sources: [crates/blastoff/src/error.rs:11-112]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp)
- [crates/rustc_codegen_nvvm/src/builder.rs](crates/rustc_codegen_nvvm/src/builder.rs)
- [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs](crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs)
- [crates/rustc_codegen_nvvm/src/intrinsic.rs](crates/rustc_codegen_nvvm/src/intrinsic.rs)
- [crates/rustc_codegen_nvvm/src/llvm.rs](crates/rustc_codegen_nvvm/src/llvm.rs)
- [guide/src/SUMMARY.md](guide/src/SUMMARY.md)
- [guide/src/cuda/gpu_computing.md](guide/src/cuda/gpu_computing.md)
- [guide/src/faq.md](guide/src/faq.md)
- [guide/src/guide/kernel_abi.md](guide/src/guide/kernel_abi.md)
- [guide/src/nvvm/README.md](guide/src/nvvm/README.md)
- [guide/src/nvvm/backends.md](guide/src/nvvm/backends.md)
- [guide/src/nvvm/debugging.md](guide/src/nvvm/debugging.md)
- [guide/src/nvvm/nvvm.md](guide/src/nvvm/nvvm.md)
- [guide/src/nvvm/ptxgen.md](guide/src/nvvm/ptxgen.md)
- [guide/src/nvvm/types.md](guide/src/nvvm/types.md)

</details>



This page covers complex internal mechanisms of the Rust-CUDA compiler backend intended for advanced users and contributors. Topics include the LLVM 7 FFI wrapper layer, CUDA address space handling, 128-bit integer emulation, intrinsic translation, and the linking pipeline. For an overview of the compiler backend architecture, see [Backend Architecture](#3.1). For information about using the compiler to build kernels, see [CudaBuilder API](#4.1).

## LLVM 7 FFI Wrapper Layer

The Rust-CUDA backend uses LLVM 7 (the version required by NVIDIA's libnvvm) through a custom C++ wrapper that bridges Rust FFI to the LLVM C++ API. The wrapper is necessary because LLVM 7 predates many modern LLVM C API features and requires specialized handling for typed pointers and fast-math flags.

### Code Entity Mapping: FFI Bridge

The following diagram maps the high-level FFI interaction between the Rust `Builder` and the underlying C++ `RustWrapper`.

```mermaid
graph TB
    subgraph "Rust Layer (crates/rustc_codegen_nvvm/src/)"
        Builder["Builder<'a, 'll, 'tcx><br/>builder.rs"]
        CodegenCx["CodegenCx<'ll, 'tcx><br/>context.rs"]
        LLVM_Mod["llvm.rs (FFI Definitions)"]
    end
    
    subgraph "FFI Boundary"
        RustFFI["extern C functions<br/>llvm.rs:690-1500"]
        WrapperFns["LLVMRust* functions<br/>RustWrapper.cpp"]
    end
    
    subgraph "C++ LLVM 7 Layer (rustc_llvm_wrapper/)"
        IRBuilder["llvm::IRBuilder"]
        Module["llvm::Module"]
        Context["llvm::Context"]
        Function["llvm::Function"]
    end
    
    Builder -->|"uses"| LLVM_Mod
    CodegenCx -->|"uses"| LLVM_Mod
    LLVM_Mod -.->|"calls"| WrapperFns
    
    WrapperFns -->|"LLVMRustSetFastMath"| IRBuilder
    WrapperFns -->|"LLVMRustBuildMemCpy"| IRBuilder
    WrapperFns -->|"LLVMRustGetFunctionType"| Function
```

**Key RustWrapper Functions**

| Function | Purpose | Location |
|----------|---------|----------|
| `LLVMRustGetFunctionType` | Retrieves the LLVM FunctionType from a Value | [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:71-74]() |
| `LLVMRustSetFastMath` | Enables fast-math flags on an instruction | [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:91-97]() |
| `LLVMRustBuildMemCpy` | Emits an LLVM memcpy with alignment | [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:112-128]() |
| `LLVMRustContextCreate` | Creates an LLVM context with name discarding | [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:190-195]() |

The wrapper handles LLVM 7 quirks like typed pointers. For example, when casting pointers, the backend must emit `addrspacecast` when address spaces differ.

**Sources:** [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:1-220](), [crates/rustc_codegen_nvvm/src/llvm.rs:1-1500](), [crates/rustc_codegen_nvvm/src/builder.rs:44-55]()

## CUDA Address Spaces

CUDA uses multiple address spaces for different memory types. The compiler must correctly annotate pointers and allocations with the appropriate address space.

### Address Space Mapping

| AddressSpace | NVVM AS | Memory Type | Characteristics |
|--------------|---------|-------------|-----------------|
| `AddressSpace::ZERO` | 0 | Generic/Local | Default, automatic variables |
| `AddressSpace(1)` | 1 | Global | Off-chip DRAM, large, slow |
| `AddressSpace(3)` | 3 | Shared | On-chip SRAM, block-local, fast |
| `AddressSpace(4)` | 4 | Constant | Read-only, cached, 64KB limit |

The `CodegenCx` selects the appropriate address space for statics based on mutability and attributes. For details, see [Address Spaces](#10.2).

**Sources:** [crates/rustc_codegen_nvvm/src/builder.rs:6-12](), [guide/src/guide/kernel_abi.md:133-138]()

## i128 Emulation on LLVM 7

LLVM 7 lacks native support for 128-bit integer operations. The backend emulates `i128` using vector types (`<2 x i64>`) and calls to compiler-builtins.

### Code Entity Mapping: i128 Emulation Flow

This diagram shows how the `Builder` dispatches `i128` operations to the emulation layer.

```mermaid
graph TB
    subgraph "Builder Dispatch"
        Imath["imath_builder_methods!<br/>builder.rs:134-148"]
        CheckI128["is_i128 check"]
    end
    
    subgraph "Emulation Logic"
        EmulateAdd["emulate_i128_add<br/>builder.rs"]
        EmulateZeros["emulate_i128_count_zeros<br/>intrinsic.rs:25-50"]
        IntrinsicCall["call_intrinsic<br/>compiler-builtins"]
    end
    
    subgraph "libdevice/compiler-rt"
        Multi3["__nvvm_multi3<br/>(128-bit multiply)"]
        DivTi3["__nvvm_divti3<br/>(128-bit divide)"]
    end
    
    Imath --> CheckI128
    CheckI128 -->|"is i128"| EmulateAdd
    CheckI128 -->|"is i128"| IntrinsicCall
    IntrinsicCall --> Multi3
    IntrinsicCall --> DivTi3
```

### Emulation Examples

**Simple operations** (add, sub, bitwise) use vector operations directly. **Complex operations** (multiplication, division) call compiler-builtins intrinsics like `__nvvm_multi3` or `__nvvm_divti3`.

**128-bit intrinsics** without LLVM 7 equivalents are emulated in `intrinsic.rs` [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]():

```rust
match name {
    sym::ctlz | sym::cttz => {
        // LLVM 7.1 doesn't have llvm.ctlz.i128/llvm.cttz.i128
        let kind = if name == sym::ctlz { CountZerosKind::Leading } else { CountZerosKind::Trailing };
        b.emulate_i128_count_zeros(args[0].immediate(), kind, false)
    }
    sym::bswap => {
        // Emulate by swapping i64 halves and byte-swapping each
        b.emulate_i128_bswap(args[0].immediate())
    }
}
```

**Sources:** [crates/rustc_codegen_nvvm/src/builder.rs:134-148](), [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81](), [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:78-85]()

## Intrinsic Translation System

Rust intrinsics must be translated to NVVM/libdevice equivalents. The backend maintains an `intrinsics_map` populated during context initialization.

### Intrinsic Categories

1.  **Simple Math**: Direct mapping to `__nv_*` functions (e.g., `sqrtf32` → `__nv_sqrtf`) [crates/rustc_codegen_nvvm/src/intrinsic.rs:162-212]().
2.  **Atomic Operations**: Emulated via `atomic_rmw` because LLVM 7 atomic loads are unsupported on GPU [crates/rustc_codegen_nvvm/src/intrinsic.rs:514-524]().
3.  **Saturating Arithmetic**: Manually implemented since LLVM 7 lacks saturating intrinsics [crates/rustc_codegen_nvvm/src/intrinsic.rs:85-160]().

**Sources:** [crates/rustc_codegen_nvvm/src/intrinsic.rs:85-212](), [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:15-152]()

## Inline PTX Assembly

The backend supports Rust's `asm!` macro for inline PTX assembly. This is used for GPU-specific operations not expressible in standard Rust, such as warp-level primitives.

### Assembly Dialect

NVVM accepts PTX assembly in AT&T dialect. The `black_box` intrinsic is implemented using an empty inline assembly string with a memory clobber to prevent optimization [crates/rustc_codegen_nvvm/src/intrinsic.rs:565-597]().

For details, see [Inline Assembly](#10.4).

**Sources:** [crates/rustc_codegen_nvvm/src/intrinsic.rs:565-597](), [crates/rustc_codegen_nvvm/src/builder.rs:1025-1045]()

## Linking and Dead Code Elimination

After codegen, multiple LLVM modules must be linked. This process involves:
1.  **Merging**: Combining CGU modules and `libdevice`.
2.  **Internalization**: Marking non-kernel functions as `InternalLinkage` to enable DCE.
3.  **DCE**: Running Global Dead Code Elimination to reduce PTX size.

For details, see [Linking and Dead Code Elimination](#10.3).

**Sources:** [guide/src/nvvm/nvvm.md:43-58](), [crates/rustc_codegen_nvvm/src/llvm.rs:212-226]()

## Contributing to rust-cuda

Guidelines for contributing include requirements for LLVM 7 compatibility and specific testing procedures for the NVVM backend. For details, see [Contributing to rust-cuda](#10.5).

---

For details on specific subsystems:
- [LLVM Wrapper and FFI](#10.1) — RustWrapper.cpp: bridging Rust to LLVM 7 C++ API
- [Address Spaces](#10.2) — CUDA address space model
- [Linking and Dead Code Elimination](#10.3) — Module merging and optimization
- [Inline Assembly](#10.4) — Using `asm!` for PTX
- [Contributing to rust-cuda](#10.5) — Guidelines for contributors

---

# Page: LLVM Wrapper and FFI

# LLVM Wrapper and FFI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/LLVMWrapper.h](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/LLVMWrapper.h)
- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp)
- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/SuppressLLVMWarnings.h](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/SuppressLLVMWarnings.h)
- [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/rustllvm.h](crates/rustc_codegen_nvvm/rustc_llvm_wrapper/rustllvm.h)
- [crates/rustc_codegen_nvvm/src/builder.rs](crates/rustc_codegen_nvvm/src/builder.rs)
- [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs](crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs)
- [crates/rustc_codegen_nvvm/src/intrinsic.rs](crates/rustc_codegen_nvvm/src/intrinsic.rs)
- [crates/rustc_codegen_nvvm/src/llvm.rs](crates/rustc_codegen_nvvm/src/llvm.rs)

</details>



## Purpose and Scope

This page documents the **LLVM C++ wrapper layer** and **Foreign Function Interface (FFI)** that bridges Rust codegen to LLVM 7 C++ API for NVPTX target code generation. The wrapper exists because:

1. The Rust compiler backend needs to generate LLVM IR for GPU code.
2. LLVM 7 only provides a C++ API (no stable C API for many features used by Rust).
3. Rust FFI requires C-compatible function signatures.
4. NVVM requires specific LLVM 7 bitcode features that newer LLVM versions (used by standard `rustc`) might handle differently.

This document covers the `RustWrapper.cpp` implementation, FFI boundary design, and integration patterns.

**Sources:** [crates/rustc_codegen_nvvm/src/llvm.rs:1-8](), [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:31-36]()

---

## Architecture Overview

### FFI Layer Architecture

The LLVM wrapper implements a three-layer architecture to connect Rust codegen to LLVM 7:

```mermaid
graph TB
    subgraph "Rust Codegen Layer"
        CodegenCx["CodegenCx<br/>(context.rs)"]
        Builder["Builder<br/>(builder.rs)"]
        TypeGen["Type Generation<br/>(ty.rs)"]
        Intrinsics["Intrinsic Handling<br/>(intrinsic.rs)"]
    end
    
    subgraph "Rust FFI Declarations"
        LLVMTypes["Opaque LLVM Types<br/>Type, Value, Context"]
        ExternFns["extern 'C' functions<br/>LLVMRust* declarations"]
    end
    
    subgraph "C++ Wrapper Layer - RustWrapper.cpp"
        TypeFns["Type Functions<br/>LLVMRustGetFunctionType<br/>LLVMRustInsertPrivateGlobal"]
        DebugFns["Debug Info Functions<br/>LLVMRustDIBuilderCreate*"]
        MemFns["Memory Functions<br/>LLVMRustBuildMemCpy/Move/Set"]
        MathFns["Math Functions<br/>LLVMRustSetFastMath<br/>LLVMRustSetAlgebraicMath"]
        UtilFns["Utility Functions<br/>LLVMRustContextCreate<br/>LLVMRustGetLastError"]
    end
    
    subgraph "LLVM 7 C++ API"
        LLVMContext["llvm::LLVMContext"]
        LLVMModule["llvm::Module"]
        LLVMBuilder["llvm::IRBuilder"]
        DIBuilder["llvm::DIBuilder"]
        LLVMTypes2["llvm::Type hierarchy"]
        LLVMInsts["llvm::Instruction classes"]
    end
    
    CodegenCx --> ExternFns
    Builder --> ExternFns
    TypeGen --> ExternFns
    Intrinsics --> ExternFns
    
    ExternFns --> TypeFns
    ExternFns --> DebugFns
    ExternFns --> MemFns
    ExternFns --> MathFns
    ExternFns --> UtilFns
    
    TypeFns --> LLVMTypes2
    DebugFns --> DIBuilder
    MemFns --> LLVMBuilder
    MathFns --> LLVMInsts
    UtilFns --> LLVMModule
    UtilFns --> LLVMContext
```

**Sources:** [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:31-40](), [crates/rustc_codegen_nvvm/src/llvm.rs:1-125]()

---

## RustWrapper.cpp Structure

The wrapper file organizes C++ wrapper functions by functional area to bridge Rust's backend requirements with LLVM's internal C++ classes.

| Function Category | Purpose | Example Functions |
|------------------|---------|------------------|
| **Context/Module** | Lifecycle and configuration | `LLVMRustContextCreate`, `LLVMRustSetNormalizedTarget` |
| **Type/Value Info** | Introspection of LLVM objects | `LLVMRustGetFunctionType`, `LLVMRustGetFunctionReturnType` |
| **Global/Function** | Insertion and retrieval | `LLVMRustInsertPrivateGlobal`, `LLVMRustGetNamedValue`, `LLVMRustGetOrInsertFunction` |
| **Math Flags** | Apply fast-math metadata | `LLVMRustSetFastMath`, `LLVMRustSetAlgebraicMath` |
| **Memory Ops** | Aligned memory intrinsics | `LLVMRustBuildMemCpy`, `LLVMRustBuildMemMove`, `LLVMRustBuildMemSet` |
| **Diagnostics** | Error and timing reporting | `LLVMRustGetLastError`, `LLVMRustPrintPassTimings` |

### Naming Convention
All wrapper functions follow the pattern: `LLVMRust<Operation>` to distinguish them from standard LLVM C API functions (which use `LLVM<Operation>`).

**Sources:** [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:71-220]()

---

## Key Function Categories

### Type and Value Management

The wrapper provides specific helpers for NVPTX codegen, such as creating private globals or extracting function types which are sometimes cumbersome in the standard C API for LLVM 7.

```mermaid
graph LR
    subgraph "Rust Caller"
        Builder["Builder::ret()"]
        Cx["CodegenCx::declare_fn()"]
    end
    
    subgraph "RustWrapper.cpp"
        GetFnTy["LLVMRustGetFunctionType<br/>line 71"]
        GetRetTy["LLVMRustGetFunctionReturnType<br/>line 76"]
        InsertGlobal["LLVMRustInsertPrivateGlobal<br/>line 81"]
        GetNamed["LLVMRustGetNamedValue<br/>line 209"]
    end
    
    subgraph "LLVM 7 C++ API"
        LLVMFunc["llvm::Function"]
        LLVMGlobal["llvm::GlobalVariable"]
        LLVMModule["llvm::Module"]
    end
    
    Builder --> GetRetTy
    Cx --> GetNamed
    
    GetFnTy --> LLVMFunc
    GetRetTy --> LLVMFunc
    InsertGlobal --> LLVMGlobal
    GetNamed --> LLVMModule
```

**Sources:** [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:71-89,209-212]()

### Memory Intrinsics with Alignment

NVPTX is highly sensitive to memory alignment. The wrapper exposes LLVM's `IRBuilder` methods for memory intrinsics while preserving alignment information.

- **`LLVMRustBuildMemCpy`**: Wraps `CreateMemCpy`. Handles `MaybeAlign` for LLVM 19+ and raw `unsigned` for LLVM 7 [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:112-128]().
- **`LLVMRustBuildMemMove`**: Wraps `CreateMemMove` [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:130-146]().
- **`LLVMRustBuildMemSet`**: Wraps `CreateMemSet` [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:148-160]().

### Math and Instruction Flags

GPU performance often relies on relaxed floating-point constraints. The wrapper allows applying these flags directly to instructions.

- **`LLVMRustSetFastMath`**: Sets the `Fast` flag on an instruction [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:91-97]().
- **`LLVMRustSetAlgebraicMath`**: Sets `AllowReassoc`, `AllowReciprocal`, and `NoSignedZeros` [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:99-110]().

---

## FFI Patterns and Conventions

### Opaque Pointer Pattern

In `crates/rustc_codegen_nvvm/src/llvm.rs`, LLVM types are defined as opaque structs to provide type safety on the Rust side while passing them as pointers across the FFI boundary.

```rust
// crates/rustc_codegen_nvvm/src/llvm.rs
pub enum Value {}
pub enum Type {}
pub enum Context {}
pub enum Builder<'a> { _Phantom(&'a ()) }
```

On the C++ side, these are cast using `unwrap<T>` and `wrap<T>`:
- `unwrap<Value>(V)` converts a Rust-side `LLVMValueRef` to `llvm::Value*` [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:73]().
- `wrap(L)` converts an `llvm::Type*` back to an `LLVMTypeRef` for Rust [crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:74]().

### Error Handling via Thread-Local Storage

The wrapper uses a thread-local variable to store the last error message, which Rust can retrieve if a function returns a null pointer or failure status.

```cpp
// crates/rustc_codegen_nvvm/rustc_llvm_wrapper/RustWrapper.cpp:162-188
static LLVM_THREAD_LOCAL char *LastError;

extern "C" char *LLVMRustGetLastError(void) {
  char *Ret = LastError;
  LastError = nullptr;
  return Ret;
}

extern "C" void LLVMRustSetLastError(const char *Err) {
  free((void *)LastError);
  LastError = strdup(Err);
}
```

Rust retrieves this via `llvm::last_error()` in `crates/rustc_codegen_nvvm/src/llvm.rs:155-167`.

---

## Integration with Rust Codegen

### The Builder Pattern

The `Builder` struct in `builder.rs` is the primary consumer of the LLVM FFI. It wraps the raw `LLVMBuilderRef` and provides a safe Rust interface.

```mermaid
graph TD
    subgraph "builder.rs"
        RustBuilder["Builder<'a, 'll, 'tcx>"]
        IMath["imath_builder_methods! macro"]
        FMath["fmath_builder_methods! macro"]
    end
    
    subgraph "llvm.rs (FFI)"
        LLVMAdd["LLVMBuildAdd"]
        LLVMFAdd["LLVMBuildFAdd"]
        LLVMSetFast["LLVMRustSetFastMath"]
    end
    
    RustBuilder --> IMath
    RustBuilder --> FMath
    
    IMath --> LLVMAdd
    FMath --> LLVMFAdd
    FMath --> LLVMSetFast
```

**Sources:** [crates/rustc_codegen_nvvm/src/builder.rs:44-47,134-171]()

### Intrinsic Mapping

The `intrinsic.rs` file maps Rust intrinsics (like `sqrtf32`) to NVVM-specific libdevice functions (like `__nv_sqrtf`) by declaring them through the FFI and then building call instructions.

1. **Discovery**: `get_simple_intrinsic` maps the Rust symbol to a string [crates/rustc_codegen_nvvm/src/intrinsic.rs:162-212]().
2. **Declaration**: `CodegenCx::declare_intrinsic` uses the FFI to insert the function into the LLVM module [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:8-12]().
3. **Emulation**: For 128-bit integers (not natively supported by LLVM 7/NVVM), `handle_128_bit_intrinsic` redirects to complex emulation logic in `builder/emulate_i128.rs` [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81]().

**Sources:** [crates/rustc_codegen_nvvm/src/intrinsic.rs:25-81,162-212](), [crates/rustc_codegen_nvvm/src/ctx_intrinsics.rs:8-12]()

---

# Page: Address Spaces

# Address Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/src/atomic.rs](crates/cuda_std/src/atomic.rs)
- [crates/cuda_std/src/atomic/intrinsics.rs](crates/cuda_std/src/atomic/intrinsics.rs)
- [crates/cuda_std/src/atomic/mid.rs](crates/cuda_std/src/atomic/mid.rs)
- [crates/cuda_std/src/lib.rs](crates/cuda_std/src/lib.rs)
- [crates/cuda_std/src/thread.rs](crates/cuda_std/src/thread.rs)
- [crates/gpu_rand/src/lib.rs](crates/gpu_rand/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/allocator.rs](crates/rustc_codegen_nvvm/src/allocator.rs)
- [crates/rustc_codegen_nvvm/src/const_ty.rs](crates/rustc_codegen_nvvm/src/const_ty.rs)
- [crates/rustc_codegen_nvvm/src/context.rs](crates/rustc_codegen_nvvm/src/context.rs)
- [crates/rustc_codegen_nvvm/src/lib.rs](crates/rustc_codegen_nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/mono_item.rs](crates/rustc_codegen_nvvm/src/mono_item.rs)
- [crates/rustc_codegen_nvvm/src/ty.rs](crates/rustc_codegen_nvvm/src/ty.rs)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



This page covers the CUDA address space model and how `rustc_codegen_nvvm` handles memory address spaces in GPU code. Address spaces are a low-level mechanism that maps memory accesses to different physical memory regions on the GPU, each with distinct performance characteristics and access patterns.

For information about device-side memory allocation and shared memory programming, see [Device-Side Programming](#5). For host-side memory management with `DeviceBox`, `DeviceBuffer`, etc., see [Memory Management](#6.3).

## Overview of Address Spaces

Address spaces in CUDA/NVVM represent distinct memory regions with different hardware characteristics. The GPU hardware routes memory operations to different physical storage based on the address space annotation in LLVM IR. Each address space has specific latency, bandwidth, scope, and lifetime characteristics that affect performance.

In LLVM IR, pointers are typed with an address space number. For example, `i32*` is a generic pointer, while `i32 addrspace(3)*` is a pointer to shared memory. The NVVM backend uses these annotations to generate correct PTX memory access instructions.

**Address Space 2 Mystery**: NVVM does not define address space 2, and attempting to use it results in errors. This is a known gap in the NVVM specification.

Sources: [crates/rustc_codegen_nvvm/src/context.rs:162-167](), [crates/rustc_codegen_nvvm/src/ty.rs:147-158]()

## CUDA Address Space Hierarchy

```mermaid
graph TB
    subgraph "CUDA Address Spaces"
        AS0["AddressSpace(0)<br/>Generic/Flat"]
        AS1["AddressSpace(1)<br/>Global Memory"]
        AS3["AddressSpace(3)<br/>Shared Memory"]
        AS4["AddressSpace(4)<br/>Constant Memory"]
        AS5["AddressSpace(5)<br/>Local Memory"]
    end
    
    subgraph "Physical Memory Locations"
        DRAM["Device DRAM<br/>~GB capacity"]
        SMEM["On-chip Shared Memory<br/>SRAM"]
        CMEM["Constant Cache<br/>64 KB total"]
        LMEM["Local/Stack Memory<br/>In DRAM"]
    end
    
    subgraph "Access Characteristics"
        G_ACC["Global: All threads<br/>Persistent"]
        S_ACC["Shared: Block-local<br/>Fast SRAM"]
        C_ACC["Constant: Read-only<br/>Cached broadcast"]
        L_ACC["Local: Thread-private<br/>Stack/spills"]
    end
    
    AS0 -.->|"can resolve to any"| AS1
    AS0 -.->|"can resolve to any"| AS3
    AS0 -.->|"can resolve to any"| AS4
    AS0 -.->|"can resolve to any"| AS5
    
    AS1 --> DRAM
    AS3 --> SMEM
    AS4 --> CMEM
    AS5 --> LMEM
    
    DRAM --> G_ACC
    SMEM --> S_ACC
    CMEM --> C_ACC
    LMEM --> L_ACC
```

| Address Space | Number | Physical Location | Scope | Mutability | Lifetime | Typical Size |
|---------------|---------|-------------------|-------|------------|----------|--------------|
| Generic/Flat | 0 | Runtime-determined | Generic | Depends | Depends | N/A |
| Global | 1 | Device DRAM | All threads | Mutable | Persistent | GBs |
| Shared | 3 | On-chip SRAM | Thread block | Mutable | Kernel duration | KB per block |
| Constant | 4 | Cached DRAM | All threads | Read-only | Persistent | 64 KB total |
| Local | 5 | Thread stack (DRAM) | Single thread | Mutable | Thread lifetime | Varies |

Sources: [crates/rustc_codegen_nvvm/src/context.rs:41-43](), [crates/rustc_codegen_nvvm/src/ty.rs:103-118]()

## Address Space in Type System

The compiler represents address spaces using `rustc_abi::AddressSpace`, a wrapper around a `u32`. Pointer types in LLVM IR are annotated with their address space, and the codegen must track and propagate these annotations correctly.

### Pointer Type Creation with Address Spaces

```mermaid
graph LR
    subgraph "Pointer Type Creation"
        GenericPtr["CodegenCx::type_ptr_to(ty)"]
        ExplicitPtr["CodegenCx::type_ptr_to_ext(ty, as)"]
        I8Ptr["CodegenCx::type_i8p()"]
        I8PtrExt["CodegenCx::type_i8p_ext(as)"]
    end
    
    subgraph "LLVM FFI Layer"
        LLVMPtr["llvm::LLVMPointerType(ty, as.0)"]
    end
    
    GenericPtr --> LLVMPtr
    ExplicitPtr --> LLVMPtr
    I8Ptr --> LLVMPtr
    I8PtrExt --> LLVMPtr
```

The `CodegenCx` in `crates/rustc_codegen_nvvm/src/context.rs` provides several methods for creating pointer types via the implementation in `crates/rustc_codegen_nvvm/src/ty.rs`:
- `type_ptr_to()`: Creates a generic address space pointer (AS 0) [crates/rustc_codegen_nvvm/src/ty.rs:128-145]()
- `type_ptr_to_ext(ty, address_space)`: Creates a pointer in a specific address space [crates/rustc_codegen_nvvm/src/ty.rs:147-158]()
- `type_i8p()`: Creates a generic `i8*` pointer [crates/rustc_codegen_nvvm/src/ty.rs:103-105]()
- `type_i8p_ext(address_space)`: Creates an `i8*` pointer in a specific address space [crates/rustc_codegen_nvvm/src/ty.rs:107-118]()

## Static Variable Address Space Assignment

The compiler assigns address spaces to `static` variables during the predefinition phase. In `crates/rustc_codegen_nvvm/src/mono_item.rs`, `predefine_static` determines the address space for a global [crates/rustc_codegen_nvvm/src/mono_item.rs:26-54]().

### Constant Memory Size Limit

Constant memory is limited to 64 KB total on CUDA devices. The compiler tracks this usage in `CodegenCx` via the `constant_memory_usage` field [crates/rustc_codegen_nvvm/src/context.rs:107]().

```rust
/// "There is a total of 64 KB constant memory on a device."
const CONSTANT_MEMORY_SIZE_LIMIT_BYTES: u64 = 64 * 1024;

/// Threshold for warning when approaching 80% of constant memory limit
const CONSTANT_MEMORY_WARNING_THRESHOLD_BYTES: u64 = (CONSTANT_MEMORY_SIZE_LIMIT_BYTES * 80) / 100;
```

Sources: [crates/rustc_codegen_nvvm/src/context.rs:41-46]()

## Constant Scalar Handling

When creating constant scalars (e.g., in static initializers), the compiler handles address space information for pointer constants in `scalar_to_backend` [crates/rustc_codegen_nvvm/src/const_ty.rs:128-181]().

```mermaid
graph TB
    ScalarToBackend["CodegenCx::scalar_to_backend(cv, layout, llty)"]
    
    ScalarToBackend --> CheckScalar{"Scalar type?"}
    CheckScalar -->|"Int"| HandleInt["Convert to LLVM int<br/>Bitcast or LLVMConstIntToPtr"]
    CheckScalar -->|"Ptr"| HandlePtr["Handle pointer constant"]
    
    HandlePtr --> GetAlloc["tcx.global_alloc(prov.alloc_id())"]
    GetAlloc --> AllocType{"GlobalAlloc type?"}
    
    AllocType -->|"Memory"| HandleMem["Check for ZSTs or<br/>call const_alloc_to_llvm"]
    
    HandleMem --> MutabilityCheck{"Mutability?"}
    MutabilityCheck -->|"Mut"| UseStaticAddrMut["static_addr_of_mut(...)"]
    MutabilityCheck -->|"Imm"| UseStaticAddr["static_addr_of(...)"]
```

Sources: [crates/rustc_codegen_nvvm/src/const_ty.rs:140-173]()

## Atomic Operations and Address Spaces

Atomic operations in CUDA are highly sensitive to address spaces. The `cuda_std` library implements atomics that map to specific PTX instructions with scope modifiers.

```mermaid
graph TB
    subgraph "cuda_std::atomic::intrinsics"
        AtomicOp["atomic_fetch_op_2_reg! macro"]
        AtomicLoad["load! macro"]
        AtomicStore["store! macro"]
    end
    
    subgraph "PTX Scopes"
        GPU[".gpu (Device)"]
        CTA[".cta (Block)"]
        SYS[".sys (System)"]
    end
    
    AtomicOp -->|"device scope"| GPU
    AtomicOp -->|"block scope"| CTA
    AtomicOp -->|"system scope"| SYS
```

The `cuda_std` atomics distinguish between scopes because hardware support varies:
- **Device-scoped**: Synchronizes across the entire GPU.
- **Block-scoped**: Synchronizes within a single CTA (Cooperative Thread Array/Thread Block).
- **System-scoped**: Synchronizes across the GPU and Host (Unified Memory).

Sources: [crates/cuda_std/src/atomic/intrinsics.rs:84-108](), [crates/cuda_std/src/atomic/intrinsics.rs:129-153](), [crates/cuda_std/src/atomic.rs:5-19]()

## Shared Memory Implementation

Shared memory is implemented using Address Space 3. The `cuda_std` crate provides abstractions for both static and dynamic shared memory.

### Synchronization
Because shared memory is shared among threads in a block, synchronization is required. `cuda_std` provides barriers that map to PTX `membar` or `fence` instructions:

- `membar_block()` maps to `membar.cta;` [crates/cuda_std/src/atomic/intrinsics.rs:14-16]()
- `membar_device()` maps to `membar.gl;` [crates/cuda_std/src/atomic/intrinsics.rs:9-11]()
- `fence_acqrel_block()` maps to `fence.acq_rel.cta;` [crates/cuda_std/src/atomic/intrinsics.rs:44-46]()

Sources: [crates/cuda_std/src/atomic/intrinsics.rs:1-51]()

## Thread Model and Addressing

Address spaces are intrinsically tied to the CUDA thread hierarchy. Threads use their indices to calculate offsets within different address spaces.

| Level | PTX Indexing | `cuda_std` Function |
|-------|--------------|---------------------|
| Thread | `%tid` | `thread_idx_x/y/z()` |
| Block | `%ctaid` | `block_idx_x/y/z()` |
| Grid | `%nctaid` | `grid_dim_x/y/z()` |

Sources: [crates/cuda_std/src/thread.rs:100-182]()

The `thread_idx` functions in `cuda_std` use `core::arch::nvptx` intrinsics with `in_range!` macros to provide hints to LLVM about valid coordinate ranges, enabling better optimization of address calculations [crates/cuda_std/src/thread.rs:84-98]().

---

# Page: Linking and Dead Code Elimination

# Linking and Dead Code Elimination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_builder/src/lib.rs](crates/cuda_builder/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/abi.rs](crates/rustc_codegen_nvvm/src/abi.rs)
- [crates/rustc_codegen_nvvm/src/back.rs](crates/rustc_codegen_nvvm/src/back.rs)
- [crates/rustc_codegen_nvvm/src/consts.rs](crates/rustc_codegen_nvvm/src/consts.rs)
- [crates/rustc_codegen_nvvm/src/debug_info/metadata.rs](crates/rustc_codegen_nvvm/src/debug_info/metadata.rs)
- [crates/rustc_codegen_nvvm/src/debug_info/mod.rs](crates/rustc_codegen_nvvm/src/debug_info/mod.rs)
- [crates/rustc_codegen_nvvm/src/link.rs](crates/rustc_codegen_nvvm/src/link.rs)
- [crates/rustc_codegen_nvvm/src/lto.rs](crates/rustc_codegen_nvvm/src/lto.rs)
- [crates/rustc_codegen_nvvm/src/nvvm.rs](crates/rustc_codegen_nvvm/src/nvvm.rs)

</details>



## Purpose and Scope

This page describes how `rust-cuda` combines multiple LLVM bitcode modules into a single PTX file and eliminates unreachable code through dead code elimination (DCE). The linking and DCE process occurs after individual crates are compiled to LLVM bitcode but before the final PTX is generated by `libnvvm`.

For information about the general compilation pipeline, see [NVVM Compiler Backend](#3). For details about how PTX is generated from LLVM IR, see [NvvmProgram and PTX Compilation](#4.2).

## Linking Overview

The linking process in `rust-cuda` differs significantly from traditional CPU linking. Instead of linking native object files, the system performs "fat LTO" by merging LLVM bitcode modules, internalizing symbols, and eliminating dead code before feeding the result to `libnvvm` for PTX generation.

**Linking Process Flow**

```mermaid
graph TB
    subgraph "Input Modules"
        Crate1["Crate Bitcode<br/>(*.o files)"]
        Rlibs["Dependency Rlibs<br/>(*.rlib archives)"]
        Allocator["Allocator Module<br/>(optional)"]
    end
    
    subgraph "Module Collection"
        Extract["Extract Bitcode<br/>from Archives"]
        Collect["Collect All<br/>Bitcode Modules"]
    end
    
    subgraph "LLVM Processing"
        Merge["merge_llvm_modules()<br/>LLVMLinkModules2()"]
        Internalize["internalize_pass()<br/>Mark non-kernels internal"]
        DCE["dce_pass()<br/>LLVMAddGlobalDCEPass()"]
        AddLibs["Add libdevice<br/>and libintrinsics"]
    end
    
    subgraph "NVVM Compilation"
        NvvmProg["NvvmProgram::new()"]
        Verify["prog.verify()"]
        Compile["prog.compile()"]
        PTX["Final PTX File"]
    end
    
    Crate1 --> Collect
    Rlibs --> Extract
    Extract --> Collect
    Allocator --> Collect
    
    Collect --> Merge
    Merge --> Internalize
    Internalize --> DCE
    DCE --> AddLibs
    
    AddLibs --> NvvmProg
    NvvmProg --> Verify
    Verify --> Compile
    Compile --> PTX
```

Sources: [crates/rustc_codegen_nvvm/src/link.rs:106-161](), [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179]()

## Module Collection Phase

Before linking can occur, the system must collect all LLVM bitcode modules from various sources. This happens in the `link` and `link_exe` functions within the codegen backend.

**Module Sources and Processing**

| Source Type | File Extension | Processing Method | Purpose |
|-------------|----------------|-------------------|---------|
| Object Files | `.o` | Direct read | Current crate's codegen units |
| Rlib Archives | `.rlib` | `tar` extraction | Dependency crates |
| Allocator Module | `.o` | Direct read | Optional allocator implementation |
| libdevice | Embedded `.bc` | Lazy loading | CUDA math intrinsics |
| libintrinsics | Embedded `.bc` | Lazy loading | Custom intrinsics |

The collection process reads bitcode from multiple sources:

```mermaid
graph LR
    subgraph "link_exe"
        Objects["Read Object Files<br/>compiled_modules.modules"]
        Rlibs["Extract from Rlibs<br/>crate_info.used_crate_source"]
        Alloc["Add Allocator<br/>allocator_module"]
        
        Vec["modules: Vec<Vec<u8>>"]
    end
    
    Objects --> Vec
    Rlibs --> Vec
    Alloc --> Vec
    
    Vec --> Nvvm["codegen_bitcode_modules()"]
```

**Rlib Archive Structure:**
- `.metadata` entry: Rust metadata (read via `NvvmMetadataLoader`)
- Multiple `.o` entries: LLVM bitcode modules (one per codegen unit)

Sources: [crates/rustc_codegen_nvvm/src/link.rs:163-200](), [crates/rustc_codegen_nvvm/src/link.rs:46-61](), [crates/rustc_codegen_nvvm/src/nvvm.rs:69-74]()

## Module Merging

The `merge_llvm_modules` function combines all collected bitcode modules into a single LLVM module using LLVM's module linking functionality. This is equivalent to performing "fat LTO" where all modules are merged before optimization.

```mermaid
graph TB
    subgraph "merge_llvm_modules"
        Create["LLVMRustParseBitcodeForLTO()<br/>Parse each bitcode"]
        Link["LLVMLinkModules2()<br/>Merge into single module"]
        Result["Merged Module"]
    end
    
    Modules["Vec<Vec<u8>><br/>Bitcode bytes"] --> Create
    Create --> Link
    Link --> Result
    
    Result --> Internalize["Next: internalize_pass()"]
```

**Key Implementation Details:**

- **Parsing**: Each bitcode module is parsed using `LLVMRustParseBitcodeForLTO` [crates/rustc_codegen_nvvm/src/lto.rs:140-146](), which creates a temporary LLVM module.
- **Linking**: `LLVMLinkModules2` merges the temporary module into the accumulator module.
- **Context**: All operations occur within a single LLVM context (`llcx: &Context`).

The merged module contains all function definitions, global variables, type definitions, and metadata from all input modules.

Sources: [crates/rustc_codegen_nvvm/src/nvvm.rs:94-94](), [crates/rustc_codegen_nvvm/src/lto.rs:133-152]()

## Internalization Pass

The internalization pass marks functions and globals as internal linkage, making them eligible for dead code elimination. Only kernel functions and explicitly externally visible items retain external linkage.

**Internalization Algorithm**

```mermaid
graph TB
    subgraph "Identify Preserved Symbols"
        Kernels["Extract Kernel Functions<br/>from 'nvvm.annotations' metadata"]
        Used["Extract Externally Visible<br/>from 'cg_nvvm_used' metadata"]
    end
    
    subgraph "Process Functions"
        FuncIter["FunctionIter::new(module)"]
        CheckFunc["For each function:<br/>- Is kernel?<br/>- Is declaration?<br/>- Is externally visible?"]
        MarkInternal["Set non-preserved to:<br/>InternalLinkage<br/>Visibility::Default"]
    end
    
    subgraph "Process Globals"
        GlobalIter["GlobalIter::new(module)"]
        CheckGlobal["For each global:<br/>- Is declaration?"]
        MarkGlobalInternal["Set non-declarations to:<br/>InternalLinkage<br/>Visibility::Default"]
    end
    
    Kernels --> CheckFunc
    Used --> CheckFunc
    FuncIter --> CheckFunc
    CheckFunc --> MarkInternal
    
    GlobalIter --> CheckGlobal
    CheckGlobal --> MarkGlobalInternal
```

**Metadata Structures:**

The pass examines two critical metadata nodes:

1. **`nvvm.annotations`**: Contains kernel function markers. This is used by `libnvvm` to identify entry points [crates/rustc_codegen_nvvm/src/nvvm.rs:115-115]().
2. **`cg_nvvm_used`**: Contains user-marked externally visible functions, typically created by the `#[cuda_std::externally_visible]` attribute.

**Iterator Types:**

The implementation uses custom iterators to traverse LLVM module contents by wrapping LLVM's C API functions like `LLVMGetFirstFunction` and `LLVMGetNextFunction`.

Sources: [crates/rustc_codegen_nvvm/src/nvvm.rs:96-96](), [crates/rustc_codegen_nvvm/src/nvvm.rs:115-115]()

## Dead Code Elimination Pass

After internalization, the `dce_pass` function runs LLVM's Global Dead Code Elimination pass to remove unreachable functions and globals.

```mermaid
graph LR
    Module["Merged Module<br/>(after internalization)"]
    
    subgraph "dce_pass"
        PM["LLVMCreatePassManager()"]
        AddPass["LLVMAddGlobalDCEPass(pm)"]
        Run["LLVMRunPassManager(pm, module)"]
        Dispose["LLVMDisposePassManager(pm)"]
    end
    
    Module --> PM
    PM --> AddPass
    AddPass --> Run
    Run --> Dispose
    
    Dispose --> Result["Optimized Module<br/>(dead code removed)"]
```

**How Global DCE Works:**

1. **Root Set**: Starts with all externally visible symbols (kernels and `cg_nvvm_used` functions).
2. **Reachability Analysis**: Traces all function calls and global references from the root set.
3. **Elimination**: Removes any internal functions and globals not reachable from the root set.

Sources: [crates/rustc_codegen_nvvm/src/nvvm.rs:97-97]()

## libdevice and libintrinsics Integration

After DCE, the system adds NVIDIA's `libdevice` and a custom `libintrinsics` module to the NVVM program. These are added as **lazy modules**, meaning symbols are only linked if referenced by the main code.

**Library Integration Flow**

```mermaid
graph TB
    subgraph "After DCE"
        Optimized["Optimized Merged Module"]
        ModuleBuf["ModuleBuffer::new(module)<br/>Serialize to bitcode"]
    end
    
    subgraph "NvvmProgram Construction"
        Create["prog = NvvmProgram::new()"]
        AddMain["prog.add_module(buf.data(), 'merged')"]
        AddLibdev["prog.add_lazy_module(LIBDEVICE_BITCODE)"]
        AddLibint["prog.add_lazy_module(LIBINTRINSICS)"]
    end
    
    subgraph "Special Libraries"
        Libdevice["LIBDEVICE_BITCODE<br/>CUDA SDK bitcode<br/>Math intrinsics"]
        Libintrinsics["LIBINTRINSICS<br/>Embedded BC path:<br/>NVVM_LIBINTRINSICS_BC_PATH"]
    end
    
    Optimized --> ModuleBuf
    ModuleBuf --> AddMain
    
    AddMain --> AddLibdev
    Libdevice --> AddLibdev
    
    AddLibdev --> AddLibint
    Libintrinsics --> AddLibint
    
    AddLibint --> Verify["prog.verify()"]
```

**Library Details:**

| Library | Source | Load Method | Purpose |
|---------|--------|-------------|---------|
| `libdevice` | CUDA SDK | `add_lazy_module` | Fast GPU math functions (sin, cos, sqrt, etc.) |
| `libintrinsics` | `NVVM_LIBINTRINSICS_BC_PATH` | `add_lazy_module` | Custom warp intrinsics and helpers [crates/rustc_codegen_nvvm/src/nvvm.rs:18-18]() |

**libm Override Feature:**

The `CudaBuilder` provides an `override_libm` option [crates/cuda_builder/src/lib.rs:165-169](). When enabled, calls to standard math functions are redirected to the highly optimized implementations in `libdevice`.

Sources: [crates/rustc_codegen_nvvm/src/nvvm.rs:127-131](), [crates/cuda_builder/src/lib.rs:165-175]()

## Complete Linking Pipeline

The following diagram shows the complete end-to-end linking and DCE pipeline within the `rustc_codegen_nvvm` backend:

**End-to-End Pipeline**

```mermaid
graph TB
    subgraph "Entry Point"
        LinkFn["link()<br/>link.rs:106"]
        LinkExe["link_exe()<br/>link.rs:202"]
        CodegenBitcode["codegen_bitcode_modules()<br/>nvvm.rs:69"]
    end
    
    subgraph "Module Collection"
        ReadObj["Read compiled modules<br/>compiled_modules.modules"]
        ReadRlib["Extract from *.rlib<br/>Archive::new()"]
        ModVec["modules: Vec<Vec<u8>>"]
    end
    
    subgraph "LLVM Linking"
        Merge["merge_llvm_modules()"]
        ParseBC["LLVMRustParseBitcodeForLTO()"]
        LinkMod["LLVMLinkModules2()"]
    end
    
    subgraph "Optimization Passes"
        Internal["internalize_pass()"]
        DCE["dce_pass()"]
        VersionMeta["Add 'nvvmir.version'<br/>metadata"]
    end
    
    subgraph "NVVM Compilation"
        ModuleBuf["ModuleBuffer::new()"]
        NvvmProg["NvvmProgram::new()"]
        AddMerged["prog.add_module()"]
        AddLazy["prog.add_lazy_module()"]
        Verify["prog.verify()"]
        CompilePTX["prog.compile()"]
    end
    
    LinkFn --> LinkExe
    LinkExe --> CodegenBitcode
    
    CodegenBitcode --> ReadObj
    CodegenBitcode --> ReadRlib
    ReadObj --> ModVec
    ReadRlib --> ModVec
    
    ModVec --> Merge
    Merge --> ParseBC
    ParseBC --> LinkMod
    
    LinkMod --> Internal
    Internal --> DCE
    DCE --> VersionMeta
    
    VersionMeta --> ModuleBuf
    ModuleBuf --> NvvmProg
    NvvmProg --> AddMerged
    AddMerged --> AddLazy
    AddLazy --> Verify
    Verify --> CompilePTX
```

Sources: [crates/rustc_codegen_nvvm/src/link.rs:106-161](), [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179](), [crates/rustc_codegen_nvvm/src/lto.rs:21-35]()

---

# Page: Inline Assembly

# Inline Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/src/atomic.rs](crates/cuda_std/src/atomic.rs)
- [crates/cuda_std/src/atomic/intrinsics.rs](crates/cuda_std/src/atomic/intrinsics.rs)
- [crates/cuda_std/src/atomic/mid.rs](crates/cuda_std/src/atomic/mid.rs)
- [crates/cuda_std/src/lib.rs](crates/cuda_std/src/lib.rs)
- [crates/cuda_std/src/thread.rs](crates/cuda_std/src/thread.rs)
- [crates/gpu_rand/src/lib.rs](crates/gpu_rand/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/asm.rs](crates/rustc_codegen_nvvm/src/asm.rs)

</details>



## Purpose and Scope

This page documents the inline assembly support in the Rust-CUDA compiler backend, which enables developers to write PTX assembly code directly within Rust kernels using the `asm!` macro. This system translates Rust's inline assembly syntax into LLVM inline assembly constructs that are understood by the NVPTX backend.

For information about writing device-side Rust code and kernel functions, see [Kernel Development](#5.2). For details on the LLVM IR generation process more broadly, see [LLVM IR Generation](#3.2).

## Overview

The inline assembly implementation in `rustc_codegen_nvvm` bridges Rust's portable inline assembly syntax with NVPTX-specific PTX instructions. The system handles operand marshaling, register allocation constraints, and template string construction to produce valid LLVM inline assembly calls that emit PTX code.

The implementation supports both inline assembly within functions (`asm!`) and module-level global assembly, though the latter has limited support for symbolic operands.

**Sources:** [crates/rustc_codegen_nvvm/src/asm.rs:1-344]()

## Inline Assembly Architecture

```mermaid
graph TB
    subgraph "Rust Source"
        AsmMacro["asm! macro invocation"]
        Template["Template pieces"]
        Operands["Operand specifications"]
        Options["InlineAsmOptions"]
    end
    
    subgraph "Codegen Phase - asm.rs"
        CodegenInlineAsm["Builder::codegen_inline_asm"]
        CollectOutputs["Collect output operands<br/>Build constraints vector"]
        CollectInputs["Collect input operands<br/>Build inputs vector"]
        BuildTemplate["Build template string<br/>Escape $ symbols<br/>Replace placeholders"]
        InlineAsmCall["inline_asm_call function"]
    end
    
    subgraph "LLVM Integration"
        VerifyConstraints["LLVMRustInlineAsmVerify"]
        CreateAsm["LLVMRustInlineAsm"]
        Call["Builder::call<br/>LLVM call instruction"]
        Metadata["Set srcloc metadata"]
    end
    
    subgraph "Result Processing"
        ExtractValues["Extract result values<br/>from call instruction"]
        StoreOutputs["Store to output places<br/>OperandValue::store"]
    end
    
    AsmMacro --> CodegenInlineAsm
    Template --> CodegenInlineAsm
    Operands --> CodegenInlineAsm
    Options --> CodegenInlineAsm
    
    CodegenInlineAsm --> CollectOutputs
    CodegenInlineAsm --> CollectInputs
    CodegenInlineAsm --> BuildTemplate
    
    CollectOutputs --> InlineAsmCall
    CollectInputs --> InlineAsmCall
    BuildTemplate --> InlineAsmCall
    
    InlineAsmCall --> VerifyConstraints
    VerifyConstraints --> CreateAsm
    CreateAsm --> Call
    Call --> Metadata
    
    Metadata --> ExtractValues
    ExtractValues --> StoreOutputs
```

**Diagram: Inline Assembly Compilation Flow**

This diagram shows the complete pipeline from Rust's `asm!` macro to LLVM inline assembly generation and result handling.

**Sources:** [crates/rustc_codegen_nvvm/src/asm.rs:23-222]()

## NVPTX Register Classes

The NVPTX architecture defines three register classes corresponding to different bit widths. These are used in inline assembly constraints to specify register allocation:

| Register Class | Bit Width | LLVM Constraint | Rust Type Examples |
|---------------|-----------|-----------------|-------------------|
| `reg16` | 16-bit | `h` | `i16`, `u16` |
| `reg32` | 32-bit | `r` | `i32`, `u32`, `f32` |
| `reg64` | 64-bit | `l` | `i64`, `u64`, `f64`, pointers |

The register class is determined from the operand type or explicitly specified in the assembly template. The `reg_to_llvm` function translates these to LLVM constraint strings:

```rust
// From asm.rs:271-284
fn reg_to_llvm(reg: InlineAsmRegOrRegClass) -> String {
    match reg {
        InlineAsmRegOrRegClass::Reg(reg) => {
            format!("{{{}}}", reg.name())
        }
        InlineAsmRegOrRegClass::RegClass(reg) => match reg {
            InlineAsmRegClass::Nvptx(NvptxInlineAsmRegClass::reg16) => "h",
            InlineAsmRegClass::Nvptx(NvptxInlineAsmRegClass::reg32) => "r",
            InlineAsmRegClass::Nvptx(NvptxInlineAsmRegClass::reg64) => "l",
            _ => unreachable!(),
        }
        .to_string(),
    }
}
```

**Sources:** [crates/rustc_codegen_nvvm/src/asm.rs:271-284](), [rustc_target::asm::NvptxInlineAsmRegClass]()

## Usage in Device Libraries

The `cuda_std` library extensively uses `asm!` for low-level GPU operations that aren't easily expressed in pure Rust or via standard intrinsics.

### Memory Barriers and Fences
In `crates/cuda_std/src/atomic/intrinsics.rs`, inline assembly is used to implement memory synchronization primitives:

| Function | PTX Instruction | Scope |
|----------|-----------------|-------|
| `membar_device` | `membar.gl;` | Global/Device |
| `membar_block` | `membar.cta;` | Block/CTA |
| `fence_sc_system` | `fence.sc.sys;` | System |

**Sources:** [crates/cuda_std/src/atomic/intrinsics.rs:8-51]()

### Atomic Operations
The library uses macro-generated inline assembly to implement various atomic loads, stores, and fetch-and-modify operations. This allows precise control over PTX qualifiers like `.relaxed`, `.acquire`, and `.release`.

```rust
// Simplified logic from load! macro
asm!(
    concat!("ld.", stringify!($ordering), load_scope!($ordering, $scope_asm), ".", stringify!([<u $width>]), " {}, [{}];"),
    out([<reg $width>]) out,
    in(reg64) ptr
);
```

**Sources:** [crates/cuda_std/src/atomic/intrinsics.rs:63-153]()

## Operand Processing

The `codegen_inline_asm` implementation processes five types of operands, building separate constraint and input vectors for LLVM:

```mermaid
graph LR
    subgraph "Operand Types"
        Out["Out<br/>Output-only operand"]
        InOut["InOut<br/>Read-modify-write"]
        In["In<br/>Input-only operand"]
        Const["Const<br/>Compile-time constant"]
        Sym["SymFn/SymStatic<br/>Symbol reference"]
    end
    
    subgraph "Processing"
        OutProc["Add to output_types<br/>Add constraint with =/<br/>Store op_idx mapping"]
        InOutProc["Add to output_types<br/>Add constraint with =/<br/>Add to inputs<br/>Add tied constraint"]
        InProc["Add to inputs<br/>Add constraint"]
        ConstProc["Inject directly<br/>into template string"]
        SymProc["Add function/static ptr<br/>Add 's' constraint"]
    end
    
    subgraph "Result"
        Constraints["constraints: Vec<String>"]
        Inputs["inputs: Vec<&Value>"]
        OutputTypes["output_types: Vec<Type>"]
        OpIdx["op_idx: FxHashMap"]
    end
    
    Out --> OutProc
    InOut --> InOutProc
    In --> InProc
    Const --> ConstProc
    Sym --> SymProc
    
    OutProc --> Constraints
    OutProc --> OutputTypes
    OutProc --> OpIdx
    
    InOutProc --> Constraints
    InOutProc --> OutputTypes
    InOutProc --> Inputs
    InOutProc --> OpIdx
    
    InProc --> Constraints
    InProc --> Inputs
    InProc --> OpIdx
    
    SymProc --> Constraints
    SymProc --> Inputs
    SymProc --> OpIdx
```

**Diagram: Operand Processing Pipeline**

### Output Operands

Output operands (lines 40-61) create entries in both `output_types` and `constraints` vectors. The constraint prefix is `=` for late clobber or `=&` for early clobber:

```rust
InlineAsmOperandRef::Out { reg, late, place } => {
    let ty = if let Some(ref place) = place {
        place.layout.llvm_type(self)
    } else {
        // Determine type from register class
        match reg.reg_class() {
            InlineAsmRegClass::Nvptx(NvptxInlineAsmRegClass::reg16) => self.type_i16(),
            InlineAsmRegClass::Nvptx(NvptxInlineAsmRegClass::reg32) => self.type_i32(),
            InlineAsmRegClass::Nvptx(NvptxInlineAsmRegClass::reg64) => self.type_i64(),
            _ => unreachable!(),
        }
    };
    output_types.push(ty);
    op_idx.insert(idx, constraints.len());
    let prefix = if late { "=" } else { "=&" };
    constraints.push(format!("{}{}", prefix, reg_to_llvm(reg)));
}
```

### InOut Operands

InOut operands (lines 62-83) create both an output and a tied input constraint. The input uses a numeric constraint that refers back to the output's position:

```rust
InlineAsmOperandRef::InOut { reg, late, in_value, out_place } => {
    let layout = if let Some(ref out_place) = out_place {
        &out_place.layout
    } else {
        &in_value.layout
    };
    let ty = layout.llvm_type(self);
    output_types.push(ty);
    op_idx.insert(idx, constraints.len());
    let prefix = if late { "=" } else { "=&" };
    constraints.push(format!("{}{}", prefix, reg_to_llvm(reg)));
    // Later, in input processing:
    let value = in_value.immediate();
    inputs.push(value);
    constraints.push(format!("{}", op_idx[&idx]));
}
```

### Symbolic Operands

Symbolic operands (lines 105-114) allow referencing functions and static variables. They use the `"s"` constraint and the `:c` modifier in the template:

```rust
InlineAsmOperandRef::SymFn { instance } => {
    inputs.push(self.cx.get_fn(instance));
    op_idx.insert(idx, constraints.len());
    constraints.push("s".to_string());
}
InlineAsmOperandRef::SymStatic { def_id } => {
    inputs.push(self.cx.get_static(def_id));
    op_idx.insert(idx, constraints.len());
    constraints.push("s".to_string());
}
```

**Sources:** [crates/rustc_codegen_nvvm/src/asm.rs:38-117]()

## Template String Construction

The template string is built by processing `InlineAsmTemplatePiece` elements, handling string literals and operand placeholders differently:

| Piece Type | Processing | Example |
|-----------|-----------|---------|
| String | Escape `$` as `$$` | `"add.s32 $0, $1, $2"` → `"add.s32 $0, $1, $2"` |
| String with `$` | Double each `$` | `"$special"` → `"$$special"` |
| Placeholder (register) | Insert `${idx}` | Operand 0 → `"${0}"` |
| Placeholder (const) | Inject literal value | `42` → `"42"` |
| Placeholder (symbol) | Insert `${idx:c}` | Function → `"${0:c}"` |

The implementation (lines 119-167):

```rust
let mut template_str = String::new();
for piece in template {
    match *piece {
        InlineAsmTemplatePiece::String(ref s) => {
            if s.contains('$') {
                for c in s.chars() {
                    if c == '$' {
                        template_str.push_str("$$");
                    } else {
                        template_str.push(c);
                    }
                }
            } else {
                template_str.push_str(s)
            }
        }
        InlineAsmTemplatePiece::Placeholder { operand_idx, span, .. } => {
            match operands[operand_idx] {
                InlineAsmOperandRef::In { .. }
                | InlineAsmOperandRef::Out { .. }
                | InlineAsmOperandRef::InOut { .. } => {
                    template_str.push_str(&format!("${{{}}}", op_idx[&operand_idx]));
                }
                InlineAsmOperandRef::Const { ref string } => {
                    template_str.push_str(string);
                }
                InlineAsmOperandRef::SymFn { .. }
                | InlineAsmOperandRef::SymStatic { .. } => {
                    template_str.push_str(&format!("${{{}:c}}", op_idx[&operand_idx]));
                }
                InlineAsmOperandRef::Label { .. } => {
                    self.tcx.sess.dcx().span_fatal(span, 
                        "Operands with label refs are unsupported");
                }
            }
        }
    }
}
```

**Sources:** [crates/rustc_codegen_nvvm/src/asm.rs:119-167]()

## LLVM Inline Assembly Generation

The `inline_asm_call` function creates the actual LLVM inline assembly call instruction:

```mermaid
graph TB
    Inputs["Input Parameters:<br/>template_str<br/>constraints<br/>inputs<br/>output_type<br/>options"]
    
    CreateFuncType["Create function type<br/>type_func(argtys, output)"]
    
    Verify["LLVMRustInlineAsmVerify<br/>Validate constraints"]
    
    CreateAsm["LLVMRustInlineAsm<br/>Create asm value"]
    
    MakeCall["Builder::call<br/>Invoke asm as function"]
    
    AddMetadata["Add srcloc metadata<br/>for error reporting"]
    
    ApplyAttrs["Apply attributes<br/>ReadNone/ReadOnly<br/>if PURE/NOMEM"]
    
    Return["Return call instruction"]
    
    Inputs --> CreateFuncType
    CreateFuncType --> Verify
    Verify -->|OK| CreateAsm
    Verify -->|Failed| Error["Return None"]
    CreateAsm --> MakeCall
    MakeCall --> AddMetadata
    AddMetadata --> ApplyAttrs
    ApplyAttrs --> Return
```

**Diagram: LLVM Inline Assembly Call Generation**

The implementation (lines 287-344):

```rust
pub(crate) fn inline_asm_call<'ll>(
    bx: &mut Builder<'_, 'll, '_>,
    asm: &str,
    cons: &str,
    inputs: &[&'ll Value],
    output: &'ll llvm::Type,
    volatile: bool,
    alignstack: bool,
    dia: llvm::AsmDialect,
    line_spans: &[Span],
) -> Option<&'ll Value> {
    let volatile = if volatile { llvm::True } else { llvm::False };
    let alignstack = if alignstack { llvm::True } else { llvm::False };

    let argtys = inputs.iter().map(|v| bx.cx.val_ty(*v)).collect::<Vec<_>>();
    let fty = bx.cx.type_func(&argtys[..], output);
    
    unsafe {
        // Verify constraints are valid
        let constraints_ok = llvm::LLVMRustInlineAsmVerify(fty, cons.as_ptr().cast(), cons.len());
        if constraints_ok {
            let v = llvm::LLVMRustInlineAsm(
                fty, asm.as_ptr().cast(), asm.len(),
                cons.as_ptr().cast(), cons.len(),
                volatile, alignstack, dia,
            );
            let call = bx.call(fty, None, None, v, inputs, None, None);

            // Add source location metadata for error mapping
            let key = "srcloc";
            let kind = llvm::LLVMGetMDKindIDInContext(bx.llcx, 
                key.as_ptr() as *const c_char, key.len() as c_uint);
            
            let mut srcloc = vec![];
            srcloc.extend(line_spans.iter()
                .map(|span| bx.const_i32(span.lo().to_u32() as i32)));
            let md = llvm::LLVMMDNodeInContext(bx.llcx, srcloc.as_ptr(), srcloc.len() as u32);
            llvm::LLVMSetMetadata(call, kind, md);

            Some(call)
        } else {
            None
        }
    }
}
```

**Sources:** [crates/rustc_codegen_nvvm/src/asm.rs:287-344]()

## Inline Assembly Options

The implementation respects several `InlineAsmOptions` flags that control code generation:

| Option | Effect | LLVM Attribute/Constraint |
|--------|--------|---------------------------|
| `PURE` | Assembly has no side effects | `ReadOnly` or `ReadNone` attribute on call |
| `NOMEM` | Assembly doesn't access memory | Omits `~{memory}` constraint, enables `ReadNone` |
| `READONLY` | Assembly only reads memory | Enables `ReadOnly` attribute |
| `NOSTACK` | Don't align stack | `alignstack = false` in LLVM call |

The constraints and attributes are applied (lines 169-202):

```rust
if !options.contains(InlineAsmOptions::NOMEM) {
    // Add memory clobber constraint
    constraints.push("~{memory}".to_string());
}
let volatile = !options.contains(InlineAsmOptions::PURE);
let alignstack = !options.contains(InlineAsmOptions::NOSTACK);

// ... after creating the call ...

if options.contains(InlineAsmOptions::PURE) {
    if options.contains(InlineAsmOptions::NOMEM) {
        llvm::Attribute::ReadNone.apply_callsite(llvm::AttributePlace::Function, result);
    } else if options.contains(InlineAsmOptions::READONLY) {
        llvm::Attribute::ReadOnly.apply_callsite(llvm::AttributePlace::Function, result);
    }
}
```

**Sources:** [crates/rustc_codegen_nvvm/src/asm.rs:169-202]()

## Result Extraction and Storage

After the inline assembly call returns, results must be extracted and stored to the output operand locations. If there's a single output, the result is used directly; for multiple outputs, a struct is returned and individual values are extracted:

```rust
// Write results to outputs
for (idx, op) in operands.iter().enumerate() {
    if let InlineAsmOperandRef::Out { place: Some(place), .. }
    | InlineAsmOperandRef::InOut { out_place: Some(place), .. } = *op
    {
        let value = if output_types.len() == 1 {
            result
        } else {
            self.extract_value(result, op_idx[&idx] as u64)
        };
        OperandValue::Immediate(value).store(self, place);
    }
}
```

This handles both simple output operands and the output portion of inout operands. The `op_idx` map ensures the correct struct field is extracted for each operand.

**Sources:** [crates/rustc_codegen_nvvm/src/asm.rs:204-221]()

## Global Assembly

Global assembly (module-level PTX code) is supported through the `codegen_global_asm` method, though with more limited capabilities than inline assembly:

```rust
impl<'tcx> AsmCodegenMethods<'tcx> for CodegenCx<'_, 'tcx> {
    fn codegen_global_asm(
        &mut self,
        template: &[InlineAsmTemplatePiece],
        operands: &[GlobalAsmOperandRef],
        _options: InlineAsmOptions,
        _line_spans: &[Span],
    ) {
        let mut template_str = String::new();
        for piece in template {
            match *piece {
                InlineAsmTemplatePiece::String(ref s) => template_str.push_str(s),
                InlineAsmTemplatePiece::Placeholder { operand_idx, .. } => {
                    match operands[operand_idx] {
                        GlobalAsmOperandRef::Const { ref string } => {
                            template_str.push_str(string);
                        }
                        GlobalAsmOperandRef::SymFn { .. } => todo!(),
                        GlobalAsmOperandRef::SymStatic { .. } => todo!(),
                    }
                }
            }
        }

        unsafe {
            llvm::LLVMRustAppendModuleInlineAsm(
                self.llmod,
                template_str.as_c_char_ptr(),
                template_str.len(),
            );
        }
    }
}
```

Global assembly is appended directly to the LLVM module using `LLVMRustAppendModuleInlineAsm`. Note that symbolic operands (`SymFn`, `SymStatic`) are not yet implemented for global assembly.

**Sources:** [crates/rustc_codegen_nvvm/src/asm.rs:225-269]()

## Constraint Syntax Summary

The complete constraint syntax mapping from Rust to LLVM for NVPTX:

```mermaid
graph LR
    subgraph "Rust Constraints"
        ROut["out(reg) x<br/>Output register"]
        REarlyClobber["out(reg) _<br/>Early clobber"]
        RIn["in(reg) y<br/>Input register"]
        RInOut["inout(reg) z<br/>Read-modify-write"]
        RConst["const N<br/>Compile-time constant"]
        RSym["sym func<br/>Symbol reference"]
    end
    
    subgraph "LLVM Constraints"
        LOut["=r / =h / =l<br/>Output (late)"]
        LEarly["=&r / =&h / =&l<br/>Output (early)"]
        LIn["r / h / l<br/>Input"]
        LInOut["=r followed by 0<br/>Tied operands"]
        LConst["Direct injection<br/>No constraint"]
        LSym["s with :c modifier<br/>Symbol operand"]
    end
    
    ROut --> LOut
    REarlyClobber --> LEarly
    RIn --> LIn
    RInOut --> LInOut
    RConst --> LConst
    RSym --> LSym
```

**Diagram: Constraint Mapping from Rust to LLVM**

The key differences from standard inline assembly:
- NVPTX uses typed register constraints (`h`, `r`, `l`) rather than generic registers
- No support for label operands (basic block targets)
- Symbol operands require the `:c` modifier to emit just the symbol name
- Memory clobbers are handled via the `~{memory}` constraint string

**Sources:** [crates/rustc_codegen_nvvm/src/asm.rs:59-60](), [crates/rustc_codegen_nvvm/src/asm.rs:78-79](), [crates/rustc_codegen_nvvm/src/asm.rs:93](), [crates/rustc_codegen_nvvm/src/asm.rs:103](), [crates/rustc_codegen_nvvm/src/asm.rs:108](), [crates/rustc_codegen_nvvm/src/asm.rs:152]()

---

# Page: Contributing to rust-cuda

# Contributing to rust-cuda

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [rustfmt.toml](rustfmt.toml)

</details>



This document provides comprehensive guidelines for contributing to the Rust-CUDA project. It covers development environment setup, code quality standards, testing requirements, and the formal pull request process.

## Purpose and Scope

The goal of these guidelines is to maintain high code quality and ensure that the complex interaction between the Rust compiler, the NVVM backend, and the CUDA driver remains stable. Contributors are expected to follow the established workflow to facilitate efficient reviews and robust CI/CD validation.

---

## Development Environment Setup

### Prerequisites

To contribute to `rust-cuda`, your local environment must meet specific requirements to handle both host-side Rust compilation and device-side PTX generation.

| Tool | Purpose | Version / Notes |
|------|---------|-----------------|
| **CUDA Toolkit** | GPU compilation & runtime | 12.x or 13.x recommended. [CONTRIBUTING.md:17-18]() |
| **Rust Nightly** | Core compiler | Pinned via `rust-toolchain.toml`. [CONTRIBUTING.md:19-21]() |
| **LLVM Tools** | Backend generation | Installed via `rustup` components. [CONTRIBUTING.md:22-23]() |
| **CUDA GPU** | Testing & Execution | Compute capability >= 3.0 required. [CONTRIBUTING.md:24-24]() |
| **MSVC (Win)** | Linking/Build | "Desktop development with C++" workload. [CONTRIBUTING.md:37-39]() |

### Environment Verification

After setting up your environment, verify the configuration by building the workspace and running the core examples.

```sh
# Build the entire workspace
cargo build [CONTRIBUTING.md:55]()

# Run a sample kernel
cargo run -p vecadd [CONTRIBUTING.md:96]()
```

**Title: Development Setup and Discovery**

```mermaid
graph TD
    subgraph "Host Environment"
        "rust-toolchain.toml" -->|"pins"| "Rust-Nightly"
        "CUDA_PATH" -->|"located by"| "find_cuda_helper"
        "CUDNN_PATH" -->|"optional"| "cudnn-sys"
    end

    subgraph "Build Process"
        "Cargo" -->|"invokes"| "rustc"
        "rustc" -->|"loads"| "rustc_codegen_nvvm"
        "rustc_codegen_nvvm" -->|"links"| "libnvvm"
    end

    subgraph "Verification"
        "cargo-build" --> "workspace-artifacts"
        "cargo-test" --> "gpu-execution"
    end
```

Sources: [CONTRIBUTING.md:15-49](), [CONTRIBUTING.md:52-56]()

---

## Code Quality Standards

### Formatting and Linting

All contributions must adhere to the project's formatting and linting rules. CI will reject PRs that fail these checks.

1.  **Formatting**: Use `rustfmt` as configured in the repository.
    *   Command: `cargo fmt --all`
2.  **Linting**: Use `clippy` to catch common mistakes and unidiomatic code.
    *   Command: `cargo clippy --workspace` [CONTRIBUTING.md:68]()
3.  **Commit Messages**: Follow the **Conventional Commits** specification.
    *   Format: `<type>(<scope>): <description>` [CONTRIBUTING.md:147-150]()
    *   Types: `feat`, `fix`, `docs`, `chore`, `ci`, `test`, `refactor`, `perf`, `style` [CONTRIBUTING.md:153]()
    *   Example: `feat(cudnn): add batch normalization` [CONTRIBUTING.md:161]()

### Documentation

If you are contributing to the user-facing guide, use `mdBook`.

```sh
# Install mdBook
cargo install mdbook [CONTRIBUTING.md:84]()

# Serve locally
mdbook serve guide --open [CONTRIBUTING.md:87]()
```

---

## Testing Requirements

### Compile Test Framework

The project relies heavily on `compiletests` to ensure that the `rustc_codegen_nvvm` backend correctly translates Rust code into PTX.

**Title: Compiletest Execution Flow**

```mermaid
graph LR
    subgraph "Test Inputs"
        "UI_Tests"["tests/compiletests/ui/*.rs"]
        "Expected_PTX"["*.ptx files"]
    end

    subgraph "Test Runner"
        "compiletests-crate"["crates/compiletests"]
        "CudaBuilder"["CudaBuilder API"]
    end

    subgraph "Validation"
        "Backend"["rustc_codegen_nvvm"]
        "NVVM"["libnvvm"]
        "Diff"["PTX Comparison"]
    end

    "UI_Tests" --> "compiletests-crate"
    "compiletests-crate" --> "CudaBuilder"
    "CudaBuilder" --> "Backend"
    "Backend" --> "NVVM"
    "NVVM" --> "Diff"
    "Expected_PTX" --> "Diff"
```

Sources: [CONTRIBUTING.md:178-180](), [CONTRIBUTING.md:74]()

### Running Tests

To run the full suite, you must have a CUDA-capable GPU available.

```sh
# Run workspace tests
cargo test --workspace [CONTRIBUTING.md:74]()
```

---

## Contribution Workflow

### Finding Work

Contributors should look for issues labeled `help wanted` or `good first issue` on GitHub. Before starting, comment on the issue to avoid duplicate effort. [CONTRIBUTING.md:128-133]()

### Pull Request Process

The project uses a standard fork-and-pull model.

1.  **Fork** the repository at `https://github.com/Rust-GPU/rust-cuda`. [CONTRIBUTING.md:137]()
2.  **Create a feature branch** from `main`. [CONTRIBUTING.md:138]()
3.  **Implement changes** and ensure local checks pass (`build`, `clippy`). [CONTRIBUTING.md:139-140]()
4.  **Open a PR** using the provided template. [CONTRIBUTING.md:141]()

### Pull Request Template Requirements

When opening a PR, you must fill out the template in `.github/PULL_REQUEST_TEMPLATE.md`, which includes:
*   **Summary**: Description of "what" and "why". [.github/PULL_REQUEST_TEMPLATE.md:1-3]()
*   **Changes**: Bulleted list of modifications. [.github/PULL_REQUEST_TEMPLATE.md:7-10]()
*   **Testing Checklist**: Confirmation that `cargo build` and `clippy` pass, along with details of the hardware used for testing (OS, GPU, CUDA version). [.github/PULL_REQUEST_TEMPLATE.md:12-16]()

### Bug Reports and Feature Requests

*   **Bug Reports**: Must include environment details (OS, GPU, CUDA version, Rust toolchain) and reproduction steps. [.github/ISSUE_TEMPLATE/bug_report.md:21-30]()
*   **Feature Requests**: Should describe the problem being solved and any alternatives considered. [.github/ISSUE_TEMPLATE/feature_request.md:9-16]()

---

## Crate Ownership and Structure

The repository is organized into specialized crates. When contributing, ensure your changes are scoped correctly.

| Directory | Crate | Responsibility |
|-----------|-------|----------------|
| `crates/cust` | `cust` | Safe host-side CUDA Driver API. [CONTRIBUTING.md:171]() |
| `crates/cuda_std` | `cuda_std` | Device-side standard library. [CONTRIBUTING.md:176]() |
| `crates/rustc_codegen_nvvm` | `rustc_codegen_nvvm` | The compiler backend. [CONTRIBUTING.md:179]() |
| `crates/cudnn` | `cudnn` | cuDNN wrappers (Maintained by @frjnn). [CODEOWNERS:2](), [CONTRIBUTING.md:174]() |

Sources: [CONTRIBUTING.md:169-184](), [CODEOWNERS:1-2]()

---

## Licensing

`rust-cuda` is dual-licensed under **Apache-2.0** or **MIT**. By contributing, you agree that your code will be licensed under these terms. [CONTRIBUTING.md:188-190]()

---

# Page: Examples and Samples

# Examples and Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/assets/path_tracer.png](examples/assets/path_tracer.png)
- [examples/gemm/Cargo.toml](examples/gemm/Cargo.toml)
- [examples/gemm/build.rs](examples/gemm/build.rs)
- [examples/gemm/kernels/Cargo.toml](examples/gemm/kernels/Cargo.toml)
- [examples/gemm/kernels/src/gemm_naive.rs](examples/gemm/kernels/src/gemm_naive.rs)
- [examples/gemm/kernels/src/gemm_tiled.rs](examples/gemm/kernels/src/gemm_tiled.rs)
- [examples/gemm/kernels/src/lib.rs](examples/gemm/kernels/src/lib.rs)
- [examples/gemm/src/main.rs](examples/gemm/src/main.rs)
- [examples/i128_demo/Cargo.toml](examples/i128_demo/Cargo.toml)
- [examples/vecadd/Cargo.toml](examples/vecadd/Cargo.toml)
- [examples/vecadd/build.rs](examples/vecadd/build.rs)
- [examples/vecadd/src/main.rs](examples/vecadd/src/main.rs)
- [samples/README.md](samples/README.md)

</details>



The Rust-GPU `rust-cuda` project provides a comprehensive suite of examples and samples to demonstrate how to author, build, and execute GPU kernels using Rust. These range from basic "Hello World" style vector additions to complex ports of official NVIDIA CUDA samples.

The repository is organized into two primary directories for learning:
- `examples/`: Focuses on idiomatic Rust-CUDA patterns, including cross-crate dependency usage and complex data types like `i128`.
- `samples/`: Contains Rust ports of the official NVIDIA CUDA Samples, providing a familiar starting point for developers coming from C++.

### Example Project Structure

Most examples follow a split architecture where the host code and device code are separated into distinct crates or modules. This allows the host to use the full Rust `std` library while the device code uses `cuda_std`.

| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Build Script** | Orchestrates the compilation of Rust kernels into PTX. | `cuda_builder::CudaBuilder` [examples/vecadd/build.rs:24-35]() |
| **Kernel Crate** | Contains the GPU code marked with `#[kernel]`. | `cuda_std::kernel` [examples/gemm/kernels/src/gemm_naive.rs:4-25]() |
| **Host Application** | Manages GPU context, memory transfers, and kernel launches. | `cust::launch!`, `cust::quick_init` [examples/vecadd/src/main.rs:120-178]() |

### Build and Execution Flow

The following diagram illustrates how the `CudaBuilder` integrates with the Cargo build process to produce a runnable GPU application.

**Build-Time to Runtime Bridge**
```mermaid
graph TD
    subgraph "Build Phase (Cargo)"
        A["build.rs"] -- "uses" --> B["cuda_builder::CudaBuilder"]
        B -- "compiles" --> C["kernels/src/lib.rs"]
        C -- "generates" --> D["OUT_DIR/kernels.ptx"]
    end

    subgraph "Runtime Phase (Host Binary)"
        E["src/main.rs"] -- "include_str!" --> D
        E -- "calls" --> F["cust::Module::from_ptx"]
        F -- "calls" --> G["cust::launch!"]
        G -- "executes on" --> H["NVIDIA GPU"]
    end
```
Sources: [examples/vecadd/build.rs:24-35](), [examples/vecadd/src/main.rs:13-152]()

---

## Core Examples

The `examples/` directory showcases end-to-end kernel authoring patterns. These examples demonstrate how to handle various challenges, such as shared memory synchronization, 128-bit integers, and using external crates within a GPU kernel.

*   **vecadd**: The entry-point example. It demonstrates basic `cust` initialization, memory allocation via `DeviceBuffer`, and the `launch!` macro [examples/vecadd/src/main.rs:154-191]().
*   **gemm**: A more advanced example comparing naive and tiled matrix multiplication. It highlights the use of `#[address_space(shared)]` for collaborative loading into shared memory [examples/gemm/kernels/src/gemm_tiled.rs:50-85]().
*   **i128_demo**: Showcases the backend's ability to emulate 128-bit integer operations on hardware that does not natively support them [examples/README.md:16-19]().
*   **sha2_crates_io**: A significant demonstration of Rust's portability, running the standard `sha2` crate on the GPU without modification [examples/README.md:20-25]().

For details, see [Core Examples](#11.1).

**Sources:** [examples/README.md:1-37](), [examples/gemm/kernels/src/gemm_tiled.rs:33-101]()

---

## NVIDIA CUDA Samples Ports

The `samples/` directory contains Rust translations of the official [NVIDIA cuda-samples](https://github.com/NVIDIA/cuda-samples). These are intended to show that `cust` and `cuda_std` provide a feature-complete alternative to the C++ CUDA toolkit.

**System Mapping: C++ CUDA to Rust-CUDA**
```mermaid
graph LR
    subgraph "NVIDIA C++ Sample"
        CA["cudaMalloc"]
        CB["<<< grid, block >>>"]
        CC["__global__"]
        CD["__shared__"]
    end

    subgraph "Rust-CUDA Port"
        RA["cust::memory::DeviceBuffer"]
        RB["cust::launch!"]
        RC["cuda_std::kernel"]
        RD["cuda_std::address_space(shared)"]
    end

    CA -.-> RA
    CB -.-> RB
    CC -.-> RC
    CD -.-> RD
```
Sources: [examples/gemm/kernels/src/gemm_tiled.rs:8-51](), [examples/vecadd/src/main.rs:178-186]()

These samples cover:
*   **Introduction**: Basic API usage and environment setup.
*   **Async API**: Demonstrating overlapping computation and memory transfers using `cust::stream::Stream` [examples/gemm/src/main.rs:52-54]().
*   **Matrix Multiplication**: Comparing Rust-authored kernels against hardware-vendor libraries like `cuBLAS` (via the `blastoff` crate) [examples/gemm/src/main.rs:67-101]().

For details, see [NVIDIA CUDA Samples Ports](#11.2).

**Sources:** [samples/README.md:1-5](), [examples/gemm/src/main.rs:67-71]()

---

# Page: Core Examples

# Core Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/optix/examples/path_tracer/src/common.rs](crates/optix/examples/path_tracer/src/common.rs)
- [crates/optix/examples/path_tracer/src/viewer.rs](crates/optix/examples/path_tracer/src/viewer.rs)
- [examples/README.md](examples/README.md)
- [examples/assets/path_tracer.png](examples/assets/path_tracer.png)
- [examples/gemm/Cargo.toml](examples/gemm/Cargo.toml)
- [examples/gemm/build.rs](examples/gemm/build.rs)
- [examples/gemm/kernels/Cargo.toml](examples/gemm/kernels/Cargo.toml)
- [examples/gemm/kernels/src/gemm_naive.rs](examples/gemm/kernels/src/gemm_naive.rs)
- [examples/gemm/kernels/src/gemm_tiled.rs](examples/gemm/kernels/src/gemm_tiled.rs)
- [examples/gemm/kernels/src/lib.rs](examples/gemm/kernels/src/lib.rs)
- [examples/gemm/src/main.rs](examples/gemm/src/main.rs)
- [examples/i128_demo/Cargo.toml](examples/i128_demo/Cargo.toml)
- [examples/i128_demo/kernels/src/lib.rs](examples/i128_demo/kernels/src/lib.rs)
- [examples/vecadd/Cargo.toml](examples/vecadd/Cargo.toml)
- [examples/vecadd/build.rs](examples/vecadd/build.rs)
- [examples/vecadd/src/main.rs](examples/vecadd/src/main.rs)

</details>



The `examples/` directory contains several projects demonstrating the end-to-end workflow of authoring, compiling, and launching Rust-based GPU kernels. These examples showcase everything from basic vector operations to complex memory tiling and integration with existing ecosystem crates.

## 1. Vector Addition (`vecadd`)

The `vecadd` example is the foundational demonstration of the Rust-CUDA toolchain. It performs element-wise addition of two random vectors.

### Build and Launch Pipeline
The example uses `cuda_builder` in its `build.rs` to compile the kernel source into PTX [examples/vecadd/build.rs:24-35](). The host application then loads this PTX at runtime. A unique feature of this example is its use of `cust_raw` to capture detailed JIT (Just-In-Time) compilation logs from the NVIDIA driver [examples/vecadd/src/main.rs:15-84]().

### Kernel Implementation
The kernel uses standard `cuda_std` thread indexing to map work to GPU threads. The host code uses `cust` to manage device memory via `DeviceBuffer` and launches the kernel using the `launch!` macro [examples/vecadd/src/main.rs:178-191]().

| Component | Entity | Role |
| :--- | :--- | :--- |
| **Host Init** | `cust::quick_init` | Initializes the CUDA primary context [examples/vecadd/src/main.rs:120](). |
| **Data Transfer** | `as_dbuf` | Extension trait to copy slices to GPU `DeviceBuffer` [examples/vecadd/src/main.rs:156-157](). |
| **Execution** | `launch!` | Type-safe macro for configuring grid/block and arguments [examples/vecadd/src/main.rs:178](). |

### Data Flow: Vector Addition
This diagram illustrates how the host orchestrates data movement and kernel execution.

**Host-to-Device Vector Addition Flow**
```mermaid
graph TD
    subgraph "Host (CPU)"
        H_LHS["lhs: Vec<f32>"]
        H_RHS["rhs: Vec<f32>"]
        H_OUT["out: Vec<f32>"]
        LOAD["load_ptx_with_log"]
    end

    subgraph "CUDA Driver / JIT"
        PTX["kernels.ptx"]
        MOD["CUmodule"]
    end

    subgraph "Device (GPU)"
        D_LHS["lhs_gpu: DeviceBuffer"]
        D_RHS["rhs_gpu: DeviceBuffer"]
        D_OUT["out_buf: DeviceBuffer"]
        KERN["vecadd kernel"]
    end

    H_LHS -- "as_dbuf()" --> D_LHS
    H_RHS -- "as_dbuf()" --> D_RHS
    PTX -- "cuModuleLoadDataEx" --> LOAD
    LOAD -- "Module::from_ptx" --> MOD
    MOD -- "module.get_function" --> KERN
    
    D_LHS & D_RHS --> KERN
    KERN --> D_OUT
    D_OUT -- "copy_to" --> H_OUT
```
**Sources:** [examples/vecadd/src/main.rs:15-196](), [examples/vecadd/build.rs:24-35]()

---

## 2. General Matrix Multiplication (`gemm`)

The `gemm` example demonstrates two different implementation strategies for matrix multiplication: a naive approach and a high-performance tiled approach using shared memory.

### Naive vs. Tiled Implementation
1.  **`gemm_naive`**: Each thread calculates one element of the result matrix $C$ by iterating through a row of $A$ and a column of $B$ [examples/gemm/kernels/src/gemm_naive.rs:25-46](). This results in poor memory coalescing.
2.  **`gemm_tiled`**: Uses `#[address_space(shared)]` to declare on-chip shared memory tiles [examples/gemm/kernels/src/gemm_tiled.rs:50-53](). Threads collaboratively load data into these tiles, synchronized by `thread::sync_threads()` [examples/gemm/kernels/src/gemm_tiled.rs:85]().

### Shared Memory Pattern
The tiled kernel highlights the use of `MaybeUninit` for shared memory, as GPU shared memory is not automatically initialized [examples/gemm/kernels/src/gemm_tiled.rs:45-53]().

**Tiled Memory Access Mapping**
```mermaid
graph LR
    subgraph "Global Memory"
        GM_A["mat_a (Global)"]
        GM_B["mat_b (Global)"]
    end

    subgraph "Thread Block (Shared Memory)"
        TILE_A["TILE_A: [MaybeUninit<f32>; 256]"]
        TILE_B["TILE_B: [MaybeUninit<f32>; 256]"]
        SYNC["thread::sync_threads()"]
    end

    subgraph "Compute"
        REG["Thread Registers (sum)"]
    end

    GM_A -- "Collaborative Load" --> TILE_A
    GM_B -- "Collaborative Load" --> TILE_B
    TILE_A & TILE_B --> SYNC
    SYNC --> REG
    REG -- "Accumulate" --> REG
```
**Sources:** [examples/gemm/kernels/src/gemm_tiled.rs:50-94]()

---

## 3. 128-bit Integer Demo (`i128_demo`)

This example serves as a technical validation of the `rustc_codegen_nvvm` backend's ability to handle 128-bit integers (`u128`/`i128`).

### Implementation Details
Since PTX and the underlying LLVM 7.1 environment do not have native 128-bit registers, the compiler backend emulates these operations. The `i128_ops` kernel performs a comprehensive suite of tests including:
*   Arithmetic: `wrapping_add`, `wrapping_sub`, `wrapping_mul` [examples/i128_demo/kernels/src/lib.rs:33-35]().
*   Bitwise: `and`, `xor`, `shl`, `shr` [examples/i128_demo/kernels/src/lib.rs:36-40]().
*   Division/Remainder: Both signed (`sdiv`) and unsigned (`udiv`) operations [examples/i128_demo/kernels/src/lib.rs:41-44]().

**Sources:** [examples/i128_demo/kernels/src/lib.rs:5-46]()

---

## 4. External Crate Integration (`sha2_crates_io`)

This example demonstrates the "Holy Grail" of Rust-GPU programming: running unmodified code from `crates.io` on the GPU.

### Workflow
The project pulls in the standard `sha2` crate. Because `sha2` is written in pure Rust and does not depend on `std` (it is `no_std` compatible), the `rust-cuda` compiler can compile it directly to PTX.
*   **Identical Results**: The example runs the same hashing logic on both the CPU and the GPU to verify that the results are bit-identical [examples/README.md:20-25]().
*   **Portability**: It showcases that cryptographic primitives and other logic-heavy crates can be offloaded to the GPU without rewriting the algorithms in a C-like DSL.

**Sources:** [examples/README.md:20-25]()

---

## 5. Interactive Path Tracer

While technically located in the `optix` crate, this example demonstrates the most advanced integration of the system.

### Key Features
*   **Hybrid Rendering**: Uses `cuda_builder` to compile kernels for the GPU while simultaneously using the same code as a standard library for CPU-side reference rendering [examples/README.md:34-37]().
*   **GUI Integration**: Combines `glium` (OpenGL) for display, `imgui` for the user interface [crates/optix/examples/path_tracer/src/viewer.rs:2-18](), and `cust` for GPU acceleration.
*   **Camera Control**: Implements a complex `CameraController` that processes window events to update the `Viewport` shared between host and device [crates/optix/examples/path_tracer/src/common.rs:35-128]().

**Sources:** [crates/optix/examples/path_tracer/src/viewer.rs:77-126](), [crates/optix/examples/path_tracer/src/common.rs:8-32]()

---

# Page: NVIDIA CUDA Samples Ports

# NVIDIA CUDA Samples Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/README.md](samples/README.md)
- [samples/introduction/async_api/Cargo.toml](samples/introduction/async_api/Cargo.toml)
- [samples/introduction/async_api/build.rs](samples/introduction/async_api/build.rs)
- [samples/introduction/async_api/kernels/Cargo.toml](samples/introduction/async_api/kernels/Cargo.toml)
- [samples/introduction/async_api/kernels/src/lib.rs](samples/introduction/async_api/kernels/src/lib.rs)
- [samples/introduction/async_api/src/main.rs](samples/introduction/async_api/src/main.rs)
- [samples/introduction/matmul/Cargo.toml](samples/introduction/matmul/Cargo.toml)
- [samples/introduction/matmul/build.rs](samples/introduction/matmul/build.rs)
- [samples/introduction/matmul/kernels/Cargo.toml](samples/introduction/matmul/kernels/Cargo.toml)
- [samples/introduction/matmul/kernels/src/lib.rs](samples/introduction/matmul/kernels/src/lib.rs)
- [samples/introduction/matmul/src/main.rs](samples/introduction/matmul/src/main.rs)

</details>



The `samples/` directory contains Rust ports of official NVIDIA CUDA samples, demonstrating how to use `rust-cuda` to implement industry-standard GPU algorithms and patterns. These samples serve as both functional tests and educational resources for developers transitioning from C++ CUDA to Rust.

## Async API Sample

The `async_api` sample demonstrates two key capabilities of the CUDA driver API: measuring GPU execution time using events and enabling concurrent CPU-GPU operations through asynchronous streams [samples/introduction/async_api/src/main.rs:1-6]().

### Implementation Details
The host code utilizes `cust` to manage the lifecycle of asynchronous operations. It uses `Stream` with `StreamFlags::NON_BLOCKING` to allow the CPU to continue execution while the GPU processes the queue [samples/introduction/async_api/src/main.rs:41-41]().

**Key Components:**
*   **Events**: `Event` objects are recorded into the stream to mark the start and end of GPU work [samples/introduction/async_api/src/main.rs:49-50]().
*   **Asynchronous Memory Transfers**: Data is moved using `async_copy_from` and `async_copy_to`, which do not block the host thread [samples/introduction/async_api/src/main.rs:71-74, 96-99]().
*   **Non-blocking Synchronization**: The host uses `stop_event.query()` in a loop to perform work (incrementing a counter) while waiting for the GPU to finish [samples/introduction/async_api/src/main.rs:107-109]().

### Data Flow: Async API
The following diagram illustrates the interaction between the CPU host thread and the GPU stream.

**Host-Device Concurrency Flow**
```mermaid
sequenceDiagram
    participant CPU as "Host (CPU)"
    participant Stream as "CUDA Stream (GPU)"
    participant Event as "CUDA Event"

    CPU->>Stream: async_copy_from(host_a -> device_a)
    CPU->>Stream: launch!(increment)
    CPU->>Stream: async_copy_to(device_a -> host_a)
    CPU->>Event: record(stop_event)
    
    loop While stop_event.query() != Ready
        CPU->>CPU: increment counter (CPU Work)
    end

    Stream-->>Event: Signal Ready
    CPU->>CPU: Calculate elapsed time
```
Sources: [samples/introduction/async_api/src/main.rs:70-118]()

### Kernel Implementation
The kernel `increment` uses `cuda_std` to calculate the global thread index and modify memory [samples/introduction/async_api/kernels/src/lib.rs:8-17]().

Sources: [samples/introduction/async_api/src/main.rs](), [samples/introduction/async_api/kernels/src/lib.rs]()

---

## Matrix Multiplication Sample

The `matmul` sample provides a high-performance implementation of matrix multiplication using shared memory tiling and the Kahan summation algorithm for numerical stability [samples/introduction/matmul/src/main.rs:1-7]().

### Implementation Details
The sample uses `cuda_std::glam::USizeVec2` for dimension management and `cust::launch!` for kernel execution [samples/introduction/matmul/src/main.rs:9-13]().

**Key Features:**
*   **Shared Memory Tiling**: The kernel defines `static mut` arrays with the `#[address_space(shared)]` attribute to cache matrix tiles, significantly reducing global memory traffic [samples/introduction/matmul/kernels/src/lib.rs:35-41]().
*   **Kahan Summation**: To handle potential precision loss in large matrices, the kernel implements Kahan summation to track a `kahan_correction_factor` during the accumulation of the dot product [samples/introduction/matmul/kernels/src/lib.rs:58-68]().
*   **Synchronization**: `cuda_std::thread::sync_threads()` is used to ensure all threads in a block have finished loading data into shared memory before computation begins, and finished computation before the next tile is loaded [samples/introduction/matmul/kernels/src/lib.rs:52, 71]().

### Entity Mapping: MatMul Logic
This diagram maps the high-level matrix multiplication concepts to the specific code entities used in the implementation.

**Matrix Multiplication Code Entities**
```mermaid
graph TD
    subgraph "Host Space (main.rs)"
        DB_A["DeviceBuffer (d_a)"]
        DB_B["DeviceBuffer (d_b)"]
        DB_C["DeviceBuffer (d_c)"]
        Launch["launch!(matrix_mul_cuda)"]
    end

    subgraph "Device Space (kernels/src/lib.rs)"
        Kernel["matrix_mul_cuda"]
        SharedA["#[address_space(shared)] A_MATRIX"]
        SharedB["#[address_space(shared)] B_MATRIX"]
        Kahan["kahan_correction_factor"]
        Sync["cuda_std::thread::sync_threads()"]
    end

    Launch --> Kernel
    Kernel --> SharedA
    Kernel --> SharedB
    SharedA -- "tile load" --> Kernel
    SharedB -- "tile load" --> Kernel
    Kernel --> Kahan
    Kahan -- "stable sum" --> DB_C
```
Sources: [samples/introduction/matmul/src/main.rs:40-77](), [samples/introduction/matmul/kernels/src/lib.rs:10-80]()

### Performance Measurement
The host code measures performance by running the kernel for `N_ITER` (300) iterations and calculating GFlop/s based on the elapsed time between two `Event` records [samples/introduction/matmul/src/main.rs:86-122]().

Sources: [samples/introduction/matmul/src/main.rs](), [samples/introduction/matmul/kernels/src/lib.rs]()

---

## Build Configuration

Both samples share a standardized build pipeline using `cuda_builder`.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| **Build Script** | Invokes `CudaBuilder` to compile the `kernels` directory into PTX. | [samples/introduction/matmul/build.rs:13-16]() |
| **Crate Type** | Kernel crates must be `cdylib` to be compatible with the NVVM backend. | [samples/introduction/matmul/kernels/Cargo.toml:10-10]() |
| **PTX Inclusion** | The host binary includes the generated PTX at compile time using `include_str!`. | [samples/introduction/matmul/src/main.rs:18-18]() |

Sources: [samples/introduction/matmul/build.rs](), [samples/introduction/matmul/Cargo.toml](), [samples/introduction/matmul/src/main.rs]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer.json](.devcontainer.json)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [crates/cuda_std/src/atomic.rs](crates/cuda_std/src/atomic.rs)
- [crates/cuda_std/src/atomic/intrinsics.rs](crates/cuda_std/src/atomic/intrinsics.rs)
- [crates/cuda_std/src/atomic/mid.rs](crates/cuda_std/src/atomic/mid.rs)
- [crates/cuda_std/src/lib.rs](crates/cuda_std/src/lib.rs)
- [crates/cuda_std/src/thread.rs](crates/cuda_std/src/thread.rs)
- [crates/cust/CHANGELOG.md](crates/cust/CHANGELOG.md)
- [crates/cust/Cargo.toml](crates/cust/Cargo.toml)
- [crates/cust/src/memory/mod.rs](crates/cust/src/memory/mod.rs)
- [crates/gpu_rand/src/lib.rs](crates/gpu_rand/src/lib.rs)
- [crates/nvvm/src/lib.rs](crates/nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/allocator.rs](crates/rustc_codegen_nvvm/src/allocator.rs)
- [crates/rustc_codegen_nvvm/src/const_ty.rs](crates/rustc_codegen_nvvm/src/const_ty.rs)
- [crates/rustc_codegen_nvvm/src/context.rs](crates/rustc_codegen_nvvm/src/context.rs)
- [crates/rustc_codegen_nvvm/src/init.rs](crates/rustc_codegen_nvvm/src/init.rs)
- [crates/rustc_codegen_nvvm/src/lib.rs](crates/rustc_codegen_nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/mono_item.rs](crates/rustc_codegen_nvvm/src/mono_item.rs)
- [crates/rustc_codegen_nvvm/src/ty.rs](crates/rustc_codegen_nvvm/src/ty.rs)
- [guide/src/SUMMARY.md](guide/src/SUMMARY.md)
- [guide/src/cuda/gpu_computing.md](guide/src/cuda/gpu_computing.md)
- [guide/src/faq.md](guide/src/faq.md)
- [guide/src/guide/compute_capabilities.md](guide/src/guide/compute_capabilities.md)
- [guide/src/guide/kernel_abi.md](guide/src/guide/kernel_abi.md)
- [guide/src/introduction.md](guide/src/introduction.md)
- [guide/src/nvvm/README.md](guide/src/nvvm/README.md)
- [guide/src/nvvm/backends.md](guide/src/nvvm/backends.md)
- [guide/src/nvvm/debugging.md](guide/src/nvvm/debugging.md)
- [guide/src/nvvm/nvvm.md](guide/src/nvvm/nvvm.md)
- [guide/src/nvvm/ptxgen.md](guide/src/nvvm/ptxgen.md)
- [guide/src/nvvm/types.md](guide/src/nvvm/types.md)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/compiletests/Cargo.toml](tests/compiletests/Cargo.toml)
- [tests/compiletests/README.md](tests/compiletests/README.md)
- [tests/compiletests/src/main.rs](tests/compiletests/src/main.rs)
- [tests/compiletests/ui/lang/compile_fail.stderr](tests/compiletests/ui/lang/compile_fail.stderr)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



This page provides definitions for terms, abbreviations, and domain-specific concepts used throughout the Rust-CUDA codebase. It serves as a technical reference for engineers onboarding to the project.

## Core Concepts

### NVVM (NVIDIA Virtual Machine)
The compiler backend infrastructure provided by NVIDIA. In this project, `libnvvm` is used to translate a subset of LLVM IR into PTX (Parallel Thread Execution) code.
*   **Code Pointer**: The `nvvm` crate provides safe bindings to this library [crates/nvvm/src/lib.rs:1-12]().
*   **Implementation**: `rustc_codegen_nvvm` acts as a `rustc` backend that generates LLVM IR compatible with NVVM's constraints [crates/rustc_codegen_nvvm/src/lib.rs:85-108]().

### PTX (Parallel Thread Execution)
A low-level virtual machine and instruction set architecture (ISA) used by NVIDIA GPUs. Rust code is ultimately compiled to PTX before being loaded onto the GPU.
*   **Code Pointer**: PTX assembly can be used directly via `asm!` in `cuda_std` [crates/cuda_std/src/atomic/intrinsics.rs:9-11]().

### Compute Capability
An architecture version number (e.g., `compute_70`, `compute_80`) that defines the features supported by a specific NVIDIA GPU hardware generation.
*   **Code Pointer**: Architectures are defined in the `NvvmArch` enum [crates/nvvm/src/lib.rs:145-153]().
*   **Build System**: `CudaBuilder` uses these to target specific hardware [tests/compiletests/src/main.rs:15-19]().

---

## Codebase Entities

### CodegenCx (Codegen Context)
The primary state container for the `rustc_codegen_nvvm` backend. It holds references to the LLVM module, context, and caches for types and constants.
*   **Code Pointer**: [crates/rustc_codegen_nvvm/src/context.rs:48-108]().

### cust (CUDA Rust)
The high-level host-side library for managing CUDA contexts, memory, and kernel launches. It is a reboot of the `rustacuda` project.
*   **Code Pointer**: [crates/cust/src/lib.rs]().
*   **Memory Management**: Handles `DeviceBox`, `DeviceBuffer`, and `UnifiedMemory` [crates/cust/src/memory/mod.rs:6-29]().

### cuda_std
The "standard library" for GPU device code. It provides Rust-friendly wrappers over PTX intrinsics and math functions.
*   **Code Pointer**: [crates/cuda_std/src/lib.rs:1-22]().

### DeviceCopy
A marker trait (and derive macro) indicating that a type is safe to be copied between the host and the GPU (i.e., it is "Plain Old Data" and contains no host-side pointers).
*   **Code Pointer**: Defined in `cust_core` and re-exported by `cust` [crates/cust/src/memory/mod.rs:95-97]().

---

## Technical Jargon & Abbreviations

| Term | Definition |
| :--- | :--- |
| **CTA** | Cooperative Thread Array. The PTX term for a **Thread Block**. |
| **Grid** | A collection of Thread Blocks launched together in a single kernel execution [crates/cuda_std/src/thread.rs:32-35](). |
| **Warp** | A group of 32 threads that execute in SIMT (Single Instruction, Multiple Thread) fashion [crates/cuda_std/src/thread.rs:74](). |
| **RAUW** | Replace All Uses With. An LLVM operation used during codegen to update references to globals or constants [crates/rustc_codegen_nvvm/src/context.rs:67-71](). |
| **HtoD / DtoH** | Host-to-Device and Device-to-Host memory transfers [crates/cust/CHANGELOG.md:78-80](). |
| **Unified Memory** | Memory addressable by both CPU and GPU, managed by the driver [crates/cust/src/memory/mod.rs:15-24](). |

---

## System Data Flow

The following diagram illustrates the transformation of Rust source code into executable GPU kernels.

**Rust-CUDA Compilation Pipeline**
```mermaid
graph TD
    subgraph "Host Space (Rust Toolchain)"
        RS["Rust Source (.rs)"] -- "rustc + rustc_codegen_nvvm" --> LLVM["LLVM IR (Subset)"]
        LLVM -- "libnvvm (NVIDIA)" --> PTX["PTX Assembly"]
    end

    subgraph "Runtime Space (cust)"
        PTX -- "Module::from_ptx" --> MOD["CUmodule"]
        MOD -- "Function::launch" --> KERNEL["GPU Execution"]
    end

    subgraph "Code Entities"
        RS_PTR["crates/cuda_std"]
        BACKEND["crates/rustc_codegen_nvvm"]
        NVVM_WRAP["crates/nvvm"]
        CUST_PTR["crates/cust"]
    end

    RS -.-> RS_PTR
    LLVM -.-> BACKEND
    PTX -.-> NVVM_WRAP
    MOD -.-> CUST_PTR
```
**Sources**: [crates/rustc_codegen_nvvm/src/lib.rs:85-108](), [crates/nvvm/src/lib.rs:1-2]()

---

## Memory Hierarchy Mapping

This diagram maps Rust types in the `cust` and `cuda_std` crates to their physical locations and CUDA concepts.

**Memory Type Association**
```mermaid
graph LR
    subgraph "Host Memory"
        LB["LockedBuffer<T>"] -- "Pinned" --> RAM["Host RAM"]
    end

    subgraph "Device Memory"
        DB["DeviceBuffer<T>"] -- "Global Mem" --> VRAM["GPU VRAM"]
        DS["shared_array!"] -- "Shared Mem" --> SM["SRAM (Per Block)"]
    end

    subgraph "Unified Space"
        UB["UnifiedBuffer<T>"] -- "Managed" --> MG["Managed Memory"]
    end

    MG -.-> RAM
    MG -.-> VRAM
```
**Sources**: [crates/cust/src/memory/mod.rs:6-58](), [crates/cuda_std/src/lib.rs:47-48]()

---

## Compiler Internal Types

The `rustc_codegen_nvvm` backend uses several internal structures to map Rust semantics to NVVM requirements.

### Address Spaces
CUDA uses specific integer IDs for memory segments. The backend must map Rust pointers to these during LLVM IR generation.
*   **Generic**: 0
*   **Global**: 1
*   **Shared**: 3
*   **Constant**: 4
*   **Local**: 5
*   **Code Pointer**: [crates/rustc_codegen_nvvm/src/context.rs:13-14]().

### i128 Emulation
Since older LLVM versions (like LLVM 7 used by NVVM) do not natively support 128-bit integers effectively for PTX, the backend emulates them using vector types.
*   **Implementation**: `remapped_integer_args` maps `i128` to `<2 x i64>` [crates/rustc_codegen_nvvm/src/context.rs:61-65]().

**Sources**: [crates/rustc_codegen_nvvm/src/context.rs:48-108](), [crates/rustc_codegen_nvvm/src/ty.rs:5-9]()