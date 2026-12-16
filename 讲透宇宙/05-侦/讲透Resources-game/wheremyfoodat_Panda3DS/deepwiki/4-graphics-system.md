<!-- source: DeepWiki mcp.deepwiki.com · repo wheremyfoodat/Panda3DS · page 4 Graphics System · fetched 2026-11-16 -->

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/PICA/gpu.hpp](include/PICA/gpu.hpp)
- [include/PICA/regs.hpp](include/PICA/regs.hpp)
- [include/renderer_gl/renderer_gl.hpp](include/renderer_gl/renderer_gl.hpp)
- [include/services/dsp.hpp](include/services/dsp.hpp)
- [include/services/dsp_firmware_db.hpp](include/services/dsp_firmware_db.hpp)
- [include/services/gsp_gpu.hpp](include/services/gsp_gpu.hpp)
- [src/core/PICA/gpu.cpp](src/core/PICA/gpu.cpp)
- [src/core/PICA/regs.cpp](src/core/PICA/regs.cpp)
- [src/core/renderer_gl/renderer_gl.cpp](src/core/renderer_gl/renderer_gl.cpp)
- [src/core/services/dsp.cpp](src/core/services/dsp.cpp)
- [src/core/services/gsp_gpu.cpp](src/core/services/gsp_gpu.cpp)

</details>



The Graphics System in Panda3DS is responsible for emulating the PICA200 GPU found in the Nintendo 3DS hardware. It handles everything from register management to command processing, shader execution, and rendering the final output to the screen. This document provides a technical overview of how the graphics emulation system works and how it interfaces with the rest of the emulator.

