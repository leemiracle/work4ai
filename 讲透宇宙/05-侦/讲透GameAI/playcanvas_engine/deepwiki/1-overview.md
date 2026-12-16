<!-- source: DeepWiki mcp.deepwiki.com · repo playcanvas/engine · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .nvmrc
- README-ja.md
- README-kr.md
- README-zh.md
- README.md
- src/core/constants.js
- src/core/tracing.js
- src/deprecated/deprecated.js
- src/framework/app-base.js
- src/framework/asset/asset-file.js
- src/framework/asset/asset-list-loader.js
- src/framework/asset/asset-reference.js
- src/framework/asset/asset-registry.js
- src/framework/asset/asset.js
- src/framework/asset/constants.js
- src/index.js
- test/scene/graph-node.test.mjs

</details>



## Purpose and Scope

This document provides a high-level introduction to the PlayCanvas Engine, an open-source game engine built on WebGL and WebGPU. It covers the engine's purpose, architecture, key features, module organization, and how it fits into the broader PlayCanvas ecosystem.

For information about specific subsystems, see:
- Build system and development workflow: [Build and Development](#1.1)
- Getting started with examples: [Examples and Getting Started](#1.2)
- Core architecture patterns: [Core Architecture](#2)
- Graphics rendering pipeline: [Graphics System](#3)
- Component systems: [Component Systems](#4)

## What is the PlayCanvas Engine?

The PlayCanvas Engine is an open-source framework for building interactive 3D web applications. It provides a complete set of tools for game development, including:

- Graphics rendering using WebGL2 and WebGPU
- Scene management with a hierarchical entity-component system
- Asset loading and management
- Physics simulation
- Input handling (mouse, keyboard, touch, gamepads, XR controllers)
- UI system
- Audio playback
- Animation system

The engine is written in JavaScript/TypeScript and runs entirely in the browser without requiring plugins or special runtime environments.

**Sources:** [README.md:1-46](), [src/index.js:1-45]()

## Key Entry Points

The engine's primary classes that developers interact with are:

| Class | Purpose | File Location |
|-------|---------|---------------|
| `AppBase` | Base application class managing lifecycle and core systems | [src/framework/app-base.js:127-1574]() |
| `Application` | Full-featured application class with all component systems | [src/framework/application.js]() |
| `Entity` | Scene graph node with component-based functionality | [src/framework/entity.js]() |
| `AssetRegistry` | Central repository for all loadable assets | [src/framework/asset/asset-registry.js:45-670]() |
| `GraphicsDevice` | Abstraction layer for WebGL2/WebGPU APIs | [src/platform/graphics/graphics-device.js]() |
| `Scene` | Container for scene-level rendering settings | [src/scene/scene.js]() |

**Sources:** [src/index.js:31-38](), [src/framework/app-base.js:111-126]()

## Architecture Overview

The engine is organized into layered systems that build upon each other:

```mermaid
graph TB
    subgraph "Application Layer"
        AppBase["AppBase<br/>(app-base.js)"]
        Application["Application<br/>(application.js)"]
        Application --> AppBase
    end
    
    subgraph "Framework Layer"
        Assets["AssetRegistry<br/>(asset-registry.js)"]
        CompSys["ComponentSystemRegistry<br/>(registry.js)"]
        Entity["Entity<br/>(entity.js)"]
        Scripts["ScriptRegistry<br/>(script-registry.js)"]
        
        AppBase --> Assets
        AppBase --> CompSys
        AppBase --> Scripts
        Entity --> CompSys
    end
    
    subgraph "Scene Layer"
        Scene["Scene<br/>(scene.js)"]
        GraphNode["GraphNode<br/>(graph-node.js)"]
        LayerComp["LayerComposition<br/>(layer-composition.js)"]
        Renderer["ForwardRenderer<br/>(forward-renderer.js)"]
        
        Entity --> GraphNode
        AppBase --> Scene
        AppBase --> Renderer
        Scene --> LayerComp
    end
    
    subgraph "Graphics Layer"
        GraphicsDevice["GraphicsDevice<br/>(graphics-device.js)"]
        WebglGraphicsDevice["WebglGraphicsDevice<br/>(webgl-graphics-device.js)"]
        WebgpuGraphicsDevice["WebgpuGraphicsDevice<br/>(webgpu-graphics-device.js)"]
        
        AppBase --> GraphicsDevice
        GraphicsDevice --> WebglGraphicsDevice
        GraphicsDevice --> WebgpuGraphicsDevice
    end
    
    subgraph "Platform Layer"
        Keyboard["Keyboard<br/>(keyboard.js)"]
        Mouse["Mouse<br/>(mouse.js)"]
        TouchDevice["TouchDevice<br/>(touch-device.js)"]
        SoundManager["SoundManager<br/>(manager.js)"]
        
        AppBase --> Keyboard
        AppBase --> Mouse
        AppBase --> TouchDevice
        AppBase --> SoundManager
    end
    
    style AppBase fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GraphicsDevice fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Entity fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/framework/app-base.js:111-591](), [src/index.js:47-421]()

## Module Organization

The codebase is organized into distinct module groups, as defined in the main export file:

```mermaid
graph LR
    subgraph "Core Modules"
        Core["core/<br/>Math, Events, Utils"]
        CoreMath["core/math/<br/>Vec3, Mat4, Quat, Color"]
        CoreShape["core/shape/<br/>BoundingBox, Frustum, Ray"]
    end
    
    subgraph "Platform Modules"
        Graphics["platform/graphics/<br/>GraphicsDevice, Texture, Shader"]
        Input["platform/input/<br/>Keyboard, Mouse, Touch"]
        Sound["platform/sound/<br/>SoundManager, Sound"]
        Net["platform/net/<br/>HTTP utilities"]
    end
    
    subgraph "Scene Modules"
        SceneCore["scene/<br/>Scene, Layer, Camera, Light"]
        Materials["scene/materials/<br/>Material, StandardMaterial"]
        Animation["scene/animation/<br/>Skeleton, Animation"]
        ShaderLib["scene/shader-lib/<br/>ProgramLibrary, ShaderChunks"]
        Renderer["scene/renderer/<br/>ForwardRenderer"]
    end
    
    subgraph "Framework Modules"
        App["framework/<br/>AppBase, Application"]
        Components["framework/components/<br/>ComponentSystems"]
        Assets["framework/asset/<br/>Asset, AssetRegistry"]
        Handlers["framework/handlers/<br/>ResourceHandlers"]
        ScriptFW["framework/script/<br/>ScriptType, Script"]
        XR["framework/xr/<br/>XrManager"]
    end
    
    Core --> Platform
    Platform --> Scene
    Scene --> Framework
    
    style Core fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Framework fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Module Breakdown:**

| Module Path | Purpose | Key Exports |
|-------------|---------|-------------|
| `src/core/` | Foundational utilities and math | `EventHandler`, `Vec3`, `Mat4`, `Quat`, `Color`, `BoundingBox` |
| `src/platform/graphics/` | Graphics API abstraction | `GraphicsDevice`, `Texture`, `RenderTarget`, `Shader`, `VertexBuffer` |
| `src/platform/input/` | Input device handling | `Keyboard`, `Mouse`, `TouchDevice`, `GamePads` |
| `src/platform/sound/` | Audio system | `SoundManager`, `Sound`, `SoundInstance` |
| `src/scene/` | Rendering primitives | `Scene`, `Camera`, `Light`, `Mesh`, `MeshInstance`, `Material` |
| `src/framework/` | High-level application framework | `AppBase`, `Entity`, `AssetRegistry`, `ComponentSystem` |

**Sources:** [src/index.js:47-421]()

## Component System Architecture

The engine uses an Entity-Component-System (ECS) pattern. Components are registered with `ComponentSystemRegistry` and managed by their respective systems:

```mermaid
graph TB
    AppBase["AppBase"]
    CompSysReg["ComponentSystemRegistry<br/>(registry.js)"]
    
    AppBase --> CompSysReg
    
    CompSysReg --> ModelSys["ModelComponentSystem"]
    CompSysReg --> CameraSys["CameraComponentSystem"]
    CompSysReg --> LightSys["LightComponentSystem"]
    CompSysReg --> RenderSys["RenderComponentSystem"]
    CompSysReg --> ScriptSys["ScriptComponentSystem"]
    CompSysReg --> RigidBodySys["RigidBodyComponentSystem"]
    CompSysReg --> ElementSys["ElementComponentSystem"]
    CompSysReg --> PSys["ParticleSystemComponentSystem"]
    CompSysReg --> AudioSys["AudioListenerComponentSystem"]
    CompSysReg --> AnimSys["AnimationComponentSystem"]
    CompSysReg --> MoreSystems["...and 15+ more systems"]
    
    Entity["Entity<br/>(entity.js)"]
    
    Entity --> ModelComp["ModelComponent"]
    Entity --> CameraComp["CameraComponent"]
    Entity --> LightComp["LightComponent"]
    Entity --> ScriptComp["ScriptComponent"]
    
    ModelSys -. manages .-> ModelComp
    CameraSys -. manages .-> CameraComp
    LightSys -. manages .-> LightComp
    ScriptSys -. manages .-> ScriptComp
    
    style AppBase fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CompSysReg fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Entity fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Component systems are registered during application initialization in [src/framework/app-base.js:563-566](). Each system manages the lifecycle of its components and integrates with the engine's update and render loops.

**Sources:** [src/framework/app-base.js:378-388](), [src/framework/components/registry.js](), [src/index.js:238-307]()

## Basic Usage Pattern

The typical initialization sequence for a PlayCanvas application:

```mermaid
sequenceDiagram
    participant User
    participant App as "Application"
    participant GD as "GraphicsDevice"
    participant Assets as "AssetRegistry"
    participant Systems as "ComponentSystems"
    participant Scene as "Scene"
    
    User->>App: new Application(canvas)
    activate App
    App->>GD: createGraphicsDevice()
    App->>Assets: new AssetRegistry()
    App->>Systems: Register component systems
    App->>Scene: new Scene()
    App->>App: Initialize input devices
    deactivate App
    
    User->>App: app.start()
    activate App
    App->>Systems: fire('initialize')
    App->>Systems: fire('postInitialize')
    App->>App: Begin render loop
    deactivate App
    
    loop Every Frame
        App->>Systems: fire('update', dt)
        App->>Scene: Render
    end
```

Minimal code example from [README.md:49-91]():

```javascript
import * as pc from 'playcanvas';

const canvas = document.createElement('canvas');
document.body.appendChild(canvas);

const app = new pc.Application(canvas);

// Create entities
const box = new pc.Entity('cube');
box.addComponent('model', { type: 'box' });
app.root.addChild(box);

const camera = new pc.Entity('camera');
camera.addComponent('camera', {
  clearColor: new pc.Color(0.1, 0.2, 0.3)
});
app.root.addChild(camera);

// Start the application
app.start();
```

**Sources:** [README.md:49-91](), [src/framework/app-base.js:955-981]()

## Asset Management System

The `AssetRegistry` provides centralized asset management with event-driven loading:

```mermaid
graph TB
    AssetRegistry["AssetRegistry<br/>(asset-registry.js)"]
    ResourceLoader["ResourceLoader<br/>(loader.js)"]
    
    AssetRegistry --> ResourceLoader
    
    subgraph "Resource Handlers"
        ModelHandler["ModelHandler<br/>(model.js)"]
        TextureHandler["TextureHandler<br/>(texture.js)"]
        MaterialHandler["MaterialHandler<br/>(material.js)"]
        ScriptHandler["ScriptHandler<br/>(script.js)"]
        AudioHandler["AudioHandler<br/>(audio.js)"]
        MoreHandlers["...20+ handlers"]
        
        ResourceLoader --> ModelHandler
        ResourceLoader --> TextureHandler
        ResourceLoader --> MaterialHandler
        ResourceLoader --> ScriptHandler
        ResourceLoader --> AudioHandler
        ResourceLoader --> MoreHandlers
    end
    
    Asset["Asset<br/>(asset.js)"]
    AssetRegistry --> Asset
    
    Asset --> File["file: {url, filename}"]
    Asset --> Data["data: JSON"]
    Asset --> Resource["resource: loaded object"]
    
    subgraph "Event System"
        Events["'load', 'add', 'remove',<br/>'error', 'change'"]
    end
    
    AssetRegistry -. fires .-> Events
    Asset -. fires .-> Events
    
    style AssetRegistry fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Asset fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Key asset registry methods:
- `add(asset)` - Registers an asset [src/framework/asset/asset-registry.js:260-295]()
- `load(asset)` - Initiates async loading [src/framework/asset/asset-registry.js:398-513]()
- `get(id)` - Retrieves asset by ID [src/framework/asset/asset-registry.js:350-353]()
- `getByUrl(url)` - Retrieves asset by URL [src/framework/asset/asset-registry.js:363-365]()

**Sources:** [src/framework/asset/asset-registry.js:45-670](), [src/framework/asset/asset.js:51-520]()

## Graphics Device Abstraction

The engine abstracts WebGL2 and WebGPU behind a unified `GraphicsDevice` interface:

```mermaid
graph TB
    AppBase["AppBase"]
    
    GD["GraphicsDevice<br/>(graphics-device.js)<br/>Abstract interface"]
    
    AppBase --> GD
    
    WebGL["WebglGraphicsDevice<br/>(webgl-graphics-device.js)<br/>WebGL2 implementation"]
    WebGPU["WebgpuGraphicsDevice<br/>(webgpu-graphics-device.js)<br/>WebGPU implementation"]
    Null["NullGraphicsDevice<br/>(null-graphics-device.js)<br/>Headless testing"]
    
    GD --> WebGL
    GD --> WebGPU
    GD --> Null
    
    subgraph "Graphics Resources"
        Texture["Texture"]
        Shader["Shader"]
        VertexBuffer["VertexBuffer"]
        IndexBuffer["IndexBuffer"]
        RenderTarget["RenderTarget"]
    end
    
    GD --> Texture
    GD --> Shader
    GD --> VertexBuffer
    GD --> IndexBuffer
    GD --> RenderTarget
    
    style GD fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AppBase fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The graphics device is created during application initialization in [src/framework/app-base.js:488]() and provides methods for:
- Creating graphics resources (textures, shaders, buffers)
- Managing render state (blend, depth, stencil)
- Executing draw calls
- Managing render targets

**Sources:** [src/platform/graphics/graphics-device.js](), [src/index.js:115-121]()

## PlayCanvas Ecosystem

The PlayCanvas Engine is part of a broader ecosystem:

| Component | Description | Repository |
|-----------|-------------|------------|
| **PlayCanvas Engine** | Open-source JavaScript/TypeScript game engine | This repository |
| **PlayCanvas Editor** | Cloud-based visual editor with collaborative features | https://github.com/playcanvas/editor |
| **PlayCanvas Web Components** | Declarative interface wrapping the engine | https://github.com/playcanvas/web-components |
| **PlayCanvas React** | React bindings for the engine | https://github.com/playcanvas/react |

The engine can be used:
1. **Standalone** - Directly via npm package or CDN, as shown in [README.md:49-91]()
2. **With Editor** - Through the PlayCanvas Editor, which provides visual tools [README.md:112-118]()
3. **With Frameworks** - Via Web Components or React wrappers [src/index.js:8-15]()

**Sources:** [README.md:1-119](), [src/index.js:8-15]()

## Build System and Tree-Shaking

The engine supports modular usage through tree-shaking. When using `AppBase` directly (instead of `Application`), developers register only the systems they need:

**Selective System Registration:**
```javascript
import { AppBase } from 'playcanvas';
import { ModelComponentSystem } from 'playcanvas';
import { CameraComponentSystem } from 'playcanvas';

const app = new AppBase(canvas);
const options = new AppOptions();
options.componentSystems = [
  ModelComponentSystem,
  CameraComponentSystem
  // Only include needed systems
];
options.resourceHandlers = [/* only needed handlers */];
app.init(options);
```

This approach is documented in [src/framework/app-base.js:122-126]() and enables significant bundle size reduction through dead code elimination.

**Build Outputs:**

The engine is distributed in multiple formats, configured in the build system (importance: 1618.85):
- ESM (ES Modules) - Modern bundler-friendly format
- UMD (Universal Module Definition) - Browser globals
- Debug/Release/Profiler builds - Different optimization levels
- Minified versions

For more details on the build system, see [Build and Development](#1.1).

**Sources:** [src/framework/app-base.js:111-126](), [README.md:97-111]()

## Debugging and Tracing

The engine includes a comprehensive tracing system for debugging rendering and performance issues:

```mermaid
graph LR
    Tracing["Tracing<br/>(tracing.js)"]
    
    Tracing --> RenderFrame["TRACEID_RENDER_FRAME"]
    Tracing --> RenderPass["TRACEID_RENDER_PASS"]
    Tracing --> ShaderAlloc["TRACEID_SHADER_ALLOC"]
    Tracing --> TextureAlloc["TRACEID_TEXTURE_ALLOC"]
    Tracing --> VramTexture["TRACEID_VRAM_TEXTURE"]
    Tracing --> Assets["TRACEID_ASSETS"]
    Tracing --> MoreTraces["...15+ trace channels"]
    
    style Tracing fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Trace channels can be enabled programmatically:
```javascript
pc.Tracing.set(pc.TRACEID_RENDER_PASS, true);
pc.Tracing.set(pc.TRACEID_SHADER_ALLOC, true);
```

Available in debug builds only - stripped from release builds for zero overhead.

**Sources:** [src/core/tracing.js:8-72](), [src/core/constants.js:1-169]()

## Next Steps

For deeper understanding of specific subsystems:
- **Build Configuration**: See [Build and Development](#1.1)
- **Application Lifecycle**: See [Application Lifecycle](#2.1)
- **Scene Management**: See [Scene Graph and Transforms](#2.2)
- **Entity-Component System**: See [Entity-Component System](#2.3)
- **Asset System Details**: See [Asset Management](#2.4)
- **Rendering Pipeline**: See [Graphics System](#3)

**Sources:** [README.md:1-119](), [src/index.js:1-421](), [src/framework/app-base.js:111-591]()

---

