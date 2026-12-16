<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page SDL Renderer and SDL_GPU · fetched 2026-11-12 -->

# SDL Renderer and SDL_GPU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/imgui_impl_sdlgpu3.cpp
- backends/imgui_impl_sdlgpu3.h
- backends/imgui_impl_sdlgpu3_shaders.h
- backends/imgui_impl_sdlrenderer2.cpp
- backends/imgui_impl_sdlrenderer2.h
- backends/imgui_impl_sdlrenderer3.cpp
- backends/imgui_impl_sdlrenderer3.h
- backends/sdlgpu3/build_instructions.txt
- backends/sdlgpu3/shader.frag
- backends/sdlgpu3/shader.vert
- backends/vulkan/build_instructions.txt
- examples/example_sdl3_sdlgpu3/Makefile
- examples/example_sdl3_sdlgpu3/build_win64.bat
- examples/example_sdl3_sdlgpu3/example_sdl3_sdlgpu3.vcxproj.filters

</details>



This page documents three SDL-based renderer backends that translate Dear ImGui draw commands (`ImDrawData`) into SDL graphics API calls:

1. **SDL_Renderer2** ([backends/imgui_impl_sdlrenderer2.cpp]()) - Simple 2D rendering API for SDL2
2. **SDL_Renderer3** ([backends/imgui_impl_sdlrenderer3.cpp]()) - Updated 2D rendering API for SDL3
3. **SDL_GPU** ([backends/imgui_impl_sdlgpu3.cpp](), [backends/imgui_impl_sdlgpu3.h]()) - Modern unified graphics API for SDL3 (abstracts Vulkan/DirectX 12/Metal)