For more detailed information about specific rendering implementations, see [Renderer Abstraction](#4.1), [OpenGL Renderer](#4.2), and [Vulkan Renderer](#4.3). For information about shader compilation and execution, see [Shader System](#4.4).

## Architecture Overview

The Graphics System consists of several key components that work together to emulate the 3DS GPU:

```mermaid
graph TD
    subgraph "Core Components"
        GPU["GPU Class"] --> Renderer["Renderer Interface"]
        GPU --> ShaderUnit["Shader Unit"]
        GPU --> VRAM["VRAM (6MB)"]
        
        Renderer --> RendererGL["RendererGL"]
        Renderer --> RendererVK["RendererVK"]
        Renderer --> RendererSW["RendererSW"]
        Renderer --> RendererMTL["RendererMTL"]
        Renderer --> RendererNull["RendererNull"]
    end
    
    subgraph "Service Layer"
        GSP["GSP::GPU Service"] --> GPU
        DSP["DSP Service"] -.-> GPU
    end
    
    subgraph "Register System"
        InternalRegs["Internal Registers"] --> GPU
        ExternalRegs["External Registers"] --> GPU
    end
    
    subgraph "Command Processing"
        CmdLists["Command Lists"] --> GPU
        DrawCalls["Draw Calls"] --> GPU
    end
```

Sources:
- [include/PICA/gpu.hpp:1-214]()
- [src/core/PICA/gpu.cpp:1-431]()
- [src/core/renderer_gl/renderer_gl.cpp:1-200]()

## GPU Core

The GPU class is the central component of the Graphics System. It manages register state, processes commands, handles shader execution, and coordinates with the renderer implementations.

```mermaid
graph LR
    subgraph "GPU Core"
        regs["Internal Registers"]
        externalRegs["External Registers"]
        vram["VRAM (6MB)"]
        shaderUnit["ShaderUnit"]
        shaderJIT["ShaderJIT"]
    end
    
    subgraph "Input Processing"
        readReg["readReg()"]
        writeReg["writeReg()"]
        startCommandList["startCommandList()"]
        drawArrays["drawArrays()"]
    end
    
    subgraph "Output"
        renderer["Renderer"]
        display["display()"]
        clearBuffer["clearBuffer()"]
        displayTransfer["displayTransfer()"]
        textureCopy["textureCopy()"]
    end
    
    readReg --> regs
    readReg --> externalRegs
    writeReg --> regs
    writeReg --> externalRegs
    
    startCommandList --> regs
    drawArrays --> shaderUnit
    drawArrays --> shaderJIT
    
    shaderUnit --> renderer
    shaderJIT --> renderer
    regs --> renderer
    externalRegs --> renderer
    vram --> renderer
    
    renderer --> display
    renderer --> clearBuffer
    renderer --> displayTransfer
    renderer --> textureCopy
```

Sources:
- [include/PICA/gpu.hpp:92-213]()
- [src/core/PICA/gpu.cpp:31-70]()
- [src/core/PICA/gpu.cpp:75-131]()

### Register System

The 3DS GPU is controlled through two sets of registers:

1. **Internal Registers** - Control the core GPU functionality (shader execution, rendering state, etc.)
2. **External Registers** - Control display output, memory transfers, and other peripheral functions

The GPU class maintains arrays for both register sets and provides methods to read and write to them:

```
regs - Array of internal registers (size: 0x300)
externalRegs - Array of external registers (size: 0x1000)

readReg(address) - Read from GPU register at physical address
writeReg(address, value) - Write to GPU register at physical address
readInternalReg(index) - Read from internal register by index
writeInternalReg(index, value, mask) - Write to internal register with mask
readExternalReg(index) - Read from external register by index
writeExternalReg(index, value) - Write to external register
```

Sources:
- [include/PICA/regs.hpp:1-540]()
- [src/core/PICA/regs.cpp:8-63]()
- [src/core/PICA/regs.cpp:80-379]()

### Command Processing

The GPU processes commands through two main mechanisms:

1. **Command Lists** - Sequences of commands processed as a batch
2. **Direct Register Writes** - Immediate commands executed through register writes

```mermaid
sequenceDiagram
    participant App as "3DS Application"
    participant Service as "GSP::GPU Service"
    participant GPU as "GPU Class"
    participant Renderer as "Renderer"
    
    App->>Service: Process Command List
    Service->>GPU: startCommandList(addr, size)
    GPU->>GPU: Parse commands
    GPU->>GPU: Write to registers
    GPU->>Renderer: Execute rendering commands
    
    App->>Service: WriteHwRegs
    Service->>GPU: writeReg(addr, value)
    GPU->>GPU: Process register write
    GPU->>Renderer: Update state or execute command
```

Sources:
- [src/core/PICA/regs.cpp:381-431]()
- [src/core/services/gsp_gpu.cpp:482-492]()

## Rendering Pipeline

The GPU emulates the complete PICA200 rendering pipeline:

```mermaid
graph LR
    subgraph "Input Assembly"
        vertexAttribs["Vertex Attributes"]
        fixedAttribs["Fixed Attributes"]
    end
    
    subgraph "Vertex Processing"
        vShader["Vertex Shader"]
        vShaderOutput["VS Output Mapping"]
    end
    
    subgraph "Primitive Assembly"
        primType["Primitive Type"]
        triAssembly["Triangle Assembly"]
    end
    
    subgraph "Rasterization"
        viewport["Viewport Transform"]
        rasterize["Rasterization"]
    end
    
    subgraph "Fragment Processing"
        texEnv["Texture Environment"]
        fShading["Fragment Shading"]
        lighting["Lighting"]
        fog["Fog"]
    end
    
    subgraph "Output Merger"
        depthTest["Depth Test"]
        stencilTest["Stencil Test"]
        alphaTest["Alpha Test"]
        blending["Blending/Logic Op"]
    end
    
    vertexAttribs --> vShader
    fixedAttribs --> vShader
    vShader --> vShaderOutput
    vShaderOutput --> triAssembly
    primType --> triAssembly
    triAssembly --> rasterize
    viewport --> rasterize
    
    rasterize --> texEnv
    texEnv --> fShading
    lighting --> fShading
    fog --> fShading
    
    fShading --> depthTest
    depthTest --> stencilTest
    stencilTest --> alphaTest
    alphaTest --> blending
    blending --> FrameBuffer["Frame Buffer"]
```

Sources:
- [src/core/PICA/gpu.cpp:133-171]()
- [src/core/renderer_gl/renderer_gl.cpp:424-529]()

### Vertex Processing

The GPU handles two types of vertices:

1. **Indexed Vertices** - Referenced by indices from an index buffer
2. **Array Vertices** - Processed sequentially from a vertex array

Vertex attributes are fetched from memory or provided as fixed values, then processed by the vertex shader:

```mermaid
graph TD
    subgraph "Vertex Attribute Sources"
        vboBase["Vertex Buffer Base Address"]
        indexBuffer["Index Buffer (Optional)"]
        fixedAttribs["Fixed Attributes"]
    end
    
    subgraph "Vertex Processing"
        attrFetch["Fetch Attributes"]
        vsMapping["Map to VS Inputs"]
        vsExec["Execute Vertex Shader"]
        vsOutput["Map VS Outputs"]
    end
    
    vboBase --> attrFetch
    indexBuffer --> attrFetch
    fixedAttribs --> vsMapping
    attrFetch --> vsMapping
    vsMapping --> vsExec
    vsExec --> vsOutput
```

Sources:
- [src/core/PICA/gpu.cpp:133-216]()
- [src/core/PICA/gpu.cpp:231-387]()

### Fragment Processing and Output

After vertex processing, primitives are assembled, rasterized, and processed through the fragment pipeline:

```mermaid
graph TD
    subgraph "Fragment Pipeline"
        texLookup["Texture Lookup"]
        texEnv["Texture Environment"]
        lighting["Lighting"]
        fog["Fog"]
    end
    
    subgraph "Output Tests"
        depthTest["Depth Test"]
        stencilTest["Stencil Test"]
        alphaTest["Alpha Test"]
    end
    
    subgraph "Blending"
        blendEq["Blend Equation"]
        blendFunc["Blend Function"]
        logicOp["Logic Op"]
    end
    
    texLookup --> texEnv
    texEnv --> lighting
    lighting --> fog
    
    fog --> depthTest
    depthTest --> stencilTest
    stencilTest --> alphaTest
    
    alphaTest --> blendEq
    blendEq --> blendFunc
    blendFunc --> logicOp
    
    logicOp --> FrameBuffer["Frame Buffer"]
```

Sources:
- [src/core/renderer_gl/renderer_gl.cpp:195-310]()
- [src/core/renderer_gl/renderer_gl.cpp:447-529]()

## Service Interface

The GPU is accessed from the emulated OS through the GSP::GPU service, which handles commands and provides interrupts when operations complete.

```mermaid
sequenceDiagram
    participant App as "3DS Application"
    participant GSP as "GSP::GPU Service"
    participant GPU as "GPU Class"
    participant Renderer as "Renderer"
    
    App->>GSP: WriteHwRegs
    GSP->>GPU: writeReg(addr, value)
    
    App->>GSP: TriggerCmdReqQueue
    GSP->>GSP: processCommandBuffer()
    GSP->>GSP: processCommandList()
    GSP->>GPU: startCommandList(addr, size)
    
    App->>GSP: MemoryFill
    GSP->>GPU: clearBuffer()
    GPU->>Renderer: clearBuffer()
    
    App->>GSP: DisplayTransfer
    GSP->>GPU: displayTransfer()
    GPU->>Renderer: displayTransfer()
    
    App->>GSP: TextureCopy
    GSP->>GPU: textureCopy()
    GPU->>Renderer: textureCopy()
    
    GPU-->>GSP: Operation Complete
    GSP-->>App: Interrupt
```

Sources:
- [include/services/gsp_gpu.hpp:1-124]()
- [src/core/services/gsp_gpu.cpp:42-70]()
- [src/core/services/gsp_gpu.cpp:353-509]()

## Display Output

The final output from the GPU is displayed on the emulated screens. The system supports both the top and bottom screens of the 3DS:

```mermaid
graph TD
    subgraph "Frame Buffers"
        topFB["Top Screen Frame Buffer"]
        bottomFB["Bottom Screen Frame Buffer"]
    end
    
    subgraph "Display Process"
        GPU["GPU"]
        Renderer["Renderer"]
        displayMethod["display()"]
        screenFB["Screen Framebuffer"]
        finalOutput["Output Window"]
    end
    
    topFB --> GPU
    bottomFB --> GPU
    GPU --> Renderer
    Renderer --> displayMethod
    displayMethod --> screenFB
    screenFB --> finalOutput
```

Sources:
- [src/core/renderer_gl/renderer_gl.cpp:531-574]()
- [src/core/services/gsp_gpu.cpp:458-480]()

## Memory Interface

The GPU accesses three main memory regions:

1. **VRAM (6MB)** - Dedicated video memory for textures, render targets, and display buffers
2. **FCRAM** - Main system memory, accessed for data transfers and command lists
3. **GPU Registers** - Control registers for configuring the GPU

```mermaid
graph TD
    subgraph "Memory Access"
        vram["VRAM (6MB)"]
        fcram["FCRAM"]
        registers["GPU Registers"]
    end
    
    subgraph "Access Methods"
        getPointerPhys["getPointerPhys()"]
        readPhysical["readPhysical()"]
        VaddrToPaddr["VaddrToPaddr()"]
    end
    
    subgraph "Operations"
        textureFetch["Texture Fetch"]
        frameBufferAccess["Frame Buffer Access"]
        displayTransfer["Display Transfer"]
        textureCopy["Texture Copy"]
        clearBuffer["Clear Buffer"]
    end
    
    vram --> getPointerPhys
    fcram --> getPointerPhys
    getPointerPhys --> textureFetch
    getPointerPhys --> frameBufferAccess
    
    vram --> readPhysical
    fcram --> readPhysical
    readPhysical --> textureFetch
    
    registers --> GPU["GPU"]
    GPU --> displayTransfer
    GPU --> textureCopy
    GPU --> clearBuffer
    
    VaddrToPaddr --> displayTransfer
    VaddrToPaddr --> textureCopy
    VaddrToPaddr --> clearBuffer
```

Sources:
- [include/PICA/gpu.hpp:152-181]()
- [src/core/services/gsp_gpu.cpp:384-404]()

## Renderer Implementation Selection

The GPU class instantiates the appropriate renderer implementation based on the configuration:

```mermaid
graph TD
    Config["EmulatorConfig::rendererType"] --> GPU["GPU Constructor"]
    
    GPU -->|RendererType::Null| RendererNull["RendererNull"]
    GPU -->|RendererType::Software| RendererSW["RendererSW"]
    GPU -->|RendererType::OpenGL| RendererGL["RendererGL"]
    GPU -->|RendererType::Vulkan| RendererVK["RendererVK"]
    GPU -->|RendererType::Metal| RendererMTL["RendererMTL"]
    
    RendererNull --> Renderer["Renderer Interface"]
    RendererSW --> Renderer
    RendererGL --> Renderer
    RendererVK --> Renderer
    RendererMTL --> Renderer
```

Sources:
- [src/core/PICA/gpu.cpp:31-70]()

## Conclusion

The Panda3DS Graphics System provides a comprehensive emulation of the Nintendo 3DS's PICA200 GPU. Through a flexible renderer architecture, it supports multiple graphics backends while maintaining accurate emulation of the GPU's behavior. The system handles everything from register management to command processing, shader execution, and display output, enabling games to run as they would on the original hardware.

The design separates the core GPU logic from the rendering implementations, allowing for optimizations in both areas without affecting the other. This separation also facilitates the addition of new rendering backends as needed.

---

