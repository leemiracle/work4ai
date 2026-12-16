<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/hip · page 6 Kernel Language and Programming Model · fetched 2026-11-17 -->

# Kernel Language and Programming Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how-to/hip_cpp_language_extensions.rst](docs/how-to/hip_cpp_language_extensions.rst)
- [docs/how-to/hip_runtime_api/asynchronous.rst](docs/how-to/hip_runtime_api/asynchronous.rst)
- [docs/how-to/hip_runtime_api/call_stack.rst](docs/how-to/hip_runtime_api/call_stack.rst)
- [docs/how-to/hip_runtime_api/error_handling.rst](docs/how-to/hip_runtime_api/error_handling.rst)
- [docs/how-to/hip_runtime_api/hipgraph.rst](docs/how-to/hip_runtime_api/hipgraph.rst)
- [docs/how-to/hip_runtime_api/memory_management/host_memory.rst](docs/how-to/hip_runtime_api/memory_management/host_memory.rst)
- [docs/how-to/performance_guidelines.rst](docs/how-to/performance_guidelines.rst)
- [docs/reference/complex_math_api.rst](docs/reference/complex_math_api.rst)
- [docs/understand/compilers.rst](docs/understand/compilers.rst)
- [docs/understand/hardware_implementation.rst](docs/understand/hardware_implementation.rst)
- [docs/understand/performance_optimization.rst](docs/understand/performance_optimization.rst)
- [docs/understand/programming_model.rst](docs/understand/programming_model.rst)

</details>



This section documents the HIP kernel language, the Single Instruction Multiple Thread (SIMT) programming model, and how these abstractions map to underlying AMD GPU hardware. HIP provides a C++ based language that allows developers to write massively parallel code that is portable across AMD and NVIDIA platforms.

## Overview

The HIP programming model is based on a heterogeneous architecture where a **host** (CPU) manages execution and data movement for one or more **devices** (GPUs) [docs/understand/programming_model.rst:101-104](). HIP extends standard C++ to support this model, providing qualifiers to distinguish between host and device code and built-in variables to identify threads within a parallel grid.

### Relationship of Core Concepts

The following diagram illustrates how the HIP programming model bridges the gap between high-level C++ code and the physical GPU hardware.

**Code-to-Hardware Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Logic Space"
        Kernel["Kernel (__global__)"]
        Grid["Grid (Total Work)"]
        Block["Block (Workgroup)"]
        Thread["Thread (Lane)"]
        Warp["Warp / Wavefront"]
    end

    subgraph "Code Entity Space (HIP C++)"
        Launch["hipLaunchKernelGGL / <<<>>>"]
        GridDim["dim3 gridDim"]
        BlockDim["dim3 blockDim"]
        ThreadIdx["threadIdx.x/y/z"]
        LDS["__shared__ memory"]
        Sync["__syncthreads()"]
    end

    subgraph "Hardware Entity Space (AMD GPU)"
        CP["Command Processor (CP)"]
        ACE["Asynchronous Compute Engine (ACE)"]
        SPI["Shader Processor Input (SPI)"]
        CU["Compute Unit (CU)"]
        SIMD["SIMD Unit / ALU"]
        LDS_HW["Local Data Share (LDS)"]
        VGPR["Vector Registers (VGPR)"]
    end

    Kernel --> Launch --> CP
    Launch --> ACE
    Grid --> GridDim --> ACE
    Block --> BlockDim --> SPI
    SPI --> CU
    Thread --> ThreadIdx --> SIMD
    Warp --> SIMD
    LDS --> LDS_HW
    Sync --> CU
    ThreadIdx -.-> VGPR