This page primarily focuses on the **SDL_GPU backend** as it represents the most advanced and feature-complete option. SDL_Renderer2 and SDL_Renderer3 are simpler alternatives suitable for basic 2D rendering needs. All three backends must be paired with their corresponding platform backends (see page [SDL Backends](#3.2.2) for SDL platform backends).

**Key distinction for SDL_GPU**: Unlike other renderer backends, SDL_GPU requires a two-stage rendering workflow where `ImGui_ImplSDLGPU3_PrepareDrawData()` must be called before beginning a render pass, followed by `ImGui_ImplSDLGPU3_RenderDrawData()` inside the render pass. This is due to SDL_GPU's constraint that copy operations cannot occur during active render passes.

For general renderer backend concepts, see [Renderer Backends](#3.3). For example applications:
- SDL_Renderer2: [examples/example_sdl2_sdlrenderer2/main.cpp]()
- SDL_Renderer3: [examples/example_sdl3_sdlrenderer3/main.cpp]()
- SDL_GPU: [examples/example_sdl3_sdlgpu3/main.cpp]()

---

## Backend Comparison

The following table summarizes the key differences between the three SDL renderer backends:

| Feature | SDL_Renderer2 | SDL_Renderer3 | SDL_GPU |
|---------|---------------|---------------|---------|
| **SDL Version** | SDL 2.x | SDL 3.x | SDL 3.x |
| **API Style** | Simple 2D rendering | Enhanced 2D rendering | Modern 3D-capable graphics |
| **Underlying APIs** | Various (Direct3D 9/11, OpenGL, etc.) | Enhanced backend support | Vulkan, DirectX 12, Metal |
| **Rendering Model** | Single-stage (immediate) | Single-stage (immediate) | Two-stage (prepare + render) |
| **Shader Control** | Limited | Limited | Full (pre-compiled multi-format) |
| **Texture Updates** | Supported | Supported | Supported (via copy passes) |
| **Large Meshes (64k+ vertices)** | Yes (VtxOffset) | Yes (VtxOffset) | Yes (VtxOffset) |
| **Custom Render State** | Limited | Exposed via RenderState | Exposed via RenderState |
| **Performance** | Good for 2D | Good for 2D | Optimized for modern GPUs |
| **Complexity** | Low | Low | Moderate |
| **Best For** | Simple SDL2 projects | Simple SDL3 projects | Modern graphics, high performance |

### When to Use Each Backend

**Use SDL_Renderer2** when:
- Working with an existing SDL2 codebase
- Need simple 2D rendering without modern graphics features
- Want minimal integration complexity
- Target platforms include older systems

**Use SDL_Renderer3** when:
- Migrating to SDL3 from SDL2
- Need simple 2D rendering with SDL3's enhanced features
- Want minimal integration complexity with SDL3
- Don't require advanced graphics control

**Use SDL_GPU** when:
- Building a new SDL3 project with modern requirements
- Need maximum performance on modern GPUs
- Want access to advanced graphics features (custom pipelines, compute shaders)
- Require fine-grained control over GPU resources
- Target platforms support Vulkan, DirectX 12, or Metal

Sources: [backends/imgui_impl_sdlgpu3.h:1-8](), [backends/imgui_impl_sdlgpu3.cpp:1-36]()

---

## SDL_Renderer2 and SDL_Renderer3 Overview

The SDL_Renderer2 and SDL_Renderer3 backends provide traditional immediate-mode rendering for Dear ImGui. These backends are simpler than SDL_GPU and follow the standard renderer backend pattern:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SDL as "SDL_Renderer"
    participant Backend as "imgui_impl_sdlrendererX"
    participant ImGui as "Dear ImGui Core"
    
    Note over App,ImGui: Initialization
    App->>Backend: ImGui_ImplSDLRendererX_Init(renderer)
    Backend->>SDL: Create textures, query capabilities
    
    Note over App,ImGui: Frame Loop
    App->>Backend: ImGui_ImplSDLRendererX_NewFrame()
    App->>ImGui: ImGui::NewFrame() + UI code
    App->>ImGui: ImGui::Render()
    
    App->>Backend: ImGui_ImplSDLRendererX_RenderDrawData(draw_data, renderer)
    Backend->>SDL: SDL_RenderGeometry() for each draw command
    Backend->>SDL: Set texture, viewport, scissor
    
    App->>SDL: SDL_RenderPresent()
```

**Key characteristics:**
- **Single-stage rendering**: No separate prepare/upload step required
- **Immediate texture updates**: Textures updated during `RenderDrawData()` call
- **Simple API**: Standard `Init()`, `Shutdown()`, `NewFrame()`, `RenderDrawData()` pattern
- **SDL_RenderGeometry()**: Uses SDL's geometry rendering API for efficient vertex submission
- **Render State Exposure**: Both `SDL_Renderer2` and `SDL_Renderer3` expose selected render state via `ImGui_ImplSDLRenderer2_RenderState` and `ImGui_ImplSDLRenderer3_RenderState` respectively, accessible through `ImGui::GetPlatformIO().Renderer_RenderState`. [backends/imgui_impl_sdlrenderer2.h:47-55](), [backends/imgui_impl_sdlrenderer3.h:49-55]()

These backends are suitable for applications that prioritize simplicity over advanced graphics features. For detailed examples, see the example applications listed above.

Sources: [backends/imgui_impl_sdlrenderer2.cpp:1-122](), [backends/imgui_impl_sdlrenderer3.cpp:1-127]()

---

## SDL_GPU Backend (Detailed)

The remainder of this page provides detailed documentation for the SDL_GPU backend, which represents SDL3's modern unified graphics API.

---

### Architecture Overview

The SDL_GPU backend acts as the renderer layer in Dear ImGui's backend sandwich architecture, sitting between the ImGui core and SDL_GPU's hardware abstraction layer.

### Component Structure

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code<br/>(main.cpp)"]
    end
    
    subgraph "Dear ImGui Core"
        Core["ImGui::Render()"]
        DrawData["ImDrawData<br/>(draw lists + commands)"]
    end
    
    subgraph "SDL_GPU Backend<br/>(imgui_impl_sdlgpu3)"
        BackendData["ImGui_ImplSDLGPU3_Data<br/>(backend state)"]
        InitInfo["ImGui_ImplSDLGPU3_InitInfo<br/>(configuration)"]
        FrameData["ImGui_ImplSDLGPU3_FrameData<br/>(vertex/index buffers)"]
        PrepareFunc["ImGui_ImplSDLGPU3_PrepareDrawData()<br/>(upload stage)"]
        RenderFunc["ImGui_ImplSDLGPU3_RenderDrawData()<br/>(draw stage)"]
        ShaderData["imgui_impl_sdlgpu3_shaders.h<br/>(compiled shaders)"]
    end
    
    subgraph "SDL_GPU API"
        Device["SDL_GPUDevice"]
        CommandBuffer["SDL_GPUCommandBuffer"]
        CopyPass["SDL_GPUCopyPass<br/>(buffer uploads)"]
        RenderPass["SDL_GPURenderPass<br/>(draw commands)"]
        Pipeline["SDL_GPUGraphicsPipeline"]
    end
    
    subgraph "Graphics Drivers"
        Vulkan["Vulkan Driver<br/>(SPIRV shaders)"]
        DX12["DirectX 12 Driver<br/>(DXBC shaders)"]
        Metal["Metal Driver<br/>(MSL/Metallib shaders)"]
    end
    
    App --> Core
    Core --> DrawData
    DrawData --> PrepareFunc
    DrawData --> RenderFunc
    
    BackendData --> FrameData
    BackendData --> Pipeline
    BackendData --> ShaderData
    InitInfo --> BackendData
    
    PrepareFunc --> CommandBuffer
    CommandBuffer --> CopyPass
    CopyPass --> FrameData
    
    RenderFunc --> RenderPass
    RenderPass --> Pipeline
    Pipeline --> ShaderData
    
    Device --> CommandBuffer
    Device --> Pipeline
    
    Device -.-> Vulkan
    Device -.-> DX12
    Device -.-> Metal
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:43-70](), [backends/imgui_impl_sdlgpu3.h:29-62]()

---

### Initialization and Configuration

### Initialization Structure

The backend is initialized via `ImGui_ImplSDLGPU3_Init()` which accepts an `ImGui_ImplSDLGPU3_InitInfo` structure:

| Field | Type | Purpose |
|-------|------|---------|
| `Device` | `SDL_GPUDevice*` | The SDL_GPU device handle (required) |
| `ColorTargetFormat` | `SDL_GPUTextureFormat` | Format of render target (e.g., from swapchain) |
| `MSAASamples` | `SDL_GPUSampleCount` | Multisample count (used only for multi-viewport mode) |
| `SwapchainComposition` | `SDL_GPUSwapchainComposition` | SDR/HDR composition (multi-viewport only) |
| `PresentMode` | `SDL_GPUPresentMode` | VSync/immediate presentation (multi-viewport only) |

Sources: [backends/imgui_impl_sdlgpu3.h:31-39]()

### Backend Data Structure

```mermaid
graph LR
    subgraph "ImGui_ImplSDLGPU3_Data"
        InitInfo["InitInfo<br/>(configuration)"]
        RenderState["RenderState<br/>(ImGui_ImplSDLGPU3_RenderState*)"]
        CurrentSampler["CurrentSampler<br/>(SDL_GPUSampler*)"]
        VertexShader["VertexShader<br/>(SDL_GPUShader*)"]
        FragmentShader["FragmentShader<br/>(SDL_GPUShader*)"]
        Pipeline["Pipeline<br/>(SDL_GPUGraphicsPipeline*)"]
        TexSamplerLinear["TexSamplerLinear<br/>(SDL_GPUSampler*)"]
        TexSamplerNearest["TexSamplerNearest<br/>(SDL_GPUSampler*)"]
        TexTransfer["TexTransferBuffer<br/>(for texture uploads)"]
        MainFrame["MainWindowFrameData<br/>(ImGui_ImplSDLGPU3_FrameData)"]
    end
    
    subgraph "ImGui_ImplSDLGPU3_FrameData"
        VtxBuf["VertexBuffer<br/>(SDL_GPUBuffer*)"]
        VtxTrans["VertexTransferBuffer<br/>(SDL_GPUTransferBuffer*)"]
        VtxSize["VertexBufferSize<br/>(uint32_t)"]
        IdxBuf["IndexBuffer<br/>(SDL_GPUBuffer*)"]
        IdxTrans["IndexTransferBuffer<br/>(SDL_GPUTransferBuffer*)"]
        IdxSize["IndexBufferSize<br/>(uint32_t)"]
    end
    
    MainFrame --> VtxBuf
    MainFrame --> VtxTrans
    MainFrame --> IdxBuf
    MainFrame --> IdxTrans
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:46-80]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Init as ImGui_ImplSDLGPU3_Init
    participant DeviceObj as CreateDeviceObjects
    participant Shaders as CreateShaders
    participant Pipeline as CreateGraphicsPipeline
    
    App->>Init: ImGui_ImplSDLGPU3_InitInfo
    Init->>Init: Create ImGui_ImplSDLGPU3_Data
    Init->>Init: Set backend flags<br/>(HasVtxOffset, HasTextures)
    Init->>Init: Store InitInfo
    Note over Init: Backend initialized<br/>(resources created on first frame)
    
    App->>DeviceObj: First NewFrame() triggers
    DeviceObj->>Shaders: Create vertex/fragment shaders
    Shaders->>Shaders: Detect driver<br/>(vulkan/direct3d12/metal)
    Shaders->>Shaders: Load appropriate shader format<br/>(SPIRV/DXBC/MSL/Metallib)
    DeviceObj->>DeviceObj: Create linear and nearest samplers
    DeviceObj->>Pipeline: Create graphics pipeline
    Pipeline->>Pipeline: Configure vertex layout<br/>(pos, uv, color)
    Pipeline->>Pipeline: Configure blend state<br/>(alpha blending)
    Pipeline->>Pipeline: Configure rasterizer<br/>(no culling, fill mode)
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:636-654](), [backends/imgui_impl_sdlgpu3.cpp:572-600](), [backends/imgui_impl_sdlgpu3.cpp:411-487](), [backends/imgui_impl_sdlgpu3.cpp:489-570]()

---

### Shader System

The backend includes pre-compiled shaders in multiple formats to support different SDL_GPU drivers. Shader source and compilation instructions are in [backends/sdlgpu3/]().

### Multi-Platform Shader Architecture

```mermaid
graph TB
    subgraph "Shader Source"
        VertGLSL["shader.vert<br/>(GLSL #version 450)"]
        FragGLSL["shader.frag<br/>(GLSL #version 450)"]
    end
    
    subgraph "Compilation Tools"
        GLSLC["glslc<br/>(GLSL to SPIRV)"]
        Shadercross["SDL_shadercross<br/>(SPIRV to other formats)"]
        MetalTools["xcrun metal<br/>(MSL to Metallib)"]
    end
    
    subgraph "Compiled Shader Data<br/>(imgui_impl_sdlgpu3_shaders.h)"
        SPIRV["spirv_vertex[1732]<br/>spirv_fragment[844]"]
        DXBC["dxbc_vertex[1064]<br/>dxbc_fragment[744]"]
        MSL["msl_vertex<br/>msl_fragment"]
        Metallib["metallib_vertex[3892]<br/>metallib_fragment[3787]"]
    end
    
    subgraph "Runtime Selection<br/>(ImGui_ImplSDLGPU3_CreateShaders)"
        DriverDetect["SDL_GetGPUDeviceDriver()"]
        VulkanPath["driver == 'vulkan'<br/>Use SPIRV"]
        DX12Path["driver == 'direct3d12'<br/>Use DXBC"]
        MetalPath["driver == 'metal'<br/>Use MSL or Metallib"]
    end
    
    VertGLSL --> GLSLC
    FragGLSL --> GLSLC
    GLSLC --> SPIRV
    
    SPIRV --> Shadercross
    Shadercross --> DXBC
    Shadercross --> MSL
    MSL --> MetalTools
    MetalTools --> Metallib
    
    DriverDetect --> VulkanPath
    DriverDetect --> DX12Path
    DriverDetect --> MetalPath
    
    VulkanPath --> SPIRV
    DX12Path --> DXBC
    MetalPath --> MSL
    MetalPath --> Metallib
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:411-487](), [backends/imgui_impl_sdlgpu3_shaders.h:1-65](), [backends/sdlgpu3/build_instructions.txt]()

### Shader Input/Output Specification

**Vertex Shader Inputs:**
- `layout(location = 0) in vec2 aPos` - Vertex position
- `layout(location = 1) in vec2 aUV` - Texture coordinates
- `layout(location = 2) in vec4 aColor` - Vertex color

**Vertex Shader Uniform Buffer (set=1, binding=0):**
```cpp
struct UBO {
    vec2 uScale;      // Scale for screen space transform
    vec2 uTranslate;  // Translation for screen space transform
};
```

**Fragment Shader:**
- `layout(set=2, binding=0) uniform sampler2D sTexture` - Texture sampler binding
- Outputs final color by multiplying interpolated vertex color with sampled texture

Sources: [backends/sdlgpu3/shader.vert:1-24](), [backends/sdlgpu3/shader.frag:1-15]()

### Driver-Specific Shader Loading

The backend runtime-detects the active GPU driver and loads the appropriate shader format:

```mermaid
graph TD
    Init["ImGui_ImplSDLGPU3_CreateShaders()"]
    GetDriver["SDL_GetGPUDeviceDriver(device)"]
    
    Init --> GetDriver
    
    GetDriver -->|"'vulkan'"| Vulkan["Load SPIRV bytecode<br/>spirv_vertex, spirv_fragment<br/>SDL_GPU_SHADERFORMAT_SPIRV"]
    GetDriver -->|"'direct3d12'"| DX12["Load DXBC bytecode<br/>dxbc_vertex, dxbc_fragment<br/>SDL_GPU_SHADERFORMAT_DXBC"]
    GetDriver -->|"metal on macOS"| MetalCheck["SDL_GetGPUShaderFormats()"]
    
    MetalCheck -->|"SDL_GPU_SHADERFORMAT_METALLIB"| Metallib["Load Metallib bytecode<br/>metallib_vertex, metallib_fragment<br/>macOS 14+, iOS"]
    MetalCheck -->|"SDL_GPU_SHADERFORMAT_MSL"| MSL["Load MSL source<br/>msl_vertex, msl_fragment<br/>macOS 10.14+"]
    
    Vulkan --> CreateShaders["SDL_CreateGPUShader()"]
    DX12 --> CreateShaders
    Metallib --> CreateShaders
    MSL --> CreateShaders
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:435-486]()

