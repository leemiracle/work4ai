<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · extra page Graphics Device and Command Lists · fetched 2026-11-12 -->

# Graphics Device and Command Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/core/Stride.Core.Tests/TestSerialization.cs
- sources/core/Stride.Core/Serialization/DataSerializer.cs
- sources/engine/Stride.Engine.Tests/SpriteTestGame.cs
- sources/engine/Stride.Graphics.Tests.10_0/MaterialTransparencyTests.cs
- sources/engine/Stride.Graphics.Tests.10_0/NextGen/NextGenTest1.cs
- sources/engine/Stride.Graphics.Tests.11_0/Assets/BufferBarrierReadTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Assets/BufferBarrierTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Assets/BufferHazardReadTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Assets/MipDownsampleTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Assets/UnorderedAccessReverseIncrementTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/Assets/UnorderedAccessSlowWriteTestShader.sdsl
- sources/engine/Stride.Graphics.Tests.11_0/TestBufferBarrier.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestComputeReadMipWriteNextMip.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestSyncValidationBufferHazard.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestUnorderedAccessAfterShaderResource.cs
- sources/engine/Stride.Graphics.Tests.11_0/TestUnorderedAccessBarrier.cs
- sources/engine/Stride.Graphics.Tests/TestBufferTypedUnorderedAccess.cs
- sources/engine/Stride.Graphics.Tests/TestCaptureState.cs
- sources/engine/Stride.Graphics.Tests/TestCustomEffect.cs
- sources/engine/Stride.Graphics.Tests/TestGeometricPrimitives.cs
- sources/engine/Stride.Graphics.Tests/TestGpuProfiling.cs
- sources/engine/Stride.Graphics.Tests/TestRenderOutputDescription.cs
- sources/engine/Stride.Graphics.Tests/TestRenderToTexture.cs
- sources/engine/Stride.Graphics.Tests/TestSprite.cs
- sources/engine/Stride.Graphics.Tests/TestSubmittedLayouts.cs
- sources/engine/Stride.Graphics.Tests/TestSubresourceLayoutTracker.cs
- sources/engine/Stride.Graphics.Tests/TestTextureViewBarriers.cs
- sources/engine/Stride.Graphics.Tests/TestTimestampQueries.cs
- sources/engine/Stride.Graphics.Tests/TestUnorderedAccessTransitionUnbind.cs
- sources/engine/Stride.Graphics.Tests/TestVulkanBarrierBatching.cs
- sources/engine/Stride.Graphics/BarrierAccess.cs
- sources/engine/Stride.Graphics/BarrierLayout.cs
- sources/engine/Stride.Graphics/BarrierSync.cs
- sources/engine/Stride.Graphics/BlendStateDescription.cs
- sources/engine/Stride.Graphics/BlendStateRenderTargetDescription.cs
- sources/engine/Stride.Graphics/BlendStates.cs
- sources/engine/Stride.Graphics/Buffer.Argument.cs
- sources/engine/Stride.Graphics/Buffer.Constant.cs
- sources/engine/Stride.Graphics/Buffer.Index.cs
- sources/engine/Stride.Graphics/Buffer.Raw.cs
- sources/engine/Stride.Graphics/Buffer.Structured.cs
- sources/engine/Stride.Graphics/Buffer.Typed.cs
- sources/engine/Stride.Graphics/Buffer.Vertex.cs
- sources/engine/Stride.Graphics/Buffer.cs
- sources/engine/Stride.Graphics/BufferDescription.cs
- sources/engine/Stride.Graphics/BufferFlags.cs
- sources/engine/Stride.Graphics/DepthStencilStateDescription.cs
- sources/engine/Stride.Graphics/DepthStencilStates.cs
- sources/engine/Stride.Graphics/DepthStencilStencilOpDescription.cs
- sources/engine/Stride.Graphics/Direct3D11/Buffer.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/CommandList.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D12/BarrierMapping.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/Buffer.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/CompiledCommandList.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/DescriptorPool.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/DescriptorSet.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/DescriptorSetLayout.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/EnhancedBarriers.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/GraphicsResource.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/GraphicsResourceBase.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/MappedResource.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/PipelineState.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/QueryPool.Direct3D12.cs
- sources/engine/Stride.Graphics/Direct3D12/Texture.Direct3D12.cs
- sources/engine/Stride.Graphics/GraphicsResource.cs
- sources/engine/Stride.Graphics/GraphicsResourceAllocator.cs
- sources/engine/Stride.Graphics/GraphicsResourceBase.cs
- sources/engine/Stride.Graphics/GraphicsResourceFactoryBase.cs
- sources/engine/Stride.Graphics/GraphicsResourceLifetimeState.cs
- sources/engine/Stride.Graphics/GraphicsResourceLink.cs
- sources/engine/Stride.Graphics/GraphicsResourceRecyclePolicyDelegate.cs
- sources/engine/Stride.Graphics/GraphicsResourceState.cs
- sources/engine/Stride.Graphics/GraphicsResourceUsage.cs
- sources/engine/Stride.Graphics/MutablePipelineState.cs
- sources/engine/Stride.Graphics/Null/CommandList.Null.cs
- sources/engine/Stride.Graphics/PipelineStateDescription.cs
- sources/engine/Stride.Graphics/RasterizerStateDescription.cs
- sources/engine/Stride.Graphics/RasterizerStates.cs
- sources/engine/Stride.Graphics/RenderOutputDescription.cs
- sources/engine/Stride.Graphics/ResourceBarrierDescription.cs
- sources/engine/Stride.Graphics/ResourceBinder.cs
- sources/engine/Stride.Graphics/SubmittedLayoutReplay.cs
- sources/engine/Stride.Graphics/SubresourceLayoutTracker.cs
- sources/engine/Stride.Graphics/Texture.cs
- sources/engine/Stride.Graphics/TextureFlags.cs
- sources/engine/Stride.Graphics/TextureSubresourceRange.cs
- sources/engine/Stride.Graphics/VertexDeclaration.cs
- sources/engine/Stride.Graphics/Vulkan/BarrierMapping.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/Buffer.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/CompiledCommandList.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/DescriptorPool.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/DescriptorSet.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/DescriptorSetLayout.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/GraphicsAdapterFactory.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/GraphicsResource.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/PipelineBarriers.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/PipelineState.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/QueryPool.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/SamplerState.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/SwapChainGraphicsPresenter.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/Texture.Android.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/Texture.Apple.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/Texture.Vulkan.cs
- sources/engine/Stride.Graphics/Vulkan/VulkanConvertExtensions.cs
- sources/engine/Stride.Rendering/Rendering/Compositing/MSAAResolver.cs
- sources/engine/Stride.Rendering/Rendering/ComputeEffect/ComputeEffectShader.cs
- sources/engine/Stride.Rendering/Rendering/ComputeEffect/GGXPrefiltering/RadiancePrefilteringGGX.cs

