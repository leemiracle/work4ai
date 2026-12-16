<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page CUDA Runtime · fetched 2026-11-17 -->

# CUDA Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/zml-smi/platforms/nvml/BUILD.bazel](bin/zml-smi/platforms/nvml/BUILD.bazel)
- [platforms/cpu/cpu.bzl](platforms/cpu/cpu.bzl)
- [platforms/cpu/packages.lock.json](platforms/cpu/packages.lock.json)
- [platforms/cpu/packages.yaml](platforms/cpu/packages.yaml)
- [platforms/cuda/BUILD.bazel](platforms/cuda/BUILD.bazel)
- [platforms/cuda/compat_probe.zig](platforms/cuda/compat_probe.zig)
- [platforms/cuda/cuda.bzl](platforms/cuda/cuda.bzl)
- [platforms/cuda/packages.lock.json](platforms/cuda/packages.lock.json)
- [platforms/cuda/packages.yaml](platforms/cuda/packages.yaml)
- [platforms/cuda/zmlxcuda.zig](platforms/cuda/zmlxcuda.zig)
- [platforms/metal/metal.bzl](platforms/metal/metal.bzl)
- [platforms/neuron/BUILD.bazel](platforms/neuron/BUILD.bazel)
- [platforms/neuron/neuron.bzl](platforms/neuron/neuron.bzl)
- [platforms/neuron/requirements.lock.txt](platforms/neuron/requirements.lock.txt)
- [platforms/rocm/BUILD.bazel](platforms/rocm/BUILD.bazel)
- [platforms/rocm/rocm.bzl](platforms/rocm/rocm.bzl)
- [platforms/tpu/BUILD.bazel](platforms/tpu/BUILD.bazel)
- [zml/Compiler.zig](zml/Compiler.zig)

</details>



## Purpose and Scope

This document describes ZML's CUDA runtime support, which enables execution on NVIDIA GPUs through the PJRT (Portable JAX Runtime) plugin interface. The CUDA runtime provides hardware acceleration for tensor operations by integrating NVIDIA's CUDA Toolkit, cuDNN, NCCL, and related libraries into a self-contained sandbox environment.

For general information about ZML's multi-accelerator architecture, see [Hardware Acceleration](3.3). For details about PJRT interface abstractions, see [PJRT Interface](3.1). For ROCm/AMD GPU support, see [ROCm Runtime](3.3.3).

Sources: [platforms/cuda/cuda.bzl:1-20](), [platforms/cuda/cuda.zig:1-15]()

## Architecture Overview

The CUDA runtime follows a plugin-based architecture where all NVIDIA dependencies are isolated in a sandbox directory structure, loaded dynamically at runtime without requiring system-wide CUDA installations.

### High-Level Architecture (Code Entity Space)

```mermaid
graph TB
    subgraph "ApplicationLayer"
        APP["zml.Context.init()"]
        CUDA_ZIG["platforms/cuda/cuda.zig"]
    end
    
    subgraph "PJRTPluginLayer"
        LIBPJRT["libpjrt_cuda.so"]
        SHIM["platforms/cuda/zmlxcuda.zig::<br/>zmlxcuda_dlopen"]
    end
    
    subgraph "SandboxDirectory"
        CUDART["libcudart.so.13"]
        CUBLAS["libcublas.so.13<br/>libcublasLt.so.13"]
        CUDNN["libcudnn*.so.9"]
        NCCL["libnccl.so.2"]
        NVRTC["libnvrtc.so.13"]
        PTXAS["bin/ptxas<br/>bin/nvlink"]
    end
    
    subgraph "NVIDIAHardware"
        GPU["/dev/nvidiactl<br/>/dev/dxg"]
    end
    
    APP --> CUDA_ZIG
    CUDA_ZIG -->|"setupXlaGpuCudaDirFlag()"| ENV["XLA_FLAGS env var"]
    CUDA_ZIG -->|"pjrt.Api.loadFrom()"| LIBPJRT
    
    LIBPJRT -->|"$ORIGIN rpath"| SHIM
    LIBPJRT -->|"$ORIGIN rpath"| CUDART
    LIBPJRT --> CUBLAS
    LIBPJRT --> CUDNN
    LIBPJRT --> NCCL
    LIBPJRT --> NVRTC
    
    LIBPJRT -->|"runtime compilation"| PTXAS
    
    SHIM -->|"zmlxcuda_dlopen"| GPU
    CUDART --> GPU
```

