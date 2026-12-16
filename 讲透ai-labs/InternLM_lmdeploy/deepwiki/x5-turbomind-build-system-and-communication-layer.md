<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · extra page TurboMind Build System and Communication Layer · fetched 2026-11-19 -->

# TurboMind Build System and Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [builder/manywheel/build_all_lmdeploy_builders.sh](builder/manywheel/build_all_lmdeploy_builders.sh)
- [builder/manywheel/build_all_wheel.sh](builder/manywheel/build_all_wheel.sh)
- [builder/manywheel/build_lmdeploy_builder.sh](builder/manywheel/build_lmdeploy_builder.sh)
- [builder/manywheel/scripts/install_cuda.sh](builder/manywheel/scripts/install_cuda.sh)
- [builder/windows/README.md](builder/windows/README.md)
- [builder/windows/setup_cuda.ps1](builder/windows/setup_cuda.ps1)
- [requirements/build.txt](requirements/build.txt)
- [src/turbomind/comm/CMakeLists.txt](src/turbomind/comm/CMakeLists.txt)
- [src/turbomind/comm/cuda_ipc/CMakeLists.txt](src/turbomind/comm/cuda_ipc/CMakeLists.txt)
- [src/turbomind/comm/cuda_ipc/allgather.cu](src/turbomind/comm/cuda_ipc/allgather.cu)
- [src/turbomind/comm/cuda_ipc/allreduce.cu](src/turbomind/comm/cuda_ipc/allreduce.cu)
- [src/turbomind/comm/cuda_ipc/broadcast.cu](src/turbomind/comm/cuda_ipc/broadcast.cu)
- [src/turbomind/comm/cuda_ipc/cuda_ipc_comm.cu](src/turbomind/comm/cuda_ipc/cuda_ipc_comm.cu)
- [src/turbomind/comm/cuda_ipc/cuda_ipc_comm.h](src/turbomind/comm/cuda_ipc/cuda_ipc_comm.h)
- [src/turbomind/comm/cuda_ipc/fused_allreduce.cu](src/turbomind/comm/cuda_ipc/fused_allreduce.cu)
- [src/turbomind/comm/cuda_ipc/fused_allreduce_ex.cu](src/turbomind/comm/cuda_ipc/fused_allreduce_ex.cu)
- [src/turbomind/comm/cuda_ipc/semaphore.h](src/turbomind/comm/cuda_ipc/semaphore.h)
- [src/turbomind/comm/device_comm.h](src/turbomind/comm/device_comm.h)
- [src/turbomind/comm/env.h](src/turbomind/comm/env.h)
- [src/turbomind/comm/nccl/CMakeLists.txt](src/turbomind/comm/nccl/CMakeLists.txt)
- [src/turbomind/comm/nccl/deepep/CMakeLists.txt](src/turbomind/comm/nccl/deepep/CMakeLists.txt)
- [src/turbomind/comm/nccl/nccl.cu](src/turbomind/comm/nccl/nccl.cu)
- [src/turbomind/comm/test_comm.cu](src/turbomind/comm/test_comm.cu)
- [src/turbomind/core/CMakeLists.txt](src/turbomind/core/CMakeLists.txt)
- [src/turbomind/core/logger.h](src/turbomind/core/logger.h)
- [src/turbomind/engine/CMakeLists.txt](src/turbomind/engine/CMakeLists.txt)
- [src/turbomind/kernels/CMakeLists.txt](src/turbomind/kernels/CMakeLists.txt)
- [src/turbomind/kernels/attention/CMakeLists.txt](src/turbomind/kernels/attention/CMakeLists.txt)
- [src/turbomind/kernels/attention/registry.cu](src/turbomind/kernels/attention/registry.cu)
- [src/turbomind/kernels/gemm/tma.cu](src/turbomind/kernels/gemm/tma.cu)
- [src/turbomind/memory/test_memory.cc](src/turbomind/memory/test_memory.cc)
- [src/turbomind/models/CMakeLists.txt](src/turbomind/models/CMakeLists.txt)
- [src/turbomind/models/llama/CMakeLists.txt](src/turbomind/models/llama/CMakeLists.txt)
- [src/turbomind/python/CMakeLists.txt](src/turbomind/python/CMakeLists.txt)
- [src/turbomind/utils/CMakeLists.txt](src/turbomind/utils/CMakeLists.txt)
- [src/turbomind/utils/cuda_utils.cc](src/turbomind/utils/cuda_utils.cc)
- [src/turbomind/utils/cuda_utils.h](src/turbomind/utils/cuda_utils.h)

