<!-- source: DeepWiki mcp.deepwiki.com · repo turanszkij/WickedEngine · page 4 Graphics Device Abstraction · fetched 2026-11-12 -->

# Graphics Device Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- WickedEngine/wiGraphics.h
- WickedEngine/wiGraphicsDevice.h
- WickedEngine/wiGraphicsDevice_DX12.cpp
- WickedEngine/wiGraphicsDevice_DX12.h
- WickedEngine/wiGraphicsDevice_Vulkan.cpp
- WickedEngine/wiGraphicsDevice_Vulkan.h

</details>



The graphics device abstraction provides a unified interface for GPU operations across DirectX 12, Vulkan, and DirectX 11 implementations. The abstraction uses an internal state pattern where platform-agnostic resource handles (`GPUBuffer`, `Texture`, `Shader`, etc.) contain opaque `internal_state` pointers to platform-specific implementation structures.

The core abstraction is defined in `GraphicsDevice` [WickedEngine/wiGraphicsDevice.h:51-413]() with platform implementations in `GraphicsDevice_DX12` [WickedEngine/wiGraphicsDevice_DX12.h:41-623](), `GraphicsDevice_Vulkan` [WickedEngine/wiGraphicsDevice_Vulkan.h:111-693](), and `GraphicsDevice_DX11`.

For higher-level rendering that uses this abstraction, see page 3.2. For shader compilation, see page 4.1.

## Core Architecture

The `GraphicsDevice` abstract base class defines the complete interface for graphics operations [WickedEngine/wiGraphicsDevice.h:51-413](). Platform-specific implementations (`GraphicsDevice_DX12`, `GraphicsDevice_Vulkan`) inherit from this base and override virtual methods to provide API-specific functionality.

```mermaid
classDiagram
    class GraphicsDevice {
        <<abstract>>
        #BUFFERCOUNT: uint32_t
        #FRAMECOUNT: uint64_t
        #capabilities: GraphicsDeviceCapability
        +CreateBuffer2(desc, init_callback, buffer, alias, alias_offset)
        +CreateTexture(desc, initial_data, texture, alias, alias_offset)
        +CreateShader(stage, shadercode, shadercode_size, shader)
        +CreatePipelineState(desc, pso, renderpass_info)
        +BeginCommandList(queue)
        +SubmitCommandLists()
        +Barrier(barriers, numBarriers, cmd)
        +Draw(vertexCount, startVertexLocation, cmd)
        +Dispatch(threadGroupCountX, threadGroupCountY, threadGroupCountZ, cmd)
        +GetBufferIndex() uint32_t
    }
    
    class GraphicsDevice_Vulkan {
        -VkInstance instance
        -VkDevice device
        -VkPhysicalDevice physicalDevice
        -CommandQueue queues[QUEUE_COUNT]
        -AllocationHandler allocationhandler
        -pso_layout_cache: unordered_map
        +CreateSwapChain(desc, window, swapchain)
        +CreateBuffer2(desc, init_callback, buffer, alias, alias_offset)
        +CreateTexture(desc, initial_data, texture, alias, alias_offset)
    }
    
    class GraphicsDevice_DX12 {
        -ID3D12Device5 device
        -IDXGIFactory4 dxgiFactory
        -CommandQueue queues[QUEUE_COUNT]
        -AllocationHandler allocationhandler
        -pipelines_global: unordered_map
        +CreateSwapChain(desc, window, swapchain)
        +CreateBuffer2(desc, init_callback, buffer, alias, alias_offset)
        +CreateTexture(desc, initial_data, texture, alias, alias_offset)
    }
    
    GraphicsDevice <|-- GraphicsDevice_Vulkan
    GraphicsDevice <|-- GraphicsDevice_DX12
```

**Sources:** [WickedEngine/wiGraphicsDevice.h:51-413](), [WickedEngine/wiGraphicsDevice_Vulkan.h:111-693](), [WickedEngine/wiGraphicsDevice_DX12.h:41-623]()

### Internal State Pattern

All GPU resources use an internal state pattern to hide platform-specific details. Each resource type has a corresponding internal implementation structure:

