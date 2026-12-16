# Page: Filament Overview

# Filament Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- NEW_RELEASE_NOTES.md
- README.md
- RELEASE_NOTES.md
- android/filament-android/src/main/cpp/Engine.cpp
- android/filament-android/src/main/java/com/google/android/filament/Engine.java
- android/gradle.properties
- filament/include/filament/Engine.h
- filament/src/Engine.cpp
- filament/src/Material.cpp
- filament/src/MaterialParser.cpp
- filament/src/MaterialParser.h
- filament/src/details/Engine.cpp
- filament/src/details/Engine.h
- filament/src/details/Material.cpp
- filament/src/details/Material.h
- ios/CocoaPods/Filament.podspec
- ios/CocoaPods/README.md
- libs/filabridge/include/filament/MaterialChunkType.h
- web/filament-js/package.json

</details>



## Purpose and Scope

This document provides a high-level introduction to Filament, Google's real-time physically-based rendering (PBR) engine. It covers Filament's architectural philosophy, core components, cross-platform capabilities, and how the major subsystems fit together. 

For detailed information about specific subsystems, see:
- Core Concepts: [Core Concepts and Components](#1.1)
- Versioning and Material compatibility: [Versioning and Compatibility](#1.2)
- Engine implementation details: [Engine Architecture](#2)
- Rendering pipeline mechanics: [Rendering Pipeline](#3)
- Material system: [Material System](#4)
- Graphics backend implementations: [Graphics Backend Abstraction](#5)
- Asset loading: [Asset Loading and glTF Support](#6)

**Sources:** [README.md:1-60](), [filament/include/filament/Engine.h:96-187]()

## What is Filament?

Filament is a real-time physically-based rendering engine designed for cross-platform 3D graphics applications. It is optimized to be as small and efficient as possible, with particular focus on mobile platforms like Android and iOS, while also supporting desktop (Linux, macOS, Windows) and web (WebGL/WebAssembly) environments.

The engine provides a complete rendering solution including:
- Scene management with entities and components (ECS) [filament/include/filament/Engine.h:40-44]()
- Material compilation and shader generation [libs/filamat/include/]()
- Multiple graphics API backends (OpenGL, Metal, Vulkan, WebGPU, WebGL) [README.md:86-92]()
- Post-processing effects pipeline [README.md:123-132]()
- glTF 2.0 asset loading via `gltfio` [README.md:134-174]()

**Key Design Goals:**
- **Physically-based rendering**: Cook-Torrance BRDF, image-based lighting, and physical light units [README.md:96-110]().
- **Cross-platform**: Single C++ codebase supporting 6+ platforms via backend abstraction [README.md:81-84]().
- **Efficiency**: Minimal memory footprint and CPU overhead, using a clustered forward renderer [README.md:10-11](), [README.md:96]().
- **Flexibility**: Extensible material system and customizable shading models [README.md:99]().

**Sources:** [README.md:10-11](), [README.md:59-62](), [README.md:79-133](), [filament/include/filament/Engine.h:96-187]()

## Supported Platforms and Backends

Filament achieves cross-platform support through a backend abstraction layer that targets multiple graphics APIs:

| Platform | Graphics APIs | Distribution Method |
|----------|--------------|---------------------|
| Android | OpenGL ES 3.0+, Vulkan 1.0, WebGPU | Maven (`filament-android`) [README.md:34-47]() |
| iOS | Metal, OpenGL ES 3.0+ | CocoaPods (`Filament`) [ios/CocoaPods/Filament.podspec:1-9]() |
| Linux | OpenGL 4.1+, Vulkan 1.0, WebGPU | Native library |
| macOS | Metal, OpenGL 4.1+, Vulkan 1.0, WebGPU | Native library |
| Windows | OpenGL 4.1+, Vulkan 1.0, WebGPU | Native library |
| Web | WebGL 2.0, WebGPU | NPM (`filament`) [web/filament-js/package.json:1-9]() |

**Current Version:** 1.71.4 [RELEASE_NOTES.md:10](), [android/gradle.properties:2](), [web/filament-js/package.json:3]()

**Sources:** [README.md:82-92](), [android/gradle.properties:1-2](), [ios/CocoaPods/Filament.podspec:3](), [web/filament-js/package.json:3]()

## Architecture Overview

### High-Level System Architecture

Filament's architecture is organized into distinct layers. The system follows a command-oriented design where rendering commands flow from the application layer down through multiple abstraction layers to the GPU.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        PublicAPI["Public API<br/>Engine, Renderer, View, Scene"]
    end
    
    subgraph "Core Engine Layer (Frontend)"
        FEngine["FEngine"]
        FRenderer["FRenderer"]
        FView["FView"]
        ComponentMgrs["Component Managers<br/>RenderableManager<br/>LightManager<br/>TransformManager"]
    end
    
    subgraph "Rendering Subsystems"
        FrameGraph["FrameGraph"]
        PostProc["PostProcessManager"]
        ShadowMgr["ShadowMapManager"]
        MaterialSys["Material System<br/>FMaterial<br/>FMaterialInstance"]
    end
    
    subgraph "Backend Abstraction"
        DriverAPI["DriverApi<br/>Command Stream"]
        Driver["Driver Interface"]
    end
    
    subgraph "Platform Backends"
        GLDriver["OpenGLDriver"]
        VkDriver["VulkanDriver"]
        MTLDriver["MetalDriver"]
        WGPUDriver["WebGPUDriver"]
    end
    
    App --> PublicAPI
    PublicAPI --> FEngine
    FEngine --> FRenderer
    FEngine --> FView
    FEngine --> ComponentMgrs
    
    FRenderer --> FrameGraph
    FRenderer --> PostProc
    FRenderer --> ShadowMgr
    FView --> MaterialSys
    ComponentMgrs --> MaterialSys
    
    FrameGraph --> DriverAPI
    PostProc --> DriverAPI
    ShadowMgr --> DriverAPI
    MaterialSys --> DriverAPI
    
    DriverAPI --> Driver
    Driver --> GLDriver
    Driver --> VkDriver
    Driver --> MTLDriver
    Driver --> WGPUDriver
```

**Sources:** [filament/src/details/Engine.h:127-157](), [filament/src/details/Engine.cpp:185-212](), [filament/include/filament/Engine.h:188-230]()

### Code Entity Mapping

The following diagram maps Filament's major systems to their primary code entities and locations:

```mermaid
graph LR
    subgraph "Public API (Handles/Interfaces)"
        Engine["Engine<br/>filament/include/filament/Engine.h"]
        Renderer["Renderer<br/>filament/include/filament/Renderer.h"]
        View["View<br/>filament/include/filament/View.h"]
        Scene["Scene<br/>filament/include/filament/Scene.h"]
    end
    
    subgraph "Internal Implementation (Details)"
        FEngine["FEngine<br/>filament/src/details/Engine.h"]
        FRenderer["FRenderer<br/>filament/src/details/Renderer.h"]
        FView["FView<br/>filament/src/details/View.h"]
        FScene["FScene<br/>filament/src/details/Scene.h"]
    end
    
    subgraph "Component Managers"
        RenderableMgr["RenderableManager<br/>filament/src/components/RenderableManager.h"]
        LightMgr["LightManager<br/>filament/src/components/LightManager.h"]
        TransformMgr["TransformManager<br/>filament/src/components/TransformManager.h"]
    end
    
    subgraph "Material Pipeline"
        MaterialBuilder["MaterialBuilder<br/>libs/filamat/include/"]
        Matc["matc tool<br/>tools/matc/"]
        FMaterial["FMaterial<br/>filament/src/details/Material.h"]
    end
    
    subgraph "Backend Layer"
        DriverAPI["DriverApi<br/>filament/backend/include/private/backend/DriverApi.h"]
        CommandStream["CommandStream<br/>filament/backend/include/private/backend/CommandStream.h"]
    end
    
    Engine --> FEngine
    Renderer --> FRenderer
    View --> FView
    Scene --> FScene
    
    FEngine --> RenderableMgr
    FEngine --> LightMgr
    FEngine --> TransformMgr
    
    MaterialBuilder --> FMaterial
    Matc --> FMaterial
    
    FEngine --> DriverAPI
    DriverAPI --> CommandStream
```

**Sources:** [filament/src/details/Engine.h:20-67](), [filament/src/details/Engine.cpp:23-45](), [filament/include/filament/Engine.h:52-77]()

## Core Components

### Engine (FEngine)

The `Engine` class is the central factory and lifecycle manager for all Filament resources [filament/include/filament/Engine.h:98-100](). Applications interact with the public `Engine` interface, which delegates to the internal `FEngine` implementation [filament/src/details/Engine.h:127]().

**Key Responsibilities:**
- Creating and destroying rendering resources like `Renderer`, `View`, `Scene`, `Camera`, and `Material` [filament/src/Engine.cpp:106-228]().
- Managing resource lifecycle through handle-based tracking [filament/src/details/Engine.h:28]().
- Coordinating the threading model, typically separating the application frontend from the hardware backend [filament/src/details/Engine.cpp:212-215]().
- Managing the `DriverApi` command buffer queue [filament/src/details/Engine.h:137-157]().

For details on resource management and threading, see [Core Concepts and Components](#1.1).

**Sources:** [filament/include/filament/Engine.h:188-230](), [filament/src/details/Engine.h:127-175](), [filament/src/Engine.cpp:106-228]()

### Renderer (FRenderer)

The `Renderer` orchestrates the frame rendering process [filament/include/filament/Engine.h:186](). It coordinates all rendering passes and manages the submission of commands to the graphics hardware.

**Key Responsibilities:**
- Frame lifecycle management via `beginFrame`, `render`, and `endFrame` [filament/include/filament/Engine.h:136-138]().
- Interacting with the `SwapChain` to manage the native renderable surface [filament/include/filament/Engine.h:179-182]().

For detailed frame orchestration, see [Rendering Pipeline](#3).

**Sources:** [filament/include/filament/Engine.h:114-147](), [filament/src/details/Renderer.h]()

### View (FView)

A `View` defines the rendering parameters for a specific pass [filament/include/filament/Engine.h:123](). It combines a `Scene` (what to render) with a `Camera` (the perspective) and a viewport [filament/include/filament/Engine.h:130-132]().

**Sources:** [filament/include/filament/Engine.h:123-132](), [filament/src/details/View.h]()

### Scene (FScene)

A `Scene` is a container for entities that represent renderable objects and lights [filament/include/filament/Engine.h:122](). It uses an Entity-Component-System (ECS) architecture where entities are managed by specialized managers:
- `RenderableManager`: Associates geometry and materials with entities [filament/src/details/Engine.h:33]().
- `LightManager`: Manages light sources (directional, point, spot) [filament/src/details/Engine.h:32]().
- `TransformManager`: Handles hierarchical transforms [filament/src/details/Engine.h:34]().

**Sources:** [filament/include/filament/Engine.h:75-77](), [filament/src/details/Engine.h:31-34]()

### Material System

Materials define the visual appearance of surfaces. Filament's material system uses a pre-compiled approach where `.mat` files are processed by the `matc` tool into `.filamat` binary packages [RELEASE_NOTES.md:31]().

**Key Classes:**
- `Material`: Represents the compiled shader and metadata [filament/src/details/Material.h:64]().
- `MaterialInstance`: Stores per-object parameter values (textures, colors, etc.) [filament/src/details/MaterialInstance.h]().
- `Material::Builder`: Runtime API for creating materials from binary packages [filament/src/details/Material.cpp:101-158]().

Materials must be recompiled when the engine's material version changes, indicated by **[⚠️ New Material Version]** in release notes [RELEASE_NOTES.md:31, 42, 136]().

For comprehensive material documentation, see [Material System](#4).

**Sources:** [filament/src/details/Material.h:64-187](), [filament/src/details/Material.cpp:160-187](), [RELEASE_NOTES.md:31-43]()

## Versioning and Compatibility

Filament targets C++20 [RELEASE_NOTES.md:152](). It follows a versioning scheme where binary compatibility and material compatibility are primary concerns.

- **Material Versioning**: Changes to the shader generator or binary format trigger a "New Material Version", requiring users to recompile their `.filamat` files [RELEASE_NOTES.md:31, 136]().
- **Feature Levels**: The engine supports different `FeatureLevel` tiers to accommodate various hardware capabilities [filament/src/details/Engine.h:209-215]().

For versioning details, see [Versioning and Compatibility](#1.2).

**Sources:** [RELEASE_NOTES.md:1-152](), [filament/src/details/Engine.h:209-215]()

## Build System and Tools

Filament includes a suite of host-side tools for asset processing:
- `matc`: Material compiler [RELEASE_NOTES.md:31]().
- `cmgen`: Image-based lighting (IBL) generator [README.md:16]().
- `filamesh`: Mesh processing tool.
- `mipgen`: Mipmap generation tool.

**Sources:** [README.md:16-19](), [android/gradle.properties:25-26]()

---

# Page: Core Concepts and Components

# Core Concepts and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- NEW_RELEASE_NOTES.md
- README.md
- RELEASE_NOTES.md
- android/filament-android/src/main/cpp/Camera.cpp
- android/filament-android/src/main/cpp/Engine.cpp
- android/filament-android/src/main/cpp/LightManager.cpp
- android/filament-android/src/main/cpp/RenderableManager.cpp
- android/filament-android/src/main/java/com/google/android/filament/Asserts.java
- android/filament-android/src/main/java/com/google/android/filament/Camera.java
- android/filament-android/src/main/java/com/google/android/filament/Engine.java
- android/filament-android/src/main/java/com/google/android/filament/Fence.java
- android/filament-android/src/main/java/com/google/android/filament/LightManager.java
- android/filament-android/src/main/java/com/google/android/filament/RenderableManager.java
- android/gradle.properties
- filament/include/filament/Camera.h
- filament/include/filament/Engine.h
- filament/include/filament/Fence.h
- filament/include/filament/InstanceBuffer.h
- filament/include/filament/LightManager.h
- filament/include/filament/RenderableManager.h
- filament/include/filament/Scene.h
- filament/src/Camera.cpp
- filament/src/Engine.cpp
- filament/src/InstanceBuffer.cpp
- filament/src/Material.cpp
- filament/src/MaterialParser.cpp
- filament/src/MaterialParser.h
- filament/src/RenderPrimitive.cpp
- filament/src/RenderPrimitive.h
- filament/src/RenderableManager.cpp
- filament/src/Scene.cpp
- filament/src/components/LightManager.cpp
- filament/src/components/LightManager.h
- filament/src/components/RenderableManager.cpp
- filament/src/components/RenderableManager.h
- filament/src/components/TransformManager.cpp
- filament/src/components/TransformManager.h
- filament/src/details/Camera.cpp
- filament/src/details/Camera.h
- filament/src/details/Engine.cpp
- filament/src/details/Engine.h
- filament/src/details/Fence.cpp
- filament/src/details/Fence.h
- filament/src/details/InstanceBuffer.cpp
- filament/src/details/InstanceBuffer.h
- filament/src/details/Material.cpp
- filament/src/details/Material.h
- filament/src/details/Scene.cpp
- filament/src/details/Scene.h
- filament/test/filament_test.cpp
- ios/CocoaPods/Filament.podspec
- ios/CocoaPods/README.md
- libs/filabridge/include/filament/MaterialChunkType.h
- libs/utils/include/utils/Entity.h
- libs/utils/include/utils/EntityManager.h
- libs/utils/include/utils/SingleInstanceComponentManager.h
- libs/utils/src/EntityManager.cpp
- libs/utils/src/EntityManagerImpl.h
- libs/utils/src/SingleInstanceComponentManager.cpp
- web/filament-js/package.json

</details>



## Purpose and Scope

This document introduces the fundamental architectural concepts and core components of Filament. It covers the main entry point (`Engine`), the primary rendering objects (`Renderer`, `View`, `Scene`), the entity-component system, the material abstraction, and the backend driver interface. This page provides the conceptual foundation needed to understand how Filament's cross-platform rendering architecture works.

For information about the detailed rendering pipeline and frame orchestration, see [Frame Orchestration and RenderPass System](#3.1). For material compilation and shader generation specifics, see [Shader Compilation Pipeline](#4.2). For backend-specific implementation details, see [Backend Architecture and Driver Interface](#5.1).

---

## The Engine: Central Hub

The `Engine` class is Filament's main entry point and resource manager. It represents (or is associated with) a hardware graphics context (e.g., OpenGL ES, Vulkan, Metal, or WebGPU context) and maintains the lifecycle of all rendering resources.

### Engine Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Resource Tracking** | Tracks all user-created objects (buffers, textures, materials, scenes, etc.) |
| **Backend Management** | Manages the rendering thread and hardware driver |
| **Component Managers** | Provides access to `RenderableManager`, `LightManager`, `TransformManager`, `CameraManager` |
| **Memory Management** | Manages arenas for per-frame and per-render-pass allocations |
| **Feature Level** | Determines supported rendering features based on hardware capabilities |

### Engine Creation and Configuration

```mermaid
graph TD
    Builder["Engine::Builder"]
    Config["Engine::Config"]
    Backend["Backend Selection<br/>(OpenGL/Vulkan/Metal/WebGPU/WebGL)"]
    Platform["Platform Interface"]
    FEngine["FEngine<br/>(Internal Implementation)"]
    Driver["backend::Driver"]
    DriverThread["Driver Thread<br/>(if threading enabled)"]
    
    Builder -->|"configure"| Config
    Builder -->|"select"| Backend
    Builder -->|"optional"| Platform
    Builder -->|"build()"| FEngine
    FEngine -->|"creates"| Driver
    FEngine -->|"spawns"| DriverThread
    
    Config -->|"commandBufferSizeMB<br/>perRenderPassArenaSizeMB<br/>stereoscopicType<br/>jobSystemThreadCount"| FEngine
```

**Sources:** [filament/include/filament/Engine.h:185-450](), [filament/src/details/Engine.h:137-162](), [filament/src/details/Engine.cpp:136-186]()

The `Engine` is created through a builder pattern. In multi-threaded builds, the engine spawns a dedicated driver thread for issuing GPU commands. The internal implementation `FEngine` manages the `CommandBufferQueue` that decouples the main thread from the driver thread.

```mermaid
graph LR
    MainThread["Main Thread<br/>(Application)"]
    CommandQueue["CommandBufferQueue<br/>Circular Buffer"]
    DriverThread["Driver Thread"]
    GPUDriver["backend::Driver"]
    
    MainThread -->|"DriverApi calls"| CommandQueue
    CommandQueue -->|"dequeue"| DriverThread
    DriverThread -->|"execute"| GPUDriver
```

**Sources:** [filament/src/details/Engine.h:667](), [filament/src/Engine.cpp:62-82]()

### Key Engine Methods

| Method | Purpose |
|--------|---------|
| `create()` / `destroy()` | Static factory methods for engine lifecycle |
| `createRenderer()` | Creates a `Renderer` instance |
| `createView()` | Creates a `View` instance |
| `createScene()` | Creates a `Scene` instance |
| `createSwapChain()` | Creates a `SwapChain` from native window |
| `createCamera()` | Creates a `Camera` component |
| `getEntityManager()` | Returns the `EntityManager` for entity operations |
| `getRenderableManager()` | Returns manager for renderable components |
| `getLightManager()` | Returns manager for light components |
| `getTransformManager()` | Returns manager for transform components |

**Sources:** [filament/include/filament/Engine.h:100-184](), [filament/src/Engine.cpp:100-432]()

---

## Rendering Components

### Renderer: Frame Orchestration

The `Renderer` class orchestrates the rendering of a frame. It manages the swap chain presentation and invokes the rendering pipeline.

```mermaid
graph TD
    Renderer["Renderer"]
    SwapChain["SwapChain<br/>(Native Window)"]
    View["View<br/>(Camera + Scene + Settings)"]
    
    Renderer -->|"beginFrame(swapChain)"| SwapChain
    Renderer -->|"render(view)"| View
    Renderer -->|"endFrame()"| SwapChain
    
    View -->|"references"| Scene["Scene<br/>(Entity Collection)"]
    View -->|"references"| Camera["Camera<br/>(Projection + View Matrix)"]
```

**Typical Render Loop:**
```cpp
// From README.md example
if (renderer->beginFrame(swapChain)) {
    renderer->render(view);
    renderer->endFrame();
}
```

**Sources:** [README.md:113-143](), [filament/include/filament/Engine.h:173-181]()

### View: Render Configuration

A `View` represents a rendering configuration - it connects a `Camera` and a `Scene` and defines rendering parameters like viewport, post-processing settings, and rendering quality.

| View Property | Description |
|---------------|-------------|
| **Scene** | Which scene to render |
| **Camera** | Camera to render from |
| **Viewport** | Screen region to render into |
| **Post-processing** | Bloom, TAA, DOF, color grading, etc. |
| **Shadow Settings** | Shadow map configuration |
| **Ambient Occlusion** | SSAO configuration |
| **Dynamic Resolution** | Adaptive resolution scaling |

**Sources:** [filament/include/filament/Engine.h:69](), [filament/src/details/Engine.h:129]()

### Scene: Entity Container

A `Scene` is a container for entities. It doesn't define a spatial hierarchy itself but rather tracks which entities should be rendered. The spatial relationships are managed by the `TransformManager` component system.

```mermaid
graph TD
    Scene["Scene"]
    Entities["Entity Collection"]
    IndirectLight["IndirectLight<br/>(IBL)"]
    Skybox["Skybox"]
    
    Scene -->|"contains"| Entities
    Scene -->|"optional"| IndirectLight
    Scene -->|"optional"| Skybox
    
    Entities -->|"entities with"| RenderableComp["Renderable Component"]
    Entities -->|"entities with"| LightComp["Light Component"]
    Entities -->|"entities with"| TransformComp["Transform Component"]
```

**Sources:** [filament/include/filament/Engine.h:62](), [filament/src/Engine.cpp:108-110]()

### SwapChain: Native Surface Representation

A `SwapChain` represents an operating system's native renderable surface - typically a window or view. It's created from a native handle appropriate for each platform:
- **Android**: `ANativeWindow*`
- **iOS**: `CAEAGLLayer*` or `CAMetalLayer*`
- **Desktop**: `HWND` (Windows), `NSView*` (macOS), native X11/Wayland handle (Linux)
- **Headless**: Width and height dimensions

**Sources:** [filament/include/filament/Engine.h:173-183](), [README.md:176-181]()

---

## Entity-Component System

Filament uses an Entity-Component-System (ECS) architecture for scene management. Entities are lightweight integer IDs, and components are managed by specialized managers.

```mermaid
graph TD
    EntityManager["utils::EntityManager<br/>(Create/Destroy Entities)"]
    Entity["Entity<br/>(uint32_t ID)"]
    
    RenderableManager["RenderableManager<br/>(Geometry + Material)"]
    LightManager["LightManager<br/>(Light Sources)"]
    TransformManager["TransformManager<br/>(Position, Rotation, Scale)"]
    CameraManager["CameraManager<br/>(Projection Matrices)"]
    
    EntityManager -->|"creates"| Entity
    
    Entity -.->|"add component"| RenderableManager
    Entity -.->|"add component"| LightManager
    Entity -.->|"add component"| TransformManager
    Entity -.->|"add component"| CameraManager
    
    RenderableManager -->|"references"| VertexBuffer["VertexBuffer"]
    RenderableManager -->|"references"| IndexBuffer["IndexBuffer"]
    RenderableManager -->|"references"| MaterialInstance["MaterialInstance"]
    
    TransformManager -->|"defines"| SceneGraph["Scene Graph Hierarchy"]
```

**Sources:** [filament/src/details/Engine.h:31-34](), [filament/src/details/Engine.h:619-623](), [README.md:201-211]()

### Component Managers

Each component manager is accessed through the `Engine`:

```cpp
// From typical usage pattern
EntityManager& entityManager = engine->getEntityManager();
RenderableManager& renderableManager = engine->getRenderableManager();
TransformManager& transformManager = engine->getTransformManager();
LightManager& lightManager = engine->getLightManager();
```

**Key Managers:**

| Manager | Purpose | File Reference |
|---------|---------|----------------|
| `RenderableManager` | Manages geometry and material bindings | [filament/src/details/Engine.h:231-237]() |
| `LightManager` | Manages light sources | [filament/src/details/Engine.h:239-245]() |
| `TransformManager` | Manages spatial transforms and hierarchy | [filament/src/details/Engine.h:251-253]() |
| `CameraManager` | Manages camera components | [filament/src/details/Engine.h:247-249]() |

**Sources:** [filament/include/filament/Engine.h:365-379](), [filament/src/details/Engine.h:231-257]()

---

## Material System

The material system is Filament's shader abstraction. It consists of two main classes: `Material` (the compiled shader definition) and `MaterialInstance` (a specific parameterization).

```mermaid
graph TD
    MatcTool["matc Tool<br/>(Material Compiler)"]
    MatFile[".mat Source File"]
    FilamatPackage[".filamat Binary Package"]
    
    MaterialBuilder["Material::Builder"]
    Material["Material<br/>(Shader Definition)"]
    DefaultInstance["Default MaterialInstance"]
    UserInstance["User MaterialInstance<br/>(Custom Parameters)"]
    
    MatFile -->|"compile"| MatcTool
    MatcTool -->|"generates"| FilamatPackage
    
    FilamatPackage -->|"package(data, size)"| MaterialBuilder
    MaterialBuilder -->|"build(engine)"| Material
    
    Material -->|"getDefaultInstance()"| DefaultInstance
    Material -->|"createInstance(name)"| UserInstance
    
    UserInstance -->|"inherits parameters"| DefaultInstance
```

**Sources:** [filament/src/details/Material.h:65-74](), [filament/src/details/Material.cpp:139-146](), [filament/src/Material.cpp:37-39]()

### Material vs MaterialInstance

| Aspect | Material | MaterialInstance |
|--------|----------|------------------|
| **Purpose** | Immutable shader definition | Mutable parameter values |
| **Creation** | Built from `.filamat` package | Created from `Material` |
| **Sharing** | Shared across many instances | Unique per object/usage |
| **Parameters** | Defines parameter schema | Sets parameter values |
| **Variants** | Manages shader variants | Uses appropriate variant |

### Material Definition Structure

```mermaid
graph LR
    Material["FMaterial"]
    
    UIB["UniformInterfaceBlock<br/>(UBO Parameters)"]
    SIB["SamplerInterfaceBlock<br/>(Texture Samplers)"]
    Variants["Shader Variants<br/>(Feature Combinations)"]
    Programs["Cached HwProgram Handles"]
    DescLayout["DescriptorSetLayout"]
    
    Material -->|"contains"| UIB
    Material -->|"contains"| SIB
    Material -->|"manages"| Variants
    Material -->|"caches"| Programs
    Material -->|"defines"| DescLayout
```

**Sources:** [filament/src/details/Material.h:79-83](), [filament/src/MaterialParser.h:55-89]()

### Material Properties

Materials define rendering behavior through numerous properties:

| Property | Description |
|----------|-------------|
| `Shading` | Lit, Unlit, Cloth, Subsurface, Specular Glossiness |
| `BlendingMode` | Opaque, Transparent, Add, Multiply, Fade, Masked |
| `VertexDomain` | Object space, World space, Device space |
| `MaterialDomain` | Surface, Post-process, Compute |
| `CullingMode` | None, Front, Back, Front and Back |
| `DepthWrite` | Enable/disable depth buffer writes |
| `DepthTest` | Enable/disable depth testing |
| `DoubleSided` | Whether to render both sides |
| `AlphaToCoverage` | Enable alpha to coverage for MSAA |

**Sources:** [filament/src/details/Material.h:177-211](), [filament/src/Material.cpp:45-135]()

### Material Compilation and Variants

Materials are compiled into multiple shader variants based on rendering features. The `Variant` system generates permutations for:
- Directional lighting (DIR)
- Dynamic lighting (DYN)
- Shadow receiving (SRE)
- Skinning (SKN)
- Fog (FOG)
- Screen-space refraction (SSR)
- Stereoscopic rendering (STE)
- And more...

**Sources:** [filament/src/details/Material.cpp:347-360](), [filament/src/details/Material.h:127-143]()

---

## Backend Abstraction Layer

Filament abstracts multiple graphics APIs through a unified driver interface. This allows the same high-level rendering code to run on OpenGL, Vulkan, Metal, and WebGPU.

```mermaid
graph TD
    DriverAPI["DriverApi<br/>(Command Stream Builder)"]
    CommandQueue["CommandBufferQueue"]
    DriverInterface["backend::Driver<br/>(Abstract Interface)"]
    
    OpenGLDriver["OpenGLDriver"]
    VulkanDriver["VulkanDriver"]
    MetalDriver["MetalDriver"]
    WebGPUDriver["WebGPUDriver"]
    
    DriverAPI -->|"queues commands"| CommandQueue
    CommandQueue -->|"dispatches"| DriverInterface
    
    DriverInterface -.->|"implements"| OpenGLDriver
    DriverInterface -.->|"implements"| VulkanDriver
    DriverInterface -.->|"implements"| MetalDriver
    DriverInterface -.->|"implements"| WebGPUDriver
    
    OpenGLDriver -->|"GL calls"| GPU["GPU Hardware"]
    VulkanDriver -->|"Vulkan commands"| GPU
    MetalDriver -->|"Metal commands"| GPU
    WebGPUDriver -->|"WebGPU commands"| GPU
```

**Sources:** [filament/src/details/Engine.h:147](), [filament/src/details/Engine.h:603-604]()

### Handle-Based Resource Management

Filament uses opaque typed handles to reference GPU resources. This provides type safety and enables efficient resource tracking:

```mermaid
graph LR
    HighLevel["High-Level Object<br/>(e.g., FTexture)"]
    Handle["backend::Handle<br/>&lt;HwTexture&gt;"]
    Driver["Driver"]
    GPUResource["GPU Resource<br/>(Texture Object)"]
    
    HighLevel -->|"contains"| Handle
    Handle -->|"passed to"| Driver
    Driver -->|"manages"| GPUResource
```

Common handle types:
- `Handle<HwProgram>` - Shader programs
- `Handle<HwTexture>` - Textures
- `Handle<HwBufferObject>` - Buffers (vertex, index, uniform)
- `Handle<HwRenderPrimitive>` - Drawable primitives
- `Handle<HwRenderTarget>` - Framebuffers

**Sources:** [filament/src/details/Engine.h:603-605](), [filament/src/details/Engine.cpp:359-361]()

### Command Buffer Architecture

Filament uses a command buffer system to decouple the main thread from the driver thread:

```mermaid
sequenceDiagram
    participant App as Application Thread
    participant API as DriverApi
    participant Queue as CommandBufferQueue
    participant Driver as Driver Thread
    participant GPU as GPU

    App->>API: setTexture(...)
    API->>Queue: write command
    
    App->>API: draw(...)
    API->>Queue: write command
    
    App->>API: flush()
    
    Queue->>Driver: dequeue commands
    Driver->>GPU: execute GL/Vulkan/Metal calls
```

**Sources:** [filament/src/details/Engine.h:667-668](), [filament/include/filament/Engine.h:224-289]()

---

## Resource Lifecycle Management

All Filament resources follow a consistent lifecycle pattern:

```mermaid
stateDiagram-v2
    [*] --> Builder: Create Builder
    Builder --> Built: build(engine)
    Built --> InUse: Used by Renderer
    InUse --> Destroyed: engine.destroy(resource)
    Destroyed --> [*]: Resource freed
    
    note right of Builder
        Configure properties
        Set parameters
    end note
    
    note right of InUse
        Referenced by Scene/View
        Commands reference it
    end note
```

### Resource Tracking

The `Engine` tracks all resources using `ResourceList<T>` templates:

```mermaid
graph TD
    Engine["FEngine"]
    
    Views["ResourceList&lt;FView&gt;"]
    Scenes["ResourceList&lt;FScene&gt;"]
    Materials["ResourceList&lt;FMaterial&gt;"]
    Textures["ResourceList&lt;FTexture&gt;"]
    Buffers["ResourceList&lt;FVertexBuffer&gt;"]
    MatInstances["Map&lt;FMaterial*, ResourceList&lt;FMaterialInstance&gt;&gt;"]
    
    Engine -->|"tracks"| Views
    Engine -->|"tracks"| Scenes
    Engine -->|"tracks"| Materials
    Engine -->|"tracks"| Textures
    Engine -->|"tracks"| Buffers
    Engine -->|"tracks"| MatInstances
```

**Sources:** [filament/src/details/Engine.h:632-662](), [filament/src/details/Engine.h:28]()

### Resource Destruction

Resources must be destroyed explicitly. Leaked resources are freed when the engine is destroyed, with warnings emitted:

```cpp
// Proper resource cleanup pattern
engine->destroy(view);
engine->destroy(scene);
engine->destroy(renderer);
engine->destroy(swapChain);
Engine::destroy(&engine);  // Clears the pointer
```

**Sources:** [README.md:139-144](), [filament/src/Engine.cpp:62-82]()

### Resource Validation

The engine provides validation methods to check resource validity:

| Method | Purpose |
|--------|---------|
| `isValid(const T*)` | Checks if resource exists in engine's tracking list |
| `isValidExpensive(const MaterialInstance*)` | Expensive validation with full checks |

**Sources:** [filament/src/Engine.cpp:224-286]()

---

## Memory Management

Filament uses custom memory arenas for efficient per-frame allocations:

```mermaid
graph TD
    HeapAllocator["HeapAllocatorArena<br/>(Long-lived allocations)"]
    PerRenderPassArena["PerRenderPassArena<br/>(Short-lived per-pass)"]
    CommandBuffer["CommandBufferQueue<br/>(Command storage)"]
    StreamAlloc["Stream Allocator<br/>(Temporary data)"]
    
    Engine["FEngine"] -->|"manages"| HeapAllocator
    Engine -->|"manages"| PerRenderPassArena
    Engine -->|"manages"| CommandBuffer
    Engine -->|"provides"| StreamAlloc
```

**Memory Configuration (Engine::Config):**

| Setting | Default | Purpose |
|---------|---------|---------|
| `commandBufferSizeMB` | 3 MiB | Total command buffer arena size |
| `minCommandBufferSizeMB` | 1 MiB | Minimum command buffer chunk |
| `perRenderPassArenaSizeMB` | 3 MiB | Per-frame temporary allocations |
| `perFrameCommandsSizeMB` | 2 MiB | High-level command storage |
| `driverHandleArenaSizeMB` | Platform default | Backend handle arena |

**Sources:** [filament/include/filament/Engine.h:224-289](), [filament/src/details/Engine.h:674-676](), [filament/src/details/Engine.cpp:256-263]()

---

## Feature Levels

Filament supports multiple feature levels to accommodate different hardware capabilities:

| Feature Level | Description | Minimum API |
|---------------|-------------|-------------|
| `FEATURE_LEVEL_0` | Basic features | OpenGL ES 2.0 |
| `FEATURE_LEVEL_1` | Standard features (default) | OpenGL ES 3.0 |
| `FEATURE_LEVEL_2` | Enhanced features | OpenGL ES 3.1 + extensions |
| `FEATURE_LEVEL_3` | Full features | OpenGL ES 3.1 + more textures |

The active feature level is determined at runtime based on:
1. Builder-specified desired level
2. Backend-supported maximum level
3. Hardware capabilities

```cpp
// Query and set feature level
FeatureLevel supported = engine->getSupportedFeatureLevel();
FeatureLevel active = engine->setActiveFeatureLevel(desired);
```

**Sources:** [filament/include/filament/Engine.h:434-444](), [filament/src/details/Engine.h:203-209](), [filament/src/details/Engine.cpp:330-334]()

---

## Thread Model

Filament's threading model varies by build configuration:

### Multi-threaded Build (Desktop/Mobile)

```mermaid
graph LR
    MainThread["Main Thread<br/>(Application + API calls)"]
    WorkerThreads["JobSystem Worker Threads<br/>(Culling, sorting, etc.)"]
    DriverThread["Driver Thread<br/>(GPU command submission)"]
    
    MainThread -->|"parallel work"| WorkerThreads
    MainThread -->|"command queue"| DriverThread
    WorkerThreads -->|"async tasks"| MainThread
```

### Single-threaded Build (WebAssembly)

```mermaid
graph LR
    MainThread["Main Thread<br/>(All operations)"]
    
    MainThread -->|"execute()"| Rendering["Immediate rendering"]
```

**Thread Count Configuration:**
- Automatic: `hardware_concurrency - 2` (for user + backend threads)
- Manual: Set via `Engine::Config::jobSystemThreadCount`

**Sources:** [filament/include/filament/Engine.h:160-171](), [filament/src/details/Engine.cpp:304-314]()

---

## Summary: Core Object Relationships

```mermaid
graph TD
    App["Application"]
    Engine["Engine<br/>(Resource Manager)"]
    Renderer["Renderer<br/>(Frame Orchestrator)"]
    View["View<br/>(Render Config)"]
    Scene["Scene<br/>(Entity Container)"]
    Camera["Camera<br/>(Projection)"]
    SwapChain["SwapChain<br/>(Window Surface)"]
    
    Entity["Entity<br/>(ID)"]
    RenderableComp["Renderable Component<br/>(Geometry + Material)"]
    TransformComp["Transform Component<br/>(Position)"]
    LightComp["Light Component"]
    
    Material["Material<br/>(Shader Definition)"]
    MaterialInstance["MaterialInstance<br/>(Parameters)"]
    VertexBuffer["VertexBuffer"]
    IndexBuffer["IndexBuffer"]
    
    Driver["backend::Driver<br/>(OpenGL/Vulkan/Metal)"]
    
    App -->|"creates"| Engine
    Engine -->|"createRenderer()"| Renderer
    Engine -->|"createView()"| View
    Engine -->|"createScene()"| Scene
    Engine -->|"createSwapChain()"| SwapChain
    Engine -->|"createCamera()"| Camera
    Engine -->|"manages"| Driver
    
    View -->|"references"| Scene
    View -->|"references"| Camera
    Scene -->|"contains"| Entity
    
    Entity -->|"has"| RenderableComp
    Entity -->|"has"| TransformComp
    Entity -->|"has"| LightComp
    
    RenderableComp -->|"references"| MaterialInstance
    RenderableComp -->|"references"| VertexBuffer
    RenderableComp -->|"references"| IndexBuffer
    MaterialInstance -->|"instance of"| Material
    
    Renderer -->|"beginFrame()"| SwapChain
    Renderer -->|"render()"| View
    Renderer -->|"issues commands to"| Driver
```

**Sources:** [README.md:92-184](), [filament/include/filament/Engine.h:92-184](), [filament/src/details/Engine.h:137-280]()

---

# Page: Versioning and Compatibility

# Versioning and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- NEW_RELEASE_NOTES.md
- README.md
- RELEASE_NOTES.md
- android/gradle.properties
- ios/CocoaPods/Filament.podspec
- ios/CocoaPods/README.md
- libs/filabridge/include/private/filament/EngineEnums.h
- web/filament-js/package.json

</details>



This document explains Filament's versioning system, binary compatibility requirements, and release management practices. It covers how the engine version relates to material format versions, why tool and runtime versions must match, and how to handle version updates and material recompilation.

For information about the material compilation pipeline itself, see [Shader Compilation Pipeline](#4.2). For release artifacts and distribution, see [Platform Integration](#8).

---

## Semantic Versioning Scheme

Filament follows semantic versioning with the format `MAJOR.MINOR.PATCH`:

```mermaid
graph LR
    Version["Version 1.71.4"]
    Version --> Major["Major: 1<br/>Breaking API changes"]
    Version --> Minor["Minor: 71<br/>New features,<br/>Material version changes"]
    Version --> Patch["Patch: 4<br/>Bug fixes"]
```

**Sources:** [README.md:15-19](), [web/filament-js/package.json:3](), [android/gradle.properties:2](), [ios/CocoaPods/Filament.podspec:3]()

### Version Number Components

| Component | Increment Triggers | Binary Compatibility |
|-----------|-------------------|---------------------|
| **Major** | Breaking API changes, architectural overhauls | Not preserved |
| **Minor** | New features, material version changes, non-breaking additions | Often not preserved for materials |
| **Patch** | Bug fixes, optimizations without format changes | Usually preserved |

The current stable version across all platforms is **1.71.4**, as evidenced by:
- Android Maven: `com.google.android.filament:filament-android:1.71.4` [README.md:34]()
- iOS CocoaPods: `pod 'Filament', '~> 1.71.4'` [README.md:53]()
- Web npm: `"version": "1.71.4"` [web/filament-js/package.json:3]()

**Sources:** [README.md:15-56](), [web/filament-js/package.json:1-32](), [android/gradle.properties:1-2](), [ios/CocoaPods/Filament.podspec:1-9]()

---

## Material Version System

Filament maintains a **separate material format version** from the engine version. Materials compiled with one material version may not be compatible with engines expecting a different version. The engine targets a specific material version to ensure that features like UBO layouts and shader variants match internal expectations.

```mermaid
graph TB
    subgraph "Engine v1.71.0"
        Engine["FEngine"]
        MaterialLoader["Material Package Loader"]
    end
    
    subgraph "Material Format Versions"
        MatV_Old["Material Format (v1.70)"]
        MatV_New["Material Format (v1.71)"]
    end
    
    subgraph "Compiled Materials"
        OldMat["material.filamat<br/>Legacy Format"]
        NewMat["material.filamat<br/>Token Stream Format"]
    end
    
    Engine --> MaterialLoader
    MaterialLoader --> |"Compatible"| NewMat
    MaterialLoader --> |"Incompatible"| OldMat
    
    NewMat -.-> MatV_New
    OldMat -.-> MatV_Old
```

**Material Version Changes in Release Notes**

Release notes use specific markers to indicate material compatibility impact:

| Marker | Meaning | Action Required |
|--------|---------|-----------------|
| **⚠️ Recompile Materials** | Material binary format unchanged, but shader code updated | Recompile existing `.mat` files with new `matc` |
| **⚠️ New Material Version** | Material binary format changed | Recompile all materials; old `.filamat` files incompatible |

**Sources:** [RELEASE_NOTES.md:1-64]()

### Recent Material Version Changes

Examples from release history:

```mermaid
timeline
    title Material Version Evolution
    v1.71.0 : Token Stream compression
            : ⚠️ New Material Version
    v1.70.0 : Shadow normal-bias calculations
            : ⚠️ New Material Version
    v1.69.0 : Custom attributes morphing
            : ⚠️ Recompile Materials
    v1.68.0 : Material Instances UBO uses dynamic offsets
            : ⚠️ Recompile Materials
    v1.65.0 : Froxel record buffer dynamically sized
            : ⚠️ New Material Version
```

Notable material format changes:
- **v1.71.0**: Better material compression using a Multi-Base Variable-Length Interleaved Token Stream [RELEASE_NOTES.md:31]()
- **v1.70.0**: Improved shadow normal-bias calculations [RELEASE_NOTES.md:42]()
- **v1.69.0**: Support for custom attributes morphing [RELEASE_NOTES.md:64]()
- **v1.68.0**: Material Instances' UBO descriptor uses dynamic offsets [RELEASE_NOTES.md:90]()
- **v1.65.0**: Intermediate froxel record buffer is now dynamically sized [RELEASE_NOTES.md:136]()

**Sources:** [RELEASE_NOTES.md:31-136]()

---

## Binary Compatibility Requirements

### Critical: Tool and Runtime Version Matching

The most important compatibility requirement in Filament is that **all tools must match the runtime library version**:

> "Make sure you always use tools from the same release as the runtime library. This is particularly important for `matc` (material compiler)."
> — [README.md:18-19]()

```mermaid
graph TB
    subgraph "Version 1.71.4 Tools"
        Matc["matc<br/>Material Compiler"]
        Cmgen["cmgen<br/>IBL Generator"]
        Filamesh["filamesh<br/>Mesh Converter"]
    end
    
    subgraph "Version 1.71.4 Runtime"
        Engine["Engine 1.71.4"]
        Material["Material System"]
    end
    
    subgraph "Incompatible"
        OldMatc["matc 1.68.0"]
        NewEngine["Engine 1.71.4"]
    end
    
    Matc --> |"Compatible"| Material
    Cmgen --> |"Compatible"| Engine
    Filamesh --> |"Compatible"| Engine
    
    OldMatc -.-> |"❌ Incompatible"| NewEngine
    
    style OldMatc stroke:#f00,stroke-width:2px
    style NewEngine stroke:#f00,stroke-width:2px
```

**Why Version Matching Matters:**

1. **Material Format Changes**: Each engine version expects specific material format structures (e.g., the Token Stream introduced in v1.71.0 [RELEASE_NOTES.md:31]()).
2. **Shader Code Generation**: The `matc` compiler generates shader code that matches the engine's internal shader infrastructure, such as UBO binding points defined in `EngineEnums.h` [libs/filabridge/include/private/filament/EngineEnums.h:39-73]().
3. **Specialization Constants**: Filament reserves specific specialization constant IDs (e.g., `BACKEND_FEATURE_LEVEL`). Updating these values necessitates a material version bump [libs/filabridge/include/private/filament/EngineEnums.h:75-110]().

**Sources:** [README.md:18-19](), [RELEASE_NOTES.md:31](), [libs/filabridge/include/private/filament/EngineEnums.h:75-110]()

---

## API Compatibility and Breaking Changes

Filament categorizes compatibility-breaking changes into distinct types:

### Breaking Change Categories

```mermaid
graph TB
    Changes["Breaking Changes"]
    
    Changes --> API["⚠️ API Change<br/>Function signature changes"]
    Changes --> APIBreak["⚠️ API BREAKAGE<br/>Complete API removal"]
    Changes --> Material["⚠️ Recompile Materials<br/>Shader code changes"]
    Changes --> MatVersion["⚠️ New Material Version<br/>Binary format change"]
    
    APIBreak --> Example1["v1.62.2: Remove<br/>Texture::generatePrefilterMipmap"]
    Material --> Example2["v1.69.0: Custom attributes<br/>morphing support"]
    MatVersion --> Example3["v1.71.0: Token Stream<br/>compression"]
```

**Recent Examples:**

- **v1.68.5**: "native" Streams are officially deprecated in favor of "acquired" streams [RELEASE_NOTES.md:68]().
- **v1.64.0**: Filament migrated to targeting **C++20** (previously C++17) [RELEASE_NOTES.md:152]().
- **v1.62.2**: Removed `Texture::generatePrefilterMipmap`, replaced by `libfilament-generatePrefilterMipmap` [RELEASE_NOTES.md:165]().

**Sources:** [RELEASE_NOTES.md:68-165]()

---

## Cross-Platform Version Consistency

All Filament distributions maintain synchronized version numbers across platforms:

| Platform | Distribution Method | Version Location | Current Version |
|----------|-------------------|------------------|-----------------|
| **Android** | Maven Central | `com.google.android.filament:filament-android` | 1.71.4 |
| **iOS** | CocoaPods | `pod 'Filament'` | 1.71.4 |
| **Web** | npm | `filament` package | 1.71.4 |
| **Desktop** | GitHub Releases | Binary archives | 1.71.4 |

**Version Synchronization:** All platforms are released simultaneously with identical version numbers to prevent cross-platform compatibility issues. For example, `ios/CocoaPods/Filament.podspec` and `android/gradle.properties` both specify `1.71.4` [ios/CocoaPods/Filament.podspec:3](), [android/gradle.properties:2]().

**Sources:** [android/gradle.properties:2](), [ios/CocoaPods/Filament.podspec:3](), [web/filament-js/package.json:3](), [README.md:34-53]()

---

## Release Management Process

### Release Notes Workflow

Filament uses a two-file system for managing release notes to maintain a clean history while allowing concurrent development.

```mermaid
graph LR
    Dev["Developer"]
    
    Dev --> |"1. Add notes to"| NewNotes["NEW_RELEASE_NOTES.md"]
    NewNotes --> |"2. During release"| ReleaseNotes["RELEASE_NOTES.md"]
    
    ReleaseNotes --> |"3. Version tag"| Tag["git tag v1.71.4"]
```

**Process:**
1. **During Development**: Contributors add release notes to `NEW_RELEASE_NOTES.md` [NEW_RELEASE_NOTES.md:3-4]().
2. **Branch Cut**: Notes are moved to `RELEASE_NOTES.md` under a new header [RELEASE_NOTES.md:6-8]().
3. **Cherry-picking**: For hotfixes in `rc/` branches, notes are added directly to `RELEASE_NOTES.md` [NEW_RELEASE_NOTES.md:5-6]().

**Sources:** [RELEASE_NOTES.md:1-8](), [NEW_RELEASE_NOTES.md:1-9]()

---

## Summary

Filament's versioning system prioritizes:

1. **Tool-Runtime Matching**: The `matc` version must strictly match the `Engine` version [README.md:18-19]().
2. **Material Integrity**: Explicit markers in release notes inform users when materials must be recompiled to avoid rendering errors [RELEASE_NOTES.md:31-42]().
3. **Modern Standards**: Migration to C++20 ensures the engine leverages modern language features [RELEASE_NOTES.md:152]().
4. **Cross-Platform Parity**: Identical versioning across Android, iOS, Web, and Desktop [android/gradle.properties:2](), [ios/CocoaPods/Filament.podspec:3]().

**Sources:** [README.md:15-56](), [RELEASE_NOTES.md:1-200](), [NEW_RELEASE_NOTES.md:1-9](), [android/gradle.properties:1-2](), [ios/CocoaPods/Filament.podspec:1-9](), [web/filament-js/package.json:1-32]()

---

# Page: Engine Architecture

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

# Page: Resource Management and Lifecycle

# Resource Management and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/common/CallbackUtils.cpp
- android/common/CallbackUtils.h
- android/common/NioUtils.cpp
- android/common/NioUtils.h
- android/filament-android/src/main/cpp/Engine.cpp
- android/filament-android/src/main/cpp/Filament.cpp
- android/filament-android/src/main/cpp/IndexBuffer.cpp
- android/filament-android/src/main/cpp/Material.cpp
- android/filament-android/src/main/cpp/MaterialInstance.cpp
- android/filament-android/src/main/cpp/MorphTargetBuffer.cpp
- android/filament-android/src/main/cpp/Stream.cpp
- android/filament-android/src/main/cpp/Texture.cpp
- android/filament-android/src/main/cpp/VertexBuffer.cpp
- android/filament-android/src/main/java/com/google/android/filament/Engine.java
- android/filament-android/src/main/java/com/google/android/filament/IndexBuffer.java
- android/filament-android/src/main/java/com/google/android/filament/Material.java
- android/filament-android/src/main/java/com/google/android/filament/MaterialInstance.java
- android/filament-android/src/main/java/com/google/android/filament/MorphTargetBuffer.java
- android/filament-android/src/main/java/com/google/android/filament/Stream.java
- android/filament-android/src/main/java/com/google/android/filament/Texture.java
- android/filament-android/src/main/java/com/google/android/filament/VertexBuffer.java
- filament/backend/include/backend/Handle.h
- filament/backend/include/private/backend/CommandStream.h
- filament/backend/include/private/backend/Driver.h
- filament/backend/include/private/backend/HandleAllocator.h
- filament/backend/src/CommandStream.cpp
- filament/backend/src/Driver.cpp
- filament/backend/src/Handle.cpp
- filament/backend/src/HandleAllocator.cpp
- filament/include/filament/BufferObject.h
- filament/include/filament/Engine.h
- filament/include/filament/IndexBuffer.h
- filament/include/filament/Material.h
- filament/include/filament/MaterialInstance.h
- filament/include/filament/MorphTargetBuffer.h
- filament/include/filament/SkinningBuffer.h
- filament/include/filament/Stream.h
- filament/include/filament/Texture.h
- filament/include/filament/VertexBuffer.h
- filament/src/Engine.cpp
- filament/src/IndexBuffer.cpp
- filament/src/Material.cpp
- filament/src/MaterialInstance.cpp
- filament/src/MaterialParser.cpp
- filament/src/MaterialParser.h
- filament/src/MorphTargetBuffer.cpp
- filament/src/SkinningBuffer.cpp
- filament/src/Stream.cpp
- filament/src/Texture.cpp
- filament/src/VertexBuffer.cpp
- filament/src/details/BufferObject.cpp
- filament/src/details/Engine.cpp
- filament/src/details/Engine.h
- filament/src/details/IndexBuffer.cpp
- filament/src/details/IndexBuffer.h
- filament/src/details/Material.cpp
- filament/src/details/Material.h
- filament/src/details/MaterialInstance.cpp
- filament/src/details/MaterialInstance.h
- filament/src/details/MorphTargetBuffer.cpp
- filament/src/details/MorphTargetBuffer.h
- filament/src/details/SkinningBuffer.cpp
- filament/src/details/SkinningBuffer.h
- filament/src/details/Stream.cpp
- filament/src/details/Stream.h
- filament/src/details/Texture.cpp
- filament/src/details/Texture.h
- filament/src/details/VertexBuffer.cpp
- filament/src/details/VertexBuffer.h
- libs/filabridge/include/filament/MaterialChunkType.h

</details>



This document describes how the Filament Engine manages the lifecycle of rendering resources, including creation, tracking, validation, and destruction. It covers the internal `ResourceList` template system, material parsing via `MaterialParser`, UBO batching, and cleanup procedures.

## Overview

The `FEngine` class maintains ownership and lifecycle management for all Filament resources created by the user. This includes renderable geometry, materials, textures, lights, cameras, views, and more. The engine uses a template-based tracking system to maintain lists of active resources, detect leaks, and ensure proper cleanup order during shutdown.

Key responsibilities:
- **Track all resources** created through the public API [filament/src/details/Engine.h:124-127]().
- **Validate resource handles** to detect use-after-free errors [filament/src/details/Engine.h:397-417]().
- **Enforce cleanup order** based on resource dependencies [filament/src/details/Engine.cpp:569-683]().
- **Detect leaked resources** and clean them up on shutdown [filament/src/details/Engine.cpp:111-113]().
- **Thread-safe access** for synchronization primitives (Fence, Sync) [filament/src/details/Engine.h:650-657]().

Sources: [filament/src/details/Engine.h:124-127](), [filament/src/details/Engine.cpp:111-113]().

## Resource Tracking System

### ResourceList Template

The engine tracks resources using the `ResourceList<T>` template, which maintains a list of active resources of a specific type. Each `ResourceList` is initialized with a descriptive name used for debugging and leak detection.

```mermaid
graph TB
    FEngine["FEngine"]
    
    subgraph "ResourceList Instances"
        BufferObjects["mBufferObjects<br/>ResourceList&lt;FBufferObject&gt;"]
        VertexBuffers["mVertexBuffers<br/>ResourceList&lt;FVertexBuffer&gt;"]
        IndexBuffers["mIndexBuffers<br/>ResourceList&lt;FIndexBuffer&gt;"]
        Materials["mMaterials<br/>ResourceList&lt;FMaterial&gt;"]
        Textures["mTextures<br/>ResourceList&lt;FTexture&gt;"]
        Views["mViews<br/>ResourceList&lt;FView&gt;"]
        Scenes["mScenes<br/>ResourceList&lt;FScene&gt;"]
        Renderers["mRenderers<br/>ResourceList&lt;FRenderer&gt;"]
    end
    
    subgraph "Thread-Safe Resources"
        FencesLock["mFenceListLock<br/>utils::Mutex"]
        Fences["mFences<br/>ResourceList&lt;FFence&gt;"]
        SyncsLock["mSyncListLock<br/>utils::Mutex"]
        Syncs["mSyncs<br/>ResourceList&lt;FSync&gt;"]
    end
    
    subgraph "Special: Material Instances"
        MaterialInstances["mMaterialInstances<br/>unordered_map&lt;FMaterial*, ResourceList&lt;FMaterialInstance&gt;&gt;"]
    end
    
    FEngine --> BufferObjects
    FEngine --> VertexBuffers
    FEngine --> IndexBuffers
    FEngine --> Materials
    FEngine --> Textures
    FEngine --> Views
    FEngine --> Scenes
    FEngine --> Renderers
    
    FEngine --> FencesLock
    FencesLock --> Fences
    FEngine --> SyncsLock
    SyncsLock --> Syncs
    
    FEngine --> MaterialInstances
```

Sources: [filament/src/details/Engine.h:632-662]().

### Tracked Resource Types

The engine maintains separate `ResourceList` instances for each resource type:

| Resource Type | Member Variable | Thread-Safe |
|--------------|----------------|-------------|
| `BufferObject` | `mBufferObjects` | No |
| `VertexBuffer` | `mVertexBuffers` | No |
| `IndexBuffer` | `mIndexBuffers` | No |
| `SkinningBuffer` | `mSkinningBuffers` | No |
| `MorphTargetBuffer` | `mMorphTargetBuffers` | No |
| `InstanceBuffer` | `mInstanceBuffers` | No |
| `IndirectLight` | `mIndirectLights` | No |
| `Material` | `mMaterials` | No |
| `Texture` | `mTextures` | No |
| `Skybox` | `mSkyboxes` | No |
| `ColorGrading` | `mColorGradings` | No |
| `RenderTarget` | `mRenderTargets` | No |
| `Renderer` | `mRenderers` | No |
| `View` | `mViews` | No |
| `Scene` | `mScenes` | No |
| `SwapChain` | `mSwapChains` | No |
| `Stream` | `mStreams` | No |
| `Fence` | `mFences` | **Yes** |
| `Sync` | `mSyncs` | **Yes** |

Sources: [filament/src/details/Engine.h:632-657]().

### Material Instance Tracking

Material instances are tracked differently from other resources. Instead of a single global list, they are organized by their parent material in an `unordered_map` [filament/src/details/Engine.h:662](). This allows Filament to enforce that instances are destroyed before their parent material [filament/src/details/Material.cpp:199-205]().

## Resource Lifecycle

### Creation Flow

Resource creation follows a two-phase pattern: configuration via a `Builder`, then instantiation and registration within the Engine.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Builder as "Resource::Builder"
    participant Engine as "FEngine"
    participant List as "ResourceList&lt;T&gt;"
    participant Resource as "FResource"
    
    App->>Builder: Configure builder
    App->>Builder: build(engine)
    Builder->>Engine: createXXX(builder)
    Engine->>Engine: create&lt;T&gt;(list, builder, ...)
    Engine->>Resource: new FResource(engine, builder)
    Resource-->>Engine: resource pointer
    Engine->>List: Insert resource
    List-->>Engine: Registration complete
    Engine-->>Builder: resource pointer
    Builder-->>App: resource pointer
```

The generic `create` template method handles registration by constructing the resource and inserting it into the appropriate `ResourceList` [filament/src/details/Engine.cpp:658-679]().

### Material Parsing and Chunk System

When a `Material` is built, Filament uses the `MaterialParser` to decode the binary `.filamat` package. This package is structured as a `ChunkContainer` containing various `ChunkType` data [filament/src/MaterialParser.cpp:83-90]().

| Chunk Type | Description |
|------------|-------------|
| `MaterialGlsl` | GLSL shader code for OpenGL backends |
| `MaterialSpirv` | SPIR-V bytecode for Vulkan backends |
| `MaterialMetal` | MSL shader code for Metal backends |
| `DictionaryText` | String dictionary for shader source compression |

The `MaterialParser` selects the appropriate shader language based on the engine's preferred languages and the chunks available in the package [filament/src/MaterialParser.cpp:161-172]().

Sources: [filament/src/MaterialParser.cpp:62-79](), [filament/src/MaterialParser.cpp:155-188]().

### UBO Batching

Filament supports **Uniform Buffer Object (UBO) Batching** to reduce the number of uniform buffer binds. When enabled, the engine groups uniform data for multiple instances into a single larger buffer.

- **`UboBatchingMode`**: Configurable via `Material::Builder::uboBatching()` [filament/src/details/Material.cpp:125-128]().
- **Criteria**: Batching is typically enabled for `SURFACE` domain materials if the engine supports it [filament/src/details/Material.cpp:78-81]().
- **Implementation**: The `FMaterial` constructor checks if batching is requested and ensures the engine has UBO batching enabled [filament/src/details/Material.cpp:163-169]().

### Destruction and Garbage Collection

Resource destruction ensures proper cleanup of backend handles before removal from the tracking system.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Engine as "FEngine"
    participant Resource as "FResource"
    participant List as "ResourceList&lt;T&gt;"
    participant Driver as "DriverApi"
    
    App->>Engine: destroy(resource)
    Engine->>Engine: terminateAndDestroy(resource, list)
    
    alt Resource is valid
        Engine->>Resource: terminate(engine)
        Resource->>Driver: Destroy backend handles
        Driver-->>Resource: Done
        Resource-->>Engine: Done
        Engine->>List: Remove resource
        List-->>Engine: Removed
        Engine->>Resource: delete resource
        Resource-->>Engine: Deleted
        Engine-->>App: return true
    else Resource not found
        Engine-->>App: return false
    end
```

The `terminateAndDestroy` method validates the resource, calls `terminate()` to release backend `Handle` objects, and removes it from the `ResourceList` [filament/src/details/Engine.cpp:1100-1140]().

### Engine Shutdown Sequence

During `FEngine` destruction, resources are cleaned up in a specific order to satisfy dependencies. High-level resources like `FRenderer` and `FView` are destroyed first, followed by low-level resources like `FVertexBuffer` and `FTexture` [filament/src/details/Engine.cpp:569-683]().

1. **Managers**: `PostProcessManager`, `RenderableManager`, etc.
2. **High-Level**: `Renderer`, `View`, `Scene`.
3. **Materials**: `Material` (and all its `MaterialInstance` objects).
4. **Leaf Resources**: `Texture`, `VertexBuffer`, `IndexBuffer`.

Sources: [filament/src/details/Engine.cpp:569-683](), [filament/src/details/Material.cpp:191-205]().

## Resource Validation

Filament provides `isValid()` checks to prevent use-after-free errors. These methods search the internal `ResourceList` for the provided pointer [filament/src/details/Engine.cpp:1142-1174]().

```mermaid
graph TB
    App["Application Space"]
    Engine["Code Entity: FEngine"]
    List["Code Entity: ResourceList&lt;T&gt;"]
    
    App -->|"Engine::isValid(resource)"| Engine
    Engine -->|"ResourceList::contains(ptr)"| List
    List -->|"Check internal vector"| Found{Found?}
    Found -->|Yes| True[Return True]
    Found -->|No| False[Return False]
```

Sources: [filament/src/details/Engine.h:397-417](), [filament/src/details/Engine.cpp:1142-1174]().

## Summary of Resource Entities

| System Name | Code Entity | Purpose |
|-------------|-------------|---------|
| Resource Tracker | `ResourceList<T>` | Stores and validates active resource pointers [filament/src/details/ResourceList.h](). |
| Material Decoder | `MaterialParser` | Parses binary material chunks [filament/src/MaterialParser.h](). |
| Handle Allocator | `HandleAllocator` | Manages backend resource handles [filament/backend/include/private/backend/HandleAllocator.h](). |
| Component Manager | `RenderableManager` | Manages ECS components for rendering [filament/src/components/RenderableManager.h](). |

Sources: [filament/src/details/Engine.h:28-34](), [filament/src/MaterialParser.h:18]().

---

# Page: Threading and Command Buffer Architecture

# Threading and Command Buffer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-android/src/main/cpp/Engine.cpp
- android/filament-android/src/main/java/com/google/android/filament/Engine.java
- filament/backend/include/backend/Handle.h
- filament/backend/include/private/backend/CircularBuffer.h
- filament/backend/include/private/backend/CommandBufferQueue.h
- filament/backend/include/private/backend/CommandStream.h
- filament/backend/include/private/backend/Driver.h
- filament/backend/include/private/backend/HandleAllocator.h
- filament/backend/src/CircularBuffer.cpp
- filament/backend/src/CommandBufferQueue.cpp
- filament/backend/src/CommandStream.cpp
- filament/backend/src/Driver.cpp
- filament/backend/src/Handle.cpp
- filament/backend/src/HandleAllocator.cpp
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

This document describes Filament's threading model and command buffer architecture, which decouples the frontend API from backend GPU driver execution. It covers the dual-threaded design, the command queue mechanism, and synchronization patterns used throughout the engine.

For information about the Driver abstraction and backend implementations, see [Backend Architecture and Driver Interface](#5.1). For resource lifecycle management, see [Resource Management and Lifecycle](#2.1).

## Overview

Filament employs a producer-consumer architecture that separates command generation (frontend) from command execution (backend). Commands are written to a circular buffer queue on the application thread and consumed by a dedicated driver thread, enabling asynchronous rendering and efficient CPU/GPU parallelism.

## Threading Model

### Multi-threaded Architecture

On platforms with threading support (`UTILS_HAS_THREADING`), Filament creates and manages multiple threads:

Title: Filament Threading Topology
```mermaid
graph TB
    MainThread["Main Thread (Application/Frontend)"]
    DriverThread["Driver Thread (Backend)"]
    JobSystemThreads["JobSystem Worker Threads (Parallel Tasks)"]
    
    MainThread -->|"Engine API calls"| DriverApi["DriverApi (Command Writer)"]
    DriverApi -->|"Write commands"| CBQ["CommandBufferQueue (Circular Buffer)"]
    CBQ -->|"Read commands"| DriverThread
    DriverThread -->|"Execute"| Driver["Driver (OpenGL/Vulkan/Metal/etc.)"]
    Driver -->|"GPU calls"| GPU["GPU Hardware"]
    
    MainThread -.->|"Parallel work"| JobSystemThreads
    JobSystemThreads -.->|"Results"| MainThread
```
**Sources:** [filament/src/details/Engine.h:666-668](), [filament/src/details/Engine.cpp:164-176](), [filament/src/details/Engine.cpp:245-267]()

### Thread Initialization

The engine initialization process differs based on threading support:

| Platform | Initialization Flow |
|----------|-------------------|
| **Multi-threaded** | 1. Create `FEngine` instance<br/>2. Start `mDriverThread` calling `FEngine::loop()`<br/>3. Wait on `mDriverBarrier` for driver creation<br/>4. Initialize engine components on main thread |
| **Single-threaded** | 1. Create `FEngine` instance<br/>2. Create driver directly on main thread<br/>3. Initialize engine components<br/>4. Call `execute()` explicitly to process commands |

**Sources:** [filament/src/details/Engine.cpp:136-186](), [filament/include/filament/Engine.h:154-172]()

### Thread Roles

#### Main Thread (Frontend)
- Executes application code.
- Processes Engine API calls.
- Writes commands to `CommandBufferQueue` via `DriverApi`.
- Manages resource creation/destruction via `FEngine`.
- Distributes work to `JobSystem`.

**Key State:** Thread ID stored in `mMainThreadId` for validation [filament/src/details/Engine.h:707]().

**Sources:** [filament/src/details/Engine.cpp:266](), [filament/src/details/Engine.h:707]()

#### Driver Thread (Backend)
- Runs `FEngine::loop()` [filament/src/details/Engine.cpp:164-176]().
- Reads and executes commands from `CommandBufferQueue`.
- Makes actual GPU driver calls.
- Handles platform-specific GPU context.
- Higher CPU priority for rendering performance.

**Sources:** [filament/src/details/Engine.cpp:164-176](), [filament/backend/include/private/backend/CommandBufferQueue.h:20-40]()

#### JobSystem Worker Threads
- Execute parallel tasks (culling, skinning, etc.).
- Thread count determined by hardware cores or configuration [libs/utils/src/JobSystem.cpp:187-201]().
- Thread pool managed by `utils::JobSystem` [libs/utils/include/utils/JobSystem.h:46-60]().

**Sources:** [filament/src/details/Engine.cpp:304-314](), [filament/src/details/Engine.h:677](), [libs/utils/src/JobSystem.cpp:181-209]()

## Command Buffer System

### Architecture Components

Title: Frontend to Backend Data Flow
```mermaid
graph LR
    subgraph "Frontend Space"
        API["Engine API"] --> D_API["DriverApi (mDriverApiStorage)"]
        D_API --> CS["CommandStream"]
    end
    
    subgraph "Queue Space"
        CB1["CircularBuffer Slot 1"]
        CB2["CircularBuffer Slot 2"]
        CB3["CircularBuffer Slot 3"]
        CB1 -.-> CB2 -.-> CB3 -.-> CB1
    end
    
    CS -->|"write()"| CB1
    
    subgraph "Backend Space"
        CB1 -->|"read()"| Executor["Command Executor"]
        Executor --> D_EXEC["Driver::execute()"]
    end
    
    D_EXEC --> GPU["GPU Hardware Commands"]
```
**Sources:** [filament/src/details/Engine.h:51-54](), [filament/src/details/Engine.cpp:255-258](), [filament/src/details/Engine.cpp:326]()

### CommandBufferQueue

The `CommandBufferQueue` manages frame pipelining using a circular buffer strategy [filament/backend/src/CommandBufferQueue.cpp:20-50]().

**Key Members:**
- `CircularBuffer` - Core storage for command data [filament/backend/include/private/backend/CircularBuffer.h:20-30]().
- `mMinCommandBufferSize` - Minimum allocation size.
- `mMaxCommandBufferSize` - Maximum size limit.

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `commandBufferSizeMB` | 3 MiB | Total size of command buffer arena |
| `minCommandBufferSizeMB` | 1 MiB | Minimum size per command buffer |
| `perFrameCommandsSizeMB` | 2 MiB | High-level command buffer size |

**Sources:** [filament/include/filament/Engine.h:224-289](), [filament/src/details/Engine.cpp:255-258](), [filament/src/details/Engine.h:559-561]()

### DriverApi and CommandStream

`DriverApi` provides the type-safe frontend interface for writing commands to the command stream. It wraps a `CommandStream` which handles the actual serialization into the `CircularBuffer` [filament/backend/include/private/backend/CommandStream.h:30-60]().

**Location:** [filament/backend/include/private/backend/DriverApi.h]()

**Characteristics:**
- Stored in `FEngine` using `mDriverApiStorage` aligned storage [filament/src/details/Engine.h:173]().
- Methods match the `Driver` interface but perform serialization instead of execution.

**Sources:** [filament/src/details/Engine.h:172-174](), [filament/src/details/Engine.cpp:325-326]()

## Command Execution Flow

### Normal Operation Flow

Title: Command Submission Sequence
```mermaid
sequenceDiagram
    participant App as Application
    participant Engine as FEngine
    participant API as DriverApi
    participant Queue as CommandBufferQueue
    participant Thread as Driver Thread
    participant Driver as Backend Driver

    App->>Engine: createTexture()
    Engine->>API: createTexture()
    API->>Queue: write command
    Queue-->>API: buffer space allocated
    
    Note over App,Queue: Commands accumulate...
    
    App->>Engine: flush()
    Engine->>Queue: flush()
    Queue->>Thread: notify (buffer ready)
    
    Thread->>Queue: read commands
    Thread->>Driver: execute()
    Driver->>Driver: Hardware API Call (GL/VK/MTL)
    Thread->>Queue: release buffer
```
**Sources:** [filament/src/details/Engine.cpp:441-456](), [filament/src/Engine.cpp:353-363]()

### Flush Strategies

Filament provides multiple flush mechanisms:

1.  **Automatic Flush (`flushIfNeeded`)**: Called after a specific number of API calls to prevent buffer overflow [filament/src/details/Engine.h:448-456]().
2.  **Explicit Flush**: `Engine::flush()` queues commands; `Engine::flushAndWait()` blocks until the driver thread completes them [filament/src/details/Engine.cpp:1095-1122]().
3.  **Frame Boundary Flush**: Automatically triggered by `Renderer::endFrame()` [filament/src/details/Renderer.cpp:350-360]().

## Memory Management

### Per-Frame Arena

The `mPerRenderPassArena` provides high-performance temporary allocations [filament/src/details/Engine.h:674]().

- **Size:** Default 3 MiB [filament/include/filament/Engine.h:81]().
- **Lifetime:** Reset after each render pass.
- **Usage:** Temporary structures like Froxel data or high-level commands.

**Sources:** [filament/src/details/Engine.h:674](), [filament/src/details/Engine.cpp:259-261](), [filament/include/filament/Engine.h:250]()

### Stream Allocation

For data passed to the GPU (like uniform updates), `streamAlloc` is used [filament/src/details/Engine.cpp:1073-1093]().

```cpp
void* streamAlloc(size_t size, size_t alignment) noexcept;
```

**Sources:** [filament/src/details/Engine.h:314](), [filament/src/details/Engine.cpp:1073-1093]()

## Synchronization Mechanisms

### Driver Barrier

During engine initialization, `mDriverBarrier` (a `utils::CountDownLatch`) ensures the driver thread has initialized the GPU context before the main thread proceeds with resource creation [filament/src/details/Engine.cpp:265]().

**Sources:** [filament/src/details/Engine.h:694](), [filament/src/details/Engine.cpp:168](), [filament/src/details/Engine.cpp:265]()

### Fence and Sync Objects

-   **FFence**: Provides GPU-to-CPU synchronization. Protected by `mFenceListLock` [filament/src/details/Engine.h:651-652]().
-   **FSync**: Provides granular synchronization within the command stream. Protected by `mSyncListLock` [filament/src/details/Engine.h:655-657]().

**Sources:** [filament/src/details/Engine.h:651-657](), [filament/src/details/Fence.h:20-40](), [filament/src/details/Sync.h:20-40]()

## Single-threaded Mode

When `UTILS_HAS_THREADING` is false (e.g., standard WebAssembly):

-   **Execution Model**: No separate driver thread is spawned.
-   **Engine::execute()**: This method must be called explicitly to process the command buffer [filament/src/Engine.cpp:390-396]().
-   **Synchronous Backend**: The driver executes commands directly on the main thread during the `execute()` call.

**Sources:** [filament/src/Engine.cpp:390-396](), [filament/include/filament/Engine.h:154-172]()

## Thread Safety Considerations

### Thread-Local Validation

Filament validates that frontend operations occur on the main thread [filament/src/details/Engine.cpp:575-576]().

```cpp
FILAMENT_CHECK_PRECONDITION(ThreadUtils::isThisThread(mMainThreadId))
        << "Engine method called from the wrong thread!";
```

### Protected Resources

| Resource | Protection | Access Pattern |
|----------|-----------|----------------|
| Fence list | `mFenceListLock` | Multi-threaded creation/destruction |
| Sync list | `mSyncListLock` | Multi-threaded synchronization |
| Command queue | Lock-free circular buffer | Single producer, single consumer |
| JobSystem | Thread-safe internally | Multi-producer, multi-consumer |

**Sources:** [filament/src/details/Engine.h:651-657](), [libs/utils/include/utils/JobSystem.h:46-60]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-android/src/main/cpp/View.cpp
- android/filament-android/src/main/java/com/google/android/filament/View.java
- build/common/test_list.txt
- filament/CMakeLists.txt
- filament/include/filament/View.h
- filament/src/Exposure.cpp
- filament/src/PostProcessManager.cpp
- filament/src/PostProcessManager.h
- filament/src/RenderPass.cpp
- filament/src/RenderPass.h
- filament/src/Renderer.cpp
- filament/src/RendererUtils.cpp
- filament/src/RendererUtils.h
- filament/src/ShadowMap.cpp
- filament/src/ShadowMap.h
- filament/src/ShadowMapManager.cpp
- filament/src/ShadowMapManager.h
- filament/src/View.cpp
- filament/src/details/Renderer.cpp
- filament/src/details/Renderer.h
- filament/src/details/View.cpp
- filament/src/details/View.h
- filament/src/fg/FrameGraph.cpp
- filament/src/fg/FrameGraph.h
- filament/test/filament_framegraph_test.cpp
- filament/test/filament_test_exposure.cpp

</details>



The Filament rendering pipeline defines how a 3D scene is transformed into a 2D image on the screen. This document explains the architecture and flow of the pipeline, detailing how scenes are processed from initial setup through to final presentation. 

## Pipeline Overview

Filament's rendering pipeline is designed around a deferred command buffer pattern with a streamlined, data-driven approach to rendering. The pipeline is orchestrated by the `Renderer` class which coordinates with `View` instances to process scenes. The rendering is structured as a series of passes managed by a frame graph system that automatically handles resource allocation and dependencies.

```mermaid
flowchart TD
    subgraph "Main Rendering Flow [Renderer.cpp]"
        begin["beginFrame()"] --> prepare["prepareScene()"]
        prepare --> render["renderFrame()"]
        render --> finish["endFrame()"]
    end

    subgraph "Scene Processing [View.cpp]"
        prepare --> cull["Frustum Culling"]
        cull --> shadow["Shadow Maps"]
        shadow --> color["Color Pass"]
        color --> post["Post Processing"]
    end

    subgraph "Pipeline Components"
        renderer["FRenderer"] --> view["FView"]
        view --> scene["FScene"]
        view --> frameGraph["FrameGraph"]
        view --> camera["FCamera"]
        frameGraph --> renderPass["RenderPass"]
        renderPass --> commandBuffer["Command"]
        scene --> renderables["RenderableSoa"]
        scene --> lights["LightSoa"]
    end
```

Sources: [filament/src/Renderer.cpp:41-80](), [filament/src/details/Renderer.h:70-92](), [filament/src/details/View.h:98-200](), [filament/src/RenderPass.cpp:108-175]()

## Key Components

### Renderer

The `Renderer` class is the entry point for rendering operations. It manages frame lifecycles and coordinates the rendering of multiple views. The internal implementation `FRenderer` tracks hardware features like `mIsFrameBufferFetchSupported` and manages the `TextureCache` for resource allocation.

```mermaid
classDiagram
    class Renderer {
        <<Interface>>
        +render(View) : void
        +beginFrame(SwapChain) : bool
        +endFrame() : void
    }

    class FRenderer {
        -mEngine : FEngine
        -mFrameSkipper : FrameSkipper
        -mRenderTargetHandle : Handle
        -mResourceAllocator : unique_ptr~TextureCache~
        +render(FView) : void
        +beginFrame(FSwapChain) : bool
        +endFrame() : void
    }

    Renderer <|-- FRenderer
```

Sources: [filament/src/Renderer.cpp:41-80](), [filament/src/details/Renderer.cpp:94-171](), [filament/src/details/Renderer.h:70-92]()

### View

The `View` class encapsulates all the state needed for rendering a scene from a specific camera perspective. `FView::prepare()` is the core method where culling, lighting setup, and shadow preparation occur before actual drawing commands are generated.

For details, see [Frame Orchestration and RenderPass System](#3.1).

Sources: [filament/src/View.cpp:24-119](), [filament/src/details/View.h:98-205](), [filament/src/details/View.cpp:116-180]()

### FrameGraph

The `FrameGraph` system provides a declarative API for defining rendering passes. It tracks resource dependencies (reads/writes) to build a `DependencyGraph`, which is then compiled to cull unused passes and optimize resource lifetimes.

For details, see [FrameGraph System](#3.2).

Sources: [filament/src/fg/FrameGraph.cpp:81-132](), [filament/src/fg/FrameGraph.cpp:133-187]()

### Post-Processing

Managed by `PostProcessManager`, this system handles effects like Bloom, TAA, SSAO, and Color Grading. It uses the `FrameGraph` to chain these effects efficiently, often utilizing subpasses on TBDR (Tile-Based Deferred Rendering) architectures to minimize memory bandwidth.

For details, see [Post-Processing Effects](#3.3).

Sources: [filament/src/PostProcessManager.cpp:226-250](), [filament/src/PostProcessManager.h:74-210]()

### Shadow Mapping

The `ShadowMapManager` coordinates the generation of shadow maps for directional, spot, and point lights. It manages a shadow atlas or texture array and computes light-space matrices for Cascaded Shadow Maps (CSM) and other techniques.

For details, see [Shadow Mapping System](#3.4).

Sources: [filament/src/ShadowMap.cpp:61-99](), [filament/src/ShadowMapManager.cpp:134-189]()

## Rendering Pipeline Flow

Filament's rendering pipeline follows a specific sequence from setup to presentation:

```mermaid
sequenceDiagram
    participant App as Application
    participant Renderer as FRenderer
    participant View as FView
    participant FG as FrameGraph
    participant RP as RenderPass
    participant Driver as DriverAPI

    App->>Renderer: beginFrame(swapChain)
    Renderer->>View: prepare()
    View->>View: frustum culling & light setup
    View->>FG: define passes (Shadow, Color, Post)
    FG->>FG: compile() (cull & optimize)
    Renderer->>FG: execute()
    FG->>RP: appendCommands()
    RP->>Driver: dispatch commands
    Renderer->>Driver: commit/present
    App->>Renderer: endFrame()
```

Sources: [filament/src/details/Renderer.cpp:278-330](), [filament/src/RenderPass.cpp:142-175](), [filament/src/fg/FrameGraph.cpp:133-160]()

### Command Generation and Sorting

A `RenderPass` collects `Command` structures, which are 64-bit keys containing sorting information (material ID, depth, etc.). `RenderPass::sortCommands()` ensures opaque objects are rendered front-to-back for Z-culling, while transparent objects are rendered back-to-front.

```mermaid
flowchart TD
    subgraph "Command Encoding [RenderPass.h]"
        key["64-bit Command Key"]
        key --> pass["Pass Type (Depth/Color)"]
        key --> material["Material ID"]
        key --> depth["Z-depth"]
    end

    subgraph "Optimization"
        sort["sortCommands()"] --> instancing["instanceify()"]
        instancing --> batch["Draw Call Batching"]
    end
```

Sources: [filament/src/RenderPass.cpp:487-570](), [filament/src/RenderPass.h:66-172]()

### Summary of Sub-systems

| System | Primary Class | Responsibility |
| :--- | :--- | :--- |
| **Orchestration** | `FRenderer` / `FView` | Frame lifecycle, visibility, and high-level pass sequencing. |
| **FrameGraph** | `FrameGraph` | Resource dependency tracking and pass optimization. |
| **Post-Processing** | `PostProcessManager` | Bloom, TAA, Color Grading, and effect chaining. |
| **Shadows** | `ShadowMapManager` | Light-space projections and shadow map atlas management. |

Sources: [filament/src/details/Renderer.h](), [filament/src/details/View.h](), [filament/src/fg/FrameGraph.h](), [filament/src/PostProcessManager.h](), [filament/src/ShadowMapManager.h]()

---

# Page: Frame Orchestration and RenderPass System

# Frame Orchestration and RenderPass System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-android/src/main/cpp/Renderer.cpp
- android/filament-android/src/main/cpp/View.cpp
- android/filament-android/src/main/java/com/google/android/filament/Fence.java
- android/filament-android/src/main/java/com/google/android/filament/Renderer.java
- android/filament-android/src/main/java/com/google/android/filament/View.java
- android/filament-utils-android/src/main/cpp/RemoteServer.cpp
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/RemoteServer.java
- android/samples/sample-gltf-viewer/src/main/res/layout/simple_layout.xml
- filament/CMakeLists.txt
- filament/include/filament/Fence.h
- filament/include/filament/InstanceBuffer.h
- filament/include/filament/Renderer.h
- filament/include/filament/Scene.h
- filament/include/filament/View.h
- filament/src/FrameInfo.cpp
- filament/src/FrameInfo.h
- filament/src/FrameSkipper.cpp
- filament/src/FrameSkipper.h
- filament/src/Froxelizer.cpp
- filament/src/Froxelizer.h
- filament/src/InstanceBuffer.cpp
- filament/src/PostProcessManager.cpp
- filament/src/PostProcessManager.h
- filament/src/RenderPass.cpp
- filament/src/RenderPass.h
- filament/src/Renderer.cpp
- filament/src/RendererUtils.cpp
- filament/src/RendererUtils.h
- filament/src/Scene.cpp
- filament/src/ShadowMap.cpp
- filament/src/ShadowMap.h
- filament/src/ShadowMapManager.cpp
- filament/src/ShadowMapManager.h
- filament/src/View.cpp
- filament/src/details/Fence.cpp
- filament/src/details/Fence.h
- filament/src/details/InstanceBuffer.cpp
- filament/src/details/InstanceBuffer.h
- filament/src/details/Renderer.cpp
- filament/src/details/Renderer.h
- filament/src/details/Scene.cpp
- filament/src/details/Scene.h
- filament/src/details/View.cpp
- filament/src/details/View.h
- libs/imageio/include/imageio/HDRDecoder.h
- libs/imageio/src/HDRDecoder.cpp
- libs/utils/include/utils/AsyncJobQueue.h
- libs/utils/include/utils/FixedCapacityVector.h
- libs/utils/include/utils/Slice.h
- libs/utils/include/utils/bitset.h
- libs/utils/src/AsyncJobQueue.cpp
- libs/utils/test/test_bitset.cpp
- libs/viewer/include/viewer/RemoteServer.h
- libs/viewer/src/RemoteServer.cpp
- third_party/civetweb/tnt/CMakeLists.txt

</details>



## Purpose and Scope

This document describes Filament's frame orchestration and RenderPass system, which is responsible for managing the frame lifecycle and generating, sorting, and executing draw commands for rendering. The system transforms high-level scene data into optimized GPU command streams.

**Scope:**
- Frame lifecycle management (`beginFrame`, `render`, `endFrame`)
- RenderPass construction and command generation
- Command sorting and automatic instancing
- Integration between Renderer, View, and Scene

**Related Topics:**
- For post-processing effects applied after rendering passes, see [Post-Processing Effects](#3.3)
- For the declarative FrameGraph API used to orchestrate render passes, see [FrameGraph System](#3.2)
- For material variant selection and program management, see [Runtime Material Management](#4.3)

---

## Frame Lifecycle Overview

The frame orchestration follows a three-phase lifecycle managed by `FRenderer`:

```mermaid
stateDiagram-v2
    [*] --> BeginFrame
    BeginFrame --> Render: shouldRenderFrame()
    BeginFrame --> Skip: skip frame
    Skip --> [*]
    Render --> Render: render(view1)
    Render --> Render: render(viewN)
    Render --> EndFrame
    EndFrame --> [*]
    
    note right of BeginFrame
        - makeCurrent(swapChain)
        - driver.beginFrame()
        - engine.prepare()
    end note
    
    note right of Render
        - view.prepare()
        - Build RenderPasses
        - Execute commands
        - FrameGraph execution
    end note
    
    note right of EndFrame
        - swapChain.commit()
        - driver.endFrame()
        - Resource GC
    end note
```

**Sources:** [filament/src/details/Renderer.cpp:313-426](), [filament/src/details/Renderer.cpp:428-479]()

### Frame Phases

| Phase | Class Method | Key Responsibilities |
|-------|--------------|---------------------|
| **Begin** | `FRenderer::beginFrame()` | SwapChain activation, driver frame start, frame skipping logic |
| **Render** | `FRenderer::render(FView*)` | View preparation, RenderPass building, command execution, FrameGraph |
| **End** | `FRenderer::endFrame()` | SwapChain commit, driver frame end, resource cleanup |

The frame skipper (`mFrameSkipper`) determines if a frame should be rendered based on presentation timing.

**Sources:** [filament/src/details/Renderer.cpp:313-426](), [filament/src/details/Renderer.cpp:428-479](), [filament/src/Renderer.cpp:49-59]()

---

## RenderPass System Architecture

The RenderPass system transforms scene data into sorted draw commands that are executed by the backend driver.

```mermaid
graph TB
    subgraph "Preparation Phase"
        Scene["FScene::RenderableSoa<br/>(Structure of Arrays)"]
        Culling["Culler<br/>(Frustum culling)"]
        VisibleSet["Visible Renderables<br/>(Range&lt;uint32_t&gt;)"]
    end
    
    subgraph "RenderPass Construction"
        Builder["RenderPassBuilder<br/>(Configuration)"]
        RenderPassCtor["RenderPass Constructor<br/>(Command generation)"]
        Commands["Command Array<br/>(Sorted draw commands)"]
    end
    
    subgraph "Optimization"
        Sorting["Command Sorting<br/>(sortCommands)"]
        Instancing["Auto Instancing<br/>(instanceify)"]
        OptimizedCommands["Optimized Commands"]
    end
    
    subgraph "Execution"
        Executor["RenderPass::Executor"]
        Driver["DriverApi::draw()"]
    end
    
    Scene --> Culling
    Culling --> VisibleSet
    VisibleSet --> Builder
    Builder --> RenderPassCtor
    RenderPassCtor --> Commands
    Commands --> Sorting
    Sorting --> Instancing
    Instancing --> OptimizedCommands
    OptimizedCommands --> Executor
    Executor --> Driver
```

**Sources:** [filament/src/RenderPass.cpp:105-174](), [filament/src/RenderPass.h:65-295]()

### Core Classes

**RenderPass** - Immutable container of sorted draw commands
- Construction: [filament/src/RenderPass.cpp:105-174]()
- Holds `mCommandBegin` and `mCommandEnd` pointers to command array [filament/src/RenderPass.h:202-203]()
- Owns instanced UBO handles for automatic instancing [filament/src/RenderPass.h:287-290]()
- Provides `Executor` for command execution [filament/src/RenderPass.h:201-295]()

**RenderPassBuilder** - Configuration builder for RenderPass creation
- Definition: [filament/src/RenderPass.h:298-409]()
- Configuration methods for visibility, variants, render flags
- `build()` creates the RenderPass: [filament/src/RenderPass.cpp:83-86]()

**Command** - Encoded draw command with 64-bit sorting key
- Structure: [filament/src/RenderPass.h:120-199]()
- Key encoding: pass type, channel, priority, distance, material
- Info: material instance, primitive handle, instance count, etc.

**Sources:** [filament/src/RenderPass.h:65-295](), [filament/src/RenderPass.cpp:105-174]()

---

## RenderPassBuilder Configuration

`RenderPassBuilder` accumulates configuration that determines what commands are generated and how they are filtered.

```mermaid
graph LR
    subgraph "Configuration Parameters"
        SoA["mRenderableSoa<br/>(Scene data)"]
        Visible["mVisibleRenderables<br/>(Culled range)"]
        Variant["mVariant<br/>(Shader variant)"]
        Flags["mFlags<br/>(Render flags)"]
        TypeFlags["mCommandTypeFlags<br/>(COLOR/DEPTH)"]
        Mask["mVisibilityMask<br/>(Layer mask)"]
        Camera["Camera position/forward"]
    end
    
    subgraph "Builder Methods"
        geometry["geometry()"]
        variantMethod["variant()"]
        renderFlags["renderFlags()"]
        commandTypeFlags["commandTypeFlags()"]
        visibilityMask["visibilityMask()"]
        camera["camera()"]
    end
    
    subgraph "Build Process"
        build["build(engine, driver)"]
        RenderPass["RenderPass instance"]
    end
    
    geometry --> SoA
    geometry --> Visible
    variantMethod --> Variant
    renderFlags --> Flags
    commandTypeFlags --> TypeFlags
    visibilityMask --> Mask
    camera --> Camera
    
    SoA --> build
    Visible --> build
    Variant --> build
    Flags --> build
    TypeFlags --> build
    Mask --> build
    Camera --> build
    
    build --> RenderPass
```

**Sources:** [filament/src/RenderPass.h:298-409]()

### Key Configuration Options

| Parameter | Type | Purpose |
|-----------|------|---------|
| `mRenderableSoa` | `FScene::RenderableSoa*` | Source of renderable data (required) |
| `mVisibleRenderables` | `Range<uint32_t>` | Range of visible renderables after culling |
| `mVariant` | `Variant` | Shader variant (e.g., DEPTH, PICKING, SSR) |
| `mCommandTypeFlags` | `CommandTypeFlags` | Pass types to generate (COLOR, DEPTH, both) |
| `mFlags` | `RenderFlags` | Modifiers (shadowing, instancing, inverse winding) |
| `mVisibilityMask` | `VisibleMaskType` | Layer filtering mask |
| `mCameraPosition` | `float3` | For depth sorting |
| `mCameraForwardVector` | `float3` | For depth calculation |

**CommandTypeFlags** enum values:
- `COLOR` - Generate color pass commands
- `DEPTH` - Generate depth pass commands  
- `DEPTH_CONTAINS_SHADOW_CASTERS` - Include shadow casters in depth
- `FILTER_TRANSLUCENT_OBJECTS` - Exclude translucent objects
- `DEPTH_FILTER_ALPHA_MASKED_OBJECTS` - Exclude alpha-masked in depth

**Sources:** [filament/src/RenderPass.h:298-409](), [filament/include/filament/View.h:1-700]()

---

## Command Generation and Sorting

Command generation transforms per-renderable data into draw commands with encoded sorting keys.

### Command Key Encoding

The 64-bit command key determines rendering order:

```
 Bits | 63-61 | 60 | 59-58 | 57-56 | 55-54 | 53 | 52-50 | 49-48 | 47-42 | 41-32 | 31-0
------+-------+----+-------+-------+-------+----+-------+-------+-------+-------+------
DEPTH |  CCC  | 0  |  00   |  01   |  00   | 0  |  ppp  |  00   | 000000| Z-bkt | mat-id
COLOR |  CCC  | 0  |  PP   |  01   |  00   | a  |  ppp  |  00   | 000000| Z-bkt | mat-id
BLEND |  CCC  | 0  |  11   |  01   |  00   | 0  |  ppp  |  00   |      ~distanceBits   | blendOrder | t

Legend:
  CCC = Channel (0-7)
  PP = Pass type (COLOR=01, BLENDED=11, REFRACT=10)
  ppp = Priority (0-7)
  t = Two-pass transparency ordering
  a = Alpha masking
  Z-bkt = Depth bucket (for sorting front-to-back)
  mat-id = Material ID (for state changes)
  distanceBits = Float distance (for back-to-front sorting)
```

**Sources:** [filament/src/RenderPass.h:68-129]()

### Command Generation Flow

```mermaid
graph TD
    appendCommands["appendCommands()<br/>(Main entry)"]
    parallelFor["Parallel job dispatch<br/>(JobSystem)"]
    generateCommands["generateCommands()<br/>(Per thread)"]
    generateCommandsImpl["generateCommandsImpl&lt;FLAGS&gt;<br/>(Template instantiation)"]
    perRenderable["Per-renderable loop"]
    setupColorCommand["setupColorCommand()"]
    setupDepthCommand["Setup depth command"]
    prepareProgram["Material::prepareProgram()"]
    
    appendCommands --> parallelFor
    parallelFor --> generateCommands
    generateCommands --> generateCommandsImpl
    generateCommandsImpl --> perRenderable
    perRenderable --> setupColorCommand
    perRenderable --> setupDepthCommand
    appendCommands --> prepareProgram
    
    style generateCommandsImpl fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [filament/src/RenderPass.cpp:184-249](), [filament/src/RenderPass.cpp:486-544]()

### Generation Process

1. **Parallel dispatch** - Work is split across job system threads: [filament/src/RenderPass.cpp:227-234]()
2. **Per-renderable iteration** - Loop through visible range: [filament/src/RenderPass.cpp:603-709]()
3. **Command setup** - Based on pass type (color/depth): [filament/src/RenderPass.cpp:436-482]()
4. **Key encoding** - Priority, channel, distance, material packed into 64-bit key
5. **Program preparation** - Material programs prepared in main thread: [filament/src/RenderPass.cpp:241-248]()

**Key encoding example for color pass:**
```cpp
// Channel and priority
cmd.key |= makeField(soaVisibility[i].channel, CHANNEL_MASK, CHANNEL_SHIFT);
cmd.key |= makeField(soaVisibility[i].priority, PRIORITY_MASK, PRIORITY_SHIFT);

// Material sorting key (includes variant)
keyDraw |= mi->getSortingKey();
keyDraw |= makeField(variant.key, MATERIAL_VARIANT_KEY_MASK, MATERIAL_VARIANT_KEY_SHIFT);
```

**Sources:** [filament/src/RenderPass.cpp:546-709](), [filament/src/RenderPass.cpp:436-482]()

---

## Command Sorting and Optimization

After generation, commands are sorted and optionally instanced for performance.

```mermaid
graph LR
    Generated["Generated Commands<br/>(Unsorted)"]
    Sort["sortCommands()<br/>(std::sort by key)"]
    Partition["Partition to find last<br/>(Remove SENTINEL)"]
    Instance["instanceify()<br/>(Optional)"]
    Optimized["Optimized Commands"]
    
    Generated --> Sort
    Sort --> Partition
    Partition --> Instance
    Instance --> Optimized
    
    style Instance fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [filament/src/RenderPass.cpp:271-284](), [filament/src/RenderPass.cpp:286-430]()

### Sorting

The `sortCommands()` function performs a simple `std::sort()` on the command array by their 64-bit keys:

```cpp
Command* RenderPass::sortCommands(Command* const begin, Command* const end) noexcept {
    std::sort(begin, end);  // Sorts by Command::operator<, which compares keys
    
    // Find last non-SENTINEL command
    Command* const last = std::partition_point(begin, end,
        [](Command const& c) { return c.key != uint64_t(Pass::SENTINEL); });
    
    return last;
}
```

This produces:
- **Depth pass**: Front-to-back ordering (by Z-bucket)
- **Opaque pass**: Grouped by material (minimize state changes)
- **Blended pass**: Back-to-front ordering (by distance)

**Sources:** [filament/src/RenderPass.cpp:271-284]()

### Automatic Instancing

When enabled, `instanceify()` scans sorted commands to find consecutive identical draws and merges them into instanced draws:

```mermaid
graph TD
    scan["Scan sorted commands"]
    findRun["Find run of identical draws"]
    check{"Run length > 1?"}
    createUBO["Create instanced UBO<br/>(copy per-renderable data)"]
    createDescSet["Create descriptor set"]
    updateFirst["Update first command:<br/>- instanceCount = N<br/>- dsh = instanced DS"]
    cancelRest["Mark rest as SENTINEL"]
    next["Continue scan"]
    
    scan --> findRun
    findRun --> check
    check -->|Yes| createUBO
    check -->|No| next
    createUBO --> createDescSet
    createDescSet --> updateFirst
    updateFirst --> cancelRest
    cancelRest --> next
    next --> findRun
```

**Identical draw criteria:**
- Same material instance (`mi`)
- Same render primitive handle (`rph`)
- Same vertex buffer info handle (`vbih`)
- Same index offset and count
- Same raster state
- No skinning or morphing (not yet supported) [filament/src/RenderPass.cpp:328-333]()
- Instance count ≤ 1 (manual/hybrid instancing not compatible)

**Instancing details:**
- Up to `CONFIG_MAX_INSTANCES` (64 or 128) draws can be merged
- A temporary UBO stores per-renderable data for all instances: [filament/src/RenderPass.cpp:355-359]()
- A custom descriptor set binds this UBO: [filament/src/RenderPass.cpp:373-379]()
- Cancelled commands are removed via `std::remove_if`: [filament/src/RenderPass.cpp:421-426]()

**Sources:** [filament/src/RenderPass.cpp:286-430]()

---

## Pass Types and Execution

Different pass types serve different purposes in the rendering pipeline.

### Pass Type Enumeration

```mermaid
graph LR
    DEPTH["Pass::DEPTH<br/>(Depth pre-pass)"]
    COLOR["Pass::COLOR<br/>(Opaque geometry)"]
    REFRACT["Pass::REFRACT<br/>(Refractive objects)"]
    BLENDED["Pass::BLENDED<br/>(Transparent objects)"]
    SENTINEL["Pass::SENTINEL<br/>(End marker)"]
    
    DEPTH -.->|"Order by"| DepthOrder["Front-to-back<br/>(Z-bucket)"]
    COLOR -.->|"Order by"| ColorOrder["Material ID<br/>(State changes)"]
    REFRACT -.->|"Order by"| RefractOrder["Material ID"]
    BLENDED -.->|"Order by"| BlendOrder["Back-to-front<br/>(Distance)"]
```

**Sources:** [filament/src/RenderPass.h:68-119]()

### Pass Characteristics

| Pass Type | Key Bits 59-58 | Sort Priority | Typical Use |
|-----------|------------|---------------|-------------|
| `DEPTH` | `00` | Z-bucket (front-to-back) | Depth pre-pass, shadow maps |
| `COLOR` | `01` | Material ID (minimize state) | Opaque geometry, SSR |
| `REFRACT` | `10` | Material ID | Screen-space refraction |
| `BLENDED` | `11` | Distance (back-to-front) | Transparent geometry |
| `SENTINEL` | `FF` | Always last | Command list terminator |

### Command Execution

The `RenderPass::Executor` iterates through commands and issues draw calls:

```mermaid
sequenceDiagram
    participant Executor
    participant Command
    participant Material
    participant Driver
    
    loop For each command
        Executor->>Command: Read command key
        alt Custom command
            Executor->>Executor: Execute custom callback
        else Regular draw
            Executor->>Material: Use material instance
            Executor->>Driver: bindDescriptorSet()
            Executor->>Driver: draw(pipeline, primitive, ...)
            Executor->>Driver: unbind descriptor sets
        end
    end
```

**Executor implementation:**
- Located in: [filament/src/RenderPass.h:201-295]()
- Execution loop: Iterates `mCommandBegin` to `mCommandEnd`
- Custom commands: Invokes stored callbacks for special operations
- Regular commands: Binds material and issues `driver.draw()`

**Sources:** [filament/src/RenderPass.h:201-295]()

---

## Integration with View and Scene

The RenderPass system integrates with higher-level systems to orchestrate the full rendering pipeline.

```mermaid
graph TB
    subgraph "High-Level Systems"
        FView["FView<br/>(Render configuration)"]
        FScene["FScene<br/>(Entity/component data)"]
        FRenderer["FRenderer<br/>(Frame orchestration)"]
    end
    
    subgraph "Preparation"
        prepare["FView::prepare()"]
        cullFrustum["Frustum culling"]
        updateLOD["Update LOD"]
        prepareShadowing["prepareShadowing()"]
    end
    
    subgraph "RenderPass Building"
        Builder1["RenderPassBuilder<br/>(Shadow pass)"]
        Builder2["RenderPassBuilder<br/>(Color pass)"]
        BuilderN["RenderPassBuilder<br/>(Other passes)"]
        
        RenderPass1["RenderPass"]
        RenderPass2["RenderPass"]
        RenderPassN["RenderPass"]
    end
    
    subgraph "Execution"
        FrameGraph["FrameGraph<br/>(Pass orchestration)"]
        Execute["Execute draw commands"]
    end
    
    FRenderer --> FView
    FView --> prepare
    FScene --> prepare
    
    prepare --> cullFrustum
    cullFrustum --> updateLOD
    updateLOD --> prepareShadowing
    
    prepareShadowing --> Builder1
    FView --> Builder2
    FView --> BuilderN
    
    Builder1 --> RenderPass1
    Builder2 --> RenderPass2
    BuilderN --> RenderPassN
    
    RenderPass1 --> FrameGraph
    RenderPass2 --> FrameGraph
    RenderPassN --> FrameGraph
    
    FrameGraph --> Execute
```

**Sources:** [filament/src/details/View.cpp:1000-1500](), [filament/src/details/Renderer.cpp:313-426]()

### View Preparation

`FView::prepare()` performs per-frame preparation before any RenderPass construction:

1. **Camera setup**: `prepareCamera()` updates UBOs with camera matrices [filament/src/details/View.h:162]()
2. **Culling**: Frustum culling determines visible renderables [filament/src/details/View.h:138]()
3. **LOD selection**: Primitives are selected based on LOD bias [filament/src/details/View.h:164]()
4. **Shadow preparation**: `prepareShadowing()` builds shadow map RenderPasses [filament/src/details/View.h:170]()
5. **Lighting**: `prepareLighting()` initializes froxelization [filament/src/details/View.h:172]()

**Sources:** [filament/src/details/View.h:98-250](), [filament/src/details/View.cpp:1000-1500]()

### Typical RenderPass Usage Pattern

```cpp
// 1. Create builder and configure
RenderPassBuilder builder;
builder
    .geometry(scene.getRenderableData(), visibleRenderables)
    .variant(Variant::DEPTH_VARIANT)
    .commandTypeFlags(RenderPass::CommandTypeFlags::DEPTH)
    .renderFlags(renderFlags)
    .visibilityMask(view.getVisibleLayers())
    .camera(cameraPosition, cameraForward);

// 2. Build the RenderPass
RenderPass pass = builder.build(engine, driver);

// 3. Execute through Executor
auto executor = pass.getExecutor();
executor.execute(engine, driver);
```

### Integration Points

| System | Integration Point | Purpose |
|--------|------------------|---------|
| **FView** | `prepare()`, `renderShadowMaps()` | Creates RenderPassBuilders with view settings |
| **FScene** | `RenderableSoa` | Provides renderable data source |
| **Culler** | Visibility determination | Produces `visibleRenderables` range |
| **ShadowMapManager** | Shadow pass creation | Builds depth RenderPasses for shadow maps |
| **FrameGraph** | Pass orchestration | Manages dependencies between render passes |
| **PostProcessManager** | Post-process passes | Uses RenderPass for structure/picking passes |

**Sources:** [filament/src/details/View.h:98-250](), [filament/src/PostProcessManager.cpp:538-662](), [filament/src/ShadowMapManager.cpp:134-189]()

---

## Custom Commands

RenderPass supports custom commands for special rendering operations that don't fit the standard draw model.

```mermaid
graph LR
    Builder["RenderPassBuilder"]
    Custom["customCommand()"]
    Lambda["Lambda callback"]
    Command["Custom Command<br/>(in sorted list)"]
    Execute["Execute at sort position"]
    
    Builder --> Custom
    Custom --> Lambda
    Lambda --> Command
    Command --> Execute
```

**Custom command features:**
- Inserted via `RenderPassBuilder::customCommand()`: [filament/src/RenderPass.h:323-330]()
- Includes channel, pass, custom command type, order, and callback
- Sorted alongside regular commands using `CUSTOM_ORDER_MASK` [filament/src/RenderPass.h:174]()
- Stored in `mCustomCommands` vector, indexed by command key [filament/src/RenderPass.cpp:152-157]()
- Executed by calling stored `CustomCommandFn` callback [filament/src/RenderPass.h:207]()

**Custom command encoding:**
```cpp
uint64_t cmd = uint64_t(pass);
cmd |= uint64_t(channel) << CHANNEL_SHIFT;
cmd |= uint64_t(custom);  // Custom command type
cmd |= uint64_t(order) << CUSTOM_ORDER_SHIFT;  // Sort order
cmd |= uint64_t(index);  // Index into mCustomCommands vector
```

**Usage example** (structure pass custom rendering):
```cpp
passBuilder.customCommand(channel, Pass::DEPTH, CustomCommand::PASS, order,
    [](DriverApi& driver, CustomCommandFn const&) {
        // Custom rendering logic
    });
```

**Sources:** [filament/src/RenderPass.h:323-330](), [filament/src/RenderPass.cpp:251-269]()

---

## Performance Considerations

### Command Buffer Allocation

Commands are allocated from a per-render-pass arena allocator:
- Arena size configurable: `FILAMENT_PER_RENDER_PASS_ARENA_SIZE_IN_MB`
- Falls back to heap if arena exhausted: [filament/src/RenderPass.cpp:130-137]()
- Arena is rewound after command optimization: [filament/src/RenderPass.cpp:179-182]()

### Parallelization

Command generation is parallelized across CPU threads:
- Job count threshold: `JOBS_PARALLEL_FOR_COMMANDS_COUNT` [filament/src/RenderPass.cpp:227]()
- Uses `utils::JobSystem::parallel_for()` [filament/src/RenderPass.cpp:231]()
- Each thread processes a subset of visible renderables
- Thread-safe because each writes to non-overlapping command ranges

**Sources:** [filament/src/RenderPass.cpp:227-234]()

### Instancing Benefits

Automatic instancing reduces draw call overhead:
- Combines up to 64-128 identical draws into one
- Particularly effective for repeated geometry (vegetation, particles)
- Typical savings: "N-1 draw calls" for N identical objects
- Logged count available: `drawCallsSavedCount` (debug builds) [filament/src/RenderPass.cpp:428]()

**Limitations:**
- Requires identical state (material, primitive, indices)
- No skinning/morphing support yet [filament/src/RenderPass.cpp:328-333]()
- Incompatible with manual/hybrid instancing

**Sources:** [filament/src/RenderPass.cpp:286-430]()

### Sorting Optimization

Command sorting has O(N log N) complexity but is cache-friendly:
- Commands stored contiguously in memory
- Key comparison is simple integer comparison
- Sorting happens once per pass, not per frame
- Custom pass order can be specified via channel/priority

**Sources:** [filament/src/RenderPass.cpp:271-284]()

---

# Page: FrameGraph System

# FrameGraph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/common/test_list.txt
- filament/src/Exposure.cpp
- filament/src/fg/DependencyGraph.cpp
- filament/src/fg/FrameGraph.cpp
- filament/src/fg/FrameGraph.h
- filament/src/fg/FrameGraphId.h
- filament/src/fg/FrameGraphPass.h
- filament/src/fg/FrameGraphRenderPass.h
- filament/src/fg/PassNode.cpp
- filament/src/fg/ResourceNode.cpp
- filament/src/fg/details/DependencyGraph.h
- filament/src/fg/details/PassNode.h
- filament/src/fg/details/ResourceNode.h
- filament/src/materials/evsm/evsm.cpp
- filament/src/materials/evsm/evsm.h
- filament/src/materials/evsm/gaussian.fs
- filament/src/materials/evsm/gaussian.mat
- filament/src/materials/evsm/vsmMipmap.mat
- filament/test/filament_framegraph_test.cpp
- filament/test/filament_test_exposure.cpp
- libs/fgviewer/CMakeLists.txt
- libs/fgviewer/README.md
- libs/fgviewer/include/fgviewer/DebugServer.h
- libs/fgviewer/include/fgviewer/FrameGraphInfo.h
- libs/fgviewer/src/ApiHandler.cpp
- libs/fgviewer/src/ApiHandler.h
- libs/fgviewer/src/DebugServer.cpp
- libs/fgviewer/src/FrameGraphInfo.cpp
- libs/fgviewer/src/JsonWriter.cpp
- libs/fgviewer/web/api.js
- libs/fgviewer/web/app.js
- libs/fgviewer/web/index.html

</details>



The FrameGraph System is a resource management and dependency tracking framework in Filament that efficiently orchestrates rendering passes and their resources. It automatically handles resource allocation, tracks dependencies between passes, and optimizes rendering by culling unnecessary work.

## Overview

The FrameGraph provides a declarative API where developers define "what" needs to be rendered and the dependencies between those operations, rather than manually managing the "how" and "when" of resource lifecycles.

Title: FrameGraph Architecture
```mermaid
flowchart TD
    subgraph "FrameGraph System"
        FG["FrameGraph"]
        Builder["FrameGraph::Builder"]
        Pass["FrameGraphPass"]
        Resources["FrameGraphResources"]
        DependencyGraph["DependencyGraph"]
        
        FG --> Builder
        FG --> Pass
        FG --> Resources
        FG --> DependencyGraph
        
        Pass --> PassNode["PassNode"]
        PassNode --> RenderPassNode["RenderPassNode"]
        
        Resources --> VirtualResource["VirtualResource"]
        VirtualResource --> ResourceNode["ResourceNode"]
    end
    
    subgraph "User Application"
        Application["Application"]
        Application --> FG
    end
    
    subgraph "Backend"
        Driver["DriverApi"]
        FG --> Driver
    end
```

Sources: [filament/src/fg/FrameGraph.h:56-546](), [filament/src/fg/FrameGraph.cpp:46-611]()

The FrameGraph solves several problems in modern GPU rendering:

1.  **Resource Management**: Automatically allocates and deallocates GPU resources with optimal lifetimes using a `TextureCacheInterface`. [filament/src/fg/FrameGraph.h:81-83]()
2.  **Dependency Tracking**: Creates a directed acyclic graph (DAG) of rendering passes and resources via `DependencyGraph`. [filament/src/fg/details/DependencyGraph.h:35-40]()
3.  **Optimization**: Eliminates redundant work by culling unused passes and resources during the `compile()` phase. [filament/src/fg/FrameGraph.cpp:148-150]()
4.  **Synchronization**: Ensures correct resource access order between passes by resolving read/write versions. [filament/src/fg/FrameGraph.cpp:252-283]()

## Core Components

### FrameGraph Class

The `FrameGraph` class is the central controller. It uses a `LinearAllocatorArena` for high-performance internal allocations during graph construction. [filament/src/fg/FrameGraph.cpp:84-90]()

Title: FrameGraph Code Entities
```mermaid
classDiagram
    class FrameGraph {
        -DependencyGraph mGraph
        -LinearAllocatorArena mArena
        +addPass()
        +compile()
        +execute()
    }
    
    class Builder {
        -FrameGraph mFrameGraph
        -PassNode mPassNode
        +create()
        +read()
        +write()
        +declareRenderPass()
        +sideEffect()
    }
    
    class PassNode {
        +vector devirtualize
        +vector destroy
        +execute()
    }
    
    class ResourceNode {
        +FrameGraphHandle resourceHandle
        +bool hasActiveReaders()
    }
    
    FrameGraph "1" *-- "1" DependencyGraph : owns
    FrameGraph "1" *-- "n" PassNode : manages
    Builder ..> PassNode : configures
    PassNode --|> Node : inherits
    ResourceNode --|> Node : inherits
```

Sources: [filament/src/fg/FrameGraph.h:61-460](), [filament/src/fg/details/PassNode.h:36-45](), [filament/src/fg/details/ResourceNode.h:32-40]()

### Resources and Handles

Resources are managed through `FrameGraphId<T>`, which are type-safe handles. [filament/src/fg/FrameGraphId.h:34-40]()

*   **Virtual Resources**: Abstract representations (e.g., `FrameGraphTexture`) that don't hold actual GPU memory until devirtualized. [filament/src/fg/FrameGraph.h:59-60]()
*   **Resource Versioning**: When a pass calls `builder.write()`, the FrameGraph creates a new `ResourceNode` representing a new version of that resource. [filament/src/fg/FrameGraph.cpp:352-399]()

### Passes and Execution

Passes are defined by two lambdas: a **Setup** lambda (run immediately) and an **Execute** lambda (deferred). [filament/src/fg/FrameGraph.h:252-270]()

```cpp
struct MyData { FrameGraphId<FrameGraphTexture> tex; };

fg.addPass<MyData>("MyPass",
    [&](FrameGraph::Builder& builder, MyData& data) {
        data.tex = builder.create<FrameGraphTexture>("Temp", { .width = 1024 });
        data.tex = builder.write(data.tex); // Setup: Declare dependencies
    },
    [=](FrameGraphResources const& resources, MyData const& data, DriverApi& driver) {
        auto tex = resources.get(data.tex); // Execute: Use concrete resource
    });
```

Sources: [filament/src/fg/FrameGraphPass.h:58-86](), [filament/src/fg/FrameGraph.h:276-282]()

## Resource Lifecycle

The FrameGraph transitions resources through several states:

1.  **Declaration**: `builder.create()` or `fg.import()` registers a `VirtualResource`. [filament/src/fg/FrameGraph.cpp:264-291]()
2.  **Versioning**: Each `read`/`write` operation creates a `ResourceNode` in the `DependencyGraph`. [filament/src/fg/FrameGraph.cpp:305-349]()
3.  **Culling**: `compile()` removes nodes with a refcount of 0 that aren't marked as targets. [filament/src/fg/FrameGraph.cpp:148-150]()
4.  **Devirtualization**: Just before a pass executes, `PassNode::execute` calls `devirtualize` to allocate actual GPU handles. [filament/src/fg/PassNode.cpp:69-71]()
5.  **Destruction**: After the last pass using a resource finishes, it is returned to the cache. [filament/src/fg/PassNode.cpp:76-78]()

Sources: [filament/src/fg/FrameGraph.cpp:189-202](), [filament/src/fg/PassNode.cpp:63-79]()

## Dependency Graph and Culling

The `DependencyGraph` is a specialized graph structure where `PassNode` and `ResourceNode` act as vertices, and usage declarations act as `Edge` objects. [filament/src/fg/details/DependencyGraph.h:35-40]()

*   **Pass Culling**: A pass is culled if none of its output resources are needed by subsequent active passes. [filament/src/fg/FrameGraph.cpp:155-159]()
*   **Side Effects**: A pass can be protected from culling by calling `builder.sideEffect()`. [filament/src/fg/FrameGraph.cpp:54-56]()
*   **Imported Resources**: Writing to an imported resource automatically triggers a side effect. [filament/src/fg/FrameGraph.cpp:364-366]()

Sources: [filament/src/fg/DependencyGraph.cpp:44-78](), [filament/test/filament_framegraph_test.cpp:113-145]()

## Advanced API Features

### Render Pass Declaration

The `declareRenderPass` function simplifies the setup of `backend::RenderPassParams`. It automatically calculates `discardStart` and `discardEnd` flags based on resource lifetimes. [filament/src/fg/PassNode.cpp:81-126]()

*   **Discard Start**: Set if the attachment has no prior writer. [filament/src/fg/PassNode.cpp:172-174]()
*   **Discard End**: Set if the pass is the last reader/writer of the resource. [filament/src/fg/PassNode.cpp:161-163]()

### Resource Forwarding

`forwardResource` allows one resource to take over the identity of another. This is used to optimize memory by avoiding copies when a pass simply modifies a resource in-place. [filament/src/fg/FrameGraph.cpp:401-438]()

## Debugging: fgviewer

Filament includes a debug tool called `fgviewer` for visualizing the FrameGraph. [filament/src/fg/FrameGraph.h:39-49]()

*   **DebugServer**: A local HTTP server that serves a web-based UI. [libs/fgviewer/src/DebugServer.cpp:149-194]()
*   **Graphviz Export**: The system can generate DOT files representing the graph state. [filament/src/fg/details/DependencyGraph.h:87-88]()
*   **Readback Pass**: When enabled, the `FgviewerManager` injects extra passes into the graph to read back texture data for inspection in the web UI. [filament/src/fg/FrameGraph.cpp:138-143]()

Title: fgviewer Data Flow
```mermaid
flowchart LR
    FG["FrameGraph"] --> Info["FrameGraphInfo"]
    Info --> Server["DebugServer (CivetWeb)"]
    Server -- "JSON/WebSocket" --> Web["Web UI (app.js)"]
    Web -- "Graphviz" --> Render["SVG Visualization"]
```

Sources: [libs/fgviewer/src/DebugServer.cpp:204-211](), [libs/fgviewer/web/app.js:51-52](), [libs/fgviewer/include/fgviewer/FrameGraphInfo.h:32-116]()

## Summary Table of Key Classes

| Class | Responsibility | Source |
| :--- | :--- | :--- |
| `FrameGraph` | Main entry point; manages the arena and graph compilation. | [filament/src/fg/FrameGraph.h:61]() |
| `PassNode` | Represents a single execution unit in the graph. | [filament/src/fg/details/PassNode.h:36]() |
| `ResourceNode` | Represents a specific version/state of a resource. | [filament/src/fg/details/ResourceNode.h:32]() |
| `DependencyGraph` | Low-level DAG implementation for culling and sorting. | [filament/src/fg/details/DependencyGraph.h:35]() |
| `FrameGraphId<T>` | Type-safe handle for virtual resources. | [filament/src/fg/FrameGraphId.h:34]() |
| `TextureCacheInterface` | Backend-agnostic allocator for concrete GPU resources. | [filament/src/fg/FrameGraph.h:53]() |

Sources: [filament/src/fg/FrameGraph.h:51-61](), [filament/src/fg/details/DependencyGraph.h:35-40](), [filament/src/fg/FrameGraphId.h:34-40]()

---

# Page: Post-Processing Effects

# Post-Processing Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-android/src/main/cpp/ColorGrading.cpp
- android/filament-android/src/main/cpp/ToneMapper.cpp
- android/filament-android/src/main/cpp/View.cpp
- android/filament-android/src/main/java/com/google/android/filament/ColorGrading.java
- android/filament-android/src/main/java/com/google/android/filament/ToneMapper.java
- android/filament-android/src/main/java/com/google/android/filament/View.java
- filament/CMakeLists.txt
- filament/benchmark/CMakeLists.txt
- filament/benchmark/PerformanceCounters.h
- filament/benchmark/README.md
- filament/benchmark/benchmark_filament.cpp
- filament/include/filament/ColorGrading.h
- filament/include/filament/ToneMapper.h
- filament/include/filament/View.h
- filament/src/ColorSpaceUtils.h
- filament/src/MaterialDefinition.cpp
- filament/src/MaterialDefinition.h
- filament/src/PostProcessManager.cpp
- filament/src/PostProcessManager.h
- filament/src/RenderPass.cpp
- filament/src/RenderPass.h
- filament/src/Renderer.cpp
- filament/src/RendererUtils.cpp
- filament/src/RendererUtils.h
- filament/src/ShadowMap.cpp
- filament/src/ShadowMap.h
- filament/src/ShadowMapManager.cpp
- filament/src/ShadowMapManager.h
- filament/src/ToneMapper.cpp
- filament/src/View.cpp
- filament/src/details/ColorGrading.cpp
- filament/src/details/ColorGrading.h
- filament/src/details/Renderer.cpp
- filament/src/details/Renderer.h
- filament/src/details/View.cpp
- filament/src/details/View.h
- filament/src/ds/ColorPassDescriptorSet.cpp
- filament/src/ds/ColorPassDescriptorSet.h
- filament/src/ds/DescriptorSet.cpp
- filament/src/ds/DescriptorSet.h
- filament/src/ds/SsrPassDescriptorSet.cpp
- filament/src/fsr.cpp
- filament/src/fsr.h
- filament/src/materials/bloom/bloomDownsample.mat
- filament/src/materials/bloom/bloomUpsample.mat
- filament/src/materials/dof/dof.mat
- filament/src/materials/dof/dofCoc.mat
- filament/src/materials/dof/dofCombine.mat
- filament/src/materials/dof/dofDilate.mat
- filament/src/materials/dof/dofDownsample.mat
- filament/src/materials/dof/dofMedian.mat
- filament/src/materials/dof/dofMipmap.mat
- filament/src/materials/dof/dofTiles.mat
- filament/src/materials/dof/dofTilesSwizzle.mat
- filament/src/materials/dof/dofUtils.fs
- filament/src/materials/fsr/ffx_fsr1.h
- filament/src/materials/fsr/ffx_fsr1_mobile.fs
- filament/src/materials/fsr/fsr_easu.mat
- filament/src/materials/fsr/fsr_easu_mobile.mat
- filament/src/materials/fsr/fsr_easu_mobileF.mat
- filament/src/materials/fsr/fsr_rcas.mat
- filament/src/materials/shadowmap.mat
- filament/src/materials/ssao/bilateralBlur.mat
- filament/src/materials/ssao/bilateralBlurBentNormals.mat
- filament/src/materials/ssao/mipmapDepth.mat
- filament/src/materials/ssao/sao.mat
- filament/src/materials/ssao/saoBentNormals.mat
- filament/src/materials/ssao/saoImpl.fs
- filament/src/materials/ssao/ssaoUtils.fs
- filament/src/materials/ssao/ssct.fs
- filament/src/materials/ssao/ssctImpl.fs
- filament/src/materials/utils/depthUtils.fs
- filament/src/materials/utils/geometry.fs
- libs/filabridge/include/private/filament/DescriptorSets.h
- libs/filabridge/include/private/filament/Variant.h
- libs/filabridge/src/DescriptorSets.cpp
- libs/filabridge/src/Variant.cpp
- libs/filamat/src/shaders/SibGenerator.cpp
- libs/matdbg/src/CommonWriter.cpp
- samples/material_sandbox.cpp
- samples/material_sandbox.h
- shaders/src/surface_fog.fs
- shaders/src/surface_main.fs

</details>



## Purpose and Scope

This document describes Filament's post-processing system, which applies image-based effects after the main color pass. The `PostProcessManager` class ([filament/src/PostProcessManager.h:74]()) orchestrates all post-processing effects including:

- **Anti-Aliasing**: TAA ([filament/src/PostProcessManager.cpp:2081]()), FXAA ([filament/src/PostProcessManager.cpp:2223]())
- **Occlusion**: SSAO/GTAO ([filament/src/PostProcessManager.cpp:821]())
- **Reflections**: SSR ([filament/src/PostProcessManager.cpp:721]())
- **Optical Effects**: Bloom ([filament/src/PostProcessManager.cpp:1224]()), Depth of Field ([filament/src/PostProcessManager.cpp:1486]()), Lens Flare ([filament/src/PostProcessManager.cpp:1890]())
- **Color Processing**: Color grading and tone mapping ([filament/src/PostProcessManager.cpp:1766]())
- **Upscaling**: FSR1 ([filament/src/PostProcessManager.cpp:2487]()), SGSR ([filament/src/PostProcessManager.cpp:2444]()), Bilinear ([filament/src/PostProcessManager.cpp:2475]())

The system integrates with `FrameGraph` ([filament/src/fg/FrameGraph.cpp:38]()) for automatic pass scheduling, resource aliasing, and memory management. Each effect is implemented as one or more pre-compiled materials registered in the `mMaterialRegistry` ([filament/src/PostProcessManager.h:451]()).

Sources: [filament/src/PostProcessManager.h:74-267](), [filament/src/PostProcessManager.cpp:25-37]()

---

## Architecture Overview

The post-processing system centers on `PostProcessManager` ([filament/src/PostProcessManager.h:74]()) which owns the material registry and descriptor sets required for image-space passes.

**Core Components Diagram**

```mermaid
graph TB
    subgraph "PostProcessManager Members"
        mEngine["mEngine: FEngine&"]
        mMaterialRegistry["mMaterialRegistry<br/>tsl::robin_map<br/>string_view → PostProcessMaterial"]
        mMaterialInstanceManager["mMaterialInstanceManager<br/>MaterialInstanceManager"]
        mPostProcessDescriptorSet["mPostProcessDescriptorSet<br/>PostProcessDescriptorSet"]
        mSsrPassDescriptorSet["mSsrPassDescriptorSet<br/>SsrPassDescriptorSet"]
    end
    
    subgraph "Material System"
        PostProcessMaterial["PostProcessMaterial"]
        loadMaterial["loadMaterial()"]
        getMaterial["getMaterial()"]
    end
    
    subgraph "Descriptor Management"
        setFrameUniforms["setFrameUniforms()"]
        DescriptorSet["DescriptorSet (filament/src/ds/)"]
    end
    
    subgraph "Rendering Helpers"
        renderFullScreenQuad["renderFullScreenQuad()"]
        commitAndRenderFullScreenQuad["commitAndRenderFullScreenQuad()"]
    end
    
    mMaterialRegistry --> PostProcessMaterial
    PostProcessMaterial --> loadMaterial
    PostProcessMaterial --> getMaterial
    
    mPostProcessDescriptorSet --> setFrameUniforms
    setFrameUniforms --> DescriptorSet
    
    mMaterialInstanceManager --> renderFullScreenQuad
    renderFullScreenQuad --> commitAndRenderFullScreenQuad
```

**Key Members and Methods:**

| Member/Method | Location | Purpose |
|---------------|----------|---------|
| `mMaterialRegistry` | [filament/src/PostProcessManager.h:451]() | Maps material names to `PostProcessMaterial` wrappers |
| `mMaterialInstanceManager` | [filament/src/PostProcessManager.h:444]() | Pools `FMaterialInstance` objects for reuse |
| `mPostProcessDescriptorSet` | [filament/src/PostProcessManager.h:425]() | Manages bindings for color, depth, and AO samplers |
| `renderFullScreenQuad()` | [filament/src/PostProcessManager.cpp:487]() | Low-level utility to draw a full-screen triangle |
| `commitAndRenderFullScreenQuad()` | [filament/src/PostProcessManager.cpp:517]() | Binds material, sets pipeline state, and draws |

Sources: [filament/src/PostProcessManager.h:74-453](), [filament/src/PostProcessManager.cpp:137-195](), [filament/src/PostProcessManager.cpp:487-534]()

---

## Post-Processing Pipeline Order

Effects execute in a dependency order managed by `FrameGraph`. The sequence typically starts with structure/depth-based effects and ends with anti-aliasing and upscaling.

**Effect Execution Order Diagram**

```mermaid
graph TB
    subgraph "Depth-Based Pre-Passes"
        structure["PostProcessManager::structure()"]
        ssao["PostProcessManager::screenSpaceAmbientOcclusion()"]
        ssr["PostProcessManager::ssr()"]
    end
    
    subgraph "Scene Rendering"
        colorPass["Main Color Pass (FRenderer::render)"]
    end
    
    subgraph "Post-Color Effects"
        dof["PostProcessManager::dof()"]
        bloom["PostProcessManager::bloom()"]
        flare["PostProcessManager::flarePass()"]
    end
    
    subgraph "Final Compositing"
        colorGrading["PostProcessManager::colorGrading()"]
        taa["PostProcessManager::taa()"]
        upscale["PostProcessManager::upscale()"]
    end
    
    structure --> ssao
    ssao --> ssr
    ssr --> colorPass
    colorPass --> dof
    dof --> bloom
    bloom --> flare
    flare --> colorGrading
    colorGrading --> taa
    taa --> upscale
```

**Method Call Sequence:**

| Order | Method | Purpose | Returns |
|-------|--------|---------|---------|
| 1 | `structure()` | Generates depth hierarchy and picking buffer | `StructurePassOutput` |
| 2 | `screenSpaceAmbientOcclusion()` | Computes AO visibility | `FrameGraphId<FrameGraphTexture>` |
| 3 | `ssr()` | Computes screen-space reflections | `FrameGraphId<FrameGraphTexture>` |
| 4 | `dof()` | Applies bokeh blur based on depth | `FrameGraphId<FrameGraphTexture>` |
| 5 | `bloom()` | Extracts and blurs bright areas | `BloomPassOutput` |
| 6 | `colorGrading()` | Tone mapping, LUT application, and dithering | `FrameGraphId<FrameGraphTexture>` |
| 7 | `taa()` | Temporal anti-aliasing using history buffers | `FrameGraphId<FrameGraphTexture>` |
| 8 | `upscale()` | Resizes image (FSR, SGSR, or Bilinear) | `FrameGraphId<FrameGraphTexture>` |

Sources: [filament/src/PostProcessManager.h:105-212](), [filament/src/details/Renderer.cpp:94-171](), [filament/src/PostProcessManager.cpp:821-1063]()

---

## Temporal Anti-Aliasing (TAA)

TAA uses temporal accumulation with sub-pixel jittering to supersample the image over multiple frames. It relies on the `FrameHistory` ([filament/src/FrameHistory.h]()) to store previous frame data.

**TAA Implementation Flow**

```mermaid
graph TB
    subgraph "Jitter Calculation"
        halton["halton(frameId, 2/3)"]
        sHaltonSamples["sHaltonSamples[32]"]
    end
    
    subgraph "FrameGraph Pass"
        taaPass["PostProcessManager::taa()"]
        history["Import History Texture"]
        taaMat["Render taa.mat"]
    end
    
    subgraph "Shader Logic (taa.mat)"
        reproject["Reproject uv using Velocity"]
        clamping["Neighborhood Clamping (YCoCg)"]
        blend["Alpha Blending current/history"]
    end
    
    sHaltonSamples --> halton
    halton --> taaPass
    taaPass --> history
    history --> taaMat
    taaMat --> reproject
    reproject --> clamping
    clamping --> blend
```

**Key Components:**
- **Jitter Sequences**: Halton, RGSS, and Helix patterns are used to offset the projection matrix ([filament/src/PostProcessManager.cpp:198-225]()).
- **History Management**: `taa()` imports the previous frame's color and depth from the `FrameHistory` ([filament/src/PostProcessManager.cpp:2118-2130]()).
- **Specialization**: The TAA material supports specialization constants for box clipping and variance gamma ([filament/src/PostProcessManager.cpp:2650-2685]()).

Sources: [filament/src/PostProcessManager.cpp:198-225](), [filament/src/PostProcessManager.cpp:2081-2221](), [filament/src/PostProcessManager.cpp:2650-2685]()

---

## SSAO and Structure Passes

SSAO computes ambient occlusion by sampling a depth hierarchy. The structure pass ([filament/src/PostProcessManager.cpp:557]()) provides this hierarchy.

**SSAO and Structure Pipeline**

```mermaid
graph LR
    subgraph "Structure"
        structPass["structure()"]
        mipmapDepth["mipmapDepth.mat"]
    end
    
    subgraph "Occlusion"
        ssaoPass["screenSpaceAmbientOcclusion()"]
        saoMat["sao.mat / gtao.mat"]
        blur["bilateralBlur.mat"]
    end
    
    structPass --> mipmapDepth
    mipmapDepth --> ssaoPass
    ssaoPass --> saoMat
    saoMat --> blur
```

- **Depth Hierarchy**: `mipmapDepth.mat` generates a pyramid of depth values used for fast sampling ([filament/src/PostProcessManager.cpp:1011]()).
- **Bilateral Blur**: A separable bilateral filter ([filament/src/PostProcessManager.cpp:1034]()) preserves edges while smoothing AO noise.
- **Picking**: The structure pass can optionally output a picking buffer for object selection ([filament/src/PostProcessManager.cpp:557]()).

Sources: [filament/src/PostProcessManager.cpp:557-640](), [filament/src/PostProcessManager.cpp:821-1063]()

---

## Color Grading and Subpass Optimization

Color grading transforms HDR linear color to LDR using a 3D LUT ([filament/src/PostProcessManager.cpp:1766]()).

**Subpass Optimization (TBDR)**
On Tile-Based Deferred Rendering (TBDR) architectures, Filament optimizes color grading by executing it as a subpass. This allows the color grading shader to read directly from MSAA tile memory, avoiding an expensive resolve to system memory.

- **Config**: `ColorGradingConfig::asSubpass` toggles this behavior ([filament/src/PostProcessManager.h:80]()).
- **Variants**: Specialized materials like `colorGradingAsSubpass` are used ([filament/src/PostProcessManager.cpp:1821]()).

Sources: [filament/src/PostProcessManager.h:79-86](), [filament/src/PostProcessManager.cpp:1766-2025]()

---

## Upscaling (FSR and SGSR)

Filament supports multiple upscaling technologies for dynamic resolution rendering.

| Method | Quality Level | Implementation |
|--------|---------------|----------------|
| **FSR1** | Ultra | Two-pass: EASU (Edge Adaptive Spatial Upsampling) and RCAS (Robust Contrast Adaptive Sharpening) ([filament/src/PostProcessManager.cpp:2487]()). |
| **SGSR** | High | Single-pass Gaussian-based super-resolution ([filament/src/PostProcessManager.cpp:2444]()). |
| **Bilinear** | Low/Medium | Simple hardware bilinear filtering ([filament/src/PostProcessManager.cpp:2475]()). |

**FSR Implementation Details:**
- **EASU**: Edge-adaptive upsampling. Mobile variants exist to optimize for half-precision (`fsr_easu_mobile.mat`) ([filament/src/PostProcessManager.cpp:2505]()).
- **RCAS**: Contrast-adaptive sharpening applied after upsampling ([filament/src/PostProcessManager.cpp:2634]()).

Sources: [filament/src/PostProcessManager.cpp:2400-2648](), [filament/src/fsr.cpp:27-66]()

---

## Descriptor Set System

The post-processing system uses a specialized descriptor set system located in `filament/src/ds/` to manage resource bindings efficiently.

**Descriptor Set Mapping**

```mermaid
graph TB
    subgraph "Descriptor Set Classes"
        PPDS["PostProcessDescriptorSet"]
        SSRDS["SsrPassDescriptorSet"]
        SDS["StructureDescriptorSet"]
    end
    
    subgraph "Binding Points"
        PerView["DescriptorSetBindingPoints::PER_VIEW"]
    end
    
    PPDS -->|binds| PerView
    SSRDS -->|binds| PerView
    SDS -->|binds| PerView
```

- **PostProcessDescriptorSet**: Binds the main color buffer, depth buffer, SSAO result, and color grading LUT ([filament/src/ds/DescriptorSet.cpp:151]()).
- **SsrPassDescriptorSet**: Specifically handles the 2D array textures for screen-space reflections and refractions ([filament/src/ds/SsrPassDescriptorSet.cpp:155]()).
- **Uniforms**: All post-process passes bind the `PerViewUib` uniform buffer containing camera and exposure data ([filament/src/PostProcessManager.cpp:247]()).

Sources: [filament/src/ds/DescriptorSet.cpp:151-156](), [filament/src/PostProcessManager.cpp:247-259](), [filament/src/PostProcessManager.h:425-436]()

---

# Page: Shadow Mapping System

# Shadow Mapping System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-android/src/main/cpp/View.cpp
- android/filament-android/src/main/java/com/google/android/filament/View.java
- filament/CMakeLists.txt
- filament/include/filament/View.h
- filament/src/PostProcessManager.cpp
- filament/src/PostProcessManager.h
- filament/src/RenderPass.cpp
- filament/src/RenderPass.h
- filament/src/Renderer.cpp
- filament/src/RendererUtils.cpp
- filament/src/RendererUtils.h
- filament/src/ShadowMap.cpp
- filament/src/ShadowMap.h
- filament/src/ShadowMapManager.cpp
- filament/src/ShadowMapManager.h
- filament/src/View.cpp
- filament/src/details/Renderer.cpp
- filament/src/details/Renderer.h
- filament/src/details/Skybox.cpp
- filament/src/details/View.cpp
- filament/src/details/View.h
- filament/src/materials/defaultMaterial.mat
- filament/src/materials/skybox.mat

</details>



## Purpose and Scope

The Shadow Mapping System is responsible for generating and managing shadow maps for directional, spot, and point lights in Filament's rendering pipeline. It handles shadow map allocation, view frustum computation, rendering of shadow casters, and optional post-processing techniques like Variance Shadow Maps (VSM).

This document covers the shadow map generation pipeline, including cascaded shadow maps, shadow atlasing, and various shadow filtering techniques. For information about how shadows are applied during the color pass, see the material system documentation.

**Sources:** [filament/src/ShadowMap.h:61-77](), [filament/src/ShadowMapManager.h:81-93]()

## Shadow Map Types and Techniques

Filament supports three primary shadow map types, each optimized for different light configurations:

| Shadow Type | Light Type | Maps Required | Primary Use Case |
|-------------|------------|---------------|------------------|
| `DIRECTIONAL` | Directional light | 1-4 cascades | Sun/moon lighting with large coverage |
| `SPOT` | Spot light | 1 per light | Focused lighting (flashlights, stage lights) |
| `POINT` | Point light | 6 per light | Omnidirectional lighting (bulbs, candles) |

### Shadow Filtering Techniques

The system implements multiple shadow filtering and variance techniques:

- **PCF (Percentage Closer Filtering)**: Standard shadow mapping with edge softening.
- **VSM (Variance Shadow Maps)**: Stores depth moments for softer shadows with mipmapping.
- **DPCF**: Depth-based PCF variant.
- **PCSS (Percentage Closer Soft Shadows)**: Contact-hardening shadows.
- **LISPSM (Light-Space Perspective Shadow Maps)**: Warps shadow space to reduce perspective aliasing for directional lights.

**Sources:** [filament/src/ShadowMap.h:63-66](), [filament/src/ShadowMap.cpp:172-187](), [filament/src/ShadowMapManager.cpp:173-188]()

## Architecture Overview

The shadow mapping system is composed of several primary classes working in coordination:

### Code Entity Association

The following diagram maps high-level shadow concepts to their implementation classes and functions.

```mermaid
graph TB
    subgraph "Management & Allocation"
        SMM["ShadowMapManager"]
        SMM_Builder["ShadowMapManager::Builder"]
        AtlasAlloc["AtlasAllocator"]
    end
    
    subgraph "Logic & Geometry"
        SM["ShadowMap"]
        SM_UpdateDir["ShadowMap::updateDirectional()"]
        SM_UpdateSpot["ShadowMap::updateSpot()"]
        SM_LISPSM["ShadowMap::applyLISPSM()"]
    end
    
    subgraph "GPU Data Structures"
        SUib["ShadowUib (Uniform Buffer)"]
        SAtlas["Shadow Atlas (HwTexture)"]
    end
    
    SMM_Builder -->|"configures"| SMM
    SMM -->|"owns N instances of"| SM
    SMM -->|"uses"| AtlasAlloc
    AtlasAlloc -->|"packs into"| SAtlas
    SM_UpdateDir -->|"calculates"| SUib
    SM_UpdateSpot -->|"calculates"| SUib
    SM_LISPSM -->|"warps"| SM_UpdateDir
```

### Key Classes

- **`ShadowMapManager`**: Manages all shadow maps for a `FView`, allocates atlas space, and coordinates updates [filament/src/ShadowMapManager.h:81]().
- **`ShadowMap`**: Individual shadow map instance containing its own `FCamera`, viewport, and shader parameters [filament/src/ShadowMap.h:61]().
- **`ShadowMapManager::Builder`**: Fluent API for declaring which lights need shadow maps during the prepare phase [filament/src/ShadowMapManager.h:123]().
- **`AtlasAllocator`**: Manages 2D texture atlas packing for efficient shadow map storage [filament/src/AtlasAllocator.cpp:1-50]().

**Sources:** [filament/src/ShadowMapManager.cpp:81-93](), [filament/src/ShadowMap.cpp:61-77](), [filament/src/ShadowMapManager.h:191-224]()

## Shadow Map Lifecycle

The shadow mapping system follows a precise lifecycle each frame, integrated into the `FRenderer` and `FView` prepare/render phases.

```mermaid
sequenceDiagram
    participant View as FView
    participant SMMB as ShadowMapManager::Builder
    participant SMM as ShadowMapManager
    participant SM as ShadowMap
    participant FG as FrameGraph
    
    Note over View: prepareShadowing()
    View->>SMMB: Create Builder
    View->>SMMB: directionalShadowMap(lightIndex, options)
    View->>SMMB: shadowMap(lightIndex, isSpot, options)
    
    View->>SMM: update(driver, builder, engine, ...)
    SMM->>SMM: calculateTextureRequirements()
    
    loop For each ShadowMap
        SMM->>SM: updateDirectional() or updateSpot()
        SM->>SM: computeDirectionalShadowBounds()
        SM->>SM: computeFocusParams()
    end
    
    Note over View: render() phase
    View->>SMM: render(engine, fg, passBuilder, ...)
    SMM->>FG: addPass("Shadow Pass")
    
    loop For each ShadowMap Pass
        FG->>SM: Render shadow casters via RenderPass
    end
```

**Sources:** [filament/src/details/View.cpp:170-184](), [filament/src/ShadowMapManager.cpp:134-189](), [filament/src/ShadowMapManager.cpp:226-240]()

## Directional Light Shadows

### Cascaded Shadow Maps (CSM)

Directional lights use cascades to balance quality and coverage. The split positions are determined based on the view frustum.

- **Split Computation**: Cascades are handled in `ShadowMapManager::updateCascadeShadowMaps()` [filament/src/ShadowMapManager.cpp:180]().
- **Focusing**: `ShadowMap::computeFocusParams()` tightens the light's projection to only include the intersection of the view frustum and shadow casters [filament/src/ShadowMap.cpp:447-504]().

### LISPSM (Light-Space Perspective Shadow Maps)

For directional lights, LISPSM warps shadow space to reduce perspective aliasing. This is applied in `ShadowMap::applyLISPSM()` [filament/src/ShadowMap.cpp:394-445]().

**Sources:** [filament/src/ShadowMap.cpp:126-187](), [filament/src/ShadowMapManager.cpp:191-205]()

## Spot and Point Light Shadows

### Spot Light Shadows

Spot lights use a single perspective shadow map. The view matrix is computed using `ShadowMap::getDirectionalLightViewMatrix()` [filament/src/ShadowMap.cpp:101-109](), and the projection is a standard perspective matrix [filament/src/ShadowMap.cpp:326-364]().

### Point Light Shadows

Point lights require 6 shadow maps (one per cube face). These are initialized with different faces in `ShadowMapManager::Builder::shadowMap()` [filament/src/ShadowMapManager.cpp:207-224]().
The view matrix for each face is computed in `ShadowMap::getPointLightViewMatrix()` [filament/src/ShadowMap.cpp:111-124]().

**Sources:** [filament/src/ShadowMap.cpp:326-392](), [filament/src/ShadowMapManager.cpp:207-224]()

## Variance Shadow Maps (VSM)

VSM is an alternative to PCF that enables pre-filtered shadows through mipmapping and blurring.

- **Moments**: VSM stores $d$ and $d^2$ (depth and depth squared).
- **Post-Processing**: The `PostProcessManager` handles VSM mipmap generation in `generateGaussianMipmap()` [filament/src/PostProcessManager.cpp:131-133]().
- **EVSM**: Exponential Variance Shadow Maps are also supported to reduce light bleeding [filament/src/PostProcessManager.cpp:32]().

**Sources:** [filament/src/PostProcessManager.cpp:32](), [filament/src/ShadowMapManager.cpp:160]()

## Shadow Atlas Management

The shadow atlas efficiently packs multiple shadow maps into a single texture or texture array.

- **Allocation**: The `ShadowMapManager` calculates texture requirements based on the number of requested shadow maps and their resolutions [filament/src/ShadowMapManager.cpp:175]().
- **Scissoring**: Since multiple maps share one texture, normalized scissor coordinates are computed for each map and stored in the `ShadowUib` [filament/src/ShadowMapManager.cpp:756-850]().

**Sources:** [filament/src/ShadowMapManager.cpp:81-93](), [filament/src/ShadowMapManager.cpp:756-850]()

## Implementation Details

### ShadowUib (Uniform Buffer)

The `ShadowUib` structure (defined in `UibStructs.h`) is updated in `ShadowMapManager` to provide the GPU with shadow transformation matrices and atlas parameters.

| Member | Description |
|--------|-------------|
| `lightFromWorldMatrix` | Array of world-to-shadow-clip matrices [filament/src/ShadowMapManager.cpp:760](). |
| `scissorNormalized` | Normalized UV coordinates for the atlas sub-region [filament/src/ShadowMapManager.cpp:762](). |
| `layer` | Texture array layer index for the shadow map [filament/src/ShadowMapManager.cpp:763](). |

### RenderPass Integration

Shadow maps are rendered using `RenderPass` with the `CommandTypeFlags::DEPTH` flag [filament/src/RenderPass.cpp:117-122](). The system uses a specialized shadow variant of materials during this pass.

**Sources:** [filament/src/RenderPass.cpp:117-122](), [filament/src/ShadowMapManager.cpp:544-750]()

---

# Page: Material System

# Material System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filamat-android/src/main/cpp/MaterialBuilder.cpp
- android/filamat-android/src/main/java/com/google/android/filament/filamat/MaterialBuilder.java
- android/filament-android/src/main/cpp/Engine.cpp
- android/filament-android/src/main/java/com/google/android/filament/Engine.java
- docs/Filament.html
- docs/Filament.md.html
- docs/Materials.html
- docs/Materials.md.html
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
- libs/filabridge/include/filament/MaterialEnums.h
- libs/filamat/include/filamat/MaterialBuilder.h
- libs/filamat/src/Enums.cpp
- libs/filamat/src/MaterialBuilder.cpp
- libs/filamat/src/shaders/CodeGenerator.cpp
- libs/filamat/src/shaders/CodeGenerator.h
- libs/filamat/src/shaders/MaterialInfo.h
- libs/filamat/src/shaders/ShaderGenerator.cpp
- libs/filamat/src/shaders/ShaderGenerator.h
- libs/filamat/tests/test_filamat.cpp
- shaders/CMakeLists.txt
- shaders/src/post_process_main.fs

</details>



The Material System is responsible for defining, compiling, and managing the visual appearance of surfaces in Filament. It provides a builder API for creating materials, a shader generation pipeline that produces optimized shaders for multiple graphics backends, and a variant system that enables runtime shader permutations based on rendering features.

For information about the shader compilation pipeline and cross-compilation to different backends, see [Shader Compilation Pipeline](#4.2). For details on runtime material loading and instance management, see [Runtime Material Management](#4.3). For the underlying graphics backend abstraction, see [Backend Architecture and Driver Interface](#5.1).

## System Overview

The material system consists of three major phases: material definition, shader generation and compilation, and runtime usage. Materials can be defined using either the `MaterialBuilder` C++ API or `.mat` files processed by the `matc` tool. Both paths converge on shader generation, which produces GLSL code that is then compiled to SPIR-V and cross-compiled to target-specific shader languages (MSL, WGSL, optimized GLSL). The output is a material package (`.filamat` file) containing all shader variants and metadata for runtime loading.

```mermaid
graph TB
    subgraph "Material Definition"
        MatFile[".mat File"]
        MatBuilder["MaterialBuilder C++ API<br/>(filamat/MaterialBuilder.h)"]
    end
    
    subgraph "Material Configuration"
        Props["Material Properties<br/>(baseColor, roughness, etc.)"]
        Params["User Parameters<br/>(uniforms, samplers)"]
        ShaderCode["Shader Code<br/>(material(), materialVertex())"]
        Settings["Rendering Settings<br/>(blending, culling, etc.)"]
    end
    
    subgraph "Shader Generation"
        ShaderGen["ShaderGenerator<br/>(ShaderGenerator.cpp)"]
        CodeGen["CodeGenerator<br/>(CodeGenerator.cpp)"]
        Variants["Variant Generation<br/>(lighting, shadows, skinning, etc.)"]
    end
    
    subgraph "Compilation Pipeline"
        GLSLOut["Generated GLSL"]
        GLSLang["GLSLang<br/>(GLSL → SPIR-V)"]
        SPIRVTools["SPIRV-Tools<br/>(Optimization)"]
        SPIRVCross["SPIRV-Cross<br/>(→ MSL, WGSL)"]
    end
    
    subgraph "Output"
        Package["Material Package<br/>(.filamat)"]
        ShaderBlob["Shader Binaries<br/>(SPIR-V, MSL, WGSL, GLSL)"]
        Metadata["Material Metadata<br/>(SIB, UIB, properties)"]
    end
    
    MatFile -->|"matc"| MatBuilder
    MatBuilder --> Props
    MatBuilder --> Params
    MatBuilder --> ShaderCode
    MatBuilder --> Settings
    
    Props --> ShaderGen
    Params --> ShaderGen
    ShaderCode --> ShaderGen
    Settings --> ShaderGen
    
    ShaderGen --> CodeGen
    ShaderGen --> Variants
    CodeGen --> GLSLOut
    Variants --> GLSLOut
    
    GLSLOut --> GLSLang
    GLSLang --> SPIRVTools
    SPIRVTools --> SPIRVCross
    
    SPIRVCross --> ShaderBlob
    GLSLOut --> ShaderBlob
    ShaderBlob --> Package
    Props --> Metadata
    Params --> Metadata
    Metadata --> Package
```

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:1-300](), [libs/filamat/src/shaders/ShaderGenerator.cpp:1-100](), [libs/filamat/src/shaders/CodeGenerator.cpp:1-100]()

## Material Definition Architecture

The `MaterialBuilder` class serves as the primary interface for defining materials. It collects material properties (which control the shading model and surface appearance), user-defined parameters (uniforms and samplers accessible in shader code), custom shader code, and raster state configuration. The builder pattern allows incremental configuration before compilation.

```mermaid
graph TB
    subgraph "MaterialBuilder Configuration"
        MB["MaterialBuilder"]
        
        ShadingModel["shading()<br/>LIT, UNLIT, SUBSURFACE, CLOTH"]
        MatDomain["materialDomain()<br/>SURFACE, POST_PROCESS, COMPUTE"]
        
        Props["Properties<br/>baseColor, roughness, metallic<br/>normal, emissive, etc."]
        Params["parameter()<br/>Uniforms & Samplers"]
        Constants["constant()<br/>Specialization Constants"]
        Buffers["buffer()<br/>SSBOs"]
        
        FragCode["material()<br/>Fragment shader code"]
        VertCode["materialVertex()<br/>Vertex shader code"]
        
        RasterState["Raster State<br/>blending(), culling()<br/>depthWrite(), etc."]
        
        Attributes["require()<br/>Required vertex attributes"]
        Variables["variable()<br/>Custom varyings"]
    end
    
    MB --> ShadingModel
    MB --> MatDomain
    MB --> Props
    MB --> Params
    MB --> Constants
    MB --> Buffers
    MB --> FragCode
    MB --> VertCode
    MB --> RasterState
    MB --> Attributes
    MB --> Variables
    
    subgraph "Internal Structures"
        PropList["PropertyList<br/>[MATERIAL_PROPERTIES_COUNT]"]
        ParamList["std::vector<Parameter>"]
        ConstList["ConstantList"]
        BufferList["BufferContainer"]
        MaterialCode["CString mMaterialFragmentCode"]
        VertexCode["CString mMaterialVertexCode"]
    end
    
    Props --> PropList
    Params --> ParamList
    Constants --> ConstList
    Buffers --> BufferList
    FragCode --> MaterialCode
    VertCode --> VertexCode
```

**Sources:** [libs/filamat/include/filamat/MaterialBuilder.h:217-640](), [libs/filamat/src/MaterialBuilder.cpp:203-760]()

### Material Properties vs Parameters

Filament distinguishes between **properties** and **parameters**:

| Concept | Purpose | Definition | Examples |
|---------|---------|------------|----------|
| **Properties** | Define which built-in material features are used | Static boolean flags checked during shader generation | `baseColor`, `roughness`, `metallic`, `normal`, `emissive` |
| **Parameters** | User-defined values passed to shaders | Runtime uniforms and samplers with types and names | `albedoMap` (sampler2D), `tint` (float4), `uvScale` (float2) |
| **Constants** | Compile-time specialization values | Integer, float, or boolean values with defaults | Feature toggles, configuration values |

Properties are defined in the `Property` enum and determine shader code generation. When a property is set (e.g., by calling `prepareMaterial(material)` and assigning `material.baseColor` in the fragment shader), the corresponding shader paths are included. Parameters are user-defined and declare additional uniforms or samplers that the material shader code can access.

**Sources:** [libs/filabridge/include/filament/MaterialEnums.h:206-240](), [libs/filamat/src/MaterialBuilder.cpp:283-361]()

## Shader Generation System

The `ShaderGenerator` class orchestrates shader code generation by combining material configuration with Filament's built-in shader libraries. It generates vertex, fragment, or compute shaders based on the material domain, injects user shader code at appropriate points, and produces variants for different rendering features.

```mermaid
graph TB
    subgraph "ShaderGenerator Inputs"
        Props["PropertyList<br/>(which properties are set)"]
        Vars["VariableList<br/>(custom varyings)"]
        Outputs["OutputList<br/>(custom outputs)"]
        UserFrag["User Fragment Code<br/>(material function)"]
        UserVert["User Vertex Code<br/>(materialVertex function)"]
        Defines["Preprocessor Defines"]
        Consts["Specialization Constants"]
        PushConsts["Push Constants"]
    end
    
    subgraph "CodeGenerator"
        CG["CodeGenerator<br/>(per shader model/API)"]
        Prolog["generateCommonProlog()<br/>(version, extensions, precision)"]
        Getters["generateSurfaceGetters()<br/>(material property accessors)"]
        Samplers["generateCommonSamplers()<br/>(SamplerInterfaceBlock)"]
        Uniforms["generateUniforms()<br/>(BufferInterfaceBlock)"]
        Varyings["generateSurfaceShaderInputs()<br/>(attributes, varyings)"]
    end
    
    subgraph "Built-in Shader Modules"
        Types["surface_types.glsl"]
        Common["common_*.glsl"]
        Lighting["surface_lighting.fs"]
        Shading["surface_shading_*.fs"]
        MainVS["surface_main.vs"]
        MainFS["surface_main.fs"]
    end
    
    subgraph "Variant System"
        VariantGen["generateSurfaceMaterialVariantDefines()"]
        FeatureFlags["Feature Flags<br/>(DIRECTIONAL_LIGHTING, SHADOWING,<br/>SKINNING, FOG, SSR, etc.)"]
        Combination["Multiple shader permutations<br/>per material"]
    end
    
    Props --> CG
    Vars --> CG
    UserFrag --> CG
    UserVert --> CG
    
    CG --> Prolog
    CG --> Getters
    CG --> Samplers
    CG --> Uniforms
    CG --> Varyings
    
    Prolog --> OutputShader["Generated GLSL Shader"]
    Types --> OutputShader
    Common --> OutputShader
    Getters --> OutputShader
    Samplers --> OutputShader
    Uniforms --> OutputShader
    Varyings --> OutputShader
    UserFrag --> OutputShader
    UserVert --> OutputShader
    Lighting --> OutputShader
    Shading --> OutputShader
    MainVS --> OutputShader
    MainFS --> OutputShader
    
    VariantGen --> FeatureFlags
    FeatureFlags --> Combination
    Combination --> OutputShader
```

**Sources:** [libs/filamat/src/shaders/ShaderGenerator.cpp:45-310](), [libs/filamat/src/shaders/CodeGenerator.cpp:40-450]()

### Shader Code Assembly

The `CodeGenerator` class handles the low-level details of assembling GLSL code. It generates platform-specific prologues (version directives, extensions, precision qualifiers), defines based on target API and shader model, and uniform/sampler declarations. The generated shader follows this structure:

1. **Prolog**: Version, extensions, target defines, precision qualifiers [libs/filamat/src/shaders/CodeGenerator.cpp:45-120]()
2. **Specialization Constants**: Reserved and user-defined constants
3. **Defines**: Material properties, variant features, platform capabilities [libs/filamat/src/shaders/ShaderGenerator.cpp:50-140]()
4. **Uniform Interface Blocks**: Material parameters (UIB), per-view data, per-renderable data
5. **Sampler Interface Block**: Material samplers with bindings [libs/filamat/src/shaders/CodeGenerator.cpp:615-786]()
6. **Built-in shader code**: Filament's common functions, lighting, shading models
7. **User shader code**: `material()` and `materialVertex()` functions
8. **Main function**: Entry point that calls user code and built-in systems

The `CodeGenerator` constructor takes shader model, target API, target language, and feature level as parameters, which control code generation decisions throughout the process [libs/filamat/src/shaders/CodeGenerator.h:58-100]().

**Sources:** [libs/filamat/src/shaders/CodeGenerator.cpp:45-391](), [libs/filamat/src/shaders/CodeGenerator.h:58-250]()

## Material Variants

Filament generates multiple shader variants per material to optimize for different rendering scenarios. Each variant is identified by a `Variant` bitfield that encodes which optional features are enabled. This avoids shader branching overhead by compiling separate shaders for each feature combination.

| Variant Flag | Purpose | When Enabled |
|--------------|---------|--------------|
| `DIRECTIONAL_LIGHTING` | Directional light evaluation | Scene has directional lights |
| `DYNAMIC_LIGHTING` | Point/spot light evaluation | Scene has dynamic lights |
| `SHADOW_RECEIVER` | Shadow mapping | Object receives shadows |
| `SKINNING_OR_MORPHING` | Skeletal animation / morphing | Renderable uses skinning or morph targets |
| `FOG` | Fog calculations | Fog is enabled in view |
| `VSM` | Variance shadow maps | VSM shadow mode is active |
| `SSR` | Screen-space reflections | SSR is enabled and material supports it |
| `STEREO` | Stereo rendering | Stereoscopic rendering is active |

The `UserVariantFilterMask` allows materials to filter out unused variants during compilation, reducing package size. For example, an unlit material can filter out all lighting-related variants.

```mermaid
graph LR
    subgraph "Variant Generation Process"
        Material["Material Definition"]
        Filter["UserVariantFilterMask<br/>(optional filtering)"]
        VariantList["Generate all valid<br/>variant combinations"]
        
        Material --> Filter
        Filter --> VariantList
    end
    
    subgraph "Per-Variant Compilation"
        V0["Variant 0x00<br/>(base, no features)"]
        V1["Variant 0x01<br/>(+directional lighting)"]
        V2["Variant 0x03<br/>(+directional +dynamic)"]
        Vn["Variant 0x...<br/>(other combinations)"]
        
        VariantList --> V0
        VariantList --> V1
        VariantList --> V2
        VariantList --> Vn
    end
    
    subgraph "Shader Output"
        V0 --> VS0["vertex shader"]
        V0 --> FS0["fragment shader"]
        V1 --> VS1["vertex shader"]
        V1 --> FS1["fragment shader"]
        V2 --> VS2["vertex shader"]
        V2 --> FS2["fragment shader"]
        Vn --> VSn["vertex shader"]
        Vn --> FSn["fragment shader"]
    end
    
    VS0 --> Package["Material Package<br/>All variants for all APIs"]
    FS0 --> Package
    VS1 --> Package
    FS1 --> Package
    VS2 --> Package
    FS2 --> Package
    VSn --> Package
    FSn --> Package
```

**Sources:** [libs/filamat/src/shaders/ShaderGenerator.cpp:50-87](), [libs/filabridge/include/filament/MaterialEnums.h:242-254](), [private/filament/Variant.h]()

## Material Shading Models

Filament supports multiple physically-based shading models, selected via the `shading()` method. The shading model determines which material properties are available and how lighting is calculated:

| Shading Model | Description | Key Properties |
|---------------|-------------|----------------|
| `UNLIT` | No lighting calculations | `baseColor`, `emissive` |
| `LIT` | Standard PBR (default) | `baseColor`, `roughness`, `metallic`, `reflectance`, `normal` |
| `SUBSURFACE` | Subsurface scattering | LIT properties + `subsurfaceColor`, `thickness` |
| `CLOTH` | Fabric materials | LIT properties + `sheenColor`, `subsurfaceColor` |
| `SPECULAR_GLOSSINESS` | Legacy model | `specularColor`, `glossiness` (instead of metallic/roughness) |

Each shading model generates different shader code via the corresponding `surface_shading_model_*.fs` file. The `Shading` enum value is passed to `ShaderGenerator`, which includes the appropriate shading implementation [libs/filabridge/include/filament/MaterialEnums.h:45-51]().

**Sources:** [libs/filabridge/include/filament/MaterialEnums.h:36-42](), [libs/filamat/src/MaterialBuilder.cpp:244-247](), [docs/Materials.md.html:56-289]()

## Material Packages

The output of material compilation is a `Package` object containing a binary blob in the `.filamat` format. This package includes:

- **Material metadata**: Name, shading model, blending mode, culling mode, and other raster state [libs/filamat/src/eiff/MaterialBinaryChunk.h]()
- **Interface blocks**: `SamplerInterfaceBlock` (SIB) for samplers, `BufferInterfaceBlock` (UIB) for uniforms
- **Shader binaries**: Compiled shaders for all variants and all target APIs (SPIR-V, MSL, WGSL, GLSL)
- **Shader dictionaries**: Compressed and deduplicated shader code [libs/filamat/src/eiff/BlobDictionary.h]()
- **Feature requirements**: Required vertex attributes, feature level, capabilities

The package format uses a chunked container structure (EIFF format) that allows efficient loading and querying without deserializing the entire blob [libs/filamat/src/eiff/ChunkContainer.h]().

```mermaid
graph TB
    subgraph "Material Package Structure (.filamat)"
        Header["Package Header<br/>(version, type)"]
        
        BinaryChunk["MaterialBinaryChunk<br/>(metadata, raster state)"]
        
        UIBChunk["MaterialInterfaceBlockChunk<br/>(UIB definition)"]
        SIBChunk["SamplerInterfaceBlock<br/>(SIB definition)"]
        
        DictText["DictionaryTextChunk<br/>(GLSL shaders, compressed)"]
        DictSpirv["DictionarySpirvChunk<br/>(SPIR-V shaders, compressed)"]
        
        MetalChunk["Metal shaders<br/>(MSL text)"]
        WgslChunk["WebGPU shaders<br/>(WGSL text)"]
    end
    
    Header --> BinaryChunk
    Header --> UIBChunk
    Header --> SIBChunk
    Header --> DictText
    Header --> DictSpirv
    Header --> MetalChunk
    Header --> WgslChunk
    
    subgraph "Runtime Loading"
        Package["Package::getData()"]
        Engine["Engine::createMaterial()"]
        FMaterial["FMaterial<br/>(internal material object)"]
    end
    
    BinaryChunk --> Package
    UIBChunk --> Package
    SIBChunk --> Package
    DictText --> Package
    DictSpirv --> Package
    MetalChunk --> Package
    WgslChunk --> Package
    
    Package --> Engine
    Engine --> FMaterial
```

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:891-1100](), [libs/filamat/src/eiff/ChunkContainer.h](), [libs/filamat/src/eiff/MaterialBinaryChunk.h]()

## Target APIs and Feature Levels

Materials are compiled for multiple target APIs and feature levels. The `targetApi()` method specifies which graphics APIs to support, and `platform()` selects mobile vs desktop shader models [libs/filamat/src/MaterialBuilder.cpp:122-130](). The `featureLevel()` method sets the minimum feature level, which determines available shader features:

| Feature Level | Description | Shader Version |
|---------------|-------------|----------------|
| `FEATURE_LEVEL_0` | OpenGL ES 2.0 | ESSL 100 |
| `FEATURE_LEVEL_1` | OpenGL ES 3.0 | ESSL 300 / GLSL 410 |
| `FEATURE_LEVEL_2` | OpenGL ES 3.1+ / Vulkan | ESSL 310 / GLSL 450 |

The `CodeGenerator` generates different GLSL based on these settings [libs/filamat/src/shaders/CodeGenerator.cpp:45-120](). Higher feature levels enable features like uniform buffer objects, instancing, and more texture formats.

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:116-201](), [libs/filamat/src/shaders/CodeGenerator.cpp:45-120]()

## Material Parameters and Uniforms

Material parameters declared via `parameter()` become uniforms or samplers in the generated shaders. They are collected into the `MaterialParams` uniform buffer and sampler block:

```mermaid
graph TB
    subgraph "Parameter Declaration"
        ParamUniform["parameter(name, UniformType)<br/>e.g., float, vec3, mat4"]
        ParamSampler["parameter(name, SamplerType)<br/>e.g., sampler2D, samplerCube"]
        ParamArray["parameter(name, size, UniformType)<br/>Uniform arrays"]
        ParamSubpass["subpass(name, SubpassType)<br/>Input attachments"]
        ParamBuffer["buffer(BufferInterfaceBlock)<br/>SSBOs"]
    end
    
    subgraph "Interface Block Generation"
        UIBBuilder["BufferInterfaceBlock::Builder<br/>ibb.add(...)"]
        SIBBuilder["SamplerInterfaceBlock::Builder<br/>sbb.add(...)"]
        
        ParamUniform --> UIBBuilder
        ParamArray --> UIBBuilder
        ParamSampler --> SIBBuilder
        
        UIBBuilder --> UIB["BufferInterfaceBlock<br/>name: 'MaterialParams'"]
        SIBBuilder --> SIB["SamplerInterfaceBlock<br/>name: 'MaterialParams'"]
    end
    
    subgraph "Shader Code Generation"
        UIB --> UniformBlock["layout(binding=0) uniform MaterialParams {<br/>  float paramName;<br/>  vec3 paramArray[N];<br/>} materialParams;"]
        
        SIB --> SamplerDecls["layout(binding=1) uniform sampler2D samplerName;<br/>layout(binding=2) uniform samplerCube cubeMap;"]
    end
    
    ParamSubpass --> SubpassInfo["SubpassInfo<br/>(input_attachment)"]
    ParamBuffer --> SSBOList["BufferContainer<br/>(user SSBOs)"]
```

In the generated shader code, parameters are accessible via the `materialParams` uniform block or directly by name for samplers. The `CodeGenerator::generateUniforms()` and `generateCommonSamplers()` methods handle code generation for these interface blocks [libs/filamat/src/shaders/CodeGenerator.cpp:615-786]().

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:283-385](), [libs/filamat/src/MaterialBuilder.cpp:638-711](), [libs/filamat/src/shaders/CodeGenerator.cpp:615-786]()

## Build Process

The material build process is initiated by calling `MaterialBuilder::build()`, which performs semantic analysis, generates shaders for all variants and targets, compiles them through the shader processing pipeline, and packages everything into a binary blob:

1. **Preparation**: Call `prepare()` to construct permutations and validate configuration [libs/filamat/src/MaterialBuilder.cpp:117-120]().
2. **Semantic Analysis**: Parse and validate user shader code using GLSLTools.
3. **Shader Generation**: For each target API, shader model, and variant, generate GLSL via `ShaderGenerator` [libs/filamat/src/shaders/ShaderGenerator.cpp:45-150]().
4. **Optimization**: Run shaders through GLSLPostProcessor (glslang → SPIRV-Tools → SPIRV-Cross).
5. **Packaging**: Compress and pack all shaders and metadata into a `Package` [libs/filamat/src/MaterialBuilder.cpp:891-1100]().

The build process uses a job system for parallel compilation of variants [libs/filamat/src/MaterialBuilder.cpp:59-62](). Each variant compilation is an independent job that can run concurrently.

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:638-839](), [libs/filamat/src/MaterialBuilder.cpp:891-1100]()

---

# Page: Material Definition and MaterialBuilder

# Material Definition and MaterialBuilder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filamat-android/src/main/cpp/MaterialBuilder.cpp
- android/filamat-android/src/main/java/com/google/android/filament/filamat/MaterialBuilder.java
- docs/Filament.html
- docs/Filament.md.html
- docs/Materials.html
- docs/Materials.md.html
- docs_src/src_markdeep/Materials.md.html
- docs_src/src_mdbook/src/images/materials/dispersion.png
- libs/filabridge/include/filament/MaterialEnums.h
- libs/filabridge/include/private/filament/UibStructs.h
- libs/filamat/include/filamat/Enums.h
- libs/filamat/include/filamat/MaterialBuilder.h
- libs/filamat/src/Enums.cpp
- libs/filamat/src/MaterialBuilder.cpp
- libs/filamat/src/shaders/CodeGenerator.cpp
- libs/filamat/src/shaders/CodeGenerator.h
- libs/filamat/src/shaders/MaterialInfo.h
- libs/filamat/src/shaders/ShaderGenerator.cpp
- libs/filamat/src/shaders/ShaderGenerator.h
- libs/filamat/src/shaders/UibGenerator.cpp
- libs/filamat/tests/test_filamat.cpp
- libs/filament-matp/CMakeLists.txt
- libs/filament-matp/include/filament-matp/Config.h
- libs/filament-matp/include/filament-matp/MaterialParser.h
- libs/filament-matp/src/DirIncluder.cpp
- libs/filament-matp/src/JsonishLexeme.h
- libs/filament-matp/src/JsonishLexer.cpp
- libs/filament-matp/src/JsonishLexer.h
- libs/filament-matp/src/JsonishParser.cpp
- libs/filament-matp/src/JsonishParser.h
- libs/filament-matp/src/Lexeme.h
- libs/filament-matp/src/MaterialLexer.cpp
- libs/filament-matp/src/MaterialParser.cpp
- libs/filament-matp/src/ParametersProcessor.cpp
- libs/filament-matp/src/ParametersProcessor.h
- libs/filament-matp/tests/TestMaterialParser.h
- libs/filament-matp/tests/test_compute_material.cpp
- libs/filament-matp/tests/test_includer.cpp
- libs/filament-matp/tests/test_matp.cpp
- libs/utils/include/utils/Status.h
- libs/utils/src/Status.cpp
- libs/utils/test/test_Status.cpp
- shaders/CMakeLists.txt
- shaders/src/common_getters.glsl
- shaders/src/post_process_main.fs
- shaders/src/surface_depth_main.fs
- shaders/src/surface_getters.vs
- shaders/src/surface_instancing.glsl
- tools/matc/CMakeLists.txt
- tools/matc/src/matc/CommandlineConfig.cpp
- tools/matc/src/matc/MaterialCompiler.cpp
- tools/matc/src/matc/MaterialCompiler.h

</details>



## Purpose and Scope

This document explains how to define materials in Filament using the `MaterialBuilder` API. It covers material properties, parameters, shading models, render state configuration, and the `.mat` text file format used by the `matc` compiler. The `MaterialBuilder` is the central interface for converting high-level material definitions into the binary `.filamat` format required by the Filament engine at runtime.

**Sources:** [libs/filamat/include/filamat/MaterialBuilder.h:1-684](), [docs/Materials.md.html:1-300]()

---

## MaterialBuilder Overview

The `MaterialBuilder` class provides a fluent API for defining materials programmatically. It abstracts the complexities of shader generation, optimization, and packaging for multiple graphics backends (OpenGL, Vulkan, Metal, WebGPU).

**MaterialBuilder API Flow**

```mermaid
graph LR
    subgraph "Definition Methods"
        Init["MaterialBuilder::init()"]
        Create["new MaterialBuilder()"]
        Config["Configuration Methods"]
        Build["build(JobSystem)"]
    end
    
    subgraph "Configuration"
        Name["name(const char*)"]
        Domain["materialDomain()"]
        Shading["shading()"]
        Material["material(code, line)"]
        Vertex["materialVertex(code, line)"]
        Params["parameter()"]
        Consts["constant()"]
        Buffers["buffer()"]
        Props["require()"]
        State["blending(), culling()<br/>depthWrite(), etc."]
    end
    
    subgraph "Output"
        Package["Package<br/>.filamat binary"]
    end
    
    Init --> Create
    Create --> Config
    Config --> Name
    Config --> Domain
    Config --> Shading
    Config --> Material
    Config --> Vertex
    Config --> Params
    Config --> Consts
    Config --> Buffers
    Config --> Props
    Config --> State
    Config --> Build
    Build --> Package
```

**Sources:** [libs/filamat/include/filamat/MaterialBuilder.h:184-213](), [libs/filamat/src/MaterialBuilder.cpp:203-210]()

---

## MaterialBuilder Class Structure

The `MaterialBuilder` inherits from `MaterialBuilderBase`, which handles global state and platform-level configuration such as target APIs and shader models.

**Core Class Hierarchy**

```mermaid
classDiagram
    class MaterialBuilderBase {
        <<base>>
        +Platform mPlatform
        +TargetApi mTargetApi
        +Optimization mOptimization
        +init() static
        +shutdown() static
        +prepare(vulkanSemantics, featureLevel)
    }
    
    class MaterialBuilder {
        +CString mMaterialName
        +Shading mShading
        +MaterialDomain mMaterialDomain
        +CString mMaterialFragmentCode
        +CString mMaterialVertexCode
        +PropertyList mProperties[30]
        +ParameterList mParameters
        +ConstantList mConstants
        +VariableList mVariables[5]
        +AttributeBitset mRequiredAttributes
        +name(name) MaterialBuilder&
        +shading(shading) MaterialBuilder&
        +material(code, line) MaterialBuilder&
        +materialVertex(code, line) MaterialBuilder&
        +parameter(...) MaterialBuilder&
        +constant(...) MaterialBuilder&
        +require(attribute) MaterialBuilder&
        +blending(mode) MaterialBuilder&
        +build(jobSystem) Package
    }
    
    class Package {
        +uint8_t* mData
        +size_t mSize
        +bool mValid
        +getData() void*
        +getSize() size_t
        +isValid() bool
    }
    
    MaterialBuilderBase <|-- MaterialBuilder
    MaterialBuilder --> Package : build()
```

**Sources:** [libs/filamat/include/filamat/MaterialBuilder.h:63-227](), [libs/filamat/src/MaterialBuilder.cpp:109-160]()

### Initialization and Lifecycle

The `MaterialBuilder` requires a static initialization to set up internal shader compilation resources (like glslang).

```cpp
MaterialBuilder::init();           // Initialize (increments atomic materialBuilderClients)

MaterialBuilder builder;            
builder.name("MyMaterial")         
       .shading(Shading::LIT)
       .material("void material(...) { ... }")
       .build(jobSystem);          

MaterialBuilder::shutdown();        // Decrements atomic; cleans up on zero
```

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:109-115](), [libs/filamat/include/filamat/MaterialBuilder.h:126-138]()

---

## Material Domains

Materials are categorized into domains which dictate the shader entry points and available inputs.

| Domain | Enum | Purpose | Shader Function |
| :--- | :--- | :--- | :--- |
| **SURFACE** | `MaterialDomain::SURFACE` | Shaders for 3D renderables | `material(inout MaterialInputs)` |
| **POST_PROCESS** | `MaterialDomain::POST_PROCESS` | Screen-space effects | `postProcess(inout PostProcessInputs)` |
| **COMPUTE** | `MaterialDomain::COMPUTE` | GPU compute tasks | `computeMain()` |

**Sources:** [libs/filabridge/include/filament/MaterialEnums.h:172-176](), [libs/filamat/src/MaterialBuilder.cpp:402-412]()

---

## Shading Models

The `Shading` enum determines the lighting equations applied to the surface.

| Shading Model | Description | Key Properties |
| :--- | :--- | :--- |
| `LIT` | Standard PBR model | `baseColor`, `roughness`, `metallic`, `reflectance` |
| `UNLIT` | No lighting; emissive only | `baseColor`, `emissive` |
| `SUBSURFACE` | Scattering for skin/wax | `thickness`, `subsurfaceColor` |
| `CLOTH` | Microfiber/sheen model | `sheenColor`, `sheenRoughness` |
| `SPECULAR_GLOSSINESS` | Legacy workflow | `specularColor`, `glossiness` |

**Sources:** [libs/filabridge/include/filament/MaterialEnums.h:45-51](), [docs/Materials.md.html:56-103]()

---

## Material Parameters and Constants

Filament supports several ways to pass data from the CPU to the GPU.

### Uniforms and Samplers
Uniforms are grouped into a `MaterialParams` block. Samplers are handled via the `SamplerInterfaceBlock`.

```cpp
builder.parameter("baseColor", UniformType::FLOAT4)
       .parameter("albedo", SamplerType::SAMPLER_2D);
```

### Specialization Constants
`constant()` defines values that are "baked" into the shader during compilation. This allows the driver to prune branches and optimize registers.

```cpp
builder.constant("isAnimated", ConstantType::BOOL, false);
```

**Sources:** [libs/filamat/include/filamat/MaterialBuilder.h:314-356](), [libs/filamat/src/MaterialBuilder.cpp:310-349]()

---

## Material Properties

Properties are the outputs of the user's `material()` function. The `MaterialBuilder` uses static code analysis (`GLSLTools`) to detect which properties are assigned to optimize the generated shader.

| Property | Type | Affected Shading Models |
| :--- | :--- | :--- |
| `baseColor` | `float4` | All |
| `roughness` | `float` | LIT, CLOTH, SUBSURFACE |
| `metallic` | `float` | LIT |
| `reflectance` | `float` | LIT |
| `normal` | `float3` | LIT, CLOTH, SUBSURFACE |
| `clearCoat` | `float` | LIT |
| `sheenColor` | `float3` | CLOTH |

**Sources:** [libs/filabridge/include/filament/MaterialEnums.h:206-241](), [libs/filamat/src/MaterialBuilder.cpp:89-106](), [docs/Materials.md.html:109-129]()

---

## Code Generation and Internal Flow

When `build()` is called, `MaterialBuilder` performs several steps to produce the final `Package`.

### Data Flow Diagram

```mermaid
graph TD
    Input["MaterialBuilder API Config"] --> Prep["MaterialBuilderBase::prepare"]
    Prep --> SCA["Static Code Analysis (GLSLTools)"]
    SCA --> Detect["Detect assigned properties"]
    Detect --> Gen["ShaderGenerator::generate"]
    Gen --> Uib["UibGenerator (Uniforms)"]
    Gen --> Sib["SibGenerator (Samplers)"]
    Gen --> Code["CodeGenerator (GLSL strings)"]
    Code --> Comp["Glslang / SPIRV-Tools"]
    Comp --> Pack["ChunkContainer (EIFF)"]
    Pack --> Result["Package (.filamat)"]
```

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:117-160](), [libs/filamat/src/shaders/ShaderGenerator.cpp:50-100](), [libs/filamat/src/shaders/CodeGenerator.cpp:45-119]()

### Shader Model and API Permutations
`MaterialBuilderBase::prepare` determines which permutations to build based on the requested `TargetApi` and `Platform`.

```cpp
// Example: Building for Vulkan on Mobile
mCodeGenPermutations.push_back({
    ShaderModel::MOBILE,
    TargetApi::VULKAN,
    TargetLanguage::SPIRV,
    effectiveFeatureLevel,
});
```

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:152-190](), [libs/filamat/include/filamat/MaterialBuilder.h:154-160]()

---

## .mat File Format and matc

The `matc` tool parses a text format that maps directly to the `MaterialBuilder` API.

### Input Format Example
```javascript
material {
    name : "My Lit Material",
    shadingModel : lit,
    parameters : [
        { type : float4, name : baseColor },
        { type : sampler2d, name : albedo }
    ],
    requires : [ uv0, tangents ]
}

fragment {
    void material(inout MaterialInputs material) {
        prepareMaterial(material);
        material.baseColor = materialParams.baseColor * texture(materialParams_albedo, getUV0());
    }
}
```

### matc Logic
The `matc::MaterialCompiler` uses `MaterialParser` to ingest the `.mat` file and translate it into `MaterialBuilder` calls.

**Sources:** [tools/matc/src/matc/MaterialCompiler.cpp:92-128](), [libs/filament-matp/src/MaterialParser.cpp:1-100]()

---

## Key Implementation Classes

| Class | File | Role |
| :--- | :--- | :--- |
| `MaterialBuilder` | `MaterialBuilder.h` | Main entry point for programmatic definition. |
| `ShaderGenerator` | `ShaderGenerator.cpp` | Orchestrates the generation of VS/FS/CS source code. |
| `CodeGenerator` | `CodeGenerator.cpp` | Generates GLSL snippets, headers, and defines. |
| `MaterialInfo` | `MaterialInfo.h` | Internal struct passed to generators containing all metadata. |
| `GLSLTools` | `GLSLTools.cpp` | Performs AST analysis to find property assignments. |

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:17-41](), [libs/filamat/src/shaders/ShaderGenerator.cpp:17-30](), [libs/filamat/src/shaders/CodeGenerator.cpp:17-25]()

---

# Page: Shader Compilation Pipeline

# Shader Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filamat-android/src/main/cpp/MaterialBuilder.cpp
- android/filamat-android/src/main/java/com/google/android/filament/filamat/MaterialBuilder.java
- docs/Filament.html
- docs/Filament.md.html
- docs/Materials.html
- docs/Materials.md.html
- libs/filabridge/include/filament/MaterialEnums.h
- libs/filamat/CMakeLists.txt
- libs/filamat/include/filamat/MaterialBuilder.h
- libs/filamat/include/filamat/Package.h
- libs/filamat/src/Enums.cpp
- libs/filamat/src/GLSLPostProcessor.cpp
- libs/filamat/src/GLSLPostProcessor.h
- libs/filamat/src/MaterialBuilder.cpp
- libs/filamat/src/eiff/BlobDictionary.cpp
- libs/filamat/src/eiff/BlobDictionary.h
- libs/filamat/src/eiff/Chunk.cpp
- libs/filamat/src/eiff/Chunk.h
- libs/filamat/src/eiff/ChunkContainer.cpp
- libs/filamat/src/eiff/ChunkContainer.h
- libs/filamat/src/eiff/DictionarySpirvChunk.cpp
- libs/filamat/src/eiff/DictionarySpirvChunk.h
- libs/filamat/src/eiff/DictionaryTextChunk.cpp
- libs/filamat/src/eiff/DictionaryTextChunk.h
- libs/filamat/src/eiff/Flattener.h
- libs/filamat/src/eiff/LineDictionary.cpp
- libs/filamat/src/eiff/LineDictionary.h
- libs/filamat/src/eiff/MaterialTextChunk.cpp
- libs/filamat/src/eiff/MaterialTextChunk.h
- libs/filamat/src/sca/ASTHelpers.cpp
- libs/filamat/src/sca/ASTHelpers.h
- libs/filamat/src/sca/GLSLTools.cpp
- libs/filamat/src/sca/GLSLTools.h
- libs/filamat/src/shaders/CodeGenerator.cpp
- libs/filamat/src/shaders/CodeGenerator.h
- libs/filamat/src/shaders/MaterialInfo.h
- libs/filamat/src/shaders/ShaderGenerator.cpp
- libs/filamat/src/shaders/ShaderGenerator.h
- libs/filamat/tests/test_filamat.cpp
- libs/filamat/tests/test_line_dictionary.cpp
- shaders/CMakeLists.txt
- shaders/src/post_process_main.fs
- third_party/meshoptimizer/tnt/CMakeLists.txt
- third_party/spirv-cross/spirv_common.hpp
- third_party/spirv-cross/tnt/0001-convert-floats-to-their-smallest-string-representati.patch
- third_party/spirv-cross/tnt/CMakeLists.txt
- third_party/spirv-cross/tnt/README.md
- third_party/spirv-cross/tnt/update_spirv-cross.sh
- third_party/spirv-tools/CMakeLists.txt
- third_party/spirv-tools/source/CMakeLists.txt
- third_party/spirv-tools/tnt/README.md
- third_party/spirv-tools/tnt/filament_changes.py
- third_party/spirv-tools/tnt/update_spirv-tools.sh

</details>



This document describes Filament's shader compilation pipeline, which transforms material definitions into optimized, platform-specific shader code. The pipeline takes high-level material descriptions and generates shader variants for multiple graphics APIs (OpenGL, Vulkan, Metal, WebGPU) and shader models (mobile/desktop).

For information about defining materials using the Material Definition Language, see [Material Definition and MaterialBuilder](#4.1). For details on how materials are loaded and used at runtime, see [Runtime Material Management](#4.3).

## Overview

The shader compilation pipeline transforms material code through several stages:

1.  **Material Definition** - Input via `.mat` files or `MaterialBuilder` API.
2.  **Code Generation** - Assembly of GLSL shader source with proper declarations and includes via `ShaderGenerator` [libs/filamat/src/shaders/ShaderGenerator.cpp:17-18]() and `CodeGenerator` [libs/filamat/src/shaders/CodeGenerator.cpp:17-18]().
3.  **GLSL Compilation** - Parsing and conversion to SPIR-V via GLSLang [libs/filamat/src/GLSLPostProcessor.cpp:19-19]().
4.  **Optimization** - SPIR-V optimization via SPIRV-Tools [libs/filamat/src/GLSLPostProcessor.cpp:20-20]().
5.  **Cross-Compilation** - Transpilation to target languages (MSL, WGSL, optimized GLSL) via SPIRV-Cross [libs/filamat/src/GLSLPostProcessor.cpp:22-23]().
6.  **Compression** - SPIR-V compression via `smol-v` [libs/filamat/CMakeLists.txt:89-89]().
7.  **Packaging** - Binary serialization into `.filamat` material packages using the EIFF (Extensible Interchange File Format) system [libs/filamat/src/MaterialBuilder.cpp:32-42]().

### High-Level Compilation Flow
The following diagram illustrates the transformation from input material code to the final binary package.

Title: Shader Transformation Pipeline
```mermaid
graph TB
    subgraph "Input"
        MatFile[".mat Files"]
        MatBuilder["MaterialBuilder API"]
    end
    
    subgraph "Preparation"
        Prepare["MaterialBuilderBase::prepare()"]
        Permutations["Code Generation Permutations"]
    end
    
    subgraph "Shader Generation"
        ShaderGen["ShaderGenerator"]
        CodeGen["CodeGenerator"]
        GLSL["Raw GLSL Code"]
    end
    
    subgraph "GLSL Processing"
        GLSLPost["GLSLPostProcessor"]
        GLSLang["GLSLang Compiler"]
        SPIRV["SPIR-V Binary"]
    end
    
    subgraph "Optimization & Cross-Compilation"
        SPIRVTools["SPIRV-Tools Optimizer"]
        SPIRVCross["SPIRV-Cross Transpiler"]
        SmolV["smol-v Compressor"]
    end
    
    subgraph "Output"
        MSL["Metal Shading Language"]
        WGSL["WebGPU Shading Language"]
        OptGLSL["Optimized GLSL"]
        CompSPIRV["Compressed SPIR-V"]
        Package[".filamat Package"]
    end
    
    MatFile --> Prepare
    MatBuilder --> Prepare
    Prepare --> Permutations
    Permutations --> ShaderGen
    ShaderGen --> CodeGen
    CodeGen --> GLSL
    GLSL --> GLSLPost
    GLSLPost --> GLSLang
    GLSLang --> SPIRV
    SPIRV --> SPIRVTools
    SPIRVTools --> SPIRVCross
    SPIRVCross --> SmolV
    SmolV --> MSL
    SmolV --> WGSL
    SmolV --> OptGLSL
    SmolV --> CompSPIRV
    MSL --> Package
    WGSL --> Package
    OptGLSL --> Package
    CompSPIRV --> Package
```
Sources: [libs/filamat/src/MaterialBuilder.cpp:116-201](), [libs/filamat/src/GLSLPostProcessor.cpp:65-80]()

## Code Generation Permutations

Before shader generation begins, `MaterialBuilder` determines all required code generation permutations based on the target platform, APIs, shader models, and feature levels. Each permutation represents a unique combination of compilation parameters.

### Permutation Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `shaderModel` | `ShaderModel` | `MOBILE` or `DESKTOP` - determines GLSL version and features [libs/filamat/include/filamat/MaterialBuilder.h:144-144]() |
| `targetApi` | `TargetApi` | `OPENGL`, `VULKAN`, `METAL`, or `WEBGPU` [libs/filamat/include/filamat/MaterialBuilder.h:81-91]() |
| `targetLanguage` | `TargetLanguage` | `GLSL` or `SPIRV` - intermediate representation [libs/filamat/include/filamat/MaterialBuilder.h:108-111]() |
| `featureLevel` | `FeatureLevel` | `FEATURE_LEVEL_0`, `1`, or `2` - hardware capability level [libs/filamat/src/MaterialBuilder.cpp:148-150]() |

The `prepare()` method in `MaterialBuilderBase` builds the list of permutations stored in `mCodeGenPermutations` [libs/filamat/src/MaterialBuilder.cpp:116-160]().

Title: Permutation Decision Logic
```mermaid
graph TB
    Platform["Platform Selection<br/>(MOBILE/DESKTOP/ALL)"]
    TargetAPI["Target API Selection<br/>(OPENGL/VULKAN/METAL/WEBGPU)"]
    OptLevel["Optimization Level"]
    FeatureLevel["Feature Level"]
    
    Platform --> ShaderModels["Shader Model Selection"]
    ShaderModels --> Mobile["ShaderModel::MOBILE"]
    ShaderModels --> Desktop["ShaderModel::DESKTOP"]
    
    Mobile --> Permutations["Code Gen Permutations"]
    Desktop --> Permutations
    TargetAPI --> Permutations
    OptLevel --> TargetLang["Target Language"]
    TargetLang --> Permutations
    FeatureLevel --> Permutations
    
    Permutations --> OpenGL["OpenGL Permutation:<br/>- GLSL or SPIRV<br/>- FL0 variant for ESSL1"]
    Permutations --> Vulkan["Vulkan Permutation:<br/>- SPIRV only"]
    Permutations --> Metal["Metal Permutation:<br/>- SPIRV only"]
    Permutations --> WebGPU["WebGPU Permutation:<br/>- SPIRV only"]
```
Sources: [libs/filamat/src/MaterialBuilder.cpp:116-201](), [libs/filamat/include/filamat/MaterialBuilder.h:154-160]()

## Material Builder Entry Point

The `MaterialBuilder` class provides the public API for creating materials. Applications configure the builder, then call `build()` to generate the material package.

### Build Process Orchestration
The `build()` method orchestrates the entire compilation pipeline by initializing the `JobSystem` for parallel compilation of variants [libs/filamat/src/MaterialBuilder.cpp:59-60]().

Title: MaterialBuilder::build Implementation Flow
```mermaid
graph TB
    Build["MaterialBuilder::build()"]
    
    Build --> Init["Initialize JobSystem"]
    Init --> PrepToBuild["prepareToBuild()<br/>- Build SIB/UIB<br/>- Set material properties"]
    
    PrepToBuild --> SemanticAnalysis["Semantic Analysis<br/>- findAllProperties()<br/>- runSemanticAnalysis()"]
    
    SemanticAnalysis --> Variants["Generate Variants<br/>- filterVariants()<br/>- Apply variant filter mask"]
    
    Variants --> GenShaders["generateShaders()<br/>- Parallel job per variant<br/>- Per permutation"]
    
    GenShaders --> JobVertex["Vertex Shader Jobs"]
    GenShaders --> JobFragment["Fragment Shader Jobs"]
    GenShaders --> JobCompute["Compute Shader Jobs"]
    
    JobVertex --> PostProc["GLSLPostProcessor::process()"]
    JobFragment --> PostProc
    JobCompute --> PostProc
    
    PostProc --> Package["Package Assembly<br/>- ChunkContainer<br/>- TextEntry/BinaryEntry"]
```
Sources: [libs/filamat/src/MaterialBuilder.cpp:1229-1423](), [libs/filamat/src/MaterialBuilder.cpp:891-1050]()

## Shader Generation Stage

Shader generation is handled by `ShaderGenerator` and `CodeGenerator`. `ShaderGenerator` provides high-level orchestration, while `CodeGenerator` handles low-level GLSL emission [libs/filamat/src/shaders/ShaderGenerator.h:17-18]().

### ShaderGenerator
`ShaderGenerator` assembles the final shader string by calling specific `CodeGenerator` methods in sequence. It handles both surface and post-process materials [libs/filamat/src/shaders/ShaderGenerator.cpp:344-680]().

**Key Methods:**
*   `createSurfaceVertexProgram()`: Generates vertex shaders for renderables [libs/filamat/src/shaders/ShaderGenerator.h:48-48]().
*   `createSurfaceFragmentProgram()`: Generates fragment shaders for renderables [libs/filamat/src/shaders/ShaderGenerator.h:55-55]().
*   `createSurfaceComputeProgram()`: Generates compute shaders [libs/filamat/src/shaders/ShaderGenerator.h:64-64]().

### CodeGenerator
`CodeGenerator` emits GLSL code tailored to the target `ShaderModel` and `TargetApi`.

| Function | Description |
|----------|-------------|
| `generateCommonProlog` | Emits `#version`, extensions, and environment defines [libs/filamat/src/shaders/CodeGenerator.cpp:45-183](). |
| `generateSeparator` | Adds newlines for readability [libs/filamat/src/shaders/CodeGenerator.cpp:40-43](). |
| `generateDefine` | Emits `#define` directives [libs/filamat/src/shaders/ShaderGenerator.cpp:56-61](). |

Sources: [libs/filamat/src/shaders/ShaderGenerator.cpp:344-680](), [libs/filamat/src/shaders/CodeGenerator.cpp:45-391]()

## Variant-Specific Defines

Before generating shader code, the system emits preprocessor defines that enable/disable features based on the `filament::Variant` [libs/filamat/src/shaders/ShaderGenerator.cpp:50-52]().

Title: Variant Bitmask to GLSL Defines
```mermaid
graph TB
    Variant["Variant Bitmask"]
    
    Variant --> DirLight["VARIANT_HAS_DIRECTIONAL_LIGHTING"]
    Variant --> DynLight["VARIANT_HAS_DYNAMIC_LIGHTING"]
    Variant --> Shadow["VARIANT_HAS_SHADOWING"]
    Variant --> VSM["VARIANT_HAS_VSM"]
    Variant --> Stereo["VARIANT_HAS_STEREO"]
    Variant --> Skinning["VARIANT_HAS_SKINNING_OR_MORPHING"]
    Variant --> Fog["VARIANT_HAS_FOG"]
    Variant --> SSR["VARIANT_HAS_SSR"]
    Variant --> Depth["VARIANT_DEPTH"]
    
    DirLight --> Shader["Shader Code"]
    DynLight --> Shader
    Shadow --> Shader
    VSM --> Shader
    Stereo --> Shader
    Skinning --> Shader
    Fog --> Shader
    SSR --> Shader
    Depth --> Shader
```
Sources: [libs/filamat/src/shaders/ShaderGenerator.cpp:50-85](), [libs/filabridge/include/filament/MaterialEnums.h:211-220]()

## GLSL Post-Processing

The `GLSLPostProcessor` class is responsible for the heavy lifting of compilation and transpilation [libs/filamat/src/GLSLPostProcessor.h:17-18]().

### GLSLPostProcessor Workflow
The `process()` function takes raw GLSL and produces the final representation for the backend.

Title: GLSLPostProcessor::process Logic
```mermaid
graph TB
    RawGLSL["Raw GLSL Shader"]
    
    RawGLSL --> Optimize{"Optimization<br/>Enabled?"}
    
    Optimize -->|NONE| DirectGLSL["Direct GLSL Output"]
    Optimize -->|PREPROCESSOR+| GLSLang["GLSLang Compilation"]
    
    GLSLang --> SPIRV["SPIR-V Binary"]
    
    SPIRV --> Optimize2{"Optimization<br/>Level"}
    
    Optimize2 -->|SIZE| OptSize["spirv-opt<br/>Size Optimization"]
    Optimize2 -->|PERFORMANCE| OptPerf["spirv-opt<br/>Performance Optimization"]
    
    OptSize --> OptSPIRV["Optimized SPIR-V"]
    OptPerf --> OptSPIRV
    
    OptSPIRV --> CrossCompile{"Target<br/>API"}
    
    CrossCompile -->|OPENGL| ToGLSL["SPIRV-Cross to GLSL"]
    CrossCompile -->|METAL| ToMSL["SPIRV-Cross to MSL"]
    CrossCompile -->|WEBGPU| ToWGSL["libtint to WGSL"]
    CrossCompile -->|VULKAN| Compress["smol-v Compression"]
```
Sources: [libs/filamat/src/GLSLPostProcessor.cpp:65-150](), [libs/filamat/src/MaterialBuilder.cpp:1000-1045]()

### Optimization Levels
Filament supports several optimization levels via `MaterialBuilder::Optimization` [libs/filamat/include/filamat/MaterialBuilder.h:113-118]():
*   `NONE`: No optimization, raw GLSL is passed through.
*   `PREPROCESSOR`: Only the GLSL preprocessor is run.
*   `SIZE`: SPIRV-Tools is used to optimize for binary size.
*   `PERFORMANCE`: SPIRV-Tools is used to optimize for runtime performance.

## Packaging (EIFF Format)

The final output is a `.filamat` package, which uses the **EIFF (Extensible Interchange File Format)**. This format organizes data into "chunks" identified by a 4-character tag [libs/filamat/src/MaterialBuilder.cpp:32-42]().

### Key Chunk Types
*   `MaterialBinaryChunk`: Stores material metadata and global settings [libs/filamat/src/eiff/MaterialBinaryChunk.h]().
*   `DictionaryTextChunk`: Stores deduplicated GLSL/MSL source code strings [libs/filamat/src/eiff/DictionaryTextChunk.h]().
*   `DictionarySpirvChunk`: Stores deduplicated SPIR-V binary modules [libs/filamat/src/eiff/DictionarySpirvChunk.h]().
*   `MaterialInterfaceBlockChunk`: Stores UBO and Sampler definitions [libs/filamat/src/eiff/MaterialInterfaceBlockChunk.h]().

Title: EIFF Package Structure
```mermaid
graph TB
    Package[".filamat File"]
    Package --> Container["ChunkContainer"]
    Container --> Meta["MaterialBinaryChunk<br/>(Name, Shading Model, etc.)"]
    Container --> UIB["MaterialInterfaceBlockChunk<br/>(UibGenerator / SibGenerator)"]
    Container --> Dict["DictionaryTextChunk<br/>(Deduplicated Strings)"]
    Container --> Shaders["ShaderEntry Chunks<br/>(Stage, Variant, Offset)"]
```
Sources: [libs/filamat/src/MaterialBuilder.cpp:1229-1423](), [libs/filamat/src/eiff/ChunkContainer.cpp:34-40]()

## Static Code Analysis (SCA)

Filament uses `GLSLTools` to perform static analysis on the user-provided material code [libs/filamat/src/sca/GLSLTools.h:26-26]().

### Property Detection
The `findProperties()` function analyzes the AST of the material shader to detect which properties (e.g., `baseColor`, `roughness`) are actually assigned by the user [libs/filamat/tests/test_filamat.cpp:118-123](). This allows the generator to omit unused code paths in the final shader.

### Semantic Analysis
The system validates:
*   Presence of required functions (e.g., `material` or `materialVertex`) [libs/filamat/tests/test_filamat.cpp:109-112]().
*   Correct usage of `MaterialInputs` and `MaterialVertexInputs` structures [libs/filamat/tests/test_filamat.cpp:148-155]().

Sources: [libs/filamat/src/sca/GLSLTools.cpp:20-50](), [libs/filamat/tests/test_filamat.cpp:108-185]()

---

# Page: Runtime Material Management

# Runtime Material Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-android/src/main/cpp/Engine.cpp
- android/filament-android/src/main/cpp/Material.cpp
- android/filament-android/src/main/cpp/MaterialInstance.cpp
- android/filament-android/src/main/java/com/google/android/filament/Engine.java
- android/filament-android/src/main/java/com/google/android/filament/Material.java
- android/filament-android/src/main/java/com/google/android/filament/MaterialInstance.java
- filament/include/filament/Engine.h
- filament/include/filament/Material.h
- filament/include/filament/MaterialInstance.h
- filament/src/Engine.cpp
- filament/src/Material.cpp
- filament/src/MaterialDefinition.cpp
- filament/src/MaterialDefinition.h
- filament/src/MaterialInstance.cpp
- filament/src/MaterialParser.cpp
- filament/src/MaterialParser.h
- filament/src/details/Engine.cpp
- filament/src/details/Engine.h
- filament/src/details/Material.cpp
- filament/src/details/Material.h
- filament/src/details/MaterialInstance.cpp
- filament/src/details/MaterialInstance.h
- filament/src/ds/ColorPassDescriptorSet.cpp
- filament/src/ds/ColorPassDescriptorSet.h
- filament/src/ds/DescriptorSet.cpp
- filament/src/ds/DescriptorSet.h
- filament/src/ds/SsrPassDescriptorSet.cpp
- libs/filabridge/include/filament/MaterialChunkType.h
- libs/filabridge/include/private/filament/DescriptorSets.h
- libs/filabridge/include/private/filament/Variant.h
- libs/filabridge/src/DescriptorSets.cpp
- libs/filabridge/src/Variant.cpp
- libs/filaflat/include/filaflat/MaterialChunk.h
- libs/filaflat/src/MaterialChunk.cpp
- libs/filamat/src/shaders/SibGenerator.cpp
- libs/matdbg/README.md
- libs/matdbg/include/matdbg/DebugServer.h
- libs/matdbg/include/matdbg/JsonWriter.h
- libs/matdbg/include/matdbg/ShaderExtractor.h
- libs/matdbg/include/matdbg/ShaderInfo.h
- libs/matdbg/include/matdbg/ShaderReplacer.h
- libs/matdbg/src/ApiHandler.cpp
- libs/matdbg/src/ApiHandler.h
- libs/matdbg/src/CommonWriter.cpp
- libs/matdbg/src/CommonWriter.h
- libs/matdbg/src/DebugServer.cpp
- libs/matdbg/src/JsonWriter.cpp
- libs/matdbg/src/ShaderExtractor.cpp
- libs/matdbg/src/ShaderInfo.cpp
- libs/matdbg/src/ShaderReplacer.cpp
- libs/matdbg/src/SourceFormatter.cpp
- libs/matdbg/src/SourceFormatter.h
- libs/matdbg/src/TextWriter.cpp
- libs/matdbg/web/api.js
- libs/matdbg/web/app.js
- libs/matdbg/web/index.html
- shaders/src/surface_fog.fs
- shaders/src/surface_main.fs
- tools/matinfo/src/main.cpp

</details>



This page describes how materials are managed at runtime in the Filament engine. It covers the loading of `.filamat` packages, the `Material` and `MaterialInstance` class hierarchies, shader variant selection, specialization constants, and the `matdbg` debug server.

## Material Loading and Parsing

Materials are distributed as binary `.filamat` packages created by the `matc` tool. At runtime, these packages are processed by the `MaterialParser` and `filaflat` library to extract metadata and shader code.

### Material Loading Pipeline

```mermaid
flowchart LR
    Binary[".filamat Package"]
    Parser["MaterialParser"]
    CC["ChunkContainer"]
    MChunk["MaterialChunk"]
    Dict["BlobDictionary"]
    
    Binary --> CC
    CC --> Parser
    Parser --> MChunk
    Parser --> Dict
    
    subgraph "Extracted Data"
        Shaders["Shader Programs<br/>(GLSL/SPIR-V/MSL)"]
        UIB["Uniform Interface Block"]
        SIB["Sampler Interface Block"]
        Constants["Specialization Constants"]
    end
    
    MChunk --> Shaders
    Parser --> UIB
    Parser --> SIB
    Parser --> Constants
```

**Implementation Details**
- **MaterialParser**: The central class for decoding material packages. It identifies the preferred shader language based on the backend (e.g., SPIR-V for Vulkan, MSL for Metal) and extracts the corresponding chunks [filament/src/MaterialParser.cpp:155-188]().
- **ChunkContainer**: A utility from `filaflat` that iterates through the binary "chunks" (e.g., `MaterialGlsl`, `MaterialSpirv`, `MaterialUib`) [filament/src/MaterialParser.cpp:83-90]().
- **BlobDictionary**: Used to decompress and de-duplicate shader strings and SPIR-V blobs stored in the package [filament/src/MaterialParser.cpp:179-181]().

Sources: [filament/src/MaterialParser.h:51-156](), [filament/src/MaterialParser.cpp:82-236](), [libs/filaflat/include/filaflat/MaterialChunk.h]()

---

## Material and MaterialInstance

Filament uses a template-instance pattern for materials. `FMaterial` represents the shared template (shaders, layouts), while `FMaterialInstance` represents specific parameter values.

### Class Relationship

```mermaid
classDiagram
    class FEngine {
        +getMaterialId() uint32_t
        +getDefaultMaterial() FMaterial*
    }
    class FMaterial {
        -MaterialDefinition mDefinition
        -uint32_t mMaterialId
        -bool mUseUboBatching
        +createInstance(name) FMaterialInstance*
        +getDefaultInstance() FMaterialInstance*
    }
    class FMaterialInstance {
        -FMaterial* mMaterial
        -UniformBuffer mUniforms
        -DescriptorSet mDescriptorSet
        -Handle~HwBufferObject~ mUboData
        +setParameter(name, value)
        +use(driver, variant)
    }
    FEngine --> FMaterial : creates
    FMaterial "1" -- "*" FMaterialInstance : template for
```

### FMaterial (The Template)
The `FMaterial` object is created once per material type. It holds the `MaterialDefinition`, which contains the parsed `BufferInterfaceBlock` (UIB) and `SamplerInterfaceBlock` (SIB) [filament/src/details/Material.h:78-82]().
- **Material ID**: Every material is assigned a unique ID used for sorting draw calls [filament/src/details/Material.h:155]().
- **UBO Batching**: Materials can be configured to use UBO batching, which allows multiple instances to share a single large uniform buffer to reduce binding overhead [filament/src/details/Material.cpp:78-81]().

### FMaterialInstance (The Data)
`FMaterialInstance` stores the actual values for uniforms and texture samplers.
- **Uniform Storage**: Each instance maintains a `UniformBuffer` containing the raw data to be uploaded to the GPU [filament/src/details/MaterialInstance.cpp:81-83]().
- **Descriptor Sets**: It manages a `DescriptorSet` that binds the instance's UBO and textures to the GPU pipeline [filament/src/details/MaterialInstance.cpp:65]().

Sources: [filament/src/details/Material.h:64-180](), [filament/src/details/MaterialInstance.h:46-150](), [filament/src/details/Material.cpp:160-187](), [filament/src/details/MaterialInstance.cpp:63-127]()

---

## Shader Variant System

Filament generates multiple shader variants for each material to handle different lighting, skinning, and fog configurations.

### Variant Selection Logic

The `Variant` class is a bitmask representing different shader features.

| Bit | Name | Description |
|---|---|---|
| 0 | `DIR` | Directional light present |
| 1 | `DYN` | Dynamic (punctual) lights present |
| 2 | `SHD` | Shadow receiver |
| 3 | `SKN` | Skinning or morphing enabled |
| 4 | `FOG` | Fog enabled |
| 5 | `VSM` | Variance Shadow Maps enabled |

At runtime, the engine computes the required `Variant` mask for a given draw call and retrieves the corresponding shader program from the `FMaterial` cache [filament/src/details/Material.cpp:437-495]().

### Shared Variants
To reduce memory and compilation time, some materials can use "Shared Variants". If a material variant is marked as shared, it uses the shader program and descriptor set layout of the engine's **Default Material** [filament/src/details/Material.h:95-104](). This is typically used for simple materials or unlit surfaces where specific features like VSM are unnecessary [filament/src/details/Material.h:83-87]().

Sources: [libs/filabridge/include/private/filament/Variant.h:39-138](), [filament/src/details/Material.h:95-104](), [filament/src/details/Material.cpp:437-495]()

---

## Specialization Constants

Filament supports specialization constants, which allow the backend to optimize shaders based on runtime-defined values (e.g., toggling a feature or setting a loop bound) without full recompilation.

- **Definition**: Constants are defined in the `.mat` file and parsed into `ConstantInfo` [filament/src/MaterialParser.cpp:31]().
- **Runtime Specialization**: During `Material::Builder::build()`, applications can provide values for these constants [filament/src/details/Material.cpp:130-140]().
- **Backend Flow**: These values are passed to the `DriverApi::createProgram` call, allowing the graphics driver (Vulkan/Metal) to perform constant folding and dead-code elimination [filament/src/details/Material.cpp:177]().

Sources: [filament/src/details/Material.cpp:85-94](), [filament/src/details/Material.cpp:130-140](), [filament/src/MaterialParser.cpp:25-33]()

---

## Runtime Debugging with matdbg

The `matdbg` library provides a debug server that allows developers to inspect and edit materials while the application is running.

### matdbg Architecture

```mermaid
flowchart TD
    Engine["FEngine"]
    Server["matdbg::DebugServer"]
    Web["Web UI (Browser)"]
    
    Engine -- "addMaterial()" --> Server
    Server -- "HTTP/WebSocket" --> Web
    Web -- "Edit Shader" --> Server
    Server -- "Recompile & Replace" --> Engine
```

**Key Components**
- **DebugServer**: A small web server embedded in the application (if `FILAMENT_ENABLE_MATDBG` is defined) [libs/matdbg/include/matdbg/DebugServer.h:38]().
- **Material Registration**: When an `FMaterial` is created, it registers itself with the server, providing its name and original package data [filament/src/details/Material.cpp:180-186]().
- **Shader Replacement**: The server can receive updated shader source code from the web UI and trigger the engine to recompile and hot-swap the `HwProgram` handles for that material [libs/matdbg/src/ShaderReplacer.cpp]().

Sources: [libs/matdbg/include/matdbg/DebugServer.h](), [filament/src/details/Material.cpp:179-186](), [filament/src/details/Engine.cpp:119-138]()

---

## UBO Batching and Management

For performance, Filament can batch the uniform data of multiple `MaterialInstance` objects into a single hardware buffer.

- **UboManager**: Manages the allocation of "slots" within large UBOs for instances that have batching enabled [filament/src/details/Engine.h:29]().
- **Allocation**: When an `FMaterialInstance` is created with `mUseUboBatching = true`, it requests a block of memory from the `UboManager` instead of creating its own `HwBufferObject` [filament/src/details/MaterialInstance.cpp:84-86]().
- **Binding**: During rendering, the engine binds the large batched UBO once and uses dynamic offsets to point to the specific data for each instance [filament/src/details/MaterialInstance.cpp:90-93]().

Sources: [filament/src/details/Material.cpp:78-81](), [filament/src/details/MaterialInstance.cpp:84-93](), [filament/src/details/Engine.h:226-229]()

---

# Page: Graphics Backend Abstraction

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

# Page: Backend Architecture and Driver Interface

# Backend Architecture and Driver Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- filament/backend/include/backend/BufferDescriptor.h
- filament/backend/include/backend/DriverEnums.h
- filament/backend/include/backend/Handle.h
- filament/backend/include/backend/PipelineState.h
- filament/backend/include/backend/PixelBufferDescriptor.h
- filament/backend/include/private/backend/CircularBuffer.h
- filament/backend/include/private/backend/CommandBufferQueue.h
- filament/backend/include/private/backend/CommandStream.h
- filament/backend/include/private/backend/Driver.h
- filament/backend/include/private/backend/DriverAPI.inc
- filament/backend/include/private/backend/HandleAllocator.h
- filament/backend/src/CircularBuffer.cpp
- filament/backend/src/CommandBufferQueue.cpp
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
- filament/docs/doxygen/filament.doxygen

</details>



## Purpose and Scope

This page documents the core backend abstraction layer in Filament, which enables cross-platform rendering by providing a unified interface for multiple graphics APIs. The Driver interface serves as the contract that all backends must implement, while the handle system and command dispatching mechanisms ensure efficient and safe resource management.

For implementation details of specific backends, see [OpenGL Backend](#5.2), [Metal Backend](#5.3), [Vulkan Backend](#5.4), and [WebGPU Backend](#5.5). For information about the rendering pipeline that uses these drivers, see [Rendering Pipeline](#3).

---

## Driver Abstraction Layer

The backend architecture is built around the `Driver` abstract interface, which defines all graphics operations that backends must implement. Each platform-specific backend (OpenGL, Metal, Vulkan, WebGPU) provides a concrete implementation.

### Driver Interface and Backend Implementations

```mermaid
graph TB
    subgraph "Frontend Layer"
        Engine["Engine<br/>(Public API)"]
        CommandStream["CommandStream<br/>(Command Queue)"]
    end
    
    subgraph "Driver Interface Layer"
        Driver["Driver<br/>(Abstract Interface)"]
        Dispatcher["Dispatcher<br/>(Command Executor)"]
        DriverAPI["DriverAPI.inc<br/>(Macro-based API Definition)"]
    end
    
    subgraph "Backend Implementations"
        OpenGLDriver["OpenGLDriver"]
        MetalDriver["MetalDriver"]
        VulkanDriver["VulkanDriver"]
        WebGPUDriver["WebGPUDriver"]
        NoopDriver["NoopDriver"]
    end
    
    subgraph "Platform Layer"
        OpenGLPlatform["OpenGLPlatform"]
        PlatformMetal["PlatformMetal"]
        VulkanPlatform["VulkanPlatform"]
        WebGPUPlatform["WebGPUPlatform"]
    end
    
    Engine --> CommandStream
    CommandStream --> Dispatcher
    Dispatcher --> Driver
    
    Driver --> DriverAPI
    
    Driver -.implements.-> OpenGLDriver
    Driver -.implements.-> MetalDriver
    Driver -.implements.-> VulkanDriver
    Driver -.implements.-> WebGPUDriver
    Driver -.implements.-> NoopDriver
    
    OpenGLDriver --> OpenGLPlatform
    MetalDriver --> PlatformMetal
    VulkanDriver --> VulkanPlatform
    WebGPUDriver --> WebGPUPlatform
```

**Sources:** [filament/backend/include/private/backend/Driver.h:35-130](), [filament/backend/include/private/backend/DriverAPI.inc:1-180](), [filament/backend/src/opengl/OpenGLDriver.h:84-87](), [filament/backend/src/metal/MetalDriver.h:54-58](), [filament/backend/src/noop/NoopDriver.cpp:30-43]()

### Backend Selection

Backends are selected at engine creation time based on platform capabilities and user preferences:

| Backend | Enum Value | Default Platforms | Shader Language |
|---------|------------|-------------------|-----------------|
| OpenGL/ES | `Backend::OPENGL` | Android, WebGL | ESSL1, ESSL3 |
| Vulkan | `Backend::VULKAN` | Windows, Linux | SPIR-V |
| Metal | `Backend::METAL` | macOS, iOS | MSL, Metal Library |
| WebGPU | `Backend::WEBGPU` | Web (with native support) | WGSL |
| Noop | `Backend::NOOP` | Testing only | All (no-op) |

**Sources:** [filament/backend/include/backend/DriverEnums.h:161-168](), [filament/backend/src/opengl/OpenGLDriver.cpp:168-173](), [filament/backend/src/metal/MetalDriver.mm:99-106](), [filament/backend/src/noop/NoopDriver.cpp:53-63]()

---

## Handle Management System

Filament uses a type-safe handle system to reference GPU resources across the backend boundary. Handles are opaque identifiers that map to concrete resource implementations in each backend.

### Handle Types and Allocation

```mermaid
graph LR
    subgraph "Frontend"
        PublicHandle["Handle&lt;HwTexture&gt;<br/>Handle&lt;HwBuffer&gt;<br/>etc."]
    end
    
    subgraph "HandleAllocator"
        HandleArena["Memory Arena<br/>(Pre-allocated Pool)"]
        HandleMap["Handle → Resource<br/>Mapping"]
        TagAssociation["Handle → Tag<br/>Association"]
    end
    
    subgraph "Backend Resources"
        GLTexture["GLTexture"]
        MetalTexture["MetalTexture"]
        GLBufferObject["GLBufferObject"]
        MetalBufferObject["MetalBufferObject"]
    end
    
    PublicHandle --> HandleMap
    HandleMap --> HandleArena
    HandleArena -.allocates.-> GLTexture
    HandleArena -.allocates.-> MetalTexture
    HandleArena -.allocates.-> GLBufferObject
    HandleArena -.allocates.-> MetalBufferObject
    PublicHandle --> TagAssociation
```

**Resource Handle Types:**

- `Handle<HwVertexBuffer>` - Vertex buffer data
- `Handle<HwIndexBuffer>` - Index buffer data
- `Handle<HwBufferObject>` - Generic buffer objects (UBO, SSBO)
- `Handle<HwTexture>` - Texture resources
- `Handle<HwProgram>` - Shader programs
- `Handle<HwRenderTarget>` - Render targets/framebuffers
- `Handle<HwRenderPrimitive>` - Vertex array objects (VAOs)
- `Handle<HwSwapChain>` - Presentation surfaces
- `Handle<HwFence>` - GPU/CPU synchronization
- `Handle<HwDescriptorSet>` - Resource binding descriptors

**Sources:** [filament/backend/include/backend/Handle.h:26-80](), [filament/backend/include/private/backend/HandleAllocator.h:71-210](), [filament/backend/src/opengl/OpenGLDriver.h:103-212](), [filament/backend/src/metal/MetalHandles.h:107-240]()

### HandleAllocator Implementation

The `HandleAllocator` manages a pre-allocated memory arena for efficient handle allocation. Each backend configures its arena size:

```cpp
// OpenGL: 4MB default arena
#define FILAMENT_OPENGL_HANDLE_ARENA_SIZE_IN_MB 4

// Metal: 8MB default arena  
#define FILAMENT_METAL_HANDLE_ARENA_SIZE_IN_MB 8
```

Key operations:

- `allocateAndConstruct<D, ARGS>()` - Allocate handle and construct resource [filament/backend/include/private/backend/HandleAllocator.h:91-97]()
- `destroyAndConstruct<D, B, ARGS>()` - Replace resource at existing handle [filament/backend/include/private/backend/HandleAllocator.h:122-133]()
- `deallocate<D, B>()` - Free handle and destroy resource [filament/backend/include/private/backend/HandleAllocator.h:158-179]()
- `handle_cast<Dp, B>()` - Type-safe handle-to-pointer conversion [filament/backend/include/private/backend/HandleAllocator.h:187-194]()
- `writeHeapHandleTag()` - Associate debug name with handle [filament/backend/include/private/backend/HandleAllocator.h:57-57]()

**Sources:** [filament/backend/src/opengl/OpenGLDriver.h:70-72](), [filament/backend/src/opengl/OpenGLDriver.cpp:204-220](), [filament/backend/src/metal/MetalDriver.mm:102-105]()

---

## Two-Phase Resource Creation Pattern

Filament uses a two-phase pattern for resource creation to separate handle allocation (frontend) from actual GPU resource creation (backend). This enables asynchronous command execution.

### S/R Method Convention

```mermaid
graph LR
    subgraph "Frontend Thread"
        CreateCall["createTexture()"]
        SMethod["createTextureS()"]
        HandleReturn["return Handle&lt;HwTexture&gt;"]
    end
    
    subgraph "Command Stream"
        Command["TextureCreate Command"]
    end
    
    subgraph "Backend Thread"
        RMethod["createTextureR()"]
        GPUAlloc["GPU Allocation"]
        ResourceInit["Resource Initialization"]
    end
    
    CreateCall --> SMethod
    SMethod --> HandleReturn
    SMethod --> Command
    Command --> RMethod
    RMethod --> GPUAlloc
    GPUAlloc --> ResourceInit
```

**Phase 1: S Method (Synchronous - Frontend Thread)**

The "S" method allocates a handle and returns it immediately to the caller. The macro system in `DriverAPI.inc` handles the generation of these methods.

**Phase 2: R Method (Real - Backend Thread)**

The "R" method constructs the actual backend resource at the allocated handle. For example, in the OpenGL backend:

```cpp
void OpenGLDriver::createTextureR(Handle<HwTexture> th, SamplerType target,
        uint8_t levels, TextureFormat format, uint8_t samples,
        uint32_t width, uint32_t height, uint32_t depth,
        TextureUsage usage, ImmutableCString&& tag) {
    // Construct GLTexture at the handle location
    GLTexture* t = construct<GLTexture>(th, target, levels, samples, width, height, depth, format, usage);
    // Resource initialization continues...
}
```

**Sources:** [filament/backend/include/private/backend/DriverAPI.inc:180-260](), [filament/backend/src/opengl/OpenGLDriver.cpp:660-675](), [filament/backend/src/metal/MetalDriver.mm:500-515]()

---

## Command Dispatching Architecture

Commands from the frontend are queued in a `CommandStream` and dispatched to the backend driver for execution. The `Dispatcher` pattern decouples command generation from execution.

### Command Flow and Dispatcher Pattern

```mermaid
sequenceDiagram
    participant FE as Frontend Thread
    participant CS as CommandStream
    participant CB as CommandBuffer
    participant D as Dispatcher
    participant BE as Backend (Driver)
    
    FE->>CS: queueCommand(draw, params)
    FE->>CS: queueCommand(setTexture, params)
    FE->>CS: flush()
    
    CS->>CB: serialize commands
    CB->>D: dispatch(commandBuffer)
    
    D->>BE: draw(params)
    BE->>BE: execute GPU command
    
    D->>BE: setTexture(params)
    BE->>BE: bind texture
    
    D-->>FE: completion callback
```

**Sources:** [filament/backend/include/private/backend/CommandStream.h:35-150](), [filament/backend/src/CommandStreamDispatcher.h:20-50]()

### Dispatcher Implementation

Each backend provides a `Dispatcher` that maps command IDs to method implementations:

```cpp
Dispatcher OpenGLDriver::getDispatcher() const noexcept {
    return ConcreteDispatcher<OpenGLDriver>::make();
}
```

**Synchronous vs Asynchronous Operations:**

Most driver operations are asynchronous (queued in command stream), but some require immediate execution or return values:

```cpp
// Asynchronous - queued via DECL_DRIVER_API
DECL_DRIVER_API_N(beginFrame, int64_t, monotonic_clock_ns, ...)

// Synchronous - executed immediately via DECL_DRIVER_API_SYNCHRONOUS
DECL_DRIVER_API_SYNCHRONOUS_N(bool, isTextureFormatSupported, TextureFormat, format)

// Two-phase - returns handle immediately, creates resource later
DECL_DRIVER_API_TAGGED_R_N(backend::TextureHandle, createTexture, ...)
```

**Sources:** [filament/backend/src/opengl/OpenGLDriver.cpp:315-317](), [filament/backend/src/metal/MetalDriver.mm:109-111](), [filament/backend/include/private/backend/DriverAPI.inc:42-120]()

---

## Resource Lifecycle Management

### Creation Flow

```mermaid
graph TB
    subgraph "1. Handle Allocation"
        InitHandle["allocateHandle&lt;T&gt;()"]
        AllocArena["Allocate from Arena"]
        ReturnHandle["Return Handle&lt;HwT&gt;"]
    end
    
    subgraph "2. Command Queue"
        QueueCmd["Queue createXXXR command"]
        Serialize["Serialize parameters"]
    end
    
    subgraph "3. Backend Execution"
        Construct["construct&lt;T&gt;(handle)"]
        GPUCreate["Create GPU Resource"]
        InitResource["Initialize State"]
        AssocTag["Associate Debug Tag"]
    end
    
    InitHandle --> AllocArena
    AllocArena --> ReturnHandle
    ReturnHandle --> QueueCmd
    QueueCmd --> Serialize
    Serialize --> Construct
    Construct --> GPUCreate
    GPUCreate --> InitResource
    InitResource --> AssocTag
```

**Sources:** [filament/backend/include/private/backend/HandleAllocator.h:91-113](), [filament/backend/src/opengl/OpenGLDriver.cpp:660-699](), [filament/backend/src/metal/MetalDriver.mm:434-522]()

### Destruction Flow

Resources are destroyed through the `destroyXXX` methods. The backend implementation ensures GPU resources are freed and the handle is deallocated from the arena:

```cpp
void OpenGLDriver::destroyTexture(Handle<HwTexture> th) {
    if (th) {
        GLTexture* t = handle_cast<GLTexture*>(th);
        // ... OpenGL specific cleanup ...
        deallocate<GLTexture>(th, t);
    }
}
```

**Sources:** [filament/backend/src/opengl/OpenGLDriver.cpp:1221-1250](), [filament/backend/src/noop/NoopDriver.cpp:101-141]()

---

## Backend-Specific Resource Types

Each backend implements the hardware resource types with platform-specific details.

### OpenGL Backend Resources

| Handle Type | Backend Implementation | Key Fields |
|-------------|------------------------|------------|
| `HwTexture` | `GLTexture` | `gl.id` (GLuint), `gl.target`, `gl.internalFormat` |
| `HwBufferObject` | `GLBufferObject` | `gl.id` (GLuint), `gl.binding` |
| `HwRenderPrimitive` | `GLRenderPrimitive` | `gl.vao[2]`, `gl.indicesType` |
| `HwRenderTarget` | `GLRenderTarget` | `gl.fbo`, `gl.fbo_read`, `gl.resolve` flags |

**Sources:** [filament/backend/src/opengl/OpenGLDriver.h:123-201](), [filament/backend/src/opengl/OpenGLContext.h:53-87]()

### Metal Backend Resources

| Handle Type | Backend Implementation | Key Fields |
|-------------|------------------------|------------|
| `HwTexture` | `MetalTexture` | `id<MTLTexture>`, `MetalExternalImage` |
| `HwSwapChain` | `MetalSwapChain` | `id<CAMetalDrawable>`, `id<MTLTexture> msaaColor` |
| `HwRenderTarget` | `MetalRenderTarget` | `MetalAttachment color[4]`, `depth`, `stencil` |

**Sources:** [filament/backend/src/metal/MetalHandles.h:52-192](), [filament/backend/src/metal/MetalContext.h:127-215]()

---

## Platform Abstraction Layer

The `Platform` class provides an interface for context creation and window system integration. Each backend defines its own platform interface (e.g., `OpenGLPlatform`, `PlatformMetal`).

**Key Platform Responsibilities:**
- Creating the graphics device/context [filament/backend/src/metal/MetalDriver.mm:132-136]()
- Creating swap chains and managing native windows [filament/backend/src/metal/MetalHandles.mm:113-143]()
- Providing GPU family and feature information [filament/backend/src/opengl/OpenGLContext.cpp:72-112]()
- Handling external images and streams [filament/backend/src/opengl/OpenGLDriver.h:160-179]()

**Sources:** [filament/backend/include/backend/Platform.h:35-150](), [filament/backend/src/opengl/OpenGLContext.h:45-92](), [filament/backend/src/metal/MetalDriver.mm:113-130]()

---

# Page: OpenGL Backend

# OpenGL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- filament/backend/include/backend/DriverEnums.h
- filament/backend/include/backend/Platform.h
- filament/backend/include/backend/Program.h
- filament/backend/include/backend/platforms/OpenGLPlatform.h
- filament/backend/include/backend/platforms/PlatformCocoaGL.h
- filament/backend/include/backend/platforms/PlatformCocoaTouchGL.h
- filament/backend/include/backend/platforms/PlatformEGL.h
- filament/backend/include/backend/platforms/PlatformEGLAndroid.h
- filament/backend/include/backend/platforms/PlatformGLX.h
- filament/backend/include/backend/platforms/PlatformWGL.h
- filament/backend/include/backend/platforms/PlatformWebGL.h
- filament/backend/include/private/backend/DriverAPI.inc
- filament/backend/include/private/backend/VirtualMachineEnv.h
- filament/backend/src/AndroidNativeWindow.cpp
- filament/backend/src/AndroidNativeWindow.h
- filament/backend/src/AndroidSwapChainHelper.cpp
- filament/backend/src/AndroidSwapChainHelper.h
- filament/backend/src/CompilerThreadPool.cpp
- filament/backend/src/CompilerThreadPool.h
- filament/backend/src/DriverBase.h
- filament/backend/src/Platform.cpp
- filament/backend/src/Program.cpp
- filament/backend/src/VirtualMachineEnv.cpp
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
- filament/backend/src/opengl/GLUtils.cpp
- filament/backend/src/opengl/GLUtils.h
- filament/backend/src/opengl/OpenGLContext.cpp
- filament/backend/src/opengl/OpenGLContext.h
- filament/backend/src/opengl/OpenGLDriver.cpp
- filament/backend/src/opengl/OpenGLDriver.h
- filament/backend/src/opengl/OpenGLPlatform.cpp
- filament/backend/src/opengl/OpenGLProgram.cpp
- filament/backend/src/opengl/OpenGLProgram.h
- filament/backend/src/opengl/OpenGLTimerQuery.cpp
- filament/backend/src/opengl/OpenGLTimerQuery.h
- filament/backend/src/opengl/ShaderCompilerService.cpp
- filament/backend/src/opengl/ShaderCompilerService.h
- filament/backend/src/opengl/gl_headers.cpp
- filament/backend/src/opengl/gl_headers.h
- filament/backend/src/opengl/platforms/CocoaExternalImage.h
- filament/backend/src/opengl/platforms/CocoaExternalImage.mm
- filament/backend/src/opengl/platforms/ExternalStreamManagerAndroid.cpp
- filament/backend/src/opengl/platforms/ExternalStreamManagerAndroid.h
- filament/backend/src/opengl/platforms/PlatformCocoaGL.mm
- filament/backend/src/opengl/platforms/PlatformCocoaTouchGL.mm
- filament/backend/src/opengl/platforms/PlatformEGL.cpp
- filament/backend/src/opengl/platforms/PlatformEGLAndroid.cpp
- filament/backend/src/opengl/platforms/PlatformGLX.cpp
- filament/backend/src/opengl/platforms/PlatformWGL.cpp
- filament/backend/src/opengl/platforms/PlatformWebGL.cpp
- filament/backend/test/ShaderGenerator.cpp
- filament/backend/test/ShaderGenerator.h
- filament/backend/test/TrianglePrimitive.cpp
- filament/backend/test/TrianglePrimitive.h
- filament/include/filament/SwapChain.h
- filament/src/SwapChain.cpp
- filament/src/details/SwapChain.cpp
- filament/src/details/SwapChain.h
- libs/utils/include/utils/MonotonicRingMap.h
- libs/utils/include/utils/android/PerformanceHintManager.h
- libs/utils/src/android/PerformanceHintManager.cpp

</details>



The OpenGL backend implements Filament's `Driver` interface for OpenGL and OpenGL ES, translating backend API calls into OpenGL commands. It supports desktop OpenGL 4.1+ and OpenGL ES 2.0+ across Windows, macOS, Linux, Android, iOS, and WebGL platforms.

Related: [Backend Architecture and Driver Interface](#5.1), [Metal Backend](#5.3), [Vulkan Backend](#5.4)

## Architecture Overview

The OpenGL backend is structured around three main components: `OpenGLDriver` for command execution and resource management, `OpenGLContext` for state tracking and capability detection, and `ShaderCompilerService` for asynchronous shader compilation.

### OpenGL Backend Class Structure

```mermaid
graph TB
    DriverAPI["Driver API<br/>(DriverAPI.inc)"]
    OpenGLDriver["OpenGLDriver<br/>(OpenGLDriver.cpp)"]
    OpenGLContext["OpenGLContext<br/>(mContext)"]
    ShaderCompilerService["ShaderCompilerService<br/>(mShaderCompilerService)"]
    HandleAllocatorGL["HandleAllocatorGL<br/>(mHandleAllocator)"]
    OpenGLPlatform["OpenGLPlatform<br/>(mPlatform)"]
    
    DriverAPI --> OpenGLDriver
    OpenGLDriver --> OpenGLContext
    OpenGLDriver --> ShaderCompilerService
    OpenGLDriver --> HandleAllocatorGL
    OpenGLDriver --> OpenGLPlatform
    
    OpenGLContext --> Extensions["Extensions<br/>(ext)"]
    OpenGLContext --> StateTracking["State<br/>(state.vao, state.textures)"]
    OpenGLContext --> Procs["Function Pointers<br/>(procs)"]
    OpenGLContext --> Bugs["Workarounds<br/>(bugs)"]
    
    HandleAllocatorGL --> Resources["GPU Resources"]
    Resources --> GLTexture["GLTexture<br/>(gl.id, gl.target)"]
    Resources --> GLBufferObject["GLBufferObject<br/>(gl.id, gl.binding)"]
    Resources --> GLRenderPrimitive["GLRenderPrimitive<br/>(gl.vao)"]
    Resources --> OpenGLProgram["OpenGLProgram<br/>(gl.program)"]
    Resources --> GLRenderTarget["GLRenderTarget<br/>(gl.fbo)"]
    Resources --> GLDescriptorSet["GLDescriptorSet"]
```

Sources: [filament/backend/src/opengl/OpenGLDriver.h:83-321](), [filament/backend/src/opengl/OpenGLContext.h:45-258](), [filament/backend/src/opengl/ShaderCompilerService.h:1-86]()

The backend uses handle-based resource management via `HandleAllocatorGL`. Platform-specific code is abstracted through `OpenGLPlatform` implementations.

Sources: [filament/backend/src/opengl/OpenGLDriver.cpp:165-248](), [filament/backend/src/opengl/OpenGLContext.cpp:68-109]()

### Core Components

| Component | File | Responsibility |
|-----------|------|----------------|
| `OpenGLDriver` | [filament/backend/src/opengl/OpenGLDriver.h]() | Driver implementation, command dispatch, resource lifecycle |
| `OpenGLContext` | [filament/backend/src/opengl/OpenGLContext.h]() | State tracking, extension detection, capability queries |
| `ShaderCompilerService` | [filament/backend/src/opengl/ShaderCompilerService.h]() | Asynchronous shader compilation and linking |
| `HandleAllocatorGL` | [filament/backend/include/private/backend/HandleAllocator.h]() | Handle-based memory management for GPU resources |
| `OpenGLPlatform` | [filament/backend/include/backend/platforms/OpenGLPlatform.h]() | Platform-specific context creation (EGL, GLX, WGL, etc.) |

The `OpenGLDriver` constructor initializes the context, shader compiler, and sets default GL state:

```cpp
OpenGLDriver::OpenGLDriver(OpenGLPlatform* platform, 
        const Platform::DriverConfig& driverConfig) noexcept
        : mPlatform(*platform),
          mContext(mPlatform, driverConfig),
          mShaderCompilerService(*this),
          mHandleAllocator("Handles", driverConfig.handleArenaSize, ...),
          mDriverConfig(driverConfig) {
    // ...
}
```

Sources: [filament/backend/src/opengl/OpenGLDriver.cpp:289-316](), [filament/backend/src/opengl/OpenGLContext.cpp:68-109]()

## State Tracking and Management

The `OpenGLContext` maintains a comprehensive model of the OpenGL state to minimize redundant API calls. It tracks bindings, enables/disables, and render state across the GL state machine.

### OpenGLContext State Model

```mermaid
graph LR
    subgraph "OpenGLContext::state"
        vao["state.vao<br/>(RenderPrimitive*)"]
        program["state.program<br/>(GLuint)"]
        draw_fbo["state.draw_fbo<br/>(GLuint)"]
        read_fbo["state.read_fbo<br/>(GLuint)"]
    end
    
    subgraph "Texture State"
        textures["state.textures[]<br/>(target, id, external)"]
        samplers["state.samplers[]<br/>(GLuint)"]
        activeTexture["state.activeTexture<br/>(GLuint)"]
    end
    
    subgraph "Buffer Bindings"
        buffers["state.buffers[]<br/>(GLuint)"]
        genericBinding["state.genericBinding[]<br/>(target-indexed)"]
        indexedBinding["state.indexedBinding[]<br/>(UBO ranges)"]
    end
    
    subgraph "Enable Bits"
        enables["state.enables<br/>(utils::bitset128)"]
    end
    
    vao --> VertexAttributes["Vertex attribute array state"]
    enables --> GLCaps["GL_BLEND, GL_DEPTH_TEST, etc."]
```

The state tracking allows methods like `bindTexture()` to check if a binding is already active.

Sources: [filament/backend/src/opengl/OpenGLContext.h:258-390](), [filament/backend/src/opengl/OpenGLContext.cpp:316-387]()

## Shader Compilation Service

The `ShaderCompilerService` provides asynchronous shader compilation to avoid blocking the render thread. It uses a `CompilerThreadPool` to compile and link shader programs in parallel.

### Shader Compilation Flow

```mermaid
sequenceDiagram
    participant App as "Render Thread"
    participant Driver as "OpenGLDriver"
    participant Service as "ShaderCompilerService"
    participant Pool as "CompilerThreadPool"
    participant GLThread as "GL Context Thread"
    
    App->>Driver: "createProgram()"
    Driver->>Service: "createProgram(name, program)"
    Service->>Pool: "Queue compilation job"
    Pool->>Pool: "Compile shader (async)"
    
    Note over App,GLThread: Render thread continues...
    
    Pool->>Service: "Compilation complete callback"
    Service->>GLThread: "Link program on GL thread"
    GLThread->>Service: "Program ready"
    Service->>App: "Execute callback"
```

The service manages `OpenGLProgramToken` objects which track the lifecycle of a shader program from source to linked binary.

Sources: [filament/backend/src/opengl/ShaderCompilerService.h:38-86](), [filament/backend/src/opengl/ShaderCompilerService.cpp:87-167]()

## Resource Management

Resources are allocated via `mHandleAllocator`, which provides a pool-based allocation strategy. Each resource type has a corresponding `GL*` structure that wraps the OpenGL object.

### Handle-Based Resource System

```mermaid
graph TB
    HandleHwTexture["Handle&lt;HwTexture&gt;<br/>(32-bit handle)"]
    HandleAllocatorGL["HandleAllocatorGL<br/>(mHandleAllocator)"]
    GLTexture["GLTexture<br/>(actual resource)"]
    GLObject["gl.id<br/>(GLuint texture object)"]
    
    HandleHwTexture -->|"handle_cast()"| HandleAllocatorGL
    HandleAllocatorGL -->|"dereference"| GLTexture
    GLTexture -->|"contains"| GLObject
    
    HandleAllocatorGL --> Arena["Memory Arena<br/>(configurable size)"]
```

The driver uses template methods to allocate and construct resources.

Sources: [filament/backend/src/opengl/OpenGLDriver.h:41-42](), [filament/backend/src/opengl/OpenGLDriver.cpp:180-210]()

### Texture Resources

`GLTexture` manages OpenGL texture objects with the following structure:

| Field | Type | Purpose |
|-------|------|---------|
| `gl.id` | `GLuint` | OpenGL texture name |
| `gl.target` | `GLenum` | Texture target (2D, 3D, Cube, etc.) |
| `gl.internalFormat` | `GLenum` | Internal format (RGBA8, etc.) |
| `gl.external` | `bool` | Whether texture is from external source |

Sources: [filament/backend/src/opengl/OpenGLDriver.h:252-309](), [filament/backend/src/opengl/GLTexture.h:1-179]()

### Buffer Objects

Buffer objects are represented by `GLBufferObject`, which wraps a `GLuint` buffer name and binding point.

Sources: [filament/backend/src/opengl/GLBufferObject.h:1-120](), [filament/backend/src/opengl/OpenGLDriver.cpp:701-725]()

### Vertex Array Objects

`GLRenderPrimitive` manages Vertex Array Objects (VAOs) that cache vertex attribute state.

```cpp
struct GLRenderPrimitive : public HwRenderPrimitive {
    OpenGLContext::RenderPrimitive gl;  // Contains VAO state
    Handle<HwVertexBufferInfo> vbih;
};
```

Sources: [filament/backend/src/opengl/OpenGLDriver.h:133-144](), [filament/backend/src/opengl/OpenGLContext.h:53-87]()

### OpenGL Programs

`OpenGLProgram` manages shader compilation and program linking with support for asynchronous compilation.

```cpp
class OpenGLProgram : public HwProgram {
public:
    OpenGLProgram(OpenGLDriver& driver, Program&& program) noexcept;
    void initialize(OpenGLDriver& gld);
    
    struct {
        GLuint program = 0;
    } gl;
};
```

Sources: [filament/backend/src/opengl/OpenGLProgram.h:1-80](), [filament/backend/src/opengl/OpenGLProgram.cpp:63-118]()

### Render Targets and Framebuffers

`GLRenderTarget` manages FBO configuration and MSAA resolution.

```cpp
struct GLRenderTarget : public HwRenderTarget {
    struct {
        GLTexture* color[MRT::MAX_SUPPORTED_RENDER_TARGET_COUNT];
        GLTexture* depth;
        GLTexture* stencil;
        GLuint fbo = 0;
        mutable GLuint fbo_read = 0;
        mutable TargetBufferFlags resolve = TargetBufferFlags::NONE;
    } gl;
};
```

Sources: [filament/backend/src/opengl/OpenGLDriver.h:185-200](), [filament/backend/src/opengl/OpenGLDriver.cpp:1329-1485]()

## Render State and Pipeline Management

The OpenGL backend manages render state through `setRasterState()` and `setStencilState()`, which use `OpenGLContext` state tracking to minimize redundant calls.

### Raster State Configuration

```mermaid
graph LR
    setRasterState["setRasterState()"] --> Check{"State Changed?"}
    Check -->|"Yes"| Update["Update state cache"]
    Check -->|"No"| Skip["Skip GL call"]
    Update --> GLCalls["GL State Calls"]
    
    GLCalls --> Culling["glEnable/glDisable(GL_CULL_FACE)<br/>glCullFace(), glFrontFace()"]
    GLCalls --> Blending["glEnable/glDisable(GL_BLEND)<br/>glBlendEquation(), glBlendFunc()"]
    GLCalls --> Depth["glEnable/glDisable(GL_DEPTH_TEST)<br/>glDepthFunc(), glDepthMask()"]
    GLCalls --> ColorMask["glColorMask()"]
```

Sources: [filament/backend/src/opengl/OpenGLDriver.cpp:461-519]()

## Extension and Capability Detection

The `OpenGLContext` constructor detects GL version, extensions, and capabilities to configure the backend appropriately.

### Initialization Flow

```mermaid
sequenceDiagram
    participant Platform as "OpenGLPlatform"
    participant Context as "OpenGLContext"
    participant GL as "OpenGL API"
    
    Platform->>Context: "OpenGLContext(platform, config)"
    Context->>GL: "glGetString(GL_VERSION, etc.)"
    GL->>Context: "Version/vendor strings"
    Context->>GL: "glGetIntegerv(GL_MAJOR_VERSION)"
    GL->>Context: "major, minor"
    Context->>Context: "initExtensions(&ext, major, minor)"
    Context->>Context: "initProcs(&procs, ext, major, minor)"
    Context->>Context: "initBugs(&bugs, ext, version, vendor)"
    Context->>Context: "resolveFeatureLevel()"
```

Sources: [filament/backend/src/opengl/OpenGLContext.cpp:68-223]()

### Bug Workarounds

The `bugs` database tracks known driver issues requiring workarounds.

```cpp
void initBugs(Bugs* bugs, Extensions const& exts, 
              GLint major, GLint minor,
              char const* vendor, char const* renderer,
              char const* version, char const* shader) {
    // Detects driver-specific issues based on strings
}
```

Sources: [filament/backend/src/opengl/OpenGLContext.cpp:584-897]()

## Platform Implementations

The OpenGL backend abstracts platform-specific details through `OpenGLPlatform` subclasses.

| Platform | Files | Key Classes |
|----------|-------|-------------|
| Android | [filament/backend/src/opengl/platforms/PlatformEGLAndroid.cpp]() | `PlatformEGLAndroid` |
| Linux X11 | [filament/backend/src/opengl/platforms/PlatformGLX.cpp]() | `PlatformGLX` |
| Windows | [filament/backend/src/opengl/platforms/PlatformWGL.cpp]() | `PlatformWGL` |
| macOS | [filament/backend/src/opengl/platforms/PlatformCocoaGL.mm]() | `PlatformCocoaGL` |
| iOS | [filament/backend/src/opengl/platforms/PlatformCocoaTouchGL.mm]() | `PlatformCocoaTouchGL` |

Sources: [filament/backend/include/backend/platforms/OpenGLPlatform.h]()

## Draw Command Execution

Draw commands go through `draw()` and `draw2()`, with lazy state updates before issuing the GL call.

### Draw Call Flow

```mermaid
sequenceDiagram
    participant App as "Render Thread"
    participant Driver as "OpenGLDriver"
    participant Context as "OpenGLContext"
    participant GL as "OpenGL API"
    
    App->>Driver: "draw(ps, rph)"
    Driver->>Driver: "useProgram(ps.program)"
    Driver->>Context: "bindVertexArray(&rp->gl)"
    Context->>GL: "glBindVertexArray(vao)"
    Driver->>Driver: "updateVertexArrayObject(rp, vb)"
    Driver->>GL: "glDrawElements(mode, count, type, offset)"
```

Sources: [filament/backend/src/opengl/OpenGLDriver.cpp:2547-2729]()

## Summary

The OpenGL Backend provides a robust implementation of Filament's rendering capabilities through OpenGL and OpenGL ES. It adapts dynamically to hardware capabilities and driver quirks, ensuring consistent behavior across all supported platforms.

---

# Page: Metal Backend

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-utils-android/src/main/cpp/IBLPrefilterContext.cpp
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/IBLPrefilterContext.java
- filament/backend/include/backend/DriverEnums.h
- filament/backend/include/private/backend/BackendUtils.h
- filament/backend/include/private/backend/DriverAPI.inc
- filament/backend/src/BackendUtils.cpp
- filament/backend/src/DriverBase.h
- filament/backend/src/metal/MetalBlitter.h
- filament/backend/src/metal/MetalBlitter.mm
- filament/backend/src/metal/MetalBuffer.h
- filament/backend/src/metal/MetalBuffer.mm
- filament/backend/src/metal/MetalBufferPool.h
- filament/backend/src/metal/MetalBufferPool.mm
- filament/backend/src/metal/MetalContext.h
- filament/backend/src/metal/MetalContext.mm
- filament/backend/src/metal/MetalDriver.h
- filament/backend/src/metal/MetalDriver.mm
- filament/backend/src/metal/MetalEnums.h
- filament/backend/src/metal/MetalEnums.mm
- filament/backend/src/metal/MetalExternalImage.h
- filament/backend/src/metal/MetalExternalImage.mm
- filament/backend/src/metal/MetalHandles.h
- filament/backend/src/metal/MetalHandles.mm
- filament/backend/src/metal/MetalShaderCompiler.h
- filament/backend/src/metal/MetalShaderCompiler.mm
- filament/backend/src/metal/MetalState.h
- filament/backend/src/metal/MetalState.mm
- filament/backend/src/noop/NoopDriver.cpp
- filament/backend/src/opengl/OpenGLContext.cpp
- filament/backend/src/opengl/OpenGLContext.h
- filament/backend/src/opengl/OpenGLDriver.cpp
- filament/backend/src/opengl/OpenGLDriver.h
- libs/filamentapp/include/filamentapp/IBL.h
- libs/filamentapp/src/IBL.cpp
- libs/iblprefilter/CMakeLists.txt
- libs/iblprefilter/include/filament-iblprefilter/IBLPrefilterContext.h
- libs/iblprefilter/src/IBLPrefilterContext.cpp
- libs/iblprefilter/src/materials/equirectToCube.mat
- libs/iblprefilter/src/materials/generateKernel.mat
- libs/iblprefilter/src/materials/iblprefilter.mat
- shaders/src/common_math.glsl
- shaders/src/surface_brdf.fs

</details>



The Metal backend implements Filament's Driver interface using Apple's Metal graphics API, enabling efficient rendering on iOS, macOS, and tvOS platforms. It leverages Metal's performance and features while maintaining compatibility with Filament's architecture and design principles.

For information about other graphics backends, see OpenGL Backend, Vulkan Backend, and WebGPU Backend.

## Architecture Overview

The Metal backend implements Filament's `Driver` interface using Apple's Metal graphics API. The architecture translates cross-platform rendering commands into Metal-specific calls while managing state caches and resources efficiently.

**Metal Backend Class Hierarchy**

```mermaid
graph TD
    Driver["Driver (abstract)"] --> MetalDriver["MetalDriver"]
    MetalDriver --> mContext["mContext: MetalContext*"]
    MetalDriver --> mHandleAllocator["mHandleAllocator: HandleAllocator"]
    MetalDriver --> mPlatform["mPlatform: PlatformMetal&"]
    
    mContext --> device["device: id<MTLDevice>"]
    mContext --> commandQueue["commandQueue: id<MTLCommandQueue>"]
    mContext --> pendingCommandBuffer["pendingCommandBuffer: id<MTLCommandBuffer>"]
    mContext --> currentRenderPassEncoder["currentRenderPassEncoder: id<MTLRenderCommandEncoder>"]
    
    mContext --> bufferPool["bufferPool: MetalBufferPool*"]
    mContext --> bumpAllocator["bumpAllocator: MetalBumpAllocator*"]
    mContext --> shaderCompiler["shaderCompiler: MetalShaderCompiler*"]
    mContext --> blitter["blitter: MetalBlitter*"]
    
    mContext --> pipelineStateCache["pipelineStateCache: PipelineStateCache"]
    mContext --> depthStencilStateCache["depthStencilStateCache: DepthStencilStateCache"]
    mContext --> samplerStateCache["samplerStateCache: SamplerStateCache"]
    mContext --> argumentEncoderCache["argumentEncoderCache: ArgumentEncoderCache"]
    
    mHandleAllocator --> MetalSwapChain["MetalSwapChain"]
    mHandleAllocator --> MetalTexture["MetalTexture"]
    mHandleAllocator --> MetalBufferObject["MetalBufferObject"]
    mHandleAllocator --> MetalVertexBuffer["MetalVertexBuffer"]
    mHandleAllocator --> MetalIndexBuffer["MetalIndexBuffer"]
    mHandleAllocator --> MetalRenderPrimitive["MetalRenderPrimitive"]
    mHandleAllocator --> MetalProgram["MetalProgram"]
    mHandleAllocator --> MetalRenderTarget["MetalRenderTarget"]
```

Key components:
- `MetalDriver`: Main driver class implementing `DriverBase`, created via `MetalDriverFactory::create()` [filament/backend/src/metal/MetalDriver.mm:64-107]().
- `MetalContext`: Central state container holding Metal device, command queue, and all subsystems [filament/backend/src/metal/MetalContext.h:127-216]().
- `HandleAllocator`: Arena allocator for driver handles, sized at `FILAMENT_METAL_HANDLE_ARENA_SIZE_IN_MB` [filament/backend/src/metal/MetalDriver.mm:101-122]().
- State caches: Reuse expensive Metal objects (`MTLRenderPipelineState`, `MTLDepthStencilState`, etc.) [filament/backend/src/metal/MetalState.h:160-165]().

Sources:
- [filament/backend/src/metal/MetalDriver.mm:64-124]()
- [filament/backend/src/metal/MetalContext.h:127-216]()
- [filament/backend/src/metal/MetalHandles.h:107-544]()

## Core Components

### MetalDriver

The `MetalDriver` class inherits from `DriverBase` and implements the platform-specific driver operations for Metal.

**Driver Creation and Initialization**

```mermaid
graph LR
    create["MetalDriverFactory::create()"] --> constructor["MetalDriver constructor"]
    constructor --> createDevice["mPlatform.createDevice()"]
    constructor --> initContext["Initialize MetalContext"]
    
    initContext --> detectFeatures["initializeSupportedGpuFamilies()"]
    detectFeatures --> familyApple["highestSupportedGpuFamily.apple"]
    detectFeatures --> familyMac["highestSupportedGpuFamily.mac"]
    detectFeatures --> familyCommon["highestSupportedGpuFamily.common"]
    
    initContext --> initBufferPool["bufferPool = new MetalBufferPool"]
    initContext --> initBlitter["blitter = new MetalBlitter"]
```

Key responsibilities:
- Creating and destroying Metal resources via `create*R()` and `destroy*()` methods [filament/backend/include/private/backend/DriverAPI.inc:132-174]().
- Coordinating frame boundaries with `beginFrame()` and `endFrame()` [filament/backend/src/metal/MetalDriver.mm:255-338]().
- Processing commands dispatched from `CommandStream` via `Dispatcher` [filament/backend/src/metal/MetalDriver.mm:109-111]().

Sources:
- [filament/backend/src/metal/MetalDriver.mm:113-238]()
- [filament/backend/src/metal/MetalDriver.h:54-71]()

### MetalContext

The `MetalContext` struct is the central state container for the Metal backend. It owns the Metal device, command queue, and all support systems.

**MetalContext Structure**

```mermaid
graph TD
    MetalContext["MetalContext"] --> CoreMetal["Core Metal Objects"]
    CoreMetal --> device["device: id<MTLDevice>"]
    CoreMetal --> commandQueue["commandQueue: id<MTLCommandQueue>"]
    CoreMetal --> pendingCommandBuffer["pendingCommandBuffer: id<MTLCommandBuffer>"]
    CoreMetal --> currentRenderPassEncoder["currentRenderPassEncoder: id<MTLRenderCommandEncoder>"]
    
    MetalContext --> GPUCapabilities["GPU Capabilities"]
    GPUCapabilities --> highestSupportedGpuFamily["highestSupportedGpuFamily"]
    GPUCapabilities --> supportsTextureSwizzling["supportsTextureSwizzling: bool"]
    GPUCapabilities --> supportsAutoDepthResolve["supportsAutoDepthResolve: bool"]
    GPUCapabilities --> supportsMemorylessRenderTargets["supportsMemorylessRenderTargets: bool"]
    
    MetalContext --> ResourceManagers["Resource Managers"]
    ResourceManagers --> bufferPool["bufferPool: MetalBufferPool*"]
    ResourceManagers --> bumpAllocator["bumpAllocator: MetalBumpAllocator*"]
    
    MetalContext --> StateCaches["State Caches"]
    StateCaches --> pipelineStateCache["pipelineStateCache: PipelineStateCache"]
    StateCaches --> depthStencilStateCache["depthStencilStateCache: DepthStencilStateCache"]
    StateCaches --> samplerStateCache["samplerStateCache: SamplerStateCache"]
    StateCaches --> argumentEncoderCache["argumentEncoderCache: ArgumentEncoderCache"]
```

Sources:
- [filament/backend/src/metal/MetalContext.h:127-216]()
- [filament/backend/src/metal/MetalDriver.mm:132-232]()

## Resource Management

### Buffer Pool and Memory Management

The Metal backend uses `MetalBufferPool` for efficient buffer allocation and reuse.

**MetalBufferPool Architecture**

```mermaid
graph TD
    MetalBufferPool["MetalBufferPool"] --> BufferEntry["BufferEntry"]
    BufferEntry --> mtlBuffer["buffer: id<MTLBuffer>"]
    BufferEntry --> lastAccessed["lastAccessed: uint64_t"]
    
    MetalBufferPool --> obtainBuffer["obtainBuffer(size)"]
    obtainBuffer --> checkFreeList["Search mFreeBuffers for size match"]
    checkFreeList -- "Found" --> reuseBuffer["Move to mUsedBuffers, return buffer"]
    checkFreeList -- "Not Found" --> createNew["device newBufferWithLength:options:"]
    
    MetalBufferPool --> gc["gc()"]
    gc --> checkAge["Check currentFrame - lastAccessed"]
    checkAge -- "Too Old" --> destroy["Release MTLBuffer"]
```

Sources:
- [filament/backend/src/metal/MetalBufferPool.h:28-68]()
- [filament/backend/src/metal/MetalBufferPool.mm:28-115]()

### Textures and External Images

The `MetalTexture` class wraps `id<MTLTexture>` and manages texture state including sampler configuration and swizzling [filament/backend/src/metal/MetalHandles.h:209-313]().

**External Image Support**
Metal textures can wrap `CVPixelBuffer` objects through `MetalExternalImage`, which utilizes `CVMetalTextureCacheCreateTextureFromImage` [filament/backend/src/metal/MetalExternalImage.mm:51-111]().

Sources:
- [filament/backend/src/metal/MetalHandles.mm:571-838]()
- [filament/backend/src/metal/MetalExternalImage.h:29-62]()

### SwapChain

The `MetalSwapChain` class manages presentation surfaces with three possible types: `CAMETALLAYER`, `HEADLESS`, and `CVPIXELBUFFERREF` [filament/backend/src/metal/MetalHandles.h:156-160]().

Sources:
- [filament/backend/src/metal/MetalHandles.mm:113-167]()
- [filament/backend/src/metal/MetalHandles.h:107-154]()

## State Management and Caching

The Metal backend caches expensive state objects to minimize driver overhead.

### Pipeline State Cache

The `PipelineStateCache` manages `id<MTLRenderPipelineState>` objects using hash-based lookup of `MetalPipelineState` [filament/backend/src/metal/MetalState.h:265-290]().

**Vertex Description**
`VertexDescription` is part of Metal's pipeline state, representing how vertex attributes are laid out in memory [filament/backend/src/metal/MetalState.h:87-119]().

| Binding Constant | Value | Purpose |
|-----------------|-------|---------|
| `ZERO_VERTEX_BUFFER_BINDING` | 0 | Placeholder for missing attributes |
| `USER_VERTEX_BUFFER_BINDING_START` | 1 | Start of Filament vertex buffers |
| `PUSH_CONSTANT_BUFFER_INDEX` | 20 | Push constant buffer |
| `DESCRIPTOR_SET_BINDING_START` | 21 | Start of argument buffers |

Sources:
- [filament/backend/src/metal/MetalState.h:62-78]()
- [filament/backend/src/metal/MetalState.mm:26-95]()

### Argument Buffers

The Metal backend uses **argument buffers** to implement descriptor sets. `ArgumentEncoderCache` manages `id<MTLArgumentEncoder>` objects [filament/backend/src/metal/MetalState.h:460-523]().

Sources:
- [filament/backend/src/metal/MetalState.mm:212-263]()
- [filament/backend/src/metal/MetalContext.h:183-184]()

## Texture Operations and Blitting

`MetalBlitter` handles texture-to-texture operations. It attempts a `blitFastPath` using `MTLBlitCommandEncoder` when formats and sizes are compatible, otherwise falling back to a `blitSlowPath` using a specialized fragment shader [filament/backend/src/metal/MetalBlitter.mm:115-273]().

**Blit Function Key**
The blitter caches fragment functions using a key that captures source dimensionality, MSAA status, and data types [filament/backend/src/metal/MetalBlitter.h:67-91]().

Sources:
- [filament/backend/src/metal/MetalBlitter.mm:392-491]()
- [filament/backend/src/metal/MetalBlitter.h:31-65]()

## PresentCallable Mechanism

Filament uses a `PresentCallable` mechanism to allow the application to intercept the presentation of a frame. `MetalSwapChain` supports this via `setFrameScheduledCallback` [filament/backend/src/metal/MetalHandles.mm:238-252]().

Sources:
- [filament/backend/src/metal/MetalHandles.h:135-136]()
- [filament/backend/include/backend/PresentCallable.h:23-28]()

---

# Page: Vulkan Backend

# Vulkan Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- filament/backend/include/backend/platforms/AndroidNdk.h
- filament/backend/include/backend/platforms/VulkanPlatform.h
- filament/backend/include/backend/platforms/VulkanPlatformAndroid.h
- filament/backend/src/AndroidNdk.cpp
- filament/backend/src/DataReshaper.h
- filament/backend/src/vulkan/VulkanAsyncHandles.cpp
- filament/backend/src/vulkan/VulkanAsyncHandles.h
- filament/backend/src/vulkan/VulkanBlitter.cpp
- filament/backend/src/vulkan/VulkanBuffer.h
- filament/backend/src/vulkan/VulkanBufferCache.cpp
- filament/backend/src/vulkan/VulkanBufferCache.h
- filament/backend/src/vulkan/VulkanBufferProxy.cpp
- filament/backend/src/vulkan/VulkanBufferProxy.h
- filament/backend/src/vulkan/VulkanCommands.cpp
- filament/backend/src/vulkan/VulkanCommands.h
- filament/backend/src/vulkan/VulkanConstants.h
- filament/backend/src/vulkan/VulkanContext.cpp
- filament/backend/src/vulkan/VulkanContext.h
- filament/backend/src/vulkan/VulkanDescriptorSetCache.cpp
- filament/backend/src/vulkan/VulkanDescriptorSetCache.h
- filament/backend/src/vulkan/VulkanDescriptorSetLayoutCache.cpp
- filament/backend/src/vulkan/VulkanDescriptorSetLayoutCache.h
- filament/backend/src/vulkan/VulkanDriver.cpp
- filament/backend/src/vulkan/VulkanDriver.h
- filament/backend/src/vulkan/VulkanExternalImageManager.cpp
- filament/backend/src/vulkan/VulkanExternalImageManager.h
- filament/backend/src/vulkan/VulkanFboCache.cpp
- filament/backend/src/vulkan/VulkanFboCache.h
- filament/backend/src/vulkan/VulkanHandles.cpp
- filament/backend/src/vulkan/VulkanHandles.h
- filament/backend/src/vulkan/VulkanMemory.cpp
- filament/backend/src/vulkan/VulkanMemory.h
- filament/backend/src/vulkan/VulkanPipelineCache.cpp
- filament/backend/src/vulkan/VulkanPipelineCache.h
- filament/backend/src/vulkan/VulkanReadPixels.cpp
- filament/backend/src/vulkan/VulkanReadPixels.h
- filament/backend/src/vulkan/VulkanSamplerCache.cpp
- filament/backend/src/vulkan/VulkanSamplerCache.h
- filament/backend/src/vulkan/VulkanStagePool.cpp
- filament/backend/src/vulkan/VulkanStagePool.h
- filament/backend/src/vulkan/VulkanSwapChain.cpp
- filament/backend/src/vulkan/VulkanSwapChain.h
- filament/backend/src/vulkan/VulkanTexture.cpp
- filament/backend/src/vulkan/VulkanTexture.h
- filament/backend/src/vulkan/VulkanYcbcrConversionCache.cpp
- filament/backend/src/vulkan/VulkanYcbcrConversionCache.h
- filament/backend/src/vulkan/memory/Resource.cpp
- filament/backend/src/vulkan/memory/Resource.h
- filament/backend/src/vulkan/memory/ResourceManager.cpp
- filament/backend/src/vulkan/memory/ResourceManager.h
- filament/backend/src/vulkan/platform/VulkanPlatform.cpp
- filament/backend/src/vulkan/platform/VulkanPlatformAndroid.cpp
- filament/backend/src/vulkan/platform/VulkanPlatformApple.mm
- filament/backend/src/vulkan/platform/VulkanPlatformSwapChainImpl.cpp
- filament/backend/src/vulkan/platform/VulkanPlatformSwapChainImpl.h
- filament/backend/src/vulkan/utils/Conversion.cpp
- filament/backend/src/vulkan/utils/Conversion.h
- filament/backend/src/vulkan/utils/Definitions.h

</details>



## Purpose and Scope

The Vulkan backend provides a Vulkan-based implementation of the Filament driver abstraction layer. It implements the `DriverAPI` interface ([filament/backend/include/private/backend/DriverAPI.inc]()) to expose Vulkan rendering capabilities across desktop (Windows, Linux, macOS) and mobile (Android) platforms. This document covers the architecture, resource management, command buffer pooling, pipeline caching, and memory allocation strategies specific to the Vulkan backend.

---

## Architecture Overview

The Vulkan backend consists of several interconnected subsystems that manage the Vulkan API lifecycle and resource coordination.

### Core Components

```mermaid
graph TB
    VulkanDriver["VulkanDriver<br/>Backend entry point"]
    VulkanContext["VulkanContext<br/>Device & capabilities"]
    VulkanCommands["VulkanCommands<br/>Command buffer pool"]
    VulkanPipelineCache["VulkanPipelineCache<br/>Pipeline state objects"]
    VulkanPipelineLayoutCache["VulkanPipelineLayoutCache<br/>Descriptor set layouts"]
    ResourceManager["ResourceManager<br/>Resource lifecycle"]
    VMA["VmaAllocator<br/>Memory allocation"]
    
    VulkanDriver --> VulkanContext
    VulkanDriver --> VulkanCommands
    VulkanDriver --> VulkanPipelineCache
    VulkanDriver --> VulkanPipelineLayoutCache
    VulkanDriver --> ResourceManager
    VulkanDriver --> VMA
    
    VulkanCommands --> VulkanContext
    VulkanPipelineCache --> VulkanContext
    
    subgraph "Resource Handles"
        VulkanTexture["VulkanTexture"]
        VulkanRenderTarget["VulkanRenderTarget"]
        VulkanProgram["VulkanProgram"]
        VulkanBufferObject["VulkanBufferObject"]
        VulkanSwapChain["VulkanSwapChain"]
    end
    
    ResourceManager --> VulkanTexture
    ResourceManager --> VulkanRenderTarget
    ResourceManager --> VulkanProgram
    ResourceManager --> VulkanBufferObject
    ResourceManager --> VulkanSwapChain
```

**Sources:** [filament/backend/src/vulkan/VulkanDriver.h:60-173](), [filament/backend/src/vulkan/VulkanDriver.cpp:216-317](), [filament/backend/src/vulkan/VulkanContext.h:73-210]()

### Driver Initialization

The `VulkanDriver` is instantiated through a factory method and requires a `VulkanPlatform` implementation for platform-specific operations:

```mermaid
sequenceDiagram
    participant Client
    participant Factory as VulkanDriverFactory
    participant Driver as VulkanDriver
    participant Platform as VulkanPlatform
    participant Context as VulkanContext
    participant VMA as VmaAllocator
    
    Client->>Factory: create(platform, context, config)
    Factory->>Driver: new VulkanDriver()
    Driver->>Platform: getInstance(), getDevice()
    Driver->>VMA: createAllocator()
    Note over Driver,VMA: Initialize VMA with Vulkan functions
    Driver->>Context: Query device capabilities
    Context-->>Driver: Physical device limits
    Driver->>Driver: Initialize caches & pools
```

**Sources:** [filament/backend/src/vulkan/VulkanDriver.cpp:64-105](), [filament/backend/src/vulkan/VulkanDriver.cpp:216-272]()

---

## VulkanContext: Device Capabilities and Configuration

The `VulkanContext` encapsulates immutable device properties, supported formats, and platform-specific capabilities queried during initialization.

### Key Responsibilities

| Component | Purpose |
|-----------|---------|
| Device properties | Stores `VkPhysicalDeviceProperties`, `VkPhysicalDeviceLimits` [filament/backend/src/vulkan/VulkanContext.h:116-123]() |
| Format support | Lists supported depth/stencil formats, blittable formats [filament/backend/src/vulkan/VulkanContext.h:108-114]() |
| Memory type selection | Provides helpers to select appropriate memory types [filament/backend/src/vulkan/VulkanContext.h:75-93]() |
| Feature flags | Tracks support for extensions like debug markers, dynamic rendering [filament/backend/src/vulkan/VulkanContext.h:156-166]() |

**Sources:** [filament/backend/src/vulkan/VulkanContext.h:73-210](), [filament/backend/src/vulkan/VulkanContext.cpp:38-78]()

---

## VulkanCommands: Command Buffer Management

`VulkanCommands` manages a pool of command buffers with automatic recycling and fence-based synchronization. It supports both standard and protected command buffers.

### Command Buffer Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Available: Command buffer created
    Available --> Recording: get()
    Recording --> Submitted: flush()
    Submitted --> Pending: GPU executing
    Pending --> Completed: vkWaitForFences()
    Completed --> Available: gc() recycles
    
    note right of Recording
        VulkanCommandBuffer
        with VkCommandBuffer handle
    end note
```

### Key Classes

| Class | Purpose |
|-------|---------|
| `VulkanCommands` | Pool manager, submission coordinator [filament/backend/src/vulkan/VulkanCommands.h:102-187]() |
| `VulkanCommandBuffer` | Single command buffer wrapper with state tracking [filament/backend/src/vulkan/VulkanCommands.h:55-100]() |
| `VulkanSemaphoreManager` | Manages semaphores for queue synchronization [filament/backend/src/vulkan/VulkanSemaphoreManager.h:1-50]() |

**Sources:** [filament/backend/src/vulkan/VulkanCommands.h:55-187](), [filament/backend/src/vulkan/VulkanCommands.cpp:1-626]()

---

## Resource Management with ResourceManager

The Vulkan backend uses a custom `ResourceManager` to handle resource lifetimes with reference counting and deferred destruction. Resources are wrapped in `resource_ptr<T>` smart pointers.

### Resource Pointer System

```mermaid
graph TB
    HandleBase["HandleBase<br/>Backend handle ID"]
    Resource["Resource<br/>Base class with refcount"]
    ResourcePtr["resource_ptr&lt;T&gt;<br/>Smart pointer"]
    ResourceManager["ResourceManager<br/>Allocation & tracking"]
    
    HandleBase -->|"handle.getId()"| ResourceManager
    ResourceManager -->|"allocate()"| Resource
    ResourcePtr -->|"manages"| Resource
    Resource -->|"inc()/dec()"| Resource
    
    subgraph "Concrete Resources"
        VulkanTexture["VulkanTexture"]
        VulkanBufferObject["VulkanBufferObject"]
        VulkanRenderTarget["VulkanRenderTarget"]
    end
    
    Resource --> VulkanTexture
    Resource --> VulkanBufferObject
    Resource --> VulkanRenderTarget
```

### Resource Lifecycle

Resources use intrusive reference counting. When a resource's reference count reaches zero, it is cleaned up during `gc()`:

| Phase | Action |
|-------|--------|
| **Creation** | `resource_ptr<T>::construct()` allocates from `ResourceManager` [filament/backend/src/vulkan/memory/ResourcePointer.h:120-140]() |
| **Release** | `dec()` decrements when handle is destroyed [filament/backend/src/vulkan/memory/Resource.cpp:25-35]() |
| **Garbage Collection** | `VulkanDriver::collectGarbage()` destroys zero-ref resources [filament/backend/src/vulkan/VulkanDriver.cpp:362-418]() |

**Sources:** [filament/backend/src/vulkan/memory/ResourceManager.h:35-140](), [filament/backend/src/vulkan/memory/ResourcePointer.h:35-200](), [filament/backend/src/vulkan/memory/Resource.h:30-60]()

---

## VulkanHandles: Resource Wrappers

### Primary Handle Types

```mermaid
classDiagram
    class HwBase {
        <<interface>>
    }
    
    class VulkanTexture {
        +VkImage vkImage
        +VkImageView primaryView
        +VkFormat vkFormat
        +VulkanLayout layout
        +transitionLayout()
        +getImageView()
    }
    
    class VulkanRenderTarget {
        +width, height
        +mOffscreen
        +getColor(), getDepth()
    }
    
    class VulkanProgram {
        +VkShaderModule shaders[2]
    }
    
    class VulkanBufferObject {
        +VulkanBuffer* buffer
        +getBuffer()
    }
    
    HwBase <|-- VulkanTexture
    HwBase <|-- VulkanRenderTarget
    HwBase <|-- VulkanProgram
    HwBase <|-- VulkanBufferObject
```

### VulkanTexture Structure

`VulkanTexture` manages image views, layout transitions, and MSAA sidecars:

| Field | Purpose |
|-------|---------|
| `mVkImage` | The VkImage handle [filament/backend/src/vulkan/VulkanTexture.h:80-85]() |
| `mSidecar` | Optional MSAA resolve texture [filament/backend/src/vulkan/VulkanTexture.h:130-135]() |
| `mLayouts` | Per-subresource layout tracking [filament/backend/src/vulkan/VulkanTexture.h:138-142]() |

**Sources:** [filament/backend/src/vulkan/VulkanTexture.h:35-210](), [filament/backend/src/vulkan/VulkanTexture.cpp:33-156](), [filament/backend/src/vulkan/VulkanHandles.h:62-200]()

---

## VulkanPipelineCache: Graphics Pipeline Management

The `VulkanPipelineCache` maintains a hash map of compiled pipelines to avoid redundant compilation.

### Pipeline Cache Architecture

```mermaid
graph TB
    PipelineRequirements["PipelineRequirements<br/>Hash key with state"]
    PipelineMap["tsl::robin_map<br/>Hash → Pipeline"]
    VkPipelineCache["VkPipelineCache<br/>Vulkan pipeline cache"]
    
    subgraph "Pipeline State"
        RasterState["RasterState<br/>Blending, culling, depth"]
        VertexLayout["Vertex Attributes<br/>Binding descriptions"]
        PrimitiveTopology["Topology<br/>Triangle list, etc."]
    end
    
    PipelineRequirements --> RasterState
    PipelineRequirements --> VertexLayout
    PipelineRequirements --> PrimitiveTopology
    
    PipelineRequirements -->|"hash()"| PipelineMap
    PipelineMap -->|"miss"| VkPipelineCache
```

**RasterState** is a POD for fast hashing, containing blending, culling, and depth state [filament/backend/src/vulkan/VulkanPipelineCache.h:64-84]().

**Sources:** [filament/backend/src/vulkan/VulkanPipelineCache.h:46-230](), [filament/backend/src/vulkan/VulkanPipelineCache.cpp:72-134]()

---

## Memory Management with VMA

Filament integrates the **Vulkan Memory Allocator (VMA)** library. The backend disables internal VMA synchronization because the backend is single-threaded, improving CPU performance [filament/backend/src/vulkan/VulkanDriver.cpp:97-100]().

### VmaAllocator Integration

```mermaid
graph LR
    VulkanDriver["VulkanDriver"]
    VmaAllocator["VmaAllocator"]
    
    VulkanDriver -->|"createAllocator()"| VmaAllocator
    VmaAllocator -->|"vmaCreateBuffer()"| Buffer["VkBuffer"]
    VmaAllocator -->|"vmaCreateImage()"| Image["VkImage"]
```

**Sources:** [filament/backend/src/vulkan/VulkanDriver.cpp:66-108](), [filament/backend/src/vulkan/VulkanMemory.h:1-50]()

---

## VulkanStagePool: Staging Buffer Management

The `VulkanStagePool` manages a pool of staging buffers used for CPU-to-GPU data transfers. It recycles buffers based on time-before-eviction to minimize allocation overhead.

**Sources:** [filament/backend/src/vulkan/VulkanStagePool.h:30-120](), [filament/backend/src/vulkan/VulkanStagePool.cpp:1-150]()

---

## Render Pass and Framebuffer Management

### VulkanFboCache

The `VulkanFboCache` creates and caches `VkRenderPass` and `VkFramebuffer` objects based on attachment configurations.

| Cache | Key | Purpose |
|-------|-----|---------|
| `mRenderPassCache` | `RenderPassKey` | Caches VkRenderPass objects [filament/backend/src/vulkan/VulkanFboCache.h:112-115]() |
| `mFramebufferCache` | `FboKey` | Caches VkFramebuffer objects [filament/backend/src/vulkan/VulkanFboCache.h:116-119]() |

**Sources:** [filament/backend/src/vulkan/VulkanFboCache.h:35-150](), [filament/backend/src/vulkan/VulkanFboCache.cpp:75-130]()

---

## VulkanSwapChain and Platform Support

The `VulkanSwapChain` manages swap chain creation and presentation. It supports headless mode if no native window is provided [filament/backend/src/vulkan/VulkanSwapChain.cpp:41-42]().

### Presentation Flow

```mermaid
sequenceDiagram
    participant Driver as VulkanDriver
    participant SwapChain as VulkanSwapChain
    participant Platform as VulkanPlatform
    
    Driver->>SwapChain: present()
    SwapChain->>Platform: present(swapChain, index, semaphore)
    Platform-->>SwapChain: VkResult
```

**Sources:** [filament/backend/src/vulkan/VulkanSwapChain.cpp:108-150](), [filament/backend/src/vulkan/VulkanSwapChain.h:35-120](), [filament/backend/src/vulkan/platform/VulkanPlatform.cpp:1-147]()

---

## Summary

The Vulkan backend provides a high-performance implementation of Filament's rendering capabilities:
- **Resource management** via `ResourceManager` with `resource_ptr` reference counting.
- **Command buffer pooling** through `VulkanCommands`.
- **Pipeline caching** with `VulkanPipelineCache` using `RasterState` hashing.
- **Efficient memory allocation** using VMA with external synchronization.
- **Framebuffer caching** via `VulkanFboCache`.
- **Cross-platform support** through the `VulkanPlatform` abstraction.

---

# Page: WebGPU Backend

# WebGPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- filament/backend/CMakeLists.txt
- filament/backend/include/backend/platforms/PlatformMetal.h
- filament/backend/include/backend/platforms/WebGPUPlatform.h
- filament/backend/src/PlatformFactory.cpp
- filament/backend/src/metal/PlatformMetal.mm
- filament/backend/src/noop/PlatformNoop.h
- filament/backend/src/webgpu/WebGPUBlitter.cpp
- filament/backend/src/webgpu/WebGPUBlitter.h
- filament/backend/src/webgpu/WebGPUBlitter_wgsl.inc
- filament/backend/src/webgpu/WebGPUBufferBase.cpp
- filament/backend/src/webgpu/WebGPUBufferBase.h
- filament/backend/src/webgpu/WebGPUConstants.h
- filament/backend/src/webgpu/WebGPUDriver.cpp
- filament/backend/src/webgpu/WebGPUDriver.h
- filament/backend/src/webgpu/WebGPUMsaaTextureResolver.cpp
- filament/backend/src/webgpu/WebGPUMsaaTextureResolver.h
- filament/backend/src/webgpu/WebGPUPipelineCache.cpp
- filament/backend/src/webgpu/WebGPUPipelineLayoutCache.cpp
- filament/backend/src/webgpu/WebGPUQueueManager.cpp
- filament/backend/src/webgpu/WebGPURenderPassMipmapGenerator.cpp
- filament/backend/src/webgpu/WebGPURenderPassMipmapGenerator.h
- filament/backend/src/webgpu/WebGPURenderTarget.cpp
- filament/backend/src/webgpu/WebGPURenderTarget.h
- filament/backend/src/webgpu/WebGPUStrings.h
- filament/backend/src/webgpu/WebGPUSwapChain.cpp
- filament/backend/src/webgpu/WebGPUSwapChain.h
- filament/backend/src/webgpu/WebGPUTexture.cpp
- filament/backend/src/webgpu/WebGPUTexture.h
- filament/backend/src/webgpu/WebGPUTextureHelpers.h
- filament/backend/src/webgpu/platform/WebGPUPlatform.cpp
- filament/backend/src/webgpu/platform/WebGPUPlatformAndroid.cpp
- filament/backend/src/webgpu/platform/WebGPUPlatformApple.mm
- filament/backend/src/webgpu/platform/WebGPUPlatformLinux.cpp
- filament/backend/src/webgpu/platform/WebGPUPlatformWindows.cpp
- filament/backend/src/webgpu/utils/StringPlaceholderTemplateProcessor.cpp
- filament/backend/test/test_CommandBufferQueue.cpp
- filament/backend/test/test_Platform.cpp

</details>



## Purpose and Scope

This document describes the WebGPU backend implementation in Filament, which provides cross-platform rendering support through the WebGPU API. The WebGPU backend enables Filament to run on modern browsers via WebAssembly (using Emscripten) and on native platforms (Windows, Linux, macOS, Android, iOS) using the Dawn implementation.

The WebGPU backend is implemented primarily in [filament/backend/src/webgpu/]() and consists of:
- `WebGPUDriver`: Main driver implementation conforming to the `Driver` interface.
- `WebGPUSwapChain`: Swap chain and presentation management.
- `WebGPURenderTarget`: Render target and attachment handling, including MSAA sidecar management.
- `WebGPUQueueManager`: Command encoder lifecycle and submission.
- `WebGPUPipelineCache` and `WebGPUPipelineLayoutCache`: Resource caching systems.
- `WebGPUBlitter` and Mipmap Generators: Utilities for texture operations.

Sources: [filament/backend/src/webgpu/WebGPUDriver.h:17-161](), [filament/backend/src/webgpu/WebGPUDriver.cpp:107-118]()

## Driver Architecture

### WebGPUDriver Class

The `WebGPUDriver` class is the main entry point and implements the `Driver` interface. It manages the `wgpu::Device` and orchestrates resource allocation via a handle-based system.

```mermaid
graph TB
    subgraph "Driver Interface Space"
        DriverAPI["DriverAPI.inc<br/>(Method Definitions)"]
        DriverBase["DriverBase<br/>(Base Class)"]
    end
    
    subgraph "WebGPU Core Entities"
        WebGPUDriver["WebGPUDriver<br/>(Main implementation)"]
        HandleAllocator["HandleAllocatorWGPU<br/>(Arena-based allocation)"]
        QueueManager["WebGPUQueueManager<br/>(wgpu::CommandEncoder mgmt)"]
    end
    
    subgraph "Platform & Hardware Space"
        WebGPUPlatform["WebGPUPlatform<br/>(Platform abstraction)"]
        WGPUDevice["wgpu::Device"]
        WGPUAdapter["wgpu::Adapter"]
    end
    
    subgraph "Internal Utilities"
        PipelineCache["WebGPUPipelineCache"]
        Blitter["WebGPUBlitter"]
        SpdGen["spd::MipmapGenerator"]
    end
    
    DriverAPI --> DriverBase
    DriverBase --> WebGPUDriver
    
    WebGPUDriver --> WebGPUPlatform
    WebGPUDriver --> HandleAllocator
    WebGPUDriver --> QueueManager
    WebGPUDriver --> PipelineCache
    WebGPUDriver --> Blitter
    WebGPUDriver --> SpdGen
    
    WebGPUPlatform --> WGPUAdapter
    WGPUAdapter --> WGPUDevice
    QueueManager --> WGPUDevice
```

Sources: [filament/backend/src/webgpu/WebGPUDriver.h:63-161](), [filament/backend/src/webgpu/WebGPUDriver.cpp:120-136]()

### Resource Handle Management

The backend uses `HandleAllocatorWGPU` to manage resource lifecycles. This system provides memory safety and separates the frontend handle from the backend implementation pointer.

| Function | Role |
|----------|------|
| `allocHandle<D>()` | Allocates a handle for type `D` from the arena. |
| `constructHandle<D>(handle, args...)` | In-place constructs the backend object. |
| `handleCast<D>(handle)` | Converts a `Handle<B>` to a pointer `D*`. |
| `destructHandle<D>(handle)` | Destroys the object and returns memory to the arena. |

The arena size is controlled by `FILAMENT_WEBGPU_HANDLE_ARENA_SIZE_IN_MB` (defaulting to 8MB).

Sources: [filament/backend/include/private/backend/HandleAllocator.h:1-100](), [filament/backend/src/webgpu/WebGPUDriver.h:134-160]()

## Swap Chain and Surface Management

### WebGPUSwapChain Class

`WebGPUSwapChain` manages the `wgpu::Surface` and provides the color/depth textures for the default render target. It supports two modes: `SURFACE` (visible window) and `HEADLESS` (off-screen rendering).

**Headless Mode:** Uses a triple-buffering strategy (`mHeadlessBufferCount = 3`) with internal `wgpu::Texture` arrays to simulate a swap chain.

Sources: [filament/backend/src/webgpu/WebGPUSwapChain.h:34-101](), [filament/backend/src/webgpu/WebGPUSwapChain.cpp:352-357]()

### Format Selection Logic

The swap chain selects formats based on platform capabilities and requested flags:

- **Color Format**: Prefers `RGBA8UnormSrgb` or `BGRA8UnormSrgb` if `SWAP_CHAIN_CONFIG_SRGB_COLORSPACE` is set.
- **Depth Format**: 
    - If stencil is needed: `Depth32FloatStencil8` (if feature available) or `Depth24PlusStencil8`.
    - If no stencil: `Depth32Float`.

Sources: [filament/backend/src/webgpu/WebGPUSwapChain.cpp:86-115]()

## Render Target and MSAA

### Attachment Management

`WebGPURenderTarget` handles the transition from Filament's `TargetBufferFlags` to WebGPU's `RenderPassDescriptor`.

```mermaid
graph TD
    subgraph "WebGPURenderTarget::setUpRenderPassAttachments"
        InputFlags["RenderPassParams.flags"]
        GetLoadOp["getLoadOperation()"]
        GetStoreOp["getStoreOperation()"]
        
        ColorAttach["wgpu::RenderPassColorAttachment"]
        DepthAttach["wgpu::RenderPassDepthStencilAttachment"]
    end
    
    subgraph "MSAA Sidecar Logic"
        CheckSamples["Samples > 1?"]
        Sidecar["createMsaaSidecarTextures()"]
        Resolve["wgpu::RenderPassColorAttachment.resolveTarget"]
    end
    
    InputFlags --> GetLoadOp
    InputFlags --> GetStoreOp
    GetLoadOp --> ColorAttach
    GetStoreOp --> ColorAttach
    
    CheckSamples -->|Yes| Sidecar
    Sidecar --> Resolve
```

Sources: [filament/backend/src/webgpu/WebGPURenderTarget.cpp:48-111](), [filament/backend/src/webgpu/WebGPURenderTarget.cpp:166-300]()

### MSAA Sidecar Strategy

If a `WebGPURenderTarget` is configured for multisampling (e.g., 4 samples) but the provided `WebGPUTexture` only has 1 sample, the backend creates an internal "sidecar" texture.
- The sidecar texture is created with `wgpu::TextureUsage::RenderAttachment`.
- During rendering, the sidecar is used as the `view`.
- The original 1-sample texture is set as the `resolveTarget`.

Sources: [filament/backend/src/webgpu/WebGPURenderTarget.cpp:103-107](), [filament/backend/src/webgpu/WebGPUTexture.cpp:94-105]()

## Texture and Mipmap Generation

### WebGPUTexture

`WebGPUTexture` encapsulates the `wgpu::Texture` and its default `wgpu::TextureView`. It also tracks the `MipmapGenerationStrategy`.

Sources: [filament/backend/src/webgpu/WebGPUTexture.h:32-149]()

### Mipmap Strategies

The backend supports three strategies for generating mipmaps:
1. **RENDER_PASS**: Uses `WebGPURenderPassMipmapGenerator`. Performs a series of blit-like render passes (one per mip level).
2. **SPD_COMPUTE_PASS**: Uses a Single Pass Downsampler (SPD) compute shader. Highly efficient for formats that support storage bindings.
3. **NONE**: For textures that do not require mips or cannot support them.

The strategy is determined in `determineMipmapGenerationStrategy()` based on texture format and device capabilities.

Sources: [filament/backend/src/webgpu/WebGPUTexture.cpp:154-180](), [filament/backend/src/webgpu/WebGPURenderPassMipmapGenerator.h:24-50]()

## Pipeline and Resource Binding

### Pipeline Caching

`WebGPUPipelineCache` minimizes the cost of creating `wgpu::RenderPipeline` objects. It uses a hash of the `PipelineState` (including vertex buffers, shaders, and blend states) to look up existing pipelines.

Sources: [filament/backend/src/webgpu/WebGPUPipelineCache.cpp:1-50]()

### Descriptor Sets (Bind Groups)

Filament's descriptor sets map to WebGPU `BindGroup` objects.
- `WebGPUDescriptorSetLayout`: Defines the binding structure.
- `WebGPUDescriptorSet`: Contains the actual `wgpu::BindGroup`.
- `WebGPUPipelineLayoutCache`: Caches `wgpu::PipelineLayout` based on the active bind group layouts.

The driver tracks active bindings in `mCurrentDescriptorSets` and applies them to the `wgpu::RenderPassEncoder` during draw calls.

Sources: [filament/backend/src/webgpu/WebGPUDriver.h:105-110](), [filament/backend/src/webgpu/WebGPUPipelineLayoutCache.cpp:1-50]()

## Platform Integration

The `WebGPUPlatform` class abstracts the environment-specific details of obtaining a `wgpu::Instance`, `wgpu::Adapter`, and `wgpu::Device`.

### Required Features and Limits

To ensure Filament runs correctly, the backend requests specific features during device creation:
- `wgpu::FeatureName::RG11B10UfloatRenderable`
- `wgpu::FeatureName::Float32Filterable`
- `wgpu::FeatureName::TransientAttachments` (Native only)

It also enforces `REQUIRED_LIMITS` for `maxBindGroups`, `maxBindingsPerBindGroup`, and `maxVertexAttributes` to match Filament's internal constants.

Sources: [filament/backend/src/webgpu/platform/WebGPUPlatform.cpp:59-106](), [filament/backend/include/backend/platforms/WebGPUPlatform.h:48-91]()

### Emscripten / WebAssembly Polyfills

On the web, the backend uses `WebGPUWasmPolyfill.h` to bridge differences between the C++ headers and the Emscripten-provided WebGPU environment, particularly for newer or Dawn-specific extensions.

Sources: [filament/backend/include/backend/platforms/WebGPUPlatform.h:34-37]()

---

# Page: Asset Loading and glTF Support

# Asset Loading and glTF Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filamat-android/CMakeLists.txt
- android/filament-android/CMakeLists.txt
- android/filament-utils-android/CMakeLists.txt
- android/gltfio-android/CMakeLists.txt
- android/gltfio-android/src/main/cpp/AssetLoader.cpp
- android/gltfio-android/src/main/cpp/FilamentAsset.cpp
- android/gltfio-android/src/main/cpp/MaterialKey.cpp
- android/gltfio-android/src/main/cpp/MaterialKey.h
- android/gltfio-android/src/main/cpp/ResourceLoader.cpp
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/AssetLoader.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/FilamentAsset.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/MaterialProvider.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/ResourceLoader.java
- libs/gltfio/CMakeLists.txt
- libs/gltfio/include/gltfio/Animator.h
- libs/gltfio/include/gltfio/AssetLoader.h
- libs/gltfio/include/gltfio/FilamentAsset.h
- libs/gltfio/include/gltfio/FilamentInstance.h
- libs/gltfio/include/gltfio/ResourceLoader.h
- libs/gltfio/src/Animator.cpp
- libs/gltfio/src/AssetLoader.cpp
- libs/gltfio/src/FFilamentAsset.h
- libs/gltfio/src/FFilamentInstance.h
- libs/gltfio/src/FilamentAsset.cpp
- libs/gltfio/src/FilamentInstance.cpp
- libs/gltfio/src/ResourceLoader.cpp

</details>



This page documents the high-level architecture of the `gltfio` library, Filament's primary solution for loading and managing glTF 2.0 assets. The library abstracts the complexities of parsing glTF hierarchies, creating Filament entities, and managing the asynchronous loading of GPU resources like textures and vertex buffers.

For detailed information on specific subsystems, see the child pages:
- [glTF Asset Loading Pipeline](#6.1)
- [Resource Loading and Textures](#6.2)
- [Animation and Skinning](#6.3)

## Architecture Overview

The asset loading system is built around several key components that work together to transform glTF content into renderable Filament objects.

### System Interaction Diagram

This diagram maps the natural language concepts of "Loading" and "Assets" to the specific code entities found in the `gltfio` library.

```mermaid
graph TD
    subgraph "Loading Logic"
        AssetLoader["AssetLoader<br/>(libs/gltfio/src/AssetLoader.cpp)"]
        ResourceLoader["ResourceLoader<br/>(libs/gltfio/src/ResourceLoader.cpp)"]
    end
    
    subgraph "Data Containers"
        FilamentAsset["FilamentAsset / FFilamentAsset<br/>(libs/gltfio/src/FFilamentAsset.h)"]
        FilamentInstance["FilamentInstance / FFilamentInstance<br/>(libs/gltfio/src/FFilamentInstance.h)"]
    end
    
    subgraph "Filament Engine Space"
        Engine["filament::Engine"]
        Entity["utils::Entity"]
        VB["filament::VertexBuffer"]
        IB["filament::IndexBuffer"]
    end

    AssetLoader -->|"creates"| FilamentAsset
    FilamentAsset -->|"contains"| FilamentInstance
    ResourceLoader -->|"populates"| FilamentAsset
    FilamentAsset -->|"owns"| Entity
    FilamentAsset -->|"owns"| VB
    FilamentAsset -->|"owns"| IB
    ResourceLoader -->|"interacts with"| Engine
```

Sources: [libs/gltfio/include/gltfio/AssetLoader.h:89-152](), [libs/gltfio/include/gltfio/FilamentAsset.h:41-58](), [libs/gltfio/include/gltfio/ResourceLoader.h:55-67]()

## Core Components

### AssetLoader
`AssetLoader` is the entry point for the pipeline. It parses the glTF JSON or GLB blob using the `cgltf` library and creates the initial entity hierarchy in Filament's `TransformManager`. It also sets up empty `VertexBuffer` and `IndexBuffer` objects to be filled later.

For details on the two-phase loading process and instance management, see [glTF Asset Loading Pipeline](#6.1).

Sources: [libs/gltfio/src/AssetLoader.cpp:255-356](), [libs/gltfio/include/gltfio/AssetLoader.h:174-180]()

### ResourceLoader
`ResourceLoader` handles the heavy lifting of resource management. It is responsible for fetching external URI data, decoding images via `TextureProvider` plugins (like STB, KTX2, or WebP), and uploading vertex data to the GPU. It also handles tangent space computation and Draco mesh decompression.

For details on URI caching, texture providers, and asynchronous loading, see [Resource Loading and Textures](#6.2).

Sources: [libs/gltfio/src/ResourceLoader.cpp:82-114](), [libs/gltfio/include/gltfio/ResourceLoader.h:68-162]()

### FilamentAsset and FilamentInstance
A `FilamentAsset` represents the shared resources of a glTF file (buffers, textures, materials). A `FilamentInstance` represents a specific occurrence of that asset in the scene, with its own set of `Entity` handles and `Transform` components. This separation allows for efficient memory usage when rendering many instances of the same model.

Sources: [libs/gltfio/src/FFilamentAsset.h:107-201](), [libs/gltfio/src/FilamentInstance.cpp:33-100]()

### Animator
The `Animator` system manages glTF animations and skinning. It samples animation channels to update `TransformManager` components and computes bone matrices for GPU-skinned meshes.

For details on skeletal animation and morph targets, see [Animation and Skinning](#6.3).

Sources: [libs/gltfio/src/Animator.cpp:188-215](), [libs/gltfio/include/gltfio/Animator.h:37-100]()

## Asset Data Flow

The following diagram illustrates how data flows from a raw glTF file into the Filament engine components.

```mermaid
sequenceDiagram
    participant GLTF as "glTF/GLB Source"
    participant AL as "AssetLoader"
    participant FA as "FilamentAsset"
    participant RL as "ResourceLoader"
    participant FE as "Filament Engine"

    GLTF->>AL: bytes + size
    AL->>AL: cgltf_parse()
    AL->>FE: Create Entities
    AL->>FA: Construct(Entities, Empty Buffers)
    FA-->>RL: getResourceUris()
    RL->>GLTF: Fetch Buffers/Images
    RL->>FE: VertexBuffer::setBuffer()
    RL->>FE: Texture::Builder::build()
    RL->>FA: Apply Material Bindings
```

Sources: [libs/gltfio/src/AssetLoader.cpp:255-356](), [libs/gltfio/src/ResourceLoader.cpp:524-624](), [libs/gltfio/src/FilamentAsset.cpp:107-159]()

## Resource and Material Management

`gltfio` uses a flexible material system. Depending on the `MaterialProvider` used during `AssetLoader` creation, it can either use "Ubershaders" (precompiled materials covering common glTF features) or "JIT Shaders" (materials generated on the fly for specific glTF configurations).

| Component | File Path | Role |
| :--- | :--- | :--- |
| `UbershaderProvider` | [libs/gltfio/src/UbershaderProvider.cpp]() | Manages precompiled `.filamat` ubershaders. |
| `MaterialInstanceCache` | [libs/gltfio/src/AssetLoader.cpp:184-245]() | Caches and shares material instances across primitives. |
| `MeshCache` | [libs/gltfio/src/FFilamentAsset.h:89-105]() | Shares `VertexBuffer` and `IndexBuffer` objects across nodes. |

Sources: [libs/gltfio/include/gltfio/AssetLoader.h:62-86](), [libs/gltfio/src/AssetLoader.cpp:184-245]()

## Progressive Reveal

`FilamentAsset` supports a "progressive reveal" feature through `popRenderable()`. As `ResourceLoader` completes the asynchronous loading of textures and buffers, entities become "ready" and can be added to the `filament::Scene` one by one.

Sources: [libs/gltfio/include/gltfio/FilamentAsset.h:147-158](), [libs/gltfio/src/FilamentAsset.cpp:324-326]()

---

# Page: glTF Asset Loading Pipeline

# glTF Asset Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filamat-android/CMakeLists.txt
- android/filament-android/CMakeLists.txt
- android/filament-android/src/main/cpp/SurfaceOrientation.cpp
- android/filament-android/src/main/java/com/google/android/filament/SurfaceOrientation.java
- android/filament-utils-android/CMakeLists.txt
- android/gltfio-android/CMakeLists.txt
- android/gltfio-android/src/main/cpp/AssetLoader.cpp
- android/gltfio-android/src/main/cpp/FilamentAsset.cpp
- android/gltfio-android/src/main/cpp/MaterialKey.cpp
- android/gltfio-android/src/main/cpp/MaterialKey.h
- android/gltfio-android/src/main/cpp/ResourceLoader.cpp
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/AssetLoader.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/FilamentAsset.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/MaterialProvider.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/ResourceLoader.java
- libs/geometry/include/geometry/SurfaceOrientation.h
- libs/geometry/src/SurfaceOrientation.cpp
- libs/gltfio/CMakeLists.txt
- libs/gltfio/include/gltfio/Animator.h
- libs/gltfio/include/gltfio/AssetLoader.h
- libs/gltfio/include/gltfio/FilamentAsset.h
- libs/gltfio/include/gltfio/FilamentInstance.h
- libs/gltfio/include/gltfio/ResourceLoader.h
- libs/gltfio/include/gltfio/math.h
- libs/gltfio/src/Animator.cpp
- libs/gltfio/src/AssetLoader.cpp
- libs/gltfio/src/DracoCache.cpp
- libs/gltfio/src/DracoCache.h
- libs/gltfio/src/FFilamentAsset.h
- libs/gltfio/src/FFilamentInstance.h
- libs/gltfio/src/FilamentAsset.cpp
- libs/gltfio/src/FilamentInstance.cpp
- libs/gltfio/src/GltfEnums.h
- libs/gltfio/src/ResourceLoader.cpp
- libs/gltfio/src/Wireframe.cpp
- libs/gltfio/src/Wireframe.h
- third_party/cgltf/LICENSE
- third_party/cgltf/README.md
- third_party/cgltf/cgltf.h
- third_party/cgltf/cgltf_write.h
- third_party/cgltf/fuzz/data/BadBasisU.gltf
- third_party/cgltf/fuzz/data/Box.glb
- third_party/cgltf/fuzz/data/TriangleWithoutIndices.gltf
- third_party/cgltf/fuzz/data/WaterBottle.gltf
- third_party/cgltf/fuzz/gltf.dict
- third_party/cgltf/fuzz/main.c
- third_party/cgltf/test/CMakeLists.txt
- third_party/cgltf/test/main.c
- third_party/cgltf/test/test_all.py
- third_party/cgltf/test/test_conversion.cpp
- third_party/cgltf/test/test_math.cpp
- third_party/cgltf/test/test_write.cpp
- third_party/cgltf/test/test_write_glb.cpp
- third_party/cgltf/tnt/README
- third_party/draco/CMakeLists.txt

</details>



This page describes the glTF 2.0 asset loading system in Filament, which parses glTF files and creates Filament rendering objects. The system is implemented in the `gltfio` library and provides a two-phase loading architecture that separates structural interpretation from resource data loading.

For animation and skinning, see [6.3 Animation and Skinning](). For resource loading details, see [6.2 Resource Loading and Textures]().

## Overview

The glTF loading system consists of two main components that execute in sequence:

1.  **AssetLoader**: Parses glTF structure (JSON/GLB) using `cgltf` and creates Filament entities, vertex/index buffers (with uninitialized data), and material instances.
2.  **ResourceLoader**: Loads external resources, uploads buffer data to GPU, decodes textures via `TextureProvider` plugins, and computes tangents.

This separation allows applications to create the entity hierarchy immediately while deferring expensive resource operations, enabling progressive loading and better control over resource management.

**Sources**: [libs/gltfio/include/gltfio/AssetLoader.h:89-152](), [libs/gltfio/include/gltfio/ResourceLoader.h:55-67]()

## Two-Phase Loading Architecture

The following diagram illustrates the data flow from a raw glTF file to a fully realized `FilamentAsset`.

### Loading Pipeline Flow
```mermaid
graph TB
    subgraph "Phase 1: AssetLoader"
        GLB["glTF File (JSON or GLB)"]
        cgltf["cgltf Parser"]
        AssetLoader["AssetLoader::createAsset()"]
        
        GLB --> cgltf
        cgltf --> AssetLoader
        
        AssetLoader --> Entities["Create Entities via EntityManager"]
        AssetLoader --> VBAlloc["Allocate VertexBuffer"]
        AssetLoader --> IBAlloc["Allocate IndexBuffer"]
        AssetLoader --> MatInst["Create MaterialInstance via MaterialProvider"]
    end
    
    subgraph "Core Entity Space: FFilamentAsset"
        Asset["FFilamentAsset"]
        Instance["FFilamentInstance"]
        MeshCache["MeshCache (Primitive sharing)"]
        
        Asset --> Instance
        Asset --> MeshCache
    end
    
    subgraph "Phase 2: ResourceLoader"
        UriCache["UriDataCache (addResourceData)"]
        BufferLoad["loadCgltfBuffers()"]
        TextureDecode["createTextures() via TextureProvider"]
        Tangents["computeTangents() via TangentsJob"]
        Upload["GPU Upload (BufferObject::setBuffer)"]
        
        UriCache --> BufferLoad
        BufferLoad --> Upload
        BufferLoad --> TextureDecode
        BufferLoad --> Tangents
        Tangents --> Upload
    end
    
    Entities --> Asset
    VBAlloc --> Asset
    IBAlloc --> Asset
    MatInst --> Instance
    
    Asset --> BufferLoad
    TextureDecode --> Asset
    Upload --> Asset
```

**Sources**: [libs/gltfio/src/AssetLoader.cpp:361-419](), [libs/gltfio/src/ResourceLoader.cpp:408-478](), [libs/gltfio/src/FFilamentAsset.h:105-125]()

## AssetLoader: Structural Parsing

The `AssetLoader` class is responsible for parsing glTF structure and creating Filament objects. It uses the `cgltf` library for JSON/GLB parsing.

### Key Classes and Structures

| Class | Purpose | File |
| :--- | :--- | :--- |
| `AssetLoader` | Public API for creating/destroying assets. | [libs/gltfio/include/gltfio/AssetLoader.h:153-164]() |
| `FFilamentAsset` | Internal implementation of `FilamentAsset`; owns shared resources (VBs, IBs, Textures). | [libs/gltfio/src/FFilamentAsset.h:107-125]() |
| `FFilamentInstance` | Internal implementation of `FilamentInstance`; owns per-instance entities and material instances. | [libs/gltfio/src/FFilamentInstance.h:56-70]() |
| `MaterialInstanceCache` | Prevents duplicate `MaterialInstance` objects for shared glTF materials. | [libs/gltfio/src/AssetLoader.cpp:184-210]() |
| `MeshCache` | Shares `VertexBuffer` and `IndexBuffer` objects when a glTF mesh is referenced by multiple nodes. | [libs/gltfio/src/FFilamentAsset.h:89-105]() |

### Asset Construction Logic

The `AssetLoader` performs a recursive traversal of the glTF node hierarchy.

1.  **Hierarchy Traversal**: `recursePrimitives` is used to build a mapping of `cgltf_node` to scene masks. [libs/gltfio/src/AssetLoader.cpp:589-605]()
2.  **Primitive Creation**: `createPrimitives` iterates through glTF mesh primitives to build the `MeshCache`. [libs/gltfio/src/AssetLoader.cpp:661-726]()
3.  **Entity Creation**: `recurseEntities` creates a Filament `Entity` for each glTF node and attaches components (Transform, Renderable, Light, Camera). [libs/gltfio/src/AssetLoader.cpp:474-553]()
4.  **Renderable Building**: `createRenderable` uses `RenderableManager::Builder` to configure geometry and materials for each entity. [libs/gltfio/src/AssetLoader.cpp:728-750]()

**Sources**: [libs/gltfio/src/AssetLoader.cpp:361-472](), [libs/gltfio/src/AssetLoader.cpp:474-553](), [libs/gltfio/src/AssetLoader.cpp:661-726]()

## ResourceLoader: Data Loading and GPU Upload

`ResourceLoader` handles the transition of data from CPU memory/disk to GPU memory.

### Loading Phases in ResourceLoader

```mermaid
graph LR
    subgraph "ResourceLoader::loadResources"
        A["loadCgltfBuffers"] --> B["decodeDracoMeshes"]
        B --> C["decodeMeshoptCompression"]
        C --> D["uploadBuffers"]
        D --> E["computeTangents"]
        E --> F["createTextures"]
    end
```

### Key Functions

*   **`uploadBuffers`**: Iterates through `mBufferSlots` to upload data to `BufferObject`, `IndexBuffer`, or `MorphTargetBuffer`. [libs/gltfio/src/ResourceLoader.cpp:231-320]()
*   **`computeTangents`**: Spawns a `TangentsJob` to generate tangent space quaternions if they are missing in the source asset. [libs/gltfio/src/ResourceLoader.cpp:680-700]()
*   **`createTextures`**: Uses `TextureProvider` plugins (like `StbProvider` or `Ktx2Provider`) to decode images into Filament `Texture` objects. [libs/gltfio/src/ResourceLoader.cpp:640-660]()

**Sources**: [libs/gltfio/src/ResourceLoader.cpp:408-478](), [libs/gltfio/src/ResourceLoader.cpp:231-320](), [libs/gltfio/src/ResourceLoader.cpp:680-769]()

## Progressive Reveal and Dependency Graph

`gltfio` supports "progressive reveal," where renderables are added to the scene only after their textures have finished loading asynchronously.

*   **`DependencyGraph`**: Tracks dependencies between `Texture` objects and `MaterialInstance` parameters. [libs/gltfio/src/FFilamentAsset.h:45]()
*   **`popRenderable`**: Returns an `Entity` only when all its required resources (specifically textures) are ready. [libs/gltfio/include/gltfio/FilamentAsset.h:147-158]()

**Sources**: [libs/gltfio/src/FilamentAsset.cpp:107-131](), [libs/gltfio/include/gltfio/FilamentAsset.h:147-158]()

## Extended AssetLoader

For advanced use cases requiring `mikktspace` tangent space generation, Filament provides an extended pipeline.

*   **`AssetConfigurationExtended`**: Used to enable the extended algorithm. [libs/gltfio/include/gltfio/AssetLoader.h:48-56]()
*   **`AssetLoaderExtended`**: Provides the implementation for the extended loading path, which is typically used for higher-quality tangent space generation. [libs/gltfio/src/AssetLoader.cpp:27-28]()

**Sources**: [libs/gltfio/include/gltfio/AssetLoader.h:48-56](), [libs/gltfio/src/AssetLoader.cpp:27-28]()

## Summary of Key Classes

| Code Entity | Role |
| :--- | :--- |
| `FFilamentAsset` | The concrete implementation of the glTF asset. [libs/gltfio/src/FFilamentAsset.h:107]() |
| `ResourceLoader::Impl` | Private implementation of the resource loading logic, managing the URI cache and texture providers. [libs/gltfio/src/ResourceLoader.cpp:82-114]() |
| `MaterialInstanceCache` | A cache used during loading to map glTF material indices to Filament `MaterialInstance` pointers. [libs/gltfio/src/AssetLoader.cpp:184]() |
| `TangentsJob` | A job system task for parallel tangent generation. [libs/gltfio/src/ResourceLoader.cpp:22]() |

**Sources**: [libs/gltfio/src/FFilamentAsset.h:107](), [libs/gltfio/src/ResourceLoader.cpp:82-114](), [libs/gltfio/src/AssetLoader.cpp:184](), [libs/gltfio/src/ResourceLoader.cpp:22]()

---

# Page: Resource Loading and Textures

# Resource Loading and Textures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/gltfio-android/src/main/cpp/FilamentAsset.cpp
- android/gltfio-android/src/main/cpp/ResourceLoader.cpp
- android/gltfio-android/src/main/cpp/UbershaderProvider.cpp
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/FilamentAsset.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/ResourceLoader.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/UbershaderProvider.java
- libs/gltfio/include/gltfio/Animator.h
- libs/gltfio/include/gltfio/AssetLoader.h
- libs/gltfio/include/gltfio/FilamentAsset.h
- libs/gltfio/include/gltfio/FilamentInstance.h
- libs/gltfio/include/gltfio/MaterialProvider.h
- libs/gltfio/include/gltfio/ResourceLoader.h
- libs/gltfio/include/gltfio/TextureProvider.h
- libs/gltfio/materials/base.spec.in
- libs/gltfio/materials/sheen.mat.in
- libs/gltfio/materials/sheen.spec.in
- libs/gltfio/materials/specular.spec.in
- libs/gltfio/materials/transmission.mat.in
- libs/gltfio/materials/transmission.spec.in
- libs/gltfio/materials/volume.mat.in
- libs/gltfio/materials/volume.spec.in
- libs/gltfio/src/Animator.cpp
- libs/gltfio/src/ArchiveCache.cpp
- libs/gltfio/src/ArchiveCache.h
- libs/gltfio/src/AssetLoader.cpp
- libs/gltfio/src/FFilamentAsset.h
- libs/gltfio/src/FFilamentInstance.h
- libs/gltfio/src/FilamentAsset.cpp
- libs/gltfio/src/FilamentInstance.cpp
- libs/gltfio/src/JitShaderProvider.cpp
- libs/gltfio/src/Ktx2Provider.cpp
- libs/gltfio/src/MaterialProvider.cpp
- libs/gltfio/src/ResourceLoader.cpp
- libs/gltfio/src/StbProvider.cpp
- libs/gltfio/src/UbershaderProvider.cpp
- libs/image/include/image/Ktx1Bundle.h
- libs/image/src/ImageSampler.cpp
- libs/image/src/Ktx1Bundle.cpp
- libs/ktxreader/include/ktxreader/Ktx1Reader.h
- libs/ktxreader/include/ktxreader/Ktx2Reader.h
- libs/ktxreader/src/Ktx1Reader.cpp
- libs/ktxreader/src/Ktx2Reader.cpp
- libs/uberz/CMakeLists.txt
- libs/uberz/include/uberz/ReadableArchive.h
- libs/uberz/include/uberz/WritableArchive.h
- libs/uberz/src/ReadableArchive.cpp
- libs/uberz/src/WritableArchive.cpp
- libs/uberz/tests/test_ReadableArchive.cpp
- third_party/basisu/encoder/basisu_enc.cpp
- third_party/basisu/tnt/CMakeLists.txt
- third_party/basisu/tnt/README.md
- third_party/basisu/transcoder/basisu_containers.h
- tools/uberz/src/main.cpp

</details>



## Purpose and Scope

This page covers the `ResourceLoader` system responsible for loading GPU resources (textures, vertex buffers, index buffers) from glTF assets and uploading them to the GPU. For information about asset structure creation and entity hierarchy, see [6.1 glTF Asset Loading Pipeline](). For animation data and bone matrix computation, see [6.3 Animation and Skinning]().

The `ResourceLoader` performs the second phase of asset loading, after `AssetLoader` has created the entity hierarchy and initialized GPU object structures. It handles texture decoding, buffer uploads, tangent generation, and supports both synchronous and asynchronous loading modes.

---

## Overview

`ResourceLoader` is a two-phase system:

**Phase 1** (`AssetLoader`): Creates `VertexBuffer`, `IndexBuffer`, `MaterialInstance` objects and stores binding information [libs/gltfio/src/AssetLoader.cpp:361-419]().  
**Phase 2** (`ResourceLoader`): Loads actual data, creates `Texture` objects, and uploads to the GPU [libs/gltfio/src/ResourceLoader.cpp:395-478]().

Key responsibilities:
- Loading and decoding texture image data.
- Creating Filament `Texture` objects.
- Uploading vertex, index, and morph target buffer data.
- Computing tangent frames when missing.
- Managing URI-based resource caching.
- Supporting asynchronous texture decoding and progressive reveal.

---

## Architecture

### Core Components

```mermaid
graph TB
    subgraph "Public API"
        ResourceLoader["ResourceLoader"]
        ResourceConfiguration["ResourceConfiguration"]
        TextureProvider["TextureProvider"]
    end
    
    subgraph "Internal Implementation"
        Impl["ResourceLoader::Impl"]
        UriDataCache["UriDataCache<br/>robin_map&lt;string, BufferDescriptor&gt;"]
        BufferTextureCache["BufferTextureCache<br/>robin_map&lt;void*, Texture*&gt;"]
        FilepathTextureCache["FilepathTextureCache<br/>robin_map&lt;string, Texture*&gt;"]
        TextureProviderList["TextureProviderList<br/>robin_map&lt;string, TextureProvider*&gt;"]
    end
    
    subgraph "Providers"
        StbProvider["StbProvider<br/>PNG/JPEG decoder"]
        Ktx2Provider["Ktx2Provider<br/>KTX2 decoder"]
    end
    
    subgraph "Asset Data"
        FFilamentAsset["FFilamentAsset"]
        TextureInfo["TextureInfo[]<br/>per cgltf_texture"]
        ResourceInfo["ResourceInfo<br/>BufferSlot[]"]
    end
    
    ResourceLoader --> Impl
    ResourceConfiguration --> ResourceLoader
    
    Impl --> UriDataCache
    Impl --> BufferTextureCache
    Impl --> FilepathTextureCache
    Impl --> TextureProviderList
    
    TextureProviderList --> StbProvider
    TextureProviderList --> Ktx2Provider
    
    ResourceLoader --> FFilamentAsset
    FFilamentAsset --> TextureInfo
    FFilamentAsset --> ResourceInfo
```

**Sources:** [libs/gltfio/src/ResourceLoader.cpp:81-113](), [libs/gltfio/src/FFilamentAsset.h:305-340]()

### Key Data Structures

| Component | Type | Purpose |
|-----------|------|---------|
| `ResourceLoader` | Public class | Main API for resource loading [libs/gltfio/include/gltfio/ResourceLoader.h:68]() |
| `ResourceConfiguration` | Struct | Configuration (engine, gltfPath, normalizeSkinningWeights) [libs/gltfio/include/gltfio/ResourceLoader.h:40]() |
| `ResourceLoader::Impl` | Private class | Internal implementation and state [libs/gltfio/src/ResourceLoader.cpp:82]() |
| `UriDataCache` | `tsl::robin_map` | Maps URI strings to client-provided `BufferDescriptor` [libs/gltfio/src/ResourceLoader.cpp:95]() |
| `BufferTextureCache` | `tsl::robin_map` | Maps buffer pointers to cached `Texture` objects [libs/gltfio/src/ResourceLoader.cpp:69]() |
| `FilepathTextureCache` | `tsl::robin_map` | Maps file paths to cached `Texture` objects [libs/gltfio/src/ResourceLoader.cpp:70]() |
| `TextureProviderList` | `tsl::robin_map` | Maps MIME types to decoder implementations [libs/gltfio/src/ResourceLoader.cpp:71]() |

**Sources:** [libs/gltfio/src/ResourceLoader.cpp:66-113](), [libs/gltfio/include/gltfio/ResourceLoader.h:40-52]()

---

## Loading Flow

### Two-Phase Loading Sequence

```mermaid
sequenceDiagram
    participant Client
    participant AssetLoader
    participant ResourceLoader
    participant FFilamentAsset
    participant Engine
    
    Note over Client,Engine: Phase 1: Structure Creation
    Client->>AssetLoader: createAsset(bytes)
    AssetLoader->>FFilamentAsset: Create entities
    AssetLoader->>FFilamentAsset: Create VertexBuffer/IndexBuffer
    AssetLoader->>FFilamentAsset: Create MaterialInstances
    AssetLoader->>FFilamentAsset: Store TextureSlot bindings
    AssetLoader-->>Client: FilamentAsset
    
    Note over Client,Engine: Phase 2: Resource Loading
    Client->>ResourceLoader: addResourceData(uri, buffer)
    Client->>ResourceLoader: loadResources(asset)
    
    ResourceLoader->>FFilamentAsset: Access ResourceInfo.mBufferSlots
    ResourceLoader->>Engine: BufferObject::setBuffer()
    Note over Engine: Upload vertex/index data
    
    ResourceLoader->>ResourceLoader: createTextures()
    ResourceLoader->>ResourceLoader: getOrCreateTexture()
    ResourceLoader->>Engine: TextureProvider::pushTexture()
    ResourceLoader->>FFilamentAsset: applyTextureBinding()
    ResourceLoader->>Engine: MaterialInstance::setParameter()
```

**Sources:** [libs/gltfio/src/ResourceLoader.cpp:395-478](), [libs/gltfio/src/AssetLoader.cpp:361-419]()

### Synchronous vs Asynchronous Loading

**Synchronous (`loadResources`):**
- Blocks until all resources are loaded [libs/gltfio/include/gltfio/ResourceLoader.h:121]().
- Texture decoding occurs on the calling thread.
- Simple API, no polling required.

**Asynchronous (`asyncBeginLoad`, `asyncUpdateLoad`):**
- Returns immediately after starting [libs/gltfio/include/gltfio/ResourceLoader.h:130]().
- Texture decoding on background threads (on multi-threaded systems) [libs/gltfio/include/gltfio/ResourceLoader.h:131]().
- Requires periodic `asyncUpdateLoad()` calls to apply completed textures [libs/gltfio/include/gltfio/ResourceLoader.h:145]().
- Enables progressive rendering via `popRenderable()` [libs/gltfio/include/gltfio/FilamentAsset.h:136-147]().

```mermaid
graph LR
    subgraph "Synchronous Path"
        S1["loadResources()"]
        S2["uploadBuffers()"]
        S3["createTextures()"]
        S4["waitForCompletion()"]
        S5["Return"]
        S1 --> S2 --> S3 --> S4 --> S5
    end
    
    subgraph "Asynchronous Path"
        A1["asyncBeginLoad()"]
        A2["uploadBuffers()"]
        A3["createTextures()<br/>queue decode jobs"]
        A4["Return"]
        A5["asyncUpdateLoad()<br/>called periodically"]
        A6["TextureProvider::popTexture()"]
        A7["applyTextureBinding()"]
        A1 --> A2 --> A3 --> A4
        A4 -.-> A5
        A5 --> A6 --> A7
        A5 -.loop.-> A5
    end
```

**Sources:** [libs/gltfio/src/ResourceLoader.cpp:408-478](), [libs/gltfio/src/ResourceLoader.cpp:480-523]()

---

## Texture Loading System

### Texture Data Sources

glTF textures can reference image data from multiple sources, checked in order:

```mermaid
graph TD
    getOrCreateTexture["getOrCreateTexture()"]
    
    getOrCreateTexture --> checkSource{"Data source?"}
    
    checkSource -->|"buffer_view"| bufferView["cgltf_texture::image::buffer_view<br/>Embedded in glTF binary"]
    checkSource -->|"data: URI"| dataUri["parseDataUri()<br/>Base64 inline data"]
    checkSource -->|"External URI"| externalUri["Image URI"]
    
    bufferView --> checkBufferCache{"BufferTextureCache?"}
    dataUri --> checkBufferCache
    
    externalUri --> checkUriCache{"UriDataCache?"}
    checkUriCache -->|Hit| userData["Client-provided buffer"]
    checkUriCache -->|Miss| checkFilesystem{"GLTFIO_USE_FILESYSTEM?"}
    
    checkFilesystem -->|Yes| filesystem["Read from disk"]
    checkFilesystem -->|No| notReady["Return NOT_READY"]
    
    userData --> checkBufferCache
    filesystem --> checkFilepathCache{"FilepathTextureCache?"}
    
    checkBufferCache -->|Hit| returnCached["Return cached Texture*"]
    checkBufferCache -->|Miss| decode1["TextureProvider::pushTexture()"]
    
    checkFilepathCache -->|Hit| returnCached
    checkFilepathCache -->|Miss| decode2["TextureProvider::pushTexture()"]
    
    decode1 --> newTexture["New Texture*"]
    decode2 --> newTexture
```

**Sources:** [libs/gltfio/src/ResourceLoader.cpp:525-631]()

### Texture Creation Process

The `getOrCreateTexture` method in `ResourceLoader::Impl`:

1. **Locate image data** from `cgltf_texture::basisu_image`, `cgltf_texture::webp_image`, or `cgltf_texture::image` [libs/gltfio/src/ResourceLoader.cpp:531-536]().
2. **Determine source type** (buffer view / data URI / external URI) [libs/gltfio/src/ResourceLoader.cpp:553-574]().
3. **Parse MIME type** from glTF or infer from file extension [libs/gltfio/src/ResourceLoader.cpp:580-598]().
4. **Check cache** (`BufferTextureCache` or `FilepathTextureCache`) [libs/gltfio/src/ResourceLoader.cpp:633-649]().
5. **If cache miss:**
   - Look up `TextureProvider` for MIME type [libs/gltfio/src/ResourceLoader.cpp:650]().
   - Call `pushTexture(data, size, mimeType, flags)` [libs/gltfio/src/ResourceLoader.cpp:654]().
   - Store result in appropriate cache.
6. **Return** `{Texture*, CacheResult}` enum (FOUND/MISS/NOT_READY/ERROR) [libs/gltfio/src/ResourceLoader.cpp:665]().

**Sources:** [libs/gltfio/src/ResourceLoader.cpp:525-665]()

### TextureProvider Plugins

The `TextureProvider` is an abstract interface for image decoding. Filament provides several standard implementations:

| Provider | Purpose |
|----------|---------|
| `StbProvider` | PNG and JPEG decoding via `stb_image` library [libs/gltfio/src/StbProvider.cpp](). |
| `Ktx2Provider` | KTX2 compressed texture loading and transcoding [libs/gltfio/src/Ktx2Provider.cpp](). |
| `WebpProvider` | WebP image decoding support. |

**Key Methods:**
- `pushTexture`: Queue texture for decoding.
- `updateQueue`: Process completed textures (main thread only).
- `popTexture`: Retrieve next completed `Texture*`.

**Sources:** [libs/gltfio/include/gltfio/TextureProvider.h](), [libs/gltfio/src/ResourceLoader.cpp:461-465]()

---

## Buffer Loading System

### Buffer Upload Flow

`ResourceLoader` handles the final preparation of `VertexBuffer`, `IndexBuffer`, and `MorphTargetBuffer` data.

```mermaid
graph TD
    loadResources["loadResources()"]
    
    loadResources --> loadCgltfBuffers["loadCgltfBuffers()<br/>Decode data URIs"]
    loadCgltfBuffers --> draco["decodeDracoMeshes()<br/>KHR_draco_mesh_compression"]
    draco --> meshopt["decodeMeshoptCompression()<br/>EXT_meshopt_compression"]
    meshopt --> uploadBuffers["uploadBuffers()"]
    
    uploadBuffers --> iterate["Iterate mBufferSlots[]"]
    iterate --> checkSlotType{"Slot type?"}
    
    checkSlotType -->|VertexBuffer| vbCheck{"Requires<br/>conversion?"}
    checkSlotType -->|IndexBuffer| ibCheck{"8-bit indices?"}
    checkSlotType -->|MorphTargetBuffer| mtCheck{"Requires<br/>packing?"}
    
    vbCheck -->|Yes| vbConvert["cgltf_accessor_unpack_floats()<br/>BufferObject::setBuffer()"]
    vbCheck -->|No| vbDirect["BufferObject::setBuffer()<br/>VertexBuffer::setBufferObjectAt()"]
    
    ibCheck -->|Yes| ibConvert["Convert uint8 to uint16<br/>IndexBuffer::setBuffer()"]
    ibCheck -->|No| ibDirect["IndexBuffer::setBuffer()"]
    
    mtCheck -->|Yes| mtUnpack["Unpack floats<br/>MorphTargetBuffer::setPositionsAt()"]
    mtCheck -->|No| mtDirect["MorphTargetBuffer::setPositionsAt()"]
```

**Sources:** [libs/gltfio/src/ResourceLoader.cpp:231-320](), [libs/gltfio/src/ResourceLoader.cpp:431-447]()

### Data Format Conversions

`ResourceLoader` handles several critical format mismatches between glTF and Filament:

- **Type Conversion:** Unpacks non-float types (e.g., 16-bit normalized positions) to float via `cgltf_accessor_unpack_floats` [libs/gltfio/src/ResourceLoader.cpp:251-255]().
- **Index Size:** Converts 8-bit indices to 16-bit, as Filament backends typically require at least 16-bit indices [libs/gltfio/src/ResourceLoader.cpp:286-291]().
- **Morph Target Packing:** Ensures morph target attributes match the expected GPU layout [libs/gltfio/src/ResourceLoader.cpp:305-319]().
- **Skinning Weights:** Optionally normalizes skinning weights to sum to 1.0 for robustness [libs/gltfio/src/ResourceLoader.cpp:161-205]().

---

## Material Binding and Strategies

### Material Providers

`AssetLoader` uses a `MaterialProvider` to create `MaterialInstance` objects. There are two primary strategies:

1. **`JitShaderProvider`**: Generates streamlined GLSL at runtime based on the specific requirements of each glTF material. Requires `libfilamat` [libs/gltfio/src/JitShaderProvider.cpp]().
2. **`UbershaderProvider`**: Uses a small set of pre-compiled "ubershaders" with complex fragment logic to handle various glTF features without runtime compilation [libs/gltfio/src/UbershaderProvider.cpp]().

### Texture Binding

Textures are bound to materials in two stages:
1. **Stage 1 (`AssetLoader`)**: `addTextureBinding` is called to record the intent to bind a specific glTF texture to a material parameter [libs/gltfio/src/FilamentAsset.cpp:107-131]().
2. **Stage 2 (`ResourceLoader`)**: Once the `Texture` is created/loaded, `applyTextureBinding` is called to set the actual `Texture` and `TextureSampler` on the `MaterialInstance` [libs/gltfio/src/FilamentAsset.cpp:133-159]().

**Sources:** [libs/gltfio/include/gltfio/MaterialProvider.h](), [libs/gltfio/src/FFilamentAsset.h:82-87]()

---

## Memory and URI Management

### URI Caching

`ResourceLoader` maintains a `UriDataCache` to store resource data provided by the client via `addResourceData(uri, buffer)` [libs/gltfio/src/ResourceLoader.cpp:107](). This is essential for platforms like Android or WebGL where the loader cannot directly access the filesystem.

- **Eviction**: `evictResourceData()` clears the cache once loading is complete to free CPU memory [libs/gltfio/include/gltfio/ResourceLoader.h:111]().
- **Shared Ownership**: `UploadEvent` and `SourceHandle` (shared pointers) ensure that `cgltf_data` and raw buffers remain valid while the GPU is processing uploads [libs/gltfio/src/ResourceLoader.cpp:116-131]().

### Tangent Generation

If a model lacks tangent data, `ResourceLoader` can compute them using a `TangentsJob`. This is done in parallel across primitives using Filament's `JobSystem` [libs/gltfio/src/ResourceLoader.cpp:680-769]().

**Sources:** [libs/gltfio/src/ResourceLoader.cpp:82-113](), [libs/gltfio/include/gltfio/ResourceLoader.h:79-111]()

---

# Page: Animation and Skinning

# Animation and Skinning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-android/src/main/cpp/IndexBuffer.cpp
- android/filament-android/src/main/cpp/MorphTargetBuffer.cpp
- android/filament-android/src/main/cpp/VertexBuffer.cpp
- android/filament-android/src/main/java/com/google/android/filament/IndexBuffer.java
- android/filament-android/src/main/java/com/google/android/filament/MorphTargetBuffer.java
- android/filament-android/src/main/java/com/google/android/filament/VertexBuffer.java
- android/gltfio-android/src/main/cpp/FilamentAsset.cpp
- android/gltfio-android/src/main/cpp/ResourceLoader.cpp
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/FilamentAsset.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/ResourceLoader.java
- filament/include/filament/BufferObject.h
- filament/include/filament/IndexBuffer.h
- filament/include/filament/MorphTargetBuffer.h
- filament/include/filament/SkinningBuffer.h
- filament/include/filament/VertexBuffer.h
- filament/src/IndexBuffer.cpp
- filament/src/MorphTargetBuffer.cpp
- filament/src/SkinningBuffer.cpp
- filament/src/Stream.cpp
- filament/src/VertexBuffer.cpp
- filament/src/details/BufferObject.cpp
- filament/src/details/IndexBuffer.cpp
- filament/src/details/IndexBuffer.h
- filament/src/details/MorphTargetBuffer.cpp
- filament/src/details/MorphTargetBuffer.h
- filament/src/details/SkinningBuffer.cpp
- filament/src/details/SkinningBuffer.h
- filament/src/details/VertexBuffer.h
- libs/gltfio/include/gltfio/Animator.h
- libs/gltfio/include/gltfio/AssetLoader.h
- libs/gltfio/include/gltfio/FilamentAsset.h
- libs/gltfio/include/gltfio/FilamentInstance.h
- libs/gltfio/include/gltfio/ResourceLoader.h
- libs/gltfio/src/Animator.cpp
- libs/gltfio/src/AssetLoader.cpp
- libs/gltfio/src/FFilamentAsset.h
- libs/gltfio/src/FFilamentInstance.h
- libs/gltfio/src/FilamentAsset.cpp
- libs/gltfio/src/FilamentInstance.cpp
- libs/gltfio/src/ResourceLoader.cpp

</details>



This document describes the animation and skinning systems in Filament's gltfio library, which translate glTF animation, skin, and morph target data into runtime transformations and deformations. This includes the `Animator` class for applying keyframe animations, the skinning system for skeletal deformation, and morph target support for blend shape animation.

For information about loading glTF assets and creating instances, see [glTF Asset Loading Pipeline](#6.1). For resource loading and buffer management, see [Resource Loading and Textures](#6.2).

## Overview

The animation and skinning system provides three primary capabilities:

1.  **Keyframe Animation**: Applying translation, rotation, scale, and morph target weight animations to entity transforms via `Animator::applyAnimation()`.
2.  **Skeletal Skinning**: Computing and applying bone matrices to deform meshes based on joint hierarchies via `Animator::updateBoneMatrices()`.
3.  **Morph Targets**: Blending between base geometry and target geometries using per-vertex displacement vectors stored in `MorphTargetBuffer`.

These systems operate independently but are often used together, such as when animating a skinned character model with facial blend shapes.

**Sources**: [libs/gltfio/include/gltfio/Animator.h:37-52](), [libs/gltfio/src/Animator.cpp:46-89]()

## Core Data Structures

### Animation Representation

glTF animations are represented internally using three key structures that mirror the glTF specification:

| Structure | Purpose | glTF Equivalent |
| :--- | :--- | :--- |
| `Animation` | Container for samplers, channels, and duration | `animation` |
| `Sampler` | Keyframe data with interpolation method | `animation.sampler` |
| `Channel` | Links sampler to target entity and property | `animation.channel` |

```mermaid
graph TB
    subgraph "Animation Data"
        Anim["Animation<br/>(duration, name)"]
        Samp1["Sampler<br/>(times, values,<br/>interpolation)"]
        Samp2["Sampler<br/>(times, values,<br/>interpolation)"]
        Chan1["Channel<br/>(TRANSLATION)"]
        Chan2["Channel<br/>(ROTATION)"]
        Chan3["Channel<br/>(WEIGHTS)"]
    end
    
    subgraph "Target Entities"
        Entity1["Entity (node)"]
        Entity2["Entity (mesh)"]
    end
    
    Anim --> Samp1
    Anim --> Samp2
    Chan1 --> Samp1
    Chan2 --> Samp1
    Chan3 --> Samp2
    Chan1 --> Entity1
    Chan2 --> Entity1
    Chan3 --> Entity2
```

**Sources**: [libs/gltfio/src/Animator.cpp:52-69](), [libs/gltfio/src/Animator.cpp:90-140]()

### Skin Representation

Skins are stored at two levels with different ownership semantics:

**FFilamentAsset::Skin** (Shared across instances):
*   `name`: CString identifier.
*   `inverseBindMatrices`: Inverse bind pose transforms for each joint.

**FFilamentInstance::Skin** (Per-instance):
*   `joints`: Array of entity handles for joint nodes.
*   `targets`: Set of entities influenced by this skin (renderables with bone data).

```mermaid
graph LR
    subgraph "FFilamentAsset"
        AssetSkin["Skin<br/>(name, inverseBindMatrices)"]
    end
    
    subgraph "FFilamentInstance"
        InstSkin["Skin<br/>(joints, targets)"]
        JointEntities["Entity[]<br/>(joint nodes)"]
        TargetEntities["Set&lt;Entity&gt;<br/>(influenced meshes)"]
    end
    
    AssetSkin -.shared.-> InstSkin
    InstSkin --> JointEntities
    InstSkin --> TargetEntities
```

**Sources**: [libs/gltfio/src/FFilamentAsset.h:249-252](), [libs/gltfio/src/FFilamentInstance.h:82-92]()

## Animator Architecture

The `Animator` class bridges glTF animation data and Filament's component managers. It can operate in two modes:

1.  **Primary Animator**: Created from `FilamentAsset`, applies animations to all instances.
2.  **Instance Animator**: Created from `FilamentInstance`, applies animations to a single instance.

```mermaid
graph TB
    subgraph "Animator Creation"
        Asset["FFilamentAsset"]
        Instance["FFilamentInstance"]
        Asset -->|"new Animator(asset, null)"| PrimaryAnim["Primary Animator<br/>(broadcasts to all instances)"]
        Instance -->|"new Animator(asset, instance)"| InstanceAnim["Instance Animator<br/>(single instance)"]
    end
    
    subgraph "Component Managers"
        TrsTransform["TrsTransformManager<br/>(TRS decomposition)"]
        Transform["TransformManager<br/>(local transforms)"]
        Renderable["RenderableManager<br/>(bone matrices,<br/>morph weights)"]
    end
    
    PrimaryAnim --> TrsTransform
    InstanceAnim --> TrsTransform
    TrsTransform --> Transform
    PrimaryAnim --> Renderable
    InstanceAnim --> Renderable
```

**Sources**: [libs/gltfio/src/Animator.cpp:188-239](), [libs/gltfio/include/gltfio/Animator.h:40-96]()

### AnimatorImpl Internal State

The `AnimatorImpl` structure maintains runtime state for animation playback:

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `animations` | `vector<Animation>` | Parsed glTF animation definitions |
| `boneMatrices` | `BoneVector` (vector<mat4f>) | Computed bone transforms for current frame |
| `weights` | `vector<float>` | Computed morph target weights for current frame |
| `crossFade` | `FixedCapacityVector<mat4f>` | Stashed transforms for cross-fade blending |
| `renderableManager` | `RenderableManager*` | For setting bone matrices and morph weights |
| `transformManager` | `TransformManager*` | For updating entity transforms |
| `trsTransformManager` | `TrsTransformManager*` | For decomposed transform access |

**Sources**: [libs/gltfio/src/Animator.cpp:71-88]()

## Animation Application Pipeline

### Keyframe Animation Flow

The `applyAnimation()` method evaluates animation channels at a given time and applies the results to entity transforms:

```mermaid
graph TB
    Start["applyAnimation(animIndex, time)"]
    Start --> OpenTx["transformManager.openLocalTransformTransaction()"]
    OpenTx --> IterChannels["For each Channel in Animation"]
    
    IterChannels --> FindKeys["Find prev/next keyframes<br/>using TimeValues::lower_bound(time)"]
    FindKeys --> ComputeT["Compute interpolant t<br/>t = (time - prevTime) / (nextTime - prevTime)"]
    
    ComputeT --> CheckType{"Channel Type?"}
    
    CheckType -->|TRANSLATION| InterpTrans["Interpolate float3 translation<br/>(LINEAR or CUBIC)"]
    CheckType -->|ROTATION| InterpRot["Interpolate quatf rotation<br/>(SLERP or CUBIC)"]
    CheckType -->|SCALE| InterpScale["Interpolate float3 scale<br/>(LINEAR or CUBIC)"]
    CheckType -->|WEIGHTS| InterpWeights["Interpolate morph weights<br/>(LINEAR or CUBIC)"]
    
    InterpTrans --> SetTrs["trsTransformManager.setTranslation()"]
    InterpRot --> SetTrs
    InterpScale --> SetTrs
    SetTrs --> UpdateTM["transformManager.setTransform()<br/>(from TRS)"]
    
    InterpWeights --> SetWeights["renderableManager.setMorphWeights()"]
    
    UpdateTM --> IterChannels
    SetWeights --> IterChannels
    
    IterChannels --> CommitTx["transformManager.commitLocalTransformTransaction()"]
```

**Interpolation Types**:
*   **LINEAR**: `result = (1-t) * prevValue + t * nextValue`.
*   **STEP**: `result = prevValue` (t ignored).
*   **CUBIC**: Hermite spline using in/out tangents: `cubicSpline(vert0, tang0, vert1, tang1, t)`.

**Sources**: [libs/gltfio/src/Animator.cpp:265-311](), [libs/gltfio/src/Animator.cpp:437-530]()

### Interpolation Mode Details

The `Sampler` structure stores interpolation mode as an enum:

```mermaid
graph LR
    subgraph "glTF Sampler"
        GltfInterp["interpolation:<br/>'LINEAR' | 'STEP' |<br/>'CUBICSPLINE'"]
    end
    
    subgraph "Internal Sampler"
        InternalEnum["enum:<br/>LINEAR = 0<br/>STEP = 1<br/>CUBIC = 2"]
    end
    
    GltfInterp -->|"createSampler()"| InternalEnum
    
    subgraph "Value Layout for CUBIC"
        Layout["For N keyframes:<br/>values[i*3 + 0] = in tangent<br/>values[i*3 + 1] = vertex<br/>values[i*3 + 2] = out tangent"]
    end
    
    InternalEnum -.affects.-> Layout
```

**Sources**: [libs/gltfio/src/Animator.cpp:52-56](), [libs/gltfio/src/Animator.cpp:127-139](), [libs/gltfio/src/Animator.cpp:449-490]()

## Skeletal Skinning System

### Bone Matrix Computation

The `updateBoneMatrices()` method computes final bone transforms by combining joint world transforms with inverse bind matrices:

```mermaid
graph TB
    Start["updateBoneMatrices()"]
    Start --> IterSkins["For each Skin in instance"]
    
    IterSkins --> IterTargets["For each target Entity<br/>in skin.targets"]
    
    IterTargets --> GetRenderable["Get RenderableManager::Instance"]
    GetRenderable --> GetInverse["inverseGlobalTransform =<br/>inverse(targetWorldTransform)"]
    
    GetInverse --> IterJoints["For each joint in skin.joints"]
    
    IterJoints --> ComputeBone["boneMatrix[j] =<br/>inverseGlobalTransform *<br/>jointWorldTransform *<br/>inverseBindMatrix[j]"]
    
    ComputeBone --> IterJoints
    
    IterJoints --> SetBones["renderableManager.setBones(<br/>renderable, boneMatrices, count)"]
    
    SetBones --> IterTargets
    IterTargets --> IterSkins
```

**Matrix Transformation Formula**:
`finalBoneMatrix = M_target^-1 * M_joint_world * M_inverse_bind`

Where:
*   `M_target^-1`: Inverse world transform of the skinned mesh entity.
*   `M_joint_world`: Current world transform of the joint entity.
*   `M_inverse_bind`: Bind-pose inverse transform from glTF skin data.

**Sources**: [libs/gltfio/src/Animator.cpp:548-577](), [libs/gltfio/src/Animator.cpp:326-337]()

### Skin Data Loading

Skins are created during resource loading in two phases:

**Phase 1: Asset Creation** ([libs/gltfio/src/AssetLoader.cpp:454]()):
*   Imports skin structure via `importSkins()`.
*   Links glTF skin nodes to instance entities.

**Phase 2: Resource Loading** ([libs/gltfio/src/ResourceLoader.cpp:191-229]()):
*   `createSkins()` processes inverse bind matrices.
*   Optionally normalizes skinning weights via `normalizeSkinningWeights()`.
*   Copies inverse bind matrices from glTF accessor data.

**Sources**: [libs/gltfio/src/ResourceLoader.cpp:191-229](), [libs/gltfio/src/AssetLoader.cpp:1348-1396]()

### Skinning Weight Normalization

When `ResourceConfiguration::normalizeSkinningWeights` is enabled, the loader ensures that bone weights sum to 1.0 for each vertex:

**Algorithm** ([libs/gltfio/src/ResourceLoader.cpp:161-189]()):
1.  Locate `WEIGHTS_0` attribute accessor.
2.  For each vertex's `float4` weight vector:
    *   Compute `sum = weights->x + weights->y + weights->z + weights->w`.
    *   Divide each component by `sum`.
3.  Write normalized weights back to buffer.

**Sources**: [libs/gltfio/src/ResourceLoader.cpp:161-189](), [libs/gltfio/include/gltfio/ResourceLoader.h:51]()

## Morph Target System

### MorphTargetBuffer Creation

Morph targets (blend shapes) are created during mesh primitive processing. Each primitive tracks morph data using `morphTargetOffset` to handle multiple primitives sharing a `MorphTargetBuffer`.

```mermaid
graph TB
    subgraph "glTF Primitive"
        Prim["cgltf_primitive<br/>(targets_count, targets[])"]
        Target["cgltf_morph_target<br/>(attributes[POSITION, NORMAL, TANGENT])"]
    end
    
    subgraph "Asset Loading"
        CreateRenderable["createRenderable()"]
        CheckMorph{"Has targets?"}
        CreateMTB["MorphTargetBuffer::Builder()<br/>.count(numTargets)<br/>.vertexCount(totalVerts)<br/>.build()"]
    end
    
    subgraph "Resource Loading"
        UploadMorph["Upload morph data<br/>morphTargetBuffer.setPositionsAt(<br/>engine, targetIndex, positions,<br/>count, offset)"]
    end
    
    subgraph "Renderable Setup"
        BuildMorph["builder.morphing(<br/>morphTargetBuffer)<br/>.morphing(0, primIndex,<br/>morphTargetOffset)"]
        SetWeights["renderableManager.setMorphWeights(<br/>renderable, weights, count)"]
    end
    
    Prim --> CreateRenderable
    CreateRenderable --> CheckMorph
    CheckMorph -->|Yes| CreateMTB
    CreateMTB --> BuildMorph
    Target --> UploadMorph
    UploadMorph --> BuildMorph
    BuildMorph --> SetWeights
```

**Sources**: [libs/gltfio/src/AssetLoader.cpp:797-863](), [libs/gltfio/src/ResourceLoader.cpp:286-318](), [libs/gltfio/src/FFilamentAsset.h:99-102]()

### Morph Target Weight Management

Default weights are applied during renderable creation. Weights can be sourced from the glTF node, the glTF mesh, or default to zero.

**Runtime Updates**:
*   Animator applies weight animations via `WEIGHTS` channels.
*   Weights are interpolated using LINEAR or CUBIC interpolation.
*   Applied via `RenderableManager::setMorphWeights()`.

**Sources**: [libs/gltfio/src/AssetLoader.cpp:895-906](), [libs/gltfio/src/Animator.cpp:494-525]()

## Advanced Animation Techniques

### Cross-Fade Blending

The `applyCrossFade()` method enables smooth transitions between animations by stashing current transforms and blending them with a target animation.

```mermaid
graph TB
    Start["applyCrossFade(prevAnimIndex,<br/>prevAnimTime, alpha)"]
    Start --> Stash["stashCrossFade()<br/>(save current transforms)"]
    Stash --> ApplyPrev["applyAnimation(prevAnimIndex,<br/>prevAnimTime)"]
    ApplyPrev --> Blend["applyCrossFade(alpha)"]
    
    subgraph "Blend Process"
        Traverse["Traverse transform hierarchy"]
        Decompose["Decompose both transforms:<br/>T, R, S"]
        Mix["scale = mix(s0, s1, alpha)<br/>rotation = slerp(r0, r1, alpha)<br/>translation = mix(t0, t1, alpha)"]
        Compose["Recompose and set transform"]
    end
    
    Blend --> Traverse
    Traverse --> Decompose
    Decompose --> Mix
    Mix --> Compose
```

**Sources**: [libs/gltfio/src/Animator.cpp:241-245](), [libs/gltfio/src/Animator.cpp:347-401]()

### Bone Matrix Reset

`resetBoneMatrices()` returns all skinned meshes to their bind pose by setting identity matrices for all joints in the instance.

**Sources**: [libs/gltfio/src/Animator.cpp:313-324](), [libs/gltfio/src/Animator.cpp:532-546]()

## Animation Data Loading and Validation

### Animation Validation

Before creating animators, glTF animation data is validated to ensure sampler input/output counts match the target property components.

**Validation Rules** ([libs/gltfio/src/Animator.cpp:163-186]()):
1.  All channels must have valid target nodes.
2.  All channels must have valid samplers.
3.  Keyframe count relationship: `inputCount * components * values = outputCount`.
    *   Where `values = 3` for CUBIC interpolation, `1` otherwise.

**Sources**: [libs/gltfio/src/Animator.cpp:163-186](), [libs/gltfio/src/Animator.cpp:199-206]()

### Channel Creation

Channels are created per-instance, mapping glTF nodes to instance entities via the `mNodeMap`.

```mermaid
graph TB
    subgraph "glTF Animation"
        GltfChannel["cgltf_animation_channel<br/>(target_node, target_path, sampler)"]
    end
    
    subgraph "Instance Mapping"
        NodeMap["instance.mNodeMap<br/>[nodeIndex] → Entity"]
        CheckEntity{"Entity valid?"}
    end
    
    subgraph "Channel Creation"
        CreateChannel["Channel{<br/>sourceData = sampler,<br/>targetEntity = entity,<br/>transformType = path}"]
    end
    
    GltfChannel --> NodeMap
    NodeMap --> CheckEntity
    CheckEntity -->|Yes| CreateChannel
    CheckEntity -->|No| Skip["Skip channel<br/>(warn if verbose)"]
```

**Sources**: [libs/gltfio/src/Animator.cpp:403-435](), [libs/gltfio/src/Animator.cpp:142-161]()

---

# Page: Build System and Cross-Platform Support

# Build System and Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BUILDING.md
- CMakeLists.txt
- android/build.gradle
- android/gradle/gradle-mvn-push.gradle
- android/gradle/wrapper/gradle-wrapper.jar
- android/gradle/wrapper/gradle-wrapper.properties
- android/gradlew
- android/gradlew.bat
- android/samples/README.md
- build.sh
- build/android/build.sh
- build/common/build-common.sh
- build/ios/build.sh
- build/linux/build.sh
- build/mac/build.sh
- build/toolchain-aarch64-linux-android.cmake
- build/toolchain-arm7-linux-android.cmake
- build/toolchain-x86-linux-android.cmake
- build/toolchain-x86_64-linux-android.cmake

</details>



This page documents Filament's CMake-based build system, cross-compilation toolchains, and platform-specific build configurations.

## Build System Overview

Filament uses CMake 3.22.1+ [CMakeLists.txt:4]() with the TNT project defined in [CMakeLists.txt:29](), orchestrating compiler configuration, backend selection, and material compilation. The `build.sh` wrapper script provides platform-specific build logic and simplified command-line flags for common workflows [build.sh:1-118]().

### Build System Architecture

**Diagram: CMake Build System Flow**

```mermaid
graph TD
    buildsh["build.sh<br/>build_desktop_target()"]
    androidBuild["build.sh<br/>build_android()"]
    iosBuild["build.sh<br/>build_ios()"]
    webglBuild["build.sh<br/>build_webgl()"]
    
    cmakeRoot["CMakeLists.txt<br/>project(TNT)"]
    
    toolchainAarch64["build/toolchain-aarch64-linux-android.cmake"]
    toolchainIOS["third_party/clang/ios.cmake"]
    
    generator["CMAKE_GENERATOR<br/>(Ninja/Unix Makefiles/Xcode)"]
    
    addSubdirs["add_subdirectory()"]
    filamentLib["libs/filament/CMakeLists.txt"]
    backendLib["libs/backend/CMakeLists.txt"]
    toolsDir["tools/*/CMakeLists.txt"]
    samplesDir["samples/CMakeLists.txt"]
    
    filamentTarget["add_library(filament)"]
    matcTarget["add_executable(matc)"]
    sampleTarget["add_executable(gltf_viewer)"]
    
    ninjaOut["ninja<br/>out/cmake-{platform}-{type}"]
    
    artifacts["libfilament.a<br/>matc<br/>gltf_viewer.apk"]
    
    buildsh --> cmakeRoot
    androidBuild --> |"CMAKE_TOOLCHAIN_FILE"| toolchainAarch64
    iosBuild --> |"CMAKE_TOOLCHAIN_FILE"| toolchainIOS
    
    toolchainAarch64 --> cmakeRoot
    toolchainIOS --> cmakeRoot
    
    cmakeRoot --> generator
    cmakeRoot --> addSubdirs
    
    addSubdirs --> filamentLib
    addSubdirs --> backendLib
    addSubdirs --> toolsDir
    addSubdirs --> samplesDir
    
    filamentLib --> filamentTarget
    toolsDir --> matcTarget
    samplesDir --> sampleTarget
    
    generator --> ninjaOut
    ninjaOut --> artifacts
```

Sources: [CMakeLists.txt:1-29](), [build.sh:5-118](), [build/toolchain-aarch64-linux-android.cmake:18-63]()

## Supported Platforms and Backends

Filament is designed to work across a wide range of platforms and graphics APIs, making it highly versatile for different deployment environments.

### Platform and Backend Matrix

```mermaid
graph TD
    subgraph "Platforms"
        linuxOS["Linux"]
        macOS["macOS"]
        windowsOS["Windows"]
        androidOS["Android"]
        iOSPlatform["iOS"]
        webPlatform["Web"]
    end

    subgraph "Graphics Backends"
        openglAPI["OpenGL/OpenGL ES"]
        vulkanAPI["Vulkan"]
        metalAPI["Metal"]
        webglAPI["WebGL"]
        webgpuAPI["WebGPU (Experimental)"]
    end

    linuxOS --- openglAPI
    linuxOS --- vulkanAPI
    
    macOS --- openglAPI
    macOS --- metalAPI
    macOS --- vulkanAPI
    
    windowsOS --- openglAPI
    windowsOS --- vulkanAPI
    
    androidOS --- openglAPI
    androidOS --- vulkanAPI
    
    iOSPlatform --- openglAPI
    iOSPlatform --- metalAPI
    
    webPlatform --- webglAPI
    webPlatform --- webgpuAPI
```

Sources: [BUILDING.md:72-83](), [build.sh:36-59]()

### Platforms

| Platform | Supported Backends | Minimum Requirements |
|----------|-------------------|----------------|
| Linux    | OpenGL 4.1+, Vulkan 1.0 | Clang 17.0+, libglu1-mesa-dev [BUILDING.md:98-111]() |
| macOS    | OpenGL 4.1+, Metal, Vulkan | Xcode, macOS 11.0+ [CMakeLists.txt:16]() |
| Windows  | OpenGL 4.1+, Vulkan 1.0 | Visual Studio 2019+, Python 3.7 [BUILDING.md:189-196]() |
| Android  | OpenGL ES 3.0+, Vulkan 1.0 | API 21, NDK 25.1+ [BUILDING.md:14-19]() |
| iOS      | OpenGL ES 3.0+, Metal | iOS 11.0+, Xcode [CMakeLists.txt:39-41]() |
| Web      | WebGL 2.0, WebGPU | EMSDK, Emscripten [BUILDING.md:26]() |

Sources: [BUILDING.md:1-200](), [CMakeLists.txt:13-46]()

## Build Configuration Options

Filament's build system provides extensive configuration via CMake cache variables and `build.sh` flags. For a detailed guide on all flags and their effects, see [Build Configuration and Options](#7.1).

### Core Build Options

| Option | build.sh Flag | CMake Variable | Default | Description |
|--------|---------------|----------------|---------|-------------|
| Platform | `-p` | - | desktop | [desktop\|android\|ios\|wasm\|all] [build.sh:36-38]() |
| Build Type | `release\|debug` | `CMAKE_BUILD_TYPE` | - | Build type selection [build.sh:87-92]() |
| Clean | `-c` | - | OFF | Clean build directories [build.sh:18-19]() |
| Exceptions | `-E` | `FILAMENT_ENABLE_EXCEPTIONS` | ON (OFF for iOS) | Toggle C++ exceptions [CMakeLists.txt:41-46]() |
| LTO | - | `FILAMENT_ENABLE_LTO` | OFF | Link-time optimizations [CMakeLists.txt:50]() |
| Arena Size | - | `FILAMENT_PER_RENDER_PASS_ARENA_SIZE_IN_MB` | 3 | Memory arena sizing [CMakeLists.txt:93-95]() |

Sources: [build.sh:8-118](), [CMakeLists.txt:34-115]()

## Cross-Compilation and Tool Management

Filament uses a "host tools" strategy where native executables (like `matc` and `resgen`) are built first on the host machine to process assets for the target platform. For details on toolchains and split-build strategies, see [Cross-Compilation and Tool Management](#7.2).

### Android Cross-Compilation Flow

Android builds utilize specific toolchain files (e.g., `build/toolchain-aarch64-linux-android.cmake`) to configure the Clang cross-compiler from the NDK [build/toolchain-aarch64-linux-android.cmake:48-62]().

**Diagram: Android Build Pipeline**

```mermaid
graph TD
    subgraph "Phase 1: Host Tools"
        hostTools["build.sh -y release"]
        matc["matc (Host)"]
        resgen["resgen (Host)"]
    end
    
    subgraph "Phase 2: Native Libraries (NDK)"
        toolchain["toolchain-aarch64-linux-android.cmake"]
        nativeBuild["cmake -DCMAKE_TOOLCHAIN_FILE"]
        libfilament["libfilament.so (Target)"]
    end
    
    subgraph "Phase 3: Android SDK"
        gradle["android/build.gradle"]
        aar["filament-android.aar"]
    end
    
    hostTools --> matc
    hostTools --> resgen
    matc --> nativeBuild
    toolchain --> nativeBuild
    nativeBuild --> libfilament
    libfilament --> gradle
    gradle --> aar
```

Sources: [build.sh:5-7](), [build/toolchain-aarch64-linux-android.cmake:17-62](), [android/build.gradle:131-143]()

## Asset Processing Pipeline

The build system integrates several custom tools to process materials, textures, and meshes into optimized binary formats. For a deep dive into the processing pipeline, see [Asset Processing Pipeline](#7.3).

| Tool | Purpose | Source File |
|------|---------|-------------|
| `matc` | Material compiler (GLSL to SPIR-V/Metal/ESSL) | [build.sh:5]() |
| `cmgen` | Image-based lighting (IBL) generator | [build.sh:5]() |
| `resgen` | Resource to C++ header generator | [build.sh:5]() |
| `mipgen` | Mipmap generator for textures | [build.sh:6]() |
| `filamesh` | Mesh converter for optimized loading | [build.sh:5]() |

Sources: [build.sh:5-6](), [BUILDING.md:66-69]()

## Platform Integration

Once built, Filament must be integrated into the target application environment. This varies significantly between Android (AAR/Gradle), iOS (XCFrameworks/CocoaPods), and Web (WASM/NPM).

- For WebAssembly and JavaScript integration, see [Web and JavaScript Integration](#8.1).
- For Android Gradle and JNI details, see [Android Integration](#8.2).
- For iOS CocoaPods and Metal setup, see [iOS Integration](#8.3).

Sources: [android/build.gradle:1-58](), [android/samples/README.md:83-92](), [BUILDING.md:176-185]()

---

# Page: Build Configuration and Options

# Build Configuration and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/actions/get-commit-msg/action.yml
- .github/actions/linux-prereq/action.yml
- .github/actions/renderdiff-generate/action.yml
- .github/workflows/postsubmit-main.yml
- .github/workflows/postsubmit.yml
- .github/workflows/presubmit.yml
- .github/workflows/release.yml
- BUILDING.md
- CMakeLists.txt
- android/build.gradle
- android/gradle/gradle-mvn-push.gradle
- android/gradle/wrapper/gradle-wrapper.jar
- android/gradle/wrapper/gradle-wrapper.properties
- android/gradlew
- android/gradlew.bat
- android/samples/README.md
- build.sh
- build/android/build.sh
- build/common/build-common.sh
- build/common/get-emscripten.sh
- build/common/get-mesa.sh
- build/common/versions
- build/ios/build.sh
- build/linux/build.sh
- build/mac/build.sh
- build/windows/build-github.bat
- filament/backend/include/backend/platforms/PlatformOSMesa.h
- filament/backend/src/opengl/platforms/PlatformOSMesa.cpp
- libs/bluegl/CMakeLists.txt
- test/backend/test.sh
- test/check-headers/test.sh
- test/check-metal-shaders/test.sh
- test/renderdiff/src/commit_msg.py
- test/sizeguard/dump_artifact_size.py
- third_party/abseil/absl/base/config.h
- third_party/abseil/tnt/CMakeLists.txt
- third_party/abseil/tnt/README.md
- third_party/abseil/tnt/dummy.c
- third_party/getopt/CMakeLists.txt

</details>



This document describes the build configuration system for Filament, including CMake options, the `build.sh` wrapper script, platform-specific settings, and backend selection. It covers how to configure builds for different platforms (desktop, Android, iOS, WebGL), select graphics backends (OpenGL, Vulkan, Metal, WebGPU), and enable various feature flags.

For information about cross-compilation workflows and asset processing tools, see [7.2 Cross-Compilation and Tool Management]() and [7.3 Asset Processing Pipeline](). For platform-specific integration details, see [8 Platform Integration]().

## Build System Architecture

Filament uses CMake as its primary build system generator, supporting multiple generators including Ninja (default) and Unix Makefiles [CMakeLists.txt:4-9](). The build system provides two primary interfaces: direct CMake invocation for advanced users, and the `build.sh` convenience script that wraps CMake with sensible defaults [build.sh:8-118]().

### Build System Components

```mermaid
graph TD
    User["User / CI System"]
    BuildScript["build.sh<br/>(Convenience Wrapper)"]
    CMakeLists["CMakeLists.txt<br/>(Main Configuration)"]
    PlatformCMake["Platform Toolchains<br/>(third_party/clang/*.cmake)"]
    Generator["Build Generator<br/>(Ninja/Make)"]
    Output["Build Artifacts<br/>(out/)"]
    
    User -->|"Options (-p, -q, etc.)"| BuildScript
    User -->|"Direct Configuration"| CMakeLists
    BuildScript -->|"Configures"| CMakeLists
    CMakeLists -->|"Includes"| PlatformCMake
    CMakeLists -->|"Generates"| Generator
    Generator -->|"Builds"| Output
    
    BuildScript -.->|"Sets MATC_BASE_FLAGS"| CMakeLists
    BuildScript -.->|"Sets IMPORT_EXECUTABLES_DIR"| CMakeLists
```

**Sources:** [CMakeLists.txt:1-29](), [build.sh:1-118]()

The `build.sh` script at the repository root provides a simplified interface that:
- Validates build dependencies (CMake, Ninja, compilers) [build.sh:161-170]().
- Configures platform-specific toolchains [build.sh:345-412]().
- Sets up material compilation flags [build.sh:254-283]().
- Manages cross-compilation workflows for Android, iOS, and WebGL [build.sh:4-7]().
- Handles installation and archive generation [build.sh:103-111]().

**Sources:** [build.sh:4-118](), [build.sh:161-170](), [build.sh:345-412]()

## CMake Options Reference

### Core Build Options

The main CMake configuration file defines boolean options that control which features and backends are included in the build:

| Option | Default | Description |
|--------|---------|-------------|
| `FILAMENT_ENABLE_LTO` | OFF | Enable link-time optimizations if supported [CMakeLists.txt:50]() |
| `FILAMENT_SKIP_SAMPLES` | OFF | Don't build sample applications [CMakeLists.txt:51]() |
| `FILAMENT_ENABLE_FGVIEWER` | OFF | Enable the frame graph viewer [CMakeLists.txt:75]() |
| `FILAMENT_ENABLE_MATDBG` | OFF | Enable material debugger server [build.sh:24-25]() |
| `FILAMENT_DISABLE_GTAO` | OFF | Disable Ground Truth Ambient Occlusion [CMakeLists.txt:85]() |
| `FILAMENT_ENABLE_EXCEPTIONS` | ON/OFF | Enable C++ exceptions (OFF by default on iOS) [CMakeLists.txt:41-46]() |
| `FILAMENT_ENABLE_RTTI` | OFF | Enable C++ RTTI [CMakeLists.txt:48]() |

**Sources:** [CMakeLists.txt:32-87](), [BUILDING.md:70-85]()

### Graphics Backend Selection

```mermaid
graph LR
    subgraph "Backend Configuration"
        OpenGL["FILAMENT_SUPPORTS_OPENGL<br/>Default: ON"]
        Vulkan["FILAMENT_SUPPORTS_VULKAN<br/>Default: ON"]
        Metal["FILAMENT_SUPPORTS_METAL<br/>Default: ON (Apple)"]
        WebGPU["FILAMENT_SUPPORTS_WEBGPU<br/>Default: OFF"]
    end
    
    subgraph "Code Entity Space"
        Define1["FILAMENT_SUPPORTS_OPENGL<br/>(preprocessor)"]
        Define2["FILAMENT_DRIVER_SUPPORTS_VULKAN<br/>(preprocessor)"]
        Define3["FILAMENT_SUPPORTS_METAL<br/>(preprocessor)"]
        Define4["FILAMENT_SUPPORTS_WEBGPU<br/>(preprocessor)"]
    end
    
    OpenGL -->|"add_definitions"| Define1
    Vulkan -->|"add_definitions"| Define2
    Metal -->|"add_definitions"| Define3
    WebGPU -->|"add_definitions"| Define4
```

**Sources:** [BUILDING.md:75-79](), [android/build.gradle:138-139]()

The backend selection is platform-specific:
- **Desktop (Linux/macOS/Windows):** OpenGL and Vulkan enabled by default [BUILDING.md:119-123](). Metal is enabled on macOS [BUILDING.md:77]().
- **Android:** OpenGL and Vulkan enabled by default (controlled via `-v` flag in `build.sh` or `exclude-vulkan` in Gradle) [build.sh:45-46](), [android/build.gradle:138]().
- **iOS:** Metal is the primary backend [BUILDING.md:178-185]().
- **WebGL:** OpenGL ES 3.0 only [BUILDING.md:357-360]().

**Sources:** [BUILDING.md:75-79](), [build.sh:45-46](), [android/build.gradle:138-139]()

### Platform Detection and Configuration

```mermaid
graph TD
    CMakeStart["CMake Configuration Start"]
    
    PlatformCheck{"Platform Check"}
    
    Linux["Linux Build"]
    Android["Android Build"]
    IOS["iOS Build"]
    WebGL["WebGL Build"]
    Windows["Windows Build"]
    Apple["Apple Build"]
    
    LinuxOpts["FILAMENT_SUPPORTS_XCB<br/>FILAMENT_SUPPORTS_XLIB<br/>FILAMENT_SUPPORTS_WAYLAND"]
    AndroidOpts["FILAMENT_NDK_VERSION<br/>ANDROID_STL=c++_static"]
    IOSOpts["CMAKE_OSX_DEPLOYMENT_TARGET<br/>Exceptions=OFF"]
    WebGLOpts["EMSDK<br/>FILAMENT_SKIP_SAMPLES=ON"]
    WindowsOpts["USE_STATIC_CRT<br/>MSVC Flags"]
    AppleOpts["CMAKE_OSX_DEPLOYMENT_TARGET"]
    
    CMakeStart --> PlatformCheck
    PlatformCheck -->|"Linux"| Linux
    PlatformCheck -->|"Android"| Android
    PlatformCheck -->|"iOS"| IOS
    PlatformCheck -->|"Web"| WebGL
    PlatformCheck -->|"Win32"| Windows
    PlatformCheck -->|"Apple"| Apple
    
    Linux --> LinuxOpts
    Android --> AndroidOpts
    IOS --> IOSOpts
    WebGL --> WebGLOpts
    Windows --> WindowsOpts
    Apple --> AppleOpts
```

**Sources:** [CMakeLists.txt:14-29](), [CMakeLists.txt:53-63](), [android/build.gradle:131-143]()

## Build Script Options (build.sh)

The `build.sh` script provides command-line flags that configure CMake options and control the build process:

### Platform Selection

```bash
./build.sh -p <platform> [build_type]
```

| Platform | Description | Host Tools Required |
|----------|-------------|---------------------|
| `desktop` | Native desktop build (default) [build.sh:38]() | No |
| `android` | Android build for specified ABIs [build.sh:40-42]() | Yes (`MOBILE_HOST_TOOLS`) [build.sh:5]() |
| `ios` | iOS build (arm64 + optional simulator) [build.sh:52-53]() | Yes (`MOBILE_HOST_TOOLS`) [build.sh:5]() |
| `wasm` | WebAssembly/WebGL build [build.sh:37]() | Yes (`WEB_HOST_TOOLS`) [build.sh:6]() |

**Sources:** [build.sh:4-6](), [build.sh:36-53]()

### ABI Selection (Android)

```bash
./build.sh -p android -q <abi1,abi2,...> release
```

Available ABIs: `armeabi-v7a`, `arm64-v8a`, `x86`, `x86_64`, `all` [build.sh:41-42]().
This sets the `ANDROID_ABIS` variable used in the Gradle build process [android/build.gradle:92-99]().

**Sources:** [build.sh:40-42](), [android/build.gradle:92-99]()

### Common Build Options

| Flag | Variable Set | Description |
|------|--------------|-------------|
| `-c` | Clean build | Clean build directories before building [build.sh:18-19]() |
| `-i` | Install | Install build output to `out/` [build.sh:32-33]() |
| `-a` | Archive | Generate .tgz build archives (implies `-i`) [build.sh:16-17]() |
| `-m` | Make | Compile with `make` instead of `ninja` [build.sh:34-35]() |
| `-f` | Force CMake | Always invoke CMake before incremental builds [build.sh:28-29]() |
| `-l` | Universal | Build universal libraries/frameworks (iOS/macOS) [build.sh:55-58]() |

**Sources:** [build.sh:13-63]()

### Feature Flags

| Flag | CMake Option | Description |
|------|--------------|-------------|
| `-d` | `FILAMENT_ENABLE_MATDBG` | Enable material debugger [build.sh:24-25]() |
| `-t` | `FILAMENT_ENABLE_FGVIEWER` | Enable frame graph viewer [build.sh:26-27]() |
| `-g` | `FILAMENT_DISABLE_MATOPT` | Disable material shader optimization [build.sh:30-31]() |
| `-v` | `FILAMENT_SUPPORTS_VULKAN=OFF` | Exclude Vulkan from Android builds [build.sh:45-46]() |
| `-W` | `FILAMENT_SUPPORTS_WEBGPU=ON` | Include WebGPU support [build.sh:49-50]() |
| `-b` | `FILAMENT_ENABLE_ASAN_UBSAN` | Enable ASAN/UBSAN sanitizers [build.sh:63-65]() |
| `-V` | `FILAMENT_ENABLE_COVERAGE` | Enable LLVM code coverage [build.sh:66-68]() |
| `-P` | `ENABLE_PERFETTO` | Enable Perfetto traces on Android [build.sh:80-81]() |

**Sources:** [build.sh:24-81](), [android/build.gradle:138-142]()

## Memory Arena Configuration

Filament provides tunable memory arena sizes via CMake cache variables to optimize for specific hardware or scene complexity:

| Variable | Default (MB) | Description |
|----------|--------------|-------------|
| `FILAMENT_PER_RENDER_PASS_ARENA_SIZE_IN_MB` | 3 | Per render pass arena size [CMakeLists.txt:93]() |
| `FILAMENT_PER_FRAME_COMMANDS_SIZE_IN_MB` | 2 | Size of the high-level draw commands buffer [CMakeLists.txt:97]() |
| `FILAMENT_MIN_COMMAND_BUFFERS_SIZE_IN_MB` | 2 | Size of the command-stream buffer [CMakeLists.txt:101]() |
| `FILAMENT_OPENGL_HANDLE_ARENA_SIZE_IN_MB` | 4 | Size of the OpenGL handle arena [CMakeLists.txt:105]() |
| `FILAMENT_METAL_HANDLE_ARENA_SIZE_IN_MB` | 8 | Size of the Metal handle arena [CMakeLists.txt:109]() |

**Sources:** [CMakeLists.txt:93-111]()

## Android Build Configuration

Android builds use a two-tier system: CMake for native code and Gradle for packaging.

### Android CMake Arguments

The `android/build.gradle` file constructs CMake arguments passed to the NDK toolchain:

```groovy
ext.cmakeArgs = [
    "--no-warn-unused-cli",
    "-DANDROID_PIE=ON",
    "-DANDROID_PLATFORM=21",
    "-DANDROID_STL=c++_static",
    "-DFILAMENT_DIST_DIR=${filamentPath}",
    "-DFILAMENT_SUPPORTS_VULKAN=${excludeVulkan ? 'OFF' : 'ON'}",
    "-DFILAMENT_SUPPORTS_WEBGPU=${includeWebGPU ? 'ON' : 'OFF'}",
    "-DFILAMENT_ENABLE_FGVIEWER=${fgviewer ? 'ON' : 'OFF'}",
    "-DFILAMENT_ENABLE_MATDBG=${matdbg ? 'ON' : 'OFF'}",
    "-DFILAMENT_DISABLE_MATOPT=${matnopt ? 'ON' : 'OFF'}"
]
```

**Sources:** [android/build.gradle:131-143]()

### Gradle Properties

Gradle build properties control Android-specific configuration:

| Property | Description |
|----------|-------------|
| `com.google.android.filament.dist-dir` | Path to the Filament distribution directory [android/build.gradle:3-5]() |
| `com.google.android.filament.tools-dir` | Path to the desktop tools (matc, etc.) [android/build.gradle:7-9]() |
| `com.google.android.filament.abis` | List of supported ABIs (arm64-v8a, x86_64, etc.) [android/build.gradle:29-32]() |
| `com.google.android.filament.exclude-vulkan` | Exclude Vulkan support [android/build.gradle:11-12]() |
| `com.google.android.filament.matdbg` | Enable matdbg [android/build.gradle:20-21]() |

**Sources:** [android/build.gradle:1-37]()

## GitHub CI/CD Workflows

Filament utilizes GitHub Actions for continuous integration and release management.

### CI Workflow Structure

```mermaid
graph TD
    Trigger["Push / PR to main"]
    
    subgraph "Presubmit CI"
        Verify["check-verification"]
        Mac["build-desktop-mac"]
        Linux["build-desktop-linux"]
        Windows["build-windows"]
        Android["build-android"]
        IOS["build-ios"]
        Web["build-web"]
    end
    
    Trigger --> Verify
    Verify --> Mac & Linux & Windows & Android & IOS & Web
    
    subgraph "Code Quality"
        Tests["Run Unit Tests"]
        Size["Check Artifact Sizes"]
        Headers["Test Public Headers"]
    end
    
    Linux --> Tests
    Linux --> Headers
    Android --> Size
```

**Sources:** [.github/workflows/presubmit.yml:1-216]()

### Workflow Definitions

- **Presubmit CI (`presubmit.yml`):** Runs on every PR. Includes artifact size guarding for Android (`dump_artifact_size.py`) and public header validation [presubmit.yml:157-166](), [presubmit.yml:93-98]().
- **Postsubmit CI (`postsubmit.yml`):** Runs on merges to `main`. Performs full "continuous" builds for all platforms and uploads artifacts [postsubmit.yml:1-110]().
- **Release Workflow (`release.yml`):** Triggered by tag creation or manual dispatch. Builds optimized binaries, generates `.tgz` archives, and uploads them to the GitHub Release [release.yml:1-30]().

**Sources:** [.github/workflows/presubmit.yml:1-216](), [.github/workflows/postsubmit.yml:1-110](), [.github/workflows/release.yml:1-30]()

## OSMesa and Headless Rendering

For headless environments (e.g., software rasterization in CI), Filament supports OSMesa:

- **Option:** `FILAMENT_SUPPORTS_OSMESA` [CMakeLists.txt:73]()
- **Path:** `FILAMENT_OSMESA_PATH` specifies the location of OSMesa headers and libraries [CMakeLists.txt:117-119]().
- **Implementation:** Handled by `PlatformOSMesa.cpp` which creates an offscreen GL context [filament/backend/src/opengl/platforms/PlatformOSMesa.cpp:24-40]().

**Sources:** [CMakeLists.txt:73-119](), [filament/backend/src/opengl/platforms/PlatformOSMesa.cpp:24-40](), [build.sh:74-76]()

## Stereoscopic Rendering Configuration

Filament supports multiple stereoscopic rendering techniques, primarily configured for samples:

- **Flag:** `-S <type>` in `build.sh` [build.sh:77-79]().
- **Types:** `instanced` or `multiview` [build.sh:78]().
- **CMake Variable:** `FILAMENT_ENABLE_MULTIVIEW` [CMakeLists.txt:71]().

When `instanced` or `multiview` is selected, the build system configures the shader variants to include stereoscopic support [build.sh:77-79]().

**Sources:** [build.sh:77-79](), [CMakeLists.txt:71]()

---

# Page: Cross-Compilation and Tool Management

# Cross-Compilation and Tool Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BUILDING.md
- CMakeLists.txt
- android/build.gradle
- android/filamat-android/build.gradle
- android/filament-android/build.gradle
- android/filament-utils-android/build.gradle
- android/gltfio-android/build.gradle
- android/gradle/gradle-mvn-push.gradle
- android/gradle/wrapper/gradle-wrapper.jar
- android/gradle/wrapper/gradle-wrapper.properties
- android/gradlew
- android/gradlew.bat
- android/samples/README.md
- build.sh
- build/android/build.sh
- build/common/build-common.sh
- build/ios/build.sh
- build/linux/build.sh
- build/mac/build.sh
- build/toolchain-aarch64-linux-android.cmake
- build/toolchain-arm7-linux-android.cmake
- build/toolchain-x86-linux-android.cmake
- build/toolchain-x86_64-linux-android.cmake

</details>



## Overview

This document explains Filament's cross-compilation system and the management of host-side build tools. When building Filament for platforms other than the host platform (Android, iOS, WebGL), or when using special build configurations (ASAN/UBSAN), Filament employs a two-phase build strategy where native host tools are built first, then used to process assets during the target platform build.

For general build configuration options, see Build Configuration and Options. For details on the asset processing tools themselves, see Asset Processing Pipeline.

## Host Tools and Asset Processing

### Required Host Tools

Filament requires several native executables to process assets during the build:

| Tool | Purpose | Required For |
|------|---------|--------------|
| `matc` | Material compiler - compiles `.mat` files to `.filamat` | All platforms [build.sh:5]() |
| `resgen` | Resource generator - packages binary assets | All platforms [build.sh:5]() |
| `cmgen` | IBL environment map generator | All platforms [build.sh:5]() |
| `filamesh` | Mesh file converter | All platforms [build.sh:5]() |
| `uberz` | Archive tool for resource packaging | All platforms [build.sh:5]() |
| `mipgen` | Mipmap generator for textures | WebGL [build.sh:6]() |
| `glslminifier` | Minifies GLSL for web | WebGL [build.sh:6]() |

These tools must run natively on the build host (e.g., x86_64 Linux or macOS) even when the target is a different architecture or platform (e.g., ARM64 Android).

**Sources:** [build.sh:4-7](), [CMakeLists.txt:758-813]()

### Two-Phase Build Strategy

```mermaid
graph TB
    subgraph "Phase 1: Host Tools Build"
        HostCMake["CMake Configure<br/>(Host Platform)"]
        HostBuild["Compile Host Tools<br/>(matc, resgen, etc.)"]
        HostInstall["Export Tools<br/>(ImportExecutables.cmake)"]
    end
    
    subgraph "Phase 2: Target Build"
        TargetCMake["CMake Configure<br/>(Target Platform)"]
        ImportTools["Import Host Tools<br/>(include ImportExecutables)"]
        ProcessAssets["Process Assets<br/>(run matc, resgen, etc.)"]
        TargetBuild["Compile Target Libraries"]
    end
    
    HostCMake --> HostBuild
    HostBuild --> HostInstall
    HostInstall --> TargetCMake
    TargetCMake --> ImportTools
    ImportTools --> ProcessAssets
    ProcessAssets --> TargetBuild
```

**Diagram: Cross-Compilation Two-Phase Build**

The build system ensures host tools are available before attempting to build target-specific code that depends on them. For mobile platforms, `build.sh` invokes `build_desktop` first to satisfy tool dependencies [build.sh:514-518]().

**Sources:** [build.sh:413-433](), [build.sh:509-537](), [build.sh:721-728]()

## CMake Import/Export Mechanism

### CMake Variables

The cross-compilation system uses several CMake variables to coordinate the import and export of prebuilt tools:

```mermaid
graph TD
    subgraph "CMake Variables"
        CrossCompiling["CMAKE_CROSSCOMPILING<br/>(Set by CMake)"]
        ImportDir["IMPORT_EXECUTABLES_DIR<br/>(Client-provided path)"]
        ImportFile["IMPORT_EXECUTABLES<br/>(Generated .cmake file)"]
        ExportDir["FILAMENT_EXPORT_PREBUILT_EXECUTABLES_DIR<br/>(Client-provided path)"]
        ImportPrebuiltDir["FILAMENT_IMPORT_PREBUILT_EXECUTABLES_DIR<br/>(Client-provided path)"]
    end
    
    subgraph "Build Scenarios"
        Scenario1["Cross-Compilation<br/>(Android, iOS, WebGL)"]
        Scenario2["Split Build<br/>(ASAN, UBSAN)"]
    end
    
    subgraph "Generated Files"
        GenFile["ImportExecutables-Release.cmake<br/>or<br/>ImportExecutables-Prebuilt.cmake"]
    end
    
    CrossCompiling -.-> Scenario1
    ExportDir -.-> Scenario2
    ImportPrebuiltDir -.-> Scenario2
    
    Scenario1 --> ImportDir
    Scenario2 --> ExportDir
    Scenario2 --> ImportPrebuiltDir
    
    ImportDir --> ImportFile
    ExportDir --> ImportFile
    ImportPrebuiltDir --> ImportFile
    
    ImportFile --> GenFile
```

**Diagram: CMake Variable Flow for Tool Management**

The system determines which variables to use based on the build scenario:
- **Cross-compilation**: Uses `IMPORT_EXECUTABLES_DIR` for both export and import phases [CMakeLists.txt:774]().
- **Split builds**: Uses `FILAMENT_EXPORT_PREBUILT_EXECUTABLES_DIR` for export phase and `FILAMENT_IMPORT_PREBUILT_EXECUTABLES_DIR` for import phase [CMakeLists.txt:794-812]().

**Sources:** [CMakeLists.txt:758-813]()

### ImportExecutables Files

The host tools build generates an `ImportExecutables-*.cmake` file that defines CMake imported targets for each tool. When the target build includes this file, it gains access to the host-built tools as if they were normal CMake targets, allowing `add_custom_command` directives to reference them [samples/CMakeLists.txt:51-53]().

**Sources:** [CMakeLists.txt:804-813](), [samples/CMakeLists.txt:51-53]()

## Platform-Specific Cross-Compilation

### Android Build Flow

```mermaid
graph TD
    StartAndroid["build.sh -p android"]
    CheckNDK["Verify ANDROID_HOME<br/>and NDK version"]
    BuildDesktop["build_desktop()<br/>(Host tools only)"]
    CopyTools["Copy tools to<br/>out/debug/filament/bin"]
    
    subgraph "Per-ABI Build"
        ABI1["cmake -DCMAKE_TOOLCHAIN_FILE=<br/>toolchain-aarch64-linux-android.cmake"]
        ABI2["cmake -DCMAKE_TOOLCHAIN_FILE=<br/>toolchain-arm7-linux-android.cmake"]
        ABI3["cmake -DCMAKE_TOOLCHAIN_FILE=<br/>toolchain-x86_64-linux-android.cmake"]
        ABI4["cmake -DCMAKE_TOOLCHAIN_FILE=<br/>toolchain-x86-linux-android.cmake"]
    end
    
    GradleBuild["gradlew assembleRelease<br/>(Build AAR)"]
    
    StartAndroid --> CheckNDK
    CheckNDK --> BuildDesktop
    BuildDesktop --> CopyTools
    CopyTools --> ABI1
    CopyTools --> ABI2
    CopyTools --> ABI3
    CopyTools --> ABI4
    ABI1 --> GradleBuild
    ABI2 --> GradleBuild
    ABI3 --> GradleBuild
    ABI4 --> GradleBuild
```

**Diagram: Android Cross-Compilation Flow**

The Android build process validates the NDK version against `android/build.gradle` [build/android/build.sh:24-26](). It then builds for each selected ABI using specific toolchain files.

**Sources:** [build.sh:509-666](), [build/android/build.sh:41-53](), [android/build.gradle:109]()

#### Android Toolchain Files

Each Android ABI has a dedicated toolchain file, such as `build/toolchain-arm7-linux-android.cmake`. These files:
- Set `CMAKE_SYSTEM_NAME` to `Linux` [build/toolchain-arm7-linux-android.cmake:18]().
- Set the `API_LEVEL` (defaulting to 21) [build/toolchain-arm7-linux-android.cmake:24]().
- Locate the NDK-provided Clang compiler [build/toolchain-arm7-linux-android.cmake:59-60]().
- Configure architecture-specific flags (e.g., `-march=armv7-a -mfpu=neon-vfpv4`) [build/toolchain-arm7-linux-android.cmake:91]().

**Sources:** [build/toolchain-arm7-linux-android.cmake:1-105](), [build.sh:444-460]()

#### Gradle Integration

The Android Gradle build receives configuration through properties defined in the root `android/build.gradle`:

| Gradle Property | Purpose | Code Entity |
|----------------|---------|-------------|
| `com.google.android.filament.dist-dir` | Path to CMake install directory | `filamentPath` [android/build.gradle:65]() |
| `com.google.android.filament.abis` | List of ABIs to build | `abis` [android/build.gradle:92]() |
| `com.google.android.filament.exclude-vulkan` | Disable Vulkan support | `excludeVulkan` [android/build.gradle:72]() |
| `com.google.android.filament.matdbg` | Enable material debugger | `matdbg` [android/build.gradle:84]() |

**Sources:** [android/build.gradle:1-143]()

### iOS Build Flow

iOS builds use the `third_party/clang/ios.cmake` toolchain file [CMakeLists.txt:13](). The build script can generate XCFrameworks for devices and simulators using the `-l` and `-s` flags [build.sh:56-57]().

**Sources:** [build.sh:721-768](), [build/ios/build.sh:1-19](), [CMakeLists.txt:13-17]()

### WebGL Build Flow

WebGL builds require the `EMSDK` environment variable [BUILDING.md:26](). The build process always uses a Release build for host tools to ensure efficient asset processing [build.sh:417-418]().

**Sources:** [build.sh:414-433](), [build/web/build.sh:1-12](), [BUILDING.md:357-401]()

## Split Build System

### Use Cases for Split Builds

Split builds separate tool compilation from main project compilation using the `-y` flag [build.sh:83](). This is useful for:
- **ASAN/UBSAN**: Enabling sanitizers for the engine but using optimized tools [build.sh:64-65]().
- **Tool Persistence**: Keeping prebuilt tools across multiple target builds [build.sh:84-85]().

**Sources:** [build.sh:64-85](), [CMakeLists.txt:761-790]()

### Split Build Workflow

```mermaid
graph TD
    StartSplit["build.sh -y release"]
    
    subgraph "Export Phase"
        ExportCMake["cmake -DFILAMENT_EXPORT_PREBUILT_EXECUTABLES_DIR=<br/>out/prebuilt-tools-release"]
        BuildTools["ninja matc resgen cmgen filamesh uberz"]
        GenExport["Generate ImportExecutables-Prebuilt.cmake"]
    end
    
    subgraph "Import Phase"
        MainBuild["build.sh release<br/>(normal build)"]
        ImportCMake["cmake -DFILAMENT_IMPORT_PREBUILT_EXECUTABLES_DIR=<br/>out/prebuilt-tools-release"]
        UseTools["Include ImportExecutables-Prebuilt.cmake"]
        CompileFilament["Build Filament libraries"]
    end
    
    StartSplit --> ExportCMake
    ExportCMake --> BuildTools
    BuildTools --> GenExport
    GenExport --> MainBuild
    MainBuild --> ImportCMake
    ImportCMake --> UseTools
    UseTools --> CompileFilament
```

**Diagram: Split Build Workflow**

**Sources:** [build.sh:254-283](), [CMakeLists.txt:794-812]()

## Continuous Integration

### CI Build Scripts

The repository includes specialized CI build scripts that leverage `build-common.sh` [build/common/build-common.sh:1]().

| Script | Purpose |
|--------|---------|
| `build/android/build.sh` | Orchestrates multi-ABI Android builds [build/android/build.sh:41]() |
| `build/common/ci-check.sh` | Validates environment for CI [build/android/build.sh:3]() |
| `build/common/versions` | Centralized version tracking for NDK and tools [build/android/build.sh:22]() |

**Sources:** [build/common/build-common.sh:1-65](), [build/android/build.sh:1-57]()

### Target Types

The `build-common.sh` script defines logic for different CI targets like `presubmit`, `continuous`, and `presubmit-with-test` [build/common/build-common.sh:33-64]().

**Sources:** [build/common/build-common.sh:18-65]()

---

# Page: Asset Processing Pipeline

# Asset Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BUILDING.md
- CMakeLists.txt
- android/build.gradle
- android/gradle/gradle-mvn-push.gradle
- android/gradle/wrapper/gradle-wrapper.jar
- android/gradle/wrapper/gradle-wrapper.properties
- android/gradlew
- android/gradlew.bat
- android/samples/README.md
- build.sh
- build/android/build.sh
- build/common/build-common.sh
- build/ios/build.sh
- build/linux/build.sh
- build/mac/build.sh
- filament/backend/src/metal/MetalResourceTracker.cpp
- filament/backend/src/metal/MetalResourceTracker.h
- libs/bluegl/tests/OpenGLSupport.cpp
- libs/ibl/CMakeLists.txt
- libs/ibl/include/ibl/Cubemap.h
- libs/ibl/include/ibl/CubemapIBL.h
- libs/ibl/include/ibl/CubemapSH.h
- libs/ibl/include/ibl/CubemapUtils.h
- libs/ibl/include/ibl/Image.h
- libs/ibl/include/ibl/utilities.h
- libs/ibl/src/Cubemap.cpp
- libs/ibl/src/CubemapIBL.cpp
- libs/ibl/src/CubemapSH.cpp
- libs/ibl/src/CubemapUtils.cpp
- libs/ibl/src/Image.cpp
- libs/image/include/image/ColorTransform.h
- libs/image/include/image/ImageOps.h
- libs/image/include/image/ImageSampler.h
- libs/image/include/image/LinearImage.h
- libs/image/src/ImageOps.cpp
- libs/image/tests/test_image.cpp
- libs/imageio/include/imageio/ImageDecoder.h
- libs/imageio/include/imageio/ImageEncoder.h
- libs/imageio/src/ImageDecoder.cpp
- libs/imageio/src/ImageDiffer.cpp
- libs/imageio/src/ImageEncoder.cpp
- libs/utils/include/utils/Path.h
- libs/utils/src/Path.cpp
- libs/utils/src/api_level.cpp
- libs/utils/src/ashmem.cpp
- libs/utils/src/darwin/Path.mm
- libs/utils/src/linux/Path.cpp
- libs/utils/src/web/Path.cpp
- libs/utils/src/win32/Path.cpp
- libs/utils/test/test_WinPath.cpp
- tools/cmgen/src/cmgen.cpp
- tools/cmgen/tests/test_cmgen.cpp
- tools/cmgen/tests/white_furnace_nx.rgbm
- tools/cso-lut/CMakeLists.txt
- tools/filamesh/CMakeLists.txt
- tools/filamesh/src/MeshWriter.cpp
- tools/filamesh/src/MeshWriter.h
- tools/filamesh/src/main.cpp
- tools/matinfo/CMakeLists.txt
- tools/mipgen/CMakeLists.txt
- tools/mipgen/src/main.cpp
- tools/normal-blending/CMakeLists.txt
- tools/normal-blending/src/main.cpp
- tools/resgen/CMakeLists.txt
- tools/resgen/src/main.cpp
- tools/roughness-prefilter/CMakeLists.txt
- tools/roughness-prefilter/src/main.cpp
- tools/specular-color/CMakeLists.txt
- tools/uberz/CMakeLists.txt

</details>



## Purpose and Scope

This document describes Filament's asset compilation tools and their integration into the build system. The asset processing pipeline converts source assets (materials, textures, meshes, IBL maps) into optimized binary formats suitable for runtime use. These tools execute during the build process and are particularly important for cross-platform builds.

For information about the material shader compilation pipeline specifically, see [Shader Compilation Pipeline](#4.2). For runtime material management, see [Runtime Material Management](#4.3). For glTF asset loading, see [glTF Asset Loading Pipeline](#6.1).

## Asset Processing Tools Overview

Filament includes five primary asset processing tools that transform source assets into runtime-ready formats:

| Tool | Input Formats | Output Format | Purpose |
|------|--------------|---------------|---------|
| `matc` | `.mat` | `.filamat` | Compiles material definitions to multi-platform shader packages |
| `cmgen` | `.hdr`, `.exr`, `.png`, `.psd` | `.ktx`, `.rgb32f` | Generates IBL environment maps and skyboxes |
| `mipgen` | `.png`, `.jpg` | `.ktx`, `.ktx2` | Generates mipmaps and compresses textures |
| `filamesh` | `.obj`, `.fbx` | `.filamesh` | Converts 3D meshes to Filament's optimized binary format |
| `resgen` | Binary files | `.c`, `.S`, `.h` | Embeds binary resources as C arrays or assembly data |

**Sources:** [build.sh:4-6](), [tools/cmgen/src/cmgen.cpp:167-172](), [tools/mipgen/src/main.cpp:88-91](), [tools/resgen/src/main.cpp:57-64]()

## Asset Processing Flow

The following diagram illustrates the flow from raw source assets to the final application binary.

### Data Transformation Pipeline
```mermaid
graph TD
    MAT[".mat Material Definition"]
    HDR["HDR/EXR Environment"]
    TEX["PNG/JPG Texture"]
    MESH["OBJ/FBX Mesh"]
    
    MATC["matc<br/>(Material Compiler)"]
    CMGEN["cmgen<br/>(Environment Generator)"]
    MIPGEN["mipgen<br/>(Mipmap Generator)"]
    FILAMESH["filamesh<br/>(Mesh Converter)"]
    
    FILAMAT[".filamat Binary"]
    KTX[".ktx/.rgb32f IBL"]
    KTX2[".ktx2 Compressed"]
    FILMESH[".filamesh Binary"]
    
    RESGEN["resgen<br/>(Resource Embedder)"]
    
    RESSRC["resources.c/.S"]
    RESHDR["resources.h"]
    
    MAT --> MATC
    HDR --> CMGEN
    TEX --> MIPGEN
    MESH --> FILAMESH
    
    MATC --> FILAMAT
    CMGEN --> KTX
    MIPGEN --> KTX2
    FILAMESH --> FILMESH
    
    FILAMAT --> RESGEN
    KTX --> RESGEN
    KTX2 --> RESGEN
    FILMESH --> RESGEN
    
    RESGEN --> RESSRC
    RESGEN --> RESHDR
    
    RESSRC --> APP["Application Binary"]
    RESHDR --> APP
```

**Sources:** [tools/cmgen/src/cmgen.cpp:143-220](), [tools/mipgen/src/main.cpp:62-111](), [tools/resgen/src/main.cpp:56-99](), [tools/filamesh/src/main.cpp:118-200]()

## Host Tools and Cross-Compilation

### Two-Phase Build Process

When cross-compiling for mobile or web platforms, Filament employs a two-phase build strategy. Host tools must be built first because the target platform (e.g., Android, iOS) cannot run the compilers themselves during the build.

### Build Coordination Diagram
```mermaid
graph TD
    subgraph "Phase 1: Host Tools Build"
        HostBuild["build.sh -p desktop"]
        HostCompile["Compile matc, cmgen, resgen, filamesh"]
        HostDist["Install to out/release/filament/bin"]
        
        HostBuild --> HostCompile
        HostCompile --> HostDist
    end
    
    subgraph "Phase 2: Target Build"
        TargetBuild["build.sh -p android|ios|wasm"]
        ImportTools["Point -DFILAMENT_DIST_DIR to HostDist"]
        ProcessAssets["Invoke host bin/matc, bin/resgen, etc."]
        TargetCompile["Build Filament Target Libraries"]
        
        HostDist --> ImportTools
        TargetBuild --> ImportTools
        ImportTools --> ProcessAssets
        ProcessAssets --> TargetCompile
    end
```

**Sources:** [build.sh:4-6](), [build.sh:82-85](), [BUILDING.md:33-64](), [android/build.gradle:7-9]()

### Host Tool Configuration

The build system defines which tools are required for different target platforms. Mobile builds generally require a subset of tools compared to Web builds.

[build.sh:4-6]()
```bash
MOBILE_HOST_TOOLS="matc resgen cmgen filamesh uberz"
WEB_HOST_TOOLS="${MOBILE_HOST_TOOLS} mipgen filamesh glslminifier"
```

When building for Android, the `FILAMENT_DIST_DIR` parameter is critical for locating these host tools:
[android/build.gradle:137-137]()
```groovy
"-DFILAMENT_DIST_DIR=${filamentPath}".toString()
```

## Material Compilation (matc)

The `matc` tool processes `.mat` material definition files. It performs static analysis, generates GLSL/SPIR-V code for multiple backends, and packages them into a `.filamat` file.

Key integration points:
- **Target Selection**: Materials are specialized for `mobile` or `desktop` [CMakeLists.txt:626-630]().
- **Backend Support**: Flags like `-a opengl`, `-a vulkan`, and `-a metal` determine which shader variants are included [CMakeLists.txt:635-645]().

## Environment Map Generation (cmgen)

### Overview
The `cmgen` tool is responsible for generating IBL (Image-Based Lighting) data. It takes an environment map and produces pre-filtered cubemaps and Spherical Harmonics (SH) coefficients.

### Implementation Details
- **Spherical Harmonics**: Computed in `sphericalHarmonics` using the `JobSystem` for parallelism [tools/cmgen/src/cmgen.cpp:115-116]().
- **Prefiltering**: The tool performs importance sampling for GGX/Charlie distributions to create specular mipmaps [libs/ibl/src/CubemapIBL.cpp:185-210]().
- **Output Formats**: Supports KTX1 containers with `RGB_10_11_11_REV` encoding [tools/cmgen/src/cmgen.cpp:169-172]().

**Sources:** [tools/cmgen/src/cmgen.cpp:56-109](), [libs/ibl/src/CubemapIBL.cpp:50-138](), [libs/ibl/src/CubemapUtils.cpp:1-50]()

## Texture Processing (mipgen)

The `mipgen` tool handles texture mipmap generation and compression.

### Features
- **Filter Kernels**: Supports various filters including `box`, `lanczos`, `mitchell`, and `gaussian` [tools/mipgen/src/main.cpp:90-91]().
- **Compression**: Integrates Basis Universal for `ETC1S` and `UASTC` compression [tools/mipgen/src/main.cpp:39-45]().
- **Color Space**: Can treat input as linear or sRGB [tools/mipgen/src/main.cpp:80-81]().

**Sources:** [tools/mipgen/src/main.cpp:39-60](), [libs/imageio/src/ImageDecoder.cpp:129-173]()

## Mesh Conversion (filamesh)

The `filamesh` tool converts standard 3D formats (via Assimp) into a binary format optimized for Filament's `VertexBuffer` and `IndexBuffer`.

### Implementation
- **Tangent Space**: Uses `mat3f::packTangentFrame` to compress the TBN frame into a quaternion [tools/filamesh/src/main.cpp:166-171]().
- **Vertex Layout**: Supports interleaved or non-interleaved vertex data [tools/filamesh/src/main.cpp:118-120]().
- **Bounding Volumes**: Computes AABB (Axis-Aligned Bounding Box) during conversion [tools/filamesh/src/main.cpp:68-80]().

**Sources:** [tools/filamesh/src/main.cpp:46-55](), [tools/filamesh/src/main.cpp:165-190]()

## Resource Embedding (resgen)

The `resgen` tool is the final stage of the pipeline for embedded assets. It takes binary blobs (like `.filamat` or `.ktx`) and generates source code to bake them into the application.

### Output Templates
- **Standard Assembly**: Uses `.incbin` to include the binary data in a `.rodata` section [tools/resgen/src/main.cpp:110-115]().
- **Apple Assembly**: Includes underscore prefixes for compatibility with Apple toolchains [tools/resgen/src/main.cpp:102-107]().
- **C Source**: Generates xxd-style byte arrays for platforms like WebAssembly [tools/resgen/src/main.cpp:82-83]().

### Compression
`resgen` can compress individual resources or the entire package using `zstd` [tools/resgen/src/main.cpp:89-92]().

**Sources:** [tools/resgen/src/main.cpp:39-50](), [tools/resgen/src/main.cpp:102-115](), [tools/resgen/src/main.cpp:153-170]()

## Build Integration Summary

The pipeline is coordinated primarily through `CMakeLists.txt` and `build.sh`.

### Asset Processing Architecture
```mermaid
graph LR
    subgraph "Source Space"
        S1[".mat"]
        S2[".hdr"]
        S3[".png"]
        S4[".obj"]
    end

    subgraph "Tool Space (Code Entities)"
        T1["matc (MaterialBuilder)"]
        T2["cmgen (CubemapIBL)"]
        T3["mipgen (BasisEncoder)"]
        T4["filamesh (MeshWriter)"]
        T5["resgen (AppConfig)"]
    end

    subgraph "Binary Space"
        B1[".filamat"]
        B2[".ktx"]
        B3[".ktx2"]
        B4[".filamesh"]
    end

    S1 --> T1 --> B1
    S2 --> T2 --> B2
    S3 --> T3 --> B3
    S4 --> T4 --> B4

    B1 & B2 & B3 & B4 --> T5
    T5 --> Final["Application Binary"]
```

**Sources:** [CMakeLists.txt:819-849](), [build.sh:4-6](), [tools/resgen/src/main.cpp:39-50](), [tools/filamesh/src/main.cpp:17-35]()

---

# Page: Platform Integration

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filamat-android/build.gradle
- android/filament-android/build.gradle
- android/filament-utils-android/build.gradle
- android/gltfio-android/build.gradle
- ios/samples/HelloCocoaPods/HelloCocoaPods.xcodeproj/project.pbxproj
- ios/samples/HelloCocoaPods/HelloCocoaPods.xcodeproj/xcshareddata/xcschemes/HelloCocoaPods.xcscheme
- ios/samples/README.md
- ios/samples/app-template.yml
- ios/samples/backend-test/backend-test.xcodeproj/project.pbxproj
- ios/samples/gltf-viewer/build-resources.sh
- ios/samples/gltf-viewer/gltf-viewer.xcodeproj/project.pbxproj
- ios/samples/gltf-viewer/project.yml
- ios/samples/hello-ar/build-resources.sh
- ios/samples/hello-ar/hello-ar.xcodeproj/project.pbxproj
- ios/samples/hello-ar/project.yml
- ios/samples/hello-gltf/build-resources.sh
- ios/samples/hello-gltf/hello-gltf.xcodeproj/project.pbxproj
- ios/samples/hello-gltf/project.yml
- ios/samples/hello-pbr/build-resources.sh
- ios/samples/hello-pbr/hello-pbr.xcodeproj/project.pbxproj
- ios/samples/hello-pbr/project.yml
- ios/samples/hello-triangle/build-materials.sh
- ios/samples/hello-triangle/hello-triangle.xcodeproj/project.pbxproj
- ios/samples/transparent-rendering/build-materials.sh
- ios/samples/transparent-rendering/transparent-rendering.xcodeproj/project.pbxproj
- web/filament-js/extensions.js
- web/filament-js/filament.d.ts
- web/filament-js/jsbindings.cpp
- web/filament-js/jsenums.cpp
- web/filament-js/utilities.js
- web/filament-js/wasmloader.js

</details>



## Purpose and Scope

This document provides an overview of how Filament integrates with different target platforms and how the build system supports cross-platform development. It covers the architectural patterns used to expose the core C++ engine across platforms, the build system configuration, and distribution mechanisms.

For detailed information about specific platforms:
- **Web and JavaScript Integration**: Documenting WebAssembly bindings, JavaScript API, and WebGL/WebGPU considerations. See [Web and JavaScript Integration](#8.1).
- **Android Integration**: Documenting Android AAR distribution, JNI bindings, and Gradle integration. See [Android Integration](#8.2).
- **iOS Integration**: Documenting CocoaPods distribution and Metal backend integration on Apple platforms. See [iOS Integration](#8.3).

## Supported Platforms

Filament supports the following platforms with different backend configurations:

| Platform | Primary Backend | Alternative Backends | Build System |
|----------|----------------|---------------------|--------------|
| Desktop (macOS) | Metal | OpenGL, Vulkan | CMake + Ninja/Make |
| Desktop (Linux) | OpenGL | Vulkan, EGL | CMake + Ninja/Make |
| Desktop (Windows) | OpenGL | Vulkan | CMake + Visual Studio |
| Android | Vulkan | OpenGL ES | CMake + Gradle + NDK |
| iOS | Metal | OpenGL ES | CMake + Xcode |
| Web | WebGL 2.0 | WebGPU | CMake + Emscripten |

Sources: [web/filament-js/filament.d.ts:36-43](), [ios/samples/README.md:8-19]()

## Cross-Platform Architecture

### Core Engine Abstraction

Filament's core engine is written in C++ and compiled for all platforms. Platform-specific code is isolated in backend drivers and language-specific bindings. For example, the JavaScript bindings use Emscripten's `embind` to expose core classes like `Engine`, `Renderer`, and `Scene` [web/filament-js/jsbindings.cpp:21-24]().

### Platform Integration Logic

The following diagram maps the high-level platform integration concepts to specific code entities across the web and mobile stacks.

**Platform Bridge: Logic to Code Entities**

```mermaid
graph TD
    subgraph "Web Integration (WASM/JS)"
        JS_API["Filament.init()"] -- "Calls" --> WASM_LOADER["wasmloader.js"]
        WASM_LOADER -- "Instantiates" --> EMBIND["jsbindings.cpp"]
        EMBIND -- "Wraps" --> CPP_ENGINE["filament::Engine"]
    end

    subgraph "Android Integration (JNI)"
        JAVA_API["com.google.android.filament.Engine"] -- "JNI" --> JNI_CORE["libfilament-jni.so"]
        JNI_CORE -- "Calls" --> CPP_ENGINE
    end

    subgraph "iOS Integration (Native)"
        IOS_SAMPLE["hello-triangle"] -- "Links" --> XCFRAMEWORK["libfilament.xcframework"]
        XCFRAMEWORK -- "Contains" --> CPP_ENGINE
    end

    subgraph "Backend Selection"
        CPP_ENGINE -- "Uses" --> BACKEND_ENUM["backend::Backend"]
    end
```

Sources: [web/filament-js/wasmloader.js:34-88](), [web/filament-js/jsbindings.cpp:121-149](), [android/filament-android/build.gradle:2-10](), [ios/samples/hello-triangle/hello-triangle.xcodeproj/project.pbxproj:48-59]()

## Web and JavaScript Integration

Filament provides a first-class JavaScript interface via WebAssembly. The integration relies on `embind` for C++ to JS communication [web/filament-js/jsbindings.cpp:24-28]().

- **Initialization**: Clients must call `Filament.init()` to download assets and load the WASM module [web/filament-js/wasmloader.js:21-34]().
- **WebGPU**: Asynchronous initialization is required for the WebGPU backend via `Filament.initWebGPU()` [web/filament-js/utilities.js:27-76]().
- **Buffer Management**: JavaScript typed arrays are copied into the WASM heap using `Filament.Buffer` and `Filament.PixelBuffer` helpers [web/filament-js/utilities.js:88-123]().

For details, see [Web and JavaScript Integration](#8.1).

## Android Integration

Android integration is provided through a set of AAR (Android Archive) modules distributed via Maven.

- **Modules**: The integration is split into `filament-android`, `gltfio-android`, `filamat-android`, and `filament-utils-android` [android/filament-utils-android/build.gradle:40-41]().
- **Native Libraries**: Native components are packaged as `.so` files (e.g., `libfilament-jni.so`) within the AARs [android/filament-utils-android/build.gradle:20-22]().
- **JNI**: Java/Kotlin classes in the `com.google.android.filament` namespace provide the public API surface [android/filament-android/build.gradle:2-3]().

For details, see [Android Integration](#8.2).

## iOS Integration

iOS integration focuses on Metal backend support and distribution via universal frameworks.

- **Frameworks**: Filament is distributed as `.xcframework` bundles, such as `libfilament.xcframework` and `libbackend.xcframework`, which support both ARM64 devices and simulators [ios/samples/hello-triangle/hello-triangle.xcodeproj/project.pbxproj:48-59]().
- **Backends**: Metal is the recommended backend for iOS, though OpenGL ES is supported for legacy purposes [ios/samples/README.md:8-16]().
- **Sample Projects**: The codebase includes multiple Xcode projects (e.g., `hello-triangle`, `hello-gltf`, `hello-pbr`) demonstrating integration patterns [ios/samples/README.md:63-70]().

For details, see [iOS Integration](#8.3).

## Platform Build Pipeline

The following diagram illustrates the relationship between the host build tools and the target platform artifacts.

**Build Pipeline: Tools to Artifacts**

```mermaid
graph LR
    subgraph "Host Tools"
        MATC["matc (Material Compiler)"]
        RESGEN["resgen (Resource Generator)"]
    end

    subgraph "Target Artifacts"
        WASM_OUT["filament.wasm / filament.js"]
        AAR_OUT["filament-android.aar"]
        XCF_OUT["libfilament.xcframework"]
    end

    MATC -- "Generates .filamat" --> WASM_OUT
    MATC -- "Generates .filamat" --> AAR_OUT
    RESGEN -- "Embeds Resources" --> XCF_OUT
```

Sources: [ios/samples/README.md:26-32](), [web/filament-js/wasmloader.js:74-88](), [android/filament-android/build.gradle:4-10]()

---

# Page: Web and JavaScript Integration

# Web and JavaScript Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/common/close-sonatype-staging-repository.py
- build/web/build.sh
- docs/samples/web/animation.html
- docs/samples/web/cube_fl0.html
- docs/samples/web/helmet.html
- docs/samples/web/morphing.html
- docs/samples/web/parquet.html
- docs/samples/web/redball.html
- docs/samples/web/skinning.html
- docs/samples/web/suzanne.html
- docs/samples/web/triangle.html
- docs_src/build/copy_web_docs.py
- docs_src/build/duplicates.json
- docs_src/build/postsubmit.sh
- docs_src/build/run.py
- docs_src/src_mdbook/src/SUMMARY.md
- test/sizeguard/README.md
- test/sizeguard/check_bypass.py
- test/sizeguard/check_size.py
- web/examples/CMakeLists.txt
- web/examples/viewer.html
- web/examples/viewer.js
- web/filament-js/CMakeLists.txt
- web/filament-js/extensions.js
- web/filament-js/filament.d.ts
- web/filament-js/jsbindings.cpp
- web/filament-js/jsenums.cpp
- web/filament-js/utilities.js
- web/filament-js/wasmloader.js

</details>



## Purpose and Scope

This document describes how Filament's C++ rendering engine is exposed to JavaScript environments through WebAssembly compilation and JavaScript bindings. It covers the compilation pipeline using Emscripten, the binding architecture using embind, TypeScript type definitions, JavaScript API extensions, and the wasmloader asset pipeline.

For information about the WebGL/WebGPU backend implementations, see [8.1. Graphics Backend Abstraction](). For details on glTF asset loading in web contexts, see [6.1. glTF Asset Loading Pipeline]().

---

## WebAssembly Compilation Pipeline

Filament compiles to WebAssembly using Emscripten to create `filament.wasm` and `filament.js`. The compilation process transforms the C++ codebase into a module loadable in web browsers and Node.js environments.

Title: WebAssembly Build Flow
```mermaid
graph TB
    subgraph "C++ Source"
        CoreCpp["Core C++ Engine<br/>filament/src/*"]
        BindingsCpp["JavaScript Bindings<br/>jsbindings.cpp"]
        EnumsCpp["Enum Bindings<br/>jsenums.cpp"]
    end
    
    subgraph "Emscripten Compilation"
        Emcc["emcc Compiler<br/>CMakeLists.txt"]
        EmbindAPI["Embind API<br/>EMSCRIPTEN_BINDINGS"]
        PostJS["Post-JS Files<br/>wasmloader.js<br/>extensions.js<br/>utilities.js"]
    end
    
    subgraph "Output Artifacts"
        WASM["filament.wasm<br/>Binary Module"]
        MainJS["filament.js<br/>Loader & Glue Code"]
        TypeDefs["filament.d.ts<br/>TypeScript Definitions"]
        NPMPkg["NPM Package<br/>package.json"]
    end
    
    CoreCpp --> Emcc
    BindingsCpp --> Emcc
    EnumsCpp --> Emcc
    
    Emcc --> EmbindAPI
    EmbindAPI --> WASM
    EmbindAPI --> MainJS
    PostJS --> MainJS
    
    TypeDefs --> NPMPkg
    WASM --> NPMPkg
    MainJS --> NPMPkg
```

**Emscripten Build Configuration**

The build is configured in [web/filament-js/CMakeLists.txt:1-74]() with key options:

- `-s MODULARIZE=1` and `-s EXPORT_NAME=Filament` create a module-based export [web/filament-js/CMakeLists.txt:35-36]().
- `-s USE_WEBGL2=1` and `-s MIN_WEBGL_VERSION=2` enforce WebGL 2.0 support [web/filament-js/CMakeLists.txt:37-39]().
- `-s ALLOW_MEMORY_GROWTH=1` allows dynamic heap expansion [web/filament-js/CMakeLists.txt:32]().
- `--bind` enables embind for C++ bindings [web/filament-js/CMakeLists.txt:31]().
- `--extern-post-js` appends JavaScript extension files to the output [web/filament-js/CMakeLists.txt:46-48]().

**Post-JS File Integration**

External JavaScript files are concatenated after emscripten's generated code [web/filament-js/CMakeLists.txt:5-9]():
- `wasmloader.js`: Module initialization and asset fetch system.
- `extensions.js`: Manual API extensions and WebGL context bridging.
- `utilities.js`: Helper functions, WebGPU initialization, and math utilities.

Sources: [web/filament-js/CMakeLists.txt:1-74](), [web/filament-js/wasmloader.js:1-137]()

---

## JavaScript Bindings via Embind

Filament uses Emscripten's embind library to create JavaScript bindings for C++ classes. The bindings are defined in `jsbindings.cpp` and `jsenums.cpp`.

Title: C++ to JS Entity Mapping
```mermaid
graph LR
    subgraph "C++ Entity Space"
        Engine["Engine"]
        Renderer["Renderer"]
        View["View"]
        Material["Material"]
        LMB["LightManager::Builder"]
    end
    
    subgraph "Embind Bindings"
        ClassBindings["class_<T>()"]
        FunctionBindings["function()"]
        EnumBindings["enum_<T>()"]
    end
    
    subgraph "JavaScript API Space"
        JSEngine["Filament.Engine"]
        JSRenderer["Filament.Renderer"]
        JSView["Filament.View"]
        JSMaterial["Filament.Material"]
        JSLightBuilder["Filament.LightManager$Builder"]
    end
    
    Engine --> ClassBindings
    Renderer --> ClassBindings
    View --> ClassBindings
    Material --> ClassBindings
    LMB --> ClassBindings
    
    ClassBindings --> JSEngine
    ClassBindings --> JSRenderer
    ClassBindings --> JSView
    ClassBindings --> JSMaterial
    ClassBindings --> JSLightBuilder
```

**Binding Architecture Patterns**

The bindings follow several patterns documented in [web/filament-js/jsbindings.cpp:17-33]():

1. **Nested Class Naming**: Uses `$` separator instead of `.` (e.g., `LightManager$Builder`) because embind does not support nested classes directly [web/filament-js/jsbindings.cpp:30-33]().
2. **Raw Pointer Management**: Requires explicit instantiation of `raw_destructor` for classes with non-public destructors to prevent leaks [web/filament-js/jsbindings.cpp:119-150]().
3. **Lambda Wrappers**: The `EMBIND_LAMBDA` macro wraps C++ APIs with thin layers for data conversion [web/filament-js/jsbindings.cpp:112]().

**Macro-Based Builder Bindings**

The `BUILDER_FUNCTION` macro reduces boilerplate for builder pattern methods that return `this` [web/filament-js/jsbindings.cpp:116-117]():

```cpp
#define BUILDER_FUNCTION(name, btype, arglist, impl) \
        function(name, EMBIND_LAMBDA(btype*, arglist, impl), allow_raw_pointers())
```

**Enum Bindings**

Enums are bound in `jsenums.cpp` using the `enum_<T>` template [web/filament-js/jsenums.cpp:41-172](). This includes core types like `VertexAttribute`, `LightManager::Type`, and `Texture::InternalFormat`.

Sources: [web/filament-js/jsbindings.cpp:1-150](), [web/filament-js/jsenums.cpp:1-172]()

---

## TypeScript Type Definitions

The `filament.d.ts` file provides complete TypeScript type definitions for the JavaScript API.

**Type Definition Structure**

[web/filament-js/filament.d.ts:1-75]() establishes the module structure and provides aliases for math types used by `gl-matrix`.

```typescript
export type float3 = glm.vec3|number[];
export type mat4 = glm.mat4|number[];
export type BufferReference = string | ArrayBufferView;
```

**Core Class Declarations**

Major classes are declared with their complete API surface [web/filament-js/filament.d.ts:131-250]():

| Class | Key Methods | Purpose |
|-------|-------------|---------|
| `Engine` | `_create()`, `createRenderer()`, `createScene()` | Central factory and resource manager. |
| `Renderer` | `render()`, `beginFrame()`, `endFrame()` | Frame rendering orchestration. |
| `Texture$Builder` | `width()`, `height()`, `format()`, `build()` | Fluent interface for texture creation. |
| `MaterialInstance` | `setFloatParameter()`, `setTextureParameter()` | Per-instance shader parameter management. |

Sources: [web/filament-js/filament.d.ts:1-250]()

---

## Initialization and Asset Loading

The initialization system manages WebAssembly module loading, asset downloading, and API readiness notification.

Title: Initialization Sequence
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "Filament.init()"
    participant Fetch as "Filament.fetch()"
    participant WASM as "Filament(moduleConfig)"
    participant Ext as "Filament.loadClassExtensions()"
    
    App->>Init: assets[], onready()
    Init->>Fetch: assets[]
    Fetch-->>Init: Downloaded to Filament.assets
    
    Init->>WASM: Initialize WASM
    WASM-->>Init: module object
    
    Init->>Ext: Augment module with JS methods
    Ext-->>App: onready() callback
```

**Filament.init() Function**

The `init` function orchestrates module and asset loading [web/filament-js/wasmloader.js:34-88]():

```javascript
Filament.init = (assets, onready) => {
    // ...
    let remainingTasks = 1 + assets.length;
    Filament.fetch(assets, null, taskFinished);
    
    Filament(moduleConfig).then(module => {
        Filament = Object.assign(module, Filament);
        Filament.loadClassExtensions();
        taskFinished();
    });
};
```

**Asset Caching System**

Downloaded assets are stored in the `Filament.assets` global object, which maps URLs to `Uint8Array` objects [web/filament-js/wasmloader.js:107-137](). This allows Filament to resolve internal references (like glTF buffers) without redundant network requests.

**WebGPU Initialization**

`Filament.initWebGPU` is provided as an asynchronous helper to request the `GPUAdapter` and `GPUDevice` before engine creation [web/filament-js/utilities.js:27-76]().

Sources: [web/filament-js/wasmloader.js:17-137](), [web/filament-js/utilities.js:18-76]()

---

## JavaScript Extensions and Context Bridging

Manual JavaScript extensions add convenience methods and bridge the gap between JS types and WASM.

**Engine Creation and Context Bridging**

`Filament.Engine.create` handles the creation of the WebGL 2.0 context and registers it with Emscripten [web/filament-js/extensions.js:82-133]():

```javascript
Filament.Engine.create = function (canvas, options, config) {
    // ... setup glOptions ...
    const ctx = canvas.getContext("webgl2", glOptions);
    
    // Bridge context to WASM via temporary globals
    window.filament_glOptions = glOptions;
    window.filament_glContext = ctx;

    const engine = Filament.Engine._create(backend, finalConfig);
    engine.context = window.filament_glContext;
    return engine;
};
```

**Buffer Management**

JavaScript buffer wrappers bridge JS typed arrays to Filament's C++ `BufferDescriptor` and `PixelBufferDescriptor` [web/filament-js/utilities.js:88-140]():

- `Filament.Buffer(typedarray)`: Copies a typed array into the WASM heap and returns a `driver$BufferDescriptor` [web/filament-js/utilities.js:91-107]().
- `Filament.PixelBuffer(typedarray, format, datatype)`: Specialized wrapper for texture data [web/filament-js/utilities.js:115-123]().

**Convenience Methods**

Extensions add high-level functionality like `createTextureFromKtx2` which internally uses `Ktx2Reader` [web/filament-js/extensions.js:175-204]().

Sources: [web/filament-js/extensions.js:17-204](), [web/filament-js/utilities.js:82-140]()

---

# Page: Android Integration

# Android Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filamat-android/CMakeLists.txt
- android/filamat-android/build.gradle
- android/filament-android/CMakeLists.txt
- android/filament-android/build.gradle
- android/filament-utils-android/CMakeLists.txt
- android/filament-utils-android/build.gradle
- android/filament-utils-android/src/main/cpp/DeviceUtils.cpp
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/DeviceUtils.java
- android/gltfio-android/CMakeLists.txt
- android/gltfio-android/build.gradle
- android/gltfio-android/src/main/cpp/AssetLoader.cpp
- android/gltfio-android/src/main/cpp/MaterialKey.cpp
- android/gltfio-android/src/main/cpp/MaterialKey.h
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/AssetLoader.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/MaterialProvider.java
- android/samples/sample-gltf-viewer/build.gradle
- android/samples/sample-hello-camera/build.gradle
- android/samples/sample-hello-triangle/build.gradle
- android/samples/sample-image-based-lighting/build.gradle
- android/samples/sample-lit-cube/build.gradle
- android/samples/sample-material-builder/build.gradle
- android/samples/sample-multi-view/build.gradle
- android/samples/sample-render-validation/build.gradle
- android/samples/sample-render-validation/src/main/AndroidManifest.xml
- android/samples/sample-render-validation/src/main/assets/default_test.json
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/MainActivity.kt
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/TestConfig.kt
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/TestProgressBar.kt
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationInputManager.kt
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationResultManager.kt
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationRunner.kt
- android/samples/sample-render-validation/src/main/res/layout/activity_main.xml
- android/samples/sample-render-validation/src/main/res/layout/dialog_image_viewer.xml
- android/samples/sample-stream-test/build.gradle
- android/samples/sample-texture-view/build.gradle
- android/samples/sample-textured-object/build.gradle
- android/samples/sample-transparent-view/build.gradle
- filament/backend/include/backend/platforms/PlatformEGLAndroid.h
- filament/backend/include/private/backend/VirtualMachineEnv.h
- filament/backend/src/AndroidNativeWindow.cpp
- filament/backend/src/AndroidNativeWindow.h
- filament/backend/src/AndroidSwapChainHelper.cpp
- filament/backend/src/AndroidSwapChainHelper.h
- filament/backend/src/VirtualMachineEnv.cpp
- filament/backend/src/opengl/platforms/ExternalStreamManagerAndroid.cpp
- filament/backend/src/opengl/platforms/ExternalStreamManagerAndroid.h
- filament/backend/src/opengl/platforms/PlatformEGLAndroid.cpp
- libs/gltfio/CMakeLists.txt
- libs/utils/include/utils/MonotonicRingMap.h
- libs/utils/include/utils/android/PerformanceHintManager.h
- libs/utils/src/android/PerformanceHintManager.cpp

</details>



Filament provides a robust integration for the Android platform, distributing libraries via AAR (Android Archive) files. This integration includes JNI bindings for the core C++ engine, specialized Android graphics platform implementations, and utility libraries for glTF loading and asset management.

## Android Distribution and Modules

Filament's Android support is split into several Gradle modules, allowing developers to include only the necessary components.

| Module | Purpose | Key Components |
|:---|:---|:---|
| `filament-android` | Core rendering engine JNI bindings. | `Engine`, `Renderer`, `View`, `Scene`, `Camera` [android/filament-android/CMakeLists.txt:93-121]() |
| `gltfio-android` | glTF 2.0 asset loading and management. | `AssetLoader`, `FilamentAsset`, `UbershaderProvider` [android/gltfio-android/src/main/java/com/google/android/filament/gltfio/AssetLoader.java:78-149]() |
| `filamat-android` | Runtime material compilation. | `MaterialBuilder` bindings. |
| `filament-utils-android` | High-level utilities and helper classes. | `ModelViewer`, `AutomationEngine`, `ImageDiff` [android/filament-utils-android/CMakeLists.txt:61-71]() |

Sources: [android/filament-android/CMakeLists.txt:1-130](), [android/gltfio-android/CMakeLists.txt:1-95](), [android/filament-utils-android/CMakeLists.txt:1-78]()

## Platform Implementation: EGL on Android

The `PlatformEGLAndroid` class implements the `Platform` interface specifically for Android using EGL. It manages the lifecycle of the OpenGL context and provides hooks for Android-specific features like `AHardwareBuffer` and `ANativeWindow`.

### Key Responsibilities
*   **Native Window Management**: Validates and wraps `ANativeWindow` for EGL surface creation [filament/backend/src/opengl/platforms/PlatformEGLAndroid.cpp:144-165]().
*   **Frame Timing**: Implements `eglPresentationTimeANDROID` and frame timestamp extensions to support smooth frame pacing [filament/backend/src/opengl/platforms/PlatformEGLAndroid.cpp:89-94]().
*   **Performance Hints**: Integrates with the Android `PerformanceHintManager` to provide the OS with rendering workload information [filament/backend/src/opengl/platforms/PlatformEGLAndroid.cpp:182-190]().
*   **External Streams**: Manages `ExternalStreamManagerAndroid` for video and camera texture streaming [filament/backend/src/opengl/platforms/PlatformEGLAndroid.cpp:137-140]().

### Android Graphics Data Flow

```mermaid
graph TD
    subgraph "Java Layer"
        SV["SurfaceView / TextureView"]
        ANW_J["android.view.Surface"]
    end

    subgraph "JNI Layer (filament-jni)"
        SW_JNI["SwapChain.cpp"]
        E_JNI["Engine.cpp"]
    end

    subgraph "C++ Native Layer"
        PEA["PlatformEGLAndroid"]
        ASH["AndroidSwapChainHelper"]
        ESM["ExternalStreamManagerAndroid"]
    end

    SV --> ANW_J
    ANW_J --> SW_JNI
    SW_JNI --> PEA
    PEA --> ASH
    PEA --> ESM
    ASH -->|"eglCreateWindowSurface"| EGL["EGL Surface"]
```

Sources: [filament/backend/src/opengl/platforms/PlatformEGLAndroid.cpp:101-142](), [filament/backend/include/backend/platforms/PlatformEGLAndroid.h:46-75](), [android/filament-android/CMakeLists.txt:115-123]()

## glTF Loading with `gltfio-android`

The `gltfio-android` module provides Java/Kotlin wrappers for the C++ `gltfio` library. It uses an `AssetLoader` to parse glTF blobs and a `ResourceLoader` to handle external URI data.

### Loading Workflow
1.  **Initialize**: Call `Gltfio.init()` or `Utils.init()` [android/gltfio-android/src/main/java/com/google/android/filament/gltfio/AssetLoader.java:38-42]().
2.  **Material Provider**: Create a `UbershaderProvider` which manages a cache of Filament materials for glTF shading models [android/gltfio-android/src/main/java/com/google/android/filament/gltfio/AssetLoader.java:48]().
3.  **Asset Creation**: Use `AssetLoader.createAsset()` to generate a `FilamentAsset` from a `ByteBuffer` [android/gltfio-android/src/main/java/com/google/android/filament/gltfio/AssetLoader.java:121-124]().
4.  **Resource Resolution**: Use `ResourceLoader` to bind external buffers and textures (e.g., loaded via Android `AssetManager`) to the asset [android/gltfio-android/src/main/java/com/google/android/filament/gltfio/AssetLoader.java:57-65]().

### Material Mapping
The `MaterialProvider.MaterialKey` class defines the requirements for a glTF material (e.g., `doubleSided`, `unlit`, `hasNormalTexture`). The provider maps these to specific Filament material variants [android/gltfio-android/src/main/java/com/google/android/filament/gltfio/MaterialProvider.java:36-107]().

Sources: [android/gltfio-android/src/main/java/com/google/android/filament/gltfio/AssetLoader.java:1-189](), [android/gltfio-android/src/main/java/com/google/android/filament/gltfio/MaterialProvider.java:1-150]()

## Gradle Integration and Build System

Filament's Android build system uses CMake to link native libraries and Gradle for AAR packaging.

### Build Configuration
Developers can toggle features via Gradle properties or CMake options:
*   `FILAMENT_SUPPORTS_VULKAN`: Enables the Vulkan backend [android/filament-android/CMakeLists.txt:4]().
*   `FILAMENT_ENABLE_MATDBG`: Enables the material debugger [android/filament-android/CMakeLists.txt:6]().
*   `FILAMENT_SUPPORTS_WEBP_TEXTURES`: Enables WebP support in `gltfio` [android/gltfio-android/CMakeLists.txt:9]().

### Sample Application Structure
Sample applications (like `sample-gltf-viewer`) demonstrate the use of the `com.google.android.filament-tools` plugin to process assets during the build [android/samples/sample-gltf-viewer/build.gradle:1-5]().

```mermaid
graph LR
    subgraph "Build Tasks"
        CMGEN["cmgen (IBL Generation)"]
        COPY["Copy Assets"]
    end

    subgraph "Source Assets"
        HDR[".hdr Environment"]
        GLB[".glb Model"]
    end

    subgraph "Android APK"
        ASSETS["src/main/assets/envs"]
        MODELS["src/main/assets/models"]
    end

    HDR --> CMGEN --> ASSETS
    GLB --> COPY --> MODELS
```

Sources: [android/samples/sample-gltf-viewer/build.gradle:13-33](), [android/filament-android/CMakeLists.txt:1-10]()

## Validation and Testing

Filament includes a specialized `sample-render-validation` application that automates rendering tests on Android devices.

### Validation Architecture
*   **`ValidationRunner`**: Orchestrates the test suite, switching between backends (OpenGL vs Vulkan) and loading different models [android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationRunner.kt:30-48]().
*   **`AutomationEngine`**: Used to programmatically control the camera and view settings for reproducible screenshots [android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationRunner.kt:41]().
*   **`ImageDiff`**: Performs pixel-by-pixel comparison between the rendered frame and a "golden" reference image [android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationRunner.kt:23]().
*   **`DeviceUtils`**: Collects GPU driver information to correlate test results with specific hardware/driver versions [android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationRunner.kt:152]().

Sources: [android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationRunner.kt:106-161](), [android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/MainActivity.kt:53-114]()

---

# Page: iOS Integration

# iOS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- NEW_RELEASE_NOTES.md
- README.md
- RELEASE_NOTES.md
- android/gradle.properties
- ios/CocoaPods/Filament.podspec
- ios/CocoaPods/README.md
- ios/samples/HelloCocoaPods/HelloCocoaPods.xcodeproj/project.pbxproj
- ios/samples/HelloCocoaPods/HelloCocoaPods.xcodeproj/xcshareddata/xcschemes/HelloCocoaPods.xcscheme
- ios/samples/README.md
- ios/samples/app-template.yml
- ios/samples/backend-test/backend-test.xcodeproj/project.pbxproj
- ios/samples/gltf-viewer/build-resources.sh
- ios/samples/gltf-viewer/gltf-viewer.xcodeproj/project.pbxproj
- ios/samples/gltf-viewer/gltf-viewer/FILModelView.mm
- ios/samples/gltf-viewer/project.yml
- ios/samples/hello-ar/Materials/shadow_plane.mat
- ios/samples/hello-ar/build-resources.sh
- ios/samples/hello-ar/hello-ar.xcodeproj/project.pbxproj
- ios/samples/hello-ar/hello-ar/FilamentArView/FilamentApp.cpp
- ios/samples/hello-ar/hello-ar/FilamentArView/FilamentApp.h
- ios/samples/hello-ar/hello-ar/FilamentArView/FilamentArViewController.mm
- ios/samples/hello-ar/hello-ar/FilamentArView/FilamentView.m
- ios/samples/hello-ar/hello-ar/FilamentArView/FullScreenTriangle.cpp
- ios/samples/hello-ar/project.yml
- ios/samples/hello-gltf/build-resources.sh
- ios/samples/hello-gltf/hello-gltf.xcodeproj/project.pbxproj
- ios/samples/hello-gltf/hello-gltf/FilamentView/App.cpp
- ios/samples/hello-gltf/hello-gltf/FilamentView/App.h
- ios/samples/hello-gltf/project.yml
- ios/samples/hello-pbr/build-resources.sh
- ios/samples/hello-pbr/hello-pbr.xcodeproj/project.pbxproj
- ios/samples/hello-pbr/hello-pbr/CameraManipulator.cpp
- ios/samples/hello-pbr/hello-pbr/FilamentApp.cpp
- ios/samples/hello-pbr/hello-pbr/FilamentApp.h
- ios/samples/hello-pbr/hello-pbr/FilamentView.mm
- ios/samples/hello-pbr/hello-pbr/ViewController.m
- ios/samples/hello-pbr/project.yml
- ios/samples/hello-triangle/build-materials.sh
- ios/samples/hello-triangle/hello-triangle.xcodeproj/project.pbxproj
- ios/samples/hello-triangle/hello-triangle/FilamentView.mm
- ios/samples/hello-triangle/hello-triangle/ViewController.m
- ios/samples/transparent-rendering/build-materials.sh
- ios/samples/transparent-rendering/transparent-rendering.xcodeproj/project.pbxproj
- ios/samples/transparent-rendering/transparent-rendering/FilamentView.mm
- web/filament-js/package.json

</details>



This document describes how Filament is packaged, distributed, and integrated into iOS applications. It covers the CocoaPods-based distribution system, XCFramework structure, available components (subspecs), build process, and backend support.

---

## Overview

Filament provides first-class support for iOS 11.0 and above through CocoaPods distribution [ios/CocoaPods/Filament.podspec:8-9](). The iOS integration uses universal static libraries and XCFrameworks supporting both device architectures (`arm64`) and simulator architectures (`x86_64` and `arm64`) [ios/samples/README.md:48-60](). The preferred rendering backend on iOS is Metal, with fallback support for OpenGL ES 3.0+ [ios/samples/README.md:8-16]().

**Key characteristics:**
- Distributed via CocoaPods as the `Filament` pod [README.md:50-54]().
- Support for Apple Silicon (`arm64`) iOS Simulators [RELEASE_NOTES.md:16-16]().
- Modular subspec architecture for selective feature inclusion [ios/CocoaPods/Filament.podspec:13-131]().
- Integration with native iOS frameworks like `ARKit` for augmented reality samples [ios/samples/hello-ar/hello-ar.xcodeproj/project.pbxproj:37-37]().

Sources: [README.md:50-54](), [ios/CocoaPods/Filament.podspec:8-9](), [ios/samples/README.md:8-16](), [RELEASE_NOTES.md:16-16]().

---

## Distribution Architecture

### CocoaPods Package Structure

Filament for iOS is distributed as a single CocoaPods pod with multiple subspecs. These subspecs map to specific XCFrameworks generated during the build process.

```mermaid
graph TB
    subgraph "CocoaPods Distribution"
        Podspec["Filament.podspec<br/>v1.71.4"]
        Release["GitHub Release Archive<br/>filament-v1.71.4-ios.tgz"]
    end
    
    subgraph "XCFramework Bundle Content"
        Headers["include/<br/>Public Headers"]
        XCFrameworks["lib/*.xcframework"]
    end
    
    subgraph "Core XCFrameworks"
        libfilament["libfilament.xcframework"]
        libbackend["libbackend.xcframework"]
        libutils["libutils.xcframework"]
    end
    
    subgraph "Feature XCFrameworks"
        libgltfio["libgltfio_core.xcframework"]
        libfilamat["libfilamat.xcframework"]
        libktxreader["libktxreader.xcframework"]
    end
    
    subgraph "Pod Subspecs"
        FilamentSubspec["spec.subspec 'filament'"]
        FilamatSubspec["spec.subspec 'filamat'"]
        GltfioSubspec["spec.subspec 'gltfio_core'"]
    end
    
    Podspec --> Release
    Release --> Headers
    Release --> XCFrameworks
    
    XCFrameworks --> libfilament
    XCFrameworks --> libbackend
    XCFrameworks --> libutils
    XCFrameworks --> libgltfio
    XCFrameworks --> libfilamat
    
    FilamentSubspec --> libfilament
    FilamentSubspec --> libbackend
    FilamatSubspec --> libfilamat
    GltfioSubspec --> libgltfio
```

**Filament iOS Distribution Mapping**

Sources: [ios/CocoaPods/Filament.podspec:1-131](), [ios/samples/hello-triangle/hello-triangle.xcodeproj/project.pbxproj:42-62]().

---

## CocoaPods Integration

### Basic Installation

To integrate Filament into an iOS project via CocoaPods, add the following to your `Podfile`:

```ruby
pod 'Filament', '~> 1.71.4'
```
[README.md:53-53]()

### Available Subspecs

Filament uses subspecs to manage dependencies and binary size. Each subspec includes specific headers and vendored XCFrameworks.

| Subspec | Description | Key XCFrameworks | Dependencies |
|---------|-------------|------------------|--------------|
| `filament` | Core engine | `libfilament`, `libbackend`, `libfilabridge`, `libfilaflat`, `libibl`, `libgeometry` | `utils`, `math` |
| `filamat` | Runtime material compiler | `libfilamat`, `libshaders`, `libsmol-v` | `utils`, `math` |
| `gltfio_core` | glTF 2.0 loader | `libgltfio_core`, `libdracodec`, `libuberarchive`, `libstb` | `filament`, `ktxreader`, `uberz` |
| `camutils` | Camera helpers | `libcamutils` | `math` |
| `ktxreader` | Texture loading | `libktxreader`, `libbasis_transcoder` | `image`, `filament` |
| `viewer` | High-level viewer | `libviewer`, `libcivetweb` | `filament`, `gltfio_core` |

Sources: [ios/CocoaPods/Filament.podspec:13-118]().

---

## Build Process

### Prerequisites and Cross-Compilation

Filament must be cross-compiled on a macOS host. The process involves building host-side tools (like `matc`) followed by the iOS libraries.

1. **Build Host Tools:**
   `$ ./build.sh -p desktop -i release` [ios/samples/README.md:26-26]()
2. **Build iOS Libraries:**
   `$ ./build.sh -p ios -i debug` [ios/samples/README.md:27-27]()
3. **Simulator Support:**
   Adding the `-s` flag builds for both `arm64` (Apple Silicon) and `x86_64` (Intel) simulators [ios/samples/README.md:48-54]().

### XCFramework Generation

The build produces `.xcframework` bundles located in `out/ios-<config>/filament/lib/`. These bundles are "slices" containing binaries for different architectures, which Xcode automatically selects at link time [ios/samples/README.md:58-59]().

Sources: [ios/samples/README.md:21-60]().

---

## iOS Sample Projects

Filament provides several reference implementations for iOS integration. These projects are generated using `XcodeGen` from `project.yml` definitions [ios/samples/README.md:91-99]().

| Sample | Key Code Entities | Purpose |
|--------|-------------------|---------|
| `hello-triangle` | `FilamentView.mm`, `ViewController.m` | Basic setup, Metal/GL selection [ios/samples/hello-triangle/hello-triangle.xcodeproj/project.pbxproj:19-34]() |
| `hello-gltf` | `App.cpp`, `FilamentViewController.mm` | Loading `.glb` assets [ios/samples/hello-gltf/hello-gltf.xcodeproj/project.pbxproj:22-26]() |
| `hello-ar` | `FilamentArViewController.mm`, `ARKit.framework` | Integration with ARKit [ios/samples/hello-ar/hello-ar.xcodeproj/project.pbxproj:20-37]() |
| `gltf-viewer` | `FILModelView.mm`, `libviewer.xcframework` | Complex scene management and UI [ios/samples/gltf-viewer/gltf-viewer.xcodeproj/project.pbxproj:14-27]() |

### Integration Pattern: FilamentView

The common pattern for iOS integration involves a `FilamentView` (usually a subclass of `UIView`) that manages the `filament::Engine`, `filament::Renderer`, and `filament::SwapChain`.

```mermaid
graph LR
    subgraph "UIKit Space"
        ViewController["ViewController.m"]
        UIView["FilamentView.mm"]
        CALayer["CAMetalLayer / CAEAGLLayer"]
    end

    subgraph "Filament Engine Space"
        FEngine["filament::Engine"]
        FSwapChain["filament::SwapChain"]
        FRenderer["filament::Renderer"]
    end

    ViewController -- "manages" --> UIView
    UIView -- "owns" --> FEngine
    UIView -- "provides layer to" --> FSwapChain
    FEngine -- "creates" --> FSwapChain
    FEngine -- "creates" --> FRenderer
    FRenderer -- "renders to" --> FSwapChain
```

**UIKit to Filament Bridge**

Sources: [ios/samples/hello-triangle/hello-triangle/FilamentView.mm:1-34](), [ios/samples/hello-triangle/hello-triangle/ViewController.m:1-19]().

---

## Metal Backend Integration

Metal is the primary backend for Apple platforms. Key recent updates include:
- **Asynchronous Resource Loading:** Support for loading resources without blocking the main thread [RELEASE_NOTES.md:21-21]().
- **Presentation Timing:** Support for `setPresentationTime` to sync with display refresh [RELEASE_NOTES.md:81-81]().
- **MSAA Support:** Support for `SwapChain::CONFIG_MSAA_4_SAMPLES` [RELEASE_NOTES.md:94-94]().
- **Frame Scheduling:** `setFrameScheduledCallback` is now functional on Metal for precise frame notification [RELEASE_NOTES.md:128-130]().

### External Texture Handling

Filament provides a specific platform API for handling external textures on iOS (e.g., from `CVPixelBuffer` or `ARFrame`), which is critical for AR applications [RELEASE_NOTES.md:243-245]().

Sources: [RELEASE_NOTES.md:21-130](), [ios/samples/hello-ar/hello-ar.xcodeproj/project.pbxproj:37-37]().

---

## Build Troubleshooting

- **Xcode Version:** Projects require **Xcode 16 or newer** due to `objectVersion = 77` in `.pbxproj` files [ios/samples/README.md:104-105]().
- **Cleaning:** Changes to `CMakeLists.txt` often require deleting the `out` directory or using the `-c` flag in `build.sh` [ios/samples/README.md:84-89]().
- **Sanitizers:** ASan and UBSan can be enabled by passing `-DFILAMENT_ENABLE_ASAN_UBSAN=1` to CMake and enabling them in the Xcode Scheme Diagnostics [ios/samples/README.md:110-122]().

Sources: [ios/samples/README.md:84-122]().

---

# Page: Tools and Applications

# Tools and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-utils-android/src/main/cpp/AutomationEngine.cpp
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/AutomationEngine.java
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/ModelViewer.kt
- android/samples/sample-gltf-viewer/src/main/java/com/google/android/filament/gltf/MainActivity.kt
- filament/include/filament/Options.h
- filament/src/materials/blitLow.mat
- libs/filagui/CMakeLists.txt
- libs/filagui/include/filagui/ImGuiHelper.h
- libs/filagui/src/ImGuiHelper.cpp
- libs/filagui/src/materials/uiBlit.mat
- libs/filagui/src/materials/uiBlitExternal.mat
- libs/filamentapp/CMakeLists.txt
- libs/filamentapp/include/filamentapp/Config.h
- libs/filamentapp/include/filamentapp/Cube.h
- libs/filamentapp/include/filamentapp/FilamentApp.h
- libs/filamentapp/src/Cube.cpp
- libs/filamentapp/src/FilamentApp.cpp
- libs/viewer/CMakeLists.txt
- libs/viewer/include/viewer/AutomationEngine.h
- libs/viewer/include/viewer/Settings.h
- libs/viewer/include/viewer/ViewerGui.h
- libs/viewer/src/AutomationEngine.cpp
- libs/viewer/src/AutomationSpec.cpp
- libs/viewer/src/Settings.cpp
- libs/viewer/src/Settings_generated.cpp
- libs/viewer/src/Settings_generated.h
- libs/viewer/src/ViewerGui.cpp
- libs/viewer/tests/test_settings.cpp
- samples/CMakeLists.txt
- samples/gltf_instances.cpp
- samples/gltf_viewer.cpp
- samples/hellostereo.cpp
- samples/image_viewer.cpp
- samples/materials/image.mat
- web/filament-js/extensions_generated.js
- web/filament-js/jsbindings_generated.cpp
- web/filament-js/jsenums_generated.cpp

</details>



This page provides a high-level overview of the included tools, sample applications, and reference implementations within the Filament repository. These components demonstrate the engine's capabilities across platforms and provide a framework for testing, automation, and asset inspection.

For detailed documentation on specific areas, see the following child pages:
- **[Command-Line Tools](#9.1)**: Documentation for `matc`, `cmgen`, `mipgen`, `filamesh`, and other build-time utilities.
- **[glTF Viewer Application](#9.2)**: Details on the reference `gltf_viewer` implementation and the `FilamentApp` framework.
- **[Viewer Settings and Automation](#9.3)**: Information on the JSON-driven `Settings` system and the `AutomationEngine`.

## 1. Overview of Filament Tools and Samples

Filament provides a tiered ecosystem of applications and utility frameworks:

1.  **Sample Applications**: Functional programs demonstrating specific engine features.
    - `gltf_viewer`: The primary reference implementation for 3D model rendering [samples/gltf_viewer.cpp:152-202]().
    - `image_viewer`: Demonstrates 2D image processing and color grading [samples/image_viewer.cpp]().
    - `hellotriangle`, `suzanne`: Minimalist examples for onboarding and basic testing [samples/CMakeLists.txt:231-250]().
2.  **Viewer Frameworks**: Shared libraries that simplify building cross-platform Filament apps.
    - `FilamentApp`: Handles windowing (via SDL), engine lifecycle, and basic input [libs/filamentapp/src/FilamentApp.cpp:155-218]().
    - `ViewerGui`: Provides a comprehensive ImGui-based interface for engine parameters [libs/viewer/src/ViewerGui.cpp:17-102]().
3.  **Automation & Validation**: Tools for batch processing and regression testing.
    - `AutomationEngine`: Drives the engine through predefined states for testing [libs/viewer/src/AutomationEngine.cpp:142-162]().
    - `Settings`: A serialized configuration system mapping UI controls to engine state [libs/viewer/src/Settings.cpp:100-250]().

### Application Framework Architecture

The diagram below illustrates how sample applications bridge the gap between user input and the core Filament Engine using the Viewer frameworks.

**Sample Application Dependency Flow**
```mermaid
flowchart TB
    subgraph "Core Engine Space"
        Engine["filament::Engine"]
        Renderer["filament::Renderer"]
        View["filament::View"]
    end

    subgraph "Framework Space"
        FApp["filamentapp::FilamentApp
        (Window/Input Management)"]
        VGui["filament::viewer::ViewerGui
        (ImGui Control Panel)"]
        Auto["filament::viewer::AutomationEngine
        (Test Execution)"]
    end

    subgraph "Application Space"
        GLTFViewer["gltf_viewer.cpp"]
        ModelViewer["com.google.android.filament.utils.ModelViewer
        (Android Wrapper)"]
    end

    GLTFViewer --> FApp
    GLTFViewer --> VGui
    VGui --> Auto
    FApp --> Engine
    ModelViewer --> Engine
    ModelViewer --> View
```
Sources: [samples/gltf_viewer.cpp:93-148](), [libs/filamentapp/src/FilamentApp.cpp:138-160](), [android/filament-utils-android/src/main/java/com/google/android/filament/utils/ModelViewer.kt:65-103]()

## 2. Desktop Reference Implementation

The `gltf_viewer` is the definitive example of how to use Filament's high-level libraries (`gltfio`, `camutils`) alongside the core engine. It supports multiple backends (OpenGL, Vulkan, Metal) and provides a "Showcase" mode for stress-testing rendering features [samples/gltf_viewer.cpp:152-202]().

### Key Frameworks
- **FilamentApp**: Manages the `SDL_Window`, `SwapChain`, and the main render loop [libs/filamentapp/src/FilamentApp.cpp:155-162]().
- **ImGuiHelper**: Integrates the Dear ImGui library into the Filament pipeline, rendering UI elements as a separate overlay pass [libs/filagui/src/ImGuiHelper.cpp:49-102]().

Sources: [samples/gltf_viewer.cpp:19-43](), [libs/filagui/src/ImGuiHelper.cpp:180-194]()

## 3. Mobile and Android Utilities

For Android, Filament provides the `ModelViewer` utility class in `filament-utils-android`. This class abstracts the boilerplate of setting up a `SurfaceView` or `TextureView`, creating a `Renderer`, and managing a `CameraManipulator` [android/filament-utils-android/src/main/java/com/google/android/filament/utils/ModelViewer.kt:65-154]().

**Android ModelViewer Entity Association**
```mermaid
flowchart LR
    subgraph "Java / Kotlin Space"
        MV["ModelViewer.kt"]
        Activity["MainActivity.kt"]
    end

    subgraph "JNI / C++ Space"
        AssetLoader["gltfio::AssetLoader"]
        ResourceLoader["gltfio::ResourceLoader"]
    end

    Activity -- "owns" --> MV
    MV -- "wraps" --> AssetLoader
    MV -- "wraps" --> ResourceLoader
    MV -- "manages" --> Camera["filament::Camera"]
```
Sources: [android/filament-utils-android/src/main/java/com/google/android/filament/utils/ModelViewer.kt:128-154](), [android/samples/sample-gltf-viewer/src/main/java/com/google/android/filament/gltf/MainActivity.kt:95-108]()

## 4. Configuration and Automation

The `viewer` library contains a sophisticated `Settings` system. This system allows nearly every engine parameter—from `BloomOptions` to `ColorGrading`—to be serialized to JSON and applied at runtime [libs/viewer/include/viewer/Settings.h:99-113]().

- **Settings**: Structs mirroring engine options like `ViewSettings` and `LightSettings` [libs/viewer/include/viewer/Settings.h:204-250]().
- **JsonSerializer**: Handles the conversion between JSON strings and `Settings` objects [libs/viewer/src/Settings.cpp:189-210]().
- **AutomationEngine**: Uses `AutomationSpec` to run batch tests, permuting settings (e.g., testing every `ToneMapping` mode) and capturing screenshots for visual regression [libs/viewer/src/AutomationEngine.cpp:142-162]().

For details, see **[Viewer Settings and Automation](#9.3)**.

Sources: [libs/viewer/src/Settings.cpp:74-150](), [libs/viewer/src/AutomationEngine.cpp:90-140](), [libs/viewer/tests/test_settings.cpp:26-152]()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/gltfio-android/src/main/cpp/UbershaderProvider.cpp
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/UbershaderProvider.java
- docs_src/src_markdeep/Materials.md.html
- docs_src/src_mdbook/src/images/materials/dispersion.png
- filament/backend/src/metal/MetalResourceTracker.cpp
- filament/backend/src/metal/MetalResourceTracker.h
- filament/src/fg/DependencyGraph.cpp
- libs/bluegl/tests/OpenGLSupport.cpp
- libs/fgviewer/CMakeLists.txt
- libs/fgviewer/README.md
- libs/fgviewer/include/fgviewer/DebugServer.h
- libs/fgviewer/include/fgviewer/FrameGraphInfo.h
- libs/fgviewer/src/ApiHandler.cpp
- libs/fgviewer/src/ApiHandler.h
- libs/fgviewer/src/DebugServer.cpp
- libs/fgviewer/src/FrameGraphInfo.cpp
- libs/fgviewer/src/JsonWriter.cpp
- libs/fgviewer/web/api.js
- libs/fgviewer/web/app.js
- libs/fgviewer/web/index.html
- libs/filaflat/include/filaflat/MaterialChunk.h
- libs/filaflat/src/MaterialChunk.cpp
- libs/filamat/include/filamat/Enums.h
- libs/filament-matp/CMakeLists.txt
- libs/filament-matp/include/filament-matp/Config.h
- libs/filament-matp/include/filament-matp/MaterialParser.h
- libs/filament-matp/src/DirIncluder.cpp
- libs/filament-matp/src/JsonishLexeme.h
- libs/filament-matp/src/JsonishLexer.cpp
- libs/filament-matp/src/JsonishLexer.h
- libs/filament-matp/src/JsonishParser.cpp
- libs/filament-matp/src/JsonishParser.h
- libs/filament-matp/src/Lexeme.h
- libs/filament-matp/src/MaterialLexer.cpp
- libs/filament-matp/src/MaterialParser.cpp
- libs/filament-matp/src/ParametersProcessor.cpp
- libs/filament-matp/src/ParametersProcessor.h
- libs/filament-matp/tests/TestMaterialParser.h
- libs/filament-matp/tests/test_compute_material.cpp
- libs/filament-matp/tests/test_includer.cpp
- libs/filament-matp/tests/test_matp.cpp
- libs/gltfio/src/ArchiveCache.cpp
- libs/gltfio/src/ArchiveCache.h
- libs/gltfio/src/UbershaderProvider.cpp
- libs/ibl/CMakeLists.txt
- libs/ibl/include/ibl/Cubemap.h
- libs/ibl/include/ibl/CubemapIBL.h
- libs/ibl/include/ibl/CubemapSH.h
- libs/ibl/include/ibl/CubemapUtils.h
- libs/ibl/include/ibl/Image.h
- libs/ibl/include/ibl/utilities.h
- libs/ibl/src/Cubemap.cpp
- libs/ibl/src/CubemapIBL.cpp
- libs/ibl/src/CubemapSH.cpp
- libs/ibl/src/CubemapUtils.cpp
- libs/ibl/src/Image.cpp
- libs/image/include/image/ColorTransform.h
- libs/image/include/image/ImageOps.h
- libs/image/include/image/ImageSampler.h
- libs/image/include/image/LinearImage.h
- libs/image/src/ImageOps.cpp
- libs/image/tests/test_image.cpp
- libs/imageio/include/imageio/ImageDecoder.h
- libs/imageio/include/imageio/ImageEncoder.h
- libs/imageio/src/ImageDecoder.cpp
- libs/imageio/src/ImageDiffer.cpp
- libs/imageio/src/ImageEncoder.cpp
- libs/matdbg/README.md
- libs/matdbg/include/matdbg/DebugServer.h
- libs/matdbg/include/matdbg/JsonWriter.h
- libs/matdbg/include/matdbg/ShaderExtractor.h
- libs/matdbg/include/matdbg/ShaderInfo.h
- libs/matdbg/include/matdbg/ShaderReplacer.h
- libs/matdbg/src/ApiHandler.cpp
- libs/matdbg/src/ApiHandler.h
- libs/matdbg/src/CommonWriter.h
- libs/matdbg/src/DebugServer.cpp
- libs/matdbg/src/JsonWriter.cpp
- libs/matdbg/src/ShaderExtractor.cpp
- libs/matdbg/src/ShaderInfo.cpp
- libs/matdbg/src/ShaderReplacer.cpp
- libs/matdbg/src/SourceFormatter.cpp
- libs/matdbg/src/SourceFormatter.h
- libs/matdbg/src/TextWriter.cpp
- libs/matdbg/web/api.js
- libs/matdbg/web/app.js
- libs/matdbg/web/index.html
- libs/uberz/CMakeLists.txt
- libs/uberz/include/uberz/ReadableArchive.h
- libs/uberz/include/uberz/WritableArchive.h
- libs/uberz/src/ReadableArchive.cpp
- libs/uberz/src/WritableArchive.cpp
- libs/uberz/tests/test_ReadableArchive.cpp
- libs/utils/include/utils/Status.h
- libs/utils/src/Status.cpp
- libs/utils/test/test_Status.cpp
- tools/cmgen/src/cmgen.cpp
- tools/cmgen/tests/test_cmgen.cpp
- tools/cmgen/tests/white_furnace_nx.rgbm
- tools/cso-lut/CMakeLists.txt
- tools/filamesh/CMakeLists.txt
- tools/filamesh/src/MeshWriter.cpp
- tools/filamesh/src/MeshWriter.h
- tools/filamesh/src/main.cpp
- tools/matc/CMakeLists.txt
- tools/matc/src/matc/CommandlineConfig.cpp
- tools/matc/src/matc/MaterialCompiler.cpp
- tools/matc/src/matc/MaterialCompiler.h
- tools/matinfo/CMakeLists.txt
- tools/matinfo/src/main.cpp
- tools/mipgen/CMakeLists.txt
- tools/mipgen/src/main.cpp
- tools/normal-blending/CMakeLists.txt
- tools/normal-blending/src/main.cpp
- tools/roughness-prefilter/CMakeLists.txt
- tools/roughness-prefilter/src/main.cpp
- tools/specular-color/CMakeLists.txt
- tools/uberz/CMakeLists.txt
- tools/uberz/src/main.cpp

</details>



This page documents the command-line tools provided by Filament for asset processing, material compilation, and debugging. These tools are essential for preparing assets, materials, and resources for use with the Filament rendering engine.

## Overview

Filament provides several command-line utilities that form the asset processing pipeline:

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `matc` | Material compiler | `.mat` files | `.filamat` packages |
| `cmgen` | Environment map generator | HDR images | IBL and skybox textures |
| `filamesh` | Mesh compiler | OBJ files | `.filamesh` binary |
| `resgen` | Resource packager | Binary files | C/Assembly archives |
| `mipgen` | Mipmap generator | Images | KTX2 textures with mipmaps |
| `matinfo` | Material inspector | `.filamat` files | Metadata, shader source, or web UI |
| `uberz` | Archive tool | Multiple files | Compressed archive |

Sources: [tools/matc/src/matc/CommandlineConfig.cpp:98-108](), [tools/cmgen/src/cmgen.cpp:143-153](), [tools/mipgen/src/main.cpp:63-73](), [tools/matinfo/src/main.cpp:67-76]()

## Material Compiler (matc)

### Purpose
`matc` compiles material definition files (`.mat`) into binary material packages (`.filamat`) containing optimized shaders for multiple graphics backends and feature levels. It uses the `MaterialBuilder` class to orchestrate the compilation.

**Material Compilation Data Flow**

```mermaid
graph TD
    Input[".mat File"] --> Parser["MaterialParser"]
    Parser --> Builder["MaterialBuilder"]
    
    subgraph "Compilation Logic (MaterialCompiler::run)"
        Builder --> JobSystem["utils::JobSystem"]
        JobSystem --> Build["MaterialBuilder::build()"]
    end
    
    Build --> Package["filamat::Package"]
    Package --> Writer["MaterialCompiler::writePackage()"]
    Writer --> Output[".filamat File"]
```

Sources: [tools/matc/src/matc/MaterialCompiler.cpp:44-129](), [tools/matc/src/matc/MaterialCompiler.h:1-20]()

### Key Features
- **Raw Shader Mode**: Can compile raw GLSL files directly to SPIR-V using `compileRawShader` [tools/matc/src/matc/MaterialCompiler.cpp:152-157]().
- **Include Resolution**: Automatically resolves `#include` directives in material files [tools/matc/src/matc/MaterialCompiler.cpp:68-71]().
- **Variant Filtering**: Allows excluding specific shader variants (e.g., `directionalLighting`, `shadowReceiver`) to reduce file size [tools/matc/src/matc/CommandlineConfig.cpp:146-150]().

## Environment Map Generator (cmgen)

### Purpose
`cmgen` generates Image-Based Lighting (IBL) resources and skybox textures from high dynamic range (HDR) environment maps. It computes Spherical Harmonics (SH) and prefiltered mipmap levels for physically-based rendering.

**Image-Based Lighting Generation**

```mermaid
graph TD
    Input["Input Image (HDR/EXR/PNG)"] --> Cubemap["ibl::Cubemap"]
    
    Cubemap --> SH["sphericalHarmonics()"]
    Cubemap --> Mips["generateMipmaps()"]
    
    Mips --> Prefilter["iblRoughnessPrefilter()"]
    Mips --> Irradiance["iblDiffuseIrradiance()"]
    
    SH --> OutputSH["SH Coefficients"]
    Prefilter --> OutputPrefilter["Prefiltered Specular Map"]
    Irradiance --> OutputIrradiance["Diffuse Irradiance Map"]
```

Sources: [tools/cmgen/src/cmgen.cpp:113-127](), [libs/ibl/include/ibl/CubemapIBL.h:1-30]()

### Technical Details
- **Spherical Harmonics**: Computes SH coefficients for diffuse irradiance using `sphericalHarmonics` [tools/cmgen/src/cmgen.cpp:115-116]().
- **Roughness Prefiltering**: Generates a mipmap chain where each level is prefiltered with a GGX kernel corresponding to a specific roughness [tools/cmgen/src/cmgen.cpp:117-119]().
- **DFG LUT**: Can generate the Look-Up Table for the environment BRDF term using `iblLutDfg` [tools/cmgen/src/cmgen.cpp:125-127]().

## Material Inspector (matinfo)

### Purpose
`matinfo` is a diagnostic tool used to inspect the contents of compiled `.filamat` files. It can dump shader source code (GLSL, SPIR-V, MSL, WGSL) and display material metadata.

**Inspection and Debugging**

```mermaid
graph TD
    Filamat[".filamat File"] --> CC["filaflat::ChunkContainer"]
    CC --> SE["matdbg::ShaderExtractor"]
    
    subgraph "Output Options"
        SE --> Text["matdbg::TextWriter"]
        SE --> Server["matdbg::DebugServer"]
        SE --> SPIRV["spirv-tools (Disassembly)"]
    end
    
    Text --> Console["Console Output"]
    Server --> WebUI["Browser (Port 8080)"]
```

Sources: [tools/matinfo/src/main.cpp:48-64](), [libs/matdbg/include/matdbg/DebugServer.h:17-45]()

### Debug Server
The tool can launch a local web server (using `matdbg::DebugServer`) that provides a graphical interface for inspecting materials and their compiled variants [tools/matinfo/src/main.cpp:103-104](). It uses `CivetServer` to handle HTTP requests and serves resources embedded via `resgen` [libs/matdbg/src/DebugServer.cpp:150-175]().

## Mipmap Generator (mipgen)

### Purpose
`mipgen` generates mipmap chains for images down to 1x1. It supports various filter kernels and can output to KTX or KTX2 containers.

**Data Flow**
1. **Decode**: Loads input via `ImageDecoder` [libs/imageio/src/ImageDecoder.cpp:129-148]().
2. **Transform**: Converts to linear space if necessary [libs/image/include/image/ColorTransform.h:108-126]().
3. **Resample**: Generates levels using kernels like `box`, `lanczos`, or `mitchell` [tools/mipgen/src/main.cpp:90-91]().
4. **Encode**: Saves to disk, optionally applying Basis Universal compression (UASTC/ETC1S) for KTX2 [tools/mipgen/src/main.cpp:39-45]().

Sources: [tools/mipgen/src/main.cpp:62-111](), [libs/image/include/image/ImageOps.h:1-30]()

## Image Processing Tools

### Roughness Prefilter
Located in `tools/roughness-prefilter`, this utility processes roughness maps to account for geometric normal variation, helping to reduce specular aliasing. It implements the Toksvig or LEAN mapping techniques.

### Normal Blending
Filament provides utilities for correctly blending normal maps in tangent space, ensuring that the resulting surface vectors remain normalized and geometrically sound.

## Material Debugging System (matdbg)

The `matdbg` library provides the backend logic for tools like `matinfo` and the runtime debug server.

### Shader Replacement
`ShaderReplacer` allows hot-reloading shaders within a material package. It parses the `ChunkContainer`, replaces specific shader stages (Vertex/Fragment) for a given `ShaderModel` and `Variant`, and rebuilds the material package [libs/matdbg/src/ShaderReplacer.cpp:161-174]().

### Metadata Export
`JsonWriter` converts material metadata and shader information into JSON format for the web UI, covering shading models, blending modes, and raster state [libs/matdbg/src/JsonWriter.cpp:86-114]().

**matdbg System Entities**

| Class | Role |
|-------|------|
| `DebugServer` | Orchestrates the HTTP server and material registry [libs/matdbg/src/DebugServer.cpp:125-130](). |
| `ShaderExtractor` | Pulls raw shader blobs from `filaflat::ChunkContainer` [libs/matdbg/src/ShaderExtractor.cpp:1-20](). |
| `ShaderReplacer` | Injects new shader source into existing `.filamat` data [libs/matdbg/src/ShaderReplacer.cpp:118-121](). |
| `ApiHandler` | Handles REST API calls for the debug web interface [libs/matdbg/src/ApiHandler.cpp:1-30](). |

Sources: [libs/matdbg/src/DebugServer.cpp:76-175](), [libs/matdbg/src/ShaderReplacer.cpp:118-155](), [libs/matdbg/src/JsonWriter.cpp:1-40]()

## Frame Graph Visualizer (fgviewer)

`fgviewer` is a web-based tool for visualizing the `FrameGraph`. It processes exported frame graph JSON data to render a directed acyclic graph (DAG) of rendering passes and resource dependencies.

Sources: [libs/fgviewer/src/DebugServer.cpp:1-30](), [libs/fgviewer/web/app.js:1-50]()

---

# Page: glTF Viewer Application

# glTF Viewer Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-utils-android/src/main/cpp/Manipulator.cpp
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/GestureDetector.kt
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/Manipulator.java
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/Utils.kt
- android/gltfio-android/gradle.properties
- filament/src/materials/blitLow.mat
- libs/bluevk/src/BlueVKLinuxAndroid.cpp
- libs/camutils/include/camutils/Bookmark.h
- libs/camutils/include/camutils/Manipulator.h
- libs/camutils/src/Bookmark.cpp
- libs/camutils/src/FreeFlightManipulator.h
- libs/camutils/src/Manipulator.cpp
- libs/camutils/src/MapManipulator.h
- libs/camutils/src/OrbitManipulator.h
- libs/camutils/tests/test_camutils.cpp
- libs/filagui/CMakeLists.txt
- libs/filagui/include/filagui/ImGuiHelper.h
- libs/filagui/src/ImGuiHelper.cpp
- libs/filagui/src/materials/uiBlit.mat
- libs/filagui/src/materials/uiBlitExternal.mat
- libs/filamentapp/CMakeLists.txt
- libs/filamentapp/include/filamentapp/Config.h
- libs/filamentapp/include/filamentapp/Cube.h
- libs/filamentapp/include/filamentapp/FilamentApp.h
- libs/filamentapp/src/Cube.cpp
- libs/filamentapp/src/FilamentApp.cpp
- libs/filameshio/include/filameshio/MeshReader.h
- libs/filameshio/src/MeshReader.cpp
- libs/filameshio/tests/test_filamesh.cpp
- libs/viewer/CMakeLists.txt
- samples/CMakeLists.txt
- samples/animation.cpp
- samples/depthtesting.cpp
- samples/frame_generator.cpp
- samples/gltf_instances.cpp
- samples/gltf_viewer.cpp
- samples/heightfield.cpp
- samples/hellopbr.cpp
- samples/hellostereo.cpp
- samples/hellotriangle.cpp
- samples/image_viewer.cpp
- samples/lightbulb.cpp
- samples/materials/image.mat
- samples/point_sprites.cpp
- samples/sample_cloth.cpp
- samples/sample_full_pbr.cpp
- samples/sample_normal_map.cpp
- samples/shadowtest.cpp
- samples/strobecolor.cpp
- samples/suzanne.cpp
- samples/texturedquad.cpp
- samples/vbotest.cpp
- samples/viewtest.cpp
- tools/rgb-to-lmsr/CMakeLists.txt
- tools/rgb-to-lmsr/src/main.cpp

</details>



The glTF Viewer Application is the reference implementation for loading and rendering glTF 3D model files using the Filament engine. It serves as both a demonstration of Filament's physically based rendering (PBR) capabilities and a practical tool for asset inspection, material debugging, and automated regression testing.

## Overview

The viewer provides a comprehensive environment to visualize glTF 2.0 assets with support for:

- **High-Fidelity Rendering**: Full support for Filament's PBR pipeline, including image-based lighting (IBL) and post-processing.
- **Dynamic Interaction**: Real-time camera manipulation (Orbit/Flight), material editing, and scene configuration.
- **Debug Tools**: Visualizers for overdraw, froxels, and bounding boxes.
- **Automation**: Batch processing of assets for screenshot generation and render validation.

Sources: [samples/gltf_viewer.cpp:155-202](), [libs/viewer/include/viewer/ViewerGui.h:20-50]()

## Architecture

The glTF Viewer is built on the `FilamentApp` framework, a cross-platform abstraction layer that handles window management, input dispatching, and the core rendering loop.

### High-Level Component Architecture

```mermaid
graph TD
    subgraph "Application Entry"
        main["main()"]
        AppStruct["App (State Container)"]
    end

    subgraph "Framework Layer (FilamentApp)"
        FApp["FilamentApp Class"]
        FWindow["FilamentApp::Window"]
        FIBL["IBL Class"]
    end

    subgraph "UI & Logic Layer (viewer lib)"
        VGui["ViewerGui"]
        AutoEng["AutomationEngine"]
        Settings["Settings System"]
    end

    subgraph "Asset Loading (gltfio lib)"
        ALoader["AssetLoader"]
        RLoader["ResourceLoader"]
        MProvider["MaterialProvider"]
    end

    main --> FApp
    FApp --> AppStruct
    AppStruct --> VGui
    VGui --> Settings
    AppStruct --> ALoader
    ALoader --> MProvider
    AppStruct --> RLoader
```

Sources: [samples/gltf_viewer.cpp:93-148](), [libs/filamentapp/include/filamentapp/FilamentApp.h:64-127](), [libs/viewer/CMakeLists.txt:32-35]()

### Component Responsibilities

| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **App State** | Centralizes handles for Engine, Scene, and Asset. | `struct App` [samples/gltf_viewer.cpp:93]() |
| **UI Controller** | Manages ImGui panels and settings synchronization. | `ViewerGui` [libs/viewer/include/viewer/ViewerGui.h:43]() |
| **Framework** | Manages SDL2 windows and Filament SwapChains. | `FilamentApp` [libs/filamentapp/src/FilamentApp.cpp:138]() |
| **UI Bridge** | Translates ImGui draw calls to Filament primitives. | `ImGuiHelper` [libs/filagui/src/ImGuiHelper.cpp:49]() |
| **Automation** | Orchestrates batch tests and screenshots. | `AutomationEngine` [libs/viewer/src/AutomationEngine.cpp:25]() |

## Core Implementation Details

### The FilamentApp Framework
`FilamentApp` abstracts the boilerplate required to set up a Filament environment. It manages the `Engine` lifecycle and provides a multi-view system (e.g., split-view for debugging).

- **Initialization**: `FilamentApp::get().run()` initializes SDL and creates the `Engine` and `SwapChain`. [libs/filamentapp/src/FilamentApp.cpp:155-162]()
- **View Management**: It maintains a `MainView` for the scene and a separate `GuiView` for the ImGui overlay. [libs/filamentapp/src/FilamentApp.cpp:191-210]()
- **Resource Loading**: Provides helpers for loading IBLs and dirt textures. [libs/filamentapp/src/FilamentApp.cpp:548-579]()

### UI System: filagui and ImGuiHelper
The UI is powered by **Dear ImGui**, but rendered through Filament using the `filagui` library.

- **ImGuiHelper**: This class creates a dedicated Filament `Scene` and `View` for the UI. It translates ImGui's vertex/index buffers into Filament `VertexBuffer` and `IndexBuffer` objects every frame. [libs/filagui/src/ImGuiHelper.cpp:180-194]()
- **Material Integration**: It uses a specialized `uiBlit.mat` material to render the ImGui texture atlas. [libs/filagui/src/ImGuiHelper.cpp:63-65]()
- **Input**: `FilamentApp` converts SDL events into ImGui-compatible inputs. [libs/filamentapp/src/FilamentApp.cpp:379-422]()

### glTF Loading Pipeline
The viewer utilizes `gltfio` for asynchronous asset loading.

1. **AssetLoader**: Parses the glTF file and creates the entity hierarchy. [samples/gltf_viewer.cpp:622-640]()
2. **MaterialProvider**: The viewer supports two modes: `JITSHADER` (compiles materials on the fly) and `UBERSHADER` (uses pre-compiled templates for faster loading). [samples/gltf_viewer.cpp:88-91]()
3. **ResourceLoader**: Manages the decoding of textures using providers like `StbProvider` (PNG/JPG) and `Ktx2Provider`. [samples/gltf_viewer.cpp:796-810]()

Sources: [samples/gltf_viewer.cpp:100-111](), [libs/filagui/include/filagui/ImGuiHelper.h:45-70]()

## Scene Setup and Visualizers

The application initializes several debug and environment entities:

- **Ground Plane**: A procedural mesh with a custom `groundShadow.mat` to receive shadows from the glTF model. [samples/gltf_viewer.cpp:352-439]()
- **Overdraw Visualizer**: Uses a specialized material (`overdraw.mat`) and multiple render layers to highlight fragment cost. [samples/gltf_viewer.cpp:449-513]()
- **IBL and Skybox**: Loads KTX files generated by `cmgen` to provide environmental lighting. [samples/gltf_viewer.cpp:525-547]()

### Data Flow: Frame Loop

```mermaid
sequenceDiagram
    participant SDL as SDL/OS
    participant FApp as FilamentApp
    participant VGui as ViewerGui
    participant Engine as Filament Engine

    loop Every Frame
        SDL->>FApp: Input Events
        FApp->>VGui: Update Manipulator
        FApp->>VGui: Render UI (ImGui)
        VGui->>Engine: Update Uniforms/Transforms
        FApp->>Engine: renderer->beginFrame()
        FApp->>Engine: renderer->render(mainView)
        FApp->>Engine: renderer->render(guiView)
        FApp->>Engine: renderer->endFrame()
    end
```

Sources: [libs/filamentapp/src/FilamentApp.cpp:424-535](), [libs/filagui/src/ImGuiHelper.cpp:180-194]()

## Sample Applications Reference

The `samples/` directory contains various specialized implementations that use the same `FilamentApp` framework:

| Sample | Purpose | Key File |
| :--- | :--- | :--- |
| **gltf_viewer** | Full-featured glTF reference application. | `gltf_viewer.cpp` |
| **suzanne** | Demonstrates KTX2 texture loading and PBR on a static mesh. | `suzanne.cpp` |
| **hellotriangle** | Minimalist sample showing raw VertexBuffer/IndexBuffer setup. | `hellotriangle.cpp` |
| **sample_full_pbr** | Deep dive into PBR maps (Bent Normal, Clear Coat, Anisotropy). | `sample_full_pbr.cpp` |
| **gltf_instances** | Demonstrates the `createInstancedAsset` API for mass rendering. | `gltf_instances.cpp` |
| **lightbulb** | Focuses on dynamic lighting and disco-ball light management. | `lightbulb.cpp` |

Sources: [samples/CMakeLists.txt:19-45](), [samples/suzanne.cpp:141-184](), [samples/gltf_instances.cpp:191-193]()

## Build System Integration

The samples and the viewer are integrated into the CMake build system. They depend on `resgen` to aggregate materials and textures into header files.

- **Material Compilation**: `.mat` files are compiled to `.filamat` using `matc` during the build. [samples/CMakeLists.txt:68-80]()
- **Resource Aggregation**: `resgen` takes the compiled materials and creates C++ arrays (e.g., `gltf_demo.h`). [samples/CMakeLists.txt:90-95]()
- **Asset Generation**: The build system invokes `cmgen` and `mipgen` to produce the default IBL and textures. [samples/CMakeLists.txt:114-128]()

Sources: [samples/CMakeLists.txt:1-128](), [libs/filamentapp/CMakeLists.txt:108-147]()

---

# Page: Viewer Settings and Automation

# Viewer Settings and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-utils-android/src/main/cpp/AutomationEngine.cpp
- android/filament-utils-android/src/main/cpp/DeviceUtils.cpp
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/AutomationEngine.java
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/DeviceUtils.java
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/ModelViewer.kt
- android/samples/sample-gltf-viewer/src/main/java/com/google/android/filament/gltf/MainActivity.kt
- android/samples/sample-render-validation/build.gradle
- android/samples/sample-render-validation/src/main/AndroidManifest.xml
- android/samples/sample-render-validation/src/main/assets/default_test.json
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/MainActivity.kt
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/TestConfig.kt
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/TestProgressBar.kt
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationInputManager.kt
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationResultManager.kt
- android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationRunner.kt
- android/samples/sample-render-validation/src/main/res/layout/activity_main.xml
- android/samples/sample-render-validation/src/main/res/layout/dialog_image_viewer.xml
- filament/include/filament/Options.h
- libs/viewer/include/viewer/AutomationEngine.h
- libs/viewer/include/viewer/Settings.h
- libs/viewer/include/viewer/ViewerGui.h
- libs/viewer/src/AutomationEngine.cpp
- libs/viewer/src/AutomationSpec.cpp
- libs/viewer/src/Settings.cpp
- libs/viewer/src/Settings_generated.cpp
- libs/viewer/src/Settings_generated.h
- libs/viewer/src/ViewerGui.cpp
- libs/viewer/tests/test_settings.cpp
- test/renderdiff/README.md
- test/renderdiff/generate.sh
- test/renderdiff/local_test.sh
- test/renderdiff/src/compare.py
- test/renderdiff/src/golden_manager.py
- test/renderdiff/src/preamble.sh
- test/renderdiff/src/render.py
- test/renderdiff/src/rendering_requirements.txt
- test/renderdiff/src/test_config.py
- test/renderdiff/src/update_golden.py
- test/renderdiff/src/utils.py
- test/renderdiff/src/viewer.py
- test/renderdiff/src/viewer_html/index.html
- test/renderdiff/src/viewer_html/tools.js
- test/renderdiff/tests/gltf_models.txt
- test/renderdiff/tests/presubmit.json
- web/filament-js/extensions_generated.js
- web/filament-js/jsbindings_generated.cpp
- web/filament-js/jsenums_generated.cpp

</details>



This document describes the Settings and Automation systems in Filament's viewer library (`libs/viewer`). These systems provide:
- A comprehensive, JSON-serializable configuration structure for all rendering parameters.
- An interactive ImGui-based GUI for real-time settings adjustment (`ViewerGui`).
- An automation framework for batch testing and screenshot generation (`AutomationEngine`).
- Integration with testing frameworks like `renderdiff` and Android validation samples.

## Overview

The viewer library provides infrastructure for creating interactive applications that can configure, test, and document Filament's rendering capabilities. The Settings system acts as a central repository for all configurable rendering parameters, while the Automation system enables systematic testing across parameter combinations.

Sources: [libs/viewer/include/viewer/Settings.h:17-132](), [libs/viewer/include/viewer/AutomationEngine.h:17-148]()

## Settings System Architecture

The Settings system is organized as a hierarchical set of data structures that mirror Filament's API surface. All settings are plain-old-data structures that can be serialized to/from JSON and applied to Filament objects.

### Settings Class Hierarchy

Title: Viewer Settings Hierarchy
```mermaid
graph TB
    ["Settings"] --> ["ViewSettings"]
    ["Settings"] --> ["MaterialSettings"]
    ["Settings"] --> ["LightSettings"]
    ["Settings"] --> ["ViewerOptions"]
    ["Settings"] --> ["DebugOptions"]
    
    ["ViewSettings"] --> ["ColorGradingSettings"]
    ["ViewSettings"] --> ["DynamicLightingSettings"]
    ["ViewSettings"] --> ["Filament View Options<br/>(ssao, bloom, dof, fog, etc.)"]
    
    ["ColorGradingSettings"] --> ["GenericToneMapperSettings"]
    ["ColorGradingSettings"] --> ["AgxToneMapperSettings"]
    
    ["LightSettings"] --> ["ShadowOptions"]
    ["LightSettings"] --> ["SoftShadowOptions"]
    
    ["MaterialSettings"] --> ["MaterialProperty"]
```

Sources: [libs/viewer/include/viewer/Settings.h:49-263]()

### Core Settings Structures

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `Settings` | Root container | `view`, `material`, `lighting`, `viewer`, `debug` [libs/viewer/include/viewer/Settings.h:257-263]() |
| `ViewSettings` | View configuration | `antiAliasing`, `bloom`, `ssao`, `colorGrading`, `fog`, `dof`, `shadowType` [libs/viewer/include/viewer/Settings.h:204-227]() |
| `ColorGradingSettings` | Color grading parameters | `toneMapping`, `exposure`, `temperature`, `contrast`, `saturation` [libs/viewer/include/viewer/Settings.h:157-192]() |
| `LightSettings` | Lighting configuration | `sunlightIntensity`, `iblIntensity`, `shadowOptions`, `sunlightDirection` [libs/viewer/include/viewer/Settings.h:234-245]() |
| `ViewerOptions` | Camera and scene options | `cameraAperture`, `cameraISO`, `groundPlaneEnabled`, `skyboxEnabled` [libs/viewer/include/viewer/Settings.h:247-252]() |
| `MaterialSettings` | Material parameter overrides | Arrays of `MaterialProperty<T>` for scalar, float3, and float4 [libs/viewer/include/viewer/Settings.h:194-202]() |

## JSON Serialization

The `JsonSerializer` class handles bidirectional conversion between Settings structures and JSON. It uses a generated parser and manual mapping for complex types.

### JsonSerializer Data Flow

Title: JSON Serialization Flow
```mermaid
graph LR
    subgraph "JsonSerializer::readJson"
        ["JSON Blob"] --> ["jsmn Parser"]
        ["jsmn Parser"] --> ["Settings_generated.cpp"]
        ["Settings_generated.cpp"] --> ["Settings.cpp Manual Overrides"]
        ["Settings.cpp Manual Overrides"] --> ["Settings Struct"]
    end
    
    subgraph "JsonSerializer::writeJson"
        ["Settings Struct"] --> ["JsonWriter"]
        ["JsonWriter"] --> ["JSON String"]
    end
```

**Key Methods:**
- `writeJson(const Settings& in)`: Serializes Settings to human-readable JSON string [libs/viewer/include/viewer/Settings.h:121]().
- `readJson(const char* json, size_t size, Settings* out)`: Parses JSON and updates Settings. Partial updates are supported [libs/viewer/include/viewer/Settings.h:127]().

Sources: [libs/viewer/include/viewer/Settings.h:115-132](), [libs/viewer/src/Settings.cpp:53-176](), [libs/viewer/src/Settings_generated.cpp:1-100]()

## Applying Settings to Filament

The `applySettings()` functions push Settings values to their corresponding Filament objects.

Title: Applying Settings to Code Entities
```mermaid
graph TB
    ["Settings Struct"] -- "applySettings()" --> ["filament::View"]
    ["Settings Struct"] -- "applySettings()" --> ["filament::Camera"]
    ["Settings Struct"] -- "applySettings()" --> ["filament::Renderer"]
    ["Settings Struct"] -- "applySettings()" --> ["filament::MaterialInstance"]
    ["Settings Struct"] -- "applySettings()" --> ["filament::LightManager"]
    
    ["filament::View"] -- "setBloomOptions" --> ["View.h"]
    ["filament::Camera"] -- "setExposure" --> ["Camera.h"]
    ["filament::MaterialInstance"] -- "setParameter" --> ["MaterialInstance.h"]
```

### ColorGrading Creation
Unlike other settings, `ColorGradingSettings` requires creating a separate object:
`ColorGrading* createColorGrading(const ColorGradingSettings& settings, Engine* engine)` [libs/viewer/include/viewer/Settings.h:113]().

Sources: [libs/viewer/include/viewer/Settings.h:99-113](), [libs/viewer/src/Settings.cpp:594-710]()

## ViewerGui - Interactive Settings Editor

`ViewerGui` provides an ImGui-based sidebar for real-time adjustment. It includes specialized plotting functions for tone mapping and color grading curves.

### Key GUI Functions
- `computeToneMapPlot()`: Generates data for visualizing different tone mappers like `ACES`, `AGX`, or `GenericToneMapper` [libs/viewer/src/ViewerGui.cpp:150-197]().
- `computeCurvePlot()`: Visualizes shadows, midtones, and highlights adjustments [libs/viewer/src/ViewerGui.cpp:136-148]().
- `drawMaterialWidgets()`: Dynamically generates UI for material parameters [libs/viewer/src/ViewerGui.cpp:468-520]().

Sources: [libs/viewer/src/ViewerGui.cpp:1-1473](), [libs/viewer/include/viewer/ViewerGui.h:1-100]()

## Automation System

The Automation system enables batch testing by systematically applying settings combinations and capturing screenshots.

### Automation Components

| Class | Role |
|-------|------|
| `AutomationSpec` | Defines test cases via JSON permutations [libs/viewer/include/viewer/AutomationSpec.h:35](). |
| `AutomationEngine` | Orchestrates the "tick" loop, applying settings and triggering captures [libs/viewer/include/viewer/AutomationEngine.h:53](). |
| `ViewerContent` | A container for the Filament objects being automated (View, Scene, Materials) [libs/viewer/include/viewer/AutomationEngine.h:104](). |

### Screenshot Generation
The `exportScreenshot()` function uses `Renderer::readPixels` asynchronously. It supports `PPM` and `TIFF` formats [libs/viewer/src/AutomationEngine.cpp:90-140]().

Sources: [libs/viewer/include/viewer/AutomationEngine.h:17-148](), [libs/viewer/src/AutomationEngine.cpp:17-251](), [libs/viewer/src/AutomationSpec.cpp:1-341]()

## Testing and Batch Processing

### renderdiff Testing Framework
Filament uses a Python-based framework (`renderdiff`) for regression testing.
- **Config**: JSON files (e.g., `presubmit.json`) define tests, models, and tolerances [test/renderdiff/tests/presubmit.json:1-89]().
- **Execution**: `render.py` runs `gltf_viewer` in headless mode to produce renderings [test/renderdiff/README.md:12-13]().
- **Comparison**: `compare.py` checks generated images against "golden" images using defined tolerances [test/renderdiff/tests/presubmit.json:14-17]().

### Android Render Validation
The `sample-render-validation` app provides on-device testing.
- `ValidationRunner`: Manages the test lifecycle, switching backends (OpenGL/Vulkan) and loading models [android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationRunner.kt:30-131]().
- `ImageDiff`: Performs pixel-perfect or fuzzy comparison on-device [android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationRunner.kt:23]().

Sources: [test/renderdiff/README.md:1-180](), [test/renderdiff/tests/presubmit.json:1-89](), [android/samples/sample-render-validation/src/main/java/com/google/android/filament/validation/ValidationRunner.kt:1-185]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- NEW_RELEASE_NOTES.md
- README.md
- RELEASE_NOTES.md
- android/filamat-android/src/main/cpp/MaterialBuilder.cpp
- android/filamat-android/src/main/java/com/google/android/filament/filamat/MaterialBuilder.java
- android/filament-android/src/main/cpp/Engine.cpp
- android/filament-android/src/main/cpp/View.cpp
- android/filament-android/src/main/java/com/google/android/filament/Engine.java
- android/filament-android/src/main/java/com/google/android/filament/View.java
- android/gltfio-android/src/main/cpp/FilamentAsset.cpp
- android/gltfio-android/src/main/cpp/ResourceLoader.cpp
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/FilamentAsset.java
- android/gltfio-android/src/main/java/com/google/android/filament/gltfio/ResourceLoader.java
- android/gradle.properties
- docs/Filament.html
- docs/Filament.md.html
- docs/Materials.html
- docs/Materials.md.html
- filament/CMakeLists.txt
- filament/backend/include/backend/DriverEnums.h
- filament/backend/include/private/backend/DriverAPI.inc
- filament/backend/src/DriverBase.h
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
- filament/backend/src/vulkan/VulkanBlitter.cpp
- filament/backend/src/vulkan/VulkanContext.cpp
- filament/backend/src/vulkan/VulkanContext.h
- filament/backend/src/vulkan/VulkanDriver.cpp
- filament/backend/src/vulkan/VulkanDriver.h
- filament/backend/src/vulkan/VulkanFboCache.cpp
- filament/backend/src/vulkan/VulkanFboCache.h
- filament/backend/src/vulkan/VulkanHandles.cpp
- filament/backend/src/vulkan/VulkanHandles.h
- filament/backend/src/vulkan/VulkanPipelineCache.cpp
- filament/backend/src/vulkan/VulkanPipelineCache.h
- filament/backend/src/vulkan/VulkanStagePool.cpp
- filament/backend/src/vulkan/VulkanStagePool.h
- filament/backend/src/vulkan/VulkanSwapChain.cpp
- filament/backend/src/vulkan/VulkanSwapChain.h
- filament/backend/src/vulkan/VulkanTexture.cpp
- filament/backend/src/vulkan/VulkanTexture.h
- filament/include/filament/Engine.h
- filament/include/filament/View.h
- filament/src/Engine.cpp
- filament/src/Material.cpp
- filament/src/MaterialDefinition.cpp
- filament/src/MaterialDefinition.h
- filament/src/MaterialParser.cpp
- filament/src/MaterialParser.h
- filament/src/PostProcessManager.cpp
- filament/src/PostProcessManager.h
- filament/src/RenderPass.cpp
- filament/src/RenderPass.h
- filament/src/Renderer.cpp
- filament/src/RendererUtils.cpp
- filament/src/RendererUtils.h
- filament/src/ShadowMap.cpp
- filament/src/ShadowMap.h
- filament/src/ShadowMapManager.cpp
- filament/src/ShadowMapManager.h
- filament/src/View.cpp
- filament/src/details/Engine.cpp
- filament/src/details/Engine.h
- filament/src/details/Material.cpp
- filament/src/details/Material.h
- filament/src/details/Renderer.cpp
- filament/src/details/Renderer.h
- filament/src/details/View.cpp
- filament/src/details/View.h
- filament/src/ds/ColorPassDescriptorSet.cpp
- filament/src/ds/ColorPassDescriptorSet.h
- filament/src/ds/DescriptorSet.cpp
- filament/src/ds/DescriptorSet.h
- filament/src/ds/SsrPassDescriptorSet.cpp
- ios/CocoaPods/Filament.podspec
- ios/CocoaPods/README.md
- libs/filabridge/include/filament/MaterialChunkType.h
- libs/filabridge/include/filament/MaterialEnums.h
- libs/filabridge/include/private/filament/DescriptorSets.h
- libs/filabridge/include/private/filament/Variant.h
- libs/filabridge/src/DescriptorSets.cpp
- libs/filabridge/src/Variant.cpp
- libs/filamat/include/filamat/MaterialBuilder.h
- libs/filamat/src/Enums.cpp
- libs/filamat/src/MaterialBuilder.cpp
- libs/filamat/src/shaders/CodeGenerator.cpp
- libs/filamat/src/shaders/CodeGenerator.h
- libs/filamat/src/shaders/MaterialInfo.h
- libs/filamat/src/shaders/ShaderGenerator.cpp
- libs/filamat/src/shaders/ShaderGenerator.h
- libs/filamat/src/shaders/SibGenerator.cpp
- libs/filamat/tests/test_filamat.cpp
- libs/gltfio/include/gltfio/Animator.h
- libs/gltfio/include/gltfio/AssetLoader.h
- libs/gltfio/include/gltfio/FilamentAsset.h
- libs/gltfio/include/gltfio/FilamentInstance.h
- libs/gltfio/include/gltfio/ResourceLoader.h
- libs/gltfio/src/Animator.cpp
- libs/gltfio/src/AssetLoader.cpp
- libs/gltfio/src/FFilamentAsset.h
- libs/gltfio/src/FFilamentInstance.h
- libs/gltfio/src/FilamentAsset.cpp
- libs/gltfio/src/FilamentInstance.cpp
- libs/gltfio/src/ResourceLoader.cpp
- libs/matdbg/src/CommonWriter.cpp
- shaders/CMakeLists.txt
- shaders/src/post_process_main.fs
- shaders/src/surface_fog.fs
- shaders/src/surface_main.fs
- web/filament-js/package.json

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used throughout the Filament rendering engine. It serves as a technical reference for engineers to map high-level concepts to their specific implementations in the C++ and backend layers.

## Core Engine Concepts

### Engine
The central hub of the Filament library. It manages the lifecycle of all hardware resources, threading, and the orchestration of the rendering pipeline. The public interface `Engine` is implemented by the internal `FEngine` class.
*   **Implementation**: `FEngine` in [filament/src/details/Engine.h:69-70]().
*   **Key Functions**: 
    *   `Engine::create()`: Initializes the engine and backend [filament/src/Engine.cpp:180-182]().
    *   `FEngine::destroy()`: Handles resource cleanup and shutdown [filament/src/details/Engine.cpp:455-457]().

### Backend / Driver
The hardware abstraction layer that translates Filament's high-level commands into API-specific calls (OpenGL, Vulkan, Metal, WebGPU).
*   **Implementation**: `Driver` interface defined in [filament/backend/include/private/backend/DriverAPI.inc:1-20]().
*   **Variants**:
    *   `OpenGLDriver`: [filament/backend/src/opengl/OpenGLDriver.cpp:180-182]().
    *   `VulkanDriver`: [filament/backend/src/vulkan/VulkanDriver.cpp:63-65]().
    *   `MetalDriver`: [filament/backend/src/metal/MetalDriver.mm:113-115]().

### CommandStream
A thread-safe buffer used to record rendering commands from the frontend (Engine thread) and play them back on the backend (Render thread).
*   **Implementation**: `CommandStream` in [filament/backend/include/private/backend/CommandStream.h:1-50]().
*   **Data Flow**: Commands are serialized into a `CircularBuffer` [filament/src/RenderPass.cpp:41-42]() and dispatched via the `Dispatcher` [filament/backend/src/opengl/OpenGLDriver.cpp:19-20]().

### Entity Component System (ECS)
Filament uses a minimal ECS to manage scene objects. Components like `RenderableManager`, `LightManager`, and `TransformManager` store data in Structure-of-Arrays (SoA) for cache-efficient processing.
*   **Implementation**: 
    *   `RenderableManager`: [filament/src/components/RenderableManager.cpp:1-30]().
    *   `TransformManager`: [filament/src/components/TransformManager.cpp:1-30]().

## Rendering Pipeline Terms

### View
Encapsulates the state required to render a scene, including the camera, viewport, and rendering options (post-processing, shadows, etc.).
*   **Implementation**: `FView` in [filament/src/details/View.h:60-65]().
*   **Key Logic**: `FView::prepare()` handles culling and light setup for the frame [filament/src/View.cpp:1135-1140]().

### RenderPass
A collection of draw commands and state changes required to render a specific part of the frame (e.g., depth pass, color pass).
*   **Implementation**: `RenderPass` in [filament/src/RenderPass.cpp:108-110]().
*   **Sorting**: Commands are sorted using a 64-bit key to minimize state changes [filament/src/RenderPass.cpp:159-162]().

### FrameGraph
A directed acyclic graph (DAG) representing the rendering pipeline. It manages resource lifetimes (textures, buffers) and optimizes the pass execution order.
*   **Implementation**: `FrameGraph` in [filament/src/fg/FrameGraph.cpp:1-50]().

### Froxelizer
A clustered shading implementation that divides the view frustum into "froxels" (frustum-shaped voxels) to efficiently manage light-primitive intersections.
*   **Implementation**: `Froxelizer` in [filament/src/Froxelizer.cpp:1-50]().

## Material System Jargon

### MaterialBuilder
The tool (and API) used to compile material definitions (`.mat` files) into a binary format (`.filamat`) that the engine can consume.
*   **Implementation**: `MaterialBuilder` in [libs/filamat/src/MaterialBuilder.cpp:1-50]().

### Variant
A specific version of a shader generated based on features (e.g., directional lighting, skinning, fog).
*   **Implementation**: `Variant` bitmask in [libs/filabridge/include/filament/MaterialEnums.h:1-30]().

### UBO (Uniform Buffer Object)
Blocks of data sent to the GPU. Filament heavily uses "Global" and "Per-View" UBOs to minimize updates.
*   **Structure**: Defined in `UibStructs.h` [filament/src/private/filament/UibStructs.h:1-100]().

## Domain Concept Mapping

### From Logic to Code Entities
The following diagram maps the high-level rendering flow to the specific classes and files responsible for execution.

**Rendering Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Frontend (Engine Thread)"
        A["Renderer::render(View)"] -- calls --> B["FView::prepare()"]
        B -- "Culling/Lighting" --> C["RenderPassBuilder"]
        C -- "Builds Commands" --> D["RenderPass"]
    end

    subgraph "Command Transport"
        D -- "Serialize" --> E["CommandStream"]
        E -- "CircularBuffer" --> F["CommandStreamDispatcher"]
    end

    subgraph "Backend (Render Thread)"
        F -- "Dispatch" --> G["Driver (Vulkan/GL/Metal)"]
        G -- "Draw Calls" --> H["GPU"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
```
*Sources: [filament/src/Renderer.cpp:41-43](), [filament/src/View.cpp:1135-1140](), [filament/src/RenderPass.cpp:142-150](), [filament/backend/src/opengl/OpenGLDriver.cpp:19-20]().*

### Material Compilation Mapping
The mapping from a high-level material definition to hardware-specific shader code.

**Material Transformation Pipeline**
```mermaid
graph LR
    Input[".mat File"] --> MB["MaterialBuilder"]
    MB -- "GLSL Generation" --> CG["CodeGenerator"]
    CG -- "Optimization" --> SG["ShaderGenerator"]
    SG -- "Cross-Compile" --> SPIRV["SPIRV-Cross"]
    SPIRV -- "Output" --> Final["GLSL/MSL/SpirV"]

    subgraph "Code Entities"
        MB_C["MaterialBuilder.cpp"]
        CG_C["CodeGenerator.cpp"]
        SG_C["ShaderGenerator.cpp"]
    end

    MB -.-> MB_C
    CG -.-> CG_C
    SG -.-> SG_C
```
*Sources: [libs/filamat/src/MaterialBuilder.cpp:1-50](), [libs/filamat/src/shaders/CodeGenerator.cpp:1-50](), [libs/filamat/src/shaders/ShaderGenerator.cpp:1-50]().*

## Common Abbreviations

| Abbreviation | Full Name | Context | Code Pointer |
| :--- | :--- | :--- | :--- |
| **IBL** | Image-Based Lighting | Environment lighting from HDR textures. | [filament/src/details/Engine.h:19-20]() |
| **SSAO** | Screen-Space Ambient Occlusion | Post-processing effect for local occlusion. | [filament/src/PostProcessManager.cpp:37-38]() |
| **TAA** | Temporal Anti-Aliasing | Anti-aliasing using historical frame data. | [filament/src/PostProcessManager.cpp:28-29]() |
| **CSM** | Cascaded Shadow Maps | Shadow mapping for directional lights. | [filament/src/ShadowMapManager.cpp:1-50]() |
| **VSM** | Variance Shadow Maps | Soft shadow technique using statistical moments. | [filament/src/PostProcessManager.cpp:32-33]() |
| **EASU** | Edge Adaptive Spatial Upsampling | Part of AMD FSR for image upscaling. | [filament/src/PostProcessManager.cpp:228-229]() |

## Resource Lifecycle
Filament uses a "Handle" system to refer to GPU resources. This allows the Engine to manage memory safely across threads.

**Resource Handle Workflow**
```mermaid
sequenceDiagram
    participant FE as FEngine
    participant H as HandleAllocator
    participant B as Backend (Driver)
    
    FE->>H: allocateHandle()
    H-->>FE: Handle<Texture>
    FE->>B: createTexture(Handle, ...)
    Note over B: GPU Resource Allocated
    FE->>B: destroyTexture(Handle)
    B-->>H: deallocateHandle()
```
*Sources: [filament/backend/src/vulkan/VulkanDriver.cpp:27-28](), [filament/backend/src/opengl/OpenGLDriver.cpp:38-40](), [filament/backend/src/metal/MetalDriver.mm:118-122]().*