Sources: [platforms/cuda/zmlxcuda.zig:5-28](), [platforms/cuda/cuda.zig:61-130]()

### Component Responsibilities

| Component | File/Target | Purpose |
|-----------|-------------|---------|
| **libpjrt_cuda.so** | Downloaded from GitHub releases | XLA PJRT plugin for CUDA execution |
| **libzmlxcuda.so.0** | [platforms/cuda/BUILD.bazel:10-19]() | Shim library for `dlopen` interception and path redirection |
| **Sandbox Directory** | [platforms/cuda/cuda.bzl:37-170]() | Self-contained NVIDIA dependency tree |
| **cuda.bzl** | [platforms/cuda/cuda.bzl:1-170]() | Bazel extension for dependency management and redistributable fetching |

Sources: [platforms/cuda/cuda.bzl:37-170](), [platforms/cuda/BUILD.bazel:10-19]()

## NVIDIA Dependencies

ZML downloads NVIDIA redistributable packages directly from `developer.download.nvidia.com` rather than requiring system-wide CUDA installations. This ensures reproducible builds and version consistency across different host environments.

### Version Matrix

| Library | Version | Source |
|---------|---------|--------|
| **CUDA Toolkit** | 13.3.0 | NVIDIA CUDA Redistributable [platforms/cuda/cuda.bzl:9-10]() |
| **cuDNN** | 9.24.0 | NVIDIA cuDNN Redistributable [platforms/cuda/cuda.bzl:14-15]() |
| **NVSHMEM** | 3.6.5 | NVIDIA NVSHMEM Redistributable [platforms/cuda/cuda.bzl:18-19]() |

Sources: [platforms/cuda/cuda.bzl:8-20]()

### CUDA Toolkit Components

The following CUDA packages are extracted from the redistributable archives and exposed as Bazel targets in [platforms/cuda/cuda.bzl:37-170]():

```mermaid
graph LR
    subgraph "CudaToolkitPackages"
        CUDART["cuda_cudart<br/>libcudart.so.13<br/>cuda.h"]
        CUPTI["cuda_cupti<br/>libcupti.so.13"]
        NVTX["cuda_nvtx<br/>libnvtx3interop.so"]
        NVCC["cuda_nvcc<br/>ptxas, nvlink"]
        NVVM["libnvvm<br/>cicc, libdevice.10.bc"]
        NVRTC["cuda_nvrtc<br/>libnvrtc.so.13"]
        CUBLAS["libcublas<br/>libcublas.so.13"]
        CUFFT["libcufft<br/>libcufft.so.12"]
        CUSOLVER["libcusolver<br/>libcusolver.so.12"]
        CUSPARSE["libcusparse<br/>libcusparse.so.12"]
        NVJITLINK["libnvjitlink<br/>libnvJitLink.so.13"]
    end
    
    CUDART -.->|"Device management"| GPU["NVIDIA GPU"]
    CUBLAS -.->|"Linear algebra"| GPU
    NVRTC -.->|"Runtime compilation"| NVCC
```

Sources: [platforms/cuda/cuda.bzl:37-170]()

### cuDNN and Multi-GPU Libraries

| Package | Libraries | Purpose |
|---------|-----------|---------|
| **cuDNN** | `libcudnn*.so.9` (9 libraries) | Deep learning primitives [platforms/cuda/cuda.bzl:173-188]() |
| **NVSHMEM** | `libnvshmem_host.so.3`, `nvshmem_transport_ibrc.so.5` | PGAS-style multi-GPU communication [platforms/cuda/cuda.bzl:191-202]() |

