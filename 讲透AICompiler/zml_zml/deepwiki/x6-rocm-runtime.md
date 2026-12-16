<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page ROCm Runtime · fetched 2026-11-17 -->

# ROCm Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/cpu/BUILD.bazel](platforms/cpu/BUILD.bazel)
- [platforms/cpu/cpu.bzl](platforms/cpu/cpu.bzl)
- [platforms/cuda/cuda.bzl](platforms/cuda/cuda.bzl)
- [platforms/cuda/libzml_cuda.BUILD.bazel](platforms/cuda/libzml_cuda.BUILD.bazel)
- [platforms/cuda/zmlxcuda.zig](platforms/cuda/zmlxcuda.zig)
- [platforms/metal/metal.bzl](platforms/metal/metal.bzl)
- [platforms/rocm/libzml_rocm.BUILD.bazel](platforms/rocm/libzml_rocm.BUILD.bazel)
- [platforms/rocm/merge_amdgpu_ids.zig](platforms/rocm/merge_amdgpu_ids.zig)
- [platforms/rocm/packages.lock.json](platforms/rocm/packages.lock.json)
- [platforms/rocm/packages.yaml](platforms/rocm/packages.yaml)
- [platforms/rocm/rocm.bzl](platforms/rocm/rocm.bzl)
- [zml/Compiler.zig](zml/Compiler.zig)

</details>



## Purpose and Scope

The ROCm Runtime provides AMD GPU acceleration support for ZML through the PJRT interface. This document describes the ROCm PJRT plugin integration, including package management via Bazel, custom symbol interception via `zmlxrocm` to handle runtime pathing and file access, bytecode selection for specific GPU architectures (GFX), and hermetic sandbox assembly.

For information about other hardware backends, see CPU Runtime ([3.3.1]()), CUDA Runtime ([3.3.2]()), and TPU/Neuron Runtimes ([3.3.4]()). For the general PJRT abstraction layer, see [3.1]().

---

## Overview

The ROCm runtime enables ZML to execute models on AMD GPUs using the ROCm software stack. The implementation follows a plugin architecture where the PJRT plugin (`libpjrt_rocm.so`) and all ROCm dependencies are bundled in a hermetic sandbox directory. At runtime, ZML dynamically loads the plugin from this sandbox, eliminating system-level ROCm installation requirements.

**Key Features:**
- **Hermetic deployment**: Managed via Bazel-integrated APT package fetching and sandbox assembly.
- **Symbol Interception**: Uses `zmlxrocm` to override `dlopen`, `fopen64`, and `pthread_attr_setstacksize` for path redirection and compatibility.
- **Architecture Selection**: Filters GPU kernel bytecodes (GFX) at build time to reduce binary size.
- **Dynamic Loading**: Discovers and initializes the PJRT API from the local runfiles.

Sources: [platforms/rocm/rocm.zig:1-64](), [platforms/rocm/rocm.bzl:1-160]()

---

## Architecture Overview

The ROCm runtime bridges the high-level ZML `Platform` API to the AMD hardware via the PJRT C API.

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | File Location |
| :--- | :--- | :--- |
| **Runtime Loader** | `pub fn load` | [platforms/rocm/rocm.zig:35-64]() |
| **Interposer Library** | `zmlxrocm` | [platforms/rocm/zmlxrocm.zig:5-67]() |
| **Sandbox Assembly** | `copy_to_directory(name = "sandbox", ...)` | [platforms/rocm/libzml_rocm.BUILD.bazel:40-116]() |
| **Package Definition** | `_UBUNTU_PACKAGES` / `_rocm_base_build_files` | [platforms/rocm/rocm.bzl:23-27](), [platforms/rocm/rocm.bzl:88-160]() |
| **Symbol Renaming** | `rename_dynamic_symbols` | [platforms/rocm/rocm.bzl:37-40](), [platforms/rocm/libzml_rocm.BUILD.bazel:13-15]() |
| **ID Merging Tool** | `zig_binary(name = "merge_amdgpu_ids", ...)` | [platforms/rocm/libzml_rocm.BUILD.bazel:19-22]() |

### Data Flow Diagram