| Platform-Agnostic Type | Vulkan Internal State | DX12 Internal State |
|------------------------|----------------------|---------------------|
| `GPUBuffer` | `Buffer_Vulkan` [WickedEngine/wiGraphicsDevice_Vulkan.cpp:656-753]() | `Buffer_DX12` |
| `Texture` | `Texture_Vulkan` [WickedEngine/wiGraphicsDevice_Vulkan.cpp:754-864]() | `Texture_DX12` |
| `Shader` | `Shader_Vulkan` [WickedEngine/wiGraphicsDevice_Vulkan.cpp:897-928]() | `Shader_DX12` |
| `PipelineState` | `PipelineState_Vulkan` [WickedEngine/wiGraphicsDevice_Vulkan.cpp:929-968]() | `PipelineState_DX12` |
| `Sampler` | `Sampler_Vulkan` [WickedEngine/wiGraphicsDevice_Vulkan.cpp:865-881]() | `Sampler_DX12` |

The `to_internal<T>()` template functions [WickedEngine/wiGraphicsDevice_Vulkan.cpp:1098-1108]() cast from platform-agnostic handles to internal state structures.

## Resource Management System

GPU resources inherit from `GPUResource` which contains a `std::shared_ptr<void> internal_state` member. Resources are created through virtual factory methods on `GraphicsDevice` that return success/failure status.

```mermaid
graph TB
    subgraph "Resource Types"
        GPUResource["GPUResource<br/>Base resource class"]
        GPUBuffer["GPUBuffer<br/>Vertex/Index/Constant Buffers"]
        Texture["Texture<br/>2D/3D/Cube/Array Textures"]
        Shader["Shader<br/>VS/PS/CS/MS/AS/GS/HS/DS"]
        PipelineState["PipelineState<br/>Graphics Pipeline"]
        RTPipelineState["RaytracingPipelineState<br/>RT Pipeline"]
        BVH["RaytracingAccelerationStructure<br/>TLAS/BLAS"]
        SwapChain["SwapChain<br/>Display surface"]
        VideoDecoder["VideoDecoder<br/>Hardware video decode"]
    end
    
    subgraph "Creation Methods"
        CreateBuffer2["CreateBuffer2()"]
        CreateTexture["CreateTexture()"]
        CreateShader["CreateShader()"]
        CreatePipelineState["CreatePipelineState()"]
        CreateSwapChain["CreateSwapChain()"]
        CreateRaytracingAccelerationStructure["CreateRaytracingAccelerationStructure()"]
        CreateRaytracingPipelineState["CreateRaytracingPipelineState()"]
        CreateVideoDecoder["CreateVideoDecoder()"]
    end
    
    subgraph "Platform Implementation"
        VulkanBuffer["Buffer_Vulkan<br/>VkBuffer + VmaAllocation"]
        VulkanTexture["Texture_Vulkan<br/>VkImage + VmaAllocation"]
        DX12Buffer["Buffer_DX12<br/>ID3D12Resource + D3D12MA::Allocation"]
        DX12Texture["Texture_DX12<br/>ID3D12Resource + D3D12MA::Allocation"]
    end
    
    GPUResource --> GPUBuffer
    GPUResource --> Texture
    
    CreateBuffer2 --> GPUBuffer
    CreateTexture --> Texture
    CreateShader --> Shader
    CreatePipelineState --> PipelineState
    CreateSwapChain --> SwapChain
    CreateRaytracingAccelerationStructure --> BVH
    CreateRaytracingPipelineState --> RTPipelineState
    CreateVideoDecoder --> VideoDecoder
    
    GPUBuffer --> VulkanBuffer
    GPUBuffer --> DX12Buffer
    Texture --> VulkanTexture
    Texture --> DX12Texture
```

**Sources:** [WickedEngine/wiGraphicsDevice.h:72-84](), [WickedEngine/wiGraphicsDevice_Vulkan.cpp:656-928]()

### Memory Allocation

Both DX12 and Vulkan implementations use external memory allocators for efficient GPU memory management:

- **Vulkan**: Uses VMA (Vulkan Memory Allocator) [WickedEngine/wiGraphicsDevice_Vulkan.h:24](), accessed via `allocationhandler->allocator` of type `VmaAllocator` [WickedEngine/wiGraphicsDevice_Vulkan.h:576]()
- **DX12**: Uses D3D12MA (D3D12 Memory Allocator) [WickedEngine/wiGraphicsDevice_DX12.h:30](), accessed via `allocationhandler->allocator` of type `D3D12MA::Allocator` [WickedEngine/wiGraphicsDevice_DX12.h:482]()

Internal resource structures store both the native handle (`VkBuffer`/`ID3D12Resource`) and the allocation handle (`VmaAllocation`/`D3D12MA::Allocation`). For example, `Buffer_Vulkan` contains:
```cpp
VkBuffer resource = VK_NULL_HANDLE;
VmaAllocation allocation = nullptr;
```
[WickedEngine/wiGraphicsDevice_Vulkan.cpp:660-661]()

