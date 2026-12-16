<!-- source: DeepWiki mcp.deepwiki.com · repo google/filament · page 5 Graphics Backend Abstraction · fetched 2026-11-12 -->

# Graphics Backend Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- filament/backend/include/backend/DriverEnums.h
- filament/backend/include/backend/Handle.h
- filament/backend/include/private/backend/CommandStream.h
- filament/backend/include/private/backend/Driver.h
- filament/backend/include/private/backend/DriverAPI.inc
- filament/backend/include/private/backend/HandleAllocator.h
- filament/backend/src/CommandStream.cpp
- filament/backend/src/Driver.cpp
- filament/backend/src/DriverBase.h
- filament/backend/src/Handle.cpp
- filament/backend/src/HandleAllocator.cpp
- filament/backend/src/metal/MetalBuffer.h
- filament/backend/src/metal/MetalBuffer.mm
- filament/backend/src/metal/MetalBufferPool.h
- filament/backend/src/metal/MetalBufferPool.mm
- filament/backend/src/metal/MetalContext.h
- filament/backend/src/metal/MetalDriver.h
- filament/backend/src/metal/MetalDriver.mm
- filament/backend/src/metal/MetalHandles.h
- filament/backend/src/metal/MetalHandles.mm
- filament/backend/src/noop/NoopDriver.cpp
- filament/backend/src/opengl/OpenGLContext.cpp
- filament/backend/src/opengl/OpenGLContext.h
- filament/backend/src/opengl/OpenGLDriver.cpp
- filament/backend/src/opengl/OpenGLDriver.h

</details>



This document provides an overview of Filament's graphics backend abstraction layer, which enables it to target multiple graphics APIs (OpenGL/GLES, Vulkan, Metal, WebGPU) through a unified `Driver` interface. The abstraction isolates the high-level rendering engine from platform-specific graphics API details, allowing Filament to run efficiently across diverse hardware and operating systems.