</details>



## Purpose and Scope

This document covers the core graphics abstraction layer in Stride, focusing on `GraphicsDevice` and `CommandList` — the fundamental components for rendering operations. The `GraphicsDevice` manages the graphics hardware and resources, while `CommandList` records rendering commands for deferred execution. Together, they provide a unified API across multiple graphics backends (Vulkan, Direct3D 12, Direct3D 11).

For information about graphics resource types like textures and buffers, see their respective documentation. For pipeline state and shader management, see the Pipeline State documentation. For presentation and swap chains, see [Graphics Hardware Abstraction](#2.1.2).

Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:19-25](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:24-28]()

---

## GraphicsDevice Architecture

The `GraphicsDevice` class serves as the central interface to the graphics hardware, managing device initialization, resource allocation, command execution, and synchronization. It abstracts the underlying graphics API (Vulkan, D3D12, D3D11) through conditional compilation.

### Device Initialization and Lifecycle

`GraphicsDevice` initialization occurs in platform-specific partial methods. The device is created with a requested graphics profile, which determines feature level and capabilities.

**Device Initialization Code Mapping:**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DeviceInit["Device Initialization and Hardware Setup"]
    end
    subgraph "CodeEntitySpace"
        DeviceInit --> VulkanFile["GraphicsDevice.Vulkan.cs"]
        DeviceInit --> D3D12File["GraphicsDevice.Direct3D12.cs"]
        VulkanFile --> VkDeviceField["VkDevice nativeDevice"]
        VulkanFile --> VkQueueField["VkQueue NativeCommandQueue"]
        D3D12File --> D3DDeviceField["ID3D12Device* nativeDevice"]
        D3D12File --> D3DQueueField["ID3D12CommandQueue* nativeCommandQueue"]
    end
