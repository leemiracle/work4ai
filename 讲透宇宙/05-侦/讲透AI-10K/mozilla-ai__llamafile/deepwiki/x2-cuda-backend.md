<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · extra page CUDA Backend · fetched 2026-11-19 -->

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/patches/ggml_include_ggml-cuda.h.patch](llama.cpp.patches/patches/ggml_include_ggml-cuda.h.patch)
- [llama.cpp.patches/patches/ggml_src_ggml-cuda_ggml-cuda.cu.patch](llama.cpp.patches/patches/ggml_src_ggml-cuda_ggml-cuda.cu.patch)
- [llamafile/cuda.bat](llamafile/cuda.bat)
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/cuda.sh](llamafile/cuda.sh)
- [llamafile/cuda_parallel.bat](llamafile/cuda_parallel.bat)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/rocm.bat](llamafile/rocm.bat)
- [llamafile/rocm_parallel.bat](llamafile/rocm_parallel.bat)

</details>



## Purpose and Scope

This document describes the CUDA backend implementation in llamafile, which provides GPU acceleration for NVIDIA GPUs (via CUDA) and AMD GPUs (via ROCm/HIP). The CUDA backend uses a dynamic loading strategy where it attempts to load pre-built shared objects (DSOs) bundled within the executable or located in specific system directories. It targets architectures from Pascal through Hopper for NVIDIA, and various GFX architectures for AMD.

For information about the Metal backend for Apple Silicon, see [4.3.3](). For details about GPU matrix multiplication kernels (tinyBLAS), see [4.3.4](). For the general backend architecture abstraction, see [4.1]().

## Architecture Overview

The CUDA backend operates through a multi-stage initialization process that determines GPU availability and handles dynamic linking via `cosmo_dlopen`. Unlike the Metal backend, which JIT-compiles sources at runtime, the CUDA backend focuses on loading pre-compiled DSOs (`ggml-cuda.so` or `ggml-cuda.dll`) to avoid the overhead of `nvcc` or `hipcc` during standard execution.

### CUDA Backend Initialization Flow

```mermaid
flowchart TD
    Start["llamafile_has_cuda()"]
    CheckOnce["cosmo_once(&g_cuda.once, ImportCuda)"]
    CheckGPU{"FLAG_gpu allows<br/>CUDA/AMD?"}
    
    subgraph Loading_Logic ["ImportCudaImpl (llamafile/cuda.c)"]
        TryCuda["TryGpuBackend(cuda_dso, LinkCudaNvidia)"]
        TryRocm["TryGpuBackend(rocm_dso, LinkCudaAmd)"]
        Probe["gpu_backend_probe() / oop"]
    end

    LinkDSO["gpu_backend_link()"]
    Register["gpu_backend_register()"]
    
    Success["g_cuda.supported = true"]
    Fail["Return false"]
    
    Start --> CheckOnce
    CheckOnce --> CheckGPU
    CheckGPU -->|No| Fail
    CheckGPU -->|Yes| TryCuda
    TryCuda -->|Success| Probe
    TryCuda -->|Fail| TryRocm
    TryRocm -->|Success| Probe
    TryRocm -->|Fail| Fail
    
    Probe -->|Devices Found| Register
    Register --> Success
```

**Sources:** [llamafile/cuda.c:145-148](), [llamafile/cuda.c:84-129](), [llamafile/cuda.c:76-82]()

### Code Entity Mapping

The following table maps system concepts to specific code entities within the CUDA implementation:

| System Name | Code Entity | Role |
| :--- | :--- | :--- |
| **Backend State** | `g_cuda` | Global `GpuBackend` instance holding DSO handles and function pointers [llamafile/cuda.c:44](). |
| **NVIDIA Descriptor** | `CUDA_DESC` | `GpuBackendDesc` defining CUDA-specific symbol names [llamafile/cuda.c:46-53](). |
| **AMD Descriptor** | `ROCM_DESC` | `GpuBackendDesc` defining ROCm-specific symbol names [llamafile/cuda.c:55-62](). |
| **Initialization** | `ImportCuda` | Orchestrates the loading and registration of the backend [llamafile/cuda.c:131-143](). |
| **Device Probe** | `gpu_backend_probe_oop` | Out-of-process probe for Windows to prevent driver-init crashes [llamafile/cuda.c:81](). |

**Sources:** [llamafile/cuda.c:44-82]()

## Dynamic DSO Loading

llamafile prioritizes loading pre-compiled binaries to minimize startup latency. It uses `cosmo_dlopen` (wrapped in `gpu_backend_link`) to load `.so` (Linux) or `.dll` (Windows) files.

### Search and Link Mechanics
1.  **Identity Selection**: The backend uses two descriptors (`CUDA_DESC` and `ROCM_DESC`) over a single `GpuBackend` structure. This allows it to share symbol resolution logic while distinguishing between NVIDIA and AMD at the UI level [llamafile/cuda.c:42-44]().
2.  **Dynamic Thunks**: Functions like `LinkCudaNvidia` and `LinkCudaAmd` act as thunks that pass the correct descriptor to the shared `gpu_backend_link` machinery [llamafile/cuda.c:65-71]().
3.  **Symbol Resolution**: The system resolves symbols defined in the descriptors, such as `ggml_backend_cuda_init` and `ggml_backend_cuda_get_device_count` [llamafile/cuda.c:49-51]().

