<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page OpenCL Backend · fetched 2026-11-17 -->

# OpenCL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [express/Executor.cpp](express/Executor.cpp)
- [express/module/MoEModule.cpp](express/module/MoEModule.cpp)
- [include/MNN/expr/Executor.hpp](include/MNN/expr/Executor.hpp)
- [source/backend/cuda/execution/LinearAttentionExecution.cu](source/backend/cuda/execution/LinearAttentionExecution.cu)
- [source/backend/cuda/execution/LinearAttentionExecution.hpp](source/backend/cuda/execution/LinearAttentionExecution.hpp)
- [source/backend/metal/MetalLinearAttention.hpp](source/backend/metal/MetalLinearAttention.hpp)
- [source/backend/metal/MetalLinearAttention.mm](source/backend/metal/MetalLinearAttention.mm)
- [source/backend/metal/MetalLinearAttentionShader.hpp](source/backend/metal/MetalLinearAttentionShader.hpp)
- [source/backend/opencl/core/MmapPool.cpp](source/backend/opencl/core/MmapPool.cpp)
- [source/backend/opencl/core/MmapPool.hpp](source/backend/opencl/core/MmapPool.hpp)
- [source/backend/opencl/core/OpenCLBackend.cpp](source/backend/opencl/core/OpenCLBackend.cpp)
- [source/backend/opencl/core/OpenCLBackend.hpp](source/backend/opencl/core/OpenCLBackend.hpp)
- [source/backend/opencl/core/OpenCLGemmTune.cpp](source/backend/opencl/core/OpenCLGemmTune.cpp)
- [source/backend/opencl/core/OpenCLRunningUtils.cpp](source/backend/opencl/core/OpenCLRunningUtils.cpp)
- [source/backend/opencl/core/OpenCLRunningUtils.hpp](source/backend/opencl/core/OpenCLRunningUtils.hpp)
- [source/backend/opencl/core/OpenCLTuneHeuristic.hpp](source/backend/opencl/core/OpenCLTuneHeuristic.hpp)
- [source/backend/opencl/core/runtime/OpenCLRuntime.cpp](source/backend/opencl/core/runtime/OpenCLRuntime.cpp)
- [source/backend/opencl/core/runtime/OpenCLRuntime.hpp](source/backend/opencl/core/runtime/OpenCLRuntime.hpp)
- [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp](source/backend/opencl/execution/buffer/AttentionBufExecution.cpp)
- [source/backend/opencl/execution/buffer/AttentionBufExecution.hpp](source/backend/opencl/execution/buffer/AttentionBufExecution.hpp)
- [source/backend/opencl/execution/buffer/ConvBufExecution.cpp](source/backend/opencl/execution/buffer/ConvBufExecution.cpp)
- [source/backend/opencl/execution/buffer/ConvBufExecution.hpp](source/backend/opencl/execution/buffer/ConvBufExecution.hpp)
- [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp](source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp)
- [source/backend/opencl/execution/buffer/ConvBufWinograd.cpp](source/backend/opencl/execution/buffer/ConvBufWinograd.cpp)
- [source/backend/opencl/execution/buffer/ConvSubgroupBufExecution.cpp](source/backend/opencl/execution/buffer/ConvSubgroupBufExecution.cpp)
- [source/backend/opencl/execution/buffer/DeconvBufExecution.cpp](source/backend/opencl/execution/buffer/DeconvBufExecution.cpp)
- [source/backend/opencl/execution/buffer/DeconvBufExecution.hpp](source/backend/opencl/execution/buffer/DeconvBufExecution.hpp)
- [source/backend/opencl/execution/buffer/DepthwiseConvBufExecution.cpp](source/backend/opencl/execution/buffer/DepthwiseConvBufExecution.cpp)
- [source/backend/opencl/execution/buffer/DepthwiseConvSubgroupBufExecution.cpp](source/backend/opencl/execution/buffer/DepthwiseConvSubgroupBufExecution.cpp)
- [source/backend/opencl/execution/buffer/GroupNormBufExecution.cpp](source/backend/opencl/execution/buffer/GroupNormBufExecution.cpp)
- [source/backend/opencl/execution/buffer/LayerNormBufExecution.cpp](source/backend/opencl/execution/buffer/LayerNormBufExecution.cpp)
- [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp](source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp)
- [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.hpp](source/backend/opencl/execution/buffer/LinearAttentionBufExecution.hpp)
- [source/backend/opencl/execution/buffer/ReluBufExecution.cpp](source/backend/opencl/execution/buffer/ReluBufExecution.cpp)
- [source/backend/opencl/execution/buffer/ScaleBufExecution.cpp](source/backend/opencl/execution/buffer/ScaleBufExecution.cpp)
- [source/backend/opencl/execution/cl/attention_buf.cl](source/backend/opencl/execution/cl/attention_buf.cl)
- [source/backend/opencl/execution/cl/attention_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/attention_buf_mnn_cl.cpp)
- [source/backend/opencl/execution/cl/linear_attention_buf.cl](source/backend/opencl/execution/cl/linear_attention_buf.cl)
- [source/backend/opencl/execution/cl/linear_attention_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/linear_attention_buf_mnn_cl.cpp)
- [source/backend/opencl/execution/cl/opencl_source_map.hpp](source/backend/opencl/execution/cl/opencl_source_map.hpp)
- [source/backend/opencl/execution/cl/unary_buf.cl](source/backend/opencl/execution/cl/unary_buf.cl)
- [source/backend/opencl/execution/cl/unary_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/unary_buf_mnn_cl.cpp)
- [source/backend/opencl/execution/cl/unary_mnn_cl.cpp](source/backend/opencl/execution/cl/unary_mnn_cl.cpp)
- [source/core/ConvolutionCommon.cpp](source/core/ConvolutionCommon.cpp)

