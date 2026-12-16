<!-- source: DeepWiki mcp.deepwiki.com · repo cupy/cupy · page 3 GPU Acceleration and CUDA Integration · fetched 2026-11-17 -->

# GPU Acceleration and CUDA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cupy/cuda/__init__.py](cupy/cuda/__init__.py)
- [cupy/cuda/function.pxd](cupy/cuda/function.pxd)
- [cupy/cuda/function.pyx](cupy/cuda/function.pyx)
- [cupy/cuda/texture.pxd](cupy/cuda/texture.pxd)
- [cupy/cuda/texture.pyx](cupy/cuda/texture.pyx)
- [cupy_backends/cuda/api/_driver_extern.pxi](cupy_backends/cuda/api/_driver_extern.pxi)
- [cupy_backends/cuda/api/_runtime_enum.pxd](cupy_backends/cuda/api/_runtime_enum.pxd)
- [cupy_backends/cuda/api/_runtime_extern.pxi](cupy_backends/cuda/api/_runtime_extern.pxi)
- [cupy_backends/cuda/api/_runtime_typedef.pxi](cupy_backends/cuda/api/_runtime_typedef.pxi)
- [cupy_backends/cuda/api/driver.pxd](cupy_backends/cuda/api/driver.pxd)
- [cupy_backends/cuda/api/driver.pyx](cupy_backends/cuda/api/driver.pyx)
- [cupy_backends/cuda/api/runtime.pxd](cupy_backends/cuda/api/runtime.pxd)
- [cupy_backends/cuda/api/runtime.pyx](cupy_backends/cuda/api/runtime.pyx)
- [docs/source/reference/_deprecated.rst](docs/source/reference/_deprecated.rst)
- [docs/source/reference/cuda.rst](docs/source/reference/cuda.rst)
- [tests/cupy_tests/cuda_tests/test_driver.py](tests/cupy_tests/cuda_tests/test_driver.py)
- [tests/cupy_tests/cuda_tests/test_runtime.py](tests/cupy_tests/cuda_tests/test_runtime.py)
- [tests/cupy_tests/cuda_tests/test_texture.py](tests/cupy_tests/cuda_tests/test_texture.py)

</details>



This page provides a high-level overview of CuPy's low-level integration with the NVIDIA CUDA and AMD ROCm platforms. CuPy leverages these technologies to provide a NumPy-compatible API that executes on GPUs with high performance.

## Architecture and Backend Strategy

CuPy utilizes a dual-backend strategy, supporting both NVIDIA CUDA and AMD ROCm (via HIP). The core of this integration lies in the `cupy_backends` layer, which provides thin Cython wrappers around the respective runtime and library APIs. The library is designed to be hardware-agnostic where possible, abstracting platform differences through header files like `cupy_backend.h` [cupy/cuda/function.pyx:23-24]() and `cupy_backend_runtime.h` [cupy_backends/cuda/api/runtime.pyx:83-84]().

### Bridge between Python and Native APIs

```mermaid
graph TD
    subgraph "Python Layer (cupy.*)"
        User["User Code"] --> NDArray["ndarray (core.core)"]
        NDArray --> CUDA_Mod["cupy.cuda (Device, Stream, Memory)"]
    end

    subgraph "Backend Wrapper Layer (cupy_backends.cuda.api)"
        CUDA_Mod --> Runtime["runtime.pyx (cudaRuntime API)"]
        CUDA_Mod --> Driver["driver.pyx (cudaDriver API)"]
        NDArray --> Function["function.pyx (Module/Function management)"]
    end

    subgraph "Hardware Native Layer"
        Runtime --> NV_RT["CUDART (NVIDIA)"]
        Runtime --> HIP_RT["HIP Runtime (AMD)"]
        Driver --> NV_DRV["CUDA Driver"]
        Function --> NVRTC["NVRTC / JIT Linker"]
    end

    style User stroke-width:2px
    style Runtime stroke-dasharray: 5 5
```

Sources: [cupy/cuda/__init__.py:1-25](), [cupy_backends/cuda/api/runtime.pyx:1-11](), [cupy_backends/cuda/api/driver.pyx:1-13](), [cupy/cuda/function.pyx:14-19]()

## Subsystem Overviews

