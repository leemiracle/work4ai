<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · page 3 Hardware Backends · fetched 2026-11-19 -->

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/CPUBackend.cpp](source/backend/cpu/CPUBackend.cpp)
- [source/backend/cpu/CPUBackend.hpp](source/backend/cpu/CPUBackend.hpp)
- [source/backend/cpu/CPUBinary.cpp](source/backend/cpu/CPUBinary.cpp)
- [source/backend/cpu/CPUBinary.hpp](source/backend/cpu/CPUBinary.hpp)
- [source/backend/cpu/CPUMatMul.cpp](source/backend/cpu/CPUMatMul.cpp)
- [source/backend/cpu/CPUMatMul.hpp](source/backend/cpu/CPUMatMul.hpp)
- [source/backend/cpu/CPURaster.cpp](source/backend/cpu/CPURaster.cpp)
- [source/backend/cpu/CPURaster.hpp](source/backend/cpu/CPURaster.hpp)
- [source/backend/cpu/ThreadPool.cpp](source/backend/cpu/ThreadPool.cpp)
- [source/backend/cpu/ThreadPool.hpp](source/backend/cpu/ThreadPool.hpp)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/core/Concurrency.h](source/core/Concurrency.h)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [test/core/ThreadPoolTest.cpp](test/core/ThreadPoolTest.cpp)
- [test/speed/MatMulSpeed.cpp](test/speed/MatMulSpeed.cpp)

</details>



This page documents MNN's multi-backend architecture that enables inference across diverse hardware accelerators including CPUs, GPUs, and NPUs. The abstraction layer allows a single model to execute efficiently on different hardware while maintaining a consistent API.