</details>



## Purpose and Scope

The OpenCL Backend provides GPU acceleration for MNN using the OpenCL framework. It enables cross-platform GPU execution on devices from various vendors including ARM Mali, Qualcomm Adreno, Intel, and AMD Radeon GPUs. This backend handles device initialization, memory management, kernel compilation, and operation execution on OpenCL-capable hardware.

For CPU backend optimizations, see [3.1](). For other GPU backends (Metal, CUDA), see [3.2.1]() and [3.3]().

## Architecture Overview

The OpenCL backend is structured in three layers: runtime management, backend interface, and operation implementations.

### Core Component Relationships

Title: OpenCL Backend Class Structure
```mermaid
graph TB
    subgraph "MNN Core"
        Runtime["Runtime<br/>(abstract)"]
        Backend["Backend<br/>(abstract)"]
    end
    
    subgraph "OpenCL Runtime Layer"
        CLRuntime["CLRuntime<br/>implements Runtime"]
        OpenCLRuntime["OpenCLRuntime<br/>device management"]
        Context["cl::Context"]
        CommandQueue["cl::CommandQueue"]
        Device["cl::Device"]
    end
    
    subgraph "Backend Layer"
        OpenCLBackend["OpenCLBackend<br/>implements Backend"]
        Creator["OpenCLBackend::Creator<br/>operation factory"]
    end
    
    subgraph "Memory Management"
        ImagePool["ImagePool<br/>cl::Image2D allocator"]
        BufferPool["BufferPool<br/>cl::Buffer allocator"]
        MmapPool["MmapPool<br/>disk-backed memory"]
    end
    
    subgraph "Execution Layer"
        CommonExecution["CommonExecution<br/>base class"]
        ConvBufExecution["ConvBufExecution"]
        AttentionBufExecution["AttentionBufExecution"]
        LinearAttentionBufExecution["LinearAttentionBufExecution"]
    end
    
    Runtime --> CLRuntime
    Backend --> OpenCLBackend
    
    CLRuntime --> OpenCLRuntime
    CLRuntime --> ImagePool
    CLRuntime --> BufferPool
    CLRuntime --> MmapPool
    
    OpenCLRuntime --> Context
    OpenCLRuntime --> CommandQueue
    OpenCLRuntime --> Device
    
    OpenCLBackend --> CLRuntime
    OpenCLBackend --> Creator
    
    Creator --> CommonExecution
    CommonExecution --> ConvBufExecution
    CommonExecution --> AttentionBufExecution
    CommonExecution --> LinearAttentionBufExecution
    
    OpenCLBackend -.uses.-> ImagePool
    OpenCLBackend -.uses.-> BufferPool
```

