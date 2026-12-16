<!-- source: DeepWiki mcp.deepwiki.com · repo deeplearning4j/deeplearning4j · page 3 Core Libraries · fetched 2026-11-19 -->

# Core Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/array/NDArray.h](libnd4j/include/array/NDArray.h)
- [libnd4j/include/array/NDArray.hXX](libnd4j/include/array/NDArray.hXX)
- [libnd4j/include/legacy/NativeOpExecutioner.h](libnd4j/include/legacy/NativeOpExecutioner.h)
- [libnd4j/include/legacy/NativeOps.h](libnd4j/include/legacy/NativeOps.h)
- [libnd4j/include/legacy/cpu/NativeOpExecutioner.cpp](libnd4j/include/legacy/cpu/NativeOpExecutioner.cpp)
- [libnd4j/include/legacy/cpu/NativeOps.cpp](libnd4j/include/legacy/cpu/NativeOps.cpp)
- [libnd4j/include/legacy/cuda/BlasVersionHelper.cu](libnd4j/include/legacy/cuda/BlasVersionHelper.cu)
- [libnd4j/include/legacy/cuda/NativeOps.cu](libnd4j/include/legacy/cuda/NativeOps.cu)
- [libnd4j/include/legacy/impl/cnpy.cpp](libnd4j/include/legacy/impl/cnpy.cpp)
- [libnd4j/include/ops/declarable/generic/datatypes/cast.cpp](libnd4j/include/ops/declarable/generic/datatypes/cast.cpp)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/INDArray.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/INDArray.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/OpExecutioner.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/OpExecutioner.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Environment.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Environment.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/indexing/NDArrayIndex.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/indexing/NDArrayIndex.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/NativeOps.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/NativeOps.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/NativeOpExecutioner.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/NativeOpExecutioner.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AllocationPoint.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AllocationPoint.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/CudaDeallocator.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/CudaDeallocator.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaExecutioner.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaExecutioner.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/src/main/java/org/nd4j/linalg/cpu/nativecpu/CpuEnvironment.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/src/main/java/org/nd4j/linalg/cpu/nativecpu/CpuEnvironment.java)
- [platform-tests/bin/java](platform-tests/bin/java)
- [platform-tests/pom.xml](platform-tests/pom.xml)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/ReduceOpsSmokeTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/ReduceOpsSmokeTests.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/mixed/MixedDataTypesTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/mixed/MixedDataTypesTests.java)

</details>



This document covers the fundamental computational libraries that form the foundation of the DeepLearning4J ecosystem. The core libraries provide N-dimensional array operations, linear algebra computations, and the underlying execution infrastructure that supports both CPU and GPU backends.

For information about high-level neural network APIs, see [DeepLearning4J Overview](#1). For automatic differentiation and computational graphs, see [SameDiff: Automatic Differentiation](#4). For backend-specific implementation details, see [Backends and Hardware Acceleration](#5).

## ND4J Java API Layer

The ND4J (N-Dimensional Arrays for Java) library provides the primary Java interface for array operations and linear algebra. The main entry point is the `Nd4j` factory class, which serves as the central hub for array creation, operation execution, and backend management.

```mermaid
graph TB
    subgraph "ND4J Factory Layer"
        Nd4j["Nd4j<br/>Main Factory Class"]
        NDArrayFactory["NDArrayFactory<br/>Array Creation"]
        OpExecutioner["OpExecutioner<br/>Operation Dispatch"]
    end
    
    subgraph "Array Abstractions"
        INDArray["INDArray<br/>Array Interface"]
        BaseNDArray["BaseNDArray<br/>Base Implementation"]
        DataBuffer["DataBuffer<br/>Raw Data Storage"]
    end
    
    subgraph "Operation Namespaces"
        NDMath["NDMath<br/>Mathematical Operations"]
        NDLinalg["NDLinalg<br/>Linear Algebra"]
        NDRandom["NDRandom<br/>Random Number Generation"]
        NDNN["NDNN<br/>Neural Network Operations"]
    end
    
    Nd4j --> NDArrayFactory
    Nd4j --> OpExecutioner
    Nd4j --> NDMath
    Nd4j --> NDLinalg
    Nd4j --> NDRandom
    Nd4j --> NDNN
    
    NDArrayFactory --> INDArray
    INDArray --> BaseNDArray
    BaseNDArray --> DataBuffer
```

The `Nd4j` class acts as a singleton factory providing static methods for array creation and operation execution. It manages the underlying backend selection and coordinates between Java and native implementations.

**Sources**: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:124-316](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java:106-146]()

