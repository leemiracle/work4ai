<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page Vulkan Backend · fetched 2026-11-17 -->

# Vulkan Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/backend/vulkan/CMakeLists.txt](source/backend/vulkan/CMakeLists.txt)
- [source/backend/vulkan/buffer/backend/VulkanBackend.cpp](source/backend/vulkan/buffer/backend/VulkanBackend.cpp)
- [source/backend/vulkan/buffer/backend/VulkanBackend.hpp](source/backend/vulkan/buffer/backend/VulkanBackend.hpp)
- [source/backend/vulkan/buffer/compiler/AllShader.cpp](source/backend/vulkan/buffer/compiler/AllShader.cpp)
- [source/backend/vulkan/buffer/compiler/VulkanShaderMap.cpp](source/backend/vulkan/buffer/compiler/VulkanShaderMap.cpp)
- [source/backend/vulkan/buffer/execution/VulkanAttention.cpp](source/backend/vulkan/buffer/execution/VulkanAttention.cpp)
- [source/backend/vulkan/buffer/execution/VulkanAttention.hpp](source/backend/vulkan/buffer/execution/VulkanAttention.hpp)
- [source/backend/vulkan/buffer/execution/VulkanBasicExecution.cpp](source/backend/vulkan/buffer/execution/VulkanBasicExecution.cpp)
- [source/backend/vulkan/buffer/execution/VulkanBasicExecution.hpp](source/backend/vulkan/buffer/execution/VulkanBasicExecution.hpp)
- [source/backend/vulkan/buffer/execution/VulkanConv1x1General.cpp](source/backend/vulkan/buffer/execution/VulkanConv1x1General.cpp)
- [source/backend/vulkan/buffer/execution/VulkanConv1x1General.hpp](source/backend/vulkan/buffer/execution/VulkanConv1x1General.hpp)
- [source/backend/vulkan/buffer/execution/VulkanConvolution.cpp](source/backend/vulkan/buffer/execution/VulkanConvolution.cpp)
- [source/backend/vulkan/buffer/execution/VulkanLinearAttention.cpp](source/backend/vulkan/buffer/execution/VulkanLinearAttention.cpp)
- [source/backend/vulkan/buffer/execution/VulkanLinearAttention.hpp](source/backend/vulkan/buffer/execution/VulkanLinearAttention.hpp)
- [source/backend/vulkan/buffer/execution/glsl/attention_decode_q1_subgroup.comp](source/backend/vulkan/buffer/execution/glsl/attention_decode_q1_subgroup.comp)
- [source/backend/vulkan/buffer/execution/glsl/attention_decode_q1_subgroup_hd128.comp](source/backend/vulkan/buffer/execution/glsl/attention_decode_q1_subgroup_hd128.comp)
- [source/backend/vulkan/buffer/execution/glsl/attention_fused.comp](source/backend/vulkan/buffer/execution/glsl/attention_fused.comp)
- [source/backend/vulkan/buffer/execution/glsl/attention_fused_packed.comp](source/backend/vulkan/buffer/execution/glsl/attention_fused_packed.comp)
- [source/backend/vulkan/buffer/execution/glsl/attention_prefill_kblock_qk.comp](source/backend/vulkan/buffer/execution/glsl/attention_prefill_kblock_qk.comp)
- [source/backend/vulkan/buffer/execution/glsl/attention_prefill_kblock_qk_full.comp](source/backend/vulkan/buffer/execution/glsl/attention_prefill_kblock_qk_full.comp)
- [source/backend/vulkan/buffer/execution/glsl/gemv_dequant_int4_nosubgroup.comp](source/backend/vulkan/buffer/execution/glsl/gemv_dequant_int4_nosubgroup.comp)
- [source/backend/vulkan/buffer/execution/glsl/gemv_dequant_int8_nosubgroup.comp](source/backend/vulkan/buffer/execution/glsl/gemv_dequant_int8_nosubgroup.comp)
- [source/backend/vulkan/buffer/execution/glsl/linear_attn_gated_delta_rule_decode_nosubgroup.comp](source/backend/vulkan/buffer/execution/glsl/linear_attn_gated_delta_rule_decode_nosubgroup.comp)
- [source/backend/vulkan/buffer/execution/glsl/linear_attn_gated_delta_rule_prefill_nosubgroup.comp](source/backend/vulkan/buffer/execution/glsl/linear_attn_gated_delta_rule_prefill_nosubgroup.comp)
- [source/backend/vulkan/buffer/execution/glsl/macro.json](source/backend/vulkan/buffer/execution/glsl/macro.json)
- [source/backend/vulkan/buffer/execution/glsl/matmulunit.comp](source/backend/vulkan/buffer/execution/glsl/matmulunit.comp)
- [source/backend/vulkan/buffer/execution/glsl/matmulunit_HAS_BIAS.comp](source/backend/vulkan/buffer/execution/glsl/matmulunit_HAS_BIAS.comp)
- [source/backend/vulkan/buffer/shaders/AllShader.h](source/backend/vulkan/buffer/shaders/AllShader.h)
- [source/backend/vulkan/component/VulkanDevice.cpp](source/backend/vulkan/component/VulkanDevice.cpp)
- [source/backend/vulkan/component/VulkanDevice.hpp](source/backend/vulkan/component/VulkanDevice.hpp)
- [source/backend/vulkan/component/VulkanTimeProfiler.hpp](source/backend/vulkan/component/VulkanTimeProfiler.hpp)
- [source/backend/vulkan/image/backend/VulkanBackend.cpp](source/backend/vulkan/image/backend/VulkanBackend.cpp)
- [source/backend/vulkan/image/backend/VulkanBackend.hpp](source/backend/vulkan/image/backend/VulkanBackend.hpp)
- [source/backend/vulkan/image/execution/VulkanBasicExecution.cpp](source/backend/vulkan/image/execution/VulkanBasicExecution.cpp)
- [source/backend/vulkan/image/execution/VulkanBasicExecution.hpp](source/backend/vulkan/image/execution/VulkanBasicExecution.hpp)
- [source/backend/vulkan/runtime/VulkanRuntime.hpp](source/backend/vulkan/runtime/VulkanRuntime.hpp)