```mermaid
graph TD
    subgraph "ZML Application Space"
        ZmlPlat["zml.Platform"]
        RocmZig["platforms/rocm/rocm.zig"]
    end

    subgraph "Hermetic Sandbox (@libpjrt_rocm//:sandbox)"
        PJRT_SO["lib/libpjrt_rocm.so"]
        ZMLX_SO["lib/libzmlxrocm.so.0"]
        ROCm_Libs["ROCm Shared Libs<br/>(hip, rocblas, rccl, etc)"]
        GFX_Files["GPU Bytecode<br/>(amdgcn/*.bc, *.co)"]
        AMDGPU_IDS["share/libdrm/amdgpu.ids"]
    end

    subgraph "Hardware / Kernel"
        KFD["/dev/kfd"]
        DRI["/dev/dri"]
    end

    ZmlPlat -->|"calls load()"| RocmZig
    RocmZig -->|"checks"| KFD
    RocmZig -->|"checks"| DRI
    RocmZig -->|"dlopen"| PJRT_SO
    
    PJRT_SO -->|"depends on"| ZMLX_SO
    PJRT_SO -->|"links"| ROCm_Libs
    ROCm_Libs -->|"loads"| GFX_Files
    
    ZMLX_SO -.->|"intercepts dlopen/fopen/pthread"| ROCm_Libs
    AMDGPU_IDS -.->|"Device Metadata"| ROCm_Libs
```

Sources: [platforms/rocm/rocm.zig:35-64](), [platforms/rocm/libzml_rocm.BUILD.bazel:40-116](), [platforms/rocm/rocm.bzl:12-15]()

---

## Symbol Interception with zmlxrocm

ROCm libraries often have hardcoded paths or rely on standard system `dlopen` behavior that doesn't respect ZML's hermetic sandbox. ZML solves this using `zmlxrocm`, a Zig-based shared library that provides interception routines.

### Interception Mechanism

ZML uses `patchelf` during the build process to rename standard library calls in the ROCm binaries to `zmlxrocm` equivalents.

1.  **`dlopen` Interception**: Renamed to `zmlxrocm_dlopen`. This allows ZML to control how secondary ROCm libraries are discovered within the sandbox by prepending the shared object directory path [platforms/rocm/zmlxrocm.zig:5-24]().
2.  **`fopen64` Interception**: Renamed to `zmlxrocm_fopen64`. This redirects file access, specifically for `amdgpu.ids`, to sandboxed resources [platforms/rocm/zmlxrocm.zig:26-41]().
3.  **`pthread_attr_setstacksize` Interception**: Renamed to `zmlxrocm_pthread_attr_setstacksize`. This ensures a minimum stack size of 1 MiB for ROCm helper threads, avoiding glibc rejections on certain systems [platforms/rocm/zmlxrocm.zig:56-67]().

**Code Configuration in `rocm.bzl`:**
The `patchelf` utility is applied to various ROCm packages to inject these redirects via the `_rocm_dlopen_patchelf` helper [platforms/rocm/rocm.bzl:29-42]():
- `rocm-core`, `rocprofiler-register`: `dlopen` -> `zmlxrocm_dlopen` [platforms/rocm/rocm.bzl:94-96]()
- `hipblas`, `rocroller`: `dlopen` -> `zmlxrocm_dlopen` [platforms/rocm/rocm.bzl:100-106]()
- `libzml_rocm.so`: `dlopen` -> `zmlxrocm_dlopen` [platforms/rocm/libzml_rocm.BUILD.bazel:13-15]()

The interposer itself is defined in `platforms/rocm/zmlxrocm.zig` and compiled as `libzmlxrocm.so.0` [platforms/rocm/BUILD.bazel:9-22]().

Sources: [platforms/rocm/zmlxrocm.zig:5-67](), [platforms/rocm/rocm.bzl:29-106](), [platforms/rocm/libzml_rocm.BUILD.bazel:7-17]()

---

## Package Management and Sandbox Assembly

ZML uses a Bazel module extension to fetch ROCm dependencies as Debian archives (`.deb`) and extract them into a usable structure.

### Dependency Specification

Dependencies are defined using ROCm version `10.1` [platforms/rocm/rocm.bzl:12](). The mapping of packages is handled in `rocm.bzl` and locked in `packages.lock.json` [platforms/rocm/packages.lock.json:1-90]().

