# Page: DeepLearning4J Overview

# DeepLearning4J Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-deploy-android-arm64.yml](.github/workflows/build-deploy-android-arm64.yml)
- [.github/workflows/build-deploy-android-x86_64.yml](.github/workflows/build-deploy-android-x86_64.yml)
- [.github/workflows/build-deploy-cross-platform.yml](.github/workflows/build-deploy-cross-platform.yml)
- [.github/workflows/build-deploy-linux-arm64.yml](.github/workflows/build-deploy-linux-arm64.yml)
- [.github/workflows/build-deploy-linux-x86_64.yml](.github/workflows/build-deploy-linux-x86_64.yml)
- [.github/workflows/build-deploy-mac.yml](.github/workflows/build-deploy-mac.yml)
- [.github/workflows/build-deploy-windows.yml](.github/workflows/build-deploy-windows.yml)
- [change-cuda-versions.sh](change-cuda-versions.sh)
- [codegen/blas-lapack-generator/pom.xml](codegen/blas-lapack-generator/pom.xml)
- [contrib/blas-lapack-generator/pom.xml](contrib/blas-lapack-generator/pom.xml)
- [libnd4j/pi_build.sh](libnd4j/pi_build.sh)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/INDArray.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/INDArray.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/scatter/ScatterAdd.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/scatter/ScatterAdd.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Gather.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Gather.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/comparison/CompareAndSet.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/comparison/CompareAndSet.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/custom/Standardize.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/custom/Standardize.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Environment.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Environment.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/indexing/NDArrayIndex.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/indexing/NDArrayIndex.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-platform/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-platform/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AllocationPoint.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AllocationPoint.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/CudaDeallocator.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/CudaDeallocator.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/src/main/java/org/nd4j/linalg/cpu/nativecpu/CpuEnvironment.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/src/main/java/org/nd4j/linalg/cpu/nativecpu/CpuEnvironment.java)
- [nd4j/nd4j-common/pom.xml](nd4j/nd4j-common/pom.xml)
- [nd4j/nd4j-onnxruntime/pom.xml](nd4j/nd4j-onnxruntime/pom.xml)
- [nd4j/nd4j-tensorflow-lite/pom.xml](nd4j/nd4j-tensorflow-lite/pom.xml)
- [nd4j/nd4j-tvm/pom.xml](nd4j/nd4j-tvm/pom.xml)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/AttributeValueType.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/AttributeValueType.kt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/ListNumberToNDArray.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/ListNumberToNDArray.kt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt](nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/MemoryMgrTest.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/MemoryMgrTest.java)
- [pom.xml](pom.xml)
- [release-specified-component.sh](release-specified-component.sh)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the DeepLearning4J ecosystem, covering its multi-layered architecture from high-level neural network APIs down to native computational backends. DeepLearning4J is a comprehensive deep learning library for the JVM that provides both high-level neural network abstractions and low-level mathematical operations through its integrated stack.

For detailed information about individual components: build system details are covered in [Build System](#2), core computational libraries in [Core Libraries](#3), automatic differentiation in [SameDiff: Automatic Differentiation](#4), hardware acceleration in [Backends and Hardware Acceleration](#5), and framework integration in [Model Import and Framework Integration](#6).

## High-Level Architecture

DeepLearning4J follows a layered architecture where high-level APIs are built upon increasingly lower-level computational foundations:

```mermaid
graph TB
    subgraph "High-Level APIs"
        DL4J["DeepLearning4j<br/>Neural Networks<br/>Training Loops"]
        SameDiff["SameDiff<br/>Computational Graphs<br/>Automatic Differentiation"]
        DataVec["DataVec<br/>Data Processing<br/>ETL Pipeline"]
    end
    
    subgraph "Core Mathematical Foundation"
        ND4J["ND4J<br/>N-Dimensional Arrays<br/>Mathematical Operations"]
        Nd4jFactory["Nd4j (Factory)<br/>Array Creation<br/>Backend Selection"]
        INDArrayAPI["INDArray Interface<br/>Array Operations<br/>Broadcasting"]
    end
    
    subgraph "Backend Abstraction Layer"
        OpExecutioner["OpExecutioner<br/>Operation Dispatch<br/>Context Management"]
        BackendFactory["Backend Factory<br/>CPU/CUDA Selection<br/>Platform Detection"]
        NativeOps["NativeOps<br/>JNI Bridge<br/>Memory Management"]
    end
    
    subgraph "Native Implementation"
        LibND4J["libnd4j<br/>C++ Core Library<br/>High-Performance Kernels"]
        CPUBackend["CPU Backend<br/>OpenBLAS Integration<br/>SIMD Optimizations"]
        CUDABackend["CUDA Backend<br/>GPU Operations<br/>cuBLAS/cuDNN"]
    end
    
    DL4J --> ND4J
    SameDiff --> ND4J
    DataVec --> ND4J
    ND4J --> Nd4jFactory
    ND4J --> INDArrayAPI
    Nd4jFactory --> OpExecutioner
    INDArrayAPI --> OpExecutioner
    OpExecutioner --> BackendFactory
    OpExecutioner --> NativeOps
    BackendFactory --> LibND4J
    NativeOps --> LibND4J
    LibND4J --> CPUBackend
    LibND4J --> CUDABackend
```

Sources: [pom.xml:59-67](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:124-250]()

## Core Components and Module Structure

The project is organized as a multi-module Maven project with distinct responsibilities:

```mermaid
graph LR
    subgraph "Main Modules"
        ND4J["nd4j<br/>Mathematical Foundation"]
        DL4J["deeplearning4j<br/>Neural Networks"]
        DataVec["datavec<br/>Data Processing"]
        Python4J["python4j<br/>Python Integration"]
        OmniHub["omnihub<br/>Model Hub"]
        CodeGen["codegen<br/>Code Generation"]
    end
    
    subgraph "ND4J Internal Structure"
        ND4JAPI["nd4j-api<br/>Core Interfaces"]
        ND4JNative["nd4j-native<br/>CPU Backend"]
        ND4JCUDA["nd4j-cuda<br/>GPU Backend"]
        ND4JNativePreset["nd4j-native-preset<br/>Native Dependencies"]
    end
    
    subgraph "Key Interfaces"
        Nd4jClass["Nd4j.java<br/>Main Factory"]
        INDArrayInterface["INDArray.java<br/>Array Interface"]  
        BaseNDArrayClass["BaseNDArray.java<br/>Implementation"]
        SameDiffClass["SameDiff.java<br/>Auto Differentiation"]
    end
    
    ND4J --> ND4JAPI
    ND4J --> ND4JNative
    ND4J --> ND4JCUDA
    ND4J --> ND4JNativePreset
    
    ND4JAPI --> Nd4jClass
    ND4JAPI --> INDArrayInterface
    ND4JAPI --> BaseNDArrayClass
    ND4JAPI --> SameDiffClass
    
    DL4J --> ND4J
    DataVec --> ND4J
    Python4J --> ND4J
```

Sources: [pom.xml:59-67](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:34-36](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml:35-37]()

## Backend System and Hardware Abstraction

The system provides a sophisticated backend abstraction that supports multiple hardware targets through a unified interface:

```mermaid
graph TB
    subgraph "Backend Selection"
        Nd4jBackend["Nd4jBackend<br/>ServiceLoader Discovery<br/>Priority Selection"]
        CPUBackendImpl["CPU Backend<br/>nd4j-native"]
        CUDABackendImpl["CUDA Backend<br/>nd4j-cuda-12.3"]
    end
    
    subgraph "Memory Management"
        DataBuffer["DataBuffer<br/>Raw Memory Storage<br/>Type-specific Buffers"]
        HostMemory["Host Memory<br/>System RAM<br/>CPU Accessible"]
        DeviceMemory["Device Memory<br/>GPU VRAM<br/>CUDA Accessible"]
        AtomicAllocator["AtomicAllocator<br/>Unified Memory Management<br/>Host/Device Sync"]
    end
    
    subgraph "Operation Execution"
        OpExecutionerClass["OpExecutioner<br/>Operation Dispatch<br/>Context Management"]
        NativeOpsClass["NativeOps<br/>JNI Bridge<br/>Error Handling"]
        LaunchContext["LaunchContext<br/>Execution Environment<br/>Device Streams"]
    end
    
    subgraph "Platform-Specific Libraries"
        OpenBLAS["OpenBLAS<br/>CPU Linear Algebra<br/>SIMD Optimizations"]
        cuBLAS["cuBLAS<br/>GPU Linear Algebra"]
        cuDNN["cuDNN<br/>Deep Learning Primitives"]
        LibND4JCpp["libnd4j<br/>C++ Implementation<br/>Cross-platform Kernels"]
    end
    
    Nd4jBackend --> CPUBackendImpl
    Nd4jBackend --> CUDABackendImpl
    
    CPUBackendImpl --> DataBuffer
    CUDABackendImpl --> DataBuffer
    DataBuffer --> HostMemory
    DataBuffer --> DeviceMemory
    DataBuffer --> AtomicAllocator
    
    OpExecutionerClass --> NativeOpsClass
    OpExecutionerClass --> LaunchContext
    NativeOpsClass --> LibND4JCpp
    
    CPUBackendImpl --> OpenBLAS
    CUDABackendImpl --> cuBLAS
    CUDABackendImpl --> cuDNN
    LibND4JCpp --> OpenBLAS
    LibND4JCpp --> cuBLAS
    LibND4JCpp --> cuDNN
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java:1-20](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:52-53](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml:48-49]()

## Multi-Platform Build System

DeepLearning4J maintains an extensive cross-platform build system that supports compilation for numerous target platforms and architectures:

| Platform | Architecture | Backend Support | Build Workflow |
|----------|-------------|-----------------|-----------------|
| Linux | x86_64 | CPU, CUDA | build-deploy-linux-x86_64.yml |
| Windows | x86_64 | CPU, CUDA | build-deploy-windows.yml |
| macOS | x86_64 | CPU | build-deploy-mac.yml |
| Linux | ARM64 | CPU, ARM Compute | build-deploy-linux-arm64.yml |
| Android | ARM64 | CPU, ARM Compute | build-deploy-android-arm64.yml |
| Android | x86_64 | CPU, OneDNN | build-deploy-android-x86_64.yml |

The build system uses GitHub Actions with matrix builds to handle different configurations:

```mermaid
graph LR
    subgraph "Build Matrix Configuration"
        HelperMatrix["Helper Libraries<br/>[onednn, armcompute, '']"]
        ExtensionMatrix["CPU Extensions<br/>[avx2, avx512, '']"]
        PlatformMatrix["Target Platforms<br/>[linux-x86_64, windows-x86_64, etc.]"]
    end
    
    subgraph "Build Process"
        LibND4JBuild["libnd4j Build<br/>CMake + Native Compilation"]
        MavenBuild["Maven Build<br/>Java Compilation + Packaging"]
        PlatformJARs["Platform-specific JARs<br/>nd4j-native-{platform}"]
    end
    
    subgraph "Deployment Targets"
        SnapshotRepo["Snapshot Repository<br/>Development Builds"]
        CentralRepo["Maven Central<br/>Release Builds"]
        GitHubPackages["GitHub Packages<br/>CI Artifacts"]
    end
    
    HelperMatrix --> LibND4JBuild
    ExtensionMatrix --> LibND4JBuild
    PlatformMatrix --> LibND4JBuild
    
    LibND4JBuild --> MavenBuild
    MavenBuild --> PlatformJARs
    
    PlatformJARs --> SnapshotRepo
    PlatformJARs --> CentralRepo
    PlatformJARs --> GitHubPackages
```

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:60-62](), [.github/workflows/build-deploy-windows.yml:59-61](), [.github/workflows/build-deploy-android-arm64.yml:59-61]()

## Key Programming Interfaces

The main entry points for developers using DeepLearning4J are structured through several key classes and interfaces:

```mermaid
graph TB
    subgraph "Primary API Entry Points"
        Nd4jClass["Nd4j<br/>Static Factory Methods<br/>Backend Configuration"]
        SameDiffClass["SameDiff<br/>Computational Graph Builder<br/>Automatic Differentiation"]
        INDArrayInterface["INDArray<br/>N-dimensional Array Interface<br/>Mathematical Operations"]
    end
    
    subgraph "Operation Namespaces"
        NDMath["Nd4j.math<br/>Mathematical Operations"]
        NDRandom["Nd4j.random<br/>Random Number Generation"]
        NDNN["Nd4j.nn<br/>Neural Network Operations"]
        NDLinalg["Nd4j.linalg<br/>Linear Algebra Operations"]
    end
    
    subgraph "SameDiff Operation Builders"
        SDMath["SameDiff.math<br/>Graph Math Operations"]
        SDNN["SameDiff.nn<br/>Graph Neural Network Ops"]
        SDCNN["SameDiff.cnn<br/>Convolutional Operations"]
        SDLoss["SameDiff.loss<br/>Loss Functions"]
    end
    
    subgraph "Core Implementation"
        BaseNDArrayClass["BaseNDArray<br/>Array Implementation<br/>Memory Management"]
        DifferentialFunctionClass["DifferentialFunction<br/>Operation Base Class<br/>Gradient Computation"]
        DynamicCustomOpClass["DynamicCustomOp<br/>Custom Operation Framework<br/>Native Integration"]
    end
    
    Nd4jClass --> NDMath
    Nd4jClass --> NDRandom
    Nd4jClass --> NDNN
    Nd4jClass --> NDLinalg
    Nd4jClass --> INDArrayInterface
    
    SameDiffClass --> SDMath
    SameDiffClass --> SDNN
    SameDiffClass --> SDCNN
    SameDiffClass --> SDLoss
    
    INDArrayInterface --> BaseNDArrayClass
    SameDiffClass --> DifferentialFunctionClass
    DifferentialFunctionClass --> DynamicCustomOpClass
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:129-174](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:179-213](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java:53-130]()

## Memory Management and Array Lifecycle

DeepLearning4J implements sophisticated memory management to handle both CPU and GPU memory efficiently:

```mermaid
graph TB
    subgraph "Array Creation and Management"
        ArrayCacheMemoryMgr["ArrayCacheMemoryMgr<br/>Memory Pool Management<br/>LRU Cache Strategy"]
        NDArrayFactory["NDArrayFactory<br/>Array Creation<br/>Backend Selection"]
        ShapeInfoProvider["ShapeInfoProvider<br/>Shape Metadata<br/>Memory Layout"]
    end
    
    subgraph "Memory Allocation"
        DataBufferFactory["DataBufferFactory<br/>Buffer Allocation<br/>Type-specific Creation"]
        MemoryWorkspace["MemoryWorkspace<br/>Scoped Allocation<br/>Memory Reuse"]
        AtomicAllocatorClass["AtomicAllocator<br/>Unified Memory Management<br/>Host/Device Synchronization"]
    end
    
    subgraph "Array Implementation Hierarchy"
        INDArrayInterface["INDArray Interface<br/>Public API Contract"]
        BaseNDArrayImpl["BaseNDArray<br/>Core Implementation<br/>Memory Lifecycle"]
        EventLogging["NDArray Event Logging<br/>Allocation Tracking<br/>Performance Profiling"]
    end
    
    subgraph "Backend-Specific Memory"
        CPUMemory["CPU Memory<br/>System RAM<br/>OpenBLAS Buffers"]
        CUDAMemory["CUDA Memory<br/>GPU VRAM<br/>Unified Memory"]
        AllocationPoint["AllocationPoint<br/>Memory Metadata<br/>Sync State Tracking"]
    end
    
    ArrayCacheMemoryMgr --> NDArrayFactory
    NDArrayFactory --> DataBufferFactory
    NDArrayFactory --> ShapeInfoProvider
    DataBufferFactory --> MemoryWorkspace
    DataBufferFactory --> AtomicAllocatorClass
    
    NDArrayFactory --> INDArrayInterface
    INDArrayInterface --> BaseNDArrayImpl
    BaseNDArrayImpl --> EventLogging
    
    AtomicAllocatorClass --> CPUMemory
    AtomicAllocatorClass --> CUDAMemory
    AtomicAllocatorClass --> AllocationPoint
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:51-80](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java:110-170]()

The DeepLearning4J ecosystem provides a comprehensive, cross-platform deep learning framework with sophisticated memory management, multi-backend support, and extensive build automation. Its layered architecture allows developers to work at different levels of abstraction while maintaining high performance through native implementations and hardware acceleration.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-deploy-android-arm64.yml](.github/workflows/build-deploy-android-arm64.yml)
- [.github/workflows/build-deploy-android-x86_64.yml](.github/workflows/build-deploy-android-x86_64.yml)
- [.github/workflows/build-deploy-cross-platform.yml](.github/workflows/build-deploy-cross-platform.yml)
- [.github/workflows/build-deploy-linux-arm64.yml](.github/workflows/build-deploy-linux-arm64.yml)
- [.github/workflows/build-deploy-linux-x86_64.yml](.github/workflows/build-deploy-linux-x86_64.yml)
- [.github/workflows/build-deploy-mac.yml](.github/workflows/build-deploy-mac.yml)
- [.github/workflows/build-deploy-windows.yml](.github/workflows/build-deploy-windows.yml)
- [ADRs/0032- CPP Debugging.md](ADRs/0032- CPP Debugging.md)
- [change-cuda-versions.sh](change-cuda-versions.sh)
- [codegen/blas-lapack-generator/pom.xml](codegen/blas-lapack-generator/pom.xml)
- [contrib/blas-lapack-generator/pom.xml](contrib/blas-lapack-generator/pom.xml)
- [libnd4j/CMakeLists.txt](libnd4j/CMakeLists.txt)
- [libnd4j/CMakePresets.json](libnd4j/CMakePresets.json)
- [libnd4j/buildnativeoperations.sh](libnd4j/buildnativeoperations.sh)
- [libnd4j/include/build_info.cpp](libnd4j/include/build_info.cpp)
- [libnd4j/include/config.h.in](libnd4j/include/config.h.in)
- [libnd4j/include/exceptions/impl/graph_exception.cpp](libnd4j/include/exceptions/impl/graph_exception.cpp)
- [libnd4j/include/helpers/shape.h](libnd4j/include/helpers/shape.h)
- [libnd4j/include/math/platformmath.h](libnd4j/include/math/platformmath.h)
- [libnd4j/include/math/templatemath.h](libnd4j/include/math/templatemath.h)
- [libnd4j/include/ops/declarable/generic/shape/shape.cpp](libnd4j/include/ops/declarable/generic/shape/shape.cpp)
- [libnd4j/include/types/types.h](libnd4j/include/types/types.h)
- [libnd4j/pi_build.sh](libnd4j/pi_build.sh)
- [libnd4j/pom.xml](libnd4j/pom.xml)
- [libnd4j/tests_cpu/layers_tests/CMakeLists.txt](libnd4j/tests_cpu/layers_tests/CMakeLists.txt)
- [libnd4j/tests_cpu/libnd4j_tests/CMakeLists.txt](libnd4j/tests_cpu/libnd4j_tests/CMakeLists.txt)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-platform/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-platform/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml)
- [nd4j/nd4j-common/pom.xml](nd4j/nd4j-common/pom.xml)
- [nd4j/nd4j-onnxruntime/pom.xml](nd4j/nd4j-onnxruntime/pom.xml)
- [nd4j/nd4j-tensorflow-lite/pom.xml](nd4j/nd4j-tensorflow-lite/pom.xml)
- [nd4j/nd4j-tvm/pom.xml](nd4j/nd4j-tvm/pom.xml)
- [pom.xml](pom.xml)
- [release-specified-component.sh](release-specified-component.sh)

</details>



The DeepLearning4J (DL4J) build system is responsible for compiling and packaging the entire codebase, including both JVM components and native C++/CUDA code, across multiple platforms and hardware configurations. This document explains the architecture and components of the build system, focusing on how it manages cross-platform builds, native code compilation, and continuous integration workflows.

For information about specific components built by this system, see [Core Libraries](#3) and [Backends and Hardware Acceleration](#5).

## Overview

DeepLearning4J uses a comprehensive multi-layered build system combining Maven for JVM components with CMake for native C++/CUDA libraries. The system orchestrates builds across multiple platforms through GitHub Actions workflows and specialized build scripts.

**Key Build System Components:**

- **Maven Multi-Module Project**: Manages Java/Kotlin code, dependencies, and packaging
- **CMake Native Build**: Compiles `libnd4j` C++ library with platform-specific optimizations  
- **JavaCPP Integration**: Bridges Java and native code through automated JNI generation
- **GitHub Actions Matrix**: Parallelizes builds across platforms and configurations
- **Release Management**: Automated versioning and deployment to Maven repositories

**Supported Configurations:**

1. **Platforms**: Linux, Windows, macOS, Android, iOS
2. **Architectures**: x86_64, ARM32, ARM64, POWER
3. **Backends**: CPU (OpenBLAS), CUDA 11.x/12.x
4. **Optimizations**: AVX2, AVX512, oneDNN, ARM Compute Library

```mermaid
graph TD
    subgraph "Build System Architecture"
        RootPOM["pom.xml<br/>(Root Project)"] --> ND4JModule["nd4j module"]
        RootPOM --> DatavecModule["datavec module"] 
        RootPOM --> DL4JModule["deeplearning4j module"]
        RootPOM --> LibND4JModule["libnd4j module"]
        
        ND4JModule --> ND4JNative["nd4j-native"]
        ND4JModule --> ND4JCUDA["nd4j-cuda-12.3"]
        
        LibND4JModule --> CMakeLists["CMakeLists.txt"]
        CMakeLists --> BuildScript["buildnativeoperations.sh"]
        
        ND4JNative --> JavaCPP["javacpp-maven-plugin"]
        ND4JCUDA --> JavaCPP
        JavaCPP --> NativePresets["native-preset modules"]
        
        GitHubActions[".github/workflows/"] --> LinuxWorkflow["build-deploy-linux-x86_64.yml"]
        GitHubActions --> WindowsWorkflow["build-deploy-windows.yml"]
        GitHubActions --> MacWorkflow["build-deploy-mac.yml"]
        GitHubActions --> AndroidWorkflow["build-deploy-android-*.yml"]
        
        BuildScript --> LibND4JBinary["libnd4j shared libraries"]
        NativePresets --> PlatformJars["Platform-specific JARs"]
    end
```

Sources: [pom.xml:59-67](), [libnd4j/CMakeLists.txt:19-30](), [libnd4j/buildnativeoperations.sh:22-50](), [.github/workflows/build-deploy-linux-x86_64.yml:1-54]()

## Maven Build Configuration

Maven serves as the primary build orchestrator, managing the multi-module project structure, dependency resolution, and integration with native code compilation. The build system leverages Maven profiles extensively to handle platform-specific configurations.

**Module Structure**

```mermaid
graph TD
    subgraph "Maven Module Hierarchy"
        RootPOM["deeplearning4j<br/>(org.eclipse.deeplearning4j)"] --> ND4JModule["nd4j"]
        RootPOM --> DatavecModule["datavec"] 
        RootPOM --> DL4JModule["deeplearning4j"]
        RootPOM --> Python4JModule["python4j"]
        RootPOM --> OmnihubModule["omnihub"]
        RootPOM --> ResourcesModule["resources"]
        RootPOM --> CodegenModule["codegen"]
        
        ND4JModule --> ND4JBackends["nd4j-backends"]
        ND4JBackends --> BackendImpls["nd4j-backend-impls"]
        BackendImpls --> ND4JNative["nd4j-native"]
        BackendImpls --> ND4JCUDA["nd4j-cuda-12.3"]
        
        ND4JNative --> ND4JNativePreset["nd4j-native-preset"]
        ND4JNative --> ND4JNativeAPI["nd4j-native-api"]
        ND4JCUDA --> ND4JCUDAPreset["nd4j-cuda-12.3-preset"]
        
        RootPOM --> LibND4J["libnd4j<br/>(Native Library)"]
    end
```

**Key Maven Properties**

The root POM defines critical build properties:

| Property | Purpose | Default Value |
|----------|---------|---------------|
| `javacpp.version` | JavaCPP framework version | 1.5.11 |
| `javacpp.platform` | Target platform identifier | Auto-detected |
| `libnd4j.buildthreads` | Native compilation parallelism | CPU count |
| `libnd4j.chip` | Backend type (cpu/cuda) | cpu |
| `libnd4j.platform` | Platform classifier | `${javacpp.platform}` |
| `cuda.version` | CUDA toolkit version | 12.3 |
| `openblas.version` | OpenBLAS version | 0.3.28 |

**Maven Profiles for Platform Support**

```mermaid
graph LR
    subgraph "Maven Profiles"
        CPUProfile["cpu profile"] --> OpenBLAS["OpenBLAS dependency"]
        CUDAProfile["cuda profile"] --> CUDADeps["CUDA dependencies"]
        
        OSProfiles["OS-specific profiles"] --> LinuxProfile["linux profile"]
        OSProfiles --> WindowsProfile["windows profile"] 
        OSProfiles --> MacProfile["macos profile"]
        OSProfiles --> AndroidProfile["android profile"]
        
        OptProfiles["Optimization profiles"] --> AVX2Profile["avx2 profile"]
        OptProfiles --> AVX512Profile["avx512 profile"]
        OptProfiles --> OneDNNProfile["onednn profile"]
        
        ReleaseProfiles["Release profiles"] --> SnapshotProfile["snapshot deployment"]
        ReleaseProfiles --> ReleaseProfile["release deployment"]
        ReleaseProfiles --> CentralProfile["central repository"]
    end
```

**Critical Maven Plugins**

1. **JavaCPP Maven Plugin**: Handles native code integration and JNI generation
2. **Maven Compiler Plugin**: Compiles Java/Kotlin sources with Java 11 target
3. **Maven Surefire Plugin**: Executes tests with platform-specific configurations
4. **Central Publishing Plugin**: Manages deployment to Maven Central
5. **Git Commit ID Plugin**: Embeds build metadata

Sources: [pom.xml:59-67](), [pom.xml:86-252](), [pom.xml:313-684](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:28-87]()

## Native Library Build (CMake)

The `libnd4j` native library is built using CMake, providing cross-platform compilation with extensive optimization options. The build system supports multiple backends, architectures, and hardware-specific optimizations.

**CMake Build Configuration**

```mermaid
graph TD
    subgraph "CMake Build Process"
        CMakeLists["CMakeLists.txt<br/>(Root Configuration)"] --> OptionsConfig["Build Options"]
        CMakeLists --> PlatformDetect["Platform Detection"]
        CMakeLists --> ArchDetect["Architecture Detection"]
        
        OptionsConfig --> SD_CPU["SD_CPU option"]
        OptionsConfig --> SD_CUDA["SD_CUDA option"]
        OptionsConfig --> SD_BUILD_TESTS["SD_BUILD_TESTS option"]
        OptionsConfig --> SD_SANITIZE["SD_SANITIZE option"]
        
        PlatformDetect --> SD_APPLE_BUILD["SD_APPLE_BUILD"]
        PlatformDetect --> SD_ARM_BUILD["SD_ARM_BUILD"]
        PlatformDetect --> SD_ANDROID_BUILD["SD_ANDROID_BUILD"]
        PlatformDetect --> SD_IOS_BUILD["SD_IOS_BUILD"]
        
        ArchDetect --> SD_ARCH["SD_ARCH variable"]
        SD_ARCH --> x86_64_Config["x86-64 config"]
        SD_ARCH --> ARM_Config["ARM config (armv7/armv8)"]
        SD_ARCH --> POWER_Config["POWER config"]
        
        CompilerConfig["Compiler Configuration"] --> GNU_Flags["GNU GCC flags"]
        CompilerConfig --> Clang_Flags["Clang flags"]
        CompilerConfig --> MSVC_Flags["MSVC flags"]
        CompilerConfig --> NVCC_Flags["NVCC CUDA flags"]
        
        OptConfig["Optimization Config"] --> SD_EXTENSION["SD_EXTENSION"]
        SD_EXTENSION --> AVX2_Build["AVX2 build"]
        SD_EXTENSION --> AVX512_Build["AVX512 build"]
        
        HelperConfig["Helper Libraries"] --> SD_HELPER["SD_HELPER variable"]
        SD_HELPER --> oneDNN_Integration["oneDNN integration"]
        SD_HELPER --> ArmCompute_Integration["ARM Compute integration"]
        
        FinalBuild["Compilation & Linking"] --> SharedLib["libnd4jcpu.so/dll/dylib"]
        FinalBuild --> CUDALib["libnd4jcuda.so/dll/dylib"]
    end
```

**Build Entry Points**

The build system provides multiple entry points for different scenarios:

| Script | Purpose | Key Parameters |
|--------|---------|----------------|
| `buildnativeoperations.sh` | Main build script | `-o platform`, `-c chip`, `-a arch`, `-h helper` |
| `pi_build.sh` | Cross-compilation for ARM/Android | `-a arch`, `-m mvn` |
| Maven integration | Java-triggered builds | `libnd4j.chip`, `libnd4j.platform` |

**Build Script Command Line Options**

```mermaid
graph LR
    subgraph "buildnativeoperations.sh Parameters"
        Platform["-o platform"] --> LinuxOpt["linux-x86_64"]
        Platform --> WindowsOpt["windows-x86_64"] 
        Platform --> AndroidOpt["android-arm64"]
        
        Chip["-c chip"] --> CPUChip["cpu"]
        Chip --> CUDAChip["cuda"]
        
        Helper["-h helper"] --> OneDNNHelper["onednn"]
        Helper --> ArmComputeHelper["armcompute"]
        Helper --> CuDNNHelper["cudnn"]
        
        Extension["-e extension"] --> AVX2Ext["avx2"]
        Extension --> AVX512Ext["avx512"]
        
        BuildType["-b build-type"] --> DebugBuild["debug"]
        BuildType --> ReleaseBuild["release"]
    end
```

**Platform-Specific Configurations**

The CMake system automatically configures platform-specific settings:

- **Linux**: Uses GCC/Clang with OpenBLAS integration
- **Windows**: Supports both MinGW and MSVC compilers
- **macOS**: Handles both Intel and Apple Silicon architectures
- **Android**: Cross-compiles using Android NDK toolchain
- **iOS**: Static library builds for iOS deployment

**Generated Operations Framework**

CMake generates platform-optimized operation implementations through template instantiation:

```mermaid
graph TD
    subgraph "Operation Generation"
        Templates["C++ Templates<br/>(.cpp.in files)"] --> GenFunction["genCompilation() function"]
        GenFunction --> TypeExpansion["Type-specific expansion"]
        
        TypeExpansion --> SD_FLOAT_TYPES_GEN["SD_FLOAT_TYPES_GEN"]
        TypeExpansion --> SD_INTEGER_TYPES_GEN["SD_INTEGER_TYPES_GEN"] 
        TypeExpansion --> SD_COMMON_TYPES_GEN["SD_COMMON_TYPES_GEN"]
        
        ConfigureFile["configure_file() CMake"] --> GeneratedSources["Generated .cpp files"]
        GeneratedSources --> CompilationUnits["Platform-optimized binaries"]
    end
```

Sources: [libnd4j/CMakeLists.txt:19-84](), [libnd4j/buildnativeoperations.sh:98-243](), [libnd4j/CMakeLists.txt:505-580](), [libnd4j/pi_build.sh:22-66]()

## Cross-Platform Build Support

DeepLearning4J supports a wide range of platforms through dedicated build configurations and cross-compilation tools:

| Platform | Architecture | Build File | Special Considerations |
|----------|--------------|------------|------------------------|
| Linux    | x86_64       | build-deploy-linux-x86_64.yml | Primary development platform |
| Linux    | ARM64        | build-deploy-linux-arm64.yml  | Uses cross-compilation |
| Linux    | ARM32        | build-deploy-linux-arm32.yml  | Uses cross-compilation |
| Windows  | x86_64       | build-deploy-windows.yml      | Uses MSYS2 environment |
| macOS    | x86_64       | build-deploy-mac.yml          | Uses homebrew dependencies |
| Android  | ARM32        | build-deploy-android-arm32.yml | Uses Android NDK |
| Android  | ARM64        | build-deploy-android-arm64.yml | Uses Android NDK |
| Android  | x86          | build-deploy-android-x86.yml   | Uses Android NDK |
| Android  | x86_64       | build-deploy-android-x86_64.yml | Uses Android NDK |

For each platform, the build system:
1. Sets up the appropriate compiler toolchain
2. Configures platform-specific dependencies
3. Adjusts build flags for optimal performance
4. Packages the results in platform-specific artifacts

Cross-compilation is heavily utilized for ARM and Android targets, with toolchains being automatically downloaded and configured as part of the build process.

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:1-252](/.github/workflows/build-deploy-linux-x86_64.yml:1-252), [.github/workflows/build-deploy-windows.yml:1-236](/.github/workflows/build-deploy-windows.yml:1-236), [.github/workflows/build-deploy-mac.yml:1-230](/.github/workflows/build-deploy-mac.yml:1-230), [.github/workflows/build-deploy-android-arm64.yml:1-175](/.github/workflows/build-deploy-android-arm64.yml:1-175)

## Build Matrix

The build system uses a matrix approach to efficiently build multiple configurations. Each build workflow defines a matrix with the following dimensions:

```mermaid
graph TD
    subgraph "Build Matrix"
        Platform["Platform"] --> Linux["Linux"]
        Platform --> Windows["Windows"]
        Platform --> MacOS["macOS"]
        Platform --> Android["Android"]
        
        Architecture["Architecture"] --> x86_64["x86_64"]
        Architecture --> ARM32["ARM32"]
        Architecture --> ARM64["ARM64"]
        
        Helper["Helper Library"] --> None["None"]
        Helper --> OneDNN["oneDNN"]
        
        Extension["CPU Extension"] --> NoExt["None"]
        Extension --> AVX2["AVX2"]
        Extension --> AVX512["AVX512"]
        
        Backend["Backend"] --> CPU["CPU (OpenBLAS)"]
        Backend --> CUDA["CUDA"]
    end
    
    Platform --> BuildJob["Build Job"]
    Architecture --> BuildJob
    Helper --> BuildJob
    Extension --> BuildJob
    Backend --> BuildJob
    
    BuildJob --> Artifact["Platform-specific Artifact"]
```

This matrix approach allows the build system to:
1. Parallelize builds across multiple configurations
2. Share common setup and build steps
3. Ensure consistent build environments
4. Efficiently manage build resources

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:57-105](/.github/workflows/build-deploy-linux-x86_64.yml:57-105), [.github/workflows/build-deploy-windows.yml:55-104](/.github/workflows/build-deploy-windows.yml:55-104)

## GitHub Actions Workflows

The project uses GitHub Actions for automated multi-platform builds, testing, and deployment. Each workflow targets specific platform and architecture combinations using build matrices.

**Workflow Structure**

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        WorkflowDispatch["workflow_dispatch trigger"] --> InputParams["Build Parameters"]
        InputParams --> BuildThreads["buildThreads"]
        InputParams --> DeployStaging["deployToReleaseStaging"]
        InputParams --> ReleaseVersion["releaseVersion"]
        InputParams --> SnapshotVersion["snapshotVersion"]
        InputParams --> ServerId["serverId (central)"]
        
        PlatformWorkflows["Platform Workflows"] --> LinuxWorkflow["build-deploy-linux-x86_64.yml"]
        PlatformWorkflows --> WindowsWorkflow["build-deploy-windows.yml"]
        PlatformWorkflows --> MacWorkflow["build-deploy-mac.yml"]
        PlatformWorkflows --> AndroidARM64["build-deploy-android-arm64.yml"]
        PlatformWorkflows --> AndroidX86["build-deploy-android-x86_64.yml"]
        PlatformWorkflows --> LinuxARM64["build-deploy-linux-arm64.yml"]
        
        BuildMatrix["Build Matrix"] --> HelperMatrix["helper: [onednn, armcompute, '']"]
        BuildMatrix --> ExtensionMatrix["extension: [avx2, avx512, '']"]
        
        StepSequence["Workflow Steps"] --> EnvSetup["Environment Setup"]
        StepSequence --> DepsInstall["Dependencies Installation"]
        StepSequence --> JavaSetup["Java 11 Setup"]
        StepSequence --> NativeBuild["Native Library Build"]
        StepSequence --> MavenBuild["Maven Build & Deploy"]
    end
```

**Platform-Specific Workflow Details**

| Workflow File | Target Platform | Key Features |
|---------------|-----------------|---------------|
| `build-deploy-linux-x86_64.yml` | Linux x86_64 | Primary platform, full matrix |
| `build-deploy-windows.yml` | Windows x86_64 | MSYS2 environment, MinGW toolchain |
| `build-deploy-mac.yml` | macOS x86_64/ARM64 | Homebrew dependencies, Xcode tools |
| `build-deploy-android-arm64.yml` | Android ARM64 | Android NDK r21d, ARM Compute Library |
| `build-deploy-android-x86_64.yml` | Android x86_64 | Android NDK r26d, oneDNN support |
| `build-deploy-linux-arm64.yml` | Linux ARM64 | Native ARM64 runners |

**Workflow Matrix Configuration**

```mermaid
graph LR
    subgraph "Build Matrix Dimensions"
        HelperDim["Helper Libraries"] --> OneDNNHelper["onednn"]
        HelperDim --> ArmComputeHelper["armcompute"]
        HelperDim --> NoHelper["'' (none)"]
        
        ExtensionDim["CPU Extensions"] --> AVX2Ext["avx2"]
        ExtensionDim --> AVX512Ext["avx512"]
        ExtensionDim --> NoExt["'' (none)"]
        
        PlatformDim["Platform Variants"] --> BaseClassifier["linux-x86_64"]
        PlatformDim --> HelperClassifier["linux-x86_64-onednn"]
        PlatformDim --> ExtClassifier["linux-x86_64-avx2"]
        PlatformDim --> CombinedClassifier["linux-x86_64-onednn-avx2"]
    end
```

**Dependency Installation Actions**

The workflows use custom composite actions for dependency management:

- `.github/actions/set-linux-distro-version`: Detects Linux distribution
- `.github/actions/update-deps-linux`: Installs system dependencies
- `.github/actions/install-protobuf-linux`: Builds Protocol Buffers from source
- `.github/actions/install-cmake-linux`: Installs latest CMake

**Maven Command Generation**

Each workflow dynamically generates Maven commands based on matrix parameters:

```bash
# Example from linux-x86_64 workflow
mvn ${{ matrix.mvn_ext }} -pl :nd4j-native,:nd4j-native-preset,:libnd4j \
  -Pcpu -Dlibnd4j.buildthreads=${{ matrix.build_threads }} \
  -Djavacpp.platform=linux-x86_64 \
  -Dlibnd4j.helper=${{ matrix.helper }} \
  -Dlibnd4j.extension=${{ matrix.extension }} \
  --also-make --batch-mode deploy -DskipTests
```

**Release Management Integration**

Workflows integrate with `release-specified-component.sh` for release builds:

```bash
if [ "$PERFORM_RELEASE" == 1 ]; then
    bash ${GITHUB_WORKSPACE}/release-specified-component.sh \
      "${RELEASE_VERSION}" "${SNAPSHOT_VERSION}" "${RELEASE_REPO_ID}" "${command}"
else
    eval "${COMMAND}"
fi
```

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:1-54](), [.github/workflows/build-deploy-linux-x86_64.yml:127-151](), [.github/workflows/build-deploy-windows.yml:187-221](), [.github/workflows/build-deploy-android-arm64.yml:139-172](), [release-specified-component.sh:35-111]()

## Maven and Native Code Integration

The integration between Maven and native code compilation uses JavaCPP as the primary bridge, automating JNI binding generation and native library packaging. This system enables seamless integration between Java APIs and high-performance C++/CUDA implementations.

**JavaCPP Integration Architecture**

```mermaid
graph TD
    subgraph "Maven-Native Integration Pipeline"
        MavenBuild["Maven Build Process"] --> JavaCPPPlugin["javacpp-maven-plugin"]
        JavaCPPPlugin --> ParserPhase["Parser Phase"]
        JavaCPPPlugin --> CompilerPhase["Compiler Phase"]
        
        ParserPhase --> ConfigClasses["@Platform Configuration Classes"]
        ConfigClasses --> LibND4JPresets["LibND4JPresets.java"]
        ConfigClasses --> CudaPresets["CudaPresets.java"]
        
        CompilerPhase --> JNIGeneration["JNI Code Generation"]
        CompilerPhase --> NativeBuildTrigger["Native Build Trigger"]
        
        NativeBuildTrigger --> BuildOperations["buildnativeoperations.sh"]
        BuildOperations --> CMakeBuild["CMake Build"]
        CMakeBuild --> LibND4JOutput["libnd4jcpu.so/libnd4jcuda.so"]
        
        JNIGeneration --> JNIWrapper["Generated JNI Wrappers"]
        LibND4JOutput --> LibraryLoading["Dynamic Library Loading"]
        JNIWrapper --> LibraryLoading
        
        LibraryLoading --> PlatformJars["Platform-specific JAR Artifacts"]
        PlatformJars --> nd4j_native_linux_x86_64["nd4j-native-linux-x86_64.jar"]
        PlatformJars --> nd4j_cuda_linux_x86_64["nd4j-cuda-12.3-linux-x86_64.jar"]
    end
```

**JavaCPP Configuration Classes**

The preset modules define JavaCPP configurations that specify how to integrate with native libraries:

| Module | Configuration Class | Purpose |
|--------|-------------------|---------|
| `nd4j-native-preset` | `LibND4JPresets` | CPU backend configuration |
| `nd4j-cuda-preset` | `CudaPresets` | CUDA backend configuration |

**Maven Properties for Native Integration**

```mermaid
graph LR
    subgraph "Maven Property Flow"
        MavenProps["Maven Properties"] --> javacpp_platform["javacpp.platform"]
        MavenProps --> libnd4j_chip["libnd4j.chip"]
        MavenProps --> libnd4j_buildthreads["libnd4j.buildthreads"]
        MavenProps --> libnd4j_helper["libnd4j.helper"]
        MavenProps --> libnd4j_extension["libnd4j.extension"]
        
        javacpp_platform --> PlatformDetection["Platform Detection Logic"]
        libnd4j_chip --> BackendSelection["CPU/CUDA Backend"]
        libnd4j_buildthreads --> ParallelBuild["Build Parallelism"]
        libnd4j_helper --> HelperLibs["oneDNN/ARM Compute"]
        libnd4j_extension --> CPUOptimizations["AVX2/AVX512"]
        
        PlatformDetection --> BuildScript["buildnativeoperations.sh args"]
        BackendSelection --> BuildScript
        ParallelBuild --> BuildScript
        HelperLibs --> BuildScript
        CPUOptimizations --> BuildScript
    end
```

**JAR Packaging Strategy**

The build system produces multiple JAR artifacts per backend:

1. **API JAR** (`nd4j-native-1.0.0-SNAPSHOT.jar`): Java classes only
2. **Platform JAR** (`nd4j-native-1.0.0-SNAPSHOT-linux-x86_64.jar`): Native libraries for specific platform
3. **Helper JAR** (`nd4j-native-1.0.0-SNAPSHOT-linux-x86_64-onednn.jar`): Optimized variants

**Maven Execution Phases**

```mermaid
graph TD
    subgraph "Maven Build Phases"
        Generate["generate-sources"] --> ParsePresets["JavaCPP Parser Execution"]
        ParsePresets --> Compile["compile"]
        Compile --> JavaCPPCompiler["JavaCPP Compiler Execution"]
        JavaCPPCompiler --> NativeBuild["Native Library Build"]
        NativeBuild --> Package["package"]
        Package --> PlatformJarCreation["Platform JAR Creation"]
        PlatformJarCreation --> Deploy["deploy"]
        Deploy --> RepositoryUpload["Repository Upload"]
    end
```

**Native Library Resolution**

At runtime, the system uses JavaCPP's `Loader` class to:

1. Detect the current platform (`Loader.getPlatform()`)
2. Search for appropriate platform-specific JAR on classpath
3. Extract native libraries to temporary directory
4. Load libraries using `System.loadLibrary()`

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml:1-100](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:151-222](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml:1-100](), [libnd4j/pom.xml:43-82]()

## Build Scripts and Automation

The build system includes several specialized scripts that automate complex build scenarios, cross-compilation, and release management tasks.

**Core Build Scripts**

| Script | Purpose | Key Parameters |
|--------|---------|----------------|
| `buildnativeoperations.sh` | Primary native build entry point | `-o platform`, `-c chip`, `-h helper`, `-j threads` |
| `pi_build.sh` | ARM/Android cross-compilation | `-a arch`, `-m mvn`, `BUILD_USING_MAVEN` |
| `release-specified-component.sh` | Release version management | `release_version`, `snapshot_version`, `staging_repository` |
| `change-cuda-versions.sh` | CUDA version synchronization | `cuda_version` (9.2-12.6) |

**Native Build Script Flow**

```mermaid
graph TD
    subgraph "buildnativeoperations.sh Execution"
        ArgsParser["Argument Parsing"] --> PlatformDetect["Platform Detection"]
        PlatformDetect --> HostKernel["HOST/KERNEL variables"]
        HostKernel --> LinuxPlatform["Linux Platform"]
        HostKernel --> WindowsPlatform["Windows Platform (MINGW/MSYS)"]
        HostKernel --> MacPlatform["macOS Platform"]
        HostKernel --> AndroidPlatform["Android Platform"]
        
        PlatformDetect --> ArchConfig["Architecture Configuration"]
        ArchConfig --> x86_64_Arch["x86-64 (ARCH_TUNE)"]
        ArchConfig --> ARM_Arch["ARM (armv7-a/armv8-a)"]
        ArchConfig --> POWER_Arch["POWER (power8/power9)"]
        
        AndroidPlatform --> NDKSetup["Android NDK Setup"]
        NDKSetup --> ANDROID_NDK["ANDROID_NDK environment"]
        NDKSetup --> ANDROID_VERSION["ANDROID_VERSION (21)"]
        
        ArchConfig --> CMakeExec["CMAKE_COMMAND execution"]
        CMakeExec --> MakeExec["MAKE_COMMAND execution"]
        MakeExec --> NativeOutput["Native library output"]
    end
```

**Cross-Compilation Script (pi_build.sh)**

```mermaid
graph TD
    subgraph "pi_build.sh Cross-Compilation"
        TargetSelection["Target Selection"] --> ARM32Target["arm32 (armv7-a)"]
        TargetSelection --> ARM64Target["arm64 (armv8-a)"]
        TargetSelection --> AndroidTargets["android-arm/arm64/x86/x86_64"]
        TargetSelection --> JetsonTarget["jetson-arm64 (CUDA)"]
        
        CrossCompilerSetup["Cross-Compiler Setup"] --> DownloadToolchain["Download Toolchain"]
        DownloadToolchain --> CompilerURLs["COMPILER_ARRS URLs"]
        CompilerURLs --> ARM32Compiler["GCC ARM 8.3-2019.03"]
        CompilerURLs --> ARM64Compiler["GCC AArch64 8.3-2019.03"]
        CompilerURLs --> AndroidNDK["Android NDK r21d"]
        
        DependencyBuild["Dependency Building"] --> OpenBLASBuild["OpenBLAS Cross-Build"]
        DependencyBuild --> ArmComputeBuild["ARM Compute Library"]
        
        OpenBLASBuild --> OPENBLAS_TARGETS["OPENBLAS_TARGETS (ARMV7/ARMV8)"]
        ArmComputeBuild --> ARMCOMPUTE_TARGETS["ARMCOMPUTE_TARGETS (armv7a/arm64-v8a)"]
        
        FinalBuild["Native Build Execution"] --> MavenIntegration["Maven Integration"]
        MavenIntegration --> DeployStep["Deploy/Install Step"]
    end
```

**Release Management Script**

The `release-specified-component.sh` script orchestrates version updates and deployment:

```mermaid
graph LR
    subgraph "Release Process"
        VersionInput["Input Versions"] --> ReleaseVer["RELEASE_VERSION"]
        VersionInput --> SnapshotVer["SNAPSHOT_VERSION"]
        VersionInput --> StagingRepo["STAGING_REPOSITORY"]
        
        VersionUpdate["Version Update"] --> UpdateScript["update-versions.sh"]
        UpdateScript --> POMUpdates["POM version updates"]
        
        DeployCmd["Deploy Command"] --> MavenDeploy["Maven Deploy"]
        MavenDeploy --> ReleaseProfile["Release Profile (-Prelease)"]
        MavenDeploy --> StagingRepoId["Staging Repository ID"]
        
        ReleaseProfile --> CentralRepo["Maven Central"]
        ReleaseProfile --> GitHubPackages["GitHub Packages"]
    end
```

**CUDA Version Management**

```mermaid
graph TD
    subgraph "change-cuda-versions.sh"
        ValidVersions["VALID_VERSIONS<br/>(9.2, 10.0-10.2, 11.0-11.8, 12.1-12.6)"] --> VersionMapping["Version Mapping"]
        VersionMapping --> CUDAVersion["CUDA Toolkit Version"]
        VersionMapping --> CUDNNVersion["cuDNN Version"]
        VersionMapping --> JavaCPPVersion["JavaCPP Version"]
        
        CUDAVersion --> POMUpdates["POM Updates"]
        CUDNNVersion --> POMUpdates
        JavaCPPVersion --> POMUpdates
        
        POMUpdates --> find_exec["find . -name 'pom.xml'"]
        find_exec --> sed_replacements["sed version replacements"]
    end
```

**Script Environment Variables**

| Variable | Script | Purpose |
|----------|--------|---------|
| `BUILD_USING_MAVEN` | pi_build.sh | Enables Maven-based build vs direct script |
| `CURRENT_TARGET` | pi_build.sh | Target architecture (arm32/arm64/android-*) |
| `LIBND4J_BUILD_THREADS` | pi_build.sh | Parallel compilation threads |
| `CROSS_COMPILER_DIR` | pi_build.sh | Cross-compiler toolchain location |
| `ANDROID_NDK` | buildnativeoperations.sh | Android NDK path |
| `CMAKE_COMMAND` | buildnativeoperations.sh | CMake executable (cmake/cmake3) |

Sources: [libnd4j/buildnativeoperations.sh:50-97](), [libnd4j/pi_build.sh:68-130](), [release-specified-component.sh:24-85](), [change-cuda-versions.sh:29-109]()

## Build Artifacts

The build process produces several types of artifacts:

1. **Java Libraries**: JAR files containing Java code and resources
2. **Native Libraries**: Platform-specific shared libraries (`.so`, `.dll`, `.dylib`)
3. **Platform-specific JARs**: JARs containing native libraries for specific platforms
4. **Multi-platform artifacts**: JARs that detect and load the appropriate native library at runtime

Maven profiles and classifiers are used to organize and identify these artifacts. For example:

- `nd4j-native-1.0.0-SNAPSHOT.jar`: Java code only
- `nd4j-native-1.0.0-SNAPSHOT-linux-x86_64.jar`: Native libraries for Linux x86_64
- `nd4j-native-1.0.0-SNAPSHOT-linux-x86_64-avx2.jar`: Native libraries optimized for AVX2

The build system ensures that appropriate artifacts are generated for each supported platform and optimization level.

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:90-142](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:90-142), [pom.xml:540-580](pom.xml:540-580)

## Build Artifacts and Deployment

The build system produces multiple types of artifacts organized by platform, backend, and optimization level. The deployment process manages these artifacts across development, staging, and release repositories.

**Artifact Classification**

```mermaid
graph TD
    subgraph "Build Artifacts"
        JavaArtifacts["Java Artifacts"] --> APIJars["API JARs<br/>(nd4j-api, nd4j-native)"]
        JavaArtifacts --> TestJars["Test JARs<br/>(test-scope dependencies)"]
        
        NativeArtifacts["Native Artifacts"] --> PlatformJars["Platform JARs"]
        PlatformJars --> BaseClassifier["nd4j-native-linux-x86_64.jar"]
        PlatformJars --> HelperClassifier["nd4j-native-linux-x86_64-onednn.jar"]
        PlatformJars --> ExtensionClassifier["nd4j-native-linux-x86_64-avx2.jar"]
        PlatformJars --> CombinedClassifier["nd4j-native-linux-x86_64-onednn-avx2.jar"]
        
        CUDAArtifacts["CUDA Artifacts"] --> CUDAJars["CUDA Platform JARs"]
        CUDAJars --> CUDABase["nd4j-cuda-12.3-linux-x86_64.jar"]
        CUDAJars --> CUDAHelper["nd4j-cuda-12.3-linux-x86_64-cudnn.jar"]
        
        SourceArtifacts["Source Artifacts"] --> SourceJars["Sources JARs"]
        SourceArtifacts --> JavadocJars["Javadoc JARs"]
    end
```

**Maven JAR Plugin Configuration**

The `maven-jar-plugin` creates multiple JAR executions per module:

| Execution ID | Classifier | Contents |
|-------------|------------|----------|
| `default-jar` | None | Java classes only |
| `${javacpp.platform}${javacpp.platform.extension}` | Platform-specific | Native libraries and JNI code |

**Repository Deployment Strategy**

```mermaid
graph TD
    subgraph "Deployment Targets"
        SnapshotRepo["Snapshot Repository"] --> GitHubPackages["GitHub Packages<br/>(SNAPSHOT builds)"]
        SnapshotRepo --> OSS_Snapshots["OSS Sonatype Snapshots"]
        
        ReleaseRepo["Release Repository"] --> MavenCentral["Maven Central<br/>(Release builds)"]
        ReleaseRepo --> StagingRepo["Sonatype Staging<br/>(Pre-release)"]
        
        ProfileConfig["Maven Profiles"] --> CentralProfile["-Pcentral"]
        ProfileConfig --> GitHubProfile["-Pgithub"]
        ProfileConfig --> ReleaseProfile["-Prelease"]
        
        CentralProfile --> CentralPublishing["central-publishing-maven-plugin"]
        GitHubProfile --> GitHubPackages
        ReleaseProfile --> StagingRepo
    end
```

**Platform Matrix Artifacts**

Each GitHub Actions workflow produces artifacts for its target matrix:

| Platform | Base Classifier | Helper Variants | Extension Variants |
|----------|-----------------|-----------------|-------------------|
| Linux x86_64 | `linux-x86_64` | `onednn`, `armcompute` | `avx2`, `avx512` |
| Windows x86_64 | `windows-x86_64` | `onednn` | `avx2`, `avx512` |
| macOS x86_64 | `macosx-x86_64` | `onednn` | `avx2`, `avx512` |
| Android ARM64 | `android-arm64` | `armcompute` | None |
| Linux ARM64 | `linux-arm64` | `armcompute` | None |

**Maven Deploy Plugin Configuration**

The deployment process uses custom executions to deploy both Java and native components:

```xml
<execution>
  <id>java-classes</id>
  <sources>${project.build.directory}/nd4j-native-${project.version}.jar</sources>
</execution>
<execution>
  <id>native-deps</id>
  <classifier>${javacpp.platform}</classifier>
  <sources>${project.build.directory}/nd4j-native-${project.version}-${javacpp.platform}.jar</sources>
</execution>
```

**Artifact Coordinates**

| Artifact Type | Group ID | Artifact ID | Classifier Example |
|---------------|----------|-------------|-------------------|
| CPU Backend | `org.eclipse.deeplearning4j` | `nd4j-native` | `linux-x86_64-onednn-avx2` |
| CUDA Backend | `org.eclipse.deeplearning4j` | `nd4j-cuda-12.3` | `linux-x86_64-cudnn` |
| API Layer | `org.eclipse.deeplearning4j` | `nd4j-api` | None (pure Java) |

**Release Staging Process**

```mermaid
graph LR
    subgraph "Release Workflow"
        VersionUpdate["Version Update<br/>(update-versions.sh)"] --> StagingDeploy["Staging Deploy"]
        StagingDeploy --> StagingValidation["Staging Validation"]
        StagingValidation --> StagingRelease["Staging Release"]
        StagingRelease --> CentralSync["Central Sync"]
        
        StagingRepo_ID["STAGING_REPOSITORY_ID"] --> StagingDeploy
        ReleaseProfile_Flag["-Prelease flag"] --> StagingDeploy
        GPG_Signing["GPG Signing"] --> StagingDeploy
    end
```

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:94-149](), [pom.xml:639-649](), [.github/workflows/build-deploy-linux-x86_64.yml:127-151](), [release-specified-component.sh:84-111]()

## Troubleshooting the Build System

Common issues and solutions when working with the build system:

1. **Missing dependencies**: Ensure all required tools (Maven, CMake, compilers) are installed
2. **Memory limitations**: Use the `buildThreads` parameter to reduce parallel compilation
3. **Cross-compilation issues**: Verify that the correct toolchain is installed and configured
4. **CUDA version conflicts**: Use `change-cuda-versions.sh` to ensure consistent CUDA versions
5. **JavaCPP errors**: Check that the native code was built correctly and matches the JavaCPP configuration

The build system provides extensive logging and error messages to help diagnose issues. GitHub Actions workflows also include debug options to facilitate troubleshooting in CI environments.

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:207-232](/.github/workflows/build-deploy-linux-x86_64.yml:207-232), [libnd4j/buildnativeoperations.sh:98-242](libnd4j/buildnativeoperations.sh:98-242)

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-deploy-android-arm64.yml](.github/workflows/build-deploy-android-arm64.yml)
- [.github/workflows/build-deploy-android-x86_64.yml](.github/workflows/build-deploy-android-x86_64.yml)
- [.github/workflows/build-deploy-cross-platform.yml](.github/workflows/build-deploy-cross-platform.yml)
- [.github/workflows/build-deploy-linux-arm64.yml](.github/workflows/build-deploy-linux-arm64.yml)
- [.github/workflows/build-deploy-linux-x86_64.yml](.github/workflows/build-deploy-linux-x86_64.yml)
- [.github/workflows/build-deploy-mac.yml](.github/workflows/build-deploy-mac.yml)
- [.github/workflows/build-deploy-windows.yml](.github/workflows/build-deploy-windows.yml)

</details>



This document covers the automated build and deployment system for DeepLearning4j, which uses GitHub Actions to compile and distribute artifacts across multiple platforms and hardware configurations. The workflows handle complex multi-platform native compilation, Maven artifact deployment, and release management.

For information about the Maven build configuration that these workflows execute, see [Maven Build Configuration](#2.2). For details about the native library compilation process, see [Native Library Build (CMake)](#2.3).

## Overview and Architecture

The GitHub Actions system orchestrates builds across multiple platforms, architectures, and hardware configurations. Each workflow handles platform-specific compilation of the `libnd4j` native library and deployment of Maven artifacts to central repositories.

### Workflow Trigger System

All workflows use `workflow_dispatch` triggers with standardized input parameters for manual execution control:

```mermaid
graph TD
    WD["workflow_dispatch Trigger"] --> IP["Input Parameters"]
    IP --> BT["buildThreads<br/>Memory control"]
    IP --> DRS["deployToReleaseStaging<br/>Release toggle"]
    IP --> RV["releaseVersion<br/>Target version"]
    IP --> SV["snapshotVersion<br/>Development version"]
    IP --> RRI["releaseRepoId<br/>Repository target"]
    IP --> SID["serverId<br/>Publishing target"]
    IP --> MF["mvnFlags<br/>Extra Maven flags"]
    IP --> LU["libnd4jUrl<br/>Pre-built library URL"]
    IP --> RO["runsOn<br/>Runner specification"]
    IP --> DE["debug_enabled<br/>Debug mode toggle"]
```

Sources: [.github/workflows/build-deploy-mac.yml:1-54](), [.github/workflows/build-deploy-linux-x86_64.yml:1-54](), [.github/workflows/build-deploy-windows.yml:1-54]()

### Platform Coverage Matrix

The build system covers comprehensive platform and architecture combinations:

| Platform | Architectures | Helpers | Extensions | Workflow File |
|----------|---------------|---------|------------|---------------|
| Linux | x86_64 | onednn, "" | avx2, avx512, "" | `build-deploy-linux-x86_64.yml` |
| Linux | arm64 | armcompute, "" | - | `build-deploy-linux-arm64.yml` |
| macOS | x86_64 | onednn, "" | avx2, avx512, "" | `build-deploy-mac.yml` |
| Windows | x86_64 | onednn, "" | avx2, avx512, "" | `build-deploy-windows.yml` |
| Android | arm64 | armcompute, "" | - | `build-deploy-android-arm64.yml` |
| Android | x86_64 | onednn, "" | - | `build-deploy-android-x86_64.yml` |

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:60-61](), [.github/workflows/build-deploy-mac.yml:60-61](), [.github/workflows/build-deploy-android-arm64.yml:59]()

## Build Matrix Strategy

### Helper Libraries Configuration

The workflows use a matrix strategy to build variants with different computational backends:

```mermaid
graph LR
    MS["Matrix Strategy"] --> HL["Helper Libraries"]
    HL --> OD["onednn<br/>Intel OneDNN"]
    HL --> AC["armcompute<br/>ARM Compute Library"]
    HL --> EM["''<br/>No helper (CPU only)"]
    
    MS --> EX["Extensions"]
    EX --> AVX2["avx2<br/>AVX2 instructions"]
    EX --> AVX512["avx512<br/>AVX-512 instructions"]
    EX --> EEXT["''<br/>No extensions"]
    
    MS --> CL["Classifier Generation"]
    OD --> CL
    AC --> CL
    EM --> CL
    AVX2 --> CL
    AVX512 --> CL
    EEXT --> CL
    CL --> CF["Final Classifier<br/>platform-helper-extension"]
```

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:137-145](), [.github/workflows/build-deploy-mac.yml:125-133]()

### Maven Command Construction

Each workflow dynamically constructs Maven commands based on matrix parameters:

```mermaid
graph TD
    MC["Maven Command Construction"] --> BC["Base Command"]
    BC --> MOD["Module Selection"]
    MOD --> LU["libnd4jUrl check"]
    LU --> YES["URL provided<br/>:nd4j-native,:nd4j-native-preset"]
    LU --> NO["Build from source<br/>:nd4j-native,:nd4j-native-preset,:libnd4j"]
    
    BC --> EXT["Extension Handling"]
    EXT --> HE["Helper + Extension"]
    EXT --> HO["Helper Only"]
    EXT --> EO["Extension Only"]
    EXT --> NE["No Extensions"]
    
    HE --> CLA["Classifier:<br/>platform-helper-extension"]
    HO --> CLB["Classifier:<br/>platform-helper"]
    EO --> CLC["Classifier:<br/>platform-extension"]
    NE --> CLD["Classifier:<br/>platform"]
```

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:129-151](), [.github/workflows/build-deploy-mac.yml:115-141]()

## Platform-Specific Implementation

### Linux x86_64 Workflow

The Linux workflow includes comprehensive dependency management and caching:

```mermaid
graph TD
    LW["Linux x86_64 Workflow"] --> ENV["Environment Setup"]
    ENV --> FDS["Free Disk Space<br/>jlumbroso/free-disk-space"]
    ENV --> LDV["Set Linux Distro Version<br/>./.github/actions/set-linux-distro-version"]
    ENV --> UDP["Update Dependencies<br/>./.github/actions/update-deps-linux"]
    
    ENV --> CACHE["Caching Strategy"]
    CACHE --> CMAKE["CMake Cache<br/>/opt/cmake"]
    CACHE --> PROTO["Protobuf Cache<br/>/opt/protobuf"]
    
    ENV --> DEPS["Dependency Installation"]
    DEPS --> IPROTO["Install Protobuf<br/>./.github/actions/install-protobuf-linux"]
    DEPS --> ICMAKE["Install CMake<br/>./.github/actions/install-cmake-linux"]
    
    ENV --> JAVA["Java Setup<br/>setup-java@v4"]
    ENV --> OBLAS["OpenBLAS Setup<br/>Download and extract"]
```

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:115-194]()

### macOS Workflow

The macOS workflow handles Homebrew dependencies and GPG signing:

```mermaid
graph TD
    MW["macOS Workflow"] --> BREW["Homebrew Dependencies"]
    BREW --> PACKAGES["Install Packages<br/>gnu-sed, cmake, libomp, etc."]
    BREW --> PATH["Update PATH<br/>GNU sed priority"]
    
    MW --> GPG["GPG Configuration"]
    GPG --> IMPORT["Import GPG Key<br/>crazy-max/ghaction-import-gpg"]
    GPG --> SIGN["Signing Setup<br/>GPG_PRIVATE_KEY secret"]
    
    MW --> OBSETUP["OpenBLAS Setup"]
    OBSETUP --> DOWNLOAD["Download JAR<br/>openblas-0.3.19-1.5.7-macosx-x86_64.jar"]
    OBSETUP --> EXTRACT["Extract and Symlink<br/>libopenblas.dylib"]
```

Sources: [.github/workflows/build-deploy-mac.yml:144-178](), [.github/workflows/build-deploy-mac.yml:162-167]()

### Windows Workflow

The Windows workflow uses MSYS2 for Unix-like build environment:

```mermaid
graph TD
    WW["Windows Workflow"] --> CLEAN["Disk Cleanup<br/>PowerShell scripts"]
    CLEAN --> TEMP["Clear temp folders"]
    CLEAN --> CACHE["Clear caches<br/>NPM, Chocolatey, Docker"]
    CLEAN --> COMP["Component cleanup<br/>DISM optimization"]
    
    WW --> MSYS["MSYS2 Setup<br/>msys2/setup-msys2@v2"]
    MSYS --> MINGW["MINGW64 system"]
    MSYS --> TOOLS["Install toolchain<br/>cmake, gcc, fortran, etc."]
    
    WW --> PATHS["Path Configuration"]
    PATHS --> MINGWPATH["C:\msys64\mingw64\bin"]
    PATHS --> USRPATH["C:\msys64\usr\bin"]
```

Sources: [.github/workflows/build-deploy-windows.yml:115-244](), [.github/workflows/build-deploy-windows.yml:237-244]()

### Android Workflows

Android builds require NDK setup and cross-compilation configuration:

```mermaid
graph TD
    AW["Android Workflows"] --> NDK["NDK Setup<br/>nttld/setup-ndk@v1"]
    NDK --> ARM64["ARM64: r21d"]
    NDK --> X64["x86_64: r26d"]
    
    AW --> CROSS["Cross-compilation Config"]
    CROSS --> CMAKE_TC["CMAKE_TOOLCHAIN_FILE<br/>android.toolchain.cmake"]
    CROSS --> ABI["ANDROID_ABI<br/>arm64-v8a / x86_64"]
    CROSS --> PLAT["ANDROID_PLATFORM<br/>android-21"]
    
    AW --> DEPS["Android Dependencies"]
    DEPS --> OBLAS_ARM["OpenBLAS ARM64<br/>openblas-*-android-arm64.jar"]
    DEPS --> OBLAS_X64["OpenBLAS x86_64<br/>openblas-*-android-x86_64.jar"]
    DEPS --> ARMCOMP["ARM Compute Library<br/>v25.04 release"]
```

Sources: [.github/workflows/build-deploy-android-arm64.yml:134-153](), [.github/workflows/build-deploy-android-x86_64.yml:141-167]()

## Build Execution Flow

### Release vs Snapshot Logic

All workflows implement dual-mode operation for development and release builds:

```mermaid
graph TD
    EXEC["Build Execution"] --> MODE["Mode Detection"]
    MODE --> RELEASE["PERFORM_RELEASE == 1"]
    MODE --> SNAPSHOT["Default (Snapshot)"]
    
    RELEASE --> REL_SCRIPT["release-specified-component.sh"]
    REL_SCRIPT --> REL_PARAMS["RELEASE_VERSION<br/>SNAPSHOT_VERSION<br/>RELEASE_REPO_ID<br/>COMMAND"]
    
    SNAPSHOT --> DIRECT["Direct Maven Execution"]
    DIRECT --> EVAL["eval COMMAND"]
    
    REL_SCRIPT --> DEPLOY_REL["Deploy to Release Repo"]
    DIRECT --> DEPLOY_SNAP["Deploy to Snapshots"]
```

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:237-242](), [.github/workflows/build-deploy-mac.yml:218-225]()

### Native Library Handling

The workflows support both pre-built and source compilation of `libnd4j`:

```mermaid
graph TD
    NLH["Native Library Handling"] --> URL_CHECK["libnd4jUrl Parameter"]
    URL_CHECK --> PROVIDED["URL Provided"]
    URL_CHECK --> BUILD["Build from Source"]
    
    PROVIDED --> MODULES_MIN[":nd4j-native<br/>:nd4j-native-preset"]
    PROVIDED --> DOWNLOAD["Download pre-built libnd4j"]
    PROVIDED --> SET_HOME["Set LIBND4J_HOME"]
    
    BUILD --> MODULES_FULL[":nd4j-native<br/>:nd4j-native-preset<br/>:libnd4j"]
    BUILD --> CMAKE_CONFIG["CMake Configuration"]
    BUILD --> COMPILE["Native Compilation"]
    CMAKE_CONFIG --> HELPER_FLAGS["Helper-specific flags<br/>-DHELPERS_onednn=true"]
    CMAKE_CONFIG --> ARCH_FLAGS["Architecture flags<br/>-DSD_ARCH=armv8-a"]
```

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:130-135](), [.github/workflows/build-deploy-android-arm64.yml:155-160]()

## Environment Variables and Secrets

### Authentication Configuration

The workflows use centralized authentication through GitHub secrets:

| Secret | Purpose | Usage |
|--------|---------|--------|
| `GPG_PRIVATE_KEY` | Artifact signing | Maven GPG plugin |
| `GPG_PASSPHRASE` | GPG key passphrase | Signing process |
| `CENTRAL_SONATYPE_TOKEN_USERNAME` | Maven Central auth | Repository deployment |
| `CENTRAL_SONATYPE_TOKEN_PASSWORD` | Maven Central auth | Repository deployment |
| `GITHUB_TOKEN` | GitHub API access | Workflow management |

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:199-205](), [.github/workflows/build-deploy-mac.yml:186-190]()

### Platform-Specific Environment Variables

Each platform configures specific environment variables for native compilation:

```mermaid
graph LR
    PENV["Platform Environment"] --> LINUX["Linux Env"]
    LINUX --> LD_PATH["LD_LIBRARY_PATH<br/>OpenBLAS path"]
    LINUX --> PROTO_EXEC["PROTO_EXEC<br/>/opt/protobuf/bin/protoc"]
    
    PENV --> MACOS["macOS Env"]  
    MACOS --> OPENBLAS_PATH_MAC["OPENBLAS_PATH<br/>Homebrew location"]
    
    PENV --> WINDOWS["Windows Env"]
    WINDOWS --> MINGW_PATH["PATH<br/>MSYS2 toolchain"]
    
    PENV --> ANDROID["Android Env"]
    ANDROID --> NDK_PATH["ANDROID_NDK<br/>NDK installation"]
    ANDROID --> CROSS_COMPILER["CROSS_COMPILER_DIR<br/>Toolchain path"]
```

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:213-214](), [.github/workflows/build-deploy-android-arm64.yml:222-242]()

## Debugging and Maintenance

### Debug Mode Support

All workflows include optional debug mode through `tmate`:

```mermaid
graph TD
    DEBUG["Debug Support"] --> PARAM["debug_enabled parameter"]
    PARAM --> TMATE["tmate debugging<br/>marketplace/actions/debugging-with-tmate"]
    TMATE --> SSH["SSH access to runner"]
    SSH --> INSPECT["Inspect build environment"]
    SSH --> TROUBLESHOOT["Troubleshoot failures"]
```

### Disk Space Management

Linux and Android workflows implement aggressive disk cleanup:

```mermaid
graph TD
    DSM["Disk Space Management"] --> LINUX_CLEAN["Linux Cleanup"]
    LINUX_CLEAN --> FREE_DISK["jlumbroso/free-disk-space@v1.0.0"]
    FREE_DISK --> ANDROID_RM["Remove Android SDK"]
    FREE_DISK --> DOTNET_RM["Remove .NET SDK"]
    FREE_DISK --> DOCKER_RM["Remove Docker images"]
    
    DSM --> WIN_CLEAN["Windows Cleanup"]
    WIN_CLEAN --> DEFENDER["Clear Defender history"]
    WIN_CLEAN --> TEMP_CLEAN["Clear temp folders"]
    WIN_CLEAN --> UPDATE_CACHE["Clear update cache"]
    WIN_CLEAN --> DISM_OPT["DISM component cleanup"]
```

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:115-125](), [.github/workflows/build-deploy-windows.yml:115-186]()

### Caching Strategy

The workflows implement multi-level caching for build acceleration:

| Cache Type | Path | Key Pattern | Workflows |
|------------|------|-------------|-----------|
| CMake | `/opt/cmake` | `${{ runner.os }}-cmake` | Linux, Android |
| Protobuf | `/opt/protobuf` | `${{ runner.os }}-protobuf` | Linux, Android |
| Dependencies | Various | Platform-specific | All |

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:154-167](), [.github/workflows/build-deploy-android-arm64.yml:105-118]()

---

# Page: Maven Build Configuration

# Maven Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [change-cuda-versions.sh](change-cuda-versions.sh)
- [codegen/blas-lapack-generator/pom.xml](codegen/blas-lapack-generator/pom.xml)
- [contrib/blas-lapack-generator/pom.xml](contrib/blas-lapack-generator/pom.xml)
- [datavec/pom.xml](datavec/pom.xml)
- [libnd4j/pi_build.sh](libnd4j/pi_build.sh)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-platform/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-platform/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/pom.xml)
- [nd4j/nd4j-common/pom.xml](nd4j/nd4j-common/pom.xml)
- [nd4j/nd4j-onnxruntime/pom.xml](nd4j/nd4j-onnxruntime/pom.xml)
- [nd4j/nd4j-serde/nd4j-arrow/pom.xml](nd4j/nd4j-serde/nd4j-arrow/pom.xml)
- [nd4j/nd4j-serde/pom.xml](nd4j/nd4j-serde/pom.xml)
- [nd4j/nd4j-tensorflow-lite/pom.xml](nd4j/nd4j-tensorflow-lite/pom.xml)
- [nd4j/nd4j-tensorflow/pom.xml](nd4j/nd4j-tensorflow/pom.xml)
- [nd4j/nd4j-tvm/pom.xml](nd4j/nd4j-tvm/pom.xml)
- [nd4j/samediff-import/pom.xml](nd4j/samediff-import/pom.xml)
- [pom.xml](pom.xml)
- [release-specified-component.sh](release-specified-component.sh)

</details>



This document covers the Maven-based build system for the DeepLearning4J ecosystem, including project structure, dependency management, cross-platform compilation, and release processes. For information about the native library build process using CMake, see [Native Library Build (CMake)](#2.3). For GitHub Actions automation, see [GitHub Actions Workflows](#2.1).

## Project Structure and Module Organization

The DeepLearning4J project is organized as a multi-module Maven build with a hierarchical structure designed to support multiple backends, platforms, and deployment scenarios.

### Root Project Configuration

The root [pom.xml:25-67]() defines the parent project with key modules:

```mermaid
graph TB
    subgraph "Root Project"
        RootPOM["deeplearning4j<br/>org.eclipse.deeplearning4j<br/>1.0.0-SNAPSHOT"]
    end
    
    subgraph "Core Modules"
        ND4J["nd4j<br/>N-dimensional arrays<br/>Linear algebra core"]
        DataVec["datavec<br/>Data preprocessing<br/>ETL pipeline"]
        DL4J["deeplearning4j<br/>Neural networks<br/>High-level API"]
    end
    
    subgraph "Supporting Modules"
        Python4J["python4j<br/>Python integration"]
        OmniHub["omnihub<br/>Model hub"]
        Resources["resources<br/>Test resources"]
        Codegen["codegen<br/>Code generation"]
    end
    
    RootPOM --> ND4J
    RootPOM --> DataVec
    RootPOM --> DL4J
    RootPOM --> Python4J
    RootPOM --> OmniHub
    RootPOM --> Resources
    RootPOM --> Codegen
```

Sources: [pom.xml:59-67]()

### Backend Implementation Structure

The ND4J backend implementations follow a modular pattern supporting multiple hardware accelerators:

```mermaid
graph TB
    subgraph "ND4J Backends"
        BackendImpls["nd4j-backend-impls<br/>Parent for all backends"]
        
        subgraph "CPU Backend"
            NativeCPU["nd4j-native<br/>CPU implementation"]
            NativePreset["nd4j-native-preset<br/>JavaCPP preset"]
            NativePlatform["nd4j-native-platform<br/>Multi-platform JAR"]
        end
        
        subgraph "CUDA Backend"
            CudaImpl["nd4j-cuda-12.3<br/>CUDA 12.3 implementation"]
            CudaPreset["nd4j-cuda-12.3-preset<br/>JavaCPP preset"]
            CudaPlatform["nd4j-cuda-12.3-platform<br/>Multi-platform JAR"]
        end
    end
    
    BackendImpls --> NativeCPU
    BackendImpls --> NativePreset
    BackendImpls --> NativePlatform
    BackendImpls --> CudaImpl
    BackendImpls --> CudaPreset
    BackendImpls --> CudaPlatform
```

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/pom.xml:164-188](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:34](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml:35]()

## Version Management and Properties

### Centralized Version Control

The root POM centralizes version management through Maven properties to ensure consistency across all modules:

| Property Category | Key Properties | Purpose |
|------------------|----------------|---------|
| Core Versions | `deeplearning4j.version`, `nd4j.version`, `datavec.version` | Main project versions |
| JavaCPP Integration | `javacpp.version`, `javacpp-presets.version` | Native compilation framework |
| Backend Libraries | `openblas.version`, `mkl.version` | Linear algebra backends |
| External Frameworks | `tensorflow.version`, `onnx.version` | Model import support |

```mermaid
graph LR
    subgraph "Version Properties"
        CoreVersions["Core Versions<br/>deeplearning4j.version<br/>nd4j.version<br/>datavec.version"]
        JavaCPPVersions["JavaCPP Versions<br/>javacpp.version<br/>javacpp-presets.version"]
        BackendVersions["Backend Versions<br/>openblas.version<br/>mkl.version<br/>cuda.version"]
        FrameworkVersions["Framework Versions<br/>tensorflow.version<br/>onnx.version<br/>python.version"]
    end
    
    subgraph "Module POMs"
        ModulePOMs["Individual Module POMs<br/>Inherit versions<br/>Platform-specific overrides"]
    end
    
    CoreVersions --> ModulePOMs
    JavaCPPVersions --> ModulePOMs
    BackendVersions --> ModulePOMs
    FrameworkVersions --> ModulePOMs
```

Sources: [pom.xml:95-160]()

### Dynamic Version Management

The build system includes automated version updating for CUDA configurations:

- [change-cuda-versions.sh:29]() - Supports CUDA versions 9.2 through 12.6
- [change-cuda-versions.sh:55-108]() - Maps CUDA versions to corresponding cuDNN and JavaCPP versions
- [contrib/version-updater]() - Maven-based version updater tool

Sources: [change-cuda-versions.sh:29-133]()

## Cross-Platform Build Configuration

### Platform Detection and Properties

The build system uses JavaCPP platform detection with extensive platform-specific property configuration:

```mermaid
graph TD
    subgraph "Platform Detection"
        JavaCPPPlatform["javacpp.platform<br/>Detected by JavaCPP<br/>os.name-os.arch"]
        PlatformExtension["javacpp.platform.extension<br/>Architecture variants<br/>-avx2, -avx512"]
    end
    
    subgraph "Platform Profiles"
        DefaultProfile["javacpp-platform-default<br/>Auto-detect current platform"]
        CustomProfile["javacpp-platform-custom<br/>Override platform selection"]
        HostProfile["javacpp-platform-host<br/>Force host platform"]
        NoneProfile["javacpp-platform-none<br/>No platform dependencies"]
    end
    
    subgraph "Supported Platforms"
        LinuxPlatforms["Linux Platforms<br/>x86_64, arm64, armhf<br/>ppc64le"]
        WindowsPlatforms["Windows Platforms<br/>x86, x86_64"]
        MacPlatforms["macOS Platforms<br/>x86_64, arm64"]
        MobilePlatforms["Mobile Platforms<br/>android-arm, android-arm64<br/>ios-arm64"]
    end
    
    JavaCPPPlatform --> DefaultProfile
    DefaultProfile --> LinuxPlatforms
    DefaultProfile --> WindowsPlatforms
    DefaultProfile --> MacPlatforms
    DefaultProfile --> MobilePlatforms
```

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/pom.xml:202-331]()

### Cross-Compilation Support

The project includes sophisticated cross-compilation capabilities, particularly for ARM and embedded platforms:

- [libnd4j/pi_build.sh:25-42]() - Environment variables for cross-compilation
- [libnd4j/pi_build.sh:68-82]() - Compiler toolchain URLs for different architectures
- [libnd4j/pi_build.sh:284-330]() - Android NDK and ARM toolchain configuration

Sources: [libnd4j/pi_build.sh:1-461]()

## Native Library Integration

### JavaCPP Configuration

The build system uses JavaCPP for native library compilation and integration:

```mermaid
graph TB
    subgraph "JavaCPP Build Process"
        Parser["javacpp-parser<br/>Generate JNI bindings<br/>Parse C++ headers"]
        Compiler["javacpp-compiler<br/>Compile native libraries<br/>Package into JARs"]
        Preset["JavaCPP Presets<br/>Pre-built dependencies<br/>OpenBLAS, CUDA, etc."]
    end
    
    subgraph "Native Backend Configuration"
        CPUConfig["CPU Backend Config<br/>libnd4j-cpu<br/>OpenBLAS integration"]
        CUDAConfig["CUDA Backend Config<br/>libnd4j-cuda<br/>cuBLAS/cuDNN integration"]
        Includes["Include Paths<br/>libnd4j headers<br/>Third-party libraries"]
        Links["Link Paths<br/>Static libraries<br/>Shared libraries"]
    end
    
    Parser --> Compiler
    Preset --> Parser
    Preset --> Compiler
    
    CPUConfig --> Includes
    CPUConfig --> Links
    CUDAConfig --> Includes
    CUDAConfig --> Links
```

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:283-420](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml:204-294]()

### Platform-Specific JAR Packaging

Each backend produces multiple JAR artifacts:

1. **Main JAR** - Java classes only
2. **Platform JAR** - Native libraries for specific platform
3. **Platform JAR** with architecture extensions (AVX2, AVX512)

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:98-149](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml:94-144]()

## Dependency Management

### Centralized Dependency Management

The root POM provides centralized dependency management using Maven BOM (Bill of Materials) pattern:

```mermaid
graph TB
    subgraph "Dependency Management"
        NettyBOM["Netty BOM<br/>netty-bom<br/>Consistent Netty versions"]
        Log4jBOM["Log4j BOM<br/>log4j-bom<br/>Logging framework"]
        JUnitBOM["JUnit BOM<br/>junit-bom<br/>Testing framework"]
        KotlinBOM["Kotlin BOM<br/>kotlin-bom<br/>Kotlin runtime"]
    end
    
    subgraph "Module Dependencies"
        Modules["Individual Modules<br/>Inherit managed versions<br/>Override when necessary"]
    end
    
    NettyBOM --> Modules
    Log4jBOM --> Modules
    JUnitBOM --> Modules
    KotlinBOM --> Modules
```

Sources: [pom.xml:255-303]()

### Backend-Specific Dependencies

Each backend manages its own specific dependencies:

- **CPU Backend**: OpenBLAS through JavaCPP presets
- **CUDA Backend**: CUDA toolkit and cuDNN through JavaCPP presets
- **Platform Dependencies**: Automatically resolved based on platform detection

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml:66-75](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml:73-82]()

## Build Profiles and Configuration

### Profile-Based Build Control

The build system uses Maven profiles to control various build aspects:

| Profile | Purpose | Activation |
|---------|---------|------------|
| `cpu` | Build CPU backend only | Manual activation |
| `cuda` | Build CUDA backend only | Manual activation |
| `parallel-tests` | Enable parallel test execution | Property `parallelTests` |
| `release` | Release configuration | Profile `release` |
| `qa` | Quality assurance checks | Manual activation |

```mermaid
graph LR
    subgraph "Build Profiles"
        CPUProfile["cpu<br/>CPU backend only<br/>libnd4j-cpu compilation"]
        CUDAProfile["cuda<br/>CUDA backend only<br/>libnd4j-cuda compilation"]
        ParallelProfile["parallel-tests<br/>Parallel test execution<br/>JUnit parallel config"]
        ReleaseProfile["release<br/>Release artifacts<br/>Signing and deployment"]
    end
    
    subgraph "Profile Effects"
        ModuleSelection["Module Selection<br/>Include/exclude modules<br/>Based on backend choice"]
        TestConfig["Test Configuration<br/>Parallel execution<br/>Memory settings"]
        Deployment["Deployment Config<br/>Maven Central<br/>GitHub Packages"]
    end
    
    CPUProfile --> ModuleSelection
    CUDAProfile --> ModuleSelection
    ParallelProfile --> TestConfig
    ReleaseProfile --> Deployment
```

Sources: [pom.xml:686-790](), [nd4j/nd4j-backends/nd4j-backend-impls/pom.xml:135-200]()

### Test Configuration

The build includes comprehensive test configuration with platform-specific settings:

- [pom.xml:441-470]() - Surefire plugin configuration with memory settings
- [pom.xml:464]() - JVM arguments for testing including module exports
- [nd4j/nd4j-backends/nd4j-backend-impls/pom.xml:89-114]() - Backend-specific test configuration

Sources: [pom.xml:441-470](), [nd4j/nd4j-backends/nd4j-backend-impls/pom.xml:89-114]()

## Release Management

### Automated Release Process

The release system supports automated version management and artifact deployment:

```mermaid
graph TB
    subgraph "Release Scripts"
        ReleaseScript["release-specified-component.sh<br/>Main release orchestration<br/>Version updates"]
        UpdateVersions["update-versions.sh<br/>Update POM versions<br/>Consistent versioning"]
    end
    
    subgraph "Version Management"
        SnapshotVersion["SNAPSHOT Version<br/>Development builds<br/>Continuous integration"]
        ReleaseVersion["Release Version<br/>Stable releases<br/>Maven Central"]
        StagingRepo["Staging Repository<br/>Nexus staging<br/>Release validation"]
    end
    
    subgraph "Deployment Targets"
        MavenCentral["Maven Central<br/>Public releases<br/>Central publishing"]
        GitHubPackages["GitHub Packages<br/>Development builds<br/>CI artifacts"]
    end
    
    ReleaseScript --> UpdateVersions
    UpdateVersions --> SnapshotVersion
    UpdateVersions --> ReleaseVersion
    ReleaseVersion --> StagingRepo
    StagingRepo --> MavenCentral
    SnapshotVersion --> GitHubPackages
```

Sources: [release-specified-component.sh:24-112](), [pom.xml:640-648]()

### Central Publishing Configuration

The project uses Maven Central Publishing plugin for automated releases:

- [pom.xml:640-648]() - Central publishing plugin configuration
- [pom.xml:249-251]() - Publishing repository settings
- [pom.xml:735-756]() - GitHub Packages profile for CI builds

Sources: [release-specified-component.sh:1-112](), [pom.xml:640-648](), [pom.xml:735-756]()

---

# Page: Native Library Build (CMake)

# Native Library Build (CMake)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ADRs/0032- CPP Debugging.md](ADRs/0032- CPP Debugging.md)
- [libnd4j/CMakeLists.txt](libnd4j/CMakeLists.txt)
- [libnd4j/CMakePresets.json](libnd4j/CMakePresets.json)
- [libnd4j/buildnativeoperations.sh](libnd4j/buildnativeoperations.sh)
- [libnd4j/include/build_info.cpp](libnd4j/include/build_info.cpp)
- [libnd4j/include/config.h.in](libnd4j/include/config.h.in)
- [libnd4j/include/exceptions/impl/graph_exception.cpp](libnd4j/include/exceptions/impl/graph_exception.cpp)
- [libnd4j/include/helpers/shape.h](libnd4j/include/helpers/shape.h)
- [libnd4j/include/math/platformmath.h](libnd4j/include/math/platformmath.h)
- [libnd4j/include/math/templatemath.h](libnd4j/include/math/templatemath.h)
- [libnd4j/include/ops/declarable/generic/shape/shape.cpp](libnd4j/include/ops/declarable/generic/shape/shape.cpp)
- [libnd4j/include/types/types.h](libnd4j/include/types/types.h)
- [libnd4j/pom.xml](libnd4j/pom.xml)
- [libnd4j/tests_cpu/layers_tests/CMakeLists.txt](libnd4j/tests_cpu/layers_tests/CMakeLists.txt)
- [libnd4j/tests_cpu/libnd4j_tests/CMakeLists.txt](libnd4j/tests_cpu/libnd4j_tests/CMakeLists.txt)

</details>



## Purpose and Scope

This page documents the CMake-based build system for the native C++ library (libnd4j) in DeepLearning4J. It covers the configuration, compilation, and optimization of the native components that power ND4J's core numerical operations. For information about the Maven build configuration used to integrate with Java, see [Maven Build Configuration](#2.2).

## Overview

The libnd4j library forms the native computation core of the DeepLearning4J ecosystem, providing high-performance numerical operations that are essential for deep learning computations. The library supports multiple platforms, processor architectures, and computation backends (CPU, CUDA), requiring a sophisticated build system based on CMake.

```mermaid
flowchart TD
    subgraph "LibND4J Build System"
        CMakeConfig["CMake Configuration"]
        BuildScript["Build Scripts"]
        PlatformDetection["Platform Detection"]
        BackendSelection["Backend Selection\nCPU/CUDA"]
        CompilationProcess["Compilation Process"]
        OptimizationSteps["Optimization Steps"]
        TestExecution["Test Execution"]
    
        CMakeConfig --> PlatformDetection
        CMakeConfig --> BackendSelection
        PlatformDetection --> BuildScript
        BackendSelection --> BuildScript
        BuildScript --> CompilationProcess
        CompilationProcess --> OptimizationSteps
        CompilationProcess --> TestExecution
    end

    subgraph "Integration Points"
        MavenBuild["Maven Build"]
        JavacppPlugin["JavaCPP Plugin"]
        DeepLearning4J["DeepLearning4J"]
        
        MavenBuild --> JavacppPlugin
        JavacppPlugin --> DeepLearning4J
    end

    BuildScript --> MavenBuild
    OptimizationSteps --> JavacppPlugin
```

Sources: [libnd4j/CMakeLists.txt:1-921](), [libnd4j/buildnativeoperations.sh:1-100](), [libnd4j/pom.xml:1-100]()

## Key Build System Components

### Directory Structure

The build system is organized into several key directories and files:

- `libnd4j/`: Root directory for the native library
  - `CMakeLists.txt`: Main CMake configuration
  - `buildnativeoperations.sh`: Main build script
  - `include/`: C++ header files and implementation
  - `tests_cpu/`: CPU-specific tests
  - `CMakePresets.json`: Predefined build configurations

### CMake Configuration and Operation Selection

The main CMake configuration file (`CMakeLists.txt`) defines build options, dependencies, compilation flags, and platform-specific settings. A key feature is the selective operation and type compilation system that allows building only specific operations and data types.

#### Operation Selection Mechanism

The build system supports two modes for operation inclusion:

1. **All Operations Mode** (`SD_ALL_OPS=true`): Includes all available operations
2. **Selective Operations Mode**: Only includes specified operations from `SD_OPS_LIST`

```cmake
if(SD_ALL_OPS OR "${SD_OPS_LIST}" STREQUAL "")
    add_compile_definitions(SD_ALL_OPS=1)
else()
    foreach(OP ${SD_OPS_LIST})
        add_compile_definitions(OP_${OP}=1)
    endforeach()
endif()
```

#### Type Selection Mechanism

Similarly, the system supports selective data type compilation through `SD_TYPES_LIST`:

```cmake
if(SD_TYPES_LIST_COUNT GREATER 0)
    add_compile_definitions(SD_SELECTIVE_TYPES)
    foreach(SD_TYPE ${SD_TYPES_LIST})
        string(TOUPPER ${SD_TYPE} SD_TYPE_UPPERCASE)
        add_compile_definitions(HAS_${SD_TYPE_UPPERCASE})
    endforeach()
endif()
```

The system generates `include/generated/include_ops.h` containing the selected operation and type definitions.

```mermaid
flowchart TD
    subgraph "CMake Configuration Components"
        MainCMake["Main CMakeLists.txt"]
        BLASCMake["BLAS CMakeLists.txt"]
        TestCMake["Test CMakeLists.txt"]
        CMakePresets["CMakePresets.json"]
        
        MainCMake --> BLASCMake
        MainCMake --> TestCMake
        CMakePresets --> MainCMake
    end
    
    subgraph "CMake Build Options"
        BuildType["CMAKE_BUILD_TYPE\nDebug/Release"]
        Platform["Platform Selection\nlinux/macos/windows/android/ios"]
        Arch["Architecture\nx86-64/armv8-a/etc"]
        Backend["Backend\nCPU/CUDA"]
        Extensions["Extensions\navx2/avx512"]
        LibType["Library Type\nStatic/Dynamic"]
        Optimization["Optimization Level"]
        
        BuildType --> MainCMake
        Platform --> MainCMake
        Arch --> MainCMake
        Backend --> MainCMake
        Extensions --> MainCMake
        LibType --> MainCMake
        Optimization --> MainCMake
    end
    
    subgraph "External Dependencies"
        FlatBuffers["FlatBuffers"]
        OpenBLAS["OpenBLAS"]
        CUDA["CUDA Libraries"]
        ONEDNN["ONEDNN (optional)"]
        
        FlatBuffers --> MainCMake
        OpenBLAS --> BLASCMake
        CUDA --> BLASCMake
        ONEDNN --> BLASCMake
    end
```

Sources: [libnd4j/CMakeLists.txt:1-150](), [libnd4j/blas/CMakeLists.txt:1-100](), [libnd4j/CMakePresets.json:1-165]()

## Build Configuration Options

The build system offers numerous configuration options that can be specified via command-line arguments or environment variables. These options control aspects like the target platform, architecture, optimization level, and which backend to use.

### Key Configuration Options

| Option | Description | Default | Possible Values |
|--------|-------------|---------|-----------------|
| `build-type` | Build configuration | `release` | `release`, `debug` |
| `chip` | Computation backend | `cpu` | `cpu`, `cuda` |
| `arch` | Target architecture | `x86-64` | `x86-64`, `armv8-a`, `power8`, etc. |
| `extension` | CPU extension set | - | `avx2`, `avx512` |
| `compute` | CUDA compute capability | `all` | `all`, `auto`, specific values like `60`, `70`, etc. |
| `libtype` | Library type | `dynamic` | `dynamic`, `static` |
| `helper` | Additional helper libraries | - | `onednn`, `cudnn`, `armcompute` |
| `operations` | Which operations to include | All | Comma-separated list of operations |
| `datatypes` | Which data types to support | All | Comma-separated list of data types |
| `sanitize` | Enable sanitizers | `OFF` | `ON`, `OFF` |
| `functrace` | Enable function tracing | `OFF` | `ON`, `OFF` |

Sources: [libnd4j/buildnativeoperations.sh:60-100](), [libnd4j/CMakeLists.txt:23-36](), [libnd4j/pom.xml:44-95]()

### Using CMake Presets

For convenience, common build configurations are defined as presets in `CMakePresets.json`. These presets provide ready-to-use configurations for different scenarios.

```bash
# Using a preset for CPU build
cmake --preset base_cpu
```

Available presets include:
- `base_cpu`: Basic CPU configuration with debugging enabled
- `base_cpu_tests`: CPU configuration with tests enabled
- `base_cuda`: Basic CUDA configuration
- `cuda_cudnn`: CUDA configuration with cuDNN support
- `cuda_cudnn_debug`: Debug build with CUDA and cuDNN

Sources: [libnd4j/CMakePresets.json:1-165]()

## Backend-specific Configurations

### CPU Backend

The CPU backend is the default and most portable option. It includes optimizations for various instruction sets like AVX, AVX2, and AVX512 when available.

```mermaid
flowchart TD
    subgraph "CPU Backend Components"
        CPUBackend["CPU Backend Build"]
        BlasConfig["BLAS Configuration"]
        OpenBLASInt["OpenBLAS Integration"]
        ONEDNN["ONEDNN Support (optional)"]
        SIMD["SIMD Optimizations"]
        
        CPUBackend --> BlasConfig
        BlasConfig --> OpenBLASInt
        BlasConfig --> ONEDNN
        CPUBackend --> SIMD
    end
    
    subgraph "Architecture-specific Optimizations"
        X86["x86-64 Optimizations"]
        ARM["ARM Optimizations"]
        POWER["POWER Optimizations"]
        
        X86 --> AVX["AVX Instructions"]
        X86 --> AVX2["AVX2 Instructions"]
        X86 --> AVX512["AVX512 Instructions"]
        ARM --> NEON["NEON Instructions"]
        POWER --> VSX["VSX Instructions"]
        
        SIMD --> X86
        SIMD --> ARM
        SIMD --> POWER
    end
```

Sources: [libnd4j/blas/CMakeLists.txt:215-350](), [libnd4j/CMakeLists.txt:593-611]()

### CUDA Backend

The CUDA backend provides GPU acceleration using NVIDIA's CUDA platform. It requires the CUDA Toolkit to be installed and can optionally use cuDNN for additional deep learning optimizations.

```mermaid
flowchart TD
    subgraph "CUDA Backend Components"
        CUDABackend["CUDA Backend Build"]
        CUDALib["CUDA Libraries"]
        cuBLAS["cuBLAS Integration"]
        cuSolver["cuSolver Integration"]
        cuDNN["cuDNN Support (optional)"]
        
        CUDABackend --> CUDALib
        CUDALib --> cuBLAS
        CUDALib --> cuSolver
        CUDABackend --> cuDNN
    end
    
    subgraph "CUDA Compilation Process"
        TemplateGen["Template Generation"]
        NVCCCompile["NVCC Compilation"]
        PTXGeneration["PTX Generation"]
        
        TemplateGen --> NVCCCompile
        NVCCCompile --> PTXGeneration
    end
    
    subgraph "Compute Capability"
        ComputeCapSelector["Compute Capability Selection"]
        SM60["SM 6.0 (Pascal)"]
        SM70["SM 7.0 (Volta)"]
        SM75["SM 7.5 (Turing)"]
        SM80["SM 8.0 (Ampere)"]
        SM86["SM 8.6 (Ampere)"]
        SM90["SM 9.0 (Hopper)"]
        
        ComputeCapSelector --> SM60
        ComputeCapSelector --> SM70
        ComputeCapSelector --> SM75
        ComputeCapSelector --> SM80
        ComputeCapSelector --> SM86
        ComputeCapSelector --> SM90
    end
    
    CUDABackend --> TemplateGen
    CUDABackend --> ComputeCapSelector
```

Sources: [libnd4j/blas/CMakeLists.txt:246-533](), [libnd4j/CMakeLists.txt:83-148]()

## Build Process

The build process for libnd4j is typically initiated through the `buildnativeoperations.sh` script, which handles the CMake configuration and build steps. This script passes the appropriate options to CMake based on the specified platform, architecture, and backend.

### Basic Build Flow

1. **Platform Detection**: The script detects the host platform and sets appropriate defaults
2. **CMake Configuration**: CMake is configured with the specified options
3. **Code Generation**: Type-specific code is generated for templated functions
4. **Compilation**: The C++ code is compiled into object files
5. **Linking**: Object files are linked into the final library
6. **Testing**: If tests are enabled, they are built and executed

```mermaid
flowchart TD
    subgraph "Build Process Flow"
        Start["Start Build"] --> PlatformDetect["Detect Platform"]
        PlatformDetect --> ParseArgs["Parse Arguments"]
        ParseArgs --> SetDefaults["Set Default Options"]
        SetDefaults --> ConfigureCMake["Configure CMake"]
        ConfigureCMake --> GenerateCode["Generate Type-specific Code"]
        GenerateCode --> Compile["Compile C++ Code"]
        Compile --> Link["Link Library"]
        Link --> Test["Run Tests (if enabled)"]
        Test --> End["End Build"]
    end
    
    subgraph "Input Parameters"
        BuildType["Build Type"]
        Backend["Backend"]
        Architecture["Architecture"]
        Extensions["CPU Extensions"]
        ComputeCap["Compute Capability"]
        LibraryType["Library Type"]
        Helpers["Helper Libraries"]
        Operations["Operations Set"]
        DataTypes["Data Types"]
    end
    
    BuildType --> ParseArgs
    Backend --> ParseArgs
    Architecture --> ParseArgs
    Extensions --> ParseArgs
    ComputeCap --> ParseArgs
    LibraryType --> ParseArgs
    Helpers --> ParseArgs
    Operations --> ParseArgs
    DataTypes --> ParseArgs
```

Sources: [libnd4j/buildnativeoperations.sh:1-300]()

### Example Build Commands

Here are some common build commands for different scenarios:

```bash
# Basic CPU build (release mode)
./buildnativeoperations.sh

# Debug build for CPU
./buildnativeoperations.sh --build-type debug

# CUDA build with specific compute capability
./buildnativeoperations.sh --chip cuda --compute 80

# CPU build with AVX2 extensions
./buildnativeoperations.sh --chip-extension avx2

# Build with oneDNN helper
./buildnativeoperations.sh --helper onednn

# Build static library
./buildnativeoperations.sh --libtype static
```

Sources: [libnd4j/buildnativeoperations.sh:650-700]()

## Code Generation and Template Instantiation

The libnd4j build system implements a sophisticated code generation system that creates type-specific instantiations from C++ templates. This enables support for multiple data types while maintaining compilation efficiency and type safety.

### Code Generation Functions

The CMake build system includes three primary code generation functions:

#### genCompilation Function

The `genCompilation` function processes template files (`.cpp.in` or `.cu.in`) and generates type-specific versions based on template parameters:

- Processes files with `#cmakedefine SD_(INTEGER|COMMON|FLOAT|PAIRWISE)_TYPES_GEN` markers
- Generates multiple files for different type indices
- Creates output in `${CMAKE_BINARY_DIR}/compilation_units/`

#### genPartitionCombination Function  

The `genPartitionCombination` function generates CPU-specific combination files:

- Supports 2-way and 3-way type combinations
- Uses placeholder replacement (`@COMB1@`, `@COMB2@`, `@COMB3@`)
- Creates files like `pairwise_instantiation_${COMB1}_${COMB2}_${COMB3}.cpp`

#### genSingleFunctionCuda Function

The `genSingleFunctionCuda` function creates individual CUDA files for each type combination:

- Extracts class and method names using regex
- Generates unique filenames with signature hashes
- Creates single function instantiations like `template void ClassName::methodName<Type1, Type2, Type3>(...)`

### Template Processing Workflow

```mermaid
flowchart TD
    InputTemplate["Template Files (.in)"] --> genCompilation["genCompilation()"]
    InputTemplate --> genPartitionCombination["genPartitionCombination()"]
    InputTemplate --> genSingleFunctionCuda["genSingleFunctionCuda()"]
    
    TypeFlags["SD_*_TYPES_GEN Flags"] --> genCompilation
    CombinationString["Type Combination Strings"] --> genPartitionCombination
    CombinationString --> genSingleFunctionCuda
    
    genCompilation --> CPUFiles["CPU Type-specific Files"]
    genPartitionCombination --> CPUCombFiles["CPU Combination Files"]  
    genSingleFunctionCuda --> CUDAFiles["CUDA Function Files"]
    
    CPUFiles --> CompilationUnits["${CMAKE_BINARY_DIR}/compilation_units/"]
    CPUCombFiles --> CompilationUnits
    CUDAFiles --> CompilationUnits
    
    CompilationUnits --> FinalLibrary["libnd4j Library"]
```

### Type Range Definitions

The system defines specific ranges for different type categories:

- `SD_INTEGER_TYPES_END`: 7
- `SD_COMMON_TYPES_END`: 12  
- `SD_FLOAT_TYPES_END`: 3
- `SD_PAIRWISE_TYPES_END`: 12

These ranges control how many type-specific files are generated for each template.

Sources: [libnd4j/CMakeLists.txt:505-580](), [libnd4j/CMakeLists.txt:583-650](), [libnd4j/CMakeLists.txt:653-742]()

## Integration with Maven

The libnd4j native library is integrated into the Java ecosystem through Maven and the JavaCPP plugin. The `pom.xml` file defines how the native library is built, packaged, and made available to Java applications.

Maven profiles control the build configuration based on platform, architecture, and backend. These profiles set properties that are passed to the build script.

```mermaid
flowchart TD
    subgraph "Maven Build System"
        MavenPOM["Maven POM"]
        Profiles["Maven Profiles"]
        Properties["Build Properties"]
        JavaCPP["JavaCPP Plugin"]
        
        MavenPOM --> Profiles
        Profiles --> Properties
        Properties --> JavaCPP
    end
    
    subgraph "Native Build Integration"
        BuildScript["buildnativeoperations.sh"]
        CMake["CMake Configuration"]
        NativeBuild["Native Build Process"]
        
        Properties --> BuildScript
        BuildScript --> CMake
        CMake --> NativeBuild
    end
    
    subgraph "Output Artifacts"
        CPULib["CPU Library (nd4jcpu)"]
        CUDALib["CUDA Library (nd4jcuda)"]
        JavaJAR["Java JAR with Native Bindings"]
        
        NativeBuild --> CPULib
        NativeBuild --> CUDALib
        CPULib --> JavaJAR
        CUDALib --> JavaJAR
    end
    
    JavaCPP --> JavaJAR
```

Sources: [libnd4j/pom.xml:1-576]()

## Testing Framework

The libnd4j build system includes a comprehensive testing framework built on Google Test. Tests are automatically built and executed when the `--tests` flag is passed to the build script.

The test framework is configured in `tests_cpu/layers_tests/CMakeLists.txt` and uses the same build system as the main library, ensuring that tests run with the same configuration and optimizations.

Sources: [libnd4j/tests_cpu/layers_tests/CMakeLists.txt:1-232](), [libnd4j/tests_cpu/libnd4j_tests/CMakeLists.txt:1-303]()

## Debugging and Development Support

The build system provides comprehensive debugging utilities controlled through CMake definitions and build script options.

### Print Indices Debugging

Tracks loop iterations and array access patterns to identify out-of-bounds issues:

```bash
./buildnativeoperations.sh --print-indices ON
```

This enables the `PRINT_INDICES` compile definition, allowing debug output in loops:

```cpp
#if defined(PRINT_INDICES)
    printf("i: %lld xEws %lld ReduceBoolFunction<X, Z>::execScalar\n", i, xEws);
#endif
```

### Print Math Debugging

Provides detailed tracking of mathematical operations through the `SD_PRINT_MATH` system:

```bash
./buildnativeoperations.sh --print-math ON
```

This enables specialized math debugging functions like `sd_print_math()` and `sd_print_math2()` in [libnd4j/include/math/platformmath.h:86-249]().

The system supports type-specific debugging with templates and can be filtered by function name using the `PRINT_MATH_FUNCTION_NAME` environment variable.

### Function Tracing

Enables comprehensive call stack tracking through GCC's function instrumentation:

```bash
./buildnativeoperations.sh --functrace ON
```

Sets `SD_GCC_FUNCTRACE=ON`, which configures:
- `-finstrument-functions` for entry/exit tracking
- `-rdynamic` for symbol resolution
- Integration with debugging libraries (`-lbfd`, `-lunwind`, `-ldw`)

### Memory Sanitizers

Enables runtime checking for memory errors and undefined behavior:

```bash
./buildnativeoperations.sh --sanitize ON --sanitizers "address,undefined,float-divide-by-zero,float-cast-overflow"
```

The system supports multiple sanitizer combinations:
- **Thread sanitizers**: `thread,undefined,float-divide-by-zero,float-cast-overflow`
- **Address sanitizers**: `address,undefined,float-divide-by-zero,float-cast-overflow`

### Preprocessor Output

Enables preprocessor-only mode for debugging macro expansions:

```bash
./buildnativeoperations.sh --preprocess ON
```

When enabled, the build system runs CMake with `SD_PREPROCESS=ON` and exits after preprocessing, generating preprocessed files for macro analysis.

### Build Information System

The `buildInfo()` function in [libnd4j/include/build_info.cpp:39-108]() provides runtime information about build configuration, including:

- Compiler version and type
- CUDA version (if applicable)
- Enabled features (`HAVE_ONEDNN`, `HAVE_ARMCOMPUTE`, etc.)
- Architecture information
- Debugging flags status

Sources: [libnd4j/buildnativeoperations.sh:113-125](), [libnd4j/CMakeLists.txt:59-71](), [libnd4j/include/build_info.cpp:25-108](), [libnd4j/include/math/platformmath.h:86-249]()

## Platform-Specific Configurations

The build system includes specialized configurations for different platforms, ensuring optimal performance and compatibility.

### Linux

- Default platform with full support for CPU and CUDA backends
- Supports AVX, AVX2, and AVX512 extensions on x86_64 architecture
- Additional optimizations for ARM and POWER architectures

### macOS

- Support for CPU backend
- Optimizations for Apple Silicon (ARM64) and Intel processors
- Special handling for framework and dynamic library integration

### Windows

- Support through MSYS2/MinGW or Visual Studio
- Custom handling for compilation flags and linking
- Special integration with CUDA on Windows systems

### Android

- Cross-compilation support for ARM and x86 architectures
- Integration with the Android NDK
- Static linking of dependencies for better compatibility

### iOS

- Support for iOS devices and simulators
- Specialized toolchain files for cross-compilation
- Static linking for App Store compliance

Sources: [libnd4j/buildnativeoperations.sh:245-411](), [libnd4j/blas/CMakeLists.txt:37-57](), [libnd4j/CMakeLists.txt:570-591]()

## Conclusion

The libnd4j CMake build system is a sophisticated and flexible framework for building the native components of DeepLearning4J. It handles multiple platforms, architectures, and backends while providing optimization opportunities and debugging support.

Understanding this build system is essential for contributing to the core libnd4j library or customizing it for specific deployment scenarios. The combination of CMake, Maven, and platform-specific optimizations ensures that the library can deliver high performance across a wide range of computing environments.

---

# Page: Core Libraries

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

# Page: ND4J API and Factory System

# ND4J API and Factory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/ops/special_random_ops.h](libnd4j/include/ops/special_random_ops.h)
- [libnd4j/include/system/op_boilerplate.h](libnd4j/include/system/op_boilerplate.h)
- [libnd4j/include/types/bfloat16.h](libnd4j/include/types/bfloat16.h)
- [libnd4j/include/types/float16.h](libnd4j/include/types/float16.h)
- [libnd4j/include/types/float8.h](libnd4j/include/types/float8.h)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/blas/BlasBufferUtil.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/blas/BlasBufferUtil.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/blas/params/GemmParams.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/blas/params/GemmParams.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/blas/params/GemvParameters.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/blas/params/GemvParameters.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/INDArray.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/INDArray.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/BaseNDArrayFactory.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/BaseNDArrayFactory.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Environment.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Environment.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/NDArrayFactory.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/NDArrayFactory.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/indexing/NDArrayIndex.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/indexing/NDArrayIndex.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/CpuNDArrayFactory.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/CpuNDArrayFactory.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/NDArray.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/NDArray.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AllocationPoint.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AllocationPoint.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/CudaDeallocator.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/CudaDeallocator.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/concurrency/CudaAffinityManager.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/concurrency/CudaAffinityManager.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/JCublasNDArray.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/JCublasNDArray.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/JCublasNDArrayFactory.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/JCublasNDArrayFactory.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/src/main/java/org/nd4j/linalg/cpu/nativecpu/CpuEnvironment.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/src/main/java/org/nd4j/linalg/cpu/nativecpu/CpuEnvironment.java)

</details>



## Purpose and Scope

This document covers the ND4J API and Factory System, which provides the core abstraction layer for creating and managing N-dimensional arrays in the DeepLearning4J ecosystem. The factory system handles backend selection (CPU vs CUDA), array creation, and provides a unified interface for linear algebra operations across different hardware platforms.

For information about memory management and allocation strategies, see [Memory Management](#3.3). For details about the native C++ implementation, see [Operations Framework](#3.5). For SameDiff integration, see [SameDiff: Automatic Differentiation](#4).

## Architecture Overview

The ND4J factory system implements a multi-layered architecture that abstracts hardware-specific implementations behind a common API. The system automatically detects and selects appropriate backends based on available hardware and dependencies.

### System Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        Nd4j["Nd4j<br/>Static Factory Class"]
        INDArray["INDArray<br/>Array Interface"]
        Namespaces["Namespaces<br/>math, random, nn, linalg"]
    end
    
    subgraph "Factory Abstraction"
        NDArrayFactory["NDArrayFactory<br/>Factory Interface"]
        BaseNDArrayFactory["BaseNDArrayFactory<br/>Base Implementation"]
    end
    
    subgraph "Backend Selection"
        Nd4jBackend["Nd4jBackend<br/>Backend Discovery"]
        BackendLoader["ServiceLoader<br/>Backend Discovery"]
    end
    
    subgraph "CPU Backend"
        CpuNDArrayFactory["CpuNDArrayFactory<br/>CPU Factory"]
        NDArray["NDArray<br/>CPU Implementation"]
        CpuBlas["CPU BLAS<br/>Native Operations"]
    end
    
    subgraph "CUDA Backend"
        JCublasNDArrayFactory["JCublasNDArrayFactory<br/>CUDA Factory"]
        JCublasNDArray["JCublasNDArray<br/>CUDA Implementation"]
        CudaBlas["CUDA BLAS<br/>GPU Operations"]
    end
    
    Nd4j --> NDArrayFactory
    Nd4j --> Namespaces
    INDArray --> BaseNDArray["BaseNDArray<br/>Common Implementation"]
    
    NDArrayFactory --> BaseNDArrayFactory
    BaseNDArrayFactory --> CpuNDArrayFactory
    BaseNDArrayFactory --> JCublasNDArrayFactory
    
    Nd4jBackend --> BackendLoader
    BackendLoader --> CpuNDArrayFactory
    BackendLoader --> JCublasNDArrayFactory
    
    CpuNDArrayFactory --> NDArray
    CpuNDArrayFactory --> CpuBlas
    JCublasNDArrayFactory --> JCublasNDArray
    JCublasNDArrayFactory --> CudaBlas
    
    BaseNDArray --> NDArray
    BaseNDArray --> JCublasNDArray
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:1-250](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java:159-232](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/NDArrayFactory.java:37-48]()

## Factory System Components

### Nd4j Static Factory Class

The `Nd4j` class serves as the primary entry point for all NDArray operations. It provides static methods for array creation, configuration management, and access to specialized operation namespaces.

```mermaid
graph LR
    subgraph "Nd4j Static Methods"
        CreateMethods["create()<br/>zeros()<br/>ones()<br/>eye()"]
        ConfigMethods["setDefaultFactory()<br/>getExecutioner()<br/>getDataBufferFactory()"]
        Namespaces["math<br/>random<br/>nn<br/>linalg<br/>cnn<br/>rnn"]
    end
    
    subgraph "Backend Management"
        BackendInit["backend<br/>INSTANCE<br/>OP_EXECUTIONER_INSTANCE"]
        FactoryInstances["DATA_BUFFER_FACTORY_INSTANCE<br/>DISTRIBUTION_FACTORY<br/>CONVOLUTION_INSTANCE"]
    end
    
    CreateMethods --> BackendInit
    ConfigMethods --> FactoryInstances
    Namespaces --> CreateMethods
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:124-317](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:215-242]()

### Backend Discovery and Loading

The backend system uses Java's ServiceLoader mechanism to automatically discover and load available backends based on classpath dependencies.

```mermaid
graph TD
    subgraph "Backend Loading Process"
        ServiceLoader["ServiceLoader<Nd4jBackend><br/>Java SPI Discovery"]
        BackendList["Available Backends<br/>CPU, CUDA priorities"]
        Selection["Backend Selection<br/>Priority-based"]
    end
    
    subgraph "Backend Validation"
        AvailabilityCheck["isAvailable()<br/>Hardware Detection"]
        CapabilityCheck["canRun()<br/>OS/Architecture Check"]
        PriorityOrder["getPriority()<br/>BACKEND_PRIORITY_CPU/GPU"]
    end
    
    subgraph "Backend Types"
        CpuBackend["CPU Backend<br/>nd4j-native"]
        CudaBackend["CUDA Backend<br/>nd4j-cuda"]
        FallbackMode["Dynamic Loading<br/>Classpath Extension"]
    end
    
    ServiceLoader --> BackendList
    BackendList --> AvailabilityCheck
    AvailabilityCheck --> CapabilityCheck
    CapabilityCheck --> PriorityOrder
    PriorityOrder --> Selection
    
    Selection --> CpuBackend
    Selection --> CudaBackend
    Selection --> FallbackMode
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java:159-232](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java:39-103]()

## NDArray Factory Interface

The `NDArrayFactory` interface defines the contract for creating NDArrays across different backends. Each backend provides its own implementation while maintaining API compatibility.

### Factory Method Categories

| Method Category | Purpose | Example Methods |
|-----------------|---------|-----------------|
| Array Creation | Basic array construction | `create()`, `zeros()`, `ones()` |
| Shape Operations | Array reshaping and manipulation | `concat()`, `pullRows()`, `shuffle()` |
| Data Type Support | Type-specific creation | `create(DataType, long[], MemoryWorkspace)` |
| Backend Operations | Hardware-specific optimizations | `toFlattened()`, `specialConcat()` |
| Random Generation | Stochastic array creation | `rand()`, `randn()`, distribution sampling |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/NDArrayFactory.java:95-406]()

### Backend-Specific Implementations

```mermaid
graph LR
    subgraph "CPU Implementation"
        CpuFactory["CpuNDArrayFactory"]
        CpuArray["NDArray"]
        CpuBlas["CpuBlas<br/>CpuLevel1/2/3<br/>CpuLapack"]
        NativeOps["Native CPU Operations<br/>OpenBLAS Integration"]
    end
    
    subgraph "CUDA Implementation"
        CudaFactory["JCublasNDArrayFactory"]
        CudaArray["JCublasNDArray"]
        CudaBlas["CudaBlas<br/>JcublasLevel1/2/3<br/>JcublasLapack"]
        CudaOps["CUDA Operations<br/>cuBLAS/cuDNN"]
    end
    
    subgraph "Common Interface"
        FactoryInterface["NDArrayFactory"]
        ArrayInterface["INDArray"]
        BlasInterface["Blas/Level1/Level2/Level3"]
    end
    
    FactoryInterface --> CpuFactory
    FactoryInterface --> CudaFactory
    ArrayInterface --> CpuArray
    ArrayInterface --> CudaArray
    BlasInterface --> CpuBlas
    BlasInterface --> CudaBlas
    
    CpuFactory --> NativeOps
    CudaFactory --> CudaOps
```

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/CpuNDArrayFactory.java:52-83](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/JCublasNDArrayFactory.java:64-76]()

## Array Creation and Initialization

### Creation Pattern Flow

```mermaid
graph TD
    subgraph "User API Call"
        UserCall["Nd4j.create(shape)"]
        NamespaceCall["Nd4j.zeros()<br/>Nd4j.ones()<br/>Nd4j.random()"]
    end
    
    subgraph "Factory Delegation"
        StaticFactory["Nd4j.INSTANCE<br/>NDArrayFactory"]
        FactoryMethod["factory.create()"]
        ShapeDesc["LongShapeDescriptor<br/>Shape + DataType + Order"]
    end
    
    subgraph "Backend Implementation"
        BackendCreate["Backend-specific create()"]
        BufferAlloc["DataBuffer allocation"]
        ShapeInfo["Shape information buffer"]
        ArrayConstruct["INDArray construction"]
    end
    
    subgraph "Memory Management"
        Workspace["MemoryWorkspace<br/>Scoped allocation"]
        DataBuffer["DataBuffer<br/>Type-specific storage"]
        NativeAlloc["Native memory<br/>Host/Device allocation"]
    end
    
    UserCall --> StaticFactory
    NamespaceCall --> StaticFactory
    StaticFactory --> FactoryMethod
    FactoryMethod --> ShapeDesc
    ShapeDesc --> BackendCreate
    
    BackendCreate --> BufferAlloc
    BackendCreate --> ShapeInfo
    BufferAlloc --> ArrayConstruct
    ShapeInfo --> ArrayConstruct
    
    BufferAlloc --> Workspace
    Workspace --> DataBuffer
    DataBuffer --> NativeAlloc
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:603-648](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java:288-307]()

### Key Code Entities

| Entity | Type | Purpose | Location |
|--------|------|---------|----------|
| `Nd4j` | Static Factory | Main entry point for array operations | [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:124]() |
| `NDArrayFactory` | Interface | Factory contract for backends | [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/NDArrayFactory.java:37]() |
| `BaseNDArrayFactory` | Abstract Class | Common factory implementation | [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/BaseNDArrayFactory.java:47]() |
| `Nd4jBackend` | Abstract Class | Backend discovery and loading | [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java:37]() |
| `INDArray` | Interface | N-dimensional array contract | [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/INDArray.java:44]() |
| `BaseNDArray` | Abstract Class | Common array implementation | [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ndarray/BaseNDArray.java:106]() |

### Initialization Sequence

The factory system follows a well-defined initialization sequence that ensures proper backend loading and configuration:

1. **Static Initialization**: `Nd4j` class loads and initializes the context through `initContext()`
2. **Backend Discovery**: ServiceLoader discovers available backends on classpath
3. **Backend Selection**: Backends are ranked by priority and availability
4. **Factory Registration**: Selected backend's factory becomes the default `INSTANCE`
5. **Component Initialization**: OpExecutioner, DataBufferFactory, and other components are set up

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:246-250](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java:165-207]()

## Configuration and Environment

The factory system provides extensive configuration options through environment variables, system properties, and programmatic APIs. Key configuration aspects include:

- **Data Type Selection**: Default floating point precision (`DTYPE`)
- **Memory Ordering**: Array layout ('c' or 'f' order)
- **Backend Priority**: CPU vs GPU preference
- **Workspace Management**: Memory allocation strategies
- **Debug Options**: Logging and profiling configuration

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:177-206](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Environment.java:33-58]()

---

# Page: NDArray Implementation and Data Structures

# NDArray Implementation and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ADRs/0030 - Type Promotion.md](ADRs/0030 - Type Promotion.md)
- [ADRs/0031 - New generate combinations macros.md](ADRs/0031 - New generate combinations macros.md)
- [libnd4j/include/array/ArrayOptions.h](libnd4j/include/array/ArrayOptions.h)
- [libnd4j/include/array/NDArray.h](libnd4j/include/array/NDArray.h)
- [libnd4j/include/array/NDArray.hXX](libnd4j/include/array/NDArray.hXX)
- [libnd4j/include/array/cpu/DataBuffer.cpp](libnd4j/include/array/cpu/DataBuffer.cpp)
- [libnd4j/include/array/impl/DataBuffer.cpp](libnd4j/include/array/impl/DataBuffer.cpp)
- [libnd4j/include/helpers/impl/reshapeNoCopy.cpp](libnd4j/include/helpers/impl/reshapeNoCopy.cpp)
- [libnd4j/include/helpers/reshapeNoCopy.h](libnd4j/include/helpers/reshapeNoCopy.h)
- [libnd4j/include/legacy/NativeOpExecutioner.h](libnd4j/include/legacy/NativeOpExecutioner.h)
- [libnd4j/include/legacy/NativeOps.h](libnd4j/include/legacy/NativeOps.h)
- [libnd4j/include/legacy/cpu/NativeOpExecutioner.cpp](libnd4j/include/legacy/cpu/NativeOpExecutioner.cpp)
- [libnd4j/include/legacy/cpu/NativeOps.cpp](libnd4j/include/legacy/cpu/NativeOps.cpp)
- [libnd4j/include/legacy/cuda/BlasVersionHelper.cu](libnd4j/include/legacy/cuda/BlasVersionHelper.cu)
- [libnd4j/include/legacy/cuda/NativeOps.cu](libnd4j/include/legacy/cuda/NativeOps.cu)
- [libnd4j/include/legacy/impl/NativeOpsHelpers.cpp](libnd4j/include/legacy/impl/NativeOpsHelpers.cpp)
- [libnd4j/include/legacy/impl/cnpy.cpp](libnd4j/include/legacy/impl/cnpy.cpp)
- [libnd4j/include/ops/declarable/generic/datatypes/cast.cpp](libnd4j/include/ops/declarable/generic/datatypes/cast.cpp)
- [libnd4j/include/ops/declarable/generic/shape/reshape_no_copy.cpp](libnd4j/include/ops/declarable/generic/shape/reshape_no_copy.cpp)
- [libnd4j/include/system/type_boilerplate.h](libnd4j/include/system/type_boilerplate.h)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/evaluation/BaseEvaluation.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/evaluation/BaseEvaluation.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/OpExecutioner.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/OpExecutioner.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/ReshapeNoCopy.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/ReshapeNoCopy.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/shape/PaddingUtils.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/shape/PaddingUtils.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/shape/options/ArrayOptionsHelper.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/shape/options/ArrayOptionsHelper.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/NativeOps.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/NativeOps.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/NativeOpExecutioner.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/NativeOpExecutioner.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaExecutioner.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaExecutioner.java)
- [platform-tests/bin/java](platform-tests/bin/java)
- [platform-tests/pom.xml](platform-tests/pom.xml)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/evaluation/RegressionEvalTest.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/evaluation/RegressionEvalTest.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/ReduceOpsSmokeTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/ReduceOpsSmokeTests.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/dataset/MultiDataSetTest.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/dataset/MultiDataSetTest.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/indexing/ShapeInfoTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/indexing/ShapeInfoTests.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/mixed/MixedDataTypesTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/mixed/MixedDataTypesTests.java)

</details>



This document covers the core implementation of N-dimensional arrays in the deeplearning4j ecosystem, focusing on the native C++ implementation in libnd4j and its integration with the Java API layer. It examines the data structures, memory management, shape handling, and backend abstraction mechanisms that enable efficient tensor operations across CPU and CUDA platforms.

For information about the high-level ND4J Java API and factory patterns, see [ND4J API and Factory System](#3.1). For details about memory allocation strategies and workspace management, see [Memory Management](#3.3).

## Dual-Layer Architecture

The NDArray implementation follows a dual-layer architecture where Java provides the high-level API while C++ handles the core computational logic and memory management.

```mermaid
graph TB
    subgraph "Java Layer"
        INDArray["INDArray Interface<br/>org.nd4j.linalg.api.ndarray"]
        JavaNDArray["Java NDArray Implementations<br/>JCublasNDArray, NDArray"]
        OpaqueNDArray["OpaqueNDArray<br/>JNI Bridge Object"]
    end
    
    subgraph "JNI Boundary"
        NativeOps["NativeOps Interface<br/>org.nd4j.nativeblas.NativeOps"]
        OpaqueDataBuffer["OpaqueDataBuffer<br/>org.nd4j.nativeblas"]
    end
    
    subgraph "C++ Core Layer"
        NDArrayCpp["sd::NDArray<br/>libnd4j/include/array/NDArray.h"]
        DataBuffer["sd::DataBuffer<br/>Memory Container"]
        ShapeInfo["LongType* _shapeInfo<br/>Shape Metadata"]
        LaunchContext["sd::LaunchContext<br/>Execution Environment"]
    end
    
    subgraph "Backend Implementations"
        CPUBackend["CPU Backend<br/>NativeOpExecutioner"]
        CUDABackend["CUDA Backend<br/>CudaExecutioner"]
    end
    
    INDArray --> JavaNDArray
    JavaNDArray --> OpaqueNDArray
    OpaqueNDArray --> NativeOps
    NativeOps --> NDArrayCpp
    NDArrayCpp --> DataBuffer
    NDArrayCpp --> ShapeInfo
    NDArrayCpp --> LaunchContext
    
    NDArrayCpp --> CPUBackend
    NDArrayCpp --> CUDABackend
```

The Java layer provides type safety and high-level operations, while the C++ layer handles memory-intensive computations and low-level buffer management.

Sources: [libnd4j/include/array/NDArray.h:126](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaExecutioner.java:74](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/NativeOps.java:34]()

## C++ NDArray Core Implementation

The `sd::NDArray` class serves as the fundamental tensor representation, containing pointers to data buffers and shape metadata.

```mermaid
graph TB
    subgraph "sd::NDArray Core Structure"
        NDArrayClass["sd::NDArray"]
        
        subgraph "Data Storage"
            DataBufferPtr["DataBuffer* _buffer<br/>Raw data storage"]
            PrimaryBuffer["void* _primaryBuffer<br/>Host memory"]
            SpecialBuffer["void* _specialBuffer<br/>Device memory"]
        end
        
        subgraph "Shape Metadata"
            ShapeInfoPtr["LongType* _shapeInfo<br/>Shape descriptor"]
            ShapeInfoD["LongType* _shapeInfoD<br/>Device shape info"]
            ShapeInfoBuffer["ConstantShapeBuffer* _shapeInfoBuffer<br/>Cached shape data"]
        end
        
        subgraph "Context and Management"
            LaunchContextPtr["LaunchContext* _context<br/>Execution environment"]
            Length["LongType _length<br/>Cached element count"]
            Offset["LongType _offset<br/>Buffer offset"]
            IsAttached["bool _isAttached<br/>Workspace tracking"]
        end
    end
    
    NDArrayClass --> DataBufferPtr
    NDArrayClass --> ShapeInfoPtr
    NDArrayClass --> LaunchContextPtr
    
    DataBufferPtr --> PrimaryBuffer
    DataBufferPtr --> SpecialBuffer
    
    ShapeInfoPtr --> ShapeInfoD
    ShapeInfoPtr --> ShapeInfoBuffer
```

The core data structure maintains separate pointers for host and device memory, enabling efficient data transfer in CUDA environments while supporting unified access patterns.

Sources: [libnd4j/include/array/NDArray.h:167-204](), [libnd4j/include/array/NDArray.hXX:214-268]()

## Shape Information Management

Shape information is encoded in a compact `LongType` array that contains rank, dimensions, strides, and metadata flags.

```mermaid
graph LR
    subgraph "Shape Info Array Layout"
        Rank["[0] Rank<br/>Number of dimensions"]
        Dims["[1..rank] Dimensions<br/>Size per dimension"]
        Strides["[rank+1..2*rank] Strides<br/>Memory stride per dim"]
        Offset["[2*rank+1] Extra Offset<br/>Base offset"]
        EWS["[2*rank+2] EWS<br/>Element-wise stride"]
        Order["[2*rank+3] Order<br/>C/F layout flag"]
        DataType["[2*rank+4] Data Type<br/>Element type info"]
        ExtraFlags["[2*rank+5] Extra<br/>Additional flags"]
    end
    
    subgraph "Shape Helper Classes"
        ShapeDescriptor["ShapeDescriptor<br/>Builder pattern"]
        ConstantShapeHelper["ConstantShapeHelper<br/>Cached shapes"]
        ShapeBuilders["ShapeBuilders<br/>Factory methods"]
    end
    
    Rank --> Dims
    Dims --> Strides
    Strides --> Offset
    Offset --> EWS
    EWS --> Order
    Order --> DataType
    DataType --> ExtraFlags
    
    ShapeDescriptor --> ConstantShapeHelper
    ConstantShapeHelper --> ShapeBuilders
```

The shape encoding supports both C-order (row-major) and F-order (column-major) layouts, with efficient stride calculations for memory access patterns.

Sources: [libnd4j/include/helpers/shape.h](), [libnd4j/include/array/ShapeDescriptor.h](), [libnd4j/include/helpers/ConstantShapeHelper.h]()

## Data Buffer Architecture

The `DataBuffer` system provides unified memory management across different data types and backend implementations.

```mermaid
graph TB
    subgraph "DataBuffer Hierarchy"
        DataBufferBase["sd::DataBuffer<br/>Base class"]
        
        subgraph "Buffer Storage"
            PrimaryPtr["void* _primaryBuffer<br/>Host memory pointer"]
            SpecialPtr["void* _specialBuffer<br/>Device memory pointer"]
            LenInBytes["LongType _lenInBytes<br/>Buffer size"]
        end
        
        subgraph "Memory Management"
            IsOwnerPrimary["bool _isOwnerPrimary<br/>Host ownership"]
            IsOwnerSpecial["bool _isOwnerSpecial<br/>Device ownership"]
            Workspace["Workspace* _workspace<br/>Memory workspace"]
        end
        
        subgraph "Type System"
            DataType["DataType _dataType<br/>Element type"]
            NumElements["LongType _numElements<br/>Element count"]
        end
    end
    
    subgraph "Backend Specializations"
        CpuDataBuffer["BaseCpuDataBuffer<br/>CPU implementation"]
        CudaDataBuffer["BaseCudaDataBuffer<br/>CUDA implementation"]
    end
    
    DataBufferBase --> PrimaryPtr
    DataBufferBase --> SpecialPtr
    DataBufferBase --> LenInBytes
    DataBufferBase --> IsOwnerPrimary
    DataBufferBase --> IsOwnerSpecial
    DataBufferBase --> Workspace
    DataBufferBase --> DataType
    DataBufferBase --> NumElements
    
    DataBufferBase --> CpuDataBuffer
    DataBufferBase --> CudaDataBuffer
```

The buffer system handles automatic synchronization between host and device memory when needed, supporting lazy evaluation and memory workspace integration.

Sources: [libnd4j/include/array/DataBuffer.h](), [libnd4j/include/array/cpu/DataBuffer.cpp:30-47](), [libnd4j/include/array/impl/DataBuffer.cpp]()

## Memory Layout and Access Patterns

NDArray supports both contiguous and strided memory layouts with optimized access patterns for different operation types.

```mermaid
graph LR
    subgraph "Memory Access Patterns"
        subgraph "Contiguous Layout"
            ContiguousData["[0][1][2][3][4][5]<br/>Sequential elements"]
            ContiguousStride["stride = 1<br/>EWS optimization"]
        end
        
        subgraph "Strided Layout"
            StridedData["[0] _ [1] _ [2] _<br/>Non-contiguous elements"]
            CustomStrides["custom strides<br/>Per-dimension jumps"]
        end
        
        subgraph "View Operations"
            BaseArray["Base NDArray<br/>Original data"]
            ViewArray["View NDArray<br/>Shared buffer"]
            OffsetCalc["offset + strides<br/>Address calculation"]
        end
    end
    
    subgraph "Access Methods"
        LinearAccess["Linear access<br/>getOffset(i)"]
        MultiDimAccess["Multi-dim access<br/>templatedGet()"]
        DirectAccess["Direct buffer access<br/>bufferAsT()"]
    end
    
    ContiguousData --> ContiguousStride
    StridedData --> CustomStrides
    
    BaseArray --> ViewArray
    ViewArray --> OffsetCalc
    
    LinearAccess --> MultiDimAccess
    MultiDimAccess --> DirectAccess
```

The system optimizes for element-wise stride (EWS) when possible, falling back to full stride calculations for complex view operations.

Sources: [libnd4j/include/array/NDArray.hXX:100-115](), [libnd4j/include/array/NDArray.h:140-165]()

## Construction and Lifecycle Patterns

NDArray construction follows several patterns depending on data source and memory management requirements.

```mermaid
graph TD
    subgraph "Construction Patterns"
        EmptyConstruct["Empty Constructor<br/>NDArray(DataType, LaunchContext)"]
        ShapeConstruct["Shape Constructor<br/>NDArray(order, shape, dtype, context)"]
        DataConstruct["Data Constructor<br/>NDArray(order, shape, data, dtype)"]
        BufferConstruct["Buffer Constructor<br/>NDArray(buffer, shapeInfo, context)"]
        CopyConstruct["Copy Constructor<br/>NDArray(NDArray& other)"]
        MoveConstruct["Move Constructor<br/>NDArray(NDArray&& other)"]
    end
    
    subgraph "Memory Allocation"
        WorkspaceAlloc["Workspace Allocation<br/>context->getWorkspace()"]
        DirectAlloc["Direct Allocation<br/>new DataBuffer()"]
        ViewCreation["View Creation<br/>Shared buffer reference"]
    end
    
    subgraph "Shape Processing"
        ShapeValidation["Shape Validation<br/>rank <= SD_MAX_RANK"]
        StrideCalculation["Stride Calculation<br/>updateStrides()"]
        ShapeInfoCreation["ShapeInfo Creation<br/>ConstantShapeHelper"]
    end
    
    EmptyConstruct --> WorkspaceAlloc
    ShapeConstruct --> StrideCalculation
    DataConstruct --> ShapeValidation
    BufferConstruct --> ViewCreation
    CopyConstruct --> ViewCreation
    MoveConstruct --> DirectAlloc
    
    WorkspaceAlloc --> ShapeInfoCreation
    StrideCalculation --> ShapeInfoCreation
    ShapeValidation --> ShapeInfoCreation
```

Construction patterns vary based on whether the array owns its data, shares it with another array, or uses workspace memory for automatic lifecycle management.

Sources: [libnd4j/include/array/NDArray.hXX:271-309](), [libnd4j/include/array/NDArray.hXX:448-498](), [libnd4j/include/array/NDArray.hXX:534-579]()

## Backend Abstraction and Operation Dispatch

Operations are dispatched through a backend-agnostic interface that routes to CPU or CUDA implementations based on the execution context.

```mermaid
graph TB
    subgraph "Operation Dispatch"
        OpExecutioner["OpExecutioner Interface<br/>Abstract operation router"]
        
        subgraph "Backend Implementations"
            CPUExecutioner["NativeOpExecutioner<br/>CPU implementation"]
            CUDAExecutioner["CudaExecutioner<br/>CUDA implementation"]
        end
        
        subgraph "Native Operation Interface"
            NativeOps["NativeOps<br/>JNI bridge functions"]
            OpaqueTypes["Opaque* types<br/>Pointer wrappers"]
        end
        
        subgraph "C++ Operation Kernels"
            CPUKernels["CPU Kernels<br/>OpenMP parallel loops"]
            CUDAKernels["CUDA Kernels<br/>Device parallel execution"]
        end
    end
    
    OpExecutioner --> CPUExecutioner
    OpExecutioner --> CUDAExecutioner
    
    CPUExecutioner --> NativeOps
    CUDAExecutioner --> NativeOps
    
    NativeOps --> OpaqueTypes
    OpaqueTypes --> CPUKernels
    OpaqueTypes --> CUDAKernels
```

The abstraction allows operations to be written once at the Java level while leveraging optimized native implementations for different hardware platforms.

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java:66](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/NativeOpExecutioner.java:72](), [libnd4j/include/legacy/NativeOps.h:40]()

## Type System and Data Type Handling

The NDArray type system supports multiple numeric precisions and handles type conversions transparently across different backends.

```mermaid
graph LR
    subgraph "Data Type Hierarchy"
        DataTypeEnum["DataType Enum<br/>FLOAT32, DOUBLE, INT32, etc."]
        
        subgraph "Numeric Types"
            FloatingPoint["Floating Point<br/>FLOAT16, FLOAT32, DOUBLE"]
            Integer["Integer Types<br/>INT8, INT16, INT32, INT64"]
            Boolean["Boolean<br/>BOOL"]
            Complex["Complex<br/>Future extension"]
        end
        
        subgraph "String Types"
            UTF8["UTF8<br/>Variable length strings"]
            UTF16["UTF16<br/>Unicode strings"]
            UTF32["UTF32<br/>Full Unicode"]
        end
    end
    
    subgraph "Type Operations"
        TypeConversion["Type Conversion<br/>convertTypes()"]
        TypeValidation["Type Validation<br/>validateDataTypes()"]
        TypeSelection["Template Selection<br/>BUILD_SINGLE_SELECTOR"]
    end
    
    DataTypeEnum --> FloatingPoint
    DataTypeEnum --> Integer
    DataTypeEnum --> Boolean
    DataTypeEnum --> Complex
    DataTypeEnum --> UTF8
    DataTypeEnum --> UTF16
    DataTypeEnum --> UTF32
    
    FloatingPoint --> TypeConversion
    Integer --> TypeValidation
    Boolean --> TypeSelection
```

Type dispatch uses template metaprogramming to generate optimized code paths for each supported data type combination.

Sources: [libnd4j/include/array/DataType.h](), [libnd4j/include/array/DataTypeUtils.h](), [libnd4j/include/legacy/impl/NativeOpsHelpers.cpp:80-141](), [libnd4j/include/system/type_boilerplate.h]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOpContext.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOpContext.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/OpContext.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/OpContext.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/profiler/data/eventlogger/LogEvent.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/profiler/data/eventlogger/LogEvent.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaOpContext.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaOpContext.java)
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java](nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/UnifiedProfilerTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/UnifiedProfilerTests.java)

</details>



## Purpose and Scope

This document covers the memory management system in ND4J, which handles allocation, deallocation, and lifecycle management of off-heap memory for N-dimensional arrays and computational operations. The system manages both host (CPU) and device (GPU) memory across different backends, providing automatic garbage collection, workspace-based memory reuse, and cross-platform memory synchronization.

For information about the high-level NDArray data structures, see [NDArray Implementation and Data Structures](#3.2). For backend selection and hardware acceleration details, see [Backends and Hardware Acceleration](#5).

## Memory Management Architecture

The memory management system is built around several core components that handle different aspects of memory lifecycle and optimization:

```mermaid
graph TB
    subgraph "Application Layer"
        INDArray["INDArray"]
        SameDiff["SameDiff"]
        DL4J["DeepLearning4J"]
    end
    
    subgraph "Memory Management Core"
        DataBuffer["DataBuffer"]
        BaseDataBuffer["BaseDataBuffer"]
        MemoryWorkspace["MemoryWorkspace"]
        DeallocatorService["DeallocatorService"]
    end
    
    subgraph "Backend Implementation"
        BaseCpuDataBuffer["BaseCpuDataBuffer"]
        BaseCudaDataBuffer["BaseCudaDataBuffer"]
        OpContext["OpContext"]
        CpuOpContext["CpuOpContext"]
        CudaOpContext["CudaOpContext"]
    end
    
    subgraph "Native Layer"
        OpaqueDataBuffer["OpaqueDataBuffer"]
        AtomicAllocator["AtomicAllocator"]
        NativeOps["NativeOps"]
    end
    
    subgraph "Configuration"
        ND4JSystemProperties["ND4JSystemProperties"]
        EventLogger["EventLogger"]
    end
    
    INDArray --> DataBuffer
    SameDiff --> OpContext
    DL4J --> MemoryWorkspace
    
    DataBuffer --> BaseDataBuffer
    BaseDataBuffer --> BaseCpuDataBuffer
    BaseDataBuffer --> BaseCudaDataBuffer
    
    OpContext --> CpuOpContext
    OpContext --> CudaOpContext
    
    BaseCpuDataBuffer --> OpaqueDataBuffer
    BaseCudaDataBuffer --> OpaqueDataBuffer
    CpuOpContext --> OpaqueDataBuffer
    CudaOpContext --> OpaqueDataBuffer
    
    OpaqueDataBuffer --> NativeOps
    DeallocatorService --> AtomicAllocator
    
    ND4JSystemProperties --> MemoryWorkspace
    EventLogger --> DeallocatorService
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java:1-100](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java:1-100]()

## Data Buffer Management

The `DataBuffer` system is the foundation of memory management in ND4J, providing a unified interface for different data types and backend implementations.

### Buffer Hierarchy and Types

```mermaid
graph TB
    subgraph "Buffer Interface Layer"
        DataBuffer["DataBuffer<br/>«interface»"]
    end
    
    subgraph "Base Implementation"
        BaseDataBuffer["BaseDataBuffer<br/>abstract class<br/>- type: DataType<br/>- length: long<br/>- allocationMode: AllocationMode<br/>- released: AtomicBoolean"]
    end
    
    subgraph "Backend Implementations"
        BaseCpuDataBuffer["BaseCpuDataBuffer<br/>- pointer: Pointer<br/>- indexer: Indexer<br/>- ptrDataBuffer: OpaqueDataBuffer"]
        BaseCudaDataBuffer["BaseCudaDataBuffer<br/>- allocationPoint: AllocationPoint<br/>- deviceId: int"]
    end
    
    subgraph "Data Types Supported"
        Types["DOUBLE, FLOAT, HALF<br/>INT, LONG, SHORT<br/>BYTE, UBYTE, BOOL<br/>UTF8, BFLOAT16<br/>UINT16, UINT32, UINT64"]
    end
    
    subgraph "Native Integration"
        OpaqueDataBuffer["OpaqueDataBuffer<br/>- primaryBuffer(): Pointer<br/>- specialBuffer(): Pointer<br/>- deviceId(): int"]
        Indexer["Indexer<br/>JavaCPP indexers<br/>for type-safe access"]
    end
    
    DataBuffer --> BaseDataBuffer
    BaseDataBuffer --> BaseCpuDataBuffer
    BaseDataBuffer --> BaseCudaDataBuffer
    
    BaseCpuDataBuffer --> OpaqueDataBuffer
    BaseCpuDataBuffer --> Indexer
    BaseCudaDataBuffer --> OpaqueDataBuffer
    
    BaseDataBuffer --> Types
```

The `BaseDataBuffer` class handles core functionality including allocation tracking, type management, and release state monitoring:

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java:51-100](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:42-80]()

### Buffer Lifecycle and Deallocation

| State | Description | Key Methods |
|-------|-------------|-------------|
| **Allocated** | Buffer is active and usable | `pointer()`, `indexer()`, data access methods |
| **Released** | Buffer marked for deallocation | `released.get()` returns `true` |
| **Deallocated** | Native memory freed | `deallocator.deallocate()` called |

The deallocation process is managed through the `DeallocatorService` which uses reference queues and background threads:

```mermaid
graph LR
    subgraph "Buffer Creation"
        Create["Buffer Creation"]
        Register["DeallocatorService.pickObject()"]
        Track["DeallocatableReference"]
    end
    
    subgraph "Garbage Collection"
        GC["JVM GC"]
        Queue["ReferenceQueue"]
        Thread["DeallocatorServiceThread"]
    end
    
    subgraph "Native Cleanup"
        Deallocate["deallocator.deallocate()"]
        NativeRelease["Native memory freed"]
    end
    
    Create --> Register
    Register --> Track
    Track --> GC
    GC --> Queue
    Queue --> Thread
    Thread --> Deallocate
    Deallocate --> NativeRelease
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java:224-237](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java:72-96]()

## Memory Workspaces

Memory workspaces provide scoped allocation and automatic memory reuse to reduce allocation overhead and garbage collection pressure. They are particularly important for performance in training loops and inference.

### Workspace Lifecycle

```mermaid
graph TB
    subgraph "Workspace States"
        Inactive["INACTIVE<br/>Not in use"]
        Active["ACTIVE<br/>Allocating memory"]
        Closed["CLOSED<br/>Ready for reuse"]
    end
    
    subgraph "Memory Allocation"
        ScopedAlloc["workspace.alloc()<br/>Returns pointer within workspace"]
        Reuse["Memory reuse from<br/>previous allocations"]
        Growth["Workspace expansion<br/>if needed"]
    end
    
    subgraph "Configuration"
        Policy["Learning Policy<br/>FIRST_LOOP, OVER_TIME"]
        Size["Initial/Max sizes"]
        Cyclic["Cyclic buffer behavior"]
    end
    
    Inactive --> Active
    Active --> ScopedAlloc
    ScopedAlloc --> Reuse
    ScopedAlloc --> Growth
    Active --> Closed
    Closed --> Inactive
    
    Policy --> ScopedAlloc
    Size --> Growth
    Cyclic --> Reuse
```

Workspaces are managed through the `MemoryWorkspace` interface and integrate with `DataBuffer` allocation:

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java:91-93](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:475-540]()

## Deallocation Service

The `DeallocatorService` handles automatic cleanup of off-heap memory using Java's reference queue mechanism and background threads.

### Service Architecture

```mermaid
graph TB
    subgraph "DeallocatorService Components"
        Threads["deallocatorThreads[]<br/>Background threads"]
        Queues["queues[]<br/>ReferenceQueue per thread"]
        ReferenceMap["referenceMap<br/>Map<Long, DeallocatableReference>"]
    end
    
    subgraph "Per-Device Management"
        DeviceMap["deviceMap<br/>List<List<ReferenceQueue>>"]
        Affinity["Thread-to-device affinity"]
        CUDA["CUDA device threads"]
        CPU["CPU threads"]
    end
    
    subgraph "Reference Tracking"
        DeallocatableRef["DeallocatableReference<br/>WeakReference wrapper"]
        Deallocatable["Deallocatable objects<br/>DataBuffer, OpContext"]
        ReferenceQueue["ReferenceQueue<br/>GC notification"]
    end
    
    subgraph "Configuration"
        SystemProps["System Properties<br/>DEALLOCATOR_SERVICE_GC_THREADS<br/>NO_ARRAY_GC"]
        Listeners["CustomDeallocatorListener<br/>for testing/debugging"]
    end
    
    Threads --> Queues
    Queues --> ReferenceMap
    Threads --> DeviceMap
    DeviceMap --> Affinity
    Affinity --> CUDA
    Affinity --> CPU
    
    DeallocatableRef --> Deallocatable
    DeallocatableRef --> ReferenceQueue
    ReferenceQueue --> Threads
    
    SystemProps --> Threads
    Listeners --> DeallocatableRef
```

The service uses configurable thread counts and can be disabled for testing:

| Configuration Property | Default | Purpose |
|----------------------|---------|---------|
| `DEALLOCATOR_SERVICE_GC_THREADS` | 1 | Number of background threads |
| `NO_ARRAY_GC` | false | Disable automatic deallocation |
| `org.bytedeco.javacpp.nopointergc` | false | Disable JavaCPP pointer GC |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java:134-165](), [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:36-261]()

## Backend-Specific Memory Management

Memory management varies between CPU and CUDA backends, with different allocation strategies and synchronization requirements.

### CPU Memory Management

```mermaid
graph TB
    subgraph "CPU Data Buffer"
        BaseCpuDataBuffer["BaseCpuDataBuffer"]
        PagedPointer["PagedPointer<br/>JavaCPP pointer wrapper"]
        TypedIndexer["Type-specific Indexer<br/>DoubleIndexer, FloatIndexer, etc."]
    end
    
    subgraph "CPU Op Context"
        CpuOpContext["CpuOpContext"]
        NativeOps["NativeOps<br/>CPU operations"]
        OpaqueContext["OpaqueContext<br/>Native context pointer"]
    end
    
    subgraph "Memory Allocation"
        DirectAlloc["Direct allocation via<br/>OpaqueDataBuffer.allocateDataBuffer()"]
        WorkspaceAlloc["Workspace allocation via<br/>workspace.alloc()"]
        SystemMem["System memory (heap/off-heap)"]
    end
    
    BaseCpuDataBuffer --> PagedPointer
    PagedPointer --> TypedIndexer
    BaseCpuDataBuffer --> DirectAlloc
    BaseCpuDataBuffer --> WorkspaceAlloc
    DirectAlloc --> SystemMem
    WorkspaceAlloc --> SystemMem
    
    CpuOpContext --> NativeOps
    CpuOpContext --> OpaqueContext
    NativeOps --> SystemMem
```

CPU buffers use `PagedPointer` for memory access and type-specific indexers for data operations:

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:87-154](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:43-62]()

### CUDA Memory Management

```mermaid
graph TB
    subgraph "CUDA Context Management"
        CudaOpContext["CudaOpContext"]
        CudaStream["cudaStream_t"]
        CudaContext["CUDA device context"]
    end
    
    subgraph "Memory Allocation"
        AtomicAllocator["AtomicAllocator<br/>Unified memory management"]
        HostMemory["Host Memory<br/>System RAM"]
        DeviceMemory["Device Memory<br/>GPU VRAM"]
        AllocationPoint["AllocationPoint<br/>Memory metadata"]
    end
    
    subgraph "Synchronization"
        HostToDevice["Host → Device<br/>syncToSpecial()"]
        DeviceToHost["Device → Host<br/>syncToPrimary()"]
        LaunchContext["LaunchContext<br/>Execution environment"]
    end
    
    CudaOpContext --> CudaStream
    CudaOpContext --> CudaContext
    CudaOpContext --> AtomicAllocator
    
    AtomicAllocator --> HostMemory
    AtomicAllocator --> DeviceMemory
    AtomicAllocator --> AllocationPoint
    
    AllocationPoint --> HostToDevice
    AllocationPoint --> DeviceToHost
    LaunchContext --> CudaStream
```

CUDA memory management includes automatic host/device synchronization and unified memory allocation:

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaOpContext.java:50-70](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java:258-267]()

## Operation Context Memory Management

Operation contexts (`OpContext`) manage temporary memory for computational operations, including intermediate results and argument passing.

### Context Lifecycle

```mermaid
graph LR
    subgraph "Context Creation"
        Create["OpContext creation"]
        Register["DeallocatorService registration"]
        Native["Native context allocation"]
    end
    
    subgraph "Operation Execution"
        SetArgs["Set arguments<br/>setIArguments(), setTArguments()"]
        SetArrays["Set arrays<br/>setInputArrays(), setOutputArrays()"]
        Intermediate["Intermediate results<br/>setIntermediateResult()"]
    end
    
    subgraph "Context Cleanup"
        Purge["purge()<br/>Clear Java references"]
        Close["close()<br/>Release native context"]
        Deallocate["Native deallocation"]
    end
    
    Create --> Register
    Register --> Native
    Native --> SetArgs
    SetArgs --> SetArrays
    SetArrays --> Intermediate
    Intermediate --> Purge
    Purge --> Close
    Close --> Deallocate
```

Context implementations handle both fast-path Java storage and native argument transfer:

| Context Type | Implementation | Key Features |
|-------------|---------------|--------------|
| **CPU** | `CpuOpContext` | Direct native ops integration |
| **CUDA** | `CudaOpContext` | CUDA stream management, device memory |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOpContext.java:38-50](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:276-279]()

## Configuration and Monitoring

Memory management behavior can be configured through system properties and monitored through event logging.

### Key Configuration Properties

| Property | Default | Impact |
|----------|---------|--------|
| `JAVACPP_MEMORY_MAX_BYTES` | 2x JVM heap | Maximum off-heap memory |
| `JAVACPP_MEMORY_MAX_PHYSICAL_BYTES` | - | Total memory limit (heap + off-heap) |
| `DEALLOCATOR_SERVICE_GC_THREADS` | 1 | Background deallocation threads |
| `NO_ARRAY_GC` | false | Disable automatic memory management |
| `DATABUFFER_TO_STRING_MAX_ELEMENTS` | 1000 | Buffer toString() element limit |

### Memory Event Logging

```mermaid
graph TB
    subgraph "Event Logging System"
        EventLogger["EventLogger<br/>Singleton instance"]
        LogEvent["LogEvent<br/>Allocation/deallocation events"]
        ObjectAllocationType["ObjectAllocationType<br/>DATA_BUFFER, OP_CONTEXT, etc."]
    end
    
    subgraph "Event Types"
        Allocation["ALLOCATION<br/>Memory allocated"]
        Deallocation["DEALLOCATION<br/>Memory freed"]
        Workspace["WORKSPACE_*<br/>Workspace events"]
    end
    
    subgraph "Monitoring Data"
        DataType["DataType<br/>FLOAT, DOUBLE, etc."]
        Bytes["bytes<br/>Memory size"]
        ThreadInfo["threadName<br/>Allocation thread"]
        Timing["eventTimeMs<br/>Timestamp"]
    end
    
    EventLogger --> LogEvent
    LogEvent --> ObjectAllocationType
    LogEvent --> Allocation
    LogEvent --> Deallocation
    LogEvent --> Workspace
    
    LogEvent --> DataType
    LogEvent --> Bytes
    LogEvent --> ThreadInfo
    LogEvent --> Timing
```

Event logging is enabled through system properties and provides detailed memory allocation tracking:

Sources: [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:232-239](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/profiler/data/eventlogger/LogEvent.java:44-63](), [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/UnifiedProfilerTests.java:60-68]()

---

# Page: Operation Execution and Context

# Operation Execution and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/array/ArrayOptions.hXX](libnd4j/include/array/ArrayOptions.hXX)
- [libnd4j/include/array/NDArray.h](libnd4j/include/array/NDArray.h)
- [libnd4j/include/array/NDArray.hXX](libnd4j/include/array/NDArray.hXX)
- [libnd4j/include/array/TadPack.h](libnd4j/include/array/TadPack.h)
- [libnd4j/include/array/cuda/NDArray.cu](libnd4j/include/array/cuda/NDArray.cu)
- [libnd4j/include/array/impl/TadPack.cpp](libnd4j/include/array/impl/TadPack.cpp)
- [libnd4j/include/execution/impl/ThreadPool.cpp](libnd4j/include/execution/impl/ThreadPool.cpp)
- [libnd4j/include/graph/Context.h](libnd4j/include/graph/Context.h)
- [libnd4j/include/graph/impl/Context.cpp](libnd4j/include/graph/impl/Context.cpp)
- [libnd4j/include/graph/impl/FlatUtils.cpp](libnd4j/include/graph/impl/FlatUtils.cpp)
- [libnd4j/include/graph/impl/Node.cpp](libnd4j/include/graph/impl/Node.cpp)
- [libnd4j/include/graph/impl/VariableProxy.cpp](libnd4j/include/graph/impl/VariableProxy.cpp)
- [libnd4j/include/graph/impl/VariableSpace.cpp](libnd4j/include/graph/impl/VariableSpace.cpp)
- [libnd4j/include/helpers/DirectShapeTrie.h](libnd4j/include/helpers/DirectShapeTrie.h)
- [libnd4j/include/helpers/DirectTadTrie.h](libnd4j/include/helpers/DirectTadTrie.h)
- [libnd4j/include/helpers/LoopKind.h](libnd4j/include/helpers/LoopKind.h)
- [libnd4j/include/helpers/impl/DirectShapeTrie.cpp](libnd4j/include/helpers/impl/DirectShapeTrie.cpp)
- [libnd4j/include/helpers/impl/DirectTadTrie.cpp](libnd4j/include/helpers/impl/DirectTadTrie.cpp)
- [libnd4j/include/legacy/NativeOpExecutioner.h](libnd4j/include/legacy/NativeOpExecutioner.h)
- [libnd4j/include/legacy/NativeOps.h](libnd4j/include/legacy/NativeOps.h)
- [libnd4j/include/legacy/cpu/NativeOpExecutioner.cpp](libnd4j/include/legacy/cpu/NativeOpExecutioner.cpp)
- [libnd4j/include/legacy/cpu/NativeOps.cpp](libnd4j/include/legacy/cpu/NativeOps.cpp)
- [libnd4j/include/legacy/cuda/BlasVersionHelper.cu](libnd4j/include/legacy/cuda/BlasVersionHelper.cu)
- [libnd4j/include/legacy/cuda/NativeOps.cu](libnd4j/include/legacy/cuda/NativeOps.cu)
- [libnd4j/include/legacy/impl/cnpy.cpp](libnd4j/include/legacy/impl/cnpy.cpp)
- [libnd4j/include/ops/declarable/DeclarableOp.h](libnd4j/include/ops/declarable/DeclarableOp.h)
- [libnd4j/include/ops/declarable/generic/datatypes/cast.cpp](libnd4j/include/ops/declarable/generic/datatypes/cast.cpp)
- [libnd4j/include/ops/declarable/impl/DeclarableOp.cpp](libnd4j/include/ops/declarable/impl/DeclarableOp.cpp)
- [libnd4j/include/system/common.h](libnd4j/include/system/common.h)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/OpExecutioner.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/OpExecutioner.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/NativeOps.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/NativeOps.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/NativeOpExecutioner.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/NativeOpExecutioner.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaExecutioner.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaExecutioner.java)
- [platform-tests/bin/java](platform-tests/bin/java)
- [platform-tests/pom.xml](platform-tests/pom.xml)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/BroadcastingOpsSmokeTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/BroadcastingOpsSmokeTests.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/ReduceOpsSmokeTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/ReduceOpsSmokeTests.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/mixed/MixedDataTypesTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/linalg/mixed/MixedDataTypesTests.java)

</details>



This document covers the operation execution system and context management in DeepLearning4J, focusing on how operations are dispatched, executed, and managed across different computational backends. This includes the Java-to-native bridge, context lifecycle, and the coordination between CPU and CUDA execution paths.

For information about specific operation implementations, see [Operations Framework](#3.5). For memory management details, see [Memory Management](#3.3).

## Overview

The operation execution system in DeepLearning4J provides a unified interface for executing mathematical operations across different computational backends (CPU, CUDA) while managing execution context, memory workspaces, and variable spaces. The system bridges Java API calls to highly optimized native C++ implementations.

## Operation Executioner Architecture

The `OpExecutioner` hierarchy forms the core of the operation execution system, providing platform-agnostic operation dispatch with backend-specific implementations.

```mermaid
graph TB
    JavaAPI["Java API Layer"]
    OpExecutioner["OpExecutioner Interface"]
    DefaultOpExecutioner["DefaultOpExecutioner<br/>(Abstract Base)"]
    NativeOpExecutioner["NativeOpExecutioner<br/>(CPU Implementation)"]
    CudaExecutioner["CudaExecutioner<br/>(CUDA Implementation)"]
    
    JavaAPI --> OpExecutioner
    OpExecutioner --> DefaultOpExecutioner
    DefaultOpExecutioner --> NativeOpExecutioner
    DefaultOpExecutioner --> CudaExecutioner
    
    NativeOpsJava["NativeOps<br/>(Java Interface)"]
    NativeOpsCpp["NativeOps.cpp<br/>(C++ Implementation)"]
    NativeOpExecutionerCpp["NativeOpExecutioner.cpp<br/>(Native Logic)"]
    
    NativeOpExecutioner --> NativeOpsJava
    CudaExecutioner --> NativeOpsJava
    NativeOpsJava --> NativeOpsCpp
    NativeOpsCpp --> NativeOpExecutionerCpp
    
    LaunchContext["LaunchContext<br/>(Platform Context)"]
    NativeOpExecutionerCpp --> LaunchContext
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java:66-79](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaExecutioner.java:86-102](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/NativeOpExecutioner.java:72-95]()

## Context Management System

The `Context` class provides execution environment management, handling variable spaces, memory workspaces, and operation metadata throughout the execution lifecycle.

### Context Structure

```mermaid
graph TB
    Context["Context<br/>(Execution Environment)"]
    VariableSpace["VariableSpace<br/>(Variable Management)"]
    Workspace["memory::Workspace<br/>(Memory Pool)"]
    LaunchContext["LaunchContext<br/>(Platform Context)"]
    
    Context --> VariableSpace
    Context --> Workspace
    Context --> LaunchContext
    
    FastPath["FastPath Execution<br/>_fastpath_in/_fastpath_out"]
    SlowPath["Graph Execution<br/>Variable References"]
    
    Context --> FastPath
    Context --> SlowPath
    
    RandomBuffer["RandomBuffer<br/>(RNG State)"]
    ExecutionTiming["ExecutionTiming<br/>(Performance Metrics)"]
    
    Context --> RandomBuffer
    Context --> ExecutionTiming
```

The `Context` class manages multiple execution modes:
- **Fast Path**: Direct array references for standalone operations ([libnd4j/include/graph/impl/Context.cpp:135-144]())
- **Graph Path**: Variable space references for graph execution ([libnd4j/include/graph/impl/Context.cpp:117-142]())

Sources: [libnd4j/include/graph/Context.h:43-72](), [libnd4j/include/graph/impl/Context.cpp:28-65]()

### Context Lifecycle

```mermaid
sequenceDiagram
    participant "Java Op" as JOp
    participant "OpExecutioner" as OE
    participant "Context" as Ctx
    participant "Native Code" as Native
    
    JOp->>OE: exec(op)
    OE->>OE: buildContext()
    OE->>Ctx: new Context(nodeId)
    Ctx->>Ctx: attachWorkspace()
    OE->>Ctx: setInputArrays()
    OE->>Ctx: setOutputArrays()
    OE->>Native: executeOperation(context)
    Native->>Ctx: getVariable(idx)
    Ctx->>Native: return NDArray
    Native->>OE: execution complete
    OE->>Ctx: cleanup()
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java:88-103](), [libnd4j/include/graph/impl/Context.cpp:92-107]()

## Operation Execution Flow

### Java to Native Bridge

The operation execution follows a consistent pattern from Java API calls through the JNI bridge to native implementations:

```mermaid
graph TB
    JavaOp["Java Operation<br/>(TransformOp, ReduceOp, etc.)"]
    OpContext["OpContext<br/>(Execution Parameters)"]
    ExecMethod["exec(op, context)"]
    
    JavaOp --> ExecMethod
    OpContext --> ExecMethod
    
    BackendDispatch["Backend Dispatch"]
    CPUPath["CPU Execution Path"]
    CUDAPath["CUDA Execution Path"]
    
    ExecMethod --> BackendDispatch
    BackendDispatch --> CPUPath
    BackendDispatch --> CUDAPath
    
    NativeOpsInterface["NativeOps Interface<br/>(JNI Bridge)"]
    CPUPath --> NativeOpsInterface
    CUDAPath --> NativeOpsInterface
    
    NativeImplementation["Native Implementation<br/>(C++ Kernels)"]
    NativeOpsInterface --> NativeImplementation
```

### CPU Execution Path

The CPU execution path handles operation dispatch through the `NativeOpExecutioner`:

```mermaid
graph LR
    NativeOpExecutioner["NativeOpExecutioner::exec()"]
    OpTypeDispatch["Operation Type Dispatch"]
    
    NativeOpExecutioner --> OpTypeDispatch
    
    TransformPath["Transform Operations<br/>execTransform()"]
    ReducePath["Reduce Operations<br/>execReduce()"]
    BroadcastPath["Broadcast Operations<br/>execBroadcast()"]
    ScalarPath["Scalar Operations<br/>execScalar()"]
    
    OpTypeDispatch --> TransformPath
    OpTypeDispatch --> ReducePath
    OpTypeDispatch --> BroadcastPath
    OpTypeDispatch --> ScalarPath
    
    LoopExecution["Loop Execution<br/>(CPU Kernels)"]
    
    TransformPath --> LoopExecution
    ReducePath --> LoopExecution
    BroadcastPath --> LoopExecution
    ScalarPath --> LoopExecution
```

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/NativeOpExecutioner.java:98-128](), [libnd4j/include/legacy/cpu/NativeOpExecutioner.cpp:121-200]()

### CUDA Execution Path

The CUDA execution path provides GPU-accelerated computation with stream management and device synchronization:

```mermaid
graph TB
    CudaExecutioner["CudaExecutioner"]
    LaunchContext["LaunchContext<br/>(CUDA Streams)"]
    DeviceSync["Device Synchronization"]
    
    CudaExecutioner --> LaunchContext
    CudaExecutioner --> DeviceSync
    
    StreamManagement["Stream Management<br/>execution/copy streams"]
    MemoryManagement["Memory Management<br/>host/device sync"]
    
    LaunchContext --> StreamManagement
    LaunchContext --> MemoryManagement
    
    CUDAKernels["CUDA Kernels<br/>(GPU Execution)"]
    StreamManagement --> CUDAKernels
```

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaExecutioner.java:111-188](), [libnd4j/include/legacy/cuda/NativeOps.cu:291-317]()

## Variable Space and Context Integration

The `VariableSpace` works closely with `Context` to manage operation inputs and outputs during execution:

```mermaid
graph TB
    VariableSpace["VariableSpace<br/>(Variable Management)"]
    VariableMap["std::map<pair<int,int>, Variable*><br/>_paired"]
    ExternalVars["External Variables<br/>_external"]
    
    VariableSpace --> VariableMap
    VariableSpace --> ExternalVars
    
    Variable["Variable<br/>(Data Container)"]
    NDArrayRef["NDArray Reference"]
    NDArrayListRef["NDArrayList Reference"]
    
    VariableMap --> Variable
    Variable --> NDArrayRef
    Variable --> NDArrayListRef
    
    Context --> VariableSpace
    GetVariable["getVariable(nodeId, idx)"]
    PutVariable["putVariable(pair, variable)"]
    
    Context --> GetVariable
    Context --> PutVariable
```

Sources: [libnd4j/include/graph/impl/VariableSpace.cpp:31-49](), [libnd4j/include/graph/impl/Context.cpp:179-223]()

## OpContext vs Context

The system uses two distinct context types for different execution scenarios:

| Feature | OpContext (Java) | Context (C++) |
|---------|------------------|---------------|
| **Scope** | Java API operations | Native graph execution |
| **Lifecycle** | Per-operation | Per-node in graph |
| **Purpose** | Parameter passing | Execution environment |
| **Memory** | Input/output arrays | Workspace management |
| **Usage** | `exec(op, opContext)` | Graph node execution |

### OpContext Usage Pattern

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "OpExecutioner" as OE
    participant "OpContext" as OC
    participant "Native" as N
    
    C->>OE: buildContext()
    OE->>OC: new OpContext()
    C->>OC: setInputArray(0, x)
    C->>OC: setOutputArray(0, z)
    C->>OE: exec(op, context)
    OE->>N: dispatch with context
    N->>OC: getInputArray(0)
    OC->>N: return x
    N->>OE: complete
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/executioner/DefaultOpExecutioner.java:153-174]()

## Context Fast Path Optimization

The context system includes a "fast path" optimization for standalone operations that bypasses variable space overhead:

```mermaid
graph TB
    ContextCheck["Context::isFastPath()"]
    FastPathCondition["!_fastpath_in.empty() &&<br/>!_fastpath_out.empty()"]
    SlowPathCondition["Use VariableSpace<br/>References"]
    
    ContextCheck --> FastPathCondition
    ContextCheck --> SlowPathCondition
    
    DirectArrayAccess["Direct Array Access<br/>_fastpath_in[idx]"]
    VariableSpaceAccess["Variable Space Access<br/>getVariable(nodeId, idx)"]
    
    FastPathCondition --> DirectArrayAccess
    SlowPathCondition --> VariableSpaceAccess
    
    Performance["Performance Benefit<br/>Reduced Overhead"]
    DirectArrayAccess --> Performance
```

Sources: [libnd4j/include/graph/impl/Context.cpp:135-144](), [libnd4j/include/graph/Context.h:59-71]()

## Error Handling and Debugging

The execution system includes comprehensive error handling and debugging capabilities:

### Error Propagation

```mermaid
graph TB
    NativeError["Native Error<br/>(C++ Exception)"]
    ErrorReference["LaunchContext::errorReference()"]
    ErrorCode["setErrorCode(1)"]
    ErrorMessage["setErrorMessage(e.what())"]
    
    NativeError --> ErrorReference
    ErrorReference --> ErrorCode
    ErrorReference --> ErrorMessage
    
    JavaCheck["Java Error Check<br/>lastErrorCode() != 0"]
    JavaException["RuntimeException<br/>lastErrorMessage()"]
    
    ErrorCode --> JavaCheck
    JavaCheck --> JavaException
```

Sources: [libnd4j/include/legacy/cpu/NativeOps.cpp:115-118](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaExecutioner.java:182-184]()

The operation execution and context system provides a robust, high-performance foundation for mathematical operations while maintaining clean separation between platform-agnostic Java APIs and optimized native implementations.

---

# Page: Operations Framework

# Operations Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/ops/declarable/headers/parity_ops.h](libnd4j/include/ops/declarable/headers/parity_ops.h)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/serde/LegacyOpMapper.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/serde/LegacyOpMapper.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/imports/converters/ImportClassMapping.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/imports/converters/ImportClassMapping.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/activations/impl/ActivationELU.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/activations/impl/ActivationELU.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/reduce3/Dot.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/reduce3/Dot.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/gradient/EluBp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/gradient/EluBp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/strict/ELU.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/strict/ELU.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/ops/transforms/Transforms.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/ops/transforms/Transforms.java)

</details>



The Operations Framework provides a comprehensive system for defining, registering, and executing mathematical operations across both Java and native C++ layers. This framework serves as the computational backbone of the ND4J library, supporting over 500 mathematical operations with automatic differentiation capabilities and seamless integration with external frameworks like TensorFlow and ONNX.

For information about operation execution and context management, see [Operation Execution and Context](#3.4). For details about the underlying array data structures, see [NDArray Implementation and Data Structures](#3.2).

## Architecture Overview

The Operations Framework follows a multi-layered architecture that bridges high-level Java APIs with optimized native implementations:

```mermaid
graph TB
    subgraph "Framework Integration Layer"
        TF["TensorFlow Import<br/>TF_OP_NAME_MAP"]
        ONNX["ONNX Import<br/>ONNX_OP_NAME_MAP"]
        ImportMapping["ImportClassMapping<br/>Operation Discovery"]
    end
    
    subgraph "Java Operations Layer"
        HighLevel["High-Level API<br/>Transforms.java"]
        DynamicCustom["DynamicCustomOp<br/>Base Custom Operations"]
        OpCategories["Operation Categories<br/>Transform/Reduce/Custom"]
    end
    
    subgraph "Operation Registration"
        OpNameMap["OP_NAME_MAP<br/>Operation Registry"]
        LegacyMapper["LegacyOpMapper<br/>Legacy ID Mapping"]
        ClassMapping["Class to OpName<br/>Bidirectional Mapping"]
    end
    
    subgraph "Native Operations Layer"
        DeclareOps["DECLARE_CUSTOM_OP<br/>DECLARE_CONFIGURABLE_OP"]
        ParityOps["parity_ops.h<br/>Operation Headers"]
        NativeImpl["libnd4j Implementation<br/>C++ Kernels"]
    end
    
    TF --> ImportMapping
    ONNX --> ImportMapping
    ImportMapping --> OpNameMap
    
    HighLevel --> DynamicCustom
    DynamicCustom --> OpCategories
    OpCategories --> OpNameMap
    
    OpNameMap --> LegacyMapper
    LegacyMapper --> ClassMapping
    
    OpNameMap --> DeclareOps
    DeclareOps --> ParityOps
    ParityOps --> NativeImpl
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/imports/converters/ImportClassMapping.java:40-45](), [libnd4j/include/ops/declarable/headers/parity_ops.h:25-30](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/ops/transforms/Transforms.java:63-67]()

## Operation Categories and Types

The framework organizes operations into distinct categories based on their computational patterns and characteristics:

```mermaid
graph TB
    subgraph "Transform Operations"
        TransformSame["Transform Same<br/>Abs, Sign, Square"]
        TransformStrict["Transform Strict<br/>ELU, Sigmoid, Tanh"]
        TransformAny["Transform Any<br/>Assign, IsMax"]
        TransformBool["Transform Bool<br/>IsInf, IsNaN, IsFinite"]
    end
    
    subgraph "Reduction Operations"
        ReduceFloat["Reduce Float<br/>Mean, Norm1, Norm2"]
        ReduceSame["Reduce Same<br/>Sum, Max, Min, Prod"]
        ReduceBool["Reduce Bool<br/>Any, All, IsInf"]
        ReduceLong["Reduce Long<br/>CountNonZero, MatchCondition"]
        Reduce3["Reduce3<br/>Dot, CosineSimilarity"]
    end
    
    subgraph "Element-wise Operations"
        Scalar["Scalar Operations<br/>ScalarAdd, ScalarMul"]
        Pairwise["Pairwise Operations<br/>AddOp, MulOp, PowPairwise"]
        Broadcast["Broadcast Operations<br/>BroadcastAddOp, BroadcastMulOp"]
    end
    
    subgraph "Custom Operations"
        CustomOp["Custom Operations<br/>DynamicCustomOp"]
        ConfigurableOp["Configurable Operations<br/>Complex Parameter Sets"]
        SpecialOp["Special Operations<br/>Matrix, Shape, Image"]
    end
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/serde/LegacyOpMapper.java:77-129](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/imports/converters/ImportClassMapping.java:46-200]()

## Operation Registration and Discovery

The framework employs a sophisticated registration system that automatically discovers and maps operations:

### Import Class Mapping System

The `ImportClassMapping` class serves as the central registry for operation discovery and mapping:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| `OP_NAME_MAP` | Primary operation registry | Maps operation names to `DifferentialFunction` instances |
| `TF_OP_NAME_MAP` | TensorFlow integration | TensorFlow operation name mappings |
| `ONNX_OP_NAME_MAP` | ONNX integration | ONNX operation name mappings |
| `fnClasses` | Class catalog | Complete list of available operation classes |

```mermaid
graph LR
    subgraph "Operation Discovery"
        AnnotationDetector["AnnotationDetector<br/>Scans Classpath"]
        ClassList["fnClasses List<br/>Operation Classes"]
        ServiceLoader["ServiceLoader<br/>Dynamic Loading"]
    end
    
    subgraph "Registration Maps"
        OpNameMap["OP_NAME_MAP<br/>String → DifferentialFunction"]
        TFMap["TF_OP_NAME_MAP<br/>TF Name → Operation"]
        ONNXMap["ONNX_OP_NAME_MAP<br/>ONNX Name → Operation"]
    end
    
    subgraph "Legacy Support"
        LegacyMapper["LegacyOpMapper<br/>ID → Class Mapping"]
        OpTypeEnum["Op.Type Enumeration<br/>SCALAR, TRANSFORM, etc."]
    end
    
    AnnotationDetector --> ClassList
    ClassList --> OpNameMap
    ClassList --> TFMap
    ClassList --> ONNXMap
    
    OpNameMap --> LegacyMapper
    OpTypeEnum --> LegacyMapper
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/imports/converters/ImportClassMapping.java:22-45](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/serde/LegacyOpMapper.java:71-130]()

### Legacy Operation Mapping

The `LegacyOpMapper` provides backward compatibility by mapping numeric operation IDs to current operation classes:

```mermaid
graph TB
    subgraph "Operation Type Mapping"
        OpType["Op.Type Enumeration"]
        OpNum["Operation Number"]
        
        OpType --> SCALAR["SCALAR → scalarOpClass()"]
        OpType --> TRANSFORM["TRANSFORM_STRICT → transformStrictOpClass()"]
        OpType --> REDUCE["REDUCE_FLOAT → reduceFloatOpClass()"]
        OpType --> CUSTOM["CUSTOM → Custom Handling"]
    end
    
    subgraph "Example Mappings"
        SCALAR --> ScalarOps["0→ScalarAdd<br/>1→ScalarSubtraction<br/>2→ScalarMultiplication"]
        TRANSFORM --> TransformOps["35→ELU<br/>26→Sigmoid<br/>29→Tanh"]
        REDUCE --> ReduceOps["0→Mean<br/>1→AMean<br/>2→Norm1"]
    end
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/serde/LegacyOpMapper.java:237-340](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/serde/LegacyOpMapper.java:342-396]()

## Native C++ Operations Layer

The native layer defines operations using declarative macros that specify operation signatures and metadata:

### Operation Declaration Macros

The C++ layer uses several macro types for operation declaration:

| Macro Type | Purpose | Example |
|------------|---------|---------|
| `DECLARE_CUSTOM_OP` | Custom operations with flexible I/O | `DECLARE_CUSTOM_OP(argmax, 1, 1, false, 0, -2)` |
| `DECLARE_CONFIGURABLE_OP` | Operations with configuration parameters | `DECLARE_CONFIGURABLE_OP(betainc, 3, 1, false, 0, 0)` |
| `DECLARE_REDUCTION_OP` | Reduction operations | `DECLARE_REDUCTION_OP(norm, 1, 1, false, 1, -2)` |
| `DECLARE_OP` | Standard operations | `DECLARE_OP(scatter_add, 3, 1, true)` |

### Operation Parameter Specification

The macro parameters follow a consistent pattern:

```mermaid
graph LR
    subgraph "DECLARE_CUSTOM_OP Parameters"
        OpName["Operation Name<br/>e.g., 'argmax'"]
        NumInputs["Number of Inputs<br/>e.g., 1"]
        NumOutputs["Number of Outputs<br/>e.g., 1"]
        InPlace["In-place Allowed<br/>true/false"]
        NumTArgs["T Arguments Count<br/>Float parameters"]
        NumIArgs["I Arguments Count<br/>Integer parameters"]
    end
    
    OpName --> NumInputs
    NumInputs --> NumOutputs
    NumOutputs --> InPlace
    InPlace --> NumTArgs
    NumTArgs --> NumIArgs
```

Sources: [libnd4j/include/ops/declarable/headers/parity_ops.h:40-42](), [libnd4j/include/ops/declarable/headers/parity_ops.h:103-105](), [libnd4j/include/ops/declarable/headers/parity_ops.h:232-234]()

## Java Operations Implementation

### Base Operation Classes

The Java layer provides several base classes for implementing operations:

```mermaid
graph TB
    subgraph "Operation Hierarchy"
        DifferentialFunction["DifferentialFunction<br/>Base autodiff operation"]
        DynamicCustomOp["DynamicCustomOp<br/>Flexible custom operations"]
        
        DifferentialFunction --> DynamicCustomOp
        DynamicCustomOp --> ConcreteOps["Concrete Implementations<br/>ELU, Dot, etc."]
    end
    
    subgraph "Operation Categories"
        TransformOp["TransformOp<br/>Element-wise transforms"]
        ReduceOp["Reduce Operations<br/>Aggregation operations"]
        CustomOp["CustomOp Interface<br/>Complex operations"]
    end
    
    subgraph "Example Implementation"
        ELU["ELU Operation"]
        ELUBp["EluBp<br/>Backward pass"]
        ActivationELU["ActivationELU<br/>High-level wrapper"]
    end
    
    DynamicCustomOp --> ELU
    ELU --> ELUBp
    ELU --> ActivationELU
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/strict/ELU.java:34-66](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/gradient/EluBp.java:33-54]()

### Operation Implementation Example

The `ELU` operation demonstrates the typical implementation pattern:

```mermaid
graph TB
    subgraph "ELU Operation Structure"
        Constructor["Constructors<br/>Multiple signatures"]
        OpName["opName()<br/>Returns 'elu'"]
        TensorflowName["tensorflowName()<br/>Returns 'Elu'"]
        DoDiff["doDiff()<br/>Returns EluBp"]
        DataTypes["calculateOutputDataTypes()<br/>Validates FP types"]
    end
    
    subgraph "Parameter Handling"
        Alpha["Alpha Parameter<br/>DEFAULT_ALPHA = 1.0"]
        TArgs["addTArgument(alpha)<br/>Passes to native"]
    end
    
    subgraph "Automatic Differentiation"
        Forward["Forward Pass<br/>ELU computation"]
        Backward["Backward Pass<br/>EluBp operation"]
        GradientFlow["Gradient Flow<br/>Chain rule application"]
    end
    
    Constructor --> OpName
    OpName --> TensorflowName
    Alpha --> TArgs
    Forward --> Backward
    Backward --> GradientFlow
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/strict/ELU.java:39-66](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/strict/ELU.java:78-82]()

## High-Level Operations API

The `Transforms` class provides a convenient high-level API for common operations:

### Transform Operations Organization

| Category | Operations | Methods |
|----------|------------|---------|
| **Trigonometric** | `sin`, `cos`, `tan`, `asin`, `acos`, `atan` | `sin()`, `cos()`, `atan2()` |
| **Hyperbolic** | `sinh`, `cosh`, `tanh`, `atanh` | `sinh()`, `cosh()`, `tanh()` |
| **Activation** | `sigmoid`, `relu`, `elu`, `softmax` | `sigmoid()`, `relu()`, `leakyRelu()` |
| **Distance** | `cosine`, `euclidean`, `manhattan` | `cosineSim()`, `euclideanDistance()` |
| **Element-wise** | `abs`, `sqrt`, `pow`, `log` | `abs()`, `sqrt()`, `pow()` |

### Operation Execution Flow

```mermaid
graph LR
    subgraph "High-Level API Call"
        UserCall["Transforms.relu(array)"]
        MethodDispatch["Method Dispatch"]
        CopyDecision["Copy vs In-place"]
    end
    
    subgraph "Operation Creation"
        OpInstance["new RectifiedLinear()"]
        OpExecutioner["Nd4j.getExecutioner()"]
        ExecCall["exec(operation)"]
    end
    
    subgraph "Native Execution"
        NativeDispatch["Native Operation"]
        ResultReturn["Result INDArray"]
    end
    
    UserCall --> MethodDispatch
    MethodDispatch --> CopyDecision
    CopyDecision --> OpInstance
    OpInstance --> OpExecutioner
    OpExecutioner --> ExecCall
    ExecCall --> NativeDispatch
    NativeDispatch --> ResultReturn
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/ops/transforms/Transforms.java:407-414](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/ops/transforms/Transforms.java:522-524]()

## Framework Integration

### TensorFlow and ONNX Import

The framework supports seamless integration with external frameworks through specialized mapping systems:

```mermaid
graph TB
    subgraph "External Frameworks"
        TensorFlow["TensorFlow Models<br/>.pb files"]
        ONNX["ONNX Models<br/>.onnx files"]
    end
    
    subgraph "Import System"
        TFImporter["TensorFlow Importer<br/>Graph conversion"]
        ONNXImporter["ONNX Importer<br/>Model conversion"]
        OpMapping["Operation Mapping<br/>Name translation"]
    end
    
    subgraph "ND4J Operations"
        SameDiff["SameDiff Graph<br/>Computational graph"]
        Operations["ND4J Operations<br/>Native execution"]
    end
    
    TensorFlow --> TFImporter
    ONNX --> ONNXImporter
    TFImporter --> OpMapping
    ONNXImporter --> OpMapping
    OpMapping --> SameDiff
    SameDiff --> Operations
```

### Operation Name Mapping

The import system maintains bidirectional mappings between framework-specific operation names and ND4J operations:

| Framework | ND4J Operation | External Name | Purpose |
|-----------|---------------|---------------|---------|
| TensorFlow | `ELU` | `"Elu"` | Exponential Linear Unit |
| TensorFlow | `SoftMax` | `"Softmax"` | Softmax activation |
| ONNX | `Reshape` | `"Reshape"` | Tensor reshaping |
| ONNX | `MatMul` | `"MatMul"` | Matrix multiplication |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/strict/ELU.java:73-75](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/imports/converters/ImportClassMapping.java:42-44]()

## Operation Validation and Error Handling

The framework includes comprehensive validation mechanisms to ensure operation correctness:

### Data Type Validation

Operations implement `calculateOutputDataTypes()` to validate input types and determine output types:

```mermaid
graph LR
    subgraph "Type Validation Flow"
        InputTypes["Input Data Types<br/>List<DataType>"]
        Validation["Type Validation<br/>Preconditions.checkState()"]
        OutputTypes["Output Data Types<br/>Computed types"]
    end
    
    subgraph "Validation Rules"
        FPCheck["Floating Point Check<br/>isFPType()"]
        CountCheck["Input Count Check<br/>Expected vs Actual"]
        CompatCheck["Compatibility Check<br/>Type promotion rules"]
    end
    
    InputTypes --> Validation
    Validation --> FPCheck
    Validation --> CountCheck
    Validation --> CompatCheck
    FPCheck --> OutputTypes
    CountCheck --> OutputTypes
    CompatCheck --> OutputTypes
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/strict/ELU.java:85-90](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/gradient/EluBp.java:57-63]()

---

# Page: Shape Utilities and Linear Algebra

# Shape Utilities and Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/helpers/MmulHelper.h](libnd4j/include/helpers/MmulHelper.h)
- [libnd4j/include/helpers/ShapeUtils.h](libnd4j/include/helpers/ShapeUtils.h)
- [libnd4j/include/helpers/cpu/MmulHelper.cpp](libnd4j/include/helpers/cpu/MmulHelper.cpp)
- [libnd4j/include/helpers/impl/MmulHelper.cpp](libnd4j/include/helpers/impl/MmulHelper.cpp)
- [libnd4j/include/helpers/impl/ShapeUtils.cpp](libnd4j/include/helpers/impl/ShapeUtils.cpp)
- [libnd4j/include/ops/declarable/generic/blas/batched_gemm.cpp](libnd4j/include/ops/declarable/generic/blas/batched_gemm.cpp)
- [libnd4j/include/ops/declarable/generic/blas/matmul.cpp](libnd4j/include/ops/declarable/generic/blas/matmul.cpp)
- [libnd4j/include/ops/declarable/generic/blas/tensormmul.cpp](libnd4j/include/ops/declarable/generic/blas/tensormmul.cpp)
- [libnd4j/include/ops/declarable/generic/shape/flatten.cpp](libnd4j/include/ops/declarable/generic/shape/flatten.cpp)
- [libnd4j/include/ops/declarable/generic/shape/permute.cpp](libnd4j/include/ops/declarable/generic/shape/permute.cpp)
- [libnd4j/include/ops/declarable/generic/shape/shapes.cpp](libnd4j/include/ops/declarable/generic/shape/shapes.cpp)
- [libnd4j/include/ops/declarable/generic/shape/squeeze.cpp](libnd4j/include/ops/declarable/generic/shape/squeeze.cpp)
- [libnd4j/include/ops/declarable/generic/tensor/create_view.cpp](libnd4j/include/ops/declarable/generic/tensor/create_view.cpp)
- [libnd4j/include/ops/declarable/generic/transforms/tear.cpp](libnd4j/include/ops/declarable/generic/transforms/tear.cpp)
- [libnd4j/include/ops/declarable/headers/blas.h](libnd4j/include/ops/declarable/headers/blas.h)
- [libnd4j/include/ops/declarable/helpers/cpu/batched_gemm.cpp](libnd4j/include/ops/declarable/helpers/cpu/batched_gemm.cpp)
- [libnd4j/include/ops/declarable/helpers/cuda/batched_gemm.cu](libnd4j/include/ops/declarable/helpers/cuda/batched_gemm.cu)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/reduce/TensorMmul.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/reduce/TensorMmul.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/reduce/TensorMmulBp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/reduce/TensorMmulBp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/reduce/custom/BatchMmul.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/reduce/custom/BatchMmul.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/opvalidation/TestMiscOpValidation.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/opvalidation/TestMiscOpValidation.java)

</details>



This document covers the core shape manipulation utilities and linear algebra operations in the libnd4j C++ backend. These components provide the foundational support for array shape transformations, broadcasting, matrix operations, and tensor computations that power the high-level ND4J and DeepLearning4j APIs.

For memory management and data buffers, see [Memory Management](#3.3). For the broader operations framework, see [Operations Framework](#3.5).

## Overview

The shape utilities and linear algebra system consists of two primary utility classes and their associated declarable operations:

- **ShapeUtils**: Handles array shape manipulation, broadcasting, permutation, and reduction operations
- **MmulHelper**: Provides optimized matrix multiplication and tensor operations with BLAS integration

```mermaid
graph TB
    subgraph "High-Level Operations"
        MatMul["matmul"]
        TensorMmul["tensormmul"] 
        BatchedGemm["batched_gemm"]
        Permute["permute"]
    end
    
    subgraph "Core Utilities"
        ShapeUtils["ShapeUtils"]
        MmulHelper["MmulHelper"]
    end
    
    subgraph "Backend Integration"
        BlasHelper["BlasHelper"]
        CPUBackend["CPU Implementation"]
        CUDABackend["CUDA Implementation"]
    end
    
    MatMul --> MmulHelper
    TensorMmul --> MmulHelper
    TensorMmul --> ShapeUtils
    BatchedGemm --> MmulHelper
    Permute --> ShapeUtils
    
    MmulHelper --> BlasHelper
    MmulHelper --> CPUBackend
    MmulHelper --> CUDABackend
    
    ShapeUtils --> CPUBackend
```

Sources: [libnd4j/include/helpers/ShapeUtils.h:31-203](), [libnd4j/include/helpers/MmulHelper.h:30-91](), [libnd4j/include/ops/declarable/generic/blas/matmul.cpp:35-109]()

## ShapeUtils Class

The `ShapeUtils` class provides comprehensive utilities for manipulating array shapes, handling broadcasting, and performing shape-related computations.

### Core Shape Operations

#### Shape Evaluation and Transformation

The primary responsibility of `ShapeUtils` is evaluating output shapes for various operations:

```mermaid
graph LR
    Input["Input ShapeInfo"] --> EvalReduce["evalReduceShapeInfo"]
    Input --> EvalBroadcast["evalBroadcastShapeInfo"] 
    Input --> EvalPermute["evalPermShapeInfo"]
    Input --> EvalTensorDot["evalShapeForTensorDot"]
    
    EvalReduce --> ReduceOut["Reduced Shape"]
    EvalBroadcast --> BroadcastOut["Broadcasted Shape"]
    EvalPermute --> PermuteOut["Permuted Shape"]
    EvalTensorDot --> TensorOut["TensorDot Shape"]
```

The shape evaluation methods handle various scenarios:

- **Reduction Operations**: `evalReduceShapeInfo` computes output shapes when dimensions are reduced, supporting `keepDims` parameter and handling empty arrays
- **Broadcasting**: `evalBroadcastShapeInfo` determines if arrays can be broadcast together and computes the resulting shape
- **Permutation**: `evalPermShapeInfo` evaluates shapes after dimension reordering
- **Tensor Operations**: `evalShapeForTensorDot` handles complex tensor contraction shape calculations

Sources: [libnd4j/include/helpers/impl/ShapeUtils.cpp:164-206](), [libnd4j/include/helpers/impl/ShapeUtils.cpp:656-720](), [libnd4j/include/helpers/impl/ShapeUtils.cpp:551-577]()

#### Broadcasting Logic

Broadcasting compatibility is determined through shape comparison starting from the trailing dimensions:

```mermaid
graph TD
    ShapeA["Shape A: [3,4,5]"]
    ShapeB["Shape B: [1,4,5]"]
    
    ShapeA --> Compare["areShapesBroadcastable"]
    ShapeB --> Compare
    
    Compare --> Check1["Check dim -1: 5 == 5 ✓"]
    Check1 --> Check2["Check dim -2: 4 == 4 ✓"] 
    Check2 --> Check3["Check dim -3: 3 != 1 but 1 is broadcastable ✓"]
    Check3 --> Compatible["Compatible: true"]
    
    Compatible --> EvalShape["evalBroadcastShapeInfo"]
    EvalShape --> Result["Result: [3,4,5]"]
```

Sources: [libnd4j/include/helpers/impl/ShapeUtils.cpp:623-650](), [libnd4j/include/helpers/impl/ShapeUtils.cpp:656-720]()

### Utility Functions

#### Dimension and Axis Handling

`ShapeUtils` provides utilities for working with dimension specifications:

- `evalDimsToExclude`: Creates dimension lists for reduction operations
- `copyVectorPart`: Safely copies portions of dimension vectors  
- `evalBroadcastBackwardAxis`: Determines broadcast dimensions for backpropagation

#### Shape Information Utilities

String conversion and debugging utilities help with development and diagnostics:

- `shapeAsString`: Converts shapes to readable string format
- `shapeInfoAsString`: Displays complete shapeInfo metadata
- `pullShapeFromShapeInfo`: Extracts shape vector from shapeInfo

Sources: [libnd4j/include/helpers/impl/ShapeUtils.cpp:598-617](), [libnd4j/include/helpers/impl/ShapeUtils.cpp:771-851](), [libnd4j/include/helpers/impl/ShapeUtils.cpp:889-900]()

## MmulHelper Class

The `MmulHelper` class provides optimized matrix multiplication and tensor operations with automatic backend selection and BLAS integration.

### Matrix Multiplication Dispatch

The core `mmul` method intelligently dispatches to specialized implementations based on input characteristics:

```mermaid
graph TD
    mmul["MmulHelper::mmul"]
    
    mmul --> DotCheck["Vectors with same length?"]
    DotCheck -->|Yes| DotProduct["dot()"]
    
    DotCheck -->|No| MatrixCheck["Both rank 2?"]
    MatrixCheck -->|Yes| MatrixMatrix["mmulMxM()"]
    
    MatrixCheck -->|No| MatVecCheck["Matrix x Vector?"]
    MatVecCheck -->|Yes| MatrixVector["mmulMxV()"]
    
    MatVecCheck -->|No| VecMatCheck["Vector x Matrix?"]
    VecMatCheck -->|Yes| ReshapeToMatrix["Reshape to MxM"]
    ReshapeToMatrix --> MatrixMatrix
    
    VecMatCheck -->|No| BatchedCheck["Higher rank arrays?"]
    BatchedCheck -->|Yes| BatchedMmul["mmulNxN()"]
    
    DotProduct --> BlasOrCustom["BLAS or Custom Implementation"]
    MatrixMatrix --> BlasOrCustom
    MatrixVector --> BlasOrCustom  
    BatchedMmul --> BlasOrCustom
```

Sources: [libnd4j/include/helpers/impl/MmulHelper.cpp:359-407](), [libnd4j/include/helpers/cpu/MmulHelper.cpp:190-302]()

### BLAS Integration

The system leverages BLAS libraries when available and beneficial:

#### CPU BLAS Operations

For CPU execution, the helper integrates with optimized BLAS implementations:

- **GEMM**: General matrix-matrix multiplication using `sgemm`/`dgemm`
- **GEMV**: Matrix-vector multiplication using `sgemv`/`dgemv`  
- **DOT**: Vector dot products with `sdot`/`ddot`

The implementation handles memory layout considerations, transposition flags, and stride calculations to interface correctly with BLAS routines.

#### Fallback Implementations

When BLAS is unavailable or unsuitable, custom templated implementations provide:

- Multi-threaded execution using `samediff::Threads`
- Vectorized operations with compiler optimizations
- Support for all data types beyond BLAS float/double limitations

Sources: [libnd4j/include/helpers/cpu/MmulHelper.cpp:240-299](), [libnd4j/include/helpers/cpu/MmulHelper.cpp:74-110]()

### Tensor Operations

#### Tensor Dot Products

The `tensorDot` family of methods handles complex tensor contractions:

```mermaid
graph LR
    InputA["Tensor A"]
    InputB["Tensor B"]
    AxesA["Contraction Axes A"]
    AxesB["Contraction Axes B"]
    
    InputA --> EvalShape["evalShapeForTensorDot"]
    InputB --> EvalShape
    AxesA --> EvalShape
    AxesB --> EvalShape
    
    EvalShape --> PermuteA["Permute A if needed"]
    EvalShape --> PermuteB["Permute B if needed"]
    EvalShape --> OutputShape["Output Shape"]
    
    PermuteA --> ReshapeA["Reshape to 2D"]
    PermuteB --> ReshapeB["Reshape to 2D"]
    
    ReshapeA --> MatMul["Matrix Multiply"]
    ReshapeB --> MatMul
    
    MatMul --> ReshapeOut["Reshape to final shape"]
    OutputShape --> ReshapeOut
```

The tensor dot implementation:
1. Evaluates required permutations and final output shape
2. Permutes input tensors to group contraction dimensions
3. Reshapes to 2D matrices for efficient multiplication
4. Performs optimized matrix multiplication
5. Reshapes result to final tensor shape

Sources: [libnd4j/include/helpers/impl/MmulHelper.cpp:51-72](), [libnd4j/include/helpers/impl/MmulHelper.cpp:186-240]()

## Linear Algebra Operations

The declarable operations layer provides the user-facing interface to matrix and tensor operations.

### Matrix Multiplication Operations

#### Basic Matrix Multiplication

The `matmul` operation supports various input configurations:

- **Matrix × Matrix**: Standard 2D matrix multiplication
- **Vector × Matrix**: Broadcast vector to matrix form  
- **Matrix × Vector**: Direct matrix-vector multiplication
- **Batched Operations**: N-dimensional arrays with matrix multiplication on last two dimensions

Parameters include transpose flags (`transA`, `transB`, `transZ`) and scaling factors (`alpha`, `beta`) for BLAS-style operations.

Sources: [libnd4j/include/ops/declarable/generic/blas/matmul.cpp:35-109]()

#### Tensor Matrix Multiplication

The `tensormmul` operation provides generalized tensor contraction:

- Supports arbitrary axis specifications for contraction
- Handles complex reshaping and permutation logic
- Integrates with `MmulHelper::tensorDot` for execution

Example usage contracting axes `[0,2]` of first tensor with axes `[1,3]` of second tensor.

Sources: [libnd4j/include/ops/declarable/generic/blas/tensormmul.cpp:36-55]()

#### Batched GEMM

The `batched_gemm` operation enables efficient batch processing:

- Processes multiple matrix pairs in a single operation
- Supports independent alpha/beta scaling per batch
- Leverages batched BLAS routines when available
- Falls back to threaded individual operations

Sources: [libnd4j/include/ops/declarable/generic/blas/batched_gemm.cpp:33-163]()

### Shape Manipulation Operations

#### Permutation

The `permute` operation reorders array dimensions using `ShapeUtils`:

- Validates permutation vector completeness
- Handles transpose case (empty permutation vector)
- Efficiently computes output shapes without data movement when possible

#### Broadcasting Operations

Arithmetic operations leverage `ShapeUtils` broadcasting logic:

- Addition, subtraction, multiplication, division
- Automatic shape compatibility checking
- Efficient memory layout for broadcasted operations

Sources: [libnd4j/include/ops/declarable/generic/shape/permute.cpp:35-59](), [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/opvalidation/TestMiscOpValidation.java:101-184]()

## Performance Considerations

### Memory Layout Optimization

The utilities handle memory layout considerations for optimal performance:

- **Contiguous Strides**: Operations prefer contiguous memory access patterns
- **Copy Avoidance**: Shape operations avoid data copying when possible using views
- **Cache Efficiency**: Matrix operations consider cache-friendly access patterns

### Backend Selection

The system automatically selects optimal implementations:

- **BLAS Availability**: Checks for optimized BLAS libraries at runtime
- **Data Type Support**: Falls back to custom implementations for non-BLAS types
- **Array Size**: Uses different strategies for small vs. large arrays
- **Memory Layout**: Considers row-major vs. column-major preferences

Sources: [libnd4j/include/helpers/cpu/MmulHelper.cpp:235-299](), [libnd4j/include/helpers/impl/MmulHelper.cpp:409-430]()

---

# Page: Array Transforms and Broadcasting

# Array Transforms and Broadcasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/ops/declarable/generic/nn/convo/conv1d.cpp](libnd4j/include/ops/declarable/generic/nn/convo/conv1d.cpp)
- [libnd4j/include/ops/declarable/helpers/cpu/addBias.cpp](libnd4j/include/ops/declarable/helpers/cpu/addBias.cpp)
- [libnd4j/include/ops/declarable/helpers/cpu/randomShuffle.cpp](libnd4j/include/ops/declarable/helpers/cpu/randomShuffle.cpp)
- [libnd4j/include/ops/declarable/helpers/cpu/split.cpp](libnd4j/include/ops/declarable/helpers/cpu/split.cpp)
- [libnd4j/include/ops/declarable/helpers/cuda/concat.cu](libnd4j/include/ops/declarable/helpers/cuda/concat.cu)
- [libnd4j/include/ops/declarable/helpers/cuda/pad.cu](libnd4j/include/ops/declarable/helpers/cuda/pad.cu)
- [libnd4j/include/ops/declarable/helpers/cuda/randomShuffle.cu](libnd4j/include/ops/declarable/helpers/cuda/randomShuffle.cu)
- [libnd4j/include/ops/declarable/helpers/cuda/split.cu](libnd4j/include/ops/declarable/helpers/cuda/split.cu)
- [libnd4j/include/ops/declarable/helpers/cuda/transforms.cu](libnd4j/include/ops/declarable/helpers/cuda/transforms.cu)
- [libnd4j/include/ops/declarable/helpers/transforms.h](libnd4j/include/ops/declarable/helpers/transforms.h)
- [libnd4j/include/ops/specials.h](libnd4j/include/ops/specials.h)
- [libnd4j/tests_cpu/layers_tests/BroadcastableOpsTests.cpp](libnd4j/tests_cpu/layers_tests/BroadcastableOpsTests.cpp)
- [libnd4j/tests_cpu/layers_tests/ShapeTests2.cpp](libnd4j/tests_cpu/layers_tests/ShapeTests2.cpp)

</details>



This document covers the array transformation operations and broadcasting logic within the ND4J core library. It includes fundamental operations like concatenation, splitting, permutation, matrix operations (trace, triangular), and the broadcasting system that enables element-wise operations between arrays of different shapes. For information about the underlying NDArray data structures, see [NDArray Implementation and Data Structures](#3.2). For details about the operations framework that dispatches these transforms, see [Operations Framework](#3.5).

## Core Array Transform Operations

The array transform system provides essential operations for reshaping, combining, and manipulating NDArrays. These operations form the foundation for higher-level neural network operations and mathematical computations.

```mermaid
graph TB
    subgraph "Transform Categories"
        Reshape["Reshape Operations<br/>• concat<br/>• split<br/>• tile<br/>• pad"]
        Matrix["Matrix Operations<br/>• trace<br/>• invertPermutation<br/>• triuBP<br/>• eye"]
        Element["Element-wise Transforms<br/>• addBias<br/>• randomShuffle"]
    end
    
    subgraph "Implementation Backends"
        CPUHelpers["CPU Helpers<br/>helpers/cpu/"]
        CUDAHelpers["CUDA Helpers<br/>helpers/cuda/"]
    end
    
    subgraph "Core Components"
        TransformsH["transforms.h<br/>Function Declarations"]
        SpecialsH["specials.h<br/>Special Operations"]
        ShapeUtils["ShapeUtils<br/>Shape Manipulation"]
    end
    
    Reshape --> CPUHelpers
    Reshape --> CUDAHelpers
    Matrix --> CPUHelpers
    Matrix --> CUDAHelpers
    Element --> CPUHelpers
    Element --> CUDAHelpers
    
    TransformsH --> CPUHelpers
    TransformsH --> CUDAHelpers
    SpecialsH --> CPUHelpers
    SpecialsH --> CUDAHelpers
    
    ShapeUtils --> Reshape
    ShapeUtils --> Matrix
```

**Transform Operation Architecture**

Sources: [libnd4j/include/ops/declarable/helpers/transforms.h:1-115](), [libnd4j/include/ops/specials.h:1-96]()

### Matrix Transformation Operations

The core matrix operations provide fundamental linear algebra transforms:

- **`trace`**: Computes the sum of diagonal elements for batched matrices
- **`invertPermutation`**: Creates inverse permutation arrays
- **`triuBP`**: Backpropagation for upper triangular matrix operations
- **`eye`**: Generates identity matrices

```mermaid
graph LR
    subgraph "Matrix Transform Functions"
        TraceFunc["trace()"]
        InvertPermFunc["invertPermutation()"]
        TriuBPFunc["triuBP()"]
        EyeFunc["eye()"]
    end
    
    subgraph "CUDA Kernels"
        TraceCuda["traceCuda<T>"]
        InvertPermCuda["invertPermutationCuda<T>"]
        TriuBPCuda["triuBPCuda<T>"]
    end
    
    subgraph "CPU Implementations"
        TraceCPU["CPU trace implementation"]
        InvertPermCPU["CPU invertPermutation"]
        TriuBPCPU["CPU triuBP"]
    end
    
    TraceFunc --> TraceCuda
    TraceFunc --> TraceCPU
    InvertPermFunc --> InvertPermCuda
    InvertPermFunc --> InvertPermCPU
    TriuBPFunc --> TriuBPCuda
    TriuBPFunc --> TriuBPCPU
    EyeFunc --> TraceCPU
```

**Matrix Transform Implementation Flow**

Sources: [libnd4j/include/ops/declarable/helpers/cuda/transforms.cu:103-194](), [libnd4j/include/ops/declarable/helpers/transforms.h:33-54]()

### Array Concatenation and Splitting

The concatenation and splitting operations handle combining multiple arrays into one and dividing arrays into multiple parts along specified axes:

#### Concatenation Implementation

The `concat` function combines multiple input arrays along a specified axis. The implementation includes optimizations for contiguous memory cases:

```mermaid
graph TD
    ConcatEntry["concat(inArrs, output, axis)"]
    CheckLucky["Check luckCase1<br/>Continuous memory"]
    FastPath["Fast memcpy path"]
    GeneralPath["General case with<br/>coordinate transformation"]
    
    ConcatKernel["concatCuda<T> kernel"]
    MemCopy["cudaMemcpyAsync"]
    
    ConcatEntry --> CheckLucky
    CheckLucky -->|"Continuous"| FastPath
    CheckLucky -->|"General"| GeneralPath
    FastPath --> MemCopy
    GeneralPath --> ConcatKernel
```

**Concatenation Flow Diagram**

#### Splitting Implementation

The `split` function divides an input array into multiple output arrays along a specified axis:

```mermaid
graph TD
    SplitEntry["split(input, outArrs, axis)"]
    CheckOptim["Check optimization<br/>opportunities"]
    FastCopy["Direct memory copy<br/>for contiguous cases"]
    GeneralSplit["General coordinate-based<br/>splitting"]
    
    SplitKernel["splitCuda<T> kernel"]
    CoordCalc["INDEX2COORDS<br/>COORDS2INDEX"]
    
    SplitEntry --> CheckOptim
    CheckOptim -->|"Fast path"| FastCopy
    CheckOptim -->|"General"| GeneralSplit
    GeneralSplit --> SplitKernel
    SplitKernel --> CoordCalc
```

**Array Splitting Flow Diagram**

Sources: [libnd4j/include/ops/declarable/helpers/cuda/concat.cu:45-165](), [libnd4j/include/ops/declarable/helpers/cpu/split.cpp:34-142](), [libnd4j/include/ops/declarable/helpers/cuda/split.cu:42-191]()

## Broadcasting System

The broadcasting system enables element-wise operations between arrays of different but compatible shapes. This is fundamental for operations like addition, multiplication, and other element-wise computations.

### Broadcasting Logic

Broadcasting follows NumPy-style rules where dimensions are aligned from the rightmost dimension, and dimensions of size 1 can be broadcast to larger sizes:

```mermaid
graph TB
    subgraph "Broadcasting Test Cases"
        Case1["(5,5) + (1,5)<br/>→ (5,5)"]
        Case2["(2,3) + (1,1)<br/>→ (2,3)"]
        Case3["(4,128,1) + (768)<br/>→ (4,128,768)"]
    end
    
    subgraph "Broadcasting Operations"
        AddOp["ops::add"]
        MultiplyOp["ops::multiply"]
        SubtractOp["ops::subtract"]
        MaximumOp["ops::maximum"]
    end
    
    subgraph "Implementation"
        ApplyBroadcast["applyBroadcast()"]
        ApplyTrueBroadcast["applyTrueBroadcast()"]
        BroadcastTuple["BroadcastOpsTuple"]
    end
    
    Case1 --> AddOp
    Case2 --> MultiplyOp
    Case3 --> MultiplyOp
    
    AddOp --> ApplyBroadcast
    MultiplyOp --> ApplyTrueBroadcast
    SubtractOp --> ApplyBroadcast
    MaximumOp --> BroadcastTuple
```

**Broadcasting System Architecture**

### Bias Addition with Broadcasting

The `addBias` operation demonstrates sophisticated broadcasting optimization for neural network operations:

```mermaid
graph TD
    AddBiasEntry["addBias(input, bias, output, isNCHW)"]
    
    subgraph "Layout Detection"
        LayoutCheck["Channel layout<br/>NCHW vs NHWC"]
        RankCheck["Rank > 5?"]
        ContinuousCheck["Memory continuous?"]
    end
    
    subgraph "Optimized Paths"
        LastCPath["Channel at end<br/>C order optimization"]
        NCPath["NC...HW case<br/>Channel broadcast"]
        VectorizedPath["Vectorized operations<br/>SIMD optimizations"]
    end
    
    AddBiasEntry --> LayoutCheck
    LayoutCheck --> RankCheck
    RankCheck -->|"High rank"| LastCPath
    RankCheck -->|"Low rank"| ContinuousCheck
    ContinuousCheck --> VectorizedPath
    LayoutCheck --> NCPath
```

**AddBias Broadcasting Optimization Flow**

The implementation includes multiple optimization paths based on memory layout, data continuity, and channel positioning to maximize performance for common neural network bias addition patterns.

Sources: [libnd4j/tests_cpu/layers_tests/BroadcastableOpsTests.cpp:37-790](), [libnd4j/include/ops/declarable/helpers/cpu/addBias.cpp:357-594]()

## CPU vs CUDA Implementation Strategy

The transform system maintains parallel CPU and CUDA implementations with consistent interfaces:

### Implementation Pattern

```mermaid
graph LR
    subgraph "Interface Layer"
        PublicFunc["Public Function<br/>e.g., trace()"]
    end
    
    subgraph "CPU Path"
        CPUImpl["CPU Implementation<br/>helpers/cpu/"]
        CPUOptim["CPU Optimizations<br/>• OpenMP<br/>• SIMD<br/>• Cache-friendly"]
    end
    
    subgraph "CUDA Path"
        CUDAImpl["CUDA Implementation<br/>helpers/cuda/"]
        CUDAKernel["CUDA Kernels<br/>• Block/thread dispatch<br/>• Shared memory<br/>• Coalesced access"]
    end
    
    subgraph "Common Elements"
        BuildSelector["BUILD_SINGLE_SELECTOR"]
        ShapeOps["Shape Operations<br/>INDEX2COORDS<br/>COORDS2INDEX"]
        LaunchDims["Launch Dimensions<br/>dim3 calculations"]
    end
    
    PublicFunc --> CPUImpl
    PublicFunc --> CUDAImpl
    CPUImpl --> CPUOptim
    CUDAImpl --> CUDAKernel
    
    BuildSelector --> CPUImpl
    BuildSelector --> CUDAImpl
    ShapeOps --> CPUImpl
    ShapeOps --> CUDAImpl
    LaunchDims --> CUDAImpl
```

**Dual Implementation Architecture**

### CUDA Kernel Optimization Patterns

CUDA implementations employ several optimization strategies:

1. **Shared Memory Caching**: Shape information and frequently accessed data
2. **Coalesced Memory Access**: Aligned memory access patterns
3. **Thread Block Optimization**: Optimal block and grid dimensions
4. **Coordinate Transformation**: Efficient `INDEX2COORDS`/`COORDS2INDEX` usage

Sources: [libnd4j/include/ops/declarable/helpers/cuda/transforms.cu:44-364](), [libnd4j/include/ops/declarable/helpers/cuda/pad.cu:157-323]()

## Random Shuffle Implementation

The random shuffle operation demonstrates advanced parallel algorithms for array permutation:

```mermaid
graph TD
    RandomShuffleEntry["randomShuffle()"]
    
    subgraph "Algorithm Selection"
        VectorCheck["Common vector?"]
        LengthCheck["Length > threshold?"]
        DimensionCheck["Multi-dimensional?"]
    end
    
    subgraph "Parallel Algorithms"
        FisherYates["Fisher-Yates Shuffle<br/>Sequential for small arrays"]
        MergeShuffle["MergeShuffle Algorithm<br/>Parallel divide-and-conquer"]
        TensorShuffle["Tensor Shuffling<br/>Along first dimension"]
    end
    
    RandomShuffleEntry --> VectorCheck
    VectorCheck -->|"Vector"| LengthCheck
    VectorCheck -->|"Tensor"| DimensionCheck
    LengthCheck -->|"Small"| FisherYates
    LengthCheck -->|"Large"| MergeShuffle
    DimensionCheck --> TensorShuffle
```

**Random Shuffle Algorithm Selection**

The implementation uses the MergeShuffle algorithm for large arrays, providing better parallel performance than traditional Fisher-Yates shuffling.

Sources: [libnd4j/include/ops/declarable/helpers/cpu/randomShuffle.cpp:36-156](), [libnd4j/include/ops/declarable/helpers/cuda/randomShuffle.cu:40-225]()

## Integration with Operations Framework

Array transforms integrate with the broader operations framework through standardized interfaces:

- **Function Registration**: Transform functions are registered in the `transforms.h` header
- **Type Dispatch**: `BUILD_SINGLE_SELECTOR` macros handle type-specific implementations
- **Context Management**: `LaunchContext` provides execution context for both CPU and CUDA
- **Memory Management**: Consistent buffer management and synchronization patterns

The transform system serves as a foundation layer for higher-level neural network operations, providing efficient, type-safe, and platform-agnostic array manipulation capabilities.

Sources: [libnd4j/include/ops/declarable/helpers/transforms.h:29-113](), [libnd4j/include/ops/specials.h:52-93]()

---

# Page: SameDiff: Automatic Differentiation

# SameDiff: Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/scatter/ScatterAdd.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/scatter/ScatterAdd.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Gather.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Gather.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/comparison/CompareAndSet.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/comparison/CompareAndSet.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/custom/Standardize.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/custom/Standardize.java)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/AttributeValueType.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/AttributeValueType.kt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/ListNumberToNDArray.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/ListNumberToNDArray.kt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt](nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/MemoryMgrTest.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/MemoryMgrTest.java)

</details>



SameDiff is the automatic differentiation engine within the DeepLearning4j ecosystem, providing computational graph construction and gradient computation capabilities. This system enables building complex machine learning models through symbolic computation graphs where operations are automatically differentiable.

For information about the broader ND4J array computation framework, see [ND4J API and Factory System](#3.1). For details about native operation execution, see [Operations Framework](#3.5).

## Core Architecture

SameDiff operates as a computational graph framework where variables (`SDVariable`) and operations (`DifferentialFunction`) form directed acyclic graphs that can be executed and automatically differentiated.

### Main Components

```mermaid
graph TB
    subgraph "Graph Construction"
        SD["SameDiff<br/>Main graph container"]
        SDVar["SDVariable<br/>Graph variables"]
        DiffFunc["DifferentialFunction<br/>Operations/nodes"]
    end
    
    subgraph "Execution Engine"
        InfSession["InferenceSession<br/>Execution context"]
        MemMgr["ArrayCacheMemoryMgr<br/>Memory management"]
        OpContext["OpContext<br/>Operation execution"]
    end
    
    subgraph "Operation Types"
        DynamicOp["DynamicCustomOp<br/>Custom operations"]
        BaseOp["BaseOp<br/>Standard operations"]
        SDMath["SDMath/SDNN/etc<br/>Operation builders"]
    end
    
    SD --> SDVar
    SD --> DiffFunc
    SD --> InfSession
    InfSession --> MemMgr
    InfSession --> OpContext
    DiffFunc --> DynamicOp
    DiffFunc --> BaseOp
    SD --> SDMath
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:113-220](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java:46-78](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java:53-98]()

### Variable and Operation Management

The `SameDiff` class maintains the computational graph through several key data structures:

| Structure | Type | Purpose |
|-----------|------|---------|
| `variables` | `PatriciaTrie<Variable>` | Stores variable metadata and relationships |
| `ops` | `Map<String, SameDiffOp>` | Maps operation names to operation instances |
| `sessions` | `Map<Long, InferenceSession>` | Thread-local execution sessions |
| `constantArrays` | `ArrayHolder` | Manages constant variable arrays |
| `variablesArrays` | `ArrayHolder` | Manages trainable variable arrays |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:119-139]()

## Variable Types and Lifecycle

SameDiff supports different variable types that determine storage and computation behavior:

```mermaid
graph TD
    SDVar["SDVariable"]
    
    subgraph "Variable Types"
        Placeholder["PLACEHOLDER<br/>Input variables"]
        Constant["CONSTANT<br/>Immutable values"]
        Variable["VARIABLE<br/>Trainable parameters"]
        Array["ARRAY<br/>Computation results"]
        Sequence["SEQUENCE<br/>Sequential data"]
    end
    
    subgraph "Storage Location"
        ConstantStore["constantArrays<br/>ThreadSafeArrayHolder"]
        VariableStore["variablesArrays<br/>ThreadSafeArrayHolder"]
        EagerStore["eagerArrays<br/>ThreadSafeArrayHolder"]
        SessionStore["InferenceSession<br/>Temporary arrays"]
    end
    
    SDVar --> Placeholder
    SDVar --> Constant
    SDVar --> Variable
    SDVar --> Array
    SDVar --> Sequence
    
    Constant --> ConstantStore
    Variable --> VariableStore
    Array --> SessionStore
    Placeholder --> SessionStore
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java:67-78](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org4j/autodiff/samediff/SameDiff.java:132-139]()

## Automatic Differentiation Engine

The automatic differentiation system computes gradients through the `doDiff` method implemented by each `DifferentialFunction`:

```mermaid
graph LR
    subgraph "Forward Pass"
        Input["Input Variables"]
        Op1["Operation 1"]
        Op2["Operation 2"]
        Output["Output"]
    end
    
    subgraph "Backward Pass"
        GradOut["∂L/∂Output"]
        BackOp2["Op2.doDiff()"]
        BackOp1["Op1.doDiff()"]
        GradIn["∂L/∂Input"]
    end
    
    Input --> Op1
    Op1 --> Op2
    Op2 --> Output
    
    GradOut --> BackOp2
    BackOp2 --> BackOp1
    BackOp1 --> GradIn
    
    Op2 -.-> BackOp2
    Op1 -.-> BackOp1
```

The differentiation process involves:

1. **Forward execution**: Operations compute outputs and cache intermediate results
2. **Gradient propagation**: Each operation's `doDiff` method computes input gradients from output gradients
3. **Gradient accumulation**: Multiple paths to the same variable accumulate gradients via addition

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java:751-787]()

## Execution Sessions and Memory Management

### Session-Based Execution

Execution occurs through `InferenceSession` instances that manage array allocation, operation execution, and memory cleanup:

```mermaid
graph TB
    subgraph "Execution Flow"
        SameDiff["SameDiff.output()"]
        Session["InferenceSession.exec()"]
        GetOutputs["getOutputs()"]
        DoExec["doExec()"]
        OpExecution["Operation Execution"]
    end
    
    subgraph "Memory Management"
        MemMgr["ArrayCacheMemoryMgr"]
        Allocate["allocate()"]
        Release["release()"]
        ArrayTracker["ArrayUseTracker"]
    end
    
    subgraph "Dependencies"
        DepTracker["HashDependencyTracker"]
        OpDep["OpDep"]
        PlaceholderDep["PlaceholderDep"]
        ConstantDep["ConstantDep"]
    end
    
    SameDiff --> Session
    Session --> GetOutputs
    GetOutputs --> DoExec
    DoExec --> OpExecution
    
    Session --> MemMgr
    MemMgr --> Allocate
    MemMgr --> Release
    Session --> ArrayTracker
    ArrayTracker --> DepTracker
    
    DepTracker --> OpDep
    DepTracker --> PlaceholderDep
    DepTracker --> ConstantDep
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java:94-98](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java:233-243]()

### Array Cache Memory Management

The `ArrayCacheMemoryMgr` implements automatic memory management with LRU-based caching:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Array reuse | LRU cache by shape/type | Minimize allocation overhead |
| Size limits | Configurable memory fraction | Prevent memory exhaustion |
| Thread safety | ThreadLocal storage | Concurrent execution support |
| Dependency tracking | Reference counting | Safe deallocation timing |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:51-82]()

## Operation Framework Integration

### Operation Types and Registration

SameDiff integrates with the broader ND4J operation framework through multiple operation types:

```mermaid
graph TB
    subgraph "Operation Hierarchy"
        DiffFunc["DifferentialFunction<br/>Base class"]
        CustomOp["DynamicCustomOp<br/>Flexible operations"]
        BaseOp["BaseOp<br/>Standard operations"]
        
        subgraph "Specific Operations"
            TransformOp["Transform Operations"]
            ReduceOp["Reduction Operations"]
            ScalarOp["Scalar Operations"]
            BroadcastOp["Broadcast Operations"]
        end
    end
    
    subgraph "Operation Builders"
        SDMath["SDMath<br/>Math operations"]
        SDNN["SDNN<br/>Neural network ops"]
        SDCNN["SDCNN<br/>Convolution ops"]
        SDRNN["SDRNN<br/>Recurrent ops"]
        SDLoss["SDLoss<br/>Loss functions"]
    end
    
    DiffFunc --> CustomOp
    DiffFunc --> BaseOp
    BaseOp --> TransformOp
    BaseOp --> ReduceOp
    BaseOp --> ScalarOp
    BaseOp --> BroadcastOp
    
    SDMath --> DiffFunc
    SDNN --> DiffFunc
    SDCNN --> DiffFunc
    SDRNN --> DiffFunc
    SDLoss --> DiffFunc
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:179-213](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java:57-107]()

### Custom Operation Execution

Custom operations extend `DynamicCustomOp` and integrate with the execution engine through:

1. **Argument processing**: Input tensors, scalar arguments, and attributes
2. **Shape inference**: Computing output shapes from input specifications  
3. **Execution context**: `OpContext` manages input/output arrays and execution parameters
4. **Gradient computation**: `doDiff` implementation for automatic differentiation

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java:320-427]()

## Integration with Framework Import

SameDiff supports model import from external frameworks through the import system:

```mermaid
graph LR
    subgraph "External Frameworks"
        TF["TensorFlow GraphDef"]
        ONNX["ONNX Models"]
    end
    
    subgraph "Import Pipeline"
        IRGraph["IRGraph<br/>Intermediate representation"]
        OpMapping["OpMappingRegistry<br/>Operation mapping"]
        AttrMapping["AttributeExtractionRule<br/>Attribute conversion"]
    end
    
    subgraph "SameDiff Integration"
        SDGraph["SameDiff Graph"]
        SDOps["SameDiff Operations"]
        SDVars["SameDiff Variables"]
    end
    
    TF --> IRGraph
    ONNX --> IRGraph
    IRGraph --> OpMapping
    OpMapping --> AttrMapping
    AttrMapping --> SDGraph
    SDGraph --> SDOps
    SDGraph --> SDVars
```

Sources: [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt:36-44](), [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt:33-78]()

## Eager vs Graph Execution

SameDiff supports both eager and graph execution modes:

| Mode | Behavior | Use Case |
|------|----------|----------|
| Graph mode | Builds computation graph, deferred execution | Training, optimization, model export |
| Eager mode | Immediate execution of operations | Debugging, interactive development |

In eager mode, operations execute immediately and store results in `eagerArrays`, while graph mode defers execution until explicit calls to output methods.

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:467-485](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java:321-426]()

---

# Page: Graph Construction and Variables

# Graph Construction and Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/scatter/ScatterAdd.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/scatter/ScatterAdd.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Gather.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Gather.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/comparison/CompareAndSet.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/comparison/CompareAndSet.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/custom/Standardize.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/custom/Standardize.java)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/AttributeValueType.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/AttributeValueType.kt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/ListNumberToNDArray.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/ListNumberToNDArray.kt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt](nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/MemoryMgrTest.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/MemoryMgrTest.java)

</details>



This document covers the SameDiff computational graph construction system and variable management. SameDiff is DeepLearning4J's automatic differentiation framework that builds computational graphs for neural network operations. For information about graph execution and memory management, see [Execution and Memory Management](#4.2). For details about the underlying ND4J array operations, see [Operations Framework](#3.5).

## Overview

SameDiff constructs computational graphs using a declarative API where variables and operations are defined symbolically before execution. The system manages four types of variables (`PLACEHOLDER`, `VARIABLE`, `CONSTANT`, `ARRAY`) and provides automatic differentiation capabilities for training neural networks.

## Core Graph Structure

```mermaid
graph TB
    SameDiff["SameDiff<br/>Main Graph Container"]
    Variables["PatriciaTrie&lt;Variable&gt;<br/>variables"]
    Operations["Map&lt;String, SameDiffOp&gt;<br/>ops"]
    Sessions["Map&lt;Long, InferenceSession&gt;<br/>sessions"]
    
    SameDiff --> Variables
    SameDiff --> Operations
    SameDiff --> Sessions
    
    Variables --> PlaceholderVars["PLACEHOLDER Variables<br/>Input data"]
    Variables --> TrainableVars["VARIABLE Variables<br/>Trainable parameters"]
    Variables --> ConstantVars["CONSTANT Variables<br/>Fixed values"]
    Variables --> ArrayVars["ARRAY Variables<br/>Intermediate results"]
    
    Operations --> SameDiffOp1["SameDiffOp<br/>Operation wrapper"]
    Operations --> SameDiffOp2["SameDiffOp<br/>Operation wrapper"]
    
    SameDiffOp1 --> DiffFunc1["DifferentialFunction<br/>Math operation"]
    SameDiffOp2 --> DiffFunc2["DifferentialFunction<br/>Transform operation"]
```

**Core Graph Components**
Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:119-124]()

## Variable Management System

### Variable Types and Lifecycle

```mermaid
graph LR
    subgraph "Variable Creation"
        Create["SameDiff.var()"]
        Placeholder["SameDiff.placeHolder()"]
        Constant["SameDiff.constant()"]
    end
    
    subgraph "Variable Storage"
        PatriciaTrie["PatriciaTrie&lt;Variable&gt;<br/>Ordered storage"]
        VariableMeta["Variable<br/>Metadata wrapper"]
        SDVariable["SDVariable<br/>User interface"]
    end
    
    subgraph "Array Management"
        ConstantArrays["constantArrays<br/>ArrayHolder"]
        VariableArrays["variablesArrays<br/>ArrayHolder"] 
        EagerArrays["eagerArrays<br/>ArrayHolder"]
    end
    
    Create --> PatriciaTrie
    Placeholder --> PatriciaTrie
    Constant --> PatriciaTrie
    
    PatriciaTrie --> VariableMeta
    VariableMeta --> SDVariable
    
    SDVariable --> ConstantArrays
    SDVariable --> VariableArrays
    SDVariable --> EagerArrays
```

**Variable Type Classification**
Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java:67-78](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:132-138]()

### Variable Types

| Type | Purpose | Storage Location | Mutability |
|------|---------|------------------|------------|
| `PLACEHOLDER` | Input data during execution | Thread-local placeholders | Runtime only |
| `VARIABLE` | Trainable parameters (weights, biases) | `variablesArrays` | Training updates |
| `CONSTANT` | Fixed values (initializers, hyperparameters) | `constantArrays` | Immutable |
| `ARRAY` | Intermediate computation results | Execution session | Temporary |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/VariableType.java](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:975-995]()

## Operation Construction

### Operation Creation Flow

```mermaid
graph TD
    UserAPI["User calls operation<br/>sameDiff.math().add(x, y)"]
    
    subgraph "Operation Creators"
        SDMath["SDMath<br/>math operations"]
        SDNN["SDNN<br/>neural network ops"]
        SDCNN["SDCNN<br/>convolutional ops"]
        SDRandom["SDRandom<br/>random ops"]
    end
    
    subgraph "Operation Creation"
        DiffFunc["DifferentialFunction<br/>e.g., Add operation"]
        OpInstance["setInstanceId()<br/>Generate unique name"]
        OpRegistration["putOpForId()<br/>Register in ops map"]
    end
    
    subgraph "Graph Integration"
        SameDiffOp["SameDiffOp<br/>Operation wrapper"]
        InputsToOp["inputsToOp<br/>List&lt;String&gt;"]
        OutputsOfOp["outputsOfOp<br/>List&lt;String&gt;"]
        OutputVars["SDVariable[]<br/>Output variables"]
    end
    
    UserAPI --> SDMath
    UserAPI --> SDNN
    UserAPI --> SDCNN
    UserAPI --> SDRandom
    
    SDMath --> DiffFunc
    DiffFunc --> OpInstance
    OpInstance --> OpRegistration
    
    OpRegistration --> SameDiffOp
    SameDiffOp --> InputsToOp
    SameDiffOp --> OutputsOfOp
    SameDiffOp --> OutputVars
```

**Operation Registration Process**
Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:179-213](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java:795-807]()

### Core Operation Classes

```mermaid
classDiagram
    DifferentialFunction <|-- BaseOp
    DifferentialFunction <|-- DynamicCustomOp
    BaseOp <|-- BaseTransformOp
    BaseOp <|-- BaseReduceOp
    BaseOp <|-- BaseScalarOp
    
    class DifferentialFunction {
        +String opName()
        +SDVariable[] outputVariables()
        +SDVariable[] args()
        +List~SDVariable~ doDiff()
        +SameDiff sameDiff
        +String ownName
    }
    
    class BaseOp {
        +INDArray x, y, z
        +Op.Type opType()
        +int opNum()
    }
    
    class DynamicCustomOp {
        +List~INDArray~ inputArguments
        +List~INDArray~ outputArguments
        +List~Double~ tArguments
        +List~Long~ iArguments
        +List~Boolean~ bArguments
    }
```

**Operation Class Hierarchy**
Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java:53-85](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java:53-91](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java:57-86]()

## Variable Access and Array Management

### Array Retrieval System

The `SDVariable.getArr()` method provides access to underlying `INDArray` objects through a sophisticated lookup system:

```mermaid
graph TD
    GetArr["SDVariable.getArr()"]
    CheckExists["arrayAlreadyExistsForVarName()"]
    
    subgraph "Variable Type Check"
        IsPlaceholder["PLACEHOLDER?"]
        IsVariable["VARIABLE?"] 
        IsConstant["CONSTANT?"]
        IsArray["ARRAY?"]
    end
    
    subgraph "Array Retrieval"
        PlaceholderMap["placeholdersPerThread<br/>Thread-local storage"]
        VariableArrays["variablesArrays<br/>ArrayHolder"]
        ConstantArrays["constantArrays<br/>ArrayHolder"]
        EagerMode["eagerArrays<br/>Eager execution"]
        SessionLookup["InferenceSession<br/>Execution context"]
    end
    
    GetArr --> CheckExists
    CheckExists --> IsPlaceholder
    CheckExists --> IsVariable
    CheckExists --> IsConstant
    CheckExists --> IsArray
    
    IsPlaceholder --> PlaceholderMap
    IsVariable --> VariableArrays
    IsConstant --> ConstantArrays
    IsArray --> EagerMode
    IsArray --> SessionLookup
```

**Array Access Logic**
Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java:138-155](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:975-995]()

## Name Scoping System

SameDiff provides hierarchical name scoping to organize variables and operations:

```mermaid
graph LR
    subgraph "Name Scope Stack"
        CurrentScope["currentNameScope()<br/>Concatenated path"]
        NameScopes["List&lt;NameScope&gt;<br/>nameScopes stack"]
    end
    
    subgraph "Scope Operations"
        WithScope["withNameScope(String)<br/>Create new scope"]
        AddScope["addNameScope()<br/>Push to stack"]
        CloseScope["closeNameScope()<br/>Pop from stack"]
    end
    
    subgraph "Variable Naming"
        NameWithScope["nameWithScope(String)<br/>Prefix with scope"]
        VarCreation["Variable creation<br/>Auto-prefixed names"]
        OpCreation["Operation creation<br/>Auto-prefixed names"]
    end
    
    WithScope --> AddScope
    AddScope --> NameScopes
    NameScopes --> CurrentScope
    CurrentScope --> NameWithScope
    NameWithScope --> VarCreation
    NameWithScope --> OpCreation
    CloseScope --> NameScopes
```

**Name Scope Implementation**
Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:571-617](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:654-677]()

## Graph Traversal and Dependencies

### Operation Input/Output Management

```mermaid
graph TD
    subgraph "Operation Metadata"
        SameDiffOp["SameDiffOp<br/>Operation wrapper"]
        InputsToOp["inputsToOp<br/>List&lt;String&gt; variable names"]
        OutputsOfOp["outputsOfOp<br/>List&lt;String&gt; variable names"]
    end
    
    subgraph "Variable Metadata"
        Variable["Variable<br/>Metadata wrapper"]
        InputsForOp["inputsForOp<br/>List&lt;String&gt; op names"]
        OutputOfOp["outputOfOp<br/>String op name"]
    end
    
    subgraph "Graph Queries"
        GetInputsForOp["getInputsForOp()<br/>Variable names → SDVariable[]"]
        GetOutputsForOp["getOutputsForOp()<br/>Variable names → SDVariable[]"]
        GetVariableOutputOp["getVariableOutputOp()<br/>Find producing operation"]
    end
    
    SameDiffOp --> InputsToOp
    SameDiffOp --> OutputsOfOp
    Variable --> InputsForOp
    Variable --> OutputOfOp
    
    InputsToOp --> GetInputsForOp
    OutputsOfOp --> GetOutputsForOp
    OutputOfOp --> GetVariableOutputOp
```

**Graph Relationship Tracking**
Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:877-942](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:831-837]()

## Memory Management Integration

The graph construction system integrates with sophisticated memory management through `ArrayHolder` implementations:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `constantArrays` | Stores immutable constant values | `ThreadSafeArrayHolder` |
| `variablesArrays` | Stores trainable parameters | `ThreadSafeArrayHolder` |
| `eagerArrays` | Stores arrays in eager execution mode | `ThreadSafeArrayHolder` |
| `placeholdersPerThread` | Thread-local placeholder storage | `ConcurrentHashMap` |

The memory management system ensures efficient array reuse and automatic cleanup during graph execution.

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:132-142](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:51-82]()

---

# Page: Execution and Memory Management

# Execution and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/scatter/ScatterAdd.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/scatter/ScatterAdd.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Gather.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Gather.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/comparison/CompareAndSet.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/comparison/CompareAndSet.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/custom/Standardize.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/custom/Standardize.java)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/AttributeValueType.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/AttributeValueType.kt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/ListNumberToNDArray.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/ListNumberToNDArray.kt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt](nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/MemoryMgrTest.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/MemoryMgrTest.java)

</details>



This document covers SameDiff's execution engine and memory management system, focusing on how computational graphs are executed and how arrays are allocated, cached, and deallocated during execution. This includes the `InferenceSession` execution framework, the `ArrayCacheMemoryMgr` caching system, and variable lifecycle management.

For information about SameDiff graph construction and variable management, see [Graph Construction and Variables](#4.1). For details about backend hardware acceleration, see [Backends and Hardware Acceleration](#5).

## Execution Framework Overview

SameDiff execution is coordinated through the `InferenceSession` class, which manages the execution of computational graphs while handling memory allocation and deallocation. The execution framework separates graph definition from execution, allowing for optimized memory usage and array reuse.

### Execution Architecture

```mermaid
graph TD
    SameDiff["SameDiff<br/>Graph Definition & Coordination"]
    InferenceSession["InferenceSession<br/>Execution Engine"]
    SessionMemMgr["SessionMemMgr<br/>Memory Management Interface"]
    ArrayCacheMemoryMgr["ArrayCacheMemoryMgr<br/>Concrete Memory Manager"]
    DependencyTracker["AbstractDependencyTracker<br/>Array Lifecycle Tracking"]
    
    SameDiff --> InferenceSession
    InferenceSession --> SessionMemMgr
    SessionMemMgr --> ArrayCacheMemoryMgr
    InferenceSession --> DependencyTracker
    
    ArrayCacheMemoryMgr --> LRUCache["LRU Cache<br/>Array Reuse"]
    ArrayCacheMemoryMgr --> CurrentCacheSize["Cache Size Tracking"]
    
    DifferentialFunction["DifferentialFunction<br/>Operation Execution"]
    SDVariable["SDVariable<br/>Variable Management"]
    
    InferenceSession --> DifferentialFunction
    InferenceSession --> SDVariable
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java:70-97](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:124-139]()

### Session Management

The `InferenceSession` provides thread-safe execution with per-thread session storage. Each session maintains its own memory manager and dependency tracker to avoid conflicts between concurrent executions.

**Key Session Components:**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `SessionMemMgr` | Memory allocation interface | `ArrayCacheMemoryMgr` |
| `AbstractDependencyTracker` | Array lifecycle tracking | `HashDependencyTracker` |
| `Map<String,OpContext>` | Operation contexts | Thread-local storage |
| `Map<Long, InferenceSession>` | Thread sessions | Concurrent map by thread ID |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java:79-93](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:124]()

## Memory Management System

The memory management system is built around the `ArrayCacheMemoryMgr` class, which implements array caching with LRU eviction to minimize memory allocation overhead during graph execution.

### Memory Manager Architecture

```mermaid
graph TD
    AbstractMemoryMgr["AbstractMemoryMgr<br/>Base Interface"]
    ArrayCacheMemoryMgr["ArrayCacheMemoryMgr<br/>Caching Implementation"]
    
    AbstractMemoryMgr --> ArrayCacheMemoryMgr
    
    ArrayCacheMemoryMgr --> ThreadLocalArrays["ThreadLocal<Table<DataType, String, List<INDArray>>><br/>arrays"]
    ArrayCacheMemoryMgr --> ThreadLocalLRU["ThreadLocal<Set<Long>><br/>lruCache"]
    ArrayCacheMemoryMgr --> ThreadLocalValues["ThreadLocal<Map<Long, INDArray>><br/>lruCacheValues"]
    
    ArrayCacheMemoryMgr --> MaxCacheBytes["AtomicLong<br/>maxCacheBytes"]
    ArrayCacheMemoryMgr --> CurrentCacheSize["AtomicLong<br/>currentCacheSize"]
    ArrayCacheMemoryMgr --> MaxMemFrac["AtomicDouble<br/>maxMemFrac"]
    
    Operations["allocate()<br/>release()<br/>close()"]
    ArrayCacheMemoryMgr --> Operations
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:51-82]()

### Configuration Parameters

The memory manager uses several configurable parameters to control caching behavior:

```java
// Default configuration constants
public final static double DEFAULT_MAX_MEM_FRACTION = 0.25;
public final static long DEFAULT_SMALL_ARRAY_THRESHOLD = 1024;  
public final static double DEFAULT_LARGE_ARRAY_MAX_MULTIPLE = 2.0;
```

**Configuration Properties:**

| Property | Default | Purpose |
|----------|---------|---------|
| `maxMemFrac` | 0.25 | Maximum fraction of total memory for cache |
| `smallArrayThreshold` | 1024 | Threshold for small array optimization |
| `largerArrayMaxMultiple` | 2.0 | Size multiple for large array caching |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:55-58]()

## Array Caching Mechanism

The caching system organizes arrays by `DataType` and shape string, using thread-local storage to prevent concurrency issues. Arrays are stored in a nested table structure for efficient lookup and retrieval.

### Cache Storage Structure

```mermaid
graph TD
    ThreadLocalTable["ThreadLocal<Table<DataType, String, List<INDArray>>>"]
    
    ThreadLocalTable --> DataTypeFloat["DataType.FLOAT"]
    ThreadLocalTable --> DataTypeInt["DataType.INT32"] 
    ThreadLocalTable --> DataTypeDouble["DataType.DOUBLE"]
    
    DataTypeFloat --> Shape1["\"[5, 10]\"<br/>List<INDArray>"]
    DataTypeFloat --> Shape2["\"[3, 3]\"<br/>List<INDArray>"]
    
    DataTypeInt --> Shape3["\"[100]\"<br/>List<INDArray>"]
    
    Shape1 --> Array1["INDArray id=123"]
    Shape1 --> Array2["INDArray id=456"]
    Shape2 --> Array3["INDArray id=789"]
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:70]()

### Allocation and Release Process

The memory manager implements a sophisticated allocation and release strategy:

**Allocation Process (`allocate` method):**
1. Check cache for matching `DataType` and shape
2. Remove array from cache if available
3. Decrement cache size counters
4. Assign new ID to break previous relationships
5. Return cached array or allocate new one

**Release Process (`release` method):**
1. Validate array is closeable and not already released
2. Check cache size limits
3. Evict oldest arrays if cache is full (LRU eviction)
4. Add array to cache with current timestamp
5. Update LRU tracking structures

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:199-242](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:297-374]()

## Variable and Array Lifecycle

SameDiff manages different types of variables with distinct lifecycle patterns. The dependency tracking system ensures arrays are deallocated at the appropriate time based on their usage in the computation graph.

### Variable Types and Storage

```mermaid
graph TD
    SDVariable["SDVariable<br/>Variable Interface"]
    
    SDVariable --> CONSTANT["VariableType.CONSTANT<br/>constantArrays: ArrayHolder"]
    SDVariable --> VARIABLE["VariableType.VARIABLE<br/>variablesArrays: ArrayHolder"] 
    SDVariable --> PLACEHOLDER["VariableType.PLACEHOLDER<br/>placeholdersPerThread: Map"]
    SDVariable --> ARRAY["VariableType.ARRAY<br/>InferenceSession: temporary"]
    SDVariable --> SEQUENCE["VariableType.SEQUENCE<br/>sequences: Map"]
    
    CONSTANT --> ThreadSafeArrayHolder1["ThreadSafeArrayHolder<br/>Thread-safe storage"]
    VARIABLE --> ThreadSafeArrayHolder2["ThreadSafeArrayHolder<br/>Thread-safe storage"]
    PLACEHOLDER --> ThreadLocalMap["ThreadLocal<Map<String, INDArray>>"]
    ARRAY --> SessionArrays["Session-managed arrays"]
    SEQUENCE --> SequenceMap["Map<String, INDArray[]>"]
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:132-138](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java:54]()

### Dependency Tracking

The `AbstractDependencyTracker` manages array lifecycles by tracking dependencies between arrays and operations. Arrays are kept alive until all dependent operations complete.

**Dependency Types:**
- `ConstantDep`: Never satisfied (constants persist)
- `VariableDep`: Never satisfied (variables persist) 
- `PlaceholderDep`: Never satisfied (placeholders persist)
- `OpDep`: Satisfied when operation completes
- `ExecDoneDep`: Satisfied at end of execution
- `ReqOutputDep`: Required outputs (never deallocated)

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java:88](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java:107-113]()

## Execution Contexts and Sessions

The execution framework supports both standard graph execution and eager mode execution, with different memory management strategies for each mode.

### Standard vs Eager Execution

| Mode | Memory Strategy | Array Management | Use Case |
|------|----------------|------------------|----------|
| Standard | Session-managed | Dependency tracking | Production inference |
| Eager | Immediate computation | Direct allocation | Dynamic model building |

**Standard Execution Flow:**
1. Preprocess placeholders and validate workspaces
2. Execute operations in dependency order
3. Track array dependencies for each operation
4. Release arrays when dependencies satisfied
5. Post-process outputs

**Eager Execution Flow:**
1. Compute arrays immediately upon operation creation
2. Store results in `eagerArrays` holder
3. Use for dynamic shape inference during import
4. Direct memory management without dependency tracking

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:467-485](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java:322-427]()

### Memory Workspace Integration

The execution system validates that input arrays are not using outdated workspace pointers, preventing memory corruption from workspace reuse:

```java
// Workspace validation during preprocessing
if (ws != null && ws.getWorkspaceType() != MemoryWorkspace.Type.CIRCULAR) {
    if (!ws.isScopeActive()) {
        throw new ND4JIllegalStateException("Workspace array was defined in is no longer open");
    }
    if (ws.getGenerationId() != arr.data().getGenerationId()) {
        throw new ND4JIllegalStateException("Workspace array uses outdated workspace pointer");  
    }
}
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java:147-161]()

---

# Page: Backends and Hardware Acceleration

# Backends and Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/array/TadDescriptor.h](libnd4j/include/array/TadDescriptor.h)
- [libnd4j/include/array/impl/TadDescriptor.cpp](libnd4j/include/array/impl/TadDescriptor.cpp)
- [libnd4j/include/helpers/cuda/ConstantHelper.cu](libnd4j/include/helpers/cuda/ConstantHelper.cu)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOpContext.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOpContext.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/OpContext.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/OpContext.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/compression/CompressedDataBuffer.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/compression/CompressedDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/profiler/data/eventlogger/LogEvent.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/profiler/data/eventlogger/LogEvent.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/constant/ProtectedCudaConstantHandler.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/constant/ProtectedCudaConstantHandler.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/flow/impl/SynchronousFlowController.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/flow/impl/SynchronousFlowController.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/CudaLongDataBuffer.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/CudaLongDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaOpContext.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaOpContext.java)
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java](nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/UnifiedProfilerTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/UnifiedProfilerTests.java)

</details>



This page explains the backend architecture in DeepLearning4J and ND4J that enables efficient computation across different hardware platforms. The backend system allows ND4J to seamlessly run on different hardware (CPU and GPU) while maintaining a consistent API for developers.

## Overview

ND4J supports multiple hardware backends through a plugin architecture implemented via Java's ServiceLoader mechanism. The framework provides hardware abstraction through the `Nd4jBackend` interface and its implementations:

1. **CPU Backend** (`nd4j-native`) - Uses `BaseCpuDataBuffer` and native CPU operations with BLAS library optimization
2. **CUDA Backend** (`nd4j-cuda`) - Provides GPU acceleration using `BaseCudaDataBuffer` and NVIDIA CUDA through `AtomicAllocator`

The backend system enables automatic memory management between host and device memory, operation dispatch to appropriate hardware, and unified data structures via the `DataBuffer` interface hierarchy.
</old_str>

<old_str>
## Backend Selection and Loading

Backend Runtime Discovery and Initialization
```mermaid
flowchart TD
    start["Application Startup"] --> nd4jLoad["Nd4j.load()"]
    nd4jLoad --> serviceLoader["ServiceLoader.load(Nd4jBackend.class)"]
    serviceLoader --> discoverBackends["Discover nd4j-native, nd4j-cuda JARs"]
    discoverBackends --> sortByPriority["Sort by getPriority() values"]
    sortByPriority --> checkCanRun["backend.canRun() check"]
    checkCanRun -- "true" --> loadBackend["backend.load()"]
    checkCanRun -- "false" --> nextBackend["Try next backend"]
    nextBackend --> checkCanRun
    loadBackend --> initializeEnvironment["Initialize Environment"]
    initializeEnvironment --> setGlobalBackend["Set Nd4j.BACKEND"]
    
    dynamicLoad["Dynamic JAR Loading"] --> serviceLoader
    dynamicLoad -.-> systemProperty["DYNAMIC_LOAD_CLASSPATH_PROPERTY"]
    dynamicLoad -.-> envVar["ND4J_DYNAMIC_LOAD_CLASSPATH"]
```

The backend selection process uses these priority controls:

| System Property | Purpose | Default Backend |
|----------------|---------|-----------------|
| `BACKEND_PRIORITY_CPU` | CPU backend priority | nd4j-native |
| `BACKEND_PRIORITY_GPU` | GPU backend priority | nd4j-cuda |
| `DYNAMIC_LOAD_CLASSPATH_PROPERTY` | Dynamic JAR loading paths | Empty |

The `Nd4jBackend.canRun()` method performs runtime checks including:
- Native library availability (`NativeOpsHolder.getInstance()`)
- Hardware compatibility (CUDA device detection)
- Required dependencies (BLAS libraries for CPU, CUDA runtime for GPU)

Sources:
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:265-277]()
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:93-94]()
</old_str>
<new_str>
### Backend Architecture

Backend Selection and Data Buffer Hierarchy
```mermaid
graph TD
    subgraph "API_Layer" ["ND4J API Layer"]
        Nd4j["Nd4j"]
        NDArrayFactory["NDArrayFactory"]
        OpExecutioner["OpExecutioner"]
    end

    subgraph "Backend_Selection" ["Backend Selection"]
        ServiceLoader["ServiceLoader<Nd4jBackend>"]
        Nd4jBackend["Nd4jBackend"]
        CpuNd4jBackend["CpuNd4jBackend"]
        CudaNd4jBackend["CudaNd4jBackend"]
    end

    subgraph "DataBuffer_Hierarchy" ["DataBuffer Implementations"]
        DataBuffer["DataBuffer (interface)"]
        BaseDataBuffer["BaseDataBuffer"]
        BaseCpuDataBuffer["BaseCpuDataBuffer"]
        BaseCudaDataBuffer["BaseCudaDataBuffer"]
    end

    subgraph "OpContext_System" ["Operation Context System"]
        OpContext["OpContext (interface)"]
        BaseOpContext["BaseOpContext"]
        CpuOpContext["CpuOpContext"]
        CudaOpContext["CudaOpContext"]
    end

    subgraph "Native_Bridge" ["Native Bridge"]
        OpaqueDataBuffer["OpaqueDataBuffer"]
        OpaqueContext["OpaqueContext"]
        NativeOps["NativeOps"]
    end

    Nd4j --> ServiceLoader
    ServiceLoader --> Nd4jBackend
    Nd4jBackend --> CpuNd4jBackend
    Nd4jBackend --> CudaNd4jBackend

    DataBuffer --> BaseDataBuffer
    BaseDataBuffer --> BaseCpuDataBuffer
    BaseDataBuffer --> BaseCudaDataBuffer

    OpContext --> BaseOpContext
    BaseOpContext --> CpuOpContext
    BaseOpContext --> CudaOpContext

    BaseCpuDataBuffer --> OpaqueDataBuffer
    BaseCudaDataBuffer --> OpaqueDataBuffer
    CpuOpContext --> OpaqueContext
    CudaOpContext --> OpaqueContext
    
    OpaqueDataBuffer --> NativeOps
    OpaqueContext --> NativeOps
```

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java:51-100]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:42-80]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java:75-135]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:43-56]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaOpContext.java:50-62]()

### Backend Architecture

```mermaid
graph TD
    subgraph "ND4J API Layer"
        NDArrayFactory["NDArrayFactory"]
        Nd4j["Nd4j Factory"]
        OpExecutioner["OpExecutioner"]
    end

    subgraph "Backend Selection"
        Nd4j --> Nd4jBackend["Nd4jBackend (Abstract)"]
        Nd4jBackend --> CPUBackend["CPU Backend"]
        Nd4jBackend --> CUDABackend["CUDA Backend"]
    end

    subgraph "Hardware-Specific Implementation"
        CPUBackend --> CpuDataBuffer["BaseCpuDataBuffer"]
        CPUBackend --> CpuOpContext["CpuOpContext"]
        CUDABackend --> CudaDataBuffer["BaseCudaDataBuffer"]
        CUDABackend --> CudaOpContext["CudaOpContext"]
    end

    subgraph "Native Bridge"
        CpuDataBuffer --> OpaqueDataBuffer["OpaqueDataBuffer"]
        CudaDataBuffer --> OpaqueDataBuffer
        CpuOpContext --> NativeOps["NativeOps"]
        CudaOpContext --> NativeOps
    end

    OpExecutioner --> DefaultOpExec["DefaultOpExecutioner"]
    DefaultOpExec --> CudaExec["CudaExecutioner"]
    DefaultOpExec --> NativeExec["NativeOpExecutioner"]
```

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4j.java:215-233]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Nd4jBackend.java:105-117]()

## CPU Backend

The CPU backend (`nd4j-native`) provides native execution using `BaseCpuDataBuffer` with BLAS library acceleration (OpenBLAS, MKL, ATLAS).

CPU Backend Implementation Details
```mermaid
classDiagram
    class BaseDataBuffer {
        +DataType type
        +long length
        +Pointer pointer
        +Indexer indexer
        +OpaqueDataBuffer ptrDataBuffer
        +Deallocator deallocator
        +AllocationMode allocationMode
    }
    
    class BaseCpuDataBuffer {
        +static long BASE_CPU_DATA_BUFFER_OFFSET
        +Pointer addressPointer
        +long instanceId
        +CpuDeallocator deallocator()
        +long getUniqueId()
        +int targetDevice()
        +void pointerIndexerByCurrentType(DataType)
    }
    
    class CpuOpContext {
        +static long BASE_CPU_OP_CONTEXT_OFFSET
        +OpaqueContext context
        +NativeOps nativeOps
        +long deallocationId
        +void transferTArgs()
        +void transferIArgs()
        +void transferBArgs()
        +void transferDArgs()
    }
    
    class CpuDeallocator {
        +BaseCpuDataBuffer buffer
        +deallocate()
    }
    
    BaseDataBuffer <|-- BaseCpuDataBuffer
    BaseCpuDataBuffer --> CpuDeallocator
    CpuOpContext --> CpuOpContextDeallocator
```

### CPU Memory Management

The CPU backend uses `PagedPointer` for memory allocation and direct indexer access:

```java
// BaseCpuDataBuffer memory allocation pattern
ptrDataBuffer = OpaqueDataBuffer.allocateDataBuffer(length, dataType(), false);
pointer = new PagedPointer(ptrDataBuffer.primaryBuffer(), length).asDoublePointer();
indexer = DoubleIndexer.create((DoublePointer) pointer);
```

Key CPU backend components:
- **`BASE_CPU_DATA_BUFFER_OFFSET`** - Unique ID generation base for CPU buffers
- **`CpuDeallocator`** - Handles native memory cleanup via `DeallocatorService`
- **`targetDevice()`** - Always returns 0 for CPU (single-device abstraction)

Sources:
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:42-80]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:99-153]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:43-62]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:296-342]()

## CUDA Backend

The CUDA backend (`nd4j-cuda`) provides GPU acceleration through `BaseCudaDataBuffer`, `AtomicAllocator`, and CUDA stream management.

CUDA Memory Architecture and Management
```mermaid
graph TD
    subgraph "CUDA_Memory_Layer" ["CUDA Memory Management Layer"]
        BaseCudaDataBuffer["BaseCudaDataBuffer"]
        AllocationPoint["AllocationPoint"]
        AtomicAllocator["AtomicAllocator"]
        CudaZeroHandler["CudaZeroHandler"]
    end

    subgraph "Memory_Tracking" ["Memory State Tracking"]
        AllocationStatus["AllocationStatus<br/>(HOST/DEVICE/CONSTANT)"]
        MemoryWorkspace["MemoryWorkspace"]
        DeallocatorService["DeallocatorService"]
    end

    subgraph "CUDA_Execution" ["CUDA Execution Context"]
        CudaOpContext["CudaOpContext"]
        CudaContext["CudaContext"]
        cudaStream_t["cudaStream_t"]
        FlowController["FlowController"]
    end

    subgraph "Native_Interface" ["Native CUDA Interface"]
        OpaqueDataBuffer["OpaqueDataBuffer"]
        NativeOps["NativeOps (Device)"]
        CudaPointer["CudaPointer"]
    end

    BaseCudaDataBuffer --> AllocationPoint
    AllocationPoint --> AtomicAllocator
    AtomicAllocator --> CudaZeroHandler
    AllocationPoint --> AllocationStatus
    
    CudaOpContext --> CudaContext
    CudaContext --> cudaStream_t
    CudaOpContext --> FlowController
    
    BaseCudaDataBuffer --> OpaqueDataBuffer
    AtomicAllocator --> NativeOps
    CudaZeroHandler --> CudaPointer
    
    DeallocatorService --> BaseCudaDataBuffer
    MemoryWorkspace --> BaseCudaDataBuffer
```

### CUDA Memory Management Implementation

The CUDA backend implements sophisticated memory management through several key classes:

**`AtomicAllocator`** - Singleton memory manager handling host/device transfers:
```java
// Core allocation tracking
private Map<Long, AllocationPoint> allocationsMap = new ConcurrentHashMap<>();
// Device-specific memory tracking  
private final List<ConcurrentHashMap<Long, Long>> deviceAllocations = new ArrayList<>();
```

**`AllocationPoint`** - Tracks individual buffer allocations with state management:
- `AllocationStatus` enum (HOST, DEVICE, CONSTANT, DEALLOCATED)
- Host and device pointer tracking
- Memory workspace association
- Tick-based synchronization state

**`CudaZeroHandler`** - Implements `MemoryHandler` interface for CUDA memory operations:
- Unified Memory Architecture support
- Zero-copy pinned memory management
- Asynchronous memory transfers via `cudaMemcpyAsync`

### CUDA Stream and Context Management

```mermaid
flowchart LR
    subgraph "Stream_Management" ["CUDA Stream Management"]
        CudaOpContext["CudaOpContext"]
        specialStream["context.getSpecialStream()"]
        oldStream["context.getOldStream()"]
        cudaSync["context.syncOldStream()"]
    end
    
    subgraph "Memory_Operations" ["Memory Operations"]
        memcpyAsync["NativeOps.memcpyAsync()"]
        memsetAsync["NativeOps.memsetAsync()"]
        deviceSync["Device Synchronization"]
    end
    
    CudaOpContext --> specialStream
    CudaOpContext --> oldStream
    specialStream --> memcpyAsync
    oldStream --> memsetAsync
    memcpyAsync --> deviceSync
    cudaSync --> deviceSync
```

Key CUDA backend optimizations:
- **`BASE_CUDA_DATA_BUFFER_OFFSET`** and **`BASE_CUDA_OP_CONTEXT_OFFSET`** for unique ID generation
- **Stream-based execution** with `cudaStream_t` for concurrent operations
- **Lazy host pointer allocation** via `lazyAllocateHostPointer()`
- **Performance tracking** through `PerformanceTracker` for memory transfer profiling

Sources:
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java:75-93]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java:83-130]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java:80-149]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaOpContext.java:50-62]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java:288-350]()

## Memory Management and Deallocation

ND4J implements comprehensive native memory management through the `DeallocatorService` and backend-specific deallocators, necessary because Java GC doesn't handle native memory.

Memory Deallocation Architecture
```mermaid
flowchart TD
    subgraph "Buffer_Creation" ["Buffer Creation and Registration"]
        createBuffer["DataBuffer Creation"]
        pickObject["DeallocatorService.pickObject()"]
        registerRef["DeallocatableReference creation"]
        referenceMap["referenceMap.put(uniqueId, reference)"]
    end
    
    subgraph "GC_Process" ["Garbage Collection Process"]
        javaGC["Java GC runs"]
        queueRef["Reference → ReferenceQueue"]
        deallocThread["DeallocatorServiceThread"]
        processBatch["Process reference batch"]
    end
    
    subgraph "Deallocation_Types" ["Backend-Specific Deallocation"]
        cpuDealloc["CpuDeallocator"]
        cudaDealloc["CudaDeallocator"]
        customListener["CustomDeallocatorListener"]
    end
    
    subgraph "Memory_Release" ["Native Memory Release"]
        releaseNative["Release Native Pointers"]
        removeMapping["Remove from allocationsMap"]
        updateCounters["Update allocation counters"]
    end
    
    createBuffer --> pickObject
    pickObject --> registerRef
    registerRef --> referenceMap
    
    javaGC --> queueRef
    queueRef --> deallocThread
    deallocThread --> processBatch
    processBatch --> cpuDealloc
    processBatch --> cudaDealloc
    processBatch --> customListener
    
    cpuDealloc --> releaseNative
    cudaDealloc --> releaseNative
    releaseNative --> removeMapping
    removeMapping --> updateCounters
```

### DeallocatorService Implementation Details

The `DeallocatorService` manages multiple deallocator threads and device-specific reference queues:

```java
// Thread and queue management
private Thread[] deallocatorThreads;
private ReferenceQueue<Deallocatable>[] queues;

// Memory tracking maps  
private Map<Long,DeallocatableReference> referenceMap = Collections.synchronizedMap(new WeakHashMap<>());
private Counter<String> allocated = new Counter<>();
private Counter<String> deallocated = new Counter<>();
```

**Configuration Controls:**
- **`NO_ARRAY_GC`** - Disables automatic deallocation (`"org.nd4j.noarraygc"`)
- **`DEALLOCATOR_SERVICE_GC_THREADS`** - Number of deallocator threads (`"org.nd4j.deallocator.threads"`)

**Device Affinity:** Each deallocator thread is assigned to a specific device ID to maintain CUDA context affinity:
```java
int deviceId = e % numDevices;
deallocatorThreads[e] = new DeallocatorServiceThread(queues[e], e, deviceId);
```

### Backend-Specific Memory Cleanup

**CPU Backend Deallocation:**
- Uses `CpuDeallocator` for `BaseCpuDataBuffer` cleanup
- Direct pointer deallocation via `OpaqueDataBuffer`

**CUDA Backend Deallocation:**  
- Uses `CudaDeallocator` for `BaseCudaDataBuffer` cleanup
- Manages both host and device memory via `AllocationPoint`
- Handles device context switching for proper cleanup

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java:72-164]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java:240-317]()
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:35-36]()
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:258-260]()

## Operation Context System

The OpContext system provides a unified interface for executing operations on different backends. It manages input/output arrays and operation parameters, allowing for efficient execution.

```mermaid
classDiagram
    class OpContext {
        +void setInputArray(int index, INDArray array)
        +void setOutputArray(int index, INDArray array)
        +void setIArguments(long... args)
        +void setTArguments(double... args)
        +void setBArguments(boolean... args)
        +OpaqueContext contextPointer()
    }
    
    class BaseOpContext {
        +Map~Integer,INDArray~ fastpath_in
        +Map~Integer,INDArray~ fastpath_out
        +List~Long~ fastpath_i
        +List~Double~ fastpath_t
        +List~Boolean~ fastpath_b
    }
    
    class CpuOpContext {
        +OpaqueContext context
        +NativeOps nativeOps
    }
    
    class CudaOpContext {
        +OpaqueContext context
        +NativeOps nativeOps
        +void setCudaStream(cudaStream_t stream)
    }
    
    OpContext <|-- BaseOpContext
    BaseOpContext <|-- CpuOpContext
    BaseOpContext <|-- CudaOpContext
```

The `OpaqueContext` is a native context pointer that bridges the Java code with the native implementation. It allows for efficient execution of operations without unnecessary data copies.

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/OpContext.java:31-37]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOpContext.java:38-51]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:43-47]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaOpContext.java:50-56]()

## Memory Management

Memory management is a crucial aspect of the backend system, especially for GPU acceleration. ND4J employs a sophisticated memory management system to handle both CPU and GPU memory efficiently.

### Data Buffers

The `DataBuffer` interface and its implementations are the core of memory management:

```mermaid
classDiagram
    class DataBuffer {
        +DataType dataType()
        +long length()
        +Pointer pointer()
        +Indexer indexer()
        +double getDouble(long i)
        +void put(long i, double value)
    }
    
    class BaseDataBuffer {
        +OpaqueDataBuffer ptrDataBuffer
        +Deallocator deallocator
        +AllocationMode allocationMode
    }
    
    class BaseCpuDataBuffer {
        +CpuDeallocator deallocator()
    }
    
    class BaseCudaDataBuffer {
        +CudaDeallocator deallocator()
    }
    
    DataBuffer <|-- BaseDataBuffer
    BaseDataBuffer <|-- BaseCpuDataBuffer
    BaseDataBuffer <|-- BaseCudaDataBuffer
```

## Configuration and System Properties

The backend system behavior is controlled through `ND4JSystemProperties` constants and environment variables:

### Core Backend Configuration

| Property | Constant | Description | Default |
|----------|----------|-------------|---------|
| `org.nd4j.noarraygc` | `NO_ARRAY_GC` | Disables `DeallocatorService` auto-deallocation | `false` |
| `org.nd4j.cpu.priority` | `BACKEND_PRIORITY_CPU` | CPU backend selection priority | Backend-specific |
| `org.nd4j.gpu.priority` | `BACKEND_PRIORITY_GPU` | GPU backend selection priority | Backend-specific |
| `org.nd4j.backend.dynamicbackend` | `DYNAMIC_LOAD_CLASSPATH_PROPERTY` | Dynamic JAR loading paths | Empty |

### Memory Management Configuration

| Property | Constant | Description | Default |
|----------|----------|-------------|---------|
| `org.nd4j.deallocator.threads` | `DEALLOCATOR_SERVICE_GC_THREADS` | Number of deallocator threads | `"1"` |
| `org.bytedeco.javacpp.maxbytes` | `JAVACPP_MEMORY_MAX_BYTES` | Max off-heap memory | `2x Java XMX` |
| `org.bytedeco.javacpp.maxphysicalbytes` | `JAVACPP_MEMORY_MAX_PHYSICAL_BYTES` | Max total memory (on+off heap) | Unlimited |

### Debugging and Profiling

| Property | Constant | Description | Default |
|----------|----------|-------------|---------|
| `org.nd4j.log.initialization` | `LOG_INITIALIZATION` | Backend initialization logging | `true` |
| `org.nd4j.databuffer.tostring.maxelements` | `DATABUFFER_TO_STRING_MAX_ELEMENTS` | Max elements in `DataBuffer.toString()` | `1000` |
| `org.nd4j.linalg.profiler.eventlogger.enabled` | `EVENT_LOGGER_ENABLED` | Enable allocation/deallocation tracking | `false` |

### BLAS Library Configuration (CPU Backend)

| Property | Constant | Description |
|----------|----------|-------------|
| `org.bytedeco.openblas.load` | `ND4J_CPU_LOAD_OPENBLAS` | Force specific BLAS library |
| `org.bytedeco.openblas_nolapack.load` | `ND4J_CPU_LOAD_OPENBLAS_NOLAPACK` | BLAS without LAPACK |

Configuration access patterns:
```java
// Reading system properties with defaults
String s = System.getProperty(ND4JSystemProperties.DATABUFFER_TO_STRING_MAX_ELEMENTS);
int maxElements = s != null ? Integer.parseInt(s) : 1000;

// Boolean property checks
boolean noGC = Boolean.parseBoolean(System.getProperty(ND4JSystemProperties.NO_ARRAY_GC, "false"));
```

Sources:
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:35-44]()
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:265-277]()
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:117-135]()
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:109-123]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java:58-70]()

## Native Bridge: OpaqueDataBuffer and OpaqueContext

The bridge between Java and native code is facilitated by two key classes:

1. **OpaqueDataBuffer** - Represents a native memory buffer for array data
2. **OpaqueContext** - Represents a native execution context for operations

These opaque pointers allow ND4J to efficiently interact with native code without excessive JNI overhead.

```mermaid
flowchart LR
    subgraph "Java Layer"
        jBuffer["DataBuffer"]
        jContext["OpContext"]
    end
    
    subgraph "JNI Bridge"
        oBuffer["OpaqueDataBuffer"]
        oContext["OpaqueContext"]
    end
    
    subgraph "Native Layer"
        nBuffer["Native Memory Buffer"]
        nContext["Native Execution Context"]
    end
    
    jBuffer --> oBuffer
    oBuffer --> nBuffer
    
    jContext --> oContext
    oContext --> nContext
```

The `OpaqueDataBuffer` class provides methods for allocating, deallocating, and managing native memory buffers. It serves as a link between Java objects and native memory.

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java:33-49]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java:84-119]()

## Configuration and Environment

Each backend provides an `Environment` implementation that gives access to configuration options and environment information.

```mermaid
classDiagram
    class Environment {
        +boolean isEnableBlas()
        +boolean isLogNDArrayEvents()
        +boolean isFuncTracePrintAllocate()
        +boolean isWorkspaceTrackOpenClose()
    }
    
    class CpuEnvironment {
        +boolean isAllowsOrder()
        +boolean isCpuArch()
    }
    
    class CudaEnvironment {
        +int getNumberOfDevices()
        +int getCurrentDeviceId()
        +CudaDeviceProperties getDeviceProperties()
    }
    
    Environment <|-- CpuEnvironment
    Environment <|-- CudaEnvironment
```

The environment provides information about:
- Hardware capabilities (CPU architecture, GPU devices)
- Configuration settings (BLAS enablement, logging)
- Debugging options (function tracing, allocation tracking)

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/Environment.java:33-87]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/src/main/java/org/nd4j/linalg/cpu/nativecpu/CpuEnvironment.java:25-52]()

## Profiling and Event Logging

The backend system provides comprehensive profiling through `EventLogger` and `LogEvent` classes for tracking memory allocations, deallocations, and operation execution.

Event Logging System Architecture
```mermaid
classDiagram
    class LogEvent {
        +DataType dataType
        +EventType eventType
        +ObjectAllocationType objectAllocationType
        +String threadName
        +long eventTimeMs
        +String associatedWorkspace
        +long bytes
        +boolean attached
        +boolean isConstant
        +long objectId
        +long opContextId
        +RunTimeMemory runTimeMemory
        +WorkspaceInfo workspaceInfo
        +static eventFromLine(String line)
    }
    
    class EventLogger {
        +boolean isEnabled()
        +void log(LogEvent event)
        +void setEventTypesToLog(List~EventType~ types)
        +void setAllocationTypesToLog(List~ObjectAllocationType~ types)
        +void setLogStream(PrintStream stream)
    }
    
    class EventType {
        <<enumeration>>
        ALLOCATION
        DEALLOCATION
        WORKSPACE_OPEN
        WORKSPACE_CLOSE
    }
    
    class ObjectAllocationType {
        <<enumeration>>
        DATA_BUFFER
        OP_CONTEXT
        WORKSPACE
    }
    
    class RunTimeMemory {
        +long runtimeFreeMemory
        +long javacppAvailablePhysicalBytes
        +long javaCppMaxPhysicalBytes
        +long javacppMaxBytes
        +long runtimeMaxMemory
    }
    
    class WorkspaceInfo {
        +long allocatedMemory
        +long externalBytes
        +long pinnedBytes
        +long spilledBytes
    }
    
    EventLogger --> LogEvent
    LogEvent --> EventType
    LogEvent --> ObjectAllocationType
    LogEvent --> RunTimeMemory
    LogEvent --> WorkspaceInfo
```

### Event Logging Configuration

Enable event logging through system properties:
```java
// Enable event logger
System.setProperty(ND4JSystemProperties.EVENT_LOGGER_ENABLED, "true");

// Configure logging output
EventLogger.getInstance().setLogStream(new PrintStream(new FileOutputStream("memory-events.log")));
EventLogger.getInstance().setEventTypesToLog(Arrays.asList(EventType.ALLOCATION, EventType.DEALLOCATION));
EventLogger.getInstance().setAllocationTypesToLog(Arrays.asList(ObjectAllocationType.DATA_BUFFER));
```

### Event Data Structure

Each `LogEvent` captures comprehensive allocation context:
- **Memory metrics:** `bytes`, `runtimeFreeMemory`, `javacppMaxBytes`
- **Object identification:** `objectId`, `dataType`, `objectAllocationType`
- **Execution context:** `threadName`, `associatedWorkspace`, `opContextId`
- **Buffer properties:** `attached`, `isConstant`

The event logger outputs CSV format for analysis:
```
eventTimeMs,eventType,objectAllocationType,workspace,thread,dataType,bytes,attached,constant,objectId,allocatedMem,externalBytes,pinnedBytes,spilledBytes,freeMem,availPhysical,maxPhysical,maxBytes,maxRuntime
```

### Memory Leak Detection

Event logging enables memory leak detection by tracking allocation/deallocation pairs and identifying objects that are allocated but never deallocated.

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/profiler/data/eventlogger/LogEvent.java:44-99]()
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/UnifiedProfilerTests.java:61-67]()
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:232-240]()

## Profiling and Debugging

The backend system includes profiling and debugging capabilities through the `EventLogger` and related classes. These allow tracking of memory allocations, deallocations, and operation execution.

```mermaid
classDiagram
    class LogEvent {
        +EventType eventType
        +ObjectAllocationType objectAllocationType
        +long eventTimeMs
        +long bytes
        +boolean isConstant
        +long objectId
    }
    
    class EventLogger {
        +boolean isEnabled()
        +void log(LogEvent event)
        +void setEventTypesToLog(List~EventType~ types)
    }
    
    class EventType {
        <<enumeration>>
        ALLOCATION
        DEALLOCATION
        WORKSPACE_OPEN
        WORKSPACE_CLOSE
    }
    
    class ObjectAllocationType {
        <<enumeration>>
        DATA_BUFFER
        OP_CONTEXT
        WORKSPACE
    }
    
    EventLogger --> LogEvent
    LogEvent --> EventType
    LogEvent --> ObjectAllocationType
```

Enabling profiling can help identify memory leaks, track resource usage, and understand performance bottlenecks in your application.

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/profiler/data/eventlogger/LogEvent.java:44-59]()
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/UnifiedProfilerTests.java:66-67]()

## Conclusion

The backend system in ND4J provides a flexible and efficient way to utilize different hardware architectures while maintaining a consistent API. The abstraction layers ensure that application code doesn't need to change when moving between different hardware platforms.

Understanding the backend architecture is essential for optimizing performance and resource usage in DeepLearning4J applications, especially when dealing with large models or datasets that might benefit from hardware acceleration.

---

# Page: CPU Backend

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOpContext.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOpContext.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/OpContext.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/OpContext.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/profiler/data/eventlogger/LogEvent.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/profiler/data/eventlogger/LogEvent.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaOpContext.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/ops/executioner/CudaOpContext.java)
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java](nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/UnifiedProfilerTests.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/UnifiedProfilerTests.java)

</details>



## Purpose and Scope

This document describes the CPU Backend in DeepLearning4J, which provides execution capabilities for neural network operations on CPU hardware. The CPU backend is the default computational engine used when no specialized hardware like GPUs is available or specified. It implements native operations, memory management, and execution contexts specifically optimized for CPU computation.

For information about GPU acceleration, see [CUDA Backend](#5.2).

## Architecture Overview

The CPU Backend provides the foundational execution layer for neural network operations on CPU hardware. It bridges Java code with native C++ implementations through JNI (Java Native Interface) to optimize performance while maintaining the ease of use of the Java programming language.

### CPU Backend Architecture

```mermaid
graph TD
    subgraph "Java API Layer"
        BaseDataBuffer["BaseDataBuffer"] --> BaseCpuDataBuffer["BaseCpuDataBuffer"]
        BaseOpContext["BaseOpContext"] --> CpuOpContext["CpuOpContext"]
        BaseCpuDataBuffer --> Deallocatable["Deallocatable"]
        CpuOpContext --> Deallocatable
    end

    subgraph "Memory Management"
        DeallocatorService["DeallocatorService"] --> DeallocatorServiceThread["DeallocatorServiceThread[]"]
        DeallocatorServiceThread --> ReferenceQueue["ReferenceQueue&lt;Deallocatable&gt;"]
        Deallocatable --> DeallocatableReference["DeallocatableReference"]
        DeallocatableReference --> ReferenceQueue
    end

    subgraph "Native Integration"
        BaseCpuDataBuffer --> OpaqueDataBuffer["OpaqueDataBuffer"]
        CpuOpContext --> OpaqueContext["OpaqueContext"]
        OpaqueDataBuffer --> NativeOps["NativeOps"]
        OpaqueContext --> NativeOps
        NativeOps --> LibND4J["libnd4j (C++)"]
    end

    subgraph "Data Access"
        BaseCpuDataBuffer --> Indexer["Indexer (FloatIndexer, DoubleIndexer, etc.)"]
        BaseCpuDataBuffer --> Pointer["Pointer (memory address)"]
    end
```

Sources:
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java]()

## Memory Management

The CPU Backend handles memory allocation and deallocation for NDArrays and their operations. It uses a combination of on-heap Java memory and off-heap native memory to optimize performance while providing automatic memory management.

### Memory Management Architecture

```mermaid
graph TD
    subgraph "Data Buffer Hierarchy"
        BaseDataBuffer["BaseDataBuffer\n(abstract)"] --> BaseCpuDataBuffer["BaseCpuDataBuffer\n(extends BaseDataBuffer)"]
        BaseCpuDataBuffer --> OpaqueDataBuffer["OpaqueDataBuffer\n(native buffer pointer)"]
        BaseCpuDataBuffer --> Indexer["Indexer implementations"]
        Indexer --> FloatIndexer["FloatIndexer"]
        Indexer --> DoubleIndexer["DoubleIndexer"] 
        Indexer --> IntIndexer["IntIndexer"]
        Indexer --> BooleanIndexer["BooleanIndexer"]
    end

    subgraph "Deallocation System"
        BaseCpuDataBuffer --> Deallocatable["Deallocatable interface"]
        Deallocatable --> DeallocatorService["DeallocatorService"]
        DeallocatorService --> DeallocatorServiceThread["DeallocatorServiceThread[numThreads]"]
        DeallocatorServiceThread --> ReferenceQueue["ReferenceQueue&lt;Deallocatable&gt;[numThreads]"]
        ReferenceQueue --> DeallocatableReference["DeallocatableReference"]
    end

    subgraph "Native Memory Management"
        OpaqueDataBuffer --> allocateDataBuffer["NativeOps.allocateDataBuffer()"]
        OpaqueDataBuffer --> primaryBuffer["primaryBuffer() -> Pointer"]
        OpaqueDataBuffer --> closeBuffer["closeBuffer() -> deallocation"]
        allocateDataBuffer --> LibND4J["libnd4j memory allocation"]
        closeBuffer --> LibND4J
    end
```

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/buffer/BaseDataBuffer.java:51-52]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:42-47]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java:240-252]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java:84-119]()

### DeallocatorService Implementation

The `DeallocatorService` manages automatic cleanup of native memory when Java objects become unreachable. It uses a multi-threaded approach with reference queues to track `Deallocatable` objects.

#### DeallocatorService Architecture

```mermaid
graph TD
    subgraph "DeallocatorService Components"
        DeallocatorService["DeallocatorService"] --> deallocatorThreads["Thread[] deallocatorThreads"]
        DeallocatorService --> queues["ReferenceQueue&lt;Deallocatable&gt;[] queues"]
        DeallocatorService --> referenceMap["Map&lt;Long,DeallocatableReference&gt; referenceMap"]
        DeallocatorService --> deviceMap["List&lt;List&lt;ReferenceQueue&gt;&gt; deviceMap"]
    end
    
    subgraph "Thread Management"
        deallocatorThreads --> DeallocatorServiceThread["DeallocatorServiceThread"]
        DeallocatorServiceThread --> AffinityManager["Nd4j.getAffinityManager().unsafeSetDevice()"]
        DeallocatorServiceThread --> queue_remove["queue.remove() blocking call"]
        queue_remove --> deallocate["reference.deallocate()"]
    end
    
    subgraph "Object Registration"
        pickObject["pickObject(Deallocatable)"] --> DeallocatableReference["new DeallocatableReference()"]
        DeallocatableReference --> RandomQueue["RandomUtils.nextInt(0, numThreads)"]
        RandomQueue --> queues
    end
```

Key implementation details:
- **Multi-threaded design**: Configurable number of threads (default: 1) via `org.nd4j.deallocator.threads`  
- **Device affinity**: Each thread is bound to a specific device ID for NUMA/multi-device support
- **Reference tracking**: Uses `WeakHashMap` for memory-efficient reference storage
- **Blocking cleanup**: Threads block on `ReferenceQueue.remove()` until objects are ready for cleanup

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java:134-164]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java:224-237]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java:240-317]()
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:260]()

```mermaid
sequenceDiagram
    participant A as "Java Object (DataBuffer)"
    participant D as "DeallocatorService"
    participant N as "Native Memory"
    
    A->>D: "Register for deallocation tracking"
    Note over A,D: Object gets unique ID for tracking
    A->>N: "Allocate native memory"
    
    Note over A: Object becomes unreachable
    Note over A: JVM Garbage Collection
    
    D->>A: "Detect through ReferenceQueue"
    D->>N: "Deallocate native memory"
```

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/memory/deallocation/DeallocatorService.java]()
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java]()

### System Properties for Memory Management

The CPU backend's memory behavior can be customized using system properties:

| Property | Description | Default |
|----------|-------------|---------|
| `org.nd4j.noarraygc` | Disable automatic garbage collection for native arrays | false |
| `org.bytedeco.javacpp.maxbytes` | Maximum off-heap memory that can be used | 2x Java XMX |
| `org.bytedeco.javacpp.maxphysicalbytes` | Maximum total memory (off-heap + on-heap) | System dependent |
| `org.nd4j.deallocator.threads` | Number of threads for the deallocator service | 1 |

Sources:
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java]()

## Data Buffers

The `BaseCpuDataBuffer` class is the CPU-specific implementation of `BaseDataBuffer`, providing data storage for NDArrays on CPU.

### Data Buffer Types and Indexers

Each data buffer type uses a specific indexer to efficiently access the underlying data:

| Data Type | Indexer Type | Byte Size |
|-----------|--------------|-----------|
| FLOAT | FloatIndexer | 4 |
| DOUBLE | DoubleIndexer | 8 |
| INT | IntIndexer | 4 |
| LONG | LongIndexer | 8 |
| BOOL | BooleanIndexer | 1 |
| BYTE | ByteIndexer | 1 |
| SHORT | ShortIndexer | 2 |
| HALF | HalfIndexer | 2 |
| BFLOAT16 | Bfloat16Indexer | 2 |
| UINT16 | UShortIndexer | 2 |
| UINT32 | UIntIndexer | 4 |
| UINT64 | ULongIndexer | 8 |

### BaseCpuDataBuffer Constructor Patterns

The `BaseCpuDataBuffer` provides multiple construction patterns based on different initialization needs:

```mermaid
graph TD
    subgraph "BaseCpuDataBuffer Constructors"
        LengthOnly["BaseCpuDataBuffer(long length)"] --> initTypeAndSize["initTypeAndSize()"]
        LengthInit["BaseCpuDataBuffer(long length, boolean initialize)"] --> initTypeAndSize
        LengthSize["BaseCpuDataBuffer(long length, int elementSize)"] --> initTypeAndSize
        ByteBuffer["BaseCpuDataBuffer(ByteBuffer buffer, DataType dtype, long length)"] --> initTypeAndSize
        WorkspaceConstructor["BaseCpuDataBuffer(long length, boolean initialize, MemoryWorkspace workspace)"] --> WorkspaceAlloc["workspace.alloc()"]
    end
    
    subgraph "Initialization Process"
        initTypeAndSize --> allocateDataBuffer["OpaqueDataBuffer.allocateDataBuffer()"]
        allocateDataBuffer --> createPointer["PagedPointer(primaryBuffer, length)"]
        createPointer --> createIndexer["Create type-specific indexer"]
        createIndexer --> registerDeallocation["Nd4j.getDeallocatorService().pickObject(this)"]
        
        WorkspaceAlloc --> WorkspacePointer["Direct workspace pointer"]
        WorkspacePointer --> WorkspaceIndexer["Create workspace indexer"]
    end
```

Sources:
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:87-153]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:254-369]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:475-568]()

### Creating Data Buffers

`BaseCpuDataBuffer` offers several constructors for different initialization scenarios:

1. From length only
2. From an existing array (float[], double[], int[], etc.)
3. From a ByteBuffer
4. Within a MemoryWorkspace

Each buffer contains a pointer to the native memory and an indexer for type-specific access.

Sources:
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/buffer/BaseCpuDataBuffer.java:250-565]()

## Operation Context

The CPU Backend uses `CpuOpContext` to manage the execution of operations. This context holds input/output arrays, parameters, and other execution details.

### CpuOpContext Class Hierarchy

```mermaid
classDiagram
    class OpContext {
        <<interface>>
        +setInputArrays(INDArray[])
        +setOutputArrays(INDArray[])
        +setIArguments(long[])
        +setTArguments(double[])
        +setBArguments(boolean[])
        +setDArguments(DataType[])
        +contextPointer() OpaqueContext
        +numIntermediateResults() int
        +addIntermediateResult(INDArray)
        +getIntermediateResult(int) INDArray
    }
    
    class BaseOpContext {
        #Map~Integer,INDArray~ fastpath_in
        #Map~Integer,INDArray~ fastpath_out
        #List~Double~ fastpath_t
        #List~Boolean~ fastpath_b
        #List~Long~ fastpath_i
        #List~DataType~ fastpath_d
        #ExecutionMode executionMode
        +setArgsFrom(CustomOp)
        +purge()
    }
    
    class CpuOpContext {
        -NativeOps nativeOps
        -OpaqueContext context
        -long id
        -long deallocationId
        +BASE_CPU_OP_CONTEXT_OFFSET$ long
        +CpuOpContext()
        +close()
        +transferTArgs()
        +transferIArgs()
        +transferBArgs()
        +transferDArgs()
        +deallocator() Deallocator
        +getUniqueId() long
        +targetDevice() int
    }
    
    class Deallocatable {
        <<interface>>
        +getUniqueId() long
        +deallocator() Deallocator
        +targetDevice() int
    }
    
    OpContext <|-- BaseOpContext
    BaseOpContext <|-- CpuOpContext
    CpuOpContext ..|> Deallocatable
```

Sources:
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:43-343]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOpContext.java:38-360]()
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/OpContext.java:31-400]()

### CpuOpContext Lifecycle and Native Integration

The `CpuOpContext` manages operation execution through a well-defined lifecycle that coordinates Java-side argument management with native C++ execution.

#### Argument Transfer Methods

```mermaid
graph TD
    subgraph "Java-side Storage"
        fastpath_i["List&lt;Long&gt; fastpath_i"] --> transferIArgs["transferIArgs()"]
        fastpath_t["List&lt;Double&gt; fastpath_t"] --> transferTArgs["transferTArgs()"]
        fastpath_b["List&lt;Boolean&gt; fastpath_b"] --> transferBArgs["transferBArgs()"]
        fastpath_d["List&lt;DataType&gt; fastpath_d"] --> transferDArgs["transferDArgs()"]
    end
    
    subgraph "Native Context Updates"
        transferIArgs --> setGraphContextIArguments["nativeOps.setGraphContextIArguments(context, LongPointer, size)"]
        transferTArgs --> setGraphContextTArguments["nativeOps.setGraphContextTArguments(context, DoublePointer, size)"]
        transferBArgs --> setGraphContextBArguments["nativeOps.setGraphContextBArguments(context, BooleanPointer, size)"]
        transferDArgs --> setGraphContextDArguments["nativeOps.setGraphContextDArguments(context, IntPointer, size)"]
    end
    
    subgraph "Execution Flow"
        setGraphContextIArguments --> ExecuteOp["Native Operation Execution"]
        setGraphContextTArguments --> ExecuteOp
        setGraphContextBArguments --> ExecuteOp
        setGraphContextDArguments --> ExecuteOp
    end
```

#### Memory Management Integration

```mermaid
sequenceDiagram
    participant J as "Java Code"
    participant C as "CpuOpContext"
    participant N as "NativeOps"
    participant D as "DeallocatorService"
    
    J->>C: "new CpuOpContext()"
    C->>N: "createGraphContext(1)"
    C->>D: "pickObject(this) -> deallocationId"
    
    J->>C: "setInputArrays(List&lt;INDArray&gt;)"
    C->>C: "Store in fastpath_in Map"
    C->>N: "setGraphContextInputArraysArr(context, arrays)"
    
    J->>C: "setIArguments(long...)"
    C->>C: "Store in fastpath_i List"
    C->>C: "transferIArgs()"
    C->>N: "setGraphContextIArguments(context, LongPointer, length)"
    
    J->>C: "Execute operation via OpExecutioner"
    N->>C: "Return results"
    
    J->>C: "close() or auto-close"
    C->>C: "purge() - clear fastpath collections"
    C->>N: "ctxPurge(context)"
    C->>D: "referenceMap.remove(deallocationId)"
```

Sources:
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:54-62]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:297-342]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:276-279]()

### Native Integration

The CPU Backend communicates with native code through JNI, passing data and parameters between Java and C++:

1. `OpaqueDataBuffer` - Native buffer representation
2. `OpaqueContext` - Native context representation
3. Native operations accessed through the `NativeOps` class

The JNI bridge allows the system to leverage optimized C++ implementation while maintaining a Java-friendly API.

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/nativeblas/OpaqueDataBuffer.java]()
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cpu-backend-common/src/main/java/org/nd4j/linalg/cpu/nativecpu/ops/CpuOpContext.java:44-46]()

## Event Logging and Profiling

The CPU Backend supports event logging for tracking memory allocations, deallocations, and other significant events. This feature is particularly useful for debugging memory issues and performance analysis.

```mermaid
graph TD
    subgraph "Event Logging System"
        Logger["EventLogger"] --> Events["LogEvent"]
        Events --> Types["EventType\n(ALLOCATION, DEALLOCATION)"]
        Events --> ObjectTypes["ObjectAllocationType\n(DATA_BUFFER, OP_CONTEXT)"]
    end
    
    subgraph "Memory Management"
        CPUBackend["CPU Backend"] --> Logger
        DataBuffer["DataBuffer Operations"] --> Logger
        DeallocationEvent["Deallocation Events"] --> Logger
    end
```

Sources:
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/profiler/data/eventlogger/LogEvent.java]()
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/UnifiedProfilerTests.java]()
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:232-239]()

### System Properties for Event Logging

| Property | Description | Default |
|----------|-------------|---------|
| `org.nd4j.linalg.profiler.eventlogger.enabled` | Enable event logging | false |
| `org.nd4j.linalg.profiler.eventlogger.logdate` | Format log output as date instead of nanoseconds | false |

Sources:
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:232-239]()

## Backend Performance Considerations

The CPU Backend provides several optimizations for performance:

1. **Native code integration**: Using optimized C++ code for core operations
2. **Memory management**: Efficient handling of data through direct memory access
3. **BLAS Integration**: Integration with optimized BLAS libraries for linear algebra operations
4. **Indexers**: Type-specific indexers for efficient data access

### BLAS Integration Properties

| Property | Description |
|----------|-------------|
| `org.bytedeco.openblas.load` | Control which BLAS library is loaded (e.g., MKL) |
| `org.bytedeco.openblas_nolapack.load` | Similar to above but without LAPACK loading |

Sources:
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:117-123]()

## Backend Selection and Priority

The CPU backend can be selected explicitly or based on priority when multiple backends are available:

```mermaid
flowchart TD
    Start["Backend Selection"] --> Priority["Check Backend Priority"]
    Priority --> CPUCheck["Check CPU Backend\nAvailability"]
    Priority --> GPUCheck["Check GPU Backend\nAvailability"]
    CPUCheck --> CPUPriority["Check org.nd4j.cpu.priority"]
    GPUCheck --> GPUPriority["Check org.nd4j.gpu.priority"]
    CPUPriority --> Compare["Compare Priorities"]
    GPUPriority --> Compare
    Compare --> Select["Select Highest Priority\nAvailable Backend"]
    Select --> Load["Load Selected Backend"]
```

The CPU backend priority can be configured using the system property `org.nd4j.cpu.priority`.

Sources:
- [nd4j/nd4j-common/src/main/java/org/nd4j/common/config/ND4JSystemProperties.java:266-277]()

## Summary

The CPU Backend provides the foundational execution capabilities for DeepLearning4J on CPU hardware. It manages memory allocation, operation execution, and native code integration to deliver efficient numerical computation. By leveraging JNI and optimized C++ code, the CPU Backend balances the developer-friendly Java API with the performance of native code execution.

---

# Page: CUDA Backend

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/array/TadDescriptor.h](libnd4j/include/array/TadDescriptor.h)
- [libnd4j/include/array/impl/TadDescriptor.cpp](libnd4j/include/array/impl/TadDescriptor.cpp)
- [libnd4j/include/helpers/cuda/ConstantHelper.cu](libnd4j/include/helpers/cuda/ConstantHelper.cu)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/compression/CompressedDataBuffer.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/compression/CompressedDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/constant/ProtectedCudaConstantHandler.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/constant/ProtectedCudaConstantHandler.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/flow/impl/SynchronousFlowController.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/flow/impl/SynchronousFlowController.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/CudaLongDataBuffer.java](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/CudaLongDataBuffer.java)

</details>



The CUDA Backend provides GPU acceleration support for ND4J operations through NVIDIA CUDA technology. This document covers the CUDA-specific implementations of data buffers, memory management, allocation strategies, and synchronization mechanisms that enable efficient GPU computation in the DeepLearning4J ecosystem.

For information about the CPU backend implementation, see [CPU Backend](#5.1). For general backend architecture concepts, see [Backends and Hardware Acceleration](#5).

## Architecture Overview

The CUDA backend implements a sophisticated memory management system that handles data movement between host (CPU) and device (GPU) memory spaces, provides unified memory allocation, and manages execution contexts across multiple CUDA devices.

### CUDA Backend Architecture

```mermaid
graph TB
    subgraph "Java API Layer"
        NDArray["INDArray<br/>ND4J Arrays"]
        DataBufferAPI["DataBuffer API<br/>Abstract Interface"]
    end
    
    subgraph "CUDA Backend Implementation"
        BaseCudaDataBuffer["BaseCudaDataBuffer<br/>Base CUDA buffer implementation"]
        CudaLongDataBuffer["CudaLongDataBuffer<br/>CudaFloatDataBuffer<br/>etc."]
        AtomicAllocator["AtomicAllocator<br/>Memory allocation coordinator"]
        CudaZeroHandler["CudaZeroHandler<br/>Memory handler implementation"]
    end
    
    subgraph "Memory Management"
        AllocationPoint["AllocationPoint<br/>Memory tracking metadata"]
        FlowController["FlowController implementations<br/>SynchronousFlowController"]
        CudaContext["CudaContext<br/>CUDA execution context"]
    end
    
    subgraph "Native Layer"
        OpaqueDataBuffer["OpaqueDataBuffer<br/>Native memory handle"]
        NativeOps["NativeOps<br/>JNI bridge to libnd4j"]
        LibND4J["libnd4j CUDA kernels<br/>C++ implementation"]
    end
    
    subgraph "Constant Memory"
        ConstantHandler["ProtectedCudaConstantHandler<br/>Constant buffer management"]
        ConstantHelper["ConstantHelper<br/>Native constant memory"]
    end
    
    NDArray --> DataBufferAPI
    DataBufferAPI --> BaseCudaDataBuffer
    BaseCudaDataBuffer --> CudaLongDataBuffer
    BaseCudaDataBuffer --> AtomicAllocator
    AtomicAllocator --> CudaZeroHandler
    AtomicAllocator --> AllocationPoint
    CudaZeroHandler --> FlowController
    FlowController --> CudaContext
    BaseCudaDataBuffer --> OpaqueDataBuffer
    OpaqueDataBuffer --> NativeOps
    NativeOps --> LibND4J
    AtomicAllocator --> ConstantHandler
    ConstantHandler --> ConstantHelper
```

**Sources:** [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java:1-100](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java:80-130](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java:70-80]()

## Core Components

### Data Buffers

The CUDA backend implements data buffers that manage memory allocation and synchronization between host and device memory spaces.

#### BaseCudaDataBuffer

`BaseCudaDataBuffer` serves as the foundation for all CUDA data buffer implementations, providing core functionality for memory management and data type conversion.

Key responsibilities:
- Memory allocation through `AtomicAllocator`
- Host-device memory synchronization 
- Data type conversions and element access
- Integration with `AllocationPoint` for memory tracking

```mermaid
graph LR
    subgraph "BaseCudaDataBuffer Lifecycle"
        Init["initPointers()<br/>Memory allocation"]
        LazyAlloc["lazyAllocateHostPointer()<br/>On-demand host allocation"]
        DataCopy["copyDataFromSrc()<br/>Host to device transfer"]
        TypeConv["set() methods<br/>Data type conversions"]
        Sync["Synchronization<br/>via AllocationPoint"]
    end
    
    Init --> LazyAlloc
    LazyAlloc --> DataCopy
    DataCopy --> TypeConv
    TypeConv --> Sync
```

**Sources:** [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java:75-100](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java:358-376](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java:556-571]()

#### Data Type Implementations

Specialized buffer classes extend `BaseCudaDataBuffer` for specific data types:

- `CudaLongDataBuffer` - 64-bit integer data
- `CudaFloatDataBuffer` - 32-bit floating point data  
- `CudaDoubleDataBuffer` - 64-bit floating point data
- `CudaHalfDataBuffer` - 16-bit half precision data

**Sources:** [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/CudaLongDataBuffer.java:45-85]()

### Memory Management System

#### AtomicAllocator

The `AtomicAllocator` implements a singleton allocator that coordinates memory management across the CUDA backend.

Core functionality:
- Device context management through `getDeviceContext()`
- Memory allocation via `allocateMemory()` methods
- Pointer management for host and device memory
- Integration with `MemoryHandler` for memory operations

```mermaid
graph TD
    subgraph "AtomicAllocator Memory Flow"
        Request["Memory Request<br/>allocateMemory()"]
        DeviceCheck["Device Context<br/>getDeviceContext()"]
        Strategy["Allocation Strategy<br/>IMMEDIATE vs DELAYED"]
        HostAlloc["Host Allocation<br/>AllocationStatus.HOST"]
        DeviceAlloc["Device Allocation<br/>AllocationStatus.DEVICE"]
        TrackingPoint["AllocationPoint<br/>Memory tracking"]
    end
    
    Request --> DeviceCheck
    DeviceCheck --> Strategy
    Strategy --> HostAlloc
    Strategy --> DeviceAlloc
    HostAlloc --> TrackingPoint
    DeviceAlloc --> TrackingPoint
```

**Sources:** [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java:342-384](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java:156-160]()

#### CudaZeroHandler

The `CudaZeroHandler` implements the `MemoryHandler` interface to provide memory operations for the CUDA backend.

Key features:
- Unified Memory Architecture support
- Zero-copy pinned memory management
- Asynchronous memory transfers via `memcpyAsync()`
- Device memory tracking and allocation monitoring

Memory transfer operations:
- `memcpy()` - Synchronous memory copy between buffers
- `memcpyAsync()` - Asynchronous host-to-device transfers
- `memcpyDevice()` - Device-to-device memory transfers
- `memcpySpecial()` - Special transfers for shape info buffers

**Sources:** [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java:70-90](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java:288-350](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java:434-479]()

#### AllocationPoint

The `AllocationPoint` class tracks memory allocation metadata and synchronization state for data buffers.

Tracking information:
- Host and device pointer addresses
- Allocation status (HOST, DEVICE, CONSTANT)
- Memory access timestamps via `tickHostWrite()` and `tickDeviceWrite()`
- Device ID and memory size tracking

**Sources:** [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/linalg/jcublas/buffer/BaseCudaDataBuffer.java:77-78](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java:584-606]()

### Flow Control and Synchronization

#### SynchronousFlowController

The `SynchronousFlowController` manages execution synchronization and memory preparation for CUDA operations.

Key methods:
- `prepareAction()` - Prepares operands and results for CUDA operations
- `synchronizeToHost()` - Ensures host memory contains latest GPU data
- `synchronizeToDevice()` - Synchronizes data to GPU device
- `registerAction()` - Registers memory access patterns

**Sources:** [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/flow/impl/SynchronousFlowController.java:49-70](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/flow/impl/SynchronousFlowController.java:117-167]()

### Constant Memory Management

#### ProtectedCudaConstantHandler

The `ProtectedCudaConstantHandler` manages constant memory buffers for frequently accessed data like shape information and constant arrays.

Features:
- Per-device constant memory caching
- Automatic constant space relocation via `relocateConstantSpace()`
- Support for multiple data types (int, float, double, long)
- Memory purging and cache management

**Sources:** [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/constant/ProtectedCudaConstantHandler.java:48-70](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/constant/ProtectedCudaConstantHandler.java:108-132]()

#### Native Constant Memory

The native layer provides constant memory management through `ConstantHelper` with a fixed-size constant memory space.

```mermaid
graph LR
    subgraph "Constant Memory Architecture"
        JavaConstants["ProtectedCudaConstantHandler<br/>Java constant management"]
        NativeConstants["ConstantHelper<br/>Native constant memory"]
        DeviceConstant["deviceConstantMemory[CONSTANT_LIMIT]<br/>CUDA constant memory"]
        CacheMap["Per-device cache maps<br/>ArrayDescriptor -> DataBuffer"]
    end
    
    JavaConstants --> CacheMap
    JavaConstants --> NativeConstants
    NativeConstants --> DeviceConstant
```

**Sources:** [libnd4j/include/helpers/cuda/ConstantHelper.cu:34-46](), [libnd4j/include/helpers/cuda/ConstantHelper.cu:129-180]()

## Memory Models and Configuration

The CUDA backend supports two primary memory models configured through the `Configuration` class:

### Immediate Memory Model
- Allocates device memory immediately upon buffer creation
- Provides optimal performance for GPU-intensive workloads
- Higher memory usage but lower latency

### Delayed Memory Model  
- Initially allocates only host memory
- Promotes to device memory on first GPU access
- Memory-efficient for mixed CPU/GPU workloads

Memory model selection impacts allocation behavior in `AtomicAllocator.allocateMemory()`:

**Sources:** [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java:347-355](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/flow/impl/SynchronousFlowController.java:232-245]()

## Device Synchronization

The CUDA backend handles synchronization between multiple devices and execution contexts through several mechanisms:

### Memory Transfer Operations

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| `memcpyAsync()` | Asynchronous host-to-device transfer | `CudaZeroHandler.memcpyAsync()` |
| `memcpyBlocking()` | Synchronous memory copy | `CudaZeroHandler.memcpyBlocking()` |
| `memcpyDevice()` | Device-to-device transfer | `CudaZeroHandler.memcpyDevice()` |
| `synchronizeHostData()` | Ensure host data is current | `AtomicAllocator.synchronizeHostData()` |

### Context Management

CUDA contexts are managed through the `CudaContext` class, providing:
- Stream management for asynchronous operations
- Device-specific execution contexts
- Memory transfer coordination

**Sources:** [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/handler/impl/CudaZeroHandler.java:288-350](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/src/main/java/org/nd4j/jita/allocator/impl/AtomicAllocator.java:294-299]()

---

# Page: Model Import and Framework Integration

# Model Import and Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/OpDeclarationDescriptor.java](codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/OpDeclarationDescriptor.java)
- [codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/proposal/impl/Libnd4jArgDescriptorSource.java](codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/proposal/impl/Libnd4jArgDescriptorSource.java)
- [datavec/pom.xml](datavec/pom.xml)
- [deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/attention/KerasAttentionLayer.java](deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/attention/KerasAttentionLayer.java)
- [deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/recurrent/KerasRnnUtils.java](deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/recurrent/KerasRnnUtils.java)
- [deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/graph/DotProductAttentionVertex.java](deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/graph/DotProductAttentionVertex.java)
- [deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/layers/DotProductAttentionLayer.java](deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/layers/DotProductAttentionLayer.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/ops/SDBaseOps.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/ops/SDBaseOps.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseReduceOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseReduceOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Split.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Split.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/ops/NDBase.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/ops/NDBase.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/resources/nd4j-op-def.pbtxt](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/resources/nd4j-op-def.pbtxt)
- [nd4j/nd4j-backends/nd4j-backend-impls/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/pom.xml)
- [nd4j/nd4j-serde/nd4j-arrow/pom.xml](nd4j/nd4j-serde/nd4j-arrow/pom.xml)
- [nd4j/nd4j-serde/pom.xml](nd4j/nd4j-serde/pom.xml)
- [nd4j/nd4j-tensorflow/pom.xml](nd4j/nd4j-tensorflow/pom.xml)
- [nd4j/samediff-import/pom.xml](nd4j/samediff-import/pom.xml)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/hooks/PreImportHook.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/hooks/PreImportHook.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/OnnxRuleDeclarations.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/OnnxRuleDeclarations.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/BatchNormalization.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/BatchNormalization.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Cast.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Cast.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Clip.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Clip.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/ConstantOfShape.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/ConstantOfShape.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Expand.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Expand.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalAveragePooling.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalAveragePooling.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalMaxPooling.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalMaxPooling.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/If.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/If.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Maximum.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Maximum.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Minimum.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Minimum.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/NonZero.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/NonZero.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Resize.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Resize.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/RoiAlign.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/RoiAlign.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Slice.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Slice.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Split.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Split.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Unsqueeze.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Unsqueeze.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/resources/onnx-mapping-ruleset.pbtxt](nd4j/samediff-import/samediff-import-onnx/src/main/resources/onnx-mapping-ruleset.pbtxt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt](nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/resources/tensorflow-mapping-ruleset.pbtxt](nd4j/samediff-import/samediff-import-tensorflow/src/main/resources/tensorflow-mapping-ruleset.pbtxt)

</details>



The Model Import and Framework Integration system in DeepLearning4J enables importing neural network models from external frameworks into SameDiff, DL4J's automatic differentiation library. This functionality allows leveraging pre-trained models from popular frameworks without having to reimplement or retrain them.

The system currently supports two major model import formats:
- **ONNX (Open Neural Network Exchange)** - A standard format that serves as a bridge between frameworks like PyTorch, TensorFlow, and others
- **TensorFlow** - Direct import from TensorFlow SavedModel and frozen graph formats

Additionally, the system integrates with DataVec for data preprocessing and Apache Arrow for efficient data serialization and interchange.

## Architecture Overview

The model import system translates models from their original format into SameDiff graphs that can be executed by DL4J. This translation involves several key components working together across multiple frameworks:

**Framework Integration Architecture**
```mermaid
graph TD
    subgraph "Framework Import System"
        ImportAPI["SameDiff Import API"] --> OnnxParser["ONNX Parser"]
        ImportAPI --> TfParser["TensorFlow Parser"]
        ImportAPI --> DataVecIntegration["DataVec Integration"]
        
        OnnxParser --> OnnxRegistry["onnxOpRegistry"]
        TfParser --> TfRegistry["tensorflowOpRegistry"]
        
        OnnxRegistry --> OnnxHooks["ONNX PreImportHooks"]
        TfRegistry --> TfHooks["TensorFlow PreImportHooks"]
        
        OnnxHooks --> OnnxRules["ONNX Mapping Rules"]
        TfHooks --> TfRules["TensorFlow Mapping Rules"]
        
        OnnxRules --> SameDiffGraph["SameDiff Graph Creation"]
        TfRules --> SameDiffGraph
        
        DataVecIntegration --> ArrowSerialization["Apache Arrow Serialization"]
        ArrowSerialization --> SameDiffGraph
    end
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:33-36](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:35-40](), [nd4j/nd4j-serde/nd4j-arrow/pom.xml]()

### Operation Mapping Registry

The `OpMappingRegistry` is a central component that maintains mappings between operations in source frameworks and their equivalent SameDiff operations. Each framework has its own registry with specific mapping processes.

**Multi-Framework Operation Mapping**
```mermaid
graph TD
    subgraph "Framework Registries"
        OnnxRegistry["onnxOpRegistry"] --> OnnxMappingProcess["OnnxMappingProcess"]
        TfRegistry["tensorflowOpRegistry"] --> TfMappingProcess["TensorflowMappingProcess"]
    end
    
    subgraph "ONNX Mappings"
        OnnxMappingProcess --> OnnxOps["ONNX Operations"]
        OnnxOps --> OnnxAdd["Add → add"]
        OnnxOps --> OnnxConv["Conv → conv2d"]
        OnnxOps --> OnnxMaxPool["MaxPool → maxpool2d"]
    end
    
    subgraph "TensorFlow Mappings"
        TfMappingProcess --> TfOps["TensorFlow Operations"]
        TfOps --> TfConv2D["Conv2D → conv2d"]
        TfOps --> TfMatMul["MatMul → matmul"]
        TfOps --> TfAddN["AddN → mergesum"]
    end
    
    OnnxOps --> SameDiffOps["SameDiff Operations"]
    TfOps --> SameDiffOps
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:33-36](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:35-40](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:112-117]()

For example, here's how operations are mapped in both frameworks:

**ONNX Add Operation Mapping:**
```kotlin
val add = OnnxMappingProcess(
    inputFrameworkOpName = "Add",
    opName = "add",
    tensorMappingRules = listOf(mappingNDArrayInputs(mutableMapOf("input" to "A","y" to "B"))),
    attributeMappingRules = booleanConstant(inputName = "inPlace",constantValue = false,argumentIndex = 0),
    opMappingRegistry = onnxOpRegistry)
```

**TensorFlow AddN Operation Mapping:**
```kotlin
val addN = TensorflowMappingProcess(
    inputFrameworkOpName = "AddN",
    opName = "mergesum",
    tensorMappingRules = listOf(mappingListNDArrays(mutableMapOf("input" to "inputs"))),
    opMappingRegistry = tensorflowOpRegistry
)
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:126-131](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:112-117]()

### Pre-Import Hooks

For operations that require special handling, the system uses `PreImportHook` implementations. These hooks are called before an operation is imported and can perform custom transformations.

**PreImportHook Implementation Architecture**
```mermaid
graph TD
    subgraph "PreImportHook System"
        PreImportHookInterface["PreImportHook Interface"] --> OnnxImplementations["ONNX Implementations"]
        PreImportHookInterface --> TfImplementations["TensorFlow Implementations"]
        
        OnnxImplementations --> Conv["Conv"]
        OnnxImplementations --> GlobalMaxPooling["GlobalMaxPooling"]
        OnnxImplementations --> GlobalAveragePooling["GlobalAveragePooling"]
        OnnxImplementations --> Slice["Slice"]
        OnnxImplementations --> Cast["Cast"]
        OnnxImplementations --> Resize["Resize"]
        OnnxImplementations --> Clip["Clip"]
        OnnxImplementations --> Unsqueeze["Unsqueeze"]
        
        TfImplementations --> BiasAddResult["BiasAddResult"]
        TfImplementations --> StopGradient["StopGradient"]
        TfImplementations --> CheckNumerics["CheckNumerics"]
    end
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalMaxPooling.kt:33](), [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt:50](), [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/hooks/PreImportHook.kt]()

For example, the `GlobalMaxPooling` hook implements the ONNX "GlobalMaxPool" operation using SameDiff operations:

```kotlin
@PreHookRule(nodeNames = [], opNames = ["GlobalMaxPool"], frameworkName = "onnx")
class GlobalMaxPooling: PreImportHook {
    override fun doImport(...): Map<String, List<SDVariable>> {
        val inputVariable = sd.getVariable(op.inputsToOp[0])
        val rankOf = sd.rank(inputVariable)
        val range = sd.range(sd.constant(0),rankOf,sd.constant(1),DataType.INT64)
        val sizes = sd.concat(0,sd.constant(2).castTo(DataType.INT64),
                              sd.prod(range.shape()).sub(2.0).castTo(DataType.INT64))
        val split = sd.splitV(range,sizes,2,0)
        val output = sd.math.reduceMax(outputNames[0],inputVariable,split[1],true)
        return mapOf(output.name() to listOf(output))
    }
}
```

### Mapping Rules

Mapping rules define how attributes and tensors from source frameworks are mapped to SameDiff operations. These rules are defined in protobuf format for both supported frameworks.

**Framework Mapping Rules Architecture**
```mermaid
graph TD
    subgraph "Framework Mapping Rules"
        OnnxRules["onnx-mapping-ruleset.pbtxt"] --> OnnxTensorRules["ONNX Tensor Mapping"]
        OnnxRules --> OnnxAttrRules["ONNX Attribute Mapping"]
        
        TfRules["tensorflow-mapping-ruleset.pbtxt"] --> TfTensorRules["TensorFlow Tensor Mapping"]
        TfRules --> TfAttrRules["TensorFlow Attribute Mapping"]
        
        OnnxTensorRules --> SameDiffOps["SameDiff Operations"]
        OnnxAttrRules --> SameDiffOps
        TfTensorRules --> SameDiffOps
        TfAttrRules --> SameDiffOps
    end
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/resources/onnx-mapping-ruleset.pbtxt](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/resources/tensorflow-mapping-ruleset.pbtxt]()

## Framework Import Process

The model import process is similar across frameworks but with framework-specific parsers and registries. The general workflow follows these steps:

### Common Import Workflow

1. **Parse the Model**: Framework-specific parsers extract model structure, operations, tensors, and attributes from the source format.

2. **Initialize SameDiff Graph**: A new SameDiff graph is created to represent the imported model.

3. **Process Operations**: For each operation in the source model:
   - Look up the operation in the framework-specific `OpMappingRegistry`
   - If a `PreImportHook` is registered for the operation, apply it to handle special cases
   - Apply mapping rules to convert framework tensors and attributes to SameDiff equivalents
   - Create the corresponding SameDiff operation and add it to the graph

4. **Create Variables**: Create SameDiff variables for model inputs and outputs based on the source model's specifications.

5. **Finalize Graph**: Connect the operations in the SameDiff graph and make it ready for execution.

**Framework-Specific Import Flow**
```mermaid
graph TD
    subgraph "Import Process Flow"
        SourceModel["Source Model"] --> FrameworkParser["Framework Parser"]
        FrameworkParser --> OnnxParser["ONNX Parser"]
        FrameworkParser --> TensorFlowParser["TensorFlow Parser"]
        
        OnnxParser --> OnnxRegistry["onnxOpRegistry"]
        TensorFlowParser --> TfRegistry["tensorflowOpRegistry"]
        
        OnnxRegistry --> OpLookup["Operation Lookup"]
        TfRegistry --> OpLookup
        
        OpLookup --> PreImportHooks["PreImportHooks"]
        PreImportHooks --> MappingRules["Apply Mapping Rules"]
        MappingRules --> SameDiffGraph["SameDiff Graph"]
        
        SameDiffGraph --> InferenceSession["InferenceSession"]
        InferenceSession --> ArrayCacheMemoryMgr["ArrayCacheMemoryMgr"]
    end
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:33-36](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:35-40](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/ops/SDBaseOps.java]()

## Memory Management During Import

The model import process uses an `ArrayCacheMemoryMgr` to efficiently manage memory during import. This component:

1. Allocates arrays needed during the import process
2. Caches arrays for reuse to reduce memory allocation overhead
3. Releases arrays when they are no longer needed

```mermaid
graph TD
    subgraph "Memory Management"
        ImportProcess["Import Process"] --> MemoryManager["ArrayCacheMemoryMgr"]
        MemoryManager --> Allocate["allocate()"]
        MemoryManager --> Release["release()"]
        MemoryManager --> Cache["Array Cache"]
        Cache --> LRU["LRU Eviction Policy"]
    end
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:184-207](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:297-389]()

## Supported Framework Operations

The import system supports a comprehensive range of operations across both ONNX and TensorFlow frameworks:

### ONNX Operations

| Category | Operations |
|----------|------------|
| **Math Operations** | Add, Mul, Sub, Div, Mod, Round, Floor, Neg, Sigmoid |
| **Neural Network** | Conv, MaxPool, AveragePool, GlobalAveragePool, GlobalMaxPool, BatchNorm |
| **Activations** | Sigmoid, Tanh, LeakyRelu, HardSigmoid, LogSoftmax, Softmax |
| **Tensor Operations** | Reshape, Transpose, Concat, Gather, GatherND, Slice, Squeeze, Unsqueeze |
| **Logical Operations** | Equal, Greater, Less, GreaterOrEqual, LessOrEqual, Or, And, Xor |
| **Reduction Operations** | ReduceMax, ReduceMin, ReduceMean, ArgMax, ArgMin |
| **Sequence Operations** | SequenceConstruct, SequenceAt, SequenceEmpty, SequenceErase |

### TensorFlow Operations

| Category | Operations |
|----------|------------|
| **Math Operations** | Add, AddV2, Mul, Sub, Div, FloorDiv, Mod, Square, Sqrt, Abs |
| **Neural Network** | Conv2D, MaxPool, AvgPool, AvgPool3D, BiasAdd |
| **Activations** | Sigmoid, Tanh, Relu, LeakyRelu, Softmax |
| **Tensor Operations** | Concat, ConcatV2, Split, Reshape, Transpose, Gather |
| **Logical Operations** | Equal, Greater, Less, GreaterEqual, LessEqual |
| **Reduction Operations** | Mean, Sum, Max, Min, Prod, ArgMax, ArgMin |
| **Control Flow** | Merge, Switch, Assert, StopGradient |

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:39-59](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:42-104]()

## Data Serialization and Framework Integration

### Apache Arrow Integration

The system integrates with Apache Arrow for efficient data serialization and interchange, particularly useful for large-scale data processing pipelines.

**Apache Arrow Integration Architecture**
```mermaid
graph TD
    subgraph "Data Serialization Flow"
        DataVec["DataVec"] --> ArrowVector["Apache Arrow Vector"]
        ArrowVector --> ArrowMemory["Arrow Memory Management"]
        ArrowMemory --> nd4jArrow["nd4j-arrow"]
        nd4jArrow --> SameDiff["SameDiff Integration"]
        
        ArrowVector --> ArrowFormat["Arrow Format"]
        ArrowFormat --> DataInterchange["Cross-Platform Data Interchange"]
    end
```

Sources: [nd4j/nd4j-serde/nd4j-arrow/pom.xml:62-67](), [datavec/pom.xml:49](), [nd4j/nd4j-serde/pom.xml:46-54]()

### Complex Operation Handling

Some operations require special handling due to differences between frameworks and SameDiff:

1. **Convolutional Operations** - Different data format conventions (NCHW vs NHWC) require format conversions
2. **Pooling Operations** - Global pooling operations need dimension reduction handling
3. **Dimension Manipulations** - Operations like Reshape, Transpose, and Squeeze require careful shape inference
4. **Control Flow** - TensorFlow control flow operations need special graph construction

The `PreImportHook` implementations handle these special cases to ensure correct conversion.

**Complex Operation Examples:**

- **Conv Operation**: Handles weight permutation, padding modes, and data format conversions
- **GlobalMaxPooling**: Implements global pooling using reduce operations with dynamic dimension handling
- **Slice Operation**: Converts ONNX slice semantics to SameDiff strided slice operations

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt:73-137](), [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalMaxPooling.kt:34-52](), [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Slice.kt:44-95]()

## Troubleshooting Common Issues

- **Unsupported Operations**: If an operation in the imported model is not supported, you may need to implement a custom operation handler.
- **Memory Issues**: Large models might require significant memory. Ensure your JVM has enough heap space allocated. You can configure the memory management parameters with:
  ```java
  ArrayCacheMemoryMgr.setMaxMemFrac(0.5); // Allocate up to 50% of available memory
  ```
- **Version Compatibility**: Ensure that the ONNX version used to export the model is compatible with the version supported by DL4J.
- **Input Shape Mismatches**: Check that input tensors match the expected shapes when running the imported model.

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:144-146]()

## Future Developments

While ONNX is currently the primary supported format, the architecture is designed to support additional formats in the future. The `OpMappingRegistry` and hook-based approach provide a flexible framework that can be extended for other model formats.

---

# Page: ONNX and TensorFlow Import System

# ONNX and TensorFlow Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/OpDeclarationDescriptor.java](codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/OpDeclarationDescriptor.java)
- [codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/proposal/impl/Libnd4jArgDescriptorSource.java](codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/proposal/impl/Libnd4jArgDescriptorSource.java)
- [deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/attention/KerasAttentionLayer.java](deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/attention/KerasAttentionLayer.java)
- [deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/recurrent/KerasRnnUtils.java](deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/recurrent/KerasRnnUtils.java)
- [deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/graph/DotProductAttentionVertex.java](deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/graph/DotProductAttentionVertex.java)
- [deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/layers/DotProductAttentionLayer.java](deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/layers/DotProductAttentionLayer.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/ops/SDBaseOps.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/ops/SDBaseOps.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseReduceOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseReduceOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Split.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Split.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/ops/NDBase.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/ops/NDBase.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/resources/nd4j-op-def.pbtxt](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/resources/nd4j-op-def.pbtxt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/hooks/PreImportHook.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/hooks/PreImportHook.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/OnnxRuleDeclarations.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/OnnxRuleDeclarations.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/BatchNormalization.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/BatchNormalization.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Cast.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Cast.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Clip.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Clip.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/ConstantOfShape.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/ConstantOfShape.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Expand.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Expand.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalAveragePooling.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalAveragePooling.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalMaxPooling.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalMaxPooling.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/If.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/If.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Maximum.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Maximum.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Minimum.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Minimum.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/NonZero.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/NonZero.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Resize.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Resize.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/RoiAlign.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/RoiAlign.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Slice.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Slice.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Split.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Split.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Unsqueeze.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Unsqueeze.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/resources/onnx-mapping-ruleset.pbtxt](nd4j/samediff-import/samediff-import-onnx/src/main/resources/onnx-mapping-ruleset.pbtxt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt](nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/resources/tensorflow-mapping-ruleset.pbtxt](nd4j/samediff-import/samediff-import-tensorflow/src/main/resources/tensorflow-mapping-ruleset.pbtxt)

</details>



## Purpose and Scope

The ONNX and TensorFlow Import System provides model conversion capabilities that allow models trained in ONNX and TensorFlow frameworks to be imported and executed within the Deeplearning4j ecosystem. The system transforms external framework computational graphs into SameDiff computational graphs, handling operation mapping, attribute transformation, and tensor conversion.

For information about SameDiff computational graphs themselves, see [SameDiff: Automatic Differentiation](#4). For details about the core execution framework, see [Operations Framework](#3.5).

## System Architecture

### High-Level Import Flow

```mermaid
graph TD
    ExternalModel["External Model<br/>(ONNX/TensorFlow)"] --> ImportGraph["ImportGraph"]
    ImportGraph --> OpRegistry["OpMappingRegistry"]
    OpRegistry --> MappingProcess["MappingProcess"]
    MappingProcess --> PreHooks["PreImportHook"]
    PreHooks --> RuleEngine["Rule Engine"]
    RuleEngine --> SameDiffGraph["SameDiff Graph"]
    
    subgraph "Framework Specific"
        OnnxRegistry["onnxOpRegistry"]
        TfRegistry["tensorflowOpRegistry"]
        OnnxMappingProcess["OnnxMappingProcess"]
        TfMappingProcess["TensorflowMappingProcess"]
    end
    
    OpRegistry --> OnnxRegistry
    OpRegistry --> TfRegistry
    MappingProcess --> OnnxMappingProcess
    MappingProcess --> TfMappingProcess
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:33-36](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:35-40]()

### Core Components Architecture

```mermaid
graph TB
    subgraph "Operation Mapping"
        OpMappingRegistry["OpMappingRegistry<br/>&lt;GraphProto,NodeProto,...&gt;"]
        OpDeclarations["Operation Declarations<br/>(OnnxOpDeclarations.kt<br/>TensorflowOpDeclarations.kt)"]
    end
    
    subgraph "Rule System"
        MappingRules["Mapping Rules<br/>(onnx-mapping-ruleset.pbtxt<br/>tensorflow-mapping-ruleset.pbtxt)"]
        TensorMappingRules["tensorMappingRules"]
        AttributeMappingRules["attributeMappingRules"]
    end
    
    subgraph "Processing Engine"
        MappingProcess["MappingProcess"]
        ImportGraph["ImportGraph"]
        PreImportHook["PreImportHook"]
    end
    
    subgraph "Implementation Layer"
        Conv["Conv.kt"]
        GlobalMaxPooling["GlobalMaxPooling.kt"]
        Slice["Slice.kt"]
        Cast["Cast.kt"]
        Resize["Resize.kt"]
    end
    
    OpDeclarations --> OpMappingRegistry
    OpMappingRegistry --> MappingProcess
    MappingRules --> MappingProcess
    TensorMappingRules --> MappingProcess
    AttributeMappingRules --> MappingProcess
    MappingProcess --> ImportGraph
    PreImportHook --> ImportGraph
    Conv --> PreImportHook
    GlobalMaxPooling --> PreImportHook
    Slice --> PreImportHook
    Cast --> PreImportHook
    Resize --> PreImportHook
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/resources/onnx-mapping-ruleset.pbtxt:1-17](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/resources/tensorflow-mapping-ruleset.pbtxt:1-17](), [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt:50-51]()

## Operation Registry System

The operation registry system manages the mapping between external framework operations and ND4J operations through type-safe registries.

### Registry Structure

| Component | ONNX | TensorFlow |
|-----------|------|------------|
| Registry Variable | `onnxOpRegistry` | `tensorflowOpRegistry` |
| Registry Function | `registry()` | `registry()` |
| Framework Types | `Onnx.GraphProto`, `Onnx.NodeProto`, `Onnx.TensorProto` | `GraphDef`, `NodeDef`, `TensorProto` |
| Attribute Types | `Onnx.AttributeProto` | `AttrValue` |

### Operation Declarations

The system defines operation mappings through declarative mapping objects:

```mermaid
graph LR
    subgraph "ONNX Operations"
        equal["equal<br/>(Equal → equals)"]
        sub["sub<br/>(Sub → subtract)"]
        mul["mul<br/>(Mul → multiply)"]
        argMax["argMax<br/>(ArgMax → argmax)"]
        conv["conv<br/>(Conv → custom impl)"]
    end
    
    subgraph "TensorFlow Operations"
        addN["addN<br/>(AddN → mergesum)"]
        argMaxTf["argMaxRule<br/>(ArgMax → argmax)"]
        avgPool["avgPool<br/>(AvgPool → avgpool2d)"]
        batchToSpace["batchToSpace<br/>(BatchToSpace → batch_to_space)"]
    end
    
    subgraph "Common Patterns"
        singleTransform["singleTransformArgs<br/>(Abs → abs, Cos → cos, etc.)"]
        elementWise["elementWiseTransformOps<br/>(Add → add, Div → divide, etc.)"]
        reduce["reduceOps<br/>(Mean → reduce_mean, etc.)"]
    end
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:64-85](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:42-105]()

## Mapping Process System

### Mapping Process Structure

Each operation mapping is defined through a `MappingProcess` object that specifies:

```mermaid
graph TD
    MappingProcess["MappingProcess"] --> inputFrameworkOpName["inputFrameworkOpName<br/>(source operation)"]
    MappingProcess --> opName["opName<br/>(target ND4J operation)"]
    MappingProcess --> tensorMappingRules["tensorMappingRules<br/>(input/output mapping)"]
    MappingProcess --> attributeMappingRules["attributeMappingRules<br/>(parameter mapping)"]
    MappingProcess --> opMappingRegistry["opMappingRegistry<br/>(target registry)"]
    
    subgraph "Tensor Mapping Examples"
        mappingNDArrayInputs["mappingNDArrayInputs<br/>(A → input, B → y)"]
        mappingListNDArrays["mappingListNDArrays<br/>(inputs → input)"]
    end
    
    subgraph "Attribute Mapping Examples"
        booleanConstant["booleanConstant<br/>(inPlace = false)"]
        valueMappings["valueMappings<br/>(dimensions → axis)"]
        invertBooleanNumber["invertBooleanNumber<br/>(keepDims → keepdims)"]
    end
    
    tensorMappingRules --> mappingNDArrayInputs
    tensorMappingRules --> mappingListNDArrays
    attributeMappingRules --> booleanConstant
    attributeMappingRules --> valueMappings
    attributeMappingRules --> invertBooleanNumber
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:137-145](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:150-157]()

### Rule-Based Transformation

The system uses `.pbtxt` files to define complex mapping rules:

```mermaid
graph TB
    subgraph "Rule Types"
        tensorRule["tensor<br/>(ndarraymapping)"]
        attributeRule["attribute<br/>(argdescriptorconstant,<br/>valuemapping, etc.)"]
    end
    
    subgraph "ONNX Rule Example"
        onnxOr["ONNX Or Operation"]
        onnxInputs["A, B → input, y"]
        onnxComparable["comparable = 0.0"]
    end
    
    subgraph "TensorFlow Rule Example"
        tfConv2d["TensorFlow Conv2D"]
        tfInputs["input, filter → input, weights"]
        tfPadding["padding constants"]
        tfDataFormat["data format handling"]
    end
    
    tensorRule --> onnxInputs
    attributeRule --> onnxComparable
    tensorRule --> tfInputs
    attributeRule --> tfPadding
    attributeRule --> tfDataFormat
    
    onnxOr --> onnxInputs
    onnxOr --> onnxComparable
    tfConv2d --> tfInputs
    tfConv2d --> tfPadding
    tfConv2d --> tfDataFormat
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/resources/onnx-mapping-ruleset.pbtxt:1-37](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/resources/tensorflow-mapping-ruleset.pbtxt:18-85]()

## Pre-Import Hook System

For complex operations that require custom logic beyond simple mapping rules, the system uses `PreImportHook` implementations:

### Hook Architecture

```mermaid
graph TD
    PreImportHook["PreImportHook"] --> doImport["doImport()"]
    doImport --> sd["SameDiff"]
    doImport --> attributes["attributes: Map&lt;String, Any&gt;"]
    doImport --> outputNames["outputNames: List&lt;String&gt;"]
    doImport --> op["op: SameDiffOp"]
    
    subgraph "Hook Implementations"
        Conv["Conv.kt<br/>@PreHookRule(opNames=[\"Conv\"])"]
        GlobalMaxPooling["GlobalMaxPooling.kt<br/>@PreHookRule(opNames=[\"GlobalMaxPool\"])"]
        Slice["Slice.kt<br/>@PreHookRule(opNames=[\"Slice\"])"]
        Cast["Cast.kt<br/>@PreHookRule(opNames=[\"Cast\"])"]
        Resize["Resize.kt<br/>@PreHookRule(opNames=[\"Resize\"])"]
    end
    
    PreImportHook --> Conv
    PreImportHook --> GlobalMaxPooling
    PreImportHook --> Slice
    PreImportHook --> Cast
    PreImportHook --> Resize
```

Sources: [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/hooks/PreImportHook.kt:28-35](), [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt:50]()

### Complex Operation Handling

Complex operations like convolution require extensive parameter transformation:

| Operation | Complexity Reason | Key Transformations |
|-----------|-------------------|-------------------|
| `Conv` | Weight format conversion, padding modes, group handling | NCHW ↔ NHWC, weight permutation, depthwise detection |
| `Resize` | Multiple interpolation modes, coordinate transformation | Bilinear/nearest mapping, coordinate space conversion |
| `Slice` | Dynamic indexing, negative index handling | Sparse-to-dense conversion, axis normalization |
| `GlobalMaxPooling` | Dimension reduction computation | Dynamic axis calculation, keepDims handling |

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt:62-270](), [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Resize.kt:54-167]()

## Integration with SameDiff

The import system produces SameDiff computational graphs that integrate with the broader ND4J execution framework:

### Output Integration

```mermaid
graph LR
    subgraph "Import Output"
        SDVariable["SDVariable"]
        SameDiffGraph["SameDiff Graph"]
        OpExecutioner["OpExecutioner"]
    end
    
    subgraph "Execution Framework"
        NDArray["INDArray"]
        Operations["ND4J Operations"]
        Backend["CPU/CUDA Backend"]
    end
    
    SDVariable --> NDArray
    SameDiffGraph --> Operations
    OpExecutioner --> Backend
    
    subgraph "Base Operations"
        SDBaseOps["SDBaseOps<br/>(argmax, assign, etc.)"]
        NDBase["NDBase<br/>(argmax, assign, etc.)"]
    end
    
    SameDiffGraph --> SDBaseOps
    Operations --> NDBase
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/ops/SDBaseOps.java:110-114](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/ops/NDBase.java:80-84]()

### Operation Descriptor Integration

The system integrates with the ND4J operation descriptor system for type safety and validation:

```mermaid
graph TD
    OpDescriptor["nd4j-op-def.pbtxt"] --> OpDeclaration["OpDeclaration"]
    OpDeclaration --> ArgDescriptor["ArgDescriptor"]
    ArgDescriptor --> ValidationRules["Validation Rules"]
    
    subgraph "Descriptor Types"
        InputTensor["INPUT_TENSOR"]
        OutputTensor["OUTPUT_TENSOR"]
        BoolArg["BOOL"]
        DoubleArg["DOUBLE"]
        Int64Arg["INT64"]
        DataTypeArg["DATA_TYPE"]
    end
    
    ArgDescriptor --> InputTensor
    ArgDescriptor --> OutputTensor
    ArgDescriptor --> BoolArg
    ArgDescriptor --> DoubleArg
    ArgDescriptor --> Int64Arg
    ArgDescriptor --> DataTypeArg
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/resources/nd4j-op-def.pbtxt:1-12](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/resources/nd4j-op-def.pbtxt:13-41]()

---

# Page: Data Serialization and Vectorization

# Data Serialization and Vectorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datavec/pom.xml](datavec/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/pom.xml)
- [nd4j/nd4j-serde/nd4j-arrow/pom.xml](nd4j/nd4j-serde/nd4j-arrow/pom.xml)
- [nd4j/nd4j-serde/pom.xml](nd4j/nd4j-serde/pom.xml)
- [nd4j/nd4j-tensorflow/pom.xml](nd4j/nd4j-tensorflow/pom.xml)
- [nd4j/samediff-import/pom.xml](nd4j/samediff-import/pom.xml)

</details>



## Purpose and Scope

This document covers the data serialization and vectorization systems in DeepLearning4j, focusing on efficient data interchange formats and preprocessing pipelines. It documents the Apache Arrow integration for high-performance columnar data serialization, the DataVec vectorization framework for data preprocessing, and their integration with model import and persistence systems.

For information about model import from external frameworks, see [ONNX and TensorFlow Import System](#6.1). For details about memory management and data structures, see [Memory Management](#3.3).

## Data Serialization Architecture

The DeepLearning4j ecosystem provides a multi-layered approach to data serialization and vectorization, with specialized components handling different aspects of data processing and interchange.

```mermaid
graph TB
    subgraph "Data Input Layer"
        RawData["Raw Data Sources<br/>- CSV files<br/>- Database records<br/>- Image files<br/>- Excel sheets"]
        
        DataVecAPI["DataVec API<br/>- RecordReader<br/>- TransformProcess<br/>- Schema definitions"]
    end
    
    subgraph "Vectorization Layer"
        DataVecCore["DataVec Core<br/>- datavec-api<br/>- datavec-data<br/>- datavec-local"]
        
        DataVecArrow["DataVec Arrow<br/>- datavec-arrow<br/>- Apache Arrow integration<br/>- Columnar data format"]
        
        Transforms["Data Transforms<br/>- Normalization<br/>- Categorical encoding<br/>- Feature engineering"]
    end
    
    subgraph "Serialization Layer"
        ND4JArrow["ND4J Arrow<br/>- nd4j-arrow<br/>- INDArray serialization<br/>- Arrow vector integration"]
        
        ArrowCore["Apache Arrow Core<br/>- arrow-vector<br/>- arrow-memory-unsafe<br/>- Columnar memory format"]
        
        NDArraySerde["NDArray Serialization<br/>- Binary format<br/>- Memory-mapped files<br/>- Cross-platform exchange"]
    end
    
    subgraph "Framework Integration"
        ModelPersistence["Model Persistence<br/>- SameDiff graphs<br/>- Parameter serialization<br/>- Checkpoint management"]
        
        ImportExport["Import/Export<br/>- TensorFlow format<br/>- ONNX format<br/>- Native format"]
    end
    
    RawData --> DataVecAPI
    DataVecAPI --> DataVecCore
    DataVecCore --> DataVecArrow
    DataVecCore --> Transforms
    
    DataVecArrow --> ND4JArrow
    Transforms --> ND4JArrow
    ND4JArrow --> ArrowCore
    ND4JArrow --> NDArraySerde
    
    NDArraySerde --> ModelPersistence
    NDArraySerde --> ImportExport
    
    style DataVecCore fill:#e8f5e8
    style ND4JArrow fill:#f3e5f5
    style ArrowCore fill:#fff3e0
    style ModelPersistence fill:#e1f5fe
```

**Sources:** [nd4j/nd4j-serde/pom.xml:39-41](), [datavec/pom.xml:43-50](), [nd4j/nd4j-serde/nd4j-arrow/pom.xml:34-36]()

## Apache Arrow Integration

The ND4J serialization system integrates Apache Arrow for efficient columnar data processing and interchange. Arrow provides a standardized, language-agnostic columnar memory format optimized for analytical workloads.

```mermaid
graph LR
    subgraph "ND4J Arrow Module"
        ArrowModule["nd4j-arrow<br/>org.eclipse.deeplearning4j"]
        ArrowAPI["Arrow Integration API<br/>- INDArray conversion<br/>- Schema mapping<br/>- Type conversion"]
    end
    
    subgraph "Apache Arrow Dependencies"
        ArrowVector["arrow-vector<br/>- VectorSchemaRoot<br/>- FieldVector<br/>- RecordBatch"]
        
        ArrowMemory["arrow-memory-unsafe<br/>- DirectAllocation<br/>- Off-heap memory<br/>- Zero-copy operations"]
        
        ArrowFormat["arrow-format<br/>- Schema definitions<br/>- Metadata format<br/>- Type system"]
    end
    
    subgraph "ND4J Core Integration"
        INDArrays["INDArray Interface<br/>- Multi-dimensional arrays<br/>- Type system<br/>- Shape information"]
        
        DataBuffers["DataBuffer<br/>- Raw data storage<br/>- Memory management<br/>- Device synchronization"]
    end
    
    ArrowModule --> ArrowAPI
    ArrowAPI --> ArrowVector
    ArrowAPI --> ArrowMemory
    ArrowVector --> ArrowFormat
    
    ArrowAPI --> INDArrays
    INDArrays --> DataBuffers
    
    style ArrowModule fill:#f3e5f5
    style ArrowVector fill:#fff3e0
    style INDArrays fill:#e8f5e8
```

### Key Components

| Component | Purpose | Maven Artifact |
|-----------|---------|----------------|
| `nd4j-arrow` | Arrow integration for ND4J | `org.eclipse.deeplearning4j:nd4j-arrow` |
| `arrow-vector` | Core Arrow vector implementations | `org.apache.arrow:arrow-vector` |
| `arrow-memory-unsafe` | Unsafe memory operations | `org.apache.arrow:arrow-memory-unsafe` |
| `arrow-format` | Schema and metadata format | `org.apache.arrow:arrow-format` |

**Sources:** [nd4j/nd4j-serde/nd4j-arrow/pom.xml:60-104](), [nd4j/nd4j-serde/pom.xml:44-59]()

## DataVec Vectorization Framework

DataVec serves as the "Vectorization Rosetta Stone for the JVM," providing comprehensive data preprocessing and transformation capabilities. It handles the conversion of raw data from various sources into vectorized formats suitable for machine learning.

```mermaid
graph TD
    subgraph "DataVec Modules"
        DataVecAPI["datavec-api<br/>- RecordReader interface<br/>- Schema definitions<br/>- Transform operations"]
        
        DataVecData["datavec-data<br/>- File format parsers<br/>- Image processing<br/>- Text processing"]
        
        DataVecLocal["datavec-local<br/>- Local execution<br/>- Single-machine processing<br/>- File system integration"]
        
        DataVecJDBC["datavec-jdbc<br/>- Database connectivity<br/>- SQL result processing<br/>- Batch loading"]
        
        DataVecExcel["datavec-excel<br/>- Excel file parsing<br/>- Spreadsheet processing<br/>- Cell value extraction"]
        
        DataVecArrow["datavec-arrow<br/>- Arrow format support<br/>- Columnar processing<br/>- High-performance I/O"]
    end
    
    subgraph "Data Sources"
        Files["File Sources<br/>- CSV<br/>- JSON<br/>- Images<br/>- Audio"]
        
        Databases["Database Sources<br/>- JDBC connections<br/>- SQL queries<br/>- Result sets"]
        
        Spreadsheets["Spreadsheet Sources<br/>- Excel files<br/>- LibreOffice Calc<br/>- Google Sheets"]
    end
    
    subgraph "Processing Pipeline"
        Readers["Record Readers<br/>- Format-specific parsing<br/>- Schema inference<br/>- Data validation"]
        
        Transforms["Transform Process<br/>- Data cleaning<br/>- Feature engineering<br/>- Normalization"]
        
        Writers["Record Writers<br/>- Output formatting<br/>- Batch writing<br/>- Format conversion"]
    end
    
    Files --> DataVecData
    Databases --> DataVecJDBC  
    Spreadsheets --> DataVecExcel
    
    DataVecData --> Readers
    DataVecJDBC --> Readers
    DataVecExcel --> Readers
    DataVecArrow --> Readers
    
    Readers --> Transforms
    Transforms --> Writers
    
    DataVecAPI --> Readers
    DataVecAPI --> Transforms
    DataVecAPI --> Writers
    
    DataVecLocal --> Readers
    DataVecLocal --> Transforms
    
    style DataVecAPI fill:#e8f5e8
    style DataVecArrow fill:#fff3e0
    style Transforms fill:#f3e5f5
```

**Sources:** [datavec/pom.xml:38-50](), [datavec/pom.xml:81-91]()

## Framework Integration Pipeline

The serialization system integrates with model import and export capabilities, supporting multiple deep learning frameworks and interchange formats.

```mermaid
graph TB  
    subgraph "Import Systems"
        SameDiffImport["SameDiff Import<br/>- samediff-import-api<br/>- samediff-import-onnx<br/>- samediff-import-tensorflow"]
        
        TensorFlowImport["TensorFlow Import<br/>- nd4j-tensorflow<br/>- Model conversion<br/>- Graph transformation"]
        
        ONNXImport["ONNX Import<br/>- Model parsing<br/>- Operation mapping<br/>- Type conversion"]
    end
    
    subgraph "Serialization Layer"
        ND4JSerde["ND4J Serialization<br/>- nd4j-serde<br/>- Binary format<br/>- Cross-platform support"]
        
        ArrowSerde["Arrow Serialization<br/>- nd4j-arrow<br/>- Columnar format<br/>- Memory mapping"]
        
        ModelFormat["Model Formats<br/>- SameDiff native<br/>- Checkpoint files<br/>- Parameter storage"]
    end
    
    subgraph "Data Processing"
        DataVecPipeline["DataVec Pipeline<br/>- Data preprocessing<br/>- Feature extraction<br/>- Batch processing"]
        
        NDArrays["NDArray System<br/>- Multi-dimensional arrays<br/>- Type system<br/>- Memory management"]
    end
    
    SameDiffImport --> ND4JSerde
    TensorFlowImport --> ND4JSerde
    ONNXImport --> ND4JSerde
    
    ND4JSerde --> ArrowSerde
    ND4JSerde --> ModelFormat
    
    ArrowSerde --> DataVecPipeline
    ModelFormat --> DataVecPipeline
    DataVecPipeline --> NDArrays
    
    style SameDiffImport fill:#e8f5e8
    style ND4JSerde fill:#f3e5f5
    style ArrowSerde fill:#fff3e0
    style DataVecPipeline fill:#e1f5fe
```

**Sources:** [nd4j/samediff-import/pom.xml:42-46](), [nd4j/nd4j-tensorflow/pom.xml:34-36](), [nd4j/nd4j-serde/pom.xml:34-41]()

## Data Interchange Formats

The system supports multiple data interchange formats to ensure compatibility across different platforms and frameworks.

### Supported Formats

| Format | Purpose | Implementation | Module |
|--------|---------|----------------|---------|
| Apache Arrow | Columnar data exchange | `arrow-vector`, `arrow-memory` | `nd4j-arrow`, `datavec-arrow` |
| Native Binary | High-performance serialization | Custom binary format | `nd4j-serde` |
| TensorFlow | Model import/export | TensorFlow protocol buffers | `nd4j-tensorflow` |
| ONNX | Cross-framework exchange | ONNX protobuf format | `samediff-import-onnx` |
| JSON/CSV | Human-readable formats | Standard parsers | `datavec-data` |

### Memory Management Integration

The serialization system integrates closely with ND4J's memory management to provide efficient data handling:

- **Zero-copy operations** through Apache Arrow's columnar format
- **Memory-mapped files** for large dataset handling  
- **Off-heap storage** to reduce garbage collection pressure
- **Device synchronization** for CPU/GPU data movement

**Sources:** [nd4j/nd4j-serde/nd4j-arrow/pom.xml:61-90](), [nd4j/nd4j-serde/pom.xml:43-78](), [datavec/pom.xml:80-92]()

## Configuration and Dependencies

The build system manages complex dependency relationships between serialization components and external libraries.

### Maven Configuration

Key dependency exclusions are configured to prevent conflicts:

- **Jackson dependencies** excluded from Arrow to avoid version conflicts
- **FlatBuffers** version managed to ensure compatibility
- **Google Guava** conflicts resolved through custom artifact management

### Platform Support

The serialization system supports cross-platform operation through:
- **JavaCPP integration** for native library loading
- **Platform-specific artifacts** for different architectures  
- **Unified API** abstractions hiding platform differences

**Sources:** [nd4j/nd4j-serde/nd4j-arrow/pom.xml:68-89](), [nd4j/nd4j-serde/nd4j-arrow/pom.xml:50-58]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/ops/declarable/generic/linalg/matrixDiagPart.cpp](libnd4j/include/ops/declarable/generic/linalg/matrixDiagPart.cpp)
- [libnd4j/include/ops/declarable/generic/nn/convo/conv2d.cpp](libnd4j/include/ops/declarable/generic/nn/convo/conv2d.cpp)
- [libnd4j/include/ops/declarable/generic/nn/convo/im2col.cpp](libnd4j/include/ops/declarable/generic/nn/convo/im2col.cpp)
- [libnd4j/include/ops/declarable/generic/parity_ops/expose.cpp](libnd4j/include/ops/declarable/generic/parity_ops/expose.cpp)
- [libnd4j/include/ops/declarable/generic/parity_ops/nth_element.cpp](libnd4j/include/ops/declarable/generic/parity_ops/nth_element.cpp)
- [libnd4j/include/ops/declarable/generic/random/random_crop.cpp](libnd4j/include/ops/declarable/generic/random/random_crop.cpp)
- [libnd4j/include/ops/declarable/generic/shape/reshape.cpp](libnd4j/include/ops/declarable/generic/shape/reshape.cpp)
- [libnd4j/include/ops/declarable/generic/shape/transpose.cpp](libnd4j/include/ops/declarable/generic/shape/transpose.cpp)
- [libnd4j/include/ops/declarable/generic/transforms/mirrorPad.cpp](libnd4j/include/ops/declarable/generic/transforms/mirrorPad.cpp)
- [libnd4j/include/ops/declarable/generic/transforms/pad.cpp](libnd4j/include/ops/declarable/generic/transforms/pad.cpp)
- [libnd4j/include/ops/declarable/helpers/cpu/image_draw_bounding_boxes.cpp](libnd4j/include/ops/declarable/helpers/cpu/image_draw_bounding_boxes.cpp)
- [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp](libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp)
- [libnd4j/include/ops/declarable/helpers/cuda/image_draw_bounding_boxes.cu](libnd4j/include/ops/declarable/helpers/cuda/image_draw_bounding_boxes.cu)
- [libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu](libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu)
- [libnd4j/include/ops/declarable/helpers/image_resize.h](libnd4j/include/ops/declarable/helpers/image_resize.h)
- [libnd4j/include/ops/declarable/helpers/s_t_b.h](libnd4j/include/ops/declarable/helpers/s_t_b.h)
- [libnd4j/tests_cpu/layers_tests/ArrayOptionsTests.cpp](libnd4j/tests_cpu/layers_tests/ArrayOptionsTests.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests1.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests1.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests12.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests12.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests14.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests14.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests16.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests16.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests2.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests2.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests3.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests3.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests4.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests4.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests5.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests5.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests6.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests6.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests7.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests7.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests9.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests9.cpp)
- [libnd4j/tests_cpu/layers_tests/EmptyTests.cpp](libnd4j/tests_cpu/layers_tests/EmptyTests.cpp)
- [libnd4j/tests_cpu/layers_tests/JavaInteropTests.cpp](libnd4j/tests_cpu/layers_tests/JavaInteropTests.cpp)
- [libnd4j/tests_cpu/layers_tests/ParityOpsTests.cpp](libnd4j/tests_cpu/layers_tests/ParityOpsTests.cpp)
- [libnd4j/tests_cpu/layers_tests/ScalarTests.cpp](libnd4j/tests_cpu/layers_tests/ScalarTests.cpp)
- [libnd4j/tests_cpu/layers_tests/SingleDimTests.cpp](libnd4j/tests_cpu/layers_tests/SingleDimTests.cpp)
- [libnd4j/tests_cpu/layers_tests/ThreadsTests.cpp](libnd4j/tests_cpu/layers_tests/ThreadsTests.cpp)
- [platform-tests/bin/README.md](platform-tests/bin/README.md)

</details>



This document covers the comprehensive testing and validation framework used throughout the DeepLearning4J ecosystem to ensure correctness, performance, and reliability of both C++ and Java components. The testing infrastructure encompasses unit tests, integration tests, gradient validation, and cross-platform compatibility verification.

For information about the build and deployment pipeline that executes these tests, see [Build System](#2). For details about the core computational operations being tested, see [Core Libraries](#3).

## Testing Architecture Overview

The DeepLearning4J testing framework is built around a multi-layered architecture that validates functionality at different levels of abstraction, from low-level C++ operations to high-level Java APIs.

```mermaid
graph TB
    subgraph "Test Execution Layer"
        GoogleTest["Google Test Framework"]
        TestRunner["Test Runner"]
        CI["Continuous Integration"]
    end
    
    subgraph "Test Organization"
        DeclarableTests["DeclarableOpsTests*"]
        ImageTests["Image Processing Tests"]
        JavaInterop["JavaInteropTests"]
        ParityTests["ParityOpsTests"]
        ThreadTests["ThreadsTests"]
        EmptyTests["EmptyTests"]
    end
    
    subgraph "Validation Methods"
        NDArrayAssert["NDArray Equality"]
        StatusCheck["Status Code Validation"]
        GradCheck["Gradient Checking"]
        MemoryCheck["Memory Validation"]
        CrossPlatform["Cross-Platform Testing"]
    end
    
    subgraph "Core Components Under Test"
        LibND4J["libnd4j C++ Core"]
        Operations["Declarable Operations"]
        ImageOps["Image Operations"]
        MemoryMgmt["Memory Management"]
        JavaBridge["JNI Bridge"]
    end
    
    GoogleTest --> DeclarableTests
    GoogleTest --> ImageTests
    GoogleTest --> JavaInterop
    GoogleTest --> ParityTests
    
    DeclarableTests --> NDArrayAssert
    DeclarableTests --> StatusCheck
    ImageTests --> GradCheck
    
    NDArrayAssert --> LibND4J
    StatusCheck --> Operations
    GradCheck --> ImageOps
    MemoryCheck --> MemoryMgmt
    CrossPlatform --> JavaBridge
```

**Sources:** [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:34-40](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:33-37](), [libnd4j/tests_cpu/layers_tests/JavaInteropTests.cpp:1-20]()

## C++ Test Framework Structure

The C++ testing framework is organized around the Google Test framework with a hierarchical class structure that provides specialized testing capabilities for different components.

### Test Class Hierarchy

```mermaid
graph TD
    NDArrayTests["NDArrayTests<br/>Base Test Class"]
    
    DeclarableOpsTests10["DeclarableOpsTests10<br/>Operation Testing"]
    DeclarableOpsTests15["DeclarableOpsTests15<br/>Advanced Operations"]
    TypedTests["TypedDeclarableOpsTests10&lt;T&gt;<br/>Template Testing"]
    
    JavaInteropTests["JavaInteropTests<br/>JNI Bridge Testing"]
    ParityOpsTests["ParityOpsTests<br/>Cross-Platform Validation"]
    EmptyTests["EmptyTests<br/>Edge Case Testing"]
    ThreadsTests["ThreadsTests<br/>Concurrency Testing"]
    
    NDArrayTests --> DeclarableOpsTests10
    NDArrayTests --> DeclarableOpsTests15
    NDArrayTests --> TypedTests
    NDArrayTests --> JavaInteropTests
    NDArrayTests --> ParityOpsTests
    NDArrayTests --> EmptyTests
    NDArrayTests --> ThreadsTests
    
    TypedTests --> TestingTypes["TestingTypes<br/>double, float"]
```

**Sources:** [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:34-52](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:33-37](), [libnd4j/tests_cpu/layers_tests/JavaInteropTests.cpp:1-50]()

### Test Execution Workflow

The testing workflow follows a structured pattern from test definition through validation to result reporting:

```mermaid
graph LR
    TestDef["Test Definition<br/>TEST_F/TYPED_TEST"]
    
    subgraph "Setup Phase"
        ArrayCreate["NDArray Creation<br/>NDArrayFactory::create"]
        DataInit["Data Initialization<br/>linspace/assign"]
        OpSetup["Operation Setup<br/>ops::operation_name"]
    end
    
    subgraph "Execution Phase"
        OpEval["Operation Evaluation<br/>op.evaluate()"]
        StatusCheck["Status Validation<br/>ASSERT_EQ(Status::OK)"]
        ResultExtract["Result Extraction<br/>result.at(0)"]
    end
    
    subgraph "Validation Phase"
        ShapeCheck["Shape Validation<br/>isSameShape()"]
        ValueCheck["Value Validation<br/>equalsTo()"]
        MemoryCheck["Memory Validation<br/>Memory tracking"]
    end
    
    TestDef --> ArrayCreate
    ArrayCreate --> DataInit
    DataInit --> OpSetup
    OpSetup --> OpEval
    OpEval --> StatusCheck
    StatusCheck --> ResultExtract
    ResultExtract --> ShapeCheck
    ShapeCheck --> ValueCheck
    ValueCheck --> MemoryCheck
```

**Sources:** [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:54-67](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:53-62]()

## Test Categories and Coverage

### Declarable Operations Testing

The declarable operations tests form the core of the validation framework, covering mathematical operations, transformations, and neural network primitives.

| Test Suite | Coverage | Key Operations |
|------------|----------|---------------|
| `DeclarableOpsTests10` | Basic operations | `argmax`, `boolean_and`, `boolean_or`, `size_at` |
| `DeclarableOpsTests15` | Advanced operations | `normalize_moments`, `layer_norm`, `bitcast` |
| `DeclarableOpsTests11` | Loss functions | `log_loss_grad`, `cosine_distance_loss_grad` |
| `DeclarableOpsTests12` | Specialized ops | `transpose`, `cosine_distance_loss_grad` |

**Sources:** [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:54-130](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:39-51](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp:41-87]()

### Image Processing Operations

Image processing tests validate computer vision operations including resizing, padding, and bounding box operations:

```mermaid
graph TB
    ImageTests["Image Processing Tests"]
    
    subgraph "Resize Operations"
        BilinearResize["Bilinear Interpolation<br/>resizeBilinearFunctor_"]
        NearestResize["Nearest Neighbor<br/>resizeNearestNeighbor"]
        BicubicResize["Bicubic Interpolation<br/>resizeBicubic"]
    end
    
    subgraph "Transformation Tests"
        MirrorPad["Mirror Padding<br/>mirror_pad operation"]
        RegularPad["Regular Padding<br/>pad operation"]
        BoundingBox["Bounding Boxes<br/>image_draw_bounding_boxes"]
    end
    
    subgraph "Validation Methods"
        PixelAccuracy["Pixel-level Accuracy"]
        InterpolationValid["Interpolation Validation"]
        EdgeCaseTest["Edge Case Testing"]
    end
    
    ImageTests --> BilinearResize
    ImageTests --> MirrorPad
    ImageTests --> BoundingBox
    
    BilinearResize --> PixelAccuracy
    MirrorPad --> InterpolationValid
    BoundingBox --> EdgeCaseTest
```

**Sources:** [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp:48-67](), [libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu:56-77](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:133-145]()

### Gradient Validation Framework

The gradient checking framework validates automatic differentiation by comparing numerical and analytical gradients:

```mermaid
graph LR
    GradCheck["GradCheck Helper"]
    
    subgraph "Gradient Computation"
        Analytical["Analytical Gradients<br/>Automatic Differentiation"]
        Numerical["Numerical Gradients<br/>Finite Differences"]
    end
    
    subgraph "Validation Process"
        Comparison["Gradient Comparison"]
        Tolerance["Tolerance Checking"]
        ErrorReport["Error Reporting"]
    end
    
    GradCheck --> Analytical
    GradCheck --> Numerical
    Analytical --> Comparison
    Numerical --> Comparison
    Comparison --> Tolerance
    Tolerance --> ErrorReport
```

**Sources:** [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:25](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:23]()

## Validation Methods and Assertions

### NDArray Validation Framework

The testing framework provides comprehensive validation methods for N-dimensional arrays:

| Method | Purpose | Usage Example |
|--------|---------|---------------|
| `equalsTo()` | Value equality | `ASSERT_TRUE(expected.equalsTo(result))` |
| `isSameShape()` | Shape validation | `ASSERT_TRUE(exp.isSameShape(output))` |
| `isEmpty()` | Empty array check | `REQUIRE_TRUE(z->isEmpty())` |
| `lengthOf()` | Size validation | `ASSERT_EQ(25, array->lengthOf())` |

**Sources:** [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:66-67](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:60-61]()

### Status Code Validation

Operations return status codes that must be validated to ensure proper execution:

```cpp
// Status validation pattern from tests
ops::operation_name op;
auto result = op.evaluate({&input1, &input2});
ASSERT_EQ(sd::Status::OK, result.status());
```

**Sources:** [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:62](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:50]()

### Memory and Performance Validation

Memory tracking and performance validation ensure efficient resource usage:

```mermaid
graph TD
    MemoryValidation["Memory Validation"]
    
    subgraph "Memory Tracking"
        MemoryTracker["MemoryTracker::getInstance()"]
        Reset["reset()"]
        Summarize["summarize()"]
    end
    
    subgraph "Performance Metrics"
        Allocation["Allocation Tracking"]
        Deallocation["Deallocation Tracking"]
        LeakDetection["Memory Leak Detection"]
    end
    
    MemoryValidation --> MemoryTracker
    MemoryTracker --> Reset
    MemoryTracker --> Allocation
    MemoryTracker --> LeakDetection
    Reset --> Summarize
```

**Sources:** [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests1.cpp:60-62]()

## Cross-Platform Testing Infrastructure

### Multi-Backend Validation

The testing framework validates operations across different computational backends:

```mermaid
graph TB
    CrossPlatform["Cross-Platform Testing"]
    
    subgraph "CPU Backend Tests"
        CPUTests["CPU Operation Tests"]
        OpenBLAS["OpenBLAS Integration"]
        Threading["Multi-threading Tests"]
    end
    
    subgraph "CUDA Backend Tests"
        CUDATests["CUDA Operation Tests"]
        CuBLAS["cuBLAS Integration"]
        DeviceSync["Device Synchronization"]
    end
    
    subgraph "Validation Methods"
        ParityCheck["Result Parity Checking"]
        PerformanceComp["Performance Comparison"]
        MemoryComp["Memory Usage Comparison"]
    end
    
    CrossPlatform --> CPUTests
    CrossPlatform --> CUDATests
    
    CPUTests --> ParityCheck
    CUDATests --> ParityCheck
    Threading --> PerformanceComp
    DeviceSync --> MemoryComp
```

**Sources:** [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp:1-50](), [libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu:1-50](), [libnd4j/tests_cpu/layers_tests/ParityOpsTests.cpp:1-30]()

### Java Integration Testing

Java interoperability tests validate the JNI bridge and ensure seamless integration between C++ and Java components:

| Test Category | Validation Focus | Key Components |
|---------------|------------------|----------------|
| JNI Bridge | Data marshalling | Native method calls |
| Memory Management | Cross-language memory | Buffer synchronization |
| Type System | Data type consistency | Type conversion accuracy |
| Error Handling | Exception propagation | Error state management |

**Sources:** [libnd4j/tests_cpu/layers_tests/JavaInteropTests.cpp:1-100]()

## Test Execution and CI Integration

The testing framework integrates with the continuous integration pipeline to provide automated validation across multiple platforms and configurations. Tests are executed as part of the GitHub Actions workflows, ensuring that all changes are validated before integration.

**Sources:** [libnd4j/tests_cpu/layers_tests/ThreadsTests.cpp:1-50](), [libnd4j/tests_cpu/layers_tests/EmptyTests.cpp:1-50]()

---

# Page: C++ Declarable Operations Tests

# C++ Declarable Operations Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/ops/declarable/generic/linalg/matrixDiagPart.cpp](libnd4j/include/ops/declarable/generic/linalg/matrixDiagPart.cpp)
- [libnd4j/include/ops/declarable/generic/nn/convo/conv2d.cpp](libnd4j/include/ops/declarable/generic/nn/convo/conv2d.cpp)
- [libnd4j/include/ops/declarable/generic/nn/convo/im2col.cpp](libnd4j/include/ops/declarable/generic/nn/convo/im2col.cpp)
- [libnd4j/include/ops/declarable/generic/parity_ops/expose.cpp](libnd4j/include/ops/declarable/generic/parity_ops/expose.cpp)
- [libnd4j/include/ops/declarable/generic/parity_ops/nth_element.cpp](libnd4j/include/ops/declarable/generic/parity_ops/nth_element.cpp)
- [libnd4j/include/ops/declarable/generic/random/random_crop.cpp](libnd4j/include/ops/declarable/generic/random/random_crop.cpp)
- [libnd4j/include/ops/declarable/generic/shape/reshape.cpp](libnd4j/include/ops/declarable/generic/shape/reshape.cpp)
- [libnd4j/include/ops/declarable/generic/shape/transpose.cpp](libnd4j/include/ops/declarable/generic/shape/transpose.cpp)
- [libnd4j/include/ops/declarable/generic/transforms/mirrorPad.cpp](libnd4j/include/ops/declarable/generic/transforms/mirrorPad.cpp)
- [libnd4j/include/ops/declarable/generic/transforms/pad.cpp](libnd4j/include/ops/declarable/generic/transforms/pad.cpp)
- [libnd4j/include/ops/declarable/helpers/cpu/image_draw_bounding_boxes.cpp](libnd4j/include/ops/declarable/helpers/cpu/image_draw_bounding_boxes.cpp)
- [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp](libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp)
- [libnd4j/include/ops/declarable/helpers/cuda/image_draw_bounding_boxes.cu](libnd4j/include/ops/declarable/helpers/cuda/image_draw_bounding_boxes.cu)
- [libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu](libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu)
- [libnd4j/include/ops/declarable/helpers/image_resize.h](libnd4j/include/ops/declarable/helpers/image_resize.h)
- [libnd4j/include/ops/declarable/helpers/s_t_b.h](libnd4j/include/ops/declarable/helpers/s_t_b.h)
- [libnd4j/tests_cpu/layers_tests/ArrayOptionsTests.cpp](libnd4j/tests_cpu/layers_tests/ArrayOptionsTests.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests1.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests1.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests12.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests12.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests14.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests14.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests16.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests16.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests2.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests2.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests3.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests3.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests4.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests4.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests5.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests5.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests6.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests6.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests7.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests7.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests9.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests9.cpp)
- [libnd4j/tests_cpu/layers_tests/EmptyTests.cpp](libnd4j/tests_cpu/layers_tests/EmptyTests.cpp)
- [libnd4j/tests_cpu/layers_tests/JavaInteropTests.cpp](libnd4j/tests_cpu/layers_tests/JavaInteropTests.cpp)
- [libnd4j/tests_cpu/layers_tests/ParityOpsTests.cpp](libnd4j/tests_cpu/layers_tests/ParityOpsTests.cpp)
- [libnd4j/tests_cpu/layers_tests/ScalarTests.cpp](libnd4j/tests_cpu/layers_tests/ScalarTests.cpp)
- [libnd4j/tests_cpu/layers_tests/SingleDimTests.cpp](libnd4j/tests_cpu/layers_tests/SingleDimTests.cpp)
- [libnd4j/tests_cpu/layers_tests/ThreadsTests.cpp](libnd4j/tests_cpu/layers_tests/ThreadsTests.cpp)
- [platform-tests/bin/README.md](platform-tests/bin/README.md)

</details>



## Introduction

The C++ Declarable Operations Tests provide a comprehensive regression test suite for verifying the functionality of declarable operations in the libnd4j C++ library. These tests ensure that operations produce expected outputs for given inputs and validate both forward and backward pass computations across a wide range of numerical and data manipulation functions. This testing infrastructure is critical for maintaining the reliability of the core computational capabilities that underpin DeepLearning4J.

The test suite covers operations such as basic arithmetic (`add`, `multiply`), tensor operations (`tensormmul`), neural network primitives, image processing functions (`adjust_contrast`, `image_resize`), logical operations (`boolean_and`, `boolean_or`), and data transformations (`concat`, `transpose`). Each test validates both forward pass outputs and, where applicable, gradient computations for backward pass validation.

## Architecture and Organization

C++ Test Framework Architecture:

```mermaid
graph TD
    subgraph "libnd4j Core"
        NDArray["NDArray"]
        OpExecutioner["OpExecutioner"]
        DeclarableOp["DeclarableOp"]
        CustomOperations["CustomOperations.h"]
        Context["Context"]
    end
    
    subgraph "C++ Test Framework"
        NDArrayTests["NDArrayTests<br>(Base Test Class)"]
        DeclarableOpsTests10["DeclarableOpsTests10"]
        DeclarableOpsTests15["DeclarableOpsTests15"]
        GradCheck["helpers::GradCheck"]
        TestMacros["TEST_F, ASSERT_EQ"]
    end
    
    subgraph "Operation Validation"
        ForwardPass["Forward Pass<br>op.evaluate()"]
        BackwardPass["Backward Pass<br>Gradient Validation"]
        StatusCheck["sd::Status::OK"]
    end
    
    NDArrayTests --> DeclarableOpsTests10
    NDArrayTests --> DeclarableOpsTests15
    DeclarableOpsTests10 --> ForwardPass
    DeclarableOpsTests15 --> ForwardPass
    GradCheck --> BackwardPass
    ForwardPass --> StatusCheck
    BackwardPass --> StatusCheck
    DeclarableOp --> ForwardPass
    CustomOperations --> DeclarableOp
```

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:24-30](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:22-29]()

C++ Test Class Organization:

```mermaid
graph TD
    NDArrayTests["NDArrayTests<br>(testlayers.h)"]
    
    DeclarableOpsTests1["DeclarableOpsTests1<br>tensormmul, concat"]
    DeclarableOpsTests9["DeclarableOpsTests9<br>reduceStDevBP, concat_test"]
    DeclarableOpsTests10["DeclarableOpsTests10<br>Test_ArgMax, Test_And, MirrorPad_SGO"]
    DeclarableOpsTests11["DeclarableOpsTests11<br>log_loss_grad_test, listdiff"]
    DeclarableOpsTests12["DeclarableOpsTests12<br>cosine_distance_loss_grad"]
    DeclarableOpsTests15["DeclarableOpsTests15<br>Test_AdjustContrast, Test_BitCast"]
    DeclarableOpsTests16["DeclarableOpsTests16<br>scatter_upd, test_svd"]
    
    NDArrayTests --> DeclarableOpsTests1
    NDArrayTests --> DeclarableOpsTests9
    NDArrayTests --> DeclarableOpsTests10
    NDArrayTests --> DeclarableOpsTests11
    NDArrayTests --> DeclarableOpsTests12
    NDArrayTests --> DeclarableOpsTests15
    NDArrayTests --> DeclarableOpsTests16
```

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests1.cpp:42-48](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests9.cpp:34-38](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:34-40](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp:33-39](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests12.cpp:35-41](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:33-37](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests16.cpp:35-39]()

## Test Structure and Methodology

Each test class extends the `NDArrayTests` base class and contains multiple `TEST_F` methods. A typical test method follows this pattern for forward pass validation:

```mermaid
graph LR
    A["NDArrayFactory::create"] --> B["Expected Result Setup"]
    B --> C["ops::operation_name op"]
    C --> D["op.evaluate() or op.execute()"]
    D --> E["ASSERT_EQ(sd::Status::OK)"]
    E --> F["ASSERT_EQ(expected, *result)"]
```

Forward and Backward Pass Validation Flow:

```mermaid
graph TD
    subgraph "Forward Pass Testing"
        CreateInputs["NDArrayFactory::create<T>()"]
        SetupExpected["Expected NDArray Setup"]
        ExecuteOp["op.evaluate({inputs}, params, iArgs)"]
        CheckStatus["ASSERT_EQ(sd::Status::OK, result.status())"]
        VerifyOutput["ASSERT_TRUE(expected.equalsTo(result.at(0)))"]
    end
    
    subgraph "Backward Pass Testing"
        GradientSetup["Setup eps (gradient input)"]
        BackwardOp["ops::operation_bp op"]
        GradExecution["op.evaluate({input, eps})"]
        GradVerification["Verify gradient outputs"]
    end
    
    CreateInputs --> SetupExpected
    SetupExpected --> ExecuteOp
    ExecuteOp --> CheckStatus
    CheckStatus --> VerifyOutput
    
    VerifyOutput --> GradientSetup
    GradientSetup --> BackwardOp
    BackwardOp --> GradExecution
    GradExecution --> GradVerification
```

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:54-67](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:82-89]()

### Test Class Definition

Test classes are defined with a consistent structure extending `NDArrayTests`:

```cpp
class DeclarableOpsTests10 : public NDArrayTests {
 public:
  DeclarableOpsTests10() {
    printf("\n");
    fflush(stdout);
  }
};
```

Additionally, typed test cases support multiple data types:

```cpp
template <typename T>
class TypedDeclarableOpsTests10 : public NDArrayTests {
 public:
  TypedDeclarableOpsTests10() {
    printf("\n");
    fflush(stdout);
  }
};

typedef testing::Types<double, float> TestingTypes;
TYPED_TEST_CASE(TypedDeclarableOpsTests10, TestingTypes);
```

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:34-52]()

## Types of Operation Tests

### Basic Arithmetic Operations

Basic arithmetic operations like `ops::add` are tested to ensure correct numerical behavior:

```cpp
TEST_F(DeclarableOpsTests15, Test_Add_1) {
  auto x = NDArrayFactory::create<int>('c', {5}, {1, 1, 1, 1, 1});
  auto y = NDArrayFactory::create<int>('c', {5}, {1, 1, 1, 1, 1});
  auto e = NDArrayFactory::create<int>('c', {5}, {2, 2, 2, 2, 2});

  ops::add op;
  auto result = op.execute({&x, &y}, {&x}, {}, {}, {});
  ASSERT_EQ(sd::Status::OK, result);
  ASSERT_EQ(e, x);
}
```

The `ops::argmax` operation demonstrates typical reduction testing:

```cpp
TEST_F(DeclarableOpsTests10, Test_ArgMax_1) {
  auto x = NDArrayFactory::create<double>('c', {3, 3});
  auto e = NDArrayFactory::create<LongType>(8);

  x.linspace(1.0);

  ops::argmax op;
  auto result = op.evaluate({&x});
  ASSERT_EQ(sd::Status::OK, result.status());

  auto z = *result.at(0);
  ASSERT_EQ(e, z);
}
```

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:53-62](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:54-67]()

### Logical Operations

Boolean logic operations from the `ops` namespace ensure correct handling of true/false conditions:

| Test Name | C++ Operation | Input Values | Expected Output |
|-----------|---------------|--------------|-----------------|
| `Test_And_1` | `ops::boolean_and` | `{1,1,0,1}` AND `{0,0,0,1}` | `{0,0,0,1}` |
| `Test_Or_1` | `ops::boolean_or` | `{1,1,0,1}` OR `{0,0,0,1}` | `{1,1,0,1}` |
| `Test_Not_1` | `ops::boolean_not` | NOT `{true,true,false,true}` | `{false,false,true,false}` |

Example implementation showing forward pass validation:

```cpp
TEST_F(DeclarableOpsTests10, Test_And_1) {
  auto x = NDArrayFactory::create<double>('c', {4}, {1, 1, 0, 1});
  auto y = NDArrayFactory::create<double>('c', {4}, {0, 0, 0, 1});
  auto e = NDArrayFactory::create<double>('c', {4}, {0, 0, 0, 1});

  ops::boolean_and op;
  auto result = op.evaluate({&x, &y});
  ASSERT_EQ(sd::Status::OK, result.status());

  ASSERT_EQ(e, *result.at(0));
}
```

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:84-119]()

### Array Manipulation Operations

Tests for array manipulation verify operations like `ops::concat`:

```cpp
TEST_F(DeclarableOpsTests9, concat_test1) {
  auto x0 = NDArrayFactory::create<float>('c', {2, 3, 4});
  auto x1 = NDArrayFactory::create<float>('c', {2, 2, 4});
  auto x2 = NDArrayFactory::create<float>('c', {2, 1, 4});
  
  x0.linspace(1);
  x1.linspace(1);
  x2.linspace(1);

  ops::concat op;
  auto result = op.evaluate({&x0, &x1, &x2}, {}, {1});
  ASSERT_EQ(sd::Status::OK, result.status());
  auto output = result.at(0);
  ASSERT_EQ(exp, *output);
}
```

Additional array operations include `ops::Where`, `ops::unique`, and `ops::mirror_pad`:

```cpp
TEST_F(DeclarableOpsTests10, Where_SGO_Test_1) {
  auto input = NDArrayFactory::create<bool>('c', {3, 3}, 
    {true, false, false, true, true, false, true, true, true});
  auto exp = NDArrayFactory::create<LongType>('c', {6, 2}, 
    {0LL, 0LL, 1LL, 0LL, 1LL, 1LL, 2LL, 0LL, 2LL, 1LL, 2LL, 2LL});

  ops::Where op;
  auto res = op.evaluate({&input}, {}, {});
  ASSERT_TRUE(res.status() == sd::Status::OK);
  ASSERT_TRUE(exp.equalsTo(res.at(0)));
}
```

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests9.cpp:100-120](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:164-176]()

### Image Processing Operations

Image manipulation operations such as `ops::adjust_contrast` are tested with both CPU and CUDA implementations:

```cpp
TEST_F(DeclarableOpsTests15, Test_AdjustContrast_1) {
  auto x = new NDArray(NDArrayFactory::create<double>('c', {4, 4, 3}));
  auto factor = new NDArray(NDArrayFactory::create<double>(2.));
  
  x->linspace(1.);

  ops::adjust_contrast op;
  auto result = op.evaluate({x, factor}, {}, {}, {});
  ASSERT_EQ(sd::Status::OK, result.status());
  auto out = result.at(0);
  ASSERT_TRUE(e->equalsTo(out));
}
```

Image processing operations tested include:

| Operation | Test Class | Implementation Files |
|-----------|------------|---------------------|
| `ops::adjust_contrast` | `DeclarableOpsTests15` | CPU/CUDA helpers |
| `image_resize` | Various | `image_resize.cpp`, `image_resize.cu` |
| `ops::mirror_pad` | `DeclarableOpsTests10` | Transform helpers |
| `draw_bounding_boxes` | Image tests | `image_draw_bounding_boxes.cpp/.cu` |

The image resize functionality validates bilinear interpolation with both `LegacyScaler` and `HalfPixelScaler`:

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:91-108](), [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp:48-67](), [libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu:56-77]()

### Loss Functions and Gradients

Loss functions and their gradients are critical for neural network training. The C++ tests validate backward pass computations:

```cpp
TEST_F(DeclarableOpsTests11, log_loss_grad_test1) {
  NDArray labels('c', {2, 3, 4}, DOUBLE);
  NDArray predictions('c', {2, 3, 4}, DOUBLE);
  NDArray weights('c', {2, 3, 4}, DOUBLE);

  NDArray dLdpExp('c', {2, 3, 4}, 
    {-12.49997, -13.04346, -13.63635, -14.28571, ...});
  NDArray dLdwExp('c', {2, 3, 4}, 
    {3.21887, 4.96807, 6.10512, 6.80726, ...});
  NDArray dLdlExp('c', {2, 3, 4}, 
    {1.58903, 1.22117, 0.99621, 0.82911, ...});

  predictions.linspace(0.04, 0.04);
  labels.linspace(1);
  weights.assign(0.5);

  ops::log_loss_grad op;
  auto results = op.evaluate({&predictions, &weights, &labels}, {1e-7}, {0}, {});

  auto *dLdp = results.at(0);  // gradient w.r.t. predictions
  auto *dLdw = results.at(1);  // gradient w.r.t. weights  
  auto *dLdl = results.at(2);  // gradient w.r.t. labels

  ASSERT_TRUE(dLdpExp.equalsTo(dLdp));
  ASSERT_TRUE(dLdwExp.equalsTo(dLdw));
  ASSERT_TRUE(dLdlExp.equalsTo(dLdl));
}
```

Gradient validation operations include:

| Operation | Validates | Output Gradients |
|-----------|-----------|------------------|
| `ops::log_loss_grad` | Log loss backward pass | `dL/dPredictions`, `dL/dWeights`, `dL/dLabels` |
| `ops::cosine_distance_loss_grad` | Cosine distance backward pass | Distance gradients |
| `ops::standardize_bp` | Standardization backward pass | Input gradients |

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp:51-87](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:82-89]()

### Data Type and Format Conversions

Testing type conversions with `ops::bitcast` ensures data integrity across different data types:

```cpp
TEST_F(DeclarableOpsTests15, Test_BitCast_1) {
  auto x = NDArrayFactory::create<float>('c', {2, 2, 2});
  auto e = NDArrayFactory::create<double>('c', {2, 2}, {2., 512., 8192., 131072.032});
  x.linspace(1.);

  ops::bitcast op;
  auto result = op.evaluate({&x}, {(int)DOUBLE});
  ASSERT_EQ(sd::Status::OK, result.status());
  auto out = result.at(0);
  ASSERT_TRUE(e.equalsTo(out));
}
```

Type conversion operations tested:

| Operation | Source Type | Target Type | Validation |
|-----------|-------------|-------------|------------|
| `ops::bitcast` | `float` | `double` | Bit-level accuracy |
| `ops::cast` | `bool` | `LongType` | Type safety |
| Half-precision | `float16` | `LongType` | Precision handling |

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:286-296](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests16.cpp:159-167]()

## Common Testing Patterns

### NDArray Creation and Initialization

The tests use `NDArrayFactory` to create arrays with specific shapes, data types, and initial values:

```cpp
// Create array with specified shape and data type
auto x = NDArrayFactory::create<double>('c', {3, 3});

// Initialize with sequential values
x.linspace(1.0);

// Create array with specific values
auto y = NDArrayFactory::create<double>('c', {4}, {1, 1, 0, 1});

// Create typed arrays with explicit types
auto labels = NDArray('c', {2, 3, 4}, DOUBLE);
auto weights = NDArrayFactory::create<float>('c', {2, 1, 4});
```

Array ordering is specified with `'c'` (C-order) or `'f'` (Fortran-order), and data types include `DOUBLE`, `FLOAT32`, `INT32`, `LongType`, and `bool`.

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:55-58](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp:52-54]()

### Operation Execution

Operations are created from the `ops` namespace and executed using specific APIs:

```cpp
// Create operation instance
ops::argmax op;

// Forward pass evaluation
auto result = op.evaluate({&x});

// Execute with parameters: inputs, outputs, tArgs, iArgs, bArgs
auto result = op.execute({&x, &y}, {&z}, {}, {axis}, {});

// Evaluate with different parameter types
auto result = op.evaluate({&predictions, &weights, &labels}, {1e-7}, {0});
```

Execution methods:
- `evaluate()`: Returns `ResultSet` with status and outputs
- `execute()`: Direct execution with pre-allocated outputs
- Parameters: `tArgs` (float args), `iArgs` (int args), `bArgs` (bool args)

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:60-62](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp:73]()

### Result Verification

Results are verified using Google Test assertion macros with specific `sd::Status` checking:

```cpp
// Check operation status
ASSERT_EQ(sd::Status::OK, result.status());

// Get output from result
auto z = result.at(0);

// Compare with expected output
ASSERT_EQ(e, *z);
// or for floating point comparisons
ASSERT_TRUE(exp.equalsTo(z));
// or for shape verification
ASSERT_TRUE(exp.isSameShape(z));
```

Status verification patterns:
- `sd::Status::OK`: Successful execution
- `result.status()`: Operation execution status
- `result.at(0)`: First output NDArray
- Multiple outputs: `result.at(1)`, `result.at(2)`, etc.

Forward and backward pass verification:
```cpp
// Forward pass
ASSERT_EQ(sd::Status::OK, results.status());
auto *dLdp = results.at(0);  // gradient w.r.t. predictions
auto *dLdw = results.at(1);  // gradient w.r.t. weights
auto *dLdl = results.at(2);  // gradient w.r.t. labels

ASSERT_TRUE(dLdpExp.equalsTo(dLdp));
ASSERT_TRUE(dLdwExp.equalsTo(dLdw));
ASSERT_TRUE(dLdlExp.equalsTo(dLdl));
```

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:62-66](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp:75-86]()

## Testing Infrastructure

The C++ testing infrastructure provides comprehensive validation capabilities:

### Base Test Framework

```cpp
// Base class from testlayers.h
class NDArrayTests {
  // Common testing functionality
};

// Test fixture with TEST_F macro
class DeclarableOpsTests10 : public NDArrayTests {
 public:
  DeclarableOpsTests10() {
    printf("\n");
    fflush(stdout);
  }
};
```

### Typed Testing Support

```cpp
template <typename T>
class TypedDeclarableOpsTests10 : public NDArrayTests {
 public:
  TypedDeclarableOpsTests10() {
    printf("\n");
    fflush(stdout);
  }
};

typedef testing::Types<double, float> TestingTypes;
TYPED_TEST_CASE(TypedDeclarableOpsTests10, TestingTypes);
```

### Gradient Verification Infrastructure

The testing framework includes `helpers::GradCheck` for automatic gradient verification:

```cpp
#include <helpers/GradCheck.h>

// Gradient checking utilities validate backward pass implementations
```

### Test Execution Macros

- `TEST_F(TestClass, TestName)`: Standard test fixture
- `TYPED_TEST(TypedTestClass, TestName)`: Parameterized type testing  
- `ASSERT_EQ`, `ASSERT_TRUE`: Google Test assertions
- `ASSERT_EQ(sd::Status::OK, result.status())`: Status validation

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:42-52](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:22-26]()

## Test Coverage Examples

The C++ Declarable Operations Tests cover a comprehensive range of operations with forward and backward pass validation:

| Operation Category | C++ Operations | Test Classes | Validation Type |
|--------------------|----------------|--------------|-----------------|
| Basic Arithmetic | `ops::add`, `ops::multiply`, `ops::axpy` | `DeclarableOpsTests1`, `DeclarableOpsTests15` | Forward pass |
| Logical Operations | `ops::boolean_and`, `ops::boolean_or`, `ops::boolean_not` | `DeclarableOpsTests10` | Forward pass |
| Reduction Operations | `ops::argmax`, `ops::size_at`, `ops::reduce_stdev_bp` | `DeclarableOpsTests9`, `DeclarableOpsTests10` | Forward + backward |
| Array Manipulation | `ops::concat`, `ops::Where`, `ops::unique`, `ops::transpose` | `DeclarableOpsTests9`, `DeclarableOpsTests10` | Forward pass |
| Image Processing | `ops::adjust_contrast`, `ops::mirror_pad`, `image_resize` | `DeclarableOpsTests10`, `DeclarableOpsTests15` | Forward pass |
| Mathematical Functions | `ops::tf_atan2`, `ops::lgamma`, `ops::igamma` | `DeclarableOpsTests10` | Forward pass |
| Loss Functions | `ops::log_loss_grad`, `ops::cosine_distance_loss_grad` | `DeclarableOpsTests11`, `DeclarableOpsTests12` | Backward pass |
| Type Conversion | `ops::bitcast`, `ops::standardize`, `ops::cast` | `DeclarableOpsTests15`, `DeclarableOpsTests16` | Forward pass |
| Neural Network | `ops::layer_norm`, `ops::lstmBlock`, `ops::normalize_moments` | `DeclarableOpsTests15` | Forward + backward |

### Specific Test Method Names

Key test methods include:
- `Test_ArgMax_1`, `Test_ArgMax_2`
- `Test_And_1`, `Test_Or_1`, `Test_Not_1`  
- `MirrorPad_SGO_Test_1`, `Unique_SGO_Test_1`
- `Where_SGO_Test_1`, `WhereNP_SGO_Test_1`
- `log_loss_grad_test1` through `log_loss_grad_test9`
- `Test_AdjustContrast_1` through `Test_AdjustContrast_7`
- `Test_BitCast_1` through `Test_BitCast_7`

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests1.cpp](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests9.cpp](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp]()

## Test Execution Flow

C++ Declarable Operation Test Execution Sequence:

```mermaid
sequenceDiagram
    participant TestMethod as "TEST_F Method"
    participant NDArrayFactory as "NDArrayFactory"
    participant OpInstance as "ops::operation_name"
    participant Context as "Context/OpExecutioner"
    participant ResultSet as "ResultSet"
    participant Assertions as "ASSERT_* Macros"
    
    TestMethod->>NDArrayFactory: "create<T>('c', {shape}, data)"
    NDArrayFactory-->>TestMethod: "NDArray* inputs"
    TestMethod->>NDArrayFactory: "create expected results"
    NDArrayFactory-->>TestMethod: "NDArray* expected"
    TestMethod->>OpInstance: "ops::operation_name op"
    TestMethod->>OpInstance: "op.evaluate({&x, &y}, tArgs, iArgs)"
    OpInstance->>Context: "Execute operation with context"
    Context-->>OpInstance: "Computation results"
    OpInstance-->>TestMethod: "ResultSet with status"
    TestMethod->>ResultSet: "result.status(), result.at(0)"
    TestMethod->>Assertions: "ASSERT_EQ(sd::Status::OK, status)"
    TestMethod->>Assertions: "ASSERT_TRUE(expected.equalsTo(output))"
```

Forward and Backward Pass Testing Flow:

```mermaid
graph TD
    TestStart["TEST_F(DeclarableOpsTests, test_name)"]
    CreateInputs["NDArrayFactory::create inputs"]
    CreateExpected["Setup expected outputs"]
    ForwardOp["ops::operation forward_op"]
    ForwardExec["forward_op.evaluate()"]
    ForwardCheck["ASSERT_EQ(sd::Status::OK)"]
    BackwardOp["ops::operation_bp backward_op"]
    BackwardExec["backward_op.evaluate()"]
    GradCheck["Verify gradient outputs"]
    TestEnd["Test completion"]
    
    TestStart --> CreateInputs
    CreateInputs --> CreateExpected
    CreateExpected --> ForwardOp
    ForwardOp --> ForwardExec
    ForwardExec --> ForwardCheck
    ForwardCheck --> BackwardOp
    BackwardOp --> BackwardExec
    BackwardExec --> GradCheck
    GradCheck --> TestEnd
```

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:54-67](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp:72-86](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:82-89]()

## Implementation and Platform Coverage

The C++ tests verify operations across multiple platform implementations:

### CPU Implementation Testing
1. CPU Implementations tested:
   - [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp:125-154]() - `resizeBilinearFunctor_`
   - [libnd4j/include/ops/declarable/helpers/cpu/image_draw_bounding_boxes.cpp]()

### CUDA Implementation Testing  
2. CUDA Implementations tested:
   - [libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu:81-82]() - `resizeImage` kernel
   - [libnd4j/include/ops/declarable/helpers/cuda/image_draw_bounding_boxes.cu:33-35]() - `DefaultColorTable`

### Cross-Platform Validation

The test framework validates:
- CPU vs CUDA numerical accuracy
- Memory layout compatibility (`'c'` vs `'f'` ordering)
- Data type consistency across platforms
- Performance characteristics

Test classes coordinate to provide comprehensive coverage:
- `DeclarableOpsTests10`: Core operations (`Test_ArgMax_1`, `Test_And_1`)
- `DeclarableOpsTests15`: Advanced operations (`Test_AdjustContrast_1`, `Test_BitCast_1`) 
- Typed tests: Multi-precision validation (`double`, `float`)

The tests ensure operations behave identically across CPU and CUDA backends while maintaining numerical precision requirements.

## Conclusion

The Declarable Operations Tests form a critical component of the DeepLearning4J testing infrastructure. They ensure correctness of:

1. Core arithmetic and tensor operations
2. Neural network primitives
3. Data manipulation and transformation functions
4. Image processing operations
5. Loss functions and their gradients

This comprehensive test suite provides reliability and stability to the DeepLearning4J numerical computation foundation.

---

# Page: Image Processing and Computer Vision Operations

# Image Processing and Computer Vision Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libnd4j/include/ops/declarable/helpers/cpu/image_draw_bounding_boxes.cpp](libnd4j/include/ops/declarable/helpers/cpu/image_draw_bounding_boxes.cpp)
- [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp](libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp)
- [libnd4j/include/ops/declarable/helpers/cuda/image_draw_bounding_boxes.cu](libnd4j/include/ops/declarable/helpers/cuda/image_draw_bounding_boxes.cu)
- [libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu](libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu)
- [libnd4j/include/ops/declarable/helpers/image_resize.h](libnd4j/include/ops/declarable/helpers/image_resize.h)
- [libnd4j/include/ops/declarable/helpers/s_t_b.h](libnd4j/include/ops/declarable/helpers/s_t_b.h)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp)
- [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp](libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp)
- [libnd4j/tests_cpu/layers_tests/ThreadsTests.cpp](libnd4j/tests_cpu/layers_tests/ThreadsTests.cpp)
- [platform-tests/bin/README.md](platform-tests/bin/README.md)

</details>



This document covers the image processing and computer vision operations available in the DeepLearning4J ecosystem, focusing on image resizing algorithms, interpolation methods, and image manipulation utilities implemented in the libnd4j native library.

The operations covered here include various image resizing algorithms (bilinear, bicubic, nearest neighbor), coordinate transformation modes, and image drawing utilities. For general array transformations and broadcasting operations, see [Array Transforms and Broadcasting](#3.7).

## System Architecture

The image processing system is built on a multi-layered architecture that supports both CPU and CUDA implementations, with a common interface layer that abstracts the underlying computation backend.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        ResizeOps["Image Resize Operations<br/>resizeBilinearFunctor<br/>resizeNeighborFunctor<br/>resizeBicubicFunctor"]
        DrawOps["Drawing Operations<br/>drawBoundingBoxesFunctor"]
    end
    
    subgraph "Algorithm Layer"
        InterpolationKernels["Interpolation Kernels<br/>KeysCubicKernelFunc<br/>LanczosKernelFunc<br/>GaussianKernelFunc"]
        CoordTransforms["Coordinate Transforms<br/>LegacyScaler<br/>HalfPixelScaler<br/>HalfPixelScalerNN"]
        ResizeMethods["Resize Methods<br/>kResizeBilinear<br/>kResizeNearest<br/>kResizeBicubic"]
    end
    
    subgraph "Data Structures"
        ImageResizerState["ImageResizerState<br/>calculateResizeScale<br/>validateAndCalculateOutputSize"]
        BilinearData["BilinearInterpolationData<br/>bottomIndex<br/>topIndex<br/>interpolarValue"]
        WeightsIndices["WeightsAndIndices<br/>_weight0-3<br/>_index0-3<br/>_advance"]
    end
    
    subgraph "Backend Implementation"
        CPUImpl["CPU Implementation<br/>libnd4j/helpers/cpu/image_resize.cpp<br/>libnd4j/helpers/cpu/image_draw_bounding_boxes.cpp"]
        CUDAImpl["CUDA Implementation<br/>libnd4j/helpers/cuda/image_resize.cu<br/>libnd4j/helpers/cuda/image_draw_bounding_boxes.cu"]
    end
    
    ResizeOps --> InterpolationKernels
    ResizeOps --> CoordTransforms
    ResizeOps --> ResizeMethods
    DrawOps --> ImageResizerState
    
    InterpolationKernels --> ImageResizerState
    CoordTransforms --> BilinearData
    ResizeMethods --> WeightsIndices
    
    ImageResizerState --> CPUImpl
    ImageResizerState --> CUDAImpl
    BilinearData --> CPUImpl
    BilinearData --> CUDAImpl
    WeightsIndices --> CPUImpl
    WeightsIndices --> CUDAImpl
```

Sources: [libnd4j/include/ops/declarable/helpers/image_resize.h:24-583](), [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp:44-779](), [libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu:45-578]()

## Image Resizing Operations

The image resizing system provides multiple interpolation algorithms and coordinate transformation modes to handle different use cases and quality requirements.

### Resize Methods and Algorithms

```mermaid
graph LR
    subgraph "Resize Methods Enum"
        kResizeBilinear["kResizeBilinear = 0"]
        kResizeNearest["kResizeNearest = 1"]
        kResizeBicubic["kResizeBicubic = 2"]
        kResizeArea["kResizeArea = 3"]
        kResizeGaussian["kResizeGaussian = 4"]
        kResizeLanczos3["kResizeLanczos3 = 5"]
        kResizeLanczos5["kResizeLanczos5 = 6"]
        kResizeMitchellcubic["kResizeMitchellcubic = 7"]
    end
    
    subgraph "Implementation Functions"
        resizeBilinearFunctor["resizeBilinearFunctor<br/>CPU & CUDA variants"]
        resizeNeighborFunctor["resizeNeighborFunctor<br/>CPU & CUDA variants"]
        resizeBicubicFunctor["resizeBicubicFunctor<br/>CPU & CUDA variants"]
    end
    
    subgraph "Kernel Functions"
        KeysCubic["KeysCubicKernelFunc<br/>calc_less1pt0<br/>calc_less2pt0"]
        Lanczos["LanczosKernelFunc<br/>radius-based sinc"]
        Gaussian["GaussianKernelFunc<br/>exp(-x²/2σ²)"]
        Mitchell["MitchellCubicKernelFunc<br/>non-interpolating filter"]
    end
    
    kResizeBilinear --> resizeBilinearFunctor
    kResizeNearest --> resizeNeighborFunctor
    kResizeBicubic --> resizeBicubicFunctor
    kResizeBicubic --> KeysCubic
    kResizeGaussian --> Gaussian
    kResizeLanczos3 --> Lanczos
    kResizeLanczos5 --> Lanczos
    kResizeMitchellcubic --> Mitchell
```

Sources: [libnd4j/include/ops/declarable/helpers/image_resize.h:44-56](), [libnd4j/include/ops/declarable/helpers/image_resize.h:266-279](), [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp:125-169]()

### Coordinate Transformation and Scaling

The system supports different coordinate transformation modes that determine how pixel coordinates in the resized image map to coordinates in the original image.

| Transformation Mode | Formula | Use Case |
|---------------------|---------|----------|
| `ASYMMETRIC` | `original = resized * inv_scale` | Legacy compatibility, simple scaling |
| `HALF_PIXEL` | `original = (resized + 0.5) * inv_scale - 0.5` | Standard half-pixel centering |
| `HALF_PIXEL_NN` | `original = (resized + 0.5) * inv_scale` | Half-pixel for nearest neighbor |

The coordinate transformation is implemented through scaler classes:

```mermaid
graph TB
    subgraph "Scaler Classes"
        LegacyScaler["LegacyScaler<br/>operator()(i, scale)<br/>return i * scale"]
        HalfPixelScaler["HalfPixelScaler<br/>operator()(i, scale)<br/>return (i + 0.5) * scale - 0.5"]
        HalfPixelScalerNN["HalfPixelScalerNN<br/>operator()(i, scale)<br/>return (i + 0.5) * scale"]
    end
    
    subgraph "Nearest Mode Enum"
        FLOOR["FLOOR = 0"]
        ROUND_PREFER_FLOOR["ROUND_PREFER_FLOOR = 1"]
        ROUND_PREFER_CEIL["ROUND_PREFER_CEIL = 2"]
        CEIL["CEIL = 3"]
    end
    
    subgraph "Coordinate Mode Enum"
        ASYMMETRIC["ASYMMETRIC = 0"]
        HALF_PIXEL["HALF_PIXEL = 1"]
        HALF_PIXEL_NN_MODE["HALF_PIXEL_NN = 2"]
    end
    
    ASYMMETRIC --> LegacyScaler
    HALF_PIXEL --> HalfPixelScaler
    HALF_PIXEL_NN_MODE --> HalfPixelScalerNN
    
    HalfPixelScalerNN --> FLOOR
    HalfPixelScalerNN --> ROUND_PREFER_FLOOR
    HalfPixelScalerNN --> ROUND_PREFER_CEIL
    HalfPixelScalerNN --> CEIL
```

Sources: [libnd4j/include/ops/declarable/helpers/image_resize.h:78-83](), [libnd4j/include/ops/declarable/helpers/image_resize.h:66-71](), [libnd4j/include/ops/declarable/helpers/image_resize.h:299-367]()

### Bilinear Interpolation Implementation

The bilinear interpolation algorithm uses precomputed weights and indices for efficient processing:

```mermaid
graph TB
    subgraph "BilinearInterpolationData Structure"
        bottomIndex["bottomIndex<br/>LongType"]
        topIndex["topIndex<br/>LongType"]
        interpolarValue["interpolarValue<br/>double"]
    end
    
    subgraph "Computation Flow"
        computeWeights["computeInterpolationWeights<br/>Template<Scaler>"]
        resizeImage["resizeImage_<br/>Template<T,Z>"]
        computeBilinear["computeBilinear lambda<br/>topLeft, topRight<br/>bottomLeft, bottomRight"]
    end
    
    subgraph "Platform Kernels"
        CPUKernel["CPU: resizeImage_<br/>PRAGMA_THREADS_FOR"]
        CUDAKernel["CUDA: resizeImageKernel<br/><<<grid, block>>>"]
    end
    
    bottomIndex --> computeWeights
    topIndex --> computeWeights
    interpolarValue --> computeWeights
    
    computeWeights --> resizeImage
    resizeImage --> computeBilinear
    
    computeBilinear --> CPUKernel
    computeBilinear --> CUDAKernel
```

The bilinear interpolation formula computes the output pixel as:
```
top = topLeft + (topRight - topLeft) * xVal
bottom = bottomLeft + (bottomRight - bottomLeft) * xVal
result = top + (bottom - top) * yVal
```

Sources: [libnd4j/include/ops/declarable/helpers/image_resize.h:422-428](), [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp:81-123](), [libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu:88-119]()

## Image Drawing Operations

The system provides functionality to draw bounding boxes on images for computer vision applications.

### Bounding Box Drawing Architecture

```mermaid
graph TB
    subgraph "Drawing Function Interface"
        drawBoundingBoxesFunctor["drawBoundingBoxesFunctor<br/>LaunchContext*<br/>NDArray* images<br/>NDArray* boxes<br/>NDArray* colors<br/>NDArray* output"]
    end
    
    subgraph "Color Management"
        DefaultColorTable["DefaultColorTable<br/>10 predefined colors<br/>RGBA format"]
        ColorTable["ColorTable_t<br/>vector<vector<float>>"]
    end
    
    subgraph "Implementation Variants"
        CPUDrawing["CPU: drawBoundingBoxesH<br/>PRAGMA_THREADS_FOR"]
        CUDADrawing["CUDA: drawBoundingBoxesKernel<br/><<<grid, block>>>"]
    end
    
    subgraph "Box Drawing Logic"
        BoxCoords["Box Coordinates<br/>y_start, x_start<br/>y_end, x_end"]
        LineDrawing["Line Drawing<br/>Upper, Bottom<br/>Left, Right lines"]
        ColorMapping["Color Mapping<br/>boxIndex % colorTableLen"]
    end
    
    drawBoundingBoxesFunctor --> DefaultColorTable
    drawBoundingBoxesFunctor --> ColorTable
    DefaultColorTable --> CPUDrawing
    DefaultColorTable --> CUDADrawing
    
    CPUDrawing --> BoxCoords
    CUDADrawing --> BoxCoords
    BoxCoords --> LineDrawing
    LineDrawing --> ColorMapping
```

The default color table includes 10 predefined colors:
- Yellow, Blue, Red, Lime, Purple, Olive, Maroon, Navy Blue, Aqua, Fuchsia

Sources: [libnd4j/include/ops/declarable/helpers/cpu/image_draw_bounding_boxes.cpp:65-154](), [libnd4j/include/ops/declarable/helpers/cuda/image_draw_bounding_boxes.cu:32-174]()

## Testing and Validation Framework

The image processing operations are extensively tested through the C++ test suite with comprehensive validation scenarios.

### Test Coverage Architecture

```mermaid
graph TB
    subgraph "Test Classes"
        DeclarableOpsTests10["DeclarableOpsTests10<br/>Basic operations<br/>ArgMax, Boolean ops"]
        DeclarableOpsTests11["DeclarableOpsTests11<br/>ImageResizeBicubic tests<br/>Log loss gradients"]
        DeclarableOpsTests15["DeclarableOpsTests15<br/>Contrast adjustment<br/>BitCast operations"]
    end
    
    subgraph "Image Resize Tests"
        BilinearTests["Bilinear Interpolation<br/>Input validation<br/>Output verification"]
        BicubicTests["Bicubic Interpolation<br/>Quality assessment<br/>Performance validation"]
        NearestTests["Nearest Neighbor<br/>Coordinate accuracy<br/>Mode validation"]
    end
    
    subgraph "Drawing Tests"
        BoundingBoxTests["Bounding Box Drawing<br/>Color table validation<br/>Coordinate mapping"]
        ContrastTests["Contrast Adjustment<br/>adjust_contrast<br/>adjust_contrast_v2"]
    end
    
    DeclarableOpsTests10 --> BilinearTests
    DeclarableOpsTests11 --> BicubicTests
    DeclarableOpsTests15 --> ContrastTests
    
    BilinearTests --> NearestTests
    BicubicTests --> BoundingBoxTests
```

Key test patterns include:
- Input/output shape validation
- Numerical accuracy verification  
- Performance benchmarking across CPU/CUDA
- Edge case handling (empty images, single pixels)
- Color space transformations

Sources: [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests10.cpp:459-480](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests11.cpp:459-480](), [libnd4j/tests_cpu/layers_tests/DeclarableOpsTests15.cpp:91-284]()

## Performance Optimization

The implementation includes several optimization strategies for both CPU and GPU execution:

### CPU Optimizations
- **Threading**: Uses `PRAGMA_THREADS_FOR` for parallel processing across batches and spatial dimensions
- **Memory Layout**: Optimized for cache-friendly access patterns with row-major ordering
- **SIMD**: Leverages vectorized operations where possible through template specializations

### CUDA Optimizations  
- **Kernel Design**: Uses 2D/3D thread blocks for spatial locality
- **Memory Coalescing**: Ensures aligned memory access patterns for GPU efficiency
- **Shared Memory**: Utilizes shared memory for frequently accessed interpolation weights

Sources: [libnd4j/include/ops/declarable/helpers/cpu/image_resize.cpp:99-123](), [libnd4j/include/ops/declarable/helpers/cuda/image_resize.cu:94-119]()

---

# Page: Advanced Components

# Advanced Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/SequenceLearningAlgorithm.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/SequenceLearningAlgorithm.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/BatchItem.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/BatchItem.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/CBOW.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/CBOW.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/SkipGram.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/SkipGram.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DBOW.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DBOW.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DM.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DM.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectors.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectors.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/sequencevectors/SequenceVectors.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/sequencevectors/SequenceVectors.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/word2vec/VocabWord.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/word2vec/VocabWord.java)
- [libnd4j/include/loops/scalar_bool.h](libnd4j/include/loops/scalar_bool.h)
- [libnd4j/include/ops/declarable/generic/nlp/cbow.cpp](libnd4j/include/ops/declarable/generic/nlp/cbow.cpp)
- [libnd4j/include/ops/declarable/generic/nlp/skipgram.cpp](libnd4j/include/ops/declarable/generic/nlp/skipgram.cpp)
- [libnd4j/include/ops/declarable/generic/nn/xw_plus_b.cpp](libnd4j/include/ops/declarable/generic/nn/xw_plus_b.cpp)
- [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp](libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp)
- [platform-tests/src/test/java/org/datavec/jdbc/impl/JDBCRecordReaderTest.java](platform-tests/src/test/java/org/datavec/jdbc/impl/JDBCRecordReaderTest.java)
- [platform-tests/src/test/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectorsTest.java](platform-tests/src/test/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectorsTest.java)

</details>



This document covers specialized components in the DeepLearning4J ecosystem that implement advanced natural language processing capabilities and sophisticated numerical operations. The primary focus is on word embedding algorithms (CBOW, SkipGram), paragraph vector implementations (DBOW, DM), and their corresponding native computational kernels.

For information about core neural network operations and standard layers, see [Core Libraries](#3). For details about the build system and platform-specific optimizations, see [Build System](#2).

## NLP Embeddings Architecture

The DeepLearning4J NLP embedding system is built on a multi-layered architecture that separates high-level learning algorithms from low-level computational kernels. The system supports both element-level embeddings (words) and sequence-level embeddings (paragraphs/documents).

```mermaid
graph TB
    subgraph "High-Level APIs"
        Word2Vec["Word2Vec<br/>org.deeplearning4j.models.word2vec.Word2Vec"]
        ParagraphVectors["ParagraphVectors<br/>org.deeplearning4j.models.paragraphvectors.ParagraphVectors"]
        SequenceVectors["SequenceVectors<T><br/>org.deeplearning4j.models.sequencevectors.SequenceVectors"]
    end
    
    subgraph "Learning Algorithms"
        ElementsLearning["ElementsLearningAlgorithm<T><br/>Interface"]
        SequenceLearning["SequenceLearningAlgorithm<T><br/>Interface"]
        CBOW["CBOW<T><br/>Continuous Bag of Words"]
        SkipGram["SkipGram<T><br/>Skip-Gram Model"]
        DBOW["DBOW<T><br/>Distributed Bag of Words"]
        DM["DM<T><br/>Distributed Memory"]
    end
    
    subgraph "Data Structures"
        VocabWord["VocabWord<br/>Vocabulary Element"]
        BatchItem["BatchItem<T><br/>Training Batch Unit"]
        Sequence["Sequence<T><br/>Element Sequence"]
        VocabCache["VocabCache<T><br/>Vocabulary Storage"]
    end
    
    subgraph "Native Operations"
        CbowOp["cbow<br/>libnd4j/ops/declarable/generic/nlp/cbow.cpp"]
        SkipGramOp["skipgram<br/>libnd4j/ops/declarable/generic/nlp/skipgram.cpp"]
        SgCbHelpers["sg_cb helpers<br/>libnd4j/ops/declarable/helpers/cpu/sg_cb.cpp"]
    end
    
    Word2Vec --> ElementsLearning
    ParagraphVectors --> SequenceLearning
    ParagraphVectors --> ElementsLearning
    SequenceVectors --> SequenceLearning
    SequenceVectors --> ElementsLearning
    
    ElementsLearning --> CBOW
    ElementsLearning --> SkipGram
    SequenceLearning --> DBOW
    SequenceLearning --> DM
    
    CBOW --> BatchItem
    SkipGram --> BatchItem
    DBOW --> SkipGram
    DM --> CBOW
    
    CBOW --> CbowOp
    SkipGram --> SkipGramOp
    CbowOp --> SgCbHelpers
    SkipGramOp --> SgCbHelpers
    
    VocabWord --> VocabCache
    Sequence --> VocabWord
    BatchItem --> VocabWord
```

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/sequencevectors/SequenceVectors.java:73-87](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectors.java:73-74](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/SequenceLearningAlgorithm.java:34-73]()

## Word Embedding Algorithms

### CBOW (Continuous Bag of Words)

The CBOW algorithm predicts a target word from its surrounding context words. The implementation uses a hierarchical softmax approach with negative sampling for efficient training.

#### CBOW Architecture Flow

```mermaid
graph LR
    ContextWords["Context Words<br/>int[] windowWords"]
    TargetWord["Target Word<br/>T currentWord"]
    Syn0["syn0<br/>Word Embeddings"]
    Syn1["syn1<br/>Hierarchical Softmax"]
    Syn1Neg["syn1Neg<br/>Negative Sampling"]
    
    BatchItem_CBOW["BatchItem<T><br/>word, windowWords, statuses,<br/>randomValue, alpha"]
    CbowBatch["List<BatchItem<T>><br/>Training Batch"]
    
    CbowRound["CbowRound<br/>Native Operation"]
    CbowInference["CbowInference<br/>Native Operation"]
    
    ContextWords --> BatchItem_CBOW
    TargetWord --> BatchItem_CBOW
    BatchItem_CBOW --> CbowBatch
    
    CbowBatch --> CbowRound
    CbowBatch --> CbowInference
    
    CbowRound --> Syn0
    CbowRound --> Syn1
    CbowRound --> Syn1Neg
    
    CbowInference --> Syn0
    CbowInference --> Syn1
    CbowInference --> Syn1Neg
```

The CBOW implementation processes batches of training items through the `doExec` method, which handles both single items and batch processing:

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/CBOW.java:210-436](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/BatchItem.java:32-147]()

### SkipGram Algorithm

The SkipGram algorithm predicts context words from a given target word. It operates by iterating through word pairs and applying hierarchical softmax or negative sampling.

#### SkipGram Processing Pipeline

```mermaid
graph TB
    TargetWord["Target Word<br/>T word"]
    ContextWord["Context Word<br/>T lastWord"]
    
    BatchItem_SG["BatchItem<T><br/>word, lastWord,<br/>randomValue, alpha"]
    SkipGramBatch["List<BatchItem<T>><br/>SkipGram Batch"]
    
    subgraph "Native Operations"
        SkipGramRound["SkipGramRound<br/>Batch Training"]
        SkipGramInference["SkipGramInference<br/>Single Item Training"]
    end
    
    subgraph "Helper Functions"
        SkipGramBatchExec["skipgramBatchExec_<br/>CPU Implementation"]
        DoSkipGramLoop["doSkipGramLoop_<br/>Training Loop"]
        HSoftmax["hSoftmax_<br/>Hierarchical Softmax"]
        NSampling["nSampling_<br/>Negative Sampling"]
    end
    
    TargetWord --> BatchItem_SG
    ContextWord --> BatchItem_SG
    BatchItem_SG --> SkipGramBatch
    
    SkipGramBatch --> SkipGramRound
    BatchItem_SG --> SkipGramInference
    
    SkipGramRound --> SkipGramBatchExec
    SkipGramInference --> DoSkipGramLoop
    
    SkipGramBatchExec --> DoSkipGramLoop
    DoSkipGramLoop --> HSoftmax
    DoSkipGramLoop --> NSampling
```

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/SkipGram.java:308-511](), [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp:432-536]()

## Paragraph Vector Algorithms

### DBOW (Distributed Bag of Words)

DBOW learns paragraph representations by predicting words within the paragraph from the paragraph vector. It extends the SkipGram algorithm to include document-level embeddings.

```mermaid
graph TD
    Document["Document/Paragraph<br/>Sequence<T> sequence"]
    Labels["Paragraph Labels<br/>List<T> labels"]
    Words["Document Words<br/>List<T> sentence"]
    
    DBOW_Algo["DBOW<T><br/>SequenceLearningAlgorithm"]
    SkipGram_Internal["SkipGram<T><br/>Internal ELA"]
    
    subgraph "Training Process"
        SubSampling["applySubsampling<br/>Word Frequency Filtering"]
        LabelWordPairs["Label-Word Pairs<br/>BatchItem<T> creation"]
        SkipGramExec["SkipGram.doExec<br/>Training Execution"]
    end
    
    InferenceVector["Inference Vector<br/>INDArray inferenceVector"]
    
    Document --> DBOW_Algo
    Labels --> DBOW_Algo
    DBOW_Algo --> SkipGram_Internal
    
    Document --> SubSampling
    SubSampling --> Words
    Words --> LabelWordPairs
    Labels --> LabelWordPairs
    
    LabelWordPairs --> SkipGramExec
    InferenceVector --> SkipGramExec
```

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DBOW.java:124-173](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DBOW.java:183-249]()

### DM (Distributed Memory)

DM learns paragraph representations by predicting words from both the paragraph vector and surrounding context words, similar to CBOW but with additional paragraph context.

```mermaid
graph LR
    Document["Document<br/>Sequence<T>"]
    ContextWindow["Context Window<br/>Surrounding Words"]
    Labels["Paragraph Labels<br/>Document Identifiers"]
    
    DM_Algo["DM<T><br/>SequenceLearningAlgorithm"]
    CBOW_Internal["CBOW<T><br/>Internal ELA"]
    
    subgraph "DM Training"
        WindowExtraction["Window Extraction<br/>dm() method"]
        LabelAppending["Label Appending<br/>Add paragraph labels"]
        CbowExecution["CBOW Execution<br/>cbow.doExec()"]
    end
    
    InferenceVector["Inference Vector<br/>Random Initialization"]
    
    Document --> DM_Algo
    ContextWindow --> WindowExtraction
    Labels --> LabelAppending
    
    DM_Algo --> CBOW_Internal
    WindowExtraction --> LabelAppending
    LabelAppending --> CbowExecution
    
    InferenceVector --> CbowExecution
```

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DM.java:127-181](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DM.java:189-257]()

## Native Operation Implementation

The core computational kernels for NLP operations are implemented in C++ for optimal performance. These operations handle the mathematical computations for both training and inference.

### Native Operation Architecture

```mermaid
graph TB
    subgraph "Java Operations"
        CbowRound_Java["CbowRound<br/>Java Builder Pattern"]
        SkipGramRound_Java["SkipGramRound<br/>Java Builder Pattern"]
        CbowInference_Java["CbowInference<br/>Java Builder Pattern"]
        SkipGramInference_Java["SkipGramInference<br/>Java Builder Pattern"]
    end
    
    subgraph "Native Declarations"
        CbowOp_Native["CONFIGURABLE_OP_IMPL(cbow)<br/>libnd4j/ops/declarable/generic/nlp/cbow.cpp"]
        SkipGramOp_Native["CONFIGURABLE_OP_IMPL(skipgram)<br/>libnd4j/ops/declarable/generic/nlp/skipgram.cpp"]
        CbowInfOp_Native["CONFIGURABLE_OP_IMPL(cbow_inference)<br/>cbow.cpp:35-167"]
        SkipGramInfOp_Native["CONFIGURABLE_OP_IMPL(skipgram_inference)<br/>skipgram.cpp:33-139"]
    end
    
    subgraph "Helper Functions"
        CbowHelper["cbow_<br/>sg_cb.cpp:133-236"]
        SkipGramHelper["skipgram_<br/>sg_cb.cpp:246-311"]
        SkipGramBatchHelper["skipgramBatchExec_<br/>sg_cb.cpp:432-536"]
        HSoftmaxHelper["hSoftmax_<br/>sg_cb.cpp:34-79"]
        NSamplingHelper["nSampling_<br/>sg_cb.cpp:82-130"]
    end
    
    CbowRound_Java --> CbowOp_Native
    SkipGramRound_Java --> SkipGramOp_Native
    CbowInference_Java --> CbowInfOp_Native
    SkipGramInference_Java --> SkipGramInfOp_Native
    
    CbowOp_Native --> CbowHelper
    SkipGramOp_Native --> SkipGramHelper
    SkipGramOp_Native --> SkipGramBatchHelper
    
    CbowHelper --> HSoftmaxHelper
    CbowHelper --> NSamplingHelper
    SkipGramHelper --> HSoftmaxHelper
    SkipGramHelper --> NSamplingHelper
```

The native implementations use template specialization for different data types and include optimizations for hierarchical softmax and negative sampling:

Sources: [libnd4j/include/ops/declarable/generic/nlp/cbow.cpp:181-228](), [libnd4j/include/ops/declarable/generic/nlp/skipgram.cpp:154-195](), [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp:33-130]()

### Core Mathematical Operations

The helper functions implement the fundamental mathematical operations for word embedding training:

- **Hierarchical Softmax (`hSoftmax_`)**: Computes efficient softmax using binary tree structure
- **Negative Sampling (`nSampling_`)**: Implements negative sampling for computational efficiency  
- **Batch Processing**: Optimized batch execution for improved throughput

Sources: [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp:34-79](), [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp:82-130](), [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp:432-536]()

## Model Serialization and Management

The `WordVectorSerializer` provides comprehensive model serialization capabilities supporting both text and binary formats for different model types.

### Serialization Architecture

```mermaid
graph TB
    subgraph "Model Types"
        Word2Vec_Model["Word2Vec<br/>Word Embeddings"]
        ParagraphVectors_Model["ParagraphVectors<br/>Document Embeddings"]
        SequenceVectors_Model["SequenceVectors<T><br/>Generic Sequence Embeddings"]
    end
    
    subgraph "Serialization Methods"
        WriteWordVectors["writeWordVectors<br/>Text Format Output"]
        WriteBinary["writeParagraphVectorsBinary<br/>Binary Format Output"]
        WriteSequenceBinary["writeSequenceVectorsBinary<br/>Generic Binary Output"]
        WriteLookupTableBinary["writeLookupTableBinary<br/>Weight Matrix Serialization"]
    end
    
    subgraph "Deserialization Methods"
        ReadBinary["readParagraphVectorsBinary<br/>Binary Format Input"]
        ReadSequenceBinary["readSequenceVectorsBinary<br/>Generic Binary Input"]
        ReadWordVectorsBinary["readWordVectorsBinary<br/>Weight Matrix Loading"]
    end
    
    subgraph "Storage Formats"
        TextFormat["Text Format<br/>.txt files<br/>Human readable"]
        BinaryFormat["Binary Format<br/>.bin files<br/>Efficient storage"]
        NumpyFormat["NumPy Format<br/>Weight matrices<br/>Cross-platform"]
    end
    
    Word2Vec_Model --> WriteWordVectors
    ParagraphVectors_Model --> WriteBinary
    SequenceVectors_Model --> WriteSequenceBinary
    
    WriteBinary --> WriteLookupTableBinary
    WriteSequenceBinary --> WriteLookupTableBinary
    
    WriteLookupTableBinary --> NumpyFormat
    WriteWordVectors --> TextFormat
    WriteBinary --> BinaryFormat
    
    BinaryFormat --> ReadBinary
    BinaryFormat --> ReadSequenceBinary
    NumpyFormat --> ReadWordVectorsBinary
```

The serialization system handles vocabulary metadata, weight matrices, and configuration parameters, ensuring complete model recovery:

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java:228-291](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java:660-679](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java:496-619]()

## Advanced Numerical Operations

Beyond NLP-specific operations, the advanced components include specialized numerical operations for matrix computations and mathematical transformations.

### Specialized Matrix Operations

The `xw_plus_b` operation provides optimized linear transformation with bias addition, commonly used in neural network layers:

```mermaid
graph LR
    InputMatrix_X["Input Matrix X<br/>Shape: [m, n]"]
    WeightMatrix_W["Weight Matrix W<br/>Shape: [n, k]"]
    BiasVector_B["Bias Vector b<br/>Shape: [k] or [1, k]"]
    
    Transpose_Opts["Transpose Options<br/>aTranspose, bTranspose, cTranspose"]
    
    MatMul_Op["MmulHelper.mmul<br/>Matrix Multiplication<br/>X * W"]
    
    Bias_Addition["Bias Addition<br/>addiRowVector or addiColumnVector"]
    
    OutputMatrix_Z["Output Matrix Z<br/>Shape: [m, k]"]
    
    InputMatrix_X --> MatMul_Op
    WeightMatrix_W --> MatMul_Op
    Transpose_Opts --> MatMul_Op
    
    MatMul_Op --> Bias_Addition
    BiasVector_B --> Bias_Addition
    
    Bias_Addition --> OutputMatrix_Z
```

The operation supports transpose options for flexible matrix orientations and handles both row and column vector bias addition:

Sources: [libnd4j/include/ops/declarable/generic/nn/xw_plus_b.cpp:34-91](), [libnd4j/include/ops/declarable/generic/nn/xw_plus_b.cpp:115-158]()

### Boolean Scalar Operations

The scalar boolean transformation framework provides element-wise boolean operations on arrays with scalar values:

Sources: [libnd4j/include/loops/scalar_bool.h:47-148]()

---

# Page: NLP and Word Embeddings

# NLP and Word Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/SequenceLearningAlgorithm.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/SequenceLearningAlgorithm.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/BatchItem.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/BatchItem.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/CBOW.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/CBOW.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/SkipGram.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/SkipGram.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DBOW.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DBOW.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DM.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DM.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectors.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectors.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/sequencevectors/SequenceVectors.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/sequencevectors/SequenceVectors.java)
- [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/word2vec/VocabWord.java](deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/word2vec/VocabWord.java)
- [libnd4j/include/loops/scalar_bool.h](libnd4j/include/loops/scalar_bool.h)
- [libnd4j/include/ops/declarable/generic/nlp/cbow.cpp](libnd4j/include/ops/declarable/generic/nlp/cbow.cpp)
- [libnd4j/include/ops/declarable/generic/nlp/skipgram.cpp](libnd4j/include/ops/declarable/generic/nlp/skipgram.cpp)
- [libnd4j/include/ops/declarable/generic/nn/xw_plus_b.cpp](libnd4j/include/ops/declarable/generic/nn/xw_plus_b.cpp)
- [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp](libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp)
- [platform-tests/src/test/java/org/datavec/jdbc/impl/JDBCRecordReaderTest.java](platform-tests/src/test/java/org/datavec/jdbc/impl/JDBCRecordReaderTest.java)
- [platform-tests/src/test/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectorsTest.java](platform-tests/src/test/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectorsTest.java)

</details>



## Purpose and Scope

This document covers the natural language processing (NLP) components of DeepLearning4J, specifically focusing on word embeddings and paragraph vector implementations. The system provides Java APIs for training and using Word2Vec, Paragraph Vectors, and related embedding algorithms, backed by optimized C++ operations for performance.

For information about general neural network operations, see [Operations Framework](#3.5). For details about the underlying NDArray operations that power these implementations, see [NDArray Implementation and Data Structures](#3.2).

## Architecture Overview

The NLP and word embeddings system is organized in a multi-layered architecture that spans from high-level Java APIs down to optimized C++ kernels:

```mermaid
graph TB
    subgraph "Java API Layer"
        PV["ParagraphVectors"]
        SV["SequenceVectors&lt;T&gt;"]
        W2V["Word2Vec"]
        WVS["WordVectorSerializer"]
    end
    
    subgraph "Learning Algorithms"
        SLA["SequenceLearningAlgorithm&lt;T&gt;"]
        ELA["ElementsLearningAlgorithm&lt;T&gt;"]
        DBOW["DBOW&lt;T&gt;"]
        DM["DM&lt;T&gt;"]
        CBOW["CBOW&lt;T&gt;"]
        SG["SkipGram&lt;T&gt;"]
    end
    
    subgraph "Data Structures"
        VW["VocabWord"]
        BI["BatchItem&lt;T&gt;"]
        SEQ["Sequence&lt;T&gt;"]
        VC["VocabCache&lt;T&gt;"]
    end
    
    subgraph "C++ Operations"
        CBOWOP["CbowRound / CbowInference"]
        SGOP["SkipGramRound / SkipGramInference"]
        HELPERS["sg_cb.cpp helpers"]
    end
    
    PV --> SV
    SV --> SLA
    SV --> ELA
    SLA --> DBOW
    SLA --> DM
    ELA --> CBOW
    ELA --> SG
    
    DBOW --> CBOW
    DM --> CBOW
    
    CBOW --> BI
    SG --> BI
    CBOW --> VW
    SG --> VW
    
    CBOW --> CBOWOP
    SG --> SGOP
    CBOWOP --> HELPERS
    SGOP --> HELPERS
    
    SV --> VC
    VC --> VW
```

**Java API to C++ Operations Bridge**
This diagram shows how Java learning algorithms connect to optimized C++ operations for performance-critical computations.

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectors.java:1-73](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/sequencevectors/SequenceVectors.java:1-73](), [libnd4j/include/ops/declarable/generic/nlp/cbow.cpp:1-253](), [libnd4j/include/ops/declarable/generic/nlp/skipgram.cpp:1-219]()

## Learning Algorithms

The system implements several embedding algorithms through a hierarchical learning algorithm interface:

```mermaid
graph TB
    subgraph "Algorithm Hierarchy"
        SLA["SequenceLearningAlgorithm&lt;T&gt;"]
        ELA["ElementsLearningAlgorithm&lt;T&gt;"]
        
        DBOW["DBOW&lt;T&gt;<br/>Distributed Bag of Words"]
        DM["DM&lt;T&gt;<br/>Distributed Memory"]
        
        CBOW["CBOW&lt;T&gt;<br/>Continuous Bag of Words"]
        SG["SkipGram&lt;T&gt;<br/>Skip-Gram"]
    end
    
    subgraph "Training Process"
        VOCAB["buildVocab()"]
        PRETRAIN["pretrain()"]
        LEARN["learnSequence()"]
        INFER["inferSequence()"]
    end
    
    subgraph "C++ Operations"
        CBOWROUND["CbowRound"]
        CBOWINF["CbowInference"] 
        SGROUND["SkipGramRound"]
        SGINF["SkipGramInference"]
    end
    
    SLA --> DBOW
    SLA --> DM
    ELA --> CBOW
    ELA --> SG
    
    DBOW --> CBOW
    DM --> CBOW
    
    DBOW --> VOCAB
    DM --> VOCAB
    CBOW --> PRETRAIN
    SG --> PRETRAIN
    
    PRETRAIN --> LEARN
    LEARN --> INFER
    
    CBOW --> CBOWROUND
    CBOW --> CBOWINF
    SG --> SGROUND
    SG --> SGINF
```

**Algorithm Implementation and Execution Flow**
This shows how the different learning algorithms are structured and how they interact during training and inference.

### CBOW (Continuous Bag of Words)

The `CBOW` class implements the continuous bag of words algorithm that predicts a target word from its context window.

Key methods:
- `learnSequence()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/CBOW.java:169-193]()
- `doExec()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/CBOW.java:210-436]()
- `cbow()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/CBOW.java:438-471]()

### SkipGram

The `SkipGram` class implements the skip-gram algorithm that predicts context words from a target word.

Key methods:
- `learnSequence()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/SkipGram.java:204-228]()
- `doExec()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/SkipGram.java:308-511]()
- `skipGram()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/SkipGram.java:265-286]()

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/CBOW.java:53-516](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/SkipGram.java:56-512]()

## Paragraph Vector Algorithms

### DBOW (Distributed Bag of Words)

The `DBOW` class implements paragraph vectors using the distributed bag of words approach, which learns document representations by predicting words in the document.

Key implementation:
- Uses underlying `SkipGram` algorithm - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DBOW.java:56-63]()
- `dbow()` method - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DBOW.java:124-173]()

### DM (Distributed Memory)

The `DM` class implements paragraph vectors using the distributed memory approach, which learns document representations by predicting words given both context and document vector.

Key implementation:
- Uses underlying `CBOW` algorithm - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DM.java:62-67]()
- `dm()` method - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DM.java:127-181]()

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DBOW.java:46-263](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/sequence/DM.java:47-273]()

## High-Level APIs

### ParagraphVectors

The `ParagraphVectors` class extends `Word2Vec` and provides the main API for training and using paragraph vector models.

Key features:
- Inference methods: `inferVector()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectors.java:194-196]()
- Label extraction: `extractLabels()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectors.java:158-186]()
- Prediction: `predict()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectors.java:119-132]()

### SequenceVectors

The `SequenceVectors` class provides the base implementation for sequence-based vector models, supporting both element and sequence learning.

Key methods:
- `fit()` - Main training loop [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/sequencevectors/SequenceVectors.java:239-244]()
- `buildVocab()` - Vocabulary construction [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/sequencevectors/SequenceVectors.java:136-178]()

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/paragraphvectors/ParagraphVectors.java:73-92](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/sequencevectors/SequenceVectors.java:73-104]()

## Data Structures

### VocabWord

The `VocabWord` class represents individual vocabulary elements with their associated metadata:

```mermaid
graph LR
    subgraph "VocabWord Structure"
        VW["VocabWord"]
        WORD["word: String"]
        FREQ["elementFrequency: AtomicDouble"]
        INDEX["index: int"]
        CODES["codes: List&lt;Byte&gt;"]
        POINTS["points: List&lt;Integer&gt;"]
        LOCKED["locked: boolean"]
    end
    
    VW --> WORD
    VW --> FREQ
    VW --> INDEX
    VW --> CODES
    VW --> POINTS
    VW --> LOCKED
```

### BatchItem

The `BatchItem` class encapsulates training data for batch processing:

| Field | Type | Purpose |
|-------|------|---------|
| `word` | `T extends SequenceElement` | Target word for Skip-Gram or center word for CBOW |
| `lastWord` | `T extends SequenceElement` | Context word for Skip-Gram |
| `windowWords` | `int[]` | Context window indices for CBOW |
| `wordStatuses` | `boolean[]` | Locked status for each word in context |
| `randomValue` | `long` | Random seed for negative sampling |
| `alpha` | `double` | Learning rate for this batch item |

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/word2vec/VocabWord.java:42-145](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/learning/impl/elements/BatchItem.java:32-147]()

## C++ Backend Operations

The Java algorithms delegate performance-critical computations to optimized C++ operations:

### CBOW Operations

- `CbowRound` - Training operation [libnd4j/include/ops/declarable/generic/nlp/cbow.cpp:181-228]()
- `CbowInference` - Inference operation [libnd4j/include/ops/declarable/generic/nlp/cbow.cpp:35-167]()

### SkipGram Operations

- `SkipGramRound` - Training operation [libnd4j/include/ops/declarable/generic/nlp/skipgram.cpp:154-195]()
- `SkipGramInference` - Inference operation [libnd4j/include/ops/declarable/generic/nlp/skipgram.cpp:33-139]()

### Core C++ Helpers

The `sg_cb.cpp` file provides optimized implementations of core algorithms:

- `hSoftmax_()` - Hierarchical softmax [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp:34-79]()
- `nSampling_()` - Negative sampling [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp:83-130]()
- `cbow_()` - CBOW core implementation [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp:133-236]()
- `skipgram_()` - Skip-gram core implementation [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp:246-311]()

Sources: [libnd4j/include/ops/declarable/generic/nlp/cbow.cpp:1-253](), [libnd4j/include/ops/declarable/generic/nlp/skipgram.cpp:1-219](), [libnd4j/include/ops/declarable/helpers/cpu/sg_cb.cpp:33-311]()

## Training and Inference Workflow

```mermaid
graph TD
    subgraph "Training Workflow"
        START["Start Training"]
        VOCAB["Build Vocabulary<br/>VocabConstructor"]
        INIT["Initialize Learners<br/>initLearners()"]
        ITER["Iterate Sequences<br/>SequenceIterator"]
        BATCH["Create BatchItems<br/>addBatchItem()"]
        EXEC["Execute C++ Operations<br/>doExec()"]
        UPDATE["Update Weights<br/>syn0, syn1, syn1Neg"]
    end
    
    subgraph "Inference Workflow"
        INPUT["Input Text/Document"]
        TOKENIZE["Tokenize<br/>TokenizerFactory"]
        CONVERT["Convert to VocabWords"]
        INFER["Inference Algorithm<br/>inferVector()"]
        VECTOR["Output Vector<br/>INDArray"]
    end
    
    START --> VOCAB
    VOCAB --> INIT
    INIT --> ITER
    ITER --> BATCH
    BATCH --> EXEC
    EXEC --> UPDATE
    UPDATE --> ITER
    
    INPUT --> TOKENIZE
    TOKENIZE --> CONVERT
    CONVERT --> INFER
    INFER --> VECTOR
```

**Training and Inference Execution Flow**
This diagram shows the complete workflow from raw text input through vocabulary building, training, and inference.

### Serialization and Model Persistence

The `WordVectorSerializer` class handles model serialization:

- Binary format: `writeParagraphVectorsBinary()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java:626-632]()
- Text format: `writeWordVectors()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java:263-291]()
- Loading: `readParagraphVectorsBinary()` - [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java:640-655]()

Sources: [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/sequencevectors/SequenceVectors.java:239-327](), [deeplearning4j/deeplearning4j-nlp-parent/deeplearning4j-nlp/src/main/java/org/deeplearning4j/models/embeddings/loader/WordVectorSerializer.java:110-680]()