---

### Buffer Management

The backend manages GPU buffers through a resize-on-demand strategy using paired device buffers and transfer buffers.

### Buffer Lifecycle

```mermaid
sequenceDiagram
    participant PrepareDrawData
    participant FrameData as ImGui_ImplSDLGPU3_FrameData
    participant CreateResize as CreateOrResizeBuffers
    participant Device as SDL_GPUDevice
    participant Transfer as SDL_GPUTransferBuffer
    participant GPUBuf as SDL_GPUBuffer
    
    PrepareDrawData->>PrepareDrawData: Calculate required sizes<br/>(TotalVtxCount * sizeof(ImDrawVert))
    PrepareDrawData->>FrameData: Check VertexBufferSize
    
    alt Buffer too small or null
        PrepareDrawData->>CreateResize: CreateOrResizeBuffers()
        CreateResize->>Device: SDL_WaitForGPUIdle()
        CreateResize->>Device: SDL_ReleaseGPUBuffer(old buffer)
        CreateResize->>Device: SDL_ReleaseGPUTransferBuffer(old transfer)
        CreateResize->>Device: SDL_CreateGPUBuffer(new_size)
        CreateResize->>Device: SDL_CreateGPUTransferBuffer(new_size)
        CreateResize->>FrameData: Update buffer pointers
    end
    
    PrepareDrawData->>Transfer: SDL_MapGPUTransferBuffer(cycle=true)
    PrepareDrawData->>PrepareDrawData: memcpy vertex/index data
    PrepareDrawData->>Transfer: SDL_UnmapGPUTransferBuffer()
    PrepareDrawData->>PrepareDrawData: Begin SDL_GPUCopyPass
    PrepareDrawData->>GPUBuf: SDL_UploadToGPUBuffer()
    PrepareDrawData->>PrepareDrawData: End SDL_GPUCopyPass
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:175-214](), [backends/imgui_impl_sdlgpu3.cpp:128-151]()

### Buffer Structures

**ImGui_ImplSDLGPU3_FrameData** manages per-frame buffer resources:

| Field | Type | Purpose |
|-------|------|---------|
| `VertexBuffer` | `SDL_GPUBuffer*` | Device-side vertex buffer (GPU_BUFFERUSAGE_VERTEX) |
| `VertexTransferBuffer` | `SDL_GPUTransferBuffer*` | CPU-mapped staging buffer for vertex uploads |
| `VertexBufferSize` | `uint32_t` | Current capacity in bytes |
| `IndexBuffer` | `SDL_GPUBuffer*` | Device-side index buffer (GPU_BUFFERUSAGE_INDEX) |
| `IndexTransferBuffer` | `SDL_GPUTransferBuffer*` | CPU-mapped staging buffer for index uploads |
| `IndexBufferSize` | `uint32_t` | Current capacity in bytes |

Sources: [backends/imgui_impl_sdlgpu3.cpp:46-59]()

---

### Two-Stage Rendering Workflow

The SDL_GPU backend's defining characteristic is its mandatory two-stage rendering process, which separates buffer uploads from draw command submission.

### Why Two Stages?

SDL_GPU enforces a strict constraint: **copy operations (buffer/texture uploads) cannot occur during active render or compute passes**. Since Dear ImGui generates all vertex/index data at render time, this data must be uploaded via copy passes before beginning the render pass that draws the UI.

### Workflow Diagram

```mermaid
sequenceDiagram
    participant App as Application
    participant ImGui as Dear ImGui Core
    participant Prepare as ImGui_ImplSDLGPU3_PrepareDrawData
    participant Render as ImGui_ImplSDLGPU3_RenderDrawData
    participant SDL as SDL_GPU API
    
    App->>ImGui: ImGui::Render()
    ImGui->>ImGui: Generate ImDrawData
    ImGui-->>App: draw_data
    
    App->>SDL: SDL_AcquireGPUCommandBuffer()
    SDL-->>App: command_buffer
    
    Note over App,SDL: Stage 1: Upload (Copy Pass)
    App->>Prepare: PrepareDrawData(draw_data, command_buffer)
    Prepare->>Prepare: Check/resize vertex buffer
    Prepare->>Prepare: Check/resize index buffer
    Prepare->>Prepare: SDL_MapGPUTransferBuffer()
    Prepare->>Prepare: Copy all draw list data
    Prepare->>Prepare: SDL_UnmapGPUTransferBuffer()
    Prepare->>SDL: SDL_BeginGPUCopyPass()
    Prepare->>SDL: SDL_UploadToGPUBuffer(vertex)
    Prepare->>SDL: SDL_UploadToGPUBuffer(index)
    Prepare->>SDL: SDL_EndGPUCopyPass()
    Prepare->>Prepare: Process texture updates
    
    Note over App,SDL: Stage 2: Draw (Render Pass)
    App->>SDL: SDL_BeginGPURenderPass()
    SDL-->>App: render_pass
    App->>Render: RenderDrawData(draw_data, command_buffer, render_pass)
    Render->>SDL: SDL_BindGPUGraphicsPipeline()
    Render->>SDL: SDL_BindGPUVertexBuffers()
    Render->>SDL: SDL_BindGPUIndexBuffer()
    Render->>SDL: SDL_SetGPUViewport()
    Render->>SDL: SDL_PushGPUVertexUniformData(scale/translate)
    loop For each ImDrawCmd
        Render->>SDL: SDL_SetGPUScissor(clip_rect)
        Render->>SDL: SDL_BindGPUFragmentSamplers(texture)
        Render->>SDL: SDL_DrawGPUIndexedPrimitives()
    end
    App->>SDL: SDL_EndGPURenderPass()
    App->>SDL: SDL_SubmitGPUCommandBuffer()
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:156-215](), [backends/imgui_impl_sdlgpu3.cpp:217-306](), [examples/example_sdl3_sdlgpu3/main.cpp:186-214]()