```
Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:48-55](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:82-85]()

### Key Device Properties and State

| Property | Type | Purpose |
|----------|------|---------|
| `NativeDevice` | `VkDevice` / `ID3D12Device*` | Platform-specific device handle [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:51-51](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:82-82]() |
| `NativeCommandQueue` | `VkQueue` / `ID3D12CommandQueue*` | Main graphics command queue [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:53-53](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:83-83]() |
| `IsDeferred` | `bool` | Always true; command lists execute deferred |
| `FrameFence` | `FenceHelper` | Tracks frame completion [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:72-72]() |
| `CommandListFence` | `FenceHelper` | Tracks command list execution [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:73-73]() |
| `CopyFence` | `FenceHelper` | Tracks copy operations [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:74-74]() |

Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:51-77](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:82-101]()

### Resource Management

The device manages pools for efficient resource allocation and reuse:

**Vulkan Resource Pools:**
- `DescriptorPools` (`HeapPool`): Manages `VkDescriptorPool` objects [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:77-77]()
- `NativeCopyCommandPools` (`ThreadLocal<CommandBufferPool>`): Per-thread command buffers for copy operations [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:56-56]()
- `DescriptorPoolLists` / `StagingResourceLists`: Concurrent pools for temporary lists [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:28-30]()

**Direct3D 12 Resource Pools:**
- `CommandAllocators` (`CommandAllocatorPool`): Reuses `ID3D12CommandAllocator` objects [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:121-125]()
- `DescriptorHeapLists` (`ConcurrentPool`): Manages native Direct3D 12 Descriptor Heaps [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:76-76]()
- `StagingResourceLists` (`ConcurrentPool`): Pool for staging resource lists [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:68-68]()

Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:27-77](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:67-77]()

---

## CommandList Recording and Execution

`CommandList` provides the API for recording graphics commands. Commands are recorded into a platform-specific native command buffer and executed later as a batch.

### CommandList Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: New(device)
    Created --> Recording: Reset()
    Recording --> Recording: Draw/Clear/SetXXX
    Recording --> Closed: Close()
    Closed --> Executed: ExecuteCommandList()
    Executed --> Recording: Reset()
    Executed --> [*]: Destroy
    
    note right of Recording
        Commands recorded to
        native command buffer
    end note
    
    note right of Closed
        CompiledCommandList
        ready for submission
    end note
```
Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:79-152]()

### Command Recording Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CmdRec["Command List Recording and Buffer Management"]
    end
    subgraph "CodeEntitySpace"
        CmdRec --> VulkanCL["CommandList.Vulkan.cs"]
        CmdRec --> D3D12CL["CommandList.Direct3D12.cs"]
        VulkanCL --> VkBuffPool["CommandBufferPool CommandBufferPool"]
        VulkanCL --> VkCmdBuf["CompiledCommandList currentCommandList"]
        D3D12CL --> D12Queue["Queue<ComPtr<ID3D12GraphicsCommandList7>> NativeCommandLists"]
        D12CL --> SrvHeapWrap["DescriptorHeapWrapper srvHeap"]
    end