Sources: [source/backend/opencl/core/OpenCLBackend.hpp:47-159](), [source/backend/opencl/core/runtime/OpenCLRuntime.hpp:84-245]()

### Memory Object Types

The backend supports two primary memory modes, selectable based on hardware capabilities and performance characteristics:

| Memory Mode | OpenCL Type | Format | Use Case | Advantages |
|-------------|-------------|--------|----------|------------|
| **BUFFER** | `cl::Buffer` | `NC4HW4` or `NC16HW16` | General compute, Intel GPUs | Standard memory access, subgroup support |
| **IMAGE** | `cl::Image2D` | 4-channel RGBA | Mali/Adreno GPUs | Texture cache optimization, built-in sampling |

The memory type is determined by `GpuMemObject mMemType` in `OpenCLBackend` [source/backend/opencl/core/OpenCLBackend.hpp:200]() and can be set via `mGpuMode` configuration.

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:430-523]()

## Runtime Initialization

### Device Discovery and Context Creation

Title: OpenCL Runtime Initialization Sequence
```mermaid
sequenceDiagram
    participant App
    participant CLRuntime
    participant OpenCLRuntime
    participant OpenCL as "OpenCL Platform"
    
    App->>CLRuntime: CLRuntime(Backend::Info)
    CLRuntime->>OpenCLRuntime: new OpenCLRuntime(platformId, deviceId)
    OpenCLRuntime->>OpenCL: cl::Platform::get()
    OpenCL-->>OpenCLRuntime: platforms[]
    OpenCLRuntime->>OpenCL: platform.getDevices(GPU)
    OpenCL-->>OpenCLRuntime: gpuDevices[]
    OpenCLRuntime->>OpenCLRuntime: detectGpuType()
    OpenCLRuntime->>OpenCL: new cl::Context(device)
    OpenCL-->>OpenCLRuntime: context
    OpenCLRuntime->>OpenCL: new cl::CommandQueue(context, device)
    OpenCL-->>OpenCLRuntime: commandQueue
    OpenCLRuntime-->>CLRuntime: runtime initialized
    CLRuntime->>CLRuntime: create ImagePool, BufferPool
```

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:51-347]()

### GPU Type Detection

The runtime identifies GPU vendor and architecture to enable platform-specific optimizations:

**Detected GPU Types** (enum `GpuType` at [source/backend/opencl/core/runtime/OpenCLRuntime.hpp:42]()):
- `MALI` - ARM Mali GPUs (Midgard, Bifrost, Valhall architectures)
- `ADRENO` - Qualcomm Adreno GPUs
- `INTEL` - Intel GPUs with subgroup support
- `RADEON` - AMD Radeon GPUs
- `OTHER` - Fallback for unrecognized vendors

**Mali Architecture Detection** [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:87-106]():
```cpp
std::map<std::string, std::pair<MNN::MaliAr, MNN::GpuLevel>> maliArMap {
    {"Mali-G71", {BIFROST, LOW}},
    {"Mali-G76", {BIFROST, MEDIUM}},
    {"Mali-G78", {VALHALL, MEDIUM}},
    {"Mali-G710", {VALHALL, TOP}},
    // ...
};
```

**Adreno Version Detection** [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:139-153]():
- Devices with version >= "730" are marked as `TOP` performance tier [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:150-152]().
- Devices >= "512" support work group attributes for optimization [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:146-148]().

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:136-184]()

## Memory Management Architecture

### Memory Pool Hierarchy