### PrepareDrawData Function

`ImGui_ImplSDLGPU3_PrepareDrawData(ImDrawData* draw_data, SDL_GPUCommandBuffer* command_buffer)` performs:

1. **Buffer allocation/resizing**: Checks if vertex/index buffers need reallocation based on `draw_data->TotalVtxCount` and `draw_data->TotalIdxCount`
2. **Data staging**: Maps transfer buffers, copies all vertex/index data from draw lists via `memcpy`
3. **GPU upload**: Creates a `SDL_GPUCopyPass` and issues `SDL_UploadToGPUBuffer()` calls
4. **Texture updates**: Processes dynamic texture updates for font atlas (see Texture Management section)

**Critical requirement**: This function must be called **before** `SDL_BeginGPURenderPass()`.

Sources: [backends/imgui_impl_sdlgpu3.cpp:156-215]()

### RenderDrawData Function

`ImGui_ImplSDLGPU3_RenderDrawData(ImDrawData* draw_data, SDL_GPUCommandBuffer* command_buffer, SDL_GPURenderPass* render_pass, SDL_GPUGraphicsPipeline* pipeline = nullptr)` performs:

1. **Setup render state**: Binds pipeline, vertex/index buffers, sets viewport
2. **Push constants**: Uploads screen-space transform matrix (scale/translate) via `SDL_PushGPUVertexUniformData()`
3. **Draw loop**: Iterates all `ImDrawCmd` in all `ImDrawList`:
   - Sets scissor rectangle for clipping
   - Binds texture sampler
   - Issues indexed draw call via `SDL_DrawGPUIndexedPrimitives()`
