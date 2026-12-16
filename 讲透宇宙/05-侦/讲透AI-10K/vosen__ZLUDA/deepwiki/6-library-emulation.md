<!-- source: DeepWiki mcp.deepwiki.com · repo vosen/ZLUDA · page 6 Library Emulation · fetched 2026-11-19 -->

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