Title: OpenCL Backend Memory Allocation Strategy
```mermaid
graph TB
    subgraph "Static Memory<br/>(model weights)"
        StaticImagePool["mStaticImagePool<br/>shared across backends"]
        StaticBufferPool["mStaticBufferPool<br/>shared across backends"]
        StaticAllocatorMMap["mStaticAllocatorMMap<br/>disk-backed (optional)"]
    end
    
    subgraph "Dynamic Memory<br/>(intermediate tensors)"
        ImagePoolFirst["mImagePoolFirst<br/>allocator 0"]
        BufferPoolFirst["mBufferPoolFirst<br/>allocator 0"]
        ImagePoolSecond["mImagePoolSecond<br/>allocator 1 (optional)"]
        BufferPoolSecond["mBufferPoolSecond<br/>allocator 1 (optional)"]
    end
    
    subgraph "Execution Memory<br/>(temporary buffers)"
        ExecutionBufferPool["mExecutionBufferPool<br/>short-lived allocations"]
    end
    
    OpenCLBackend["OpenCLBackend"]
    
    OpenCLBackend --> StaticImagePool
    OpenCLBackend --> StaticBufferPool
    OpenCLBackend --> StaticAllocatorMMap
    OpenCLBackend --> ImagePoolFirst
    OpenCLBackend --> BufferPoolFirst
    OpenCLBackend --> ImagePoolSecond
    OpenCLBackend --> BufferPoolSecond
    OpenCLBackend --> ExecutionBufferPool
    
    ImagePoolFirst -.current allocator.-> mImagePool["mImagePool<br/>(active pointer)"]
    BufferPoolFirst -.current allocator.-> mBufferPool["mBufferPool<br/>(active pointer)"]
```

Sources: [source/backend/opencl/core/OpenCLBackend.hpp:168-180](), [source/backend/opencl/core/OpenCLBackend.cpp:266-301]()

### Storage Type Classification

The backend uses three storage types for tensor allocation:

1. **STATIC** - Model weights and persistent data
   - Allocated from `mStaticImagePool` or `mStaticBufferPool` [source/backend/opencl/core/OpenCLBackend.cpp:420-428]().
   - Persists throughout session lifetime.
   - Can use `MmapPool` for disk-backed storage [source/backend/opencl/core/OpenCLBackend.cpp:221-236]().

2. **DYNAMIC** - Intermediate tensors that survive across operations.
   - Allocated from `mImagePoolFirst`/`mBufferPoolFirst` or Second pools.
   - Supports dual allocators via `onSelectDynamicAllocator()` [source/backend/opencl/core/OpenCLBackend.cpp:525-544]().

3. **DYNAMIC_IN_EXECUTION** - Temporary buffers within single operation.
   - Allocated from `mExecutionBufferPool`.
   - Recycled immediately after use.

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:415-523]()

### Buffer vs Image Memory Allocation

**Buffer Allocation** (`mMemType == BUFFER`) [source/backend/opencl/core/OpenCLBackend.cpp:431-482]():
- Format: `NC4HW4` with 4-channel alignment.
- Intel subgroup support: `NC16HW16` with 16-channel packing.
- Size calculation includes padding for alignment: `ROUND_UP(H + 3, 4)`, `ROUND_UP(W + 3, 4)`.

**Image Allocation** (`mMemType == IMAGE`) [source/backend/opencl/core/OpenCLBackend.cpp:485-522]():
- Format: `cl::Image2D` with dimensions `(UP_DIV(C, 4) * W, N * H)`.
- Data type selection:
  - `CL_HALF_FLOAT` for FP16 mode.
  - `CL_FLOAT` for high precision mode.
  - `CL_SIGNED_INT8/32` or `CL_UNSIGNED_INT8/32` for integer types.

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:430-523]()

### Memory-Mapped File Support

For large models, the backend supports disk-backed memory via `MmapPool` and `OpenCLMmapAllocator`:

Title: OpenCL MmapPool Implementation
```mermaid
graph LR
    OpenCLMmapAllocator["OpenCLMmapAllocator<br/>manages files"]
    MmapPool["MmapPool<br/>allocates from files"]
    CLRuntime["CLRuntime"]
    OpenCLBackend["OpenCLBackend"]
    
    CLRuntime -->|creates if weightMemoryPath set| MmapPool
    MmapPool -->|uses| OpenCLMmapAllocator
    OpenCLBackend -->|allocates STATIC tensors| MmapPool
    
    MmapPool -->|allocBuffer| OpenCLMmapBufferNode["OpenCLMmapBufferNode<br/>{fileName, offset, size, buffer}"]
    MmapPool -->|allocImage| OpenCLMmapImageNode["OpenCLMmapImageNode<br/>{fileName, offset, size, w, h, type, image}"]
```

