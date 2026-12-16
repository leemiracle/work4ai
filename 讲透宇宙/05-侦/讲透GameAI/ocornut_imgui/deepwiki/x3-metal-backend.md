<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page Metal Backend · fetched 2026-11-12 -->

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/imgui_impl_allegro5.cpp
- backends/imgui_impl_allegro5.h
- backends/imgui_impl_metal.h
- backends/imgui_impl_metal.mm
- backends/imgui_impl_metal4.h
- backends/imgui_impl_metal4.mm
- backends/imgui_impl_opengl2.cpp
- backends/imgui_impl_opengl3.cpp
- backends/imgui_impl_opengl3_loader.h
- examples/example_sdl3_metal4/Makefile
- examples/example_sdl3_metal4/main.mm

</details>



The Metal Backend (`imgui_impl_metal.mm/h`) is a renderer backend that translates Dear ImGui's draw commands into Metal API calls for Apple platforms (macOS, iOS, tvOS). This backend handles shader compilation, pipeline state management, texture upload, and vertex/index buffer streaming. It must be used alongside a platform backend (see [Platform Backends](#3.2) for Platform Backends overview).

For information about other renderer backends, see [Renderer Backends](#3.3). For platform-specific integration examples, see [SDL Examples](#5.3) for Apple Platform Examples.

## Architecture Overview

The Metal backend follows Dear ImGui's renderer backend pattern, implementing a stateless API that operates on `ImDrawData` structures. It manages Metal-specific resources including render pipeline states, vertex/index buffers, textures, and depth-stencil states.

**Metal Backend Component Architecture**

```mermaid
graph TB
    subgraph "Public_API"
        ImGui_ImplMetal_Init["ImGui_ImplMetal_Init()"]
        ImGui_ImplMetal_NewFrame["ImGui_ImplMetal_NewFrame()"]
        ImGui_ImplMetal_RenderDrawData["ImGui_ImplMetal_RenderDrawData()"]
        ImGui_ImplMetal_Shutdown["ImGui_ImplMetal_Shutdown()"]
        ImGui_ImplMetal_UpdateTexture["ImGui_ImplMetal_UpdateTexture()"]
    end
    
    subgraph "Backend_State"
        ImGui_ImplMetal_Data["ImGui_ImplMetal_Data<br/>stored in io.BackendRendererUserData"]
        SharedMetalContext["MetalContext* SharedMetalContext"]
    end
    
    subgraph "MetalContext_Members"
        device["id&lt;MTLDevice&gt; device"]
        depthStencilState["id&lt;MTLDepthStencilState&gt; depthStencilState"]
        renderPipelineStateCache["NSMutableDictionary* renderPipelineStateCache<br/>Key: FramebufferDescriptor"]
        bufferCache["NSMutableArray&lt;MetalBuffer*&gt;* bufferCache"]
        framebufferDescriptor["FramebufferDescriptor* framebufferDescriptor"]
    end
    
    subgraph "Helper_Classes"
        MetalBuffer["@interface MetalBuffer<br/>@property id&lt;MTLBuffer&gt; buffer<br/>@property double lastReuseTime"]
        FramebufferDescriptor["@interface FramebufferDescriptor<br/>@property sampleCount<br/>@property colorPixelFormat<br/>@property depthPixelFormat"]
        MetalTexture["@interface MetalTexture<br/>@property id&lt;MTLTexture&gt; metalTexture"]
    end
    
    ImGui_ImplMetal_Init --> ImGui_ImplMetal_Data
    ImGui_ImplMetal_Data --> SharedMetalContext
    SharedMetalContext --> device
    SharedMetalContext --> depthStencilState
    SharedMetalContext --> renderPipelineStateCache
    SharedMetalContext --> bufferCache
    SharedMetalContext --> framebufferDescriptor
    
    bufferCache --> MetalBuffer
    renderPipelineStateCache --> FramebufferDescriptor
    ImGui_ImplMetal_UpdateTexture --> MetalTexture
```

**Sources:** [backends/imgui_impl_metal.mm:93-99](), [backends/imgui_impl_metal.mm:49-82]()

### Core Data Structures

| Structure | Declaration | Purpose | Key Members |
|-----------|-------------|---------|-------------|
| `ImGui_ImplMetal_Data` | `struct` at [backends/imgui_impl_metal.mm:93-99]() | Backend state stored in `io.BackendRendererUserData` | `MetalContext* SharedMetalContext` |
| `MetalContext` | `@interface` at [backends/imgui_impl_metal.mm:79-91]() | Singleton managing long-lived Metal resources | `device`, `depthStencilState`, `renderPipelineStateCache`, `bufferCache`, `framebufferDescriptor` |
| `MetalBuffer` | `@interface` at [backends/imgui_impl_metal.mm:49-53]() | Wrapper around `MTLBuffer` with reuse tracking | `id<MTLBuffer> buffer`, `double lastReuseTime` |
| `FramebufferDescriptor` | `@interface` at [backends/imgui_impl_metal.mm:63-69]() | Pipeline cache key based on render target configuration | `unsigned long sampleCount`, `MTLPixelFormat colorPixelFormat`, `MTLPixelFormat depthPixelFormat`, `MTLPixelFormat stencilPixelFormat` |
| `MetalTexture` | `@interface` at [backends/imgui_impl_metal.mm:71-74]() | Wrapper for user textures | `id<MTLTexture> metalTexture` |

**Sources:** [backends/imgui_impl_metal.mm:93-99](), [backends/imgui_impl_metal.mm:49-82]()

## Initialization and Lifecycle

The Metal backend follows a four-phase lifecycle: initialization, frame preparation, rendering, and shutdown.

**Lifecycle Sequence**

```mermaid
sequenceDiagram
    participant App as Application
    participant ImGui_ImplMetal_Init
    participant ImGui_ImplMetal_Data
    participant MetalContext
    participant MTLDevice
    
    App->>ImGui_ImplMetal_Init: ImGui_ImplMetal_Init(device)
    ImGui_ImplMetal_Init->>ImGui_ImplMetal_Data: IM_NEW(ImGui_ImplMetal_Data)()
    ImGui_ImplMetal_Init->>MetalContext: [[MetalContext alloc] init]
    ImGui_ImplMetal_Init->>MetalContext: SharedMetalContext.device = device
    ImGui_ImplMetal_Init->>ImGui_ImplMetal_Init: io.BackendFlags |= ImGuiBackendFlags_RendererHasVtxOffset
    ImGui_ImplMetal_Init->>ImGui_ImplMetal_Init: io.BackendFlags |= ImGuiBackendFlags_RendererHasTextures
    
    loop Each Frame
        App->>ImGui_ImplMetal_NewFrame: ImGui_ImplMetal_NewFrame(renderPassDescriptor)
        ImGui_ImplMetal_NewFrame->>MetalContext: framebufferDescriptor = [[FramebufferDescriptor alloc]<br/>initWithRenderPassDescriptor:renderPassDescriptor]
        ImGui_ImplMetal_NewFrame->>MetalContext: Check if depthStencilState == nil
        alt depthStencilState == nil
            ImGui_ImplMetal_NewFrame->>ImGui_ImplMetal_NewFrame: ImGui_ImplMetal_CreateDeviceObjects(device)
            ImGui_ImplMetal_NewFrame->>MTLDevice: newDepthStencilStateWithDescriptor
        end
        
        Note over App: Build UI with ImGui::Button(), ImGui::Text(), etc.
        
        App->>ImGui_ImplMetal_RenderDrawData: ImGui_ImplMetal_RenderDrawData(draw_data,<br/>commandBuffer, commandEncoder)
        ImGui_ImplMetal_RenderDrawData->>MetalContext: renderPipelineStateCache[framebufferDescriptor]
        ImGui_ImplMetal_RenderDrawData->>MetalContext: [ctx dequeueReusableBufferOfLength:device:]
        ImGui_ImplMetal_RenderDrawData->>ImGui_ImplMetal_RenderDrawData: memcpy to vertexBuffer.buffer.contents
        ImGui_ImplMetal_RenderDrawData->>ImGui_ImplMetal_RenderDrawData: [commandEncoder drawIndexedPrimitives:...]
    end
    
    App->>ImGui_ImplMetal_Shutdown: ImGui_ImplMetal_Shutdown()
    ImGui_ImplMetal_Shutdown->>ImGui_ImplMetal_Shutdown: ImGui_ImplMetal_DestroyDeviceObjects()
    ImGui_ImplMetal_Shutdown->>MetalContext: Release SharedMetalContext resources
    ImGui_ImplMetal_Shutdown->>ImGui_ImplMetal_Data: IM_DELETE(bd)
```

**Sources:** [backends/imgui_impl_metal.mm:110-111](), [backends/imgui_impl_metal.mm:130-146](), [backends/imgui_impl_metal.mm:165-220]()

### Initialization Details

The `ImGui_ImplMetal_Init()` function at [backends/imgui_impl_metal.mm:110-111]() (C++ API) or [backends/imgui_impl_metal.mm:130-146]() (ObjC API) performs minimal setup:

1. Creates `ImGui_ImplMetal_Data` backend structure via `IM_NEW(ImGui_ImplMetal_Data)()`
2. Stores backend data in `io.BackendRendererUserData`
3. Sets `io.BackendRendererName = "imgui_impl_metal"`
4. Allocates `MetalContext` singleton: `bd->SharedMetalContext = [[MetalContext alloc] init]`
5. Stores the `MTLDevice` reference: `bd->SharedMetalContext.device = device`
6. Sets backend capability flags:
   - `io.BackendFlags |= ImGuiBackendFlags_RendererHasVtxOffset` - Supports large meshes with vertex offsets
   - `io.BackendFlags |= ImGuiBackendFlags_RendererHasTextures` - Supports dynamic font atlas updates

Device object creation (shaders, pipeline states, depth-stencil state) is deferred until the first `ImGui_ImplMetal_NewFrame()` call, which invokes `ImGui_ImplMetal_CreateDeviceObjects()` if `depthStencilState` is nil.

**Sources:** [backends/imgui_impl_metal.mm:110-111](), [backends/imgui_impl_metal.mm:130-146](), [backends/imgui_impl_metal.mm:165-176]()

## Render Pipeline

The Metal backend uses a caching strategy for render pipeline states, keyed by framebuffer configuration. This avoids expensive pipeline creation on every frame.

**Pipeline State Management**

```mermaid
graph LR
    subgraph "Frame_Start"
        ImGui_ImplMetal_NewFrame["ImGui_ImplMetal_NewFrame(renderPassDescriptor)"]
        initWithRenderPassDescriptor["[[FramebufferDescriptor alloc]<br/>initWithRenderPassDescriptor:]"]
        framebufferDescriptor["ctx.framebufferDescriptor = fbDesc"]
    end
    
    subgraph "Render_Time"
        ImGui_ImplMetal_RenderDrawData["ImGui_ImplMetal_RenderDrawData()"]
        LookupCache["renderPipelineState =<br/>ctx.renderPipelineStateCache[ctx.framebufferDescriptor]"]
        CacheHit{"renderPipelineState<br/>== nil?"}
        UseCached["Use cached<br/>renderPipelineState"]
        renderPipelineStateForFramebufferDescriptor["[ctx renderPipelineStateForFramebufferDescriptor:<br/>device:]"]
        StoreCache["ctx.renderPipelineStateCache[ctx.framebufferDescriptor]<br/>= renderPipelineState"]
    end
    
    subgraph "Pipeline_Creation"
        CreateVertexFunction["[library newFunctionWithName:@\"vertex_main\"]"]
        CreateFragmentFunction["[library newFunctionWithName:@\"fragment_main\"]"]
        ConfigureDescriptor["MTLRenderPipelineDescriptor<br/>- vertexDescriptor<br/>- blendState<br/>- colorAttachments[0].pixelFormat"]
        newRenderPipelineState["[device newRenderPipelineStateWithDescriptor:error:]"]
    end
    
    ImGui_ImplMetal_NewFrame --> initWithRenderPassDescriptor
    initWithRenderPassDescriptor --> framebufferDescriptor
    
    ImGui_ImplMetal_RenderDrawData --> LookupCache
    LookupCache --> CacheHit
    CacheHit -->|No| UseCached
    CacheHit -->|Yes| renderPipelineStateForFramebufferDescriptor
    renderPipelineStateForFramebufferDescriptor --> CreateVertexFunction
    CreateVertexFunction --> CreateFragmentFunction
    CreateFragmentFunction --> ConfigureDescriptor
    ConfigureDescriptor --> newRenderPipelineState
    newRenderPipelineState --> StoreCache
    StoreCache --> UseCached
```

**Sources:** [backends/imgui_impl_metal.mm:241-251](), [backends/imgui_impl_metal.mm:355-488]()

### Shader Programs

The backend embeds Metal Shading Language (MSL) shaders directly in the source:

| Shader | Purpose | Key Operations |
|--------|---------|----------------|
| Vertex Shader | Transform vertices | Applies orthographic projection matrix to vertex positions, passes through color and UV coordinates |
| Fragment Shader | Sample textures | Multiplies texture sample by vertex color for final output |

The shaders are compiled at runtime using `MTLLibrary` and cached in the `MetalContext`.

**Sources:** [backends/imgui_impl_metal.mm:424-484]()

### Render State Setup

The `ImGui_ImplMetal_SetupRenderState()` function at [backends/imgui_impl_metal.mm:178-220]() configures Metal state:

```mermaid
graph TB
    ImGui_ImplMetal_SetupRenderState["ImGui_ImplMetal_SetupRenderState(draw_data,<br/>commandBuffer, commandEncoder, renderPipelineState, ...)"]
    
    ImGui_ImplMetal_SetupRenderState --> setCullMode["[commandEncoder setCullMode:MTLCullModeNone]"]
    ImGui_ImplMetal_SetupRenderState --> setDepthStencilState["[commandEncoder setDepthStencilState:<br/>bd->SharedMetalContext.depthStencilState]"]
    ImGui_ImplMetal_SetupRenderState --> setViewport["MTLViewport viewport = {<br/>width: draw_data->DisplaySize.x * draw_data->FramebufferScale.x,<br/>height: draw_data->DisplaySize.y * draw_data->FramebufferScale.y }<br/>[commandEncoder setViewport:viewport]"]
    ImGui_ImplMetal_SetupRenderState --> ComputeOrtho["float ortho_projection[4][4] = {<br/>{2.0f/(R-L), 0.0f, 0.0f, 0.0f},<br/>{0.0f, 2.0f/(T-B), 0.0f, 0.0f},<br/>{0.0f, 0.0f, 1/(F-N), 0.0f},<br/>{(R+L)/(L-R), (T+B)/(B-T), N/(F-N), 1.0f}}"]
    ImGui_ImplMetal_SetupRenderState --> setVertexBytes["[commandEncoder setVertexBytes:&ortho_projection<br/>length:sizeof(ortho_projection) atIndex:1]"]
    ImGui_ImplMetal_SetupRenderState --> setRenderPipelineState["[commandEncoder setRenderPipelineState:renderPipelineState]"]
    ImGui_ImplMetal_SetupRenderState --> setVertexBuffer["[commandEncoder setVertexBuffer:vertexBuffer.buffer<br/>offset:0 atIndex:0]"]
    ImGui_ImplMetal_SetupRenderState --> setVertexBufferOffset["[commandEncoder setVertexBufferOffset:vertexBufferOffset atIndex:0]"]
```

**Sources:** [backends/imgui_impl_metal.mm:178-220]()

## Buffer Management

The Metal backend implements a buffer pooling system to avoid creating new buffers every frame. This significantly improves performance by reusing buffers that haven't been accessed recently.

**Buffer Caching Strategy**

```mermaid
stateDiagram-v2
    [*] --> dequeueReusableBufferOfLength: [ctx dequeueReusableBufferOfLength:length device:device]
    
    dequeueReusableBufferOfLength --> IterateCache: for (MetalBuffer* candidate in bufferCache)
    IterateCache --> CheckCapacity: candidate.buffer.length >= length
    CheckCapacity --> FoundReusable: Yes - candidate found
    CheckCapacity --> NotFound: No matching buffer
    
    FoundReusable --> UpdateLastReuseTime: candidate.lastReuseTime = GetMachAbsoluteTimeInSeconds()
    UpdateLastReuseTime --> ReturnBuffer: return candidate
    
    NotFound --> PurgeOld: if (now - lastBufferCachePurge > 1.0)
    PurgeOld --> CreateNewBuffer: [device newBufferWithLength:length<br/>options:MTLResourceStorageModeShared]
    CreateNewBuffer --> WrapInMetalBuffer: [[MetalBuffer alloc] initWithBuffer:buffer]
    WrapInMetalBuffer --> AddToCache: [bufferCache addObject:metalBuffer]
    AddToCache --> ReturnBuffer
    
    ReturnBuffer --> [*]
    
    note right of PurgeOld
        Purges MetalBuffer objects
        where (now - lastReuseTime) > 1.0
    end note
```

The `[MetalContext dequeueReusableBufferOfLength:device:]` method at [backends/imgui_impl_metal.mm:324-354]() implements this caching:
1. Iterates through `bufferCache` to find a `MetalBuffer` with `buffer.length >= length`
2. If found, updates `lastReuseTime = GetMachAbsoluteTimeInSeconds()` and returns it
3. If not found, creates new `MTLBuffer` with `[device newBufferWithLength:length options:MTLResourceStorageModeShared]`
4. Wraps in `MetalBuffer` object and adds to `bufferCache`
5. Purges buffers where `(now - lastReuseTime) > 1.0` if `(now - lastBufferCachePurge) > 1.0`

**Sources:** [backends/imgui_impl_metal.mm:324-354]()

## Texture Handling

The Metal backend supports dynamic texture updates through the `ImGuiBackendFlags_RendererHasTextures` capability. Textures are uploaded using the `ImTextureData` system.

**Texture Upload Flow**

```mermaid
sequenceDiagram
    participant ImDrawData
    participant ImGui_ImplMetal_RenderDrawData
    participant ImGui_ImplMetal_UpdateTexture
    participant MetalTexture
    participant MTLTexture
    
    ImDrawData->>ImGui_ImplMetal_RenderDrawData: draw_data->Textures != nullptr
    
    loop for (ImTextureData* tex : *draw_data->Textures)
        ImGui_ImplMetal_RenderDrawData->>ImGui_ImplMetal_UpdateTexture: if (tex->Status != ImTextureStatus_OK)
        
        alt tex->Status == ImTextureStatus_WantCreate
            ImGui_ImplMetal_UpdateTexture->>ImGui_ImplMetal_UpdateTexture: MTLTextureDescriptor* desc = [MTLTextureDescriptor<br/>texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm<br/>width:tex->Width height:tex->Height mipmapped:NO]
            ImGui_ImplMetal_UpdateTexture->>MTLTexture: id<MTLTexture> texture = [device newTextureWithDescriptor:desc]
            ImGui_ImplMetal_UpdateTexture->>MTLTexture: [texture replaceRegion:region mipmapLevel:0<br/>withBytes:tex->PixelsRGBA32 bytesPerRow:tex->Width*4]
            ImGui_ImplMetal_UpdateTexture->>MetalTexture: MetalTexture* backend_tex = [[MetalTexture alloc]<br/>initWithTexture:texture]
            ImGui_ImplMetal_UpdateTexture->>ImGui_ImplMetal_UpdateTexture: tex->SetTexID((ImTextureID)(void*)(intptr_t)texture)
            ImGui_ImplMetal_UpdateTexture->>ImGui_ImplMetal_UpdateTexture: tex->BackendUserData = backend_tex
            ImGui_ImplMetal_UpdateTexture->>ImGui_ImplMetal_UpdateTexture: tex->SetStatus(ImTextureStatus_OK)
        else tex->Status == ImTextureStatus_WantUpdate
            ImGui_ImplMetal_UpdateTexture->>MetalTexture: MetalTexture* backend_tex = (MetalTexture*)tex->BackendUserData
            ImGui_ImplMetal_UpdateTexture->>MTLTexture: [backend_tex.metalTexture replaceRegion:region mipmapLevel:0<br/>withBytes:tex->PixelsRGBA32 bytesPerRow:tex->Width*4]
            ImGui_ImplMetal_UpdateTexture->>ImGui_ImplMetal_UpdateTexture: tex->SetStatus(ImTextureStatus_OK)
        else tex->Status == ImTextureStatus_WantDestroy
            ImGui_ImplMetal_UpdateTexture->>MetalTexture: Release backend_tex.metalTexture
            ImGui_ImplMetal_UpdateTexture->>ImGui_ImplMetal_UpdateTexture: tex->SetTexID(ImTextureID_Invalid)
            ImGui_ImplMetal_UpdateTexture->>ImGui_ImplMetal_UpdateTexture: tex->BackendUserData = nullptr
            ImGui_ImplMetal_UpdateTexture->>ImGui_ImplMetal_UpdateTexture: tex->SetStatus(ImTextureStatus_Destroyed)
        end
    end
```

**Sources:** [backends/imgui_impl_metal.mm:234-239](), [backends/imgui_impl_metal.mm:490-569]()

### Texture Creation Parameters

The `ImGui_ImplMetal_UpdateTexture()` function at [backends/imgui_impl_metal.mm:490-569]() creates textures with these `MTLTextureDescriptor` settings:

| Parameter | Value | Code Reference |
|-----------|-------|----------------|
| `pixelFormat` | `MTLPixelFormatRGBA8Unorm` | `[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm ...]` |
| `width`, `height` | `tex->Width`, `tex->Height` | From `ImTextureData` fields |
| `storageMode` | `MTLStorageModeManaged` (macOS)<br/>`MTLStorageModeShared` (iOS) | `desc.storageMode = MTLStorageModeManaged` (line 519) or `MTLStorageModeShared` (line 521) |
| `usage` | `MTLTextureUsageShaderRead` | `desc.usage = MTLTextureUsageShaderRead` |
| `mipmapped` | `NO` | `texture2DDescriptorWithPixelFormat:... mipmapped:NO` |

Texture data is uploaded using `[texture replaceRegion:MTLRegionMake2D(0, 0, tex->Width, tex->Height) mipmapLevel:0 withBytes:tex->PixelsRGBA32 bytesPerRow:tex->Width * 4]`

**Sources:** [backends/imgui_impl_metal.mm:510-528]()

## Drawing Execution

The `ImGui_ImplMetal_RenderDrawData()` function processes all draw commands in the `ImDrawData` structure.

**Draw Command Processing Flow**

```mermaid
graph TB
    ImGui_ImplMetal_RenderDrawData["ImGui_ImplMetal_RenderDrawData(draw_data,<br/>commandBuffer, commandEncoder)"]
    
    ImGui_ImplMetal_RenderDrawData --> UpdateTextures["if (draw_data->Textures != nullptr)<br/>for (ImTextureData* tex : *draw_data->Textures)<br/>ImGui_ImplMetal_UpdateTexture(tex)"]
    
    UpdateTextures --> GetPipeline["renderPipelineState =<br/>ctx.renderPipelineStateCache[ctx.framebufferDescriptor]"]
    
    GetPipeline --> AllocBuffers["vertexBuffer = [ctx dequeueReusableBufferOfLength:vertexBufferLength device:]<br/>indexBuffer = [ctx dequeueReusableBufferOfLength:indexBufferLength device:]"]
    
    AllocBuffers --> UploadData["memcpy((char*)vertexBuffer.buffer.contents + vertexBufferOffset,<br/>draw_list->VtxBuffer.Data, ...)"]
    
    UploadData --> ImGui_ImplMetal_SetupRenderState["ImGui_ImplMetal_SetupRenderState(draw_data,<br/>commandBuffer, commandEncoder, renderPipelineState, ...)"]
    
    ImGui_ImplMetal_SetupRenderState --> LoopDrawLists["for (const ImDrawList* draw_list : draw_data->CmdLists)"]
    
    LoopDrawLists --> LoopDrawCmds["for (int cmd_i = 0; cmd_i < draw_list->CmdBuffer.Size; cmd_i++)"]
    
    LoopDrawCmds --> CheckUserCallback{"pcmd->UserCallback<br/>!= nullptr?"}
    
    CheckUserCallback -->|Yes| CheckResetRenderState{"UserCallback ==<br/>ImDrawCallback_ResetRenderState?"}
    CheckUserCallback -->|No| ComputeScissor
    
    CheckResetRenderState -->|Yes| ResetState["ImGui_ImplMetal_SetupRenderState(...)"]
    CheckResetRenderState -->|No| ExecuteCallback["pcmd->UserCallback(draw_list, pcmd)"]
    
    ResetState --> LoopDrawCmds
    ExecuteCallback --> LoopDrawCmds
    
    ComputeScissor["ImVec2 clip_min = (pcmd->ClipRect.xy - clip_off) * clip_scale<br/>ImVec2 clip_max = (pcmd->ClipRect.zw - clip_off) * clip_scale"] --> ClampScissor["Clamp to [0, fb_width/height]"]
    ClampScissor --> setScissorRect["[commandEncoder setScissorRect:<br/>MTLScissorRect{x, y, width, height}]"]
    setScissorRect --> setFragmentTexture["[commandEncoder setFragmentTexture:<br/>(__bridge id<MTLTexture>)(void*)(intptr_t)(pcmd->GetTexID()) atIndex:0]"]
    setFragmentTexture --> setVertexBufferOffset["[commandEncoder setVertexBufferOffset:<br/>(vertexBufferOffset + pcmd->VtxOffset * sizeof(ImDrawVert)) atIndex:0]"]
    setVertexBufferOffset --> drawIndexedPrimitives["[commandEncoder drawIndexedPrimitives:MTLPrimitiveTypeTriangle<br/>indexCount:pcmd->ElemCount indexType:(sizeof(ImDrawIdx)==2 ? Uint16 : Uint32)<br/>indexBuffer:indexBuffer.buffer indexBufferOffset:...]"]
    
    drawIndexedPrimitives --> LoopDrawCmds
    LoopDrawCmds --> LoopDrawLists
    LoopDrawLists --> End["Return"]
```

**Sources:** [backends/imgui_impl_metal.mm:223-322]()

### Scissor Rectangle Handling

The backend transforms `pcmd->ClipRect` from display space to framebuffer space at [backends/imgui_impl_metal.mm:286-308]():

1. **Apply DisplayPos offset**: `ImVec2 clip_min = (pcmd->ClipRect.xy - clip_off.xy) * clip_scale` where `clip_off = draw_data->DisplayPos`
2. **Scale by FramebufferScale**: `clip_scale = draw_data->FramebufferScale` (typically 2.0 on retina)
3. **Clamp to framebuffer bounds**: 
   - `if (clip_min.x < 0.0f) { clip_min.x = 0.0f; }`
   - `if (clip_max.x > fb_width) { clip_max.x = (float)fb_width; }`
4. **Skip if empty**: `if (clip_max.x <= clip_min.x || clip_max.y <= clip_min.y) continue;`
5. **Set scissor**: `[commandEncoder setScissorRect:MTLScissorRect{(NSUInteger)clip_min.x, (NSUInteger)clip_min.y, (NSUInteger)(clip_max.x - clip_min.x), (NSUInteger)(clip_max.y - clip_min.y)}]`
6. **Skip if no elements**: `if (pcmd->ElemCount == 0) continue;`

**Sources:** [backends/imgui_impl_metal.mm:286-308]()

## Metal C++ API Support

The backend provides C++ API bindings when `IMGUI_IMPL_METAL_CPP` is defined, allowing use with the metal-cpp library without Objective-C.

**C++ API Wrapper Pattern**

```mermaid
graph LR
    subgraph "Metal_CPP_API"
        ImGui_ImplMetal_Init_CPP["bool ImGui_ImplMetal_Init(MTL::Device* device)"]
        ImGui_ImplMetal_NewFrame_CPP["void ImGui_ImplMetal_NewFrame(MTL::RenderPassDescriptor*)"]
        ImGui_ImplMetal_RenderDrawData_CPP["void ImGui_ImplMetal_RenderDrawData(MTL::CommandBuffer*,<br/>MTL::RenderCommandEncoder*)"]
        ImGui_ImplMetal_CreateDeviceObjects_CPP["bool ImGui_ImplMetal_CreateDeviceObjects(MTL::Device*)"]
    end
    
    subgraph "Bridge_Cast"
        BridgeCast["(__bridge id<MTLDevice>)(device)<br/>(__bridge MTLRenderPassDescriptor*)(renderPassDescriptor)<br/>(__bridge id<MTLCommandBuffer>)(commandBuffer)<br/>(__bridge id<MTLRenderCommandEncoder>)(commandEncoder)"]
    end
    
    subgraph "ObjC_Implementation"
        ImGui_ImplMetal_Init_ObjC["bool ImGui_ImplMetal_Init(id<MTLDevice> device)"]
        ImGui_ImplMetal_NewFrame_ObjC["void ImGui_ImplMetal_NewFrame(MTLRenderPassDescriptor*)"]
        ImGui_ImplMetal_RenderDrawData_ObjC["void ImGui_ImplMetal_RenderDrawData(id<MTLCommandBuffer>,<br/>id<MTLRenderCommandEncoder>)"]
        ImGui_ImplMetal_CreateDeviceObjects_ObjC["bool ImGui_ImplMetal_CreateDeviceObjects(id<MTLDevice>)"]
    end
    
    ImGui_ImplMetal_Init_CPP --> BridgeCast
    ImGui_ImplMetal_NewFrame_CPP --> BridgeCast
    ImGui_ImplMetal_RenderDrawData_CPP --> BridgeCast
    ImGui_ImplMetal_CreateDeviceObjects_CPP --> BridgeCast
    
    BridgeCast --> ImGui_ImplMetal_Init_ObjC
    BridgeCast --> ImGui_ImplMetal_NewFrame_ObjC
    BridgeCast --> ImGui_ImplMetal_RenderDrawData_ObjC
    BridgeCast --> ImGui_ImplMetal_CreateDeviceObjects_ObjC
```

When `IMGUI_IMPL_METAL_CPP` is defined, the backend provides C++ API wrappers at [backends/imgui_impl_metal.mm:106-126]() that use `__bridge` casts to convert metal-cpp types (e.g., `MTL::Device*`) to Objective-C types (e.g., `id<MTLDevice>`) before calling the main Objective-C implementation.

**Sources:** [backends/imgui_impl_metal.mm:106-126](), [backends/imgui_impl_metal.h:54-76]()

## Metal 4 Backend

The `imgui_impl_metal4.mm/h` backend is a specialized renderer for Metal 4, which requires Apple Silicon and macOS 26+. It extends the Metal backend with Metal 4 specific features like `MTL4CommandQueue`, `MTL4RenderPassDescriptor`, and `MTL4RenderCommandEncoder`.

**Metal 4 Specific Features:**
- Uses `MTL4CommandQueue` for command buffer creation.
- `ImGui_ImplMetal4_Init` takes `id<MTL4CommandQueue>` and `framesInFlight` to manage per-frame-in-flight resources.
- `ImGui_ImplMetal4_NewFrame` takes `MTL4RenderPassDescriptor*` and `frameInFlightIndex`.
- `ImGui_ImplMetal4_RenderDrawData` takes `id<MTL4CommandBuffer>` and `id<MTL4RenderCommandEncoder>`.
- Constant buffers are managed per-frame-in-flight to avoid CPU-GPU synchronization issues.
- Uses `MTL4ArgumentTable` and `MTLResidencySet` for resource management.

**Metal 4 Backend Component Architecture**

```mermaid
graph TB
    subgraph "Public_API_Metal4"
        ImGui_ImplMetal4_Init["ImGui_ImplMetal4_Init(device, commandQueue, framesInFlight)"]
        ImGui_ImplMetal4_NewFrame["ImGui_ImplMetal4_NewFrame(renderPassDescriptor, frameInFlightIndex)"]
        ImGui_ImplMetal4_RenderDrawData["ImGui_ImplMetal4_RenderDrawData(drawData, commandBuffer, commandEncoder)"]
        ImGui_ImplMetal4_Shutdown["ImGui_ImplMetal4_Shutdown()"]
        ImGui_ImplMetal4_UpdateTexture["ImGui_ImplMetal4_UpdateTexture()"]
    end
    
    subgraph "Backend_State_Metal4"
        ImGui_ImplMetal4_Data["ImGui_ImplMetal4_Data<br/>stored in io.BackendRendererUserData"]
        SharedMetalContext4["MetalContext* SharedMetalContext"]
    end
    
    subgraph "MetalContext4_Members"
        device4["id&lt;MTLDevice&gt; device"]
        commandQueue4["id&lt;MTL4CommandQueue&gt; commandQueue"]
        depthStencilState4["id&lt;MTLDepthStencilState&gt; depthStencilState"]
        argumentTable4["id&lt;MTL4ArgumentTable&gt; argumentTable"]
        samplerStateLinear4["id&lt;MTLSamplerState&gt; samplerStateLinear"]
        samplerStateNearest4["id&lt;MTLSamplerState&gt; samplerStateNearest"]
        residencySet4["id&lt;MTLResidencySet&gt; residencySet"]
        framebufferDescriptor4["FramebufferDescriptor* framebufferDescriptor"]
        renderPipelineStateCache4["NSMutableDictionary* renderPipelineStateCache"]
        framesInFlight4["NSUInteger framesInFlight"]
        currentFrameSlot4["NSUInteger currentFrameSlot"]
        constantBuffers4["NSArray&lt;id&lt;MTLBuffer&gt;&gt;* constantBuffers"]
        constantBufferContentsArray4["ImGui_Metal4_ConstantData** constantBufferContentsArray"]
        bufferCaches4["NSMutableArray&lt;NSMutableArray&lt;MetalBuffer*&gt;*&gt;* bufferCaches"]
        bufferCacheLock4["NSObject* bufferCacheLock"]
        lastBufferCachePurge4["double lastBufferCachePurge"]
    end
    
    subgraph "Helper_Classes_Metal4"
        MetalBuffer4["@interface MetalBuffer<br/>@property id&lt;MTLBuffer&gt; buffer<br/>@property double lastReuseTime"]
        FramebufferDescriptor4["@interface FramebufferDescriptor<br/>@property sampleCount<br/>@property colorPixelFormat<br/>@property depthPixelFormat"]
        MetalTexture4["@interface MetalTexture<br/>@property id&lt;MTLTexture&gt; metalTexture"]
        ImGui_Metal4_ConstantData["struct ImGui_Metal4_ConstantData<br/>float ModelViewProjectionMatrix[4][4]"]
    end
    
    ImGui_ImplMetal4_Init --> ImGui_ImplMetal4_Data
    ImGui_ImplMetal4_Data --> SharedMetalContext4
    SharedMetalContext4 --> device4
    SharedMetalContext4 --> commandQueue4
    SharedMetalContext4 --> depthStencilState4
    SharedMetalContext4 --> argumentTable4
    SharedMetalContext4 --> samplerStateLinear4
    SharedMetalContext4 --> samplerStateNearest4
    SharedMetalContext4 --> residencySet4
    SharedMetalContext4 --> framebufferDescriptor4
    SharedMetalContext4 --> renderPipelineStateCache4
    SharedMetalContext4 --> framesInFlight4
    SharedMetalContext4 --> currentFrameSlot4
    SharedMetalContext4 --> constantBuffers4
    SharedMetalContext4 --> constantBufferContentsArray4
    SharedMetalContext4 --> bufferCaches4
    SharedMetalContext4 --> bufferCacheLock4
    SharedMetalContext4 --> lastBufferCachePurge4
    
    bufferCaches4 --> MetalBuffer4
    renderPipelineStateCache4 --> FramebufferDescriptor4
    ImGui_ImplMetal4_UpdateTexture --> MetalTexture4
    constantBuffers4 --> ImGui_Metal4_ConstantData
```

**Sources:** [backends/imgui_impl_metal4.mm:90-96](), [backends/imgui_impl_metal4.mm:43-88]()

### Metal 4 Initialization

The `ImGui_ImplMetal4_Init()` function at [backends/imgui_impl_metal4.mm:107-110]() (C++ API) or [backends/imgui_impl_metal4.mm:137-138]() (ObjC API) performs the initialization for Metal 4. It takes `id<MTLDevice> device`, `id<MTL4CommandQueue> commandQueue`, and `int framesInFlight`. The `framesInFlight` parameter is crucial for sizing per-frame-in-flight resources like constant buffers and vertex/index buffer caches, ensuring the CPU doesn't overwrite data the GPU is still using.

**Sources:** [backends/imgui_impl_metal4.mm:107-110](), [backends/imgui_impl_metal4.mm:137-138]()

### Metal 4 C++ API Support

Similar to the regular Metal backend, the Metal 4 backend also provides C++ API bindings when `IMGUI_IMPL_METAL_CPP` is defined. These wrappers use `__bridge` casts to convert metal-cpp types (e.g., `MTL::Device*`, `MTL4::CommandQueue*`) to Objective-C types before calling the main Objective-C implementation.

**Sources:** [backends/imgui_impl_metal4.mm:103-131](), [backends/imgui_impl_metal4.h:62-83]()

## Integration with Platform Backends

The Metal backend is a pure renderer and requires a platform backend for window management and input handling. Common pairings:

| Platform Backend | File | Use Case |
|-----------------|------|----------|
| OSX | `imgui_impl_osx.mm` | macOS native Cocoa/AppKit applications |
| GLFW | `imgui_impl_glfw.cpp` | Cross-platform windowing with GLFW (macOS, iOS) |
| SDL2/SDL3 | `imgui_impl_sdl2.cpp` / `imgui_impl_sdl3.cpp` | Cross-platform windowing with SDL (macOS, iOS) |

**Typical Integration Pattern (macOS with SDL3 + Metal 4)**

```mermaid
sequenceDiagram
    participant App as Application (main.mm)
    participant ImGui_ImplSDL3_InitForMetal
    participant ImGui_ImplMetal4_Init
    participant ImGui_NewFrame
    participant ImGui_Render
    participant ImGui_ImplMetal4_RenderDrawData
    
    App->>ImGui_ImplMetal4_Init: ImGui_ImplMetal4_Init(layer.device, commandQueue, FRAMES_IN_FLIGHT)
    App->>ImGui_ImplSDL3_InitForMetal: ImGui_ImplSDL3_InitForMetal(window)
    
    loop Each Frame
        App->>ImGui_ImplSDL3_InitForMetal: SDL_PollEvent(&event) -> ImGui_ImplSDL3_ProcessEvent(&event)
        App->>ImGui_ImplMetal4_Init: ImGui_ImplMetal4_NewFrame(renderPassDescriptor, frameInFlightIndex)
        App->>ImGui_NewFrame: ImGui::NewFrame()
        
        Note over App: ImGui::Text("Hello"), ImGui::Button("Click"), etc.
        
        App->>ImGui_Render: ImGui::Render()
        ImGui_Render-->>App: ImDrawData* draw_data = ImGui::GetDrawData()
        
        Note over App: id<MTL4CommandBuffer> commandBuffer = [commandQueue commandBuffer]<br/>id<MTL4RenderCommandEncoder> renderEncoder =<br/>[commandBuffer renderCommandEncoderWithDescriptor:renderPassDescriptor]
        
        App->>ImGui_ImplMetal4_RenderDrawData: ImGui_ImplMetal4_RenderDrawData(draw_data,<br/>commandBuffer, renderEncoder)
        
        Note over App: [renderEncoder endEncoding]<br/>[commandBuffer presentDrawable:drawable]<br/>[commandBuffer commit]
    end
    
    App->>ImGui_ImplMetal4_Init: ImGui_ImplMetal4_Shutdown()
    App->>ImGui_ImplSDL3_InitForMetal: ImGui_ImplSDL3_Shutdown()
```

**Sources:** [examples/example_sdl3_metal4/main.mm:92-93]()

## Advanced Topics

### Render Pass Integration

The backend requires an active Metal render pass encoder. The application is responsible for:
1. Creating and configuring `MTLRenderPassDescriptor` (or `MTL4RenderPassDescriptor` for Metal 4)
2. Beginning render pass with `renderCommandEncoderWithDescriptor:`
3. Calling `ImGui_ImplMetal_RenderDrawData()` (or `ImGui_ImplMetal4_RenderDrawData()`) within the render pass
4. Ending render pass after Dear ImGui rendering

The `MTLRenderPassDescriptor` passed to `NewFrame()` determines the pipeline state cache key.

**Sources:** [backends/imgui_impl_metal.mm:165-176](), [backends/imgui_impl_metal4.mm:139-140]()

### Multi-Viewport Support

The backend supports Dear ImGui's multi-viewport feature through pipeline state caching. Each viewport may have different framebuffer configurations, and the cache ensures pipelines are created once per unique configuration rather than per viewport.

**Sources:** [backends/imgui_impl_metal.mm:241-251]()

### Performance Characteristics

| Operation | Cost | Optimization |
|-----------|------|--------------|
| Pipeline state lookup | O(1) dictionary lookup | Cache hit rate typically >99% |
| Buffer allocation | Expensive | Reuse buffers via `bufferCache` (Metal) or `bufferCaches` (Metal 4) |
| Vertex/index upload | Memory copy | Single contiguous upload per frame |
| Texture upload | GPU transfer | Only on WantCreate/WantUpdate status |

The buffer cache purges unused buffers after 1 second to prevent unbounded memory growth. For Metal 4, `bufferCaches` is an array of caches, one per frame-in-flight, to handle multi-buffered rendering more efficiently.

**Sources:** [backends/imgui_impl_metal.mm:324-354](), [backends/imgui_impl_metal.mm:343-350](), [backends/imgui_impl_metal4.mm:81]()

---

