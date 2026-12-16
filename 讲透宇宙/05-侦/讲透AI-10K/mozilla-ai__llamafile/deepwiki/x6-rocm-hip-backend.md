<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · extra page ROCm/HIP Backend · fetched 2026-11-19 -->

# ROCm/HIP Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/patches/ggml_include_ggml-cuda.h.patch](llama.cpp.patches/patches/ggml_include_ggml-cuda.h.patch)
- [llamafile/cuda.bat](llamafile/cuda.bat)
- [llamafile/cuda.sh](llamafile/cuda.sh)
- [llamafile/cuda_parallel.bat](llamafile/cuda_parallel.bat)
- [llamafile/rocm.bat](llamafile/rocm.bat)
- [llamafile/rocm.sh](llamafile/rocm.sh)
- [llamafile/rocm_parallel.bat](llamafile/rocm_parallel.bat)

</details>



The ROCm/HIP Backend provides GPU acceleration for AMD graphics cards through AMD's ROCm (Radeon Open Compute) platform and HIP (Heterogeneous-compute Interface for Portability) API. This backend enables llamafile to offload tensor operations to AMD GPUs for faster inference by dynamically compiling or loading GGML CUDA kernels translated for AMD hardware.

**Scope**: This page covers AMD GPU support implementation, including runtime architecture detection, dynamic compilation using `hipcc`, and DSO (Dynamic Shared Object) loading via `cosmo_dlopen`.

---

## Overview

The ROCm/HIP backend provides a portable abstraction layer that allows llamafile to run CUDA-based compute kernels on AMD GPUs. The system treats the `ggml-cuda` source as a dual-purpose codebase that is compiled with `hipcc` to target AMD's discrete and integrated GPUs.

### System Architecture and Data Flow

```mermaid
graph TB
    subgraph "ROCm/HIP Integration"
        FLAG_GPU["FLAG_gpu<br/>(LLAMAFILE_GPU_AMD)"]
        DETECTION["llamafile_has_amd_gpu()"]
        CUDA_C["llamafile/cuda.c<br/>CudaBackend struct"]
    end
    
    subgraph "Compilation Path"
        HIPCC_FIND["Find hipcc<br/>/opt/rocm/bin/hipcc"]
        ARCH_DETECT["Detect gfx arch<br/>--offload-arch=gfx1100,..."]
        COMPILE_SH["rocm.sh / rocm.bat<br/>Parallel Compilation"]
        TINYBLAS["tinyblas.cu<br/>Custom Kernels"]
        DSO_OUTPUT["ggml-rocm.so/dll"]
    end
    
    subgraph "Runtime Loading"
        DLOPEN["cosmo_dlopen()<br/>Load Shared Object"]
        DLSYM["cosmo_dlsym()<br/>Import Symbols"]
        IMPORT["Import: ggml_backend_cuda_init<br/>Import: ggml_backend_cuda_reg"]
        REGISTER["ggml_backend_register()<br/>Register with GGML"]
    end
    
    FLAG_GPU --> DETECTION
    DETECTION --> CUDA_C
    CUDA_C --> HIPCC_FIND
    HIPCC_FIND --> ARCH_DETECT
    ARCH_DETECT --> COMPILE_SH
    TINYBLAS --> COMPILE_SH
    COMPILE_SH --> DSO_OUTPUT
    DSO_OUTPUT --> DLOPEN
    DLOPEN --> DLSYM
    DLSYM --> IMPORT
    IMPORT --> REGISTER
```

**Sources**: [llamafile/cuda.c:20-28](), [llamafile/rocm.sh:20-31](), [llamafile/rocm.bat:3-13]()

---

## Backend Selection and Initialization

The system manages the ROCm backend through the `CudaBackend` structure. This structure is shared with the CUDA implementation but switches logic based on the `is_amd` boolean flag.

### Code Entity Space: CudaBackend Structure

The following diagram maps the logical components of the ROCm backend to the specific members of the `CudaBackend` struct defined in the source.

