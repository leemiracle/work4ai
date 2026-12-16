<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/hip · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [bin/hipcc_cmake_linker_helper](bin/hipcc_cmake_linker_helper)
- [bin/hipdemangleatp](bin/hipdemangleatp)
- [cmake/FindHIP.cmake](cmake/FindHIP.cmake)
- [cmake/FindHIP/run_hipcc.cmake](cmake/FindHIP/run_hipcc.cmake)
- [cmake/FindHIP/run_make2cmake.cmake](cmake/FindHIP/run_make2cmake.cmake)
- [docs/how-to/performance_guidelines.rst](docs/how-to/performance_guidelines.rst)
- [docs/index.md](docs/index.md)
- [docs/reference/deprecated_api_list.rst](docs/reference/deprecated_api_list.rst)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/understand/compilers.rst](docs/understand/compilers.rst)
- [docs/understand/glossary.md](docs/understand/glossary.md)
- [docs/understand/hardware_implementation.rst](docs/understand/hardware_implementation.rst)
- [docs/understand/performance_optimization.rst](docs/understand/performance_optimization.rst)
- [docs/understand/programming_model.rst](docs/understand/programming_model.rst)
- [hip-lang-config.cmake.in](hip-lang-config.cmake.in)
- [include/hip/driver_types.h](include/hip/driver_types.h)
- [include/hip/hip_runtime_api.h](include/hip/hip_runtime_api.h)
- [include/hip/hip_texture_types.h](include/hip/hip_texture_types.h)
- [include/hip/hiprtc.h](include/hip/hiprtc.h)
- [include/hip/linker_types.h](include/hip/linker_types.h)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts essential for engineers working on the HIP repository. It covers the HIP runtime, GPU architecture mapping, build system components, and API conventions.

## Core Runtime Concepts

The HIP runtime serves as a portability layer, abstracting the underlying hardware through a C++ API.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **HIP** | Heterogeneous-compute Interface for Portability. A C++ runtime API and kernel language for AMD GPUs. | [README.md:1-4](), [docs/index.md:7-12]() |
| **Host** | The CPU and its memory where the main application execution begins. | [docs/understand/programming_model.rst:101-102]() |
| **Device** | The GPU accelerator (e.g., AMD Instinct) where compute kernels are executed. | [docs/understand/programming_model.rst:102-103]() |
| **Kernel** | A function marked with `__global__` that executes on the device in a SIMT fashion. | [docs/understand/programming_model.rst:106-107]() |
| **Stream** | A sequence of operations (kernels, memory copies) that execute in order on the device. | [include/hip/hip_runtime_api.h:38-38]() |
| **Event** | A synchronization primitive used to monitor progress or timing in a stream. | [include/hip/hip_runtime_api.h:38-38]() |
| **ihip** | Internal HIP structures. These are implementation details not exposed to the public API. | [CONTRIBUTING.md:76-76]() |
| **HIPRTC** | HIP Runtime Compilation. A subsystem for just-in-time kernel compilation. | [include/hip/hiprtc.h:39-53]() |

### Code Mapping: Runtime Initialization
The following diagram shows how the high-level concept of "Runtime Initialization" maps to specific macros and internal functions used to ensure the system is ready for API calls.

"Runtime Initialization Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["API Initialization"]
        B["Tracing/Logging"]
    end

    subgraph "Code Entity Space"
        C["HIP_INIT_API()"]
        D["AMD_LOG_LEVEL"]
        E["ihipInternalFunctions"]
    end

    A --- C
    C --> E
    B --- D