## Array Implementation Architecture

The array system in ND4J is built around a layered architecture that separates high-level interfaces from low-level data management and enables seamless integration between Java and native code.

```mermaid
graph TB
    subgraph "Java Array Layer"
        INDArray_Interface["INDArray<br/>Primary Interface"]
        BaseNDArray_Impl["BaseNDArray<br/>Abstract Implementation"]
        ConcreteArrays["NDArray/JCublasNDArray<br/>Backend Implementations"]
    end
    
    subgraph "Data Management"
        DataBuffer_Interface["DataBuffer<br/>Buffer Interface"]
        BaseCpuDataBuffer["BaseCpuDataBuffer<br/>CPU Buffer"]
        BaseCudaDataBuffer["BaseCudaDataBuffer<br/>CUDA Buffer"]
    end
    
    subgraph "Shape Information"
        ShapeInfoProvider["ShapeInfoProvider<br/>Shape Metadata"]
        LongShapeDescriptor["LongShapeDescriptor<br/>Shape Description"]
        ArrayOptionsHelper["ArrayOptionsHelper<br/>Array Properties"]
    end
    
    subgraph "Native Integration"
        OpaqueNDArray["OpaqueNDArray<br/>JNI Bridge"]
        NativeOps["NativeOps<br/>Native Operations"]
    end
    
    INDArray_Interface --> BaseNDArray_Impl
    BaseNDArray_Impl --> ConcreteArrays
    BaseNDArray_Impl --> DataBuffer_Interface
    BaseNDArray_Impl --> ShapeInfoProvider
    DataBuffer_Interface --> BaseCpuDataBuffer
    DataBuffer_Interface --> BaseCudaDataBuffer
    ConcreteArrays --> OpaqueNDArray
    OpaqueNDArray --> NativeOps
```

The `BaseNDArray` class provides the core implementation of array operations, managing shape information, data buffers, and coordinate transformations. Each array maintains both host and device pointers when running on GPU backends.

**Sources**: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java:118-278](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/INDArray.java:44-127]()

## libnd4j Native Core

The libnd4j library provides the high-performance C++ implementation that handles the actual computational work. It implements optimized kernels for CPU and GPU execution while maintaining a unified interface.

```mermaid
graph TB
    subgraph "C++ NDArray Core"
        CPP_NDArray["sd::NDArray<br/>C++ Array Class"]
        DataBuffer_CPP["sd::DataBuffer<br/>Native Data Storage"]
        ShapeInfo["ShapeInfo<br/>Shape Metadata"]
    end
    
    subgraph "Memory Management"
        Workspace["sd::memory::Workspace<br/>Memory Pools"]
        LaunchContext["sd::LaunchContext<br/>Execution Context"]
        MemoryRegistrator["MemoryRegistrator<br/>Memory Tracking"]
    end
    
    subgraph "Operation Executors"
        NativeOpExecutioner["NativeOpExecutioner<br/>Operation Dispatch"]
        LoopKernels["Loop Kernels<br/>Optimized Loops"]
        BroadcastKernels["Broadcast Kernels<br/>Broadcasting Logic"]
    end
    
    subgraph "Backend Abstractions"
        AffinityManager["AffinityManager<br/>Device Management"]
        Environment["sd::Environment<br/>Runtime Configuration"]
    end
    
    CPP_NDArray --> DataBuffer_CPP
    CPP_NDArray --> ShapeInfo
    CPP_NDArray --> LaunchContext
    
    LaunchContext --> Workspace
    LaunchContext --> AffinityManager
    
    NativeOpExecutioner --> LoopKernels
    NativeOpExecutioner --> BroadcastKernels
    NativeOpExecutioner --> Environment
```

The C++ `NDArray` class provides the native implementation with optimized memory management and computation kernels. It supports both CPU and CUDA execution paths through template specialization and runtime dispatch.

**Sources**: [libnd4j/include/array/NDArray.hXX:212-310](), [libnd4j/include/array/NDArray.h:51-125]()

## Operation Execution Framework

The operation execution system provides a unified interface for dispatching operations to appropriate backend implementations while handling data type validation, memory management, and performance optimization.

