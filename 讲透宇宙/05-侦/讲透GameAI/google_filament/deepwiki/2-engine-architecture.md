<!-- source: DeepWiki mcp.deepwiki.com · repo google/filament · page 2 Engine Architecture · fetched 2026-11-12 -->

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-android/src/main/cpp/Engine.cpp
- android/filament-android/src/main/java/com/google/android/filament/Engine.java
- filament/include/filament/Engine.h
- filament/src/Engine.cpp
- filament/src/Material.cpp
- filament/src/MaterialParser.cpp
- filament/src/MaterialParser.h
- filament/src/details/Engine.cpp
- filament/src/details/Engine.h
- filament/src/details/Material.cpp
- filament/src/details/Material.h
- libs/filabridge/include/filament/MaterialChunkType.h
- libs/ibl/src/CubemapUtilsImpl.h
- libs/utils/benchmark/benchmark_JobSystem.cpp
- libs/utils/include/utils/Allocator.h
- libs/utils/include/utils/CallStack.h
- libs/utils/include/utils/Hash.h
- libs/utils/include/utils/JobSystem.h
- libs/utils/include/utils/WorkStealingDequeue.h
- libs/utils/include/utils/vector.h
- libs/utils/src/Allocator.cpp
- libs/utils/src/CallStack.cpp
- libs/utils/src/JobSystem.cpp
- libs/utils/test/test_Allocators.cpp
- libs/utils/test/test_Hash.cpp
- libs/utils/test/test_JobSystem.cpp

</details>



## Purpose and Scope

This document describes the internal architecture of the `Engine` class, which serves as Filament's main entry point and central resource manager. The Engine is responsible for resource lifecycle management, threading coordination, and managing component systems for entities.

