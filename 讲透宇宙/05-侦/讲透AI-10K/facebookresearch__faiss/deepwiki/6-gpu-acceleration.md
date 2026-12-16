<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/faiss · page 6 GPU Acceleration · fetched 2026-11-19 -->

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/thirdparty/fetch_rapids.cmake](cmake/thirdparty/fetch_rapids.cmake)
- [faiss/gpu/GpuCloner.cpp](faiss/gpu/GpuCloner.cpp)
- [faiss/gpu/GpuDistance.cu](faiss/gpu/GpuDistance.cu)
- [faiss/gpu/GpuIndex.cu](faiss/gpu/GpuIndex.cu)
- [faiss/gpu/GpuIndex.h](faiss/gpu/GpuIndex.h)
- [faiss/gpu/GpuIndexCagra.cu](faiss/gpu/GpuIndexCagra.cu)
- [faiss/gpu/GpuIndexCagra.h](faiss/gpu/GpuIndexCagra.h)
- [faiss/gpu/GpuResources.h](faiss/gpu/GpuResources.h)
- [faiss/gpu/StandardGpuResources.cpp](faiss/gpu/StandardGpuResources.cpp)
- [faiss/gpu/StandardGpuResources.h](faiss/gpu/StandardGpuResources.h)
- [faiss/gpu/impl/BinaryCuvsCagra.cu](faiss/gpu/impl/BinaryCuvsCagra.cu)
- [faiss/gpu/impl/CuvsCagra.cu](faiss/gpu/impl/CuvsCagra.cu)
- [faiss/gpu/impl/CuvsCagra.cuh](faiss/gpu/impl/CuvsCagra.cuh)
- [faiss/gpu/impl/CuvsFlatIndex.cu](faiss/gpu/impl/CuvsFlatIndex.cu)
- [faiss/gpu/test/TestGpuIndexCagra.cu](faiss/gpu/test/TestGpuIndexCagra.cu)
- [faiss/gpu/test/test_cagra.py](faiss/gpu/test/test_cagra.py)

</details>



Faiss provides GPU acceleration for similarity search operations through a comprehensive system that spans resource management, memory allocation, stream synchronization, and integration with CUDA and ROCm backends. GPU support enables significant performance improvements by leveraging parallel processing capabilities while maintaining compatibility with CPU index implementations.

