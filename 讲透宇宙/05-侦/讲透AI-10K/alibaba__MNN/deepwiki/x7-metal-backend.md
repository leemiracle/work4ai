<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page Metal Backend · fetched 2026-11-19 -->

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/metal-optimize/SKILL.md](skills/metal-optimize/SKILL.md)
- [skills/mnn-mtl-release/SKILL.md](skills/mnn-mtl-release/SKILL.md)
- [skills/opencl-optimize/SKILL.md](skills/opencl-optimize/SKILL.md)
- [skills/vulkan-optimize/SKILL.md](skills/vulkan-optimize/SKILL.md)
- [source/backend/metal/CMakeLists.txt](source/backend/metal/CMakeLists.txt)
- [source/backend/metal/ConvSimdGroupShader.hpp](source/backend/metal/ConvSimdGroupShader.hpp)
- [source/backend/metal/MNNMetalContext.h](source/backend/metal/MNNMetalContext.h)
- [source/backend/metal/MNNMetalContext.mm](source/backend/metal/MNNMetalContext.mm)
- [source/backend/metal/MetalAttention.hpp](source/backend/metal/MetalAttention.hpp)
- [source/backend/metal/MetalAttention.mm](source/backend/metal/MetalAttention.mm)
- [source/backend/metal/MetalAttentionShader.hpp](source/backend/metal/MetalAttentionShader.hpp)
- [source/backend/metal/MetalBackend.hpp](source/backend/metal/MetalBackend.hpp)
- [source/backend/metal/MetalBackend.mm](source/backend/metal/MetalBackend.mm)
- [source/backend/metal/MetalCast.mm](source/backend/metal/MetalCast.mm)
- [source/backend/metal/MetalConvolution.hpp](source/backend/metal/MetalConvolution.hpp)
- [source/backend/metal/MetalConvolution.mm](source/backend/metal/MetalConvolution.mm)
- [source/backend/metal/MetalConvolution1x1.hpp](source/backend/metal/MetalConvolution1x1.hpp)
- [source/backend/metal/MetalConvolution1x1.mm](source/backend/metal/MetalConvolution1x1.mm)
- [source/backend/metal/MetalConvolutionCommon.hpp](source/backend/metal/MetalConvolutionCommon.hpp)
- [source/backend/metal/MetalConvolutionCommon.mm](source/backend/metal/MetalConvolutionCommon.mm)
- [source/backend/metal/MetalConvolutionDepthwise.hpp](source/backend/metal/MetalConvolutionDepthwise.hpp)
- [source/backend/metal/MetalConvolutionDepthwise.mm](source/backend/metal/MetalConvolutionDepthwise.mm)
- [source/backend/metal/MetalConvolutionWinograd.hpp](source/backend/metal/MetalConvolutionWinograd.hpp)
- [source/backend/metal/MetalConvolutionWinograd.mm](source/backend/metal/MetalConvolutionWinograd.mm)
- [source/backend/metal/MetalDeconvolution.hpp](source/backend/metal/MetalDeconvolution.hpp)
- [source/backend/metal/MetalDeconvolution.mm](source/backend/metal/MetalDeconvolution.mm)
- [source/backend/metal/MetalEltwise.hpp](source/backend/metal/MetalEltwise.hpp)
- [source/backend/metal/MetalEltwise.mm](source/backend/metal/MetalEltwise.mm)
- [source/backend/metal/MetalLoop.mm](source/backend/metal/MetalLoop.mm)
- [source/backend/metal/MetalPooling.hpp](source/backend/metal/MetalPooling.hpp)
- [source/backend/metal/MetalPooling.mm](source/backend/metal/MetalPooling.mm)
- [source/backend/metal/MetalRaster.hpp](source/backend/metal/MetalRaster.hpp)
- [source/backend/metal/MetalRaster.mm](source/backend/metal/MetalRaster.mm)
- [source/backend/metal/MetalReduction.hpp](source/backend/metal/MetalReduction.hpp)
- [source/backend/metal/MetalReduction.mm](source/backend/metal/MetalReduction.mm)
- [source/backend/metal/MetalSoftmax.mm](source/backend/metal/MetalSoftmax.mm)
- [source/backend/opencl/execution/cl/buffer_convert_quant.cl](source/backend/opencl/execution/cl/buffer_convert_quant.cl)
- [source/backend/opencl/execution/cl/gemm_conv1x1_buf.cl](source/backend/opencl/execution/cl/gemm_conv1x1_buf.cl)
- [source/backend/opencl/execution/cl/gemm_conv1x1_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/gemm_conv1x1_buf_mnn_cl.cpp)
- [source/backend/opencl/execution/cl/gemv_conv1x1_buf.cl](source/backend/opencl/execution/cl/gemv_conv1x1_buf.cl)
- [source/backend/opencl/execution/cl/gemv_conv1x1_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/gemv_conv1x1_buf_mnn_cl.cpp)
- [source/backend/vulkan/buffer/execution/VulkanLoop.cpp](source/backend/vulkan/buffer/execution/VulkanLoop.cpp)
- [source/backend/vulkan/buffer/execution/VulkanMatMul.cpp](source/backend/vulkan/buffer/execution/VulkanMatMul.cpp)