4. **Handle callbacks**: Supports `ImDrawCallback_ResetRenderState` and custom user callbacks

**Critical requirement**: This function must be called **inside** an active `SDL_GPURenderPass`.

Sources: [backends/imgui_impl_sdlgpu3.cpp:217-306]()

---

### Texture Management

The backend implements Dear ImGui's `ImGuiBackendFlags_RendererHasTextures` capability, enabling dynamic texture updates for the font atlas and other textures.

### Texture Update Flow

```mermaid
graph TB
    UpdateReq["Texture Update Request<br/>(ImTextureData)"]
    CheckStatus["Check tex->Status"]
    
    UpdateReq --> CheckStatus
    
    CheckStatus -->|"ImTextureStatus_WantCreate"| Create["Create new SDL_GPUTexture"]
    CheckStatus -->|"ImTextureStatus_WantUpdates"| Update["Update existing texture"]
    CheckStatus -->|"ImTextureStatus_WantDestroy"| Destroy["Destroy SDL_GPUTexture"]
    CheckStatus -->|"ImTextureStatus_OK"| Skip["Skip (nothing to do)"]
    
    Create --> AllocTex["SDL_CreateGPUTexture()<br/>(R8G8B8A8_UNORM, TEXTUREUSAGE_SAMPLER)"]
    AllocTex --> SetTexID["tex->SetTexID((ImTextureID)gpu_texture)"]
    SetTexID --> PrepareUpload
    
    Update --> PrepareUpload
    
    PrepareUpload["Prepare upload region<br/>(UpdateRect or full texture)"]
    PrepareUpload --> AllocTransfer["Allocate/reuse TexTransferBuffer"]
    AllocTransfer --> MapTransfer["SDL_MapGPUTransferBuffer()"]
    MapTransfer --> CopyPixels["memcpy pixel data"]
    CopyPixels --> UnmapTransfer["SDL_UnmapGPUTransferBuffer()"]
    UnmapTransfer --> BeginCopy["SDL_BeginGPUCopyPass()"]
    BeginCopy --> UploadTex["SDL_UploadToGPUTexture()"]
    UploadTex --> EndCopy["SDL_EndGPUCopyPass()"]
    EndCopy --> SetOK["tex->SetStatus(ImTextureStatus_OK)"]
    
    Destroy --> ReleaseTex["SDL_ReleaseGPUTexture()"]
    ReleaseTex --> ClearID["tex->SetTexID(ImTextureID_Invalid)"]
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:319-409](), [backends/imgui_impl_sdlgpu3.cpp:308-317]()

### ImTextureData Integration

The backend processes texture updates in `ImGui_ImplSDLGPU3_PrepareDrawData()` by iterating the `draw_data->Textures` array:

```cpp
// From imgui_impl_sdlgpu3.cpp:164-169
if (draw_data->Textures != nullptr)
    for (ImTextureData* tex : *draw_data->Textures)
        if (tex->Status != ImTextureStatus_OK)
            ImGui_ImplSDLGPU3_UpdateTexture(tex);