### Memory Management
CuPy implements a sophisticated memory management system to mitigate the overhead of frequent GPU memory allocations. It features an LRU-based memory pool and supports various memory types including standard device memory, unified (managed) memory, and pinned host memory.
*   **Key Entities**: `MemoryPool` [cupy/cuda/__init__.py:140](), `MemoryPointer` [cupy/cuda/__init__.py:139](), `ManagedMemory` [cupy/cuda/__init__.py:136](), `PinnedMemoryPool` [cupy/cuda/__init__.py:151]().
*   **For details, see [Memory Management](#3.1)**.

Sources: [cupy/cuda/__init__.py:132-152](), [cupy_backends/cuda/api/runtime.pxd:201-218](), [docs/source/reference/cuda.rst:16-44]()

### Device Management
Device management handles the selection of GPUs, context management, and stream-based asynchronous execution. It also provides support for CUDA Graphs to capture and replay sequences of operations.
*   **Key Entities**: `Device` [cupy/cuda/__init__.py:127](), `Stream` [cupy/cuda/__init__.py:156](), `Event` [cupy/cuda/__init__.py:153](), `Graph` [cupy/cuda/__init__.py:158]().
*   **For details, see [Device Management](#3.2)**.

Sources: [cupy/cuda/__init__.py:127-129](), [cupy/cuda/__init__.py:153-158](), [cupy_backends/cuda/api/runtime.pyx:191-206](), [docs/source/reference/cuda.rst:4-14]()

### Kernel Compilation and Execution
CuPy provides multiple ways to compile and execute GPU kernels. It supports Just-In-Time (JIT) compilation via NVRTC (for CUDA) and HIPRTC (for ROCm), as well as offline compilation via NVCC. The `Module` class [cupy/cuda/function.pyx:20-21]() handles loading CUBIN or PTX data, while `Function` [cupy/cuda/function.pyx:9-10]() represents an executable kernel.
*   **Key Entities**: `compiler` [cupy/cuda/__init__.py:13](), `Function` [cupy/cuda/function.pxd:9](), `Module` [cupy/cuda/function.pxd:20](), `LinkState` [cupy/cuda/function.pxd:34]().
*   **For details, see [Kernel Compilation and Execution](#3.3)**.

Sources: [cupy/cuda/__init__.py:13-15](), [cupy/cuda/function.pyx:210-240](), [cupy_backends/cuda/api/driver.pyx:210-245]()

### Texture and Surface Memory
For specialized spatial access patterns, CuPy wraps CUDA's texture and surface memory APIs. This is particularly useful for hardware-accelerated interpolation in image processing.
*   **Key Entities**: `CUDAarray` [cupy/cuda/texture.pyx:24](), `TextureObject` [cupy/cuda/texture.pyx:37](), `SurfaceObject` [cupy/cuda/texture.pyx:44](), `ResourceDescriptor` [cupy/cuda/texture.pyx:75]().
*   **For details, see [Texture and Surface Memory](#3.4)**.

Sources: [cupy/cuda/texture.pyx:25-150](), [cupy/cuda/texture.pxd:1-48](), [docs/source/reference/cuda.rst:83-95]()

### CUB and cuTENSOR Integration
CuPy integrates NVIDIA’s CUB library (via the CCCL submodule) for high-performance collective primitives like reductions and scans. It also integrates cuTENSOR for optimized tensor contractions. These are exposed via dynamic loading of library backends.
*   **Key Entities**: `cupy.cuda.cub` [cupy/cuda/__init__.py:38](), `cupy.cuda.cutensor` (loaded via `__getattr__` [cupy/cuda/__init__.py:52]()).
*   **For details, see [CUB and cuTENSOR Library Integration](#3.5)**.

Sources: [cupy/cuda/__init__.py:38](), [cupy/cuda/__init__.py:52-85]()

### JIT Kernel Authoring
The `cupyx.jit` module allows users to write custom CUDA kernels directly in Python. The transpiler converts Python source code into CUDA C++ at runtime, providing access to low-level intrinsics like warp shuffles and shared memory.
*   **Key Entities**: `@cupyx.jit.rawkernel`, `threadIdx`, `shared_memory`.
*   **For details, see [JIT Kernel Authoring](#3.6)**.

Sources: [cupy/cuda/__init__.py:69-75]()

## Library Loading and Soft-linking

To maintain portability and handle different toolkit versions, CuPy uses a soft-link mechanism. This allows the backend to dynamically load shared libraries (like `libcufft.so` or `libnvrtc.so`) and resolve function pointers at runtime without hard dependencies at compile time.

```mermaid
sequenceDiagram
    participant App as CuPy Application
    participant RT as runtime.pyx
    participant SL as _runtime_softlink.pxi
    participant Lib as libnvidia-ml.so / libcudart.so

    App->>RT: get_local_runtime_version()
    RT->>SL: DYN_cudaRuntimeGetVersion()
    Note over SL: Resolves symbol via<br/>dynamic library loader
    SL->>Lib: dlsym("cudaRuntimeGetVersion")
    Lib-->>SL: symbol_ptr
    SL-->>RT: version_int
    RT-->>App: version
```

Sources: [cupy_backends/cuda/api/runtime.pyx:74](), [cupy_backends/cuda/api/runtime.pyx:179-184](), [cupy/cuda/__init__.py:76-85]()

## Summary of CUDA/HIP Runtime Mapping

CuPy maps standard CUDA Runtime API calls to its own internal functions, maintaining a 1:1 relationship with slightly modified naming conventions (e.g., removing the `cuda` prefix).

| Feature | CUDA Runtime API | CuPy Backend (runtime.pyx) |
| :--- | :--- | :--- |
| **Error Handling** | `cudaGetLastError` | `check_status` [cupy_backends/cuda/api/runtime.pyx:142-147]() |
| **Device Selection** | `cudaSetDevice` | `setDevice` [cupy_backends/cuda/api/runtime.pxd:188]() |
| **Memory Alloc** | `cudaMalloc` | `malloc` [cupy_backends/cuda/api/runtime.pxd:204]() |
| **Stream Create** | `cudaStreamCreate` | `streamCreate` [docs/source/reference/cuda.rst:195]() |
| **Module Load** | `cuModuleLoad` | `moduleLoad` [cupy_backends/cuda/api/driver.pyx:210]() |
| **Texture Creation**| `cudaCreateTextureObject`| `TextureObject` [cupy/cuda/texture.pyx:37]() |

Sources: [cupy_backends/cuda/api/runtime.pyx:1-206](), [cupy_backends/cuda/api/driver.pyx:1-237](), [cupy/cuda/texture.pyx:1-150]()

---

