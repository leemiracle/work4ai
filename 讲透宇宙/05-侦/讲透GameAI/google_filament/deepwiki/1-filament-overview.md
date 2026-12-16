<!-- source: DeepWiki mcp.deepwiki.com · repo google/filament · page 1 Filament Overview · fetched 2026-11-12 -->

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