For details on model conversion and optimization, see [Model Conversion and Optimization](#5). For build configuration options that enable specific backends, see [CMake Build Configuration](#4.1).

---

## Backend Abstraction Layer

MNN implements a factory-based backend system where each hardware target provides a `Runtime` and `Backend` implementation. The `Runtime` manages shared resources (thread pools, memory allocators), while `Backend` handles per-inference-session resources and creates hardware-specific operation implementations.

### Backend System Interface

The core of the hardware abstraction is defined in the `Backend` class, which defines how memory is acquired and how executions are created [source/core/Backend.hpp:89-145]().

| Method | Role |
| :--- | :--- |
| `onCreate` | Factory method to create an `Execution` (kernel) for a specific `Op` [source/core/Backend.hpp:163-164](). |
| `onAcquire` | Allocates hardware-specific memory for a `Tensor` [source/core/Backend.hpp:218](). |
| `onExecuteBegin/End` | Hooks for synchronization and command buffer submission [source/core/Backend.hpp:180-184](). |
| `onResizeEnd` | Called when tensor shapes change to re-allocate or re-tune kernels [source/core/Backend.hpp:175](). |

### System Architecture Diagram

This diagram maps the abstract backend interface to concrete system implementations and their primary internal components.

```mermaid
graph TD
    subgraph "Backend Interface [Backend.hpp]"
        B["Backend"]
        R["Runtime"]
    end

    subgraph "CPU Implementation [CPUBackend.cpp]"
        CPUB["CPUBackend"]
        CPUR["CPURuntime"]
        TP["ThreadPool"]
        CF["CoreFunctions"]
    end

    subgraph "Memory Management"
        BA["BufferAllocator"]
        MO["MemObj"]
    end

    B -- "Inherited by" --> CPUB
    R -- "Inherited by" --> CPUR
    CPUB -- "Uses" --> CF
    CPUR -- "Manages" --> TP
    CPUB -- "Allocates via" --> BA
    BA -- "Returns" --> MO
```

**Sources:** [source/core/Backend.hpp:89-184](), [source/backend/cpu/CPUBackend.hpp:27-106](), [source/backend/cpu/CPUBackend.cpp:46-114]()

---

## CPU Backend

The CPU backend is the primary execution target, supporting extensive optimizations for ARM (NEON, SME2), x86 (SSE, AVX), and RISC-V. It manages thread pools and dispatches to architecture-specific kernels.

For details, see [CPU Backend](#3.1).

### CPU Runtime and Threading
MNN provides its own thread pool implementation by default (`MNN_USE_THREAD_POOL`), though it can be configured to use OpenMP via `MNN_OPENMP` [CMakeLists.txt:48-49](). The `CPURuntime` manages thread affinity to bind tasks to specific cores (e.g., "big" vs "little" cores on mobile) via `_bindCPUCore` and `_validateCpuIds` [source/backend/cpu/CPUBackend.cpp:81-114](), [source/backend/cpu/CPUBackend.cpp:126-205]().

### SIMD and Architecture Optimizations
MNN detects CPU features at runtime to select the best available kernels:
*   **ARM:** Supports NEON, BF16, and **SME2** (Scalable Matrix Extension) for high-performance matrix operations [source/backend/cpu/arm/CMakeLists.txt:40-45]().
*   **KleidiAI:** Integration with ARM's KleidiAI library provides highly optimized INT4/INT8 quantization kernels for LLM acceleration [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-81]().
*   **x86:** Supports SSE, AVX2, and AVX512 [CMakeLists.txt:72-73]().

### Convolution Strategies
The CPU backend implements various convolution algorithms via `ConvolutionFloatFactory`:
*   **Winograd:** For 3x3 convolutions to reduce multiplication count.
*   **Strassen:** For large matrix multiplications [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:13-14]().
*   **Tiled:** General purpose optimized implementations like `DenseConvolutionTiledExecutor` [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:158-165]().

**Sources:** [source/backend/cpu/CPURuntime.cpp:206-215](), [source/backend/cpu/arm/CMakeLists.txt:32-55](), [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:121-166](), [source/backend/cpu/ThreadPool.cpp:19-33]()

---

## GPU Backends

GPU backends provide massive parallelism for vision and transformer models. MNN supports Metal, OpenCL, and Vulkan.

For details, see [GPU Backends](#3.2).

### Metal Backend (iOS/macOS)
The Metal backend is optimized for Apple Silicon. It features:
*   **Hardware Matrix Support:** Uses `MNN_METAL_TENSOR` for Metal 4 tensor instructions [CMakeLists.txt:86]().
*   **Precision Control:** Supports specialized float16 and float32 storage paths.
*   **Attention Kernels:** High-performance Flash Attention implementations for transformer-based models.

### OpenCL and Vulkan
*   **OpenCL:** Supports image and buffer memory modes, with auto-tuning for local work group sizes. Can be linked via system library or `dlopen` [CMakeLists.txt:43]().
*   **Vulkan:** Uses compute shaders for cross-platform GPU acceleration.

**Sources:** [CMakeLists.txt:43-86](), [source/core/Backend.hpp:95-100]()

---

## NPU and Specialized Backends

NPU backends delegate computation to dedicated AI hardware, often providing the best performance-per-watt on mobile devices.

For details, see [NPU and Specialized Backends](#3.3).

### Supported NPU Frameworks
*   **Qualcomm QNN:** Targets Snapdragon Hexagon NPUs. MNN supports C++20 for QNN builds on MSVC [CMakeLists.txt:24-28]().
*   **Apple CoreML:** Utilizes the Apple Neural Engine (ANE).
*   **Huawei HIAI:** For Kirin-based NPU acceleration.
*   **Android NNAPI:** A generic interface for various Android-based accelerators.

### Specialized Accelerators
*   **CUDA/TensorRT:** High-performance backends for NVIDIA GPUs.
*   **NeuroPilot:** For MediaTek APU acceleration.

**Sources:** [CMakeLists.txt:24-28](), [source/core/Backend.hpp:95-100]()

---

## Hardware-Software Mapping

The following diagram illustrates how high-level hardware features are mapped to specific code entities and instructions within the MNN codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CPU Thread Affinity"]
        B["ARM SME2 Acceleration"]
        C["LLM Weight Quantization"]
    end

    subgraph "Code Entity Space"
        A --> CPUR["CPURuntime::_bindCPUCore"]
        A --> AFF["MNNSetSchedAffinity"]
        
        B --> SME_DEF["MNN_SME2"]
        B --> SME_ASM["sme2_asm/*.s"]
        
        C --> KAI["KleidiAIConvInt8"]
        C --> LOW_MEM["MNN_LOW_MEMORY"]
    end

    subgraph "Implementation Details"
        CPUR -- "Calls" --> AFF
        SME_DEF -- "Enables" --> SME_ASM
        LOW_MEM -- "Triggers" --> KAI
    end
```

**Sources:** [source/backend/cpu/CPUBackend.cpp:81-114](), [source/backend/cpu/arm/CMakeLists.txt:40-46](), [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:69-81](), [CMakeLists.txt:83-85]()

---

