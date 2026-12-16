# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to the Arm Compute Library (ACL), a collection of low-level machine learning functions optimized for Arm® Cortex®-A, Arm® Neoverse™, and Arm® Mali™ GPU architectures. This document covers the library's purpose, key features, and general architecture. For build instructions, see [Building the Library](#2), and for detailed architecture information, see [Architecture Overview](#1.1).

## Purpose and Scope

The Arm Compute Library is designed to provide highly optimized implementations of common machine learning operations on Arm processors. It serves as a foundation for machine learning frameworks and applications targeting Arm-based devices, from embedded systems to high-performance computing platforms.

Sources: [README.md:12-17]()

## Key Components

The library is organized into three primary components:

```mermaid
flowchart TD
    ACL["Arm Compute Library"]
    ACL --> Core["Core Library (arm_compute)"]
    ACL --> Runtime["Runtime System"]
    ACL --> Graph["Graph API (arm_compute_graph)"]
    
    Core --> NEON["NEON Kernels"]
    Core --> SVE["SVE Kernels (arm_compute_sve)"]
    Core --> SVE2["SVE2 Kernels (arm_compute_sve2)"]
    Core --> Generic["Generic CPU Kernels"]
    Core --> GPU["OpenCL Kernels"]
    
    Runtime --> Scheduler["Scheduler System"]
    Runtime --> MemoryMgmt["Memory Management"]
    Runtime --> TensorMgmt["Tensor Management"]
    
    Graph --> Nodes["Layer Nodes"]
    Graph --> Execution["Graph Execution"]
    Graph --> Optimization["Graph Optimization"]
```

**Diagram: Main Components of the Arm Compute Library**

Sources: [README.md:12-17]()

### Core Library

The Core Library (`arm_compute`) contains the fundamental computational kernels that implement machine learning operations. These kernels are optimized for different Arm architectures:

- NEON-optimized kernels for Arm Cortex-A processors
- SVE-optimized kernels for Arm Neoverse processors
- SVE2-optimized kernels for newer Arm architectures
- Generic CPU implementations for fallback
- OpenCL kernels for Arm Mali GPUs

