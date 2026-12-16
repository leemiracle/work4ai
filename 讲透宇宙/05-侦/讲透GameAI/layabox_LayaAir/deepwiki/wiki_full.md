# Page: Overview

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

# Page: Getting Started and Project Structure

# Getting Started and Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- bin/index.html
- bin/rollUp.html
- favicon.ico
- package.json
- scripts/buildApiDoc.mjs
- scripts/buildApiDocTemplate.html
- src/layaAir/LayaEnv.ts
- src/layaAir/jsLibs/nagabind.js
- src/layaAir/jsLibs/nagabind_bg.wasm
- src/layaAir/jsLibs/shader_compiler_web.js
- src/layaAir/jsLibs/shader_compiler_web.wasm
- src/layaAir/laya/d3/graphics/IndexBuffer3D.ts
- src/layaAir/laya/d3/shader/lighting/ShadowCommon.glsl
- src/layaAir/laya/d3/shader/lighting/ShadowSampler.glsl
- src/layaAir/laya/loaders/ComputeShaderLoader.ts
- src/layaAir/laya/loaders/ComputeShaderParser.ts
- src/layaAir/laya/navigation/2D/Navgiation2DUtils.ts
- src/layaAir/laya/navigation/common/NavMeshGrid.ts
- src/layaAir/laya/resource/Mesh2D.ts
- src/layaAir/tsconfig.json
- src/samples/3d/LayaAir3DTest_Native/SceneLoad3.ts
- src/samples/3d/LayaAir3DTest_Native/SceneLoad4.ts
- src/samples/3d/LayaAir3D_Advance/VideoPlayIn3DWorld.ts
- src/samples/3d/LayaAir3D_Lighting/RealTimeShadow.ts
- src/samples/3d/LayaAir3D_Mesh/MeshSimplyToolUtil.ts
- src/samples/3d/LayaAir3D_Scene3D/SceneLoad1.ts
- src/samples/3d/LayaAir3D_Texture/TextureDemo.ts
- src/samples/3d/common/ChinarMirrorPlane.ts
- src/samples/3d/common/PseudoRandom.ts
- src/samples/index.ts
- src/samples/tsconfig.json

</details>



## Purpose and Scope

This page serves as a technical guide for setting up the LayaAir engine codebase, understanding its build pipeline, and navigating the project directory structure. It details the TypeScript configuration, the modular bundle system defined in `scripts/config.mjs`, and the interaction between source code and generated binaries.

Sources: [package.json:6-23](), [src/layaAir/tsconfig.json:1-31]()

## Project Directory Layout

The LayaAir repository is organized into several key directories that separate engine source, samples, build scripts, and output binaries.

| Directory | Purpose | Key Contents |
|:---|:---|:---|
| `src/layaAir` | Core engine source code | TypeScript source, GLSL shaders, and internal JS libraries. |
| `src/samples` | Example projects | 2D/3D demonstration code and test cases. |
| `scripts/` | Build and utility scripts | `config.mjs` (bundle definitions), `buildEngine.mjs`, `buildApiDoc.mjs`. |
| `bin/` | Build output | Compiled JS, source maps, and copied assets. |
| `bin/tsc/` | Intermediate output | Result of `tsc` compilation before bundling. |
| `docTool/` | API documentation tool | Source for the custom documentation generator. |

Sources: [package.json:7-15](), [src/layaAir/tsconfig.json:5](), [src/layaAir/LayaEnv.ts:10]()

## Build System Architecture

LayaAir uses a multi-stage build system centered around Node.js, TypeScript, and Rollup. The process transforms high-level TypeScript into optimized JavaScript bundles using `scripts/buildEngine.mjs` [package.json:8]().

### Core Build Pipeline

```mermaid
graph TD
    subgraph "Source Space"
        TS["src/layaAir/**/*.ts"]
        GLSL["src/layaAir/**/*.{glsl,vs,fs}"]
        JSLibs["src/layaAir/jsLibs/**/*"]
    end

    subgraph "Build Processes (package.json scripts)"
        BuildEngine["node scripts/buildEngine.mjs"]
        CopyShaders["npm run copyShaders"]
        CopyJsLibs["npm run copyJsLibs"]
    end

    subgraph "Configuration"
        ConfigMJS["scripts/config.mjs"]
        TSConfig["src/layaAir/tsconfig.json"]
    end

    subgraph "Output Space (bin/)"
        BinTSC["bin/tsc/ (Unbundled JS)"]
        BinLibs["bin/jsLibs/ (External Libs)"]
        Bundles["laya.core.js, laya.d3.js, etc."]
    end

    TS -- "proj.emit() (ts-morph)" --> BinTSC
    GLSL -- "copy-and-watch" --> BinTSC
    JSLibs -- "copyfiles" --> BinLibs
    BinTSC -- "rollup + config.mjs" --> Bundles
    TSConfig -.-> BuildEngine
    ConfigMJS -.-> BuildEngine
```

Sources: [package.json:6-20](), [src/layaAir/tsconfig.json:1-31]()

### TypeScript Configuration

The engine uses project references and composite builds to manage dependencies between the core engine and samples.

*   **Engine Config (`src/layaAir/tsconfig.json`)**: Targets `ES2017` with `ES6` modules. It includes `dom`, `es2019`, and specific typings for WebGPU (`@webgpu/types`) and Mini-games (`minigame-api-typings`) [src/layaAir/tsconfig.json:2-30]().
*   **Samples Config (`src/samples/tsconfig.json`)**: References the `layaAir` project and outputs to `../../bin/tsc/samples` [src/samples/tsconfig.json:1-12]().
*   **Samples Watch**: The `watchSamples` script triggers `tsc -b --force --watch` on the samples directory [package.json:15]().

Sources: [src/layaAir/tsconfig.json:1-31](), [src/samples/tsconfig.json:1-16](), [package.json:15]()

## Bundle Configuration (`config.mjs`)

The engine is not a single monolithic file but a collection of bundles defined in `scripts/config.mjs`. This allows for tree-shaking and platform-specific builds (e.g., excluding 3D for 2D-only games).

### Major Bundle Definitions

| Bundle Name | Primary Responsibility | Key Code Entities |
|:---|:---|:---|
| `core` | Fundamental engine logic | `Laya`, `LayaEnv`, `Loader`, `Node`, `Sprite` |
| `d3` | 3D rendering and logic | `Laya3D`, `Scene3D`, `Camera`, `MeshSprite3D` |
| `webgl_2D` / `webgl_3D` | WebGL rendering drivers | `WebUnitRenderModuleDataFactory`, `Web3DRenderModuleFactory` |
| `modernAPIs_2D` / `3D` | WebGPU/Native drivers | `LayaXUnitRenderModuleDataFactory`, `LayaX3DRenderModuleFactory` |
| `physics3D` | 3D Physics abstraction | `Rigidbody3D`, `PhysicsComponent` |

Sources: [package.json:6-8](), [src/layaAir/LayaEnv.ts:1-51]()

### Render Driver Initialization Flow

The engine handles the selection of rendering factories based on the environment detected via `LayaEnv`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Env["LayaEnv.isModernAPIs"]
        Main["Main"]
        LayaGL["LayaGL"]
    end

    Main -- "Checks" --> Env
    Env -- "true" --> LayaX["LayaXUnitRenderModuleDataFactory"]
    Env -- "false" --> WebGL["WebUnitRenderModuleDataFactory"]
    
    LayaX -- "Assign to" --> LayaGL
    WebGL -- "Assign to" --> LayaGL
```

Sources: [src/layaAir/LayaEnv.ts:34-39](), [src/samples/index.ts:25-34]()

## Runtime Environment (`LayaEnv`)

`LayaEnv` is a static configuration class used to detect and define the engine's execution context.

| Property | Purpose | Implementation Detail |
|:---|:---|:---|
| `version` | Engine versioning | Hardcoded string, e.g., `"3.4.2"` [src/layaAir/LayaEnv.ts:10]() |
| `isPlaying` | Editor vs Play mode | Distinguishes if code is running in IDE scene view [src/layaAir/LayaEnv.ts:17]() |
| `isConch` | Native platform detection | Checks for `window.conch` existence [src/layaAir/LayaEnv.ts:31]() |
| `isModernAPIs` | Modern Rendering Backend | Checks for `window.conchLayaXDevice` [src/layaAir/LayaEnv.ts:38]() |
| `isEditor` | Editor environment | True if running within the LayaAir IDE [src/layaAir/LayaEnv.ts:45]() |

Sources: [src/layaAir/LayaEnv.ts:4-51]()

## Sample Project Entry Point

The `src/samples/index.ts` file is the entry point for the engine's demonstration suite. It initializes platform adapters, sets up physics factories, and dynamically imports the rendering backend [src/samples/index.ts:1-36]().

```mermaid
graph TD
    Start["index.ts: start()"] --> GPUCheck{"useWebGPU?"}
    GPUCheck -- "true" --> WebGPU["import('./importWebGPU')"]
    GPUCheck -- "false" --> WebGL["import('./importWebGL')"]
    
    subgraph "Global Setup"
        Phys2D["Physics2D.I._factory = new physics2DwasmFactory()"]
        Phys3D["Laya3D.PhysicsCreateUtil = new btPhysicsCreateUtil()"]
    end
    
    WebGPU --> MainInit["new Main(true, false, TextureDemo)"]
    WebGL --> MainInit
    Phys2D --> Start
    Phys3D --> Start
```

Sources: [src/samples/index.ts:1-36]()

## Getting Started: Build Commands

To set up the environment and perform a full build:

1.  **Install Dependencies**: `npm install`
2.  **Development Start**: `npm start`
    *   Cleans `bin/tsc/` [package.json:16]()
    *   Copies shaders and JS libraries [package.json:17-18]()
    *   Watches for changes in shaders and samples [package.json:14-15]()
3.  **Build Engine**: `npm run build`
    *   Executes `node scripts/buildEngine.mjs` [package.json:8]()
4.  **Build Samples**: `npm run buildSamples`
    *   Executes `node scripts/buildSamples.mjs` [package.json:10]()
5.  **Generate Documentation**: `npm run buildApi`
    *   Executes `node scripts/buildApiDoc.mjs` [package.json:13]()

Sources: [package.json:6-23]()

---

# Page: Sample Applications

# Sample Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/samples/2d/DOM_Form.ts
- src/samples/2d/DOM_Video.ts
- src/samples/2d/Light2DDemo.ts
- src/samples/2d/Mesh2DRenderDemo.ts
- src/samples/2d/PerformanceTest_Cartoon2.ts
- src/samples/2d/PerformanceTest_Maggots2.ts
- src/samples/2d/Physics_Bridge.ts
- src/samples/2d/Physics_CollisionEvent.ts
- src/samples/2d/Physics_CollisionFiltering.ts
- src/samples/2d/Physics_Strandbeests.ts
- src/samples/2d/Physics_Tumbler.ts
- src/samples/2d/RenderCMD2DDemo.ts
- src/samples/2d/Skeleton_SpineAdapted.ts
- src/samples/2d/Sprite_DisplayImage.ts
- src/samples/2d/Sprite_MagnifyingGlass.ts
- src/samples/2d/Sprite_SwitchTexture.ts
- src/samples/2d/Text_Scroll.ts
- src/samples/2d/UI_List.ts
- src/samples/3d/LayaAir3D_Advance/AStarFindPath.ts
- src/samples/3d/LayaAir3D_Advance/CameraDepthModeTextureDemo.ts
- src/samples/3d/LayaAir3D_Advance/CommandBufferDemo/GlassWithoutGrabMaterial.ts
- src/samples/3d/LayaAir3D_Advance/ReflectionProbeDemo.ts
- src/samples/3d/LayaAir3D_Material/BlinnPhongMaterialLoad.ts
- src/samples/3d/LayaAir3D_Resource/GarbageCollection.ts
- src/samples/3d/LayaAir3D_Resource/LoadGltfResource.ts
- src/samples/3d/LayaAir3D_Scene3D/LightmapScene.ts
- src/samples/3d/LayaAir3D_Scene3D/LoadIDEExport/IDESceneLoad1.ts
- src/samples/3d/LayaAir3D_Shader/Shader_GlowingEdge.ts
- src/samples/3d/LayaAir3D_Shader/Shader_Terrain.ts
- src/samples/3d/LayaAir3D_Shader/customMaterials/CustomMaterial.ts
- src/samples/3d/LayaAir3D_Shader/customMaterials/CustomTerrainMaterial.ts
- src/samples/3d/LayaAir3D_Shader/customMaterials/GlowingEdgeMaterial.ts
- src/samples/3d/LayaAir3D_Shader/customMaterials/MultiplePassOutlineMaterial.ts
- src/samples/3d/LayaAir3D_Shader/customShader/glowingEdgeShader.fs
- src/samples/3d/LayaAir3D_Shader/customShader/glowingEdgeShader.vs
- src/samples/3d/LayaAir3D_Shader/customShader/outline.fs
- src/samples/3d/LayaAir3D_Shader/customShader/outline02.fs
- src/samples/3d/LayaAir3D_Shader/customShader/outline02.vs
- src/samples/3d/LayaAir3D_Shader/customShader/simpleShader.fs
- src/samples/3d/LayaAir3D_Shader/customShader/terrainShader.fs
- src/samples/3d/LayaAir3D_Shader/customShader/terrainShader.vs
- src/samples/Client.ts
- src/samples/Main.ts
- src/samples/engine.ts
- src/samples/view/IndexView2D.ts
- src/samples/view/IndexView3D.ts
- src/samples/webgpu/3d/LayaAir3DTest_Bug/BouncingBoxes100K.ts

</details>



This page provides a technical overview of the `src/samples` directory within the LayaAir codebase (`https://github.com/layabox/LayaAir`). It details how the sample application suite is structured, initialized, and executed, offering deep dives into how specific subsystems—such as 2D/3D physics, custom shaders, lighting, and rendering pipelines—are showcased.

---

## 1. Engine Initialization and Demo Bootstrapping (`Main.ts`)

The entry point for the sample suite is the `Main` class (`src/samples/Main.ts`), which acts as the orchestrator for engine configuration, rendering backend selection, asset loading, and view launching.

When `Main` is instantiated, it inspects runtime flags such as `LayaEnv.isModernAPIs` or `LayaEnv.isConch` to configure the appropriate render device and module data factories. It supports multiple graphics pipelines including the WebGL backend (`WebUnitRenderModuleDataFactory`), native GLES rendering (`GLESRenderDeviceFactory`), and the modern LayaX backend (`LayaXUnitRenderModuleDataFactory`).

```mermaid
graph TD
    A["Main.constructor()"] --> B["Main.startTest()"]
    B --> C{"LayaEnv.isModernAPIs?"}
    C -->|Yes| D["LayaXUnitRenderModuleDataFactory()"]
    C -->|No| E{"LayaEnv.isConch & GLES API?"}
    E -->|Yes| F["GLESRenderDeviceFactory()"]
    E -->|No| G["WebUnitRenderModuleDataFactory()"]
    D --> H["Laya.init()"]
    F --> H
    G --> H
    H --> I["Laya.loader.loadPackage()"]
    I --> J["Main.onLoaded()"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `[src/samples/Main.ts:33-130]()`*

After initialization, `Main` configures the asset root path (`URL.rootPath` or `URL.basePath`), loads the package manifest (`fileConfig.json`), preloads user interface atlases, and triggers the callback to present either 2D or 3D demo collections.

*Sources: `[src/samples/Main.ts:33-130]()`*

---

## 2. Demo Index Views (`IndexView2D` and `IndexView3D`)

The sample suite organizes hundreds of individual capability tests into two primary categorization hubs: `IndexView2D` and `IndexView3D`. These views populate UI `List` components with available sample classes, handling user selections to dynamically instantiate and run targeted demos.

### Index View Architecture

```mermaid
graph TD
    subgraph ViewLayer ["Index Views"]
        I2D["IndexView2D"]
        I3D["IndexView3D"]
    end

    subgraph UIComponents ["Laya UI"]
        UIList["List"]
        UIButton["Button"]
    end

    subgraph Demos ["Sample Modules"]
        S2D["2D Demos (e.g., Physics, Sprite)"]
        S3D["3D Demos (e.g., Animator, Shader)"]
    end

    I2D --> UIList
    I3D --> UIList
    UIList -->|Select Item| S2D
    UIList -->|Select Item| S3D

    classDef default stroke:#000,fill:#fff;
```
*Sources: `[src/samples/view/IndexView2D.ts:1-121]`, `[src/samples/view/IndexView3D.ts:1-95]()`*

`IndexView3D` imports extensive 3D modules covering animation, cameras, lighting, materials, meshes, physics, and shaders. Similarly, `IndexView2D` references display, spine skeletal animation, text rendering, audio, UI controls, and 2D physics tests.

*Sources: `[src/samples/view/IndexView2D.ts:1-121]`, `[src/samples/view/IndexView3D.ts:1-95]()`*

---

## 3. Physics Demonstrations (Box2D)

The 2D physics subsystem relies on the Box2D engine wrapped via `Physics2DWorldManager`. The sample suite includes several advanced mechanism simulations that highlight constraint joints, colliders, and collision event handling.

### Key Physics Samples

1. **`Physics_Strandbeests`**: Demonstrates mechanical linkage simulation using `RevoluteJoint`, `DistanceJoint`, and `ChainCollider` to build a walking bionic beast.
2. **`Physics_Bridge`**: Implements a rope/bridge structure using a series of box bodies connected via `RevoluteJoint` elements, reacting dynamically to projectile balls launched via `Event.CLICK`.
3. **`Physics_Tumbler`**: Rotates a large container using a motorized `RevoluteJoint` while continuously spawning hundreds of minor dynamic box bodies.
4. **`Physics_CollisionEvent`**: Uses sensor colliders (`isSensor = true`) and listens to `Event.TRIGGER_ENTER`, `Event.TRIGGER_STAY`, and `Event.TRIGGER_EXIT` to apply custom forces on interacting rigid bodies.

```mermaid
graph TD
    PB["Physics_Bridge"] -->|Creates Ground| GC["ChainCollider"]
    PB -->|Creates Segments| BB["BoxCollider + RigidBody"]
    PB -->|Connects Segments| RJ["RevoluteJoint"]
    
    PE["Physics_CollisionEvent"] -->|Configures Sensor| SC["CircleCollider (isSensor=true)"]
    SC -->|Listens| TE["Event.TRIGGER_ENTER"]
    SC -->|Listens| TS["Event.TRIGGER_STAY"]
    SC -->|Listens| TX["Event.TRIGGER_EXIT"]
    TS -->|Applies Force| RB["RigidBody.applyForce()"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `[src/samples/2d/Physics_Strandbeests.ts:38-142]`, `[src/samples/2d/Physics_Bridge.ts:26-126]`, `[src/samples/2d/Physics_Tumbler.ts:22-95]`, `[src/samples/2d/Physics_CollisionEvent.ts:23-82]()`*

*Sources: `[src/samples/2d/Physics_Strandbeests.ts:38-142]`, `[src/samples/2d/Physics_Bridge.ts:26-126]`, `[src/samples/2d/Physics_Tumbler.ts:22-95]`, `[src/samples/2d/Physics_CollisionEvent.ts:23-82]()`*

---

## 4. Custom Shaders and Materials (`Shader_GlowingEdge`)

The 3D shader samples demonstrate how to extend LayaAir's rendering pipeline with custom GLSL vertex and fragment shaders.

### Edge Glow Implementation

`Shader_GlowingEdge` registers a custom material (`GlowingEdgeMaterial`) and compiles a `SubShader` containing custom vertex and fragment shader pairs (`glowingEdgeShader.vs` and `glowingEdgeShader.fs`). 

In the fragment shader (`glowingEdgeShader.fs`), the rim lighting calculation evaluates the dot product between the normalized view direction and vertex normal:

```glsl
vec3 normal = normalize(v_Normal);
vec3 toEyeDir = normalize(getViewDirection(v_PositionWorld));
float Rim = 1.0 - max(0.0, dot(toEyeDir, normal));
vec3 Emissive = 2.0 * lightColor * u_marginalColor * pow(Rim, 3.0);
gl_FragColor = texture2D(u_texture, v_Texcoord) + vec4(Emissive, 1.0);
```

```mermaid
sequenceDiagram
    participant App as Shader_GlowingEdge
    participant S3D as Shader3D
    participant Mat as GlowingEdgeMaterial
    participant GPU as WebGL / Render Driver

    App->>S3D: Shader3D.add("GlowingEdgeMaterial")
    S3D->>S3D: Add SubShader & ShaderPass (VS/FS)
    App->>Mat: new GlowingEdgeMaterial()
    Mat->>GPU: Upload u_marginalColor & u_texture uniforms
    Note over GPU: Computes Rim lighting in fragment shader
```
*Sources: `[src/samples/3d/LayaAir3D_Shader/Shader_GlowingEdge.ts:36-136]`, `[src/samples/3d/LayaAir3D_Shader/customShader/glowingEdgeShader.fs:1-41]()`*

*Sources: `[src/samples/3d/LayaAir3D_Shader/Shader_GlowingEdge.ts:36-136]`, `[src/samples/3d/LayaAir3D_Shader/customShader/glowingEdgeShader.fs:1-41]()`*

---

## 5. Lighting and Post-Processing (`Light2DDemo`)

The 2D and 3D lighting demos showcase advanced rendering features including shadow mapping, normal mapping, and specialized light types.

`Light2DDemo` illustrates the setup of 2D lighting subsystems within an `Area2D` container. It configures multiple light sources:
- `DirectionLight2D`: Simulates global directional illumination with shadow filtering.
- `SpriteLight2D`: Point lights driven by custom textures (`Texture2D`).
- `FreeformLight2D`: Custom polygon-defined light emitters (`PolygonPoint2D`).
- `SpotLight2D`: Cone-shaped lights with adjustable inner/outer radii, angles, and PCF shadow filtering (`ShadowFilterType.PCF5`, `ShadowFilterType.PCF9`).

```mermaid
graph TD
    A["Area2D"] --> B["DirectionLight2D"]
    A --> C["SpriteLight2D"]
    A --> D["FreeformLight2D"]
    A --> E["SpotLight2D"]
    
    B --> F["ShadowMapping / ShadowFilterType"]
    C --> F
    D --> F
    E --> F

    classDef default stroke:#000,fill:#fff;
```
*Sources: `[src/samples/2d/Light2DDemo.ts:33-161]()`*

*Sources: `[src/samples/2d/Light2DDemo.ts:33-161]()`*

---

# Page: Engine Initialization and Configuration

# Engine Initialization and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- bin/rollUp.html
- favicon.ico
- package.json
- scripts/buildApiDoc.mjs
- scripts/buildApiDocTemplate.html
- src/layaAir/Config.ts
- src/layaAir/Config3D.ts
- src/layaAir/ILaya.ts
- src/layaAir/Laya.ts
- src/layaAir/Laya3D.ts
- src/layaAir/LayaEnv.ts
- src/layaAir/UIConfig.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLUniformBufferDescriptor.ts
- src/layaAir/laya/d3/graphics/IndexBuffer3D.ts
- src/layaAir/laya/d3/graphics/renderPath/Cluster.ts
- src/layaAir/laya/d3/shader/lighting/ShadowCommon.glsl
- src/layaAir/laya/d3/shader/lighting/ShadowSampler.glsl
- src/layaAir/laya/navigation/2D/Navgiation2DUtils.ts
- src/layaAir/laya/navigation/common/NavMeshGrid.ts
- src/layaAir/laya/renders/Render.ts
- src/layaAir/laya/resource/Mesh2D.ts
- src/layaAir/laya/ui2/UIPackage.ts
- src/layaAir/laya/utils/WasmAdapter.ts
- src/layaAir/platforms/alipay/index.ts

</details>



## Purpose and Scope
This page provides an overview of how to initialize the `Laya` and `Laya3D` engines, configure stage settings via global parameter classes (`Config` and `Config3D`), set up physics backends, and manage runtime states with `LayaEnv`. 

This is a parent page. For details on platform adapters, mini-game runtimes, and platform detection, see [Platform Abstraction and Runtime Environment](#2.1). For details on spatial transformations, math utilities, and the tween animation system, see [Tween and Animation Utilities](#2.2).

Sources: [src/layaAir/Laya.ts:88-107](), [src/layaAir/LayaEnv.ts:4-51]()

---

## Engine Initialization Overview
The engine entry point is managed by the `Laya` class, which provides asynchronous initialization routines (`Laya.init()`). This setup process establishes global systems such as the system and game timers (`Timer`), the asset loading manager (`Loader`), creates the primary HTML canvas via the Platform Abstraction Layer (`PAL`), and initializes the WebGL/WebGPU render device factory. If 3D support is present, `Laya3D.__init__()` is automatically invoked to register 3D shaders, primitives, and default materials.

### Initialization Flow and Code Entities
The following diagram connects the conceptual initialization stages to their respective code entities in the engine.

```mermaid
graph TD
    Init["Laya.init(stageConfig)"] --> PALInit["PAL.__init__()"]
    PALInit --> CanvasInit["Browser.mainCanvas = new HTMLCanvas()"]
    Init --> DeviceInit["LayaGL.renderDeviceFactory.createEngine()"]
    Init --> Laya3DInit["Laya3D.__init__()"]
    Laya3DInit --> ShaderInit3D["ShaderInit3D.__init__()"]
    Laya3DInit --> Scene3DInit["Scene3D.__init__()"]
```
Sources: [src/layaAir/Laya.ts:128-158](), [src/layaAir/Laya3D.ts:93-130]()

---

## Global Configuration and Runtime States
Global configurations are divided between 2D/core parameters in `Config` and 3D-specific parameters in `Config3D`. Developers should modify these properties prior to calling `Laya.init()`. Additionally, `LayaEnv` supplies read-only flags to identify the active execution context (e.g., editor mode via `isPlaying`, native runtime via `isConch`, or modern WebGPU APIs via `isModernAPIs`).

The main loop is driven by the `Render` class, which handles frame timing, visibility changes, throttling modes, and pausing/resuming behavior through `Render.loop()` and `Render.startLoop()`.

### Configuration and Runtime State Flow
```mermaid
graph LR
    Config["Config & Config3D"] --> Init["Laya.init()"]
    LayaEnv["LayaEnv"] --> RuntimeCheck["Environment State Determination"]
    Render["Render.loop()"] --> StageRender["ILaya.stage.render()"]
```
Sources: [src/layaAir/Config.ts:6-12](), [src/layaAir/Config3D.ts:8-13](), [src/layaAir/LayaEnv.ts:4-38](), [src/layaAir/laya/renders/Render.ts:141-184]()

---

## Physics Systems Setup
Physics integration is split between 2D and 3D implementations. For 2D physics, the engine relies on an external Box2D factory assigned to `Laya.physics2D`. For 3D physics, `Laya3D.PhysicsCreateUtil` enables the physics simulation environment and configures memory parameters using `Config3D.defaultPhysicsMemory`.

Sources: [src/layaAir/Laya.ts:81-81](), [src/layaAir/Laya3D.ts:53-70](), [src/layaAir/Config3D.ts:43-43]()

---

## Platform Abstraction and Runtime Environment (#2.1)
The Platform Abstraction Layer (`PAL`) and `Browser` utilities abstract browser differences, mini-game platforms (such as WeChat, ByteDance, and Alipay), and native runtimes. 

For complete details on platform adapters, mini-game runtime bindings, and platform detection logic, see [Platform Abstraction and Runtime Environment](#2.1).

Sources: [src/layaAir/Laya.ts:27-142](), [src/layaAir/LayaEnv.ts:27-38]()

---

## Tween and Animation Utilities (#2.2)
Math structures (such as `Vector2/3/4`, `Matrix3x3/4x4`, `Quaternion`, and `Color`), 3D spatial transformations via `Transform3D`, and animation/tweening utilities are provided to support engine configuration and runtime behavior.

For complete details on math structures, the `Transform3D` component, and the `Tween`/`Tweener`/`TimeLine` system, see [Tween and Animation Utilities](#2.2).

Sources: [src/layaAir/Laya3D.ts:1-43]()

---

# Page: Platform Abstraction and Runtime Environment

# Platform Abstraction and Runtime Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/display/Input.ts
- src/layaAir/laya/net/HttpRequest.ts
- src/layaAir/laya/net/IWebSocket.ts
- src/layaAir/laya/net/LocalStorage.ts
- src/layaAir/laya/net/Socket.ts
- src/layaAir/laya/net/WebSocket.ts
- src/layaAir/laya/platform/BrowserAdapter.ts
- src/layaAir/laya/platform/PlatformAdapters.ts
- src/layaAir/laya/platform/StorageAdapter.ts
- src/layaAir/laya/platform/TextInputAdapter.ts
- src/layaAir/laya/utils/Browser.ts
- src/layaAir/laya/utils/ClassUtils.ts
- src/layaAir/laya/utils/Stat.ts
- src/layaAir/laya/utils/StatUI.ts
- src/layaAir/platforms/minigame/MgBrowserAdapter.ts
- src/layaAir/platforms/minigame/MgDownloader.ts
- src/layaAir/platforms/minigame/MgFileSystemAdapter.ts
- src/layaAir/platforms/minigame/MgMediaAdapter.ts
- src/layaAir/platforms/minigame/MgStorageAdapter.ts
- src/layaAir/platforms/minigame/MgTextInputAdapter.ts
- src/layaAir/platforms/minigame/MgWebSocket.ts
- src/layaAir/platforms/native/NativeBrowserAdapter.ts
- src/layaAir/platforms/taobao/TbTextInputAdapter.ts
- src/layaAir/platforms/taobao/index.ts
- src/layaAir/platforms/weixin/index.ts

</details>



This document describes the platform abstraction layer (PAL) and runtime environment detection systems in LayaAir. These systems enable the engine to run on diverse platforms including web browsers, native applications, and various mini-game platforms (WeChat, Alipay, ByteDance, Taobao, etc.) from a single codebase.

---

## Overview

LayaAir abstracts platform differences through several interconnected mechanisms:

1.  **PAL (Platform Abstraction Layer)**: Unified interfaces for platform-specific functionality (DOM, media, input, file system, storage).
2.  **Browser**: Utility class for platform detection, device capabilities, and viewport management [src/layaAir/laya/utils/Browser.ts:11-18]().
3.  **LayaEnv**: Runtime environment state (versioning, editor vs. player mode, native detection).
4.  **Platform Adapters**: Implementation modules for specific runtimes (Mini-games via `MgBrowserAdapter`, LayaNative via `NativeBrowserAdapter`) [src/layaAir/platforms/minigame/MgBrowserAdapter.ts:17](), [src/layaAir/platforms/native/NativeBrowserAdapter.ts:10]().

### Architecture Flow

The following diagram illustrates how the engine core interacts with platform-specific implementations through the PAL.

**Platform Abstraction Architecture**

```mermaid
graph TB
    subgraph "ApplicationAndEngineCore"
        LayaCore["Laya.ts"]
        Laya3D["Laya3D.ts"]
        Input["Input.ts"]
        SoundManager["SoundManager.ts"]
    end
    
    subgraph "AbstractionLayer"
        PAL["PAL (PlatformAdapters.ts)"]
        Browser["Browser.ts"]
        LayaEnv["LayaEnv.ts"]
    end
    
    subgraph "PlatformAdaptersImplementations"
        Web["BrowserAdapter.ts"]
        Native["NativeBrowserAdapter.ts"]
        MiniGame["MgBrowserAdapter.ts"]
    end
    
    LayaCore -->|"calls PAL.__init__"| PAL
    Laya3D -->|"initializes 3D settings"| Browser
    Input -->|"uses PAL.textInput"| PAL
    SoundManager -->|"uses PAL.media"| PAL
    
    PAL --> Web
    PAL --> Native
    PAL --> MiniGame
    
    Browser -.->|"detects environment"| Web
    Browser -.->|"detects environment"| Native
    Browser -.->|"detects environment"| MiniGame
```

Sources: [src/layaAir/laya/utils/Browser.ts:11-18](), [src/layaAir/laya/display/Input.ts:3-7]()

---

## Browser: Platform and Device Detection

The `Browser` class is the primary utility for identifying the runtime environment. It parses `userAgent` strings and checks for platform-specific global objects [src/layaAir/laya/utils/Browser.ts:11-18]().

### Device and OS Detection
The engine provides boolean flags for granular environmental checks:

| Category | Properties |
| :--- | :--- |
| **Mobile** | `onMobile`, `onIOS`, `onAndroid`, `onIPhone`, `onIPad`, `onOpenHarmonyOS` [src/layaAir/laya/utils/Browser.ts:21-68]() |
| **Desktop** | `onPC`, `onMac` [src/layaAir/laya/utils/Browser.ts:35-39,120-123]() |
| **Browsers** | `onChrome`, `onSafari`, `onFirefox`, `onEdge`, `onIE` [src/layaAir/laya/utils/Browser.ts:91-110,208-220]() |
| **Native** | `onLayaRuntime` (True when running in LayaNative/Conch) [src/layaAir/laya/utils/Browser.ts:222-226]() |

Sources: [src/layaAir/laya/utils/Browser.ts:21-226]()

### Mini-Game Platform Support
LayaAir provides explicit detection for a wide array of mini-game environments:

| Flag | Platform | Flag | Platform |
| :--- | :--- | :--- | :--- |
| `onWXMiniGame` | WeChat [src/layaAir/laya/utils/Browser.ts:131-136]() | `onAlipayMiniGame` | Alipay [src/layaAir/laya/utils/Browser.ts:166-171]() |
| `onTTMiniGame` | ByteDance/TikTok [src/layaAir/laya/utils/Browser.ts:187-192]() | `onBDMiniGame` | Baidu [src/layaAir/laya/utils/Browser.ts:137-142]() |
| `onQQMiniGame` | Mobile QQ [src/layaAir/laya/utils/Browser.ts:173-178]() | `onQGMiniGame` | OPPO [src/layaAir/laya/utils/Browser.ts:152-157]() |
| `onVVMiniGame` | VIVO [src/layaAir/laya/utils/Browser.ts:159-164]() | `onKGMiniGame` | Xiaomi [src/layaAir/laya/utils/Browser.ts:145-150]() |
| `onHWMiniGame` | Huawei [src/layaAir/laya/utils/Browser.ts:193-198]() | `onTBMiniGame` | Taobao [src/layaAir/laya/utils/Browser.ts:201-206]() |

Sources: [src/layaAir/laya/utils/Browser.ts:131-206]()

### Reliable Platform Identification
While `onMobile` is derived from `userAgent`, `Browser.platform` provides a numeric constant representing the actual hardware platform:
*   `PLATFORM_PC = 0`
*   `PLATFORM_ANDROID = 1`
*   `PLATFORM_IOS = 2`

Sources: [src/layaAir/laya/utils/Browser.ts:236-247]()

---

## PAL: Platform Abstraction Layer

The `PAL` class (Platform Abstraction Layer) acts as a registry for platform-specific implementations. It abstracts the environment into specialized adapters.

**Code Entity Mapping: PAL to Adapters**

```mermaid
classDiagram
    class PAL {
        +static browser: IBrowserAdapter
        +static media: IMediaAdapter
        +static textInput: ITextInputAdapter
        +static fs: IFileSystemAdapter
        +static storage: IStorageAdapter
        +static g: any
        +static hasAPI(name: string) boolean
    }
    class MgBrowserAdapter {
        #init()
        +start()
        +onInitRender()
    }
    class NativeBrowserAdapter {
        +init()
        +createMainCanvas()
    }
    class HttpRequest {
        #_http: XMLHttpRequest
        +send(url, data, method)
    }
    class LocalStorage {
        +static setItem(key, value)
        +static getItem(key)
    }
    PAL ..> MgBrowserAdapter : "Mini-Game Impl"
    PAL ..> NativeBrowserAdapter : "Native Impl"
    PAL ..> HttpRequest : "Web Network Impl"
    LocalStorage --> PAL : "uses PAL.storage"
```

### Key PAL Sub-Systems

1.  **`PAL.browser`**: Handles environment-specific lifecycle and DOM operations. The `MgBrowserAdapter` and `NativeBrowserAdapter` extend `BrowserAdapter` to provide these implementations. [src/layaAir/platforms/minigame/MgBrowserAdapter.ts:17](), [src/layaAir/platforms/native/NativeBrowserAdapter.ts:10]()
2.  **`PAL.textInput`**: Abstracts differences between HTML `<input>` and mini-game keyboard APIs. The `Input` class uses `PAL.textInput.begin(this)` to trigger the platform's input UI. [src/layaAir/laya/display/Input.ts:154-163]()
3.  **`PAL.storage`**: Manages persistent key-value storage. `LocalStorage` delegates all operations (`setItem`, `getItem`, `clear`) directly to `PAL.storage`. [src/layaAir/laya/net/LocalStorage.ts:17-73]()

Sources: [src/layaAir/laya/display/Input.ts:154-163](), [src/layaAir/platforms/minigame/MgBrowserAdapter.ts:17](), [src/layaAir/platforms/native/NativeBrowserAdapter.ts:10](), [src/layaAir/laya/net/LocalStorage.ts:17-73]()

---

## Runtime Adaptation Logic

### Native Platform (Conch)
When running on the LayaAir Native Runtime (Conch), the `NativeBrowserAdapter` configures the environment:
*   Sets `Browser.onLayaRuntime = true`. [src/layaAir/platforms/native/NativeBrowserAdapter.ts:15]()
*   Maps `PAL.g` to the native global object `(window as any).conch`. [src/layaAir/platforms/native/NativeBrowserAdapter.ts:17]()
*   Implements WASM loading via `window.WebAssembly.Module` and `Instance`. [src/layaAir/platforms/native/NativeBrowserAdapter.ts:25-40]()

### Mini-Game Adaptation
Mini-games use `MgBrowserAdapter` to handle specialized platform constraints:
*   **WASM Support**: Mini-games often use proprietary WASM loaders (e.g., `WXWebAssembly`, `MYWebAssembly`, `TTWebAssembly`). The `MgBrowserAdapter` bridges these via `setupWasmSupport`. [src/layaAir/platforms/minigame/MgBrowserAdapter.ts:161-175]()
*   **Rendering Tweaks**: On platforms like Alipay or Taobao, the adapter may turn off sRGB or MSAA via `turnOffSRGB()` or `turnOffCapableAndExtension()` to avoid platform-specific driver bugs. [src/layaAir/platforms/minigame/MgBrowserAdapter.ts:133-144]()
*   **File Caching**: `MgDownloader` manages a local file cache via `MgCacheManager` to handle mini-game storage limits. [src/layaAir/platforms/minigame/MgDownloader.ts:10-52]()
*   **Platform Specific Overrides**: For example, `TbFileSystemAdapter` (Taobao platform) handles special base64-encoded manifest serialization (`_MARK` + `_ab2b64`) and path encoding (`_encPath`) for iOS high-performance mode. [src/layaAir/platforms/taobao/index.ts:61-97]()
*   **Lifecycle**: Maps platform `onShow`/`onHide` events to engine `VISIBILITY_CHANGE`, `FOCUS`, and `BLUR` events. [src/layaAir/platforms/minigame/MgBrowserAdapter.ts:91-100]()

### Networking
LayaAir provides `HttpRequest` which wraps the standard `XMLHttpRequest`. [src/layaAir/laya/net/HttpRequest.ts:18-19](). For mini-games, `MgBrowserAdapter` assigns `MgWebSocket` if the platform provides `connectSocket` APIs. [src/layaAir/platforms/minigame/MgBrowserAdapter.ts:42-45]()

Sources: [src/layaAir/platforms/minigame/MgBrowserAdapter.ts:17-175](), [src/layaAir/laya/net/HttpRequest.ts:18-80](), [src/layaAir/platforms/native/NativeBrowserAdapter.ts:13-64](), [src/layaAir/platforms/minigame/MgDownloader.ts:10-52](), [src/layaAir/platforms/taobao/index.ts:61-97]()

---

## Performance Monitoring

The engine provides a `Stat` and `StatUI` system that adapts to the platform's DPI and screen size.

*   **StatUI**: Displays real-time metrics (FPS, DrawCalls, Memory). It calculates font sizes based on `Browser.onMobile` and stage scaling. [src/layaAir/laya/utils/StatUI.ts:57-65]()
*   **Metrics**: Collects data through `LayaGL.statAgent`, covering 2D/3D counts, GPU memory, and specific render pass timings like `T_Frame_Time` and `CT_DrawCall`. [src/layaAir/laya/utils/StatUI.ts:129-138](), [src/layaAir/laya/utils/Stat.ts:173-193]()

Sources: [src/layaAir/laya/utils/StatUI.ts:22-143](), [src/layaAir/laya/utils/Stat.ts:11-193]()

---

# Page: Tween and Animation Utilities

# Tween and Animation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXChunkPages.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXTransform3D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTTransform3D.ts
- src/layaAir/laya/d3/component/Animator/AnimatorControllerLayer.ts
- src/layaAir/laya/d3/component/Animator/factory/AnimatorTransformEventDispatcher.ts
- src/layaAir/laya/d3/component/Animator/factory/IAnimatorFactory.ts
- src/layaAir/laya/d3/component/Animator/factory/data/IAnimatorData.ts
- src/layaAir/laya/d3/component/Animator/factory/runtime/RTAnimatorFactory.ts
- src/layaAir/laya/d3/component/Animator/factory/runtime/RTBatchSyncBuffer.ts
- src/layaAir/laya/d3/component/Animator/factory/web/WebAnimatorApplier.ts
- src/layaAir/laya/d3/component/Animator/factory/web/WebAnimatorFactory.ts
- src/layaAir/laya/d3/component/Animator/manager/AnimatorManager.ts
- src/layaAir/laya/d3/core/Transform3D.ts
- src/layaAir/laya/maths/Bezier.ts
- src/layaAir/laya/maths/Color.ts
- src/layaAir/laya/maths/GrahamScan.ts
- src/layaAir/laya/maths/MathUtils3D.ts
- src/layaAir/laya/maths/Matrix.ts
- src/layaAir/laya/maths/Matrix3x3.ts
- src/layaAir/laya/maths/Matrix4x4.ts
- src/layaAir/laya/maths/Point.ts
- src/layaAir/laya/maths/Quaternion.ts
- src/layaAir/laya/maths/Rectangle.ts
- src/layaAir/laya/maths/Vector2.ts
- src/layaAir/laya/maths/Vector3.ts
- src/layaAir/laya/maths/Vector4.ts
- src/layaAir/laya/maths/Viewport.ts
- src/layaAir/laya/tween/CurvePath.ts
- src/layaAir/laya/tween/ITween.ts
- src/layaAir/laya/tween/PathPoint.ts
- src/layaAir/laya/tween/TimeLine.ts
- src/layaAir/laya/tween/Tween.ts
- src/layaAir/laya/tween/TweenValue.ts
- src/layaAir/laya/tween/Tweener.ts
- src/layaAir/laya/utils/Handler.ts
- src/layaAir/laya/utils/Mouse.ts
- src/layaAir/laya/utils/Pool.ts
- src/samples/3d/LayaAir3D_Advance/DrawTextTexture.ts
- src/samples/3d/LayaAir3D_Advance/Secne3DPlayer2D.ts
- src/samples/3d/LayaAir3D_Camera/D3SpaceToD2Space.ts
- src/samples/3d/LayaAir3D_Camera/PickPixel.ts
- src/samples/3d/LayaAir3D_Camera/RenderTargetCamera.ts
- src/samples/3d/LayaAir3D_Material/StencilDemo.ts
- src/samples/3d/LayaAir3D_Material/UnlitMaterialDemo.ts
- tests/animator/culling-mode.test.cjs

</details>



This page documents the core mathematical foundations and interpolation systems of the LayaAir engine. It covers the `Tween` system for property animation, the `Transform3D` class for spatial manipulation, and the comprehensive math library supporting both 2D and 3D operations.

## Tween System

The Tween system provides a powerful API for interpolating object properties over time. It is built on a modular architecture consisting of the high-level `Tween` manager, the internal `Tweener` execution unit, and `TweenValue` for data handling.

### Core Architecture

The system uses a pooling mechanism for efficiency and supports complex sequencing through chaining and parallel execution [src/layaAir/laya/tween/Tween.ts:37-61](). It uses a specialized `TweenValueAdapter` system to handle non-numeric types like `Vector3` or `Color` [src/layaAir/laya/tween/ITween.ts:54-76]().

**Tween Entity Relationship**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""AnimationTask""]
        B[""PropertyChange""]
        C[""Sequence""]
    end

    subgraph "Code Entity Space"
        A --> D[""Tween""]
        D --> E[""Tweener""]
        B --> F[""TweenValue""]
        E --> G[""Ease""]
        D --> H[""TimeLine""]
    end

    D -- "manages" --> E
    E -- "updates" --> F
    F -- "interpolates via" --> I[""TweenValueAdapter""]
```
Sources: [src/layaAir/laya/tween/Tween.ts:37-61](), [src/layaAir/laya/tween/Tweener.ts:21-65](), [src/layaAir/laya/tween/ITween.ts:54-76](), [src/layaAir/laya/tween/TimeLine.ts]()

### Key Classes and Logic
*   **Tween**: The entry point for creating animations. It provides static methods like `create()`, `to()`, and `killAll()` [src/layaAir/laya/tween/Tween.ts:56-131]().
*   **Tweener**: The internal engine that performs the frame-by-frame update logic. It manages `delay`, `duration`, `repeat`, and `yoyo` behaviors [src/layaAir/laya/tween/Tweener.ts:34-43]().
*   **TweenValue**: Acts as a buffer for numeric values extracted from target objects. It maps property names to internal number arrays (`nums`) [src/layaAir/laya/tween/TweenValue.ts:10-50]().
*   **CurvePath**: Allows for spatial tweening along complex paths including Straight lines, Bezier curves, and Catmull-Rom splines [src/layaAir/laya/tween/CurvePath.ts:6-94]().
*   **TimeLine**: A multi-track animation controller that can manage multiple Tweens in a sequence [src/layaAir/laya/tween/TimeLine.ts]().

### Tween Execution Flow
When a Tween is updated, the `Tweener` calculates the `normalizedTime` based on the elapsed time and the selected `EaseFunction` [src/layaAir/laya/tween/Tweener.ts:63-176](). If a property is an object (like `Vector3`), the `Tweener` uses the `TweenValueAdapterKey` symbol to find the appropriate adapter for reading and writing values to the internal array [src/layaAir/laya/tween/TweenValue.ts:111-153]().

Sources: [src/layaAir/laya/tween/Tween.ts](), [src/layaAir/laya/tween/Tweener.ts](), [src/layaAir/laya/tween/TweenValue.ts](), [src/layaAir/laya/tween/ITween.ts]()

---

## 3D Transformations (Transform3D)

The `Transform3D` class is the central component for managing the position, rotation, and scale of 3D objects. It maintains both local and world space representations and uses a flag-based "dirty" system to optimize matrix calculations.

### Implementation Details
`Transform3D` synchronizes hierarchical data. When a parent's transform changes, it propagates dirty flags to all children [src/layaAir/laya/d3/core/Transform3D.ts:65-76](). In Native/LayaX environments, `LayaXTransform3D` uses shared memory and zero-copy buffers to synchronize TRS (Position, Rotation, Scale) data between JavaScript and the native engine [src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXTransform3D.ts:12-36]().

| Property Type | Internal Storage | Flag |
| :--- | :--- | :--- |
| Local Position | `_localPosition` (Vector3) | `TRANSFORM_LOCALPOS` [src/layaAir/laya/d3/core/Transform3D.ts:38]() |
| Local Rotation | `_localRotation` (Quaternion) | `TRANSFORM_LOCALQUATERNION` [src/layaAir/laya/d3/core/Transform3D.ts:22]() |
| Local Scale | `_localScale` (Vector3) | `TRANSFORM_LOCALSCALE` [src/layaAir/laya/d3/core/Transform3D.ts:40]() |
| World Matrix | `_worldMatrix` (Matrix4x4) | `TRANSFORM_WORLDMATRIX` [src/layaAir/laya/d3/core/Transform3D.ts:34]() |

### Matrix Update Logic
The system lazily updates the world matrix only when requested via `worldMatrix` getter, provided the `TRANSFORM_WORLDMATRIX` flag is set [src/layaAir/laya/d3/core/Transform3D.ts:125-127](). In native runtimes, `RTTransform3D` maintains synchronization via `_rtSyncFlag` [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTTransform3D.ts:64-162]().

```mermaid
sequenceDiagram
    participant S as Sprite3D
    participant T as Transform3D
    participant M as Matrix4x4

    S->>T: "setlocalPosition"
    T->>T: "_setTransformFlag(LOCALMATRIX|WORLDMATRIX)"
    Note over T: "Marks hierarchy as dirty"
    T->>S: "event(Event.TRANSFORM_CHANGED)"
    
    UI->>T: "getworldMatrix"
    T->>T: "checkdirtyflag"
    T->>M: "multiply(parentWorld,localMatrix)"
    M-->>T: "UpdatedMatrix"
    T-->>UI: "Result"
```
Sources: [src/layaAir/laya/d3/core/Transform3D.ts:15-182](), [src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXTransform3D.ts:40-148](), [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTTransform3D.ts:9-101]()

---

## Math Utilities

LayaAir includes a high-performance math library optimized for real-time rendering, supporting both 2D and 3D operations.

### Linear Algebra
*   **Vectors**: `Vector2`, `Vector3`, and `Vector4` support standard operations like `add`, `subtract`, `multiply`, `dot`, `cross`, and `lerp` [src/layaAir/laya/maths/Vector3.ts](), [src/layaAir/laya/maths/Vector4.ts]().
*   **Matrices**: 
    *   `Matrix3x3`: Used for 2D transformations (translation, rotation, scale) and 3D rotation kernels [src/layaAir/laya/maths/Matrix3x3.ts]().
    *   `Matrix4x4`: The standard 4x4 matrix for 3D projection, view, and world transformations [src/layaAir/laya/maths/Matrix4x4.ts]().
*   **Quaternion**: Used for robust 3D rotations, avoiding gimbal lock. It supports rotation conversions and matrix integrations [src/layaAir/laya/maths/Quaternion.ts]().

### Geometry and Collision
The engine provides primitives for spatial queries and culling:
*   **Rectangle**: Defines a 2D area with `x`, `y`, `width`, and `height`. Includes intersection and containment logic [src/layaAir/laya/maths/Rectangle.ts:11-189]().
*   **Bezier**: Provides static methods for calculating points on quadratic and cubic Bezier curves [src/layaAir/laya/maths/Bezier.ts]().
*   **MathUtils3D**: Contains constants like `ZeroTolerance` and utility functions for angle conversion and numerical stability [src/layaAir/laya/maths/MathUtils3D.ts]().

### Color Management
The `Color` class handles RGBA values. It includes utilities for converting between Gamma and Linear space, as well as Hex string parsing [src/layaAir/laya/maths/Color.ts](). It integrates with the Tween system via `TweenValue` to animate colors by converting them to hex values or separate channels [src/layaAir/laya/tween/TweenValue.ts]().

**Math Utility Architecture**

```mermaid
graph LR
    subgraph "2D Math"
        V2[""Vector2""]
        M3[""Matrix3x3""]
        RECT[""Rectangle""]
        PT[""Point""]
    end

    subgraph "3D Math"
        V3[""Vector3""]
        V4[""Vector4""]
        M4[""Matrix4x4""]
        QUAT[""Quaternion""]
    end

    subgraph "Spatial Utilities"
        BND[""Bounds""]
        RAY[""Ray""]
        COLL[""CollisionUtils""]
    end

    V2 -- "used by" --> M3
    V3 -- "used by" --> M4
    QUAT -- "converts to" --> M4
    BND -- "uses" --> V3
```

Sources: [src/layaAir/laya/maths/Vector3.ts](), [src/layaAir/laya/maths/Matrix3x3.ts](), [src/layaAir/laya/maths/Color.ts](), [src/layaAir/laya/maths/Rectangle.ts](), [src/layaAir/laya/maths/Vector4.ts](), [src/layaAir/laya/maths/MathUtils3D.ts](), [src/layaAir/laya/maths/Bezier.ts]()

---

# Page: Scene Graph and Component System

# Scene Graph and Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/Const.ts
- src/layaAir/laya/bridge/Bridge3DCamera.ts
- src/layaAir/laya/bridge/Bridge3DData.ts
- src/layaAir/laya/bridge/Bridge3DScene3D.ts
- src/layaAir/laya/bridge/Bridge3DSceneInternal.ts
- src/layaAir/laya/bridge/Bridge3DSprite.ts
- src/layaAir/laya/bridge/ModuleDef.ts
- src/layaAir/laya/bridge/render/Bridge3DContext.ts
- src/layaAir/laya/bridge/render/Bridge3DRenderElement.ts
- src/layaAir/laya/bridge/render/RTBridge3DContext.ts
- src/layaAir/laya/bridge/render/RTBridge3DRenderElement.ts
- src/layaAir/laya/bridge/render/RTBridge3DRenderProcess.ts
- src/layaAir/laya/bridge/render/WebBridge3DRenderProcess.ts
- src/layaAir/laya/components/Component.ts
- src/layaAir/laya/components/Script.ts
- src/layaAir/laya/d3/component/Script3D.ts
- src/layaAir/laya/display/Area2D.ts
- src/layaAir/laya/display/Node.ts
- src/layaAir/laya/display/Scene.ts
- src/layaAir/laya/display/Scene2DSpecial/Camera2D.ts
- src/layaAir/laya/display/Scene2DSpecial/Scene2DSpecialManager.ts
- src/layaAir/laya/events/Event.ts
- src/layaAir/laya/events/InputManager.ts
- src/samples/2d/Camera2DDemo.ts

</details>



**Purpose**: This document describes the scene graph and component system in LayaAir, which provides the hierarchical node structure for organizing display objects and the component-based architecture for attaching behavior and rendering capabilities to nodes.

**Scope**: This document covers:
- The `Node` class hierarchy and parent-child relationships [src/layaAir/laya/display/Node.ts:36-36]().
- The component system with its lifecycle management [src/layaAir/laya/components/Component.ts:13-256]().
- High-level 2D and 3D scene graph integration, including the Bridge3D system [src/layaAir/laya/bridge/Bridge3DSprite.ts:49-73]().
- Links to specialized scripting systems and child pages for deep technical details.

For detailed technical specifications on the lifecycle and node implementation, see [Node Hierarchy and Component Lifecycle](#3.1).
For scene loading, open/close lifecycles, and the full `laya/bridge` render process details, see [Scene Loading and the 3D-in-2D Bridge](#3.2).

---

## Node Hierarchy

The scene graph in LayaAir is built on the `Node` base class, which manages all objects displayed in the runtime display list [src/layaAir/laya/display/Node.ts:29-31](). The display list is a tree structure where each node can maintain child display objects [src/layaAir/laya/display/Node.ts:31-31]().

### Node Class Structure

The following diagram maps the logical hierarchy to specific classes and files within the codebase.

Title: Node Hierarchy and Code Entity Mapping
```mermaid
graph TB
    Node["Node<br/>(laya/display/Node.ts)"]
    Sprite["Sprite<br/>(laya/display/Sprite.ts)"]
    Sprite3D["Sprite3D<br/>(laya/d3/core/Sprite3D.ts)"]
    Stage["Stage<br/>(laya/display/Stage.ts)"]
    Scene["Scene<br/>(laya/display/Scene.ts)"]
    Scene3D["Scene3D<br/>(laya/d3/core/scene/Scene3D.ts)"]
    GWidget["GWidget<br/>(laya/ui2/GWidget.ts)"]
    Area2D["Area2D<br/>(laya/display/Area2D.ts)"]
    Camera2D["Camera2D<br/>(laya/display/Scene2DSpecial/Camera2D.ts)"]
    
    Node --> Sprite
    Node --> Sprite3D
    Node --> GWidget
    Sprite --> Stage
    Sprite --> Scene
    Sprite --> Area2D
    Sprite --> Camera2D
    Sprite3D --> Scene3D
```

**Sources**: [src/layaAir/laya/display/Node.ts:36-36](), [src/layaAir/laya/display/Node.ts:22-26](), [src/layaAir/laya/display/Area2D.ts:16-17](), [src/layaAir/laya/display/Scene2DSpecial/Camera2D.ts:15-15]()

### Parent-Child Relationships

Nodes maintain parent-child relationships through internal arrays and bit-flags. The `Node` class provides a standard interface for manipulating this hierarchy, including `addChild` and `removeChild`.

- **Node Types**: Nodes use `_nodeType` to distinguish between 2D (`0`), 3D (`1`), and New UI (`2`) nodes [src/layaAir/laya/display/Node.ts:70-72]().
- **Bit Flags**: State is managed via `NodeFlags`, such as `ACTIVE`, `DISPLAY`, and `HAS_SCRIPT` [src/layaAir/laya/Const.ts:13-37]().
- **Logical Containers**: Nodes can define a `_$container` to redirect child operations (like `addChild`) to a sub-node while maintaining the logical parent-child link [src/layaAir/laya/display/Node.ts:78-88]().

For details on the specific implementation of these relationships and the `Node` base class, see [Node Hierarchy and Component Lifecycle](#3.1).

**Sources**: [src/layaAir/laya/display/Node.ts:51-88](), [src/layaAir/laya/Const.ts:13-37]()

---

## Component System

LayaAir uses a component-based architecture where functionality is modularized and attached to nodes via components.

### Component Base Class

The `Component` class is the base class for all behaviors. It maintains a reference to its `owner` node [src/layaAir/laya/components/Component.ts:30-30]() and tracks its own lifecycle status via `_status` (0: Unawaked, 1: Awaked, 2: Starting, 3: Started, 4: Destroyed) [src/layaAir/laya/components/Component.ts:24-24]().

Title: Component Type Mapping
```mermaid
graph LR
    Component["Component<br/>(laya/components/Component.ts)"]
    Script["Script<br/>(laya/components/Script.ts)"]
    Script3D["Script3D<br/>(laya/d3/component/Script3D.ts)"]
    Widget["Widget<br/>(laya/components/Widget.ts)"]
    
    Component --> Script
    Script --> Script3D
    Component --> Widget
```

**Sources**: [src/layaAir/laya/components/Component.ts:13-38](), [src/layaAir/laya/components/Script.ts:15-28](), [src/layaAir/laya/d3/component/Script3D.ts:7-8]()

### Component Lifecycle

The lifecycle is driven by the `ComponentDriver`, which is held by the node's scene or the stage [src/layaAir/laya/components/Component.ts:262-263](). Key methods are called in a specific sequence:

| Method | Execution Context | Code Reference |
| :--- | :--- | :--- |
| `onAwake` | Called when component is first initialized. | [src/layaAir/laya/components/Component.ts:254-256]() |
| `onEnable` | Called when component or owner becomes active. | [src/layaAir/laya/components/Component.ts:268-269]() |
| `onDisable` | Called when the component or owner becomes inactive. | [src/layaAir/laya/components/Component.ts:213-214]() |
| `onDestroy` | Called when the component is removed or destroyed. | [src/layaAir/laya/components/Component.ts:221-222]() |

For a detailed breakdown of the lifecycle flow and `ComponentDriver` execution, see [Node Hierarchy and Component Lifecycle](#3.1).

**Sources**: [src/layaAir/laya/components/Component.ts:248-285]()

---

## Scripting and Input

### Script Component
The `Script` class extends `Component` to provide automatic event wiring. When a script is enabled, it automatically registers for physics and input events if the corresponding methods are implemented in the subclass [src/layaAir/laya/components/Script.ts:33-62](). `Script3D` is maintained as an alias for `Script` to ensure backward compatibility [src/layaAir/laya/d3/component/Script3D.ts:7-8]().

### Input Management
Input is handled by the `InputManager`, which coordinates mouse, touch, and keyboard events across the node hierarchy [src/layaAir/laya/events/InputManager.ts:28-28](). It tracks the active touch target (`_touchTarget`) and manages multi-touch state via `TouchInfo` [src/layaAir/laya/events/InputManager.ts:89-95](). It also supports event capturing via `onMouseDownCapture` [src/layaAir/laya/events/InputManager.ts:78-78]().

**Sources**: [src/layaAir/laya/components/Script.ts:15-62](), [src/layaAir/laya/events/InputManager.ts:28-119]()

---

## 2D and 3D Integration

LayaAir provides advanced integration between 2D and 3D spaces, allowing 3D objects to be nested within 2D hierarchies.

### Area2D and Camera2D
`Area2D` provides a localized 2D coordinate space that can be controlled by a `Camera2D` [src/layaAir/laya/display/Area2D.ts:16-17](). This system allows for screen-to-world coordinate transformations via `transformPoint` [src/layaAir/laya/display/Area2D.ts:147-174]() and camera-based culling within 2D scenes [src/layaAir/laya/display/Area2D.ts:106-110]().

### Bridge3D System
The `Bridge3D` system allows for high-performance embedding of 3D content into 2D scenes.
- **Bridge3DSprite**: A 2D/3D bridge container that allows 3D node trees to be managed as 2D children [src/layaAir/laya/bridge/Bridge3DSprite.ts:44-49](). It uses `pixelsPerUnit` to define the conversion ratio between 3D units and 2D pixels [src/layaAir/laya/bridge/Bridge3DSprite.ts:169-171]().
- **Bridge3DScene3D**: An optimized `Scene3D` implementation that handles the 3D rendering pipeline for bridged objects [src/layaAir/laya/bridge/Bridge3DScene3D.ts:31-32]().
- **Bridge3DCamera**: A specialized camera for rendering 3D nodes within 2D contexts, supporting 2D pixel-to-3D unit scaling [src/layaAir/laya/bridge/Bridge3DCamera.ts:1-25]().

For details on scene open/close lifecycles and the underlying render processes (`Bridge3DScene3D`, `Bridge3DCamera`, and render execution), see [Scene Loading and the 3D-in-2D Bridge](#3.2).

**Sources**: [src/layaAir/laya/display/Area2D.ts:16-111](), [src/layaAir/laya/bridge/Bridge3DSprite.ts:44-73](), [src/layaAir/laya/bridge/Bridge3DScene3D.ts:31-42]()

---

# Page: Node Hierarchy and Component Lifecycle

# Node Hierarchy and Component Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CPUPARTICLE_BASELINE.md
- src/layaAir/laya/Const.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXRenderEngine.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXBounds.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXDefineDatas.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/NativeBounds.ts
- src/layaAir/laya/components/Component.ts
- src/layaAir/laya/components/ComponentDriver.ts
- src/layaAir/laya/components/Script.ts
- src/layaAir/laya/d3/component/Script3D.ts
- src/layaAir/laya/display/Area2D.ts
- src/layaAir/laya/display/Node.ts
- src/layaAir/laya/display/Scene2DSpecial/Camera2D.ts
- src/layaAir/laya/display/Scene2DSpecial/Scene2DSpecialManager.ts
- src/layaAir/laya/events/Event.ts
- src/layaAir/laya/events/InputManager.ts
- src/samples/2d/Camera2DDemo.ts
- tests/component-driver-dispatch.cjs
- tests/layax-preparation-state.mjs

</details>



**Purpose**: This document details the foundational scene graph and component architecture of LayaAir. It explains how nodes form a hierarchical structure, how the component model extends node behavior, and the internal drivers that manage their lifecycles and interactions.

**Scope**: This page covers:
- The `Node` base class and its tree-based hierarchy.
- The `Component` model and its execution lifecycle (`onAwake`, `onStart`, `onEnable`, `onUpdate`, etc.).
- Script component auto-wiring and event binding.
- `ComponentDriver` execution and performance monitoring.
- `InputManager` hit-testing and event dispatching.
- `Sprite3D` integration into the scene graph.

---

## Node Hierarchy

The LayaAir scene graph is built upon the `Node` class. It manages parent-child relationships and provides the structural backbone for display objects.

### Node Architecture and Entity Mapping

The following diagram bridges the conceptual "Node" system with its implementation and specialized subclasses.

Title: Node Hierarchy Architecture

```mermaid
graph TD
    NodeBase["Node"]
    Sprite["Sprite"]
    Sprite3D["Sprite3D"]
    Stage["Stage"]
    GWidget["GWidget"]
    Scene["Scene"]

    NodeBase -->|is3D=false| Sprite
    NodeBase -->|is3D=true| Sprite3D
    Sprite -->|Root| Stage
    Sprite -->|UI Container| Scene
    NodeBase -->|UI| GWidget

    subgraph InternalState ["Internal State (NodeFlags)"]
        NodeBase -.-> Active["ACTIVE (0x1)"]
        NodeBase -.-> Displayed["DISPLAYED_INSTAGE (0x80)"]
        NodeBase -.-> HasScript["HAS_SCRIPT (0x800)"]
    end

    subgraph HierarchyMgmt ["Hierarchy Management"]
        NodeBase -.-> Children["_children"]
        NodeBase -.-> Parent["_parent"]
        NodeBase -.-> Container["_$container"]
    end
```

**Sources**: `[src/layaAir/laya/display/Node.ts:36-108]()`, `[src/layaAir/laya/display/Sprite.ts:1-50]`, `[src/layaAir/laya/d3/core/Sprite3D.ts:30-188]`, `[src/layaAir/laya/display/Scene.ts:82-96]()`

### Key Hierarchy Functions
Nodes manage their position in the tree through several internal and public methods:
- **`addChild(node: Node)`**: Adds a child and updates its `_parent` reference. If `_$container` is defined, the child is added to the container instead `[src/layaAir/laya/display/Node.ts:579-605]()`.
- **`_setBit(bit: number, value: boolean)`**: Internal state management using `NodeFlags`. If the bit is in `_reactiveBits`, it triggers `_onSetBit` `[src/layaAir/laya/display/Node.ts:187-201]()`.
- **`activeInHierarchy`**: A getter that checks if the node and all its ancestors are active `[src/layaAir/laya/display/Node.ts:335-345]()`.
- **`_nodeType`**: Identifies the node category: `0` for 2D, `1` for 3D, `2` for New UI `[src/layaAir/laya/display/Node.ts:72]()`.

**Sources**: `[src/layaAir/laya/display/Node.ts:36-149]()`, `[src/layaAir/laya/Const.ts:13-37]()`

---

## Component Model and Lifecycle

Functionality in LayaAir is encapsulated in `Component` objects. These are attached to `Node` instances via the `owner` property.

### Component Lifecycle Flow

The `ComponentDriver` orchestrates the execution of lifecycle methods across all active components.

Title: Component Lifecycle State Machine

```mermaid
graph TD
    Add["addComponent()"] --> Added["onAdded()"]
    Added --> ActiveCheck{"Node Active?"}
    ActiveCheck -->|Yes| Awake["onAwake()"]
    Awake --> Enable["onEnable()"]
    Enable --> Start["onStart() (Once)"]
    Start --> Update["onUpdate() (Every Frame)"]
    Update --> LateUpdate["onLateUpdate()"]
    LateUpdate --> Update
    
    ActiveCheck -->|No| Wait["Wait for Activation"]
    Update -->|Disable| Disable["onDisable()"]
    Disable -->|Enable| Enable
    Update -->|Destroy| Destroy["onDestroy()"]

    subgraph DriverExec ["Driver Execution"]
        StartCall["ComponentDriver.callStart()"]
        UpdateCall["ComponentDriver.callUpdate()"]
        LateUpdateCall["ComponentDriver.callLateUpdate()"]
    end
```

**Sources**: `[src/layaAir/laya/components/Component.ts:13-282]()`, `[src/layaAir/laya/components/ComponentDriver.ts:23-112]()`

### Lifecycle Method Details

| Method | Execution Context | Code Reference |
| :--- | :--- | :--- |
| `onAwake` | Called when the component is first activated. | `[src/layaAir/laya/components/Component.ts:255]()` |
| `onEnable` | Called whenever the component or its owner node becomes active. | `[src/layaAir/laya/components/Component.ts:268]()` |
| `onStart` | Called before the first `onUpdate` after the component is enabled. | `[src/layaAir/laya/components/ComponentDriver.ts:29]()` |
| `onUpdate` | Called every frame by the `ComponentDriver`. | `[src/layaAir/laya/components/ComponentDriver.ts:48]()` |
| `onLateUpdate` | Called every frame after all `onUpdate` calls are finished. | `[src/layaAir/laya/components/ComponentDriver.ts:68]()` |
| `onDisable` | Called when the component is disabled or its node becomes inactive. | `[src/layaAir/laya/components/Component.ts:279]()` |
| `onDestroy` | Called when the component is being removed or the node is destroyed. | `[src/layaAir/laya/components/Component.ts:221]()` |

**Sources**: `[src/layaAir/laya/components/Component.ts:190-222]()`, `[src/layaAir/laya/components/ComponentDriver.ts:24-131]()`

---

## Script Component Auto-Wiring

The `Script` class provides automatic event binding for common engine events such as input and physics.

### Automatic Event Binding
When a `Script` is initialized, `setupScript()` is called. It checks for the existence of specific method names on the script instance and automatically registers them as listeners on the `owner` node or `Stage`.

```typescript
// Example of internal auto-wiring in Script.ts
if (func = this.onMouseDown) owner.on(Event.MOUSE_DOWN, this, func);
if (func = this.onKeyDown) ILaya.stage.on(Event.KEY_DOWN, this, func);
```

**Supported Auto-wired Events**:
- **Mouse/Touch**: `onMouseDown`, `onMouseUp`, `onMouseMove`, `onMouseClick`, `onMouseDrag`, `onMouseOver`, `onMouseOut` `[src/layaAir/laya/components/Script.ts:46-57]()`.
- **Keyboard**: `onKeyDown`, `onKeyUp`, `onKeyPress` `[src/layaAir/laya/components/Script.ts:59-61]()`.
- **Physics**: `onTriggerEnter`, `onTriggerStay`, `onTriggerExit`, `onCollisionEnter`, `onCollisionStay`, `onCollisionExit` `[src/layaAir/laya/components/Script.ts:37-44]()`.

**Sources**: `[src/layaAir/laya/components/Script.ts:33-62]()`, `[src/layaAir/laya/d3/component/Script3D.ts:7-8]`

---

## ComponentDriver and Execution

The `ComponentDriver` is the engine's central hub for processing component logic. It maintains sets of components categorized by their required lifecycle calls.

### Performance Tracking
`ComponentDriver` utilizes `LayaGL.statAgent` to record the time spent in script updates, providing data for engine performance statistics:
- **Update Time**: Tracked via `StatElement.T_ScriptUpdateTime` `[src/layaAir/laya/components/ComponentDriver.ts:56]()`.
- **LateUpdate Time**: Tracked via `StatElement.T_ScriptLateUpdateTime` `[src/layaAir/laya/components/ComponentDriver.ts:76]()`.

### Execution Logic
The driver processes components in batches. If a component's `_status` is `1` (awaked) and it hasn't started, it is flagged for `callStart()` `[src/layaAir/laya/components/Component.ts:251-257]`, `[src/layaAir/laya/components/ComponentDriver.ts:25-34]()`.

**Sources**: `[src/layaAir/laya/components/ComponentDriver.ts:9-178]()`

---

## InputManager and Hit-Testing

The `InputManager` handles the conversion of native browser/platform events into LayaAir `Event` objects and performs hit-testing to determine event targets.

### Event Processing Pipeline

Title: InputManager Event Dispatch Pipeline

```mermaid
graph LR
    Native["Browser Event"] --> HandleMouse["InputManager.handleMouse()"]
    HandleMouse --> HitTest["Hit-Testing (Stage/Area2D)"]
    HitTest --> Dispatch["EventDispatcher.event()"]
    Dispatch --> ScriptBinding["Script.onMouseDown()"]

    subgraph InputEntities ["Input Entities"]
        inst["_inst"]
        mouseTouch["_mouseTouch"]
        pressKeys["_pressKeys"]
    end
```

**Key Responsibilities**:
- **Multi-touch**: Managed via `_touches` array and `multiTouchEnabled` flag `[src/layaAir/laya/events/InputManager.ts:34,113]()`.
- **Click Threshold**: Uses `clickTestThreshold` (default 10 pixels) to distinguish between a click and a drag `[src/layaAir/laya/events/InputManager.ts:49]()`.
- **Keyboard State**: Tracks currently pressed keys in the `_pressKeys` set `[src/layaAir/laya/events/InputManager.ts:116,186]()`.
- **Capture Phase**: `onMouseDownCapture` allows preprocessing before the standard dispatch `[src/layaAir/laya/events/InputManager.ts:78]()`.

**Sources**: `[src/layaAir/laya/events/InputManager.ts:28-113]`, `[src/layaAir/laya/events/Event.ts:23-43]()`

---

## Sprite3D and 3D Integration

`Sprite3D` is the specialized node for 3D environments, integrating with the scene graph alongside 2D nodes.

### 3D Spatial Hierarchy
- **Transform**: Every `Sprite3D` has a `Transform3D` component created via the 3D module factory `[src/layaAir/laya/d3/core/Sprite3D.ts:190]()`.
- **Layering**: Supports a `layer` property (0-30) for camera culling and physics filtering `[src/layaAir/laya/d3/core/Sprite3D.ts:133-146]()`.
- **Static Batching**: Uses static flags to indicate if the node is part of a static batch, optimizing draw calls `[src/layaAir/laya/d3/core/Sprite3D.ts:21-24,152-160]()`.

**Sources**: `[src/layaAir/laya/d3/core/Sprite3D.ts:30-211]()`

---

# Page: Scene Loading and the 3D-in-2D Bridge

# Scene Loading and the 3D-in-2D Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/bridge/Bridge3DCamera.ts
- src/layaAir/laya/bridge/Bridge3DData.ts
- src/layaAir/laya/bridge/Bridge3DScene3D.ts
- src/layaAir/laya/bridge/Bridge3DSceneInternal.ts
- src/layaAir/laya/bridge/Bridge3DSprite.ts
- src/layaAir/laya/bridge/ModuleDef.ts
- src/layaAir/laya/bridge/render/Bridge3DContext.ts
- src/layaAir/laya/bridge/render/Bridge3DRenderElement.ts
- src/layaAir/laya/bridge/render/RTBridge3DContext.ts
- src/layaAir/laya/bridge/render/RTBridge3DRenderElement.ts
- src/layaAir/laya/bridge/render/RTBridge3DRenderProcess.ts
- src/layaAir/laya/bridge/render/WebBridge3DRenderProcess.ts
- src/layaAir/laya/display/Scene.ts
- src/samples/2d/3din2d/Bridge3DAnimator.ts
- src/samples/2d/3din2d/Bridge3DClipRectTest.ts
- src/samples/2d/3din2d/Bridge3DMultiLight.ts
- src/samples/2d/3din2d/Bridge3DPBRMaterial.ts
- src/samples/2d/3din2d/Bridge3DParticle.ts
- src/samples/2d/3din2d/Bridge3DPostProcessTest.ts
- src/samples/2d/3din2d/Bridge3DShadow.ts
- src/samples/2d/3din2d/Bridge3DSkewTest.ts
- src/samples/2d/3din2d/Bridge3DTest.ts

</details>



## Purpose and Scope
This page documents the architecture of the 2D `Scene` class, its lifecycle and memory management mechanisms, and the `laya/bridge` subsystem. The 3D-in-2D bridge allows 3D content (`Sprite3D`, `Scene3D`, animations, particles, and PBR materials) to be embedded directly inside a standard 2D display list (`Sprite`, `Scene`) with correct depth sorting, transformations, clipping, and coordinate mapping.

---

## 1. The 2D Scene Class and Lifecycle

The `Scene` class extends `Sprite` and serves as the root container for 2D UI hierarchies, game worlds, and embedded 3D bridge contexts [src/layaAir/laya/display/Scene.ts:82](). 

### Memory Management and Tracking
Unlike regular display objects, scenes are not automatically garbage-collected when removed from the display list. 
- **`Scene.unDestroyedScenes`**: A static `Set<Scene>` tracking all instantiated yet un-destroyed scenes to assist memory audits [src/layaAir/laya/display/Scene.ts:91]().
- **`autoDestroyAtClosed`**: A boolean flag indicating whether the scene should automatically destroy its internal nodes and GPU/CPU resources when closed [src/layaAir/laya/display/Scene.ts:122]().

### Initialization and Component Managers
When the engine boots, `Scene.__init__()` sets up global uniform maps such as `scene2DUniformMap` for `Sprite2D` rendering and Light2D integration [src/layaAir/laya/display/Scene.ts:112-116](). Scenes also support pluggable element component managers via `Scene.regManager()` [src/layaAir/laya/display/Scene.ts:107-109]().

```typescript
// Example: Creating a 2D scene with auto-initialized bridge support
const scene2D = new Scene();
scene2D.autoDestroyAtClosed = true;
```

| Property / Method | Type | Description |
| :--- | :--- | :--- |
| `Scene.unDestroyedScenes` | `Set<Scene>` | Read-only static set tracking active scenes for memory management [src/layaAir/laya/display/Scene.ts:91](). |
| `autoDestroyAtClosed` | `boolean` | Determines if closing the scene triggers complete node and resource destruction [src/layaAir/laya/display/Scene.ts:122](). |
| `bridge3D` | `IBridge3DData \| null` | Serializable configuration holder for embedded 3D content [src/layaAir/laya/display/Scene.ts:157-159](). |
| `bridge3DInternal` | `IBridge3DSceneInternal` | Runtime manager executing lifecycle operations for the 3D bridge [src/layaAir/laya/display/Scene.ts:147-149](). |

Sources:
- `src/layaAir/laya/display/Scene.ts:82-192`

---

## 2. Architecture of the 3D-in-2D Bridge (`laya/bridge`)

The 3D-in-2D bridge decouples serializable configurations from active rendering pipelines. It bridges the gap between 2D screen coordinates and 3D world space.

### Code-Entity Mapping for Bridge Subsystems

```mermaid
graph TD
    subgraph "Serialization & Data Space"
        B3DData["Bridge3DData<br/>src/layaAir/laya/bridge/Bridge3DData.ts"]
    end

    subgraph "Runtime Management Space"
        SceneCls["Scene<br/>src/layaAir/laya/display/Scene.ts"]
        Internal["Bridge3DSceneInternal<br/>src/layaAir/laya/bridge/Bridge3DSceneInternal.ts"]
    end

    subgraph "Rendering Entity Space"
        Sprite3DBridge["Bridge3DSprite<br/>src/layaAir/laya/bridge/Bridge3DSprite.ts"]
        Scene3DBridge["Bridge3DScene3D<br/>src/layaAir/laya/bridge/Bridge3DScene3D.ts"]
        CameraBridge["Bridge3DCamera<br/>src/layaAir/laya/bridge/Bridge3DCamera.ts"]
    end

    B3DData -->|"Configures"| Internal
    SceneCls -->|"Holds _bridge3DInternal"| Internal
    Internal -->|"Spawns & Manages"| Scene3DBridge
    Scene3DBridge -->|"Contains"| CameraBridge
    Sprite3DBridge -->|"Renders via"| Scene3DBridge
```

Sources:
- `src/layaAir/laya/display/Scene.ts:130-165`
- `src/layaAir/laya/bridge/Bridge3DData.ts:10-75`
- `src/layaAir/laya/bridge/Bridge3DSceneInternal.ts:16-148`
- `src/layaAir/laya/bridge/Bridge3DScene3D.ts:32-157`
- `src/layaAir/laya/bridge/Bridge3DSprite.ts:49-138`

---

## 3. Core Bridge Classes and Render Pipeline

### `Bridge3DData`
`Bridge3DData` holds serializable properties exposed to the IDE and `.ls` / `.lh` scene files [src/layaAir/laya/bridge/Bridge3DData.ts:4-10](). It stores `cameraZDistance`, `cameraFarPlane`, `orthographicCamera`, and nested records for `scene3dSettings` and `cameraSettings` [src/layaAir/laya/bridge/Bridge3DData.ts:11-18]().

### `Bridge3DSceneInternal`
`Bridge3DSceneInternal` manages the runtime lifecycle of `Bridge3DScene3D` and registered `Bridge3DSprite` instances [src/layaAir/laya/bridge/Bridge3DSceneInternal.ts:11-16](). It listens to `Event.TRANSFORM_CHANGED` and `Event.RESIZE` on the 2D scene to update coordinate offset matrices [src/layaAir/laya/bridge/Bridge3DSceneInternal.ts:62-68]().

### `Bridge3DScene3D`
`Bridge3DScene3D` inherits from `Scene3D` but is optimized specifically for embedded rendering [src/layaAir/laya/bridge/Bridge3DScene3D.ts:21-32](). 
- Delegates object tracking to `Bridge3DSprite` [src/layaAir/laya/bridge/Bridge3DScene3D.ts:25]().
- Excludes heavy subsystems like global physics simulations and volume management [src/layaAir/laya/bridge/Bridge3DScene3D.ts:27]().
- Manages an isolated floating-point light texture buffer when multi-lighting is enabled (`Config3D._multiLighting`) [src/layaAir/laya/bridge/Bridge3DScene3D.ts:126-131]().

### `Bridge3DSprite`
`Bridge3DSprite` inherits from `Sprite` and acts as the 2D proxy node containing a private `BridgeContainerSprite3D` (`_containerSprite3D`) [src/layaAir/laya/bridge/Bridge3DSprite.ts:49-118](). 
- **`pixelsPerUnit`**: Controls the scaling ratio between 3D world units and 2D pixels (default `10`) [src/layaAir/laya/bridge/Bridge3DSprite.ts:51, 169-171]().
- **`IBridgeRenderElement`**: Wraps 3D render commands into 2D render elements (`IRenderElement2D`) so they fit seamlessly into the 2D display list sorting and clip rectangle (`scrollRect`) evaluation [src/layaAir/laya/bridge/Bridge3DSprite.ts:28, 126-137]().

### `Bridge3DCamera`
`Bridge3DCamera` extends `Camera` and computes projection offsets matching 2D coordinate spaces [src/layaAir/laya/bridge/Bridge3DCamera.ts:21](). Its core function, `setSceneOffsetFrom2DMatrix()`, builds a 4x4 matrix combining the 2D global transformation matrix (`a, b, c, d, tx, ty`) with canvas height parameters to translate 2D pixel coordinates into 3D world coordinates [src/layaAir/laya/bridge/Bridge3DCamera.ts:137-163]().

```mermaid
graph TD
    Transform2D["2D Scene Global Transform<br/>src/layaAir/laya/display/Node.ts"] -->|"TRANSFORM_CHANGED"| InternalSync["Bridge3DSceneInternal._updateSceneOffset()<br/>src/layaAir/laya/bridge/Bridge3DSceneInternal.ts"]
    InternalSync -->|"Calls setSceneOffsetFrom2DMatrix()"| Cam["Bridge3DCamera<br/>src/layaAir/laya/bridge/Bridge3DCamera.ts"]
    Cam -->|"Composes viewMatrix"| RenderProc["IBridge3DRenderProcess<br/>src/layaAir/laya/bridge/render/IBridge3DRenderProcess.ts"]
    RenderProc -->|"Executes Forward/Shadow Passes"| GPU["GPU Framebuffer"]
```

Sources:
- `src/layaAir/laya/bridge/Bridge3DData.ts:10-75`
- `src/layaAir/laya/bridge/Bridge3DSceneInternal.ts:16-148`
- `src/layaAir/laya/bridge/Bridge3DScene3D.ts:32-164`
- `src/layaAir/laya/bridge/Bridge3DSprite.ts:49-138`
- `src/layaAir/laya/bridge/Bridge3DCamera.ts:21-207`

---

## 4. Multi-Backend Render Contexts and Optimization

The bridge module detects the active graphics driver and instantiates platform-appropriate render contexts and processes:

| Platform / Backend | Context Class | Render Process Class | Render Element Class |
| :--- | :--- | :--- | :--- |
| **Modern APIs (WebGPU / LayaX)** | `LayaXBridge3DContext` [src/layaAir/laya/bridge/render/LayaXBridge3DContext.ts]() | `LayaXBridge3DRenderProcess` [src/layaAir/laya/bridge/render/LayaXBridge3DRenderProcess.ts]() | `LayaXBridge3DRenderElement` [src/layaAir/laya/bridge/render/LayaXBridge3DRenderElement.ts]() |
| **Native Runtime (Conch GLES)** | `RTBridge3DContext` [src/layaAir/laya/bridge/render/RTBridge3DContext.ts]() | `RTBridge3DRenderProcess` [src/layaAir/laya/bridge/render/RTBridge3DRenderProcess.ts]() | `RTBridge3DRenderElement` [src/layaAir/laya/bridge/render/RTBridge3DRenderElement.ts]() |
| **Standard Web (WebGL / Fallback)**| `Bridge3DContext` [src/layaAir/laya/bridge/render/Bridge3DContext.ts]() | `WebBridge3DRenderProcess` [src/layaAir/laya/bridge/render/WebBridge3DRenderProcess.ts]() | `Bridge3DRenderElement` [src/layaAir/laya/bridge/render/Bridge3DRenderElement.ts]() |

### Initialization Callback (`ModuleDef.ts`)
When importing `laya/bridge`, `ModuleDef.ts` registers classes for serialization and injects the runtime bridge factory into the `Scene` class [src/layaAir/laya/bridge/ModuleDef.ts:11-17]() while enforcing depth buffer allocation (`Config.isDepth = true`) [src/layaAir/laya/bridge/ModuleDef.ts:23]().

Sources:
- `src/layaAir/laya/bridge/ModuleDef.ts:1-27`
- `src/layaAir/laya/bridge/Bridge3DScene3D.ts:133-141`
- `src/layaAir/laya/bridge/Bridge3DCamera.ts:59-67`
- `src/layaAir/laya/bridge/Bridge3DSprite.ts:58-66`

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/ModuleDef.ts
- src/layaAir/laya/d3/ModuleDef.ts
- src/layaAir/laya/d3/loaders/CubemapLoader.ts
- src/layaAir/laya/loaders/ScriptableObjectLoader.ts
- src/layaAir/laya/loaders/TextureLoader.ts
- src/layaAir/laya/net/Loader.ts
- src/layaAir/laya/net/URL.ts
- src/layaAir/laya/resource/AssetDb.ts
- src/layaAir/laya/resource/BaseTexture.ts
- src/layaAir/laya/resource/Resource.ts
- src/layaAir/laya/resource/ScriptableObject.ts
- src/layaAir/laya/resource/Texture.ts
- src/layaAir/laya/resource/Texture2D.ts
- src/layaAir/laya/ui/ModuleDef.ts

</details>



The LayaAir resource management system handles the loading, caching, lifecycle management, and disposal of game assets including textures, models, audio, animations, and prefabs. This system provides a unified interface for loading different resource types while managing memory usage and handling dependencies between assets.

For information about 2D rendering textures specifically, see [Texture Management](#4.1). For 3D scene and material management, see [3D Asset Loaders and glTF](#4.2).

## Core Architecture

The resource management system is built around the `Loader` class and specialized `IResourceLoader` implementations that handle different asset types. The `Loader` acts as a central dispatcher, managing task priority, concurrency, and caching.

**Core Entities and Systems**

| Entity | Role | File Reference |
|:---|:---|:---|
| `Loader` | Main entry point for loading; manages task queues and caching. | [src/layaAir/laya/net/Loader.ts:143-143]() |
| `IResourceLoader` | Interface for specialized loaders (Texture, glTF, Hierarchy). | [src/layaAir/laya/net/Loader.ts:37-40]() |
| `AssetDb` | Manages asset metadata, UUID-to-URL mapping, and sub-asset resolution. | [src/layaAir/laya/resource/AssetDb.ts:6-11]() |
| `URL` | Handles path normalization, base path joining, and versioning. | [src/layaAir/laya/net/URL.ts:16-16]() |
| `Resource` | Base class for all managed assets; handles reference counting and memory tracking. | [src/layaAir/laya/resource/Resource.ts:14-14]() |

### System Relationship Diagram

Title: Resource Management System Architecture
```mermaid
graph TB
    subgraph "Laya.loader (Loader)"
        L["Loader Instance"]
        L_Cache["loadedMap<br/>URL -> Resource"]
        L_Tasks["_loadings<br/>Map<URL, LoadTask>"]
    end
    
    subgraph "Asset Identification"
        ADB["AssetDb.inst"]
        URL_SYS["URL Class"]
    end

    subgraph "Specialized Loaders"
        T2DL["Texture2DLoader"]
        SL["ScriptableObjectLoader"]
        CL["CubemapLoader"]
    end

    subgraph "Resources (Code Entities)"
        R_BASE["Resource (Base)"]
        R_TEX["Texture2D"]
        R_TCUBE["TextureCube"]
        R_SCO["ScriptableObject"]
    end

    L --> ADB
    L --> URL_SYS
    L --> T2DL
    L --> SL
    L --> CL

    T2DL -- "produces" --> R_TEX
    CL -- "produces" --> R_TCUBE
    SL -- "produces" --> R_SCO

    R_TEX -- "inherits" --> R_BASE
    R_TCUBE -- "inherits" --> R_BASE
    R_SCO -- "inherits" --> R_BASE
```
Sources: [src/layaAir/laya/net/Loader.ts:143-184](), [src/layaAir/laya/loaders/TextureLoader.ts:24-54](), [src/layaAir/laya/resource/Resource.ts:14-15](), [src/layaAir/laya/resource/AssetDb.ts:6-12]()

## Loading Pipeline

The resource loading follows a multi-stage pipeline. When loading is initiated, the engine resolves the URL (handling UUIDs via `AssetDb`), identifies the correct `IResourceLoader` based on file extension or provided type, and executes the fetch/parse sequence.

### Execution Flow (Natural Language to Code)

Title: Resource Loading Pipeline Flow
```mermaid
flowchart TD
    Start["Request: Loader.load(url)"]
    
    subgraph "Phase 1: Identification"
        U1["URL.formatURL(url)"]
        U2["AssetDb.UUID_to_URL(uuid)"]
        U3["AssetDb.resolveURL(url)"]
    end

    subgraph "Phase 2: Task Management"
        T1["Check Cache / loadedMap"]
        T2["Create ILoadTask"]
        T3["Instantiate IResourceLoader"]
    end

    subgraph "Phase 3: Processing"
        P1["Loader.fetch(url, type)"]
        P2["IResourceLoader.load(task)"]
        P3["IResourceLoader.postLoad(task, content)"]
    end

    Start --> U1
    U1 --> U2
    U2 --> U3
    U3 --> T1
    T1 -- "Miss" --> T2
    T2 --> T3
    T3 --> P1
    P1 --> P2
    P2 --> P3
    P3 -- "Success" --> Final["Resource Cached & Returned"]
```
Sources: [src/layaAir/laya/net/URL.ts:130-185](), [src/layaAir/laya/resource/AssetDb.ts:83-97](), [src/layaAir/laya/net/Loader.ts:26-35]()

## URL Resolution and Asset Database

The system supports flexible URL resolution. The `AssetDb` allows the engine to refer to assets by a stable UUID (`res://<uuid>`), which is then mapped to a physical path.

- **UUID Resolution**: `AssetDb.inst.UUID_to_URL` converts unique identifiers to project paths [src/layaAir/laya/resource/AssetDb.ts:45-47]().
- **Path Formatting**: `URL.formatURL` joins base paths and handles versioning strings for cache busting [src/layaAir/laya/net/URL.ts:130-185]().
- **Safe Extensions**: Mini-game platforms often require converting engine extensions to standard ones via `URL.initMiniGameExtensionOverrides` using the `safeFileExtConversionMap` [src/layaAir/laya/net/URL.ts:70-77]().

Sources: [src/layaAir/laya/net/URL.ts:47-77](), [src/layaAir/laya/resource/AssetDb.ts:45-97]()

## Resource Lifecycle Management

Resources implement reference counting through the `Resource` base class. This ensures that assets are only kept in memory while they are being used by nodes or components in the scene.

- **Reference Counting**: The engine tracks usage via `_referenceCount`. When it reaches zero, resources become candidates for destruction [src/layaAir/laya/resource/Resource.ts:205-207]().
- **Automatic Cleanup**: `Resource.destroyUnusedResources()` iterates through `_idResourcesMap` and calls `destroy()` on those with zero references that are not locked [src/layaAir/laya/resource/Resource.ts:69-101]().
- **Memory Tracking**: The `Resource` class tracks both `cpuMemory` and `gpuMemory` globally and per-instance via `_setCPUMemory` and `_setGPUMemory` [src/layaAir/laya/resource/Resource.ts:46-63]().
- **Locking**: Critical resources can be "locked" by setting `resource.lock = true`, preventing them from being automatically released [src/layaAir/laya/resource/Resource.ts:117-117](). For example, `Texture2D.whiteTexture` is locked during initialization [src/layaAir/laya/resource/Texture2D.ts:114-114]().

Sources: [src/layaAir/laya/resource/Resource.ts:46-207](), [src/layaAir/laya/resource/Texture2D.ts:114-114]()

## Specialized Loading Systems

### Texture and Image Management
The `Texture2DLoader` handles standard image formats and compressed textures (DDS, KTX, PVR, HDR). It utilizes `AssetDb` metadata to determine if a platform-specific compressed format should be loaded instead of the original source [src/layaAir/laya/loaders/TextureLoader.ts:43-90]().
For details, see [Texture Management](#4.1).

### 3D Assets and Cubemaps
The `CubemapLoader` processes cubemap textures and KTX container files, setting up filtering and mipmapping parameters [src/layaAir/laya/d3/loaders/CubemapLoader.ts:47-86]().
For details, see [3D Asset Loaders and glTF](#4.2).

### Scriptable Objects and Serialization
Scriptable objects and configuration assets are processed via `ScriptableObjectLoader`, which handles dependency collection and JSON deserialization [src/layaAir/laya/loaders/ScriptableObjectLoader.ts:10-60]().

Sources: [src/layaAir/laya/loaders/TextureLoader.ts:43-90](), [src/layaAir/laya/d3/loaders/CubemapLoader.ts:47-86](), [src/layaAir/laya/loaders/ScriptableObjectLoader.ts:10-60]()

---

# Page: Texture Management

# Texture Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/utils-file-extension.test.cjs
- src/layaAir/laya/ModuleDef.ts
- src/layaAir/laya/components/FrameAnimation.ts
- src/layaAir/laya/d3/ModuleDef.ts
- src/layaAir/laya/d3/loaders/CubemapLoader.ts
- src/layaAir/laya/d3/utils/Utils3D.ts
- src/layaAir/laya/display/Animation.ts
- src/layaAir/laya/display/Scene2DSpecial/RenderCMD2D/Blit2DCMD.ts
- src/layaAir/laya/large/AutoTextureConfig.ts
- src/layaAir/laya/large/DynamicAtlasManager.ts
- src/layaAir/laya/large/ITextureProcessor.ts
- src/layaAir/laya/large/LargeTex.ts
- src/layaAir/laya/large/LargeTexManager.ts
- src/layaAir/laya/large/LargeTexProcessor.ts
- src/layaAir/laya/large/shader/TexMerge.fs
- src/layaAir/laya/large/shader/TexMerge.vs
- src/layaAir/laya/large/shader/TextureMergeShaderInit.ts
- src/layaAir/laya/loaders/AtlasLoader.ts
- src/layaAir/laya/loaders/ScriptableObjectLoader.ts
- src/layaAir/laya/loaders/TextureLoader.ts
- src/layaAir/laya/net/AtlasInfoManager.ts
- src/layaAir/laya/net/Loader.ts
- src/layaAir/laya/net/URL.ts
- src/layaAir/laya/resource/AssetDb.ts
- src/layaAir/laya/resource/AtlasResource.ts
- src/layaAir/laya/resource/BaseTexture.ts
- src/layaAir/laya/resource/HTMLCanvas.ts
- src/layaAir/laya/resource/PrefabImpl.ts
- src/layaAir/laya/resource/RenderTexture2D.ts
- src/layaAir/laya/resource/Resource.ts
- src/layaAir/laya/resource/ScriptableObject.ts
- src/layaAir/laya/resource/TextResource.ts
- src/layaAir/laya/resource/Texture.ts
- src/layaAir/laya/resource/Texture2D.ts
- src/layaAir/laya/ui/ModuleDef.ts
- src/layaAir/laya/ui2/GMovieClip.ts
- src/layaAir/laya/utils/ColorUtils.ts
- src/layaAir/laya/utils/Utils.ts
- src/layaAir/laya/webgl/canvas/DrawStyle.ts
- src/samples/2d/Sprite_LargeTexManager_Simple.ts

</details>



This document describes the texture management system in LayaAir, covering texture loading, format support, resource lifecycle, and pooling strategies. For information about the broader resource loading system, see [Resource Management](#4). For 2D rendering texture usage, see [Sprite, Stage, and Graphics Pipeline](#5.1). For 3D material texture usage, see [3D Rendering Pipeline and Materials](#6.2).

## Texture Class Hierarchy

The texture system uses an inheritance hierarchy rooted at `BaseTexture`, with specialized subclasses for managing 2D textures, render targets, and atlases.

```mermaid
graph TB
    Resource["Resource<br/>(reference counting, lifecycle)<br/>src/layaAir/laya/resource/Resource.ts"]
    BaseTexture["BaseTexture<br/>_texture: InternalTexture<br/>_width, _height, _format<br/>src/layaAir/laya/resource/BaseTexture.ts"]
    Texture2D["Texture2D<br/>setImageData(), setPixelsData()<br/>_parseDDS(), _parseKTX()<br/>src/layaAir/laya/resource/Texture2D.ts"]
    RenderTexture2D["RenderTexture2D<br/>createFromPool(), recoverToPool()<br/>cleanupExpired()<br/>src/layaAir/laya/resource/RenderTexture2D.ts"]
    Texture["Texture<br/>(Wraps Texture2D for 2D rendering)<br/>uv, uvrect, bitmap, _atlas<br/>src/layaAir/laya/resource/Texture.ts"]
    
    Resource --> BaseTexture
    Resource --> Texture
    BaseTexture --> Texture2D
    BaseTexture --> RenderTexture2D
    Texture2D -.referenced by.-> Texture
```

Sources: [src/layaAir/laya/resource/BaseTexture.ts:17-111](), [src/layaAir/laya/resource/Texture2D.ts:62-93](), [src/layaAir/laya/resource/RenderTexture2D.ts:15-48](), [src/layaAir/laya/resource/Texture.ts:17-101](), [src/layaAir/laya/resource/Resource.ts:14-140]()

### BaseTexture Properties

`BaseTexture` provides the common interface for all textures, wrapping the low-level `InternalTexture` driver object.

| Property | Type | Description |
|----------|------|-------------|
| `_texture` | `InternalTexture` | Driver-level texture resource [src/layaAir/laya/resource/BaseTexture.ts:21]() |
| `width`, `height` | `number` | Texture dimensions [src/layaAir/laya/resource/BaseTexture.ts:34-52]() |
| `format` | `TextureFormat` | Pixel format (R8G8B8A8, DXT5, etc.) [src/layaAir/laya/resource/BaseTexture.ts:69]() |
| `filterMode` | `FilterMode` | Sampling filter (Point, Bilinear, Trilinear) [src/layaAir/laya/resource/BaseTexture.ts:104]() |
| `wrapModeU`, `wrapModeV`, `wrapModeW` | `WrapMode` | Texture addressing mode (Repeat, Clamp, Mirror) [src/layaAir/laya/resource/BaseTexture.ts:115-142]() |
| `anisoLevel` | `number` | Anisotropic filtering level [src/layaAir/laya/resource/BaseTexture.ts:93]() |
| `mipmap` | `boolean` | Whether mipmaps are generated [src/layaAir/laya/resource/BaseTexture.ts:77]() |
| `gammaCorrection` | `number` | Gamma correction value (1.0 = linear) [src/layaAir/laya/resource/BaseTexture.ts:160]() |
| `hdrEncodeFormat`| `HDREncodeFormat`| HDR encoding (RGBE, etc.) [src/layaAir/laya/resource/BaseTexture.ts:26]() |

Sources: [src/layaAir/laya/resource/BaseTexture.ts:21-187]()

## Texture Loading and Atlas Management

The texture loading system handles standalone images, compressed textures (DDS, KTX, HDR), and texture atlases via `Texture2DLoader` and related loaders.

```mermaid
graph TB
    Loader["Loader / Texture2DLoader<br/>src/layaAir/laya/loaders/TextureLoader.ts"]
    Fetch["task.loader.fetch()<br/>src/layaAir/laya/net/Loader.ts"]
    ParseDDS["Texture2D._parseDDS()<br/>src/layaAir/laya/resource/Texture2D.ts"]
    ParseKTX["Texture2D._parseKTX()<br/>src/layaAir/laya/resource/Texture2D.ts"]
    CreateTex["Texture.create()<br/>src/layaAir/laya/resource/Texture.ts"]
    
    Loader --> Fetch
    Fetch --> ParseDDS
    Fetch --> ParseKTX
    Loader --> CreateTex
```

Sources: [src/layaAir/laya/net/Loader.ts:1-184](), [src/layaAir/laya/loaders/TextureLoader.ts:24-150](), [src/layaAir/laya/resource/Texture2D.ts:148-274](), [src/layaAir/laya/resource/Texture.ts:145-185]()

### Atlas Loading Pipeline

When an `.atlas` file is loaded:
1. The loader fetches the JSON frame configuration and associated image assets [src/layaAir/laya/net/Loader.ts:183]().
2. Sub-textures are instantiated using `Texture.create()` which computes UV coordinates and source dimensions [src/layaAir/laya/resource/Texture.ts:145-185]().
3. Loaded resources are managed via asset paths and extension mapping in `URL` [src/layaAir/laya/net/URL.ts:47-77]().

### Texture Formats and HDR

LayaAir supports standard and compressed formats through `TextureFormat` and helper parsers:
- **DDS and KTX:** Parsed directly from `ArrayBuffer` inputs via `Texture2D._parseDDS()` and `Texture2D._parseKTX()` [src/layaAir/laya/loaders/TextureLoader.ts:128-150]().
- **Default Fallback Textures:** Static textures like `Texture2D.whiteTexture`, `Texture2D.blackTexture`, `Texture2D.grayTexture`, and `Texture2D.normalTexture` are initialized at startup and locked from automatic garbage collection [src/layaAir/laya/resource/Texture2D.ts:73-144]().

Sources: [src/layaAir/laya/loaders/TextureLoader.ts:24-150](), [src/layaAir/laya/resource/Texture2D.ts:62-145](), [src/layaAir/laya/net/URL.ts:43-77]()

## RenderTexture Pooling

`RenderTexture2D` implements an object pooling mechanism to reduce allocation overhead for temporary render targets.

```mermaid
graph TB
    Pool["RenderTexture2D._pool<br/>src/layaAir/laya/resource/RenderTexture2D.ts"]
    Create["RenderTexture2D.createFromPool()<br/>src/layaAir/laya/resource/RenderTexture2D.ts"]
    Recover["RenderTexture2D.recoverToPool()<br/>src/layaAir/laya/resource/RenderTexture2D.ts"]
    Cleanup["RenderTexture2D.cleanupExpired()<br/>src/layaAir/laya/resource/RenderTexture2D.ts"]

    Create -->|Match found| Pool
    Create -->|Miss| NewRT["new RenderTexture2D()"]
    Recover --> Pool
    Cleanup --> Pool
```

Sources: [src/layaAir/laya/resource/RenderTexture2D.ts:28-171]()

### Pooling Strategies

- **Match Criteria:** Textures are reused when dimensions (`width`, `height`), color/depth formats, and multi-sampling settings (`multiSampler`) match [src/layaAir/laya/resource/RenderTexture2D.ts:84]().
- **Memory Limits:** Controlled by `maxPoolMemory` (default 128MB), which triggers cleanup when exceeded [src/layaAir/laya/resource/RenderTexture2D.ts:48-178]().
- **Expiration:** `cleanupTimeout` (default 30,000ms) and `cleanupFrameInterval` (default 360 frames) govern periodic purging of stale render textures [src/layaAir/laya/resource/RenderTexture2D.ts:36-42]().

Sources: [src/layaAir/laya/resource/RenderTexture2D.ts:15-183]()

## Resource Lifecycle and Reference Counting

All texture types inherit from `Resource`, leveraging reference counting and automated memory management.

| Method / Property | Role | Implementation Detail |
|-------------------|------|-----------------------|
| `_addReference()` | Increment reference count | Tracks resource usage in materials or atlases [src/layaAir/laya/resource/Resource.ts:281]() |
| `_removeReference()` | Decrement reference count | Frees or flags the resource when count drops to 0 [src/layaAir/laya/resource/Resource.ts:297-301]() |
| `destroyUnusedResources()` | Global GC pass | Iterates `Resource._idResourcesMap` to purge unreferenced items with `lock === false` [src/layaAir/laya/resource/Resource.ts:69-92]() |
| `lock` | Protection flag | Prevents automatic collection when set to `true` [src/layaAir/laya/resource/Resource.ts:117]() |

Sources: [src/layaAir/laya/resource/Resource.ts:14-140]()

## Integration with Rendering

Textures bridge CPU data sources with GPU rendering contexts through driver abstractions.

- **2D Rendering:** `Texture` wraps `Texture2D` or `BaseTexture` objects, providing UV subsets for sprites and UI elements [src/layaAir/laya/resource/Texture.ts:48-114]().
- **3D Rendering:** Materials consume `BaseTexture` subclasses directly (such as `Texture2D` or `TextureCube`) for shaders and lighting calculations [src/layaAir/laya/d3/ModuleDef.ts:93-114]().
- **Pixel Data Upload:** `Texture2D.setPixelsData()` and related methods interface with `LayaGL` texture contexts to upload raw byte arrays to the GPU [src/layaAir/laya/resource/Texture2D.ts:105-139]().

Sources: [src/layaAir/laya/resource/Texture.ts:46-114](), [src/layaAir/laya/resource/Texture2D.ts:98-145](), [src/layaAir/laya/d3/ModuleDef.ts:93-114]()

---

# Page: 3D Asset Loaders and glTF

# 3D Asset Loaders and glTF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/Decorators.ts
- src/layaAir/laya/d3/core/render/SubMeshRenderElement.ts
- src/layaAir/laya/d3/graphics/VertexBuffer3D.ts
- src/layaAir/laya/d3/loaders/LoadModelV04.ts
- src/layaAir/laya/d3/loaders/LoadModelV05.ts
- src/layaAir/laya/d3/loaders/MeshReader.ts
- src/layaAir/laya/d3/resource/models/Mesh.ts
- src/layaAir/laya/d3/resource/models/PrimitiveMesh.ts
- src/layaAir/laya/d3/resource/models/SkyBox.ts
- src/layaAir/laya/d3/resource/models/SkyDome.ts
- src/layaAir/laya/d3/resource/models/SubMesh.ts
- src/layaAir/laya/gltf/extensions/KHR_materials_transmission.ts
- src/layaAir/laya/gltf/extensions/KHR_materials_volume.ts
- src/layaAir/laya/gltf/glTFLoader.ts
- src/layaAir/laya/gltf/glTFResource.ts
- src/layaAir/laya/gltf/shader/glTFMetallicRoughness.glsl
- src/layaAir/laya/gltf/shader/glTFPBR.fs
- src/layaAir/laya/gltf/shader/glTFShader.ts
- src/layaAir/laya/loaders/HierarchyLoader.ts
- src/layaAir/laya/loaders/HierarchyParser.ts
- src/layaAir/laya/loaders/MaterialLoader.ts
- src/layaAir/laya/loaders/ObjDecoder.ts
- src/layaAir/laya/loaders/SerializeUtil.ts
- src/layaAir/laya/resource/HierarchyResource.ts
- src/samples/3d/LayaAir3D_Lighting/MultiLight.ts
- src/samples/3d/common/Tool.ts

</details>



This page documents the 3D asset loading pipeline in LayaAir, focusing on the glTF 2.0 implementation, the hierarchy parsing system for scenes and prefabs, specialized 3D resource loaders, and the prefab override system.

## 1. glTF 2.0 Loading Pipeline

LayaAir provides a comprehensive glTF 2.0 loader that supports both standard `.gltf` (JSON) and `.glb` (Binary) formats. The system is built around `glTFResource`, which extends `Prefab` to integrate glTF assets into the engine's hierarchy system [src/layaAir/laya/gltf/glTFResource.ts:54]().

### Architecture and Data Flow

The loading process is managed by `glTFLoader` and `glbLoader`, which are registered to the global `Loader` system [src/layaAir/laya/gltf/glTFLoader.ts:26-37]().

#### glTF Loading Sequence
1.  **Fetch**: The `Loader` fetches the JSON or binary data [src/layaAir/laya/gltf/glTFLoader.ts:19-30]().
2.  **Parse**: `glTFResource._parse` (for JSON) or `_parseglb` (for binary) is called to process the glTF structure [src/layaAir/laya/gltf/glTFLoader.ts:21-32]().
3.  **Binary Buffers**: `loadBinary` resolves all buffer URIs (Base64 or external files) into `ArrayBuffer` objects [src/layaAir/laya/gltf/glTFResource.ts:102-124]().
4.  **Resources**: Textures, Materials, and Meshes are created and cached within the `glTFResource` instance [src/layaAir/laya/gltf/glTFResource.ts:68-71]().
5.  **Hierarchy**: The glTF node tree is converted into a `Sprite3D` hierarchy during the parsing phase [src/layaAir/laya/gltf/glTFResource.ts:77-78]().

### glTF System Entity Mapping
The following diagram bridges the glTF specification concepts to LayaAir code entities.

**glTF to LayaAir Mapping**
```mermaid
graph TD
    subgraph "glTF 2.0 Specification"
        G_JSON["glTF JSON Structure"]
        G_Buff["Buffer / BufferView"]
        G_Mesh["Mesh / Primitive"]
        G_Mat["Material (PBR)"]
        G_Tex["Texture / Image / Sampler"]
    end

    subgraph "LayaAir Code Entities"
        L_Res["glTFResource"]
        L_Loader["glTFLoader / glbLoader"]
        L_Mesh["Mesh (D3)"]
        L_Mat["glTFShader / Material"]
        L_Tex2D["Texture2D"]
    end

    L_Loader -- "fetches and instantiates" --> L_Res
    G_JSON -- "parsed by" --> L_Res
    G_Buff -- "stored in" --> L_Res
    G_Mesh -- "converted to" --> L_Mesh
    G_Mat -- "maps to" --> L_Mat
    G_Tex -- "converted to" --> L_Tex2D
```
Sources: [src/layaAir/laya/gltf/glTFResource.ts:54-94](), [src/layaAir/laya/gltf/glTFLoader.ts:17-37]()

### glTF Extensions
LayaAir supports several KHR extensions for advanced PBR materials, registered via `glTFResource.registerExtension` [src/layaAir/laya/gltf/glTFResource.ts:58-60](). Supported extensions include:
*   **Materials**: `KHR_materials_unlit`, `KHR_materials_transmission`, `KHR_materials_volume`, `KHR_materials_clearcoat`, and `KHR_materials_anisotropy` [src/layaAir/laya/gltf/glTFLoader.ts:5-15]().
*   **Transform**: `KHR_texture_transform` for UV offset/scale/rotation [src/layaAir/laya/gltf/glTFLoader.ts:5]().

Sources: [src/layaAir/laya/gltf/glTFResource.ts:54-124](), [src/layaAir/laya/gltf/glTFLoader.ts:1-37]()

---

## 2. Hierarchy and Prefab System

The `HierarchyParser` is the core engine for deserializing complex node trees from `.ls` (Scene), `.lh` (Hierarchy), and `.prefab` files [src/layaAir/laya/loaders/HierarchyParser.ts:18-19]().

### Prefab Implementation
`PrefabImpl` handles the instantiation of these resources. It uses `HierarchyParser.parse` to turn JSON data into live `Node` and `Component` instances [src/layaAir/laya/loaders/HierarchyLoader.ts:52-57]().

### Prefab Override System
LayaAir supports a robust "Override" system, allowing nested prefabs to modify properties of their internal nodes without breaking the link to the original resource.

1.  **Override Identification**: Nodes in a prefab instance can be identified as overrides via `_$override` (for property changes) or `_$parent` (for adding new children) [src/layaAir/laya/loaders/HierarchyParser.ts:64-156]().
2.  **Baking**: `SerializeUtil.bakeOverrideData` processes nested overrides into a flat map for efficient lookup during instantiation [src/layaAir/laya/loaders/SerializeUtil.ts:36-60]().
3.  **Application**: `SerializeUtil.applyOverrideData` merges override values into the base prefab data before node creation [src/layaAir/laya/loaders/SerializeUtil.ts:63-136]().

**Hierarchy Parsing Flow**
```mermaid
sequenceDiagram
    participant L as Loader
    participant HL as HierarchyLoader
    participant PI as PrefabImpl
    participant HP as HierarchyParser
    participant SU as SerializeUtil

    L->>HL: load("scene.ls")
    HL->>L: fetch JSON
    HL->>PI: new PrefabImpl(data)
    Note over PI: Resource Links Collected
    PI->>L: load Dependencies (Textures, Meshes)
    PI->>HP: create()
    HP->>SU: bakeOverrideData()
    HP->>HP: createNode() recursive
    HP->>SU: applyOverrideData()
    HP-->>PI: return Root Node
```
Sources: [src/layaAir/laya/loaders/HierarchyLoader.ts:9-57](), [src/layaAir/laya/loaders/HierarchyParser.ts:19-141](), [src/layaAir/laya/loaders/SerializeUtil.ts:63-136]()

---

## 3. 3D-Specific Resource Loaders

Beyond glTF, LayaAir uses specialized loaders for individual 3D assets.

### Mesh and Geometry
*   **Mesh**: The `Mesh` class manages vertex and index buffers. It supports multiple submeshes and skinning cache structures via `skinnedMatrixCache` [src/layaAir/laya/d3/resource/models/Mesh.ts:47-105]().
*   **SubMesh**: Represents a portion of a mesh rendered with a single material, managing index ranges and index buffers through `SubMesh` [src/layaAir/laya/d3/resource/models/SubMesh.ts:19-45]().
*   **LoadModelV05**: Parses custom binary model files (`.lm`) containing vertex declarations, blocks, and string tables [src/layaAir/laya/d3/loaders/LoadModelV05.ts:23-67]().

### Loader Type Registration
Loaders are registered to the central `Loader` class using file extensions or explicit types:

| Resource Type | Loader Class | Extensions |
| :--- | :--- | :--- |
| `HIERARCHY` | `HierarchyLoader` | `.lh`, `.ls`, `.scene`, `.prefab` [src/layaAir/laya/loaders/HierarchyLoader.ts:61]() |
| `GLTF` | `glTFLoader` | `.gltf` [src/layaAir/laya/gltf/glTFLoader.ts:26]() |
| `GLB` | `glbLoader` | `.glb` [src/layaAir/laya/gltf/glTFLoader.ts:37]() |
| `MESH` | `MeshLoader` | `.lm` |
| `MATERIAL` | `MaterialLoader` | `.lmat` |
| `ANIMATIONCLIP` | `AnimationClipLoader` | `.lani` |
| `TEXTURECUBE` | `CubemapLoader` | `.ltc` |

Sources: [src/layaAir/laya/d3/resource/models/Mesh.ts:47-105](), [src/layaAir/laya/d3/resource/models/SubMesh.ts:19-45](), [src/layaAir/laya/d3/loaders/LoadModelV05.ts:23-67](), [src/layaAir/laya/loaders/HierarchyLoader.ts:61]()

---

## 4. Internal Implementation Details

### Serialization Utilities
*   **ObjDecoder**: Deserializes JSON objects into class instances [src/layaAir/laya/loaders/SerializeUtil.ts:28-29]().
*   **Typed Arrays**: Maps string identifiers (e.g., "Float32Array") to actual constructor functions for binary data parsing [src/layaAir/laya/loaders/SerializeUtil.ts:4-13]().

### Resource Entity Diagram
This diagram shows how different 3D loaders interact with the core `Loader` and resource classes.

**3D Resource Entity Relationship**
```mermaid
graph LR
    subgraph "Loader Subsystem"
        Loader["Loader"]
        H_Loader["HierarchyLoader"]
        G_Loader["glTFLoader"]
    end

    subgraph "Resource Classes"
        Prefab["Prefab / PrefabImpl"]
        Mesh["Mesh"]
        Tex2D["Texture2D"]
        Mat["Material"]
    end

    Loader -- "delegates to" --> H_Loader
    Loader -- "delegates to" --> G_Loader

    H_Loader -- "produces" --> Prefab
    G_Loader -- "produces" --> Prefab
    
    Prefab -- "depends on" --> Mesh
    Prefab -- "depends on" --> Mat
    Mat -- "uses" --> Tex2D
```
Sources: [src/layaAir/laya/loaders/HierarchyLoader.ts:7-59](), [src/layaAir/laya/gltf/glTFLoader.ts:17-37]()

Sources: [src/layaAir/laya/loaders/SerializeUtil.ts:4-34](), [src/layaAir/laya/loaders/HierarchyLoader.ts:7-59]()

---

# Page: 2D Rendering System

# 2D Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRender2DDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/Web2DGraphic2DBuffer.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/Web2DGraphic2DBufferDataView.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsBatch.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts
- src/layaAir/laya/display/Graphics.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRunner.ts
- src/layaAir/laya/display/Sprite.ts
- src/layaAir/laya/display/Stage.ts
- src/layaAir/laya/webgl/submit/SubmitBase.ts

</details>



The 2D Rendering System handles all 2D graphics rendering in LayaAir, including sprites, textures, text, and vector graphics. The system is built on a hierarchical display list with `Stage` as the root, `Sprite` nodes for display objects, and `Graphics` objects for drawing commands. Rendering is orchestrated through `WebRender2DPass` instances that perform culling, sorting, and batching to optimize draw call submission.

The rendering pipeline consists of three main phases:
1. **Display List Management** - `Stage` and `Sprite` hierarchy with transform propagation. [src/layaAir/laya/display/Sprite.ts:51-175]()
2. **Command Recording** - `Graphics` API stores drawing operations as command objects. [src/layaAir/laya/display/Graphics.ts:48-88]()
3. **Render Pass Execution** - `WebRender2DPass` processes render structures and submits GPU draw calls. [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-144]()

## Core Architecture

The 2D rendering system consists of three interconnected subsystems:

### Display List Hierarchy

The display list is a tree structure with `Stage` as the root and `Sprite` nodes as children. Each `Sprite` maintains transform properties (`_x`, `_y`, `_scaleX`, `_scaleY`, `_rotation`) and can contain a `Graphics` object for drawing operations.

Title: Display List to Code Entity Mapping
```mermaid
graph TD
    Stage["Stage (laya/display/Stage.ts)<br/>• passManager: Render2DProcessor<br/>• render(timestamp)"]
    Scene["Scene (laya/display/Scene.ts)<br/>• Container for sprites"]
    Sprite1["Sprite (laya/display/Sprite.ts)<br/>• _struct: IRenderStruct2D<br/>• _graphics: Graphics<br/>• _children: Sprite[]"]
    Sprite2["Sprite (laya/display/Sprite.ts)<br/>• _transform: Matrix<br/>• _globalTrans: SpriteGlobalTransform"]
    Graphics["Graphics (laya/display/Graphics.ts)<br/>• _cmds: IGraphicsCmd[]<br/>• _material: Material"]
    
    Stage --> Scene
    Scene --> Sprite1
    Scene --> Sprite2
    Sprite1 --> Graphics
    Sprite1 --> Sprite2
```
Sources: [src/layaAir/laya/display/Stage.ts:55-55](), [src/layaAir/laya/display/Sprite.ts:58-196](), [src/layaAir/laya/display/Graphics.ts:59-90]()

### Render Pass Pipeline

`Render2DProcessor` manages `WebRender2DPass` instances that orchestrate the rendering of 2D content. Each pass has a `root` struct and processes the display list to generate render elements.

Title: Render Pass Pipeline Entities
```mermaid
graph TB
    subgraph "Pass_Management"
        Render2DProcessor["Render2DProcessor (laya/display/Render2DProcessor.ts)"]
    end
    
    subgraph "Render_Pass"
        WebRender2DPass["WebRender2DPass (WebModuleData/2D/WebRender2DPass.ts)<br/>• root: WebRenderStruct2D<br/>• cullAndSort(context, struct)<br/>• batch()"]
        SortedStructs["SortedStructs (WebModuleData/2D/WebRender2DPass.ts)<br/>• lists: Map&lt;number, ReusableStructList&gt;"]
    end
    
    subgraph "Render_Structures"
        WebRenderStruct2D["WebRenderStruct2D (WebModuleData/2D/WebRenderStruct2D.ts)<br/>• renderMatrix: Matrix<br/>• children: WebRenderStruct2D[]<br/>• transSlot: number"]
        IRenderElement2D["IRenderElement2D (DriverDesign/2DRenderPass/IRenderElement2D.ts)<br/>• geometry: IRenderGeometryElement"]
    end
    
    Render2DProcessor --> WebRender2DPass
    WebRender2DPass --> SortedStructs
    SortedStructs --> WebRenderStruct2D
    WebRenderStruct2D --> IRenderElement2D
```
Sources: [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-175](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:70-114]()

## Graphics Command System

The `Graphics` class records drawing operations as command objects stored in `_cmds: IGraphicsCmd[]`. These commands are executed by `GraphicsRunner` during rendering to generate mesh data.

### Command Recording and Storage

Each drawing method creates a command object and adds it to the command array via `addCmd()`:

| Method | Command Class | Purpose |
|--------|--------------|---------|
| `drawImage` | `DrawImageCmd` | Single texture rendering |
| `drawTexture` | `DrawTextureCmd` | Advanced texture with transforms |
| `fillText` | `FillTextCmd` | Text rendering |
| `drawTriangles` | `DrawTrianglesCmd` | Custom geometry |
| `clipRect` | `ClipRectCmd` | Clipping region |

Sources: [src/layaAir/laya/display/Graphics.ts:4-26](), [src/layaAir/laya/display/Graphics.ts:88-88](), [src/layaAir/laya/display/Graphics.ts:151-165]()

### Command Execution Pipeline

`GraphicsRunner` interprets commands and generates `SubmitBase` objects, which are collected and converted to render elements via `GraphicsRenderer`.

Sources: [src/layaAir/laya/display/Scene2DSpecial/GraphicsRunner.ts:45-110](), [src/layaAir/laya/webgl/submit/SubmitBase.ts:17-46]()

## Sprite and Transform System

The `Sprite` class is the fundamental display object, maintaining transform properties, child hierarchy, and render state. Each sprite has an associated `IRenderStruct2D` that manages rendering data.

### Transform Properties and Matrix Calculation

`Sprite` stores transform components that are combined into a `Matrix` when needed. `SpriteGlobalTransform` handles the world-space matrix propagation by traversing the parent chain.

Sources: [src/layaAir/laya/display/Sprite.ts:62-128](), [src/layaAir/laya/display/Sprite.ts:178-183](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:152-178]()

### Stage Rendering and Pass Management

`Stage` extends `Sprite` and serves as the root node. It coordinates frame rendering and handles resolution adaptation through various scale modes (e.g., `SCALE_SHOWALL`, `SCALE_FIXED_WIDTH`).

Sources: [src/layaAir/laya/display/Stage.ts:55-91](), [src/layaAir/laya/display/Stage.ts:16-34]()

## Render Pass and Culling System

`WebRender2DPass` orchestrates the rendering pipeline by culling invisible objects, sorting by Z-index, and submitting render elements for GPU execution.

### Culling and Sorting Flow

The pass processes `WebRenderStruct2D` objects by Z-index and applies culling rules based on alpha, render layer masks, and rectangle intersection tests.

1. **Alpha Check**: `globalAlpha < 0.01` objects are skipped. [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:203-209]()
2. **Layer Mask**: `(struct.renderLayer & globalRenderData.renderLayerMask) === 0` objects are culled. [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:211-215]()
3. **Rectangle Culling**: If `inheritedEnableCulling` is true, intersection with `globalRenderData.cullRect` is tested. [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:217-220]()

Sources: [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:203-230](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:95-107]()

## Subsystems

For detailed information on specific 2D rendering subsystems, see the following child pages:

- **[Sprite, Stage, and Graphics Pipeline](#5.1)**: Details on display object hierarchy, graphics commands, `WebRenderStruct2D`, and the 2D shader system (`Sprite2DVertex.glsl`, `Sprite2DFrag.glsl`).
- **[Text Rendering](#5.2)**: Documenting the high-level `Text` object and low-level `TextRender` atlas management and font caching.
- **[UI Components](#5.3)**: Documentation for the `laya/ui` library and the newer `ui2` system (`GWidget`, `GButton`, `GList`).
- **[Filters, Post-Processing 2D, and Visual Effects](#5.4)**: Explaining `GlowFilter`, `BlurFilter`, `PostProcess2D`, and 2D lighting (`Light2DManager`).
- **[TileMap System](#5.5)**: Chunk-based rendering for large tile-based worlds using `TileMapLayer` and `TileSet`.

## Mesh2D and BaseRenderNode2D
The engine provides a `BaseRenderNode2D` component to allow custom 2D rendering logic. `Mesh2DRender` is a specialized implementation that renders `Mesh2D` geometry with materials, supporting features like `tilingOffset` and `normalTexture` for 2D lighting.

Sources: [src/layaAir/laya/NodeRender2D/BaseRenderNode2D.ts:26-112]()

---

# Page: Sprite, Stage, and Graphics Pipeline

# Sprite, Stage, and Graphics Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/NodeRender2D/BaseRenderNode2D.ts
- src/layaAir/laya/RenderDriver/NoRenderDriver/2DRenderPass/NoRenderGraphicsOp2DFactory.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRender2DDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTGraphicsOp2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/Web2DGraphic2DBuffer.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/Web2DGraphic2DBufferDataView.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsBatch.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsOp2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebSingleQuadPrimitiveData.ts
- src/layaAir/laya/display/Graphics.ts
- src/layaAir/laya/display/IGraphics.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRenderPipeline/GraphicsCommandStreamMode.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRenderPipeline/GraphicsCompileContext.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRenderPipeline/GraphicsPipelineHelpers.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRenderPipeline/GraphicsPipelineTypes.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRenderPipeline/GraphicsRenderer.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRenderPipeline/GraphicsSingleQuadMode.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRunner.ts
- src/layaAir/laya/display/Scene2DSpecial/Mesh2DRender.ts
- src/layaAir/laya/display/Sprite.ts
- src/layaAir/laya/display/SpriteConst.ts
- src/layaAir/laya/display/SpriteGlobaTransform.ts
- src/layaAir/laya/display/Stage.ts
- src/layaAir/laya/display/cmd/Draw9GridTextureCmd.ts
- src/layaAir/laya/display/cmd/DrawCircleCmd.ts
- src/layaAir/laya/display/cmd/DrawCurvesCmd.ts
- src/layaAir/laya/display/cmd/DrawEllipseCmd.ts
- src/layaAir/laya/display/cmd/DrawImageCmd.ts
- src/layaAir/laya/display/cmd/DrawLineCmd.ts
- src/layaAir/laya/display/cmd/DrawLinesCmd.ts
- src/layaAir/laya/display/cmd/DrawPieCmd.ts
- src/layaAir/laya/display/cmd/DrawPolyCmd.ts
- src/layaAir/laya/display/cmd/DrawRectCmd.ts
- src/layaAir/laya/display/cmd/DrawRoundRectCmd.ts
- src/layaAir/laya/display/cmd/DrawTextureCmd.ts
- src/layaAir/laya/display/cmd/DrawTexturesCmd.ts
- src/layaAir/laya/display/cmd/DrawTrianglesCmd.ts
- src/layaAir/laya/display/cmd/FillTextureCmd.ts
- src/layaAir/laya/webgl/canvas/BlendMode.ts
- src/layaAir/laya/webgl/shader/d2/NewShader/Sprite2DFrag.glsl
- src/layaAir/laya/webgl/shader/d2/NewShader/Sprite2DVertex.glsl
- src/layaAir/laya/webgl/shader/d2/ShaderDefines2D.ts
- src/layaAir/laya/webgl/shader/d2/files/baseRender2D.fs
- src/layaAir/laya/webgl/shader/d2/files/texture.ps.glsl
- src/layaAir/laya/webgl/shader/d2/files/texture.vs.glsl
- src/layaAir/laya/webgl/submit/SubmitBase.ts

</details>



## Purpose and Scope

This document details the 2D rendering pipeline in LayaAir, covering the display object hierarchy, graphics command system, render state management, and draw call optimization. It explains how `Sprite` objects are organized, how drawing commands are recorded and executed, how rendering state is propagated through the hierarchy, and how the engine batches draw calls for optimal performance.

---

## Display Object Hierarchy

The 2D rendering system is built on a hierarchical tree of display objects rooted at the `Stage`.

### Stage as Root Container

`Stage` is the singleton root node accessed via `Laya.stage`. It serves as the entry point for all 2D rendering and manages the canvas lifecycle.

```mermaid
graph TB
    Stage["Stage"] --> Scene1["Scene"]
    Stage --> Scene2["Scene"]
    Scene1 --> Sprite1["Sprite"]
    Scene1 --> Sprite2["Sprite"]
    Sprite1 --> Sprite3["Sprite"]
    Sprite1 --> Children["Child Sprites..."]
    
    Stage -.-> PassManager["Render2DProcessor"]
    PassManager -.-> BasePass["WebRender2DPass"]
```
*Diagram 1: Stage hierarchy linking to Scene, Sprite instances, and the render pass processor.*

**Key Stage responsibilities:**
- **Adaptation Modes**: Provides multiple scaling strategies such as `SCALE_NOSCALE`, `SCALE_SHOWALL`, and `SCALE_FIXED_WIDTH` to handle different screen resolutions [src/layaAir/laya/display/Stage.ts:56-80]().
- **Canvas Alignment**: Manages horizontal and vertical alignment of the canvas within the browser or screen [src/layaAir/laya/display/Stage.ts:98-110]().
- **Render Loop**: Orchestrates the 2D rendering process via the `Render2DProcessor` [src/layaAir/laya/display/Stage.ts:23]().
- **Integration**: Works with `InputManager` for event hit-testing and `ComponentDriver` for lifecycle updates [src/layaAir/laya/display/Stage.ts:7-14]().

**Sources:** [src/layaAir/laya/display/Stage.ts:51-110](), [src/layaAir/laya/display/Stage.ts:23]()

### Sprite Display Object

`Sprite` is the fundamental display object class. It functions as both a container and a visual element.

```mermaid
graph TB
    subgraph "Sprite"
        Transform["Transform properties<br/>_x, _y, _rotation, _scaleX, _scaleY, _pivotX, _pivotY"]
        Visual["Visual properties<br/>_alpha, _visible, _blendMode"]
        Hierarchy["Hierarchy<br/>_parent, _children, _zOrder"]
    end
    
    subgraph "Rendering Elements"
        Graphics["Graphics<br/>_cmds"]
        Struct["IRenderStruct2D<br/>_struct"]
        RenderNode["BaseRenderNode2D<br/>_renderNode"]
    end
    
    Transform --> Struct
    Visual --> Struct
    Graphics --> Struct
```
*Diagram 2: Core properties of Sprite and their mapping to rendering structures.*

**Core properties:**
- **Transform**: Position (`_x`, `_y`), Scale (`_scaleX`, `_scaleY`), and Rotation (`_rotation`) are stored locally and synced to the render struct [src/layaAir/laya/display/Sprite.ts:55-121]().
- **Visual State**: Manages transparency via `_alpha` [src/layaAir/laya/display/Sprite.ts:127]() and blending through `_blendMode` [src/layaAir/laya/display/Sprite.ts:151]().
- **Graphics**: Holds the command stream for vector and image drawing [src/layaAir/laya/display/Sprite.ts:182]().
- **Render Node**: Advanced rendering components (like `Mesh2DRender`) attach via `_renderNode` [src/layaAir/laya/display/Sprite.ts:184]().

**Sources:** [src/layaAir/laya/display/Sprite.ts:51-186]()

---

## Graphics Command System

The `Graphics` class provides a command-based drawing API. Instead of immediate execution, it records operations into a command stream for deferred rendering.

### Command Architecture

```mermaid
graph TB
    Graphics["Graphics"] -->|"stores"| Commands["_cmds: IGraphicsCmd[]"]
    
    subgraph "cmd/* Commands"
        DrawImageCmd["DrawImageCmd"]
        DrawTextureCmd["DrawTextureCmd"]
        DrawRectCmd["DrawRectCmd"]
        DrawPolyCmd["DrawPolyCmd"]
        DrawTrianglesCmd["DrawTrianglesCmd"]
    end
    
    Commands --> DrawImageCmd
    Commands --> DrawTextureCmd
    Commands --> DrawRectCmd
    
    Graphics -->|"executed by"| Runner["GraphicsRunner"]
    Runner -->|"updates buffer"| DataHandle["WebGraphicsSingleQuadDataHandle"]
```
*Diagram 3: Graphics command recording and execution flow.*

**Key Command Operations:**
- **Recording**: Methods like `drawTexture` [src/layaAir/laya/display/Graphics.ts:16]() or `drawRect` [src/layaAir/laya/display/Graphics.ts:15]() append `IGraphicsCmd` instances to the internal `_cmds` array [src/layaAir/laya/display/Graphics.ts:77]().
- **Clearing**: `clear()` removes commands and recycles them to a pool to reduce GC pressure [src/layaAir/laya/display/Graphics.ts:137-163]().
- **Repainting**: Calling `repaint()` updates the `_modified` timestamp using `Stat.loopCount`, signaling that the command buffer needs re-evaluation [src/layaAir/laya/display/Graphics.ts:174-181]().

**Sources:** [src/layaAir/laya/display/Graphics.ts:48-182]()

### Execution via GraphicsRunner and GraphicsRenderer

The `GraphicsRenderer` coordinates the execution of the command stream.

- **Render Loop**: The `_render` method interprets the command stream [src/layaAir/laya/display/Scene2DSpecial/GraphicsRenderPipeline/GraphicsRenderer.ts]() and builds render elements.
- **GraphicsRunner**: Interprets individual commands like `drawRect` [src/layaAir/laya/display/Scene2DSpecial/GraphicsRunner.ts:176]() and manages the `_curMat` transformation matrix [src/layaAir/laya/display/Scene2DSpecial/GraphicsRunner.ts:133]().
- **Caching**: Supports cache optimization to avoid re-calculating geometry if the graphics haven't changed [src/layaAir/laya/display/Graphics.ts:116]().

**Sources:** [src/layaAir/laya/display/Graphics.ts:116-116](), [src/layaAir/laya/display/Scene2DSpecial/GraphicsRunner.ts:55-186]()

---

## Render State Structure (`WebRenderStruct2D` and `RTRenderStruct2D`)

`WebRenderStruct2D` is the core data structure used by the WebGL driver to organize 2D rendering state and hierarchy. For native runtimes, `RTRenderStruct2D` mirrors these properties into shared memory blocks.

### Parent-Child Data Propagation

- **Inheritance**: Properties like `globalAlpha` are calculated by multiplying local alpha with parent alpha or reading from `Transform2DStore` [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:200-206]().
- **Culling**: Tracks `enableCulling` [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:91]() and `rect` [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:91]() for viewport-based visibility checks.
- **Optimization**: `dcOptimize` flags allow the renderer to identify sub-trees that can be optimized for Draw Call reduction [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:124-136]().
- **Native Synchronization**: `RTRenderStruct2D` utilizes an `ArrayBuffer` slot layout (`RTRenderStruct2DSlot`) to communicate directly with C++ code without FFI overhead [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRenderStruct2D.ts:26-46]().

**Sources:** [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts:70-146](), [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRenderStruct2D.ts:26-46]()

---

## Render Pass Orchestration

`WebRender2DPass` manages the culling, sorting, and batching of 2D render elements.

### Culling and Sorting Pipeline

The `cullAndSort` function traverses the hierarchy:
1. **Visibility**: Skips objects if `enabled` is false or `globalAlpha` is negligible [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:196-210]().
2. **Rectangle Culling**: Compares the struct's `rect` against the viewport/cull rectangle.
3. **Sorting**: Organizes structs into `SortedStructs` based on their `zIndex` [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:42-55]().

**Sources:** [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-210]()

---

## Draw Call Batching

LayaAir optimizes 2D rendering through a dynamic batching system managed by `BatchManager` and `WebGraphicsBatch`.

```mermaid
graph TB
    Pass["WebRender2DPass"] -->|"cullAndSort"| Sorted["SortedStructs"]
    Sorted -->|"batches via provider"| BatchMgr["BatchManager"]
    BatchMgr -->|"WebGraphicsBatch"| BatchBuf["BatchBuffer"]
    BatchBuf -->|"updates geometry"| IndexBuffer["IIndexBuffer"]
    BatchBuf -->|"applies state"| BufferState["IBufferState"]
```
*Diagram 4: Batching pipeline from render pass to buffer state.*

- **Batch Providers**: `BatchManager` registers providers such as `WebGraphicsBatch` for graphics elements [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:28]().
- **BatchBuffer**: Manages dynamic index buffers (`IIndexBuffer`) and vertex buffer states (`IBufferState`) to merge multiple primitives into a single draw call [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsBatch.ts:34-108]().
- **Compatibility Checks**: `BaseBatchContext` checks compatibility between elements based on shader type keys, textures, and blending states before adding them to the batch [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsBatch.ts:138-161]().

**Sources:** [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:28-28](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsBatch.ts:34-161]()

---

## 2D Shader System

2D rendering utilizes specialized shaders, primarily `Sprite2DVertex.glsl` and `Sprite2DFrag.glsl`.

### Sprite2DVertex.glsl
- **Coordinate Space**: Transforms local coordinates to global space using `u_NMatrix_0` and `u_NMatrix_1` [src/layaAir/laya/webgl/shader/d2/NewShader/Sprite2DVertex.glsl:21-22]().
- **Projection**: Converts view coordinates to NDC via `getProjectPos` [src/layaAir/laya/webgl/shader/d2/NewShader/Sprite2DVertex.glsl:37-42]().
- **Vertex Info**: Packs position, UV, color, and flags into vertex information structs [src/layaAir/laya/webgl/shader/d2/NewShader/Sprite2DVertex.glsl:90-117]().

**Sources:** [src/layaAir/laya/webgl/shader/d2/NewShader/Sprite2DVertex.glsl:1-137]()

---

## Mesh2D and BaseRenderNode2D

`Mesh2DRender` allows for rendering arbitrary 2D geometry using the `Mesh2D` resource, extending the `BaseRenderNode2D` component model.

- **Material Defaults**: Initializes with the `baseRender2D` shader, setting standard 2D blend modes (SrcAlpha, OneMinusSrcAlpha) and disabling depth writing [src/layaAir/laya/display/Scene2DSpecial/Mesh2DRender.ts:31-41]().
- **Mesh Integration**: Binds a `sharedMesh` or falls back to a default unit quad mesh [src/layaAir/laya/display/Scene2DSpecial/Mesh2DRender.ts:43-56]().
- **Data Handles**: Uses `IMesh2DRenderDataHandle` to manage vertex/index buffer blocks and matrix updates [src/layaAir/laya/display/Scene2DSpecial/Mesh2DRender.ts:63-71]().

**Sources:** [src/layaAir/laya/display/Scene2DSpecial/Mesh2DRender.ts:20-151]()

---

# Page: Text Rendering

# Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/display/Text.ts
- src/layaAir/laya/display/cmd/FillTextCmd.ts
- src/layaAir/laya/display/css/TextStyle.ts
- src/layaAir/laya/ui/Label.ts
- src/layaAir/laya/ui2/GTextField.ts
- src/layaAir/laya/ui2/TranslationLoader.ts
- src/layaAir/laya/ui2/Translations.ts
- src/layaAir/laya/webgl/text/MeasureFont.ts
- src/layaAir/laya/webgl/text/TextRender.ts
- src/layaAir/laya/webgl/text/TextRenderConfig.ts
- src/layaAir/laya/webgl/utils/TextureArrayRegistry2D.ts

</details>



## Purpose and Scope

This document details the text rendering system in LayaAir's 2D rendering pipeline. It covers both the high-level `Text` display object and UI wrapper APIs (`Label`, `GTextField`), and the low-level `TextRender` subsystem that handles off-screen canvas rasterization, texture atlas packing, font metrics measurement, font caching, bitmap fonts, and texture array batching via `TextureArrayRegistry2D`.

For the broader 2D rendering architecture and graphics command execution, see [5.1 Sprite, Stage, and Graphics Pipeline](). For UI component integration, see [5.3 UI Components]().

---

## Architecture Overview

The text rendering architecture bridges high-level scene graph display objects to low-level GPU rendering through an off-screen canvas rasterization pipeline and texture array management.

### Text Rendering System Architecture

```mermaid
graph TB
    subgraph "HighLevelAPI"
        Text["Text<br/>(src/layaAir/laya/display/Text.ts)"]
        TextStyle["TextStyle<br/>(src/layaAir/laya/display/css/TextStyle.ts)"]
        Label["Label<br/>(src/layaAir/laya/ui/Label.ts)"]
        GTextField["GTextField<br/>(src/layaAir/laya/ui2/GTextField.ts)"]
    end
    
    subgraph "GraphicsCommand"
        FillTextCmd["FillTextCmd<br/>(src/layaAir/laya/display/cmd/FillTextCmd.ts)"]
    end
    
    subgraph "LowLevelRasterization"
        TextRender["TextRender<br/>(src/layaAir/laya/webgl/text/TextRender.ts)"]
        MeasureFont["measureFont<br/>(src/layaAir/laya/webgl/text/MeasureFont.ts)"]
        TextRenderConfig["TextRenderConfig<br/>(src/layaAir/laya/webgl/text/TextRenderConfig.ts)"]
    end
    
    subgraph "CachingAndAtlases"
        CharMap["charMap / textMap<br/>Map<string, ITextRenderInfo>"]
        TextureArrayRegistry2D["TextureArrayRegistry2D<br/>(src/layaAir/laya/webgl/utils/TextureArrayRegistry2D.ts)"]
    end
    
    Label --> Text
    GTextField --> Text
    Text --> TextStyle
    Text --> FillTextCmd
    FillTextCmd --> TextRender
    TextRender --> MeasureFont
    TextRender --> TextRenderConfig
    TextRender --> CharMap
    TextRender --> TextureArrayRegistry2D
```

Sources: `[src/layaAir/laya/display/Text.ts:37-205]()`, `[src/layaAir/laya/display/css/TextStyle.ts:5-117]`, `[src/layaAir/laya/ui/Label.ts:19-25]`, `[src/layaAir/laya/ui2/GTextField.ts:15-34]`, `[src/layaAir/laya/display/cmd/FillTextCmd.ts:18-110]`, `[src/layaAir/laya/webgl/text/TextRender.ts:26-54]`, `[src/layaAir/laya/webgl/text/MeasureFont.ts:7-38]`, `[src/layaAir/laya/webgl/text/TextRenderConfig.ts:5-70]`, `[src/layaAir/laya/webgl/utils/TextureArrayRegistry2D.ts:36-125]`

---

## High-Level Text API and Display Objects

### Text Display Object

The `Text` class extends `Sprite` and is the primary display object for rendering strings `[src/layaAir/laya/display/Text.ts:37-37]()`. It supports multiple overflow modes (`VISIBLE`, `SCROLL`, `HIDDEN`, `SHRINK`, `ELLIPSIS`) `[src/layaAir/laya/display/Text.ts:43-63]()`, password masking via `_passwordChar` `[src/layaAir/laya/display/Text.ts:82-82]()`, word wrapping (`_wordWrap`) `[src/layaAir/laya/display/Text.ts:149-149]()`, padding configurations `[src/layaAir/laya/display/Text.ts:140-140]()`, and rich text parsing (HTML/UBB) `[src/layaAir/laya/display/Text.ts:185-186]()`.

### UI Integration: Label and GTextField

- **`Label`**: Wraps a `Text` instance (`_tf`) to expose UI-friendly layout and style properties such as `text`, `font`, `fontSize`, `color`, `bold`, `italic`, `align`, `valign`, and `stroke` `[src/layaAir/laya/ui/Label.ts:19-274]()`.
- **`GTextField`**: Represents the newer `ui2` text widget, instantiating an internal `Text` component (`textIns`), managing layout events (`_onPostLayout`), and wiring translation hooks (`_onTranslate`) `[src/layaAir/laya/ui2/GTextField.ts:15-34]()`.

### TextStyle Class

Visual parameters for text formatting are encapsulated in the `TextStyle` class `[src/layaAir/laya/display/css/TextStyle.ts:5-117]()`:

| Property | Type | Description |
|----------|------|-------------|
| `font` | `string` | Font family name `[src/layaAir/laya/display/css/TextStyle.ts:10-10]()` |
| `fontSize` | `number` | Font size in pixels `[src/layaAir/laya/display/css/TextStyle.ts:15-15]()` |
| `color` | `string` | Text color hex string `[src/layaAir/laya/display/css/TextStyle.ts:20-20]()` |
| `bold` | `boolean` | Bold style flag `[src/layaAir/laya/display/css/TextStyle.ts:25-25]()` |
| `italic` | `boolean` | Italic style flag `[src/layaAir/laya/display/css/TextStyle.ts:30-30]()` |
| `stroke` | `number` | Stroke width in pixels `[src/layaAir/laya/display/css/TextStyle.ts:90-90]()` |
| `strokeColor` | `string` | Stroke color string `[src/layaAir/laya/display/css/TextStyle.ts:95-95]()` |
| `shadowBlur` | `number` | Shadow blur radius `[src/layaAir/laya/display/css/TextStyle.ts:111-111]()` |

Sources: `[src/layaAir/laya/display/Text.ts:37-205]()`, `[src/layaAir/laya/ui/Label.ts:19-274]()`, `[src/layaAir/laya/ui2/GTextField.ts:15-223]()`, `[src/layaAir/laya/display/css/TextStyle.ts:5-117]()`

---

## Low-Level Rendering Pipeline and Rasterization

### FillTextCmd and TextRender Pipeline

When text needs to be drawn, `FillTextCmd` acts as the command buffer record, storing text properties (`text`, `x`, `y`, `font`, `color`, `stroke`, `shadow`, etc.) `[src/layaAir/laya/display/cmd/FillTextCmd.ts:18-110]()`. When executed, it delegates rasterization to the `TextRender` instance managed by the graphics context `[src/layaAir/laya/webgl/text/TextRender.ts:26-54]()`.

### Text Rendering Pipeline Data Flow

```mermaid
graph TB
    subgraph "CommandInvocation"
        FillTextCmd["FillTextCmd.run<br/>(display/cmd/FillTextCmd.ts)"]
    end
    
    subgraph "RasterizationPipeline"
        TextRenderDraw["TextRender.draw<br/>(webgl/text/TextRender.ts)"]
        MeasureFont["measureFont<br/>(webgl/text/MeasureFont.ts)"]
        Canvas["canvas: HTMLCanvasElement<br/>willReadFrequently: true"]
    end
    
    subgraph "CachingAndSinks"
        CharMap["charMap / textMap<br/>Map<string, ITextRenderInfo>"]
        TextureSink["TextRenderTextureSink / _inner_drawTexture"]
    end
    
    FillTextCmd --> TextRenderDraw
    TextRenderDraw --> MeasureFont
    TextRenderDraw --> Canvas
    TextRenderDraw --> CharMap
    TextRenderDraw --> TextureSink
```

Sources: `[src/layaAir/laya/display/cmd/FillTextCmd.ts:18-241]()`, `[src/layaAir/laya/webgl/text/TextRender.ts:56-154]()`, `[src/layaAir/laya/webgl/text/MeasureFont.ts:7-38]()`

### Font Measurement and Metrics

The `measureFont` function calculates font bounding box offsets (`xoff`, `yoff`, `bbxw`, `bbxh`, `eoff`, `ebbxh`) by drawing test characters ('g', '有', and emoji '🤡') onto an off-screen canvas and analyzing the resulting pixel buffer via `ImageData` `[src/layaAir/laya/webgl/text/MeasureFont.ts:7-38]()`. `updateBbx` iterates over `Uint32Array` pixel data to compute tight bounding boxes `[src/layaAir/laya/webgl/text/MeasureFont.ts:53-140]()`.

Sources: `[src/layaAir/laya/display/cmd/FillTextCmd.ts:18-241]`, `[src/layaAir/laya/webgl/text/TextRender.ts:26-154]`, `[src/layaAir/laya/webgl/text/MeasureFont.ts:7-140]`, `[src/layaAir/laya/webgl/text/TextRenderConfig.ts:5-70]`

---

## Texture Atlases, Caching, and Texture Arrays

### Caching and Garbage Collection

`TextRender` maintains caches for font metrics (`fontMap`), individual characters (`charMap`), and full text strings (`textMap`) `[src/layaAir/laya/webgl/text/TextRender.ts:30-33]()`. A periodic timer executed every 5 seconds invokes garbage collection (`GC`) to clean up unused textures and regions `[src/layaAir/laya/webgl/text/TextRender.ts:53-53]()`.

### Texture Array Registry

To optimize draw calls and batch text rendering across layers, `TextureArrayRegistry2D` maps 2D texture handles to shared `RenderTexture2DArray` render target layers `[src/layaAir/laya/webgl/utils/TextureArrayRegistry2D.ts:33-36]()`.
- **`allocateLayerAsTexture`**: Allocates a layer from a shared `RenderTexture2DArray` bucket based on dimensions and format, providing sub-pixel upload helpers (`uploadSubPixels`) `[src/layaAir/laya/webgl/utils/TextureArrayRegistry2D.ts:86-125]()`.
- **`register` / `unregister`**: Manages reference counting and resource lifecycle for virtual textures `[src/layaAir/laya/webgl/utils/TextureArrayRegistry2D.ts:49-75]()`.

Sources: `[src/layaAir/laya/webgl/text/TextRender.ts:26-54]`, `[src/layaAir/laya/webgl/utils/TextureArrayRegistry2D.ts:33-163]`

---

## Internationalization (i18n) and Localization

LayaAir supports internationalized text rendering through the `Translations` class and `TranslationsLoader` `[src/layaAir/laya/ui2/Translations.ts:70-186]`, `[src/layaAir/laya/ui2/TranslationLoader.ts:5-32]()`.

- **Provider System**: `Translations.provider` defaults to `SimpleProvider`, but can be bound to advanced i18n libraries like `i18next` `[src/layaAir/laya/ui2/Translations.ts:88-88]()`.
- **Decoding**: `Translations.decodeI18nText` parses strings formatted as `i18n:sid:key|text` or `i18n:key|text` into `I18nTextInfo` structures `[src/layaAir/laya/ui2/Translations.ts:152-186]()`.
- **Resource Loading**: `TranslationsLoader` fetches JSON language bundles asynchronously and populates `Translations` instances for dynamic localization `[src/layaAir/laya/ui2/TranslationLoader.ts:6-31]()`.

Sources: `[src/layaAir/laya/ui2/Translations.ts:70-186]`, `[src/layaAir/laya/ui2/TranslationLoader.ts:5-32]`

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsOp2DRuntime.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsOp2DRuntimeBuffers.ts
- src/layaAir/laya/display/mesh/FlipMesh.ts
- src/layaAir/laya/display/mesh/ProgressMesh.ts
- src/layaAir/laya/display/mesh/RegularPolygonMesh.ts
- src/layaAir/laya/display/mesh/RoundedRectMesh.ts
- src/layaAir/laya/display/mesh/TileMesh.ts
- src/layaAir/laya/ui/AutoBitmap.ts
- src/layaAir/laya/ui/Button.ts
- src/layaAir/laya/ui/Clip.ts
- src/layaAir/laya/ui/ComboBox.ts
- src/layaAir/laya/ui/FontClip.ts
- src/layaAir/laya/ui/Image.ts
- src/layaAir/laya/ui/List.ts
- src/layaAir/laya/ui/Panel.ts
- src/layaAir/laya/ui/ProgressBar.ts
- src/layaAir/laya/ui/RadioGroup.ts
- src/layaAir/laya/ui/ScrollBar.ts
- src/layaAir/laya/ui/Slider.ts
- src/layaAir/laya/ui/Tab.ts
- src/layaAir/laya/ui/TextArea.ts
- src/layaAir/laya/ui/TextInput.ts
- src/layaAir/laya/ui/Tree.ts
- src/layaAir/laya/ui/UIComponent.ts
- src/layaAir/laya/ui/UIGroup.ts
- src/layaAir/laya/ui/UIUtils.ts
- src/layaAir/laya/ui/View.ts
- src/layaAir/laya/ui/ViewStack.ts
- src/layaAir/laya/ui2/Controller.ts
- src/layaAir/laya/ui2/ControllerRef.ts
- src/layaAir/laya/ui2/GButton.ts
- src/layaAir/laya/ui2/GComboBox.ts
- src/layaAir/laya/ui2/GImage.ts
- src/layaAir/laya/ui2/GList.ts
- src/layaAir/laya/ui2/GLoader.ts
- src/layaAir/laya/ui2/GPanel.ts
- src/layaAir/laya/ui2/GProgressBar.ts
- src/layaAir/laya/ui2/GRoot.ts
- src/layaAir/laya/ui2/GScrollBar.ts
- src/layaAir/laya/ui2/GSlider.ts
- src/layaAir/laya/ui2/GTextInput.ts
- src/layaAir/laya/ui2/GTreeNode.ts
- src/layaAir/laya/ui2/GWidget.ts
- src/layaAir/laya/ui2/GWindow.ts
- src/layaAir/laya/ui2/ImageRenderer.ts
- src/layaAir/laya/ui2/ModuleDef.ts
- src/layaAir/laya/ui2/PopupMenu.ts
- src/layaAir/laya/ui2/Relation.ts
- src/layaAir/laya/ui2/Scroller.ts
- src/layaAir/laya/ui2/UIConfig.ts
- src/layaAir/laya/ui2/UIEvent.ts
- src/layaAir/laya/ui2/WidgetPool.ts
- src/layaAir/laya/ui2/WidgetRef.ts
- src/layaAir/laya/ui2/layout/Layout.ts
- src/layaAir/laya/ui2/layout/ListLayout.ts
- src/layaAir/laya/ui2/selection/ListSelection.ts
- src/layaAir/laya/ui2/selection/Selection.ts
- src/layaAir/laya/ui2/selection/TreeSelection.ts
- src/layaAir/laya/utils/VertexStream.ts

</details>



This document covers the UI component library in LayaAir, including the traditional `laya/ui` system (`Button`, `List`, `ComboBox`, `TextInput`, `ScrollBar`, `Panel`, `Slider`, `UIGroup`) and the newer `ui2` system (`GWidget`, `GButton`, `GList`, `GPanel`, `GImage`, `UIPackage`, layout, and selection). The UI system provides a hierarchy of reusable, interactive display objects for building user interfaces.

For text rendering details, see Text Rendering. For the base sprite display system, see Sprite, Stage, and Graphics Pipeline. For visual effects, see Filters and Visual Effects.

Sources: [src/layaAir/laya/ui/UIComponent.ts:17-216](), [src/layaAir/laya/ui2/GWidget.ts:25-200]()

## Component Base Classes

The UI component system is built on a hierarchy of base classes that provide common functionality and lifecycle hooks.

### UIComponent Base Class
`UIComponent` [src/layaAir/laya/ui/UIComponent.ts:17-17]() is the root class for all traditional UI components, extending `Sprite` [src/layaAir/laya/ui/UIComponent.ts:17-17](). It establishes the component lifecycle: `preinitialize` > `createChildren` > `initialize` [src/layaAir/laya/ui/UIComponent.ts:13-15]().

| Feature | Purpose / Implementation |
|---------|--------------------------|
| `skin` property | Handled in subclasses like `Image` [src/layaAir/laya/ui/Image.ts:37-48]() or `Button` [src/layaAir/laya/ui/Button.ts:106-115](). |
| `dataSource` | Data binding through `set_dataSource()` [src/layaAir/laya/ui/UIComponent.ts:148-154](). |
| Relative Layout | `top`, `bottom`, `left`, `right`, `centerX`, `centerY` via the `Widget` helper [src/layaAir/laya/ui/UIComponent.ts:55-136](). |
| Gray/Disabled States | `gray` property applies a `GrayscaleEffect2D` [src/layaAir/laya/ui/UIComponent.ts:201-214](). |

### Container Components
`Box` [src/layaAir/laya/ui/Box.ts:1-1]() (referenced in [src/layaAir/laya/ui/List.ts:1-1]()) provides basic container functionality and serves as the layout foundation for lists and groups.

`Panel` [src/layaAir/laya/ui/Panel.ts:18-18]() extends `Box` [src/layaAir/laya/ui/Panel.ts:18-18]() to add scrolling capabilities:
- A scroll content container `_content` [src/layaAir/laya/ui/Panel.ts:19-19]().
- Optional vertical (`_vScrollBar`) and horizontal (`_hScrollBar`) scrollbars [src/layaAir/laya/ui/Panel.ts:20-21]().
- Automatic content size tracking via `contentWidth` and `contentHeight` [src/layaAir/laya/ui/Panel.ts:115-133]().

Sources: [src/layaAir/laya/ui/UIComponent.ts:1-216](), [src/layaAir/laya/ui/Panel.ts:1-150](), [src/layaAir/laya/ui/List.ts:1-31]()

## Component Hierarchy

The complete component hierarchy showing inheritance relationships across both UI systems:

```mermaid
graph TB
    Node["Node"] --> Sprite["Sprite"]
    Sprite --> UIComponent["UIComponent"]
    
    UIComponent --> Box["Box"]
    UIComponent --> Button["Button"]
    UIComponent --> Image["Image"]
    UIComponent --> Slider["Slider"]
    UIComponent --> ScrollBar["ScrollBar"]
    UIComponent --> ComboBox["ComboBox"]
    
    Box --> Panel["Panel"]
    Box --> List["List"]
    Box --> UIGroup["UIGroup"]
    
    UIGroup --> Tab["Tab"]
    UIGroup --> RadioGroup["RadioGroup"]
    
    ScrollBar --> VScrollBar["VScrollBar"]
    ScrollBar --> HScrollBar["HScrollBar"]
    
    Sprite --> GWidget["GWidget"]
    GWidget --> GButton["GButton"]
    GWidget --> GList["GList"]
    GWidget --> GImage["GImage"]
    GWidget --> GPanel["GPanel"]
```
Title: "UI Component Hierarchy"

Sources: [src/layaAir/laya/ui/UIComponent.ts:17-17](), [src/layaAir/laya/ui/List.ts:31-31](), [src/layaAir/laya/ui/Button.ts:22-22](), [src/layaAir/laya/ui/ComboBox.ts:23-23](), [src/layaAir/laya/ui2/GWidget.ts:25-25]()

## Basic Display Components

### Button
`Button` [src/layaAir/laya/ui/Button.ts:22-22]() provides clickable interaction with support for multiple states and toggle functionality [src/layaAir/laya/ui/Button.ts:27-27](). It uses an `AutoBitmap` instance (`_graphics`) to display skins sliced according to `stateNum` [src/layaAir/laya/ui/Button.ts:131-147]().

**State Management Logic:**
```mermaid
graph TD
    ButtonState["Button._state"] -->|0| UpState["Up State"]
    ButtonState -->|1| OverState["Over State"]
    ButtonState -->|2| DownState["Down/Selected State"]
    StateNum["Button.stateNum"] -->|1| NoSlice["No Slicing"]
    StateNum -->|2| Vertical2["Vertical Split x2"]
    StateNum -->|3| Vertical3["Vertical Split x3"]
```
Title: "Button State and Slicing Logic"

### Image and AutoBitmap
`Image` [src/layaAir/laya/ui/Image.ts:22-22]() displays bitmap textures with asynchronous loading support (`skin`) [src/layaAir/laya/ui/Image.ts:37-48]() and nine-slice scaling (`sizeGrid`) [src/layaAir/laya/ui/Image.ts:60-70]().

`AutoBitmap` [src/layaAir/laya/ui/AutoBitmap.ts:15-15]() handles the low-level graphics rendering for UI components:
- Nine-patch rendering via `Draw9GridTextureCmd` [src/layaAir/laya/ui/AutoBitmap.ts:181-181]().
- State-based texture clipping via `getCachedClip` [src/layaAir/laya/ui/AutoBitmap.ts:168-168]().

### Slider and ScrollBar
`Slider` [src/layaAir/laya/ui/Slider.ts:27-27]() allows value selection by dragging a thumb along a track [src/layaAir/laya/ui/Slider.ts:17-26](). It manages background graphics, progress bars, and thumb buttons [src/layaAir/laya/ui/Slider.ts:68-70]().

`ScrollBar` [src/layaAir/laya/ui/ScrollBar.ts:32-32]() extends scrolling management, incorporating arrow buttons, inertia roll ratios (`rollRatio`), and rubber-band elasticity (`elasticDistance`) [src/layaAir/laya/ui/ScrollBar.ts:44-64]().

Sources: [src/layaAir/laya/ui/Button.ts:22-184](), [src/layaAir/laya/ui/Image.ts:22-172](), [src/layaAir/laya/ui/AutoBitmap.ts:15-212](), [src/layaAir/laya/ui/Slider.ts:27-178](), [src/layaAir/laya/ui/ScrollBar.ts:32-186]()

## List and Collection Components

### List
`List` [src/layaAir/laya/ui/List.ts:31-31]() displays scrollable item collections with cell virtualization and performance caching (`cacheContent`) [src/layaAir/laya/ui/List.ts:98-98]().
- `array`: Binds the data source collection [src/layaAir/laya/ui/List.ts:75-75]().
- `renderHandler`: Callback invoked when rendering cell items `(cell: UIComponent, index: number)` [src/layaAir/laya/ui/List.ts:39-42]().

### ComboBox
`ComboBox` [src/layaAir/laya/ui/ComboBox.ts:23-23]() manages a dropdown selection interface using an internal `List` [src/layaAir/laya/ui/ComboBox.ts:26-26]() and `Button` [src/layaAir/laya/ui/ComboBox.ts:25-25]().
- `labels`: Comma-separated string defining available options [src/layaAir/laya/ui/ComboBox.ts:83-95]().
- `selectedIndex`: Tracks the currently selected item index [src/layaAir/laya/ui/ComboBox.ts:101-117]().

### UIGroup
`UIGroup` [src/layaAir/laya/ui/UIGroup.ts:22-22]() manages collections of selectable items (such as `Tab` and `RadioGroup`) with automatic layout and selection state synchronization [src/layaAir/laya/ui/UIGroup.ts:17-22]().

Sources: [src/layaAir/laya/ui/List.ts:31-199](), [src/layaAir/laya/ui/ComboBox.ts:23-221](), [src/layaAir/laya/ui/UIGroup.ts:22-212]()

## The Modern UI2 System

The `ui2` system introduces a modern widget architecture optimized for advanced layout computation, data binding, and runtime performance.

### GWidget Base
`GWidget` [src/layaAir/laya/ui2/GWidget.ts:25-25]() is the base class for all `ui2` widgets. It provides:
- **Relations**: Automatic relative positioning and scaling between widgets (`Relation`) [src/layaAir/laya/ui2/GWidget.ts:47-47]().
- **Gears**: Property controllers that adapt widget properties based on `Controller` state changes [src/layaAir/laya/ui2/GWidget.ts:46-46]().
- **Layout Flags**: Tracks positional and size invalidation via `setLayoutChangedFlag` [src/layaAir/laya/ui2/GWidget.ts:181-181]().

**UI2 Entity Architecture:**
```mermaid
classDiagram
    class GWidget {
        +Controller[] _controllers
        +Gear[] _gears
        +Relation[] _relations
        +size(wv, hv)
        +pos(x, y)
    }
    class Controller {
        +selectedIndex
        +applyStates()
    }
    class Gear {
        +apply()
    }
    class GImage {
        +src: string
        +texture: Texture
    }
    GWidget *-- Controller
    GWidget *-- Gear
    GWidget <|-- GImage
    Gear ..> Controller : "listens to"
```
Title: "UI2 Widget and Controller Architecture"

### Key UI2 Components
- `GImage`: Displays image resources with asynchronous loading and auto-sizing options (`autoSize`) [src/layaAir/laya/ui2/GImage.ts:16-149]().
- `GList`: Advanced list implementation supporting virtualization, custom item renderers, and flexible layout managers [src/layaAir/laya/ui2/GList.ts:1-1]().
- `GPanel`: Modern panel container supporting content scrolling and clipping.
- `UIPackage`: Manages loading and instantiation of UI resource packages.

Sources: [src/layaAir/laya/ui2/GWidget.ts:25-200](), [src/layaAir/laya/ui2/GImage.ts:16-149]()

---

# Page: Filters, Post-Processing 2D, and Visual Effects

# Filters, Post-Processing 2D, and Visual Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/Light2D/BaseLight2D.ts
- src/layaAir/laya/Light2D/DirectionLight2D.ts
- src/layaAir/laya/Light2D/FreeformLight2D.ts
- src/layaAir/laya/Light2D/Light2DConfig.ts
- src/layaAir/laya/Light2D/Light2DManager.ts
- src/layaAir/laya/Light2D/Light2DRenderByCmd.ts
- src/layaAir/laya/Light2D/LightLine2D.ts
- src/layaAir/laya/Light2D/LightOccluder2D.ts
- src/layaAir/laya/Light2D/LightOccluder2DCore.ts
- src/layaAir/laya/Light2D/ModuleDef.ts
- src/layaAir/laya/Light2D/Shader/LightAndShadowGen/LightAndShadowGenShader2D.ts
- src/layaAir/laya/Light2D/Shader/LightAndShadowGen/lightAndShadowGen2D.fs
- src/layaAir/laya/Light2D/Shader/LightAndShadowGen/lightAndShadowGen2D.vs
- src/layaAir/laya/Light2D/Shader/LightGen/LightGenShader2D.ts
- src/layaAir/laya/Light2D/Shader/LightGen/lightGen.vs
- src/layaAir/laya/Light2D/Shader/ShadowGen/ShadowGenShader2D.ts
- src/layaAir/laya/Light2D/Shader/ShadowGen/shadowGen2D.fs
- src/layaAir/laya/Light2D/Shader/ShadowGen/shadowGen2D.vs
- src/layaAir/laya/Light2D/SpotLight2D.ts
- src/layaAir/laya/Light2D/SpriteLight2D.ts
- src/layaAir/laya/Line2D/Line2DRender.ts
- src/layaAir/laya/Line2D/shader/2DLine.fs
- src/layaAir/laya/Line2D/shader/2DLine.vs
- src/layaAir/laya/Line2D/shader/Line2DShader.ts
- src/layaAir/laya/display/PostProcess2D.ts
- src/layaAir/laya/display/PostProcess2DEffect.ts
- src/layaAir/laya/display/effect2d/BlurEffect2D.ts
- src/layaAir/laya/display/effect2d/ColorEffect2D.ts
- src/layaAir/laya/display/effect2d/GlowEffect2D.ts
- src/layaAir/laya/display/effect2d/shader/GlowEffect2D.fs
- src/layaAir/laya/filters/BlurFilter.ts
- src/layaAir/laya/filters/ColorFilter.ts
- src/layaAir/laya/filters/Filter.ts
- src/layaAir/laya/filters/GlowFilter.ts
- src/layaAir/laya/trail/trail2D/Shader/Trail2DShaderInit.ts
- src/layaAir/laya/trail/trail2D/Trail2DRender.ts
- src/layaAir/laya/trail/trailCommon/RenderFeatureComman/Trail/TrailGeometry.ts
- src/layaAir/laya/trail/trailCommon/RenderFeatureComman/Trail/TrailShaderCommon.ts
- src/layaAir/laya/trail/trailCommon/RenderFeatureComman/TrailBaseFilter.ts
- src/samples/2d/PerformanceTest_Text.ts
- src/samples/2d/PerformanceTest_ZIndex.ts

</details>



## Purpose and Scope

This document describes the 2D visual effects system in LayaAir, covering the legacy `Filter` system, the modern `PostProcess2D` architecture, and the 2D lighting, line rendering, and camera systems. These subsystems provide advanced rendering capabilities such as Gaussian blur, color grading, glow effects, dynamic 2D lighting with shadows, line/trail segments, and camera-based scene management.

---

## Post-Processing 2D Architecture

The `PostProcess2D` system is the modern replacement for legacy filters, integrated directly into the rendering pipeline via `CommandBuffer2D`. It allows for chaining multiple effects on a single `Sprite`.

### System Entity Map

```mermaid
graph TD
    subgraph "Code Entity Space"
        PP2D["PostProcess2D [src/layaAir/laya/display/PostProcess2D.ts]"]
        PP2DEffect["PostProcess2DEffect [src/layaAir/laya/display/PostProcess2DEffect.ts]"]
        PPRContext["PostProcessRenderContext2D [src/layaAir/laya/display/PostProcess2D.ts]"]
        CMD2D["CommandBuffer2D [src/layaAir/laya/display/Scene2DSpecial/RenderCMD2D/CommandBuffer2D.ts]"]
        Sprite["Sprite [src/layaAir/laya/display/Sprite.ts]"]
    end

    subgraph "Visual Effects"
        Glow["GlowEffect2D [src/layaAir/laya/display/effect2d/GlowEffect2D.ts]"]
        Blur["BlurEffect2D [src/layaAir/laya/display/effect2d/BlurEffect2D.ts]"]
        Color["ColorEffect2D [src/layaAir/laya/display/effect2d/ColorEffect2D.ts]"]
    end

    Sprite -- "has a" --> PP2D
    PP2D -- "contains list of" --> PP2DEffect
    PP2DEffect <|-- Glow
    PP2DEffect <|-- Blur
    PP2DEffect <|-- Color
    PP2D -- "uses" --> PPRContext
    PPRContext -- "holds" --> CMD2D
```
Sources: [src/layaAir/laya/display/PostProcess2D.ts:17-28](), [src/layaAir/laya/display/PostProcess2DEffect.ts:1-10](), [src/layaAir/laya/display/effect2d/ColorEffect2D.ts:40-42]()

### Core Classes and Functions

| Class | Role | Key Methods |
| :--- | :--- | :--- |
| `PostProcess2D` | Manager for a Sprite's post-effects. | `addEffect()`, `_render()`, `clear()` |
| `PostProcess2DEffect` | Base class for individual effects. | `effectInit()`, `render()`, `clearRT()` |
| `PostProcessRenderContext2D` | Execution context for effects. | `source`, `destination`, `command` |
| `Effect2DShaderInit` | Static shader registration. | `glow2DShaderInit()`, `blurEffect2DShaderInit()` |

### Effect Execution Flow
When `PostProcess2D._render()` is called [src/layaAir/laya/display/PostProcess2D.ts:194-208](), it clears the `CommandBuffer2D` and iterates through active effects. Each effect records its drawing commands into the buffer using the `PostProcessRenderContext2D`. After rendering, intermediate textures are recycled via `_afterRender()` [src/layaAir/laya/display/PostProcess2D.ts:211-217]().

Sources: [src/layaAir/laya/display/PostProcess2D.ts:194-208](), [src/layaAir/laya/display/PostProcess2D.ts:211-217](), [src/layaAir/laya/display/PostProcess2D.ts:38-42]()

---

## 2D Lighting System

The 2D lighting system enables dynamic light sources and shadow casting in 2D scenes. It is managed by `Light2DManager` and supports various light types and occluders.

### Lighting Component Map

```mermaid
graph LR
    subgraph "Lighting Entities"
        L2DM["Light2DManager [src/layaAir/laya/Light2D/Light2DManager.ts]"]
        BaseL2D["BaseLight2D [src/layaAir/laya/Light2D/BaseLight2D.ts]"]
        Occluder["LightOccluder2D [src/layaAir/laya/Light2D/LightOccluder2D.ts]"]
    end

    subgraph "Light Types"
        DirL["DirectionLight2D [src/layaAir/laya/Light2D/DirectionLight2D.ts]"]
        SpotL["SpotLight2D [src/layaAir/laya/Light2D/SpotLight2D.ts]"]
        FreeL["FreeformLight2D [src/layaAir/laya/Light2D/FreeformLight2D.ts]"]
        SpriteL["SpriteLight2D [src/layaAir/laya/Light2D/SpriteLight2D.ts]"]
    end

    L2DM -- "manages" --> BaseL2D
    L2DM -- "tracks" --> Occluder
    BaseL2D <|-- DirL
    BaseL2D <|-- SpotL
    BaseL2D <|-- FreeL
    BaseL2D <|-- SpriteL
```
Sources: [src/layaAir/laya/Light2D/Light2DManager.ts:40-109](), [src/layaAir/laya/Light2D/BaseLight2D.ts:19-26]()

### Light Types and Properties

| Class | Description | Key Parameters |
| :--- | :--- | :--- |
| `DirectionLight2D` | Global directional light mimicking sunlight. | `directionAngle` |
| `SpotLight2D` | Conical or circular light source. | `innerRadius`, `outerRadius`, `innerAngle`, `outerAngle` |
| `FreeformLight2D` | Light defined by an arbitrary polygon. | `polygonPoint`, `falloffRange` |
| `SpriteLight2D` | Light using a `Texture` for its shape/mask. | `spriteTexture` |

### Shadow System
Shadows are generated by `LightOccluder2D` components which provide geometry to the `Light2DManager`. The manager calculates shadow geometry based on the light's position and range. It manages multiple `RenderTexture` targets for different light blend modes (Add, Sub, Mul) [src/layaAir/laya/Light2D/Light2DManager.ts:67-69](). The manager handles resource recovery and screen-space culling for lights to maintain performance [src/layaAir/laya/Light2D/Light2DManager.ts:117-123]().

Sources: [src/layaAir/laya/Light2D/Light2DManager.ts:40-123](), [src/layaAir/laya/Light2D/BaseLight2D.ts:27-31](), [src/layaAir/laya/Light2D/LightOccluder2D.ts:10-15]()

---

## Line2D and Trail2D Rendering

LayaAir includes dedicated 2D line and trail rendering components that build efficient custom geometries directly integrated with the 2D rendering pipeline via `BaseRenderNode2D`.

### Line2DRender
`Line2DRender` handles sequence-based line rendering:
- **Positions**: Managed via a flat array `[beginX, beginY, endX, endY, ...]` [src/layaAir/laya/Line2D/Line2DRender.ts:79-81]().
- **Styling & Width**: Supports screen-space sizing (`screenSpaceWidth`), custom line width, and full color modulation [src/layaAir/laya/Line2D/Line2DRender.ts:98-130]().
- **Dashed Mode**: Configurable via `enableDashedMode`, `dashedLength`, `dashedPercent`, and `dashedOffset` [src/layaAir/laya/Line2D/Line2DRender.ts:136-185]().

### Trail2DRender
`Trail2DRender` extends `BaseRenderNode2D` using a trail geometry filter (`TrailBaseFilter` and `TrailGeometry`) to generate motion trails based on time, min vertex distance, width curves, and color gradients [src/layaAir/laya/trail/trail2D/Trail2DRender.ts:21-107]().

Sources: [src/layaAir/laya/Line2D/Line2DRender.ts:25-185](), [src/layaAir/laya/trail/trail2D/Trail2DRender.ts:21-107]()

---

## Camera2D and Area2D

The `Camera2D` provides a viewport into the 2D scene, while `Area2D` acts as a container that defines the rendering scope and shader context for a specific camera.

### System Integration
- **Area2D**: A specialized `Sprite` that manages global shader data for 2D sub-scenes. It detects its `mainCamera` and applies its transformation to the `VIEW2D` shader variable [src/layaAir/laya/display/Area2D.ts:103-110]().
- **Camera2D**: Extends `Sprite` to control viewport, projection, and culling. It supports smoothing for position and rotation [src/layaAir/laya/display/Scene2DSpecial/Camera2D.ts:180-212](), and drag-based movement boundaries [src/layaAir/laya/display/Scene2DSpecial/Camera2D.ts:217-234]().
- **Coordination**: `Area2D` uses the camera's matrix to transform screen coordinates to local UI coordinates via `transformPoint()` [src/layaAir/laya/display/Area2D.ts:147-174]().

Sources: [src/layaAir/laya/display/Area2D.ts:16-31](), [src/layaAir/laya/display/Scene2DSpecial/Camera2D.ts:15-42](), [src/layaAir/laya/display/Area2D.ts:103-110]()

---

## Legacy Filter System

The `Filter` class is an abstract base for per-node post-processing. While modern code should use the `PostProcess2D` component, the legacy system remains for compatibility and provides a simplified API for basic effects.

### Filter Implementations

| Filter | Effect Class | Description |
| :--- | :--- | :--- |
| `GlowFilter` | `GlowEffect2D` | Adds a colored glow or outer shadow to a Sprite. [src/layaAir/laya/filters/GlowFilter.ts:11-28]() |
| `BlurFilter` | `BlurEffect2D` | Applies Gaussian blur with a specified strength. [src/layaAir/laya/filters/BlurFilter.ts:10-33]() |
| `ColorFilter` | `ColorEffect2D` | Applies a 4x5 matrix color transformation for tinting, grayscale, etc. [src/layaAir/laya/filters/ColorFilter.ts:13-37]() |

### Implementation Detail: ColorEffect2D
`ColorEffect2D` applies a 4x5 matrix to pixel colors. It internally converts the 20-element matrix into a `Matrix4x4` for the RGB channels and a `Vector4` for the Alpha offsets [src/layaAir/laya/display/effect2d/ColorEffect2D.ts:125-147](). It provides utility methods for common transformations like `gray()` [src/layaAir/laya/display/effect2d/ColorEffect2D.ts:77-79]() and color adjustments [src/layaAir/laya/display/effect2d/ColorEffect2D.ts:162-164]().

Sources: [src/layaAir/laya/filters/Filter.ts:10-15](), [src/layaAir/laya/display/effect2d/ColorEffect2D.ts:40-147](), [src/layaAir/laya/filters/ColorFilter.ts:13-37]()

---

## Integration with Rendering Pipeline

Visual effects integrate with the pipeline via the `CommandBuffer2D` and `ShaderData`.

1. **Initialization**: Effects call `effectInit()` to set up materials and shaders (e.g., `ColorEffect2D` shader registration) [src/layaAir/laya/display/effect2d/ColorEffect2D.ts:99-117]().
2. **Command Recording**: Effects use `context.command.drawRenderElement()` to submit draw calls to the command buffer during the `render()` phase [src/layaAir/laya/display/effect2d/GlowEffect2D.ts:182-192]().
3. **Camera Context**: `Area2D` provides the `VIEW2D` matrix to the shader via global shader uniform data [src/layaAir/laya/display/Area2D.ts:107](), allowing all children to be rendered relative to the `Camera2D` viewport.
4. **Lighting Passes**: `Light2DManager` orchestrates the rendering of light and shadow maps into specialized `RenderTexture` targets, which are then blended into the final scene output [src/layaAir/laya/Light2D/Light2DManager.ts:67-69]().

Sources: [src/layaAir/laya/display/PostProcess2D.ts:194-208](), [src/layaAir/laya/display/Area2D.ts:103-110](), [src/layaAir/laya/Light2D/Light2DManager.ts:67-69]()

---

# Page: TileMap System

# TileMap System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/tilemap/ModuleDef.ts
- src/layaAir/laya/tilemap/RectClipper.ts
- src/layaAir/laya/tilemap/TileAlternativesData.ts
- src/layaAir/laya/tilemap/TileMapChunk.ts
- src/layaAir/laya/tilemap/TileMapChunkData.ts
- src/layaAir/laya/tilemap/TileMapEnum.ts
- src/layaAir/laya/tilemap/TileMapLayer.ts
- src/layaAir/laya/tilemap/TileMapOccluderAgent.ts
- src/layaAir/laya/tilemap/TileMapPhysics.ts
- src/layaAir/laya/tilemap/TileMapUtils.ts
- src/layaAir/laya/tilemap/TileSet.ts
- src/layaAir/laya/tilemap/TileSetCellData.ts
- src/layaAir/laya/tilemap/TileSetCellGroup.ts
- src/layaAir/laya/tilemap/layers/TileSetTerrainSet.ts
- src/layaAir/laya/tilemap/light/TileMapOccluder.ts
- src/layaAir/laya/tilemap/loaders/TileSetAssetLoader.ts
- src/layaAir/laya/tilemap/terrain/TileMapTerrain.ts
- src/layaAir/laya/tilemap/terrain/TileMapTerrainUtils.ts

</details>



The TileMap system in LayaAir provides a high-performance, chunk-based rendering solution for large 2D tile-based worlds. It supports various grid shapes (Square, Isometric, Hexagonal), integrated 2D physics via Box2D, terrain auto-tiling rules, and light occlusion.

## System Architecture

The TileMap system is built around a hierarchical data structure designed to minimize draw calls and optimize memory usage through chunking and data compression.

### Core Components and Entities

| Entity | Role |
| :--- | :--- |
| `TileMapLayer` | The main render node that manages chunks, grids, and coordinate transformations [src/layaAir/laya/tilemap/TileMapLayer.ts:55](). |
| `TileMapChunkData` | Manages a specific rectangular region (chunk) of tiles, including its own render elements and physics bodies [src/layaAir/laya/tilemap/TileMapChunkData.ts:78](). |
| `TileSet` | A resource containing the tile definitions, including textures, collision shapes, and terrain rules [src/layaAir/laya/tilemap/TileSet.ts:21](). |
| `TileSetCellData` | Defines the properties of a single tile "instance" (GID), such as rotation, flip, and terrain metadata [src/layaAir/laya/tilemap/TileSetCellData.ts:33](). |
| `TileAlternativesData` | A template that defines a tile's visual source from an atlas and its animation frames [src/layaAir/laya/tilemap/TileAlternativesData.ts:16](). |

### Entity Mapping: Natural Language to Code

The following diagram illustrates how high-level concepts map to specific classes and data structures within the `laya.tilemap` module.

**TileMap Data Flow & Entities**
```mermaid
graph TD
    "Scene Graph Node" --> Layer["TileMapLayer"]
    Layer --> Grid["Grid"]
    Layer --> Physics["TileMapPhysics"]
    Layer -- "1:N Chunks" --> Chunk["TileMapChunkData"]
    
    Chunk -- "Contains" --> CellInfo["ChunkCellInfo"]
    CellInfo -- "References" --> CellData["TileSetCellData"]
    
    Layer -- "Uses" --> TS["TileSet"]
    TS -- "Groups" --> TCG["TileSetCellGroup"]
    TCG -- "Templates" --> TAD["TileAlternativesData"]
```
Sources: [src/layaAir/laya/tilemap/TileMapLayer.ts:72-113](), [src/layaAir/laya/tilemap/TileMapChunkData.ts:36-73](), [src/layaAir/laya/tilemap/TileSet.ts:21-43]()

## TileSet and Cell Data

The `TileSet` acts as a library of tiles. It organizes tiles into `TileSetCellGroup` objects, which typically correspond to a single texture atlas [src/layaAir/laya/tilemap/TileSet.ts:37-43]().

### Global ID (GID) Composition
Tiles are identified by a 32-bit GID. This ID is packed to store the group ID, cell index, and native index [src/layaAir/laya/tilemap/TileMapUtils.ts:20-22]():
*   **Cell Index (Bits 24-31):** Used for alternative tile variations [src/layaAir/laya/tilemap/TileMapUtils.ts:35]().
*   **Group ID (Bits 16-23):** Identifies the `TileSetCellGroup` [src/layaAir/laya/tilemap/TileMapUtils.ts:37]().
*   **Native Index (Bits 0-15):** The index of the tile within the atlas [src/layaAir/laya/tilemap/TileMapUtils.ts:40]().

### Transformation Flags
`TileSetCellData` and `ChunkCellInfo` use a `transFlag` to handle tile orientation without creating new assets [src/layaAir/laya/tilemap/TileSetCellData.ts:93-99]().
*   **RotateCount:** 0-3 (for square) or 0-5 (for hexagonal) [src/layaAir/laya/tilemap/TileMapUtils.ts:69-76]().
*   **Flip H/V:** Horizontal and vertical flipping [src/layaAir/laya/tilemap/TileMapUtils.ts:28-30]().
*   **Transpose:** Diagonal flipping (transpose) [src/layaAir/laya/tilemap/TileMapUtils.ts:32]().

Sources: [src/layaAir/laya/tilemap/TileSet.ts:98-111](), [src/layaAir/laya/tilemap/TileMapUtils.ts:9-22](), [src/layaAir/laya/tilemap/TileSetCellData.ts:33-99]()

## Chunk-Based Rendering

To handle massive maps, `TileMapLayer` divides the world into `TileMapChunkData` units. The default size is determined by `renderTileSize` [src/layaAir/laya/tilemap/TileMapLayer.ts:204-218]().

### Rendering Logic
1.  **Culling:** `TileMapLayer` uses a `RectClipper` to determine which chunks are visible within the current view [src/layaAir/laya/tilemap/TileMapLayer.ts:90]().
2.  **Batching:** Each chunk maintains an array of `ITileMapRenderElement`. Tiles sharing the same material and texture are batched together [src/layaAir/laya/tilemap/TileMapChunkData.ts:117]().
3.  **Dirty Flags:** The system uses `TILEMAPLAYERDIRTYFLAG` to perform incremental updates. If a tile's color or UV changes, only that specific vertex buffer segment is updated [src/layaAir/laya/tilemap/TileMapLayer.ts:32-46]().

**Rendering Entity Association**
```mermaid
graph LR
    subgraph "Logic Space"
        L["TileMapLayer"]
        C["TileMapChunkData"]
    end
    
    subgraph "Driver Space (Code Entities)"
        RE["IRenderElement2D"]
        VB["IVertexBuffer"]
        VD["VertexDeclaration"]
    end
    
    L -- "Manages" --> C
    C -- "Owns" --> RE
    RE -- "Contains" --> VB
    VB -- "Defined by" --> VD
    
    C -- "Updates via" --> DF["TILEMAPLAYERDIRTYFLAG"]
```
Sources: [src/layaAir/laya/tilemap/TileMapChunkData.ts:22-27](), [src/layaAir/laya/tilemap/TileMapLayer.ts:32-116]()

## Terrain and Auto-Tiling

The `TileMapTerrain` utility automates the process of selecting the correct tile based on its neighbors [src/layaAir/laya/tilemap/terrain/TileMapTerrain.ts:9-10]().

### Terrain Modes
LayaAir supports three terrain matching modes defined in `TileMapTerrainMode` [src/layaAir/laya/tilemap/TileMapEnum.ts:21-25]():
*   **MATCH_SIDES:** Matches based on the four/six adjacent edges.
*   **MATCH_CORNERS:** Matches based on corner vertices.
*   **MATCH_CORNERS_AND_SIDES:** Comprehensive matching for complex transitions.

### Neighbor Calculations
The `TileMapTerrainUtil` class contains static initializers for different grid shapes (Square, Isometric, Hexagonal) to map `TileMapCellNeighbor` indices to relative coordinates [src/layaAir/laya/tilemap/terrain/TileMapTerrainUtils.ts:23-195]().

Sources: [src/layaAir/laya/tilemap/terrain/TileMapTerrain.ts:9-40](), [src/layaAir/laya/tilemap/terrain/TileMapTerrainUtils.ts:23-198]()

## Physics and Light Occlusion

### Physics Integration
TileMap physics are integrated with the Box2D engine through `TileMapPhysics` [src/layaAir/laya/tilemap/TileMapPhysics.ts:12]().
*   **RigidBody Management:** Each `TileMapLayer` can enable physics, which creates `RigidBody2D` instances via the `Physics2DWorldManager` [src/layaAir/laya/tilemap/TileMapPhysics.ts:41-57]().
*   **Fixture Creation:** Physics shapes defined in the `TileSet` are converted into Box2D fixtures. The `createFixture` function maps `TileSetPhysicsLayer` properties (density, friction, restitution) to the physics engine [src/layaAir/laya/tilemap/TileMapPhysics.ts:100-118]().

### Light Occlusion
The `TileMapOccluderAgent` manages 2D light occlusion for the layer [src/layaAir/laya/tilemap/TileMapOccluderAgent.ts:12]().
*   **Occluder Management:** It maintains a list of `TileMapOccluder` instances [src/layaAir/laya/tilemap/TileMapOccluderAgent.ts:24]().
*   **Light2D Integration:** Occluders are registered with the scene's `Light2DManager` to block 2D light [src/layaAir/laya/tilemap/TileMapOccluderAgent.ts:40-43]().

Sources: [src/layaAir/laya/tilemap/TileMapPhysics.ts:32-118](), [src/layaAir/laya/tilemap/TileMapOccluderAgent.ts:12-43]()

## Coordinate Systems and Utilities

The system provides `TileMapUtils` to handle conversions between various coordinate spaces [src/layaAir/laya/tilemap/TileMapUtils.ts:22]().

| Function | Purpose |
| :--- | :--- |
| `tiledTLayer` | Converts Tiled (software) 45-degree coordinates to LayaAir's internal isometric coordinate system [src/layaAir/laya/tilemap/TileMapUtils.ts:167-174](). |
| `layerToTiled` | Converts internal isometric coordinates back to Tiled software coordinates [src/layaAir/laya/tilemap/TileMapUtils.ts:182-191](). |
| `getUvRotate` | Calculates UV transformation matrices for rotated or flipped tiles [src/layaAir/laya/tilemap/TileMapUtils.ts:122-137](). |

Sources: [src/layaAir/laya/tilemap/TileMapUtils.ts:22-191]()

---

# Page: 3D Rendering System

# 3D Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/d3/core/BaseCamera.ts
- src/layaAir/laya/d3/core/Camera.ts
- src/layaAir/laya/d3/core/MeshRenderer.ts
- src/layaAir/laya/d3/core/MeshSprite3D.ts
- src/layaAir/laya/d3/core/RenderableSprite3D.ts
- src/layaAir/laya/d3/core/SimpleSkinnedMeshRenderer.ts
- src/layaAir/laya/d3/core/SimpleSkinnedMeshSprite3D.ts
- src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts
- src/layaAir/laya/d3/core/SkinnedMeshSprite3D.ts
- src/layaAir/laya/d3/core/Sprite3D.ts
- src/layaAir/laya/d3/core/material/PBRStandardMaterial.ts
- src/layaAir/laya/d3/core/render/BaseRender.ts
- src/layaAir/laya/d3/core/scene/Scene3D.ts
- src/layaAir/laya/d3/shader/ShaderInit3D.ts

</details>



## Purpose and Scope

The 3D Rendering System is responsible for rendering three-dimensional scenes in LayaAir. This system manages the complete pipeline from scene graph representation to pixel output, including object culling, material application, lighting calculations, and post-processing effects.

This document provides an overview of the 3D rendering architecture and the relationships between its major components. For detailed information on specific subsystems:
- Scene setup and component architecture: see [Scene3D, Camera, and Component Architecture](#6.1)
- Material system and render element creation: see [3D Rendering Pipeline and Materials](#6.2)
- Shader compilation and lighting systems: see [Shader System, PBR, and Clustered Lighting](#6.3)
- Shadow generation and visibility culling: see [Shadow Mapping, Frustum Culling, and Post-Processing 3D](#6.4)
- Environment and Sky rendering: see [Reflection Probes, Volumetric GI, and Sky Rendering](#6.5)
- Modern graphics backend: see [WebGPU Render Driver](#6.6)

For 2D rendering, see [2D Rendering System](#5). For resource loading, see [Resource Management](#4).

---

## Core Architecture

The 3D rendering system is built around several interconnected components that work together to transform a scene graph into rendered output.

### System Components Overview

```mermaid
graph TB
    subgraph "Scene Container"
        Scene3D["Scene3D<br/>- Lighting state<br/>- VolumeManager<br/>- SceneRenderManager"]
    end
    
    subgraph "Scene Graph"
        Sprite3D["Sprite3D<br/>Transform hierarchy"]
        RenderableSprite3D["RenderableSprite3D<br/>Base for renderable objects"]
        MeshSprite3D["MeshSprite3D<br/>Static mesh objects"]
        SkinnedMeshSprite3D["SkinnedMeshSprite3D<br/>Animated characters"]
    end
    
    subgraph "Renderer Components"
        BaseRender["BaseRender<br/>Base renderer component"]
        MeshRenderer["MeshRenderer<br/>Static mesh rendering"]
        SkinnedMeshRenderer["SkinnedMeshRenderer<br/>Skinned mesh rendering"]
        SkyRenderer["SkyRenderer<br/>Sky rendering"]
    end
    
    subgraph "Camera System"
        BaseCamera["BaseCamera<br/>Base camera properties"]
        Camera["Camera<br/>- Viewport<br/>- Projection<br/>- Render orchestration"]
    end
    
    subgraph "Rendering Management"
        SceneRenderManager["SceneRenderManager<br/>Tracks all renderables"]
        VolumeManager["VolumeManager<br/>Post-processing volumes"]
        RenderContext3D["RenderContext3D<br/>Per-frame state"]
    end
    
    Scene3D --> SceneRenderManager
    Scene3D --> VolumeManager
    Scene3D --> Sprite3D
    Scene3D --> Camera
    
    Sprite3D --> RenderableSprite3D
    RenderableSprite3D --> MeshSprite3D
    RenderableSprite3D --> SkinnedMeshSprite3D
    
    MeshSprite3D --> MeshRenderer
    SkinnedMeshSprite3D --> SkinnedMeshRenderer
    Scene3D --> SkyRenderer
    
    BaseRender --> MeshRenderer
    BaseRender --> SkinnedMeshRenderer
    
    BaseCamera --> Camera
    
    Camera --> RenderContext3D
    SceneRenderManager --> BaseRender
```

**Sources**: [src/layaAir/laya/d3/core/scene/Scene3D.ts:67-160](), [src/layaAir/laya/d3/core/Camera.ts:108-148](), [src/layaAir/laya/d3/core/render/BaseRender.ts:72-150](), [src/layaAir/laya/d3/core/MeshRenderer.ts:30-67]()

### Component Relationships

```mermaid
graph LR
    Node["Node<br/>Display hierarchy base"] --> Sprite["Sprite<br/>2D display object"]
    Node --> Sprite3D["Sprite3D<br/>3D scene node"]
    
    Sprite3D --> Transform3D["Transform3D<br/>Position/Rotation/Scale"]
    Sprite3D --> Components["Component[]<br/>Attached components"]
    
    Components --> BaseRender["BaseRender<br/>Rendering component"]
    
    BaseRender --> RenderElements["RenderElement[]<br/>Per-submesh render data"]
    BaseRender --> Materials["Material[]<br/>Rendering materials"]
    
    RenderElements --> Geometry["GeometryElement<br/>Mesh data"]
    RenderElements --> Material["Material<br/>Rendering settings"]
    
    subgraph "Driver Interface"
        IBaseRenderNode["IBaseRenderNode<br/>Design-space Render Data"]
        IRenderElement3D["IRenderElement3D<br/>Driver-space Render Item"]
    end
    
    BaseRender --> IBaseRenderNode
    RenderElements --> IRenderElement3D
```

**Sources**: [src/layaAir/laya/d3/core/render/BaseRender.ts:172-185](), [src/layaAir/laya/d3/core/render/RenderElement.ts:14-32](), [src/layaAir/laya/d3/core/MeshRenderer.ts:67-70](), [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:157-160]()

---

## Scene Graph Hierarchy

The scene graph in LayaAir 3D follows an entity-component architecture where `Sprite3D` nodes form a tree hierarchy, and components provide functionality.

### Node Hierarchy

The base `Node` class provides the fundamental tree structure [src/layaAir/laya/d3/core/scene/Scene3D.ts:56](). `Sprite3D` extends this with 3D-specific functionality:

| Feature | Implementation | Location |
|---------|----------------|----------|
| Transform hierarchy | `Transform3D` | [src/layaAir/laya/d3/core/Camera.ts:31]() |
| Component attachment | `Component` base | [src/layaAir/laya/d3/core/render/BaseRender.ts:7]() |
| Renderable base | `RenderableSprite3D` | [src/layaAir/laya/d3/core/RenderableSprite3D.ts:16]() |

### Component System

Renderable objects attach a `BaseRender`-derived component to become visible. The `BaseRender` class provides:

- **Material management**: Shared materials array [src/layaAir/laya/d3/core/render/BaseRender.ts:3]()
- **Render element creation**: Per-submesh `RenderElement` objects created via `_createRenderElement()` [src/layaAir/laya/d3/core/MeshRenderer.ts:78-80]()
- **Lighting integration**: Support for Reflection Probes and Volumetric GI [src/layaAir/laya/d3/core/render/BaseRender.ts:10-19]()

---

## Rendering Pipeline Flow

The rendering process begins when `Camera.render()` is called. The pipeline is orchestrated by the `IRender3DProcess` implementation [src/layaAir/laya/d3/core/Camera.ts:29]().

### High-Level Rendering Flow

```mermaid
graph TB
    Start["Camera.render(scene)"] --> Prepare["_prepareSceneToRender()<br/>Update Scene Uniforms"]
    Prepare --> Cull["Frustum Culling<br/>SceneRenderManager.cull()"]
    
    Cull --> Shadow["ShadowCasterPass<br/>Generate Shadow Maps"]
    Shadow --> Depth["DepthPass<br/>Generate Depth Texture"]
    
    Depth --> Opaque["Forward Opaque Pass<br/>BaseRender Elements"]
    Opaque --> Sky["SkyRenderer.renderUpdate()<br/>SkyBox/SkyDome"]
    
    Sky --> Transparent["Forward Transparent Pass<br/>Alpha Blending"]
    Transparent --> Post["PostProcess<br/>Bloom/DOF/ColorGrading"]
```

**Sources**: [src/layaAir/laya/d3/core/Camera.ts:148-178](), [src/layaAir/laya/d3/core/scene/Scene3D.ts:19-20]()

### Render Context and State

`RenderContext3D` maintains per-frame rendering state, including update masks for scenes [src/layaAir/laya/d3/core/scene/Scene3D.ts:143-149]() and cameras [src/layaAir/laya/d3/core/Camera.ts:149-155]().

---

## Scene Management

### Scene3D Class

`Scene3D` is the root container for all 3D content [src/layaAir/laya/d3/core/scene/Scene3D.ts:68](). Key responsibilities include:

- **Lighting Global State**: Maintains fog parameters [src/layaAir/laya/d3/core/scene/Scene3D.ts:79-81]() and global light buffers [src/layaAir/laya/d3/core/scene/Scene3D.ts:83-87]().
- **Shadow Management**: Owns the `ShadowCasterPass` [src/layaAir/laya/d3/core/scene/Scene3D.ts:72]().
- **Physics**: Manages `PhysicsSettings` [src/layaAir/laya/d3/core/scene/Scene3D.ts:74]().
- **Sky Rendering**: Contains the `SkyRenderer` for environment background [src/layaAir/laya/d3/resource/models/SkyRenderer.ts:11]().

### SceneRenderManager

Tracks all renderable objects. When a `BaseRender` is active, it is managed by the scene's `SceneRenderManager` to be considered for culling and drawing [src/layaAir/laya/d3/core/scene/Scene3D.ts:33]().

---

## Camera System

### Camera Architecture

The camera system defines the view into the 3D world:
- **Clear Flags**: Controls how the viewport is cleared via `CameraClearFlags` [src/layaAir/laya/d3/core/Camera.ts:67-93]().
- **Rendering Result**: Can render a scene to a specific `RenderTexture` via `drawRenderTextureByScene` [src/layaAir/laya/d3/core/Camera.ts:178-208]().
- **Depth Texture**: Supports generating depth maps via `DepthPass` [src/layaAir/laya/d3/core/Camera.ts:164]().

### Viewport and Projection

Cameras manage `Viewport` [src/layaAir/laya/d3/core/Camera.ts:33]() and `BoundFrustum` [src/layaAir/laya/d3/core/Camera.ts:5]() for spatial calculations and culling.

---

## Renderer Components

### BaseRender Hierarchy

All renderable components derive from `BaseRender` [src/layaAir/laya/d3/core/render/BaseRender.ts:72]():

| Renderer Type | Purpose | Implementation |
|---------------|---------|----------------|
| `MeshRenderer` | Static mesh rendering | [src/layaAir/laya/d3/core/MeshRenderer.ts:30]() |
| `SkinnedMeshRenderer` | Skeletal animation | [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:29]() |
| `SimpleSkinnedMeshRenderer` | Texture-baked animation | [src/layaAir/laya/d3/core/SimpleSkinnedMeshRenderer.ts:17]() |

### Render Element Creation

Each renderer creates `RenderElement` instances to bridge logic with the render driver. For example, `MeshRenderer` creates `SubMeshRenderElement` [src/layaAir/laya/d3/core/MeshRenderer.ts:78-80](), while `SkinnedMeshRenderer` creates `SkinRenderElement` [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:180-183]().

---

## Shadow Mapping

### ShadowCasterPass

`ShadowCasterPass` handles the generation of shadow maps for directional and spot lights [src/layaAir/laya/d3/core/scene/Scene3D.ts:20](). It is integrated into the scene rendering lifecycle.

---

## Initialization

3D rendering is initialized via static `__init__` methods across core classes:
- **BaseCamera**: Registers global camera uniforms like `u_CameraPos`, `u_View`, and `u_Projection` [src/layaAir/laya/d3/core/BaseCamera.ts:113-130]().
- **Scene3D**: Registers global scene uniforms like `FOGCOLOR` and `SUNLIGHTDIRECTION` [src/layaAir/laya/d3/core/scene/Scene3D.ts:168-170]().
- **MeshRenderer**: Registers mesh-specific shader defines like `UV`, `COLOR`, and `GPU_INSTANCE` [src/layaAir/laya/d3/core/MeshRenderer.ts:38-46]().
- **SkinnedMeshRenderer**: Sets up bone-related uniforms and the `u_Bones` array [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:39-47]().

**Sources**: [src/layaAir/laya/d3/core/BaseCamera.ts:113-130](), [src/layaAir/laya/d3/core/scene/Scene3D.ts:168-170](), [src/layaAir/laya/d3/core/MeshRenderer.ts:38-46](), [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:39-47]()

---

# Page: Scene3D, Camera, and Component Architecture

# Scene3D, Camera, and Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaX3DRenderModuleFactory.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/3D/I3DRenderModuleFactory.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RT3DRenderModuleFactory.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTSkinRenderNode.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/Web3DRenderModuleFactory.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebMeshRenderNode.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebSimpleSkinRenderNode.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebSkinRenderNode.ts
- src/layaAir/laya/d3/core/BaseCamera.ts
- src/layaAir/laya/d3/core/Camera.ts
- src/layaAir/laya/d3/core/MeshRenderer.ts
- src/layaAir/laya/d3/core/MeshSprite3D.ts
- src/layaAir/laya/d3/core/RenderableSprite3D.ts
- src/layaAir/laya/d3/core/SimpleSkinnedMeshRenderer.ts
- src/layaAir/laya/d3/core/SimpleSkinnedMeshSprite3D.ts
- src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts
- src/layaAir/laya/d3/core/SkinnedMeshSprite3D.ts
- src/layaAir/laya/d3/core/Sprite3D.ts
- src/layaAir/laya/d3/core/UI3D/UI3D.ts
- src/layaAir/laya/d3/core/UI3D/UI3DGeometry.ts
- src/layaAir/laya/d3/core/UI3D/UI3DManager.ts
- src/layaAir/laya/d3/core/light/AreaLightCom.ts
- src/layaAir/laya/d3/core/light/DirectionLightCom.ts
- src/layaAir/laya/d3/core/light/Light.ts
- src/layaAir/laya/d3/core/light/LightQueue.ts
- src/layaAir/laya/d3/core/light/LightSprite.ts
- src/layaAir/laya/d3/core/light/PointLightCom.ts
- src/layaAir/laya/d3/core/light/ShadowCascadesMode.ts
- src/layaAir/laya/d3/core/light/ShadowMode.ts
- src/layaAir/laya/d3/core/light/SpotLightCom.ts
- src/layaAir/laya/d3/core/material/PBRStandardMaterial.ts
- src/layaAir/laya/d3/core/pixelLine/PixelLineData.ts
- src/layaAir/laya/d3/core/pixelLine/PixelLineFilter.ts
- src/layaAir/laya/d3/core/pixelLine/PixelLineMaterial.ts
- src/layaAir/laya/d3/core/pixelLine/PixelLineRenderer.ts
- src/layaAir/laya/d3/core/pixelLine/PixelLineSprite3D.ts
- src/layaAir/laya/d3/core/pixelLine/PixelLineVertex.ts
- src/layaAir/laya/d3/core/render/BaseRender.ts
- src/layaAir/laya/d3/core/scene/Input3D.ts
- src/layaAir/laya/d3/core/scene/Scene3D.ts
- src/layaAir/laya/d3/math/BoundBox.ts
- src/layaAir/laya/d3/math/BoundSphere.ts
- src/layaAir/laya/d3/math/Bounds.ts
- src/layaAir/laya/d3/math/BoundsImpl.ts
- src/layaAir/laya/d3/math/CollisionUtils.ts
- src/layaAir/laya/d3/math/ContainmentType.ts
- src/layaAir/laya/d3/math/RandX.ts
- src/layaAir/laya/d3/math/Ray.ts
- src/layaAir/laya/d3/shader/ShaderInit3D.ts
- src/layaAir/laya/trail/trail3D/TrailRenderer.ts

</details>



This document covers the 3D scene management, camera systems, and component architecture in LayaAir. It focuses on:
- **Scene3D**: The container for all 3D content, managing lighting, environment, and rendering coordination.
- **Camera**: Viewport management, projection matrices, and culling operations.
- **Sprite3D and Component Architecture**: The base 3D node class (`Sprite3D`) and renderable component hierarchies (`BaseRender`, `MeshRenderer`, `SkinnedMeshRenderer`, `SimpleSkinnedMeshRenderer`).
- **Specialized Renderers**: UI3D and PixelLineRenderer implementations.
- **Light Management**: Light components (`LightSprite`, light queues, and shadowing).
- **Spatial Acceleration Structures**: `SceneRenderManager` and spatial optimization.

---

## Scene3D Container Architecture

`Scene3D` is the root container for all 3D content in LayaAir. It extends `Sprite` (the 2D display object) [src/layaAir/laya/d3/core/scene/Scene3D.ts:68](), allowing 3D scenes to be embedded directly inside the 2D display list. The scene manages lighting, environment settings, physics simulations, and coordinates rendering through specialized subsystems.

### Scene3D Core Class Structure

```mermaid
classDiagram
    class Node {
        +_children: Node[]
        +_parent: Node
        +name: string
    }
    
    class Sprite {
        +_displayedInStage: boolean
    }
    
    class Scene3D {
        +fogMode: FogMode
        +ambientMode: AmbientMode
        +_sceneRenderManager: SceneRenderManager
        +_volumeManager: VolumeManager
        +_skyRenderer: SkyRenderer
        +_physicsManager: IPhysicsManager
        +_componentDriver: ComponentDriver
        +_update(): void
        +_prepareSceneToRender(): void
        +_addRenderObject(render): void
        +_removeRenderObject(render): void
    }
    
    class SceneRenderManager {
        +list: BaseRender[]
        +renderUpdate(): void
        +addMotionObject(render): void
    }
    
    class VolumeManager {
        +reflectionProbeManager
        +volumetricGIManager
        +reCaculateAllRenderObjects(): void
    }
    
    class ComponentDriver {
        +callStart(): void
        +callUpdate(): void
        +callLateUpdate(): void
    }
    
    Node <|-- Sprite
    Sprite <|-- Scene3D
    Scene3D --> SceneRenderManager : "_sceneRenderManager"
    Scene3D --> VolumeManager : "_volumeManager"
    Scene3D --> ComponentDriver : "_componentDriver"
```

**Key Scene3D Responsibilities:**

| Subsystem | Property / Class | Purpose |
|-----------|------------------|---------|
| Render Management | `_sceneRenderManager` [src/layaAir/laya/d3/core/scene/Scene3D.ts:33]() | Tracks renderable objects and handles spatial sorting/visibility queries. |
| Volume System | `VolumeManager` [src/layaAir/laya/d3/core/scene/Scene3D.ts:34]() | Manages reflection probes [src/layaAir/laya/d3/core/scene/Scene3D.ts:37]() and volumetric GI [src/layaAir/laya/d3/core/scene/Scene3D.ts:55](). |
| Lighting | `LightQueue` / `AlternateLightQueue` [src/layaAir/laya/d3/core/scene/Scene3D.ts:16]() | Light categorization and sorting for shader uniform blocks. |
| Environment | `SkyRenderer` [src/layaAir/laya/d3/core/scene/Scene3D.ts:11]() | Renders sky geometry (skybox, dome, procedural skies). |
| Components | `ComponentDriver` [src/layaAir/laya/d3/core/scene/Scene3D.ts:31]() | Executes lifecycle updates (`onAwake`, `onUpdate`, etc.). |

Sources: [src/layaAir/laya/d3/core/scene/Scene3D.ts:1-175](), [src/layaAir/laya/display/Node.ts:1-100]()

---

## Camera System Architecture

The camera system provides viewpoint management, projection calculations, and culling control. `Camera` extends `BaseCamera` [src/layaAir/laya/d3/core/Camera.ts:135](), which inherits from `Sprite3D` [src/layaAir/laya/d3/core/BaseCamera.ts:21]().

### Camera Viewport, Projection, and Culling

```mermaid
flowchart TD
    Camera["Camera"] --> Transform["Transform3D (View Matrix)"]
    Camera --> Projection["Projection Matrix (FOV/Orthographic)"]
    Transform --> ViewProj["View-Projection Matrix"]
    Projection --> ViewProj
    ViewProj --> Frustum["BoundFrustum Extraction"]
    Frustum --> Culling["Frustum Culling against BaseRender Bounds"]
```

**Key Camera Capabilities:**
- **Viewports and Scissors:** Managed via `Viewport` and dynamic screen rect structures [src/layaAir/laya/d3/core/Camera.ts:141-143]().
- **Clear Flags:** `CameraClearFlags` support `SolidColor`, `Sky`, `DepthOnly`, `Nothing`, and `ColorOnly` [src/layaAir/laya/d3/core/Camera.ts:67-93]().
- **Off-Screen Rendering:** `Camera.drawRenderTextureByScene()` allows rendering a scene into a custom `RenderTexture` target [src/layaAir/laya/d3/core/Camera.ts:178-208]().

Sources: [src/layaAir/laya/d3/core/Camera.ts:1-210](), [src/layaAir/laya/d3/core/BaseCamera.ts:1-130]()

---

## 3D Component Architecture

`Sprite3D` is the base class for all 3D nodes in the scene graph [src/layaAir/laya/d3/core/Sprite3D.ts:33](). It manages hierarchical transformations via `Transform3D` [src/layaAir/laya/d3/core/Sprite3D.ts:117](), layer masks (`layer`) [src/layaAir/laya/d3/core/Sprite3D.ts:138](), and static flags (`isStatic`) [src/layaAir/laya/d3/core/Sprite3D.ts:157]().

### Renderable Components Hierarchy

The rendering architecture revolves around `BaseRender` and specialized renderer subclasses:

```mermaid
classDiagram
    class Component {
        +onAwake()
        +onUpdate()
    }
    
    class BaseRender {
        +sharedMaterial: Material
        +bounds: Bounds
        +_renderElements: RenderElement[]
        +renderUpdate(context): void
    }
    
    class MeshRenderer {
        +_mesh: Mesh
        +getMesh(): Mesh
    }
    
    class SkinnedMeshRenderer {
        +bones: Sprite3D[]
        +rootBone: Sprite3D
        +localBounds: Bounds
    }
    
    class SimpleSkinnedMeshRenderer {
        +simpleAnimatorTexture: Texture2D
        +_computeSkinnedData(): void
    }
    
    Component <|-- BaseRender
    BaseRender <|-- MeshRenderer
    MeshRenderer <|-- SkinnedMeshRenderer
    SkinnedMeshRenderer <|-- SimpleSkinnedMeshRenderer
```

- **MeshRenderer:** Renders static or dynamic meshes via `MeshFilter` and creates `SubMeshRenderElement` instances [src/layaAir/laya/d3/core/MeshRenderer.ts:30-80]().
- **SkinnedMeshRenderer:** Handles bone-based skeletal animation, updating matrix palettes (`u_Bones`) through `SkinRenderElement` [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:29-183]().
- **SimpleSkinnedMeshRenderer:** Optimizes skeletal animation by sampling animation frames from a texture (`simpleAnimatorTexture`) on the GPU, avoiding CPU skinning overhead [src/layaAir/laya/d3/core/SimpleSkinnedMeshRenderer.ts:17-134]().

Sources: [src/layaAir/laya/d3/core/render/BaseRender.ts:72-172](), [src/layaAir/laya/d3/core/MeshRenderer.ts:30-81](), [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:29-183](), [src/layaAir/laya/d3/core/SimpleSkinnedMeshRenderer.ts:17-134]()

---

## Specialized Renderers: UI3D and PixelLineRenderer

### UI3D Component
`UI3D` bridges 2D UI hierarchies (`Sprite` nodes) into 3D scenes by rendering the 2D display tree into an offscreen `RenderTexture2D` and projecting it onto a 3D plane or quad geometry (`UI3DGeometry`) [src/layaAir/laya/d3/core/UI3D/UI3D.ts:128-142](). It also handles raycast hit-testing against the 3D surface to dispatch interactive UI events.

### PixelLineRenderer
`PixelLineRenderer` extends `BaseRender` to render lightweight 3D line segments [src/layaAir/laya/d3/core/pixelLine/PixelLineRenderer.ts:25](). It utilizes `PixelLineFilter` to manage vertex buffers and supports dynamic line count adjustments (`maxLineCount`, `lineCount`) [src/layaAir/laya/d3/core/pixelLine/PixelLineRenderer.ts:86-103]().

Sources: [src/layaAir/laya/d3/core/UI3D/UI3D.ts:128-199](), [src/layaAir/laya/d3/core/pixelLine/PixelLineRenderer.ts:25-130]()

---

## Light Management

Lights in LayaAir are implemented as components (`DirectionLightCom`, `PointLightCom`, `SpotLightCom`) attached to `Sprite3D` nodes [src/layaAir/laya/d3/core/scene/Scene3D.ts:23-25]().

- **Light Queues:** `LightQueue` and `AlternateLightQueue` aggregate active scene lights and batch their uniforms into global shader buffers [src/layaAir/laya/d3/core/scene/Scene3D.ts:16]().
- **Shadow Mapping:** Coordinated via `ShadowCasterPass`, managing cascade shadow maps, shadow intensity, and depth passes [src/layaAir/laya/d3/core/scene/Scene3D.ts:20]().

Sources: [src/layaAir/laya/d3/core/scene/Scene3D.ts:15-25](), [src/layaAir/laya/d3/core/scene/Scene3D.ts:71-92]()

---

## Spatial Acceleration Structures

To optimize frustum culling and rendering queries, `Scene3D` delegates spatial tracking to `SceneRenderManager` [src/layaAir/laya/d3/core/scene/Scene3D.ts:33](). 

- **Render Object Registration:** When components are enabled, they register with the scene via `_addRenderObject()` [src/layaAir/laya/d3/core/pixelLine/PixelLineRenderer.ts:113]().
- **Dynamic Culling:** During the rendering frame loop, `SceneRenderManager` iterates through active renderers, testing their bounding boxes (`Bounds`) against the active camera's `BoundFrustum`.

Sources: [src/layaAir/laya/d3/core/scene/Scene3D.ts:32-33](), [src/layaAir/laya/d3/core/render/BaseRender.ts:170-174]()

---

# Page: 3D Rendering Pipeline and Materials

# 3D Rendering Pipeline and Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/DriverCommon/RenderQuickSort.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXBaseRenderNode.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/3DRenderPass/GLESRenderElement3D.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESGeometryUpdateBatch.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESRenderDeviceFactory.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESRenderGeometryElement.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESVertexBuffer.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/3D/I3DRenderModuleData.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTBaseRenderNode.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebBaseRenderNode.ts
- src/layaAir/laya/d3/component/HLOD/HLOD.ts
- src/layaAir/laya/d3/component/HLOD/HLODBatchMesh.ts
- src/layaAir/laya/d3/component/HLOD/HLODRender.ts
- src/layaAir/laya/d3/component/HLOD/HLODUtil.ts
- src/layaAir/laya/d3/component/LODGroup.ts
- src/layaAir/laya/d3/core/material/BlinnPhongMaterial.ts
- src/layaAir/laya/d3/core/material/EffectMaterial.ts
- src/layaAir/laya/d3/core/material/ExtendTerrainMaterial.ts
- src/layaAir/laya/d3/core/material/SkyBoxMaterial.ts
- src/layaAir/laya/d3/core/material/SkyProceduralMaterial.ts
- src/layaAir/laya/d3/core/material/UnlitMaterial.ts
- src/layaAir/laya/d3/core/render/RenderContext3D.ts
- src/layaAir/laya/d3/core/render/RenderElement.ts
- src/layaAir/laya/d3/core/render/SubMeshRenderElement.ts
- src/layaAir/laya/d3/core/render/command/BlitFrameBufferCMD.ts
- src/layaAir/laya/d3/core/render/command/BlitScreenQuadCMD.ts
- src/layaAir/laya/d3/core/render/command/Command.ts
- src/layaAir/laya/d3/core/render/command/CommandBuffer.ts
- src/layaAir/laya/d3/core/render/command/DrawMeshCMD.ts
- src/layaAir/laya/d3/core/render/command/DrawMeshInstancedCMD.ts
- src/layaAir/laya/d3/core/render/command/DrawRenderCMD.ts
- src/layaAir/laya/d3/core/render/command/SetGlobalShaderDataCMD.ts
- src/layaAir/laya/d3/core/render/command/SetRenderTargetCMD.ts
- src/layaAir/laya/d3/core/render/command/SetShaderDataCMD.ts
- src/layaAir/laya/d3/graphics/SubMeshInstanceBatch.ts
- src/layaAir/laya/d3/graphics/VertexBuffer3D.ts
- src/layaAir/laya/d3/loaders/LoadModelV04.ts
- src/layaAir/laya/d3/loaders/LoadModelV05.ts
- src/layaAir/laya/d3/loaders/MeshReader.ts
- src/layaAir/laya/d3/resource/models/Mesh.ts
- src/layaAir/laya/d3/resource/models/PrimitiveMesh.ts
- src/layaAir/laya/d3/resource/models/SkyBox.ts
- src/layaAir/laya/d3/resource/models/SkyDome.ts
- src/layaAir/laya/d3/resource/models/SkyRenderer.ts
- src/layaAir/laya/d3/resource/models/SubMesh.ts
- src/samples/3d/LayaAir3D_Advance/LodDemo.ts
- src/samples/3d/LayaAir3D_Lighting/MultiLight.ts
- src/samples/3d/LayaAir3D_Lighting/VolumetricGIDemo.ts
- src/samples/3d/LayaAir3D_Scene3D/FogDemo.ts
- src/samples/3d/common/Tool.ts
- tests/geometry-index-format.mjs
- tests/geometry-update-batch.mjs
- tests/render-element-batch.mjs

</details>



## Purpose and Scope

This page documents the 3D rendering pipeline in LayaAir, focusing on how renderable objects are prepared for rendering through the `BaseRender` component system, how `RenderElement` instances are created and managed, how command buffers (`CommandBuffer`) handle procedural drawing commands, and how the material system integrates with renderers. This covers the middle layer between scene graph management (see Scene3D, Camera, and Component Architecture) and the shader/lighting systems (see Shader System, PBR, and Clustered Lighting).

**Key Topics:**
- `BaseRender` component and its concrete implementations.
- `RenderElement` creation, architecture, and lifecycle.
- Command buffer command execution (`CommandBuffer`, `DrawMeshCMD`, `DrawMeshInstancedCMD`, `BlitScreenQuadCMD`).
- Material system architecture (`Material`, `BlinnPhongMaterial`, `UnlitMaterial`, `EffectMaterial`).
- Mesh and SubMesh geometry structures (`Mesh`, `SubMesh`).
- Static, dynamic, and GPU-instanced batching.
- LOD (`LODGroup`) and HLOD management.
- Complete data flow of renderable objects through the pipeline from component creation to GPU submission.

---

## BaseRender Component System

### Overview

`BaseRender` is the base class for all 3D renderers in LayaAir. It acts as a bridge between the scene graph (`Sprite3D` nodes) and the low-level rendering system. Every renderable object in a 3D scene must have a `BaseRender`-derived component attached.

Title: BaseRender Hierarchy and Responsibilities
```mermaid
graph TB
    Component["Component"] -- "Inherits" --> BaseRender["BaseRender"]
    subgraph "BaseRender Responsibilities"
        BaseRender -- "Manages" --> MaterialMgmt["Material Management"]
        BaseRender -- "Creates" --> RenderElemCreation["RenderElement Creation"]
        BaseRender -- "Calculates" --> BoundsCalc["Bounds Calculation"]
    end
    BaseRender -- "Subclass" --> MeshRenderer["MeshRenderer"]
    BaseRender -- "Subclass" --> SkinnedMeshRenderer["SkinnedMeshRenderer"]
    SkinnedMeshRenderer -- "Subclass" --> SimpleSkinnedMeshRenderer["SimpleSkinnedMeshRenderer"]
    BaseRender -- "Subclass" --> HLODRender["HLODRender"]
    
    BaseRender -. "Uses" .-> IBaseRenderNode["IBaseRenderNode"]
    BaseRender -. "Owns" .-> RenderElements["RenderElement[]"]
    BaseRender -. "References" .-> Materials["Material[]"]
```
Sources: [src/layaAir/laya/d3/core/render/BaseRender.ts:72-72](), [src/layaAir/laya/d3/core/MeshRenderer.ts:30-30](), [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:29-29](), [src/layaAir/laya/d3/core/SimpleSkinnedMeshRenderer.ts:17-17](), [src/layaAir/laya/d3/component/HLOD/HLODRender.ts:10-10]()

### Core Responsibilities

The `BaseRender` class manages several critical aspects:

| Responsibility | Description | Key Properties/Methods |
|---------------|-------------|----------------------|
| **Material Management** | Stores and manages materials for rendering | `_sharedMaterials`, `sharedMaterial`, `sharedMaterials` [src/layaAir/laya/d3/core/render/BaseRender.ts:175-175]() |
| **RenderElement Creation** | Creates and maintains rendering primitives | `_renderElements`, `_createRenderElement()`, `_setRenderElements()` [src/layaAir/laya/d3/core/render/BaseRender.ts:192-205]() |
| **Bounds Calculation** | Calculates and maintains bounding volumes | `bounds`, `_bounds`, `_onBoundsChange()` [src/layaAir/laya/d3/core/render/BaseRender.ts:233-245]() |
| **Batching Support** | Flags for static/dynamic batching | `RenderBitFlag` enum (Batch, InstanceBatch, VertexMergeBatch) [src/layaAir/laya/d3/core/render/BaseRender.ts:32-37]() |

Sources: [src/layaAir/laya/d3/core/render/BaseRender.ts:72-250]()

---

## Geometry: Mesh and SubMesh

Geometry in LayaAir is structured into `Mesh` templates containing one or more `SubMesh` objects.

### Mesh Class
A `Mesh` represents the complete 3D model data, including vertex buffers (`VertexBuffer3D`) and index buffers (`IndexBuffer3D`) [src/layaAir/laya/d3/resource/models/Mesh.ts:96-98]().
- **Vertex Count**: Total vertices in the mesh (`vertexCount`) [src/layaAir/laya/d3/resource/models/Mesh.ts:138-140]().
- **Buffer State**: Manages the VAO/Buffer bindings via `_bufferState` [src/layaAir/laya/d3/resource/models/Mesh.ts:82-82]().
- **Morph Targets**: Supports vertex animation via `morphTargetData` [src/layaAir/laya/d3/resource/models/Mesh.ts:118-118]().
- **Instance Buffers**: Supports GPU instancing with specific vertex buffers for world matrices and lightmaps [src/layaAir/laya/d3/resource/models/Mesh.ts:88-92]().

### SubMesh Class
A `SubMesh` is a subset of a `Mesh` that can be rendered with a single material. It inherits from `GeometryElement` [src/layaAir/laya/d3/resource/models/SubMesh.ts:19-19]().
- **Index Range**: Defines the start and count of indices within the parent Mesh's index buffer using `_setIndexRange()` [src/layaAir/laya/d3/resource/models/SubMesh.ts:78-89]().
- **Bone Indices**: Stores bone data (`_boneIndicesList`) for skinned mesh rendering [src/layaAir/laya/d3/resource/models/SubMesh.ts:28-32]().
- **Render Params**: Updates draw call parameters via `_updateRenderParams()` and `setDrawElemenParams()` [src/layaAir/laya/d3/resource/models/SubMesh.ts:113-136]().

Sources: [src/layaAir/laya/d3/resource/models/Mesh.ts:47-148](), [src/layaAir/laya/d3/resource/models/SubMesh.ts:19-73]()

---

## RenderElement Creation and Management

### RenderElement Architecture

A `RenderElement` represents a single drawable primitive. It encapsulates geometry, material, and transform, mapping to an underlying `IRenderElement3D` object [src/layaAir/laya/d3/core/render/RenderElement.ts:14-19]().

Title: RenderElement Structure
```mermaid
graph TB
    RenderElement["RenderElement"] -- "Base for" --> SubMeshRenderElement["SubMeshRenderElement"]
    RenderElement -- "Base for" --> InstanceRenderElement["InstanceRenderElement"]
    RenderElement -- "Base for" --> SkinRenderElement["SkinRenderElement"]
    RenderElement -- "Base for" --> SkyRenderElement["SkyRenderElement"]
    
    RenderElement -- "Wraps" --> IRenderElement3D["IRenderElement3D"]
    RenderElement -- "Holds" --> Material["Material"]
    RenderElement -- "Holds" --> GeometryElement["GeometryElement"]
    RenderElement -- "Holds" --> Transform3D["Transform3D"]
    
    SubMeshRenderElement -- "Implements" --> StaticDynamicBatching["Static/Dynamic Batching"]
    InstanceRenderElement -- "Implements" --> GPUInstancing["GPU Instancing"]
    SkinRenderElement -- "Implements" --> SkinnedMeshData["Skinned Mesh Data"]
```
Sources: [src/layaAir/laya/d3/core/render/RenderElement.ts:14-115](), [src/layaAir/laya/d3/core/render/SubMeshRenderElement.ts:13-13](), [src/layaAir/laya/d3/core/render/InstanceRenderElement.ts:15-15](), [src/layaAir/laya/d3/core/render/SkinRenderElement.ts:12-12](), [src/layaAir/laya/d3/core/render/SkyRenderElement.ts:11-11]()

### Batching and Optimization

LayaAir uses several batching strategies to reduce draw calls:

1.  **Instance Batching**: Managed by `InstanceBatchManager`. It groups multiple `RenderElement` objects using the same material and mesh into a single `InstanceRenderElement` [src/layaAir/laya/d3/graphics/Batch/InstanceBatchManager.ts:14-30]().
2.  **Static Batching**: `SubMeshRenderElement` supports static batching through `staticBatchElementList`, allowing multiple submeshes to be combined into a single draw call [src/layaAir/laya/d3/core/render/SubMeshRenderElement.ts:18-22]().
3.  **Dynamic Batching**: `SubMeshRenderElement` supports dynamic batching flags and maintains lists for vertex batching via `vertexBatchElementList` [src/layaAir/laya/d3/core/render/SubMeshRenderElement.ts:30-32]().
4.  **Instanced Drawing Commands**: `DrawMeshInstancedCMD` allows manual creation of instanced draw calls through a command buffer [src/layaAir/laya/d3/core/render/command/DrawMeshInstancedCMD.ts:28-60]().

---

## CommandBuffer Commands

The `CommandBuffer` class allows developers to inject custom rendering and post-processing commands into the camera execution pipeline [src/layaAir/laya/d3/core/render/command/CommandBuffer.ts:34-38](). 

### Key Command Classes

| Command Class | Purpose | Implementation Details |
|--------------|---------|-------------------------|
| `DrawMeshCMD` | Draws a single `Mesh` with a given transform matrix and `Material` | Uses an internal `MeshRenderer` and temporary `Transform3D` to build `DrawNodeCMDData` [src/layaAir/laya/d3/core/render/command/DrawMeshCMD.ts:19-89]() |
| `DrawMeshInstancedCMD` | Draws multiple instances of a mesh with hardware instancing | Allocates a dynamic instance world matrix buffer (`_instanceWorldMatrixBuffer`) using `VertexMesh.instanceWorldMatrixDeclaration` [src/layaAir/laya/d3/core/render/command/DrawMeshInstancedCMD.ts:28-131]() |
| `BlitScreenQuadCMD` | Renders a full-screen quad from a source texture to a destination render texture | Uses `ScreenQuad` geometry and applies offset/scale transformations (`u_OffsetScale`) via `BlitQuadCMDData` [src/layaAir/laya/d3/core/render/command/BlitScreenQuadCMD.ts:25-88]() |
| `SetShaderDataCMD` / `SetGlobalShaderDataCMD` | Sets uniform values or textures globally or on specific shader data blocks | Pushes uniform state changes to the command queue for execution during `_apply()` [src/layaAir/laya/d3/core/render/command/CommandBuffer.ts:130-178]() |

Sources: [src/layaAir/laya/d3/core/render/command/CommandBuffer.ts:34-184](), [src/layaAir/laya/d3/core/render/command/DrawMeshCMD.ts:19-147](), [src/layaAir/laya/d3/core/render/command/DrawMeshInstancedCMD.ts:28-131](), [src/layaAir/laya/d3/core/render/command/BlitScreenQuadCMD.ts:25-88]()

---

## Material System

### Material Class Hierarchy

The material system uses a hierarchical approach to define surface properties, shaders, and rendering states.

| Class | Purpose | Key Properties |
| :--- | :--- | :--- |
| `Material` | Base resource class for all materials | `renderQueue`, `_shaderValues`, `shader` [src/layaAir/laya/resource/Material.ts:20-40]() |
| `BlinnPhongMaterial` | Classic specular/diffuse lighting model | `albedoColor`, `albedoTexture`, `materialSpecular`, `shininess` [src/layaAir/laya/d3/core/material/BlinnPhongMaterial.ts:15-112]() |
| `UnlitMaterial` | Unlit shader for simple colored or textured surfaces | `albedoColor`, `albedoTexture`, `tilingOffset` [src/layaAir/laya/d3/core/material/UnlitMaterial.ts:13-37]() |
| `EffectMaterial` | Optimized material for particle systems and visual effects | `color`, `texture`, `srcBlend`, `dstBlend` [src/layaAir/laya/d3/core/material/EffectMaterial.ts:14-40]() |

### Render Modes and Queues
Materials define transparency, depth testing, and blending behavior via `renderMode`:
- **RENDERMODE_OPAQUE**: Queue 2000, depth write enabled, blending disabled [src/layaAir/laya/d3/core/material/BlinnPhongMaterial.ts:120-127]().
- **RENDERMODE_CUTOUT**: Alpha testing enabled, Queue 2450 [src/layaAir/laya/d3/core/material/BlinnPhongMaterial.ts:128-135]().
- **RENDERMODE_TRANSPARENT**: Alpha blending enabled, Queue 3000, depth write disabled [src/layaAir/laya/d3/core/material/BlinnPhongMaterial.ts:136-145]().

Sources: [src/layaAir/laya/resource/Material.ts:1-50](), [src/layaAir/laya/d3/core/material/BlinnPhongMaterial.ts:15-145](), [src/layaAir/laya/d3/core/material/UnlitMaterial.ts:13-50](), [src/layaAir/laya/d3/core/material/EffectMaterial.ts:14-60]()

---

## LOD and HLOD

The engine provides spatial optimization structures to reduce rendering overhead for complex scenes:
- **LODGroup**: Component attached to `Sprite3D` nodes to manage multiple level-of-detail (`LODInfo`) tiers based on screen-space culling rate or distance [src/layaAir/laya/d3/component/LODGroup.ts:19-174](). Renders nodes update their `visibalRangeBit` flags to `VisibalRangeFlag.LOD` [src/layaAir/laya/d3/component/LODGroup.ts:125-125]().
- **HLOD**: Hierarchical LOD system (`HLOD`, `HLODRender`, `HLODBatchMesh`) aggregates distant sub-objects into single combined meshes and materials to minimize active draw calls across expansive environments.

Sources: [src/layaAir/laya/d3/component/LODGroup.ts:1-205](), [src/layaAir/laya/d3/component/HLOD/HLOD.ts:10-40]()

---

## 3D Rendering Pipeline Flow

The rendering process is orchestrated through `RenderContext3D` and driver-level implementations.

Title: 3D Render Pipeline Flow (Code Entities)
```mermaid
sequenceDiagram
    participant Cam as "Camera"
    participant Scene as "Scene3D"
    participant Context as "RenderContext3D"
    participant DriverContext as "IRenderContext3D"
    participant DriverElem as "IRenderElement3D"

    Cam->>Scene: "drawRenderTextureByScene()"
    Scene->>Context: "prepareRender(context)"
    loop For Each RenderElement
        Context->>DriverElem: "drawRenderElement(element)"
        DriverElem->>DriverContext: "drawRenderElementOne(renderelemt)"
        Note over DriverContext: "gl.drawElements() or gl.drawArrays()"
    end
```
Sources: [src/layaAir/laya/d3/core/Camera.ts:148-178](), [src/layaAir/laya/d3/core/render/RenderContext3D.ts:19-43](), [src/layaAir/laya/d3/core/render/RenderContext3D.ts:194-206](), [src/layaAir/laya/d3/resource/models/SubMesh.ts:104-107]()

### Key Pipeline Steps:
1.  **Preparation**: `RenderContext3D` configures the `IRenderContext3D` with camera data, scene data, and viewport settings [src/layaAir/laya/d3/core/render/RenderContext3D.ts:60-152]().
2.  **Geometry Upload**: `SubMesh._prepareRender` ensures vertex data is uploaded to the GPU via `_mesh._uploadVerticesData()` [src/layaAir/laya/d3/resource/models/SubMesh.ts:104-107]().
3.  **Submission**: `RenderContext3D.drawRenderElement` triggers the underlying driver to execute the draw call for a specific `IRenderElement3D` [src/layaAir/laya/d3/core/render/RenderContext3D.ts:204-206]().
4.  **Skinned Animation**: `SkinnedMeshRenderer` updates bone matrices and uploads them to the shader as `u_Bones` before rendering [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:35-47]().
5.  **Sky Rendering**: `SkyRenderer` handles the background rendering using `SkyBox` or `SkyDome` geometry and specialized sky materials [src/layaAir/laya/d3/resource/models/SkyRenderer.ts:140-145]().

Sources: [src/layaAir/laya/d3/core/render/RenderContext3D.ts:1-210](), [src/layaAir/laya/d3/resource/models/SubMesh.ts:100-136](), [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:29-80](), [src/layaAir/laya/d3/resource/models/SkyRenderer.ts:135-172]()

---

# Page: Shader System, PBR, and Clustered Lighting

# Shader System, PBR, and Clustered Lighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/CommandUniformMap.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/ComputeShader/ComputeCommandBuffer.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/ComputeShader/ComputeShader.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/ComputeShader/IComputeContext.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/ComputeShader/IComputeShader.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/IRenderDeviceFactory.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/ShaderData.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/UniformBufferManager/UniformBufferBlock.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/UniformBufferManager/UniformBufferCluster.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/UniformBufferManager/UniformBufferManager.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESCommandUniformMap.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/compute/GLESComputeContext.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/compute/GLESComputeShaderInstance.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/compute/GLESDeviceBuffer.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLCommandUniformMap.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLSubUniformBuffer.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLUniformBufferManager.ts
- src/layaAir/laya/RenderEngine/RenderShader/GLSLCodeGenerator.ts
- src/layaAir/laya/RenderEngine/RenderShader/Shader3D.ts
- src/layaAir/laya/RenderEngine/RenderShader/ShaderPass.ts
- src/layaAir/laya/RenderEngine/RenderShader/ShaderVariantCollection.ts
- src/layaAir/laya/RenderEngine/RenderShader/SubShader.ts
- src/layaAir/laya/RenderEngine/RenderShader/VertexMesh.ts
- src/layaAir/laya/d3/core/material/PBRMaterial.ts
- src/layaAir/laya/d3/core/scene/Scene3DShaderDeclaration.ts
- src/layaAir/laya/d3/graphics/DeviceBuffer.ts
- src/layaAir/laya/d3/shader/blinnphong/BlinnPhong.fs
- src/layaAir/laya/d3/shader/blinnphong/BlinnPhongFrag.glsl
- src/layaAir/laya/d3/shader/blinnphong/BlinnPhongShaderInit.ts
- src/layaAir/laya/d3/shader/blinnphong/BlinnPhongVertex.glsl
- src/layaAir/laya/d3/shader/common/SceneCommon.glsl
- src/layaAir/laya/d3/shader/common/ShadingFrag.glsl
- src/layaAir/laya/d3/shader/common/ShadingVertex.glsl
- src/layaAir/laya/d3/shader/common/Sprite3DCommon.glsl
- src/layaAir/laya/d3/shader/common/Sprite3DFrag.glsl
- src/layaAir/laya/d3/shader/common/Sprite3DVertex.glsl
- src/layaAir/laya/d3/shader/common/VertexCommon.glsl
- src/layaAir/laya/d3/shader/depth/BlinnPhongDepth.fs
- src/layaAir/laya/d3/shader/depth/Depth.vs
- src/layaAir/laya/d3/shader/depth/DepthVertex.glsl
- src/layaAir/laya/d3/shader/depth/PBRDepth.fs
- src/layaAir/laya/d3/shader/depth/UnlitDepth.fs
- src/layaAir/laya/d3/shader/files/PBRLibs/PBRCore.glsl
- src/layaAir/laya/d3/shader/lighting/Lighting.glsl
- src/layaAir/laya/d3/shader/lighting/globalIllumination.glsl
- src/layaAir/laya/d3/shader/lightingmode/BlinnPhongLighting.glsl
- src/layaAir/laya/d3/shader/lightingmode/PBRLighting.glsl
- src/layaAir/laya/d3/shader/pbr/BRDF.glsl
- src/layaAir/laya/d3/shader/pbr/PBRDefaultDFG.ts
- src/layaAir/laya/d3/shader/pbr/PBRShaderLib.ts
- src/layaAir/laya/d3/shader/pbr/PBRStandardShaderInit.ts
- src/layaAir/laya/d3/shader/pbr/pbrFrag.glsl
- src/layaAir/laya/d3/shader/pbr/pbrGI.glsl
- src/layaAir/laya/d3/shader/pbr/pbrMetallicFrag.glsl
- src/layaAir/laya/d3/shader/pbr/pbrStandard.fs
- src/layaAir/laya/d3/shader/pbr/pbrVertex.glsl
- src/layaAir/laya/d3/shader/unlit/UnlitShaderInit.ts
- src/layaAir/laya/gltf/shader/glTFPBRDepth.fs
- src/layaAir/laya/gltf/shader/glTFPBRDepth.vs
- src/layaAir/laya/loaders/ShaderLoader.ts
- src/layaAir/laya/loaders/ShaderParser.ts
- src/layaAir/laya/resource/Material.ts
- src/layaAir/laya/webgl/utils/ShaderCompile.ts
- src/layaAir/laya/webgl/utils/ShaderCompileDefineBase.ts
- src/samples/3d/LayaAir3D_PostProcess/CustomPostProcess_VolumeticLIghtScattering.ts
- src/samples/3d/LayaAir3D_PostProcess/VolumeticLightScattering/AddBlitFS.fs
- src/samples/3d/LayaAir3D_PostProcess/VolumeticLightScattering/FarBlitScreen.vs
- src/samples/3d/LayaAir3D_PostProcess/VolumeticLightScattering/GodRays.ts
- src/samples/3d/LayaAir3D_PostProcess/VolumeticLightScattering/OcBlitFS.fs
- src/samples/3d/LayaAir3D_PostProcess/VolumeticLightScattering/ScallerBlitFS.fs

</details>



This document covers LayaAir's shader system architecture, shader compilation and code generation pipelines (`Shader3D`, `ShaderPass`, `GLSLCodeGenerator`), the Physically-Based Rendering (PBR) material system (`PBRMaterial`, `PBRStandardShaderInit`), GLSL shader libraries (`PBRCore.glsl`, `pbrGI.glsl`, `PBRLighting.glsl`), and the clustered lighting system that optimizes multi-light evaluation per fragment.

For information about shadow mapping and frustum culling, see page 6.4. For general 3D rendering pipeline architecture, see page 6.2.

---

## Shader System Architecture and Compilation

The shader system in LayaAir is anchored by `Shader3D` [src/layaAir/laya/RenderEngine/RenderShader/Shader3D.ts:48](), which registers shaders, defines, and global include libraries. Shader compilation is handled by `ShaderCompile` [src/layaAir/laya/webgl/utils/ShaderCompile.ts:96]() parsing GLSL source trees (`ShaderNode`), while `ShaderPass` [src/layaAir/laya/RenderEngine/RenderShader/ShaderPass.ts:18]() manages pipeline modes, render states, and caching of compiled `IShaderInstance` objects per variant. `GLSLCodeGenerator` [src/layaAir/laya/RenderEngine/RenderShader/GLSLCodeGenerator.ts:15]() generates target-specific GLSL (handling WebGL 1/2, GLES3 precision qualifiers, attributes, and Uniform Block Objects / UBOs).

### Shader System Code Entity Relationship

The following diagram bridges natural language subsystem concepts to actual code classes and functions across the rendering and shader pipeline:

```mermaid
graph TB
    subgraph "Initialization & Registration"
        ShaderInit3D["ShaderInit3D"]
        Shader3D["Shader3D.add()"]
        ShaderCompile["ShaderCompile.addInclude()"]
    end

    subgraph "Shader Structure & Passes"
        SubShader["SubShader"]
        ShaderPass["ShaderPass.withCompile()"]
        ShaderInstance["IShaderInstance (renderDeviceFactory)"]
    end

    subgraph "Code Generation & UBOs"
        GLSLGen["GLSLCodeGenerator.GLSLLanguageProcess3D()"]
        UniformString["glslUniformString()"]
        StripDecl["stripRegisteredUniformDeclarations()"]
    end

    ShaderInit3D --> Shader3D
    Shader3D --> ShaderCompile
    Shader3D --> SubShader
    SubShader --> ShaderPass
    ShaderPass --> ShaderInstance
    ShaderPass --> GLSLGen
    GLSLGen --> UniformString
    GLSLGen --> StripDecl
```

**Sources:** [src/layaAir/laya/RenderEngine/RenderShader/Shader3D.ts:187-189](), [src/layaAir/laya/webgl/utils/ShaderCompile.ts:105-120](), [src/layaAir/laya/RenderEngine/RenderShader/ShaderPass.ts:114-145](), [src/layaAir/laya/RenderEngine/RenderShader/GLSLCodeGenerator.ts:15-102]()

### Shader Pass Variant Caching and Compilation Flow

When a material requires a shader for specific macro combinations, `ShaderPass.withCompile()` checks the shader cache or creates a new `IShaderInstance` via `ShaderPass.createShaderInstance()` [src/layaAir/laya/RenderEngine/RenderShader/ShaderPass.ts:92-108]().

```mermaid
flowchart TD
    Call["ShaderPass.withCompile(compileDefine, is2D, mrtTargetCount)"] --> CheckCache["moduleData.getCacheShader(compileDefine)"]
    CheckCache --> Found{Cache Hit?}
    Found -- Yes --> ReturnShader["Return IShaderInstance"]
    Found -- No --> CreateInstance["ShaderPass.createShaderInstance()"]
    CreateInstance --> GetNames["Shader3D._getNamesByDefineData()"]
    GetNames --> CreateDev["LayaGL.renderDeviceFactory.createShaderInstance()"]
    CreateDev --> SetCache["moduleData.setCacheShader()"]
    SetCache --> ReturnShader
```

**Sources:** [src/layaAir/laya/RenderEngine/RenderShader/ShaderPass.ts:92-145]()

---

## PBR Material System and Shader Implementation

The PBR material system provides physically-based rendering supporting both metallic and specular workflows, with advanced features such as Clear Coat, Anisotropy, Iridescence, Sheen, and Transmission.

### PBR Initialization and Material Properties

`PBRStandardShaderInit` initializes the `"PBR"` shader, setting up the uniform map (mapping uniform names to `ShaderDataType` such as colors, vectors, floats, and textures) and default values [src/layaAir/laya/d3/shader/pbr/PBRStandardShaderInit.ts:22-72](). It creates a `SubShader` and registers three passes: `"Forward"`, `"ShadowCaster"`, and `"DepthNormal"` [src/layaAir/laya/d3/shader/pbr/PBRStandardShaderInit.ts:77-81]().

`PBRMaterial` defines material-level shader defines and uniform property IDs [src/layaAir/laya/d3/core/material/PBRMaterial.ts:43-134]():

| Uniform Property ID | Shader Uniform Name | Type | Purpose |
|----------------|---------------------|------|---------|
| `ALBEDOTEXTURE` | `u_AlbedoTexture` | `Texture2D` | Base color map |
| `ALBEDOCOLOR` | `u_AlbedoColor` | `Color` | Base color tint |
| `NORMALTEXTURE` | `u_NormalTexture` | `Texture2D` | Tangent-space normal map |
| `SMOOTHNESS` | `u_Smoothness` | `Float` | Material smoothness (0-1) |
| `OCCLUSIONTEXTURE` | `u_OcclusionTexture` | `Texture2D` | Ambient occlusion map |
| `EMISSIONCOLOR` | `u_EmissionColor` | `Color` | Emission tint |
| `CLEARCOAT` | `u_ClearCoatFactor` | `Float` | Clear coat layer intensity |
| `ANISOTROPY` | `u_AnisotropyStrength` | `Float` | Anisotropic reflection strength |

**Sources:** [src/layaAir/laya/d3/shader/pbr/PBRStandardShaderInit.ts:22-82](), [src/layaAir/laya/d3/core/material/PBRMaterial.ts:74-134]()

### PBR Fragment and IBL Architecture

The PBR fragment pipeline coordinates surface input setup (`initSurfaceInputs`), pixel parameters extraction (`getPixelParams`), and lighting calculations (`PBRLighting`, `PBRGI`) [src/layaAir/laya/d3/shader/pbr/pbrStandard.fs:166-180](). 

`pbrGI.glsl` provides specialized Image-Based Lighting (IBL) functions for non-standard material features:

```mermaid
graph TB
    subgraph "pbrStandard.fs"
        Main["main()"] --> GetPixel["getPixelParams()"]
        GetPixel --> InitSurface["initSurfaceInputs()"]
        InitSurface --> Flow["PBR_Metallic_Flow()"]
    end

    subgraph "pbrFrag.glsl"
        Flow --> PixelInfo["getPixelInfo()"]
        PixelInfo --> Lighting["PBRLighting()"]
        PixelInfo --> GI["PBRGI()"]
    end

    subgraph "pbrGI.glsl"
        GI --> BaseIBL["baseIBL()"]
        GI --> AnisoIBL["anisotropyBentNormal()"]
        GI --> ClearCoat["clearCoatIBL()"]
        GI --> Trans["transmissionIBL()"]
        GI --> Sheen["sheenIBL()"]
    end
```

**Sources:** [src/layaAir/laya/d3/shader/pbr/pbrStandard.fs:166-180](), [src/layaAir/laya/d3/shader/pbr/pbrFrag.glsl:12-74](), [src/layaAir/laya/d3/shader/pbr/pbrGI.glsl:7-217]()

**Sources:** [src/layaAir/laya/d3/shader/pbr/PBRStandardShaderInit.ts:18-84](), [src/layaAir/laya/d3/core/material/PBRMaterial.ts:43-183](), [src/layaAir/laya/d3/shader/pbr/pbrStandard.fs:1-183](), [src/layaAir/laya/d3/shader/pbr/pbrFrag.glsl:1-144](), [src/layaAir/laya/d3/shader/pbr/pbrGI.glsl:1-282]()

---

## Clustered Lighting System

LayaAir implements a clustered lighting system to support efficient rendering of numerous point and spot lights. Instead of evaluating all lights against every object or full-screen tile in a heavy pre-pass, the view frustum is subdivided into a 3D grid of clusters.

### Clustered Lighting Data Flow in Shaders

In fragment shaders (`pbrFrag.glsl` [src/layaAir/laya/d3/shader/pbr/pbrFrag.glsl:96-98]() and `BlinnPhongFrag.glsl` [src/layaAir/laya/d3/shader/blinnphong/BlinnPhongFrag.glsl:56-58]()), `getClusterInfo` computes the cluster index from fragment window coordinates and position, returning an `ivec4` cluster structure containing light counts for point and spot lights.

```mermaid
flowchart TD
    Frag["Fragment Shader Execution (pbrFrag.glsl / BlinnPhongFrag.glsl)"] --> CheckType{Point or Spot Light Enabled?}
    CheckType -- Yes --> ClusterInfo["ivec4 clusterInfo = getClusterInfo(...)"]
    ClusterInfo --> LoopPoint["Iterate i from 0 to CalculateLightCount (< clusterInfo.x)"]
    LoopPoint --> EvalPoint["getPointLight(i, clusterInfo, positionWS)"]
    EvalPoint --> PBRLight["PBRLighting(surface, info, light)"]
    CheckType -- No --> DirLight["Evaluate Directional Lights"]
```

**Sources:** [src/layaAir/laya/d3/shader/pbr/pbrFrag.glsl:76-135](), [src/layaAir/laya/d3/shader/blinnphong/BlinnPhongFrag.glsl:29-96]()

**Sources:** [src/layaAir/laya/d3/shader/pbr/pbrFrag.glsl:76-144](), [src/layaAir/laya/d3/shader/blinnphong/BlinnPhongFrag.glsl:29-96]()

---

## Uniform Management and Shader Data Flow

Shader parameters and uniform bindings are managed via `ShaderData` and command uniform maps (`WebGLCommandUniformMap`, `GLESCommandUniformMap`). 

When `Config.matUseUBO` is enabled, `GLSLCodeGenerator.glslUniformString()` automatically groups eligible uniforms into Uniform Buffer Objects (UBOs) using `layout(std140)` blocks, while keeping non-block uniforms (such as textures or arrays unsupported by UBO blocks in certain environments) as standalone uniforms [src/layaAir/laya/RenderEngine/RenderShader/GLSLCodeGenerator.ts:49-101]().

**Sources:** [src/layaAir/laya/RenderEngine/RenderShader/GLSLCodeGenerator.ts:15-102](), [src/layaAir/laya/RenderEngine/RenderShader/Shader3D.ts:164-179]()

---

# Page: Shadow Mapping, Frustum Culling, and Post-Processing 3D

# Shadow Mapping, Frustum Culling, and Post-Processing 3D

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/DriverCommon/RenderCullUtil.ts
- src/layaAir/laya/RenderDriver/DriverCommon/RenderListQueue.ts
- src/layaAir/laya/RenderDriver/DriverDesign/3DRenderPass/IBatchModuleAgent.ts
- src/layaAir/laya/RenderDriver/DriverDesign/3DRenderPass/IRender3DCMD.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/IRenderTarget.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/InternalRenderTarget.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/3DRenderProcess/RTForwardAddClusterRP.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/3DRenderProcess/RTForwardAddRP.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/3DRenderProcess/RTRender3DProcess.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebForwardAddRP/WebForwardAddClusterRP.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebForwardAddRP/WebRender3DProcess.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebShadowRP/WebBaseSpotRP.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/BatchModule/WebGLInstanceRenderElement3D.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/BatchModule/WebGLMeshRenderBatchAgent.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGLRenderCMD/WebGL3DRenderCMD.ts
- src/layaAir/laya/RenderEngine/RenderShader/ShaderMRT.ts
- src/layaAir/laya/d3/core/light/ShadowUtils.ts
- src/layaAir/laya/d3/core/render/GBuffer.ts
- src/layaAir/laya/d3/core/render/InstanceRenderElement.ts
- src/layaAir/laya/d3/core/render/postProcessBase/PostProcess.ts
- src/layaAir/laya/d3/core/render/postProcessBase/PostProcessEffect.ts
- src/layaAir/laya/d3/depthMap/DepthPass.ts
- src/layaAir/laya/d3/graphics/Batch/InstanceBatchManager.ts
- src/layaAir/laya/d3/graphics/FrustumCulling.ts
- src/layaAir/laya/d3/math/BoundFrustum.ts
- src/layaAir/laya/d3/math/Plane.ts
- src/layaAir/laya/d3/postProcessEffect/GaussianDoF.ts
- src/layaAir/laya/d3/postProcessEffect/ScalableAO.ts
- src/layaAir/laya/d3/postProcessEffect/shader/GaussianDoF/CoC.fs
- src/layaAir/laya/d3/shader/common/GBuffer.glsl
- src/layaAir/laya/d3/shadowMap/ShadowCasterPass.ts
- src/layaAir/laya/d3/shadowMap/ShadowSliceData.ts
- src/samples/3d/LayaAir3D_Advance/CommandBuffer_BlurryGlass.ts
- src/samples/3d/LayaAir3D_Advance/CommandBuffer_Outline.ts
- src/samples/3d/LayaAir3D_Advance/SeparableSSS_RenderDemo.ts
- src/samples/3d/LayaAir3D_Animation3D/SimpleSkinAnimationInstance.ts
- src/samples/3d/LayaAir3D_MRT/MRTCustomDataMaterial.ts
- src/samples/3d/LayaAir3D_MRT/MRT_Camera.ts
- src/samples/3d/LayaAir3D_MRT/MRT_CommandBuffer.ts
- src/samples/3d/LayaAir3D_MRT/MRT_CustomLocation.ts
- src/samples/3d/LayaAir3D_Material/MaterialDemo.ts
- src/samples/3d/LayaAir3D_Mesh/ChangeMesh.ts
- src/samples/3d/LayaAir3D_Performance/DynamicBatchTest.ts
- src/samples/3d/LayaAir3D_PostProcess/BlurShader/BlurEffect.ts
- src/samples/3d/LayaAir3D_PostProcess/PostProcessBloom.ts
- src/samples/3d/LayaAir3D_PostProcess/PostProcess_AO.ts
- src/samples/3d/LayaAir3D_PostProcess/PostProcess_Edge/EdgeEffect.ts
- src/samples/3d/LayaAir3D_Script/ScriptDemo.ts

</details>



This page details the high-performance 3D rendering optimizations and visual enhancement systems in LayaAir. It covers the shadow generation pipeline, geometric culling algorithms, render list queues, depth/GBuffer passes, and the flexible post-processing architecture used to achieve cinematic effects.

## Shadow Mapping Architecture

The shadow system in LayaAir is managed primarily by `ShadowCasterPass`, which handles depth map generation for directional, spot, and point lights.

### ShadowCasterPass and Uniform Management
The `ShadowCasterPass` class orchestrates the shadow rendering pipeline. It initializes a `ShadowUniformMap` via `LayaGL.renderDeviceFactory.createGlobalUniformMap` to communicate shadow data (matrices, split spheres, and bias) to the GPU.

```mermaid
graph TD
    subgraph "Code Entity Space: Shadow Culling and Passes"
        SCP["ShadowCasterPass"]
        SUM["ShadowUniformMap"]
        DL["IDirectLightData"]
        SL["ISpotLightData"]
    end

    subgraph "GPU Uniforms"
        UB["u_ShadowBias"]
        ULD["u_ShadowLightDirection"]
        USS["u_ShadowSplitSpheres"]
        UM["u_ShadowMatrices"]
        USM["u_ShadowMap"]
        USSM["u_SpotShadowMap"]
    end

    SCP -->|__init__| SUM
    DL -->|getDirectLightShadowMap| SCP
    SL -->|getSpotLightShadowPassData| SCP
    SUM -->|addShaderUniform| UB
    SUM -->|addShaderUniformArray| USS
    SUM -->|addShaderUniformArray| UM
    SUM -->|addShaderUniform| USM
    SUM -->|addShaderUniform| USSM
```

Sources: [src/layaAir/laya/d3/shadowMap/ShadowCasterPass.ts:19-74](), [src/layaAir/laya/d3/shadowMap/ShadowCasterPass.ts:96-117](), [src/layaAir/laya/d3/shadowMap/ShadowCasterPass.ts:127-134]()

### Cascade Shadow Maps (CSM)
For directional lights, LayaAir supports Cascade Shadow Maps to maintain shadow resolution across large distances. The `getDirectLightShadowMap` function determines the atlas resolution based on the `ShadowCascadesMode`.

- **NoCascades**: Single shadow map.
- **TwoCascades**: 2 tiles in a 2x1 or 1x2 atlas.
- **FourCascades**: 4 tiles in a 2x2 atlas.

The engine uses `ShadowUtils.getMaxTileResolutionInAtlas` to calculate individual tile sizes within the shadow texture atlas and `ShadowUtils.getTemporaryShadowTexture` to allocate the actual `RenderTexture`.

Sources: [src/layaAir/laya/d3/shadowMap/ShadowCasterPass.ts:103-116](), [src/layaAir/laya/d3/core/light/ShadowUtils.ts:95-115]()

### Shadow Utilities and Bias
The `ShadowUtils` class provides mathematical support for shadow projection and bias calculation. Shadow bias is essential to prevent "shadow acne" (self-shadowing artifacts).

| Function | Description |
| :--- | :--- |
| `getShadowBias` | Calculates depth and normal bias based on frustum size and shadow resolution. |
| `getTemporaryShadowTexture` | Retrieves a depth texture from the pool with formats like `DEPTH_16` or `DEPTHSTENCIL_24_8`. |
| `supportShadow` | Checks if the device supports `RenderTextureFormat_Depth` capability. |

Sources: [src/layaAir/laya/d3/core/light/ShadowUtils.ts:80-82](), [src/layaAir/laya/d3/core/light/ShadowUtils.ts:95-115](), [src/layaAir/laya/d3/core/light/ShadowUtils.ts:130-155]()

## Frustum Culling System

Frustum culling optimizes rendering by discarding objects outside the camera's view. This is handled by testing object bounding volumes against the `BoundFrustum`.

### BoundFrustum and Plane Extraction
A `BoundFrustum` consists of 6 planes (Near, Far, Left, Right, Top, Bottom). These planes are extracted from the camera's view-projection matrix using `BoundFrustum.getPlanesFromMatrix`.

Sources: [src/layaAir/laya/d3/math/BoundFrustum.ts:32-123](), [src/layaAir/laya/d3/math/BoundFrustum.ts:146-159]()

### Culling Algorithms and ShadowCullInfo
The engine performs visibility tests using Axis-Aligned Bounding Boxes (AABB) via `FrustumCulling.cullingRenderBounds`. For shadow cascades, `ShadowCullInfo` prepares receiver bounding spheres and culling directions.

```mermaid
graph LR
    subgraph "Code Entity Space: FrustumCulling"
        FC["FrustumCulling.cullingRenderBounds"]
        Plane["Plane.normal / Plane.distance"]
        Bounds["Bounds"]
        SCI["ShadowCullInfo"]
    end

    FC -->|Iterates| Plane
    Plane -->|Check AABB| Bounds
    SCI -->|prepareReceiverSphereCulling| FC
    
    subgraph "Visibility Result"
        Visible["Visible"]
        Culled["Culled"]
    end

    FC -.-> Visible
    FC -.-> Culled
```

Sources: [src/layaAir/laya/d3/graphics/FrustumCulling.ts:37-110](), [src/layaAir/laya/d3/shadowMap/ShadowSliceData.ts:57-111]()

## Depth Pass, MRT, and GBuffer
The `DepthPass` is a specialized rendering stage used to generate a depth texture or depth-normals texture for the entire scene.

- **DepthTextureMode**: Cameras can be configured to produce `Depth`, `DepthNormals`, or `MotionVectors` via `DepthPass.getTarget`.
- **Z-Buffer Parameters**: The pass calculates `u_ZBufferParams` (`_zBufferParams` Vector4) to linearize depth values.
- **MRT / GBuffer**: Deferred or advanced rendering paths utilize `GBuffer` and Multi-RenderTarget structures to capture diffuse, specular, normals, and depth in a single geometry pass.

Sources: [src/layaAir/laya/d3/depthMap/DepthPass.ts:16-120](), [src/layaAir/laya/d3/core/render/GBuffer.ts:1-50]()

## Render List Queues

The `RenderListQueue` class manages opaque and transparent render element lists before submission to the graphics context.

- **Sorting**: Integrates with `RenderQuickSort` to sort elements by distance, material, or state to minimize state changes and alpha blending issues.
- **Batching & Queuing**: Aggregates batch modules (`IModuleAgentResource`) and record draw call counts via `LayaGL.statAgent.recordCTData`.

Sources: [src/layaAir/laya/RenderDriver/DriverCommon/RenderListQueue.ts:11-94]()

## 3D Post-Processing System

Post-processing effects are applied after the main scene rendering. The system uses `CommandBuffer` to chain rendering commands and manage intermediate textures.

### CommandBuffer
`CommandBuffer` allows developers to inject custom rendering commands. It supports setting shader data, changing render targets, and manual draw calls.

Key commands include:
- **BlitScreenQuadCMD / BlitScreenTriangle**: Renders a source texture to a destination using full-screen geometry.
- **DrawMeshCMD**: Draws a specific mesh with a material and transformation matrix.
- **DrawMeshInstancedCMD**: High-performance drawing of multiple instances using GPU Instancing.
- **SetShaderDataCMD**: Sets uniforms for specific shader data blocks.

Sources: [src/layaAir/laya/d3/core/render/command/CommandBuffer.ts:1-100]()

### Post-Processing Effects and Pipeline
The `PostProcess` controller manages a sequence of `PostProcessEffect` items, coordinating TAA (Temporal Anti-Aliasing), depth requirements, and screen blits.

- **Bloom**: Bright area extraction and blurring to simulate bright light bleeding.
- **ColorGrading**: Adjusts final scene color mapping via curves, LUTs, or adjustments.
- **GaussianDoF**: Depth of Field effect using Gaussian blur and Circle of Confusion (`CoC`) calculations.
- **ScalableAO**: Screen-Space Ambient Occlusion providing contact shadows in corners and crevices.

```mermaid
graph TD
    subgraph "Code Entity Space: PostProcess Pipeline"
        PP["PostProcess"]
        PPC["PostProcessRenderContext"]
        PPE["PostProcessEffect"]
        CB["CommandBuffer"]
        
        Bloom["BloomEffect"]
        CG["ColorGradEffect"]
        DoF["GaussianDoF"]
        AO["ScalableAO"]
    end

    PP -->|contains| PPE
    PP -->|uses| PPC
    PPC -->|executes| CB
    PPE --> Bloom
    PPE --> CG
    PPE --> DoF
    PPE --> AO
    Bloom -->|blits via| CB
    DoF -->|blits via| CB
```

Sources: [src/layaAir/laya/d3/core/render/postProcessBase/PostProcess.ts:22-200](), [src/layaAir/laya/d3/core/render/postProcessBase/PostProcessEffect.ts:1-50](), [src/layaAir/laya/d3/postProcessEffect/GaussianDoF.ts:1-50](), [src/layaAir/laya/d3/postProcessEffect/ScalableAO.ts:1-50]()

---

# Page: Reflection Probes, Volumetric GI, and Sky Rendering

# Reflection Probes, Volumetric GI, and Sky Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebReflectionProb.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebVolumetricGI.ts
- src/layaAir/laya/d3/component/Volume/Volume.ts
- src/layaAir/laya/d3/component/Volume/VolumeManager.ts
- src/layaAir/laya/d3/component/Volume/VolumetricGI/VolumetricGI.ts
- src/layaAir/laya/d3/component/Volume/VolumetricGI/VolumetricGIManager.ts
- src/layaAir/laya/d3/component/Volume/reflectionProbe/ReflectionProbe.ts
- src/layaAir/laya/d3/component/Volume/reflectionProbe/ReflectionProbeManager.ts
- src/layaAir/laya/d3/core/material/SkyPanoramicMaterial.ts
- src/layaAir/laya/d3/core/render/Sprite3DRenderDeclaration.ts
- src/layaAir/laya/d3/shader/lighting/volumetricGI/GridHelpers.glsl
- src/layaAir/laya/d3/shader/lighting/volumetricGI/VolumetricGI.glsl
- src/layaAir/laya/d3/shader/sky/SkyBox.fs
- src/layaAir/laya/d3/shader/sky/SkyBox.vs
- src/layaAir/laya/d3/shader/sky/SkyBoxShaderInit.ts
- src/layaAir/laya/d3/shader/sky/SkyPanoramic.fs
- src/layaAir/laya/d3/shader/sky/SkyPanoramicShaderInit.ts
- src/layaAir/laya/d3/shader/sky/SkyProceduralShaderInit.ts

</details>



This page documents the systems responsible for environmental lighting and background rendering in the LayaAir engine. These systems are unified under a **Volume** management architecture that determines how light probes and global illumination (GI) data are applied to 3D objects based on their spatial location.

## Volume Management System

The Volume system provides a framework for spatial-based rendering settings. Components inheriting from `Volume` define bounded areas in 3D space that carry specific environmental data.

### Key Classes and Data Flow
- **Volume**: The base component class for all spatial volumes. It manages a `Bounds` object and interacts with the `VolumeManager` [src/layaAir/laya/d3/component/Volume/Volume.ts:53-75](). It tracks its own `importance` and handles recalculation when the owner's transform changes via the `_VolumeChange` method [src/layaAir/laya/d3/component/Volume/Volume.ts:138-150](), [src/layaAir/laya/d3/component/Volume/Volume.ts:189-196]().
- **VolumeManager**: Orchestrates all volumes in a `Scene3D`. It maintains lists of active volumes and handles "motion objects" (renderers that are moving) to update their environmental lighting state [src/layaAir/laya/d3/component/Volume/VolumeManager.ts:14-66]().
- **IVolumeManager**: An interface implemented by specialized managers (e.g., `ReflectionProbeManager`, `VolumetricGIManager`) to handle specific types of environmental data [src/layaAir/laya/d3/component/Volume/IVolumeManager.ts:1-10]().

### Spatial Entity Association

The following diagram illustrates how the `VolumeManager` bridges the scene graph (`Sprite3D`) to the rendering data via the `Volume` components.

**Volume System Architecture**
```mermaid
graph TD
    subgraph "Scene Graph (Design Space)"
        Scene3D["Scene3D"]
        S3D["Sprite3D"]
        VolComp["Volume Component (ReflectionProbe/VolumetricGI)"]
    end

    subgraph "Management Layer (Logic Space)"
        VM["VolumeManager"]
        RPM["ReflectionProbeManager"]
        VGM["VolumetricGIManager"]
    end

    subgraph "Render Driver (Code Entity Space)"
        BR["BaseRender"]
        IRPD["IReflectionProbeData"]
        IVGD["IVolumetricGIData"]
    end

    Scene3D --> VM
    S3D --> VolComp
    VolComp --> VM
    VM --> RPM
    VM --> VGM
    RPM --> IRPD
    VGM --> IVGD
    BR -- "queries" --> VM
```
Sources: [src/layaAir/laya/d3/component/Volume/Volume.ts:53-62](), [src/layaAir/laya/d3/component/Volume/VolumeManager.ts:59-66](), [src/layaAir/laya/d3/component/Volume/VolumeManager.ts:151-171]()

---

## Reflection Probes

Reflection probes capture a spherical view of the surroundings to provide Image-Based Lighting (IBL) and specular reflections for materials.

### Implementation Details
- **ReflectionProbe**: Inherits from `Volume`. It holds a `TextureCube` for reflections and Spherical Harmonics (SH) data for ambient lighting [src/layaAir/laya/d3/component/Volume/reflectionProbe/ReflectionProbe.ts:38-63]().
- **Box Projection**: When `boxProjection` is enabled, reflections are corrected based on the probe's bounds, providing more accurate local reflections in interior spaces [src/layaAir/laya/d3/component/Volume/reflectionProbe/ReflectionProbe.ts:179-188]().
- **Shader Integration**: The probe data is uploaded to the GPU using a `CommandUniformMap` created via `LayaGL.renderDeviceFactory.createGlobalUniformMap` [src/layaAir/laya/d3/component/Volume/reflectionProbe/ReflectionProbe.ts:93-123](). Key uniforms include `u_IBLTex` (specular cube map) and `u_IblSH` (diffuse ambient).

### Shader Uniforms
| Property | Shader Variable | Type |
| :--- | :--- | :--- |
| Ambient Color | `u_AmbientColor` | Vector4 |
| Diffuse SH | `u_IblSH` | Vector3[9] |
| Reflection Texture | `u_IBLTex` | TextureCube |
| Roughness Levels | `u_IBLRoughnessLevel` | Float |
| Probe Position | `u_SpecCubeProbePosition` | Vector3 |
| Box Max/Min | `u_SpecCubeBoxMax/Min` | Vector3 |

Sources: [src/layaAir/laya/d3/component/Volume/reflectionProbe/ReflectionProbe.ts:106-123](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebReflectionProb.ts:113-143]()

---

## Volumetric Global Illumination (VGI)

Volumetric GI provides dynamic indirect lighting by sampling irradiance and distance data from a 3D grid of probes.

### Data Structure
- **VolumetricGI**: A volume component that defines a grid of light probes [src/layaAir/laya/d3/component/Volume/VolumetricGI/VolumetricGI.ts:18-38]().
- **Irradiance & Distance Textures**: VGI uses 2D textures to store probe data. `irradiance` stores the light color, and `distance` stores occlusion/depth information to prevent light leaking [src/layaAir/laya/d3/component/Volume/VolumetricGI/VolumetricGI.ts:113-160]().
- **Update Logic**: The `VolumetricGIManager` calculates the intersection between a renderer's bounds and VGI volumes. If multiple volumes overlap, the one with the highest `importance` is selected [src/layaAir/laya/d3/component/Volume/VolumetricGI/VolumetricGIManager.ts:69-105]().

**VGI Data Flow**
```mermaid
graph LR
    subgraph "Component Space (VolumetricGI)"
        VGI["VolumetricGI"]
        Params["_params (Vector4)"]
        Counts["_probeCounts (Vector3)"]
    end

    subgraph "Driver Space (WebVolumetricGI)"
        WGI["WebVolumetricGI"]
        SD["ShaderData"]
    end

    subgraph "GPU Uniforms"
        Irrad["u_ProbeIrradiance"]
        Dist["u_ProbeDistance"]
        Grid["u_VolGIProbeStep"]
    end

    VGI -- "setParams()" --> WGI
    WGI -- "applyRenderData()" --> SD
    SD --> Irrad
    SD --> Dist
    SD --> Grid
```
Sources: [src/layaAir/laya/d3/component/Volume/VolumetricGI/VolumetricGI.ts:74-82](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebVolumetricGI.ts:56-68]()

---

## Sky Rendering

Sky rendering is handled through specialized materials applied to the scene's background. These materials are initialized with specific render states (e.g., `depthWrite = false`, `depthTest = LEQUAL`) to ensure the sky is rendered behind all other objects [src/layaAir/laya/d3/shader/sky/SkyBoxShaderInit.ts:36-39]().

### Sky Material Types

1.  **SkyBoxMaterial**: Uses a `TextureCube` to represent the environment. It supports tinting, exposure, and rotation [src/layaAir/laya/d3/shader/sky/SkyBoxShaderInit.ts:19-30]().
2.  **SkyPanoramicMaterial**: Uses a single 2D equirectangular texture. It maps the 2D image to a spherical coordinate system in the shader [src/layaAir/laya/d3/core/material/SkyPanoramicMaterial.ts:11-28](). It initializes with the "SkyPanoramic" shader [src/layaAir/laya/d3/core/material/SkyPanoramicMaterial.ts:87]().
3.  **SkyProceduralMaterial**: Generates a sky color analytically based on sun position and atmospheric parameters like `u_AtmosphereThickness` and `u_SkyTint` [src/layaAir/laya/d3/shader/sky/SkyProceduralShaderInit.ts:17-33]().

### Comparison of Sky Materials
| Class | Shader Name | Primary Input | Key Parameters |
| :--- | :--- | :--- | :--- |
| `SkyBoxMaterial` | "SkyBox" | `u_CubeTexture` | Exposure, Rotation, Tint |
| `SkyPanoramicMaterial` | "SkyPanoramic" | `u_Texture` (2D) | Exposure, Rotation, Tint |
| `SkyProceduralMaterial` | "SkyProcedural" | N/A (Math) | SunSize, AtmosphereThickness, SkyTint |

Sources: [src/layaAir/laya/d3/shader/sky/SkyBoxShaderInit.ts:13-44](), [src/layaAir/laya/d3/shader/sky/SkyPanoramicShaderInit.ts:13-41](), [src/layaAir/laya/d3/shader/sky/SkyProceduralShaderInit.ts:12-44](), [src/layaAir/laya/d3/core/material/SkyPanoramicMaterial.ts:36-79]()

---

## Environment-Based Lighting Contributions

The engine combines Reflection Probes and GI to calculate the final lighting for a `BaseRender` object.

1.  **Selection**: The `VolumeManager` identifies which `ReflectionProbe` and `VolumetricGI` volume contain the object's center or have the most overlap with its bounds [src/layaAir/laya/d3/component/Volume/VolumeManager.ts:151-171](), [src/layaAir/laya/d3/component/Volume/VolumetricGI/VolumetricGIManager.ts:69-96]().
2.  **Shader Defines**: 
    - `GI_IBL`: Enabled when a reflection probe is active [src/layaAir/laya/d3/component/Volume/reflectionProbe/ReflectionProbe.ts:91]().
    - `VOLUMETRICGI`: Enabled when a VGI volume is applied [src/layaAir/laya/d3/component/Volume/VolumetricGI/VolumetricGI.ts:41]().
3.  **Update Cycle**: The `VolumeManager` maintains a `_motionObjects` list [src/layaAir/laya/d3/component/Volume/VolumeManager.ts:30](). During `handleMotionlist()`, it triggers specialized managers to update probe associations for moving renderers [src/layaAir/laya/d3/component/Volume/VolumeManager.ts:180-198]().

Sources: [src/layaAir/laya/d3/component/Volume/VolumeManager.ts:180-198](), [src/layaAir/laya/d3/component/Volume/reflectionProbe/ReflectionProbeManager.ts:55-84](), [src/layaAir/laya/d3/component/Volume/VolumetricGI/VolumetricGIManager.ts:69-105]()

---

# Page: WebGPU Render Driver

# WebGPU Render Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/ITextureContext.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXTextureContext.ts
- src/layaAir/laya/RenderDriver/NoRenderDriver/DriverDevice/NoRenderEngineFactory.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESTextureContext.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/GL2TextureContext.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/GLTextureContext.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLInternalTex.ts
- src/layaAir/laya/resource/RenderTexture.ts

</details>



## Purpose and Scope

The WebGPU Render Driver serves as the modern, high-performance rendering backend for the LayaAir engine. Implemented primarily through the LayaX architecture, it bridges high-level 3D scene management and rendering abstractions with native WebGPU APIs. This document details the implementation of core classes such as `LayaXRenderElement3D` (WebGPURenderElement3D equivalent), `LayaXShaderData` (WebGPUShaderData equivalent), `LayaXRenderContext3D` (WebGPURenderContext3D equivalent), pipeline and bind group caching strategies, the GLSL-to-WGSL shader translation pipeline, and compute shader support.

Sources: [src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRender3DProcess.ts:27-53](), [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderData.ts:23-47]()

## 1. System Architecture and Core Entities

The WebGPU backend maps engine-level rendering constructs to low-level native/WebGPU counterparts via a dedicated driver factory and context managers.

- `LayaXRenderDeviceFactory`: Instantiates device resources such as buffers, vertex layouts, textures, shaders, and compute modules [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXRenderDeviceFactory.ts:41-110]().
- `LayaXRenderContext3D`: Maintains the current rendering state, active render target, viewport parameters, and global shader uniforms [src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRenderContext3D.ts:1-30]().
- `LayaXShaderData`: Manages uniform buffers and texture bindings, mapping engine `ShaderData` properties to GPU-visible memory locations through `_nativeObj` [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderData.ts:23-47]().
- `LayaXRenderElement3D`: Represents a single 3D draw call, binding geometry (`SubMesh`), material data, and transform matrices for the render queue [src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRender3DProcess.ts:27-35]().

**Diagram: WebGPU Core Entities and Natural Language Bridge**
```mermaid
graph TD
    EngineScene["Scene3D"] --> EngineContext["LayaXRenderContext3D"]
    EngineContext --> Process["LayaXRender3DProcess"]
    
    subgraph "CodeEntitySpace"
        Element["LayaXRenderElement3D"]
        ShaderData["LayaXShaderData"]
        Factory["LayaXRenderDeviceFactory"]
    end
    
    Process --> Element
    Element --> ShaderData
    Factory --> Element
    
    Element --> NativeRT["conchLayaXRT3DRenderProcess"]
```
Sources: [src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRender3DProcess.ts:27-53](), [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderData.ts:23-47](), [src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRenderContext3D.ts:1-30](), [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXRenderDeviceFactory.ts:41-110]()

## 2. Shader Translation: GLSL to WGSL

Because LayaAir authoring shaders rely on GLSL syntax, targeting WebGPU requires an offline/runtime translation mechanism to convert GLSL into WebGPU Shading Language (WGSL).

### GLSL-to-WGSL Pipeline
1. **GLSL for Vulkan Generation**: `LayaX_GLSLForVulkanGenerator` transforms standard engine GLSL code, handling descriptor sets, uniform buffer layouts, and layout qualifier injections [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/ShaderGenerate/LayaX_GLSLForVulkanGenerator.ts:48-64]().
2. **SPIR-V Compilation**: The generated Vulkan-compatible GLSL is compiled into SPIR-V bytecodes via `glslang.wasm` [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderInstance.ts:135-144]().
3. **WGSL Conversion**: The intermediate SPIR-V is translated into WGSL via `naga.wasm` bindings (`nagabind.js`), which is then supplied to the native WebGPU device [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderInstance.ts:155-170]().

Sources: [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/ShaderGenerate/LayaX_GLSLForVulkanGenerator.ts:48-122](), [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderInstance.ts:128-170]()

## 3. Bind Group Caching and Pipeline Management

To avoid redundant state transitions and descriptor set allocations on the CPU, the driver incorporates aggressive caching mechanisms.

### Bind Group Sets
`LayaXBindGroupHelper` organizes resources hierarchically into bind groups:
- **Set 0**: Global scene parameters, lighting data, and shadow maps [src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRender3DProcess.ts:138-139]().
- **Set 1**: Camera-specific properties (view-projection matrices, camera position) [src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXShaderPass.ts:98-100]().
- **Set 2**: Material and draw-element specific uniforms and textures.

`LayaXShaderInstance` analyzes shader reflections during compilation to populate `bindingInfoMap` for each set layout [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderInstance.ts:67-76](). Pipeline state objects (PSOs), blending modes, depth-stencil configurations, and rasterization states are tracked via bitmasks inside `LayaXShaderPass` to enable fast pipeline caching [src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXShaderPass.ts:157-182]().

**Diagram: Shader Compilation and Bind Group Mapping Bridge**
```mermaid
graph TD
    Pass["LayaXShaderPass"] --> Generator["LayaX_GLSLForVulkanGenerator"]
    Generator --> Spirv["SPIR-V_Compilation"]
    Spirv --> Naga["Naga_WGSL_Translation"]
    
    subgraph "CodeEntitySpace"
        Instance["LayaXShaderInstance"]
        Helper["LayaXBindGroupHelper"]
        Data["LayaXShaderData"]
    end
    
    Naga --> Instance
    Instance --> Helper
    Helper --> Data
    Data --> BindGroup["Native_BindGroups"]
```
Sources: [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXBindGroupHelper.ts:1-20](), [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderInstance.ts:58-76](), [src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXShaderPass.ts:157-182]()

## 4. Compute Shader Support

The WebGPU backend provides robust support for general-purpose GPU compute workflows, such as particle simulations, skinning, and GPU-driven culling.

- `LayaXComputeShaderInstance`: Compiles compute shader source code (GLSL/WGSL) and manages kernel bindings [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/compute/LayaXComputeShaderInstance.ts:31-40]().
- `LayaXComputeContext`: Exposes dispatch methods (`dispatch`) to execute compute workgroups on the GPU pipeline [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/compute/LayaXComputeContext.ts:32-35]().
- `LayaXRenderDeviceFactory`: Serves as the factory interface to create compute contexts and shader instances [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXRenderDeviceFactory.ts:55-63]().

Sources: [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/compute/LayaXComputeShaderInstance.ts:31-40](), [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/compute/LayaXComputeContext.ts:32-35](), [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXRenderDeviceFactory.ts:55-63]()

## 5. Resource Management and Buffers

Buffers and textures within the WebGPU driver follow strict encapsulation to map directly onto GPU memory allocations.

- `LayaXVertexBuffer` and `LayaXIndexBuffer`: Handle vertex and index data transfers, staging data to GPU memory buffers through `LayaXRenderDeviceFactory` [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXRenderDeviceFactory.ts:76-83]().
- `LayaXTextureContext`: Manages texture creation, mipmap generation, and storage bindings for 2D, 3D, and Cube textures across the LayaX backend.

Sources: [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXRenderDeviceFactory.ts:76-83](), [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXTextureContext.ts:15-116]()

---

# Page: Animation Systems

# Animation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/components/Animation2DParm.ts
- src/layaAir/laya/components/Animator2D.ts
- src/layaAir/laya/components/AnimatorController2D.ts
- src/layaAir/laya/components/AnimatorControllerLayer2D.ts
- src/layaAir/laya/components/AnimatorControllerParse.ts
- src/layaAir/laya/components/AnimatorPlayState2D.ts
- src/layaAir/laya/components/AnimatorState2D.ts
- src/layaAir/laya/components/AnimatorState2DScript.ts
- src/layaAir/laya/components/AnimatorTransition2D.ts
- src/layaAir/laya/d3/animation/AnimatorStateScript.ts
- src/layaAir/laya/d3/component/Animator/Animator.ts
- src/layaAir/laya/d3/component/Animator/AnimatorController.ts
- src/layaAir/laya/d3/component/Animator/AnimatorState.ts
- src/layaAir/laya/d3/component/Animator/AnimatorTransition.ts
- src/layaAir/laya/d3/loaders/AnimationClipLoader.ts
- src/layaAir/laya/d3/loaders/AnimationControllerLoader.ts
- src/layaAir/laya/d3/loaders/AvatarMaskLoader.ts
- src/layaAir/laya/loaders/AnimationClip2DLoader.ts
- src/layaAir/laya/loaders/AnimationController2DLoader.ts
- tests/animator2d/cross-fade.test.cjs

</details>



## Purpose and Scope

The LayaAir animation system provides a comprehensive framework for skeletal, property, and state-machine-driven animations across 2D and 3D scenes. This parent page outlines the architectural components governing animation states, controllers, Spine skeletal runtimes, legacy bone systems, and inverse kinematics (IK). 

For detailed technical implementations, refer to the child pages:
- [3D Animator and Animation Clips](#7.1)
- [Spine 2D Skeletal Animation](#7.2)
- [Legacy Bone Animation and Inverse Kinematics](#7.3)

---

## Animation System Architecture

The animation architecture separates control logic from underlying clip data and target scene nodes. The runtime relies on controllers (`AnimatorController`, `AnimatorController2D`) to manage finite state machines containing states (`AnimatorState`, `AnimatorState2D`) and transitions.

### Core Animation Entities

Title: "Animation System Core Components"
```mermaid
graph TB
    subgraph "Logic & Control Layer"
        Animator["Animator [src/layaAir/laya/d3/component/Animator/Animator.ts]"]
        Animator2D["Animator2D [src/layaAir/laya/components/Animator2D.ts]"]
        Controller["AnimatorController [src/layaAir/laya/d3/component/Animator/AnimatorController.ts]"]
        Controller2D["AnimatorController2D [src/layaAir/laya/components/AnimatorController2D.ts]"]
        Layer["AnimatorControllerLayer [src/layaAir/laya/d3/component/Animator/AnimatorControllerLayer.ts]"]
        State["AnimatorState [src/layaAir/laya/d3/component/Animator/AnimatorState.ts]"]
        State2D["AnimatorState2D [src/layaAir/laya/components/AnimatorState2D.ts]"]
    end

    subgraph "Data & Resource Layer"
        Clip["AnimationClip [src/layaAir/laya/d3/animation/AnimationClip.ts]"]
        Parser["AnimatorControllerParse [src/layaAir/laya/components/AnimatorControllerParse.ts]"]
    end

    subgraph "Target Scene Nodes"
        Sprite3D["Sprite3D [src/layaAir/laya/d3/core/Sprite3D.ts]"]
        Sprite["Sprite [src/layaAir/laya/display/Sprite.ts]"]
    end

    Animator --> Controller
    Animator2D --> Controller2D
    Controller --> Layer
    Layer --> State
    State --> Clip
    Animator --> Sprite3D
    Animator2D --> Sprite
    Parser --> Controller
```
Sources: [src/layaAir/laya/d3/component/Animator/Animator.ts:28-87](), [src/layaAir/laya/components/Animator2D.ts:18-54](), [src/layaAir/laya/d3/component/Animator/AnimatorController.ts:15-37](), [src/layaAir/laya/components/AnimatorController2D.ts:15-39]()

---

## 3D Animator and Animation Clips

The 3D animation subsystem drives property evaluation and skeletal transformations on `Sprite3D` nodes. It handles state evaluation, blending, and parameter-driven transitions.

For comprehensive details on `AnimatorController`, `AnimatorState`, `AnimationClip`, keyframe node evaluation, and avatar masks, see [3D Animator and Animation Clips](#7.1).

Sources: [src/layaAir/laya/d3/component/Animator/Animator.ts:28-113](), [src/layaAir/laya/d3/component/Animator/AnimatorController.ts:15-37](), [src/layaAir/laya/d3/component/Animator/AnimatorState.ts:18-131]()

---

## Spine 2D Skeletal Animation

LayaAir integrates the Spine runtime to handle high-performance skeletal animations for 2D and 3D pipelines via `Spine2DRenderNode` and `Spine3DRenderer`. It supports various render modes (normal, optimized, baked, and rigid-body) managed through `SpineTemplet`.

For details on vertex buffer optimizations, shaders, and resource loading pipelines, see [Spine 2D Skeletal Animation](#7.2).

### Spine Runtime Mapping

Title: "Spine Runtime Architecture"
```mermaid
graph LR
    subgraph "Spine Render Nodes"
        SNode["Spine2DRenderNode [src/layaAir/laya/spine/Spine2DRenderNode.ts]"]
        S3D["Spine3DRenderer [src/layaAir/laya/spine/Spine3DRenderer.ts]"]
    end

    subgraph "Templates & Resources"
        STemplet["SpineTemplet [src/layaAir/laya/spine/SpineTemplet.ts]"]
        SLoader["SpineTempletLoader [src/layaAir/laya/spine/SpineTempletLoader.ts]"]
    end

    subgraph "Optimization Layer"
        BOP["BaseOptimizeRender [src/layaAir/laya/spine/web/base/optimize/BaseOptimizeRender.ts]"]
        SConst["SpineConst [src/layaAir/laya/spine/SpineConst.ts]"]
    end

    SNode --> STemplet
    S3D --> STemplet
    SLoader --> STemplet
    STemplet --> BOP
    BOP --> SConst
```
Sources: [src/layaAir/laya/spine/Spine2DRenderNode.ts:39-59](), [src/layaAir/laya/spine/Spine3DRenderer.ts:30-45](), [src/layaAir/laya/spine/SpineTemplet.ts:18-111]()

---

## Legacy Bone Animation and Inverse Kinematics

LayaAir retains backward compatibility for older skeletal formats via the `laya/ani` module (`Skeleton`, `Templet`, `MovieClip`, and `AnimationPlayer`). Additionally, the `laya/ik` module provides Inverse Kinematics solvers (CCD and FABRIK), bone constraints, and look-at targets for procedural animation adjustments.

For details on legacy parsers and IK solver implementations, see [Legacy Bone Animation and Inverse Kinematics](#7.3).

Sources: [src/layaAir/laya/d3/component/Animator/Animator.ts:1-28]()

---

## Animation Pipeline Flow

The execution lifecycle of animation evaluation flows from the component updater down to property writebacks on target nodes.

Title: "Animation Evaluation Sequence"
```mermaid
sequenceDiagram
    participant A as Animator / Animator2D
    participant C as AnimatorController
    participant S as AnimatorState
    participant T as AnimatorTransition
    participant N as Target Node

    A->>C: updateTo(animator)
    C->>S: getState()
    S->>T: check(normalizeTime, params)
    T-->>S: transition result
    S->>A: _realtimeDatas[]
    A->>N: update property
```
Sources: [src/layaAir/laya/d3/component/Animator/Animator.ts:79-87](), [src/layaAir/laya/components/Animator2D.ts:78-81](), [src/layaAir/laya/components/AnimatorState2D.ts:211-226]()

---

# Page: 3D Animator and Animation Clips

# 3D Animator and Animation Clips

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXChunkPages.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXTransform3D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTTransform3D.ts
- src/layaAir/laya/components/Animation2DParm.ts
- src/layaAir/laya/components/Animator2D.ts
- src/layaAir/laya/components/AnimatorController2D.ts
- src/layaAir/laya/components/AnimatorControllerLayer2D.ts
- src/layaAir/laya/components/AnimatorControllerParse.ts
- src/layaAir/laya/components/AnimatorPlayState2D.ts
- src/layaAir/laya/components/AnimatorState2D.ts
- src/layaAir/laya/components/AnimatorState2DScript.ts
- src/layaAir/laya/components/AnimatorTransition2D.ts
- src/layaAir/laya/d3/animation/AnimationClip.ts
- src/layaAir/laya/d3/animation/AnimationClipParser03.ts
- src/layaAir/laya/d3/animation/AnimationClipParser04.ts
- src/layaAir/laya/d3/animation/AnimatorStateScript.ts
- src/layaAir/laya/d3/animation/KeyframeNode.ts
- src/layaAir/laya/d3/animation/KeyframeNodeList.ts
- src/layaAir/laya/d3/component/Animator/Animator.ts
- src/layaAir/laya/d3/component/Animator/AnimatorController.ts
- src/layaAir/laya/d3/component/Animator/AnimatorControllerLayer.ts
- src/layaAir/laya/d3/component/Animator/AnimatorState.ts
- src/layaAir/laya/d3/component/Animator/AnimatorTransition.ts
- src/layaAir/laya/d3/component/Animator/KeyframeNodeOwner.ts
- src/layaAir/laya/d3/component/Animator/factory/AnimatorTransformEventDispatcher.ts
- src/layaAir/laya/d3/component/Animator/factory/IAnimatorFactory.ts
- src/layaAir/laya/d3/component/Animator/factory/data/IAnimatorData.ts
- src/layaAir/laya/d3/component/Animator/factory/runtime/RTAnimatorFactory.ts
- src/layaAir/laya/d3/component/Animator/factory/runtime/RTBatchSyncBuffer.ts
- src/layaAir/laya/d3/component/Animator/factory/web/WebAnimatorApplier.ts
- src/layaAir/laya/d3/component/Animator/factory/web/WebAnimatorFactory.ts
- src/layaAir/laya/d3/component/Animator/manager/AnimatorManager.ts
- src/layaAir/laya/d3/component/Volume/IVolumeManager.ts
- src/layaAir/laya/d3/component/staticmesh/StaticBatchMesh.ts
- src/layaAir/laya/d3/component/staticmesh/StaticBatchMeshRender.ts
- src/layaAir/laya/d3/component/staticmesh/StaticBatchMeshRenderElement.ts
- src/layaAir/laya/d3/component/staticmesh/StaticBatchSubMesh.ts
- src/layaAir/laya/d3/component/staticmesh/StaticMeshBatchManager.ts
- src/layaAir/laya/d3/component/staticmesh/StaticMeshMergeInfo.ts
- src/layaAir/laya/d3/core/Transform3D.ts
- src/layaAir/laya/d3/loaders/AnimationClipLoader.ts
- src/layaAir/laya/d3/loaders/AnimationControllerLoader.ts
- src/layaAir/laya/d3/loaders/AvatarMaskLoader.ts
- src/layaAir/laya/d3/resource/models/MeshUtil.ts
- src/layaAir/laya/loaders/AnimationClip2DLoader.ts
- src/layaAir/laya/loaders/AnimationController2DLoader.ts
- tests/animator/culling-mode.test.cjs
- tests/animator2d/cross-fade.test.cjs

</details>



## Purpose and Scope
This page documents the 3D animation subsystem in LayaAir. It covers the core `Animator` component, the state machine structure managed by `AnimatorController`, `AnimatorState`, and `AnimatorTransition`, animation resource handling via `AnimationClip` and `KeyframeNode`, layer masking with `AvatarMask`, the execution pipeline driven by `AnimatorManager`, and the pluggable native/web factory architectures (`RTAnimatorFactory` and `WebAnimatorFactory`).

Sources: [src/layaAir/laya/d3/component/Animator/Animator.ts:28-173](), [src/layaAir/laya/d3/component/Animator/AnimatorController.ts:15-102](), [src/layaAir/laya/d3/animation/AnimationClip.ts:34-63]()

---

## System Architecture

The animation system is divided into the **Data Layer** (Clips, Keyframes), the **Logic Layer** (Controller, States, Transitions), and the **Component Layer** (`Animator`). Per-frame updates are managed by the `AnimatorManager`, which coordinates between the logic state and the underlying hardware-accelerated or web-based animation factories.

### Core Entity Mapping
The following mapping associates natural language concepts with their corresponding TypeScript classes in the codebase.

| Concept | Code Entity (3D) | Code Entity (2D) |
| :--- | :--- | :--- |
| **Component** | `Animator` [src/layaAir/laya/d3/component/Animator/Animator.ts:28]() | `Animator2D` [src/layaAir/laya/components/Animator2D.ts:18]() |
| **Controller** | `AnimatorController` [src/layaAir/laya/d3/component/Animator/AnimatorController.ts:15]() | `AnimatorController2D` [src/layaAir/laya/components/AnimatorController2D.ts:6]() |
| **State** | `AnimatorState` [src/layaAir/laya/d3/component/Animator/AnimatorState.ts:18]() | `AnimatorState2D` [src/layaAir/laya/components/AnimatorState2D.ts:15]() |
| **Transition** | `AnimatorTransition` [src/layaAir/laya/d3/component/Animator/AnimatorTransition.ts:9]() | `AnimatorTransition2D` [src/layaAir/laya/components/AnimatorTransition2D.ts:8]() |
| **Clip** | `AnimationClip` [src/layaAir/laya/d3/animation/AnimationClip.ts:34]() | `AnimationClip2D` [src/layaAir/laya/loaders/AnimationClip2DLoader.ts:1]() |

### Animation Data Flow
The `AnimatorManager` drives the system across distinct stages: logic updates, state transitions, evaluation, and data writeback.

```mermaid
graph TD
    subgraph "LogicLayer"
        A["Animator"] --> B["AnimatorController"]
        B --> C["AnimatorControllerLayer"]
        C --> D["AnimatorState"]
    end

    subgraph "ExecutionLayer"
        M["AnimatorManager"] --> T1["tickOne"]
        T1 --> FE["flushEvaluate"]
        FE --> FA["flushApply"]
    end

    subgraph "DataLayer"
        D --> E["AnimationClip"]
        E --> F["KeyframeNode"]
        F --> G["Keyframe"]
    end
    
    T1 --> D
    FE --> E
    FA --> H["Transform3D"]
```
Sources: [src/layaAir/laya/d3/component/Animator/manager/AnimatorManager.ts:64-83](), [src/layaAir/laya/d3/component/Animator/Animator.ts:28-57]()

---

## Animator Component and Manager

The `Animator` class serves as the primary component interface attached to `Sprite3D` nodes for playing animations. Per-frame advancing and data writebacks are offloaded to the `AnimatorManager` combined with the active factory's task slots.

### Key Fields and Properties
- **`controller`**: Gets or sets the `AnimatorController`, which initializes internal layers and parameters [src/layaAir/laya/d3/component/Animator/Animator.ts:76-87]().
- **`speed`**: Playback speed multiplier where `1.0` is normal speed [src/layaAir/laya/d3/component/Animator/Animator.ts:93-98]().
- **`cullingMode`**: Culling optimization rule, such as `Animator.CULLINGMODE_CULLCOMPLETELY` (2), which halts updates when the sprite is not visible [src/layaAir/laya/d3/component/Animator/Animator.ts:38-70]().
- **`_taskSlot`**: Task slot assigned by `AnimatorManager` to submit per-layer evaluation tasks to the backend factory [src/layaAir/laya/d3/component/Animator/Animator.ts:57]().

Sources: [src/layaAir/laya/d3/component/Animator/Animator.ts:28-173](), [src/layaAir/laya/d3/component/Animator/manager/AnimatorManager.ts:115-126]()

---

## Animator Controller, State, Transition, and AvatarMask

An `AnimatorController` manages a collection of layers (`AnimatorControllerLayer`), parameters, and animation state graphs parsed from raw definitions via `AnimatorControllerParse` [src/layaAir/laya/d3/component/Animator/AnimatorController.ts:33-38]().

### AnimatorState and Transitions
- **`AnimatorState`**: Represents an individual animation state holding an `AnimationClip`, speed settings, clip range (`clipStart`, `clipEnd`), and state scripts (`AnimatorStateScript`) [src/layaAir/laya/d3/component/Animator/AnimatorState.ts:18-185]().
- **`_realtimeDatas`**: Temporary runtime data array stored inside `AnimatorState` to prevent data collisions when multiple instances share the same `AnimationClip` [src/layaAir/laya/d3/component/Animator/AnimatorState.ts:73-78]().
- **`AnimatorTransition`**: Governs transitions between states using rule-based conditions tied to `AnimatorParams` (Float, Bool, Trigger) and cross-fade durations (`transduration`) [src/layaAir/laya/components/AnimatorControllerParse.ts:7-27]().

### AvatarMask
`AvatarMask` allows fine-grained control over which bones or property transform paths are enabled per layer, facilitating partial body animations and layer mixing [src/layaAir/laya/d3/component/Animator/AnimatorControllerLayer.ts:45-47]().

Sources: [src/layaAir/laya/d3/component/Animator/AnimatorController.ts:15-102](), [src/layaAir/laya/d3/component/Animator/AnimatorState.ts:18-185](), [src/layaAir/laya/components/AnimatorControllerParse.ts:1-95]()

---

## Animation Clips, Keyframes, and Parsing Pipeline

`AnimationClip` resources store time-indexed keyframe data organized across hierarchical property and node tracks.

### KeyframeNode and Optimizations
- **`KeyframeNode`**: Represents a track targeting a specific object path and property (e.g., `transform/localPosition`), holding an array of `Keyframe` objects [src/layaAir/laya/d3/animation/KeyframeNode.ts:9-35]().
- **Plain Hermite Fast-Path**: `AnimationClip` includes a sniffing mechanism (`_resolvePlainHermite`) that checks if a curve's keyframes lack weighted modes and maintain finite tangents. If satisfied, it activates a high-performance evaluation path (`_isPlainHermite = true`) [src/layaAir/laya/d3/animation/AnimationClip.ts:137-175]().

### Parsing Pipeline
Binary clip assets are decoded by version-specific parsers like `AnimationClipParser04` [src/layaAir/laya/d3/animation/AnimationClip.ts:45-63]().

```mermaid
sequenceDiagram
    participant R as ByteReader
    participant P as AnimationClipParser04
    participant C as AnimationClip
    participant KN as KeyframeNode

    C->>P: parse(clip, reader, version)
    P->>P: READ_STRINGS
    P->>P: READ_ANIMATIONS
    loop For each KeyframeNode
        P->>KN: Create Node
        P->>KN: Read Property Path & Type
        P->>KN: Read Keyframes
    end
```
Sources: [src/layaAir/laya/d3/animation/AnimationClip.ts:34-63](), [src/layaAir/laya/d3/animation/AnimationClipParser04.ts:29-119](), [src/layaAir/laya/d3/animation/KeyframeNode.ts:9-28]()

---

## Pluggable Animator Factories (Web and Native)

LayaAir uses an `IAnimatorFactory` abstraction layer to delegate evaluation and writeback responsibilities depending on the target runtime.

### RTAnimatorFactory (Native Runtime)
When executing on native platforms, `RTAnimatorFactory` takes over via `AnimatorManager.factoryCreator` [src/layaAir/laya/d3/component/Animator/factory/runtime/RTAnimatorFactory.ts:66-73]().
- **Handle Allocation**: Utilizes integer ID pools (`IdPool`) to manage native handles for slots, owners, bindings, and clips [src/layaAir/laya/d3/component/Animator/factory/runtime/RTAnimatorFactory.ts:23-45]().
- **Batch Synchronization**: Coordinates with `RTBatchSyncBuffer` to push evaluated animation states into native memory via minimal cross-boundary calls [src/layaAir/laya/d3/component/Animator/factory/runtime/RTAnimatorFactory.ts:105-111]().

### WebAnimatorFactory
Acts as the default browser fallback, implementing evaluation and property application in TypeScript [src/layaAir/laya/d3/component/Animator/factory/web/WebAnimatorFactory.ts:10]().

Sources: [src/layaAir/laya/d3/component/Animator/factory/runtime/RTAnimatorFactory.ts:73-160](), [src/layaAir/laya/d3/component/Animator/manager/AnimatorManager.ts:48-60]()

---

# Page: Spine 2D Skeletal Animation

# Spine 2D Skeletal Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/buildEngine.mjs
- scripts/buildPerf.mjs
- scripts/buildSamples.mjs
- scripts/config.mjs
- scripts/rollupPlugins.mjs
- src/layaAir/laya/ani/ModuleDef.ts
- src/layaAir/laya/spine/ExternalSkin.ts
- src/layaAir/laya/spine/ExternalSkinItem.ts
- src/layaAir/laya/spine/ModuleDef.ts
- src/layaAir/laya/spine/ModuleDefNative.ts
- src/layaAir/laya/spine/ModuleDefWeb.ts
- src/layaAir/laya/spine/Spine2DRenderNode.ts
- src/layaAir/laya/spine/Spine3DRenderer.ts
- src/layaAir/laya/spine/SpineBakeScript.ts
- src/layaAir/laya/spine/SpineConst.ts
- src/layaAir/laya/spine/SpineSkeleton.ts
- src/layaAir/laya/spine/SpineTemplet.ts
- src/layaAir/laya/spine/SpineTempletLoader.ts
- src/layaAir/laya/spine/handle/NativeSpineRenderDataHandle.ts
- src/layaAir/laya/spine/handle/WebSpineRenderDataHandle.ts
- src/layaAir/laya/spine/interface/ISpineRender.ts
- src/layaAir/laya/spine/native/NativeSkeletonOptimise.ts
- src/layaAir/laya/spine/native/NativeSpineFactory.ts
- src/layaAir/laya/spine/native/NativeSpineOptimizeRenderBase.ts
- src/layaAir/laya/spine/native/NativeSpineTempletParser.ts
- src/layaAir/laya/spine/shader/Spine3DShaderInit.ts
- src/layaAir/laya/spine/shader/SpineShaderInit.ts
- src/layaAir/laya/spine/shader/files/Spine3D.vs
- src/layaAir/laya/spine/shader/files/Spine3DVertex.glsl
- src/layaAir/laya/spine/shader/files/SpineVertexCommon.glsl
- src/layaAir/laya/spine/web/JSSpineFactory.ts
- src/layaAir/laya/spine/web/WebSpineTempletParser.ts
- src/layaAir/laya/spine/web/base/2d/Spine2DNormalRenderUpdater.ts
- src/layaAir/laya/spine/web/base/2d/SpineGlobalMeshManager.ts
- src/layaAir/laya/spine/web/base/2d/SpineOptimizeRender2D.ts
- src/layaAir/laya/spine/web/base/2d/SpineRendererTypes2D.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineBufferDataView.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineNormalBatch.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineWholeBuffer.ts
- src/layaAir/laya/spine/web/base/3d/SpineOptimizeRender3D.ts
- src/layaAir/laya/spine/web/base/buffer/VBCreator.ts
- src/layaAir/laya/spine/web/base/optimize/AnimationRender.ts
- src/layaAir/laya/spine/web/base/optimize/AttachmentParse.ts
- src/layaAir/laya/spine/web/base/optimize/BaseOptimizeRender.ts
- src/layaAir/laya/spine/web/base/optimize/SkeletonOptimise.ts
- src/layaAir/laya/spine/web/base/optimize/SpineNormalRenderUpdater.ts
- src/layaAir/laya/spine/web/base/optimize/SpineRendererTypes.ts
- src/samples/3d/LayaAir3D_Sprite3D/Spine3DDemo.ts

</details>



LayaAir's Spine 2D system provides skeletal animation support through three core rendering modes: **Normal** (full runtime compatibility), **Optimize** (GPU-accelerated bone transformations), and **Bake** (texture-based pre-computed animations), alongside a dedicated **RigidBody** mode. The architecture centers around `Spine2DRenderNode` for 2D scene integration, `Spine3DRenderer` for 3D world embedding, `SpineTemplet` for asset management, and `BaseOptimizeRender` for handling proxy renderers.

## System Architecture

The Spine system bridges the standard LayaAir display and rendering pipelines with the underlying spine-ts runtime structures. 

### Core Components

| Component | File | Role |
|-----------|------|------|
| `SpineTemplet` | [src/layaAir/laya/spine/SpineTemplet.ts:18-198]() | Manages skeleton data, textures, and material remap maps. |
| `SpineTempletLoader` | [src/layaAir/laya/spine/SpineTempletLoader.ts:23-162]() | Handles loading of skeleton data (.skel/.json), `.atlas` text, textures, and runtime metadata. |
| `Spine2DRenderNode` | [src/layaAir/laya/spine/Spine2DRenderNode.ts:38-205]() | Primary 2D component controlling animation playback, bone mapping, and render delegation. |
| `Spine3DRenderer` | [src/layaAir/laya/spine/Spine3DRenderer.ts:30-189]() | 3D renderer extending `BaseRender` to render Spine skeletons inside 3D scenes with billboarding and lighting. |
| `BaseOptimizeRender` | [src/layaAir/laya/spine/web/base/optimize/BaseOptimizeRender.ts:34-154]() | Base class managing render proxies (`OptimizedSpineRenderer`, `RigidBodySpineRenderer`, `StandardSpineRenderer`, etc.). |
| `SpineWholeBuffer` | [src/layaAir/laya/spine/web/base/2d/batch/SpineWholeBuffer.ts:12-143]() | Manages unified vertex and index buffers for 2D batching and rendering. |

### Architecture Diagram

Title: "SpineSystemArchitectureAndCodeMapping"

```mermaid
graph TD
    subgraph "ResourceLayer"
        STL[SpineTempletLoader] --> ST[SpineTemplet]
        ST --> SO[SkeletonOptimise]
    end

    subgraph "SceneIntegration"
        S2D[Spine2DRenderNode] --> ST
        S3D[Spine3DRenderer] --> ST
        S2D --> ISR[ISpineRender]
        S3D --> ISR
    end

    subgraph "RenderProxies"
        ISR --> BOR[BaseOptimizeRender]
        BOR --> OSR[OptimizedSpineRenderer]
        BOR --> RBR[RigidBodySpineRenderer]
        BOR --> SSR[StandardSpineRenderer]
    end

    subgraph "BatchingAndBuffers"
        OSR --> SWB[SpineWholeBuffer]
        SSR --> SWB
    end
```

Sources: [src/layaAir/laya/spine/SpineTemplet.ts:18-198](), [src/layaAir/laya/spine/SpineTempletLoader.ts:23-162](), [src/layaAir/laya/spine/Spine2DRenderNode.ts:38-205](), [src/layaAir/laya/spine/Spine3DRenderer.ts:30-189](), [src/layaAir/laya/spine/web/base/optimize/BaseOptimizeRender.ts:34-154](), [src/layaAir/laya/spine/web/base/2d/batch/SpineWholeBuffer.ts:12-143]()

---

## Asset Loading and the SpineTemplet Resource System

Spine assets are loaded via `SpineTempletLoader`, which parses skeleton files (`.json`, `.skel`, or binary `.bin`), loads the paired `.atlas` file, collects texture dependencies, and constructs a `SpineTemplet` instance [src/layaAir/laya/spine/SpineTempletLoader.ts:31-62]().

### Runtime Meta and Material Remapping
`SpineTemplet` supports external material remaps via `spineMaterials2D` and `spineMaterials3D`, allowing developers to override slot-level rendering materials [src/layaAir/laya/spine/SpineTemplet.ts:91-110](). The `SpineTempletLoader` automatically fetches runtime metadata from `AssetDb` and resolves material UUID references into engine `Material` instances [src/layaAir/laya/spine/SpineTempletLoader.ts:64-118]().

```mermaid
sequenceDiagram
    participant Loader as Laya.Loader
    participant STL as SpineTempletLoader
    participant Parser as ISpineTempletParser
    participant ST as SpineTemplet
    
    Loader->>STL: load(task)
    STL->>STL: fetch skeleton and .atlas
    STL->>Parser: collectTextures(atlasData)
    Parser-->>STL: texture URLs
    STL->>Loader: load(textures)
    Loader-->>STL: Texture2D[]
    STL->>Parser: create(spineData, textures)
    Parser-->>ST: SpineTemplet instance
    STL->>STL: loadRuntimeMeta & applyRuntimeData
    STL-->>Loader: Resolved SpineTemplet
```

Sources: [src/layaAir/laya/spine/SpineTempletLoader.ts:23-162](), [src/layaAir/laya/spine/SpineTemplet.ts:18-198]()

---

## Animation Control: Spine2DRenderNode and Spine3DRenderer

### Spine2DRenderNode
`Spine2DRenderNode` manages 2D skeletal animation lifecycle states (`STOPPED`, `PAUSED`, `PLAYING`) and event dispatching [src/layaAir/laya/spine/Spine2DRenderNode.ts:38-107](). 
- **Bone Mapping**: When `createBone` is enabled, the node builds a hierarchy of engine `Sprite` instances matching the skeleton's bones (`_boneMap`), permitting child attachments [src/layaAir/laya/spine/Spine2DRenderNode.ts:132-191]().
- **External Skins**: Integrates with `ExternalSkin` to swap out attachment slots dynamically across different templets [src/layaAir/laya/spine/ExternalSkin.ts:12-103]().

### Spine3DRenderer
`Spine3DRenderer` inherits from `BaseRender` to project Spine animations into 3D space [src/layaAir/laya/spine/Spine3DRenderer.ts:30-30]().
- Supports **Billboard** rendering (`billboard` property) to force the skeleton to constantly face the active camera [src/layaAir/laya/spine/Spine3DRenderer.ts:97-114]().
- Integrates with 3D lighting, reflection probes, and frustum culling via `_renderUpdate()` [src/layaAir/laya/spine/Spine3DRenderer.ts:172-186]().

Sources: [src/layaAir/laya/spine/Spine2DRenderNode.ts:38-205](), [src/layaAir/laya/spine/Spine3DRenderer.ts:30-189](), [src/layaAir/laya/spine/ExternalSkin.ts:12-103]()

---

## Render Modes and Proxy Architecture

`BaseOptimizeRender` manages different rendering strategies through `renderProxyMap`, switching execution paths depending on the selected `ESpineRenderMode` [src/layaAir/laya/spine/web/base/optimize/BaseOptimizeRender.ts:34-126]().

| Mode | Proxy Class | Bone Transform Strategy | Description |
|------|------------|------------------------|-------------|
| **Normal** | `StandardSpineRenderer` | CPU (Native Spine Runtime) | Full feature support, handles complex constraints and heavy meshes. |
| **Optimize** | `OptimizedSpineRenderer` | GPU via `BONEMAT` uniform array | Fast path using vertex skinning up to `SpineConst.MAX_BONES` (100) [src/layaAir/laya/spine/web/base/optimize/SpineRendererTypes.ts:167-207](). |
| **RigidBody** | `RigidBodySpineRenderer` | GPU (Single Bone Matrix) | Optimized for slots/attachments rigidly bound to a single bone [src/layaAir/laya/spine/web/base/optimize/SpineRendererTypes.ts:101-161](). |
| **Bake** | `BakedSpineRenderer` | GPU via Texture Sampling | Pre-computed vertex animation data sampled from textures. |

> *Note*: If the skeleton's bone count exceeds `SpineConst.MAX_BONES`, the engine forces a fallback to **Normal** mode with a console warning [src/layaAir/laya/spine/web/base/optimize/BaseOptimizeRender.ts:111-114]().

Sources: [src/layaAir/laya/spine/SpineConst.ts:38-119](), [src/layaAir/laya/spine/web/base/optimize/BaseOptimizeRender.ts:34-126](), [src/layaAir/laya/spine/web/base/optimize/SpineRendererTypes.ts:17-207]()

---

## Vertex Buffer Optimization and Batching

To minimize draw calls and CPU overhead, the Web rendering backend utilizes `SpineWholeBuffer` and `SpineBufferView` to pool and manage vertex and index data across multiple Spine instances [src/layaAir/laya/spine/web/base/2d/batch/SpineWholeBuffer.ts:12-143]().

- **Vertex Layouts**: Supports standard vertices (`VERTEXSIZE = 8`) and two-color vertex tints (`VERTEX_TWOCOLOR = 12`) [src/layaAir/laya/spine/SpineConst.ts:56-64]().
- **Buffer Management**: `SpineWholeBuffer` dynamically resizes GPU vertex and index buffers (`vertexBuffer`, `indexBuffer`) when capacity thresholds are exceeded, ensuring 4-byte alignment compatible with WebGL and WebGPU requirements [src/layaAir/laya/spine/web/base/2d/batch/SpineWholeBuffer.ts:128-158]().

Sources: [src/layaAir/laya/spine/SpineConst.ts:56-70](), [src/layaAir/laya/spine/web/base/2d/batch/SpineWholeBuffer.ts:12-188]()

---

## External Skins and Material System

`ExternalSkin` allows developers to apply modular equipment or skin pieces defined in external Spine templates to a target `Spine2DRenderNode` [src/layaAir/laya/spine/ExternalSkin.ts:12-103]().

### Material Remap Flow
When `spineMaterials2D` or `spineMaterials3D` are configured on a `SpineTemplet`, `getMaterial()` looks up custom materials by texture ID, blend mode, and premultiplied alpha settings before falling back to default shaders (`SpineStandard` for 2D, `Spine3D` for 3D) [src/layaAir/laya/spine/SpineTemplet.ts:136-198]().

```mermaid
graph TD
    Req[GetMaterial Request] --> CheckRemap{External Material Remap Exists?}
    CheckRemap -- Yes --> ReturnRemap[Return Custom Material]
    CheckRemap -- No --> CheckCache{Material Cached in materialMap?}
    CheckCache -- Yes --> ReturnCache[Return Cached Default Material]
    CheckCache -- No --> CreateNew[Create New Material & Init SpineShader]
    CreateNew --> ReturnCache
```

Sources: [src/layaAir/laya/spine/ExternalSkin.ts:12-103](), [src/layaAir/laya/spine/SpineTemplet.ts:136-198]()

---

# Page: Legacy Bone Animation and Inverse Kinematics

# Legacy Bone Animation and Inverse Kinematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/ani/AnimationParser01.ts
- src/layaAir/laya/ani/AnimationParser02.ts
- src/layaAir/laya/ani/AnimationPlayer.ts
- src/layaAir/laya/ani/AnimationTemplet.ts
- src/layaAir/laya/ani/TempletLoader.ts
- src/layaAir/laya/ani/bone/Skeleton.ts
- src/layaAir/laya/ani/bone/Templet.ts
- src/layaAir/laya/ani/swf/MovieClip.ts
- src/layaAir/laya/components/FrameAnimation.ts
- src/layaAir/laya/display/Animation.ts
- src/layaAir/laya/ik/BoneConstraints.ts
- src/layaAir/laya/ik/IKSolver/IK_CCD_Solver.ts
- src/layaAir/laya/ik/IKSolver/IK_FABRIK_Solver.ts
- src/layaAir/laya/ik/IK_Chain.ts
- src/layaAir/laya/ik/IK_ChainBase.ts
- src/layaAir/laya/ik/IK_ChainData.ts
- src/layaAir/laya/ik/IK_Comp.ts
- src/layaAir/laya/ik/IK_ConstraintData.ts
- src/layaAir/laya/ik/IK_Constraint_Euler.ts
- src/layaAir/laya/ik/IK_Constraint_SwingTwist.ts
- src/layaAir/laya/ik/IK_ISolver.ts
- src/layaAir/laya/ik/IK_Joint.ts
- src/layaAir/laya/ik/IK_Lookat.ts
- src/layaAir/laya/ik/IK_System.ts
- src/layaAir/laya/ik/IK_Utils.ts
- src/layaAir/laya/ik/ModuleDef.ts
- src/layaAir/laya/loaders/AtlasLoader.ts
- src/layaAir/laya/net/AtlasInfoManager.ts
- src/layaAir/laya/resource/AtlasResource.ts
- src/layaAir/laya/ui2/GMovieClip.ts

</details>



This page documents the legacy skeletal animation subsystem (`laya/ani`) and the inverse kinematics (`laya/ik`) module within LayaAir. These systems provide runtime support for bone-based animations, frame-based sprite animations, and algorithmic joint manipulation (IK) for character positioning and alignment.

---

## 1. Legacy Skeletal Animation Architecture (`laya/ani`)

The legacy bone animation engine is structured around three core pillars: data templates (`Templet`), runtime playback controllers (`AnimationPlayer`), and display representation nodes (`Skeleton`).

### Key Classes and Roles
- **`Skeleton`**: Inherits from `Sprite` (`[src/layaAir/laya/ani/bone/Skeleton.ts:40-40]()`) and manages bone hierarchies, slots, skin attachments, custom events, and rendering updates. It supports multiple animation modes (`aniMode: 0, 1, 2`) controlling buffer sharing and costume-changing capabilities (`[src/layaAir/laya/ani/bone/Skeleton.ts:87-91]()`).
- **`Templet`**: Extends `AnimationTemplet` (`[src/layaAir/laya/ani/bone/Templet.ts:32-32]()`) to parse and hold raw animation binary structures, original bone matrices (`srcBoneMatrixArr`), skin data (`skinDataArray`), IK data (`ikArr`), and sub-textures.
- **`AnimationPlayer`**: Manages timeline progress, playback speed, current clip index, cache frame rates, and time interpolation.

### Data Flow and Parsing Pipeline
Animation data is fetched as binary streams or custom formats, loaded via `TempletLoader`, and parsed by `AnimationParser01` or `AnimationParser02`.

```mermaid
graph TD
    A["Loader.load(url)"] --> B["TempletLoader"]
    B --> C["Templet._parse()"]
    C --> D["AnimationParser01.parse()"]
    D --> E["Templet.buildArmature(aniMode)"]
    E --> F["Skeleton Instance"]
    F --> G["AnimationPlayer"]
    F --> H["GraphicsAni / Render"]

    subsources
    style subsources fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef fileStyle fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H fileStyle;
```
*Sources: `[src/layaAir/laya/ani/bone/Skeleton.ts:203-208]`, `[src/layaAir/laya/ani/bone/Templet.ts:160-174]()`*

### Skeleton Playback Control
The `Skeleton` class maps high-level properties (`index`, `total`, `skinName`, `animationName`, `loop`) directly to its internal `AnimationPlayer` and template configurations:
- Setting `source` triggers asynchronous loading of the animation template (`[src/layaAir/laya/ani/bone/Skeleton.ts:199-212]()`).
- Setting `index` forces the player time to align with a specific frame and triggers an update pass (`[src/layaAir/laya/ani/bone/Skeleton.ts:97-114]()`).

---

## 2. Frame Animation and MovieClips

Alongside bone animations, LayaAir provides robust frame animation capabilities for 2D sprites and UI widgets via `FrameAnimation`, `Animation`, `MovieClip`, and `GMovieClip`.

### Component Composition
- **`FrameAnimation`**: A `Component` subclass (`[src/layaAir/laya/components/FrameAnimation.ts:59-59]()`) attached to sprites that manages frame arrays, active playback ranges (`rangeStart`, `rangeEnd`), frame intervals, and `AnimationWrapMode` (Positive, Reverse, PingPong) (`[src/layaAir/laya/components/FrameAnimation.ts:17-33]()`).
- **`Animation`**: A high-level `Sprite` wrapper around `FrameAnimation` providing simplified API methods like `play()`, `stop()`, and `gotoAndStop()` (`[src/layaAir/laya/display/Animation.ts:11-32]()`).
- **`MovieClip`**: Manages timeline playback for parsed SWF or vector animations, handling child instances, dynamic frames, and label events (`[src/layaAir/laya/ani/swf/MovieClip.ts:21-90]()`).
- **`GMovieClip`**: A UI2 widget counterpart that encapsulates `FrameAnimation` for UI layouts (`[src/layaAir/laya/ui2/GMovieClip.ts:11-27]()`).

### Atlas and Texture Management
Frame animations frequently draw from texture atlases parsed by `AtlasLoader` (`[src/layaAir/laya/loaders/AtlasLoader.ts:6-84]()`) and managed by `AtlasResource` (`[src/layaAir/laya/resource/AtlasResource.ts:43-43]()`), which tracks reference counts for textures and frames (`[src/layaAir/laya/resource/AtlasResource.ts:81-96]()`).

---

## 3. Inverse Kinematics Module (`laya/ik`)

The `laya/ik` module provides algorithmic bone manipulation in 3D space, enabling procedural alignment (e.g., foot placement, weapon aiming, look-at targets) on top of skeletal animation.

### Architecture Overview
- **`IK_Comp`**: A `Script` component (`[src/layaAir/laya/ik/IK_Comp.ts:22-22]()`) attached to 3D root objects. It exposes configuration parameters for solver iterations, damping factors, chain data, and debug gizmos (`[src/layaAir/laya/ik/IK_Comp.ts:45-108]()`).
- **`IK_System`**: Coordinates the evaluation of all IK chains and look-at constraints during the update loop.
- **`IK_Chain` / `IK_ChainData`**: Defines a kinematic chain from a root joint/Sprite3D to an end effector, including constraints, joint counts, pole targets, and blend weights (`[src/layaAir/laya/ik/IK_ChainData.ts:9-64]()`).

```mermaid
graph TD
    A["IK_Comp (Script)"] -->|Initializes| B["IK_System"]
    B -->|Manages| C["IK_Chain"]
    C -->|Contains| D["IK_Joint[]"]
    C -->|Delegates to| E["IK_ISolver"]
    E -->|Implemented by| F["IK_CCDSolver"]
    E -->|Implemented by| G["IK_FABRIK_Solver"]
    A -->|Reads Configuration| H["IK_ChainData[]"]
    A -->|Applies Constraints| I["BoneConstraints"]

    subsources
    style subsources fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef fileStyle fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I fileStyle;
```
*Sources: `[src/layaAir/laya/ik/IK_Comp.ts:158-164]`, `[src/layaAir/laya/ik/IK_ChainData.ts:9-64]`, `[src/layaAir/laya/ik/IKSolver/IK_CCD_Solver.ts:22-48]()`*

### Solvers
The module implements two primary iterative IK solvers conforming to `IK_ISolver`:
1. **CCD (Cyclic Coordinate Descent)** (`IK_CCDSolver`): Iterates backward from the joint preceding the end effector up to the root, rotating each joint to minimize the distance between the end effector and the target position (`[src/layaAir/laya/ik/IKSolver/IK_CCD_Solver.ts:22-120]()`). It supports pole vector pre-rotation and constraints (`[src/layaAir/laya/ik/IKSolver/IK_CCD_Solver.ts:81-114]()`).
2. **FABRIK (Forward And Backward Reaching Inverse Kinematics)** (`IK_FABRIK_Solver`): Alternates between forward and backward reaching passes to adjust joint positions directly along bone segments.

### Constraints and LookAt
- **Bone Constraints**: Managed via `BoneConstraints` and `IK_ConstraintInstance`, restricting rotation axes and angles.
- **Swing-Twist and Euler Constraints**: `IK_Constraint_Euler` and `IK_Constraint_SwingTwist` enforce anatomical limits on joint rotations.
- **LookAt**: `IK_Lookat` handles directional orientation toward target objects with configurable iteration counts (`[src/layaAir/laya/ik/IK_Comp.ts:64-72]()`).

---
Sources:
- `[src/layaAir/laya/display/Animation.ts:11-32]()`
- `[src/layaAir/laya/components/FrameAnimation.ts:17-130]()`
- `[src/layaAir/laya/ani/bone/Skeleton.ts:40-212]()`
- `[src/layaAir/laya/ik/IK_Comp.ts:22-165]()`
- `[src/layaAir/laya/loaders/AtlasLoader.ts:6-84]()`
- `[src/layaAir/laya/resource/AtlasResource.ts:43-96]()`
- `[src/layaAir/laya/ani/bone/Templet.ts:32-164]()`
- `[src/layaAir/laya/ik/IKSolver/IK_CCD_Solver.ts:22-120]()`
- `[src/layaAir/laya/ik/IK_ChainData.ts:9-64]()`
- `[src/layaAir/laya/ui2/GMovieClip.ts:11-27]()`
- `[src/layaAir/laya/ani/swf/MovieClip.ts:21-90]()`

---

# Page: Particle and VFX Systems

# Particle and VFX Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/d3/core/scene/SceneRenderManager.ts
- src/layaAir/laya/particle/d3/ShurikenParticleData.ts
- src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts
- src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts
- src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts
- src/layaAir/laya/particle/d3/module/Emission.ts

</details>



LayaAir provides a comprehensive particle effects and visual-effect architecture spanning both 3D and 2D rendering pipelines, as well as a data-driven VFX graph system. These subsystems allow for the creation of complex visual effects like fire, smoke, magical trails, and modular GPU-driven animations by simulating large numbers of particles and geometries controlled by mathematical modules and expressions.

## High-Level Architecture

The VFX and particle features are divided into three primary subsystems depending on the rendering context and data-driven needs:

### 3D Shuriken Particle System
The 3D system, known as **Shuriken**, is designed for spatial particle effects within a 3D scene. It utilizes GPU instancing (`ShurikenParticleInstanceSystem`) [src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts:28]() and specialized geometry elements (`ShurikenParticleSystem`) [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:65]() to render thousands of particles efficiently under `ShurikenParticleRenderer` [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37]().
- **Details**: For technical architecture, modules (Emission, VelocityOverLifetime, RotationOverLifetime), and GPU instancing, see **[3D Particle System (ShuriKen)](#8.1)**.

### 2D Particles and Trail Rendering
The 2D system integrates particle emitters and trails directly into the 2D display and rendering pipelines, utilizing `ShurikenParticle2DSystem`, `ShurikenParticle2DRenderer`, `Trail2DRender`, and 3D trail components (`TrailRenderer`, `TrailGeometry`) for dynamic ribbons and lines.
- **Details**: For 2D integration, trail geometry, and line renderers, see **[2D Particles and Trail Rendering](#8.2)**.

### VFX Graph System
The data-driven `laya/vfx` module provides a modular visual-effect graph pipeline (`VisualEffect`, `VFXAsset`, `VFXRenderer`) supporting spawner tasks, custom shader expression evaluation, billboard/line geometries, and static-mesh particle systems.
- **Details**: For graph asset parsing, spawner tasks, and expression evaluation, see **[VFX Graph System](#8.3)**.

## Core Entity Mapping

The following diagram associates the natural language concepts of the particle and VFX systems with their specific implementation classes and data structures in the codebase.

**System Entity Relationship**
```mermaid
graph TD
    subgraph "Logic & Control"
        S3D["ShurikenParticleSystem"]
        S2D["ShurikenParticle2DSystem"]
        VE["VisualEffect"]
    end

    subgraph "Rendering Drivers"
        SPR["ShurikenParticleRenderer"]
        S2DR["ShurikenParticle2DRenderer"]
        VFXR["VFXRenderer"]
        T2DR["Trail2DRender"]
    end

    subgraph "Data Structures & Assets"
        SPD["ShurikenParticleData"]
        EMI["Emission"]
        VA["VFXAsset"]
        TG["TrailGeometry"]
    end

    S3D --> SPR
    S2D --> S2DR
    VE --> VFXR
    VE --> VA
    S3D --> EMI
    S3D -.-> SPD
    T2DR --> TG
```
Sources: [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:65-108](), [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37-94](), [src/layaAir/laya/particle/d3/module/Emission.ts:8-22](), [src/layaAir/laya/particle/d3/ShurikenParticleData.ts:22-30]()

## Rendering Pipeline Integration

Particle systems and VFX modules interface with the rendering engine through specialized geometry elements, vertex declarations, and `ShaderData` uniform configurations. They leverage `ShaderDefine` flags to enable or disable specific module calculations on the GPU.

**Code-to-Render Pipeline Bridge**
```mermaid
graph LR
    subgraph "Entity Space"
        SPR["ShurikenParticleRenderer"]
        S2DR["ShurikenParticle2DRenderer"]
        VFXR["VFXRenderer"]
    end

    subgraph "Driver Space"
        ISD["ShaderData"]
        RE["RenderElement"]
    end

    subgraph "GPU Space"
        DT["DrawType"]
        MT["MeshTopology"]
        VB["VertexBuffer3D"]
    end

    SPR --> ISD
    S2DR --> RE
    VFXR --> RE
    ISD --> VB
    RE --> DT
    RE --> MT
```
Sources: [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:107-151](), [src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts:28-51]()

## Common Module Features

Both particle and VFX systems rely on modular structures to govern behavior over time, such as emission rates, life cycles, and shape bounding volumes.

| Subsystem | Core Component | Render Node | Key Modules / Features |
| :--- | :--- | :--- | :--- |
| **3D Shuriken** | `ShurikenParticleSystem` [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:65]() | `ShurikenParticleRenderer` [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37]() | Emission, VelocityOverLifetime, ColorOverLifetime, SizeOverLifetime, RotationOverLifetime, Shape |
| **2D & Trails** | `ShurikenParticle2DSystem` | `ShurikenParticle2DRenderer`, `Trail2DRender` | 2D Shuriken modules, `TrailGeometry`, `Line2DRender` |
| **VFX Graph** | `VisualEffect` | `VFXRenderer` | `VFXAsset`, spawner tasks, shader expression evaluation, billboard/line geometries |

Sources: [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:65-131](), [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37-57]()

## Child Pages

For deep technical details on implementation, shader integration, and specific rendering techniques, refer to the following sub-pages:

*   **[3D Particle System (ShuriKen)](#8.1)** — Document 3D particle system architecture including `ShurikenParticleSystem`, `ShurikenParticleRenderer`, particle modules, and instanced rendering via `SubMeshInstanceBatch`.
*   **[2D Particles and Trail Rendering](#8.2)** — Document the 2D particle system, particle 2D shaders, `Trail2DRender`, and `Trail3D` (`TrailRenderer`, `TrailGeometry`, `TrailFilter`).
*   **[VFX Graph System](#8.3)** — Document the `laya/vfx` module: `VisualEffect` component, `VFXAsset`, `VFXRenderer`, particle and static-mesh systems, and spawner tasks.

---

# Page: 3D Particle System (ShuriKen)

# 3D Particle System (ShuriKen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/d3/core/scene/SceneRenderManager.ts
- src/layaAir/laya/particle/d3/ShurikenParticleData.ts
- src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts
- src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts
- src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts
- src/layaAir/laya/particle/d3/module/Emission.ts

</details>



This document covers the 3D Shuriken particle system architecture in LayaAir, detailing `ShurikenParticleSystem`, `ShurikenParticleRenderer`, particle modules, gradients, instanced rendering via `ShurikenParticleInstanceSystem`, and shader integration.

## Overview and System Architecture

The 3D particle system in LayaAir is structured around `ShurikenParticleSystem` (which inherits from `GeometryElement`) [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:65]() and `ShurikenParticleRenderer` (which extends `BaseRender`) [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37](). The particle system manages particle generation, timing, buffer updates, and sliding-window life cycles, while the renderer coordinates shader uniforms, render modes, and culling bounds.

```mermaid
graph TD
    subgraph "Scene & Component Space"
        S3D["Sprite3D"]
        SPR["ShurikenParticleRenderer"]
    end

    subgraph "Core Particle Architecture"
        SPS["ShurikenParticleSystem"]
        SPIS["ShurikenParticleInstanceSystem"]
        SPD["ShurikenParticleData"]
    end

    subgraph "Rendering & Driver Space"
        RE["RenderElement"]
        VB["VertexBuffer3D"]
        IB["IndexBuffer3D"]
        SD["ShaderData"]
    end

    S3D --> SPR
    SPR --> SPS
    SPS --> SPIS
    SPS --> SPD
    SPS --> VB
    SPS --> IB
    SPR --> SD
    SPR --> RE
```

Sources: [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:65-110](), [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37-57](), [src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts:28-32]()

## Particle Modules and Data Generation

Particle behavior, emission rates, and property modulation over time are controlled through dedicated sub-modules. `ShurikenParticleData` evaluates these parameters using `GradientDataNumber` and `GradientColor` across the normalized lifetime of each particle.

### Key Modules

| Module Class | Role & Implementation Pointer |
| :--- | :--- |
| `Emission` | Controls particle spawn frequency (`emissionRate`), distance emission (`emissionRateOverDistance`), and burst schedules (`_bursts`) [src/layaAir/laya/particle/d3/module/Emission.ts:8-42]() |
| `BaseShape` | Base class for emitter geometries (Box, Cone, Sphere, Hemisphere, Circle) determining initial positions and directions |
| `VelocityOverLifetime` | Modifies particle velocity dynamically over its lifetime |
| `ColorOverLifetime` | Animates particle tint and alpha channels via `GradientColor` [src/layaAir/laya/particle/d3/ShurikenParticleData.ts:150-153]() |
| `SizeOverLifetime` | Scales particle dimensions over time |
| `RotationOverLifetime` | Controls angular velocity and rotation changes |
| `TextureSheetAnimation` | Manages UV frame sheet indexing for animated sprites |

Sources: [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:127-132](), [src/layaAir/laya/particle/d3/module/Emission.ts:8-55](), [src/layaAir/laya/particle/d3/ShurikenParticleData.ts:150-173]()

### Data Evaluation Flow

```mermaid
graph LR
    subgraph "Code Entity Space"
        SPS["ShurikenParticleSystem._updateEmission()"]
        SPD["ShurikenParticleData.create()"]
        COL["ColorOverLifetime.evaluateColorRGB()"]
        GDN["GradientDataNumber"]
    end

    SPS --> SPD
    SPD --> COL
    SPD --> GDN
```

Sources: [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:116-125](), [src/layaAir/laya/particle/d3/ShurikenParticleData.ts:90-114]()

## Instanced Rendering via ShurikenParticleInstanceSystem

To maximize rendering throughput and minimize draw calls, LayaAir supports instanced particle rendering through `ShurikenParticleInstanceSystem`. When `renderMode` is set to mesh mode (`4`), vertex attributes are split into static mesh vertex buffers and dynamic instance buffers (`_instanceParticleVertexBuffer`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        SPIS["ShurikenParticleInstanceSystem"]
        IMV["_initMeshVertex()"]
        IBD["_initBufferDatas()"]
        VB["VertexBuffer3D"]
    end

    SPIS --> IBD
    IBD --> IMV
    IMV --> VB
```

Sources: [src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts:28-51](), [src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts:56-113](), [src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts:119-154]()

## Shader Integration and Render Modes

The `ShurikenParticleRenderer` manages shader definitions according to the selected `renderMode`:
- `0`: Billboard (facing camera) [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:100-113]()
- `1`: Stretched Billboard [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:114-116]()
- `2`: Horizontal Billboard [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:117-119]()
- `3`: Vertical Billboard [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:120-122]()
- `4`: Mesh Mode (using 3D Mesh geometry) [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:123-126]()

Shader initialization is handled via `ParticleShuriKenShaderInit`, registering shader declarations such as `ShuriKenParticle3DShaderDeclaration.SHADERDEFINE_RENDERMODE_BILLBOARD` on the material's `ShaderData` instance [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:109-146]().

Sources: [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37-151](), [src/layaAir/laya/particle/d3/ShuriKenParticle3DShaderDeclaration.ts:1-25]()

---

# Page: 2D Particles and Trail Rendering

# 2D Particles and Trail Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/particle2d-regression.test.cjs
- src/layaAir/laya/Light2D/Shader/LightAndShadowGen/LightAndShadowGenShader2D.ts
- src/layaAir/laya/Light2D/Shader/LightGen/LightGenShader2D.ts
- src/layaAir/laya/Light2D/Shader/ShadowGen/ShadowGenShader2D.ts
- src/layaAir/laya/Line2D/Line2DRender.ts
- src/layaAir/laya/Line2D/shader/2DLine.fs
- src/layaAir/laya/Line2D/shader/2DLine.vs
- src/layaAir/laya/Line2D/shader/Line2DShader.ts
- src/layaAir/laya/particle/d2/Particle2DShader.ts
- src/layaAir/laya/particle/d2/ShurikenParticle2DRenderer.ts
- src/layaAir/laya/particle/d2/ShurikenParticle2DSystem.ts
- src/layaAir/laya/particle/d2/module/Shape2DModule.ts
- src/layaAir/laya/particle/d2/shader/Curve.glsl
- src/layaAir/laya/particle/d2/shader/Particle2DCommon.glsl
- src/layaAir/laya/particle/d2/shader/Particle2DFrag.glsl
- src/layaAir/laya/particle/d2/shader/Particle2DLifetimeColor.glsl
- src/layaAir/laya/particle/d2/shader/Particle2DLifetimeRotation.glsl
- src/layaAir/laya/particle/d2/shader/Particle2DLifetimeSize.glsl
- src/layaAir/laya/particle/d2/shader/Particle2DLifetimeVelocity.glsl
- src/layaAir/laya/particle/d2/shader/Particle2DTextureSheetAnimation.glsl
- src/layaAir/laya/particle/d2/shader/Particle2DVertex.glsl
- src/layaAir/laya/trail/trail2D/Shader/Trail2DShaderInit.ts
- src/layaAir/laya/trail/trail2D/Trail2DRender.ts
- src/layaAir/laya/trail/trailCommon/RenderFeatureComman/Trail/TrailGeometry.ts
- src/layaAir/laya/trail/trailCommon/RenderFeatureComman/Trail/TrailShaderCommon.ts
- src/layaAir/laya/trail/trailCommon/RenderFeatureComman/TrailBaseFilter.ts

</details>



The purpose and scope of this document is to detail the 2D particle system (`ShurikenParticle2DRenderer`, `ShurikenParticle2DSystem`, `Particle2D shaders`), `Trail2DRender`, line rendering (`Line2DRender`), and `Trail3D` components, as well as how they integrate with the 2D rendering pipeline and underlying buffer management in LayaAir.

Sources: [src/layaAir/laya/particle/d2/ShurikenParticle2DRenderer.ts:1-28](), [src/layaAir/laya/particle/d2/ShurikenParticle2DSystem.ts:36-128](), [src/layaAir/laya/trail/trail2D/Trail2DRender.ts:21-32]()

---

## 2D Shuriken Particle System

The 2D particle system is modeled after the Shuriken architecture used in 3D, adapted for 2D coordinate spaces and integrated with `Sprite` nodes. It consists of a controller (`ShurikenParticle2DSystem`) and a renderer (`ShurikenParticle2DRenderer`).

### Core Architecture

The system follows a data-driven approach where the `ShurikenParticle2DSystem` manages particle lifecycles, emission, and module updates, while the `ShurikenParticle2DRenderer` handles the translation of particle states into GPU buffers.

| Class | Responsibility |
| :--- | :--- |
| `ShurikenParticle2DSystem` | Manages emission logic, particle pools, and module data (Velocity, Color, Size, etc.) [src/layaAir/laya/particle/d2/ShurikenParticle2DSystem.ts:36-121]() |
| `ShurikenParticle2DRenderer` | Inherits from `BaseRenderNode2D`. Manages `ShaderData` and geometry updates for the 2D pipeline [src/layaAir/laya/particle/d2/ShurikenParticle2DRenderer.ts:10-27]() |
| `Particle2DGeomotry` | Encapsulates the `IRenderGeometryElement` for particle rendering [src/layaAir/laya/particle/d2/ShurikenParticle2DRenderer.ts:23-23]() |
| `Particle2DShader` | Static class that initializes and maps 2D particle-specific shader uniforms and defines [src/layaAir/laya/particle/d2/Particle2DShader.ts:16-49]() |

### Data Flow: Emission to Render
The following diagram illustrates how a particle is initialized and eventually rendered, bridging natural language system concepts to actual code entities.

**Particle 2D System Flow**
```mermaid
graph TD
    subgraph "LogicSpace [ShurikenParticle2DSystem]"
        A["play() [src/layaAir/laya/particle/d2/ShurikenParticle2DSystem.ts:151-166]"] --> B["_emit() [src/layaAir/laya/particle/d2/ShurikenParticle2DSystem.ts:179-191]"]
        B --> C["_initParticlePool() [src/layaAir/laya/particle/d2/ShurikenParticle2DSystem.ts:127-127]"]
        C --> D["getPositionAndDirection() [src/layaAir/laya/particle/d2/ShurikenParticle2DSystem.ts:168-177]"]
    end

    subgraph "DataSpace [ShurikenParticle2DRenderer]"
        D --> E["_initRender() [src/layaAir/laya/particle/d2/ShurikenParticle2DRenderer.ts:174-185]"]
        E --> F["fillParticleData() [src/layaAir/laya/particle/d2/ShurikenParticle2DRenderer.ts:174-181]"]
    end

    subgraph "GPUSpace [Particle2DShader]"
        F --> G["Particle2DShader.init() [src/layaAir/laya/particle/d2/Particle2DShader.ts:61-84]"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
```
Sources: [src/layaAir/laya/particle/d2/ShurikenParticle2DSystem.ts:123-191](), [src/layaAir/laya/particle/d2/Particle2DShader.ts:61-84]()

### Key Implementation Details
- **Coordinate Space**: Supports particle configurations via modules like `Shape2DModule` which determines initial spawn positioning and rotation alignment [src/layaAir/laya/particle/d2/module/Shape2DModule.ts:8-32]().
- **Module Updates**: Uses bitwise flags (`Particle2DSystemDirtyFlagBits`) to track which modules (Velocity, Color, Size, Rotation, TextureSheetAnimation) need re-uploading or shader re-definition [src/layaAir/laya/particle/d2/ShurikenParticle2DSystem.ts:27-54]().
- **Shader Uniform Mapping**: The `Particle2DShader.init()` function registers uniforms like `u_GradientRGB`, `u_VelocityCurveMinX`, and `u_SizeCurveMaxX` to the global uniform map [src/layaAir/laya/particle/d2/Particle2DShader.ts:61-135]().

Sources: [src/layaAir/laya/particle/d2/ShurikenParticle2DSystem.ts:27-121](), [src/layaAir/laya/particle/d2/Particle2DShader.ts:16-135](), [src/layaAir/laya/particle/d2/module/Shape2DModule.ts:8-32]()

---

## 2D Trail Rendering

The `Trail2DRender` component creates ribbon-like trails behind moving 2D objects. It bridges 3D trail logic (geometry generation) with the 2D rendering context.

### Trail Components

- **Trail2DRender**: The main component attached to a `Sprite`. It manages the `TrailBaseFilter` and coordinates with the 2D render pass [src/layaAir/laya/trail/trail2D/Trail2DRender.ts:21-31]()
- **TrailBaseFilter**: Handles the logic of adding new vertices based on distance and time, and managing vertex disappearance [src/layaAir/laya/trail/trail2D/Trail2DRender.ts:168-172]()
- **TrailGeometry**: Manages the low-level vertex and index buffers. It calculates the "ribbon" mesh by extending vertices perpendicular to the movement direction [src/layaAir/laya/trail/trailCommon/RenderFeatureComman/Trail/TrailGeometry.ts:20-88]()

### Rendering Pipeline Integration
The `Trail2DRender` bypasses standard matrix transformations when necessary (`_renderHandle.needUseMatrix = false`), as trail vertices are calculated directly in world space [src/layaAir/laya/trail/trail2D/Trail2DRender.ts:184-184](). During pre-rendering, it updates active segment buffers using elapsed timer deltas [src/layaAir/laya/trail/trail2D/Trail2DRender.ts:192-196]().

**Trail 2D Code Entity Relationship**
```mermaid
classDiagram
    class BaseRenderNode2D {
        <<Component>>
        #_renderElements: IRenderElement2D[]
        #_spriteShaderData: ShaderData
    }
    class Trail2DRender {
        -_trailFilter: TrailBaseFilter
        +texture: BaseTexture
        +color: Color
        +_initRender() [src/layaAir/laya/trail/trail2D/Trail2DRender.ts:174-185]
        +onPreRender() [src/layaAir/laya/trail/trail2D/Trail2DRender.ts:192-204]
    }
    class TrailBaseFilter {
        +time: number
        +minVertexDistance: number
    }
    class TrailGeometry {
        -_geometryElementOBj: IRenderGeometryElement
        -_resizeData() [src/layaAir/laya/trail/trailCommon/RenderFeatureComman/Trail/TrailGeometry.ts:93-121]
        -_resetData() [src/layaAir/laya/trail/trailCommon/RenderFeatureComman/Trail/TrailGeometry.ts:126-150]
    }

    BaseRenderNode2D <|-- Trail2DRender
    Trail2DRender *-- TrailBaseFilter
    TrailBaseFilter *-- TrailGeometry
```
Sources: [src/layaAir/laya/trail/trail2D/Trail2DRender.ts:21-185](), [src/layaAir/laya/trail/trailCommon/RenderFeatureComman/Trail/TrailGeometry.ts:20-150]()

---

## Line Rendering (Line2DRender)

The `Line2DRender` provides specialized 2D segment rendering with support for dashed lines, width adjustments, and texture tiling.

- **Dashed Lines**: Controlled via `enableDashedMode`, `dashedLength`, `dashedPercent`, and `dashedOffset`. These values are packed into `_dashedValue` (`Vector3`) and passed to the shader via uniforms [src/layaAir/laya/Line2D/Line2DRender.ts:56-185]()
- **Geometry & Buffers**: Uses dedicated vertex buffers (`_positionVertexBuffer`, `_lineLengthVertexBuffer`) to stream position and length data dynamically when the `positions` array is updated [src/layaAir/laya/Line2D/Line2DRender.ts:70-91]().
- **Materials**: Uses `LineShader` initialized with `ShaderFeatureType.D2_BaseRenderNode2D` and custom blend/depth settings [src/layaAir/laya/Line2D/Line2DRender.ts:31-44]().

Sources: [src/layaAir/laya/Line2D/Line2DRender.ts:25-185](), [src/layaAir/laya/Line2D/shader/2DLine.vs:35-68](), [src/layaAir/laya/Line2D/shader/2DLine.fs:24-45]()

---

## Shader Implementation and Uniforms

Both systems rely on shared shader libraries and uniform conventions for rendering parameters.

- **TrailShaderCommon**: Initializes global uniform maps for `"TrailRender"`, including `u_CurTime`, `u_LifeTime`, and `u_WidthCurve` [src/layaAir/laya/trail/trailCommon/RenderFeatureComman/Trail/TrailShaderCommon.ts:30-40]().
- **Shader Initalization**: `Trail2DShaderInit` configures the `Trail2D` shader pipeline, default blend modes, and depth state [src/layaAir/laya/trail/trail2D/Shader/Trail2DShaderInit.ts:12-30]().
- **Particle Shaders**: `Particle2DShader` compiles and registers include files such as `Particle2DCommon.glsl`, `Particle2DVertex.glsl`, and lifetime-specific logic snippets [src/layaAir/laya/particle/d2/Particle2DShader.ts:61-73]().

Sources: [src/layaAir/laya/trail/trailCommon/RenderFeatureComman/Trail/TrailShaderCommon.ts:9-66](), [src/layaAir/laya/trail/trail2D/Shader/Trail2DShaderInit.ts:11-30](), [src/layaAir/laya/particle/d2/Particle2DShader.ts:61-73](), [src/layaAir/laya/particle/d2/shader/Particle2DCommon.glsl:1-99]()

---

# Page: VFX Graph System

# VFX Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/vfx/ModuleDef.ts
- src/layaAir/laya/vfx/ShaderExpressionEvaluator.ts
- src/layaAir/laya/vfx/VFXAsset.ts
- src/layaAir/laya/vfx/VFXAssetParser.ts
- src/layaAir/laya/vfx/VFXBillboardGeometry.ts
- src/layaAir/laya/vfx/VFXEventAttribute.ts
- src/layaAir/laya/vfx/VFXFrameTime.ts
- src/layaAir/laya/vfx/VFXGeometry.ts
- src/layaAir/laya/vfx/VFXLineGeometry.ts
- src/layaAir/laya/vfx/VFXLineStripGeometry.ts
- src/layaAir/laya/vfx/VFXLoader.ts
- src/layaAir/laya/vfx/VFXRenderer.ts
- src/layaAir/laya/vfx/VisualEffect.ts
- src/layaAir/laya/vfx/shader/BlueprintPixelVertexVFX.glsl
- src/layaAir/laya/vfx/systems/VFXParticleSystem.ts
- src/layaAir/laya/vfx/systems/VFXSpawnerTask.ts
- src/layaAir/laya/vfx/systems/VFXStaticMeshSystem.ts

</details>



## Purpose and Scope
The VFX Graph System (`laya/vfx` module) provides a data-driven, compute-shader-accelerated visual effects pipeline in LayaAir. It mirrors modern node-based VFX workflows (such as Unity's VFX Graph), supporting particle simulation, spawner task orchestration, static mesh bindings, custom shader expressions, procedural billboard/strip/line geometries, and GPU-driven rendering loops.

---

## 1. Core Architecture and Component Model (`VisualEffect` & `VFXAsset`)

The VFX runtime centers around the `VisualEffect` component, which extends the base `Script` component and attaches to a `Sprite3D` node in the 3D scene graph (`[src/layaAir/laya/vfx/VisualEffect.ts:52-94]()`). It manages an instance of `VFXAsset`, which holds the serialized graph description, system configurations, and compute shaders.

When an asset is assigned, `VisualEffect` verifies if the rendering backend supports compute shaders (`[src/layaAir/laya/vfx/VisualEffect.ts:107-112]()`). If supported, it allocates buffer resources, initializes system tasks, and processes property overrides via `propertyOverrides` JSON strings (`[src/layaAir/laya/vfx/VisualEffect.ts:121-126]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["VFX Component"] --> B["Asset Parser"]
        B --> C["Spawner & Particle Systems"]
        C --> D["Compute Pipeline & Render Geometries"]
    end
    subgraph "Code Entity Space"
        E["VisualEffect"] --> F["VFXAssetParser"]
        F --> G["VFXSpawnerSystem / VFXParticleSystem"]
        G --> H["VFXGeometry / VFXBillboardGeometry / VFXRenderer"]
    end
```
Sources: `[src/layaAir/laya/vfx/VisualEffect.ts:52-128]`, `[src/layaAir/laya/vfx/VFXAssetParser.ts:26-51]()`

### Asset Parsing Pipeline
`VFXAssetParser` deserializes `.vfx` or `.lvfx` JSON data into structured descriptors (`[src/layaAir/laya/vfx/VFXAssetParser.ts:26-51]()`). It parses update modes (`VFXUpdateMode`), prewarm settings, and populates an array of system descriptors (`VFXSystemType`), which include spawner tasks (`VFXSpawnerTaskType`), particle capacities, initialize/update/output compute shaders, and static mesh bindings.

Sources: `[src/layaAir/laya/vfx/VFXAssetParser.ts:26-121]`, `[src/layaAir/laya/vfx/VFXAsset.ts:9-125]()`

---

## 2. Spawner Tasks and Simulation Systems

VFX execution is split into discrete systems managed under the `VisualEffect` execution loop: spawner systems, particle simulation systems, and static mesh systems.

### Spawner Tasks
Spawner tasks control *when* and *how many* particles or events are triggered. They inherit from `VFXSpawnerTask` (`[src/layaAir/laya/vfx/systems/VFXSpawnerTask.ts:18-45]()`):
- `VFXSpawnerConstantRate`: Emits particles at a constant rate per second (`[src/layaAir/laya/vfx/systems/VFXSpawnerTask.ts:48-70]()`).
- `VFXSpawnerSingleBurst`: Fires a burst of particles after a delay, supporting loop-index-based modulo counts (`[src/layaAir/laya/vfx/systems/VFXSpawnerTask.ts:73-140]()`).
- `VFXSpawnerOverDistance`: Emits particles based on the world-space positional delta of the owner `Sprite3D` (`[src/layaAir/laya/vfx/systems/VFXSpawnerTask.ts:143-188]()`).
- `VFXSpawnerCustomWrapper`: Delegates spawn count calculation to user-registered callback functions (`[src/layaAir/laya/vfx/systems/VFXSpawnerTask.ts:192-213]()`).

### Particle and Static Mesh Systems
- `VFXParticleSystem`: Manages GPU buffer lifecycles (Dead lists, Alive lists, Attribute buffers, and Indirect draw buffers) and dispatches compute shaders for initialization, updating, and event handling (`[src/layaAir/laya/vfx/systems/VFXParticleSystem.ts:133-140]()`).
- `VFXStaticMeshSystem`: Renders non-particle static meshes that follow the owner transform, supporting graph-driven property bindings for position, rotation, scale, and color (`[src/layaAir/laya/vfx/systems/VFXStaticMeshSystem.ts:23-90]()`).

```mermaid
graph TD
    VS["VFXSpawnerSystem"] --> ST["VFXSpawnerTask subclasses"]
    ST --> |"ConstantRate / SingleBurst / OverDistance"| PS["VFXParticleSystem"]
    PS --> CS["Compute Shaders (Init / Update)"]
    SMS["VFXStaticMeshSystem"] --> SM["MeshRenderer & Bindings"]
```
Sources: `[src/layaAir/laya/vfx/systems/VFXSpawnerTask.ts:18-213]`, `[src/layaAir/laya/vfx/systems/VFXStaticMeshSystem.ts:23-153]()`

---

## 3. Rendering, Geometry, and Materials

The rendering architecture binds GPU buffers directly to geometry elements without CPU-side vertex transformation overhead.

### Geometry Elements
- `VFXGeometry`: Handles mesh-based particles using indirect draw commands (`DrawElementIndirect`) and binds instance attribute buffers (`[src/layaAir/laya/vfx/VFXGeometry.ts:48-161]()`).
- `VFXBillboardGeometry`: Procedurally generates billboard vertices (Quad, Triangle, Octagon) via `gl_VertexID` in the vertex shader, eliminating static vertex buffer allocations (`[src/layaAir/laya/vfx/VFXBillboardGeometry.ts:35-113]()`).
- `VFXRenderer`: Manages material caching, blend mode applications, and fallback procedural textures such as `getDefaultDotTexture()` (`[src/layaAir/laya/vfx/VFXRenderer.ts:38-100]()`).

Sources: `[src/layaAir/laya/vfx/VFXGeometry.ts:48-174]`, `[src/layaAir/laya/vfx/VFXBillboardGeometry.ts:35-126]`, `[src/layaAir/laya/vfx/VFXRenderer.ts:38-1267]()`

---

## 4. Shader Expression Evaluation

The `ShaderExpressionEvaluator` evaluates node-based operator graphs (`ExprGraph`) at runtime to compute material uniforms, gradients, and curves from VFX parameters (`[src/layaAir/laya/vfx/ShaderExpressionEvaluator.ts:51-67]()`).

```mermaid
graph LR
    EG["ExprGraph"] --> SEE["ShaderExpressionEvaluator"]
    SEE --> EEC["ExprEvalContext"]
    EEC --> PV["Property Values / Overrides"]
    SEE --> MU["Material Uniform Updates"]
```
Sources: `[src/layaAir/laya/vfx/ShaderExpressionEvaluator.ts:40-67]`

### Per-Particle Data Flow in Shaders
GLSL extensions like `BlueprintPixelVertexVFX.glsl` handle per-particle attributes (such as `a_AttrPosition`, `a_AttrColor`, `a_AttrRotation`, `a_AttrScale`) and pass them to fragment shaders via varyings (`v_TexIndex`, `v_NormalizedAge`) (`[src/layaAir/laya/vfx/shader/BlueprintPixelVertexVFX.glsl:39-121]()`).

Sources: `[src/layaAir/laya/vfx/ShaderExpressionEvaluator.ts:51-137]`, `[src/layaAir/laya/vfx/shader/BlueprintPixelVertexVFX.glsl:1-123]()`

---

# Page: Physics Systems

# Physics Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/checkJsBytecode.mjs
- scripts/checkJsBytecodeWorker.mjs
- scripts/physics2d-regression.test.cjs
- src/layaAir/jsLibs/bullet.js
- src/layaAir/jsLibs/bullet.wasm
- src/layaAir/jsLibs/bullet.wasm.js
- src/layaAir/jsLibs/laya.Box2D.js
- src/layaAir/jsLibs/laya.Box2D.wasm.js
- src/layaAir/jsLibs/laya.Box2D.wasm.wasm
- src/layaAir/jsLibs/physx.release.js
- src/layaAir/jsLibs/physx.release.wasm
- src/layaAir/jsLibs/physx.wasm.js
- src/layaAir/laya/Physics3D/Bullet/Vehicle/btVehicle.ts
- src/layaAir/laya/Physics3D/Bullet/Vehicle/btWheelCollider.ts
- src/layaAir/laya/Physics3D/PhysX/pxPhysicsCreateUtil.ts
- src/layaAir/laya/physics/Collider2D/ColliderBase.ts
- src/layaAir/laya/physics/Physics2D.ts
- src/layaAir/laya/physics/Physics2DOption.ts
- src/layaAir/laya/physics/Physics2DWorldManager.ts
- src/layaAir/laya/physics/RigidBody.ts
- src/layaAir/laya/physics/Shape/BoxShape2D.ts
- src/layaAir/laya/physics/Shape/ChainShape2D.ts
- src/layaAir/laya/physics/Shape/CircleShape2D.ts
- src/layaAir/laya/physics/Shape/EdgeShape2D.ts
- src/layaAir/laya/physics/Shape/Physics2DShapeBase.ts
- src/layaAir/laya/physics/Shape/PolygonShape2D.ts
- src/layaAir/laya/physics/StaticCollider.ts
- src/layaAir/laya/physics/factory/IPhysics2DFactory.ts
- src/layaAir/laya/physics/factory/physics2DwasmFactory.ts
- tests/physics/box2d-regression.cjs
- tests/physics/bullet-behavior.json

</details>



LayaAir provides a comprehensive physics integration that supports both 2D and 3D simulation environments. The system is designed to be pluggable, allowing for different backends (like Box2D for 2D, or Bullet and PhysX for 3D) while providing a unified component-based API for developers.

## System Architecture Overview

The physics system in LayaAir acts as a bridge between the mathematical simulation world and the visual scene graph. Components like `RigidBody` and `PhysicsColliderComponent` synchronize the transformations of `Sprite` (2D) and `Sprite3D` (3D) nodes with their physical counterparts.

### 2D vs 3D Physics Entity Mapping

The following diagram illustrates how natural language physics concepts map to specific code entities within the LayaAir framework.

**Entity Mapping: Concepts to Code**
```mermaid
graph TD
    subgraph "2D Physics Space (Box2D)"
        A1["2D Rigidbody"] --> B1["laya.physics.RigidBody"]
        A2["2D Static Collider"] --> B2["laya.physics.StaticCollider"]
        A3["2D World Manager"] --> B3["laya.physics.Physics2DWorldManager"]
        A4["2D Factory"] --> B4["laya.physics.factory.physics2DwasmFactory"]
    end

    subgraph "3D Physics Space (Bullet/PhysX)"
        C1["3D Rigidbody"] --> D1["laya.d3.physics.Rigidbody3D"]
        C2["3D Static Collider"] --> D2["laya.d3.physics.PhysicsCollider"]
        C3["3D Character Controller"] --> D3["laya.d3.physics.CharacterController"]
        C4["3D Shape Base"] --> D4["laya.d3.physics.shape.Physics3DColliderShape"]
    end

    B1 -- "Syncs to" --> E1["laya.display.Sprite"]
    D1 -- "Syncs to" --> E2["laya.d3.core.Sprite3D"]
```
Sources: [src/layaAir/laya/physics/RigidBody.ts:22-22](), [src/layaAir/laya/physics/StaticCollider.ts:13-13](), [src/layaAir/laya/physics/Physics2DWorldManager.ts:21-21](), [src/layaAir/laya/d3/physics/Rigidbody3D.ts:14-14](), [src/layaAir/laya/d3/physics/PhysicsCollider.ts:12-12](), [src/layaAir/laya/d3/physics/CharacterController.ts:14-14]()

---

## 9.1. 2D Physics (Box2D)

The 2D physics system is built upon the Box2D engine, specifically utilizing a WASM-based factory `physics2DwasmFactory` for high performance [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:13-13](). It manages collision detection, rigid body dynamics, and various joint constraints.

### Key Components
- **RigidBody**: The core component that binds a `Sprite` to the physics world. It supports `dynamic` (affected by gravity) and `kinematic` (moved by velocity/force) types [src/layaAir/laya/physics/RigidBody.ts:126-126]().
- **StaticCollider**: Used for non-moving physical objects like floors or walls, defaulting to a `static` body type [src/layaAir/laya/physics/StaticCollider.ts:14-36]().
- **Physics2DWorldManager**: Manages the `b2World` instance for a scene, handling parameters like `gravity`, `pixelRatio`, and simulation iterations [src/layaAir/laya/physics/Physics2DWorldManager.ts:21-47]().
- **Shapes & Joints**: Includes shapes like `Physics2DShapeBase` and joint constraints (DistanceJoint, RevoluteJoint, WheelJoint, etc.).

For detailed documentation on 2D physics implementation, shapes, joints, debug drawing, and the Box2D WASM factory, see **[2D Physics (Box2D)](#9.1)**.

Sources: [src/layaAir/laya/physics/Physics2D.ts:18-18](), [src/layaAir/laya/physics/RigidBody.ts:22-22](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:104-112]()

---

## 9.2. 3D Physics (Bullet and PhysX)

LayaAir 3D supports multiple physics backends (Bullet and PhysX) via an abstraction layer initialized through utilities like `pxPhysicsCreateUtil` [src/layaAir/laya/Physics3D/PhysX/pxPhysicsCreateUtil.ts:48-48]().

### Core Features
- **Rigidbody3D**: Manages 3D dynamics including mass, damping, and gravity configuration.
- **CharacterController**: A specialized controller for player characters, handling slopes, step heights, and collision responses.
- **Collision Shapes & Constraints**: Pluggable shapes (Box, Sphere, Capsule, Mesh) and constraints (ConfigurableJoint, FixedConstraint).
- **PhysicsSimulation**: Manages the 3D physics tick loop and raycasting within `Scene3D`.

For detailed documentation on 3D physics implementation, constraint types, colliders, and the pluggable Bullet/PhysX WASM backends, see **[3D Physics (Bullet and PhysX)](#9.2)**.

Sources: [src/layaAir/laya/Physics3D/PhysX/pxPhysicsCreateUtil.ts:48-48]()

---

## Initialization and Lifecycle

Physics systems are initialized during engine startup. For 2D, `Physics2D.I.enable()` prepares the WASM factory [src/layaAir/laya/physics/Physics2D.ts:97-110](). The simulation is typically stepped every frame via `ILaya.physicsTimer` [src/layaAir/laya/physics/Physics2D.ts:124-126]().

**Physics Lifecycle Flow**
```mermaid
sequenceDiagram
    participant Engine as "Laya Engine"
    participant P2D as "Physics2D (Singleton)"
    participant Factory as "physics2DwasmFactory"
    participant Manager as "Physics2DWorldManager"

    Engine->>P2D: "enable()"
    P2D->>Factory: "initialize()"
    Factory-->>P2D: "Promise Resolved"
    
    loop "Every Frame (physicsTimer)"
        P2D->>Factory: "update(delta)"
        Factory->>Manager: "update(delta)"
        P2D->>P2D: "_updatePhysicsTransformToRender()"
    end
```
Sources: [src/layaAir/laya/physics/Physics2D.ts:72-84](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:203-204](), [src/layaAir/laya/physics/Physics2D.ts:124-126]()

### Comparison of 2D and 3D Systems

| Feature | 2D Implementation | 3D Implementation |
| :--- | :--- | :--- |
| **Main Component** | `RigidBody` [src/layaAir/laya/physics/RigidBody.ts:23]() | `Rigidbody3D` |
| **Static Component** | `StaticCollider` [src/layaAir/laya/physics/StaticCollider.ts:14]() | `PhysicsCollider` |
| **Base Shape** | `Physics2DShapeBase` [src/layaAir/laya/physics/Shape/Physics2DShapeBase.ts:13]() | `Physics3DColliderShape` |
| **World Manager** | `Physics2DWorldManager` [src/layaAir/laya/physics/Physics2DWorldManager.ts:21]() | `PhysicsSimulation` (internal to Scene3D) |
| **Unit Conversion** | `toPhysicsX` / `toRenderX` [src/layaAir/laya/physics/Physics2D.ts:152-160]() | Direct 3D Coordinates |

Sources: [src/layaAir/laya/physics/RigidBody.ts:23-23](), [src/layaAir/laya/physics/StaticCollider.ts:14-14](), [src/layaAir/laya/physics/Physics2DWorldManager.ts:21-21](), [src/layaAir/laya/physics/Shape/Physics2DShapeBase.ts:13-13](), [src/layaAir/laya/physics/Physics2D.ts:152-160]()

---

# Page: 2D Physics (Box2D)

# 2D Physics (Box2D)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/physics2d-regression.test.cjs
- src/layaAir/laya/Line2D/Draw2DLineCMD.ts
- src/layaAir/laya/display/Scene2DSpecial/RenderCMD2D/DrawMesh2DCMD.ts
- src/layaAir/laya/display/Scene2DSpecial/RenderCMD2D/DrawRenderElement2DCMD.ts
- src/layaAir/laya/physics/Collider2D/BoxCollider.ts
- src/layaAir/laya/physics/Collider2D/ChainCollider.ts
- src/layaAir/laya/physics/Collider2D/CircleCollider.ts
- src/layaAir/laya/physics/Collider2D/ColliderBase.ts
- src/layaAir/laya/physics/Collider2D/EdgeCollider.ts
- src/layaAir/laya/physics/Collider2D/PolygonCollider.ts
- src/layaAir/laya/physics/Physics2D.ts
- src/layaAir/laya/physics/Physics2DDebugDraw.ts
- src/layaAir/laya/physics/Physics2DOption.ts
- src/layaAir/laya/physics/Physics2DWorldManager.ts
- src/layaAir/laya/physics/Render/PhysicsDrawLine2DCMD.ts
- src/layaAir/laya/physics/Render/PhysicsLineGemetry.ts
- src/layaAir/laya/physics/Render/shader/PhysicsLine.fs
- src/layaAir/laya/physics/Render/shader/PhysicsLine.vs
- src/layaAir/laya/physics/Render/shader/PhysicsLineShader.ts
- src/layaAir/laya/physics/RigidBody.ts
- src/layaAir/laya/physics/Shape/BoxShape2D.ts
- src/layaAir/laya/physics/Shape/ChainShape2D.ts
- src/layaAir/laya/physics/Shape/CircleShape2D.ts
- src/layaAir/laya/physics/Shape/EdgeShape2D.ts
- src/layaAir/laya/physics/Shape/Physics2DShapeBase.ts
- src/layaAir/laya/physics/Shape/PolygonShape2D.ts
- src/layaAir/laya/physics/StaticCollider.ts
- src/layaAir/laya/physics/factory/IPhysics2DFactory.ts
- src/layaAir/laya/physics/factory/physics2DwasmFactory.ts
- src/layaAir/laya/physics/joint/DistanceJoint.ts
- src/layaAir/laya/physics/joint/GearJoint.ts
- src/layaAir/laya/physics/joint/JointBase.ts
- src/layaAir/laya/physics/joint/MotorJoint.ts
- src/layaAir/laya/physics/joint/MouseJoint.ts
- src/layaAir/laya/physics/joint/PrismaticJoint.ts
- src/layaAir/laya/physics/joint/PulleyJoint.ts
- src/layaAir/laya/physics/joint/RevoluteJoint.ts
- src/layaAir/laya/physics/joint/WeldJoint.ts
- src/layaAir/laya/physics/joint/WheelJoint.ts

</details>



The LayaAir 2D physics system is built upon a high-performance WebAssembly (WASM) implementation of **Box2D** (specifically C++ version 2.4.1) [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:10-13](). It provides a component-based interface to simulate rigid body dynamics, collisions, and complex mechanical constraints (joints) within a 2D coordinate system.

## System Architecture

The 2D physics system follows a "Design/Factory" pattern where high-level engine components interface with a specialized physics factory that wraps the underlying Box2D WASM module.

### Core Entity Mapping

| System Concept | Code Entity (LayaAir) | Box2D Backend Equivalent |
| :--- | :--- | :--- |
| **World Manager** | `Physics2DWorldManager` [src/layaAir/laya/physics/Physics2DWorldManager.ts:21-27]() | `b2World` [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:114-120]() |
| **Rigid Body** | `RigidBody` [src/layaAir/laya/physics/RigidBody.ts:23-23]() | `b2Body` |
| **Collision Shape** | `ColliderBase` / `BoxCollider` [src/layaAir/laya/physics/Collider2D/ColliderBase.ts:18-18](), [src/layaAir/laya/physics/Collider2D/BoxCollider.ts]() | `b2Fixture` / `b2Shape` |
| **Constraint** | `JointBase` / `RevoluteJoint` [src/layaAir/laya/physics/joint/JointBase.ts:16-16](), [src/layaAir/laya/physics/joint/RevoluteJoint.ts]() | `b2Joint` |
| **WASM Bridge** | `physics2DwasmFactory` [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:13-13]() | Emscripten Glue Code |

### Data Flow Diagram
This diagram illustrates how a `Sprite` node's transformation is synchronized with the Box2D physics simulation.

**Transformation Synchronization Flow**
```mermaid
graph TD
    subgraph "LayaAir Scene Graph"
        node_Sprite["Sprite (owner)"] -- "addComponent" --> node_RigidBody["RigidBody"]
        node_RigidBody -- "contains" --> node_Collider["ColliderBase (Shape)"]
    end

    subgraph "Physics Engine (Box2D WASM)"
        b2Body["b2Body"] -- "defines" --> b2Fixture["b2Fixture"]
        b2World["b2World"] -- "Step()" --> b2Body
    end

    node_RigidBody -- "syncs to" --> b2Body
    b2Body -- "_updatePhysicsTransformToRender()" --> node_Sprite
    
    subgraph "Physics Factory"
        WasmFactory["physics2DwasmFactory"] -- "createWorld()" --> b2World
        WasmFactory -- "createBody()" --> b2Body
    end
```
Sources: [src/layaAir/laya/physics/RigidBody.ts:14-22](), [src/layaAir/laya/physics/Physics2D.ts:58-66](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:13-15](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:109-115]()

## Physics World Management

The `Physics2DWorldManager` is responsible for the lifecycle of the `b2World`. It is managed as a scene-level component manager (`IElementComponentManager`) [src/layaAir/laya/physics/Physics2DWorldManager.ts:21-27]().

- **Initialization**: The world is created using `box2DWorldDef`, which configures gravity, pixel ratio, and iteration counts [src/layaAir/laya/physics/Physics2DWorldManager.ts:78-86]().
- **Simulation Step**: The global `Physics2D` singleton triggers the update loop via `ILaya.physicsTimer`. The time step is capped at 0.033s to prevent "tunneling" (objects passing through each other) [src/layaAir/laya/physics/Physics2D.ts:54-60](), [src/layaAir/laya/physics/Physics2D.ts:124-125]().
- **Coordinate Conversion**: Box2D uses meters, while LayaAir uses pixels. The `pixelRatio` (default 50) handles this conversion [src/layaAir/laya/physics/Physics2DWorldManager.ts:41-42]().

**Key Functions:**
- `setGravity(gravity: Vector2)`: Adjusts world gravity (stored via `_gravity`) [src/layaAir/laya/physics/Physics2DWorldManager.ts:47-47]().
- `RayCast(...)`: Performs linear intersection tests against colliders by converting Laya coordinates to physics meters [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:134-142]().
- `QueryAABB(...)`: Finds all fixtures within a specific axis-aligned bounding box [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:130-132]().

Sources: [src/layaAir/laya/physics/Physics2DWorldManager.ts:21-141](), [src/layaAir/laya/physics/Physics2D.ts:54-125](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:130-142]()

## RigidBody Component

The `RigidBody` component binds a `Sprite` to the physics world. It inherits from `ColliderBase` and acts as the primary interface for physical movement [src/layaAir/laya/physics/RigidBody.ts:23]().

### Configuration Properties
- **type**: Supports `dynamic` (affected by gravity) and `kinematic` (moved by velocity/force, unaffected by gravity) [src/layaAir/laya/physics/RigidBody.ts:119-136]().
- **allowSleep**: If true, bodies that stop moving are removed from simulation to save CPU [src/layaAir/laya/physics/RigidBody.ts:168-175]().
- **bullet**: Enables Continuous Collision Detection (CCD) for high-speed objects to prevent tunneling [src/layaAir/laya/physics/RigidBody.ts:40-41]().
- **linearDamping / angularDamping**: Simulates air resistance or friction, typically valued between 0 and 0.1 [src/layaAir/laya/physics/RigidBody.ts:31-38]().
- **gravityScale**: Adjusts how much gravity affects this specific body [src/layaAir/laya/physics/RigidBody.ts:46-47]().

Sources: [src/layaAir/laya/physics/RigidBody.ts:23-175]()

## Colliders and Shapes

Colliders define the physical volume and material properties (density, friction, restitution) of a `RigidBody`. All 2D colliders inherit from `ColliderBase` [src/layaAir/laya/physics/Collider2D/ColliderBase.ts:18]().

| Component | Description | Shape Data |
| :--- | :--- | :--- |
| `BoxCollider` | Rectangular box | `width`, `height` |
| `CircleCollider` | Simple circular shape | `radius` [src/layaAir/laya/physics/Collider2D/CircleCollider.ts]() |
| `ChainCollider` | Free-form line segments, often used for terrain | `datas` (vertices) [src/layaAir/laya/physics/Collider2D/ChainCollider.ts]() |
| `PolygonCollider` | Convex polygon | Vertices array [src/layaAir/laya/physics/Collider2D/PolygonCollider.ts]() |
| `EdgeCollider` | Single line segment | `x1, y1, x2, y2` [src/layaAir/laya/physics/Collider2D/EdgeCollider.ts]() |

### Collision Filtering
Collision rules are determined by `category`, `mask`, and `group` (now managed via shape filters) [src/layaAir/laya/physics/RigidBody.ts:52-90]().
- **Group**: If non-zero and equal, bodies always collide (if positive) or never collide (if negative) [src/layaAir/laya/physics/RigidBody.ts:54-71]().
- **Category/Mask**: Bitfield-based filtering for complex interaction layers [src/layaAir/laya/physics/RigidBody.ts:72-90]().

Sources: [src/layaAir/laya/physics/Collider2D/ColliderBase.ts:18](), [src/layaAir/laya/physics/RigidBody.ts:52-90]()

## Physics Joints (Constraints)

Joints connect two rigid bodies (or one body to a world point).

### Joint Implementation Hierarchy
```mermaid
classDiagram
    class JointBase {
        #_joint: any
        #_factory: IPhysics2DFactory
        +selfBody: ColliderBase
        +otherBody: ColliderBase
        #_createJoint()
    }
    JointBase <|-- DistanceJoint
    JointBase <|-- RevoluteJoint
    JointBase <|-- WheelJoint
    JointBase <|-- MouseJoint
    JointBase <|-- WeldJoint
    JointBase <|-- PulleyJoint
    JointBase <|-- PrismaticJoint
    JointBase <|-- MotorJoint
    JointBase <|-- GearJoint

    class DistanceJoint {
        +length: number
        +frequency: number
        +damping: number
    }
    class RevoluteJoint {
        +enableMotor: boolean
        +motorSpeed: number
    }
    class WheelJoint {
        +angle: number
        +enableLimit: boolean
    }
```
Sources: [src/layaAir/laya/physics/joint/JointBase.ts:16-43](), [src/layaAir/laya/physics/joint/DistanceJoint.ts:13-13](), [src/layaAir/laya/physics/joint/WheelJoint.ts:12-12](), [src/layaAir/laya/physics/joint/MouseJoint.ts:14-14]()

### Notable Joint Types
- **DistanceJoint**: Maintains a fixed distance between two points [src/layaAir/laya/physics/joint/DistanceJoint.ts:10-12]().
- **RevoluteJoint**: A hinge joint allowing rotation around a shared point, often used with motors.
- **WheelJoint**: Designed for vehicles; provides rotation and a spring-like suspension axis [src/layaAir/laya/physics/joint/WheelJoint.ts:9-11]().
- **MouseJoint**: Specifically for interaction, dragging a body toward the mouse cursor using `maxForce` [src/layaAir/laya/physics/joint/MouseJoint.ts:10-13]().
- **WeldJoint**: Bonds two bodies together so they move as a single unit without relative motion.

Sources: [src/layaAir/laya/physics/joint/DistanceJoint.ts:10-12](), [src/layaAir/laya/physics/joint/WheelJoint.ts:9-11](), [src/layaAir/laya/physics/joint/MouseJoint.ts:10-13]()

## Debug Drawing

LayaAir provides a visual debugger for physics shapes and joints using the `Physics2DDebugDraw` class.

- **Implementation**: It uses a `CommandBuffer2D` to batch draw commands like `PhysicsDrawLine2DCMD` and `DrawMesh2DCMD` [src/layaAir/laya/physics/Physics2DDebugDraw.ts:4-13](), [src/layaAir/laya/physics/Physics2DDebugDraw.ts:43-63]().
- **Flags**: Users can toggle visualization for Shapes, Joints, AABBs, and Center of Mass via `EPhycis2DBlit` [src/layaAir/laya/physics/Physics2DWorldManager.ts:111-116]().
- **Mesh Generation**: For complex shapes, it dynamically generates `Mesh2D` objects. `appendCircle` generates vertices for a circular fan, while `appendPolygon` triangulates convex shapes [src/layaAir/laya/physics/Physics2DDebugDraw.ts:108-169]().

Sources: [src/layaAir/laya/physics/Physics2DDebugDraw.ts:4-13](), [src/layaAir/laya/physics/Physics2DDebugDraw.ts:43-169](), [src/layaAir/laya/physics/Physics2DWorldManager.ts:111-116]()

## Box2D WASM Factory

The `physics2DwasmFactory` is the concrete implementation of `IPhysics2DFactory`. It handles the low-level communication with the Box2D WASM binary [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:13-13]().

- **Initialization**: Loads the `Box2D.wasm` module via `window.Box2D()` and initializes the factory instance [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:104-112]().
- **Memory Management**: Manages the creation and destruction of C++ objects via `this.box2d.destroy(obj)` to prevent memory leaks in the WASM heap [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:56-59](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:182-195]().
- **Update Loop**: Iterates through all active physics worlds in `worldMap` and steps the underlying `b2World` instances [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:14-14]().

Sources: [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:13-14](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:56-59](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:104-112](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:182-195]()

---

# Page: 3D Physics (Bullet and PhysX)

# 3D Physics (Bullet and PhysX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/Physics3D/Bullet/Collider/btCharacterCollider.ts
- src/layaAir/laya/Physics3D/Bullet/Collider/btCollider.ts
- src/layaAir/laya/Physics3D/Bullet/Collider/btRigidBodyCollider.ts
- src/layaAir/laya/Physics3D/Bullet/Collider/btStaticCollider.ts
- src/layaAir/laya/Physics3D/Bullet/Joint/btCustomJoint.ts
- src/layaAir/laya/Physics3D/Bullet/Joint/btFixedJoint.ts
- src/layaAir/laya/Physics3D/Bullet/Joint/btHingeJoint.ts
- src/layaAir/laya/Physics3D/Bullet/Joint/btJoint.ts
- src/layaAir/laya/Physics3D/Bullet/Joint/btSpringJoint.ts
- src/layaAir/laya/Physics3D/Bullet/Shape/btCompoundColliderShape.ts
- src/layaAir/laya/Physics3D/Bullet/Shape/btMeshColliderShape.ts
- src/layaAir/laya/Physics3D/Bullet/btPhysicsManager.ts
- src/layaAir/laya/Physics3D/PhysX/Collider/pxCharactorCollider.ts
- src/layaAir/laya/Physics3D/PhysX/Collider/pxCollider.ts
- src/layaAir/laya/Physics3D/PhysX/Collider/pxDynamicCollider.ts
- src/layaAir/laya/Physics3D/PhysX/Collider/pxStaticCollider.ts
- src/layaAir/laya/Physics3D/PhysX/Joint/PxFixedJoint.ts
- src/layaAir/laya/Physics3D/PhysX/Joint/pxD6Joint.ts
- src/layaAir/laya/Physics3D/PhysX/Joint/pxDistanceJoint.ts
- src/layaAir/laya/Physics3D/PhysX/Joint/pxJoint.ts
- src/layaAir/laya/Physics3D/PhysX/Joint/pxRevoluteJoint.ts
- src/layaAir/laya/Physics3D/PhysX/Shape/pxCapsuleColliderShape.ts
- src/layaAir/laya/Physics3D/PhysX/Shape/pxColliderShape.ts
- src/layaAir/laya/Physics3D/PhysX/Shape/pxHeightFieldShape.ts
- src/layaAir/laya/Physics3D/PhysX/Shape/pxMeshColliderShape.ts
- src/layaAir/laya/Physics3D/PhysX/pxCollisionTool.ts
- src/layaAir/laya/Physics3D/PhysX/pxPhysicsManager.ts
- src/layaAir/laya/Physics3D/interface/ICharacterController.ts
- src/layaAir/laya/Physics3D/interface/IDynamicCollider.ts
- src/layaAir/laya/Physics3D/interface/Joint/IHingeJoint.ts
- src/layaAir/laya/Physics3D/physicsEnum/ECharacterCapable.ts
- src/layaAir/laya/d3/physics/CharacterController.ts
- src/layaAir/laya/d3/physics/PhysicsCollider.ts
- src/layaAir/laya/d3/physics/PhysicsColliderComponent.ts
- src/layaAir/laya/d3/physics/PhysicsUpdateList.ts
- src/layaAir/laya/d3/physics/PhysicsVehicleComponent.ts
- src/layaAir/laya/d3/physics/Rigidbody3D.ts
- src/layaAir/laya/d3/physics/constraints/ConfigurableConstraint.ts
- src/layaAir/laya/d3/physics/constraints/ConstraintComponent.ts
- src/layaAir/laya/d3/physics/constraints/FixedConstraint.ts
- src/layaAir/laya/d3/physics/constraints/HingeConstraint.ts
- src/layaAir/laya/d3/physics/constraints/SpringConstraint.ts
- src/layaAir/laya/d3/physics/shape/BoxColliderShape.ts
- src/layaAir/laya/d3/physics/shape/CapsuleColliderShape.ts
- src/layaAir/laya/d3/physics/shape/ConeColliderShape.ts
- src/layaAir/laya/d3/physics/shape/CylinderColliderShape.ts
- src/layaAir/laya/d3/physics/shape/MeshColliderShape.ts
- src/layaAir/laya/d3/physics/shape/SphereColliderShape.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_BaseCollider.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_BuildingBlocks.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_Character.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_CollisionFiflter.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_CompoundCollider.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_ConfigurableJoint.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_ConstraintFixedJoint.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_ContinueCollisionDetection.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_Kinematic.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_MeshCollider.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_RayShapeCast.ts
- src/samples/3d/LayaAir3D_Physics3D/PhysicsWorld_TriggerAndCollisionEvent.ts
- tests/physics3d/mesh-collider.test.cjs

</details>



LayaAir provides a pluggable 3D physics system that supports multiple backends, primarily **Bullet** and **PhysX**, via WebAssembly (WASM). The system is built on an abstraction layer that allows developers to use a unified API while leveraging the performance and specific features of different physics engines.

## Architecture Overview

The physics system is divided into a high-level component layer (integrated with `Sprite3D`) and a low-level engine abstraction layer. The `Laya3D.PhysicsCreateUtil` serves as the factory to instantiate backend-specific implementations based on the active engine.

### Physics System Class Relationship
This diagram shows how the high-level components interact with the backend interfaces.

**Diagram: Physics Component to Backend Interface Mapping**
```mermaid
classDiagram
    class Sprite3D {
        +_physicsManager: IPhysicsManager
    }
    class PhysicsColliderComponent {
        #_collider: ICollider
        #_physicsManager: IPhysicsManager
        +colliderShape: Physics3DColliderShape
    }
    class Rigidbody3D {
        #_collider: IDynamicCollider
        +mass: number
        +isKinematic: boolean
        +_initCollider()
    }
    class CharacterController {
        #_collider: ICharacterController
        +radius: number
        +height: number
        +onUpdate()
    }
    class IPhysicsManager {
        <<interface>>
        +fixedTime: number
        +maxSubSteps: number
    }
    class ICollider {
        <<interface>>
        +setfriction(value: number)
        +getCapable(value: number)
    }

    Sprite3D *-- PhysicsColliderComponent : contains
    PhysicsColliderComponent <|-- Rigidbody3D
    PhysicsColliderComponent <|-- CharacterController
    PhysicsColliderComponent o-- ICollider : wraps
    Rigidbody3D o-- IDynamicCollider : wraps
    CharacterController o-- ICharacterController : wraps
    PhysicsColliderComponent --> IPhysicsManager : managed by
```
Sources: [src/layaAir/laya/d3/physics/PhysicsColliderComponent.ts:56-90](), [src/layaAir/laya/d3/physics/Rigidbody3D.ts:14-57](), [src/layaAir/laya/d3/physics/CharacterController.ts:14-61](), [src/layaAir/laya/Physics3D/PhysX/pxPhysicsManager.ts:30-58](), [src/layaAir/laya/Physics3D/Bullet/Collider/btCollider.ts:21-70]()

## Physics Simulation and Backends

The engine supports two primary backends:
1.  **Bullet**: A robust, open-source physics engine. Managed by `btPhysicsManager` [src/layaAir/laya/Physics3D/Bullet/btPhysicsManager.ts:27-155]().
2.  **PhysX**: NVIDIA's high-performance physics engine. Managed by `pxPhysicsManager` [src/layaAir/laya/Physics3D/PhysX/pxPhysicsManager.ts:30-158]().

### Backend Initialization
The choice of backend is determined during engine initialization. Concrete classes for colliders, shapes, and joints are instantiated via `Laya3D.PhysicsCreateUtil`. PhysX initializes its scene via `pxPhysics.createScene` using a default scene description and a simulation event callback [src/layaAir/laya/Physics3D/PhysX/pxPhysicsManager.ts:110-158]().

**Diagram: Physics Backend Implementation Flow**
```mermaid
graph TD
    subgraph "Laya3D_Initialization"
        Init["Laya3D.enablePhysics"] --> Factory["Laya3D.PhysicsCreateUtil"]
    end

    subgraph "PhysX_Backend"
        PX_Mgr["pxPhysicsManager"] --> PX_Dyn["pxDynamicCollider"]
        PX_Mgr --> PX_Shape["pxColliderShape"]
    end

    subgraph "Bullet_Backend"
        BT_Mgr["btPhysicsManager"] --> BT_Dyn["btCollider"]
        BT_Mgr --> BT_Shape["btColliderShape"]
    end

    Factory -- "creates" --> PX_Mgr
    Factory -- "creates" --> BT_Mgr
```
Sources: [src/layaAir/laya/Physics3D/PhysX/pxPhysicsManager.ts:106-158](), [src/layaAir/laya/Physics3D/Bullet/btPhysicsManager.ts:155-170](), [src/layaAir/laya/d3/physics/Rigidbody3D.ts:49-57]()

## Core Components

### PhysicsColliderComponent
The base class for all 3D physics components. It manages physical materials like `friction`, `restitution` (bounciness), `rollingFriction`, `dynamicFriction`, and `staticFriction` [src/layaAir/laya/d3/physics/PhysicsColliderComponent.ts:56-185](). It also handles collision groups and masks for filtering [src/layaAir/laya/d3/physics/PhysicsColliderComponent.ts:77-80]().

### Rigidbody3D
Provides dynamic physics simulation. Key properties include:
*   **Mass**: Determines how much force is needed to accelerate the object [src/layaAir/laya/d3/physics/Rigidbody3D.ts:60-72]().
*   **isKinematic**: If true, the body is not affected by forces but can still affect other bodies [src/layaAir/laya/d3/physics/Rigidbody3D.ts:75-87]().
*   **Linear/Angular Velocity**: The current motion state of the body [src/layaAir/laya/d3/physics/Rigidbody3D.ts:153-170]().
*   **Constraints**: Can freeze motion or rotation on specific axes via `linearFactor` and `angularFactor` [src/layaAir/laya/d3/physics/Rigidbody3D.ts:32-34]().
*   **Sleep**: Supports `allowSleep` and `sleepThreshold` to optimize performance when the body is at rest [src/layaAir/laya/d3/physics/Rigidbody3D.ts:36-44]().

### CharacterController
A specialized collider for player characters that does not use full rigid body physics to avoid "jitter" and unwanted rotations.
*   **Step Height**: The maximum height of an obstacle the character can step over [src/layaAir/laya/d3/physics/CharacterController.ts:20-20]().
*   **Gravity Simulation**: Simulates gravity in its `onUpdate` loop, supporting backend-specific gravity handling [src/layaAir/laya/d3/physics/CharacterController.ts:82-92]().
*   **Skin Width**: Defines the distance between the collider surface and collision detection point (PhysX specific) [src/layaAir/laya/d3/physics/CharacterController.ts:181-190]().

Sources: [src/layaAir/laya/d3/physics/PhysicsColliderComponent.ts:56-185](), [src/layaAir/laya/d3/physics/Rigidbody3D.ts:14-170](), [src/layaAir/laya/d3/physics/CharacterController.ts:15-92]()

## Collider Shapes

Shapes define the volume of the collision detection.

| Shape Class | Description | Implementation Detail |
| :--- | :--- | :--- |
| `BoxColliderShape` | A box defined by size. | Standard primitive. |
| `SphereColliderShape` | A sphere defined by radius. | Most efficient shape. |
| `CapsuleColliderShape` | A cylinder with hemispherical ends. | Used by `CharacterController` [src/layaAir/laya/d3/physics/CharacterController.ts:52-57](). |
| `MeshColliderShape` | Uses a 3D Mesh for complex geometry. | Can be `convex` or `concave` [src/layaAir/laya/d3/physics/shape/MeshColliderShape.ts:11-45](). |

Sources: [src/layaAir/laya/d3/physics/CharacterController.ts:52-57](), [src/layaAir/laya/d3/physics/shape/MeshColliderShape.ts:11-45]()

## Constraints and Joints

Constraints restrict the relative motion between two rigid bodies.

### ConstraintComponent
The base class for joints, managing the `ownBody` and `connectedBody` [src/layaAir/laya/d3/physics/constraints/ConstraintComponent.ts:12-79](). It handles breaking limits via `breakForce` and `breakTorque` [src/layaAir/laya/d3/physics/constraints/ConstraintComponent.ts:19-20]().

### FixedConstraint
Locks two rigid bodies together so they move as a single unit [src/layaAir/laya/d3/physics/constraints/FixedConstraint.ts:9-28]().

### ConfigurableConstraint (D6 Joint)
The most flexible joint type, allowing developers to lock or limit motion/rotation on any of the 6 degrees of freedom.
*   **Drives**: Can apply forces to reach a target position or orientation via `setDrive` [src/layaAir/laya/d3/physics/constraints/ConfigurableConstraint.ts:124-148]().
*   **Limits**: Defines ranges for linear distance, twist, and swing [src/layaAir/laya/d3/physics/constraints/ConfigurableConstraint.ts:150-162]().

Sources: [src/layaAir/laya/d3/physics/constraints/ConstraintComponent.ts:12-79](), [src/layaAir/laya/d3/physics/constraints/FixedConstraint.ts:9-28](), [src/layaAir/laya/d3/physics/constraints/ConfigurableConstraint.ts:13-167]()

## Physics Simulation Management

The `PhysicsSimulation` (or backend `IPhysicsManager`) orchestrates the world update.

### Simulation Loop
1.  **Fixed Update**: The simulation runs at a fixed time step (e.g. `fixedTime` in `pxPhysicsManager` [src/layaAir/laya/Physics3D/PhysX/pxPhysicsManager.ts:56](), `fixedTimeStep` in `btPhysicsManager` [src/layaAir/laya/Physics3D/Bullet/btPhysicsManager.ts:78]()) to ensure stability.
2.  **Collision Detection**: The backend identifies overlapping shapes and dispatches callbacks via simulation event handlers (e.g. `PxSimulationEventCallback` in PhysX [src/layaAir/laya/Physics3D/PhysX/pxPhysicsManager.ts:110-148]()).
3.  **Transform Sync**: Simulation results are applied back to the physics objects.

### Event Filtering
`PhysicsCollider` implements `_setEventFilter` to optimize performance by only processing events that have active listeners on the owner `Sprite3D`, such as `TRIGGER_ENTER` or `COLLISION_ENTER` [src/layaAir/laya/d3/physics/PhysicsCollider.ts:84-108]().

Sources: [src/layaAir/laya/Physics3D/PhysX/pxPhysicsManager.ts:30-158](), [src/layaAir/laya/Physics3D/Bullet/btPhysicsManager.ts:70-170](), [src/layaAir/laya/d3/physics/PhysicsCollider.ts:84-108]()

---

# Page: Navigation System

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/jsBytecodeTargets.mjs
- scripts/navigation-agent.test.cjs
- scripts/navigation-regression.test.cjs
- src/layaAir/jsLibs/recast-navigation-wasm.js
- src/layaAir/jsLibs/recast-navigation-wasm.wasm
- src/layaAir/jsLibs/recast-navigation.js
- src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts
- src/layaAir/laya/navigation/3D/component/BaseNav3DModifle.ts
- src/layaAir/laya/navigation/3D/component/NavAgent.ts
- src/layaAir/laya/navigation/3D/component/NavMeshLink.ts
- src/layaAir/laya/navigation/3D/component/NavMeshModifierVolume.ts
- src/layaAir/laya/navigation/3D/component/NavMeshModifileSurface.ts
- src/layaAir/laya/navigation/3D/component/NavMeshObstacles.ts
- src/layaAir/laya/navigation/common/BaseNavMesh.ts
- src/layaAir/laya/navigation/common/BaseNavigationManager.ts
- src/layaAir/laya/navigation/common/NavigationUtils.ts
- src/layaAir/laya/navigation/common/component/BaseNavAgent.ts
- src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts
- src/layaAir/laya/trail/trail3D/TrailFilter.ts
- tests/physics/README.md
- tests/physics/recast-behavior.json
- tests/physics/recast-regression.cjs

</details>



The LayaAir navigation system provides automated pathfinding and spatial reasoning for both 2D and 3D environments. It leverages the industry-standard **Recast/Detour** library, compiled to WebAssembly (WASM), to handle complex tasks such as mesh generation (voxelization), path smoothing, and dynamic obstacle avoidance.

## System Architecture

The navigation system is divided into two primary domains: 3D (`NavMesh`) and 2D (`NavMesh2D`). Both share a common backend logic based on the Recast/Detour WASM library but expose different component sets tailored to their respective coordinate systems and scene graph structures.

### Core Backend Integration
The engine initializes the navigation backend via `BaseNavigationManager._initialize()`, which loads the Recast WASM module asynchronously during startup [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:27-49](). The WASM binaries (`recast-navigation.js` and `recast-navigation-wasm.js`) supply the underlying pathfinding queries, crowd simulation, and tile cache management [src/layaAir/jsLibs/recast-navigation.js:1-4]().

| Component Type | 3D Entity | 2D Entity | Purpose |
| :--- | :--- | :--- | :--- |
| **Manager** | `NavigationManager` | `Navigation2DManage` | Global orchestration of nav-mesh updates and queries. |
| **Surface** | `NavMeshSurface` | `NavMesh2DSurface` | Defines the geometry used to bake the navigation mesh [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:20-23](). |
| **Agent** | `NavAgent` | `Nav2DAgent` | The moving entity that calculates and follows paths [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-20](). |
| **Obstacle** | `NavMeshObstacles` | `NavMesh2DObstacles` | Dynamic objects that carve holes in the mesh at runtime. |
| **Link** | `NavMeshLink` | `NavMesh2DLink` | Connects disjoint mesh islands (e.g., jump points) [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:73-89](). |

### Navigation System Data Flow
The following diagram illustrates how high-level components interact with the underlying WASM drivers.

```mermaid
graph TD
    subgraph "High-Level API (Natural Language Space)"
        Surface["BaseNavMeshSurface"]
        Agent["BaseNavAgent"]
    end

    subgraph "Engine Core (Code Entity Space)"
        NavMgr["BaseNavigationManager"]
        WasmUtil["NavigationUtils"]
    end

    subgraph "WASM Backend (recast-navigation-wasm.js)"
        RecastWASM["recast-navigation-wasm.wasm"]
        Detour["Detour Pathfinding Logic"]
    end

    Surface -->|Bake| NavMgr
    Agent -->|FindPath| NavMgr
    NavMgr -->|Initialize| WasmUtil
    WasmUtils -->|WebAssembly.instantiate| RecastWASM
    RecastWASM --> Detour
```

**Sources:**
- [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:27-49]()
- [src/layaAir/jsLibs/recast-navigation.js:1-4]()
- [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:20-23]()
- [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-20]()
- [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:73-89]()

---

## 3D Navigation (NavMesh)

The 3D navigation system is integrated into the `Scene3D` environment. It uses `NavigationManager` to handle 3D spatial queries, agent crowds, and tile generation. Key features include voxel-based baking, dynamic re-baking via `NavMeshObstacles`, and modifier volumes for custom cost assignment.

For implementation details, component properties, and WASM backend initialization in 3D scenes, see **[3D Navigation (NavMesh)](#10.1)**.

**Sources:**
- [src/layaAir/jsLibs/recast-navigation.js:1-4]()

---

## 2D Navigation (NavMesh2D)

The 2D navigation system provides pathfinding for 2D sprites and TileMaps using `NavMesh2D` and `NavMesh2DSurface` [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:17-132](). It shares the underlying Recast/Detour mesh architecture, offering arbitrary polygon pathfinding, automatic TileMap integration, and agent steering via `Nav2DAgent`.

For details on 2D integration, modifier areas, and chunk-based navigation grids, see **[2D Navigation (NavMesh2D)](#10.2)**.

**Sources:**
- [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:17-132]()
- [src/layaAir/jsLibs/recast-navigation.js:1-4]()

---

## Initialization and Configuration

The navigation system relies on `RecastConfig` and `NavAreaFlag` instances managed by `BaseNavigationManager` to establish world rules such as cell size, agent height, maximum climb, and area movement costs [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:107-135](). 

### Class Association Diagram

This diagram maps system concepts to the specific classes and memory structures in the Recast WASM library.

```mermaid
classDiagram
    class BaseNavigationManager {
        +Map _navConfigMap
        +Map _areaFlagMap
        +Init(data)
        +update(dt)
    }
    class BaseNavMeshSurface {
        +String agentType
        +TextResource datas
        +getPolyFlags(pos, filter)
        +findNearestPoly(pos, extents, filter)
    }
    class BaseNavAgent {
        +Number radius
        +Number height
        +Number speed
        +set speed(value)
    }
    class RecastConfig {
        +String agentName
        +Number cellSize
        +Number cellHeight
        +Number agentMaxSlope
    }
    
    BaseNavigationManager o-- BaseNavMeshSurface : manages
    BaseNavigationManager o-- RecastConfig : configures
    BaseNavMeshSurface --> BaseNavAgent : guides
```

**Sources:**
- [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:107-135]()
- [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:23-156]()
- [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-134]()
- [src/layaAir/jsLibs/recast-navigation-wasm.js:1-4]()

---

# Page: 3D Navigation (NavMesh)

# 3D Navigation (NavMesh)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/jsBytecodeTargets.mjs
- scripts/navigation-agent.test.cjs
- scripts/navigation-regression.test.cjs
- src/layaAir/jsLibs/recast-navigation-wasm.js
- src/layaAir/jsLibs/recast-navigation-wasm.wasm
- src/layaAir/jsLibs/recast-navigation.js
- src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts
- src/layaAir/laya/navigation/3D/component/BaseNav3DModifle.ts
- src/layaAir/laya/navigation/3D/component/NavAgent.ts
- src/layaAir/laya/navigation/3D/component/NavMeshLink.ts
- src/layaAir/laya/navigation/3D/component/NavMeshModifierVolume.ts
- src/layaAir/laya/navigation/3D/component/NavMeshModifileSurface.ts
- src/layaAir/laya/navigation/3D/component/NavMeshObstacles.ts
- src/layaAir/laya/navigation/common/BaseNavMesh.ts
- src/layaAir/laya/navigation/common/BaseNavigationManager.ts
- src/layaAir/laya/navigation/common/NavigationUtils.ts
- src/layaAir/laya/navigation/common/component/BaseNavAgent.ts
- src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts
- src/layaAir/laya/trail/trail3D/TrailFilter.ts
- tests/physics/README.md
- tests/physics/recast-behavior.json
- tests/physics/recast-regression.cjs

</details>



The LayaAir 3D navigation system provides high-performance pathfinding, steering, and spatial reasoning for 3D scenes. It is built upon the **Recast/Detour** library (and its WebAssembly bindings), handling complex mesh voxelization, navigation mesh generation, obstacle carving, and crowd simulation.

## System Architecture

The navigation system follows a manager-component pattern. `BaseNavigationManager` (and its concrete extensions) coordinates global state, configuration maps, and area flags, while component classes such as `BaseNavMeshSurface` and `BaseNavAgent` attach to nodes within the `Scene3D` hierarchy.

### Core Components and Entities

| Class / Module | Role |
| :--- | :--- |
| `BaseNavigationManager` | Central hub for managing navigation instances, area flags, and default configurations [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:19-222]() |
| `BaseNavMeshSurface` | Base component used to generate and host navigation mesh data [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:20-23]() |
| `BaseNavAgent` | Base agent implementation handling velocity, movement speed, acceleration, and steering parameters [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-85]() |
| `RecastConfig` | Configuration schema for baking parameters (cell size, agent height, max slope, etc.) [src/layaAir/laya/navigation/common/RecastConfig.ts:1-50]() |
| `NavMeshLink` | Connects disconnected NavMesh areas for off-mesh traversal [src/layaAir/laya/navigation/common/data/NavMeshLinkData.ts:1-30]() |
| `NavMeshObstacles` | Dynamic entities that carve holes or block paths at runtime |
| `NavMeshModifierVolume` | Defines spatial volumes with specific cost modifiers or area types |

### Navigation System Data Flow and Entity Mapping
This diagram bridges the natural language concepts to the internal engine classes and WASM interfaces.

Title: "3D Navigation Data Flow and Entity Mapping"
```mermaid
graph TD
    subgraph "LayaAir Scene Space"
        Node3D["Node / Sprite3D"] --> NavSurface["BaseNavMeshSurface"]
        Node3D2["Node / Sprite3D"] --> NavAgent["BaseNavAgent"]
        Manager["BaseNavigationManager"] --> NavSurface
    end

    subgraph "Navigation Engine (WASM Backend)"
        WASM["Recast Module Window.Recast"]
        Config["RecastConfig"]
        NavMesh["dtNavMesh / dtCrowd"]
    end

    NavSurface -->|"_onEnable() / _updateOrigTileCache()"| WASM
    Config -->|"regNavConfig()"| Manager
    Manager -->|"Init() / update()"| WASM
    WASM -->|"dtCrowdAgent / findFllowPath"| NavAgent
```
Sources: [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:19-222](), [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:20-189](), [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-100]()

---

## Initialization and WASM Backend

The navigation system relies on the Recast/Detour WebAssembly library (`recast-navigation.js` and `recast-navigation-wasm.wasm`). Initialization is managed asynchronously through `BaseNavigationManager._initialize()`.

### Initialization Sequence
1. **Check Existing Instance**: `BaseNavigationManager._initialize()` verifies whether `NavigationUtils._getRecast()` is already initialized [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:27-30]().
2. **Fetch Global Recast**: If uninitialized, it retrieves `window.Recast` and invokes the factory function [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:32-39]().
3. **Initialize NavigationUtils**: Upon promise resolution, the resulting WASM module instance is passed to `NavigationUtils._initialize(recast)` [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:40-41]().

Title: "Navigation Backend Initialization Sequence"
```mermaid
sequenceDiagram
    participant App as "Application / Scene"
    participant Mgr as "BaseNavigationManager"
    participant Utils as "NavigationUtils"
    participant WASM as "window.Recast()"
    
    App->>Mgr: _initialize(callback)
    Mgr->>Utils: _getRecast()
    alt Already Initialized
        Utils-->>Mgr: instance
        Mgr-->>App: callback()
    else Not Initialized
        Mgr->>WASM: Recast() Promise
        WASM-->>Mgr: recast module
        Mgr->>Utils: _initialize(recast)
        Mgr-->>App: callback()
    end
```
Sources: [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:27-49](), [src/layaAir/jsLibs/recast-navigation.js:1-4]()

---

## NavMesh Baking and Configuration

Navigation mesh generation and runtime tile updates are orchestrated by `BaseNavMeshSurface` in conjunction with `RecastConfig`.

### RecastConfig Parameters
`BaseNavigationManager` registers default agent configurations (`RecastConfig`) containing parameters such as:
* `cellSize` & `cellHeight`: Voxel rasterization dimensions [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:168-169]().
* `agentHeight` & `agentRadius`: Clearance boundaries for agents [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:171-172]().
* `agentMaxSlope` & `agentMaxClimb`: Traversable slope limits and step heights [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:170-173]().
* `tileSize`: Dimensions of individual tile chunks [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:174]().

### BaseNavMeshSurface Management
`BaseNavMeshSurface` handles tile caching, simplification errors, and area flags [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:23-189](). It allows cleaning tiles (`cleanAllTile()`), rebuilding specific tiles (`rebuildTile()`), and querying polygon flags or nearest positions (`getPolyFlags()`, `findNearestPoly()`) [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:196-231]().

Sources: [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:107-135](), [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:23-189]()

---

## Pathfinding and Agents

Runtime agents are instantiated via `BaseNavAgent` (and its 3D specialization `NavAgent`), mapping onto the `dtCrowd` and `dtCrowdAgent` structures in the backend.

### Agent Properties and Steering
* **Speed & Acceleration**: Controlled via `speed` and `maxAcceleration` setters which update the underlying crowd agent parameters [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:124-148]().
* **Radius & Height**: Dynamically update collision query ranges and agent dimensions [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:90-118]().
* **Quality & Priority**: Configured using `ObstacleAvoidanceType` and separation weights for local avoidance [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:196-226]().

Sources: [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-234]()

---

## Advanced Navigation Features

### NavMeshLink
`NavMeshLinkData` and associated link components define off-mesh connections (such as jump points, drop-downs, or teleports) between disconnected navigation polygons [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:48-49]().

### NavMeshObstacle & Modifier Volumes
* **NavMeshObstacles**: Allow dynamic insertion and removal of obstacles (boxes/cylinders) that carve holes into the navigation mesh without requiring a complete global rebake.
* **NavMeshModifierVolume**: Utilizes convex volumes to assign custom area types and cost weights (e.g., mud, water, hazardous terrain) via `BaseNavigationManager` cost filters [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:204-208]().

Sources: [src/layaAir/laya/navigation/common/BaseNavigationManager.ts:204-208](), [src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:48-52]()

---

# Page: 2D Navigation (NavMesh2D)

# 2D Navigation (NavMesh2D)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- bin/rollUp.html
- favicon.ico
- package.json
- scripts/buildApiDoc.mjs
- scripts/buildApiDocTemplate.html
- scripts/navigation-agent.test.cjs
- src/layaAir/LayaEnv.ts
- src/layaAir/laya/d3/graphics/IndexBuffer3D.ts
- src/layaAir/laya/d3/shader/lighting/ShadowCommon.glsl
- src/layaAir/laya/d3/shader/lighting/ShadowSampler.glsl
- src/layaAir/laya/navigation/2D/Navgiation2DUtils.ts
- src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts
- src/layaAir/laya/navigation/3D/component/BaseNav3DModifle.ts
- src/layaAir/laya/navigation/3D/component/NavAgent.ts
- src/layaAir/laya/navigation/3D/component/NavMeshLink.ts
- src/layaAir/laya/navigation/3D/component/NavMeshModifierVolume.ts
- src/layaAir/laya/navigation/3D/component/NavMeshModifileSurface.ts
- src/layaAir/laya/navigation/3D/component/NavMeshObstacles.ts
- src/layaAir/laya/navigation/common/BaseNavMesh.ts
- src/layaAir/laya/navigation/common/BaseNavigationManager.ts
- src/layaAir/laya/navigation/common/NavMeshGrid.ts
- src/layaAir/laya/navigation/common/NavigationUtils.ts
- src/layaAir/laya/navigation/common/component/BaseNavAgent.ts
- src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts
- src/layaAir/laya/resource/Mesh2D.ts

</details>



## Purpose and Scope

This page documents the 2D navigation and pathfinding system in LayaAir (`laya/navigation/2D`), which utilizes the Recast/Detour WebAssembly (WASM) library to provide robust navmesh baking, agent steering, obstacle avoidance, and seamless integration with the 2D scene graph and `TileMap` system.

---

## System Architecture and Core Components

The 2D navigation architecture divides responsibilities between global managers, surface bakers, scene agents, and modifier primitives. 

### Component Reference

| Class / Manager | Role / Responsibility |
| :--- | :--- |
| `Navigation2DManage` | Coordinates 2D navigation contexts, configuration maps, and surface registries. [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:126-128]() |
| `NavMesh2DSurface` | Primary component attached to a 2D `Sprite` to configure baking bounds, areas, and links. [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:17-25]() |
| `NavMesh2D` | Encapsulates the runtime navigation mesh data structure created from recast configurations. [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:130-132]() |
| `Nav2DAgent` | Steering component that queries the navmesh and updates agent velocities via crowd management. |
| `NavMesh2DLink` | Connects disconnected navmesh areas (off-mesh links for jumps/teleports). [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:73-89]() |
| `NavMesh2DObstacles` | Inserts static or dynamic holes into the navigation mesh. [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:52-67]() |
| `NavMesh2DModifierArea` | Modifies traversal cost or flags for specific regions. [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:30-45]() |

### Entity Relationship Diagram

The following diagram maps the logical 2D navigation classes to LayaAir's component model and the WASM management subsystem.

```mermaid
graph TD
    subgraph "Scene_Graph"
        Sprite["Sprite (Node)"] -- "has component" --> Surface["NavMesh2DSurface"]
        Sprite2["Sprite (Node)"] -- "has component" --> Agent["Nav2DAgent"]
    end

    subgraph "Navigation_Module"
        Surface -- "creates" --> NavMesh["NavMesh2D"]
        Surface -- "manages" --> Areas["NavMesh2DModifierArea"]
        Surface -- "manages" --> Obstacles["NavMesh2DObstacles"]
        Surface -- "manages" --> Links["NavMesh2DLink"]
        
        Agent -- "queries" --> NavMesh
        Agent -- "registered in" --> Manager["Navigation2DManage"]
    end

    subgraph "WASM_Backend"
        Manager -- "invokes" --> Recast["Recast/Detour WASM Library"]
    end
```
Sources: `src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:1-134`, `src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:1-55`

---

## Mesh Generation and `NavMesh2DSurface`

`NavMesh2DSurface` extends `BaseNavMeshSurface` to scan 2D scene hierarchies, gather obstacles, modifier areas, and off-mesh links, and compile them into a `NavMesh2D` instance [src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:17-132]().

### Baking and Lifecycle Data Flow

```mermaid
sequenceDiagram
    participant Scene as "Sprite / Scene"
    participant Surf as "NavMesh2DSurface"
    participant Mgr as "Navigation2DManage"
    participant WASM as "Recast/Detour WASM"

    Scene->>Surf: "onAwake() / bind components"
    Surf->>Surf: "Cache global transform matrix"
    Surf->>Mgr: "_getManager() lookup"
    Mgr->>WASM: "Initialize NavMesh Context"
    WASM-->>Surf: "Return NavMesh2D instance"
    Surf->>Surf: "Bind areas, obstacles, links"
```
Sources: `src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:100-116`, `src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:23-65`

---

## Pathfinding and Agents (`Nav2DAgent`)

The `Nav2DAgent` component handles agent movement, acceleration clamps, and steering over the `NavMesh2D` surface. It synchronizes with the `BaseNavAgent` base class to manage path updates, arrival distances, and avoidance quality [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-100]().

### Configuration Parameters
- **Radius & Height**: Define the physical dimensions of the agent for collision queries [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:90-118]().
- **Speed & Max Acceleration**: Govern movement dynamics and acceleration rates [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:121-148]().
- **Quality**: Sets obstacle avoidance flags (`ObstacleAvoidanceType`) to determine steering fidelity [src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:196-208]().

Sources: `src/layaAir/laya/navigation/common/component/BaseNavAgent.ts:20-235`

---

## TileMap Integration

The 2D navigation system integrates directly with LayaAir's `TileMap` architecture:
- **Cell Navigation Data**: Individual tiles defined in `TileSet` store navigation shape metadata.
- **Dirty Flag Propagation**: When tile layers are modified at runtime, chunk and layer dirty flags notify the navigation subsystem to selectively rebuild affected tiles without re-baking the entire map.

Sources: `src/layaAir/laya/navigation/2D/component/NavMesh2DSurface.ts:1-134`, `src/layaAir/laya/navigation/common/component/BaseNavMeshSurface.ts:1-125`

---

# Page: Media and Input Systems

# Media and Input Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/events/EventDispatcher.ts
- src/layaAir/laya/media/HTMLAudioChannel.ts
- src/layaAir/laya/media/HTMLVideoPlayer.ts
- src/layaAir/laya/media/SoundChannel.ts
- src/layaAir/laya/media/SoundManager.ts
- src/layaAir/laya/media/SoundNode.ts
- src/layaAir/laya/media/SoundPlayer.ts
- src/layaAir/laya/media/VideoNode.ts
- src/layaAir/laya/media/VideoPlayer.ts
- src/layaAir/laya/media/VideoPlayerBackend.ts
- src/layaAir/laya/media/VideoTexture.ts
- src/layaAir/laya/media/WebAudioChannel.ts
- src/layaAir/laya/platform/MediaAdapter.ts
- src/layaAir/laya/ui/UIEvent.ts
- src/layaAir/laya/utils/Delegate.ts
- src/layaAir/platforms/minigame/MgInnerAudioChannel.ts
- src/layaAir/platforms/minigame/MgVideoPlayer.ts

</details>



This document provides a high-level overview of audio playback, video rendering, user input, and event handling systems in the LayaAir engine. These systems provide cross-platform media and interaction capabilities through the Platform Abstraction Layer (PAL).

For detailed technical documentation on specific subsystems, see the following child pages:
- [Audio and Video](#11.1) — Document `SoundManager`, `SoundChannel`, `WebAudioChannel`, `HTMLAudioChannel`, `VideoTexture`, `VideoNode`, native video players, `MediaAdapter`, and how audio/video integrate with the engine's resource and rendering systems.
- [Input and Event System](#11.2) — Document the `Input` class, `InputManager` hit-testing pipeline, `EventDispatcher`, Event bubbling, touch/mouse/keyboard handling, text input adapters, and device sensors.

## Audio System Overview

The audio system manages background music and sound effects using two primary schemes: **WebAudio** (low latency, high memory) and **H5Audio** (streaming, low memory). Typically, WebAudio is prioritized for short sound effects, while H5Audio is used for long background music to avoid large memory allocations and loading delays [src/layaAir/laya/media/SoundManager.ts:9-18]().

### Core Audio Entities

| Class | Role | Source |
| :--- | :--- | :--- |
| `SoundManager` | Static manager for global volume, muting, and playback control. | [src/layaAir/laya/media/SoundManager.ts:21-21]() |
| `SoundChannel` | Controls an individual sound instance (pause, resume, stop, volume). | [src/layaAir/laya/media/SoundChannel.ts:13-13]() |
| `SoundNode` | A `Sprite` component that wraps audio logic for scene-graph integration. | [src/layaAir/laya/media/SoundNode.ts:12-12]() |
| `SoundPlayer` | Component-based audio player for simplified playback in the IDE. | [src/layaAir/laya/media/SoundPlayer.ts:12-12]() |

The system differentiates between "Music" (one instance at a time) and "Sound" (multiple overlapping instances). Volume is managed globally via `musicVolume` and `soundVolume` properties [src/layaAir/laya/media/SoundManager.ts:59-90](). The `SoundManager` also handles focus loss by automatically pausing music [src/layaAir/laya/media/SoundManager.ts:39-45]().

For detailed implementations of channel backends like `WebAudioChannel` and `HTMLAudioChannel`, see [Audio and Video](#11.1).

**Sources:** [src/layaAir/laya/media/SoundManager.ts:9-18](), [src/layaAir/laya/media/SoundManager.ts:21-21](), [src/layaAir/laya/media/SoundManager.ts:39-45](), [src/layaAir/laya/media/SoundManager.ts:59-90](), [src/layaAir/laya/media/SoundChannel.ts:13-13](), [src/layaAir/laya/media/SoundNode.ts:12-12](), [src/layaAir/laya/media/SoundPlayer.ts:12-12]()

## Video System Overview

LayaAir supports video rendering through two distinct modes: **Player Mode** and **Decoder Mode**.

1.  **Player Mode (`"player"`)**: Uses a native platform player (like an HTML `<video>` element) floating over or under the canvas. It cannot be nested within the 2D UI hierarchy or transformed by the engine's rendering pipeline [src/layaAir/laya/media/VideoNode.ts:37-41]().
2.  **Decoder Mode (`"decoder"`)**: Captures video frames into a `VideoTexture`. This allows the video to be treated as a standard texture, enabling nesting in UI, 3D mesh mapping, and shader effects [src/layaAir/laya/media/VideoNode.ts:41-42]().

### Video System Bridge

The following diagram maps the natural language concepts of video playback to the specific code entities in LayaAir.

Video System Architecture
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        VS["Video_Source"]
        VM["Playback_Mode"]
        VT["Video_Texture"]
    end

    subgraph "Code_Entity_Space"
        VN["VideoNode_Sprite"]
        VP["VideoPlayer_Component"]
        VTex["VideoTexture_BaseTexture"]
        PAL_M["MediaAdapter"]
    end

    VS -->|"source_property"| VN
    VM -->|"mode_player_or_decoder"| VN
    VN -->|"addComponent"| VP
    VP -->|"uses"| VTex
    VTex -->|"createInstance_via"| PAL_M
    
    VN["src/layaAir/laya/media/VideoNode.ts"]
    VP["src/layaAir/laya/media/VideoPlayer.ts"]
    VTex["src/layaAir/laya/media/VideoTexture.ts"]
    PAL_M["src/layaAir/laya/platform/MediaAdapter.ts"]
```

For more details on `VideoTexture`, `VideoNode`, and platform video adapters, see [Audio and Video](#11.1).

**Sources:** [src/layaAir/laya/media/VideoNode.ts:36-42](), [src/layaAir/laya/media/VideoTexture.ts:20-20](), [src/layaAir/laya/media/VideoTexture.ts:45-47](), [src/layaAir/laya/media/VideoPlayer.ts:12-12]()

## Input and Event Handling

LayaAir uses a centralized input management system to capture raw platform events (mouse, touch, keyboard) and dispatch them through the `EventDispatcher` system.

### Input and Events Bridge

This diagram illustrates how user interactions flow from raw platform events into the engine's event system and specific input components.

Input Flow Architecture
```mermaid
graph TD
    subgraph "Platform_Layer"
        NativeEv["Browser_Native_Events"]
        Browser["Browser_Utility"]
    end

    subgraph "Engine_Management"
        ED["EventDispatcher"]
        DLG["Delegate"]
    end

    subgraph "UI_Interaction"
        Inp["Input_Component"]
    end

    NativeEv -->|"handle_events"| ED
    ED -->|"manages_callbacks_via"| DLG
    ED -->|"textInput_trigger"| Inp
    Browser -->|"platform_flags"| ED
    
    ED["src/layaAir/laya/events/EventDispatcher.ts"]
    Inp["src/layaAir/laya/display/Input.ts"]
    DLG["src/layaAir/laya/utils/Delegate.ts"]
    Browser["src/layaAir/laya/utils/Browser.ts"]
```

### Key Interaction Components

*   **`EventDispatcher`**: The base class for almost all engine objects, providing `on()`, `once()`, and `off()` for event subscription [src/layaAir/laya/events/EventDispatcher.ts:11-11](). It uses the `Delegate` class to manage callback lists, supporting one-time and persistent listeners [src/layaAir/laya/utils/Delegate.ts:29-61]().
*   **`Input`**: A specialized text entry component that interfaces with platform text input adapters to trigger native soft keyboards on mobile or focus HTML input elements on web.

For deeper technical details on the `InputManager` hit-testing pipeline, event bubbling, touch/mouse/keyboard handling, and device sensors, see [Input and Event System](#11.2).

**Sources:** [src/layaAir/laya/events/EventDispatcher.ts:11-11](), [src/layaAir/laya/utils/Delegate.ts:29-61]()

## Platform Adaptation

Media and Input systems rely heavily on the **Platform Abstraction Layer (PAL)** and `MediaAdapter` [src/layaAir/laya/platform/MediaAdapter.ts:17-38](). This allows the engine to adapt dynamically across web browsers, mini-game platforms (WeChat, ByteDance, etc.), and native runtimes.

For specifics on platform-specific audio channels and mini-game adapters, see [Audio and Video](#11.1) and [Input and Event System](#11.2).

**Sources:** [src/layaAir/laya/platform/MediaAdapter.ts:17-38]()

---

# Page: Audio and Video

# Audio and Video

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/events/EventDispatcher.ts
- src/layaAir/laya/media/HTMLAudioChannel.ts
- src/layaAir/laya/media/HTMLVideoPlayer.ts
- src/layaAir/laya/media/SoundChannel.ts
- src/layaAir/laya/media/SoundManager.ts
- src/layaAir/laya/media/SoundNode.ts
- src/layaAir/laya/media/SoundPlayer.ts
- src/layaAir/laya/media/VideoNode.ts
- src/layaAir/laya/media/VideoPlayer.ts
- src/layaAir/laya/media/VideoPlayerBackend.ts
- src/layaAir/laya/media/VideoTexture.ts
- src/layaAir/laya/media/WebAudioChannel.ts
- src/layaAir/laya/platform/MediaAdapter.ts
- src/layaAir/laya/ui/UIEvent.ts
- src/layaAir/laya/utils/Delegate.ts
- src/layaAir/platforms/minigame/MgInnerAudioChannel.ts
- src/layaAir/platforms/minigame/MgVideoPlayer.ts

</details>



This document covers the audio playback, video rendering, user input, and event handling systems in LayaAir. These systems provide cross-platform media and interaction capabilities through the Platform Abstraction Layer (PAL) and `MediaAdapter`.

Sources: [src/layaAir/laya/platform/MediaAdapter.ts:17-133](), [src/layaAir/laya/media/SoundManager.ts:9-21]()

## Audio System Architecture

The audio system provides playback control for both background music and sound effects, with separate volume controls and playback modes. It prioritizes `WebAudioChannel` for low-latency sound effects and `HTMLAudioChannel` (or mini-game counterparts like `MgInnerAudioChannel`) for memory-efficient background music.

### Audio System Overview

The following diagram bridges the high-level audio concepts to the specific classes and functions in the codebase.

Title: Audio System Entity Map
```mermaid
graph TB
    subgraph "Public_API_Space"
        SoundManager["SoundManager<br/>media/SoundManager.ts"]
        SoundNode["SoundNode<br/>media/SoundNode.ts"]
        SoundPlayer["SoundPlayer<br/>media/SoundPlayer.ts"]
    end
    
    subgraph "Playback_Entity_Space"
        SoundChannel["SoundChannel<br/>media/SoundChannel.ts"]
        WebAudioChannel["WebAudioChannel<br/>media/WebAudioChannel.ts"]
        HTMLAudioChannel["HTMLAudioChannel<br/>media/HTMLAudioChannel.ts"]
    end
    
    subgraph "Platform_Adapter_Space"
        MediaAdapter["MediaAdapter<br/>platform/MediaAdapter.ts"]
    end
    
    SoundManager -- "playSound()" --> SoundChannel
    SoundManager -- "createSoundChannel()" --> MediaAdapter
    MediaAdapter -- "instantiates" --> WebAudioChannel
    MediaAdapter -- "instantiates" --> HTMLAudioChannel
    SoundNode -- "uses" --> SoundPlayer
    SoundPlayer -- "calls" --> SoundManager
```
Sources: [src/layaAir/laya/media/SoundManager.ts:21-170](), [src/layaAir/laya/media/SoundNode.ts:12-28](), [src/layaAir/laya/platform/MediaAdapter.ts:17-53]()

### SoundManager

`SoundManager` is a static class that provides centralized sound playback control. It maintains separate volume and mute settings for music and sound effects, and initializes event handlers for background focus changes. [src/layaAir/laya/media/SoundManager.ts:21-53]()

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `playbackRate` | `number` | `1` | Global playback speed multiplier for sound channels [src/layaAir/laya/media/SoundManager.ts:26]() |
| `useAudioMusic` | `boolean` | `true` | Determines whether background music uses the Audio tag [src/layaAir/laya/media/SoundManager.ts:31]() |
| `autoStopMusic` | `boolean` | `true` | Automatically stop background music when losing focus [src/layaAir/laya/media/SoundManager.ts:37]() |
| `musicVolume` | `number` | `1` | Background music volume (0-1) [src/layaAir/laya/media/SoundManager.ts:59-70]() |
| `soundVolume` | `number` | `1` | Sound effect volume (0-1) [src/layaAir/laya/media/SoundManager.ts:76-90]() |

**Key Methods:**

- **`playSound(url, loops, complete, startTime)`**: Plays a sound effect via `PAL.media.createSoundChannel(url, false)`. Multiple sounds can play simultaneously. [src/layaAir/laya/media/SoundManager.ts:154-167]()
- **`musicVolume` / `soundVolume` setters**: Clamp volume values between 0 and 1 and propagate changes to active channels. [src/layaAir/laya/media/SoundManager.ts:63-90]()

### SoundChannel, WebAudioChannel, and HTMLAudioChannel

`SoundChannel` is the base class for controlling sound playback, extending `EventDispatcher`. [src/layaAir/laya/media/SoundChannel.ts:13-18]()
- **`WebAudioChannel`**: Uses Web Audio API `AudioBufferSourceNode` and `GainNode`, backed by `AudioDataCache` and a gain node pool for high-performance low-latency effects. [src/layaAir/laya/media/WebAudioChannel.ts:9-148]()
- **`HTMLAudioChannel`**: Uses standard `HTMLAudioElement` pooled instances appended to container elements, preferred for longer audio tracks or when WebAudio is restricted. [src/layaAir/laya/media/HTMLAudioChannel.ts:10-70]()

### SoundNode and SoundPlayer

`SoundNode` is a `Sprite` wrapper containing a `SoundPlayer` component. It allows audio to be placed directly in the scene hierarchy and triggered by events. [src/layaAir/laya/media/SoundNode.ts:12-23]()

- **Event Integration**: `SoundNode` binds playback and stop actions to target sprite events via `playEvent` and `stopEvent`. [src/layaAir/laya/media/SoundNode.ts:127-161]()
- **Lifecycle**: Automatically manages target attachments on `Event.ADDED` and `Event.REMOVED`. [src/layaAir/laya/media/SoundNode.ts:24-27]()

Sources: [src/layaAir/laya/media/SoundManager.ts:1-241](), [src/layaAir/laya/media/SoundChannel.ts:1-238](), [src/layaAir/laya/media/WebAudioChannel.ts:1-149](), [src/layaAir/laya/media/HTMLAudioChannel.ts:1-94](), [src/layaAir/laya/media/SoundNode.ts:1-162]()

## Video System Architecture

The video system supports two rendering modes: **Decoder Mode** (`VideoTexture`, capturing frames to a GPU texture for UI nesting and transforms) and **Player Mode** (`VideoPlayerBackend`, floating native player overlay).

Title: Video System Component Interaction
```mermaid
graph LR
    subgraph "Scene_Space"
        VideoNode["VideoNode<br/>media/VideoNode.ts"]
        VideoPlayer["VideoPlayer<br/>media/VideoPlayer.ts"]
    end
    
    subgraph "Resource_Space"
        VideoTexture["VideoTexture<br/>media/VideoTexture.ts"]
        VideoPlayerBackend["VideoPlayerBackend<br/>media/VideoPlayerBackend.ts"]
    end
    
    subgraph "Adapter_Space"
        MediaAdapter["MediaAdapter<br/>platform/MediaAdapter.ts"]
    end
    
    VideoNode -- "adds component" --> VideoPlayer
    VideoPlayer -- "creates via mode" --> VideoTexture
    VideoPlayer -- "creates via mode" --> VideoPlayerBackend
    MediaAdapter -- "factory methods" --> VideoTexture
    MediaAdapter -- "factory methods" --> VideoPlayerBackend
```
Sources: [src/layaAir/laya/media/VideoNode.ts:16-24](), [src/layaAir/laya/media/VideoPlayer.ts:12-31](), [src/layaAir/laya/media/VideoTexture.ts:20-47](), [src/layaAir/laya/platform/MediaAdapter.ts:55-71]()

### VideoTexture (Decoder Mode)

`VideoTexture` inherits from `BaseTexture` and serves as a video texture container created via `PAL.media.createVideoTexture()`. [src/layaAir/laya/media/VideoTexture.ts:20-47]()
- **Frame Rate Control**: Supports `useMediaFrameRate` and custom `frameRate` intervals for rendering updates. [src/layaAir/laya/media/VideoTexture.ts:62-84]()
- **Frame Rendering**: Drives texture updates via internal timer loops when `frameRender` is active. [src/layaAir/laya/media/VideoTexture.ts:90-102]()

### VideoPlayer and VideoNode

`VideoPlayer` is a component managing video playback backends, supporting both `"player"` and `"decoder"` modes. [src/layaAir/laya/media/VideoPlayer.ts:12-28]()
- **`VideoNode`**: A `Sprite` subclass that automatically attaches a `VideoPlayer` component with `HideFlags.HideAndDontSave` and exposes unified properties (`currentTime`, `volume`, `muted`, `playbackRate`, `readyState`, `duration`, `ended`, `loop`). [src/layaAir/laya/media/VideoNode.ts:16-215]()

Sources: [src/layaAir/laya/media/VideoTexture.ts:1-103](), [src/layaAir/laya/media/VideoPlayer.ts:1-219](), [src/layaAir/laya/media/VideoNode.ts:1-221]()

## MediaAdapter and Platform Integration

`MediaAdapter` initializes audio contexts (`AudioContext`) and registers media class factories (`shortAudioClass`, `longAudioClass`, `videoTextureClass`, `videoPlayerClass`) across web and mini-game platforms. [src/layaAir/laya/platform/MediaAdapter.ts:17-49]()
- **Autoplay Handling**: Manages `touchToStart` and `resumeUntilGotFocus()` to resume suspended audio contexts or media elements upon user interaction (`Event.MOUSE_UP` / `Event.FOCUS`). [src/layaAir/laya/platform/MediaAdapter.ts:20-133]()

Sources: [src/layaAir/laya/platform/MediaAdapter.ts:1-133]()

---

# Page: Input and Event System

# Input and Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/Const.ts
- src/layaAir/laya/components/Component.ts
- src/layaAir/laya/components/Script.ts
- src/layaAir/laya/d3/component/Script3D.ts
- src/layaAir/laya/display/Area2D.ts
- src/layaAir/laya/display/Input.ts
- src/layaAir/laya/display/Node.ts
- src/layaAir/laya/display/Scene2DSpecial/Camera2D.ts
- src/layaAir/laya/display/Scene2DSpecial/Scene2DSpecialManager.ts
- src/layaAir/laya/events/Event.ts
- src/layaAir/laya/events/InputManager.ts
- src/layaAir/laya/net/HttpRequest.ts
- src/layaAir/laya/platform/TextInputAdapter.ts
- src/layaAir/laya/utils/Browser.ts
- src/layaAir/laya/utils/Stat.ts
- src/layaAir/laya/utils/StatUI.ts
- src/layaAir/platforms/taobao/TbTextInputAdapter.ts
- src/samples/2d/Camera2DDemo.ts

</details>



The LayaAir Input and Event System provides a unified architecture for handling user interactions (mouse, touch, keyboard), device sensors, and internal engine communication via a robust event dispatching mechanism.

## Event Dispatching and Bubbling

At the core of the interaction system is the `EventDispatcher`, which manages listeners and event propagation across the node hierarchy.

### EventDispatcher and Delegate
`EventDispatcher` is the base class for all objects capable of dispatching events, including `Node`, `Component`, and `Stage` [src/layaAir/laya/display/Node.ts:36-36](). It utilizes a `Delegate` system to manage callbacks efficiently [src/layaAir/laya/events/InputManager.ts:78-78]().

- **`on()` / `once()`**: Registers listeners. `once` listeners are automatically removed after one execution.
- **`event()`**: Dispatches an event. If the data is an array, it is spread as arguments; otherwise, it is passed directly.
- **`Delegate`**: Handles internal arrays of callbacks and supports safe modification during execution.

### Event Bubbling
Events in LayaAir can bubble up the node hierarchy. When an event is dispatched on a `Node`, if bubbling is enabled, the event travels from the target node up to the `Stage` [src/layaAir/laya/display/Node.ts:36-57]().

Title: Event Propagation Architecture
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Target["Target Node"] -->|"Bubbles=true"| Parent["Parent Node"]
        Parent -->|"Bubbles=true"| GrandParent["Grandparent Node"]
        GrandParent -->|"Final Stop"| StageNode["Stage (ILaya.stage)"]
    end

    subgraph "Code_Entity_Space"
        EventDispatcher["EventDispatcher.event(type, data)"]
        NodeClass["Node extends EventDispatcher"]
        StageClass["Stage extends Sprite"]
        Delegate["Delegate.invoke()"]
        
        EventDispatcher -.->|"Implemented by"| NodeClass
        NodeClass -.->|"Top Level Instance"| StageClass
        EventDispatcher -.->|"Uses"| Delegate
    end
```
Sources: [src/layaAir/laya/display/Node.ts:36-57](), [src/layaAir/laya/events/InputManager.ts:78-78]()

## InputManager and Hit-Testing

The `InputManager` is the central hub for processing raw browser and platform events into engine-level events, managing mouse, keyboard, and multi-touch interactions [src/layaAir/laya/events/InputManager.ts:28-119]().

### The Hit-Testing Pipeline
When a pointer event occurs, the `InputManager` performs hit-testing to determine the target node:
1. **Platform Event Capture**: Listeners on the main canvas capture `mousedown`, `touchstart`, `mouseup`, etc [src/layaAir/laya/events/InputManager.ts:195-212]().
2. **Coordinate Transformation**: Raw coordinates are mapped to canvas coordinates and stored in `InputManager.mouseX` and `InputManager.mouseY` [src/layaAir/laya/events/InputManager.ts:55-60]().
3. **Recursive Hit-Test**: The engine traverses the display list (`Sprite` hierarchy for 2D, `Sprite3D` for 3D) respecting `mouseEnabled` and bounding boxes.
4. **Target Identification**: The active `_touchTarget` is determined and tracked [src/layaAir/laya/events/InputManager.ts:95-146]().
5. **Event Dispatching**: Mouse and touch events are dispatched through the target node and bubbled accordingly.

### Input Configuration
| Static Property | Description | Source |
| :--- | :--- | :--- |
| `multiTouchEnabled` | Enables or disables simultaneous multi-touch points (default: true). | [src/layaAir/laya/events/InputManager.ts:34]() |
| `mouseEventsEnabled` | Global toggle for pointer interactions (default: true). | [src/layaAir/laya/events/InputManager.ts:39]() |
| `keyEventsEnabled` | Global toggle for keyboard interactions (default: true). | [src/layaAir/laya/events/InputManager.ts:44]() |
| `clickTestThreshold` | Distance threshold in pixels to distinguish a click from a drag. | [src/layaAir/laya/events/InputManager.ts:49]() |

Sources: [src/layaAir/laya/events/InputManager.ts:28-212]()

## Keyboard and Touch Handling

### Keyboard Events
Keyboard events are captured globally by the `InputManager`. Developers can query key states at any time using `InputManager.hasKeyDown(key)` [src/layaAir/laya/events/InputManager.ts:186-188]().

### Script Integration
Components (`Component`, `Script`, and legacy `Script3D`) interact with the lifecycle and input system via activation hooks [src/layaAir/laya/components/Component.ts:13-184](), [src/layaAir/laya/d3/component/Script3D.ts:7]().

Title: Input Event to Component Lifecycle Mapping
```mermaid
graph LR
    subgraph "Native_Event_Space"
        KDown["KeyboardEvent (keydown)"]
        MDown["MouseEvent (mousedown)"]
        TStart["TouchEvent (touchstart)"]
    end

    subgraph "InputManager_Pipeline"
        IM["InputManager.handleMouse()"]
        IMK["InputManager.handleKeyboard()"]
    end

    subgraph "Component_Space"
        Script["Component / Script3D"]
        HookAwake["onAwake()"]
        HookEnable["onEnable()"]
    end

    KDown --> IMK
    MDown --> IM
    TStart --> IM
    IM --> HookEnable
    IMK --> HookEnable
    HookAwake -.->|"Lifecycle"| Script
    HookEnable -.->|"Lifecycle"| Script
```
Sources: [src/layaAir/laya/events/InputManager.ts:186-188](), [src/layaAir/laya/components/Component.ts:248-282](), [src/layaAir/laya/d3/component/Script3D.ts:7]()

## Input Class (Text Input)

The `Input` class extends `Text` to provide editable UI fields, bridging the engine's rendering pipeline with native platform text input adapters [src/layaAir/laya/display/Input.ts:21-21]().

- **Focus Management**: Setting `input.focus = true` delegates to `PAL.textInput.begin(this)` to activate the native input overlay [src/layaAir/laya/display/Input.ts:154-163]().
- **Input Types**: Supports standard input types (`TYPE_TEXT`, `TYPE_PASSWORD`, `TYPE_NUMBER`, `TYPE_EMAIL`, etc.) to configure the mobile virtual keyboard [src/layaAir/laya/display/Input.ts:26-92]().
- **Text Synchronization**: Text buffers are synchronized between the platform adapter and the `Input` instance via `PAL.textInput.syncText()` [src/layaAir/laya/display/Input.ts:169-173]().

Sources: [src/layaAir/laya/display/Input.ts:21-191]()

## Device Sensors and Platform Abstraction

LayaAir abstracts platform-specific quirks and device sensors through the `PAL` (Platform Abstraction Layer) and the `Browser` utility class. `Browser` provides comprehensive environment detection (`onMobile`, `onIOS`, `onAndroid`, `onWeiXin`, `onLayaRuntime`, etc.) to allow the input and event subsystems to adjust dispatch strategies according to the hosting runtime [src/layaAir/laya/utils/Browser.ts:11-240]().

Sources: [src/layaAir/laya/utils/Browser.ts:11-240]()

---

# Page: Build System and Tooling

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- bin/rollUp.html
- favicon.ico
- package.json
- scripts/buildApiDoc.mjs
- scripts/buildApiDocTemplate.html
- scripts/buildEngine.mjs
- scripts/buildPerf.mjs
- scripts/buildSamples.mjs
- scripts/config.mjs
- scripts/rollupPlugins.mjs
- src/layaAir/LayaEnv.ts
- src/layaAir/laya/d3/graphics/IndexBuffer3D.ts
- src/layaAir/laya/d3/shader/lighting/ShadowCommon.glsl
- src/layaAir/laya/d3/shader/lighting/ShadowSampler.glsl
- src/layaAir/laya/navigation/2D/Navgiation2DUtils.ts
- src/layaAir/laya/navigation/common/NavMeshGrid.ts
- src/layaAir/laya/resource/Mesh2D.ts
- src/layaAir/laya/spine/ModuleDefNative.ts
- src/layaAir/laya/spine/ModuleDefWeb.ts
- src/layaAir/laya/spine/handle/NativeSpineRenderDataHandle.ts
- src/layaAir/laya/spine/handle/WebSpineRenderDataHandle.ts
- src/layaAir/laya/spine/native/NativeSpineFactory.ts
- src/layaAir/laya/spine/web/JSSpineFactory.ts
- src/layaAir/laya/spine/web/base/2d/Spine2DNormalRenderUpdater.ts
- src/layaAir/laya/spine/web/base/2d/SpineGlobalMeshManager.ts
- src/layaAir/laya/spine/web/base/2d/SpineOptimizeRender2D.ts
- src/layaAir/laya/spine/web/base/2d/SpineRendererTypes2D.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineBufferDataView.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineNormalBatch.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineWholeBuffer.ts
- src/layaAir/laya/spine/web/base/3d/SpineOptimizeRender3D.ts
- src/layaAir/laya/spine/web/base/optimize/SpineNormalRenderUpdater.ts
- src/samples/3d/LayaAir3D_Sprite3D/Spine3DDemo.ts

</details>



## Purpose and Scope

This document covers LayaAir's build system architecture, development tools, and platform integration mechanisms. It details the configuration of engine bundles, the Rollup/Gulp-based build pipeline, automated documentation generation, and the integration of high-performance modules like WebGPU and WebAssembly (WASM).

As a parent page, this section provides a high-level overview. For deeper technical details, please refer to the child pages:
- For bundle definitions in `scripts/config.mjs`, TypeScript compilation, and Rollup configuration, see [Engine Bundles and Rollup Configuration](#12.1).
- For runtime debugging overlays (`Stat`/`StatUI`) and TypeDoc API documentation generation, see [Performance Profiling and Debug Tools](#12.2).
- For physics, animation culling, and headless regression test suites, see [Automated Tests and Regression Suites](#12.3).

Sources: [package.json:1-63](), [scripts/config.mjs:1-169](), [scripts/buildEngine.mjs:1-165]()

## Build System Architecture

LayaAir utilizes a Node.js-based build system primarily driven by `npm` scripts and specialized build scripts located in the `scripts/` directory. The system handles TypeScript compilation, shader asset management, and the bundling of core engine modules.

### Core Build Pipeline

Diagram: Core Build Pipeline Architecture
```mermaid
flowchart TD
    subgraph "Build_Scripts_scripts"
        BuildEngine["buildEngine.mjs"]
        BuildSamples["buildSamples.mjs"]
        BuildApiDoc["buildApiDoc.mjs"]
        ConfigMJS["config.mjs"]
    end
    
    subgraph "Source_Processing"
        TSC["TypeScript_Compiler_tsc"]
        ShaderCopy["Shader_Processing_copy-and-watch"]
        JSLibsCopy["JS_Libs_Copy_copyfiles"]
    end
    
    subgraph "Output_Directories_bin"
        TSCOut["bin/tsc/"]
        JsLibsOut["bin/jsLibs/"]
        BuildLibs["build/libs/"]
    end
    
    subgraph "Documentation_docs"
        TypeDoc["Typedoc_Engine"]
        HTMLDocs["API_HTML_Files"]
    end

    BuildEngine --> ConfigMJS
    ConfigMJS --> TSC
    TSC --> TSCOut
    
    BuildEngine --> ShaderCopy
    ShaderCopy --> TSCOut
    
    BuildEngine --> JSLibsCopy
    JSLibsCopy --> JsLibsOut
    
    BuildEngine --> Rollup["Rollup_Bundler"]
    Rollup --> BuildLibs
    
    BuildSamples --> TSCOut
    BuildApiDoc --> TypeDoc
    TypeDoc --> HTMLDocs
```
Sources: [package.json:6-23](), [scripts/buildEngine.mjs:28-165](), [scripts/config.mjs:14-169]()

The build pipeline is orchestrated through `package.json` scripts, utilizing `ts-morph` for TypeScript manipulation and `rollup` for final bundling [package.json:35-45](). The `buildEngine.mjs` script manages the compilation of the engine core, while `buildSamples.mjs` handles example projects [package.json:8-10]().

### NPM Scripts and Development Workflow

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `start` | `npm-run-all clean copyShaders copyJsLibs --parallel watchShaders watchSamples` | Launches development mode with watchers for shaders and samples [package.json:7](). |
| `build` | `node scripts/buildEngine.mjs` | Executes the main engine compilation and bundling process [package.json:8](). |
| `buildSamples` | `node scripts/buildSamples.mjs` | Compiles the engine sample projects [package.json:10](). |
| `buildApi` | `node scripts/buildApiDoc.mjs` | Generates the API documentation using TypeDoc [package.json:13](). |
| `clean` | `rimraf ./bin/tsc` | Removes temporary TypeScript compilation artifacts [package.json:16](). |
| `copyShaders` | `copyfiles -u 1 ./src/**/*.{glsl,vs,fs} ./bin/tsc/` | Moves GLSL, VS, and FS files into the build output directory [package.json:17](). |

Sources: [package.json:6-23]()

For further configuration details, see [Engine Bundles and Rollup Configuration](#12.1).

## Bundle Configuration System

LayaAir's modularity is managed through `scripts/config.mjs` [scripts/config.mjs:1-13](). This file defines how different engine subsystems (2D, 3D, Physics, UI, Render Drivers) are grouped into distributable JavaScript files.

### Bundle Definition Structure

Each entry in `allBundles` defines a logical part of the engine:
- **name**: The resulting filename (e.g., `core` results in `laya.core.js`) [scripts/config.mjs:9]().
- **input**: Glob patterns for source files relative to `src/layaAir` [scripts/config.mjs:10]().
- **copy**: Static assets or worker scripts to move alongside the bundle [scripts/config.mjs:11]().
- **output**: Specific merge instructions for combining compiled code with external libraries [scripts/config.mjs:12]().

**Major Engine Bundles:**

| Bundle Name | Primary Contents |
| :--- | :--- |
| `core` | `Laya`, `LayaEnv`, `Node`, `Sprite`, Resource Management, 2D Rendering [scripts/config.mjs:14-64](). |
| `d3` | `Laya3D`, `Scene3D`, `Camera`, `Mesh`, `Material`, 3D Animation [scripts/config.mjs:65-105](). |
| `opengl_2D` / `opengl_3D` | OpenGLESDriver and runtime module data for native platforms [scripts/config.mjs:114-130](). |
| `modernAPIs_2D` / `modernAPIs_3D` | LayaXDriver and WebGPU/Vulkan render path components [scripts/config.mjs:132-169](). |
| `no-render` | Headless execution drivers (`NoRenderDriver`) [scripts/config.mjs:107-112](). |

Sources: [scripts/config.mjs:14-169]()

## API Documentation Generation

The `scripts/buildApiDoc.mjs` script manages the generation of the engine's technical documentation [scripts/buildApiDoc.mjs:1-37](). It uses `typedoc` with custom configuration and exclusion rules to maintain clean public API documentation [scripts/buildApiDoc.mjs:41-187]().

**Documentation Features:**
- **Custom Tags**: Supports engine-specific tags like `@blueprintable`, `@perfTag`, and bilingual tags `@en`/`@zh` [scripts/buildApiDoc.mjs:7-10]().
- **Exclusion List**: Automatically filters out internal classes, loaders, and legacy files (e.g., `**/LoadModelV04.ts`, `**/glTFInterface.ts`) to keep the public output focused [scripts/buildApiDoc.mjs:48-184]().
- **Multi-versioning**: Managed via script configuration to support documentation generation across multiple versions [scripts/buildApiDoc.mjs:16-22]().

Sources: [scripts/buildApiDoc.mjs:1-187]()

For detailed documentation workflows, see [Performance Profiling and Debug Tools](#12.2).

## Deployment and Environment

The `LayaEnv` class provides global state flags that the build system and engine use to adapt behavior across different deployment targets [src/layaAir/LayaEnv.ts:4-51]().

| Flag | Purpose |
| :--- | :--- |
| `LayaEnv.version` | Tracks the current engine version (e.g., `"3.4.2"`) [src/layaAir/LayaEnv.ts:10](). |
| `LayaEnv.isConch` | Detects if running in the LayaNative (Conch) environment [src/layaAir/LayaEnv.ts:31](). |
| `LayaEnv.isModernAPIs` | Detects if the engine is using the WebGPU/LayaX-based modern API backend [src/layaAir/LayaEnv.ts:38](). |
| `LayaEnv.isEditor` | Distinguishes between standalone runtime and IDE usage [src/layaAir/LayaEnv.ts:45](). |
| `LayaEnv.isPlaying` | Differentiates between IDE scene editing and game play mode [src/layaAir/LayaEnv.ts:17](). |
| `LayaEnv.isPreview` | Distinguishes between preview mode and final product mode [src/layaAir/LayaEnv.ts:24](). |

Sources: [src/layaAir/LayaEnv.ts:4-51]()

---

## Child Pages

- [Engine Bundles and Rollup Configuration](#12.1)
- [Performance Profiling and Debug Tools](#12.2)
- [Automated Tests and Regression Suites](#12.3)

---

# Page: Engine Bundles and Rollup Configuration

# Engine Bundles and Rollup Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- bin/index.html
- bin/rollUp.html
- favicon.ico
- package.json
- scripts/buildApiDoc.mjs
- scripts/buildApiDocTemplate.html
- scripts/buildEngine.mjs
- scripts/buildPerf.mjs
- scripts/buildSamples.mjs
- scripts/config.mjs
- scripts/rollupPlugins.mjs
- src/layaAir/LayaEnv.ts
- src/layaAir/jsLibs/nagabind.js
- src/layaAir/jsLibs/nagabind_bg.wasm
- src/layaAir/jsLibs/shader_compiler_web.js
- src/layaAir/jsLibs/shader_compiler_web.wasm
- src/layaAir/laya/d3/graphics/IndexBuffer3D.ts
- src/layaAir/laya/d3/shader/lighting/ShadowCommon.glsl
- src/layaAir/laya/d3/shader/lighting/ShadowSampler.glsl
- src/layaAir/laya/loaders/ComputeShaderLoader.ts
- src/layaAir/laya/loaders/ComputeShaderParser.ts
- src/layaAir/laya/navigation/2D/Navgiation2DUtils.ts
- src/layaAir/laya/navigation/common/NavMeshGrid.ts
- src/layaAir/laya/resource/Mesh2D.ts
- src/layaAir/laya/spine/ModuleDefNative.ts
- src/layaAir/laya/spine/ModuleDefWeb.ts
- src/layaAir/laya/spine/handle/NativeSpineRenderDataHandle.ts
- src/layaAir/laya/spine/handle/WebSpineRenderDataHandle.ts
- src/layaAir/laya/spine/native/NativeSpineFactory.ts
- src/layaAir/laya/spine/web/JSSpineFactory.ts
- src/layaAir/laya/spine/web/base/2d/Spine2DNormalRenderUpdater.ts
- src/layaAir/laya/spine/web/base/2d/SpineGlobalMeshManager.ts
- src/layaAir/laya/spine/web/base/2d/SpineOptimizeRender2D.ts
- src/layaAir/laya/spine/web/base/2d/SpineRendererTypes2D.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineBufferDataView.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineNormalBatch.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineWholeBuffer.ts
- src/layaAir/laya/spine/web/base/3d/SpineOptimizeRender3D.ts
- src/layaAir/laya/spine/web/base/optimize/SpineNormalRenderUpdater.ts
- src/samples/3d/LayaAir3D_Mesh/MeshSimplyToolUtil.ts
- src/samples/3d/LayaAir3D_Sprite3D/Spine3DDemo.ts

</details>



The purpose and scope of this document is to detail the engine's modular bundle definitions in `scripts/config.mjs`, the Rollup build pipeline and TypeScript compilation orchestrated by `scripts/buildEngine.mjs`, bytecode validation via `scripts/checkJsBytecode.mjs`, and how to add new modules or extend existing engine packages.

---

## 1. Bundle Definitions

The LayaAir build system modularizes the engine into discrete functional units. This architecture allows developers to include only necessary parts of the engine (e.g., `core`, `d3`, physics, or UI) to optimize load times and memory usage. The boundaries of each module are configured in `scripts/config.mjs`.

### Key Bundle Properties
| Property | Description |
| :--- | :--- |
| `name` | The unique identifier for the bundle. Determines the output file name pattern `laya.[name].js` [scripts/config.mjs:3-9](). |
| `input` | An array of file paths or glob patterns relative to `src/layaAir` compiled into the bundle [scripts/config.mjs:10-10](). |
| `copy` | Optional external assets or helper scripts copied directly to the output directory [scripts/config.mjs:11-11](). |
| `output` | Optional configuration for merging Rollup output files with additional binary or script blocks [scripts/config.mjs:12-12](). |

### Core and Subsystem Bundles
*   **core**: The foundational layer containing the scene graph, 2D rendering primitives, resource loaders, and math utilities [scripts/config.mjs:14-63](). It registers core classes via `ModuleDef.ts` [src/layaAir/laya/ModuleDef.ts:1-126]().
*   **d3**: The 3D extension bundle including the 3D scene graph, lighting, materials, skeletal animation, and 3D math structures [scripts/config.mjs:64-105]().
*   **no-render**: A headless rendering driver module used for non-visual testing environments or server-side rendering [scripts/config.mjs:108-112]().

### Render Driver Bundles
LayaAir provides specialized driver bundles for distinct graphics APIs:
*   **opengl_2D / opengl_3D**: Rendering pipeline implementations for native mobile platforms utilizing OpenGL ES [scripts/config.mjs:115-130]().
*   **modernAPIs_2D / modernAPIs_3D**: Next-generation rendering backend (LayaX) supporting WebGPU and high-performance native graphics APIs [scripts/config.mjs:132-172]().

```mermaid
graph TD
    subgraph "Public_Bundles"
        CORE["laya.core.js"]
        D3["laya.d3.js"]
        NORENDER["laya.no-render.js"]
    end

    subgraph "Internal_Input_Globs"
        CORE_IN["input: laya/display/*, laya/resource/*, laya/maths/*"]
        D3_IN["input: laya/d3/*, laya/Physics3D/*"]
        NORENDER_IN["input: laya/RenderDriver/NoRenderDriver/*"]
    end

    CORE --> CORE_IN
    D3 --> D3_IN
    NORENDER --> NORENDER_IN
    D3 -.-> CORE
```
Sources: [scripts/config.mjs:14-172](), [src/layaAir/laya/ModuleDef.ts:1-126]()

---

## 2. Rollup Build Pipeline and TypeScript Compilation

The engine build process is orchestrated by `scripts/buildEngine.mjs` and invoked via `npm run build` [package.json:8](). It bridges TypeScript source emission with Rollup's modular bundling pipeline.

### Compilation and Packaging Flow
1.  **TypeScript Emission**: The build script initializes a `ts-morph` `Project` instance configured by `./src/layaAir/tsconfig.json` to emit transpiled JavaScript into `./bin/tsc/` [scripts/buildEngine.mjs:35-40]().
2.  **Shader Asset Processing**: Shader files (`.glsl`, `.vs`, `.fs`, `.wgsl`) are copied into the compilation tree [scripts/buildEngine.mjs:45-45]() and processed using a custom Rollup `glsl` plugin that handles shader minification, compression, and sourcemapping [scripts/buildEngine.mjs:116-121]().
3.  **Module Resolution**: The `myMultiInput` plugin intercepts imports, ensuring external references map correctly to the global `Laya` namespace while packaging designated file sets [scripts/buildEngine.mjs:58-89]().
4.  **Namespace Fixups**: Rollup outputs IIFE bundles which undergo post-processing string replacements to attach exports securely to `window.Laya` [scripts/buildEngine.mjs:142-147]().

```mermaid
sequenceDiagram
    participant CLI as "npm run build"
    participant BE as "scripts/buildEngine.mjs"
    participant TS as "ts-morph Project"
    participant CFG as "scripts/config.mjs"
    participant R as "Rollup Bundler"

    CLI->>BE: "Execute buildEngine.mjs"
    BE->>TS: "Compile src/layaAir (tsconfig.json)"
    TS-->BE: "Emit JS to bin/tsc/"
    BE->>CFG: "Load allBundles definitions"
    loop "For each bundle"
        BE->>R: "rollup.rollup(input config)"
        R->>R: "Apply glsl compression & sourcemaps"
        R->>BE: "Write IIFE bundle output"
        BE->>BE: "Rewrite window.Laya namespace"
    end
```
Sources: [package.json:6-22](), [scripts/buildEngine.mjs:28-165](), [scripts/config.mjs:1-13]()

---

## 3. JS Bytecode Checks and Validation

To maintain target engine runtime safety and catch malformed syntax or non-standard bytecode constructions across platform targets, LayaAir includes an automated bytecode validation script.

*   **Execution Script**: Triggered via `npm run check:js-bytecode` which executes `node scripts/checkJsBytecode.mjs` [package.json:9-9]().
*   **Validation Scope**: Scans generated bundle files or intermediate compilation outputs to ensure compatibility with strict runtime engines (such as mini-game virtual machines and native Conch/RT runtimes).

Sources: [package.json:6-10]()

---

## 4. Extending and Adding Modules

Extending the LayaAir engine or introducing a custom module requires updating both source definitions and build rules.

### Adding a Custom Bundle
1.  Implement the feature source files within a designated directory under `src/layaAir/laya/custom/`.
2.  Register the new bundle entry in `scripts/config.mjs`:
    ```javascript
    {
        name: 'custom',
        input: ['laya/custom/**/*.*']
    }
    ```
3.  Execute `npm run build` to compile and bundle the new module into `build/libs/laya.custom.js`.

### Class Registration and Module Definitions
For classes to support dynamic instantiation, serialization, and IDE scene graph deserialization, they must be registered via `ClassUtils.regClass` inside their respective `ModuleDef.ts` files [src/layaAir/laya/ModuleDef.ts:68-126](), [src/layaAir/laya/d3/ModuleDef.ts:63-131](). UI components similarly register through `src/layaAir/laya/ui/ModuleDef.ts`.

Sources: [scripts/config.mjs:1-13](), [src/layaAir/laya/ModuleDef.ts:68-126](), [src/layaAir/laya/d3/ModuleDef.ts:63-131]()

---

## 5. Environment and Versioning

The engine packaging and execution environment are governed by runtime flags exposed through the `LayaEnv` utility class.

*   **Version Tracking**: Engine version metadata is maintained in `LayaEnv.version` [src/layaAir/LayaEnv.ts:10]().
*   **Execution Flags**: `isPlaying`, `isPreview`, and `isConch` (native platform detection) enable conditional execution paths across preview modes and native shells [src/layaAir/LayaEnv.ts:17-31]().
*   **Modern API Support**: `LayaEnv.isModernAPIs` detects the presence of `conchLayaXDevice` to activate WebGPU-backed modern render paths [src/layaAir/LayaEnv.ts:38]().

Sources: [src/layaAir/LayaEnv.ts:4-51]()

---

# Page: Performance Profiling and Debug Tools

# Performance Profiling and Debug Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- bin/rollUp.html
- favicon.ico
- package.json
- scripts/buildApiDoc.mjs
- scripts/buildApiDocTemplate.html
- src/layaAir/LayaEnv.ts
- src/layaAir/laya/d3/graphics/IndexBuffer3D.ts
- src/layaAir/laya/d3/shader/lighting/ShadowCommon.glsl
- src/layaAir/laya/d3/shader/lighting/ShadowSampler.glsl
- src/layaAir/laya/display/Input.ts
- src/layaAir/laya/navigation/2D/Navgiation2DUtils.ts
- src/layaAir/laya/navigation/common/NavMeshGrid.ts
- src/layaAir/laya/net/HttpRequest.ts
- src/layaAir/laya/platform/TextInputAdapter.ts
- src/layaAir/laya/resource/Mesh2D.ts
- src/layaAir/laya/utils/Browser.ts
- src/layaAir/laya/utils/Stat.ts
- src/layaAir/laya/utils/StatUI.ts
- src/layaAir/platforms/taobao/TbTextInputAdapter.ts

</details>



This wiki page documents LayaAir's performance profiling tools, statistics overlays, global runtime configuration toggles, and documentation generation scripts. It covers real-time monitoring of metrics such as FPS, draw calls, and GPU memory via `Stat` and `StatUI`, runtime environment introspection using `LayaEnv` and `Browser`, and the API documentation pipeline (`docTool` and `scripts/buildApiDoc.mjs`).

---

## 1. Performance Statistics (`Stat` & `StatUI`)

The `Stat` class serves as the primary user-facing interface for tracking engine performance metrics. It synchronizes with `StatUI` to render a real-time textual overlay on the main game stage.

### Key Metrics Tracked
The engine tracks performance counters categorized within the `StatElement` enum:
- **Frame & Timing**: FPS (`CT_FPS`), Frame Time (`T_Frame_Time`) [src/layaAir/laya/utils/Stat.ts:23](), [src/layaAir/laya/utils/Stat.ts:180]().
- **Rendering Counts**: 2D Sprite count (`C_Sprite2DCount`), 3D Sprite count (`C_Sprite3DCount`), Draw Calls (`CT_DrawCall`), Triangle count (`CT_Triangle`) [src/layaAir/laya/utils/Stat.ts:181-184]().
- **Memory Consumption**: Total GPU Memory (`M_GPUMemory`), Texture Memory (`M_AllTexture`), Render Texture Memory (`M_RenderTexture`), and GPU Buffer Memory (`M_GPUBuffer`) [src/layaAir/laya/utils/Stat.ts:194-197]().
- **3D Subsystems**: Main frustum culling time (`T_CullMain`), Shadow Draw Calls (`CT_ShadowDrawCall`), Depth Cast Draw Calls (`CT_DepthCastDrawCall`), and Instancing Draw Calls (`CT_Instancing_DrawCall`) [src/layaAir/laya/utils/Stat.ts:188-193]().

### Implementation & Data Flow
The statistics system uses a producer-consumer pattern where `LayaGL.statAgent` gathers data during engine execution, and `StatUI` polls and formats this data for the overlay [src/layaAir/laya/utils/StatUI.ts:133]().

| Class / Component | Role & Responsibility |
| :--- | :--- |
| `Stat` (`src/layaAir/laya/utils/Stat.ts`) | Manages the display lifecycle (`show`/`hide`) and schedules frame updates [src/layaAir/laya/utils/Stat.ts:11-170](). |
| `StatUI` (`src/layaAir/laya/utils/StatUI.ts`) | Constructs the UI layout using native `Text` and `Sprite` nodes rendered via an independent `IRender2DPass` [src/layaAir/laya/utils/StatUI.ts:22-145](). |
| `LayaGL.statAgent` (`src/layaAir/laya/layagl/LayaGL.ts`) | Underlying driver component supplying raw element data [src/layaAir/laya/utils/StatUI.ts:133](). |

### Performance Overlay Architecture

**Stat System Integration**
```mermaid
graph TD
    subgraph "Main_Loop"
        Loop["ILaya.systemTimer.frameLoop"] --> StatLoop["Stat.loop()"]
    end

    subgraph "Statistics_System"
        Stat["Stat"] -- "manages" --> StatUI["StatUI"]
        StatUI -- "polls_data" --> StatAgent["LayaGL.statAgent"]
        StatUI -- "updates" --> StatSprite["Sprite"]
        StatUI -- "render()" --> RenderPass["IRender2DPass.fowardRender"]
    end

    StatLoop --> StatUIUpdate["StatUI.update()"]
    StatUIUpdate -- "getElementData()" --> StatAgent
    Stat -- "render()" --> StatUIRender["StatUI.render()"]
```
Sources: [src/layaAir/laya/utils/Stat.ts:148-169](), [src/layaAir/laya/utils/StatUI.ts:81-144]()

---

## 2. Global Configuration and Performance Toggles

The `Stat` class provides static flags to toggle major engine subsystems on or off. This allows developers to isolate bottlenecks during profiling.

### Available Toggles
- **Shadows & Lighting**: `Stat.enableShadow`, `Stat.enableLight`, `Stat.enableMulLight` [src/layaAir/laya/utils/Stat.ts:43-54]()
- **Rendering Features**: `Stat.enableCameraCMD`, `Stat.enablePostprocess`, `Stat.enableSkin`, `Stat.enableTransparent`, `Stat.enableParticle`, `Stat.enableOpaque`, `Stat.enableSpine` [src/layaAir/laya/utils/Stat.ts:58-103]()
- **System Updates**: `Stat.enableAnimatorUpdate`, `Stat.enablePhysicsUpdate` [src/layaAir/laya/utils/Stat.ts:80-88]()

### Environmental Introspection
- **`Browser` (`src/layaAir/laya/utils/Browser.ts`)**: Provides platform flags (`onMobile`, `onDevTools`, `onWXMiniGame`, etc.) that dictate responsive UI adaptations, such as adjusting `StatUI` font sizes for high-DPI screens [src/layaAir/laya/utils/Browser.ts:25-233](), [src/layaAir/laya/utils/StatUI.ts:57-65]().
- **`LayaEnv` (`src/layaAir/LayaEnv.ts`)**: Exposes runtime state flags like `isPlaying`, `isPreview`, `isConch` (Native Runtime), and `isModernAPIs` (WebGPU backend) [src/layaAir/LayaEnv.ts:10-38]().

Sources: [src/layaAir/laya/utils/Stat.ts:43-103](), [src/layaAir/laya/utils/Browser.ts:25-233](), [src/layaAir/LayaEnv.ts:10-38]()

---

## 3. Documentation Generation Tool (`docTool`)

LayaAir incorporates a documentation build pipeline that extracts inline comments from TypeScript source files and produces Markdown-based API documentation.

### Toolchain and Scripts
- **DocTool Build**: Compiles the documentation generator project located in the `./docTool` directory (`npm run buildDocTool`) [package.json:20]().
- **TypeDoc Execution**: The script `scripts/buildApiDoc.mjs` integrates TypeDoc to parse `src/layaAir` and emit versioned documentation (`docs/3.4`, etc.) [scripts/buildApiDoc.mjs:6-35]().
- **Tag Filtering**: Custom tags such as `@en`, `@zh`, `@perfTag`, `@blueprintable`, and internal exclusion filters ensure clean API documentation output [scripts/buildApiDoc.mjs:7-10, 41-186]().

Sources: [package.json:20-22](), [scripts/buildApiDoc.mjs:6-186]()

---

## 4. System Entity Mapping

The following diagram associates the profiling subsystems, global environment utilities, and documentation components with their respective source files.

**Performance and Debug System Entity Map**
```mermaid
classDiagram
    class Stat {
        +elements: StatElement[]
        +show(x, y)
        +hide()
        +FPS: number
    }
    class StatUI {
        -_sp: Sprite
        -_txt: Text
        -_pass: IRender2DPass
        +update()
        +render()
    }
    class Browser {
        +onMobile: boolean
        +onDevTools: boolean
    }
    class LayaEnv {
        +isPlaying: boolean
        +isConch: boolean
        +isModernAPIs: boolean
    }
    class buildApiDoc {
        +main()
    }

    Stat --> StatUI : "instantiates and updates"
    StatUI ..> Browser : "reads dpi and platform"
    LayaEnv ..> Stat : "configures runtime state"
    buildApiDoc --> packageJson : "parsed via scripts"
```
Sources: [src/layaAir/laya/utils/Stat.ts:11-176](), [src/layaAir/laya/utils/StatUI.ts:22-145](), [src/layaAir/laya/utils/Browser.ts:11-240](), [src/layaAir/LayaEnv.ts:4-51](), [scripts/buildApiDoc.mjs:37-187]()

---

# Page: Automated Tests and Regression Suites

# Automated Tests and Regression Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CPUPARTICLE_BASELINE.md
- scripts/checkJsBytecode.mjs
- scripts/checkJsBytecodeWorker.mjs
- src/layaAir/jsLibs/bullet.js
- src/layaAir/jsLibs/bullet.wasm
- src/layaAir/jsLibs/bullet.wasm.js
- src/layaAir/jsLibs/laya.Box2D.js
- src/layaAir/jsLibs/laya.Box2D.wasm.js
- src/layaAir/jsLibs/laya.Box2D.wasm.wasm
- src/layaAir/jsLibs/physx.release.js
- src/layaAir/jsLibs/physx.release.wasm
- src/layaAir/jsLibs/physx.wasm.js
- src/layaAir/laya/Physics3D/Bullet/Vehicle/btVehicle.ts
- src/layaAir/laya/Physics3D/Bullet/Vehicle/btWheelCollider.ts
- src/layaAir/laya/Physics3D/PhysX/pxPhysicsCreateUtil.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/IIndexBuffer.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/IVertexBuffer.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXRenderEngine.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXBounds.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXDefineDatas.ts
- src/layaAir/laya/RenderDriver/NoRenderDriver/DriverDevice/NoRenderDeviceFactory.ts
- src/layaAir/laya/RenderDriver/NoRenderDriver/DriverDevice/NoRenderUnitModuleDataFactory.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESIndexBuffer.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/NativeBounds.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLIndexBuffer.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLVertexBuffer.ts
- src/layaAir/laya/components/ComponentDriver.ts
- tests/component-driver-dispatch.cjs
- tests/layax-preparation-state.mjs
- tests/norender/cli-regression.ts
- tests/norender/run-cli.mjs
- tests/norender/state.test.cjs
- tests/physics/box2d-regression.cjs
- tests/physics/bullet-behavior.json

</details>



## Purpose and Scope

This page documents the automated test infrastructure and regression suites located in `tests/` and `scripts/`. LayaAir incorporates a robust headless testing environment, physics behavior baselines (Box2D, Bullet, and PhysX), spatial bounds/culling verifications, and bytecode validation checks to ensure engine stability across multi-backend render drivers (WebGL, WebGPU, LayaX, and headless NoRender).

---

## Headless Testing Framework and NoRenderDriver

To execute unit and integration tests without a browser or DOM environment, LayaAir uses the `NoRenderDriver` subsystem. This driver bypasses WebGL/WebGPU context creation while maintaining full scene graph, component lifecycle, and mathematical calculations.

The core factory for this mode is `NoRenderDeviceFactory`, which provides stubs for shaders, buffers, and uniform maps:

```typescript
export class NoRenderDeviceFactory implements IRenderDeviceFactory {
    private _uniformMaps = new Map<string, NoRenderCommandUnifojrmMap>();
    createShaderInstance(shaderProcessInfo: ShaderProcessInfo, shaderPass: ShaderCompileDefineBase): IShaderInstance {
        return new NoRenderShaderInstance();
    }
    createIndexBuffer(bufferUsage: BufferUsage): IIndexBuffer {
        return new NoRenderIndexBuffer();
    }
    // ...
}
```
*Sources: [src/layaAir/laya/RenderDriver/NoRenderDriver/DriverDevice/NoRenderDeviceFactory.ts:1-163]()*

Headless CLI tests are orchestrated via Node.js scripts under `tests/norender/`, such as `tests/norender/run-cli.mjs`, `tests/norender/cli-regression.ts`, and `tests/norender/state.test.cjs`.

### Diagram: Headless CLI Test Execution Flow

```mermaid
graph TD
    subgraph "CLI Space"
        A["NodeJSCLI"] --> B["tests/norender/run-cli.mjs"]
        B --> C["tests/norender/state.test.cjs"]
    end
    subgraph "Engine Core Space"
        C --> D["Laya.init()"]
        D --> E["NoRenderDeviceFactory.ts"]
        E --> F["NoRenderShaderInstance"]
        E --> G["NoRenderVertexBuffer"]
    end
    subgraph "Lifecycle Space"
        C --> H["ComponentDriver.ts"]
        H --> I["callUpdate()"]
    end
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [src/layaAir/laya/RenderDriver/NoRenderDriver/DriverDevice/NoRenderDeviceFactory.ts:1-163](), [src/layaAir/laya/components/ComponentDriver.ts:44-57]()*

---

## Physics Behavior Baselines and WASM Integration

Physics regression suites validate determinism and numerical stability across Box2D (2D) and Bullet/PhysX (3D) engines. 

- **Box2D Regression**: `tests/physics/box2d-regression.cjs` tests rigid bodies, collisions, and joint constraints using `src/layaAir/jsLibs/laya.Box2D.js` [src/layaAir/jsLibs/laya.Box2D.js:1-8]() and `src/layaAir/jsLibs/laya.Box2D.wasm.js` [src/layaAir/jsLibs/laya.Box2D.wasm.js:1-8]().
- **Bullet Behavior**: `tests/physics/bullet-behavior.json` stores deterministic reference data for 3D collision manifolds, initialized via `src/layaAir/jsLibs/bullet.wasm.js` [src/layaAir/jsLibs/bullet.wasm.js:11-22]().
- **PhysX Initialization**: Verified through `pxPhysicsCreateUtil` memory allocation and capability mapping:

```typescript
export class pxPhysicsCreateUtil implements IPhysicsCreateUtil {
    initialize(): Promise<void> {
        const initialMemory = Math.max(16, Config3D.defaultPhysicsMemory) * 1024 * 1024;
        return (window as any).PHYSX({ INITIAL_MEMORY: initialMemory }).then((PHYSX: any) => {
            this._init(PHYSX);
            console.log("PhysX loaded.");
            this.initPhysicsCapable();
            // ...
        });
    }
}
```
*Sources: [src/layaAir/laya/Physics3D/PhysX/pxPhysicsCreateUtil.ts:48-110]()*

### Diagram: Physics Baseline Validation Pipeline

```mermaid
graph TD
    subgraph "Test Suite Space"
        BT["box2d-regression.cjs"] --> BX["Box2D Module"]
        BB["bullet-behavior.json"] --> BL["Bullet/PhysX Runtime"]
    end
    subgraph "Physics Bridge Space"
        BX --> W1["laya.Box2D.wasm.js"]
        BL --> W2["bullet.wasm.js"]
        BL --> UT["pxPhysicsCreateUtil.ts"]
    end
    subgraph "Simulation Space"
        UT --> SIM["PhysicsSimulation"]
        SIM --> COL["RigidBody3D/Collider"]
    end

    style BT fill:#fff,stroke:#333,stroke-width:2px
    style UT fill:#fff,stroke:#333,stroke-width:2px
    style SIM fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [src/layaAir/laya/Physics3D/PhysX/pxPhysicsCreateUtil.ts:93-110](), [src/layaAir/jsLibs/bullet.wasm.js:11-22](), [src/layaAir/jsLibs/laya.Box2D.js:1-8]()*

---

## Spatial Bounds, Culling, and Render Batching Suites

Regression suites monitor bounding box calculation accuracy, frustum culling behavior, and render-element batching across native bridges.

- **NativeBounds Batching**: `NativeBounds.setMinMaxBatch` processes batched bounding updates for native runtimes, ensuring performance and correctness in culling passes:

```typescript
export class NativeBounds implements IClone {
    static setMinMaxBatch(targets: readonly Bounds[], values: Float64Array, count: number): boolean {
        if (this._batchBusy || count === 0) return false;
        const first = targets[0]._imp;
        if (!(first instanceof NativeBounds) || typeof first._nativeObj?.setMinMaxBatch !== "function") return false;
        this._batchBusy = true;
        try {
            for (let i = 0; i < count; i++) {
                // ...
            }
            if (!first._nativeObj.setMinMaxBatch(this._batchTargets, values.buffer, values.byteOffset, count))
                throw new Error("Native Bounds batch rejected");
            return true;
        } finally {
            this._batchTargets.length = 0;
            this._batchBusy = false;
        }
    }
}
```
*Sources: [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/NativeBounds.ts:11-35]()*

- **LayaXBounds**: Implements a similar shared memory buffer contract for the LayaX backend [src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXBounds.ts:13-43]().
- **Component Lifecycle Dispatch**: Tested via `tests/component-driver-dispatch.cjs`, leveraging `ComponentDriver` to dispatch `callUpdate`, `callLateUpdate`, and `callStart` [src/layaAir/laya/components/ComponentDriver.ts:24-77]().

---

## Bytecode Checks and Utility Test Scripts

To prevent packaging errors and syntax regressions, the build toolchain incorporates automated script checks:

| Script Path | Purpose |
| :--- | :--- |
| `scripts/checkJsBytecode.mjs` | Verifies JavaScript bundle syntax and ES feature compatibility. |
| `scripts/checkJsBytecodeWorker.mjs` | Offloads bytecode verification to a worker thread for performance. |
| `tests/layax-preparation-state.mjs` | Validates LayaX backend pipeline state initialization. |

### Running Test Suites

Tests can be executed locally using Node.js via the root package runner or direct script invocation:

```bash
# Run headless NoRender state tests
node tests/norender/run-cli.mjs

# Run box2d physics regression suite
node tests/physics/box2d-regression.cjs
```
*Sources: [tests/norender/run-cli.mjs](), [tests/physics/box2d-regression.cjs]()*

---

# Page: Render Driver Architecture

# Render Driver Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/DriverDesign/3DRenderPass/I3DRenderPass.ts
- src/layaAir/laya/RenderDriver/DriverDesign/3DRenderPass/I3DRenderPassFactory.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/ITextureContext.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXTextureContext.ts
- src/layaAir/laya/RenderDriver/NoRenderDriver/3DRenderPass/NoRender3DRenderPassFactory.ts
- src/layaAir/laya/RenderDriver/NoRenderDriver/DriverDevice/NoRenderEngineFactory.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/3DRenderPass/GLES3DRenderPassFactory.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/3DRenderPass/GLESRenderContext3D.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESTextureContext.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RT3DRenderModuleData.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebModuleData.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGL3DRenderPassFactory.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/GL2TextureContext.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/GLTextureContext.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLInternalTex.ts
- src/layaAir/laya/d3/core/render/SkyRenderElement.ts
- src/layaAir/laya/resource/RenderTexture.ts

</details>



LayaAir uses a multi-backend render driver architecture designed to abstract low-level graphics APIs from high-level engine logic. This design allows the engine to support WebGL 1.0/2.0, WebGPU, OpenGLES (native Conch runtime), LayaX/Vulkan, and headless environments through a unified set of interfaces managed by the `LayaGL` entry point [src/layaAir/laya/layagl/LayaGL.ts:12-19]().

The architecture follows a **Design/Driver** pattern where the engine core defines requirements through "Driver Design" interfaces, and specific backends implement these interfaces to handle device-specific resource management and draw calls.

---

## Multi-Backend Abstraction

The rendering layer is divided into several driver implementations. The engine selects the appropriate driver during initialization based on the platform and configuration.

### Supported Backends
*   **WebGL Driver**: The primary driver for web browsers, supporting both WebGL 1.0 and WebGL 2.0. It utilizes `WebGLEngine` to manage the GL context, resource lifecycles, and extensions like `sRGB` or `depth_texture` [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine.ts:42-162](), [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/GLTextureContext.ts:34-41](). For details, see [WebGL Render Driver](#13.1).
*   **Native Runtime Driver (OpenGLES)**: Used for native platforms (Conch runtime). It communicates with the native C++ engine via a `_nativeObj` bridge in `GLESEngine`, mapping TypeScript calls to high-performance native implementations [src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESEngine.ts:28-36](). For details, see [Native Runtime Driver](#13.2).
*   **LayaX Driver**: A modern backend for Vulkan / advanced native pipeline abstraction. For details, see [LayaX Driver and Vulkan Shader Generation](#13.3).
*   **WebGPU Driver**: A modern backend for browsers supporting WebGPU, offering better multi-threading and lower CPU overhead. For details, see [WebGPU Render Driver](#6.6).
*   **No-Render Driver**: A null-implementation provided by `NoRenderEngine` used for headless environments or server-side logic where rendering output is not required [src/layaAir/laya/RenderDriver/NoRenderDriver/DriverDevice/NoRenderEngineFactory.ts:21-31]().

### Backend Switching
The engine determines the backend during the initialization of `LayaGL`. Global factories like `renderDeviceFactory` [src/layaAir/laya/layagl/LayaGL.ts:16-16]() and `unitRenderModuleDataFactory` [src/layaAir/laya/layagl/LayaGL.ts:17-17]() ensure that regardless of the active backend, the high-level scene graph and material systems interact with a consistent API defined in `IRenderEngine` [src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/IRenderEngine.ts:8-38]().

Sources:
- [src/layaAir/laya/layagl/LayaGL.ts:12-19]()
- [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine.ts:42-162]()
- [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/GLTextureContext.ts:34-41]()
- [src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESEngine.ts:28-36]()
- [src/layaAir/laya/RenderDriver/NoRenderDriver/DriverDevice/NoRenderEngineFactory.ts:21-31]()
- [src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/IRenderEngine.ts:8-38]()

---

## Driver Design Pattern

The core of the architecture is the abstraction of rendering entities into "Internal" objects. High-level classes (like `Texture2D` or `Shader3D`) hold references to these internal driver objects via interfaces.

### Core Driver Entities

| Entity Type | Interface (Design) | WebGL Implementation | Native (GLES) Implementation |
| :--- | :--- | :--- | :--- |
| **Engine Core** | `IRenderEngine` | `WebGLEngine` | `GLESEngine` |
| **Texture Context** | `ITextureContext` | `GLTextureContext` | `GLESTextureContext` |
| **Shader Data** | `ShaderData` | `WebGLShaderData` | `RTShaderData` (Native) |
| **Render Context 3D** | `IRenderContext3D` | `WebGLRenderContext3D` | `GLESRenderContext3D` |
| **Render Element 3D** | `IRenderElement3D` | `WebGLRenderElement3D` | `GLESRenderElement3D` |

### System Architecture Diagram
The following diagram illustrates how the High-Level Engine logic interacts with the Driver Layer through the Design Interfaces.

```mermaid
graph TD
    subgraph "High-Level Engine 3D"
        Sprite3D["Sprite3D"] --> MeshRenderer["MeshRenderer"]
        MeshRenderer --> Material["Material"]
        Material --> Shader3D["Shader3D"]
    end

    subgraph "Driver Design Interfaces"
        I_Engine["IRenderEngine"]
        I_ShaderData["ShaderData"]
        I_Context["IRenderContext3D"]
        I_Element["IRenderElement3D"]
    end

    subgraph "WebGL Implementation"
        W_Engine["WebGLEngine"]
        W_ShaderData["WebGLShaderData"]
        W_Context["WebGLRenderContext3D"]
        W_Element["WebGLRenderElement3D"]
    end

    subgraph "Native Implementation GLES"
        N_Engine["GLESEngine"]
        N_ShaderData["RTShaderData"]
        N_Context["GLESRenderContext3D"]
        N_Element["GLESRenderElement3D"]
    end

    Material -.-> I_ShaderData
    I_ShaderData ==> W_ShaderData
    I_ShaderData ==> N_ShaderData
    I_Engine ==> W_Engine
    I_Engine ==> N_Engine
    I_Context ==> W_Context
    I_Context ==> N_Context
    I_Element ==> W_Element
    I_Element ==> N_Element
```
Sources:
- [src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/IRenderEngine.ts:8-38]()
- [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine.ts:42-42]()
- [src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESEngine.ts:28-28]()
- [src/layaAir/laya/RenderDriver/DriverDesign/3DRenderPass/I3DRenderPass.ts:24-54]()

---

## Shader and Data Management

The architecture uses `ShaderData` to manage uniforms and shader defines. The driver-specific implementations handle the actual upload to the GPU.

*   **WebGLShaderData**: Manages standard data for properties and uses `WebDefineDatas` for shader macros [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/WebGLShaderData.ts:27-38](). It supports Uniform Buffer Objects (UBO) via `WebGLUniformBuffer` [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/WebGLShaderData.ts:41-47](). It also manages the calculation and hashing of `RenderState` for caching [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/WebGLShaderData.ts:66-173]().
*   **WebGLShaderInstance**: Bridges high-level `ShaderPass` with low-level `GLShaderInstance` [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLShaderInstance.ts:24-31](). It uses `CommandEncoder` to organize uniform uploads for different scopes (Scene, Camera, Sprite, Material) [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLShaderInstance.ts:34-42]().

### 3D Render Node Data Flow
3D renderable objects use `IRenderElement3D` to bridge engine logic with the driver's internal representation of a renderable entity.

```mermaid
graph LR
    subgraph "Web Logic Layer"
        WElement["WebGLRenderElement3D"] --> |"geometry"| WGeom["WebGLRenderGeometryElement"]
        WElement --> |"materialShaderData"| WShader["WebGLShaderData"]
        WElement --> |"owner"| WNode["WebBaseRenderNode"]
    end

    subgraph "WebGL Driver Internals"
        WInst["WebGLShaderInstance"] --> |"_renderShaderInstance"| GLInst["GLShaderInstance"]
        GLInst --> |"_program"| GLProg["WebGLProgram"]
        GLInst --> |"_uniformMap"| GLMap["ShaderVariable_Array"]
        GLBuf["GLBuffer"] --> |"_glBuffer"| GLObj["WebGLBuffer_Object"]
    end

    WElement -.-> |"Uses"| WInst
    WInst -.-> |"Compiles via"| GLCodeGen["GLSLCodeGenerator"]
    WGeom -.-> |"Binds"| GLBuf
```
Sources:
- [src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGLRenderElement3D.ts:19-54]()
- [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLShaderInstance.ts:24-110]()
- [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine/GLShaderInstance.ts:17-52]()
- [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine/GLBuffer.ts:8-27]()

---

## Performance Monitoring
The render driver integrates with `LayaGL.statAgent` to track performance metrics across different backends [src/layaAir/laya/layagl/LayaGL.ts:18-18](). The `StatElement` enum defines tracked metrics such as `CT_DrawCall`, `T_Render_PostProcess`, and GPU buffer usage tracked in `GLBuffer` [src/layaAir/laya/layagl/StatisticsContext.ts:2-156](), [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine/GLBuffer.ts:43-44]().

Sources:
- [src/layaAir/laya/layagl/LayaGL.ts:18-18]()
- [src/layaAir/laya/layagl/StatisticsContext.ts:2-156]()
- [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine/GLBuffer.ts:43-44]()

---

## Driver Sub-Pages
For detailed technical implementations of each rendering backend, consult the following child pages:
- [WebGL Render Driver](#13.1) — Detailed documentation of the WebGL and OpenGLES browser/native pipeline.
- [Native Runtime Driver](#13.2) — Detailed documentation of the Conch/RT rendering backend and shared memory management.
- [LayaX Driver and Vulkan Shader Generation](#13.3) — Detailed documentation of the LayaX backend and GLSL-to-Vulkan code generation.

---

# Page: WebGL Render Driver

# WebGL Render Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/DriverDesign/2DRenderPass/I2DRenderPassFactory.ts
- src/layaAir/laya/RenderDriver/DriverDesign/2DRenderPass/IRender2DCMD.ts
- src/layaAir/laya/RenderDriver/DriverDesign/2DRenderPass/IRenderContext2D.ts
- src/layaAir/laya/RenderDriver/DriverDesign/2DRenderPass/IRenderElement2D.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/IRenderEngine.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/UniformBufferManager/IUniformLayout.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/UniformBufferManager/UniformBufferField.ts
- src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/UniformBufferManager/UniformBufferWriter.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/2DRenderPass/LayaXRender2DProcess.ts
- src/layaAir/laya/RenderDriver/NoRenderDriver/2DRenderPass/NoRender2DModuleData.ts
- src/layaAir/laya/RenderDriver/NoRenderDriver/2DRenderPass/NoRender2DProcess.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/2DRenderPass/GLES2DRenderCMD.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/2DRenderPass/GLESRender2DProcess.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESEngine.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESInternalRT.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESInternalTex.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESShaderInstance.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/RenderState.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRenderDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTTransform2DStore.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/RTRenderState.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebTransform2DMemoryFactory.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/WebGLShaderData.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGL2DRenderCMD.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLPrimitiveRenderElement2D.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLRender2DProcess.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLRenderContext2D.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLRenderElement2D.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGLRenderContext3D.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGLRenderElement3D.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine/GLBuffer.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine/GLRenderState.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine/GLShaderInstance.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLInternalRT.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLShaderInstance.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLUniformBuffer.ts
- src/layaAir/laya/display/Scene2DSpecial/RenderCMD2D/CommandBuffer2D.ts
- src/layaAir/laya/display/Scene2DSpecial/RenderCMD2D/Set2DRenderTargetCMD.ts
- src/layaAir/laya/display/transform2d/TreeChunk.ts
- src/layaAir/laya/webgl/shader/d2/Shader2D.ts

</details>



The WebGL Render Driver provides the high-performance 2D and 3D rendering backend for the LayaAir engine in web environments. It abstracts WebGL 1.0 and 2.0 APIs into a unified interface, managing shader compilation, texture lifecycle, uniform buffer objects (UBOs), and draw call orchestration. For native platforms, it provides a mirrored **OpenGLES** driver (`GLESEngine`) that bridges the engine's design to native C++ GLES implementations.

Sources: `[src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine.ts:37-45]()`

---

## WebGLEngine and Context Management

The `WebGLEngine` class is the central entry point for the WebGL backend, implementing the `IRenderEngine` interface. It manages context creation, hardware capabilities, and state tracking.

### Key Responsibilities and Classes
- **`WebGLEngine`**: Initializes WebGL contexts (`webgl` or `webgl2`), tracks global render passes, and manages viewports, scissors, and clear states [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine.ts:40-162]().
- **`GLTextureContext` / `GL2TextureContext`**: Handles low-level WebGL texture creation, pixel uploads, and binding for 1.0 and 2.0 pipelines [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/GLTextureContext.ts:20-42]().
- **`GLRenderState`**: Caches and applies render states (depth, blend, stencil) to avoid redundant GL driver calls [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine.ts:21-21]().

| Component | Role |
| :--- | :--- |
| `WebGLEngine` | Core rendering engine implementation and state aggregator. |
| `GLTextureContext` | WebGL 1.0/2.0 texture context abstraction. |
| `WebGLUniformBufferManager` | Manages UBO binding and updates for WebGL 2.0 [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine.ts:32-32](). |
| `GLRenderState` | State cache for blend modes, depth testing, and stencil operations. |

Sources: `[src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLEngine.ts:40-162]`, `[src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/GLTextureContext.ts:20-42]()`

---

## WebGL Shader System

LayaAir translates high-level `Shader3D` definitions into executable GPU programs through `WebGLShaderInstance` and `WebGLShaderData`.

### Data Flow and Compilation
1. **`WebGLShaderData`**: Stores uniform values, render states, and `WebDefineDatas` macro states for different scopes (Material, Sprite, Scene, Camera) [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/WebGLShaderData.ts:31-81]().
2. **`WebGLShaderInstance`**: Manages the underlying WebGL program, handles GLSL generation via `GLSLCodeGenerator`, and maps attributes and uniforms into `CommandEncoder` buckets [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLShaderInstance.ts:24-110]().
3. **Uniform Mapping**: Categorizes uniforms into `_sceneUniformParamsMap`, `_cameraUniformParamsMap`, `_spriteUniformParamsMap`, and `_materialUniformParamsMap` to optimize upload frequency [src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLShaderInstance.ts:34-44]().

Sources: `[src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/WebGLShaderData.ts:27-173]`, `[src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLShaderInstance.ts:24-110]()`

---

## 3D Render Pipeline

The 3D WebGL rendering pipeline is orchestrated by `WebGLRenderContext3D` and `WebGLRenderElement3D`.

### Natural Language to Code Entity Space (3D)

```mermaid
graph TD
    subgraph "Natural Language Space"
        SceneObj[""3D Scene Object""]
        RenderPass[""Rendering Pass""]
        MaterialDef[""Visual Material""]
    end

    subgraph "Code Entity Space"
        Node[""WebBaseRenderNode""]
        Element[""WebGLRenderElement3D""]
        Context[""WebGLRenderContext3D""]
        ShaderData[""WebGLShaderData""]
        Instance[""WebGLShaderInstance""]
    end

    SceneObj -->|"drives"| Node
    Node -->|"produces"| Element
    RenderPass -->|"configured by"| Context
    MaterialDef -->|"wraps"| ShaderData
    Element -->|"evaluates"| ShaderData
    Context -->|"renders"| Element
    Element -->|"compiles with"| Instance
```

Sources: `[src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGLRenderContext3D.ts:24-167]`, `[src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGLRenderElement3D.ts:19-166]()`

### Pipeline Implementation Details
- **`WebGLRenderContext3D`**: Manages global scene data, camera matrices, pipeline modes (`Forward`), and target bindings [src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGLRenderContext3D.ts:24-151]().
- **`WebGLRenderElement3D`**: Represents a single 3D draw instruction. It tracks material/node changes, compiles shaders conditionally based on macro variants, and updates render states [src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGLRenderElement3D.ts:19-166]().

Sources: `[src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGLRenderContext3D.ts:24-167]`, `[src/layaAir/laya/RenderDriver/WebGLDriver/3DRenderPass/WebGLRenderElement3D.ts:19-166]()`

---

## 2D Render Pipeline and Command Buffers

The 2D rendering subsystem utilizes `WebGLRender2DProcess`, `WebglRenderContext2D`, and optimized render elements like `WebGLPrimitiveRenderElement2D`.

### Natural Language to Code Entity Space (2D)

```mermaid
graph TD
    subgraph "Natural Language Space"
        DisplaySprite[""2D Display Sprite""]
        BatchCommand[""2D Render Command""]
        TargetRT[""Offscreen Render Target""]
    end

    subgraph "Code Entity Space"
        Struct[""WebRenderStruct2D""]
        Context[""WebglRenderContext2D""]
        Element[""WebGLRenderElement2D""]
        Primitive[""WebGLPrimitiveRenderElement2D""]
        Cmd[""Blit2DQuadCMD / Draw2DElementCMD""]
    end

    DisplaySprite -->|"maps to"| Struct
    BatchCommand -->|"executes"| Cmd
    TargetRT -->|"bound via"| Context
    Struct -->|"emits"| Element
    Element -->|"specializes to"| Primitive
    Context -->|"draws list"| Element
```

Sources: `[src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLRender2DProcess.ts:23-108]`, `[src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLRenderContext2D.ts:21-81]`, `[src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLPrimitiveRenderElement2D.ts:10-116]()`

### Implementation Classes
- **`WebGLRender2DProcess`**: Factory class that instantiates 2D render data handles, pass managers, primitive elements, and command buffers [src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLRender2DProcess.ts:23-108]().
- **`WebglRenderContext2D`**: Implements `IRenderContext2D`, handling 2D batch rendering, primitive state fast-paths, stencil state application, and framebuffer target switching [src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLRenderContext2D.ts:21-150]().
- **`WebGLPrimitiveRenderElement2D`**: Optimized for vector primitives and shapes, implementing uniform fast-paths when sprite states remain unchanged [src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLPrimitiveRenderElement2D.ts:10-116]().
- **2D Render Command Buffers**: Includes command classes such as `Blit2DQuadCMD`, `Draw2DElementCMD`, and `SetRendertarget2DCMD` to encapsulate deferred 2D command stream execution [src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLRender2DProcess.ts:73-83]().

Sources: `[src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLRender2DProcess.ts:23-108]`, `[src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLRenderContext2D.ts:21-150]`, `[src/layaAir/laya/RenderDriver/WebGLDriver/2DRenderPass/WebGLPrimitiveRenderElement2D.ts:10-116]()`

---

## OpenGLES Driver for Native Platforms

For native runtimes (iOS/Android via the Conch runtime), LayaAir provides the `OpenGLESDriver` backend, mirroring WebGL interfaces through native C++ bindings.

### Driver Interaction Flow

```mermaid
sequenceDiagram
    participant TS as GLESEngine (TS)
    participant Native as conchGLESEngine (C++)
    participant GPU as OpenGLES (Hardware)

    TS->>Native: new conchGLESEngine(config, mode)
    TS->>Native: initRenderEngine(canvas_nativePtr)
    Note over TS, Native: Shares memory buffer for frame/loop sync
    TS->>Native: startFrame()
    Native->>GPU: Begin frame operations
    TS->>Native: viewport(x, y, w, h)
    Native->>GPU: glViewport(...)
```

Sources: `[src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESEngine.ts:36-125]`, `[src/layaAir/laya/RenderDriver/OpenGLESDriver/2DRenderPass/GLESRender2DProcess.ts:22-85]()`

### Native Driver Classes
- **`GLESEngine`**: Manages the native `conchGLESEngine` instance, utilizing a shared `ArrayBuffer` property block to synchronize frame counters and loop states between TypeScript and C++ [src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESEngine.ts:36-65]().
- **`GLESTextureContext`**: Bridges texture creation and pixel upload calls to the native OpenGL ES texture subsystem [src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESTextureContext.ts:15-130]().
- **`GLESRender2DProcess`**: Implements `I2DRenderPassFactory` for native GLES/Conch platforms, generating runtime 2D data handles (`RTRenderStruct2D`, `RTSubStructRenderDataHandle`) [src/layaAir/laya/RenderDriver/OpenGLESDriver/2DRenderPass/GLESRender2DProcess.ts:22-85]().

Sources: `[src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESEngine.ts:36-125]`, `[src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESTextureContext.ts:15-130]`, `[src/layaAir/laya/RenderDriver/OpenGLESDriver/2DRenderPass/GLESRender2DProcess.ts:22-85]()`

---

# Page: Native Runtime Driver

# Native Runtime Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CPUPARTICLE_BASELINE.md
- src/layaAir/laya/RenderDriver/DriverCommon/RenderQuickSort.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/2DRenderPass/LayaXPrimitiveRenderElement2D.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/2DRenderPass/LayaXRenderElement2D.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXRenderEngine.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXBaseRenderNode.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXBounds.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXDefineDatas.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/2DRenderPass/GLESPrimitiveRenderElement2D.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/2DRenderPass/GLESRenderContext2D.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/2DRenderPass/GLESRenderElement2D.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/3DRenderPass/GLESRenderElement3D.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESGeometryUpdateBatch.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESRenderDeviceFactory.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESRenderGeometryElement.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESShaderData.ts
- src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESVertexBuffer.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRender2DPass.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/3D/I3DRenderModuleData.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRender2DPass.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/NativeBounds.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTBaseRenderNode.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/RTDefineDatas.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/RTShaderDefine.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/3D/WebBaseRenderNode.ts
- src/layaAir/laya/components/ComponentDriver.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRenderPipeline/SubStructRender.ts
- tests/component-driver-dispatch.cjs
- tests/geometry-index-format.mjs
- tests/geometry-update-batch.mjs
- tests/layax-preparation-state.mjs
- tests/render-element-batch.mjs

</details>



## Purpose and Scope

The Native Runtime Driver provides the high-performance rendering backend for the LayaAir engine when executing within native runtime environments (Conch). It implements the rendering abstraction layer to bridge TypeScript engine logic with the native C++ runtime. This integration relies on a specialized data layer (`RuntimeModuleData`), shared memory buffers, and OpenGLES-backed render passes to minimize cross-language FFI (Foreign Function Interface) overhead.

Sources:
- [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTBaseRenderNode.ts:1-51]()
- [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRender2DPass.ts:11-25]()

---

## Native Driver Architecture and Data Layer

The native architecture utilizes a Design/Driver separation pattern where TypeScript classes act as thin data proxies mirroring state directly into C++ native objects via shared memory slots.

### Code Entity Mapping
The following diagram connects architectural engine concepts to their exact TypeScript class definitions and underlying native C++ handles:

**Diagram: Native Driver Code Entity Mapping**
```mermaid
graph TD
    subgraph "Engine Core Space"
        S3D["Sprite3D"]
        M3D["Material"]
        S2D["Sprite"]
    end

    subgraph "TypeScript Driver Space"
        RBMN["RTBaseRenderNode"]
        RTSD["GLESShaderData"]
        RS2D["RTRenderStruct2D"]
        RP2D["RTRender2DPass"]
        RTR_T["RTTransform3D"]
    end

    subgraph "Native C++ Runtime Space"
        CONCH_BASE["conchRTBaseRenderNode"]
        CONCH_SD["conchGLESShaderData"]
        CONCH_RS2D["conchRTRenderStruct2D"]
        CONCH_RP2D["conchRTRender2DPass"]
        CONCH_TRANS["conchRTTransform3D"]
    end

    S3D -- "implements IBaseRenderNode" --> RBMN
    M3D -- "binds shader parameters" --> RTSD
    S2D -- "renders via struct" --> RS2D
    
    RBMN -- "delegates to" --> CONCH_BASE
    RTSD -- "delegates to" --> CONCH_SD
    RS2D -- "delegates to" --> CONCH_RS2D
    RP2D -- "delegates to" --> CONCH_RP2D
    RTR_T -- "delegates to" --> CONCH_TRANS
```

Sources:
- [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTBaseRenderNode.ts:53-70]()
- [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRender2DPass.ts:11-20]()
- [src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESShaderData.ts:18-40]()

---

## Shared Memory Management

To eliminate high-frequency JS-to-Native transition overhead, the native driver allocates contiguous memory blocks (`ArrayBuffer`) that are shared directly with the C++ runtime.

### Typed Array Slot Binding
Properties such as sort distances, visibility flags, and transformation matrices are mapped directly to typed array views (`Int32Array`, `Float32Array`, `Uint32Array`) over a shared buffer. For example, `RTBaseRenderNode` defines a strict slot enumeration corresponding exactly to the C++ struct layout:

```typescript
const enum RTBaseRenderNodeSlot {
    distanceForSort = 0,
    sortingFudge = 1,
    castShadow = 2,
    receiveShadow = 3,
    enable = 4,
    renderbitFlag = 5,
    visibalRangeBit = 6,
    visibalMin = 7,
    visibalMax = 8,
    layer = 9,
    renderNodeType = 10,
    staticMask = 11,
    lightmapIndex = 12,
    reflectionMode = 13,
    lightProbUpdateMark = 14,
    irradianceMode = 15,
    perCameraUpdate = 16,
    boundsChange = 17,
    Count = 32,
}
```

Sources:
- [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTBaseRenderNode.ts:17-51]()

---

## 2D Rendering Module (RT2D)

The Native 2D pipeline orchestrates rendering through `RTRender2DPass` and display objects through `RTRenderStruct2D`.

### RTRender2DPass
`RTRender2DPass` manages offscreen render targets, post-processing injection, and clear color states without crossing the native boundary per property write:

- **Pass Properties**: Uses a 14-element 32-bit buffer (`_propsBuf`) for enable states, support flags, repaint triggers, and clear colors [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRender2DPass.ts:14-18]().
- **Post-Processing**: `updatePostProcess()` synchronizes `CommandBuffer2D` render commands and shader data directly with `conchRTRender2DPass` [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRender2DPass.ts:166-187]().

Sources:
- [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRender2DPass.ts:11-55]()

---

## 3D Rendering Module and Render Processes

The 3D runtime driver centers around `RTBaseRenderNode`, `RTTransform3D`, and geometry/element synchronization classes.

### RTBaseRenderNode and RTTransform3D
`RTBaseRenderNode` implements `IBaseRenderNode`, mapping properties such as sorting distance, shadows, layers, and bounding states to native memory slots [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTBaseRenderNode.ts:53-150]().
`RTTransform3D` wraps `conchRTTransform3D` to handle spatial hierarchy updates natively.

### NativeBounds
Bounding box recalculation is deferred and triggered via native bounds callbacks (`_nativeObj._calculateBoundingBox()`), ensuring AABB updates happen inside the C++ render loop when `boundsChange` is set [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTBaseRenderNode.ts:110-120]().

Sources:
- [src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/3D/RTBaseRenderNode.ts:53-140]()
- [src/layaAir/laya/RenderDriver/Design/3D/I3DRenderModuleData.ts:41-70]()

---

## OpenGLES Integration and Shader Data

Low-level GPU communication is handled by the OpenGLES driver backend (`GLESShaderData`, `GLESRenderElement3D`, and `GLESRenderContext2D`).

### GLESShaderData
`GLESShaderData` extends `ShaderData` and creates a native `conchGLESShaderData` instance linked to a shared matrix scratch buffer (`_matScratchBuf`) for fast uniform updates [src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESShaderData.ts:18-38]().

### GLESRenderElement3D
`GLESRenderElement3D` manages 3D geometry elements, sub-shaders, and material properties, binding a property buffer (`GLESRenderElement3DSlot`) for render states like `isRender`, `canDynamicBatch`, and `materialRenderQueue` [src/layaAir/laya/RenderDriver/OpenGLESDriver/3DRenderPass/GLESRenderElement3D.ts:19-37]() [src/layaAir/laya/RenderDriver/OpenGLESDriver/3DRenderPass/GLESRenderElement3D.ts:129-137]().

Sources:
- [src/layaAir/laya/RenderDriver/OpenGLESDriver/RenderDevice/GLESShaderData.ts:18-44]()
- [src/layaAir/laya/RenderDriver/OpenGLESDriver/3DRenderPass/GLESRenderElement3D.ts:19-37]()
- [src/layaAir/laya/RenderDriver/OpenGLESDriver/2DRenderPass/GLESRenderContext2D.ts:21-42]()

---

# Page: LayaX Driver and Vulkan Shader Generation

# LayaX Driver and Vulkan Shader Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/RenderDriver/LayaXDriver/2DRenderPass/LayaX2DRenderCMD.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/2DRenderPass/LayaXRenderContext2D.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaX3DRenderPassFactory.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXBaseSpotRP.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXBlitRenderFeature.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXDirCascadeShadowRP.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXForwardAddClusterRP.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRender3DProcess.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRenderContext3D.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRenderElement3D.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXBindGroupHelper.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXCommandUniformMap.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXRenderCMD.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderData.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderInstance.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/ShaderGenerate/LayaX_GLSLForVulkanGenerator.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXCameraNodeData.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXDirectLight.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXShaderPass.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXSpotLight.ts
- src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXSubShader.ts
- src/layaAir/laya/bridge/render/IBridge3DRenderProcess.ts
- src/layaAir/laya/bridge/render/LayaXBridge3DContext.ts
- src/layaAir/laya/bridge/render/LayaXBridge3DRenderElement.ts
- src/layaAir/laya/bridge/render/LayaXBridge3DRenderProcess.ts

</details>



The LayaX driver backend serves as the high-performance modern rendering layer in LayaAir, bridging TypeScript-managed scene and material descriptors with C++ (Conch runtime) low-level graphics APIs targeting Vulkan and modern graphics backends. This page documents the architecture of `LayaXRenderEngine`, the Vulkan GLSL translation pipeline, shader parameter management, and the 2D/3D render passes.

---

## 1. Engine Initialization and Device Architecture

The LayaX driver initializes through `LayaXRenderEngine`, which configures native device bindings, shader compilers, and module data factories. Unlike WebGL or traditional paths, LayaX heavily utilizes shared memory buffers (e.g., `ArrayBuffer` views for camera data and context configurations) to minimize cross-language FFI (Foreign Function Interface) overhead.

*   `LayaXRenderEngine` initializes the native rendering context and compiles shader definitions via integrated `glslang` and `naga` wrappers [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/ShaderGenerate/LayaX_GLSLForVulkanGenerator.ts:67-131]().
*   Module data factories instantiate lightweight native counterparts (`_nativeObj`) for shader passes, render elements, and scene managers.

Sources: 
- `src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/ShaderGenerate/LayaX_GLSLForVulkanGenerator.ts` [67-131]()

---

## 2. Vulkan Shader Generation and Compilation Pipeline

The shader generation subsystem transforms LayaAir's GLES3-oriented shader nodes into Vulkan-compatible GLSL, compiles them to SPIR-V, and subsequently translates them to WGSL or native Vulkan bytecode.

### Shader Pass and Variant Compilation
When a shader pass requests compilation, `LayaXShaderPass` registers a synchronous native-to-TS compile callback (`_compileCallbackBound`) [src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXShaderPass.ts:38-50](). When a variant cache miss occurs on the C++ side, it supplies define names, attribute locations, and set-to-map mappings.

```mermaid
graph TD
    A["ShaderResolutionService"] -->|Missing Variant| B["LayaXShaderPass._onCompileCallback"]
    B -->|Provides Sets & Defines| C["LayaXShaderInstance._create"]
    C -->|Invokes| D["LayaX_GLSLForVulkanGenerator.layax_process"]
    D -->|Generates Vulkan GLSL| E["conchGlslangCompiler"]
    E -->|Produces SPIR-V| F["conchNagaCompiler / Native Backend"]
    F -->|Registers ProgramHandle| G["C++ Pipeline Cache"]

    subgraph Code_Entities
        C["LayaXShaderInstance.ts"]
        D["LayaX_GLSLForVulkanGenerator.ts"]
        B["LayaXShaderPass.ts"]
    end
```
Sources:
- `src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXShaderPass.ts` [20-50]()
- `src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderInstance.ts` [55-148]()

### GLSL Translation (`LayaX_GLSLForVulkanGenerator`)
`LayaX_GLSLForVulkanGenerator.layax_process` takes define lists, attribute maps, and uniform layouts to preprocess vertex and fragment shaders [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/ShaderGenerate/LayaX_GLSLForVulkanGenerator.ts:49-65](). It handles:
*   Injecting Vulkan layout qualifiers (`layout(std140, column_major) uniform`).
*   Mapping GLES3 texture samplers and precision qualifiers.
*   Managing Multi-RenderTarget (MRT) output declarations via `ShaderMRT` [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/ShaderGenerate/LayaX_GLSLForVulkanGenerator.ts:97-100]().
*   Extracting and remapping varyings between vertex and fragment stages [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/ShaderGenerate/LayaX_GLSLForVulkanGenerator.ts:161-165]().

Sources:
- `src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/ShaderGenerate/LayaX_GLSLForVulkanGenerator.ts` [49-184]()

---

## 3. Shader Data and Uniform Management

Uniforms and material properties are managed through `LayaXShaderData` and `LayaXCommandUniformMap`, bridging high-level parameter updates to native memory buffers.

*   **`LayaXShaderData`**: Wraps a native `conchLayaXShaderData` instance [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderData.ts:43-52](). It manages define flags (`LayaXDefineDatas`), texture reference counts [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderData.ts:70-78](), and render state listener notifications (`IRenderStateListener`) [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderData.ts:18-32]().
*   **Matrix Scratch Buffers**: To avoid excessive FFI calls during matrix uniform updates, `LayaXShaderData` allocates a shared `ArrayBuffer` (`_matScratchBuf`) across instances, enabling index-only fast-path synchronization with the native engine [src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderData.ts:34-49]().

```mermaid
graph LR
    subgraph TypeScript_Space
        SD["LayaXShaderData"]
        FB["Float32Array _matScratch"]
    end
    subgraph Native_Conch_Space
        NSD["conchLayaXShaderData"]
        AB["Shared ArrayBuffer"]
    end
    SD -->|bindMatrixScratch| AB
    FB -->|Writes Elements| AB
    AB -->|Direct Memory Read| NSD
```
Sources:
- `src/layaAir/laya/RenderDriver/LayaXDriver/RenderDevice/LayaXShaderData.ts` [23-85]()

---

## 4. 3D Render Processes and Passes

The 3D rendering pipeline in LayaX is orchestrated by `LayaXRender3DProcess` and `LayaXForwardAddClusterRP`, utilizing declarative property binding over shared buffers.

*   **`LayaXRender3DProcess`**: Sets up frame-level parameters, including clear flags, viewports, scissor rectangles, and depth/shadow textures [src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRender3DProcess.ts:58-126](). It delegates rendering execution to the native `conchLayaXRT3DRenderProcess`.
*   **`LayaXForwardAddClusterRP`**: Manages clustered forward rendering configurations. It utilizes a structured `ArrayBuffer` (`MSlot` enum layout) to sync opaque/transparent render flags, clear colors, viewport dimensions, and camera positions directly to C++ without per-field FFI overhead [src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXForwardAddClusterRP.ts:19-56]().
*   **Camera Data**: `LayaXCameraNodeData` binds a TS-owned float buffer for projection and view-projection matrices, which C++ culling systems read directly [src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXCameraNodeData.ts:28-43]().

Sources:
- `src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXRender3DProcess.ts` [27-141]()
- `src/layaAir/laya/RenderDriver/LayaXDriver/3DRenderPass/LayaXForwardAddClusterRP.ts` [19-78]()
- `src/layaAir/laya/RenderDriver/LayaXDriver/RenderModuleData/LayaXCameraNodeData.ts` [28-99]()

---

## 5. 2D Rendering and Context Management

The 2D render pipeline adapts LayaAir's 2D command structures to the LayaX native driver via `LayaXRenderContext2D` and `LayaX2DRenderCMD`.

*   **`LayaXRenderContext2D`**: Manages offscreen views, render targets, and global shader configurations [src/layaAir/laya/RenderDriver/LayaXDriver/2DRenderPass/LayaXRenderContext2D.ts:14-37](). It exposes an invert-Y and offscreen view state block via a shared `ArrayBuffer` (`_ctx2dBuf`) [src/layaAir/laya/RenderDriver/LayaXDriver/2DRenderPass/LayaXRenderContext2D.ts:22-32]().
*   **`LayaX2DRenderCMD`**: Implements command wrappers (`LayaXSetRendertarget2DCMD`, `LayaXDraw2DElementCMD`, `LayaXBlit2DQuadCMD`) that map command buffers to native execution structures (`conchLayaXSetRendertarget2DCMD`, etc.) [src/layaAir/laya/RenderDriver/LayaXDriver/2DRenderPass/LayaX2DRenderCMD.ts:17-108]().

Sources:
- `src/layaAir/laya/RenderDriver/LayaXDriver/2DRenderPass/LayaXRenderContext2D.ts` [14-90]()
- `src/layaAir/laya/RenderDriver/LayaXDriver/2DRenderPass/LayaX2DRenderCMD.ts` [17-141]()

---

## 6. The 3D-in-2D Bridge (`LayaXBridge3DRenderProcess`)

To embed 3D scenes within 2D display lists under the LayaX backend, `LayaXBridge3DRenderProcess` coordinates 3D camera contexts, shadow passes (`LayaXDirCascadeShadowRP`, `LayaXBaseSpotRP`), and bridge render elements [src/layaAir/laya/bridge/render/LayaXBridge3DRenderProcess.ts:32-73]().

*   `fowardRender()` synchronizes projection matrices, updates lighting clusters, prepares the `LayaXBridge3DContext`, and dispatches shadow and main forward rendering passes to the native engine [src/layaAir/laya/bridge/render/LayaXBridge3DRenderProcess.ts:88-135]().
*   Shadow generation state is controlled via a shared integer buffer (`_shadowBuf`), preventing redundant FFI calls during shadow culling checks [src/layaAir/laya/bridge/render/LayaXBridge3DRenderProcess.ts:36-39]().

Sources:
- `src/layaAir/laya/bridge/render/LayaXBridge3DRenderProcess.ts` [32-166]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/Config.ts
- src/layaAir/Config3D.ts
- src/layaAir/ILaya.ts
- src/layaAir/Laya.ts
- src/layaAir/Laya3D.ts
- src/layaAir/UIConfig.ts
- src/layaAir/laya/ModuleDef.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRender2DDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/Web2DGraphic2DBuffer.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/Web2DGraphic2DBufferDataView.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsBatch.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLUniformBufferDescriptor.ts
- src/layaAir/laya/d3/ModuleDef.ts
- src/layaAir/laya/d3/core/BaseCamera.ts
- src/layaAir/laya/d3/core/Camera.ts
- src/layaAir/laya/d3/core/MeshRenderer.ts
- src/layaAir/laya/d3/core/MeshSprite3D.ts
- src/layaAir/laya/d3/core/RenderableSprite3D.ts
- src/layaAir/laya/d3/core/SimpleSkinnedMeshRenderer.ts
- src/layaAir/laya/d3/core/SimpleSkinnedMeshSprite3D.ts
- src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts
- src/layaAir/laya/d3/core/SkinnedMeshSprite3D.ts
- src/layaAir/laya/d3/core/Sprite3D.ts
- src/layaAir/laya/d3/core/material/PBRStandardMaterial.ts
- src/layaAir/laya/d3/core/render/BaseRender.ts
- src/layaAir/laya/d3/core/scene/Scene3D.ts
- src/layaAir/laya/d3/graphics/renderPath/Cluster.ts
- src/layaAir/laya/d3/loaders/CubemapLoader.ts
- src/layaAir/laya/d3/shader/ShaderInit3D.ts
- src/layaAir/laya/display/Graphics.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRunner.ts
- src/layaAir/laya/display/Sprite.ts
- src/layaAir/laya/display/Stage.ts
- src/layaAir/laya/loaders/ScriptableObjectLoader.ts
- src/layaAir/laya/loaders/TextureLoader.ts
- src/layaAir/laya/net/Loader.ts
- src/layaAir/laya/net/URL.ts
- src/layaAir/laya/renders/Render.ts
- src/layaAir/laya/resource/AssetDb.ts
- src/layaAir/laya/resource/BaseTexture.ts
- src/layaAir/laya/resource/Resource.ts
- src/layaAir/laya/resource/ScriptableObject.ts
- src/layaAir/laya/resource/Texture.ts
- src/layaAir/laya/resource/Texture2D.ts
- src/layaAir/laya/ui/ModuleDef.ts
- src/layaAir/laya/ui2/UIPackage.ts
- src/layaAir/laya/utils/WasmAdapter.ts
- src/layaAir/laya/webgl/submit/SubmitBase.ts
- src/layaAir/platforms/alipay/index.ts

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the LayaAir engine. It serves as a technical reference for onboarding engineers to understand the relationship between abstract engine concepts and their concrete implementation in the code.

## 1. Core Engine Concepts

### Stage & Sprite
The **Stage** is the root of the 2D display list. A **Sprite** is the fundamental display node, capable of rendering graphics, handling children, and processing transformations.
*   **Stage**: The singleton entry point for the display hierarchy [src/layaAir/laya/display/Stage.ts:36-55]().
*   **Sprite**: Base class for all 2D objects, managing transformations and graphics command streams [src/layaAir/laya/display/Sprite.ts:53-58]().

### Laya & Laya3D
Global entry points for engine initialization and access to core managers like `timer`, `loader`, and `stage`.
*   **Laya**: Static class providing access to `stage`, `timer`, and `loader` [src/layaAir/Laya.ts:39-47]().
*   **Laya3D**: Specialized initializer for 3D systems, including physics and shader initialization [src/layaAir/Laya3D.ts:44-48]().

Sources: [src/layaAir/laya/display/Stage.ts:36-55](), [src/layaAir/laya/display/Sprite.ts:53-58](), [src/layaAir/Laya.ts:39-47](), [src/layaAir/Laya3D.ts:44-48]().

---

## 2. Rendering & Graphics

### Graphics & Commands
2D rendering in LayaAir is command-based. Instead of immediate draw calls, a `Graphics` object stores a stream of drawing commands.
*   **Graphics**: Stores a collection of drawing instructions and vector graphics commands [src/layaAir/laya/display/Graphics.ts:53-59]().
*   **Cmds**: Individual instructions like `DrawImageCmd`, `DrawLineCmd`, or `FillTextCmd` executed during rendering [src/layaAir/laya/display/Graphics.ts:4-26]().

### RenderPass & RenderStruct
The abstraction layer between the scene graph and the low-level render driver.
*   **WebRenderStruct2D**: The driver-level data structure representing a 2D node's render state, including alpha, blend modes, and clipping.
*   **WebRender2DPass**: Orchestrates the culling and sorting of `WebRenderStruct2D` objects into a specific render target [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-118]().

### ShaderData & Defines
A container for uniform values and macro definitions passed to shaders.
*   **ShaderData**: Manages uniform data for the render device [src/layaAir/laya/display/Sprite.ts:27-29]().
*   **ShaderDefine**: Represents a boolean macro used for shader permutation. In 3D, these are managed via `Shader3D.getDefineByName` [src/layaAir/laya/d3/core/scene/Scene3D.ts:168-175]().

### Diagram: 2D Rendering Data Flow
The following diagram bridges the high-level `Sprite` to the low-level `WebRender2DPass`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Node[""2D Display Node""]
        DrawCmd[""Drawing Command""]
        Layer[""Render Layer""]
    end

    subgraph "CodeEntitySpace"
        Sprite[""Sprite (src/layaAir/laya/display/Sprite.ts)""]
        Graphics[""Graphics (src/layaAir/laya/display/Graphics.ts)""]
        Cmd[""IGraphicsCmd (src/layaAir/laya/display/IGraphics.ts)""]
        Struct[""WebRenderStruct2D (src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts)""]
        Pass[""WebRender2DPass (src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts)""]
    end

    Sprite -->|"_graphics"| Graphics
    Graphics -->|"_cmds"| Cmd
    Sprite -->|"_struct"| Struct
    Pass -->|"cullAndSort()"| Struct
    Struct -->|"renderUpdate()"| Pass
```
Sources: [src/layaAir/laya/display/Sprite.ts:187-194](), [src/layaAir/laya/display/Graphics.ts:53-59](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-210]().

---

## 3. 3D Rendering Subsystem

### Scene3D & Camera
*   **Scene3D**: The container for 3D entities. It manages global lighting, fog, and the 3D physics world [src/layaAir/laya/d3/core/scene/Scene3D.ts:64-68]().
*   **Camera**: Defines the view frustum, projection matrix, and render target [src/layaAir/laya/d3/core/Camera.ts:135-135]().

### BaseRender & MeshRenderer
The bridge between 3D components and the rendering pipeline.
*   **BaseRender**: Abstract base class for all 3D renderers [src/layaAir/laya/d3/core/render/BaseRender.ts:68-72]().
*   **MeshRenderer**: Specific implementation for rendering static meshes [src/layaAir/laya/d3/core/MeshRenderer.ts:26-30](). It also handles morph target animation by updating `morphTargetValues` [src/layaAir/laya/d3/core/MeshRenderer.ts:135-141]().

### ShadowCasterPass
Handles the generation of shadow maps for directional and spot lights.
*   **ShadowCasterPass**: Implements shadow rendering pipelines, managing shadow bias and light matrices [src/layaAir/laya/d3/shadowMap/ShadowCasterPass.ts:24-24]().

### Diagram: 3D Scene Initialization to Rendering
This diagram shows the relationship between initialization and scene execution.

```mermaid
graph LR
    subgraph "Initialization"
        L3D[""Laya3D.__init__() (src/layaAir/Laya3D.ts)""]
        SInit[""ShaderInit3D.__init__() (src/layaAir/laya/d3/shader/ShaderInit3D.ts)""]
    end

    subgraph "SceneHierarchy"
        S3D[""Scene3D (src/layaAir/laya/d3/core/scene/Scene3D.ts)""]
        Cam[""Camera (src/layaAir/laya/d3/core/Camera.ts)""]
        Render[""BaseRender (src/layaAir/laya/d3/core/render/BaseRender.ts)""]
        MeshRender[""MeshRenderer (src/layaAir/laya/d3/core/MeshRenderer.ts)""]
    end

    subgraph "RenderingProcess"
        Pass[""ShadowCasterPass (src/layaAir/laya/d3/shadowMap/ShadowCasterPass.ts)""]
        Ctx[""RenderContext3D (src/layaAir/laya/d3/core/render/RenderContext3D.ts)""]
    end

    L3D --> SInit
    S3D -->|"_shadowCasterPass"| Pass
    Cam -->|"drawRenderTextureByScene()"| S3D
    S3D -->|"_prepareSceneToRender()"| Ctx
    MeshRender -->|"_applyMorphdata()"| MeshRender
```
Sources: [src/layaAir/Laya3D.ts:93-153](), [src/layaAir/laya/d3/core/scene/Scene3D.ts:64-72](), [src/layaAir/laya/d3/core/Camera.ts:178-208](), [src/layaAir/laya/d3/shader/ShaderInit3D.ts:22-22](), [src/layaAir/laya/d3/core/MeshRenderer.ts:135-185]().

---

## 4. Resource Management

### Loader & AssetDb
*   **Loader**: The primary interface for loading assets (Images, JSON, 3D Prefabs). It supports prioritization and caching [src/layaAir/laya/net/Loader.ts:143-143]().
*   **AssetDb**: Manages mapping between UUIDs and URLs, facilitating resource discovery [src/layaAir/laya/net/Loader.ts:18-18]().
*   **IResourceLoader**: Interface for implementing custom loaders for specific file types [src/layaAir/laya/net/Loader.ts:37-40]().

### Textures
*   **Texture2D**: Standard 2D texture resource used in materials and sprites [src/layaAir/laya/loaders/TextureLoader.ts:24-34]().
*   **RenderTexture**: A texture that can be used as a render target for off-screen rendering [src/layaAir/laya/loaders/TextureLoader.ts:14-14]().

Sources: [src/layaAir/laya/net/Loader.ts:18-143](), [src/layaAir/laya/loaders/TextureLoader.ts:14-24]().

---

## Technical Glossary Table

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **Batching** | `BatchManager` [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/BatchManager.ts]() | Merging multiple draw calls into one to improve performance by reducing GPU state changes. |
| **Fog Mode** | `FogMode` [src/layaAir/laya/d3/core/scene/Scene3D.ts:58-62]() | Defines the mathematical model for fog (Linear, EXP, EXP2). |
| **Hierarchy** | `Node` [src/layaAir/laya/display/Node.ts]() | The tree structure of parent-child relationships in the scene graph. |
| **Uniform Map** | `CommandUniformMap` [src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/CommandUniformMap.ts]() | Mapping between engine properties and GPU shader uniforms. |
| **Sky Renderer** | `SkyRenderer` [src/layaAir/laya/d3/resource/models/SkyRenderer.ts]() | Manages the rendering of skyboxes, domes, and environmental lighting contributions. |
| **Z-Order** | `_zOrder` [src/layaAir/laya/display/Sprite.ts:174-174]() | Determines 2D rendering order (higher values are displayed in front). |
| **Clear Flags** | `CameraClearFlags` [src/layaAir/laya/d3/core/Camera.ts:67-93]() | Instructions on how to clear the viewport (Color, Sky, Depth) before rendering. |
| **Morph Target** | `morphTargetValues` [src/layaAir/laya/d3/core/MeshRenderer.ts:135-141]() | A technique for animating meshes by blending between different vertex positions, often used for facial animation or shape keys. |

Sources: 
* [src/layaAir/laya/display/Sprite.ts:53-195]()
* [src/layaAir/laya/d3/core/scene/Scene3D.ts:58-161]()
* [src/layaAir/laya/d3/core/Camera.ts:67-155]()
* [src/layaAir/Laya.ts:39-125]()
* [src/layaAir/laya/net/Loader.ts:18-143]()
* [src/layaAir/laya/display/Graphics.ts:53-113]()
* [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-166]()