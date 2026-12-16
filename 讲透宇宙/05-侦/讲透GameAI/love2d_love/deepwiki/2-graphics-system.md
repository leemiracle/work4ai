<!-- source: DeepWiki mcp.deepwiki.com · repo love2d/love · page 2 Graphics System · fetched 2026-11-12 -->

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/graphics/Graphics.cpp
- src/modules/graphics/Graphics.h
- src/modules/graphics/Texture.cpp
- src/modules/graphics/Texture.h
- src/modules/graphics/metal/Buffer.h
- src/modules/graphics/metal/Buffer.mm
- src/modules/graphics/metal/Graphics.h
- src/modules/graphics/metal/Graphics.mm
- src/modules/graphics/metal/Metal.h
- src/modules/graphics/metal/Metal.mm
- src/modules/graphics/metal/Shader.h
- src/modules/graphics/metal/Shader.mm
- src/modules/graphics/metal/ShaderStage.h
- src/modules/graphics/metal/ShaderStage.mm
- src/modules/graphics/metal/Texture.h
- src/modules/graphics/metal/Texture.mm
- src/modules/graphics/opengl/Graphics.cpp
- src/modules/graphics/opengl/Graphics.h
- src/modules/graphics/opengl/OpenGL.cpp
- src/modules/graphics/opengl/OpenGL.h
- src/modules/graphics/opengl/Texture.cpp
- src/modules/graphics/opengl/Texture.h
- src/modules/graphics/vulkan/Buffer.cpp
- src/modules/graphics/vulkan/Buffer.h
- src/modules/graphics/vulkan/Graphics.cpp
- src/modules/graphics/vulkan/Graphics.h
- src/modules/graphics/vulkan/Shader.cpp
- src/modules/graphics/vulkan/Shader.h
- src/modules/graphics/vulkan/ShaderStage.cpp
- src/modules/graphics/vulkan/ShaderStage.h
- src/modules/graphics/vulkan/StreamBuffer.cpp
- src/modules/graphics/vulkan/StreamBuffer.h
- src/modules/graphics/vulkan/Texture.cpp
- src/modules/graphics/vulkan/Texture.h
- src/modules/graphics/vulkan/Vulkan.cpp
- src/modules/graphics/vulkan/Vulkan.h
- src/modules/graphics/wrap_Graphics.cpp

</details>



The LÖVE Graphics System is a modular, cross-platform rendering architecture that provides a unified interface for 2D graphics rendering across multiple hardware backends. This document describes the architecture, components, and rendering pipeline of the graphics system.

