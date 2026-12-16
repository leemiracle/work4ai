<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page WebGPU Backend · fetched 2026-11-12 -->

# WebGPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/imgui_impl_wgpu.cpp
- backends/imgui_impl_wgpu.h

</details>



## Purpose and Scope

This document describes the WebGPU renderer backend implementation (`imgui_impl_wgpu.cpp/h`), which translates Dear ImGui draw commands into WebGPU API calls for both native applications and web browsers via Emscripten. The backend handles vertex/index buffer management, texture uploads, WGSL shader compilation, and render state setup using the modern WebGPU graphics API.

**Important**: WebGPU has two major native implementations (Dawn and wgpu-native) with slightly different APIs. The backend requires defining either `IMGUI_IMPL_WEBGPU_BACKEND_DAWN` or `IMGUI_IMPL_WEBGPU_BACKEND_WGPU` to handle these differences. For Emscripten builds, the backend automatically selects the appropriate variant based on the Emscripten version.

For platform-specific window/input handling, see [Platform Backends](#3.2). For general backend architecture patterns, see [Backend Architecture](#3.1). For web-specific integration details, see [Web and Emscripten](#5.5).

## Initialization and Configuration

### ImGui_ImplWGPU_InitInfo Structure

The `ImGui_ImplWGPU_InitInfo` structure configures the backend during initialization:

| Field | Type | Description |
|-------|------|-------------|
| `Device` | `WGPUDevice` | WebGPU device handle |
| `NumFramesInFlight` | `int` | Number of frames buffered (default: 3) |
| `RenderTargetFormat` | `WGPUTextureFormat` | Swapchain color format |
| `DepthStencilFormat` | `WGPUTextureFormat` | Depth buffer format (or `Undefined`) |
| `PipelineMultisampleState` | `WGPUMultisampleState` | MSAA configuration |

**Sources**: [backends/imgui_impl_wgpu.h:48-63]()

### API Differences

The backend handles variant-specific differences internally through conditional compilation:

**Diagram: Backend Variant Handling**

```mermaid
graph TB
    subgraph "Compile-Time Variants"
        Macros["Backend Selection Macros"]
        Dawn["IMGUI_IMPL_WEBGPU_BACKEND_DAWN"]
        WGPU["IMGUI_IMPL_WEBGPU_BACKEND_WGPU"]
        EmDawn["IMGUI_IMPL_WEBGPU_BACKEND_WGPU_EMSCRIPTEN<br/>(Emscripten with WGPU backend)"]
    end
    
    subgraph "String API Differences"
        DawnStr["Dawn/Modern:<br/>WGPUStringView {ptr, length}<br/>code = {ptr, WGPU_STRLEN}"]
        WGPUStr["WGPU-Emscripten:<br/>const char*<br/>code = ptr"]
    end
    
    subgraph "Shader Descriptor Differences"
        DawnShader["Dawn/Modern:<br/>WGPUShaderSourceWGSL<br/>sType = WGPUSType_ShaderSourceWGSL"]
        WGPUShader["WGPU-Emscripten:<br/>WGPUShaderModuleWGSLDescriptor<br/>sType = WGPUSType_ShaderModuleWGSLDescriptor"]
    end
    
    subgraph "Buffer Descriptor Differences"
        DawnLabel["Dawn/Modern:<br/>label = {str, WGPU_STRLEN}"]
        WGPULabel["WGPU-Emscripten:<br/>label = str"]
    end
    
    Macros --> Dawn
    Macros --> WGPU
    WGPU --> EmDawn
    
    Dawn --> DawnStr
    Dawn --> DawnShader
    Dawn --> DawnLabel
    
    EmDawn --> WGPUStr
    EmDawn --> WGPUShader
    EmDawn --> WGPULabel
```

Key differences handled by the backend:

| Aspect | Dawn/wgpu-native | WGPU-Emscripten |
|--------|------------------|-----------------|
| String representation | `WGPUStringView {ptr, length}` | `const char*` |
| String macro | `WGPU_STRLEN` | Not used |
| Shader descriptor type | `WGPUShaderSourceWGSL` | `WGPUShaderModuleWGSLDescriptor` |
| Shader descriptor sType | `WGPUSType_ShaderSourceWGSL` | `WGPUSType_ShaderModuleWGSLDescriptor` |
| Buffer labels | Structured with length | Simple string |

The backend uses `#if !defined(IMGUI_IMPL_WEBGPU_BACKEND_WGPU_EMSCRIPTEN)` to conditionally compile the appropriate API calls.

**Sources**: [backends/imgui_impl_wgpu.cpp:58-72](), [backends/imgui_impl_wgpu.cpp:260-286](), [backends/imgui_impl_wgpu.cpp:400-411](), [backends/imgui_impl_wgpu.cpp:428-439]()

## Backend Variants: Dawn vs WGPU

WebGPU has two major native implementations with slightly different APIs. The backend supports both via compile-time macros:

| Macro | Implementation | Usage |
|-------|----------------|-------|
| `IMGUI_IMPL_WEBGPU_BACKEND_DAWN` | Google's Dawn | Native apps, Emscripten 4.0.10+ (with `--use-port=emdawnwebgpu`) |
| `IMGUI_IMPL_WEBGPU_BACKEND_WGPU` | wgpu-native | Native apps, Emscripten < 4.0.10 (with `-sUSE_WEBGPU=1`) |

### Initialization Flow

**Diagram: Initialization Sequence**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "ImGui_ImplWGPU_Init()"
    participant Device as "ImGui_ImplWGPU_CreateDeviceObjects()"
    participant WGPU as "WebGPU API"
    
    App->>Init: "Call with ImGui_ImplWGPU_InitInfo*"
    Init->>Init: "IM_NEW(ImGui_ImplWGPU_Data)()"
    Init->>Init: "Copy init_info to bd->initInfo"
    Init->>Init: "Store wgpuDevice, defaultQueue"
    Init->>Init: "io.BackendRendererUserData = bd"
    Init->>Init: "io.BackendRendererName = 'imgui_impl_wgpu'"
    Init->>Init: "io.BackendFlags |= RendererHasVtxOffset"
    Init->>Init: "io.BackendFlags |= RendererHasTextures"
    
    Init->>Device: "ImGui_ImplWGPU_CreateDeviceObjects()"
    
    Device->>Device: "ImGui_ImplWGPU_CreateShaderModule(__shader_vert_wgsl)"
    Device->>Device: "ImGui_ImplWGPU_CreateShaderModule(__shader_frag_wgsl)"
    
    Device->>WGPU: "wgpuDeviceCreateBindGroupLayout() for Group 0"
    Device->>WGPU: "wgpuDeviceCreateBindGroupLayout() for Group 1 (image)"
    Device->>WGPU: "wgpuDeviceCreatePipelineLayout()"
    
    Device->>WGPU: "wgpuDeviceCreateRenderPipeline()"
    Note over Device,WGPU: "Configure vertex layout, blend state,<br/>multisample, depth/stencil"
    
    Device->>WGPU: "wgpuDeviceCreateSampler() - Linear + Clamp"
    Device->>WGPU: "wgpuDeviceCreateBuffer() - Uniforms (68 bytes)"
    Device->>WGPU: "wgpuDeviceCreateBindGroup() - CommonBindGroup"
    
    Device->>Device: "Allocate FrameResources[NumFramesInFlight]"
    Device->>Device: "Initialize ImageBindGroups storage"
    
    Device-->>Init: "return true"
    Init-->>App: "Backend Ready"
```

The backend sets two capability flags during initialization:
- `ImGuiBackendFlags_RendererHasVtxOffset` - supports large meshes (64k+ vertices) even with 16-bit indices
- `ImGuiBackendFlags_RendererHasTextures` - supports dynamic texture updates for font atlas

**Sources**: [backends/imgui_impl_wgpu.cpp:810-854](), [backends/imgui_impl_wgpu.cpp:651-742](), [backends/imgui_impl_wgpu.h:75-76]()

**Diagram: Backend Data Structures and Flow**

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        Platform["Platform Backend<br/>(imgui_impl_glfw/sdl)"]
    end
    
    subgraph "Dear ImGui Core"
        ImGuiCore["ImGuiContext"]
        DrawData["ImDrawData<br/>(CmdLists, Textures)"]
    end
    
    subgraph "WebGPU Backend<br/>imgui_impl_wgpu.cpp"
        InitInfo["ImGui_ImplWGPU_InitInfo<br/>{Device, NumFramesInFlight,<br/>RenderTargetFormat, etc}"]
        BackendData["ImGui_ImplWGPU_Data<br/>(stored in io.BackendRendererUserData)"]
        RenderResources["RenderResources<br/>{Sampler, Uniforms,<br/>CommonBindGroup,<br/>ImageBindGroupLayout}"]
        FrameResources["FrameResources[numFramesInFlight]<br/>{VertexBuffer, IndexBuffer,<br/>VertexBufferHost, IndexBufferHost}"]
        Shaders["WGSL Shaders<br/>__shader_vert_wgsl<br/>__shader_frag_wgsl"]
        Pipeline["pipelineState<br/>(WGPURenderPipeline)"]
    end
    
    subgraph "WebGPU API"
        Device["wgpuDevice<br/>(WGPUDevice)"]
        Queue["defaultQueue<br/>(WGPUQueue)"]
        PassEncoder["WGPURenderPassEncoder<br/>(provided by app)"]
    end
    
    App -->|"ImGui_ImplWGPU_Init()"| InitInfo
    App -->|"Render Loop"| ImGuiCore
    Platform -->|"Input Events"| ImGuiCore
    ImGuiCore -->|"ImGui::Render()"| DrawData
    
    InitInfo -->|"ImGui_ImplWGPU_CreateDeviceObjects()"| BackendData
    BackendData -->|"Contains"| RenderResources
    BackendData -->|"Contains"| FrameResources
    BackendData -->|"Contains"| Shaders
    BackendData -->|"Contains"| Pipeline
    
    DrawData -->|"ImGui_ImplWGPU_RenderDrawData()"| BackendData
    BackendData -->|"wgpuQueueWriteBuffer()"| Queue
    BackendData -->|"wgpuRenderPassEncoderSetPipeline()"| PassEncoder
    BackendData -->|"wgpuRenderPassEncoderDrawIndexed()"| PassEncoder
    
    Device -->|"wgpuDeviceCreateRenderPipeline()"| Pipeline
    Device -->|"wgpuDeviceCreateBuffer()"| FrameResources
```

**Sources**: [backends/imgui_impl_wgpu.cpp:110-123](), [backends/imgui_impl_wgpu.h:58-72](), [backends/imgui_impl_wgpu.cpp:85-92](), [backends/imgui_impl_wgpu.cpp:94-102]()

## Architecture Overview

The WebGPU backend sits between Dear ImGui's core rendering abstraction (`ImDrawData`) and the WebGPU graphics API, managing the translation of high-level draw commands into GPU operations.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        Platform["Platform Backend<br/>(GLFW/SDL/etc)"]
    end
    
    subgraph "Dear ImGui Core"
        ImGuiCore["ImGui Context"]
        DrawData["ImDrawData<br/>(Draw Commands)"]
    end
    
    subgraph "WebGPU Backend<br/>imgui_impl_wgpu.cpp"
        InitInfo["ImGui_ImplWGPU_InitInfo"]
        BackendData["ImGui_ImplWGPU_Data"]
        RenderResources["RenderResources<br/>(Sampler, Uniforms, BindGroups)"]
        FrameResources["FrameResources[]<br/>(Per-frame VB/IB)"]
        Shaders["WGSL Shaders<br/>(__shader_vert_wgsl, __shader_frag_wgsl)"]
    end
    
    subgraph "WebGPU API"
        Device["WGPUDevice"]
        Queue["WGPUQueue"]
        Pipeline["WGPURenderPipeline"]
        PassEncoder["WGPURenderPassEncoder"]
    end
    
    App -->|"Init"| InitInfo
    App -->|"Render Loop"| ImGuiCore
    Platform -->|"Input Events"| ImGuiCore
    ImGuiCore -->|"Generate"| DrawData
    
    InitInfo -->|"Creates"| BackendData
    BackendData -->|"Owns"| RenderResources
    BackendData -->|"Owns"| FrameResources
    BackendData -->|"Compiles"| Shaders
    
    DrawData -->|"ImGui_ImplWGPU_RenderDrawData()"| BackendData
    BackendData -->|"Upload Data"| Queue
    BackendData -->|"Bind Pipeline"| Pipeline
    BackendData -->|"Encode Commands"| PassEncoder
    
    Device -->|"Create"| Pipeline
    Device -->|"Create Buffers"| FrameResources
```

**Sources**: [backends/imgui_impl_wgpu.cpp:110-123](), [backends/imgui_impl_wgpu.h:48-63]()

## Rendering Pipeline

### Main Rendering Function

The `ImGui_ImplWGPU_RenderDrawData()` function processes Dear ImGui's draw data and submits WebGPU commands. This is the core rendering function called by the application each frame:

**Diagram: ImGui_ImplWGPU_RenderDrawData() Flow**

```mermaid
graph TB
    Start["ImGui_ImplWGPU_RenderDrawData<br/>(draw_data, pass_encoder)"]
    
    CheckSize["Check DisplaySize > 0"]
    UpdateTex["Update Textures<br/>(ImGui_ImplWGPU_UpdateTexture)"]
    
    SelectFrame["Select FrameResources<br/>bd->frameIndex % NumFramesInFlight"]
    
    ResizeVB{"Vertex Buffer<br/>too small?"}
    CreateVB["Create new Vertex Buffer<br/>wgpuDeviceCreateBuffer()"]
    
    ResizeIB{"Index Buffer<br/>too small?"}
    CreateIB["Create new Index Buffer<br/>wgpuDeviceCreateBuffer()"]
    
    Upload["Upload vertex/index data<br/>wgpuQueueWriteBuffer()"]
    
    SetupState["ImGui_ImplWGPU_SetupRenderState<br/>(uniforms, viewport, pipeline)"]
    
    LoopStart["For each ImDrawList"]
    LoopCmd["For each ImDrawCmd"]
    
    IsCallback{"UserCallback?"}
    HandleCallback["Execute callback"]
    BindTexture["Create/Get ImageBindGroup<br/>wgpuRenderPassEncoderSetBindGroup"]
    SetScissor["wgpuRenderPassEncoderSetScissorRect"]
    Draw["wgpuRenderPassEncoderDrawIndexed"]
    
    Cleanup["Release all ImageBindGroups"]
    End["Complete"]
    
    Start --> CheckSize
    CheckSize -->|"Valid"| UpdateTex
    UpdateTex --> SelectFrame
    SelectFrame --> ResizeVB
    
    ResizeVB -->|"Yes"| CreateVB
    ResizeVB -->|"No"| ResizeIB
    CreateVB --> ResizeIB
    
    ResizeIB -->|"Yes"| CreateIB
    ResizeIB -->|"No"| Upload
    CreateIB --> Upload
    
    Upload --> SetupState
    SetupState --> LoopStart
    
    LoopStart --> LoopCmd
    LoopCmd --> IsCallback
    
    IsCallback -->|"Yes"| HandleCallback
    IsCallback -->|"No"| BindTexture
    HandleCallback --> LoopCmd
    
    BindTexture --> SetScissor
    SetScissor --> Draw
    Draw --> LoopCmd
    
    LoopCmd -->|"Done"| LoopStart
    LoopStart -->|"Done"| Cleanup
    Cleanup --> End
```

**Sources**: [backends/imgui_impl_wgpu.cpp:368-536]()

### Render State Setup

The `ImGui_ImplWGPU_SetupRenderState()` function configures the WebGPU render state before drawing. It is called once at the start of rendering and after any `ImDrawCallback_ResetRenderState` callbacks:

**Diagram: Render State Configuration**

```mermaid
graph TB
    Start["ImGui_ImplWGPU_SetupRenderState()"]
    
    Uniforms["Upload Uniforms<br/>wgpuQueueWriteBuffer()"]
    MVP["Calculate MVP Matrix:<br/>ortho(DisplayPos, DisplayPos+DisplaySize)"]
    Gamma["Calculate Gamma:<br/>2.2 for sRGB, 1.0 for linear"]
    
    Viewport["Set Viewport<br/>wgpuRenderPassEncoderSetViewport()<br/>size = DisplaySize * FramebufferScale"]
    
    VB["Bind Vertex Buffer<br/>wgpuRenderPassEncoderSetVertexBuffer()<br/>slot 0, stride = sizeof(ImDrawVert)"]
    
    IB["Bind Index Buffer<br/>wgpuRenderPassEncoderSetIndexBuffer()<br/>format = Uint16 or Uint32"]
    
    Pipeline["Set Pipeline<br/>wgpuRenderPassEncoderSetPipeline()<br/>bd->pipelineState"]
    
    BindGroup["Bind Common BindGroup<br/>wgpuRenderPassEncoderSetBindGroup()<br/>group 0, bd->renderResources.CommonBindGroup"]
    
    Blend["Set Blend Constant<br/>wgpuRenderPassEncoderSetBlendConstant()<br/>{0, 0, 0, 0}"]
    
    End["State Ready for Drawing"]
    
    Start --> MVP
    Start --> Gamma
    MVP --> Uniforms
    Gamma --> Uniforms
    Uniforms --> Viewport
    Viewport --> VB
    VB --> IB
    IB --> Pipeline
    Pipeline --> BindGroup
    BindGroup --> Blend
    Blend --> End
```

| State Component | Configuration | Code Reference |
|-----------------|---------------|----------------|
| **Projection Matrix** | Orthographic: maps `DisplayPos` to `DisplayPos + DisplaySize` | `Uniforms::MVP[4][4]` |
| **Gamma Correction** | 2.2 for sRGB formats (e.g., `ASTC*UnormSrgb`, `BC*UnormSrgb`, `RGBA8UnormSrgb`), 1.0 for linear formats | `Uniforms::Gamma` |
| **Viewport** | Full framebuffer size: `DisplaySize * FramebufferScale` | `wgpuRenderPassEncoderSetViewport()` |
| **Vertex Buffer** | Bound to slot 0 with `sizeof(ImDrawVert)` stride | `wgpuRenderPassEncoderSetVertexBuffer()` |
| **Index Buffer** | `WGPUIndexFormat_Uint16` or `WGPUIndexFormat_Uint32` based on `sizeof(ImDrawIdx)` | `wgpuRenderPassEncoderSetIndexBuffer()` |
| **Pipeline** | Pre-compiled render pipeline state (`bd->pipelineState`) | `wgpuRenderPassEncoderSetPipeline()` |
| **Common BindGroup** | Group 0: uniforms buffer (binding 0) and sampler (binding 1) | `wgpuRenderPassEncoderSetBindGroup()` |
| **Blend Constant** | `{0.0f, 0.0f, 0.0f, 0.0f}` | `wgpuRenderPassEncoderSetBlendConstant()` |

The uniforms buffer contains:
- `MVP[4][4]` - Model-View-Projection matrix (64 bytes)
- `Gamma` - Gamma correction factor (4 bytes)
- Total size: 68 bytes aligned (see `Uniforms` structure)

**Sources**: [backends/imgui_impl_wgpu.cpp:300-364](), [backends/imgui_impl_wgpu.cpp:104-108](), [backends/imgui_impl_wgpu.cpp:318-349]()

### WGSL Shaders

The backend embeds WGSL (WebGPU Shading Language) shaders as string literals. These shaders are compiled during `ImGui_ImplWGPU_CreateDeviceObjects()` via `ImGui_ImplWGPU_CreateShaderModule()`.

**Vertex Shader** (`__shader_vert_wgsl`):

```wgsl
struct VertexInput {
    @location(0) position: vec2<f32>,
    @location(1) uv: vec2<f32>,
    @location(2) color: vec4<f32>,
};

struct VertexOutput {
    @builtin(position) position: vec4<f32>,
    @location(0) color: vec4<f32>,
    @location(1) uv: vec2<f32>,
};

struct Uniforms {
    mvp: mat4x4<f32>,
    gamma: f32,
};

@group(0) @binding(0) var<uniform> uniforms: Uniforms;

@vertex
fn main(in: VertexInput) -> VertexOutput {
    var out: VertexOutput;
    out.position = uniforms.mvp * vec4<f32>(in.position, 0.0, 1.0);
    out.color = in.color;
    out.uv = in.uv;
    return out;
}
```

**Fragment Shader** (`__shader_frag_wgsl`):

```wgsl
struct VertexOutput {
    @builtin(position) position: vec4<f32>,
    @location(0) color: vec4<f32>,
    @location(1) uv: vec2<f32>,
};

struct Uniforms {
    mvp: mat4x4<f32>,
    gamma: f32,
};

@group(0) @binding(0) var<uniform> uniforms: Uniforms;
@group(0) @binding(1) var s: sampler;
@group(1) @binding(0) var t: texture_2d<f32>;

@fragment
fn main(in: VertexOutput) -> @location(0) vec4<f32> {
    let color = in.color * textureSample(t, s, in.uv);
    let corrected_color = pow(color.rgb, vec3<f32>(uniforms.gamma));
    return vec4<f32>(corrected_color, color.a);
}
```

## Resource Management

### Frame Resources

The backend maintains per-frame resources to support multiple frames in flight:

```mermaid
graph TB
    subgraph "ImGui_ImplWGPU_Data"
        NumFrames["numFramesInFlight<br/>(typically 3)"]
        FrameIndex["frameIndex<br/>(increments each frame)"]
        FrameArray["pFrameResources[]"]
    end
    
    subgraph "FrameResources Structure"
        VB["WGPUBuffer VertexBuffer"]
        IB["WGPUBuffer IndexBuffer"]
        VBHost["ImDrawVert* VertexBufferHost<br/>(CPU-side staging)"]
        IBHost["ImDrawIdx* IndexBufferHost<br/>(CPU-side staging)"]
        VBSize["int VertexBufferSize"]
        IBSize["int IndexBufferSize"]
    end
    
    NumFrames -->|"Array Size"| FrameArray
    FrameIndex -->|"Select Entry"| FrameArray
    FrameArray -->|"Contains"| VB
    FrameArray -->|"Contains"| IB
    FrameArray -->|"Contains"| VBHost
    FrameArray -->|"Contains"| IBHost
    
    VBHost -->|"memcpy from DrawLists"| VB
    IBHost -->|"memcpy from DrawLists"| IB
```

Buffer growth strategy:
- Vertex buffer: `TotalVtxCount + 5000` vertices
- Index buffer: `TotalIdxCount + 10000` indices
- Buffers are reallocated only when capacity is exceeded

**Sources**: [backends/imgui_impl_wgpu.cpp:94-102](), [backends/imgui_impl_wgpu.cpp:389-460]()

### Bind Group Management

The backend uses a two-level bind group strategy:

| Bind Group | Slot | Contents | Lifetime |
|------------|------|----------|----------|
| **Common** | 0 | Uniforms buffer, Texture sampler | Persistent |
| **Image** | 1 | Texture view | Per-draw, cached by texture ID hash |

Image bind groups are created on-demand during rendering and cached in `ImGuiStorage`:

```mermaid
graph LR
    TexID["ImTextureID<br/>(WGPUTextureView)"]
    Hash["ImHashData()<br/>Generate hash key"]
    Storage["ImGuiStorage<br/>ImageBindGroups"]
    
    Create["ImGui_ImplWGPU_CreateImageBindGroup<br/>(layout, texture_view)"]
    BindGroup["WGPUBindGroup"]
    Cache["Store in cache"]
    Cleanup["Released at end of frame"]
    
    TexID --> Hash
    Hash --> Storage
    Storage -->|"Not Found"| Create
    Storage -->|"Found"| BindGroup
    Create --> BindGroup
    BindGroup --> Cache
    Cache --> Cleanup
```

**Sources**: [backends/imgui_impl_wgpu.cpp:288-298](), [backends/imgui_impl_wgpu.cpp:496-503](), [backends/imgui_impl_wgpu.cpp:526-534]()

### Render Resources

The `RenderResources` structure contains persistent GPU resources:

| Resource | Type | Purpose |
|----------|------|---------|
| `Sampler` | `WGPUSampler` | Linear filtering, clamp addressing (changed from repeat in 1.91.5) |
| `Uniforms` | `WGPUBuffer` | MVP matrix (64 bytes) + gamma (4 bytes) |
| `CommonBindGroup` | `WGPUBindGroup` | Binds uniforms and sampler to group 0 |
| `ImageBindGroups` | `ImGuiStorage` | Per-texture bind group cache |
| `ImageBindGroupLayout` | `WGPUBindGroupLayout` | Layout for texture bind groups |

**Sources**: [backends/imgui_impl_wgpu.cpp:85-92](), [backends/imgui_impl_wgpu.cpp:700-715]()

## Shader System

**Diagram: Shader Data Flow**

```mermaid
graph LR
    subgraph "Vertex Shader Stage"
        VIn["VertexInput<br/>{position, uv, color}<br/>@location(0,1,2)"]
        VUniform["Uniforms<br/>{mvp, gamma}<br/>@group(0) @binding(0)"]
        VOut["VertexOutput<br/>{position, color, uv}<br/>@builtin(position)<br/>@location(0,1)"]
        
        VIn -->|"position * mvp"| VOut
        VUniform -->|"Transform"| VOut
    end
    
    subgraph "Fragment Shader Stage"
        FIn["VertexOutput<br/>(interpolated)"]
        FUniform["Uniforms<br/>@group(0) @binding(0)"]
        FSampler["Sampler s<br/>@group(0) @binding(1)"]
        FTexture["Texture t<br/>texture_2d<f32><br/>@group(1) @binding(0)"]
        FOut["@location(0) vec4<f32><br/>Final color"]
        
        FIn -->|"color"| FOut
        FTexture -->|"textureSample(t,s,uv)"| FOut
        FSampler -->|"filter"| FOut
        FUniform -->|"pow(rgb, gamma)"| FOut
    end
    
    VOut -->|"Rasterization"| FIn
```

**Sources**: [backends/imgui_impl_wgpu.cpp:136-188](), [backends/imgui_impl_wgpu.cpp:260-286]()

### Shader Compilation

Shaders are compiled during `ImGui_ImplWGPU_CreateDeviceObjects()` via the helper function `ImGui_ImplWGPU_CreateShaderModule()`:

**Diagram: Shader Compilation Process**

```mermaid
graph TB
    Source["WGSL Source String<br/>(__shader_vert_wgsl / __shader_frag_wgsl)"]
    
    Helper["ImGui_ImplWGPU_CreateShaderModule(wgsl_source)"]
    
    WGSL_Struct["WGPUShaderSourceWGSL (Dawn)<br/>or WGPUShaderModuleWGSLDescriptor (WGPU)"]
    WGSL_Code["Set code field:<br/>Dawn: {wgsl_source, WGPU_STRLEN}<br/>WGPU: wgsl_source"]
    WGSL_Type["Set sType:<br/>Dawn: WGPUSType_ShaderSourceWGSL<br/>WGPU: WGPUSType_ShaderModuleWGSLDescriptor"]
    
    Desc["WGPUShaderModuleDescriptor<br/>nextInChain = &wgsl_desc"]
    
    Create["wgpuDeviceCreateShaderModule(device, &desc)"]
    
    Module["WGPUShaderModule"]
    
    Stage["WGPUProgrammableStageDescriptor<br/>{module, entryPoint}"]
    Entry["entryPoint:<br/>Dawn: {'main', WGPU_STRLEN}<br/>WGPU: 'main'"]
    
    Pipeline["WGPURenderPipelineDescriptor<br/>{vertex, fragment}"]
    
    Source --> Helper
    Helper --> WGSL_Struct
    WGSL_Struct --> WGSL_Code
    WGSL_Struct --> WGSL_Type
    Desc --> Create
    Create --> Module
    Module --> Stage
    Entry --> Stage
    Stage --> Pipeline
```

**Sources**: [backends/imgui_impl_wgpu.cpp:260-286](), [backends/imgui_impl_wgpu.cpp:674-681]()

## Texture Management

The backend implements `ImGuiBackendFlags_RendererHasTextures` for dynamic font atlas updates. Textures are automatically updated during `ImGui_ImplWGPU_RenderDrawData()` by calling `ImGui_ImplWGPU_UpdateTexture()` for each texture with non-OK status:

The texture status transitions follow this state machine, with `ImGui_ImplWGPU_UpdateTexture()` handling `WantCreate` and `WantUpdate` states, while `ImGui_ImplWGPU_DestroyTexture()` handles `WantDestroy`.

**Sources**: [backends/imgui_impl_wgpu.cpp:554-640](), [backends/imgui_impl_wgpu.cpp:376-381]()

```mermaid
stateDiagram-v2
    [*] --> WantCreate: New texture
    
    WantCreate --> Creating: ImGui_ImplWGPU_UpdateTexture()
    Creating --> OK: Upload complete
    
    OK --> WantUpdate: Content changed
    WantUpdate --> Updating: ImGui_ImplWGPU_UpdateTexture()
    Updating --> OK: Upload complete
    
    OK --> WantDestroy: Delete requested
    WantDestroy --> Destroying: ImGui_ImplWGPU_DestroyTexture()
    Destroying --> Destroyed: Resources released
    Destroyed --> [*]
```

### Texture Creation and Upload

The `ImGui_ImplWGPU_UpdateTexture()` function handles both texture creation and updates:

**Diagram: Texture Upload Process**

```mermaid
graph TB
    Start["ImGui_ImplWGPU_UpdateTexture(tex)"]
    
    CheckStatus{"tex->Status"}
    
    WantCreate["Status: WantCreate"]
    CreateBackend["IM_NEW(ImGui_ImplWGPU_Texture)"]
    CreateTexDesc["WGPUTextureDescriptor<br/>{size, format=RGBA8Unorm,<br/>usage=TextureBinding|CopyDst}"]
    CreateTex["wgpuDeviceCreateTexture(device, &desc)"]
    CreateView["wgpuTextureCreateView(texture, nullptr)"]
    StoreBackend["tex->BackendUserData = backend_tex"]
    
    WantUpdate["Status: WantUpdate"]
    GetBackend["backend_tex = tex->BackendUserData"]
    
    Upload["wgpuQueueWriteTexture()<br/>source: tex->PixelsRGBA32<br/>destination: texture<br/>size: Width x Height x 4 bytes"]
    
    SetTexID["tex->SetTexID((ImTextureID)texture_view)"]
    SetStatus["tex->SetStatus(ImTextureStatus_OK)"]
    
    End["Complete"]
    
    Start --> CheckStatus
    CheckStatus -->|"WantCreate"| WantCreate
    CheckStatus -->|"WantUpdate"| WantUpdate
    CheckStatus -->|"WantDestroy"| End
    
    WantCreate --> CreateBackend
    CreateBackend --> CreateTexDesc
    CreateTexDesc --> CreateTex
    CreateTex --> CreateView
    CreateView --> StoreBackend
    StoreBackend --> Upload
    
    WantUpdate --> GetBackend
    GetBackend --> Upload
    
    Upload --> SetTexID
    SetTexID --> SetStatus
    SetStatus --> End
```

Key details:
- Texture format is always `WGPUTextureFormat_RGBA8Unorm`
- Texture usage flags: `WGPUTextureUsage_TextureBinding | WGPUTextureUsage_CopyDst`
- Texture dimension: `WGPUTextureDimension_2D`
- The `ImTextureID` stores the `WGPUTextureView` (not the texture itself)
- Backend data (`ImGui_ImplWGPU_Texture`) stores both texture and view for cleanup

**Sources**: [backends/imgui_impl_wgpu.cpp:554-640](), [backends/imgui_impl_wgpu.cpp:79-83]()

### Texture Destruction

The `ImGui_ImplWGPU_DestroyTexture()` function releases WebGPU resources and marks the texture as destroyed:

| Step | Operation | Code |
|------|-----------|------|
| 1. Get backend data | Cast `tex->BackendUserData` | `ImGui_ImplWGPU_Texture* backend_tex` |
| 2. Verify TexID | Assert view matches stored ID | `IM_ASSERT(backend_tex->TextureView == tex->TexID)` |
| 3. Release view | Free WebGPU texture view | `wgpuTextureViewRelease(backend_tex->TextureView)` |
| 4. Release texture | Free WebGPU texture | `wgpuTextureRelease(backend_tex->Texture)` |
| 5. Free backend data | Delete C++ structure | `IM_DELETE(backend_tex)` |
| 6. Clear identifiers | Reset pointers | `tex->SetTexID(ImTextureID_Invalid)`, `tex->BackendUserData = nullptr` |
| 7. Mark destroyed | Update status | `tex->SetStatus(ImTextureStatus_Destroyed)` |

This function can be safely called while rendering is in progress (e.g., during `InvalidateDeviceObjects()`), as it properly clears all identifiers.

**Sources**: [backends/imgui_impl_wgpu.cpp:538-552]()

### Texture Destruction

The `ImGui_ImplWGPU_DestroyTexture()` function:
1. Releases `WGPUTextureView` via `wgpuTextureViewRelease()`
2. Releases `WGPUTexture` via `wgpuTextureRelease()`
3. Frees backend data structure
4. Clears `TexID` to `ImTextureID_Invalid`
5. Sets status to `ImTextureStatus_Destroyed`

**Sources**: [backends/imgui_impl_wgpu.cpp:538-552]()

## Pipeline Configuration

### Pipeline State Object

The render pipeline is created with the following configuration:

| Component | Configuration |
|-----------|---------------|
| **Vertex Layout** | 3 attributes: position (float2), uv (float2), color (unorm4) |
| **Primitive** | Triangle list, front face CCW, no culling |
| **Depth/Stencil** | Disabled (format = Undefined) |
| **Multisample** | Configurable via `InitInfo.PipelineMultisampleState` |
| **Blend** | Alpha blending: `srcAlpha + (1-srcAlpha)*dst` |
| **Targets** | Single color attachment with user-specified format |

**Sources**: [backends/imgui_impl_wgpu.cpp:651-742]()

### Bind Group Layouts

The backend uses two bind group layouts:

**Group 0 (Common Resources)**:
```mermaid
graph LR
    Layout0["BindGroupLayout[0]"]
    Binding0["Binding 0: Uniform Buffer<br/>(Uniforms: MVP + Gamma)"]
    Binding1["Binding 1: Sampler<br/>(Linear + Clamp)"]
    
    Layout0 --> Binding0
    Layout0 --> Binding1
```

**Group 1 (Per-Texture)**:
```mermaid
graph LR
    Layout1["BindGroupLayout[1]"]
    Binding0["Binding 0: Texture2D<br/>(RGBA8 Format)"]
    
    Layout1 --> Binding0
```

**Sources**: [backends/imgui_impl_wgpu.cpp:684-697]()

## Integration Example

### Typical Usage Pattern

```mermaid
sequenceDiagram
    participant App
    participant Platform as Platform Backend
    participant ImGui as ImGui Core
    participant WGPU as WebGPU Backend
    participant GPU
    
    Note over App,GPU: Initialization
    App->>Platform: ImGui_ImplGlfw_InitForOther()
    App->>WGPU: ImGui_ImplWGPU_Init(&init_info)
    
    Note over App,GPU: Main Loop
    loop Each Frame
        App->>Platform: ImGui_ImplGlfw_NewFrame()
        App->>WGPU: ImGui_ImplWGPU_NewFrame()
        App->>ImGui: ImGui::NewFrame()
        
        App->>ImGui: UI Code (Widgets)
        
        App->>ImGui: ImGui::Render()
        ImGui-->>App: ImDrawData*
        
        App->>GPU: Begin WGPURenderPass
        App->>WGPU: ImGui_ImplWGPU_RenderDrawData(draw_data, encoder)
        WGPU->>GPU: Upload buffers + draw calls
        App->>GPU: End WGPURenderPass
        App->>GPU: wgpuSurfacePresent()
    end
    
    Note over App,GPU: Shutdown
    App->>WGPU: ImGui_ImplWGPU_Shutdown()
    App->>Platform: ImGui_ImplGlfw_Shutdown()
```

**Sources**: Based on integration pattern from [backends/imgui_impl_wgpu.cpp:1-49]()

### Helper Functions

The backend provides helper functions for common WebGPU operations, particularly useful for application setup:

| Function | Return Type | Purpose | Used In |
|----------|-------------|---------|---------|
| `ImGui_ImplWGPU_IsSurfaceStatusError(status)` | `bool` | Check if `WGPUSurfaceGetCurrentTextureStatus` indicates an error that requires handling | Example main loops |
| `ImGui_ImplWGPU_IsSurfaceStatusSubOptimal(status)` | `bool` | Check if surface is suboptimal and may need recreation for optimal performance | Window resize handling |
| `ImGui_ImplWGPU_CreateWGPUSurfaceHelper(info)` | `WGPUSurface` | Create surface for macOS (Cocoa), Windows (Win32), X11, or Wayland from platform window | Platform initialization |
| `ImGui_ImplWGPU_DebugPrintAdapterInfo(adapter)` | `void` | Log adapter name, vendor, device info to console | Debugging adapter selection |
| `ImGui_ImplWGPU_GetBackendTypeName(type)` | `const char*` | Get string for `WGPUBackendType` (Vulkan/D3D12/Metal/etc) | Logging/debugging |
| `ImGui_ImplWGPU_GetAdapterTypeName(type)` | `const char*` | Get string for `WGPUAdapterType` (DiscreteGPU/IntegratedGPU/CPU/etc) | Logging/debugging |

**Dawn-specific helpers** (when `IMGUI_IMPL_WEBGPU_BACKEND_DAWN` is defined):
- `ImGui_ImplWGPU_GetDeviceLostReasonName(reason)` - Convert `WGPUDeviceLostReason` to string
- `ImGui_ImplWGPU_GetErrorTypeName(type)` - Convert `WGPUErrorType` to string

**WGPU-specific helpers** (when `IMGUI_IMPL_WEBGPU_BACKEND_WGPU` is defined for native):
- `ImGui_ImplWGPU_GetLogLevelName(level)` - Convert `WGPULogLevel` to string

**Sources**: [backends/imgui_impl_wgpu.h:102-119](), [backends/imgui_impl_wgpu.cpp:856-1098]()

## Performance Considerations

### Memory Alignment

The backend uses the `MEMALIGN()` macro to align buffer sizes to 4-byte boundaries, required by WebGPU:

- Vertex buffer size: `MEMALIGN(TotalVtxCount * sizeof(ImDrawVert), 4)`
- Index buffer size: `MEMALIGN(TotalIdxCount * sizeof(ImDrawIdx), 4)`
- Write sizes for queue uploads are also aligned

**Sources**: [backends/imgui_impl_wgpu.cpp:76](), [backends/imgui_impl_wgpu.cpp:457-460]()

### Buffer Reuse Strategy

The backend minimizes buffer reallocations:
- Buffers grow with margin (+5000 vertices, +10000 indices)
- CPU-side staging buffers (`VertexBufferHost`, `IndexBufferHost`) allocated with `new[]`
- GPU buffers created with `WGPUBufferUsage_CopyDst | WGPUBufferUsage_Vertex/Index`

**Sources**: [backends/imgui_impl_wgpu.cpp:389-445]()

### Bind Group Caching

Image bind groups are cached per texture ID to avoid recreation:
- Hash computed via `ImHashData(&tex_id, sizeof(tex_id), 0)`
- Stored in `ImGuiStorage` for O(log n) lookup
- All cached bind groups released at frame end to avoid stale references

**Sources**: [backends/imgui_impl_wgpu.cpp:496-503](), [backends/imgui_impl_wgpu.cpp:526-534]()

---