For information about the rendering pipeline that uses these backends, see [Rendering Pipeline](#3). For detailed information about specific backend implementations, see [Backend Architecture and Driver Interface](#5.1), [OpenGL Backend](#5.2), [Metal Backend](#5.3), [Vulkan Backend](#5.4), and [WebGPU Backend](#5.5).

## Backend Architecture Overview

Filament's backend architecture provides a clean abstraction over different graphics APIs through three key layers:

1.  **Driver Interface**: A unified API defined in `DriverAPI.inc` that all backends implement.
2.  **Backend Implementations**: Platform-specific drivers (OpenGL, Vulkan, Metal, WebGPU).
3.  **Platform Layer**: OS-specific context creation and window system integration.

**Abstraction Layer Architecture**

```mermaid
graph TB
    subgraph "High-Level API"
        Engine["Engine/Renderer"]
        FEngine["FEngine"]
    end
    
    subgraph "Abstraction Layer"
        DriverAPI["DriverAPI.inc<br/>(Command Stream)"]
        Driver["Driver Interface"]
        HandleAllocator["HandleAllocator<br/>(Resource Management)"]
        Dispatcher["Dispatcher<br/>(Command Execution)"]
    end
    
    subgraph "Backend Implementations"
        OpenGLDriver["OpenGLDriver"]
        VulkanDriver["VulkanDriver"]
        MetalDriver["MetalDriver"]
        WebGPUDriver["WebGPUDriver"]
        NoopDriver["NoopDriver"]
    end
    
    subgraph "Platform Layer"
        OpenGLPlatform["OpenGLPlatform"]
        VulkanPlatform["VulkanPlatform"]
        MetalPlatform["PlatformMetal"]
        WebGPUPlatform["WebGPUPlatform"]
    end
    
    FEngine --> DriverAPI
    DriverAPI --> Driver
    Driver --> Dispatcher
    Driver --> HandleAllocator
    
    Dispatcher --> OpenGLDriver
    Dispatcher --> VulkanDriver
    Dispatcher --> MetalDriver
    Dispatcher --> WebGPUDriver
    Dispatcher --> NoopDriver
    
    OpenGLDriver --> OpenGLPlatform
    VulkanDriver --> VulkanPlatform
    MetalDriver --> MetalPlatform
    WebGPUDriver --> WebGPUPlatform
```

The abstraction allows the engine to issue rendering commands without knowing which graphics API is in use. Commands flow through a command buffer queue and are dispatched to the appropriate backend driver.

Sources: [filament/backend/include/private/backend/Driver.h:1-100](), [filament/backend/include/private/backend/DriverAPI.inc:1-150](), [filament/backend/src/opengl/OpenGLDriver.cpp:168-173](), [filament/backend/src/metal/MetalDriver.mm:101-107]()

## Backend Selection

When creating a Filament Engine, you can specify which backend to use through the `Backend` enum. If no backend is specified (`DEFAULT`), Filament selects the most appropriate backend for the current platform.

```mermaid
flowchart TD
    Engine["Engine::create(backend)"] --> BackendSelect["Backend Selection"]
    
    BackendSelect -- "DEFAULT" --> PlatformDefault["Platform Default"]
    BackendSelect -- "OPENGL" --> OpenGL["OpenGLDriver"]
    BackendSelect -- "VULKAN" --> Vulkan["VulkanDriver"]
    BackendSelect -- "METAL" --> Metal["MetalDriver"]
    BackendSelect -- "WEBGPU" --> WebGPU["WebGPUDriver"]
    BackendSelect -- "NOOP" --> NoOp["NoopDriver"]
    
    PlatformDefault -- "Android" --> OpenGL
    PlatformDefault -- "Windows/Linux" --> Vulkan
    PlatformDefault -- "macOS/iOS" --> Metal
    PlatformDefault -- "Web" --> WebGPU
```

The backend enum is defined in `DriverEnums.h`:

| Backend | Value | Description |
| :--- | :--- | :--- |
| `DEFAULT` | 0 | Automatically selects an appropriate driver for the platform |
| `OPENGL` | 1 | Selects the OpenGL/ES driver (default on Android) |
| `VULKAN` | 2 | Selects the Vulkan driver (default on Linux/Windows) |
| `METAL` | 3 | Selects the Metal driver (default on macOS/iOS) |
| `WEBGPU` | 4 | Selects the WebGPU driver on supported platforms |
| `NOOP` | 5 | Selects the no-op driver for testing purposes |

Sources: [filament/backend/include/backend/DriverEnums.h:161-168](), [filament/backend/include/backend/DriverEnums.h:176-185]()

## Driver Interface and Command Dispatching

All backends implement the `Driver` interface, which defines methods for resource creation, state management, and command submission. The interface uses a macro-based system defined in `DriverAPI.inc` that generates method signatures for three patterns:

1.  **Asynchronous commands** (`DECL_DRIVER_API`): Enqueued to command buffer.
2.  **Two-phase resource creation** (`DECL_DRIVER_API_RETURN`): Split into `createXXXS()` (allocate handle synchronously) and `createXXXR()` (initialize resource asynchronously).
3.  **Synchronous operations** (`DECL_DRIVER_API_SYNCHRONOUS`): Execute immediately on the driver thread.

**Command Dispatching Flow**

```mermaid
graph LR
    subgraph "Frontend Thread"
        Engine["Engine"] --> DriverAPI["DriverAPI"]
        DriverAPI --> CommandBuffer["CommandBufferQueue"]
    end
    
    subgraph "Backend Thread"
        CommandBuffer --> Dispatcher["Dispatcher"]
        Dispatcher --> ConcreteDispatcher["ConcreteDispatcher<T>"]
        ConcreteDispatcher --> DriverImpl["Driver Implementation"]
    end
    
    subgraph "Driver Methods"
        DriverImpl --> CreateS["createTextureS()"]
        DriverImpl --> CreateR["createTextureR()"]
        DriverImpl --> Draw["draw()"]
    end
```

The `Dispatcher` pattern allows the same `Driver` interface to work with different execution models. The `ConcreteDispatcher<T>` template generates dispatch code that extracts command arguments from the command buffer and invokes the appropriate driver method.

Sources: [filament/backend/include/private/backend/DriverAPI.inc:42-133](), [filament/backend/src/opengl/OpenGLDriver.h:88-88](), [filament/backend/src/metal/MetalDriver.mm:109-111]()

## Handle System and Resource Types

Filament uses a type-safe handle system to reference backend resources. Handles are lightweight identifiers that map to backend-specific objects stored in the driver's memory arena.

**Handle Types and Backend Implementations**

| Handle Type | OpenGL Implementation | Metal Implementation | Purpose |
| :--- | :--- | :--- | :--- |
| `Handle<HwTexture>` | `GLTexture` | `MetalTexture` | Texture resources |
| `Handle<HwBufferObject>` | `GLBufferObject` | `MetalBufferObject` | UBO, SSBO, etc. |
| `Handle<HwProgram>` | `OpenGLProgram` | `MetalProgram` | Shader programs |
| `Handle<HwRenderTarget>` | `GLRenderTarget` | `MetalRenderTarget` | Framebuffer objects |
| `Handle<HwRenderPrimitive>` | `GLRenderPrimitive` | `MetalRenderPrimitive` | Geometry descriptors |
| `Handle<HwSwapChain>` | `GLSwapChain` | `MetalSwapChain` | Presentation surfaces |
| `Handle<HwVertexBuffer>` | `GLVertexBuffer` | `MetalVertexBuffer` | Vertex data bindings |
| `Handle<HwIndexBuffer>` | `GLIndexBuffer` | `MetalIndexBuffer` | Index data bindings |

**Handle Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Allocated: createXXXS()
    Allocated --> Initialized: createXXXR()
    Initialized --> InUse: Referenced by commands
    InUse --> Destroyed: destroyXXX()
    Destroyed --> [*]: Handle deallocated
    
    note right of Allocated
        Handle ID assigned via HandleAllocator
        Memory reserved in arena
    end note
    
    note right of Initialized
        Backend resource created
        Handle points to object
    end note
```

The `HandleAllocator` manages a pre-allocated memory arena for efficient handle allocation without dynamic memory allocation.

Sources: [filament/backend/include/backend/Handle.h:1-100](), [filament/backend/include/private/backend/HandleAllocator.h:44-48](), [filament/backend/src/opengl/OpenGLDriver.h:103-212](), [filament/backend/src/metal/MetalHandles.h:107-210]()

## Backend Common Patterns

Each backend follows similar internal patterns with API-specific variations.

**Backend Component Structure**

```mermaid
graph TD
    subgraph "Driver Layer"
        Driver["XXXDriver"]
        HandleAllocator["HandleAllocator"]
    end
    
    subgraph "Platform Layer"
        Platform["XXXPlatform"]
        SwapChain["XXXSwapChain"]
    end
    
    subgraph "State Management"
        Context["XXXContext"]
        StateCache["Pipeline/State Cache"]
    end
    
    subgraph "Resource Objects"
        Texture["XXXTexture"]
        Buffer["XXXBufferObject"]
        Program["XXXProgram"]
        RenderTarget["XXXRenderTarget"]
    end
    
    Driver --> HandleAllocator
    Driver --> Context
    Driver --> Platform
    Driver --> StateCache
    
    HandleAllocator --> Texture
    HandleAllocator --> Buffer
    HandleAllocator --> Program
    HandleAllocator --> RenderTarget
    
    Platform --> SwapChain
    Context --> StateCache
```

**Common Components:**
*   **Driver**: Implements the `Driver` interface, manages resources and command execution.
*   **Platform**: Provides OS-specific context creation and window system integration.
*   **Context**: Tracks graphics state, manages command buffers/encoders.
*   **State Cache**: Caches pipeline state objects, samplers, or other frequently-used state.
*   **Resource Objects**: Backend-specific implementations of textures, buffers, programs, etc.

Sources: [filament/backend/src/opengl/OpenGLDriver.h:84-212](), [filament/backend/src/metal/MetalDriver.h:54-63](), [filament/backend/src/metal/MetalContext.h:127-215]()

## Backend Overviews

### OpenGL Backend
Supports OpenGL 4.1+ on desktop and OpenGL ES 3.0+ on mobile/web. It determines its `FeatureLevel` at runtime by querying version and extensions.
*   **Key Files**: `OpenGLDriver.cpp`, `OpenGLContext.cpp`, `OpenGLState.cpp`.
*   For details, see [OpenGL Backend](#5.2).

Sources: [filament/backend/src/opengl/OpenGLContext.cpp:46-112]()

### Metal Backend
The preferred backend for macOS and iOS. It utilizes `MTLCommandBuffer` and `MTLRenderCommandEncoder` for efficient command submission.
*   **Key Files**: `MetalDriver.mm`, `MetalContext.h`, `MetalHandles.mm`.
*   For details, see [Metal Backend](#5.3).

Sources: [filament/backend/src/metal/MetalDriver.mm:113-180]()

### Vulkan Backend
The preferred backend for Linux and Windows. It provides explicit control over memory and synchronization.
*   **Key Files**: `VulkanDriver.cpp`, `VulkanPipelineCache.cpp`, `VulkanFboCache.cpp`.
*   For details, see [Vulkan Backend](#5.4).

### WebGPU Backend
Targets the modern WebGPU API, allowing high-performance graphics in browsers and cross-platform native environments via Dawn.
*   **Key Files**: `WebGPUDriver.cpp`, `WebGPUPlatform.cpp`.
*   For details, see [WebGPU Backend](#5.5).

### NoOp Backend
A dummy backend that performs no work, used for measuring CPU overhead of the engine and frontend.
*   **Key Files**: `NoopDriver.cpp`.

Sources: [filament/backend/src/noop/NoopDriver.cpp:30-43]()

---