### Subresource Management and Bindless Descriptors

The abstraction provides subresource views for accessing resources in different ways. Subresources are created via `CreateSubresource()` [WickedEngine/wiGraphicsDevice.h:86-87]() and return an integer index for bindless descriptor access.

| Subresource Type | Purpose | Example Usage |
|------------------|---------|---------------|
| `SubresourceType::SRV` | Shader Resource View | Binding texture for reading in shaders |
| `SubresourceType::UAV` | Unordered Access View | Compute shader output targets |
| `SubresourceType::RTV` | Render Target View | Color attachment in render passes |
| `SubresourceType::DSV` | Depth Stencil View | Depth/stencil attachment |

#### Vulkan Bindless Implementation

Vulkan uses descriptor indexing for bindless resources. The `BindlessDescriptorHeap` structure [WickedEngine/wiGraphicsDevice_Vulkan.h:583-717]() manages descriptor pools with the following properties:

- `VkDescriptorSetLayout descriptorSetLayout` - Layout with single large binding
- `VkDescriptorPool descriptorPool` - Pool with `UPDATE_AFTER_BIND` flag
- `VkDescriptorSet descriptorSet` - Single descriptor set for all resources
- `wi::vector<int> freelist` - Available descriptor indices

Descriptor types managed:
- `VK_DESCRIPTOR_TYPE_SAMPLED_IMAGE` - SRV textures [WickedEngine/wiGraphicsDevice_Vulkan.cpp:676-680]()
- `VK_DESCRIPTOR_TYPE_STORAGE_IMAGE` - UAV textures [WickedEngine/wiGraphicsDevice_Vulkan.cpp:690-693]()
- `VK_DESCRIPTOR_TYPE_STORAGE_BUFFER` - SRV/UAV buffers [WickedEngine/wiGraphicsDevice_Vulkan.cpp:685-689]()
- `VK_DESCRIPTOR_TYPE_UNIFORM_TEXEL_BUFFER` - Typed SRV buffers [WickedEngine/wiGraphicsDevice_Vulkan.cpp:681-684]()
- `VK_DESCRIPTOR_TYPE_SAMPLER` - Samplers

Each subresource stores its bindless index in the `index` field [WickedEngine/wiGraphicsDevice_Vulkan.cpp:666]() [WickedEngine/wiGraphicsDevice_Vulkan.cpp:764]().

#### DX12 Descriptor Heaps

DX12 uses two GPU-visible descriptor heaps managed by `DescriptorHeapGPU` [WickedEngine/wiGraphicsDevice_DX12.h:454-476]():

- `descriptorheap_res` - CBV/SRV/UAV descriptors (500,000 capacity)
- `descriptorheap_sam` - Sampler descriptors (256 capacity)

The heaps use atomic allocation counters (`allocationOffset`) and track GPU progress via fences to enable lock-free descriptor allocation.

**Sources:** [WickedEngine/wiGraphicsDevice_Vulkan.h:583-717](), [WickedEngine/wiGraphicsDevice_DX12.h:454-476](), [WickedEngine/wiGraphicsDevice_Vulkan.cpp:656-864]()

## Command List System

The `CommandList` struct [WickedEngine/wiGraphicsDevice.h:17-21]() is a lightweight handle containing an `internal_state` pointer to platform-specific command list implementations. Command lists are allocated via `BeginCommandList()` [WickedEngine/wiGraphicsDevice.h:104]() and submitted via `SubmitCommandLists()` [WickedEngine/wiGraphicsDevice.h:107]().

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Device as "GraphicsDevice"
    participant CmdList as "CommandList_Vulkan/DX12"
    participant GPU as "GPU Queue"
    
    App->>Device: BeginCommandList(QUEUE_GRAPHICS)
    Device->>CmdList: Allocate CommandList
    Device-->>App: Return CommandList handle
    
    App->>Device: RenderPassBegin(images, cmd)
    Device->>CmdList: Begin render pass
    
    App->>Device: BindPipelineState(pso, cmd)
    Device->>CmdList: Record pipeline bind
    
    App->>Device: BindVertexBuffers(buffers, cmd)
    Device->>CmdList: Record vertex buffer bind
    
    App->>Device: DrawIndexed(indexCount, cmd)
    Device->>CmdList: Record draw command
    
    App->>Device: RenderPassEnd(cmd)
    Device->>CmdList: End render pass
    
    App->>Device: SubmitCommandLists()
    Device->>GPU: Submit all recorded commands
    Device->>CmdList: Reset for next frame