Enabled via `RuntimeHint::weightMemoryPath` and `useCachedMmap` [source/backend/opencl/core/OpenCLBackend.cpp:221-236](). `OpenCLMmapAllocator` handles the low-level file mapping via `MNNMmapFile` [source/backend/opencl/core/MmapPool.cpp:44]().

Sources: [source/backend/opencl/core/MmapPool.hpp:24-97](), [source/backend/opencl/core/MmapPool.cpp:13-139](), [source/backend/opencl/core/OpenCLBackend.cpp:221-236]()

## Kernel Compilation and Caching

### Build Options and Precision Modes

The kernel build system supports three precision levels configured via `BackendConfig::PrecisionMode`:

**Precision Mode Mappings** [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:489-495]():

| Mode | Memory Type | Compute Type | Macro Definitions |
|------|-------------|--------------|-------------------|
| `Precision_High` (1) | `float`/`float4` | `float`/`float4` | `-DFLOAT=float -DCOMPUTE_FLOAT=float ...` |
| `Precision_Normal` (0) | `half`/`half4` | `float`/`float4` | `-DFLOAT=half -DCOMPUTE_FLOAT=float ...` |
| `Precision_Low` (2) | `half`/`half4` | `half`/`half4` | `-DFLOAT=half -DCOMPUTE_FLOAT=half ...` |

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:486-625]()

### Kernel Build Pipeline

Title: OpenCL Kernel Build and Caching
```mermaid
sequenceDiagram
    participant Op as "Operation"
    participant Runtime as "OpenCLRuntime"
    participant Cache as "mBuildProgramMap<br/>(program cache)"
    participant KernelPool as "KernelPool<br/>(kernel cache)"
    participant OpenCL as "OpenCL Driver"
    
    Op->>Runtime: buildKernel(programName, kernelName, options)
    Runtime->>Runtime: construct buildOptionsStr<br/>(precision + input/output types)
    Runtime->>Cache: lookup (programName, buildOptionsStr)
    
    alt Cache miss
        Runtime->>Runtime: loadProgram(programName)
        Note over Runtime: Load source from OpenCLProgramMap
        Runtime->>OpenCL: cl::Program(sources)
        Runtime->>OpenCL: program.build(buildOptionsStr)
        OpenCL-->>Runtime: compiled program
        Runtime->>Cache: store ProgramWithKernel
    end
    
    Cache-->>Runtime: program
    Runtime->>KernelPool: lookup kernelName
    
    alt Kernel not in pool
        Runtime->>OpenCL: new cl::Kernel(program, kernelName)
        OpenCL-->>Runtime: kernel
        Runtime->>OpenCL: getWorkGroupInfo(CL_KERNEL_WORK_GROUP_SIZE)
        OpenCL-->>Runtime: maxWorkGroupSize
        Runtime->>KernelPool: create KernelPool with maxWorkGroupSize
    else Kernel in pool
        KernelPool-->>Runtime: reuse kernel from recycle queue
    end
    
    Runtime-->>Op: KernelWrap (RAII wrapper)
```

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:486-669]()

### Kernel Recycling Mechanism

The `KernelWrap` class provides automatic kernel recycling back into the `KernelPool` [source/backend/opencl/core/runtime/OpenCLRuntime.hpp:67-83]():

```cpp
class KernelWrap {
public:
    KernelWrap(std::shared_ptr<cl::Kernel> k, KernelPool* recycle) 
        : mKernel(k), mRecycle(recycle) {}
    
    ~KernelWrap() {
        if (nullptr != mRecycle) {
            mRecycle->recycle.push(mKernel);  // Return to pool
        }
    }
    cl::Kernel& get() { return *mKernel; }
private:
    std::shared_ptr<cl::Kernel> mKernel;
    KernelPool* mRecycle;
};
```

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.hpp:67-83]()

## Operation Execution Flow

