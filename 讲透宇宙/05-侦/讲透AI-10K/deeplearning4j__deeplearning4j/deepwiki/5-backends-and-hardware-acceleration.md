<!-- source: DeepWiki mcp.deepwiki.com · repo deeplearning4j/deeplearning4j · page 5 Backends and Hardware Acceleration · fetched 2026-11-19 -->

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