```

### Command List Implementation Structures

#### Vulkan Command List State

`CommandList_Vulkan` [WickedEngine/wiGraphicsDevice_Vulkan.h:326-388]() maintains:

- `VkCommandPool commandPools[BUFFERCOUNT][QUEUE_COUNT]` - Pools per frame/queue
- `VkCommandBuffer commandBuffers[BUFFERCOUNT][QUEUE_COUNT]` - Command buffers
- `DescriptorBinder binder` - Descriptor binding state [WickedEngine/wiGraphicsDevice_Vulkan.h:337]()
- `GPULinearAllocator frame_allocators[BUFFERCOUNT]` - Per-frame temp allocations [WickedEngine/wiGraphicsDevice_Vulkan.h:339]()
- `wi::vector<VkSemaphore> waits` / `signals` - Inter-queue synchronization [WickedEngine/wiGraphicsDevice_Vulkan.h:334-335]()
- `wi::vector<VkImageMemoryBarrier2> frame_imageBarriers` - Pending barriers [WickedEngine/wiGraphicsDevice_Vulkan.h:351]()

#### DX12 Command List State

`CommandList_DX12` [WickedEngine/wiGraphicsDevice_DX12.h:159-266]() maintains:

- `ID3D12CommandAllocator* commandAllocators[BUFFERCOUNT][QUEUE_COUNT]` - Allocators per frame/queue
- `ID3D12CommandList* commandLists[QUEUE_COUNT]` - Command lists (reused)
- `DescriptorBinder binder` - Descriptor binding state [WickedEngine/wiGraphicsDevice_DX12.h:171]()
- `GPULinearAllocator frame_allocators[BUFFERCOUNT]` - Per-frame temp allocations [WickedEngine/wiGraphicsDevice_DX12.h:172]()
- `wi::vector<Semaphore> waits` / `signals` - Inter-queue synchronization [WickedEngine/wiGraphicsDevice_DX12.h:168-169]()
- `wi::vector<D3D12_RESOURCE_BARRIER> frame_barriers` - Pending barriers [WickedEngine/wiGraphicsDevice_DX12.h:174]()

**Sources:** [WickedEngine/wiGraphicsDevice_Vulkan.h:326-388](), [WickedEngine/wiGraphicsDevice_DX12.h:159-266]()

### Descriptor Binding System

Both implementations use a `DescriptorBinder` to track bound resources and flush descriptor updates before draw/dispatch calls.

#### DescriptorBindingTable

The `DescriptorBindingTable` [WickedEngine/wiGraphicsDevice.h:30-39]() tracks currently bound resources:

```cpp
GPUBuffer CBV[DESCRIPTORBINDER_CBV_COUNT];           // 14 constant buffers
uint64_t CBV_offset[DESCRIPTORBINDER_CBV_COUNT];
GPUResource SRV[DESCRIPTORBINDER_SRV_COUNT];         // 16 shader resources
int SRV_index[DESCRIPTORBINDER_SRV_COUNT];           // bindless indices
GPUResource UAV[DESCRIPTORBINDER_UAV_COUNT];         // 16 UAVs
int UAV_index[DESCRIPTORBINDER_UAV_COUNT];
Sampler SAM[DESCRIPTORBINDER_SAMPLER_COUNT];         // 8 samplers
```

The binder marks itself dirty when bindings change [WickedEngine/wiGraphicsDevice_Vulkan.h:277-285]() and flushes updates in `predraw()` / `predispatch()` [WickedEngine/wiGraphicsDevice_Vulkan.h:402-405]().

**Sources:** [WickedEngine/wiGraphicsDevice.h:23-39](), [WickedEngine/wiGraphicsDevice_Vulkan.h:261-290]()

### Queue Management and Synchronization

The abstraction supports four queue types [WickedEngine/wiGraphicsDevice.h:41-49]() with dedicated command queues for parallel execution:

```mermaid
graph LR
    subgraph "Queue Types"
        GRAPHICS["QUEUE_GRAPHICS<br/>Rendering Commands"]
        COMPUTE["QUEUE_COMPUTE<br/>Compute Shaders"]
        COPY["QUEUE_COPY<br/>Resource Transfers"]
        VIDEO["QUEUE_VIDEO_DECODE<br/>Video Decoding"]
    end
    
    subgraph "Vulkan Implementation"
        VkGraphicsQueue["VkQueue graphicsQueue"]
        VkComputeQueue["VkQueue computeQueue"]
        VkCopyQueue["VkQueue copyQueue"]
        VkVideoQueue["VkQueue videoQueue"]
        VkQueueFamilies["queueFamilies<br/>VkQueueFamilyProperties2"]
    end
    
    subgraph "DX12 Implementation"
        D3DGraphicsQueue["ID3D12CommandQueue graphics"]
        D3DComputeQueue["ID3D12CommandQueue compute"]
        D3DCopyQueue["ID3D12CommandQueue copy"]
        D3DVideoQueue["ID3D12CommandQueue video"]
        D3DQueueDesc["D3D12_COMMAND_QUEUE_DESC desc"]
    end
    
    GRAPHICS --> VkGraphicsQueue
    GRAPHICS --> D3DGraphicsQueue
    COMPUTE --> VkComputeQueue
    COMPUTE --> D3DComputeQueue
    COPY --> VkCopyQueue
    COPY --> D3DCopyQueue
    VIDEO --> VkVideoQueue
    VIDEO --> D3DVideoQueue
    
    VkQueueFamilies --> VkGraphicsQueue
    VkQueueFamilies --> VkComputeQueue
    VkQueueFamilies --> VkCopyQueue
    VkQueueFamilies --> VkVideoQueue
    
    D3DQueueDesc --> D3DGraphicsQueue
    D3DQueueDesc --> D3DComputeQueue
    D3DQueueDesc --> D3DCopyQueue
    D3DQueueDesc --> D3DVideoQueue
