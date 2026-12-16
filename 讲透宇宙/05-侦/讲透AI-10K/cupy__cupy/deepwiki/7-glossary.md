<!-- source: DeepWiki mcp.deepwiki.com · repo cupy/cupy · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pfnci/config.pbtxt](.pfnci/config.pbtxt)
- [.pfnci/config.tags.json](.pfnci/config.tags.json)
- [.pfnci/coverage.rst](.pfnci/coverage.rst)
- [.pfnci/generate.py](.pfnci/generate.py)
- [.pfnci/linux/tests/actions/unittest.sh](.pfnci/linux/tests/actions/unittest.sh)
- [.pfnci/linux/tests/cuda132.Dockerfile](.pfnci/linux/tests/cuda132.Dockerfile)
- [.pfnci/linux/tests/cuda132.multi.Dockerfile](.pfnci/linux/tests/cuda132.multi.Dockerfile)
- [.pfnci/linux/tests/cuda132.multi.sh](.pfnci/linux/tests/cuda132.multi.sh)
- [.pfnci/linux/tests/cuda132.sh](.pfnci/linux/tests/cuda132.sh)
- [.pfnci/matrix.yaml](.pfnci/matrix.yaml)
- [.pfnci/schema.yaml](.pfnci/schema.yaml)
- [.pfnci/trim_cupy_kernel_cache.py](.pfnci/trim_cupy_kernel_cache.py)
- [.pfnci/windows/_error_handler.ps1](.pfnci/windows/_error_handler.ps1)
- [.pfnci/windows/_flexci.ps1](.pfnci/windows/_flexci.ps1)
- [.pfnci/windows/run.bat](.pfnci/windows/run.bat)
- [.pfnci/windows/test.ps1](.pfnci/windows/test.ps1)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cupy/__init__.py](cupy/__init__.py)
- [cupy/_core/__init__.py](cupy/_core/__init__.py)
- [cupy/_core/_carray.pxd](cupy/_core/_carray.pxd)
- [cupy/_core/_carray.pyx](cupy/_core/_carray.pyx)
- [cupy/_core/_fusion_interface.py](cupy/_core/_fusion_interface.py)
- [cupy/_core/_memory_range.pxd](cupy/_core/_memory_range.pxd)
- [cupy/_core/_memory_range.pyx](cupy/_core/_memory_range.pyx)
- [cupy/_core/core.pxd](cupy/_core/core.pxd)
- [cupy/_core/core.pyx](cupy/_core/core.pyx)
- [cupy/_core/dlpack.pxd](cupy/_core/dlpack.pxd)
- [cupy/_core/dlpack.pyx](cupy/_core/dlpack.pyx)
- [cupy/_creation/from_data.py](cupy/_creation/from_data.py)
- [cupy/_environment.py](cupy/_environment.py)
- [cupy/_functional/vectorize.py](cupy/_functional/vectorize.py)
- [cupy/_io/__init__.py](cupy/_io/__init__.py)
- [cupy/_io/npz.py](cupy/_io/npz.py)
- [cupy/_io/text.py](cupy/_io/text.py)
- [cupy/cuda/compiler.py](cupy/cuda/compiler.py)
- [cupy/cuda/cub.pxd](cupy/cuda/cub.pxd)
- [cupy/cuda/cub.pyx](cupy/cuda/cub.pyx)
- [cupy/cuda/cupy_cub.cu](cupy/cuda/cupy_cub.cu)
- [cupy/cuda/cupy_cub.h](cupy/cuda/cupy_cub.h)
- [cupy/cuda/cupy_cufilt.c](cupy/cuda/cupy_cufilt.c)
- [cupy/cuda/cupy_jitify.h](cupy/cuda/cupy_jitify.h)
- [cupy/cuda/jitify.pyx](cupy/cuda/jitify.pyx)
- [cupy/cuda/memory.pxd](cupy/cuda/memory.pxd)
- [cupy/cuda/memory.pyx](cupy/cuda/memory.pyx)
- [cupy/cuda/pinned_memory.pxd](cupy/cuda/pinned_memory.pxd)
- [cupy/random/__init__.py](cupy/random/__init__.py)
- [cupy/random/_bit_generator.pyx](cupy/random/_bit_generator.pyx)
- [cupy/random/_generator_api.pyx](cupy/random/_generator_api.pyx)
- [cupy/random/_kernels.py](cupy/random/_kernels.py)
- [cupy/random/cupy_distributions.cu](cupy/random/cupy_distributions.cu)
- [cupy/random/cupy_distributions.cuh](cupy/random/cupy_distributions.cuh)
- [cupy_backends/cuda/libs/nvtx.pyx](cupy_backends/cuda/libs/nvtx.pyx)
- [cupy_backends/cupy_tx.h](cupy_backends/cupy_tx.h)
- [cupy_backends/stub/cupy_nvtx.h](cupy_backends/stub/cupy_nvtx.h)
- [cupyx/jit/__init__.py](cupyx/jit/__init__.py)
- [cupyx/jit/_builtin_funcs.py](cupyx/jit/_builtin_funcs.py)
- [cupyx/jit/_compile.py](cupyx/jit/_compile.py)
- [cupyx/jit/_cuda_typerules.py](cupyx/jit/_cuda_typerules.py)
- [cupyx/jit/_cuda_types.py](cupyx/jit/_cuda_types.py)
- [cupyx/jit/_interface.py](cupyx/jit/_interface.py)
- [cupyx/jit/_internal_types.py](cupyx/jit/_internal_types.py)
- [cupyx/jit/cg.py](cupyx/jit/cg.py)
- [cupyx/jit/cub.py](cupyx/jit/cub.py)
- [cupyx/scipy/sparse/_base.py](cupyx/scipy/sparse/_base.py)
- [cupyx/tools/install_library.py](cupyx/tools/install_library.py)
- [docs/source/contribution.rst](docs/source/contribution.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/reference/creation.rst](docs/source/reference/creation.rst)
- [docs/source/reference/kernel.rst](docs/source/reference/kernel.rst)
- [docs/source/reference/random.rst](docs/source/reference/random.rst)
- [install/cupy_builder/_environment.py](install/cupy_builder/_environment.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/cupy_tests/core_tests/fusion_tests/test_misc.py](tests/cupy_tests/core_tests/fusion_tests/test_misc.py)
- [tests/cupy_tests/core_tests/test_carray.py](tests/cupy_tests/core_tests/test_carray.py)
- [tests/cupy_tests/core_tests/test_dlpack.py](tests/cupy_tests/core_tests/test_dlpack.py)
- [tests/cupy_tests/core_tests/test_include.py](tests/cupy_tests/core_tests/test_include.py)
- [tests/cupy_tests/core_tests/test_mdspan.py](tests/cupy_tests/core_tests/test_mdspan.py)
- [tests/cupy_tests/core_tests/test_multithreading.py](tests/cupy_tests/core_tests/test_multithreading.py)
- [tests/cupy_tests/core_tests/test_ndarray_copy_and_view.py](tests/cupy_tests/core_tests/test_ndarray_copy_and_view.py)
- [tests/cupy_tests/core_tests/test_raw.py](tests/cupy_tests/core_tests/test_raw.py)
- [tests/cupy_tests/cuda_tests/test_memory.py](tests/cupy_tests/cuda_tests/test_memory.py)
- [tests/cupy_tests/functional_tests/test_vectorize.py](tests/cupy_tests/functional_tests/test_vectorize.py)
- [tests/cupy_tests/misc_tests/test_memory_ranges.py](tests/cupy_tests/misc_tests/test_memory_ranges.py)
- [tests/cupy_tests/random_tests/common_distributions.py](tests/cupy_tests/random_tests/common_distributions.py)
- [tests/cupy_tests/random_tests/test_distributions.py](tests/cupy_tests/random_tests/test_distributions.py)
- [tests/cupy_tests/random_tests/test_generator.py](tests/cupy_tests/random_tests/test_generator.py)
- [tests/cupy_tests/random_tests/test_generator_api.py](tests/cupy_tests/random_tests/test_generator_api.py)
- [tests/cupyx_tests/jit_tests/test_cooperative_groups.py](tests/cupyx_tests/jit_tests/test_cooperative_groups.py)
- [tests/cupyx_tests/jit_tests/test_cub.py](tests/cupyx_tests/jit_tests/test_cub.py)
- [tests/cupyx_tests/jit_tests/test_raw.py](tests/cupyx_tests/jit_tests/test_raw.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_base.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_base.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_coo.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_coo.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_csc.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_csc.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_csr.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_csr.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_dia.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_dia.py)
- [tests/cupyx_tests/scipy_tests/sparse_tests/test_index.py](tests/cupyx_tests/scipy_tests/sparse_tests/test_index.py)
- [tests/cupyx_tests/tools_tests/__init__.py](tests/cupyx_tests/tools_tests/__init__.py)
- [tests/cupyx_tests/tools_tests/test_install_library.py](tests/cupyx_tests/tools_tests/test_install_library.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the CuPy project. It is intended to help onboarding engineers navigate the internal architecture and understand the relationships between Python-level APIs and low-level CUDA/ROCm implementations.

## Core Concepts

### ndarray
The fundamental multi-dimensional array object. Unlike `numpy.ndarray`, CuPy's `ndarray` resides in GPU memory. It is defined in Cython for performance and provides a pointer-based interface to the underlying GPU buffer.
*   **Implementation**: [cupy/_core/core.pyx:134-167]()
*   **Data Pointer**: Access via `x.data` which is a `cupy.cuda.MemoryPointer` [cupy/_core/core.pyx:155-155]().

### ufunc (Universal Function)
A function that operates on `ndarrays` in an element-by-element fashion. CuPy's `ufunc` system generates CUDA kernels on-the-fly to execute these operations.
*   **Implementation**: [cupy/__init__.py:57-57]() (imported from `_core`)
*   **Creation**: [cupy/_core/core.pyx:13-13]() (via `create_ufunc`)

### Accelerator
A backend library used to optimize specific operations (e.g., `cub`, `cutensor`). The system dispatches calls to these libraries if available and enabled via environment variables.
*   **Environment Config**: `CUPY_ACCELERATORS` is checked in CI and builder logic [ .pfnci/matrix.yaml:24-24]().
*   **Dispatch Logic**: Managed via `get_routine_accelerators` and related utilities in [cupy/_core/_accelerator.py:1-20]().

---

## Memory Management Terms

### Memory Pool
A performance optimization that caches GPU memory allocations to avoid the high overhead of `cudaMalloc` and `cudaFree`.
*   **Base Class**: [cupy/cuda/memory.pyx:624-624]() (`MemoryPool`)
*   **Allocation Unit**: Memory is aligned to 512 bytes [cupy/cuda/memory.pyx:40-42]().

### MemoryPointer
A Python object that holds a reference to a `BaseMemory` object and an offset. It represents a specific location in GPU memory.
*   **Implementation**: [cupy/cuda/memory.pyx:504-504]()
*   **Unowned Memory**: Wraps pointers not managed by CuPy, such as those from `__cuda_array_interface__` [cupy/cuda/memory.pyx:181-191]().

### Pinned Memory
Host memory that is "page-locked," allowing for faster asynchronous transfers between host and device.
*   **Implementation**: [cupy/cuda/pinned_memory.pyx:31-31]() (`PinnedMemory`)
*   **Pool**: [cupy/cuda/pinned_memory.pyx:198-198]() (`PinnedMemoryPool`)

---

## Compilation & Kernels

### NVRTC (NVIDIA Runtime Compilation)
The library used by CuPy to compile CUDA C++ source code into PTX at runtime.
*   **Wrapper**: [cupy_backends/cuda/libs/nvrtc.pyx:24-24]()
*   **Compiler Logic**: [cupy/cuda/compiler.py:193-198]() (version retrieval) and [cupy/cuda/compiler.py:228-230]() (architecture detection).

### RawKernel / RawModule
APIs that allow users to compile and launch custom CUDA C++ kernels directly from Python source strings.
*   **Kernel Wrapper**: [cupy/cuda/function.pyx:198-198]() (`Function`)
*   **Module Wrapper**: [cupy/cuda/function.pyx:158-158]() (`Module`)

### Jitify
A CuPy-integrated header-only library that simplifies the use of CUDA standard headers (like `cuComplex.h`) within NVRTC by resolving includes at runtime.
*   **Cython Bridge**: [cupy/cuda/jitify.pyx:10-10]()
*   **Exception Handling**: [cupy/cuda/compiler.py:84-85]() (`JitifyException`)

---

## Code Entity Mapping Diagrams

### Array Memory Architecture
The following diagram bridges the natural language concept of "GPU Array" to the specific code entities that manage its lifecycle and data.

**Natural Language to Code Space: Memory**
```mermaid
graph TD
    subgraph "Python Space"
        A["cupy.ndarray"] -- "holds" --> B["cupy.cuda.MemoryPointer"]
    end

    subgraph "Memory Management (Code Space)"
        B -- "references" --> C["cupy.cuda.BaseMemory"]
        C <|-- D["cupy.cuda.Memory (Owned)"]
        C <|-- E["cupy.cuda.UnownedMemory (External)"]
        C <|-- F["cupy.cuda.MemoryAsync (Stream-ordered)"]
        
        G["cupy.cuda.MemoryPool"] -- "manages" --> D
    end

    subgraph "Backend API (Code Space)"
        D -- "calls" --> H["cupy_backends.cuda.api.runtime.malloc"]
        F -- "calls" --> I["cupy_backends.cuda.api.runtime.mallocAsync"]
    end
```
**Sources**: [cupy/_core/core.pyx:134-167](), [cupy/cuda/memory.pyx:85-181](), [cupy/cuda/memory.pyx:504-504](), [cupy/cuda/memory.pyx:624-624]()

### Kernel Compilation Flow
This diagram maps the process of turning a string of C++ code into an executable GPU kernel.

**Natural Language to Code Space: Compilation**
```mermaid
graph LR
    subgraph "User Interface"
        Source["'extern C __global__ ...'"] --> RK["cupy.RawKernel"]
    end

    subgraph "Compilation Pipeline (Code Space)"
        RK -- "uses" --> Comp["cupy.cuda.compiler.compile_using_nvrtc"]
        Comp -- "checks" --> Cache["cupy.cuda._compiler_cache.DiskKernelCacheBackend"]
        Comp -- "calls" --> NVRTC["cupy_backends.cuda.libs.nvrtc"]
    end

    subgraph "Execution (Code Space)"
        NVRTC -- "produces" --> Cubin["CUBIN / PTX"]
        Cubin -- "loaded by" --> Mod["cupy.cuda.function.Module"]
        Mod -- "gets" --> Func["cupy.cuda.function.Function"]
        Func -- "launched via" --> Launch["cupy_backends.cuda.api.driver.launchKernel"]
    end
```
**Sources**: [cupy/cuda/compiler.py:16-23](), [cupy/cuda/function.pyx:158-198](), [tests/cupy_tests/core_tests/test_raw.py:27-34]()

---

## Development Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CTK** | CUDA Toolkit. Often refers to the optional dependency `[ctk]` which installs NVIDIA's component wheels (cudart, nvrtc, etc.). | [setup.py:85-87]() |
| **Softlink** | A mechanism in `cupy_backends` to dynamically load CUDA libraries at runtime rather than linking at compile time. | [setup.py:36-36]() |
| **PTDS** | Per-Thread Default Stream. A CUDA feature where each host thread has its own default stream. | [cupy/cuda/stream.pyx:10-10]() |
| **CUB** | CUDA Unbound. A library of high-performance primitives (sort, scan, reduce) used as an accelerator. | [cupy/cuda/cub.pyx:1-10]() |
| **HIP** | Heterogeneous-compute Interface for Portability. The AMD equivalent of CUDA used for ROCm support. | [setup.py:81-81]() |
| **UMP** | Unified Memory Parallelism / Unified Memory Prefetch. Often controlled via environment variables. | [cupy/cuda/memory.pyx:47-47]() |

**Sources**: [setup.py:81-87](), [cupy/cuda/stream.pyx:10-10](), [cupy/cuda/cub.pyx:1-10](), [cupy/cuda/memory.pyx:47-47]()