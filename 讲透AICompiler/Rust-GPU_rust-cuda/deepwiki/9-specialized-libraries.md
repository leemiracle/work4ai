<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 9 Specialized Libraries · fetched 2026-11-17 -->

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