```

Each queue type is optimized for specific workloads:

| Queue Type | Primary Use | Typical Operations |
|------------|-------------|-------------------|
| `QUEUE_GRAPHICS` | Rendering operations | Draw calls, render passes, graphics pipeline operations |
| `QUEUE_COMPUTE` | Compute workloads | Dispatch calls, compute shaders, ray tracing |
| `QUEUE_COPY` | Resource transfers | Buffer/texture copies, resource uploads/downloads |
| `QUEUE_VIDEO_DECODE` | Video decoding | Hardware-accelerated video decoding operations |

#### Inter-Queue Synchronization

**Vulkan**: Uses semaphores for queue synchronization. The `CommandQueue` structure [WickedEngine/wiGraphicsDevice_Vulkan.h:199-220]() maintains:
- `VkSemaphore frame_semaphores[BUFFERCOUNT][QUEUE_COUNT]` - Per-frame/queue semaphores
- `submit_waitSemaphoreInfos` / `submit_signalSemaphoreInfos` - Wait/signal semaphore arrays

Command lists can wait for other command lists via `WaitCommandList()` which adds semaphore dependencies [WickedEngine/wiGraphicsDevice_Vulkan.h:503]().

**DX12**: Uses fences for synchronization. The `Semaphore` structure [WickedEngine/wiGraphicsDevice_DX12.h:80-84]() wraps:
- `ID3D12Fence* fence`
- `uint64_t fenceValue`

Command queues signal/wait via `CommandQueue::signal()` and `CommandQueue::wait()` [WickedEngine/wiGraphicsDevice_DX12.h:92-93]().

**Sources:** [WickedEngine/wiGraphicsDevice.h:41-49](), [WickedEngine/wiGraphicsDevice_Vulkan.h:199-224](), [WickedEngine/wiGraphicsDevice_DX12.h:80-95]()

## Platform-Specific Implementations

### Vulkan Implementation

`GraphicsDevice_Vulkan` [WickedEngine/wiGraphicsDevice_Vulkan.h:111-693]() initializes Vulkan via the following sequence:

1. Load Volk [WickedEngine/wiGraphicsDevice_Vulkan.cpp:14-15]() for dynamic Vulkan loading
2. Create `VkInstance` with validation layers (if enabled) [WickedEngine/wiGraphicsDevice_Vulkan.h:115]()
3. Setup debug messenger via `VK_EXT_debug_utils` [WickedEngine/wiGraphicsDevice_Vulkan.h:116]()
4. Select physical device based on preference [WickedEngine/wiGraphicsDevice_Vulkan.h:117]()
5. Query queue families and create logical device [WickedEngine/wiGraphicsDevice_Vulkan.h:119-126]()
6. Initialize VMA allocator [WickedEngine/wiGraphicsDevice_Vulkan.h:576]()

```mermaid
graph TB
    subgraph "Vulkan Core Objects"
        VkInstance["VkInstance<br/>instance"]
        VkDevice["VkDevice<br/>device"]
        VkPhysicalDevice["VkPhysicalDevice<br/>physicalDevice"]
        DebugUtils["VkDebugUtilsMessengerEXT<br/>debugUtilsMessenger"]
    end
    
    subgraph "Feature & Property Tracking"
        Properties2["VkPhysicalDeviceProperties2<br/>properties2"]
        Features2["VkPhysicalDeviceFeatures2<br/>features2"]
        Properties_1_2["VkPhysicalDeviceVulkan12Properties<br/>properties_1_2"]
        Features_1_2["VkPhysicalDeviceVulkan12Features<br/>features_1_2"]
        RaytracingProps["VkPhysicalDeviceRayTracingPipelinePropertiesKHR<br/>raytracing_properties"]
        MeshShaderProps["VkPhysicalDeviceMeshShaderPropertiesEXT<br/>mesh_shader_properties"]
    end
    
    subgraph "Queue Management"
        GraphicsFamily["uint32_t graphicsFamily"]
        ComputeFamily["uint32_t computeFamily"]
        CopyFamily["uint32_t copyFamily"]
        VideoFamily["uint32_t videoFamily"]
        GraphicsQueue["VkQueue graphicsQueue"]
        ComputeQueue["VkQueue computeQueue"]
        CopyQueue["VkQueue copyQueue"]
        VideoQueue["VkQueue videoQueue"]
    end
    
    subgraph "Memory Management"
        VmaAllocator["VmaAllocator<br/>allocationhandler->allocator"]
        BindlessHeaps["BindlessDescriptorHeap<br/>SRV/UAV/Sampler heaps"]
        AllocationHandler["AllocationHandler<br/>Resource lifetime management"]
    end
    
    subgraph "Pipeline Management"
        PipelineCache["VkPipelineCache<br/>pipelineCache"]
        PSOLayoutCache["unordered_map<PSOLayoutHash, PSOLayout><br/>pso_layout_cache"]
        PipelinesGlobal["unordered_map<PipelineHash, VkPipeline><br/>pipelines_global"]
    end
    
    VkInstance --> VkDevice
    VkInstance --> DebugUtils
    VkPhysicalDevice --> VkDevice
    VkPhysicalDevice --> Properties2
    VkPhysicalDevice --> Features2
    Properties2 --> Properties_1_2
    Properties2 --> RaytracingProps
    Properties2 --> MeshShaderProps
    Features2 --> Features_1_2
    
    VkDevice --> GraphicsFamily
    VkDevice --> ComputeFamily
    VkDevice --> CopyFamily
    VkDevice --> VideoFamily
    GraphicsFamily --> GraphicsQueue
    ComputeFamily --> ComputeQueue
    CopyFamily --> CopyQueue
    VideoFamily --> VideoQueue
    
    VkDevice --> VmaAllocator
    VkDevice --> PipelineCache
    VkDevice --> PSOLayoutCache
    VkDevice --> PipelinesGlobal
    VkDevice --> AllocationHandler