</details>



## Purpose and Scope

The Metal Backend provides GPU acceleration for MNN on iOS and macOS platforms using Apple's Metal framework. This backend implements a complete execution engine that manages device resources, compiles and caches compute shaders, and executes neural network operations on Apple GPUs. It features specialized optimizations for Large Language Models (LLMs) including Flash Attention, low-bit weight quantization, and support for the Metal 4 Tensor API.

**Sources:** [source/backend/metal/MetalBackend.mm:1-100](), [source/backend/metal/MetalBackend.hpp:1-50]()

## Architecture Overview

```mermaid
graph TB
    subgraph "MNN Core"
        Interpreter["Interpreter"]
        Session["Session"]
        Backend["Backend Interface"]
    end
    
    subgraph "Metal Runtime Layer"
        MetalRuntime["MetalRuntime<br/>Device & Queue Management"]
        Context["MNNMetalContext<br/>Device, Queue, Buffer Pools"]
        StaticAllocator["mStaticAllocator<br/>EagerBufferAllocator"]
        DynamicAllocator["mDynamic<br/>SingleBufferWithAllocator[]"]
    end
    
    subgraph "Metal Backend Layer"
        MetalBackend["MetalBackend<br/>Execution Coordinator"]
        BufferPool["mBufferPool<br/>Dynamic Buffer Allocator"]
        CommandQueue["_commandQueue<br/>MTLCommandQueue"]
        CommandBuffer["_commandBuffer<br/>MTLCommandBuffer"]
        ComputeEncoder["mComputeEncoder<br/>MTLComputeCommandEncoder"]
    end
    
    subgraph "Execution Layer"
        MetalExecution["MetalExecution<br/>Base Execution Class"]
        MetalConv1x1["MetalConvolution1x1"]
        MetalAttention["AttentionBufExecution"]
        MetalLoop["MetalBatchMatMul"]
        MetalBinary["MetalBinary"]
    end
    
    subgraph "Shader Management"
        PipelineCache["mCachePipeine<br/>map<vector<string>, MTLComputePipelineState>"]
        ShaderSources["Shader Source Code<br/>gBasicConvPrefix, gMatMulDivMask, etc."]
        CompileOptions["MTLCompileOptions<br/>Preprocessor Macros"]
    end
    
    Backend --> MetalRuntime
    MetalRuntime --> Context
    MetalRuntime --> StaticAllocator
    MetalRuntime --> DynamicAllocator
    
    MetalRuntime --> MetalBackend
    MetalBackend --> BufferPool
    MetalBackend --> CommandQueue
    MetalBackend --> CommandBuffer
    CommandBuffer --> ComputeEncoder
    
    MetalBackend --> MetalExecution
    MetalExecution --> MetalConv1x1
    MetalExecution --> MetalAttention
    MetalExecution --> MetalLoop
    MetalExecution --> MetalBinary
    
    MetalBackend --> PipelineCache
    PipelineCache --> ShaderSources
    ShaderSources --> CompileOptions
```

The Metal backend operates in three layers: **Runtime** (device/resource management), **Backend** (execution coordination), and **Execution** (operator implementation). The `MetalRuntime` manages the Metal device and allocators, `MetalBackend` coordinates command encoding and buffer management, and individual `Execution` subclasses implement specific operations.