```mermaid
graph TB
    subgraph "Java Execution Layer"
        OpExecutioner_Interface["OpExecutioner<br/>Execution Interface"]
        DefaultOpExecutioner["DefaultOpExecutioner<br/>Base Implementation"]
        NativeOpExecutioner_Java["NativeOpExecutioner<br/>CPU Implementation"]
        CudaExecutioner["CudaExecutioner<br/>CUDA Implementation"]
    end
    
    subgraph "Operation Context"
        OpContext["OpContext<br/>Execution Context"]
        CustomOp["CustomOp<br/>Custom Operations"]
        OpDescriptor["CustomOpDescriptor<br/>Operation Metadata"]
    end
    
    subgraph "Native Dispatch"
        NativeOps_Interface["NativeOps<br/>JNI Interface"]
        CPU_NativeOps["CPU NativeOps<br/>CPU Implementation"]
        CUDA_NativeOps["CUDA NativeOps<br/>GPU Implementation"]
    end
    
    OpExecutioner_Interface --> DefaultOpExecutioner
    DefaultOpExecutioner --> NativeOpExecutioner_Java
    DefaultOpExecutioner --> CudaExecutioner
    
    DefaultOpExecutioner --> OpContext
    OpContext --> CustomOp
    CustomOp --> OpDescriptor
    
    NativeOpExecutioner_Java --> CPU_NativeOps
    CudaExecutioner --> CUDA_NativeOps
    CPU_NativeOps --> NativeOps_Interface
    CUDA_NativeOps --> NativeOps_Interface
```

The execution framework provides a layered dispatch system where Java interfaces delegate to backend-specific implementations. The `OpContext` class manages execution parameters, memory allocation, and result handling.

**Sources**: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java:66-175](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/NativeOpExecutioner.java:72-128]()

## Backend Abstraction System

The backend system provides a unified interface for different computational backends while allowing platform-specific optimizations. This enables the same user code to run efficiently on both CPU and GPU systems.

```mermaid
graph TB
    subgraph "Backend Discovery"
        Nd4jBackend["Nd4jBackend<br/>Backend Interface"]
        BackendPriority["Backend Priority<br/>Selection Logic"]
        ServiceLoader["ServiceLoader<br/>Dynamic Loading"]
    end
    
    subgraph "CPU Backend"
        CpuBackend["CpuBackend<br/>CPU Implementation"]
        CpuNativeOps["CPU NativeOps<br/>Native Operations"]
        CpuTADManager["CpuTADManager<br/>Tensor Descriptor Manager"]
    end
    
    subgraph "CUDA Backend"
        CudaBackend["CudaBackend<br/>GPU Implementation"]
        CudaNativeOps["CUDA NativeOps<br/>GPU Operations"]
        AtomicAllocator["AtomicAllocator<br/>GPU Memory Manager"]
    end
    
    subgraph "Shared Infrastructure"
        TADManager_Interface["TADManager<br/>Tensor Access Interface"]
        DataBufferFactory["DataBufferFactory<br/>Buffer Creation"]
        ShapeInfoProvider_Interface["ShapeInfoProvider<br/>Shape Management"]
    end
    
    Nd4jBackend --> ServiceLoader
    ServiceLoader --> CpuBackend
    ServiceLoader --> CudaBackend
    
    CpuBackend --> CpuNativeOps
    CpuBackend --> CpuTADManager
    CudaBackend --> CudaNativeOps
    CudaBackend --> AtomicAllocator
    
    CpuTADManager --> TADManager_Interface
    AtomicAllocator --> TADManager_Interface
    
    CpuBackend --> DataBufferFactory
    CudaBackend --> DataBufferFactory
```

The backend abstraction allows the system to automatically select and configure the appropriate computational backend based on available hardware and user preferences. Each backend provides specialized implementations of core interfaces.

**Sources**: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java:37-95](), [libnd4j/include/legacy/cpu/NativeOps.cpp:68-200](), [libnd4j/include/legacy/cuda/NativeOps.cu:83-200]()

## Memory Management and Data Buffers

The memory management system handles efficient allocation and synchronization of array data across different memory spaces, particularly important for GPU backends where data may reside in both host and device memory.

