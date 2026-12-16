<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · extra page Build Configuration and Dependencies · fetched 2026-11-19 -->

# Build Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-wheel/action.yml](.github/actions/build-wheel/action.yml)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [mlx/backend/cuda/CMakeLists.txt](mlx/backend/cuda/CMakeLists.txt)
- [mlx/backend/cuda/cholesky.cu](mlx/backend/cuda/cholesky.cu)
- [mlx/backend/cuda/compiled.cpp](mlx/backend/cuda/compiled.cpp)
- [mlx/backend/cuda/cusolver_utils.cpp](mlx/backend/cuda/cusolver_utils.cpp)
- [mlx/backend/cuda/cusolver_utils.h](mlx/backend/cuda/cusolver_utils.h)
- [mlx/backend/cuda/custom_kernel.cpp](mlx/backend/cuda/custom_kernel.cpp)
- [mlx/backend/cuda/delayload.cpp](mlx/backend/cuda/delayload.cpp)
- [mlx/backend/cuda/dirs.cpp](mlx/backend/cuda/dirs.cpp)
- [mlx/backend/cuda/indexing.cpp](mlx/backend/cuda/indexing.cpp)
- [mlx/backend/cuda/jit_module.cpp](mlx/backend/cuda/jit_module.cpp)
- [mlx/backend/cuda/jit_module.h](mlx/backend/cuda/jit_module.h)
- [mlx/backend/cuda/primitives.cpp](mlx/backend/cuda/primitives.cpp)

</details>



This document describes the CUDA backend's build system configuration, external library dependencies, dynamic library loading mechanisms, compiler settings, and JIT compilation infrastructure. For information about runtime memory management, see [4.3.2](). For details on device execution and command encoding, see [4.3.1]().

## Purpose and Scope

The CUDA backend build system and runtime initialization manage:
- Source file compilation with `.cu` (device code) and `.cpp` (host-only code) separation [mlx/backend/cuda/CMakeLists.txt:1-5]().
- Integration and dynamic loading of external libraries: CCCL, cuBLAS, cuDNN, cuSOLVER, NVRTC, and NCCL [mlx/backend/cuda/CMakeLists.txt:1-76](), [mlx/backend/cuda/delayload.cpp:29-78]().
- CUDA compiler configuration including architecture detection, optimization flags, and extended features [mlx/backend/cuda/CMakeLists.txt:129-154]().
- JIT compilation infrastructure for runtime kernel generation from embedded sources and NVRTC [mlx/backend/cuda/CMakeLists.txt:110-125](), [mlx/backend/cuda/jit_module.cpp:66-109]().
- Toolkit version-specific feature enablement based on the detected CUDA compiler version [mlx/backend/cuda/CMakeLists.txt:90-107]().

Sources: [mlx/backend/cuda/CMakeLists.txt:1-154](), [mlx/backend/cuda/jit_module.cpp:1-109](), [mlx/backend/cuda/delayload.cpp:1-106]()

## CMake Build Configuration

### Source File Organization

The build system enforces strict file organization rules for CUDA compilation to optimize build times and maintain clear boundaries between host and device code.

```mermaid
graph TB
    subgraph "File Organization Rules"
        DeviceCode["Device Code<br/>.cu / .cuh files"]
        HostCode["Host Code<br/>.cpp / .h files"]
        DeviceSubdir["device/ subdirectory<br/>device-only code"]
    end
    
    subgraph "Compilation Units"
        CudaCompiler["CUDA Compiler<br/>nvcc"]
        CppCompiler["C++ Compiler"]
    end
    
    subgraph "Target Sources"
        Arange["arange.cu"]
        ArgReduce["arg_reduce.cu"]
        BinaryTwo["binary_two.cu"]
        Allocator["allocator.cpp"]
        Compiled["compiled.cpp"]
        DeviceUtils["device/utils.cuh<br/>device/*.h"]
    end
    
    DeviceCode --> CudaCompiler
    HostCode --> CppCompiler
    DeviceSubdir --> DeviceCode
    
    Arange --> CudaCompiler
    ArgReduce --> CudaCompiler
    BinaryTwo --> CudaCompiler
    Allocator --> CppCompiler
    Compiled --> CppCompiler
    DeviceUtils --> DeviceSubdir
```

Sources: [mlx/backend/cuda/CMakeLists.txt:1-5]()

| Rule | Description |
|------|-------------|
| `.cu/.cuh` files | Contain device code, compiled with `nvcc` [mlx/backend/cuda/CMakeLists.txt:3](). |
| `.cpp/.h` files | Host-only code, compiled with standard C++ compiler [mlx/backend/cuda/CMakeLists.txt:3](). |
| `device/` subdirectory | Device-only code; files here cannot include files outside this directory [mlx/backend/cuda/CMakeLists.txt:4-5](). |

### Target Source Listing

The CUDA backend adds approximately 70 source files to the `mlx` target, ranging from core memory management and device orchestration to specialized linear algebra, convolutions, quantization, and JIT compilation.

