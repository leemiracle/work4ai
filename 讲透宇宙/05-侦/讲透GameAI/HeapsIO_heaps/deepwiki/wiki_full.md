# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- LICENSE
- README.md
- h3d/pass/Border.hx
- h3d/pass/Copy.hx
- h3d/pass/CubeCopy.hx
- h3d/pass/ScreenFx.hx
- h3d/shader/AlphaMSDF.hx
- h3d/shader/MinMaxShader.hx
- h3d/shader/ScreenShader.hx
- haxelib.json
- hxd/App.hx
- hxd/Cursor.hx
- hxd/DropFileEvent.hx
- hxd/Key.hx
- hxd/System.hl.hx
- hxd/System.js.hx
- hxd/Window.hl.hx
- hxd/Window.hx
- hxd/Window.js.hx
- samples/Cursor.hx

</details>



Heaps is a high-performance cross-platform game engine written in Haxe that provides a comprehensive solution for both 2D and 3D game development. This document provides a high-level overview of the Heaps engine architecture, its core components, and how they interact to create a cohesive graphics rendering system.

The Heaps engine is designed with flexibility and performance in mind, leveraging modern GPUs across desktop, mobile, and consoles [README.md:9-15](). It supports HTML5 (WebGL), Mobile (iOS/Android), Desktop (OpenGL/DirectX), and major consoles [README.md:11-16]().

## Engine Architecture

The Heaps engine implements a layered architecture where `h3d.Engine` orchestrates rendering through platform-specific `Driver` implementations. The `hxd.App` class serves as the standard entry point, providing automated setup for both 2D and 3D scenes [hxd/App.hx:13-34]().

**High-Level Architecture**

```mermaid
graph TB
    App["hxd.App"] --> Engine["h3d.Engine"]
    App --> s2d["s2d: h2d.Scene"]
    App --> s3d["s3d: h3d.scene.Scene"]
    App --> sevents["sevents: hxd.SceneEvents"]
    
    subgraph "Core Orchestration"
        Engine --> mainLoop["hxd.System.mainLoop()"]
        mainLoop --> present["driver.present()"]
    end
    
    subgraph "Platform Layer"
        System["hxd.System"] --> Window["hxd.Window"]
        Window --> SDL["sdl.Window (hlsdl)"]
        Window --> DX["dx.Window (hldx)"]
        Window --> JS["js.html.CanvasElement (js)"]
    end
    
    subgraph "Scene Systems"
        s2d --> Render2D["h2d.Scene.render()"]
        s3d --> Render3D["h3d.scene.Scene.render()"]
    end
```
Sources: [hxd/App.hx:13-51](), [hxd/System.hl.hx:69-95](), [hxd/Window.hl.hx:102-131](), [hxd/Window.js.hx:92-186]().

### Core Application Lifecycle

A typical Heaps application starts via `hxd.System.start()`, which initializes the windowing system and begins the main loop [hxd/System.hl.hx:113-132](). The `hxd.App` class manages the high-level frame flow:
1.  **Update Phase**: `hxd.Timer.update()` followed by `update(dt)` for game logic [hxd/App.hx:196-199]().
2.  **Event Phase**: `hxd.SceneEvents.checkEvents()` processes input [hxd/App.hx:197]().
3.  **Render Phase**: `h3d.Engine.render(this)` triggers the drawing of 3D and then 2D scenes [hxd/App.hx:127-130]().

**Main Loop Execution**

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `hxd.System` | Platform event processing (SDL/DX/JS) and frame presentation. | [hxd/System.hl.hx:69-95]() |
| `hxd.Window` | Manages native window handles, resize events, and mouse modes. | [hxd/Window.hl.hx:40-131]() |
| `hxd.Timer` | Calculates delta time (`dt`) and tracks frame counts. | [hxd/App.hx:196-201]() |
| `h3d.Engine` | Low-level GPU state management and draw call orchestration. | [hxd/App.hx:204]() |

Sources: [hxd/System.hl.hx:69-95](), [hxd/App.hx:195-205]().

## Scene Management

Scene management is split between `h2d.Scene` (2D) and `h3d.scene.Scene` (3D). The `hxd.App` class initializes both by default, allowing for hybrid 2D/3D applications [hxd/App.hx:145-146]().

### 2D and 3D Interaction

The `hxd.SceneEvents` class acts as a bridge for input, dispatching events to both 2D and 3D hierarchies [hxd/App.hx:148-150]().

```mermaid
classDiagram
    class App {
        +engine: h3d.Engine
        +s2d: h2d.Scene
        +s3d: h3d.scene.Scene
        +sevents: hxd.SceneEvents
        +init()
        +update(dt: Float)
    }
    class SceneEvents {
        +addScene(scene)
        +checkEvents()
    }
    class Engine {
        +driver: Driver
        +render(drawable: IDrawable)
    }
    App --> SceneEvents
    App --> Engine
    SceneEvents ..> s2d
    SceneEvents ..> s3d
```
Sources: [hxd/App.hx:13-34](), [hxd/App.hx:136-160]().

## Input and Windowing System

Heaps abstracts user input through `hxd.Key` and `hxd.Window`. The windowing system is platform-specific, handling everything from cursor management to drag-and-drop [hxd/Window.hl.hx:206-231]().

### Key Entities in Input Space

*   **`hxd.Window`**: The primary interface for window properties (width, height, title) and mouse modes (Absolute, Relative) [hxd/Window.hl.hx:40-72]().
*   **`hxd.Key`**: Provides standardized key codes and mouse button constants [hxd/Key.hx:7-162]().
*   **`hxd.System`**: Handles the low-level loop initialization and platform-specific cursor setting [hxd/System.js.hx:86-118]().

**Window Event Flow**

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Sys as hxd.System
    participant Win as hxd.Window
    participant App as hxd.App

    OS->>Sys: processEvents()
    Sys->>Win: dispatchEvent(e)
    Win->>Win: eventTargets(e)
    Win->>App: sevents.checkEvents()
```
Sources: [hxd/System.hl.hx:71-77](), [hxd/Window.hl.hx:152-155](), [hxd/App.hx:197]().

## Post-Processing and Screen Effects

Heaps provides a specialized system for full-screen effects via `h3d.pass.ScreenFx`. This allows for efficient implementation of shaders that operate on the entire screen or specific textures [h3d/pass/ScreenFx.hx:3-18]().

### Screen Effect Entities

*   **`h3d.pass.ScreenFx`**: A helper class that manages a `ScreenShader`, a `Pass`, and a `Primitive` (usually a `Plane2D`) to render a shader across a target [h3d/pass/ScreenFx.hx:3-9]().
*   **`h3d.pass.Copy`**: A high-performance utility for copying textures using the GPU, utilizing `ScreenFx` internally if hardware-accelerated copy is unavailable [h3d/pass/Copy.hx:115-127]().
*   **`h3d.shader.ScreenShader`**: The base class for shaders intended for use with `ScreenFx` [h3d/pass/ScreenFx.hx:3]().

**ScreenFx Execution Flow**
1.  **Select Material**: `engine.selectMaterial(pass)` sets the blend and depth states [h3d/pass/ScreenFx.hx:54]().
2.  **Select Shader**: `engine.selectShader(rts)` activates the linked HXSL shader [h3d/pass/ScreenFx.hx:55]().
3.  **Upload Buffers**: `engine.uploadShaderBuffers` sends parameters and globals to the GPU [h3d/pass/ScreenFx.hx:60]().
4.  **Draw**: `primitive.render(engine)` draws the quad [h3d/pass/ScreenFx.hx:62]().

Sources: [h3d/pass/ScreenFx.hx:41-65](), [h3d/pass/Copy.hx:81-127]().

## Roadmap for Codebase Navigation

To understand the Heaps codebase, engineers should follow this path:

1.  **`hxd.App`**: Understand how the engine is initialized and how the main loop is structured [hxd/App.hx]().
2.  **`hxd.System` / `hxd.Window`**: Explore platform-specific implementations (HashLink vs JS) for windowing and event dispatching [hxd/System.hl.hx](), [hxd/Window.js.hx]().
3.  **`h3d.Engine`**: Study the core rendering orchestration and how it interacts with `h3d.impl.Driver` (not provided in this snippet but referenced).
4.  **`h2d` and `h3d.scene`**: Dive into the 2D and 3D scene graphs to see how objects are synchronized and rendered [hxd/App.hx:127-130]().
5.  **`hxsl`**: Learn the shader language pipeline that powers all materials in the engine.

Sources: [hxd/App.hx](), [hxd/System.hl.hx](), [hxd/Window.hl.hx](), [h3d/pass/ScreenFx.hx]().

---

# Page: Core Architecture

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

# Page: Rendering Engine

# Rendering Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/Engine.hx
- h3d/impl/DX12Driver.hx
- h3d/impl/DirectXDriver.hx
- h3d/impl/Driver.hx
- h3d/impl/GlDriver.hx
- h3d/impl/MemoryManager.hx
- h3d/mat/Data.hx
- h3d/mat/Texture.hx
- h3d/pass/Border.hx
- h3d/pass/Copy.hx
- h3d/pass/CubeCopy.hx
- h3d/pass/ScreenFx.hx
- h3d/shader/AlphaMSDF.hx
- h3d/shader/MinMaxShader.hx
- h3d/shader/ScreenShader.hx
- hxd/App.hx

</details>



The `h3d.Engine` class is the central orchestrator of the Heaps rendering system. It manages the frame-by-frame rendering lifecycle, coordinates between high-level scene objects and low-level GPU drivers, and provides a unified interface for render target management, shader selection, and draw call submission. The Engine sits between application code and platform-specific drivers, abstracting GPU operations while tracking performance metrics.

For information about the platform-specific driver implementations, see Driver Abstraction. For GPU memory allocation and management, see Memory Management.

---

## Engine Architecture

The `h3d.Engine` class follows a singleton pattern and acts as the primary interface between the application and the GPU. It owns the platform-specific driver instance and coordinates all rendering operations.

**Engine Initialization and Platform Selection**

```mermaid
graph TB
    App["hxd.App"]
    Engine["h3d.Engine"]
    
    subgraph "Platform Detection"
        JS["#if js"]
        HLSDL["#if hlsdl"]
        HLDX["#if hldx"]
        USESYS["#if usesys"]
    end
    
    subgraph "Driver Implementations"
        GlDriver["h3d.impl.GlDriver"]
        DX12Driver["h3d.impl.DX12Driver"]
        DirectXDriver["h3d.impl.DirectXDriver"]
        VulkanDriver["h3d.impl.VulkanDriver"]
        SysDriver["haxe.GraphicsDriver"]
        NullDriver["h3d.impl.NullDriver"]
    end
    
    App --> Engine
    Engine --> JS
    Engine --> HLSDL
    Engine --> HLDX
    Engine --> USESYS
    
    JS --> GlDriver
    HLSDL --> GlDriver
    HLSDL --> VulkanDriver
    HLDX --> DX12Driver
    HLDX --> DirectXDriver
    USESYS --> SysDriver
    Engine -.macro.-> NullDriver
```
Sources: [h3d/Engine.hx:76-112]()

**Core Engine State**

```mermaid
graph LR
    subgraph "h3d.Engine State"
        Driver["driver: h3d.impl.Driver"]
        Mem["mem: h3d.impl.MemoryManager"]
        Window["window: hxd.Window"]
        
        Width["width: Int"]
        Height["height: Int"]
        Ready["ready: Bool"]
        InRender["inRender: Bool"]
        
        Stats["drawTriangles: Float<br/>drawCalls: Int<br/>dispatches: Int<br/>shaderSwitches: Int"]
        
        TargetStack["targetStack: TargetTmp"]
        ResCache["resCache: Map<{},Dynamic>"]
    end
```
Sources: [h3d/Engine.hx:27-70]()

---

## Initialization Lifecycle

The Engine initialization is a two-phase process that handles driver creation and resource allocation.

**Initialization Flow**

```mermaid
sequenceDiagram
    participant App as hxd.App
    participant Engine as h3d.Engine
    participant Driver as h3d.impl.Driver
    participant Mem as h3d.impl.MemoryManager
    participant Window as hxd.Window
    
    App->>Engine: new()
    Engine->>Window: getInstance()
    Engine->>Engine: setCurrent()
    Note over Engine: Select driver based on<br/>compile flags
    Engine->>Driver: new GlDriver/DX12Driver/etc
    
    App->>Engine: init()
    Engine->>Driver: init(onCreate, !hardware)
    Note over Driver: Async driver initialization
    Driver-->>Engine: onCreate(disposed=false)
    Engine->>Mem: new MemoryManager(driver)
    Engine->>Mem: init()
    Mem->>Mem: initIndexes()
    Engine->>Driver: resize(width, height)
    Engine->>Engine: onReady()
    Engine->>Engine: ready = true
```
The `init()` method initializes the driver asynchronously [h3d/Engine.hx:130-132](). The `onCreate` callback is invoked when initialization completes, with `disposed=false` for first initialization or `disposed=true` if the context was lost and recreated [h3d/Engine.hx:238-261]().

**Context Loss Handling**
When the GPU context is lost (e.g., `DXGI_ERROR_DEVICE_REMOVED` in DirectX [h3d/impl/DirectXDriver.hx:194-199]()), the Engine coordinates resource recreation. The `MemoryManager` sorts textures by LRU and can dispose of them to free memory [h3d/impl/MemoryManager.hx:179-192]().

---

## Frame Orchestration

The Engine orchestrates each frame through a begin-render-end cycle that manages state, statistics, and render targets.

**Frame Rendering Cycle**

```mermaid
sequenceDiagram
    participant App as hxd.App
    participant Engine as h3d.Engine
    participant Scene as h2d.Scene / h3d.scene.Scene
    participant Driver as h3d.impl.Driver
    
    App->>Engine: begin()
    Engine->>Engine: inRender = true
    Engine->>Engine: Reset statistics
    Note over Engine: drawTriangles = 0<br/>drawCalls = 0<br/>shaderSwitches = 0
    Engine->>Driver: begin(frameCount)
    opt backgroundColor != null
        Engine->>Engine: clear(backgroundColor, 1, 0)
    end
    
    App->>Scene: render(engine)
    loop For each drawable object
        Scene->>Engine: selectShader(shader)
        Engine->>Driver: selectShader(shader)
        Scene->>Engine: selectMaterial(pass)
        Engine->>Driver: selectMaterial(pass)
        Scene->>Engine: renderIndexed/renderQuadBuffer/etc
        Engine->>Driver: draw(indexes, start, count)
        Note over Engine: drawCalls++<br/>drawTriangles += count
    end
    
    App->>Engine: end()
    Engine->>Engine: inRender = false
    Engine->>Driver: end()
    Engine->>Engine: Update fps statistics
```
Sources: [h3d/Engine.hx:298-324](), [h3d/Engine.hx:422-437]()

**Statistics Tracking**
The Engine tracks key performance metrics during rendering [h3d/Engine.hx:42-45]():

| Statistic | Type | Description |
|-----------|------|-------------|
| `drawTriangles` | Float | Total triangles submitted to GPU this frame |
| `drawCalls` | Int | Number of draw calls issued |
| `dispatches` | Int | Number of compute dispatches |
| `shaderSwitches` | Int | Number of shader program changes |
| `fps` | Float | Smoothed frames per second [h3d/Engine.hx:51]() |

---

## Render Target Management

The Engine maintains a stack of render targets, allowing nested rendering to textures. This is essential for post-processing, shadow maps, and multi-pass rendering.

**Render Target Stack Structure**

```mermaid
graph TB
    subgraph "Target Stack (LIFO)"
        Top["targetStack: TargetTmp"]
        Top --> T1["TargetTmp (Texture A)"]
        T1 --> T2["TargetTmp (Texture B)"]
        T2 --> T3["TargetTmp (null/Backbuffer)"]
    end
    
    Pool["targetTmp: TargetTmp (Recycled)"]
    
    Current["currentTargetTex<br/>currentTargetLayer<br/>currentTargetMip<br/>currentDepthBinding"]
    
    Top -.cached state.-> Current
```
The stack uses a pooling system (`targetTmp`) to avoid allocations during rendering [h3d/Engine.hx:59-60]().

**Target Operations**
The `needFlushTarget` flag tracks when the target stack state differs from the driver state. Actual driver calls are deferred until drawing occurs via `flushTarget()` [h3d/Engine.hx:330-399]().

**Depth Buffer Binding Modes**
Defined in the `DepthBinding` enum [h3d/Engine.hx:20-25]():
- `ReadWrite`: Normal depth testing and writing.
- `ReadOnly`: Depth test without writing to the buffer.
- `DepthOnly`: Render to the depth buffer only.
- `NotBound`: No depth buffer used.

---

## Buffer Rendering Interface

The Engine provides multiple high-level drawing methods that abstract index buffer management.

**Drawing Methods**

```mermaid
graph TB
    subgraph "High-Level Draw Calls"
        RenderTri["renderTriBuffer"]
        RenderQuad["renderQuadBuffer"]
        RenderIndexed["renderIndexed"]
        RenderMulti["renderMultiBuffers"]
        RenderInstanced["renderInstanced"]
    end
    
    subgraph "Index Buffer Management"
        TriIdx["mem.getTriIndexes"]
        QuadIdx["mem.getQuadIndexes"]
        CustomIdx["h3d.Indexes"]
    end
    
    subgraph "Low-Level Operations"
        SelectBuf["selectBuffer"]
        DriverDraw["driver.draw"]
        DriverDrawInst["driver.drawInstanced"]
    end
    
    RenderTri --> TriIdx
    RenderQuad --> QuadIdx
    RenderIndexed --> CustomIdx
    
    TriIdx --> SelectBuf
    QuadIdx --> SelectBuf
    CustomIdx --> SelectBuf
    
    SelectBuf --> DriverDraw
    RenderInstanced --> DriverDrawInst
```
Sources: [h3d/Engine.hx:167-230]()

**Render Call Example Flow**
When rendering a quad (4 vertices forming 2 triangles):
1. `engine.renderQuadBuffer(buffer, 0, -1)` is called [h3d/Engine.hx:171]().
2. Engine calls `mem.getQuadIndexes(buffer.vertices)` to get pre-allocated quad indexes [h3d/Engine.hx:172]().
3. `selectBuffer(buffer)` binds the vertex buffer if not already bound [h3d/Engine.hx:184]().
4. `driver.draw(indexes, startTri * 3, drawTri)` submits the draw call [h3d/Engine.hx:186]().
5. Statistics are updated: `drawTriangles += drawTri`, `drawCalls++` [h3d/Engine.hx:187-188]().

---

## Shader and Material Selection

The Engine provides a thin wrapper over driver shader/material operations while tracking state changes for statistics.

**Selection Flow**
1. `selectShader(shader)`: Flushes targets and invokes `driver.selectShader(shader)`. If the driver indicates a change, `shaderSwitches` is incremented [h3d/Engine.hx:138-142]().
2. `selectMaterial(pass)`: Directly invokes `driver.selectMaterial(pass)` to set blending, depth, and stencil states [h3d/Engine.hx:144-146]().

Sources: [h3d/Engine.hx:138-146]()

---

## Memory Management Integration

The Engine owns the `MemoryManager` instance which handles all GPU memory allocations and automatic cleanup.

**Memory Manager Relationship**
The `MemoryManager` tracks `bufferMemory` and `texMemory` usage [h3d/impl/MemoryManager.hx:37-38](). It provides automatic disposal of textures that haven't been used for a specific time (`autoDisposeKeepTime`) [h3d/impl/MemoryManager.hx:43]().

**Garbage Collection Trigger**
When GPU memory is full, the `MemoryManager` invokes its `garbage()` callback [h3d/impl/MemoryManager.hx:90-92](). It sorts textures by LRU and disposes of them until space is reclaimed [h3d/impl/MemoryManager.hx:179-192]().

Sources: [h3d/Engine.hx:35](), [h3d/impl/MemoryManager.hx:23-46]()

---

## Resource Caching

The Engine maintains a resource cache (`resCache`) for sharing common resources like `ScreenFx` instances [h3d/Engine.hx:70]().

**Example: Texture Copying**
The `h3d.pass.Copy` class uses the engine's `resCache` to store a singleton instance of itself to avoid re-allocation during texture copies [h3d/pass/Copy.hx:119-123]().

---

## Window and Context Management

The Engine responds to window events and manages fullscreen/windowed mode.

**Window Resize Flow**
When the window resizes, the engine updates its internal `width` and `height` and notifies the driver [h3d/Engine.hx:240-244](). If `autoResize` is enabled, it triggers an `onResized()` callback [h3d/Engine.hx:294]().

Sources: [h3d/Engine.hx:269-276](), [h3d/Engine.hx:289-296]()

---

## Singleton Pattern

The Engine uses a static singleton pattern.

**Current Engine Management**
The current active engine is stored in a static `CURRENT` variable [h3d/Engine.hx:114](). It can be retrieved via `h3d.Engine.getCurrent()` [h3d/Engine.hx:121-123](). In multi-driver environments, each engine is assigned a unique `id` [h3d/Engine.hx:28-31]().

Sources: [h3d/Engine.hx:114-128]()

---

# Page: Driver Abstraction

# Driver Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/Engine.hx
- h3d/impl/DX12Driver.hx
- h3d/impl/DirectXDriver.hx
- h3d/impl/Driver.hx
- h3d/impl/GlDriver.hx
- h3d/impl/MemoryManager.hx
- h3d/impl/ShaderCache.hx
- h3d/mat/Data.hx
- h3d/mat/Texture.hx
- hxd/fmt/fbx/Writer.hx
- hxsl/CacheFile.hx
- hxsl/CacheFile2.hx
- hxsl/CacheFileBuilder.hx

</details>



The Driver Abstraction layer in Heaps provides a unified interface for GPU operations across different graphics APIs. The `h3d.impl.Driver` class defines the interface, with platform-specific implementations for OpenGL/WebGL, DirectX 11, and DirectX 12. This abstraction enables the same rendering code to work across Windows (DirectX), Linux/Mac (OpenGL), and web browsers (WebGL).

## Overview

The driver abstraction sits at the foundation of the rendering engine, handling all low-level GPU operations including texture allocation, buffer management, shader compilation, and draw calls. The `h3d.Engine` class interacts with the driver through this unified interface, while concrete implementations translate these calls to platform-specific API commands.

**Driver Class Hierarchy**

```mermaid
classDiagram
    class Driver {
        <<abstract>>
        +hasFeature(f: Feature) bool
        +allocTexture(t: Texture) Texture
        +allocBuffer(b: Buffer) GPUBuffer
        +selectShader(shader: RuntimeShader) bool
        +uploadShaderBuffers(buffers: Buffers, which: BufferKind)
        +draw(ibuf: Buffer, startIndex: int, ntriangles: int)
        +setRenderTarget(tex: Texture, layer: int, mipLevel: int)
        +clear(color: Vector4, depth: Float, stencil: Int)
        +begin(frame: int)
        +end()
    }
    
    class GlDriver {
        -gl: GL
        -programs: Map~Int,CompiledProgram~
        -commonFB: Framebuffer
        -curShader: CompiledProgram
        -glES: Null~Float~
        -shaderVersion: Null~Int~
        +selectShader(shader: RuntimeShader)
        +uploadShaderBuffers(buf: Buffers, which: BufferKind)
    }
    
    class DX12Driver {
        -frames: Array~DxFrame~
        -compiledShaders: Map~Int,CompiledShader~
        -currentShader: CompiledShader
        -bufferAllocator: BufferAllocator
        +selectShader(shader: RuntimeShader)
        +uploadShaderBuffers(buffers: Buffers, which: BufferKind)
        +transition(res: ResourceData, to: ResourceState)
    }
    
    class DirectXDriver {
        -driver: DriverInstance
        -shaders: Map~Int,CompiledShader~
        -currentShader: CompiledShader
        -defaultTarget: RenderTargetView
        +selectShader(shader: RuntimeShader)
        +uploadShaderBuffers(buf: Buffers, which: BufferKind)
    }
    
    Driver <|-- GlDriver
    Driver <|-- DX12Driver
    Driver <|-- DirectXDriver
```

Sources: [h3d/impl/Driver.hx:167-167](), [h3d/impl/GlDriver.hx:82-126](), [h3d/impl/DX12Driver.hx:491-520](), [h3d/impl/DirectXDriver.hx:57-113]()

## Driver Selection and Initialization

The engine automatically selects the appropriate driver based on compilation flags and platform availability. Driver initialization occurs during engine construction.

**Driver Selection Logic**

```mermaid
flowchart TD
    Start["h3d.Engine constructor"] --> CheckTarget{"Check compilation target"}
    CheckTarget -->|"js or hlsdl or usegl"| GlDriver["h3d.impl.GlDriver"]
    CheckTarget -->|"hldx && dx12"| DX12Driver["h3d.impl.DX12Driver"]
    CheckTarget -->|"hldx && !dx12"| DirectXDriver["h3d.impl.DirectXDriver"]
    CheckTarget -->|"usesys"| SysDriver["haxe.GraphicsDriver"]
    
    GlDriver --> Init["driver.init(onCreate, !hardware)"]
    DX12Driver --> Init
    DirectXDriver --> Init
    SysDriver --> Init
```

Sources: [h3d/Engine.hx:92-111](), [h3d/Engine.hx:130-132]()

## Driver Interface

The `h3d.impl.Driver` class defines the interface for GPU operations. Concrete implementations must provide all functionality specified by this interface.

### Core Driver Methods

| Method | Purpose | Implementation Example |
|--------|---------|-----------|
| `allocTexture(t: Texture)` | Allocates GPU texture memory | `gl.createTexture()` in GlDriver |
| `allocBuffer(b: Buffer)` | Allocates vertex/index buffer | `gl.createBuffer()` in GlDriver |
| `selectShader(shader: RuntimeShader)` | Compiles and binds shader program | `gl.useProgram()` in GlDriver |
| `uploadShaderBuffers(buffers: Buffers, which: BufferKind)` | Uploads uniform/texture data | `gl.uniform4fv()` in GlDriver |
| `draw(ibuf: Buffer, start: Int, count: Int)` | Issues indexed draw call | `gl.drawElements()` in GlDriver |
| `clear(?color, ?depth, ?stencil)` | Clears buffers | `gl.clear()` in GlDriver |

Sources: [h3d/impl/Driver.hx:179-346](), [h3d/impl/GlDriver.hx:567-578](), [h3d/impl/GlDriver.hx:610-618]()

### Feature Detection

Drivers report capabilities through the `hasFeature` method, enabling the engine to adjust rendering paths based on hardware support.

| Feature | Description |
|---------|-------------|
| `StandardDerivatives` | Support for `ddx`/`ddy` in shaders |
| `FloatTextures` | Ability to allocate floating point textures |
| `MultipleRenderTargets` | Rendering to multiple targets in one pass |
| `ShaderModel3` | Advanced shader operations support |
| `InstancedRendering` | Hardware support for drawing multiple instances |

Sources: [h3d/impl/Driver.hx:37-92](), [h3d/impl/GlDriver.hx:222-232]()

## Driver Implementations

### GlDriver (OpenGL/WebGL)

`GlDriver` implements the driver interface for OpenGL on desktop (via SDL) and WebGL in browsers.

**Key Implementation Details:**
- Maintains a `Map<Int, CompiledProgram>` keyed by shader signature [h3d/impl/GlDriver.hx:107]().
- Compiles HXSL to GLSL using `hxsl.GlslOut` [h3d/impl/GlDriver.hx:39]().
- Detects OpenGL ES version to adjust shader syntax and extensions [h3d/impl/GlDriver.hx:192-212]().
- Uses `VertexArray` objects to manage buffer bindings [h3d/impl/GlDriver.hx:93]().

**Shader Selection Flow:**
```mermaid
sequenceDiagram
    participant E as "h3d.Engine"
    participant D as "GlDriver"
    participant GL as "OpenGL API"
    
    E->>D: selectShader(runtimeShader)
    D->>D: lookup CompiledProgram in map
    alt Not Cached
        D->>D: compile vertex & fragment GLSL
        D->>GL: gl.createProgram()
        D->>GL: gl.linkProgram()
    end
    D->>GL: gl.useProgram(program)
```
Sources: [h3d/impl/GlDriver.hx:469-565](), [h3d/impl/GlDriver.hx:308-339]()

### DX12Driver (DirectX 12)

`DX12Driver` provides a modern low-level implementation for DirectX 12.

**Key Implementation Details:**
- Implements explicit resource state management using barriers via `transition()` [h3d/impl/DX12Driver.hx:904-964]().
- Manages descriptor heaps for SRV, CBV, and Samplers [h3d/impl/DX12Driver.hx:504-510]().
- Uses a `BufferAllocator` with pages to manage GPU-visible upload memory [h3d/impl/DX12Driver.hx:127-148]().
- Records commands into `CommandList` which are executed at the end of the frame [h3d/impl/DX12Driver.hx:203]().

**Resource Management:**
```mermaid
flowchart TD
    Transition["DX12Driver.transition(resource, targetState)"]
    Transition --> Check{"resource.state == targetState?"}
    Check -- No --> AddBarrier["Add ResourceBarrier to pending list"]
    Check -- Yes --> Done["Done"]
    
    Flush["DX12Driver.flushTransitions()"]
    Flush --> CallAPI["commandList.resourceBarriers(pendingList)"]
```
Sources: [h3d/impl/DX12Driver.hx:904-964](), [h3d/impl/DX12Driver.hx:198-220]()

### DirectXDriver (DirectX 11)

`DirectXDriver` implements the interface for DirectX 11, used when `dx12` flag is absent.

**Key Implementation Details:**
- Manages `PipelineState` for vertex and pixel stages [h3d/impl/DirectXDriver.hx:45-55]().
- Compiles HXSL to HLSL bytecode using the `dx` library [h3d/impl/DirectXDriver.hx:135]().
- Handles render target views (RTV) and depth stencil views (DSV) explicitly [h3d/impl/DirectXDriver.hx:202-226]().

Sources: [h3d/impl/DirectXDriver.hx:57-124](), [h3d/impl/DirectXDriver.hx:213-226]()

## Data Flow: From Engine to GPU

The `h3d.Engine` coordinates with the `MemoryManager` and `Driver` to move data.

```mermaid
flowchart LR
    subgraph "Engine Space"
        Engine["h3d.Engine"]
        Mem["h3d.impl.MemoryManager"]
    end
    
    subgraph "Driver Space"
        Driver["h3d.impl.Driver"]
        Res["GPU Resources (Texture/Buffer)"]
    end
    
    Engine -->|selectMaterial| Driver
    Engine -->|draw| Driver
    Mem -->|allocTexture| Driver
    Driver -->|API Call| Res
```

Sources: [h3d/Engine.hx:130-157](), [h3d/impl/MemoryManager.hx:236-240]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/Buffer.hx
- h3d/Engine.hx
- h3d/impl/DX12Driver.hx
- h3d/impl/DirectXDriver.hx
- h3d/impl/Driver.hx
- h3d/impl/GlDriver.hx
- h3d/impl/MemoryManager.hx
- h3d/mat/Data.hx
- h3d/mat/Texture.hx
- h3d/prim/DynamicPrimitive.hx
- h3d/scene/Trail.hx
- hxd/FloatBuffer.hx
- hxd/IndexBuffer.hx
- hxd/impl/Allocator.hx
- hxd/impl/CacheAllocator.hx
- hxd/impl/FIFOBufferAllocator.hx

</details>



This document explains Heaps' GPU memory management system, covering how textures and buffers are allocated, tracked, and automatically garbage collected when GPU memory runs low. The system is implemented through `h3d.impl.MemoryManager` which coordinates with platform-specific drivers to manage GPU resources efficiently.

For information about CPU-side resource loading and caching, see [Resource Management](#6). For details on the driver abstraction layer, see [Driver Abstraction](#2.2).

---

## System Architecture

The memory management system consists of three primary layers: the `MemoryManager` which tracks allocations, the `Driver` abstraction which provides platform-agnostic allocation interfaces, and platform-specific driver implementations that perform actual GPU allocations.

```mermaid
graph TB
    subgraph "Application Layer"
        Texture["h3d.mat.Texture<br/>texture instance"]
        Buffer["h3d.Buffer<br/>buffer instance"]
    end
    
    subgraph "Memory Management Layer"
        MemManager["h3d.impl.MemoryManager<br/>- bufferMemory: Float<br/>- texMemory: Float<br/>- textures: Array<br/>- buffers: Array"]
        
        AllocTexture["allocTexture()<br/>track & allocate"]
        DeleteTexture["deleteTexture()<br/>dispose & untrack"]
        AllocBuffer["allocBuffer()<br/>track & allocate"]
        FreeBuffer["freeBuffer()<br/>dispose & untrack"]
        Garbage["garbage()<br/>auto-disposal trigger"]
        CleanTextures["cleanTextures()<br/>LRU-based cleanup"]
    end
    
    subgraph "Driver Abstraction"
        Driver["h3d.impl.Driver<br/>platform-agnostic interface"]
        AllocTex["allocTexture()"]
        DisposeTex["disposeTexture()"]
        AllocBuf["allocBuffer()"]
        DisposeBuf["disposeBuffer()"]
        AllocDepth["allocDepthBuffer()"]
        DisposeDepth["disposeDepthBuffer()"]
    end
    
    subgraph "Platform Implementations"
        GlDriver["GlDriver<br/>OpenGL/WebGL"]
        DX12Driver["DX12Driver<br/>DirectX 12"]
        DirectXDriver["DirectXDriver<br/>DirectX 9/11"]
        
        GLAlloc["gl.createTexture()<br/>gl.createBuffer()"]
        DX12Alloc["createCommittedResource()<br/>BufferAllocator"]
        DXAlloc["createTexture2d()<br/>createBuffer()"]
    end
    
    Texture --> AllocTexture
    Texture --> DeleteTexture
    Buffer --> AllocBuffer
    Buffer --> FreeBuffer
    
    AllocTexture --> AllocTex
    DeleteTexture --> DisposeTex
    AllocBuffer --> AllocBuf
    FreeBuffer --> DisposeBuf
    
    AllocTexture -.->|"on failure"| Garbage
    AllocBuffer -.->|"on failure"| Garbage
    Garbage --> CleanTextures
    
    AllocTex --> GlDriver
    AllocTex --> DX12Driver
    AllocTex --> DirectXDriver
    
    GlDriver --> GLAlloc
    DX12Driver --> DX12Alloc
    DirectXDriver --> DXAlloc
    
    MemManager -.->|"owns"| Driver
```

**Sources:** [h3d/impl/MemoryManager.hx:23-250](), [h3d/impl/Driver.hx:179-346](), [h3d/mat/Texture.hx:1-150]()

---

## Memory Manager Core

The `h3d.impl.MemoryManager` class is the central component responsible for tracking all GPU memory allocations. It maintains separate counters for buffer memory (`bufferMemory`) and texture memory (`texMemory`), ensuring GPU memory usage is monitored and cleaned up when necessary.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `driver` | `h3d.impl.Driver` | Reference to platform-specific driver [h3d/impl/MemoryManager.hx:29]() |
| `buffers` | `Array<Buffer>` | All allocated buffers [h3d/impl/MemoryManager.hx:30]() |
| `textures` | `Array<h3d.mat.Texture>` | All allocated textures [h3d/impl/MemoryManager.hx:31]() |
| `bufferMemory` | `Float` | Current buffer memory usage in bytes [h3d/impl/MemoryManager.hx:37]() |
| `texMemory` | `Float` | Current texture memory usage in bytes [h3d/impl/MemoryManager.hx:38]() |
| `autoDisposeKeepTime` | `Float` | Time (seconds) to keep unused textures (default: 3.0) [h3d/impl/MemoryManager.hx:43]() |
| `autoDisposeGpuFreeMB` | `Float` | Target free memory threshold in MB (default: 1024) [h3d/impl/MemoryManager.hx:48]() |

**Sources:** [h3d/impl/MemoryManager.hx:23-54]()

---

## Texture Allocation Flow

Texture allocation follows a multi-step process with automatic retry and garbage collection. The flow includes memory size calculation, driver allocation, and fallback to cleanup when memory is exhausted.

```mermaid
graph TB
    Start["Texture.alloc()"]
    CheckExists{"t.t == null?"}
    CallMemAlloc["mem.allocTexture(t)"]
    
    CalcSize["Calculate memSize(t)<br/>width × height × format × layers × mips"]
    CheckAutoDispose{"autoDisposeMemory()"}
    
    TryAlloc["driver.allocTexture(t) or<br/>driver.allocDepthBuffer(t)"]
    AllocSuccess{"success?"}
    
    AddToList["textures.push(t)<br/>texMemory += size"]
    Done["Done"]
    
    CheckDisposed{"driver<br/>disposed?"}
    Return["Return early"]
    
    TryFree["tryFreeMemory()"]
    CleanOld["cleanTextures(false)<br/>dispose unused textures"]
    AnyFreed{"freed<br/>any?"}
    Garbage["garbage()"]
    Error["errorOutOfMemory()"]
    
    Start --> CheckExists
    CheckExists -->|"yes"| CallMemAlloc
    CheckExists -->|"no"| Done
    
    CallMemAlloc --> CheckAutoDispose
    CheckAutoDispose --> TryAlloc
    
    TryAlloc --> AllocSuccess
    AllocSuccess -->|"yes"| AddToList
    AllocSuccess -->|"no"| CheckDisposed
    
    AddToList --> Done
    
    CheckDisposed -->|"yes"| Return
    CheckDisposed -->|"no"| TryFree
    TryFree --> CleanOld
    CleanOld --> AnyFreed
    AnyFreed -->|"yes"| TryAlloc
    AnyFreed -->|"no"| Garbage
    Garbage --> TryAlloc
```

**Sources:** [h3d/impl/MemoryManager.hx:235-250](), [h3d/impl/MemoryManager.hx:165-177](), [h3d/mat/Texture.hx:156-159]()

### Memory Size Calculation

Texture memory size is calculated based on dimensions, pixel format, mipmap levels, and layer count:

```haxe
function memSize( t : h3d.mat.Texture ) {
    if( t.flags.has(AsyncLoading) && t.flags.has(Loading) )
        return 4; // 1x1 pixel placeholder
    var size = hxd.Pixels.calcDataSize(t.width,t.height,t.format);
    if( t.mipLevels > 0 ) {
        for( i in 1...t.mipLevels ) {
            var w = t.width >> i; if( w == 0 ) w = 1;
            var h = t.height >> i; if( h == 0 ) h = 1;
            size += hxd.Pixels.calcDataSize(w,h,t.format);
        }
    }
    return size * t.layerCount;
}
```

**Sources:** [h3d/impl/MemoryManager.hx:165-177]()

---

## Buffer Allocation Flow

Buffer allocation is similar to texture allocation but uses the `bufferMemory` counter.

```mermaid
graph TB
    Alloc["allocBuffer(b)"]
    CheckExists{"b.vbuf<br/>exists?"}
    Return["Return"]
    
    CalcMem["mem = b.getMemSize()"]
    CheckZero{"mem == 0?"}
    
    AutoDispose["autoDisposeMemory()"]
    TryAlloc["driver.allocBuffer(b)"]
    AllocSuccess{"vbuf != null?"}
    
    CheckDisposed{"driver<br/>disposed?"}
    TryFree["tryFreeMemory()"]
    
    Success["bufferMemory += mem<br/>buffers.push(b)"]
    Done["Done"]
    
    Alloc --> CheckExists
    CheckExists -->|"yes"| Return
    CheckExists -->|"no"| CalcMem
    CalcMem --> CheckZero
    CheckZero -->|"yes"| Return
    CheckZero -->|"no"| AutoDispose
    AutoDispose --> TryAlloc
    
    TryAlloc --> AllocSuccess
    AllocSuccess -->|"yes"| Success
    AllocSuccess -->|"no"| CheckDisposed
    
    CheckDisposed -->|"yes"| Return
    CheckDisposed -->|"no"| TryFree
    TryFree --> TryAlloc
    
    Success --> Done
```

**Sources:** [h3d/impl/MemoryManager.hx:139-152](), [h3d/Buffer.hx:53-55]()

---

## Garbage Collection System

The automatic garbage collection system manages memory pressure by disposing unused resources. It uses a Least Recently Used (LRU) strategy.

### Cleanup Strategies

The `cleanTextures()` method supports multiple cleanup modes:

| Mode | Parameter | Behavior |
|------|-----------|----------|
| **Regular** | `force=false` | Disposes textures older than `autoDisposeKeepTime` based on `hxd.Timer.fps()` [h3d/impl/MemoryManager.hx:182-189]() |
| **Forced** | `force=true` | Disposes the oldest texture regardless of age [h3d/impl/MemoryManager.hx:186-189]() |

**Sources:** [h3d/impl/MemoryManager.hx:179-192]()

### LRU Sorting

Textures are sorted by `lastFrame` to identify the oldest resources for disposal:

```haxe
static function sortByLRU( t1 : h3d.mat.Texture, t2 : h3d.mat.Texture ) {
    return t1.lastFrame - t2.lastFrame;
}
```

**Sources:** [h3d/impl/MemoryManager.hx:194-196]()

### Auto-Dispose Prevention

Textures can prevent automatic disposal through `preventAutoDispose()`, which sets `lastFrame` to a sentinel value `PREVENT_AUTO_DISPOSE (0x7FFFFFFF)`.

**Sources:** [h3d/mat/Texture.hx:10-11](), [h3d/mat/Texture.hx:197-199]()

---

## Resource Lifecycle

Resources in Heaps follow a well-defined lifecycle with reallocation support for lost contexts.

```mermaid
stateDiagram-v2
    [*] --> Created: new Texture() / new Buffer()
    Created --> Allocated: alloc() / mem.allocBuffer()
    Allocated --> InUse: Upload / Render
    InUse --> Disposed: dispose() / GC
    Disposed --> Reallocated: realloc != null
    Reallocated --> Allocated: Context Recreated
```

**Sources:** [h3d/mat/Texture.hx:156-159](), [h3d/mat/Texture.hx:232-235](), [h3d/Buffer.hx:61-66]()

### Reallocation Callback

The `realloc` callback enables automatic resource recovery. When the GPU context is lost or a texture is disposed due to memory pressure, the engine can trigger this callback to restore data once the texture is needed again [h3d/mat/Texture.hx:53-57]().

---

## Platform-Specific Implementations

### GlDriver (OpenGL/WebGL)

`GlDriver` implements allocation via standard GL calls. It includes an `outOfMemoryCheck` toggle to verify allocation success via `gl.getError()` [h3d/impl/GlDriver.hx:144]().

**Sources:** [h3d/impl/GlDriver.hx:141-144]()

### DX12Driver

DirectX 12 uses complex sub-allocation strategies:
- `BufferAllocator`: Manages frame-local `UPLOAD` heap buffers [h3d/impl/DX12Driver.hx:127-148]().
- `ScratchHeapArray`: Manages descriptor heaps for SRVs and Samplers [h3d/impl/DX12Driver.hx:40-73]().
- `BufferAllocatorPage`: A single `CommittedResource` used for sub-allocating smaller buffers [h3d/impl/DX12Driver.hx:84-125]().

**Sources:** [h3d/impl/DX12Driver.hx:22-196]()

---

## Cache Allocator

For frequently created/disposed buffers, Heaps provides `hxd.impl.CacheAllocator`. It groups buffers into "Buckets" based on size and format, reusing them across frames to minimize driver-level allocation overhead [hxd/impl/CacheAllocator.hx:7-60]().

### Cache Configuration

| Property | Default | Description |
|----------|---------|-------------|
| `maxKeepTime` | 60.0 | Seconds to keep unused buffers in cache [hxd/impl/CacheAllocator.hx:189]() |
| `maxMemSize` | 512MB | Total memory limit for the cache [hxd/impl/CacheAllocator.hx:191]() |
| `cacheThreshold` | 2 | Allocations required before caching begins [hxd/impl/CacheAllocator.hx:196]() |

**Sources:** [hxd/impl/CacheAllocator.hx:179-212]()

---

## Index Buffer Management

The `MemoryManager` maintains shared index buffers for common rendering patterns:

| Buffer | Pattern | Size |
|--------|---------|------|
| `triIndexes16` | Sequential indices (0, 1, 2...) | 65532 [h3d/impl/MemoryManager.hx:68-69]() |
| `quadIndexes16` | Quad-to-Triangle (0,1,2, 2,1,3...) | 65532 [h3d/impl/MemoryManager.hx:71-84]() |

It automatically upgrades to 32-bit index buffers (`triIndexes32`, `quadIndexes32`) if the vertex count exceeds 65536 [h3d/impl/MemoryManager.hx:94-135]().

**Sources:** [h3d/impl/MemoryManager.hx:66-135]()

---

# Page: Shader System

# Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/impl/RenderContext.hx
- h3d/shader/Buffers.hx
- hxsl/Ast.hx
- hxsl/Cache.hx
- hxsl/Checker.hx
- hxsl/Dce.hx
- hxsl/Eval.hx
- hxsl/Flatten.hx
- hxsl/GlslOut.hx
- hxsl/HlslOut.hx
- hxsl/Linker.hx
- hxsl/MacroParser.hx
- hxsl/Macros.hx
- hxsl/Printer.hx
- hxsl/RuntimeShader.hx
- hxsl/Serializer.hx
- hxsl/Shader.hx
- hxsl/SharedShader.hx
- hxsl/Splitter.hx
- hxsl/Types.hx

</details>



The Heaps Shader System is a sophisticated pipeline that transforms high-level shader code into platform-specific GLSL or HLSL. This system provides a unified shader programming interface that works across multiple rendering backends while optimizing shader code through various compilation passes.

## Shader Compilation Pipeline

The HXSL (Heaps Shader Language) system transforms high-level shader code into platform-specific GLSL or HLSL through a multi-stage compilation pipeline. Each stage is implemented as a separate class that processes the shader AST.

**Pipeline Architecture**

```mermaid
flowchart TD
    Input["Haxe Shader Source\n@:shader metadata"]
    Cache["hxsl.Cache\nCached RuntimeShader"]
    
    subgraph Compilation["Compilation Pipeline"]
        Parser["hxsl.MacroParser\nparseType(), parseExpr()"]
        Checker["hxsl.Checker\ncheck() -> ShaderData"]
        Linker["hxsl.Linker\nlink(Array<ShaderData>)"]
        Eval["hxsl.Eval\neval(ShaderData)"]
        Dce["hxsl.Dce\ndce(Array<ShaderData>)"]
        Splitter["hxsl.Splitter\nsplit(ShaderData)"]
        Flatten["hxsl.Flatten\nflatten(ShaderData, FunctionKind)"]
    end
    
    subgraph CodeGen["Code Generation"]
        GlslOut["hxsl.GlslOut\nrun(ShaderData) -> String"]
        HlslOut["hxsl.HlslOut\nrun(ShaderData) -> String"]
    end
    
    Output["Platform Shader Code\ncompiled by GPU driver"]
    
    Input --> Parser
    Parser --> Checker
    Checker --> Linker
    Linker --> Eval
    Eval --> Dce
    Dce --> Splitter
    Splitter --> Flatten
    Flatten --> GlslOut
    Flatten --> HlslOut
    GlslOut --> Cache
    HlslOut --> Cache
    Cache --> Output
```

Sources: [hxsl/Checker.hx:20-35](), [hxsl/Linker.hx:67-85](), [hxsl/Eval.hx:9-133](), [hxsl/Dce.hx:60-133](), [hxsl/Splitter.hx:18-213](), [hxsl/Flatten.hx:23-78](), [hxsl/GlslOut.hx:4-117](), [hxsl/HlslOut.hx:49-123]()

## AST Structure

The HXSL Abstract Syntax Tree (AST) is defined in [hxsl/Ast.hx]() and represents typed shader code. All compilation stages operate on this representation.

**Core AST Types**

```mermaid
classDiagram
    class ShaderData {
        +String name
        +Array~TVar~ vars
        +Array~TFunction~ funs
    }
    
    class TVar {
        +Int id
        +String name
        +Type type
        +VarKind kind
        +TVar parent
        +Array~VarQualifier~ qualifiers
    }
    
    class TFunction {
        +FunctionKind kind
        +TVar ref
        +Array~TVar~ args
        +Type ret
        +TExpr expr
    }
    
    class TExpr {
        +TExprDef e
        +Type t
        +Position p
    }
    
    class TExprDef {
        <<enumeration>>
        TVar(v)
        TConst(c)
        TBinop(op, e1, e2)
        TCall(e, args)
        TBlock(exprs)
        TSwiz(e, regs)
        ...
    }
    
    class Type {
        <<enumeration>>
        TVoid
        TInt, TBool, TFloat
        TVec(size, VecType)
        TMat2, TMat3, TMat4, TMat3x4
        TSampler(dim, isArray)
        TBuffer(t, size, kind)
        TStruct(vars)
        TArray(t, size)
    }
    
    class VarKind {
        <<enumeration>>
        Global
        Input
        Param
        Var
        Local
        Output
        Function
    }
    
    ShaderData --> "*" TVar
    ShaderData --> "*" TFunction
    TFunction --> TExpr
    TExpr --> TExprDef
    TExpr --> Type
    TVar --> Type
    TVar --> VarKind
```

**Key AST Properties**

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `ShaderData` | Root of compiled shader | `vars[]`, `funs[]` |
| `TVar` | Variable declaration | `id`, `type`, `kind`, `qualifiers` |
| `TFunction` | Function definition | `kind` (Vertex/Fragment/Main), `expr` |
| `TExpr` | Typed expression | `e` (definition), `t` (type), `p` (position) |
| `Type` | Type information | Variants for all shader types |
| `VarKind` | Variable classification | Determines data flow and storage |

Sources: [hxsl/Ast.hx:19-39](), [hxsl/Ast.hx:81-89](), [hxsl/Ast.hx:163-187](), [hxsl/Ast.hx:191-216](), [hxsl/Ast.hx:218-224](), [hxsl/Ast.hx:226-232]()

## Compilation Stages in Detail

For details on the multi-stage compilation process including parsing, type checking, and optimization passes, see [Shader Compilation](#3.1).

### 1. Macro Parsing and Type Checking

The system starts by parsing Haxe expressions into an untyped AST via `hxsl.MacroParser`. This is followed by `hxsl.Checker`, which resolves identifiers and ensures type safety.

- **Checker**: Resolves global functions like `sin`, `cos`, `texture`, and `mix` [hxsl/Checker.hx:41-160]().
- **Global Registry**: Built-in globals are initialized in `initGlobals` to provide type signatures for all shader operations [hxsl/Checker.hx:41-265]().

### 2. Shader Linking (Linker)

The `hxsl.Linker` class merges multiple shader modules into a single unified shader. It handles variable unification, ensuring that variables with the same name or qualifiers across different shader instances are correctly merged or kept unique [hxsl/Linker.hx:123-202]().

- **Variable Allocation**: The `allocVar` function manages the mapping between original shader variables and their merged counterparts in the linked output [hxsl/Linker.hx:123-202]().
- **Dependency Tracking**: It tracks reads and writes to variables to determine shader execution order and stage requirements [hxsl/Linker.hx:204-232]().

### 3. Optimization Passes

The pipeline includes several critical optimization passes:
- **Eval**: Performs constant substitution, unrolls loops, and inlines helper functions [hxsl/Eval.hx:9-13]().
- **DCE (Dead Code Elimination)**: Removes variables and expressions that do not contribute to the final shader output [hxsl/Dce.hx:60-133]().
- **Splitter**: Separates a unified shader into distinct vertex and fragment stages, creating varyings for inter-stage communication [hxsl/Splitter.hx:36-213]().
- **Flatten**: Flattens complex structures and arrays into `vec4` registers for optimal GPU packing [hxsl/Flatten.hx:38-78]().

Sources: [hxsl/Eval.hx:9-133](), [hxsl/Dce.hx:60-133](), [hxsl/Splitter.hx:36-213](), [hxsl/Flatten.hx:38-78]()

## Code Generation

The final stage translates the optimized HXSL AST into platform-specific code. For details on platform considerations and the shader cache, see [Code Generation](#3.2).

### GLSL Output (GlslOut)

The `hxsl.GlslOut` class generates GLSL code for OpenGL and WebGL. It handles version-specific syntax (e.g., `attribute` vs `in`) and provides fixes for specific hardware like Intel HD drivers [hxsl/GlslOut.hx:105-112]().

### HLSL Output (HlslOut)

The `hxsl.HlslOut` class generates HLSL for DirectX. It manages the separation of textures and samplers, and maps HXSL globals to HLSL equivalents like `lerp` for `mix` and `frac` for `fract` [hxsl/HlslOut.hx:57-91]().

Sources: [hxsl/GlslOut.hx:4-43](), [hxsl/HlslOut.hx:49-91]()

## Shader System Runtime

### Shared Shader Data

`hxsl.SharedShader` acts as a container for the original shader data and manages instances based on compile-time constants (`constBits`) [hxsl/SharedShader.hx:38-51]().

### Shader Cache

The `hxsl.Cache` class maintains a search map of linked shaders to avoid redundant compilation. It uses a `SearchMap` to quickly find existing `RuntimeShader` instances based on the combination of shaders being linked [hxsl/Cache.hx:71-91]().

**Runtime Linking Logic**

```mermaid
flowchart LR
    Shaders["hxsl.ShaderList"]
    Cache["hxsl.Cache"]
    Linker["hxsl.Linker"]
    Runtime["hxsl.RuntimeShader"]

    Shaders --> Cache
    Cache -- "Check SearchMap" --> CacheHit{Exists?}
    CacheHit -- "No" --> Linker
    Linker -- "Compile" --> Runtime
    CacheHit -- "Yes" --> Runtime
```

Sources: [hxsl/SharedShader.hx:38-84](), [hxsl/Cache.hx:32-69](), [hxsl/Cache.hx:218-238]()

---

# Page: Shader Compilation

# Shader Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/impl/RenderContext.hx
- h3d/shader/AlphaMap.hx
- h3d/shader/AlphaMult.hx
- h3d/shader/Buffers.hx
- h3d/shader/ColorMult.hx
- hxsl/Ast.hx
- hxsl/BatchShader.hx
- hxsl/Cache.hx
- hxsl/Checker.hx
- hxsl/Dce.hx
- hxsl/Eval.hx
- hxsl/Flatten.hx
- hxsl/GlslOut.hx
- hxsl/HlslOut.hx
- hxsl/Linker.hx
- hxsl/MacroParser.hx
- hxsl/Macros.hx
- hxsl/Printer.hx
- hxsl/RuntimeShader.hx
- hxsl/Serializer.hx
- hxsl/Shader.hx
- hxsl/SharedShader.hx
- hxsl/Splitter.hx
- hxsl/Types.hx

</details>



This document details the multi-stage compilation pipeline that transforms HXSL shader code into GPU-executable GLSL or HLSL. The pipeline performs parsing, type checking, optimization, linking, and platform-specific code generation.

For information about runtime shader management and caching, see [Code Generation](#3.2).

---

## Overview

The HXSL compiler transforms shader source code through several distinct stages:

```mermaid
graph TB
    Macro["Haxe Macro Source<br/>@:shader metadata"]
    Untyped["Untyped AST<br/>Ast.Expr"]
    Typed["Typed ShaderData<br/>TExpr + TVar arrays"]
    Optimized["Optimized ShaderData<br/>Constant folding, DCE"]
    Linked["Linked ShaderData<br/>Multiple shaders merged"]
    Split["Split ShaderData<br/>Vertex + Fragment"]
    Flattened["Flattened ShaderData<br/>Vec4-aligned layout"]
    GPU["GPU Shader Code<br/>GLSL or HLSL"]
    
    Macro -->|MacroParser| Untyped
    Untyped -->|Checker| Typed
    Typed -->|Eval| Optimized
    Optimized -->|Dce| Optimized
    Optimized -->|Linker| Linked
    Linked -->|Splitter| Split
    Split -->|Flatten| Flattened
    Flattened -->|GlslOut/HlslOut| GPU
    
    class Macro,GPU fill:#f9f9f9
```

**Sources:** [hxsl/MacroParser.hx](), [hxsl/Checker.hx](), [hxsl/Eval.hx](), [hxsl/Dce.hx](), [hxsl/Linker.hx](), [hxsl/Splitter.hx](), [hxsl/Flatten.hx](), [hxsl/GlslOut.hx](), [hxsl/HlslOut.hx]()

---

## Core Data Structures

### ShaderData

The fundamental compilation unit representing a complete shader:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `String` | Shader identifier |
| `vars` | `Array<TVar>` | All shader variables (inputs, outputs, params, globals) |
| `funs` | `Array<TFunction>` | Shader functions (vertex, fragment, helpers) |

**Sources:** [hxsl/Ast.hx:369-373]()

### TVar - Typed Variable

Variables in the typed AST contain complete type and semantic information:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `Int` | Unique variable identifier |
| `name` | `String` | Variable name |
| `type` | `Type` | HXSL type (TFloat, TVec, TMat4, etc.) |
| `kind` | `VarKind` | Semantic category (Input, Param, Var, Output, etc.) |
| `qualifiers` | `Array<VarQualifier>` | Metadata (@const, @perObject, @shared, etc.) |

**Variable Kinds:**
- `Input` - Vertex shader inputs from mesh data
- `Param` - Shader parameters (uniforms)
- `Var` - Varying variables passed between stages
- `Global` - Global shader variables
- `Local` - Function-local variables
- `Output` - Shader outputs (gl_Position, fragment colors)

**Sources:** [hxsl/Ast.hx:189-216](), [hxsl/Ast.hx:81-89]()

### TExpr - Typed Expression

All shader code is represented as a tree of typed expressions:

```mermaid
graph TB
    TExpr["TExpr<br/>{e: TExprDef, t: Type, p: Position}"]
    TBlock["TBlock<br/>Statement sequence"]
    TBinop["TBinop<br/>a + b, a = b"]
    TVar["TVar<br/>Variable reference"]
    TCall["TCall<br/>Function call"]
    TIf["TIf<br/>Conditional"]
    TFor["TFor<br/>Loop"]
    
    TExpr --> TBlock
    TExpr --> TBinop
    TExpr --> TVar
    TExpr --> TCall
    TExpr --> TIf
    TExpr --> TFor
```

**Sources:** [hxsl/Ast.hx:362-367](), [hxsl/Ast.hx:163-187]()

---

## Stage 1: Parsing (MacroParser)

The `MacroParser` class converts Haxe macro expressions into untyped HXSL AST. This happens at Haxe compile-time via the `@:shader` metadata.

### Key Responsibilities

1. **Type Conversion** - Maps Haxe types to HXSL types (Float → TFloat, Vec4 → TVec(4,VFloat))
2. **Qualifier Extraction** - Processes metadata like `@param`, `@const`, `@perObject`
3. **Expression Translation** - Converts Haxe expressions to HXSL expressions

```mermaid
graph LR
    HaxeExpr["Haxe ComplexType<br/>TPath, TFunction"]
    Meta["Metadata<br/>@param, @const, @var"]
    AstType["Ast.Type<br/>TFloat, TVec, TMat4"]
    VarDecl["Ast.VarDecl<br/>with qualifiers"]
    
    HaxeExpr -->|parseType| AstType
    Meta -->|applyMeta| VarDecl
    AstType --> VarDecl
```

### Type Mapping Examples

| Haxe Type | HXSL Type | Code Reference |
|-----------|-----------|----------------|
| `Float` | `TFloat` | [hxsl/MacroParser.hx:109]() |
| `Vec4` | `TVec(4, VFloat)` | [hxsl/MacroParser.hx:112]() |
| `Mat4` | `TMat4` | [hxsl/MacroParser.hx:119]() |
| `Sampler2D` | `TSampler(T2D, false)` | [hxsl/MacroParser.hx:132-134]() |
| `Array<T, N>` | `TArray(T, SConst(N))` | [hxsl/MacroParser.hx:166-192]() |

**Sources:** [hxsl/MacroParser.hx:103-201](), [hxsl/MacroParser.hx:14-86]()

---

## Stage 2: Type Checking (Checker)

The `Checker` class performs comprehensive type checking and identifier resolution, transforming untyped `Expr` into typed `TExpr` with full type information.

### Type Checking Flow

```mermaid
graph TB
    Input["Untyped Expr"]
    Resolve["Identifier Resolution<br/>vars map, globals map"]
    TypeInfer["Type Inference<br/>unify(), tryUnify()"]
    Validate["Validation<br/>checkWrite(), checkConst()"]
    Output["Typed TExpr<br/>with Type annotations"]
    
    Input --> Resolve
    Resolve --> TypeInfer
    TypeInfer --> Validate
    Validate --> Output
```

### Global Function Database

The `Checker` maintains a database of all built-in shader functions with their type signatures. This is initialized once and cached in `GLOBALS`.

**Example global definitions:**

```
sin : [Float → Float, Vec2 → Vec2, Vec3 → Vec3, Vec4 → Vec4]
texture : [(Sampler2D, Vec2) → Vec4, (SamplerCube, Vec3) → Vec4, ...]
```

**Sources:** [hxsl/Checker.hx:40-265](), [hxsl/Checker.hx:66-95]()

### Type Unification

The `tryUnify()` and `unify()` methods ensure type compatibility:

- **Exact match** - `TFloat` unifies with `TFloat`
- **Vector match** - `TVec(3, VFloat)` unifies with `TVec(3, VFloat)`
- **Array match** - `TArray(T, SConst(N))` unifies with same type and size
- **Implicit conversion** - `TInt` can be promoted to `TFloat` in specific contexts

**Sources:** [hxsl/Checker.hx:378-415]()

### Variable Initialization Tracking

The `inits` array tracks variables that require initialization expressions. This is used to generate `__init__consts__` functions for constant initialization.

**Sources:** [hxsl/Checker.hx:327-351]()

---

## Stage 3: Constant Evaluation (Eval)

The `Eval` class performs compile-time constant evaluation and inlines helper functions.

### Optimization Techniques

```mermaid
graph TB
    ConstSub["Constant Substitution<br/>setConstant()"]
    ConstFold["Constant Folding<br/>2 + 3 → 5"]
    FuncInline["Function Inlining<br/>Helper functions"]
    LoopUnroll["Loop Unrolling<br/>Fixed iteration counts"]
    
    ShaderData --> ConstSub
    ConstSub --> ConstFold
    ConstFold --> FuncInline
    FuncInline --> LoopUnroll
    LoopUnroll --> OptimizedShader["Optimized ShaderData"]
```

### Constant Evaluation Examples

| Input | Output | Method |
|-------|--------|--------|
| `toFloat(5)` | `5.0` | [hxsl/Eval.hx:198]() |
| `vec4(1.0)` | `vec4(1.0, 1.0, 1.0, 1.0)` | Constant propagation |
| `for(i in 0...4)` | Unrolled 4 times | [hxsl/Eval.hx:456-492]() |
| `if(true) a else b` | `a` | [hxsl/Eval.hx:350-375]() |

### Variable Mapping

The `varMap` tracks variable substitutions during evaluation. When a variable is mapped to a constant, all references are replaced with the constant value.

**Sources:** [hxsl/Eval.hx:11-24](), [hxsl/Eval.hx:109-133](), [hxsl/Eval.hx:196-254]()

---

## Stage 4: Dead Code Elimination (Dce)

The `Dce` class removes unused variables and unreachable code based on data flow analysis.

### Dependency Analysis

```mermaid
graph TB
    subgraph "Analysis Phase"
        Output["Output Variables<br/>keep = 15"]
        ReadDeps["Build Read Dependencies<br/>VarDeps.deps"]
        WriteDeps["Build Write Dependencies<br/>track assignments"]
    end
    
    subgraph "Marking Phase"
        MarkRec["markRec()<br/>Recursive marking"]
        Used["Mark used bits<br/>VarDeps.used"]
    end
    
    subgraph "Elimination Phase"
        MapExpr["mapExpr()<br/>Remove unused code"]
        RemoveVars["Remove unused vars<br/>ShaderData.vars"]
    end
    
    Output --> ReadDeps
    ReadDeps --> WriteDeps
    WriteDeps --> MarkRec
    MarkRec --> Used
    Used --> MapExpr
    MapExpr --> RemoveVars
```

### Component-Level Tracking

DCE tracks variable usage at the component level using bit masks:

- Bit 0 (1) - X component used
- Bit 1 (2) - Y component used  
- Bit 2 (4) - Z component used
- Bit 3 (8) - W component used

**Example:** If only `v.xy` is used, `used = 3` (bits 0 and 1 set).

**Sources:** [hxsl/Dce.hx:18-29](), [hxsl/Dce.hx:148-158](), [hxsl/Dce.hx:71-133]()

### Iterative Refinement

DCE runs in a loop until no more variables can be eliminated. This handles cases where removing one variable makes another variable unused.

**Sources:** [hxsl/Dce.hx:93-118]()

---

## Stage 5: Shader Linking (Linker)

The `Linker` class combines multiple `ShaderData` instances into a single unified shader, resolving variable conflicts and establishing execution order.

### Linking Process

```mermaid
graph TB
    Shaders["Multiple ShaderData<br/>Array&lt;ShaderData&gt;"]
    AllocVars["Variable Allocation<br/>allocVar(), mergeVar()"]
    BuildDeps["Build Dependencies<br/>read/write tracking"]
    TopoSort["Topological Sort<br/>collect() by priority"]
    MergeCode["Merge Function Bodies<br/>Vertex + Fragment"]
    Linked["Single ShaderData"]
    
    Shaders --> AllocVars
    AllocVars --> BuildDeps
    BuildDeps --> TopoSort
    TopoSort --> MergeCode
    MergeCode --> Linked
```

### Variable Merging Strategy

When linking multiple shaders, variables with the same name are merged according to these rules:

| Scenario | Action | Code Reference |
|----------|--------|----------------|
| Same name, same type, compatible kind | Merge into one variable | [hxsl/Linker.hx:93-123]() |
| Same name, different type | Error - type mismatch | [hxsl/Linker.hx:120-121]() |
| Param with different names | Allocate separate variables | [hxsl/Linker.hx:157-179]() |
| Shared param (`@shared`) | Always merge | [hxsl/Linker.hx:155]() |
| Input variables | Never rename, force merge | [hxsl/Linker.hx:168-177]() |

**Sources:** [hxsl/Linker.hx:93-210]()

### Dependency Resolution

The linker tracks which shaders read and write each variable to establish execution order:

```mermaid
graph LR
    ShaderA["Shader A<br/>writes var.color"]
    ShaderB["Shader B<br/>reads var.color"]
    ShaderC["Shader C<br/>writes var.normal"]
    
    ShaderA -->|dependency| ShaderB
    ShaderC -->|independent| ShaderB
```

**Priority Rules:**
- Higher priority shaders execute first within their stage [hxsl/Linker.hx:34-34]()
- Fragment shaders never depend on other fragment shaders
- Vertex shaders execute before fragment shaders [hxsl/Linker.hx:335-360]()

**Sources:** [hxsl/Linker.hx:329-361](), [hxsl/Linker.hx:371-408]()

### Stage Determination

The linker automatically determines whether each shader should run in the vertex or fragment stage:

- **Explicit** - Marked by `TDiscard` (fragment only) or writing `Var` (vertex) [hxsl/Linker.hx:230-234]()
- **Implicit** - Based on dependencies (if depends on fragment shader, must be fragment)
- **Undefined** - Runs in whatever stage needs it first

**Sources:** [hxsl/Linker.hx:223-264](), [hxsl/Linker.hx:335-360]()

---

## Stage 6: Stage Splitting (Splitter)

The `Splitter` class separates a linked shader into distinct vertex and fragment programs, creating the necessary varying variables for data transfer between stages.

### Split Strategy

```mermaid
graph TB
    Linked["Linked ShaderData<br/>Combined vertex+fragment"]
    AnalyzeVars["Analyze Variable Usage<br/>checkExpr()"]
    CreateVaryings["Create Varying Variables<br/>Input → Var transition"]
    SplitCode["Split Function Bodies<br/>Vertex vs Fragment"]
    VertexOut["Vertex ShaderData"]
    FragmentOut["Fragment ShaderData"]
    
    Linked --> AnalyzeVars
    AnalyzeVars --> CreateVaryings
    CreateVaryings --> SplitCode
    SplitCode --> VertexOut
    SplitCode --> FragmentOut
```

### Variable Kind Transitions

The splitter transforms variable kinds based on usage patterns:

| Original Kind | Vertex Usage | Fragment Usage | Result |
|---------------|--------------|----------------|--------|
| `Input` | read | read | Becomes `Var` to pass to fragment [hxsl/Splitter.hx:120-125]() |
| `Var` | write | read | Stays `Var` (varyings) |
| `Var` | none | write | Becomes `Local` in fragment |
| `Local` | write > 1 or read > 0 | any | Creates separate `Local` copy [hxsl/Splitter.hx:76-81]() |

**Sources:** [hxsl/Splitter.hx:62-99](), [hxsl/Splitter.hx:115-156]()

### Varying Initialization

When an `Input` is needed in the fragment shader, the splitter:

1. Creates a new `Var` variable with a unique name [hxsl/Splitter.hx:120-125]()
2. Adds assignment in vertex shader: `varying = input` [hxsl/Splitter.hx:142-142]()
3. Replaces fragment references with the new varying

**Sources:** [hxsl/Splitter.hx:118-142]()

---

## Stage 7: Data Flattening (Flatten)

The `Flatten` class optimizes data layout for GPU efficiency by packing variables into vec4-aligned arrays.

### Flattening Strategy

Complex data structures are converted into arrays of `vec4` to match GPU memory alignment:

```mermaid
graph TB
    Complex["Complex Types<br/>Structs, Mat4, arrays"]
    Pack["pack()<br/>Group by kind & type"]
    Allocate["Allocate vec4 slots<br/>4-component alignment"]
    Rewrite["Rewrite Access Patterns<br/>mapExpr()"]
    Flat["Flat vec4 Arrays<br/>vertexGlobals, fragmentParams"]
    
    Complex --> Pack
    Pack --> Allocate
    Allocate --> Rewrite
    Rewrite --> Flat
```

### Packing Examples

**Mat4 Packing:**
A single `Mat4` is packed into 4 consecutive `vec4` slots [hxsl/Flatten.hx:213-219]():
```
mat4 transform;
// Becomes:
vec4 vertexGlobals[4];  // [0]=col0, [1]=col1, [2]=col2, [3]=col3
```

**Struct Packing:**
Structs are aligned and packed into vec4 arrays based on component size [hxsl/Flatten.hx:172-184]().

**Sources:** [hxsl/Flatten.hx:47-78]()

### Access Pattern Rewriting

Field access is rewritten to array indexing with swizzling:

```
// Original
light.position
// Becomes
fragmentParams[0].xyz

// Original
transform * vertex
// Becomes
mat4(fragmentParams[0], fragmentParams[1], fragmentParams[2], fragmentParams[3]) * vertex
```

**Sources:** [hxsl/Flatten.hx:113-241](), [hxsl/Flatten.hx:263-332]()

### Texture and Buffer Handling

Textures and buffers are grouped separately by dimension and type:

```
vertexTextures2D[]      // All 2D samplers
fragmentTextures2DArray[]  // All 2D array samplers  
fragmentRWTextures2D[]     // All RW textures
buffers[]               // Uniform buffers
```

**Sources:** [hxsl/Flatten.hx:56-71]()

---

## Stage 8: Code Generation

The final stage generates platform-specific shader code from the flattened `ShaderData`.

### Platform-Specific Generators

```mermaid
graph TB
    ShaderData["Flattened ShaderData"]
    GlslOut["GlslOut<br/>OpenGL/WebGL"]
    HlslOut["HlslOut<br/>DirectX"]
    
    ShaderData --> GlslOut
    ShaderData --> HlslOut
    
    GlslOut --> GLSL["GLSL Source<br/>#version 150, varying, attribute"]
    HlslOut --> HLSL["HLSL Source<br/>float4x4, mul(), SV_POSITION"]
```

### GLSL Generation (GlslOut)

**Key transformations:**

| HXSL | GLSL | Method |
|------|------|--------|
| `TVar` with kind=Output (vertex) | `gl_Position` | [hxsl/GlslOut.hx:61]() |
| `TVar` with kind=Output (fragment) | `gl_FragColor` or `gl_FragData[n]` | [hxsl/GlslOut.hx:69]() |
| `TMat3x4` | `struct _mat3x4 { vec4 a; vec4 b; vec4 c; }` | [hxsl/GlslOut.hx:83](), [hxsl/GlslOut.hx:174-176]() |
| `OpMult(vec3, mat3x4)` | `m3x4mult(v, m)` custom function | [hxsl/GlslOut.hx:423-434]() |
| `Saturate` | `clamp(x, 0., 1.)` | [hxsl/GlslOut.hx:492-495]() |

**Sources:** [hxsl/GlslOut.hx:833-912]()

### HLSL Generation (HlslOut)

**Key transformations:**

| HXSL | HLSL | Method |
|------|------|--------|
| `OpMult(vec, mat)` | `mul(vec, mat)` | [hxsl/HlslOut.hx:649-654]() |
| `Mod` | `mod(x,y)` custom function | [hxsl/HlslOut.hx:303-306]() |
| `Texture` sampling | `.Sample()` or `.SampleLevel()` | [hxsl/HlslOut.hx:467-516]() |
| `TVar` with kind=Output | `SV_TARGET`, `SV_POSITION` | [hxsl/HlslOut.hx:93-94]() |
| `FragCoord` | `_in.__pos__` (SV_Position parameter) | [hxsl/HlslOut.hx:80]() |

**Sources:** [hxsl/HlslOut.hx:467-516](), [hxsl/HlslOut.hx:49-90]()

### Built-in Function Mapping

Both generators maintain mappings from HXSL globals to platform functions:

**Common mappings:**

| HXSL | GLSL | HLSL |
|------|------|------|
| `Fract` | `fract` | `frac` [hxsl/HlslOut.hx:71]() |
| `Mix` | `mix` | `lerp` [hxsl/HlslOut.hx:72]() |
| `Inversesqrt` | `inversesqrt` | `rsqrt` [hxsl/HlslOut.hx:73]() |
| `LReflect` | `reflect` [hxsl/GlslOut.hx:59]() | `reflect` [hxsl/HlslOut.hx:70]() |

**Sources:** [hxsl/GlslOut.hx:46-82](), [hxsl/HlslOut.hx:57-90]()

---

## Compilation Pipeline Summary

### Complete Flow

```mermaid
graph TB
    Start["Haxe Source<br/>@:shader class"]
    
    subgraph "Compile-Time (Macro)"
        Parse["MacroParser<br/>Haxe Expr → Ast.Expr"]
        Check["Checker<br/>Type checking → ShaderData"]
    end
    
    subgraph "Runtime Compilation"
        EvalPass["Eval<br/>Constant folding"]
        DcePass["Dce<br/>Dead code elimination"]
        Link["Linker<br/>Merge shaders"]
        Split["Splitter<br/>Vertex/Fragment split"]
        FlatPass["Flatten<br/>Vec4 alignment"]
        CodeGen["GlslOut/HlslOut<br/>Platform code"]
    end
    
    GPU["GPU Shader"]
    
    Start --> Parse
    Parse --> Check
    Check --> EvalPass
    EvalPass --> DcePass
    DcePass --> Link
    Link --> Split
    Split --> FlatPass
    FlatPass --> CodeGen
    CodeGen --> GPU
```

### Compilation Context

| Stage | When | Input | Output |
|-------|------|-------|--------|
| MacroParser | Haxe compile-time | Haxe macro expression | Untyped AST (Expr) |
| Checker | Haxe compile-time | Untyped AST | ShaderData with types |
| Eval | Runtime (first use) | ShaderData | Optimized ShaderData [hxsl/Eval.hx:109-133]() |
| Dce | Runtime (first use) | ShaderData | Minimized ShaderData [hxsl/Dce.hx:71-133]() |
| Linker | Runtime (shader combo) | Array<ShaderData> | Single linked ShaderData [hxsl/Linker.hx:329-408]() |
| Splitter | Runtime (after link) | Linked ShaderData | Vertex + Fragment ShaderData [hxsl/Splitter.hx:36-213]() |
| Flatten | Runtime (before codegen) | Split ShaderData | Vec4-aligned ShaderData [hxsl/Flatten.hx:38-78]() |
| CodeGen | Runtime (final) | Flat ShaderData | GLSL/HLSL string |

**Sources:** All files in hxsl/ directory

### Performance Characteristics

**Compilation is cached** - Each unique shader combination is compiled once and cached in `hxsl.Cache` [hxsl/Cache.hx:218-238](). The cache key includes:
- All shader class names in the combination
- All constant parameter values
- Target platform (GL vs DX)

**Optimization levels** can be controlled through the linking mode:
- `AlwaysInline` - Inline all helper functions [hxsl/Eval.hx:119-123]()
- `Batch` - Special handling for batched rendering [hxsl/Linker.hx:77]()

**Sources:** [hxsl/Linker.hx:76-87](), [hxsl/Eval.hx:12-13]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/impl/ShaderCache.hx
- hxd/fmt/fbx/Writer.hx
- hxsl/Ast.hx
- hxsl/CacheFile.hx
- hxsl/CacheFile2.hx
- hxsl/CacheFileBuilder.hx
- hxsl/Checker.hx
- hxsl/Dce.hx
- hxsl/DynamicShader.hx
- hxsl/Eval.hx
- hxsl/Flatten.hx
- hxsl/Globals.hx
- hxsl/GlslOut.hx
- hxsl/HlslOut.hx
- hxsl/MacroParser.hx
- hxsl/Printer.hx
- hxsl/Serializer.hx

</details>



## Purpose and Scope

This document explains how the HXSL shader language is translated into platform-specific GPU shader code (GLSL and HLSL). Code generation is the final stage of the shader compilation pipeline, producing executable shader source code for OpenGL/WebGL (GLSL) or DirectX (HLSL) from optimized HXSL abstract syntax trees.

For information about the earlier compilation stages (parsing, type checking, optimization, linking), see Shader Compilation. For information about how generated shaders are compiled and cached at runtime, see Driver Abstraction.

## System Architecture

The code generation subsystem takes a linked and optimized `ShaderData` structure and produces platform-specific shader source code. This is handled primarily by `hxsl.GlslOut` and `hxsl.HlslOut`.

```mermaid
graph TB
    Input["ShaderData (hxsl.Ast.ShaderData)"]
    
    Input --> Target{Target Platform}
    
    Target -->|OpenGL/WebGL| GlslOut["hxsl.GlslOut.run()"]
    Target -->|DirectX| HlslOut["hxsl.HlslOut.run()"]
    
    GlslOut --> GLSL["GLSL Source (String)"]
    HlslOut --> HLSL["HLSL Source (String)"]
    
    GLSL --> GlDriver["h3d.impl.GlDriver"]
    HLSL --> DXDriver["h3d.impl.DirectXDriver / DX12Driver"]
```

Sources: [hxsl/GlslOut.hx:4-103](), [hxsl/HlslOut.hx:49-123]()

## Core Components

### Code Generator Classes

| Class | Purpose | Output |
|-------|---------|--------|
| `hxsl.GlslOut` | OpenGL/WebGL code generation | GLSL source code (versions ES 2.0 - 4.3) |
| `hxsl.HlslOut` | DirectX code generation | HLSL source code (SM 4.0+) |

Both generators implement a similar transformation pipeline, iterating through variables and functions defined in `ShaderData` [hxsl/Ast.hx:343-347]().

```mermaid
graph LR
    subgraph "Generation Pipeline"
        Init["hxsl.GlslOut.new() / hxsl.HlslOut.new()"]
        Run["run(ShaderData)"]
        GenVars["addVar() / addType()"]
        GenExprs["addExpr() / addValue()"]
        Assemble["buf.toString()"]
    end
    
    Init --> Run
    Run --> GenVars
    GenVars --> GenExprs
    GenExprs --> Assemble
```

Sources: [hxsl/GlslOut.hx:114-258](), [hxsl/HlslOut.hx:120-244]()

## GLSL Code Generation

### Platform Support

`GlslOut` supports multiple GLSL versions with automatic feature detection:

| Target | glES | version | Features |
|--------|------|---------|----------|
| OpenGL ES 2.0 | 1.0 | 100 | `attribute`, `varying`, `texture2D` |
| OpenGL ES 3.0+ | 3.0+ | 300+ | `in`/`out`, `texture`, derivatives |
| Desktop OpenGL 3.0 | null | 130 | Desktop features |
| Desktop OpenGL 4.3+ | null | 430+ | Compute shaders, SSBO |

Sources: [hxsl/GlslOut.hx:95-102](), [hxsl/GlslOut.hx:119-121]()

### Type System Mapping

HXSL types are mapped to GLSL equivalents in `addType` [hxsl/GlslOut.hx:145-213]().

| HXSL Type (`hxsl.Ast.Type`) | GLSL Output |
| :--- | :--- |
| `TFloat` | `float` |
| `TVec(n, VFloat)` | `vecN` |
| `TMat4` | `mat4` |
| `TMat3x4` | `_mat3x4` (Custom struct) |
| `TSampler(dim, arr)` | `sampler...` |
| `TRWTexture(dim, arr, ch)` | `image...` |

Sources: [hxsl/GlslOut.hx:145-213]()

### Global Function Mapping

The `GLOBALS` map translates HXSL globals to GLSL equivalents [hxsl/GlslOut.hx:46-82]().

| HXSL Global (`hxsl.Ast.TGlobal`) | GLSL Symbol |
| :--- | :--- |
| `ToInt` | `int` |
| `ToFloat` | `float` |
| `Vec2/3/4` | `vec2/3/4` |
| `LReflect` | `reflect` |
| `VertexID` | `gl_VertexID` |
| `FragCoord` | `gl_FragCoord` |

Sources: [hxsl/GlslOut.hx:46-82]()

### Special Case Handling

#### Mat3x4 Support
GLSL lacks a native 3x4 matrix. `GlslOut` declares a custom structure `_mat3x4` [hxsl/GlslOut.hx:83]() and generates multiplication helpers `m3x4mult` [hxsl/GlslOut.hx:423-434]().

#### Vertex Position Remapping
OpenGL uses [-1, 1] Z range while Heaps uses [0, 1]. Vertex shaders include a remapping line: `gl_Position.z += gl_Position.z - gl_Position.w;` [hxsl/GlslOut.hx:874-882]().

## HLSL Code Generation

### Sampler Management

HLSL separates textures from samplers. `HlslOut` uses a `hxsl.Samplers` helper class [hxsl/HlslOut.hx:4-47]() to track allocation and naming via the `@sampler` qualifier [hxsl/HlslOut.hx:24-31]().

### Type System Mapping

Mapped in `addType` [hxsl/HlslOut.hx:156-204]().

| HXSL Type | HLSL Output |
| :--- | :--- |
| `TVec(n, VFloat)` | `floatN` |
| `TMat4` | `float4x4` |
| `TMat3x4` | `float4x3` |
| `TBuffer(t, s, Storage)` | `StructuredBuffer<T>` |
| `TBuffer(t, s, RW)` | `RWStructuredBuffer<T>` |

Sources: [hxsl/HlslOut.hx:156-204]()

### System Value Semantics

HLSL uses semantic annotations mapped in `getSVName` [hxsl/HlslOut.hx:125-137]().

| HXSL Global | HLSL Semantic |
| :--- | :--- |
| `VertexID` | `SV_VertexID` |
| `InstanceID` | `SV_InstanceID` |
| `FrontFacing` | `SV_IsFrontFace` |
| `ComputeVar_GlobalInvocation` | `SV_DispatchThreadID` |

Sources: [hxsl/HlslOut.hx:125-137]()

## Shader Cache and Runtime Compilation

Heaps provides a `hxsl.CacheFile` mechanism to store generated and compiled shaders on disk, avoiding runtime compilation overhead.

```mermaid
graph TB
    Cache["hxsl.CacheFile"]
    Builder["hxsl.CacheFileBuilder"]
    
    Cache --> Load["load()"]
    Load --> Shaders["res/shaders.cache"]
    
    Builder --> Compile["compileShader()"]
    Compile --> DX["DirectX (fxc.exe/dxc.exe)"]
    Compile --> PS4["PS4 (orbis-wave-psslc.exe)"]
    
    Shaders --> Runtime["RuntimeShader"]
```

Sources: [hxsl/CacheFile.hx:21-51](), [hxsl/CacheFileBuilder.hx:71-121]()

### CacheFileBuilder
The `hxsl.CacheFileBuilder` [hxsl/CacheFileBuilder.hx:71]() is used to pre-generate shader binaries for various platforms including `DirectX`, `OpenGL`, `PS4`, and `NX` [hxsl/CacheFileBuilder.hx:3-12](). It invokes external compilers like `fxc.exe` or `dxc.exe` for Xbox/DirectX [hxsl/CacheFileBuilder.hx:177-210]().

### Runtime Compilation
If a shader is not in the cache, the engine compiles it at runtime. `hxsl.CacheFile.addNewShader` [hxsl/CacheFile.hx:126]() handles adding newly generated shaders to the local session cache.

Sources: [hxsl/CacheFile.hx:86-153](), [hxsl/CacheFileBuilder.hx:109-121]()

## Summary

The code generation subsystem transforms platform-independent HXSL into executable shader code:

1.  **hxsl.GlslOut**: Handles OpenGL/WebGL targets with version-specific features and remapping logic.
2.  **hxsl.HlslOut**: Handles DirectX targets, managing separate texture/sampler bindings and HLSL semantics.
3.  **hxsl.CacheFile**: Provides a persistence layer for generated source and compiled binaries.
4.  **hxsl.CacheFileBuilder**: An offline/build-time tool for pre-compiling shaders for console and desktop platforms.

Sources: [hxsl/GlslOut.hx:1-924](), [hxsl/HlslOut.hx:1-1157](), [hxsl/CacheFile.hx:1-200](), [hxsl/CacheFileBuilder.hx:1-215]()

---

# Page: 2D Framework

# 2D Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h2d/Bitmap.hx
- h2d/BlendMode.hx
- h2d/Console.hx
- h2d/Drawable.hx
- h2d/Flow.hx
- h2d/Font.hx
- h2d/Graphics.hx
- h2d/HtmlText.hx
- h2d/RenderContext.hx
- h2d/ScaleGrid.hx
- h2d/Scene.hx
- h2d/Slider.hx
- h2d/Sprite.hx
- h2d/SpriteBatch.hx
- h2d/Text.hx
- h2d/TextInput.hx
- h2d/Tile.hx
- h2d/TileGroup.hx
- h2d/domkit/BaseComponents.hx
- h2d/domkit/InitComponents.hx
- h2d/domkit/Object.hx
- h2d/domkit/Style.hx
- h3d/shader/Base2d.hx
- h3d/shader/ColorKey.hx
- samples/Domkit.hx
- samples/Input.hx
- samples/ScaleMode2D.hx

</details>



The 2D Framework provides the core 2D rendering system in Heaps. It consists of a scene graph hierarchy rooted at `h2d.Scene`, a tile-based rendering system, layout management via `h2d.Flow`, text rendering with `h2d.Text` and `h2d.HtmlText`, and event handling through `h2d.Interactive`. All 2D content is rendered through `h2d.RenderContext` which manages draw calls, shader compilation, and GPU state. For 3D rendering capabilities, see [3D Framework](#5).

## Architecture Overview

The 2D Framework uses a scene graph hierarchy where `h2d.Object` is the base class for all elements, `h2d.Drawable` extends Object for visual elements, and `h2d.Scene` (itself a `h2d.Layers`) serves as the root container. The rendering process flows from `h2d.Scene` through `h2d.RenderContext` to the GPU drivers.

**2D Class Hierarchy**
```mermaid
classDiagram
    direction TB
    class Object["h2d.Object"] {
      +x,y: Float
      +rotation: Float
      +scaleX,scaleY: Float
      +alpha: Float
      +visible: Bool
      +parent: Object
      +children: Array~Object~
      +addChild(s: Object)
      +removeChild(s: Object)
      +getBounds(): Bounds
      +sync(ctx: RenderContext)
      +drawRec(ctx: RenderContext)
    }
    class Layers["h2d.Layers"] {
      +add(s: Object, layer: Int)
      +ysort(layer: Int)
    }
    class Drawable["h2d.Drawable"] {
      +color: h3d.Vector4
      +smooth: Bool
      +tileWrap: Bool
      +shaders: hxsl.ShaderList
      +addShader(s: Shader)
      +draw(ctx: RenderContext)
      +emitTile(ctx, tile)
    }
    class Bitmap["h2d.Bitmap"] {
      +tile: h2d.Tile
      +width,height: Float
    }
    class Text["h2d.Text"] {
      +text: String
      +font: h2d.Font
      +textAlign: Align
      +letterSpacing: Float
      +maxWidth: Float
      +glyphs: TileGroup
    }
    class Graphics["h2d.Graphics"] {
      +beginFill(color, alpha)
      +drawRect(x,y,w,h)
      +drawCircle(x,y,radius)
      +lineStyle(size,color)
      +endFill()
      +content: GraphicsContent
    }
    class TileGroup["h2d.TileGroup"] {
      +add(x,y,tile)
      +addColor(x,y,color,tile)
      +clear()
      +content: TileLayerContent
    }
    class Flow["h2d.Flow"] {
      +layout: FlowLayout
      +padding: Int
      +horizontalAlign: FlowAlign
      +overflow: FlowOverflow
      +reflow()
      +getProperties(e): FlowProperties
    }
    class Interactive["h2d.Interactive"] {
      +width,height: Float
      +onPush,onRelease: Event~Void
      +onClick: Event~Void
      +focus(),blur()
    }
    class Scene["h2d.Scene"] {
      +width,height: Int
      +scaleMode: ScaleMode
      +camera: Camera
      +renderer: RenderContext
      +addEventListener(f)
    }

    Object <|-- Layers
    Object <|-- Drawable
    Object <|-- Flow
    Object <|-- Interactive
    Layers <|-- Scene
    Drawable <|-- Bitmap
    Drawable <|-- Text
    Drawable <|-- Graphics
    Drawable <|-- TileGroup
```

Sources: [h2d/Object.hx:8-149](), [h2d/Drawable.hx:8-55](), [h2d/Scene.hx:105-255](), [h2d/Bitmap.hx:9-16](), [h2d/Text.hx:60-138](), [h2d/Graphics.hx:163-218](), [h2d/TileGroup.hx:145-189](), [h2d/Flow.hx:221-546](), [h2d/Interactive.hx:58-222]()

## Core Components

### Object: The Base Class

`h2d.Object` provides the core scene graph functionality. Key members include:

- Transform: `x`, `y`, `rotation`, `scaleX`, `scaleY` [h2d/Object.hx:27-62]()
- Hierarchy: `parent`, `children`, `addChild()`, `removeChild()` [h2d/Object.hx:88-132]()
- Matrix: `matA`, `matB`, `matC`, `matD` (2D transformation matrix) [h2d/Object.hx:64-68]()
- Absolute position: `absX`, `absY` (world-space coordinates) [h2d/Object.hx:70-71]()

**Transform Update Flow**
```mermaid
flowchart LR
    A["Set x/y/rotation/scale"] --> B["posChanged = true"]
    B --> C["Scene.sync()"]
    C --> D["Object.sync(ctx)"]
    D --> E["syncPos()"]
    E --> F["Calculate matA-D"]
    F --> G["Calculate absX, absY"]
    G --> H["Mark children posChanged"]
    H --> I["Recurse to children"]
```

The transformation matrix is recalculated in `syncPos()` when `posChanged` is true. The matrix represents the combined scale, rotation, and translation transforms. Child objects inherit their parent's transformation, creating a hierarchical coordinate system.

Sources: [h2d/Object.hx:149-194](), [h2d/Object.hx:463-504]()

### Scene: The Root Container

`h2d.Scene` extends `h2d.Layers` and serves as the root of the 2D scene graph. Key responsibilities:

- **Viewport Management**: `width`, `height`, `viewportScaleX/Y`, `viewportA/D/X/Y` [h2d/Scene.hx:110-158]()
- **Camera System**: `cameras` array, `interactiveCamera` for events [h2d/Scene.hx:194-318]()
- **Scaling Modes**: `scaleMode` controls viewport behavior [h2d/Scene.hx:185-186]()
- **Event Handling**: `handleEvent()`, `dispatchEvent()`, `getInteractive()` [h2d/Scene.hx:524-582]()
- **Rendering**: Uses `h2d.RenderContext` (accessible via `renderer` property) [h2d/Scene.hx:220-284]()

**Scene Scaling Modes**

| Mode | Description | Use Case |
|------|-------------|----------|
| `Resize` | Scene size matches window size | Dynamic layouts |
| `Stretch(w,h)` | Fixed scene size, stretched to window | Simple pixel art |
| `LetterBox(w,h,int,ha,va)` | Fixed size, scaled with aspect ratio | Pixel-perfect with borders |
| `Fixed(w,h,zoom,ha,va)` | Fixed size and zoom | Exact control |
| `Zoom(level)` | Scene size = ceil(window / level) | Pixel scaling |
| `AutoZoom(minW,minH,int)` | Dynamic size with minimum bounds | Responsive pixel art |

The `checkResize()` method recalculates viewport parameters based on the current `scaleMode` and window size, updating `viewportA/D/X/Y` values used by `h2d.RenderContext` for coordinate transformation. For details, see [Scene and Rendering](#4.1).

Sources: [h2d/Scene.hx:27-100](), [h2d/Scene.hx:333-423]()

### Drawable: Visual Elements

`h2d.Drawable` extends `h2d.Object` as the base class for renderable elements. Key features:

- **Color Tint**: `color` (h3d.Vector4) - RGBA multiplier [h2d/Drawable.hx:13]()
- **Filtering**: `smooth` - bilinear vs nearest filtering [h2d/Drawable.hx:20]()
- **Shaders**: `shaders` (hxsl.ShaderList) - custom shader pipeline [h2d/Drawable.hx:46]()
- **Blending**: Inherits `blendMode` from Object [h2d/Object.hx:106-107]()

Important methods:
- `addShader(s)` / `removeShader(s)` - Shader management [h2d/Drawable.hx:167-181]()
- `emitTile(ctx, tile)` - Core tile rendering method [h2d/Drawable.hx:184-187]()
- `adjustColor(col)` - Apply color matrix effects [h2d/Drawable.hx:107-119]()

**2D Rendering Pipeline**
```mermaid
flowchart TB
    A["h3d.Engine.render()"] --> B["Scene.render()"]
    B --> C["RenderContext.begin()"]
    C --> D["Scene.sync(ctx)"]
    D --> E["Object.sync() recursive"]
    E --> F["Scene.drawRec(ctx)"]
    F --> G["Object.drawRec() recursive"]
    G --> H["Drawable.draw(ctx)"]
    H --> I["Drawable.emitTile(ctx)"]
    I --> J["RenderContext.drawTile()"]
    J --> K["h3d.impl.Driver commands"]
    F --> L["RenderContext.end()"]
```

The `emitTile()` method is the core rendering primitive, called by most drawable subclasses. It transforms the tile coordinates into screen space and queues draw commands in `RenderContext`.

Sources: [h2d/Drawable.hx:8-55](), [h2d/Drawable.hx:167-187](), [h2d/RenderContext.hx:174-245]()

## Visual Elements

### Tile System

`h2d.Tile` represents a textured quad region for rendering. Core properties:

- **Texture Region**: `x`, `y`, `width`, `height` - position/size in texture [h2d/Tile.hx:36-56]()
- **UV Coordinates**: `u`, `v`, `u2`, `v2` - normalized texture coordinates [h2d/Tile.hx:18-21]()
- **Visual Offset**: `dx`, `dy` - rendering offset for anchoring [h2d/Tile.hx:26-30]()
- **Texture Reference**: `innerTex` (h3d.mat.Texture) - underlying texture [h2d/Tile.hx:16]()

**Tile Creation and Manipulation**

| Method | Description |
|--------|-------------|
| `fromTexture(tex)` | Create tile from entire texture [h2d/Tile.hx:442-444]() |
| `fromColor(col,w,h,alpha)` | Create solid color tile [h2d/Tile.hx:469-476]() |
| `fromBitmap(bmp)` | Create from BitmapData [h2d/Tile.hx:480-482]() |
| `sub(x,y,w,h,dx,dy)` | Create sub-region [h2d/Tile.hx:157-159]() |
| `center()` | Center tile origin [h2d/Tile.hx:166-168]() |
| `split(w,h)` | Split into grid [h2d/Tile.hx:281-299]() |
| `flipX()` / `flipY()` | Flip texture coords [h2d/Tile.hx:181-192]() |

The UV coordinates (`u`, `v`, `u2`, `v2`) are automatically calculated from texture-space coordinates in `setTexture()`. For details, see [Tile System](#4.2).

Sources: [h2d/Tile.hx:14-233](), [h2d/Tile.hx:442-482]()

### Bitmap

`h2d.Bitmap` renders a single `h2d.Tile`. It's the simplest drawable but inefficient for many sprites.

**Core Properties**
- `tile`: The tile to render [h2d/Bitmap.hx:15]()
- `width` / `height`: Optional scaling (maintains aspect if only one set) [h2d/Bitmap.hx:23-34]()

The `draw()` method calls `emitTile(ctx, tile)` which queues the tile for batch rendering. For rendering many tiles efficiently, use `h2d.TileGroup` or `h2d.SpriteBatch`.

Sources: [h2d/Bitmap.hx:9-68]()

## Text Rendering

### h2d.Text

`h2d.Text` renders text using bitmap fonts (`h2d.Font`). Text is built into a `TileGroup` of character glyphs positioned according to font metrics.

**Core Properties**

| Property | Type | Purpose |
|----------|------|---------|
| `font` | h2d.Font | Bitmap font with character tiles [h2d/Text.hx:64]() |
| `text` | String | Text to render [h2d/Text.hx:68]() |
| `textColor` | Int | RGB color (alpha from Drawable) [h2d/Text.hx:72]() |
| `textAlign` | Align | Left/Right/Center/MultilineRight/MultilineCenter [h2d/Text.hx:101]() |
| `maxWidth` | Float | Word-wrap width [h2d/Text.hx:79]() |
| `letterSpacing` | Float | Extra horizontal spacing [h2d/Text.hx:105]() |
| `lineSpacing` | Float | Extra vertical spacing [h2d/Text.hx:109]() |
| `dropShadow` | Object | Shadow effect {dx, dy, color, alpha} [h2d/Text.hx:84]() |

For details on text layout and formatting, see [Text Rendering](#4.4).

### h2d.Font

`h2d.Font` represents a bitmap font with character glyphs stored as tiles. Fonts can be standard bitmap fonts or Signed Distance Field (SDF) fonts for high-quality scaling [h2d/Font.hx:109-137]().

### h2d.HtmlText

`h2d.HtmlText` extends `h2d.Text` with HTML tag support, including color changes, bold/italic styles, inline images, and hyperlinks [h2d/HtmlText.hx:46-248]().

### h2d.TextInput

`h2d.TextInput` provides an editable text field with cursor management, selection, and history (undo/redo) [h2d/TextInput.hx:11-87]().

Sources: [h2d/Text.hx:60-145](), [h2d/Text.hx:397-543](), [h2d/Font.hx:100-156](), [h2d/HtmlText.hx:46-248](), [h2d/TextInput.hx:11-87]()

## Graphics

`h2d.Graphics` provides vector drawing with GPU tessellation. Geometry is stored in `GraphicsContent` and uploaded as vertex buffers.

**Drawing API**

| Method | Purpose |
|--------|---------|
| `beginFill(color, alpha)` | Start fill area [h2d/Graphics.hx:1023-1033]() |
| `lineStyle(size, color, alpha)` | Set line stroke [h2d/Graphics.hx:1011-1021]() |
| `drawRect(x,y,w,h)` | Rectangle [h2d/Graphics.hx:1049-1077]() |
| `drawCircle(x,y,radius)` | Circle [h2d/Graphics.hx:1079-1104]() |
| `lineTo(x,y)` / `moveTo(x,y)` | Path commands [h2d/Graphics.hx:949-964]() |
| `endFill()` | Finish fill area [h2d/Graphics.hx:1035-1047]() |
| `clear()` | Clear all graphics [h2d/Graphics.hx:228-241]() |

Sources: [h2d/Graphics.hx:154-218](), [h2d/Graphics.hx:949-1171](), [h2d/Graphics.hx:30-151]()

## Layout System

`h2d.Flow` provides automatic layout with support for padding, spacing, alignment, and overflow. It positions children based on `layout` mode and recalculates on property changes via `reflow()`.

**Flow Layout Modes**

| Mode | Description | Behavior |
|------|-------------|----------|
| `Horizontal` | Left to right | Items flow horizontally, wrapping with `multiline` [h2d/Flow.hx:49]() |
| `Vertical` | Top to bottom | Items flow vertically, wrapping with `multiline` [h2d/Flow.hx:58]() |
| `Stack` | Independent | Items positioned independently, no auto-layout [h2d/Flow.hx:62]() |

**Overflow Modes**

| Mode | Description |
|------|-------------|
| `Expand` | Flow expands to fit content [h2d/Flow.hx:72]() |
| `Limit` | Content can exceed bounds visually [h2d/Flow.hx:78]() |
| `Hidden` | Content clipped to bounds [h2d/Flow.hx:84]() |
| `Scroll` | Scrollable with `scrollPosY` [h2d/Flow.hx:88]() |

For details on UI layout and domkit integration, see [UI Components](#4.3).

Sources: [h2d/Flow.hx:6-89](), [h2d/Flow.hx:221-546](), [h2d/Flow.hx:97-216](), [h2d/Flow.hx:1173-1875]()

## Interactivity

`h2d.Interactive` handles mouse/touch events for 2D objects. Interactives are registered with `h2d.Scene` and sorted by scene hierarchy depth to ensure correct event ordering.

**Event System Flow**
```mermaid
flowchart LR
    A["hxd.Window input"] --> B["hxd.SceneEvents"]
    B --> C["Scene.handleEvent(e)"]
    C --> D["Find Interactive via<br/>scene.interactive array"]
    D --> E["Check bounds + visibility"]
    E --> F["Interactive.handleEvent(e)"]
    F --> G["Call event callbacks<br/>(onPush, onClick, etc)"]
    G --> H["Event propagation<br/>if !e.cancel"]
```

**Event Callbacks**

| Callback | When Called |
|----------|-------------|
| `onPush` | Mouse/touch down [h2d/Interactive.hx:169-176]() |
| `onRelease` | Mouse/touch up [h2d/Interactive.hx:177-183]() |
| `onClick` | Complete click (push + release) [h2d/Interactive.hx:184-191]() |
| `onOver` | Mouse enters area [h2d/Interactive.hx:157-162]() |
| `onOut` | Mouse leaves area [h2d/Interactive.hx:163-167]() |

For details on event handling and propagation, see [Interactive Elements](#4.5).

Sources: [h2d/Interactive.hx:58-222](), [h2d/Scene.hx:524-582](), [h2d/Scene.hx:656-704]()

## DomKit Integration

The 2D Framework integrates with DomKit for declarative UI with CSS-like styling. `h2d.domkit.Style` manages the loading and application of CSS rules to `h2d.Object` hierarchies [h2d/domkit/Style.hx:9-53]().

**Custom Property Parsers**

`h2d.domkit.BaseComponents.CustomParser` extends DomKit's CSS parser with 2D-specific types:
- `parseTile()` - Tile from path or color [h2d/domkit/BaseComponents.hx:93-127]()
- `parseFont()` - Font loading with SDF support [h2d/domkit/BaseComponents.hx:189-263]()
- `parseAlign()` - Flow alignment [h2d/domkit/BaseComponents.hx:138-186]()

Sources: [h2d/domkit/BaseComponents.hx:7-527](), [h2d/domkit/Style.hx:9-165]()

## Batch Rendering Optimization

For performance-critical rendering of many sprites, Heaps provides batching classes that reduce draw calls.

### h2d.TileGroup

`h2d.TileGroup` batches tiles with identical texture into single draw calls. Tiles are stored as quads in `TileLayerContent` vertex buffers [h2d/TileGroup.hx:145-265]().

### h2d.SpriteBatch

`h2d.SpriteBatch` extends TileGroup with per-element state via `BatchElement`, allowing individual transformations and visibility toggles [h2d/SpriteBatch.hx:26-94]().

### h2d.ScaleGrid

`h2d.ScaleGrid` provides 9-slice scaling for UI elements, internally using `TileGroup` to render the corner, edge, and center regions [h2d/ScaleGrid.hx:9-299]().

Sources: [h2d/TileGroup.hx:145-265](), [h2d/SpriteBatch.hx:26-94](), [h2d/ScaleGrid.hx:9-299]()

## Summary

The 2D Framework provides a comprehensive set of tools for creating interactive 2D applications:

- A flexible scene graph architecture
- Efficient rendering of images, text, and shapes
- A powerful layout system
- Event-driven interactivity
- Integration with styling systems
- Performance optimization options

This combination makes it suitable for a wide range of applications, from simple interfaces to complex 2D games.

---

# Page: Scene and Rendering

# Scene and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h2d/BlendMode.hx
- h2d/Camera.hx
- h2d/Drawable.hx
- h2d/Dropdown.hx
- h2d/Object.hx
- h2d/RenderContext.hx
- h2d/Scene.hx
- h2d/Sprite.hx
- h2d/Video.hx
- h2d/filter/Filter.hx
- h2d/filter/Group.hx
- h3d/shader/Base2d.hx
- h3d/shader/ColorKey.hx
- samples/Camera2D.hx
- samples/Video.hx

</details>



This page covers the 2D scene graph, rendering context, and drawing pipeline in Heaps. It explains how scenes are structured, how rendering is managed, and how 2D objects are drawn to the screen. For 3D scene management, see Scene Management.

## Overview

In Heaps, 2D scenes are managed through the `h2d.Scene` class, which serves as the root container for all 2D objects. The rendering process is handled by the `h2d.RenderContext` class, which coordinates with the underlying graphics engine to draw objects to the screen.

```mermaid
graph TD
    subgraph "Scene Hierarchy"
        Scene["h2d.Scene"]
        Drawable["h2d.Drawable"]
        Object["h2d.Object"]
        Layers["h2d.Layers"]
    end
    
    subgraph "Rendering System"
        RenderContext["h2d.RenderContext"]
        Engine["h3d.Engine"]
        BaseShader["h3d.shader.Base2d"]
    end
    
    Layers --> Object
    Scene --> Layers
    Drawable --> Object
    Scene -- "uses" --> RenderContext
    RenderContext -- "uses" --> BaseShader
    RenderContext -- "renders via" --> Engine
```

Sources: [h2d/Scene.hx:109-110](), [h2d/RenderContext.hx:22-45](), [h2d/Drawable.hx:8-15]()

## The Scene Class

The `h2d.Scene` class is the root of a 2D scene graph and serves as the container for all 2D objects. It extends `Layers` and implements both `h3d.IDrawable` and `hxd.SceneEvents.InteractiveScene` interfaces.

```mermaid
classDiagram
    class Scene {
        +width: Int
        +height: Int
        +viewportA: Float
        +viewportD: Float
        +scaleMode: ScaleMode
        +cameras: Array~Camera~
        +interactiveCamera: Camera
        +renderer: RenderContext
        +checkResize()
        +addCamera(cam: Camera)
        +removeCamera(cam: Camera)
        +render(engine: Engine)
        +sync(ctx: RenderContext)
    }
    
    class Object {
        +x: Float
        +y: Float
        +visible: Bool
        +alpha: Float
        +rotation: Float
        +scaleX: Float
        +scaleY: Float
        +parent: Object
        +addChild(o: Object)
        +removeChild(o: Object)
        +syncPos()
    }
    
    class Layers {
        +add(s: Object, layer: Int)
        +getChildAt(index: Int)
    }
    
    Layers --|> Object
    Scene --|> Layers
```

Sources: [h2d/Scene.hx:109-152](), [h2d/Object.hx:21-138](), [h2d/Scene.hx:194-210]()

### Properties and Functionality

1. **Dimensions**: The `width` and `height` properties represent the scene's dimensions in pixels, which can change based on window size and scaling mode [h2d/Scene.hx:114-119]().
2. **Viewport Control**: The scene manages viewport parameters including `viewportA`, `viewportD`, `viewportX`, and `viewportY` that control how the scene is projected onto the screen [h2d/Scene.hx:124-138]().
3. **Rendering**: The scene's `renderer` property (RenderContext) is responsible for drawing the scene [h2d/RenderContext.hx:19-22]().

### Scale Modes

The scene supports several scaling modes to handle different screen sizes and resolutions:

*   **Resize**: Matches scene size to window size [h2d/Scene.hx:32]().
*   **Stretch**: Sets constant Scene size and stretches it to cover the entire window [h2d/Scene.hx:40]().
*   **LetterBox**: Sets constant size and upscales while preserving aspect-ratio [h2d/Scene.hx:59]().
*   **Zoom**: Upscales/downscales the Scene according to a specific level [h2d/Scene.hx:80]().
*   **AutoZoom**: Ensures the Scene size will be of a minimum specified size [h2d/Scene.hx:99]().

Sources: [h2d/Scene.hx:27-104]()

### Camera System

The scene supports multiple cameras via `h2d.Camera`, which can be used to render different views of the same scene [h2d/Scene.hx:194]().

- Each camera can have its own transformation (position, rotation, scale) [samples/Camera2D.hx:156-163]().
- Cameras can selectively render specific layers using `layerVisible` [samples/Camera2D.hx:77]().
- One camera is designated as the `interactiveCamera` for event handling [samples/Camera2D.hx:83]().
- Cameras are added to the Scene camera list during construction or via `addCamera()` [samples/Camera2D.hx:121]().

Sources: [h2d/Scene.hx:194-210](), [h2d/Camera.hx:1-50](), [samples/Camera2D.hx:75-135]()

## Render Context

The `h2d.RenderContext` class manages the actual rendering process. It serves as a bridge between the scene graph and the graphics hardware.

### Rendering Pipeline

The rendering pipeline in Heaps 2D follows these general steps:

1.  **Initialization**: The `begin()` method sets up the viewport, initializes `baseShader` (h3d.shader.Base2d), and prepares the engine driver [h2d/RenderContext.hx:174-202]().
2.  **Object Traversal**: The scene graph is traversed. `RenderContext` supports `front2back` rendering for optimization [h2d/RenderContext.hx:60]().
3.  **Drawing**: Each drawable object is rendered. `RenderContext` manages `globalAlpha` and `currentBlend` mode [h2d/RenderContext.hx:30-126]().
4.  **Buffering**: If `heaps_emit_tile_buffering` is enabled, vertices are collected into a `FloatBuffer` before being sent to the GPU [h2d/RenderContext.hx:24-36]().

Sources: [h2d/RenderContext.hx:134-230](), [h2d/RenderContext.hx:675-772]()

### Viewport and Target Management

- **Push/Pop Camera**: Manages the camera stack to change views during a single frame [h2d/RenderContext.hx:252-277]().
- **Push/Pop Target**: Directs rendering to a specific `h3d.mat.Texture` [h2d/RenderContext.hx:382-418]().
- **Render Zones**: Defines clipping rectangles (Scissor test) using `pushRenderZone` and `popRenderZone` [h2d/RenderContext.hx:468-511]().

Sources: [h2d/RenderContext.hx:101-112](), [h2d/RenderContext.hx:468-528]()

## Drawable Objects

The `h2d.Drawable` class is the base class for all 2D objects that render something on screen.

### Visual Properties

- **Color**: `color` is a `h3d.Vector4` multiplier (RGBA) [h2d/Drawable.hx:13]().
- **Smoothing**: `smooth` enables hardware bilinear filtering [h2d/Drawable.hx:20]().
- **Color Effects**: Includes `colorKey` for transparency by color, `colorMatrix` for transformations, and `colorAdd` for additive coloring [h2d/Drawable.hx:34-44]().

Sources: [h2d/Drawable.hx:8-44]()

### Shader Support

Drawables manage a list of `hxsl.Shader` instances:
- **`addShader`**: Adds and sorts a shader into the pipeline [h2d/Drawable.hx:167-171]().
- **`removeShader`**: Removes a specific shader instance [h2d/Drawable.hx:176-190]().
- **`getShader`**: Retrieves a shader by class type [h2d/Drawable.hx:146-153]().

Sources: [h2d/Drawable.hx:46](), [h2d/Drawable.hx:146-190]()

### Drawing Implementation

The `emitTile` function is the core of the 2D rendering loop:
1.  If buffering is disabled, it calls `ctx.drawTile` immediately [h2d/Drawable.hx:195-197]().
2.  If buffering is enabled, it calculates the four corners of the tile based on the object's absolute matrix (`matA`, `matB`, `matC`, `matD`) and appends position, UV, and color data to the context buffer [h2d/Drawable.hx:201-254]().

Sources: [h2d/Drawable.hx:192-255]()

## Base Shader (Base2d)

The `h3d.shader.Base2d` shader is the standard shader for 2D rendering. It handles:
- **Transformations**: Applies `absoluteMatrix` and `viewport` transformations in the vertex stage [h3d/shader/Base2d.hx:59-72]().
- **UV Calculation**: Handles tile UV coordinates and `hasUVPos` offsets [h3d/shader/Base2d.hx:53]().
- **Pixel Discard**: Implements `killAlpha` to discard pixels below a threshold [h3d/shader/Base2d.hx:75]().

Sources: [h3d/shader/Base2d.hx:5-82]()

## Detailed Rendering Flow

```mermaid
sequenceDiagram
    participant S as h2d.Scene
    participant RC as h2d.RenderContext
    participant D as h2d.Drawable
    participant E as h3d.Engine

    S->>RC: begin()
    RC->>E: selectMaterial(pass)
    S->>S: sync(ctx)
    S->>D: drawRec(ctx)
    D->>RC: drawTile(this, tile) / emitTile(ctx, tile)
    RC->>RC: initShaders(shaders)
    RC->>E: selectShader(compiledShader)
    RC->>E: uploadShaderBuffers(buffers, Globals)
    RC->>E: renderQuadBuffer(buffer)
    S->>RC: end()
```

Sources: [h2d/Scene.hx:782-796](), [h2d/RenderContext.hx:174-230](), [h2d/Drawable.hx:192-255]()

---

# Page: Tile System

# Tile System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h2d/Bitmap.hx
- h2d/BlendMode.hx
- h2d/Drawable.hx
- h2d/Graphics.hx
- h2d/RenderContext.hx
- h2d/Scene.hx
- h2d/Sprite.hx
- h2d/SpriteBatch.hx
- h2d/Tile.hx
- h2d/TileGroup.hx
- h3d/shader/Base2d.hx
- h3d/shader/ColorKey.hx

</details>



The Tile System provides 2D texture region management and tile-based rendering in Heaps. A `h2d.Tile` represents a rectangular region of a `h3d.mat.Texture` using UV coordinates, enabling efficient sprite rendering, texture atlasing, and batched drawing. This system forms the foundation of all 2D graphics rendering.

For information about the 2D scene graph and rendering pipeline, see Scene and Rendering. For text rendering which uses tiles internally, see Text Rendering.

---

## Core Concept: h2d.Tile

`h2d.Tile` represents a rectangular region within a texture, defined by position (`x`, `y`), dimensions (`width`, `height`), and visual offsets (`dx`, `dy`). UV coordinates (`u`, `v`, `u2`, `v2`) are automatically computed from pixel coordinates. [h2d/Tile.hx:14-30]()

### Tile Structure

```mermaid
graph LR
    Tile["h2d.Tile"]
    Texture["h3d.mat.Texture<br/>(GPU Texture)"]
    
    Tile -->|"innerTex"| Texture
    
    subgraph "Pixel Space"
        PixelCoords["x, y<br/>width, height"]
    end
    
    subgraph "UV Space (0-1)"
        UVCoords["u, v<br/>u2, v2"]
    end
    
    subgraph "Visual Offset"
        Offset["dx, dy<br/>(origin point)"]
    end
    
    Tile --> PixelCoords
    Tile --> UVCoords
    Tile --> Offset
    
    PixelCoords -.->|"computed from"| UVCoords
```

**Sources:** [h2d/Tile.hx:14-130]()

The relationship between pixel and UV coordinates is:
- `u = x / texture.width`
- `v = y / texture.height`
- `u2 = (x + width) / texture.width`
- `v2 = (y + height) / texture.height`

UV coordinates are recomputed whenever position or size changes via `setPosition()` or `setSize()`. [h2d/Tile.hx:122-130](), [h2d/Tile.hx:197-220]()

### Visual Offsets (dx, dy)

The `dx` and `dy` properties define the visual origin point for rendering. When a tile is drawn at position `(x, y)`, it renders at `(x + dx, y + dy)`. This enables: [h2d/Tile.hx:23-30]()

- **Sprite pivots**: Center a tile using `tile.center()` which sets `dx = -width/2`, `dy = -height/2`. [h2d/Tile.hx:166-176]()
- **Animation alignment**: Keep sprites aligned when frames have different sizes.
- **Trimmed sprites**: Preserve original position after `autoCut()` removes transparent pixels. [h2d/Tile.hx:381-402]()

---

## Tile Creation

Tiles cannot be instantiated directly; they are created through static factory methods or resource loading. [h2d/Tile.hx:4-12]()

### Tile Creation Methods

```mermaid
graph TB
    subgraph "Creation Sources"
        ResImage["hxd.res.Image.toTile()"]
        FromTex["Tile.fromTexture()"]
        FromBmp["Tile.fromBitmap()"]
        FromPix["Tile.fromPixels()"]
        FromColor["Tile.fromColor()"]
        AutoCut["Tile.autoCut()"]
    end
    
    subgraph "Intermediate Data"
        Texture["h3d.mat.Texture"]
        BitmapData["hxd.BitmapData"]
        Pixels["hxd.Pixels"]
    end
    
    subgraph "Result"
        Tile["h2d.Tile"]
        TileGrid["Array<Array<Tile>>"]
    end
    
    ResImage --> Tile
    FromTex --> Texture
    Texture --> Tile
    
    FromBmp --> BitmapData
    BitmapData --> Texture
    
    FromPix --> Pixels
    Pixels --> Texture
    
    FromColor --> Texture
    
    AutoCut --> BitmapData
    AutoCut --> TileGrid
```

**Sources:** [h2d/Tile.hx:346-419]()

| Method | Purpose | Creates Texture |
|--------|---------|-----------------|
| `fromTexture(t)` | Wraps existing texture | No |
| `fromBitmap(bmp)` | Uploads BitmapData to GPU | Yes |
| `fromPixels(pixels)` | Creates POT texture from pixels | Yes |
| `fromColor(color, w, h, alpha)` | Creates 1x1 solid color, scaled to size | Yes |
| `autoCut(bmp, w, h)` | Splits bitmap into grid, trimming transparent regions | Yes |

**Sources:** [h2d/Tile.hx:346-402]()

### Creating Sub-Tiles

Once a base tile exists, create sub-regions without additional texture allocations: [h2d/Tile.hx:11-12]()

```mermaid
graph TB
    BaseTile["Base Tile<br/>(full texture)"]
    
    Sub["tile.sub(x, y, w, h, dx, dy)"]
    Split["tile.split(frames, vertical)"]
    Grid["tile.grid(size, dx, dy)"]
    GridFlat["tile.gridFlatten(size, dx, dy)"]
    Center["tile.center()"]
    Clone["tile.clone()"]
    
    BaseTile --> Sub
    BaseTile --> Split
    BaseTile --> Grid
    BaseTile --> GridFlat
    BaseTile --> Center
    BaseTile --> Clone
    
    Sub --> SubTile["Tile<br/>(region)"]
    Split --> TileArray["Array<Tile>"]
    Grid --> TileGrid["Array<Array<Tile>>"]
    GridFlat --> TileArray2["Array<Tile>"]
    Center --> CenteredTile["Tile<br/>(centered origin)"]
    Clone --> ClonedTile["Tile<br/>(copy)"]
```

**Sources:** [h2d/Tile.hx:149-326]()

- **`sub(x, y, w, h, dx, dy)`**: Creates tile at offset `(this.x + x, this.y + y)` with new dimensions. [h2d/Tile.hx:157-159]()
- **`split(frames, vertical, subpixel)`**: Divides tile into equal strips. [h2d/Tile.hx:295-312]()
- **`grid(size, dx, dy)`**: Creates 2D array `[x][y]` of tiles. [h2d/Tile.hx:318-326]()
- **`gridFlatten(size, dx, dy)`**: Creates 1D array ordered `[y * cols + x]`. [h2d/Tile.hx:332-344]()
- **`center()`**: Returns new tile with `dx/dy` set to center. [h2d/Tile.hx:166-168]()
- **`clone()`**: Duplicates tile instance (shares same texture). [h2d/Tile.hx:259-261]()

---

## Tile Manipulation

Tiles support various transformations that modify UV coordinates or visual properties:

### Transformation Methods

| Method | Effect | Modifies |
|--------|--------|----------|
| `flipX()` | Horizontally flips UV and dx | `u`, `u2`, `dx` [h2d/Tile.hx:181-184]() |
| `flipY()` | Vertically flips UV and dy | `v`, `v2`, `dy` [h2d/Tile.hx:189-192]() |
| `setPosition(x, y)` | Moves tile region on texture | `x`, `y`, UV coords [h2d/Tile.hx:197-207]() |
| `setSize(w, h)` | Resizes tile region | `width`, `height`, UV coords [h2d/Tile.hx:212-220]() |
| `scaleToSize(w, h)` | Scales without changing UV | `width`, `height` only [h2d/Tile.hx:229-232]() |
| `scrollDiscrete(dx, dy)` | Scrolls UV coordinates | UV coords, `x`, `y` [h2d/Tile.hx:237-245]() |
| `setCenterRatio(px, py)` | Sets origin as ratio | `dx`, `dy` [h2d/Tile.hx:173-176]() |

### UV Coordinate Flipping

Flipping inverts the UV order and adjusts visual offset:

```mermaid
graph LR
    subgraph "Normal"
        N1["u < u2<br/>v < v2"]
        N2["dx = 0"]
    end
    
    subgraph "After flipX()"
        F1["u > u2<br/>v < v2"]
        F2["dx = -dx - width"]
    end
    
    N1 -->|"flipX()"| F1
    N2 -->|"flipX()"| F2
```

**Sources:** [h2d/Tile.hx:181-184](), [h2d/Tile.hx:269-278]()

### Scale vs ScaleToSize

- **`setSize(w, h)`**: Changes both dimensions and UV coordinates — actual texture region changes. [h2d/Tile.hx:212-220]()
- **`scaleToSize(w, h)`**: Changes dimensions but keeps UV coordinates — stretches/compresses the same texture region. [h2d/Tile.hx:229-232]()

---

## Tile-Based Rendering Components

Multiple rendering components use tiles with different performance characteristics and use cases.

### Component Comparison

```mermaid
graph TB
    subgraph "Single Tile Rendering"
        Bitmap["h2d.Bitmap<br/>• One tile per object<br/>• Simplest API<br/>• One draw call per instance"]
    end
    
    subgraph "Vector Graphics"
        Graphics["h2d.Graphics<br/>• Vector drawing<br/>• Tile fill support<br/>• Dynamic geometry"]
    end
    
    subgraph "Static Batching"
        TileGroup["h2d.TileGroup<br/>• Upload-once geometry<br/>• Best for static content<br/>• Invalidate to refresh"]
    end
    
    subgraph "Dynamic Batching"
        SpriteBatch["h2d.SpriteBatch<br/>• Per-frame upload<br/>• BatchElement system<br/>• Update callbacks"]
    end
    
    Tile["h2d.Tile"] --> Bitmap
    Tile --> Graphics
    Tile --> TileGroup
    Tile --> SpriteBatch
```

**Sources:** [h2d/Bitmap.hx:4-8](), [h2d/Graphics.hx:154-162](), [h2d/TileGroup.hx:551-560](), [h2d/SpriteBatch.hx:180-189]()

| Component | Use Case | GPU Upload | Modification | Texture Swaps |
|-----------|----------|------------|--------------|---------------|
| **Bitmap** | Single sprite, UI elements | Per-frame | Free | One per Bitmap |
| **Graphics** | Vector shapes, tile fill | Per-frame | Redraw via `clear()` | Multiple (batched) |
| **TileGroup** | Static tilemaps, backgrounds | On invalidate | Must call `invalidate()` | Multiple (batched) |
| **SpriteBatch** | Particles, dynamic sprites | Per-frame | Add/remove elements | Multiple (batched) |

---

## h2d.Bitmap: Single Tile Rendering

The simplest drawable that renders a single tile. [h2d/Bitmap.hx:4-8]()

### Bitmap Properties

- **`tile`**: The tile to display. [h2d/Bitmap.hx:15]()
- **`width`/`height`**: Optional rescaling that maintains aspect ratio. [h2d/Bitmap.hx:23-31]()

When `width` or `height` is set, the tile is scaled during rendering without permanently modifying the tile instance dimensions. [h2d/Bitmap.hx:74-91]()

---

## h2d.Graphics: Vector Drawing with Tiles

`h2d.Graphics` provides vector drawing primitives and supports tile-based fills. [h2d/Graphics.hx:154-160]()

### Graphics Tile Fill

```mermaid
graph TB
    Begin["beginTileFill(dx, dy, scaleX, scaleY, tile)"]
    Draw["Drawing operations<br/>(drawRect, lineTo, etc.)"]
    End["endFill()"]
    
    Begin --> SetMatrix["Compute UV transform matrix<br/>ma, mb, mc, md, mx, my"]
    SetMatrix --> Draw
    Draw --> AddVertex["addVertex(x, y, r, g, b, a,<br/>u = x*ma + y*mc + mx,<br/>v = x*mb + y*md + my)"]
    AddVertex --> Content["GraphicsContent<br/>(FloatBuffer + IndexBuffer)"]
    Draw --> End
```

**Sources:** [h2d/Graphics.hx:478-505](), [h2d/Graphics.hx:841-856]()

The transform matrix converts vertex positions to UV coordinates. [h2d/Graphics.hx:462-476]()

---

## h2d.TileGroup: Static Batched Rendering

`h2d.TileGroup` batches multiple tiles into a single vertex buffer with an upload-once policy. [h2d/TileGroup.hx:551-560]()

### TileGroup Architecture

```mermaid
graph TB
    TileGroup["h2d.TileGroup"]
    Content["TileLayerContent"]
    FloatBuf["hxd.FloatBuffer<br/>(CPU buffer)"]
    VBO["h3d.Buffer<br/>(GPU buffer)"]
    State["BatchDrawState<br/>(texture tracking)"]
    
    TileGroup --> Content
    Content --> FloatBuf
    Content --> VBO
    Content --> State
    
    Add["add(x, y, tile)<br/>addColor(x, y, r, g, b, a, tile)<br/>addTransform(x, y, sx, sy, rot, c, tile)"]
    Add --> FloatBuf
    
    Invalidate["invalidate()"] -->|"disposes"| VBO
    Flush["flush()"] -->|"allocates if needed"| VBO
    
    FloatBuf -.->|"upload on flush"| VBO
```

**Sources:** [h2d/TileGroup.hx:30-134](), [h2d/TileGroup.hx:562-718]()

### TileLayerContent Internal Structure

`TileLayerContent` manages the geometry buffer: [h2d/TileGroup.hx:10-28]()

- **Vertex format**: `[x, y, u, v, r, g, b, a]` (8 floats per vertex). [h2d/TileGroup.hx:91-122]()
- **Bounds tracking**: Maintains `xMin`, `yMin`, `xMax`, `yMax` as tiles are added. [h2d/TileGroup.hx:124-130]()
- **State management**: `BatchDrawState` tracks texture changes for batching. [h2d/TileGroup.hx:132-133]()

**Sources:** [h2d/TileGroup.hx:10-548]()

---

## h2d.SpriteBatch: Dynamic Batched Rendering

`h2d.SpriteBatch` batches tiles with per-frame upload, enabling dynamic modification through `BatchElement` instances. [h2d/SpriteBatch.hx:181-190]()

### SpriteBatch Architecture

```mermaid
graph TB
    SpriteBatch["h2d.SpriteBatch"]
    Elements["Linked list of BatchElement"]
    Element1["BatchElement<br/>(x, y, scale, rotation, rgba, tile)"]
    Element2["BatchElement"]
    Element3["BatchElement"]
    
    SpriteBatch --> Elements
    Elements --> Element1
    Element1 -->|"next"| Element2
    Element2 -->|"next"| Element3
    
    subgraph "Per-Frame Process"
        Sync["sync(ctx)"]
        Update["Update elements<br/>(if hasUpdate)"]
        Flush["flush()"]
        Build["Build FloatBuffer<br/>from elements"]
        Upload["Upload to h3d.Buffer"]
    end
    
    SpriteBatch --> Sync
    Sync --> Update
    Update --> Flush
    Flush --> Build
    Build --> Upload
```

**Sources:** [h2d/SpriteBatch.hx:191-293](), [h2d/SpriteBatch.hx:330-442]()

### BatchElement System

`BatchElement` represents a single sprite instance: [h2d/SpriteBatch.hx:27-139]()

- **Transform**: `x`, `y`, `scaleX`, `scaleY`, `rotation`. [h2d/SpriteBatch.hx:31-59]()
- **Color**: `r`, `g`, `b`, `a`. [h2d/SpriteBatch.hx:63-75]()
- **Tile**: `t`. [h2d/SpriteBatch.hx:82]()

### Update Callback System

When `hasUpdate = true`, each element's `update(elapsedTime)` is called per frame. [h2d/SpriteBatch.hx:282-292]() `BasicElement` extends this with simple physics. [h2d/SpriteBatch.hx:146-177]()

---

## Batch Rendering Architecture

Batching components use `BatchDrawState` to minimize draw calls by grouping quads sharing the same texture. [h2d/TileGroup.hx:4-5](), [h2d/SpriteBatch.hx:4-5]()

### Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Heaps Tile Components"
        Region["Texture Region"] --> TileClass["h2d.Tile"]
        Region --> SubRegion["h2d.Tile.sub()"]
        
        SingleDraw["Single Tile Object"] --> BitmapClass["h2d.Bitmap"]
        StaticBatch["Static Batcher"] --> TGClass["h2d.TileGroup"]
        DynamicBatch["Dynamic Batcher"] --> SBClass["h2d.SpriteBatch"]
        DynamicElement["Batch Member"] --> BEClass["h2d.BatchElement"]
    end
    
    subgraph "Internal Systems"
        DrawState["Draw Batcher"] --> BDSClass["h2d.impl.BatchDrawState"]
        BufferAlloc["Buffer Allocator"] --> AllocClass["hxd.impl.Allocator"]
        Renderer["2D Renderer"] --> RCClass["h2d.RenderContext"]
    end
    
    TileClass --> BDSClass
    TGClass --> BDSClass
    SBClass --> BDSClass
    RCClass --> BDSClass
```

**Sources:** [h2d/Tile.hx:14](), [h2d/Bitmap.hx:9](), [h2d/TileGroup.hx:562](), [h2d/SpriteBatch.hx:191](), [h2d/SpriteBatch.hx:27](), [h2d/RenderContext.hx:22]()

### Renderer Interaction

The `RenderContext` coordinates the 2D rendering pass. [h2d/RenderContext.hx:22]()

```mermaid
graph TD
    RC["h2d.RenderContext"]
    Shader["h3d.shader.Base2d"]
    Pass["h3d.mat.Pass"]
    
    RC -->|"manages"| Shader
    RC -->|"selects"| Pass
    
    RC -->|"begin()"| Init["initShaders()"]
    Init --> SelectShader["engine.selectShader()"]
    
    RC -->|"drawTile()"| Emit["emitTile()"]
```

**Sources:** [h2d/RenderContext.hx:174-202](), [h2d/RenderContext.hx:221-230](), [h2d/Drawable.hx:192-255]()

### Memory and Disposal

- **Tile Disposal**: `tile.dispose()` disposes the underlying texture. [h2d/Tile.hx:248-254]()
- **Buffer Allocation**: `TileGroup` and `SpriteBatch` use `hxd.impl.Allocator` to recycle buffers. [h2d/TileGroup.hx:48-49](), [h2d/SpriteBatch.hx:430-441]()

**Sources:** [h2d/Tile.hx:248-254](), [h2d/TileGroup.hx:47-51](), [h2d/SpriteBatch.hx:430-441]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h2d/Flow.hx
- h2d/Interactive.hx
- h2d/Layers.hx
- h2d/Mask.hx
- h2d/ScaleGrid.hx
- h2d/domkit/BaseComponents.hx
- h2d/domkit/InitComponents.hx
- h2d/domkit/Object.hx
- h2d/domkit/Style.hx
- h3d/scene/Interactive.hx
- hxd/Event.hx
- hxd/SceneEvents.hx
- samples/Domkit.hx
- samples/ScaleMode2D.hx

</details>



This page documents the UI component system in Heaps' 2D framework, focusing on the `Flow` layout engine and DomKit integration. Flow provides automatic positioning and sizing of UI elements through CSS-like layout rules, padding, alignment, and overflow control.

For text rendering components (`Text`, `HtmlText`, `TextInput`), see [Text Rendering](#4.4). For event handling and interactivity, see [Interactive Elements](#4.5). For the underlying scene structure, see [Scene and Rendering](#4.1).

---

## Flow Layout System

The `h2d.Flow` class [h2d/Flow.hx:221]() is the primary automatic layout system in Heaps. It positions child elements according to layout rules, handling alignment, spacing, padding, and overflow automatically.

### Layout Modes

Flow supports three layout modes via `FlowLayout` enum [h2d/Flow.hx:40-63]():

| Mode | Description | Multiline Behavior |
|------|-------------|-------------------|
| `Horizontal` | Children flow left-to-right (or RTL if `reverse` enabled) | Wraps to next row when exceeding `maxWidth` |
| `Vertical` | Children flow top-to-bottom (or BTT if `reverse` enabled) | Wraps to next column when exceeding `maxHeight` |
| `Stack` | Children positioned independently | No wrapping; `reverse` has no effect |

**Sources:** [h2d/Flow.hx:40-63](), [h2d/Flow.hx:463-494]()

```mermaid
graph TB
    Flow["h2d.Flow<br/>layout system"]
    
    subgraph "Layout Modes"
        Horizontal["Horizontal<br/>X-axis flow"]
        Vertical["Vertical<br/>Y-axis flow"]
        Stack["Stack<br/>Independent positioning"]
    end
    
    subgraph "Configuration"
        multiline["multiline: Bool<br/>Enable wrapping"]
        reverse["reverse: Bool<br/>Reverse order"]
        maxWidth["maxWidth: Int<br/>Width constraint"]
        maxHeight["maxHeight: Int<br/>Height constraint"]
    end
    
    Flow --> Horizontal
    Flow --> Vertical
    Flow --> Stack
    
    Horizontal -.-> multiline
    Horizontal -.-> maxWidth
    Vertical -.-> multiline
    Vertical -.-> maxHeight
    
    Horizontal -.-> reverse
    Vertical -.-> reverse
```

**Sources:** [h2d/Flow.hx:40-63](), [h2d/Flow.hx:463-494](), [h2d/Flow.hx:256-264]()

### Alignment Rules

`FlowAlign` enum [h2d/Flow.hx:6-35]() controls element positioning within the Flow:

| Align | Applicable To | Behavior |
|-------|--------------|----------|
| `Left` | `horizontalAlign` | Aligns to left edge |
| `Right` | `horizontalAlign` | Aligns to right edge |
| `Top` | `verticalAlign` | Aligns to top edge |
| `Bottom` | `verticalAlign` | Aligns to bottom edge |
| `Middle` | Both | Centers elements |

Alignment is set globally via `Flow.horizontalAlign` and `Flow.verticalAlign` [h2d/Flow.hx:236-245](), or per-element via `FlowProperties` [h2d/Flow.hx:126-137]().

**Sources:** [h2d/Flow.hx:6-35](), [h2d/Flow.hx:236-245](), [h2d/Flow.hx:126-137]()

### Overflow Handling

`FlowOverflow` enum [h2d/Flow.hx:68-89]() defines how Flow responds when children exceed size constraints:

```mermaid
graph LR
    Expand["Expand<br/>Grow to fit content"]
    Limit["Limit<br/>Clip reported bounds"]
    Hidden["Hidden<br/>Mask overflow content"]
    Scroll["Scroll<br/>Scrollable with controls"]
    
    Expand -->|"maxWidth/maxHeight<br/>ignored"| Content1["Content size determines<br/>Flow size"]
    Limit -->|"maxWidth/maxHeight<br/>enforced"| Content2["Content draws outside<br/>reported bounds"]
    Hidden -->|"maxWidth/maxHeight<br/>enforced + masking"| Content3["Content clipped<br/>via Mask"]
    Scroll -->|"maxWidth/maxHeight<br/>+ scroll controls"| Content4["scrollPosY property<br/>+ auto-generated scrollBar"]
```

**Sources:** [h2d/Flow.hx:68-89](), [h2d/Flow.hx:609-676]()

When `overflow` is set to `Scroll`, Flow automatically creates `scrollBar` and `scrollBarCursor` child Flows [h2d/Flow.hx:609-676](), and enables mouse wheel scrolling via `scrollWheelSpeed` [h2d/Flow.hx:516]().

**Sources:** [h2d/Flow.hx:609-676](), [h2d/Flow.hx:516]()

---

## FlowProperties System

Each child of a Flow has associated `FlowProperties` [h2d/Flow.hx:98-216]() retrieved via `Flow.getProperties(element)` [h2d/Flow.hx:553-556](). This allows per-element customization of layout behavior.

```mermaid
graph TB
    Flow["h2d.Flow"]
    Child1["h2d.Object<br/>(child 1)"]
    Child2["h2d.Object<br/>(child 2)"]
    Child3["h2d.Object<br/>(child 3)"]
    
    Props1["FlowProperties<br/>for child 1"]
    Props2["FlowProperties<br/>for child 2"]
    Props3["FlowProperties<br/>for child 3"]
    
    PropsArray["properties: Array&lt;FlowProperties&gt;"]
    
    Flow --> Child1
    Flow --> Child2
    Flow --> Child3
    
    Flow -.->|"getProperties(child)"| PropsArray
    PropsArray --> Props1
    PropsArray --> Props2
    PropsArray --> Props3
    
    Props1 -.->|"elt reference"| Child1
    Props2 -.->|"elt reference"| Child2
    Props3 -.->|"elt reference"| Child3
    
    subgraph "FlowProperties Fields"
        padding["paddingLeft/Right/Top/Bottom<br/>Extra spacing"]
        align["horizontalAlign/verticalAlign<br/>Override Flow alignment"]
        absolute["isAbsolute: Bool<br/>Remove from flow"]
        offset["offsetX/offsetY<br/>Visual displacement"]
        minSize["minWidth/minHeight<br/>Minimum size"]
        lineBreak["lineBreak: Bool<br/>Force new line/column"]
    end
    
    Props1 --> padding
    Props1 --> align
    Props1 --> absolute
    Props1 --> offset
    Props1 --> minSize
    Props1 --> lineBreak
```

**Sources:** [h2d/Flow.hx:98-216](), [h2d/Flow.hx:526](), [h2d/Flow.hx:553-556](), [h2d/Flow.hx:897-907]()

### Key FlowProperties Fields

**Padding** [h2d/Flow.hx:105-117](): Extra spacing around the element
- `paddingLeft`, `paddingRight`, `paddingTop`, `paddingBottom`
- Adds space without affecting element's reported size

**Alignment Overrides** [h2d/Flow.hx:126-137]():
- `horizontalAlign`: Overrides Flow's horizontal alignment for this element
- `verticalAlign`: Overrides Flow's vertical alignment for this element
- If `isAbsolute` is enabled, aligns within Flow boundaries instead

**Absolute Positioning** [h2d/Flow.hx:123]():
- `isAbsolute`: When `true`, element removed from automatic flow
- Element positioned relative to Flow origin
- Uses `horizontalAlign`/`verticalAlign` for placement within Flow bounds

**Visual Offsets** [h2d/Flow.hx:140-150]():
- `offsetX`, `offsetY`: Pixel offsets that don't affect layout
- Can cause overlapping with other elements

**Size Constraints** [h2d/Flow.hx:153-159]():
- `minWidth`, `minHeight`: Minimum occupied space
- Affects layout calculations

**Line Breaking** [h2d/Flow.hx:175-178]():
- `lineBreak`: Forces element to start on new row/column
- Works even when `multiline` is `false`

**Sources:** [h2d/Flow.hx:105-178]()

---

## Flow Sizing and Constraints

Flow manages three size concepts: inner size (content area), outer size (with padding/borders), and constraints.

### Size Properties

```mermaid
graph TB
    subgraph "Size Hierarchy"
        outerWidth["outerWidth<br/>Total Flow width"]
        innerWidth["innerWidth<br/>Content area width"]
        calculatedWidth["calculatedWidth (private)<br/>Computed during reflow"]
        
        outerWidth -->|"includes padding<br/>and borders"| Padding
        innerWidth -->|"excludes padding<br/>and borders"| Padding
        
        Padding["paddingLeft + paddingRight<br/>borderLeft + borderRight"]
    end
    
    subgraph "Constraints"
        minWidth["minWidth: Null&lt;Int&gt;<br/>Minimum size"]
        maxWidth["maxWidth: Null&lt;Int&gt;<br/>Maximum size"]
        constraintWidth["constraintWidth (private)<br/>Parent constraint"]
        realMaxWidth["realMaxWidth (private)<br/>Effective maximum"]
        
        minWidth -.-> realMaxWidth
        maxWidth -.-> realMaxWidth
        constraintWidth -.-> realMaxWidth
    end
    
    subgraph "Auto-sizing"
        fillWidth["fillWidth: Bool<br/>Expand to constraint"]
        fillHeight["fillHeight: Bool<br/>Expand to constraint"]
    end
```

**Sources:** [h2d/Flow.hx:435-457](), [h2d/Flow.hx:249-264](), [h2d/Flow.hx:498-503](), [h2d/Flow.hx:1018-1034]()

The `updateConstraint()` method [h2d/Flow.hx:1018-1034]() computes `realMaxWidth` and `realMaxHeight` by combining:
1. User-set `maxWidth`/`maxHeight`
2. Parent `constraintWidth`/`constraintHeight` (via `constraintSize()` [h2d/Flow.hx:822-827]())
3. `minWidth`/`minHeight` validation
4. `fillWidth`/`fillHeight` expansion

**Sources:** [h2d/Flow.hx:1018-1034](), [h2d/Flow.hx:822-827]()

### Padding and Spacing

Flow distinguishes between padding (internal) and spacing (between elements):

| Property | Scope | Effect |
|----------|-------|--------|
| `paddingLeft/Right/Top/Bottom` | Flow-level | Shrinks content area within Flow bounds |
| `horizontalSpacing` | Flow-level | Gap between horizontally adjacent elements |
| `verticalSpacing` | Flow-level | Gap between vertically adjacent elements |
| `FlowProperties.paddingX/Y` | Element-level | Extra space around specific element |

**Sources:** [h2d/Flow.hx:306-339](), [h2d/Flow.hx:105-117]()

The `addSpacing(v)` method [h2d/Flow.hx:854-872]() adds spacing by modifying the latest non-absolute element's padding, or Flow padding if no elements exist.

**Sources:** [h2d/Flow.hx:854-872]()

---

## Advanced Flow Features

### Background Tiles and Borders

Flow can render a background using `h2d.ScaleGrid` [h2d/Flow.hx:359]():

```mermaid
graph LR
    backgroundTile["backgroundTile: h2d.Tile<br/>Source tile"]
    background["background: h2d.ScaleGrid<br/>Rendered background"]
    
    borderLeft["borderLeft: Int"]
    borderRight["borderRight: Int"]
    borderTop["borderTop: Int"]
    borderBottom["borderBottom: Int"]
    
    backgroundTile -->|"buildBackground()"| background
    borderLeft --> background
    borderRight --> background
    borderTop --> background
    borderBottom --> background
    
    background -.->|"Auto-resized to<br/>calculatedWidth x calculatedHeight"| FlowSize["Flow size"]
```

**Sources:** [h2d/Flow.hx:359](), [h2d/Flow.hx:1100-1113](), [h2d/Flow.hx:372-429]()

When `backgroundTile` is set, `buildBackground()` [h2d/Flow.hx:1104-1113]() creates a `ScaleGrid` with specified border widths. The background is added as the first child and marked absolute [h2d/Flow.hx:1107]().

With `-D flow_border` compilation flag, border widths also affect padding calculations [h2d/Flow.hx:772-777]().

**Sources:** [h2d/Flow.hx:1104-1113](), [h2d/Flow.hx:772-777](), [h2d/Flow.hx:363-367]()

### Interactive Area

`enableInteractive` [h2d/Flow.hx:347]() creates an `h2d.Interactive` covering the entire Flow:

```mermaid
graph TB
    enableInteractive["enableInteractive = true"]
    interactive["interactive: h2d.Interactive<br/>Auto-sized to Flow bounds"]
    
    enableInteractive --> interactive
    interactive -.->|"Added as first child<br/>isAbsolute = true"| FlowChildren["Flow children"]
    interactive -.->|"onWheel handler<br/>for scrolling"| Scroll["overflow = Scroll support"]
```

**Sources:** [h2d/Flow.hx:347-352](), [h2d/Flow.hx:1068-1091](), [h2d/Flow.hx:1093-1098]()

The interactive is positioned after background but before other children [h2d/Flow.hx:897-900](), enabling click handling without interfering with child interactives.

**Sources:** [h2d/Flow.hx:897-900]()

### Reflow and Content Changes

Flow uses lazy reflow: changes set `needReflow = true` [h2d/Flow.hx:233](), actual layout happens in `sync()` [h2d/Flow.hx:975-984]() or when dimensions are queried [h2d/Flow.hx:760-768]().

```mermaid
graph LR
    Change["Property change<br/>(layout, padding, etc)"]
    needReflow["needReflow = true"]
    onContentChanged["onContentChanged()<br/>Notify parent"]
    
    sync["sync(ctx)<br/>Before rendering"]
    getSize["Size query<br/>(outerWidth, etc)"]
    
    reflow["reflow()<br/>Compute positions"]
    
    Change --> needReflow
    needReflow --> onContentChanged
    
    sync --> reflow
    getSize --> reflow
    
    reflow -->|"Clears needReflow"| Layout["Update child positions"]
```

**Sources:** [h2d/Flow.hx:233](), [h2d/Flow.hx:692-698](), [h2d/Flow.hx:975-984](), [h2d/Flow.hx:760-768]()

The `reflow()` method is defined at [h2d/Flow.hx:1441-1937]() and implements the complete layout algorithm.

**Sources:** [h2d/Flow.hx:1441-1937]()

---

## DomKit Integration

DomKit provides CSS-like styling for Heaps components via `h2d.domkit.BaseComponents` [h2d/domkit/BaseComponents.hx:1](). It defines component wrappers with properties mapped to CSS syntax.

### Component Hierarchy

```mermaid
graph TB
    ObjectComp["ObjectComp<br/>@:uiComp('object')<br/>Base for all 2D objects"]
    DrawableComp["DrawableComp<br/>@:uiComp('drawable')<br/>Extends ObjectComp"]
    FlowComp["FlowComp<br/>@:uiComp('flow')<br/>Extends ObjectComp"]
    
    TextComp["TextComp<br/>@:uiComp('text')<br/>Extends DrawableComp"]
    HtmlTextComp["HtmlTextComp<br/>@:uiComp('html-text')<br/>Extends TextComp"]
    BitmapComp["BitmapComp<br/>@:uiComp('bitmap')<br/>Extends DrawableComp"]
    ScaleGridComp["ScaleGridComp<br/>@:uiComp('scale-grid')<br/>Extends DrawableComp"]
    MaskComp["MaskComp<br/>@:uiComp('mask')<br/>Extends ObjectComp"]
    VideoComp["VideoComp<br/>@:uiComp('video')<br/>Extends DrawableComp"]
    
    ObjectComp --> DrawableComp
    ObjectComp --> FlowComp
    ObjectComp --> MaskComp
    
    DrawableComp --> TextComp
    DrawableComp --> BitmapComp
    DrawableComp --> ScaleGridComp
    DrawableComp --> VideoComp
    
    TextComp --> HtmlTextComp
```

**Sources:** [h2d/domkit/BaseComponents.hx:531-713](), [h2d/domkit/BaseComponents.hx:716-734](), [h2d/domkit/BaseComponents.hx:864-897](), [h2d/domkit/BaseComponents.hx:899-921](), [h2d/domkit/BaseComponents.hx:764-862](), [h2d/domkit/BaseComponents.hx:923-961](), [h2d/domkit/BaseComponents.hx:736-744](), [h2d/domkit/BaseComponents.hx:746-762](), [h2d/domkit/BaseComponents.hx:963-1081]()

### ObjectComp Properties

`ObjectComp` [h2d/domkit/BaseComponents.hx:531-713]() provides common properties for all components:

| Property Group | Properties | Backed By |
|----------------|------------|-----------|
| Transform | `x`, `y`, `rotation`, `scaleX`, `scaleY` | `h2d.Object` fields |
| Appearance | `alpha`, `visible`, `blend` | `h2d.Object` fields |
| Effects | `filter`, `filterSmooth` | `h2d.Object.filter` |
| Flow Properties | `margin*`, `align`, `position`, `offset*` | `FlowProperties` via `getFlowProps()` |
| Size Constraints | `minWidth`, `minHeight`, `autoSize*` | `FlowProperties` |

**Sources:** [h2d/domkit/BaseComponents.hx:534-564](), [h2d/domkit/BaseComponents.hx:597-706]()

Flow-related properties use `getFlowProps()` helper [h2d/domkit/BaseComponents.hx:597-600]() to access the element's `FlowProperties` from its parent Flow.

**Sources:** [h2d/domkit/BaseComponents.hx:597-600]()

### FlowComp Properties

`FlowComp` [h2d/domkit/BaseComponents.hx:963-1081]() exposes Flow-specific properties:

```mermaid
graph TB
    subgraph "Layout Properties"
        layout["layout: FlowLayout"]
        vertical["vertical: Bool"]
        horizontal["horizontal: Bool"]
        stack["stack: Bool"]
        multiline["multiline: Bool"]
        reverse["reverse: Bool"]
    end
    
    subgraph "Size Properties"
        width["width: Null&lt;Int&gt;"]
        height["height: Null&lt;Int&gt;"]
        maxWidth["maxWidth: Null&lt;Int&gt;"]
        maxHeight["maxHeight: Null&lt;Int&gt;"]
        fillWidth["fillWidth: Bool"]
        fillHeight["fillHeight: Bool"]
    end
    
    subgraph "Spacing Properties"
        padding["padding: {left,right,top,bottom}"]
        paddingLeft["paddingLeft/Right/Top/Bottom"]
        hspacing["hspacing: Int"]
        vspacing["vspacing: Int"]
        spacing["spacing: {x, y}"]
    end
    
    subgraph "Background Properties"
        background["background: FlowBg"]
        backgroundTile["backgroundTile: Tile"]
        backgroundTilePos["backgroundTilePos"]
    end
    
    subgraph "Behavior Properties"
        overflow["overflow: FlowOverflow"]
        scrollWheelSpeed["scrollWheelSpeed: Float"]
        contentAlign["contentAlign: {h, v}"]
        cursor["cursor: hxd.Cursor"]
        inlineBlock["inlineBlock: Bool"]
    end
```

**Sources:** [h2d/domkit/BaseComponents.hx:966-1005](), [h2d/domkit/BaseComponents.hx:1007-1081]()

### CSS Parsing

`CustomParser` [h2d/domkit/BaseComponents.hx:7-528]() extends DomKit's `ValueParser` to handle Heaps-specific types:

| Parser Method | CSS Type | Heaps Type |
|---------------|----------|------------|
| `parseTile()` | `tile(url)`, color values | `h2d.Tile` |
| `parseFont()` | Path with SDF options | `h2d.Font` |
| `parseFlowBackground()` | Tile + borders | `FlowBg` typedef |
| `parseHAlign()` / `parseVAlign()` | `left\|right\|middle` etc | `h2d.Flow.FlowAlign` |
| `parseFilter()` | `blur()`, `glow()`, etc | `h2d.filter.Filter` |
| `parseColorAdjust()` | `hue-rotate()`, `saturate()` | `h3d.Matrix.ColorAdjust` |

**Sources:** [h2d/domkit/BaseComponents.hx:93-127](), [h2d/domkit/BaseComponents.hx:189-263](), [h2d/domkit/BaseComponents.hx:295-313](), [h2d/domkit/BaseComponents.hx:138-186](), [h2d/domkit/BaseComponents.hx:326-408](), [h2d/domkit/BaseComponents.hx:437-469]()

The `FlowBg` typedef [h2d/domkit/BaseComponents.hx:5]() encapsulates background tile and border configuration:

```haxe
typedef FlowBg = { 
    tile : h2d.Tile, 
    borderL : Int, 
    borderT : Int, 
    borderR : Int, 
    borderB : Int, 
    ?color : Int 
}
```

**Sources:** [h2d/domkit/BaseComponents.hx:5]()

---

## Flow Usage Patterns

### Basic Flow Creation

```haxe
var flow = new h2d.Flow(parent);
flow.layout = Horizontal;
flow.horizontalSpacing = 10;
flow.padding = 20;

var bitmap = new h2d.Bitmap(tile, flow);
var text = new h2d.Text(font, flow);
```

**Sources:** [h2d/Flow.hx:544-546](), [h2d/Flow.hx:463](), [h2d/Flow.hx:334](), [h2d/Flow.hx:293]()

### Per-Element Customization

```haxe
var props = flow.getProperties(bitmap);
props.paddingRight = 15;
props.verticalAlign = Middle;
props.isAbsolute = false;
```

**Sources:** [h2d/Flow.hx:553-556](), [h2d/Flow.hx:105-117](), [h2d/Flow.hx:130-137](), [h2d/Flow.hx:123]()

### Scrollable Flow

```haxe
flow.overflow = Scroll;
flow.maxHeight = 200;
flow.scrollWheelSpeed = 30;
flow.scrollPosY = 0; // Programmatic scrolling
```

**Sources:** [h2d/Flow.hx:279](), [h2d/Flow.hx:264](), [h2d/Flow.hx:516](), [h2d/Flow.hx:520]()

### Debug Visualization

```haxe
flow.debug = true; // Shows red Flow box, green content area, blue element boxes
```

**Sources:** [h2d/Flow.hx:482](), [h2d/Flow.hx:588-600](), [h2d/Flow.hx:1938-2000]()

---

# Page: Text Rendering

# Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h2d/Console.hx
- h2d/Font.hx
- h2d/HtmlText.hx
- h2d/Slider.hx
- h2d/Text.hx
- h2d/TextInput.hx
- h3d/shader/SignedDistanceField.hx
- hxd/Pad.hx
- hxd/res/BitmapFont.hx
- hxd/res/DynamicText.hx
- hxd/res/Embed.hx
- hxd/res/Font.hx
- hxd/res/FontBuilder.hx
- hxd/res/TiledMap.hx
- samples/Flows.hx
- samples/HtmlText.hx
- samples/Input.hx
- samples/Pad.hx
- samples/Text.hx

</details>



This page documents the text rendering system in Heaps.io, covering text layout, font management, and interactive text components. Text rendering is part of the 2D framework and provides both simple text display and complex HTML-formatted text with images and hyperlinks.

For general 2D scene management, see [Scene and Rendering](#4.1). For layout integration, see [UI Components](#4.3).

## Overview

The text rendering system consists of several core components:

- `h2d.Text`: Basic text renderer with word-wrap and alignment [[h2d/Text.hx:60-60]]().
- `h2d.HtmlText`: HTML-formatted text with inline images and custom tags [[h2d/HtmlText.hx:46-46]]().
- `h2d.TextInput`: Interactive text editing with selection and history [[h2d/TextInput.hx:11-11]]().
- `h2d.Font`: Font data structure with glyph metrics and kerning [[h2d/Font.hx:155-155]]().
- `h2d.Console`: Debug console using text rendering [[h2d/Console.hx:67-67]]().

All text rendering uses `h2d.TileGroup` to batch glyph quads efficiently for GPU rendering [[h2d/Text.hx:115-115]]().

Sources: [h2d/Text.hx:60-115](), [h2d/HtmlText.hx:46-46](), [h2d/TextInput.hx:11-11](), [h2d/Font.hx:155-155](), [h2d/Console.hx:67-67]()

## Class Hierarchy

Title: Text System Entity Relationships
```mermaid
graph TB
    ["h2d.Drawable"] -- "Inherits" --> ["h2d.Text"]
    ["h2d.Text"] -- "Inherits" --> ["h2d.HtmlText"]
    ["h2d.Text"] -- "Inherits" --> ["h2d.TextInput"]
    ["h2d.Console"] -- "Uses" --> ["h2d.HtmlText"]
    ["h2d.Console"] -- "Uses" --> ["h2d.TextInput"]
    
    ["h2d.Text"] -- "Has a" --> ["h2d.Font"]
    ["h2d.Text"] -- "Has a" --> ["h2d.TileGroup"]
    ["h2d.Font"] -- "Contains" --> ["h2d.FontChar"]
    ["h2d.FontChar"] -- "Has a" --> ["h2d.Kerning"]
```
Sources: [h2d/Text.hx:60-60](), [h2d/HtmlText.hx:46-46](), [h2d/TextInput.hx:11-11](), [h2d/Console.hx:78-80](), [h2d/Font.hx:34-34](), [h2d/Font.hx:6-6]()

## h2d.Text - Basic Text Rendering

### Core Properties

The `h2d.Text` class provides fundamental text rendering capabilities:

| Property | Type | Purpose |
|----------|------|---------|
| `font` | `Font` | The font used to render text [[h2d/Text.hx:64-64]](). |
| `text` | `String` | Current rendered text [[h2d/Text.hx:68-68]](). |
| `textColor` | `Int` | Text RGB color [[h2d/Text.hx:72-72]](). |
| `maxWidth` | `Null<Float>` | Limits line width and causes word-wrap [[h2d/Text.hx:79-79]](). |
| `textAlign` | `Align` | Dictates how text lines are positioned [[h2d/Text.hx:101-101]](). |
| `letterSpacing` | `Float` | Extra letter spacing in pixels [[h2d/Text.hx:105-105]](). |
| `lineSpacing` | `Float` | Extra line spacing in pixels [[h2d/Text.hx:109-109]](). |
| `dropShadow` | `Object` | Drop shadow configuration [[h2d/Text.hx:84-84]](). |

Sources: [h2d/Text.hx:64-109]()

### Alignment Modes

Text alignment is controlled by the `h2d.Align` enum [[h2d/Text.hx:6-53]]():

- **`Left`**: Aligns text to the left edge [[h2d/Text.hx:10-10]]().
- **`Right`**: Aligns text to the right edge or `maxWidth` [[h2d/Text.hx:20-20]]().
- **`Center`**: Centers the text alignment [[h2d/Text.hx:30-30]]().
- **`MultilineRight`**: Aligns to the right edge of the longest line width [[h2d/Text.hx:41-41]]().
- **`MultilineCenter`**: Centers with respect to the longest line width [[h2d/Text.hx:52-52]]().

Sources: [h2d/Text.hx:6-53]()

### Text Layout and Rebuild Pipeline

Title: Text Sync and Rebuild Flow
```mermaid
graph TD
    ["h2d.Text.sync()"] --> ["h2d.Text.checkText()"]
    ["h2d.Text.checkText()"] -- "If text changed" --> ["h2d.Text.needsRebuild = true"]
    ["h2d.Text.sync()"] -- "If needsRebuild" --> ["h2d.Text.initGlyphs()"]
    ["h2d.Text.initGlyphs()"] --> ["h2d.Text.splitRawText()"]
    ["h2d.Text.splitRawText()"] -- "Handles Word-Wrap" --> ["h2d.Text.initGlyphs()"]
    ["h2d.Text.initGlyphs()"] --> ["h2d.TileGroup.add()"]
    ["h2d.TileGroup.add()"] -- "Batches Glyphs" --> ["h2d.Text.draw()"]
```
Sources: [h2d/Text.hx:236-240](), [h2d/Text.hx:227-234](), [h2d/Text.hx:320-386]()

### SDF Font Support

For `FontType.SignedDistanceField` fonts, `Text` utilizes the `h3d.shader.SignedDistanceField` shader [[h2d/Text.hx:167-171]](). This allows for scalable, smooth fonts. The system automatically enables linear sampling (`smooth = true`) [[h2d/Text.hx:173-173]]().

Sources: [h2d/Text.hx:167-173](), [h2d/Font.hx:132-134]()

## h2d.Font - Font Management

### Font Structure

The `h2d.Font` class stores font metrics and glyph data:

- `glyphs`: A map of character codes to `FontChar` descriptors [[h2d/Font.hx:198-198]]().
- `lineHeight`: Vertical offset for each new line [[h2d/Font.hx:173-173]]().
- `baseLine`: The base on which characters sit [[h2d/Font.hx:169-169]]().
- `type`: `BitmapFont`, `SignedDistanceField`, or `FontGroup` [[h2d/Font.hx:186-186]]().

Sources: [h2d/Font.hx:169-198]()

### Kerning

Kerning information is stored as a linked list of `h2d.Kerning` objects attached to a `FontChar` [[h2d/Font.hx:6-18]](). Kerning offsets are retrieved using `FontChar.getKerningOffset(prevChar)` during the glyph layout process [[h2d/Font.hx:75-83]]().

Sources: [h2d/Font.hx:6-18](), [h2d/Font.hx:75-83]()

## h2d.HtmlText - HTML Rendering

`HtmlText` supports basic HTML tags for styling and layout:

- `<font face="..." color="...">`: Changes active font or color [[h2d/HtmlText.hx:274-275]]().
- `<img src="...">`: Inserts an inline image via `loadImage` callback [[h2d/HtmlText.hx:277-277]]().
- `<b>`, `<i>`: Bold and Italic styling [[h2d/HtmlText.hx:264-267]]().
- `<a>`: Hyperlinks that trigger `onHyperlink` [[h2d/HtmlText.hx:285-285]]().

### Line Height Modes

`HtmlText` offers three calculation modes [[h2d/HtmlText.hx:8-21]]():
- `Accurate`: Lines adjust height based on contents [[h2d/HtmlText.hx:12-12]]().
- `TextOnly`: `<img>` tags do not affect line height [[h2d/HtmlText.hx:16-16]]().
- `Constant`: Line heights remain constant based on the base font [[h2d/HtmlText.hx:20-20]]().

Sources: [h2d/HtmlText.hx:8-21](), [h2d/HtmlText.hx:261-287]()

## h2d.TextInput - Interactive Text Editing

`TextInput` provides a skinnable text input handler with support for:
- Selection: `selectionRange` and `selectionTile` [[h2d/TextInput.hx:43-43]](), [[h2d/TextInput.hx:26-26]]().
- Cursor: `cursorIndex`, `cursorTile`, and `cursorBlinkTime` [[h2d/TextInput.hx:17-30]]().
- History: Undo and redo via `Ctrl+Z` and `Ctrl+Y` [[h2d/TextInput.hx:74-75]]().
- Navigation: Keyboard arrow keys and word-skipping via `Ctrl` [[h2d/TextInput.hx:192-217]]().

It uses an `h2d.Interactive` object internally to handle focus and events [[h2d/TextInput.hx:66-172]]().

Sources: [h2d/TextInput.hx:11-172]()

## h2d.Console - Debug Console

The `Console` system provides a simple debug integration [[h2d/Console.hx:67-67]]():
- **Logging**: `Console.log(text, color)` adds messages to the console log [[h2d/Console.hx:60-60]]().
- **Commands**: Add custom commands using `addCommand` or the macro `add` [[h2d/Console.hx:153-183]]().
- **Auto-complete**: Provides hints and completion via `Tab` or `Enter` [[h2d/Console.hx:95-97]]().

Title: Console Command Processing
```mermaid
graph LR
    ["h2d.Console.handleKey()"] -- "Enter Pressed" --> ["h2d.Console.handleCommand()"]
    ["h2d.Console.handleCommand()"] -- "Parses" --> ["h2d.Console.ConsoleArg"]
    ["h2d.Console.handleCommand()"] -- "Calls" --> ["Command Callback"]
    ["h2d.Console.log()"] -- "Updates" --> ["h2d.HtmlText"]
```
Sources: [h2d/Console.hx:123-123](), [h2d/Console.hx:221-223](), [h2d/Console.hx:8-33](), [h2d/Console.hx:106-106]()

## Font Loading and Building

### Resource Loading
- `hxd.res.BitmapFont`: Loads `.fnt` files and parses them into `h2d.Font` [[hxd/res/BitmapFont.hx:20-25]]().
- `toSdfFont`: Loads a font as a Signed Distance Field font [[hxd/res/BitmapFont.hx:38-55]]().

### Runtime Font Building
On supported platforms (like JS/Canvas), `hxd.res.FontBuilder` can create a Bitmap font from a vector font at runtime [[hxd/res/FontBuilder.hx:10-16]](). This is used by `hxd.res.Font.build()` [[hxd/res/Font.hx:10-18]]().

Sources: [hxd/res/BitmapFont.hx:20-55](), [hxd/res/FontBuilder.hx:10-16](), [hxd/res/Font.hx:10-18]()

---

# Page: Interactive Elements

# Interactive Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h2d/Interactive.hx
- h2d/Layers.hx
- h2d/Mask.hx
- h2d/col/Bounds.hx
- h2d/col/IBounds.hx
- h2d/col/IPoint.hx
- h2d/col/IPolygon.hx
- h2d/col/IPolygons.hx
- h2d/col/Line.hx
- h2d/col/PixelsCollider.hx
- h2d/col/Point.hx
- h2d/col/Polygon.hx
- h2d/col/Polygons.hx
- h2d/col/Ray.hx
- h2d/col/RoundRect.hx
- h2d/col/Segment.hx
- h2d/col/Segments.hx
- h2d/col/Triangle.hx
- h2d/impl/PointApi.hx
- h3d/col/IPoint.hx
- h3d/col/Point.hx
- h3d/scene/Interactive.hx
- hxd/Event.hx
- hxd/SceneEvents.hx
- hxd/impl/Properties.hx
- samples/Interactive2D.hx

</details>



This document covers the 2D event handling system, focusing on `h2d.Interactive` objects, event raycasting, coordinate transformation, and event propagation through the scene hierarchy. It also details the integration between `h2d.Scene` and the cross-platform `hxd.SceneEvents` manager.

---

## System Architecture

The interactive system connects user input events to 2D scene objects through coordinate transformation, raycasting, and hierarchical event dispatch.

### Core Components

**Class: `h2d.Interactive`**

`h2d.Interactive` extends `h2d.Object` and implements `hxd.SceneEvents.Interactive`. It represents any 2D object that can receive input events. Each Interactive has:
- `width` and `height` for rectangular or elliptic collision bounds [h2d/Interactive.hx:19-23]().
- Optional `shape` (`h2d.col.Collider`) for arbitrary collision geometry [h2d/Interactive.hx:68]().
- Event handlers for mouse, touch, and keyboard events [h2d/Interactive.hx:168-213]().

**Class: `hxd.SceneEvents`**

The platform-agnostic manager that routes window events to active scenes. It handles focus, hover states (`overList`), and cursor updates [hxd/SceneEvents.hx:18-28]().

### Code Entity Relationship

```mermaid
graph TB
    subgraph "hxd.SceneEvents (Manager)"
        SE_Window["window: hxd.Window"]
        SE_Scenes["scenes: Array&lt;InteractiveScene&gt;"]
        SE_Focus["currentFocus: Interactive"]
        SE_Over["overList: Array&lt;Interactive&gt;"]
    end
    
    subgraph "h2d.Scene (Implementation)"
        S_Interactive["interactive: Array&lt;Interactive&gt;"]
        S_Cam["interactiveCamera: h2d.Camera"]
    end
    
    subgraph "h2d.Interactive (Target)"
        I_Shape["shape: h2d.col.Collider"]
        I_Handler["handleEvent(e: hxd.Event)"]
    end

    SE_Window -- "onEvent" --> SE_Scenes
    SE_Scenes -- "handleEvent()" --> S_Interactive
    S_Interactive -- "contains?" --> I_Shape
    S_Interactive -- "dispatch" --> I_Handler
```
Sources: [hxd/SceneEvents.hx:18-28](), [h2d/Interactive.hx:14-15](), [h2d/Interactive.hx:148-167]()

---

## Interactive Registration and Sorting

### Registration System

The `h2d.Scene` maintains a sorted array of Interactive objects. When an Interactive is added to the scene graph (`onAdd`), it registers itself with the scene [h2d/Interactive.hx:92-96]().

**Method: `Scene.addEventTarget(i: Interactive)`**

Interactives are inserted into the `interactive` list based on their position in the scene graph hierarchy. The sorting ensures that:
1. Objects rendered on top (higher layers or later siblings) receive events first.
2. Children are tested before their parents.
3. Siblings are ordered by their index in the parent's children array.

### Hierarchy-Based Sorting Logic

The algorithm determines insertion order by finding the common parent of two interactives and comparing their child indices at that level. This ensures that the event dispatch order matches the visual stack.

Sources: [h2d/Interactive.hx:92-96](), [h2d/Interactive.hx:119-125]()

---

## Coordinate Transformation

Events arrive in screen-space coordinates (window pixels). The system must transform these into local space for each interactive element.

### Transformation Pipeline

```mermaid
graph LR
    Window["hxd.Event (relX/relY)<br/>Screen Space"]
    SceneSpace["Scene Space<br/>Camera Transform"]
    LocalSpace["Interactive Space<br/>Inverse Matrix"]

    Window -->|"Scene.screenToViewport()"| SceneSpace
    SceneSpace -->|"Interactive.eventToLocal()"| LocalSpace
```

**Method: `Interactive.eventToLocal(e: hxd.Event)`** [h2d/Interactive.hx:229-236]()

This method converts a scene event to the Interactive's local space using the inverse of its transformation matrix:
```haxe
var dx = e.relX - i.absX;
var dy = e.relY - i.absY;
e.relX = ( dx * i.matD - dy * i.matC) * i.invDet;
e.relY = ( dy * i.matA - dx * i.matB) * i.invDet;
```
The `invDet` (inverse determinant) is pre-calculated during `calcAbsPos` to optimize this transformation [h2d/Interactive.hx:216-220]().

Sources: [h2d/Interactive.hx:216-220](), [h2d/Interactive.hx:229-236]()

---

## Event Raycasting and Hit Testing

Raycasting determines which Interactive is under the mouse/touch point.

### Hit Test Logic

When `handleEvent` is called on an `Interactive`, it performs several checks:

1. **Masked Bounds Check**: If the interactive is inside an `h2d.Mask`, it checks if the event point is within the visible `maskedBounds` [h2d/Interactive.hx:149-156]().
2. **Shape Check**:
    - If `shape` is set, it uses `shape.contains(point)` [h2d/Interactive.hx:148]().
    - If `isEllipse` is true, it performs an elliptic distance check [h2d/Interactive.hx:157-165]().
    - Otherwise, it defaults to a rectangular check using `width` and `height`.

### Collider Types

Heaps provides various colliders in `h2d.col`:
- **`h2d.col.Bounds`**: Standard axis-aligned bounding box [h2d/col/Bounds.hx:10]().
- **`h2d.col.Polygon`**: Arbitrary polygonal shape [h2d/col/Polygon.hx:9]().
- **`h2d.col.Circle`**: Radial collision.

Sources: [h2d/Interactive.hx:148-167](), [h2d/col/Polygon.hx:230-253](), [h2d/col/Bounds.hx:73-75]()

---

## Event Propagation and Dispatch

`hxd.SceneEvents` manages the lifecycle of events across multiple scenes.

### SceneEvents Dispatch Cycle

**Method: `SceneEvents.emitEvent(event: hxd.Event)`** [hxd/SceneEvents.hx:142-165]()

1. **Focus Routing**: If the event is a keyboard or wheel event, it is first sent to the `currentFocus` [hxd/SceneEvents.hx:153-163]().
2. **Scene Iteration**: The manager iterates through registered `scenes`.
3. **Interactive Dispatch**: Each scene's `handleEvent` returns the topmost interactive at that coordinate.
4. **Propagation**:
    - If `event.propagate` is true, the system continues to the next interactive below the current one [hxd/SceneEvents.hx:235-242]().
    - Interactives can control this via `propagateEvents` [h2d/Interactive.hx:40]().

### Event Kinds and Callbacks

The `handleEvent` method in `Interactive` maps `hxd.EventKind` to dynamic callbacks:

| Event Kind | Callback | Description |
|------------|----------|-------------|
| `EPush` | `onPush` | Primary/Secondary button pressed [h2d/Interactive.hx:171-176](). |
| `ERelease` | `onRelease` / `onClick` | Button released; triggers `onClick` if on same target [h2d/Interactive.hx:177-186](). |
| `EOver` / `EOut` | `onOver` / `onOut` | Mouse enters or leaves the hitbox [h2d/Interactive.hx:194-197](). |
| `EWheel` | `onWheel` | Mouse wheel scrolled; propagates by default [h2d/Interactive.hx:198-200](). |
| `EFocus` | `onFocus` | Element receives focus [h2d/Interactive.hx:203-204](). |

Sources: [hxd/SceneEvents.hx:142-245](), [h2d/Interactive.hx:168-213]()

---

## Integration with hxd.SceneEvents

`hxd.SceneEvents` acts as the bridge between the OS window and the Heaps scene graph.

### Cursor Management

Interactives define a `cursor` property [h2d/Interactive.hx:27](). When an interactive is hovered (`EOver`), `SceneEvents` calls `updateCursor` to change the system mouse pointer [h2d/Interactive.hx:222-227]().

### Focus and Blur

- **`focus(i: Interactive)`**: Sets the current keyboard focus. Sends `EFocus` to the target [hxd/SceneEvents.hx:105-120]().
- **`blur()`**: Removes focus. Sends `EFocusLost` to the current target [hxd/SceneEvents.hx:122-129]().
- **Visibility Check**: `SceneEvents` periodically checks if the focused element is still visible using `InteractiveScene.isInteractiveVisible`. If not, it automatically blurs the element [hxd/SceneEvents.hx:131-140]().

### Hover State (`overList`)

`SceneEvents` maintains an `overList` of all interactives currently under the cursor. This is used to dispatch `EOut` events when the mouse moves or an object is removed from the scene [hxd/SceneEvents.hx:23-27](), [hxd/SceneEvents.hx:74-90]().

Sources: [hxd/SceneEvents.hx:105-140](), [h2d/Interactive.hx:222-227]()

---

# Page: 3D Framework

# 3D Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/GPUCounter.hx
- h3d/impl/InstanceBuffer.hx
- h3d/impl/NullDriver.hx
- h3d/mat/PbrMaterialSetup.hx
- h3d/prim/Instanced.hx
- h3d/prim/MeshPrimitive.hx
- h3d/scene/GPUMeshBatch.hx
- h3d/scene/Mesh.hx
- h3d/scene/MeshBatch.hx
- h3d/scene/MultiMaterial.hx
- h3d/scene/Object.hx
- h3d/scene/RenderContext.hx
- h3d/scene/Scene.hx
- h3d/scene/Skin.hx
- h3d/scene/pbr/Environment.hx
- h3d/scene/pbr/Renderer.hx
- h3d/shader/InstanceIndirect.hx
- h3d/shader/pbr/AlphaMask.hx
- h3d/shader/pbr/CubeLod.hx
- h3d/shader/pbr/Lighting.hx

</details>



## Purpose and Scope

The 3D Framework provides the complete scene graph, rendering pipeline, and object management system for displaying 3D content. This document covers the overall architecture and how the major systems interact. For detailed information on specific subsystems, see:

- Scene and camera management: [Scene Management](#5.1)
- Object hierarchy and transforms: [Object Hierarchy](#5.2)
- Skeletal animation system: [Skeletal Animation](#5.3)
- Physically-based rendering: [PBR Rendering](#5.4)
- GPU-driven instancing: [Instanced Rendering](#5.5)

## Core Architecture

The 3D framework is built on a hierarchical scene graph where all 3D objects inherit from `h3d.scene.Object` and are organized under an `h3d.scene.Scene` root. The rendering pipeline transforms this scene graph into GPU draw calls through a multi-pass system.

### Scene Graph Structure

```mermaid
graph TB
    Scene["h3d.scene.Scene<br/>Root Container"]
    Camera["h3d.Camera<br/>View Projection"]
    Renderer["h3d.scene.Renderer<br/>Render Strategy"]
    LightSystem["h3d.scene.LightSystem<br/>Light Management"]
    
    Scene --> Camera
    Scene --> Renderer
    Scene --> LightSystem
    
    Object["h3d.scene.Object<br/>Transform Node"]
    Mesh["h3d.scene.Mesh<br/>Renderable Geometry"]
    MultiMaterial["h3d.scene.MultiMaterial<br/>Multi-Pass Mesh"]
    Skin["h3d.scene.Skin<br/>Skeletal Mesh"]
    MeshBatch["h3d.scene.MeshBatch<br/>Instanced Rendering"]
    
    Scene --> Object
    Object --> Mesh
    Mesh --> MultiMaterial
    MultiMaterial --> Skin
    Mesh --> MeshBatch
    
    Primitive["h3d.prim.Primitive<br/>Vertex/Index Data"]
    Material["h3d.mat.Material<br/>Shader/Texture Data"]
    
    Mesh --> Primitive
    Mesh --> Material
    
    style Scene fill:#f9f9f9
    style Mesh fill:#f9f9f9
    style Renderer fill:#f9f9f9
```

**Sources:** [h3d/scene/Scene.hx:6-21](), [h3d/scene/Object.hx:66-72](), [h3d/scene/Mesh.hx:7-17](), [h3d/scene/MultiMaterial.hx:3-5](), [h3d/scene/Skin.hx:6-18]()

### Component Responsibilities

| Component | Primary Responsibility | Key File |
|-----------|----------------------|----------|
| `Scene` | Root container, event handling, frame orchestration | [h3d/scene/Scene.hx:6-12]() |
| `Object` | Transform hierarchy, visibility, culling flags | [h3d/scene/Object.hx:66-165]() |
| `Mesh` | Geometry rendering, material binding, LOD selection | [h3d/scene/Mesh.hx:7-37]() |
| `RenderContext` | Rendering state, shader globals, pass management | [h3d/scene/RenderContext.hx:24-80]() |
| `Renderer` | Multi-pass rendering strategy (e.g., PBR) | [h3d/scene/pbr/Renderer.hx:69-105]() |

**Sources:** [h3d/scene/Scene.hx:6-21](), [h3d/scene/Object.hx:66-165](), [h3d/scene/Mesh.hx:7-37](), [h3d/scene/RenderContext.hx:24-80](), [h3d/scene/pbr/Renderer.hx:69-105]()

## Object Hierarchy System

The `Object` class provides the foundation for all 3D scene elements. Every object maintains a transform (position, rotation, scale) relative to its parent and can contain child objects.

### Transform and Position Management

```mermaid
graph LR
    LocalTransform["Local Transform<br/>x, y, z<br/>scaleX, scaleY, scaleZ<br/>qRot"]
    ParentTransform["parent.absPos"]
    
    LocalTransform --> SyncPos["syncPos()"]
    ParentTransform --> SyncPos
    
    SyncPos --> AbsPos["absPos<br/>Absolute World Matrix"]
    
    style AbsPos fill:#f9f9f9
```

**Sources:** [h3d/scene/Object.hx:180-211]()

### Object Flags System

Objects maintain state through a compact flags system defined in `ObjectFlags`:

| Flag | Purpose | Usage |
|------|---------|-------|
| `FVisible` | Visibility toggle | Rendering and event handling |
| `FCulled` | Frustum culling result | Performance optimization |
| `FPosChanged` | Transform invalidation | Absolute position recalculation |
| `FAlwaysSyncAnimation` | Force animation updates | When object not visible |
| `FInheritCulled` | Propagate culling | To child objects |
| `FFixedPosition` | Static object optimization | Skip sync for static objects |
| `FIgnoreBounds` | Bounds calculation | Exclude from getBounds() |

**Sources:** [h3d/scene/Object.hx:3-59]()

## Rendering Pipeline

The rendering pipeline transforms the scene graph into GPU commands through multiple stages: synchronization, emission, pass organization, and rendering.

### Frame Rendering Flow

```mermaid
graph TB
    Start["Scene.render()"]
    
    Start --> SyncStart["ctx.start()<br/>Initialize frame state"]
    
    SyncStart --> Emit["emit(ctx)<br/>Generate PassObjects"]
    
    Emit --> RendererProcess["renderer.process()"]
    
    RendererProcess --> DrawCalls["GPU Draw Calls"]
    
    subgraph "Emit Phase"
        Emit
    end
    
    subgraph "Render Phase"
        RendererProcess
        DrawCalls
    end
    
    style SyncStart fill:#f9f9f9
    style RendererProcess fill:#f9f9f9
```

**Sources:** [h3d/scene/Scene.hx:64-67](), [h3d/scene/RenderContext.hx:147-164](), [h3d/scene/Mesh.hx:108-113]()

### Pass Object System

During the emit phase, objects generate `PassObject` instances that link geometry to material passes:

```mermaid
graph LR
    Object["Object"] --> Emit["emit(ctx)"]
    Material["Material"] --> EmitPass["ctx.emitPass(pass, obj)"]
    
    Emit --> EmitPass
    
    EmitPass --> PassObject["PassObject<br/>{ pass, obj, index }"]
    
    PassObject --> Renderer["Renderer.process()"]
    
    style PassObject fill:#f9f9f9
```

**Sources:** [h3d/scene/Mesh.hx:108-113](), [h3d/scene/RenderContext.hx:179-194]()

## RenderContext and State Management

`RenderContext` manages per-frame rendering state, shader globals, and GPU resource binding. It maintains shared state across all rendering operations.

### Global Shader Variables

The context exposes shader globals through the `@global` macro system:

| Global Variable | Type | Purpose |
|-----------------|------|---------|
| `camera.view` | `h3d.Matrix` | View matrix |
| `camera.proj` | `h3d.Matrix` | Projection matrix |
| `camera.viewProj` | `h3d.Matrix` | Combined view-projection |
| `camera.position` | `h3d.Vector` | Camera world position |
| `global.modelView` | `h3d.Matrix` | Object transform |
| `global.time` | `Float` | Elapsed time |
| `global.frame` | `Int` | Frame counter |

**Sources:** [h3d/scene/RenderContext.hx:50-70]()

## Material and Shader System

Materials define the visual appearance of objects by combining textures and shaders.

### Material Structure

A `Material` contains one or more `Pass` objects, each representing a rendering pass (e.g., opaque, alpha, shadow):

```mermaid
graph TB
    Material["h3d.mat.Material"]
    
    Material --> MainPass["mainPass<br/>Primary rendering"]
    
    MainPass --> PassShaders["Shader List"]
    
    style Material fill:#f9f9f9
```

**Sources:** [h3d/scene/Mesh.hx:17](), [h3d/scene/RenderContext.hx:138-145]()

## Mesh Specializations

The framework provides specialized mesh classes for different rendering scenarios:

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `Mesh` | Single primitive with one material | Base rendering, LOD support |
| `MultiMaterial` | Multiple materials per mesh | Material per submesh |
| `Skin` | Skeletal animation | Joint hierarchy, bone matrices |
| `MeshBatch` | CPU-side instancing | Batch many instances, shared shaders |
| `GPUMeshBatch` | GPU-side instancing | GPU culling, GPU LOD selection |

**Sources:** [h3d/scene/Mesh.hx:7-17](), [h3d/scene/MultiMaterial.hx:3-9](), [h3d/scene/Skin.hx:6-18](), [h3d/scene/MeshBatch.hx:20-83](), [h3d/scene/GPUMeshBatch.hx:5-43]()

## Instanced Rendering System

For rendering many identical objects efficiently, the framework provides `MeshBatch` and `GPUMeshBatch` classes.

### MeshBatch Architecture

`MeshBatch` batches multiple instances into a single draw call:

```mermaid
graph TB
    Begin["begin()"]
    
    EmitLoop["Loop: emitInstance()"]
    
    EmitLoop --> MoreInstances{More?}
    MoreInstances -->|No| Flush["flush()"]
    
    Flush --> BatchDraw["Single instanced draw call"]
    
    style BatchDraw fill:#f9f9f9
```

**Sources:** [h3d/scene/MeshBatch.hx:156-186](), [h3d/prim/Instanced.hx:71-83]()

## Skeletal Animation System

The `Skin` class implements skeletal animation by transforming vertices using weighted bone matrices.

### Joint Hierarchy and Skinning

```mermaid
graph TB
    Skin["h3d.scene.Skin<br/>Runtime animated mesh"]
    
    Skin --> JointsData["jointsData: Array<JointData><br/>Per-joint runtime state"]
    Skin --> CurrentPalette["currentPalette: Array<Matrix><br/>Bone transforms"]
    
    SyncJoints["syncJoints()"]
    Skin --> SyncJoints
    
    style CurrentPalette fill:#f9f9f9
```

**Sources:** [h3d/scene/Skin.hx:6-18,71-81,196-204]()

## PBR Rendering Pipeline

The `h3d.scene.pbr.Renderer` implements a physically-based rendering pipeline.

### PBR Rendering Stages

```mermaid
graph TB
    GBuffer["G-Buffer Textures<br/>albedo, normal, pbr, depth"]
    
    GBuffer --> Lighting["Lighting Pass"]
    
    Lighting --> DirectLights["Direct Lighting"]
    Lighting --> IndirectLights["Indirect Lighting"]
    
    DirectLights --> HDR["HDR Target"]
    IndirectLights --> HDR
    
    style GBuffer fill:#f9f9f9
    style HDR fill:#f9f9f9
```

**Sources:** [h3d/scene/pbr/Renderer.hx:89-100,116-146]()

### Environment Lighting

The PBR pipeline uses pre-filtered environment maps for image-based lighting:

**Sources:** [h3d/scene/pbr/Environment.hx:212-234](), [h3d/shader/pbr/Lighting.hx:3-102]()

## Advanced Features Summary

### LOD System

Meshes support multiple levels of detail that are automatically selected based on screen-space size:

**Sources:** [h3d/scene/Mesh.hx:87-106,148-165]()

### Culling and Visibility

Objects can be culled based on frustum visibility or custom colliders:

**Sources:** [h3d/scene/Object.hx:99-109,164-176]()

---

# Page: Scene Management

# Scene Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/Camera.hx
- h3d/Matrix.hx
- h3d/Quat.hx
- h3d/Vector.hx
- h3d/Vector4.hx
- h3d/col/FPoint.hx
- h3d/col/Frustum.hx
- h3d/col/OrientedBounds.hx
- h3d/col/Plane.hx
- h3d/col/Ray.hx
- h3d/col/Seg.hx
- h3d/mat/Material.hx
- h3d/mat/Pass.hx
- h3d/mat/PbrMaterial.hx
- h3d/prim/BatchPrimitive.hx
- h3d/scene/Batcher.hx
- h3d/scene/Mesh.hx
- h3d/scene/MultiMaterial.hx
- h3d/scene/Object.hx
- h3d/scene/RenderContext.hx
- h3d/scene/Renderer.hx
- h3d/scene/Scene.hx
- h3d/scene/Skin.hx
- h3d/shader/HZB.hx
- h3d/shader/Parallax.hx
- h3d/shader/pbr/SSR.hx
- hxd/Math.hx
- hxd/impl/AnyProps.hx
- samples/Network.hx

</details>



## Purpose and Scope

This document covers the 3D scene management system in Heaps, focusing on `h3d.scene.Scene` and `h3d.scene.RenderContext`. These classes orchestrate the 3D rendering pipeline, managing cameras, render passes, and the coordination between scene objects and the rendering engine.

For information about individual scene objects and the transform hierarchy, see Object Hierarchy. For details on the PBR rendering pipeline and custom renderers, see PBR Rendering.

## Scene Architecture

The `h3d.scene.Scene` class serves as the root container for all 3D content. It inherits from `h3d.scene.Object`, making it part of the scene graph hierarchy while also implementing `h3d.IDrawable` to integrate with the engine's rendering system.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `camera` | `h3d.Camera` | Defines view and projection matrices |
| `renderer` | `h3d.scene.Renderer` | Processes render passes and executes drawing |
| `lightSystem` | `h3d.scene.LightSystem` | Manages scene lighting |
| `ctx` | `h3d.scene.RenderContext` | Maintains rendering state and globals |

Title: Scene component relationships
```mermaid
graph TB
    subgraph "Scene Structure"
        Scene["h3d.scene.Scene<br/>(extends Object)"]
        Camera["h3d.Camera<br/>camera"]
        Renderer["h3d.scene.Renderer<br/>renderer"]
        LightSystem["h3d.scene.LightSystem<br/>lightSystem"]
        RenderContext["h3d.scene.RenderContext<br/>ctx"]
    end
    
    subgraph "External Integration"
        Engine["h3d.Engine"]
        SceneEvents["hxd.SceneEvents"]
        MaterialSetup["h3d.mat.MaterialSetup"]
    end
    
    Scene -->|"owns"| Camera
    Scene -->|"owns"| Renderer
    Scene -->|"owns"| LightSystem
    Scene -->|"owns"| RenderContext
    
    RenderContext -->|"references"| Scene
    RenderContext -->|"references"| Camera
    
    Renderer -->|"uses"| RenderContext
    
    Scene -->|"calls"| Engine
    Scene -->|"integrates"| SceneEvents
    
    MaterialSetup -->|"creates"| Renderer
    MaterialSetup -->|"creates"| LightSystem
```

The scene is initialized with default camera and renderer instances. The renderer and light system are created through `h3d.mat.MaterialSetup.current`, allowing customization of the rendering pipeline [h3d/scene/Scene.hx:65-66]().

Sources: [h3d/scene/Scene.hx:1-67]()

### Scene Initialization

Title: Scene initialization sequence
```mermaid
graph LR
    Constructor["new Scene()"]
    CreateCamera["camera = new Camera()"]
    CreateContext["ctx = new RenderContext()"]
    CreateRenderer["renderer = MaterialSetup.createRenderer()"]
    CreateLightSystem["lightSystem = MaterialSetup.createLightSystem()"]
    UpdateRatio["camera.screenRatio = engine ratio"]
    
    Constructor --> CreateCamera
    Constructor --> CreateContext
    Constructor --> CreateRenderer
    Constructor --> CreateLightSystem
    Constructor --> UpdateRatio
```

The constructor accepts optional flags to control renderer and light system creation, allowing advanced use cases where custom implementations are needed [h3d/scene/Scene.hx:53]().

Sources: [h3d/scene/Scene.hx:53-67]()

## RenderContext

`h3d.scene.RenderContext` extends `h3d.impl.RenderContext` and serves as the central state manager for 3D rendering. It maintains shader globals, manages pass objects, and coordinates between the scene graph and the rendering engine.

### Global Shader Variables

RenderContext exposes numerous global variables that are automatically bound to shader uniforms through the `@global` metadata:

| Global Variable | Shader Path | Type | Purpose |
|-----------------|-------------|------|---------|
| `cameraView` | `camera.view` | `Matrix` | Camera view matrix |
| `cameraProj` | `camera.proj` | `Matrix` | Camera projection matrix |
| `cameraPos` | `camera.position` | `Vector` | Camera world position |
| `cameraViewProj` | `camera.viewProj` | `Matrix` | Combined view-projection |
| `globalTime` | `global.time` | `Float` | Current time in seconds |
| `globalFrame` | `global.frame` | `Int` | Current frame number |
| `pixelSize` | `global.pixelSize` | `Vector` | Screen pixel size |

Title: RenderContext state management and lifecycle
```mermaid
graph TB
    subgraph "RenderContext State"
        Camera["camera: h3d.Camera"]
        Globals["Global Shader Variables"]
        PassPool["PassObject Pool<br/>(allocPool, allocFirst)"]
        ShaderCache["Shader List Cache<br/>(cachedShaderList)"]
        PassArray["passes: Array<PassObject>"]
    end
    
    subgraph "Per-Frame Updates"
        Start["start()"]
        SetCamera["setCamera()"]
        UpdateGlobals["Update globals<br/>(time, frame, pixelSize)"]
        NextPass["nextPass()"]
        Done["done()"]
    end
    
    subgraph "Pass Emission"
        EmitPass["emitPass()"]
        AllocPassObj["Allocate PassObject"]
        LinkPass["Link to passes array"]
    end
    
    Start --> SetCamera
    SetCamera --> UpdateGlobals
    UpdateGlobals --> NextPass
    
    EmitPass --> AllocPassObj
    AllocPassObj --> LinkPass
    LinkPass --> PassArray
    
    Done -->|"return to pool"| PassPool
    
    Camera -->|"updates"| Globals
    PassPool -->|"provides"| AllocPassObj
```

The context uses object pooling for `h3d.pass.PassObject` instances to minimize allocation overhead during rendering [h3d/scene/RenderContext.hx:179-194]().

Sources: [h3d/scene/RenderContext.hx:1-73](), [h3d/scene/RenderContext.hx:147-164](), [h3d/scene/RenderContext.hx:179-194]()

### Camera Management

The `setCamera()` method synchronizes camera state with shader globals:

Title: Camera state synchronization in setCamera()
```mermaid
graph TB
    SetCamera["setCamera(cam)"]
    LoadCam["camera.load(cam)"]
    UpdateCam["camera.update()"]
    SetView["cameraView = camera.mcam"]
    SetProj["cameraProj = camera.mproj"]
    SetInvProj["cameraInvProj = camera.getInverseProj()"]
    SetPos["cameraPos = camera.pos"]
    SetViewProj["cameraViewProj = camera.m"]
    SetInvViewProj["cameraInverseViewProj = camera.getInverseViewProj()"]
    InitPrev["Initialize previous frame data"]
    
    SetCamera --> LoadCam
    LoadCam --> UpdateCam
    UpdateCam --> SetView
    SetView --> SetProj
    SetProj --> SetInvProj
    SetInvProj --> SetPos
    SetPos --> SetViewProj
    SetViewProj --> SetInvViewProj
    SetInvViewProj --> InitPrev
```

The reverse depth flag is also synchronized, enabling optimizations for depth precision [h3d/scene/RenderContext.hx:98]().

Sources: [h3d/scene/RenderContext.hx:95-116]()

### Pass Object Pooling

PassObjects are pooled to avoid per-frame allocation:

Title: PassObject pooling mechanism
```mermaid
graph TB
    subgraph "Pool Structure"
        AllocFirst["allocFirst<br/>(head of allocation list)"]
        AllocPool["allocPool<br/>(head of free list)"]
        PassObj1["PassObject 1"]
        PassObj2["PassObject 2"]
        PassObj3["PassObject 3"]
        PassObjN["PassObject N"]
    end
    
    subgraph "Allocation"
        EmitPass["emitPass(pass, obj)"]
        CheckPool{"allocPool != null?"}
        NewPassObj["new PassObject()"]
        TakeFromPool["o = allocPool<br/>allocPool = o.nextAlloc"]
        SetData["o.pass = pass<br/>o.obj = obj"]
        LinkToPass["Link to passes[passId]"]
    end
    
    subgraph "Return to Pool"
        Done["done()"]
        ClearData["Clear obj, pass, shader references"]
        ReturnPool["allocPool = allocFirst"]
    end
    
    AllocFirst -->|"nextAlloc"| PassObj1
    PassObj1 -->|"nextAlloc"| PassObj2
    PassObj2 -->|"nextAlloc"| PassObj3
    PassObj3 -->|"nextAlloc"| PassObjN
    
    AllocPool -.->|"points to"| PassObj2
    
    EmitPass --> CheckPool
    CheckPool -->|"yes"| TakeFromPool
    CheckPool -->|"no"| NewPassObj
    TakeFromPool --> SetData
    NewPassObj --> SetData
    SetData --> LinkToPass
    
    Done --> ClearData
    ClearData --> ReturnPool
```

When `allocPool` is null, a new PassObject is created and linked into the allocation list [h3d/scene/RenderContext.hx:180-184](). The `done()` method returns all objects to the pool and clears references [h3d/scene/RenderContext.hx:268-285]().

Sources: [h3d/scene/RenderContext.hx:72-73](), [h3d/scene/RenderContext.hx:179-194]()

## Rendering Pipeline

The rendering pipeline consists of synchronization, emission, processing, and cleanup phases.

### Pipeline Overview

Title: Complete rendering pipeline flow
```mermaid
graph TB
    subgraph "Frame Start"
        Render["render(engine)"]
        UpdateRatio["Update camera.screenRatio"]
        UpdateCamera["camera.update()"]
        CtxStart["ctx.start()"]
        RendererStart["renderer.start()"]
        StartEffects["renderer.startEffects()"]
    end
    
    subgraph "Sync Phase"
        SyncRec["syncRec(ctx)"]
        TraverseSync["Traverse scene graph"]
        UpdateObjects["Update transforms, animations"]
    end
    
    subgraph "Emit Phase"
        EmitRec["emitRec(ctx)"]
        TraverseEmit["Traverse visible objects"]
        EmitPasses["Emit render passes"]
        BuildPassArray["Build PassObjects array"]
    end
    
    subgraph "Process Phase"
        InitLights["lightSystem.initLights(ctx)"]
        RendererProcess["renderer.process(passes)"]
        DrawPasses["Execute render passes"]
    end
    
    subgraph "Frame End"
        CtxDone["ctx.done()"]
        ReturnPasses["Return passes to pool"]
        UpdatePrevState["Update previous frame state"]
    end
    
    Render --> UpdateRatio
    UpdateRatio --> UpdateCamera
    UpdateCamera --> CtxStart
    CtxStart --> RendererStart
    RendererStart --> StartEffects
    
    StartEffects --> SyncRec
    SyncRec --> TraverseSync
    TraverseSync --> UpdateObjects
    
    UpdateObjects --> EmitRec
    EmitRec --> TraverseEmit
    TraverseEmit --> EmitPasses
    EmitPasses --> BuildPassArray
    
    BuildPassArray --> InitLights
    InitLights --> RendererProcess
    RendererProcess --> DrawPasses
    
    DrawPasses --> CtxDone
    CtxDone --> ReturnPasses
    ReturnPasses --> UpdatePrevState
```

Sources: [h3d/scene/Scene.hx:349-422]()

### Sync Phase

The sync phase updates all scene objects by calling `syncRec(ctx)` on the scene root. This traverses the entire scene graph and updates transforms, animations, and object state [h3d/scene/Scene.hx:370]().

Sources: [h3d/scene/Scene.hx:311-323](), [h3d/scene/Scene.hx:369-370]()

### Emit Phase

During emission, objects emit render passes by calling `ctx.emit()` or `ctx.emitPass()`. The scene wraps this in profiling markers [h3d/scene/Scene.hx:375-379]():

Title: Pass emission during emitRec()
```mermaid
graph TB
    EmitRec["emitRec(ctx)"]
    
    subgraph "Object Emit"
        CheckVisible["Check object.visible"]
        CallEmit["object.emit(ctx)"]
        EmitMaterial["ctx.emit(material, obj)"]
        IteratePasses["Iterate material passes"]
        EmitPass["ctx.emitPass(pass, obj)"]
    end
    
    subgraph "Pass Accumulation"
        AllocPassObj["Allocate PassObject"]
        SetPassData["Set pass and obj references"]
        LinkToArray["Link to ctx.passes[passId]"]
    end
    
    EmitRec --> CheckVisible
    CheckVisible -->|"visible"| CallEmit
    CallEmit --> EmitMaterial
    EmitMaterial --> IteratePasses
    IteratePasses --> EmitPass
    
    EmitPass --> AllocPassObj
    AllocPassObj --> SetPassData
    SetPassData --> LinkToArray
```

The `emit()` method in RenderContext iterates through a material's pass chain and emits each non-culled pass [h3d/scene/RenderContext.hx:138-145]().

Sources: [h3d/scene/Scene.hx:377-378](), [h3d/scene/RenderContext.hx:138-145](), [h3d/scene/RenderContext.hx:179-194]()

### Pass Organization

After emission, passes are organized into `PassObjects` structures:

Title: Organization of passes for renderer
```mermaid
graph TB
    subgraph "Pass Array Structure"
        CtxPasses["ctx.passes<br/>Array of PassObject linked lists"]
        Pass0["Pass ID 0"]
        Pass1["Pass ID 1"]
        Pass2["Pass ID 2"]
        PassN["Pass ID N"]
    end
    
    subgraph "PassObjects Creation"
        Iterate["Iterate ctx.passes"]
        CheckNull["pass != null?"]
        GetCached["Get cached PassObjects"]
        InitPasses["pobjs.passes.init(pass)"]
        AddToArray["Add to passes array"]
    end
    
    subgraph "Renderer Input"
        PassesArray["passes: Array<PassObjects>"]
        RendererProcess["renderer.process(passes)"]
    end
    
    CtxPasses --> Pass0
    CtxPasses --> Pass1
    CtxPasses --> Pass2
    CtxPasses --> PassN
    
    Iterate --> CheckNull
    CheckNull -->|"yes"| GetCached
    GetCached --> InitPasses
    InitPasses --> AddToArray
    AddToArray --> PassesArray
    
    PassesArray --> RendererProcess
```

The scene maintains a cache of `h3d.scene.Renderer.PassObjects` to avoid allocation [h3d/scene/Scene.hx:387-395](). Each PassObjects structure contains a linked list of PassObject instances for a specific pass.

Sources: [h3d/scene/Scene.hx:381-395]()

## Camera System

The camera defines the view frustum and projection for rendering. The scene updates the camera's screen ratio before each frame based on the current render target.

### Camera Update Flow

Title: Camera configuration during render()
```mermaid
graph TB
    Render["render(engine)"]
    GetTarget["t = engine.getCurrentTarget()"]
    CheckTarget{"t == null?"}
    UseEngine["ratio = engine.width / height"]
    UseTarget["ratio = t.width / t.height"]
    SetRatio["camera.screenRatio = ratio"]
    UpdateCamera["camera.update()"]
    
    subgraph "Context Camera Setup"
        CtxStart["ctx.start()"]
        SetCamera["setCamera(scene.camera)"]
        LoadCamera["ctx.camera.load(scene.camera)"]
        UpdateMatrices["Update view/proj matrices"]
        SetGlobals["Set shader globals"]
    end
    
    Render --> GetTarget
    GetTarget --> CheckTarget
    CheckTarget -->|"yes"| UseEngine
    CheckTarget -->|"no"| UseTarget
    UseEngine --> SetRatio
    UseTarget --> SetRatio
    SetRatio --> UpdateCamera
    
    UpdateCamera --> CtxStart
    CtxStart --> SetCamera
    SetCamera --> LoadCamera
    LoadCamera --> UpdateMatrices
    UpdateMatrices --> SetGlobals
```

Sources: [h3d/scene/Scene.hx:354-359](), [h3d/scene/RenderContext.hx:95-116](), [h3d/scene/RenderContext.hx:147-164]()

### Frustum Buffer

RenderContext provides a GPU buffer containing the camera frustum planes for use in compute shaders:

Title: Camera frustum buffer lazy initialization
```mermaid
graph TB
    GetBuffer["getCameraFrustumBuffer()"]
    CheckExists{"cameraFrustumBuffer exists?"}
    AllocBuffer["Allocate 6 x VEC4 buffer"]
    CheckUploaded{"cameraFrustumUploaded?"}
    BuildBytes["Build frustum plane bytes"]
    Upload["uploadBytes to buffer"]
    SetFlag["cameraFrustumUploaded = true"]
    Return["Return buffer"]
    
    GetBuffer --> CheckExists
    CheckExists -->|"no"| AllocBuffer
    CheckExists -->|"yes"| CheckUploaded
    AllocBuffer --> CheckUploaded
    CheckUploaded -->|"no"| BuildBytes
    BuildBytes --> Upload
    Upload --> SetFlag
    CheckUploaded -->|"yes"| Return
    SetFlag --> Return
```

The buffer contains six planes (left, right, top, bottom, far, near) as vec4 values [h3d/scene/RenderContext.hx:227-253]().

Sources: [h3d/scene/RenderContext.hx:227-253](), [h3d/scene/RenderContext.hx:82-83]()

## Interactive Event System

The scene implements 3D raycasting for interactive objects. The `handleEvent()` method performs ray-object intersection testing:

### Ray Casting Pipeline

Title: Interactive event handling with ray casting
```mermaid
graph TB
    HandleEvent["handleEvent(event, last)"]
    CheckInteractives{"interactives.length > 0?"}
    CheckHitCache{"hitInteractives.length > 0?"}
    
    subgraph "Ray Construction"
        GetMousePos["Get event.relX, event.relY"]
        AdjustScenePos["Adjust by scenePosition"]
        NormalizeScreen["Normalize to [-1, 1]"]
        Unproject["camera.unproject(x, y, 0 and 1)"]
        CreateRay["Ray.fromPoints(p0, p1)"]
        ApplyOffset["Apply interactiveOffset"]
    end
    
    subgraph "Intersection Testing"
        IterateInteractives["for i in interactives"]
        CheckPriority["i.priority >= currentPriority?"]
        CheckVisible["Check parent visibility"]
        Transform["Transform ray to object space"]
        RayIntersect["i.shape.rayIntersection(ray)"]
        RecordHit["Record hit point"]
        UpdatePriority["Update priority if higher"]
    end
    
    subgraph "Precision Pass"
        SortByDepth["Sort by camera distance"]
        PreciseTest["Test with preciseShape"]
        ProjectDepth["Project to camera space"]
    end
    
    subgraph "Event Dispatch"
        PopInteractive["Pop from hitInteractives"]
        SetRelPos["Set event.relX/Y/Z to hit point"]
        HandleInteractive["i.handleEvent(event)"]
        CheckPropagate["event.propagate?"]
    end
    
    HandleEvent --> CheckInteractives
    CheckInteractives -->|"no"| ReturnNull["return null"]
    CheckInteractives -->|"yes"| CheckHitCache
    CheckHitCache -->|"yes"| PopInteractive
    CheckHitCache -->|"no"| GetMousePos
    
    GetMousePos --> AdjustScenePos
    AdjustScenePos --> NormalizeScreen
    NormalizeScreen --> Unproject
    Unproject --> CreateRay
    CreateRay --> ApplyOffset
    
    ApplyOffset --> IterateInteractives
    IterateInteractives --> CheckPriority
    CheckPriority -->|"yes"| CheckVisible
    CheckVisible -->|"visible"| Transform
    Transform --> RayIntersect
    RayIntersect -->|"hit"| RecordHit
    RecordHit --> UpdatePriority
    
    UpdatePriority --> SortByDepth
    SortByDepth --> PreciseTest
    PreciseTest --> ProjectDepth
    
    ProjectDepth --> PopInteractive
    PopInteractive --> SetRelPos
    SetRelPos --> HandleInteractive
    HandleInteractive --> CheckPropagate
    CheckPropagate -->|"yes"| PopInteractive
    CheckPropagate -->|"no"| ClearHits["Clear hitInteractives"]
```

The system performs two-pass intersection testing: first a broad phase using `shape`, then a precision phase using `preciseShape` if available [h3d/scene/Scene.hx:161-234]().

Sources: [h3d/scene/Scene.hx:132-264]()

## Compute Shader Support

RenderContext provides compute shader dispatch functionality:

Title: Compute shader dispatch pipeline
```mermaid
graph TB
    ComputeList["computeList(shaderList)"]
    StoreList["computeLink = list"]
    ComputeDispatch["computeDispatch(shader, x, y, z)"]
    
    subgraph "Dispatch Execution"
        CheckGroups["Validate x, y, z > 0"]
        SetContext["Ensure ctx is current"]
        ResetChannels["globals.resetChannels()"]
        UpdateConstants["Update shader constants"]
        Link["Cache.get().link(computeLink, Compute)"]
        SelectShader["driver.selectShader(rt)"]
        FillGlobals["fillGlobals(buf, rt)"]
        UploadGlobals["uploadShaderBuffers(Globals)"]
        FillParams["fillParams(buf, rt, computeLink)"]
        UploadParams["uploadInstanceShaderBuffers()"]
        DispatchDriver["driver.computeDispatch(x, y, z)"]
        MemoryBarrier["Optional memory barrier"]
        ClearLink["computeLink = null"]
    end
    
    ComputeList --> StoreList
    StoreList --> ComputeDispatch
    
    ComputeDispatch --> CheckGroups
    CheckGroups --> SetContext
    SetContext --> ResetChannels
    ResetChannels --> UpdateConstants
    UpdateConstants --> Link
    Link --> SelectShader
    SelectShader --> FillGlobals
    FillGlobals --> UploadGlobals
    UploadGlobals --> FillParams
    FillParams --> UploadParams
    UploadParams --> DispatchDriver
    DispatchDriver --> MemoryBarrier
    MemoryBarrier --> ClearLink
```

The compute system integrates with the same shader compilation pipeline as regular rendering [h3d/scene/RenderContext.hx:217-253]().

Sources: [h3d/scene/RenderContext.hx:207-253]()

---

# Page: Object Hierarchy

# Object Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/mat/BaseMaterial.hx
- h3d/mat/Material.hx
- h3d/mat/MaterialDatabase.hx
- h3d/mat/MaterialSetup.hx
- h3d/mat/Pass.hx
- h3d/mat/PbrMaterial.hx
- h3d/mat/Stencil.hx
- h3d/prim/Cube.hx
- h3d/prim/Cylinder.hx
- h3d/prim/Disc.hx
- h3d/prim/ModelCache.hx
- h3d/prim/Plane2D.hx
- h3d/prim/Polygon.hx
- h3d/prim/Primitive.hx
- h3d/prim/Quads.hx
- h3d/prim/RawPrimitive.hx
- h3d/prim/Sphere.hx
- h3d/scene/Mesh.hx
- h3d/scene/MultiMaterial.hx
- h3d/scene/Object.hx
- h3d/scene/RenderContext.hx
- h3d/scene/Renderer.hx
- h3d/scene/Scene.hx
- h3d/scene/Skin.hx
- h3d/shader/Parallax.hx
- hxd/impl/AnyProps.hx

</details>



This document covers the 3D scene graph object hierarchy, including `h3d.scene.Object` as the base class, transform management, parent-child relationships, and derived classes `Mesh` and `MultiMaterial`. For information about skeletal animation using the `Skin` class, see [Skeletal Animation](#5.3). For scene-level management and rendering coordination, see [Scene Management](#5.1).

## Object Class Fundamentals

The `h3d.scene.Object` class is the foundation of the 3D scene graph. All visual elements in a 3D scene inherit from this class, which provides transform management, parent-child relationships, and lifecycle management.

### Class Hierarchy

```mermaid
graph TB
    Object["h3d.scene.Object<br/>Base scene graph node"]
    Mesh["h3d.scene.Mesh<br/>Renderable geometry"]
    MultiMaterial["h3d.scene.MultiMaterial<br/>Multi-material mesh"]
    Skin["h3d.scene.Skin<br/>Skinned mesh"]
    Joint["h3d.scene.Joint<br/>Fake object for bones"]
    
    Object --> Mesh
    Object --> Joint
    Mesh --> MultiMaterial
    MultiMaterial --> Skin
```

**Purpose**: Establishes the inheritance chain for 3D scene objects, with Object providing core hierarchy and transform features.

Sources: [h3d/scene/Object.hx:66-67](), [h3d/scene/Mesh.hx:7](), [h3d/scene/MultiMaterial.hx:3](), [h3d/scene/Skin.hx:6-7](), [h3d/scene/Skin.hx:317]()

### Transform Properties

Each Object maintains local transform properties relative to its parent:

| Property | Type | Description |
|----------|------|-------------|
| `x`, `y`, `z` | `Float` | Position relative to parent |
| `scaleX`, `scaleY`, `scaleZ` | `Float` | Scale along each axis (default 1.0) |
| `qRot` | `h3d.Quat` | Rotation quaternion |
| `absPos` | `h3d.Matrix` | Cached absolute world transform |
| `defaultTransform` | `h3d.Matrix` | Optional pre-transform (used by animation) |

The `absPos` matrix represents the object's absolute world-space transformation, calculated by multiplying the local transform with all ancestor transforms up to the root.

Sources: [h3d/scene/Object.hx:180-210](), [h3d/scene/Object.hx:207](), [h3d/scene/Object.hx:228]()

### Transform Calculation Pipeline

```mermaid
graph TB
    LocalProps["Local Transform<br/>x, y, z, scaleX/Y/Z, qRot"]
    DefaultTrans["defaultTransform<br/>(animation pre-transform)"]
    LocalMatrix["Local Matrix<br/>Combined transform"]
    ParentAbs["Parent absPos<br/>(recursive)"]
    ThisAbs["This Object absPos<br/>(cached world transform)"]
    Follow["Follow Object<br/>(optional)"]
    
    LocalProps -->|"qRot.toMatrix()"|LocalMatrix
    DefaultTrans -.->|"if set, prepended"|ThisAbs
    LocalMatrix -->|"multiply3x4"|ThisAbs
    ParentAbs -->|"multiply3x4"|ThisAbs
    Follow -.->|"if set, replaces parent"|ThisAbs
    
    ThisAbs -->|"posChanged flag triggers"|Recalc["calcAbsPos()"]
    Recalc -->|"propagates to"|Children["Children posChanged=true"]
```

**Transform Calculation Flow**: Shows how local properties combine with parent transforms to produce absolute world position.

Sources: [h3d/scene/Object.hx:745-778](), [h3d/scene/Object.hx:855-863]()

The `calcAbsPos()` method [h3d/scene/Object.hx:745-778]() performs the actual calculation:

1. Convert quaternion rotation to matrix
2. Apply scale to rotation matrix
3. Set translation components
4. If `follow` is set, multiply by followed object's transform
5. Otherwise, multiply by parent's `absPos` (unless `ignoreParentTransform` is set)
6. If `defaultTransform` exists, prepend it (animation system uses this)

## Parent-Child Relationships

Objects form a tree structure through parent-child relationships. Each object maintains an array of immediate children and a reference to its parent.

### Hierarchy Structure

```mermaid
graph TB
    Scene["h3d.scene.Scene<br/>root (parent=null)"]
    ObjA["Object A<br/>parent=Scene"]
    ObjB["Object B<br/>parent=Scene"]
    ObjC["Object C<br/>parent=A"]
    ObjD["Object D<br/>parent=A"]
    ObjE["Object E<br/>parent=B"]
    
    Scene -->|"children[0]"| ObjA
    Scene -->|"children[1]"| ObjB
    ObjA -->|"children[0]"| ObjC
    ObjA -->|"children[1]"| ObjD
    ObjB -->|"children[0]"| ObjE
    
    ObjA -.->|"parent"| Scene
    ObjB -.->|"parent"| Scene
    ObjC -.->|"parent"| ObjA
    ObjD -.->|"parent"| ObjA
    ObjE -.->|"parent"| ObjB
```

**Scene Graph Structure**: Demonstrates the bidirectional parent-child relationship maintained by the Object class.

Sources: [h3d/scene/Object.hx:77-82]()

### Hierarchy Management Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `addChild` | `(o: Object) -> Void` | Add child at end of children list |
| `addChildAt` | `(o: Object, pos: Int) -> Void` | Insert child at specific index |
| `removeChild` | `(o: Object) -> Void` | Remove specific child object |
| `removeChildren` | `() -> Void` | Remove all immediate children |
| `remove` | `() -> Void` | Remove this object from parent |
| `getChildAt` | `(n: Int) -> Object` | Get nth child |
| `getChildIndex` | `(o: Object) -> Int` | Get index of child, -1 if not found |
| `numChildren` | `Int` (property) | Count of immediate children |
| `contains` | `(o: Object) -> Bool` | Check if o is descendant (recursive) |

Sources: [h3d/scene/Object.hx:532-627]()

The `addChildAt` method [h3d/scene/Object.hx:539-566]() handles several important responsibilities:
- Prevents recursive parent-child relationships
- Removes object from old parent if already parented
- Triggers `onAdd()` if new parent is allocated but child wasn't
- Triggers `onParentChanged()` if both were allocated
- Sets `posChanged` flag to trigger transform recalculation

## Tree Traversal and Querying

The Object class provides multiple methods for searching and iterating the scene graph:

### Search and Filter Methods

```mermaid
graph TB
    Root["Scene Root"]
    
    Find["find&lt;T&gt;(f: Object -> T)<br/>Returns first non-null result"]
    FindAll["findAll&lt;T&gt;(f: Object -> T)<br/>Returns all non-null results"]
    GetByName["getObjectByName(name: String)<br/>Find by name property"]
    GetMeshByName["getMeshByName(name: String)<br/>Find Mesh by name"]
    IterMeshes["iterVisibleMeshes(callb)<br/>Iterate visible, non-culled meshes"]
    
    Root --> Find
    Root --> FindAll
    Root --> GetByName
    Root --> GetMeshByName
    Root --> IterMeshes
    
    Find -.->|"depth-first"|Recursive1["Recursive traversal"]
    FindAll -.->|"depth-first"|Recursive2["Recursive traversal"]
    GetByName -.->|"depth-first"|Recursive3["Recursive traversal"]
    IterMeshes -.->|"respects visibility"|Recursive4["Recursive traversal"]
```

**Traversal Methods**: Shows the various ways to search and iterate through the object hierarchy.

Sources: [h3d/scene/Object.hx:375-498]()

**Example usage patterns:**

```haxe
// Find first object matching condition
var redMesh = root.find(o -> {
    var m = Std.downcast(o, Mesh);
    return (m != null && m.material.color.r > 0.5) ? m : null;
});

// Find all meshes recursively
var allMeshes = root.getMeshes();

// Find object by name
var weapon = root.getObjectByName("sword_mesh");

// Iterate only visible meshes
root.iterVisibleMeshes(m -> trace(m.name));
```

### Collection Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `getMeshes` | `Array<Mesh>` | All Mesh descendants recursively |
| `getMaterials` | `Array<h3d.mat.Material>` | All materials in tree |
| `getObjectsCount` | `Int` | Total descendant count |
| `iterator` | `ArrayIterator<Object>` | Iterate immediate children only |

Sources: [h3d/scene/Object.hx:343-409](), [h3d/scene/Object.hx:471-477](), [h3d/scene/Object.hx:1100-1102]()

## Mesh Class

The `Mesh` class extends `Object` to add renderable geometry. It is the base class for all objects that actually draw something on screen.

### Mesh Components

```mermaid
graph LR
    Mesh["h3d.scene.Mesh"]
    Primitive["h3d.prim.Primitive<br/>Geometry data"]
    Material["h3d.mat.Material<br/>Rendering properties"]
    
    Mesh -->|"primitive"| Primitive
    Mesh -->|"material"| Material
    
    Primitive -.->|"contains"| Vertices["Vertex buffer<br/>positions, normals, UVs"]
    Primitive -.->|"contains"| Indices["Index buffer<br/>triangle list"]
    Primitive -.->|"contains"| Bounds["Bounding volume"]
    
    Material -.->|"contains"| Texture["Textures"]
    Material -.->|"contains"| Shaders["Shader list"]
    Material -.->|"contains"| BlendMode["Blend mode"]
```

**Mesh Structure**: Shows how Mesh combines geometry (Primitive) with appearance (Material).

Sources: [h3d/scene/Mesh.hx:7-17](), [h3d/scene/Mesh.hx:38-46]()

### Key Mesh Properties and Methods

| Member | Type | Purpose |
|--------|------|---------|
| `primitive` | `h3d.prim.Primitive` | Geometry to render (vertices, indices) |
| `material` | `h3d.mat.Material` | Appearance properties (textures, shaders) |
| `blendshapeInstance` | `BlendshapeInstance` | Morph target weights for shape animation |
| `forcedLod` | `Int` | Override LOD selection (-1 = automatic) |
| `inheritLod` | `Bool` | Pass LOD level to children |
| `draw(ctx)` | Method | Render primitive with current material |
| `emit(ctx)` | Method | Add this mesh to render queue |

Sources: [h3d/scene/Mesh.hx:12-32](), [h3d/scene/Mesh.hx:82-113]()

The `draw()` method [h3d/scene/Mesh.hx:82-85]() is called during the rendering pass and directly commands the GPU:
```haxe
function draw( ctx : RenderContext ) {
    primitive.selectMaterial(0,	getLodIndex());
    primitive.render(ctx.engine);
}
```

The `emit()` method [h3d/scene/Mesh.hx:108-113]() is called during scene traversal to add the mesh to the appropriate render queue based on its material's pass.

### Bounds Calculation

Meshes contribute their primitive bounds to the scene hierarchy's bounds calculation [h3d/scene/Mesh.hx:56-67]():

```mermaid
graph TB
    GetBounds["getBounds()<br/>called on any Object"]
    AddBoundsRec["addBoundsRec()<br/>recursive traversal"]
    
    GetBounds --> AddBoundsRec
    
    subgraph "For each Object in tree"
        IsMesh{"Is Mesh?"}
        AddBoundsRec --> IsMesh
        IsMesh -->|"Yes"| PrimBounds["Get primitive.getBounds()"]
        IsMesh -->|"No"| SkipBounds["Skip (container only)"]
        PrimBounds --> Transform["Transform by absPos"]
        Transform --> AddToBounds["Add to accumulated Bounds"]
    end
    
    AddToBounds --> Children["Recurse to children"]
```

**Bounds Accumulation**: Shows how mesh bounds are transformed and accumulated up the hierarchy.

Sources: [h3d/scene/Object.hx:447-466](), [h3d/scene/Mesh.hx:56-67]()

## MultiMaterial Class

`MultiMaterial` extends `Mesh` to support objects with multiple materials. This is commonly used for complex models where different parts need different materials (e.g., a character with separate materials for skin, clothing, and hair).

### MultiMaterial Structure

```mermaid
graph TB
    MM["h3d.scene.MultiMaterial<br/>extends Mesh"]
    Materials["materials: Array&lt;Material&gt;"]
    Primitive["primitive: Primitive<br/>with material groups"]
    
    MM --> Materials
    MM --> Primitive
    
    Materials -->|"[0]"| Mat0["Material for group 0"]
    Materials -->|"[1]"| Mat1["Material for group 1"]
    Materials -->|"[2]"| Mat2["Material for group 2"]
    
    Primitive -.->|"groups"| Group0["Triangle indices 0-100"]
    Primitive -.->|"groups"| Group1["Triangle indices 101-250"]
    Primitive -.->|"groups"| Group2["Triangle indices 251-400"]
    
    Mat0 -.->|"renders"| Group0
    Mat1 -.->|"renders"| Group1
    Mat2 -.->|"renders"| Group2
```

**MultiMaterial Organization**: Demonstrates how multiple materials map to different triangle groups in the primitive.

Sources: [h3d/scene/MultiMaterial.hx:3-10]()

### Rendering Multiple Materials

The `emit()` method [h3d/scene/MultiMaterial.hx:26-35]() submits each material as a separate draw call:

```haxe
override function emit( ctx : RenderContext ) {
    calcScreenRatio(ctx);
    if ( getLodIndex() >= primitive.lodCount() )
        return;
    for( i in 0...materials.length ) {
        var m = materials[i];
        if( m != null )
            ctx.emit(m, this, i);  // i is the material index
    }
}
```

The `draw()` method [h3d/scene/MultiMaterial.hx:56-60]() uses the draw pass index to select the correct material group:

```haxe
override function draw( ctx : RenderContext ) {
    if( materials.length > 1 )
        primitive.selectMaterial(ctx.drawPass.index, getLodIndex());
    primitive.render(ctx.engine);
}
```

Sources: [h3d/scene/MultiMaterial.hx:26-60]()

## Object Flags and State Management

The Object class uses a bitfield system for efficient state tracking through the `ObjectFlags` enum abstract [h3d/scene/Object.hx:3-59]().

### Core Object Flags

| Flag | Purpose |
|------|---------|
| `FPosChanged` | Local transform modified, needs recalculation |
| `FVisible` | Object and children should be rendered |
| `FCulled` | Object is frustum culled, skip rendering |
| `FAllocated` | Object is part of an active scene |
| `FInheritCulled` | Culling state propagates to children |
| `FIgnoreBounds` | Exclude from bounds calculation |
| `FForceBounds` | Include in bounds even if invisible |
| `FIgnoreCollide` | Skip in collision queries |
| `FIgnoreParentTransform` | Don't multiply by parent's absPos |
| `FFixedPosition` | Skip sync if position unchanged (optimization) |
| `FAlwaysSync` | Sync even when culled or invisible |
| `FDrawn` | Was rendered in previous frame (for temporal effects) |

Sources: [h3d/scene/Object.hx:3-59]()

### Visibility and Culling System

```mermaid
graph TB
    Visible["visible property"]
    Culled["culled property"]
    InheritCulled["inheritCulled property"]
    
    Visible -.->|"setter"| FVisible["FVisible flag"]
    Culled -.->|"setter"| FCulled["FCulled flag"]
    InheritCulled -.->|"setter"| FInheritCulled["FInheritCulled flag"]
    
    SyncRec["syncRec() traversal"]
    
    SyncRec --> CheckVisible{"visible?"}
    CheckVisible -->|"No"| CheckInherit{"inheritCulled?"}
    CheckInherit -->|"Yes"| SetInvisible["ctx.visibleFlag = false"]
    CheckInherit -->|"No"| Continue1["Continue"]
    CheckVisible -->|"Yes"| CheckCulled{"culled?"}
    CheckCulled -->|"Yes"| CheckInherit
    CheckCulled -->|"No"| Continue2["Continue"]
    
    SetInvisible --> ChildrenHidden["Children won't emit"]
    Continue1 --> ChildSync["Sync children"]
    Continue2 --> ChildSync
```

**Visibility Propagation**: Shows how visibility and culling states propagate through the hierarchy.

Sources: [h3d/scene/Object.hx:796-853](), [h3d/scene/Object.hx:868-899]()

The `visible` property controls rendering of an object and its children. The `culled` property indicates frustum culling without affecting children (unless `inheritCulled` is true). The `alwaysSync` flag allows non-visible objects to still update their transforms and animations.

## Synchronization and Lifecycle

Objects go through a synchronization and rendering cycle each frame, coordinated by the Scene.

### Sync-Emit-Draw Pipeline

```mermaid
graph TB
    subgraph "Scene.render() per frame"
        SyncPass["syncRec() pass<br/>Update transforms & animations"]
        EmitPass["emitRec() pass<br/>Build render queue"]
        DrawPass["Engine draws queued passes"]
    end
    
    SyncPass --> EmitPass
    EmitPass --> DrawPass
    
    subgraph "Object.syncRec()"
        UpdateAnim["Update currentAnimation"]
        CalcTransform["Calculate absPos if posChanged"]
        SyncCustom["Call sync() virtual method"]
        SyncChildren["Recurse to children"]
        
        UpdateAnim --> CalcTransform
        CalcTransform --> SyncCustom
        SyncCustom --> SyncChildren
    end
    
    subgraph "Object.emitRec()"
        EmitCustom["Call emit() virtual method"]
        EmitChildren["Recurse to children"]
        
        EmitCustom --> EmitChildren
    end
    
    SyncPass -.-> UpdateAnim
    EmitPass -.-> EmitCustom
```

**Frame Pipeline**: Shows the sequence of operations for each object during a frame.

Sources: [h3d/scene/Object.hx:783-853](), [h3d/scene/Object.hx:865-899]()

### Lifecycle Callbacks

| Method | When Called | Purpose |
|--------|-------------|---------|
| `onAdd()` | Added to allocated parent | Initialize resources |
| `onRemove()` | Removed from scene | Clean up resources |
| `onParentChanged()` | Moved to different parent | React to hierarchy change |
| `sync(ctx)` | Each frame during sync pass | Update state before rendering |
| `emit(ctx)` | Each frame during emit pass | Submit to render queue |
| `draw(ctx)` | During rendering | Execute GPU commands |

Sources: [h3d/scene/Object.hx:588-600](), [h3d/scene/Object.hx:721-722](), [h3d/scene/Object.hx:780-781](), [h3d/scene/Object.hx:865-866]()

The `allocated` flag [h3d/scene/Object.hx:94]() tracks whether an object is part of an active scene hierarchy. When an object is added to an allocated parent, `onAdd()` is called recursively on all children. This is where resources like GPU buffers should be allocated.

## Advanced Transform Features

### Follow System

Objects can follow other objects' transforms using the `follow` property [h3d/scene/Object.hx:217]():

```mermaid
graph LR
    ObjectA["Object A<br/>following B"]
    ObjectB["Object B<br/>target"]
    ParentA["Parent of A"]
    
    ObjectA -.->|"follow property"| ObjectB
    ObjectA -.->|"parent (for local offset)"| ParentA
    
    subgraph "Transform Calculation"
        LocalTransA["A's local transform"]
        ParentTransA["Parent's absPos"]
        FollowTransB["B's absPos"]
        
        LocalTransA -->|"multiply"| Temp["Temp matrix"]
        ParentTransA -->|"multiply"| Temp
        Temp -->|"but use position from"| FollowTransB
        FollowTransB --> FinalTransA["A's final absPos"]
    end
```

**Follow Mechanism**: Shows how follow property overrides parent transform while maintaining local offset.

Sources: [h3d/scene/Object.hx:762-770](), [h3d/scene/Object.hx:724-727]()

When `follow` is set, the object's absolute position is calculated relative to the followed object instead of the parent. If `followPositionOnly` is true [h3d/scene/Object.hx:222](), only the position is taken from the followed object while rotation and scale come from the parent hierarchy.

### Default Transform

The `defaultTransform` property [h3d/scene/Object.hx:228]() is an optional matrix prepended to the normal transform. This is primarily used by the animation system:

- Animated objects store their animation transforms in `defaultTransform`
- Local properties (x, y, z, rotation, scale) remain at default values
- This allows animations to work without modifying the object's editable properties
- Call `applyAnimationTransform()` [h3d/scene/Object.hx:323-338]() to "bake" the animation into local properties

Sources: [h3d/scene/Object.hx:228](), [h3d/scene/Object.hx:323-338](), [h3d/scene/Object.hx:774-775]()

### Rotation Methods

The Object class provides multiple ways to manipulate rotation:

| Method | Description |
|--------|-------------|
| `setRotation(rx, ry, rz)` | Set Euler angles (radians) |
| `rotate(rx, ry, rz)` | Rotate by angles relative to current |
| `setRotationAxis(ax, ay, az, angle)` | Set axis-angle rotation |
| `setDirection(v, up)` | Point object in direction |
| `getRotationQuat()` | Get quaternion (reference, not copy) |
| `setRotationQuat(q)` | Set quaternion directly |

Sources: [h3d/scene/Object.hx:994-1047]()

All rotation is stored internally as a quaternion (`qRot`) [h3d/scene/Object.hx:211](), which avoids gimbal lock and allows smooth interpolation. The quaternion is converted to a rotation matrix during `calcAbsPos()`.

## Collision and Bounds

### Collider System

Objects can provide collision geometry for physics and raycasting through the collider system:

```mermaid
graph TB
    GetCollider["getCollider()<br/>Recursive, returns grouped collider"]
    GetGlobalCollider["getGlobalCollider()<br/>This object only, world-space"]
    GetLocalCollider["getLocalCollider()<br/>Virtual method, local-space"]
    
    GetCollider --> CheckIgnore{"ignoreCollide?"}
    CheckIgnore -->|"Yes"| ReturnNull["return null"]
    CheckIgnore -->|"No"| GetGlobal["Call getGlobalCollider()"]
    GetGlobal --> CollectChildren["Collect children colliders"]
    CollectChildren --> Group["Group into GroupCollider"]
    
    GetGlobalCollider --> GetLocal["Call getLocalCollider()"]
    GetLocal --> Wrap["Wrap in ObjectCollider<br/>(applies absPos)"]
    
    GetLocalCollider -.->|"Mesh overrides"| PrimitiveCollider["primitive.getCollider()"]
```

**Collider Hierarchy**: Shows how colliders are computed and combined through the object tree.

Sources: [h3d/scene/Object.hx:679-719](), [h3d/scene/Mesh.hx:77-79]()

For Mesh objects, the default collider comes from the primitive's geometry [h3d/scene/Mesh.hx:77-79](). Custom objects can override `getLocalCollider()` to provide specialized collision shapes.

### Culling Collider

The `cullingCollider` property [h3d/scene/Object.hx:165]() provides a separate collider specifically for frustum culling:

- If set, the renderer uses this collider to test visibility against the camera frustum
- If `inheritCulled` is true, the collider is inherited by children unless they have their own
- Set during `syncRec()` based on the parent's culling collider [h3d/scene/Object.hx:802-807]()

Sources: [h3d/scene/Object.hx:165-170](), [h3d/scene/Object.hx:802-811]()

## Cloning and Serialization

Objects can be cloned to create independent copies with the same structure:

```mermaid
graph LR
    Original["Original Object<br/>with children"]
    Clone["clone() method"]
    Copy["New Object<br/>with copied properties"]
    
    Original --> Clone
    Clone --> Copy
    
    subgraph "Clone Process"
        CopyProps["Copy x, y, z, scale, rotation"]
        CopyName["Copy name"]
        CopyTransform["Clone defaultTransform matrix"]
        CopyChildren["Recursively clone all children"]
        LinkChildren["Relink parent references"]
    end
    
    Clone -.-> CopyProps
    CopyProps --> CopyName
    CopyName --> CopyTransform
    CopyTransform --> CopyChildren
    CopyChildren --> LinkChildren
```

**Clone Operation**: Shows the deep copy process that preserves the entire subtree.

Sources: [h3d/scene/Object.hx:503-527]()

The `clone()` method [h3d/scene/Object.hx:503-527]() performs a deep copy:
- Copies all transform properties and flags
- Recursively clones all children, maintaining the tree structure
- Each subclass overrides to copy class-specific data (e.g., Mesh clones primitive and material)
- Returns a completely independent copy that can be added to a different part of the scene

For Mesh [h3d/scene/Mesh.hx:69-75](), cloning also clones the material (deep copy) but shares the primitive (shallow copy). MultiMaterial [h3d/scene/MultiMaterial.hx:16-24]() clones all materials in the array.

Sources: [h3d/scene/Object.hx:503-527](), [h3d/scene/Mesh.hx:69-75](), [h3d/scene/MultiMaterial.hx:16-24]()

---

# Page: Skeletal Animation

# Skeletal Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/anim/Animation.hx
- h3d/anim/BlendSpace2D.hx
- h3d/anim/BufferAnimation.hx
- h3d/anim/LinearAnimation.hx
- h3d/anim/SimpleBlend.hx
- h3d/anim/Skin.hx
- h3d/anim/SmoothTarget.hx
- h3d/anim/SmoothTransition.hx
- h3d/anim/Transition.hx
- h3d/prim/HMDModel.hx
- h3d/prim/ModelDatabase.hx
- h3d/scene/Mesh.hx
- h3d/scene/MultiMaterial.hx
- h3d/scene/Object.hx
- h3d/scene/RenderContext.hx
- h3d/scene/Scene.hx
- h3d/scene/Skin.hx
- h3d/shader/Skin.hx
- h3d/shader/SkinBase.hx
- h3d/shader/SkinTangent.hx
- h3d/shader/pbr/Slides.hx
- hxd/BufferFormat.hx
- hxd/FloatBufferLoader.hx
- hxd/fmt/hmd/Library.hx

</details>



This document describes the skeletal animation system in Heaps, which enables characters and objects to be animated using a hierarchical bone structure. The system handles vertex skinning, joint transformations, animation playback, and advanced features like dynamic joint physics and skeleton retargeting.

For information about animation data formats and playback, see [Shader System](#3). For loading skeletal models from files, see [Model Processing](#6.3).

---

## System Overview

The skeletal animation system consists of two primary layers:

1.  **Data Layer** (`h3d.anim.Skin`): Defines the skeleton structure, joint hierarchy, and vertex-to-bone bindings.
2.  **Runtime Layer** (`h3d.scene.Skin`): Manages live animation state, computes joint transformations, and renders skinned meshes.

The system transforms vertices by blending multiple bone influences per vertex, allowing smooth deformation during animation. Joint transformations are computed hierarchically, uploaded to the GPU via shader uniforms, and applied in the vertex shader.

**Sources:** [h3d/anim/Skin.hx:1-395](), [h3d/scene/Skin.hx:1-624]()

---

## Core Architecture

The relationship between the static skeletal definition and the runtime scene representation is managed by `h3d.scene.Skin`, which bridges the `h3d.anim.Skin` data with the rendering pipeline.

Title: Skeletal Animation System Architecture
```mermaid
graph TB
    subgraph "Data Layer (h3d.anim.Skin)"
        SkinData["Skin<br/>Skeletal Data Container"]
        Joint["Joint<br/>Bone Definition"]
        DynamicJoint["DynamicJoint<br/>Physics-Enabled Bone"]
        
        SkinData -->|"rootJoints<br/>namedJoints<br/>allJoints"| Joint
        Joint -->|extends| DynamicJoint
        Joint -->|"parent/subs<br/>hierarchy"| Joint
        
        SkinData -->|"vertexJoints<br/>vertexWeights<br/>bonesPerVertex"| VertexBinding["Vertex → Joint Bindings"]
    end
    
    subgraph "Runtime Layer (h3d.scene.Skin)"
        SkinMesh["Skin<br/>Skinned Mesh Object"]
        JointData["JointData<br/>Runtime Joint State"]
        DynamicJointData["DynamicJointData<br/>Physics State"]
        RuntimeJoint["Joint<br/>Scene Graph Accessor"]
        
        SkinMesh -->|"jointsData[]"| JointData
        JointData -->|extends| DynamicJointData
        SkinMesh -->|"getObjectByName()"| RuntimeJoint
        
        SkinMesh -->|"currentPalette[]<br/>Bone Matrices"| Palette["h3d.Matrix[]"]
    end
    
    subgraph "Rendering"
        SkinShader["h3d.shader.SkinBase<br/>GPU Skinning Shader"]
        Primitive["h3d.prim.HMDModel<br/>Mesh Geometry"]
    end
    
    SkinData -.->|"makeRuntimeData()"| JointData
    SkinMesh -->|"skinData"| SkinData
    SkinMesh -->|"primitive"| Primitive
    SkinMesh -->|"skinShader"| SkinShader
    Palette -->|"bonesMatrixes"| SkinShader
    
    Animation["h3d.anim.Animation"]
    Animation -->|"updates"| JointData
    JointData -->|"currentRelPos"| Palette
```

**Sources:** [h3d/anim/Skin.hx:1-40](), [h3d/scene/Skin.hx:317-623](), [h3d/scene/Skin.hx:71-81](), [h3d/scene/Skin.hx:119-138]()

---

## Joint Hierarchy and Data Structures

### Joint Definition (h3d.anim.Skin.Joint)

The `Joint` class defines a single bone in the skeleton. Each joint stores its bind pose transformation and hierarchy relationships.

| Property | Type | Description |
| :--- | :--- | :--- |
| `index` | `Int` | Unique index in `allJoints` array. |
| `name` | `String` | Joint name for lookup via `namedJoints`. |
| `bindIndex` | `Int` | Index in `boundJoints` array (joints with vertex weights). |
| `splitIndex` | `Int` | Index within split group (for palette splitting). |
| `defMat` | `h3d.Matrix` | Default bone transformation in local space. |
| `transPos` | `h3d.Matrix` | Inverse bind pose matrix (transforms from world to bone space). |
| `parent` | `Joint` | Parent joint in hierarchy (null for root joints). |
| `subs` | `Array<Joint>` | Child joints. |
| `follow` | `Joint` | Joint to follow instead of parent (for attachment points). |
| `retargetAnim` | `Bool` | Use bind pose translation during animation (for skeleton retargeting). |

**Sources:** [h3d/anim/Skin.hx:3-39]()

### Runtime Joint State (h3d.scene.Skin.JointData)

The `JointData` class stores the current transformation state computed during animation playback.

| Property | Type | Description |
| :--- | :--- | :--- |
| `currentRelPos` | `h3d.Matrix` | Current relative transformation (null uses `defMat`). |
| `currentAbsPos` | `h3d.Matrix` | Current absolute world-space transformation. |
| `additivePose` | `h3d.Matrix` | Additional transformation applied after animation. |
| `targetMat` | `h3d.Matrix` | Target position for dynamic joint interpolation. |
| `originMat` | `h3d.Matrix` | Origin position for dynamic joint interpolation. |

The `sync()` method [h3d/scene/Skin.hx:83-115]() computes joint transformations:

1.  Retrieve relative transformation: `currentRelPos` or `defMat` (with optional retargeting).
2.  Multiply by parent's `currentAbsPos` to get absolute transformation.
3.  Apply `additivePose` if present.
4.  Multiply by `transPos` to compute final palette entry.

**Sources:** [h3d/scene/Skin.hx:71-116]()

---

## Vertex Skinning

### Binding Data

The `h3d.anim.Skin` class stores vertex-to-joint bindings. This data is used by `h3d.prim.HMDModel` to prepare the vertex buffers for the GPU.

Title: Vertex Joint and Weight Mapping
```mermaid
graph LR
    subgraph "Per-Vertex Data"
        V0["Vertex 0"]
        V1["Vertex 1"]
        V2["Vertex 2"]
    end
    
    subgraph "Joints Array (vertexJoints)"
        J00["Joint Index"]
        J01["Joint Index"]
        J02["Joint Index"]
        J03["Joint Index"]
        J10["..."]
    end
    
    subgraph "Weights Array (vertexWeights)"
        W00["Weight"]
        W01["Weight"]
        W02["Weight"]
        W03["Weight"]
        W10["..."]
    end
    
    V0 -->|"bonesPerVertex = 4"| J00
    V0 --> J01
    V0 --> J02
    V0 --> J03
    
    J00 -.->|"same index"| W00
    J01 -.-> W01
    J02 -.-> W02
    J03 -.-> W03
    
    V1 --> J10
    V1 --> W10
```

*   `vertexJoints`: Flattened array of joint indices (`vertexCount * bonesPerVertex`).
*   `vertexWeights`: Flattened array of weights (same size, normalized per vertex).
*   `bonesPerVertex`: Number of bone influences per vertex (typically 4).

**Sources:** [h3d/anim/Skin.hx:89-119](), [h3d/anim/Skin.hx:145-175]()

### GPU Skinning

The transformation is computed in the vertex shader via `h3d.shader.SkinBase`. The `h3d.scene.Skin` class ensures that the `bonesMatrixes` uniform is updated with the `currentPalette` data before drawing [h3d/scene/Skin.hx:455-488]().

1.  For each vertex, read up to `bonesPerVertex` joint indices and weights.
2.  Look up bone matrices from `bonesMatrixes` uniform array.
3.  Blend transformations: `finalTransform = Σ(weight[i] × boneMatrix[jointIndex[i]])`.
4.  Transform vertex position and normal by `finalTransform`.

**Sources:** [h3d/scene/Skin.hx:455-488](), [h3d/prim/HMDModel.hx:76-78]()

---

## Joint Transformation Pipeline

The synchronization process updates the absolute matrices of every joint in the hierarchy, ensuring that parent transforms propagate to children.

Title: Runtime Joint Synchronization Flow
```mermaid
graph TB
    subgraph "Animation System"
        AnimUpdate["Animation.update()<br/>Updates currentRelPos"]
    end
    
    subgraph "Synchronization (syncJoints)"
        CheckUpdate["jointsUpdated flag<br/>or forceJointsUpdateOnFrame"]
        
        IterateJoints["For each joint in allJoints"]
        
        SyncJoint["JointData.sync()"]
        
        GetRelPos["Get relative transform:<br/>currentRelPos ?? defMat"]
        
        CheckRetarget{"retargetAnim &&<br/>enableRetargeting"}
        
        ApplyRetarget["Replace translation with<br/>defMat translation"]
        
        MultiplyParent["Multiply by parent's<br/>currentAbsPos"]
        
        CheckAdditive{"additivePose != null"}
        
        ApplyAdditive["Multiply by additivePose"]
        
        ComputePalette["Multiply by transPos<br/>→ currentPalette[bindIndex]"]
        
        UpdateShader["Update skinShader.bonesMatrixes"]
    end
    
    AnimUpdate --> CheckUpdate
    CheckUpdate -->|"needs update"| IterateJoints
    IterateJoints --> SyncJoint
    SyncJoint --> GetRelPos
    GetRelPos --> CheckRetarget
    CheckRetarget -->|"yes"| ApplyRetarget
    CheckRetarget -->|"no"| MultiplyParent
    ApplyRetarget --> MultiplyParent
    MultiplyParent --> CheckAdditive
    CheckAdditive -->|"yes"| ApplyAdditive
    CheckAdditive -->|"no"| ComputePalette
    ApplyAdditive --> ComputePalette
    ComputePalette --> UpdateShader
    
    UpdateShader --> GPU["GPU Rendering<br/>Vertex Shader Skinning"]
```

**Sources:** [h3d/scene/Skin.hx:519-548](), [h3d/scene/Skin.hx:83-115]()

---

## Dynamic Joint Physics

### Overview

`DynamicJoint` extends `Joint` with physics-based secondary animation. This enables realistic movement of hair, cloth, tails, and other deformable elements that respond to character motion. Simulation parameters can be loaded via `ModelDatabase` from `model.props` [h3d/prim/ModelDatabase.hx:159-209]().

**Sources:** [h3d/anim/Skin.hx:41-69](), [h3d/scene/Skin.hx:118-315](), [h3d/prim/ModelDatabase.hx:159-209]()

### Physics Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `globalForce` | `h3d.Vector` | External force applied to joint (e.g., gravity). |
| `resistance` | `Float` | How much the joint resists external forces (0-1). |
| `damping` | `Float` | Inertia attenuation (0-1, higher = more friction). |
| `stiffness` | `Float` | How strongly joint returns to animated position (0-1). |
| `slackness` | `Float` | How much the joint can stretch from parent (0-1). |
| `lockAxis` | `h3d.Vector` | Per-axis locking (1 = locked, 0 = free). |

**Sources:** [h3d/anim/Skin.hx:41-58]()

### Simulation Algorithm

Dynamic joints are updated using a fixed timestep (`FIXED_DT = 1/60`) with accumulator-based time stepping [h3d/scene/Skin.hx:318-540]().

Title: Dynamic Joint Physics Simulation
```mermaid
graph TB
    Start["Accumulate dt"] --> CheckTime{"accumulator ≥<br/>FIXED_DT?"}
    
    CheckTime -->|"yes"| ApplyForce["Apply Global Force<br/>speed += globalForce × (1 - resistance)"]
    CheckTime -->|"no"| Interpolate
    
    ApplyForce --> ApplyDamping["Apply Damping<br/>speed *= (1 - damping)"]
    
    ApplyDamping --> Integrate["Integrate Position<br/>newPos = oldPos + speed × dt"]
    
    Integrate --> ApplyStiffness["Apply Stiffness<br/>lerp toward animated position"]
    
    ApplyStiffness --> ApplySlackness["Apply Slackness<br/>maintain parent distance"]
    
    ApplySlackness --> ApplyLocks["Apply Axis Locks<br/>restrict movement"]
    
    ApplyLocks --> UpdateSpeed["Update speed<br/>from position delta"]
    
    UpdateSpeed --> ComputeRotation["Parent Rotation<br/>orient toward children"]
    
    ComputeRotation --> StoreTarget["Store targetMat"]
    
    StoreTarget --> Interpolate["Interpolate<br/>lerp(originMat, targetMat, alpha)"]
    
    Interpolate --> UpdatePalette["Update Palette Entry"]
```

**Sources:** [h3d/scene/Skin.hx:210-273](), [h3d/scene/Skin.hx:274-294]()

### Parent Rotation Computation

For joints with a single dynamic child, the parent automatically orients toward the child to maintain realistic deformation [h3d/scene/Skin.hx:274-294]().

1.  Compute expected direction from `child.defMat` (bind pose).
2.  Compute actual direction from `childData.relPos` (physics result).
3.  Create rotation quaternion to align expected with actual.
4.  Apply rotation to parent's `currentAbsPos`.

**Sources:** [h3d/scene/Skin.hx:274-294]()

---

## Palette Splitting

### Problem

Modern GPUs limit uniform array sizes. A bone matrix requires 12 floats (3×4 matrix), so skeletons with many bones may exceed uniform limits.

**Sources:** [h3d/scene/Skin.hx:455-488]()

### Solution

The `split()` method [h3d/anim/Skin.hx:226-392]() divides the mesh into groups where each group uses at most `maxBones` joints.

Title: Palette Splitting Logic
```mermaid
graph TB
    subgraph "Analysis Phase"
        BuildPermutations["Build Permutations<br/>For each triangle, list required joints"]
        
        FindDuplicates["Find Duplicate Permutations<br/>Triangles with same joint set"]
        
        MergeSubsets["Merge Subsets<br/>If permutation A ⊂ B, merge into B"]
    end
    
    subgraph "Optimization Phase"
        FindBestMatch["Heuristic Search<br/>Find best permutation pair to merge"]
        
        CheckLimit{"Combined joints<br/>≤ maxBones?"}
        
        MergePair["Merge Triangle Lists<br/>Union joint sets"]
        
        RepeatMerge{"More merges<br/>possible?"}
    end
    
    subgraph "Assignment Phase"
        AssignSplitIndex["Assign Split Index<br/>Each joint → slot [0, maxBones)"]
        
        RebuildJointLists["Rebuild Joint Lists<br/>One list per split group"]
        
        RemapVertices["Remap Vertex Indices<br/>Use splitIndex instead of bindIndex"]
    end
    
    BuildPermutations --> FindDuplicates
    FindDuplicates --> MergeSubsets
    MergeSubsets --> FindBestMatch
    FindBestMatch --> CheckLimit
    CheckLimit -->|"yes"| MergePair
    CheckLimit -->|"no"| FindBestMatch
    MergePair --> RepeatMerge
    RepeatMerge -->|"yes"| FindBestMatch
    RepeatMerge -->|"no"| AssignSplitIndex
    AssignSplitIndex --> RebuildJointLists
    RebuildJointLists --> RemapVertices
```

**Sources:** [h3d/anim/Skin.hx:226-392]()

### Runtime Usage

When `splitJoints` is set:

1.  `emit()` loops through split groups [h3d/scene/Skin.hx:576-581]().
2.  For each group, emits with specific material index.
3.  `draw()` selects appropriate split palette [h3d/scene/Skin.hx:614-621]().
4.  `primitive.selectMaterial()` configures geometry for split.
5.  Shader receives only joints needed for current split.

**Sources:** [h3d/scene/Skin.hx:570-622]()

---

## Skeleton Retargeting

### Purpose

Retargeting allows animations created for one skeleton to be played on a different skeleton with different proportions (e.g., tall character animation on short character).

**Sources:** [h3d/scene/Skin.hx:90-96](), [h3d/scene/Skin.hx:336-337]()

### Mechanism

For each joint with `retargetAnim = true`:

1.  Animation provides rotation and translation in `currentRelPos`.
2.  During sync, replace translation with bind pose translation from `defMat` [h3d/scene/Skin.hx:90-96]().
3.  Keep rotation from animation.
4.  Result: Maintains target skeleton's proportions while using source animation's motion.

Enable/disable via `Skin.enableRetargeting` property.

**Sources:** [h3d/anim/Skin.hx:18-22](), [h3d/scene/Skin.hx:90-96]()

---

## Animation Integration

### Object-Level Animation

The base `h3d.scene.Object` class provides animation support. Animation instances are bound to objects via `bind()` [h3d/anim/Animation.hx:232-260]().

| Property/Method | Description |
| :--- | :--- |
| `currentAnimation` | Currently playing animation instance. |
| `playAnimation(a)` | Create instance from animation and play it. |
| `switchToAnimation(a)` | Switch to pre-created animation instance. |
| `stopAnimation(recursive)` | Stop current animation (optionally on children too). |
| `defaultTransform` | Additional transform applied before local transform. |
| `alwaysSyncAnimation` | Sync animation even when culled/invisible. |

**Sources:** [h3d/scene/Object.hx:75-314](), [h3d/anim/Animation.hx:232-260]()

### Synchronization Flow

During `syncRec()` [h3d/scene/Object.hx:783-853]():

1.  Update animation: `currentAnimation.update(dt)` consumes time, triggers events.
2.  Sync animation: `currentAnimation.sync()` applies joint transformations.
3.  Only syncs if visible/not culled, unless `alwaysSyncAnimation = true`.
4.  Animation sets `currentRelPos` on `JointData` instances.
5.  Later, `Skin.syncJoints()` computes final transformations.

**Sources:** [h3d/scene/Object.hx:786-794](), [h3d/scene/Skin.hx:511-515]()

---

## Joint Access and Manipulation

### Accessing Joints

The `Skin.getObjectByName()` method [h3d/scene/Skin.hx:392-405]() creates temporary `Joint` objects for accessing joints as scene objects.

```haxe
var skin : h3d.scene.Skin = ...;
var headJoint : h3d.scene.Object = skin.getObjectByName("head");
// headJoint.getAbsPos() returns joint's world transformation
```

These `Joint` objects:
*   Act as scene graph nodes but aren't persistent.
*   Share transformation matrices with actual joint data.
*   Support `syncPos()` to update joint transformation.
*   Enable `follow` attachments and `localToGlobal()` conversions.

**Sources:** [h3d/scene/Skin.hx:6-68](), [h3d/scene/Skin.hx:392-405]()

### Direct Manipulation

Modify joint transformations via:

```haxe
// Get current relative position (or null if using default)
var relPos = skin.getJointRelPosition("armJoint");

// Set new relative position
var newTransform = new h3d.Matrix();
newTransform.initRotation(...);
skin.setJointRelPosition("armJoint", newTransform);

// Set additive pose (applied after animation)
skin.setJointRelPosition("armJoint", additiveTransform, true);
```

**Sources:** [h3d/scene/Skin.hx:437-453]()

---

## Motion Blur Support

### Previous Frame Tracking

To support temporal effects like motion blur and TAA, the system tracks previous frame joint transformations.

| Property | Description |
| :--- | :--- |
| `prevPalette` | Previous frame bone matrices. |
| `prevSplitPalette` | Previous frame split palettes. |
| `prevJointsFrame` | Frame number of last update. |
| `skinShader.calcPrevPos` | Enable previous position calculation. |
| `skinShader.prevBonesMatrixes` | Previous frame matrices for shader. |

**Sources:** [h3d/scene/Skin.hx:324-328](), [h3d/scene/Skin.hx:550-568]()

### Update Logic

The `syncPrevJoints()` method [h3d/scene/Skin.hx:550-568]():

1.  Checks if velocity computation is enabled via `computeVelocity()`.
2.  Allocates `prevPalette` arrays on first use.
3.  Copies current palette to previous palette once per frame.
4.  Updates shader's `prevBonesMatrixes` uniform.

Called automatically during `syncJoints()` when motion blur is active.

**Sources:** [h3d/scene/Skin.hx:524-534](), [h3d/scene/Skin.hx:550-568]()

---

## Bounds Calculation

### Skeletal Bounds

The `addBoundsRec()` override [h3d/scene/Skin.hx:352-379]() computes bounds from joint positions.

1.  Sync joints to get current transformations.
2.  Load vertex weights if not already loaded.
3.  For each joint with `offsetRay ≥ 0`:
    *   Transform min/max offset points by joint's palette matrix.
    *   Add sphere bounds at each point with radius `offsetRay`.
4.  Scale offset ray by object's absolute scale.

This provides a tight bounding volume that follows skeleton deformation.

**Sources:** [h3d/scene/Skin.hx:352-379]()

---

## Class Hierarchy

Title: Skeletal Animation Class Hierarchy
```mermaid
graph TB
    subgraph "Scene Graph"
        Object["h3d.scene.Object"]
        Mesh["h3d.scene.Mesh"]
        MultiMaterial["h3d.scene.MultiMaterial"]
        Skin["h3d.scene.Skin"]
        
        Object -->|extends| Mesh
        Mesh -->|extends| MultiMaterial
        MultiMaterial -->|extends| Skin
    end
    
    subgraph "Data Structures"
        AnimSkin["h3d.anim.Skin"]
        AnimJoint["h3d.anim.Joint"]
        AnimDynamicJoint["h3d.anim.DynamicJoint"]
        
        JointData["h3d.scene.Skin.JointData"]
        DynamicJointData["h3d.scene.Skin.DynamicJointData"]
        RuntimeJoint["h3d.scene.Skin.Joint"]
        
        AnimJoint -->|extends| AnimDynamicJoint
        JointData -->|extends| DynamicJointData
        RuntimeJoint -->|extends| Object
    end
    
    subgraph "Shaders"
        SkinBase["h3d.shader.SkinBase"]
    end
    
    Skin -.->|"skinData"| AnimSkin
    AnimSkin -->|"allJoints[]"| AnimJoint
    Skin -->|"jointsData[]"| JointData
    AnimJoint -.->|"makeRuntimeData()"| JointData
    Skin -->|"skinShader"| SkinBase
```

**Sources:** [h3d/scene/Object.hx:66](), [h3d/scene/Mesh.hx:7](), [h3d/scene/Skin.hx:317](), [h3d/anim/Skin.hx:3-69](), [h3d/anim/Skin.hx:89]()

---

# Page: PBR Rendering

# PBR Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/impl/RendererFX.hx
- h3d/mat/PbrMaterialSetup.hx
- h3d/pass/CascadeShadowMap.hx
- h3d/pass/CubeShadowMap.hx
- h3d/pass/DefaultShadowMap.hx
- h3d/pass/DirShadowMap.hx
- h3d/pass/PointShadowMap.hx
- h3d/pass/Shadows.hx
- h3d/pass/SpotShadowMap.hx
- h3d/scene/Light.hx
- h3d/scene/LightSystem.hx
- h3d/scene/fwd/DirLight.hx
- h3d/scene/fwd/Renderer.hx
- h3d/scene/pbr/Decal.hx
- h3d/scene/pbr/DirLight.hx
- h3d/scene/pbr/Environment.hx
- h3d/scene/pbr/Light.hx
- h3d/scene/pbr/LightBuffer.hx
- h3d/scene/pbr/LightSystem.hx
- h3d/scene/pbr/PointLight.hx
- h3d/scene/pbr/Renderer.hx
- h3d/scene/pbr/SpotLight.hx
- h3d/shader/BaseMesh.hx
- h3d/shader/CascadeShadow.hx
- h3d/shader/ColorSpaces.hx
- h3d/shader/DirShadow.hx
- h3d/shader/PointLight.hx
- h3d/shader/PointShadow.hx
- h3d/shader/Shadow.hx
- h3d/shader/SpotShadow.hx
- h3d/shader/VolumeDecal.hx
- h3d/shader/pbr/AlphaMask.hx
- h3d/shader/pbr/BRDF.hx
- h3d/shader/pbr/CubeLod.hx
- h3d/shader/pbr/DefaultForward.hx
- h3d/shader/pbr/Distortion.hx
- h3d/shader/pbr/GammaCorrect.hx
- h3d/shader/pbr/Lighting.hx
- h3d/shader/pbr/PropsDefinition.hx
- h3d/shader/pbr/PropsImport.hx
- h3d/shader/pbr/PropsTexture.hx
- h3d/shader/pbr/PropsValues.hx
- h3d/shader/pbr/StrengthValues.hx
- h3d/shader/pbr/ToneMapping.hx
- h3d/shader/pbr/VolumeDecal.hx

</details>



This document describes the physically-based rendering (PBR) pipeline in Heaps.io, including deferred rendering, environment-based image-based lighting (IBL), tonemapping, and post-processing. The PBR renderer provides realistic material representation through metallic-roughness workflow and supports various display modes for debugging and development.

For information about the basic 3D rendering pipeline and scene management, see [Scene Management](#5.1). For skeletal animation support in PBR materials, see [Skeletal Animation](#5.3).

---

## System Architecture

The PBR rendering system is built around a deferred rendering architecture that separates geometry rendering from lighting calculations. The pipeline uses Multiple Render Targets (MRT) to store material properties in a G-buffer, then applies lighting in screen-space passes.

### Core Components

```mermaid
graph TB
    Renderer["h3d.scene.pbr.Renderer<br/>Main PBR Pipeline"]
    Environment["h3d.scene.pbr.Environment<br/>IBL Environment Maps"]
    Output["h3d.pass.Output<br/>MRT Definitions"]
    LightBuffer["h3d.scene.pbr.LightBuffer<br/>Forward Light Management"]
    
    subgraph "Lighting Shaders"
        IndirectShader["h3d.shader.pbr.Lighting.Indirect<br/>Environment Lighting"]
        DirectShader["h3d.shader.pbr.Lighting.Direct<br/>Direct Lighting"]
        ForwardShader["h3d.shader.pbr.DefaultForward<br/>Forward Lighting"]
        PropsImport["h3d.shader.pbr.PropsImport<br/>G-Buffer Sampling"]
    end
    
    subgraph "Shadow Mapping"
        Shadows["h3d.pass.Shadows<br/>Base Shadow Pass"]
        CascadeShadow["h3d.pass.CascadeShadowMap<br/>Directional CSM"]
        PointShadow["h3d.pass.PointShadowMap<br/>Cube Shadow"]
        SpotShadow["h3d.pass.SpotShadowMap<br/>Spot Shadow"]
    end
    
    subgraph "Material Properties"
        PropsTexture["h3d.shader.pbr.PropsTexture<br/>Texture-based Props"]
        PropsValues["h3d.shader.pbr.PropsValues<br/>Uniform Props"]
        PropsDefinition["h3d.shader.pbr.PropsDefinition<br/>Base Definitions"]
    end
    
    subgraph "Post-Processing"
        ToneMapping["h3d.shader.pbr.ToneMapping<br/>HDR to LDR"]
        Slides["h3d.shader.pbr.Slides<br/>Debug Visualization"]
        FXAA["h3d.pass.FXAA<br/>Anti-aliasing"]
    end
    
    Renderer --> Output
    Renderer --> Environment
    Renderer --> IndirectShader
    Renderer --> DirectShader
    Renderer --> PropsImport
    Renderer --> ToneMapping
    
    LightBuffer --> ForwardShader
    
    IndirectShader --> PropsDefinition
    DirectShader --> PropsDefinition
    ForwardShader --> PropsDefinition
    PropsImport --> PropsDefinition
    
    Shadows --> CascadeShadow
    Shadows --> PointShadow
    Shadows --> SpotShadow
```

**Sources:** [h3d/scene/pbr/Renderer.hx:64-159](), [h3d/scene/pbr/Environment.hx:212-244](), [h3d/shader/pbr/Lighting.hx:3-151](), [h3d/scene/pbr/LightBuffer.hx:5-27]()

---

## Deferred Rendering Pipeline

The PBR renderer uses a deferred rendering approach where geometry is rendered to a G-buffer containing material properties, followed by lighting passes that operate in screen-space.

### G-Buffer Layout

The G-buffer consists of multiple render targets storing different material properties:

| Render Target | Format | Contents |
|--------------|--------|----------|
| `textures.albedo` | RGBA8 | Base color (RGB), alpha |
| `textures.normal` | RGBA16F or RGB10A2 | World-space normal (XYZ), alpha |
| `textures.pbr` | RGBA8 or RGBA16F | Metalness (R), Roughness (G), Occlusion (B), alpha |
| `textures.other` | RGBA16F | Emissive (R), Custom1 (G), Custom2 (B), alpha |
| `textures.depth` | R32F | Scene depth |
| `textures.hdr` | RGBA16F or RGB10A2 | HDR color accumulation |
| `textures.ldr` | RGBA8 | Tonemapped LDR output |
| `textures.velocity` | RG16F | Motion vectors (optional) |

**Note:** When `MRT_low` is defined, a reduced G-buffer layout is used where PBR properties and emissive are packed together. [h3d/scene/pbr/Renderer.hx:116-127]()

**Sources:** [h3d/scene/pbr/Renderer.hx:83-94](), [h3d/scene/pbr/Renderer.hx:500-512]()

### Output Definitions

The renderer defines multiple `h3d.pass.Output` configurations for different rendering passes:

```mermaid
graph LR
    subgraph "Pass Outputs"
        DefaultOutput["output<br/>Main G-Buffer Pass"]
        DecalsOutput["decalsOutput<br/>Decal Pass"]
        ColorDepthOutput["colorDepthOutput<br/>Forward Pass"]
        DefaultPass["defaultPass<br/>Post-Processing"]
    end
    
    DefaultOutput -->|"albedo, normal<br/>pbr, other<br/>depth, velocity"| GBuffer["G-Buffer<br/>Textures"]
    DecalsOutput -->|"blended properties<br/>with strength"| GBuffer
    ColorDepthOutput -->|"color + depth"| HDR["textures.hdr"]
    DefaultPass -->|"overlay passes"| HDR
```

**Sources:** [h3d/scene/pbr/Renderer.hx:116-146](), [h3d/scene/pbr/Renderer.hx:175-189]()

---

## Shadow Mapping System

Heaps PBR supports several shadow mapping techniques depending on light type and performance requirements.

### Shadow Pass Hierarchy

```mermaid
graph TD
    Shadows["h3d.pass.Shadows<br/>Base Class"]
    DirShadow["h3d.pass.DirShadowMap<br/>Directional Shadows"]
    CascadeShadow["h3d.pass.CascadeShadowMap<br/>CSM Shadows"]
    CubeShadow["h3d.pass.CubeShadowMap<br/>Cube Shadows"]
    PointShadow["h3d.pass.PointShadowMap<br/>Point Light Shadows"]
    SpotShadow["h3d.pass.SpotShadowMap<br/>Spot Light Shadows"]

    Shadows --> DirShadow
    Shadows --> CubeShadow
    Shadows --> SpotShadow
    DirShadow --> CascadeShadow
    CubeShadow --> PointShadow
```

### Cascade Shadow Maps (CSM)
`h3d.pass.CascadeShadowMap` implements directional shadows with multiple cascades to maintain resolution over large distances.
- **Matrix Calculation**: `calcCascadeMatrices()` computes view-projection matrices for each cascade based on camera frustum splits. [h3d/pass/CascadeShadowMap.hx:76-208]()
- **Shader Integration**: `h3d.shader.CascadeShadow` handles sampling across cascades with transition blending. [h3d/pass/CascadeShadowMap.hx:225-236]()

### Point and Spot Shadows
- **Point Shadows**: Uses a cube map via `PointShadowMap`. It calculates world-space distance for depth comparison. [h3d/pass/PointShadowMap.hx:3-10]()
- **Spot Shadows**: Uses a standard 2D texture with a frustum-based camera projection. [h3d/pass/SpotShadowMap.hx:12-16]()

**Sources:** [h3d/pass/Shadows.hx:1-10](), [h3d/pass/CascadeShadowMap.hx:15-52](), [h3d/pass/PointShadowMap.hx:3-10](), [h3d/pass/SpotShadowMap.hx:3-16]()

---

## Environment-Based Lighting

The PBR renderer uses image-based lighting (IBL) to simulate global illumination from an environment map.

### Environment Class

The `h3d.scene.pbr.Environment` class manages environment maps and pre-computes the necessary data for IBL:

```mermaid
graph TB
    Source["source<br/>2D Panorama or Cube Map"]
    
    Convert["equiToCube()<br/>Convert to Cube Map"]
    
    Env["env<br/>Base Environment Cube"]
    
    Compute["compute()<br/>Pre-compute Irradiance"]
    
    subgraph "Pre-computed Maps"
        Diffuse["diffuse<br/>Diffuse Irradiance<br/>(size: diffSize)"]
        Specular["specular<br/>Specular Irradiance<br/>(size: specSize)<br/>Mip-mapped"]
        LUT["lut<br/>BRDF Integration LUT<br/>(128x128)"]
    end
    
    Source -->|"if panorama"| Convert
    Convert --> Env
    Source -->|"if cube"| Env
    
    Env --> Compute
    Compute --> Diffuse
    Compute --> Specular
    Compute --> LUT
```

**Sources:** [h3d/scene/pbr/Environment.hx:212-244](), [h3d/scene/pbr/Environment.hx:325-328]()

### Irradiance Computation Shaders
- **IrradShader**: Computes both diffuse (cosine-weighted) and specular (GGX importance sampling) irradiance maps. [h3d/scene/pbr/Environment.hx:41-114]()
- **IrradLut**: Generates the 2D lookup table for the split-sum approximation of the specular BRDF. [h3d/scene/pbr/Environment.hx:116-154]()

---

## Direct and Forward Lighting

### Light Management
`h3d.scene.pbr.LightBuffer` manages light data for the forward rendering path, packing light properties into a uniform buffer for the shader.
- **Sorting**: Lights are sorted by type and distance to the camera. [h3d/scene/pbr/LightBuffer.hx:90-118]()
- **Packing**: Directional, Point, and Spot lights are packed with specific stride sizes (3 for point, 8 for spot, 5 for directional). [h3d/scene/pbr/LightBuffer.hx:22-25]()

### Forward Shader
`h3d.shader.pbr.DefaultForward` implements the PBR lighting model for forward-rendered objects. It iterates through the `lightInfos` buffer and samples the appropriate shadow maps.
- **Shadow Evaluation**: Functions like `evaluateDirShadow`, `evaluatePointShadow`, and `evaluateSpotShadow` perform shadow map lookups. [h3d/shader/pbr/DefaultForward.hx:126-191]()
- **Lighting Model**: Uses `directLighting` which implements the Cook-Torrance BRDF. [h3d/shader/pbr/DefaultForward.hx:95-114]()

**Sources:** [h3d/scene/pbr/LightBuffer.hx:5-27](), [h3d/shader/pbr/DefaultForward.hx:3-114]()

---

## Decal System

The PBR system supports volume-based decals that can modify G-buffer properties.

### Decal Types
- **DecalOverlay**: Simple color/emissive decals. [h3d/shader/pbr/VolumeDecal.hx:67-126]()
- **DecalPBR**: Physically-based decals that can modify albedo, normal, and PBR properties (metalness/roughness) with independent strength factors. [h3d/shader/pbr/VolumeDecal.hx:128-216]()

### Implementation Details
Decals use the scene depth map to reconstruct world-space positions and project the decal volume.
- **Normal Fade**: Decals can be faded based on the angle between the surface normal and the decal projection axis. [h3d/shader/pbr/VolumeDecal.hx:37-42]()
- **Bounds Checking**: Pixels outside the decal's unit cube volume are discarded. [h3d/shader/pbr/VolumeDecal.hx:60-62]()

**Sources:** [h3d/shader/pbr/VolumeDecal.hx:4-65](), [h3d/shader/pbr/VolumeDecal.hx:128-216]()

---

## Post-Processing and Tonemapping

### Tonemapping Operators
The `h3d.shader.pbr.ToneMapping` shader converts HDR accumulation to LDR output.
- **Reinhard**: `color / (color + 1)`.
- **Filmic**: Uses a configurable cinematic curve with parameters `a, b, c, d, e`. [h3d/shader/pbr/ToneMapping.hx:37-41]()
- **Exposure**: Applied via `color *= exp(exposure)`. [h3d/shader/pbr/ToneMapping.hx:172-173]()

### Post-Processing Pipeline
The renderer orchestrates the final steps in `endPbr()`:
1. Tonemapping from HDR to LDR.
2. FXAA (Fast Approximate Anti-Aliasing) on the LDR buffer.
3. Final output to the screen.

**Sources:** [h3d/shader/pbr/ToneMapping.hx:1-41](), [h3d/scene/pbr/Renderer.hx:75-79]()

---

## Display and Debug Modes

The PBR renderer includes several modes for analyzing the scene:

| Mode | Role | Implementation |
|------|------|----------------|
| `Pbr` | Full PBR display | Default pipeline |
| `Env` | Ambient only | Albedo set to 0x808080 |
| `MatCap` | Reflection test | Albedo 0x808080, Roughness 0, Metalness 1 |
| `Debug` | G-Buffer inspection | `h3d.shader.pbr.Slides` |
| `Performance` | Overdraw/Light count | `h3d.shader.pbr.PerformanceViewer` |

**Sources:** [h3d/scene/pbr/Renderer.hx:8-26](), [h3d/scene/pbr/Renderer.hx:73-86]()

---

# Page: Instanced Rendering

# Instanced Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/GPUCounter.hx
- h3d/Indexes.hx
- h3d/col/FPoint.hx
- h3d/col/Frustum.hx
- h3d/col/OrientedBounds.hx
- h3d/impl/InstanceBuffer.hx
- h3d/impl/NullDriver.hx
- h3d/mat/BigTexture.hx
- h3d/mat/TextureChannels.hx
- h3d/prim/BatchPrimitive.hx
- h3d/prim/BigPrimitive.hx
- h3d/prim/Instanced.hx
- h3d/prim/MeshPrimitive.hx
- h3d/scene/Batcher.hx
- h3d/scene/GPUMeshBatch.hx
- h3d/scene/Graphics.hx
- h3d/scene/MeshBatch.hx
- h3d/scene/World.hx
- h3d/shader/HZB.hx
- h3d/shader/InstanceIndirect.hx
- h3d/shader/pbr/SSR.hx

</details>



Instanced rendering allows drawing multiple copies of the same mesh in a single draw call, with each instance having unique per-instance parameters such as position, color, or texture. This technique dramatically reduces draw call overhead when rendering many similar objects like trees, rocks, particles, or crowds.

This document covers the CPU-based `MeshBatch` and GPU-driven `GPUMeshBatch` systems. For general 3D scene management, see [Scene Management](#5.1). For skeletal animation with instancing, see [Skeletal Animation](#5.3).

## Overview

The instancing system provides two main implementations:

| Class | Purpose | Performance Characteristics |
|-------|---------|----------------------------|
| `MeshBatch` | CPU-based instancing with per-instance parameters | Good for moderate instance counts (hundreds to low thousands) |
| `GPUMeshBatch` | GPU-driven culling and LOD selection | Excellent for high instance counts (thousands to millions) |

Both classes extend `h3d.scene.MultiMaterial` and integrate with the shader compilation system to generate optimized batch shaders that read per-instance data from GPU buffers.

Sources: [h3d/scene/MeshBatch.hx:1-20](), [h3d/scene/GPUMeshBatch.hx:1-43]()

## MeshBatch Architecture

```mermaid
graph TB
    subgraph "Scene Graph Integration"
        MultiMaterial["h3d.scene.MultiMaterial"]
        MeshBatch["h3d.scene.MeshBatch"]
        MultiMaterial --> MeshBatch
    end
    
    subgraph "Core Components"
        Instanced["h3d.prim.Instanced<br/>Primitive wrapper"]
        BatchData["h3d.scene.MeshBatch.BatchData<br/>Per-pass shader data"]
        InstancedParams["hxsl.Cache.BatchInstanceParams<br/>Per-instance config"]
    end
    
    subgraph "Buffer Management"
        FloatBuffer["hxd.FloatBuffer<br/>CPU instance data"]
        GPUBuffer["h3d.Buffer<br/>GPU instance buffer"]
        InstanceBuffer["h3d.impl.InstanceBuffer<br/>Indirect draw commands"]
    end
    
    subgraph "Shader Pipeline"
        ShaderList["hxsl.ShaderList"]
        Cache["hxsl.Cache"]
        BatchShader["BatchShader<br/>Compiled batch shader"]
    end
    
    MeshBatch --> Instanced
    MeshBatch --> BatchData
    MeshBatch --> InstancedParams
    
    BatchData --> FloatBuffer
    FloatBuffer --> GPUBuffer
    
    MeshBatch --> InstanceBuffer
    
    ShaderList --> Cache
    Cache --> BatchShader
    BatchShader --> BatchData
```

**MeshBatch Core Workflow**

Sources: [h3d/scene/MeshBatch.hx:20-84](), [h3d/scene/MeshBatch.hx:156-186]()

### Basic Usage Pattern

The typical workflow for using `MeshBatch`:

1. Create `MeshBatch` with primitive and material. [h3d/scene/MeshBatch.hx:75-83]()
2. Call `begin(emitCountTip)` to start batching. [h3d/scene/MeshBatch.hx:156-186]()
3. For each instance:
   - Set shader parameters on materials.
   - Optionally set `worldPosition` for custom transforms. [h3d/scene/MeshBatch.hx:49]()
   - Call `emitInstance()`. [h3d/scene/MeshBatch.hx:386-439]()
4. Rendering system automatically calls `sync()` which calls `flush()`. [h3d/scene/MeshBatch.hx:369-384]()

### Instance Data Flow

```mermaid
graph LR
    subgraph "CPU Side"
        ShaderParams["hxsl.Shader.params<br/>on material"]
        SyncData["syncData()<br/>Extract per-instance values"]
        FloatBuffer["hxd.FloatBuffer<br/>CPU staging buffer"]
    end
    
    subgraph "Upload"
        Flush["flush()<br/>Upload to GPU"]
    end
    
    subgraph "GPU Side"
        GPUBuffer["h3d.Buffer<br/>Per-instance data"]
        BatchShader["BatchShader<br/>Reads from buffer"]
        Draw["Draw call with<br/>instancing"]
    end
    
    ShaderParams --> SyncData
    SyncData --> FloatBuffer
    FloatBuffer --> Flush
    Flush --> GPUBuffer
    GPUBuffer --> BatchShader
    BatchShader --> Draw
```

**Per-Instance Data Pipeline**

Sources: [h3d/scene/MeshBatch.hx:578-652](), [h3d/scene/MeshBatch.hx:480-572]()

### Configuration Flags

`MeshBatch` supports multiple configuration options via `MeshBatchFlag`:

| Flag | Purpose | Requirements |
|------|---------|--------------|
| `EnableStorageBuffer` | Use storage buffers instead of uniform buffers | Allows more instances (128M elements vs 4K). [h3d/scene/MeshBatch.hx:89-94]() |
| `EnableGpuUpdate` | Allow compute shaders to write instance data | Requires storage buffers. [h3d/scene/MeshBatch.hx:100-103]() |
| `ForceGpuUpdate` | Skip CPU data upload entirely | Requires GPU update enabled. [h3d/scene/MeshBatch.hx:109-113]() |
| `EnableSubMesh` | Support multiple sub-meshes per instance | Uses `primitiveSubMeshes` array. [h3d/scene/MeshBatch.hx:119-123]() |
| `EnableCpuLod` | Enable CPU-side LOD selection per instance | Requires storage buffers. [h3d/scene/MeshBatch.hx:132-141]() |
| `EnablePerInstanceTexture` | Enable bindless per-instance textures | Requires bindless texture support. [h3d/scene/MeshBatch.hx:128-130]() |

Sources: [h3d/scene/MeshBatch.hx:3-12]()

## Shader Compilation for Batching

The shader system generates specialized batch shaders that read per-instance data from GPU buffers.

```mermaid
graph TB
    subgraph "Input Shaders"
        MaterialShaders["Material shader list<br/>with per-instance params"]
    end
    
    subgraph "Batch Shader Generation"
        Cache["hxsl.Cache.makeBatchShader()"]
        CreateBatch["createBatchShader()"]
        DeclVars["Declare buffer variables:<br/>Batch_Buffer/Batch_StorageBuffer"]
        ExtractCode["Generate extraction code:<br/>read from buffer[offset]"]
    end
    
    subgraph "Generated Shader Structure"
        InitFunction["__init__vertex<br/>Calculate offset from InstanceID"]
        ParamFunction["__init__<br/>Extract per-instance params"]
        LocalVars["Local variables<br/>for each instance param"]
    end
    
    MaterialShaders --> Cache
    Cache --> CreateBatch
    CreateBatch --> DeclVars
    DeclVars --> ExtractCode
    ExtractCode --> InitFunction
    ExtractCode --> ParamFunction
    ParamFunction --> LocalVars
```

**Batch Shader Compilation Pipeline**

Sources: [hxsl/Cache.hx:612-633](), [hxsl/Cache.hx:644-991]()

### Storage Buffer vs Uniform Buffer

| Buffer Type | Max Size | Access Pattern | Use Case |
|-------------|----------|----------------|----------|
| Uniform Buffer | 4096 vec4s (`MAX_BUFFER_ELEMENTS`) | Fast, cached | Small to medium batches. [h3d/scene/MeshBatch.hx:26]() |
| Storage Buffer | 128M vec4s (`MAX_STORAGE_BUFFER_ELEMENTS`) | Slower, direct memory | Large batches, compute updates. [h3d/scene/MeshBatch.hx:27]() |

The choice is controlled by shader constants `Batch_UseStorage` and runtime branching in the batch shader. [h3d/scene/MeshBatch.hx:144-147]()

## GPU-Driven Instancing with GPUMeshBatch

`GPUMeshBatch` extends `MeshBatch` with GPU-based culling and LOD selection using compute shaders.

```mermaid
graph TB
    subgraph "CPU Side"
        EmitInstances["emitInstance()<br/>Record instance metadata"]
        UploadData["Upload instance transforms<br/>and sub-mesh indices"]
    end
    
    subgraph "Compute Shader Phase"
        ComputePass["h3d.shader.InstanceIndirect<br/>Compute shader"]
        ReadTransforms["Read modelView matrices"]
        FrustumCull["Frustum culling"]
        DistanceCull["Distance culling"]
        LODSelect["LOD selection<br/>based on screen ratio"]
        EmitCommands["Emit indirect draw commands"]
    end
    
    subgraph "Draw Phase"
        CommandBuffer["h3d.Buffer<br/>Indirect draw command buffer"]
        Counter["h3d.GPUCounter<br/>GPU atomic counter"]
        MultiDrawIndirect["engine.renderInstanced()"]
    end
    
    EmitInstances --> UploadData
    UploadData --> ComputePass
    ComputePass --> ReadTransforms
    ReadTransforms --> FrustumCull
    FrustumCull --> DistanceCull
    DistanceCull --> LODSelect
    LODSelect --> EmitCommands
    EmitCommands --> CommandBuffer
    EmitCommands --> Counter
    CommandBuffer --> MultiDrawIndirect
    Counter --> MultiDrawIndirect
```

**GPU-Driven Rendering Pipeline**

Sources: [h3d/scene/GPUMeshBatch.hx:1-68](), [h3d/shader/InstanceIndirect.hx:122-171]()

### GPU Counter

The `GPUCounter` class manages atomic counters for tracking how many instances passed culling per material. [h3d/GPUCounter.hx:1-39]()

### LOD Selection

LOD selection on GPU uses screen space ratio calculated from the instance's distance to the camera and its bounding radius. [h3d/shader/InstanceIndirect.hx:101-120]()

## Batcher API

The `h3d.scene.Batcher` provides a higher-level API for batching multiple different objects that share vertex formats.

```mermaid
graph TB
    subgraph "Batcher Hierarchy"
        Batcher["h3d.scene.Batcher"]
        Batch["h3d.scene.Batch"]
        Batcher --> Batch
    end
    
    subgraph "Resource Management"
        BatchLibrary["h3d.scene.BatchLibrary"]
        BatchPrimitive["h3d.prim.BatchPrimitive"]
        BatchLibrary --> BatchPrimitive
    end
    
    subgraph "Instance Data"
        ObjectInstance["h3d.scene.ObjectInstance"]
        MeshInstance["h3d.scene.MeshInstance"]
        ObjectInstance --> MeshInstance
    end
    
    Batcher --> BatchLibrary
    Batcher --> ObjectInstance
    Batch --> BatchPrimitive
```

**Batcher System Architecture**

Sources: [h3d/scene/Batcher.hx:92-135](), [h3d/scene/Batcher.hx:18-67]()

### BatchLibrary and BatchPrimitive

*   **BatchLibrary**: Aggregates `BatchPrimitive` objects based on vertex format. [h3d/scene/Batcher.hx:18-67]()
*   **BatchPrimitive**: A large vertex/index buffer that merges multiple `HMDModel` primitives into one. [h3d/prim/BatchPrimitive.hx:67-100]()
*   **BigPrimitive**: A utility for creating primitives that exceed the 65K vertex limit of 16-bit index buffers by splitting them into multiple draw calls. [h3d/prim/BigPrimitive.hx:7-37]()

Sources: [h3d/prim/BatchPrimitive.hx:67-100](), [h3d/prim/BigPrimitive.hx:7-37]()

## Sub-Mesh Support

Sub-meshes allow a single instance to use different geometry parts.

```mermaid
graph TB
    subgraph "Data Structure"
        SubMesh["h3d.prim.BatchPrimitive.SubMesh"]
        SubPart["h3d.prim.BatchPrimitive.SubPart"]
        SubMesh --> SubPart
    end
    
    subgraph "CPU Side"
        EmitSubMesh["MeshBatch.emitSubMesh()"]
        FillIndirect["Fill indirect call buffers"]
    end
    
    subgraph "GPU Side"
        SubMeshesInfos["gpuSubMeshInfos buffer"]
        SubPartsInfos["gpuSubPartInfos buffer"]
    end
    
    EmitSubMesh --> SubMeshesInfos
    FillIndirect --> SubPartsInfos
```

**Sub-Mesh Architecture**

Sources: [h3d/prim/BatchPrimitive.hx:49-64](), [h3d/scene/MeshBatch.hx:821-838](), [h3d/scene/GPUMeshBatch.hx:87-103]()

### Memory Management

The system uses several optimization strategies:

| Component | Strategy | Purpose |
|-----------|----------|---------|
| Float buffers | `hxd.impl.Allocator` pooling | Reuse CPU staging buffers. [h3d/scene/MeshBatch.hx:172-181]() |
| GPU buffers | `UniformReadWrite` / `StorageBuffer` | Efficient instance data storage. [h3d/scene/MeshBatch.hx:89-94]() |
| Bounds | `h3d.col.Bounds` calculation | Recalculated during `emitInstance` if `calcBounds` is true. [h3d/scene/MeshBatch.hx:67]() |

Sources: [h3d/scene/MeshBatch.hx:152-154](), [h3d/scene/MeshBatch.hx:505-513]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/col/Cylinder.hx
- h3d/prim/ColliderData.hx
- hxd/Res.hx
- hxd/Save.hx
- hxd/fmt/fbx/BaseLibrary.hx
- hxd/fmt/fbx/HMDOut.hx
- hxd/fmt/hmd/Data.hx
- hxd/fmt/hmd/Dump.hx
- hxd/fmt/hmd/Reader.hx
- hxd/fmt/hmd/Writer.hx
- hxd/fmt/pak/FileSystem.hx
- hxd/fs/BytesFileSystem.hx
- hxd/fs/Convert.hx
- hxd/fs/EmbedFileSystem.hx
- hxd/fs/FileConverter.hx
- hxd/fs/FileEntry.hx
- hxd/fs/FileInput.hx
- hxd/fs/FileSystem.hx
- hxd/fs/LoadedBitmap.hx
- hxd/fs/LocalFileSystem.hx
- hxd/fs/MultiFileSystem.hx
- hxd/res/Any.hx
- hxd/res/EmbedOptions.hx
- hxd/res/FileTree.hx
- hxd/res/Gradients.hx
- hxd/res/Loader.hx
- hxd/res/Model.hx
- hxd/res/Resource.hx

</details>



Resource Management in the Heaps engine provides a unified system for loading, manipulating, and caching game assets such as textures, models, sounds, and other file-based resources. This system handles resource loading from various sources, automatic conversion between formats, and efficient resource caching.

## Overview

The Heaps resource management system provides a layer of abstraction that allows game code to work with assets regardless of their source location (filesystem, embedded resources, package files) or original format. It consists of several interconnected components:

```mermaid
flowchart TD
    subgraph "Resource Management System"
        FS["FileSystem Interface"] --> Entry["FileEntry Class"]
        Entry --> FI["FileInput"]
        FS --> Loader["Loader Class"]
        Loader --> Resource["Resource Classes"]
        FS --> FC["FileConverter"]
        FC --> Conv["Convert System"]
    end

    Game["Game Code"] --> Loader
    Game --> Resource
    
    subgraph "File Sources"
        Local["Local Files"]
        Embed["Embedded Resources"]
        Pak["Pak Archives"]
        Bytes["Memory/Bytes"]
    end
    
    Local --> FS
    Embed --> FS
    Pak --> FS
    Bytes --> FS
```

Sources: [hxd/fs/FileSystem.hx:1-18](), [hxd/fs/FileEntry.hx:3-84](), [hxd/res/Loader.hx:12-100](), [hxd/fs/FileConverter.hx:27-111](), [hxd/fs/Convert.hx:4-104]()

## File System Abstraction

At the core of resource management is the `FileSystem` interface, which provides a unified way to access resources regardless of their source. Multiple implementations are available for different use cases:

```mermaid
classDiagram
    class FileSystem {
        <<interface>>
        +getRoot() FileEntry
        +get(path: String) FileEntry
        +exists(path: String) Bool
        +dispose() Void
        +dir(path: String) Array~FileEntry~
    }
    
    FileSystem <|-- LocalFileSystem
    FileSystem <|-- EmbedFileSystem
    FileSystem <|-- BytesFileSystem
    FileSystem <|-- MultiFileSystem
    FileSystem <|-- PakFileSystem
    
    class FileEntry {
        +name: String
        +path: String
        +isDirectory: Bool
        +size: Int
        +getBytes() Bytes
        +readBytes(out, outPos, pos, len) Int
        +load(onReady) Void
        +iterator() Iterator~FileEntry~
    }
    
    FileEntry <|-- LocalEntry
    FileEntry <|-- EmbedEntry
    FileEntry <|-- BytesFileEntry
    FileEntry <|-- MultiFileEntry
    FileEntry <|-- PakEntry
    
    LocalFileSystem --> LocalEntry
    EmbedFileSystem --> EmbedEntry
    BytesFileSystem --> BytesFileEntry
    MultiFileSystem --> MultiFileEntry
    PakFileSystem --> PakEntry
```

Sources: [hxd/fs/FileSystem.hx:1-18](), [hxd/fs/LocalFileSystem.hx:8-32](), [hxd/fs/EmbedFileSystem.hx:5-15](), [hxd/fs/BytesFileSystem.hx:4-12](), [hxd/fs/MultiFileSystem.hx:5-15](), [hxd/fmt/pak/FileSystem.hx:135-159]()

### FileSystem Implementations

1. **LocalFileSystem**: Accesses files from the local file system. [hxd/fs/LocalFileSystem.hx:313-350]().
   - Supports file watching for hot-reloading via `watch()`. [hxd/fs/LocalFileSystem.hx:193-292]().
   - Integrates with the conversion system through `FileConverter`. [hxd/fs/LocalFileSystem.hx:316-320]().

2. **EmbedFileSystem**: Accesses resources embedded in the application at compile-time. [hxd/fs/EmbedFileSystem.hx:5-15]().
   - Used for shipping resources within the compiled binary.

3. **BytesFileSystem**: Accesses resources from in-memory binary data. [hxd/fs/BytesFileSystem.hx:4-12]().
   - Useful for dynamically generated resources.

4. **MultiFileSystem**: Combines multiple file systems. [hxd/fs/MultiFileSystem.hx:5-15]().
   - Provides a prioritized layered approach to resource access.

5. **PakFileSystem**: Accesses resources from packed archive files (.pak). [hxd/fmt/pak/FileSystem.hx:135-159]().
   - Efficient for distributing many small files and reduces disk operations. [hxd/fmt/pak/FileSystem.hx:161-171]().

Sources: [hxd/fs/LocalFileSystem.hx:1-401](), [hxd/fmt/pak/FileSystem.hx:135-274](), [hxd/fs/EmbedFileSystem.hx:1-50]()

## Resource Loading

The `Loader` class is the primary interface for loading resources from a file system. It provides caching, type handling, and a unified API for accessing different resource types.

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant Loader as "hxd.res.Loader"
    participant FS as "hxd.fs.FileSystem"
    participant Entry as "hxd.fs.FileEntry"
    participant Resource as "hxd.res.Resource"
    
    Game->>Loader: loadCache(path, resourceType)
    
    alt Cache Hit
        Loader-->>Game: Return cached resource
    else Cache Miss
        Loader->>FS: get(path)
        FS->>Entry: Create/retrieve FileEntry
        FS-->>Loader: Return FileEntry
        Loader->>Resource: Create resource instance with entry
        Loader->>Loader: Add to cache
        Loader-->>Game: Return new resource
    end
```

Sources: [hxd/res/Loader.hx:12-52]()

### Key Loader Methods

```haxe
// Load a resource by path, returns a generic Any resource
var any = loader.load("path/to/resource");

// Load a resource and cast to specific type with caching
var image = loader.loadCache("path/to/image.png", hxd.res.Image);

// Check if a resource exists
if (loader.exists("path/to/resource")) { /* ... */ }
```

Sources: [hxd/res/Loader.hx:35-70]()

## Resource Types

Heaps provides specialized Resource classes for different types of assets:

| Resource Type | Purpose | Common Extensions |
|--------------|---------|-------------------|
| `hxd.res.Image` | 2D images and textures | png, jpg, jpeg, gif, dds |
| `hxd.res.Sound` | Audio resources | wav, mp3, ogg |
| `hxd.res.Model` | 3D model data | hmd, fbx |
| `hxd.res.BitmapFont` | Bitmap font definitions | fnt, bfnt |
| `hxd.res.Gradients` | Color gradient definitions | grd |
| `hxd.res.Any` | Generic resource wrapper | any extension |

The `Any` resource type serves as a versatile wrapper that can dynamically convert to other resource types via methods like `toTexture()`, `toModel()`, and `toSound()`. [hxd/res/Any.hx:30-64]().

Sources: [hxd/res/Any.hx:21-74](), [hxd/res/Model.hx:1-20](), [hxd/res/Gradients.hx:1-10]()

## Resource Conversion

Heaps includes a resource conversion system that automatically processes files from one format to another (e.g., FBX to HMD).

```mermaid
flowchart TD
    subgraph "Conversion System"
        FC["hxd.fs.FileConverter"] --> Config["ConvertConfig"]
        FC --> Cache["Conversion Cache"]
        FC --> Rules["ConvertRule"]
        Rules --> CMD["ConvertCommand"]
        CMD --> Conv["hxd.fs.Convert"]
    end
    
    subgraph "Specific Converters"
        FBX2HMD["ConvertFBX2HMD"]
        FNT2BFNT["FNT to BFNT"]
        SVG2PNG["SVG to PNG"]
    end
    
    Conv --> FBX2HMD
    Conv --> FNT2BFNT
    Conv --> SVG2PNG
```

Sources: [hxd/fs/Convert.hx:4-104](), [hxd/fs/FileConverter.hx:27-147]()

### Asset Pipeline (6.1)
The asset pipeline manages the transformation of source assets into engine-ready formats. It uses `hxd.fs.FileConverter` to apply rules defined in `props.json` files.
For details, see [Asset Pipeline](#6.1).

### Image Loading (6.2)
Handles the decoding of various image formats into `hxd.Pixels` and `h3d.mat.Texture`.
For details, see [Image Loading](#6.2).

### Model Processing (6.3)
Focuses on the conversion of complex 3D formats like FBX into the Heaps-specific HMD format using `hxd.fmt.fbx.HMDOut`. [hxd/fmt/fbx/HMDOut.hx:31-52]().
For details, see [Model Processing](#6.3).

### HMD Format (6.4)
The internal binary format for 3D models, containing geometry, animations, and skinning data. [hxd/fmt/hmd/Data.hx:1-100]().
For details, see [HMD Format](#6.4).

## Usage Patterns

### Macro-based Resource System
The `hxd.res.FileTree` macro generates a type-safe API for accessing resources at compile-time. [hxd/res/FileTree.hx:16-34](). By calling `hxd.Res.initLocal()` or `hxd.Res.initEmbed()`, the engine initializes the appropriate `FileSystem` and `Loader`. [hxd/Res.hx]().

Sources: [hxd/res/FileTree.hx:143-182](), [hxd/res/Loader.hx:110-120]()

### Extending the System
New converters are added by extending `hxd.fs.Convert` and registering them via `Convert.register()`. [hxd/fs/Convert.hx:95-103]().

Sources: [hxd/fs/Convert.hx:4-104](), [hxd/fs/FileConverter.hx:43-64]()

---

# Page: Asset Pipeline

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/col/Cylinder.hx
- h3d/prim/ColliderData.hx
- hxd/Res.hx
- hxd/Save.hx
- hxd/fmt/fbx/BaseLibrary.hx
- hxd/fmt/fbx/HMDOut.hx
- hxd/fmt/hmd/Data.hx
- hxd/fmt/hmd/Dump.hx
- hxd/fmt/hmd/Reader.hx
- hxd/fmt/hmd/Writer.hx
- hxd/fmt/pak/Build.hx
- hxd/fmt/pak/Data.hx
- hxd/fmt/pak/FileSystem.hx
- hxd/fmt/pak/Reader.hx
- hxd/fmt/pak/Writer.hx
- hxd/fs/BytesFileSystem.hx
- hxd/fs/Convert.hx
- hxd/fs/EmbedFileSystem.hx
- hxd/fs/FileConverter.hx
- hxd/fs/FileEntry.hx
- hxd/fs/FileInput.hx
- hxd/fs/FileSystem.hx
- hxd/fs/LoadedBitmap.hx
- hxd/fs/LocalFileSystem.hx
- hxd/fs/MultiFileSystem.hx
- hxd/res/Any.hx
- hxd/res/EmbedOptions.hx
- hxd/res/FileTree.hx
- hxd/res/Gradients.hx
- hxd/res/Loader.hx
- hxd/res/Model.hx
- hxd/res/Resource.hx

</details>



The Asset Pipeline in Heaps is a sophisticated framework for converting, processing, and caching game resources. It is primarily built around the `hxd.fs.FileConverter` and `hxd.fs.Convert` classes, which facilitate the transformation of source assets (like FBX models or SVG images) into engine-optimized formats (like HMD or PNG).

## Architecture Overview

The pipeline operates as a middleware layer between the `hxd.fs.FileSystem` and the application's resource loading. When a file is requested through a `LocalFileSystem`, the `FileConverter` checks for applicable conversion rules based on file extensions or patterns.

### Key Classes and Entities

| Class | Role |
| :--- | :--- |
| `hxd.fs.Convert` | Base class for all asset converters. Defines the source and destination extensions. |
| `hxd.fs.FileConverter` | Orchestrates the conversion process, manages rules, and handles the `.tmp` cache. |
| `hxd.fs.LocalFileSystem` | Integrates with `FileConverter` to ensure assets are converted before being accessed. |
| `hxd.fs.ConvertFBX2HMD` | A specific implementation that converts FBX 3D models to Heaps' internal HMD format. |

Sources: [hxd/fs/Convert.hx:4-30](), [hxd/fs/FileConverter.hx:27-82](), [hxd/fs/LocalFileSystem.hx:310-330]()

### Code Entity Relationship Diagram

This diagram maps the natural language concepts of the asset pipeline to their specific code identifiers.

```mermaid
graph TD
    subgraph "Rule Management"
        A["ConvertRule"] --> B["ConvertPattern"]
        A --> C["ConvertCommand"]
    end

    subgraph "Execution Logic"
        D["hxd.fs.FileConverter"] -- "manages" --> A
        D -- "triggers" --> E["hxd.fs.Convert.convert()"]
        E -- "uses" --> F["hxd.fs.Convert.command()"]
    end

    subgraph "Data Storage"
        G[".tmp/ directory"] -- "managed by" --> D
        H["props.json"] -- "configures" --> D
    end

    [ConvertRule] --> "hxd.fs.FileConverter.ConvertRule"
    [ConvertPattern] --> "hxd.fs.FileConverter.ConvertPattern"
    [ConvertCommand] --> "hxd.fs.FileConverter.ConvertCommand"
```

Sources: [hxd/fs/FileConverter.hx:5-25](), [hxd/fs/Convert.hx:43-45](), [hxd/fs/FileConverter.hx:69-70]()

## Conversion Workflow

The conversion workflow is triggered whenever a `FileEntry` is accessed via a `LocalFileSystem`. The system ensures that the version in the `.tmp` cache is up-to-date relative to the source file and the converter's version.

### Processing Steps

1.  **Rule Matching**: The `FileConverter` scans `props.json` files from the asset directory up to the root to find matching `ConvertRule` entries [hxd/fs/FileConverter.hx:191-213]().
2.  **Cache Validation**: It compares the source file's modification time and MD5 hash against the entries in the cache [hxd/fs/FileConverter.hx:38-40]().
3.  **Parameter Computation**: If `hasLocalParams()` returns true, the converter computes parameters (e.g., from `model.props`) [hxd/fs/Convert.hx:51-65]().
4.  **Execution**: The `convert()` method is called. This often involves calling external tools via `command()` or using Haxe libraries [hxd/fs/Convert.hx:83-91]().

```mermaid
sequenceDiagram
    participant FS as LocalFileSystem
    participant FC as FileConverter
    participant C as Convert Implementation
    participant Cache as .tmp Cache

    FS->>FC: convert(srcPath)
    FC->>FC: loadConfig(dir)
    FC->>Cache: checkHash(srcPath)
    alt Hash Mismatch or Version Change
        FC->>C: computeLocalParams()
        FC->>C: convert()
        C->>C: save(dstPath)
        FC->>Cache: updateEntry()
    end
    FC-->>FS: return dstPath
```

Sources: [hxd/fs/FileConverter.hx:191-213](), [hxd/fs/Convert.hx:43-79](), [hxd/fs/LocalFileSystem.hx:310-330]()

## File Conversion Rules

Rules are defined in `props.json` files and can be applied globally or per-platform.

### Rule Syntax
Rules use patterns to match files:
*   **Extension**: `fbx`, `svg`, `fnt` [hxd/fs/FileConverter.hx:101-102]().
*   **Regexp**: Patterns starting with `^` [hxd/fs/FileConverter.hx:97-99]().
*   **Wildcard**: `*` matches any file [hxd/fs/FileConverter.hx:103-104]().

### Configuration Example
```json
{
    "fs.convert": {
        "fbx": { "convert": "hmd", "priority": -1 },
        "svg": "png"
    }
}
```
Sources: [hxd/fs/FileConverter.hx:71-77](), [hxd/fs/FileConverter.hx:95-108]()

## 3D Asset Processing (FBX to HMD)

The `ConvertFBX2HMD` class handles the complex transformation of FBX data into the Heaps Model Data (HMD) format. This process involves several high-level technical tasks:

1.  **Geometry Processing**: Extracting vertices, normals, and UVs.
2.  **Tangent Generation**: Using `Mikktspace` to generate tangent data for normal mapping [hxd/fmt/fbx/HMDOut.hx:80-172]().
3.  **Skinning & Animation**: Removing unskinned terminal bones and optimizing joint hierarchies [hxd/fmt/fbx/HMDOut.hx:61-68]().
4.  **Collider Generation**: Generating convex hulls or using specific mesh models as colliders based on `model.props` [hxd/fmt/hmd/Data.hx:133-171]().

### FBX Conversion Pipeline

```mermaid
flowchart LR
    FBX["FBX Source"] --> Parser["hxd.fmt.fbx.Parser"]
    Parser --> HMDOut["hxd.fmt.fbx.HMDOut"]
    
    subgraph "HMDOut Processing"
        Tangents["Mikktspace Tangents"]
        Normals["Normal Generation"]
        Skin["Skin Optimization"]
    end
    
    HMDOut --> Tangents
    HMDOut --> Normals
    HMDOut --> Skin
    
    Skin --> Writer["hxd.fmt.hmd.Writer"]
    Writer --> HMD[".hmd Binary"]
```

Sources: [hxd/fmt/fbx/HMDOut.hx:80-126](), [hxd/fmt/fbx/HMDOut.hx:174-231](), [hxd/fmt/hmd/Writer.hx:115-124]()

## Caching and Performance

To avoid redundant processing, the pipeline utilizes a robust caching system:
*   **Temporary Directory**: All converted files are stored in `.tmp/` [hxd/fs/FileConverter.hx:69]().
*   **Version Tracking**: Each `Convert` implementation has a `version` integer. Incrementing this version forces a rebuild of all assets associated with that converter [hxd/fs/Convert.hx:9-11]().
*   **MD5 Hashing**: Files are re-converted only if their content hash or the converter version changes [hxd/fs/Convert.hx:22-24]().
*   **Local Parameters**: Converters can store a `localContext` to cache expensive pre-conversion analysis (like parsing an FBX to find material names) [hxd/fs/Convert.hx:55-61]().

Sources: [hxd/fs/Convert.hx:9-30](), [hxd/fs/FileConverter.hx:38-40](), [hxd/fs/Convert.hx:55-65]()

---

# Page: Image Loading

# Image Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hxd/BitmapData.hx
- hxd/PixelFormat.hx
- hxd/Pixels.hx
- hxd/Stage.hx
- hxd/System.hx
- hxd/fmt/spine/Data.hx
- hxd/fmt/spine/JsonData.hx
- hxd/fmt/spine/Library.hx
- hxd/impl/AsyncLoader.hx
- hxd/res/Atlas.hx
- hxd/res/BDFFont.hx
- hxd/res/Image.hx

</details>



## Overview

The Heaps image loading system handles the detection, decoding, and conversion of various image formats into GPU-ready textures. The primary class `hxd.res.Image` provides format-agnostic access to image files, automatically detecting formats (JPG, PNG, GIF, TGA, DDS, RAW, HDR) and decoding them into `hxd.Pixels` or `hxd.BitmapData` for CPU-side operations, or directly into `h3d.mat.Texture` for GPU rendering.

This system supports both synchronous and asynchronous loading, pixel format conversion, mipmap handling, and compressed texture formats. Image loading is a critical component of the resource management pipeline, bridging file I/O and GPU memory allocation.

Sources: [hxd/res/Image.hx:63-734]()

## Image Loading Architecture

The image loading pipeline transforms file-based image data into GPU textures through several stages and data representations.

**Image Loading Pipeline Architecture**

```mermaid
graph TB
    subgraph "File Entry Layer"
        ResEntry["hxd.res.Resource.entry<br/>(hxd.fs.FileEntry)"]
    end
    
    subgraph "Format Detection & Metadata"
        Image["hxd.res.Image"]
        ImageInfo["ImageInfo<br/>width, height, mipLevels<br/>layerCount, pixelFormat"]
        ImageFormat["ImageFormat enum<br/>Jpg, Png, Gif, Tga<br/>Dds, Raw, Hdr"]
        
        Image -->|"getInfo()"| ImageInfo
        Image -->|"getFormat()"| ImageFormat
    end
    
    subgraph "CPU Pixel Representation"
        Pixels["hxd.Pixels<br/>bytes, format, width, height"]
        PixelFormat["PixelFormat<br/>RGBA, BGRA, ARGB<br/>RGBA16F, RGBA32F, S3TC"]
        BitmapData["hxd.BitmapData<br/>Platform abstraction<br/>(Canvas on JS)"]
        
        Pixels -->|format| PixelFormat
        Image -->|"getPixels()"| Pixels
        Image -->|"toBitmap()"| BitmapData
        BitmapData -->|"getPixels()"| Pixels
    end
    
    subgraph "Decoding Implementations"
        DecodePNG["decodePNG()<br/>(HL native)"]
        DecodeJPG["decodeJPG()<br/>(HL native)"]
        FormatPNG["format.png.Reader<br/>(Haxe)"]
        NanoJpeg["NanoJpeg.decode<br/>(JS)"]
        FormatGif["format.gif.Reader"]
        FormatTga["format.tga.Reader"]
    end
    
    subgraph "GPU Texture Creation"
        Texture["h3d.mat.Texture"]
        Tile["h2d.Tile"]
        TextureArray["h3d.mat.TextureArray"]
        
        Image -->|"toTexture()"| Texture
        Image -->|"toTile()"| Tile
        Texture -->|"layerCount > 1"| TextureArray
    end
    
    subgraph "Async Loading"
        AsyncLoader["hxd.impl.AsyncLoader"]
        ThreadAsync["ThreadAsyncLoader<br/>(HL threads)"]
        NodeLoader["NodeLoader<br/>(Node.js)"]
        
        AsyncLoader -->|HL| ThreadAsync
        AsyncLoader -->|Node| NodeLoader
    end
    
    ResEntry --> Image
    Image -->|"PNG (HL)"| DecodePNG
    Image -->|"JPG (HL)"| DecodeJPG
    Image -->|"PNG (non-HL)"| FormatPNG
    Image -->|"JPG (JS)"| NanoJpeg
    Image -->|GIF| FormatGif
    Image -->|TGA| FormatTga
    DecodePNG --> Pixels
    DecodeJPG --> Pixels
    FormatPNG --> Pixels
    NanoJpeg --> Pixels
    FormatGif --> Pixels
    FormatTga --> Pixels
    Pixels -->|"uploadPixels()"| Texture
    BitmapData -->|"uploadBitmap()"| Texture
    AsyncLoader -.->|"async load"| Image
```

Sources: [hxd/res/Image.hx:1-734](), [hxd/Pixels.hx:1-775](), [hxd/BitmapData.hx:1-529](), [hxd/impl/AsyncLoader.hx:1-116]()

## Supported Image Formats

Heaps supports a variety of image formats for different use cases, from standard web formats to specialized game development formats.

| Format | Extension | Description | Features |
|--------|-----------|-------------|----------|
| JPG | .jpg | Standard compressed format | Good for photos, lossy compression |
| PNG | .png | Lossless compression with alpha | Ideal for UI elements, transparency support |
| GIF | .gif | Animated format | Basic animation support |
| TGA | .tga | Truevision format | Used for high-quality static images |
| DDS | .dds | DirectDraw Surface | Hardware compression, mipmaps, cubemaps |
| RAW | .raw | Raw pixel data | Uncompressed data, often used for heightmaps |
| HDR | .hdr | High Dynamic Range | Extended color range for lighting |

Sources: [hxd/res/Image.hx:3-40]()

## Pixel Formats

Heaps supports numerous pixel formats to accommodate different rendering requirements and memory optimizations. The `PixelFormat` enum [hxd/PixelFormat.hx:3-31]() includes standard RGBA variations, floating point formats (R16F, RGBA32F), and compressed formats like S3TC.

```mermaid
classDiagram
    class PixelFormat {
        <<enum>>
        ARGB
        BGRA
        RGBA
        RGBA16F
        RGBA32F
        R8
        R16F
        R32F
        RG8
        RG16F
        RG32F
        RGB8
        RGB16F
        RGB32F
        SRGB
        SRGB_ALPHA
        RGB10A2
        RG11B10UF
        R16U
        RG16U
        RGB16U
        RGBA16U
        S3TC(int)
        Depth16
        Depth24
        Depth24Stencil8
        Depth32
    }
```

Sources: [hxd/PixelFormat.hx:3-31]()

## Loading and Converting Images

### Basic Image Loading

The `hxd.res.Image` class provides the primary interface for loading images:

```haxe
// Access image resource from loader
var img = hxd.Res.myTexture;  // Returns hxd.res.Image

// Get metadata without decoding pixels
var info = img.getInfo();      // Returns ImageInfo
var width = info.width;
var height = info.height;
var format = info.dataFormat;  // ImageFormat enum
var pixelFmt = info.pixelFormat; // PixelFormat enum
var mips = info.mipLevels;

// Decode to CPU pixel data
var pixels = img.getPixels();  // Returns hxd.Pixels in native format
var rgba = img.getPixels(RGBA); // Force specific format

// Platform-specific bitmap
var bmp = img.toBitmap();      // Returns hxd.BitmapData

// Direct GPU texture creation
var tex = img.toTexture();     // Returns h3d.mat.Texture
var tile = img.toTile();       // Returns h2d.Tile
```

The `getInfo()` method [hxd/res/Image.hx:94-297]() reads only the file header to extract metadata, making it efficient for querying image properties without decoding the full image data.

Sources: [hxd/res/Image.hx:82-93](), [hxd/res/Image.hx:94-297](), [hxd/res/Image.hx:301-443](), [hxd/res/Image.hx:502-509](), [hxd/res/Image.hx:695-725](), [hxd/res/Image.hx:727-730]()

### Image Format Detection

The `getInfo()` method performs format detection by reading file headers in [hxd/res/Image.hx:98-278](). Detection uses magic bytes followed by extension fallback.

**Format Detection Flow**

```mermaid
graph TD
    Start["getInfo() called"] --> Fetch["fetch(256 bytes)"]
    Fetch --> ReadHead["readUInt16() header"]
    
    ReadHead --> CheckJPG{"head == 0xD8FF<br/>(JPG magic)?"}
    CheckJPG -->|Yes| ParseJPG["Parse JPG<br/>Find SOF marker<br/>Read dimensions"]
    
    CheckJPG -->|No| CheckPNG{"head == 0x5089<br/>(PNG magic)?"}
    CheckPNG -->|Yes| ParsePNG["Parse PNG<br/>Find IHDR chunk<br/>Detect bit depth/color type"]
    
    CheckPNG -->|No| CheckGIF{"head == 0x4947<br/>(GIF magic)?"}
    CheckGIF -->|Yes| ParseGIF["Parse GIF<br/>Read logical screen"]
    
    CheckGIF -->|No| CheckDDS{"head == 0x4444<br/>(DDS magic)?"}
    CheckDDS -->|Yes| ParseDDS["Parse DDS header<br/>Read FOURCC/DXGI format<br/>Check for DXT10 header<br/>Detect cubemap flags"]
    
    CheckDDS -->|No| CheckHDR{"head == 0x3F23<br/>(HDR magic)?"}
    CheckHDR -->|Yes| ParseHDR["Parse HDR Radiance<br/>Read resolution line"]
    
    CheckHDR -->|No| CheckTGA{"extension == 'tga'?"}
    CheckTGA -->|Yes| ParseTGA["Parse TGA<br/>Skip to dimensions"]
    
    CheckTGA -->|No| CheckRAW{"extension == 'raw'?"}
    CheckRAW -->|Yes| ParseRAW["Parse RAW<br/>Infer size from file length"]
    
    CheckRAW -->|No| Error["throw 'Unsupported format'"]
    
    ParseJPG --> SetInfo["Set ImageInfo:<br/>dataFormat, pixelFormat<br/>width, height, mipLevels"]
    ParsePNG --> SetInfo
    ParseGIF --> SetInfo
    ParseDDS --> SetInfo
    ParseHDR --> SetInfo
    ParseTGA --> SetInfo
    ParseRAW --> SetInfo
    
    SetInfo --> MipCheck{"MIPMAP_MAX_SIZE > 0<br/>and mipLevels > 1?"}
    MipCheck -->|Yes| AdjustMips["Reduce mipLevels<br/>Update mipOffset"]
    MipCheck -->|No| Return["Return ImageInfo"]
    AdjustMips --> Return
```

Key format-specific parsers:
- **JPG** [hxd/res/Image.hx:102-117](): Searches for SOF markers (0xFFC0-0xFFC2) to read dimensions.
- **PNG** [hxd/res/Image.hx:118-140](): Parses IHDR chunk, detects 16-bit formats.
- **DDS** [hxd/res/Image.hx:148-244](): Handles S3TC compression, DXT10 extended header, cubemaps, and texture arrays.
- **HDR** [hxd/res/Image.hx:246-253](): Radiance format for high dynamic range data.
- **RAW** [hxd/res/Image.hx:262-274](): Infers dimensions from file size (square images only).

Sources: [hxd/res/Image.hx:94-297]()

### Pixel Format Conversion

The `hxd.Pixels.convert()` method [hxd/Pixels.hx:311-421]() performs in-place format conversion.

**Conversion Matrix**

| From | To | Method |
|------|-----|--------|
| `BGRA` ↔ `ARGB` | Channel swap | Reverse byte order [hxd/Pixels.hx:317-329]() |
| `BGRA` ↔ `RGBA` | Red/blue swap | Swap R and B channels [hxd/Pixels.hx:330-337]() |
| `ARGB` ↔ `RGBA` | Channel rotation | Rotate alpha to end [hxd/Pixels.hx:339-357]() |
| `RGBA` → `R8` | Extract red | Keep only R channel [hxd/Pixels.hx:358-363]() |
| `R32F` → `RGBA` | Expand float | Replicate value to RGB [hxd/Pixels.hx:365-375]() |
| `R16U` → `R32F` | Upconvert | Normalize to [0,1] [hxd/Pixels.hx:377-384]() |
| `RGBA32F` → `R32F` | Extract float | Keep R component [hxd/Pixels.hx:386-391]() |
| `S3TC(n)` → any | Decompress | Platform-specific DXT decode [hxd/Pixels.hx:396-406]() |

The `S3TC` decompression uses native decoding on HashLink via `std.format.hl.Native.decodeDXT()` [hxd/Pixels.hx:400]().

Sources: [hxd/Pixels.hx:311-421]()

## Pixel Data Manipulation

The `hxd.Pixels` class [hxd/Pixels.hx:90-775]() provides CPU-side pixel buffer operations with format-aware accessors.

### Pixel Access

**Integer Pixel Access**
Standard access uses `getPixel` and `setPixel` [hxd/Pixels.hx:430-470](). For ARGB specifically, the `PixelsARGB` abstract [hxd/Pixels.hx:8-24]() provides optimized access:
```haxe
public inline function getPixel(x, y) {
    return Pixels.switchEndian( this.bytes.getInt32(((x + y * this.width) << 2) + this.offset) );
}
```

**Floating-Point Pixel Access**
The `PixelsFloat` [hxd/Pixels.hx:26-48]() and `PixelsFloatRGBA` [hxd/Pixels.hx:50-78]() abstracts provide float-based accessors:
```haxe
public inline function getPixelF(x, y, ?v:h3d.Vector4) {
    var pix = ((x + y * this.width) << 4) + this.offset;
    v.x = this.bytes.getFloat(pix);
    v.y = this.bytes.getFloat(pix+4);
    // ...
}
```

### Buffer Operations

- `clear()` [hxd/Pixels.hx:166-212](): Fast fill with optional preserve mask.
- `sub()` [hxd/Pixels.hx:134-146](): Extract rectangular region into new `hxd.Pixels`.
- `blit()` [hxd/Pixels.hx:148-164](): Copy pixels between buffers with format auto-conversion.
- `flipY()` [hxd/Pixels.hx:294-309](): Flip buffer along Y-axis.
- `makeSquare()` [hxd/Pixels.hx:252-280](): Pad to next power-of-two dimensions.

Sources: [hxd/Pixels.hx:90-775]()

## Platform-Specific Bitmap Operations

`hxd.BitmapData` [hxd/BitmapData.hx:20-529]() provides a platform-abstracted interface for bitmap operations.

### Platform Implementations

- **JavaScript**: Uses `js.html.CanvasRenderingContext2D` [hxd/BitmapData.hx:4-25]().
- **Native (HL/CPP)**: Uses `BitmapInnerDataImpl` [hxd/BitmapData.hx:7-17]() wrapping a byte array or vector.

### BitmapData Operations

- `fill()` [hxd/BitmapData.hx:64-87](): Fills a rectangular area with a color.
- `line()` [hxd/BitmapData.hx:113-263](): Draws a line using Bresenham's algorithm with built-in clipping.
- `drawScaled()` [hxd/BitmapData.hx:93-108](): Scaled blitting. On HashLink, this uses `format.hl.Native.scaleImage` [hxd/BitmapData.hx:100]().
- `lock()` / `unlock()` [hxd/BitmapData.hx:389-406](): Optimizes batch pixel access, especially on JS by caching `ImageData`.

Sources: [hxd/BitmapData.hx:1-529]()

## GPU Texture Creation

The `toTexture()` method [hxd/res/Image.hx:695-725]() creates GPU textures with automatic format selection and mipmap support.

**Texture Allocation Flow**

```mermaid
graph TB
    Start["hxd.res.Image.toTexture()"] --> CheckCache{"tex != null?"}
    CheckCache -->|Yes| Return["Return cached tex"]
    
    CheckCache -->|No| GetInfo["getInfo()"]
    GetInfo --> SelectFormat["Select pixel format<br/>native or specific"]
    
    SelectFormat --> CheckCube{"IsCube flag?"}
    CheckCube -->|Yes| SetCube["flags.push(Cube)"]
    CheckCube -->|No| CheckMips
    
    SetCube --> CheckMips{"mipLevels > 1?"}
    CheckMips -->|Yes| SetMips["flags.push(MipMapped)<br/>flags.push(ManualMipMapGen)"]
    CheckMips -->|No| CheckArray
    
    SetMips --> CheckArray{"layerCount > 1?"}
    CheckArray -->|Yes| CreateArray["tex = new h3d.mat.TextureArray"]
    CheckArray -->|No| CreateTex["tex = new h3d.mat.Texture"]
    
    CreateArray --> SetName["tex.setName(entry.path)"]
    CreateTex --> SetName
    
    SetName --> LoadNow["loadTexture()"]
    LoadNow --> Return
```

Sources: [hxd/res/Image.hx:695-725](), [hxd/res/Image.hx:549-693]()

## Asynchronous Loading

Async loading prevents frame drops by deferring I/O and decoding to background threads.

### AsyncLoader Interface

The `hxd.impl.AsyncLoader` interface [hxd/impl/AsyncLoader.hx:4-7]() defines the contract for async loading:
```haxe
interface AsyncLoader {
    public function load( img : hxd.res.Image ) : Void;
    public function isSupported( t : hxd.res.Image ) : Bool;
}
```

### Implementations

- **ThreadAsyncLoader (HL)** [hxd/impl/AsyncLoader.hx:13-88](): Uses a background thread and a `sys.thread.Deque` to load `Dds` and `Raw` images. It reads the file into an `internalBuffer` [hxd/impl/AsyncLoader.hx:61-64]() and signals the main thread to upload via `uploadTextures()` [hxd/impl/AsyncLoader.hx:70-75]().
- **NodeLoader (Node.js)** [hxd/impl/AsyncLoader.hx:92-115](): Uses `js.node.Fs.readFile` to asynchronously load image data.

**Async Texture Loading Sequence**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Img as "hxd.res.Image"
    participant Loader as "hxd.impl.ThreadAsyncLoader"
    participant Thread as "Worker Thread"
    participant Main as "haxe.MainLoop"

    App->>Img: toTexture()
    Note over Img: if enableAsyncLoading
    Img->>Loader: load(this)
    Loader->>Thread: deque.add(img)
    
    Thread->>Thread: entry.readBytes(internalBuffer)
    Thread->>Loader: Signal completion
    
    Main->>Loader: uploadTextures()
    Loader->>Img: asyncLoad(internalBuffer)
    Note over Img: tex.uploadPixels()
```

Sources: [hxd/impl/AsyncLoader.hx:1-116](), [hxd/res/Image.hx:527-548]()

---

# Page: Model Processing

# Model Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/col/Cylinder.hx
- h3d/prim/ColliderData.hx
- h3d/shader/NormalMap.hx
- hxd/fmt/fbx/BaseLibrary.hx
- hxd/fmt/fbx/Data.hx
- hxd/fmt/fbx/Filter.hx
- hxd/fmt/fbx/Geometry.hx
- hxd/fmt/fbx/HMDOut.hx
- hxd/fmt/fbx/Parser.hx
- hxd/fmt/hmd/Data.hx
- hxd/fmt/hmd/Dump.hx
- hxd/fmt/hmd/Reader.hx
- hxd/fmt/hmd/Writer.hx
- hxd/fs/Convert.hx
- hxd/fs/FileConverter.hx
- hxd/tools/MeshOptimizer.hx
- hxd/tools/Mikktspace.hx
- hxd/tools/VHACD.hx
- tools/meshTools/Makefile
- tools/meshTools/MeshTools.hx
- tools/meshTools/meshtools.hxml

</details>



This document explains how 3D models are converted, loaded, and processed in the Heaps engine. It covers the technical implementation of the pipeline from importing external FBX files to the engine's optimized HMD (Heaps Model) format, including geometry processing, LOD generation, and collider creation.

## 3D Model Pipeline Overview

The Heaps engine uses a custom binary format called HMD (Heaps Model) for efficient loading and rendering. The asset pipeline converts source FBX files into HMD during the build process or via the resource system's conversion rules.

### Conversion Architecture

The conversion process is orchestrated by `hxd.fs.ConvertFBX2HMD`, which utilizes `hxd.fmt.fbx.HMDOut` to transform FBX nodes into binary HMD data.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FBX["FBX Source File"]
        Rules["Conversion Rules"]
        Output["HMD Asset"]
    end

    subgraph "Code Entity Space"
        Parser["hxd.fmt.fbx.Parser"]
        Conv["hxd.fs.ConvertFBX2HMD"]
        HMDOut["hxd.fmt.fbx.HMDOut"]
        HMDData["hxd.fmt.hmd.Data"]
        Writer["hxd.fmt.hmd.Writer"]
    end

    FBX --> Parser
    Parser -->|FbxNode| Conv
    Rules -->|Params| Conv
    Conv --> HMDOut
    HMDOut -->|Process| HMDData
    HMDData --> Writer
    Writer --> Output
```

Sources:
- [hxd/fs/Convert.hx:107-122]()
- [hxd/fmt/fbx/HMDOut.hx:31-52]()
- [hxd/fmt/hmd/Data.hx:1-182]()

## FBX to HMD Conversion Logic

The `hxd.fmt.fbx.HMDOut` class extends `BaseLibrary` to handle the heavy lifting of geometry and animation extraction.

### Geometry Processing
The conversion pipeline performs several critical operations on raw mesh data:

1.  **Vertex Format Mapping**: Translates FBX vertex attributes into `hxd.BufferFormat` [hxd/fmt/fbx/HMDOut.hx:174-180]().
2.  **Normal Generation**: If `generateNormals` is enabled, Heaps calculates smooth normals using `h3d.prim.Polygon` [hxd/fmt/fbx/HMDOut.hx:174-231]().
3.  **Tangent Space Calculation**: Tangents are generated for normal mapping. On supported platforms (HL/C++), Heaps uses the `Mikktspace` algorithm [hxd/fmt/fbx/HMDOut.hx:80-172]().
4.  **Precision Optimization**: Data can be packed into lower precision formats (F16, S8, U8) via `writePrec` to save memory [hxd/fmt/fbx/HMDOut.hx:233-255]().

### Tangent Generation Flow
```mermaid
sequenceDiagram
    participant H as HMDOut
    participant G as hxd.fmt.fbx.Geometry
    participant M as hxd.tools.Mikktspace
    
    H->>G: getVertices(), getNormals(), getUVs()
    H->>M: Initialize buffer (stride 8)
    Note over M: x,y,z, nx,ny,nz, u,v
    H->>M: compute()
    M-->>H: Return Tangent Bytes
```
Sources:
- [hxd/fmt/fbx/HMDOut.hx:80-126]()
- [hxd/fmt/fbx/Geometry.hx:148-170]()

## Level of Detail (LOD) Generation

Heaps supports automatic and manual LOD management. LODs are integrated into the `hxd.fmt.hmd.Data.Model` structure [hxd/fmt/hmd/Data.hx:133-154]().

-   **Decimation**: The `lodsDecimation` array in `HMDOut` defines the reduction factors for generating lower-detail meshes [hxd/fmt/fbx/HMDOut.hx:50]().
-   **Low LOD Colliders**: The system can be configured to use the lowest LOD mesh for collision detection via `collisionUseLowLod` to improve performance [hxd/fmt/fbx/HMDOut.hx:47]().

Sources:
- [hxd/fmt/fbx/HMDOut.hx:47-50]()
- [hxd/fmt/hmd/Data.hx:150-153]()

## Collider Creation

Heaps allows defining colliders within the model file or via external configuration. The `hxd.fmt.hmd.Collider` class provides logic for resolving which geometry to use for physics.

### Collider Types
The engine supports multiple collider primitives and complex shapes:
-   **ConvexHulls**: Generated using VHACD (Volumetric Hierarchical Approximate Convex Decomposition) [hxd/fmt/hmd/Data.hx:190-230]().
-   **Mesh**: Uses the actual rendering mesh or a specific `_Collider` mesh from the FBX [hxd/fmt/hmd/Data.hx:138-143]().
-   **Primitives**: Sphere, Box, Capsule, and Cylinder [hxd/fmt/hmd/Data.hx:24-33]().

### Convex Hull Generation (VHACD)
When `precision` is specified in `CollideParams`, Heaps invokes `meshTools` (a C++ helper) to perform convex decomposition.

```mermaid
graph LR
    subgraph "Process: buildConvexHulls"
        Data["Vertex/Index Data"] --> Save["Save to Temp File"]
        Save --> Exec["Sys.command('meshTools vhacd')"]
        Exec --> Load["Load .out Result"]
        Load --> HMD["ConvexHullsCollider Object"]
    end
```

Sources:
- [hxd/fmt/hmd/Data.hx:199-231]()
- [hxd/fmt/fbx/HMDOut.hx:7-22]()

## Asset Pipeline Integration

The `hxd.fs.ConvertFBX2HMD` class bridges the FBX processing with the Heaps FileSystem (`hxd.fs`).

1.  **Local Params**: It checks for `model.props` in the source directory to override conversion settings like collision or LOD parameters [hxd/fs/Convert.hx:132-139]().
2.  **Material Inspection**: It parses the FBX to identify material names and cross-references them with `materials.props` to handle properties like `ignoreCollide` [hxd/fs/Convert.hx:188-222]().
3.  **Conversion Rule**: Registered in `hxd.fs.FileConverter` with a default priority of -1 [hxd/fs/FileConverter.hx:71-77]().

Sources:
- [hxd/fs/Convert.hx:107-225]()
- [hxd/fs/FileConverter.hx:71-77]()

## HMD Binary Structure

The final output is written using `hxd.fmt.hmd.Writer`. The format is designed for fast reading:
-   **Header**: Contains versioning and data offsets [hxd/fmt/hmd/Reader.hx:148-160]().
-   **Geometry Block**: Vertex counts, formats, and buffer positions [hxd/fmt/hmd/Writer.hx:134-148]().
-   **Model Hierarchy**: Parent-child relationships and material assignments [hxd/fmt/hmd/Writer.hx:164-196]().
-   **Data Block**: The raw binary vertex and index buffers, typically placed at the end of the file [hxd/fmt/hmd/Reader.hx:160]().

Sources:
- [hxd/fmt/hmd/Writer.hx:115-235]()
- [hxd/fmt/hmd/Reader.hx:148-237]()

---

# Page: HMD Format

# HMD Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/anim/BufferAnimation.hx
- h3d/anim/Skin.hx
- h3d/col/Cylinder.hx
- h3d/prim/ColliderData.hx
- h3d/prim/HMDModel.hx
- h3d/prim/ModelDatabase.hx
- hxd/fmt/fbx/BaseLibrary.hx
- hxd/fmt/fbx/HMDOut.hx
- hxd/fmt/hmd/Data.hx
- hxd/fmt/hmd/Dump.hx
- hxd/fmt/hmd/Library.hx
- hxd/fmt/hmd/Reader.hx
- hxd/fmt/hmd/Writer.hx
- hxd/fs/Convert.hx
- hxd/fs/FileConverter.hx

</details>



The HMD (Heaps Model Data) format is Heaps' optimized binary format for storing 3D models, animations, and associated metadata. It serves as the runtime format for all 3D content, providing fast loading and efficient memory layout compared to source formats like FBX.

For information about loading and using models in scenes, see [3D Framework](#5). For texture and image handling, see [Image Loading](#6.2). For the asset conversion pipeline that produces HMD files, see [Asset Pipeline](#6.1).

## Overview

The HMD format is a binary format (current version 5) that stores:
- **Geometry**: Vertex/index buffers with flexible vertex formats supporting variable precision.
- **Materials**: References to textures and blend modes.
- **Skeletal data**: Joint hierarchies and skinning information.
- **Animations**: Keyframe data with efficient compression.
- **LOD levels**: Multiple geometry representations for distance-based rendering.
- **Collision data**: Convex hulls, mesh colliders, and custom shapes.
- **Blend shapes**: Morph target animation data.

Sources: [hxd/fmt/hmd/Data.hx:1-500]()

## Binary Format Structure

### File Layout

The HMD file consists of two main sections: a header containing metadata and structure information, followed by raw binary data containing vertices, indices, and animation keyframes.

```mermaid
graph TB
    File["HMD File"]
    Header["Header Section"]
    Data["Binary Data Section"]
    
    File --> Header
    File --> Data
    
    Header --> Magic["Magic: 'HMD'"]
    Header --> Version["Version: byte"]
    Header --> DataPos["dataPosition: int32"]
    Header --> Props["Properties"]
    Header --> Geoms["Geometries[]"]
    Header --> Mats["Materials[]"]
    Header --> Models["Models[]"]
    Header --> Anims["Animations[]"]
    Header --> Shapes["BlendShapes[]"]
    Header --> Colliders["Colliders[]"]
    
    Data --> VData["Vertex Data"]
    Data --> IData["Index Data"]
    Data --> AData["Animation Data"]
    Data --> SData["Shape Data"]
    Data --> CData["Collision Data"]
    
    Geoms --> VData
    Geoms --> IData
    Shapes --> SData
    Models --> CData
    Anims --> AData
```

Sources: [hxd/fmt/hmd/Reader.hx:148-264](), [hxd/fmt/hmd/Writer.hx:1-315]()

### Header Structure

The header stores all structural information using integer offsets into the data section:

| Field | Type | Description |
|-------|------|-------------|
| Magic | char[3] | "HMD" identifier |
| Version | byte | Format version (currently 5) |
| dataPosition | int32 | Byte offset where binary data begins |
| props | Properties | Optional file-level properties |
| geometries | Geometry[] | Vertex/index buffer definitions |
| materials | Material[] | Material definitions with texture references |
| models | Model[] | Scene hierarchy and geometry assignments |
| animations | Animation[] | Animation definitions |
| shapes | BlendShape[] | Morph target definitions (v4+) |
| colliders | Collider[] | Collision geometry (v5+) |

Sources: [hxd/fmt/hmd/Data.hx:488-519](), [hxd/fmt/hmd/Reader.hx:148-264]()

## Core Data Structures

### Geometry Class

The `Geometry` class defines vertex and index buffer layouts. It uses `hxd.BufferFormat` to specify flexible vertex formats with variable precision.

```mermaid
classDiagram
    class Geometry {
        +Properties props
        +int vertexCount
        +BufferFormat vertexFormat
        +DataPosition vertexPosition
        +Array~int~ indexCounts
        +DataPosition indexPosition
        +Bounds bounds
        +int indexCount()
    }
    
    class BufferFormat {
        +int stride
        +Array~BufferInput~ inputs
        +BufferInput getInput(name)
        +int strideBytes
    }
    
    class BufferInput {
        +String name
        +InputFormat type
        +Precision precision
    }
    
    class Precision {
        <<enumeration>>
        F32
        F16
        S8
        U8
    }
    
    Geometry --> BufferFormat
    BufferFormat --> BufferInput
    BufferInput --> Precision
```

The vertex format is flexible, allowing different combinations of position, normals, tangents, UVs, and skinning data. Each component can use different precision levels (F32, F16, S8, U8) for memory optimization.

Sources: [hxd/fmt/hmd/Data.hx:84-100](), [hxd/BufferFormat.hx:1-100]()

### Position Class

The `Position` class stores transform data using a compressed quaternion format. The quaternion W component is not stored directly but calculated as `qw = sqrt(1 - qx² - qy² - qz²)`, saving 4 bytes per position.

Sources: [hxd/fmt/hmd/Data.hx:35-82]()

### Model Class

The `Model` class represents a node in the scene hierarchy, containing references to geometry, materials, skinning data, and Level of Detail (LOD) information.

Sources: [hxd/fmt/hmd/Data.hx:435-485]()

### Material Class

Materials are containers for texture references and rendering parameters. The `HasExtraTextures` property indicates whether specular and normal maps are present.

Sources: [hxd/fmt/hmd/Data.hx:395-406]()

## FBX to HMD Conversion

### Conversion Pipeline

The `HMDOut` class handles conversion from FBX format to HMD. It builds a temporary hierarchy, processes geometry (including vertex deduplication), and optionally generates tangents or collision data.

```mermaid
graph TB
    FBX["FBX File"]
    Parser["hxd.fmt.fbx.Parser.parse()"]
    HMDOut["hxd.fmt.fbx.HMDOut"]
    
    FBX --> Parser
    Parser --> FBXNode["hxd.fmt.fbx.Data.FbxNode tree"]
    FBXNode --> HMDOut
    
    HMDOut --> BuildHier["buildHierarchy()"]
    BuildHier --> TmpObj["hxd.fmt.fbx.BaseLibrary.TmpObject hierarchy"]
    
    HMDOut --> BuildGeom["buildGeom()"]
    BuildGeom --> OptMesh["optimize()"]
    
    HMDOut --> BuildTangents["buildTangents()"]
    BuildTangents --> Mikktspace["hxd.tools.Mikktspace"]
    
    HMDOut --> BuildCollider["buildAutoColliders()"]
    BuildCollider --> VHACD["meshTools vhacd"]
    
    HMDOut --> ToHMD["toHMD()"]
    ToHMD --> HMDData["hxd.fmt.hmd.Data"]
    
    Writer["hxd.fmt.hmd.Writer"]
    HMDData --> Writer
    Writer --> HMDFile["HMD binary file"]
```

Sources: [hxd/fmt/fbx/HMDOut.hx:31-172](), [hxd/fs/Convert.hx:107-130]()

### Precision Configuration

The conversion supports per-attribute precision via `lowPrecConfig`. The `writePrec` function converts float values to the specified `Precision` (F32, F16, S8, U8).

Sources: [hxd/fmt/fbx/HMDOut.hx:233-273]()

## Runtime Loading

### Library Class

The `hxd.fmt.hmd.Library` class manages HMD file loading and caching. It maintains caches for primitives, animations, and skins to avoid duplicating data.

```mermaid
classDiagram
    class Library {
        +Resource resource
        +Data header
        -Array~HMDModel~ cachedPrimitives
        -Map~String,Animation~ cachedAnimations
        -Map~String,Skin~ cachedSkin
        +getData() Bytes
        +getBuffers(geom, format, defaults, material) GeometryBuffer
        +makePrimitive(model) HMDModel
        +loadSkin(geom, skin)
    }
    
    class Resource {
        +FileEntry entry
    }
    
    class FileEntry {
        +int size
        +readFull(bytes, pos, len)
        +fetchBytes(pos, len)
    }
    
    Library --> Resource
    Resource --> FileEntry
```

Sources: [hxd/fmt/hmd/Library.hx:40-88](), [hxd/fmt/hmd/Library.hx:125-167]()

### Buffer Loading

The `getBuffers` function extracts geometry data with format conversion. It handles precision conversion from F16, S8, and U8 back to F32 for CPU processing if necessary.

Sources: [hxd/fmt/hmd/Library.hx:125-273]()

## HMDModel Runtime

### Allocation and Rendering

The `HMDModel` primitive manages GPU buffer allocation. All LOD levels share a single GPU buffer with triangles partitioned sequentially.

```mermaid
graph TB
    Alloc["h3d.prim.HMDModel.alloc(engine)"]
    
    Alloc --> CalcSize["Calculate total vertex/index counts"]
    Alloc --> CreateBuffers["Create h3d.Buffer and h3d.Indexes"]
    
    Alloc --> UploadLoop["For each LOD:"]
    UploadLoop --> ReadVerts["entry.fetchBytes(vertexPosition)"]
    ReadVerts --> UploadVerts["engine.driver.uploadBufferBytes()"]
    
    UploadLoop --> ReadIdx["entry.fetchBytes(indexPosition)"]
    ReadIdx --> OffsetIdx["Offset indices by curVertexCount"]
    OffsetIdx --> UploadIdx["engine.driver.uploadBufferBytes()"]
```

Sources: [h3d/prim/HMDModel.hx:80-149]()

### LOD Selection

LOD level selection is based on screen coverage ratio. The configuration is typically loaded from `model.props` via the `ModelDatabase`.

Sources: [h3d/prim/HMDModel.hx:329-364](), [h3d/prim/ModelDatabase.hx:21-33]()

## Advanced Features

### Skeletal Animation

The `Skin` class defines joint hierarchies. `Library.loadSkin` extracts vertex weights and joint indices. The HMD format supports splitting skins if bone counts exceed GPU limits.

Sources: [hxd/fmt/hmd/Data.hx:408-433](), [hxd/fmt/hmd/Library.hx:700-750]()

### Blend Shapes

Blend shapes (morph targets) store delta offsets. The `remapPosition` data maps blend shape vertices to geometry vertices, supporting one-to-many mappings.

Sources: [hxd/fmt/hmd/Data.hx:102-112](), [h3d/prim/HMDModel.hx:30-34]()

### Collision Data

The HMD format supports multiple collider types including Convex Hulls, Mesh, Sphere, Box, Capsule, and Cylinder. `resolveColliderType` determines the strategy (e.g., using a dedicated `_Collider` mesh or generating convex hulls via V-HACD).

Sources: [hxd/fmt/hmd/Data.hx:122-182](), [hxd/fmt/hmd/Data.hx:190-230]()

## Binary Reading and Writing

### Reader and Writer

The `Reader` and `Writer` classes handle the serialization of the HMD binary format. The `Reader` uses a string cache to minimize memory overhead for repeating names.

Sources: [hxd/fmt/hmd/Reader.hx:148-237](), [hxd/fmt/hmd/Writer.hx:115-196]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h2d/Flow.hx
- h2d/ScaleGrid.hx
- h2d/domkit/BaseComponents.hx
- h2d/domkit/InitComponents.hx
- h2d/domkit/Object.hx
- h2d/domkit/Style.hx
- h3d/Engine.hx
- h3d/GPUCounter.hx
- h3d/anim/BufferAnimation.hx
- h3d/anim/Skin.hx
- h3d/col/Cylinder.hx
- h3d/impl/DX12Driver.hx
- h3d/impl/DirectXDriver.hx
- h3d/impl/Driver.hx
- h3d/impl/GlDriver.hx
- h3d/impl/InstanceBuffer.hx
- h3d/impl/MemoryManager.hx
- h3d/impl/NullDriver.hx
- h3d/mat/Data.hx
- h3d/mat/PbrMaterialSetup.hx
- h3d/mat/Texture.hx
- h3d/prim/ColliderData.hx
- h3d/prim/HMDModel.hx
- h3d/prim/Instanced.hx
- h3d/prim/MeshPrimitive.hx
- h3d/prim/ModelDatabase.hx
- h3d/scene/GPUMeshBatch.hx
- h3d/scene/Mesh.hx
- h3d/scene/MeshBatch.hx
- h3d/scene/MultiMaterial.hx
- h3d/scene/Object.hx
- h3d/scene/RenderContext.hx
- h3d/scene/Scene.hx
- h3d/scene/Skin.hx
- h3d/scene/pbr/Environment.hx
- h3d/scene/pbr/Renderer.hx
- h3d/shader/Buffers.hx
- h3d/shader/InstanceIndirect.hx
- h3d/shader/pbr/AlphaMask.hx
- h3d/shader/pbr/CubeLod.hx
- h3d/shader/pbr/Lighting.hx
- hxd/BitmapData.hx
- hxd/PixelFormat.hx
- hxd/Pixels.hx
- hxd/Stage.hx
- hxd/System.hx
- hxd/fmt/fbx/BaseLibrary.hx
- hxd/fmt/fbx/HMDOut.hx
- hxd/fmt/hmd/Data.hx
- hxd/fmt/hmd/Dump.hx
- hxd/fmt/hmd/Library.hx
- hxd/fmt/hmd/Reader.hx
- hxd/fmt/hmd/Writer.hx
- hxd/fs/Convert.hx
- hxd/fs/FileConverter.hx
- hxd/impl/AsyncLoader.hx
- hxd/res/Image.hx
- hxsl/Ast.hx
- hxsl/Cache.hx
- hxsl/Checker.hx
- hxsl/Dce.hx
- hxsl/Eval.hx
- hxsl/Flatten.hx
- hxsl/GlslOut.hx
- hxsl/HlslOut.hx
- hxsl/Linker.hx
- hxsl/MacroParser.hx
- hxsl/Printer.hx
- hxsl/RuntimeShader.hx
- hxsl/Serializer.hx
- hxsl/Splitter.hx
- samples/Domkit.hx
- samples/ScaleMode2D.hx

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used within the Heaps engine. It serves as a reference for onboarding engineers to understand the mapping between abstract concepts and their concrete implementations.

## 1. Core Engine Terms

### h3d.Engine
The central orchestrator of the Heaps 3D pipeline. It manages the render loop, frame statistics (draw calls, triangle counts), and interacts directly with the `h3d.impl.Driver` to submit commands to the GPU [h3d/Engine.hx:27-45](). It maintains the `TargetStack` for managing render targets and viewports [h3d/Engine.hx:59-65]().

### Driver (Abstraction)
The hardware abstraction layer. Heaps supports multiple backends via the `h3d.impl.Driver` interface [h3d/impl/Driver.hx:35-150]().
*   **GlDriver**: WebGL/OpenGL implementation [h3d/impl/GlDriver.hx:82-239]().
*   **DirectXDriver**: DX11 implementation [h3d/impl/DirectXDriver.hx:57-187]().
*   **DX12Driver**: DX12 implementation with explicit command list and heap management [h3d/impl/DX12Driver.hx:268-300]().

### MemoryManager
Handles the allocation and lifecycle of GPU resources (Textures, Buffers, Indexes). It implements an "auto-dispose" mechanism where resources not used for a specific number of frames are evicted from GPU memory to prevent OOM [h3d/impl/MemoryManager.hx:1-50]().

### Source to Code Entity Map: Engine Core
```mermaid
graph TD
    subgraph "Engine Space"
        E["h3d.Engine"]
        MM["h3d.impl.MemoryManager"]
    end

    subgraph "Driver Space (h3d.impl)"
        D["Driver (Interface)"]
        GD["GlDriver"]
        DX11["DirectXDriver"]
        DX12["DX12Driver"]
    end

    subgraph "Resource Space"
        T["h3d.mat.Texture"]
        B["h3d.Buffer"]
        I["h3d.Indexes"]
    end

    E -->|owns| MM
    E -->|calls| D
    D <|-- GD
    D <|-- DX11
    D <|-- DX12
    MM -->|allocates| T
    MM -->|allocates| B
    MM -->|allocates| I
```
Sources: [h3d/Engine.hx:33-35](), [h3d/impl/MemoryManager.hx:1-20](), [h3d/impl/Driver.hx:35-40]()

---

## 2. Shader System (HXSL)

### HXSL (Heaps X Shader Language)
A Haxe-based DSL for writing shaders that are cross-compiled to GLSL, HLSL, or AGAL.

### RuntimeShader
The result of the HXSL linking process. It contains the compiled shader code and a set of `RuntimeShaderData` which describes the expected inputs (globals, params, textures) for both Vertex and Fragment stages [hxsl/RuntimeShader.hx:1-30]().

### BatchInstanceParams
A structure used during instanced rendering to map Haxe object properties to shader constants or storage buffer offsets [hxsl/Cache.hx:200-210]().

### Eval / Dce / Splitter
The optimization passes of the HXSL compiler:
*   **Eval**: Constant folding and expression evaluation [hxsl/Eval.hx:1-50]().
*   **DCE**: Dead Code Elimination to remove unused variables and functions [hxsl/Dce.hx:1-40]().
*   **Splitter**: Separates the unified HXSL code into distinct Vertex and Fragment shaders [hxsl/Splitter.hx:1-30]().

---

## 3. 2D Framework Concepts

### Flow
A flexbox-like UI container that handles automatic positioning of children based on rules like `Horizontal`, `Vertical`, or `Stack` [h2d/Flow.hx:40-63](). It supports `FlowOverflow` (Hidden, Scroll, Expand) [h2d/Flow.hx:68-89]() and uses a `needReflow` flag to lazily update layout [h2d/Flow.hx:233-234]().

### Tile
A rectangular region of a `Texture`. It defines UV coordinates and is the fundamental unit for 2D rendering in Heaps [h2d/Tile.hx:1-50](). Components like `Bitmap` and `TileGroup` use Tiles to draw.

### Domkit
A CSS-like styling system for `h2d.Flow` and other UI components. It uses a `CustomParser` to translate CSS values (colors, fonts, tiles) into Heaps entities [h2d/domkit/BaseComponents.hx:7-40]().

---

## 4. 3D Framework Concepts

### Object (Scene Graph)
The base class for all 3D scene elements. It manages a local transform (x, y, z, qRot, scale) and computes an `absPos` (absolute position) matrix by multiplying with its parent's transform [h3d/scene/Object.hx:66-207]().

### MeshBatch / GPUMeshBatch
Systems for drawing many instances of the same mesh in a single draw call.
*   **MeshBatch**: Uses a large vertex/index buffer and updates instance data from the CPU [h3d/scene/MeshBatch.hx:20-45]().
*   **GPUMeshBatch**: Optimized for thousands of instances, utilizing GPU storage buffers and potentially GPU-side culling [h3d/scene/GPUMeshBatch.hx:1-30]().

### Skin / Joint
The skeletal animation system. A `Skin` object contains a list of `Joints` [h3d/scene/Skin.hx:6-18](). `JointData` stores the current relative and absolute matrices for each bone, which are then uploaded to the GPU as a "palette" for vertex skinning [h3d/scene/Skin.hx:71-105]().

### PBR Renderer
A Physically Based Rendering pipeline. It manages multiple render passes (Albedo, Normal, PBR, Depth, Velocity) [h3d/scene/pbr/Renderer.hx:89-100]() and performs lighting calculations using environment maps and tonemapping (Reinhard, Filmic) [h3d/scene/pbr/Renderer.hx:37-41]().

### Data Flow: 3D Object Synchronization
```mermaid
graph LR
    subgraph "CPU Logic"
        O["h3d.scene.Object"]
        Anim["h3d.anim.Animation"]
        S["h3d.scene.Skin"]
    end

    subgraph "Transformation Pipeline"
        Sync["syncPos()"]
        Abs["absPos Matrix"]
        Palette["Joint Palette"]
    end

    subgraph "GPU submission"
        Engine["h3d.Engine.renderIndexed"]
        Driver["h3d.impl.Driver.draw"]
    end

    O -->|triggers| Sync
    Anim -->|updates| O
    Sync -->|computes| Abs
    S -->|generates| Palette
    Abs -->|uniform| Engine
    Palette -->|buffer| Engine
    Engine --> Driver
```
Sources: [h3d/scene/Object.hx:207-215](), [h3d/scene/Skin.hx:83-105](), [h3d/Engine.hx:193-200]()

---

## 5. Resource Pipeline

### HMD (Heaps Model Data)
The native binary format for 3D models and animations.
*   **HMDOut**: Converts FBX data to HMD, including mesh optimization and tangent generation [hxd/fmt/fbx/HMDOut.hx:31-42]().
*   **Library**: The runtime loader that parses HMD files and instantiates `h3d.prim.HMDModel` [hxd/fmt/hmd/Library.hx:1-20]().

### FileConverter
A framework for converting assets (e.g., FBX to HMD, WAV to MP3) during the build process or at runtime in the editor [hxd/fs/FileConverter.hx:1-30]().

### Pixels / BitmapData
*   **Pixels**: A CPU-side buffer of raw pixel data with a specific `PixelFormat` [hxd/Pixels.hx:1-20]().
*   **BitmapData**: A wrapper around Pixels or Textures for performing CPU/GPU image operations like `scroll` or `copyPixels` [hxd/BitmapData.hx:1-30]().

Sources: [h3d/Engine.hx:1-200](), [h3d/impl/GlDriver.hx:1-239](), [h3d/scene/Object.hx:1-207](), [h2d/Flow.hx:1-100](), [h3d/scene/Skin.hx:1-115](), [hxd/fmt/fbx/HMDOut.hx:1-100]()