```mermaid
classDiagram
    class CudaBackend {
        +bool supported
        +bool is_amd
        +atomic_uint once
        +void* lib_handle
        +ggml_backend_t backend_init(int device)
        +ggml_backend_reg_t backend_reg()
        +int get_device_count()
        +void get_device_description(int device, char* desc, size_t size)
        +void log_set(callback, user_data)
    }
    
    CudaBackend --|> LinkCuda : "Populated by cosmo_dlsym"
    CudaBackend --|> TryLoadPrebuiltDso : "Loads /zip/ or app dir"
    CudaBackend --|> ggml_backend_cuda_init : "Maps to DSO symbol"
```

**Key Initialization Logic**:
1. **DSO Discovery**: The system first attempts to load a pre-built DSO from the embedded ZIP filesystem (`/zip/ggml-rocm.so` on Linux/macOS or `/zip/ggml-rocm.dll` on Windows) or the local application directory [llamafile/cuda.c:163-194]().
2. **Extraction**: If a bundled DSO is found, it is extracted to the local `.llamafile` cache directory because `cosmo_dlopen` cannot execute directly from the ZIP [llamafile/cuda.c:170-193]().
3. **Symbol Linking**: The `LinkCuda` function uses `cosmo_dlsym` to map local function pointers (like `g_cuda.backend_init`) to the symbols exported by the ROCm DSO (e.g., `ggml_backend_cuda_init`) [llamafile/cuda.c:120-161]().

**Sources**: [llamafile/cuda.c:56-70](), [llamafile/cuda.c:120-161](), [llamafile/cuda.c:163-194]()

---

## GPU Architecture Detection and Targeting

AMD GPUs are targeted using the `--offload-arch` flag. The build system targets a wide range of architectures by default to ensure portability across different generations of Radeon hardware.

### Supported Architectures in rocm.sh and rocm.bat

The build scripts explicitly target the following architectures to maximize compatibility:

| Flag | Architecture | Typical Hardware |
|------|--------------|------------------|
| `gfx906` | Vega 20 | Radeon VII, Instinct MI50 [llamafile/rocm.sh:88](), [llamafile/rocm.bat:97]() |
| `gfx942` | CDNA 3 | AMD Instinct MI300X/MI300A [llamafile/rocm.sh:96](), [llamafile/rocm.bat:98]() |
| `gfx1030` | RDNA 2 | RX 6800, 6900 XT [llamafile/rocm.sh:89](), [llamafile/rocm.bat:99]() |
| `gfx1031` | RDNA 2 | RX 6700 series [llamafile/rocm.sh:90](), [llamafile/rocm.bat:100]() |
| `gfx1032` | RDNA 2 | RX 6600 series [llamafile/rocm.sh:91](), [llamafile/rocm.bat:101]() |
| `gfx1100` | RDNA 3 | RX 7900 XTX [llamafile/rocm.sh:92](), [llamafile/rocm.bat:102]() |
| `gfx1101` | RDNA 3 | RX 7800 series [llamafile/rocm.sh:93](), [llamafile/rocm.bat:103]() |
| `gfx1102` | RDNA 3 | RX 7600 series [llamafile/rocm.sh:94](), [llamafile/rocm.bat:104]() |
| `gfx1103` | RDNA 3 | Ryzen 7000 Mobile (Phoenix) [llamafile/rocm.sh:95](), [llamafile/rocm.bat:105]() |

**Sources**: [llamafile/rocm.sh:87-108](), [llamafile/rocm.bat:96-121]()

---

## Compilation Process

When a pre-built DSO is not available, llamafile can compile the ROCm backend at runtime if `hipcc` (Linux) or `clang++.exe` (Windows ROCm SDK) is detected.

### The rocm.sh / rocm.bat Build Pipeline

The scripts automate the parallel compilation of the GGML ROCm backend, combining core GGML CUDA source with llamafile's `tinyblas` kernels.

1. **Environment Setup**:
    - **Linux**: Detects `hipcc` at `/opt/rocm/bin/hipcc` or via `ROCM_PATH` [llamafile/rocm.sh:48-56]().
    - **Windows**: Detects `clang++.exe` via `HIP_PATH` or by searching `C:\Program Files\AMD\ROCm\*` [llamafile/rocm.bat:80-94]().