```
**Sources:** [CONTRIBUTING.md:76-80]()

---

## GPU Architecture & SIMT Vocabulary

HIP maps high-level C++ constructs to specific hardware entities on AMD GPUs.

*   **Wavefront / Warp**: A collection of threads (usually 32 or 64) executed by the hardware in lock-step. HIP uses `warpSize` to describe this in device properties [include/hip/hip_runtime_api.h:103-103]().
*   **Compute Unit (CU)**: The basic building block of the GPU hardware that executes wavefronts. It contains ALUs, register files, and shared memory [docs/understand/programming_model.rst:48-52]().
*   **LDS (Local Data Store)**: High-speed, low-latency memory shared between threads in a block. Represented as `sharedMemPerBlock` in device properties [include/hip/hip_runtime_api.h:101-101]().
*   **SIMT (Single Instruction, Multiple Threads)**: The execution model where multiple threads execute the same instruction on different data [docs/understand/programming_model.rst:78-79]().
*   **WGP (Workgroup Processor)**: A hardware unit in newer AMD architectures (like RDNA) containing two CUs [include/hip/hip_runtime_api.h:124-127]().

### Hardware Property Mapping
The `hipDeviceProp_t` structure [include/hip/hip_runtime_api.h:95-153]() bridges the gap between hardware capabilities and the software's ability to query them.

| Code Entity | Description |
| :--- | :--- |
| `name` | The device name string. [include/hip/hip_runtime_api.h:96-96]() |
| `multiProcessorCount` | The number of CUs (in CU mode) or half the number of CUs (in WGP mode). [include/hip/hip_runtime_api.h:124-127]() |
| `totalGlobalMem` | The total VRAM available on the device in bytes. [include/hip/hip_runtime_api.h:100-100]() |
| `maxThreadsPerBlock` | Maximum work items per workgroup. [include/hip/hip_runtime_api.h:106-106]() |
| `hipDeviceArch_t` | A bitfield struct describing feature support (atomics, warp operations, etc.). [include/hip/hip_runtime_api.h:49-78]() |

**Sources:** [include/hip/hip_runtime_api.h:49-153](), [docs/understand/programming_model.rst:48-52]()

---

## Build System & Tooling

HIP uses a specialized toolchain to handle the dual-platform nature of the codebase.

*   **hipcc**: The compiler driver script. It detects the platform (AMD or NVIDIA) and routes compilation to `clang` or `nvcc` [cmake/FindHIP.cmake:112-121]().
*   **hipconfig**: A utility for querying the HIP installation path, version, and configured platform [cmake/FindHIP.cmake:127-142]().
*   **HIPIFY**: Tools (like `hipify-clang`) that automate the translation of CUDA source code into HIP source code [CONTRIBUTING.md:33-33]().
*   **ROCclr**: Radeon Open Compute Common Language Runtime. A virtual device interface used on AMD platforms [hip-lang-config.cmake.in:80-86]().
*   **amd_comgr**: AMD Code Object Manager, a dependency for managing code objects during build/runtime [hip-lang-config.cmake.in:57-57]().

### Toolchain Data Flow
The following diagram illustrates how the `hipcc` driver coordinates different binaries and environment variables to produce an executable.

"hipcc Toolchain Data Flow"
```mermaid
graph LR
    subgraph "User Input"
        SRC["source.hip"]
        FLAGS["HIP_HIPCC_FLAGS"]
    end

    subgraph "Driver Logic"
        CC["hipcc"]
        CFG["hipconfig --version"]
    end

    subgraph "Backends"
        AMD["hip-clang (AMD)"]
        NV["nvcc (NVIDIA)"]
    end

    SRC --> CC
    FLAGS --> CC
    CC --> CFG
    CFG -- "HIP_PLATFORM_AMD" --> AMD
    CFG -- "HIP_PLATFORM_NVIDIA" --> NV
```
**Sources:** [cmake/FindHIP.cmake:112-171](), [hip-lang-config.cmake.in:45-46]()

---

## API Naming & Coding Conventions

HIP follows specific conventions to maintain compatibility with CUDA while allowing for AMD-specific extensions.

*   **Naming Case**: HIP interfaces generally prefer `camelCase` for symbols, though compliance is "aspirational" in some legacy areas [CONTRIBUTING.md:56-57]().
*   **Member Variables**: Should begin with a leading underscore (e.g., `_variableName`) [CONTRIBUTING.md:58-59]().
*   **Extended APIs**: Functions with the `hipExt` prefix (e.g., `hipExtGetLastError`) provide AMD-specific functionality [CONTRIBUTING.md:81-81]().
*   **Error Codes**: HIP uses `hipError_t` (an enum) to return status. `HIP_SUCCESS` (0) indicates no error [include/hip/hip_runtime_api.h:33-38]().

### Memory & Texture Types
HIP distinguishes between different memory regions through specific descriptors and enums.

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| **hipArray_t** | [include/hip/driver_types.h:59-59]() | Opaque handle for multi-dimensional data, often used for textures. |
| **hipDeviceptr_t** | [include/hip/driver_types.h:30-30]() | A generic pointer to memory residing on the device. |
| **hipChannelFormatDesc** | [include/hip/driver_types.h:43-49]() | Describes the format of data (bits per channel, data type) in a HIP array. |
| **hipMipmappedArray_t** | [include/hip/driver_types.h:137-137]() | Descriptor for arrays with multiple mipmap levels. |
| **hipResourceType** | [include/hip/driver_types.h:143-148]() | Enum defining types of resources (Array, MipmappedArray, Linear, Pitch2D). |

**Sources:** [CONTRIBUTING.md:56-83](), [include/hip/driver_types.h:30-155](), [include/hip/hip_runtime_api.h:33-38]()