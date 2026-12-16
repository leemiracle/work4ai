<!-- source: DeepWiki mcp.deepwiki.com · repo turanszkij/WickedEngine · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- WickedEngine/offlineshadercompiler.cpp
- WickedEngine/shaders/Shaders_SOURCE.vcxitems
- WickedEngine/shaders/Shaders_SOURCE.vcxitems.filters
- WickedEngine/wiEnums.h
- WickedEngine/wiRenderer.cpp
- WickedEngine/wiRenderer.h
- WickedEngine/wiVersion.cpp
- features.txt

</details>



## Purpose and Scope

This document provides a comprehensive overview of WickedEngine's architecture, major subsystems, and design principles. It introduces the engine's core concepts and how the main components fit together to form a complete real-time 3D rendering system.

For specific subsystem details, see:
- Application lifecycle and render paths: [Application Framework and Render Paths](#1.2)
- Scene management and ECS architecture: [Scene System](#2)
- Core rendering pipeline: [Core Rendering System](#3)
- Graphics API abstraction: [Graphics Device Abstraction](#4)
- Shader compilation and management: [Shader System](#5)
- Asset loading and management: [Asset Pipeline](#7)
- Lua scripting integration: [Scripting and Extensibility](#9)
- Editor application: [Editor System](#10)

---

## What is WickedEngine

WickedEngine is an open-source real-time 3D rendering engine implemented in C++17 with modern graphics API support. The engine is designed as both a standalone 3D editor and a framework for building graphics applications.

**Current Version:** 0.72.15 (major.minor.revision)

**Primary Use Cases:**
- C++ framework for graphics projects
- Standalone 3D editor application
- Learning resource for modern rendering techniques
- Lua-scriptable game engine

**Sources:** [WickedEngine/wiVersion.cpp:5-31](), [README.md:1-25]()

---

## Architecture Philosophy

WickedEngine follows several key architectural principles:

| Principle | Implementation |
|-----------|----------------|
| **Data-Oriented Design** | Entity-Component-System (ECS) architecture for scene management |
| **Graphics API Abstraction** | Single codebase supporting DirectX 11/12, Vulkan, and Metal |
| **Modern Rendering** | Physically-based rendering, ray tracing, global illumination |
| **Cross-Platform** | Windows, Linux, macOS, Xbox Series, PlayStation 5 |
| **Extensibility** | Lua scripting API for runtime control |
| **Job-Based Parallelism** | Multi-threaded rendering and simulation via `wi::jobsystem` |

**Sources:** [README.md:31-36](), [features.txt:74]()

---

## Platform and API Support

### Platform Support Matrix

```mermaid
graph TB
    Engine["WickedEngine Core"]
    
    Windows["Windows 10+<br/>Primary Platform"]
    Linux["Linux<br/>SDL2 Backend"]
    MacOS["Mac OS<br/>Cocoa/Metal"]
    Xbox["Xbox Series X/S<br/>Private Extensions"]
    PS5["PlayStation 5<br/>Private Extensions"]
    
    DX12["DirectX 12<br/>Windows Default"]
    DX11["DirectX 11<br/>Legacy Support"]
    Vulkan["Vulkan<br/>Cross-platform"]
    Metal["Metal<br/>Apple Platforms"]
    
    Engine --> Windows
    Engine --> Linux
    Engine --> MacOS
    Engine --> Xbox
    Engine --> PS5
    
    Windows --> DX12
    Windows --> DX11
    Windows --> Vulkan
    Linux --> Vulkan
    MacOS --> Metal
    Xbox --> DX12
    PS5 -.-> Engine
    
    style Engine fill:#fff,stroke:#333,stroke-width:3px
```

### Command Line Arguments

Applications built with WickedEngine accept command-line arguments for graphics configuration:

| Argument | Purpose |
|----------|---------|
| `vulkan` | Use Vulkan on Windows instead of DirectX 12 |
| `debugdevice` | Enable graphics API validation layer |
| `gpuvalidation` | Enable GPU-based validation (DX12) |
| `igpu` | Prefer integrated GPU |
| `amdgpu`, `nvidiagpu`, `intelgpu` | Prefer specific GPU vendor |
| `alwaysactive` | Prevent pausing when window loses focus |

**Sources:** [README.md:226-267]()

---

## Core Namespace Organization

WickedEngine code is organized into several primary namespaces:

**Core Namespace Hierarchy Diagram**

```mermaid
graph TB
    wi["wi::<br/>Root Namespace"]
    
    wi_renderer["wi::renderer<br/>Core Rendering System<br/>2726.69 importance"]
    wi_scene["wi::scene<br/>Scene & ECS<br/>590.13 importance"]
    wi_graphics["wi::graphics<br/>Graphics Device Abstraction<br/>739.47 importance"]
    wi_ecs["wi::ecs<br/>Entity-Component System"]
    
    wi_helper["wi::helper<br/>Utility Functions"]
    wi_jobsystem["wi::jobsystem<br/>Parallel Job Execution"]
    wi_backlog["wi::backlog<br/>Console/Logging"]
    wi_audio["wi::audio<br/>3D Audio (XAudio2)"]
    wi_input["wi::input<br/>Input Handling"]
    
    wi_lua["wi::lua<br/>Scripting API Bindings<br/>176.17 importance"]
    wi_gui["wi::gui<br/>GUI Framework<br/>228.35 importance"]
    
    wi_resourcemanager["wi::resourcemanager<br/>Asset Loading & Caching<br/>272.72 importance"]
    wi_shadercompiler["wi::shadercompiler<br/>Runtime Shader Compilation"]
    
    wi --> wi_renderer
    wi --> wi_scene
    wi --> wi_graphics
    wi --> wi_ecs
    wi --> wi_helper
    wi --> wi_jobsystem
    wi --> wi_backlog
    wi --> wi_audio
    wi --> wi_input
    wi --> wi_lua
    wi --> wi_gui
    wi --> wi_resourcemanager
    wi --> wi_shadercompiler
    
    wi_scene --> wi_ecs
    wi_renderer --> wi_graphics
    wi_renderer --> wi_scene
    wi_lua --> wi_renderer
    wi_lua --> wi_scene
```

**Key Namespace Purposes:**

- **`wi::renderer`**: Central rendering system, highest importance (2726.69). Contains all rendering logic, shader management, and draw commands.
- **`wi::scene`**: Scene graph and entity-component-system implementation (590.13 importance).
- **`wi::graphics`**: Hardware abstraction layer for DirectX, Vulkan, and Metal.
- **`wi::ecs`**: Pure ECS implementation with component managers.
- **`wi::Application`**: Application lifecycle management and render path system.

**Sources:** [WickedEngine/wiRenderer.cpp:50-51](), [WickedEngine/wiRenderer.h:27]()

---

## System Initialization Flow

### Application Bootstrap Sequence

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant wiApp as "wi::Application"
    participant Renderer as "wi::renderer"
    participant GraphicsDevice as "wi::graphics::GraphicsDevice"
    participant Scene as "wi::scene::Scene"
    
    App->>wiApp: Create application
    App->>wiApp: SetWindow(hWnd)
    
    App->>wiApp: Run() - First Call
    
    wiApp->>Renderer: Initialize()
    Renderer->>GraphicsDevice: Create device (DX12/Vulkan/Metal)
    GraphicsDevice-->>Renderer: Device ready
    
    Renderer->>Renderer: LoadShaders()
    Note over Renderer: Load from wiShaderDump.h or compile runtime
    
    Renderer->>Renderer: Create buffers, textures, samplers
    Renderer-->>wiApp: Initialization complete
    
    App->>wiApp: ActivatePath(RenderPath3D)
    wiApp->>Scene: GetScene()
    
    loop Every Frame
        App->>wiApp: Run()
        wiApp->>Scene: Update(dt)
        wiApp->>Renderer: DrawScene()
        Renderer->>GraphicsDevice: Submit commands
        GraphicsDevice->>GraphicsDevice: Present
    end
```

**Initialization Responsibilities:**

1. **Application**: Window creation, event loop
2. **Renderer**: Shader compilation, GPU resource creation, pipeline state objects
3. **GraphicsDevice**: Graphics API initialization, command queues
4. **Scene**: Entity and component manager creation

**Sources:** [README.md:97-115](), [WickedEngine/wiRenderer.cpp:863-1040]()

---

## Major Subsystems Overview

### High-Level System Dependencies

```mermaid
graph TB
    subgraph "User Layer"
        Editor["Editor<br/>(EditorComponent)<br/>436.86"]
        UserApp["User Application<br/>(wi::Application)"]
        Scripting["Lua Scripting<br/>(wi::lua)<br/>176.17"]
    end
    
    subgraph "Application Framework"
        RenderPath3D["RenderPath3D<br/>Main 3D Pipeline<br/>147.41"]
        RenderPath2D["RenderPath2D<br/>2D/UI Rendering"]
        Application["wi::Application<br/>Lifecycle Manager"]
    end
    
    subgraph "Core Scene Management"
        Scene["wi::scene::Scene<br/>ECS Container<br/>590.13"]
        ComponentLibrary["ComponentLibrary<br/>Component Managers"]
        Serialization["wi::Archive<br/>Serialization System"]
    end
    
    subgraph "Rendering Core"
        Renderer["wi::renderer<br/>Rendering Coordinator<br/>2726.69"]
        Visibility["Visibility System<br/>Culling & Packing"]
        PostProcess["Post-Processing<br/>TAA, SSAO, DOF, etc."]
        GI["Global Illumination<br/>SurfelGI, DDGI, VXGI"]
    end
    
    subgraph "Graphics Abstraction"
        GraphicsDevice["wi::graphics::GraphicsDevice<br/>739.47"]
        ShaderSystem["Shader System<br/>213.74"]
        CommandLists["Command Lists<br/>Graphics/Compute/Copy"]
    end
    
    subgraph "Resource Management"
        ResourceMgr["wi::resourcemanager<br/>272.72"]
        ModelImporter["Model Importers<br/>GLTF, OBJ, FBX"]
        TextureStreaming["Texture Streaming"]
    end
    
    Editor --> RenderPath3D
    UserApp --> Application
    Scripting --> Renderer
    Scripting --> Scene
    
    Application --> RenderPath3D
    Application --> RenderPath2D
    RenderPath3D --> Renderer
    RenderPath3D --> Visibility
    
    Renderer --> Scene
    Renderer --> PostProcess
    Renderer --> GI
    Renderer --> GraphicsDevice
    Renderer --> ShaderSystem
    
    Scene --> ComponentLibrary
    Scene --> Serialization
    
    GraphicsDevice --> CommandLists
    GraphicsDevice --> ShaderSystem
    
    ResourceMgr --> ModelImporter
    ResourceMgr --> TextureStreaming
    ResourceMgr --> Scene
```

**Sources:** Diagram synthesized from high-level system architecture in context.

### Subsystem Responsibilities

#### 1. Renderer (`wi::renderer`)
**Importance Score: 2726.69** - The heart of the engine.

Primary responsibilities:
- Coordinate all rendering operations
- Manage GPU resource lifecycles (buffers, textures, samplers)
- Execute render passes (depth prepass, forward/deferred, post-processing)
- Handle visibility culling and shadow map packing
- Implement global illumination (SurfelGI, DDGI, VXGI)
- Manage shader loading and compilation

Key functions:
- `wi::renderer::Initialize()` - One-time engine initialization
- `wi::renderer::UpdatePerFrameData()` - CPU-side per-frame updates
- `wi::renderer::UpdateRenderData()` - GPU buffer uploads
- `wi::renderer::DrawScene()` - Main scene rendering
- `wi::renderer::ProcessDeferredTextureRequests()` - MIP generation, compression

**Sources:** [WickedEngine/wiRenderer.h:27-760](), [WickedEngine/wiRenderer.cpp:50-860]()

#### 2. Scene System (`wi::scene::Scene`)
**Importance Score: 590.13** - Central data storage.

Uses pure ECS architecture where:
- Entities are integer IDs
- Components are stored in dense arrays per component type
- Systems iterate over component arrays

Core component types:
- `TransformComponent` - Position, rotation, scale, hierarchy
- `MeshComponent` - Vertex/index buffers, LOD support
- `MaterialComponent` - PBR properties, 15 texture slots
- `ObjectComponent` - Instance data, render flags
- `AnimationComponent` - Skeletal/morph target animation
- `LightComponent` - Directional, point, spot, rectangle lights
- `CameraComponent` - View/projection matrices

**Sources:** Scene system details referenced in provided diagrams.

#### 3. Graphics Device (`wi::graphics::GraphicsDevice`)
**Importance Score: 739.47** - Platform abstraction.

Provides unified interface over:
- DirectX 11 (`GraphicsDevice_DX11`)
- DirectX 12 (`GraphicsDevice_DX12`)
- Vulkan (`GraphicsDevice_Vulkan`)
- Metal (`GraphicsDevice_Metal`)

Key abstractions:
- Command lists (graphics, compute, copy, video queues)
- GPU resources (buffers, textures, samplers)
- Pipeline state objects (PSO)
- Descriptor management (bindless system supporting 500k+ descriptors)
- Synchronization primitives (fences, barriers)

**Sources:** [WickedEngine/wiRenderer.h:60-67]()

#### 4. Shader System
**Importance Score: 213.74**

Shader loading strategies:
1. **Embedded Shaders** (`wiShaderDump.h`): Precompiled binary blob
2. **Runtime Compilation**: On-demand shader compilation via `wi::shadercompiler`

Shader format support:
- HLSL5 (DirectX 11)
- HLSL6 (DirectX 12, Xbox)
- SPIRV (Vulkan)
- Metal (Apple platforms)

The engine defines **428 shader types** across:
- Vertex shaders (VS)
- Pixel shaders (PS)
- Compute shaders (CS)
- Hull/Domain shaders (HS/DS) for tessellation
- Mesh/Amplification shaders (MS/AS)
- Ray tracing shaders (LIB)

**Sources:** [WickedEngine/wiEnums.h:109-428](), [WickedEngine/offlineshadercompiler.cpp:18-365]()

#### 5. Resource Manager (`wi::resourcemanager`)
**Importance Score: 272.72**

Manages:
- Centralized resource caching
- Texture streaming (base mips resident, on-demand higher mips)
- Model import from external formats
- Audio file loading
- Script file management

Supported model formats:
- Native: `.wiscene` (versioned `wi::Archive` format)
- Import: `.gltf`, `.glb`, `.obj`, `.fbx`, `.vrm`

**Sources:** Resource management details from provided diagrams.

#### 6. GUI Framework (`wi::gui`)
**Importance Score: 228.35**

Widget hierarchy system providing:
- Window, Button, Slider, ComboBox
- TextInput, TreeList
- Theme system with localization
- Parent-child relationships
- Event handling

Used extensively by the Editor.

**Sources:** GUI framework referenced in provided diagrams.

#### 7. Lua Scripting (`wi::lua`)
**Importance Score: 176.17**

Exposes engine functionality through bound namespaces:
- `renderer_BindLua` - Rendering control, debug drawing
- `scene_BindLua` - Entity creation, component access
- `input_BindLua` - Keyboard/mouse/controller input
- `audio_BindLua` - Sound playback
- `physics_BindLua` - Collision queries, forces

Process management via coroutines with signals.

**Sources:** [README.md:151-196]()

#### 8. Editor (`EditorComponent`)
**Importance Score: 436.86**

Built as a `RenderPath2D` with specialized windows:
- GraphicsWindow - Rendering settings
- AnimationWindow - Keyframe editor
- MaterialWindow - PBR editor
- ComponentsWindow - Entity inspector
- ContentBrowser - Asset management

Includes history system using `wi::Archive` for undo/redo.

**Sources:** Editor details from provided diagrams.

---

## Shader Compilation Pipeline

### Shader Loading Strategies

```mermaid
graph TD
    LoadShader["LoadShader()<br/>Request Shader"]
    
    CheckDump{"Shader Dump<br/>Enabled?"}
    DumpExists{"Shader in<br/>wiShaderDump.h?"}
    LoadFromDump["Decompress & Load<br/>from Embedded Dump"]
    
    CheckOutdated{"Shader<br/>Outdated?"}
    CompileShader["wi::shadercompiler::Compile()<br/>Runtime Compilation"]
    SaveBinary["Save Compiled Binary<br/>to Disk"]
    LoadFromDisk["Load Shader Binary<br/>from Disk"]
    
    CreateShader["GraphicsDevice::CreateShader()<br/>API-specific Upload"]
    
    ShaderReady["Shader Ready for Use"]
    Error["Shader Missing/Failed<br/>Increment Error Counter"]
    
    LoadShader --> CheckDump
    
    CheckDump -->|Yes| DumpExists
    DumpExists -->|Yes| LoadFromDump
    LoadFromDump --> CreateShader
    DumpExists -->|No| CheckOutdated
    
    CheckDump -->|No| CheckOutdated
    CheckOutdated -->|Yes| CompileShader
    CompileShader --> SaveBinary
    SaveBinary --> LoadFromDisk
    CheckOutdated -->|No| LoadFromDisk
    
    LoadFromDisk --> CreateShader
    LoadFromDisk -->|Failed| Error
    CreateShader --> ShaderReady
```

### Shader Dump Generation

The offline shader compiler (`offlineshadercompiler.cpp`) can generate `wiShaderDump.h`:

```cpp
// Example shader dump structure (conceptual)
namespace wiShaderDump {
    struct ShaderData {
        const uint8_t* data;
        size_t size;
    };
    std::unordered_map<std::string, ShaderData> shaderdump = {
        {"shaders/hlsl6/objectVS_common.cso", {data_blob, size}},
        // ... hundreds more shaders
    };
}
```

**Build Process:**
1. Compile offline shader compiler
2. Run with desired targets: `offlineshadercompiler.exe hlsl6 spirv metal shaderdump`
3. Generates `wiShaderDump.h` with all shaders as compressed byte arrays
4. Rebuild engine with embedded shaders

**Sources:** [WickedEngine/wiRenderer.cpp:64-78](), [WickedEngine/wiRenderer.cpp:761-860](), [WickedEngine/offlineshadercompiler.cpp:1-8]()

---

## Render Pipeline Architecture

### Frame Execution Flow

```mermaid
graph TD
    BeginFrame["Frame Start<br/>wi::Application::Run()"]
    
    CPUUpdate["CPU Update Phase<br/>Scene::Update(dt)"]
    UpdateAnimations["Update Animations<br/>Skeletal, Morph Targets"]
    UpdatePhysics["Update Physics<br/>Rigid/Soft Body"]
    UpdateTransforms["Update Transforms<br/>Hierarchy Propagation"]
    
    Visibility["Visibility Culling<br/>wi::renderer::UpdateVisibility()"]
    FrustumCull["Frustum Culling"]
    OcclusionCull["Occlusion Culling"]
    ShadowPacking["Shadow Map Packing"]
    
    PerFrameData["Update Per-Frame Data<br/>wi::renderer::UpdatePerFrameData()"]
    GPUUpload["Upload to GPU<br/>wi::renderer::UpdateRenderData()"]
    UploadInstances["instanceBuffer Upload"]
    UploadGeometry["geometryBuffer Upload"]
    UploadMaterials["materialBuffer Upload"]
    
    Prepass["Depth Prepass<br/>Z-buffer, Velocity, Normals"]
    ShadowMaps["Shadow Map Rendering<br/>DrawShadowmaps()"]
    
    MainPass["Main Rendering Pass<br/>DrawScene()"]
    OpaqueForward["Opaque Forward+<br/>Tiled Light Culling"]
    Transparent["Transparent Objects<br/>Back-to-Front Sorted"]
    
    PostProcessing["Post-Processing<br/>ProcessDeferredTextureRequests()"]
    TAA["Temporal AA"]
    SSAO["SSAO/HBAO/MSAO"]
    SSR["Screen-Space Reflections"]
    DOF["Depth of Field"]
    MotionBlur["Motion Blur"]
    Bloom["Bloom"]
    Tonemap["Tonemap & Color Grading"]
    
    Present["Present to Screen<br/>GraphicsDevice::Present()"]
    
    BeginFrame --> CPUUpdate
    CPUUpdate --> UpdateAnimations
    CPUUpdate --> UpdatePhysics
    CPUUpdate --> UpdateTransforms
    
    UpdateTransforms --> Visibility
    Visibility --> FrustumCull
    Visibility --> OcclusionCull
    Visibility --> ShadowPacking
    
    ShadowPacking --> PerFrameData
    PerFrameData --> GPUUpload
    GPUUpload --> UploadInstances
    GPUUpload --> UploadGeometry
    GPUUpload --> UploadMaterials
    
    UploadMaterials --> Prepass
    Prepass --> ShadowMaps
    ShadowMaps --> MainPass
    
    MainPass --> OpaqueForward
    OpaqueForward --> Transparent
    
    Transparent --> PostProcessing
    PostProcessing --> TAA
    PostProcessing --> SSAO
    PostProcessing --> SSR
    PostProcessing --> DOF
    PostProcessing --> MotionBlur
    PostProcessing --> Bloom
    PostProcessing --> Tonemap
    
    Tonemap --> Present
```

**Key Render Pass Types** (`wi::enums::RENDERPASS`):
- `RENDERPASS_PREPASS` - Depth/velocity/normal prepass
- `RENDERPASS_MAIN` - Forward+ main pass with PBR shading
- `RENDERPASS_SHADOW` - Shadow map rendering
- `RENDERPASS_VOXELIZE` - Voxel GI voxelization
- `RENDERPASS_ENVMAPCAPTURE` - Environment probe capture

**Sources:** [WickedEngine/wiRenderer.h:209-285](), [WickedEngine/wiEnums.h:48-58]()

---

## GPU Buffer Architecture

### Instance Data Flow

```mermaid
graph LR
    subgraph "CPU Side (wi::scene)"
        Objects["ObjectComponent<br/>Vector of structs"]
        Meshes["MeshComponent<br/>Vector of structs"]
        Materials["MaterialComponent<br/>Vector of structs"]
        Transforms["TransformComponent<br/>Vector of structs"]
    end
    
    subgraph "Upload Process"
        InstanceArray["ShaderMeshInstance[]<br/>Per-object data"]
        GeometryArray["ShaderGeometry[]<br/>Per-mesh data"]
        MaterialArray["ShaderMaterial[]<br/>Per-material data"]
    end
    
    subgraph "GPU Buffers"
        InstanceBuffer["instanceBuffer<br/>GPUBuffer<br/>SHADER_RESOURCE"]
        GeometryBuffer["geometryBuffer<br/>GPUBuffer<br/>SHADER_RESOURCE"]
        MaterialBuffer["materialBuffer<br/>GPUBuffer<br/>SHADER_RESOURCE"]
    end
    
    subgraph "GPU Shaders"
        ObjectShader["objectVS_common.hlsl<br/>Vertex Shader"]
        PixelShader["objectPS.hlsl<br/>Pixel Shader"]
    end
    
    Objects --> InstanceArray
    Meshes --> GeometryArray
    Materials --> MaterialArray
    Transforms --> InstanceArray
    
    InstanceArray --> InstanceBuffer
    GeometryArray --> GeometryBuffer
    MaterialArray --> MaterialBuffer
    
    InstanceBuffer --> ObjectShader
    GeometryBuffer --> ObjectShader
    MaterialBuffer --> PixelShader
    
    ObjectShader --> PixelShader
```

**Buffer Upload Strategies:**
- **UMA (Unified Memory Architecture)**: Direct CPU write to GPU-visible memory
- **Non-UMA**: Staging buffer → copy command → GPU buffer

**Bindless Resource System:**
The renderer uses descriptor arrays to bind up to **500,000+ resources** without per-draw descriptor updates. Each buffer index directly maps to shader resource indices.

**Sources:** GPU buffer details from provided diagrams.

---

## File Organization

### Primary Directory Structure

```
WickedEngine/
├── WickedEngine/              # Core engine library
│   ├── wiRenderer.cpp/.h      # Central rendering system
│   ├── wiScene.cpp/.h         # Scene & ECS
│   ├── wiGraphicsDevice_*.cpp # Platform-specific backends
│   ├── wiApplication.cpp/.h   # Application framework
│   ├── shaders/               # HLSL shader source
│   │   ├── *.hlsl             # Shader source files
│   │   ├── *.hlsli            # Shader includes
│   │   └── ShaderInterop_*.h  # CPU/GPU shared structures
│   └── wiShaderDump.h         # (Generated) Embedded shaders
├── Editor/                    # Editor application
│   └── EditorComponent.cpp/.h # Main editor logic
├── Content/
│   ├── models/                # Example models
│   ├── scripts/               # Lua scripts
│   └── Documentation/         # Manuals
└── BUILD/                     # Build output directory
```

**Critical Headers for Understanding the Engine:**

| Header | Purpose |
|--------|---------|
| `WickedEngine.h` | Main include file, includes all subsystems |
| `wiRenderer.h` | Renderer API, resource types, render functions |
| `wiScene.h` | Scene class, component types |
| `wiGraphicsDevice.h` | Graphics abstraction interface |
| `wiEnums.h` | Engine-wide enumerations |
| `shaders/ShaderInterop_Renderer.h` | CPU/GPU shared structures |

**Sources:** File organization from provided file paths.

---

## Build System Overview

### Multi-Platform Build Strategy

WickedEngine supports three primary build systems:

**1. MSBuild (Windows/Consoles)**
- `WickedEngine.sln` - Visual Studio solution
- Platform targets: Win32, x64, ARM, ARM64
- Configuration types: Debug, Release

**2. CMake (Cross-Platform)**
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
```
- Supports: Windows (MSVC, clang), Linux (gcc, clang)
- Optional CCache for build acceleration

**3. Xcode (macOS)**
- `WickedEngine/WickedEngine.xcodeproj`
- `Editor/Editor.xcodeproj`
- Links to Metal, AppKit frameworks

**Shader Compilation:**
Two-pass build for embedded shaders:
1. Build offline shader compiler
2. Run compiler with `shaderdump` argument → generates `wiShaderDump.h`
3. Rebuild engine with `#define SHADERDUMP_ENABLED`

**Sources:** [README.md:38-93](), [WickedEngine/offlineshadercompiler.cpp:377-457]()

---

## Initialization Example

### Minimal Application Code

```cpp
// User application entry point
#include "WickedEngine.h"

int main()
{
    // Create application instance
    wi::Application application;
    
    // Set window handle (platform-specific)
    application.SetWindow(hWnd);
    
    // Initialize asynchronously on first Run() call
    // Or explicitly: application.Initialize();
    
    // Create and activate a 3D render path
    wi::RenderPath3D renderPath;
    application.ActivatePath(&renderPath);
    
    // Load a model into the global scene
    wi::scene::Scene& scene = wi::scene::GetScene();
    wi::scene::LoadModel("model.wiscene");
    
    // Main loop
    while (running) {
        application.Run(); // Updates, renders, presents
    }
    
    return 0;
}
```

**Key Initialization Steps:**
1. `wi::Application` manages window, input, timing
2. `RenderPath3D` or `RenderPath2D` determines rendering mode
3. `wi::scene::GetScene()` returns global scene instance
4. `wi::scene::LoadModel()` imports models via resource manager
5. `application.Run()` executes full frame loop

**Sources:** [README.md:97-149]()

---

## Feature Highlights

WickedEngine implements a comprehensive set of modern rendering features:

### Rendering Features

**Physically-Based Rendering:**
- PBR material workflow (metallic-roughness)
- Multiple BRDF models
- Image-based lighting
- Environment probes (static, real-time, parallax-corrected)

**Global Illumination:**
- **SurfelGI**: Surfel-based ray traced GI
- **DDGI**: Dynamic Diffuse Global Illumination (probe-based)
- **VXGI**: Voxel Global Illumination (voxel cone tracing)
- **RTDiffuse**: Ray traced diffuse lighting

**Advanced Lighting:**
- Tiled forward+ rendering (2.5D light culling)
- Directional lights with cascaded shadow maps
- Point/spot lights with shadow cubemaps
- Rectangle area lights
- Volumetric light scattering

**Post-Processing:**
- Temporal Anti-Aliasing (TAA)
- Multiple AO techniques (SSAO, HBAO, MSAO, RTAO)
- Screen-space reflections (SSR) with temporal filtering
- Ray traced reflections
- Depth of field (bokeh)
- Motion blur (per-object velocity)
- Bloom, lens flare, chromatic aberration
- FSR 1.0, FSR 2.0 upscaling
- Tonemap operators, color grading

**Sources:** [features.txt:1-95]()

### Animation & Physics

**Animation System:**
- Skeletal animation (with skinning on GPU)
- Morph target animation
- Inverse kinematics
- Animation retargeting
- Humanoid rig support (VRM)
- Expression system (VRM blend shapes)

**Physics System:**
- Rigid body dynamics
- Soft body simulation
- Ragdoll physics
- Vehicle physics
- Character controllers
- Collision detection with BVH

**Sources:** [features.txt:11-12,43,77-78]()

### Particle Systems

**Emitted Particles:**
- GPU-driven particle simulation
- SPH (Smoothed Particle Hydrodynamics) fluid simulation
- Depth buffer collisions
- Mesh emitters
- Soft particles with lighting

**Hair Particles:**
- GPU hair simulation
- Vegetation rendering
- Physics-driven strands

**Sources:** [features.txt:31-33]()

---

## Version Information

Current engine version is defined in `wiVersion.cpp`:

```cpp
namespace wi::version {
    const int major = 0;      // Main engine core
    const int minor = 72;     // Minor features, breaking changes
    const int revision = 15;  // Bug fixes, refactors
}
```

**Version String:** `0.72.15`

**Scene Format Version:** 93 (backward compatible to version 22)

**API Stability:** The engine is pre-1.0, meaning breaking changes may occur between minor versions.

**Sources:** [WickedEngine/wiVersion.cpp:5-31]()

---

## Extension Points

WickedEngine provides several extension mechanisms:

### 1. Custom Shaders
Register custom pixel shaders via `wi::renderer::RegisterCustomShader()`:
- Integrates with material system
- Receives same inputs as built-in PBR shaders
- Can implement custom shading models

### 2. Render Path Overrides
Create custom render paths by inheriting from `wi::RenderPath`:
- Override `Update()`, `Render()`, `Compose()` methods
- Full control over rendering sequence
- Example: `RenderPath3D` implements deferred/forward pipeline

### 3. Lua Scripting
Expose custom functionality to Lua:
- Follow binding patterns in `*_BindLua.cpp` files
- Register functions in Lua state during initialization
- Access from scripts via `dofile()` or console

### 4. Component Extension
Add custom components to ECS:
- Create new `ComponentManager<T>` instance
- Register with `ComponentLibrary`
- Update in `Scene::Update()` or custom system

**Sources:** Custom shader details from [WickedEngine/wiRenderer.cpp:381-393]()

---

## Performance Considerations

### Multi-Threading Strategy

WickedEngine uses `wi::jobsystem` for parallelism:

**Job System Contexts:**
- Main thread: Application logic, input handling
- Worker threads: Scene updates, visibility culling, shader compilation
- GPU timeline: Asynchronous command submission

**Synchronization Points:**
- `wi::jobsystem::context` - Scope-based job grouping
- `wi::jobsystem::Wait(context)` - Explicit synchronization
- `wi::jobsystem::Execute()` - Fire-and-forget tasks

**Example: Parallel Scene Updates**
```cpp
wi::jobsystem::context ctx;
for (each system) {
    wi::jobsystem::Execute(ctx, [](wi::jobsystem::JobArgs args) {
        // Update system in parallel
    });
}
wi::jobsystem::Wait(ctx); // Wait for all updates
```

### Memory Optimization

**Data-Oriented Design:**
- Components stored in contiguous arrays (`wi::vector<T>`)
- Cache-friendly iteration patterns
- Minimal indirection

**GPU Memory Management:**
- Bindless descriptors reduce CPU overhead
- Shared geometry buffers for instancing
- Texture streaming for memory pressure control
- Sparse texture support for virtual texturing

**Sources:** Multi-threading references from provided diagrams.

---

## Getting Help

### Documentation Resources

- **C++ API Documentation**: `Content/Documentation/WickedEngine-Documentation.md`
- **Lua Scripting API**: `Content/Documentation/ScriptingAPI-Documentation.md`
- **Editor Manual**: `Content/Documentation/WickedEditor-Manual.pdf`
- **Feature List**: [features.txt]()
- **Example Projects**: `Samples/` directory

### Community & Support

- **Forum**: https://wickedengine.net/forum/
- **Discord**: Active community for real-time help
- **GitHub Issues**: Bug reports and feature requests
- **Contributors**: Check [contributors list](https://github.com/turanszkij/WickedEngine/graphs/contributors)

**Sources:** [README.md:17-25]()

---

## Next Steps

After understanding this overview, explore specific subsystems:

1. **[Getting Started and Build System](#1.1)** - Set up development environment
2. **[Scene System](#2)** - Understand ECS architecture and component types
3. **[Core Rendering System](#3)** - Learn rendering pipeline details
4. **[Shader System](#5)** - Explore shader compilation and material system
5. **[Editor System](#10)** - Use the editor for content creation

**Sources:** Document structure from provided table of contents.

---