### Backend Creation and Configuration

Title: OpenCL Backend Creation and GPU Mode
```mermaid
graph TB
    CLRuntime["CLRuntime::onCreate()"]
    OpenCLBackend["new OpenCLBackend"]
    GpuModeConfig["setGpuMode(gpuMode)"]
    
    CLRuntime --> OpenCLBackend
    OpenCLBackend --> GpuModeConfig
    
    GpuModeConfig --> TuneLevel["mTuneLevel<br/>Wide/Fast/Normal/None"]
    GpuModeConfig --> MemType["mMemType<br/>BUFFER/IMAGE/AUTO"]
    GpuModeConfig --> RecordMode["mUseRecordQueue<br/>Qualcomm optimization"]
    
    subgraph "GPU Mode Bits"
        direction LR
        Bit0["bit 0-1: tune level"]
        Bit2["bit 2-3: memory type"]
        Bit4["bit 4: record mode"]
    end
    
    GpuModeConfig -.decodes.-> Bit0
    GpuModeConfig -.decodes.-> Bit2
    GpuModeConfig -.decodes.-> Bit4
```

**GPU Mode Encoding** [source/backend/opencl/core/OpenCLBackend.cpp:1281-1295]():
- Bits 0-1: Tune level (Wide=0, Fast=1, Normal=2, None=3).
- Bits 2-3: Memory type (Auto=0, Buffer=1, Image=2).
- Bit 4: Record queue mode (0=disabled, 1=enabled).

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:209-240](), [source/backend/opencl/core/OpenCLBackend.cpp:1281-1313]()

### Operation Creation Flow

Operations register creators using the `REGISTER_OPENCL_OP_CREATOR` macro. The backend selects the appropriate creator based on `OpType` and `GpuMemObject` [source/backend/opencl/core/OpenCLBackend.hpp:106-112]().

If no creator is found, the backend marks `mDivideOpRecord=true` to signal a fallback to the CPU [source/backend/opencl/core/OpenCLBackend.cpp:665-671]().

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:568-672](), [source/backend/opencl/core/OpenCLBackend.hpp:106-112]()

## Convolution Operation Implementation

### Convolution Strategy Selection

Title: OpenCL Convolution Strategy Selection
```mermaid
graph TB
    ConvInput["Convolution Operation"]
    
    ConvInput --> CheckConv1x1{"kernel 1x1<br/>stride 1x1<br/>pad 0?"}
    CheckConv1x1 -->|Yes| CheckGemm{"inputChannel > 32<br/>outputChannel > 64?"}
    CheckConv1x1 -->|No| CheckWinograd{"kernel 3x3<br/>stride 1x1<br/>channel >= 32?"}
    
    CheckGemm -->|Yes| ConvGemm["ConvBufExecution<br/>mConvGemmOptLevel=1<br/>GEMM-based 1x1"]
    CheckGemm -->|No| Conv1x1["ConvBufExecution<br/>mConv1x1Opt=true<br/>optimized 1x1"]
    
    CheckWinograd -->|Yes| Winograd["ConvBufWinograd<br/>Winograd F(2,3)<br/>transform-based"]
    CheckWinograd -->|No| CheckSubgroup{"Intel subgroup<br/>support?"}
    
    CheckSubgroup -->|Yes| ConvSubgroup["ConvSubgroupBuf<br/>16-channel SIMD"]
    CheckSubgroup -->|No| ConvGeneral["ConvBufExecution<br/>general convolution"]
```

Sources: [source/backend/opencl/execution/buffer/ConvBufExecution.cpp:186-223]()

### Winograd Convolution

The `ConvBufWinograd` class implements F(2,3) Winograd transform for 3x3 kernels with stride 1 [source/backend/opencl/execution/buffer/ConvBufWinograd.cpp:19-36]().

**Transform Pipeline** [source/backend/opencl/execution/buffer/ConvBufWinograd.cpp:38-71]():
1. Weight transform: `[Co, Ci, 3, 3]` → `[α² * alignN * alignK]` where α=4.
2. Input transform: Image → `mSource` tensor (α² tiles).
3. Batch matrix multiply: `mSource` × weights → `mDest`.
4. Output transform: `mDest` → final output.