Sources: [mlx/backend/cuda/CMakeLists.txt:6-76]()

| Category | Key Files |
|----------|-----------|
| **Core & Device** | `allocator.cpp`, `device.cpp`, `device_info.cpp`, `eval.cpp`, `fence.cpp`, `worker.cpp` |
| **Primitives & Compute** | `arange.cu`, `arg_reduce.cu`, `binary_two.cu`, `copy.cu`, `reduce.cu`, `random.cu`, `softmax.cu`, `layer_norm.cu`, `rms_norm.cu`, `rope.cu` |
| **Linear Algebra & Conv** | `matmul.cpp`, `cublas_gemm.cpp`, `conv.cpp`, `fft.cu`, `cholesky.cu`, `cusolver_utils.cpp` |
| **Quantization** | `quantized/qmm/qmm.cu`, `quantized/qmm/qmm_sm80.cu`, `quantized/qmm/qmm_sm90.cu`, `quantized/affine_quantize.cu` |
| **JIT System** | `jit_module.cpp`, `custom_kernel.cpp`, `compiled.cpp`, `dirs.cpp` |

### Version-Specific Conditional Compilation

The build system adapts to CUDA toolkit versions to enable or disable features like FP4 quantization or specific cuBLAS batched GEMM implementations.

```mermaid
graph TB
    subgraph "CUDA Version Checks"
        V1280["CMAKE_CUDA_COMPILER_VERSION < 12.8.0"]
        V1290["CMAKE_CUDA_COMPILER_VERSION >= 12.9.0"]
    end
    
    subgraph "Features Enabled"
        QQMM["qqmm_impl.cpp<br/>cublas_qqmm.cpp"]
        NoQQMM["no_qqmm_impl.cpp<br/>(FP4 Disabled)"]
        BatchedGEMM129["cublas_gemm_batched_12_9.cu"]
        BatchedGEMM120["cublas_gemm_batched_12_0.cpp"]
    end
    
    V1280 -->|True| NoQQMM
    V1280 -->|False| QQMM
    
    V1290 -->|True| BatchedGEMM129
    V1290 -->|False| BatchedGEMM120
```

Sources: [mlx/backend/cuda/CMakeLists.txt:90-107]()

| Version Condition | Action / Implementation | Reference |
|-------------------|-------------------------|-----------|
| `< 12.8.0` | FP4 / QQMM unavailable; includes `no_qqmm_impl.cpp` | [mlx/backend/cuda/CMakeLists.txt:90-94]() |
| `>= 12.8.0` | FP4 / QQMM supported; includes `qqmm_impl.cpp` and `cublas_qqmm.cpp` | [mlx/backend/cuda/CMakeLists.txt:95-99]() |
| `>= 12.9.0` | Uses `cublas_gemm_batched_12_9.cu` for batched GEMMs | [mlx/backend/cuda/CMakeLists.txt:101-103]() |
| `< 12.9.0` | Fallback to `cublas_gemm_batched_12_0.cpp` | [mlx/backend/cuda/CMakeLists.txt:104-107]() |

---

## External Library Dependencies and Dynamic Library Loading

### Toolkit and Library Discovery

The CUDA backend relies on several NVIDIA libraries: CCCL, NVRTC, cuBLAS, cuDNN, cuSOLVER, and NCCL. On Linux and Windows, these can be linked statically/dynamically via standard toolkit paths or located inside Python wheel environments (`site-packages/nvidia/`).

- **CCCL**: Provided via `MLX_CCCL_DIR` or bundled fallback headers [mlx/backend/cuda/jit_module.cpp:80-83](), [mlx/backend/cuda/dirs.cpp:23-29]().
- **Toolkit Paths**: Discovered via environment variables `CUDA_HOME` or `CUDA_PATH`, falling back to platform defaults (e.g. `/usr/local/cuda` on Unix or `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA` on Windows) [mlx/backend/cuda/jit_module.cpp:34-50](), [mlx/backend/cuda/jit_module.cpp:91-95]().

### Dynamic Library Loading on Windows (`delayload.cpp`)

On Windows, external NVIDIA runtime and library DLLs (such as cuDNN, cuBLAS, cuSOLVER, and NVRTC) are loaded lazily or via custom delay-load hooks to ensure robustness when packaged inside Python wheels or standard environments.

```mermaid
graph TB
    subgraph "Windows Delay-Load Mechanism"
        LoadAttempt["DLL Load Request"]
        NotifyHook["__pfnDliNotifyHook2<br/>delayload_helper"]
        CheckDLL["Check DLL Name Prefix"]
        LoadCudnn["load_cudnn()<br/>Loads cudnn_graph*.dll first"]
        LoadCublas["load_cublas()<br/>Adds cublas bin dir"]
        LoadCusolver["load_cusolver()<br/>Adds cusolver/cusparse/nvjitlink"]
        LoadNvrtc["load_nvrtc()<br/>Adds nvrtc bin dir"]
    end
    
    LoadAttempt --> NotifyHook
    NotifyHook --> CheckDLL
    CheckDLL -->|cudnn| LoadCudnn
    CheckDLL -->|cublas| LoadCublas
    CheckDLL -->|cusolver| LoadCusolver
    CheckDLL -->|nvrtc| LoadNvrtc
```