**Sources:** [source/backend/metal/MetalBackend.hpp:28-117](), [source/backend/metal/MetalBackend.mm:83-146]()

## Runtime Management

### MetalRuntime Class

The `MetalRuntime` class manages Metal device resources and provides factory methods for creating backends. It handles hardware capability detection and maintains the global pipeline cache.

```mermaid
graph TB
    MetalRuntime["MetalRuntime"]
    
    subgraph "Device Management"
        mContext["mContext<br/>void* -> MNNMetalContext"]
        mQueue["mQueue<br/>id<MTLCommandQueue>"]
        mUserSync["mUserSync<br/>User-provided Queue"]
    end
    
    subgraph "Memory Allocators"
        mStaticAllocator["mStaticAllocator<br/>shared_ptr<EagerBufferAllocator>"]
        mStaticAllocatorRaw["mStaticAllocatorRaw<br/>Raw Buffer Allocator"]
        mStaticAllocatorMMap["mStaticAllocatorMMap<br/>Memory-Mapped Allocator"]
        mDynamic["mDynamic<br/>vector<SingleBufferWithAllocator>"]
    end
    
    subgraph "Capability Detection"
        mSimdGroupReduce["mSimdGroupReduce<br/>SIMD Group Reduce Support"]
        mSimdGroupMatrix["mSimdGroupMatrix<br/>SIMD Group Matrix Support"]
        mTensorOps["mTensorOps<br/>Metal 4 Tensor API Support"]
    end
    
    subgraph "Pipeline Caching"
        mCachePipeine["mCachePipeine<br/>map<vector<string>, MTLComputePipelineState>"]
        mTunedThreadGroup["mTunedThreadGroup<br/>Tuned Work Group Sizes"]
    end
    
    MetalRuntime --> mContext
    MetalRuntime --> mQueue
    MetalRuntime --> mUserSync
    
    MetalRuntime --> mStaticAllocator
    MetalRuntime --> mStaticAllocatorRaw
    MetalRuntime --> mStaticAllocatorMMap
    MetalRuntime --> mDynamic
    
    MetalRuntime --> mSimdGroupReduce
    MetalRuntime --> mSimdGroupMatrix
    MetalRuntime --> mTensorOps
    
    MetalRuntime --> mCachePipeine
    MetalRuntime --> mTunedThreadGroup
```

Key hardware features detected at runtime:
- **SIMD Group Reduce** (`supportSimdGroupReduce()`): Enables efficient reductions across 32 threads. [source/backend/metal/MetalBackend.hpp:40-42]()
- **SIMD Group Matrix** (`supportSimdGroupMatrix()`): Enables hardware matrix multiplication primitives. [source/backend/metal/MetalBackend.hpp:43-45]()
- **Tensor Operations** (`supportTensorOps()`): Enables the Metal 4 Tensor API. [source/backend/metal/MetalBackend.hpp:46-48]()

### Device Capability Testing

The backend tests for Metal 4 Tensor API support by attempting to compile a dummy kernel using `<metal_tensor>`. If compilation fails, the feature is disabled.

**Sources:** [source/backend/metal/MetalBackend.mm:100-139]()

## Backend Implementation

### MetalBackend Class

The `MetalBackend` class is the primary interface for command encoding and resource allocation during model execution.

| Member | Type | Purpose |
|--------|------|---------|
| `mRuntime` | `const MetalRuntime*` | Reference to runtime for device access. [source/backend/metal/MetalBackend.hpp:184-186]() |
| `_commandQueue` | `id<MTLCommandQueue>` | Queue for command buffer submission. [source/backend/metal/MetalBackend.mm:95-99]() |
| `_commandBuffer` | `id<MTLCommandBuffer>` | Current active command buffer. [source/backend/metal/MetalBackend.mm:140]() |
| `mComputeEncoder` | `id<MTLComputeCommandEncoder>` | Current compute encoder. [source/backend/metal/MetalBackend.hpp:195]() |
| `mBufferPool` | `unique_ptr<BufferAllocator>` | Dynamic buffer allocator for activations. [source/backend/metal/MetalBackend.mm:88]() |

