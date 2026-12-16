<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README.zh-CN.md
- logo.png
- src/layaAir/Config.ts
- src/layaAir/Config3D.ts
- src/layaAir/ILaya.ts
- src/layaAir/Laya.ts
- src/layaAir/Laya3D.ts
- src/layaAir/UIConfig.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLUniformBufferDescriptor.ts
- src/layaAir/laya/d3/graphics/renderPath/Cluster.ts
- src/layaAir/laya/renders/Render.ts
- src/layaAir/laya/ui2/UIPackage.ts
- src/layaAir/laya/utils/WasmAdapter.ts
- src/layaAir/platforms/alipay/index.ts
- wechatQRcode.jpg

</details>



LayaAir is a high-performance, cross-platform engine supporting both 2D and 3D rendering [README.md:7-9](). It provides a unified architecture that scales across web (WebGL/WebGPU), native platforms (via LayaRuntime), and mini-game environments (WeChat, ByteDance, Alipay, etc.) [README.md:15-17]().

For detailed information about project setup and the build system, see [Getting Started and Project Structure](#1.1). For a guided tour of built-in demos and sample apps, see [Sample Applications](#1.2).

For details on other core subsystems, see:
- Engine initialization and configuration: [Engine Initialization and Configuration](#2)
- Platform-specific behavior: [Platform Abstraction and Runtime Environment](#2.1)
- Scene graph and component architecture: [Scene Graph and Component System](#3)
- Asset loading and caching: [Resource Management](#4)
- 2D rendering pipeline: [2D Rendering System](#5)
- 3D rendering pipeline and materials: [3D Rendering System](#6)

## Engine Architecture

LayaAir follows a modular architecture with a clear separation between 2D and 3D rendering paths, both built on top of a common Platform Abstraction Layer (PAL) and resource management system.

### High-Level System Organization

The following diagram illustrates how the major subsystems interconnect from application entry points down to hardware abstraction.

Title: Engine Subsystem Architecture
```mermaid
graph TB
    subgraph "Application Layer"
        App[""Application Code""]
    end
    
    subgraph "Engine API Layer"
        Laya[""Laya (src/layaAir/Laya.ts)""]
        Laya3D[""Laya3D (src/layaAir/Laya3D.ts)""]
        ILaya[""ILaya (src/layaAir/ILaya.ts)""]
    end
    
    subgraph "Core Systems"
        Stage[""Stage (laya/display/Stage)""]
        Scene3D[""Scene3D (laya/d3/core/scene/Scene3D)""]
        Loader[""Loader (laya/net/Loader)""]
    end
    
    subgraph "Rendering Subsystems"
        Render2D[""2D Rendering: Sprite -> Graphics""]
        Render3D[""3D Rendering: Camera -> BaseRender""]
    end
    
    subgraph "Platform Abstraction"
        PAL[""PAL (PlatformAdapters)""]
        LayaGL[""LayaGL (RenderDeviceFactory)""]
        RenderDriver[""Render Driver (WebGL/WebGPU/Native)""]
    end
    
    App --> Laya
    App --> Laya3D
    
    Laya --> ILaya
    Laya3D --> ILaya
    
    ILaya --> Stage
    ILaya --> Loader
    
    Laya3D --> Scene3D
    
    Stage --> Render2D
    Scene3D --> Render3D
    
    Render2D --> RenderDriver
    Render3D --> RenderDriver
    
    RenderDriver --> PAL
    RenderDriver --> LayaGL
```

Sources: [src/layaAir/Laya.ts:49-83](), [src/layaAir/Laya3D.ts:48-91](), [src/layaAir/ILaya.ts:1-26](), [src/layaAir/laya/renders/Render.ts:141-184]()

## Engine Initialization

The initialization process is managed by `Laya.init` and `Laya3D.__init__` [src/layaAir/Laya.ts:109-177](), [src/layaAir/Laya3D.ts:93-156](). It configures the stage, sets up the platform abstraction, and creates the rendering engine instance.

### Initialization Flow

Title: Initialization Flow Sequence
```mermaid
graph TB
    Start[""Laya.init(stageConfig)""]
    
    CheckInit{"'Laya._inited?'"}
    InitPAL[""PAL.__init__() (PlatformAdapters)""]
    
    CreateMainCanvas[""Browser.createMainCanvas()""]
    
    BeforeInit[""LayaEnv.beforeInit(stageConfig)""]
    
    CreateEngine[""LayaGL.renderDeviceFactory.createEngine()""]
    
    InitRender2D[""Laya.initRender2D()""]
    
    Init3D{"'Laya3D present?'"}
    InitLaya3D[""Laya3D.__init__()""]
    
    InitCallbacks[""Laya._initCallbacks""]
    AfterInit[""LayaEnv.afterInit()""]
    
    Start --> CheckInit
    CheckInit -->|No| InitPAL
    InitPAL --> CreateMainCanvas
    CreateMainCanvas --> BeforeInit
    BeforeInit --> CreateEngine
    CreateEngine --> InitRender2D
    InitRender2D --> Init3D
    Init3D -->|Yes| InitLaya3D
    Init3D -->|No| InitCallbacks
    InitLaya3D --> InitCallbacks
    InitCallbacks --> AfterInit
```

Sources: [src/layaAir/Laya.ts:109-177](), [src/layaAir/Laya3D.ts:93-156]()

### Key Initialization Entities

| Entity | File Location | Purpose |
|--------|---------------|---------|
| `Laya.init()` | [src/layaAir/Laya.ts:109-177]() | Main engine entry point. Initializes `systemTimer`, `timer`, and `loader`. |
| `PAL.__init__()` | [src/layaAir/Laya.ts:130]() | Initializes Platform Abstraction Layer adapters. |
| `LayaGL.renderDeviceFactory` | [src/layaAir/laya/layagl/LayaGL.ts:1-19]() | Interface for creating rendering engine backends (WebGL/WebGPU). |
| `Laya3D.__init__()` | [src/layaAir/Laya3D.ts:93-156]() | Sets up 3D shaders (`ShaderInit3D`), default materials, and 3D resources. |

Sources: [src/layaAir/Laya.ts:109-177](), [src/layaAir/Laya3D.ts:93-156]()

## Major Subsystems

### Platform Abstraction Layer (PAL)
The PAL provides a unified interface for browser-specific or native-specific functionality. It abstracts main canvas creation and platform detection [src/layaAir/Laya.ts:130-144]().
- **Key Class:** `Browser` [src/layaAir/laya/utils/Browser.ts:1-30]() provides access to the main canvas and system environment info.
- **Details:** See [Platform Abstraction and Runtime Environment](#2.1).

### Rendering Drivers
LayaAir supports multiple backends through a driver architecture.
- **WebGL Driver:** Default for web browsers, configured via `Config.useWebGL2` [src/layaAir/Config.ts:17]().
- **WebGPU Driver:** Modern backend support [README.md:15](), influenced by `Config.powerPreference` [src/layaAir/Config.ts:114-119]().
- **Native Driver:** Optimized for native platform publishing (Android, iOS, etc.) [README.md:17]().

Sources: [src/layaAir/Config.ts:17-119](), [README.md:15-17]()

### Resource Management
The `Loader` class handles asynchronous asset retrieval and caching. It manages textures, materials, and 3D meshes [src/layaAir/Laya.ts:71-74]().
- **Details:** See [Resource Management](#4).

### Scene Graph and Components
The engine uses a hierarchical node system [src/layaAir/laya/display/Node.ts:1-50]().
- **2D:** Uses `Sprite` and `Stage` [src/layaAir/laya/display/Stage.ts:1-30]().
- **3D:** Uses `Sprite3D` [src/layaAir/laya/d3/core/Sprite3D.ts:30-50]() and `Scene3D` [src/layaAir/laya/d3/core/scene/Scene3D.ts:21-40]().
- **Components:** Logic is encapsulated in `Component` and `Script` classes.

Sources: [src/layaAir/Laya.ts:49-83](), [src/layaAir/Laya3D.ts:48-91](), [src/layaAir/ILaya.ts:1-26](), [src/layaAir/Config.ts:6-177](), [src/layaAir/Config3D.ts:8-120]()

## Performance and Global State

The engine includes built-in performance monitoring tools and configuration settings.

| Entity | Purpose | Source |
|------|---------|--------|
| `Render.loop()` | Main engine heartbeat driving logic and rendering updates. | [src/layaAir/laya/renders/Render.ts:141-184]() |
| `Config.FPS` | Defines the global target frame rate (default 60). | [src/layaAir/Config.ts:44]() |
| `Config3D.enableMultiLight` | Toggle for ClusterLighting multi-light technology. | [src/layaAir/Config3D.ts:49]() |

Title: Core Configuration and Global Classes
```mermaid
classDiagram
    class Laya {
        +Stage stage
        +Loader loader
        +Timer timer
        +init()
    }
    class ILaya {
        +Stage stage
        +Loader loader
        +Scene3D Scene3D
    }
    class Config {
        +number FPS
        +boolean useWebGL2
        +boolean fixedFrames
    }
    class Config3D {
        +boolean enableMultiLight
        +Vector3 lightClusterCount
        +boolean useBVHCull
    }
    Laya --|> ILaya : "Implements References"
```

Sources: [src/layaAir/Laya.ts:49-83](), [src/layaAir/ILaya.ts:1-26](), [src/layaAir/Config.ts:6-177](), [src/layaAir/Config3D.ts:8-120]()

---