Sources: [platforms/cuda/cuda.bzl:172-202]()

## Runtime Initialization and Loading

The `platforms/cuda/cuda.zig` file handles the runtime discovery and initialization of the CUDA PJRT plugin.

### Loading Sequence

1. **Detection**: The runtime checks for NVIDIA devices via available device driver nodes [platforms/cuda/cuda.zig:1-30]().
2. **Compatibility Probe**: It runs `bin/compat_probe` ([platforms/cuda/compat_probe.zig:1-39](), [platforms/cuda/BUILD.bazel:4-8]()) to determine if CUDA compatibility libraries are required.
3. **Environment Configuration**: It sets the `XLA_FLAGS` environment variable to include `--xla_gpu_cuda_data_dir`, pointing to the sandbox.
4. **Plugin Loading**: It loads the PJRT API dynamically.

Sources: [platforms/cuda/cuda.zig:1-130](), [platforms/cuda/compat_probe.zig:1-39]()

## Sandbox Assembly and Patchelf Modifications

The sandbox directory is constructed by Bazel build rules, which use `patchelf` to modify the PJRT plugin and then aggregate all dependencies into a single directory tree.

### Patchelf and Interception Architecture (Code Entity Space)

```mermaid
graph LR
    ORIGINAL["libpjrt_cuda.so<br/>(original)"]
    PATCHELF["bazel:patchelf.bzl<br/>patchelf rule"]
    MODIFIED["libpjrt_cuda.so<br/>(modified)"]
    
    ORIGINAL --> PATCHELF
    
    PATCHELF -->|"add_needed"| NEEDED["DT_NEEDED:<br/>libzmlxcuda.so.0"]
    PATCHELF -->|"rename_dynamic_symbols"| RENAME["dlopen →<br/>platforms/cuda/zmlxcuda.zig::zmlxcuda_dlopen"]
    PATCHELF -->|"set_rpath"| RPATH["RPATH: $ORIGIN"]
    
    NEEDED --> MODIFIED
    RENAME --> MODIFIED
    RPATH --> MODIFIED
```

Sources: [platforms/cuda/cuda.bzl:76-83](), [platforms/cuda/zmlxcuda.zig:5-28]()

### Runtime Library Interception (`zmlxcuda`)

The `zmlxcuda_dlopen` function in `platforms/cuda/zmlxcuda.zig` acts as a traffic controller for library loading. It maps generic library names (e.g., `libcublas.so`) to their versioned counterparts in the sandbox (e.g., `libcublas.so.13`) using a `std.StaticStringMap` [platforms/cuda/zmlxcuda.zig:6-16](). It prepends the absolute path of the current shared object directory using `stdx.process.selfSharedObjectDirPath()` to ensure the correct library is loaded from the sandbox [platforms/cuda/zmlxcuda.zig:18-25]().

Sources: [platforms/cuda/zmlxcuda.zig:5-28]()

### Final Sandbox Structure

The redistributables are organized into a layout expected by the PJRT plugin:
- `lib/*`: Shared libraries (`libcudart.so.13`, `libcublas.so.13`, `libnccl.so.2`, etc.) [platforms/cuda/cuda.bzl:56-169]()
- `bin/*`: Tools such as `ptxas` and `nvlink` [platforms/cuda/cuda.bzl:125-133]()
- `compat/*`: Compatibility drivers (`libcuda.so.1`, etc.) patched with `$ORIGIN` rpaths [platforms/cuda/cuda.bzl:29-100]()

Sources: [platforms/cuda/cuda.bzl:29-170]()

## Linker and Build Configuration

The `libpjrt_cuda` library is linked with specific options to ensure correct behavior during lazy loading, utilizing `-Wl,-z,lazy` to defer function call resolution until invocation. This allows downstream consumers to resolve weak symbols dynamically through the sandbox mechanisms.

Sources: [platforms/cuda/BUILD.bazel:1-64]()

---