### GPU State Management

On iOS, the backend monitors application state to prevent GPU crashes when the app is backgrounded. It uses `mGPUEnabledSwitch` and notification observers to track `UIApplicationState`.

**Sources:** [source/backend/metal/MetalBackend.mm:148-176]()

## Memory Management

### Buffer Allocation

The Metal backend uses `MetalRuntimeAllocator` to wrap `MTLBuffer` objects. It supports three main allocation types:
1. **Static**: For weights and persistent constants. [source/backend/metal/MetalBackend.hpp:95]()
2. **Dynamic**: For intermediate activations, managed via `EagerBufferAllocator`. [source/backend/metal/MetalBackend.hpp:89]()
3. **MMap**: For memory-mapped model weights. [source/backend/metal/MetalBackend.hpp:97]()

### Tensor Content Retrieval

The `MNNMetalGetTensorContent` function provides access to the underlying `id<MTLBuffer>` and offset for a given MNN Tensor.

**Sources:** [source/backend/metal/MetalBackend.mm:29-39]()

## Shader Compilation and Caching

The backend uses a dictionary-based cache for `MTLComputePipelineState` objects. Shaders are often compiled with preprocessor macros to specialize them for specific data types (`ftype`) or architectural features.

```mermaid
graph TB
    Compile["pipelineWithSourceOption()"]
    Library["newLibraryWithSource:options:error:"]
    Function["newFunctionWithName:"]
    State["newComputePipelineStateWithFunction:error:"]
    
    Compile --> Library
    Library --> Function
    Function --> State
```

**Sources:** [source/backend/metal/MNNMetalContext.mm:145-162]()

## Specialized Kernels

### Convolution 1x1

`MetalConvolution1x1` handles 1x1 convolutions, including low-bit quantized weights (2, 3, 4, 8 bits). It selects between standard GEMM kernels and SIMD-group optimized kernels based on the device capabilities and sequence length.

- **Dequantization**: Can be performed in-shader or as a pre-processing step. [source/backend/metal/MetalConvolution1x1.mm:136-145]()
- **SIMD Group Matrix**: Uses `simdgroup_multiply_accumulate` for high-performance matrix multiplication. [source/backend/metal/ConvSimdGroupShader.hpp:194-199]()

### Attention and KV Cache

`AttentionBufExecution` implements multi-head attention optimized for LLM inference.

- **KV Cache**: Managed by `MetalKVCacheManager`, supporting chunked expansion and alignment. [source/backend/metal/MetalAttention.mm:51-57]()
- **Flash Attention**: Implements tiled softmax and accumulation to reduce memory bandwidth requirements. [source/backend/metal/MetalAttention.hpp:50-51]()
- **Shader Specialization**: Shaders are specialized for `GROUP_SIZE`, `CAUSAL_MASK`, and `SIMD_GROUP_REDUCE`. [source/backend/metal/MetalAttention.mm:161-170]()

**Sources:** [source/backend/metal/MetalAttention.mm:33-59](), [source/backend/metal/MetalAttention.hpp:22-40]()

### Loop and BatchMatMul

The `MetalBatchMatMul` execution (part of `MetalLoop`) uses a templated shader `loop_matmul` to perform matrix multiplications within loop regions. It supports optional bias addition and broadcast strides.

**Sources:** [source/backend/metal/MetalLoop.mm:18-169](), [source/backend/metal/MetalLoop.mm:191-205]()

### Depthwise Convolution

`MetalConvolutionDepthwise` implements depthwise convolutions. It includes specialized kernels for packing weights and biases (`depthwise_weight_pack`, `depthwise_bias_pack`) when weights are dynamic.

**Sources:** [source/backend/metal/MetalConvolutionDepthwise.mm:20-76](), [source/backend/metal/MetalConvolutionDepthwise.mm:109-128]()

## Data Transformation

The backend provides `MetalConvolutionCommon` to handle weight format conversion. It converts standard weights into the `[g][o/4][i/4][h][w][16]` layout optimized for Metal's `float4` and SIMD operations.

**Sources:** [source/backend/metal/MetalConvolutionCommon.mm:58-79](), [source/backend/metal/MetalConvolutionCommon.mm:160-200]()

---