</details>



This section details the implementation of the TurboMind engine's build system, core utility libraries under `src/turbomind/core`, and the device communication layer that supports NCCL and CUDA IPC-based optimized collective operations such as fused allreduce and allgather. This infrastructure delivers high-performance multi-GPU communication and serves as the backbone for distributed tensor parallelism and data exchanges in LMDeploy's TurboMind engine.

---

## 1. TurboMind CMake Build Configuration

TurboMind employs a modular CMake-based build system, supporting modern C++20 with CUDA integration. The top-level `CMakeLists.txt` configures the entire TurboMind C++/CUDA engine and its submodules.

### Key Features:

- **Minimum Version & Project Setup**  
  Requires at least CMake 3.25.2 and sets the language to C++/CUDA with C++20 standard. Two CMake policies are set to ensure compatibility and behavior with CUDA tooling:
  ```cmake
  cmake_minimum_required(VERSION 3.25.2 FATAL_ERROR)
  project(TurboMind LANGUAGES CXX CUDA)
  cmake_policy(SET CMP0074 NEW)
  cmake_policy(SET CMP0104 OLD)
  ```

- **CUDA Version Requirement**  
  Enforces CUDA 12.0 or newer for C++20 compatibility and advanced CUDA features:
  ```cmake
  if(CMAKE_CUDA_COMPILER_VERSION VERSION_LESS "12.0")
    message(FATAL_ERROR "TurboMind C++20 requires CUDA 12.0 or newer")
  endif()
  ```

- **Windows/MSVC Specifics**  
  On MSVC, it adjusts compiler flags to handle strict preprocessor behavior and disables two-phase template name lookup in CUDA host compilation to accommodate CuTe kernel compilation quirks:
  ```cmake
  add_compile_options($<$<COMPILE_LANGUAGE:CXX>:/Zc:preprocessor>)
  add_compile_options($<$<COMPILE_LANGUAGE:CXX>:/Zc:__cplusplus>)
  set(CMAKE_CUDA_FLAGS "${CMAKE_CUDA_FLAGS} -Xcompiler=/Zc:preprocessor -Xcompiler=/Zc:__cplusplus")
  set(CMAKE_CUDA_FLAGS "${CMAKE_CUDA_FLAGS} -Xcompiler=/Zc:twoPhase-")
  add_compile_definitions(FMT_UNICODE=0)  # work-around fmt unicode check bug on MSVC
  ```