```

#### Feature and Property Queries

The implementation queries device properties and features via chained structures:

**Properties Chain** [WickedEngine/wiGraphicsDevice_Vulkan.h:136-147]():
- `VkPhysicalDeviceProperties2 properties2`
- `VkPhysicalDeviceVulkan11Properties properties_1_1`
- `VkPhysicalDeviceVulkan12Properties properties_1_2`
- `VkPhysicalDeviceVulkan13Properties properties_1_3`
- `VkPhysicalDeviceRayTracingPipelinePropertiesKHR raytracing_properties`
- `VkPhysicalDeviceMeshShaderPropertiesEXT mesh_shader_properties`

**Features Chain** [WickedEngine/wiGraphicsDevice_Vulkan.h:149-160]():
- `VkPhysicalDeviceFeatures2 features2`
- `VkPhysicalDeviceVulkan12Features features_1_2` (enables `descriptorBindingPartiallyBound`, `bufferDeviceAddress`, etc.)
- `VkPhysicalDeviceAccelerationStructureFeaturesKHR acceleration_structure_features`
- `VkPhysicalDeviceRayTracingPipelineFeaturesKHR raytracing_features`
- `VkPhysicalDeviceMeshShaderFeaturesEXT mesh_shader_features`

#### Format and State Conversion

Vulkan uses numerous converter functions [WickedEngine/wiGraphicsDevice_Vulkan.cpp:52-580]() to translate engine enums to Vulkan:

- `_ConvertFormat()` - `Format` → `VkFormat` [WickedEngine/wiGraphicsDevice_Vulkan.cpp:52-190]()
- `_ConvertImageLayout()` - `ResourceState` → `VkImageLayout` [WickedEngine/wiGraphicsDevice_Vulkan.cpp:336-374]()
- `_ConvertPipelineStage()` - `ResourceState` → `VkPipelineStageFlags2` [WickedEngine/wiGraphicsDevice_Vulkan.cpp:416-473]()
- `_ParseResourceState()` - `ResourceState` → `VkAccessFlags2` [WickedEngine/wiGraphicsDevice_Vulkan.cpp:474-551]()
- `_ConvertStageFlags()` - `ShaderStage` → `VkShaderStageFlags` [WickedEngine/wiGraphicsDevice_Vulkan.cpp:375-398]()

**Sources:** [WickedEngine/wiGraphicsDevice_Vulkan.h:136-160](), [WickedEngine/wiGraphicsDevice_Vulkan.cpp:52-580]()

### DirectX 12 Implementation

`GraphicsDevice_DX12` [WickedEngine/wiGraphicsDevice_DX12.h:41-623]() initializes DirectX 12 via:

1. Load DLLs dynamically on Windows Desktop [WickedEngine/wiGraphicsDevice_DX12.cpp:52-60]()
   - `CreateDXGIFactory2` from dxgi.dll
   - `D3D12CreateDevice` from d3d12.dll
2. Create `IDXGIFactory4` [WickedEngine/wiGraphicsDevice_DX12.h:45]()
3. Enumerate adapters and select based on preference
4. Create `ID3D12Device5` [WickedEngine/wiGraphicsDevice_DX12.h:47]()
5. Create command queues for each queue type [WickedEngine/wiGraphicsDevice_DX12.h:86-95]()
6. Initialize D3D12MA allocator [WickedEngine/wiGraphicsDevice_DX12.h:482]()

```mermaid
graph TB
    subgraph "DX12 Core Objects"
        IDXGIFactory["IDXGIFactory4<br/>dxgiFactory"]
        ID3D12Device["ID3D12Device5<br/>device"]
        VideoDevice["ID3D12VideoDevice<br/>video_device"]
        DeviceRemovedFence["ID3D12Fence<br/>deviceRemovedFence"]
    end
    
    subgraph "Command Signatures"
        DispatchIndirect["ID3D12CommandSignature<br/>dispatchIndirectCommandSignature"]
        DrawIndirect["ID3D12CommandSignature<br/>drawInstancedIndirectCommandSignature"]
        DrawIndexedIndirect["ID3D12CommandSignature<br/>drawIndexedInstancedIndirectCommandSignature"]
        DispatchMeshIndirect["ID3D12CommandSignature<br/>dispatchMeshIndirectCommandSignature"]
    end
    
    subgraph "Descriptor Management"
        CBV_SRV_UAV["DescriptorHeapGPU<br/>descriptorheap_res"]
        Sampler["DescriptorHeapGPU<br/>descriptorheap_sam"]
        RTV["DescriptorAllocator<br/>descriptors_rtv"]
        DSV["DescriptorAllocator<br/>descriptors_dsv"]
        NullDescriptors["ID3D12DescriptorHeap<br/>nulldescriptorheap_cbv_srv_uav"]
    end
    
    subgraph "Memory Management"
        D3D12MAAllocator["D3D12MA::Allocator<br/>allocationhandler->allocator"]
        UMAPool["D3D12MA::Pool<br/>uma_pool"]
        AllocationHandler["AllocationHandler<br/>Resource lifetime management"]
    end
    
    subgraph "Pipeline Management"
        PipelinesGlobal["unordered_map<PipelineHash, ID3D12PipelineState*><br/>pipelines_global"]
    end
    
    IDXGIFactory --> ID3D12Device
    ID3D12Device --> VideoDevice
    ID3D12Device --> DeviceRemovedFence
    
    ID3D12Device --> DispatchIndirect
    ID3D12Device --> DrawIndirect
    ID3D12Device --> DrawIndexedIndirect
    ID3D12Device --> DispatchMeshIndirect
    
    ID3D12Device --> CBV_SRV_UAV
    ID3D12Device --> Sampler
    ID3D12Device --> RTV
    ID3D12Device --> DSV
    ID3D12Device --> NullDescriptors
    
    ID3D12Device --> D3D12MAAllocator
    D3D12MAAllocator --> UMAPool
    ID3D12Device --> AllocationHandler
    
    ID3D12Device --> PipelinesGlobal
