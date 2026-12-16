<!-- source: DeepWiki mcp.deepwiki.com · repo LeelaChessZero/lc0 · page 2 Building and Installation · fetched 2026-11-13 -->

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [build.cmd](build.cmd)
- [build.sh](build.sh)
- [install_openSUSE_lc0.sh](install_openSUSE_lc0.sh)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [openSUSE_install.md](openSUSE_install.md)
- [pyproject.toml](pyproject.toml)
- [src/neural/backends/cuda/cutlass_kernels.cu](src/neural/backends/cuda/cutlass_kernels.cu)
- [src/utils/cache-old.h](src/utils/cache-old.h)
- [src/utils/cache.h](src/utils/cache.h)
- [subprojects/cutlass.wrap](subprojects/cutlass.wrap)
- [subprojects/packagefiles/cutlass/meson.build](subprojects/packagefiles/cutlass/meson.build)
- [third_party/fused_multi_head_attention/CMakeLists.txt](third_party/fused_multi_head_attention/CMakeLists.txt)
- [third_party/fused_multi_head_attention/debug_utils.h](third_party/fused_multi_head_attention/debug_utils.h)

</details>



## Purpose and Scope

This page provides an overview of the build process, dependencies, and installation methods for Lc0 across different platforms. It covers the Meson build system architecture, dependency requirements, backend detection, and basic build commands. For detailed platform-specific instructions, see [Linux and macOS Build Process](#2.2) and [Windows Build Process](#2.3). For information about the build system's internal architecture, see [Build System Architecture](#2.1).

## Build System Overview

Lc0 uses the [Meson build system](https://mesonbuild.com/) (version ≥0.60) with Ninja as the backend [meson.build:17-19](). The build is configured through `meson.build` and `meson_options.txt`, which together define compilation options, backend detection logic, and conditional compilation paths.

The build system supports:
- Multiple neural network backends (CUDA, cuDNN, ONNX, OpenCL, Metal, SYCL, CPU-based BLAS) [README.md:42-43]()
- Conditional compilation based on available libraries [meson.build:241-796]()
- Cross-platform builds (Windows, Linux, macOS) [README.md:48-115]()
- Multiple C++ compilers (MSVC, GCC ≥10, Clang ≥12) [README.md:44-45]()

**Key Build Files:**

| File | Purpose |
|------|---------|
| `meson.build` | Main build configuration, backend detection, compilation rules [meson.build:1-210]() |
| `meson_options.txt` | User-configurable build options (backends, paths, features) [meson_options.txt:1-262]() |
| `build.sh` | Wrapper script for Unix-like systems [build.sh:1-36]() |
| `build.cmd` | Wrapper script for Windows [build.cmd:1-86]() |

Sources: [meson.build:1-210](), [meson_options.txt:1-262](), [README.md:36-47](), [build.sh:1-36](), [build.cmd:1-86]()

## Build System Flow

The following diagram associates build stages with the script entities and configuration files that drive them.

### Build Logic to Code Entity Mapping
```mermaid
graph TB
    subgraph "User Interface"
        CLI_SH["build.sh"]
        CLI_CMD["build.cmd"]
        OPTS["meson_options.txt"]
    end
    
    subgraph "Configuration Phase"
        MESON["meson.build"]
        GEN_PB["compile_proto.py"]
        VER_GEN["src/version.cc"]
    end
    
    subgraph "Backend Detection (meson.build)"
        CUDA_DET["check: cc.find_library('cudart')"]
        ONNX_DET["check: dependency('onnxruntime')"]
        BLAS_DET["check: get_option('blas')"]
        SYCL_DET["check: get_option('sycl')"]
    end
    
    subgraph "Compilation Phase"
        CPP_FILES["common_files + files"]
        NVCC["CUDA Kernels (.cu)"]
        LD["Linker (cc.find_library)"]
    end
    
    CLI_SH --> MESON
    CLI_CMD --> MESON
    OPTS --> MESON
    
    MESON --> GEN_PB
    MESON --> VER_GEN
    
    MESON --> CUDA_DET
    MESON --> ONNX_DET
    MESON --> BLAS_DET
    MESON --> SYCL_DET
    
    CUDA_DET --> NVCC
    ONNX_DET --> CPP_FILES
    BLAS_DET --> CPP_FILES
    
    NVCC --> LD
    CPP_FILES --> LD
    LD --> BIN["lc0 executable"]
```
Sources: [meson.build:51-106](), [meson.build:128-202](), [build.sh:20-30](), [build.cmd:69-85](), [meson_options.txt:51-100]()

## Core Dependencies

### Required Dependencies

| Dependency | Purpose | Minimum Version |
|------------|---------|-----------------|
| C++ Compiler | Compilation | GCC 10, Clang 12, MSVC 2019 16.11 [README.md:44-45]() |
| Meson | Build system | 0.60 [meson.build:19-19]() |
| Ninja | Build backend | Required by Meson [README.md:40-41]() |
| Python 3 | Meson runtime & Protobuf scripts | Required [README.md:40-41]() |
| zlib | Compression for weights | [meson.build:38-38]() |
| Abseil | Hash maps and utilities | [meson.build:210-210]() |

### Backend-Specific Dependencies

| Backend | Libraries | Configuration Options |
|---------|-----------|----------------------|
| **CUDA** | CUDA Toolkit, cuBLAS | `-Dplain_cuda=true` [meson_options.txt:86-89]() |
| **cuDNN** | cuDNN Library | `-Dcudnn=true` [meson_options.txt:81-84]() |
| **ONNX** | ONNX Runtime | `-Donnx=true` [meson_options.txt:201-204]() |
| **OpenBLAS** | OpenBLAS | `-Dopenblas=true` [meson_options.txt:116-119]() |
| **DNNL** | Intel oneDNN | `-Ddnnl=true` [meson_options.txt:126-129]() |
| **SYCL** | Intel oneAPI | `-Dsycl=l0|amd|nvidia` [meson_options.txt:221-225]() |

Sources: [meson.build:52-116](), [README.md:40-47](), [meson_options.txt:1-225]()

## Backend Registration and Selection

Backends are not just hard-linked; they are part of a factory system. The build system determines which source files are included in the `files` array based on the enabled options in `meson_options.txt`.

### Backend Discovery and Registration
```mermaid
graph LR
    subgraph "Source Space"
        REG["src/neural/register.cc"]
        FACT["src/neural/factory.cc"]
        WRAP["src/neural/wrapper.cc"]
    end
    
    subgraph "Build Space (meson.build)"
        OPT_CUDA["option('plain_cuda')"]
        OPT_ONNX["option('onnx')"]
        OPT_BLAS["option('blas')"]
    end
    
    subgraph "Entity Space"
        CUDA_NET["CudaNetwork"]
        ONNX_NET["OnnxNetwork"]
        BLAS_NET["BlasNetwork"]
    end
    
    OPT_CUDA -- "if true" --> CUDA_NET
    OPT_ONNX -- "if true" --> ONNX_NET
    OPT_BLAS -- "if true" --> BLAS_NET
    
    CUDA_NET -- "REGISTER_NETWORK" --> REG
    ONNX_NET -- "REGISTER_NETWORK" --> REG
    BLAS_NET -- "REGISTER_NETWORK" --> REG
    
    REG --> FACT
    FACT --> WRAP
```
Sources: [meson.build:133-141](), [meson.build:162-168](), [meson_options.txt:81-139]()

### Configuration Options

Key build options that can be passed to Meson via `-D<option>=<value>`:

- **Backend Toggles**: `cudnn`, `plain_cuda`, `onnx`, `opencl`, `metal`, `sycl`, `onednn`.
- **Optimization**: `native_arch` (uses `-march=native`) [meson.build:31-33](), `popcnt`, `f16c`, `neon` [meson_options.txt:151-170]().
- **Paths**: `cuda_path`, `cudnn_include`, `onnx_libdir`, `openblas_libdirs` [meson_options.txt:1-45]().

## Build Process by Platform

### Linux and macOS
Users typically run the `build.sh` script [build.sh:1-36](). It defaults to a `release` build type and creates a directory at `build/release` [build.sh:14-18]().
- For details, see [Linux and macOS Build Process](#2.2).

### Windows
Windows users use `build.cmd` [build.cmd:1-86](). This script detects the Visual Studio version (2017, 2019, or 2022) and configures the environment using `vcvarsall.bat` [build.cmd:42-54](). It generates a `.sln` file for use with `msbuild` or the Visual Studio IDE [build.cmd:84-85]().
- For details, see [Windows Build Process](#2.3).

## Version Management

The build system automatically extracts version information from Git. It uses `git rev-parse --short HEAD` to generate a `BUILD_IDENTIFIER` [meson.build:79-101](). This identifier is written to `build_id.h` and compiled into the engine [meson.build:105-106]().
- For details, see [Version Management](#2.4).

Sources: [meson.build:75-106](), [README.md:12-14](), [build.sh:1-36](), [build.cmd:1-86]()

---