</details>



The Vulkan Backend provides cross-platform GPU acceleration for MNN using the Vulkan graphics API. It supports both buffer-based and image-based tensor storage modes, offering flexibility for different hardware configurations and use cases. For Metal-specific optimizations on iOS/macOS, see [Metal Backend](#3.2.1). For OpenCL support, see [OpenCL Backend](#3.2.2).

**Sources:** [source/backend/vulkan/CMakeLists.txt:1-55](), [source/backend/vulkan/buffer/backend/VulkanBackend.hpp:9-168]()

## Architecture Overview

The Vulkan backend implements MNN's Backend interface with a dual-mode architecture that can be configured at build time:

```mermaid
graph TB
    subgraph "Backend Interface"
        Backend["Backend<br/>(MNN_FORWARD_VULKAN)"]
    end
    
    subgraph "Build Configuration"
        CMakeOption["MNN_VULKAN_IMAGE option"]
        BufferMode["Buffer Mode<br/>source/backend/vulkan/buffer/"]
        ImageMode["Image Mode<br/>source/backend/vulkan/image/"]
    end
    
    subgraph "Core Components"
        VulkanBackend["VulkanBackend<br/>Backend implementation"]
        VulkanRuntime["VulkanRuntime<br/>Device & resource management"]
        VulkanDevice["VulkanDevice<br/>Device abstraction"]
        VulkanPipelineFactory["VulkanPipelineFactory<br/>Shader compilation"]
    end
    
    subgraph "Execution Layer"
        VulkanBasicExecution["VulkanBasicExecution<br/>Op encoder interface"]
        DirectExecution["VulkanBasicExecutionDirect<br/>Immediate mode"]
        InDirectExecution["VulkanBasicExecutionInDirect<br/>Deferred mode"]
    end
    
    subgraph "Resource Management"
        VulkanCommandPool["VulkanCommandPool<br/>Command buffer allocation"]
        VulkanMemoryPool["VulkanMemoryPool<br/>Memory allocation"]
        BufferAllocator["BufferAllocator<br/>Dynamic memory"]
        VulkanFence["VulkanFence<br/>Synchronization"]
    end
    
    CMakeOption -->|"ON"| ImageMode
    CMakeOption -->|"OFF"| BufferMode
    
    Backend --> VulkanBackend
    VulkanBackend --> VulkanRuntime
    VulkanRuntime --> VulkanDevice
    VulkanRuntime --> VulkanPipelineFactory
    VulkanRuntime --> VulkanCommandPool
    VulkanRuntime --> VulkanMemoryPool
    
    VulkanBackend -->|"onCreate"| VulkanBasicExecution
    VulkanBasicExecution --> DirectExecution
    VulkanBasicExecution --> InDirectExecution
    
    VulkanBackend --> BufferAllocator
    VulkanBackend --> VulkanFence
```

**Sources:** [source/backend/vulkan/CMakeLists.txt:1-6](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:99-121](), [source/backend/vulkan/image/backend/VulkanBackend.cpp:63-77]()

## Buffer Mode vs Image Mode

The Vulkan backend supports two tensor storage strategies, selected at compile time via `MNN_VULKAN_IMAGE`:

| Aspect | Buffer Mode | Image Mode |
|--------|-------------|------------|
| **CMake Flag** | `MNN_VULKAN_IMAGE=OFF` | `MNN_VULKAN_IMAGE=ON` (default) |
| **Source Directory** | `buffer/` | `image/` |
| **Storage Type** | `VkBuffer` with buffer descriptors | `VkImage` with image samplers |
| **Tensor Layout** | Linear buffer layout | NC4HW4 image layout with `VulkanTensor` wrapper |
| **Memory Alignment** | 4-element alignment (UP_DIV(size, 4) * 4) | Image dimension alignment |
| **Use Cases** | Compute-heavy operations, linear access patterns | Conv/pooling operations with spatial locality |
| **FP16 Support** | Explicit conversion via `FLOAT_TO_HALF`/`HALF_TO_FLOAT` | Hardware-accelerated image formats |

**Sources:** [source/backend/vulkan/CMakeLists.txt:1-6](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:219-242](), [source/backend/vulkan/image/backend/VulkanBackend.cpp:103-119]()

## VulkanBackend Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Construction
    Construction --> onResizeBegin: Backend::onResizeBegin()
    
    onResizeBegin --> onCreate: For each Op
    onCreate --> OpExecution: VulkanBasicExecution created
    OpExecution --> onCreate: Next Op
    
    onCreate --> onResizeEnd: All Ops created
    onResizeEnd --> onExecuteBegin: Backend::onExecuteBegin()
    
    onExecuteBegin --> onExecute: VulkanBasicExecutionDirect::onExecute()
    onExecute --> onExecuteBegin: Next Op
    
    onExecuteBegin --> onExecuteEnd: All Ops executed
    onExecuteEnd --> _finish: Submit command buffers
    _finish --> onExecuteBegin: Next iteration
    
    onExecuteEnd --> onClearBuffer: Release dynamic memory
    onClearBuffer --> onResizeBegin: Model resized
    
    onExecuteEnd --> Destruction
    Destruction --> [*]
```

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:162-178](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:244-275]()

### Construction and Initialization

The `VulkanBackend` constructor initializes core resources and determines execution mode. It checks for device features like FP16 support and configures memory allocators.

**Buffer Mode:**
```cpp
VulkanBackend::VulkanBackend(const VulkanRuntime* runtime) : Backend(MNN_FORWARD_VULKAN) {
    mRuntime = runtime;
    mDirect = (mRuntime->mGpuMode & MNNGpuMode::MNN_GPU_RECORD_BATCH) == 0;
    mUseFP16 = (mRuntime->mPrecision != BackendConfig::Precision_High && mRuntime->mDevice->getFP16Support());
    // ... allocator initialization ...
    mFence = std::make_shared<VulkanFence>(dev);
    mCmdBufferForCopy.reset(runtime->mCmdPool->allocBuffer());
}
```

**Image Mode:**
```cpp
VulkanBackend::VulkanBackend(const VulkanRuntime* runtime) : Backend(MNN_FORWARD_VULKAN) {
    mRuntime = runtime;
    mDirect = (mRuntime->mGpuMode & MNNGpuMode::MNN_GPU_RECORD_BATCH) == 0;
    mDynamicMemoryPool.reset(new VulkanMemoryPool(runtime->mMemoryPool.get()));
    mFence = std::make_shared<VulkanFence>(dev);
    if (!mDirect) {
        mCmdBuffer.reset(runtime->mCmdPool->allocBuffer());
    }
    mInitBuffer.reset(runtime->mCmdPool->allocBuffer());
}
```

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:99-118](), [source/backend/vulkan/image/backend/VulkanBackend.cpp:63-77](), [source/backend/vulkan/component/VulkanDevice.cpp:131-152]()

### Memory Acquisition (onAcquire)

The `onAcquire` method allocates GPU memory for tensors based on `StorageType`. In Buffer mode, it uses an `EagerBufferAllocator`, while Image mode uses `VulkanMemoryPool`.

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:105-106](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:219-242](), [source/backend/vulkan/image/backend/VulkanBackend.cpp:178-193]()

### Execution Creation (onCreate)

The `onCreate` method instantiates operator-specific execution objects using a creator map. If `mDirect` is false, it wraps executions in `VulkanBasicExecutionInDirect` for deferred command recording.

```mermaid
graph LR
    onCreate["VulkanBackend::onCreate()"] --> GetCreator["getCreatorMap()->find(op->type())"]
    GetCreator --> CreateExecution["creator->onCreate(inputs, outputs, op, this)"]
    CreateExecution --> VulkanBasicExecution["VulkanBasicExecution*"]
    
    VulkanBasicExecution --> CheckDirect{"mDirect?"}
    CheckDirect -->|"true"| DirectWrapper["new VulkanBasicExecutionDirect(originExecution)"]
    CheckDirect -->|"false"| InDirectWrapper["new VulkanBasicExecutionInDirect(originExecution)"]
    
    DirectWrapper --> Return["Return Execution*"]
    InDirectWrapper --> Return
```

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:244-275](), [source/backend/vulkan/image/backend/VulkanBackend.cpp:201-255]()

## Command Buffer Management

The Vulkan backend uses different command buffer strategies based on the `mDirect` flag.

```mermaid
graph TB
    subgraph "Direct Mode (mDirect=true)"
        DirectResize["VulkanBasicExecutionDirect::onResize()"]
        DirectCmdBegin["mCmdBuffer->begin(0)"]
        DirectEncode["mEncoder->onEncode(inputs, outputs, mCmdBuffer)"]
        DirectCmdEnd["mCmdBuffer->end()"]
        DirectExecute["VulkanBasicExecutionDirect::onExecute()"]
        DirectPush["pushCommand(mCmdBuffer->get())"]
        
        DirectResize --> DirectCmdBegin
        DirectCmdBegin --> DirectEncode
        DirectEncode --> DirectCmdEnd
        DirectExecute --> DirectPush
    end
    
    subgraph "Indirect Mode (mDirect=false)"
        InDirectResize["VulkanBasicExecutionInDirect::onResize()"]
        BackendBegin["VulkanBackend::onResizeBegin()"]
        SharedCmd["acquireIndirectSegmentForRecord()"]
        InDirectEncode["mEncoder->onEncode(inputs, outputs, cmdBuffer)"]
        BackendEnd["VulkanBackend::onResizeEnd()"]
        SealSegment["_sealIndirectSegment()"]
        
        BackendBegin --> SharedCmd
        InDirectResize --> InDirectEncode
        BackendEnd --> SealSegment
    end
```

**Sources:** [source/backend/vulkan/buffer/execution/VulkanBasicExecution.cpp:19-100](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:131-150]()

## Pipeline and Shader Management

Pipelines are managed via the `VulkanPipelineFactory`. Shaders are compiled from GLSL to SPIR-V and stored in `VulkanShaderMap`.

**Sources:** [source/backend/vulkan/buffer/compiler/VulkanShaderMap.cpp:5-52](), [source/backend/vulkan/buffer/shaders/AllShader.h:3-121](), [source/backend/vulkan/buffer/compiler/AllShader.cpp:2-102]()

### Specialization and Macros

Shaders support specialization constants and macro-based variants defined in `macro.json`. This allows the same shader source to be compiled for different configurations (e.g., `RELU`, `RELU6`, `FP16`).

**Sources:** [source/backend/vulkan/buffer/execution/glsl/macro.json:1-329]()

## Auto-Tuning System

The Vulkan backend includes an auto-tuning system to optimize local work group sizes (LWS) for compute shaders. It measures execution time via `getPipelineTime` which uses the `VulkanTimeProfiler`.

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.hpp:87-93](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:497-550]()

## FP16 Support

The Vulkan backend supports FP16 for reduced memory bandwidth. It uses `_VKFloatToHalf` and `_VKHalfToFloat` for host-side conversions and `VK_KHR_SHADER_FLOAT16_INT8_EXTENSION_NAME` for GPU-side execution.

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.hpp:24-40](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:49-71](), [source/backend/vulkan/component/VulkanDevice.cpp:131-152]()

## GPU Time Profiling

When compiled with `ENABLE_VULKAN_TIME_PROFILE`, the backend provides detailed GPU timing via `VulkanTimeProfiler` using `VK_QUERY_TYPE_TIMESTAMP`.

```mermaid
graph LR
    subgraph "Profiling Setup"
        Constructor["VulkanBackend::VulkanBackend()"]
        CreateProfiler["mTimeProfiler = new VulkanTimeProfiler(device)"]
    end
    
    subgraph "Profiling During Execution"
        Resize["VulkanBasicExecution::onResize()"]
        ProfileScope["VulkanTimeProfileScope scope(profiler, cmd, name, Kind::Execution)"]
        WriteStart["vkCmdWriteTimestamp(begin)"]
        Encode["mEncoder->onEncode()"]
        WriteEnd["vkCmdWriteTimestamp(end)"]
    end
    
    Constructor --> CreateProfiler
    Resize --> ProfileScope
    ProfileScope --> WriteStart
    WriteStart --> Encode
    Encode --> WriteEnd
```

**Sources:** [source/backend/vulkan/component/VulkanTimeProfiler.hpp:9-238](), [source/backend/vulkan/buffer/execution/VulkanBasicExecution.cpp:48-57]()

## Host-GPU Data Transfer

Transfer between CPU and GPU is handled via staging buffers (`mHostBuffer`) and command buffers. `_copyBufferToTensor` and `_copyTensorToBuffer` handle the mapping and memory copies.

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:75-97](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:380-473]()

## Build Configuration

The Vulkan backend is configured via CMake options:

| CMake Option | Default | Description |
|--------------|---------|-------------|
| `MNN_VULKAN` | OFF | Enable Vulkan backend |
| `MNN_VULKAN_IMAGE` | ON | Use image-based tensors (vs buffer-based) |
| `MNN_GPU_TIME_PROFILE` | OFF | Enable GPU timestamp profiling |

**Sources:** [source/backend/vulkan/CMakeLists.txt:1-55]()

---