```
Sources: [docs/understand/programming_model.rst:41-53](), [docs/understand/hardware_implementation.rst:28-40](), [docs/understand/hardware_implementation.rst:53-58](), [docs/understand/hardware_implementation.rst:92-102](), [docs/how-to/hip_cpp_language_extensions.rst:83-102]()

## 6.1 HIP C++ Language Extensions

HIP extends C++ with specific qualifiers and built-in variables to enable device-side programming. These extensions allow the compiler to generate specialized ISA (Instruction Set Architecture) for GPU compute units.

*   **Function Qualifiers**: HIP uses `__host__`, `__device__`, and `__global__` to define where a function is compiled for and where it can be called from [docs/how-to/hip_cpp_language_extensions.rst:20-58]().
*   **Built-in Variables**: Kernels use `threadIdx`, `blockIdx`, `blockDim`, and `gridDim` to determine their position within the parallel execution grid [docs/how-to/hip_cpp_language_extensions.rst:48-51]().
*   **Memory Qualifiers**: Variables can be placed in different memory hierarchies using qualifiers like `__shared__` (for Local Data Share) or `__constant__` [docs/understand/programming_model.rst:111-118]().
*   **Kernel Launch**: Kernels are launched using the triple-chevron `<<<...>>>` syntax or the `hipLaunchKernelGGL` macro [docs/how-to/hip_cpp_language_extensions.rst:83-85]().
*   **Advanced Features**: HIP supports complex number operations via `hipFloatComplex` [docs/reference/complex_math_api.rst:36-38]() and recursion within kernels, provided the device call stack size is managed [docs/how-to/hip_runtime_api/call_stack.rst:49-55]().

For details, see [HIP C++ Language Extensions](#6.1).

## 6.2 GPU Programming Model

The HIP programming model follows the SIMT (Single Instruction, Multiple Threads) execution paradigm. This model allows thousands of threads to execute the same instruction stream on different data elements.

*   **Thread Hierarchy**: Work is organized into a 3D grid of blocks, where each block contains a 3D array of threads [docs/how-to/hip_cpp_language_extensions.rst:93-96]().
*   **Execution Units**: On AMD hardware, threads are grouped into **wavefronts** (64 threads for CDNA, 32 for RDNA) which execute in lock-step on a SIMD unit [docs/understand/hardware_implementation.rst:152-155]().
*   **Memory Hierarchy**: HIP provides access to various memory types including Global Memory (VRAM), Constant Memory, and Local Data Share (LDS) for high-speed inter-thread communication within a block [docs/understand/hardware_implementation.rst:108-113]().
*   **Hardware Mapping**: The model abstracts the underlying **Compute Units (CU)** and **Shader Engines (SE)**, allowing the same HIP code to run on different GPU generations (e.g., `gfx90a`, `gfx1100`) [docs/understand/compilers.rst:63-78]().
*   **Execution Graphs**: Beyond streams, HIP supports **HIP Graphs** (`hipGraph_t`), which allow pre-defining a task-graph of kernels and memory operations to reduce launch overhead [docs/how-to/hip_runtime_api/hipgraph.rst:11-16]().

**SIMT Execution Flow**
```mermaid
sequenceDiagram
    participant Host as "Host (CPU)"
    participant CP as "Command Processor (CP)"
    participant SPI as "Workgroup Manager (SPI)"
    participant CU as "Compute Unit (CU)"

    Host->>CP: hipLaunchKernelGGL(grid, block, ...)
    CP->>SPI: Dispatch Kernel Workgroups
    SPI->>CU: Map Block to CU (Check VGPR/LDS)
    Note over CU: Resource Check: VGPRs, SGPRs, LDS
    loop Per Wavefront
        CU->>CU: Execute SIMD Instructions (v_add_f32, etc.)
    end
    CU-->>Host: Signal Completion (via Event/Stream Sync)
```
Sources: [docs/understand/hardware_implementation.rst:31-39](), [docs/understand/hardware_implementation.rst:92-102](), [docs/understand/hardware_implementation.rst:168-170](), [docs/understand/compilers.rst:145-148]()

For details, see [GPU Programming Model](#6.2).

## 6.3 Performance Optimization

Optimizing HIP applications requires balancing resource utilization to hide latency and saturate the GPU's massive bandwidth.

*   **Occupancy**: The ratio of active wavefronts to the maximum supported by a Compute Unit. It is limited by register usage (VGPRs) and shared memory (LDS) [docs/how-to/hip_cpp_language_extensions.rst:120-129]().
*   **Memory Coalescing**: Ensuring global memory accesses by threads in a wavefront are grouped into the fewest possible cache line transactions [docs/understand/performance_optimization.rst:151-160]().
*   **Roofline Model**: A visual analysis tool used to determine if a kernel is **compute-bound** (limited by ALU throughput) or **memory-bound** (limited by HBM bandwidth) [docs/understand/performance_optimization.rst:53-67]().
*   **Profiling Tools**: Developers use `rocprofv3` for hardware counters and `amd-smi` for monitoring system-level GPU utilization [docs/how-to/performance_guidelines.rst:61-83]().
*   **Launch Bounds**: The `__launch_bounds__` qualifier allows programmers to provide hints to the compiler to optimize register usage for specific block sizes [docs/how-to/hip_cpp_language_extensions.rst:130-137]().

For details, see [Performance Optimization](#6.3).

---
*Sources: [docs/how-to/hip_cpp_language_extensions.rst](), [docs/understand/programming_model.rst](), [docs/understand/hardware_implementation.rst](), [docs/understand/performance_optimization.rst](), [docs/how-to/performance_guidelines.rst](), [docs/understand/compilers.rst](), [docs/how-to/hip_runtime_api/hipgraph.rst](), [docs/how-to/hip_runtime_api/call_stack.rst]()*

---