Sources: [source/backend/opencl/execution/buffer/ConvBufWinograd.cpp:19-71]()

## Transformer and Attention Optimizations

### KV Cache Management

The `KVCacheCLManager` manages persistent Key and Value buffers for Large Language Models (LLMs) [source/backend/opencl/execution/buffer/AttentionBufExecution.hpp:20-64]().

**Memory Allocation and Expansion** [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp:34-105]():
- KV buffers are allocated as `cl::Buffer` objects.
- When the sequence length exceeds the current capacity, buffers are reallocated with an expansion chunk (default 64) [source/backend/opencl/execution/buffer/AttentionBufExecution.hpp:59]().
- Data is copied from old buffers to new ones using `enqueueMapBuffer` for CPU-side copying [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp:67-97]().

Sources: [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp:16-145](), [source/backend/opencl/execution/buffer/AttentionBufExecution.hpp:20-64]()

### Linear Attention (Recurrent) Support

For linear attention models (e.g., RWKV), the `LinearAttentionBufExecution` manages persistent recurrent states [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp:18-30]().

**State Management** [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp:58-90]():
- `mRecurrentState`: Stores the hidden state of the linear attention mechanism.
- `mConvState`: Stores the sliding window state for Conv1D layers often paired with linear attention.
- States are allocated as `STATIC` buffers to persist across inference steps [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp:62-79]().

Sources: [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp:18-155](), [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.hpp:29-50]()

## Platform-Specific Optimizations

### Qualcomm Adreno Recordable Queues

On Qualcomm devices with `cl_qcom_recordable_queues` extension, command recording reduces CPU overhead [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:287-303]().

**Update Mechanism** [source/backend/opencl/core/OpenCLBackend.cpp:1538-1557]():
```cpp
struct RecordUpdateInfo {
    std::vector<cl_array_arg_qcom> update_kernel_args;  // Dynamic arguments
    std::vector<cl_workgroup_qcom> update_global_size;  // Work sizes
    std::vector<cl_workgroup_qcom> update_local_size;
};
```

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:1427-1574](), [source/backend/opencl/core/OpenCLBackend.hpp:38-46]()

### Intel Subgroup Support

For Intel GPUs, operations use 16-wide subgroups with `NC16HW16` format [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:170-179]().

**Subgroup Detection** [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:171-178]():
```cpp
if (extensions.find("cl_intel_subgroups") != std::string::npos) {
    mSupportedIntelSubgroup = true;
    // ...
}
```

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:170-179]()

## Performance Tuning

### Auto-Tuning Mechanism

The `localWS3DDefault` function selects optimal work group sizes by measuring execution time on the device [source/backend/opencl/core/OpenCLRunningUtils.cpp:47-150]().

Title: OpenCL Work Group Size Auto-Tuning
```mermaid
graph TB
    Input["Global work size<br/>Max work group size"]
    
    Input --> TuneCheck{"Tune level?"}
    
    TuneCheck -->|Wide| TestAll["Test all divisors<br/>measure performance<br/>select fastest"]
    TuneCheck -->|Fast/Normal| TestSubset["Test common sizes<br/>8x8, 16x16, etc."]
    TuneCheck -->|None| UseDefault["Use heuristic<br/>based on problem size"]
    
    TestAll --> Cache["Store in tunedLwsMap"]
    TestSubset --> Cache
    UseDefault --> Return["Return local size"]
    Cache --> Return
```

Sources: [source/backend/opencl/core/OpenCLRunningUtils.cpp:47-150](), [source/backend/opencl/core/OpenCLBackend.cpp:1281-1313]()

## Low Memory Mode

For devices with limited memory, quantized convolution reduces weight storage using INT4 or INT8 weights [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp:16-31]().

**Dequantization Parameters** [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp:41-145]():
- `mDequantScaleOffsetBuffer`: Stores per-channel or per-block scale and offset.
- `mBlockSize`: Quantization block size for finer granularity.
- Asymmetric quantization support is handled by absorbing bias into the offset [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp:112-114]().

Sources: [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp:16-366]()

---

