<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 1 Overview · fetched 2026-11-17 -->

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