2. **TinyBLAS Integration**: Copies `tinyblas.h`, `tinyblas.cu`, and `tinyblas-compat.h` to the build directory [llamafile/rocm.sh:82-85](), [llamafile/rocm.bat:124-126]().
3. **Compiler Flags**:
    - `-DGGML_USE_HIP=1`: Enables HIP-specific code paths in GGML [llamafile/rocm.sh:123](), [llamafile/rocm.bat:135]().
    - `-DGGML_USE_TINYBLAS=1`: Opts for llamafile's optimized GEMM kernels over standard hipBLAS [llamafile/rocm.sh:125](), [llamafile/rocm.bat:135]().
    - `-fPIC -shared`: Required for creating the dynamic library [llamafile/rocm.sh:113]().
    - `--offload-compress`: Shrinks the resulting fat binary by compressing device code [llamafile/rocm.sh:128](), [llamafile/rocm.bat:138]().
4. **Parallel Compilation**:
    - **Linux**: Uses `compile_gpu_sources_parallel` to build `.cu` files using multiple CPU cores [llamafile/rocm.sh:138]().
    - **Windows**: Uses a small C job runner (`parallel.exe`) to manage concurrent compilation [llamafile/rocm_parallel.bat:108-116]().
5. **Linking**: Combines object files into the final `ggml-rocm.so` or `ggml-rocm.dll` [llamafile/rocm.sh:148](), [llamafile/rocm.bat:214]().

**Sources**: [llamafile/rocm.sh:47-151](), [llamafile/rocm.bat:80-216](), [llamafile/rocm_parallel.bat:108-116]()

---

## TinyBLAS and Cross-Platform Abstraction

Llamafile uses a custom BLAS implementation called **TinyBLAS** to provide high-performance matrix multiplication without the heavy dependency of the full ROCm/hipBLAS library.

### TinyBLAS Integration Logic

```mermaid
graph LR
    subgraph "llamafile/tinyblas.cu"
        KERNELS["Matrix Mult Kernels<br/>(Warp Tiling)"]
    end
    
    subgraph "GGML Integration"
        GGML_CUDA["ggml-cuda.cu"]
        COMPAT["tinyblas-compat.h"]
    end
    
    KERNELS --> COMPAT
    COMPAT --> GGML_CUDA
    
    subgraph "Build Defines"
        USE_HIP["-DGGML_USE_HIP=1"]
        USE_TINY["-DGGML_USE_TINYBLAS=1"]
    end
    
    USE_HIP --> GGML_CUDA
    USE_TINY --> GGML_CUDA
```

The `tinyblas-compat.h` header provides the necessary shims to make TinyBLAS kernels compatible with the GGML CUDA backend, allowing the same high-level logic to run on both NVIDIA and AMD hardware by simply switching the compiler from `nvcc` to `hipcc` [llamafile/rocm.sh:123-125](), [llamafile/rocm.bat:135]().

**Sources**: [llamafile/rocm.sh:123-125](), [llamafile/rocm.bat:135](), [llamafile/cuda.c:20-28]()

---

## Runtime Loading and Symbol Mapping

The backend is loaded dynamically at runtime using Cosmopolitan's `cosmo_dlopen`. This allows the main llamafile executable to remain small while loading the heavy GPU-specific code only when needed.

### Function Mapping Table

| Logical Function | DSO Symbol | Purpose |
|------------------|------------|---------|
| `g_cuda.backend_init` | `ggml_backend_cuda_init` | Initializes the ROCm backend for a specific device index [llamafile/cuda.c:132](). |
| `g_cuda.backend_reg` | `ggml_backend_cuda_reg` | Returns the backend registration structure for GGML [llamafile/cuda.c:135](). |
| `g_cuda.get_device_count` | `ggml_backend_cuda_get_device_count` | Detects the number of available AMD GPUs [llamafile/cuda.c:138](). |
| `g_cuda.log_set` | `ggml_log_set` | Redirects ROCm backend logging to the llamafile logger [llamafile/cuda.c:145](). |

**Sources**: [llamafile/cuda.c:120-161](), [llama.cpp.patches/patches/ggml_include_ggml-cuda.h.patch:1-14]()

---

