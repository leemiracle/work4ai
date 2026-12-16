<!-- source: DeepWiki mcp.deepwiki.com · repo HeapsIO/heaps · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/Buffer.hx
- h3d/Camera.hx
- h3d/Engine.hx
- h3d/Matrix.hx
- h3d/Quat.hx
- h3d/Vector.hx
- h3d/Vector4.hx
- h3d/col/Plane.hx
- h3d/col/Ray.hx
- h3d/col/Seg.hx
- h3d/impl/DX12Driver.hx
- h3d/impl/DirectXDriver.hx
- h3d/impl/Driver.hx
- h3d/impl/GlDriver.hx
- h3d/impl/MemoryManager.hx
- h3d/mat/Data.hx
- h3d/mat/Texture.hx
- h3d/prim/DynamicPrimitive.hx
- h3d/scene/Trail.hx
- hxd/Math.hx
- hxd/impl/Allocator.hx
- hxd/impl/CacheAllocator.hx
- hxd/impl/FIFOBufferAllocator.hx
- samples/Network.hx

</details>



This document explains the fundamental architecture of the Heaps engine, including its rendering pipeline, abstraction layers, and core components. It provides an overview of how the engine works internally and how different subsystems connect together.

## High-Level Architecture

Heaps is designed with a layered architecture that provides cross-platform support while maintaining high performance. The engine follows an object-oriented design with clear separation of concerns between the high-level orchestration and low-level GPU communication.

```mermaid
graph TD
    subgraph "Core Layer"
        Engine["h3d.Engine<br>Central control point"]
        Driver["h3d.impl.Driver<br>Graphics API abstraction"]
        Memory["h3d.impl.MemoryManager<br>Resource management"]
    end

    subgraph "Platform-Specific Implementations"
        GlDriver["h3d.impl.GlDriver<br>OpenGL/WebGL"]
        DXDriver["h3d.impl.DirectXDriver<br>DirectX 11"]
        DX12Driver["h3d.impl.DX12Driver<br>DirectX 12"]
    end

    subgraph "Resource Management"
        Texture["h3d.mat.Texture<br>Texture handling"]
        Buffer["h3d.Buffer<br>Vertex/index data"]
    end

    Engine --> Driver
    Engine --> Memory
    Driver --> GlDriver
    Driver --> DXDriver
    Driver --> DX12Driver
    Memory --> Texture
    Memory --> Buffer
```

Sources: 
- [h3d/Engine.hx:33-36]()
- [h3d/impl/Driver.hx:167-174]()
- [h3d/impl/MemoryManager.hx:23-31]()

### The Engine Class
The `h3d.Engine` class is the heart of the rendering system. It orchestrates frame timing, render target stacks, and dispatches draw calls to the active driver. It maintains statistics like `drawCalls` and `drawTriangles` for performance monitoring [h3d/Engine.hx:42-45]().

For details, see [Rendering Engine](#2.1).

### Driver Abstraction
Heaps abstracts graphics API differences through the `h3d.impl.Driver` interface [h3d/impl/Driver.hx:167](). This allows the engine to work across OpenGL, WebGL, and multiple versions of DirectX without changing higher-level logic. 

| Driver Class | Platform / API | Key File |
|--------------|----------------|----------|
| `GlDriver` | WebGL (JS), OpenGL (SDL/Linc) | [h3d/impl/GlDriver.hx:82]() |
| `DirectXDriver` | Windows DirectX 11 | [h3d/impl/DirectXDriver.hx:57]() |
| `DX12Driver` | Windows DirectX 12 | [h3d/impl/DX12Driver.hx:373]() |

For details, see [Driver Abstraction](#2.2).

### Memory Management
GPU memory is managed by `h3d.impl.MemoryManager`. It handles the allocation and lifecycle of `h3d.Buffer` and `h3d.mat.Texture` objects [h3d/impl/MemoryManager.hx:139-160](). The system includes an automatic garbage collection mechanism that disposes of textures not used for a specific duration (`autoDisposeKeepTime`) to prevent out-of-memory errors [h3d/impl/MemoryManager.hx:43-50]().

For details, see [Memory Management](#2.3).

## Core Entity Mapping

The following diagram bridges the high-level system concepts to the specific classes and interfaces found in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        RenderOrchestrator["Rendering Orchestrator"]
        ResourceAlloc["Resource Allocator"]
        GpuInterface["GPU Interface"]
        VRAM["Video RAM Management"]
    end

    subgraph "Code Entity Space"
        EngineClass["h3d.Engine"]
        DriverClass["h3d.impl.Driver"]
        MemManClass["h3d.impl.MemoryManager"]
        TextureClass["h3d.mat.Texture"]
        BufferClass["h3d.Buffer"]
    end

    RenderOrchestrator -.-> EngineClass
    GpuInterface -.-> DriverClass
    VRAM -.-> MemManClass
    ResourceAlloc -.-> TextureClass
    ResourceAlloc -.-> BufferClass

    EngineClass -- "calls" --> DriverClass
    EngineClass -- "owns" --> MemManClass
    MemManClass -- "allocates" --> TextureClass
    MemManClass -- "allocates" --> BufferClass
```

Sources:
- [h3d/Engine.hx:27-36]()
- [h3d/impl/MemoryManager.hx:23-31]()
- [h3d/mat/Texture.hx:8-26]()

## Rendering Pipeline Execution

The rendering pipeline follows a structured flow managed by the `Engine` and delegated to the `Driver`.

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Eng as h3d.Engine
    participant Mem as h3d.impl.MemoryManager
    participant Drv as h3d.impl.Driver

    App->>Eng: render(scene)
    Eng->>Drv: begin(frame)
    Eng->>Eng: selectShader(runtimeShader)
    Eng->>Drv: selectShader(shader)
    Eng->>Eng: renderBuffer(buffer, indexes, ...)
    Eng->>Eng: selectBuffer(buffer)
    Eng->>Mem: allocBuffer(buffer)
    Mem->>Drv: allocBuffer(buffer)
    Eng->>Drv: draw(indexes, start, count)
    Eng->>Drv: end()
    Drv->>Drv: present()
```

### Key Lifecycle Methods:
- **`begin()`**: Prepares the driver for a new frame [h3d/impl/Driver.hx:197]().
- **`selectShader()`**: Compiles (if needed) and activates a specific HXSL runtime shader [h3d/Engine.hx:138]().
- **`uploadShaderBuffers()`**: Sends uniform data to the GPU [h3d/Engine.hx:155]().
- **`draw()`**: Executes the actual primitive rendering [h3d/impl/Driver.hx:264]().

Sources:
- [h3d/Engine.hx:138-230]()
- [h3d/impl/Driver.hx:197-270]()
- [h3d/impl/MemoryManager.hx:139-152]()

## Math Foundations

The core architecture relies on a robust math library for transformations:
- **`h3d.Matrix`**: A 4x4 matrix implementation for 3D transformations [h3d/Matrix.hx:12]().
- **`h3d.Vector`**: A 3-component (x,y,z) vector used for positions and normals [h3d/Vector.hx:7]().
- **`h3d.Quat`**: Quaternions for smooth rotation interpolation [h3d/Quat.hx:5]().
- **`h3d.Camera`**: Manages view and projection matrices, supporting both perspective and orthographic modes [h3d/Camera.hx:5]().

Sources:
- [h3d/Matrix.hx:12-31]()
- [h3d/Vector.hx:7-12]()
- [h3d/Quat.hx:5-10]()
- [h3d/Camera.hx:31-33]()

---