```

This allows the font atlas system to dynamically load/update glyphs. For font system details, see [Font Atlas and Management](#4.1).

### Texture Identifier Format

**Breaking change in v1.92.2 (2025/08/08)**: `ImTextureID` changed from `SDL_GPUTextureSamplerBinding*` to `SDL_GPUTexture*` for simpler user management. The backend internally manages sampler binding during rendering.

Sources: [backends/imgui_impl_sdlgpu3.cpp:5](), [backends/imgui_impl_sdlgpu3.cpp:286-288]()

---

### Render State and Custom Drawing

#### ImGui_ImplSDLGPU3_RenderState

During rendering, the backend exposes render state through `ImGui_ImplSDLGPU3_RenderState`, accessible via `ImGui::GetPlatformIO().Renderer_RenderState`:

| Field | Type | Purpose |
|-------|------|---------|
| `Device` | `SDL_GPUDevice*` | Active GPU device handle |
| `SamplerLinear` | `SDL_GPUSampler*` | Bilinear filtering sampler |
| `SamplerNearest` | `SDL_GPUSampler*` | Nearest/point filtering sampler |
| `SamplerCurrent` | `SDL_GPUSampler*` | Current sampler (may be modified by callbacks) |

This structure enables custom draw callbacks to:
- Access the GPU device for custom operations
- Change the active sampler (e.g., for nearest-neighbor filtering)
- Query render state

Sources: [backends/imgui_impl_sdlgpu3.h:57-62](), [backends/imgui_impl_sdlgpu3.cpp:236-242]()

### Custom Draw Callbacks

The backend supports custom draw callbacks registered via `ImDrawList::AddCallback()`:

```mermaid
sequenceDiagram
    participant Loop as RenderDrawData Loop
    participant Callback as User Callback
    participant Reset as ResetRenderState
    participant SDL as SDL_GPU
    
    Loop->>Loop: Iterate ImDrawCmd
    
    alt pcmd->UserCallback != nullptr
        alt Callback == ImDrawCallback_ResetRenderState
            Loop->>Reset: ImGui_ImplSDLGPU3_SetupRenderState()
            Reset->>SDL: Re-bind pipeline
            Reset->>SDL: Re-bind buffers
            Reset->>SDL: Re-set viewport
            Reset->>SDL: Re-push uniforms
        else Custom callback
            Loop->>Callback: pcmd->UserCallback(draw_list, pcmd)
            Note over Callback: User code can:<br/>- Bind custom pipeline<br/>- Draw custom geometry<br/>- Access Renderer_RenderState
        end
    else Regular draw command
        Loop->>SDL: Set scissor
        Loop->>SDL: Bind texture sampler
        Loop->>SDL: DrawGPUIndexedPrimitives()
    end
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:254-260]()

---

### Graphics Pipeline Configuration