For information about specific graphics functions and Lua API, see [Graphics API](#1). For information about specific rendering features like shaders, see [Shader System](#2.5).

## Architecture Overview

The Graphics System is designed using an abstraction layer pattern that allows multiple rendering backends to be used without changing the API exposed to game developers. The system provides hardware-accelerated 2D rendering with advanced features like custom shaders, framebuffer objects, instanced rendering, and compute capabilities.

```mermaid
graph TD
    subgraph "Game Code"
        LuaGame["Lua Game Code"]
    end

    subgraph "Graphics Module Interface"
        GraphicsModule["love.graphics Module"]
        AbstractGraphics["Graphics Abstract Class"]
    end

    subgraph "Graphics Backend Implementations"
        OpenGLBackend["OpenGL Graphics"]
        VulkanBackend["Vulkan Graphics"]
        MetalBackend["Metal Graphics"]
    end

    subgraph "GPU Hardware"
        GPUHardware["GPU"]
    end

    LuaGame --> GraphicsModule
    GraphicsModule --> AbstractGraphics
    AbstractGraphics --> OpenGLBackend & VulkanBackend & MetalBackend
    OpenGLBackend & VulkanBackend & MetalBackend --> GPUHardware
```

Sources:
- src/modules/graphics/Graphics.h:115-448
- src/modules/graphics/Graphics.cpp:109-195
- src/modules/graphics/opengl/Graphics.h:52-177
- src/modules/graphics/vulkan/Graphics.h:227-415
- src/modules/graphics/metal/Graphics.h:39-48

### Backend Selection System

The Graphics module attempts to initialize rendering backends in order of preference. The system includes a configurable priority list, with sensible defaults for each platform.

```mermaid
flowchart TD
    Start["Graphics Initialization"]
    CheckExisting["Check for Existing Instance"]
    TryBackends["Try Backends in Priority Order"]
    BackendSuccess["Backend Successfully Initialized"]
    BackendFail["Backend Initialization Failed"]
    Return["Return Graphics Instance"]
    
    Start --> CheckExisting
    CheckExisting -->|"Instance exists"| Return
    CheckExisting -->|"No instance"| TryBackends
    TryBackends -->|"Try Metal"| BackendResult
    TryBackends -->|"Try Vulkan"| BackendResult
    TryBackends -->|"Try OpenGL"| BackendResult
    
    subgraph BackendResult["Backend Results"]
        BackendSuccess
        BackendFail
    end
    
    BackendSuccess --> Return
    BackendFail -->|"Try next"| TryBackends
```

Sources:
- src/modules/graphics/Graphics.cpp:116-142
- src/modules/graphics/Graphics.cpp:163-193

## Core Graphics Abstractions

The Graphics system is built around several key abstractions that handle various aspects of rendering:

### Graphics Resources and State Management

```mermaid
classDiagram
    class Graphics {
        +DisplayState currentState
        +std::vector~DisplayState~ states
        +capabilities: Capabilities
        +Matrix4 transformStack[]
        +reset()
        +push(StackType)
        +pop(StackType)
        +setRenderTarget(RenderTargets)
        +setShader(Shader*)
        +clear()
        +present()
        +draw(DrawCommand)
    }
    
    class DisplayState {
        +BlendState blend
        +ColorMask colorMask
        +Colorf color
        +StencilState stencil
        +bool depthWrite
        +CompareMode depthTest
        +float lineWidth
        +float pointSize
        +LineStyle lineStyle
        +bool wireframe
        +Winding winding
        +RenderTargetsStrongRef renderTargets
    }
    
    class Resource {
        #Graphics* graphics
        +setDebugName(string)
        +getHandle()
    }
    
    Graphics "1" *-- "n" DisplayState : manages
    Resource "n" --o "1" Graphics : created by
    
    Resource <|-- Texture
    Resource <|-- Buffer
    Resource <|-- Shader
```

Sources:
- src/modules/graphics/Graphics.h:195-223
- src/modules/graphics/Graphics.h:433-450
- src/modules/graphics/Graphics.cpp:195-223

## Rendering Pipeline

The Graphics system's rendering pipeline transforms drawing commands from Lua into GPU operations. The system supports both immediate drawing and batched operations for efficiency.

```mermaid
flowchart TD
    subgraph "Drawing Command Flow"
        LuaCode["Lua Game Code \n(love.graphics.draw)"]
        GraphicsModule["Graphics Module"]
        DrawCommands["Draw Commands \n(vertices, indices, textures)"]
        BatchSystem["Batching System \n(combines compatible draws)"]
        Backend["Backend Specific Code \n(OpenGL/Vulkan/Metal)"]
        GPUSubmission["GPU Command Submission"]
        
        LuaCode --> GraphicsModule
        GraphicsModule --> DrawCommands
        DrawCommands --> BatchCheck{"Can be batched?"}
        BatchCheck -->|"Yes"| BatchSystem
        BatchCheck -->|"No"| Backend
        BatchSystem -->|"Batch full or flush"| Backend
        Backend --> GPUSubmission
    end
```

Sources:
- src/modules/graphics/Graphics.h:235-309
- src/modules/graphics/opengl/Graphics.cpp:568-696
- src/modules/graphics/vulkan/Graphics.cpp:902-979

### Render Target Management

The graphics system treats both the screen and offscreen textures (canvases) as render targets. Switching between render targets is handled through a unified pipeline:

```mermaid
flowchart TD
    GameCode["Game Code"]
    SetCanvas["setCanvas(texture)"]
    Clear["clear()"]
    Draw["draw() commands"]
    Present["present()"]
    
    GameCode --> SetCanvas
    SetCanvas --> Clear
    Clear --> Draw
    Draw --> Present
    
    subgraph "Backend Implementation"
        SetRenderTargets["setRenderTargetsInternal()"]
        ConfigurePipeline["Configure Render Pipeline"]
        BeginRenderPass["Begin Render Pass"]
        EndRenderPass["End Render Pass"]
        SubmitCommands["Submit GPU Commands"]
    end
    
    SetCanvas --> SetRenderTargets
    SetRenderTargets --> ConfigurePipeline
    ConfigurePipeline --> BeginRenderPass
    Clear --> BeginRenderPass
    Present --> EndRenderPass --> SubmitCommands
```

Sources:
- src/modules/graphics/Graphics.h:398-448
- src/modules/graphics/opengl/Graphics.cpp:760-799
- src/modules/graphics/vulkan/Graphics.cpp:353-356
- src/modules/graphics/vulkan/Graphics.cpp:554-602

## Texture System

Textures are one of the core resources in the graphics system. They represent 2D images, texture arrays, cubemaps, and render targets (canvas objects).

```mermaid
classDiagram
    class Texture {
        +TextureType type
        +PixelFormat format
        +int width, height
        +int mipmapCount
        +bool renderTarget
        +bool readable
        +SamplerState samplerState
        +setSamplerState(SamplerState)
        +replacePixels(void*, size_t, int, int, Rect)
        +generateMipmaps()
        +getPixelWidth(), getPixelHeight()
    }
    
    class SamplerState {
        +FilterMode minFilter
        +FilterMode magFilter
        +MipmapFilterMode mipmapFilter
        +WrapMode wrapU, wrapV, wrapW
        +int maxAnisotropy
        +float minLod, maxLod, lodBias
        +Optional~CompareMode~ depthSampleMode
    }
    
    class TextureBackend {
        #handleInitialization()
        #memoryUsage()
        #getHandle()
        #getRenderTargetHandle()
    }
    
    Texture --> SamplerState : uses
    Texture <|-- TextureBackend : implemented by
    TextureBackend <|-- OpenGLTexture
    TextureBackend <|-- VulkanTexture
    TextureBackend <|-- MetalTexture
```

Sources:
- src/modules/graphics/Texture.h:96-242
- src/modules/graphics/Texture.cpp:36-62
- src/modules/graphics/opengl/Texture.cpp:70-145
- src/modules/graphics/vulkan/Texture.cpp:36-136

## Shader System

The shader system provides a unified interface for hardware-accelerated programmable rendering. Shaders consist of multiple shader stages (vertex, pixel, compute) that are compiled and linked together.

```mermaid
flowchart TD
    ShaderSource["Shader Source Code"]
    
    subgraph "Shader Compilation"
        Parse["Parse Source Info"]
        ExtractCode["Extract Shader Stage Code"]
        Preprocess["Preprocess Code"]
        Compile["Compile to Backend Format"]
    end
    
    subgraph "Backend Implementations"
        GLSLtoSPIRV["GLSL → SPIRV"]
        SPIRVtoBackend["SPIRV → Backend Format"]
        GLSLtoGLSL["GLSL → GLSL (OpenGL)"]
        SPIRVtoMSL["SPIRV → MSL (Metal)"]
    end
    
    ShaderSource --> Parse
    Parse --> ExtractCode
    ExtractCode --> Preprocess
    Preprocess --> Compile
    
    Compile --> GLSLtoGLSL
    Compile --> GLSLtoSPIRV
    GLSLtoSPIRV --> SPIRVtoBackend
    SPIRVtoBackend --> SPIRVtoMSL
```

Sources:
- src/modules/graphics/Shader.h
- src/modules/graphics/ShaderStage.h
- src/modules/graphics/vulkan/Shader.cpp:41-165
- src/modules/graphics/metal/Shader.mm:44-135

## Buffer System

Buffers are used to store vertex data, index data, uniform data, and other GPU-accessible memory.

```mermaid
classDiagram
    class Buffer {
        +Settings settings
        +size_t size
        +map() : void*
        +unmap()
        +fill(void*, size_t, size_t)
        +copyFrom(Buffer*, size_t, size_t, size_t)
        +setIndexBuffer(bool)
    }
    
    class BufferSettings {
        +BufferUsageFlags usage
        +BufferDataUsage dataUsage
        +bool zeroInitialize
    }
    
    class StreamBuffer {
        -Buffer* buffer
        -size_t size
        -size_t mappedOffset
        -size_t frameIndex
        +map(size_t) : void*
        +unmap(size_t)
        +nextFrame()
    }
    
    Buffer --> BufferSettings : configured by
    StreamBuffer --> Buffer : uses
```

Sources:
- src/modules/graphics/Buffer.h
- src/modules/graphics/opengl/Buffer.h
- src/modules/graphics/vulkan/Buffer.h:19-63
- src/modules/graphics/vulkan/StreamBuffer.h:19-39

## Graphics Pipeline Construction

Each backend implements its own graphics pipeline construction system to manage rendering state.

### OpenGL Pipeline

The OpenGL backend maintains state through global OpenGL context states:

```mermaid
flowchart LR
    State["Graphics State"] --> StateSync["State Synchronization"]
    StateSync --> GLState["OpenGL Context State"]
    GLState --> DrawCommand["Issue Draw Command"]
    
    subgraph "OpenGL State Components"
        Blend["Blend State"]
        Depth["Depth/Stencil State"]
        Viewport["Viewport/Scissor"]
        CullFace["Face Culling"]
        Shaders["Active Shader"]
        Textures["Bound Textures"]
        Buffers["Vertex/Index Buffers"]
    end
    
    StateSync --> Blend & Depth & Viewport & CullFace & Shaders & Textures & Buffers
```

Sources:
- src/modules/graphics/opengl/OpenGL.h:62-1013
- src/modules/graphics/opengl/OpenGL.cpp:129-347

### Vulkan Pipeline

The Vulkan backend creates explicit pipeline objects that encapsulate rendering state:

```mermaid
flowchart TD
    subgraph "Vulkan Pipeline Components"
        PipelineConfig["Pipeline Configuration"]
        VertexInput["Vertex Input State"]
        InputAssembly["Input Assembly State"]
        Viewport["Viewport State"]
        Rasterization["Rasterization State"]
        Multisample["Multisample State"]
        DepthStencil["Depth/Stencil State"]
        ColorBlend["Color Blend State"]
        DynamicState["Dynamic State"]
        PipelineLayout["Pipeline Layout"]
        RenderPass["Render Pass"]
    end
    
    PipelineConfig --> VkPipeline["VkPipeline Object"]
    VertexInput & InputAssembly & Viewport & Rasterization & Multisample & DepthStencil & ColorBlend & DynamicState & PipelineLayout & RenderPass --> PipelineConfig
    
    VkPipeline --> CmdBindPipeline["vkCmdBindPipeline()"]
    CmdBindPipeline --> DrawCall["vkCmdDraw/vkCmdDrawIndexed"]
```

Sources:
- src/modules/graphics/vulkan/Graphics.cpp:288-348
- src/modules/graphics/vulkan/Shader.h:49-173

## Advanced Features

### Compute Shaders

The graphics system supports compute shaders for general-purpose GPU computation:

```mermaid
flowchart TD
    ComputeShader["Compute Shader Creation"]
    DispatchCommand["dispatch(shader, x, y, z)"]
    IndirectDispatch["dispatch(shader, indirectBuffer)"]
    
    subgraph "Implementation"
        BindPipeline["Bind Compute Pipeline"]
        BindResources["Bind Resources"]
        IssueDispatch["Issue Dispatch Command"]
        MemoryBarriers["Set Memory Barriers"]
    end
    
    ComputeShader --> DispatchCommand
    ComputeShader --> IndirectDispatch
    DispatchCommand & IndirectDispatch --> BindPipeline --> BindResources --> IssueDispatch --> MemoryBarriers
```

Sources:
- src/modules/graphics/Graphics.cpp:432-444
- src/modules/graphics/opengl/Graphics.cpp:458-565
- src/modules/graphics/vulkan/Graphics.cpp:298-302

### Graphics Readback

The system provides functionality to read data back from the GPU:

```mermaid
flowchart LR
    ReadbackBuffer["readbackBuffer()"]
    ReadbackTexture["readbackTexture()"]
    
    subgraph "Methods"
        Immediate["Immediate Readback"]
        Async["Asynchronous Readback"]
    end
    
    ReadbackBuffer & ReadbackTexture --> Immediate & Async
    
    Immediate --> WaitForCompletion["Wait for GPU Completion"]
    Async --> QueueReadback["Queue Readback Request"]
    QueueReadback --> CallbackLater["Process in Future Frame"]
```

Sources:
- src/modules/graphics/Graphics.cpp:474-512
- src/modules/graphics/GraphicsReadback.h

## Multi-Backend Design

The graphics system's multi-backend design allows LÖVE to work across different platforms and APIs while maintaining a consistent interface for games.

```mermaid
classDiagram
    class Graphics {
        <<abstract>>
        +createInstance()
        +newTexture()
        +newShader()
        +newBuffer()
        +draw()
        +present()
    }
    
    class OpenGLGraphics {
        -OpenGL gl
        -GLuint mainVAO
        +draw()
        +present()
    }
    
    class VulkanGraphics {
        -VkDevice device
        -VkPhysicalDevice physicalDevice
        -VkSwapchainKHR swapChain
        +draw()
        +present()
    }
    
    class MetalGraphics {
        -id<MTLDevice> device
        -id<MTLCommandQueue> commandQueue
        +draw()
        +present()
    }
    
    Graphics <|-- OpenGLGraphics
    Graphics <|-- VulkanGraphics
    Graphics <|-- MetalGraphics
```

Sources:
- src/modules/graphics/Graphics.cpp:109-193
- src/modules/graphics/opengl/Graphics.h:52-82
- src/modules/graphics/vulkan/Graphics.h:227-304
- src/modules/graphics/metal/Graphics.h:39-48

## Capabilities System

The graphics system provides a capabilities detection and reporting system that informs the game about hardware support for various features:

```mermaid
flowchart TD
    subgraph "Capabilities Structure"
        Features["Features Support \n(NPOT textures, shader features, etc.)"]
        Limits["System Limits \n(texture size, MSAA samples, etc.)"]
        TextureTypes["Supported Texture Types"]
    end
    
    Initialization["Backend Initialization"] --> DetectCapabilities["Detect Capabilities"]
    DetectCapabilities --> Features & Limits & TextureTypes
    Features & Limits & TextureTypes --> QueryAPI["Exposed via API"]
```

Sources:
- src/modules/graphics/Graphics.h:151-185
- src/modules/graphics/Graphics.h:207-212
- src/modules/graphics/opengl/OpenGL.cpp:383-450
- src/modules/graphics/vulkan/Graphics.cpp:764-799

## System Integration

The graphics system integrates with other LÖVE modules for complete functionality:

```mermaid
graph TD
    subgraph "LÖVE Modules"
        Graphics["Graphics Module"]
        Window["Window Module"]
        Image["Image Module"]
        Font["Font Module"]
        Filesystem["Filesystem Module"]
    end
    
    Window --"Window Creation\nInput Events"--> Graphics
    Image --"Image Loading\nData Conversion"--> Graphics
    Font --"Font Rendering"--> Graphics
    Filesystem --"Asset Loading"--> Graphics
    
    subgraph "External Libraries"
        SDL["SDL"]
        GLLib["OpenGL/GLAD"]
        Vulkan["Vulkan/VOLK"]
        Metal["Metal"]
    end
    
    Window --> SDL
    Graphics --> GLLib & Vulkan & Metal
    SDL --> GLLib & Vulkan & Metal
```

Sources:
- src/modules/graphics/Graphics.cpp:126-147
- src/modules/graphics/opengl/Graphics.cpp:135-146
- src/modules/graphics/vulkan/Graphics.cpp:95-146

## Conclusion

The LÖVE Graphics System provides a powerful abstraction layer over multiple graphics APIs (OpenGL, Vulkan, and Metal) with a consistent interface. This design allows games to run across different platforms while developers can work with a single, unified API. The system supports modern graphics features while maintaining backward compatibility with older hardware through its fallback pipeline.

---

