<!-- source: DeepWiki mcp.deepwiki.com · repo deeplearning4j/deeplearning4j · page 1 DeepLearning4J Overview · fetched 2026-11-19 -->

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