### Runtime Wrappers
The CUDA backend provides wrapper functions that check for backend support before dispatching to the loaded DSO symbols:
*   `ggml_backend_cuda_init(int device)`: Calls the loaded `backend_init` pointer, handling `__ms_abi__` calling convention on Windows [llamafile/cuda.c:157-168]().
*   `ggml_backend_cuda_get_device_count()`: Dispatches to `gpu_call_device_count` [llamafile/cuda.c:170-174]().

**Sources:** [llamafile/cuda.c:157-189](), [llamafile/cuda.c:46-62]()

## Compilation and Build System

While the runtime primarily loads DSOs, llamafile includes scripts for users to compile the CUDA/ROCm backends if pre-built binaries are missing.

### NVIDIA CUDA Compilation (`cuda.sh` / `cuda.bat`)
The build scripts use `nvcc` to compile the GGML CUDA backend.
*   **Architecture Targeting**: Targets include `sm_75` (Turing), `sm_80` (Ampere), `sm_86` (Ampere Mobile), `sm_89` (Ada), and `sm_90` (Hopper). Support for Blackwell (`sm_120f`) is included when using CUDA 13+ [llamafile/cuda.sh:198-204](), [llamafile/cuda.bat:159-161]().
*   **Virtual PTX**: For minimal size builds, the script uses `compute_75` and `compute_90` virtual PTX to allow JIT-compilation on newer hardware while keeping the binary small [llamafile/cuda.sh:191-196](), [llamafile/cuda.bat:126-131]().
*   **TinyBLAS vs cuBLAS**: By default, the scripts compile with `GGML_USE_TINYBLAS`, but can be switched to `GGML_USE_NVIDIA_CUBLAS` (or `cuBLAS`) via the `--cublas` flag [llamafile/cuda.sh:142-156](), [llamafile/cuda.bat:92-102]().

### AMD ROCm Compilation (`rocm.sh` / `rocm.bat`)
The ROCm build scripts use `hipcc` (or `clang++` with HIP support) to target AMD GPUs.
*   **GFX Targets**: Targets include `gfx906` (Vega 20), `gfx942` (MI300), `gfx1030` (RDNA2), and `gfx1100`-`gfx1103` (RDNA3) [llamafile/rocm.bat:96-121]().
*   **HIP Abstraction**: Uses `-DGGML_USE_HIP=1` and `-D__HIP_PLATFORM_AMD__` to compile the shared CUDA/HIP codebase for AMD hardware [llamafile/rocm.bat:135]().
*   **Binary Size**: The `--offload-compress` flag is used to shrink the fat binary for ROCm [llamafile/rocm.bat:138]().

**Sources:** [llamafile/cuda.sh:188-212](), [llamafile/rocm.bat:96-138](), [llamafile/cuda.bat:125-161]()

## Size and Optimization Flags

The build system provides several flags to control the footprint of the resulting CUDA DSO:

| Flag | Effect | Code Reference |
| :--- | :--- | :--- |
| `--minimize-size` | Enables minimal archs, excludes IQ quants, and enables compression. | [llamafile/cuda.sh:61-66]() |
| `--no-iq-quants` | Excludes IQ quant MMQ template instances to reduce binary size. | [llamafile/cuda.sh:70-72]() |
| `--compress` | Passes `--compress-mode=size` to `nvcc` (requires CUDA >= 12.8). | [llamafile/cuda.sh:220-229]() |
| `--fa-all-quants` | Compiles all flash-attention vector quantization combinations. | [llamafile/cuda.sh:58-60]() |

**Sources:** [llamafile/cuda.sh:45-78](), [llamafile/cuda.bat:37-41]()

## Comparison with Metal Backend

Unlike the Metal backend which focuses on macOS ARM64 and performs dynamic source extraction and preprocessing, the CUDA backend relies on external toolchains (`nvcc`/`hipcc`) and external driver libraries (`nvcuda.dll`/`libcuda.so`).

| Feature | CUDA Backend | Metal Backend |
| :--- | :--- | :--- |
| **Language** | CUDA C++ / HIP | Metal Shading Language |
| **Compilers** | `nvcc` / `hipcc` | System `cc` (for dylib) + `metal` |
| **Dynamic Loading** | DSO via `cosmo_dlopen` | Dylib via `cosmo_dlopen` |
| **Self-Contained** | No (requires external driver) | Yes (includes ggml core) |
| **Compilation** | External scripts (`cuda.sh`) | In-process JIT (`metal.c`) |

**Sources:** [llamafile/cuda.c:22-31](), [llamafile/metal.c:23-31]()

## Key Files and Components

*   `llamafile/cuda.c`: Runtime dynamic loader and symbol resolver [llamafile/cuda.c:1-192]().
*   `llamafile/cuda.sh` / `cuda.bat`: Build scripts for NVIDIA GPUs [llamafile/cuda.sh:1-240](), [llamafile/cuda.bat:1-175]().
*   `llamafile/rocm.bat`: Build script for AMD GPUs on Windows [llamafile/rocm.bat:1-210]().
*   `llamafile/cuda_parallel.bat`: Parallelized Windows build using a custom C job runner [llamafile/cuda_parallel.bat:1-175]().
*   `llama.cpp.patches/patches/ggml_src_ggml-cuda_ggml-cuda.cu.patch`: Patches applied to ensure correct cross-module memory management via `free_struct` [llama.cpp.patches/patches/ggml_src_ggml-cuda_ggml-cuda.cu.patch:95-111]().

**Sources:** [llamafile/cuda.c:1-192](), [llamafile/cuda.sh:1-240](), [llamafile/rocm.bat:1-210]()

---