For information about frame rendering and the RenderPass system, see [Rendering Pipeline](#3). For details about the Driver abstraction and backend implementations, see [Graphics Backend Abstraction](#5).

## Overview

The `Engine` class is Filament's central coordinator, managing:

- **Resource Lifecycle**: Creation, tracking, validation, and destruction of all rendering resources.
- **Threading Model**: Dual-threaded architecture with frontend/backend separation.
- **Component Managers**: Entity-component system for renderables, lights, transforms, and cameras.
- **Command Stream**: Queue-based communication with graphics backend drivers via `DriverApi`.
- **Memory Arenas**: Efficient per-frame and per-render-pass memory allocation.

Title: Engine Internal Organization
```mermaid
graph TB
    subgraph "Public API"
        Engine["Engine<br/>(Public Interface)"]
    end
    
    subgraph "Internal Implementation"
        FEngine["FEngine<br/>(Internal Implementation)"]
        DriverApi["DriverApi<br/>(Command Stream)"]
        CommandQueue["CommandBufferQueue<br/>(Circular Buffer)"]
    end
    
    subgraph "Component Managers"
        RenderableManager["FRenderableManager<br/>(Geometry Components)"]
        LightManager["FLightManager<br/>(Light Components)"]
        TransformManager["FTransformManager<br/>(Transform Components)"]
        CameraManager["FCameraManager<br/>(Camera Components)"]
    end
    
    subgraph "Resource Lists"
        Materials["ResourceList&lt;FMaterial&gt;"]
        Textures["ResourceList&lt;FTexture&gt;"]
        Buffers["ResourceList&lt;FVertexBuffer&gt;"]
        Renderers["ResourceList&lt;FRenderer&gt;"]
        Views["ResourceList&lt;FView&gt;"]
    end
    
    subgraph "Memory Management"
        PerRenderPassArena["LinearAllocatorArena<br/>(Per-Pass Arena)"]
        HeapAllocator["HeapAllocatorArena"]
    end
    
    subgraph "Backend Thread"
        Driver["Driver<br/>(Backend Implementation)"]
    end
    
    Engine --> FEngine
    FEngine --> DriverApi
    DriverApi --> CommandQueue
    CommandQueue --> Driver
    
    FEngine --> RenderableManager
    FEngine --> LightManager
    FEngine --> TransformManager
    FEngine --> CameraManager
    
    FEngine --> Materials
    FEngine --> Textures
    FEngine --> Buffers
    FEngine --> Renderers
    FEngine --> Views
    
    FEngine --> PerRenderPassArena
    FEngine --> HeapAllocator
```
Sources: [filament/src/details/Engine.h:127-160](), [filament/include/filament/Engine.h:96-188]()

## Public vs Internal Implementation

Filament uses a public/private implementation pattern where the `Engine` class provides the public API, while `FEngine` contains the actual implementation. This separation allows for ABI stability and encapsulation.

### Downcast Pattern

The `downcast()` function converts between public and internal types. For example, `Engine` is the public interface while `FEngine` is the concrete implementation [filament/src/details/Engine.h:127-127]().

| Public Type | Internal Type | Purpose |
|------------|---------------|---------|
| `Engine` | `FEngine` | Main engine instance |
| `Material` | `FMaterial` | Material definitions |
| `Renderer` | `FRenderer` | Frame rendering |
| `View` | `FView` | Render configuration |
| `Scene` | `FScene` | Entity container |

All public API methods in `Engine` immediately downcast and delegate to `FEngine`. For instance, `Engine::createView()` calls `downcast(this)->createView()` [filament/src/Engine.cpp:110-112]().

Sources: [filament/src/Engine.cpp:68-228](), [filament/src/details/Engine.h:20-20]()

## Resource Management System

`FEngine` tracks all user-created resources using `ResourceList<T>` templates. This enables automatic leak detection, validation, and cleanup on shutdown.

Title: Resource Tracking in FEngine
```mermaid
graph TB
    FEngine["FEngine"]
    
    subgraph "Resource Lists"
        BufferObjects["ResourceList&lt;FBufferObject&gt;<br/>mBufferObjects"]
        VertexBuffers["ResourceList&lt;FVertexBuffer&gt;<br/>mVertexBuffers"]
        IndexBuffers["ResourceList&lt;FIndexBuffer&gt;<br/>mIndexBuffers"]
        Materials["ResourceList&lt;FMaterial&gt;<br/>mMaterials"]
        MaterialInstances["unordered_map&lt;FMaterial*,<br/>ResourceList&lt;FMaterialInstance&gt;&gt;<br/>mMaterialInstances"]
        Textures["ResourceList&lt;FTexture&gt;<br/>mTextures"]
        Views["ResourceList&lt;FView&gt;<br/>mViews"]
        Scenes["ResourceList&lt;FScene&gt;<br/>mScenes"]
        Renderers["ResourceList&lt;FRenderer&gt;<br/>mRenderers"]
        SwapChains["ResourceList&lt;FSwapChain&gt;<br/>mSwapChains"]
    end
    
    FEngine --> BufferObjects
    FEngine --> VertexBuffers
    FEngine --> IndexBuffers
    FEngine --> Materials
    FEngine --> MaterialInstances
    FEngine --> Textures
    FEngine --> Views
    FEngine --> Scenes
    FEngine --> Renderers
    FEngine --> SwapChains
```

### Resource Creation and Destruction

Resources are created through builder patterns and tracked by the engine. For example, `Material::Builder::build(Engine& engine)` calls into `FEngine` to acquire and create the material [filament/src/details/Material.cpp:151-158]().

The Engine provides `destroy()` methods for each resource type, such as `Engine::destroy(const Material* p)` [filament/src/Engine.cpp:170-172](). During `FEngine::shutdown()`, any remaining resources are forcefully cleaned up to prevent leaks [filament/src/details/Engine.cpp:569-707]().

For details, see [Resource Management and Lifecycle](#2.1).

Sources: [filament/src/details/Engine.h:28-29](), [filament/src/details/Material.cpp:191-205](), [filament/src/Engine.cpp:146-228]()

## Threading and Command Buffer Architecture

Filament uses a dual-threaded architecture to overlap CPU and GPU work:

- **Frontend Thread**: Application code and scene updates.
- **Backend Thread**: Driver execution and GPU command submission.

Title: Threading and Command Flow
```mermaid
graph LR
    subgraph "Frontend Thread (Main)"
        App["Application Code"]
        FEngine["FEngine"]
        DriverApi["DriverApi<br/>(Command Generation)"]
    end
    
    subgraph "Command Queue"
        CommandBufferQueue["CommandBufferQueue<br/>(Circular Buffer)"]
    end
    
    subgraph "Backend Thread (Render)"
        Driver["Driver<br/>(Command Execution)"]
        GPU["GPU"]
    end
    
    App --> FEngine
    FEngine --> DriverApi
    DriverApi -->|"write commands"| CommandBufferQueue
    CommandBufferQueue -->|"read commands"| Driver
    Driver --> GPU
```

The `CommandBufferQueue` manages the circular buffer for commands [filament/src/details/Engine.h:143-156](). The `DriverApi` provides the stream interface for the frontend to record commands [filament/src/details/Engine.h:172-174]().

For details, see [Threading and Command Buffer Architecture](#2.2).

Sources: [filament/src/details/Engine.h:52-54](), [filament/include/filament/Engine.h:164-175](), [libs/utils/src/JobSystem.cpp:181-203]()

## Component Managers

Filament utilizes an ECS-like structure where `FEngine` owns several component managers. These managers associate data with entities from the `EntityManager`.

| Manager | Code Entity | Purpose |
|---------|-------------|---------|
| Renderable Manager | `RenderableManager` | Geometry, materials, and culling [filament/src/details/Engine.h:33-33]() |
| Light Manager | `LightManager` | Light properties and shadows [filament/src/details/Engine.h:32-32]() |
| Transform Manager | `TransformManager` | Spatial hierarchy and matrices [filament/src/details/Engine.h:34-34]() |
| Camera Manager | `CameraManager` | Camera projections and exposure [filament/src/details/Engine.h:31-31]() |

When an entity is destroyed via `Engine::destroy(Entity const e)`, the engine cleans up all associated components across these managers [filament/src/Engine.cpp:226-228]().

Sources: [filament/src/details/Engine.h:31-34](), [filament/src/details/Engine.cpp:23-26](), [filament/include/filament/Engine.h:75-77]()

## Memory Management

The Engine manages multiple memory arenas to optimize performance and reduce fragmentation.

- **Per-Render-Pass Arena**: A `LinearAllocatorArena` used for temporary data during a single render pass [filament/src/details/Engine.h:181-181]().
- **Command Buffer**: Sized based on `Config::commandBufferSizeMB` [filament/include/filament/Engine.h:218-218]().
- **Job System Pool**: Dedicated storage for parallel jobs [libs/utils/src/JobSystem.cpp:181-183]().

### Linear Allocator
The `LinearAllocator` is used for fast, sequential allocations that are freed all at once via `reset()` or `rewind()` [libs/utils/include/utils/Allocator.h:69-142]().

Sources: [filament/include/filament/Engine.h:203-224](), [libs/utils/include/utils/Allocator.h:69-142](), [libs/utils/src/JobSystem.cpp:181-183]()

---