```mermaid
graph TB
    subgraph "Buffer Interface Layer"
        DataBuffer_Interface["DataBuffer<br/>Buffer Interface"]
        BufferType["DataType<br/>Type System"]
        AllocationMode["AllocationMode<br/>Memory Strategy"]
    end
    
    subgraph "CPU Memory Management"
        BaseCpuDataBuffer_Class["BaseCpuDataBuffer<br/>CPU Buffer Implementation"]
        DirectMemory["Direct Memory<br/>Off-heap Allocation"]
        HeapMemory["Heap Memory<br/>On-heap Storage"]
    end
    
    subgraph "GPU Memory Management"
        BaseCudaDataBuffer_Class["BaseCudaDataBuffer<br/>CUDA Buffer Implementation"]
        HostMemory["Host Memory<br/>Pinned Memory"]
        DeviceMemory["Device Memory<br/>GPU VRAM"]
        AtomicAllocator_Class["AtomicAllocator<br/>Unified Memory Manager"]
    end
    
    subgraph "Memory Workspaces"
        MemoryWorkspace_Interface["MemoryWorkspace<br/>Scoped Allocation"]
        WorkspaceManager["MemoryWorkspaceManager<br/>Workspace Coordination"]
        DeallocatorService["DeallocatorService<br/>Cleanup Management"]
    end
    
    DataBuffer_Interface --> BufferType
    DataBuffer_Interface --> AllocationMode
    DataBuffer_Interface --> BaseCpuDataBuffer_Class
    DataBuffer_Interface --> BaseCudaDataBuffer_Class
    
    BaseCpuDataBuffer_Class --> DirectMemory
    BaseCpuDataBuffer_Class --> HeapMemory
    
    BaseCudaDataBuffer_Class --> HostMemory
    BaseCudaDataBuffer_Class --> DeviceMemory
    BaseCudaDataBuffer_Class --> AtomicAllocator_Class
    
    MemoryWorkspace_Interface --> WorkspaceManager
    WorkspaceManager --> DeallocatorService
```

The memory management system provides sophisticated allocation strategies including memory workspaces for scoped allocation, atomic allocators for GPU memory coordination, and deallocator services for asynchronous cleanup.

**Sources**: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:208-244](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java:110-166]()

## Native Operation Interface

The native operation interface provides the critical bridge between Java and C++ implementations, handling JNI marshalling, error propagation, and cross-platform compatibility.

```mermaid
graph TB
    subgraph "JNI Interface Layer"
        NativeOps_Java["NativeOps<br/>Java Interface"]
        OpaquePointers["Opaque Pointers<br/>Handle Management"]
        PointerPointer["PointerPointer<br/>Pointer Arrays"]
    end
    
    subgraph "Native Implementation"
        NativeOps_H["NativeOps.h<br/>C++ Header"]
        CPU_Implementation["CPU NativeOps.cpp<br/>CPU Implementation"]
        CUDA_Implementation["CUDA NativeOps.cu<br/>GPU Implementation"]
    end
    
    subgraph "Operation Categories"
        BasicOps["Basic Operations<br/>execTransform, execScalar"]
        ReductionOps["Reduction Operations<br/>execReduce, execIndexReduce"]
        BroadcastOps["Broadcast Operations<br/>execBroadcast"]
        CustomOps["Custom Operations<br/>execCustomOp"]
    end
    
    subgraph "Memory Operations"
        MemoryOps["Memory Operations<br/>mallocHost, mallocDevice"]
        BufferOps["Buffer Operations<br/>DataBuffer creation"]
        SyncOps["Synchronization<br/>Host/Device sync"]
    end
    
    NativeOps_Java --> OpaquePointers
    OpaquePointers --> PointerPointer
    
    NativeOps_Java --> NativeOps_H
    NativeOps_H --> CPU_Implementation
    NativeOps_H --> CUDA_Implementation
    
    CPU_Implementation --> BasicOps
    CPU_Implementation --> ReductionOps
    CPU_Implementation --> BroadcastOps
    CPU_Implementation --> CustomOps
    
    CUDA_Implementation --> MemoryOps
    CUDA_Implementation --> BufferOps
    CUDA_Implementation --> SyncOps
```

The native interface handles the complex task of marshalling data between Java and C++ while maintaining type safety and performance. It provides opaque handles for C++ objects and manages memory lifecycle across language boundaries.

**Sources**: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/NativeOps.java:34-94](), [libnd4j/include/legacy/NativeOps.h:71-162](), [libnd4j/include/legacy/cpu/NativeOps.cpp:88-200]()

---