- **Third-party Dependencies**  
  Fetches and integrates key libraries via `FetchContent`:
  - [fmt](https://github.com/fmtlib/fmt) (version 11.1.4) for formatting utilities.
  - [Cutlass](https://github.com/NVIDIA/cutlass) for efficient CUDA GEMM kernels and tensor operations.
  - [yaml-cpp](https://github.com/jbeder/yaml-cpp) for configuration file parsing.
  - [xgrammar](https://github.com/mlc-ai/xgrammar) for parsing and grammar utilities.

- **Feature Flags and Build Options**  
  The CMake adds options such as:
  - `BUILD_MULTI_GPU` (default ON) for multi-GPU support.
  - `BUILD_PY_FFI` (default ON) to build Python bindings.
  - `BUILD_TEST` to enable test binaries.
  - `SPARSITY_SUPPORT` for Ampere sparsity features.
  - `BUILD_FAST_MATH` for fast math build modes.

- **NCCL Detection & Integration**  
  When multi-GPU build is enabled, it attempts to detect NCCL via Python's `nvidia.nccl` package path and system `find_package`. If found, defines `USE_NCCL=1` for conditional compilation enabling NCCL device communication features.

- **Compilation Threads & Parallelism**  
  Allows configuration of NVCC compilation threads (`NVCC_THREADS`), defaulting to 8 to speed up parallel compilation of CUDA kernels.

- **Sanitizer Support**  
  Optional AddressSanitizer (ASAN) and UndefinedBehaviorSanitizer (UBSAN) flags, enabled with environment variables.

### Python Bindings Subproject

`src/turbomind/python/CMakeLists.txt` builds the Python extension `_turbomind` using `pybind11` and links it against core TurboMind components and the `xgrammar` submodule. It also manages RPATHs for CUDA and NCCL libraries ensuring the extension can properly load dependencies at runtime.

---

**Diagram: TurboMind Build System Natural Language to Code Entity Mapping**

```mermaid
flowchart TD
  A["TurboMind CMake Build"] --> B["CMakeLists.txt (root)"]
  B --> C["Feature Flags (BUILD_MULTI_GPU, etc.)"]
  B --> D["FetchContent Third-party libs"]
  B --> E["NCCL detection/usage"]
  B --> F["Platform-specific flags (Windows/MSVC)"]
  B --> G["Submodules Include"]
  G --> H["src/turbomind/python - pybind11"]
  G --> I["src/turbomind/utils - cuda_utils"]
  G --> J["src/turbomind/comm - device communication"]
```

**Sources:** `CMakeLists.txt:1-190`, `src/turbomind/python/CMakeLists.txt:1-44`, `src/turbomind/utils/CMakeLists.txt:1-46`

---

## 2. Core Utilities in `src/turbomind/utils`

TurboMind includes a set of core utility libraries primarily for CUDA programming support, memory management, and debugging aids.

### Core Utility Libraries:

- **cuda_utils**  
  Contains wrappers and helpers for CUDA runtime and driver API calls, error checking macros (`TM_CUDA_CHECK`), device property queries, and device guard RAII classes to manage CUDA device scope. It also includes debug-printing utilities for matrices and templates for division with rounding up.

- **memory_utils**  
  CUDA utilities focused on memory management, likely including pooling and aligned allocations.

- **nvtx_utils**  
  Enables NVTX markers for profiling code execution on GPUs.

- **anomaly_handler**  
  Possibly CUDA diagnostics or error handling utilities.

- **parser**  
  A static library likely related to parsing utilities.

These are statically linked and compiled position-independent for flexibility. They also provide essential building blocks for higher-level modules like kernels, models, and communication layers.

---

## 3. Device Communication Layer

The communication layer in TurboMind provides multi-GPU collective communication primitives optimized for distributed model parallelism. This layer supports two main backends:

- **NCCL Backend** (NVIDIA Collective Communications Library)  
  The standard high-performance GPU communication library.

- **CUDA IPC Backend**  
  Custom CUDA Inter-Process Communication optimized fused allreduce and allgather kernels that leverage CUDA IPC mechanisms to minimize overhead and increase bandwidth by fusing multiple collective operations.

### Design and Implementation Overview

The communication abstractions are defined in interfaces such as `DeviceComm` and `HostComm` in headers like `device_comm.h` and `host_comm.h`.

- **DeviceComm** abstracts communication on the GPU side. Implementations may use NCCL (`NcclCommImpl`) or CUDA IPC fused communication.

- **HostComm** abstracts the CPU-side communication management and group coordination.

- Communication groups and splitting allow logical grouping beyond global rank mappings, supporting tensor parallelism and data parallelism splits.

- The `test_comm.cu` file encapsulates tests for these communication implementations and contains example initialization and running of collective operations such as allreduce and allgather with different data types and token sizes.

### NCCL Communication Implementation

`NcclCommImpl` wraps NCCL communicator initialization, memory allocation via NCCL's transport APIs (`ncclMemAlloc`), and collective communication calls. It manages:

- Buffer registration/deregistration for efficient memory use.

- Device communicator split for multiple groupings.

- Proper cleanup and error reporting with exceptions and logs.

- Helper functions to convert internal data types (`DataType`) to NCCL's `ncclDataType_t`.

### CUDA IPC Fused Collective Routines

Under `src/turbomind/comm/cuda_ipc/`, the implementation provides fused allreduce and allgather kernels that communicate via CUDA IPC handles for direct GPU-to-GPU messaging bypassing host memory staging. This enables lower latency and higher throughput.

- The fused allreduce kernel fuses multiple allreduce operations into a single CUDA kernel launch to reduce kernel launch overhead and memory traffic.

- CUDA IPC mechanisms handle direct memory sharing between processes on the same node, providing shared buffer handles and synchronization.

### Communication Initialization and Usage Flow

The communication system initializes as follows (illustrated in `test_comm.cu`):

1. Use a host group ID system for establishing communication groups across devices (TCP/IP or shared memory based).

2. For each device/rank:
   - Set CUDA device context.
   - Create host communicators (`HostComm`) from the shared group ID.
   - Create device communicators (`DeviceComm`) specifying the backend ("nccl", "cuda_ipc", etc.) and rank.
   - Create split communicators if tensor parallelism is enabled.

3. Collectives like allreduce, allgather, and broadcast are launched on these communicator objects.

---

**Diagram: Communication Layer Entities and Flow**

```mermaid
flowchart TD
  subgraph HostSide
    H1[HostGroupId] --> H2[HostComm (per-rank)]
  end

  subgraph DeviceSide
    D1[DeviceComm Interface]
    D2[NcclCommImpl]
    D3[CUDA IPC Fused Comm]
    D1 --> D2
    D1 --> D3
  end

  H2 --> D1

  D2 -. wraps .-> NCCL[libnccl.so]
  D3 -. uses .-> CUDAIPC[CUDA IPC mechanisms]

  Collectives["AllReduce / AllGather / Broadcast"] --> D1

  NoteLeft["Initialization:\n- GroupId create/import\n- HostComm create\n- DeviceComm create/split\n- Communicator usage"]:::note

  classDef note fill:#fff,stroke:#000,stroke-width:0.5px;
```

---

## 4. Example Communication Test and Usage (Summary from `test_comm.cu`)

- The test driver initializes communication across all available CUDA devices.

- It supports warmup and iteration counts for measuring throughput and correctness.

- Runs diverse collective operations that illustrate data layouts for tensor parallelism (`tp` groups) and data parallelism (`dp`).

- Allreduce tests operate on randomly generated data for half precision (`__half`).

- Demonstrates splitting communicators by groups.

---

# Summary

The TurboMind engine's build system integrates modern CMake tooling with focused support for CUDA 12+, MSVC workarounds, and dependency fetching for fmt, Cutlass, and yaml-cpp. Subprojects include Python bindings using pybind11.

Core utilities in `src/turbomind/utils` provide CUDA error handling, memory utilities, and performance debugging.

The communication layer abstractly supports multi-GPU collective operations using the standard NCCL backend and a custom CUDA IPC fused allreduce/allgather implementation. These are orchestrated by `DeviceComm`/`HostComm` abstractions that initialize communication contexts for efficient distributed tensor parallelism in large language model inference workloads.

---

# References and Sources

- `CMakeLists.txt:1-190`  
- `src/turbomind/python/CMakeLists.txt:1-44`  
- `src/turbomind/utils/CMakeLists.txt:1-46`  
- `src/turbomind/utils/cuda_utils.h:1-161`  
- `src/turbomind/comm/test_comm.cu:1-219`  
- `src/turbomind/comm/nccl/nccl.cu:1-195`

---

