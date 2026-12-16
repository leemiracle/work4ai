<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page Vulkan Backend · fetched 2026-11-12 -->

# Vulkan Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/imgui_impl_vulkan.cpp
- backends/imgui_impl_vulkan.h
- backends/vulkan/generate_spv.sh
- backends/vulkan/glsl_shader.frag
- backends/vulkan/glsl_shader.vert

</details>



The Vulkan renderer backend translates Dear ImGui draw data into Vulkan command buffers. It is designed to work alongside a platform backend (e.g., [GLFW Backend](#3.2.1), [SDL Backends](#3.2.2), [Win32 Backend](#3.2.3)) that handles windowing and input. For general backend architecture concepts, see [Backend Architecture](#3.1). For other renderer options, see [Renderer Backends](#3.3).

## Architecture Overview

The Vulkan backend operates as a pure renderer, consuming `ImDrawData` produced by the Dear ImGui core and generating Vulkan commands. It manages its own vertex/index buffers, textures, descriptors, and pipeline state.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        Platform["Platform Backend<br/>(GLFW/SDL/Win32)"]
    end
    
    subgraph "Dear ImGui Core"
        Context["ImGuiContext"]
        DrawData["ImDrawData"]
    end
    
    subgraph "Vulkan Backend Layer"
        InitInfo["ImGui_ImplVulkan_InitInfo"]
        BackendData["ImGui_ImplVulkan_Data"]
        RenderFunc["ImGui_ImplVulkan_RenderDrawData()"]
        TexMgmt["Texture Management"]
        BufMgmt["Buffer Management"]
    end
    
    subgraph "Vulkan Resources"
        Device["VkDevice"]
        Pipeline["VkPipeline"]
        DescPool["VkDescriptorPool"]
        Buffers["Vertex/Index Buffers"]
        Textures["VkImage + VkDescriptorSet"]
    end
    
    App --> Platform
    App --> Context
    Context --> DrawData
    DrawData --> RenderFunc
    
    InitInfo --> BackendData
    BackendData --> Pipeline
    BackendData --> DescPool
    BackendData --> Buffers
    
    RenderFunc --> Device
    RenderFunc --> Pipeline
    RenderFunc --> Buffers
    
    TexMgmt --> Textures
    BufMgmt --> Buffers
    
    Platform -.->|"Input Events"| Context
```

**Diagram: Vulkan Backend Architecture**

Sources: [backends/imgui_impl_vulkan.h:1-275](), [backends/imgui_impl_vulkan.cpp:1-104]()

## Key Data Structures

### ImGui_ImplVulkan_InitInfo

Initialization structure passed to `ImGui_ImplVulkan_Init()`. Must be zero-cleared before use.

| Field | Type | Description |
|-------|------|-------------|
| `ApiVersion` | `uint32_t` | Vulkan API version (e.g., `VK_API_VERSION_1_3`) |
| `Instance` | `VkInstance` | Vulkan instance |
| `PhysicalDevice` | `VkPhysicalDevice` | Physical device |
| `Device` | `VkDevice` | Logical device |
| `QueueFamily` | `uint32_t` | Graphics queue family index |
| `Queue` | `VkQueue` | Graphics queue |
| `DescriptorPool` | `VkDescriptorPool` | Optional: descriptor pool for textures |
| `DescriptorPoolSize` | `uint32_t` | Optional: auto-create descriptor pool if > 0 |
| `MinImageCount` | `uint32_t` | Minimum swapchain images (>= 2) |
| `ImageCount` | `uint32_t` | Actual swapchain images (>= MinImageCount) |
| `PipelineCache` | `VkPipelineCache` | Optional |
| `PipelineInfoMain` | `ImGui_ImplVulkan_PipelineInfo` | Pipeline configuration for main viewport |
| `UseDynamicRendering` | `bool` | Enable VK_KHR_dynamic_rendering |
| `Allocator` | `const VkAllocationCallbacks*` | Optional: allocation callbacks |
| `CheckVkResultFn` | `void (*)(VkResult)` | Optional: error handler |
| `CustomShaderVertCreateInfo` | `VkShaderModuleCreateInfo` | Optional: custom vertex shader |
| `CustomShaderFragCreateInfo` | `VkShaderModuleCreateInfo` | Optional: custom fragment shader |

Sources: [backends/imgui_impl_vulkan.h:102-137]()

### ImGui_ImplVulkan_Data

Internal backend state stored in `io.BackendRendererUserData`.

```mermaid
classDiagram
    class ImGui_ImplVulkan_Data {
        +ImGui_ImplVulkan_InitInfo VulkanInitInfo
        +VkDescriptorSetLayout DescriptorSetLayout
        +VkPipelineLayout PipelineLayout
        +VkPipeline Pipeline
        +VkShaderModule ShaderModuleVert
        +VkShaderModule ShaderModuleFrag
        +VkDescriptorPool DescriptorPool
        +VkSampler TexSamplerLinear
        +VkCommandPool TexCommandPool
        +VkCommandBuffer TexCommandBuffer
        +ImGui_ImplVulkan_WindowRenderBuffers MainWindowRenderBuffers
    }
    
    class ImGui_ImplVulkan_WindowRenderBuffers {
        +uint32_t Index
        +uint32_t Count
        +ImVector~FrameRenderBuffers~ FrameRenderBuffers
    }
    
    class ImGui_ImplVulkan_FrameRenderBuffers {
        +VkBuffer VertexBuffer
        +VkBuffer IndexBuffer
        +VkDeviceMemory VertexBufferMemory
        +VkDeviceMemory IndexBufferMemory
        +VkDeviceSize VertexBufferSize
        +VkDeviceSize IndexBufferSize
    }
    
    ImGui_ImplVulkan_Data --> ImGui_ImplVulkan_WindowRenderBuffers
    ImGui_ImplVulkan_WindowRenderBuffers --> ImGui_ImplVulkan_FrameRenderBuffers
```

**Diagram: Backend Data Structure Hierarchy**

Sources: [backends/imgui_impl_vulkan.cpp:265-293](), [backends/imgui_impl_vulkan.cpp:235-252]()

### ImGui_ImplVulkan_Texture

Internal texture representation created by `ImGui_ImplVulkan_UpdateTexture()`.

| Field | Type | Description |
|-------|------|-------------|
| `Memory` | `VkDeviceMemory` | Device memory for image |
| `Image` | `VkImage` | Vulkan image object |
| `ImageView` | `VkImageView` | Image view for sampling |
| `DescriptorSet` | `VkDescriptorSet` | Descriptor set for binding |

Sources: [backends/imgui_impl_vulkan.cpp:254-262]()

## Initialization and Lifecycle

### Initialization Sequence

```mermaid
sequenceDiagram
    participant App
    participant VkBackend as Vulkan Backend
    participant VkDevice as Vulkan Device
    participant Core as ImGui Core
    
    App->>Core: ImGui::CreateContext()
    App->>VkBackend: ImGui_ImplVulkan_Init(init_info)
    VkBackend->>Core: Set io.BackendRendererName
    VkBackend->>Core: Set io.BackendFlags
    VkBackend->>VkBackend: Store ImGui_ImplVulkan_InitInfo
    
    alt DescriptorPool provided or DescriptorPoolSize > 0
        VkBackend->>VkDevice: Create/Use DescriptorPool
    end
    
    alt Pipeline can be created
        VkBackend->>VkBackend: ImGui_ImplVulkan_CreateDeviceObjects()
        VkBackend->>VkDevice: Create DescriptorSetLayout
        VkBackend->>VkDevice: Create PipelineLayout
        VkBackend->>VkDevice: Create Shaders (default or custom)
        VkBackend->>VkDevice: Create VkPipeline
        VkBackend->>VkDevice: Create Sampler
    end
```

**Diagram: Initialization Sequence**

The initialization function performs the following:

1. **Validate Parameters**: Checks required fields in `ImGui_ImplVulkan_InitInfo`
2. **Store Configuration**: Deep-copies init info into backend data
3. **Set Backend Capabilities**:
   - `ImGuiBackendFlags_RendererHasVtxOffset` - Supports large meshes [backends/imgui_impl_vulkan.h:6]()
   - `ImGuiBackendFlags_RendererHasTextures` - Supports dynamic texture updates [backends/imgui_impl_vulkan.h:7]()
4. **Create Descriptor Pool**: If `DescriptorPoolSize > 0`, creates an internal pool [backends/imgui_impl_vulkan.cpp:902-934]()
5. **Create Pipeline**: Calls `ImGui_ImplVulkan_CreateDeviceObjects()` if RenderPass or dynamic rendering is configured [backends/imgui_impl_vulkan.cpp:990-993]()

Sources: [backends/imgui_impl_vulkan.cpp:883-1007](), [backends/imgui_impl_vulkan.cpp:1009-1019]()

### Device Object Creation

The `ImGui_ImplVulkan_CreateDeviceObjects()` function creates all Vulkan resources:

```mermaid
graph TB
    CreateDeviceObjects["ImGui_ImplVulkan_CreateDeviceObjects()"]
    
    CreateDeviceObjects --> CreateDescLayout["Create Descriptor Set Layout<br/>Binding 0: Sampler<br/>Binding 1: Sampled Image"]
    CreateDeviceObjects --> CreatePipelineLayout["Create Pipeline Layout<br/>Push Constants: 4 floats<br/>Descriptor Set: Layout above"]
    CreateDeviceObjects --> CreateSampler["Create Texture Sampler<br/>Linear filtering<br/>Clamp to edge"]
    CreateDeviceObjects --> LoadShaders["Load Shaders<br/>Default or Custom"]
    CreateDeviceObjects --> CreatePipeline["Create Graphics Pipeline<br/>Vertex shader<br/>Fragment shader<br/>Blend state<br/>Dynamic state"]
    CreateDeviceObjects --> CreateTexPool["Create Texture Command Pool<br/>For texture uploads"]
```

**Diagram: Device Object Creation Flow**

Sources: [backends/imgui_impl_vulkan.cpp:719-881]()

### Shader Code

The backend embeds default SPIR-V shaders compiled from GLSL:

**Vertex Shader** (lines 302-361): Transforms vertices using push constants containing MVP matrix, passes through UV and color.
[backends/vulkan/glsl_shader.vert:1-25]()

**Fragment Shader** (lines 366-402): Samples texture and multiplies by vertex color.
[backends/vulkan/glsl_shader.frag:1-15]()

Custom shaders can be provided via `CustomShaderVertCreateInfo` and `CustomShaderFragCreateInfo` fields in `ImGui_ImplVulkan_InitInfo`.
[backends/imgui_impl_vulkan.h:132-136]()

Sources: [backends/imgui_impl_vulkan.cpp:299-402](), [backends/vulkan/glsl_shader.frag:1-15](), [backends/vulkan/glsl_shader.vert:1-25]()

### Shutdown

```mermaid
sequenceDiagram
    participant App
    participant VkBackend as Vulkan Backend
    participant VkDevice as Vulkan Device
    
    App->>VkBackend: ImGui_ImplVulkan_Shutdown()
    VkBackend->>VkDevice: vkDeviceWaitIdle()
    VkBackend->>VkBackend: DestroyDeviceObjects()
    VkBackend->>VkDevice: Destroy Pipeline
    VkBackend->>VkDevice: Destroy PipelineLayout
    VkBackend->>VkDevice: Destroy DescriptorSetLayout
    VkBackend->>VkDevice: Destroy Shaders
    VkBackend->>VkDevice: Destroy Sampler
    VkBackend->>VkDevice: Destroy Command Pool
    VkBackend->>VkBackend: DestroyWindowRenderBuffers()
    VkBackend->>VkDevice: Destroy Vertex/Index Buffers
    
    opt If DescriptorPool was auto-created
        VkBackend->>VkDevice: Destroy DescriptorPool
    end
```

**Diagram: Shutdown Sequence**

Sources: [backends/imgui_impl_vulkan.cpp:1021-1059]()

## Frame Rendering

### Render Flow

The `ImGui_ImplVulkan_RenderDrawData()` function is the heart of the backend, called each frame after `ImGui::Render()`.

```mermaid
sequenceDiagram
    participant App
    participant RenderFunc as RenderDrawData()
    participant TexUpdate as UpdateTexture()
    participant BufferMgmt as Buffer Management
    participant VkCmdBuf as VkCommandBuffer
    
    App->>RenderFunc: ImGui_ImplVulkan_RenderDrawData(draw_data, cmd_buffer)
    
    rect rgb(240, 240, 240)
        Note over RenderFunc,TexUpdate: Texture Update Phase
        RenderFunc->>TexUpdate: Process draw_data->Textures
        loop For each texture with Status != OK
            TexUpdate->>TexUpdate: ImGui_ImplVulkan_UpdateTexture()
        end
    end
    
    rect rgb(240, 240, 240)
        Note over RenderFunc,BufferMgmt: Buffer Allocation Phase
        RenderFunc->>BufferMgmt: Check buffer sizes
        alt Buffers too small
            BufferMgmt->>BufferMgmt: CreateOrResizeBuffer()
        end
        
        RenderFunc->>BufferMgmt: vkMapMemory()
        RenderFunc->>BufferMgmt: Copy vertex/index data
        RenderFunc->>BufferMgmt: vkUnmapMemory()
    end
    
    rect rgb(240, 240, 240)
        Note over RenderFunc,VkCmdBuf: Command Recording Phase
        RenderFunc->>VkCmdBuf: vkCmdBindPipeline()
        RenderFunc->>VkCmdBuf: vkCmdBindVertexBuffers()
        RenderFunc->>VkCmdBuf: vkCmdBindIndexBuffer()
        RenderFunc->>VkCmdBuf: vkCmdSetViewport()
        RenderFunc->>VkCmdBuf: vkCmdPushConstants() [MVP matrix]
        
        loop For each ImDrawList
            loop For each ImDrawCmd
                alt UserCallback
                    RenderFunc->>RenderFunc: Execute callback
                else Regular draw
                    RenderFunc->>VkCmdBuf: vkCmdBindDescriptorSets() [texture]
                    RenderFunc->>VkCmdBuf: vkCmdSetScissor() [clip rect]
                    RenderFunc->>VkCmdBuf: vkCmdDrawIndexed()
                end
            end
        end
    end
```

**Diagram: Frame Rendering Flow**

Sources: [backends/imgui_impl_vulkan.cpp:523-698]()

### Render State Setup

The `ImGui_ImplVulkan_SetupRenderState()` function configures the pipeline state:

1. **Bind Pipeline**: Uses the main pipeline or custom pipeline passed to `RenderDrawData()` [backends/imgui_impl_vulkan.cpp:480-481]()
2. **Bind Vertex/Index Buffers**: From per-frame render buffers [backends/imgui_impl_vulkan.cpp:483-486]()
3. **Set Viewport**: Full framebuffer size [backends/imgui_impl_vulkan.cpp:488-494]()
4. **Push Constants**: 2D orthographic projection matrix (4 floats: scale.x, scale.y, translate.x, translate.y) [backends/imgui_impl_vulkan.cpp:496-519]()

Push constant layout:
```
struct {
    vec2 scale;      // 2.0f / DisplaySize
    vec2 translate;  // -1.0f - DisplayPos * scale
}
```

Sources: [backends/imgui_impl_vulkan.cpp:478-520]()

### Frame Buffering

The backend uses a circular buffer of frame resources indexed by `ImageCount`:

```mermaid
graph LR
    MainWindowRenderBuffers --> FrameRenderBuffers0["Frame 0<br/>VertexBuffer<br/>IndexBuffer"]
    MainWindowRenderBuffers --> FrameRenderBuffers1["Frame 1<br/>VertexBuffer<br/>IndexBuffer"]
    MainWindowRenderBuffers --> FrameRenderBuffers2["Frame 2<br/>VertexBuffer<br/>IndexBuffer"]
    MainWindowRenderBuffers --> FrameRenderBuffersN["Frame N<br/>VertexBuffer<br/>IndexBuffer"]
    
    Index["Current Index<br/>(wrb->Index + 1) % wrb->Count"]
    
    Index -.-> FrameRenderBuffers1
```

**Diagram: Frame Render Buffer Rotation**

This ensures that buffers are not reused until the GPU has finished with them.

Sources: [backends/imgui_impl_vulkan.cpp:543-554]()

## Texture Management

### Texture Lifecycle

The backend supports dynamic texture updates through the `ImGuiBackendFlags_RendererHasTextures` flag.
[backends/imgui_impl_vulkan.h:7]()

```mermaid
stateDiagram-v2
    [*] --> WantCreate: ImTextureData created
    WantCreate --> Creating: UpdateTexture() called
    Creating --> OK: Upload complete
    
    OK --> WantUpdate: Data changed
    WantUpdate --> Updating: UpdateTexture() called
    Updating --> OK: Upload complete
    
    OK --> WantDestroy: Texture released
    WantDestroy --> Destroying: UpdateTexture() called
    Destroying --> [*]: Resources freed
```

**Diagram: Texture State Machine**

Sources: [backends/imgui_impl_vulkan.cpp:1199-1302]()

### Texture Creation and Upload

The `ImGui_ImplVulkan_UpdateTexture()` function handles texture creation and updates:

```mermaid
graph TB
    UpdateTexture["ImGui_ImplVulkan_UpdateTexture(tex)"]
    
    UpdateTexture --> CheckStatus{tex->Status?}
    
    CheckStatus -->|WantCreate| CreatePath["Create Texture Path"]
    CheckStatus -->|WantUpdate| UpdatePath["Update Texture Path"]
    CheckStatus -->|WantDestroy| DestroyPath["Destroy Texture Path"]
    
    CreatePath --> AllocImage["Allocate VkImage<br/>VK_FORMAT_R8G8B8A8_UNORM"]
    AllocImage --> AllocMemory["Allocate VkDeviceMemory<br/>VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT"]
    AllocMemory --> CreateView["Create VkImageView"]
    CreateView --> AllocDescSet["Allocate VkDescriptorSet<br/>From DescriptorPool"]
    AllocDescSet --> UpdateDescSet["Update Descriptor Set<br/>Bind ImageView + Sampler"]
    UpdateDescSet --> UploadData["Upload pixel data"]
    
    UpdatePath --> UploadData
    
    UploadData --> MapBuffer["Map staging buffer"]
    MapBuffer --> CopyData["Copy pixel data"]
    CopyData --> UnmapBuffer["Unmap staging buffer"]
    UnmapBuffer --> TransitionLayout["Transition image layout"]
    TransitionLayout --> CopyBuffer["vkCmdCopyBufferToImage()"]
    CopyBuffer --> FinalTransition["Transition to SHADER_READ_ONLY"]
    FinalTransition --> SetOK["Set Status = OK"]
    
    DestroyPath --> FreeDescSet["Free VkDescriptorSet"]
    FreeDescSet --> DestroyView["Destroy VkImageView"]
    DestroyView --> DestroyImage["Destroy VkImage"]
    DestroyImage --> FreeMemory["Free VkDeviceMemory"]
    FreeMemory --> SetDestroyed["Set Status = Destroyed"]
```

**Diagram: Texture Update Flow**

The upload process uses a staging buffer and command buffer for GPU transfers. The backend maintains a persistent command pool and command buffer specifically for texture operations to avoid creating/destroying these resources frequently.
[backends/imgui_impl_vulkan.cpp:1209-1210]()

Sources: [backends/imgui_impl_vulkan.cpp:1199-1302]()

### User Texture Binding

Applications can register custom textures using `ImGui_ImplVulkan_AddTexture()`:

```cpp
VkDescriptorSet ImGui_ImplVulkan_AddTexture(
    VkImageView image_view, 
    VkImageLayout image_layout
);
```

This function:
1. Allocates a `VkDescriptorSet` from the backend's descriptor pool [backends/imgui_impl_vulkan.cpp:1316]()
2. Updates the descriptor set with the provided image view and the backend's default sampler [backends/imgui_impl_vulkan.cpp:1318-1324]()
3. Returns the descriptor set handle, which can be cast to `ImTextureID` for use in `ImGui::Image()`, etc. [backends/imgui_impl_vulkan.cpp:1326]()

The descriptor set remains valid until explicitly removed with `ImGui_ImplVulkan_RemoveTexture()`.
[backends/imgui_impl_vulkan.cpp:1333-1347]()

Sources: [backends/imgui_impl_vulkan.cpp:1304-1331](), [backends/imgui_impl_vulkan.cpp:1333-1347]()

## Pipeline Management

### Pipeline Creation

The `ImGui_ImplVulkan_CreateMainPipeline()` function creates the graphics pipeline:

```mermaid
graph TB
    CreatePipeline["ImGui_ImplVulkan_CreateMainPipeline(pipeline_info)"]
    
    CreatePipeline --> ValidateInfo{Validate<br/>PipelineInfo}
    ValidateInfo -->|RenderPass provided| TraditionalPath["Traditional Render Pass"]
    ValidateInfo -->|Dynamic Rendering| DynamicPath["Dynamic Rendering"]
    
    TraditionalPath --> PipelineCreate["VkGraphicsPipelineCreateInfo"]
    DynamicPath --> PipelineCreate
    
    PipelineCreate --> VertexInput["Vertex Input State<br/>Position: vec2<br/>UV: vec2<br/>Color: vec4"]
    PipelineCreate --> InputAssembly["Input Assembly<br/>TRIANGLE_LIST"]
    PipelineCreate --> Viewport["Viewport State<br/>Dynamic"]
    PipelineCreate --> Rasterization["Rasterization<br/>Fill, No culling"]
    PipelineCreate --> Multisample["Multisample State<br/>From MSAASamples"]
    PipelineCreate --> DepthStencil["Depth/Stencil State<br/>Disabled"]
    PipelineCreate --> ColorBlend["Color Blend State<br/>Alpha blending"]
    PipelineCreate --> DynamicState["Dynamic State<br/>Viewport, Scissor"]
    
    VertexInput --> CreateCall["vkCreateGraphicsPipelines()"]
    InputAssembly --> CreateCall
    Viewport --> CreateCall
    Rasterization --> CreateCall
    Multisample --> CreateCall
    DepthStencil --> CreateCall
    ColorBlend --> CreateCall
    DynamicState --> CreateCall
    
    CreateCall --> StorePipeline["Store in bd->Pipeline"]
```

**Diagram: Pipeline Creation Process**

The pipeline is configured for Dear ImGui's specific rendering requirements:

- **Vertex Format**: 2D position, UV coordinates, RGBA color (20 bytes per vertex) [backends/imgui_impl_vulkan.cpp:1139-1146]()
- **Topology**: Triangle list [backends/imgui_impl_vulkan.cpp:1148]()
- **Culling**: None (UI elements need back faces) [backends/imgui_impl_vulkan.cpp:1156]()
- **Blending**: Source alpha, one minus source alpha (preserves alpha in output) [backends/imgui_impl_vulkan.cpp:1168-1175]()
- **Dynamic State**: Viewport and scissor (set per draw call) [backends/imgui_impl_vulkan.cpp:1177-1180]()

Sources: [backends/imgui_impl_vulkan.cpp:1125-1197]()

### Custom Shaders

Custom shaders can be provided in `ImGui_ImplVulkan_InitInfo`:

```cpp
ImGui_ImplVulkan_InitInfo init_info = {};
// ... set other fields ...

// Provide custom vertex shader
VkShaderModuleCreateInfo vert_info = {};
vert_info.sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO;
vert_info.codeSize = my_vert_spirv_size;
vert_info.pCode = (uint32_t*)my_vert_spirv_data;
init_info.CustomShaderVertCreateInfo = vert_info;

// Provide custom fragment shader
VkShaderModuleCreateInfo frag_info = {};
frag_info.sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO;
frag_info.codeSize = my_frag_spirv_size;
frag_info.pCode = (uint32_t*)my_frag_spirv_data;
init_info.CustomShaderFragCreateInfo = frag_info;
```

Custom shaders must:
- Accept the same vertex input layout (position, UV, color) [backends/vulkan/glsl_shader.vert:2-4]()
- Use the same push constant layout (4 floats) [backends/vulkan/glsl_shader.vert:6-9]()
- Sample from binding (set=0, binding=0) for the texture and (set=1, binding=0) for the sampler [backends/vulkan/glsl_shader.frag:4-5]()

Sources: [backends/imgui_impl_vulkan.h:132-136](), [backends/imgui_impl_vulkan.cpp:769-786](), [backends/vulkan/glsl_shader.frag:4-5](), [backends/vulkan/glsl_shader.vert:2-9]()

### Dynamic Rendering Support

When using VK_KHR_dynamic_rendering (Vulkan 1.3+), set:

```cpp
init_info.UseDynamicRendering = true;
init_info.PipelineInfoMain.PipelineRenderingCreateInfo.sType = VK_STRUCTURE_TYPE_PIPELINE_RENDERING_CREATE_INFO_KHR;
init_info.PipelineInfoMain.PipelineRenderingCreateInfo.colorAttachmentCount = 1;
init_info.PipelineInfoMain.PipelineRenderingCreateInfo.pColorAttachmentFormats = &color_format;
```

The backend loads the appropriate function pointers (`vkCmdBeginRenderingKHR` or `vkCmdBeginRendering`) based on the API version.
[backends/imgui_impl_vulkan.cpp:228-231]()

Sources: [backends/imgui_impl_vulkan.h:89-92](), [backends/imgui_impl_vulkan.cpp:228-231]()

## Descriptor Management

### Descriptor Pool Requirements

The backend requires a descriptor pool with:
- Type: `VK_DESCRIPTOR_TYPE_SAMPLED_IMAGE` and `VK_DESCRIPTOR_TYPE_SAMPLER`
- Minimum count: `IMGUI_IMPL_VULKAN_MINIMUM_SAMPLED_IMAGE_POOL_SIZE` (8) for sampled images and `IMGUI_IMPL_VULKAN_MINIMUM_SAMPLER_POOL_SIZE` (2) for samplers.
- Additional count: One per `ImGui_ImplVulkan_AddTexture()` call
- Flag: `VK_DESCRIPTOR_POOL_CREATE_FREE_DESCRIPTOR_SET_BIT` (for RemoveTexture support)

```cpp
VkDescriptorPoolSize pool_sizes[] = {
    { VK_DESCRIPTOR_TYPE_SAMPLED_IMAGE, 1000 },
    { VK_DESCRIPTOR_TYPE_SAMPLER, 1000 }
};

VkDescriptorPoolCreateInfo pool_info = {};
pool_info.sType = VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO;
pool_info.flags = VK_DESCRIPTOR_POOL_CREATE_FREE_DESCRIPTOR_SET_BIT;
pool_info.maxSets = 1000;
pool_info.poolSizeCount = IM_ARRAYSIZE(pool_sizes);
pool_info.pPoolSizes = pool_sizes;
vkCreateDescriptorPool(device, &pool_info, nullptr, &descriptor_pool);

init_info.DescriptorPool = descriptor_pool;
```

Alternatively, set `DescriptorPoolSize` to have the backend create a pool automatically:

```cpp
init_info.DescriptorPoolSize = 1000;  // Backend creates pool internally
```

Sources: [backends/imgui_impl_vulkan.h:81-82](), [backends/imgui_impl_vulkan.cpp:902-934]()

### Descriptor Set Layout

The backend creates a single descriptor set layout with two bindings:

| Binding | Type | Stage | Description |
|---------|------|-------|-------------|
| 0 | `VK_DESCRIPTOR_TYPE_SAMPLED_IMAGE` | Fragment | Texture image |
| 1 | `VK_DESCRIPTOR_TYPE_SAMPLER` | Fragment | Texture sampler |

This layout allows flexible texture binding while using a shared sampler.

Sources: [backends/imgui_impl_vulkan.cpp:729-745]()

## Helper Functions (ImGui_ImplVulkanH_*)

The backend provides helper functions prefixed with `ImGui_ImplVulkanH_*` used by example applications. These are **not required** for integration and are primarily for demonstration purposes.

### Window Management Helpers

```mermaid
graph TB
    CreateWindow["ImGui_ImplVulkanH_CreateOrResizeWindow()"]
    
    CreateWindow --> SelectFormat["ImGui_ImplVulkanH_SelectSurfaceFormat()"]
    CreateWindow --> SelectPresent["ImGui_ImplVulkanH_SelectPresentMode()"]
    CreateWindow --> CreateSwapchain["ImGui_ImplVulkanH_CreateWindowSwapChain()"]
    CreateWindow --> CreateCmdBufs["ImGui_ImplVulkanH_CreateWindowCommandBuffers()"]
    
    CreateSwapchain --> GetImages["vkGetSwapchainImagesKHR()"]
    CreateSwapchain --> CreateViews["Create VkImageView for each image"]
    CreateSwapchain --> CreateFramebuffers["Create VkFramebuffer for each image"]
    
    CreateCmdBufs --> CreatePool["Create VkCommandPool"]
    CreateCmdBufs --> AllocCmdBufs["Allocate VkCommandBuffer per frame"]
    CreateCmdBufs --> CreateFences["Create VkFence per frame"]
    CreateCmdBufs --> CreateSemaphores["Create VkSemaphore per frame"]
```

**Diagram: Window Helper Functions**

Key helper functions:

- `ImGui_ImplVulkanH_CreateOrResizeWindow()` - Creates or resizes swapchain and associated resources [backends/imgui_impl_vulkan.cpp:1475-1554]()
- `ImGui_ImplVulkanH_DestroyWindow()` - Destroys window resources (but not VkSurfaceKHR, which is caller's responsibility) [backends/imgui_impl_vulkan.cpp:1556-1585]()
- `ImGui_ImplVulkanH_SelectPhysicalDevice()` - Selects first suitable GPU [backends/imgui_impl_vulkan.cpp:1600-1620]()
- `ImGui_ImplVulkanH_SelectQueueFamilyIndex()` - Finds graphics queue family [backends/imgui_impl_vulkan.cpp:1622-1637]()
- `ImGui_ImplVulkanH_GetMinImageCountFromPresentMode()` - Gets minimum images for present mode [backends/imgui_impl_vulkan.cpp:1639-1650]()

Sources: [backends/imgui_impl_vulkan.cpp:1475-1554](), [backends/imgui_impl_vulkan.cpp:1556-1585](), [backends/imgui_impl_vulkan.cpp:1600-1620](), [backends/imgui_impl_vulkan.cpp:1622-1637](), [backends/imgui_impl_vulkan.cpp:1639-1650]()

### ImGui_ImplVulkanH_Window Structure

```cpp
struct ImGui_ImplVulkanH_Window {
    // Input (set by user)
    bool                    UseDynamicRendering;
    VkSurfaceKHR            Surface;
    VkSurfaceFormatKHR      SurfaceFormat;
    VkPresentModeKHR        PresentMode;
    VkAttachmentDescription AttachmentDesc;
    VkClearValue            ClearValue;
    
    // Internal
    int                     Width, Height;
    VkSwapchainKHR          Swapchain;
    VkRenderPass            RenderPass;
    VkPipeline              Pipeline;
    uint32_t                FrameIndex;
    uint32_t                ImageCount;
    uint32_t                SemaphoreCount;
    uint32_t                SemaphoreIndex;
    ImVector<ImGui_ImplVulkanH_Frame> Frames;
    ImVector<ImGui_ImplVulkanH_FrameSemaphores> FrameSemaphores;
};
```

This structure encapsulates all per-window Vulkan resources for multi-window support.

Sources: [backends/imgui_impl_vulkan.h:228-268]()

## Integration Example

A minimal integration (without platform backend for brevity):

```cpp
// 1. Create Vulkan resources
VkInstance instance;
VkPhysicalDevice physical_device;
VkDevice device;
uint32_t queue_family;
VkQueue queue;
VkDescriptorPool descriptor_pool;
// ... create these using standard Vulkan API ...

// 2. Initialize Dear ImGui
IMGUI_CHECKVERSION();
ImGui::CreateContext();
ImGuiIO& io = ImGui::GetIO();

// 3. Initialize Vulkan backend
ImGui_ImplVulkan_InitInfo init_info = {};
init_info.Instance = instance;
init_info.PhysicalDevice = physical_device;
init_info.Device = device;
init_info.QueueFamily = queue_family;
init_info.Queue = queue;
init_info.DescriptorPool = descriptor_pool;  // or set DescriptorPoolSize
init_info.MinImageCount = 2;
init_info.ImageCount = swapchain_image_count;
init_info.PipelineInfoMain.RenderPass = render_pass;  // traditional
init_info.CheckVkResultFn = check_vk_result;

if (!ImGui_ImplVulkan_Init(&init_info)) {
    // Handle error
}

// 4. Main loop
while (!quit) {
    // Begin frame
    ImGui_ImplVulkan_NewFrame();
    ImGui_ImplPlatform_NewFrame();  // Platform backend
    ImGui::NewFrame();
    
    // Build UI
    ImGui::ShowDemoWindow();
    
    // Render
    ImGui::Render();
    
    // Begin render pass...
    VkCommandBuffer cmd_buffer = /* current command buffer */;
    ImGui_ImplVulkan_RenderDrawData(ImGui::GetDrawData(), cmd_buffer);
    // End render pass...
    
    // Present...
}

// 5. Cleanup
vkDeviceWaitIdle(device);
ImGui_ImplVulkan_Shutdown();
ImGui_ImplPlatform_Shutdown();
ImGui::DestroyContext();
```

For complete examples, see:
- [SDL Examples](#5.3) - SDL2 + Vulkan
- [SDL Examples](#5.3) - SDL3 + Vulkan  
- [GLFW Examples](#5.2) - GLFW + Vulkan
- [Win32 Examples](#5.4) - Win32 + Vulkan

Sources: [examples/example_sdl2_vulkan/main.cpp:1-386](), [examples/example_sdl3_vulkan/main.cpp:1-386](), [examples/example_win32_vulkan/main.cpp:1-422]()

## Advanced Topics

### Custom Function Loading

For custom Vulkan loaders (e.g., when using Volk):

```cpp
// Define before including header
#define IMGUI_IMPL_VULKAN_USE_VOLK
#define IMGUI_IMPL_VULKAN_VOLK_FILENAME    <volk.h> // Or your specific path

// Or manually load functions
ImGui_ImplVulkan_LoadFunctions(api_version, 
    [](const char* function_name, void* user_data) {
        return vkGetInstanceProcAddr((VkInstance)user_data, function_name);
    }, 
    (void*)instance);
```

Sources: [backends/imgui_impl_vulkan.h:44-51](), [backends/imgui_impl_vulkan.cpp:1061-1123]()

### Render State Access

During draw callbacks, render state is available through `platform_io.Renderer_RenderState`:

```cpp
void MyDrawCallback(const ImDrawList* parent_list, const ImDrawCmd* cmd) {
    ImGuiPlatformIO& platform_io = ImGui::GetPlatformIO();
    ImGui_ImplVulkan_RenderState* state = 
        (ImGui_ImplVulkan_RenderState*)platform_io.Renderer_RenderState;
    
    // Access: state->CommandBuffer, state->Pipeline, state->PipelineLayout
    vkCmdDraw(state->CommandBuffer, /* ... */);
}
```

Sources: [backends/imgui_impl_vulkan.h:167-172](), [backends/imgui_impl_vulkan.cpp:596-601]()

### Memory Alignment

The backend handles Vulkan's `nonCoherentAtomSize` alignment requirement for mapped memory and `BufferMemoryAlignment` for buffer creation. These are automatically determined from device properties.
[backends/imgui_impl_vulkan.cpp:268-269](), [backends/imgui_impl_vulkan.cpp:439-442]()

Sources: [backends/imgui_impl_vulkan.cpp:268-269](), [backends/imgui_impl_vulkan.cpp:439-442]()

### Pipeline Cache

The `PipelineCache` field in `ImGui_ImplVulkan_InitInfo` can be used to accelerate pipeline creation across application runs.
[backends/imgui_impl_vulkan.h:114]()

Sources: [backends/imgui_impl_vulkan.h:114]()

---

