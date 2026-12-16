<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 7 FFI and Low-Level Bindings · fetched 2026-11-17 -->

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