```

#### Command Signatures

DX12 pre-creates command signatures [WickedEngine/wiGraphicsDevice_DX12.h:55-58]() for indirect drawing:

- `dispatchIndirectCommandSignature` - `ID3D12CommandSignature` for `DispatchIndirect()`
- `drawInstancedIndirectCommandSignature` - For `DrawInstancedIndirect()`
- `drawIndexedInstancedIndirectCommandSignature` - For `DrawIndexedInstancedIndirect()`
- `dispatchMeshIndirectCommandSignature` - For `DispatchMeshIndirect()`

#### Format and State Conversion

DX12 converter functions [WickedEngine/wiGraphicsDevice_DX12.cpp:63-869]() translate engine enums:

- `_ConvertFormat()` - `Format` → `DXGI_FORMAT` [WickedEngine/wiGraphicsDevice_DX12.cpp:516-654]()
- `_ConvertFormatToTypeless()` - `DXGI_FORMAT` → typeless variant [WickedEngine/wiGraphicsDevice_DX12.cpp:655-774]()
- `_ParseResourceState()` - `ResourceState` → `D3D12_RESOURCE_STATES` [WickedEngine/wiGraphicsDevice_DX12.cpp:85-135]()
- `_ConvertPrimitiveTopology()` - `PrimitiveTopology` → `D3D_PRIMITIVE_TOPOLOGY` [WickedEngine/wiGraphicsDevice_DX12.cpp:254-278]()
- `_ConvertShaderVisibility()` - `ShaderStage` → `D3D12_SHADER_VISIBILITY` [WickedEngine/wiGraphicsDevice_DX12.cpp:784-806]()

#### Null Descriptors

DX12 creates null descriptors [WickedEngine/wiGraphicsDevice_DX12.h:73-78]() for safety when resources are unbound:
- `nullCBV` - `D3D12_CPU_DESCRIPTOR_HANDLE` for null constant buffer
- `nullSRV` - For null shader resource view
- `nullUAV` - For null unordered access view
- `nullSAM` - For null sampler

**Sources:** [WickedEngine/wiGraphicsDevice_DX12.h:55-78](), [WickedEngine/wiGraphicsDevice_DX12.cpp:63-869]()

## Memory Management and Resource Allocation

Both implementations use sophisticated memory allocation strategies to optimize performance and memory usage:

```mermaid
graph TB
    subgraph "Allocation Strategy"
        AllocationHandler["AllocationHandler<br/>Shared allocation manager"]
        FrameAllocator["GPULinearAllocator<br/>Per-frame temp allocations"]
        CopyAllocator["CopyAllocator<br/>Staging buffer pool"]
    end
    
    subgraph "Resource Lifecycle"
        Creation["Resource Creation"]
        Usage["Active Usage"]
        DeferredDestroy["Deferred Destruction"]
        Cleanup["Frame-based Cleanup"]
    end
    
    subgraph "Memory Pools"
        DeviceLocal["Device Local Memory<br/>GPU-only resources"]
        Upload["Upload Memory<br/>CPU->GPU transfers"]
        Readback["Readback Memory<br/>GPU->CPU transfers"]
    end
    
    Creation --> AllocationHandler
    AllocationHandler --> DeviceLocal
    AllocationHandler --> Upload
    Usage --> FrameAllocator
    DeferredDestroy --> Cleanup
```

**Sources:** [WickedEngine/wiGraphicsDevice_Vulkan.h:582-716](), [WickedEngine/wiGraphicsDevice_DX12.h:478-617](), [WickedEngine/wiGraphicsDevice.h:268-322]()

### Frame-Based Resource Management

The abstraction implements a frame-based resource management system that safely handles resource cleanup:

- **Deferred Destruction**: Resources are not immediately destroyed but queued for later cleanup
- **Frame Tracking**: Uses frame counters to ensure resources are not destroyed while still in use by GPU
- **Linear Allocators**: Provides fast temporary allocations for per-frame data
- **Memory Budgeting**: Tracks memory usage and provides budget information to applications

**Sources:** [WickedEngine/wiGraphicsDevice.h:54-55](), [WickedEngine/wiGraphicsDevice_Vulkan.h:588-589](), [WickedEngine/wiGraphicsDevice_DX12.h:482-483]()

---