Sources: [mlx/backend/cuda/delayload.cpp:80-106]()

- **Delay-Load Hook**: `delayload_helper` intercepts `dliNotePreLoadLibrary` notifications and resolves DLL paths dynamically using `cuda_bin_dir()`, `cudnn_bin_dir()`, or Python package fallback paths (`../nvidia/*/bin`) [mlx/backend/cuda/delayload.cpp:12-28](), [mlx/backend/cuda/delayload.cpp:80-101]().
- **cuDNN Dependency Ordering**: `load_cudnn()` explicitly loads graph runtime DLLs (`cudnn_graph*.dll`) prior to resolving general entry points to avoid symbol resolution failures [mlx/backend/cuda/delayload.cpp:41-56]().

---

## Compiler Configuration

### CUDA Compiler Flags

MLX configures `nvcc` with specific target flags to enable advanced features, relaxed constraints, and compatibility with template libraries like CUTLASS.

Sources: [mlx/backend/cuda/CMakeLists.txt:129-154]()

| Flag | Purpose | Reference |
|------|---------|-----------|
| `--extended-lambda` | Allows defining device-side lambda functions inside kernel code. | [mlx/backend/cuda/CMakeLists.txt:132-133]() |
| `--expt-relaxed-constexpr` | Enables calling host `constexpr` functions (such as `isnan`) from device code. | [mlx/backend/cuda/CMakeLists.txt:137-138]() |
| `-Xcudafe` | Suppresses specific harmless warnings (`--diag_suppress=186,2908,2361`) from third-party headers like CUTLASS. | [mlx/backend/cuda/CMakeLists.txt:141-143]() |
| `-fno-strict-aliasing` | Disables strict aliasing optimizations in the host compiler for CUTLASS compatibility. | [mlx/backend/cuda/CMakeLists.txt:145-149]() |

---

## JIT Compilation Infrastructure

### Kernel Source Embedding

To support runtime JIT compilation without requiring raw source files on the user's filesystem at runtime, MLX embeds all device headers (`.h` and `.cuh` files under `mlx/backend/cuda/device/`) into a generated C++ header file (`cuda_jit_sources.h`) during the CMake build process.

```mermaid
graph LR
    subgraph "Source Files"
        DeviceHeaders["device/*.h<br/>device/*.cuh"]
    end
    
    subgraph "Build Process"
        Glob["file(GLOB MLX_JIT_SOURCES)"]
        Bin2H["bin2h.cmake"]
        GenHeader["gen/cuda_jit_sources.h"]
    end
    
    subgraph "MLX Library"
        JitModule["jit_module.cpp"]
        KernelUtils["kernel_utils.cu"]
    end
    
    DeviceHeaders --> Glob
    Glob --> Bin2H
    Bin2H --> GenHeader
    GenHeader --> JitModule
    GenHeader --> KernelUtils
```

Sources: [mlx/backend/cuda/CMakeLists.txt:110-125]()

- **`bin2h.cmake`**: A custom CMake script that reads source files and embeds them as byte arrays or string literals into `cuda_jit_sources.h` [mlx/backend/cuda/CMakeLists.txt:116-122]().
- **Include Directories**: The binary generation directory (`gen/`) is added to private include directories for target compilation [mlx/backend/cuda/CMakeLists.txt:125]().

### JitModule and Caching System

The `JitModule` class (`jit_module.h`, `jit_module.cpp`) manages runtime compilation using NVRTC.

- **PTX Cache Directory**: Compiled PTX modules are cached on disk to avoid redundant compilation overhead. The cache path defaults to `MLX_PTX_CACHE_DIR` environment variable or `temp_directory_path() / "mlx" / version() / "ptx"` [mlx/backend/cuda/jit_module.cpp:112-142]().
- **NVRTC Include Paths**: `include_path_args()` dynamically resolves header locations including bundled headers, CCCL paths, and CUDA runtime include paths [mlx/backend/cuda/jit_module.cpp:67-109]().
- **Kernel Retrieval**: `JitModule::get_kernel()` compiles or loads cached PTX, returning a `CUfunction` handle ready for graph node creation or direct stream launch [mlx/backend/cuda/jit_module.h:88-106]().

Sources: [mlx/backend/cuda/jit_module.h:28-117](), [mlx/backend/cuda/jit_module.cpp:33-142]()

---

## Sources
- [mlx/backend/cuda/CMakeLists.txt]()
- [mlx/backend/cuda/jit_module.cpp]()
- [mlx/backend/cuda/jit_module.h]()
- [mlx/backend/cuda/delayload.cpp]()
- [mlx/backend/cuda/dirs.cpp]()
- [mlx/backend/cuda/compiled.cpp]()

---