- **Ubuntu Packages**: `llvm-libunwind1`, `libatomic1`, and `libdrm-common` [platforms/rocm/rocm.bzl:23-27]().
- **ROCm Packages**: `amdsmi`, `rocm-core`, `blas`, `dnn`, `fft`, `llvm`, `profiler`, `rccl`, `runtime`, `solver`, and `sparse` [platforms/rocm/rocm.bzl:88-160]().

### Sandbox Construction

The `copy_to_directory` rule in `libzml_rocm.BUILD.bazel` assembles the final runtime environment [platforms/rocm/libzml_rocm.BUILD.bazel:40-116](). It performs prefix replacement to flatten the complex Debian directory structure.

| Source Prefix | Target Directory | Description |
| :--- | :--- | :--- |
| `amdhip` | `lib` | HIP Runtime |
| `lib/llvm/lib` | `lib` | LLVM Libraries |
| `lib/llvm/amdgcn` | `amdgcn` | ROCm Device Libs |
| `amdgpu.ids` | `share/libdrm/amdgpu.ids` | Merged Device IDs |
| `usr/lib/x86_64-linux-gnu` | `lib` | System Shared Libs |

### Device ID Merging
ROCm requires an `amdgpu.ids` file for device identification. ZML merges the IDs from `libdrm-common` and Mesa using a custom Zig tool `merge_amdgpu_ids.zig` via a `run_binary` rule [platforms/rocm/libzml_rocm.BUILD.bazel:24-38]().

Sources: [platforms/rocm/libzml_rocm.BUILD.bazel:24-116](), [platforms/rocm/rocm.bzl:12-27](), [platforms/rocm/merge_amdgpu_ids.zig:1-73]()

---

## GPU Architecture Selection (GFX)

ROCm libraries contain compiled kernels for different GPU architectures (e.g., `gfx90a`, `gfx942`). ZML manages these via `_family_runfile_labels` and `_glob_filegroup` helpers in `rocm.bzl` [platforms/rocm/rocm.bzl:44-62]().

The build system filters these runfiles based on the package family (blas, dnn, fft, rccl) to ensure only relevant bytecodes are included in the final distribution [platforms/rocm/rocm.bzl:64-86]().

```mermaid
graph LR
    subgraph "Build Configuration"
        ROCM_Enabled["//platforms:rocm.enabled"]
    end

    subgraph "Package Selection"
        Blas_Run["@amdrocm-blas//:runfiles"]
        Dnn_Run["@amdrocm-dnn//:runfiles"]
        LLVM_Run["@amdrocm-llvm//:rocm_device_libs_runfiles"]
    end

    ROCM_Enabled -->|True| Blas_Run
    ROCM_Enabled -->|True| Dnn_Run
    ROCM_Enabled -->|True| LLVM_Run
```

Sources: [platforms/rocm/rocm.bzl:44-86](), [platforms/rocm/libzml_rocm.BUILD.bazel:49-64](), [platforms/rocm/BUILD.bazel:45-49]()

---

## Runtime Initialization

The `platforms/rocm/rocm.zig` file manages the lifecycle of the ROCm backend.

### Initialization Steps

1.  **Availability Check**: `isEnabled()` checks for the `ZML_RUNTIME_ROCM` C define, which is set via the `:libpjrt_rocm` dependency in the build graph [platforms/rocm/rocm.zig:12-14](), [platforms/rocm/BUILD.bazel:30-35]().
2.  **Device Discovery**: The runtime attempts to find AMD hardware by checking for `/dev/kfd` and `/dev/dri` [platforms/rocm/rocm.zig:16-19]().
3.  **Runfiles Resolution**: It uses the Bazel runfiles library to find the `sandbox` directory [platforms/rocm/rocm.zig:51-57]().
4.  **Plugin Loading**: It constructs the path to `libpjrt_rocm.so` and loads it using `pjrt.Api.loadFrom(path)` [platforms/rocm/rocm.zig:59-63]().

Sources: [platforms/rocm/rocm.zig:12-64](), [platforms/rocm/BUILD.bazel:30-35]()

---