The backend creates a fixed graphics pipeline during `ImGui_ImplSDLGPU3_CreateDeviceObjects()`.

### Pipeline State Specification

```mermaid
graph TB
    subgraph "Vertex Input State"
        VtxBuffer["Vertex Buffer Binding<br/>slot=0, stride=sizeof(ImDrawVert)"]
        VtxAttrib0["Attribute 0: pos<br/>(FLOAT2, offset=0)"]
        VtxAttrib1["Attribute 1: uv<br/>(FLOAT2, offset=8)"]
        VtxAttrib2["Attribute 2: col<br/>(UBYTE4_NORM, offset=16)"]
    end
    
    subgraph "Rasterizer State"
        FillMode["fill_mode = FILL"]
        CullMode["cull_mode = NONE"]
        FrontFace["front_face = CCW"]
        DepthBias["enable_depth_bias = false"]
        DepthClip["enable_depth_clip = false"]
    end
    
    subgraph "Blend State"
        EnableBlend["enable_blend = true"]
        SrcColor["src_color = SRC_ALPHA"]
        DstColor["dst_color = ONE_MINUS_SRC_ALPHA"]
        ColorOp["color_blend_op = ADD"]
        SrcAlpha["src_alpha = ONE"]
        DstAlpha["dst_alpha = ONE_MINUS_SRC_ALPHA"]
        AlphaOp["alpha_blend_op = ADD"]
        WriteMask["color_write_mask = RGBA"]
    end
    
    subgraph "Depth/Stencil State"
        DepthTest["enable_depth_test = false"]
        DepthWrite["enable_depth_write = false"]
        StencilTest["enable_stencil_test = false"]
    end
    
    subgraph "Multisample State"
        MSAA["sample_count = InitInfo.MSAASamples"]
        Mask["enable_mask = false"]
    end
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:495-566]()

### Render Target Configuration

The pipeline's color target format is specified in `ImGui_ImplSDLGPU3_InitInfo::ColorTargetFormat`. For swapchain rendering, query this via:

```cpp
init_info.ColorTargetFormat = SDL_GetGPUSwapchainTextureFormat(gpu_device, window);
```

The backend does not use depth/stencil targets.

Sources: [backends/imgui_impl_sdlgpu3.cpp:549-556](), [examples/example_sdl3_sdlgpu3/main.cpp:85]()

---

### Integration Example

The [examples/example_sdl3_sdlgpu3/main.cpp]() demonstrates proper integration:

### Initialization

```mermaid
sequenceDiagram
    participant Main as main()
    participant SDL as SDL3
    participant ImGui as ImGui Context
    participant Platform as imgui_impl_sdl3
    participant Renderer as imgui_impl_sdlgpu3
    
    Main->>SDL: SDL_Init(VIDEO | GAMEPAD)
    Main->>SDL: SDL_CreateWindow()
    Main->>SDL: SDL_CreateGPUDevice()<br/>(SPIRV | DXIL | MSL | METALLIB)
    Main->>SDL: SDL_ClaimWindowForGPUDevice()
    Main->>SDL: SDL_SetGPUSwapchainParameters()
    
    Main->>ImGui: ImGui::CreateContext()
    Main->>ImGui: Configure io.ConfigFlags
    Main->>ImGui: ImGui::StyleColorsDark()
    Main->>ImGui: Scale style for DPI
    
    Main->>Platform: ImGui_ImplSDL3_InitForSDLGPU(window)
    Main->>Renderer: ImGui_ImplSDLGPU3_Init(&init_info)
    Note over Renderer: init_info.Device = gpu_device<br/>init_info.ColorTargetFormat = swapchain format<br/>init_info.MSAASamples = 1
```

Sources: [examples/example_sdl3_sdlgpu3/main.cpp:31-89]()

### Frame Loop

```mermaid
sequenceDiagram
    participant Main as main()
    participant SDL as SDL3
    participant Platform as imgui_impl_sdl3
    participant Renderer as imgui_impl_sdlgpu3
    participant ImGui as Dear ImGui
    
    Note over Main: Poll Events
    Main->>SDL: SDL_PollEvent(&event)
    Main->>Platform: ImGui_ImplSDL3_ProcessEvent(&event)
    
    Note over Main: Build UI
    Main->>Renderer: ImGui_ImplSDLGPU3_NewFrame()
    Main->>Platform: ImGui_ImplSDL3_NewFrame()
    Main->>ImGui: ImGui::NewFrame()
    Main->>ImGui: ImGui::ShowDemoWindow()
    Main->>ImGui: Custom UI code (Begin/End/Widgets)
    Main->>ImGui: ImGui::Render()
    ImGui-->>Main: draw_data = ImGui::GetDrawData()
    
    Note over Main: Acquire Swapchain
    Main->>SDL: SDL_AcquireGPUCommandBuffer()
    Main->>SDL: SDL_WaitAndAcquireGPUSwapchainTexture()
    
    Note over Main: Stage 1: PrepareDrawData (MANDATORY)
    Main->>Renderer: ImGui_ImplSDLGPU3_PrepareDrawData(draw_data, cmd)
    Note over Renderer: Uploads vertex/index buffers<br/>via GPU copy pass
    
    Note over Main: Stage 2: Render Pass
    Main->>SDL: SDL_BeginGPURenderPass()
    Main->>Renderer: ImGui_ImplSDLGPU3_RenderDrawData(draw_data, cmd, pass)
    Note over Renderer: Issues draw commands
    Main->>SDL: SDL_EndGPURenderPass()
    
    Note over Main: Submit
    Main->>SDL: SDL_SubmitGPUCommandBuffer()
