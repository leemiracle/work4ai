<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page DirectX Backends · fetched 2026-11-12 -->

# DirectX Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/imgui_impl_dx10.cpp
- backends/imgui_impl_dx10.h
- backends/imgui_impl_dx11.cpp
- backends/imgui_impl_dx11.h
- backends/imgui_impl_dx12.cpp
- backends/imgui_impl_dx12.h
- backends/imgui_impl_dx9.cpp
- backends/imgui_impl_dx9.h

</details>



This page documents the DirectX renderer backends for Dear ImGui, covering DirectX 9, 10, 11, and 12 implementations. These backends translate `ImDrawData` into DirectX graphics commands, handling vertex/index buffer management, shader setup, texture binding, and render state configuration.

For information about platform backends (Win32, etc.), see [Platform Backends](#3.2). For general backend architecture concepts, see [Backend Architecture](#3.1). For other renderer backends (Vulkan, OpenGL, Metal), see [Renderer Backends](#3.3).

## Overview

Dear ImGui provides four DirectX renderer backends, each targeting a specific DirectX API generation:

| Backend | File | Primary Use Case | Complexity |
|---------|------|-----------------|------------|
| DirectX 12 | `imgui_impl_dx12.cpp` | Modern Windows applications, explicit GPU control | High |
| DirectX 11 | `imgui_impl_dx11.cpp` | General Windows development, mature API | Medium |
| DirectX 10 | `imgui_impl_dx10.cpp` | Legacy support, similar to DX11 | Medium |
| DirectX 9 | `imgui_impl_dx9.cpp` | Legacy applications, fixed-function pipeline | Low |

All DirectX backends implement:
- `ImGuiBackendFlags_RendererHasVtxOffset` - Large mesh support (64k+ vertices)
- `ImGuiBackendFlags_RendererHasTextures` - Dynamic font atlas updates
- User texture binding via DirectX texture handles

Sources: [backends/imgui_impl_dx12.cpp:1-60](), [backends/imgui_impl_dx11.cpp:1-43](), [backends/imgui_impl_dx10.cpp:1-40](), [backends/imgui_impl_dx9.cpp:1-42]()

## Common Architecture Pattern

### Backend Lifecycle

All DirectX backends follow a consistent initialization and rendering pattern:

```mermaid
graph TD
    Init["Init()<br/>Create device objects,<br/>shaders, samplers"]
    NewFrame["NewFrame()<br/>Prepare for new frame"]
    UserCode["User UI Code<br/>ImGui::Text(), etc."]
    Render["ImGui::Render()<br/>Generate ImDrawData"]
    RenderDrawData["RenderDrawData()<br/>Submit to DirectX"]
    Shutdown["Shutdown()<br/>Release resources"]
    
    Init --> NewFrame
    NewFrame --> UserCode
    UserCode --> Render
    Render --> RenderDrawData
    RenderDrawData --> NewFrame
    NewFrame -.->|"On exit"| Shutdown
    
    style Init fill:#f9f9f9
    style RenderDrawData fill:#f9f9f9
    style Shutdown fill:#f9f9f9
```

Sources: [backends/imgui_impl_dx12.cpp:726-780](), [backends/imgui_impl_dx11.cpp:384-429]()

### Common Backend Data Structure

Each backend maintains state in a dedicated structure stored in `io.BackendRendererUserData`:

```mermaid
graph LR
    subgraph "Backend State Pattern"
        ImGuiIO["ImGuiIO"]
        BackendData["ImGui_ImplDXXX_Data"]
        Device["ID3DXXDevice*"]
        Buffers["Vertex/Index Buffers"]
        Shaders["Shaders/Pipeline"]
        Resources["Render Resources"]
        
        ImGuiIO -->|"BackendRendererUserData"| BackendData
        BackendData --> Device
        BackendData --> Buffers
        BackendData --> Shaders
        BackendData --> Resources
    end
```

Sources: [backends/imgui_impl_dx12.cpp:92-120](), [backends/imgui_impl_dx11.cpp:69-88](), [backends/imgui_impl_dx10.cpp:67-85](), [backends/imgui_impl_dx9.cpp:57-67]()

### Vertex and Index Buffer Management

All backends dynamically resize vertex and index buffers as needed:

```mermaid
graph TD
    CheckSize["Check if buffers<br/>large enough for<br/>draw_data->TotalVtxCount"]
    CreateNew["Create new larger buffers<br/>+5000 vertices<br/>+10000 indices"]
    MapMemory["Map GPU memory<br/>for CPU access"]
    CopyData["Copy vertex/index data<br/>from ImDrawList"]
    UnmapMemory["Unmap GPU memory"]
    
    CheckSize -->|"Too small"| CreateNew
    CheckSize -->|"Large enough"| MapMemory
    CreateNew --> MapMemory
    MapMemory --> CopyData
    CopyData --> UnmapMemory
```

Sources: [backends/imgui_impl_dx12.cpp:226-267](), [backends/imgui_impl_dx11.cpp:178-202]()

## DirectX 12 Backend

### Architecture and Initialization

DirectX 12 is the most complex backend due to its explicit resource management model. It requires descriptor heaps, command allocators, fences, and explicit synchronization.

**Title: DX12 Backend Component Structure**
```mermaid
graph TB
    subgraph InitializationStructure["Initialization Structure"]
        InitInfo["ImGui_ImplDX12_InitInfo"]
        
        Device["Device<br/>ID3D12Device*"]
        Queue["CommandQueue<br/>ID3D12CommandQueue*"]
        FrameCount["NumFramesInFlight<br/>int"]
        RTVFmt["RTVFormat<br/>DXGI_FORMAT"]
        DSVFmt["DSVFormat<br/>DXGI_FORMAT"]
        AllocFn["SrvDescriptorAllocFn<br/>callback"]
        FreeFn["SrvDescriptorFreeFn<br/>callback"]
        
        InitInfo --> Device
        InitInfo --> Queue
        InitInfo --> FrameCount
        InitInfo --> RTVFmt
        InitInfo --> DSVFmt
        InitInfo --> AllocFn
        InitInfo --> FreeFn
    end
    
    subgraph BackendState["ImGui_ImplDX12_Data"]
        BD["Backend Data"]
        
        PipelineLinear["pPipelineStateLinear<br/>ID3D12PipelineState*"]
        PipelineNearest["pPipelineStateNearest<br/>ID3D12PipelineState*"]
        RootSigLinear["pRootSignatureLinear<br/>ID3D12RootSignature*"]
        RootSigNearest["pRootSignatureNearest<br/>ID3D12RootSignature*"]
        FrameRes["pFrameResources<br/>ImGui_ImplDX12_RenderBuffers[]"]
        Fence["Fence<br/>ID3D12Fence*"]
        TexCmdList["pTexCmdList<br/>ID3D12GraphicsCommandList*"]
        TexCmdAlloc["pTexCmdAllocator<br/>ID3D12CommandAllocator*"]
        TexUploadBuf["pTexUploadBuffer<br/>ID3D12Resource*"]
        
        BD --> PipelineLinear
        BD --> PipelineNearest
        BD --> RootSigLinear
        BD --> RootSigNearest
        BD --> FrameRes
        BD --> Fence
        BD --> TexCmdList
        BD --> TexCmdAlloc
        BD --> TexUploadBuf
    end
```

The backend maintains separate pipeline states and root signatures for linear and nearest sampling modes, introduced to support different texture filtering requirements:

**Title: DX12 Descriptor Allocation Flow**
```mermaid
graph TD
    App["Application Code"]
    InitInfo["ImGui_ImplDX12_InitInfo"]
    Backend["ImGui_ImplDX12_UpdateTexture"]
    AllocCallback["SrvDescriptorAllocFn"]
    DescHeap["Application's<br/>Descriptor Heap"]
    
    App -->|"1. Set callback"| InitInfo
    Backend -->|"2. Need descriptor"| AllocCallback
    AllocCallback -->|"3. Invoke"| DescHeap
    DescHeap -->|"4. Return CPU/GPU handles"| Backend
    Backend -->|"5. CreateShaderResourceView<br/>at CPU handle"| DescHeap
    Backend -->|"6. Store GPU handle<br/>as ImTextureID"| Backend
```

Sources: [backends/imgui_impl_dx12.h:33-54](), [backends/imgui_impl_dx12.cpp:92-122]()

### Root Signature and Pipeline State

DX12 uses two separate pipelines to support both linear and nearest texture sampling:

**Title: DX12 Root Signature Layout**
```mermaid
graph LR
    RootSig["D3D12_ROOT_SIGNATURE_DESC"]
    
    Param0["Root Parameter 0<br/>32BitConstants<br/>16 floats<br/>mvp matrix"]
    Param1["Root Parameter 1<br/>DescriptorTable<br/>1 SRV range<br/>texture"]
    
    StaticSampler["Static Sampler<br/>register s0<br/>LINEAR or NEAREST"]
    
    RootSig --> Param0
    RootSig --> Param1
    RootSig --> StaticSampler
```

The root signature defines two parameters:
- Parameter 0: Root constants for the 4x4 projection matrix (16 float values)
- Parameter 1: Descriptor table with a single SRV for the texture

The static sampler is configured at root signature creation time, which is why the backend maintains two separate root signatures (`pRootSignatureLinear` and `pRootSignatureNearest`).

Sources: [backends/imgui_impl_dx12.cpp:587-642]()

### Descriptor Management

DX12 requires CPU and GPU descriptor handles for texture access. The backend uses application-provided allocator callbacks:

```mermaid
graph TD
    CreateTex["ImGui_ImplDX12_UpdateTexture()<br/>WantCreate"]
    AllocDesc["Call SrvDescriptorAllocFn<br/>Get CPU/GPU handles"]
    CreateResource["Create ID3D12Resource<br/>in DEFAULT heap"]
    CreateSRV["CreateShaderResourceView<br/>at allocated descriptor"]
    UploadData["Upload texture data<br/>via staging buffer"]
    SetTexID["Set tex->TexID to<br/>GPU descriptor handle"]
    
    CreateTex --> AllocDesc
    AllocDesc --> CreateResource
    CreateResource --> CreateSRV
    CreateSRV --> UploadData
    UploadData --> SetTexID
```

The texture handle used as `ImTextureID` is actually the `D3D12_GPU_DESCRIPTOR_HANDLE` cast to `ImTextureID`:

```mermaid
graph LR
    TexData["ImTextureData"]
    BackendTex["ImGui_ImplDX12_Texture"]
    CPUHandle["D3D12_CPU_DESCRIPTOR_HANDLE<br/>hFontSrvCpuDescHandle"]
    GPUHandle["D3D12_GPU_DESCRIPTOR_HANDLE<br/>hFontSrvGpuDescHandle"]
    TexID["ImTextureID<br/>(TexID = GPU handle)"]
    
    TexData -->|"BackendUserData"| BackendTex
    BackendTex --> CPUHandle
    BackendTex --> GPUHandle
    GPUHandle -->|"Cast to ImTextureID"| TexID
    TexData -->|"TexID"| TexID
```

Sources: [backends/imgui_impl_dx12.cpp:82-89](), [backends/imgui_impl_dx12.cpp:369-462]()

### Synchronization and Frame Resources

DX12 uses fences for GPU/CPU synchronization and maintains per-frame resources:

```mermaid
graph TD
    subgraph "Frame Resources Management"
        FrameArray["RenderBuffers[NumFramesInFlight]"]
        CurrentFrame["frameIndex % NumFramesInFlight"]
        Frame0["Frame 0:<br/>VertexBuffer<br/>IndexBuffer"]
        Frame1["Frame 1:<br/>VertexBuffer<br/>IndexBuffer"]
        Frame2["Frame 2:<br/>VertexBuffer<br/>IndexBuffer"]
        
        FrameArray --> Frame0
        FrameArray --> Frame1
        FrameArray --> Frame2
        CurrentFrame -.->|"Select"| Frame1
    end
    
    subgraph "Synchronization"
        Fence["ID3D12Fence"]
        FenceValue["FenceLastSignaledValue"]
        Signal["Signal after<br/>command submission"]
        Wait["Wait before reusing<br/>frame resources"]
        
        Fence --> FenceValue
        Signal --> FenceValue
        Wait --> Fence
    end
```

Sources: [backends/imgui_impl_dx12.cpp:129-136](), [backends/imgui_impl_dx12.cpp:220-224]()

### Render State Setup

DX12 render state configuration involves setting the pipeline, root signature, viewport, and vertex/index buffers:

**Title: DX12 Render State Setup Sequence**
```mermaid
graph TD
    Setup["ImGui_ImplDX12_SetupRenderState"]
    
    Viewport["RSSetViewports<br/>DisplaySize * FramebufferScale"]
    CalcMVP["Calculate MVP matrix<br/>Orthographic projection"]
    PushConstants["SetGraphicsRoot32BitConstants<br/>16 floats to root param 0"]
    
    SelectSampler["Select sampler mode"]
    SetPipeline["SetPipelineState<br/>Linear or Nearest"]
    SetRootSig["SetGraphicsRootSignature<br/>Corresponding root signature"]
    
    SetVB["IASetVertexBuffers<br/>VertexBuffer from frame resources"]
    SetIB["IASetIndexBuffer<br/>IndexBuffer R16 or R32"]
    SetTopology["IASetPrimitiveTopology<br/>D3D_PRIMITIVE_TOPOLOGY_TRIANGLELIST"]
    SetBlend["OMSetBlendFactor<br/>0,0,0,0"]
    
    Setup --> Viewport
    Setup --> CalcMVP
    CalcMVP --> PushConstants
    Setup --> SelectSampler
    SelectSampler --> SetPipeline
    SelectSampler --> SetRootSig
    Setup --> SetVB
    Setup --> SetIB
    Setup --> SetTopology
    Setup --> SetBlend
```

The projection matrix is computed from `draw_data->DisplayPos` and `draw_data->DisplaySize` to create an orthographic projection that maps ImGui's coordinate space to normalized device coordinates:

```
float mvp[4][4] = {
    { 2.0f/(R-L),   0.0f,         0.0f,  0.0f },
    { 0.0f,         2.0f/(T-B),   0.0f,  0.0f },
    { 0.0f,         0.0f,         0.5f,  0.0f },
    { (R+L)/(L-R),  (T+B)/(B-T),  0.5f,  1.0f }
}
```

Sources: [backends/imgui_impl_dx12.cpp:164-213]()

### Texture Upload Pipeline

DX12 texture uploads use a dedicated command allocator and list, with a reusable staging buffer:

```mermaid
graph TD
    UpdateTex["ImGui_ImplDX12_UpdateTexture()"]
    CheckBuffer["Check pTexUploadBuffer size"]
    CreateBuffer["Create/grow staging buffer<br/>UPLOAD heap"]
    MapBuffer["Map staging buffer"]
    CopyToStaging["Copy pixel data<br/>to staging buffer"]
    ResetCmd["Reset command allocator"]
    RecordCopy["Record CopyTextureRegion<br/>from staging to target"]
    ExecuteCmd["ExecuteCommandLists"]
    Wait["Wait on fence"]
    
    UpdateTex --> CheckBuffer
    CheckBuffer -->|"Too small"| CreateBuffer
    CheckBuffer -->|"OK"| MapBuffer
    CreateBuffer --> MapBuffer
    MapBuffer --> CopyToStaging
    CopyToStaging --> ResetCmd
    ResetCmd --> RecordCopy
    RecordCopy --> ExecuteCmd
    ExecuteCmd --> Wait
```

Sources: [backends/imgui_impl_dx12.cpp:110-115](), [backends/imgui_impl_dx12.cpp:369-550]()

## DirectX 11 Backend

### Architecture

DirectX 11 is simpler than DX12 due to its implicit resource management and immediate context model. The backend uses a single device context for all operations:

**Title: DX11 Backend State Structure**
```mermaid
graph TB
    BackendData["ImGui_ImplDX11_Data"]
    
    subgraph DeviceObjects["Device Objects"]
        Device["pd3dDevice<br/>ID3D11Device*"]
        Context["pd3dDeviceContext<br/>ID3D11DeviceContext*"]
    end
    
    subgraph Buffers["Buffers"]
        VB["pVB<br/>ID3D11Buffer*<br/>Dynamic vertex buffer"]
        IB["pIB<br/>ID3D11Buffer*<br/>Dynamic index buffer"]
        CB["pVertexConstantBuffer<br/>ID3D11Buffer*<br/>Projection matrix"]
        VBSize["VertexBufferSize<br/>int"]
        IBSize["IndexBufferSize<br/>int"]
    end
    
    subgraph Shaders["Shaders"]
        VS["pVertexShader<br/>ID3D11VertexShader*"]
        PS["pPixelShader<br/>ID3D11PixelShader*"]
        IL["pInputLayout<br/>ID3D11InputLayout*"]
    end
    
    subgraph States["Render States"]
        SamplerL["pTexSamplerLinear<br/>ID3D11SamplerState*"]
        SamplerN["pTexSamplerNearest<br/>ID3D11SamplerState*"]
        Rasterizer["pRasterizerState<br/>ID3D11RasterizerState*"]
        Blend["pBlendState<br/>ID3D11BlendState*"]
        DepthStencil["pDepthStencilState<br/>ID3D11DepthStencilState*"]
    end
    
    BackendData --> DeviceObjects
    BackendData --> Buffers
    BackendData --> Shaders
    BackendData --> States
```

Sources: [backends/imgui_impl_dx11.cpp:70-90]()

### Shader Compilation

DX11 compiles HLSL shaders at runtime using `D3DCompile()`. The vertex shader transforms vertices using a constant buffer projection matrix:

**Title: DX11 Shader and Input Layout**
```mermaid
graph TB
    CreateDeviceObjects["ImGui_ImplDX11_CreateDeviceObjects"]
    
    subgraph VertexShader["Vertex Shader"]
        VSSRC["HLSL Source<br/>Embedded in code"]
        VSCompile["D3DCompile<br/>Target: vs_4_0"]
        VSCreate["CreateVertexShader"]
        VSBlob["Shader bytecode blob"]
        
        VSSRC --> VSCompile
        VSCompile --> VSBlob
        VSBlob --> VSCreate
    end
    
    subgraph InputLayout["Input Layout"]
        ILDesc["D3D11_INPUT_ELEMENT_DESC[3]"]
        Pos["POSITION<br/>R32G32_FLOAT<br/>offset 0"]
        UV["TEXCOORD<br/>R32G32_FLOAT<br/>offset 8"]
        Color["COLOR<br/>R8G8B8A8_UNORM<br/>offset 16"]
        ILCreate["CreateInputLayout<br/>using VS bytecode"]
        
        ILDesc --> Pos
        ILDesc --> UV
        ILDesc --> Color
        VSBlob --> ILCreate
        ILDesc --> ILCreate
    end
    
    subgraph PixelShader["Pixel Shader"]
        PSSRC["HLSL Source<br/>Embedded in code"]
        PSCompile["D3DCompile<br/>Target: ps_4_0"]
        PSCreate["CreatePixelShader"]
        
        PSSRC --> PSCompile
        PSCompile --> PSCreate
    end
    
    CreateDeviceObjects --> VertexShader
    CreateDeviceObjects --> InputLayout
    CreateDeviceObjects --> PixelShader
```

The input layout matches the `ImDrawVert` structure:
- `POSITION`: 2D position (8 bytes)
- `TEXCOORD`: UV coordinates (8 bytes)  
- `COLOR`: RGBA color packed as 4 bytes

Sources: [backends/imgui_impl_dx11.cpp:332-476]()

### Texture Management

DX11 uses `ID3D11ShaderResourceView*` directly as `ImTextureID`:

```mermaid
graph LR
    ImTextureData["ImTextureData"]
    BackendTex["ImGui_ImplDX11_Texture"]
    Texture["ID3D11Texture2D*<br/>pTexture"]
    SRV["ID3D11ShaderResourceView*<br/>pTextureView"]
    
    ImTextureData -->|"BackendUserData"| BackendTex
    BackendTex --> Texture
    BackendTex --> SRV
    SRV -->|"Cast to ImTextureID"| ImTextureData
```

Texture updates use `Map()`/`Unmap()` for dynamic updates or `UpdateSubresource()` for initial creation:

```mermaid
graph TD
    UpdateTex["ImGui_ImplDX11_UpdateTexture()"]
    CheckStatus["Check tex->Status"]
    CreateNew["WantCreate:<br/>CreateTexture2D<br/>CreateShaderResourceView"]
    UpdateExisting["WantUpdate:<br/>Map resource<br/>Copy pixel data<br/>Unmap resource"]
    SetStatus["Set Status = OK"]
    
    UpdateTex --> CheckStatus
    CheckStatus -->|"WantCreate"| CreateNew
    CheckStatus -->|"WantUpdate"| UpdateExisting
    CreateNew --> SetStatus
    UpdateExisting --> SetStatus
```

Sources: [backends/imgui_impl_dx11.cpp:63-67](), [backends/imgui_impl_dx11.cpp:241-330]()

### Render Pipeline

DX11 render state setup involves mapping the constant buffer, configuring the input assembler, setting shaders, and configuring output merger states:

**Title: DX11 Render State Configuration**
```mermaid
graph TD
    Setup["ImGui_ImplDX11_SetupRenderState"]
    
    subgraph ViewportAndProjection["Viewport and Projection"]
        Viewport["RSSetViewports<br/>D3D11_VIEWPORT"]
        MapCB["Map pVertexConstantBuffer<br/>D3D11_MAP_WRITE_DISCARD"]
        WriteMVP["Write projection matrix<br/>VERTEX_CONSTANT_BUFFER_DX11"]
        UnmapCB["Unmap constant buffer"]
        
        Viewport
        MapCB --> WriteMVP
        WriteMVP --> UnmapCB
    end
    
    subgraph InputAssembler["Input Assembler"]
        SetIL["IASetInputLayout<br/>pInputLayout"]
        SetVB["IASetVertexBuffers<br/>pVB, stride=sizeof(ImDrawVert)"]
        SetIB["IASetIndexBuffer<br/>pIB, R16_UINT or R32_UINT"]
        SetTopology["IASetPrimitiveTopology<br/>D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST"]
    end
    
    subgraph ShaderStages["Shader Stages"]
        SetVS["VSSetShader<br/>pVertexShader"]
        SetVSCB["VSSetConstantBuffers<br/>pVertexConstantBuffer"]
        SetPS["PSSetShader<br/>pPixelShader"]
        SetPSSampler["PSSetSamplers<br/>pTexSamplerLinear"]
        ClearGS["GSSetShader(NULL)"]
        ClearHS["HSSetShader(NULL)"]
        ClearDS["DSSetShader(NULL)"]
        ClearCS["CSSetShader(NULL)"]
    end
    
    subgraph OutputMerger["Output Merger"]
        SetBlend["OMSetBlendState<br/>pBlendState<br/>blend_factor=0,0,0,0"]
        SetDepth["OMSetDepthStencilState<br/>pDepthStencilState"]
    end
    
    subgraph Rasterizer["Rasterizer"]
        SetRS["RSSetState<br/>pRasterizerState"]
    end
    
    Setup --> ViewportAndProjection
    Setup --> InputAssembler
    Setup --> ShaderStages
    Setup --> OutputMerger
    Setup --> Rasterizer
```

The backend explicitly clears geometry, hull, domain, and compute shader stages to ensure no unexpected shaders are active. The blend state is configured for alpha blending with `SrcAlpha` and `InvSrcAlpha` factors.

Sources: [backends/imgui_impl_dx11.cpp:105-160]()

### Sampler State Management

As of version 1.92, DX11 backend supports both linear and nearest texture sampling. The sampler state objects are created during device object initialization:

**Title: DX11 Sampler State Configuration**
```mermaid
graph LR
    CreateSamplers["Create Sampler States"]
    
    subgraph LinearSampler["Linear Sampler"]
        LinearDesc["D3D11_SAMPLER_DESC"]
        LinearFilter["Filter: D3D11_FILTER_MIN_MAG_MIP_LINEAR"]
        LinearWrap["AddressMode: D3D11_TEXTURE_ADDRESS_CLAMP"]
        CreateLinear["CreateSamplerState<br/>pTexSamplerLinear"]
        
        LinearDesc --> LinearFilter
        LinearDesc --> LinearWrap
        LinearDesc --> CreateLinear
    end
    
    subgraph NearestSampler["Nearest Sampler"]
        NearestDesc["D3D11_SAMPLER_DESC"]
        NearestFilter["Filter: D3D11_FILTER_MIN_MAG_MIP_POINT"]
        NearestWrap["AddressMode: D3D11_TEXTURE_ADDRESS_CLAMP"]
        CreateNearest["CreateSamplerState<br/>pTexSamplerNearest"]
        
        NearestDesc --> NearestFilter
        NearestDesc --> NearestWrap
        NearestDesc --> CreateNearest
    end
    
    CreateSamplers --> LinearSampler
    CreateSamplers --> NearestSampler
```

The default sampler used during render is `pTexSamplerLinear`. Applications can change the sampler via the `ImGui_ImplDX11_RenderState` structure exposed in callbacks.

Sources: [backends/imgui_impl_dx11.cpp:478-522]()

## DirectX 10 Backend

The DirectX 10 backend is architecturally similar to DirectX 11, providing compatibility with Windows Vista systems. It uses the `ID3D10*` interface family instead of `ID3D11*`.

### Key Differences from DX11

**Title: DX10 vs DX11 API Comparison**
```mermaid
graph TB
    subgraph DX10API["DirectX 10 API"]
        Device10["ID3D10Device<br/>Combined device/context"]
        Buffer10["ID3D10Buffer"]
        Shader10["ID3D10VertexShader<br/>ID3D10PixelShader"]
        SRV10["ID3D10ShaderResourceView"]
        Sampler10["ID3D10SamplerState"]
        States10["ID3D10BlendState<br/>ID3D10RasterizerState<br/>ID3D10DepthStencilState"]
    end
    
    subgraph DX11API["DirectX 11 API"]
        Device11["ID3D11Device<br/>+ID3D11DeviceContext"]
        Buffer11["ID3D11Buffer"]
        Shader11["ID3D11VertexShader<br/>ID3D11PixelShader"]
        SRV11["ID3D11ShaderResourceView"]
        Sampler11["ID3D11SamplerState"]
        States11["ID3D11BlendState<br/>ID3D11RasterizerState<br/>ID3D11DepthStencilState"]
    end
    
    Device10 -.->|"Unified interface"| Device11
    Buffer10 -.->|"Same semantics"| Buffer11
    Shader10 -.->|"Same HLSL"| Shader11
    SRV10 -.->|"Same usage"| SRV11
```

The main difference is that DX10 combines device and context into a single `ID3D10Device` interface, while DX11 separates them. The rendering logic and shader code are otherwise identical.

**Title: DX10 Backend Structure**
```mermaid
graph TB
    BackendData["ImGui_ImplDX10_Data"]
    
    Device["pd3dDevice<br/>ID3D10Device*"]
    Factory["pFactory<br/>IDXGIFactory*"]
    
    VB["pVB<br/>ID3D10Buffer*"]
    IB["pIB<br/>ID3D10Buffer*"]
    VBSize["VertexBufferSize"]
    IBSize["IndexBufferSize"]
    
    VS["pVertexShader<br/>ID3D10VertexShader*"]
    PS["pPixelShader<br/>ID3D10PixelShader*"]
    IL["pInputLayout<br/>ID3D10InputLayout*"]
    CB["pVertexConstantBuffer<br/>ID3D10Buffer*"]
    
    SamplerL["pTexSamplerLinear<br/>ID3D10SamplerState*"]
    SamplerN["pTexSamplerNearest<br/>ID3D10SamplerState*"]
    RS["pRasterizerState<br/>ID3D10RasterizerState*"]
    BS["pBlendState<br/>ID3D10BlendState*"]
    DSS["pDepthStencilState<br/>ID3D10DepthStencilState*"]
    
    BackendData --> Device
    BackendData --> Factory
    BackendData --> VB
    BackendData --> IB
    BackendData --> VS
    BackendData --> PS
    BackendData --> IL
    BackendData --> CB
    BackendData --> SamplerL
    BackendData --> SamplerN
    BackendData --> RS
    BackendData --> BS
    BackendData --> DSS
```

Sources: [backends/imgui_impl_dx10.cpp:68-87](), [backends/imgui_impl_dx10.cpp:102-160]()

## DirectX 9 Backend

### Fixed-Function Pipeline

DirectX 9 uses the legacy fixed-function pipeline instead of programmable shaders. The backend configures the pipeline through render states, texture stage states, and transform matrices:

**Title: DX9 Backend State Structure**
```mermaid
graph TB
    BackendData["ImGui_ImplDX9_Data"]
    
    Device["pd3dDevice<br/>LPDIRECT3DDEVICE9"]
    VB["pVB<br/>LPDIRECT3DVERTEXBUFFER9"]
    IB["pIB<br/>LPDIRECT3DINDEXBUFFER9"]
    VBSize["VertexBufferSize<br/>int"]
    IBSize["IndexBufferSize<br/>int"]
    HasRgba["HasRgbaSupport<br/>bool"]
    
    BackendData --> Device
    BackendData --> VB
    BackendData --> IB
    BackendData --> VBSize
    BackendData --> IBSize
    BackendData --> HasRgba
```

**Title: DX9 Fixed Function Pipeline Configuration**
```mermaid
graph TD
    SetupState["ImGui_ImplDX9_SetupRenderState"]
    
    subgraph ViewportAndTransform["Viewport and Transform"]
        Viewport["SetViewport<br/>D3DVIEWPORT9"]
        World["SetTransform<br/>D3DTS_WORLD = Identity"]
        View["SetTransform<br/>D3DTS_VIEW = Identity"]
        Projection["SetTransform<br/>D3DTS_PROJECTION = MVP matrix"]
    end
    
    subgraph RenderStates["Render States"]
        Lighting["SetRenderState<br/>D3DRS_LIGHTING = FALSE"]
        AlphaBlend["SetRenderState<br/>D3DRS_ALPHABLENDENABLE = TRUE"]
        BlendOp["SetRenderState<br/>D3DRS_BLENDOP = ADD"]
        SrcBlend["SetRenderState<br/>D3DRS_SRCBLEND = SRCALPHA"]
        DestBlend["SetRenderState<br/>D3DRS_DESTBLEND = INVSRCALPHA"]
        ZEnable["SetRenderState<br/>D3DRS_ZENABLE = FALSE"]
        CullMode["SetRenderState<br/>D3DRS_CULLMODE = NONE"]
        ScissorTest["SetRenderState<br/>D3DRS_SCISSORTESTENABLE = TRUE"]
    end
    
    subgraph TextureStage["Texture Stage States"]
        ColorOp["SetTextureStageState<br/>D3DTSS_COLOROP = MODULATE"]
        ColorArg1["SetTextureStageState<br/>D3DTSS_COLORARG1 = TEXTURE"]
        ColorArg2["SetTextureStageState<br/>D3DTSS_COLORARG2 = DIFFUSE"]
        AlphaOp["SetTextureStageState<br/>D3DTSS_ALPHAOP = MODULATE"]
        AlphaArg1["SetTextureStageState<br/>D3DTSS_ALPHAARG1 = TEXTURE"]
        AlphaArg2["SetTextureStageState<br/>D3DTSS_ALPHAARG2 = DIFFUSE"]
    end
    
    subgraph SamplerStates["Sampler States"]
        MinFilter["SetSamplerState<br/>D3DSAMP_MINFILTER = LINEAR"]
        MagFilter["SetSamplerState<br/>D3DSAMP_MAGFILTER = LINEAR"]
        AddressU["SetSamplerState<br/>D3DSAMP_ADDRESSU = CLAMP"]
        AddressV["SetSamplerState<br/>D3DSAMP_ADDRESSV = CLAMP"]
    end
    
    SetupState --> ViewportAndTransform
    SetupState --> RenderStates
    SetupState --> TextureStage
    SetupState --> SamplerStates
```

Sources: [backends/imgui_impl_dx9.cpp:58-67](), [backends/imgui_impl_dx9.cpp:91-162]()

### CUSTOMVERTEX Format and FVF

DX9 uses a Flexible Vertex Format (FVF) descriptor instead of an input layout. The vertex data must be converted from `ImDrawVert` to `CUSTOMVERTEX`:

**Title: DX9 Vertex Format Conversion**
```mermaid
graph TD
    ImDrawVert["ImDrawVert structure"]
    
    Pos["pos: ImVec2<br/>8 bytes"]
    UV["uv: ImVec2<br/>8 bytes"]
    Col["col: ImU32<br/>4 bytes RGBA"]
    
    Convert["Vertex Conversion<br/>in RenderDrawData"]
    
    CustomVertex["CUSTOMVERTEX structure"]
    Pos3["pos: float[3]<br/>12 bytes X,Y,Z"]
    UV2["uv: float[2]<br/>8 bytes"]
    ColARGB["col: D3DCOLOR<br/>4 bytes ARGB"]
    
    FVF["D3DFVF_CUSTOMVERTEX<br/>D3DFVF_XYZ | D3DFVF_DIFFUSE | D3DFVF_TEX1"]
    
    ImDrawVert --> Pos
    ImDrawVert --> UV
    ImDrawVert --> Col
    
    Pos --> Convert
    UV --> Convert
    Col --> Convert
    
    Convert -->|"Add Z=0"| Pos3
    Convert -->|"Direct copy"| UV2
    Convert -->|"IMGUI_COL_TO_DX9_ARGB"| ColARGB
    
    CustomVertex --> Pos3
    CustomVertex --> UV2
    CustomVertex --> ColARGB
    CustomVertex --> FVF
```

The color conversion macro `IMGUI_COL_TO_DX9_ARGB` adapts to the build configuration:

```c
#ifdef IMGUI_USE_BGRA_PACKED_COLOR
#define IMGUI_COL_TO_DX9_ARGB(_COL) (_COL)  // Direct pass-through
#else
#define IMGUI_COL_TO_DX9_ARGB(_COL) \
    (((_COL) & 0xFF00FF00) |              // Keep alpha and green
     (((_COL) & 0xFF0000) >> 16) |        // Move red to blue position
     (((_COL) & 0xFF) << 16))             // Move blue to red position
#endif
```

When `IMGUI_USE_BGRA_PACKED_COLOR` is defined, Dear ImGui packs colors in BGRA order, which matches DX9's native `D3DCOLOR` format (ARGB in memory, BGRA in register order on little-endian systems).

Sources: [backends/imgui_impl_dx9.cpp:69-81](), [backends/imgui_impl_dx9.cpp:211-233]()

### State Block Management

DX9 uses state blocks to capture and restore the application's render state, ensuring ImGui rendering doesn't affect the application's state:

**Title: DX9 State Block Save and Restore**
```mermaid
graph TD
    RenderDrawData["ImGui_ImplDX9_RenderDrawData"]
    
    CreateStateBlock["CreateStateBlock<br/>D3DSBT_ALL"]
    CaptureState["Capture<br/>Save current state"]
    
    SetupImGuiState["ImGui_ImplDX9_SetupRenderState<br/>Configure for ImGui"]
    
    subgraph RenderLoop["Render Loop"]
        DrawCmds["Iterate ImDrawCmd list"]
        SetScissor["SetScissorRect"]
        SetTexture["SetTexture(0, texture)"]
        SetStreamSource["SetStreamSource<br/>Vertex buffer"]
        SetIndices["SetIndices<br/>Index buffer"]
        DrawIndexed["DrawIndexedPrimitive<br/>TRIANGLELIST"]
        
        DrawCmds --> SetScissor
        SetScissor --> SetTexture
        SetTexture --> SetStreamSource
        SetStreamSource --> SetIndices
        SetIndices --> DrawIndexed
    end
    
    ApplyStateBlock["Apply state block<br/>Restore original state"]
    ReleaseStateBlock["Release state block"]
    
    RenderDrawData --> CreateStateBlock
    CreateStateBlock --> CaptureState
    CaptureState --> SetupImGuiState
    SetupImGuiState --> RenderLoop
    RenderLoop --> ApplyStateBlock
    ApplyStateBlock --> ReleaseStateBlock
```

The state block captures the entire Direct3D 9 state, including:
- All render states (blending, depth, culling, etc.)
- Texture stage states
- Sampler states  
- Transform matrices
- Vertex declaration
- Texture assignments

After ImGui rendering completes, the state block is applied to restore the application's original state, then released.

Sources: [backends/imgui_impl_dx9.cpp:165-269]()

### Texture Upload

DX9 texture creation and updates are simpler than modern APIs due to implicit resource management:

**Title: DX9 Texture Creation and Update**
```mermaid
graph TD
    UpdateTexture["ImGui_ImplDX9_UpdateTexture"]
    
    CheckStatus["Check tex->Status"]
    
    subgraph WantCreate["WantCreate Path"]
        CreateTexture["CreateTexture<br/>D3DPOOL_MANAGED"]
        LockRect["LockRect<br/>Get pixel pointer"]
        CopyPixels["Copy pixel data<br/>Row by row"]
        UnlockRect["UnlockRect"]
        SetTexID["Set tex->TexID<br/>to texture pointer"]
    end
    
    subgraph WantUpdate["WantUpdate Path"]
        LockRectUpdate["LockRect<br/>D3DLOCK_DISCARD"]
        CopyUpdate["Copy updated pixels"]
        UnlockUpdate["UnlockRect"]
    end
    
    SetOK["Set Status = OK"]
    
    UpdateTexture --> CheckStatus
    CheckStatus -->|"WantCreate"| CreateTexture
    CheckStatus -->|"WantUpdate"| LockRectUpdate
    
    CreateTexture --> LockRect
    LockRect --> CopyPixels
    CopyPixels --> UnlockRect
    UnlockRect --> SetTexID
    SetTexID --> SetOK
    
    LockRectUpdate --> CopyUpdate
    CopyUpdate --> UnlockUpdate
    UnlockUpdate --> SetOK
```

The `D3DPOOL_MANAGED` flag allows the driver to manage texture memory automatically. The `LockRect()` call provides direct CPU access to texture memory. For RGBA format, each row is copied individually to handle potential stride differences.

Sources: [backends/imgui_impl_dx9.cpp:272-356]()

## Comparison Table

### Feature Support Matrix

| Feature | DX12 | DX11 | DX10 | DX9 |
|---------|------|------|------|-----|
| Programmable Shaders | ✓ | ✓ | ✓ | ✗ (fixed) |
| Explicit Synchronization | ✓ | ✗ | ✗ | ✗ |
| Descriptor Heaps | ✓ | ✗ | ✗ | ✗ |
| Command Lists | ✓ | ✗ | ✗ | ✗ |
| 64k+ Vertices | ✓ | ✓ | ✓ | ✓ |
| Dynamic Textures | ✓ | ✓ | ✓ | ✓ |
| Render State Exposure | ✓ | ✓ | ✓ | ✗ |
| BGRA Packed Color | - | - | - | ✓ (optimal) |

### Initialization API Comparison

| Backend | Init Function | Key Parameters |
|---------|--------------|----------------|
| DX12 | `ImGui_ImplDX12_Init(ImGui_ImplDX12_InitInfo*)` | Device, CommandQueue, NumFramesInFlight, RTVFormat, Descriptor callbacks |
| DX11 | `ImGui_ImplDX11_Init(ID3D11Device*, ID3D11DeviceContext*)` | Device, DeviceContext |
| DX10 | `ImGui_ImplDX10_Init(ID3D10Device*)` | Device |
| DX9 | `ImGui_ImplDX9_Init(IDirect3DDevice9*)` | Device |

Sources: [backends/imgui_impl_dx12.h:51](), [backends/imgui_impl_dx11.h:28](), [backends/imgui_impl_dx10.h:28](), [backends/imgui_impl_dx9.h:30]()

### Texture Identifier Types

```mermaid
graph TD
    subgraph "Texture ID Types"
        DX12ID["DX12:<br/>D3D12_GPU_DESCRIPTOR_HANDLE<br/>Cast to ImTextureID"]
        DX11ID["DX11:<br/>ID3D11ShaderResourceView*<br/>Cast to ImTextureID"]
        DX10ID["DX10:<br/>ID3D10ShaderResourceView*<br/>Cast to ImTextureID"]
        DX9ID["DX9:<br/>LPDIRECT3DTEXTURE9<br/>Cast to ImTextureID"]
    end
    
    ImTextureID["ImTextureID<br/>(ImU64)"]
    
    DX12ID -.-> ImTextureID
    DX11ID -.-> ImTextureID
    DX10ID -.-> ImTextureID
    DX9ID -.-> ImTextureID
```

Sources: [backends/imgui_impl_dx12.cpp:338-341](), [backends/imgui_impl_dx11.cpp:220-228](), [backends/imgui_impl_dx10.cpp:220-228](), [backends/imgui_impl_dx9.cpp:185-193]()

## Migration Guidance

### Choosing a Backend

```mermaid
graph TD
    Start["Choose DirectX Backend"]
    Modern["Modern development?"]
    ExplicitControl["Need explicit<br/>GPU control?"]
    Legacy["Supporting old<br/>systems?"]
    
    Start --> Modern
    Modern -->|"Yes"| ExplicitControl
    Modern -->|"No"| Legacy
    ExplicitControl -->|"Yes, advanced"| DX12["Use DX12<br/>Most explicit control"]
    ExplicitControl -->|"No, easier"| DX11["Use DX11<br/>Recommended for<br/>most cases"]
    Legacy -->|"Windows 7+"| DX11Fallback["Use DX11<br/>Widely supported"]
    Legacy -->|"Vista"| DX10["Use DX10<br/>Vista only"]
    Legacy -->|"XP/older"| DX9["Use DX9<br/>Maximum compatibility"]
    
    style DX11 fill:#f9f9f9
```

### DX11 to DX12 Migration Considerations

Key differences when migrating from DX11 to DX12:

1.  **Descriptor Management**: Must provide allocator callbacks for SRV descriptors
2.  **Synchronization**: Must manage fences and wait for GPU completion
3.  **Command Submission**: Must provide `ID3D12CommandQueue` for texture uploads
4.  **Frame Resources**: Must specify `NumFramesInFlight` and manage per-frame buffers
5.  **Initialization Structure**: Use `ImGui_ImplDX12_InitInfo` instead of function parameters

```mermaid
graph LR
    subgraph "DX11 Model"
        DX11Init["ImGui_ImplDX11_Init<br/>(device, context)"]
        DX11Tex["Texture = SRV*"]
        DX11Render["Immediate submission"]
    end
    
    subgraph "DX12 Model"
        DX12Init["ImGui_ImplDX12_Init<br/>(init_info)"]
        DX12Desc["Descriptor management<br/>via callbacks"]
        DX12Sync["Fence synchronization"]
        DX12Tex["Texture = GPU descriptor"]
        DX12Render["Command list recording"]
    end
    
    DX11Init -.->|"Migrate to"| DX12Init
    DX11Tex -.->|"Change to"| DX12Tex
    DX11Render -.->|"Add"| DX12Sync
```

Sources: [backends/imgui_impl_dx12.cpp:726-780](), [backends/imgui_impl_dx11.cpp:384-403]()

### Common Integration Patterns

All DirectX backends follow this integration pattern:

```mermaid
sequenceDiagram
    participant App
    participant Platform as Platform Backend
    participant DX as DX Backend
    participant Device as DX Device
    
    App->>Platform: Init platform backend
    App->>DX: ImGui_ImplDXXX_Init()
    DX->>Device: Create shaders, states
    
    loop Each Frame
        App->>Platform: NewFrame()
        App->>DX: ImGui_ImplDXXX_NewFrame()
        App->>App: ImGui::NewFrame() + UI code
        App->>App: ImGui::Render()
        
        Note over App,Device: Begin render pass
        App->>DX: ImGui_ImplDXXX_RenderDrawData()
        DX->>Device: Set render state
        DX->>Device: Draw indexed primitives
        Note over App,Device: End render pass / Present
    end
    
    App->>DX: ImGui_ImplDXXX_Shutdown()
    App->>Platform: Shutdown platform backend
```

Sources: [backends/imgui_impl_dx12.cpp:207-348](), [backends/imgui_impl_dx11.cpp:161-239]()

---