This page provides an overview of GPU acceleration architecture in Faiss. For detailed information about specific topics, see:
- [GPU Architecture and Memory Management](#6.1) — `GpuResources`, `StandardGpuResources`, memory paging, temporary memory allocation, and CPU-GPU data transfer patterns.
- [GPU Index Types](#6.2) — `GpuIndexFlat`, `GpuIndexIVFFlat`, `GpuIndexIVFPQ`, `GpuIndexIVFScalarQuantizer`, `GpuIndexBinaryFlat` — GPU implementations and their CPU-GPU cloning interface.
- [cuVS Backend Integration](#6.3) — Using NVIDIA cuVS for GPU-accelerated IVF and CAGRA operations, including `CuvsIVFPQ`, `CuvsIVFFlat`, `CuvsCagra`, and the RAPIDS RAFT dependency.
- [ROCm Support](#6.4) — Building and using Faiss on AMD GPUs with ROCm, including the `hipify.sh` script for CUDA-to-HIP translation and ROCm-specific build configuration.

## Overview

Faiss GPU acceleration is built on a layered architecture that provides automatic memory management, multi-device support, and transparent data transfer between CPU and GPU. The system supports both NVIDIA GPUs (via CUDA) and AMD GPUs (via ROCm), with optional integration with NVIDIA's cuVS library for enhanced performance on supported indexes.

**GPU Acceleration Architecture**

```mermaid
graph TB
    subgraph "Python/C++ Interface"
        PY_USER["Python User Code"]
        CPP_USER["C++ User Code"]
        TORCH["PyTorch Tensors"]
    end
    
    subgraph "Index Layer"
        GPU_IDX["GpuIndex Base"]
        GPU_FLAT["GpuIndexFlat"]
        GPU_IVF["GpuIndexIVF*"]
        GPU_CAGRA["GpuIndexCagra"]
    end
    
    subgraph "Resource Management"
        GPU_RES["GpuResources"]
        STD_RES["StandardGpuResources"]
        MEM_ALLOC["Memory Allocation"]
        STREAM_MGR["Stream Management"]
    end
    
    subgraph "Backend Options"
        NATIVE["Native CUDA/ROCm"]
        CUVS["cuVS Backend"]
        SHOULD_USE["should_use_cuvs()"]
    end
    
    subgraph "GPU Platforms"
        CUDA["CUDA (NVIDIA)"]
        ROCM["ROCm/HIP (AMD)"]
    end
    
    PY_USER --> GPU_IDX
    CPP_USER --> GPU_IDX
    TORCH --> GPU_IDX
    
    GPU_IDX --> GPU_FLAT
    GPU_IDX --> GPU_IVF
    GPU_IDX --> GPU_CAGRA
    
    GPU_FLAT --> GPU_RES
    GPU_IVF --> GPU_RES
    GPU_CAGRA --> GPU_RES
    
    GPU_RES --> STD_RES
    STD_RES --> MEM_ALLOC
    STD_RES --> STREAM_MGR
    
    GPU_IVF --> SHOULD_USE
    SHOULD_USE -->|"use_cuvs=true"| CUVS
    SHOULD_USE -->|"use_cuvs=false"| NATIVE
    
    NATIVE --> CUDA
    NATIVE --> ROCM
    CUVS --> CUDA
```
Sources: [faiss/gpu/GpuIndex.h:55-83](), [faiss/gpu/GpuIndex.cu:46-53]()

## GpuIndex Base Architecture

The `GpuIndex` class serves as the abstract base for all GPU-accelerated index implementations. It inherits from the CPU `Index` class and adds GPU-specific functionality including device management, automatic data paging, and stream synchronization.

**GpuIndex Class Hierarchy**

```mermaid
graph TB
    INDEX["faiss::Index<br/>(CPU Base)"]
    
    GPU_IDX["faiss::gpu::GpuIndex<br/>Abstract GPU Base"]
    CONFIG["GpuIndexConfig<br/>device, memorySpace, use_cuvs"]
    
    GPU_FLAT["GpuIndexFlat"]
    GPU_IVF_FLAT["GpuIndexIVFFlat"]
    GPU_IVF_PQ["GpuIndexIVFPQ"]
    GPU_IVF_SQ["GpuIndexIVFScalarQuantizer"]
    GPU_CAGRA["GpuIndexCagra"]
    
    CUVS_FLAT["CuvsIVFFlat<br/>(Backend)"]
    CUVS_PQ["CuvsIVFPQ<br/>(Backend)"]
    
    INDEX --> GPU_IDX
    CONFIG --> GPU_IDX
    
    GPU_IDX --> GPU_FLAT
    GPU_IDX --> GPU_IVF_FLAT
    GPU_IDX --> GPU_IVF_PQ
    GPU_IDX --> GPU_IVF_SQ
    GPU_IDX --> GPU_CAGRA
    
    GPU_IVF_FLAT -.uses.-> CUVS_FLAT
    GPU_IVF_PQ -.uses.-> CUVS_PQ
```
Sources: [faiss/gpu/GpuIndex.h:55-138]()

Key methods in `GpuIndex`:
- `add()`, `add_ex()`: Add vectors with automatic paging for large datasets [faiss/gpu/GpuIndex.cu:117-120]().
- `add_with_ids()`, `add_with_ids_ex()`: Add vectors with explicit IDs [faiss/gpu/GpuIndex.cu:122-151]().
- `copyFrom()`, `copyTo()`: Transfer index data between CPU and GPU [faiss/gpu/GpuIndex.cu:89-103]().
- `setMinPagingSize()`: Configure paging threshold (default: 256MB) [faiss/gpu/GpuIndex.cu:105-107]().

The `_ex()` method variants support multiple numeric types (`NumericType::Float32`, `Float16`, `Int8`) for reduced memory usage and faster processing on supported hardware [faiss/gpu/GpuIndex.cu:194-202]().

## Automatic Data Paging

Faiss GPU indexes implement automatic paging to handle datasets that exceed GPU memory capacity. The system uses configurable page sizes and automatically chunks operations for both add and search operations.

**Data Paging Architecture**

```mermaid
flowchart TB
    ADD["add_ex(n, x, type, ids)"]
    SIZE_CHECK{"Total size > kAddPageSize<br/>OR n > kAddVecSize?"}
    
    subgraph "Non-Paged Path"
        DIRECT["addPage_ex_()"]
        TO_GPU["toDeviceTemporary()"]
        ADD_IMPL["addImpl_ex_()"]
    end
    
    subgraph "Paged Path"
        CALC_TILE["Calculate tile size:<br/>min(kAddPageSize/dims, kAddVecSize)"]
        LOOP["For each tile"]
        ADD_PAGE["addPage_ex_(tile)"]
    end
    
    ADD --> SIZE_CHECK
    SIZE_CHECK -->|No| DIRECT
    SIZE_CHECK -->|Yes| CALC_TILE
    
    DIRECT --> TO_GPU
    TO_GPU --> ADD_IMPL
    
    CALC_TILE --> LOOP
    LOOP --> ADD_PAGE
    ADD_PAGE --> TO_GPU
```
Sources: [faiss/gpu/GpuIndex.cu:29-44](), [faiss/gpu/GpuIndex.cu:168-191]()

Paging constants defined in `GpuIndex.cu`:
- `kMinPageSize` = 256MB: Default CPU search size for which paged copies are used [faiss/gpu/GpuIndex.cu:29]().
- `kAddPageSize` = 256MB: Default size for which we page add or search [faiss/gpu/GpuIndex.cu:36]().
- `kAddVecSize` = 512K vectors: Maximum number of vectors to consider per page [faiss/gpu/GpuIndex.cu:39]().
- `kSearchVecSize` = 32K vectors: Smaller search size for algorithms like IVFPQ [faiss/gpu/GpuIndex.cu:44]().

## GPU Resource Management

The `StandardGpuResources` class provides the primary interface for GPU resource management. It handles memory allocation, CUDA stream management, and integration with external libraries like `cuVS` and `RAFT`.

**StandardGpuResources Architecture**

```mermaid
graph TB
    subgraph "Public API"
        STD_GPU["StandardGpuResources"]
        NO_TEMP["noTempMemory()"]
        SET_TEMP["setTempMemory()"]
        SET_PINNED["setPinnedMemory()"]
    end
    
    subgraph "Per-Device Resources"
        DEVICE_0["Device 0"]
        DEVICE_N["Device N"]
        
        STREAMS_0["3 CUDA Streams<br/>default, alternate, async"]
        CUBLAS_0["cuBLAS Handle"]
        RAFT_0["RAFT Handle"]
        TEMP_0["StackDeviceMemory"]
        
        STREAMS_N["CUDA Streams"]
        CUBLAS_N["cuBLAS Handle"]
        RAFT_N["RAFT Handle"]
        TEMP_N["StackDeviceMemory"]
    end
    
    subgraph "Allocation Strategy"
        CHECK_SIZE{"AllocRequest size"}
        TEMP_POOL["Temporary Pool"]
        DEVICE_MEM["Device Memory"]
        UNIFIED_MEM["Unified Memory"]
    end
    
    STD_GPU --> NO_TEMP
    STD_GPU --> SET_TEMP
    STD_GPU --> SET_PINNED
    
    STD_GPU --> DEVICE_0
    STD_GPU --> DEVICE_N
    
    DEVICE_0 --> STREAMS_0
    DEVICE_0 --> CUBLAS_0
    DEVICE_0 --> RAFT_0
    DEVICE_0 --> TEMP_0
    
    DEVICE_N --> STREAMS_N
    DEVICE_N --> CUBLAS_N
    DEVICE_N --> RAFT_N
    DEVICE_N --> TEMP_N
    
    STD_GPU --> CHECK_SIZE
    CHECK_SIZE -->|"< temp size"| TEMP_POOL
    CHECK_SIZE -->|">= temp size"| DEVICE_MEM
    CHECK_SIZE -->|"Unified config"| UNIFIED_MEM
```
Sources: [faiss/gpu/StandardGpuResources.cpp:92-107](), [faiss/gpu/GpuResources.h:199-220]()

The resource system initializes per-device resources lazily via `initializeForDevice()`. Each device gets multiple CUDA streams for operation overlap, including `kNumStreams` (default 2) alternate streams [faiss/gpu/StandardGpuResources.cpp:46](). Temporary memory pools are sized based on GPU capacity: 512MB for ≤4GB GPUs, 1GB for ≤8GB GPUs, and a maximum of 1.5GB for larger GPUs [faiss/gpu/StandardGpuResources.cpp:52-58]().

## Memory Spaces and Allocation

Faiss GPU indexes support three memory spaces, each optimized for different use cases and GPU capabilities:

| Memory Space | Purpose | Allocation Method | Use Case |
|--------------|---------|------------------|----------|
| `MemorySpace::Device` | Standard GPU VRAM | `cudaMalloc()` or RMM | Default for all GPUs [faiss/gpu/GpuResources.h:95]() |
| `MemorySpace::Unified` | CPU-GPU shared memory | `cudaMallocManaged()` or RMM | Pascal+ GPUs (CC 6.0+) for datasets > GPU memory [faiss/gpu/GpuResources.h:98]() |
| `MemorySpace::Temporary` | Short-lived scratch space | `StackDeviceMemory` pool | Intermediate computations [faiss/gpu/GpuResources.h:92]() |

Memory space is configured via `GpuIndexConfig.memorySpace` when constructing GPU indexes. Unified memory requires Pascal or newer GPUs with compute capability ≥6.0 [faiss/gpu/GpuIndex.cu:72-77]().

## cuVS Backend Integration

When built with cuVS support (`USE_NVIDIA_CUVS`), GPU indexes can dispatch to NVIDIA's cuVS library for enhanced performance, particularly for graph-based search like `CAGRA`.

**cuVS Dispatch Logic**

```mermaid
flowchart TD
    CREATE["Create GpuIndex*"]
    CONFIG["GpuIndexConfig"]
    CHECK_CUVS{"use_cuvs flag?"}
    CHECK_CC{"Compute<br/>Capability >= 7.0?"}
    
    USE_NATIVE["Use native FAISS<br/>CUDA kernels"]
    USE_CUVS["Use cuVS backend<br/>e.g., GpuIndexCagra"]
    
    CREATE --> CONFIG
    CONFIG --> CHECK_CUVS
    CHECK_CUVS -->|No| USE_NATIVE
    CHECK_CUVS -->|Yes| CHECK_CC
    CHECK_CC -->|No| USE_NATIVE
    CHECK_CC -->|Yes| USE_CUVS
```
Sources: [faiss/gpu/GpuIndex.cu:46-53](), [faiss/gpu/GpuDistance.cu:51-59]()

cuVS integration provides:
- **CAGRA Support**: High-performance graph-based ANN search via `GpuIndexCagra` [faiss/gpu/GpuIndexCagra.h:175-200]().
- **RAFT Handles**: Integration with the RAPIDS RAFT library for resource management [faiss/gpu/GpuResources.h:35]().
- **Memory Management**: Integration with `RMM` (RAPIDS Memory Manager) for pooled allocations [faiss/gpu/StandardGpuResources.cpp:95-96]().

Example backend selection for CAGRA:
`GpuIndexCagra` supports multiple build algorithms including `IVF_PQ` and `NN_DESCENT` [faiss/gpu/GpuIndexCagra.h:43-50](). For binary vectors, it defaults to `NN_DESCENT` [faiss/gpu/impl/BinaryCuvsCagra.cu:66-70]().

Sources: [faiss/gpu/GpuIndexCagra.cu:93-149](), [faiss/gpu/impl/CuvsCagra.cu:175-189]()

---