For more details on the Core Library components, see [Core Library Components](#3).

### Runtime System

The Runtime provides infrastructure for:
- Scheduling operations for execution
- Memory management for tensors
- Execution threading and synchronization

For more details on the Runtime system, see [Runtime](#5).

### Graph API

The Graph API (`arm_compute_graph`) provides a higher-level interface for constructing and executing neural network graphs. It handles:
- Network topology management
- Automatic memory management
- Execution optimization

For more details on the Graph API, see [Graph API](#6).

## Execution Flow

The following diagram illustrates how operations flow from the API level down to optimized hardware execution:

```mermaid
flowchart TD
    subgraph "API Level"
        DirectAPI["Direct C++ API\n(Functions, NEFunctions, CLFunctions)"]
        GraphAPI["Graph API\n(Graph, INode)"]
    end
    
    subgraph "Operator Level"
        Operators["Operators\n(NEConvolutionLayer, CLConvolutionLayer, etc.)"]
    end
    
    subgraph "Kernel Level"
        CPUKernels["CPU Kernels\n(NEGEMMAssemblyDispatch, etc.)"]
        GPUKernels["GPU Kernels\n(CLGEMMMatrixMultiplyKernel, etc.)"]
    end
    
    subgraph "Hardware Level"
        NEON["Arm NEON"]
        SVE["Arm SVE/SVE2"]
        Mali["Arm Mali GPU"]
    end
    
    DirectAPI --> Operators
    GraphAPI --> Operators
    
    Operators --> CPUKernels
    Operators --> GPUKernels
    
    CPUKernels --> NEON
    CPUKernels --> SVE
    GPUKernels --> Mali
```

**Diagram: Execution Flow from API to Hardware**

Sources: [README.md:12-29]()

## Key Features

The Arm Compute Library provides:

| Feature | Description |
|---------|-------------|
| Optimized Kernels | Over 100 machine learning functions optimized for CPU and GPU |
| Multiple Convolution Methods | GEMM, Winograd, FFT, Direct and indirect-GEMM approaches |
| Data Type Support | FP32, FP16, INT8, UINT8, BFLOAT16 |
| Micro-architecture Optimizations | Architecture-specific tuning for key ML primitives |
| Configurable Build | Highly configurable options for lightweight integration |
| Advanced Optimizations | Kernel fusion, fast math, and GPU texture utilization |
| Tuning Capabilities | Device and workload specific tuning via OpenCL tuner and GEMM heuristics |

Sources: [README.md:19-28]()

## Supported Hardware

### CPUs
- Arm® Cortex®-A processor family using Arm® Neon™ technology
- Arm® Neoverse™ processor family
- Arm® Cortex®-R processor family with Armv8-R AArch64 architecture
- Arm® Cortex®-X1 processor
- x86 (with reduced performance)

### GPUs
- Arm® Mali™-G processor family
- Arm® Mali™-T processor family

For detailed information on supported hardware, see [Supported Hardware](#1.2).

Sources: [README.md:73-86]()

## Supported Systems

The library supports multiple operating systems:

- Android™
- Bare Metal
- Linux®
- OpenBSD®
- macOS®
- Tizen™
- QNX® (Experimental)

Sources: [README.md:90-97]()

## Data Management

Tensors are the primary data structures in the library, handling:

```mermaid
flowchart LR
    subgraph "Memory Management"
        TensorAlloc["TensorAllocator"]
        MemMgr["Memory Manager"]
    end
    
    subgraph "Tensor Interface"
        ITensor["ITensor Interface"]
        Tensor["Tensor"]
        SubTensor["SubTensor"]
        TensorInfo["TensorInfo\n(shape, data type, layout)"]
    end
    
    subgraph "Function Execution"
        IFunction["IFunction"]
        NEFunction["NEFunction"]
        CLFunction["CLFunction"]
    end
    
    ITensor --> Tensor
    ITensor --> SubTensor
    Tensor --> TensorInfo
    Tensor --> TensorAlloc
    TensorAlloc --> MemMgr
    
    IFunction --> ITensor
    NEFunction --> ITensor
    CLFunction --> ITensor
```

**Diagram: Tensor System and Data Management**

Sources: [README.md:12-29]()

## Licensing and Contributions

The Arm Compute Library is open source software available under a permissive MIT license. Contributions to the project are accepted under the same license. For information on how to contribute, see [this guide](#).

Sources: [README.md:136-137]()

## Related Resources

The library includes examples, benchmarks, and validation tools to help users understand and effectively utilize the library's capabilities. For more information on using these resources, see [Using the Library](#7).

Sources: [README.md:101-106]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [filelist.json](filelist.json)
- [src/BUILD.bazel](src/BUILD.bazel)

</details>



This document provides a high-level explanation of the Arm Compute Library (ACL) architecture, outlining its major components and their interactions. For specific details on supported hardware, refer to [Supported Hardware](#1.2).

## Purpose and Scope

The Arm Compute Library is a collection of low-level machine learning functions optimized for Arm® Cortex®-A, Arm® Neoverse™, and Arm® Mali™ GPUs architectures. This architecture overview explains how the library is structured to provide both high performance and flexibility across different hardware targets.

## High-Level Architecture

The Arm Compute Library is organized into three main layers, each with specific responsibilities.

```mermaid
graph TD
    subgraph "Application Layer"
        App["Client Applications"]
    end
    
    subgraph "Arm Compute Library Layers"
        Graph["Graph API"]
        Runtime["Runtime"]
        Core["Core Library"]
        
        Graph --> Runtime
        Runtime --> Core
    end
    
    subgraph "Hardware Targets"
        CPU["ARM CPU (NEON/SVE/SVE2)"]
        GPU["ARM Mali GPU (OpenCL)"]
    end
    
    Core --> CPU
    Core --> GPU
    App --> Graph
    App -- "Direct API" --> Runtime
    App -- "C API" --> Runtime
```

Sources: [README.md:12-29](), [filelist.json:2-80]()

### Core Layer

The Core Layer is the foundation of the library, providing:
- Tensor data structures and operations
- Hardware-specific kernel implementations
- Math and utility functions
- Type handling and validation

### Runtime Layer

The Runtime Layer manages execution and resources:
- Memory allocation and management
- Scheduling of operations across available compute resources
- Tensor lifecycle management
- Function and operator implementation

### Graph Layer (Optional)

The Graph Layer provides high-level constructs for deep learning:
- Neural network graph representation
- Optimization passes
- Layer fusion and memory planning
- Automatic backend selection

## Backend Architecture

The library supports multiple backends to target different hardware efficiently.

```mermaid
graph TD
    subgraph "Backend Architecture"
        Operators["Operators Interface"]
        
        subgraph "CPU Backend"
            NEON["NEON Implementation"]
            SVE["SVE Implementation"]
            SVE2["SVE2 Implementation"]
            CPUGeneric["Generic CPU Implementation"]
        end
        
        subgraph "GPU Backend"
            OpenCL["OpenCL Implementation"]
        end
        
        Operators --> NEON
        Operators --> SVE
        Operators --> SVE2
        Operators --> CPUGeneric
        Operators --> OpenCL
    end
```

Sources: [filelist.json:83-872](), [filelist.json:873-1854](), [src/BUILD.bazel:107-374]()

### CPU Backend

The CPU backend contains optimized implementations for different Arm CPU architectures:

- **NEON**: Vector extensions available on all Arm Cortex-A and Neoverse processors
- **SVE**: Scalable Vector Extensions for Armv8.2+
- **SVE2**: Enhanced Scalable Vector Extensions for newer architectures
- **Generic**: Fallback implementations without architecture-specific optimizations

The CPU backend is further organized by data types (FP32, FP16, INT8, etc.) and operators.

### GPU Backend

The GPU backend leverages OpenCL to target Arm Mali GPUs with:
- Custom OpenCL kernels optimized for Mali architecture
- Auto-tuning capabilities for kernel parameters
- Workload-specific optimizations

## Tensor System

The tensor system is the core data structure of the library.

```mermaid
classDiagram
    class ITensor {
        +info() TensorInfo
        +buffer() void*
        +allocate()
        +free()
    }
    
    class Tensor {
        -TensorInfo info
        -ITensorAllocator* allocator
    }
    
    class SubTensor {
        -ITensor* parent
        -TensorShape shape
        -Coordinates coords
    }
    
    class TensorInfo {
        -TensorShape shape
        -Format format
        -DataType data_type
        -size_t num_channels
    }
    
    ITensor <|-- Tensor
    ITensor <|-- SubTensor
    Tensor --> TensorInfo
    SubTensor --> TensorInfo
```

Sources: [filelist.json:19-25](), [filelist.json:56-71]()

Key tensor components:
- `ITensor`: The interface for all tensor objects
- `Tensor`: Concrete implementation for main memory blocks
- `SubTensor`: View into a portion of another tensor
- `TensorInfo`: Metadata about tensor dimensions, data type, etc.

## Memory Management

The memory management system is designed to efficiently allocate and reuse memory.

```mermaid
graph TD
    subgraph "Memory Management"
        ITensorAllocator["ITensorAllocator"]
        TensorAllocator["TensorAllocator"]
        Allocator["Allocator"]
        
        subgraph "Lifetime Management"
            ILifetimeManager["ILifetimeManager"]
            BlobLifetime["BlobLifetimeManager"]
            OffsetLifetime["OffsetLifetimeManager"]
        end
        
        subgraph "Memory Pools"
            IMemoryPool["IMemoryPool"]
            BlobPool["BlobMemoryPool"]
            OffsetPool["OffsetMemoryPool"]
        end
        
        ITensorAllocator --> TensorAllocator
        TensorAllocator --> Allocator
        Allocator --> ILifetimeManager
        ILifetimeManager --> BlobLifetime
        ILifetimeManager --> OffsetLifetime
        BlobLifetime --> BlobPool
        OffsetLifetime --> OffsetPool
    end
```

Sources: [filelist.json:52-64]()

The memory system includes:
- **Allocators**: Handle memory allocation for tensors
- **Lifetime Managers**: Track when memory can be reused
- **Memory Pools**: Manage preallocated memory regions

## Scheduler System

The scheduler controls how operations are executed across available computing resources.

```mermaid
graph TD
    subgraph "Scheduler System"
        IScheduler["IScheduler Interface"]
        
        subgraph "Scheduler Implementations"
            ST["SingleThreadScheduler"]
            CPP["CPPScheduler (C++11 Threads)"]
            OMP["OMPScheduler (OpenMP)"]
        end
        
        IScheduler --> ST
        IScheduler --> CPP
        IScheduler --> OMP
        
        Scheduler["Scheduler Factory"]
        Scheduler --> IScheduler
    end
```

Sources: [filelist.json:57-69](), [filelist.json:88-92]()

The scheduler system provides:
- Thread management for parallelization
- Different backends for threading (single-thread, C++11 threads, OpenMP)
- Workload distribution algorithms

## Operators and Functions

The library provides computational building blocks at two levels:

```mermaid
graph TD
    subgraph "API Layers"
        Functions["Functions (High-Level API)"]
        Operators["Operators (Low-Level API)"]
        Kernels["Kernels (Implementation)"]
        
        Functions --> Operators
        Operators --> Kernels
    end
    
    subgraph "Common Operators"
        Conv["Convolution"]
        Pooling["Pooling"]
        Activation["Activation"]
        GEMM["GEMM (Matrix Multiplication)"]
        ElementWise["Elementwise Operations"]
    end
    
    Operators --> Conv
    Operators --> Pooling
    Operators --> Activation
    Operators --> GEMM
    Operators --> ElementWise
```

Sources: [filelist.json:83-872](), [filelist.json:873-1854]()

### Functions vs. Operators
- **Functions**: High-level API with full memory management and scheduling
- **Operators**: Low-level API for more direct control and composability
- **Kernels**: Actual implementation of computational operations

## Integration Methods

Applications can integrate with the library through multiple interfaces:

| Interface | Description | Use Case |
|-----------|-------------|----------|
| Direct C++ API | Direct control over functions and operators | Fine-grained control and maximum performance |
| Graph API | Neural network graph abstraction | Easier development of deep learning applications |
| C API | C language interface | Language interoperability and bindings |

Sources: [filelist.json:93-111]()

## Execution Flow

The typical execution flow when using the library:

```mermaid
sequenceDiagram
    participant Client as Client Application
    participant Function as Function
    participant Operator as Operator
    participant Scheduler as Scheduler
    participant Kernel as Kernel
    
    Client->>Function: Configure and prepare
    Function->>Operator: Set up operation
    Client->>Function: Run execution
    Function->>Scheduler: Schedule execution
    Scheduler->>Kernel: Dispatch work
    Kernel-->>Scheduler: Complete
    Scheduler-->>Function: Execution finished
    Function-->>Client: Return result
```

Sources: [filelist.json:58-69]()

## Build Systems and Configuration

The library supports multiple build systems:

```mermaid
graph TD
    subgraph "Build Systems"
        SCons["SCons (Primary)"]
        CMake["CMake"]
        Bazel["Bazel (Experimental)"]
        Android["Android.bp"]
    end
    
    subgraph "Build Options"
        Backends["Backend Selection"]
        DataTypes["Data Type Support"]
        Optimizations["Optimization Level"]
        Features["Feature Selection"]
    end
    
    SCons --> BuildTargets["Library Targets"]
    CMake --> BuildTargets
    Bazel --> BuildTargets
    Android --> BuildTargets
    
    BuildTargets --> arm_compute["arm_compute (Core)"]
    BuildTargets --> arm_compute_graph["arm_compute_graph (Graph API)"]
```

Sources: [README.md:39-111](), [src/BUILD.bazel:23-1087]()

The build system allows configuring:
- Target architectures (e.g., armv7, arm64-v8a)
- Enabled backends (CPU only, CPU+GPU)
- Data types supported (FP32, FP16, INT8, etc.)
- Optimization level and debugging features

## File Structure

The library's source code is organized as follows:

```mermaid
graph LR
    subgraph "Repository Structure"
        src["src/"]
        arm_compute["arm_compute/"]
        tests["tests/"]
        examples["examples/"]
    end
    
    src --> core["core/"]
    src --> runtime["runtime/"]
    src --> graph["graph/"]
    src --> common["common/"]
    src --> c["c/ (C API)"]
    src --> cpu["cpu/ (CPU Backend)"]
    src --> gpu["gpu/ (GPU Backend)"]
```

Sources: [filelist.json:1-1855]()

Key directories:
- **core/**: Core data structures and algorithms
- **runtime/**: Execution management
- **graph/**: Graph API implementation
- **cpu/**: CPU backend implementations
- **gpu/**: GPU backend implementations
- **c/**: C API implementation

---

# Page: Supported Hardware

# Supported Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arm_compute/core/CPP/CPPTypes.h](arm_compute/core/CPP/CPPTypes.h)
- [src/common/cpuinfo/CpuInfo.cpp](src/common/cpuinfo/CpuInfo.cpp)
- [src/common/cpuinfo/CpuInfo.h](src/common/cpuinfo/CpuInfo.h)
- [src/core/CPP/CPPTypes.cpp](src/core/CPP/CPPTypes.cpp)

</details>



This page provides detailed information about the hardware architectures and features supported by the Arm Compute Library. The Compute Library has been optimized for specific Arm CPU and GPU architectures, with runtime detection of hardware capabilities to provide optimal performance across a wide range of devices.

For information about building the library for specific hardware targets, see [Building the Library](#2).

## Supported CPU Architectures

The Arm Compute Library provides optimized implementations for the following CPU architectures:

```mermaid
flowchart TD
    subgraph "CPU Support"
        ArmCPUs["Arm CPUs"]
        nonArmCPUs["Non-Arm CPUs"]
        
        ArmCPUs --> CortexA["Cortex-A Family"]
        ArmCPUs --> Neoverse["Neoverse Family"]
        ArmCPUs --> CortexR["Cortex-R Family\nArmv8-R AArch64"]
        ArmCPUs --> CortexX["Cortex-X Family"]
        
        nonArmCPUs --> x86["x86 CPU"]
    end
    
    subgraph "Key CPU Features"
        NEON["NEON"]
        SVE["SVE"]
        SVE2["SVE2"]
        SME["SME"]
        SME2["SME2"]
        FP16["FP16"]
        BF16["BF16"]
        DotProd["Dot Product"]
        I8MM["Integer Matrix\nMultiplication"]
    end
    
    CortexA --> NEON
    CortexA --> FP16
    CortexA --> DotProd
    
    Neoverse --> NEON
    Neoverse --> SVE
    Neoverse --> SVE2
    Neoverse --> FP16
    Neoverse --> BF16
    
    CortexX --> NEON
    CortexX --> FP16
    CortexX --> DotProd
    
    SVE --> I8MM
    SME2 --> "SVE2 Vector Length\nin bytes"
```

Sources: [README.md:74-85](), [arm_compute/core/CPP/CPPTypes.h:43-57]()

### Specific CPU Models

The library specifically optimizes for several Arm CPU models, with custom implementations tailored to their microarchitectures:

| CPU Model | Category | Key Features |
|-----------|----------|-------------|
| A53 | Cortex-A | NEON |
| A55r0/A55r1 | Cortex-A | NEON, optional FP16 |
| A35 | Cortex-A | NEON |
| A73 | Cortex-A | NEON |
| A76 | Cortex-A | NEON, FP16 |
| A510 | Cortex-A | NEON, SVE, SVE2 |
| X1 | Cortex-X | NEON, FP16, Dot Product |
| V1 | Neoverse | NEON, SVE |
| A64FX | HPC | NEON, SVE |
| N1 | Neoverse | NEON, SVE |

Sources: [arm_compute/core/CPP/CPPTypes.h:43-57](), [src/core/CPP/CPPTypes.cpp:46-55]()

### CPU Feature Detection

The library includes runtime detection of CPU features to ensure optimal performance based on the available hardware capabilities. The following CPU features are detected:

- **NEON** - Advanced SIMD instructions for Arm processors
- **FP16** - Half-precision floating-point support
- **BF16** - Brain Floating Point format support
- **Dot Product** - Dot product acceleration instructions
- **SVE** - Scalable Vector Extension
- **SVE2** - Scalable Vector Extension 2
- **SME** - Scalable Matrix Extension
- **SME2** - Scalable Matrix Extension 2
- **I8MM** - 8-bit integer matrix multiplication
- **SVEI8MM** - SVE 8-bit integer matrix multiplication
- **SVEF32MM** - SVE floating-point matrix multiplication
- **FHM** - Floating-point Half-precision Multiply

```mermaid
flowchart LR
    CPUInfo["CPUInfo"]
    CPUInfo -- "Feature Detection" --> CpuCapabilities

    subgraph "CpuCapabilities"
        hasNeon["has_neon()"]
        hasFP16["has_fp16()"]
        hasBF16["has_bf16()"]
        hasDotProd["has_dotprod()"]
        hasSVE["has_sve()"]
        hasSVE2["has_sve2()"]
        hasSME["has_sme()"]
        hasSME2["has_sme2()"]
        hasI8MM["has_i8mm()"]
        hasSVEI8MM["has_svei8mm()"]
        hasSVEF32MM["has_svef32mm()"]
        hasFHM["has_fhm()"]
    end

    subgraph "CPU Identification"
        getCPUModel["get_cpu_model()"]
        getISA["get_isa()"]
    end

    CPUInfo --> getCPUModel
    CPUInfo --> getISA

    subgraph "System Information"
        L1Cache["get_L1_cache_size()"]
        L2Cache["get_L2_cache_size()"]
        CPUNum["get_cpu_num()"]
        CPUNumNonLittle["get_cpu_num_excluding_little()"]
    end

    CPUInfo --> L1Cache
    CPUInfo --> L2Cache
    CPUInfo --> CPUNum
    CPUInfo --> CPUNumNonLittle
```

Sources: [arm_compute/core/CPP/CPPTypes.h:94-150](), [src/common/cpuinfo/CpuInfo.h:62-113](), [src/core/CPP/CPPTypes.cpp:60-169]()

## Supported GPU Architectures

The library provides GPU acceleration through OpenCL for Arm Mali GPUs:

```mermaid
flowchart TD
    subgraph "GPU Support"
        Mali["Arm Mali GPUs"]
        
        Mali --> MaliG["Mali-G Family"]
        Mali --> MaliT["Mali-T Family"]
    end
    
    subgraph "GPU Features"
        OpenCL["OpenCL Kernels"]
        Tuner["Device-specific\nTuning"]
        TextureUtil["Texture\nUtilization"]
    end
    
    MaliG --> OpenCL
    MaliT --> OpenCL
    OpenCL --> Tuner
    OpenCL --> TextureUtil
```

Sources: [README.md:81-83]()

### GPU Optimization Techniques

The library employs several techniques for optimal GPU performance:

- OpenCL kernel optimizations
- Device-specific tuning via OpenCL tuner
- Texture utilization for improved memory access patterns
- Auto-configured workgroup sizes based on GPU capabilities
- Kernel fusion to reduce memory bandwidth requirements

Sources: [README.md:26-28]()

## Data Types and Formats

The library supports multiple data types and formats across both CPU and GPU implementations:

| Data Type | Description | CPU Support | GPU Support |
|-----------|-------------|-------------|-------------|
| FP32 | 32-bit floating point | All CPUs | All supported GPUs |
| FP16 | 16-bit floating point | CPUs with FP16 support | All supported GPUs |
| INT8 | 8-bit integer | All CPUs | All supported GPUs |
| UINT8 | Unsigned 8-bit integer | All CPUs | All supported GPUs |
| BFLOAT16 | Brain floating point | CPUs with BF16 support | Limited |

Sources: [README.md:24]()

### Data Layout Support

The library currently supports both NCHW and NHWC data layouts, though NCHW-specific optimizations are being gradually deprecated in favor of NHWC:

> Note: NCHW data format specific optimizations will gradually be removed from the code base in future releases. The implication of this is that the user is expected to translate NCHW models into NHWC in order to benefit from the optimizations.

Sources: [README.md:2-5]()

## Supported Operating Systems

The Compute Library can be built and run on various operating systems:

```mermaid
flowchart LR
    ACL["Arm Compute Library"]
    
    ACL --> Linux["Linux"]
    ACL --> Android["Android"]
    ACL --> BareMetal["Bare Metal"]
    ACL --> OpenBSD["OpenBSD"]
    ACL --> macOS["macOS"]
    ACL --> Tizen["Tizen"]
    ACL --> QNX["QNX\n(Experimental)"]
```

Sources: [README.md:90-98]()

## Hardware Detection Implementation

The library uses platform-specific mechanisms to detect CPU and GPU capabilities at runtime:

- On Linux, the library uses `/proc/cpuinfo` and auxiliary vector information (`AT_HWCAP`, `AT_HWCAP2`)
- On Android, similar mechanisms are used with additional handling for big.LITTLE CPU arrangements
- On macOS and OpenBSD, `sysctlbyname` is used to query hardware capabilities
- On Windows, `IsProcessorFeaturePresent` is used to detect CPU features
- On bare metal systems, direct access to CPU identification registers is used

The feature detection results are accessible through the `CPUInfo` class, which provides methods to query both the CPU model and supported features.

```mermaid
flowchart TD
    subgraph "Feature Detection Flow"
        Start["Application Start"]
        CPUInfoConstruction["CPUInfo Construction"]
        DetectionMethod["Platform-specific\nDetection Method"]
        PopulateCpuInfo["Populate\nCPU Information"]
        RuntimeCheck["Runtime Feature\nChecks"]
        
        Start --> CPUInfoConstruction
        CPUInfoConstruction --> DetectionMethod
        
        DetectionMethod --> Linux["Linux\n/proc/cpuinfo\nHWCAP values"]
        DetectionMethod --> Android["Android\nSpecial handling\nfor big.LITTLE"]
        DetectionMethod --> macOS["macOS/OpenBSD\nsysctlbyname"]
        DetectionMethod --> Windows["Windows\nIsProcessorFeaturePresent"]
        DetectionMethod --> BareMetal["Bare Metal\nDirect register access"]
        
        Linux --> PopulateCpuInfo
        Android --> PopulateCpuInfo
        macOS --> PopulateCpuInfo
        Windows --> PopulateCpuInfo
        BareMetal --> PopulateCpuInfo
        
        PopulateCpuInfo --> RuntimeCheck
    end
```

Sources: [src/common/cpuinfo/CpuInfo.cpp:353-455](), [src/core/CPP/CPPTypes.cpp:45-55]()

## Thread Affinity and CPU Clusters

For heterogeneous CPU designs like Arm big.LITTLE, the library provides mechanisms to determine the number of CPUs and optimize thread assignment:

- `get_cpu_num()` returns the total number of available CPUs
- `get_cpu_num_excluding_little()` returns the number of "big" cores on Android
- `num_threads_hint()` provides a hint for the optimal number of threads based on CPU topology

This information helps optimize thread scheduling on heterogeneous systems, ensuring compute-intensive tasks are preferentially scheduled on high-performance cores.

Sources: [src/common/cpuinfo/CpuInfo.cpp:476-545](), [src/core/CPP/CPPTypes.cpp:155-169]()

## Example Usage

When using the Compute Library, you can check for specific hardware features and optimize your application accordingly:

```cpp
// Get CPU information
const auto &cpu_info = arm_compute::CPUInfo::get();

// Check for specific features
if(cpu_info.has_fp16()) {
    // Use FP16 optimized path
} else {
    // Fall back to FP32
}

// Check for SVE/SVE2 support
if(cpu_info.has_sve2()) {
    // Use SVE2 optimized kernels
} else if(cpu_info.has_sve()) {
    // Use SVE kernels
} else {
    // Use NEON kernels
}

// Get information about the current CPU
arm_compute::CPUModel model = cpu_info.get_cpu_model();
```

Sources: [arm_compute/core/CPP/CPPTypes.h:78-162](), [src/common/cpuinfo/CpuInfo.h:62-114]()

---

# Page: Building the Library

# Building the Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [SConscript](SConscript)
- [SConstruct](SConstruct)
- [include/half/half.hpp](include/half/half.hpp)

</details>



This document provides a comprehensive guide to building the Arm Compute Library (ACL) using various build systems. It covers build options, platform configurations, architecture-specific settings, and how to compile the library for different target platforms.

## Overview of Build Systems

The Arm Compute Library supports multiple build systems to accommodate different development environments and platforms:

```mermaid
flowchart TD
    subgraph "Build Systems"
        SCons["SCons"]
        CMake["CMake"]
        Bazel["Bazel"]
        Android["Android.bp"]
    end
    
    subgraph "Common Options"
        Arch["Architecture Selection"]
        Features["Feature Selection"]
        DataTypes["Data Type Support"]
        DataLayouts["Data Layout Support"]
        Debug["Debug Settings"]
    end
    
    subgraph "Output Libraries"
        Core["arm_compute (Core)"]
        Graph["arm_compute_graph"]
        SVE["arm_compute_sve"]
        SVE2["arm_compute_sve2"]
    end
    
    SCons --> Common
    CMake --> Common
    Bazel --> Common
    Android --> Common
    
    Common --> Output
    
    Common --> Arch
    Common --> Features
    Common --> DataTypes
    Common --> DataLayouts
    Common --> Debug
    
    Output --> Core
    Output --> Graph
    Output --> SVE
    Output --> SVE2
```

Sources: [SConstruct:92-148](), [CMakeLists.txt:35-50](), [BUILD.bazel:39-85]()

## Common Build Options

Regardless of the build system you choose, the Arm Compute Library offers consistent configuration options:

| Option Category | Description | Examples |
|----------------|-------------|----------|
| Architecture | Target CPU architecture | armv7a, armv8a, armv8.2-a, armv8.6-a, SVE, SVE2 |
| Backends | Computational backends | NEON, OpenCL |
| Data types | Supported data types | FP16, FP32, QASYMM8, INT8 |
| Data layouts | Supported data layouts | NHWC, NCHW |
| Features | Additional features | Logging, Asserts, Multi-threading |
| Build type | Debug or release build | Debug, Release |

The library produces several components during the build process:

1. **arm_compute** - The core library containing optimized kernels
2. **arm_compute_graph** - Graph framework for neural networks
3. **arm_compute_core** - Core components with specific architecture optimizations 
4. **arm_compute_sve** - SVE-specific optimizations
5. **arm_compute_sve2** - SVE2-specific optimizations

Sources: [SConscript:136-132](), [CMakeLists.txt:117-166](), [BUILD.bazel:232-433]()

## Building with SCons

SCons is the primary build system for Arm Compute Library, offering the most comprehensive set of options.

### Basic Usage

```
scons [options]
```

### Key Options

```mermaid
flowchart LR
    subgraph "SCons Options"
        Arch["arch=armv8a|armv8.2-a|..."]
        Backend["neon=1|0 opencl=1|0"]
        OS["os=linux|android|..."]
        Build["build=native|cross_compile"]
        Debug["debug=1|0"]
        Threading["openmp=1|0 cppthreads=1|0"]
        Extra["examples=1|0 logging=1|0"]
    end
    
    subgraph "Configuration Files"
        BuildConfig["build_config"]
        FileList["filelist.json"]
        FileDefs["filedefs.json"]
    end
    
    subgraph "Output Controls"
        BuildDir["build_dir=path"]
        InstallDir["install_dir=path"]
    end
    
    SCons --> Arch
    SCons --> Backend
    SCons --> OS
    SCons --> Build
    SCons --> Debug
    SCons --> Threading
    SCons --> Extra
    
    SCons --> BuildConfig
    BuildConfig --> FileList
    BuildConfig --> FileDefs
    
    SCons --> BuildDir
    SCons --> InstallDir
```

#### Architecture Selection

```bash
scons arch=armv8a                    # ARMv8-A architecture
scons arch=armv8.2-a                 # ARMv8.2-A architecture with FP16 support
scons arch=armv8.2-a-sve             # ARMv8.2-A with SVE support
scons arch=armv8.6-a-sve2            # ARMv8.6-A with SVE2 support
```

#### Backend Selection

```bash
scons neon=1 opencl=0                # NEON only
scons neon=1 opencl=1                # Both NEON and OpenCL
```

#### Build Type

```bash
scons debug=1                        # Debug build with assertions enabled
scons Werror=1                       # Treat warnings as errors
```

#### Multi-threading Support

```bash
scons cppthreads=1 openmp=0          # Use C++11 threads
scons cppthreads=0 openmp=1          # Use OpenMP
```

#### Data Type and Layout Support

```bash
scons data_type_support=fp16,fp32    # Support only FP16 and FP32 data types
scons data_layout_support=nhwc       # Support only NHWC data layout
```

#### Building for Specific Platforms

```bash
scons os=android                     # Build for Android
scons os=bare_metal                  # Build for bare metal (no OS)
```

#### Advanced Configuration

For custom operator sets or specialized builds:

```bash
scons build_config=build_config.json  # Custom build configuration
```

Sources: [SConstruct:92-148](), [SConstruct:183-203](), [SConscript:92-209]()

## Building with CMake

CMake offers a more standardized build system that's widely supported in modern development environments.

### Basic Usage

```bash
mkdir build && cd build
cmake .. [options]
make -j$(nproc)
```

### Key Options

```mermaid
flowchart TD
    subgraph "CMake Options"
        direction LR
        Component["Component Options"]
        Feature["Feature Options"]
        Arch["Architecture Options"]
    end
    
    subgraph "Component Options"
        direction TB
        BuildExamples["ARM_COMPUTE_BUILD_EXAMPLES"]
        BuildSharedLib["ARM_COMPUTE_BUILD_SHARED_LIB"]
        BuildTesting["ARM_COMPUTE_BUILD_TESTING"]
    end
    
    subgraph "Feature Options"
        direction TB
        EnableAsserts["ARM_COMPUTE_ENABLE_ASSERTS"]
        EnableCPPThreads["ARM_COMPUTE_ENABLE_CPPTHREADS"]
        EnableLogging["ARM_COMPUTE_ENABLE_LOGGING"]
        EnableOpenMP["ARM_COMPUTE_ENABLE_OPENMP"]
    end
    
    subgraph "Architecture Options"
        direction TB
        ACArch["ARM_COMPUTE_ARCH"]
        CoreFP16Arch["ARM_COMPUTE_CORE_FP16_ARCH"]
        SVEArch["ARM_COMPUTE_SVE_ARCH"]
        SVE2Arch["ARM_COMPUTE_SVE2_ARCH"]
    end
    
    CMake --> Component
    CMake --> Feature
    CMake --> Arch
```

#### Component Selection

```bash
cmake -DARM_COMPUTE_BUILD_EXAMPLES=ON ..   # Build examples
cmake -DARM_COMPUTE_BUILD_SHARED_LIB=ON .. # Build shared library (default)
cmake -DARM_COMPUTE_BUILD_TESTING=ON ..    # Build tests
```

#### Feature Configuration

```bash
cmake -DARM_COMPUTE_ENABLE_ASSERTS=ON ..   # Enable assertions
cmake -DARM_COMPUTE_ENABLE_LOGGING=ON ..   # Enable logging
cmake -DARM_COMPUTE_ENABLE_OPENMP=ON ..    # Enable OpenMP backend
```

#### Architecture Configuration

```bash
cmake -DARM_COMPUTE_ARCH="armv8-a" ..                    # Base architecture
cmake -DARM_COMPUTE_CORE_FP16_ARCH="armv8.2-a+fp16" ..   # Architecture for FP16 support
cmake -DARM_COMPUTE_SVE_ARCH="armv8.2-a+sve+fp16" ..     # SVE architecture
cmake -DARM_COMPUTE_SVE2_ARCH="armv8.6-a+sve2+fp16" ..   # SVE2 architecture
```

#### Build Type Selection

```bash
cmake -DCMAKE_BUILD_TYPE=Debug ..     # Debug build
cmake -DCMAKE_BUILD_TYPE=Release ..   # Release build (optimized)
```

#### Installation Options

```bash
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..  # Set installation directory
make install                                # Install the library
```

Sources: [CMakeLists.txt:35-60](), [CMakeLists.txt:264-272]()

## Building with Bazel

Bazel provides another option for building the library, which is especially useful for integrating with other Bazel-based projects.

### Basic Usage

```bash
bazel build //:arm_compute                # Build core library
bazel build //:arm_compute_graph          # Build graph library
```

### Key Options

```bash
bazel build --arch=armv8.2-a+fp16 //:arm_compute   # Specify architecture
bazel build --debug=true //:arm_compute            # Debug build
bazel build --openmp=true //:arm_compute           # Enable OpenMP
bazel build --cppthreads=true //:arm_compute       # Enable C++ threads
bazel build --Werror=true //:arm_compute           # Treat warnings as errors
```

Bazel configuration is defined in the `.bazelrc` file and `BUILD.bazel` file, providing a consistent set of options aligned with other build systems.

Sources: [.bazelrc:23-32](), [BUILD.bazel:39-85](), [BUILD.bazel:233-433]()

## Building for Android

The Arm Compute Library can be built for Android using either SCons or the Android build system.

### Using SCons

```bash
scons os=android arch=arm64-v8a opencl=1 neon=1
```

### Using Android.bp

The Android.bp build system support allows integration into the Android Open Source Project (AOSP) or projects using the Android build system.

Sources: [SConstruct:180-200](), [SConscript:46-51]()

## Multi-ISA Support

The Arm Compute Library supports creating binaries that contain optimizations for multiple instruction set architectures (ISAs):

```bash
scons multi_isa=1
```

This creates a binary that includes optimizations for:
- Base ARMv8-A architecture
- ARMv8.2-A with FP16 support  
- SVE extensions
- SVE2 extensions

The library automatically selects the best available implementation at runtime based on CPU features.

```mermaid
flowchart TD
    subgraph "Multi-ISA Build Process"
        direction LR
        Source["Source Files"]
        CompileBase["Compile Base ARMv8-A"]
        CompileFP16["Compile ARMv8.2-A+FP16"]
        CompileSVE["Compile SVE Files"]
        CompileSVE2["Compile SVE2 Files"]
        LinkAll["Link All Objects"]
        Library["Final Library"]
    end
    
    Source --> CompileBase
    Source --> CompileFP16
    Source --> CompileSVE
    Source --> CompileSVE2
    
    CompileBase --> LinkAll
    CompileFP16 --> LinkAll
    CompileSVE --> LinkAll
    CompileSVE2 --> LinkAll
    
    LinkAll --> Library
```

Sources: [SConscript:94-132](), [SConstruct:321-368]()

## Customized Builds

For specialized use cases, the library supports customizing the set of operators, data types, and data layouts that are included in the build:

```bash
scons build_config=custom_config.json
```

The configuration file should be in JSON format:

```json
{
  "operators": ["Convolution", "GEMM", "Pooling", "Softmax"],
  "data_types": ["fp32", "fp16", "qasymm8"],
  "data_layouts": ["nhwc"]
}
```

This allows creating smaller, specialized builds that include only the required functionality.

Sources: [SConscript:376-396](), [SConstruct:482-489]()

## Installation

All build systems support installation of the built libraries and headers:

### SCons
```bash
scons install_dir=/path/to/install
```

### CMake
```bash
cmake -DCMAKE_INSTALL_PREFIX=/path/to/install ..
make install
```

The installation typically includes:
- Library files (static and/or shared)
- Header files
- Example binaries (if built)

Sources: [SConstruct:175-195](), [CMakeLists.txt:264-272]()

---

# Page: SCons Build System

# SCons Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SConscript](SConscript)
- [SConstruct](SConstruct)
- [include/half/half.hpp](include/half/half.hpp)

</details>



This document describes the SCons build system used in the ARM Compute Library, detailing its configuration options, build process, and usage patterns. For information about alternative build systems, see [CMake Build System](#2.2), [Bazel Build System](#2.3), or [Android Build](#2.4).

## Overview

The ARM Compute Library uses SCons as its primary build system. SCons is a Python-based build tool that provides a flexible and extensible way to configure and build the library components. The build system is designed to accommodate various target architectures, operating systems, and feature configurations.

The build configuration is controlled by two main files:
- `SConstruct` - The entry point for SCons that defines build variables and sets up the environment
- `SConscript` - The script that defines how to build the library components

Sources: [SConstruct:1-45](), [SConscript:1-45]()

## Build Process

The SCons build system follows a structured process to compile the ARM Compute Library components.

### Build Flow Diagram

```mermaid
flowchart TD
    subgraph "Build Process"
        Start["SCons Invocation"]
        ParseOpts["Parse Build Options"]
        CreateEnv["Create Build Environment"]
        ConfigArch["Configure Architecture"]
        ConfigToolchain["Configure Toolchain"]
        EnableFeatures["Enable/Disable Features"]
        BuildLibs["Build Libraries"]
        InstallOutput["Install Output"]
    end

    Start --> ParseOpts
    ParseOpts --> CreateEnv
    CreateEnv --> ConfigArch
    ConfigArch --> ConfigToolchain
    ConfigToolchain --> EnableFeatures
    EnableFeatures --> BuildLibs
    BuildLibs --> InstallOutput

    subgraph "Library Components"
        CoreLib["arm_compute-static/shared"]
        GraphLib["arm_compute_graph-static/shared"]
        MultiISA["Multi-ISA Components"]
    end

    BuildLibs --> CoreLib
    BuildLibs --> GraphLib
    BuildLibs --> MultiISA

    subgraph "Library Variants"
        StaticLib["Static Libraries (.a)"]
        SharedLib["Shared Libraries (.so)"]
    end

    CoreLib --> StaticLib
    CoreLib --> SharedLib
    GraphLib --> StaticLib
    GraphLib --> SharedLib
```

Sources: [SConstruct:625-627](), [SConscript:736-772]()

## Build Configuration Options

The SCons build system provides numerous configuration options to customize the build. These options are defined in the `SConstruct` file and can be specified as command-line arguments when invoking SCons.

### Key Configuration Categories

```mermaid
mindmap
    root(("SCons Build Options"))
        Architecture
            ::icon(fa fa-microchip)
            ("armv7a")
            ("arm64-v8a")
            ("arm64-v8.2-a")
            ("arm64-v8.2-a-sve")
            ("arm64-v8.2-a-sve2")
            ("x86_32/x86_64")
        Target_OS
            ::icon(fa fa-laptop)
            ("linux")
            ("android")
            ("tizen")
            ("macos")
            ("bare_metal")
            ("windows")
            ("qnx")
        Features
            ::icon(fa fa-cogs)
            ("neon")
            ("opencl")
            ("cppthreads")
            ("openmp")
            ("logging")
        Data_Types
            ::icon(fa fa-database)
            ("fp16")
            ("fp32")
            ("qasymm8")
            ("qasymm8_signed")
            ("qsymm16")
            ("integer")
        Build_Type
            ::icon(fa fa-wrench)
            ("debug")
            ("release")
            ("multi_isa")
```

Sources: [SConstruct:92-148]()

### Common Build Options

| Option | Description | Default | Allowed Values |
|--------|-------------|---------|---------------|
| `arch` | Target architecture | `armv7a` | `armv7a`, `arm64-v8a`, `arm64-v8.2-a`, `arm64-v8.2-a-sve`, `arm64-v8.2-a-sve2`, etc. |
| `os` | Target operating system | `linux` | `linux`, `android`, `tizen`, `macos`, `bare_metal`, `windows`, `qnx` |
| `neon` | Enable Arm Neon support | `False` | `True`, `False` |
| `opencl` | Enable OpenCL support | `True` | `True`, `False` |
| `debug` | Build with debug info | `False` | `True`, `False` |
| `multi_isa` | Build multi-ISA binary | `False` | `True`, `False` |
| `data_type_support` | Supported data types | `all` | `qasymm8`, `qasymm8_signed`, `qsymm16`, `fp16`, `fp32`, `integer` |
| `data_layout_support` | Supported data layouts | `all` | `nhwc`, `nchw` |

Sources: [SConstruct:92-148](), [SConscript:645-669]()

## SCons Build Components

### Key Files Structure

```mermaid
graph TD
    subgraph "SCons System"
        SConstruct["SConstruct\n(Main entry point)"]
        SConscript["SConscript\n(Library build script)"]
        ExamplesSConscript["examples/SConscript\n(Examples build script)"]
        TestsSConscript["tests/SConscript\n(Tests build script)"]
    end

    subgraph "Configuration Files"
        Filedefs["filedefs.json\n(Architecture definitions)"]
        Filelist["filelist.json\n(Source file lists)"]
    end

    subgraph "Build Functions"
        BuildObj["build_obj_list\n(Build object files)"]
        BuildLibrary["build_library\n(Build library from objects)"]
        BuildMultiISA["build_multiisa_lib_objects\n(Build multi-ISA objects)"]
    end

    SConstruct --> SConscript
    SConstruct --> ExamplesSConscript
    SConstruct --> TestsSConscript
    
    SConscript --> Filedefs
    SConscript --> Filelist
    
    SConscript --> BuildObj
    SConscript --> BuildLibrary
    SConscript --> BuildMultiISA
```

Sources: [SConstruct:625-645](), [SConscript:70-132](), [SConscript:149-208]()

## Build Library Types

The ARM Compute Library SCons build system builds several types of libraries:

### Core Libraries

1. **arm_compute** (static and shared)
   - Core library containing all CPU and GPU kernels
   - Builds with `neon` and/or `opencl` support based on configuration

2. **arm_compute_graph** (static and shared)
   - Graph API library for building neural network models
   - Depends on the core `arm_compute` library

Sources: [SConscript:736-772]()

### Build Output Diagram

```mermaid
graph LR
    subgraph "Source Files"
        Common["/src/core/Common Files"]
        CPU["/src/core/CPU Files"]
        GPU["/src/core/CL Files"]
        Graph["/src/graph Files"]
    end

    subgraph "Build Configurations"
        Multi["Multi-ISA Build"]
        Single["Single Architecture Build"]
    end

    subgraph "Library Outputs"
        CoreStatic["libarm_compute-static.a"]
        CoreShared["libarm_compute.so"]
        GraphStatic["libarm_compute_graph-static.a"]
        GraphShared["libarm_compute_graph.so"]
    end

    Common --> Multi
    Common --> Single
    CPU --> Multi
    CPU --> Single
    GPU --> Multi
    GPU --> Single
    
    Multi --> CoreStatic
    Multi --> CoreShared
    Single --> CoreStatic
    Single --> CoreShared
    
    Graph --> GraphStatic
    Graph --> GraphShared
    
    CoreShared --> GraphShared
```

Sources: [SConscript:734-772]()

## Multi-ISA Support

The ARM Compute Library SCons build system supports building multi-ISA binaries, which include optimized code paths for different architectural features.

### Multi-ISA Build Process

```mermaid
flowchart TD
    Start["Multi-ISA Build"] --> Config["Configure for multiple ISAs"]
    Config --> BuildBase["Build base architecture files\n(ARMv8-A)"]
    BuildBase --> BuildFP16["Build FP16 specific files\n(ARMv8.2-A)"]
    BuildFP16 --> BuildSVE["Build SVE specific files\n(ARMv8.2-A-SVE)"]
    BuildSVE --> BuildSVE2["Build SVE2 specific files\n(ARMv8.6-A-SVE2)"]
    BuildSVE2 --> Combine["Combine into unified libraries"]
    
    Combine --> StaticLib["arm_compute-static"]
    Combine --> SharedLib["arm_compute"]
```

Sources: [SConscript:94-132](), [SConscript:736-738]()

### Multi-ISA Configuration Requirements

- Enabled with `multi_isa=1` build option
- Currently only supported for ARMv8 architecture family
- Automatically includes optimizations for:
  - Base ARMv8-A features
  - ARMv8.2-A with FP16 support
  - ARMv8.2-A with SVE support
  - ARMv8.6-A with SVE2 support

Sources: [SConstruct:321-335](), [SConscript:645-704]()

## Usage Examples

### Basic Build Command

To build the ARM Compute Library with default options:

```bash
scons -j8
```

### Building with Custom Options

To build for a specific architecture with OpenCL support:

```bash
scons arch=arm64-v8a opencl=1 neon=1 -j8
```

To build a debug version:

```bash
scons debug=1 -j8
```

### Building Multi-ISA Libraries

To build a multi-ISA version with support for all architectures:

```bash
scons multi_isa=1 -j8
```

### Filtering Data Types and Layouts

To build only with specific data type and layout support:

```bash
scons data_type_support=fp32,fp16 data_layout_support=nhwc -j8
```

### Custom Build Configuration

The SCons build system supports using a custom build configuration file to specify operators, data types, and layouts:

```bash
scons build_config=custom_config.json -j8
```

Where `custom_config.json` might contain:

```json
{
  "operators": ["Convolution", "GEMM", "Softmax"],
  "data_types": ["fp32", "fp16"],
  "data_layouts": ["nhwc"]
}
```

Sources: [SConscript:610-626](), [SConstruct:92-148]()

## Advanced Configuration

### Operating System Specific Settings

The build system applies different compiler flags and library dependencies based on the target operating system.

| OS | Compiler | Special Flags | Extra Libraries |
|----|----------|--------------|-----------------|
| Linux | g++ | - | pthread, dl |
| Android | clang++ | -pie, -static-libstdc++ | dl |
| macOS | clang++ | - | - |
| Windows | clang-cl | /std:c++14, /EHa | - |
| Bare Metal | g++ | -fPIC, -static | - |

Sources: [SConstruct:502-522]()

### Architecture-Specific Settings

Different target architectures require different compiler flags:

| Architecture | Compiler Flags | Enabled Features |
|--------------|----------------|------------------|
| ARMv7-A | -march=armv7-a -mthumb -mfpu=neon | NEON |
| ARMv8-A | -march=armv8-a | NEON |
| ARMv8.2-A | -march=armv8.2-a+fp16 | NEON, FP16 |
| ARMv8.2-A-SVE | -march=armv8.2-a+sve+fp16+dotprod | NEON, SVE, FP16 |
| ARMv8.6-A-SVE2 | -march=armv8.6-a+sve2+fp16+dotprod | NEON, SVE, SVE2, FP16, BF16, I8MM |

Sources: [SConstruct:336-378]()

## Conclusion

The SCons build system provides a flexible and powerful method for building the ARM Compute Library with support for various architectures, operating systems, and features. By understanding the available options and configuration patterns, developers can create optimized builds tailored to specific deployment environments.

For information about other build systems available in the ARM Compute Library, refer to [CMake Build System](#2.2), [Bazel Build System](#2.3), or [Android Build](#2.4).

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This page documents the CMake build system for the Arm Compute Library, showing how to build the library using CMake, available configuration options, and library components that get built. For information about alternative build systems, see [SCons Build System](#2.1), [Bazel Build System](#2.3), or [Android Build](#2.4).

## Introduction

CMake provides a modern, cross-platform build system for the Arm Compute Library. It allows building the library with various configurations tailored to different hardware targets and use cases. The CMake build system supports building both static and shared libraries, examples, and test programs.

Sources: [CMakeLists.txt:1-33]()

## Requirements

- CMake 3.13 or newer
- C++ compiler with C++14 support
- For specific architectures: compiler support for NEON, SVE, SVE2, etc.

Sources: [CMakeLists.txt:23-33]()

## Build Structure Overview

```mermaid
flowchart TD
    subgraph "CMake Build Process"
        Config["Configure with CMake"]
        Generate["Generate Build Files"]
        Build["Build Library"]
        Install["Optional: Install"]
    end
    
    Config --> Generate
    Generate --> Build
    Build --> Install
    
    subgraph "CMake Configuration Options"
        CompOpt["Component Options\n- Examples\n- Shared Library\n- Testing"]
        FeatureOpt["Feature Options\n- Asserts\n- C++ Threads\n- Logging\n- OpenMP"]
        DebugOpt["Debug Options\n- Code Coverage\n- Sanitizers"]
        ArchOpt["Architecture Options\n- Target CPU Architecture"]
    end
    
    CompOpt --> Config
    FeatureOpt --> Config
    DebugOpt --> Config
    ArchOpt --> Config
```

Sources: [CMakeLists.txt:35-60]()

## Basic Usage

### Building the Library

To build the library using CMake, follow these steps:

1. Create a build directory:
```bash
mkdir build && cd build
```

2. Configure the build:
```bash
cmake ..
```

3. Build the library:
```bash
cmake --build .
```

4. (Optional) Install the library:
```bash
cmake --build . --target install
```

Sources: [CMakeLists.txt:264-272]()

## Library Components

The ARM Compute Library is divided into several components, each compiled with specific architecture optimizations:

```mermaid
flowchart TD
    subgraph "ARM Compute Library Components"
        arm_compute["arm_compute\n(Final Library)"]
        arm_compute_core["arm_compute_core\n(Core Functionality)"]
        arm_compute_core_fp16["arm_compute_core_fp16\n(FP16 Support)"]
        arm_compute_sve["arm_compute_sve\n(SVE Optimizations)"]
        arm_compute_sve2["arm_compute_sve2\n(SVE2 Optimizations)"]
        arm_compute_graph["arm_compute_graph\n(Graph API)"]
    end
    
    arm_compute_core --> arm_compute
    arm_compute_core_fp16 --> arm_compute
    arm_compute_sve --> arm_compute
    arm_compute_sve2 --> arm_compute
    arm_compute_graph --> arm_compute
```

Each component is compiled with specific architecture flags to enable optimizations for different CPU architectures:

| Component | Architecture Flag | Purpose |
|-----------|-------------------|---------|
| arm_compute_core | ARM_COMPUTE_ARCH | Basic library functionality |
| arm_compute_core_fp16 | ARM_COMPUTE_CORE_FP16_ARCH | Half-precision floating-point support |
| arm_compute_sve | ARM_COMPUTE_SVE_ARCH | SVE vector extension optimizations |
| arm_compute_sve2 | ARM_COMPUTE_SVE2_ARCH | SVE2 vector extension optimizations |
| arm_compute_graph | ARM_COMPUTE_ARCH | Graph API for neural networks |

Sources: [CMakeLists.txt:116-184](), [src/CMakeLists.txt:23-101](), [src/CMakeLists.txt:103-339](), [src/CMakeLists.txt:341-364](), [src/CMakeLists.txt:366-995](), [src/CMakeLists.txt:997-1081]()

## Configuration Options

### Component Build Options

These options control which components of the ARM Compute Library to build:

| Option | Default | Description |
|--------|---------|-------------|
| ARM_COMPUTE_BUILD_EXAMPLES | OFF | Build example programs |
| ARM_COMPUTE_BUILD_SHARED_LIB | ON | Build as a shared library (otherwise static) |
| ARM_COMPUTE_BUILD_TESTING | OFF | Build tests |

Sources: [CMakeLists.txt:35-38]()

### Feature Build Options

These options control library features:

| Option | Default | Description |
|--------|---------|-------------|
| ARM_COMPUTE_ENABLE_ASSERTS | OFF | Enable assertion checks |
| ARM_COMPUTE_ENABLE_CPPTHREADS | OFF | Enable C++11 threads backend |
| ARM_COMPUTE_ENABLE_LOGGING | OFF | Enable logging functionality |
| ARM_COMPUTE_ENABLE_OPENMP | ON | Enable OpenMP multithreading |
| ARM_COMPUTE_ENABLE_WERROR | OFF | Treat warnings as errors |

Sources: [CMakeLists.txt:40-45]()

### Debugging Options

These options are useful for development and debugging:

| Option | Default | Description |
|--------|---------|-------------|
| ARM_COMPUTE_ENABLE_CODE_COVERAGE | OFF | Enable code coverage generation |
| ARM_COMPUTE_ENABLE_SANITIZERS | OFF | Enable sanitizers (AddressSanitizer, etc.) |
| ARM_COMPUTE_USE_LIBCXX | OFF | Use libc++ instead of the default stdlib |

Sources: [CMakeLists.txt:47-50]()

### Architecture Options

These options specify the target architecture for different library components:

| Option | Default | Description |
|--------|---------|-------------|
| ARM_COMPUTE_ARCH | armv8-a | Architecture for core library |
| ARM_COMPUTE_CORE_FP16_ARCH | armv8.2-a+fp16 | Architecture requiring fp16 support |
| ARM_COMPUTE_SVE_ARCH | armv8.2-a+sve+fp16+dotprod | Architecture for SVE library |
| ARM_COMPUTE_SVE2_ARCH | armv8.6-a+sve2+fp16+dotprod | Architecture for SVE2 library |

Sources: [CMakeLists.txt:52-56]()

### Additional Options

| Option | Default | Description |
|--------|---------|-------------|
| ARM_COMPUTE_C_STANDARD | 99 | C standard to use |
| ARM_COMPUTE_CXX_STANDARD | 14 | C++ standard to use |

Sources: [CMakeLists.txt:58-60]()

## Advanced Build Configurations

### Custom Build Configurations

For custom build configurations, you can directly set CMake options with `-D` when configuring:

```bash
cmake -DARM_COMPUTE_ARCH=armv8.2-a \
      -DARM_COMPUTE_BUILD_EXAMPLES=ON \
      -DARM_COMPUTE_ENABLE_OPENMP=ON \
      ..
```

### Cross-Compilation Example

For cross-compilation, you need to provide a CMake toolchain file:

```bash
cmake -DCMAKE_TOOLCHAIN_FILE=<path_to_toolchain_file> \
      -DARM_COMPUTE_ARCH=armv8-a \
      ..
```

## Including Example and Test Programs

When building examples (`ARM_COMPUTE_BUILD_EXAMPLES=ON`), the system compiles example applications demonstrating library usage. These examples are categorized into:

1. NEON examples: Demonstrating the direct C++ API
2. Graph examples: Demonstrating the Graph API

Similarly, when building tests (`ARM_COMPUTE_BUILD_TESTING=ON`), the system builds:

1. Validation tests: Verify correctness of operators
2. Benchmark tests: Measure performance

```mermaid
flowchart LR
    subgraph "Buildable Targets"
        Libraries["Library Targets"]
        Examples["Example Programs"]
        Tests["Test Programs"]
    end
    
    subgraph "Libraries"
        arm_compute["arm_compute"]
        arm_compute_graph["arm_compute_graph"]
        arm_compute_core["arm_compute_core"]
        arm_compute_core_fp16["arm_compute_core_fp16"]
        arm_compute_sve["arm_compute_sve"]
        arm_compute_sve2["arm_compute_sve2"]
    end
    
    subgraph "Example Programs"
        NEONExamples["NEON Examples\n(Direct C++ API)"]
        GraphExamples["Graph Examples\n(Graph API)"]
    end
    
    subgraph "Test Programs"
        Validation["Validation Tests"]
        Benchmark["Benchmark Tests"]
    end
    
    Libraries --- Examples
    Libraries --- Tests
```

Sources: [CMakeLists.txt:188-204](), [CMakeLists.txt:208-242]()

## Integration with Other Build Systems

The CMake build system is designed to work alongside other build systems like SCons, Bazel, and Android.bp. Each build system creates compatible library artifacts with similar options, allowing for flexibility depending on the development environment.

Sources: [CMakeLists.txt:1-273]()

---

# Page: Bazel Build System

# Bazel Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [BUILD.bazel](BUILD.bazel)

</details>



## Purpose and Scope

This document provides a comprehensive guide to building the ARM Compute Library using the Bazel build system. Bazel offers an alternative to the other build systems supported by the library. For information about other build options, see [SCons Build System](#2.1) or [CMake Build System](#2.2).

## Overview

Bazel is an open-source build and test tool similar to Make, Maven, and Gradle. The ARM Compute Library's Bazel configuration supports building the core libraries with various optimization options and architecture-specific features.

```mermaid
flowchart TD
    subgraph "Bazel Build System"
        bazelrc["bazelrc Configuration"]
        build["BUILD.bazel"]
        flags["Build Flags"]
        targets["Library Targets"]
    end
    
    bazelrc -->|"defines default\nflags and settings"| flags
    build -->|"defines"| targets
    flags -->|"configures"| targets
    
    subgraph "Library Targets"
        arm_compute["arm_compute"]
        arm_compute_graph["arm_compute_graph"]
        arm_compute_sve["arm_compute_sve"]
        arm_compute_sve2["arm_compute_sve2"]
    end
```

Sources: [.bazelrc:1-43](), [BUILD.bazel:1-434]()

## Build Configuration

The Bazel build system is configured through two main files:
- `.bazelrc` - Contains default compiler flags and aliases
- `BUILD.bazel` - Contains the build rules and targets

### Build Flags

The build system supports the following flags to customize the build process:

| Flag | Default | Description |
|------|---------|-------------|
| `--debug` | False | Enable debug mode (adds debug symbols, disables optimization) |
| `--Werror` | False | Treat warnings as errors |
| `--logging` | False | Enable logging |
| `--openmp` | True | Enable OpenMP scheduler |
| `--cppthreads` | False | Enable C++ threads scheduler |
| `--enable_bf16_validation` | False | Enable BF16 validation |
| `--enable_sve_validation` | False | Enable SVE validation |
| `--arch` | armv8-a | Target architecture (options: armv8-a, armv8.2-a+fp16) |
| `--thread_local_scheduler` | True | Enable thread local scheduler |

These flags have been defined as aliases in the `.bazelrc` file, so they can be used directly on the command line without needing to specify the full target path.

Sources: [BUILD.bazel:37-95](), [.bazelrc:33-42]()

## Library Targets

The Bazel build system defines four main library targets:

```mermaid
graph TD
    subgraph "ARM Compute Library Targets"
        arm_compute["arm_compute\n(Core and Runtime)"]
        arm_compute_graph["arm_compute_graph\n(Graph API)"]
        arm_compute_sve["arm_compute_sve\n(SVE-optimized)"]
        arm_compute_sve2["arm_compute_sve2\n(SVE2-optimized)"]
    end
    
    arm_compute_graph -->|"depends on"| arm_compute
    arm_compute -->|"depends on"| arm_compute_sve
    arm_compute -->|"depends on"| arm_compute_sve2
    
    subgraph "Features and Optimizations"
        neon["NEON Support"]
        fp16["FP16 Support"]
        sve["SVE Support"]
        sve2["SVE2 Support"]
        bf16["BF16 Support"]
    end
    
    arm_compute -->|"includes"| neon
    arm_compute -->|"can include"| fp16
    arm_compute_sve -->|"includes"| sve
    arm_compute_sve -->|"includes"| bf16
    arm_compute_sve2 -->|"includes"| sve2
    arm_compute_sve2 -->|"includes"| bf16
```

Sources: [BUILD.bazel:233-433]()

### arm_compute

This is the core and runtime library target, containing the basic functionality of the ARM Compute Library. It includes CPU optimizations using NEON and can be configured to support FP16 operations based on the target architecture.

Key components:
- Core library functionality
- Runtime components
- NEON optimized kernels

Sources: [BUILD.bazel:369-433]()

### arm_compute_graph

This library target provides the Graph API functionality, which allows for building and executing neural network graphs.

Key components:
- Graph API framework
- Layer nodes
- Graph execution

Sources: [BUILD.bazel:233-263]()

### arm_compute_sve

This library target contains SVE (Scalable Vector Extension) optimized implementations of key operations. It's built with SVE-specific compiler flags and includes:

- SVE-optimized kernels
- BF16 (Brain Floating Point 16-bit) support
- Optimized SVE GEMM operations

The target is compiled with `-march=armv8.2-a+sve+fp16+dotprod` to enable all necessary architectural features.

Sources: [BUILD.bazel:320-364]()

### arm_compute_sve2

This library target contains SVE2 (Scalable Vector Extension v2) optimized implementations, with similar components to the SVE target but optimized for the SVE2 instruction set.

The target is compiled with `-march=armv8.6-a+sve2+fp16+dotprod` to enable all SVE2-specific features.

Sources: [BUILD.bazel:268-314]()

## Build Process Configuration

The build process can be configured with various options that affect the compilation and features of the resulting libraries.

### Compilation Flags

The default compilation flags include:
- Wall, Wextra, pedantic for strict warnings
- C++14 standard
- Architecture-specific flags based on the `--arch` option

Additional flags are added conditionally:
- Debug mode adds `-O0 -g -gdwarf-2`
- Release mode (default) uses `-O3`
- OpenMP support adds `-fopenmp`

Sources: [.bazelrc:23-28](), [BUILD.bazel:379-398]()

### Preprocessor Definitions

The build system defines a common set of preprocessor definitions for all targets:

```mermaid
graph TD
    subgraph "Common Preprocessor Definitions"
        base["Base Definitions"]
        conditional["Conditional Definitions"]
    end
    
    base -->|"includes"| neon["ENABLE_NEON"]
    base -->|"includes"| cpu["ARM_COMPUTE_CPU_ENABLED"]
    base -->|"includes"| types["Data Type Support\nFP32, QASYMM8, etc."]
    base -->|"includes"| layouts["Data Layout Support\nNHWC, NCHW"]
    
    conditional -->|"debug=true"| debug["ARM_COMPUTE_DEBUG_ENABLED\nARM_COMPUTE_ASSERTS_ENABLED"]
    conditional -->|"logging=true"| logging["ARM_COMPUTE_LOGGING_ENABLED"]
    conditional -->|"cppthreads=true"| cpp["ARM_COMPUTE_CPP_SCHEDULER"]
    conditional -->|"openmp=true"| omp["ARM_COMPUTE_OPENMP_SCHEDULER"]
    conditional -->|"arch=armv8.2-a+fp16"| fp16["ENABLE_FP16_KERNELS\nARM_COMPUTE_ENABLE_FP16"]
    conditional -->|"thread_local_scheduler=true"| tls["ARM_COMPUTE_THREAD_LOCAL_SCHEDULER"]
```

Sources: [BUILD.bazel:172-216]()

## Building with Bazel

### Prerequisites

To build with Bazel, you need:
- Bazel build system installed (version 4.0 or newer recommended)
- Compatible C++ compiler (GCC 10+ or Clang 10+)

### Basic Build Command

To build the entire ARM Compute Library using default options:

```bash
bazel build //:arm_compute
```

### Building Specific Components

To build individual library components:

```bash
bazel build //:arm_compute_graph  # Build just the Graph API
bazel build //:arm_compute_sve    # Build just the SVE-optimized library
bazel build //:arm_compute_sve2   # Build just the SVE2-optimized library
```

### Customizing the Build

You can customize the build using the flags described in the Build Flags section:

```bash
# Build with debug symbols and FP16 support
bazel build //:arm_compute --debug=true --arch=armv8.2-a+fp16

# Build with C++ threads instead of OpenMP
bazel build //:arm_compute --openmp=false --cppthreads=true
```

Sources: [.bazelrc:33-42](), [BUILD.bazel:37-95]()

## Relationship to Other Build Systems

The Bazel build system is an alternative to the primary SCons and CMake build systems. While it provides similar functionality, there are some differences:

1. Bazel uses a more declarative approach to dependency management
2. Build configuration options are controlled through command-line flags
3. Some advanced features available in SCons or CMake might not be fully supported in Bazel

For projects that already use Bazel, this build system provides an easy integration path for the ARM Compute Library.

## Conclusion

The Bazel build system for ARM Compute Library provides a modern, efficient way to build the library with customizable options for different architectures and optimization levels. By leveraging Bazel's dependency management and parallel build capabilities, developers can easily integrate the ARM Compute Library into their Bazel-based projects.

---

# Page: Android Build

# Android Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android.bp](Android.bp)
- [README.md](README.md)

</details>



This page provides instructions for building the ARM Compute Library for Android platforms. It details the Android-specific build process using Android.bp, configuration options, and pre-built binary alternatives.

## Overview

The ARM Compute Library supports Android as a target platform through its Android.bp build system integration. This allows the library to be built as part of an Android platform build or as a standalone component for Android applications that need optimized machine learning operations.

Sources: [README.md:61-64](), [Android.bp]()

## Prerequisites

Before building the ARM Compute Library for Android, you need:

1. Android NDK (Native Development Kit)
2. Android build system setup (Soong)
3. ARM Compute Library source code

Sources: [README.md:91-97]()

## Android Build System Structure

The ARM Compute Library uses an Android.bp file to define how the library should be built for Android platforms. The build file consists of three main components:

```mermaid
flowchart TD
    subgraph "Android.bp Structure"
        Bootstrap["bootstrap_go_package:
        arm_compute_library_nn_driver"]
        Defaults["arm_compute_library_defaults:
        acl-default-cppflags"]
        Library["cc_library_static:
        arm_compute_library"]
    end
    
    Bootstrap --> |"enables build plugins"| Library
    Defaults --> |"provides default flags"| Library
    
    Library --> |"includes"| Sources["Core Library Sources"]
    Library --> |"specifies"| Includes["Include Directories"]
    Library --> |"has"| ArchSources["Architecture-specific Sources"]
    
    ArchSources --> ARM["arm (ARMv7-A)"]
    ArchSources --> ARM64["arm64 (ARMv8-A)"]
```

1. **bootstrap_go_package**: Sets up the build plugins for the Android build system
2. **arm_compute_library_defaults**: Defines default compiler flags and options
3. **cc_library_static**: Defines the static library target with source files

Sources: [Android.bp:134-149](), [Android.bp:151-171](), [Android.bp:173-177]()

## Build Configuration Options

The Android build configuration specifies various compiler flags and options to control the features enabled in the library:

```cpp
cppflags: [
    "-std=c++14",
    "-fexceptions",
    "-DBOOST_NO_AUTO_PTR",
    "-DEMBEDDED_KERNELS",
    "-DARM_COMPUTE_ASSERTS_ENABLED",
    "-DARM_COMPUTE_CPP_SCHEDULER",
    "-DENABLE_NEON",
    "-DARM_COMPUTE_ENABLE_NEON"
    // Additional flags...
]
```

These flags enable:
- C++14 support
- Exception handling
- NEON acceleration
- C++ thread scheduler
- Runtime assertions
- Embedded OpenCL kernels (when building with OpenCL support)

Sources: [Android.bp:151-171]()

## Building the Library

To build the ARM Compute Library for Android:

1. **Set up the Android build environment**:
   ```bash
   source build/envsetup.sh
   lunch <target>
   ```

2. **Build the library**:
   ```bash
   m arm_compute_library
   ```

3. **Locate the built library**:
   The static library will be generated at:
   ```
   $OUT/obj/STATIC_LIBRARIES/arm_compute_library_intermediates/arm_compute_library.a
   ```

Sources: [Android.bp:173-177]()

## Architecture-Specific Optimizations

The Android build system compiles architecture-specific implementations based on the target architecture:

| Architecture | Features | Source File Examples |
|--------------|----------|----------------------|
| arm (32-bit) | NEON | `a32_sgemm_8x6` implementations |
| arm64 (64-bit) | NEON, SVE, SVE2 | `a64_fp32_nhwc_*`, `sve_*` implementations |

The architecture-specific code provides optimized versions of key functions:
- Convolution operations
- GEMM (General Matrix Multiplication)
- Depthwise convolution
- Pooling operations
- Activation functions

```mermaid
flowchart TD
    subgraph "Architecture-Specific Implementation Selection"
        Target["Target Architecture"] --> Detect["Detect Available Features"]
        Detect --> Select["Select Optimized Implementation"]
        Select --> Compile["Compile Selected Sources"]
    end
    
    Compile --> ARM32["32-bit ARM:
    NEON Implementations"]
    Compile --> ARM64["64-bit ARM:
    NEON/SVE/SVE2 Implementations"]
    
    ARM32 --> NEON32["NEON Kernels:
    a32_sgemm_*"]
    
    ARM64 --> NEON64["NEON Kernels:
    a64_*"]
    ARM64 --> SVE["SVE Kernels:
    sve_*"]
    ARM64 --> SVE2["SVE2 Kernels:
    sme_*"]
```

Sources: [Android.bp:1029-1406]()

## Pre-built Binary Options

If you don't want to build from source, the ARM Compute Library provides pre-built binaries for Android:

| Architecture | Variant | Binary Package |
|--------------|---------|----------------|
| arm64-v8a | CPU-only | arm_compute-vXX.XX-android-aarch64-cpu-bin.tar.gz |
| arm64-v8a | CPU+GPU | arm_compute-vXX.XX-android-aarch64-cpu-gpu-bin.tar.gz |

The pre-built binaries include security and good coding practice flags:
```
-Wall, -Wextra, -Wformat=2, -Winit-self, -Wstrict-overflow=2, -Wswitch-default,
-Woverloaded-virtual, -Wformat-security, -Wctor-dtor-privacy, -Wsign-promo,
-Weffc++, -pedantic, -fstack-protector-strong
```

Sources: [README.md:46-68](), [README.md:70-71]()

## OpenCL Support

The Android build can include OpenCL support for GPU acceleration on Mali GPUs. The OpenCL kernels are embedded in the library when built with OpenCL support enabled.

**Note:** The OpenCL sources are NOT required by the Android NNAPI driver and are used for CI purposes only, as mentioned in the Android.bp file.

Sources: [Android.bp:6-132]()

## Build Process Flow

The Android build process follows this sequence:

```mermaid
flowchart TD
    Start["Start Android Build"] --> Env["Setup Build Environment"]
    Env --> Parse["Parse Android.bp"]
    Parse --> Configure["Configure Build"]
    Configure --> Compile["Compile Source Files"]
    Compile --> Link["Create Static Library"]
    
    subgraph "Source File Organization"
        Core["Core Components:
        ITensor, TensorInfo, etc."]
        
        NEON["CPU Optimizations:
        NEON, SVE, SVE2 kernels"]
        
        GPU["GPU Acceleration:
        OpenCL kernels (optional)"]
        
        Runtime["Runtime:
        Scheduler, Memory Management"]
    end
    
    Compile --> Core
    Compile --> NEON
    Compile --> GPU
    Compile --> Runtime
```

Sources: [Android.bp:188-1028]()

## Integration with Android Applications

After building or obtaining the pre-built library:

1. **Include directories**: Add the ARM Compute Library headers to your include path
   ```
   include_directories(${ACL_ROOT} ${ACL_ROOT}/include)
   ```

2. **Link with the library**: Link your application with the static library
   ```
   target_link_libraries(your_app arm_compute_library)
   ```

3. **ABI compatibility**: Ensure your application uses the same ABI (arm64-v8a) as the library

The library can be used through its C++ API or C API for better language interoperability.

Sources: [Android.bp:187](), [README.md:63-64]()

## Related Links

For information about other build systems, see:
- [SCons Build System](#2.1)
- [CMake Build System](#2.2)
- [Bazel Build System](#2.3)

Sources: [README.md:110-111]()

---

# Page: Core Library Components

# Core Library Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filelist.json](filelist.json)
- [src/BUILD.bazel](src/BUILD.bazel)

</details>



The Core Library Components form the fundamental building blocks of the Arm Compute Library (ACL). This page provides an overview of these essential components, their organization, and their roles within the library's architecture. The Core Library serves as the foundation upon which the higher-level functionality is built, providing the primitive operations, data structures, and utilities needed to implement optimized computational kernels across different hardware targets.

For information about specific backend implementations (CPU, GPU), see [CPU Backend](#3.1) and [GPU Backend](#3.2). For details on the tensor system, see [Tensor Interface](#3.3).

## Core Library in ACL Architecture

The Core Library sits at the foundation of the Arm Compute Library's layered architecture, providing the essential abstractions and implementations that higher layers build upon.

```mermaid
flowchart TB
    subgraph "Arm Compute Library Architecture"
        subgraph "High-Level APIs"
            GraphAPI["Graph API"]
            CAPI["C API"]
            NAPI["NEON Functions API"]
            CLAPI["OpenCL Functions API"]
        end
        
        subgraph "Runtime Layer"
            Runtime["Runtime System"]
            Memory["Memory Management"]
            Scheduler["Scheduler"]
        end
        
        subgraph "Core Library"
            direction LR
            CoreInterfaces["Core Interfaces"]
            CPUKernels["CPU Kernels (NEON/SVE/SVE2)"]
            GPUKernels["GPU Kernels (OpenCL)"]
            CoreUtils["Core Utilities"]
            HWDetection["Hardware Detection"]
        end
        
        GraphAPI --> Runtime
        CAPI --> Runtime
        NAPI --> Runtime
        CLAPI --> Runtime
        
        Runtime --> CoreInterfaces
        Memory --> CoreInterfaces
        Scheduler --> CPUKernels
        Scheduler --> GPUKernels
        
        CoreInterfaces --> CPUKernels
        CoreInterfaces --> GPUKernels
        CPUKernels -.-> CoreUtils
        GPUKernels -.-> CoreUtils
        CPUKernels -.-> HWDetection
        GPUKernels -.-> HWDetection
    end
```

The Core Library provides fundamental building blocks for:
- **Abstract interfaces** for components like tensors, kernels, and windows
- **Hardware-specific kernel implementations** (NEON, SVE, SVE2, OpenCL)
- **Utility functions** for data type conversion, layout handling, and math operations
- **Hardware feature detection** to optimize execution on different platforms

Sources:
- [src/core/ITensor.cpp]()
- [src/core/IKernel.cpp]()
- [src/common/cpuinfo/CpuInfo.cpp]()
- [src/core/GPUTarget.cpp]()

## Core Components Organization

The Core Library components are organized into several key subsystems working together to provide the foundation for efficient computation.

```mermaid
classDiagram
    class ITensor {
        +info() : TensorInfo
        +buffer() : void*
        +allocate()
        +parent() : ITensor*
    }
    
    class IKernel {
        +window() : Window
        +configure()
        +run()
    }
    
    class Window {
        +slide_window_slice_1D()
        +slide_window_slice_2D()
        +compute_number_of_iterations()
    }
    
    class TensorInfo {
        +init()
        +set_data_type()
        +set_data_layout()
        +set_tensor_shape()
        +tensor_shape() : TensorShape
    }
    
    class IAccessWindow {
        +update_window_and_padding()
        +compute_valid_region()
    }

    ITensor --> TensorInfo : uses
    IKernel --> Window : uses
    IKernel --> ITensor : operates on
    IKernel --> IAccessWindow : uses
    Window --> ITensor : defines regions
```

Key subsystems include:
1. **Tensor system**: Abstractions for multidimensional data arrays
2. **Kernel framework**: Interface for computational kernels and execution
3. **Window system**: Defines work partitioning for parallel execution
4. **Hardware abstraction**: Feature detection and optimized code paths
5. **Utility functions**: Helper routines for common operations

Sources:
- [src/core/ITensor.cpp]()
- [src/core/IKernel.cpp]()
- [src/core/IAccessWindow.cpp]()
- [src/core/TensorInfo.cpp]()
- [src/core/SubTensorInfo.cpp]()

## Tensor System

The tensor system provides abstractions for multidimensional data arrays and forms the foundation of the data management in ACL.

### Tensor Hierarchy

```mermaid
classDiagram
    class ITensor {
        <<interface>>
        +info() : TensorInfo
        +buffer() : void*
        +allocate()
        +parent() : ITensor*
    }
    
    class ICLTensor {
        <<interface>>
        +cl_buffer() : cl::Buffer
        +map()
        +unmap()
    }
    
    class Tensor {
        -_allocator : ITensorAllocator
        -_info : TensorInfo
        +allocator() : ITensorAllocator
    }
    
    class CLTensor {
        -_buffer : cl::Buffer
        -_mapping : void*
        +map()
        +unmap()
    }
    
    class SubTensor {
        -_parent : ITensor*
        -_coords : Coordinates
        -_valid_region : ValidRegion
    }
    
    class TensorInfo {
        -_tensor_shape : TensorShape
        -_data_type : DataType
        -_data_layout : DataLayout
        -_strides_in_bytes : Strides
        +init()
        +set_data_type()
    }
    
    ITensor <|-- Tensor
    ITensor <|-- SubTensor
    ITensor <|-- ICLTensor
    ICLTensor <|-- CLTensor
    Tensor --> TensorInfo
    SubTensor --> TensorInfo
    CLTensor --> TensorInfo
```

The tensor system includes:
- **ITensor**: Abstract interface for all tensor operations
- **TensorInfo**: Contains shape, data type, and layout information
- **Tensor**: CPU implementation of the ITensor interface
- **SubTensor**: Represents a view into another tensor
- **ICLTensor/CLTensor**: OpenCL-specific tensor implementations

Sources:
- [src/core/ITensor.cpp]()
- [src/core/ITensorPack.cpp]()
- [src/core/TensorInfo.cpp]()
- [src/core/SubTensorInfo.cpp]()
- [src/runtime/Tensor.cpp]()
- [src/runtime/SubTensor.cpp]()
- [src/runtime/CL/CLTensor.cpp]()

### Tensor Data Organization

Tensors in ACL can use different data layouts and types to optimize for specific hardware or operations:

| Layout | Description | Typical Usage |
|--------|-------------|--------------|
| NCHW   | Batch-Channels-Height-Width | Traditional layout, optimized for some operations |
| NHWC   | Batch-Height-Width-Channels | Optimized for many NEON/SVE operations |
| NDHWC  | Batch-Depth-Height-Width-Channels | 3D data (e.g., for 3D convolutions) |

| Data Type | Description | Supported On |
|-----------|-------------|--------------|
| F32       | 32-bit floating point | All platforms |
| F16       | 16-bit floating point | ARMv8.2-A+ with FP16 support |
| QASYMM8   | 8-bit asymmetric quantized | All platforms |
| QASYMM8_SIGNED | 8-bit signed asymmetric quantized | All platforms |
| QSYMM16   | 16-bit symmetric quantized | All platforms |

Sources:
- [src/core/utils/DataTypeUtils.cpp]()
- [src/core/utils/DataLayoutUtils.cpp]()
- [src/core/utils/FormatUtils.cpp]()

## Kernel Framework

The kernel framework provides the structure for implementing computational operations that can be executed on different hardware backends.

### Kernel Hierarchy

```mermaid
classDiagram
    class IKernel {
        <<interface>>
        +window() : Window
        +border_size() : BorderSize
        +configure()
        +run()
    }
    
    class ICLKernel {
        <<interface>>
        +cl() : cl::Kernel
        +add_3D_tensor_argument()
        +add_2D_tensor_argument()
        +run_op()
    }
    
    class CPPKernel {
        +run(Window) : void
    }
    
    class NEKernel {
        +execute() : void
    }
    
    class CLKernel {
        -_kernel : cl::Kernel
        -_lws : cl::NDRange
        -_gws : cl::NDRange
        +run() : void
    }
    
    IKernel <|-- CPPKernel
    IKernel <|-- NEKernel
    IKernel <|-- ICLKernel
    ICLKernel <|-- CLKernel
```

The kernel framework includes:
- **IKernel**: Base interface for all kernels
- **Window**: Defines regions of tensor to process
- **CPPKernel**: Generic C++ kernel implementation
- **NEKernel**: NEON-optimized kernel base class
- **ICLKernel/CLKernel**: OpenCL kernel implementations

Sources:
- [src/core/IKernel.cpp]()
- [src/core/CPP/kernels/CPPPermuteKernel.cpp]()
- [src/core/CL/ICLKernel.cpp]()
- [src/core/CL/ICLSimpleKernel.cpp]()

### Window System

The window system partitions work for efficient parallel execution:

```mermaid
flowchart LR
    subgraph "Window System"
        Window["Window
        - Dimensions
        - Iteration ranges"]
        
        subgraph "Sliding Process"
            dim1["Dimension 1
            start - end - step"]
            dim2["Dimension 2
            start - end - step"]
            dim3["Dimension 3
            start - end - step"]
        end
        
        Window --> dim1
        Window --> dim2
        Window --> dim3
        
        dim1 --> Execution["Execution
        - Compute valid region
        - Split for parallelism"]
        dim2 --> Execution
        dim3 --> Execution
    end
```

The window system:
- Defines multi-dimensional iteration spaces
- Supports sliding operations for tensor traversal
- Handles work division for parallel execution
- Computes valid regions for operations with padding

Sources:
- [src/core/Helpers.cpp]()
- [src/core/helpers/WindowHelpers.cpp]()
- [src/core/AccessWindowAutoPadding.cpp]()
- [src/core/AccessWindowStatic.cpp]()
- [src/core/AccessWindowTranspose.cpp]()

## Utilities and Support Functions

The Core Library provides various utility functions that support kernel implementation and operation.

### Math Utilities

A comprehensive set of mathematical functions optimized for performance:
- Vector math operations
- Matrix operations
- Rounding and conversion functions
- Quantization helpers
- Fast math approximations

Sources:
- [src/core/utils/Math.cpp]()
- [src/core/utils/helpers/fft.cpp]()
- [src/core/Rounding.cpp]()
- [src/core/utils/quantization/AsymmHelpers.cpp]()

### Type and Layout Utilities

Functions for handling data types and layouts:
- Data type conversion
- Layout transformation
- Format utilities
- Activation function helpers

Sources:
- [src/core/utils/DataTypeUtils.cpp]()
- [src/core/utils/DataLayoutUtils.cpp]()
- [src/core/utils/FormatUtils.cpp]()
- [src/core/utils/ActivationFunctionUtils.cpp]()
- [src/core/utils/helpers/tensor_transform.cpp]()

### Validation and Error Handling

Utilities for validating inputs and handling errors:
- Parameter validation
- Error status tracking
- Logging facilities

| Error Status | Description |
|--------------|-------------|
| OK           | Operation completed successfully |
| RUNTIME_ERROR | Runtime error occurred |
| OUT_OF_MEMORY | Memory allocation failed |
| UNSUPPORTED_FEATURE | Feature not supported on target platform |

Sources:
- [src/core/Error.cpp]()
- [src/core/Validate.cpp]()
- [src/core/utils/logging/Logger.cpp]()
- [src/core/utils/logging/LoggerRegistry.cpp]()

## Hardware Feature Detection

One of the core library's key roles is detecting and leveraging hardware-specific features for optimal performance.

### CPU Feature Detection

```mermaid
flowchart TB
    CpuInfo["CpuInfo
    - Cache information
    - Core count
    - Instruction set detection"]
    
    CpuInfo --> CpuModel["CpuModel
    - Model ID detection
    - Vendor ID
    - Architecture version"]
    
    CpuInfo --> CpuIsaInfo["CpuIsaInfo
    - NEON
    - FP16
    - Dot Product
    - SVE/SVE2
    - I8MM"]
    
    CpuIsaInfo --> SelectBestImplementation["Select Optimized Implementation"]
    
    SelectBestImplementation --> NEON["NEON Kernels"]
    SelectBestImplementation --> SVE["SVE Kernels"]
    SelectBestImplementation --> SVE2["SVE2 Kernels"]
    SelectBestImplementation --> Generic["Generic C++ Kernels"]
```

The CPU feature detection system:
- Identifies available instruction sets (NEON, SVE, SVE2)
- Detects CPU-specific features (FP16, dot product, matrix multiplication)
- Determines cache sizes and core counts
- Enables runtime selection of optimal kernel implementations

Sources:
- [src/common/cpuinfo/CpuInfo.cpp]()
- [src/common/cpuinfo/CpuModel.cpp]()
- [src/common/cpuinfo/CpuIsaInfo.cpp]()
- [src/core/utils/AssemblyUtils.cpp]()

### GPU Target Detection

For OpenCL-based execution, the library includes GPU target detection:
- Mali GPU identification
- Compute capability detection
- OpenCL feature probing
- Workgroup size optimization

Sources:
- [src/core/GPUTarget.cpp]()
- [src/core/CL/OpenCL.cpp]()
- [src/core/CL/CLKernelLibrary.cpp]()
- [src/core/CL/CLHelpers.cpp]()

## Cross-Platform Support

The Core Library provides abstractions to support cross-platform development:

```mermaid
flowchart TB
    CommonAbstractions["Common Abstractions
    - ITensor
    - IKernel
    - Window"]
    
    CommonAbstractions --> CPUImplementation["CPU Implementation
    - NEON/SVE/SVE2 kernels
    - Thread pool execution"]
    
    CommonAbstractions --> GPUImplementation["GPU Implementation
    - OpenCL kernels
    - GPU memory management"]
    
    CPUImplementation --> NEFunctions["NEON Functions API"]
    GPUImplementation --> CLFunctions["OpenCL Functions API"]
    
    NEFunctions --> Applications["Applications"]
    CLFunctions --> Applications
```

Cross-platform support includes:
- Common interfaces for CPU and GPU implementations
- Consistent tensor and memory models
- Unified error handling and logging
- Platform-specific optimizations

Sources:
- [src/core/Validate.cpp]()
- [src/core/Error.cpp]()
- [src/core/utils/logging/Logger.cpp]()
- [src/core/NEON/kernels/NEFillBorderKernel.cpp]()
- [src/core/CL/kernels/CLFillBorderKernel.cpp]()

## Summary

The Core Library Components form the fundamental building blocks of the Arm Compute Library, providing:

1. **Data structures**: Tensors, windows, and other containers for efficient data handling
2. **Computational abstractions**: Kernel interfaces and implementations for different hardware targets
3. **Feature detection**: Runtime identification of hardware capabilities
4. **Utility functions**: Common operations needed across the library
5. **Cross-platform support**: Unified interfaces for CPU and GPU execution

These components enable higher-level functionality like the Runtime and Graph API while ensuring that computations can be efficiently executed on diverse Arm hardware.

Sources:
- [src/core/Version.cpp]()
- [src/common/IOperator.cpp]()
- [src/core/Utils.cpp]()

---

# Page: CPU Backend

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/user_guide/how_to_build_and_run_examples.dox](docs/user_guide/how_to_build_and_run_examples.dox)
- [src/BUILD.bazel](src/BUILD.bazel)
- [src/cpu/operators/CpuGemmDirectConv2d.cpp](src/cpu/operators/CpuGemmDirectConv2d.cpp)
- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp](src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp)

</details>



## Purpose and Scope

This document details the CPU Backend of the Arm Compute Library, which provides optimized computational kernels for CPU architectures. The CPU Backend includes implementations for different Arm instruction sets (NEON, SVE, SVE2) and supports various data types. It forms a critical part of the Compute Library's core functionality, enabling efficient execution of computational operations on Arm CPUs.

For information about the GPU Backend and OpenCL implementations, see [GPU Backend](#3.2).

## Overview of the CPU Backend

The CPU Backend is one of the primary execution backends in the Arm Compute Library. It provides optimized implementations of various computational kernels specifically designed for Arm CPU architectures. These kernels leverage Arm-specific instruction sets such as NEON, SVE, and SVE2 to achieve optimal performance.

```mermaid
graph TD
    subgraph "CPU Backend"
        CPU["CPU Backend"]
        CPU --> NEON["NEON Implementation"]
        CPU --> SVE["SVE Implementation"]
        CPU --> SVE2["SVE2 Implementation"]
        CPU --> Generic["Generic CPU Implementation"]
    end

    subgraph "Key Functions"
        NEON --> NEON_CONV["Convolution"]
        NEON --> NEON_GEMM["GEMM"]
        NEON --> NEON_POOL["Pooling"]
        NEON --> NEON_ACT["Activation"]
        
        SVE --> SVE_CONV["Convolution"]
        SVE --> SVE_GEMM["GEMM"]
        SVE --> SVE_POOL["Pooling"]
        SVE --> SVE_ACT["Activation"]
        
        SVE2 --> SVE2_CONV["Convolution"]
        SVE2 --> SVE2_GEMM["GEMM"]
        SVE2 --> SVE2_POOL["Pooling"]
        SVE2 --> SVE2_ACT["Activation"]
        
        Generic --> GEN_CONV["Convolution"]
        Generic --> GEN_GEMM["GEMM"]
        Generic --> GEN_POOL["Pooling"]
        Generic --> GEN_ACT["Activation"]
    end
```

Sources:
- [src/BUILD.bazel:107-133]()
- [src/BUILD.bazel:135-374]()

## Architecture and Components

The CPU Backend architecture is designed to provide efficient computational kernels across different Arm CPU architectures. It includes specialized implementations for different instruction sets and data types.

```mermaid
flowchart TD
    subgraph "CPU Backend Architecture"
        CPUBackend["CPU Backend"]
        
        CPUBackend --> InstructionSets["Instruction Set Implementations"]
        CPUBackend --> DataTypes["Data Type Support"]
        CPUBackend --> Operators["CPU Operators"]
        CPUBackend --> Kernels["Low-level Kernels"]
        
        InstructionSets --> NEON["NEON"]
        InstructionSets --> SVE["SVE"]
        InstructionSets --> SVE2["SVE2"]
        InstructionSets --> Generic["Generic"]
        
        DataTypes --> FP32["FP32"]
        DataTypes --> FP16["FP16"]
        DataTypes --> BF16["BF16"]
        DataTypes --> Int8["Int8/QAsymm8"]
        
        Operators --> GemmOps["GEMM Operations"]
        Operators --> ConvOps["Convolution Operations"]
        Operators --> PoolOps["Pooling Operations"]
        Operators --> OtherOps["Other Operations"]
        
        GemmOps --> CpuGemmAssemblyDispatch["CpuGemmAssemblyDispatch"]
        ConvOps --> CpuGemmDirectConv2d["CpuGemmDirectConv2d"]
    end
```

Sources:
- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:24-45]()
- [src/cpu/operators/CpuGemmDirectConv2d.cpp:24-41]()

### Kernel Implementations

The CPU Backend provides kernel implementations for different instruction sets:

1. **NEON Implementations**: Optimized for Arm NEON SIMD instruction set, available on all Arm Cortex-A series processors.
2. **SVE Implementations**: Optimized for Arm Scalable Vector Extension (SVE), available on some Arm Neoverse and Cortex-A series processors.
3. **SVE2 Implementations**: Optimized for Arm Scalable Vector Extension 2 (SVE2), available on newer Arm processors.
4. **Generic CPU Implementations**: Fallback implementations without architecture-specific optimizations.

Sources:
- [src/BUILD.bazel:107-133]()
- [src/BUILD.bazel:135-374]()

## Instruction Set Support

### NEON Support

NEON is a SIMD (Single Instruction, Multiple Data) architecture extension for Arm processors. The Compute Library provides extensive NEON optimizations for various operations. NEON instructions operate on 128-bit registers and can significantly accelerate computational workloads by performing multiple operations in parallel.

### SVE Support

Scalable Vector Extension (SVE) is an extension to the Armv8-A architecture that introduces variable-length vector processing. Unlike NEON, SVE doesn't fix the vector length at the architecture level, allowing implementations with different vector lengths to run the same binary code. This makes SVE well-suited for high-performance computing workloads.

### SVE2 Support

SVE2 extends SVE with additional instructions to better support a broader range of workloads, particularly those found in DSP (Digital Signal Processing) and ML (Machine Learning) applications. The CPU Backend includes optimized SVE2 implementations for many operations.

Sources:
- [docs/user_guide/how_to_build_and_run_examples.dox:159-179]()

## Data Type Support

The CPU Backend supports various data types to accommodate different precision requirements and memory constraints:

| Data Type | Description | Supported Instruction Sets |
|-----------|-------------|----------------------------|
| FP32      | 32-bit floating-point | NEON, SVE, SVE2 |
| FP16      | 16-bit floating-point | NEON, SVE, SVE2 |
| BF16      | Brain Floating Point (16-bit) | SVE, SVE2 |
| Int8      | 8-bit integer | NEON, SVE, SVE2 |
| QAsymm8   | 8-bit asymmetric quantized | NEON, SVE, SVE2 |
| QAsymm8_Signed | 8-bit signed asymmetric quantized | NEON, SVE, SVE2 |
| QSymm16   | 16-bit symmetric quantized | NEON, SVE2 |

Sources:
- [src/cpu/operators/CpuGemmDirectConv2d.cpp:163-205]()

## Key Operations

### GEMM (General Matrix Multiplication)

GEMM operations are fundamental to many algorithms in the Compute Library, especially for neural network implementations. The `CpuGemmAssemblyDispatch` class provides an optimized assembly-level implementation of GEMM for different Arm architectures.

```mermaid
flowchart TD
    subgraph "GEMM Operation Flow"
        GEMMOp["GEMM Operation Request"]
        GEMMOp --> Dispatch["CpuGemmAssemblyDispatch"]
        
        Dispatch --> AsmKernel["Assembly Kernel Selection"]
        AsmKernel --> Prep["Matrix Preparation"]
        Prep --> Exec["Execution"]
        
        Prep --> PreTranspose["Pre-transpose (if needed)"]
        Prep --> Workspace["Workspace Allocation"]
        
        Exec --> Sched["Scheduler"]
        Sched --> Threads["Thread Distribution"]
        Threads --> Compute["Compute"]
    end
```

Sources:
- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:44-90]()
- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:94-137]()

### Convolution Operations

Convolution operations, essential for convolutional neural networks (CNNs), are implemented efficiently in the CPU Backend. The `CpuGemmDirectConv2d` class provides an optimized implementation of direct convolution using GEMM operations.

```mermaid
flowchart TD
    subgraph "Convolution Operation Flow"
        ConvOp["Convolution Operation Request"]
        ConvOp --> CpuGemmDirectConv2d["CpuGemmDirectConv2d"]
        
        CpuGemmDirectConv2d --> WeightsPrep["Weights Preparation"]
        CpuGemmDirectConv2d --> GEMMDisp["GEMM Assembly Dispatch"]
        CpuGemmDirectConv2d --> Activation["Activation (if needed)"]
        
        WeightsPrep --> WeightPerm["Weight Permutation"]
        GEMMDisp --> Execute["Execute GEMM"]
    end
```

Sources:
- [src/cpu/operators/CpuGemmDirectConv2d.cpp:98-107]()
- [src/cpu/operators/CpuGemmDirectConv2d.cpp:112-162]()

## Assembly Dispatch Mechanism

The Assembly Dispatch mechanism is a core component of the CPU Backend that enables efficient execution of operations using architecture-specific optimizations. The `CpuGemmAssemblyDispatch` class manages the dispatch of operations to the appropriate assembly implementation based on the architecture and data types.

### Fallback Mechanism

The Assembly Dispatch includes a fallback mechanism that ensures operations can be executed even when optimized assembly implementations are not available for specific configurations. The `Fallback` template class provides this functionality.

```mermaid
flowchart TD
    subgraph "Assembly Dispatch Workflow"
        Request["Operation Request"]
        Request --> DispatchClass["CpuGemmAssemblyDispatch"]
        
        DispatchClass --> IsOptimized{"Is optimized\nimplementation\navailable?"}
        
        IsOptimized -->|"Yes"| OptImpl["Use Optimized Implementation"]
        IsOptimized -->|"No"| FallbackImpl["Use Fallback Implementation"]
        
        OptImpl --> ExecOptimized["Execute Optimized Kernel"]
        FallbackImpl --> ExecFallback["Execute Fallback Kernel"]
        
        ExecOptimized --> Result["Operation Result"]
        ExecFallback --> Result
    end
```

Sources:
- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:139-286]()
- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:437-547]()

## Integration with Other Components

The CPU Backend integrates with other components of the Arm Compute Library, particularly the scheduler and memory management systems, to enable efficient execution of computational workloads.

### Scheduler Integration

The CPU Backend works with the scheduler system to distribute work across available CPU cores. It supports different threading backends, including:

1. Single Thread
2. C++11 Threads
3. OpenMP
4. Custom Scheduler

```mermaid
flowchart LR
    subgraph "CPU Backend Integration"
        CPUBackend["CPU Backend"]
        CPUBackend <--> Scheduler["Scheduler System"]
        CPUBackend <--> MemMgmt["Memory Management"]
        CPUBackend <--> Tensor["Tensor System"]
        
        Scheduler --> ST["Single Thread"]
        Scheduler --> CPP["C++11 Threads"]
        Scheduler --> OMP["OpenMP"]
        Scheduler --> Custom["Custom Scheduler"]
        
        MemMgmt --> Allocator["Allocator"]
        MemMgmt --> LifetimeMgr["Lifetime Manager"]
        
        Tensor --> ITensor["ITensor Interface"]
        Tensor --> TensorInfo["TensorInfo"]
    end
```

Sources:
- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:729-741]()
- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:88-89]()

### Memory Management

The CPU Backend uses the memory management system of the Compute Library to efficiently allocate and manage memory for operations. This includes workspace memory for temporary calculations and memory for transformed weights.

Sources:
- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:233-250]()
- [src/cpu/operators/CpuGemmDirectConv2d.cpp:142-161]()

## Building with CPU Backend Support

The Arm Compute Library build system allows configuring the CPU Backend with different options to support various Arm architectures and instruction sets.

### Building for Different Architectures

To build the library with CPU Backend support for different architectures:

```bash
# For NEON only
scons Werror=1 -j8 debug=0 neon=1 opencl=0 os=linux arch=armv8a

# For SVE support
scons arch=armv8.2-a-sve os=linux build_dir=arm64 -j55 standalone=0 opencl=0 neon=1 cppthreads=1

# For SVE2 support
scons arch=armv8.6-a-sve2-sme2 os=linux build_dir=arm64 -j55 standalone=0 opencl=0 neon=1 cppthreads=1
```

Sources:
- [docs/user_guide/how_to_build_and_run_examples.dox:159-179]()

### Fixed Format Kernels

The CPU Backend includes support for fixed format kernels, which use a common blocked memory format for GEMM operations. These kernels are beneficial when integrating with frameworks that implement operator caching.

To build with fixed format kernels support:

```bash
scons Werror=1 debug=0 neon=1 opencl=0 embed_kernels=0 os=linux multi_isa=1 build=native cppthreads=1 openmp=0 fixed_format_kernels=1
```

Sources:
- [docs/user_guide/how_to_build_and_run_examples.dox:542-555]()

## Conclusion

The CPU Backend is a fundamental component of the Arm Compute Library, providing optimized implementations of computational kernels for Arm CPU architectures. It supports various instruction sets (NEON, SVE, SVE2) and data types, enabling efficient execution of neural network and compute-intensive operations across a wide range of Arm devices.

---

# Page: GPU Backend

# GPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [filelist.json](filelist.json)

</details>



## Overview

The GPU Backend in the Arm Compute Library provides OpenCL-based implementations optimized for Arm® Mali™ GPUs. This system enables efficient execution of machine learning operations on GPU hardware, leveraging specific optimizations for different Mali GPU architectures including Midgard, Bifrost, and Valhall families.

This page describes the architecture and implementation of the OpenCL-based GPU backend. For information about the CPU Backend, see [CPU Backend](#3.1).

## Architecture

The GPU backend consists of several layered components that work together to enable efficient execution of operations on Mali GPUs:

```mermaid
flowchart TD
    subgraph "Application Layer"
        App["Application Code"]
    end

    subgraph "Function Layer"
        CLSimpleFunction["ICLSimpleFunction"]
        CLFunctions["CL Functions\n(CLConvolutionLayer, CLGEMMLayer, etc.)"]
    end

    subgraph "Operator Layer"
        ClOperators["CL Operators\n(ClConv2d, ClGemm, etc.)"]
    end

    subgraph "Kernel Layer"
        CLKernels["CL Kernels\n(ClGemmKernel, ClConvKernel, etc.)"]
        ICLKernel["ICLKernel Interface"]
    end

    subgraph "OpenCL Infrastructure"
        CLCompileContext["CLCompileContext"]
        CLKernelLibrary["CLKernelLibrary"]
        CLScheduler["CLScheduler"]
        CLTuner["CLTuner"]
    end

    subgraph "Memory Management"
        CLBufferAllocator["CLBufferAllocator"]
        CLTensorAllocator["CLTensorAllocator"]
        CLMemory["CLMemory"]
    end

    subgraph "Tensor System"
        CLTensor["CLTensor"]
        ICLTensor["ICLTensor"]
    end

    App --> CLFunctions
    CLFunctions --> CLSimpleFunction
    CLSimpleFunction --> ClOperators
    ClOperators --> CLKernels
    CLKernels --> ICLKernel
    ICLKernel --> CLCompileContext
    CLKernels --> CLKernelLibrary
    CLKernels --> CLScheduler
    CLScheduler --> CLTuner
    ICLTensor --> CLTensor
    CLTensor --> CLTensorAllocator
    CLTensorAllocator --> CLBufferAllocator
    CLBufferAllocator --> CLMemory
```

Sources: 
- [src/core/CL/CLCompileContext.cpp]()
- [src/core/CL/CLKernelLibrary.cpp]()
- [src/runtime/CL/CLScheduler.cpp]()
- [src/runtime/CL/CLBufferAllocator.cpp]()
- [src/runtime/CL/CLTensor.cpp]()
- [src/core/CL/ICLKernel.cpp]()
- [src/runtime/CL/ICLSimpleFunction.cpp]()

## Core Components

### OpenCL Context and Kernel Management

The GPU backend relies on several core components to manage OpenCL resources and execution:

```mermaid
classDiagram
    class CLKernelLibrary {
        -std::map<std::string, Program> _programs
        -cl::Context _context
        -std::string _kernel_path
        +CLProgram get_program(const std::string& name)
        +cl::Kernel create_kernel(const std::string& kernel_name)
        +void add_built_program(Program program)
    }

    class CLCompileContext {
        -CLKernelLibrary _kernel_library
        +cl::Kernel create_kernel(const std::string& kernel_name)
        +void set_device(cl::Device device)
        +void set_cache_path(const std::string& path)
    }

    class CLScheduler {
        -CLKernelLibrary _kernel_library
        -cl::CommandQueue _queue
        -CLTuner* _tuner
        +void enqueue_kernel(ICLKernel kernel)
        +void sync()
        +cl::CommandQueue& queue()
    }

    class ICLKernel {
        #cl::Kernel _kernel
        #std::string _kernel_name
        +void run(const Window& window)
        +virtual std::pair<cl::NDRange, cl::NDRange> get_lws_gws()
    }

    CLCompileContext --> CLKernelLibrary : uses
    CLScheduler --> CLKernelLibrary : uses
    ICLKernel --> CLCompileContext : uses for compilation
    ICLKernel --> CLScheduler : uses for execution
```

Sources:
- [src/core/CL/CLCompileContext.cpp]()
- [src/core/CL/CLKernelLibrary.cpp]()
- [src/core/CL/ICLKernel.cpp]()
- [src/runtime/CL/CLScheduler.cpp]()

Key components include:

1. **CLKernelLibrary**: Central repository for managing OpenCL programs and kernels
   - Caches compiled programs to avoid recompilation
   - Provides kernel creation services

2. **CLCompileContext**: High-level interface for creating and managing kernels
   - Handles kernel compilation with appropriate options
   - Manages device-specific optimizations

3. **CLScheduler**: Coordinates the execution of OpenCL kernels
   - Manages command queues
   - Provides synchronization mechanisms
   - Integrates with the CLTuner for performance optimization

4. **ICLKernel**: Base interface for all OpenCL kernels
   - Defines common kernel functionality
   - Provides mechanisms for setting arguments and running kernels

### Kernel Hierarchy

The GPU backend implements various specialized kernel classes to handle different patterns of computation:

```mermaid
classDiagram
    class ICLKernel {
        +run(const Window& window)
        +set_arguments()
        +get_lws_gws()
    }

    class ICLSimpleKernel {
        +ICLSimpleKernel(ICLTensor* src, ICLTensor* dst)
        -ICLTensor* _src
        -ICLTensor* _dst
    }

    class ICLSimple2DKernel {
        +ICLSimple2DKernel(ICLTensor* src, ICLTensor* dst)
        #configure_2D()
    }

    class ICLSimple3DKernel {
        +ICLSimple3DKernel(ICLTensor* src, ICLTensor* dst)
        #configure_3D()
    }

    class IOperator {
        +forward()
        +backward()
        +prepare()
    }
    
    class ClOperator {
        +run()
        +prepare()
        +get_workspace()
    }
    
    ICLKernel <|-- ICLSimpleKernel
    ICLKernel <|-- ICLSimple2DKernel
    ICLKernel <|-- ICLSimple3DKernel
    IOperator <|-- ClOperator
    ClOperator --> ICLKernel : uses
```

Sources:
- [src/core/CL/ICLKernel.cpp]()
- [src/core/CL/ICLSimpleKernel.cpp]()
- [src/core/CL/ICLSimple2DKernel.cpp]()
- [src/core/CL/ICLSimple3DKernel.cpp]()
- [src/runtime/CL/CLOperator.cpp]()
- [src/common/IOperator.cpp]()

These specialized kernel classes provide:

1. **ICLSimpleKernel**: Base class for simple kernels operating on input/output tensors
2. **ICLSimple2DKernel**: Specialized for 2D operations with optimized window configurations
3. **ICLSimple3DKernel**: Specialized for 3D operations with 3D window configurations
4. **ClOperator**: Higher-level abstraction that uses kernels to implement complex operations

## Memory Management

The GPU backend implements a specialized memory management system for OpenCL tensors:

```mermaid
flowchart TD
    subgraph "Tensor Interface"
        ITensor["ITensor"]
        ITensorAllocator["ITensorAllocator"]
    end

    subgraph "OpenCL Tensor"
        ICLTensor["ICLTensor"]
        CLTensor["CLTensor"]
        CLSubTensor["CLSubTensor"]
    end

    subgraph "Memory Allocation"
        CLTensorAllocator["CLTensorAllocator"]
        CLBufferAllocator["CLBufferAllocator"]
        CLMemory["CLMemory"]
        CLMemoryRegion["CLMemoryRegion"]
    end

    ITensor <|-- ICLTensor
    ICLTensor <|-- CLTensor
    ICLTensor <|-- CLSubTensor
    
    CLTensor --> CLTensorAllocator : uses
    CLTensorAllocator --> CLBufferAllocator : uses
    CLBufferAllocator --> CLMemory : allocates
    CLMemory --> CLMemoryRegion : contains
    
    ITensorAllocator <|-- CLTensorAllocator
```

Sources:
- [src/runtime/CL/CLBufferAllocator.cpp]()
- [src/runtime/CL/CLMemory.cpp]()
- [src/runtime/CL/CLMemoryRegion.cpp]()
- [src/runtime/CL/CLTensor.cpp]()
- [src/runtime/CL/CLSubTensor.cpp]()
- [src/runtime/CL/CLTensorAllocator.cpp]()

Key components include:

1. **CLTensor**: OpenCL implementation of a tensor
   - Manages metadata and memory for OpenCL buffers
   - Provides mapping between host and device memory

2. **CLSubTensor**: Represents a view into a parent CLTensor
   - Shares memory with parent tensor
   - Used for operations on tensor slices without memory copying

3. **CLTensorAllocator**: Manages memory allocation for CLTensor objects
   - Handles initialization of cl::Buffer objects
   - Manages memory mapping between host and device

4. **CLBufferAllocator**: Low-level allocator for OpenCL buffer objects
   - Creates and manages cl::Buffer instances
   - Handles device memory allocation and deallocation

5. **CLMemory** and **CLMemoryRegion**: Represent allocated OpenCL memory
   - Track memory usage and ownership
   - Provide memory mapping capabilities

## Execution Model

The GPU backend uses a scheduler-based execution model:

```mermaid
sequenceDiagram
    participant App as Application
    participant Func as CLFunction
    participant Op as ClOperator
    participant Kernel as ICLKernel
    participant Scheduler as CLScheduler
    participant Queue as CommandQueue
    participant Tuner as CLTuner

    App->>Func: run()
    Func->>Op: run()
    Op->>Kernel: configure()
    Kernel->>Kernel: set_arguments()
    Op->>Scheduler: enqueue_kernel(kernel)
    
    alt CLTuner Enabled
        Scheduler->>Tuner: tune_kernel_static(kernel)
    end
    
    Scheduler->>Kernel: get_lws_gws()
    Scheduler->>Queue: enqueueNDRangeKernel()
    
    opt Requires Sync
        App->>Scheduler: sync()
        Scheduler->>Queue: finish()
    end
```

Sources:
- [src/runtime/CL/CLScheduler.cpp]()
- [src/runtime/CL/CLTuner.cpp]()
- [src/runtime/CL/ICLSimpleFunction.cpp]()

Key aspects of the execution model:

1. **Command Queueing**: Operations are queued for asynchronous execution
   - Kernels are enqueued to the OpenCL command queue
   - Multiple operations can be queued before synchronization

2. **Work Size Determination**: Each kernel determines its optimal work sizes
   - Global work size (GWS): Total number of work items
   - Local work size (LWS): Group size for work items

3. **Performance Tuning**: CLTuner optimizes kernel performance
   - Tunes local work sizes for best performance
   - Can be configured to use heuristics or empirical tuning

4. **Synchronization**: Explicit synchronization when results are needed
   - Operations are asynchronous by default
   - `sync()` method forces completion of all queued operations

## Performance Optimization

The GPU backend employs several mechanisms to optimize performance:

### Tuning System

```mermaid
flowchart TD
    subgraph "Tuning Infrastructure"
        CLTuner["CLTuner"]
        CLTuningParams["CLTuningParametersList"]
        MLGO["MLGOHeuristics"]
        ConfigHeuristics["Default LWS Heuristics"]
    end

    subgraph "Kernel Configuration"
        KernelConfigs["Kernel Default Configs\n(Bifrost, Valhall, Midgard)"]
    end

    subgraph "Operation-Specific Tuning"
        GEMMTuning["GEMM Auto Heuristics"]
        ConvTuning["Conv Heuristics"]
    end

    CLTuner --> CLTuningParams : uses
    CLTuner --> MLGO : uses
    CLTuner --> ConfigHeuristics : uses
    CLTuner --> KernelConfigs : uses
    GEMMTuning --> CLTuner : provides heuristics
    ConvTuning --> CLTuner : provides heuristics
```

Sources:
- [src/runtime/CL/CLTuner.cpp]()
- [src/runtime/CL/tuners/CLTuningParametersList.cpp]()
- [src/runtime/CL/mlgo/MLGOHeuristics.cpp]()
- [src/runtime/CL/mlgo/MLGOParser.cpp]()
- [src/core/CL/DefaultLWSHeuristics.cpp]()
- [src/runtime/CL/gemm_auto_heuristics/CLGEMMAutoHeuristics.cpp]()

Key optimization mechanisms include:

1. **CLTuner**: Central performance tuning component
   - Can operate in `EXHAUSTIVE` mode (tries many configurations)
   - Can operate in `NORMAL` mode (uses heuristics)
   - Caches tuned parameters for future use

2. **MLGO Heuristics**: Machine Learning Guided Optimization
   - Uses decision trees to select optimal parameters
   - Parses pre-trained models for parameter selection

3. **Architecture-Specific Configurations**:
   - Specialized configurations for different Mali GPU architectures
   - Optimized parameters for Bifrost, Valhall, and Midgard GPUs

4. **Operation-Specific Heuristics**:
   - Special tuning for compute-intensive operations like GEMM
   - Convolution-specific optimizations for different algorithms

### Kernel Optimizations

The GPU backend implements several kernel optimization strategies:

1. **Multiple Algorithm Variants**:
   - For key operations like convolution, multiple algorithms are available:
     - Direct convolution
     - GEMM-based convolution
     - Winograd convolution
     - FFT-based convolution
   - The most efficient algorithm is selected based on input parameters

2. **Memory Layout Optimizations**:
   - NHWC layout is preferred for GPU computations
   - Specialized kernels for different data layouts

3. **Data Type Optimizations**:
   - Support for FP32, FP16, INT8, UINT8 with optimized kernels
   - Specialized kernels for quantized operations

4. **Architecture-Specific Kernels**:
   - Specialized implementations for different Mali architectures
   - Optimized for specific features of Bifrost, Valhall, and Midgard

Sources:
- [src/gpu/cl/operators/ClConv2d.cpp]()
- [src/gpu/cl/operators/ClDirectConv2d.cpp]()
- [src/gpu/cl/operators/ClGemmConv2d.cpp]()
- [src/gpu/cl/operators/ClWinogradConv2d.cpp]()
- [src/runtime/CL/functions/CLFFTConvolutionLayer.cpp]()

## Major Operators

The GPU backend implements a wide range of operators optimized for Mali GPUs. Key operators include:

### GEMM (General Matrix Multiplication)

GEMM is a fundamental building block for many neural network operations:

```mermaid
flowchart TD
    subgraph "GEMM Variants"
        Native["Native GEMM"]
        Reshaped["Reshaped GEMM"]
        ReshapedRHS["Reshaped RHS GEMM"]
    end

    subgraph "GEMM Kernels"
        MatrixMul["Matrix Multiply Kernels"]
        Reshape["Matrix Reshape Kernels"]
        Reduction["Reduction Kernels"]
        Offset["Offset Contribution Kernels"]
        Quantize["Quantization Kernels"]
    end

    subgraph "GPU Architectures"
        Bifrost["Bifrost Configs"]
        Valhall["Valhall Configs"]
        Midgard["Midgard Configs"]
    end

    ClGemm --> Native
    ClGemm --> Reshaped
    ClGemm --> ReshapedRHS
    
    Native --> MatrixMul
    Reshaped --> Reshape
    Reshaped --> MatrixMul
    ReshapedRHS --> Reshape
    ReshapedRHS --> MatrixMul
    
    MatrixMul --> Bifrost
    MatrixMul --> Valhall
    MatrixMul --> Midgard
    
    ClGemmLowp --> Reduction
    ClGemmLowp --> Offset
    ClGemmLowp --> Quantize
```

Sources:
- [src/gpu/cl/kernels/gemm/native/ClGemmDefaultConfigNativeBifrost.cpp]()
- [src/gpu/cl/kernels/gemm/native/ClGemmDefaultConfigNativeMidgard.cpp]()
- [src/gpu/cl/kernels/gemm/native/ClGemmDefaultConfigNativeValhall.cpp]()
- [src/gpu/cl/kernels/gemm/reshaped/ClGemmDefaultConfigReshapedBifrost.cpp]()
- [src/gpu/cl/kernels/gemm/reshaped/ClGemmDefaultConfigReshapedValhall.cpp]()
- [src/gpu/cl/kernels/ClGemmMatrixMultiplyNativeKernel.cpp]()
- [src/gpu/cl/kernels/ClGemmMatrixMultiplyReshapedKernel.cpp]()
- [src/gpu/cl/operators/ClGemm.cpp]()

### Convolution

The GPU backend supports several convolution algorithms:

```mermaid
flowchart TD
    subgraph "Convolution Variants"
        DirectConv["Direct Convolution"]
        GemmConv["GEMM-based Convolution"]
        WinogradConv["Winograd Convolution"]
        FFTConv["FFT-based Convolution"]
        IndirectConv["Indirect Convolution"]
    end

    subgraph "Support Kernels"
        Im2Col["Im2Col Kernel"]
        Col2Im["Col2Im Kernel"]
        WeightsReshape["Weights Reshape Kernel"]
        WinogradTransform["Winograd Transform Kernels"]
    end

    ClConv2d --> DirectConv
    ClConv2d --> GemmConv
    ClConv2d --> WinogradConv
    ClConv2d --> FFTConv
    ClConv2d --> IndirectConv
    
    GemmConv --> Im2Col
    GemmConv --> ClGemm
    GemmConv --> Col2Im
    
    WinogradConv --> WinogradTransform
    
    IndirectConv --> WeightsReshape
```

Sources:
- [src/gpu/cl/operators/ClConv2d.cpp]()
- [src/gpu/cl/operators/ClDirectConv2d.cpp]()
- [src/gpu/cl/operators/ClGemmConv2d.cpp]()
- [src/gpu/cl/operators/ClIndirectConv2d.cpp]()
- [src/gpu/cl/operators/ClWinogradConv2d.cpp]()
- [src/gpu/cl/kernels/ClDirectConv2dKernel.cpp]()
- [src/gpu/cl/kernels/ClIm2ColKernel.cpp]()
- [src/gpu/cl/kernels/ClWinogradFilterTransformKernel.cpp]()
- [src/gpu/cl/kernels/ClWinogradInputTransformKernel.cpp]()
- [src/gpu/cl/kernels/ClWinogradOutputTransformKernel.cpp]()

### Other Key Operators

The GPU backend implements many other operators including:

| Category | Operators |
|----------|-----------|
| Activation | ReLU, Sigmoid, TanH, etc. |
| Pooling | Max Pooling, Average Pooling |
| Normalization | Batch Normalization, Layer Normalization, Instance Normalization |
| Elementwise | Add, Subtract, Multiply, etc. |
| Tensor Manipulation | Reshape, Transpose, Concatenate, Split |
| Neural Network | Softmax, FullyConnected, LSTM |
| Image Processing | Scale, Resize, Crop |

Sources:
- [src/gpu/cl/kernels/ClActivationKernel.cpp]()
- [src/gpu/cl/kernels/ClPool2dKernel.cpp]()
- [src/gpu/cl/kernels/ClElementwiseKernel.cpp]()
- [src/core/CL/kernels/CLBatchNormalizationLayerKernel.cpp]()
- [src/gpu/cl/kernels/ClSoftmaxKernel.cpp]()
- [src/gpu/cl/kernels/ClTransposeKernel.cpp]()

## Conclusion

The GPU Backend of the Arm Compute Library provides a comprehensive set of OpenCL-based implementations optimized for Mali GPUs. It features:

1. A layered architecture with clear separation of concerns
2. Extensive optimization mechanisms for different Mali architectures
3. Multiple algorithm variants for key operations
4. Support for various data types and memory layouts
5. Performance tuning through heuristics and empirical methods

This backend enables efficient execution of machine learning workloads on Mali GPUs, with particular attention to performance and memory efficiency.

---

# Page: Tensor Interface

# Tensor Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filelist.json](filelist.json)
- [src/core/NEON/NEAsymm.h](src/core/NEON/NEAsymm.h)
- [src/runtime/OMP/OMPScheduler.cpp](src/runtime/OMP/OMPScheduler.cpp)

</details>



The Tensor Interface in the ARM Compute Library (ACL) provides the foundation for data representation and manipulation throughout the library. This document describes the tensor hierarchy, memory management, data layouts, and operations available when working with tensors. For information about specific tensor operations like convolution or pooling, see [Operators](#4).

## Overview

Tensors are the primary data structures used to represent inputs, outputs, weights, and intermediate results in the ARM Compute Library. The library provides a flexible tensor interface that supports various data types, memory layouts, and hardware backends (CPU and GPU).

```mermaid
flowchart TD
    subgraph "Tensor System"
        ITensor["ITensor<br>Interface"]
        ITensor --> Tensor["Tensor"]
        ITensor --> SubTensor["SubTensor"]
        ITensor --> CLTensor["CLTensor"]
        ITensor --> CLSubTensor["CLSubTensor"]
        
        Tensor --> TensorInfo["TensorInfo"]
        Tensor --> TensorAllocator["TensorAllocator"]
        
        CLTensor --> CLTensorAllocator["CLTensorAllocator"]
        
        TensorAllocator --> Allocator["Allocator"]
        CLTensorAllocator --> CLBufferAllocator["CLBufferAllocator"]
    end
    
    subgraph "Usage"
        Function["Function"] --> ITensor
        Operator["Operator"] --> ITensor
        Kernel["Kernel"] --> ITensor
    end
```

Sources: `src/runtime/Tensor.cpp`, `src/core/ITensor.cpp`, `src/core/TensorInfo.cpp`, `filelist.json`

## Tensor Hierarchy

The tensor system is built around a core interface, with specialized implementations for different backends and use cases.

### ITensor Interface

`ITensor` is the base interface that all tensor implementations must implement. It defines common methods for accessing and manipulating tensor data, regardless of the underlying storage or hardware target.

Key responsibilities of the `ITensor` interface include:
- Providing access to tensor metadata (shape, data type, etc.)
- Defining methods for data access and manipulation
- Supporting both CPU and GPU tensor implementations

```mermaid
classDiagram
    class ITensor {
        +info() TensorInfo*
        +buffer() void*
        +map() void
        +unmap() void
        +print() void
        +target() Target
    }
    
    ITensor <|-- Tensor
    ITensor <|-- SubTensor
    ITensor <|-- CLTensor
    ITensor <|-- CLSubTensor
    
    class Tensor {
        -_allocator TensorAllocator
        -_info TensorInfo
        +allocate() void
    }
    
    class SubTensor {
        -_parent ITensor*
        -_info TensorInfo
        -_coords Coordinates
    }
    
    class CLTensor {
        -_allocator CLTensorAllocator
        -_info TensorInfo
        +cl_buffer() cl_mem
    }
    
    class CLSubTensor {
        -_parent CLTensor*
        -_info TensorInfo
        -_coords Coordinates
    }
```

Sources: `src/core/ITensor.cpp`, `src/runtime/Tensor.cpp`, `src/runtime/SubTensor.cpp`

### Concrete Tensor Implementations

The library provides several tensor implementations:

1. **Tensor** - Standard CPU tensor with direct memory access
2. **SubTensor** - A view into a portion of another tensor
3. **CLTensor** - OpenCL-based GPU tensor
4. **CLSubTensor** - A view into a portion of a CLTensor

The implementation used depends on the target hardware and specific requirements of the operation.

## Tensor Information

The `TensorInfo` class stores metadata about a tensor, including:
- Shape (dimensions)
- Data type
- Quantization information (if applicable)
- Memory layout
- Strides

### Shape and Dimensions

Tensors can have up to 6 dimensions, identified by:

| Dimension | Description |
|-----------|-------------|
| Width     | Dimension 0 |
| Height    | Dimension 1 |
| Channel   | Dimension 2 |
| Batch     | Dimension 3 |
| Dimension 4 | Additional dimension |
| Dimension 5 | Additional dimension |

### Data Types

ARM Compute Library supports various data types for tensors:

| Data Type | Description |
|-----------|-------------|
| F32       | 32-bit floating point |
| F16       | 16-bit floating point |
| QASYMM8   | 8-bit asymmetric quantized values |
| QASYMM8_SIGNED | 8-bit signed asymmetric quantized values |
| QSYMM16   | 16-bit symmetric quantized values |
| S32       | 32-bit signed integer |
| S16       | 16-bit signed integer |
| U8        | 8-bit unsigned integer |
| U16       | 16-bit unsigned integer |
| S8        | 8-bit signed integer |

### Memory Layout

Tensors support different memory layouts:

| Layout | Description |
|--------|-------------|
| NCHW   | Batch-Channel-Height-Width (Classic layout) |
| NHWC   | Batch-Height-Width-Channel (Optimized for inference) |

```mermaid
flowchart LR
    subgraph "TensorInfo Creation"
        shape["Shape"] --> ti["TensorInfo"]
        dt["DataType"] --> ti
        layout["DataLayout"] --> ti
        quant["QuantizationInfo"] --> ti
    end
    
    subgraph "TensorInfo Usage"
        ti --> tensor["Tensor"]
        ti --> alloc["Memory Allocation"]
        ti --> val["Validation"]
    end
```

Sources: `src/core/TensorInfo.cpp`

## Memory Management

Tensor memory management is handled through specialized allocators which manage the allocation, deallocation, and potential reuse of tensor memory.

### Tensor Allocator

The `TensorAllocator` class is responsible for managing the memory of a `Tensor` object:
- Allocates memory for the tensor based on its TensorInfo
- Handles memory alignment requirements
- Supports import of existing memory
- Manages memory lifecycle

```mermaid
flowchart TD
    subgraph "Memory Management"
        Allocator["Allocator"] --> BlobLifetime["BlobLifetime Manager"]
        Allocator --> OffsetLifetime["OffsetLifetime Manager"]
        
        BlobLifetime --> MemPool["Memory Pool"]
        OffsetLifetime --> MemPool
    end
    
    subgraph "Tensor Allocation"
        Tensor["Tensor"] --> TensorInfo["TensorInfo"]
        Tensor --> TensorAllocator["TensorAllocator"]
        
        TensorAllocator --> Allocator
        TensorAllocator --> alloc["allocate()"]
        TensorAllocator --> import["import_memory()"]
    end
    
    alloc --> mem["Memory"]
    import --> ext["External Memory"]
```

Sources: `src/runtime/TensorAllocator.cpp`, `src/runtime/Allocator.cpp`

### Memory Management Strategies

ARM Compute Library implements two primary memory management strategies:

1. **Blob Lifetime Manager** - Allocates a distinct memory block for each tensor
2. **Offset Lifetime Manager** - Optimizes memory usage by reusing memory across tensors with non-overlapping lifetimes

These strategies are implemented through the `BlobLifetimeManager` and `OffsetLifetimeManager` classes, which work alongside `MemoryPool` implementations to provide efficient memory management.

## Tensor Operations

Tensors support various operations for data manipulation and processing.

### Data Access

Tensors provide methods to access their data:
- `buffer()` - Returns a pointer to the underlying data
- `map()` - Maps tensor memory to make it accessible to the CPU
- `unmap()` - Unmaps tensor memory after CPU access

### Common Operations

Common operations on tensors include:
- Element-wise operations (addition, multiplication, etc.)
- Convolution and deconvolution
- Pooling
- Normalization
- Matrix multiplication

These operations are typically implemented as functions or kernels that take one or more tensors as input and produce a tensor as output.

```mermaid
flowchart LR
    subgraph "Tensor Operation Flow"
        input["Input Tensor(s)"] --> function["Function/Operator"]
        function --> output["Output Tensor"]
        
        input --> validate["Validate()"]
        validate --> function
        
        function --> configure["Configure()"]
        configure --> run["Run()"]
    end
```

Sources: `filelist.json`

## Quantization Support

The ARM Compute Library provides extensive support for quantized tensors, which are critical for efficient deployment of neural networks on resource-constrained devices.

### Quantization Information

Quantization parameters are stored in `QuantizationInfo` objects, which contain:
- Scale factor(s)
- Zero point (offset)

Two main quantization schemes are supported:
1. **Asymmetric quantization** - Using both scale and offset
2. **Symmetric quantization** - Using only scale

### Quantization Functions

The library provides various functions for working with quantized data, primarily implemented in `NEAsymm.h`:

- `vdequantize()` - Converts quantized values to floating-point
- `vquantize()` - Converts floating-point values to quantized format
- `finalize_quantization()` - Performs the final steps of a quantized operation

```mermaid
flowchart TD
    subgraph "Quantization Flow"
        float["Float Tensor"] --> quantize["Quantize()"]
        quantize --> quant["Quantized Tensor"]
        
        quant --> operation["Quantized Operation"]
        operation --> requant["Requantized Tensor"]
        
        requant --> dequantize["Dequantize()"]
        dequantize --> out["Float Tensor"]
    end
    
    subgraph "Quantization Info"
        scale["Scale"] --> qi["QuantizationInfo"]
        offset["Zero Point"] --> qi
        
        qi --> quantize
        qi --> dequantize
    end
```

Sources: `src/core/NEON/NEAsymm.h`

## Usage Examples

### Creating and Initializing a Tensor

To create and use a CPU tensor:

1. Create a TensorInfo object defining the tensor's properties
2. Create a Tensor object with the TensorInfo
3. Allocate memory for the tensor
4. Access and manipulate the tensor's data

The following process is typically used:

```mermaid
sequenceDiagram
    participant App as Application
    participant TI as TensorInfo
    participant T as Tensor
    participant TA as TensorAllocator
    
    App->>TI: Create(shape, data_type)
    App->>T: Create(tensor_info)
    App->>T: allocator()->allocate()
    TA->>TA: Allocate memory
    App->>T: map()
    App->>T: Write data to buffer
    App->>T: unmap()
    
    App->>Function: Configure(tensor)
    App->>Function: Run()
```

### Using Tensors with Operators

Tensors are used with various operators:

1. Create input and output tensors
2. Configure an operator with the tensors
3. Run the operator to process the data

This pattern is consistent across the library, whether using the C++ API, Graph API, or C API.

## Implementation Details

The tensor interface is designed to abstract away hardware-specific details while providing efficient performance on both CPU and GPU platforms. The implementation prioritizes:

1. **Performance** - Tensors are optimized for fast data access and processing
2. **Memory efficiency** - Memory management strategies minimize memory usage
3. **Flexibility** - Support for various data types, layouts, and operations
4. **Extensibility** - The interface can be extended for new hardware or requirements

Sources: `src/runtime/Tensor.cpp`, `src/core/ITensor.cpp`, `src/core/TensorInfo.cpp`

---

# Page: Feature Detection

# Feature Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arm_compute/core/CPP/CPPTypes.h](arm_compute/core/CPP/CPPTypes.h)
- [src/common/cpuinfo/CpuInfo.cpp](src/common/cpuinfo/CpuInfo.cpp)
- [src/common/cpuinfo/CpuInfo.h](src/common/cpuinfo/CpuInfo.h)
- [src/core/CPP/CPPTypes.cpp](src/core/CPP/CPPTypes.cpp)

</details>



## Purpose and Scope

This document explains how the Arm Compute Library (ACL) identifies and leverages hardware-specific features across different platforms and architectures. Feature detection is a crucial mechanism that enables the library to select the most optimized computational kernels based on the hardware capabilities of the target system. For information about how these features are applied in specific operators, see [Operators](#4).

## Overview

The feature detection system in ACL provides a unified interface to query CPU capabilities, ISA (Instruction Set Architecture) features, and hardware-specific attributes that influence performance. This system enables the library to make runtime decisions about which implementation path to take for computational operations, ensuring optimal performance across diverse Arm hardware.

```mermaid
flowchart TD
    subgraph "Feature Detection System"
        CPUInfo["CPUInfo Interface"]
        CPUInfoImpl["CPUInfo Implementation"]
        CpuIsaInfo["CpuIsaInfo"]
        CpuModel["CPU Model Identification"]
        
        CPUInfo --> CPUInfoImpl
        CPUInfoImpl --> CpuIsaInfo
        CPUInfoImpl --> CpuModel
    end
    
    subgraph "Usage In Library"
        Kernels["Kernel Selection"]
        Scheduling["Thread Scheduling"]
        Memory["Memory Management"]
        
        CPUInfo --> Kernels
        CPUInfo --> Scheduling
        CPUInfo --> Memory
    end
    
    subgraph "Detection Methods"
        LinuxDetection["Linux Detection\n(hwcaps/cpuinfo)"]
        AppleDetection["Apple Detection\n(sysctlbyname)"]
        WindowsDetection["Windows Detection\n(IsProcessorFeaturePresent)"]
        BareMetal["Bare Metal Detection\n(Direct Register Access)"]
        
        CPUInfoImpl --> LinuxDetection
        CPUInfoImpl --> AppleDetection
        CPUInfoImpl --> WindowsDetection
        CPUInfoImpl --> BareMetal
    end
```

Sources: [arm_compute/core/CPP/CPPTypes.h:62-169](), [src/common/cpuinfo/CpuInfo.h:62-113](), [src/common/cpuinfo/CpuInfo.cpp:353-455]()

## CPU Information Interface

The primary interface for accessing CPU feature information is the `CPUInfo` class, which provides a singleton instance that can be accessed via the `CPUInfo::get()` method. This class provides methods to query various CPU capabilities and characteristics.

```mermaid
classDiagram
    class CPUInfo {
        +get() : CPUInfo&
        +has_fp16() : bool
        +has_bf16() : bool
        +has_svebf16() : bool
        +has_dotprod() : bool
        +has_svef32mm() : bool
        +has_i8mm() : bool
        +has_svei8mm() : bool
        +has_fhm() : bool
        +has_sve() : bool
        +has_sve2() : bool
        +has_sme() : bool
        +has_sme2() : bool
        +get_cpu_model() : CPUModel
        +get_cpu_model(unsigned int) : CPUModel
        +get_isa() : CpuIsaInfo
        +get_L1_cache_size() : unsigned int
        +get_L2_cache_size() : unsigned int
        +get_cpu_num() : unsigned int
        +get_cpu_num_excluding_little() : unsigned int
        +get_sme2_vector_length_in_bytes() : uint64_t
        +get_sme2_vector_length_in_bits() : uint64_t
    }
    
    class Impl {
        -info : CpuInfo
        -L1_cache_size : unsigned int
        -L2_cache_size : unsigned int
    }
    
    CPUInfo --> Impl : contains
```

Sources: [arm_compute/core/CPP/CPPTypes.h:71-203](), [src/core/CPP/CPPTypes.cpp:35-169]()

### Key Feature Detection Methods

The `CPUInfo` class provides methods to check for specific hardware features:

| Method | Description |
|--------|-------------|
| `has_fp16()` | Checks if the CPU supports half-precision floating point (FP16) |
| `has_bf16()` | Checks if the CPU supports brain floating point (BF16) |
| `has_dotprod()` | Checks if the CPU supports dot product operations |
| `has_i8mm()` | Checks if the CPU supports integer matrix multiplication |
| `has_sve()` | Checks if the CPU supports Scalable Vector Extension (SVE) |
| `has_sve2()` | Checks if the CPU supports SVE2 |
| `has_sme()` | Checks if the CPU supports Scalable Matrix Extension (SME) |
| `has_sme2()` | Checks if the CPU supports SME2 |

Sources: [arm_compute/core/CPP/CPPTypes.h:94-150](), [src/core/CPP/CPPTypes.cpp:60-118]()

### CPU Model Information

The `CPUInfo` class also provides methods to query the CPU model:

```cpp
CPUModel get_cpu_model();             // Gets the current thread's CPU model
CPUModel get_cpu_model(unsigned int); // Gets the CPU model for a specific CPU ID
```

The `CPUModel` enumeration includes supported CPU models such as:

```mermaid
flowchart LR
    CPUModel["CPUModel Enum"] --> GENERIC["GENERIC"]
    CPUModel --> GENERIC_FP16["GENERIC_FP16"]
    CPUModel --> GENERIC_FP16_DOT["GENERIC_FP16_DOT"]
    CPUModel --> A53["A53"]
    CPUModel --> A55r0["A55r0"]
    CPUModel --> A55r1["A55r1"]
    CPUModel --> A35["A35"]
    CPUModel --> A73["A73"]
    CPUModel --> A76["A76"]
    CPUModel --> A510["A510"]
    CPUModel --> X1["X1"]
    CPUModel --> V1["V1"]
    CPUModel --> A64FX["A64FX"]
    CPUModel --> N1["N1"]
```

Sources: [arm_compute/core/CPP/CPPTypes.h:43-69](), [src/core/CPP/CPPTypes.cpp:120-128]()

## Feature Detection Implementation

The feature detection mechanism varies by platform and operating system. The library implements different detection methods based on the environment.

```mermaid
flowchart TB
    Start["Feature Detection\nInitialization"] --> PlatformCheck{"Check Platform"}
    
    PlatformCheck -->|"Linux (ARM)" | LinuxPath["Linux Detection"]
    PlatformCheck -->|"Apple (ARM)" | ApplePath["Apple Detection"]
    PlatformCheck -->|"Windows (ARM)" | WindowsPath["Windows Detection"]
    PlatformCheck -->|"Bare Metal" | BareMetalPath["Bare Metal Detection"]
    PlatformCheck -->|"Other" | GenericPath["Generic Detection"]
    
    LinuxPath --> HWCAPS["Read AT_HWCAP & AT_HWCAP2\nvia getauxval()"]
    HWCAPS --> CPUIDCheck{"CPUID\nSupported?"}
    CPUIDCheck -->|"Yes" | ReadCPUID["Read MIDR from\n/sys/.../midr_el1"]
    CPUIDCheck -->|"No" | ReadCPUInfo["Parse /proc/cpuinfo"]
    ReadCPUID --> InitISA["Initialize CPU ISA Info"]
    ReadCPUInfo --> InitISA
    
    ApplePath --> Sysctl["Call sysctlbyname()\nfor feature detection"]
    Sysctl --> InitISA
    
    WindowsPath --> WinAPI["Call IsProcessorFeaturePresent()"]
    WinAPI --> InitISA
    
    BareMetalPath --> ReadReg["Direct System Register\nAccess"]
    ReadReg --> InitISA
    
    GenericPath --> GenericISA["Set Generic Features"]
    GenericISA --> InitISA
    
    InitISA --> Complete["Feature Detection Complete"]
```

Sources: [src/common/cpuinfo/CpuInfo.cpp:353-455]()

### Linux Feature Detection

On Linux, ACL uses the following methods to detect CPU features:

1. Call `getauxval(AT_HWCAP)` and `getauxval(AT_HWCAP2)` to get hardware capabilities
2. Identify CPU model by either:
   - Reading MIDR from `/sys/devices/system/cpu/cpu{N}/regs/identification/midr_el1` if CPUID is supported
   - Parsing `/proc/cpuinfo` to extract implementer, variant, part, and revision information
3. Determine the number of CPUs by reading `/sys/devices/system/cpu/present`

Sources: [src/common/cpuinfo/CpuInfo.cpp:74-232](), [src/common/cpuinfo/CpuInfo.cpp:238-279]()

### Android-Specific Feature Detection

For Android devices, the library provides additional detection for big.LITTLE architectures:

1. Read CPU capacities from `/sys/devices/system/cpu/cpu{N}/cpu_capacity`
2. Determine which cores are "big" cores based on capacity thresholds
3. Return the count of non-little cores for thread scheduling optimizations

Sources: [src/common/cpuinfo/CpuInfo.cpp:280-319](), [src/core/CPP/CPPTypes.cpp:162-169]()

### Apple Platform Feature Detection

On Apple platforms with ARM processors, the library uses `sysctlbyname()` to query hardware capabilities:

```cpp
get_hw_capability("hw.optional.neon")
get_hw_capability("hw.optional.neon_fp16")
get_hw_capability("hw.optional.arm.FEAT_DotProd")
// etc.
```

Sources: [src/common/cpuinfo/CpuInfo.cpp:322-332](), [src/common/cpuinfo/CpuInfo.cpp:422-435]()

### Windows Platform Feature Detection

On Windows with ARM64, the library uses the Win32 API to detect processor features:

```cpp
IsProcessorFeaturePresent(PF_ARM_NEON_INSTRUCTIONS_AVAILABLE)
IsProcessorFeaturePresent(PF_ARM_V82_DP_INSTRUCTIONS_AVAILABLE)
IsProcessorFeaturePresent(PF_ARM_SVE_INSTRUCTIONS_AVAILABLE)
// etc.
```

Sources: [src/common/cpuinfo/CpuInfo.cpp:436-451]()

### Bare Metal Detection

On bare metal platforms, ACL directly reads the system registers to detect features:

```cpp
ARM_COMPUTE_GET_FEATURE_REG(isar0, ID_AA64ISAR0_EL1)
ARM_COMPUTE_GET_FEATURE_REG(isar1, ID_AA64ISAR1_EL1)
ARM_COMPUTE_GET_FEATURE_REG(pfr0, ID_AA64PFR0_EL1)
ARM_COMPUTE_GET_FEATURE_REG(pfr1, ID_AA64PFR1_EL1)
ARM_COMPUTE_GET_FEATURE_REG(midr, MIDR_EL1)
```

Sources: [src/common/cpuinfo/CpuInfo.cpp:402-421]()

## Feature Detection and Kernel Selection

The feature detection system serves as the foundation for kernel selection in ACL. When a computational operation is required, the library uses the detected features to select the most optimized implementation path.

```mermaid
flowchart TD
    Client["Client Application"] -->|"Request Operation"| Operation["Computational\nOperation"]
    Operation --> FeatureCheck["Query CPUInfo\nfor Hardware Features"]
    
    FeatureCheck --> HasSVE{"has_sve()?"}
    HasSVE -->|"Yes"| SVEKernel["Select SVE\nKernel Path"]
    HasSVE -->|"No"| CheckNEON{"has_fp16()?"}
    
    CheckNEON -->|"Yes"| NEONFp16["Select NEON FP16\nKernel Path"]
    CheckNEON -->|"No"| NEONFp32["Select NEON FP32\nKernel Path"]
    
    SVEKernel --> ExecuteKernel["Execute\nSelected Kernel"]
    NEONFp16 --> ExecuteKernel
    NEONFp32 --> ExecuteKernel
    
    ExecuteKernel --> ReturnResult["Return Result\nto Client"]
```

Sources: [arm_compute/core/CPP/CPPTypes.h:94-150](), [src/core/CPP/CPPTypes.cpp:60-118]()

## Thread Scheduling Optimizations

Feature detection also plays a critical role in optimizing thread scheduling. The `num_threads_hint()` function analyzes CPU characteristics to determine the optimal number of threads for computational workloads.

```mermaid
flowchart TD
    ThreadHint["num_threads_hint()"] --> ReadCPUInfo["Read /proc/cpuinfo"]
    ReadCPUInfo --> ExtractCPUPart["Extract CPU Part\nInformation"]
    ExtractCPUPart --> CountCPUTypes["Count Occurrences\nof Each CPU Type"]
    CountCPUTypes --> FindLeastFrequent["Find Least Frequent\nCPU Type"]
    FindLeastFrequent --> ReturnHint["Return Thread\nCount Hint"]
    
    CPUInfo["CPUInfo::get_cpu_num_excluding_little()"] --> AndroidCheck{"Is Android?"}
    AndroidCheck -->|"Yes"| GetCapacities["Read CPU Capacities"]
    AndroidCheck -->|"No"| ReturnAll["Return Total CPU Count"]
    
    GetCapacities --> FindThreshold["Calculate Capacity\nThreshold"]
    FindThreshold --> CountBigCores["Count Cores Above\nThreshold"]
    CountBigCores --> ReturnCount["Return Big Core Count"]
```

Sources: [src/common/cpuinfo/CpuInfo.h:134-140](), [src/common/cpuinfo/CpuInfo.cpp:491-545](), [src/common/cpuinfo/CpuInfo.cpp:280-319]()

## Cache Information

The feature detection system also provides information about the CPU cache hierarchy, which can be used for optimizing memory access patterns:

```cpp
unsigned int get_L1_cache_size(); // Returns L1 cache size in bytes
unsigned int get_L2_cache_size(); // Returns L2 cache size in bytes
```

The default values are:
- L1 cache: 32 KB (32768 bytes)
- L2 cache: 256 KB (262144 bytes)

Sources: [src/core/CPP/CPPTypes.cpp:37-40](), [src/core/CPP/CPPTypes.cpp:135-143]()

## Vector Length Information for SME

For Scalable Matrix Extension (SME2), the feature detection also provides information about the vector length:

```cpp
uint64_t get_sme2_vector_length_in_bytes(); // Vector length in bytes
uint64_t get_sme2_vector_length_in_bits();  // Vector length in bits
```

This information is crucial for correctly utilizing the SME capabilities in computational kernels.

Sources: [arm_compute/core/CPP/CPPTypes.h:193-198](), [src/core/CPP/CPPTypes.cpp:145-160]()

## Integration with ThreadInfo

The `ThreadInfo` structure provides a convenient way to pass CPU information to computational kernels together with thread-specific information:

```cpp
struct ThreadInfo {
    int thread_id{0};
    int num_threads{1};
    const CPUInfo *cpu_info{nullptr};
};
```

This enables kernel implementations to adapt their behavior based on both thread context and CPU capabilities.

Sources: [arm_compute/core/CPP/CPPTypes.h:206-211]()

---

# Page: Operators

# Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [REUSE.toml](REUSE.toml)
- [arm_compute/runtime/NEON/functions/NEReorderLayer.h](arm_compute/runtime/NEON/functions/NEReorderLayer.h)
- [docs/user_guide/operator_list.dox](docs/user_guide/operator_list.dox)
- [src/runtime/NEON/functions/NEReorderLayer.cpp](src/runtime/NEON/functions/NEReorderLayer.cpp)

</details>



The Operators component of the ARM Compute Library provides the core computational building blocks for neural network inference and other computational tasks. This page gives an overview of the different types of operators available in the library, their organization, and how they integrate with the rest of the architecture. For specific details about individual operator implementations like convolution or GEMM, see [Convolution](#4.1), [GEMM Operations](#4.2), and [Specialized Operators](#4.3).

## Operator Classification and Organization

Arm Compute Library provides a comprehensive set of operators that can be broadly categorized into groups based on their functionality:

1. **Basic Arithmetic Operators**: Addition, Subtraction, Multiplication, Division
2. **Neural Network Layer Operators**: Convolution, Pooling, Activation, Normalization
3. **Tensor Manipulation Operators**: Reshape, Transpose, Resize, Concatenate
4. **Advanced Mathematical Operators**: Reduction, Transformation, Statistics

The operators are implemented across different backends to provide optimized performance on various hardware platforms.

```mermaid
graph TD
    subgraph "Operator Classification"
        OpInterface["IOperator Interface"]
        
        OpInterface --> ArithmeticOp["Arithmetic Operators"]
        OpInterface --> NNOp["Neural Network Operators"]
        OpInterface --> TensorOp["Tensor Manipulation Operators"]
        OpInterface --> MathOp["Mathematical Operators"]
        
        ArithmeticOp --> Add["Addition/Subtraction"]
        ArithmeticOp --> Mul["Multiplication/Division"]
        ArithmeticOp --> Comp["Comparison/Logical"]
        
        NNOp --> Conv["Convolution"]
        NNOp --> Pool["Pooling"]
        NNOp --> Act["Activation"]
        NNOp --> FC["Fully Connected"]
        
        TensorOp --> Reshape["Reshape/Flatten"]
        TensorOp --> Trans["Transpose/Permute"]
        TensorOp --> Conc["Concatenate/Split"]
        
        MathOp --> Red["Reduction"]
        MathOp --> Elem["Elementwise"]
        MathOp --> Norm["Normalization"]
    end
```

Sources: [docs/user_guide/operator_list.dox:25-3312]()

## Backend-Specific Implementations

Each operator in the ARM Compute Library has implementations for different backends, primarily:

1. **NE (NEON)**: CPU implementations optimized with ARM NEON instructions
2. **CL (OpenCL)**: GPU implementations for ARM Mali GPUs

The naming convention follows this pattern:
- `NEOperatorName` for CPU/NEON implementations
- `CLOperatorName` for GPU/OpenCL implementations

```mermaid
graph LR
    subgraph "Operator Implementation Architecture"
        genericOp["Generic Operator Interface"]
        
        genericOp --> cpuOp["NEOperator Implementation"]
        genericOp --> gpuOp["CLOperator Implementation"]
        
        cpuOp --> neonKernel["NEON Kernels"]
        cpuOp --> sveKernel["SVE Kernels"]
        cpuOp --> sve2Kernel["SVE2 Kernels"]
        
        gpuOp --> openclKernel["OpenCL Kernels"]
        
        neonKernel --> neonImpl["Architecture-Specific\nOptimizations"]
        sveKernel --> sveImpl["Architecture-Specific\nOptimizations"]
        sve2Kernel --> sve2Impl["Architecture-Specific\nOptimizations"]
        openclKernel --> gpuImpl["OpenCL Optimizations"]
    end
```

Sources: [docs/user_guide/operator_list.dox:25-3312](), [arm_compute/runtime/NEON/functions/NEReorderLayer.h:25-104]()

## Operator Interface and Integration

Operators in the ARM Compute Library follow a common pattern where they:

1. Take inputs as tensors
2. Process the data using optimized kernels
3. Write results to output tensors

The integration between operators and the runtime system follows these main steps:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Operator as "Operator"
    participant Kernel as "Kernel"
    participant Tensor as "Tensor Data"
    participant Scheduler as "Scheduler"
    
    Client->>Operator: 1. Configure(input, output, ...)
    Note over Operator: Validates inputs and<br/>prepares execution
    Operator->>Kernel: 2. Configure kernels
    Client->>Operator: 3. Run()
    Operator->>Scheduler: 4. Schedule kernels
    Scheduler->>Kernel: 5. Execute
    Kernel->>Tensor: 6. Read/Write data
    Kernel-->>Client: 7. Completion
```

Sources: [arm_compute/runtime/NEON/functions/NEReorderLayer.h:25-104](), [src/runtime/NEON/functions/NEReorderLayer.cpp:1-70]()

## Common Operator Properties

Most operators in the library share common properties and characteristics:

| Property | Description |
|----------|-------------|
| Backend Support | Whether the operator is available on CPU (NE), GPU (CL), or both |
| Data Types | Supported data types (F32, F16, QASYMM8, etc.) |
| Data Layouts | Supported data layouts (NHWC, NCHW, NDHWC) |
| NNAPI Equivalent | Corresponding Android Neural Networks API operation |
| Validation | Input validation logic to ensure correct operation |
| Scheduling | How the operator is scheduled for execution |

Sources: [docs/user_guide/operator_list.dox:25-3312]()

## Supported Data Types and Layouts

The operators in ARM Compute Library support a wide range of data types to accommodate various precision requirements:

| Data Type | Description |
|-----------|-------------|
| BFLOAT16 | 16-bit brain floating point |
| QASYMM8 | 8-bit unsigned asymmetric quantized |
| QASYMM8_SIGNED | 8-bit signed asymmetric quantized |
| QSYMM8_PER_CHANNEL | 8-bit signed symmetric quantized (for weights) |
| QSYMM8 | 8-bit unsigned symmetric quantized |
| QSYMM16 | 16-bit unsigned symmetric quantized |
| F32 | 32-bit single precision floating point |
| F16 | 16-bit half precision floating point |
| S32 | 32-bit signed integer |
| U8 | 8-bit unsigned char |

The library also supports various data layouts:

| Layout | Description | Usage |
|--------|-------------|-------|
| NHWC | Batch, Height, Width, Channels | Primary layout, best performance |
| NCHW | Batch, Channels, Height, Width | Legacy layout |
| NDHWC | Batch, Depth, Height, Width, Channels | For 3D operators |

Sources: [docs/user_guide/operator_list.dox:35-59]()

## Operator Implementation Example: ReorderLayer

To illustrate the typical structure of an operator implementation, let's examine the `NEReorderLayer` operator:

1. **Interface definition**: Defines input/output parameters and validation logic
   - [arm_compute/runtime/NEON/functions/NEReorderLayer.h:25-104]()

2. **Implementation**: Provides the concrete implementation of the operator
   - [src/runtime/NEON/functions/NEReorderLayer.cpp:1-70]()

3. **Key methods**:
   - `configure()`: Sets up the operator with inputs, outputs, and parameters
   - `validate()`: Validates that input and output tensors are compatible
   - `run()`: Executes the operator

The typical pattern for operators includes:
- Creating appropriate kernels to perform the computation
- Validating input/output tensors for correctness
- Scheduling the work using the appropriate scheduler

Sources: [arm_compute/runtime/NEON/functions/NEReorderLayer.h:25-104](), [src/runtime/NEON/functions/NEReorderLayer.cpp:1-70]()

## Operator List Summary

ARM Compute Library provides a comprehensive set of operators to support various neural network architectures and computational needs. Here's a summary of some key categories with example operators:

| Category | Example Operators |
|----------|-------------------|
| Activation | ActivationLayer, PReluLayer |
| Convolution | ConvolutionLayer, DirectConvolutionLayer, DepthwiseConvolutionLayer |
| Pooling | PoolingLayer, MaxUnpoolingLayer |
| Normalization | BatchNormalizationLayer, L2NormalizeLayer, InstanceNormalizationLayer |
| Matrix Operations | GEMM, MatMul, FullyConnectedLayer |
| Element-wise | ArithmeticAddition, PixelWiseMultiplication, ElementwiseOperations |
| Tensor Manipulation | ConcatenateLayer, ReshapeLayer, TransposeLayer |
| Reduction | ReduceMean, ReductionOperation |
| RNN/LSTM | LSTMLayer, RNNLayer, QLSTMLayer |
| Quantization | QuantizationLayer, DequantizationLayer |

Sources: [docs/user_guide/operator_list.dox:61-3309]()

## Integration with Core Architecture

Operators are a key component of the ARM Compute Library architecture, working in conjunction with the Tensor, Scheduler, and Memory Management systems.

```mermaid
graph TD
    subgraph "ARM Compute Library Architecture"
        Runtime["Runtime"]
        Core["Core Library"]
        Graph["Graph API"]
        
        Client["Client Application"]
        
        Client -->|"Uses"| Runtime
        Client -->|"Directly Uses"| Core
        Client -->|"Uses"| Graph
        
        Graph -->|"Constructs"| GraphNode["Graph Nodes"]
        GraphNode -->|"Contains"| Operator["Operators"]
        
        Runtime -->|"Schedules"| Operator
        
        Operator -->|"Uses"| Core
        Operator -->|"Processes"| Tensor["Tensors"]
        
        Operator -->|"Contains"| Kernel["Kernels"]
        Kernel -->|"Optimized for"| HW["Hardware\n(NEON/SVE/OpenCL)"]
    end
```

Sources: [docs/user_guide/operator_list.dox:25-3312]()

## Extending with New Operators

To extend the ARM Compute Library with new operators, developers typically need to:

1. Define the operator interface in a header file
2. Implement the backend-specific versions (NE for CPU, CL for GPU)
3. Create the necessary kernels for the computational work
4. Add validation logic to ensure correct inputs/outputs
5. Implement the configuration and execution logic

The standard pattern involves:
- Deriving from `IFunction` interface
- Implementing the required `configure()`, `validate()`, and `run()` methods
- Creating appropriate kernels for the specific computation

Sources: [arm_compute/runtime/NEON/functions/NEReorderLayer.h:25-104](), [src/runtime/NEON/functions/NEReorderLayer.cpp:1-70]()

---

# Page: Convolution

# Convolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/user_guide/how_to_build_and_run_examples.dox](docs/user_guide/how_to_build_and_run_examples.dox)
- [src/cpu/operators/CpuGemmDirectConv2d.cpp](src/cpu/operators/CpuGemmDirectConv2d.cpp)
- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp](src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the convolution operators and their implementations in the Arm Compute Library. It covers the different convolution approaches, optimizations, and internal mechanisms that enable efficient execution across various hardware architectures. For information about General Matrix Multiplication (GEMM) operations which are used as building blocks for convolution, see [GEMM Operations](#4.2).

## Overview of Convolution in Arm Compute Library

Convolution is a fundamental operation in many neural network architectures, particularly in Convolutional Neural Networks (CNNs). The Arm Compute Library implements convolution using several approaches, with GEMM-based implementations being the primary method for achieving high performance.

```mermaid
flowchart TD
    subgraph "Convolution Operations"
        direction LR
        Conv["Convolution Operator"]
        Conv --> |"Implemented as"| Direct["Direct Convolution"]
        Conv --> |"Implemented as"| GEMMBased["GEMM-Based Convolution"]
        Conv --> |"Implemented as"| Indirect["Indirect Convolution"]
    end
    
    subgraph "Hardware Optimizations"
        NEON["NEON Implementation"]
        SVE["SVE Implementation"]
        SVE2["SVE2 Implementation"]
        OpenCL["OpenCL Implementation"]
    end
    
    GEMMBased --> |"Optimized for"| NEON
    GEMMBased --> |"Optimized for"| SVE
    GEMMBased --> |"Optimized for"| SVE2
    GEMMBased --> |"Optimized for"| OpenCL
    Direct --> |"Optimized for"| NEON
    Indirect --> |"Optimized for"| NEON
```

Sources: [src/cpu/operators/CpuGemmDirectConv2d.cpp:24-205]()

## GEMM-Based Convolution

The primary convolution implementation in the Arm Compute Library is based on General Matrix Multiplication (GEMM). This approach transforms the convolution operation into a matrix multiplication, which can be highly optimized using specialized GEMM kernels.

### Im2Col Transformation

The GEMM-based convolution typically involves an image-to-column (Im2Col) transformation, which unfolds the input data to allow matrix multiplication with the transformed weights.

```mermaid
flowchart LR
    subgraph "GEMM-Based Convolution Process"
        direction TB
        Input["Input Tensor\n(NHWC format)"]
        Im2Col["Im2Col Transformation"]
        Weights["Weights Tensor"]
        WeightsTrans["Weights Transformation"]
        GEMM["General Matrix Multiplication"]
        Result["Output Tensor"]
        
        Input --> Im2Col
        Weights --> WeightsTrans
        Im2Col --> GEMM
        WeightsTrans --> GEMM
        GEMM --> Result
    end
```

Sources: [src/cpu/operators/CpuGemmDirectConv2d.cpp:112-141]()

### Direct Convolution Using GEMM

The `CpuGemmDirectConv2d` class implements convolution using a direct approach with GEMM. This implementation includes:

1. Weight permutation to accommodate the GEMM operation
2. Assembly-optimized GEMM execution
3. Optional activation function application
4. Support for quantized operations

```mermaid
flowchart TD
    subgraph "CpuGemmDirectConv2d Components"
        direction TB
        Config["configure()"]
        Run["run()"]
        Prepare["prepare()"]
        
        WeightsP["_weights_permute_func\nPermutes weights"]
        GemmAsm["_gemm_asm_func\nOptimized GEMM execution"]
        Act["_activation_func\nOptional activation"]
        
        Config --> |"Sets up"| WeightsP
        Config --> |"Sets up"| GemmAsm
        Config --> |"Sets up"| Act
        
        Run --> Prepare
        Run --> |"Executes"| GemmAsm
        Run --> |"If needed"| Act
        
        Prepare --> |"Uses"| WeightsP
    end
```

Sources: [src/cpu/operators/CpuGemmDirectConv2d.cpp:99-250]()

## Assembly-Optimized GEMM for Convolution

The core of the convolution implementation leverages the `CpuGemmAssemblyDispatch` class, which provides highly optimized assembly implementations of GEMM operations for different architectures and data types.

### Assembly Dispatch System

The assembly dispatch system selects the appropriate GEMM kernel based on:

1. Hardware architecture (NEON, SVE, SVE2)
2. Data type (FP32, FP16, INT8, etc.)
3. Operation parameters (dimensions, strides, etc.)
4. Quantization requirements

```mermaid
flowchart TD
    subgraph "Assembly GEMM Dispatch for Convolution"
        AsmInfo["AsmGemmInfo\nMeta-data for assembly dispatch"]
        GemmMethod["Method Selection\nConv, Indirect"]
        Params["ConvolutionParameters\nStrides, padding, dimensions"]
        
        GemmAsm["CpuGemmAssemblyDispatch"]
        Fallback["Assembly Fallback Mechanism"]
        
        AsmInfo --> GemmAsm
        GemmMethod --> AsmInfo
        Params --> AsmInfo
        
        GemmAsm --> |"Uses if optimal\nkernel available"| OptKernel["Optimized Assembly Kernel"]
        GemmAsm --> |"Uses if no optimal\nkernel"| Fallback
    end
```

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:80-96](), [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:363-398]()

## Convolution Methods

The Arm Compute Library implements several convolution methods to optimize performance for different scenarios.

### Direct Convolution

Direct convolution implements the mathematical definition directly. In the Arm Compute Library, direct convolution is implemented using GEMM optimizations through the `CpuGemmDirectConv2d` class.

### Indirect Convolution

Indirect convolution uses a pointer indirection approach to avoid explicit memory reorganization. This method:

1. Creates an array of pointers to input data
2. Organizes these pointers to match the convolution pattern
3. Allows the GEMM operation to access the data in the correct order without copying

```mermaid
flowchart TD
    subgraph "Indirect Convolution Implementation"
        Input["Input Tensor"]
        IndirectBuf["_indirect_buf\nArray of pointers"]
        IndirectArg["_indirect_arg\nArray of pointer arrays"]
        GEMM["GEMM Operation"]
        
        Input --> |"Populate pointer arrays"| IndirectBuf
        IndirectBuf --> |"Organized by"| IndirectArg
        IndirectArg --> |"Accessed by"| GEMM
    end
```

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:399-436](), [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:309-360]()

## Quantization Support

Convolution operations support quantized data types, with special handling for quantization parameters.

### Output Stage Information

For quantized convolutions, an output stage is configured to properly quantize the results:

1. Calculation of quantization multipliers and shifts
2. Support for per-channel quantization
3. Handling of activation function limits in quantized domain

The `calculate_output_stage_metadata` function prepares the quantization parameters:

```
GEMMLowpOutputStageInfo calculate_output_stage_metadata(const ITensorInfo *src,
                                                        const ITensorInfo *weights,
                                                        const ITensorInfo *dst,
                                                        const ActivationLayerInfo &act)
```

Sources: [src/cpu/operators/CpuGemmDirectConv2d.cpp:46-79]()

## Fixed Format Kernels Support

The convolution implementation supports fixed format kernels, which use a common blocked memory format for weights instead of performing runtime weight transformations.

### Advantages of Fixed Format Kernels

1. Eliminates the need for weight transposition at runtime
2. Beneficial when used with frameworks that implement operator caching
3. Allows direct update of weights without re-transposing

The weight format is specified during convolution configuration:

```
asm_info.fixed_format = info.weights_info.weight_format() != WeightFormat::UNSPECIFIED;
asm_info.weight_format = info.weights_info.weight_format();
```

Sources: [src/cpu/operators/CpuGemmDirectConv2d.cpp:93-94]()

## Configuration and Execution Flow

The typical flow for using convolution operations includes:

1. Configuration: Setting up the operation parameters
2. Preparation: Transforming weights and preparing the execution
3. Execution: Running the convolution operation

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Conv as "CpuGemmDirectConv2d"
    participant WeightP as "Weights Permutation"
    participant GemmAsm as "Assembly GEMM"
    participant Act as "Activation Function"
    
    Client->>Conv: configure(src, weights, biases, dst, info)
    Conv->>WeightP: configure(weights, &_perm_weights)
    Conv->>GemmAsm: configure(src, &_perm_weights, biases, dst, asm_info)
    Conv->>Act: configure(dst, nullptr, info.act_info) [if needed]
    
    Client->>Conv: run(tensors)
    Conv->>Conv: prepare(tensors)
    Conv->>WeightP: run() [if not prepared]
    Conv->>GemmAsm: prepare() [if not prepared]
    Conv->>GemmAsm: run(tensors)
    Conv->>Act: run() [if activation enabled]
```

Sources: [src/cpu/operators/CpuGemmDirectConv2d.cpp:112-217]()

## Performance Considerations

Several factors affect convolution performance:

1. **Data Layout**: The NHWC layout is currently supported and optimized
2. **Batch Size**: Larger batch sizes typically provide better efficiency
3. **Hardware Features**: Different optimizations exist for NEON, SVE, SVE2
4. **Weight Format**: Fixed format kernels vs. runtime transposition trade-offs
5. **Quantization**: Integer quantization can improve performance on supporting hardware

## Validation Requirements

For a valid convolution operation:

1. Supported data types: QASYMM8, QASYMM8_SIGNED, BFLOAT16, F16, F32
2. Weight shape must match input shape requirements
3. Data layout must be NHWC (current limitation)
4. Biases, if present, must match the output channels

Sources: [src/cpu/operators/CpuGemmDirectConv2d.cpp:163-205]()

## Summary

The convolution implementation in Arm Compute Library primarily uses GEMM-based approaches with various optimizations for different hardware architectures. By transforming convolution into matrix multiplication operations, the library leverages highly optimized assembly implementations to achieve optimal performance across a range of devices and use cases.

---

# Page: GEMM Operations

# GEMM Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp](src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp)
- [src/runtime/experimental/low_level/CpuGemmAssemblyDispatch.cpp](src/runtime/experimental/low_level/CpuGemmAssemblyDispatch.cpp)

</details>



## Purpose

This document describes the General Matrix Multiplication (GEMM) operations in the Arm Compute Library. It covers the implementation details, supported data types, optimization techniques, and usage patterns. For information on convolution operations, which may use GEMM operations internally, see [Convolution](#4.1).

## Overview

GEMM (General Matrix Multiplication) is a fundamental linear algebra operation represented as:

```
C = alpha * A * B + beta * C
```

Where A, B, and C are matrices, and alpha and beta are scalar multipliers. In the Arm Compute Library, GEMM operations are highly optimized for Arm architectures with specialized implementations for various data types and hardware features.

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:40-43]()

## Architecture

The GEMM implementation in Arm Compute Library is primarily handled by the `CpuGemmAssemblyDispatch` class, which provides an interface to the optimized assembly kernels.

```mermaid
flowchart TD
    subgraph "GEMM API"
        CpuGemmAssemblyDispatch["CpuGemmAssemblyDispatch Class"]
        LLCpuGemmAssemblyDispatch["experimental::CpuGemmAssemblyDispatch Class"]
    end

    subgraph "Implementation"
        IFallback["IFallback Interface"]
        Fallback["Fallback Implementation"]
        arm_gemm["arm_gemm Library"]
    end

    subgraph "Backend Kernels"
        NEONKernels["NEON Optimized Kernels"]
        SVEKernels["SVE Optimized Kernels"]
        SVE2Kernels["SVE2 Optimized Kernels"]
        GenericKernels["Generic CPU Kernels"]
    end
    
    LLCpuGemmAssemblyDispatch --> CpuGemmAssemblyDispatch
    CpuGemmAssemblyDispatch --> IFallback
    IFallback --> Fallback
    Fallback --> arm_gemm
    arm_gemm --> NEONKernels
    arm_gemm --> SVEKernels
    arm_gemm --> SVE2Kernels
    arm_gemm --> GenericKernels
```

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:930-933](), [src/runtime/experimental/low_level/CpuGemmAssemblyDispatch.cpp:64-72]()

## Supported Data Types

The GEMM implementation supports various data types for input and output matrices:

| Input Data Type | Weight Data Type | Output Data Type | Use Case |
|----------------|------------------|-----------------|----------|
| F32 | F32 | F32 | High-precision floating-point operations |
| F16 | F16 | F16/F32 | Half-precision operations (with optional FP32 accumulation) |
| BFLOAT16 | BFLOAT16 | BFLOAT16/F32 | BFloat16 operations with optional conversion to F32 |
| U8/QASYMM8 | U8/QASYMM8 | U32/QASYMM8 | 8-bit quantized operations |
| U8/QASYMM8 | S8/QASYMM8_SIGNED | F32/QASYMM8 | Mixed precision quantized operations |
| S8/QASYMM8_SIGNED | S8/QASYMM8_SIGNED | S32/S8/F32/F16 | 8-bit signed quantized operations |

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:1062-1118](), [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:1140-1216]()

## GEMM Execution Flow

The following diagram illustrates the execution flow of a GEMM operation:

```mermaid
flowchart LR
    Client["Client Code"] -->|"configure()"| Dispatch["CpuGemmAssemblyDispatch"]
    Dispatch -->|"prepare()"| TransposeB["Pretranspose B (if required)"]
    TransposeB --> GemmKernel["GEMM Kernel"]
    
    subgraph "Run Time"
        Dispatch -->|"run()"| ScheduleKernel["Schedule Kernel"]
        ScheduleKernel --> ExecuteGemm["Execute GEMM Operation"]
        ExecuteGemm --> OutputActivation["Apply Output Activation (if requested)"]
    end
    
    OutputActivation --> Result["Final Result"]
```

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:1219-1234](), [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:549-615]()

## Matrix Layout and Dimensions

GEMM operations involve two input matrices (A and B) and an output matrix (C, sometimes reused as input). The dimensions and layout are critical for proper operation.

```mermaid
flowchart LR
    subgraph "Matrix Dimensions"
        A["Matrix A\nM x K"]
        B["Matrix B\nK x N"]
        C["Matrix C\nM x N"]
        
        A -->|"multiply"| C
        B -->|"multiply"| C
    end
```

The matrix dimensions are extracted from tensor shapes as follows:
- M: Output tensor height (d->tensor_shape().y())
- N: Output tensor width (d->tensor_shape().x())
- K: Input tensor width (a->tensor_shape().x())
- Batches: Output tensor dimensions beyond 2D (divided by multis)
- Multis: Number of matrices in the B tensor third dimension (b->tensor_shape().z())

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:107-136]()

## Optimization Techniques

### Matrix Pretransposition

The GEMM implementation supports pretransposing the B matrix for performance optimization:

```mermaid
flowchart TD
    subgraph "Pretransposition"
        Check["Check if Pretransposition Required"]
        Check -->|"Yes"| Transpose["Pretranspose B Matrix"]
        Check -->|"No"| Skip["Skip Pretransposition"]
        
        Transpose --> Store["Store in Auxiliary Memory"]
        Store --> UseTransposed["Use Pretransposed Data in GEMM"]
        
        Skip --> UseOriginal["Use Original Data in GEMM"]
    end
```

The library decides whether to pretranspose the B matrix based on:
1. Whether the GEMM kernel requires pretransposition
2. Whether the kernel supports fusing transpose operations
3. Whether B matrix is constant (for persistent storage)

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:483-489](), [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:552-605]()

### Architecture-Specific Implementations

The GEMM implementation selects the most optimized kernel based on available hardware features:

```mermaid
flowchart TD
    subgraph "Kernel Selection"
        CPUInfo["CPU Feature Detection"]
        CPUInfo --> CheckNEON["Check NEON Support"]
        CPUInfo --> CheckSVE["Check SVE Support"]
        CPUInfo --> CheckSVE2["Check SVE2 Support"]
        
        CheckNEON -->|"Available"| NEONImpl["Use NEON Implementation"]
        CheckSVE -->|"Available"| SVEImpl["Use SVE Implementation"]
        CheckSVE2 -->|"Available"| SVE2Impl["Use SVE2 Implementation"]
        
        NEONImpl --> GemmDispatch["GEMM Dispatch"]
        SVEImpl --> GemmDispatch
        SVE2Impl --> GemmDispatch
    end
```

The kernel selection happens in the `create_arm_gemm` function family, which uses the CPU information to determine the most appropriate implementation.

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:824-844](), [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:944-957]()

## Quantization Support

The GEMM implementation includes support for quantized operations, including:

1. Integer GEMM (with U8/S8 inputs)
2. Requantization (adjusting output quantization parameters)
3. Dequantization (converting quantized values to floating point)

```mermaid
flowchart LR
    subgraph "Quantization Flow"
        QInputs["Quantized Inputs\n(U8/S8)"]
        MatMul["Matrix Multiplication"]
        S32Acc["S32 Accumulation"]
        RequantizeStage["Requantize Stage"]
        FinalOutput["Quantized/Float Output"]
        
        QInputs --> MatMul
        MatMul --> S32Acc
        S32Acc --> RequantizeStage
        RequantizeStage --> FinalOutput
    end
```

For quantized operations, the library uses offset values from the quantization info and applies scaling during requantization.

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:879-927](), [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:847-877]()

## Indirect GEMM for Convolution

The library supports indirect GEMM, which is used primarily for convolution operations:

```mermaid
flowchart TD
    subgraph "Indirect GEMM Process"
        Input["Input Tensor"]
        ImCols["Im2Col Transformation"]
        IndirectBuf["Indirect Buffer Creation"]
        GemmOp["GEMM Operation"]
        Output["Output Tensor"]
        
        Input --> ImCols
        ImCols --> IndirectBuf
        IndirectBuf --> GemmOp
        GemmOp --> Output
    end
```

In indirect GEMM:
1. Input data is organized into indirect buffers
2. Pointers to input data are arranged in memory to enable efficient convolution
3. The GEMM kernel operates using these indirect pointers instead of direct data

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:362-436](), [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:309-360]()

## Configuration Options

The GEMM implementation can be configured with various options through the `AsmGemmInfo` struct:

| Option | Description |
|--------|-------------|
| activation_info | Specifies activation function to apply after GEMM |
| fast_mode | Enables faster but potentially less accurate computation |
| fixed_format | Uses fixed format weights for better performance |
| accumulate | Accumulates results into the destination tensor |
| weight_format | Specifies the format of weights for optimized storage |
| use_fp32_acc | Uses FP32 accumulation for FP16 operations |
| transpose_b | Transposes matrix B before operation |

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:95-105](), [src/runtime/experimental/low_level/CpuGemmAssemblyDispatch.cpp:48-61]()

## Usage Example

To use the GEMM implementation, follow these steps:

1. Create tensor infos for input and output matrices
2. Configure the GEMM operation with desired options
3. Prepare the operation (for weight preprocessing)
4. Run the operation

```cpp
// Create tensor infos
TensorInfo a_info(TensorShape(K, M), 1, DataType::F32);
TensorInfo b_info(TensorShape(N, K), 1, DataType::F32);
TensorInfo c_info(TensorShape(N, M), 1, DataType::F32);

// Configure GEMMInfo
GEMMInfo gemm_info;
gemm_info.set_fast_math(true);

// Create and configure GEMM operation
experimental::op::ll::CpuGemmAssemblyDispatch gemm;
gemm.configure(&a_info, &b_info, nullptr, &c_info, gemm_info);

// Prepare (for constant weights)
ITensorPack prepare_pack{ {TensorType::ACL_SRC_0, &a}, {TensorType::ACL_SRC_1, &b}, {TensorType::ACL_DST, &c} };
gemm.prepare(prepare_pack);

// Run the operation
ITensorPack run_pack{ {TensorType::ACL_SRC_0, &a}, {TensorType::ACL_SRC_1, &b}, {TensorType::ACL_DST, &c} };
gemm.run(run_pack);
```

Sources: [src/runtime/experimental/low_level/CpuGemmAssemblyDispatch.cpp:76-80](), [src/runtime/experimental/low_level/CpuGemmAssemblyDispatch.cpp:142-149]()

## Performance Considerations

For optimal GEMM performance:

1. Use constant weights when possible to benefit from weight preprocessing
2. Choose appropriate data types for your precision requirements
3. Enable fast_mode for performance-critical applications that can tolerate minor precision differences
4. Consider using fixed_format weights for specific architecture optimizations
5. Batch multiple small GEMM operations when possible to amortize overhead

Sources: [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:492-519](), [src/cpu/operators/internal/CpuGemmAssemblyDispatch.cpp:829-838]()

---

# Page: Specialized Operators

# Specialized Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [REUSE.toml](REUSE.toml)
- [arm_compute/runtime/NEON/functions/NEReorderLayer.h](arm_compute/runtime/NEON/functions/NEReorderLayer.h)
- [docs/user_guide/operator_list.dox](docs/user_guide/operator_list.dox)
- [src/core/NEON/kernels/arm_gemm/gemm_fp16.cpp](src/core/NEON/kernels/arm_gemm/gemm_fp16.cpp)
- [src/cpu/kernels/softmax/generic/sme2/fp32.cpp](src/cpu/kernels/softmax/generic/sme2/fp32.cpp)
- [src/runtime/NEON/functions/NEReorderLayer.cpp](src/runtime/NEON/functions/NEReorderLayer.cpp)

</details>



## Purpose and Scope

This page documents specialized operators in the ARM Compute Library with architecture-specific optimizations. These operators are highly optimized implementations of neural network operations that take advantage of specific ARM architecture features like NEON, SVE, SVE2, and SME2. For general information about standard operators, see [Operators](#4), and for detailed information about GEMM operations, see [GEMM Operations](#4.2).

## Overview of Specialized Operators

Specialized operators in ARM Compute Library are implementations that go beyond basic functionality to provide performance optimizations for specific hardware configurations and common use cases. These operators typically leverage:

1. Architecture-specific instruction sets (NEON, SVE, SVE2, SME2)
2. Data layout optimizations
3. Algorithm specialization for particular data types
4. Compute patterns tuned for ARM processor microarchitectures

```mermaid
flowchart TB
    subgraph "Specialized Operators"
        Softmax["Softmax"]
        Reorder["Reorder Operation"]
        GEMM["GEMM Variants"]
        
        Softmax --> FP32Softmax["FP32 Softmax"]
        Softmax --> FP16Softmax["FP16 Softmax"]
        
        Reorder --> StandardReorder["Standard Reorder"]
        Reorder --> WeightFormatReorder["Weight Format Reorder"]
        
        GEMM --> HybridGEMM["Hybrid GEMM"]
        GEMM --> InterleavedGEMM["Interleaved GEMM"]
    end
    
    subgraph "Architecture Specialization"
        NEON["NEON"]
        SVE["SVE"]
        SVE2["SVE2"]
        SME2["SME2"]
    end
    
    FP32Softmax -.-> NEON
    FP32Softmax -.-> SVE
    FP32Softmax -.-> SVE2
    FP32Softmax -.-> SME2

    FP16Softmax -.-> NEON
    FP16Softmax -.-> SVE 
    FP16Softmax -.-> SVE2

    StandardReorder -.-> NEON
    
    HybridGEMM -.-> NEON
    HybridGEMM -.-> SVE
    HybridGEMM -.-> SVE2
    HybridGEMM -.-> SME2

    InterleavedGEMM -.-> NEON
    InterleavedGEMM -.-> SVE
    InterleavedGEMM -.-> SVE2
    InterleavedGEMM -.-> SME2
```

Sources: [src/cpu/kernels/softmax/generic/sme2/fp32.cpp](), [src/core/NEON/kernels/arm_gemm/gemm_fp16.cpp](), [arm_compute/runtime/NEON/functions/NEReorderLayer.h]()

## Softmax Operator Specialization

Softmax is a key operation in deep learning that transforms a vector of arbitrary real values into a probability distribution. The ARM Compute Library includes highly specialized implementations to optimize performance across different architectures.

### Softmax Algorithm Implementation

The Softmax operation follows this implementation pattern:

1. Find the maximum value in the input tensor
2. Subtract the maximum value from each element and apply the exponential function
3. Sum all the exponential results
4. Divide each exponential result by the sum

```mermaid
flowchart TD
    Input["Input Tensor"] --> FindMax["Find Max Value"]
    FindMax --> RegularizeStep["Regularize: exp(x - max_value)"]
    RegularizeStep --> SumStep["Sum all exponential values"]
    SumStep --> NormalizeStep["Normalize: divide by sum"]
    NormalizeStep --> Output["Output Tensor"]
```

Sources: [src/cpu/kernels/softmax/generic/sme2/fp32.cpp:36-42]()

### SME2-Optimized Softmax Implementation

The SME2 architecture provides powerful vector processing capabilities that can significantly accelerate Softmax computation. The implementation takes advantage of SME2-specific instructions for better performance.

```mermaid
flowchart TD
    Input["Input Tensor"] --> SMEStart["SME Start (smstart)"]
    SMEStart --> InitRegisters["Initialize Constant Registers"]
    InitRegisters --> Process3DLoop["Process 3D Loop Structure"]
    
    subgraph "Main Processing"
        Process3DLoop --> FindMax["Find Max (Vector Operations)"]
        FindMax --> Regularize["Regularize with exp(x-max)*beta"]
        Regularize --> ComputeSum["Compute Sum (Vector Reduction)"]
        ComputeSum --> Normalize["Normalize by Sum"]
    end
    
    Normalize --> SMEStop["SME Stop (smstop)"]
    SMEStop --> Output["Output Tensor"]
```

Key optimizations in the SME2 implementation include:
- Use of SME2 vector instructions for processing multiple elements in parallel
- Efficient register usage to minimize memory operations
- Specialized math routines using polynomial approximations for exp() calculation
- Vectorized reduction operations for finding maximum and computing sums

Sources: [src/cpu/kernels/softmax/generic/sme2/fp32.cpp:42-573]()

## GEMM Specialized Implementations

General Matrix Multiplication (GEMM) is fundamental to many deep learning operations. The ARM Compute Library provides specialized GEMM implementations optimized for different scenarios and architectures.

### GEMM Implementation Selection

The library contains a sophisticated selection mechanism that chooses the optimal GEMM implementation based on:
- Target architecture capabilities (NEON, SVE, SVE2, SME2)
- Matrix dimensions and characteristics
- Data types (FP32, FP16, etc.)
- Memory constraints

```mermaid
flowchart TD
    Request["GEMM Request"] --> Selector["Implementation Selector"]
    
    subgraph "Selection Criteria"
        Arch["Architecture Features"]
        Size["Matrix Dimensions"]
        DataType["Data Types"]
        MemPattern["Memory Access Pattern"]
    end
    
    Selector --> Arch
    Selector --> Size
    Selector --> DataType
    Selector --> MemPattern
    
    subgraph "Implementation Types"
        Hybrid["Hybrid GEMM"]
        Interleaved["Interleaved GEMM"]
        GEMV["GEMV (Matrix-Vector)"]
        FixedFormat["Fixed Format GEMM"]
    end
    
    Selector --> Hybrid
    Selector --> Interleaved
    Selector --> GEMV
    Selector --> FixedFormat
    
    Hybrid --> Execute["Execute Optimal Implementation"]
    Interleaved --> Execute
    GEMV --> Execute
    FixedFormat --> Execute
```

Sources: [src/core/NEON/kernels/arm_gemm/gemm_fp16.cpp:62-217]()

### SME2 GEMM Specializations

For SME2 architecture, the library includes custom GEMM implementations that leverage SME2's vector length capabilities:

1. **GEMV Operations**: Specialized matrix-vector multiplication for when matrix height is 1
   ```
   sme2_gemv_fp16fp32fp16_dot_16VL
   ```

2. **Interleaved Matrix Operations**:
   ```
   sme2_interleaved_nomerge_fp16fp32fp16_mopa_1VLx4VL
   sme2_interleaved_nomerge_fp16fp32fp16_mopa_4VLx1VL
   sme2_interleaved_nomerge_fp16fp32fp16_mopa_2VLx2VL
   ```

These implementations are selected based on matrix dimensions relative to the vector length (VL) of the SME2 architecture.

Sources: [src/core/NEON/kernels/arm_gemm/gemm_fp16.cpp:64-94]()

## Weight Format Reordering

The ARM Compute Library includes specialized operators for reordering tensor data between different weight formats to optimize memory access patterns.

### NEReorderLayer

The `NEReorderLayer` operator transforms tensor data between different weight formats:

```mermaid
flowchart LR
    Input["Input Tensor"] --> NEReorderKernel["NEReorderKernel"]
    NEReorderKernel --> Output["Output Tensor"]
    
    WeightFormat["Weight Format Configuration"]
    Transpose["Transpose Setting"]
    
    WeightFormat --> NEReorderKernel
    Transpose --> NEReorderKernel
```

Key features of the reorder operation:
- Conversion between different weight formats (e.g., `WeightFormat::VL1VL_BL16`, `WeightFormat::VL128_BL16`)
- Optional transposition of data during reordering
- Support for both FP32 to FP32 and FP32 to BFLOAT16 conversions

Sources: [arm_compute/runtime/NEON/functions/NEReorderLayer.h:43-99](), [src/runtime/NEON/functions/NEReorderLayer.cpp:37-66]()

## Specialized Operator Integration

Specialized operators are integrated into the ARM Compute Library's architecture through a structured selection mechanism.

```mermaid
flowchart TD
    OpRequest["Operation Request"] --> Dispatcher["Function Dispatcher"]
    
    subgraph "Selection Logic"
        ArchCheck["Architecture Feature Detection"]
        DataCheck["Data Type & Layout Check"]
        SizeCheck["Tensor Size Analysis"]
        OptiCheck["Optimization Mode Check"]
    end
    
    Dispatcher --> ArchCheck
    Dispatcher --> DataCheck
    Dispatcher --> SizeCheck
    Dispatcher --> OptiCheck
    
    subgraph "Available Implementations"
        Generic["Generic Implementation"]
        Specialized["Specialized Implementation"]
        Fallback["Fallback Implementation"]
    end
    
    ArchCheck --> Specialized
    DataCheck --> Specialized
    SizeCheck --> Specialized
    OptiCheck --> Specialized
    
    Specialized -- "If not applicable" --> Generic
    Generic -- "If not supported" --> Fallback
    
    Specialized --> Execute["Execute Selected Implementation"]
    Generic --> Execute
    Fallback --> Execute
```

The library prioritizes specialized operators when architecture features match and performance estimation suggests benefits. The system falls back to generic implementations when specialized versions aren't applicable.

Sources: [src/core/NEON/kernels/arm_gemm/gemm_fp16.cpp:62-217]()

## Performance Considerations

When using specialized operators, developers should consider:

1. **Architecture compatibility**: Ensure target hardware supports the instruction sets used by specialized operators (NEON, SVE, SVE2, SME2)

2. **Data layout optimization**: Some specialized operators perform better with specific data layouts (NHWC vs NCHW)

3. **Data type selection**: Different specialized implementations exist for different data types (FP32, FP16, BFLOAT16, etc.)

4. **Tensor dimensions**: Many specialized operators have performance characteristics that vary with input dimensions

| Operator | Recommended Data Layout | Optimal Data Types | Architecture Support |
|----------|-------------------------|-------------------|---------------------|
| Softmax  | Any                     | FP32, FP16        | NEON, SVE, SVE2, SME2 |
| GEMM     | Any                     | FP32, FP16, BFLOAT16 | NEON, SVE, SVE2, SME2 |
| Reorder  | NCHW                    | FP32, BFLOAT16    | NEON               |

Sources: [docs/user_guide/operator_list.dox:3014-3036]()

## Summary

Specialized operators in the ARM Compute Library provide architecture-optimized implementations of key neural network operations. They take advantage of specific instruction sets and memory patterns to deliver optimal performance on ARM platforms.

These operators are automatically selected based on hardware capabilities, tensor characteristics, and optimization preferences, enabling developers to achieve maximum performance without manually selecting implementations.

---

# Page: Runtime

# Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arm_compute/runtime/Scheduler.h](arm_compute/runtime/Scheduler.h)
- [src/core/NEON/NEAsymm.h](src/core/NEON/NEAsymm.h)
- [src/runtime/OMP/OMPScheduler.cpp](src/runtime/OMP/OMPScheduler.cpp)

</details>



The Runtime system in the Arm Compute Library provides essential infrastructure for executing computational workloads efficiently across different hardware configurations. It serves as the execution layer between the Core Library's computational kernels and the high-level Graph API, handling crucial aspects such as scheduling, thread management, memory allocation, and tensor lifecycle management.

This document describes the architecture and components of the Runtime system. For information about the Graph API, see [Graph API](#6). For details about specific operators, see [Operators](#4).

## 1. Runtime Architecture Overview

The Runtime system consists of several interrelated components that work together to ensure efficient execution of computational tasks:

```mermaid
flowchart TD
    subgraph "Runtime System"
        Scheduler["Scheduler System"]
        MemMgmt["Memory Management"]
        TensorMgmt["Tensor Management"]
    end
    
    Scheduler --> ST["Single Thread Scheduler"]
    Scheduler --> CPP["C++11 Threads Scheduler"]
    Scheduler --> OMP["OpenMP Scheduler"]
    Scheduler --> Custom["Custom Scheduler"]
    
    MemMgmt --> BlobLifetime["Blob Lifetime Manager"]
    MemMgmt --> OffsetLifetime["Offset Lifetime Manager"]
    MemMgmt --> MemPool["Memory Pool"]
    
    TensorMgmt --> ITensor["ITensor Interface"]
    TensorMgmt --> TensorAllocator["Tensor Allocator"]
    TensorMgmt --> TensorInfo["Tensor Info"]
    
    Core["Core Library Kernels"] --> Scheduler
    Scheduler --> Core
    
    Function["Functions/Operators"] --> Scheduler
    Function --> TensorMgmt
    Function --> MemMgmt
    
    TensorMgmt <--> MemMgmt
```

Sources: [arm_compute/runtime/Scheduler.h:37-89]()

The Runtime system is built around three main subsystems:

1. **Scheduler System**: Orchestrates the execution of workloads across available processing units
2. **Memory Management**: Handles efficient allocation and deallocation of memory resources
3. **Tensor Management**: Manages tensor data structures and their lifecycle

These components work together to provide a foundation for efficient execution of computational workloads on Arm architectures.

## 2. Scheduler System

The Scheduler is a central component of the Runtime system, responsible for distributing computational workloads efficiently across available hardware resources.

### 2.1 Scheduler Types

The Arm Compute Library supports multiple scheduler implementations to accommodate different threading models and platform requirements:

```mermaid
classDiagram
    class IScheduler {
        <<interface>>
        +schedule(ICPPKernel*, Hints&)
        +schedule_op(ICPPKernel*, Hints&, Window&, ITensorPack&)
        +num_threads() int
        +set_num_threads(int)
        +run_workloads(std::vector<Workload>&)
    }
    
    class Scheduler {
        +Type: enum {ST, CPP, OMP, CUSTOM}
        +set(std::shared_ptr<IScheduler>)
        +get() IScheduler&
        +set(Type)
        +get_type() Type
        +is_available(Type) bool
    }
    
    IScheduler <|-- SingleThreadScheduler
    IScheduler <|-- CPPScheduler
    IScheduler <|-- OMPScheduler
    IScheduler <|-- CustomScheduler
    
    Scheduler --> IScheduler : manages
```

Sources: [arm_compute/runtime/Scheduler.h:39-90]()

The library provides four scheduler types:

1. **Single Thread (ST)**: Executes workloads sequentially on a single thread
2. **C++11 Threads (CPP)**: Uses the C++11 threading library for parallel execution
3. **OpenMP (OMP)**: Leverages the OpenMP standard for parallel processing
4. **Custom**: Allows integration of user-defined schedulers for specialized requirements

The scheduler implementation can be selected at runtime based on platform capabilities and application requirements.

### 2.2 OpenMP Scheduler Implementation

The OpenMP scheduler provides an efficient implementation for platforms that support the OpenMP standard:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Scheduler as "OMPScheduler"
    participant OMP as "OpenMP Runtime"
    participant Kernel as "ICPPKernel"
    
    Client->>Scheduler: schedule(kernel, hints)
    Scheduler->>Scheduler: determine workload partitioning
    Scheduler->>Scheduler: calculate thread count
    
    alt Kernel not parallelizable or single thread
        Scheduler->>Kernel: run_op(tensors, window, info)
    else Multi-threaded execution
        Scheduler->>Scheduler: split window into sections
        Scheduler->>OMP: #pragma omp parallel for
        loop For each section
            OMP->>Kernel: run_op(tensors, section_window, thread_info)
        end
    end
    
    Scheduler->>Client: execution complete
```

Sources: [src/runtime/OMP/OMPScheduler.cpp:51-158]()

The OpenMP scheduler implementation:

1. Determines the optimal number of threads based on hardware capabilities and workload characteristics
2. Partitions the computation window into sections based on the kernel's requirements
3. Uses OpenMP directives to distribute sections across available threads
4. Provides thread information to kernels for thread-specific optimizations

The scheduler adapts to different platform configurations, with special handling for Android and other operating systems to optimize thread utilization.

### 2.3 Scheduler Configuration and Usage

The Scheduler class provides a simple interface for configuring and utilizing the scheduler system:

| Method | Description |
|--------|-------------|
| `set(Type t)` | Sets the active scheduler type (ST, CPP, OMP, CUSTOM) |
| `set(std::shared_ptr<IScheduler>)` | Sets a custom scheduler implementation |
| `get()` | Retrieves the active scheduler instance |
| `get_type()` | Returns the type of the active scheduler |
| `is_available(Type t)` | Checks if a specific scheduler type is available |

Sources: [arm_compute/runtime/Scheduler.h:39-90]()

Typical usage involves setting the desired scheduler type at application initialization, then accessing the scheduler through the singleton interface when executing computational tasks.

## 3. Execution Model

The Runtime system follows a specific execution model to process computational workloads efficiently:

```mermaid
flowchart TD
    subgraph "Execution Flow"
        Client["Client Code"] --> |"1. Create"| Function["Function/Operator"]
        Function --> |"2. Configure"| Tensors["Input/Output Tensors"]
        Function --> |"3. Prepare"| Kernels["Computational Kernels"]
        Function --> |"4. Execute via"| Scheduler["Scheduler"]
        Scheduler --> |"5. Dispatch to"| Threads["Thread Pool"]
        Threads --> |"6. Run"| Kernels
        Kernels --> |"7. Process"| Tensors
    end
    
    subgraph "Thread Execution"
        Threads --> Thread1["Thread 1: Window Section"]
        Threads --> Thread2["Thread 2: Window Section"]
        Threads --> ThreadN["Thread N: Window Section"]
        
        Thread1 --> Execute1["Execute Kernel with ThreadInfo"]
        Thread2 --> Execute2["Execute Kernel with ThreadInfo"]
        ThreadN --> ExecuteN["Execute Kernel with ThreadInfo"]
    end
```

Sources: [src/runtime/OMP/OMPScheduler.cpp:70-120](), [arm_compute/runtime/Scheduler.h:39-90]()

Key aspects of the execution model:

1. **Function/Operator Creation**: Clients create function/operator objects that encapsulate specific computational tasks
2. **Kernel Configuration**: Each function configures one or more kernels to perform the required computation
3. **Scheduler Invocation**: The function calls the scheduler to execute its kernels
4. **Window Splitting**: The computation window is divided into sections based on parallelization strategy
5. **Thread Dispatch**: Sections are dispatched to threads in the thread pool
6. **Kernel Execution**: Each thread executes the kernel on its assigned window section
7. **Result Collection**: Results are stored in output tensors

The `Hints` parameter provided to the scheduler allows functions to specify their parallelization preferences, including which dimension to split and the scheduling strategy.

## 4. Memory Management

While details about the memory management system are limited in the provided files, we can outline its key components and responsibilities:

```mermaid
classDiagram
    class IAllocator {
        <<interface>>
        +allocate(size_t, size_t) void*
        +free(void*)
        +pool() MemoryPool*
    }
    
    class MemoryPool {
        +acquire(size_t) void*
        +release(void*)
        +reserve(size_t)
    }
    
    class BlobLifetimeManager {
        +register_blob(Blob&)
        +release(Blob&)
        +map_lifetime(Blob&, Blob&)
    }
    
    class OffsetLifetimeManager {
        +register_group(MemoryGroup&)
        +release_group(MemoryGroup&)
        +map_backing_store(MemoryGroup&)
    }
    
    IAllocator <|-- CPUAllocator
    IAllocator <|-- GPUAllocator
    
    BlobLifetimeManager --> MemoryPool : manages
    OffsetLifetimeManager --> MemoryPool : manages
    
    MemoryPool --> IAllocator : uses
```

The memory management system is responsible for:

1. **Memory Allocation**: Efficiently allocating memory for tensors and internal operations
2. **Memory Reuse**: Identifying opportunities to reuse memory across operations
3. **Lifetime Management**: Managing the lifetime of memory blocks based on tensor usage patterns
4. **Memory Pooling**: Maintaining pools of memory to reduce allocation overhead

This subsystem works closely with the Tensor Management subsystem to ensure efficient memory utilization during computation.

## 5. Tensor Management

The tensor management system handles the creation, configuration, and lifecycle of tensor objects:

```mermaid
classDiagram
    class ITensor {
        <<interface>>
        +info() TensorInfo&
        +buffer() Buffer&
        +allocator() ITensorAllocator*
        +target() Target
    }
    
    class Tensor {
        -TensorInfo _info
        -ITensorAllocator* _allocator
        +allocate()
        +import_memory(void*)
    }
    
    class SubTensor {
        -ITensor* _parent
        -TensorShape _tensor_shape
        -Coordinates _coords
    }
    
    class TensorInfo {
        -TensorShape _tensor_shape
        -Format _format
        -DataType _data_type
        -QuantizationInfo _quantization_info
    }
    
    class ITensorAllocator {
        <<interface>>
        +allocate()
        +free()
        +init(TensorInfo&)
    }
    
    ITensor <|-- Tensor
    ITensor <|-- SubTensor
    Tensor --> TensorInfo
    Tensor --> ITensorAllocator
    SubTensor --> ITensor
    ITensorAllocator --> IAllocator : uses
```

Key components of the tensor management system include:

1. **ITensor Interface**: Provides a unified interface for different tensor implementations
2. **Tensor Class**: Implements the main tensor functionality with memory allocation
3. **SubTensor Class**: Represents a view into a parent tensor without separate memory allocation
4. **TensorInfo**: Holds tensor metadata such as shape, data type, and quantization parameters
5. **TensorAllocator**: Manages memory allocation for tensors using the memory management subsystem

The tensor management system is responsible for:
- Creating and configuring tensors with appropriate metadata
- Allocating memory for tensor data
- Managing tensor views and partial tensors
- Supporting different data layouts and quantization schemes

## 6. Integration with Core Library Components

The Runtime system integrates closely with the Core Library's computational kernels, providing the execution infrastructure required for their operation:

```mermaid
flowchart TD
    subgraph "Core Library"
        NEKernels["NEON Kernels"]
        SVEKernels["SVE Kernels"]
        GPUKernels["OpenCL Kernels"]
        GenericKernels["Generic Kernels"]
    end
    
    subgraph "Runtime System"
        Scheduler
        MemoryManagement
        TensorManagement
    end
    
    subgraph "Functions/Operators"
        ConvolutionFn["Convolution Function"]
        PoolingFn["Pooling Function"]
        ActivationFn["Activation Function"]
    end
    
    Function["Function Base Class"] --> Scheduler : "uses"
    Function --> TensorManagement : "uses"
    
    ConvolutionFn --> Function : "inherits"
    PoolingFn --> Function : "inherits"
    ActivationFn --> Function : "inherits"
    
    ConvolutionFn --> NEKernels : "configures & executes"
    ConvolutionFn --> SVEKernels : "configures & executes"
    ConvolutionFn --> GPUKernels : "configures & executes"
    
    Scheduler --> NEKernels : "schedules execution"
    Scheduler --> SVEKernels : "schedules execution"
    Scheduler --> GPUKernels : "schedules execution"
    
    TensorManagement --> MemoryManagement : "allocates through"
```

Sources: [src/runtime/OMP/OMPScheduler.cpp:70-120](), [arm_compute/runtime/Scheduler.h:39-90]()

The integration between the Runtime system and Core Library components:

1. **Function/Operator Layer**: Provides high-level operations that configure and execute kernels
2. **Kernel Selection**: Functions select appropriate kernels based on hardware capabilities and tensor properties
3. **Scheduler Connection**: Kernels are executed through the scheduler to leverage available parallelism
4. **Memory Coordination**: Tensors are allocated and managed to minimize memory operations

This layered approach allows the library to provide optimized implementations for different hardware configurations while maintaining a consistent API.

## 7. NEON Optimizations in Runtime

The Runtime system leverages NEON vector instructions for efficient data processing, particularly for quantized operations common in neural networks:

```mermaid
flowchart TD
    subgraph "NEON Optimizations"
        Quantization["Quantization Operations"]
        Dequantization["Dequantization Operations"]
        VectorOps["Vector Math Operations"]
    end
    
    Quantization --> QTypes["Quantized Types<br/>qasymm8x8_t<br/>qasymm8x16_t<br/>qasymm8x8_signed_t"]
    
    Quantization --> QFunctions["Quantization Functions<br/>vquantize()<br/>vquantize_signed()<br/>finalize_quantization()"]
    
    Dequantization --> DQFunctions["Dequantization Functions<br/>vdequantize()"]
    
    VectorOps --> NEMath["NEON Math Functions"]
    
    QFunctions --> NEIntrinsics["NEON Intrinsics"]
    DQFunctions --> NEIntrinsics
    NEMath --> NEIntrinsics
    
    NEIntrinsics --> Hardware["ARM NEON Hardware"]
```

Sources: [src/core/NEON/NEAsymm.h:37-764]()

The Runtime system includes specialized NEON-optimized functions for:

1. **Quantization**: Converting floating-point values to fixed-point representations
2. **Dequantization**: Converting fixed-point values back to floating-point
3. **Vector Math**: Optimized mathematical operations on vector data

These optimizations are particularly important for neural network inference, which often operates on quantized data to improve performance. The library provides specialized implementations for different quantization schemes (asymmetric, signed asymmetric, etc.) and data types.

## 8. Practical Usage

Here's how to use the Runtime system in an application:

1. **Initialize the Scheduler**:
   ```cpp
   // Select the OpenMP scheduler
   arm_compute::Scheduler::set(arm_compute::Scheduler::Type::OMP);
   // Set the number of threads
   arm_compute::Scheduler::get().set_num_threads(4);
   ```

2. **Create and Configure Tensors**:
   ```cpp
   // Create input and output tensors
   arm_compute::Tensor input, output;
   
   // Configure tensor properties
   arm_compute::TensorInfo info(shape, arm_compute::Format::F32);
   input.allocator()->init(info);
   output.allocator()->init(info);
   
   // Allocate memory
   input.allocator()->allocate();
   output.allocator()->allocate();
   ```

3. **Create and Configure Functions**:
   ```cpp
   // Create a function (e.g., convolution)
   arm_compute::NEConvolutionLayer conv;
   
   // Configure the function
   conv.configure(&input, &weights, &biases, &output, padding, stride);
   ```

4. **Execute the Function**:
   ```cpp
   // Run the function (internally uses the scheduler)
   conv.run();
   ```

The Runtime system handles all the complexity of scheduling, memory management, and kernel execution behind this simple interface.

## Summary

The Runtime system is a fundamental component of the Arm Compute Library, providing the infrastructure needed to execute computational workloads efficiently on Arm architectures. It consists of three main subsystems:

1. **Scheduler System**: Manages parallel execution across available processing resources
2. **Memory Management**: Handles efficient allocation and reuse of memory
3. **Tensor Management**: Provides abstractions for tensor data structures and their lifecycles

Together, these components enable the library to deliver high-performance implementations of common neural network operations while abstracting away the complexity of hardware-specific optimizations.

---

# Page: Scheduler

# Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arm_compute/runtime/Scheduler.h](arm_compute/runtime/Scheduler.h)
- [src/core/NEON/NEAsymm.h](src/core/NEON/NEAsymm.h)
- [src/runtime/OMP/OMPScheduler.cpp](src/runtime/OMP/OMPScheduler.cpp)

</details>



The Scheduler in Arm Compute Library provides a flexible framework for parallel execution of computational workloads. It manages how operations are distributed across available CPU cores, offering different threading backends to suit various deployment scenarios and platform requirements.

For information about memory management, see [Memory Management](#5.2).

## Overview

The Scheduler system provides a unified interface to different threading backends and handles the parallelization of computational tasks. It is responsible for splitting operations into smaller workloads that can be executed in parallel, and then distributing these workloads among available CPU threads.

```mermaid
flowchart TD
    subgraph "Client Code"
        ClientCode["Application Code"]
    end
    
    subgraph "Scheduler Interface"
        Scheduler["Scheduler\n(Static Singleton)"]
        Scheduler --> IScheduler["IScheduler\n(Interface)"]
    end
    
    subgraph "Scheduler Implementations"
        IScheduler --> ST["SingleThreadScheduler"]
        IScheduler --> CPP["CPPScheduler"]
        IScheduler --> OMP["OMPScheduler"] 
        IScheduler --> CUSTOM["CustomScheduler"]
    end
    
    subgraph "Execution"
        ST --> STExecution["Sequential Execution"]
        CPP --> ThreadPool["C++11 Thread Pool"]
        OMP --> OMPExecution["OpenMP Parallel Regions"]
        CUSTOM --> CustomExecution["User-defined Execution"]
    end
    
    ClientCode -->|"schedule()"| Scheduler
```

Sources: [arm_compute/runtime/Scheduler.h:39-90]()

## Scheduler Types

The Arm Compute Library supports four scheduler types, each designed for different use cases:

| Scheduler Type | Description | Use Case |
|----------------|-------------|----------|
| ST (Single Thread) | Sequential execution with no parallelization | Debugging, single-core devices, or when threading is managed externally |
| CPP | Uses C++11 threads and a thread pool | General-purpose parallel execution with portable C++11 threads |
| OMP | Uses OpenMP for parallel execution | High-performance computing environments with OpenMP support |
| CUSTOM | User-provided implementation | Custom threading models or specialized deployment scenarios |

The scheduler can be configured at runtime, allowing applications to choose the most appropriate threading model for their deployment environment.

```mermaid
classDiagram
    class IScheduler {
        <<interface>>
        +schedule(ICPPKernel*, const Hints&)
        +schedule_op(ICPPKernel*, const Hints&, const Window&, ITensorPack&)
        +num_threads() : unsigned int
        +set_num_threads(unsigned int)
        +schedule_common()
    }
    
    class SingleThreadScheduler {
        +schedule(ICPPKernel*, const Hints&)
        +schedule_op(ICPPKernel*, const Hints&, const Window&, ITensorPack&)
        +num_threads() : unsigned int
        +set_num_threads(unsigned int)
    }
    
    class CPPScheduler {
        -_thread_pool : ThreadPool
        -_num_threads : unsigned int
        +schedule(ICPPKernel*, const Hints&)
        +schedule_op(ICPPKernel*, const Hints&, const Window&, ITensorPack&)
        +num_threads() : unsigned int
        +set_num_threads(unsigned int)
    }
    
    class OMPScheduler {
        -_num_threads : unsigned int
        -_nonlittle_num_cpus : unsigned int
        +schedule(ICPPKernel*, const Hints&)
        +schedule_op(ICPPKernel*, const Hints&, const Window&, ITensorPack&)
        +num_threads() : unsigned int
        +set_num_threads(unsigned int)
    }
    
    IScheduler <|-- SingleThreadScheduler
    IScheduler <|-- CPPScheduler
    IScheduler <|-- OMPScheduler
    IScheduler <|-- CustomScheduler
```

Sources: [arm_compute/runtime/Scheduler.h:43-49](), [src/runtime/OMP/OMPScheduler.cpp:35-54]()

## Scheduler Configuration

The scheduler is designed as a singleton with static methods for configuration and access. This centralizes the scheduling policy across the application.

### Setting the Scheduler Type

```cpp
// Set scheduler to use OpenMP
Scheduler::set(Scheduler::Type::OMP);

// Or use C++11 threads
Scheduler::set(Scheduler::Type::CPP);

// Or set to single-threaded execution
Scheduler::set(Scheduler::Type::ST);
```

### Setting a Custom Scheduler

```cpp
// Create a custom scheduler implementation
auto my_scheduler = std::make_shared<MyCustomScheduler>();

// Set it as the active scheduler
Scheduler::set(my_scheduler);
```

### Thread Count Configuration

The number of threads used by the scheduler can be configured:

```cpp
// Get a reference to the current scheduler
IScheduler &scheduler = Scheduler::get();

// Set the number of threads (0 = use all available cores)
scheduler.set_num_threads(4);
```

Sources: [arm_compute/runtime/Scheduler.h:53-71]()

## Execution Model

The scheduler follows a workload-based execution model where computational tasks are divided into smaller work units that can be processed in parallel.

```mermaid
flowchart TD
    subgraph "Scheduling Process"
        ICPPKernel["ICPPKernel"] --> |"1. Submit"| ScheduleMethod["schedule() or schedule_op()"]
        ScheduleMethod --> |"2. Check parallelizable"| ParallelCheck{{"is_parallelisable()"}}
        
        ParallelCheck -->|"No"| Sequential["Execute sequentially"]
        ParallelCheck -->|"Yes"| SplitWork["3. Split work based on hints"]
        
        SplitWork --> |"4. Create workloads"| Workloads["Workload vector"]
        Workloads --> |"5. Execute"| RunWorkloads["run_workloads()"]
        
        RunWorkloads --> |"OMP"| OMPParallel["#pragma omp parallel for"]
        RunWorkloads --> |"CPP"| ThreadPool["C++ Thread Pool"]
        RunWorkloads --> |"Custom"| UserDefined["User-defined execution"]
    end
    
    subgraph "Thread Execution"
        OMPParallel --> |"Each thread"| ThreadInfo["Create ThreadInfo"]
        ThreadPool --> |"Each thread"| ThreadInfo
        UserDefined --> |"Each thread"| ThreadInfo
        
        ThreadInfo --> |"Execute workload"| RunKernel["kernel->run_op()"]
    end
```

Sources: [src/runtime/OMP/OMPScheduler.cpp:70-121](), [src/runtime/OMP/OMPScheduler.cpp:123-158]()

## OpenMP Scheduler Implementation

The OpenMP scheduler is a good example of how scheduler implementations work in the Arm Compute Library. It uses OpenMP directives to distribute work across threads.

### Thread Management

The OMPScheduler initializes with a default number of threads based on the platform:

```cpp
// On most platforms
_num_threads = omp_get_max_threads()

// On ARM Android
_num_threads = cpu_info().get_cpu_num_excluding_little()
```

This allows for platform-specific optimizations, such as using only the "big" cores in a big.LITTLE CPU configuration on Android devices.

### Work Distribution

When scheduling a kernel for execution, the OMPScheduler:

1. Checks if the kernel is parallelizable
2. Determines the number of iterations needed
3. Considers the kernel's minimum workload size (MWS)
4. Calculates the appropriate number of threads to use
5. Splits the work into windows for parallel execution
6. Creates workloads and distributes them to threads

The actual parallel execution is implemented using OpenMP directives:

```cpp
#pragma omp parallel for firstprivate(info) num_threads(omp_num_threads) default(shared) proc_bind(close) schedule(static, 1)
for (unsigned int wid = 0; wid < amount_of_work; ++wid) {
    const int tid = omp_get_thread_num();
    info.thread_id = tid;
    workloads[wid](info);
}
```

Sources: [src/runtime/OMP/OMPScheduler.cpp:35-68](), [src/runtime/OMP/OMPScheduler.cpp:123-158]()

## Scheduling Hints and Work Division

When scheduling a kernel, hints can be provided to optimize the parallelization strategy:

```mermaid
flowchart TD
    subgraph "Scheduling Process with Hints"
        Kernel["ICPPKernel"] --> |"schedule()"| Scheduler["Scheduler"]
        
        subgraph "Hints"
            SplitDimension["Split Dimension\n(X, Y, Z, or ALL)"]
            Strategy["Strategy\n(STATIC or DYNAMIC)"]
            NumSplits["Number of splits"]
        end
        
        Scheduler --> Window["Window Calculation"]
        SplitDimension --> Window
        Strategy --> Window
        NumSplits --> Window
        
        Window --> |"For each thread"| SplitWindow["Window::split_window()"]
        SplitWindow --> |"Thread-specific window"| RunWindow["kernel->run_op(window)"]
    end
```

The splitting strategy determines how work is divided among threads:

1. **Split Dimension**: Specifies which dimension of the computation window to divide (X, Y, Z, or all dimensions)
2. **Minimum Workload Size (MWS)**: The smallest chunk of work that should be assigned to a thread
3. **Strategy**: Static or dynamic work distribution

Sources: [src/runtime/OMP/OMPScheduler.cpp:76-120]()

## Performance Considerations

### Thread Count Optimization

Setting the optimal number of threads depends on:

1. **Hardware**: Number of physical cores and their capabilities
2. **Workload Size**: Small workloads may not benefit from many threads due to overhead
3. **Power Budget**: More threads can consume more power, which may be a concern for mobile devices

### Platform-Specific Optimizations

The scheduler includes platform-specific optimizations:

- On big.LITTLE ARM architectures (particularly Android), the scheduler can be configured to use only the big cores
- Thread affinity settings (e.g., `proc_bind(close)` in OpenMP) help improve cache locality

### Thread Synchronization

The scheduler handles thread synchronization internally, but users should be aware of:

- Hidden synchronization points when scheduling multiple interdependent operations
- Potential contention when multiple compute functions are executed concurrently

Sources: [src/runtime/OMP/OMPScheduler.cpp:35-49](), [src/runtime/OMP/OMPScheduler.cpp:123-158]()

## Integration with the Rest of the Library

The scheduler is a central component that interacts with many other parts of the Arm Compute Library:

```mermaid
flowchart TD
    subgraph "Library Components"
        Functions["Function Classes"] -->|"Use"| Scheduler["Scheduler"]
        NEFunctions["NEON Functions"] -->|"Use"| Scheduler
        CLFunctions["OpenCL Functions"] -->|"Use (host-side)"| Scheduler
        
        Graph["Graph Framework"] -->|"Schedule nodes"| Scheduler
        
        Scheduler -->|"Schedule"| Kernels["ICPPKernel Implementations"]
        Kernels -->|"Operate on"| Tensors["Tensor Data"]
    end
    
    subgraph "Execution Environment"
        Scheduler -->|"Manage"| Threads["CPU Threads"]
        Threads -->|"Execute"| Kernels
    end
```

## Summary

The Scheduler system in Arm Compute Library provides a flexible threading abstraction that allows operations to be executed efficiently across different platforms and threading models. By supporting various threading backends and allowing runtime configuration, the scheduler enables applications to adapt to different deployment environments while maintaining a consistent API.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filelist.json](filelist.json)
- [src/BUILD.bazel](src/BUILD.bazel)

</details>



This document describes the memory management system within the Arm Compute Library. It covers the allocation strategies, memory pools, lifetime management, and how tensors interact with the memory subsystem. For information on the Tensor interface itself, see [Tensor Interface](#3.3).

## 1. Overview of Memory Management

The Arm Compute Library provides a flexible memory management system that efficiently allocates, tracks, and reclaims memory for tensor operations across both CPU and GPU backends. The system is designed to minimize memory fragmentation and optimize memory reuse in computation pipelines.

```mermaid
flowchart TD
    subgraph "Memory Management Architecture"
        App["Application Code"] --> Tensor["Tensor/TensorAllocator"]
        Tensor --> Allocator["Allocator"]
        
        Allocator --> LifetimeManager["ISimpleLifetimeManager"]
        LifetimeManager --> BlobLM["BlobLifetimeManager"]
        LifetimeManager --> OffsetLM["OffsetLifetimeManager"]
        
        BlobLM --> BlobPool["BlobMemoryPool"]
        OffsetLM --> OffsetPool["OffsetMemoryPool"]
        
        BlobPool --> Memory["Memory"]
        OffsetPool --> Memory
    end
```

Sources:
- [src/runtime/Allocator.cpp]()
- [src/runtime/BlobLifetimeManager.cpp]()
- [src/runtime/BlobMemoryPool.cpp]()
- [src/runtime/OffsetLifetimeManager.cpp]()
- [src/runtime/OffsetMemoryPool.cpp]()
- [src/runtime/Memory.cpp]()

## 2. Core Memory Management Components

### 2.1 Allocator

The `Allocator` class serves as the main entry point for memory management in the library. It coordinates between lifetime managers and memory pools to efficiently allocate and deallocate memory for tensors.

```mermaid
classDiagram
    class Allocator {
        +allocate(IMemoryGroup&, size_t, size_t) bool
        +free(IMemoryGroup&) void
        +finalize() void
        +set_lifetime_manager(std::shared_ptr~ILifetimeManager~) void
        +set_pool_manager(std::shared_ptr~IMemoryPool~) void
    }
    Allocator "1" --> "1" ILifetimeManager : uses
    Allocator "1" --> "1" IMemoryPool : uses
    
    class ILifetimeManager {
        <<interface>>
        +register_group(IMemoryGroup&) void
        +update_blobs_and_mappings() void
        +release(IMemoryGroup&) void
    }
    
    class IMemoryPool {
        <<interface>>
        +acquire(size_t) void*
        +release(void*) void
        +reserve(size_t) bool
    }
    
    ILifetimeManager <|-- BlobLifetimeManager
    ILifetimeManager <|-- OffsetLifetimeManager
    IMemoryPool <|-- BlobMemoryPool
    IMemoryPool <|-- OffsetMemoryPool
```

Sources:
- [src/runtime/Allocator.cpp]()
- [src/runtime/ISimpleLifetimeManager.cpp]()

### 2.2 Lifetime Managers

Lifetime managers track when memory is needed and when it can be recycled. The library provides two primary implementations:

1. **BlobLifetimeManager**: Manages memory as discrete "blobs" or chunks
2. **OffsetLifetimeManager**: Manages memory using offsets within a single contiguous memory space

```mermaid
flowchart LR
    subgraph "Memory Lifetime Management"
        LifetimeManager["ISimpleLifetimeManager"]
        
        LifetimeManager --> Blob["BlobLifetimeManager<br>(Discrete Memory Blocks)"]
        LifetimeManager --> Offset["OffsetLifetimeManager<br>(Offset-Based Memory)"]
        
        Blob --> BlobStrategy["Tracks cross-layer<br>memory requirements"]
        Offset --> OffsetStrategy["Arranges buffers<br>in memory map"]
    end
```

Sources:
- [src/runtime/BlobLifetimeManager.cpp]()
- [src/runtime/OffsetLifetimeManager.cpp]()
- [src/runtime/ISimpleLifetimeManager.cpp]()

### 2.3 Memory Pools

Memory pools provide the actual memory storage mechanisms. The library includes:

1. **BlobMemoryPool**: Allocates separate blocks of memory as needed
2. **OffsetMemoryPool**: Allocates a single contiguous block of memory and manages offsets within it

The memory pools work in tandem with their corresponding lifetime managers to provide efficient memory usage.

```mermaid
flowchart TD
    subgraph "Memory Pool Types"
        Pool["IMemoryPool<br>Interface"]
        
        Pool --> BlobPool["BlobMemoryPool<br>Discrete Allocations"]
        Pool --> OffsetPool["OffsetMemoryPool<br>Single Memory Block"]
        
        BlobPool --> BlobAlloc["malloc/free<br>For Each Tensor"]
        OffsetPool --> OffsetAlloc["Single malloc<br>+Offset Management"]
    end
```

Sources:
- [src/runtime/BlobMemoryPool.cpp]()
- [src/runtime/OffsetMemoryPool.cpp]()
- [src/runtime/Memory.cpp]()

## 3. Tensor Memory Management

### 3.1 TensorAllocator

The `TensorAllocator` class handles memory allocation specifically for tensors. It interfaces with the `Allocator` to request and release memory.

```mermaid
classDiagram
    class ITensorAllocator {
        <<interface>>
        +allocate() void
        +init(TensorInfo&, arm_compute::QuantizationInfo) void
        +free() void
    }
    
    class TensorAllocator {
        -_allocator: IAllocator*
        -_associated_memory_group: IMemoryGroup*
        -_memory: void*
        +allocate() void
        +import_memory(void*) void
        +free() void
    }
    
    ITensorAllocator <|-- TensorAllocator
    TensorAllocator --> Allocator : uses
    
    class Tensor {
        -_allocator: ITensorAllocator
        -_info: TensorInfo
        +allocator() ITensorAllocator&
        +info() TensorInfo&
    }
    
    Tensor --> TensorAllocator : has
```

Sources:
- [src/runtime/ITensorAllocator.cpp]()
- [src/runtime/TensorAllocator.cpp]()
- [src/runtime/Tensor.cpp]()

### 3.2 Memory Allocation Strategies

The library employs different allocation strategies depending on the computational requirements:

1. **On-first-use**: Memory is allocated when a tensor is first accessed
2. **Pre-allocated**: Memory is allocated before execution begins
3. **On-demand**: Memory is allocated and deallocated during execution to minimize peak memory usage

```mermaid
flowchart LR
    subgraph "Memory Allocation Strategies"
        Strategy1["On-First-Use<br>(Default)"]
        Strategy2["Pre-Allocated<br>(Managed by LifetimeManager)"]
        Strategy3["On-Demand<br>(Dynamic)"]
        
        Strategy1 --> Use1["Allocate at first tensor use"]
        Strategy2 --> Use2["Pre-allocate all memory"]
        Strategy3 --> Use3["Dynamically manage<br>during execution"]
    end
```

Sources:
- [src/runtime/TensorAllocator.cpp]()
- [src/runtime/MemoryManagerOnDemand.cpp]()

### 3.3 SubTensor Memory Management

`SubTensor` allows for referencing a portion of a parent tensor without additional memory allocation. It uses offset calculations to access the correct memory region within the parent tensor.

```mermaid
flowchart TD
    subgraph "SubTensor Memory Relationship"
        Parent["Parent Tensor<br>Memory Block"] --> Child1["SubTensor 1<br>References Region A"]
        Parent --> Child2["SubTensor 2<br>References Region B"]
        Parent --> Child3["SubTensor 3<br>References Region C"]
        
        Child1 -.-> ParentMem["Single Memory Allocation<br>Shared by SubTensors"]
        Child2 -.-> ParentMem
        Child3 -.-> ParentMem
    end
```

Sources:
- [src/runtime/SubTensor.cpp]()
- [src/core/SubTensorInfo.cpp]()

## 4. CPU vs GPU Memory Management

The library provides specialized memory management for both CPU and GPU backends.

### 4.1 CPU Memory Management

For CPU targets, the standard memory management system described above is used, with memory typically allocated using standard C++ allocation functions or platform-specific optimized allocators.

```mermaid
flowchart TD
    subgraph "CPU Memory Allocation"
        TensorCPU["CPU Tensor"] --> AllocatorCPU["TensorAllocator"]
        AllocatorCPU --> PoolCPU["Memory Pool"]
        PoolCPU --> Malloc["malloc/free<br>or Platform Allocator"]
    end
```

Sources:
- [src/runtime/Tensor.cpp]()
- [src/runtime/Memory.cpp]()

### 4.2 GPU (OpenCL) Memory Management

For GPU targets, memory is managed using OpenCL buffer objects, with specialized allocators for handling device memory.

```mermaid
flowchart TD
    subgraph "GPU Memory Allocation"
        TensorGPU["CL Tensor"] --> AllocatorGPU["CLTensorAllocator"]
        AllocatorGPU --> CLBuffer["CLBufferAllocator"]
        CLBuffer --> OpenCL["OpenCL Buffer Objects<br>cl_mem"]
    end
```

Sources:
- [src/runtime/CL/CLTensorAllocator.cpp]()
- [src/runtime/CL/CLBufferAllocator.cpp]()
- [src/runtime/CL/CLMemory.cpp]()
- [src/runtime/CL/CLMemoryRegion.cpp]()

### 4.3 Memory Transfer Between CPU and GPU

The library provides mechanisms to transfer memory between CPU and GPU domains, handling the synchronization and mapping of buffers.

```mermaid
flowchart LR
    subgraph "CPU-GPU Memory Transfer"
        CPU["CPU Memory"] <-->|"map/unmap"| GPU["GPU Memory"]
        CPU -->|"copy"| GPU
        GPU -->|"copy"| CPU
    end
```

Sources:
- [src/runtime/CL/CLTensor.cpp]()
- [src/runtime/CL/CLMemory.cpp]()

## 5. Memory Optimization Techniques

### 5.1 Memory Groups

Memory groups allow tensors to share memory if their lifetimes don't overlap, reducing the total memory needed for a computation graph.

```mermaid
flowchart TD
    subgraph "Memory Group Optimization"
        Tensor1["Tensor A<br>(Used in Step 1-2)"] --> Group["Memory Group"]
        Tensor2["Tensor B<br>(Used in Step 3-4)"] --> Group
        Tensor3["Tensor C<br>(Used in Step 5-6)"] --> Group
        
        Group --> Allocator
        Allocator --> Pool["May reuse same memory<br>for non-overlapping tensors"]
    end
```

Sources:
- [src/runtime/Allocator.cpp]()
- [src/runtime/MemoryManagerOnDemand.cpp]()

### 5.2 Memory Mapping

For operations involving both CPU and GPU, the library uses memory mapping techniques to avoid unnecessary copies when possible.

```mermaid
flowchart TD
    subgraph "Memory Mapping"
        CLMem["CL Memory Buffer"] --> Map["Map to Host Memory"]
        Map --> CPUOp["CPU Operation"]
        CPUOp --> Unmap["Unmap from Host"]
        Unmap --> CLMem
    end
```

Sources:
- [src/runtime/CL/CLMemory.cpp]()
- [src/runtime/CL/CLBufferAllocator.cpp]()

### 5.3 Memory Alignment

The library ensures proper memory alignment for optimal performance, especially important for SIMD operations on CPU and memory access patterns on GPU.

| Platform | Default Alignment | Purpose |
|----------|------------------|---------|
| CPU (NEON) | 16 bytes | Align for 128-bit SIMD operations |
| CPU (SVE) | 16+ bytes | Align for vector length multiples |
| GPU | 128+ bytes | Optimal memory access patterns |

Sources:
- [src/runtime/Memory.cpp]()
- [src/runtime/TensorAllocator.cpp]()

## 6. Using the Memory Management System

### 6.1 Basic Memory Allocation

For basic use cases, tensor memory is automatically managed:

```cpp
// Create and manage tensor memory automatically
Tensor tensor;
tensor.allocator()->init(TensorInfo(shape, Format::F32));
tensor.allocator()->allocate();

// Use tensor...

// Free memory when done
tensor.allocator()->free();
```

### 6.2 Using Advanced Memory Management

For more complex scenarios, custom allocators and memory groups can be used:

```cpp
// Create memory group and allocator
auto lifetime_mgr = std::make_shared<BlobLifetimeManager>();
auto pool_mgr = std::make_shared<BlobMemoryPool>();
Allocator allocator;
allocator.set_lifetime_manager(std::move(lifetime_mgr));
allocator.set_pool_manager(std::move(pool_mgr));
MemoryGroup memory_group(allocator);

// Create tensors that share memory when possible
Tensor tensor1, tensor2;
tensor1.allocator()->init(TensorInfo(shape1, Format::F32));
tensor2.allocator()->init(TensorInfo(shape2, Format::F32));

memory_group.manage(&tensor1);
memory_group.manage(&tensor2);

// Finalize allocations
memory_group.finalize();
```

Sources:
- [src/runtime/Allocator.cpp]()
- [src/runtime/BlobLifetimeManager.cpp]()
- [src/runtime/BlobMemoryPool.cpp]()

## 7. Common Memory Management Patterns

### 7.1 Cross-Layer Memory Optimization

In neural network execution, the memory system can identify opportunities to reuse memory across layers.

```mermaid
flowchart LR
    subgraph "Memory Reuse Across Layers"
        Layer1["Conv Layer"] --> Tensor1["Output Tensor"]
        Tensor1 --> Layer2["ReLU Layer"]
        Layer2 --> Tensor2["Output Tensor"]
        Tensor2 --> Layer3["Pool Layer"]
        
        Tensor1 -.- Reuse["Memory can be<br>reused when<br>no longer needed"]
        Tensor2 -.- Reuse
    end
```

Sources:
- [src/runtime/MemoryManagerOnDemand.cpp]()
- [src/runtime/BlobLifetimeManager.cpp]()

### 7.2 In-Place Operations

Some operations can be performed in-place, modifying the input tensor directly rather than allocating a new output tensor.

```mermaid
flowchart LR
    subgraph "In-Place Operation"
        Tensor["Input Tensor"] --> Op["In-Place Operation<br>(e.g., Activation)"]
        Op --> Tensor
    end
    
    subgraph "Standard Operation"
        InputT["Input Tensor"] --> StdOp["Standard Operation"]
        StdOp --> OutputT["Output Tensor<br>(New Allocation)"]
    end
```

Sources:
- [src/runtime/OperatorTensor.cpp]()

## 8. Summary

The Arm Compute Library's memory management system provides a flexible and efficient framework for handling tensor memory across different backends. Key components include:

1. **Allocator**: Central component coordinating memory management
2. **Lifetime Managers**: Track memory usage over time
3. **Memory Pools**: Provide the actual memory storage
4. **TensorAllocator**: Specialized for tensor memory management
5. **Memory Optimizations**: Sharing, reuse, and alignment for efficiency

This system enables efficient execution of compute-intensive workloads while minimizing memory footprint.

Sources:
- [src/runtime/Allocator.cpp]()
- [src/runtime/Memory.cpp]()
- [src/runtime/TensorAllocator.cpp]()

---

# Page: Graph API

# Graph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filelist.json](filelist.json)
- [src/BUILD.bazel](src/BUILD.bazel)

</details>



## Purpose and Scope

The Graph API provides a high-level interface for building and executing computational graphs in the Arm Compute Library. It simplifies the process of constructing neural networks by offering a declarative approach that abstracts away the complexities of memory management, operation sequencing, and backend-specific optimizations. For lower-level control over individual operations, see the [Core Library Components](#3).

## Overview

The Graph API sits on top of the core computational kernels and runtime components, providing a frontend for users to build and execute neural network graphs efficiently. It consists of components for graph construction, optimization, and execution across different hardware backends.

```mermaid
graph TD
    Client["Client Application"] -->|"Creates"| Graph["Graph API"]
    
    subgraph "Graph API Components"
        Graph -->|"Contains"| Nodes["Layer Nodes"]
        Graph -->|"Uses"| GraphBuilder["Graph Builder"]
        Graph -->|"Managed by"| GraphManager["Graph Manager"]
        Graph -->|"Optimized by"| PassManager["Pass Manager"]
        
        PassManager -->|"Applies"| Mutators["Graph Mutators"]
        
        GraphManager -->|"Creates"| Workloads["Workload"]
        Workloads -->|"Scheduled on"| Backend["Backend"]
    end
    
    Backend -->|"Validates with"| Validator["Node Validator"]
    Backend -->|"Creates functions via"| FunctionFactory["Function Factory"]
    Backend -->|"Executes on"| Runtime["ACL Runtime"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Graph,GraphBuilder,GraphManager,PassManager,Mutators,Workloads,Backend component;
```

Sources: [src/BUILD.bazel:23-105](), [src/graph/Graph.cpp](), [src/graph/GraphManager.cpp](), [src/graph/GraphBuilder.cpp](), [src/graph/PassManager.cpp]()

## Core Components

The Graph API consists of several key components that work together to provide the functionality for building and executing neural network graphs.

### Graph

The `Graph` class is the central component that represents a computational graph. It contains a collection of nodes representing operations and the connections between them.

```mermaid
classDiagram
    class Graph {
        -std::vector~INode*~ _nodes
        -GraphContext _ctx
        -std::unique_ptr~PassManager~ _pass_manager
        +add_node(INode*)
        +add_connection(INode*, INode*)
        +finalize()
        +run()
    }
    
    class INode {
        <<interface>>
        +type()
        +forward_descriptors()
        +backward_descriptors()
    }
    
    class GraphContext {
        -Target _target
        -Configuration _config
    }
    
    class GraphManager {
        +execute_graph(Graph&)
        +configure_graph(Graph&)
    }
    
    Graph --> INode : contains
    Graph --> GraphContext : has
    Graph --> GraphManager : uses
```

Sources: [src/graph/Graph.cpp](), [src/graph/INode.cpp](), [src/graph/GraphContext.cpp](), [src/graph/GraphManager.cpp]()

### GraphBuilder

The `GraphBuilder` provides a simplified interface for constructing graphs by adding nodes and connections. It abstracts away the complexity of creating and connecting individual nodes.

```mermaid
flowchart TD
    Client["Client Code"] -->|"Uses"| Builder["GraphBuilder"]
    Builder -->|"Creates"| Graph["Graph"]
    
    subgraph "Node Creation Methods"
        Builder -->|"Creates"| Conv["add_convolution_layer()"]
        Builder -->|"Creates"| Pool["add_pooling_layer()"]
        Builder -->|"Creates"| Act["add_activation_layer()"]
        Builder -->|"Creates"| FC["add_fully_connected_layer()"]
        Builder -->|"Creates"| More["...other layers"]
    end
    
    Conv --> Graph
    Pool --> Graph
    Act --> Graph
    FC --> Graph
    More --> Graph
```

Sources: [src/graph/GraphBuilder.cpp]()

### Nodes

Nodes represent operations in the graph. Each node type corresponds to a specific neural network operation, such as convolution, pooling, or activation.

```mermaid
classDiagram
    class INode {
        <<interface>>
        +type()
        +forward_descriptors()
        +backward_descriptors()
    }
    
    INode <|-- ActivationLayerNode
    INode <|-- ConvolutionLayerNode
    INode <|-- PoolingLayerNode
    INode <|-- FullyConnectedLayerNode
    INode <|-- SoftmaxLayerNode
    INode <|-- BatchNormalizationLayerNode
    INode <|-- EltwiseLayerNode
    INode <|-- InputNode
    INode <|-- OutputNode
```

Sources: [src/graph/INode.cpp](), [src/graph/nodes/ActivationLayerNode.cpp](), [src/graph/nodes/ConvolutionLayerNode.cpp](), [src/graph/nodes/PoolingLayerNode.cpp]()

### Pass Manager

The `PassManager` handles optimization passes on the graph, such as node fusion, in-place operations, and execution method selection.

```mermaid
flowchart TD
    Graph["Graph"] -->|"Submits to"| PassManager["PassManager"]
    
    subgraph "Optimization Passes"
        PassManager -->|"Applies"| Fusion["NodeFusionMutator"]
        PassManager -->|"Applies"| InPlace["InPlaceOperationMutator"]
        PassManager -->|"Applies"| ExecMethod["NodeExecutionMethodMutator"]
        PassManager -->|"Applies"| GroupedConv["GroupedConvolutionMutator"]
        PassManager -->|"Applies"| Other["Other Mutators..."]
    end
    
    Fusion -->|"Optimizes"| OptGraph["Optimized Graph"]
    InPlace -->|"Optimizes"| OptGraph
    ExecMethod -->|"Optimizes"| OptGraph
    GroupedConv -->|"Optimizes"| OptGraph
    Other -->|"Optimizes"| OptGraph
```

Sources: [src/graph/PassManager.cpp](), [src/graph/mutators/NodeFusionMutator.cpp](), [src/graph/mutators/InPlaceOperationMutator.cpp](), [src/graph/mutators/NodeExecutionMethodMutator.cpp]()

### Backend and Execution

The Graph API supports different backends, with the NEON backend for CPU execution being the primary focus in the provided code. The backend handles validation and execution of the graph on the specific hardware.

```mermaid
flowchart TD
    Graph["Graph"] -->|"Executed by"| GraphManager["GraphManager"]
    GraphManager -->|"Creates"| Workload["Workload"]
    
    subgraph "Backend"
        Workload -->|"Configures"| NEDeviceBackend["NEDeviceBackend"]
        NEDeviceBackend -->|"Uses"| NENodeValidator["NENodeValidator"]
        NEDeviceBackend -->|"Uses"| NEFunctionFactory["NEFunctionFactory"]
    end
    
    NEFunctionFactory -->|"Creates"| Functions["Functions"]
    Functions -->|"Execute on"| Runtime["ACL Runtime"]
```

Sources: [src/graph/GraphManager.cpp](), [src/graph/Workload.cpp](), [src/graph/backends/NEON/NEDeviceBackend.cpp](), [src/graph/backends/NEON/NENodeValidator.cpp](), [src/graph/backends/NEON/NEFunctionFactory.cpp]()

## Using the Graph API

### Basic Graph Construction

Here's an example of how the Graph API is used to construct a simple neural network graph:

```mermaid
flowchart LR
    Input["Input"] --> Conv["Convolution\nLayer"] --> Act["Activation\nLayer"] --> Pool["Pooling\nLayer"] --> FC["Fully Connected\nLayer"] --> Softmax["Softmax\nLayer"] --> Output["Output"]
```

This kind of network can be built using the GraphBuilder as follows:

```cpp
// Create graph context and graph
GraphContext ctx;
Graph graph(ctx);

// Create graph builder
GraphBuilder builder(graph);

// Add input node
auto input = builder.add_input_node(TensorDescriptor(TensorShape(28, 28, 1), DataType::F32));

// Build network
auto conv   = builder.add_convolution_layer(input, 32, Size2D(5, 5), PadStrideInfo(1, 1, 2, 2));
auto act1   = builder.add_activation_layer(conv, ActivationLayerInfo(ActivationLayerInfo::ActivationFunction::RELU));
auto pool   = builder.add_pooling_layer(act1, PoolingLayerInfo(PoolingType::MAX, Size2D(2, 2), PadStrideInfo(2, 2, 0, 0)));
auto fc     = builder.add_fully_connected_layer(pool, 10);
auto softmax = builder.add_softmax_layer(fc);
auto output = builder.add_output_layer(softmax);

// Finalize graph
graph.finalize();
```

Sources: [src/graph/GraphBuilder.cpp]()

### Execution Flow

Once a graph is constructed, it goes through several stages before execution:

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Graph as Graph
    participant PassManager as PassManager
    participant GraphManager as GraphManager
    participant Backend as Backend
    participant Runtime as Runtime
    
    Client->>Graph: finalize()
    Graph->>PassManager: run_passes()
    PassManager-->>Graph: optimized graph
    Client->>Graph: run()
    Graph->>GraphManager: execute_graph()
    GraphManager->>GraphManager: prepare_workload()
    GraphManager->>Backend: configure_node()
    Backend->>Backend: validate_node()
    Backend->>Runtime: create_function()
    GraphManager->>Runtime: execute_workload()
    Runtime-->>GraphManager: execution results
    GraphManager-->>Graph: results
    Graph-->>Client: output tensors
```

Sources: [src/graph/Graph.cpp](), [src/graph/GraphManager.cpp](), [src/graph/detail/ExecutionHelpers.cpp]()

## Graph Optimization

The Graph API includes several optimizations to improve performance:

### Node Fusion

Combines multiple nodes into a single, more efficient operation when possible.

```mermaid
flowchart LR
    subgraph "Before Fusion"
        Conv1["Convolution"] --> BN1["Batch\nNormalization"] --> Act1["Activation"]
    end
    
    Arrow["⟹"]
    
    subgraph "After Fusion"
        FusedNode["Fused Convolution\n+ Batch Normalization\n+ Activation"]
    end
```

Sources: [src/graph/mutators/NodeFusionMutator.cpp]()

### In-Place Operations

Modifies tensors in-place to reduce memory usage when possible.

```mermaid
flowchart LR
    subgraph "Before Optimization"
        A["Tensor A"] --> Op1["Operation"] --> B["Tensor B"] --> Op2["In-place\nOperation"] --> C["Tensor C"]
    end
    
    Arrow["⟹"]
    
    subgraph "After Optimization"
        A2["Tensor A"] --> Op1_2["Operation"] --> B2["Tensor B"] --> Op2_2["In-place\nOperation"]
        Op2_2 -.-> B2
    end
```

Sources: [src/graph/mutators/InPlaceOperationMutator.cpp]()

### Memory Management

The Graph API implements memory optimizations through tensor handle allocators and cross-layer memory management.

```mermaid
flowchart TD
    Graph["Graph"] --> MemoryManager["Cross-Layer\nMemory Manager"]
    MemoryManager --> TensorHandles["Tensor Handles"]
    TensorHandles --> Allocators["Allocators"]
    
    subgraph "Memory Optimizations"
        Allocators --> Pool["Memory Pool"]
        Allocators --> Reuse["Tensor Reuse"]
        Allocators --> Overlap["Memory Overlap"]
    end
```

Sources: [src/graph/detail/CrossLayerMemoryManagerHelpers.cpp]()

## Graph Visualization

The Graph API includes a DotGraphPrinter for visualizing the constructed graph, which can be useful for debugging and understanding complex networks.

```mermaid
flowchart LR
    Graph["Graph"] --> DotGraphPrinter["DotGraphPrinter"]
    DotGraphPrinter --> DotFile["DOT File"]
    DotFile --> Graphviz["Graphviz"]
    Graphviz --> Visualization["Graph Visualization"]
```

Sources: [src/graph/printers/DotGraphPrinter.cpp]()

## Backend Support

The Graph API primarily supports the NEON backend for CPU execution in the provided codebase, but is designed to be extensible to other backends.

```mermaid
flowchart TD
    Graph["Graph API"] --> BackendRegistry["Backend Registry"]
    
    BackendRegistry --> NEDeviceBackend["NEON Device Backend"]
    
    NEDeviceBackend --> NEFunctionFactory["NEON Function Factory"]
    NEDeviceBackend --> NENodeValidator["NEON Node Validator"]
    NEDeviceBackend --> NETensorHandle["NEON Tensor Handle"]
    
    NEFunctionFactory --> NEFunctions["NEON Functions"]
    NEFunctions --> Runtime["ACL Runtime"]
```

Sources: [src/graph/backends/BackendRegistry.cpp](), [src/graph/backends/NEON/NEDeviceBackend.cpp](), [src/graph/backends/NEON/NEFunctionFactory.cpp](), [src/graph/backends/NEON/NENodeValidator.cpp]()

## Supported Layer Types

The Graph API supports a wide range of neural network layer types:

| Layer Type | Description | Node Class |
|------------|-------------|------------|
| Input | Input to the network | InputNode |
| Output | Output from the network | OutputNode |
| Convolution | Convolutional layer | ConvolutionLayerNode |
| Depthwise Convolution | Depthwise separable convolution | DepthwiseConvolutionLayerNode |
| Pooling | Max or average pooling | PoolingLayerNode |
| Activation | Activation functions like ReLU | ActivationLayerNode |
| Fully Connected | Dense/fully connected layer | FullyConnectedLayerNode |
| Softmax | Softmax normalization | SoftmaxLayerNode |
| Batch Normalization | Batch normalization | BatchNormalizationLayerNode |
| Concatenate | Tensor concatenation | ConcatenateLayerNode |
| Elementwise | Element-wise operations | EltwiseLayerNode |
| Normalization | Local response normalization | NormalizationLayerNode |
| Reshape | Tensor reshaping | ReshapeLayerNode |
| ... | And many more | ... |

Sources: [src/graph/nodes/]() directory with various node implementations

## Integration with the Arm Compute Library

The Graph API integrates with the broader Arm Compute Library ecosystem:

```mermaid
flowchart TD
    subgraph "Application"
        Client["Client Application"]
    end
    
    Client -->|"High-level API"| GraphAPI["Graph API"]
    Client -->|"Low-level API"| DirectAPI["Direct C++ API"]
    
    subgraph "Arm Compute Library"
        GraphAPI --> Runtime["Runtime"]
        DirectAPI --> Runtime
        Runtime --> Core["Core Kernels"]
    end
    
    subgraph "Hardware"
        Core --> CPU["CPU (NEON/SVE)"]
        Core --> GPU["GPU (OpenCL)"]
    end
```

The Graph API builds on top of the runtime and core components, offering a higher level of abstraction for neural network construction and execution.

Sources: [src/graph/Graph.cpp](), [src/graph/GraphManager.cpp](), [src/graph/backends/NEON/NEFunctionFactory.cpp]()

---

# Page: Using the Library

# Using the Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/neon_sgemm.cpp](examples/neon_sgemm.cpp)
- [utils/GraphUtils.cpp](utils/GraphUtils.cpp)

</details>



This document provides a comprehensive guide on how to integrate and use the Arm Compute Library (ACL) in your applications. It focuses on the general usage patterns, API interfaces, and best practices for working with the library. For specific topics like building the library, see [Building the Library](#2), or for examples, see [Examples](#7.1).

## Integration Approaches

The Arm Compute Library offers multiple integration approaches to accommodate different application requirements and development styles.

```mermaid
flowchart LR
    subgraph "Application Code"
        AppCode["User Application"]
    end

    subgraph "Integration Methods"
        DirectAPI["Direct C++ API"]
        GraphAPI["Graph API"]
        CAPI["C API"]
    end

    subgraph "ACL Implementation"
        Core["Core Library"]
        Runtime["Runtime Layer"]
    end

    AppCode --> DirectAPI
    AppCode --> GraphAPI
    AppCode --> CAPI
    
    DirectAPI --> Core
    GraphAPI --> Runtime --> Core
    CAPI --> Core
```

Sources: [examples/neon_sgemm.cpp:24-27]()

### Direct C++ API

The Direct C++ API provides low-level access to individual operators and functions, offering fine-grained control over execution. This approach is recommended when:

- You need precise control over each operation
- Your application has a fixed computation structure
- You want to minimize overhead between operations

### Graph API

The Graph API offers a higher-level abstraction for building neural network graphs that can be optimized and executed as a whole. This approach is best when:

- You're implementing a neural network model
- You want automatic optimization of the execution flow
- Your application benefits from fused operations

### C API

The C API provides language interoperability, allowing integration with applications written in languages other than C++.

## Basic Usage Pattern

When using the Arm Compute Library, most applications follow this basic pattern:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Tensor as "Tensor Management"
    participant Function as "Function/Kernel"
    participant Scheduler as "Scheduler"
    
    App->>Tensor: 1. Initialize tensors
    App->>Tensor: 2. Allocate memory
    App->>Tensor: 3. Fill input tensors
    App->>Function: 4. Configure function
    App->>Function: 5. Run function
    Function->>Scheduler: 6. Schedule workloads
    Scheduler-->>Function: 7. Execute workloads
    Function-->>Tensor: 8. Write results
    Tensor-->>App: 9. Access output data
```

Sources: [examples/neon_sgemm.cpp:193-278]()

## Working with Tensors

Tensors are the primary data structures in ACL. They represent multidimensional arrays of data on which operations are performed.

### Tensor Initialization

To initialize a tensor, you need to:
1. Define a `TensorInfo` structure with the desired shape and data type
2. Initialize the allocator with this information
3. Allocate memory for the tensor

```
// Initialize tensor with specific shape
TensorInfo info(TensorShape(width, height), 1, DataType::F32);
tensor.allocator()->init(info);
tensor.allocator()->allocate();
```

Sources: [examples/neon_sgemm.cpp:184-190](), [utils/GraphUtils.cpp:196-201]()

### Memory Management

Tensors use an allocator-based memory management system:

```mermaid
flowchart TD
    subgraph "Tensor Memory Management"
        TensorAlloc["TensorAllocator"]
        MemMgmt["Memory Management System"]
        Tensor["Tensor"]
    end
    
    Tensor -->|"uses"| TensorAlloc
    TensorAlloc -->|"allocate()"| MemMgmt
    TensorAlloc -->|"free()"| MemMgmt
    MemMgmt -->|"manage"| Memory["Memory Blocks"]
```

Sources: [examples/neon_sgemm.cpp:227-234]()

Key memory management operations:
- `tensor.allocator()->init(info)` - Initialize tensor with shape information
- `tensor.allocator()->allocate()` - Allocate memory
- Deallocation typically happens automatically when tensors go out of scope

## Configuring and Running Functions

Functions in ACL represent operations that can be performed on tensors. The basic pattern for using them is:

1. Create a function instance
2. Configure it with input/output tensors and parameters
3. Run the function

For example, to configure and run a GEMM operation:

```
// Create and configure function
NEGEMM gemm;
GEMMInfo gemm_info = {false, false, is_constant_b_c};
gemm.configure(&src0, &src1, &src2, &dst, alpha, beta, gemm_info);

// Run the function
gemm.run();
```

Sources: [examples/neon_sgemm.cpp:213-214](), [examples/neon_sgemm.cpp:270]()

## Multithreading Configuration

ACL provides built-in multithreading support through its scheduler system. You can configure the number of threads:

```
// Set number of threads (0 = use all available cores)
Scheduler::get().set_num_threads(num_threads);
```

Sources: [examples/neon_sgemm.cpp:260]()

## Data Input/Output Methods

The library provides several ways to load and save data:

### NPY File Loading

For working with NumPy array files (.npy):

```
// Load from NPY file
NPYLoader loader;
loader.open(filename);
loader.fill_tensor(tensor);

// Save to NPY file
save_to_npy(tensor, output_filename, is_fortran);
```

Sources: [examples/neon_sgemm.cpp:154-164](), [examples/neon_sgemm.cpp:274-277](), [utils/GraphUtils.cpp:785-801]()

### Random Data Generation

For testing or benchmarking:

```
// Fill tensor with random data
fill_random_tensor(tensor, min_value, max_value);
```

Sources: [examples/neon_sgemm.cpp:252-257](), [utils/GraphUtils.cpp:674-783]()

### Image Loading

For computer vision applications:

```
// Load image into tensor
ImageLoader loader;
loader.open(filename);
loader.fill_planar_tensor(tensor, bgr_format);
```

Sources: [utils/GraphUtils.cpp:264-313]()

## Graph API Usage

When using the Graph API for neural networks, the workflow differs slightly:

```mermaid
flowchart TD
    subgraph "Graph API Usage"
        Create["Create Graph"]
        Add["Add Layers/Nodes"]
        Connect["Connect Nodes"]
        Finalize["Finalize Graph"]
        Run["Run Graph"]
    end
    
    Create --> Add
    Add --> Connect
    Connect --> Finalize
    Finalize --> Run
    
    subgraph "Node Types"
        InputLayer["InputLayer"]
        ConvLayer["ConvolutionLayer"]
        PoolLayer["PoolingLayer"]
        ActivLayer["ActivationLayer"]
        FCLayer["FullyConnectedLayer"]
        OutputLayer["OutputLayer"]
    end
    
    Add --> InputLayer
    Add --> ConvLayer
    Add --> PoolLayer
    Add --> ActivLayer
    Add --> FCLayer
    Add --> OutputLayer
```

Sources: [utils/GraphUtils.cpp:25-31]()

## Best Practices

### Performance Optimization

1. **Data Layout**
   - Choose appropriate data layouts (NCHW vs. NHWC) based on your target hardware
   - NHWC is typically better for NEON implementations

2. **Memory Management**
   - Reuse tensors when possible to minimize allocations
   - Consider using the memory manager system for complex applications

3. **Function Selection**
   - Select appropriate function implementations based on your target hardware
   - Use the NEFunctions for Arm CPU with NEON
   - Use CLFunctions for Mali GPU with OpenCL

4. **Batch Processing**
   - Process data in batches when possible to amortize overhead

5. **Input Data Preprocessing**
   - Use the provided preprocessors for common tasks (e.g., image normalization)

Sources: [utils/GraphUtils.cpp:68-143]()

### Typical Use Cases

#### Neural Network Inference

```mermaid
flowchart LR
    subgraph "Neural Network Inference Workflow"
        LoadModel["Load Model Parameters"]
        PrepInput["Preprocess Input"]
        AllocTensors["Allocate Tensors"]
        RunInference["Run Inference"]
        PostProcess["Post-process Output"]
    end
    
    LoadModel --> AllocTensors
    PrepInput --> RunInference
    AllocTensors --> RunInference
    RunInference --> PostProcess
```

#### Image Processing

For image processing applications, you'll typically:
1. Load images into tensors
2. Apply preprocessing (e.g., normalization, color conversion)
3. Run processing functions (convolution, filtering, etc.)
4. Post-process and display or save results

Sources: [utils/GraphUtils.cpp:264-313](), [utils/GraphUtils.cpp:529-598]()

## Advanced Features

### Dynamic Tensor Support

ACL supports dynamic tensor shapes, allowing you to configure functions once and reuse them with tensors of different shapes:

```
// Set tensor as dynamic
tensor.info()->set_tensor_shape(TensorShape()).set_dynamic(true);

// Configure function with dynamic tensor
function.configure(&input, &output, parameters);

// Later, set actual shape and run
tensor.info()->set_tensor_shape(actual_shape);
function.run();
```

Sources: [examples/neon_sgemm.cpp:199-207](), [examples/neon_sgemm.cpp:216-225]()

### Validation

For validating your implementation, ACL provides utilities to compare outputs against reference data:

- Compare tensor outputs with expected results
- Measure accuracy metrics for classification
- Visualize detection results

Sources: [utils/GraphUtils.cpp:405-527]()

## Example Application Structure

A typical ACL application structure often follows this pattern:

```mermaid
classDiagram
    class Application {
        +initialize()
        +load_data()
        +setup_compute()
        +run_compute()
        +process_results()
    }
    
    class TensorManagement {
        +create_tensors()
        +allocate_memory()
        +fill_input_data()
        +access_output_data()
    }
    
    class ComputeOperations {
        +create_functions()
        +configure_functions()
        +run_functions()
    }
    
    Application --> TensorManagement
    Application --> ComputeOperations
```

Sources: [examples/neon_sgemm.cpp:51-289]()

## Summary

This document has provided an overview of how to use the Arm Compute Library in your applications. For more detailed examples, refer to the [Examples](#7.1) section, and for validation of your implementation, see the [Validation Framework](#7.2) documentation.

Remember that the key to effective use of the Arm Compute Library is understanding the tensor system, properly configuring functions/operators for your specific needs, and following the memory management patterns outlined in this guide.

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/neon_sgemm.cpp](examples/neon_sgemm.cpp)

</details>



This document provides a comprehensive walkthrough of the example applications included with the Arm Compute Library (ACL). These examples demonstrate proper usage patterns of the library and serve as practical references for developers implementing their own applications. For more general information about using the library in applications, see [Using the Library](#7).

## Example Organization

The Arm Compute Library includes several example applications that demonstrate various use cases and capabilities of the library. These examples are organized in the `examples` directory of the repository and range from simple operations to more complex neural network implementations.

```mermaid
flowchart TD
    subgraph "Example Categories"
        Simple["Simple Operations"] --> NEON_SGEMM["NEON SGEMM"]
        Simple --> Other_Basic["Other Basic Operations"]
        
        NN["Neural Networks"] --> CNN["CNN Examples"]
        NN --> Classification["Classification"]
        NN --> ObjectDetection["Object Detection"]
        
        Utils["Utility Examples"] --> Benchmarking["Benchmarking"]
        Utils --> Validation["Validation"]
    end
    
    subgraph "Library Integration"
        Example["Example Base Class"]
        Example --> DirectAPI["Direct C++ API"]
        Example --> GraphAPI["Graph API"]
        
        DirectAPI --> Core["Core Library"]
        GraphAPI --> Runtime["Runtime Framework"]
        Runtime --> Core
    end
```

Sources: [examples/neon_sgemm.cpp:51-289]()

## Example Structure

Examples in the Arm Compute Library follow a common structure inherited from the `Example` base class. This design provides a consistent framework for setting up, running, and cleaning up example applications.

```mermaid
classDiagram
    class Example {
        <<base class>>
        +bool do_setup(int argc, char **argv)
        +void do_run()
        +void do_teardown()
    }
    
    class NESGEMMExample {
        -Tensor src0, src1, src2, dst
        -NEGEMM sgemm
        -float alpha, beta
        -bool is_fortran
        -std::string output_filename
        -bool is_dynamic
        -bool is_constant_b_c
        -bool is_bias_present
        +bool do_setup(int argc, char **argv)
        +void do_run()
        +void do_teardown()
    }
    
    Example <|-- NESGEMMExample
```

Sources: [examples/neon_sgemm.cpp:51-289]()

Each example follows a three-phase execution model:

1. **Setup phase** (`do_setup`): Parses command-line arguments, initializes tensors, configures operations
2. **Execution phase** (`do_run`): Executes the configured operations
3. **Teardown phase** (`do_teardown`): Performs cleanup, saves results

This structure makes examples both educational and practical for benchmarking and validation purposes.

## Command-Line Interface

Examples leverage a common command-line parser that allows users to configure runtime behavior. The command-line options typically include:

- Input/output file paths
- Tensor dimensions and properties
- Algorithm parameters
- Runtime options (threads, scheduling)

```mermaid
flowchart LR
    subgraph "Command Line Parsing"
        CLI["Command Line Arguments"] --> Parser["CommandLineParser"]
        Parser --> Options["SimpleOption / ToggleOption"]
        Options --> Setup["Example::do_setup()"]
    end
    
    subgraph "Example Configuration"
        Setup --> TensorInit["Tensor Initialization"]
        Setup --> FunctionConfig["Function Configuration"]
        Setup --> MemoryAlloc["Memory Allocation"]
    end
```

Sources: [examples/neon_sgemm.cpp:65-135]()

## NEON SGEMM Example

The NEON SGEMM (Single-precision General Matrix Multiplication) example demonstrates how to use the Arm Compute Library to perform matrix multiplication on CPU using NEON instructions.

### Key Components

| Component | Description |
|-----------|-------------|
| Input Tensors | Matrix A (`src0`), Matrix B (`src1`), optional bias (`src2`) |
| Output Tensor | Result matrix (`dst`) |
| Operation | `NEGEMM` - NEON-accelerated General Matrix Multiplication |
| Parameters | `alpha`, `beta` for scaling (C = alpha * A * B + beta * C) |
| Configuration | Dynamic shape support, constant tensor optimization |

### Execution Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main()"
    participant Example as "NESGEMMExample"
    participant NEGEMM as "NEGEMM"
    participant Tensors as "Tensors"
    
    User->>Main: Run with arguments
    Main->>Example: run_example()
    Example->>Example: do_setup()
    Note over Example: Parse arguments
    Example->>Tensors: Initialize tensors
    Example->>Tensors: Allocate memory
    Example->>NEGEMM: configure()
    Example->>Tensors: Fill with data
    Example->>Example: do_run()
    Example->>NEGEMM: run()
    Example->>Example: do_teardown()
    Example->>Tensors: Save results
```

Sources: [examples/neon_sgemm.cpp:267-278](), [examples/neon_sgemm.cpp:296-299]()

### Usage Options

The NEON SGEMM example supports various command-line options to customize its behavior:

- Input specification:
  - File-based input: `--src0`, `--src1`, `--src2` (NPY format)
  - Shape-based generation: `--m`, `--n`, `--k` (matrix dimensions)
- Operation parameters:
  - `--alpha`: Scaling factor for A*B (default: 1.0)
  - `--beta`: Scaling factor for C (default: 0.0)
- Execution options:
  - `--mode`: "static" or "dynamic" tensor shapes
  - `--constant_b_c`: Treat B and C as constant (enables optimizations)
  - `--threads`: Number of threads to use

Sources: [examples/neon_sgemm.cpp:65-102]()

## Running Examples

Examples can be built and run after compiling the library. The typical workflow is:

1. Build the Arm Compute Library (see [Building the Library](#2))
2. Build the examples (usually built alongside the library)
3. Run examples with appropriate command-line options

### Example: Running NEON SGEMM

```
./neon_sgemm --m=1024 --n=1024 --k=1024 --alpha=1.0 --beta=0.0 --threads=4
```

Or using pre-existing NPY files:

```
./neon_sgemm --src0=matrix_a.npy --src1=matrix_b.npy --src2=matrix_c.npy
```

### Input/Output Handling

Examples support reading input data from NPY files and writing results back to NPY files. When NPY files are provided, the example will preserve the data layout (Fortran or C-style ordering) of the input files.

If input files are not provided, examples typically generate random data with appropriate dimensions.

Sources: [examples/neon_sgemm.cpp:155-258](), [examples/neon_sgemm.cpp:274-277]()

## Debugging and Profiling Examples

The examples can be valuable tools for debugging and profiling:

1. **Validation**: Examples can be used to validate correct implementation by comparing outputs with reference implementations
2. **Performance testing**: Examples provide a way to benchmark specific operations with various configurations
3. **Library exploration**: Examples demonstrate idiomatic usage patterns and best practices

## Other Notable Examples

The Arm Compute Library includes additional examples beyond NEON SGEMM, including:

- CNN examples that demonstrate neural network inference
- GPU examples using OpenCL
- Graph API examples showing how to build and execute neural network graphs

For performance evaluation and validation of library operations, see the [Validation Framework](#7.2) which provides more comprehensive testing tools.

---

# Page: Validation Framework

# Validation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/release_version_and_change_log.dox](docs/user_guide/release_version_and_change_log.dox)
- [tests/BUILD.bazel](tests/BUILD.bazel)
- [utils/GraphUtils.cpp](utils/GraphUtils.cpp)

</details>



This document describes the Validation Framework included in the ARM Compute Library, which provides tools and utilities for testing and validating the correctness of library operators and networks. The framework enables comparison of actual outputs against reference implementations, supporting both unit tests and end-to-end model validation.

For information about benchmarking performance, see [Benchmarking Framework](#5.1).

## Overview

The Validation Framework provides a structured approach to testing the accuracy and correctness of ARM Compute Library implementations. It consists of several key components:

1. **Reference implementations** - CPU-based implementations of operators that serve as the "ground truth"
2. **Test fixtures** - Templates for testing different types of operations
3. **Data accessors** - Utilities to load, generate, and validate tensor data
4. **Unit tests** - Individual tests for specific operators and functions

```mermaid
flowchart TD
    subgraph "Validation Framework Components"
        VF["Validation Framework"]
        VF --> Ref["Reference Implementations"]
        VF --> Fixtures["Test Fixtures"]
        VF --> Accessors["Data Accessors"]
        VF --> Tests["Unit/Integration Tests"]
    end
    
    Ref --> RefOps["Reference Operators"]
    Fixtures --> UnitFixtures["Unit Test Fixtures"]
    Fixtures --> NEONFixtures["NEON Test Fixtures"]
    Fixtures --> CPPFixtures["CPP Test Fixtures"]
    
    Accessors --> DataLoaders["Data Loaders"]
    Accessors --> OutputValidators["Output Validators"]
    Accessors --> DataGen["Random Data Generators"]
    
    Tests --> UnitTests["Unit Tests"]
    Tests --> NEONTests["NEON Tests"]
    Tests --> CPPTests["CPP Tests"]
```

Sources: [tests/BUILD.bazel:26-65]()

## Architecture

The Validation Framework follows a test-driven approach where implementations are validated against reference results. The framework integrates with the main library code to enable comprehensive testing.

```mermaid
flowchart LR
    subgraph "Test Flow"
        Input["Input Data"] --> |"Load/Generate"| ReferenceImpl["Reference Implementation"]
        Input --> |"Load/Generate"| ActualImpl["ACL Implementation"]
        
        ReferenceImpl --> |"Produces"| ExpectedOutput["Expected Output"]
        ActualImpl --> |"Produces"| ActualOutput["Actual Output"]
        
        ExpectedOutput --> Comparison["Compare Results"]
        ActualOutput --> Comparison
        
        Comparison --> |"Pass/Fail"| Results["Test Results"]
    end
    
    subgraph "Validation Components"
        TestFramework["Test Framework"]
        ValidationLib["validation_framework Library"]
        Fixtures["Test Fixtures"]
        References["Reference Implementations"]
    end
    
    TestFramework --- ValidationLib
    ValidationLib --- Fixtures
    ValidationLib --- References
```

Sources: [tests/BUILD.bazel:26-65](), [tests/BUILD.bazel:69-124]()

## Key Components

### Validation Framework Library

The core library (`validation_framework`) consists of:

- Helper utilities for validation
- Reference implementations of operators
- Validation framework components

The library is built with the following dependencies:
- ARM Compute Library core
- Common defines
- Testing framework

Sources: [tests/BUILD.bazel:26-65]()

### Validation Binary

The `arm_compute_validation` binary is the main executable for running validation tests. It includes:

- Unit tests (UNIT)
- CPP implementation tests
- NEON implementation tests
- Runtime experimental tests

Sources: [tests/BUILD.bazel:69-124]()

### Data Accessors

Data accessors are a critical part of the validation framework, enabling the loading, generation, and validation of tensor data. The framework includes several types of accessors:

#### Input Accessors

```mermaid
classDiagram
    class ITensorAccessor {
        <<interface>>
        +access_tensor(ITensor& tensor) bool
    }
    
    class ImageAccessor {
        -_already_loaded bool
        -_filename string
        -_bgr bool
        -_preprocessor IPreprocessor
        +access_tensor(ITensor& tensor) bool
    }
    
    class NumPyAccessor {
        -_npy_tensor Tensor
        -_filename string
        -_output_stream ostream
        +access_tensor(ITensor& tensor) bool
    }
    
    class ValidationInputAccessor {
        -_path string
        -_images vector~string~
        -_preprocessor IPreprocessor
        -_bgr bool
        -_offset size_t
        -_output_stream ostream
        +access_tensor(ITensor& tensor) bool
    }
    
    class RandomAccessor {
        -_lower PixelValue
        -_upper PixelValue
        -_seed result_type
        +access_tensor(ITensor& tensor) bool
    }
    
    class NumPyBinLoader {
        -_already_loaded bool
        -_filename string
        -_file_layout DataLayout
        +access_tensor(ITensor& tensor) bool
    }
    
    ITensorAccessor <|-- ImageAccessor
    ITensorAccessor <|-- NumPyAccessor
    ITensorAccessor <|-- ValidationInputAccessor
    ITensorAccessor <|-- RandomAccessor
    ITensorAccessor <|-- NumPyBinLoader
```

Sources: [utils/GraphUtils.cpp:264-313](), [utils/GraphUtils.cpp:315-403](), [utils/GraphUtils.cpp:188-235](), [utils/GraphUtils.cpp:674-783](), [utils/GraphUtils.cpp:785-801]()

#### Output Accessors

```mermaid
classDiagram
    class ITensorAccessor {
        <<interface>>
        +access_tensor(ITensor& tensor) bool
    }
    
    class ValidationOutputAccessor {
        -_results vector~int~
        -_output_stream ostream
        -_offset size_t
        -_positive_samples_top1 size_t
        -_positive_samples_top5 size_t
        +access_tensor(ITensor& tensor) bool
        +reset() void
    }
    
    class TopNPredictionsAccessor {
        -_labels vector~string~
        -_output_stream ostream
        -_top_n size_t
        +access_tensor(ITensor& tensor) bool
    }
    
    class DetectionOutputAccessor {
        -_labels vector~string~
        -_tensor_shapes vector~TensorShape~
        -_output_stream ostream
        +access_tensor(ITensor& tensor) bool
    }
    
    class SaveNumPyAccessor {
        -_npy_name string
        -_is_fortran bool
        +access_tensor(ITensor& tensor) bool
    }
    
    class PPMWriter {
        -_name string
        -_iterator unsigned int
        -_maximum unsigned int
        +access_tensor(ITensor& tensor) bool
    }
    
    ITensorAccessor <|-- ValidationOutputAccessor
    ITensorAccessor <|-- TopNPredictionsAccessor
    ITensorAccessor <|-- DetectionOutputAccessor
    ITensorAccessor <|-- SaveNumPyAccessor
    ITensorAccessor <|-- PPMWriter
```

Sources: [utils/GraphUtils.cpp:405-527](), [utils/GraphUtils.cpp:529-598](), [utils/GraphUtils.cpp:600-672](), [utils/GraphUtils.cpp:250-262](), [utils/GraphUtils.cpp:145-162]()

### Preprocessors

The framework includes preprocessors for different deep learning frameworks:

```mermaid
classDiagram
    class IPreprocessor {
        <<interface>>
        +preprocess(ITensor& tensor) void
    }
    
    class TFPreproccessor {
        -_min_range float
        -_max_range float
        +preprocess(ITensor& tensor) void
        +preprocess_typed~T~(ITensor& tensor) void
    }
    
    class CaffePreproccessor {
        -_mean array~float, 3~
        -_bgr bool
        -_scale float
        +preprocess(ITensor& tensor) void
        +preprocess_typed~T~(ITensor& tensor) void
    }
    
    IPreprocessor <|-- TFPreproccessor
    IPreprocessor <|-- CaffePreproccessor
```

Sources: [utils/GraphUtils.cpp:68-102](), [utils/GraphUtils.cpp:104-143]()

## Using the Validation Framework

### Running Validation Tests

The validation binary includes various test suites for different components of the ARM Compute Library:

```
arm_compute_validation --list_tests               # List available tests
arm_compute_validation --test=TEST_NAME           # Run specific test
arm_compute_validation --threads=N                # Set thread count
arm_compute_validation --test_filter=PATTERN      # Filter tests by pattern
```

### Test Categories

| Test Category | Description | Path |
|---------------|-------------|------|
| Unit Tests | Tests for individual components and utilities | validation/UNIT/ |
| NEON Tests | Tests for Arm Neon implementations | validation/NEON/ |
| CPP Tests | Tests for C++ implementations | validation/CPP/ |
| Runtime Tests | Tests for runtime functionality | validation/runtime/ |

Sources: [tests/BUILD.bazel:69-124]()

### Adding New Tests

To add a new validation test:

1. Create a reference implementation (if needed)
2. Create a test fixture for the operator/function
3. Implement the test case using appropriate accessors
4. Register the test with the validation framework

## Reference Implementations

The validation framework contains reference implementations of operators that serve as the baseline for comparison. These are located in the `validation/reference/` directory and provide CPU-based implementations that prioritize correctness over performance.

Reference implementations are used to:
- Validate the correctness of optimized implementations
- Test edge cases and special values
- Ensure numerical stability across different implementations

## Build Configuration

The Validation Framework can be built with different configurations:

| Option | Description |
|--------|-------------|
| arch_armv8-a | Build for Armv8-A architecture |
| arch_armv8.2-a+fp16 | Build with FP16 support |
| debug_flag | Enable debug mode |
| openmp_flag | Enable OpenMP support |
| Werror_flag | Treat warnings as errors |
| bf16_validation_flag | Enable BF16 data type validation |
| sve_validation_flag | Enable SVE validation |

Sources: [tests/BUILD.bazel:82-123]()

## Relation to Benchmarking

While the Validation Framework focuses on correctness, the Benchmarking Framework (`arm_benchmark`) focuses on performance measurements. Both frameworks share components but serve different purposes.

The benchmark binary builds on the validation framework and adds performance measurement capabilities:

```mermaid
flowchart LR
    ValidationFramework["validation_framework"] --> ValidationBinary["arm_compute_validation"]
    ValidationFramework --> BenchmarkBinary["arm_benchmark"]
    ValidationBinary --> BenchmarkBinary
    ArmCompute["arm_compute Library"] --> ValidationFramework
    ArmCompute --> ValidationBinary
    ArmCompute --> BenchmarkBinary
```

Sources: [tests/BUILD.bazel:128-161]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Doxyfile](docs/Doxyfile)

</details>



The Arm Compute Library uses a comprehensive documentation system based on Doxygen to generate API references, user guides, and developer documentation from source code comments and dedicated documentation files. This page describes how documentation is organized, generated, and maintained within the project.

## Documentation Sources and Structure

The documentation for the Arm Compute Library comes from several sources:

1. Source code comments in Doxygen format
2. Dedicated documentation files in the `docs/` directory
3. Examples and their descriptions

```mermaid
flowchart TD
    subgraph "Documentation Sources"
        SourceComments["Source Code Comments"]
        UserGuides["User Guide Files (.dox)"]
        ContribGuides["Contributor Guide Files (.dox)"]
        Examples["Example Code"]
    end
    
    subgraph "Documentation Processing"
        Doxyfile["Doxyfile Configuration"]
        DoxygenTool["Doxygen Tool"]
    end
    
    subgraph "Documentation Output"
        HTML["HTML Documentation"]
        SearchIndex["Search Index"]
    end
    
    SourceComments --> DoxygenTool
    UserGuides --> DoxygenTool
    ContribGuides --> DoxygenTool
    Examples --> DoxygenTool
    Doxyfile --> DoxygenTool
    DoxygenTool --> HTML
    DoxygenTool --> SearchIndex
```

Sources: [docs/Doxyfile:794-814]()

## Documentation Organization

The documentation is organized into several key sections:

```mermaid
graph TD
    ComputeLibraryDocs["Compute Library Documentation"]
    
    ComputeLibraryDocs --> UserGuide["User Guide"]
    ComputeLibraryDocs --> API["API Reference"]
    ComputeLibraryDocs --> ContribGuide["Contributor Guide"]
    
    UserGuide --> Introduction["Introduction"]
    UserGuide --> HowToBuild["Building the Library"]
    UserGuide --> DatatypesLayouts["Data Types & Layouts"]
    UserGuide --> OperatorList["Operator List"]
    UserGuide --> ReleaseNotes["Release Notes"]
    
    API --> Namespaces["Namespaces"]
    API --> Classes["Classes and Functions"]
    API --> Files["File References"]
    
    ContribGuide --> Guidelines["Contribution Guidelines"]
    ContribGuide --> AddingOperators["Adding New Operators"]
    ContribGuide --> Implementation["Implementation Topics"]
```

Sources: [docs/Doxyfile:713](), [docs/Doxyfile:794-806]()

## Documentation Generation Configuration

Documentation is generated using Doxygen with a configuration file located at `docs/Doxyfile`. Key configuration settings include:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `PROJECT_NAME` | "Compute Library" | Identifies the project in documentation |
| `PROJECT_NUMBER` | 25.04 | Shows the library version |
| `OUTPUT_DIRECTORY` | build/docs/ | Where documentation is generated |
| `EXTRACT_ALL` | YES | Documents all entities in the codebase |
| `JAVADOC_AUTOBRIEF` | YES | Uses first sentence as brief description |
| `MARKDOWN_SUPPORT` | YES | Enables Markdown in documentation comments |
| `GENERATE_HTML` | YES | Produces HTML documentation |
| `DOT_IMAGE_FORMAT` | svg | Format for generated diagrams |

Sources: [docs/Doxyfile:57-63](), [docs/Doxyfile:83](), [docs/Doxyfile:445](), [docs/Doxyfile:1147](), [docs/Doxyfile:2394]()

## Documentation Input Sources

The documentation system processes inputs from multiple sources to create the complete documentation:

```mermaid
flowchart LR
    subgraph "Input Sources"
        UserDocs["User Guide
        (docs/user_guide/*.dox)"]
        
        ContribDocs["Contributor Guide
        (docs/contributor_guide/*.dox)"]
        
        SourceCode["Source Code
        (arm_compute/)"]
        
        Utils["Utility Code
        (utils/)"]
        
        Support["Support Code
        (support/)"]
        
        Examples["Examples"]
    end
    
    subgraph "Doxygen Process"
        Config["Doxyfile"]
        DoxygenParser["Doxygen Parser"]
    end
    
    subgraph "Output"
        APIRef["API Reference"]
        Guides["User/Contributor Guides"]
        ExampleDocs["Example Documentation"]
    end
    
    UserDocs --> DoxygenParser
    ContribDocs --> DoxygenParser
    SourceCode --> DoxygenParser
    Utils --> DoxygenParser
    Support --> DoxygenParser
    Examples --> DoxygenParser
    Config --> DoxygenParser
    
    DoxygenParser --> APIRef
    DoxygenParser --> Guides
    DoxygenParser --> ExampleDocs
```

Sources: [docs/Doxyfile:794-814]()

## Documentation Comment Format

The Arm Compute Library uses Doxygen-style comments for documenting code. The documentation system supports both Javadoc-style and single-line style comments:

### Javadoc Style Comments
For detailed documentation of classes, functions, and other code elements:

```cpp
/**
 * @brief Brief description
 *
 * Detailed description with more information
 *
 * @param[in] param1 Description of first parameter
 * @param[out] param2 Description of second parameter
 * @return Description of return value
 */
```

### Single-line Comments
For brief descriptions of simple elements:

```cpp
/// Brief description of a function or variable
```

### Special Tags

The documentation system also supports special tags for enhanced documentation:

| Tag | Purpose |
|-----|---------|
| `@publicapi` | Marks functions as part of the public API (used for semantic versioning) |
| `@note` | Adds a note to the documentation |
| `@warning` | Adds a warning to the documentation |
| `@example` | References an example file |

Sources: [docs/Doxyfile:263-264]()

## Documentation Output and Viewing

The generated documentation is placed in the `build/docs/html` directory and consists of:

1. HTML pages for all documented elements
2. Navigation structure (tree view)
3. Search functionality
4. Diagrams for class relationships

The main entry point is `build/docs/html/index.html`, which can be opened in any web browser.

```mermaid
sequenceDiagram
    participant Developer
    participant BuildSystem as "Build System"
    participant Doxygen
    participant Browser as "Web Browser"
    
    Developer->>BuildSystem: Request documentation generation
    BuildSystem->>Doxygen: Execute with Doxyfile
    Doxygen->>Doxygen: Process source files
    Doxygen->>BuildSystem: Generate HTML in build/docs/
    Developer->>Browser: Open build/docs/html/index.html
    Browser->>Developer: Display documentation
```

Sources: [docs/Doxyfile:83-84](), [docs/Doxyfile:1155]()

## Documentation Features

The documentation system provides several key features:

1. **Markdown Support**: Documentation comments can use Markdown formatting for improved readability
2. **Diagrams**: Class relationships and inheritance hierarchies can be visualized using generated diagrams
3. **Examples**: Code examples are included and linked from relevant API documentation
4. **Searchable**: Full-text search capability is included in the generated documentation
5. **Cross-references**: Automatic linking between related documentation elements

Sources: [docs/Doxyfile:327](), [docs/Doxyfile:2238](), [docs/Doxyfile:1616]()

## Integration with Build Systems

Documentation generation is integrated with the project's build systems:

1. **SCons build system**: Run `scons doc` to generate documentation
2. **CMake build system**: Contains targets for documentation generation

For more information about the build systems, see [Building the Library](#2).

Sources: [docs/Doxyfile:794-814]()

## Best Practices for Documentation Contributors

When contributing to documentation:

1. Document all public APIs with clear descriptions
2. Include parameter descriptions for functions
3. Mark public API with `@publicapi` tag for semantic versioning
4. Use Markdown formatting for improved readability
5. Add examples for complex functionality
6. Ensure documentation is updated when code changes

---

# Page: Release History and Changelog

# Release History and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/release_version_and_change_log.dox](docs/user_guide/release_version_and_change_log.dox)
- [tests/BUILD.bazel](tests/BUILD.bazel)

</details>



This page documents the release history and changelog of the ARM Compute Library, providing a comprehensive overview of how the library has evolved over time. It covers the versioning scheme, major releases, significant feature introductions, optimizations, and important changes throughout the development history.

## Release Versioning Scheme

The ARM Compute Library uses a date-based versioning system that follows the pattern `vYY.MM` where:
- `YY` represents the last two digits of the year
- `MM` represents the month number

If multiple releases occur within a single month, an additional sequential number is appended:

```
v17.03   (First release of March 2017)
v17.03.1 (Second release of March 2017)
v17.04   (First release of April 2017)
```

The library typically aims to deliver one major public release with new features per quarter, with intermediate releases primarily containing bug fixes.

Sources: [docs/user_guide/release_version_and_change_log.dox:30-41]()

**Important Notes:** 
- Starting from release v22.05, the 'master' branch was replaced by 'main'. Users should update their clone jobs accordingly.
- After v24.08 release, changelogs are no longer included in the documentation files but can be found in the [GitHub Releases page](https://github.com/ARM-software/ComputeLibrary/releases).

Sources: [docs/user_guide/release_version_and_change_log.dox:40-44]()

## Major Release Timeline

```mermaid
timeline
    title Timeline of Major ARM Compute Library Releases
    section 2017
        v17.03 : First public release of sources
        v17.06 : Fixed point support, OMPScheduler
        v17.09 : Graph API, Memory Manager
        v17.12 : QASYMM8 data type support
    section 2018
        v18.05 : Assembly GEMM interface redesign
        v18.08 : NHWC data layout support
        v18.11 : YOLO layers support
    section 2019
        v19.05 : Per-channel quantization
        v19.11 : Native depthwise convolution
    section 2020
        v20.02 : QASYMM8_SIGNED support
        v20.05 : Bfloat16 data type support
        v20.11 : Softmax interface changes
    section 2021
        v21.02 : SVE/SVE2 support
        v21.05 : Computer vision removed
        v21.08 : Operator API exposed
    section 2022
        v22.05 : Inclusive language changes, 'main' branch
        v22.11 : Experimental dynamic fusion API
    section 2023
        v23.02 : SME/SME2 kernels
        v23.08 : Compute Kernel Writer
    section 2024
        v24.01 : Removed legacy library
        v24.07 : Experimental operators API
        v24.08 : Latest major release
```

Sources: [docs/user_guide/release_version_and_change_log.dox:46-1752]()

## Feature Evolution Across Releases

```mermaid
flowchart TD
    subgraph "Data Types"
        FP32["FP32 (Original)"]
        FP16["FP16 (v17.12)"]
        QASYMM8["QASYMM8 (v17.12)"]
        QASYMM8_SIGNED["QASYMM8_SIGNED (v20.02)"]
        BF16["Bfloat16 (v20.05)"]
        
        FP32 --> FP16
        FP32 --> QASYMM8
        QASYMM8 --> QASYMM8_SIGNED
        FP32 --> BF16
    end
    
    subgraph "Hardware Support"
        NEON["ARM Neon (Original)"]
        OPENCL["OpenCL (Original)"]
        GLES["OpenGL ES (Removed v21.05)"]
        SVE["SVE (v21.02)"]
        SVE2["SVE2 (v21.02)"]
        SME["SME (v23.02)"]
        SME2["SME2 (v23.02)"]
        
        NEON --> SVE --> SME
        SVE --> SVE2 --> SME2
    end
    
    subgraph "API Evolution"
        CORE["Core API (Original)"]
        GRAPH["Graph API (v17.09)"]
        OPERATOR["Operator API (v21.08)"]
        DYNAMIC_FUSION["Dynamic Fusion (v22.11)"]
        EXPERIMENTAL_OPERATORS["Experimental Operators (v24.07)"]
        
        CORE --> GRAPH
        CORE --> OPERATOR
        OPERATOR --> DYNAMIC_FUSION
        DYNAMIC_FUSION --> EXPERIMENTAL_OPERATORS
    end
    
    subgraph "Memory Management"
        BLOB["BlobLifetimeManager (v17.09)"]
        POOL["Memory Pools (v17.09)"]
        OFFSET["OffsetLifetimeManager (v17.09)"]
        SVM["OpenCL SVM Support (v18.05)"]
        
        BLOB --- POOL
        OFFSET --- POOL
        POOL --> SVM
    end
```

Sources: [docs/user_guide/release_version_and_change_log.dox:1549-1614](), [docs/user_guide/release_version_and_change_log.dox:1615-1695]()

## Architecture Changes Over Time

```mermaid
graph LR
    subgraph "Build Evolution"
        direction TB
        SCons["SCons (Original)"]
        CMake["CMake (Added later)"]
        Bazel["Bazel (Added later)"]
        Android["Android.bp"]
    end
    
    subgraph "Validation System"
        direction TB
        BOOST["Boost Framework (Original)"]
        GOOGLE["Google Framework (Original)"]
        CUSTOM["Custom Framework (v17.09)"]
        
        BOOST --> CUSTOM
        GOOGLE --> CUSTOM
    end
    
    subgraph "Backends"
        direction TB
        NEON_BE["Neon Backend"]
        CL_BE["OpenCL Backend"]
        GLES_BE["GLES Backend (Removed v21.05)"]
        
        NEON_BE --- CL_BE
        NEON_BE --- GLES_BE
        CL_BE --- GLES_BE
    end

    subgraph "Layout Support"
        direction TB
        NCHW["NCHW (Original)"]
        NHWC["NHWC (v18.08)"]
        
        NCHW --> NHWC
    end
```

Sources: [docs/user_guide/release_version_and_change_log.dox:1429-1464](), [tests/BUILD.bazel:1-65]()

## Recent Major Releases (2024)

### v24.08 (August 2024)
- Exposed multiple CPU operations using the experimental operators API:
  - CpuAdd, CpuDepthwiseConv2d, CpuElementwiseDivision
  - CpuElementwiseMax, CpuElementwiseMin
  - CpuGemmAssemblyDispatch (low-level API)
  - CpuMul, CpuSub

Sources: [docs/user_guide/release_version_and_change_log.dox:46-55]()

### v24.07 (July 2024)
- Exposed more CPU functions through the experimental operators API:
  - CpuActivation, CpuGemm, CpuGemmConv2d, CpuGemmDirectConv2d
  - CpuTranspose, CpuWinogradConv2d
- Optimized CPU operator memory management
- Added support for mixed sign quantized convolution and dequantized GEMM
- Added SME FP32 kernel for logistic activation function
- Added SME FP16 GEMV kernel
- Changed SME vector length function to use RDSVL instead of static variable
- Added SVE fixed format interleaved BF16 DOT kernel
- Added optimized SME kernel for QASYMM8_SIGNED elementwise multiplication

Sources: [docs/user_guide/release_version_and_change_log.dox:56-73]()

### v24.06 (June 2024)
- Enabled FP16 in multiple Neon kernels for multi_isa + v8a
- Fixed OpenMP thread scheduling for large machines
- Optimized CPU activation functions using LUT-based implementation:
  - Tanh function for FP16

Sources: [docs/user_guide/release_version_and_change_log.dox:74-79]()

### v24.05 (May 2024)
- Added `CLScatter` operator for FP32/16, S32/16/8, U32/16/8 data types
- Various fixes to enable FP16 kernels in armv8a multi_isa builds
- Updated logic in the OpenMP scheduler to exclude LITTLE cores

Sources: [docs/user_guide/release_version_and_change_log.dox:80-84]()

### v24.04 (April 2024)
- Added Bfloat16 data type support for `NEMatMul`
- Added support for SoftMax in SME2 for FP32, FP16, QASYMM8 and QASYMM8_SIGNED
- Added support for in place accumulation to CPU GEMM kernels
- Added low-precision Int8 * Int8 -> FP32 CPU GEMM with dequantization after multiplication
- Added `is_dynamic` flag to `QuantizationInfo` to signal potential changes after configuration
- Performance optimizations:
  - Optimized start-up time of `NEConvolutionLayer` for specific configurations
  - Optimized `NEConvolutionLayer` for large input tensors
  - Optimized `NESoftmaxLayer` for axis != 0

Sources: [docs/user_guide/release_version_and_change_log.dox:85-95]()

### v24.02.1 (February 2024)
- Fixed performance regression in fixed-format kernels
- Fixed compile and runtime errors in arm_compute_validation for Windows on Arm(WoA)

Sources: [docs/user_guide/release_version_and_change_log.dox:96-99]()

### v24.02 (February 2024)
- Replaced template writer with compute kernel writer in dynamic fusion
- Performance optimizations:
  - Parallelized `NEDepthwiseConvolutionLayer` over batches for single row cases

Sources: [docs/user_guide/release_version_and_change_log.dox:100-104]()

### v24.01 (January 2024)
- Removed the legacy 'libarm_compute_core' library (artifact of legacy architecture)
- Expanded GPUTarget list with Mali G720 and G620
- Optimized CPU activation functions:
  - Sigmoid function for FP16 using LUT-based implementation
- New features:
  - Added support for FP16 in all multi_isa builds
- Performance optimizations:
  - Optimized `NESoftmaxLayer`
  - Optimized `NEDepthToSpaceLayer`

Sources: [docs/user_guide/release_version_and_change_log.dox:105-116]()

## Major Feature Additions and Removals

### Key Additions

#### 2017-2019
- v17.03: First major public release of the sources
- v17.09: Experimental Graph support and Memory Manager
- v18.05: Added memory manager support and major interface redesign
- v18.08: Added NHWC data layout support
- v19.05: Added per-channel quantization support

#### 2020-2022
- v20.05: Added Bfloat16 data type support
- v21.02: Added SVE/SVE2 support and upgraded C++ standard to C++14
- v21.08: Exposed Operator API
- v22.11: Added experimental dynamic fusion API

#### 2023-2024
- v23.02: Added SME/SME2 kernels
- v23.08: Added new Compute Kernel Writer (CKW)
- v24.07: Added experimental operators API

### Key Removals
- v21.05: Removed computer vision support from Neon and CL backends
- v21.05: Removed all GLES kernels/functions/tests/examples
- v22.08: Noted that armv7a with Android build would no longer be tested or maintained
- v24.01: Removed the legacy 'libarm_compute_core' library

Sources: [docs/user_guide/release_version_and_change_log.dox:396-496](), [docs/user_guide/release_version_and_change_log.dox:106-107]()

## Validation and Benchmarking Systems

The library includes comprehensive validation and benchmarking frameworks to ensure correctness and performance of the implementations:

```mermaid
flowchart TD
    subgraph "Testing System"
        VF["validation_framework library"]
        VB["arm_compute_validation binary"]
        BB["arm_benchmark binary"]
        
        VF --> VB
        VF --> BB
        VB --> BB
    end
    
    subgraph "Components"
        HELPERS["Validation Helpers"]
        REFERENCE["Reference Implementations"]
        INSTRUMENTS["Benchmark Instruments"]
        
        HELPERS --> VF
        REFERENCE --> VF
        INSTRUMENTS --> BB
    end
    
    subgraph "Test Types"
        UNIT["UNIT Tests"]
        CPP["CPP Tests"]
        NEON["NEON Tests"]
        FIXTURES["Benchmark Fixtures"]
        
        UNIT --> VB
        CPP --> VB
        NEON --> VB
        FIXTURES --> BB
    end
```

Sources: [tests/BUILD.bazel:24-65](), [tests/BUILD.bazel:69-124](), [tests/BUILD.bazel:128-161]()

## Build System Evolution

The ARM Compute Library supports multiple build systems that have evolved over time:

### Current Build Systems
- SCons (original)
- CMake
- Bazel (added later)
- Android.bp

### Special Build Options
- Architecture-specific builds (armv8-a, armv8.2-a+fp16, etc.)
- Fat binary support (added in v21.08)
- Windows on Arm support (added in v22.08, experimental)
- macOS support (added in v21.02)

Sources: [docs/user_guide/release_version_and_change_log.dox:260-269]()

## Conclusion

The ARM Compute Library has evolved significantly since its initial release in 2017, adding support for new hardware features (SVE, SME), data types (FP16, BF16, QASYMM8), and programming models (Graph API, Operator API, Dynamic Fusion). The library continues to be actively developed with a focus on performance optimization, hardware-specific acceleration, and developer-friendly interfaces.

Recent releases have focused on exposing CPU operations through the experimental operators API, optimizing memory management, and improving kernel performance across different hardware targets.

For information about using the library in applications, please see the "Using the Library" page (#7).