```
Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:24-78](), [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:31-66]()

### Reset and Begin Recording

**Vulkan:**
The `Reset()` method increments `CommandListId` to force barrier re-issuance, clears layout dictionaries, and acquires a native command buffer from `CommandBufferPool`, initializing it via `vkBeginCommandBuffer` [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:103-134]().

**Direct3D 12:**
`Reset()` flushes resource barriers, resets SRV and sampler heaps, clears descriptor mappings, and acquires a fresh command allocator [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:146-166]().

Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:103-141](), [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:146-166]()

### Close and Compile

`Close()` finalizes recording and returns a `CompiledCommandList`:

**Vulkan Close:**
1. Call `CleanupRenderPass()` to end any active render pass.
2. Call `vkEndCommandBuffer()`.
3. Clear updating command lists on staging resources and return `CompiledCommandList`.

Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:150-160]()

---

## Synchronization and Fences

Stride uses fences (timeline semaphores in Vulkan, `ID3D12Fence` in D3D12) for GPU-GPU and CPU-GPU synchronization.

### Fence Types and Usage

| Fence | Purpose | Signaled When |
|-------|---------|---------------|
| `FrameFence` | Tracks frame completion | End of frame / Swapchain presentation [sources/engine/Stride.Graphics/Vulkan/SwapChainGraphicsPresenter.Vulkan.cs:148-161]() |
| `CommandListFence` | Tracks command list execution | Command list submitted to queue |
| `CopyFence` | Tracks copy operations | Copy command buffer submitted |

Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:72-76]()

---

## Resource State Management

Graphics resources transition between states (layouts in Vulkan, resource states in D3D12) to satisfy hardware requirements for different operations.

### Resource State Tracking and Barriers

Stride tracks resource layouts per command list using dictionaries such as `currentCbLayouts` and `currentCbBufferLayouts` in Vulkan [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:35-63](), and `cbLayouts` and `pendingBarriers` in Direct3D 12 [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:41-59]().
- **Vulkan:** Uses `VkImageLayout`, `VkAccessFlags`, and `VkPipelineStageFlags` converted via `BarrierMapping` [sources/engine/Stride.Graphics/Vulkan/BarrierMapping.Vulkan.cs:13-87]().
- **Direct3D 12:** Uses `ResourceStates` enum and explicit `ResourceBarrierTransition` calls, coalesced via internal barrier maps.

Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:35-63](), [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:41-59]()

---

## Descriptor Management

### Descriptor Sets (Vulkan)
Vulkan uses `VkDescriptorPool` and `VkDescriptorSet`. The `CommandList` tracks allocated type counts and sets to manage descriptor allocation dynamically during command recording [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:70-74]().

### Descriptor Heaps (Direct3D 12)
D3D12 manages heaps per command list for Shader Resource Views, Constant Buffers, Unordered Access Views, and Samplers, caching CPU/GPU handle mappings to avoid redundant copies [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:31-63]().

Sources: [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:70-74](), [sources/engine/Stride.Graphics/Direct3D12/CommandList.Direct3D12.cs:31-63]()

---

## Resource Recreations

Resources such as `Texture` and `Buffer` provide a `Recreate` method. This is typically used during device reset scenarios or when initial data needs to be re-uploaded to the GPU.

**Buffer Initialization:**
`Buffer.InitializeFromImpl` creates native buffers and allocates device memory according to `BufferDescription` and view flags (VertexBuffer, IndexBuffer, UniformBuffer, StorageBuffer) [sources/engine/Stride.Graphics/Vulkan/Buffer.Vulkan.cs:23-156](), [sources/engine/Stride.Graphics/Direct3D12/Buffer.Direct3D12.cs:47-114]().

**Texture Initialization:**
Textures are initialized via `InitializeFromImpl`, mapping pixel formats and configuring `VkImageAspectFlags` and subresource ranges [sources/engine/Stride.Graphics/Vulkan/Texture.Vulkan.cs:126-146](), [sources/engine/Stride.Graphics/Direct3D12/Texture.Direct3D12.cs:118-130]().

Sources: [sources/engine/Stride.Graphics/Vulkan/Buffer.Vulkan.cs:23-156](), [sources/engine/Stride.Graphics/Vulkan/Texture.Vulkan.cs:126-146]()

---

## Performance Considerations

- **Command List Recycling:** Stride reuses native command buffer objects and allocation pools to minimize per-frame allocation overhead [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:91-98]().
- **Concurrent Execution:** `QueueLock` serializes native queue submissions across threads [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:54-54](), [sources/engine/Stride.Graphics/Direct3D12/GraphicsDevice.Direct3D12.cs:107-107]().
- **Alignment:** Constant buffers and uniform allocations respect hardware alignment constraints.

Sources: [sources/engine/Stride.Graphics/Vulkan/GraphicsDevice.Vulkan.cs:54-54](), [sources/engine/Stride.Graphics/Vulkan/CommandList.Vulkan.cs:91-98]()

---