```

Sources: [examples/example_sdl3_sdlgpu3/main.cpp:114-215]()

### Shutdown

```mermaid
sequenceDiagram
    participant Main as main()
    participant SDL as SDL3
    participant Platform as imgui_impl_sdl3
    participant Renderer as imgui_impl_sdlgpu3
    participant ImGui as ImGui Context
    
    Main->>SDL: SDL_WaitForGPUIdle(gpu_device)
    Main->>Platform: ImGui_ImplSDL3_Shutdown()
    Main->>Renderer: ImGui_ImplSDLGPU3_Shutdown()
    Note over Renderer: Destroys:<br/>- Pipeline<br/>- Shaders<br/>- Sampler<br/>- Buffers<br/>- Textures
    Main->>ImGui: ImGui::DestroyContext()
    
    Main->>SDL: SDL_ReleaseWindowForGPUDevice()
    Main->>SDL: SDL_DestroyGPUDevice()
    Main->>SDL: SDL_DestroyWindow()
    Main->>SDL: SDL_Quit()
```

Sources: [examples/example_sdl3_sdlgpu3/main.cpp:217-230](), [backends/imgui_impl_sdlgpu3.cpp:657-671]()

---

### API Reference

### Core Functions

| Function | Purpose |
|----------|---------|
| `ImGui_ImplSDLGPU3_Init(ImGui_ImplSDLGPU3_InitInfo*)` | Initialize backend with device and configuration |
| `ImGui_ImplSDLGPU3_Shutdown()` | Cleanup all GPU resources |
| `ImGui_ImplSDLGPU3_NewFrame()` | Begin new frame (ensures device objects exist) |
| `ImGui_ImplSDLGPU3_PrepareDrawData(ImDrawData*, SDL_GPUCommandBuffer*)` | **MANDATORY**: Upload vertex/index buffers via copy pass |
| `ImGui_ImplSDLGPU3_RenderDrawData(ImDrawData*, SDL_GPUCommandBuffer*, SDL_GPURenderPass*, SDL_GPUGraphicsPipeline*)` | Issue draw commands inside render pass |

### Device Object Management

| Function | Purpose |
|----------|---------|
| `ImGui_ImplSDLGPU3_CreateDeviceObjects()` | (Re)create shaders, pipeline, sampler |
| `ImGui_ImplSDLGPU3_DestroyDeviceObjects()` | Destroy all device objects (for device reset) |

### Texture Management

| Function | Purpose |
|----------|---------|
| `ImGui_ImplSDLGPU3_UpdateTexture(ImTextureData*)` | Upload/update texture (called by PrepareDrawData) |

Sources: [backends/imgui_impl_sdlgpu3.h:41-52]()

---

### Platform Compatibility

The SDL_GPU backend works on:

- **Windows**: DirectX 12 driver (DXBC shaders)
- **Linux**: Vulkan driver (SPIRV shaders)
- **macOS**: Metal driver (Metallib for macOS 14+, MSL source for macOS 10.14+)
- **iOS**: Metal driver (Metallib shaders)

SDL_GPU handles driver selection automatically. The backend detects the active driver at runtime and loads appropriate shader bytecode.

Sources: [backends/imgui_impl_sdlgpu3.cpp:435-481]()

---

### Common Issues

### Forgetting PrepareDrawData

**Symptom**: Nothing renders, or validation errors about accessing unmapped buffers.

**Cause**: `ImGui_ImplSDLGPU3_PrepareDrawData()` was not called before the render pass.

**Solution**: Always call `PrepareDrawData()` after acquiring the command buffer but before `SDL_BeginGPURenderPass()`:

```cpp
SDL_GPUCommandBuffer* cmd = SDL_AcquireGPUCommandBuffer(device);
ImGui_ImplSDLGPU3_PrepareDrawData(draw_data, cmd);  // <- MANDATORY
SDL_GPURenderPass* pass = SDL_BeginGPURenderPass(cmd, ...);
ImGui_ImplSDLGPU3_RenderDrawData(draw_data, cmd, pass);
```

Sources: [backends/imgui_impl_sdlgpu3.cpp:21-22](), [examples/example_sdl3_sdlgpu3/main.cpp:10-12]()

### Wrong ColorTargetFormat

**Symptom**: Rendering artifacts, incorrect colors, or crashes.

**Cause**: `InitInfo.ColorTargetFormat` doesn't match the actual render target format.

**Solution**: Query swapchain format: `SDL_GetGPUSwapchainTextureFormat(device, window)`

Sources: [examples/example_sdl3_sdlgpu3/main.cpp:85]()

### ImTextureID Breaking Change

**Symptom**: Crashes when using custom textures after upgrading to v1.92.2+.

**Cause**: `ImTextureID` type changed from `SDL_GPUTextureSamplerBinding*` to `SDL_GPUTexture*`.

**Solution**: Update texture binding code to pass `SDL_GPUTexture*` directly. If custom sampler needed, modify `ImGui_ImplSDLGPU3_RenderState::SamplerCurrent` in a draw callback.

Sources: [backends/imgui_impl_sdlgpu3.cpp:28]()

---

