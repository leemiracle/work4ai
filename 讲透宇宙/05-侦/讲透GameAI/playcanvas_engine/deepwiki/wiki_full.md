# Page: Overview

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

# Page: Build and Development

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- build.mjs
- package-lock.json
- package.json
- rollup.config.mjs
- src/core/debug.js
- src/platform/graphics/debug-graphics.js
- utils/plugins/rollup-spaces-to-tabs.mjs
- utils/rollup-build-target.mjs
- utils/rollup-get-banner.mjs
- utils/rollup-swc-options.mjs

</details>



This document explains the PlayCanvas Engine build system, development workflow, and local environment setup. The engine uses Rollup for bundling, with multiple build configurations targeting different use cases and module formats.

For information about the Examples Browser system, see [Examples Browser](#1.2). For general engine architecture, see [Core Architecture](#2).

## Prerequisites

The build system requires:

- **Node.js 18+** (specified in [.nvmrc:1]() and [package.json:147-149]())
- **npm** (package manager)

Install Node.js from [nodejs.org](https://nodejs.org) or use nvm with the `.nvmrc` file.

**Sources:** [.nvmrc:1](), [package.json:147-149](), [README.md:99-103]()

## Initial Setup

Clone the repository and install dependencies:

```bash
npm install
```

This installs all development dependencies declared in [package.json:84-112](), including:

- `rollup` - Module bundler
- `@rollup/plugin-swc` - JavaScript/TypeScript transpilation
- `rollup-plugin-jscc` - Conditional compilation
- `rollup-plugin-dts` - TypeScript definitions bundling
- `typescript` - Type checking and definitions generation

**Sources:** [package.json:84-112](), [README.md:99-105]()

## Build System Architecture

The build system uses Rollup with custom plugins to generate multiple build variants from a single source tree. The build pipeline is orchestrated by a CLI wrapper that routes configuration to Rollup.

### Build Pipeline Overview

```mermaid
graph TB
    buildMjs["build.mjs<br/>execSync('rollup -c ...')"]
    rollupConfig["rollup.config.mjs<br/>BUILD_TYPES × MODULE_FORMAT × BUNDLE_STATES"]
    buildJSOptions["buildJSOptions()<br/>utils/rollup-build-target.mjs"]
    
    subgraph "Plugin Chain (utils/rollup-build-target.mjs:255-264)"
        resolve["resolve()<br/>@rollup/plugin-node-resolve"]
        jscc["jscc(getJSCCOptions())<br/>rollup-plugin-jscc"]
        dynamicLegacy["dynamicImportLegacyBrowserSupport()<br/>Custom Plugin"]
        shaderChunks["shaderChunks()<br/>Custom Plugin"]
        engineLayer["engineLayerImportValidation()<br/>Custom Plugin"]
        strip["strip({functions: STRIP_FUNCTIONS})<br/>@rollup/plugin-strip"]
        swc["swcPlugin({swc: swcOptions()})<br/>@rollup/plugin-swc"]
        dynamicSuppress["dynamicImportBundlerSuppress()<br/>Custom Plugin"]
        spacesToTabs["spacesToTabs()<br/>Custom Plugin"]
    end
    
    subgraph "Conditional Inputs (jscc plugin)"
        debug["_DEBUG=1, _PROFILER=1"]
        release["No flags"]
        profiler["_PROFILER=1"]
    end
    
    subgraph "Output Files (build/ directory)"
        debugUmd["playcanvas.dbg.js"]
        debugEsm["playcanvas.dbg.mjs"]
        releaseUmd["playcanvas.js"]
        releaseEsm["playcanvas.mjs"]
        profilerUmd["playcanvas.prf.js"]
        profilerEsm["playcanvas.prf.mjs"]
        minUmd["playcanvas.min.js"]
        minEsm["playcanvas.min.mjs"]
        types["playcanvas.d.ts"]
    end
    
    buildMjs --> rollupConfig
    rollupConfig --> buildJSOptions
    buildJSOptions --> resolve
    resolve --> jscc
    jscc --> dynamicLegacy
    dynamicLegacy --> shaderChunks
    shaderChunks --> engineLayer
    engineLayer --> strip
    strip --> swc
    swc --> dynamicSuppress
    dynamicSuppress --> spacesToTabs
    
    debug --> jscc
    release --> jscc
    profiler --> jscc
    
    spacesToTabs --> debugUmd
    spacesToTabs --> debugEsm
    spacesToTabs --> releaseUmd
    spacesToTabs --> releaseEsm
    spacesToTabs --> profilerUmd
    spacesToTabs --> profilerEsm
    spacesToTabs --> minUmd
    spacesToTabs --> minEsm
    spacesToTabs --> types
```

**Sources:** [build.mjs:40-42](), [rollup.config.mjs:13-15](), [rollup.config.mjs:47-68](), [utils/rollup-build-target.mjs:255-264](), [utils/rollup-build-target.mjs:35-62]()

### Build System Components

| Component | File | Purpose |
|-----------|------|---------|
| CLI Wrapper | `build.mjs` | Parses command-line arguments and invokes Rollup |
| Configuration | `rollup.config.mjs` | Defines build targets and coordinates build matrix |
| Target Generator | `utils/rollup-build-target.mjs` | Generates Rollup options for each build variant |
| SWC Options | `utils/rollup-swc-options.mjs` | Configures transpilation and minification |
| Banner Generator | `utils/rollup-get-banner.mjs` | Creates version/license banner |

**Sources:** [build.mjs:1-46](), [rollup.config.mjs:1-80](), [utils/rollup-build-target.mjs:1-314](), [utils/rollup-swc-options.mjs:1-35](), [utils/rollup-get-banner.mjs:1-21]()

## Build Configurations

The engine supports multiple build configurations organized as a three-dimensional matrix:

### Build Matrix

```mermaid
graph TB
    subgraph "Build Types"
        DEBUG["debug<br/>Full debugging support"]
        RELEASE["release<br/>Optimized for production"]
        PROFILER["profiler<br/>Performance profiling"]
        MIN["min<br/>Minified production"]
    end
    
    subgraph "Module Formats"
        ESM["esm<br/>ES6 Modules"]
        UMD["umd<br/>Universal Module"]
    end
    
    subgraph "Bundle States"
        UNBUNDLED["unbundled<br/>Separate module files"]
        BUNDLED["bundled<br/>Single file"]
    end
    
    DEBUG --> ESM
    DEBUG --> UMD
    RELEASE --> ESM
    RELEASE --> UMD
    PROFILER --> ESM
    PROFILER --> UMD
    MIN --> ESM
    MIN --> UMD
    
    ESM --> UNBUNDLED
    ESM --> BUNDLED
    UMD --> BUNDLED
```

**Sources:** [rollup.config.mjs:13-15](), [utils/rollup-build-target.mjs:75-80]()

### Build Types

Defined in [rollup.config.mjs:13]() as `BUILD_TYPES`:

| Build Type | Preprocessor Flags | Code Stripping | Minification | Output Prefix | Use Case |
|------------|-------------------|----------------|--------------|---------------|----------|
| `debug` | `_DEBUG=1`, `_PROFILER=1` | None | No | `playcanvas.dbg` | Development, debugging |
| `release` | None | Yes | No | `playcanvas` | Production, readable code |
| `profiler` | `_PROFILER=1` | Partial | No | `playcanvas.prf` | Performance analysis |
| `min` | None | Yes | Yes | `playcanvas.min` | Production, smallest size |

The conditional compilation uses JSCC (JavaScript Code Conditionals) to include/exclude code blocks. For example, [src/core/debug.js:1-213]() contains debug logging that gets stripped in non-debug builds.

**Sources:** [rollup.config.mjs:13](), [utils/rollup-build-target.mjs:68-80](), [utils/rollup-build-target.mjs:89-121]()

### Module Formats

Defined in [rollup.config.mjs:14]() as `MODULE_FORMAT`:

| Format | Target Environment | ES Version | Output Extension | Browser Compatibility |
|--------|-------------------|------------|------------------|----------------------|
| `esm` | Modern bundlers, browsers | ES2022 | `.mjs` | Modern browsers |
| `umd` | Legacy browsers, global namespace | ES5 | `.js` | IE11+ |

UMD builds expose the engine as `window.pc` and support legacy browsers via ES5 transpilation. ESM builds are optimized for tree-shaking and modern tooling.

**Sources:** [rollup.config.mjs:14](), [utils/rollup-swc-options.mjs:11-32](), [utils/rollup-build-target.mjs:184-191]()

### Bundle States

Defined in [rollup.config.mjs:15]() as `BUNDLE_STATES`:

| State | Description | Module Preservation | Benefits |
|-------|-------------|-------------------|----------|
| `unbundled` | Individual source files preserved | Yes | Faster incremental builds, better debugging |
| `bundled` | Single output file | No | Smaller downloads, production-ready |

Note: UMD format only supports bundled output. Min builds are always bundled.

**Sources:** [rollup.config.mjs:15](), [rollup.config.mjs:50-56](), [utils/rollup-build-target.mjs:187]()

## Build Commands

All build commands are defined in [package.json:116-146]() as npm scripts:

### Basic Build Commands

```bash
# Build all targets (default)
npm run build

# Build specific types
npm run build:debug      # Debug build only
npm run build:release    # Release build only
npm run build:profiler   # Profiler build only

# Build specific formats
npm run build:umd        # UMD format only
npm run build:esm        # ESM format only

# Build specific combinations
npm run build:esm:release       # ESM release build
npm run build:esm:debug         # ESM debug build
```

The `build` script invokes [build.mjs:40]() which wraps Rollup with environment variable parsing.

**Sources:** [package.json:116-146](), [build.mjs:1-46]()

### Build Command Syntax

The CLI supports flexible target specification via the `target` environment variable:

```bash
# Syntax: target:<moduleFormat>:<buildType>:<bundleState>
npm run build target:esm:release:bundled
npm run build target:umd:debug
npm run build target:release
```

Parsed by [build.mjs:22-38]() and matched in [rollup.config.mjs:32-41]().

**Sources:** [build.mjs:1-46](), [rollup.config.mjs:32-41]()

### Watch Mode

Watch mode automatically rebuilds when source files change:

```bash
# Watch all targets
npm run watch

# Watch specific targets
npm run watch:debug
npm run watch:release
npm run watch:esm
npm run watch:esm:release
```

Watch mode uses Rollup's built-in file watcher, enabled via the `-w` flag passed to Rollup.

**Sources:** [package.json:131-138]()

### TypeScript Definitions

Generate TypeScript definitions:

```bash
npm run build:types
```

This runs [utils/rollup-build-target.mjs:291-311]() which:
1. Compiles TypeScript via `runTsc` plugin
2. Bundles definitions via `rollup-plugin-dts`
3. Outputs to `build/playcanvas.d.ts`

The definitions are referenced in [package.json:29]() for npm package consumers.

**Sources:** [package.json:121](), [utils/rollup-build-target.mjs:291-311](), [package.json:29]()

## Build Outputs

All builds output to the `build/` directory, structured by build type:

### Output Directory Structure

```
build/
├── playcanvas.dbg.js           # Debug UMD
├── playcanvas.dbg.mjs          # Debug ESM bundled
├── playcanvas.dbg/             # Debug ESM unbundled
│   └── src/                    # Preserved source structure
│       └── index.js
├── playcanvas.js               # Release UMD
├── playcanvas.mjs              # Release ESM bundled
├── playcanvas/                 # Release ESM unbundled
│   └── src/
│       └── index.js
├── playcanvas.prf.js           # Profiler UMD
├── playcanvas.prf.mjs          # Profiler ESM bundled
├── playcanvas.prf/             # Profiler ESM unbundled
├── playcanvas.min.js           # Minified UMD
├── playcanvas.min.mjs          # Minified ESM
└── playcanvas.d.ts             # TypeScript definitions
```

**Sources:** [utils/rollup-build-target.mjs:189-261](), [package.json:27-49]()

### Package Entry Points

The npm package uses conditional exports ([package.json:30-62]()) to serve appropriate builds based on environment and import path:

**Main Export (`.`)**

```javascript
// Development environment (NODE_ENV=development)
import * as pc from 'playcanvas';
// ESM: → build/playcanvas.dbg/src/index.js
// CJS: → build/playcanvas.dbg.js

// Profiler environment (NODE_ENV=profiler)  
import * as pc from 'playcanvas';
// ESM: → build/playcanvas.prf/src/index.js
// CJS: → build/playcanvas.prf.js

// Production environment (NODE_ENV=production or default)
import * as pc from 'playcanvas';
// ESM: → build/playcanvas/src/index.js
// CJS: → build/playcanvas.js
```

**Explicit Exports**

```javascript
// Debug build
import * as pc from 'playcanvas/debug';
// ESM: → build/playcanvas.dbg/src/index.js
// CJS: → build/playcanvas.dbg.js

// Profiler build
import * as pc from 'playcanvas/profiler';
// ESM: → build/playcanvas.prf/src/index.js
// CJS: → build/playcanvas.prf.js
```

**Export Configuration in package.json:**

```json
{
  "exports": {
    ".": {
      "types": "./build/playcanvas.d.ts",
      "development": {
        "import": "./build/playcanvas.dbg/src/index.js",
        "require": "./build/playcanvas.dbg.js"
      },
      "profiler": {
        "import": "./build/playcanvas.prf/src/index.js",
        "require": "./build/playcanvas.prf.js"
      },
      "production": {
        "import": "./build/playcanvas/src/index.js",
        "require": "./build/playcanvas.js"
      },
      "default": {
        "import": "./build/playcanvas/src/index.js",
        "require": "./build/playcanvas.js"
      }
    }
  }
}
```

**Fallback fields:**
- `main` ([package.json:27]()): `build/playcanvas.js` - CJS entry for old tools
- `module` ([package.json:28]()): `build/playcanvas/src/index.js` - ESM entry for old bundlers
- `types` ([package.json:29]()): `build/playcanvas.d.ts` - TypeScript definitions

**Sources:** [package.json:27-62]()

## Development Workflow

### Incremental Development Build

```mermaid
graph LR
    EDIT["Edit Source Files"] --> WATCH["Watch Mode<br/>npm run watch:debug"]
    WATCH --> DETECT["Detect Changes"]
    DETECT --> BUILD["Incremental Build<br/>Unbundled ESM"]
    BUILD --> CACHE["Reuse HISTORY Cache"]
    CACHE --> OUTPUT["build/playcanvas.dbg/"]
    OUTPUT --> TEST["Test/Debug"]
    TEST --> EDIT
```

The build system uses a `HISTORY` cache ([utils/rollup-build-target.mjs:82]()) to reuse previous build outputs, significantly speeding up incremental builds:

1. Unbundled builds complete quickly (no bundling overhead)
2. Bundled builds reuse unbundled output from cache
3. Minified builds reuse release bundled output from cache

**Sources:** [utils/rollup-build-target.mjs:82](), [utils/rollup-build-target.mjs:195-218]()

### Source Maps

Enable source maps for debugging minified builds:

```bash
# Add -m flag for source maps
npm run build -- -m
npm run watch -- -m
```

The `-m` flag is passed directly to Rollup as `--sourcemap`.

**Sources:** [package.json:130]()

### Local Testing

Serve the build directory for browser testing:

```bash
npm run serve
```

This starts a local HTTP server on port 51000 with CORS enabled, serving the `build/` directory. Defined in [package.json:142]().

**Sources:** [package.json:142]()

## Advanced Build Features

### Code Stripping

Non-debug builds strip debugging code using the `@rollup/plugin-strip` plugin with a list of function names defined in `STRIP_FUNCTIONS` ([utils/rollup-build-target.mjs:35-62]()):

**Stripped function names:**

| Category | Functions | Source Location |
|----------|-----------|-----------------|
| Debug logging | `Debug.assert`, `Debug.assertDeprecated`, `Debug.assertDestroyed`, `Debug.call`, `Debug.deprecated`, `Debug.warn`, `Debug.warnOnce`, `Debug.error`, `Debug.errorOnce`, `Debug.log`, `Debug.logOnce`, `Debug.removed`, `Debug.trace` | [src/core/debug.js:7-170]() |
| Debug helpers | `DebugHelper.setName`, `DebugHelper.setLabel`, `DebugHelper.setDestroyed` | [src/core/debug.js:175-210]() |
| Graphics debugging | `DebugGraphics.toString`, `DebugGraphics.clearGpuMarkers`, `DebugGraphics.pushGpuMarker`, `DebugGraphics.popGpuMarker` | [src/platform/graphics/debug-graphics.js:9-59]() |
| WebGPU debugging | `WebgpuDebug.validate`, `WebgpuDebug.memory`, `WebgpuDebug.internal`, `WebgpuDebug.end`, `WebgpuDebug.endShader` | N/A (WebGPU debug module) |
| Cluster debugging | `WorldClustersDebug.render` | N/A (Lighting debug module) |

**Plugin invocation:**
```javascript
!isDebug ? strip({ functions: STRIP_FUNCTIONS }) : undefined
```
Applied conditionally in [utils/rollup-build-target.mjs:261]() - only for `release`, `profiler`, and `min` builds.

**Stripping mechanism:**
- Removes entire function call statements (e.g., `Debug.assert(condition, "message");` → removed)
- Does not remove function declarations, only call sites
- Operates on AST level via estree-walker

**Sources:** [utils/rollup-build-target.mjs:35-62](), [utils/rollup-build-target.mjs:261](), [src/core/debug.js:7-170](), [src/platform/graphics/debug-graphics.js:9-59]()

### Conditional Compilation

The JSCC (JavaScript Code Conditionals) plugin enables compile-time code inclusion/exclusion via preprocessor directives. Configuration is generated by `getJSCCOptions()` in [utils/rollup-build-target.mjs:84-113]():

```javascript
// In source code:
/*#if _DEBUG */
console.log('Debug output');
/*#endif */

/*#if _PROFILER */
this.profiler.measure();
/*#endif */

// Build-time variables:
const version = '/*#echo _CURRENT_SDK_VERSION */';
```

**JSCC Configuration per Build Type:**

| Build Type | `_DEBUG` | `_PROFILER` | `_CURRENT_SDK_VERSION` | `_CURRENT_SDK_REVISION` | `keepLines` | `asloader` |
|------------|----------|-------------|------------------------|-------------------------|-------------|------------|
| debug | 1 | 1 | ✓ | ✓ | true | false |
| release | - | - | ✓ | ✓ | - | false |
| profiler | - | 1 | ✓ | ✓ | - | false |
| min | - | - | ✓ | ✓ | - | false |

**Configuration details:**
- `values` - Object mapping preprocessor variables to values ([utils/rollup-build-target.mjs:87-109]())
- `keepLines` - Preserves original line numbers in debug builds ([utils/rollup-build-target.mjs:94]())
- `asloader` - Always false; directives processed at build time, not runtime ([utils/rollup-build-target.mjs:93]())

**Plugin invocation:**
```javascript
jscc(getJSCCOptions(isMin ? 'release' : buildType))
```
Applied in [utils/rollup-build-target.mjs:257]() for all builds.

**Sources:** [utils/rollup-build-target.mjs:84-113](), [utils/rollup-build-target.mjs:257]()

### Tree Visualization

Analyze bundle composition with visualizer plugins:

```bash
# Treemap (hierarchical view)
npm run build:treemap

# Network graph
npm run build:treenet  

# Sunburst diagram
npm run build:treesun

# Flame graph
npm run build:treeflame
```

These generate HTML visualizations showing module sizes and dependencies. Implemented in [utils/rollup-build-target.mjs:127-160]().

**Sources:** [package.json:126-129](), [utils/rollup-build-target.mjs:127-160]()

### SWC Transpilation

The build uses SWC (Speedy Web Compiler) for transpilation and minification. Configuration is generated by `swcOptions(isDebug, minify)` in [utils/rollup-swc-options.mjs:10-31]():

**SWC Configuration Structure:**

```javascript
{
  minify: minify,  // boolean
  jsc: {
    target: 'es2020',  // Output ECMAScript version
    minify: {
      format: {
        comments: !isDebug || minify ? 'some' : 'all'
      },
      mangle: minify,
      compress: (!isDebug && minify) ? {
        drop_console: true,
        pure_funcs: []
      } : undefined
    },
    externalHelpers: false,
    loose: true
  }
}
```

**Configuration per Build Type:**

| Build Type | `target` | `minify` | `mangle` | `compress` | `comments` | `externalHelpers` | `loose` |
|------------|----------|----------|----------|------------|------------|-------------------|---------|
| debug | es2020 | false | false | undefined | 'all' | false | true |
| release | es2020 | false | false | undefined | 'some' | false | true |
| profiler | es2020 | false | false | undefined | 'some' | false | true |
| min | es2020 | true | true | `{drop_console: true}` | 'some' | false | true |

**Key settings:**
- `target: 'es2020'` - Outputs ES2020 for both UMD and ESM ([utils/rollup-swc-options.mjs:15]())
  - UMD still supports older browsers via ES2020's wide compatibility
  - ESM targets modern bundlers and browsers
- `loose: true` - Generates smaller, faster code with less strict spec compliance ([utils/rollup-swc-options.mjs:27]())
- `externalHelpers: false` - Inlines helpers instead of importing from @swc/helpers ([utils/rollup-swc-options.mjs:26]())
- `mangle: minify` - Only mangles identifiers in min builds ([utils/rollup-swc-options.mjs:20]())
- `drop_console: true` - Removes console statements in min builds ([utils/rollup-swc-options.mjs:22]())

**Plugin invocation:**
```javascript
swcPlugin({ swc: swcOptions(isDebug, isMin) })
```
Applied in [utils/rollup-build-target.mjs:262]() for all builds.

**Sources:** [utils/rollup-swc-options.mjs:10-31](), [utils/rollup-build-target.mjs:262]()

### Build Performance Optimization

The build system employs a multi-stage caching strategy implemented via the `HISTORY` Map in [utils/rollup-build-target.mjs:78]():

```mermaid
graph TB
    subgraph "Stage 1: Unbundled Build"
        srcFiles["src/index.js<br/>+ all source modules"]
        unbundledBuild["buildJSOptions()<br/>preserveModules: true"]
        unbundledOutput["build/playcanvas.dbg/<br/>Separate module files"]
        historyCache1["HISTORY.set('debug-esm-false')"]
    end
    
    subgraph "Stage 2: Bundled Build (Reuses Stage 1)"
        historyGet1["HISTORY.has('debug-esm-false')"]
        bundledBuild["input: unbundledOutput<br/>preserveModules: false"]
        bundledOutput["build/playcanvas.dbg.mjs<br/>Single file"]
        historyCache2["HISTORY.set('debug-esm-true')"]
    end
    
    subgraph "Stage 3: Minified Build (Reuses Stage 2)"
        historyGet2["HISTORY.has('release-esm-true')"]
        minBuild["swcPlugin(minify: true)<br/>No jscc/strip re-run"]
        minOutput["build/playcanvas.min.mjs"]
        historyCache3["HISTORY.set('min-esm-true')"]
    end
    
    srcFiles --> unbundledBuild
    unbundledBuild --> unbundledOutput
    unbundledOutput --> historyCache1
    
    historyGet1 --> bundledBuild
    historyCache1 -.cached.-> historyGet1
    bundledBuild --> bundledOutput
    bundledOutput --> historyCache2
    
    historyGet2 --> minBuild
    historyCache2 -.cached.-> historyGet2
    minBuild --> minOutput
    minOutput --> historyCache3
```

**Optimization strategies:**

1. **HISTORY Cache** - Map keyed by `${buildType}-${moduleFormat}-${bundled}` ([utils/rollup-build-target.mjs:78]())
   - Stores `RollupOptions` objects for reuse
   - Checked in [utils/rollup-build-target.mjs:187-209]() and [utils/rollup-build-target.mjs:213-234]()

2. **Unbundled → Bundled** - Bundles from `build/${prefix}/src/index.js` instead of re-processing source ([utils/rollup-build-target.mjs:194-209]())
   - Skips jscc, strip, and shader processing
   - Only applies final bundling step

3. **Release → Min** - Minifies from `release.output.file` instead of re-building ([utils/rollup-build-target.mjs:213-234]())
   - Uses `swcPlugin` with `minify: true` only
   - No transpilation or conditional compilation re-run

4. **Conditional Plugin Application** - Plugins only run when needed:
   - `shaderChunks()` only in non-debug builds ([utils/rollup-build-target.mjs:259]())
   - `strip()` only in non-debug builds ([utils/rollup-build-target.mjs:261]())
   - `engineLayerImportValidation()` only in debug builds ([utils/rollup-build-target.mjs:260]())

**Sources:** [utils/rollup-build-target.mjs:78](), [utils/rollup-build-target.mjs:169-272](), [utils/rollup-build-target.mjs:187-209](), [utils/rollup-build-target.mjs:213-234]()

### Banner Generation

Each build includes a banner with version and license information, generated by [utils/rollup-get-banner.mjs:9-18]():

```javascript
/**
 * @license
 * PlayCanvas Engine v2.15.0 revision abc1234 (RELEASE)
 * Copyright 2011-2024 PlayCanvas Ltd. All rights reserved.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */
```

The version comes from [package.json:3]() and revision from git (`utils/rollup-version-revision.mjs`).

**Sources:** [utils/rollup-get-banner.mjs:9-18](), [utils/rollup-build-target.mjs:251]()

## Testing and Linting

```bash
# Run unit tests
npm test

# Run tests with coverage
npm run test:coverage

# Lint code
npm run lint

# Validate package exports
npm run publint

# Type-check definitions
npm run test:types
```

**Sources:** [package.json:140-146]()

## Continuous Integration

The build system is designed for CI environments:

- Node.js version specified in `.nvmrc` ([.nvmrc:1]())
- Deterministic builds via `package-lock.json`
- No interactive prompts
- Clean builds via directory removal ([rollup.config.mjs:27-30]())
- Exit codes propagate errors ([build.mjs:42-45]())

**Sources:** [.nvmrc:1](), [rollup.config.mjs:27-30](), [build.mjs:42-45]()

---

# Page: Examples and Getting Started

# Examples and Getting Started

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



This page provides practical guidance for creating your first PlayCanvas Engine application. It references the official examples browser, explains basic initialization patterns, and demonstrates how to create simple interactive 3D scenes. For information about the build system and module formats, see [Build and Development](#1.1). For detailed architecture information about the application lifecycle, see [Application Lifecycle](#2.1).

---

## Examples Browser

The PlayCanvas Engine maintains a comprehensive examples browser at [https://playcanvas.github.io](https://playcanvas.github.io) that demonstrates engine features across multiple categories. The examples are organized by topic and include:

- Graphics rendering techniques
- Physics simulations
- Animation systems
- User interface components
- XR (VR/AR) applications
- Asset loading and management

Each example includes:
- Live interactive demonstration
- Full source code
- TypeScript/JavaScript toggle
- Direct links to relevant API documentation

The examples browser source code is available in a separate repository and serves as the primary reference for learning engine capabilities.

**Sources:** [README.md:11](), [README.md:22-28](), [README-zh.md:11](), [README-ja.md:11]()

---

## Application Initialization

### Core Initialization Pattern

Every PlayCanvas application begins by creating an `Application` instance and initializing it with required systems. The engine supports two initialization approaches:

1. **Automatic initialization** (using `Application` class)
2. **Manual initialization** (using `AppBase` class with explicit system registration)

The manual approach enables tree-shaking by allowing you to register only the component systems and resource handlers your application needs.

**Application Creation Flow**

```mermaid
graph TB
    Canvas["HTMLCanvasElement<br/>or OffscreenCanvas"]
    AppBase["new AppBase(canvas)"]
    AppOptions["AppOptions"]
    Init["app.init(options)"]
    
    GraphicsDevice["GraphicsDevice<br/>WebGL2/WebGPU"]
    Scene["Scene"]
    AssetRegistry["AssetRegistry"]
    Systems["ComponentSystems[]"]
    Handlers["ResourceHandlers[]"]
    
    Canvas --> AppBase
    AppOptions --> Init
    AppBase --> Init
    
    Init --> GraphicsDevice
    Init --> Scene
    Init --> AssetRegistry
    Init --> Systems
    Init --> Handlers
    
    Start["app.start()"]
    RenderLoop["Update/Render Loop"]
    
    Init --> Start
    Start --> RenderLoop
```

**Sources:** [src/framework/app-base.js:446-474](), [src/framework/app-base.js:481-591]()

### Minimal Application Setup

The following example demonstrates the minimum code required to initialize an application:

```javascript
import * as pc from 'playcanvas';

// Create canvas element
const canvas = document.createElement('canvas');
document.body.appendChild(canvas);

// Create application instance
const app = new pc.Application(canvas);

// Configure canvas behavior
app.setCanvasFillMode(pc.FILLMODE_FILL_WINDOW);
app.setCanvasResolution(pc.RESOLUTION_AUTO);

// Handle window resize
window.addEventListener('resize', () => app.resizeCanvas());

// Start the application
app.start();
```

**Key Classes:**
- `Application`: Extends `AppBase` with pre-registered systems
- `FILLMODE_FILL_WINDOW`: Constant for canvas fill behavior
- `RESOLUTION_AUTO`: Automatic resolution scaling based on device pixel ratio

**Sources:** [README.md:49-91](), [src/framework/app-base.js:446-456](), [src/framework/constants.js:40-42]()

---

## Hello World: Spinning Cube

The canonical first example creates a rotating cube with lighting and camera. This example demonstrates entity creation, component attachment, and the update loop.

### Complete Example Breakdown

```javascript
import * as pc from 'playcanvas';

const canvas = document.createElement('canvas');
document.body.appendChild(canvas);

const app = new pc.Application(canvas);
app.setCanvasFillMode(pc.FILLMODE_FILL_WINDOW);
app.setCanvasResolution(pc.RESOLUTION_AUTO);
window.addEventListener('resize', () => app.resizeCanvas());

// Create box entity
const box = new pc.Entity('cube');
box.addComponent('model', {
  type: 'box'
});
app.root.addChild(box);

// Create camera entity
const camera = new pc.Entity('camera');
camera.addComponent('camera', {
  clearColor: new pc.Color(0.1, 0.2, 0.3)
});
app.root.addChild(camera);
camera.setPosition(0, 0, 3);

// Create directional light entity
const light = new pc.Entity('light');
light.addComponent('light');
app.root.addChild(light);
light.setEulerAngles(45, 0, 0);

// Rotate the box each frame
app.on('update', dt => box.rotate(10 * dt, 20 * dt, 30 * dt));

app.start();
```

**Sources:** [README.md:49-91](), [README-zh.md:52-93](), [README-ja.md:51-93]()

### Scene Hierarchy

The example creates a simple scene graph structure:

```mermaid
graph TB
    Root["app.root<br/>Root Entity"]
    Box["box Entity<br/>name: 'cube'"]
    Camera["camera Entity<br/>name: 'camera'"]
    Light["light Entity<br/>name: 'light'"]
    
    ModelComp["ModelComponent<br/>type: 'box'"]
    CameraComp["CameraComponent<br/>clearColor: Color(0.1, 0.2, 0.3)"]
    LightComp["LightComponent<br/>type: 'directional'"]
    
    Root --> Box
    Root --> Camera
    Root --> Light
    
    Box --> ModelComp
    Camera --> CameraComp
    Light --> LightComp
    
    Transform1["Transform<br/>position: (0, 0, 0)<br/>rotation: animated"]
    Transform2["Transform<br/>position: (0, 0, 3)"]
    Transform3["Transform<br/>rotation: (45, 0, 0)"]
    
    Box -.inherits from.-> Transform1
    Camera -.inherits from.-> Transform2
    Light -.inherits from.-> Transform3
```

**Sources:** [README.md:66-88](), [src/framework/entity.js:1-200]()

### Entity-Component Pattern

Each visual element is represented as an `Entity` with attached `Component`s:

| Entity | Component Type | Configuration | Purpose |
|--------|---------------|---------------|---------|
| `box` | `ModelComponent` | `type: 'box'` | Renders a procedural cube mesh |
| `camera` | `CameraComponent` | `clearColor: Color(0.1, 0.2, 0.3)` | Defines view and renders scene |
| `light` | `LightComponent` | Default directional light | Illuminates the scene |

**Key Methods:**
- `Entity.addComponent(type, data)`: Attaches a component to an entity
- `GraphNode.addChild(entity)`: Adds entity to scene graph
- `GraphNode.setPosition(x, y, z)`: Sets entity world position
- `GraphNode.setEulerAngles(x, y, z)`: Sets entity rotation
- `GraphNode.rotate(x, y, z)`: Applies rotation delta

**Sources:** [src/framework/entity.js:1-50](), [src/scene/graph-node.js:1-100]()

### Update Loop Integration

The application fires an `'update'` event every frame with the delta time since the last frame:

```javascript
app.on('update', dt => {
    // dt is delta time in seconds
    // Rotate box: 10°/s pitch, 20°/s yaw, 30°/s roll
    box.rotate(10 * dt, 20 * dt, 30 * dt);
});
```

The `timeScale` and `maxDeltaTime` properties control time behavior:

```javascript
app.timeScale = 0.5;      // Run at half speed
app.maxDeltaTime = 0.1;   // Clamp dt to 100ms max
```

**Sources:** [README.md:87-88](), [src/framework/app-base.js:209-228](), [src/framework/app-base.js:995-1040]()

---

## Asset Loading

The `AssetRegistry` manages loading of external resources such as models, textures, audio, and materials.

### Loading Assets from URLs

For simple applications without the Editor, use `AssetRegistry.loadFromUrl()`:

```javascript
// Load a texture
app.assets.loadFromUrl('../path/to/texture.jpg', 'texture', (err, asset) => {
    if (err) {
        console.error('Failed to load texture:', err);
        return;
    }
    const texture = asset.resource;
    material.diffuseMap = texture;
    material.update();
});

// Load a 3D model
app.assets.loadFromUrl('../path/to/model.glb', 'container', (err, asset) => {
    if (err) {
        console.error('Failed to load model:', err);
        return;
    }
    const entity = asset.resource.instantiateRenderEntity();
    app.root.addChild(entity);
});
```

**Sources:** [src/framework/asset/asset-registry.js:516-530](), [src/framework/asset/asset-registry.js:532-561]()

### Asset Loading Flow

```mermaid
graph LR
    LoadCall["app.assets.loadFromUrl(url, type, callback)"]
    CreateAsset["new Asset(name, type, file)"]
    Register["AssetRegistry.add(asset)"]
    Load["ResourceLoader.load(url, type)"]
    Handler["ResourceHandler<br/>(TextureHandler, ModelHandler, etc.)"]
    Resource["Loaded Resource<br/>(Texture, Model, etc.)"]
    Callback["callback(err, asset)"]
    
    LoadCall --> CreateAsset
    CreateAsset --> Register
    Register --> Load
    Load --> Handler
    Handler --> Resource
    Resource --> Callback
```

**Sources:** [src/framework/asset/asset-registry.js:516-561](), [src/framework/handlers/loader.js:1-100]()

### Preloading Assets

For Editor-based projects, assets can be marked for preloading:

```javascript
// Mark asset for preload
asset.preload = true;

// Preload all marked assets
app.preload((err) => {
    if (err) {
        console.error('Preload failed:', err);
    } else {
        console.log('All assets loaded');
        app.start();
    }
});
```

The preload process fires events to track progress:

```javascript
app.on('preload:start', () => {
    console.log('Preloading started');
});

app.on('preload:progress', (progress) => {
    console.log(`Preload progress: ${progress * 100}%`);
});

app.on('preload:end', () => {
    console.log('Preloading complete');
});
```

**Sources:** [src/framework/app-base.js:701-742](), [src/framework/asset/asset.js:425-450]()

### Asset Events

Assets fire events when their state changes:

| Event | When Fired | Usage |
|-------|-----------|-------|
| `'load'` | Asset resource loaded successfully | Access `asset.resource` |
| `'error'` | Loading failed | Handle errors |
| `'change'` | Asset data/file/resource modified | React to hot-reload |
| `'remove'` | Asset removed from registry | Cleanup references |

```javascript
const asset = app.assets.get(assetId);

asset.on('load', (loadedAsset) => {
    console.log('Asset loaded:', loadedAsset.name);
    const texture = loadedAsset.resource;
});

asset.on('error', (err, asset) => {
    console.error('Failed to load:', asset.name, err);
});

app.assets.load(asset);
```

**Sources:** [src/framework/asset/asset.js:52-122](), [src/framework/asset/asset-registry.js:46-161]()

---

## Component Systems Reference

The engine provides multiple component systems for different functionality. When using `AppBase` directly (for tree-shaking), you must explicitly register the systems you need:

```javascript
import { AppBase } from 'playcanvas';
import { ModelComponentSystem } from 'playcanvas';
import { CameraComponentSystem } from 'playcanvas';
import { LightComponentSystem } from 'playcanvas';

const app = new AppBase(canvas);
const options = new pc.AppOptions();

options.componentSystems = [
    ModelComponentSystem,
    CameraComponentSystem,
    LightComponentSystem
];

app.init(options);
```

### Common Component Systems

| System Class | Component Type | Purpose |
|-------------|----------------|---------|
| `ModelComponentSystem` | `'model'` | 3D mesh rendering with materials |
| `CameraComponentSystem` | `'camera'` | Scene rendering and view control |
| `LightComponentSystem` | `'light'` | Scene illumination |
| `RenderComponentSystem` | `'render'` | Custom mesh rendering |
| `ScriptComponentSystem` | `'script'` | Custom behavior scripts |
| `RigidBodyComponentSystem` | `'rigidbody'` | Physics simulation |
| `CollisionComponentSystem` | `'collision'` | Physics collision shapes |
| `ElementComponentSystem` | `'element'` | 2D UI elements |
| `SpriteComponentSystem` | `'sprite'` | 2D sprite rendering |
| `ParticleSystemComponentSystem` | `'particlesystem'` | Particle effects |

**Sources:** [src/index.js:238-307](), [src/framework/app-base.js:557-566]()

---

## Development Environment Setup

### Local Development

To set up a local development environment:

1. Install the engine via npm:
```bash
npm install playcanvas
```

2. Import and use in your project:
```javascript
import * as pc from 'playcanvas';

const canvas = document.createElement('canvas');
document.body.appendChild(canvas);

const app = new pc.Application(canvas);
// ... rest of your application
```

3. Use a bundler (Vite, Webpack, Rollup) to build your application

**Sources:** [README.md:95-96]()

### Module Formats

The engine is available in multiple module formats:

| Format | File | Use Case |
|--------|------|----------|
| ES Module | `playcanvas.mjs` | Modern bundlers (Vite, Webpack 5, Rollup) |
| UMD | `playcanvas.js` | Script tags, legacy bundlers |
| Debug | `playcanvas.dbg.js` | Development with full assertions |
| Profiler | `playcanvas.prf.js` | Performance profiling |

For detailed information about build variants and tree-shaking, see [Build and Development](#1.1).

**Sources:** [README.md:106-111]()

---

## Interactive Examples

### CodePen Integration

The Hello World example is available on CodePen for immediate experimentation:

- [Spinning Cube Example](https://codepen.io/playcanvas/pen/NPbxMj)

You can fork this example and modify it to experiment with:
- Different primitive shapes (`'box'`, `'sphere'`, `'cone'`, `'cylinder'`, `'capsule'`, `'torus'`)
- Material properties (colors, textures, lighting)
- Camera positioning and projection
- Multiple entities and hierarchies

**Sources:** [README.md:93](), [README-zh.md:95](), [README-ja.md:95]()

---

## Next Steps

After completing the Hello World example, explore these topics:

1. **Scene Graph and Transforms** - Learn about hierarchical entity relationships and coordinate systems ([Scene Graph and Transforms](#2.2))

2. **Asset Management** - Understand asset loading, caching, and lifecycle ([Asset Management](#2.4))

3. **Component Systems** - Explore the full range of component types ([Component Systems](#4))

4. **Graphics System** - Learn about rendering pipeline, materials, and shaders ([Graphics System](#3))

5. **Examples Browser** - Study the official examples at [https://playcanvas.github.io](https://playcanvas.github.io)

6. **API Reference** - Consult the complete API documentation at [https://api.playcanvas.com/engine/](https://api.playcanvas.com/engine/)

**Sources:** [src/index.js:1-45](), [README.md:11]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core/constants.js
- src/core/tracing.js
- src/deprecated/deprecated.js
- src/framework/app-base.js
- src/framework/application.js
- src/framework/asset/asset-file.js
- src/framework/asset/asset-list-loader.js
- src/framework/asset/asset-reference.js
- src/framework/asset/asset-registry.js
- src/framework/asset/asset.js
- src/framework/asset/constants.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/index.js
- src/scene/camera.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



The PlayCanvas Engine is built on several core architectural patterns that work together to provide a flexible, component-based game engine. This document provides an overview of these fundamental systems and how they interact. For detailed information about specific subsystems, see:

- [Application Lifecycle](#2.1) - Application initialization and main update loop
- [Scene Graph and Transforms](#2.2) - Hierarchical scene organization
- [Entity-Component System](#2.3) - Game object composition pattern
- [Asset Management](#2.4) - Resource loading and management

## Architectural Overview

The engine's architecture is organized into four main layers that interact to form a complete game engine:

```mermaid
graph TB
    subgraph "Application Layer"
        AppBase["AppBase/Application"]
        Init["Initialization"]
        MainLoop["Main Update Loop"]
    end
    
    subgraph "Scene Layer"
        Scene["Scene"]
        LayerComp["LayerComposition"]
        GraphNode["GraphNode Hierarchy"]
    end
    
    subgraph "Entity-Component System"
        Entity["Entity"]
        CompSys["ComponentSystem Registry"]
        Component["Component Instances"]
    end
    
    subgraph "Asset Management"
        AssetReg["AssetRegistry"]
        ResLoader["ResourceLoader"]
        Handlers["ResourceHandler(s)"]
    end
    
    AppBase --> Scene
    AppBase --> CompSys
    AppBase --> AssetReg
    
    Scene --> LayerComp
    Scene --> GraphNode
    
    Entity -.inherits.-> GraphNode
    Entity --> Component
    CompSys -.manages.-> Component
    
    AssetReg --> ResLoader
    ResLoader --> Handlers
    
    Component -.uses.-> AssetReg
```

**Sources:** [src/framework/app-base.js:111-244](), [src/framework/application.js:74-147](), [src/scene/scene.js:32-368]()

## Application Layer

The application layer is the top-level coordinator for the entire engine. It manages the lifecycle of the application and provides access to all major subsystems.

### Core Classes

| Class | File | Purpose |
|-------|------|---------|
| `AppBase` | [src/framework/app-base.js]() | Base application functionality, manages core systems |
| `Application` | [src/framework/application.js]() | Convenience subclass that auto-registers all component systems and resource handlers |
| `AppOptions` | [src/framework/app-options.js]() | Configuration container for application initialization |

### Application Structure

```mermaid
graph TB
    App["AppBase"]
    
    subgraph "Core Systems"
        Device["graphicsDevice: GraphicsDevice"]
        SceneInst["scene: Scene"]
        Root["root: Entity"]
        Systems["systems: ComponentSystemRegistry"]
        Assets["assets: AssetRegistry"]
        Loader["loader: ResourceLoader"]
    end
    
    subgraph "Managers"
        Batcher["batcher: BatchManager"]
        SoundMgr["soundManager: SoundManager"]
        Lightmapper["lightmapper: Lightmapper"]
    end
    
    subgraph "Input"
        Keyboard["keyboard: Keyboard"]
        Mouse["mouse: Mouse"]
        Touch["touch: TouchDevice"]
        Gamepads["gamepads: GamePads"]
    end
    
    App --> Device
    App --> SceneInst
    App --> Root
    App --> Systems
    App --> Assets
    App --> Loader
    App --> Batcher
    App --> SoundMgr
    App --> Keyboard
    App --> Mouse
    App --> Touch
```

**Sources:** [src/framework/app-base.js:127-244](), [src/framework/application.js:122-147]()

### Initialization Sequence

When an application is created, it follows this initialization flow:

1. **Device Creation**: A `GraphicsDevice` is created or provided [src/framework/application.js:149-159]()
2. **Component Systems Registration**: All `ComponentSystem` instances are registered with `ComponentSystemRegistry` [src/framework/application.js:162-188]()
3. **Resource Handlers Registration**: All `ResourceHandler` instances are registered with `ResourceLoader` [src/framework/application.js:190-218]()
4. **Scene Setup**: A `Scene` instance is created and configured [src/framework/app-base.js:447-450]()
5. **Root Entity Creation**: The root `Entity` is created to serve as the scene hierarchy root [src/framework/app-base.js:453-458]()
6. **Layer Composition**: Default rendering layers are created [src/framework/app-base.js:460-556]()

**Sources:** [src/framework/app-base.js:447-556](), [src/framework/application.js:122-147]()

### Main Update Loop

The application runs a continuous update loop that processes frame updates and rendering:

```mermaid
graph TD
    Start["tick()"]
    UpdateTime["Calculate dt"]
    UpdateSystems["Update ComponentSystems"]
    UpdateEntities["Process Entity Events"]
    BeginFrame["Begin Frame"]
    Render["Render Frame"]
    EndFrame["End Frame"]
    RequestNext["Request Next Frame"]
    
    Start --> UpdateTime
    UpdateTime --> UpdateSystems
    UpdateSystems --> UpdateEntities
    UpdateEntities --> BeginFrame
    BeginFrame --> Render
    Render --> EndFrame
    EndFrame --> RequestNext
    RequestNext -.callback.-> Start
```

The tick cycle processes the following stages:

1. **Time Calculation**: Delta time is computed and clamped [src/framework/app-base.js:1217-1221]()
2. **Component System Updates**: All component systems execute their `update()` methods [src/framework/app-base.js:1228-1251]()
3. **Fixed Updates**: Systems with fixed timesteps execute their `fixedUpdate()` [src/framework/app-base.js:1253-1270]()
4. **Post-Update**: Systems execute `postUpdate()` for cleanup [src/framework/app-base.js:1272-1280]()
5. **Rendering**: The frame is rendered using `ForwardRenderer` [src/framework/app-base.js:1285-1291]()

**Sources:** [src/framework/app-base.js:1186-1305]()

## Scene Management

The `Scene` class represents the game world and manages scene-wide properties, the scene hierarchy, and rendering configuration.

### Scene Structure

```mermaid
graph TB
    Scene["Scene"]
    
    subgraph "Scene Properties"
        Ambient["ambientLight: Color"]
        Exposure["exposure: number"]
        Fog["fog: FogParams"]
        Skybox["skybox: Texture"]
        EnvAtlas["envAtlas: Texture"]
    end
    
    subgraph "Scene Hierarchy"
        Root["root: Entity"]
        Entities["Child Entities"]
    end
    
    subgraph "Rendering Organization"
        Layers["layers: LayerComposition"]
        Lighting["lighting: LightingParams"]
        Sky["sky: Sky"]
    end
    
    Scene --> Ambient
    Scene --> Exposure
    Scene --> Fog
    Scene --> Skybox
    Scene --> EnvAtlas
    Scene --> Root
    Scene --> Layers
    Scene --> Lighting
    Scene --> Sky
    
    Root --> Entities
```

**Sources:** [src/scene/scene.js:32-368]()

### Key Scene Properties

| Property | Type | Purpose |
|----------|------|---------|
| `root` | `Entity` | Root entity of the scene hierarchy |
| `layers` | `LayerComposition` | Defines rendering order and layer configuration |
| `ambientLight` | `Color` | Scene-wide ambient lighting |
| `fog` | `FogParams` | Fog configuration |
| `skybox` | `Texture` | Skybox cubemap texture |
| `envAtlas` | `Texture` | Environment lighting atlas for IBL |
| `lighting` | `LightingParams` | Clustered lighting configuration |

**Sources:** [src/scene/scene.js:145-543]()

### Layer Composition

The scene uses a `LayerComposition` to organize renderable objects into layers, which control rendering order and per-layer settings. Each layer can contain:

- Mesh instances
- Lights
- Cameras
- Custom render callbacks

Layers are rendered in the order defined by the composition, allowing fine-grained control over rendering order (e.g., world → skybox → UI).

**Sources:** [src/scene/scene.js:489-507](), [src/scene/composition/layer-composition.js:20-83]()

## Entity-Component System

The engine implements an Entity-Component-System (ECS) architecture that promotes composition over inheritance. Entities are containers for components, and component systems manage the lifecycle and logic of their respective components.

### ECS Architecture

```mermaid
graph TB
    subgraph "Entity Hierarchy"
        Entity["Entity"]
        GraphNode["GraphNode (Transform)"]
        Children["Child Entities"]
    end
    
    subgraph "Component Layer"
        ModelComp["ModelComponent"]
        CameraComp["CameraComponent"]
        LightComp["LightComponent"]
        ScriptComp["ScriptComponent"]
        OtherComps["Other Components..."]
    end
    
    subgraph "System Layer"
        ModelSys["ModelComponentSystem"]
        CameraSys["CameraComponentSystem"]
        LightSys["LightComponentSystem"]
        ScriptSys["ScriptComponentSystem"]
        OtherSys["Other Systems..."]
        Registry["ComponentSystemRegistry"]
    end
    
    Entity -.inherits.-> GraphNode
    Entity --> Children
    Entity --> ModelComp
    Entity --> CameraComp
    Entity --> LightComp
    Entity --> ScriptComp
    
    ModelSys -.manages.-> ModelComp
    CameraSys -.manages.-> CameraComp
    LightSys -.manages.-> LightComp
    ScriptSys -.manages.-> ScriptComp
    
    Registry --> ModelSys
    Registry --> CameraSys
    Registry --> LightSys
    Registry --> ScriptSys
    Registry --> OtherSys
```

**Sources:** [src/framework/entity.js](), [src/framework/components/component.js](), [src/framework/components/system.js]()

### Entity

An `Entity` represents a game object in the scene. It inherits from `GraphNode` to provide transform hierarchy capabilities and acts as a container for `Component` instances.

Key characteristics:
- Each entity has a unique GUID
- Entities form a parent-child hierarchy
- Entities can have multiple components attached
- Transform operations (position, rotation, scale) are inherited from `GraphNode`

**Sources:** [src/framework/entity.js]()

### Component

A `Component` adds specific functionality to an entity (e.g., rendering, physics, scripting). Components are data-focused and contain the state for their functionality.

Common components include:
- `ModelComponent` - Renders 3D models [src/framework/components/model/component.js]()
- `CameraComponent` - Defines a camera viewpoint [src/framework/components/camera/component.js]()
- `LightComponent` - Provides scene lighting [src/framework/components/light/component.js]()
- `ScriptComponent` - Executes custom game logic

**Sources:** [src/framework/components/component.js]()

### ComponentSystem

A `ComponentSystem` manages all instances of a specific component type. It handles:
- Component initialization and destruction
- Per-frame updates (`update()`, `fixedUpdate()`, `postUpdate()`)
- Component lifecycle events
- Communication between components and the engine

Example systems:
- `ModelComponentSystem` [src/framework/components/model/system.js]()
- `CameraComponentSystem` [src/framework/components/camera/system.js]()
- `LightComponentSystem` [src/framework/components/light/system.js]()

**Sources:** [src/framework/components/system.js](), [src/framework/components/registry.js]()

### Component Registration

The `Application` class automatically registers all built-in component systems during initialization:

```mermaid
graph LR
    App["Application"]
    Registry["ComponentSystemRegistry"]
    
    App -->|"addComponentSystems()"| Registry
    
    subgraph "Registered Systems"
        RigidBody["RigidBodyComponentSystem"]
        Model["ModelComponentSystem"]
        Camera["CameraComponentSystem"]
        Light["LightComponentSystem"]
        Script["ScriptComponentSystem"]
        Others["... 20+ more systems"]
    end
    
    Registry --> RigidBody
    Registry --> Model
    Registry --> Camera
    Registry --> Light
    Registry --> Script
    Registry --> Others
```

**Sources:** [src/framework/application.js:162-188]()

## Asset Management

The asset management system handles loading, caching, and lifetime management of all engine resources including models, textures, scripts, audio, and more.

### Asset Management Architecture

```mermaid
graph TB
    subgraph "Asset Definition"
        Asset["Asset"]
        AssetID["id: number"]
        AssetType["type: string"]
        AssetURL["file.url: string"]
        AssetData["data: object"]
        AssetResource["resource: Resource"]
    end
    
    subgraph "Registration & Loading"
        Registry["AssetRegistry"]
        Loader["ResourceLoader"]
        Handler["ResourceHandler"]
    end
    
    subgraph "Resource Handlers"
        ModelHandler["ModelHandler"]
        TextureHandler["TextureHandler"]
        ScriptHandler["ScriptHandler"]
        AudioHandler["AudioHandler"]
        OtherHandlers["... 15+ handlers"]
    end
    
    Registry -->|"load(asset)"| Loader
    Loader -->|"route by type"| Handler
    
    Handler -.implements.-> ModelHandler
    Handler -.implements.-> TextureHandler
    Handler -.implements.-> ScriptHandler
    Handler -.implements.-> AudioHandler
    Handler -.implements.-> OtherHandlers
    
    Asset --> AssetID
    Asset --> AssetType
    Asset --> AssetURL
    Asset --> AssetData
    Asset --> AssetResource
    
    Registry -->|"tracks"| Asset
```

**Sources:** [src/framework/asset/asset-registry.js](), [src/framework/handlers/loader.js]()

### Asset Registry

The `AssetRegistry` is the central repository for all assets in the application. It provides:

- **Asset Lookup**: Find assets by ID, URL, or tags
- **Loading Management**: Trigger asset loading and track progress
- **Event System**: Notify when assets are added, loaded, or removed
- **Lifecycle Management**: Handle asset creation and destruction

Key methods:
- `add(asset)` - Register a new asset
- `load(asset)` - Begin loading an asset
- `get(id)` - Retrieve an asset by ID
- `find(name, type)` - Search for assets

**Sources:** [src/framework/asset/asset-registry.js]()

### Resource Loader

The `ResourceLoader` manages the actual loading of asset data. It:

1. Routes load requests to the appropriate `ResourceHandler` based on asset type
2. Manages the download/parsing pipeline
3. Caches loaded resources
4. Handles load errors and retries

**Sources:** [src/framework/handlers/loader.js]()

### Resource Handlers

Each asset type has a dedicated `ResourceHandler` that knows how to load and parse that type. The `Application` class registers all handlers during initialization:

| Handler | Asset Type | Output Resource |
|---------|------------|-----------------|
| `ModelHandler` | `'model'`, `'render'` | `Model` with mesh instances |
| `TextureHandler` | `'texture'` | `Texture` |
| `MaterialHandler` | `'material'` | `Material` |
| `ScriptHandler` | `'script'` | JavaScript code |
| `AudioHandler` | `'audio'` | `Sound` |
| `ContainerHandler` | `'container'` | `ContainerResource` (GLB) |

**Sources:** [src/framework/application.js:190-218](), [src/framework/handlers/handler.js]()

### Asset Loading Flow

```mermaid
sequenceDiagram
    participant Component
    participant AssetRegistry
    participant ResourceLoader
    participant Handler
    participant Device
    
    Component->>AssetRegistry: load(asset)
    AssetRegistry->>ResourceLoader: load(url, type)
    ResourceLoader->>Handler: load(url, callback)
    Handler->>Device: fetch resource data
    Device-->>Handler: raw data
    Handler->>Handler: parse/process
    Handler-->>ResourceLoader: resource
    ResourceLoader-->>AssetRegistry: resource
    AssetRegistry->>Asset: asset.resource = resource
    AssetRegistry->>Component: 'load' event
```

**Sources:** [src/framework/asset/asset-registry.js](), [src/framework/handlers/loader.js]()

## Initialization and Runtime Flow

Understanding how these systems work together during initialization and runtime is crucial for working with the engine.

### Initialization Flow

```mermaid
graph TD
    Create["new Application(canvas, options)"]
    CreateDevice["Create GraphicsDevice"]
    RegisterSystems["Register ComponentSystems"]
    RegisterHandlers["Register ResourceHandlers"]
    InitScene["Initialize Scene"]
    CreateRoot["Create Root Entity"]
    SetupLayers["Setup LayerComposition"]
    Ready["Application Ready"]
    
    Create --> CreateDevice
    CreateDevice --> RegisterSystems
    RegisterSystems --> RegisterHandlers
    RegisterHandlers --> InitScene
    InitScene --> CreateRoot
    CreateRoot --> SetupLayers
    SetupLayers --> Ready
```

**Sources:** [src/framework/application.js:122-147](), [src/framework/app-base.js:447-556]()

### Runtime Flow (Per Frame)

During each frame, the engine executes the following sequence:

1. **Update Phase**
   - Calculate delta time
   - Execute `ComponentSystem.update()` for all systems
   - Process entity hierarchy changes
   - Update transforms

2. **Fixed Update Phase**
   - Execute `ComponentSystem.fixedUpdate()` at fixed timesteps
   - Physics simulation

3. **Post-Update Phase**
   - Execute `ComponentSystem.postUpdate()`
   - Finalize frame state

4. **Render Phase**
   - Cull visible objects per camera
   - Sort draw calls
   - Render shadow maps
   - Render scene layers
   - Apply post-processing

**Sources:** [src/framework/app-base.js:1186-1305]()

### Scene Rendering Integration

The scene is rendered by coordinating multiple systems:

```mermaid
graph TB
    Renderer["ForwardRenderer"]
    Scene["Scene"]
    Layers["LayerComposition"]
    Cameras["Active Cameras"]
    
    subgraph "Culling & Sorting"
        Cull["Frustum Culling"]
        Sort["Sort by Layer/Material"]
    end
    
    subgraph "Rendering"
        Shadows["Shadow Passes"]
        Forward["Forward Passes"]
        PostFX["Post-Processing"]
    end
    
    Renderer --> Scene
    Scene --> Layers
    Layers --> Cameras
    
    Cameras --> Cull
    Cull --> Sort
    Sort --> Shadows
    Shadows --> Forward
    Forward --> PostFX
```

**Sources:** [src/scene/renderer/forward-renderer.js:75-144](), [src/framework/app-base.js:1285-1291]()

## Key Architectural Patterns

### Separation of Concerns

The architecture maintains clear boundaries between:
- **Application management** (AppBase)
- **Scene representation** (Scene, Entity)
- **Rendering** (ForwardRenderer, GraphicsDevice)
- **Resource management** (AssetRegistry, ResourceLoader)

### Component Composition

Instead of deep inheritance hierarchies, entities gain functionality through component composition. This allows:
- Flexible object definitions
- Easy addition/removal of capabilities
- Reusable component types
- Decoupled systems

### Event-Driven Communication

Systems communicate through events rather than direct coupling:
- `EventHandler` base class for pub/sub
- Asset loading events
- Component lifecycle events
- Scene hierarchy events

**Sources:** [src/core/event-handler.js]()

### Registry Pattern

Multiple systems use registries to manage collections:
- `ComponentSystemRegistry` for component systems
- `AssetRegistry` for assets
- `SceneRegistry` for scenes
- `BundleRegistry` for asset bundles

This pattern provides centralized lookup and lifecycle management.

**Sources:** [src/framework/components/registry.js](), [src/framework/asset/asset-registry.js](), [src/framework/scene-registry.js](), [src/framework/bundle/bundle-registry.js]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core/constants.js
- src/core/tracing.js
- src/deprecated/deprecated.js
- src/framework/app-base.js
- src/framework/application.js
- src/framework/asset/asset-file.js
- src/framework/asset/asset-list-loader.js
- src/framework/asset/asset-reference.js
- src/framework/asset/asset-registry.js
- src/framework/asset/asset.js
- src/framework/asset/constants.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/index.js
- src/scene/camera.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



This page documents the lifecycle of a PlayCanvas application from construction through initialization, the main update/render loop, and destruction. It covers how `AppBase` and `Application` orchestrate engine systems, register components and resource handlers, and manage frame execution.

For information about the scene graph structure managed by the application, see [Scene Graph and Transforms](#2.2). For details on how component systems work, see [Entity-Component System](#2.3). For asset loading and management, see [Asset Management](#2.4).

---

## Overview

The application lifecycle consists of distinct phases:

| Phase | Method | Description |
|-------|--------|-------------|
| **Construction** | `new Application(canvas)` | Creates application instance, sets canvas |
| **Initialization** | `init(options)` | Registers systems, handlers, creates scene, sets up rendering |
| **Configuration** | `configure(url, callback)` | Optional: loads application configuration file |
| **Preloading** | `preload(callback)` | Optional: loads assets marked for preload |
| **Execution** | `start()` | Begins the main update/render loop |
| **Frame Loop** | `tick(timestamp)` | Executes every frame: updates systems, renders scene |
| **Destruction** | `destroy()` | Cleans up resources and systems |

The application coordinates multiple engine subsystems including the graphics device, asset registry, component systems, scene management, and the render pipeline.

Sources: [src/framework/app-base.js:127-327](), [src/framework/application.js:122-147]()

---

## Application Classes

The engine provides two application classes:

```mermaid
classDiagram
    class AppBase {
        +GraphicsDevice graphicsDevice
        +Scene scene
        +AssetRegistry assets
        +ComponentSystemRegistry systems
        +Entity root
        +ForwardRenderer renderer
        +init(options)
        +start()
        +tick(timestamp)
        +render()
        +destroy()
    }
    
    class Application {
        +constructor(canvas, options)
        +createDevice(canvas, options)
        +addComponentSystems(appOptions)
        +addResourceHandles(appOptions)
    }
    
    class AppOptions {
        +GraphicsDevice graphicsDevice
        +ComponentSystem[] componentSystems
        +ResourceHandler[] resourceHandlers
        +ElementInput elementInput
        +Keyboard keyboard
        +Mouse mouse
        +TouchDevice touch
        +GamePads gamepads
    }
    
    AppBase <|-- Application : extends
    Application --> AppOptions : uses
    AppBase --> AppOptions : receives
```

**`AppBase`** [src/framework/app-base.js:127]() provides the core application functionality but requires manual registration of component systems and resource handlers. This enables tree-shaking when bundling.

**`Application`** [src/framework/application.js:74]() extends `AppBase` and automatically registers all built-in component systems and resource handlers, providing a complete out-of-the-box setup.

Sources: [src/framework/app-base.js:111-126](), [src/framework/application.js:68-73]()

---

## Construction Phase

**Construction Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Application
    participant AppBase
    participant AppOptions
    
    User->>Application: new Application(canvas, options)
    activate Application
    
    Application->>AppBase: super(canvas)
    activate AppBase
    AppBase->>AppBase: Initialize properties
    Note over AppBase: _entityIndex, _time, frame,<br/>timeScale, stats, etc.
    AppBase-->>Application: 
    deactivate AppBase
    
    Application->>AppOptions: new AppOptions()
    Application->>Application: createDevice(canvas, options)
    Note over Application: Creates WebglGraphicsDevice
    
    Application->>AppOptions: Set graphicsDevice
    Application->>Application: addComponentSystems(appOptions)
    Note over Application: Populates componentSystems array
    Application->>Application: addResourceHandles(appOptions)
    Note over Application: Populates resourceHandlers array
    
    Application->>AppOptions: Set input devices,<br/>soundManager, lightmapper, etc.
    Application->>AppBase: init(appOptions)
    
    deactivate Application
```

During construction, the application:
1. Creates basic data structures
2. Constructs or receives a `GraphicsDevice`
3. Populates `AppOptions` with systems and handlers to register
4. Calls `init()` to complete initialization

The `Application` constructor [src/framework/application.js:122-147]() automatically:
- Creates a `WebglGraphicsDevice` via `createDevice()` [src/framework/application.js:149-160]()
- Registers 23 component systems via `addComponentSystems()` [src/framework/application.js:162-188]()
- Registers 17 resource handlers via `addResourceHandles()` [src/framework/application.js:190-218]()

Sources: [src/framework/app-base.js:127-327](), [src/framework/application.js:122-147](), [src/framework/app-options.js:1-29]()

---

## Initialization Phase

The `init()` method [src/framework/app-base.js:487-648]() completes application setup in a specific order to ensure proper dependency resolution.

**Initialization Sequence**

```mermaid
sequenceDiagram
    participant AppBase
    participant GraphicsDevice
    participant Scene
    participant AssetRegistry
    participant Systems as ComponentSystems
    participant Renderer as ForwardRenderer
    participant Layers as LayerComposition
    
    AppBase->>GraphicsDevice: Assign from options
    
    AppBase->>AppBase: Register shader chunks
    Note over AppBase: ShaderChunks.glsl,<br/>ShaderChunks.wgsl
    
    AppBase->>Scene: new Scene(graphicsDevice)
    AppBase->>AssetRegistry: new AssetRegistry(loader)
    
    loop For each ComponentSystem
        AppBase->>Systems: new System(app)
        Systems->>Systems: Register to systems registry
    end
    
    loop For each ResourceHandler
        AppBase->>AssetRegistry: Register handler
    end
    
    AppBase->>Renderer: new ForwardRenderer(graphicsDevice)
    AppBase->>Layers: new LayerComposition()
    AppBase->>Layers: Create default layers
    Note over Layers: World, Depth, Skybox,<br/>UI, Immediate
    
    AppBase->>AppBase: Initialize input devices
    Note over AppBase: keyboard, mouse, touch,<br/>gamepads, elementInput
    
    AppBase->>AppBase: new Entity("Root")
    Note over AppBase: app.root
    
    AppBase->>AppBase: Setup specialized systems
    Note over AppBase: XrManager, BatchManager,<br/>Lightmapper, SoundManager
```

### System Registration Order

Component systems are registered in a specific order [src/framework/application.js:163-187]():

```javascript
// Physics first (may be required by other systems)
RigidBodyComponentSystem
CollisionComponentSystem
JointComponentSystem

// Animation systems
AnimationComponentSystem
AnimComponentSystem

// Rendering systems
ModelComponentSystem
RenderComponentSystem
CameraComponentSystem
LightComponentSystem
ScriptComponentSystem
SoundComponentSystem
AudioListenerComponentSystem
ParticleSystemComponentSystem

// UI systems
ScreenComponentSystem
ElementComponentSystem
ButtonComponentSystem
ScrollViewComponentSystem
ScrollbarComponentSystem
SpriteComponentSystem

// Layout systems
LayoutGroupComponentSystem
LayoutChildComponentSystem

// Other systems
ZoneComponentSystem
GSplatComponentSystem
```

This order ensures dependencies are available. For example, physics systems are registered before rendering systems that might query physics state.

### Resource Handler Registration

Resource handlers [src/framework/application.js:191-217]() are registered to load specific asset types:

| Handler | Asset Type | Purpose |
|---------|------------|---------|
| `RenderHandler` | render | Render assets |
| `AnimationHandler` | animation | Legacy animations |
| `AnimClipHandler` | animclip | Animation clips |
| `AnimStateGraphHandler` | animstategraph | Animation state graphs |
| `ModelHandler` | model, container | 3D models (glTF, GLB) |
| `MaterialHandler` | material | Material definitions |
| `TextureHandler` | texture | Images (PNG, JPG, KTX, Basis) |
| `TextHandler` | text | Text files |
| `JsonHandler` | json | JSON data |
| `AudioHandler` | audio | Sound files |
| `ScriptHandler` | script | JavaScript files |
| `SceneHandler` | scene | Scene files |
| `CubemapHandler` | cubemap | Cubemap textures |
| `HtmlHandler` | html | HTML files |
| `CssHandler` | css | CSS stylesheets |
| `ShaderHandler` | shader | Custom shaders |
| `HierarchyHandler` | hierarchy | Entity hierarchies |
| `FolderHandler` | folder | Folder assets |
| `FontHandler` | font | Font files |
| `BinaryHandler` | binary | Binary data |
| `TextureAtlasHandler` | textureatlas | Texture atlases |
| `SpriteHandler` | sprite | Sprite assets |
| `TemplateHandler` | template | Entity templates |
| `ContainerHandler` | container | Asset bundles |
| `GSplatHandler` | gsplat | Gaussian splat data |

Sources: [src/framework/app-base.js:487-648](), [src/framework/application.js:162-218]()

---

## Configuration and Preloading

### Configuration Loading

The `configure()` method [src/framework/app-base.js:1012-1052]() loads an application configuration file:

```javascript
app.configure(url, (err) => {
    if (err) {
        console.error('Failed to load config:', err);
    } else {
        // Configuration loaded
        // app.scriptsOrder populated
        // app.scenes populated
    }
});
```

Configuration typically includes:
- Script loading order (`scriptsOrder`)
- Scene definitions (`scenes`)
- Application settings

### Asset Preloading

The `preload()` method [src/framework/app-base.js:1054-1069]() loads all assets marked with `preload: true`:

```javascript
app.preload((err) => {
    if (err) {
        console.error('Preload failed');
    } else {
        // All preload assets loaded
        app.start();
    }
});
```

This uses `AssetListLoader` internally to batch-load assets and fire a callback when complete.

Sources: [src/framework/app-base.js:1012-1069]()

---

## Main Loop Execution

### Starting the Application

**Start Sequence**

```mermaid
sequenceDiagram
    participant User
    participant AppBase
    participant Systems as ComponentSystems
    participant RAF as requestAnimationFrame
    
    User->>AppBase: start()
    activate AppBase
    
    AppBase->>AppBase: _inFrameUpdate = false
    AppBase->>AppBase: Fire "start" event
    
    AppBase->>Systems: Fire "initialize" events
    Note over Systems: Components can<br/>initialize state
    
    AppBase->>AppBase: tick()
    Note over AppBase: Begin first frame
    AppBase->>RAF: requestAnimationFrame(tick)
    
    deactivate AppBase
```

The `start()` method [src/framework/app-base.js:737-763]():
1. Fires the `"start"` event
2. Calls `tick()` to begin the first frame
3. `tick()` schedules itself for the next frame via `requestAnimationFrame`

Sources: [src/framework/app-base.js:737-763]()

### Frame Loop

**Frame Execution Flow**

```mermaid
sequenceDiagram
    participant RAF as requestAnimationFrame
    participant AppBase
    participant Systems as ComponentSystems
    participant Scene
    participant Renderer as ForwardRenderer
    participant GD as GraphicsDevice
    
    RAF->>AppBase: tick(timestamp, xrFrame)
    activate AppBase
    
    Note over AppBase: Calculate dt from<br/>timestamp
    AppBase->>AppBase: Clamp dt to maxDeltaTime
    AppBase->>AppBase: Apply timeScale
    AppBase->>AppBase: Increment frame counter
    
    AppBase->>AppBase: Fire "frameupdate" event
    Note over AppBase: User code can run here
    
    loop For each ComponentSystem
        AppBase->>Systems: Update components
        Note over Systems: ScriptComponent update(),<br/>AnimComponent update(), etc.
    end
    
    AppBase->>AppBase: Fire "framerender" event
    
    alt autoRender || renderNextFrame
        AppBase->>AppBase: render()
        activate AppBase
        
        AppBase->>Scene: Update sky mesh if needed
        AppBase->>AppBase: Update stats
        
        AppBase->>Renderer: Begin frame
        AppBase->>Renderer: frameGraph.render(scene, options)
        Note over Renderer: Render all cameras,<br/>compose layers,<br/>execute render passes
        
        AppBase->>GD: Submit commands
        
        AppBase->>AppBase: renderNextFrame = false
        deactivate AppBase
    end
    
    AppBase->>AppBase: Fire "frameend" event
    
    AppBase->>RAF: requestAnimationFrame(tick)
    deactivate AppBase
```

The `tick()` method [src/framework/app-base.js:660-733]() executes every frame:

1. **Time Management**
   - Calculates `dt` (delta time) from timestamp
   - Clamps `dt` to `maxDeltaTime` (default 0.1s)
   - Applies `timeScale` multiplier
   - Increments `frame` counter

2. **Update Phase**
   - Fires `"frameupdate"` event
   - Calls `update(dt)` on each `ComponentSystem`
   - Systems update their components in registration order

3. **Render Phase**
   - Fires `"framerender"` event
   - If `autoRender` is true or `renderNextFrame` is true:
     - Calls `render()` [src/framework/app-base.js:916-1010]()
     - Updates scene (skybox mesh, etc.)
     - Calls `frameGraph.render()` to execute rendering
   - Resets `renderNextFrame` to false

4. **Frame End**
   - Fires `"frameend"` event
   - Schedules next frame via `requestAnimationFrame(tick)`

### Component System Updates

Component systems update in the order they were registered. Each system's `update(dt)` method processes its active components. For example:

- `ScriptComponentSystem`: Calls `update(dt)` on all script instances
- `AnimComponentSystem`: Updates animation state machines
- `RigidBodyComponentSystem`: Steps physics simulation
- `ParticleSystemComponentSystem`: Updates particle emitters

Sources: [src/framework/app-base.js:660-733](), [src/framework/app-base.js:916-1010]()

---

## Rendering Architecture

**Render Pipeline Overview**

```mermaid
graph TB
    App["AppBase.render()"]
    FG["FrameGraph.render()"]
    FR["ForwardRenderer"]
    LC["LayerComposition"]
    Layers["Layer[]"]
    Cameras["CameraComponent[]"]
    RP["RenderPass[]"]
    GD["GraphicsDevice"]
    
    App --> FG
    FG --> FR
    FR --> LC
    LC --> Layers
    FR --> Cameras
    
    Cameras --> RP
    RP --> GD
    
    Layers -.contains.-> MeshInstances["MeshInstance[]"]
    Cameras -.renders.-> Layers
```

The `render()` method [src/framework/app-base.js:916-1010]() orchestrates rendering:

1. Checks if rendering should occur (`autoRender` or `renderNextFrame`)
2. Updates scene state (skybox mesh if needed)
3. Updates rendering statistics
4. Calls `frameGraph.render()` which:
   - Queries the `ForwardRenderer` to build render passes
   - Each `CameraComponent` generates its render passes
   - `LayerComposition` determines render order
   - Executes render passes on the `GraphicsDevice`

The `ForwardRenderer` [src/scene/renderer/forward-renderer.js:1]() builds a frame graph of render passes based on:
- Active cameras sorted by priority
- Layer composition defining render order
- Post-effects and custom render passes
- Shadow map rendering requirements

Sources: [src/framework/app-base.js:916-1010](), [src/scene/renderer/forward-renderer.js:1](), [src/scene/frame-graph.js:1]()

---

## Event System

The application exposes several lifecycle events:

| Event | Fired When | Use Case |
|-------|------------|----------|
| `"start"` | Application starts | Initialize game state |
| `"frameupdate"` | Beginning of frame, before systems update | Pre-update logic |
| `"framerender"` | Before rendering | Pre-render setup |
| `"frameend"` | End of frame, after rendering | Post-frame cleanup |
| `"update"` | During frame update | Deprecated, use `"frameupdate"` |
| `"prerender"` | Before scene rendering | Scene setup |
| `"postrender"` | After scene rendering | Post-processing |

Example usage:

```javascript
app.on('frameupdate', (dt) => {
    // Update game logic before component systems
});

app.on('framerender', (dt) => {
    // Prepare rendering state
});
```

Sources: [src/framework/app-base.js:660-733]()

---

## Application Properties

Key properties available on the application instance:

### Core Systems

| Property | Type | Description |
|----------|------|-------------|
| `graphicsDevice` | `GraphicsDevice` | Graphics device managing GPU resources |
| `scene` | `Scene` | Scene containing entities and rendering settings |
| `assets` | `AssetRegistry` | Asset management and loading |
| `systems` | `ComponentSystemRegistry` | Registry of component systems |
| `root` | `Entity` | Root entity of the scene hierarchy |
| `renderer` | `ForwardRenderer` | Render pipeline implementation |

### Input Devices

| Property | Type | Description |
|----------|------|-------------|
| `keyboard` | `Keyboard` | Keyboard input handling |
| `mouse` | `Mouse` | Mouse input handling |
| `touch` | `TouchDevice` | Touch input handling |
| `gamepads` | `GamePads` | Gamepad input handling |
| `elementInput` | `ElementInput` | UI element interaction handling |

### Timing

| Property | Type | Description |
|----------|------|-------------|
| `frame` | `number` | Current frame number since start |
| `timeScale` | `number` | Global time scale multiplier (default: 1) |
| `maxDeltaTime` | `number` | Maximum clamped delta time (default: 0.1s) |

### Rendering Control

| Property | Type | Description |
|----------|------|-------------|
| `autoRender` | `boolean` | If true, renders every frame (default: true) |
| `renderNextFrame` | `boolean` | If true, renders once then resets to false |

Sources: [src/framework/app-base.js:127-327]()

---

## Resource Management

### Graphics Device

The `GraphicsDevice` is the core abstraction over WebGL2/WebGPU. It's created during construction or provided via options:

```javascript
// Auto-create (Application class)
const app = new pc.Application(canvas);

// Or provide existing device (AppBase)
const device = pc.createGraphicsDevice(canvas);
const app = new pc.AppBase(canvas);
app.init({ graphicsDevice: device });
```

The device is responsible for:
- Creating GPU resources (textures, buffers, shaders)
- Submitting draw calls
- Managing render state

### Asset Registry

The `AssetRegistry` [src/framework/asset/asset-registry.js:45]() manages all loadable resources:

```javascript
// Load an asset
const asset = new pc.Asset('model', 'model', { url: 'model.glb' });
app.assets.add(asset);
app.assets.load(asset);

asset.ready(() => {
    // Asset loaded, resource available at asset.resource
});
```

The registry:
- Maintains an index of all assets by ID and URL
- Coordinates loading via resource handlers
- Fires events when assets load/unload
- Supports bundles for efficient loading

Sources: [src/framework/asset/asset-registry.js:45-946]()

---

## Destruction Phase

The `destroy()` method [src/framework/app-base.js:1071-1165]() cleans up all application resources:

**Destruction Sequence**

```mermaid
sequenceDiagram
    participant User
    participant AppBase
    participant Systems as ComponentSystems
    participant Assets as AssetRegistry
    participant Scene
    participant Renderer
    participant Input
    
    User->>AppBase: destroy()
    activate AppBase
    
    AppBase->>AppBase: Set _destroyRequested = true
    AppBase->>AppBase: Cancel requestAnimationFrame
    
    AppBase->>AppBase: Fire "destroy" event
    
    loop For each ComponentSystem
        AppBase->>Systems: Destroy system
        Systems->>Systems: Remove all components
    end
    
    AppBase->>Assets: Destroy asset registry
    Assets->>Assets: Unload all assets
    
    AppBase->>Scene: Destroy scene
    AppBase->>Renderer: Destroy renderer
    
    AppBase->>Input: Detach input handlers
    Note over Input: keyboard, mouse, touch,<br/>gamepads, elementInput
    
    AppBase->>AppBase: Remove event listeners
    AppBase->>AppBase: Clear entity index
    
    deactivate AppBase
```

The destruction process:
1. Sets `_destroyRequested` flag to prevent further updates
2. Cancels pending animation frame requests
3. Fires `"destroy"` event
4. Destroys all component systems (which removes components from entities)
5. Destroys asset registry (unloads all assets)
6. Destroys scene and renderer
7. Detaches input handlers
8. Removes all event listeners
9. Clears the entity index

After calling `destroy()`, the application instance should not be used further.

Sources: [src/framework/app-base.js:1071-1165]()

---

## Example: Complete Application Setup

```javascript
// Create application
const canvas = document.getElementById('application-canvas');
const app = new pc.Application(canvas, {
    keyboard: new pc.Keyboard(window),
    mouse: new pc.Mouse(canvas),
    touch: new pc.TouchDevice(canvas),
    gamepads: new pc.GamePads()
});

// Configure canvas fill mode and resolution
app.setCanvasFillMode(pc.FILLMODE_FILL_WINDOW);
app.setCanvasResolution(pc.RESOLUTION_AUTO);

// Handle window resize
window.addEventListener('resize', () => app.resizeCanvas());

// Load configuration (optional)
app.configure('config.json', (err) => {
    if (err) {
        console.error('Config load failed:', err);
        return;
    }
    
    // Preload assets (optional)
    app.preload((err) => {
        if (err) {
            console.error('Preload failed:', err);
            return;
        }
        
        // Create initial scene entities
        const camera = new pc.Entity('Camera');
        camera.addComponent('camera', {
            clearColor: new pc.Color(0.1, 0.1, 0.1)
        });
        app.root.addChild(camera);
        camera.setPosition(0, 0, 10);
        
        const light = new pc.Entity('Light');
        light.addComponent('light', {
            type: 'directional'
        });
        app.root.addChild(light);
        light.setEulerAngles(45, 45, 0);
        
        // Setup frame update logic
        app.on('frameupdate', (dt) => {
            // Game logic here
        });
        
        // Start the application
        app.start();
    });
});

// Handle application cleanup on page unload
window.addEventListener('beforeunload', () => {
    app.destroy();
});
```

This example demonstrates:
1. Creating an application with input devices
2. Configuring canvas behavior
3. Loading configuration and assets
4. Creating initial scene entities
5. Setting up frame update handlers
6. Starting the application
7. Properly destroying on cleanup

Sources: [src/framework/application.js:115-121](), [src/framework/app-base.js:737-763]()

---

# Page: Scene Graph and Transforms

# Scene Graph and Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .nvmrc
- README-ja.md
- README-kr.md
- README-zh.md
- README.md
- src/framework/components/collision/component.js
- src/framework/components/collision/data.js
- src/framework/components/collision/system.js
- src/framework/components/collision/trigger.js
- src/framework/components/component.js
- src/framework/components/rigid-body/component.js
- src/framework/components/rigid-body/system.js
- src/framework/components/system.js
- src/framework/entity.js
- src/scene/graph-node.js
- test/scene/graph-node.test.mjs

</details>



This page documents the scene graph hierarchy system and spatial transformation management in PlayCanvas. The scene graph organizes all objects in a tree structure where each node has a 3D transform (position, rotation, scale) that can be expressed in local space (relative to its parent) or world space (relative to the scene root).

**Scope**: This page covers `GraphNode` and its transform system, which provides the foundation for the Entity-Component architecture. For information about entities and components built on top of GraphNode, see [Entity-Component System](#2.3). For application-level scene management, see [Application Lifecycle](#2.1).

---

## GraphNode Class Architecture

The `GraphNode` class is the fundamental building block of the scene hierarchy. It provides hierarchical transformation capabilities and serves as the base class for `Entity`.

### Core Properties

| Category | Properties | Type | Description |
|----------|-----------|------|-------------|
| **Local Transform** | `localPosition` | `Vec3` | Position relative to parent |
| | `localRotation` | `Quat` | Rotation relative to parent |
| | `localScale` | `Vec3` | Scale relative to parent |
| | `localEulerAngles` | `Vec3` | Euler angles (calculated on demand) |
| | `localTransform` | `Mat4` | 4x4 local transformation matrix |
| **World Transform** | `position` | `Vec3` | World space position (read-only cache) |
| | `rotation` | `Quat` | World space rotation (read-only cache) |
| | `eulerAngles` | `Vec3` | World space euler angles (read-only cache) |
| | `worldTransform` | `Mat4` | 4x4 world transformation matrix |
| **Hierarchy** | `_parent` | `GraphNode\|null` | Parent node reference |
| | `_children` | `GraphNode[]` | Array of child nodes |
| | `_graphDepth` | `number` | Depth in hierarchy (root = 0) |
| **State** | `_enabled` | `boolean` | Local enabled state |
| | `_enabledInHierarchy` | `boolean` | Inherited enabled state |
| | `_frozen` | `boolean` | Skip hierarchy updates (optimization) |
| **Dirty Flags** | `_dirtyLocal` | `boolean` | Local transform needs recalculation |
| | `_dirtyWorld` | `boolean` | World transform needs recalculation |
| | `_dirtyNormal` | `boolean` | Normal matrix needs recalculation |

Sources: [src/scene/graph-node.js:129-277]()

### GraphNode Class Diagram

```mermaid
classDiagram
    class GraphNode {
        +string name
        +Tags tags
        -Vec3 localPosition
        -Quat localRotation
        -Vec3 localScale
        -Mat4 localTransform
        -Mat4 worldTransform
        -boolean _dirtyLocal
        -boolean _dirtyWorld
        -boolean _frozen
        -GraphNode _parent
        -GraphNode[] _children
        +getLocalPosition() Vec3
        +getWorldTransform() Mat4
        +setLocalPosition(x, y, z)
        +setPosition(x, y, z)
        +translate(x, y, z)
        +rotate(x, y, z)
        +addChild(child)
        +removeChild(child)
        +find(attr, value) GraphNode[]
        +lookAt(target, up)
    }
    
    class Entity {
        -AppBase _app
        -string _guid
        -Object~string,Component~ c
        +addComponent(type, data) Component
        +removeComponent(type)
        +findComponent(type) Component
    }
    
    class EventHandler {
        +on(event, callback)
        +fire(event, args)
        +off(event, callback)
    }
    
    EventHandler <|-- GraphNode
    GraphNode <|-- Entity
    GraphNode "1" *-- "*" GraphNode : children
```

Sources: [src/scene/graph-node.js:88-112](), [src/framework/entity.js:69-81]()

---

## Transform Hierarchy

The scene graph uses a hierarchical transformation model where each node's world transform is computed by multiplying its local transform with its parent's world transform. This creates a parent-child inheritance chain.

### Transform Propagation

```mermaid
graph TD
    Root["Root Node<br/>(localTransform = identity)"]
    Parent["Parent Node<br/>(localTransform)"]
    Child["Child Node<br/>(localTransform)"]
    GrandChild["GrandChild Node<br/>(localTransform)"]
    
    Root -->|"addChild()"| Parent
    Parent -->|"addChild()"| Child
    Child -->|"addChild()"| GrandChild
    
    RootWorld["Root.worldTransform<br/>= localTransform"]
    ParentWorld["Parent.worldTransform<br/>= Root.worldTransform × Parent.localTransform"]
    ChildWorld["Child.worldTransform<br/>= Parent.worldTransform × Child.localTransform"]
    GrandChildWorld["GrandChild.worldTransform<br/>= Child.worldTransform × GrandChild.localTransform"]
    
    Root -.->|"_sync()"| RootWorld
    Parent -.->|"_sync()"| ParentWorld
    Child -.->|"_sync()"| ChildWorld
    GrandChild -.->|"_sync()"| GrandChildWorld
    
    RootWorld -->|"multiplies into"| ParentWorld
    ParentWorld -->|"multiplies into"| ChildWorld
    ChildWorld -->|"multiplies into"| GrandChildWorld
```

Sources: [src/scene/graph-node.js:1618-1663]()

### Hierarchy Management Methods

The `GraphNode` class provides several methods for building and modifying the scene hierarchy:

| Method | Parameters | Description |
|--------|-----------|-------------|
| `addChild(node)` | `GraphNode` | Adds node as last child, updates graph depth |
| `insertChild(node, index)` | `GraphNode, number` | Inserts node at specific index |
| `removeChild(node)` | `GraphNode` | Removes node from children |
| `remove()` | - | Removes self from parent |
| `reparent(parent, index?)` | `GraphNode, number?` | Moves node to new parent |
| `parent` | getter | Returns parent node or null |
| `children` | getter | Returns array of child nodes |
| `root` | getter | Returns root ancestor of hierarchy |
| `path` | getter | Returns hierarchical path string |
| `graphDepth` | getter | Returns depth in hierarchy (0 = root) |

Sources: [src/scene/graph-node.js:1273-1329](), [src/scene/graph-node.js:397-456]()

---

## Local vs World Space

Understanding the distinction between local and world space is crucial for manipulating transforms correctly.

### Space Definitions

**Local Space**: Coordinates and transformations relative to the parent node. When a node has no parent, local space equals world space.

**World Space**: Absolute coordinates and transformations relative to the scene root (origin).

### Transform Spaces Diagram

```mermaid
graph LR
    subgraph "Local Space Operations"
        L1["setLocalPosition()<br/>setLocalRotation()<br/>setLocalScale()"]
        L2["translateLocal()<br/>rotateLocal()"]
        L3["getLocalPosition()<br/>getLocalRotation()<br/>getLocalScale()"]
    end
    
    subgraph "Transform Matrices"
        LT["localTransform<br/>(Mat4)"]
        WT["worldTransform<br/>(Mat4)"]
    end
    
    subgraph "World Space Operations"
        W1["setPosition()<br/>setRotation()<br/>setEulerAngles()"]
        W2["translate()<br/>rotate()"]
        W3["getPosition()<br/>getRotation()<br/>getEulerAngles()"]
    end
    
    L1 -->|"marks _dirtyLocal"| LT
    L2 -->|"modifies"| LT
    LT -->|"parent.worldTransform ×"| WT
    WT -->|"extracts"| W3
    W1 -->|"inverse calculation"| LT
    W2 -->|"transforms to local"| LT
```

Sources: [src/scene/graph-node.js:823-929](), [src/scene/graph-node.js:1021-1168]()

### Key Differences

| Aspect | Local Space | World Space |
|--------|-------------|-------------|
| **Reference Frame** | Parent node's coordinate system | Scene root coordinate system |
| **Typical Use** | Defining relative positions/offsets | Absolute positioning, physics |
| **Modification Cost** | Direct (sets `_dirtyLocal` flag) | Indirect (requires inverse calculation) |
| **Read Cost** | Direct access to cached values | Requires `getWorldTransform()` call |
| **Examples** | Child offset from parent, joint rotations | Camera position, collision detection |

Sources: [src/scene/graph-node.js:1055-1168]()

---

## Transform Operations

GraphNode provides numerous methods for manipulating transforms in both local and world space.

### Setting Transforms

**Local Space Setters** (modify transform relative to parent):

```javascript
// Position
node.setLocalPosition(x, y, z);           // Vec3 or 3 numbers
node.setLocalPosition(new Vec3(1, 2, 3));

// Rotation
node.setLocalRotation(x, y, z, w);        // Quat components or Quat
node.setLocalRotation(new Quat());
node.setLocalEulerAngles(x, y, z);        // Euler angles in degrees
node.setLocalEulerAngles(new Vec3(45, 0, 0));

// Scale
node.setLocalScale(x, y, z);              // Vec3 or 3 numbers
node.setLocalScale(new Vec3(2, 2, 2));
```

**World Space Setters** (set absolute world transform):

```javascript
// Position
node.setPosition(x, y, z);                // Converts to local space internally
node.setPosition(new Vec3(10, 0, 0));

// Rotation
node.setRotation(x, y, z, w);             // Quat components or Quat
node.setRotation(new Quat());
node.setEulerAngles(x, y, z);             // Euler angles in degrees
node.setEulerAngles(new Vec3(90, 45, 0));
```

Sources: [src/scene/graph-node.js:1021-1168](), [src/scene/graph-node.js:1170-1267]()

### Incremental Transforms

**Local Space Transforms** (apply relative to current local transform):

```javascript
// Translate in local axes
node.translateLocal(x, y, z);
node.translateLocal(new Vec3(1, 0, 0));   // Move along local X axis

// Rotate around local axes
node.rotateLocal(x, y, z);                // Euler angles in degrees
node.rotateLocal(new Vec3(0, 45, 0));     // Rotate 45° around local Y
```

**World Space Transforms** (apply relative to world axes):

```javascript
// Translate in world axes
node.translate(x, y, z);
node.translate(new Vec3(0, 1, 0));        // Move up in world space

// Rotate around world axes
node.rotate(x, y, z);                     // Euler angles in degrees
node.rotate(new Vec3(90, 0, 0));          // Rotate 90° around world X
```

Sources: [src/scene/graph-node.js:1464-1553]()

### Transform Operations Flow

```mermaid
sequenceDiagram
    participant User
    participant GraphNode
    participant LocalTransform as "localTransform (Mat4)"
    participant WorldTransform as "worldTransform (Mat4)"
    participant Parent as "parent.worldTransform"
    
    User->>GraphNode: setLocalPosition(1, 2, 3)
    GraphNode->>GraphNode: localPosition.set(1, 2, 3)
    GraphNode->>GraphNode: _dirtifyLocal()
    GraphNode->>GraphNode: Set _dirtyLocal = true
    GraphNode->>GraphNode: Mark children _dirtyWorld
    
    Note over User,Parent: Later, when transform is needed
    
    User->>GraphNode: getWorldTransform()
    GraphNode->>GraphNode: Check _dirtyLocal || _dirtyWorld
    
    alt _dirtyLocal is true
        GraphNode->>LocalTransform: setTRS(pos, rot, scale)
        GraphNode->>GraphNode: _dirtyLocal = false
    end
    
    alt Has parent
        GraphNode->>Parent: parent.getWorldTransform()
        GraphNode->>WorldTransform: parent.wtm × localTransform
    else No parent
        GraphNode->>WorldTransform: Copy localTransform
    end
    
    GraphNode->>GraphNode: _dirtyWorld = false
    GraphNode-->>User: Return worldTransform
```

Sources: [src/scene/graph-node.js:1618-1663]()

### Special Operations

**lookAt**: Orients a node to face a target point:

```javascript
node.lookAt(targetPosition);           // Uses default up vector (0,1,0)
node.lookAt(target, new Vec3(0, 1, 0)); // Custom up vector
```

**Direction Vectors**: Get normalized world-space axis vectors:

```javascript
const right = node.right;     // Local X-axis in world space
const up = node.up;           // Local Y-axis in world space
const forward = node.forward; // Local -Z-axis in world space
```

Sources: [src/scene/graph-node.js:1555-1617](), [src/scene/graph-node.js:314-347]()

---

## Dirty Flag System

The engine uses a dirty flag system to optimize transform calculations by deferring matrix updates until needed.

### Dirty Flag Types

| Flag | Scope | Triggers When | Cleared When |
|------|-------|---------------|--------------|
| `_dirtyLocal` | Node | Local transform modified | `getLocalTransform()` called |
| `_dirtyWorld` | Node + descendants | Parent world transform changes | `getWorldTransform()` called |
| `_dirtyNormal` | Node | World transform changes | Normal matrix accessed |

### Dirtification Process

```mermaid
graph TD
    A["User modifies local transform<br/>(setLocalPosition, etc.)"]
    B["Set node._dirtyLocal = true"]
    C["Call _dirtifyWorld()"]
    D["Set node._dirtyWorld = true"]
    E{"Node has children?"}
    F["Recursively mark all<br/>children _dirtyWorld"]
    G["Set _dirtyNormal = true"]
    H["Increment _aabbVer<br/>(for bounding box updates)"]
    I["Frozen optimization"]
    J{"Is node frozen?"}
    K["Skip updates"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|Yes| F
    E -->|No| G
    F --> G
    G --> H
    
    C -.-> J
    J -->|Yes| K
    J -->|No| D
```

Sources: [src/scene/graph-node.js:1665-1751]()

### Synchronization Process

The `_sync()` method is called during `getWorldTransform()` to update transforms:

1. **Check parent**: If parent exists, ensure its world transform is up-to-date
2. **Update local matrix**: If `_dirtyLocal`, compute local matrix from position/rotation/scale
3. **Compute world matrix**: Multiply parent's world matrix by local matrix (or copy local if no parent)
4. **Handle scale compensation**: Special logic for billboarding/UI elements
5. **Clear dirty flags**: Mark `_dirtyLocal` and `_dirtyWorld` as false

Sources: [src/scene/graph-node.js:1618-1663]()

---

## Hierarchy Traversal and Search

GraphNode provides multiple methods for traversing and searching the scene hierarchy.

### Traversal Methods

| Method | Search Type | Returns | Use Case |
|--------|-------------|---------|----------|
| `find(callback)` | Depth-first recursive | `GraphNode[]` | Find all matching nodes |
| `findOne(callback)` | Depth-first recursive | `GraphNode\|null` | Find first matching node |
| `findByName(name)` | Depth-first by name | `GraphNode\|null` | Find by exact name match |
| `findByPath(path)` | Direct path traversal | `GraphNode\|null` | Navigate by path string |
| `findByTag(...tags)` | Depth-first by tags | `GraphNode[]` | Find by tag queries |
| `forEach(callback)` | Depth-first iteration | `void` | Execute on each node |

### Search Examples

```javascript
// Find by property value
const nodes = root.find('name', 'Enemy');

// Find with custom callback
const cameras = root.find((node) => {
    return node.camera !== undefined;
});

// Find first matching
const player = root.findOne((node) => {
    return node.name === 'Player' && node.enabled;
});

// Find by path (parent/child/grandchild)
const hand = root.findByPath('Character/Arm/Hand');

// Find by tags (OR query)
const animals = root.findByTag('bird', 'mammal');

// Find by tag array (AND query)
const carnivores = root.findByTag(['carnivore', 'mammal']);

// Iterate all descendants
root.forEach((node) => {
    console.log(node.path);
});
```

Sources: [src/scene/graph-node.js:583-748]()

### Hierarchy Query Methods

```javascript
// Check relationships
const isChild = childNode.isDescendantOf(parentNode);
const isParent = parentNode.isAncestorOf(childNode);

// Navigate hierarchy
const parent = node.parent;           // Get parent node
const children = node.children;       // Get child array
const root = node.root;               // Get root ancestor
const path = node.path;               // Get path string like "parent/child"
const depth = node.graphDepth;        // Get depth (0 = root)
```

Sources: [src/scene/graph-node.js:750-784](), [src/scene/graph-node.js:397-456]()

---

## Performance Optimization

The transform system includes several optimization features for high-performance rendering.

### Frozen Nodes

Nodes can be marked as frozen to skip hierarchy synchronization:

```javascript
node._frozen = true;  // Node and children skip transform updates
```

**When frozen nodes are used**:
- Static geometry that never moves
- Segregating dynamic vs static hierarchies
- Batch processing static objects separately

**Frozen node behavior**:
- Transform matrices are not updated during hierarchy sync
- Must be manually unfrozen if movement is needed
- Automatically unfrozen when enabled state changes

Sources: [src/scene/graph-node.js:196-205](), [src/scene/graph-node.js:1718-1732]()

### Scale Compensation

Special handling for nodes that should maintain constant size despite parent scaling (e.g., billboards, UI elements):

```javascript
node.scaleCompensation = true;  // Cancels out parent scale
```

**Scale compensation behavior**:
- Neutralizes parent scale to maintain constant world size
- Used by particle systems, sprites, and UI elements
- Requires additional matrix operations during sync

Sources: [src/scene/graph-node.js:299-301](), [src/scene/graph-node.js:1753-1845]()

### Lazy Matrix Updates

Transform matrices are only recomputed when needed:

1. **Modification**: Setting transforms only sets dirty flags
2. **Query**: Getting world transform triggers computation if dirty
3. **Propagation**: Dirty flags cascade down hierarchy efficiently
4. **Caching**: Matrices remain valid until next modification

This deferred evaluation pattern minimizes redundant matrix multiplications.

Sources: [src/scene/graph-node.js:869-879](), [src/scene/graph-node.js:932-950]()

### Normal Matrix Caching

For lighting calculations, the normal matrix (inverse-transpose of world matrix) is cached:

```javascript
const normalMatrix = node.normalMatrix;  // 3x3 matrix for transforming normals
```

**Caching behavior**:
- Computed on-demand when `normalMatrix` getter is accessed
- Invalidated by `_dirtyNormal` flag when world transform changes
- Used by rendering system for per-vertex normal transformations

Sources: [src/scene/graph-node.js:349-364]()

---

## Integration with Components

The transform system is tightly integrated with the component system, particularly for physics and rendering.

### Physics Component Synchronization

Physics components (`RigidBodyComponent`, `CollisionComponent`) synchronize with the transform system:

```mermaid
sequenceDiagram
    participant Entity
    participant GraphNode as "GraphNode Transform"
    participant RigidBody as "RigidBodyComponent"
    participant Ammo as "Ammo.js Physics"
    
    Note over Entity,Ammo: Entity Movement (Manual)
    Entity->>GraphNode: setPosition(x, y, z)
    GraphNode->>GraphNode: Update localTransform
    RigidBody->>GraphNode: Read transform in update()
    RigidBody->>Ammo: Set btRigidBody transform
    
    Note over Entity,Ammo: Physics Simulation (Automatic)
    Ammo->>Ammo: Physics step
    Ammo->>RigidBody: Body moved by forces
    RigidBody->>RigidBody: Read Ammo body transform
    RigidBody->>GraphNode: setPosition(), setRotation()
    GraphNode->>GraphNode: Update localTransform
```

**Key synchronization points**:
- **Kinematic bodies**: Transform changes propagate to physics engine
- **Dynamic bodies**: Physics engine updates entity transforms
- **Teleportation**: `teleport()` method for instant repositioning
- **Transform offsets**: `linearOffset` and `angularOffset` for collision shapes

Sources: [src/framework/components/rigid-body/component.js:596-751](), [src/framework/components/collision/component.js:232-269]()

### Collision Shape Transforms

Collision shapes can have local offsets from the entity transform:

```javascript
entity.collision.linearOffset = new Vec3(0, 1, 0);   // Position offset
entity.collision.angularOffset = new Quat();         // Rotation offset
```

The collision system calculates the final shape transform:

```javascript
// From collision component
getShapePosition() {
    return this.entity.getPosition().add(this.linearOffset);
}

getShapeRotation() {
    return this.entity.getRotation().mul(this.angularOffset);
}
```

Sources: [src/framework/components/collision/component.js:485-528]()

### Component Update Order

Components have an `order` property that determines initialization/update sequence:

```javascript
RigidBodyComponent.order = -1;  // Updated before other components
```

This ensures physics transforms are synchronized before rendering or other systems read them.

Sources: [src/framework/components/rigid-body/component.js:129](), [src/framework/entity.js:33-45]()

---

## Transform System Summary

### Core Transform Flow

```mermaid
graph LR
    subgraph "User API"
        U1["setLocalPosition()<br/>setLocalRotation()<br/>setLocalScale()"]
        U2["setPosition()<br/>setRotation()<br/>setEulerAngles()"]
    end
    
    subgraph "Internal State"
        L["localPosition<br/>localRotation<br/>localScale"]
        LM["localTransform<br/>(Mat4)"]
        WM["worldTransform<br/>(Mat4)"]
        DF["Dirty Flags<br/>(_dirtyLocal<br/>_dirtyWorld)"]
    end
    
    subgraph "Derived Properties"
        W["position<br/>rotation<br/>eulerAngles"]
        AX["right<br/>up<br/>forward"]
        NM["normalMatrix<br/>(Mat3)"]
    end
    
    U1 -->|"direct"| L
    U2 -->|"inverse calc"| L
    L -->|"_dirtifyLocal()"| DF
    DF -->|"when accessed"| LM
    LM -->|"parent.wtm ×"| WM
    WM -->|"extract"| W
    WM -->|"normalize"| AX
    WM -->|"inverse-transpose"| NM
```

Sources: [src/scene/graph-node.js:1-1845]()

### Key Takeaways

1. **Hierarchy**: Nodes form a tree with parent-child relationships
2. **Dual Space**: Transforms exist in both local (parent-relative) and world (absolute) space
3. **Lazy Evaluation**: Matrix calculations deferred until needed via dirty flags
4. **Propagation**: Changes cascade down hierarchy efficiently
5. **Optimization**: Frozen nodes, scale compensation, and caching for performance
6. **Integration**: Tight coupling with physics, rendering, and component systems

Sources: [src/scene/graph-node.js:88-112](), [src/framework/entity.js:69-81]()

---

# Page: Entity-Component System

# Entity-Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/collision/component.js
- src/framework/components/collision/data.js
- src/framework/components/collision/system.js
- src/framework/components/collision/trigger.js
- src/framework/components/component.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/framework/components/rigid-body/component.js
- src/framework/components/rigid-body/system.js
- src/framework/components/system.js
- src/framework/entity.js
- src/scene/camera.js
- src/scene/graph-node.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



## Purpose and Scope

This document describes the Entity-Component System (ECS) architecture in the PlayCanvas Engine. It covers the core classes (`Entity`, `Component`, `ComponentSystem`), their relationships, component lifecycle, and how components coordinate to provide functionality. For information about the scene graph hierarchy and transforms, see [Scene Graph and Transforms](#2.2). For asset loading and management, see [Asset Management](#2.4).

---

## Core Architecture

The PlayCanvas ECS follows a classical entity-component pattern where:

- **Entity**: A container that exists in the scene hierarchy
- **Component**: A data and behavior module attached to an entity
- **ComponentSystem**: A manager that handles all components of a specific type

### Class Hierarchy

**Diagram: Core ECS Class Structure**

```mermaid
classDiagram
    class GraphNode {
        +Vec3 localPosition
        +Quat localRotation
        +Vec3 localScale
        +GraphNode _parent
        +GraphNode[] _children
        +boolean _enabled
        +addChild(child)
        +removeChild(child)
    }
    
    class Entity {
        +Object~string,Component~ c
        +AppBase _app
        +boolean _destroying
        +string _guid
        +addComponent(type, data)
        +removeComponent(type)
        +findComponent(type)
        +destroy()
    }
    
    class Component {
        +ComponentSystem system
        +Entity entity
        +boolean enabled
        +onEnable()
        +onDisable()
        +onRemove()
    }
    
    class ComponentSystem {
        +string id
        +AppBase app
        +Object store
        +Constructor ComponentType
        +Constructor DataType
        +string[] schema
        +initializeComponentData(component, data, properties)
        +cloneComponent(entity, clone)
        +onUpdate(dt)
        +onPostUpdate(dt)
    }
    
    class ModelComponent {
        +Model _model
        +string _type
        +Material _material
        +number[] _layers
        +number _batchGroupId
        +BoundingBox _customAabb
    }
    
    class CameraComponent {
        +Camera _camera
        +number _priority
        +PostEffectQueue _postEffects
        +boolean _renderSceneDepthMap
        +boolean _renderSceneColorMap
    }
    
    class ModelComponentSystem {
        +Material defaultMaterial
    }
    
    class CameraComponentSystem {
        +CameraComponent[] cameras
    }
    
    GraphNode <|-- Entity
    Component <|-- ModelComponent
    Component <|-- CameraComponent
    ComponentSystem <|-- ModelComponentSystem
    ComponentSystem <|-- CameraComponentSystem
    
    Entity "1" --> "*" Component : c[type]
    Component "*" --> "1" ComponentSystem : managed by
    Component "1" --> "1" Entity : entity
```

Sources: [src/framework/entity.js:264-273](), [src/framework/components/component.js:14-23](), [src/framework/components/system.js:17-38](), [src/framework/components/model/component.js:53-158](), [src/framework/components/camera/component.js:66-142]()

---

## Entity Class

The `Entity` class extends `GraphNode` and serves as the primary container for game objects. Each entity can have multiple components attached, providing different capabilities.

### Key Properties and Methods

| Property/Method | Type | Description |
|----------------|------|-------------|
| `addComponent(type, data)` | Method | Adds a component of the specified type to the entity |
| `removeComponent(type)` | Method | Removes a component of the specified type |
| `findComponent(type)` | Component | Returns the component of the specified type |
| `enabled` | boolean | Controls whether the entity and its components are active |
| `model` | ModelComponent | Direct accessor for ModelComponent (if attached) |
| `camera` | CameraComponent | Direct accessor for CameraComponent (if attached) |
| `light` | LightComponent | Direct accessor for LightComponent (if attached) |
| `script` | ScriptComponent | Direct accessor for ScriptComponent (if attached) |

### Entity Creation and Component Addition

Entities store components in the `c` object (line 267 of [src/framework/entity.js:267]()), keyed by component type name. Direct property accessors (e.g., `entity.model`) are defined for common component types.

```javascript
// Creating an entity and adding components
const entity = new pc.Entity();
entity.addComponent('model', {
    type: 'box'
});
entity.addComponent('script');

// Components stored in entity.c object
console.log(entity.c); // { model: ModelComponent, script: ScriptComponent }

// Direct component access via property
entity.model.type = 'sphere';

// Also accessible via c object
entity.c.model.type = 'sphere';
```

Sources: [src/framework/entity.js:267](), [src/framework/entity.js:242-287]()

### Entity Hierarchy

Entities inherit the scene graph capabilities from `GraphNode`, allowing parent-child relationships that affect transforms and enabled state propagation:

```mermaid
graph TB
    Root["Root Entity"]
    Player["Player Entity<br/>(model, script, rigidbody)"]
    Camera["Camera Entity<br/>(camera)"]
    Weapon["Weapon Entity<br/>(model)"]
    Light["Light Entity<br/>(light)"]
    
    Root --> Player
    Root --> Camera
    Player --> Weapon
    Root --> Light
    
    style Root fill:#f9f9f9
    style Player fill:#f9f9f9
    style Camera fill:#f9f9f9
```

Sources: [src/framework/entity.js:81-867](), [src/scene/graph-node.js:89-112]()

---

## Component Class

The `Component` class is the abstract base class for all components. Components provide specific functionality to entities and are managed by their corresponding `ComponentSystem`.

### Component Base Structure

| Member | Type | Description |
|--------|------|-------------|
| `system` | ComponentSystem | Reference to the system that manages this component |
| `entity` | Entity | Reference to the entity this component is attached to |
| `enabled` | boolean | Whether the component is currently active |
| `data` | Object | Component-specific data storage |

### Component Lifecycle Methods

Components can implement lifecycle hooks that are called by the system:

```mermaid
stateDiagram-v2
    [*] --> Created: addComponent()
    Created --> Initialized: initializeComponentData()
    Initialized --> Disabled: enabled=false
    Initialized --> Enabled: enabled=true
    Disabled --> Enabled: enabled=true
    Enabled --> Disabled: enabled=false
    Enabled --> Destroyed: removeComponent()
    Disabled --> Destroyed: removeComponent()
    Destroyed --> [*]
    
    Initialized: onInitialize()
    Enabled: onEnable()
    Disabled: onDisable()
    Destroyed: onRemove()
```

Sources: [src/framework/components/component.js:1-150]()

---

## ComponentSystem Class

`ComponentSystem` is the base class for all component system implementations. Each system manages all components of a specific type and handles their lifecycle, updates, and coordination.

### ComponentSystem Responsibilities

```mermaid
graph LR
    subgraph "ComponentSystem"
        Register["Component<br/>Registration"]
        Lifecycle["Lifecycle<br/>Management"]
        Update["Update Loop"]
        Storage["Data Storage"]
    end
    
    subgraph "Operations"
        Init["initializeComponentData()"]
        Clone["cloneComponent()"]
        OnUpdate["onUpdate()"]
        OnPostUpdate["onPostUpdate()"]
    end
    
    Register --> Init
    Lifecycle --> Init
    Update --> OnUpdate
    Update --> OnPostUpdate
    Storage --> Data["Component Data<br/>Dictionary"]
```

### System Registration

Component systems are registered with the application during initialization. The `Application` class (not `AppBase`) automatically registers all built-in systems via `addComponentSystems()` and `addResourceHandles()`:

**Diagram: System Registration Flow**

```mermaid
sequenceDiagram
    participant User
    participant App as Application
    participant AppOpt as AppOptions
    participant AppBase as AppBase
    
    User->>App: new Application(canvas, options)
    App->>App: addComponentSystems(appOptions)
    Note over App: Set appOptions.componentSystems<br/>to array of system constructors
    App->>App: addResourceHandles(appOptions)
    Note over App: Set appOptions.resourceHandlers<br/>to array of handler constructors
    App->>AppBase: this.init(appOptions)
    AppBase->>AppBase: Register each system:<br/>app.systems.add(system)
    Note over AppBase: Systems stored in<br/>app.systems[id]
```

The system registration order matters for dependency management. Physics systems are registered before rendering systems.

Sources: [src/framework/application.js:122-147](), [src/framework/application.js:162-188](), [src/framework/application.js:190-218]()

### System Initialization Order

The `Application.addComponentSystems()` method defines the exact registration order. Physics systems must be registered before rendering systems because rendering components may need to query physics state.

| Order | System | Purpose |
|-------|--------|---------|
| 1 | `RigidBodyComponentSystem` | Physics bodies |
| 2 | `CollisionComponentSystem` | Collision shapes (depends on RigidBody) |
| 3 | `JointComponentSystem` | Physics constraints |
| 4 | `AnimationComponentSystem` | Legacy animation system |
| 5 | `AnimComponentSystem` | Modern animation system |
| 6 | `ModelComponentSystem` | 3D model rendering |
| 7 | `RenderComponentSystem` | Generic mesh rendering |
| 8 | `CameraComponentSystem` | Viewpoint definition |
| 9 | `LightComponentSystem` | Scene lighting |
| 10 | `ScriptComponentSystem` | User scripts |
| 11 | `SoundComponentSystem` | Audio playback |
| 12 | `AudioListenerComponentSystem` | Audio receiver |
| 13 | `ParticleSystemComponentSystem` | Particle effects |
| 14 | `ScreenComponentSystem` | UI screen containers |
| 15 | `ElementComponentSystem` | UI elements |
| 16 | `ButtonComponentSystem` | UI buttons |
| 17 | `ScrollViewComponentSystem` | UI scroll views |
| 18 | `ScrollbarComponentSystem` | UI scrollbars |
| 19 | `SpriteComponentSystem` | 2D sprite rendering |
| 20 | `LayoutGroupComponentSystem` | UI layout management |
| 21 | `LayoutChildComponentSystem` | UI layout child settings |
| 22 | `ZoneComponentSystem` | Spatial zones |
| 23 | `GSplatComponentSystem` | Gaussian splatting |

Sources: [src/framework/application.js:162-188]()

---

## Component Lifecycle

Components follow a well-defined lifecycle from creation to destruction, managed by their respective systems.

### Lifecycle Stages

#### 1. Component Addition

When `entity.addComponent(type, data)` is called:

**Diagram: Component Addition Flow**

```mermaid
graph TD
    Start["addComponent(type, data)"] --> GetSystem["app.systems[type]<br/>Get ComponentSystem"]
    GetSystem --> CreateComp["system.addComponent(entity, data)"]
    CreateComp --> CreateData["new ComponentData()"]
    CreateData --> InitData["system.initializeComponentData<br/>(component, data, properties)"]
    InitData --> StoreEntity["entity.c[type] = component<br/>entity[type] = component"]
    StoreEntity --> StoreSystem["system.store[guid] = record"]
    StoreSystem --> CheckEnabled["if entity.enabled &&<br/>component.enabled"]
    CheckEnabled -->|true| OnEnable["component.onEnable()"]
    CheckEnabled -->|false| End
    OnEnable --> End["Return component"]
```

The component is stored both in `entity.c[type]` and as a direct property `entity[type]` for convenience. The system also stores a record in `system.store[entity._guid]` containing the entity, component, and data.

Sources: [src/framework/entity.js:242-287](), [src/framework/components/system.js:57-100]()

#### 2. Enable/Disable

Components can be enabled or disabled, affecting their participation in system updates:

| State Change | Trigger | Callback |
|-------------|---------|----------|
| Disabled → Enabled | `component.enabled = true` | `onEnable()` |
| Enabled → Disabled | `component.enabled = false` | `onDisable()` |

Enabling/disabling an entity propagates to all its components:

```mermaid
graph TD
    SetEnabled["entity.enabled = value"] --> PropagateEntity["Update entity._enabledInHierarchy"]
    PropagateEntity --> NotifyComps["Notify all components"]
    NotifyComps --> CompA["Component A<br/>onEnable/onDisable"]
    NotifyComps --> CompB["Component B<br/>onEnable/onDisable"]
    NotifyComps --> CompC["Component C<br/>onEnable/onDisable"]
    PropagateEntity --> PropagateChildren["Propagate to children"]
```

Sources: [src/framework/entity.js:446-485](), [src/scene/graph-node.js:373-395]()

#### 3. Component Removal

When `entity.removeComponent(type)` is called:

1. `onDisable()` is called if the component was enabled
2. `onRemove()` is called for cleanup
3. Component is removed from the entity
4. Component data is destroyed by the system

Sources: [src/framework/entity.js:308-336]()

---

## Built-in Component Systems

The PlayCanvas Engine provides a comprehensive set of built-in component systems. Each system is registered in a specific order during application initialization.

### Component System Overview

```mermaid
graph TB
    subgraph Physics["Physics Components"]
        RigidBody["RigidBodyComponentSystem"]
        Collision["CollisionComponentSystem"]
        Joint["JointComponentSystem"]
    end
    
    subgraph Rendering["Rendering Components"]
        Model["ModelComponentSystem"]
        Render["RenderComponentSystem"]
        Camera["CameraComponentSystem"]
        Light["LightComponentSystem"]
        Particle["ParticleSystemComponentSystem"]
        GSplat["GSplatComponentSystem"]
    end
    
    subgraph Animation["Animation Components"]
        Anim["AnimComponentSystem"]
        Animation["AnimationComponentSystem"]
    end
    
    subgraph UI["UI Components"]
        Screen["ScreenComponentSystem"]
        Element["ElementComponentSystem"]
        Button["ButtonComponentSystem"]
        ScrollView["ScrollViewComponentSystem"]
        Scrollbar["ScrollbarComponentSystem"]
        LayoutGroup["LayoutGroupComponentSystem"]
        LayoutChild["LayoutChildComponentSystem"]
    end
    
    subgraph Other["Other Components"]
        Script["ScriptComponentSystem"]
        Sound["SoundComponentSystem"]
        AudioListener["AudioListenerComponentSystem"]
        Sprite["SpriteComponentSystem"]
        Zone["ZoneComponentSystem"]
    end
```

### System-Component Mapping

| System Class | Component Class | Primary Purpose |
|--------------|-----------------|-----------------|
| `ModelComponentSystem` | `ModelComponent` | Renders 3D models and primitives |
| `CameraComponentSystem` | `CameraComponent` | Defines viewpoint for rendering |
| `LightComponentSystem` | `LightComponent` | Illuminates the scene |
| `ScriptComponentSystem` | `ScriptComponent` | Executes user scripts |
| `RigidBodyComponentSystem` | `RigidBodyComponent` | Physics simulation |
| `CollisionComponentSystem` | `CollisionComponent` | Collision detection |
| `ParticleSystemComponentSystem` | `ParticleSystemComponent` | Particle effects |
| `ScreenComponentSystem` | `ScreenComponent` | UI screen management |
| `ElementComponentSystem` | `ElementComponent` | UI element rendering |

Sources: [src/framework/application.js:162-188]()

---

## Component System Updates

Component systems participate in the application's main update loop. Systems can implement update methods that are called each frame.

### Update Loop Flow

```mermaid
sequenceDiagram
    participant App as AppBase
    participant Fixed as Fixed Update
    participant Frame as Frame Update
    participant Post as Post Update
    participant Systems as ComponentSystems
    
    App->>Fixed: fixedUpdate (dt)
    Fixed->>Systems: onFixedUpdate(dt)
    Note over Systems: Physics updates
    
    App->>Frame: update (dt)
    Frame->>Systems: onUpdate(dt)
    Note over Systems: Logic updates
    
    App->>Post: postUpdate (dt)
    Post->>Systems: onPostUpdate(dt)
    Note over Systems: Late updates, cleanup
```

### System Update Methods

| Method | When Called | Common Uses |
|--------|-------------|-------------|
| `onFixedUpdate(dt)` | Fixed timestep intervals | Physics simulation |
| `onUpdate(dt)` | Every frame | General logic updates |
| `onPostUpdate(dt)` | After all updates | Finalization, camera following |

For example, `ModelComponentSystem` uses these to manage batch groups:

[src/framework/components/model/system.js:120-147]()

Sources: [src/framework/app-base.js](), [src/framework/components/system.js:187-234]()

---

## Component Data Storage

Each component system maintains a data store that maps entity GUIDs to component data. This separation allows the system to manage component state independently of the entity.

### Data Store Structure

Each `ComponentSystem` maintains a `store` object (plain JavaScript object, not a Map) that maps entity GUIDs to component records. This allows the system to manage component data independently of entities.

**Diagram: Component Data Storage**

```mermaid
graph LR
    subgraph System["ComponentSystem"]
        Store["store: Object"]
    end
    
    subgraph Record1["Record (guid1)"]
        E1["entity: Entity"]
        D1["data: ComponentData"]
        C1["component: Component"]
    end
    
    subgraph Record2["Record (guid2)"]
        E2["entity: Entity"]
        D2["data: ComponentData"]
        C2["component: Component"]
    end
    
    Store -->|"entity._guid"| Record1
    Store -->|"entity._guid"| Record2
```

### Accessing Component Data

```javascript
// System stores component by entity GUID
const guid = entity.getGuid();
const record = system.store[guid];
const data = record.data;
const component = record.component;

// Example: ModelComponentSystem accessing its own store
const modelSystem = app.systems.model;
const record = modelSystem.store[entity.getGuid()];
console.log(record.component.type); // 'box', 'sphere', etc.
```

Sources: [src/framework/components/system.js:32-38](), [src/framework/components/system.js:57-100]()

---

## Component Communication

Components communicate primarily through:

1. **Direct References**: Components can access other components on the same entity
2. **Events**: Entity and component events for loose coupling
3. **Script Attributes**: ScriptComponent provides attribute system for cross-component communication

### Event-Based Communication

```mermaid
sequenceDiagram
    participant EntityA as Entity A
    participant CompA as Component A
    participant EntityB as Entity B
    participant CompB as Component B
    
    CompA->>EntityA: fire('custom-event', data)
    EntityA->>EntityA: Trigger handlers
    
    Note over CompB: Earlier registered:<br/>entityB.on('custom-event', handler)
    
    EntityA->>EntityB: Event propagation (if needed)
    EntityB->>CompB: Handler invoked
    CompB->>CompB: Process event data
```

### Common Event Patterns

| Event Source | Event Name | Purpose |
|-------------|------------|---------|
| Entity | `'destroy'` | Entity is being destroyed |
| Entity | `'insert'` | Entity added to hierarchy |
| Entity | `'remove'` | Entity removed from hierarchy |
| ModelComponent | `'set:model'` | Model asset changed |
| CameraComponent | `'set:priority'` | Camera priority changed |

Sources: [src/framework/entity.js:81-92](), [src/framework/components/model/component.js:189-192]()

---

## Practical Usage Examples

### Creating an Entity with Multiple Components

```javascript
// Create entity
const entity = new pc.Entity('Player');

// Add model component
entity.addComponent('model', {
    type: 'capsule',
    castShadows: true,
    layers: [LAYERID_WORLD]
});

// Add script component
entity.addComponent('script');
entity.script.create('playerController', {
    attributes: {
        speed: 5
    }
});

// Add rigid body component (requires collision component)
entity.addComponent('rigidbody', {
    type: 'dynamic',
    mass: 1,
    linearDamping: 0.5,
    angularDamping: 0.5
});

// Add collision component (defines physics shape)
entity.addComponent('collision', {
    type: 'capsule',
    radius: 0.5,
    height: 2
});

// Add to scene hierarchy
app.root.addChild(entity);

// Components are now accessible via entity.c or direct properties
console.log(entity.c.model === entity.model); // true
console.log(entity.c.rigidbody === entity.rigidbody); // true
```

Sources: [src/framework/entity.js:242-287](), [src/framework/components/model/component.js:1-53](), [src/framework/components/rigid-body/component.js:1-68]()

### Component Interaction Example

**Diagram: Component Dependencies in Player Entity**

```mermaid
graph TB
    Entity["Player Entity<br/>(GraphNode transform)"]
    
    Script["ScriptComponent<br/>entity.script"]
    Model["ModelComponent<br/>entity.model<br/>_model: Model<br/>_layers: number[]"]
    RigidBody["RigidBodyComponent<br/>entity.rigidbody<br/>_body: Ammo.btRigidBody"]
    Collision["CollisionComponent<br/>entity.collision<br/>data.shape: Ammo.btCollisionShape"]
    
    Entity -->|"entity.c['script']"| Script
    Entity -->|"entity.c['model']"| Model
    Entity -->|"entity.c['rigidbody']"| RigidBody
    Entity -->|"entity.c['collision']"| Collision
    
    Script -->|"entity.rigidbody.applyForce()"| RigidBody
    Script -->|"entity.model.meshInstances"| Model
    RigidBody -->|"Reads shape from"| Collision
    RigidBody -->|"Syncs transform to"| Entity
    Model -->|"World transform from"| Entity
```

Sources: [src/framework/entity.js:267](), [src/framework/components/model/component.js:53-100](), [src/framework/components/rigid-body/component.js:68-150](), [src/framework/components/collision/component.js:1-53]()

### Accessing Components from Scripts

```javascript
// In a script component
var PlayerController = pc.createScript('playerController');

PlayerController.prototype.initialize = function() {
    // Access other components on same entity
    this.model = this.entity.model;
    this.rigidbody = this.entity.rigidbody;
    
    // Find component on another entity
    this.camera = this.app.root.findByName('Camera').camera;
};

PlayerController.prototype.update = function(dt) {
    // Use components
    if (this.rigidbody) {
        // Apply physics forces
        this.rigidbody.applyForce(0, 10, 0);
    }
    
    if (this.model) {
        // Modify rendering
        this.model.material.emissive.set(1, 0, 0);
    }
};
```

---

## Component System Extension

Custom component systems can be created by extending the `ComponentSystem` class. This allows developers to implement domain-specific functionality following the ECS pattern.

### Custom System Structure

```mermaid
classDiagram
    class ComponentSystem {
        <<abstract>>
        +initializeComponentData()
        +onUpdate()
        +onRemove()
    }
    
    class CustomSystem {
        +initializeComponentData()
        +onUpdate()
        +customMethod()
    }
    
    class CustomComponent {
        +customProperty
        +customMethod()
    }
    
    ComponentSystem <|-- CustomSystem
    Component <|-- CustomComponent
    CustomSystem "1" --> "*" CustomComponent : manages
```

### Registration Process

```javascript
// Define custom component system
class CustomComponentSystem extends pc.ComponentSystem {
    constructor(app) {
        super(app);
        this.id = 'custom';
        this.ComponentType = CustomComponent;
        this.DataType = CustomComponentData;
    }
    
    initializeComponentData(component, data, properties) {
        super.initializeComponentData(component, data, properties);
        // Custom initialization
    }
}

// Register with app
app.systems.add(new CustomComponentSystem(app));
```

Sources: [src/framework/components/system.js:1-250]()

---

## Performance Considerations

### Component Pooling

Some systems use object pooling to reduce garbage collection overhead. For example, `RigidBodyComponentSystem` pools `RaycastResult` objects:

[src/framework/components/rigid-body/system.js:1-20]()

### Batching

The `ModelComponentSystem` supports batch groups for reducing draw calls. Components with the same `batchGroupId` can be combined into a single draw call if they share materials and other properties.

**Diagram: Batch Group System**

```mermaid
graph LR
    Entity1["Entity 1<br/>model.batchGroupId = 0"] --> Batcher["app.batcher<br/>BatchManager"]
    Entity2["Entity 2<br/>model.batchGroupId = 0"] --> Batcher
    Entity3["Entity 3<br/>model.batchGroupId = 0"] --> Batcher
    
    Batcher --> BatchGroup["BatchGroup(0)<br/>BATCH_GROUP_MODEL"]
    BatchGroup --> SingleDrawCall["Single Draw Call"]
```

Components set `_batchGroupId` to enable batching. When set, the system calls `app.batcher.insert()` to add the entity to the batch group:

```javascript
set batchGroupId(value) {
    if (this._batchGroupId === value) return;
    
    if (this.entity.enabled && this._batchGroupId >= 0) {
        this.system.app.batcher?.remove(BatchGroup.MODEL, this.batchGroupId, this.entity);
    }
    if (this.entity.enabled && value >= 0) {
        this.system.app.batcher?.insert(BatchGroup.MODEL, value, this.entity);
    }
    
    this._batchGroupId = value;
}
```

Sources: [src/framework/components/model/component.js:646-662]()

### System Update Optimization

Systems can skip updates for disabled components by checking the `enabled` flag before processing:

```javascript
onUpdate(dt) {
    const components = this.store;
    for (let id in components) {
        const component = components[id].component;
        if (component.enabled) {
            // Update only enabled components
        }
    }
}
```

Sources: [src/framework/components/system.js:187-234]()

---

## Summary

The PlayCanvas Entity-Component System provides:

- **Modular Design**: Entities gain functionality by attaching components
- **Separation of Concerns**: Systems manage lifecycle and logic for component types
- **Flexible Composition**: Any combination of components can be attached to entities
- **Hierarchical Structure**: Entities inherit transform and enabled state through the scene graph
- **Event-Driven Communication**: Components communicate via events and direct references
- **Performance**: Built-in optimizations like pooling and batching

This architecture allows for clean separation of rendering, physics, scripting, and other subsystems while maintaining efficient update loops and memory usage.

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



The asset management system provides centralized loading, caching, and lifecycle management for external resources. The system consists of three primary classes:

- `AssetRegistry` - Central repository managing all assets
- `Asset` - Metadata and state for individual assets
- `ResourceLoader` - Coordinates type-specific resource handlers

Components reference assets through `AssetReference` wrappers that handle load/unload events. See [Entity-Component System](#2.3) for component integration.

---

## Core Architecture

The asset management system consists of several interconnected components that work together to load and manage resources:

**Asset System Architecture**

```mermaid
graph TB
    AppBase["AppBase"]
    AssetRegistry["AssetRegistry"]
    BundleRegistry["BundleRegistry"]
    
    Asset["Asset"]
    AssetFile["AssetFile"]
    Tags["Tags"]
    
    ResourceLoader["ResourceLoader"]
    ResourceHandler["ResourceHandler<br/>(base class)"]
    TextureHandler["TextureHandler"]
    ModelHandler["ModelHandler"]
    ContainerHandler["ContainerHandler"]
    BundleHandler["BundleHandler"]
    
    idToAsset["_idToAsset<br/>Map&lt;number,Asset&gt;"]
    urlToAsset["_urlToAsset<br/>Map&lt;string,Asset&gt;"]
    nameToAsset["_nameToAsset<br/>Map&lt;string,Set&lt;Asset&gt;&gt;"]
    tagsCache["_tags<br/>TagsCache"]
    
    AppBase --> AssetRegistry
    AppBase --> BundleRegistry
    AssetRegistry --> Asset
    AssetRegistry --> ResourceLoader
    AssetRegistry --> idToAsset
    AssetRegistry --> urlToAsset
    AssetRegistry --> nameToAsset
    AssetRegistry --> tagsCache
    
    Asset --> AssetFile
    Asset --> Tags
    
    ResourceLoader --> ResourceHandler
    ResourceHandler --> TextureHandler
    ResourceHandler --> ModelHandler
    ResourceHandler --> ContainerHandler
    ResourceHandler --> BundleHandler
    
    BundleRegistry --> BundleHandler
```

**Sources:** [src/framework/asset/asset-registry.js:163-213](), [src/framework/asset/asset.js:146-233](), [src/framework/app-base.js:337-556](), [src/framework/handlers/loader.js]()

---

## AssetRegistry Class

The `AssetRegistry` is the central container for all assets in an application. It maintains multiple indexes for efficient asset lookup and manages the loading lifecycle.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `_assets` | `Set<Asset>` | Master set of all registered assets |
| `_idToAsset` | `Map<number, Asset>` | Index for lookup by asset ID |
| `_urlToAsset` | `Map<string, Asset>` | Index for lookup by file URL |
| `_nameToAsset` | `Map<string, Set<Asset>>` | Index for lookup by name (multiple assets can share names) |
| `_tags` | `TagsCache` | Tag-based lookup system |
| `_loader` | `ResourceLoader` | The resource loader instance |
| `prefix` | `string\|null` | URL prefix added to all asset requests |
| `bundles` | `BundleRegistry\|null` | Reference to bundle registry |

**Sources:** [src/framework/asset/asset-registry.js:163-213]()

### Core Methods

```mermaid
graph LR
    ADD["add(asset)"]
    REMOVE["remove(asset)"]
    LOAD["load(asset, options)"]
    GET["get(id)"]
    GETBYURL["getByUrl(url)"]
    LIST["list(filters)"]
    FIND["find(name, type)"]
    FINDALL["findAll(name, type)"]
    FINDBYTAG["findByTag(...tags)"]
    
    ADD --> IDMAP["Update _idToAsset"]
    ADD --> URLMAP["Update _urlToAsset"]
    ADD --> NAMEMAP["Update _nameToAsset"]
    ADD --> TAGCACHE["Update _tags"]
    ADD --> PRELOAD["Auto-load if preload=true"]
    
    LOAD --> LOADER["ResourceLoader.load()"]
```

**Sources:** [src/framework/asset/asset-registry.js:242-403]()

### Asset Retrieval

The registry maintains multiple indexes for efficient lookup:

| Method | Return Type | Source Index | Performance |
|--------|-------------|--------------|-------------|
| `get(id)` | `Asset\|undefined` | `_idToAsset` | O(1) |
| `getByUrl(url)` | `Asset\|undefined` | `_urlToAsset` | O(1) |
| `find(name, type)` | `Asset\|undefined` | `_nameToAsset` | O(n) within name set |
| `findAll(name, type)` | `Asset[]` | `_nameToAsset` | O(n) within name set |
| `findByTag(...tags)` | `Asset[]` | `_tags` (TagsCache) | O(n) per tag |
| `list(filters)` | `Asset[]` | `_assets` | O(n) full scan |

**Sources:** [src/framework/asset/asset-registry.js:342-477]()

---

## Asset Class

The `Asset` class represents a single asset and contains metadata, loading state, and the loaded resource.

### Asset Structure

```mermaid
graph TB
    ASSET["Asset"]
    
    subgraph "Core Properties"
        ID["id: number"]
        NAME["name: string"]
        TYPE["type: string"]
        REGISTRY["registry: AssetRegistry"]
    end
    
    subgraph "File Information"
        FILE["file: AssetFile"]
        URL["url: string"]
        FILENAME["filename: string"]
        HASH["hash: string"]
        SIZE["size: number"]
    end
    
    subgraph "Data & Options"
        DATA["data: object"]
        OPTIONS["options: object"]
    end
    
    subgraph "Loading State"
        LOADING["loading: boolean"]
        LOADED["loaded: boolean"]
        RESOURCE["resource: object"]
        RESOURCES["resources: object[]"]
    end
    
    subgraph "Metadata"
        TAGS["tags: Tags"]
        PRELOAD["preload: boolean"]
        I18N["_i18n: object"]
    end
    
    ASSET --> ID
    ASSET --> NAME
    ASSET --> TYPE
    ASSET --> REGISTRY
    ASSET --> FILE
    FILE --> URL
    FILE --> FILENAME
    FILE --> HASH
    FILE --> SIZE
    ASSET --> DATA
    ASSET --> OPTIONS
    ASSET --> LOADING
    ASSET --> LOADED
    ASSET --> RESOURCE
    ASSET --> RESOURCES
    ASSET --> TAGS
    ASSET --> PRELOAD
    ASSET --> I18N
```

**Sources:** [src/framework/asset/asset.js:146-233]()

### Asset Types

The engine supports the following asset types, defined as string constants:

| Type | Description | Handler |
|------|-------------|---------|
| `"animation"` | Animation clips | AnimationHandler |
| `"audio"` | Sound files | AudioHandler |
| `"binary"` | Raw binary data | BinaryHandler |
| `"bundle"` | Asset bundles | BundleHandler |
| `"container"` | GLB/GLTF models | ContainerHandler |
| `"css"` | Stylesheets | CssHandler |
| `"cubemap"` | Cubemap textures | CubemapHandler |
| `"font"` | Font files | FontHandler |
| `"gsplat"` | Gaussian splats | GSplatHandler |
| `"html"` | HTML documents | HtmlHandler |
| `"json"` | JSON data | JsonHandler |
| `"material"` | Material definitions | MaterialHandler |
| `"model"` | Legacy model format | ModelHandler |
| `"render"` | Render assets | RenderHandler |
| `"script"` | Script files | ScriptHandler |
| `"shader"` | Shader definitions | ShaderHandler |
| `"sprite"` | Sprite assets | SpriteHandler |
| `"template"` | Entity templates | TemplateHandler |
| `"text"` | Text files | TextHandler |
| `"texture"` | Image textures | TextureHandler |
| `"textureatlas"` | Texture atlases | TextureAtlasHandler |

**Sources:** [src/framework/asset/asset.js:222](), [src/index.js:358-390]()

---

## Asset Loading Flow

The asset loading process involves multiple stages and several classes working together:

```mermaid
sequenceDiagram
    participant App as Application
    participant Registry as AssetRegistry
    participant Asset as Asset
    participant Loader as ResourceLoader
    participant Handler as ResourceHandler
    participant Device as GraphicsDevice
    
    App->>Registry: add(asset)
    Registry->>Registry: Update indexes
    Registry->>Asset: Set registry reference
    
    alt preload === true
        Registry->>Registry: load(asset)
    end
    
    App->>Registry: load(asset)
    Registry->>Asset: Check loading/loaded state
    
    alt not loading and not loaded
        Asset->>Asset: Set loading = true
        Registry->>Loader: load(asset, options)
        Loader->>Handler: load(url, callback)
        Handler->>Handler: Fetch resource data
        Handler->>Device: Create GPU resources
        Handler-->>Loader: resource
        Loader->>Registry: patch(asset, registry)
        Loader->>Asset: Set resource
        Asset->>Asset: Set loaded = true
        Asset->>Asset: Set loading = false
        Asset->>Asset: Fire 'load' event
        Registry->>Registry: Fire 'load' event
        Registry->>Registry: Fire 'load:[id]' event
        Registry->>Registry: Fire 'load:url:[url]' event
    end
```

**Sources:** [src/framework/asset/asset-registry.js:397-451]()

### Loading Options

The `load(asset, options)` method in [src/framework/asset/asset-registry.js:398-513]() accepts:

| Option | Type | Description |
|--------|------|-------------|
| `bundlesIgnore` | `boolean` | Skip bundle loading, load directly from URL |
| `force` | `boolean` | Bypass `asset.loading` and `asset.loaded` checks |
| `bundlesFilter` | `BundlesFilterCallback` | `(bundles: Asset[]) => Asset` - selects bundle to use |

The method immediately returns if `asset.loading || asset.loaded` unless `options.force` is true. When `force` is used, the asset is reloaded even if already in memory.

**Sources:** [src/framework/asset/asset-registry.js:398-513]()

### URL Resolution

Assets support both absolute and relative URLs. The registry's `prefix` property is prepended to relative URLs:

```mermaid
graph LR
    URL["Asset URL"]
    CHECK{"Is Absolute?"}
    PREFIX["Prepend registry.prefix"]
    FINAL["Final URL"]
    
    URL --> CHECK
    CHECK -->|Yes| FINAL
    CHECK -->|No| PREFIX
    PREFIX --> FINAL
```

**Sources:** [src/framework/asset/asset.js:321-341](), [src/framework/asset/constants.js:1-22]()

---

## ResourceLoader and Handlers

The `ResourceLoader` manages the actual fetching and parsing of asset data. It delegates to type-specific `ResourceHandler` instances.

### Handler Registration

Handlers are registered during application initialization:

```mermaid
graph TB
    APP["AppBase.init()"]
    LOADER["ResourceLoader"]
    
    TEXHANDLER["new TextureHandler(app)"]
    MODELHANDLER["new ModelHandler(app)"]
    SCRIPTHANDLER["new ScriptHandler(app)"]
    AUDIOHANDLER["new AudioHandler(app)"]
    
    APP --> LOADER
    APP --> TEXHANDLER
    APP --> MODELHANDLER
    APP --> SCRIPTHANDLER
    APP --> AUDIOHANDLER
    
    TEXHANDLER --> |"addHandler('texture')"| LOADER
    MODELHANDLER --> |"addHandler('model')"| LOADER
    SCRIPTHANDLER --> |"addHandler('script')"| LOADER
    AUDIOHANDLER --> |"addHandler('audio')"| LOADER
```

**Sources:** [src/framework/app-base.js:557-561]()

### Handler Interface

The `ResourceHandler` base class in [src/framework/handlers/handler.js]() defines the handler interface:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `load` | `(url, callback, asset)` | Fetch and parse resource data |
| `open` | `(url, data, asset)` | Instantiate resource from parsed data |
| `patch` | `(asset, registry)` | Apply runtime updates to loaded resource |
| `handlerType` | Property | String type identifier (e.g., `"texture"`) |

All handlers registered in [src/framework/app-base.js:558-561]():

```javascript
resourceHandlers.forEach((resourceHandler) => {
    const handler = new resourceHandler(this);
    this.loader.addHandler(handler.handlerType, handler);
});
```

**Sources:** [src/framework/handlers/handler.js](), [src/framework/app-base.js:558-561](), [src/index.js:367-377]()

---

## Bundle System

Bundles allow grouping multiple assets into a single compressed archive for efficient batch loading.

### Bundle Architecture

```mermaid
graph TB
    BUNDLEREG["BundleRegistry"]
    BUNDLE["Bundle"]
    BUNDLEASSET["Asset (type: bundle)"]
    ASSET1["Asset 1"]
    ASSET2["Asset 2"]
    ASSET3["Asset 3"]
    
    BUNDLEREG --> BUNDLE
    BUNDLE --> BUNDLEASSET
    BUNDLEASSET --> |"data.assets[]"| ASSET1
    BUNDLEASSET --> |"data.assets[]"| ASSET2
    BUNDLEASSET --> |"data.assets[]"| ASSET3
    
    ASSET1 --> |"file.url"| BUNDLEASSET
    ASSET2 --> |"file.url"| BUNDLEASSET
    ASSET3 --> |"file.url"| BUNDLEASSET
```

**Sources:** [src/framework/app-base.js:505](), [src/framework/app-base.js:553-555]()

### Bundle Loading

When loading an asset that exists in one or more bundles:

1. `ResourceLoader` checks if asset's file URL matches any bundle
2. If `bundlesIgnore` option is false, loads the bundle instead
3. `BundleHandler` unpacks the bundle and makes assets available
4. Original asset is loaded from unpacked bundle data
5. `bundlesFilter` callback (if provided) selects which bundle to use

**Sources:** [src/framework/asset/asset-registry.js:397-451]()

---

## Asset Lifecycle and Events

Assets emit events throughout their lifecycle, enabling reactive programming patterns.

### Asset State Diagram

```mermaid
stateDiagram-v2
    [*] --> Created: new Asset()
    Created --> Registered: registry.add()
    Registered --> Loading: registry.load()
    Loading --> Loaded: Resource ready
    Loading --> Error: Load failed
    Loaded --> Unloading: asset.unload()
    Unloading --> Registered: Resource released
    Registered --> Removed: registry.remove()
    Removed --> [*]
    
    Error --> Loading: Retry load
```

**Sources:** [src/framework/asset/asset.js:51-144]()

### Event Types

#### Asset Events

| Event | Parameters | Description |
|-------|------------|-------------|
| `'load'` | `(asset)` | Asset finished loading successfully |
| `'unload'` | `(asset)` | Asset about to unload resource |
| `'remove'` | `(asset)` | Asset removed from registry |
| `'error'` | `(err, asset)` | Error occurred during loading |
| `'change'` | `(asset, property, newValue, oldValue)` | Asset property changed |
| `'progress'` | `(receivedBytes, totalBytes)` | Download progress (GSplat only) |
| `'add:localized'` | `(locale, assetId)` | Localized asset added |
| `'remove:localized'` | `(locale, assetId)` | Localized asset removed |

**Sources:** [src/framework/asset/asset.js:61-144]()

#### Registry Events

| Event | Parameters | Description |
|-------|------------|-------------|
| `'load'` | `(asset)` | Any asset finished loading |
| `'load:[id]'` | `(asset)` | Specific asset finished loading |
| `'load:url:[url]'` | `(asset)` | Asset with URL finished loading |
| `'add'` | `(asset)` | Asset added to registry |
| `'add:[id]'` | `(asset)` | Specific asset added |
| `'add:url:[url]'` | `(asset)` | Asset with URL added |
| `'remove'` | `(asset)` | Asset removed from registry |
| `'remove:[id]'` | `(asset)` | Specific asset removed |
| `'remove:url:[url]'` | `(asset)` | Asset with URL removed |
| `'error'` | `(err, asset)` | Error loading any asset |
| `'error:[id]'` | `(err, asset)` | Error loading specific asset |

**Sources:** [src/framework/asset/asset-registry.js:45-161]()

---

## Preloading and Dependencies

### Preload Flag

Assets with `preload: true` are automatically loaded in [src/framework/asset/asset-registry.js:292-294]():

```javascript
if (asset.preload) {
    this.load(asset);
}
```

The preload flag can be set at construction or modified later. When set to true after construction, the setter in [src/framework/asset/asset.js:431-441]() triggers loading if the asset is registered but not yet loaded:

```javascript
set preload(value) {
    // ... validation ...
    this._preload = value;
    if (this._preload && !this.loaded && !this.loading && this.registry) {
        this.registry.load(this);
    }
}
```

**Sources:** [src/framework/asset/asset-registry.js:292-294](), [src/framework/asset/asset.js:431-441]()

### AssetListLoader

The `AssetListLoader` class provides batch loading with completion callbacks:

```mermaid
graph TB
    LISTLOADER["AssetListLoader"]
    ASSETS["Asset[]"]
    REGISTRY["AssetRegistry"]
    
    LISTLOADER --> |"_assets"| ASSETS
    LISTLOADER --> |"_registry"| REGISTRY
    
    LOAD["load(callback)"]
    READY["ready(callback)"]
    PROGRESS["'progress' event"]
    COMPLETE["'load' event"]
    ERROR["'error' event"]
    
    LISTLOADER --> LOAD
    LISTLOADER --> READY
    LISTLOADER --> PROGRESS
    LISTLOADER --> COMPLETE
    LISTLOADER --> ERROR
```

**Sources:** [src/framework/asset/asset-list-loader.js:1-235]()

### Container Dependencies

Container assets (GLB/GLTF) have special handling for dependencies:

1. JSON-based models detected via `.json` file extension check
2. Loaded via `loadFromUrl()` to ensure dependency loading
3. Dependencies (textures, materials) loaded automatically
4. Original asset loading triggered after dependencies resolve

**Sources:** [src/framework/asset/asset-list-loader.js:112-114](), [src/framework/asset/asset-list-loader.js:144-153]()

---

## Asset References and Localization

### Asset References

Components use `AssetReference` to link to assets, providing automatic event handling:

```mermaid
graph LR
    COMPONENT["Component"]
    ASSETREF["AssetReference"]
    ASSET["Asset"]
    RESOURCE["Resource"]
    
    COMPONENT --> ASSETREF
    ASSETREF --> |"id"| ASSET
    ASSET --> |"resource"| RESOURCE
    
    ASSETREF -.->|"'add' event"| ASSET
    ASSETREF -.->|"'load' event"| ASSET
    ASSETREF -.->|"'remove' event"| ASSET
```

**Sources:** [src/index.js:342]()

### Localization

Assets support localization through the `_i18n` property:

- Maps locale strings to asset IDs: `{ "en-US": 123, "fr-FR": 456 }`
- `getLocalizedAsset(locale)` returns appropriate asset for locale
- Falls back to base locale if specific variant not found
- Events: `'add:localized'` and `'remove:localized'`

**Sources:** [src/framework/asset/asset.js:154-158](), [src/framework/asset/asset.js:543-569]()

---

## Integration with Application

The asset system integrates with the application lifecycle:

```mermaid
graph TB
    APP["AppBase"]
    INIT["init(options)"]
    CONFIGURE["configure(url, callback)"]
    PRELOAD["preload(callback)"]
    
    REGISTRY["AssetRegistry"]
    LOADER["ResourceLoader"]
    BUNDLES["BundleRegistry"]
    
    APP --> INIT
    INIT --> REGISTRY
    INIT --> LOADER
    INIT --> BUNDLES
    
    APP --> CONFIGURE
    CONFIGURE --> |"Parse assets"| REGISTRY
    
    APP --> PRELOAD
    PRELOAD --> |"Load preload=true"| REGISTRY
```

**Sources:** [src/framework/app-base.js:481-591](), [src/framework/app-base.js:678-699](), [src/framework/app-base.js:706-735]()

### Configuration Loading

The `configure(url, callback)` method in [src/framework/app-base.js:678-699]() loads a JSON configuration file:

```javascript
configure(url, callback) {
    http.get(url, (err, response) => {
        // ...
        const props = response.application_properties;
        const scenes = response.scenes;
        const assets = response.assets;
        
        this._parseApplicationProperties(props, (err) => {
            this._parseScenes(scenes);
            this._parseAssets(assets);
            callback(err);
        });
    });
}
```

The `_parseAssets` method in [src/framework/app-base.js:882-937]() processes assets in order:
1. Scripts (according to `this.scriptsOrder`)
2. Bundles (if `this.enableBundles` is true)
3. All other assets

Each asset is instantiated and added to the registry:

```javascript
const asset = new Asset(data.name, data.type, data.file, data.data);
asset.id = parseInt(data.id, 10);
asset.preload = data.preload ? data.preload : false;
asset.loaded = data.type === 'script' && data.data && data.data.loadingType > 0;
asset.tags.add(data.tags);
this.assets.add(asset);
```

**Sources:** [src/framework/app-base.js:678-699](), [src/framework/app-base.js:882-937]()

### Preload Flow

The `preload(callback)` method:

1. Fires `'preload:start'` event
2. Gets list of assets with `preload: true` via `list({ preload: true })`
3. Loads each asset
4. Fires `'preload:end'` event when all complete

**Sources:** [src/framework/app-base.js:706-735]()

---

## Texture Variants

Texture assets support format variants for different GPU capabilities:

### Variant Priority

Default priority order: `['pvr', 'dxt', 'etc2', 'etc1', 'basis']`

```mermaid
graph TB
    DEVICE["GraphicsDevice"]
    CHECK1{"PVR supported?"}
    CHECK2{"DXT supported?"}
    CHECK3{"ETC2 supported?"}
    CHECK4{"ETC1 supported?"}
    BASIS["Use Basis"]
    
    DEVICE --> CHECK1
    CHECK1 -->|Yes| PVR["Use PVR"]
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| DXT["Use DXT"]
    CHECK2 -->|No| CHECK3
    CHECK3 -->|Yes| ETC2["Use ETC2"]
    CHECK3 -->|No| CHECK4
    CHECK4 -->|Yes| ETC1["Use ETC1"]
    CHECK4 -->|No| BASIS
```

**Sources:** [src/framework/asset/asset.js:18-26]()

### Variant Selection

Variant selection happens during `set file(value)`:

1. Check if `file.variants` exists and asset is texture/textureatlas/bundle
2. Get graphics device capabilities
3. Iterate through variant priority list
4. Select first supported variant
5. Use variant's file data

**Sources:** [src/framework/asset/asset.js:305-341]()

---

# Page: Graphics System

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/camera/post-effect-queue.js
- src/framework/lightmapper/lightmapper.js
- src/platform/graphics/constants.js
- src/platform/graphics/graphics-device.js
- src/platform/graphics/null/null-graphics-device.js
- src/platform/graphics/render-target.js
- src/platform/graphics/texture-utils.js
- src/platform/graphics/texture.js
- src/platform/graphics/webgl/webgl-gpu-profiler.js
- src/platform/graphics/webgl/webgl-graphics-device.js
- src/platform/graphics/webgl/webgl-texture.js
- src/platform/graphics/webgpu/constants.js
- src/platform/graphics/webgpu/webgpu-gpu-profiler.js
- src/platform/graphics/webgpu/webgpu-graphics-device.js
- src/platform/graphics/webgpu/webgpu-mipmap-renderer.js
- src/platform/graphics/webgpu/webgpu-query-set.js
- src/platform/graphics/webgpu/webgpu-render-pipeline.js
- src/platform/graphics/webgpu/webgpu-render-target.js
- src/platform/graphics/webgpu/webgpu-texture.js
- src/scene/composition/layer-composition.js
- src/scene/composition/render-action.js
- src/scene/layer.js
- src/scene/renderer/forward-renderer.js
- src/scene/renderer/renderer.js
- src/scene/renderer/shadow-renderer.js

</details>



The Graphics System is the core rendering subsystem of the PlayCanvas Engine, responsible for managing the graphics device, executing the rendering pipeline, and submitting draw calls to the GPU. It provides a platform-independent abstraction layer over WebGL2 and WebGPU, orchestrates the forward rendering pipeline, and manages graphics resources such as textures, render targets, meshes, and shaders.

For information about shader generation and material properties, see [Shader System](#3.3) and [Materials](#3.4). For the graphics device abstraction layer specifically, see [Graphics Device Abstraction](#3.1). For the rendering pipeline details, see [Rendering Pipeline](#3.2).

## Architecture Overview

The Graphics System follows a layered architecture that separates platform-specific implementation from high-level rendering logic.

### Core Components

```mermaid
graph TB
    subgraph "Application Layer"
        AppBase["AppBase<br/>(app-base.js)"]
        Scene["Scene<br/>(scene.js)"]
    end
    
    subgraph "Rendering Orchestration"
        ForwardRenderer["ForwardRenderer<br/>(forward-renderer.js)"]
        Renderer["Renderer<br/>(renderer.js)"]
        LayerComp["LayerComposition<br/>(layer-composition.js)"]
        Layer["Layer<br/>(layer.js)"]
    end
    
    subgraph "Renderable Objects"
        MeshInstance["MeshInstance<br/>(mesh-instance.js)"]
        Mesh["Mesh<br/>(mesh.js)"]
        Material["Material<br/>(material.js)"]
    end
    
    subgraph "Graphics Device Abstraction"
        GraphicsDevice["GraphicsDevice<br/>(graphics-device.js)"]
        WebglDevice["WebglGraphicsDevice<br/>(webgl-graphics-device.js)"]
        WebgpuDevice["WebgpuGraphicsDevice<br/>(webgpu-graphics-device.js)"]
    end
    
    subgraph "Graphics Resources"
        Texture["Texture<br/>(texture.js)"]
        RenderTarget["RenderTarget<br/>(render-target.js)"]
        VertexBuffer["VertexBuffer<br/>(vertex-buffer.js)"]
        IndexBuffer["IndexBuffer<br/>(index-buffer.js)"]
    end
    
    AppBase --> ForwardRenderer
    AppBase --> Scene
    Scene --> LayerComp
    LayerComp --> Layer
    Layer --> MeshInstance
    
    ForwardRenderer --> Renderer
    ForwardRenderer --> GraphicsDevice
    ForwardRenderer --> LayerComp
    
    MeshInstance --> Mesh
    MeshInstance --> Material
    
    Renderer --> GraphicsDevice
    
    GraphicsDevice --> WebglDevice
    GraphicsDevice --> WebgpuDevice
    
    GraphicsDevice --> Texture
    GraphicsDevice --> RenderTarget
    GraphicsDevice --> VertexBuffer
    GraphicsDevice --> IndexBuffer
```

**Sources:** [src/framework/app-base.js:245-252](), [src/scene/renderer/forward-renderer.js:70-83](), [src/platform/graphics/graphics-device.js:48](), [src/scene/mesh-instance.js:242]()

### Graphics System Responsibilities

| Responsibility | Primary Classes | Description |
|---------------|----------------|-------------|
| **Device Management** | `GraphicsDevice`, `WebglGraphicsDevice`, `WebgpuGraphicsDevice` | Platform abstraction, context management, capabilities detection |
| **Rendering Pipeline** | `ForwardRenderer`, `Renderer`, `LayerComposition` | Frame rendering, culling, sorting, draw call submission |
| **Resource Management** | `Texture`, `RenderTarget`, `VertexBuffer`, `IndexBuffer` | Graphics resource allocation and lifetime management |
| **State Management** | `BlendState`, `DepthState`, `StencilParameters` | Render state configuration and caching |
| **Scene Organization** | `Layer`, `LayerComposition`, `RenderAction` | Organizing renderable objects and cameras |

**Sources:** [src/platform/graphics/graphics-device.js:1-48](), [src/scene/renderer/forward-renderer.js:1-157]()

## Graphics Device Abstraction

The `GraphicsDevice` class provides a unified interface to the underlying graphics API (WebGL2 or WebGPU). Platform-specific implementations handle API differences while exposing a consistent interface.

### Device Architecture

```mermaid
graph TB
    subgraph "Abstract Interface"
        GraphicsDevice["GraphicsDevice<br/>graphics-device.js:48"]
    end
    
    subgraph "WebGL2 Implementation"
        WebglDevice["WebglGraphicsDevice<br/>webgl-graphics-device.js:60"]
        WebglTexture["WebglTexture<br/>webgl-texture.js"]
        WebglShader["WebglShader<br/>webgl-shader.js"]
        WebglBuffer["WebglVertexBuffer<br/>WebglIndexBuffer"]
    end
    
    subgraph "WebGPU Implementation"
        WebgpuDevice["WebgpuGraphicsDevice<br/>webgpu-graphics-device.js:45"]
        WebgpuTexture["WebgpuTexture<br/>webgpu-texture.js"]
        WebgpuShader["WebgpuShader<br/>webgpu-shader.js"]
        WebgpuPipeline["WebgpuRenderPipeline<br/>webgpu-render-pipeline.js"]
    end
    
    GraphicsDevice --> WebglDevice
    GraphicsDevice --> WebgpuDevice
    
    WebglDevice --> WebglTexture
    WebglDevice --> WebglShader
    WebglDevice --> WebglBuffer
    
    WebgpuDevice --> WebgpuTexture
    WebgpuDevice --> WebgpuShader
    WebgpuDevice --> WebgpuPipeline
```

**Sources:** [src/platform/graphics/graphics-device.js:48](), [src/platform/graphics/webgl/webgl-graphics-device.js:60](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:45]()

### Device Initialization

The graphics device is created via `createGraphicsDevice()` and initialized with device-specific capabilities:

```mermaid
graph LR
    Create["createGraphicsDevice()"] --> Init["device.init()"]
    Init --> Caps["initDeviceCaps()"]
    Init --> Extensions["initializeExtensions()"]
    Init --> State["initializeRenderState()"]
    Caps --> Limits["maxTextureSize<br/>maxSamples<br/>maxColorAttachments"]
    Extensions --> Features["Compression formats<br/>Depth formats<br/>Query support"]
    State --> Default["Default blend/depth state"]
```

**Sources:** [src/platform/graphics/webgl/webgl-graphics-device.js:124-239](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:145-239]()

### Key Device Capabilities

| Capability | WebGL2 | WebGPU | Detection |
|-----------|--------|--------|-----------|
| **Max Texture Size** | GL query | `limits.maxTextureDimension2D` | `device.maxTextureSize` |
| **Max Samples** | GL query, platform-specific | 4 (standard) | `device.maxSamples` |
| **Uniform Buffers** | Always true | Always true | `device.supportsUniformBuffers` |
| **Compute Shaders** | false | true | `device.supportsCompute` |
| **Multi-draw** | Extension-based | Always true | `device.supportsMultiDraw` |
| **Texture Float Filtering** | Extension-based | Feature-based | `device.textureFloatFilterable` |

**Sources:** [src/platform/graphics/webgl/webgl-graphics-device.js:205-229](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:176-209]()

### Platform-Specific Implementation Pattern

Graphics resources use an `impl` property to store platform-specific implementation:

```mermaid
graph LR
    Texture["Texture<br/>(platform-independent)"] --> impl["texture.impl"]
    impl --> WebglTexture["WebglTexture<br/>(WebGL2)"]
    impl --> WebgpuTexture["WebgpuTexture<br/>(WebGPU)"]
    
    Shader["Shader"] --> simpl["shader.impl"]
    simpl --> WebglShader["WebglShader"]
    simpl --> WebgpuShader["WebgpuShader"]
```

**Sources:** [src/platform/graphics/texture.js:687-694](), [src/platform/graphics/webgl/webgl-texture.js:47](), [src/platform/graphics/webgpu/webgpu-texture.js:47]()

## Rendering Pipeline

The rendering pipeline executes frame rendering through a series of coordinated steps managed by `ForwardRenderer`.

### Frame Rendering Flow

```mermaid
graph TB
    Start["AppBase.tick()"] --> FrameStart["device.frameStart()"]
    FrameStart --> BuildGraph["ForwardRenderer.buildFrameGraph()"]
    BuildGraph --> RenderActions["LayerComposition.update()<br/>Generate RenderActions"]
    RenderActions --> ExecuteGraph["FrameGraph.execute()"]
    
    ExecuteGraph --> UpdatePhase["Update Phase"]
    UpdatePhase --> ShadowPass["Shadow Passes"]
    UpdatePhase --> ClusteredPass["Clustered Lighting Pass"]
    
    ShadowPass --> RenderPhase["Render Phase"]
    ClusteredPass --> RenderPhase
    
    RenderPhase --> ForwardPass["Forward Render Passes"]
    ForwardPass --> Cull["Frustum Culling"]
    Cull --> Sort["Sort MeshInstances"]
    Sort --> Draw["Submit Draw Calls"]
    
    Draw --> PostProcess["Post-processing"]
    PostProcess --> FrameEnd["device.frameEnd()"]
    FrameEnd --> Present["Present to Screen"]
```

**Sources:** [src/framework/app-base.js:1056-1096](), [src/scene/renderer/forward-renderer.js:884-935]()

### Layer Composition and Render Actions

The `LayerComposition` organizes layers and cameras into `RenderAction` sequences that define what to render and in what order:

```mermaid
graph TB
    subgraph "Layer Composition Update"
        LayerComp["LayerComposition.update()"] --> GenerateActions["Generate RenderActions"]
        GenerateActions --> Camera1["Camera 1 RenderActions"]
        GenerateActions --> Camera2["Camera 2 RenderActions"]
    end
    
    subgraph "RenderAction Structure"
        RenderAction["RenderAction"] --> ActionLayer["layer: Layer"]
        RenderAction --> ActionCamera["camera: CameraComponent"]
        RenderAction --> ActionRT["renderTarget: RenderTarget"]
        RenderAction --> ActionClear["Clear flags"]
    end
    
    Camera1 --> Layer1["Layer: World (opaque)"]
    Camera1 --> Layer2["Layer: World (transparent)"]
    Camera1 --> Layer3["Layer: UI"]
    
    Layer1 --> Execute1["renderForwardLayer()"]
    Layer2 --> Execute2["renderForwardLayer()"]
    Layer3 --> Execute3["renderForwardLayer()"]
```

**Sources:** [src/scene/composition/layer-composition.js:162-267](), [src/scene/composition/render-action.js:1-82]()

### Forward Rendering Process

The `renderForwardLayer()` function is the core of the forward rendering pipeline:

```mermaid
graph TB
    RenderLayer["renderForwardLayer()"] --> Setup["setupViewport()"]
    Setup --> Culling["Layer.sortVisible()<br/>Frustum culling"]
    Culling --> LightSetup["Setup clustered lights<br/>or traditional lighting"]
    LightSetup --> SetCamera["setCameraUniforms()"]
    SetCamera --> Clear["Clear buffers<br/>(if requested)"]
    
    Clear --> PrepMat["renderForwardPrepareMaterials()"]
    PrepMat --> MatLoop["For each MeshInstance"]
    MatLoop --> UpdateMat["Update material uniforms"]
    MatLoop --> GetShader["getShaderInstance()"]
    GetShader --> CacheLookup["Shader cache lookup"]
    
    PrepMat --> RenderInt["renderForwardInternal()"]
    RenderInt --> DrawLoop["For each prepared call"]
    DrawLoop --> SetShaderState["setShader()<br/>setBlendState()<br/>setDepthState()"]
    SetShaderState --> SetBuffers["setVertexBuffer()<br/>setIndexBuffer()"]
    SetBuffers --> DrawCall["device.draw()"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:745-835](), [src/scene/renderer/forward-renderer.js:489-574](), [src/scene/renderer/forward-renderer.js:576-702]()

### Culling and Sorting

Mesh instances are culled and sorted before rendering:

| Sort Mode | Constant | Usage | Implementation |
|-----------|----------|-------|----------------|
| **None** | `SORTMODE_NONE` | No sorting | Original order maintained |
| **Manual** | `SORTMODE_MANUAL` | User-defined | `drawOrder` property |
| **Material/Mesh** | `SORTMODE_MATERIALMESH` | Minimize state changes | `_sortKeyForward` (material/mesh ID) |
| **Back to Front** | `SORTMODE_BACK2FRONT` | Transparent objects | `_sortKeyDynamic` (depth) |
| **Front to Back** | `SORTMODE_FRONT2BACK` | Opaque objects | `_sortKeyDynamic` (depth) |

**Sources:** [src/scene/layer.js:25-46](), [src/scene/layer.js:402-444]()

## Mesh and Geometry System

The `MeshInstance` is the primary renderable unit, combining geometry (`Mesh`), appearance (`Material`), and transform (`GraphNode`).

### MeshInstance Architecture

```mermaid
graph TB
    subgraph "MeshInstance Components"
        MI["MeshInstance<br/>mesh-instance.js:242"]
        Mesh["mesh: Mesh<br/>Vertex/Index data"]
        Material["material: Material<br/>Appearance"]
        Node["node: GraphNode<br/>Transform"]
    end
    
    subgraph "Rendering Support"
        ShaderCache["_shaderCache: Map<br/>Cached shader variants"]
        AABB["_aabb: BoundingBox<br/>Culling bounds"]
        InstData["instancingData<br/>Hardware instancing"]
        DrawCmds["drawCommands<br/>Multi-draw/indirect"]
    end
    
    MI --> Mesh
    MI --> Material
    MI --> Node
    MI --> ShaderCache
    MI --> AABB
    MI --> InstData
    MI --> DrawCmds
```

**Sources:** [src/scene/mesh-instance.js:242-523](), [src/scene/mesh-instance.js:478-495]()

### Shader Instance Caching

Each `MeshInstance` maintains a cache of compiled shaders for different rendering scenarios:

```mermaid
graph LR
    GetShader["meshInstance.getShaderInstance()"] --> ComputeHash["Compute hash from:<br/>- pass<br/>- lightHash<br/>- camera params<br/>- material settings"]
    ComputeHash --> CacheLookup["_shaderCache.get(hash)"]
    CacheLookup --> Hit{Cache hit?}
    Hit -->|Yes| Return["Return cached<br/>ShaderInstance"]
    Hit -->|No| Generate["material.getShaderVariant()"]
    Generate --> Create["Create ShaderInstance"]
    Create --> Store["_shaderCache.set(hash)"]
    Store --> Return
```

**Sources:** [src/scene/mesh-instance.js:1045-1103](), [src/scene/mesh-instance.js:92-171]()

### Hardware Instancing

`MeshInstance` supports hardware instancing for rendering many copies efficiently:

```mermaid
graph TB
    Setup["meshInstance.setInstancing()"] --> Create["Create InstancingData"]
    Create --> VB["vertexBuffer: VertexBuffer<br/>Per-instance attributes"]
    VB --> Count["count: number<br/>Instance count"]
    
    Render["renderForwardInternal()"] --> Check{instancingData?}
    Check -->|Yes| SetVB["device.setVertexBuffer(instancingData.vertexBuffer)"]
    SetVB --> DrawInst["device.draw(..., instancingData.count)"]
    Check -->|No| DrawSingle["device.draw(..., 1)"]
```

**Sources:** [src/scene/mesh-instance.js:61-85](), [src/scene/mesh-instance.js:642-647](), [src/scene/renderer/forward-renderer.js:644-647]()

### Multi-draw and Indirect Rendering

`MeshInstance` supports advanced rendering techniques:

```mermaid
graph TB
    subgraph "Multi-draw (WebGL2/WebGPU)"
        SetMulti["meshInstance.setMultiDraw()"] --> AllocCmds["Allocate DrawCommands"]
        AllocCmds --> AddDraws["Add sub-draws:<br/>cmd.add(index, count, ...)"]
        AddDraws --> Update["cmd.update()"]
    end
    
    subgraph "Indirect Draw (WebGPU)"
        SetIndirect["meshInstance.setIndirect()"] --> AllocSlot["device.getIndirectDrawSlot()"]
        AllocSlot --> BindSlot["Bind to slot in<br/>indirectDrawBuffer"]
        BindSlot --> GPUWrite["GPU writes draw params"]
    end
    
    Update --> Render["Render with multi-draw"]
    GPUWrite --> IndirectRender["Render with indirect draw"]
```

**Sources:** [src/scene/mesh-instance.js:853-906](), [src/scene/mesh-instance.js:773-851](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:531-562]()

## Texture and Render Target System

Textures store image data for sampling in shaders, while render targets define surfaces for off-screen rendering.

### Texture Management

```mermaid
graph TB
    subgraph "Texture Creation"
        Create["new Texture(device, options)"] --> Init["Initialize properties"]
        Init --> AllocImpl["device.createTextureImpl()"]
        AllocImpl --> WebglImpl["WebglTexture"]
        AllocImpl --> WebgpuImpl["WebgpuTexture"]
    end
    
    subgraph "Texture Upload"
        Upload["texture.upload()"] --> Lock["texture.lock()"]
        Lock --> Fill["Fill pixel data"]
        Fill --> Unlock["texture.unlock()"]
        Unlock --> ImplUpload["impl.upload()"]
    end
    
    subgraph "Sampling Properties"
        Props["Texture properties"] --> MinFilter["minFilter"]
        Props --> MagFilter["magFilter"]
        Props --> AddressU["addressU/V/W"]
        Props --> Anisotropy["anisotropy"]
    end
    
    ImplUpload --> WebglUpload["gl.texImage2D()"]
    ImplUpload --> WebgpuUpload["device.queue.writeTexture()"]
```

**Sources:** [src/platform/graphics/texture.js:272-418](), [src/platform/graphics/texture.js:664-736]()

### Texture Types and Formats

| Property | Values | Description |
|----------|--------|-------------|
| **Dimension** | `TEXTURE_2D`, `TEXTURE_CUBE`, `TEXTURE_3D`, `TEXTURE_2D_ARRAY` | Texture dimensionality |
| **Format** | `PIXELFORMAT_RGBA8`, `PIXELFORMAT_RGBA16F`, etc. | Pixel data format |
| **Type** | `TEXTURETYPE_DEFAULT`, `TEXTURETYPE_RGBM`, `TEXTURETYPE_RGBE` | Encoding type |
| **Projection** | `TEXTUREPROJECTION_NONE`, `TEXTUREPROJECTION_CUBE` | Projection mode for environment maps |
| **Mipmaps** | `true`/`false` or mip count | Mipmap generation |

**Sources:** [src/platform/graphics/texture.js:106-234](), [src/platform/graphics/constants.js:522-879]()

### RenderTarget Structure

```mermaid
graph TB
    subgraph "RenderTarget Components"
        RT["RenderTarget"] --> ColorBuf["colorBuffer: Texture<br/>Color attachment(s)"]
        RT --> DepthBuf["depthBuffer: Texture<br/>Depth/stencil attachment"]
        RT --> Samples["samples: number<br/>MSAA sample count"]
        RT --> AutoResolve["autoResolve: boolean<br/>Auto-resolve MSAA"]
    end
    
    subgraph "Platform Implementation"
        RTImpl["impl: WebglRenderTarget<br/>or WebgpuRenderTarget"]
        RTImpl --> FBO["Framebuffer object"]
        RTImpl --> MSBuffer["Multi-sampled buffers"]
    end
    
    RT --> RTImpl
    
    subgraph "Usage"
        SetRT["device.setRenderTarget(rt)"] --> Activate["Activate framebuffer"]
        Activate --> Draw["Render to texture"]
        Draw --> Resolve["Resolve MSAA (if needed)"]
    end
```

**Sources:** [src/platform/graphics/render-target.js:19-175](), [src/platform/graphics/webgl/webgl-render-target.js:1-460](), [src/platform/graphics/webgpu/webgpu-render-target.js:1-352]()

### Multi-Sampled Texture Cache

To optimize MSAA texture allocation, the engine uses a shared cache:

```mermaid
graph LR
    Request["getMultisampledTextureCache()"] --> Check{Cached?}
    Check -->|Yes| Return["Return cached texture"]
    Check -->|No| Create["Create MSAA texture"]
    Create --> Store["Cache for reuse"]
    Store --> Return
    
    FrameEnd["device.frameEnd()"] --> Release["Release unused textures"]
```

**Sources:** [src/platform/graphics/multi-sampled-texture-cache.js]()

## State Management

The graphics device manages render states through dedicated state objects.

### Render State Objects

```mermaid
graph TB
    subgraph "Blend State"
        BlendState["BlendState"] --> BlendOp["blend: boolean"]
        BlendState --> ColorOp["colorOp: BLENDEQUATION_*"]
        BlendState --> AlphaOp["alphaOp: BLENDEQUATION_*"]
        BlendState --> ColorSrc["colorSrcFactor"]
        BlendState --> ColorDst["colorDstFactor"]
    end
    
    subgraph "Depth State"
        DepthState["DepthState"] --> DepthTest["test: boolean"]
        DepthState --> DepthWrite["write: boolean"]
        DepthState --> DepthFunc["func: FUNC_*"]
    end
    
    subgraph "Stencil State"
        StencilParams["StencilParameters"] --> StencilFunc["func: FUNC_*"]
        StencilParams --> StencilRef["ref: number"]
        StencilParams --> StencilOp["fail/zfail/zpass ops"]
    end
```

**Sources:** [src/platform/graphics/blend-state.js:1-96](), [src/platform/graphics/depth-state.js:1-63](), [src/platform/graphics/stencil-parameters.js:1-93]()

### State Application

```mermaid
graph LR
    Material["material.blendState<br/>material.depthState"] --> Device["device.setBlendState()<br/>device.setDepthState()"]
    Device --> Cache{State changed?}
    Cache -->|Yes| Update["Update GPU state"]
    Cache -->|No| Skip["Skip (already set)"]
    
    MeshInst["meshInstance.stencilFront<br/>meshInstance.stencilBack"] --> SetStencil["device.setStencilState()"]
    SetStencil --> ApplyStencil["Apply stencil configuration"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:620-622](), [src/scene/renderer/forward-renderer.js:629-631]()

## Frame Rendering Flow

### Complete Frame Execution

```mermaid
graph TB
    AppTick["AppBase.tick()"] --> FrameStart["device.frameStart()"]
    
    subgraph "Frame Start"
        FrameStart --> UpdateBackbuffer["Update back buffer"]
        UpdateBackbuffer --> StartFrame["Begin command buffer"]
    end
    
    subgraph "Build Frame Graph"
        StartFrame --> BuildGraph["renderer.buildFrameGraph()"]
        BuildGraph --> ShadowPasses["Build shadow passes"]
        BuildGraph --> ClusteredPasses["Build clustered passes"]
        BuildGraph --> MainPasses["Build main render passes"]
    end
    
    subgraph "Execute Frame Graph"
        MainPasses --> Execute["frameGraph.execute()"]
        Execute --> RenderPass1["RenderPass 1"]
        Execute --> RenderPass2["RenderPass 2"]
        Execute --> RenderPassN["RenderPass N"]
    end
    
    subgraph "Render Pass Execution"
        RenderPass1 --> SetRT["Set render target"]
        SetRT --> SetViewport["Setup viewport"]
        SetViewport --> Clear["Clear buffers"]
        Clear --> Cull["Cull and sort"]
        Cull --> RenderLayer["renderForwardLayer()"]
        RenderLayer --> DrawCalls["Submit draw calls"]
    end
    
    subgraph "Frame End"
        DrawCalls --> Submit["device.submit()"]
        Submit --> FrameEnd["device.frameEnd()"]
        FrameEnd --> Present["Present to screen"]
    end
```

**Sources:** [src/framework/app-base.js:1056-1096](), [src/scene/renderer/forward-renderer.js:884-1010](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:432-485]()

### Draw Call Submission

The actual GPU draw call submission:

```mermaid
graph TB
    Prepare["renderForwardPrepareMaterials()"] --> Loop["For each MeshInstance"]
    Loop --> EnsureMat["ensureMaterial()"]
    EnsureMat --> GetShader["getShaderInstance()"]
    GetShader --> AddCall["Add to draw call list"]
    
    AddCall --> RenderInt["renderForwardInternal()"]
    RenderInt --> DrawLoop["For each draw call"]
    
    DrawLoop --> NewMat{New material?}
    NewMat -->|Yes| SetShader["device.setShader()"]
    SetShader --> SetParams["material.setParameters()"]
    SetParams --> SetStates["setBlendState()<br/>setDepthState()"]
    
    NewMat -->|No| SkipMat["Skip material setup"]
    SetStates --> SetMesh["Set vertex/index buffers"]
    SkipMat --> SetMesh
    
    SetMesh --> SetUniforms["meshInstance.setParameters()"]
    SetUniforms --> Draw["device.draw()"]
    
    Draw --> Stats["Update stats:<br/>_forwardDrawCalls++"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:489-574](), [src/scene/renderer/forward-renderer.js:576-702]()

### WebGL vs WebGPU Draw Path

| Aspect | WebGL2 | WebGPU |
|--------|--------|--------|
| **Shader Setting** | `gl.useProgram()` | `passEncoder.setPipeline()` |
| **Uniforms** | `gl.uniform*()` calls | `setBindGroup()` with uniform buffers |
| **Vertex Buffers** | `gl.bindBuffer()` + `gl.vertexAttribPointer()` | `passEncoder.setVertexBuffer()` |
| **Draw Call** | `gl.drawElements()` or `gl.drawElementsInstanced()` | `passEncoder.draw()` or `passEncoder.drawIndexed()` |
| **State Changes** | Immediate | Encoded into command buffer |

**Sources:** [src/platform/graphics/webgl/webgl-graphics-device.js:1513-1592](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:623-703]()

---

# Page: Graphics Device Abstraction

# Graphics Device Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/lightmapper/lightmapper.js
- src/platform/graphics/constants.js
- src/platform/graphics/graphics-device.js
- src/platform/graphics/null/null-graphics-device.js
- src/platform/graphics/render-target.js
- src/platform/graphics/texture-utils.js
- src/platform/graphics/texture.js
- src/platform/graphics/webgl/webgl-gpu-profiler.js
- src/platform/graphics/webgl/webgl-graphics-device.js
- src/platform/graphics/webgl/webgl-texture.js
- src/platform/graphics/webgpu/constants.js
- src/platform/graphics/webgpu/webgpu-gpu-profiler.js
- src/platform/graphics/webgpu/webgpu-graphics-device.js
- src/platform/graphics/webgpu/webgpu-mipmap-renderer.js
- src/platform/graphics/webgpu/webgpu-query-set.js
- src/platform/graphics/webgpu/webgpu-render-pipeline.js
- src/platform/graphics/webgpu/webgpu-render-target.js
- src/platform/graphics/webgpu/webgpu-texture.js
- src/scene/composition/layer-composition.js
- src/scene/composition/render-action.js
- src/scene/renderer/forward-renderer.js
- src/scene/renderer/renderer.js
- src/scene/renderer/shadow-renderer.js

</details>



The Graphics Device Abstraction layer provides a unified interface for rendering across WebGL2 and WebGPU backends. This abstraction allows the PlayCanvas Engine to support both graphics APIs from a single codebase while enabling backend-specific optimizations.

For information about the rendering pipeline that uses the graphics device, see [Rendering Pipeline](#3.2). For details about shader compilation and management, see [Shader System](#3.5).

## Purpose and Scope

This system abstracts graphics API differences behind a common interface defined by the `GraphicsDevice` class. Each backend implements this interface while managing platform-specific state, resources, and command submission. The abstraction covers:

- Draw command submission and state management
- Resource creation (textures, buffers, shaders, render targets)
- Capability detection and feature support queries
- Context lifecycle management (creation, loss, restoration)
- Build-time code inclusion/exclusion for each backend

## Architecture Overview

The graphics device abstraction follows a three-tier architecture: an abstract base class, platform-specific implementations, and a factory pattern for device creation.

**Graphics Device Class Hierarchy**

```mermaid
graph TB
    GD["GraphicsDevice<br/>(Abstract Base Class)"]
    WebGL["WebglGraphicsDevice<br/>(WebGL2 Backend)"]
    WebGPU["WebgpuGraphicsDevice<br/>(WebGPU Backend)"]
    Null["NullGraphicsDevice<br/>(Testing Backend)"]
    
    GD -->|extends| WebGL
    GD -->|extends| WebGPU
    GD -->|extends| Null
    
    WebGL -.creates.-> WebGLCtx["WebGL2RenderingContext<br/>(gl)"]
    WebGPU -.creates.-> GPUDev["GPUDevice<br/>(wgpu)"]
    
    WebGL --> WebGLRes["WebGL Resources:<br/>WebglTexture<br/>WebglShader<br/>WebglVertexBuffer<br/>WebglRenderTarget"]
    WebGPU --> WebGPURes["WebGPU Resources:<br/>WebgpuTexture<br/>WebgpuShader<br/>WebgpuVertexBuffer<br/>WebgpuRenderTarget"]
```

Sources: [src/platform/graphics/graphics-device.js:48-628](), [src/platform/graphics/webgl/webgl-graphics-device.js:81-232](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:49-429](), [src/platform/graphics/null/null-graphics-device.js:14-71]()

### Three-Tier Structure

| Tier | Purpose | Examples |
|------|---------|----------|
| **Abstract Interface** | Defines common API for all backends | `GraphicsDevice.draw()`, `GraphicsDevice.setShader()` |
| **Backend Implementation** | Implements abstract interface for specific API | `WebglGraphicsDevice`, `WebgpuGraphicsDevice` |
| **Resource Implementations** | Backend-specific resource wrappers | `WebglTexture`, `WebgpuTexture` |

The base class delegates resource-specific operations to implementation objects created by factory methods (`createTextureImpl()`, `createShaderImpl()`, etc.). This allows each backend to maintain its own resource state while sharing high-level logic.

Sources: [src/platform/graphics/graphics-device.js:548-561](), [src/platform/graphics/webgl/webgl-graphics-device.js:683-712](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:528-575]()

## GraphicsDevice Base Class

The `GraphicsDevice` class [src/platform/graphics/graphics-device.js:48-1371]() serves as the abstract foundation for all graphics backends. It manages shared state, defines the rendering interface, and delegates backend-specific operations to subclass implementations.

### Core Responsibilities

```mermaid
graph LR
    GD["GraphicsDevice"]
    
    GD --> State["State Management:<br/>blendState<br/>depthState<br/>stencilState<br/>cullMode"]
    GD --> Resources["Resource Management:<br/>textures (Set)<br/>targets (Set)<br/>buffers (Set)<br/>shaders (Array)"]
    GD --> Caps["Capabilities:<br/>maxTextureSize<br/>supportsCompute<br/>textureFloatFilterable<br/>supportsUniformBuffers"]
    GD --> Factory["Resource Factory:<br/>createTextureImpl()<br/>createShaderImpl()<br/>createVertexBufferImpl()"]
```

Sources: [src/platform/graphics/graphics-device.js:48-546]()

### Key Properties and State

The base class maintains several categories of state:

**Device Information**
- `canvas`: HTML canvas element [src/platform/graphics/graphics-device.js:66]()
- `backBuffer`: Main render target [src/platform/graphics/graphics-device.js:74]()
- `isWebGL2`, `isWebGPU`, `isNull`: Backend type flags [src/platform/graphics/graphics-device.js:100-120]()

**Rendering State**
- `blendState`: Current blend configuration [src/platform/graphics/graphics-device.js:390]()
- `depthState`: Depth test and write settings [src/platform/graphics/graphics-device.js:397]()
- `stencilEnabled`, `stencilFront`, `stencilBack`: Stencil buffer state [src/platform/graphics/graphics-device.js:404-418]()
- `renderTarget`: Currently active render target [src/platform/graphics/graphics-device.js:264]()

**Device Capabilities**
- `maxTextureSize`, `maxCubeMapSize`, `maxVolumeSize`: Texture dimension limits [src/platform/graphics/graphics-device.js:176-185]()
- `maxAnisotropy`: Maximum anisotropic filtering level [src/platform/graphics/graphics-device.js:161]()
- `maxColorAttachments`: MRT support [src/platform/graphics/graphics-device.js:193]()
- `supportsCompute`: Compute shader support [src/platform/graphics/graphics-device.js:242]()
- `supportsUniformBuffers`: UBO support [src/platform/graphics/graphics-device.js:324]()

Sources: [src/platform/graphics/graphics-device.js:66-474]()

### Abstract Resource Factory Methods

The base class defines factory methods that subclasses must implement to create backend-specific resource wrappers:

```mermaid
graph TB
    subgraph "GraphicsDevice (Abstract)"
        CreateTex["createTextureImpl(texture)"]
        CreateShader["createShaderImpl(shader)"]
        CreateVB["createVertexBufferImpl(vb, format)"]
        CreateIB["createIndexBufferImpl(ib)"]
        CreateRT["createRenderTargetImpl(rt)"]
    end
    
    subgraph "WebglGraphicsDevice"
        CreateTex --> WGLTex["new WebglTexture(texture)"]
        CreateShader --> WGLShader["new WebglShader(shader)"]
        CreateVB --> WGLVB["new WebglVertexBuffer()"]
        CreateIB --> WGLIB["new WebglIndexBuffer(ib)"]
        CreateRT --> WGLRT["new WebglRenderTarget()"]
    end
    
    subgraph "WebgpuGraphicsDevice"
        CreateTex -.-> WGPUTex["new WebgpuTexture(texture)"]
        CreateShader -.-> WGPUShader["new WebgpuShader(shader)"]
        CreateVB -.-> WGPUVB["new WebgpuVertexBuffer(vb, format)"]
        CreateIB -.-> WGPUIB["new WebgpuIndexBuffer(ib)"]
        CreateRT -.-> WGPURT["new WebgpuRenderTarget(rt)"]
    end
```

Sources: [src/platform/graphics/webgl/webgl-graphics-device.js:683-712](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:528-575]()

### Common Interface Methods

The `GraphicsDevice` defines methods used throughout the engine for rendering operations:

| Method Category | Key Methods | Purpose |
|----------------|-------------|---------|
| **Drawing** | `draw()`, `clear()` | Submit primitives, clear buffers |
| **State** | `setBlendState()`, `setDepthState()`, `setCullMode()`, `setStencilState()` | Configure rendering state |
| **Resources** | `setShader()`, `setVertexBuffer()`, `setIndexBuffer()`, `setRenderTarget()` | Bind resources for rendering |
| **Lifecycle** | `frameStart()`, `frameEnd()`, `destroy()` | Manage device lifecycle |

Sources: [src/platform/graphics/graphics-device.js:772-1371]()

## Backend Implementations

### WebGL2 Backend

The `WebglGraphicsDevice` class [src/platform/graphics/webgl/webgl-graphics-device.js:81-1668]() implements the graphics device interface using WebGL 2.0. It manages an immediate-mode rendering context where state changes take effect immediately.

**WebGL2 Device Architecture**

```mermaid
graph TB
    WGLD["WebglGraphicsDevice"]
    
    WGLD --> GL["gl<br/>(WebGL2RenderingContext)"]
    WGLD --> Extensions["Extensions:<br/>WEBGL_compressed_texture_s3tc<br/>EXT_texture_filter_anisotropic<br/>WEBGL_multi_draw"]
    WGLD --> State["State Tracking:<br/>textureUnits[]<br/>activeTextureUnit<br/>vertexBuffers[]"]
    WGLD --> Mappings["WebGL Enums:<br/>glBlendEquation[]<br/>glBlendFunctionColor[]<br/>glComparison[]<br/>glFilter[]"]
    
    GL --> DrawCalls["Drawing:<br/>gl.drawElements()<br/>gl.drawArrays()<br/>gl.clear()"]
    GL --> StateOps["State Changes:<br/>gl.blendFunc()<br/>gl.depthFunc()<br/>gl.cullFace()"]
```

Sources: [src/platform/graphics/webgl/webgl-graphics-device.js:81-367]()

**Key Characteristics:**

1. **Immediate State Management**: WebGL state changes are applied immediately via `gl.*` calls [src/platform/graphics/webgl/webgl-graphics-device.js:1119-1177]()

2. **Extension Initialization**: Queries and enables optional WebGL extensions at device creation [src/platform/graphics/webgl/webgl-graphics-device.js:814-896]()

3. **State Caching**: Tracks texture units, vertex buffers, and other state to avoid redundant GL calls [src/platform/graphics/webgl/webgl-graphics-device.js:769-813]()

4. **Enum Mappings**: Maintains lookup tables to convert engine constants to WebGL enums [src/platform/graphics/webgl/webgl-graphics-device.js:252-367]()

**Drawing Pipeline:**

```mermaid
sequenceDiagram
    participant App as Application
    participant Device as WebglGraphicsDevice
    participant GL as WebGL2Context
    
    App->>Device: setShader(shader)
    Device->>GL: gl.useProgram(program)
    
    App->>Device: setVertexBuffer(vb)
    Device->>GL: gl.bindBuffer(ARRAY_BUFFER, buffer)
    Device->>GL: gl.vertexAttribPointer(...)
    
    App->>Device: setBlendState(state)
    Device->>GL: gl.blendFunc(src, dst)
    Device->>GL: gl.blendEquation(op)
    
    App->>Device: draw(primitive, indexBuffer)
    Device->>GL: gl.drawElements(mode, count, type, offset)
```

Sources: [src/platform/graphics/webgl/webgl-graphics-device.js:1336-1416]()

### WebGPU Backend

The `WebgpuGraphicsDevice` class [src/platform/graphics/webgpu/webgpu-graphics-device.js:49-1143]() implements the graphics device using WebGPU's explicit pipeline state model. Unlike WebGL's immediate mode, WebGPU requires pre-compiled pipeline state objects (PSOs) and command buffer submission.

**WebGPU Device Architecture**

```mermaid
graph TB
    WGPUD["WebgpuGraphicsDevice"]
    
    WGPUD --> WGPU["wgpu<br/>(GPUDevice)"]
    WGPUD --> Pipeline["renderPipeline<br/>(WebgpuRenderPipeline)<br/>PSO Caching"]
    WGPUD --> Commands["Command Submission:<br/>commandEncoder<br/>commandBuffers[]"]
    WGPUD --> Context["gpuContext<br/>(GPUCanvasContext)"]
    
    Pipeline --> Cache["Pipeline Cache:<br/>14-component hash<br/>GPURenderPipeline objects"]
    
    Commands --> Submit["submit():<br/>Queue command buffers<br/>to GPUQueue"]
    
    Context --> BackBuffer["getCurrentTexture():<br/>Current frame backbuffer"]
```

Sources: [src/platform/graphics/webgpu/webgpu-graphics-device.js:49-526]()

**Key Characteristics:**

1. **Pipeline State Objects**: Render state is compiled into PSOs that are cached by hash [src/platform/graphics/webgpu/webgpu-render-pipeline.js:200-267]()

2. **Command Buffer Model**: Drawing commands are recorded into command buffers and submitted in batches [src/platform/graphics/webgpu/webgpu-graphics-device.js:513-526]()

3. **Bind Groups**: Resources are organized into bind groups (View, Mesh, Material) [src/platform/graphics/webgpu/webgpu-graphics-device.js:644-659]()

4. **Explicit Synchronization**: Resource updates and GPU execution are explicitly synchronized [src/platform/graphics/webgpu/webgpu-graphics-device.js:472-526]()

**Drawing Pipeline:**

```mermaid
sequenceDiagram
    participant App as Application
    participant Device as WebgpuGraphicsDevice
    participant Pipeline as WebgpuRenderPipeline
    participant Encoder as GPUCommandEncoder
    participant Queue as GPUQueue
    
    App->>Device: setShader(shader)
    Note over Device: Store shader reference
    
    App->>Device: setVertexBuffer(vb)
    Device->>Encoder: passEncoder.setVertexBuffer()
    
    App->>Device: setBindGroup(index, bindGroup)
    Device->>Encoder: passEncoder.setBindGroup()
    
    App->>Device: draw(primitive, indexBuffer)
    Device->>Pipeline: get(primitive, formats, shader, state)
    Pipeline-->>Device: GPURenderPipeline (cached)
    Device->>Encoder: passEncoder.setPipeline(pipeline)
    Device->>Encoder: passEncoder.draw()
    
    App->>Device: frameEnd()
    Device->>Encoder: finish()
    Encoder-->>Device: GPUCommandBuffer
    Device->>Queue: submit([commandBuffer])
```

Sources: [src/platform/graphics/webgpu/webgpu-graphics-device.js:702-750](), [src/platform/graphics/webgpu/webgpu-render-pipeline.js:109-267]()

### Null Backend

The `NullGraphicsDevice` [src/platform/graphics/null/null-graphics-device.js:14-149]() provides a no-operation implementation for headless testing and CI environments. It implements all required methods but performs no actual rendering.

Sources: [src/platform/graphics/null/null-graphics-device.js:14-71]()

## State Management

The graphics device manages rendering state through dedicated state objects that encapsulate related settings. This approach provides type safety and reduces the number of method parameters.

**State Object Hierarchy**

```mermaid
graph TB
    Device["GraphicsDevice"]
    
    Device --> Blend["blendState<br/>(BlendState)"]
    Device --> Depth["depthState<br/>(DepthState)"]
    Device --> Stencil["stencilFront, stencilBack<br/>(StencilParameters)"]
    Device --> Cull["cullMode<br/>(number)"]
    
    Blend --> BlendProps["Properties:<br/>blend (enabled)<br/>colorOp, alphaOp<br/>colorSrcFactor, colorDstFactor<br/>alphaSrcFactor, alphaDstFactor"]
    
    Depth --> DepthProps["Properties:<br/>test (enabled)<br/>write (enabled)<br/>func (comparison)"]
    
    Stencil --> StencilProps["Properties:<br/>func, ref, readMask<br/>fail, zfail, zpass<br/>writeMask"]
```

Sources: [src/platform/graphics/graphics-device.js:390-418](), [src/platform/graphics/blend-state.js:1-185](), [src/platform/graphics/depth-state.js:1-112](), [src/platform/graphics/stencil-parameters.js:1-146]()

### State Application

State changes are deferred and batched in WebGPU (compiled into PSOs) but applied immediately in WebGL:

| Backend | Blend State | Depth State | Stencil State |
|---------|-------------|-------------|---------------|
| **WebGL** | `gl.blendFunc()`, `gl.blendEquation()` | `gl.depthFunc()`, `gl.depthMask()` | `gl.stencilFunc()`, `gl.stencilOp()` |
| **WebGPU** | Compiled into `GPURenderPipeline` | Compiled into `GPURenderPipeline` | Compiled into `GPURenderPipeline` |

Sources: [src/platform/graphics/webgl/webgl-graphics-device.js:1119-1177](), [src/platform/graphics/webgpu/webgpu-render-pipeline.js:200-267]()

## Resource Creation Interface

The graphics device provides a unified interface for creating GPU resources. The base class defines high-level resource types (Texture, Shader, etc.) while backends provide implementation wrappers.

**Resource Creation Flow**

```mermaid
graph LR
    User["User Code"]
    
    User -->|"new Texture(device, options)"| Tex["Texture<br/>(Platform Agnostic)"]
    Tex -->|"device.createTextureImpl(this)"| Factory["GraphicsDevice<br/>createTextureImpl()"]
    
    Factory -->|WebGL| WGLImpl["WebglTexture<br/>gl.createTexture()"]
    Factory -->|WebGPU| WGPUImpl["WebgpuTexture<br/>wgpu.createTexture()"]
    
    WGLImpl -->|stored in| Tex
    WGPUImpl -->|stored in| Tex
```

Sources: [src/platform/graphics/texture.js:234-308](), [src/platform/graphics/webgl/webgl-graphics-device.js:701-704](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:552-555]()

### Resource Types and Factory Methods

| Resource Type | Base Class | Factory Method | WebGL Impl | WebGPU Impl |
|--------------|------------|----------------|------------|-------------|
| **Texture** | `Texture` | `createTextureImpl()` | `WebglTexture` | `WebgpuTexture` |
| **Shader** | `Shader` | `createShaderImpl()` | `WebglShader` | `WebgpuShader` |
| **Vertex Buffer** | `VertexBuffer` | `createVertexBufferImpl()` | `WebglVertexBuffer` | `WebgpuVertexBuffer` |
| **Index Buffer** | `IndexBuffer` | `createIndexBufferImpl()` | `WebglIndexBuffer` | `WebgpuIndexBuffer` |
| **Render Target** | `RenderTarget` | `createRenderTargetImpl()` | `WebglRenderTarget` | `WebgpuRenderTarget` |
| **Uniform Buffer** | `UniformBuffer` | `createUniformBufferImpl()` | N/A (emulated) | `WebgpuUniformBuffer` |

The base resource classes maintain shared state and metadata while delegating API-specific operations to the implementation objects via their `impl` property.

Sources: [src/platform/graphics/graphics-device.js:548-561](), [src/platform/graphics/webgl/webgl-graphics-device.js:683-712](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:528-575]()

## Capability Detection

The graphics device provides a comprehensive capability detection system that queries hardware and API support at initialization. This allows the engine to adapt rendering techniques based on available features.

### Capability Properties

**Device Limits**

```mermaid
graph TB
    Caps["Device Capabilities"]
    
    Caps --> Limits["Size Limits:<br/>maxTextureSize<br/>maxCubeMapSize<br/>maxVolumeSize<br/>maxColorAttachments<br/>maxSamples"]
    
    Caps --> Format["Format Support:<br/>textureFloatRenderable<br/>textureHalfFloatRenderable<br/>textureFloatFilterable<br/>textureRG11B10Renderable"]
    
    Caps --> Features["Feature Flags:<br/>supportsCompute<br/>supportsUniformBuffers<br/>supportsMultiDraw<br/>supportsClipDistances<br/>supportsPrimitiveIndex"]
    
    Caps --> Extensions["Extensions (WebGL):<br/>extCompressedTextureS3TC<br/>extCompressedTextureETC<br/>extCompressedTextureASTC<br/>extTextureFilterAnisotropic"]
```

Sources: [src/platform/graphics/graphics-device.js:161-375]()

### Initialization and Detection

Capabilities are detected during device initialization and stored as boolean flags or numeric values:

**WebGL2 Capability Detection:**
- Queries extension support via `gl.getExtension()` [src/platform/graphics/webgl/webgl-graphics-device.js:814-896]()
- Checks shader precision support [src/platform/graphics/webgl/webgl-graphics-device.js:742-768]()
- Tests texture format support by attempting creation [src/platform/graphics/webgl/webgl-graphics-device.js:897-983]()

**WebGPU Capability Detection:**
- Requests optional features from `GPUAdapter` [src/platform/graphics/webgpu/webgpu-graphics-device.js:293-319]()
- Reads device limits from `GPUSupportedLimits` [src/platform/graphics/webgpu/webgpu-graphics-device.js:213-246]()
- All capabilities are explicitly declared at device creation

Sources: [src/platform/graphics/webgl/webgl-graphics-device.js:742-983](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:213-319]()

### Capability-Based Defines

Detected capabilities are exposed to shaders as preprocessor defines via `capsDefines`:

```mermaid
graph LR
    Runtime["Runtime Detection"]
    
    Runtime --> Caps["Device Capabilities:<br/>textureFloatFilterable<br/>supportsMultiDraw"]
    
    Caps --> Defines["capsDefines Map:<br/>'CAPS_TEXTURE_FLOAT_FILTERABLE'<br/>'CAPS_MULTI_DRAW'"]
    
    Defines --> Shader["Shader Compilation:<br/>#define CAPS_TEXTURE_FLOAT_FILTERABLE<br/>#define CAPS_MULTI_DRAW"]
```

This enables shaders to conditionally use features based on hardware support.

Sources: [src/platform/graphics/graphics-device.js:568-581]()

## Build System Integration

The graphics device abstraction leverages the build system to include or exclude backend code based on compile-time flags. This enables zero-overhead abstraction—unused backends are completely stripped from production builds.

**Build-Time Backend Selection**

```mermaid
graph TB
    Source["Source Code<br/>(Single Codebase)"]
    
    Source --> JSCC["jscc Plugin<br/>(Conditional Compilation)"]
    
    JSCC -->|"#if WEBGL2"| WebGLBuild["WebGL2 Build<br/>includes WebglGraphicsDevice"]
    JSCC -->|"#if WEBGPU"| WebGPUBuild["WebGPU Build<br/>includes WebgpuGraphicsDevice"]
    JSCC -->|Both flags| FullBuild["Full Build<br/>includes both backends"]
    
    WebGLBuild --> Strip1["strip Plugin<br/>removes debug code"]
    WebGPUBuild --> Strip2["strip Plugin<br/>removes debug code"]
    FullBuild --> Strip3["strip Plugin<br/>removes debug code"]
    
    Strip1 --> Output1["webgl-only bundle"]
    Strip2 --> Output2["webgpu-only bundle"]
    Strip3 --> Output3["full bundle"]
```

Sources: [rollup.config.mjs:1-505]()

### Conditional Compilation Patterns

Backend-specific code is wrapped in preprocessor directives that the `jscc` plugin evaluates at build time:

```javascript
// Example pattern from the codebase
// #if WEBGL2
import { WebglGraphicsDevice } from './webgl/webgl-graphics-device.js';
// #endif

// #if WEBGPU  
import { WebgpuGraphicsDevice } from './webgpu/webgpu-graphics-device.js';
// #endif
```

The build system defines these flags based on the target build configuration, allowing the bundler to perform dead code elimination.

**Build Configurations:**

| Build Type | WEBGL2 | WEBGPU | Output Size |
|------------|--------|--------|-------------|
| `webgl-only` | ✓ | ✗ | Smallest |
| `webgpu-only` | ✗ | ✓ | Smaller |
| `full` (default) | ✓ | ✓ | Largest |

This approach ensures that applications using only one backend don't pay the code size cost of the unused backend.

Sources: [rollup.config.mjs:1-100](), build system configuration

### Runtime Backend Selection

When both backends are included, device creation selects the appropriate backend based on availability and user preference:

```mermaid
graph TB
    Create["createGraphicsDevice(canvas, options)"]
    
    Create --> CheckPref{"options.preferWebGpu?"}
    
    CheckPref -->|Yes| CheckGPU{"WebGPU available?"}
    CheckPref -->|No| CheckGL{"WebGL2 available?"}
    
    CheckGPU -->|Yes| InitGPU["Initialize WebgpuGraphicsDevice"]
    CheckGPU -->|No| CheckGL
    
    CheckGL -->|Yes| InitGL["Initialize WebglGraphicsDevice"]
    CheckGL -->|No| Error["Throw Error:<br/>No compatible graphics API"]
```

The factory function attempts to create the preferred backend first, falling back to alternatives if unavailable.

Sources: [src/platform/graphics/graphics-device.js:485-546](), device creation logic

---

This graphics device abstraction provides a clean separation between the engine's high-level rendering logic and the underlying graphics APIs, enabling the PlayCanvas Engine to leverage both WebGL2's wide compatibility and WebGPU's modern capabilities from a single codebase.

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/framework/lightmapper/lightmapper.js
- src/platform/graphics/constants.js
- src/platform/graphics/graphics-device.js
- src/platform/graphics/null/null-graphics-device.js
- src/platform/graphics/render-target.js
- src/platform/graphics/texture-utils.js
- src/platform/graphics/texture.js
- src/platform/graphics/webgl/webgl-gpu-profiler.js
- src/platform/graphics/webgl/webgl-graphics-device.js
- src/platform/graphics/webgl/webgl-texture.js
- src/platform/graphics/webgpu/constants.js
- src/platform/graphics/webgpu/webgpu-gpu-profiler.js
- src/platform/graphics/webgpu/webgpu-graphics-device.js
- src/platform/graphics/webgpu/webgpu-mipmap-renderer.js
- src/platform/graphics/webgpu/webgpu-query-set.js
- src/platform/graphics/webgpu/webgpu-render-pipeline.js
- src/platform/graphics/webgpu/webgpu-render-target.js
- src/platform/graphics/webgpu/webgpu-texture.js
- src/scene/camera.js
- src/scene/composition/layer-composition.js
- src/scene/composition/render-action.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/renderer/forward-renderer.js
- src/scene/renderer/renderer.js
- src/scene/renderer/shadow-renderer.js
- src/scene/scene.js
- src/scene/skin.js

</details>



## Purpose and Scope

This document describes the rendering pipeline of the PlayCanvas Engine, which transforms scene data (mesh instances, lights, cameras) into GPU draw calls. The pipeline is orchestrated by the `ForwardRenderer` class and processes rendering through a layer-based composition system.

For information about the graphics device abstraction layer, see [Graphics Device Abstraction](#3.1). For lighting and shadow specifics, see [Lighting and Shadows](#3.3). For shader generation, see [Shader System](#3.4).

---

## Architecture Overview

The rendering pipeline follows a forward rendering approach implemented by the `ForwardRenderer` class. The `Scene` is organized into `Layer` objects managed by `LayerComposition`, which generates `RenderAction` objects that drive the rendering loop. Each `RenderAction` specifies a `Camera`, `Layer`, and rendering parameters (transparent/opaque, clear flags, etc.).

### ForwardRenderer Class Hierarchy

```mermaid
graph TB
    Renderer["Renderer<br/>(base class)"]
    ForwardRenderer["ForwardRenderer<br/>extends Renderer"]
    
    Renderer --> ForwardRenderer
    
    Renderer --> |"cullInstances()"| CULL["Culling Logic"]
    Renderer --> |"worldClustersAllocator"| WCA["WorldClustersAllocator"]
    Renderer --> |"lights[], localLights[]"| LIGHTS["Light Management"]
    
    ForwardRenderer --> |"render(comp)"| RENDER["Main Render Loop"]
    ForwardRenderer --> |"renderForwardLayer()"| LAYER["Layer Rendering"]
    ForwardRenderer --> |"renderForwardPrepareMaterials()"| MATPREP["Material Preparation"]
    ForwardRenderer --> |"renderForwardInternal()"| DRAWCALLS["Draw Call Execution"]
    ForwardRenderer --> |"dispatchGlobalLights()"| GLOBALS["Global Light Uniforms"]
    ForwardRenderer --> |"dispatchDirectLights()"| DIRS["Directional Lights"]
    ForwardRenderer --> |"dispatchLocalLights()"| LOCALS["Local Lights"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:75-145](), [src/scene/renderer/renderer.js:108-180]()

### High-Level Rendering Pipeline Flow

```mermaid
graph TB
    Scene["Scene<br/>scene.layers"]
    LayerComp["LayerComposition<br/>layerList[]<br/>_renderActions[]"]
    Layer["Layer<br/>meshInstances[]<br/>cameras[]<br/>_lights[]"]
    
    RenderAction["RenderAction<br/>camera: CameraComponent<br/>layer: Layer<br/>transparent: boolean"]
    
    ForwardRenderer["ForwardRenderer<br/>render(comp)"]
    
    Culling["cullInstances()<br/>Renderer.processingMeshInstances<br/>Layer._visibleInstances"]
    Sorting["sortInstances()<br/>_sortKeyForward<br/>_sortKeyDynamic"]
    
    ShadowPass["renderShadows()<br/>ShadowRenderer<br/>Light._renderData[]"]
    ClusterPass["updateClusters()<br/>RenderPassUpdateClustered<br/>WorldClusters"]
    
    MatPrep["renderForwardPrepareMaterials()<br/>_drawCallList<br/>getShaderInstance()"]
    DrawCalls["renderForwardInternal()<br/>device.setShader()<br/>device.draw()"]
    
    Scene --> LayerComp
    LayerComp --> Layer
    LayerComp --> RenderAction
    
    RenderAction --> ForwardRenderer
    ForwardRenderer --> Culling
    Culling --> Sorting
    Sorting --> ShadowPass
    ShadowPass --> ClusterPass
    ClusterPass --> MatPrep
    MatPrep --> DrawCalls
```

**Sources:** [src/scene/renderer/forward-renderer.js:746-850](), [src/scene/composition/layer-composition.js:200-400](), [src/scene/renderer/renderer.js:600-750]()

---

## LayerComposition and Rendering Order

The `LayerComposition` class manages the ordering of layers and cameras for rendering. It generates a list of `RenderAction` objects that define what to render, in what order, and with which camera.

### Key Classes

| Class | Purpose | File |
|-------|---------|------|
| `LayerComposition` | Manages layer ordering and generates render actions | [src/scene/composition/layer-composition.js:21-800]() |
| `Layer` | Contains mesh instances, lights, and cameras | [src/scene/layer.js:71-900]() |
| `RenderAction` | Represents one render operation (camera + layer + settings) | [src/scene/composition/render-action.js:13-100]() |

### Layer Organization

Layers are stored in `LayerComposition.layerList` and can be looked up by ID via `layerIdMap` or by name via `layerNameMap`. Each layer contains:

- **Mesh instances**: `Layer.meshInstances` (array) and `Layer.meshInstancesSet` (set)
- **Shadow casters**: `Layer.shadowCasters` and `Layer.shadowCastersSet`
- **Lights**: `Layer._lights` and `Layer._lightsSet`
- **Cameras**: `Layer.cameras` and `Layer.camerasSet`

**Sources:** [src/scene/layer.js:71-242](), [src/scene/composition/layer-composition.js:21-92]()

### RenderAction Generation

```mermaid
graph LR
    LC["LayerComposition"]
    SUBLAYERS["Opaque/Transparent Sublayers"]
    CAMERAS["Cameras (sorted by priority)"]
    RA["RenderAction[]"]
    
    LC --> SUBLAYERS
    LC --> CAMERAS
    SUBLAYERS --> RA
    CAMERAS --> RA
    
    RA --> |"camera: CameraComponent"| RENDER1["RenderAction"]
    RA --> |"layer: Layer"| RENDER1
    RA --> |"transparent: boolean"| RENDER1
    RA --> |"renderTarget: RenderTarget"| RENDER1
```

Each frame, `LayerComposition` updates its render actions by iterating through cameras (sorted by priority) and their associated layers. For each camera-layer pair, it creates render actions for both opaque and transparent sublayers.

**Sources:** [src/scene/composition/layer-composition.js:200-400]()

---

## Frame Rendering Flow

The `ForwardRenderer.render()` method orchestrates frame rendering by processing `RenderAction` objects generated by `LayerComposition`. Each action specifies what to render (layer + sublayer), how (camera + render target), and when (order in the action list).

### RenderAction Processing Sequence

```mermaid
sequenceDiagram
    participant App as AppBase
    participant FR as ForwardRenderer
    participant LC as LayerComposition
    participant RA as RenderAction
    participant L as Layer
    participant SR as ShadowRenderer
    participant Device as GraphicsDevice
    
    App->>FR: render(comp)
    FR->>FR: beginFrame()
    FR->>LC: _update()
    LC->>LC: Generate _renderActions[]
    LC-->>FR: return
    
    loop For each RenderAction in _renderActions
        FR->>RA: Get camera, layer, transparent
        FR->>FR: cullInstances(camera, layer)
        FR->>L: Get _visibleInstances[camera]
        FR->>FR: sortInstances(sublayer)
        
        alt Shadow maps need update
            FR->>SR: renderShadows(light, camera)
            SR->>Device: setRenderTarget(shadowRT)
            SR->>Device: draw() shadow casters
        end
        
        alt Clustered lighting enabled
            FR->>FR: updateClusters(camera, worldClusters)
        end
        
        FR->>FR: renderForwardLayer(camera, layer, transparent)
        FR->>FR: renderForwardPrepareMaterials()
        Note over FR: Builds _drawCallList with<br/>shader instances
        
        FR->>FR: renderForwardInternal()
        loop For each entry in _drawCallList
            FR->>Device: setShader(shaderInstance.shader)
            FR->>Device: setBlendState(material.blendState)
            FR->>Device: setDepthState(material.depthState)
            FR->>Device: draw(primitive, indexBuffer)
        end
    end
    
    FR->>FR: endFrame()
```

**Sources:** [src/scene/renderer/forward-renderer.js:746-850](), [src/scene/composition/layer-composition.js:390-450]()

### Key Rendering Methods

| Method | Purpose | Key Operations | Location |
|--------|---------|----------------|----------|
| `ForwardRenderer.render(comp)` | Main entry point for frame rendering | Iterates over `comp._renderActions[]`, processes each action | [src/scene/renderer/forward-renderer.js:746-850]() |
| `ForwardRenderer.renderForwardLayer(camera, rt, layer, transparent, pass, viewBindGroups, options)` | Renders one sublayer (opaque or transparent) | Calls `renderForwardPrepareMaterials()` then `renderForwardInternal()` | [src/scene/renderer/forward-renderer.js:746-850]() |
| `ForwardRenderer.renderForwardPrepareMaterials(camera, rt, drawCalls, sortedLights, layer, pass)` | First pass: validates materials and selects shaders | Builds `_drawCallList` with `MeshInstance.getShaderInstance()`, updates `material.updateUniforms()` | [src/scene/renderer/forward-renderer.js:490-575]() |
| `ForwardRenderer.renderForwardInternal(camera, preparedCalls, sortedLights, pass, drawCallback, flipFaces, viewBindGroups)` | Second pass: issues GPU draw calls | Calls `device.setShader()`, `material.setParameters()`, `device.draw()` for each mesh instance | [src/scene/renderer/forward-renderer.js:577-703]() |
| `ForwardRenderer.dispatchGlobalLights(scene)` | Sets scene-wide lighting uniforms | Sets `light_globalAmbient`, `skyboxIntensity`, `cubeMapRotationMatrix` | [src/scene/renderer/forward-renderer.js:162-180]() |
| `ForwardRenderer.dispatchDirectLights(dirs, mask, camera)` | Sets per-light uniforms for directional lights | Sets `light[i]_color`, `light[i]_direction`, shadow parameters | [src/scene/renderer/forward-renderer.js:234-310]() |

**Sources:** [src/scene/renderer/forward-renderer.js:75-850]()

---

## Culling and Visibility Determination

Frustum culling determines which `MeshInstance` objects are visible to a `Camera`. Results are cached per camera in `Layer._visibleInstances`, a `WeakMap<Camera, CulledInstances>`. The `Renderer.processingMeshInstances` set collects mesh instances that require CPU-side processing (skinning, morphing) before rendering.

### CulledInstances and Processing Flow

```mermaid
graph TB
    Layer["Layer<br/>meshInstances[]<br/>_visibleInstances: WeakMap"]
    Camera["Camera<br/>frustum: Frustum"]
    
    Renderer["Renderer<br/>cullInstances(camera, layer)<br/>processingMeshInstances: Set"]
    
    CulledInstances["CulledInstances<br/>opaque: MeshInstance[]<br/>transparent: MeshInstance[]"]
    
    MeshInstance["MeshInstance<br/>_isVisible(camera)<br/>aabb: BoundingBox<br/>material.blendType"]
    
    Layer --> |"Get from weakmap"| CulledInstances
    Camera --> |"frustum.containsAABB()"| MeshInstance
    
    Renderer --> |"Iterate meshInstances[]"| Layer
    Renderer --> |"Test visibility"| MeshInstance
    Renderer --> |"Store result"| CulledInstances
    Renderer --> |"Add if skinned/morphed"| Renderer
    
    MeshInstance --> |"Opaque if blendType=BLEND_NONE"| CulledInstances
    MeshInstance --> |"Transparent otherwise"| CulledInstances
```

**Sources:** [src/scene/renderer/renderer.js:600-750](), [src/scene/layer.js:48-62](), [src/scene/mesh-instance.js:600-650]()

### Culling Algorithm

The `Renderer.cullInstances(camera, layer)` method performs the following steps:

```mermaid
graph TD
    START["cullInstances(camera, layer)"]
    GET["Get layer.meshInstances[]"]
    CACHE["Check layer._visibleInstances<br/>WeakMap for camera"]
    
    START --> GET
    GET --> CACHE
    
    CACHE --> |"Not cached"| LOOP["For each MeshInstance mi"]
    LOOP --> ENABLED{"mi.enabled &&<br/>mi.visible?"}
    ENABLED --> |"No"| SKIP["Skip"]
    ENABLED --> |"Yes"| CULLCHECK{"mi.cull?"}
    
    CULLCHECK --> |"No"| VISIBLE["Add to visible"]
    CULLCHECK --> |"Yes"| FRUSTUM["mi._isVisible(camera)"]
    FRUSTUM --> |"Inside"| VISIBLE
    FRUSTUM --> |"Outside"| SKIP
    
    VISIBLE --> PROCESS{"mi.skinInstance ||<br/>mi.morphInstance?"}
    PROCESS --> |"Yes"| ADDPROC["Add to<br/>processingMeshInstances"]
    PROCESS --> |"No"| CLASSIFY
    ADDPROC --> CLASSIFY
    
    CLASSIFY --> TRANSP{"mi.material.blendType<br/>== BLEND_NONE?"}
    TRANSP --> |"Yes"| OPAQUE["Add to<br/>culledInstances.opaque[]"]
    TRANSP --> |"No"| TRANS["Add to<br/>culledInstances.transparent[]"]
    
    OPAQUE --> NEXT["Next MeshInstance"]
    TRANS --> NEXT
    SKIP --> NEXT
    NEXT --> |"More instances"| LOOP
    NEXT --> |"Done"| STORE["Store in<br/>layer._visibleInstances"]
```

**Sources:** [src/scene/renderer/renderer.js:659-750](), [src/scene/mesh-instance.js:1024-1070]()

### Visibility Testing

`MeshInstance._isVisible(camera)` performs AABB-frustum intersection:

1. Updates `MeshInstance.aabb` if `_aabbVer` is stale
2. Calls `camera.frustum.containsAABB(aabb)` 
3. Returns true if AABB intersects or is inside the frustum

For custom AABB (e.g., skinned meshes with `setCustomAabb()`), the custom AABB is used instead of the mesh's natural AABB.

**Sources:** [src/scene/mesh-instance.js:1024-1070](), [src/core/shape/frustum.js]()

---

## Sorting

After culling, visible mesh instances are sorted according to the layer's sort mode. Sorting affects rendering order and can impact performance and visual correctness (especially for transparency).

### Sort Modes

| Mode | Constant | Purpose | Sort Function |
|------|----------|---------|---------------|
| None | `SORTMODE_NONE` | No sorting | None |
| Manual | `SORTMODE_CUSTOM` | Use `drawOrder` property | `sortManual()` |
| Material/Mesh | `SORTMODE_MATERIALMESH` | Group by material and mesh | `sortMaterialMesh()` |
| Back to Front | `SORTMODE_BACK2FRONT` | Sort by distance (far to near) | `sortBackToFront()` |
| Front to Back | `SORTMODE_FRONT2BACK` | Sort by distance (near to far) | `sortFrontToBack()` |

**Sources:** [src/scene/layer.js:25-46](), [src/scene/constants.js:550-580]()

### Sort Key Generation

Each `MeshInstance` maintains sort keys:

- `_sortKeyForward`: Used for material/mesh sorting (64-bit key combining material ID, layer, and mesh ID)
- `_sortKeyDynamic`: Used for depth sorting (calculated per frame based on distance to camera)

**Sources:** [src/scene/mesh-instance.js:800-850]()

---

## Material and Shader Preparation

The renderer performs a two-pass process: pass 1 prepares materials and selects shader variants, pass 2 executes draw calls. This separation allows batching optimizations and minimizes state changes.

### Pass 1: Material Preparation and Shader Selection

`ForwardRenderer.renderForwardPrepareMaterials(camera, renderTarget, drawCalls, sortedLights, layer, pass)` builds a `_drawCallList` containing draw commands with their associated shader instances.

#### _drawCallList Structure

```mermaid
graph TB
    drawCallList["_drawCallList<br/>(global object)"]
    
    drawCallList --> |"drawCalls[]"| DC["MeshInstance[]"]
    drawCallList --> |"shaderInstances[]"| SI["ShaderInstance[]"]
    drawCallList --> |"isNewMaterial[]"| NM["boolean[]"]
    drawCallList --> |"lightMaskChanged[]"| LM["boolean[]"]
    
    DC --> |"One entry per<br/>visible mesh"| MeshInstance["MeshInstance<br/>material<br/>mesh<br/>parameters"]
    
    SI --> |"Compiled shader<br/>for this mesh"| ShaderInstance["ShaderInstance<br/>shader: Shader<br/>pass: number<br/>lightHash: number"]
    
    NM --> |"True if material<br/>changed from prev"| MatChange["Material switch<br/>requires state change"]
    
    LM --> |"True if light mask<br/>changed from prev"| LightChange["Light dispatch<br/>required"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:37-49](), [src/scene/renderer/forward-renderer.js:490-575]()

#### Material Preparation Flow

```mermaid
graph TD
    START["renderForwardPrepareMaterials()"]
    INPUT["Input: drawCalls[]<br/>(visible MeshInstances)"]
    CLEAR["_drawCallList.clear()"]
    
    START --> INPUT
    INPUT --> CLEAR
    CLEAR --> LOOP["For each MeshInstance"]
    
    LOOP --> INSTCHECK{"instancingData &&<br/>count <= 0?"}
    INSTCHECK --> |"Yes"| SKIP["Skip (no instances)"]
    INSTCHECK --> |"No"| ENSURE["ensureMaterial(device)"]
    
    ENSURE --> MATCHANGE{"material !== prevMaterial<br/>|| objDefs !== prevObjDefs?"}
    MATCHANGE --> |"Yes"| MATUPDATE["material.dirty?"]
    MATUPDATE --> |"Yes"| UPDATE["material.updateUniforms(device, scene)"]
    MATUPDATE --> |"No"| GETSHADER
    UPDATE --> |"Set dirty = false"| GETSHADER
    MATCHANGE --> |"No"| GETSHADER
    
    GETSHADER["getShaderInstance(pass, lightHash,<br/>scene, shaderParams, viewUBFormat,<br/>viewBGFormat, sortedLights)"]
    
    GETSHADER --> ADD["Add to _drawCallList:<br/>- drawCall<br/>- shaderInstance<br/>- isNewMaterial flag<br/>- lightMaskChanged flag"]
    
    ADD --> TRACK["Track prevMaterial,<br/>prevObjDefs,<br/>prevLightMask"]
    
    TRACK --> NEXT["Next MeshInstance"]
    SKIP --> NEXT
    NEXT --> |"More instances"| LOOP
    NEXT --> |"Done"| RETURN["Return _drawCallList"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:490-575]()

### Shader Variant Selection

`MeshInstance.getShaderInstance(pass, lightHash, scene, shaderParams, viewUBFormat, viewBGFormat, sortedLights)` retrieves or compiles the appropriate shader variant. The variant is determined by:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `pass` | Shader pass ID (e.g., `SHADER_FORWARD`, `SHADER_SHADOW`) | Determines which shader pass to use | 
| `lightHash` | `Layer.getLightHash(clusteredLightingEnabled)` | Hash of lights affecting the layer |
| `scene` | Current scene | Provides fog, gamma correction, ambient settings |
| `shaderParams` | `Camera.shaderParams` | Camera-specific shader parameters (fog, srgb, tonemapping) |
| `viewUBFormat` | `Renderer.viewUniformFormat` | View uniform buffer layout for UBO systems |
| `viewBGFormat` | `Renderer.viewBindGroupFormat` | View bind group format |
| `sortedLights` | `[directional[], omni[], spot[]]` | Lights for non-clustered rendering |

Shader instances are cached in `MeshInstance._shader[]` using the pass index as the key. The cache is invalidated when scene/material shader parameters change (tracked via `_shaderVersion`).

**Sources:** [src/scene/mesh-instance.js:765-840](), [src/scene/shader-lib/programs/lit-shader.js]()

### Pass 2: Draw Call Execution

`ForwardRenderer.renderForwardInternal(camera, preparedCalls, sortedLights, pass, drawCallback, flipFaces, viewBindGroups)` issues GPU draw commands:

```mermaid
graph TD
    START["renderForwardInternal()"]
    PREP["preparedCalls<br/>(from pass 1)"]
    
    START --> PREP
    PREP --> LOOP["For each entry i in preparedCalls"]
    
    LOOP --> GET["Get:<br/>- drawCall (MeshInstance)<br/>- shaderInstance<br/>- isNewMaterial flag<br/>- lightMaskChanged flag"]
    
    GET --> FAILED{"shaderInstance.shader.failed?"}
    FAILED --> |"Yes"| SKIP["Skip"]
    FAILED --> |"No"| NEWMAT{"isNewMaterial?"}
    
    NEWMAT --> |"Yes"| SETSHADER["device.setShader(shaderInstance.shader)"]
    SETSHADER --> SETMAT["material.setParameters(device)"]
    
    SETMAT --> LIGHTMASK{"lightMaskChanged?"}
    LIGHTMASK --> |"Yes"| DIRLIGHT["dispatchDirectLights(sortedLights, lightMask, camera)"]
    DIRLIGHT --> CLUSTERED{"clusteredLightingEnabled?"}
    CLUSTERED --> |"No"| LOCALLIGHT["dispatchLocalLights(sortedLights, lightMask, usedDirLights)"]
    LOCALLIGHT --> SETALPHA
    CLUSTERED --> |"Yes"| SETALPHA["alphaTestId.setValue(material.alphaTest)"]
    LIGHTMASK --> |"No"| SETALPHA
    
    SETALPHA --> BLEND["device.setBlendState(material.blendState)"]
    BLEND --> DEPTH["device.setDepthState(material.depthState)"]
    DEPTH --> A2C["device.setAlphaToCoverage(material.alphaToCoverage)"]
    
    NEWMAT --> |"No"| CULL
    A2C --> CULL["setupCullMode(camera._cullFaces, flipFactor, drawCall)"]
    
    CULL --> STENCIL["device.setStencilState(stencilFront, stencilBack)"]
    STENCIL --> PARAMS["drawCall.setParameters(device, passFlag)"]
    PARAMS --> MESHID["Resolve 'meshInstanceId' to drawCall.id"]
    
    MESHID --> VB["setVertexBuffers(device, mesh)"]
    VB --> MORPH["setMorphing(device, drawCall.morphInstance)"]
    MORPH --> SKIN["setSkinning(device, drawCall)"]
    SKIN --> INST{"instancingData?"}
    INST --> |"Yes"| INSTVB["device.setVertexBuffer(instancingData.vertexBuffer)"]
    INST --> |"No"| MATRICES
    INSTVB --> MATRICES["setMeshInstanceMatrices(drawCall, true)"]
    
    MATRICES --> SETUPUB["setupMeshUniformBuffers(shaderInstance)"]
    SETUPUB --> INDEX["Get indexBuffer = mesh.indexBuffer[style]"]
    INDEX --> CALLBACK["drawCallback?(drawCall, i)"]
    
    CALLBACK --> MULTIVIEW{"viewList (XR)?"}
    MULTIVIEW --> |"Yes"| XRLOOP["For each view in viewList"]
    XRLOOP --> XRVIEWPORT["device.setViewport(view.viewport)"]
    XRVIEWPORT --> XRBG["device.setBindGroup(BINDGROUP_VIEW, viewBindGroups[v])"]
    XRBG --> XRDRAW["device.draw(primitive, indexBuffer, count, indirectData, first, last)"]
    XRDRAW --> XRNEXT["Next view or done"]
    
    MULTIVIEW --> |"No"| DRAW["device.draw(primitive, indexBuffer, count, indirectData)"]
    XRNEXT --> RESTORE{"i < preparedCallsCount - 1 &&<br/>!isNewMaterial[i+1]?"}
    DRAW --> RESTORE
    RESTORE --> |"Yes"| RESTOREMAT["material.setParameters(device, drawCall.parameters)"]
    RESTORE --> |"No"| NEXT
    RESTOREMAT --> NEXT["Next draw call"]
    
    SKIP --> NEXT
    NEXT --> |"More calls"| LOOP
    NEXT --> |"Done"| END["Return"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:577-703]()

---

## Drawing Mesh Instances

The actual drawing of a mesh instance involves setting up GPU state and issuing a draw call.

### Draw Call Setup

```mermaid
graph TD
    START["Draw MeshInstance"]
    
    START --> SHADER["Set shader"]
    SHADER --> MAT["Set material parameters"]
    MAT --> LIGHTS["Dispatch light uniforms"]
    LIGHTS --> BLEND["Set blend state"]
    BLEND --> DEPTH["Set depth state"]
    DEPTH --> STENCIL["Set stencil state"]
    STENCIL --> CULL["Set cull mode"]
    CULL --> VB["Set vertex buffers"]
    VB --> IB["Set index buffer"]
    IB --> UB["Set uniform buffers"]
    UB --> MORPH["Set morphing"]
    MORPH --> SKIN["Set skinning"]
    SKIN --> MATRICES["Set mesh matrices"]
    MATRICES --> DRAW["device.draw()"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:577-703]()

### Key Methods in Draw Flow

| Method | Purpose | Location |
|--------|---------|----------|
| `device.setShader()` | Sets the shader program | [src/platform/graphics/graphics-device.js]() |
| `material.setParameters()` | Binds material textures and uniforms | [src/scene/materials/material.js]() |
| `Renderer.setVertexBuffers()` | Binds vertex data | [src/scene/renderer/renderer.js:1200-1250]() |
| `Renderer.setMorphing()` | Sets up morph target data | [src/scene/renderer/renderer.js:1250-1300]() |
| `Renderer.setSkinning()` | Sets up skinning data | [src/scene/renderer/renderer.js:1300-1350]() |
| `device.draw()` | Issues GPU draw command | [src/platform/graphics/graphics-device.js]() |

**Sources:** [src/scene/renderer/forward-renderer.js:625-695](), [src/scene/renderer/renderer.js:1100-1400]()

### Hardware Instancing

For instanced mesh instances, the renderer:

1. Checks `meshInstance.instancingData` is set
2. Validates `instancingData.count > 0`
3. Binds the instancing vertex buffer
4. Passes instance count to `device.draw()`

**Sources:** [src/scene/renderer/forward-renderer.js:645-650](), [src/scene/mesh-instance.js:900-1000]()

---

## Uniform Buffers and Bind Groups

Modern rendering APIs (WebGPU, WebGL2 with UBOs) use uniform buffers and bind groups for efficient uniform management.

### Bind Group Architecture

The engine uses three bind group slots:

| Slot | Constant | Purpose | Update Frequency |
|------|----------|---------|------------------|
| 0 | `BINDGROUP_VIEW` | View/camera uniforms | Per camera |
| 1 | `BINDGROUP_MESH` | Mesh uniforms (textures, samplers) | Per mesh instance |
| 2 | `BINDGROUP_MESH_UB` | Mesh uniform buffer | Per mesh instance |

**Sources:** [src/platform/graphics/constants.js:800-850]()

### View Bind Group

View bind groups contain uniforms that are constant for all draws with a camera:

- View matrix (`matrix_view`)
- Projection matrix (`matrix_projection`)
- View-projection matrix (`matrix_viewProjection`)
- Camera position (`view_position`)
- Camera parameters (`camera_params`)
- Viewport size (`viewport_size`)

### View Uniform Buffer Format

```mermaid
graph TD
    VBG["View BindGroup"]
    VUBF["View UniformBufferFormat"]
    VUB["View UniformBuffer"]
    
    VBG --> VUBF
    VUBF --> VUB
    
    VUBF --> |"matrix_view: mat4"| UF1["UniformFormat"]
    VUBF --> |"matrix_projection: mat4"| UF2["UniformFormat"]
    VUBF --> |"matrix_viewProjection: mat4"| UF3["UniformFormat"]
    VUBF --> |"view_position: vec3"| UF4["UniformFormat"]
    VUBF --> |"camera_params: vec4"| UF5["UniformFormat"]
```

The format is defined in `Renderer.viewUniformFormat` and created in `Renderer._createViewBindGroupFormat()`.

**Sources:** [src/scene/renderer/renderer.js:300-450]()

### Mesh Bind Group

Mesh bind groups contain per-mesh-instance data:

- Material textures (diffuse, normal, etc.)
- Samplers
- Mesh-specific uniform buffers (when using UBOs)

Each `ShaderInstance` maintains a `BindGroup` that is created on demand and cached.

**Sources:** [src/scene/mesh-instance.js:92-171]()

### Creating and Updating Bind Groups

```javascript
// View bind group creation (per camera)
const viewBindGroup = new BindGroup(device, viewBindGroupFormat);
viewBindGroup.defaultUniformBuffer.set(uniformData);
viewBindGroup.update();

// Mesh bind group (cached on shader instance)
const meshBindGroup = shaderInstance.getBindGroup(device);
material.setParameters(device); // Binds textures to bind group
```

**Sources:** [src/scene/renderer/renderer.js:850-950]()

---

## Light Dispatch

Before rendering, the renderer dispatches light parameters to shader uniforms. Light dispatch differs based on whether clustered lighting is enabled.

### Non-Clustered Light Dispatch

For non-clustered lighting, `ForwardRenderer.dispatchDirectLights()` and `ForwardRenderer.dispatchLocalLights()` set per-light uniforms:

```mermaid
graph TD
    DISPATCH["dispatchDirectLights()"]
    LIGHTS["Directional Lights[]"]
    MASK["Filter by lightMask"]
    
    DISPATCH --> LIGHTS
    LIGHTS --> MASK
    MASK --> LOOP["For each light"]
    
    LOOP --> COLOR["light_color"]
    LOOP --> DIR["light_direction"]
    LOOP --> SHADOW["light_shadowMap"]
    LOOP --> MATRIX["light_shadowMatrix"]
    LOOP --> PARAMS["light_shadowParams"]
```

Each light gets a set of uniforms (e.g., `light0_color`, `light1_color`, etc.).

**Sources:** [src/scene/renderer/forward-renderer.js:234-310](), [src/scene/renderer/forward-renderer.js:465-487]()

### Clustered Light Dispatch

With clustered lighting enabled, light data is stored in structured buffers and accessed via compute shaders. The `RenderPassUpdateClustered` handles this.

**Sources:** [src/scene/renderer/render-pass-update-clustered.js]()

---

## Shadow Rendering Integration

Shadow map rendering is integrated into the render action loop. Before rendering a layer with a camera, the renderer checks if shadow maps need updating.

### Shadow Rendering Flow

```mermaid
sequenceDiagram
    participant Renderer as ForwardRenderer
    participant SR as ShadowRenderer
    participant Light
    participant Camera
    participant Device as GraphicsDevice
    
    Renderer->>SR: Check if shadows need update
    SR->>Light: shadowUpdateMode check
    
    alt Shadow needs update
        SR->>SR: cullShadowCasters()
        SR->>Device: Set shadow render target
        SR->>Device: Clear depth buffer
        
        loop For each shadow caster
            SR->>Device: Set shader (SHADER_SHADOW)
            SR->>Device: Draw shadow mesh
        end
        
        SR->>Device: Restore render target
    end
    
    Renderer->>Renderer: Continue with main rendering
```

**Sources:** [src/scene/renderer/shadow-renderer.js:140-300]()

### Shadow Map Caching

The `ShadowMapCache` manages shadow map reuse across frames. Shadow maps are only re-rendered when:

- `Light.shadowUpdateMode` is `SHADOWUPDATE_REALTIME`
- `Light.shadowUpdateMode` is `SHADOWUPDATE_THISFRAME` (single frame update)
- The light or shadow casters have moved

**Sources:** [src/scene/renderer/shadow-map-cache.js]()

---

## XR and Multi-View Rendering

For XR (VR/AR) rendering, the pipeline supports rendering to multiple views (left eye, right eye) in a single pass.

### Multi-View Draw Calls

When `camera.xr.views.list` is populated, `renderForwardInternal()` loops over each view:

```javascript
if (viewList) {
    for (let v = 0; v < viewList.length; v++) {
        const view = viewList[v];
        device.setViewport(view.viewport);
        device.setBindGroup(BINDGROUP_VIEW, viewBindGroups[v]);
        device.draw(mesh.primitive, indexBuffer, instancingData?.count, indirectData, first, last);
    }
}
```

Each view has its own viewport and view bind group with independent view/projection matrices.

**Sources:** [src/scene/renderer/forward-renderer.js:662-687]()

---

## Performance Considerations

The rendering pipeline includes several optimizations:

### Material Batching

Consecutive draw calls with the same material are batched to minimize state changes. The renderer tracks when materials change via `preparedCalls.isNewMaterial[]`.

**Sources:** [src/scene/renderer/forward-renderer.js:595-603]()

### Static Batching

Mesh instances marked as static (`isStatic = true`) can be combined into a single draw call using the batch manager.

**Sources:** [src/scene/batching/batch-manager.js]()

### Frustum Culling

Culling prevents processing and drawing of off-screen objects. Each `MeshInstance` has a world-space AABB that is tested against the camera frustum.

**Sources:** [src/scene/mesh-instance.js:1100-1150]()

### Sort Key Optimization

The `_sortKeyForward` is a 64-bit integer that allows fast sorting by material and mesh without string comparisons.

**Sources:** [src/scene/mesh-instance.js:800-850]()

---

## Statistics and Profiling

The `ForwardRenderer` tracks rendering statistics:

| Statistic | Property | Description |
|-----------|----------|-------------|
| Draw calls | `_forwardDrawCalls` | Total forward render draw calls |
| Instanced draws | `_instancedDrawCalls` | Number of instanced draw calls |
| Material switches | `_materialSwitches` | Number of material changes |
| Shadow draw calls | `_shadowDrawCalls` | Shadow map draw calls |
| Shadow map updates | `_shadowMapUpdates` | Number of shadow maps updated |

**Sources:** [src/scene/renderer/forward-renderer.js:87-92]()

These statistics can be queried for performance monitoring and optimization.

---

# Page: Layer Composition and Post Effects

# Layer Composition and Post Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/camera/post-effect-queue.js
- src/framework/lightmapper/lightmapper.js
- src/platform/graphics/constants.js
- src/platform/graphics/graphics-device.js
- src/platform/graphics/null/null-graphics-device.js
- src/platform/graphics/render-target.js
- src/platform/graphics/texture-utils.js
- src/platform/graphics/texture.js
- src/platform/graphics/webgl/webgl-gpu-profiler.js
- src/platform/graphics/webgl/webgl-graphics-device.js
- src/platform/graphics/webgl/webgl-texture.js
- src/platform/graphics/webgpu/constants.js
- src/platform/graphics/webgpu/webgpu-gpu-profiler.js
- src/platform/graphics/webgpu/webgpu-graphics-device.js
- src/platform/graphics/webgpu/webgpu-mipmap-renderer.js
- src/platform/graphics/webgpu/webgpu-query-set.js
- src/platform/graphics/webgpu/webgpu-render-pipeline.js
- src/platform/graphics/webgpu/webgpu-render-target.js
- src/platform/graphics/webgpu/webgpu-texture.js
- src/scene/composition/layer-composition.js
- src/scene/composition/render-action.js
- src/scene/layer.js
- src/scene/renderer/forward-renderer.js
- src/scene/renderer/renderer.js
- src/scene/renderer/shadow-renderer.js

</details>



This document describes the layer composition system and post-effect rendering in the PlayCanvas Engine. Layer composition controls the order in which layers and cameras render the scene, while post effects apply screen-space processing to rendered output. For information about individual layers and their properties, see [Layer](#page-for-layers-if-exists). For information about the forward rendering pipeline that executes these operations, see [Rendering Pipeline](#3.2).

## Purpose and Scope

The layer composition system organizes the scene into renderable layers and determines the order in which cameras render them. It generates a sequence of render actions that the forward renderer executes each frame. Post effects are screen-space effects applied to camera output, managed by the `PostEffectQueue` class attached to individual cameras.

---

## Layer Composition Architecture

### LayerComposition Class

`LayerComposition` is the central class that manages the collection of layers and cameras in a scene. It maintains sorted lists of layers and generates render actions that define the frame's rendering sequence.

**Key Properties:**
- `layerList` - Sorted array of `Layer` objects in render order
- `subLayerList` - Boolean array indicating transparent (true) or opaque (false) sublayers
- `cameras` - Array of `CameraComponent` objects
- `_renderActions` - Array of `RenderAction` objects defining the actual rendering sequence

**Core Structure:**

```mermaid
graph TB
    subgraph "LayerComposition"
        LC[LayerComposition]
        LL[layerList: Layer[]]
        SL[subLayerList: boolean[]]
        CA[cameras: CameraComponent[]]
        RA[_renderActions: RenderAction[]]
        
        LC --> LL
        LC --> SL
        LC --> CA
        LC --> RA
    end
    
    subgraph "Layer Management"
        LIM[layerIdMap: Map]
        LNM[layerNameMap: Map]
        
        LC --> LIM
        LC --> LNM
    end
    
    subgraph "Methods"
        Push["push(layer, transparent)"]
        Insert["insert(layer, index, transparent)"]
        Remove["remove(layer, transparent)"]
        GetById["getLayerById(id)"]
        Update["_update()"]
        
        LC --> Push
        LC --> Insert
        LC --> Remove
        LC --> GetById
        LC --> Update
    end
    
    Update -.generates.-> RA
```

Sources: [src/scene/composition/layer-composition.js:1-450]()

### Layer Structure

Each `Layer` represents a renderable subset of the scene containing mesh instances, lights, and cameras with specific render settings.

**Layer Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `id` | `number` | Unique identifier |
| `name` | `string` | Layer name |
| `enabled` | `boolean` | Whether the layer is active |
| `meshInstances` | `MeshInstance[]` | Visible mesh instances |
| `shadowCasters` | `MeshInstance[]` | Shadow-casting instances |
| `_lights` | `Light[]` | Lights affecting this layer |
| `cameras` | `CameraComponent[]` | Cameras rendering this layer |
| `opaqueSortMode` | `number` | Sorting method for opaque objects |
| `transparentSortMode` | `number` | Sorting method for transparent objects |
| `_clearColorBuffer` | `boolean` | Clear color when rendering |
| `_clearDepthBuffer` | `boolean` | Clear depth when rendering |
| `_clearStencilBuffer` | `boolean` | Clear stencil when rendering |

Sources: [src/scene/layer.js:71-363]()

### RenderAction Class

`RenderAction` represents a single rendering operation in the frame, combining a camera, layer, and render settings.

```mermaid
graph LR
    RA[RenderAction]
    
    RA --> Camera["camera: CameraComponent"]
    RA --> Layer["layer: Layer"]
    RA --> Trans["transparent: boolean"]
    RA --> RT["renderTarget: RenderTarget"]
    RA --> Lights["lightClusters: WorldClusters"]
    
    RA --> Clear["clearColor/Depth/Stencil"]
    RA --> First["firstCameraUse: boolean"]
    RA --> Last["lastCameraUse: boolean"]
    RA --> Passes["useCameraPasses: boolean"]
```

Sources: [src/scene/composition/render-action.js:1-82]()

---

## Render Action Generation

The `LayerComposition._update()` method generates the `_renderActions` array by analyzing the layer and camera configuration. This happens automatically when layers or cameras are added/removed or when composition is marked dirty.

**Render Action Generation Process:**

```mermaid
sequenceDiagram
    participant LC as LayerComposition
    participant L as Layer
    participant C as CameraComponent
    participant RA as RenderAction
    
    LC->>LC: _update()
    LC->>L: Check _dirtyComposition
    
    loop For each Layer
        L->>LC: Get cameras[]
        loop For each Camera in Layer
            LC->>C: Get camera.postEffects
            
            alt Has PostEffects
                LC->>RA: Create RenderAction
                RA->>RA: Set camera, layer
                RA->>RA: renderTarget = postEffects.inputRT
            else No PostEffects
                LC->>RA: Create RenderAction
                RA->>RA: Set camera, layer
                RA->>RA: renderTarget = camera.renderTarget
            end
            
            LC->>RA: Set clear flags
            LC->>RA: Set firstCameraUse, lastCameraUse
            LC->>LC: Add to _renderActions
        end
    end
    
    LC->>LC: Sort _renderActions by priority
```

**Key Generation Logic:**

1. **Camera Collection** - Walk all layers and collect unique cameras into `cameras` array
2. **Action Creation** - For each layer-camera pair:
   - Create `RenderAction` with camera, layer, transparent flag
   - Set render target (camera RT or post-effect input RT)
   - Determine clear flags from first layer use
   - Mark first/last camera usage for resource management
3. **Sorting** - Sort actions by camera priority, then layer order
4. **Sublayer Handling** - Each layer can generate two actions (opaque, transparent)

Sources: [src/scene/composition/layer-composition.js:138-295]()

---

## Layer Rendering Order

Layers are rendered in the order they appear in `layerList`. Each layer can be split into opaque and transparent sublayers, controlled by the `subLayerList` array.

**Sorting Modes:**

| Constant | Value | Description |
|----------|-------|-------------|
| `SORTMODE_NONE` | 0 | No sorting |
| `SORTMODE_MANUAL` | 1 | Sort by `drawOrder` property |
| `SORTMODE_MATERIALMESH` | 2 | Sort by material and mesh ID |
| `SORTMODE_BACK2FRONT` | 3 | Sort by distance (far to near) |
| `SORTMODE_FRONT2BACK` | 4 | Sort by distance (near to far) |

**Layer Clear Behavior:**

```mermaid
graph TB
    subgraph "First Layer for Camera"
        Clear["Clear Flags Set"]
        ClearColor["clearColorBuffer = true"]
        ClearDepth["clearDepthBuffer = true"]
        ClearStencil["clearStencilBuffer = true"]
        
        Clear --> ClearColor
        Clear --> ClearDepth
        Clear --> ClearStencil
    end
    
    subgraph "Subsequent Layers"
        NoClear["Use Layer Settings"]
        LayerCC["layer._clearColorBuffer"]
        LayerCD["layer._clearDepthBuffer"]
        LayerCS["layer._clearStencilBuffer"]
        
        NoClear --> LayerCC
        NoClear --> LayerCD
        NoClear --> LayerCS
    end
    
    FirstCheck{"Is First Layer\nfor Camera?"}
    FirstCheck -->|Yes| Clear
    FirstCheck -->|No| NoClear
```

Sources: [src/scene/composition/layer-composition.js:196-250]()

---

## Post Effects System

Post effects apply screen-space processing to rendered camera output. Each camera can have a `PostEffectQueue` that manages a chain of post-effect passes.

### PostEffectQueue Architecture

The `PostEffectQueue` class manages multiple `PostEffect` instances for a camera, creating intermediate render targets and chaining effects together.

**PostEffectQueue Structure:**

```mermaid
graph TB
    subgraph "PostEffectQueue"
        PEQ[PostEffectQueue]
        Effects["effects: PostEffectEntry[]"]
        Dest["destinationRenderTarget: RenderTarget"]
        Enabled["enabled: boolean"]
        
        PEQ --> Effects
        PEQ --> Dest
        PEQ --> Enabled
    end
    
    subgraph "PostEffectEntry"
        Entry[PostEffectEntry]
        Effect["effect: PostEffect"]
        Input["inputTarget: RenderTarget"]
        Output["outputTarget: RenderTarget"]
        
        Entry --> Effect
        Entry --> Input
        Entry --> Output
    end
    
    Effects --> Entry
    
    subgraph "Render Targets"
        RT1["RT: Scene Output"]
        RT2["RT: Effect 1 Output"]
        RT3["RT: Effect 2 Output"]
        Final["Final Output"]
        
        RT1 -->|input| Effect
        Effect -->|output| RT2
        RT2 -->|input| Effect
        Effect -->|output| RT3
        RT3 --> Final
    end
```

Sources: [src/framework/components/camera/post-effect-queue.js:1-280]()

### PostEffectQueue Methods

**Key Methods:**

| Method | Description |
|--------|-------------|
| `addEffect(effect)` | Adds a post effect to the queue |
| `removeEffect(effect)` | Removes a post effect from the queue |
| `_allocateColorBuffer(format, name)` | Creates a render target texture |
| `_createOffscreenTarget(useDepth, hdr)` | Creates an offscreen render target |
| `_resizeOffscreenTarget(rt)` | Resizes render target when viewport changes |
| `enable()` | Enables the post effect queue |
| `disable()` | Disables the post effect queue |

**Render Target Creation:**

Post effect render targets are created with dimensions matching the camera's viewport:

```javascript
width = Math.floor(rect.z * (renderTarget?.width ?? device.width))
height = Math.floor(rect.w * (renderTarget?.height ?? device.height))
```

The first effect in the queue receives a render target with depth buffer enabled. Subsequent effects use color-only targets unless they specifically request depth.

Sources: [src/framework/components/camera/post-effect-queue.js:71-145]()

### Post Effect Integration with Rendering

When a camera has post effects enabled, the layer composition modifies render actions to redirect output to the post effect input target.

**Post Effect Rendering Flow:**

```mermaid
sequenceDiagram
    participant FR as ForwardRenderer
    participant LC as LayerComposition
    participant RA as RenderAction
    participant PEQ as PostEffectQueue
    participant PE as PostEffect
    participant RT as RenderTarget
    
    FR->>LC: buildFrameGraph(frameGraph, composition)
    LC->>RA: Get _renderActions
    
    loop For each RenderAction
        alt Has PostEffects
            RA->>PEQ: Get camera.postEffects
            RA->>RT: renderTarget = inputRT
            FR->>FR: renderForwardLayer(camera, inputRT, layer)
            
            PEQ->>PE: Iterate effects[]
            loop For each PostEffect
                PE->>PE: render(inputRT, outputRT)
                PE->>RT: Output to next effect's input
            end
            
            PE->>RT: Final output to destinationRT
        else No PostEffects
            RA->>RT: renderTarget = camera.renderTarget
            FR->>FR: renderForwardLayer(camera, renderTarget, layer)
        end
    end
```

Sources: [src/scene/renderer/forward-renderer.js:885-1001](), [src/framework/components/camera/post-effect-queue.js:152-238]()

---

## Integration with Forward Renderer

The `ForwardRenderer.buildFrameGraph()` method consumes render actions from the layer composition and creates render passes for the frame graph.

**Frame Graph Construction:**

```mermaid
graph TB
    subgraph "ForwardRenderer.buildFrameGraph()"
        Start[Start]
        GetActions["Get layerComposition._renderActions"]
        
        Start --> GetActions
    end
    
    subgraph "Action Processing"
        LoopRA["For each RenderAction"]
        CheckPasses{"useCameraPasses?"}
        
        GetActions --> LoopRA
        LoopRA --> CheckPasses
    end
    
    subgraph "Camera Render Passes"
        CameraPasses["Schedule camera.renderPasses"]
        CustomPass["RenderPassCustom"]
        
        CheckPasses -->|Yes| CameraPasses
        CameraPasses --> CustomPass
    end
    
    subgraph "Standard Layer Rendering"
        CheckFirst{"First layer\nfor camera?"}
        CreatePass["Create RenderPassForward"]
        SetRT["Set renderTarget from action"]
        SetClear["Set clear flags"]
        SetCamera["Set camera"]
        SetLayer["Set layer"]
        AddPass["Add to frameGraph"]
        
        CheckPasses -->|No| CheckFirst
        CheckFirst --> CreatePass
        CreatePass --> SetRT
        SetRT --> SetClear
        SetClear --> SetCamera
        SetCamera --> SetLayer
        SetLayer --> AddPass
    end
    
    subgraph "Post Effects"
        CheckPE{"Has PostEffects?"}
        CreatePEPass["Create RenderPassPostprocessing"]
        SetPEQueue["Set postEffectQueue"]
        AddPEPass["Add to frameGraph"]
        
        AddPass --> CheckPE
        CheckPE -->|Yes| CreatePEPass
        CreatePEPass --> SetPEQueue
        SetPEQueue --> AddPEPass
    end
```

**Render Pass Types:**

| Pass Type | Class | Purpose |
|-----------|-------|---------|
| Forward | `RenderPassForward` | Renders layer geometry |
| Postprocessing | `RenderPassPostprocessing` | Applies post effects |
| UpdateClustered | `RenderPassUpdateClustered` | Updates clustered lighting |
| ShadowLocal | `RenderPassShadowLocal` | Renders local light shadows |
| ShadowDirectional | `RenderPassShadowDirectional` | Renders directional light shadows |

Sources: [src/scene/renderer/forward-renderer.js:885-1001]()

---

## Render Action Properties

Each `RenderAction` contains the complete state needed to execute a rendering operation:

**RenderAction State:**

```mermaid
graph LR
    subgraph "Camera State"
        Cam["camera: CameraComponent"]
        CamRT["Camera RenderTarget"]
        CamPostFX["Camera PostEffects"]
        
        Cam --> CamRT
        Cam --> CamPostFX
    end
    
    subgraph "Layer State"
        Lay["layer: Layer"]
        Trans["transparent: boolean"]
        MeshInst["Mesh Instances"]
        Lights["Split Lights"]
        
        Lay --> Trans
        Lay --> MeshInst
        Lay --> Lights
    end
    
    subgraph "Render State"
        RT["renderTarget: RenderTarget"]
        ClearC["clearColor: boolean"]
        ClearD["clearDepth: boolean"]
        ClearS["clearStencil: boolean"]
        
        RT --> ClearC
        RT --> ClearD
        RT --> ClearS
    end
    
    subgraph "Lighting State"
        LC["lightClusters: WorldClusters"]
        LightsV["Visible Lights"]
        
        LC --> LightsV
    end
    
    RA[RenderAction] --> Cam
    RA --> Lay
    RA --> RT
    RA --> LC
    
    subgraph "Usage Flags"
        First["firstCameraUse: boolean"]
        Last["lastCameraUse: boolean"]
        Passes["useCameraPasses: boolean"]
    end
    
    RA --> First
    RA --> Last
    RA --> Passes
```

Sources: [src/scene/composition/render-action.js:13-82]()

---

## Layer Composition Update Cycle

The layer composition automatically updates when changes occur, rebuilding the render action sequence.

**Update Triggers:**

1. **Layer Added/Removed** - `push()`, `insert()`, `remove()` methods mark composition dirty
2. **Camera Added/Removed** - Layer camera changes mark composition dirty
3. **Layer Properties Changed** - Clear flags, enabled state mark `layer._dirtyComposition`
4. **Manual Marking** - `markDirty()` forces an update

**Update Process:**

```mermaid
graph TB
    Start["Composition Modified"]
    CheckDirty{"_dirty flag\nset?"}
    CheckLayers{"Any layer\n_dirtyComposition?"}
    
    Start --> CheckDirty
    CheckDirty -->|No| CheckLayers
    CheckLayers -->|No| End[Skip Update]
    
    CheckDirty -->|Yes| Update[_update]
    CheckLayers -->|Yes| Update
    
    Update --> ClearFlag["Clear _dirty flag"]
    ClearFlag --> ClearLayerFlags["Clear layer._dirtyComposition"]
    ClearLayerFlags --> CollectCameras["Collect unique cameras"]
    CollectCameras --> DestroyActions["Destroy old RenderActions"]
    DestroyActions --> BuildActions["Build new RenderActions"]
    BuildActions --> SortActions["Sort by priority"]
    SortActions --> FireEvent["Fire 'update' event"]
    FireEvent --> Complete[Update Complete]
```

Sources: [src/scene/composition/layer-composition.js:138-295]()

---

## Post Effect Render Target Management

Post effects require careful render target management to chain effects together efficiently.

**Render Target Allocation Strategy:**

```mermaid
graph TB
    subgraph "Effect Chain"
        Scene["Scene Render"]
        E1["Effect 1"]
        E2["Effect 2"]
        E3["Effect 3"]
        Final["Final Output"]
    end
    
    subgraph "Render Targets"
        RT1["Input RT\n(with depth)"]
        RT2["Intermediate RT 1\n(color only)"]
        RT3["Intermediate RT 2\n(color only)"]
        DestRT["Destination RT\nor Backbuffer"]
    end
    
    Scene -->|output| RT1
    RT1 -->|input| E1
    E1 -->|output| RT2
    RT2 -->|input| E2
    E2 -->|output| RT3
    RT3 -->|input| E3
    E3 -->|output| DestRT
    DestRT --> Final
```

**Format Selection:**

- **LDR Output**: `PIXELFORMAT_RGBA8` or `PIXELFORMAT_SRGBA8` (if backbuffer is sRGB)
- **HDR Output**: `PIXELFORMAT_RGBA16F` or `PIXELFORMAT_RGBA32F` (based on device capabilities)

Post effect render targets match the camera viewport dimensions and are recreated when the viewport changes.

Sources: [src/framework/components/camera/post-effect-queue.js:101-140]()

---

## Summary

The layer composition and post effects system provides flexible control over rendering order and screen-space processing:

- **LayerComposition** organizes layers and cameras into a sorted render sequence
- **RenderAction** objects define individual rendering operations with complete state
- **Layer** objects group mesh instances, lights, and cameras with specific render settings
- **PostEffectQueue** chains screen-space effects with automatic render target management
- **ForwardRenderer** consumes render actions and generates frame graph passes

This architecture enables complex rendering scenarios including multiple cameras, layered rendering, and post-processing effects while maintaining efficient resource usage.

Sources: [src/scene/composition/layer-composition.js:1-450](), [src/scene/composition/render-action.js:1-82](), [src/framework/components/camera/post-effect-queue.js:1-280](), [src/scene/renderer/forward-renderer.js:885-1001]()

---

# Page: Lighting and Shadows

# Lighting and Shadows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/framework/lightmapper/lightmapper.js
- src/platform/graphics/constants.js
- src/platform/graphics/graphics-device.js
- src/platform/graphics/null/null-graphics-device.js
- src/platform/graphics/render-target.js
- src/platform/graphics/texture-utils.js
- src/platform/graphics/texture.js
- src/platform/graphics/webgl/webgl-gpu-profiler.js
- src/platform/graphics/webgl/webgl-graphics-device.js
- src/platform/graphics/webgl/webgl-texture.js
- src/platform/graphics/webgpu/constants.js
- src/platform/graphics/webgpu/webgpu-gpu-profiler.js
- src/platform/graphics/webgpu/webgpu-graphics-device.js
- src/platform/graphics/webgpu/webgpu-mipmap-renderer.js
- src/platform/graphics/webgpu/webgpu-query-set.js
- src/platform/graphics/webgpu/webgpu-render-pipeline.js
- src/platform/graphics/webgpu/webgpu-render-target.js
- src/platform/graphics/webgpu/webgpu-texture.js
- src/scene/camera.js
- src/scene/composition/layer-composition.js
- src/scene/composition/render-action.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/renderer/forward-renderer.js
- src/scene/renderer/renderer.js
- src/scene/renderer/shadow-renderer.js
- src/scene/scene.js
- src/scene/skin.js

</details>



## Purpose and Scope

This document covers the lighting and shadow systems in the PlayCanvas Engine, including light types, shadow rendering techniques, shadow map management, and integration with the rendering pipeline. For information about how materials respond to lighting, see [Materials](#3.5). For the overall rendering architecture, see [Rendering Pipeline](#3.2).

The lighting system provides dynamic scene illumination through multiple light types, while the shadow system handles real-time shadow map generation, atlasing, and rendering. Both systems integrate with clustered lighting for efficient multi-light rendering.

---

## Light Architecture

### Light Class Hierarchy

The lighting system is organized around the `Light` class [src/scene/light.js:136]() and its integration with the Entity-Component System through `LightComponent` [src/framework/components/light/component.js:61]().

```mermaid
graph TB
    subgraph ECS["Entity-Component System"]
        Entity["Entity"]
        LightComp["LightComponent<br/>component.js"]
        LightSys["LightComponentSystem<br/>system.js"]
    end
    
    subgraph CoreLight["Core Light System"]
        LightClass["Light<br/>light.js:136"]
        LightRenderData["LightRenderData<br/>light.js:70"]
    end
    
    subgraph LightProps["Light Properties"]
        TypeProp["_type: number<br/>LIGHTTYPE_DIRECTIONAL/OMNI/SPOT"]
        ColorProp["_color: Color<br/>_intensity: number<br/>_luminance: number"]
        ShadowProp["_castShadows: boolean<br/>_shadowType: number<br/>_shadowResolution: number"]
        AttenuationProp["attenuationStart: number<br/>attenuationEnd: number"]
    end
    
    subgraph LayerSys["Layer System"]
        LayerClass["Layer"]
        LayerComp["LayerComposition"]
    end
    
    Entity -->|addComponent| LightComp
    LightComp -->|data.light| LightClass
    LightSys -->|manages| LightComp
    
    LightClass --> TypeProp
    LightClass --> ColorProp
    LightClass --> ShadowProp
    LightClass --> AttenuationProp
    LightClass -->|_renderData[]| LightRenderData
    
    LightClass -->|layers Set| LayerClass
    LayerClass --> LayerComp
```

**Light Class Structure**

The `Light` class stores all light properties and shadow rendering state:

| Property | Type | Purpose |
|----------|------|---------|
| `_type` | `number` | Light type constant (directional/omni/spot) |
| `_color` | `Color` | Light color in sRGB space |
| `_intensity` | `number` | Brightness multiplier (non-physical units) |
| `_luminance` | `number` | Physical luminance in lux (lm/m²) |
| `_castShadows` | `boolean` | Whether light casts shadows |
| `_shadowType` | `number` | Shadow filtering technique (PCF/VSM/PCSS) |
| `_shadowResolution` | `number` | Shadow map resolution |
| `_renderData` | `LightRenderData[]` | Per-face/cascade shadow render state |
| `layers` | `Set<Layer>` | Layers this light affects |

**Sources:**
- [src/scene/light.js:136-307]()
- [src/framework/components/light/component.js:61-100]()
- [src/framework/components/light/system.js:18-34]()

---

### Light Types and Configuration

```mermaid
graph TB
    subgraph DirectionalLight["Directional Light (LIGHTTYPE_DIRECTIONAL=0)"]
        DirConst["constants.js:<br/>LIGHTTYPE_DIRECTIONAL"]
        DirProps["Direction: Entity -Y axis<br/>Position: Ignored<br/>Attenuation: None"]
        DirCascades["numCascades: 1-4<br/>cascadeBlend: 0-1<br/>cascadeDistribution: 0-1"]
    end
    
    subgraph OmniLight["Omni Light (LIGHTTYPE_OMNI=1)"]
        OmniConst["constants.js:<br/>LIGHTTYPE_OMNI"]
        OmniProps["Position: Entity position<br/>Direction: N/A<br/>6-face cubemap shadows"]
        OmniAttn["attenuationStart: number<br/>attenuationEnd: number"]
    end
    
    subgraph SpotLight["Spot Light (LIGHTTYPE_SPOT=2)"]
        SpotConst["constants.js:<br/>LIGHTTYPE_SPOT"]
        SpotProps["Position: Entity position<br/>Direction: Entity -Y axis<br/>Single shadow map"]
        SpotAngles["_innerConeAngle: degrees<br/>_outerConeAngle: degrees<br/>_innerConeAngleCos: cos(angle)"]
    end
    
    subgraph CommonProps["Common Properties (Light class)"]
        ColorProps["_color: Color (sRGB)<br/>_colorLinear: Float32Array(3)<br/>_intensity: number<br/>_luminance: number"]
        MaskProps["mask: number<br/>MASK_AFFECT_DYNAMIC=1<br/>MASK_AFFECT_LIGHTMAPPED=2<br/>MASK_BAKE=4"]
        PhysUnits["_usePhysicalUnits: boolean<br/>scene.physicalUnits controls"]
    end
    
    DirConst --> DirProps
    DirProps --> DirCascades
    
    OmniConst --> OmniProps
    OmniProps --> OmniAttn
    
    SpotConst --> SpotProps
    SpotProps --> SpotAngles
    
    DirConst --> ColorProps
    OmniConst --> ColorProps
    SpotConst --> ColorProps
    
    ColorProps --> PhysUnits
    ColorProps --> MaskProps
```

**Light Type Configuration**

The `lightTypes` object [src/scene/light.js:42-47]() maps string names to type constants:

```javascript
const lightTypes = {
    'directional': LIGHTTYPE_DIRECTIONAL,  // 0
    'omni': LIGHTTYPE_OMNI,                // 1
    'point': LIGHTTYPE_OMNI,               // 1 (alias)
    'spot': LIGHTTYPE_SPOT                 // 2
};
```

**Light Type Comparison**

| Property | Directional | Omni | Spot |
|----------|------------|------|------|
| Constant | `LIGHTTYPE_DIRECTIONAL` (0) | `LIGHTTYPE_OMNI` (1) | `LIGHTTYPE_SPOT` (2) |
| Direction Source | Entity -Y axis | N/A | Entity -Y axis |
| Position Source | Ignored | Entity position | Entity position |
| Attenuation | None | `attenuationStart/End` | `attenuationStart/End` |
| Shadow Faces | 1-4 (cascades) | 6 (cubemap) | 1 |
| Cone Angles | N/A | N/A | `_innerConeAngle`, `_outerConeAngle` |
| Typical Use | Sun, global lighting | Point sources, bulbs | Flashlights, spotlights |

**Physical vs Non-Physical Units**

When `scene.physicalUnits` is `true` [src/scene/scene.js:248-251]():
- `_luminance` property is used instead of `_intensity`
- Directional lights: luminance in lux (lm/m²)
- Local lights (omni/spot): total luminous flux in lumens (lm)
- Color conversion accounts for physical light intensity

**Sources:**
- [src/scene/constants.js:504-518]() (light type constants)
- [src/scene/light.js:42-47]() (lightTypes mapping)
- [src/scene/light.js:203-259]() (light properties)
- [src/scene/light.js:432-451]() (type setter)
- [src/framework/components/light/component.js:139-164]() (component type property)

---

### Light Shapes and Area Lights

```mermaid
graph TB
    subgraph "Light Shape Types"
        Punctual["LIGHTSHAPE_PUNCTUAL<br/>(default point source)"]
        Rect["LIGHTSHAPE_RECT<br/>(rectangular area)"]
        Disk["LIGHTSHAPE_DISK<br/>(circular area)"]
        Sphere["LIGHTSHAPE_SPHERE<br/>(spherical area)"]
    end
    
    subgraph "Shape Properties"
        ShapeDims["Entity scale defines<br/>shape dimensions"]
        LTCRendering["LTC (Linearly Transformed Cosines)<br/>for area light rendering"]
    end
    
    subgraph "Shader Integration"
        SetLTCDir["setLTCDirectionalLight()<br/>(forward-renderer.js)"]
        SetLTCPos["setLTCPositionalLight()<br/>(forward-renderer.js)"]
        LightWidth["lightWidth uniform"]
        LightHeight["lightHeight uniform"]
    end
    
    Punctual --> ShapeDims
    Rect --> ShapeDims
    Disk --> ShapeDims
    Sphere --> ShapeDims
    
    ShapeDims --> LTCRendering
    
    Rect --> SetLTCDir
    Rect --> SetLTCPos
    Disk --> SetLTCDir
    Disk --> SetLTCPos
    Sphere --> SetLTCDir
    Sphere --> SetLTCPos
    
    SetLTCDir --> LightWidth
    SetLTCDir --> LightHeight
    SetLTCPos --> LightWidth
    SetLTCPos --> LightHeight
```

**Area Light Implementation**

Area lights extend beyond punctual (point) sources to provide more realistic lighting with soft shadows and better specular highlights. The engine uses Linearly Transformed Cosines (LTC) to efficiently render area lights.

When a non-punctual shape is set:
1. The entity's world transform defines the area light's dimensions
2. Half-width and half-height vectors are computed and passed to shaders
3. Specialized shader code evaluates the area light's contribution

**Sources:**
- [src/scene/light.js:249]() (shape property)
- [src/scene/light.js:453-470]() (shape setter)
- [src/scene/renderer/forward-renderer.js:215-232]() (directional area light setup)
- [src/scene/renderer/forward-renderer.js:312-324]() (positional area light setup)

---

## Shadow System Architecture

### Shadow Type Overview

```mermaid
graph TB
    subgraph "Shadow Filtering Techniques"
        PCF["PCF (Percentage Closer Filtering)"]
        VSM["VSM (Variance Shadow Maps)"]
        PCSS["PCSS (Percentage Closer Soft Shadows)"]
    end
    
    subgraph "PCF Variants"
        PCF1_32F["SHADOW_PCF1_32F<br/>(single sample, 32-bit)"]
        PCF3_32F["SHADOW_PCF3_32F<br/>(3x3 kernel, 32-bit)"]
        PCF1_16F["SHADOW_PCF1_16F<br/>(single sample, 16-bit)"]
        PCF3_16F["SHADOW_PCF3_16F<br/>(3x3 kernel, 16-bit)"]
    end
    
    subgraph "VSM Variants"
        VSM_16F["SHADOW_VSM_16F<br/>(half-float)"]
        VSM_32F["SHADOW_VSM_32F<br/>(full float)"]
        VsmBlur["vsmBlurSize<br/>vsmBlurMode<br/>(BLUR_GAUSSIAN)"]
    end
    
    subgraph "PCSS Variant"
        PCSS_32F["SHADOW_PCSS_32F<br/>(soft shadows with penumbra)"]
        Penumbra["penumbraSize<br/>penumbraFalloff<br/>shadowSamples"]
    end
    
    PCF --> PCF1_32F
    PCF --> PCF3_32F
    PCF --> PCF1_16F
    PCF --> PCF3_16F
    
    VSM --> VSM_16F
    VSM --> VSM_32F
    VSM --> VsmBlur
    
    PCSS --> PCSS_32F
    PCSS --> Penumbra
    
    subgraph "Format Selection"
        DeviceCaps["GraphicsDevice capabilities"]
        Fallback["Automatic fallback:<br/>PCSS->PCF3<br/>VSM32->VSM16->PCF3"]
    end
    
    VSM_32F --> DeviceCaps
    VSM_16F --> DeviceCaps
    PCSS_32F --> DeviceCaps
    DeviceCaps --> Fallback
```

**Shadow Type Selection**

The engine automatically selects appropriate shadow types based on device capabilities:
- **PCF**: Depth-buffer based filtering, most compatible
- **VSM**: Color-buffer based, allows blur filtering, requires float render targets
- **PCSS**: Contact-hardening soft shadows, requires filterable float targets

**Sources:**
- [src/scene/constants.js:569-626]() (shadow type constants)
- [src/scene/light.js:221]() (shadow type property)
- [src/scene/light.js:483-524]() (shadow type setter with fallbacks)

---

### Shadow Renderer Architecture

The shadow rendering system is implemented through specialized renderer classes that handle different shadow map types and atlas management.

```mermaid
graph TB
    subgraph ShadowBase["ShadowRenderer (shadow-renderer.js:68)"]
        BaseClass["ShadowRenderer"]
        BaseFunc["createShadowCamera()<br/>cullShadowCasters()<br/>renderShadows()<br/>applyVsmBlur()"]
        BaseProps["device: GraphicsDevice<br/>renderer: Renderer<br/>lightTextureAtlas: LightTextureAtlas"]
    end
    
    subgraph LocalShadow["ShadowRendererLocal (shadow-renderer-local.js)"]
        LocalClass["ShadowRendererLocal extends ShadowRenderer"]
        LocalFunc["cull()<br/>render()<br/>allocateAtlasSlots()"]
        LocalTarget["Omni: 6 faces<br/>Spot: 1 face"]
    end
    
    subgraph DirShadow["ShadowRendererDirectional (shadow-renderer-directional.js)"]
        DirClass["ShadowRendererDirectional extends ShadowRenderer"]
        DirFunc["cull()<br/>render()<br/>calculateCascades()"]
        DirTarget["1-4 cascades per light"]
    end
    
    subgraph ShadowMgmt["Shadow Management"]
        CacheClass["ShadowMapCache<br/>shadow-map-cache.js"]
        AtlasClass["LightTextureAtlas<br/>light-texture-atlas.js"]
        CacheFunc["Caches RenderTargets<br/>Manages resolution"]
        AtlasFunc["Packs shadow maps<br/>Allocates viewports"]
    end
    
    subgraph Integration["Integration Point (Renderer)"]
        RendererClass["Renderer<br/>renderer.js:176"]
        RendererInit["constructor():<br/>shadowRenderer = new ShadowRenderer()<br/>shadowRendererLocal = new ShadowRendererLocal()<br/>shadowRendererDirectional = new ShadowRendererDirectional()"]
    end
    
    BaseClass --> BaseFunc
    BaseClass --> BaseProps
    
    LocalClass --> LocalFunc
    LocalClass --> LocalTarget
    LocalClass -.extends.-> BaseClass
    
    DirClass --> DirFunc
    DirClass --> DirTarget
    DirClass -.extends.-> BaseClass
    
    LocalClass --> AtlasClass
    AtlasClass --> AtlasFunc
    
    DirClass --> CacheClass
    CacheClass --> CacheFunc
    
    RendererClass --> RendererInit
    RendererInit --> BaseClass
    RendererInit --> LocalClass
    RendererInit --> DirClass
    RendererInit --> AtlasClass
    RendererInit --> CacheClass
```

**Shadow Renderer Class Responsibilities**

| Class | File | Purpose | Key Methods |
|-------|------|---------|-------------|
| `ShadowRenderer` | shadow-renderer.js:68 | Base shadow functionality | `createShadowCamera()`, `cullShadowCasters()`, `renderShadows()`, `applyVsmBlur()` |
| `ShadowRendererLocal` | shadow-renderer-local.js | Omni/spot shadows with atlas | `cull()`, `render()`, `allocateAtlasSlots()` |
| `ShadowRendererDirectional` | shadow-renderer-directional.js | Directional shadows with cascades | `cull()`, `render()`, `calculateCascades()` |
| `ShadowMapCache` | shadow-map-cache.js | RenderTarget caching | Cache management, resolution scaling |
| `LightTextureAtlas` | light-texture-atlas.js | Atlas packing | Viewport allocation, slot management |

**Renderer Initialization**

The `Renderer` class [src/scene/renderer/renderer.js:176]() creates shadow system instances:

```javascript
this.shadowRenderer = new ShadowRenderer(this, lightTextureAtlas);
this.shadowRendererLocal = new ShadowRendererLocal(this, this.shadowRenderer, lightTextureAtlas);
this.shadowRendererDirectional = new ShadowRendererDirectional(this, this.shadowRenderer, shadowMapCache);
```

**Sources:**
- [src/scene/renderer/shadow-renderer.js:68-113]()
- [src/scene/renderer/shadow-renderer-local.js]()
- [src/scene/renderer/shadow-renderer-directional.js]()
- [src/scene/renderer/renderer.js:176-195]()

---

### Shadow Map Rendering Pipeline

```mermaid
graph TB
    subgraph "Frame Setup"
        BeginFrame["Begin Frame<br/>(clear shadow state)"]
        CullLights["Cull Lights<br/>(per camera)"]
        AllocAtlas["Allocate Atlas Slots<br/>(local lights)"]
    end
    
    subgraph "Per-Light Shadow Rendering"
        CheckUpdate["Check shadowUpdateMode<br/>(REALTIME/THISFRAME/NONE)"]
        GetRenderData["Get/Create LightRenderData<br/>(per face/cascade)"]
        SetupShadowCam["Setup Shadow Camera<br/>(projection, viewport)"]
        CullCasters["Cull Shadow Casters<br/>(_cullShadowCastersInternal)"]
        RenderShadowMap["Render Shadow Map<br/>(renderShadows)"]
        VsmBlur["VSM Blur Pass<br/>(applyVsmBlur, optional)"]
    end
    
    subgraph "Shadow Data Setup"
        ComputeShadowMatrix["Compute Shadow Matrix<br/>(view-projection)"]
        SetBiasParams["Set Bias Parameters<br/>(shadowBias, normalOffsetBias)"]
        AtlasViewport["Store Atlas Viewport<br/>(for shader uniforms)"]
    end
    
    subgraph "Shader Integration"
        BindShadowMap["Bind Shadow Map Texture<br/>(lightShadowMapId)"]
        SetShadowMatrix["Set Shadow Matrix<br/>(lightShadowMatrixId)"]
        SetShadowParams["Set Shadow Parameters<br/>(lightShadowParamsId)"]
    end
    
    BeginFrame --> CullLights
    CullLights --> AllocAtlas
    AllocAtlas --> CheckUpdate
    
    CheckUpdate --> GetRenderData
    GetRenderData --> SetupShadowCam
    SetupShadowCam --> CullCasters
    CullCasters --> RenderShadowMap
    RenderShadowMap --> VsmBlur
    
    VsmBlur --> ComputeShadowMatrix
    ComputeShadowMatrix --> SetBiasParams
    SetBiasParams --> AtlasViewport
    
    AtlasViewport --> BindShadowMap
    BindShadowMap --> SetShadowMatrix
    SetShadowMatrix --> SetShadowParams
```

**Shadow Rendering Process**

Each shadow-casting light follows this rendering pipeline:

1. **Update Check**: Determine if shadow needs rendering based on `shadowUpdateMode`
2. **Render Data**: Access or create `LightRenderData` for each shadow face/cascade
3. **Shadow Camera**: Configure shadow camera's projection and render target viewport
4. **Culling**: Cull shadow-casting mesh instances visible to shadow camera
5. **Rendering**: Render depth/color to shadow map with shadow shader pass
6. **VSM Blur**: For VSM shadow types, apply Gaussian blur to reduce aliasing
7. **Uniforms**: Compute and upload shadow matrix and parameters for main rendering

**Sources:**
- [src/scene/renderer/shadow-renderer.js:141-195]() (shadow caster culling)
- [src/scene/renderer/shadow-renderer.js:270-336]() (shadow rendering)
- [src/scene/light.js:70-129]() (LightRenderData class)

---

### Light Render Data and Shadow Cameras

Each light maintains shadow rendering state through `LightRenderData` instances [src/scene/light.js:70-129](), which store per-face or per-cascade shadow map information.

```mermaid
graph TB
    subgraph LRDClass["LightRenderData (light.js:70)"]
        Constructor["constructor(camera, face, light)"]
        Props["light: Light<br/>camera: Camera<br/>face: number<br/>shadowCamera: Camera<br/>shadowMatrix: Mat4<br/>shadowViewport: Vec4<br/>shadowScissor: Vec4<br/>visibleCasters: MeshInstance[]<br/>viewBindGroups: BindGroup[]"]
        Methods["destroy()<br/>get shadowBuffer()"]
    end
    
    subgraph ShadowCamCreation["Shadow Camera Creation (shadow-renderer.js:115)"]
        CreateFunc["ShadowRenderer.createShadowCamera(shadowType, lightType, face)"]
        CamTypes["Returns Camera with appropriate projection"]
    end
    
    subgraph CameraTypes["Camera Projection Types"]
        OrthoProj["Directional:<br/>OrthographicCamera<br/>PROJECTION_ORTHOGRAPHIC"]
        PerspProj["Omni/Spot:<br/>PerspectiveCamera<br/>PROJECTION_PERSPECTIVE"]
        OmniConfig["Omni: 90° FOV<br/>6 faces (cubemap)"]
        SpotConfig["Spot: matches _outerConeAngle<br/>1 face"]
    end
    
    subgraph LightStorage["Light Storage (light.js:297)"]
        LightClass["Light"]
        RenderDataProp["_renderData: LightRenderData[]<br/>Indexed by camera/face:<br/>- Directional: [camera][cascade]<br/>- Omni: [face] (0-5)<br/>- Spot: [0]"]
    end
    
    Constructor --> Props
    Props --> Methods
    
    CreateFunc --> CamTypes
    
    CamTypes --> OrthoProj
    CamTypes --> PerspProj
    PerspProj --> OmniConfig
    PerspProj --> SpotConfig
    
    LightClass --> RenderDataProp
    RenderDataProp --> Constructor
```

**LightRenderData Structure**

The `LightRenderData` class [src/scene/light.js:70-129]() stores per-face shadow state:

```javascript
class LightRenderData {
    constructor(camera, face, light) {
        this.light = light;                      // Owning light
        this.camera = camera;                    // Camera (directional only)
        this.shadowCamera = ShadowRenderer.createShadowCamera(...);
        this.shadowMatrix = new Mat4();          // View-projection matrix
        this.shadowViewport = new Vec4();        // (x, y, width, height)
        this.shadowScissor = new Vec4();         // Scissor rect
        this.projectionCompensation = 0;         // PCSS depth compensation
        this.face = face;                        // Face/cascade index
        this.visibleCasters = [];                // Culled mesh instances
        this.viewBindGroups = [];                // Uniform bind groups
    }
    
    get shadowBuffer() {
        const rt = this.shadowCamera.renderTarget;
        return this.light._isPcf ? rt.depthBuffer : rt.colorBuffer;
    }
}
```

**Shadow Camera Configuration**

Shadow cameras are created by `ShadowRenderer.createShadowCamera()` [src/scene/renderer/shadow-renderer.js:115-139]():

| Light Type | Projection | FOV/Ortho | Faces | Notes |
|------------|------------|-----------|-------|-------|
| Directional | Orthographic | Covers scene bounds | 1-4 (cascades) | Per-camera culling |
| Omni | Perspective | 90° | 6 (cubemap) | Shared across cameras |
| Spot | Perspective | Matches `_outerConeAngle` | 1 | Shared across cameras |

**Light._renderData Array**

Each `Light` maintains a `_renderData` array [src/scene/light.js:297]():
- **Directional**: Multi-dimensional, indexed by camera then cascade
- **Omni**: 6 entries (cubemap faces 0-5)
- **Spot**: 1 entry

**Sources:**
- [src/scene/light.js:70-129]() (LightRenderData class)
- [src/scene/renderer/shadow-renderer.js:115-139]() (createShadowCamera)
- [src/scene/light.js:297]() (_renderData array)
- [src/scene/light.js:420-430]() (numShadowFaces getter)

---

### Cascade Shadow Maps

```mermaid
graph TB
    subgraph "Cascade Configuration"
        NumCascades["numCascades: 1-4<br/>(directional only)"]
        CascadeViewports["directionalCascades[]<br/>(atlas viewports)"]
        Distribution["cascadeDistribution: 0-1<br/>(logarithmic vs uniform)"]
        Blend["cascadeBlend: 0-1<br/>(blend between levels)"]
    end
    
    subgraph "Cascade Data"
        MatrixPalette["_shadowMatrixPalette<br/>(Float32Array 4x16)"]
        CascadeDistances["_shadowCascadeDistances<br/>(Float32Array 4)"]
        Splits["Camera frustum splits<br/>(computed per frame)"]
    end
    
    subgraph "Atlas Layout"
        Layout1["1 cascade: Full atlas"]
        Layout2["2 cascades: 2x1 grid"]
        Layout3["3 cascades: 2x2 (3 used)"]
        Layout4["4 cascades: 2x2 grid"]
    end
    
    subgraph "Shader Usage"
        SampleCascade["Sample appropriate cascade<br/>(based on fragment depth)"]
        BlendCascades["Optional blend at borders<br/>(reduces seams)"]
    end
    
    NumCascades --> CascadeViewports
    NumCascades --> Distribution
    NumCascades --> Blend
    
    CascadeViewports --> Layout1
    CascadeViewports --> Layout2
    CascadeViewports --> Layout3
    CascadeViewports --> Layout4
    
    NumCascades --> MatrixPalette
    NumCascades --> CascadeDistances
    Distribution --> Splits
    Splits --> CascadeDistances
    
    MatrixPalette --> SampleCascade
    CascadeDistances --> SampleCascade
    Blend --> BlendCascades
```

**Cascade Shadow Map Implementation**

Cascade shadow maps improve directional light shadow quality by using multiple shadow maps at different distances:

1. **Cascade Split**: Camera frustum is split into multiple regions
2. **Distribution**: `cascadeDistribution` controls split distances (0=uniform, 1=logarithmic)
3. **Atlas Packing**: Multiple cascades packed into single shadow map texture
4. **Matrix Palette**: Each cascade has its own shadow matrix stored in a float array
5. **Shader Selection**: Fragment depth determines which cascade to sample
6. **Blending**: Optional blending between cascades reduces visible seams

The cascade viewports are pre-computed as:
```
1 cascade:  [(0,0,1,1)]
2 cascades: [(0,0,0.5,0.5), (0,0.5,0.5,0.5)]
3 cascades: [(0,0,0.5,0.5), (0,0.5,0.5,0.5), (0.5,0,0.5,0.5)]
4 cascades: 2x2 grid
```

**Sources:**
- [src/scene/light.js:49-55]() (cascade viewport definitions)
- [src/scene/light.js:241-246]() (cascade properties)
- [src/scene/light.js:372-384]() (numCascades setter)
- [src/scene/renderer/forward-renderer.js:279-282]() (cascade uniforms)

---

### Shadow Map Atlas Management

```mermaid
graph TB
    subgraph "LightTextureAtlas"
        Atlas["LightTextureAtlas<br/>(light-texture-atlas.js)"]
        AtlasTexture["Shadow Map Texture<br/>(shared by local lights)"]
        Allocator["Slot allocation<br/>(viewport packing)"]
    end
    
    subgraph "Per-Light Atlas State"
        Light["Light"]
        AtlasViewport["_atlasViewport: Vec4<br/>(x, y, width, height)"]
        ViewportAllocated["atlasViewportAllocated: bool<br/>(frame allocation flag)"]
        SlotIndex["atlasSlotIndex: int<br/>(persistent slot hint)"]
        AtlasVersion["atlasVersion: int<br/>(invalidation tracking)"]
    end
    
    subgraph "Frame Allocation Process"
        BeginFrame["Begin frame<br/>(clear allocation flags)"]
        RequestSlot["Light requests atlas slot<br/>(based on screen size)"]
        PackSlots["Pack slots into atlas<br/>(bin packing algorithm)"]
        UpdateViewport["Update light viewport<br/>(pixel coordinates)"]
        RenderToSlot["Render shadow to<br/>allocated region"]
    end
    
    subgraph "Shader Binding"
        AtlasUniform["Bind atlas texture<br/>(lightShadowMapId)"]
        ViewportUniform["Set viewport transform<br/>(in shadow matrix)"]
    end
    
    Atlas --> AtlasTexture
    Atlas --> Allocator
    
    Light --> AtlasViewport
    Light --> ViewportAllocated
    Light --> SlotIndex
    Light --> AtlasVersion
    
    BeginFrame --> RequestSlot
    RequestSlot --> PackSlots
    PackSlots --> UpdateViewport
    UpdateViewport --> RenderToSlot
    
    RenderToSlot --> AtlasUniform
    UpdateViewport --> ViewportUniform
```

**Shadow Atlas System**

Local lights (omni and spot) share shadow map texture space through an atlas system:

1. **Allocation**: Each frame, lights request atlas slots based on their visibility and screen size
2. **Packing**: `LightTextureAtlas` packs multiple shadow maps into a single texture
3. **Persistence**: `atlasSlotIndex` helps maintain slot consistency across frames
4. **Viewport**: Each light stores its allocated viewport (normalized coordinates)
5. **Rendering**: Shadows render to their allocated region with appropriate viewport/scissor
6. **Invalidation**: `atlasVersion` tracks atlas reallocations that require shadow updates

The atlas system reduces texture switching and enables efficient rendering of many shadow-casting local lights.

**Sources:**
- [src/scene/renderer/renderer.js:182]() (LightTextureAtlas creation)
- [src/scene/light.js:287-292]() (atlas state properties)
- [src/scene/light.js:726-732]() (atlasViewport getter)

---

## Integration with Rendering Pipeline

### Light Uniform Dispatch

The `ForwardRenderer` class dispatches light properties to shader uniforms through multiple specialized methods.

```mermaid
graph TB
    subgraph ForwardRendererDispatch["ForwardRenderer Light Dispatch"]
        PrepMaterials["renderForwardPrepareMaterials()<br/>forward-renderer.js:490"]
        DispatchGlobal["dispatchGlobalLights(scene)<br/>forward-renderer.js:162"]
        DispatchDir["dispatchDirectLights(dirs, mask, camera)<br/>forward-renderer.js:234"]
        DispatchLocal["dispatchLocalLights(sortedLights, mask, usedDirLights)<br/>forward-renderer.js:465"]
    end
    
    subgraph DirectionalUniforms["Directional Light Uniforms (per light N)"]
        DirIds["ScopeIds (forward-renderer.js:182):<br/>lightColorId[N]<br/>lightDirId[N]<br/>lightShadowMapId[N]<br/>lightShadowMatrixId[N]<br/>shadowMatrixPaletteId[N]<br/>shadowCascadeDistancesId[N]"]
        DirValues["Values:<br/>_colorLinear: Float32Array(3)<br/>_direction: Vec3<br/>shadowBuffer: Texture<br/>shadowMatrix: Mat4<br/>_shadowMatrixPalette: Float32Array<br/>_shadowCascadeDistances: Float32Array"]
    end
    
    subgraph LocalUniforms["Local Light Uniforms (per light N)"]
        LocalIds["ScopeIds (forward-renderer.js:182):<br/>lightColorId[N]<br/>lightPosId[N]<br/>lightRadiusId[N]<br/>lightInAngleId[N] (spot)<br/>lightOutAngleId[N] (spot)"]
        LocalValues["Values:<br/>_colorLinear: Float32Array(3)<br/>_position: Vec3<br/>attenuationEnd: number<br/>_innerConeAngleCos: number<br/>_outerConeAngleCos: number"]
    end
    
    subgraph ScopeIdCreation["Lazy ScopeId Creation"]
        ResolveLight["_resolveLight(scope, i)<br/>forward-renderer.js:182"]
        ScopeResolve["device.scope.resolve(name)<br/>Creates ScopeId for uniform"]
        CacheIds["Cache in lightColorId[],<br/>lightDirId[], etc."]
    end
    
    PrepMaterials --> DispatchGlobal
    PrepMaterials --> DispatchDir
    PrepMaterials --> DispatchLocal
    
    DispatchDir --> DirIds
    DirIds --> DirValues
    
    DispatchLocal --> LocalIds
    LocalIds --> LocalValues
    
    DispatchDir --> ResolveLight
    DispatchLocal --> ResolveLight
    ResolveLight --> ScopeResolve
    ScopeResolve --> CacheIds
```

**Light Uniform Dispatch Functions**

| Function | Line | Purpose | Key Uniforms Set |
|----------|------|---------|------------------|
| `dispatchGlobalLights(scene)` | 162 | Ambient and skybox | `light_globalAmbient`, `skyboxIntensity`, `cubeMapRotationMatrix` |
| `dispatchDirectLights(dirs, mask, camera)` | 234 | Directional lights | `lightN_color`, `lightN_direction`, shadow uniforms, cascade data |
| `dispatchOmniLight(scope, omni, cnt)` | 326 | Single omni light | `lightN_color`, `lightN_position`, `lightN_radius`, shadow uniforms |
| `dispatchSpotLight(scope, spot, cnt)` | 380 | Single spot light | `lightN_color`, `lightN_position`, cone angles, shadow uniforms |
| `dispatchLocalLights(sortedLights, mask, usedDirLights)` | 465 | All local lights | Calls `dispatchOmniLight` and `dispatchSpotLight` |

**ScopeId Resolution**

The `_resolveLight()` method [src/scene/renderer/forward-renderer.js:182-213]() creates shader uniform `ScopeId` objects lazily:

```javascript
_resolveLight(scope, i) {
    const light = `light${i}`;
    this.lightColorId[i] = scope.resolve(`${light}_color`);
    this.lightDirId[i] = scope.resolve(`${light}_direction`);
    this.lightShadowMapId[i] = scope.resolve(`${light}_shadowMap`);
    this.lightShadowMatrixId[i] = scope.resolve(`${light}_shadowMatrix`);
    // ... more uniforms
}
```

**Directional Light Shadow Uniforms**

For directional lights with shadows [src/scene/renderer/forward-renderer.js:264-306]():

```javascript
this.lightShadowMapId[cnt].setValue(lightRenderData.shadowBuffer);
this.lightShadowMatrixId[cnt].setValue(lightRenderData.shadowMatrix.data);
this.shadowMatrixPaletteId[cnt].setValue(directional._shadowMatrixPalette);
this.shadowCascadeDistancesId[cnt].setValue(directional._shadowCascadeDistances);
this.shadowCascadeCountId[cnt].setValue(directional.numCascades);
```

**Sources:**
- [src/scene/renderer/forward-renderer.js:162-180]() (dispatchGlobalLights)
- [src/scene/renderer/forward-renderer.js:182-213]() (_resolveLight)
- [src/scene/renderer/forward-renderer.js:234-310]() (dispatchDirectLights)
- [src/scene/renderer/forward-renderer.js:326-378]() (dispatchOmniLight)
- [src/scene/renderer/forward-renderer.js:380-463]() (dispatchSpotLight)
- [src/scene/renderer/forward-renderer.js:465-487]() (dispatchLocalLights)

---

### Light Culling and Visibility

```mermaid
graph TB
    subgraph "Per-Camera Light Culling"
        CullStart["cullLights()<br/>(renderer.js)"]
        ClearState["Clear light visibility flags"]
        FrustumTest["Frustum test<br/>(directional always visible)"]
        DistanceTest["Distance test<br/>(shadowDistance for dir)"]
        ScreenSize["Compute maxScreenSize<br/>(for shadow resolution)"]
    end
    
    subgraph "Shadow-Specific Culling"
        CheckCastShadows["Check light.castShadows"]
        CheckShadowUpdate["Check shadowUpdateMode<br/>(REALTIME/THISFRAME)"]
        CullCasters["_cullShadowCastersInternal()<br/>(shadow-renderer.js:141)"]
    end
    
    subgraph "Layer Integration"
        LayerLights["Layer._lights[]<br/>(lights affecting layer)"]
        SplitLights["Layer._splitLights[][]<br/>(by type: dir/omni/spot)"]
        LightMask["MeshInstance.mask<br/>(which lights affect it)"]
    end
    
    subgraph "Visibility Tracking"
        VisibleThisFrame["light.visibleThisFrame<br/>(frame visibility flag)"]
        MaxScreenSize["light.maxScreenSize<br/>(largest screen projection)"]
        CameraDirLights["renderer.cameraDirShadowLights<br/>(per-camera dir lights)"]
    end
    
    CullStart --> ClearState
    ClearState --> FrustumTest
    FrustumTest --> DistanceTest
    DistanceTest --> ScreenSize
    
    ScreenSize --> CheckCastShadows
    CheckCastShadows --> CheckShadowUpdate
    CheckShadowUpdate --> CullCasters
    
    LayerLights --> SplitLights
    SplitLights --> LightMask
    
    ScreenSize --> VisibleThisFrame
    ScreenSize --> MaxScreenSize
    CheckCastShadows --> CameraDirLights
```

**Light Culling Process**

Light visibility is determined per camera:

1. **Frustum Culling**: Test light bounding sphere against camera frustum (directional lights always pass)
2. **Distance Culling**: For directional lights, test against `shadowDistance`
3. **Screen Size**: Compute light's maximum screen-space size for shadow resolution scaling
4. **Layer Filtering**: Only lights on visible layers affect rendering
5. **Mask Filtering**: Mesh instances filter lights based on mask bits

Shadow casting introduces additional culling:
- Shadow casters culled against shadow camera frustum
- Shadow update mode checked (`REALTIME`, `THISFRAME`, `NONE`)
- Directional light shadows tracked per camera for efficient updates

**Sources:**
- [src/scene/renderer/renderer.js:1041-1115]() (light culling)
- [src/scene/renderer/shadow-renderer.js:141-195]() (shadow caster culling)
- [src/scene/light.js:299-304]() (visibility tracking)

---

### Clustered Lighting Integration

```mermaid
graph TB
    subgraph "Clustered Lighting System"
        Enabled["scene.clusteredLightingEnabled"]
        WorldClusters["WorldClusters<br/>(per camera)"]
        LightClusters["Light assignment to clusters<br/>(3D grid in view space)"]
        ClusterTexture["Cluster data texture<br/>(light indices)"]
    end
    
    subgraph "Light Processing for Clusters"
        LocalLightsOnly["Local lights only<br/>(omni/spot, not directional)"]
        ClusterBounds["Compute light bounds<br/>(sphere/cone)"]
        AssignClusters["Assign light to overlapping<br/>clusters"]
        UpdateTexture["Update cluster texture<br/>(light index list)"]
    end
    
    subgraph "Rendering with Clusters"
        NoPerMeshLights["Skip per-mesh local light dispatch"]
        BindClusterData["Bind cluster texture<br/>(lightClusters uniform)"]
        ShaderQuery["Shader queries cluster<br/>for fragment lights"]
    end
    
    subgraph "Fallback for Directional"
        DirectionalPass["Directional lights<br/>still per-mesh"]
        DispatchDirectional["dispatchDirectLights()<br/>(forward-renderer.js:612)"]
    end
    
    Enabled --> WorldClusters
    WorldClusters --> LightClusters
    LightClusters --> ClusterTexture
    
    LocalLightsOnly --> ClusterBounds
    ClusterBounds --> AssignClusters
    AssignClusters --> UpdateTexture
    
    ClusterTexture --> NoPerMeshLights
    NoPerMeshLights --> BindClusterData
    BindClusterData --> ShaderQuery
    
    Enabled --> DirectionalPass
    DirectionalPass --> DispatchDirectional
```

**Clustered Lighting Overview**

Clustered lighting enables efficient rendering with many local lights:

1. **Cluster Grid**: View frustum subdivided into 3D grid of clusters
2. **Light Assignment**: Each light assigned to overlapping clusters
3. **Cluster Texture**: Stores light indices for each cluster
4. **Shader Evaluation**: Fragment shader queries its cluster for affecting lights

**Benefits:**
- O(1) per-fragment light lookup instead of testing all lights
- Scales to hundreds of lights with minimal overhead
- Reduces CPU overhead (no per-mesh light dispatch for local lights)

**Limitations:**
- Directional lights still dispatched per mesh (low count expected)
- Requires texture-based data structure (memory overhead)
- WebGPU-only feature on that platform

**Sources:**
- [src/scene/scene.js:428-450]() (clusteredLightingEnabled)
- [src/scene/renderer/forward-renderer.js:512-513]() (clustered lighting check)
- [src/scene/renderer/forward-renderer.js:614-616]() (skip local light dispatch)

---

### Shadow Update Modes

```mermaid
graph TB
    subgraph "Shadow Update Modes"
        Realtime["SHADOWUPDATE_REALTIME<br/>(update every frame)"]
        ThisFrame["SHADOWUPDATE_THISFRAME<br/>(update once, then NONE)"]
        None["SHADOWUPDATE_NONE<br/>(don't update)"]
    end
    
    subgraph "Update Logic"
        CheckMode["Check light.shadowUpdateMode"]
        CheckStatic["Check mesh instances static"]
        CheckModified["Check scene modifications"]
        RenderShadow["Render shadow map"]
        SetNone["Set mode to NONE<br/>(THISFRAME only)"]
    end
    
    subgraph "Update Triggers"
        DeviceRestored["Device lost/restored<br/>(onDeviceRestored)"]
        LightModified["Light property changed"]
        SceneModified["Static mesh moved"]
        ManualRequest["Manual shadowUpdateMode set"]
    end
    
    subgraph "Optimization Benefits"
        StaticShadows["Static shadows cached"]
        ReducedDrawCalls["Fewer shadow draw calls"]
        ReducedMemory["Reuse shadow maps"]
    end
    
    Realtime --> CheckMode
    ThisFrame --> CheckMode
    None --> CheckMode
    
    CheckMode --> CheckStatic
    CheckStatic --> CheckModified
    CheckModified --> RenderShadow
    RenderShadow --> SetNone
    
    DeviceRestored --> ThisFrame
    LightModified --> Realtime
    SceneModified --> ThisFrame
    ManualRequest --> CheckMode
    
    None --> StaticShadows
    StaticShadows --> ReducedDrawCalls
    StaticShadows --> ReducedMemory
```

**Shadow Update Modes**

The engine provides three shadow update modes for optimization:

| Mode | Constant | Behavior |
|------|----------|----------|
| Realtime | `SHADOWUPDATE_REALTIME` | Update shadow every frame |
| This Frame | `SHADOWUPDATE_THISFRAME` | Update once, then switch to NONE |
| None | `SHADOWUPDATE_NONE` | Don't update shadow map |

**Usage Patterns:**

- **Realtime**: Dynamic scenes with moving shadow casters
- **This Frame**: Static scenes, update once after scene load
- **None**: Fully baked/static shadows, never update at runtime

The mode automatically resets to `THISFRAME` on device restoration to handle context loss.

**Sources:**
- [src/scene/constants.js:544-558]() (shadow update mode constants)
- [src/scene/light.js:273]() (shadowUpdateMode property)
- [src/scene/light.js:319-323]() (device restored handler)

---

### Shadow Bias and Artifacts

```mermaid
graph TB
    subgraph "Shadow Bias Types"
        DepthBias["shadowBias<br/>(depth offset)"]
        NormalBias["normalOffsetBias<br/>(surface offset along normal)"]
    end
    
    subgraph "Bias Computation"
        UniformBias["_getUniformBiasValues()<br/>(light.js)"]
        ScaleByResolution["Scale by shadow resolution"]
        ScaleByProjection["Scale by projection size"]
        BiasParams["bias, normalBias uniforms"]
    end
    
    subgraph "Common Shadow Artifacts"
        ShadowAcne["Shadow Acne<br/>(self-shadowing stripes)"]
        PeterPanning["Peter Panning<br/>(detached shadows)"]
        IncorrectShadows["Incorrect terminator<br/>(shadow at grazing angles)"]
    end
    
    subgraph "Artifact Solutions"
        IncreaseBias["Increase shadowBias<br/>(reduces acne)"]
        IncreaseNormal["Increase normalOffsetBias<br/>(reduces acne, may detach)"]
        HigherResolution["Higher shadowResolution<br/>(reduces all artifacts)"]
        SlopeScaleBias["Slope-scale bias<br/>(in shader)"]
    end
    
    DepthBias --> UniformBias
    NormalBias --> UniformBias
    UniformBias --> ScaleByResolution
    ScaleByResolution --> ScaleByProjection
    ScaleByProjection --> BiasParams
    
    BiasParams --> ShadowAcne
    BiasParams --> PeterPanning
    BiasParams --> IncorrectShadows
    
    ShadowAcne --> IncreaseBias
    ShadowAcne --> IncreaseNormal
    PeterPanning --> IncreaseBias
    IncorrectShadows --> HigherResolution
    
    IncreaseBias --> SlopeScaleBias
    IncreaseNormal --> SlopeScaleBias
```

**Shadow Bias Configuration**

Shadow bias parameters prevent self-shadowing artifacts:

1. **Depth Bias (`shadowBias`)**: Offsets shadow comparison depth
   - Default: -0.0005
   - User-facing value scaled: `shadowBias = -0.01 * clamp(userValue, 0, 1)`
   - Higher values reduce acne but increase peter-panning

2. **Normal Offset Bias (`normalOffsetBias`)**: Offsets vertices along surface normal during shadow map rendering
   - Moves geometry away from light to prevent acne
   - Can cause visible gaps at silhouettes if too high

3. **Bias Computation**: Both biases are scaled based on:
   - Shadow map resolution (lower resolution needs higher bias)
   - Light projection size (larger projection needs higher bias)

**Tuning Guidelines:**
- Start with default values
- Increase biases if acne appears
- Increase resolution if artifacts persist
- Use normal offset bias for curved surfaces

**Sources:**
- [src/scene/light.js:361-370]() (shadowBias property)
- [src/scene/light.js:598-612]() (normalOffsetBias property)
- [src/scene/light.js:33-37]() (bias value storage)
- [src/scene/renderer/forward-renderer.js:273-305]() (bias uniform setup)

---

# Page: Shader System

# Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/scene/constants.js
- src/scene/materials/lit-material-options-builder.js
- src/scene/materials/lit-material.js
- src/scene/materials/shader-material.js
- src/scene/materials/standard-material-options-builder.js
- src/scene/materials/standard-material-options.js
- src/scene/materials/standard-material-parameters.js
- src/scene/materials/standard-material.js
- src/scene/particle-system/particle-material.js
- src/scene/shader-lib/programs/lit-shader-options.js
- src/scene/shader-lib/programs/lit-shader.js
- src/scene/shader-lib/programs/lit.js
- src/scene/shader-lib/programs/shader-generator-shader.js
- src/scene/shader-lib/programs/shader-generator.js
- src/scene/shader-lib/programs/standard.js
- src/scene/shader-pass.js
- test/scene/materials/standard-material.test.mjs
- utils/plugins/rollup-types-fixup.mjs

</details>



The Shader System is responsible for generating, caching, and managing shader programs used throughout the engine. Rather than using fixed shaders, the system generates shader code dynamically based on material properties, mesh attributes, scene conditions, and render passes. This enables the engine to support a vast range of visual features while maintaining optimal performance through shader variant caching.

For information about materials that use this system, see [Materials](#3.6). For the rendering pipeline that executes these shaders, see [Rendering Pipeline](#3.2). For details on lighting calculations within shaders, see [Lighting and Shadows](#3.4).

## Architecture Overview

The shader system consists of shader generators that transform material properties and scene state into optimized shader code, supporting both GLSL (WebGL) and WGSL (WebGPU).

```mermaid
graph TB
    subgraph "Material Layer"
        StdMat["StandardMaterial<br/>(~100+ properties)"]
        LitMat["LitMaterial<br/>(custom frontend)"]
        ShaderMat["ShaderMaterial<br/>(custom GLSL/WGSL)"]
        ParticleMat["ParticleMaterial<br/>(particle rendering)"]
    end
    
    subgraph "Options Building"
        StdBuilder["StandardMaterialOptionsBuilder"]
        LitBuilder["LitMaterialOptionsBuilder"]
        StdOptions["StandardMaterialOptions"]
        LitOptions["LitShaderOptions"]
    end
    
    subgraph "Shader Generation"
        ShaderGenStd["ShaderGeneratorStandard"]
        ShaderGenLit["ShaderGeneratorLit"]
        ShaderGenShader["ShaderGeneratorShader"]
        ShaderGenParticle["ShaderGeneratorParticle"]
        LitShader["LitShader<br/>(core generator)"]
    end
    
    subgraph "Chunk System"
        ShaderChunks["ShaderChunks<br/>(GLSL/WGSL chunks)"]
        UserChunks["User Custom Chunks"]
    end
    
    subgraph "Output"
        ShaderDef["ShaderDefinition<br/>(vertex + fragment)"]
        ProgramLib["ProgramLibrary<br/>(variant cache)"]
    end
    
    StdMat --> StdBuilder
    LitMat --> LitBuilder
    
    StdBuilder --> StdOptions
    LitBuilder --> LitOptions
    
    StdOptions --> ShaderGenStd
    LitOptions --> ShaderGenLit
    ShaderMat --> ShaderGenShader
    ParticleMat --> ShaderGenParticle
    
    ShaderGenStd --> LitShader
    ShaderGenLit --> LitShader
    
    ShaderChunks --> LitShader
    UserChunks --> LitShader
    
    LitShader --> ShaderDef
    ShaderGenShader --> ShaderDef
    ShaderGenParticle --> ShaderDef
    
    ShaderDef --> ProgramLib
```

**Diagram: Shader System Architecture**

The system operates in three phases: options building (material properties → shader options), shader generation (options → shader code), and caching (shader code → compiled programs).

Sources: [src/scene/shader-lib/programs/lit-shader.js:1-566](), [src/scene/materials/standard-material-options-builder.js:1-431](), [src/scene/shader-lib/programs/standard.js:1-565]()

## Shader Generation Pipeline

The shader generation process transforms high-level material properties through multiple stages into optimized GPU code.

```mermaid
sequenceDiagram
    participant Mat as Material
    participant Builder as OptionsBuilder
    participant Options as Options Object
    participant Generator as ShaderGenerator
    participant LitShader as LitShader
    participant Chunks as ShaderChunks
    participant Cache as ProgramLibrary
    
    Mat->>Builder: Material properties +<br/>Scene state +<br/>Mesh attributes
    Builder->>Options: Build shader options
    
    Note over Options: Properties like:<br/>- useMetalness<br/>- normalMap<br/>- lights[...]<br/>- pass type
    
    Options->>Generator: generateKey(options)
    Generator->>Cache: Check for cached variant
    
    alt Variant exists
        Cache-->>Mat: Return cached shader
    else Generate new variant
        Generator->>LitShader: new LitShader(device, options)
        LitShader->>Chunks: Load default chunks
        LitShader->>Chunks: Apply user chunks
        
        LitShader->>LitShader: generateVertexShader()
        Note over LitShader: Build defines:<br/>- SKIN, MORPHING<br/>- UV transforms<br/>- Varyings
        
        LitShader->>LitShader: generateFragmentShader()
        Note over LitShader: Build defines:<br/>- LIT_SPECULAR<br/>- LIT_CLEARCOAT<br/>- Light loops
        
        LitShader->>Generator: vshader + fshader +<br/>defines + includes
        Generator->>Cache: Store new variant
        Cache-->>Mat: Return new shader
    end
```

**Diagram: Shader Generation Sequence**

Each unique combination of options produces a different shader variant. The variant key is computed from all options, and the `ProgramLibrary` caches compiled programs to avoid regenerating identical shaders.

Sources: [src/scene/shader-lib/programs/lit-shader.js:101-179](), [src/scene/materials/standard-material-options-builder.js:48-61](), [src/scene/shader-lib/programs/standard.js:29-53]()

## LitShader Core Generator

The `LitShader` class is the core shader code generator used by both `StandardMaterial` and `LitMaterial`. It generates vertex and fragment shader code by combining shader chunks and defines based on provided options.

### Key Components

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `LitShader` | Main shader generator class | [src/scene/shader-lib/programs/lit-shader.js:39-179]() |
| `vDefines` / `fDefines` | Vertex/fragment shader defines | [src/scene/shader-lib/programs/lit-shader.js:73-80]() |
| `includes` | Named shader chunk includes | [src/scene/shader-lib/programs/lit-shader.js:87]() |
| `chunks` | Map of chunk name to code | [src/scene/shader-lib/programs/lit-shader.js:94]() |
| `attributes` | Vertex attribute semantics | [src/scene/shader-lib/programs/lit-shader.js:118-126]() |

### Shader Generation Process

The generation process is split into vertex and fragment shader generation, each building up defines and includes.

**Vertex Shader Generation** ([src/scene/shader-lib/programs/lit-shader.js:203-350]()):
- Determines required vertex attributes (position, normal, tangent, UVs, colors)
- Sets up varyings to pass data to fragment shader
- Handles UV transformations for texture sampling
- Adds support for skinning, morphing, instancing
- Generates code for nine-sliced sprites
- Output stored in `vshader` property

**Fragment Shader Generation**:
- **Forward Pass** ([src/scene/shader-lib/programs/lit-shader.js:441-514]()): Full PBR lighting with textures, materials properties, and reflections
- **Shadow Pass** ([src/scene/shader-lib/programs/lit-shader.js:516-535]()): Depth output for shadow mapping
- **Pick/Prepass** ([src/scene/shader-lib/programs/lit-shader.js:551-557]()): Special purpose passes
- Output stored in `fshader` property

### Shader Language Selection

The system supports both GLSL (WebGL) and WGSL (WebGPU):

```javascript
// From lit-shader.js:105-115
this.shaderLanguage = (device.isWebGPU && allowWGSL && 
                      (!userChunks || userChunks.useWGSL)) 
                      ? SHADERLANGUAGE_WGSL 
                      : SHADERLANGUAGE_GLSL;
```

When using WebGPU with GLSL chunks, automatic transpilation occurs if transpilers are available.

Sources: [src/scene/shader-lib/programs/lit-shader.js:39-563](), [src/scene/shader-lib/programs/lit-shader.js:105-115]()

## Shader Options System

Shader options are structured data objects that specify exactly what features the shader should support. The options are hierarchical: material-specific options contain a `litOptions` property with backend options.

### StandardMaterialOptions Structure

```mermaid
graph TB
    StdOptions["StandardMaterialOptions"]
    
    subgraph "Material Frontend Options"
        Defines["defines: Map<string,string>"]
        Textures["Texture flags:<br/>- diffuseMap: boolean<br/>- normalMap: boolean<br/>- specularMap: boolean<br/>..."]
        Tints["Tint flags:<br/>- specularTint: boolean<br/>- metalnessTint: boolean<br/>..."]
        Encodings["Texture encodings:<br/>- diffuseEncoding<br/>- emissiveEncoding<br/>..."]
        Details["Detail maps:<br/>- normalDetail: boolean<br/>- aoDetail: boolean<br/>..."]
    end
    
    subgraph "Material Backend Options"
        LitOpts["litOptions: LitShaderOptions"]
    end
    
    StdOptions --> Defines
    StdOptions --> Textures
    StdOptions --> Tints
    StdOptions --> Encodings
    StdOptions --> Details
    StdOptions --> LitOpts
```

**Diagram: StandardMaterialOptions Structure**

Sources: [src/scene/materials/standard-material-options.js:9-112]()

### LitShaderOptions Structure

The `LitShaderOptions` class ([src/scene/shader-lib/programs/lit-shader-options.js:13-316]()) contains options that control the shader backend (lighting, shadows, reflections):

| Category | Key Properties | File Reference |
|----------|----------------|----------------|
| **Transforms** | `skin`, `useInstancing`, `useMorphPosition`, `useMorphNormal` | [lines 44-68]() |
| **Lighting** | `lights[]`, `clusteredLightingEnabled`, `ambientSH`, `twoSidedLighting` | [lines 74-124]() |
| **Material Features** | `useSpecular`, `useMetalness`, `useClearCoat`, `useSheen`, `useIridescence` | [lines 192-228]() |
| **Environment** | `fog`, `gamma`, `toneMap`, `reflectionSource`, `ambientSource` | [lines 234-272]() |
| **Render State** | `pass`, `alphaTest`, `blendType`, `alphaToCoverage`, `opacityDither` | [lines 24-178]() |

### Options Building Process

The `StandardMaterialOptionsBuilder` class ([src/scene/materials/standard-material-options-builder.js:42-430]()) converts material properties into shader options:

**Main Methods**:
- `updateRef()` [lines 54-61](): Full options update for forward rendering
- `updateMinRef()` [lines 48-52](): Minimal options for depth/shadow passes
- `_updateSharedOptions()` [lines 63-99](): Options needed by all passes
- `_updateMaterialOptions()` [lines 204-295](): Material-specific features
- `_updateEnvOptions()` [lines 297-354](): Environment and lighting setup
- `_updateLightOptions()` [lines 356-408](): Light list and shadow configuration

Sources: [src/scene/shader-lib/programs/lit-shader-options.js:1-319](), [src/scene/materials/standard-material-options-builder.js:42-430]()

## Shader Variants and Caching

Each unique combination of shader options produces a different shader variant. The system uses a key-based caching mechanism to avoid regenerating identical shaders.

### Variant Key Generation

The `ShaderGenerator.generateKey()` method creates a unique string key from options:

```mermaid
graph LR
    Options["Shader Options"] --> Hash1["Hash defines"]
    Options --> Props["Extract properties"]
    Props --> PropStr["Property string"]
    Hash1 --> Concat["Concatenate"]
    PropStr --> Concat
    Concat --> Key["Variant Key"]
    
    Key --> Cache["ProgramLibrary Cache"]
    Cache --> Lookup{Exists?}
    Lookup -->|Yes| Return["Return cached"]
    Lookup -->|No| Generate["Generate new"]
```

**Diagram: Variant Key Generation and Lookup**

**StandardMaterial Key** ([src/scene/shader-lib/programs/standard.js:35-53]()):
```
"standard:\n${definesHash}\n${property1}${value1}\n${property2}${value2}...\n${litOptionsKey}"
```

**LitMaterial Key** ([src/scene/shader-lib/programs/lit.js:17-27]()):
```
"lit_${definesHash}_${uvOptions}_${glslHash}_${wgslHash}_${litOptionsKey}"
```

**ShaderMaterial Key** ([src/scene/shader-lib/programs/shader-generator-shader.js:9-31]()):
```
"${uniqueName}_${definesHash}_${vsHashGLSL}_${fsHashGLSL}_${vsHashWGSL}_${fsHashWGSL}_${chunksKey}"
```

The key includes all factors that affect shader generation. Changing any material property that affects the shader triggers a new variant.

### Cache Management

The `ProgramLibrary` stores compiled shader programs indexed by generator name and variant key. When `getShaderVariant()` is called on a material, it:

1. Builds options from current material/scene state
2. Generates variant key from options
3. Checks cache for existing variant
4. Returns cached variant or generates new one

Sources: [src/scene/shader-lib/programs/standard.js:35-53](), [src/scene/shader-lib/programs/lit.js:17-27](), [src/scene/shader-lib/programs/shader-generator-shader.js:9-31]()

## Material Types and Generators

Different material types use different shader generators to accommodate their specific needs.

### StandardMaterial

`StandardMaterial` uses `ShaderGeneratorStandard` ([src/scene/shader-lib/programs/standard.js:29-565]()) which provides full PBR functionality with extensive texture and property support.

**Key Features**:
- Generates frontend shader code from material properties
- Handles texture sampling with UV transforms
- Supports detail maps (diffuse, normal, AO)
- Manages texture channel swizzling
- Implements parallax mapping
- Delegates lighting to `LitShader` backend

**Generation Methods**:
- `createVertexShader()` [lines 248-292](): UV setup and vertex attributes
- `createShaderDefinition()` [lines 321-565](): Complete shader assembly
- `_addMapDefines()` [lines 145-231](): Texture sampling defines

Sources: [src/scene/shader-lib/programs/standard.js:29-565]()

### LitMaterial

`LitMaterial` uses `ShaderGeneratorLit` ([src/scene/shader-lib/programs/lit.js:16-74]()) which allows custom GLSL/WGSL frontend code while using the PBR lighting backend.

**Key Features**:
- User provides `shaderChunkGLSL` or `shaderChunkWGSL` for material frontend
- Backend handled by `LitShader` (same as StandardMaterial)
- Supports all lighting features (shadows, reflections, etc)
- Simpler than StandardMaterial when custom material behavior needed

Sources: [src/scene/materials/lit-material.js:1-107](), [src/scene/shader-lib/programs/lit.js:16-74]()

### ShaderMaterial

`ShaderMaterial` uses `ShaderGeneratorShader` ([src/scene/shader-lib/programs/shader-generator-shader.js:8-116]()) which provides complete control over both vertex and fragment shaders.

**Key Features**:
- User provides full vertex and fragment shader code
- Supports GLSL and/or WGSL
- No automatic lighting, textures, or material properties
- Still supports skinning, morphing, and instancing through automatic attributes
- Ideal for specialized effects and non-PBR materials

**ShaderDesc Structure** ([src/scene/materials/shader-material.js:12-27]()):
- `uniqueName`: Identifier for caching
- `vertexGLSL` / `fragmentGLSL`: GLSL source code
- `vertexWGSL` / `fragmentWGSL`: WGSL source code
- `attributes`: Vertex attribute semantic mapping
- `fragmentOutputTypes`: Output type specification

Sources: [src/scene/materials/shader-material.js:1-160](), [src/scene/shader-lib/programs/shader-generator-shader.js:8-116]()

### ParticleMaterial

`ParticleMaterial` uses a specialized generator optimized for particle rendering with options like CPU/GPU simulation, soft particles, and animation.

Sources: [src/scene/particle-system/particle-material.js:1-81]()

## Shader Passes

The engine renders objects in multiple passes (forward, shadow, depth, pick). Each pass requires a different shader variant.

```mermaid
graph TB
    subgraph "Pass Types"
        Forward["SHADER_FORWARD (0)<br/>forward pass"]
        Prepass["SHADER_PREPASS (1)<br/>prepass"]
        Shadow["SHADER_SHADOW (2)<br/>shadow pass"]
        Pick["SHADER_PICK (3)<br/>pick pass"]
        DepthPick["SHADER_DEPTH_PICK (4)<br/>depth pick"]
    end
    
    subgraph "Pass Info"
        PassInfo["ShaderPassInfo"]
        Props["Properties:<br/>- index<br/>- name<br/>- isForward<br/>- isShadow<br/>- lightType<br/>- shadowType"]
        Defines["defines: Map<br/>FORWARD_PASS,<br/>SHADOW_PASS, etc."]
    end
    
    Forward --> PassInfo
    Shadow --> PassInfo
    PassInfo --> Props
    PassInfo --> Defines
    
    subgraph "Material Rendering"
        Material["Material.variants[]"]
        Variant0["variants[0]:<br/>Forward shader"]
        Variant2["variants[2]:<br/>Shadow shader"]
    end
    
    PassInfo --> Material
    Material --> Variant0
    Material --> Variant2
```

**Diagram: Shader Pass System**

### ShaderPass Management

The `ShaderPass` class ([src/scene/shader-pass.js:79-162]()) manages pass allocation and lookup:

- `allocate(name, options)` [lines 134-143](): Creates a new pass
- `getByIndex(index)` [lines 151-155](): Retrieves pass info by index
- `getByName(name)` [lines 157-159](): Retrieves pass info by name

**Default Passes** ([src/scene/shader-pass.js:98-110]()):
```javascript
add('forward', SHADER_FORWARD, { isForward: true });    // Full rendering
add('prepass', SHADER_PREPASS);                         // Pre-pass for depth
add('shadow', SHADER_SHADOW);                           // Shadow map generation
add('pick', SHADER_PICK);                               // Object picking
add('depth_pick', SHADER_DEPTH_PICK);                   // Depth + picking
```

### Pass-Specific Shader Generation

The `LitShader` class handles pass-specific generation:

**Forward Pass** ([src/scene/shader-lib/programs/lit-shader.js:441-514]()):
- Full material properties (diffuse, specular, normal, etc.)
- Lighting calculations
- Environment reflections
- Post-processing (fog, tone mapping)

**Shadow Pass** ([src/scene/shader-lib/programs/lit-shader.js:516-535]()):
- Minimal vertex shader
- Fragment shader outputs depth
- VSM shadow maps output depth moments
- Perspective or orthographic depth encoding

Sources: [src/scene/shader-pass.js:1-163](), [src/scene/shader-lib/programs/lit-shader.js:441-535]()

## Chunk System

Shader chunks are reusable pieces of GLSL/WGSL code that can be included in generated shaders. The chunk system enables code reuse and user customization.

### Chunk Organization

```mermaid
graph TB
    subgraph "Default Chunks"
        EngineGLSL["ShaderChunks (GLSL)"]
        EngineWGSL["ShaderChunks (WGSL)"]
        CommonChunks["Common chunks:<br/>- litMainVS<br/>- litMainPS<br/>- transformVS<br/>- lightFunctionPS<br/>- etc."]
    end
    
    subgraph "User Chunks"
        UserGLSL["userChunks.glsl"]
        UserWGSL["userChunks.wgsl"]
        Custom["Custom chunks:<br/>Override defaults"]
    end
    
    subgraph "Chunk Merging"
        LitShader["LitShader"]
        MergedChunks["chunks: Map<string,string>"]
    end
    
    EngineGLSL --> CommonChunks
    EngineWGSL --> CommonChunks
    
    CommonChunks --> LitShader
    UserGLSL --> LitShader
    UserWGSL --> LitShader
    Custom --> LitShader
    
    LitShader --> MergedChunks
```

**Diagram: Shader Chunk System**

### Chunk Loading and Merging

The `LitShader` constructor ([src/scene/shader-lib/programs/lit-shader.js:101-153]()) loads and merges chunks:

1. Load default engine chunks for the target language (GLSL or WGSL)
2. Apply user-provided custom chunks, overriding defaults
3. Extract vertex attributes from chunks (e.g., `vertex_tangent`)
4. Store merged chunks in `this.chunks` map

### Chunk Usage in Shaders

Chunks are referenced using `#include` directives:

```glsl
// From generated vertex shader
#include "litMainVS"

// From generated fragment shader  
#include "litMainPS"
```

The shader compiler replaces includes with chunk content. Chunks can include other chunks recursively.

### Chunk Defines and Injection

Chunks can contain placeholder defines that get replaced during generation:

**Texture Sampling Example** ([src/scene/shader-lib/programs/standard.js:145-231]()):
```
{STD_DIFFUSE_TEXTURE_UV}       → vUv0 (or vUV0_1 with transform)
{STD_DIFFUSE_TEXTURE_CHANNEL}  → rgb
{STD_DIFFUSE_TEXTURE_NAME}     → texture_diffuseMap
{STD_DIFFUSE_TEXTURE_DECODE}   → decodeGamma (or decodeRGBM, etc.)
```

These placeholders allow chunks to be parameterized based on material configuration.

### User Chunk Customization

Users can override chunks via `Material.shaderChunks` property:

**StandardMaterial Example**:
```javascript
material.shaderChunks = {
    glsl: new Map([
        ['diffusePS', customDiffuseCode]  // Override diffuse calculation
    ]),
    useWGSL: true  // Enable WGSL on WebGPU
};
```

Custom chunks must follow the engine's chunk format expectations (defines, attribute names, etc.).

Sources: [src/scene/shader-lib/programs/lit-shader.js:128-153](), [src/scene/shader-lib/programs/standard.js:145-231]()

## GLSL and WGSL Support

The shader system supports both GLSL (OpenGL Shading Language for WebGL) and WGSL (WebGPU Shading Language for WebGPU).

### Language Selection Logic

```mermaid
graph TD
    Start["Material requests shader"]
    
    CheckDevice{Device type?}
    Start --> CheckDevice
    
    CheckDevice -->|WebGL| GLSL["Use GLSL"]
    CheckDevice -->|WebGPU| CheckWGSL{WGSL available?}
    
    CheckWGSL -->|Yes| CheckUserPref{User allows WGSL?}
    CheckWGSL -->|No| CheckTranspiler{Transpiler available?}
    
    CheckUserPref -->|Yes| WGSL["Use WGSL"]
    CheckUserPref -->|No| CheckTranspiler
    
    CheckTranspiler -->|Yes| TranspileGLSL["Transpile GLSL → WGSL"]
    CheckTranspiler -->|No| Error["Error: No WGSL support"]
    
    GLSL --> GenerateGLSL["Generate GLSL shader"]
    WGSL --> GenerateWGSL["Generate WGSL shader"]
    TranspileGLSL --> GenerateGLSL
```

**Diagram: Shader Language Selection**

### Language-Specific Differences

**GLSL** ([src/scene/shader-lib/programs/lit-shader.js:106-107]()):
- Default for WebGL
- Used when WebGPU device lacks WGSL chunks or transpilers
- Attribute/uniform syntax: `attribute vec3 aPosition;`
- Texture sampling: `texture2D(sampler, uv)`

**WGSL** ([src/scene/shader-lib/programs/lit-shader.js:106-107]()):
- Preferred for WebGPU
- Modern syntax with type safety
- Requires bind group layouts
- Texture sampling: `textureSample(texture, sampler, uv)`

### Varying Code Generation

The system generates varyings compatible with both languages ([src/scene/shader-lib/programs/lit-shader.js:336-341]()):

```javascript
this.varyingsCode += this.shaderLanguage === SHADERLANGUAGE_WGSL ?
    `varying ${name}: ${primitiveGlslToWgslTypeMap.get(type)};\n` :
    `varying ${type} ${name};\n`;
```

The `primitiveGlslToWgslTypeMap` converts GLSL types (vec3, vec4, etc.) to WGSL equivalents.

### Type Mapping

GLSL to WGSL type conversions ([src/platform/graphics/constants.js]()):
- `vec2` → `vec2f`
- `vec3` → `vec3f`
- `vec4` → `vec4f`
- `mat4` → `mat4x4f`
- `sampler2D` → `texture_2d<f32>` + `sampler`

Sources: [src/scene/shader-lib/programs/lit-shader.js:105-115](), [src/scene/shader-lib/programs/lit-shader.js:336-341]()

---

# Page: Materials

# Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/scene/constants.js
- src/scene/materials/default-material.js
- src/scene/materials/lit-material-options-builder.js
- src/scene/materials/lit-material.js
- src/scene/materials/material.js
- src/scene/materials/shader-material.js
- src/scene/materials/standard-material-options-builder.js
- src/scene/materials/standard-material-options.js
- src/scene/materials/standard-material-parameters.js
- src/scene/materials/standard-material.js
- src/scene/mesh-instance.js
- src/scene/morph-instance.js
- src/scene/morph-target.js
- src/scene/morph.js
- src/scene/particle-system/cpu-updater.js
- src/scene/particle-system/gpu-updater.js
- src/scene/particle-system/particle-emitter.js
- src/scene/particle-system/particle-material.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleInputRgba8.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleOutputRgba8.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleUpdaterNoRespawn.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleUpdaterRespawn.js
- src/scene/shader-lib/programs/lit-shader-options.js
- src/scene/shader-lib/programs/lit-shader.js
- src/scene/shader-lib/programs/lit.js
- src/scene/shader-lib/programs/shader-generator-shader.js
- src/scene/shader-lib/programs/shader-generator.js
- src/scene/shader-lib/programs/standard.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleInputRgba8.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleOutputRgba8.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleUpdaterNoRespawn.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleUpdaterRespawn.js
- src/scene/shader-pass.js
- test/scene/materials/standard-material.test.mjs
- utils/plugins/rollup-types-fixup.mjs

</details>



## Purpose and Scope

This document covers the materials system in the PlayCanvas Engine, which determines how surfaces are rendered. Materials define visual appearance through properties like colors, textures, and physical parameters (metalness, roughness, etc.), and control rendering behavior such as blending, depth testing, and culling. Materials generate shader variants based on their configuration and the rendering context (lights, shadows, etc.).

For information about the shader generation system underlying materials, see [Shader System](#3.5). For details about how materials are applied during rendering, see [Rendering Pipeline](#3.2).

## Material Architecture

### Material Class Hierarchy

```mermaid
graph TB
    Material["Material<br/>(Abstract Base Class)"]
    StandardMaterial["StandardMaterial<br/>(PBR Material)"]
    ShaderMaterial["ShaderMaterial<br/>(Custom Shaders)"]
    LitMaterial["LitMaterial<br/>(Simplified PBR)"]
    ParticleMaterial["ParticleMaterial<br/>(Particle Systems)"]
    
    Material --> StandardMaterial
    Material --> ShaderMaterial
    Material --> LitMaterial
    Material --> ParticleMaterial
    
    StandardMaterial --> MeshInstance["Applied to<br/>MeshInstance"]
    ShaderMaterial --> MeshInstance
    LitMaterial --> MeshInstance
    ParticleMaterial --> ParticleEmitter["Applied to<br/>ParticleEmitter"]
    
    Material -.contains.-> BlendState["BlendState"]
    Material -.contains.-> DepthState["DepthState"]
    Material -.contains.-> ShaderChunks["ShaderChunks"]
    Material -.caches.-> ShaderVariants["Map<hash, Shader>"]
```

**Sources:** [src/scene/materials/material.js:69-200](), [src/scene/materials/standard-material.js:1083-1095](), [src/scene/materials/shader-material.js:1-50](), [src/scene/materials/lit-material.js:1-100]()

### Material Base Class

The `Material` class [src/scene/materials/material.js:78-200]() provides core functionality for all material types:

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `string` | Material identifier |
| `blendState` | `BlendState` | Controls fragment blending |
| `depthState` | `DepthState` | Controls depth testing/writing |
| `cull` | `number` | Face culling mode (CULLFACE_*) |
| `alphaTest` | `number` | Alpha test threshold (0-1) |
| `alphaToCoverage` | `boolean` | Enable alpha-to-coverage (MSAA) |
| `stencilFront/Back` | `StencilParameters` | Stencil buffer configuration |
| `variants` | `Map<number, Shader>` | Cached shader variants |
| `defines` | `Map<string, string>` | Preprocessor defines |
| `parameters` | `object` | Shader uniform values |

**Sources:** [src/scene/materials/material.js:78-200](), [src/scene/materials/material.js:104-124]()

## StandardMaterial: PBR Material

### StandardMaterial Properties Overview

`StandardMaterial` [src/scene/materials/standard-material.js:1083-1095]() is the primary material class, implementing physically-based rendering with extensive customization:

```mermaid
graph LR
    StandardMaterial["StandardMaterial"]
    
    subgraph "Base Color"
        Diffuse["diffuse: Color"]
        DiffuseMap["diffuseMap: Texture"]
        DiffuseDetail["diffuseDetailMap: Texture"]
    end
    
    subgraph "Surface Properties"
        Metalness["metalness: number"]
        MetalnessMap["metalnessMap: Texture"]
        Gloss["gloss: number"]
        GlossMap["glossMap: Texture"]
    end
    
    subgraph "Surface Detail"
        NormalMap["normalMap: Texture"]
        HeightMap["heightMap: Texture"]
        AO["aoMap: Texture"]
    end
    
    subgraph "Reflections"
        Specular["specular: Color"]
        SpecularMap["specularMap: Texture"]
        CubeMap["cubeMap: Texture"]
        Reflectivity["reflectivity: number"]
    end
    
    subgraph "Advanced Features"
        ClearCoat["clearCoat: number"]
        Sheen["sheen: Color"]
        Iridescence["iridescence: number"]
        Refraction["refractionIndex: number"]
    end
    
    StandardMaterial --> Diffuse
    StandardMaterial --> DiffuseMap
    StandardMaterial --> Metalness
    StandardMaterial --> MetalnessMap
    StandardMaterial --> NormalMap
    StandardMaterial --> Specular
    StandardMaterial --> ClearCoat
```

**Sources:** [src/scene/materials/standard-material.js:54-148](), [src/scene/materials/standard-material-parameters.js:10-163]()

### Texture Parameters

Each texture in `StandardMaterial` has associated transform and channel parameters:

| Parameter Pattern | Type | Description |
|------------------|------|-------------|
| `{name}Map` | `Texture` | The texture resource |
| `{name}MapUv` | `number` | UV channel (0 or 1) |
| `{name}MapTiling` | `Vec2` | Texture tiling (scale) |
| `{name}MapOffset` | `Vec2` | Texture offset (0-1) |
| `{name}MapRotation` | `number` | Rotation in degrees |
| `{name}MapChannel` | `string` | Channel swizzle (e.g., "rgb", "a") |
| `{name}VertexColor` | `boolean` | Multiply by vertex colors |
| `{name}VertexColorChannel` | `string` | Vertex color channel |

**Example:** For `diffuseMap`, there are properties: `diffuseMapUv`, `diffuseMapTiling`, `diffuseMapOffset`, `diffuseMapRotation`, `diffuseMapChannel`, `diffuseVertexColor`, `diffuseVertexColorChannel`.

**Sources:** [src/scene/materials/standard-material-parameters.js:1-16](), [src/scene/materials/standard-material.js:64-90]()

### PBR Workflow: Metalness vs Specular

`StandardMaterial` supports two PBR workflows controlled by the `useMetalness` property [src/scene/materials/standard-material.js:223-230]():

**Metalness Workflow** (`useMetalness = true`):
- `metalness` (0-1): 0 = dielectric, 1 = metal
- `diffuse` color used as albedo for dielectrics, specular color for metals
- `gloss` controls surface roughness (inverted)
- `specularityFactor` and `useMetalnessSpecularColor` enable additional specular tinting

**Specular Workflow** (`useMetalness = false`):
- `diffuse` defines base albedo color
- `specular` defines reflection color/intensity
- `gloss` controls surface roughness (inverted)
- Classic workflow, less physically accurate but offers more artistic control

**Sources:** [src/scene/materials/standard-material.js:223-230](), [src/scene/materials/standard-material-options-builder.js:205-216]()

### Advanced Material Features

#### Clear Coat

Simulates a transparent coating layer over the base material [src/scene/materials/standard-material.js:146-192]():

- `clearCoat` (0-1): Intensity of the clear coat layer
- `clearCoatGloss` (0-1): Glossiness of the clear coat
- `clearCoatNormalMap`: Separate normal map for the coating
- `clearCoatBumpiness`: Scales the clear coat normal map

#### Iridescence

Thin-film interference effects [src/scene/materials/standard-material.js:192-221]():

- `useIridescence`: Enable iridescence
- `iridescence` (0-1): Intensity
- `iridescenceThicknessMin/Max`: Film thickness range (nanometers)
- `iridescenceRefractionIndex`: Index of refraction
- `iridescenceMap/ThicknessMap`: Per-pixel control

#### Refraction

Volume refraction with optional dispersion [src/scene/materials/standard-material.js:261-302]():

- `refraction` (0-1): Refraction visibility
- `refractionIndex`: IOR ratio (outerIor/surfaceIor)
- `dispersion`: Chromatic aberration strength
- `useDynamicRefraction`: Use grab pass instead of cube map
- `thickness`: Medium thickness (with grab pass)
- `attenuation`: Absorption color
- `attenuationDistance`: Absorption rate

**Sources:** [src/scene/materials/standard-material.js:146-302]()

## Shader Variant System

### Variant Generation Pipeline

```mermaid
graph TB
    MeshInstance["MeshInstance"]
    Material["Material"]
    Scene["Scene"]
    ShaderPass["ShaderPass"]
    
    MeshInstance -->|"getShaderInstance()"| VariantLookup["Variant Lookup"]
    Material -->|"properties"| OptionsBuilder["StandardMaterialOptionsBuilder"]
    Scene -->|"lights, fog, etc"| OptionsBuilder
    ShaderPass -->|"pass type"| OptionsBuilder
    MeshInstance -->|"objDefs<br/>(UV, skin, etc)"| OptionsBuilder
    
    OptionsBuilder -->|"StandardMaterialOptions"| VariantKey["Generate Variant Key"]
    VariantKey -->|"hash"| VariantLookup
    
    VariantLookup -->|"cache hit"| ExistingShader["Return Cached Shader"]
    VariantLookup -->|"cache miss"| ShaderGen["ShaderGeneratorStandard"]
    
    ShaderGen -->|"creates"| LitShader["LitShader"]
    LitShader -->|"generateVertexShader()"| VSCode["Vertex Shader Code"]
    LitShader -->|"generateFragmentShader()"| FSCode["Fragment Shader Code"]
    
    VSCode -->|"compile"| ShaderDef["ShaderDefinition"]
    FSCode -->|"compile"| ShaderDef
    ShaderDef -->|"create"| NewShader["New Shader Variant"]
    
    NewShader -->|"cache"| Material
    NewShader --> ExistingShader
```

**Sources:** [src/scene/mesh-instance.js:746-805](), [src/scene/materials/standard-material-options-builder.js:42-61](), [src/scene/shader-lib/programs/standard.js:86-212]()

### Shader Variant Key Composition

The shader variant key is a hash of multiple factors [src/scene/mesh-instance.js:746-756]():

```
lookupHashes[0] = shaderPass       // SHADER_FORWARD, SHADER_SHADOW, etc.
lookupHashes[1] = lightHash        // Hash of active lights
lookupHashes[2] = shaderDefs       // Mesh attributes (UV0, UV1, tangents, etc.)
lookupHashes[3] = cameraParams     // Fog, tonemapping, gamma
hash = hash32Fnv1a(lookupHashes)
```

Each `Material` maintains a `variants` map [src/scene/materials/material.js:112]() keyed by this hash, storing compiled `Shader` instances.

**Sources:** [src/scene/mesh-instance.js:746-756](), [src/scene/materials/material.js:109-124]()

### StandardMaterialOptionsBuilder

`StandardMaterialOptionsBuilder` [src/scene/materials/standard-material-options-builder.js:42-428]() translates material properties and scene state into shader generation options:

```mermaid
graph TB
    Builder["StandardMaterialOptionsBuilder"]
    
    subgraph "Input Sources"
        Material["StandardMaterial<br/>properties"]
        Scene["Scene<br/>(lights, fog, env)"]
        ObjDefs["objDefs<br/>(mesh attributes)"]
        ShaderPass["ShaderPass<br/>(forward/shadow)"]
    end
    
    subgraph "Builder Methods"
        SharedOpts["_updateSharedOptions()<br/>pass, instancing, morphing"]
        UVOpts["_updateUVOptions()<br/>texture usage, transforms"]
        MaterialOpts["_updateMaterialOptions()<br/>PBR settings, features"]
        EnvOpts["_updateEnvOptions()<br/>reflections, ambient"]
        LightOpts["_updateLightOptions()<br/>lights, lightmaps"]
    end
    
    subgraph "Output"
        StdOptions["StandardMaterialOptions"]
        LitOptions["LitShaderOptions"]
    end
    
    Material --> Builder
    Scene --> Builder
    ObjDefs --> Builder
    ShaderPass --> Builder
    
    Builder --> SharedOpts
    Builder --> UVOpts
    Builder --> MaterialOpts
    Builder --> EnvOpts
    Builder --> LightOpts
    
    SharedOpts --> StdOptions
    UVOpts --> StdOptions
    MaterialOpts --> StdOptions
    EnvOpts --> StdOptions
    LightOpts --> StdOptions
    
    StdOptions --> LitOptions
    LitOptions --> LitShader["LitShader<br/>code generation"]
```

**Sources:** [src/scene/materials/standard-material-options-builder.js:42-428]()

### LitShader Code Generation

`LitShader` [src/scene/shader-lib/programs/lit-shader.js:39-563]() generates complete shader code:

**Vertex Shader Generation** [src/scene/shader-lib/programs/lit-shader.js:203-350]():
1. Determine required attributes (position, normal, tangent, UVs, vertex colors)
2. Set up texture coordinate transforms and varyings
3. Configure morphing/skinning/instancing
4. Generate vertex shader defines
5. Combine chunks into final vertex shader

**Fragment Shader Generation** [src/scene/shader-lib/programs/lit-shader.js:544-562]():
1. Configure lighting (directional, omni, spot lights)
2. Set up material properties (diffuse, specular, metalness, etc.)
3. Configure advanced features (clear coat, sheen, iridescence, etc.)
4. Apply environmental lighting (reflection, ambient)
5. Generate fragment shader defines
6. Combine chunks into final fragment shader

**Sources:** [src/scene/shader-lib/programs/lit-shader.js:203-563]()

## Material Parameters and Uniforms

### Parameter Management

Materials store shader parameters in the `parameters` object [src/scene/materials/material.js:124](), which maps parameter names to values and scope IDs:

```javascript
parameters = {
    "material_diffuse": {
        scopeId: ScopeId,
        data: Color,
        passFlags: number
    },
    // ... more parameters
}
```

The `setParameter()` method [src/scene/materials/standard-material.js:2408-2428]() updates parameter values and marks the material dirty for shader regeneration when needed.

**Sources:** [src/scene/materials/material.js:124](), [src/scene/materials/standard-material.js:2408-2428]()

### Uniform Binding

```mermaid
graph LR
    Material["Material.parameters"]
    MeshInstance["MeshInstance"]
    ShaderInstance["ShaderInstance"]
    UniformBuffer["UniformBuffer"]
    BindGroup["BindGroup"]
    
    Material -->|"setParameter()"| ScopeId["ScopeId.setValue()"]
    ScopeId -->|"stores"| GlobalScope["Global Scope Storage"]
    
    MeshInstance -->|"getShaderInstance()"| ShaderInstance
    ShaderInstance -->|"getUniformBuffer()"| UniformBuffer
    ShaderInstance -->|"getBindGroup()"| BindGroup
    
    GlobalScope -->|"resolves to"| UniformBuffer
    GlobalScope -->|"resolves to"| BindGroup
    
    UniformBuffer -->|"bound during"| DrawCall["Draw Call"]
    BindGroup -->|"bound during"| DrawCall
```

**Sources:** [src/scene/mesh-instance.js:127-163](), [src/scene/materials/standard-material.js:2408-2428]()

## ShaderMaterial: Custom Shaders

`ShaderMaterial` [src/scene/materials/shader-material.js:1-280]() allows developers to provide custom GLSL/WGSL shader code while retaining material system integration:

```javascript
const material = new pc.ShaderMaterial({
    uniqueName: 'MyCustomShader',
    vertexCode: '...', // or vertexGLSL, vertexWGSL
    fragmentCode: '...', // or fragmentGLSL, fragmentWGSL
    attributes: {
        aPosition: pc.SEMANTIC_POSITION,
        aUv0: pc.SEMANTIC_TEXCOORD0
    },
    vertexDefines: new Map([['USE_CUSTOM_FEATURE', '']]),
    fragmentDefines: new Map([['LIGHTING', '']])
});
```

`ShaderMaterial` automatically handles:
- Skinning, morphing, instancing (when enabled)
- Vertex attribute declarations
- Shader chunk includes
- Variant caching

**Sources:** [src/scene/materials/shader-material.js:1-280]()

## Material Assets and Loading

### Material Asset Structure

Material assets [src/scene/materials/standard-material.js:2540-2641]() are JSON resources loaded by the `MaterialHandler`:

```json
{
    "name": "Wood Material",
    "diffuse": [0.8, 0.6, 0.4],
    "diffuseMap": 123456,  // Asset ID reference
    "diffuseMapTiling": [2, 2],
    "metalness": 0.2,
    "gloss": 0.5,
    "normalMap": 789012,
    "useMetalness": true
}
```

### Material Loading Flow

```mermaid
sequenceDiagram
    participant AssetRegistry
    participant MaterialHandler
    participant Asset
    participant StandardMaterial
    participant TextureAssets
    
    AssetRegistry->>MaterialHandler: load(url, callback)
    MaterialHandler->>MaterialHandler: _getFromCache(url)
    alt Cache Miss
        MaterialHandler->>MaterialHandler: fetch JSON data
        MaterialHandler->>StandardMaterial: new StandardMaterial()
        MaterialHandler->>MaterialHandler: parse properties
        loop For each texture property
            MaterialHandler->>TextureAssets: resolve asset ID
            TextureAssets-->>MaterialHandler: texture reference
            MaterialHandler->>StandardMaterial: set texture property
        end
        MaterialHandler->>Asset: set resource
    end
    MaterialHandler-->>AssetRegistry: callback(err, material)
```

**Sources:** [src/scene/materials/standard-material.js:2540-2641]()

## Material Application

### MeshInstance Material Assignment

Materials are applied to renderable objects through `MeshInstance` [src/scene/mesh-instance.js:520-538]():

```javascript
const meshInstance = new pc.MeshInstance(mesh, material, node);
// or
meshInstance.material = newMaterial;
```

When a material is assigned [src/scene/mesh-instance.js:1074-1103]():
1. Old material's `meshInstances` array is updated (remove reference)
2. New material's `meshInstances` array is updated (add reference)
3. Shader cache is cleared (variants may change)
4. Material's `dirty` flag is checked and shader regeneration triggered if needed
5. Transparency flag is synchronized to mesh instance

**Sources:** [src/scene/mesh-instance.js:520-538](), [src/scene/mesh-instance.js:1074-1103]()

### Material Update Lifecycle

```mermaid
graph TB
    PropChange["Material Property Changed"]
    
    PropChange --> DirtyCheck{"Requires<br/>Shader Regen?"}
    
    DirtyCheck -->|"No"| UpdateUniform["Update Uniform Value<br/>via ScopeId"]
    DirtyCheck -->|"Yes"| MarkDirty["Set material.dirty = true"]
    
    MarkDirty --> ClearVariants["Clear material.variants<br/>cache"]
    ClearVariants --> UpdateMeshInstances["Update meshInstances array<br/>clear shader caches"]
    
    UpdateMeshInstances --> NextFrame["Next Frame Render"]
    UpdateUniform --> NextFrame
    
    NextFrame --> GetShader["MeshInstance.getShaderInstance()"]
    GetShader --> CheckCache{"Variant<br/>in cache?"}
    
    CheckCache -->|"Yes"| UseExisting["Use Cached Shader"]
    CheckCache -->|"No"| Rebuild["Rebuild Shader Variant"]
    
    Rebuild --> UseExisting
    UseExisting --> Render["Render with Shader"]
```

**Sources:** [src/scene/materials/standard-material.js:1174-1230](), [src/scene/mesh-instance.js:746-805]()

## Material Render State

### Blend State

`BlendState` [src/scene/materials/material.js:149-150]() controls how fragments blend with the framebuffer:

```javascript
material.blendState.setColorBlend(
    pc.BLENDEQUATION_ADD,      // operation
    pc.BLENDMODE_SRC_ALPHA,    // source factor
    pc.BLENDMODE_ONE_MINUS_SRC_ALPHA // dest factor
);
material.blendState.setAlphaBlend(
    pc.BLENDEQUATION_ADD,
    pc.BLENDMODE_ONE,
    pc.BLENDMODE_ONE
);
material.blendState.blend = true; // enable blending
```

Convenience method `blendType` [src/scene/materials/material.js:497-533]() provides preset blend modes: `BLEND_NONE`, `BLEND_NORMAL`, `BLEND_ADDITIVE`, `BLEND_MULTIPLICATIVE`, etc.

**Sources:** [src/scene/materials/material.js:149-150](), [src/scene/materials/material.js:497-533]()

### Depth State

`DepthState` [src/scene/materials/material.js:152]() controls depth buffer operations:

| Property | Type | Description |
|----------|------|-------------|
| `depthTest` | `boolean` | Enable depth testing |
| `depthWrite` | `boolean` | Enable depth writing |
| `depthFunc` | `number` | Depth comparison function |
| `depthBias` | `number` | Constant depth offset |
| `depthBiasSlope` | `number` | Slope-scaled depth offset |

**Sources:** [src/scene/materials/material.js:152](), [src/scene/materials/material.js:313-344]()

### Cull Mode

The `cull` property [src/scene/materials/material.js:168]() determines face culling:
- `CULLFACE_NONE`: Render both front and back faces
- `CULLFACE_BACK`: Cull back faces (default)
- `CULLFACE_FRONT`: Cull front faces

**Sources:** [src/scene/materials/material.js:154-168]()

## Material Performance Considerations

### Shader Variant Explosion

Each unique combination of material features, lights, and mesh attributes creates a new shader variant. To minimize variants:

1. **Group similar materials**: Materials with identical feature sets share more variants
2. **Disable unused features**: Set properties to `null` or default values when not needed
3. **Use texture atlases**: Combine multiple textures to reduce material count
4. **Limit light counts**: More lights = more variants
5. **Use lightmaps**: Pre-baked lighting reduces dynamic light variants

**Sources:** [src/scene/mesh-instance.js:746-805](), [src/scene/materials/standard-material-options-builder.js:42-428]()

### Material Property Updates

Properties that require shader regeneration (marked with `material.dirty = true`):
- Adding/removing texture maps
- Changing blend modes
- Enabling/disabling features (clearCoat, sheen, iridescence, etc.)
- Changing lighting usage (`useLighting`, `useFog`, etc.)

Properties that only update uniforms (fast):
- Color values
- Scalar multipliers (metalness, gloss, etc.)
- Texture tiling/offset
- Opacity values

**Sources:** [src/scene/materials/standard-material.js:1174-1230]()

---

# Page: Mesh and Geometry

# Mesh and Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/scene/camera.js
- src/scene/light.js
- src/scene/materials/default-material.js
- src/scene/materials/material.js
- src/scene/mesh-instance.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/morph-instance.js
- src/scene/morph-target.js
- src/scene/morph.js
- src/scene/particle-system/cpu-updater.js
- src/scene/particle-system/gpu-updater.js
- src/scene/particle-system/particle-emitter.js
- src/scene/scene.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleInputRgba8.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleOutputRgba8.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleUpdaterNoRespawn.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleUpdaterRespawn.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleInputRgba8.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleOutputRgba8.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleUpdaterNoRespawn.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleUpdaterRespawn.js
- src/scene/skin.js

</details>



## Purpose and Scope

This page documents the mesh and geometry system in the PlayCanvas Engine, covering vertex/index data management, mesh instancing, and geometric primitive definitions. The system provides two primary APIs for mesh creation: a simplified API via `Mesh` class methods, and direct manipulation of vertex/index buffers. For information about materials applied to meshes, see [Materials](#3.6). For model component integration, see [Model and Render Components](#4.1).

**Sources:** [src/scene/mesh.js:95-170]()

---

## System Architecture

The mesh and geometry system is built around three core abstractions that separate data definition, storage, and rendering:

```mermaid
graph TB
    subgraph "Geometry Definition"
        Geometry["Geometry<br/>(positions, normals, uvs, indices)"]
    end
    
    subgraph "GPU Storage"
        Mesh["Mesh<br/>VertexBuffer + IndexBuffer<br/>Primitive Definition"]
        VertexBuffer["VertexBuffer<br/>GPU vertex data"]
        IndexBuffer["IndexBuffer<br/>GPU index data"]
        VertexFormat["VertexFormat<br/>Attribute layout"]
    end
    
    subgraph "Rendering"
        MeshInstance["MeshInstance<br/>Mesh + Material + Transform"]
        Material["Material<br/>Shaders + Parameters"]
        GraphNode["GraphNode<br/>World Transform"]
    end
    
    subgraph "Advanced Features"
        Morph["Morph<br/>MorphTarget[]<br/>Delta positions/normals"]
        MorphInstance["MorphInstance<br/>Target weights"]
        Skin["Skin<br/>Bone names + IBP matrices"]
        SkinInstance["SkinInstance<br/>Bone transforms"]
    end
    
    Geometry -->|"Mesh.fromGeometry()"| Mesh
    Mesh --> VertexBuffer
    Mesh --> IndexBuffer
    VertexBuffer --> VertexFormat
    
    Mesh --> MeshInstance
    Material --> MeshInstance
    GraphNode --> MeshInstance
    
    Morph --> MorphInstance
    MorphInstance -.attached to.-> MeshInstance
    Skin --> SkinInstance
    SkinInstance -.attached to.-> MeshInstance
```

**Sources:** [src/scene/mesh.js:171-294](), [src/scene/mesh-instance.js:242-350](), [src/scene/morph.js:20-73](), [src/scene/skin.js:7-27]()

---

## Mesh Class

The `Mesh` class encapsulates vertex and index data on the GPU and defines how that data should be interpreted for rendering.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `vertexBuffer` | `VertexBuffer` | GPU vertex data storage |
| `indexBuffer` | `IndexBuffer[]` | Array of index buffers (solid, wireframe) |
| `primitive` | `Object[]` | Primitive type and draw range definitions |
| `aabb` | `BoundingBox` | Object-space bounding box |
| `skin` | `Skin\|null` | Skinning data (bone names, inverse bind matrices) |
| `morph` | `Morph\|null` | Morph target deformation data |

**Sources:** [src/scene/mesh.js:171-259]()

### Primitive Definition

The `primitive` array defines how vertex/index data is interpreted. Each primitive object contains:

```javascript
{
    type: PRIMITIVE_TRIANGLES,  // POINTS, LINES, TRIANGLES, etc.
    base: 0,                     // First index/vertex offset
    baseVertex: 0,               // Added to indices (WebGPU only)
    count: 36,                   // Number of indices/vertices
    indexed: true                // Use index buffer if true
}
```

**Sources:** [src/scene/mesh.js:189-216]()

### Simple Mesh API

The `Mesh` class provides high-level methods that hide `VertexFormat` complexity:

```mermaid
graph LR
    subgraph "Simple API Methods"
        setPositions["setPositions(data, numComponents)"]
        setNormals["setNormals(data)"]
        setUvs["setUvs(channel, data, numComponents)"]
        setColors["setColors32(data, numComponents)"]
        setIndices["setIndices(data)"]
        update["update(primitiveType)"]
    end
    
    subgraph "Internal Processing"
        GeometryData["GeometryData<br/>vertexStreamDictionary<br/>indices"]
        GeometryVertexStream["GeometryVertexStream<br/>data + format info"]
    end
    
    subgraph "GPU Resources"
        VB["VertexBuffer"]
        IB["IndexBuffer"]
        VF["VertexFormat<br/>(auto-generated)"]
    end
    
    setPositions --> GeometryData
    setNormals --> GeometryData
    setUvs --> GeometryData
    setColors --> GeometryData
    setIndices --> GeometryData
    
    GeometryData --> GeometryVertexStream
    
    update --> VF
    GeometryVertexStream --> VB
    GeometryData --> IB
    VF --> VB
```

**Example usage:**

```javascript
const mesh = new Mesh(device);
mesh.setPositions([0, 0, 0,  1, 0, 0,  1, 1, 0,  0, 1, 0]);
mesh.setNormals(calculateNormals(positions, indices));
mesh.setUvs(0, [0, 0,  1, 0,  1, 1,  0, 1]);
mesh.setIndices([0, 1, 2,  0, 2, 3]);
mesh.update(PRIMITIVE_TRIANGLES);
```

**Sources:** [src/scene/mesh.js:95-156](), [src/scene/mesh.js:571-637](), [src/scene/mesh.js:30-94]()

### Vertex Stream Management

```mermaid
graph TB
    setVertexStream["mesh.setVertexStream(semantic, data, componentCount)"]
    
    subgraph "GeometryData Storage"
        dict["vertexStreamDictionary[semantic]"]
        stream["GeometryVertexStream<br/>data, componentCount, dataType"]
    end
    
    subgraph "Update Process"
        buildFormat["_updateVertexFormat()"]
        createVB["Create/Update VertexBuffer"]
        copyData["Copy data to GPU"]
    end
    
    setVertexStream --> dict
    dict --> stream
    
    stream --> buildFormat
    buildFormat --> createVB
    stream --> copyData
    
    style setVertexStream fill:#e1f5ff
```

Supported semantics:
- `SEMANTIC_POSITION` - Vertex positions
- `SEMANTIC_NORMAL` - Vertex normals  
- `SEMANTIC_TANGENT` - Tangent vectors (4 components)
- `SEMANTIC_COLOR` - Vertex colors
- `SEMANTIC_TEXCOORD` (0-7) - UV coordinates
- `SEMANTIC_BLENDINDICES` - Skinning bone indices
- `SEMANTIC_BLENDWEIGHT` - Skinning bone weights

**Sources:** [src/scene/mesh.js:638-729](), [src/scene/mesh.js:85-93]()

### Creating from Geometry

The static `Mesh.fromGeometry()` method creates a mesh from a `Geometry` object:

```javascript
const geometry = new Geometry();
geometry.positions = [0, 0, 0, 1, 0, 0, 1, 1, 0];
geometry.normals = [0, 0, 1, 0, 0, 1, 0, 0, 1];
geometry.uvs = [0, 0, 1, 0, 1, 1];
geometry.indices = [0, 1, 2];

const mesh = Mesh.fromGeometry(device, geometry, {
    storageVertex: false,  // Storage buffer access (WebGPU)
    storageIndex: false    // Storage buffer access (WebGPU)
});
```

**Sources:** [src/scene/mesh.js:297-352]()

---

## MeshInstance Class

`MeshInstance` combines a `Mesh`, `Material`, and `GraphNode` to create a renderable object. Multiple mesh instances can reference the same mesh with different materials and transforms.

### Architecture

```mermaid
graph TB
    subgraph "MeshInstance Components"
        MI["MeshInstance"]
        Mesh["mesh: Mesh<br/>Geometry data"]
        Material["material: Material<br/>Shader + parameters"]
        Node["node: GraphNode<br/>Transform hierarchy"]
    end
    
    subgraph "Rendering State"
        visible["visible: boolean"]
        castShadow["castShadow: boolean"]
        receiveShadow["receiveShadow: boolean"]
        cull["cull: boolean<br/>frustum culling"]
        drawOrder["drawOrder: number"]
        layer["layers: Layer[]"]
    end
    
    subgraph "Shader Management"
        ShaderCache["Map<variantKey, ShaderInstance>"]
        ShaderInstance["ShaderInstance<br/>shader + bindGroup + uniformBuffer"]
        VariantKey["Variant Key<br/>(defines + passId + shaderId)"]
    end
    
    subgraph "Advanced Rendering"
        InstancingData["InstancingData<br/>Hardware instancing"]
        IndirectData["DrawCommands<br/>GPU-driven rendering"]
        CustomAabb["customAabb: BoundingBox<br/>Override bounds"]
    end
    
    MI --> Mesh
    MI --> Material
    MI --> Node
    MI --> visible
    MI --> castShadow
    MI --> ShaderCache
    ShaderCache --> ShaderInstance
    ShaderInstance --> VariantKey
    
    MI -.optional.-> InstancingData
    MI -.optional.-> IndirectData
    MI -.optional.-> CustomAabb
```

**Sources:** [src/scene/mesh-instance.js:242-350](), [src/scene/mesh-instance.js:86-171]()

### Core Properties and State

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `mesh` | `Mesh` | - | Reference to mesh geometry |
| `material` | `Material` | - | Material defining appearance |
| `node` | `GraphNode` | - | Transform node |
| `visible` | `boolean` | `true` | Rendering enabled |
| `castShadow` | `boolean` | `false` | Cast shadows from lights |
| `receiveShadow` | `boolean` | `true` | Receive shadows |
| `cull` | `boolean` | `true` | Enable frustum culling |
| `drawOrder` | `number` | `0` | Manual sort order |
| `renderStyle` | `number` | `RENDERSTYLE_SOLID` | Solid/wireframe/points |

**Sources:** [src/scene/mesh-instance.js:242-316]()

### Shader Variant Caching

Each `MeshInstance` maintains a cache of shader variants based on rendering context:

```mermaid
graph LR
    subgraph "Variant Key Generation"
        Pass["Shader Pass ID"]
        Defines["Material Defines<br/>(UV0, TANGENTS, etc)"]
        MeshFeatures["Mesh Features<br/>(MORPH, SKIN, etc)"]
        LightingKey["Lighting Configuration"]
    end
    
    subgraph "Cache Lookup"
        Hash["hash32Fnv1a(key)"]
        Cache["_shaderCache<br/>Map<hash, ShaderInstance>"]
    end
    
    subgraph "ShaderInstance"
        Shader["shader: Shader"]
        BindGroup["bindGroup: BindGroup<br/>Mesh textures/samplers"]
        UniformBuffer["uniformBuffer: UniformBuffer<br/>Mesh uniforms"]
    end
    
    Pass --> Hash
    Defines --> Hash
    MeshFeatures --> Hash
    LightingKey --> Hash
    
    Hash --> Cache
    Cache --> Shader
    Cache --> BindGroup
    Cache --> UniformBuffer
```

**Sources:** [src/scene/mesh-instance.js:86-171](), [src/scene/mesh-instance.js:945-1053]()

### Bounding Volume Management

`MeshInstance` computes world-space bounding volumes for culling:

```mermaid
graph TB
    MeshAABB["mesh.aabb<br/>Object-space AABB"]
    CustomAABB["customAabb<br/>Override (skinning)"]
    
    WorldTransform["node.worldTransform"]
    
    subgraph "AABB Update"
        UseCustom{{"customAabb?"}}
        TransformMesh["Transform mesh.aabb<br/>by worldTransform"]
        TransformCustom["Transform customAabb<br/>by worldTransform"]
    end
    
    WorldAABB["_aabb<br/>World-space AABB"]
    BoundingSphere["_sphere<br/>World-space sphere"]
    
    MeshAABB --> UseCustom
    CustomAABB --> UseCustom
    UseCustom -->|No| TransformMesh
    UseCustom -->|Yes| TransformCustom
    
    WorldTransform --> TransformMesh
    WorldTransform --> TransformCustom
    
    TransformMesh --> WorldAABB
    TransformCustom --> WorldAABB
    WorldAABB --> BoundingSphere
    
    style CustomAABB fill:#ffe1e1
```

The `customAabb` is useful for skinned meshes to avoid per-frame bone-based AABB computation:

```javascript
// Set oversized AABB for skinned character
meshInstance.setCustomAabb(new BoundingBox(
    new Vec3(-1, 0, -1),  // min
    new Vec3(1, 2, 1)     // max
));
```

**Sources:** [src/scene/mesh-instance.js:1217-1314](), [src/framework/components/model/component.js:222-251]()

---

## Hardware Instancing

Hardware instancing renders multiple copies of the same mesh with a single draw call, using a per-instance vertex buffer.

### Instancing Setup

```mermaid
graph TB
    subgraph "Per-Instance Data"
        InstanceVB["Vertex Buffer<br/>(world matrices)"]
        Format["VertexFormat<br/>SEMANTIC_ATTR12-15<br/>(mat4 as 4×vec4)"]
    end
    
    subgraph "MeshInstance Configuration"
        setInstancing["meshInstance.setInstancing(vb, destroyVb)"]
        InstancingData["instancingData<br/>vertexBuffer<br/>count"]
    end
    
    subgraph "Rendering"
        DrawInstanced["device.draw()<br/>instanceCount = count"]
    end
    
    InstanceVB --> setInstancing
    Format --> InstanceVB
    setInstancing --> InstancingData
    InstancingData --> DrawInstanced
```

**Usage example:**

```javascript
// Create per-instance vertex buffer with world matrices
const instanceVB = new VertexBuffer(device, format, numInstances, {
    data: matrices  // Float32Array of mat4 transforms
});

meshInstance.setInstancing(instanceVB, true);  // true = destroy VB with mesh
meshInstance.instancingCount = numInstances;
```

**Sources:** [src/scene/mesh-instance.js:60-85](), [src/scene/mesh-instance.js:1471-1527]()

---

## Multi-Draw Rendering

Multi-draw allows submitting multiple sub-draws with a single API call. On WebGL2, this uses the `WEBGL_multi_draw` extension; on WebGPU, it uses indirect multi-draw.

### Multi-Draw Architecture

```mermaid
graph TB
    subgraph "Setup"
        setMultiDraw["meshInstance.setMultiDraw(camera, count)"]
        DrawCommands["DrawCommands<br/>Storage for sub-draws"]
    end
    
    subgraph "Population"
        add["drawCommands.add(<br/>  indexCount,<br/>  instanceCount,<br/>  firstIndex,<br/>  baseVertex<br/>)"]
        update["drawCommands.update(count)"]
    end
    
    subgraph "Rendering"
        WebGL2["WebGL2:<br/>WEBGL_multi_draw"]
        WebGPU["WebGPU:<br/>Indirect multi-draw"]
        Fallback["Fallback:<br/>Loop of single draws"]
    end
    
    setMultiDraw --> DrawCommands
    DrawCommands --> add
    add --> update
    
    update --> WebGL2
    update --> WebGPU
    update --> Fallback
    
    style WebGL2 fill:#e1f5ff
    style WebGPU fill:#ffe1ff
```

**Usage example:**

```javascript
// Allocate multi-draw with 2 sub-draws
const cmd = meshInstance.setMultiDraw(null, 2);

// Define sub-draws (two separate parts of same mesh)
cmd.add(36, 1, 0, 0);   // First 36 indices
cmd.add(60, 1, 36, 0);  // Next 60 indices starting at index 36

// Commit changes
cmd.update(2);
```

**Sources:** [src/scene/mesh-instance.js:1529-1567]()

---

## GPU-Driven Indirect Rendering

Indirect rendering (WebGPU only) uses GPU storage buffers for draw parameters, enabling compute shader-driven culling and LOD.

### Indirect Rendering Setup

```mermaid
graph TB
    subgraph "Allocation"
        getSlot["device.getIndirectDrawSlot(count)"]
        Slot["Slot index in<br/>storage buffer"]
    end
    
    subgraph "Assignment"
        setIndirect["meshInstance.setIndirect(<br/>  camera,<br/>  slot,<br/>  count<br/>)"]
        IndirectData["Per-camera mapping:<br/>camera → slot"]
    end
    
    subgraph "Compute Shader"
        ComputePass["Compute shader writes:<br/>- indexCount<br/>- instanceCount<br/>- firstIndex<br/>- baseVertex<br/>- baseInstance"]
        StorageBuffer["Storage Buffer<br/>@binding(X)"]
    end
    
    subgraph "Rendering"
        IndirectDraw["drawIndexedIndirect(<br/>  storageBuffer,<br/>  offset<br/>)"]
    end
    
    getSlot --> Slot
    Slot --> setIndirect
    setIndirect --> IndirectData
    
    ComputePass --> StorageBuffer
    StorageBuffer --> IndirectDraw
    IndirectData --> IndirectDraw
```

**Usage example:**

```javascript
// Allocate slot for 100 draw commands
const slot = app.graphicsDevice.getIndirectDrawSlot(100);

// Assign to mesh instance
meshInstance.setIndirect(null, slot, 100);

// Compute shader populates the storage buffer at runtime
```

**Sources:** [src/scene/mesh-instance.js:1569-1611]()

---

## Morph Targets and Skinning Data

Mesh deformation is handled through morph targets (blend shapes) and skeletal skinning.

### Morph System

```mermaid
graph TB
    subgraph "Morph Definition"
        MorphTarget["MorphTarget<br/>deltaPositions<br/>deltaNormals<br/>defaultWeight"]
        Morph["Morph<br/>targets: MorphTarget[]<br/>texture-based storage"]
    end
    
    subgraph "Per-Instance State"
        MorphInstance["MorphInstance<br/>weights: float[]<br/>Active target selection"]
        Texture["Position/Normal<br/>Delta Textures"]
    end
    
    subgraph "Rendering"
        VertexShader["Vertex Shader<br/>Apply weighted deltas"]
        GPU["GPU Blend<br/>render to texture"]
    end
    
    MorphTarget --> Morph
    Morph --> MorphInstance
    Morph --> Texture
    
    MorphInstance --> VertexShader
    Texture --> VertexShader
    
    MorphInstance -.GPU mode.-> GPU
    Texture -.GPU mode.-> GPU
```

**Morph usage:**

```javascript
// Create morph targets
const targets = [
    new MorphTarget({ 
        deltaPositions: [...],  // Position deltas
        defaultWeight: 0.0 
    }),
    new MorphTarget({ 
        deltaPositions: [...],
        defaultWeight: 0.0 
    })
];

// Create morph
const morph = new Morph(targets, device);
mesh.morph = morph;

// Create instance and set weights
const morphInstance = new MorphInstance(morph);
morphInstance.setWeight(0, 0.5);  // 50% of first target
```

**Sources:** [src/scene/morph.js:20-73](), [src/scene/morph-instance.js:15-49](), [src/scene/morph-target.js:7-24]()

### Skinning System

```mermaid
graph TB
    subgraph "Skin Definition"
        Skin["Skin<br/>boneNames: string[]<br/>inverseBindPose: Mat4[]"]
    end
    
    subgraph "Mesh Data"
        BlendIndices["SEMANTIC_BLENDINDICES<br/>Bone indices per vertex"]
        BlendWeights["SEMANTIC_BLENDWEIGHT<br/>Bone weights per vertex"]
    end
    
    subgraph "Per-Instance State"
        SkinInstance["SkinInstance<br/>bones: GraphNode[]<br/>boneMatrices: Mat4[]"]
    end
    
    subgraph "Rendering"
        UpdateMatrices["Update bone matrices<br/>world × inverseBindPose"]
        VertexShader["Vertex Shader<br/>Blend by weights"]
    end
    
    Skin --> SkinInstance
    BlendIndices --> VertexShader
    BlendWeights --> VertexShader
    SkinInstance --> UpdateMatrices
    UpdateMatrices --> VertexShader
```

The `Skin` class stores static bone configuration:

```javascript
const skin = new Skin(device, 
    inverseBindPoseMatrices,  // Mat4[] - IBP transforms
    boneNames                  // string[] - Bone identifiers
);
mesh.skin = skin;
```

**Sources:** [src/scene/skin.js:7-27](), [src/scene/mesh.js:442-568]()

---

## Integration with Model Component

The `ModelComponent` creates and manages `MeshInstance` objects for entities:

```mermaid
graph TB
    subgraph "ModelComponent"
        Type["type: 'asset'|'box'|'sphere'..."]
        Asset["asset: Asset (model)"]
        Model["model: Model"]
    end
    
    subgraph "Primitive Types"
        Primitives["getShapePrimitive(type)<br/>→ cached Mesh"]
    end
    
    subgraph "Asset-Based"
        LoadAsset["Load model asset"]
        CloneModel["Clone or reference"]
    end
    
    subgraph "Model Structure"
        ModelClass["Model<br/>graph: GraphNode<br/>meshInstances: MeshInstance[]"]
        MI["MeshInstance[]"]
    end
    
    Type -->|"'box','sphere'..."| Primitives
    Type -->|"'asset'"| Asset
    Asset --> LoadAsset
    LoadAsset --> CloneModel
    
    Primitives --> Model
    CloneModel --> Model
    Model --> ModelClass
    ModelClass --> MI
    
    style Type fill:#e1f5ff
```

**Component usage:**

```javascript
// Primitive type
entity.addComponent('model', {
    type: 'box',
    material: material
});

// Asset-based
entity.addComponent('model', {
    type: 'asset',
    asset: modelAssetId,
    castShadows: true
});
```

**Sources:** [src/framework/components/model/component.js:253-323](), [src/scene/model.js:10-60]()

---

## GeometryData Internal Management

The `GeometryData` class manages mesh modifications via the Simple API:

```mermaid
graph TB
    subgraph "GeometryData State"
        recreate["recreate: boolean<br/>Force buffer recreation"]
        verticesUsage["verticesUsage<br/>BUFFER_STATIC|DYNAMIC"]
        indicesUsage["indicesUsage<br/>BUFFER_STATIC|DYNAMIC"]
        maxVertices["maxVertices<br/>Buffer capacity"]
        vertexCount["vertexCount<br/>Used vertices"]
    end
    
    subgraph "Dirty Flags"
        vertexStreamsUpdated["vertexStreamsUpdated"]
        indexStreamUpdated["indexStreamUpdated"]
    end
    
    subgraph "Data Storage"
        vertexStreamDictionary["vertexStreamDictionary<br/>[semantic] → GeometryVertexStream"]
        indices["indices: TypedArray"]
    end
    
    subgraph "Update Flow"
        setPositions["setPositions()"]
        update["update()"]
        createBuffers["Create/Update<br/>VertexBuffer<br/>IndexBuffer"]
    end
    
    setPositions --> vertexStreamDictionary
    setPositions --> vertexStreamsUpdated
    vertexStreamDictionary --> update
    vertexStreamsUpdated --> update
    update --> createBuffers
    
    style vertexStreamsUpdated fill:#ffe1e1
```

The system optimizes buffer updates:
- If `recreate` is false, existing buffers are updated in-place
- If `vertexCount` exceeds `maxVertices`, buffers are reallocated
- Dirty flags prevent unnecessary GPU uploads

**Sources:** [src/scene/mesh.js:30-82](), [src/scene/mesh.js:730-900]()

---

## Performance Considerations

### Buffer Usage Patterns

```javascript
// Static mesh (updated once)
mesh.setVerticesUsage(BUFFER_STATIC);
mesh.setIndicesUsage(BUFFER_STATIC);

// Dynamic mesh (updated frequently)
mesh.setVerticesUsage(BUFFER_DYNAMIC);
mesh.setIndicesUsage(BUFFER_DYNAMIC);
```

### Custom AABB for Skinned Meshes

Computing accurate AABB for skinned meshes is expensive. Use `customAabb` to avoid per-frame recalculation:

```javascript
// Set conservative AABB encompassing all animation poses
meshInstance.setCustomAabb(new BoundingBox(
    new Vec3(-2, 0, -2),
    new Vec3(2, 3, 2)
));
```

### Instancing vs Multi-Draw vs Indirect

| Method | Best For | Draw Calls | Flexibility |
|--------|----------|------------|-------------|
| **Instancing** | Identical objects, simple transforms | 1 per instance batch | Low (shared material/mesh) |
| **Multi-Draw** | Same mesh, different sub-ranges | 1 per batch | Medium (sub-mesh selection) |
| **Indirect** | GPU-driven culling/LOD | 1 per batch | High (GPU-controlled) |

**Sources:** [src/scene/mesh-instance.js:186-240]()

---

## Summary

The mesh and geometry system provides:

1. **Mesh**: GPU vertex/index storage with Simple API and direct buffer access
2. **MeshInstance**: Renderable objects combining geometry, material, and transform
3. **Advanced Features**: Instancing, multi-draw, indirect rendering, morphing, skinning
4. **Component Integration**: ModelComponent manages mesh instances in the entity hierarchy

The architecture separates data (Mesh), rendering state (MeshInstance), and scene integration (ModelComponent), enabling efficient memory use and flexible rendering strategies.

**Sources:** [src/scene/mesh.js:1-1616](), [src/scene/mesh-instance.js:1-2200](), [src/framework/components/model/component.js:1-1219]()

---

# Page: Textures and Render Targets

# Textures and Render Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/lightmapper/lightmapper.js
- src/platform/graphics/constants.js
- src/platform/graphics/graphics-device.js
- src/platform/graphics/null/null-graphics-device.js
- src/platform/graphics/render-target.js
- src/platform/graphics/texture-utils.js
- src/platform/graphics/texture.js
- src/platform/graphics/webgl/webgl-gpu-profiler.js
- src/platform/graphics/webgl/webgl-graphics-device.js
- src/platform/graphics/webgl/webgl-texture.js
- src/platform/graphics/webgpu/constants.js
- src/platform/graphics/webgpu/webgpu-gpu-profiler.js
- src/platform/graphics/webgpu/webgpu-graphics-device.js
- src/platform/graphics/webgpu/webgpu-mipmap-renderer.js
- src/platform/graphics/webgpu/webgpu-query-set.js
- src/platform/graphics/webgpu/webgpu-render-pipeline.js
- src/platform/graphics/webgpu/webgpu-render-target.js
- src/platform/graphics/webgpu/webgpu-texture.js
- src/scene/composition/layer-composition.js
- src/scene/composition/render-action.js
- src/scene/renderer/forward-renderer.js
- src/scene/renderer/renderer.js
- src/scene/renderer/shadow-renderer.js

</details>



This document describes textures and render targets in the PlayCanvas engine. The `Texture` class represents GPU texture resources, while the `RenderTarget` class represents framebuffers for off-screen rendering. Both are managed by the graphics device and have platform-specific implementations for WebGL2 and WebGPU.

For information about materials that use textures, see [Materials](#3.4). For the graphics device abstraction, see [Graphics Device Abstraction](#3.1).

## Class Architecture

**Texture Class Hierarchy**

```mermaid
classDiagram
    class Texture {
        +GraphicsDevice device
        +string name
        +number width
        +number height
        +number format
        +boolean _cubemap
        +boolean _volume
        +number _arrayLength
        +number minFilter
        +number magFilter
        +number addressU
        +number addressV
        +number addressW
        +number anisotropy
        +upload()
        +lock()
        +unlock()
        +destroy()
    }
    
    class WebglTexture {
        +GLTexture _glTexture
        +GLenum _glTarget
        +GLenum _glFormat
        +initialize()
        +upload()
    }
    
    class WebgpuTexture {
        +GPUTexture gpuTexture
        +GPUTextureView view
        +GPUSampler[] samplers
        +create()
        +uploadData()
    }
    
    class RenderTarget {
        +GraphicsDevice _device
        +Texture[] _colorBuffers
        +Texture _depthBuffer
        +number _samples
        +init()
        +destroy()
    }
    
    class WebglRenderTarget {
        +WebGLFramebuffer _glFrameBuffer
        +initialize()
    }
    
    class WebgpuRenderTarget {
        +ColorAttachment[] colorAttachments
        +DepthAttachment depthAttachment
        +GPURenderPassDescriptor renderPassDescriptor
        +init()
    }
    
    Texture --> WebglTexture : impl
    Texture --> WebgpuTexture : impl
    RenderTarget --> WebglRenderTarget : impl
    RenderTarget --> WebgpuRenderTarget : impl
    RenderTarget --> Texture : uses
```

Sources: [src/platform/graphics/texture.js:62-335](), [src/platform/graphics/webgl/webgl-texture.js:61-98](), [src/platform/graphics/webgpu/webgpu-texture.js:47-91](), [src/platform/graphics/render-target.js:19-184](), [src/platform/graphics/webgpu/webgpu-render-target.js:110-156]()

## Texture Creation

The `Texture` class constructor accepts a `GraphicsDevice` and an options object specifying texture properties. The device creates a platform-specific implementation (`WebglTexture` or `WebgpuTexture`) through the factory method `createTextureImpl()`.

**Texture Construction Flow**

```mermaid
sequenceDiagram
    participant User
    participant Texture
    participant GraphicsDevice
    participant WebglTexture
    participant WebgpuTexture
    
    User->>Texture: new Texture(device, options)
    Texture->>Texture: validate options
    Texture->>Texture: set properties (_width, _height, _format)
    Texture->>GraphicsDevice: createTextureImpl(this)
    alt WebGL2
        GraphicsDevice->>WebglTexture: new WebglTexture(texture)
        WebglTexture->>WebglTexture: initialize(device, texture)
        WebglTexture->>WebglTexture: gl.createTexture()
    else WebGPU
        GraphicsDevice->>WebgpuTexture: new WebgpuTexture(texture)
        WebgpuTexture->>WebgpuTexture: create(device)
        WebgpuTexture->>WebgpuTexture: wgpu.createTexture(desc)
    end
    Texture->>Texture: upload() if levels provided
```

Sources: [src/platform/graphics/texture.js:228-305](), [src/platform/graphics/graphics-device.js:681-683](), [src/platform/graphics/webgl/webgl-texture.js:108-335](), [src/platform/graphics/webgpu/webgpu-texture.js:93-143]()

### Texture Types

The `Texture` class supports multiple texture types based on constructor options:

| Type | Property | Description |
|------|----------|-------------|
| 2D Texture | `_cubemap: false, _volume: false, _arrayLength: 0` | Standard 2D texture |
| Cubemap | `_cubemap: true` | 6 faces for environment mapping |
| 3D Texture | `_volume: true` | 3D volume texture with depth |
| 2D Array | `_arrayLength > 0` | Array of 2D textures |

Sources: [src/platform/graphics/texture.js:248-251]()

## Texture Formats

Texture pixel formats are defined by constants in [src/platform/graphics/constants.js:474-806](). The `PIXELFORMAT_*` constants specify how pixel data is stored and interpreted.

### Common Formats

| Constant | Bytes per Pixel | Usage |
|----------|----------------|--------|
| `PIXELFORMAT_RGB8` | 3 | Standard color without alpha |
| `PIXELFORMAT_RGBA8` | 4 | Standard color with alpha |
| `PIXELFORMAT_RGB565` | 2 | 16-bit color |
| `PIXELFORMAT_RGBA16F` | 8 | Half-float HDR |
| `PIXELFORMAT_RGBA32F` | 16 | Full float HDR |
| `PIXELFORMAT_111110F` | 4 | Packed float HDR |
| `PIXELFORMAT_R32F` | 4 | Single channel float |
| `PIXELFORMAT_DEPTH` | 4 | Depth buffer |
| `PIXELFORMAT_DEPTHSTENCIL` | 4 | Depth + stencil |

### Compressed Formats

Compressed formats reduce memory usage and bandwidth:

| Format Family | Constants | Platform Support |
|--------------|-----------|-----------------|
| DXT/BC | `PIXELFORMAT_DXT1`, `PIXELFORMAT_DXT3`, `PIXELFORMAT_DXT5`, `PIXELFORMAT_BC6F`, `PIXELFORMAT_BC7` | Desktop (WebGL/WebGPU) |
| ETC | `PIXELFORMAT_ETC1`, `PIXELFORMAT_ETC2_RGB`, `PIXELFORMAT_ETC2_RGBA` | Mobile (WebGL2/WebGPU) |
| ASTC | `PIXELFORMAT_ASTC_4x4` | Mobile (WebGL2/WebGPU) |
| PVRTC | `PIXELFORMAT_PVRTC_2BPP_RGB_1`, `PIXELFORMAT_PVRTC_4BPP_RGBA_1` | iOS (WebGL) |

### Platform Format Mapping

WebGL and WebGPU use different internal format representations:

**WebGL Format Initialization**
```mermaid
flowchart LR
    PIXELFORMAT["PIXELFORMAT_*"]
    WebglTexture["WebglTexture.initialize()"]
    glFormat["_glFormat (GLenum)"]
    glInternalFormat["_glInternalFormat (GLenum)"]
    glPixelType["_glPixelType (GLenum)"]
    
    PIXELFORMAT --> WebglTexture
    WebglTexture --> glFormat
    WebglTexture --> glInternalFormat
    WebglTexture --> glPixelType
```

**WebGPU Format Mapping**
```mermaid
flowchart LR
    PIXELFORMAT["PIXELFORMAT_*"]
    gpuTextureFormats["gpuTextureFormats[]"]
    GPUTextureFormat["GPUTextureFormat string"]
    
    PIXELFORMAT --> gpuTextureFormats
    gpuTextureFormats --> GPUTextureFormat
```

Sources: [src/platform/graphics/constants.js:474-806](), [src/platform/graphics/webgl/webgl-texture.js:118-335](), [src/platform/graphics/webgpu/constants.js:20-83]()

## Texture Upload

Texture data is uploaded to the GPU through the `upload()` method, which handles various source formats including typed arrays, HTMLImageElement, HTMLCanvasElement, and HTMLVideoElement.

**Upload Process**

```mermaid
sequenceDiagram
    participant User
    participant Texture
    participant ImplWebgl as "WebglTexture/WebgpuTexture"
    participant Device
    participant GPU
    
    User->>Texture: setSource(imageData) or lock()
    User->>Texture: upload()
    Texture->>Texture: set _needsUpload = true
    
    Note over Texture,Device: During render frame
    Device->>Texture: _uploadDirtyTextures()
    Texture->>ImplWebgl: upload()
    
    alt Typed Array Data
        ImplWebgl->>ImplWebgl: uploadTypedArrayData()
    else Image/Canvas/Video
        ImplWebgl->>ImplWebgl: uploadExternalImage()
    end
    
    ImplWebgl->>GPU: gl.texImage2D() or queue.writeTexture()
    
    alt Generate Mipmaps
        Texture->>ImplWebgl: generateMipmaps()
        ImplWebgl->>GPU: gl.generateMipmap() or render mips
    end
```

Sources: [src/platform/graphics/texture.js:826-867](), [src/platform/graphics/webgl/webgl-texture.js:337-569](), [src/platform/graphics/webgpu/webgpu-texture.js:283-443]()

### Lock/Unlock Pattern

For procedurally generated textures, the lock/unlock pattern provides direct access to pixel data:

```javascript
const pixels = texture.lock();  // Returns typed array
// Modify pixels...
texture.unlock();               // Marks for upload
texture.upload();              // Uploads to GPU
```

Sources: [src/platform/graphics/texture.js:972-1020]()

## Texture Properties

Texture sampling behavior is controlled by filtering, addressing, and anisotropy properties. These properties are set during construction or modified later, triggering `propertyChanged()` calls to update GPU state.

### Filtering

The `minFilter` and `magFilter` properties control texture sampling quality:

| Constant | Value | Description |
|----------|-------|-------------|
| `FILTER_NEAREST` | 0 | Point sampling |
| `FILTER_LINEAR` | 1 | Bilinear filtering |
| `FILTER_NEAREST_MIPMAP_NEAREST` | 2 | Nearest mip, point sampling |
| `FILTER_NEAREST_MIPMAP_LINEAR` | 3 | Lerp mips, point sampling |
| `FILTER_LINEAR_MIPMAP_NEAREST` | 4 | Nearest mip, bilinear filtering |
| `FILTER_LINEAR_MIPMAP_LINEAR` | 5 | Trilinear filtering |

Sources: [src/platform/graphics/constants.js:348-387](), [src/platform/graphics/texture.js:463-509]()

### Addressing Modes

The `addressU`, `addressV`, and `addressW` properties control texture coordinate wrapping:

| Constant | Value | Description |
|----------|-------|-------------|
| `ADDRESS_REPEAT` | 0 | Tile texture |
| `ADDRESS_CLAMP_TO_EDGE` | 1 | Clamp to edge pixels |
| `ADDRESS_MIRRORED_REPEAT` | 2 | Mirror and tile |

Sources: [src/platform/graphics/constants.js:1-22](), [src/platform/graphics/texture.js:520-586]()

### Anisotropic Filtering

The `anisotropy` property (1-16) improves sampling quality at oblique angles. The maximum value is device-dependent (`GraphicsDevice.maxAnisotropy`).

Sources: [src/platform/graphics/texture.js:615-628]()

### Property Change Propagation

```mermaid
flowchart TD
    User["User sets property"]
    Setter["Property setter"]
    PropertyChanged["propertyChanged(flag)"]
    ImplWebgl["WebglTexture.propertyChanged()"]
    ImplWebgpu["WebgpuTexture.propertyChanged()"]
    RenderVersion["Update renderVersionDirty"]
    
    User --> Setter
    Setter --> PropertyChanged
    PropertyChanged --> RenderVersion
    PropertyChanged --> ImplWebgl
    PropertyChanged --> ImplWebgpu
    ImplWebgl --> DirtyFlags["Set dirtyParameterFlags"]
    ImplWebgpu --> ClearSamplers["Clear samplers[]"]
```

Sources: [src/platform/graphics/texture.js:420-423](), [src/platform/graphics/webgl/webgl-texture.js:104-106](), [src/platform/graphics/webgpu/webgpu-texture.js:148-151]()

## Mipmaps

Mipmaps are precomputed lower-resolution versions of a texture, used to improve rendering quality and performance. The `Texture` class manages mipmap generation through the `mipmaps` property and `_numLevels` tracking.

### Mipmap Level Calculation

The number of mip levels is computed based on texture dimensions:

```javascript
const maxLevels = Math.floor(Math.log2(Math.max(width, height))) + 1;
```

Sources: [src/platform/graphics/texture-utils.js:29-33]()

### Automatic Generation

When `_needsMipmaps` is true, the implementation generates mipmaps after texture upload:

**WebGL**: Uses `gl.generateMipmap()`
**WebGPU**: Uses `WebgpuMipmapRenderer` to render mip levels

```mermaid
flowchart TD
    Upload["Texture upload complete"]
    NeedsMips{"_needsMipmaps?"}
    IsWebGL{"WebGL?"}
    WebGLGen["gl.generateMipmap()"]
    WebGPUGen["WebgpuMipmapRenderer"]
    RenderMips["Render each mip level"]
    
    Upload --> NeedsMips
    NeedsMips -->|true| IsWebGL
    NeedsMips -->|false| Done["Done"]
    IsWebGL -->|true| WebGLGen
    IsWebGL -->|false| WebGPUGen
    WebGPUGen --> RenderMips
    WebGLGen --> Done
    RenderMips --> Done
```

Sources: [src/platform/graphics/webgl/webgl-texture.js:544-550](), [src/platform/graphics/webgpu/webgpu-texture.js:388-405](), [src/platform/graphics/webgpu/webgpu-mipmap-renderer.js:17-130]()

## Render Targets

The `RenderTarget` class represents a framebuffer for off-screen rendering. It wraps one or more color textures and optionally a depth/stencil texture. Render targets are initialized lazily before first use through `GraphicsDevice.initRenderTarget()`.

### Render Target Structure

```mermaid
classDiagram
    class RenderTarget {
        +GraphicsDevice _device
        +Texture _colorBuffer
        +Texture[] _colorBuffers
        +Texture _depthBuffer
        +boolean _depth
        +boolean _stencil
        +number _samples
        +boolean initialized
        +init()
        +resolve()
        +copy()
    }
    
    class WebglRenderTarget {
        +WebGLFramebuffer _glFrameBuffer
        +WebGLRenderbuffer _glDepthBuffer
        +WebGLRenderbuffer _glResolveFrameBuffer
        +initialize()
        +destroy()
    }
    
    class WebgpuRenderTarget {
        +ColorAttachment[] colorAttachments
        +DepthAttachment depthAttachment
        +GPURenderPassDescriptor renderPassDescriptor
        +boolean isBackbuffer
        +init()
        +setupForRenderPass()
    }
    
    RenderTarget --> WebglRenderTarget : impl
    RenderTarget --> WebgpuRenderTarget : impl
```

Sources: [src/platform/graphics/render-target.js:19-242](), [src/platform/graphics/webgpu/webgpu-render-target.js:110-242]()

### Color and Depth Attachments

A render target can have multiple color buffers (up to `GraphicsDevice.maxColorAttachments`) and one depth buffer:

```javascript
const colorTex = new pc.Texture(device, { width: 512, height: 512 });
const depthTex = new pc.Texture(device, { 
    width: 512, 
    height: 512, 
    format: pc.PIXELFORMAT_DEPTH 
});

const rt = new pc.RenderTarget({
    colorBuffer: colorTex,
    depthBuffer: depthTex,
    samples: 4  // MSAA
});
```

Sources: [src/platform/graphics/render-target.js:152-206]()

### Multisampling

The `samples` property enables MSAA (Multi-Sample Anti-Aliasing). When `samples > 1`, the implementation allocates multisampled buffers and resolves them to the texture after rendering (unless `autoResolve` is false).

**WebGL MSAA**: Uses renderbuffers for multisampled storage, blits to texture
**WebGPU MSAA**: Uses multisampled textures, resolves during render pass

Sources: [src/platform/graphics/render-target.js:162-167](), [src/platform/graphics/webgpu/webgpu-render-target.js:242-385]()

## Platform-Specific Implementation

Both `Texture` and `RenderTarget` delegate to platform-specific implementations accessed through the `impl` property.

### WebGL Implementation

**WebglTexture** wraps a `WebGLTexture` object and manages GL state:

- `_glTexture`: The WebGLTexture handle
- `_glTarget`: GL_TEXTURE_2D, GL_TEXTURE_CUBE_MAP, GL_TEXTURE_3D, or GL_TEXTURE_2D_ARRAY
- `_glFormat`, `_glInternalFormat`, `_glPixelType`: Format specification

**WebglRenderTarget** wraps a `WebGLFramebuffer`:

- `_glFrameBuffer`: The framebuffer object
- `_glDepthBuffer`: Optional renderbuffer for depth
- `_glResolveFrameBuffer`: For MSAA resolve

Sources: [src/platform/graphics/webgl/webgl-texture.js:61-98](), [src/platform/graphics/webgl/webgl-render-target.js:1-364]()

### WebGPU Implementation

**WebgpuTexture** wraps GPU resources:

- `gpuTexture`: The GPUTexture handle
- `view`: Default GPUTextureView
- `samplers[]`: Cached GPUSampler objects for different sample types

**WebgpuRenderTarget** manages render pass state:

- `colorAttachments[]`: Array of ColorAttachment with format and multisampled buffer
- `depthAttachment`: DepthAttachment with depth texture and format
- `renderPassDescriptor`: GPURenderPassDescriptor for render pass setup

Sources: [src/platform/graphics/webgpu/webgpu-texture.js:47-274](), [src/platform/graphics/webgpu/webgpu-render-target.js:19-523]()

### Sampler Management (WebGPU)

WebGPU textures cache samplers for different sample types to avoid redundant creation:

```mermaid
flowchart LR
    GetSampler["getSampler(sampleType)"]
    CheckCache{"Sampler cached?"}
    CreateSampler["wgpu.createSampler(desc)"]
    CacheSampler["Store in samplers[sampleType]"]
    Return["Return sampler"]
    
    GetSampler --> CheckCache
    CheckCache -->|Yes| Return
    CheckCache -->|No| CreateSampler
    CreateSampler --> CacheSampler
    CacheSampler --> Return
```

Sample types include `SAMPLETYPE_FLOAT`, `SAMPLETYPE_UNFILTERABLE_FLOAT`, `SAMPLETYPE_DEPTH`, `SAMPLETYPE_INT`, and `SAMPLETYPE_UINT`.

Sources: [src/platform/graphics/webgpu/webgpu-texture.js:205-274]()

## Texture and Render Target Lifecycle

### Initialization

Textures and render targets are created by the application but only initialized on the GPU when first used:

```mermaid
sequenceDiagram
    participant App
    participant Texture
    participant Device
    participant Impl as "WebglTexture/WebgpuTexture"
    
    App->>Texture: new Texture(device, options)
    Texture->>Device: createTextureImpl(this)
    Device->>Impl: new Implementation(texture)
    Impl->>Impl: initialize() or create()
    Note over Impl: GPU resources allocated
    App->>Texture: upload()
    Texture->>Impl: upload()
    Impl->>Impl: Upload data to GPU
```

Render targets use lazy initialization through `GraphicsDevice.initRenderTarget()` called before first rendering.

Sources: [src/platform/graphics/texture.js:336-351](), [src/platform/graphics/graphics-device.js:799-817]()

### Destruction

Textures and render targets must be explicitly destroyed to free GPU resources:

```javascript
texture.destroy();      // Releases GPU texture
renderTarget.destroy(); // Releases framebuffer and attachments
```

The `destroy()` method calls the implementation's `destroy()`, removes the object from device tracking, and updates VRAM statistics.

Sources: [src/platform/graphics/texture.js:310-334](), [src/platform/graphics/render-target.js:249-277]()

### Context Loss Recovery

On context loss (WebGL only), textures and render targets lose their GPU resources but retain CPU-side state. The `loseContext()` method marks resources as invalid, and they are recreated when the context is restored.

Sources: [src/platform/graphics/texture.js:393-396](), [src/platform/graphics/graphics-device.js:582-627]()

## VRAM Tracking

The graphics device tracks texture memory usage through the `_vram` object. Each texture updates this when allocated or freed:

```javascript
device._vram.tex += gpuSize;  // On creation/resize
device._vram.tex -= gpuSize;  // On destruction
```

The `adjustVramSizeTracking()` method updates tracking and profiler hints (shadow maps, assets, lightmaps).

Sources: [src/platform/graphics/texture.js:403-418](), [src/platform/graphics/graphics-device.js:474-485]()

## Integration with Graphics Device

Textures and render targets integrate with the rendering pipeline through the graphics device:

**Device Tracking**
- All textures stored in `device.textures[]` array
- All render targets stored in `device.targets` Set
- Removed on destruction

**Render Target Usage**
- Set via `device.setRenderTarget(rt)`
- Initialized via `device.initRenderTarget(rt)`
- Current target accessed via `device.renderTarget`

**Texture Binding**
- Textures bound to shader samplers through uniform system
- Managed by bind groups (WebGPU) or texture units (WebGL)

Sources: [src/platform/graphics/graphics-device.js:264-272](), [src/platform/graphics/graphics-device.js:715-791]()

## Key Implementation Files

| Component | WebGL | WebGPU |
|-----------|-------|--------|
| Texture | [src/platform/graphics/webgl/webgl-texture.js:61-616]() | [src/platform/graphics/webgpu/webgpu-texture.js:47-643]() |
| Render Target | [src/platform/graphics/webgl/webgl-render-target.js]() | [src/platform/graphics/webgpu/webgpu-render-target.js:110-523]() |
| Base Classes | [src/platform/graphics/texture.js:62-1227]() | [src/platform/graphics/render-target.js:19-484]() |
| Constants | [src/platform/graphics/constants.js:474-806]() | [src/platform/graphics/webgpu/constants.js:20-83]() |

## Integration with Asset Pipeline

Textures are managed through the asset pipeline, which provides:

1. Loading and preprocessing
2. Reference counting and lifecycle management
3. Platform-specific optimizations
4. Hot-reloading during development

```mermaid
flowchart TD
    AssetRegistry["AssetRegistry"] -->|"registers"| TextureAsset["Texture Asset"]
    TextureAsset -->|"processed by"| TextureHandler["TextureHandler"]
    TextureHandler -->|"creates"| Texture["Texture Resource"]
    
    subgraph "Asset References"
        Material["Material"]
        Sprite["Sprite"]
        Element["UI Element"]
    end
    
    Texture -->|"referenced by"| Material
    Texture -->|"referenced by"| Sprite
    Texture -->|"referenced by"| Element
```

Sources:

## Conclusion

The PlayCanvas texture system provides a flexible and efficient approach to managing image resources for rendering. Understanding how textures are loaded, configured, and used is essential for creating optimized graphics applications with the engine.

For related information, see the [Shader System](#3.3) and [Materials](#3.4) documentation which explain how textures are utilized in the rendering process.

---

# Page: Component Systems

# Component Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/scene/camera.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



## Purpose and Scope

This document describes the Component System architecture in the PlayCanvas Engine, which implements an Entity-Component-System (ECS) pattern for managing entity behavior and rendering. Component Systems provide a modular way to add functionality to entities through reusable components.

For information about the Entity and scene graph hierarchy, see [Scene Graph and Transforms](#2.2). For the application lifecycle that orchestrates component systems, see [Application Lifecycle](#2.1). For information about specific rendering components (Model, Render, Camera, Light), see [Model and Render Components](#4.1), [Camera Component](#4.2), and [Light Component](#4.3).

---

## Architecture Overview

The component system architecture consists of three primary layers:

**ComponentSystem Layer**
- Manages component lifecycle and registration
- Stores component data in a central registry
- Provides factory methods for component creation
- Integrates with the application update loop

**Component Layer**
- Represents individual component instances attached to entities
- Exposes properties and methods for component behavior
- Manages references to underlying engine objects (e.g., `Light`, `Camera`, `Model`)

**Data Layer**
- Stores component state separately from component instances
- Enables serialization and cloning
- Provides default values for component properties

```mermaid
graph TB
    subgraph "Application Layer"
        App["AppBase<br/>systems: Map&lt;string, ComponentSystem&gt;"]
    end
    
    subgraph "System Layer"
        CompSys["ComponentSystem<br/>store: Map&lt;guid, ComponentData&gt;"]
        ModelSys["ModelComponentSystem"]
        CameraSys["CameraComponentSystem"]
        LightSys["LightComponentSystem"]
        
        CompSys --> ModelSys
        CompSys --> CameraSys
        CompSys --> LightSys
    end
    
    subgraph "Component Layer"
        Comp["Component<br/>system: ComponentSystem<br/>entity: Entity"]
        ModelComp["ModelComponent<br/>_model: Model"]
        CameraComp["CameraComponent<br/>_camera: Camera"]
        LightComp["LightComponent<br/>light: Light"]
        
        Comp --> ModelComp
        Comp --> CameraComp
        Comp --> LightComp
    end
    
    subgraph "Data Layer"
        ModelData["ModelComponentData<br/>enabled: boolean"]
        CameraData["CameraComponentData<br/>enabled: boolean"]
        LightData["LightComponentData<br/>type, color, intensity, etc."]
    end
    
    subgraph "Entity Layer"
        Entity["Entity<br/>model: ModelComponent<br/>camera: CameraComponent<br/>light: LightComponent"]
    end
    
    App --> CompSys
    ModelSys -.manages.-> ModelComp
    CameraSys -.manages.-> CameraComp
    LightSys -.manages.-> LightComp
    
    ModelComp -.stores in.-> ModelData
    CameraComp -.stores in.-> CameraData
    LightComp -.stores in.-> LightData
    
    Entity --> ModelComp
    Entity --> CameraComp
    Entity --> LightComp
    
    ModelComp --> Comp
    CameraComp --> Comp
    LightComp --> Comp
```

**Diagram: Component System Architecture**

Sources: [src/framework/application.js:122-188](), [src/framework/components/model/component.js:53-193](), [src/framework/components/camera/component.js:66-142](), [src/framework/components/light/component.js:61-136]()

---

## ComponentSystem Base Class

`ComponentSystem` is the abstract base class that all component systems extend. Each system manages a specific component type and is registered with the application.

### System Registration

Component systems are registered during application initialization. The `Application` class automatically registers all built-in systems:

```mermaid
graph LR
    App["Application.constructor"]
    AddSys["addComponentSystems"]
    Systems["ComponentSystem array"]
    AppInit["AppBase.init"]
    
    App --> AddSys
    AddSys --> Systems
    Systems --> AppInit
    
    Systems -.contains.-> RigidBody["RigidBodyComponentSystem"]
    Systems -.contains.-> Model["ModelComponentSystem"]
    Systems -.contains.-> Camera["CameraComponentSystem"]
    Systems -.contains.-> Light["LightComponentSystem"]
    Systems -.contains.-> Script["ScriptComponentSystem"]
    Systems -.contains.-> Element["ElementComponentSystem"]
```

**Diagram: System Registration Flow**

The application registers component systems in a specific order to handle dependencies:

| System Type | Purpose |
|-------------|---------|
| `RigidBodyComponentSystem` | Physics simulation |
| `CollisionComponentSystem` | Physics collision shapes |
| `ModelComponentSystem` | 3D model rendering |
| `RenderComponentSystem` | Mesh instance rendering |
| `CameraComponentSystem` | Scene cameras |
| `LightComponentSystem` | Scene lighting |
| `ScriptComponentSystem` | Custom behavior scripts |
| `ElementComponentSystem` | UI elements |
| `ParticleSystemComponentSystem` | Particle effects |
| `SpriteComponentSystem` | 2D sprites |

Sources: [src/framework/application.js:162-188]()

### Key System Properties

Each `ComponentSystem` instance maintains:

- `id`: String identifier (e.g., `"model"`, `"camera"`, `"light"`)
- `ComponentType`: Constructor for the component class
- `DataType`: Constructor for the data class
- `store`: Map of entity GUID to component data records
- `schema`: Array of property names for serialization

Sources: [src/framework/components/model/system.js:30-42](), [src/framework/components/camera/system.js:35-46](), [src/framework/components/light/system.js:25-34]()

---

## Component Base Class

`Component` is the base class for all components. Each component instance is attached to an `Entity` and managed by a `ComponentSystem`.

### Component Lifecycle

```mermaid
sequenceDiagram
    participant Entity
    participant System as "ComponentSystem"
    participant Component
    participant Data as "ComponentData"
    
    Entity->>System: addComponent(type, data)
    activate System
    System->>Data: new ComponentData()
    System->>Component: new Component(system, entity)
    System->>System: initializeComponentData(component, data)
    System->>System: store[entity.guid] = {entity, component, data}
    System-->>Entity: component
    deactivate System
    
    Entity->>Component: enabled = true
    Component->>System: fire('enable', entity)
    System->>Component: onEnable()
    
    Note over Entity,Data: Component is active
    
    Entity->>System: removeComponent(type)
    activate System
    System->>System: fire('beforeremove', entity, component)
    System->>Component: onRemove()
    System->>System: delete store[entity.guid]
    deactivate System
```

**Diagram: Component Lifecycle Sequence**

### Component Properties

All components share these base properties:

| Property | Type | Description |
|----------|------|-------------|
| `system` | `ComponentSystem` | The system that manages this component |
| `entity` | `Entity` | The entity this component is attached to |
| `enabled` | `boolean` | Whether the component is active |
| `data` | `ComponentData` | Serializable state data |

Sources: [src/framework/components/model/component.js:183-193](), [src/framework/components/camera/component.js:135-142]()

---

## Component Data Management

Component data is stored separately from component instances to enable efficient serialization and cloning.

### Data Storage Pattern

Each `ComponentSystem` maintains a `store` map that associates entity GUIDs with component records:

```javascript
// ComponentSystem.store structure
store = {
    [entityGuid]: {
        entity: Entity,
        component: Component,
        data: ComponentData
    }
}
```

### Data Access

Components access their data through the system's store:

```mermaid
graph LR
    Comp["Component"]
    Getter["get data()"]
    System["this.system"]
    Store["system.store"]
    GUID["entity.getGuid()"]
    Record["store[guid]"]
    Data["record.data"]
    
    Comp --> Getter
    Getter --> System
    Getter --> GUID
    System --> Store
    Store --> Record
    Record --> Data
    Getter -.returns.-> Data
```

**Diagram: Component Data Access Pattern**

Sources: [src/framework/components/light/component.js:97-100]()

### Component Cloning

Systems implement `cloneComponent()` to duplicate components with their data:

```mermaid
sequenceDiagram
    participant Source as "Source Entity"
    participant Clone as "Clone Entity"
    participant System as "ComponentSystem"
    
    Clone->>System: cloneComponent(source, clone)
    activate System
    System->>Source: Read component properties
    System->>System: Create data object
    System->>Clone: addComponent(clone, data)
    System->>Clone: Copy additional state
    System-->>Clone: cloned component
    deactivate System
```

**Diagram: Component Cloning Sequence**

Sources: [src/framework/components/model/system.js:84-147](), [src/framework/components/camera/system.js:114-148]()

---

## Major Component Categories

The engine provides component systems across several functional categories:

### Rendering Components

| Component | System | Purpose |
|-----------|--------|---------|
| `ModelComponent` | `ModelComponentSystem` | Renders 3D models and primitive shapes |
| `RenderComponent` | `RenderComponentSystem` | Renders individual mesh instances |
| `CameraComponent` | `CameraComponentSystem` | Defines viewpoint and rendering parameters |
| `LightComponent` | `LightComponentSystem` | Provides scene lighting |
| `SpriteComponent` | `SpriteComponentSystem` | Renders 2D sprites |
| `GSplatComponent` | `GSplatComponentSystem` | Renders gaussian splat point clouds |

### UI Components

| Component | System | Purpose |
|-----------|--------|---------|
| `ScreenComponent` | `ScreenComponentSystem` | UI container and screen space management |
| `ElementComponent` | `ElementComponentSystem` | UI elements (text, images, groups) |
| `ButtonComponent` | `ButtonComponentSystem` | Interactive button elements |
| `ScrollViewComponent` | `ScrollViewComponentSystem` | Scrollable content areas |
| `ScrollbarComponent` | `ScrollbarComponentSystem` | Scrollbar controls |
| `LayoutGroupComponent` | `LayoutGroupComponentSystem` | Automatic layout arrangement |
| `LayoutChildComponent` | `LayoutChildComponentSystem` | Child layout properties |

### Physics Components

| Component | System | Purpose |
|-----------|--------|---------|
| `RigidBodyComponent` | `RigidBodyComponentSystem` | Physics body simulation |
| `CollisionComponent` | `CollisionComponentSystem` | Physics collision shapes |
| `JointComponent` | `JointComponentSystem` | Physics constraints |

### Animation and Effects

| Component | System | Purpose |
|-----------|--------|---------|
| `AnimationComponent` | `AnimationComponentSystem` | Legacy animation playback |
| `AnimComponent` | `AnimComponentSystem` | Modern animation system |
| `ParticleSystemComponent` | `ParticleSystemComponentSystem` | Particle effects |

### Audio Components

| Component | System | Purpose |
|-----------|--------|---------|
| `SoundComponent` | `SoundComponentSystem` | 3D positional audio |
| `AudioListenerComponent` | `AudioListenerComponentSystem` | Audio receiver |

### Scripting Components

| Component | System | Purpose |
|-----------|--------|---------|
| `ScriptComponent` | `ScriptComponentSystem` | Custom behavior scripts |
| `ZoneComponent` | `ZoneComponentSystem` | Spatial zones |

Sources: [src/framework/application.js:163-187]()

---

## Integration with Application Lifecycle

Component systems integrate with the application's frame loop through event handlers:

```mermaid
graph TB
    App["AppBase.tick()"]
    PreUpdate["fire('preupdate', dt)"]
    Update["fire('update', dt)"]
    PostUpdate["fire('postupdate', dt)"]
    PreRender["fire('prerender')"]
    Render["Renderer.render()"]
    PostRender["fire('postrender')"]
    
    App --> PreUpdate
    PreUpdate --> Update
    Update --> PostUpdate
    PostUpdate --> PreRender
    PreRender --> Render
    Render --> PostRender
    
    Update -.triggers.-> ScriptUpdate["ScriptComponent.update"]
    Update -.triggers.-> PhysicsUpdate["Physics simulation"]
    PreRender -.triggers.-> CameraPreRender["CameraComponent.onAppPrerender"]
```

**Diagram: Component System Frame Integration**

### System Event Handlers

Component systems listen to application events to perform per-frame updates:

| Event | Handler | Example Systems |
|-------|---------|-----------------|
| `preupdate` | System-specific | Physics systems |
| `update` | `update(dt)` | Script system |
| `postupdate` | System-specific | Physics sync |
| `prerender` | `onAppPrerender()` | Camera system |

Sources: [src/framework/components/camera/system.js:156-160]()

---

## ModelComponent Example

The `ModelComponent` demonstrates key patterns used across all component systems:

### Component Properties

```mermaid
graph TB
    ModelComp["ModelComponent"]
    
    ModelComp --> Type["type<br/>'asset'|'box'|'sphere'|etc."]
    ModelComp --> Asset["asset: Asset|number<br/>Model asset reference"]
    ModelComp --> Model["model: Model<br/>Runtime model instance"]
    ModelComp --> Layers["layers: number[]<br/>Render layer IDs"]
    ModelComp --> Material["material: Material<br/>Override material"]
    ModelComp --> Shadows["castShadows: boolean<br/>receiveShadows: boolean"]
    ModelComp --> Mapping["mapping: Object<br/>Material overrides per mesh"]
```

**Diagram: ModelComponent Property Structure**

### Asset-Based vs Primitive Models

The `ModelComponent` supports two modes:

**Asset Mode (`type = 'asset'`)**
- Loads model from an `Asset`
- Supports material mapping per mesh instance
- Handles asset loading/unloading lifecycle

**Primitive Mode (`type = 'box'|'sphere'|'cone'|etc.`)**
- Creates procedural geometry
- Uses single material for all geometry
- No asset dependencies

Sources: [src/framework/components/model/component.js:285-314]()

### Layer Management

`ModelComponent` integrates with the scene's layer composition:

```mermaid
sequenceDiagram
    participant Comp as "ModelComponent"
    participant Scene as "Scene"
    participant Layers as "LayerComposition"
    participant Layer as "Layer"
    
    Comp->>Comp: layers = [LAYERID_WORLD]
    
    Note over Comp,Layer: Entity enabled
    
    Comp->>Scene: scene.layers
    Scene-->>Comp: LayerComposition
    Comp->>Layers: getLayerById(id)
    Layers-->>Comp: Layer
    Comp->>Layer: addMeshInstances(meshInstances)
    
    Note over Comp,Layer: Model is rendered
    
    Note over Comp,Layer: Entity disabled
    
    Comp->>Layer: removeMeshInstances(meshInstances)
```

**Diagram: Model Component Layer Integration**

Sources: [src/framework/components/model/component.js:602-629](), [src/framework/components/model/component.js:810-827]()

---

## CameraComponent Example

The `CameraComponent` demonstrates system integration with rendering:

### Camera Properties

The `CameraComponent` wraps a `Camera` instance and exposes rendering parameters:

| Property Group | Properties |
|----------------|-----------|
| **Projection** | `fov`, `aspectRatio`, `aspectRatioMode`, `nearClip`, `farClip`, `orthoHeight`, `projection` |
| **Viewport** | `rect`, `scissorRect`, `renderTarget` |
| **Clearing** | `clearColor`, `clearColorBuffer`, `clearDepthBuffer`, `clearStencilBuffer` |
| **Post-Processing** | `toneMapping`, `gammaCorrection`, `disablePostEffectsLayer` |
| **Advanced** | `aperture`, `shutter`, `sensitivity`, `cullFaces`, `flipFaces` |

Sources: [src/framework/components/camera/component.js:145-555]()

### Camera System Management

The `CameraComponentSystem` maintains an active camera list:

```mermaid
graph LR
    System["CameraComponentSystem<br/>cameras: CameraComponent[]"]
    
    System --> Cam1["Camera 1<br/>priority: 0"]
    System --> Cam2["Camera 2<br/>priority: 1"]
    System --> Cam3["Camera 3<br/>priority: 2"]
    
    Render["Renderer"]
    
    Cam1 -.renders first.-> Render
    Cam2 -.renders second.-> Render
    Cam3 -.renders third.-> Render
```

**Diagram: Camera System Priority Ordering**

Cameras render in priority order (lower values render first). The system maintains sorted order when cameras are added, removed, or their priority changes.

Sources: [src/framework/components/camera/system.js:162-173]()

---

## LightComponent Example

The `LightComponent` demonstrates data-driven component design:

### Light Types and Properties

```mermaid
graph TB
    LightComp["LightComponent"]
    
    LightComp --> Type["type: 'directional'|'omni'|'spot'"]
    
    Type --> DirProps["Directional Properties<br/>cascades, cascadeBlend,<br/>cascadeDistribution"]
    Type --> OmniProps["Omni Properties<br/>range, falloffMode"]
    Type --> SpotProps["Spot Properties<br/>range, innerConeAngle,<br/>outerConeAngle"]
    
    LightComp --> Common["Common Properties"]
    Common --> Color["color, intensity, luminance"]
    Common --> Shadows["castShadows, shadowResolution,<br/>shadowBias, shadowIntensity"]
    Common --> Cookie["cookie, cookieChannel,<br/>cookieFalloff"]
```

**Diagram: Light Component Property Organization**

### Shadow Configuration

Shadow properties vary by light type:

| Property | Directional | Omni | Spot |
|----------|------------|------|------|
| `castShadows` | ✓ | ✓ | ✓ |
| `shadowResolution` | ✓ | ✓ | ✓ |
| `shadowBias` | ✓ | ✓ | ✓ |
| `numCascades` | ✓ | ✗ | ✗ |
| `cascadeBlend` | ✓ | ✗ | ✗ |
| `shadowDistance` | ✓ | ✗ | ✗ |

Sources: [src/framework/components/light/component.js:139-491]()

### Light System Integration

The `LightComponentSystem` manages light lifecycle:

```mermaid
sequenceDiagram
    participant System as "LightComponentSystem"
    participant Comp as "LightComponent"
    participant Light as "Light"
    participant Scene as "Scene"
    participant Layers as "Layers"
    
    System->>Light: new Light(device, clusteredEnabled)
    System->>Light: light._node = entity
    System->>Comp: component.data.light = light
    
    Comp->>Comp: enabled = true
    Comp->>Light: light.enabled = true
    Comp->>Scene: scene.updateShaders = true
    
    Comp->>Layers: Add to layers
    
    Note over System,Layers: Light affects rendering
```

**Diagram: Light Component Initialization**

Sources: [src/framework/components/light/system.js:36-76]()

---

## System Property Setters

Component properties use a common setter pattern that combines validation, change detection, and system notification:

```javascript
// Pattern used in components
set property(value) {
    this._setValue('property', value, function (newValue, oldValue) {
        // Apply to underlying engine object
        this.light.property = newValue;
        
        // Trigger system updates if needed
        this.refreshProperties();
    });
}
```

This pattern:
1. Validates the value
2. Stores it in component data
3. Calls an optional change handler
4. Triggers system-level updates

The change handler can:
- Update the underlying engine object (`Light`, `Camera`, `Model`)
- Mark shaders for recompilation
- Update layer composition
- Invalidate cached data

Sources: [src/framework/components/light/component.js:150-154](), [src/framework/components/light/component.js:285-289]()

---

## Summary

The Component System architecture provides:

1. **Modularity**: Each system manages one aspect of entity behavior
2. **Extensibility**: New component types can be added by extending base classes
3. **Data Separation**: Component data is separate from runtime instances
4. **Lifecycle Management**: Systems handle component creation, initialization, and cleanup
5. **Frame Integration**: Systems participate in the application update/render loop
6. **Layer Integration**: Rendering components integrate with the scene's layer composition

The system supports 23+ component types organized into categories: rendering, UI, physics, animation, audio, and scripting. Each system follows consistent patterns for registration, data management, and lifecycle events.

Sources: [src/framework/application.js:74-219](), [src/framework/components/model/system.js:1-157](), [src/framework/components/camera/system.js:1-185](), [src/framework/components/light/system.js:1-112]()

---

# Page: Model and Render Components

# Model and Render Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/framework/components/render/component.js
- src/framework/components/render/data.js
- src/framework/components/render/system.js
- src/scene/camera.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



## Overview

The Model and Render Components enable entities to render 3D meshes in the scene. Both components provide similar functionality but differ in their internal architecture and use cases:

- **ModelComponent**: Manages a `Model` object containing mesh instances, materials, and scene graph hierarchy. Primarily used for rendering complete models loaded from assets.
- **RenderComponent**: Directly manages an array of `MeshInstance` objects with more granular control over materials and skinning. Provides lower-level mesh instance management.

Both components support rendering primitive shapes (box, sphere, cone, etc.) and loading mesh data from assets. They integrate with the scene's layer composition system for render order control and support features like shadow casting, lightmapping, and batching.

For UI rendering, see [Screen and Element Components](#5.1). For particle effects, see [Particle System](#6).

## Core Architecture

### Entity-Component Relationship

Both ModelComponent and RenderComponent follow the Entity-Component-System pattern where a `ComponentSystem` manages components attached to entities.

```mermaid
graph TB
    subgraph "Application"
        App["Application"]
        ModelSys["ModelComponentSystem"]
        RenderSys["RenderComponentSystem"]
    end
    
    subgraph "Entity Hierarchy"
        Entity["Entity<br/>(GraphNode)"]
        ModelComp["ModelComponent"]
        RenderComp["RenderComponent"]
    end
    
    subgraph "Renderable Data"
        Model["Model<br/>graph, meshInstances[]"]
        MeshInst["MeshInstance[]<br/>mesh, material, node"]
        Mesh["Mesh<br/>vertexBuffer, indexBuffer"]
        Material["Material<br/>shader properties"]
    end
    
    subgraph "Scene Rendering"
        Layers["LayerComposition"]
        Layer["Layer"]
    end
    
    App -->|registers| ModelSys
    App -->|registers| RenderSys
    
    Entity -->|addComponent| ModelComp
    Entity -->|addComponent| RenderComp
    
    ModelComp -->|managed by| ModelSys
    RenderComp -->|managed by| RenderSys
    
    ModelComp -->|owns| Model
    Model -->|contains| MeshInst
    RenderComp -->|owns| MeshInst
    
    MeshInst -->|references| Mesh
    MeshInst -->|references| Material
    
    ModelComp -->|adds to| Layers
    RenderComp -->|adds to| Layers
    Layers -->|contains| Layer
    Layer -->|renders| MeshInst
```

**Diagram: Component Architecture**

The world transform matrix of the entity positions, rotates, and scales all mesh instances managed by either component.

Sources: [src/framework/components/model/component.js:1-1158](), [src/framework/components/render/component.js:1-1217](), [src/scene/model.js:1-290]()

### Component Systems Registration

```mermaid
graph LR
    App["Application"]
    
    App -->|line 169| ModelSys["ModelComponentSystem"]
    App -->|line 170| RenderSys["RenderComponentSystem"]
    
    ModelSys -->|creates| ModelComp["ModelComponent"]
    RenderSys -->|creates| RenderComp["RenderComponent"]
    
    ModelSys -->|default material| DefMat["defaultMaterial"]
    RenderSys -->|default material| DefMat
```

**Diagram: System Registration in Application**

Sources: [src/framework/application.js:162-188](), [src/framework/components/model/system.js:23-157](), [src/framework/components/render/system.js:42-126]()

## ModelComponent

The `ModelComponent` manages a `Model` instance containing mesh instances and a scene graph hierarchy. It is the primary component for rendering models loaded from assets.

### Type Modes

The `type` property determines the source of geometry:

| Type | Description |
|------|-------------|
| `asset` | Renders geometry from an asset containing a Model |
| `box` | Unit cube centered at origin |
| `capsule` | Cylinder with hemispherical caps, height=2, radius=0.5 |
| `cone` | Cone with base at Y=-0.5, tip at Y=+0.5, radius=0.5 |
| `cylinder` | Cylinder with height=1, radius=0.5 |
| `plane` | Flat 1x1 plane in XZ at Y=0 |
| `sphere` | Sphere with radius=0.5 |
| `torus` | Doughnut with tube radius=0.2, ring radius=0.3 |

Sources: [src/framework/components/model/component.js:253-314]()

### Asset-Based Rendering

```mermaid
graph TB
    ModelComp["ModelComponent<br/>type='asset'"]
    AssetRef["_asset<br/>(asset id)"]
    AssetReg["AssetRegistry"]
    ModelAsset["Asset<br/>type='model'"]
    Model["Model<br/>resource"]
    MeshInst["meshInstances[]"]
    
    ModelComp -->|references| AssetRef
    AssetRef -->|lookup| AssetReg
    AssetReg -->|contains| ModelAsset
    ModelAsset -->|resource| Model
    Model -->|contains| MeshInst
    
    ModelComp -->|_onModelAssetAdded| Load["Load asset"]
    Load -->|_onModelAssetLoad| Bind["_bindModelAsset"]
    Bind -->|creates clone| CloneModel["cloned Model"]
    CloneModel -->|assigned to| ModelComp
```

**Diagram: Asset Loading Flow**

When `type` is `asset`, the component loads a model from the asset registry. The asset loading process:

1. Component sets `asset` property with asset ID
2. Registers event handlers for asset added/loaded
3. When asset loads, clones the model resource
4. Sets cloned model on component

Sources: [src/framework/components/model/component.js:326-363](), [src/framework/components/model/component.js:1023-1080]()

### Primitive Shape Rendering

For primitive types, the component:

1. Retrieves cached primitive mesh via `getShapePrimitive()`
2. Creates a new `GraphNode` and `Model`
3. Creates a `MeshInstance` with the primitive mesh and component's material
4. Sets the model on the component

Sources: [src/framework/components/model/component.js:285-314]()

### Material Mapping

The `mapping` property provides material overrides for individual mesh instances in asset-based models:

```javascript
{
  "0": materialAssetId,  // Override material for mesh instance 0
  "1": materialAssetId,  // Override material for mesh instance 1
  // ...
}
```

The mapping system:
- Only applies to type `asset`
- Falls back to model asset's embedded material mapping
- Supports both asset IDs and relative paths
- Uses `system.defaultMaterial` when no mapping is specified

Sources: [src/framework/components/model/component.js:753-799](), [src/framework/components/model/component.js:969-995]()

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `type` | string | Geometry source: 'asset' or primitive name |
| `asset` | Asset\|number | Model asset or asset ID |
| `model` | Model | Managed Model instance |
| `material` | Material | Material for primitive shapes |
| `materialAsset` | Asset\|number | Material asset for primitives |
| `mapping` | Object | Material overrides per mesh instance |
| `meshInstances` | MeshInstance[] | Array from underlying model |
| `castShadows` | boolean | Enable shadow casting |
| `receiveShadows` | boolean | Enable shadow receiving |
| `layers` | number[] | Layer IDs for rendering |
| `batchGroupId` | number | Batch group for optimization |

Sources: [src/framework/components/model/component.js:53-1158]()

## RenderComponent

The `RenderComponent` directly manages an array of `MeshInstance` objects, providing lower-level control over mesh rendering without the `Model` abstraction.

### Type Modes

Supports the same primitive types as ModelComponent plus asset-based rendering:

- When `type` is a primitive: creates a single MeshInstance with the primitive mesh
- When `type` is `asset`: loads mesh instances from a render asset

Sources: [src/framework/components/render/component.js:334-410]()

### Asset-Based Rendering

```mermaid
graph TB
    RenderComp["RenderComponent<br/>type='asset'"]
    AssetRef["_assetReference<br/>(AssetReference)"]
    RenderAsset["Asset<br/>type='render'"]
    Container["ContainerResource<br/>renders[]"]
    RenderData["RenderData<br/>meshes[]"]
    
    RenderComp -->|owns| AssetRef
    AssetRef -->|references| RenderAsset
    RenderAsset -->|resource| Container
    Container -->|contains| RenderData
    RenderData -->|_onRenderAssetLoad| CreateMI["Create MeshInstances"]
    CreateMI -->|_onSetMeshes| MeshInst["meshInstances[]"]
    MeshInst -->|assigned to| RenderComp
    
    MatAssets["materialAssets[]<br/>(AssetReference[])"]
    Materials["Material[]"]
    
    RenderComp -->|owns| MatAssets
    MatAssets -->|load| Materials
    Materials -->|apply to| MeshInst
```

**Diagram: Render Asset Loading Flow**

The render asset system uses `AssetReference` objects for automatic asset management. Material assets are loaded independently and applied to mesh instances.

Sources: [src/framework/components/render/component.js:178-204](), [src/framework/components/render/component.js:775-876]()

### MeshInstance Management

The component directly manages the `meshInstances` array:

```mermaid
graph LR
    RenderComp["RenderComponent"]
    
    RenderComp -->|"_meshInstances[]"| MI0["MeshInstance[0]<br/>mesh, material, node"]
    RenderComp -->|"_meshInstances[]"| MI1["MeshInstance[1]<br/>mesh, material, node"]
    RenderComp -->|"_meshInstances[]"| MI2["MeshInstance[2]<br/>mesh, material, node"]
    
    RenderComp -->|"materialAssets[0]"| Mat0["Material Asset 0"]
    RenderComp -->|"materialAssets[1]"| Mat1["Material Asset 1"]
    
    Mat0 -.applies to.-> MI0
    Mat1 -.applies to.-> MI1
```

**Diagram: MeshInstance and Material Management**

Each mesh instance can have its own material asset. The `_onSetMeshes()` method creates mesh instances from mesh data and assigns them to the component.

Sources: [src/framework/components/render/component.js:251-292](), [src/framework/components/render/component.js:877-1054]()

### Skinning Support

RenderComponent supports skeletal animation via the `rootBone` property:

- `rootBone`: Entity reference to the skeleton root
- When set, creates `SkinInstance` objects for skinned meshes
- Uses `SkinInstanceCache` for efficient skin instance reuse
- Automatically updates bone matrices during rendering

```mermaid
graph TB
    RenderComp["RenderComponent"]
    RootBone["rootBone<br/>(Entity)"]
    MeshInst["MeshInstance<br/>(skinned)"]
    SkinInst["SkinInstance"]
    SkinCache["SkinInstanceCache"]
    Bones["Bone Entities"]
    
    RenderComp -->|references| RootBone
    RenderComp -->|owns| MeshInst
    MeshInst -->|"skinInstance"| SkinInst
    SkinInst -.cached in.-> SkinCache
    RootBone -->|hierarchy| Bones
    SkinInst -->|"bones[]"| Bones
```

**Diagram: Skinning Architecture**

Sources: [src/framework/components/render/component.js:293-333](), [src/framework/components/render/component.js:1071-1132]()

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `type` | string | Geometry source: 'asset' or primitive name |
| `asset` | Asset\|number | Render asset or asset ID |
| `meshInstances` | MeshInstance[] | Directly managed mesh instances |
| `material` | Material | Material for single mesh instance |
| `materialAssets` | (Asset\|number)[] | Material assets per mesh instance |
| `rootBone` | Entity | Root bone for skinned meshes |
| `renderStyle` | number | SOLID, WIREFRAME, or POINTS |
| `castShadows` | boolean | Enable shadow casting |
| `receiveShadows` | boolean | Enable shadow receiving |
| `layers` | number[] | Layer IDs for rendering |
| `batchGroupId` | number | Batch group for optimization |

Sources: [src/framework/components/render/component.js:60-1217]()

## Common Features

Both components share these features:

### Layer Management

Both components add their mesh instances to scene layers for rendering:

```mermaid
graph LR
    Component["ModelComponent<br/>or<br/>RenderComponent"]
    LayerIds["layers[]<br/>(layer IDs)"]
    Scene["app.scene"]
    LayerComp["LayerComposition"]
    Layer0["Layer (World)"]
    Layer1["Layer (Transparent)"]
    MeshInst["meshInstances[]"]
    
    Component -->|property| LayerIds
    Component -->|"addModelToLayers()"| LayerComp
    Scene -->|contains| LayerComp
    LayerComp -->|"getLayerById()"| Layer0
    LayerComp -->|"getLayerById()"| Layer1
    Layer0 -->|"addMeshInstances()"| MeshInst
    Layer1 -->|"addMeshInstances()"| MeshInst
    Component -->|owns| MeshInst
```

**Diagram: Layer Integration**

Methods:
- `addModelToLayers()`: Adds mesh instances to specified layers
- `removeModelFromLayers()`: Removes mesh instances from layers
- Automatically handles layer changes and entity hierarchy events

Sources: [src/framework/components/model/component.js:810-882](), [src/framework/components/render/component.js:552-637]()

### Shadow Properties

| Property | Description |
|----------|-------------|
| `castShadows` | If true, mesh instances cast shadows for lights with shadow casting enabled |
| `receiveShadows` | If true, shadows are cast on mesh instances |
| `castShadowsLightmap` | If true, mesh instances cast shadows during lightmap baking |

Shadow properties are applied to all mesh instances managed by the component.

Sources: [src/framework/components/model/component.js:486-576](), [src/framework/components/render/component.js:412-512]()

### Lightmapping

Both components support runtime lightmapping:

- `lightmapped`: If true, mesh instances receive baked lightmaps via `lightmapper.bake()`
- `lightmapSizeMultiplier`: Multiplier for lightmap resolution
- Mesh instances are marked with `setLightmapped()` method

Sources: [src/framework/components/model/component.js:457-484](), [src/framework/components/render/component.js:386-410]()

### Batching

The `batchGroupId` property enables static or dynamic batching for draw call reduction:

```mermaid
graph TB
    Component["Component<br/>batchGroupId=1"]
    Batcher["app.batcher<br/>(BatchManager)"]
    BatchGroup["BatchGroup<br/>MODEL type"]
    
    Component -->|"batchGroupId >= 0"| Insert["Insert into batch"]
    Insert -->|"insert()"| Batcher
    Batcher -->|manages| BatchGroup
    BatchGroup -->|combines| MeshInst["MeshInstances<br/>same material"]
```

**Diagram: Batching Integration**

Setting `batchGroupId` to a value >= 0 adds the entity to the batch group. Setting to -1 removes it from batching.

Sources: [src/framework/components/model/component.js:640-672](), [src/framework/components/render/component.js:639-673]()

### Custom AABB

The `customAabb` property allows manual specification of bounding boxes:

- Useful for skinned meshes to avoid per-frame bone-based AABB calculation
- Set as a `BoundingBox` in object space
- Applied to all mesh instances via `setCustomAabb()`

Sources: [src/framework/components/model/component.js:222-252](), [src/framework/components/render/component.js:166-194]()

## ModelComponent vs RenderComponent

### Comparison Table

| Feature | ModelComponent | RenderComponent |
|---------|---------------|-----------------|
| **Internal Structure** | Wraps a `Model` object | Directly manages `MeshInstance[]` |
| **Primary Use Case** | Complete models from assets | Flexible mesh instance management |
| **Asset Type** | Model asset (`type: 'model'`) | Render asset (`type: 'render'`) |
| **Material Assignment** | Single material for primitives, mapping for assets | Material per mesh instance via `materialAssets[]` |
| **Scene Graph** | Model contains internal graph node hierarchy | Mesh instances reference entity node |
| **Skinning** | Via Model's skin instances | Via `rootBone` property and SkinInstanceCache |
| **Cloning** | Clones entire Model structure | Clones individual mesh instances |
| **Material Overrides** | `mapping` object for asset models | `materialAssets` array |

### When to Use Each

**ModelComponent**:
- Loading complete models from glTF/GLB files
- Models with embedded scene graph hierarchy
- Simple primitive shapes with single materials
- Legacy compatibility

**RenderComponent**:
- Custom mesh instance arrays
- Per-mesh material control
- Skeletal animation with `rootBone`
- Programmatic mesh instance management
- More control over individual meshes

Sources: [src/framework/components/model/component.js:1-1158](), [src/framework/components/render/component.js:1-1217]()

## Integration with Rendering Pipeline

### Rendering Flow

```mermaid
graph TB
    Entity["Entity<br/>(world transform)"]
    Component["ModelComponent<br/>or RenderComponent"]
    MeshInst["MeshInstance<br/>world AABB, visible"]
    Layer["Layer<br/>opaque/transparent"]
    Camera["CameraComponent"]
    Frustum["Frustum Culling"]
    Visible["Visible MeshInstances"]
    Renderer["ForwardRenderer"]
    DrawCall["Draw Call"]
    
    Entity -->|transform| Component
    Component -->|manages| MeshInst
    MeshInst -->|added to| Layer
    Camera -->|renders| Layer
    Camera -->|frustum| Frustum
    Frustum -->|culls| MeshInst
    Frustum -->|produces| Visible
    Layer -->|collects| Visible
    Renderer -->|processes| Visible
    Renderer -->|submits| DrawCall
```

**Diagram: Rendering Pipeline Integration**

The rendering flow:

1. Entity's world transform updates mesh instance positions
2. Mesh instances are added to scene layers based on `layers` property
3. Camera frustum culls mesh instances per layer
4. Visible mesh instances are collected and sorted
5. ForwardRenderer submits draw calls to graphics device

Sources: [src/framework/components/model/component.js:810-839](), [src/framework/components/render/component.js:552-619]()

### Component System Lifecycle

```mermaid
graph LR
    Init["initializeComponentData"]
    Enable["onEnable"]
    Update["Entity Transform Update"]
    Render["Rendering"]
    Disable["onDisable"]
    Remove["onRemove"]
    
    Init -->|component created| Enable
    Enable -->|"addModelToLayers()"| Update
    Update -->|per frame| Render
    Render -->|enabled=false| Disable
    Disable -->|"removeModelFromLayers()"| Remove
    Remove -->|"onRemove()"| Cleanup["Clean up resources"]
```

**Diagram: Component Lifecycle**

Both component systems follow this lifecycle:
- `initializeComponentData()`: Sets properties from data
- `onEnable()`: Adds mesh instances to layers
- `onDisable()`: Removes mesh instances from layers  
- `onRemove()`: Cleans up assets and event handlers

Sources: [src/framework/components/model/system.js:44-147](), [src/framework/components/render/system.js:63-121](), [src/framework/components/model/component.js:997-1022](), [src/framework/components/render/component.js:1183-1217]()

---

# Page: Camera Component

# Camera Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/post-effect-queue.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/scene/camera.js
- src/scene/layer.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



## Purpose and Scope

The CameraComponent enables an Entity to render the scene by defining view and projection parameters, controlling what layers to render, managing post-processing effects, and configuring render targets. A scene requires at least one enabled camera to be rendered. This page covers the component-level API and camera configuration. For information about the rendering pipeline and layer composition, see [Layer Composition and Post Effects](#3.3).

**Sources:** [src/framework/components/camera/component.js:34-65]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Component Layer"
        CameraComp["CameraComponent"]
        PostEffectQ["PostEffectQueue"]
        CameraData["CameraComponentData"]
    end
    
    subgraph "Scene Layer"
        Camera["Camera"]
        Frustum["Frustum"]
        ShaderParams["CameraShaderParams"]
    end
    
    subgraph "System Management"
        CameraSys["CameraComponentSystem"]
        CamerasArray["cameras[]<br/>sorted by priority"]
    end
    
    subgraph "Rendering"
        RenderPass["RenderPass[]"]
        RenderTarget["RenderTarget"]
        LayerComp["LayerComposition"]
    end
    
    CameraComp --> Camera
    CameraComp --> PostEffectQ
    CameraComp --> CameraData
    
    Camera --> Frustum
    Camera --> ShaderParams
    Camera --> RenderPass
    Camera --> RenderTarget
    
    CameraSys --> CamerasArray
    CamerasArray --> CameraComp
    
    Camera --> LayerComp
    
    style CameraComp fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Camera fill:#fff5e1,stroke:#333,stroke-width:2px
    style CameraSys fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Architecture: CameraComponent wraps a Camera instance**

The CameraComponent follows the standard component pattern, wrapping an underlying `Camera` class that contains the actual rendering logic. The component manages lifecycle and entity integration, while `Camera` handles matrices, frustum culling, and rendering parameters. The `CameraComponentSystem` maintains all active cameras in a priority-sorted array.

**Sources:** [src/framework/components/camera/component.js:66-142](), [src/scene/camera.js:29-33](), [src/framework/components/camera/system.js:21-47]()

---

## Component Structure

```mermaid
graph TB
    Entity["Entity"]
    CameraComp["CameraComponent"]
    Camera["Camera<br/>(scene/camera.js)"]
    Node["GraphNode<br/>(entity)"]
    
    subgraph "Rendering Configuration"
        Projection["projection<br/>aspectRatio<br/>fov<br/>nearClip<br/>farClip"]
        Viewport["rect: Vec4<br/>scissorRect: Vec4<br/>renderTarget"]
        Clear["clearColor: Color<br/>clearColorBuffer<br/>clearDepthBuffer<br/>clearStencilBuffer"]
    end
    
    subgraph "Advanced Features"
        Layers["layers: number[]"]
        Priority["priority: number"]
        PostFX["_postEffects:<br/>PostEffectQueue"]
        ShaderPass["shaderPassInfo"]
    end
    
    Entity --> CameraComp
    CameraComp --> Camera
    Camera --> Node
    
    CameraComp --> Projection
    CameraComp --> Viewport
    CameraComp --> Clear
    CameraComp --> Layers
    CameraComp --> Priority
    CameraComp --> PostFX
    Camera --> ShaderPass
    
    style CameraComp fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Camera fill:#fff5e1,stroke:#333,stroke-width:2px
```

**Component Structure**

The component exposes properties that mostly delegate to the underlying `Camera` instance. Key properties include projection configuration, viewport settings, clear behavior, layer selection, and rendering priority. The component also owns a `PostEffectQueue` for managing post-processing effects.

**Sources:** [src/framework/components/camera/component.js:109-142](), [src/scene/camera.js:74-131]()

---

## Projection Configuration

The camera supports two projection modes controlled by the `projection` property:

| Projection Mode | Constant | Description |
|----------------|----------|-------------|
| Perspective | `PROJECTION_PERSPECTIVE` | Standard 3D perspective projection with field of view |
| Orthographic | `PROJECTION_ORTHOGRAPHIC` | Parallel projection with orthographic height |

### Perspective Projection

```javascript
camera.projection = pc.PROJECTION_PERSPECTIVE;
camera.fov = 45;                    // Field of view in degrees
camera.horizontalFov = false;       // If false, fov is vertical
camera.aspectRatio = 16 / 9;
camera.aspectRatioMode = pc.ASPECT_AUTO; // Auto-calculate from render target
camera.nearClip = 0.1;
camera.farClip = 1000;
```

The `fov` property defines the field of view angle. By default, this is vertical FOV, but can be changed to horizontal by setting `horizontalFov` to true. The `aspectRatioMode` can be:
- `ASPECT_AUTO`: Automatically calculated from the render target dimensions
- `ASPECT_MANUAL`: Uses the manually set `aspectRatio` value

**Sources:** [src/framework/components/camera/component.js:330-398](), [src/scene/camera.js:285-314]()

### Orthographic Projection

```javascript
camera.projection = pc.PROJECTION_ORTHOGRAPHIC;
camera.orthoHeight = 10;  // Half-height of the orthographic view volume
camera.nearClip = 0.1;
camera.farClip = 1000;
```

In orthographic mode, the `orthoHeight` property defines the half-height of the view volume. The width is calculated based on the aspect ratio.

**Sources:** [src/framework/components/camera/component.js:869-896](), [src/scene/camera.js:362-371]()

### Physical Camera Properties

When `Scene.physicalUnits` is enabled, cameras support physical camera properties:

```javascript
camera.aperture = 16.0;      // f-stop, higher = less exposure
camera.shutter = 1.0 / 1000; // Shutter speed in seconds
camera.sensitivity = 1000;    // ISO sensitivity
```

These properties affect exposure calculation using physically-based formulas instead of the simple `Scene.exposure` multiplier.

**Sources:** [src/framework/components/camera/component.js:311-329](), [src/framework/components/camera/component.js:915-957]()

---

## Viewport and Rendering Area

### Viewport Rectangle

The `rect` property defines the viewport as normalized coordinates `[x, y, width, height]` in range [0, 1]:

```javascript
// Full viewport (default)
camera.rect = new pc.Vec4(0, 0, 1, 1);

// Split-screen left half
camera.rect = new pc.Vec4(0, 0, 0.5, 1);

// Bottom-right quarter
camera.rect = new pc.Vec4(0.5, 0, 0.5, 0.5);
```

The viewport determines where the camera renders within the render target. Coordinates are relative to the render target dimensions.

**Sources:** [src/framework/components/camera/component.js:958-983](), [src/scene/camera.js:390-396]()

### Scissor Rectangle

The `scissorRect` property defines an optional scissor rectangle for additional clipping:

```javascript
camera.scissorRect = new pc.Vec4(0.1, 0.1, 0.8, 0.8);
```

Scissor testing restricts rendering to the specified rectangle. By default, the viewport rect is used for clearing. To use the scissor rect for clearing instead:

```javascript
camera._camera._scissorRectClear = true;
```

**Sources:** [src/framework/components/camera/component.js:984-1009](), [src/scene/camera.js:397-406]()

### Render Targets

Cameras render to the screen by default, but can render to a custom `RenderTarget`:

```javascript
const colorBuffer = new pc.Texture(device, {
    width: 512,
    height: 512,
    format: pc.PIXELFORMAT_RGBA8
});

const renderTarget = new pc.RenderTarget({
    colorBuffer: colorBuffer,
    depth: true
});

camera.renderTarget = renderTarget;
```

Render targets enable render-to-texture for effects like mirrors, portals, or minimap displays.

**Sources:** [src/framework/components/camera/component.js:1010-1035](), [src/scene/camera.js:407-417]()

---

## Rendering Behavior

### Clear Flags and Values

Cameras can control which buffers are cleared before rendering:

```javascript
// Clear flags (default: all true)
camera.clearColorBuffer = true;
camera.clearDepthBuffer = true;
camera.clearStencilBuffer = true;

// Clear values
camera.clearColor = new pc.Color(0.1, 0.1, 0.1, 1);
camera.clearDepth = 1.0;
camera.clearStencil = 0;
```

The clear flags allow cameras to composite over previous content by selectively disabling buffer clearing.

**Sources:** [src/framework/components/camera/component.js:436-526](), [src/scene/camera.js:210-256]()

### Culling and Face Rendering

```javascript
// Enable frustum culling (default: true)
camera.frustumCulling = true;

// Enable face culling based on Material.cull (default: true)
camera.cullFaces = true;

// Flip triangle winding (rare, for special effects)
camera.flipFaces = false;
```

The `frustumCulling` property controls whether objects outside the camera frustum are skipped. The `cullFaces` property controls whether the camera respects material culling settings.

**Sources:** [src/framework/components/camera/component.js:527-563](), [src/scene/camera.js:258-283](), [src/scene/camera.js:296-302]()

---

## Layer Rendering

Cameras select which layers to render using the `layers` property:

```javascript
// Default layers
camera.layers = [
    pc.LAYERID_WORLD,
    pc.LAYERID_DEPTH,
    pc.LAYERID_SKYBOX,
    pc.LAYERID_UI,
    pc.LAYERID_IMMEDIATE
];

// Render only specific layers
camera.layers = [pc.LAYERID_WORLD, pc.LAYERID_UI];
```

The layers array determines which `Layer` objects the camera will render, in the order defined by the `LayerComposition`. Cameras maintain an internal `Set` for efficient layer membership testing.

**Sources:** [src/framework/components/camera/component.js:733-770](), [src/scene/camera.js:315-323]()

---

## Priority and Multi-Camera Rendering

```mermaid
graph LR
    App["app.scene"]
    LayerComp["LayerComposition"]
    
    subgraph "CameraComponentSystem"
        Cameras["cameras[]<br/>sorted by priority"]
        Cam1["Camera priority=0"]
        Cam2["Camera priority=10"]
        Cam3["Camera priority=20"]
    end
    
    subgraph "Rendering Order"
        Render1["1. Render Cam1"]
        Render2["2. Render Cam2"]
        Render3["3. Render Cam3"]
    end
    
    App --> LayerComp
    LayerComp --> Cameras
    Cameras --> Cam1
    Cameras --> Cam2
    Cameras --> Cam3
    
    Cam1 --> Render1
    Cam2 --> Render2
    Cam3 --> Render3
    
    style Cameras fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Camera Priority System**

The `priority` property determines the rendering order when multiple cameras are enabled:

```javascript
mainCamera.priority = 0;    // Renders first
uiCamera.priority = 10;     // Renders second
minimapCamera.priority = 5; // Renders between main and UI
```

The `CameraComponentSystem` maintains a priority-sorted array of all active cameras. Lower priority values render first. This allows layered rendering effects and compositing.

**Sources:** [src/framework/components/camera/component.js:654-667](), [src/framework/components/camera/system.js:162-173]()

---

## Post-Processing

```mermaid
graph TB
    CameraComp["CameraComponent"]
    PostEffectQ["PostEffectQueue"]
    
    subgraph "Post Effect Chain"
        Entry1["PostEffectEntry 1<br/>inputTarget<br/>outputTarget"]
        Entry2["PostEffectEntry 2<br/>inputTarget<br/>outputTarget"]
        Entry3["PostEffectEntry 3<br/>inputTarget<br/>outputTarget"]
    end
    
    subgraph "Render Targets"
        RT1["RenderTarget 1<br/>(with depth)"]
        RT2["RenderTarget 2"]
        RT3["RenderTarget 3"]
        Dest["Destination<br/>(screen or RT)"]
    end
    
    CameraComp --> PostEffectQ
    PostEffectQ --> Entry1
    PostEffectQ --> Entry2
    PostEffectQ --> Entry3
    
    Entry1 --> RT1
    Entry2 --> RT2
    Entry3 --> RT3
    Entry3 --> Dest
    
    style PostEffectQ fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Post-Processing Architecture**

The camera manages post-processing through a `PostEffectQueue` that chains effects together:

```javascript
// Add post effects to camera
const bloom = new pc.BloomEffect(graphicsDevice);
camera.postEffects.addEffect(bloom);

const vignette = new pc.VignetteEffect(graphicsDevice);
camera.postEffects.addEffect(vignette);

// Configure when post-processing stops
camera.disablePostEffectsLayer = pc.LAYERID_UI;
```

Each post effect is wrapped in a `PostEffectEntry` that manages input and output render targets. The queue automatically creates offscreen render targets and chains them together. The first effect renders to a target with a depth buffer, while subsequent effects render to color-only targets.

The `disablePostEffectsLayer` property specifies a layer ID where post-processing stops, allowing UI layers to be rendered without effects.

**Sources:** [src/framework/components/camera/component.js:544-577](), [src/framework/components/camera/post-effect-queue.js:22-68](), [src/framework/components/camera/post-effect-queue.js:147-177]()

---

## Advanced Features

### Custom Projection and Transform Matrices

Cameras support custom callbacks for calculating projection and transformation matrices:

```javascript
// Custom projection (e.g., oblique projection for portals)
camera.calculateProjection = function(matrix, view) {
    // matrix: output Mat4
    // view: VIEW_CENTER, VIEW_LEFT, or VIEW_RIGHT (for stereo)
    
    // Calculate custom projection
    matrix.setPerspective(this.fov, this.aspectRatio, 
                         this.nearClip, this.farClip);
    
    // Apply custom transform (e.g., oblique near plane)
    const clipPlane = new pc.Vec4(0, 1, 0, -2);
    matrix.data[2] = clipPlane.x;
    matrix.data[6] = clipPlane.y;
    matrix.data[10] = clipPlane.z;
    matrix.data[14] = clipPlane.w;
};

// Custom transform (e.g., for reflections)
camera.calculateTransform = function(matrix, view) {
    // Calculate custom view matrix
    const node = this.entity;
    matrix.setTRS(node.getPosition(), node.getRotation(), pc.Vec3.ONE);
    matrix.invert();
};
```

**Sources:** [src/framework/components/camera/component.js:374-422](), [src/scene/camera.js:193-208]()

### Shader Pass Configuration

Cameras can use custom shader passes for specialized rendering:

```javascript
// Set a custom shader pass
const shaderPassId = camera.setShaderPass('reflection_pass');

// Materials can detect the pass in their shader compilation callback
material.onUpdateShader = function(options) {
    if (options.pass === shaderPassId) {
        // Simplify shader for reflection rendering
        options.litOptions.normalMapEnabled = false;
        options.litOptions.useSpecular = false;
    }
    return options;
};
```

The shader pass system uses `ShaderPass.allocate()` to create a named pass with an associated define (e.g., `REFLECTION_PASS_PASS`) that's added to shaders during compilation. This allows conditional shader code for different rendering passes.

**Sources:** [src/framework/components/camera/component.js:144-206](), [src/scene/camera.js:35-37]()

### Render Passes

Advanced rendering pipelines can specify custom `RenderPass` arrays:

```javascript
// Custom render passes (internal API)
camera.renderPasses = [customRenderPass1, customRenderPass2];
```

This overrides the default rendering behavior and allows complete control over the rendering pipeline. This is an internal API primarily used by advanced rendering systems.

**Sources:** [src/framework/components/camera/component.js:208-228](), [src/scene/camera.js:64-69]()

### Scene Color and Depth Map Access

Cameras can request that the scene color or depth be rendered to textures for shader access:

```javascript
// Request scene depth texture
camera.requestSceneDepthMap(true);

// Request scene color texture (for refraction effects)
camera.requestSceneColorMap(true);
```

These methods increment internal counters (`_renderSceneDepthMap`, `_renderSceneColorMap`) that trigger creation of intermediate render targets. The depth/color maps are accessible in shaders through the `RenderPassColorGrab` and `RenderPassDepthGrab` passes.

**Sources:** [src/framework/components/camera/component.js:578-619](), [src/scene/camera.js:41-47]()

### XR Support

Cameras integrate with WebXR for VR/AR rendering:

```javascript
// XR properties are managed automatically by XrManager
// The camera adapts its properties when in XR mode
if (camera.xr?.active) {
    // XR projection and view matrices are used
}
```

When XR is active, certain camera properties (fov, aspectRatio, nearClip, farClip) are overridden by XR-specific values stored in `_xrProperties`.

**Sources:** [src/scene/camera.js:122-130](), [src/scene/camera.js:179-312]()

---

## Camera Matrices and Frustum

```mermaid
graph TB
    subgraph "Entity Transform"
        Node["GraphNode<br/>(entity)"]
        WorldTransform["worldTransform"]
    end
    
    subgraph "Camera Matrices"
        ViewMat["_viewMat<br/>(inverse world transform)"]
        ProjMat["_projMat<br/>(projection matrix)"]
        ViewProjMat["_viewProjMat<br/>(combined)"]
    end
    
    subgraph "Culling"
        Frustum["Frustum<br/>(6 planes)"]
    end
    
    subgraph "Shader Data"
        ViewProjPrev["_viewProjPrevious<br/>(for TAA)"]
        ViewProjInv["_viewProjInverse"]
        Jitters["_jitters[4]"]
    end
    
    Node --> WorldTransform
    WorldTransform --> ViewMat
    
    ViewMat --> ViewProjMat
    ProjMat --> ViewProjMat
    
    ViewProjMat --> Frustum
    ViewProjMat --> ViewProjPrev
    ViewProjMat --> ViewProjInv
    
    style Camera fill:#fff5e1,stroke:#333,stroke-width:2px
```

**Matrix Management**

The `Camera` class maintains view and projection matrices that are lazily updated when properties change:

- `_viewMat`: View matrix (inverse of entity world transform)
- `_projMat`: Projection matrix (from fov, aspect ratio, near/far clip)
- `_viewProjMat`: Combined view-projection matrix
- `_viewProjInverse`: Inverse view-projection (for unprojection)
- `_viewProjPrevious`: Previous frame's view-projection (for TAA)

Dirty flags (`_projMatDirty`, `_viewMatDirty`, `_viewProjMatDirty`) track when matrices need recalculation.

The `Frustum` is extracted from the view-projection matrix and used for frustum culling of mesh instances.

**Sources:** [src/scene/camera.js:105-121](), [src/scene/camera.js:144-161]()

---

## Component Lifecycle

```mermaid
sequenceDiagram
    participant Entity
    participant CameraSys as CameraComponentSystem
    participant CameraComp as CameraComponent
    participant Camera
    participant Layers as LayerComposition
    
    Entity->>CameraSys: addComponent('camera', data)
    CameraSys->>CameraComp: new CameraComponent()
    CameraComp->>Camera: new Camera()
    CameraSys->>CameraComp: initializeComponentData()
    
    alt enabled == true
        CameraComp->>CameraSys: addCamera(this)
        CameraSys->>CameraSys: sortPriority(cameras)
        CameraComp->>Layers: addCameras(camera)
    end
    
    Note over CameraComp: Camera renders each frame<br/>based on priority order
    
    Entity->>CameraComp: enabled = false
    CameraComp->>CameraSys: removeCamera(this)
    CameraComp->>Layers: removeCameras(camera)
    
    Entity->>CameraSys: removeComponent('camera')
    CameraSys->>CameraComp: onRemove()
    CameraComp->>Camera: destroy()
```

**Component Lifecycle Flow**

1. **Creation**: `CameraComponent` is instantiated by the system, which creates the underlying `Camera` instance
2. **Initialization**: Properties are copied from data to the component
3. **Enable**: When enabled, the camera is added to the system's sorted array and registered with layers
4. **Rendering**: The `LayerComposition` iterates cameras by priority and renders each camera's layers
5. **Disable**: Camera is removed from the system array and unregistered from layers
6. **Destruction**: Component cleanup destroys render passes and render targets

The system maintains event listeners for `Scene` layer changes to ensure cameras stay synchronized with layer modifications.

**Sources:** [src/framework/components/camera/system.js:49-112](), [src/framework/components/camera/system.js:162-173](), [src/framework/components/camera/component.js:1076-1129]()

---

## Gamma Correction and Tone Mapping

Cameras control output color transformation through shader parameters:

```javascript
// Gamma correction (default: GAMMA_SRGB)
camera.gammaCorrection = pc.GAMMA_SRGB;  // Gamma-encode for sRGB display
camera.gammaCorrection = pc.GAMMA_NONE;   // Linear output (for HDR pipelines)

// Tone mapping (default: TONEMAP_LINEAR)
camera.toneMapping = pc.TONEMAP_LINEAR;
camera.toneMapping = pc.TONEMAP_FILMIC;
camera.toneMapping = pc.TONEMAP_ACES;
camera.toneMapping = pc.TONEMAP_ACES2;
camera.toneMapping = pc.TONEMAP_NEUTRAL;
```

These properties are stored in `CameraShaderParams` and affect how the final color output is processed. Gamma correction should typically be `GAMMA_SRGB` for standard displays. Use `GAMMA_NONE` only for intermediate HDR rendering that will be tone-mapped in a subsequent pass.

**Sources:** [src/framework/components/camera/component.js:234-290](), [src/scene/camera.js:57-61]()

---

## Key Properties Reference

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `projection` | number | `PROJECTION_PERSPECTIVE` | Projection mode |
| `fov` | number | 45 | Field of view (degrees) |
| `orthoHeight` | number | 10 | Orthographic half-height |
| `aspectRatio` | number | 16/9 | Aspect ratio |
| `aspectRatioMode` | number | `ASPECT_AUTO` | Auto or manual aspect ratio |
| `nearClip` | number | 0.1 | Near clipping plane distance |
| `farClip` | number | 1000 | Far clipping plane distance |
| `rect` | Vec4 | (0,0,1,1) | Viewport rectangle |
| `scissorRect` | Vec4 | (0,0,1,1) | Scissor rectangle |
| `clearColor` | Color | (0.75,0.75,0.75,1) | Clear color |
| `clearColorBuffer` | boolean | true | Clear color buffer |
| `clearDepthBuffer` | boolean | true | Clear depth buffer |
| `clearStencilBuffer` | boolean | true | Clear stencil buffer |
| `cullFaces` | boolean | true | Enable face culling |
| `frustumCulling` | boolean | true | Enable frustum culling |
| `layers` | number[] | [WORLD, DEPTH, SKYBOX, UI, IMMEDIATE] | Layers to render |
| `priority` | number | 0 | Rendering order |
| `renderTarget` | RenderTarget | null | Target to render to |

**Sources:** [src/framework/components/camera/component.js:330-1035](), [src/scene/camera.js:74-131]()

---

# Page: Light Component

# Light Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/framework/lightmapper/lightmapper.js
- src/platform/graphics/constants.js
- src/platform/graphics/graphics-device.js
- src/platform/graphics/null/null-graphics-device.js
- src/platform/graphics/render-target.js
- src/platform/graphics/texture-utils.js
- src/platform/graphics/texture.js
- src/platform/graphics/webgl/webgl-gpu-profiler.js
- src/platform/graphics/webgl/webgl-graphics-device.js
- src/platform/graphics/webgl/webgl-texture.js
- src/platform/graphics/webgpu/constants.js
- src/platform/graphics/webgpu/webgpu-gpu-profiler.js
- src/platform/graphics/webgpu/webgpu-graphics-device.js
- src/platform/graphics/webgpu/webgpu-mipmap-renderer.js
- src/platform/graphics/webgpu/webgpu-query-set.js
- src/platform/graphics/webgpu/webgpu-render-pipeline.js
- src/platform/graphics/webgpu/webgpu-render-target.js
- src/platform/graphics/webgpu/webgpu-texture.js
- src/scene/camera.js
- src/scene/composition/layer-composition.js
- src/scene/composition/render-action.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/renderer/forward-renderer.js
- src/scene/renderer/renderer.js
- src/scene/renderer/shadow-renderer.js
- src/scene/scene.js
- src/scene/skin.js

</details>



## Purpose and Scope

The **LightComponent** enables an Entity to illuminate the scene with dynamic lighting. It supports three light types (directional, omni, and spot) with configurable properties including color, intensity, shadow casting, and light cookies. This document covers the component's architecture, properties, shadow configuration, and integration with the rendering pipeline.

For information about camera components that render the lit scene, see [Camera Component](#4.2). For details on model components that receive lighting, see [Model and Render Components](#4.1).

---

## Architecture Overview

The LightComponent follows the Entity-Component-System pattern with a two-layer architecture:

```mermaid
graph TB
    Entity["Entity<br/>(Scene Graph Node)"]
    LightComponent["LightComponent<br/>framework/components/light/component.js"]
    LightComponentSystem["LightComponentSystem<br/>framework/components/light/system.js"]
    Light["Light<br/>scene/light.js<br/>(Core Implementation)"]
    LightComponentData["LightComponentData<br/>data.js<br/>(Property Storage)"]
    
    Entity -->|"has"| LightComponent
    LightComponent -->|"managed by"| LightComponentSystem
    LightComponent -->|"stores"| LightComponentData
    LightComponent -->|"owns"| Light
    
    Light -->|"contains"| ShadowData["Shadow Render Data<br/>LightRenderData[]"]
    Light -->|"manages"| ShadowMap["Shadow Maps<br/>RenderTarget"]
    
    LightComponentSystem -->|"registers with"| Scene["Scene<br/>Lighting System"]
    Scene -->|"uses for rendering"| Light
    
    ForwardRenderer["ForwardRenderer<br/>renderer/forward-renderer.js"]
    ForwardRenderer -->|"dispatches"| Light
    ForwardRenderer -->|"sets uniforms"| Shaders["Shader Uniforms<br/>light0_color, etc."]
```

**Key Classes:**

- **`LightComponent`** [src/framework/components/light/component.js:61-949](): High-level component interface exposing properties to the editor and runtime API
- **`Light`** [src/scene/light.js:136-1301](): Core lighting implementation managing shadow maps, render data, and rendering state
- **`LightComponentSystem`** [src/framework/components/light/system.js:18-176](): Manages component lifecycle and light type changes
- **`LightComponentData`** [src/framework/components/light/data.js:1-95](): Property storage schema

Sources: src/framework/components/light/component.js, src/scene/light.js, src/framework/components/light/system.js

---

## Light Types

The engine supports three fundamental light types, each suited for different lighting scenarios:

```mermaid
graph LR
    subgraph "Light Types"
        Directional["LIGHTTYPE_DIRECTIONAL<br/>type: 'directional'"]
        Omni["LIGHTTYPE_OMNI<br/>type: 'omni' or 'point'"]
        Spot["LIGHTTYPE_SPOT<br/>type: 'spot'"]
    end
    
    Directional -->|"properties"| DirProps["• Global illumination<br/>• Parallel rays<br/>• Position ignored<br/>• Direction: -Y axis<br/>• Cascaded shadows"]
    Omni -->|"properties"| OmniProps["• Point source<br/>• Radial falloff<br/>• Range: attenuationEnd<br/>• 6-face cubemap shadows"]
    Spot -->|"properties"| SpotProps["• Cone-shaped<br/>• Direction: -Y axis<br/>• innerConeAngle<br/>• outerConeAngle<br/>• Range + falloff"]
    
    Directional -.->|"used for"| Sun["Sun, Moon<br/>Distant Sources"]
    Omni -.->|"used for"| Bulb["Light Bulbs<br/>Candles, Fires"]
    Spot -.->|"used for"| Flash["Flashlights<br/>Spotlights"]
```

### Type Configuration

Light type is set via the `type` property [src/framework/components/light/component.js:150-164]():

```javascript
// Valid values: "directional", "omni", "point", "spot"
entity.light.type = 'spot';
```

Type changes trigger system-level reconfiguration [src/framework/components/light/system.js:152-170]() including shadow map reallocation and render state updates.

Sources: src/framework/components/light/component.js:150-164, src/scene/light.js:432-451, src/framework/components/light/system.js:152-170

---

## Core Light Properties

### Color and Intensity

```mermaid
graph TB
    ColorProp["color: Color<br/>(sRGB Color Space)"]
    IntensityProp["intensity: number<br/>(Multiplier, default: 1)"]
    LuminanceProp["luminance: number<br/>(Physical Units, lm/m²)"]
    
    ColorProp --> ColorLinear["_colorLinear<br/>(Internal Linear Color)"]
    IntensityProp --> ColorLinear
    LuminanceProp --> ColorLinear
    
    PhysicalUnits{"scene.physicalUnits"}
    PhysicalUnits -->|"true"| UseLuminance["Use luminance"]
    PhysicalUnits -->|"false"| UseIntensity["Use intensity"]
    
    ColorLinear --> ShaderUniforms["Shader Uniform<br/>light0_color"]
```

The component supports both artistic (intensity) and physically-based (luminance) lighting modes:

- **`color`** [src/framework/components/light/component.js:172-190](): Light color in sRGB space, converted to linear internally
- **`intensity`** [src/framework/components/light/component.js:197-210](): Brightness multiplier, used when `scene.physicalUnits` is false
- **`luminance`** [src/framework/components/light/component.js:217-230](): Physical luminance in lux (lm/m²), used when `scene.physicalUnits` is true

Color conversion to linear space happens in [src/scene/light.js:661-683]().

Sources: src/framework/components/light/component.js:172-230, src/scene/light.js:661-683

### Light Shape

```mermaid
graph LR
    ShapeProperty["shape: number"]
    
    ShapeProperty --> Punctual["LIGHTSHAPE_PUNCTUAL<br/>(Point source, default)"]
    ShapeProperty --> Rect["LIGHTSHAPE_RECT<br/>(Rectangular area)"]
    ShapeProperty --> Disk["LIGHTSHAPE_DISK<br/>(Circular area)"]
    ShapeProperty --> Sphere["LIGHTSHAPE_SPHERE<br/>(Spherical area)"]
    
    Punctual -.-> PunctualUse["Sharp specular<br/>No soft shadows"]
    Rect -.-> AreaUse["Area lighting<br/>Soft shadows<br/>Realistic reflections"]
    Disk -.-> AreaUse
    Sphere -.-> AreaUse
```

Area lights (non-punctual shapes) provide more realistic lighting with soft shadows and accurate specular reflections [src/framework/components/light/component.js:244-257]().

Sources: src/framework/components/light/component.js:244-257, src/scene/light.js:453-470

### Range and Falloff (Omni and Spot Lights)

For local lights (omni and spot), range and falloff control light attenuation:

- **`range`** [src/framework/components/light/component.js:491-504](): Maximum distance the light affects, stored as `attenuationEnd` internally
- **`falloffMode`** [src/framework/components/light/component.js:469-483](): Attenuation curve (linear or inverse-square)

The light's influence is computed in shaders using the attenuation formula based on distance and falloff mode.

Sources: src/framework/components/light/component.js:469-504

### Spot Light Cone Parameters

```mermaid
graph TB
    InnerAngle["innerConeAngle<br/>(Full intensity region)"]
    OuterAngle["outerConeAngle<br/>(Falloff boundary)"]
    
    InnerAngle --> InnerCos["_innerConeAngleCos<br/>(Cosine for shader)"]
    OuterAngle --> OuterCos["_outerConeAngleCos<br/>(Cosine for shader)"]
    
    InnerCos --> ShaderUniform["light0_innerConeAngle"]
    OuterCos --> ShaderUniform2["light0_outerConeAngle"]
    
    Cone["Spot Light Cone<br/>Direction: -Y axis"]
    Cone -.->|"angle < inner"| FullIntensity["Full Intensity"]
    Cone -.->|"inner < angle < outer"| Falloff["Smooth Falloff"]
    Cone -.->|"angle > outer"| NoLight["No Light"]
```

Spot lights use cone angles to define the illumination area [src/framework/components/light/component.js:524-556]():

- **`innerConeAngle`**: Angle in degrees where light has full intensity
- **`outerConeAngle`**: Angle in degrees where light intensity reaches zero

Sources: src/framework/components/light/component.js:524-556, src/scene/light.js:1084-1106

---

## Shadow Configuration

### Shadow Types

The engine supports multiple shadow mapping techniques [src/framework/components/light/component.js:604-627]():

| Shadow Type | Constant | Description |
|------------|----------|-------------|
| PCF 3×3 (32-bit) | `SHADOW_PCF3_32F` | Percentage Closer Filtering, 3×3 samples, high precision |
| PCF 5×5 (32-bit) | `SHADOW_PCF5_32F` | PCF with 5×5 samples, smoother shadows |
| VSM (16-bit) | `SHADOW_VSM_16F` | Variance Shadow Maps, 16-bit float, fast but artifacts |
| VSM (32-bit) | `SHADOW_VSM_32F` | VSM with higher precision |
| PCSS (32-bit) | `SHADOW_PCSS_32F` | Percentage Closer Soft Shadows, realistic soft shadows |

Shadow type configuration:

```javascript
entity.light.castShadows = true;
entity.light.shadowType = pc.SHADOW_PCF3_32F;
entity.light.shadowResolution = 2048;
```

Sources: src/framework/components/light/component.js:604-627, src/scene/light.js:483-544

### Shadow Properties

#### Shadow Map Resolution and Bias

```mermaid
graph TB
    CastShadows["castShadows: boolean<br/>(Enable/disable shadows)"]
    ShadowResolution["shadowResolution: number<br/>(Map size, e.g., 1024, 2048)"]
    ShadowBias["shadowBias: number<br/>(Depth offset, default: -0.0005)"]
    NormalOffsetBias["normalOffsetBias: number<br/>(Normal-based offset)"]
    ShadowIntensity["shadowIntensity: number<br/>(Shadow darkness, 0-1)"]
    
    CastShadows -->|"enables"| ShadowRendering["Shadow Rendering"]
    ShadowResolution --> ShadowMap["Shadow Map<br/>RenderTarget"]
    ShadowBias --> BiasUniform["Shader Bias Values"]
    NormalOffsetBias --> BiasUniform
    ShadowIntensity --> IntensityUniform["light0_shadowIntensity"]
    
    ShadowMap --> ShadowRenderer["ShadowRenderer<br/>shadow-renderer.js"]
```

Key shadow properties [src/framework/components/light/component.js:285-364]():

- **`castShadows`**: Enable shadow casting
- **`shadowResolution`**: Resolution of shadow map (power of 2, typically 512-4096)
- **`shadowBias`**: Depth bias to prevent shadow acne
- **`normalOffsetBias`**: Offset shadows along surface normal
- **`shadowIntensity`**: Controls shadow darkness (0 = no shadows, 1 = full darkness)

Sources: src/framework/components/light/component.js:285-364, src/scene/light.js:361-383

#### Directional Light Cascades

```mermaid
graph TB
    NumCascades["numCascades: 1-4<br/>(Shadow map splits)"]
    CascadeDistribution["cascadeDistribution: 0-1<br/>(Split distribution)"]
    CascadeBlend["cascadeBlend: 0-1<br/>(Blend between cascades)"]
    ShadowDistance["shadowDistance: number<br/>(Max shadow range)"]
    
    NumCascades --> Cascades["cascades: Vec4[]<br/>(Viewport per cascade)"]
    NumCascades --> ShadowMatrixPalette["_shadowMatrixPalette<br/>(16 floats × 4 cascades)"]
    
    CascadeDistribution --> CascadeDistances["_shadowCascadeDistances<br/>(Split distances)"]
    
    Cascades --> AtlasViewports["Shadow Atlas Viewports<br/>[0,0,0.5,0.5], [0,0.5,0.5,0.5], etc."]
```

Directional lights support cascaded shadow maps for better quality at different distances [src/framework/components/light/component.js:707-759]():

- **`numCascades`**: Number of cascade splits (1-4)
- **`cascadeDistribution`**: Controls how cascades are distributed (0 = linear, 1 = logarithmic)
- **`shadowDistance`**: Maximum distance for shadow rendering

Cascade viewport allocation is defined in [src/scene/light.js:50-55]() with predefined layouts for 1-4 cascades.

Sources: src/framework/components/light/component.js:707-759, src/scene/light.js:50-55, src/scene/light.js:372-384

#### Soft Shadow Parameters (PCSS)

For `SHADOW_PCSS_32F` shadow type, additional parameters control soft shadow quality:

- **`penumbraSize`** [src/framework/components/light/component.js:397-409](): Size of the shadow penumbra region
- **`shadowSamples`** [src/scene/light.js:345-350](): Number of samples for shadow filtering (default: 16)
- **`shadowBlockerSamples`** [src/scene/light.js:353-358](): Number of samples for blocker search (default: 16)

Sources: src/framework/components/light/component.js:397-409, src/scene/light.js:345-358

---

## Cookie Textures

Cookie textures project an image through the light, creating patterned lighting effects:

```mermaid
graph TB
    CookieAsset["cookieAsset: Asset<br/>(Texture asset ID)"]
    CookieIntensity["cookieIntensity: number<br/>(Cookie strength)"]
    CookieFalloff["cookieFalloff: boolean<br/>(Apply light falloff)"]
    CookieChannel["cookieChannel: string<br/>('r', 'g', 'b', 'a', 'rgb')"]
    
    CookieAsset --> CookieTexture["_cookie: Texture<br/>(2D for spot, Cubemap for omni)"]
    
    SpotLight["Spot Light"] --> CookieTransform["cookieTransform: Vec4<br/>(2D rotation/scale)"]
    SpotLight --> CookieOffset["cookieOffset: Vec2<br/>(2D position)"]
    
    CookieTexture --> ShaderSampler["light0_cookie sampler"]
    CookieIntensity --> ShaderUniform["light0_cookieIntensity"]
    CookieTransform --> ShaderUniform2["light0_cookieMatrix"]
    CookieOffset --> ShaderUniform3["light0_cookieOffset"]
```

Cookie properties [src/framework/components/light/component.js:817-948]():

- **`cookieAsset`**: Asset containing the cookie texture (2D for spot, cubemap for omni)
- **`cookieIntensity`**: Multiplier for cookie projection
- **`cookieFalloff`**: Whether cookie is affected by light falloff
- **`cookieChannel`**: Which texture channels to use ('r', 'g', 'b', 'a', 'rgb')

Spot lights support 2D cookie transformation [src/framework/components/light/component.js:877-948]():

- **`cookieTransform`**: 2D rotation and scale matrix (Vec4)
- **`cookieOffset`**: 2D offset for cookie positioning (Vec2)

Cookie textures are bound and used in shader during light dispatch [src/scene/renderer/forward-renderer.js:373-377,442-462]().

Sources: src/framework/components/light/component.js:817-948, src/scene/renderer/forward-renderer.js:373-377,442-462

---

## Rendering Integration

### Light Dispatch Pipeline

```mermaid
graph TB
    Scene["Scene.lights[]<br/>(All lights)"]
    
    LayerComposition["LayerComposition<br/>Visible Layers"]
    LayerComposition --> LayerCull["Layer Light Culling<br/>(Per camera)"]
    
    LayerCull --> SortedLights["Sorted Lights Array<br/>[DIRECTIONAL, OMNI, SPOT]"]
    
    SortedLights --> DispatchDir["dispatchDirectLights()<br/>forward-renderer.js:234"]
    SortedLights --> DispatchLocal["dispatchLocalLights()<br/>forward-renderer.js:465"]
    
    DispatchDir --> SetDirUniforms["Set Directional Uniforms<br/>• light0_color<br/>• light0_direction<br/>• light0_shadowMatrix"]
    DispatchLocal --> SetOmniUniforms["Set Omni Uniforms<br/>• light0_position<br/>• light0_radius"]
    DispatchLocal --> SetSpotUniforms["Set Spot Uniforms<br/>• light0_position<br/>• light0_direction<br/>• light0_innerConeAngle<br/>• light0_outerConeAngle"]
    
    SetDirUniforms --> Render["Render Mesh Instances"]
    SetOmniUniforms --> Render
    SetSpotUniforms --> Render
```

The rendering pipeline dispatches lights to shaders in two phases:

1. **Directional Lights** [src/scene/renderer/forward-renderer.js:234-309]()
   - Sets direction, color, and shadow parameters
   - Handles cascade shadow matrices for directional lights
   - Configures shadow bias and search area

2. **Local Lights** (Omni and Spot) [src/scene/renderer/forward-renderer.js:465-487]()
   - Sets position, radius, and attenuation
   - For spot lights: adds cone angle parameters
   - Binds shadow maps and cookie textures

Sources: src/scene/renderer/forward-renderer.js:234-309,465-487

### Shadow Rendering Workflow

```mermaid
sequenceDiagram
    participant FR as ForwardRenderer
    participant SR as ShadowRenderer
    participant Light
    participant LRD as LightRenderData
    participant SC as Shadow Camera
    
    FR->>SR: renderShadows(lights, camera)
    
    loop For each shadow-casting light
        SR->>Light: getRenderData(camera, face)
        Light->>LRD: Allocate/reuse LightRenderData
        LRD-->>Light: renderData
        
        SR->>SC: Setup shadow camera<br/>(position, projection)
        SR->>SR: Cull shadow casters<br/>(layer visibility)
        
        SR->>LRD: Set shadowViewport in atlas
        SR->>SC: Render to shadow map<br/>(depth or VSM)
        
        alt VSM Shadows
            SR->>SR: Blur shadow map<br/>(Gaussian or box blur)
        end
        
        SC->>LRD: Update shadowMatrix
    end
    
    SR-->>FR: Shadow maps ready
    FR->>FR: Dispatch lights with shadows
```

Shadow rendering process [src/scene/renderer/shadow-renderer.js:200-563]():

1. **Shadow Camera Setup**: Each light creates shadow cameras using `ShadowRenderer.createShadowCamera()` [src/scene/renderer/shadow-renderer.js:146-176]()
2. **Render Data Management**: `Light.getRenderData()` [src/scene/light.js:931-1009]() allocates `LightRenderData` structures containing shadow cameras and matrices
3. **Shadow Map Rendering**: `ShadowRenderer` renders shadow casters to shadow maps [src/scene/renderer/shadow-renderer.js:315-563]()
4. **Atlas Allocation**: Shadow maps are allocated in `LightTextureAtlas` to minimize texture switches

Sources: src/scene/renderer/shadow-renderer.js:146-176,200-563, src/scene/light.js:931-1009

### Clustered Lighting

For scenes with many lights, the engine uses clustered lighting to efficiently process lights [src/scene/lighting/world-clusters.js]():

- Divides view frustum into 3D grid of clusters
- Assigns lights to clusters based on bounding volumes
- Shaders access only relevant lights per pixel via cluster lookup
- Configured via `scene.clusteredLightingEnabled` [src/scene/scene.js:428-441]()

Light visibility masks control which objects are affected [src/framework/components/light/component.js:428-462]():

- **`mask`**: Bitmask for layer-based light filtering
- Default values: `MASK_AFFECT_DYNAMIC`, `MASK_AFFECT_LIGHTMAPPED`, `MASK_BAKE`

Sources: src/scene/scene.js:428-441, src/framework/components/light/component.js:428-462

---

## Lifecycle and Management

### Component Initialization

```mermaid
graph TB
    AddComponent["entity.addComponent('light', data)"]
    AddComponent --> System["LightComponentSystem.initializeComponentData()"]
    
    System --> CreateLight["new Light(device, clusteredLighting)"]
    System --> SetProperties["Set properties from data<br/>(type, color, intensity, etc.)"]
    
    SetProperties --> UpdateNode["light._node = entity"]
    
    Enable{"component.enabled &&<br/>entity.enabled"}
    Enable -->|"true"| AddToLayers["Add to scene layers"]
    Enable -->|"false"| Inactive["Inactive"]
    
    AddToLayers --> Rendering["Included in rendering"]
```

Component initialization flow [src/framework/components/light/system.js:36-145]():

1. `LightComponentSystem` creates a `Light` instance
2. Properties are copied from component data to the `Light`
3. Light is linked to the entity's transform node
4. If enabled, light is added to scene layers

Sources: src/framework/components/light/system.js:36-145

### Layer Management

Lights are associated with layers to control which objects they illuminate [src/framework/components/light/component.js:767-816]():

- **`layers`**: Array of layer IDs the light affects
- Default: `[LAYERID_WORLD]`
- Managed via `addModelToLayers()` and `removeModelFromLayers()` methods

Layer composition tracks lights per layer [src/scene/composition/layer-composition.js]() for efficient culling and rendering.

Sources: src/framework/components/light/component.js:767-816

### Lightmapping Integration

Static lights can be baked into lightmaps [src/framework/components/light/component.js:642-664]():

- **`isStatic`**: Mark light as static for lightmapping
- **`bakeDir`**: Whether light contributes directional information to lightmaps
- **`bakeNumSamples`**: Number of samples for baking (quality control)

The lightmapper [src/framework/lightmapper/lightmapper.js]() processes static lights during the bake process.

Sources: src/framework/components/light/component.js:642-664, src/framework/lightmapper/lightmapper.js

---

## Summary

The Light Component provides a comprehensive lighting solution with:

- Three light types (directional, omni, spot) with distinct properties
- Flexible shadow configuration including cascaded shadows and multiple shadow map techniques
- Cookie texture projection for patterned lighting
- Integration with clustered lighting for performance
- Static lightmapping support for pre-computed lighting

The two-layer architecture separates high-level component interface (`LightComponent`) from core rendering implementation (`Light`), enabling efficient rendering while maintaining clean API separation.

Sources: src/framework/components/light/component.js, src/scene/light.js, src/framework/components/light/system.js

---

# Page: Script Component

# Script Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/collision/component.js
- src/framework/components/collision/data.js
- src/framework/components/collision/system.js
- src/framework/components/collision/trigger.js
- src/framework/components/component.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/framework/components/rigid-body/component.js
- src/framework/components/rigid-body/system.js
- src/framework/components/system.js
- src/framework/entity.js
- src/scene/camera.js
- src/scene/graph-node.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



## Purpose and Scope

The ScriptComponent enables entities to execute custom JavaScript behavior through user-defined scripts. It provides a structured lifecycle for script execution, an attribute system for editor integration, and seamless integration with the entity-component system. This document covers the ScriptComponent's architecture, lifecycle management, and how it integrates with the broader engine.

For information about the underlying Entity-Component System architecture, see [Entity-Component System](#2.3). For details on how script assets are loaded and managed, see [Asset Management](#2.4).

## Architecture Overview

The ScriptComponent follows the standard component system pattern established by the engine, consisting of three main parts: the component system, the component itself, and script instances.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application"]
        ScriptSys["ScriptComponentSystem"]
    end
    
    subgraph "Entity Layer"
        Entity["Entity"]
        ScriptComp["ScriptComponent"]
        ScriptInst["ScriptType Instances"]
    end
    
    subgraph "Asset Layer"
        AssetReg["AssetRegistry"]
        ScriptHandler["ScriptHandler"]
        ScriptAsset["Script Assets"]
    end
    
    subgraph "Execution"
        InitLoop["initialize()"]
        UpdateLoop["update(dt)"]
        PostUpdateLoop["postUpdate(dt)"]
    end
    
    App --> ScriptSys
    ScriptSys --> ScriptComp
    Entity --> ScriptComp
    ScriptComp --> ScriptInst
    
    AssetReg --> ScriptHandler
    ScriptHandler --> ScriptAsset
    ScriptAsset --> ScriptInst
    
    ScriptSys --> InitLoop
    ScriptSys --> UpdateLoop
    ScriptSys --> PostUpdateLoop
    
    UpdateLoop --> ScriptInst
    InitLoop --> ScriptInst
    PostUpdateLoop --> ScriptInst
    
    style ScriptComp fill:#fff5e1,stroke:#333,stroke-width:2px
    style ScriptSys fill:#e1f5ff,stroke:#333,stroke-width:2px
```

The ScriptComponent system consists of:
- **ScriptComponentSystem**: Manages all script components and orchestrates the execution of script lifecycle methods
- **ScriptComponent**: Attached to entities, holds references to script instances
- **ScriptType**: User-defined script classes that contain custom behavior
- **ScriptHandler**: Loads and registers script assets

Sources: [src/framework/application.js:29,49,173](), [src/framework/entity.js:26,227]()

## Component Registration

### Component System Registration Flow Diagram

```mermaid
graph LR
    App["Application constructor"]
    AddSystems["addComponentSystems()"]
    Systems["componentSystems array"]
    ScriptSys["ScriptComponentSystem"]
    
    App --> AddSystems
    AddSystems --> Systems
    Systems --> ScriptSys
    
    style ScriptSys fill:#fff5e1,stroke:#333,stroke-width:2px
```

The ScriptComponent is automatically registered when using the full `Application` class. The ScriptComponentSystem is registered at position 10 in the component initialization order, after physics components but before audio and visual components. This ensures scripts can interact with physics during their initialization.

Sources: [src/framework/application.js:162-187]()

## Script Lifecycle

Scripts attached to entities follow a well-defined lifecycle that integrates with the application's main loop.

### Script Lifecycle Sequence Diagram

```mermaid
sequenceDiagram
    participant App as "Application"
    participant System as "ScriptComponentSystem"
    participant Comp as "ScriptComponent"
    participant Script as "Script Instance"
    participant Entity as "Entity"
    
    Note over App,Script: Entity Creation & Component Addition
    Entity->>Comp: addComponent('script')
    System->>Comp: Create component
    
    Note over App,Script: Script Attachment
    Comp->>Script: create(scriptName)
    Script-->>Comp: instance
    
    Note over App,Script: Enabling Flow
    Entity->>Entity: enable()
    Entity->>Comp: onEnable()
    Comp->>Script: initialize()
    Comp->>Script: postInitialize()
    
    Note over App,Script: Main Loop (per frame)
    loop Every Frame
        App->>System: Fire 'update' event
        System->>Comp: update(dt)
        Comp->>Script: update(dt)
        
        App->>System: Fire 'postUpdate' event
        System->>Comp: postUpdate(dt)
        Comp->>Script: postUpdate(dt)
    end
    
    Note over App,Script: Disabling Flow
    Entity->>Entity: disable()
    Entity->>Comp: onDisable()
    
    Note over App,Script: Destruction
    Entity->>Comp: destroy()
    Comp->>Script: destroy()
```

Sources: Based on application lifecycle patterns and component system architecture

### Lifecycle Methods

Scripts support the following lifecycle methods:

| Method | Called When | Typical Use |
|--------|-------------|-------------|
| `initialize()` | Script instance is enabled for the first time | One-time setup, cache references, initialize state |
| `postInitialize()` | After all script instances have initialized | Setup that depends on other scripts being initialized |
| `update(dt)` | Every frame before rendering | Main game logic, input handling, state updates |
| `postUpdate(dt)` | Every frame after update, before rendering | Camera following, final state adjustments |
| `swap(old)` | Script is hot-reloaded | Preserve state from old instance during live reload |

The lifecycle methods are called in a specific order to ensure predictable behavior:

1. All `initialize()` methods across all entities
2. All `postInitialize()` methods across all entities  
3. Each frame: all `update()` methods, then all `postUpdate()` methods

Sources: Based on standard PlayCanvas script lifecycle patterns

## Component Lifecycle Integration

### Component Enable/Disable Integration Diagram

```mermaid
graph TB
    subgraph "Entity State Change"
        EntityEnable["Entity.enabled = true"]
        EntityDisable["Entity.enabled = false"]
    end
    
    subgraph "Component Lifecycle"
        OnEnable["Component.onEnable()"]
        OnDisable["Component.onDisable()"]
    end
    
    subgraph "Script Execution"
        Initialize["Call initialize()<br/>on all scripts"]
        PostInit["Call postInitialize()<br/>on all scripts"]
        StopUpdate["Stop calling<br/>update/postUpdate"]
    end
    
    EntityEnable --> OnEnable
    OnEnable --> Initialize
    Initialize --> PostInit
    
    EntityDisable --> OnDisable
    OnDisable --> StopUpdate
    
    style OnEnable fill:#e1ffe1,stroke:#333,stroke-width:2px
    style OnDisable fill:#ffe1e1,stroke:#333,stroke-width:2px
```

When an entity is enabled or disabled, the change propagates through the hierarchy:

1. The entity's `enabled` property is set
2. The entity fires hierarchy state change events
3. Each component receives `onEnable()` or `onDisable()` callbacks
4. The ScriptComponent starts or stops executing script lifecycle methods

Sources: [src/scene/graph-node.js:373-395](), [src/framework/entity.js:280-295]()

## Script Instances and Ordering

Multiple scripts can be attached to a single entity, and they execute in a defined order.

### Script Execution Order Diagram

```mermaid
graph TB
    Entity["Entity with ScriptComponent"]
    Script1["Script Instance 1"]
    Script2["Script Instance 2"]
    Script3["Script Instance 3"]
    
    Entity --> Script1
    Entity --> Script2
    Entity --> Script3
    
    subgraph "Frame N Execution"
        direction TB
        U1["Script1.update(dt)"]
        U2["Script2.update(dt)"]
        U3["Script3.update(dt)"]
        P1["Script1.postUpdate(dt)"]
        P2["Script2.postUpdate(dt)"]
        P3["Script3.postUpdate(dt)"]
    end
    
    Script1 --> U1
    Script2 --> U2
    Script3 --> U3
    
    U1 --> U2
    U2 --> U3
    U3 --> P1
    P1 --> P2
    P2 --> P3
    
    style Entity fill:#e1f5ff,stroke:#333,stroke-width:2px
```

Scripts execute in the order they were added to the entity. This ordering is preserved during initialization phase, update loops, and post-update loops.

Sources: Based on component system architecture patterns

## Attribute System

The attribute system allows scripts to expose properties to the PlayCanvas Editor, enabling designers to configure behavior without modifying code.

### Attribute System Architecture Diagram

```mermaid
graph LR
    subgraph "Script Class Definition"
        ScriptClass["ScriptType.attributes"]
        AttrDef["Attribute Definition"]
    end
    
    subgraph "Attribute Properties"
        Type["type: 'number', 'string', etc."]
        Default["default: value"]
        Title["title: 'Display Name'"]
        Desc["description: 'Tooltip'"]
    end
    
    subgraph "Runtime Access"
        Instance["Script Instance"]
        AttrValue["this.attributeName"]
    end
    
    ScriptClass --> AttrDef
    AttrDef --> Type
    AttrDef --> Default
    AttrDef --> Title
    AttrDef --> Desc
    
    Instance --> AttrValue
    
    style ScriptClass fill:#fff5e1,stroke:#333,stroke-width:2px
    style Instance fill:#e1f5ff,stroke:#333,stroke-width:2px
```

Sources: Based on PlayCanvas Editor integration patterns

### Supported Attribute Types

| Type | Description | Example Use Case |
|------|-------------|------------------|
| `boolean` | True/false toggle | Enable/disable features |
| `number` | Numeric value with optional min/max/precision | Speed, health, damage values |
| `string` | Text input | Character name, message text |
| `entity` | Reference to another entity | Target entity, parent reference |
| `asset` | Reference to an asset | Model, texture, sound asset |
| `vec2`, `vec3`, `vec4` | Vector values | Position, direction, color |
| `rgb`, `rgba` | Color values | Tint color, light color |
| `curve` | Animation curve | Easing functions, custom animations |
| `json` | JSON object | Complex configuration data |

Attributes support additional configuration:
- **title**: Display name in the editor
- **description**: Tooltip text
- **min/max**: Range constraints for numeric types
- **precision**: Decimal places for numeric types
- **enum**: Array of allowed values for dropdowns
- **placeholder**: Hint text for string inputs

Sources: Based on PlayCanvas Editor integration patterns

## Script Asset Loading

### Script Asset Loading Pipeline Diagram

```mermaid
graph TB
    subgraph "Asset System"
        AssetReg["AssetRegistry"]
        ScriptHandler["ScriptHandler"]
    end
    
    subgraph "Script Loading"
        ScriptAsset["Script Asset"]
        ScriptCode["JavaScript Code"]
        ScriptType["Registered ScriptType"]
    end
    
    subgraph "Component Integration"
        ScriptComp["ScriptComponent"]
        CreateInst["Create Instance"]
        AttachScript["Attach to Entity"]
    end
    
    AssetReg --> ScriptHandler
    ScriptHandler --> ScriptAsset
    ScriptAsset --> ScriptCode
    ScriptCode --> ScriptType
    
    ScriptType --> CreateInst
    CreateInst --> AttachScript
    AttachScript --> ScriptComp
    
    style ScriptHandler fill:#fff5e1,stroke:#333,stroke-width:2px
    style ScriptComp fill:#e1f5ff,stroke:#333,stroke-width:2px
```

The script loading process:

1. **ScriptHandler** loads the script asset (JavaScript file)
2. The script code is evaluated, registering the script class
3. Script types become available in the global script registry
4. ScriptComponent can create instances of the registered scripts
5. Instances are attached to entities and participate in the lifecycle

Sources: [src/framework/application.js:49,202]()

## Integration with Other Components

### Script Access to Entity Components Diagram

```mermaid
graph TB
    Script["Script Instance"]
    Entity["this.entity"]
    
    Script --> Entity
    
    Entity --> Model["entity.model"]
    Entity --> Camera["entity.camera"]
    Entity --> Light["entity.light"]
    Entity --> RigidBody["entity.rigidbody"]
    Entity --> Collision["entity.collision"]
    Entity --> Element["entity.element"]
    Entity --> Sound["entity.sound"]
    
    subgraph "Component Properties"
        Model
        Camera
        Light
        RigidBody
        Collision
        Element
        Sound
    end
    
    style Script fill:#fff5e1,stroke:#333,stroke-width:2px
    style Entity fill:#e1f5ff,stroke:#333,stroke-width:2px
```

Scripts access components through the entity reference:

- `this.entity.model` - Access ModelComponent
- `this.entity.camera` - Access CameraComponent
- `this.entity.light` - Access LightComponent
- `this.entity.rigidbody` - Access RigidBodyComponent
- `this.entity.collision` - Access CollisionComponent

This provides full access to manipulate rendering, physics, UI, and all other entity functionality.

Sources: [src/framework/entity.js:94-259]()

## Script Events

### Script Event Communication Diagram

```mermaid
graph LR
    subgraph "Script A"
        ScriptA["Script Instance A"]
        FireEvent["entity.fire('custom')"]
    end
    
    subgraph "Event System"
        Entity["Entity EventHandler"]
    end
    
    subgraph "Script B"
        ScriptB["Script Instance B"]
        OnEvent["entity.on('custom', handler)"]
    end
    
    ScriptA --> FireEvent
    FireEvent --> Entity
    Entity --> OnEvent
    OnEvent --> ScriptB
    
    style Entity fill:#ffe1e1,stroke:#333,stroke-width:2px
```

Scripts can:
- Listen to entity events using `this.entity.on(event, callback)`
- Fire custom events using `this.entity.fire(event, data)`
- Listen to application events using `this.app.on(event, callback)`
- Communicate between scripts on different entities

Sources: Based on EventHandler implementation patterns

## Application Integration

### Application Loop and Script Execution Diagram

```mermaid
graph TB
    subgraph "Application Main Loop"
        AppStart["app.start()"]
        FrameLoop["Frame Loop"]
        UpdateEvent["Fire 'update' event"]
        PostUpdateEvent["Fire 'postUpdate' event"]
        Render["Render Scene"]
    end
    
    subgraph "Script System"
        ScriptSys["ScriptComponentSystem"]
        OnUpdate["Listen: 'update'"]
        OnPostUpdate["Listen: 'postUpdate'"]
        ExecuteScripts["Execute All Scripts"]
    end
    
    AppStart --> FrameLoop
    FrameLoop --> UpdateEvent
    UpdateEvent --> OnUpdate
    OnUpdate --> ExecuteScripts
    
    FrameLoop --> PostUpdateEvent
    PostUpdateEvent --> OnPostUpdate
    OnPostUpdate --> ExecuteScripts
    
    FrameLoop --> Render
    
    ScriptSys --> OnUpdate
    ScriptSys --> OnPostUpdate
    
    style AppStart fill:#e1f5ff,stroke:#333,stroke-width:3px
    style ScriptSys fill:#fff5e1,stroke:#333,stroke-width:2px
```

The application fires events that the ScriptComponentSystem listens to:

1. Application starts and begins the frame loop
2. Each frame fires `'update'` event with delta time
3. ScriptComponentSystem executes all enabled scripts' `update()` methods
4. Application fires `'postUpdate'` event
5. ScriptComponentSystem executes all enabled scripts' `postUpdate()` methods
6. Scene is rendered

Sources: [src/framework/application.js:122-147]()

## Script System Initialization

### Script System Initialization Flow Diagram

```mermaid
sequenceDiagram
    participant App as "Application"
    participant AppOptions as "AppOptions"
    participant Systems as "Component Systems"
    participant ScriptSys as "ScriptComponentSystem"
    participant Handlers as "Resource Handlers"
    participant ScriptHandler as "ScriptHandler"
    
    App->>App: constructor(canvas, options)
    App->>AppOptions: new AppOptions()
    
    App->>Systems: addComponentSystems()
    Note over Systems: Register all component systems<br/>including ScriptComponentSystem
    Systems-->>ScriptSys: Create system instance
    
    App->>Handlers: addResourceHandles()
    Note over Handlers: Register all asset handlers<br/>including ScriptHandler
    Handlers-->>ScriptHandler: Create handler instance
    
    App->>App: init(appOptions)
    Note over App: Initialize all systems
    
    App->>ScriptSys: Initialize system
    App->>ScriptHandler: Register with AssetRegistry
```

The initialization process ensures scripts can be loaded and executed:

1. Application creates `AppOptions` configuration
2. Component systems are registered, including `ScriptComponentSystem`
3. Resource handlers are registered, including `ScriptHandler`
4. Application initializes all systems
5. Script system becomes ready to manage script components
6. Script handler can load script assets

Sources: [src/framework/application.js:122-147,162-218]()

## Component Data Storage

### Component Data Storage Pattern Diagram

```mermaid
graph TB
    subgraph "Component System"
        ScriptSys["ScriptComponentSystem"]
        Store["system.store"]
    end
    
    subgraph "Per-Entity Storage"
        GUID["Entity GUID"]
        Record["Component Record"]
        Data["ComponentData"]
        Component["ScriptComponent"]
    end
    
    subgraph "Script Instances"
        Scripts["Array of Script Instances"]
        Script1["Script Instance 1"]
        Script2["Script Instance 2"]
    end
    
    ScriptSys --> Store
    Store --> GUID
    GUID --> Record
    Record --> Data
    Record --> Component
    
    Component --> Scripts
    Scripts --> Script1
    Scripts --> Script2
    
    style Store fill:#fff5e1,stroke:#333,stroke-width:2px
    style Component fill:#e1f5ff,stroke:#333,stroke-width:2px
```

The storage pattern:
- Each entity is keyed by its GUID in the system's store
- The store contains component records with data and component references
- The component manages the array of script instances
- Each script instance contains user-defined properties and behavior

Sources: [src/framework/components/system.js:31-38]()

## Component Creation Pattern

### Component Creation Flow Diagram

```mermaid
graph LR
    subgraph "User Code"
        AddComp["entity.addComponent('script', data)"]
    end
    
    subgraph "Entity"
        EntityAdd["Entity.addComponent()"]
        FindSystem["Find ComponentSystem"]
    end
    
    subgraph "ScriptComponentSystem"
        SystemAdd["system.addComponent()"]
        InitData["initializeComponentData()"]
        CreateComp["Create ScriptComponent"]
        AttachToEntity["Attach to entity"]
    end
    
    AddComp --> EntityAdd
    EntityAdd --> FindSystem
    FindSystem --> SystemAdd
    SystemAdd --> InitData
    InitData --> CreateComp
    CreateComp --> AttachToEntity
    
    style AddComp fill:#e1f5ff,stroke:#333,stroke-width:2px
    style CreateComp fill:#fff5e1,stroke:#333,stroke-width:2px
```

The component creation follows these steps:

1. User calls `entity.addComponent('script', data)`
2. Entity finds the appropriate ComponentSystem
3. System creates and initializes component data
4. Component instance is created
5. Component is attached to the entity's component storage
6. Entity property (e.g., `entity.script`) is set

Sources: [src/framework/entity.js:331-426]()

## Scene Hierarchy and Scripts

### Hierarchy Access from Scripts Diagram

```mermaid
graph TB
    Script["Script Instance"]
    ThisEntity["this.entity"]
    
    Script --> ThisEntity
    
    ThisEntity --> Parent["entity.parent"]
    ThisEntity --> Children["entity.children"]
    ThisEntity --> Root["entity.root"]
    
    ThisEntity --> Find["entity.find()"]
    ThisEntity --> FindOne["entity.findOne()"]
    ThisEntity --> FindByTag["entity.findByTag()"]
    
    subgraph "Hierarchy Operations"
        Parent
        Children
        Root
        Find
        FindOne
        FindByTag
    end
    
    subgraph "Hierarchy Manipulation"
        AddChild["entity.addChild()"]
        RemoveChild["entity.removeChild()"]
        Reparent["entity.reparent()"]
    end
    
    ThisEntity --> AddChild
    ThisEntity --> RemoveChild
    ThisEntity --> Reparent
    
    style Script fill:#fff5e1,stroke:#333,stroke-width:2px
    style ThisEntity fill:#e1f5ff,stroke:#333,stroke-width:2px
```

Scripts have full access to scene graph operations:

- Navigate to parent: `this.entity.parent`
- Access children: `this.entity.children`
- Find descendants: `this.entity.find()`
- Search by tags: `this.entity.findByTag('tag')`
- Modify hierarchy: `addChild()`, `removeChild()`, `reparent()`

Sources: [src/scene/graph-node.js:402-445,550-824]()

## Transform Manipulation

### Transform Operations Available to Scripts Diagram

```mermaid
graph TB
    Script["Script Instance"]
    Entity["this.entity"]
    
    Script --> Entity
    
    subgraph "Local Transform"
        LocalPos["localPosition"]
        LocalRot["localRotation"]
        LocalScale["localScale"]
        SetLocal["setLocalPosition()<br/>setLocalRotation()<br/>setLocalScale()"]
    end
    
    subgraph "World Transform"
        WorldPos["position"]
        WorldRot["rotation"]
        GetWorld["getPosition()<br/>getRotation()"]
        SetWorld["setPosition()<br/>setRotation()"]
    end
    
    subgraph "Transform Operations"
        Translate["translate()"]
        Rotate["rotate()"]
        LookAt["lookAt()"]
    end
    
    Entity --> LocalPos
    Entity --> LocalRot
    Entity --> LocalScale
    Entity --> SetLocal
    
    Entity --> WorldPos
    Entity --> WorldRot
    Entity --> GetWorld
    Entity --> SetWorld
    
    Entity --> Translate
    Entity --> Rotate
    Entity --> LookAt
    
    style Script fill:#fff5e1,stroke:#333,stroke-width:2px
```

Scripts can manipulate transforms in both local and world space:

**Local Space:**
- Read: `entity.localPosition`, `entity.localRotation`, `entity.localScale`
- Write: `entity.setLocalPosition()`, `entity.setLocalRotation()`, `entity.setLocalScale()`

**World Space:**
- Read: `entity.getPosition()`, `entity.getRotation()`
- Write: `entity.setPosition()`, `entity.setRotation()`

**Utility Methods:**
- `entity.translate(x, y, z)` - Move in local space
- `entity.rotate(x, y, z)` - Rotate in local space
- `entity.lookAt(target, up)` - Orient to face a target

Sources: [src/scene/graph-node.js:812-1106]()

## Application and Scene Access

### Application-Level Access from Scripts Diagram

```mermaid
graph TB
    Script["Script Instance"]
    
    subgraph "Application Access"
        App["this.app"]
        GraphicsDevice["app.graphicsDevice"]
        Systems["app.systems"]
        Assets["app.assets"]
        Scene["app.scene"]
        Root["app.root"]
    end
    
    subgraph "Input Systems"
        Keyboard["app.keyboard"]
        Mouse["app.mouse"]
        Touch["app.touch"]
        Gamepads["app.gamepads"]
    end
    
    Script --> App
    App --> GraphicsDevice
    App --> Systems
    App --> Assets
    App --> Scene
    App --> Root
    
    App --> Keyboard
    App --> Mouse
    App --> Touch
    App --> Gamepads
    
    style Script fill:#fff5e1,stroke:#333,stroke-width:2px
    style App fill:#e1f5ff,stroke:#333,stroke-width:3px
```

Scripts can access application-wide systems and resources:

- `this.app` - The application instance
- `this.app.graphicsDevice` - Graphics device for rendering
- `this.app.systems` - All component systems
- `this.app.assets` - Asset registry for loading resources
- `this.app.scene` - Scene configuration and settings
- `this.app.root` - Root entity of the scene hierarchy
- `this.app.keyboard`, `this.app.mouse`, etc. - Input devices

This provides scripts with complete control over the engine.

Sources: Based on Application architecture

## Script and Physics Integration

### Script-Physics Integration Diagram

```mermaid
graph TB
    Script["Script in update()"]
    
    subgraph "Physics Access"
        RigidBody["entity.rigidbody"]
        Collision["entity.collision"]
    end
    
    subgraph "RigidBody Operations"
        ApplyForce["applyForce()"]
        ApplyImpulse["applyImpulse()"]
        ApplyTorque["applyTorque()"]
        Velocity["linearVelocity"]
        AngularVel["angularVelocity"]
    end
    
    subgraph "Collision Events"
        OnContact["rigidbody.on('contact')"]
        OnCollisionStart["rigidbody.on('collisionstart')"]
        OnCollisionEnd["rigidbody.on('collisionend')"]
        OnTriggerEnter["rigidbody.on('triggerenter')"]
        OnTriggerLeave["rigidbody.on('triggerleave')"]
    end
    
    Script --> RigidBody
    Script --> Collision
    
    RigidBody --> ApplyForce
    RigidBody --> ApplyImpulse
    RigidBody --> ApplyTorque
    RigidBody --> Velocity
    RigidBody --> AngularVel
    
    RigidBody --> OnContact
    RigidBody --> OnCollisionStart
    RigidBody --> OnCollisionEnd
    RigidBody --> OnTriggerEnter
    RigidBody --> OnTriggerLeave
    
    style Script fill:#fff5e1,stroke:#333,stroke-width:2px
    style RigidBody fill:#e1ffe1,stroke:#333,stroke-width:2px
```

Scripts commonly:
- Apply forces and impulses to rigid bodies
- Read and modify velocities
- Listen to collision events
- Check collision states
- Enable/disable physics simulation

The physics system updates independently, but scripts can influence it during the update loop.

Sources: [src/framework/components/rigid-body/component.js:68-148]()

## Enabled State Propagation

### Hierarchical Enabled State Diagram

```mermaid
graph TB
    ParentEntity["Parent Entity<br/>enabled = false"]
    ChildEntity["Child Entity<br/>enabled = true"]
    GrandchildEntity["Grandchild Entity<br/>enabled = true"]
    
    ParentEntity --> ChildEntity
    ChildEntity --> GrandchildEntity
    
    subgraph "Script Execution State"
        ParentScript["Parent Scripts<br/>NOT EXECUTING"]
        ChildScript["Child Scripts<br/>NOT EXECUTING"]
        GrandchildScript["Grandchild Scripts<br/>NOT EXECUTING"]
    end
    
    ParentEntity -.-> ParentScript
    ChildEntity -.-> ChildScript
    GrandchildEntity -.-> GrandchildScript
    
    style ParentEntity fill:#ffe1e1,stroke:#333,stroke-width:2px
    style ChildEntity fill:#fffacd,stroke:#333,stroke-width:2px
    style GrandchildEntity fill:#fffacd,stroke:#333,stroke-width:2px
```

When a parent entity is disabled:
- All descendant entities become disabled in the hierarchy
- All scripts on disabled entities stop executing
- The entity's local `enabled` property remains true
- The computed `enabledInHierarchy` becomes false

This allows for efficient disabling of entire branches of the scene tree.

Sources: [src/scene/graph-node.js:373-395,463-486]()

## Component System Order

### Component System Initialization Order Diagram

```mermaid
graph TB
    subgraph "Physics Systems (Order 0-2)"
        RigidBody["RigidBodyComponentSystem<br/>Order: 0"]
        Collision["CollisionComponentSystem<br/>Order: 1"]
        Joint["JointComponentSystem<br/>Order: 2"]
    end
    
    subgraph "Core Rendering (Order 3-6)"
        Animation["AnimationComponentSystem<br/>Order: 3"]
        Anim["AnimComponentSystem<br/>Order: 4"]
        Model["ModelComponentSystem<br/>Order: 5"]
        Render["RenderComponentSystem<br/>Order: 6"]
    end
    
    subgraph "View Systems (Order 7-9)"
        Camera["CameraComponentSystem<br/>Order: 7"]
        Light["LightComponentSystem<br/>Order: 8"]
    end
    
    subgraph "Script System (Order 10)"
        Script["ScriptComponentSystem<br/>Order: 10"]
    end
    
    subgraph "Other Systems (Order 11+)"
        Sound["SoundComponentSystem"]
        Audio["AudioListenerComponentSystem"]
        Particles["ParticleSystemComponentSystem"]
        UI["Screen/Element/Button..."]
    end
    
    RigidBody --> Collision
    Collision --> Joint
    Joint --> Animation
    Animation --> Anim
    Anim --> Model
    Model --> Render
    Render --> Camera
    Camera --> Light
    Light --> Script
    Script --> Sound
    
    style Script fill:#fff5e1,stroke:#333,stroke-width:3px
```

The order ensures:
1. Physics is set up first
2. Animation and models are initialized
3. Camera and lighting are configured
4. Scripts initialize after most systems are ready
5. Scripts can safely reference and modify other components

Sources: [src/framework/application.js:162-187](), [src/framework/components/component.js:16-22]()

## Summary

The ScriptComponent provides a powerful mechanism for adding custom behavior to entities within the PlayCanvas Engine:

**Key Characteristics:**
- Follows the standard Entity-Component-System pattern
- Supports multiple script instances per entity
- Provides a well-defined lifecycle (initialize, update, postUpdate)
- Integrates with the asset system for hot-reloading
- Offers an attribute system for editor integration
- Has full access to all engine systems and components

**Integration Points:**
- Asset system via ScriptHandler for loading scripts
- Application loop via update events
- Entity hierarchy for scene traversal
- All component types for cross-system interaction
- Event system for communication

**Execution Flow:**
1. Scripts are loaded as assets
2. Script classes are registered
3. ScriptComponent creates instances on entities
4. Lifecycle methods execute in sync with the main loop
5. Scripts manipulate components, entities, and engine systems

The ScriptComponent bridges user-defined behavior with the engine's core systems, making it the primary mechanism for implementing game logic in PlayCanvas applications.

Sources: Overall architecture based on [src/framework/application.js](), [src/framework/entity.js](), [src/framework/components/system.js](), and component system patterns

---

# Page: Physics Components

# Physics Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/collision/component.js
- src/framework/components/collision/data.js
- src/framework/components/collision/system.js
- src/framework/components/collision/trigger.js
- src/framework/components/component.js
- src/framework/components/rigid-body/component.js
- src/framework/components/rigid-body/system.js
- src/framework/components/system.js
- src/framework/entity.js
- src/scene/graph-node.js

</details>



The physics system provides realistic physics simulation through the **RigidBodyComponent** and **CollisionComponent**, which integrate the Ammo.js physics library into the PlayCanvas engine. These components enable entities to interact with gravity, collide with each other, and respond to forces. The RigidBodyComponent defines dynamic properties like mass and velocity, while the CollisionComponent defines collision shapes. Together, they create physically simulated objects in the scene.

For information about the Entity-Component architecture these components are built on, see [Entity-Component System](#2.3).

---

## Component Architecture

The physics system consists of two primary components that work together:

**Component Interaction**
```mermaid
graph TB
    Entity["Entity<br/>(GraphNode)"]
    RBC["RigidBodyComponent<br/>src/framework/components/rigid-body/component.js"]
    CC["CollisionComponent<br/>src/framework/components/collision/component.js"]
    RBCS["RigidBodyComponentSystem<br/>src/framework/components/rigid-body/system.js"]
    CCS["CollisionComponentSystem<br/>src/framework/components/collision/system.js"]
    
    Entity --> RBC
    Entity --> CC
    
    RBC -.managed by.-> RBCS
    CC -.managed by.-> CCS
    
    RBC --> |requires| CC
    CC -.creates shape for.-> RBC
    
    subgraph "Ammo.js Physics Library"
        AmmoBody["btRigidBody"]
        AmmoShape["btCollisionShape"]
        AmmoWorld["btDiscreteDynamicsWorld"]
    end
    
    RBC --> AmmoBody
    CC --> AmmoShape
    RBCS --> AmmoWorld
    
    AmmoBody --> AmmoShape
    AmmoWorld --> AmmoBody
```

**Sources:** [src/framework/components/rigid-body/component.js:1-68](), [src/framework/components/collision/component.js:1-63](), [src/framework/components/rigid-body/system.js:339-351]()

| Component | Purpose | Ammo.js Mapping |
|-----------|---------|-----------------|
| **RigidBodyComponent** | Defines physical properties (mass, velocity, damping) and simulation behavior | `btRigidBody` |
| **CollisionComponent** | Defines collision shape geometry (box, sphere, mesh, etc.) | `btCollisionShape` (various subclasses) |
| **RigidBodyComponentSystem** | Manages the physics world, performs raycasts, detects collisions | `btDiscreteDynamicsWorld` |
| **CollisionComponentSystem** | Creates and manages collision shapes | Various `btCollisionShape` implementations |

**Sources:** [src/framework/components/rigid-body/system.js:339-480](), [src/framework/components/collision/system.js:654-659]()

---

## RigidBodyComponent

The **RigidBodyComponent** controls how an entity participates in physics simulation. It requires a **CollisionComponent** to define the collision shape.

### Body Types

**RigidBodyComponent.type Property**
```mermaid
graph LR
    Static["BODYTYPE_STATIC<br/>Mass = infinity<br/>Cannot move"]
    Dynamic["BODYTYPE_DYNAMIC<br/>Has mass<br/>Affected by forces"]
    Kinematic["BODYTYPE_KINEMATIC<br/>Mass = infinity<br/>Moved by transform"]
    
    Static -.default.-> Static
    Dynamic -.responds to.-> Forces["Forces & Gravity"]
    Kinematic -.controlled by.-> Transform["Entity Transform"]
```

**Sources:** [src/framework/components/rigid-body/component.js:542-589](), [src/framework/components/rigid-body/constants.js]()

| Type | Mass | Movement | Use Case |
|------|------|----------|----------|
| `BODYTYPE_STATIC` | Infinite | Fixed | Walls, floors, immovable objects |
| `BODYTYPE_DYNAMIC` | User-defined | Physics-driven | Player, projectiles, falling objects |
| `BODYTYPE_KINEMATIC` | Infinite | Transform-driven | Moving platforms, animated obstacles |

**Sources:** [src/framework/components/rigid-body/component.js:542-580]()

### Physics Properties

The component exposes numerous physics properties that control simulation behavior:

| Property | Type | Description | Default |
|----------|------|-------------|---------|
| `mass` | `number` | Mass in kilograms (dynamic bodies only) | 1 |
| `linearVelocity` | `Vec3` | Speed in world space | (0, 0, 0) |
| `angularVelocity` | `Vec3` | Rotational speed around each axis | (0, 0, 0) |
| `linearDamping` | `number` | Rate of linear velocity loss | 0 |
| `angularDamping` | `number` | Rate of angular velocity loss | 0 |
| `linearFactor` | `Vec3` | Scaling for linear movement per axis | (1, 1, 1) |
| `angularFactor` | `Vec3` | Scaling for angular movement per axis | (1, 1, 1) |
| `friction` | `number` | Surface friction coefficient | 0.5 |
| `restitution` | `number` | Bounciness (0 = no bounce, 1 = perfect bounce) | 0 |
| `rollingFriction` | `number` | Torsional friction | 0 |

**Sources:** [src/framework/components/rigid-body/component.js:202-540]()

### Body Creation and Lifecycle

**Body Creation Flow**
```mermaid
sequenceDiagram
    participant Entity
    participant RBC as RigidBodyComponent
    participant CC as CollisionComponent
    participant RBCS as RigidBodyComponentSystem
    participant Ammo as Ammo.js
    
    Entity->>RBC: addComponent('rigidbody')
    RBC->>CC: Check for collision.shape
    
    alt Has CollisionComponent
        CC-->>RBC: shape
        RBC->>RBCS: createBody(mass, shape, transform)
        RBCS->>Ammo: new btRigidBody(...)
        Ammo-->>RBCS: body
        RBCS-->>RBC: body
        RBC->>RBCS: addBody(body, group, mask)
        RBCS->>Ammo: dynamicsWorld.addRigidBody(body)
    else No CollisionComponent
        RBC->>RBC: body = null (wait for collision)
    end
```

**Sources:** [src/framework/components/rigid-body/component.js:596-690](), [src/framework/components/rigid-body/system.js:543-577]()

The body is created in [src/framework/components/rigid-body/component.js:597-690](), which calls `RigidBodyComponentSystem.createBody()` at [src/framework/components/rigid-body/system.js:555-568](). The Ammo.js `btRigidBody` is constructed with a motion state, mass properties, and the collision shape.

---

## CollisionComponent

The **CollisionComponent** defines the collision volume geometry. It can be used alone (as a trigger) or with a **RigidBodyComponent** (for physics simulation).

### Collision Shape Types

**Shape Type Hierarchy**
```mermaid
graph TD
    Shape["CollisionComponent.type"]
    
    Shape --> Primitive["Primitive Shapes"]
    Shape --> Complex["Complex Shapes"]
    
    Primitive --> Box["box<br/>CollisionBoxSystemImpl"]
    Primitive --> Sphere["sphere<br/>CollisionSphereSystemImpl"]
    Primitive --> Capsule["capsule<br/>CollisionCapsuleSystemImpl"]
    Primitive --> Cylinder["cylinder<br/>CollisionCylinderSystemImpl"]
    Primitive --> Cone["cone<br/>CollisionConeSystemImpl"]
    
    Complex --> Mesh["mesh<br/>CollisionMeshSystemImpl"]
    Complex --> Compound["compound<br/>CollisionCompoundSystemImpl"]
    
    Mesh --> Convex["convexHull = true<br/>btConvexHullShape"]
    Mesh --> Concave["convexHull = false<br/>btBvhTriangleMeshShape"]
    
    Compound --> Children["Combines child collision shapes<br/>btCompoundShape"]
```

**Sources:** [src/framework/components/collision/system.js:42-652]()

### Shape Properties

Each shape type has specific properties:

| Shape Type | Properties | Ammo.js Class | Notes |
|------------|------------|---------------|-------|
| `box` | `halfExtents: Vec3` | `btBoxShape` | Half the box dimensions |
| `sphere` | `radius: number` | `btSphereShape` | Simple sphere |
| `capsule` | `radius: number`, `height: number`, `axis: 0\|1\|2` | `btCapsuleShape[X\|Y\|Z]` | Pill shape |
| `cylinder` | `radius: number`, `height: number`, `axis: 0\|1\|2` | `btCylinderShape[X\|Y\|Z]` | Cylinder |
| `cone` | `radius: number`, `height: number`, `axis: 0\|1\|2` | `btConeShape[X\|Y\|Z]` | Cone |
| `mesh` | `asset: Asset`, `convexHull: boolean` | `btConvexHullShape` or `btBvhTriangleMeshShape` | Uses model geometry |
| `compound` | (children) | `btCompoundShape` | Combines child shapes |

**Sources:** [src/framework/components/collision/system.js:218-652](), [src/framework/components/collision/component.js:184-437]()

### Mesh Collision Shapes

Mesh collision uses model geometry from assets. The system supports two modes:

**Mesh Shape Creation**
```mermaid
graph TB
    CollisionMesh["CollisionComponent<br/>type = 'mesh'"]
    
    CollisionMesh --> AssetCheck{asset or<br/>renderAsset?}
    
    AssetCheck -->|Yes| LoadAsset["Load Asset<br/>loadAsset()"]
    AssetCheck -->|No| NoShape["No shape created"]
    
    LoadAsset --> ConvexCheck{convexHull?}
    
    ConvexCheck -->|true| ConvexHull["btConvexHullShape<br/>createAmmoHull()"]
    ConvexCheck -->|false| TriMesh["btBvhTriangleMeshShape<br/>createAmmoMesh()"]
    
    ConvexHull -.supports.-> AllBodyTypes["Static/Dynamic/Kinematic"]
    TriMesh -.only supports.-> StaticOnly["Static bodies only"]
    
    ConvexHull --> Cache["Recalculates per instance"]
    TriMesh --> TriMeshCache["_triMeshCache<br/>Shared geometry"]
```

**Sources:** [src/framework/components/collision/system.js:332-606]()

- **Convex Hull** (`convexHull = true`): Created by [src/framework/components/collision/system.js:337-360](). Each vertex is added to an `Ammo.btConvexHullShape`. Can be used with dynamic bodies but is computationally expensive.
- **Triangle Mesh** (`convexHull = false`): Created by [src/framework/components/collision/system.js:362-451](). Vertex and index data is added to an `Ammo.btBvhTriangleMeshShape`. Can only be used with static bodies. Geometry is cached in `_triMeshCache` for reuse.

### Shape Offsets

Collision shapes can be offset from the entity's transform:

```mermaid
graph LR
    EntityTransform["Entity Transform<br/>getWorldTransform()"]
    LinearOffset["linearOffset: Vec3"]
    AngularOffset["angularOffset: Quat"]
    
    EntityTransform --> LinearOffset
    LinearOffset --> AngularOffset
    AngularOffset --> FinalTransform["Shape World Transform"]
```

**Sources:** [src/framework/components/collision/component.js:232-269]()

The `linearOffset` property defines positional offset along local axes, while `angularOffset` defines rotational offset. These are applied when calculating the shape's world transform at [src/framework/components/collision/component.js:619-632]().

---

## Physics World and Simulation

The **RigidBodyComponentSystem** creates and manages the Ammo.js physics world.

### Physics World Initialization

**World Setup Flow**
```mermaid
graph TB
    AppInit["Application Initialize"]
    
    AppInit --> CheckAmmo{Ammo.js<br/>loaded?}
    
    CheckAmmo -->|Yes| CreateWorld["onLibraryLoaded()"]
    CheckAmmo -->|No| Skip["Skip physics setup"]
    
    CreateWorld --> CollisionConfig["btDefaultCollisionConfiguration"]
    CollisionConfig --> Dispatcher["btCollisionDispatcher"]
    Dispatcher --> Broadphase["btDbvtBroadphase"]
    Broadphase --> Solver["btSequentialImpulseConstraintSolver"]
    Solver --> DynamicsWorld["btDiscreteDynamicsWorld"]
    
    DynamicsWorld --> SetCallback["setInternalTickCallback<br/>_checkForCollisions"]
    SetCallback --> Pools["Create object pools<br/>ContactPoint, ContactResult"]
    Pools --> BindUpdate["app.systems.on('update')"]
```

**Sources:** [src/framework/components/rigid-body/system.js:450-480]()

The physics world is initialized in [src/framework/components/rigid-body/system.js:452-480](). Key Ammo.js objects:

- `btDefaultCollisionConfiguration`: Collision detection settings
- `btCollisionDispatcher`: Manages collision detection algorithms
- `btDbvtBroadphase`: Broad-phase collision detection (dynamic bounding volume tree)
- `btSequentialImpulseConstraintSolver`: Solves constraints and contact forces
- `btDiscreteDynamicsWorld`: The main physics simulation world

### Simulation Loop

**Physics Update Cycle**
```mermaid
sequenceDiagram
    participant App as AppBase
    participant RBCS as RigidBodyComponentSystem
    participant Ammo as Ammo.js World
    participant Entities as Dynamic Bodies
    
    loop Every Frame
        App->>RBCS: onUpdate(dt)
        
        RBCS->>RBCS: Update kinematic bodies<br/>_updateKinematic()
        
        RBCS->>Ammo: stepSimulation(dt, maxSubSteps, fixedTimeStep)
        
        Note over Ammo: Internal tick callback<br/>_checkForCollisions()
        Ammo->>RBCS: Fire collision events
        
        RBCS->>RBCS: Update dynamic bodies<br/>_updateDynamic()
        
        RBCS->>Entities: Sync entity transforms<br/>syncEntityToBody()
        
        RBCS->>RBCS: Update compound transforms<br/>updateCompoundChildTransform()
        
        RBCS->>RBCS: Update triggers<br/>trigger.updateTransform()
    end
```

**Sources:** [src/framework/components/rigid-body/system.js:738-837]()

The simulation loop is implemented in [src/framework/components/rigid-body/system.js:738-837](). Key steps:

1. **Update Kinematic Bodies** ([line 756-779]()): For kinematic bodies, copy entity transform to physics body
2. **Step Simulation** ([line 781]()): Advance Ammo.js simulation by `dt` seconds
3. **Collision Detection** (callback during step): Check for contacts and fire events
4. **Update Dynamic Bodies** ([line 783-813]()): Copy physics body transforms back to entities
5. **Update Compounds** ([line 815-823]()): Update compound shape child transforms
6. **Update Triggers** ([line 825-833]()): Sync trigger volume transforms

**Simulation Parameters:**
- `fixedTimeStep`: 1/60 second (default)
- `maxSubSteps`: 10 (default)
- `gravity`: `Vec3(0, -9.81, 0)` (default)

**Sources:** [src/framework/components/rigid-body/system.js:369-387]()

---

## Transform Synchronization

Transform synchronization ensures entity positions match physics body positions.

### Bidirectional Sync

**Transform Sync Flow**
```mermaid
graph TB
    subgraph "Entity to Body (Kinematic/Static)"
        EntityTransform1["Entity Transform<br/>getWorldTransform()"]
        ToAmmo["_getEntityTransform()<br/>btTransform"]
        SetBody["body.setWorldTransform()"]
        
        EntityTransform1 --> ToAmmo
        ToAmmo --> SetBody
    end
    
    subgraph "Body to Entity (Dynamic)"
        BodyTransform["body.getWorldTransform()<br/>btTransform"]
        FromAmmo["_updateDynamic()"]
        SetEntity["entity.setPosition/Rotation()"]
        
        BodyTransform --> FromAmmo
        FromAmmo --> SetEntity
    end
    
    subgraph "Offset Handling"
        HasOffset{"Has linearOffset<br/>or angularOffset?"}
        ApplyOffset["Apply offset transform"]
        DirectSync["Direct sync"]
        
        HasOffset -->|Yes| ApplyOffset
        HasOffset -->|No| DirectSync
    end
```

**Sources:** [src/framework/components/rigid-body/component.js:876-944](), [src/framework/components/rigid-body/system.js:783-813]()

### Dynamic Bodies (Physics → Entity)

For dynamic bodies, the physics simulation drives the entity transform. This happens in [src/framework/components/rigid-body/system.js:783-813]():

1. Get body's world transform from Ammo.js
2. Extract position and rotation
3. Apply inverse offset if collision shape has offset
4. Call `entity.setPosition()` and `entity.setRotation()`

**Sources:** [src/framework/components/rigid-body/system.js:783-813]()

### Kinematic/Static Bodies (Entity → Physics)

For kinematic and static bodies, the entity transform drives the physics body. This happens in [src/framework/components/rigid-body/system.js:756-779]() for kinematic, and when transform changes for static:

1. Get entity world transform
2. Apply collision offset if present
3. Convert to Ammo.js `btTransform`
4. Call `body.setWorldTransform()`
5. Activate body if needed

**Sources:** [src/framework/components/rigid-body/system.js:756-779](), [src/framework/components/rigid-body/component.js:876-930]()

### Compound Shapes

Compound shapes require special handling because child shapes have local transforms relative to the compound parent. The system updates these in [src/framework/components/collision/system.js:871-909]():

```mermaid
graph TB
    CompoundParent["Compound Parent Entity"]
    ChildEntity["Child Entity with Collision"]
    
    CompoundParent --> GetTransform["getWorldTransform()"]
    ChildEntity --> GetChildTransform["getWorldTransform()"]
    
    GetTransform --> InvertParent["Invert parent transform"]
    GetChildTransform --> RelativeTransform["Calculate relative transform"]
    InvertParent --> RelativeTransform
    
    RelativeTransform --> UpdateChild["updateChildTransform(shape, index, transform)"]
```

**Sources:** [src/framework/components/collision/system.js:871-909]()

---

## Collision Events and Contacts

The physics system detects collisions and fires events with detailed contact information.

### Contact Detection

**Contact Detection Flow**
```mermaid
sequenceDiagram
    participant Ammo as Ammo.js stepSimulation()
    participant Callback as _checkForCollisions()
    participant System as RigidBodyComponentSystem
    participant RBC as RigidBodyComponent
    participant CC as CollisionComponent
    
    Ammo->>Callback: Internal tick callback
    
    Callback->>Callback: Get dispatcher.getNumManifolds()
    
    loop For each contact manifold
        Callback->>Callback: Get contact points
        Callback->>System: Store in collisions map
        
        alt New collision
            System->>System: Fire 'collisionstart' event
            System->>RBC: fire('collisionstart', ContactResult)
            System->>CC: fire('collisionstart', ContactResult)
        end
        
        System->>System: Fire 'contact' event
        System->>RBC: fire('contact', ContactResult)
        System->>CC: fire('contact', ContactResult)
        System->>System: fire('contact', SingleContactResult)
    end
    
    loop For each ended collision
        System->>System: Fire 'collisionend' event
        System->>RBC: fire('collisionend', otherEntity)
        System->>CC: fire('collisionend', otherEntity)
    end
```

**Sources:** [src/framework/components/rigid-body/system.js:839-1057]()

The contact detection is implemented in [src/framework/components/rigid-body/system.js:882-1057](). The system:

1. Iterates through Ammo.js contact manifolds
2. Extracts contact point data (position, normal, impulse)
3. Stores contacts in `collisions` and `frameCollisions` maps
4. Fires events for new collisions, ongoing contacts, and ended collisions

### Contact Result Classes

The system provides detailed contact information through specialized result classes:

**Contact Data Structures**
```mermaid
classDiagram
    class ContactPoint {
        +Vec3 localPoint
        +Vec3 localPointOther
        +Vec3 point
        +Vec3 pointOther
        +Vec3 normal
        +number impulse
    }
    
    class ContactResult {
        +Entity other
        +ContactPoint[] contacts
    }
    
    class SingleContactResult {
        +Entity a
        +Entity b
        +number impulse
        +Vec3 localPointA
        +Vec3 localPointB
        +Vec3 pointA
        +Vec3 pointB
        +Vec3 normal
    }
    
    ContactResult o-- ContactPoint
    SingleContactResult ..> ContactPoint : uses data from
```

**Sources:** [src/framework/components/rigid-body/system.js:21-336]()

| Class | Usage | Event Scope |
|-------|-------|-------------|
| `ContactPoint` | Single point of contact | Used by `ContactResult` |
| `ContactResult` | Contact from one entity's perspective | Component events (`rigidbody.on('contact')`) |
| `SingleContactResult` | Contact between two entities | System event (`systems.rigidbody.on('contact')`) |

**Sources:** [src/framework/components/rigid-body/system.js:186-335]()

### Event Types

| Event | Fired On | Data | Description |
|-------|----------|------|-------------|
| `contact` | Component & System | `ContactResult` or `SingleContactResult` | Fired every frame for ongoing collision |
| `collisionstart` | Component | `ContactResult` | Fired when two bodies start touching |
| `collisionend` | Component | `Entity` (other entity) | Fired when two bodies stop touching |
| `triggerenter` | Component | `Entity` (entering entity) | Fired when entity enters trigger |
| `triggerleave` | Component | `Entity` (exiting entity) | Fired when entity exits trigger |

**Sources:** [src/framework/components/rigid-body/component.js:69-127](), [src/framework/components/collision/component.js:64-123]()

---

## Raycasting

The **RigidBodyComponentSystem** provides raycasting methods for physics queries.

### Raycast Methods

**Raycast API**
```mermaid
graph TB
    Start["raycastFirst() or raycastAll()"]
    
    Start --> CreateRay["Create Ammo ray<br/>btVector3 start/end"]
    CreateRay --> Options{Apply filters?}
    
    Options -->|filterCollisionGroup| SetGroup["rayCallback.set_m_collisionFilterGroup()"]
    Options -->|filterCollisionMask| SetMask["rayCallback.set_m_collisionFilterMask()"]
    
    SetGroup --> Raycast
    SetMask --> Raycast
    Options -->|No filters| Raycast["dynamicsWorld.rayTest()"]
    
    Raycast --> HasHit{hasHit()?}
    
    HasHit -->|Yes| GetHits["Get collision objects<br/>hit points, normals"]
    HasHit -->|No| ReturnEmpty["Return null or []"]
    
    GetHits --> TagFilter{filterTags?}
    TagFilter -->|Yes| CheckTags["Check entity.tags.has()"]
    
    GetHits --> CallbackFilter{filterCallback?}
    CallbackFilter -->|Yes| ExecuteCallback["Execute callback(entity)"]
    
    CheckTags --> BuildResults
    ExecuteCallback --> BuildResults
    TagFilter -->|No| BuildResults["Build RaycastResult[]"]
    CallbackFilter -->|No| BuildResults
    
    BuildResults --> Sort{sort?}
    Sort -->|Yes| SortByDistance["Sort by hitFraction"]
    Sort -->|No| Return["Return results"]
    SortByDistance --> Return
```

**Sources:** [src/framework/components/rigid-body/system.js:579-737]()

### RaycastResult

```mermaid
classDiagram
    class RaycastResult {
        +Entity entity
        +Vec3 point
        +Vec3 normal
        +number hitFraction
    }
```

**Sources:** [src/framework/components/rigid-body/system.js:21-77]()

| Property | Type | Description |
|----------|------|-------------|
| `entity` | `Entity` | The entity that was hit |
| `point` | `Vec3` | Hit point in world space |
| `normal` | `Vec3` | Surface normal at hit point |
| `hitFraction` | `number` | Normalized distance (0-1) along ray |

### Raycast Filtering

The raycast methods support multiple filtering options:

| Filter Option | Type | Description |
|--------------|------|-------------|
| `filterCollisionGroup` | `number` | Collision group to test against |
| `filterCollisionMask` | `number` | Collision mask to test against |
| `filterTags` | `Array` | Tag query (same as `Tags.has()`) |
| `filterCallback` | `Function` | Custom filter function `(entity) => boolean` |
| `sort` | `boolean` | Sort results by distance (for `raycastAll()`) |

**Sources:** [src/framework/components/rigid-body/system.js:579-737]()

Example usage:
```javascript
// Raycast from camera forward
const start = camera.entity.getPosition();
const forward = camera.entity.forward;
const end = start.clone().add(forward.scale(100));

// Find first hit
const result = app.systems.rigidbody.raycastFirst(start, end);
if (result) {
    console.log('Hit:', result.entity.name, 'at', result.point);
}

// Find all hits with tags
const allHits = app.systems.rigidbody.raycastAll(start, end, {
    filterTags: ['enemy', 'destructible'],
    sort: true
});
```

**Sources:** [src/framework/components/rigid-body/system.js:579-685]()

---

## Triggers

Triggers are collision volumes that detect overlaps without physical response. They are created automatically when a **CollisionComponent** exists without a **RigidBodyComponent**.

### Trigger Creation

**Trigger Initialization**
```mermaid
graph TB
    Entity["Entity with CollisionComponent"]
    
    Entity --> HasRigidbody{Has RigidBodyComponent?}
    
    HasRigidbody -->|No| CreateTrigger["Create Trigger<br/>new Trigger(app, component, data)"]
    HasRigidbody -->|Yes| CreateRigidBody["Create btRigidBody<br/>(standard physics body)"]
    
    CreateTrigger --> CreateBody["Create btRigidBody<br/>mass = 1, but kinematic"]
    CreateBody --> SetFlags["setCollisionFlags<br/>BODYFLAG_NORESPONSE_OBJECT"]
    SetFlags --> ZeroFactors["setLinearFactor(0,0,0)<br/>setAngularFactor(0,0,0)"]
    ZeroFactors --> AddToWorld["dynamicsWorld.addRigidBody<br/>group: BODYGROUP_TRIGGER"]
```

**Sources:** [src/framework/components/collision/trigger.js:14-151](), [src/framework/components/collision/system.js:136-141]()

The **Trigger** class is defined in [src/framework/components/collision/trigger.js:14-151](). Key implementation details:

1. Creates an Ammo.js `btRigidBody` with mass 1 but behaves kinematically
2. Sets `BODYFLAG_NORESPONSE_OBJECT` flag so it doesn't generate collision response
3. Sets linear and angular factors to zero so forces don't affect it
4. Added to world with `BODYGROUP_TRIGGER` group

### Trigger Events

Triggers fire events when rigid bodies enter or exit:

| Event | Fired On | Data | Description |
|-------|----------|------|-------------|
| `triggerenter` | CollisionComponent | `Entity` (entering entity) | Entity with rigid body entered trigger |
| `triggerleave` | CollisionComponent | `Entity` (exiting entity) | Entity with rigid body exited trigger |

**Sources:** [src/framework/components/collision/component.js:101-123]()

Example usage:
```javascript
// Create a trigger volume
entity.addComponent('collision', {
    type: 'box',
    halfExtents: new pc.Vec3(5, 5, 5)
});

// Listen for entities entering
entity.collision.on('triggerenter', (other) => {
    console.log('Entity entered:', other.name);
});

// Listen for entities leaving
entity.collision.on('triggerleave', (other) => {
    console.log('Entity left:', other.name);
});
```

### Trigger Management

Triggers are stored in the `RigidBodyComponentSystem._triggers` array and updated each frame:

**Sources:** [src/framework/components/rigid-body/system.js:408-410](), [src/framework/components/rigid-body/system.js:825-833]()

The system:
1. Adds trigger to `_triggers` array when enabled ([src/framework/components/collision/trigger.js:118-127]())
2. Updates trigger transforms each frame ([src/framework/components/collision/trigger.js:110-116]())
3. Removes trigger when disabled ([src/framework/components/collision/trigger.js:136-150]())
4. Detects trigger overlaps during collision detection ([src/framework/components/rigid-body/system.js:1059-1112]())

**Sources:** [src/framework/components/collision/trigger.js:118-150](), [src/framework/components/rigid-body/system.js:825-833]()

---

## Collision Groups and Masks

The physics system uses groups and masks to control which objects collide with each other.

**Collision Filtering**
```mermaid
graph TB
    subgraph "Collision Group System"
        BodyA["Body A<br/>group: BODYGROUP_DYNAMIC<br/>mask: BODYMASK_ALL"]
        BodyB["Body B<br/>group: BODYGROUP_STATIC<br/>mask: BODYMASK_NOT_STATIC"]
        
        BodyA --> CheckA["A.group & B.mask"]
        BodyB --> CheckB["B.group & A.mask"]
        
        CheckA --> Result{Both non-zero?}
        CheckB --> Result
        
        Result -->|Yes| Collide["Bodies collide"]
        Result -->|No| NoCollide["Bodies pass through"]
    end
    
    subgraph "Default Groups"
        Static["BODYGROUP_STATIC = 1<br/>BODYMASK_NOT_STATIC = 65535 ^ 1"]
        Dynamic["BODYGROUP_DYNAMIC = 2<br/>BODYMASK_ALL = 65535"]
        Kinematic["BODYGROUP_KINEMATIC = 4<br/>BODYMASK_ALL = 65535"]
        Trigger["BODYGROUP_TRIGGER = 8<br/>BODYMASK_NOT_STATIC ^ BODYGROUP_TRIGGER"]
    end
```

**Sources:** [src/framework/components/rigid-body/component.js:320-451](), [src/framework/components/rigid-body/constants.js]()

The collision system uses bitwise AND operations to determine if two bodies should collide:
- Bodies collide if `(bodyA.group & bodyB.mask) != 0 AND (bodyB.group & bodyA.mask) != 0`

Default group assignments by body type:

| Body Type | Group | Mask | Collides With |
|-----------|-------|------|---------------|
| Static | `BODYGROUP_STATIC` (1) | `BODYMASK_NOT_STATIC` (65534) | Dynamic, Kinematic |
| Dynamic | `BODYGROUP_DYNAMIC` (2) | `BODYMASK_ALL` (65535) | All |
| Kinematic | `BODYGROUP_KINEMATIC` (4) | `BODYMASK_ALL` (65535) | All |
| Trigger | `BODYGROUP_TRIGGER` (8) | `BODYMASK_NOT_STATIC ^ BODYGROUP_TRIGGER` | Dynamic, Kinematic (not other triggers) |

**Sources:** [src/framework/components/rigid-body/component.js:554-576](), [src/framework/components/rigid-body/constants.js]()

---

This documentation covers the complete physics component system architecture, from basic component setup to advanced features like raycasting and collision filtering. The integration with Ammo.js provides a full-featured physics simulation while maintaining a clean component-based API.

---

# Page: UI System

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/element/component.js
- src/framework/components/element/image-element.js
- src/framework/components/element/system.js
- src/framework/components/element/text-element.js
- src/framework/components/screen/component.js
- src/framework/components/screen/system.js
- src/framework/components/sprite/component.js
- src/framework/components/sprite/sprite-animation-clip.js
- src/framework/components/sprite/system.js
- src/framework/parsers/material/json-standard-material.js
- src/scene/materials/standard-material-validator.js
- src/scene/sprite.js
- src/scene/texture-atlas.js

</details>



The UI System provides 2D user interface functionality for the PlayCanvas Engine. It consists of screen-space and world-space UI rendering capabilities built around the ScreenComponent and ElementComponent hierarchy. The system supports text rendering, image display with 9-slicing, sprite animations, input handling, and sophisticated layout through anchoring and pivot points.

For information about layout components that organize UI elements, see [Layout Components](#4). For information about interactive UI components like buttons and scrollbars, see the respective component documentation.

---

## System Architecture

The UI System is organized around three main component types that work together to create user interfaces:

```mermaid
graph TB
    subgraph "UI Component Hierarchy"
        Screen["ScreenComponent<br/>UI Container"]
        Element["ElementComponent<br/>Core UI Element"]
        Sprite["SpriteComponent<br/>2D Sprite Rendering"]
    end
    
    subgraph "Element Types"
        Group["ELEMENTTYPE_GROUP<br/>Layout Container"]
        Image["ELEMENTTYPE_IMAGE<br/>Image Rendering"]
        Text["ELEMENTTYPE_TEXT<br/>Text Rendering"]
    end
    
    subgraph "Rendering Implementations"
        ImageElement["ImageElement<br/>src/framework/components/element/image-element.js"]
        TextElement["TextElement<br/>src/framework/components/element/text-element.js"]
        ImageRenderable["ImageRenderable<br/>Mesh + Material"]
    end
    
    subgraph "Systems"
        ElementSystem["ElementComponentSystem<br/>src/framework/components/element/system.js"]
        ScreenSystem["ScreenComponentSystem<br/>src/framework/components/screen/system.js"]
        SpriteSystem["SpriteComponentSystem<br/>src/framework/components/sprite/system.js"]
    end
    
    Screen --> Element
    Element --> Group
    Element --> Image
    Element --> Text
    
    Image --> ImageElement
    Text --> TextElement
    ImageElement --> ImageRenderable
    
    ElementSystem -.manages.-> Element
    ScreenSystem -.manages.-> Screen
    SpriteSystem -.manages.-> Sprite
    
    ImageRenderable -.uses.-> Materials["StandardMaterial<br/>UI Shaders"]
```

**Sources:** [src/framework/components/element/component.js:1-89](), [src/framework/components/element/system.js:1-40](), [src/framework/components/screen/component.js:1-56]()

---

## ScreenComponent

The ScreenComponent defines a rectangular area where UI elements are rendered. It acts as the root container for UI hierarchies and controls whether elements render in screen space (2D overlay) or world space (3D).

### Screen Space vs World Space

```mermaid
graph LR
    subgraph "Screen Space (2D)"
        SS["screenSpace: true"]
        SS --> Resolution["Uses device resolution"]
        SS --> DepthTest["depthTest: false"]
        SS --> Priority["priority for ordering"]
    end
    
    subgraph "World Space (3D)"
        WS["screenSpace: false"]
        WS --> Custom["Custom resolution"]
        WS --> Depth["depthTest: true"]
        WS --> Transform["Uses 3D transform"]
    end
```

**Key Properties:**
- `screenSpace` - Boolean determining 2D overlay vs 3D rendering
- `resolution` - Width and height in pixels (auto-set for screen space)
- `referenceResolution` - Design resolution for scaling calculations
- `scaleMode` - How to scale UI (NONE or BLEND)
- `scaleBlend` - Blend between width and height scaling (0-1)
- `priority` - Render order for screen space screens (0-127)

**Sources:** [src/framework/components/screen/component.js:56-383](), [src/framework/components/screen/system.js:19-160]()

### Scale Calculation

The screen scale is computed using logarithmic blending between width and height ratios:

```mermaid
graph TD
    Actual["Actual Resolution<br/>device.width × device.height"]
    Reference["Reference Resolution<br/>referenceResolution"]
    
    Actual --> ScaleX["scaleX = log2(width/refWidth)"]
    Actual --> ScaleY["scaleY = log2(height/refHeight)"]
    
    ScaleX --> Blend["blend = scaleX × (1-scaleBlend)<br/>+ scaleY × scaleBlend"]
    ScaleY --> Blend
    
    Blend --> Final["scale = 2^blend"]
```

**Sources:** [src/framework/components/screen/component.js:154-165]()

---

## ElementComponent

The ElementComponent is the core building block for UI. It can be one of three types: GROUP (container), IMAGE (textured quad), or TEXT (rendered text).

### Element Type System

```mermaid
graph TB
    EC["ElementComponent"]
    
    EC --> SetType["set type(value)"]
    
    SetType --> CheckGroup{value === GROUP?}
    SetType --> CheckImage{value === IMAGE?}
    SetType --> CheckText{value === TEXT?}
    
    CheckGroup -->|Yes| NoImpl["No implementation<br/>Pure container"]
    CheckImage -->|Yes| CreateImage["new ImageElement(this)<br/>this._image"]
    CheckText -->|Yes| CreateText["new TextElement(this)<br/>this._text"]
    
    CreateImage --> DestroyOld["Destroy old _text<br/>if exists"]
    CreateText --> DestroyOld2["Destroy old _image<br/>if exists"]
```

**Sources:** [src/framework/components/element/component.js:950-978]()

### Coordinate Systems

Elements use multiple coordinate systems for positioning and rendering:

| Coordinate System | Description | Properties |
|------------------|-------------|------------|
| **Local** | Element's position relative to parent | `entity.localPosition` |
| **Anchor** | Attachment point to parent (0-1 normalized) | `anchor` (Vec4: left, bottom, right, top) |
| **Pivot** | Element's origin point (0-1 normalized) | `pivot` (Vec2: x, y) |
| **Margin** | Distance from anchor edges | `margin` (Vec4: left, bottom, right, top) |
| **Screen** | Position in screen space coordinates | `screenCorners` |
| **Canvas** | Position in canvas pixel coordinates | `canvasCorners` |
| **World** | Position in 3D world space | `worldCorners` |

**Sources:** [src/framework/components/element/component.js:254-333](), [src/framework/components/element/component.js:446-475]()

### Anchor System

Anchors determine how an element attaches to its parent:

```mermaid
graph TD
    Anchor["anchor: Vec4(left, bottom, right, top)"]
    
    Anchor --> Split{Split anchors?}
    
    Split -->|"left ≠ right<br/>OR bottom ≠ top"| Stretch["Element stretches<br/>with parent"]
    Split -->|"Uniform anchors"| Fixed["Fixed size<br/>uses width/height"]
    
    Stretch --> Margin["margin defines<br/>distance from edges"]
    Fixed --> WH["width/height<br/>define size"]
    
    Margin --> Example1["anchor: [0,0,1,1]<br/>margin: [10,10,10,10]<br/>= 10px from all edges"]
    WH --> Example2["anchor: [0.5,0.5,0.5,0.5]<br/>width: 100, height: 50<br/>= centered, fixed size"]
```

**Sources:** [src/framework/components/element/component.js:431-476](), [src/framework/components/element/component.js:402-412]()

---

## Text Rendering

The TextElement class handles text rendering with support for bitmap and MSDF (multi-channel signed distance field) fonts.

### Text Rendering Pipeline

```mermaid
graph TD
    SetText["setText(text)"]
    
    SetText --> Unicode["Unicode conversion<br/>if unicodeConverter enabled"]
    Unicode --> Normalize["String normalization<br/>text.normalize('NFC')"]
    Normalize --> Symbols["Extract symbols<br/>string.getSymbols()"]
    
    Symbols --> Markup{enableMarkup?}
    
    Markup -->|Yes| ParseMarkup["Markup.evaluate()<br/>Extract tags + colors"]
    Markup -->|No| NoMarkup["symbols as-is"]
    
    ParseMarkup --> RTL{rtlReorder?}
    NoMarkup --> RTL
    
    RTL -->|Yes| Reorder["Reorder for RTL<br/>using bidi algorithm"]
    RTL -->|No| LTR["Keep LTR order"]
    
    Reorder --> BuildMesh["_updateText()<br/>Build mesh geometry"]
    LTR --> BuildMesh
    
    BuildMesh --> VertexData["Positions, UVs, Colors<br/>Normals, Indices"]
    VertexData --> MeshInstance["Create/Update<br/>MeshInstance"]
```

**Sources:** [src/framework/components/element/text-element.js:315-726]()

### Text Mesh Structure

Each character is rendered as a quad with custom vertex attributes:

```mermaid
graph LR
    subgraph "Vertex Attributes"
        Pos["POSITION<br/>3 floats"]
        Norm["NORMAL<br/>3 floats"]
        UV["TEXCOORD0<br/>2 floats"]
        Color["COLOR<br/>4 bytes"]
        Outline["ATTR8 (outline)<br/>3 floats"]
        Shadow["ATTR9 (shadow)<br/>3 floats"]
    end
    
    subgraph "Per-Character Data"
        Glyph["Font glyph data"]
        Glyph --> Position["x,y offset<br/>width, height"]
        Glyph --> TexCoords["UV coordinates<br/>in font atlas"]
        
        Position --> Pos
        TexCoords --> UV
    end
    
    subgraph "Markup Support"
        Tags["Markup tags"]
        Tags --> ColorPalette["Color palette<br/>per-symbol indices"]
        Tags --> OutlinePalette["Outline palette<br/>color + thickness"]
        Tags --> ShadowPalette["Shadow palette<br/>color + offset"]
        
        ColorPalette --> Color
        OutlinePalette --> Outline
        ShadowPalette --> Shadow
    end
```

**Sources:** [src/framework/components/element/text-element.js:23-71](), [src/framework/components/element/text-element.js:387-593]()

### Font Types

| Font Type | Description | Shader | Advantages |
|-----------|-------------|--------|------------|
| **FONT_BITMAP** | Rasterized bitmap font | Uses emissiveMap + opacityMap | Simple, fast |
| **FONT_MSDF** | Multi-channel signed distance field | Uses msdfMap | Scalable, crisp at any size |

**Sources:** [src/framework/components/element/text-element.js:755-774](), [src/framework/components/element/system.js:338-390]()

### Text Layout Properties

```javascript
// Text wrapping and sizing
autoWidth: boolean          // Calculate width from text
autoHeight: boolean         // Calculate height from text
wrapLines: boolean          // Wrap to element width
maxLines: number            // Maximum lines (-1 = unlimited)

// Font sizing
fontSize: number            // Font size in pixels
minFontSize: number         // Minimum for auto-fitting
maxFontSize: number         // Maximum for auto-fitting
autoFitWidth: boolean       // Auto-size font to fit width
autoFitHeight: boolean      // Auto-size font to fit height

// Spacing and alignment
spacing: number             // Character spacing multiplier
lineHeight: number          // Line height in pixels
alignment: Vec2             // Horizontal/vertical (0-1)
```

**Sources:** [src/framework/components/element/text-element.js:148-168](), [src/framework/components/element/component.js:1143-1254]()

---

## Image Rendering

The ImageElement class renders textured quads with support for 9-slicing and tiling.

### Image Rendering Architecture

```mermaid
graph TB
    IE["ImageElement"]
    
    IE --> Renderable["ImageRenderable"]
    
    Renderable --> Model["Model<br/>Contains meshes"]
    Renderable --> Node["GraphNode<br/>Transform node"]
    Renderable --> MeshInst["MeshInstance<br/>Primary render"]
    Renderable --> UnmaskMI["unmaskMeshInstance<br/>For masking"]
    
    Model --> Entity["Added to entity<br/>as child"]
    
    IE --> Assets["Asset References"]
    Assets --> TexAsset["textureAsset"]
    Assets --> MatAsset["materialAsset"]
    Assets --> SpriteAsset["spriteAsset"]
    
    IE --> Mesh["Mesh Creation"]
    Mesh --> Simple["Simple quad<br/>4 vertices, tristrip"]
    Mesh --> NineSlice["9-slice mesh<br/>from sprite"]
    
    Mesh --> Update["_updateMesh()"]
    Update --> FitMode["Apply fit mode<br/>STRETCH/CONTAIN/COVER"]
```

**Sources:** [src/framework/components/element/image-element.js:41-274](), [src/framework/components/element/image-element.js:276-365]()

### 9-Slicing System

9-slicing divides an image into 9 regions that scale independently, preserving corner and edge appearance:

```mermaid
graph TD
    subgraph "9-Slice Regions"
        TL["Top-Left<br/>(no scale)"]
        T["Top<br/>(scale X)"]
        TR["Top-Right<br/>(no scale)"]
        L["Left<br/>(scale Y)"]
        C["Center<br/>(scale X,Y)"]
        R["Right<br/>(scale Y)"]
        BL["Bottom-Left<br/>(no scale)"]
        B["Bottom<br/>(scale X)"]
        BR["Bottom-Right<br/>(no scale)"]
    end
    
    Frame["Sprite Frame"]
    Frame --> Border["border: Vec4<br/>left,bottom,right,top<br/>in pixels"]
    Border --> Inner["innerOffset<br/>normalized border"]
    Border --> Outer["outerScale<br/>target size"]
    
    Inner --> Shader["Shader parameters"]
    Outer --> Shader
    
    Shader --> Material["9-slice material<br/>nineSlicedMode"]
```

**Sources:** [src/framework/components/element/image-element.js:506-563]()

### Render Modes

| Mode | Description | Usage |
|------|-------------|-------|
| **SPRITE_RENDERMODE_SIMPLE** | Single quad with texture | Basic images, icons |
| **SPRITE_RENDERMODE_SLICED** | 9-slice with stretched regions | UI panels, buttons |
| **SPRITE_RENDERMODE_TILED** | 9-slice with tiled regions | Repeating backgrounds |

**Sources:** [src/framework/components/element/image-element.js:406-408]()

### Image Mesh Creation

```mermaid
graph TD
    Create["_createMesh()"]
    
    Create --> VertexFormat["VertexFormat<br/>POSITION, NORMAL, TEXCOORD0"]
    
    VertexFormat --> VertexBuffer["VertexBuffer<br/>4 vertices, tristrip"]
    
    VertexBuffer --> Vertices["Vertex data:<br/>- positions (pivot-adjusted)<br/>- normals (0,0,-1)<br/>- UVs (from rect)"]
    
    Vertices --> Mesh["new Mesh(device)"]
    
    Mesh --> Primitive["primitive[0]:<br/>type: TRISTRIP<br/>base: 0, count: 4<br/>indexed: false"]
    
    Primitive --> AABB["AABB from corners"]
```

**Sources:** [src/framework/components/element/image-element.js:428-479]()

### Fit Modes

```mermaid
graph TD
    FitMode{fitMode}
    
    FitMode -->|FITMODE_STRETCH| Stretch["Use element size<br/>as-is"]
    FitMode -->|FITMODE_CONTAIN| Contain["Scale to fit inside<br/>preserve aspect ratio"]
    FitMode -->|FITMODE_COVER| Cover["Scale to cover<br/>preserve aspect ratio"]
    
    Contain --> CheckRatio{"actual ratio<br/>> target ratio?"}
    CheckRatio -->|Yes| UseHeight["width = height × aspect"]
    CheckRatio -->|No| UseWidth["height = width / aspect"]
    
    Cover --> CheckRatio2{"actual ratio<br/>< target ratio?"}
    CheckRatio2 -->|Yes| UseHeight2["width = height × aspect"]
    CheckRatio2 -->|No| UseWidth2["height = width / aspect"]
```

**Sources:** [src/framework/components/element/image-element.js:486-497]()

---

## Sprite Rendering

The SpriteComponent provides 2D sprite rendering with animation support. While related to the UI system, it can also be used in world space for 2D game objects.

### Sprite Animation System

```mermaid
graph TB
    SC["SpriteComponent"]
    
    SC --> Type{type}
    
    Type -->|SIMPLE| Simple["Single frame<br/>spriteAsset property"]
    Type -->|ANIMATED| Animated["Animation clips<br/>clips dictionary"]
    
    Simple --> DefaultClip["_defaultClip<br/>SpriteAnimationClip"]
    
    Animated --> ClipDict["clips: Object<string, Clip>"]
    ClipDict --> Clip1["Clip: name, fps, loop"]
    ClipDict --> Clip2["Clip: spriteAsset"]
    
    Clip1 --> Current["_currentClip"]
    Current --> Update["_update(dt)<br/>Advance frame"]
    
    Update --> Events["Events:<br/>play, pause, resume<br/>stop, end, loop"]
```

**Sources:** [src/framework/components/sprite/component.js:40-204](), [src/framework/components/sprite/sprite-animation-clip.js:1-100]()

### Sprite vs Element Comparison

| Feature | SpriteComponent | ElementComponent (IMAGE) |
|---------|-----------------|--------------------------|
| **Anchoring** | No | Yes (parent-relative) |
| **Screen Space** | Can use layers | Via ScreenComponent |
| **Animation** | Built-in clips | Manual frame changes |
| **9-Slicing** | Yes | Yes |
| **Batching** | Yes | Yes |
| **Input Events** | No | Yes (via useInput) |

**Sources:** [src/framework/components/sprite/component.js:139-204](), [src/framework/components/element/component.js:89-334]()

---

## Materials and Shaders

The UI System uses specialized StandardMaterial configurations for rendering.

### Material Types

```mermaid
graph TB
    ElementSystem["ElementComponentSystem"]
    
    ElementSystem --> ImageMats["Image Materials"]
    ElementSystem --> TextMats["Text Materials"]
    
    subgraph "Image Material Variants"
        ImageMats --> DefaultImg["defaultImageMaterial"]
        ImageMats --> ScreenImg["defaultScreenSpaceImageMaterial"]
        ImageMats --> Mask["defaultImageMaskMaterial"]
        ImageMats --> Slice9["default9SlicedMaterial"]
        ImageMats --> Tile9["default9TiledMaterial"]
    end
    
    subgraph "Text Material Variants"
        TextMats --> BitmapText["Bitmap font material"]
        TextMats --> MsdfText["MSDF font material"]
        TextMats --> ScreenText["Screen space variants"]
    end
    
    subgraph "Material Properties"
        Props["Common properties:"]
        Props --> Emissive["emissive: (1,1,1)<br/>for color tinting"]
        Props --> Blend["blendType: PREMULTIPLIED"]
        Props --> Lighting["useLighting: false"]
        Props --> Depth["depthWrite: false"]
    end
```

**Sources:** [src/framework/components/element/system.js:59-76](), [src/framework/components/element/system.js:338-408]()

### Material Creation Logic

```javascript
// Image element material selection
getImageElementMaterial(screenSpace, mask, nineSliced, nineSliceTiled)
    if (screenSpace)
        if (mask)
            return nineSliced ? screenSpaceMask9Sliced :
                   nineSliceTiled ? screenSpaceMask9Tiled :
                   screenSpaceMask
        else
            return nineSliced ? screenSpace9Sliced :
                   nineSliceTiled ? screenSpace9Tiled :
                   screenSpaceImage
    else
        if (mask)
            return nineSliced ? mask9Sliced :
                   nineSliceTiled ? mask9Tiled :
                   maskMaterial
        else
            return nineSliced ? image9Sliced :
                   nineSliceTiled ? image9Tiled :
                   defaultImageMaterial
```

**Sources:** [src/framework/components/element/system.js:410-539]()

### Shader Parameters

| Element Type | Key Parameters | Purpose |
|--------------|----------------|---------|
| **Image** | `material_emissive` | RGB color tint |
| | `material_opacity` | Alpha transparency |
| | `texture_emissiveMap` | Main texture |
| | `texture_opacityMap` | Alpha texture |
| | `innerOffset` | 9-slice inner borders |
| | `outerScale` | 9-slice outer size |
| | `atlasRect` | Sprite atlas UV rect |
| **Text** | `material_emissive` | Text color |
| | `material_opacity` | Text alpha |
| | `font_sdfIntensity` | MSDF intensity |
| | `font_pxrange` | MSDF pixel range |
| | `outline_color` | Outline color |
| | `outline_thickness` | Outline thickness |
| | `shadow_color` | Shadow color |
| | `shadow_offset` | Shadow offset |

**Sources:** [src/framework/components/element/image-element.js:26-32](), [src/framework/components/element/text-element.js:26-32]()

---

## Draw Order and Rendering

UI elements are rendered in a specific order determined by their position in the hierarchy and explicit draw order values.

### Draw Order Calculation

```mermaid
graph TD
    DrawOrder["drawOrder calculation"]
    
    DrawOrder --> Priority["Screen priority<br/>(top 8 bits)"]
    DrawOrder --> Hierarchy["Hierarchy position<br/>(bottom 24 bits)"]
    
    Priority --> Shift["priority << 24"]
    Hierarchy --> Sync["syncDrawOrder()"]
    
    Sync --> Traverse["Depth-first traversal<br/>of entity hierarchy"]
    Traverse --> Increment["Increment counter<br/>for each element"]
    
    Shift --> Combine["drawOrder =<br/>(priority << 24) + order"]
    Increment --> Combine
    
    Combine --> MeshInstance["Set on MeshInstance"]
```

**Sources:** [src/framework/components/element/component.js:619-642](), [src/framework/components/screen/component.js:90-133]()

### Draw Order Sync Process

```mermaid
sequenceDiagram
    participant User
    participant Screen
    participant Queue
    participant System
    
    User->>Screen: syncDrawOrder()
    Screen->>Queue: queueDrawOrderSync()
    
    Note over Queue: First queued sync<br/>attaches prerender listener
    
    Queue->>System: app.once('prerender')
    
    Note over System: Before rendering
    
    System->>Queue: processDrawOrderSyncQueue()
    Queue->>Screen: _processDrawOrderSync()
    Screen->>Screen: _recurseDrawOrderSync(entity)
    
    loop For each child
        Screen->>Screen: Set element.drawOrder
        Screen->>Screen: Set particlesystem.drawOrder
    end
    
    Screen->>Screen: fire('syncdraworder')
```

**Sources:** [src/framework/components/screen/component.js:95-133](), [src/framework/components/screen/system.js:132-155]()

---

## Input Handling

Elements can receive mouse and touch input events when `useInput` is enabled.

### Input Event System

```mermaid
graph TB
    Element["ElementComponent<br/>useInput: true"]
    
    Element --> ElementInput["app.elementInput<br/>ElementInput system"]
    
    ElementInput --> Events["Events fired:"]
    
    Events --> Mouse["Mouse events:<br/>mousedown, mouseup<br/>mouseenter, mouseleave<br/>mousemove, mousewheel<br/>click"]
    
    Events --> Touch["Touch events:<br/>touchstart, touchend<br/>touchmove, touchcancel"]
    
    Mouse --> Handlers["Event handlers<br/>receive ElementMouseEvent"]
    Touch --> Handlers2["Event handlers<br/>receive ElementTouchEvent"]
```

**Sources:** [src/framework/components/element/component.js:91-221](), [src/framework/components/element/component.js:985-1016]()

### Input Setup

```javascript
// Enable input on an element
element.useInput = true;

// Listen for events
entity.element.on('click', (event) => {
    console.log('Clicked at', event.x, event.y);
});

entity.element.on('mouseenter', (event) => {
    // Mouse entered element bounds
});

entity.element.on('touchstart', (event) => {
    // Touch began on element
});
```

**Sources:** [src/framework/components/element/component.js:985-1007]()

---

## Masking and Stencil Operations

Elements can act as masks to clip child elements using the stencil buffer.

### Mask System

```mermaid
graph TB
    ImageElement --> Mask{mask property}
    
    Mask -->|true| EnableMask["Element becomes mask"]
    Mask -->|false| NoMask["Normal rendering"]
    
    EnableMask --> StencilRef["Assign _maskRef<br/>(increments per mask)"]
    
    StencilRef --> MaskMaterial["Use mask material<br/>Writes to stencil"]
    
    MaskMaterial --> StencilParams["StencilParameters:<br/>- alphaTest: 1<br/>- color writes: false<br/>- func: ALWAYS<br/>- op: INCREMENT"]
    
    StencilRef --> Children["Child elements"]
    Children --> ChildStencil["StencilParameters:<br/>- func: EQUAL<br/>- ref: parent _maskRef"]
    
    EnableMask --> Unmask["unmaskMeshInstance"]
    Unmask --> UnmaskDraw["Rendered after children<br/>Decrements stencil"]
```

**Sources:** [src/framework/components/element/image-element.js:95-133](), [src/framework/components/element/component.js:6-10]()

### Masking Implementation

```javascript
// Create a mask element
imageElement.mask = true;

// Mask material setup
material.alphaTest = 1;           // Only render opaque pixels
material.redWrite = false;        // Don't write color
material.greenWrite = false;
material.blueWrite = false;
material.alphaWrite = false;
material.stencilFront = new StencilParameters({
    func: FUNC_ALWAYS,            // Always pass test
    ref: maskRef,                 // Stencil reference value
    zfail: STENCILOP_INCREMENT    // Increment on render
});

// Child elements test against mask
childMaterial.stencilFront = new StencilParameters({
    func: FUNC_EQUAL,             // Pass if equal to ref
    ref: maskRef                  // Match parent's ref
});

// Unmask mesh decrements after children
unmaskStencil.zfail = STENCILOP_DECREMENT;
```

**Sources:** [src/framework/components/element/image-element.js:671-678](), [src/framework/components/element/component.js:6-10]()

---

## Performance Considerations

### Batching

Elements can be grouped into batches to reduce draw calls:

```javascript
element.batchGroupId = 1;  // Assign to batch group

// Elements with same material and batch group
// are automatically batched together
```

**Sources:** [src/framework/components/element/component.js:482-514](), [src/framework/components/sprite/component.js:567-587]()

### Culling

Screen space elements support frustum culling and screen-space culling:

```javascript
// Enable culling for screen space
screen.cull = true;

// Elements check visibility per camera
element._isScreenCulled();  // Returns true if screen.cull enabled
element.isVisibleForCamera(camera);  // Custom visibility check
```

**Sources:** [src/framework/components/screen/component.js:82-83](), [src/framework/components/element/image-element.js:217-235]()

### Text Optimization

- Text meshes are only rebuilt when text or formatting changes
- Multiple textures are used when characters exceed atlas capacity
- Mesh info is cached and reused where possible

**Sources:** [src/framework/components/element/text-element.js:599-726]()

---

## Integration with Other Systems

### Layer System

UI elements are assigned to layers for rendering control:

```javascript
element.layers = [LAYERID_UI];  // Default UI layer
sprite.layers = [LAYERID_WORLD];  // World layer for sprites
```

**Sources:** [src/framework/components/element/component.js:321-323](), [src/framework/components/element/component.js:677-703]()

### Asset System

UI components reference assets that are loaded asynchronously:

```javascript
// Font asset for text
element.fontAsset = fontAssetId;

// Texture asset for images  
element.textureAsset = textureAssetId;

// Sprite asset for images/sprites
element.spriteAsset = spriteAssetId;
sprite.spriteAsset = spriteAssetId;

// Material asset for custom materials
element.materialAsset = materialAssetId;
```

**Sources:** [src/framework/components/element/text-element.js:136-141](), [src/framework/components/element/image-element.js:283-300]()

### Localization

Text elements integrate with the i18n system:

```javascript
// Set localization key
element.key = 'ui.welcome_message';

// System automatically updates text when locale changes
this._system.app.i18n.on('locale:set', this._onLocaleSet, this);
```

**Sources:** [src/framework/components/element/text-element.js:217-220](), [src/framework/components/element/text-element.js:288-312]()

---

# Page: Screen and Element Components

# Screen and Element Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/element/component.js
- src/framework/components/element/image-element.js
- src/framework/components/element/system.js
- src/framework/components/element/text-element.js
- src/framework/components/screen/component.js
- src/framework/components/screen/system.js
- src/framework/components/sprite/component.js
- src/framework/components/sprite/sprite-animation-clip.js
- src/framework/components/sprite/system.js
- src/framework/parsers/material/json-standard-material.js
- src/scene/materials/standard-material-validator.js
- src/scene/sprite.js
- src/scene/texture-atlas.js

</details>



This document describes the core UI system in PlayCanvas Engine, consisting of `ScreenComponent` (UI containers) and `ElementComponent` (UI elements). The system supports both 2D screen-space and 3D world-space user interfaces with flexible anchoring and layout capabilities.

The `ElementComponent` has three types:
- **Group** - Container element for organizing UI hierarchies
- **Image** - Renders textures and sprites with 9-slicing support
- **Text** - Renders text strings with bitmap or MSDF fonts

For detailed text and image rendering, see [Text and Image Elements](#5.2). For sprite rendering (separate from the element system), see [Sprite Component](#5.3).

---

## Architecture Overview

The UI system consists of two primary components that work together to define and render user interfaces:

```mermaid
graph TB
    subgraph "UI System Architecture"
        SCREEN["ScreenComponent"]
        ELEMENT["ElementComponent"]
        SCREEN_SYS["ScreenComponentSystem"]
        ELEMENT_SYS["ElementComponentSystem"]
    end
    
    subgraph "Element Types"
        GROUP["ELEMENTTYPE_GROUP"]
        IMAGE["ELEMENTTYPE_IMAGE"]
        TEXT["ELEMENTTYPE_TEXT"]
    end
    
    subgraph "Element Type Implementations"
        IMAGE_ELEM["ImageElement"]
        TEXT_ELEM["TextElement"]
    end
    
    subgraph "Rendering"
        IMG_RENDERABLE["ImageRenderable"]
        TEXT_MODEL["Model + MeshInstance"]
        MATERIALS["Material System"]
    end
    
    SCREEN_SYS --> SCREEN
    ELEMENT_SYS --> ELEMENT
    
    SCREEN --> ELEMENT
    
    ELEMENT --> GROUP
    ELEMENT --> IMAGE
    ELEMENT --> TEXT
    
    IMAGE --> IMAGE_ELEM
    TEXT --> TEXT_ELEM
    
    IMAGE_ELEM --> IMG_RENDERABLE
    TEXT_ELEM --> TEXT_MODEL
    
    IMG_RENDERABLE --> MATERIALS
    TEXT_MODEL --> MATERIALS
```

**Sources:** [src/framework/components/screen/component.js:1-386](), [src/framework/components/element/component.js:1-2300](), [src/framework/components/element/image-element.js:1-1300](), [src/framework/components/element/text-element.js:1-1900]()

---

## ScreenComponent

The `ScreenComponent` defines a rectangular area that serves as the root of a UI hierarchy. It establishes the coordinate system and manages rendering priority for all child `ElementComponent`s.

### Screen Space vs World Space

```mermaid
graph LR
    subgraph "Screen Space screenSpace=true"
        SS_SCREEN["ScreenComponent"]
        SS_RES["resolution = GraphicsDevice size"]
        SS_DEPTH["depthTest = false"]
        SS_LAYER["LAYER_HUD"]
        
        SS_SCREEN --> SS_RES
        SS_SCREEN --> SS_DEPTH
        SS_SCREEN --> SS_LAYER
    end
    
    subgraph "World Space screenSpace=false"
        WS_SCREEN["ScreenComponent"]
        WS_RES["resolution = user defined"]
        WS_DEPTH["depthTest = true"]
        WS_LAYER["LAYER_WORLD"]
        
        WS_SCREEN --> WS_RES
        WS_SCREEN --> WS_DEPTH
        WS_SCREEN --> WS_LAYER
    end
```

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `screenSpace` | boolean | If true, renders UI in 2D screen space. If false, renders in 3D world space. |
| `resolution` | Vec2 | Width and height of the screen. Auto-set to canvas size in screen space mode. |
| `referenceResolution` | Vec2 | Design resolution for scaling calculations (only used with `SCALEMODE_BLEND`). |
| `scaleMode` | string | Either `SCALEMODE_NONE` or `SCALEMODE_BLEND` to control resolution scaling. |
| `scaleBlend` | number | Value 0-1 controlling blend between width-based and height-based scaling. |
| `priority` | number | Integer 0-127 determining render order between multiple screens. |

**Sources:** [src/framework/components/screen/component.js:56-383](), [src/framework/components/screen/system.js:1-160]()

### Resolution and Scaling

The `ScreenComponent` calculates a `scale` value used to adapt UI to different resolutions:

```mermaid
graph TB
    MODE_CHECK{"scaleMode == SCALEMODE_BLEND?"}
    
    MODE_CHECK -->|Yes| CALC_SCALE["Calculate scale using log-based formula:<br/>lx = log2(resolution.x / referenceResolution.x)<br/>ly = log2(resolution.y / referenceResolution.y)<br/>scale = 2^(lx*(1-scaleBlend) + ly*scaleBlend)"]
    MODE_CHECK -->|No| NO_SCALE["scale = 1"]
    
    CALC_SCALE --> PROJ["Update _screenMatrix projection"]
    NO_SCALE --> PROJ
    
    PROJ --> CHILDREN["Notify child elements of resolution change"]
```

The scale calculation at [src/framework/components/screen/component.js:158-165]() uses logarithmic interpolation to provide smooth scaling between width-based and height-based approaches.

**Sources:** [src/framework/components/screen/component.js:154-165](), [src/framework/components/screen/component.js:135-152]()

### Draw Order Management

The `ScreenComponent` manages draw order synchronization for all child `ElementComponent`s through a queued system:

```mermaid
sequenceDiagram
    participant User
    participant ScreenComponent
    participant ScreenComponentSystem
    participant ElementComponents
    
    User->>ScreenComponent: syncDrawOrder()
    ScreenComponent->>ScreenComponentSystem: queueDrawOrderSync(guid, callback, scope)
    Note over ScreenComponentSystem: First sync this frame?
    ScreenComponentSystem->>ScreenComponentSystem: app.once('prerender', processDrawOrderSyncQueue)
    Note over ScreenComponentSystem: Before render...
    ScreenComponentSystem->>ScreenComponent: _processDrawOrderSync()
    ScreenComponent->>ElementComponents: Recursively set drawOrder
    Note over ElementComponents: drawOrder = hierarchical index
    ScreenComponent->>ScreenComponent: fire('syncdraworder')
```

The priority value (0-127) is stored in the top 8 bits of each element's `drawOrder` property at [src/framework/components/element/component.js:631]().

**Sources:** [src/framework/components/screen/component.js:95-133](), [src/framework/components/screen/system.js:132-155]()

---

## ElementComponent

The `ElementComponent` is the fundamental building block for UI. It can render images, text, or serve as a container group for layout purposes.

### Element Types

```mermaid
graph TB
    ELEMENT["ElementComponent"]
    
    ELEMENT -->|type = ELEMENTTYPE_GROUP| GROUP["Group Element<br/>Container for layout<br/>No visual representation"]
    ELEMENT -->|type = ELEMENTTYPE_IMAGE| IMAGE["Image Element<br/>Renders textures/sprites<br/>Supports 9-slicing"]
    ELEMENT -->|type = ELEMENTTYPE_TEXT| TEXT["Text Element<br/>Renders text strings<br/>Supports bitmap/MSDF fonts"]
    
    GROUP --> GROUP_USE["Used by:<br/>- LayoutGroupComponent<br/>- ScrollViewComponent<br/>- Organizational hierarchy"]
    
    IMAGE --> IMG_IMPL["ImageElement instance<br/>_image property"]
    TEXT --> TXT_IMPL["TextElement instance<br/>_text property"]
    
    IMG_IMPL --> IMG_RENDER["ImageRenderable<br/>Model with MeshInstance"]
    TXT_IMPL --> TXT_RENDER["Model with mesh per font texture"]
```

Type assignment occurs at [src/framework/components/element/component.js:950-968]() and creates/destroys the appropriate sub-element.

**Sources:** [src/framework/components/element/component.js:40-88](), [src/framework/components/element/component.js:950-978]()

### Positioning System

Elements use a flexible positioning system based on **anchors**, **pivots**, and **margins**:

#### Anchors

The `anchor` property (Vec4) defines which edges of the parent the element's edges are anchored to. Values are normalized 0-1 coordinates:

```mermaid
graph TB
    ANCHOR["anchor = Vec4(left, bottom, right, top)"]
    
    ANCHOR --> SIMPLE["Simple Anchor:<br/>left == right && bottom == top<br/>Element positioned at a point"]
    ANCHOR --> SPLIT_H["Split Horizontal:<br/>left != right<br/>Element stretches horizontally"]
    ANCHOR --> SPLIT_V["Split Vertical:<br/>bottom != top<br/>Element stretches vertically"]
    ANCHOR --> SPLIT_BOTH["Split Both:<br/>left != right && bottom != top<br/>Element fills parent area"]
    
    SIMPLE --> SIZE1["Uses width/height properties"]
    SPLIT_H --> SIZE2["Width from margin.x and margin.z"]
    SPLIT_V --> SIZE3["Height from margin.y and margin.w"]
    SPLIT_BOTH --> SIZE4["Both dimensions from margins"]
```

Anchor calculations occur at [src/framework/components/element/component.js:446-466]() and use helper properties like `_hasSplitAnchorsX` at [src/framework/components/element/component.js:402-412]().

#### Pivot

The `pivot` property (Vec2) defines the element's origin point for positioning, rotation, and scaling:

```
pivot = Vec2(0, 0)     // Bottom-left
pivot = Vec2(0.5, 0.5) // Center (default)
pivot = Vec2(1, 1)     // Top-right
```

The pivot affects mesh positioning at [src/framework/components/element/image-element.js:569-580]() for images and similar calculations for text.

#### Margins

The `margin` property (Vec4) defines distances from anchor edges:

| Property | Vec4 Component | Description |
|----------|----------------|-------------|
| `left` | margin.x | Distance from left anchor edge |
| `bottom` | margin.y | Distance from bottom anchor edge |
| `right` | margin.z | Distance from right anchor edge (negative) |
| `top` | margin.w | Distance from top anchor edge (negative) |

**Sources:** [src/framework/components/element/component.js:446-475](), [src/framework/components/element/component.js:720-760](), [src/framework/components/element/component.js:774-824]()

### Coordinate Spaces

Elements maintain coordinates in multiple spaces for different use cases:

**Coordinate Space Transformations:**
```mermaid
graph TB
    LOCAL["`**Local Space**
    entity.getLocalPosition()
    entity.getLocalRotation()
    entity.getLocalScale()`"]
    
    ANCHOR_TRANSFORM["`**Anchor Transform**
    _anchorTransform
    Applies anchor/margin/pivot`"]
    
    SCREEN["`**Screen Space**
    _screenCorners[4]
    Relative to ScreenComponent`"]
    
    CANVAS["`**Canvas Space**
    _canvasCorners[4]
    Pixel coordinates`"]
    
    WORLD["`**World Space**
    _worldCorners[4]
    3D world coordinates`"]
    
    LOCAL --> ANCHOR_TRANSFORM
    ANCHOR_TRANSFORM --> SCREEN
    SCREEN -->|"screenSpace=true"| CANVAS
    SCREEN --> WORLD
```

**Corner Properties:**

| Property | Type | Description | Dirty Flag |
|----------|------|-------------|------------|
| `screenCorners` | Vec3[4] | Corners relative to screen (bottom-left, bottom-right, top-right, top-left) | `_cornersDirty` |
| `canvasCorners` | Vec2[4] | Screen corners in canvas pixel coordinates | `_canvasCornersDirty` |
| `worldCorners` | Vec3[4] | Corners in 3D world space | `_worldCornersDirty` |

The dirty flags optimize recalculation - corners are only recomputed when the element's transform, size, or parent screen changes.

**Sources:** [src/framework/components/element/component.js:279-292](), [src/framework/components/element/component.js:593-611](), [src/framework/components/element/component.js:861-892](), [src/framework/components/element/component.js:1081-1136]()

---

## ImageElement Implementation

`ImageElement` handles rendering of textures and sprites with support for multiple render modes:

### Rendering Modes

```mermaid
graph TB
    SPRITE["sprite property"]
    
    SPRITE --> CHECK_MODE{"sprite.renderMode"}
    
    CHECK_MODE -->|SPRITE_RENDERMODE_SIMPLE| SIMPLE["Simple Mode<br/>Single quad mesh<br/>Direct texture mapping"]
    CHECK_MODE -->|SPRITE_RENDERMODE_SLICED| SLICED["9-Sliced Mode<br/>Border scales independently<br/>innerOffset/outerScale uniforms"]
    CHECK_MODE -->|SPRITE_RENDERMODE_TILED| TILED["9-Tiled Mode<br/>Border tiles texture<br/>Similar to sliced"]
    
    SIMPLE --> DEFAULT_MESH["Use _defaultMesh<br/>Created by _createMesh()"]
    SLICED --> SPRITE_MESH["Use sprite.meshes[frame]<br/>From sprite asset"]
    TILED --> SPRITE_MESH
    
    DEFAULT_MESH --> UPDATE["_updateMesh() sets vertex data"]
    SPRITE_MESH --> TRANSFORM["Set node scale/position<br/>Apply shader uniforms"]
```

The mesh selection logic is at [src/framework/components/element/image-element.js:628-651]() and 9-slice calculations at [src/framework/components/element/image-element.js:506-563]().

### ImageRenderable Structure

```mermaid
graph TB
    IMG_ELEM["ImageElement"]
    
    IMG_ELEM --> RENDERABLE["_renderable: ImageRenderable"]
    
    RENDERABLE --> MODEL["model: Model"]
    RENDERABLE --> NODE["node: GraphNode"]
    RENDERABLE --> MESH_INST["meshInstance: MeshInstance"]
    RENDERABLE --> UNMASK["unmaskMeshInstance: MeshInstance<br/>(only if mask=true)"]
    
    MODEL --> GRAPH["model.graph = node"]
    MODEL --> INSTANCES["model.meshInstances = [meshInstance, unmaskMeshInstance?]"]
    
    MESH_INST --> MESH_REF["mesh reference"]
    MESH_INST --> MATERIAL["material reference"]
    MESH_INST --> PARAMS["Material parameters:<br/>- texture_emissiveMap<br/>- texture_opacityMap<br/>- material_emissive<br/>- material_opacity"]
```

The `ImageRenderable` class is defined at [src/framework/components/element/image-element.js:41-274]() and manages the rendering objects for the image element.

### Fit Modes

Images can fit within element bounds using three modes:

| Fit Mode | Behavior |
|----------|----------|
| `FITMODE_STRETCH` | Stretch to fill element bounds exactly (default) |
| `FITMODE_CONTAIN` | Scale to fit within bounds, preserving aspect ratio |
| `FITMODE_COVER` | Scale to cover bounds, preserving aspect ratio |

Implementation at [src/framework/components/element/image-element.js:481-497]() adjusts width/height based on `_targetAspectRatio`.

**Sources:** [src/framework/components/element/image-element.js:276-689](), [src/framework/components/element/image-element.js:41-274](), [src/framework/components/element/constants.js:1-50]()

---

## TextElement Implementation

`TextElement` renders text using bitmap or MSDF (Multi-channel Signed Distance Field) fonts with advanced layout features:

### Text Rendering Pipeline

```mermaid
graph TB
    TEXT_PROP["text property"]
    
    TEXT_PROP --> I18N["Localization<br/>_i18nKey -> i18n.getText()"]
    I18N --> UNICODE["Unicode Conversion<br/>unicodeConverter function"]
    UNICODE --> SYMBOLS["Symbol Extraction<br/>string.getSymbols()"]
    SYMBOLS --> MARKUP["Markup Processing<br/>enableMarkup=true"]
    MARKUP --> RTL["RTL Reordering<br/>rtlReorder=true"]
    RTL --> LAYOUT["Text Layout<br/>_calculateLines()"]
    LAYOUT --> MESH_GEN["Mesh Generation<br/>_updateMeshes()"]
    
    LAYOUT --> WRAP["Line Wrapping<br/>wrapLines=true"]
    LAYOUT --> ALIGN["Alignment<br/>alignment Vec2"]
    LAYOUT --> AUTO_FIT["Auto Fit<br/>autoFitWidth/Height"]
    
    MESH_GEN --> MESH_INFO["MeshInfo[N]<br/>One per font texture"]
    MESH_INFO --> MODEL["Model with<br/>MeshInstance[N]"]
```

The text update flow starts at [src/framework/components/element/text-element.js:333-726]() and generates mesh data at [src/framework/components/element/text-element.js:1279-1766]().

### Font Support

Two font types are supported:

| Font Type | Description | Material |
|-----------|-------------|----------|
| `FONT_BITMAP` | Texture atlas with pre-rendered glyphs | Uses `emissiveMap` and `opacityMap` |
| `FONT_MSDF` | Multi-channel signed distance field | Uses `msdfMap` for crisp scaling |

Material selection occurs at [src/framework/components/element/text-element.js:755-773]() via `ElementComponentSystem.getTextElementMaterial()`.

### Markup System

When `enableMarkup` is true, text supports inline styling tags:

```html
<color=#FF0000>Red Text</color>
<outline color=#000000 thickness=0.5>Outlined</outline>
<shadow color=#00FF00 offsetX=2 offsetY=2>Shadow</shadow>
```

Markup parsing at [src/framework/components/element/text-element.js:352-359]() uses the `Markup` class to extract tags and build per-symbol color palettes at [src/framework/components/element/text-element.js:401-586]().

### MeshInfo Structure

Text creates one `MeshInfo` object per font texture page:

```mermaid
graph TB
    MESH_INFO["MeshInfo"]
    
    MESH_INFO --> COUNT["count: number of symbols"]
    MESH_INFO --> POSITIONS["positions: Float32Array"]
    MESH_INFO --> NORMALS["normals: Float32Array"]
    MESH_INFO --> UVS["uvs: Float32Array"]
    MESH_INFO --> COLORS["colors: Float32Array<br/>(per-symbol from markup)"]
    MESH_INFO --> OUTLINES["outlines: Float32Array<br/>(outline color/thickness)"]
    MESH_INFO --> SHADOWS["shadows: Float32Array<br/>(shadow color/offset)"]
    MESH_INFO --> INDICES["indices: Uint16Array"]
    MESH_INFO --> MESH_INST["meshInstance: MeshInstance<br/>(created mesh)"]
```

The `MeshInfo` class is at [src/framework/components/element/text-element.js:23-48]() and mesh creation at [src/framework/components/element/text-element.js:58-71]().

**Sources:** [src/framework/components/element/text-element.js:118-1900](), [src/framework/components/element/text-element.js:23-71](), [src/framework/components/element/system.js:338-389]()

---

## Material Management

The UI system uses specialized materials optimized for screen space and world space rendering:

### Material Selection

```mermaid
graph TB
    ELEMENT["Element Component"]
    
    ELEMENT -->|type=IMAGE| IMG_CHECK{"Check image properties"}
    ELEMENT -->|type=TEXT| TXT_CHECK{"Check text properties"}
    
    IMG_CHECK --> SS_CHECK1{"screenSpace?"}
    TXT_CHECK --> SS_CHECK2{"screenSpace?"}
    
    SS_CHECK1 -->|true| SS_IMG["Screen Space Image Materials"]
    SS_CHECK1 -->|false| WS_IMG["World Space Image Materials"]
    
    SS_CHECK2 -->|true| SS_TXT["Screen Space Text Materials"]
    SS_CHECK2 -->|false| WS_TXT["World Space Text Materials"]
    
    SS_IMG --> MASK_CHECK1{"mask?"}
    WS_IMG --> MASK_CHECK2{"mask?"}
    
    MASK_CHECK1 -->|true| SLICE_CHECK1{"9-sliced?"}
    MASK_CHECK1 -->|false| SLICE_CHECK2{"9-sliced?"}
    
    MASK_CHECK2 -->|true| SLICE_CHECK3{"9-sliced?"}
    MASK_CHECK2 -->|false| SLICE_CHECK4{"9-sliced?"}
    
    SS_TXT --> MSDF_CHECK{"MSDF font?"}
    WS_TXT --> MSDF_CHECK
```

Material creation is handled by `ElementComponentSystem`:
- Image materials: [src/framework/components/element/system.js:410-558]()
- Text materials: [src/framework/components/element/system.js:338-389]()

### Default Material Properties

All UI materials share common settings:

```javascript
material.useLighting = false;
material.useTonemap = false;
material.useFog = false;
material.useSkybox = false;
material.blendType = BLEND_PREMULTIPLIED;
material.depthWrite = false;
```

Screen space materials additionally set:
```javascript
material.depthTest = false;
```

**Sources:** [src/framework/components/element/system.js:338-558](), [src/framework/components/element/image-element.js:410-426](), [src/framework/components/element/text-element.js:748-774]()

### Masking with Stencil Buffer

Image elements can act as masks for other elements using the stencil buffer:

```mermaid
sequenceDiagram
    participant Parent
    participant MaskElement
    participant ChildElement
    participant StencilBuffer
    
    Parent->>MaskElement: Set mask=true
    MaskElement->>MaskElement: Create unmaskMeshInstance
    MaskElement->>StencilBuffer: Write ref value
    Note over MaskElement: meshInstance.stencilFront.ref = maskRef
    
    ChildElement->>MaskElement: _setMaskedBy(maskElement)
    ChildElement->>StencilBuffer: Test against ref
    Note over ChildElement: meshInstance.stencilFront.func = FUNC_EQUAL
    Note over ChildElement: meshInstance.stencilFront.ref = maskRef
    
    MaskElement->>StencilBuffer: Unmask at end of hierarchy
    Note over MaskElement: unmaskMeshInstance decrements ref
```

Masking implementation at [src/framework/components/element/component.js:2114-2224]() and unmask draw order calculation at [src/framework/components/element/image-element.js:162-205]().

**Sources:** [src/framework/components/element/component.js:2114-2224](), [src/framework/components/element/image-element.js:95-133](), [src/framework/components/element/image-element.js:162-205]()

---

## Input Handling

Elements can receive mouse and touch input when `useInput` is enabled:

### Input Event Flow

```mermaid
graph TB
    MOUSE_INPUT["Mouse/Touch Input"]
    
    MOUSE_INPUT --> ELEMENT_INPUT["app.elementInput<br/>ElementInput instance"]
    ELEMENT_INPUT --> RAYCAST["Raycast against<br/>element world corners"]
    
    RAYCAST --> HIT_CHECK{"Element hit?"}
    
    HIT_CHECK -->|Yes| EVENTS["Fire events on element:<br/>- mousedown<br/>- mouseup<br/>- mouseenter<br/>- mouseleave<br/>- mousemove<br/>- mousewheel<br/>- click<br/>- touchstart<br/>- touchend<br/>- touchmove<br/>- touchcancel"]
    
    HIT_CHECK -->|No| SKIP["Skip element"]
    
    EVENTS --> HANDLER["User event handlers"]
```

Input must be enabled at [src/framework/components/element/component.js:985-1006]() and registered with the `ElementInput` system.

### Input Event Properties

Events receive an `ElementMouseEvent` or `ElementTouchEvent` with properties:

| Property | Type | Description |
|----------|------|-------------|
| `element` | ElementComponent | The element that was interacted with |
| `event` | Event | Original DOM event |
| `camera` | CameraComponent | Camera used for picking |
| `worldPoint` | Vec3 | 3D world position of hit |

Event definitions at [src/framework/components/element/component.js:91-221]().

**Sources:** [src/framework/components/element/component.js:91-221](), [src/framework/components/element/component.js:985-1016]()

---

## Layer Assignment

Elements render to layers for flexible compositing:

```mermaid
graph LR
    ELEMENT["ElementComponent"]
    ELEMENT --> LAYERS["layers: number[]<br/>Array of Layer.id values"]
    
    LAYERS --> ADD["addModelToLayers()"]
    LAYERS --> REMOVE["removeModelFromLayers()"]
    
    ADD --> LAYER_COMP["LayerComposition"]
    REMOVE --> LAYER_COMP
    
    LAYER_COMP --> RENDER["Rendering pipeline"]
```

Elements default to `LAYERID_UI` layer. When layers are changed at [src/framework/components/element/component.js:677-703](), the element's models are removed from old layers and added to new layers.

**Sources:** [src/framework/components/element/component.js:677-712](), [src/framework/components/element/component.js:1841-1925]()

---

## Performance Considerations

### Batching

Elements support batching to reduce draw calls:

```mermaid
graph TB
    BATCH_GROUP["batchGroupId property"]
    
    BATCH_GROUP --> CHECK{"batchGroupId >= 0?"}
    
    CHECK -->|Yes| INSERT["app.batcher.insert()<br/>BatchGroup.ELEMENT"]
    CHECK -->|No| INDIVIDUAL["Render individually"]
    
    INSERT --> COMBINE["Batcher combines compatible<br/>elements into single draw"]
    INDIVIDUAL --> SEPARATE["Each element = separate draw"]
```

Batch group assignment at [src/framework/components/element/component.js:482-514]() registers elements with the batching system.

### Draw Order Optimization

The draw order system minimizes state changes:

1. **Screen priority** (top 8 bits): Determines screen rendering order
2. **Element draw order** (bottom 24 bits): Hierarchical depth-first order

Total draw order = `(priority << 24) + elementOrder`

This ensures elements in the same screen are sorted by hierarchy, and multiple screens are sorted by priority.

**Sources:** [src/framework/components/element/component.js:482-514](), [src/framework/components/element/component.js:619-642](), [src/framework/components/screen/component.js:95-133]()

### Culling

Screen space elements support culling to skip rendering off-screen elements:

```javascript
screen.cull = true; // Enable culling for this screen

// Elements check visibility per camera
element.isVisibleForCamera(camera) {
    // Check if element's canvas corners are within viewport
}
```

Culling implementation at [src/framework/components/element/component.js:1751-1778]() and visibility checks at [src/framework/components/element/image-element.js:217-234]().

**Sources:** [src/framework/components/element/component.js:1751-1778](), [src/framework/components/element/image-element.js:217-234](), [src/framework/components/screen/component.js:76-83]()

---

## Component Creation Example

```javascript
// Create screen-space UI
const screenEntity = new pc.Entity();
screenEntity.addComponent('screen', {
    screenSpace: true,
    scaleMode: pc.SCALEMODE_BLEND,
    scaleBlend: 0.5,
    referenceResolution: new pc.Vec2(1920, 1080)
});

// Create image element
const imageEntity = new pc.Entity();
imageEntity.addComponent('element', {
    type: pc.ELEMENTTYPE_IMAGE,
    anchor: new pc.Vec4(0.5, 0.5, 0.5, 0.5), // Center
    pivot: new pc.Vec2(0.5, 0.5),
    width: 256,
    height: 256,
    textureAsset: textureAssetId,
    useInput: true
});

// Create text element
const textEntity = new pc.Entity();
textEntity.addComponent('element', {
    type: pc.ELEMENTTYPE_TEXT,
    anchor: new pc.Vec4(0, 1, 1, 1), // Top stretch
    pivot: new pc.Vec2(0.5, 1),
    height: 64,
    text: 'Hello World',
    fontSize: 32,
    fontAsset: fontAssetId,
    color: new pc.Color(1, 1, 1)
});

// Build hierarchy
screenEntity.addChild(imageEntity);
screenEntity.addChild(textEntity);
app.root.addChild(screenEntity);
```

**Sources:** [src/framework/components/element/component.js:51-76](), [src/framework/components/screen/component.js:28-46](), [src/framework/components/element/system.js:88-268](), [src/framework/components/screen/system.js:48-77]()

---

# Page: Text and Image Elements

# Text and Image Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/element/component.js
- src/framework/components/element/image-element.js
- src/framework/components/element/system.js
- src/framework/components/element/text-element.js
- src/framework/components/screen/component.js
- src/framework/components/screen/system.js
- src/framework/components/sprite/component.js
- src/framework/components/sprite/sprite-animation-clip.js
- src/framework/components/sprite/system.js
- src/framework/parsers/material/json-standard-material.js
- src/scene/materials/standard-material-validator.js
- src/scene/sprite.js
- src/scene/texture-atlas.js

</details>



This document describes the `TextElement` and `ImageElement` classes, which implement text and image rendering for the PlayCanvas UI system. These are internal implementation classes used by `ElementComponent` to render `ELEMENTTYPE_TEXT` and `ELEMENTTYPE_IMAGE` types.

For information about the overall element component system, see [Screen and Element Components](#5.1). For layout management, see the LayoutGroup system (referenced in the table of contents).

---

## Architecture Overview

### Element Type System

The `ElementComponent` supports three types defined by the `type` property [src/framework/components/element/component.js:940-978]():

| Type | Internal Class | Purpose |
|------|---------------|---------|
| `ELEMENTTYPE_GROUP` | None | Container for layout and organization |
| `ELEMENTTYPE_TEXT` | `TextElement` | Text rendering with fonts |
| `ELEMENTTYPE_IMAGE` | `ImageElement` | Image/texture rendering with sprites |

When the `type` property is set, the component creates or destroys the corresponding internal element class [src/framework/components/element/component.js:950-969]():

```mermaid
graph TB
    subgraph "ElementComponent"
        TypeSetter["type setter"]
        Image["_image<br/>(ImageElement)"]
        Text["_text<br/>(TextElement)"]
        Group["_group<br/>(null for groups)"]
    end
    
    subgraph "Element Implementations"
        ImageElement["ImageElement<br/>src/framework/components/<br/>element/image-element.js"]
        TextElement["TextElement<br/>src/framework/components/<br/>element/text-element.js"]
    end
    
    subgraph "Rendering Resources"
        ImageRenderable["ImageRenderable<br/>Model + MeshInstance"]
        TextModel["Model<br/>+ MeshInstance(s)"]
    end
    
    TypeSetter -->|"type = IMAGE"| Image
    TypeSetter -->|"type = TEXT"| Text
    TypeSetter -->|"type = GROUP"| Group
    
    Image --> ImageElement
    Text --> TextElement
    
    ImageElement --> ImageRenderable
    TextElement --> TextModel
```

**Diagram: Element Type Architecture**

Sources: [src/framework/components/element/component.js:940-978](), [src/framework/components/element/image-element.js:276-346](), [src/framework/components/element/text-element.js:118-230]()

---

## TextElement

### Core Architecture

`TextElement` manages text rendering through a mesh-based approach. Text is converted to geometry (quads for each character) and rendered using `MeshInstance` objects [src/framework/components/element/text-element.js:118-230]().

```mermaid
graph TB
    subgraph "TextElement Class"
        TextProp["_text<br/>User text string"]
        Symbols["_symbols<br/>Array of visible symbols"]
        Font["_font<br/>Font/CanvasFont resource"]
        MeshInfo["_meshInfo<br/>Array of MeshInfo"]
    end
    
    subgraph "Font System"
        FontAsset["LocalizedAsset<br/>_fontAsset"]
        BitmapFont["Font (Bitmap)"]
        MSDFFont["Font (MSDF)"]
        CanvasFont["CanvasFont"]
    end
    
    subgraph "Mesh Generation"
        MeshInfoStruct["MeshInfo<br/>positions, uvs,<br/>colors, indices"]
        TextMesh["Mesh<br/>per font texture"]
        MeshInst["MeshInstance<br/>per font texture"]
    end
    
    subgraph "Rendering"
        Model["Model"]
        Material["StandardMaterial<br/>MSDF or Bitmap"]
    end
    
    TextProp --> Symbols
    FontAsset --> BitmapFont
    FontAsset --> MSDFFont
    FontAsset --> CanvasFont
    
    Symbols --> MeshInfoStruct
    Font --> MeshInfoStruct
    MeshInfoStruct --> TextMesh
    TextMesh --> MeshInst
    
    MeshInst --> Model
    Material --> MeshInst
```

**Diagram: TextElement Architecture**

Sources: [src/framework/components/element/text-element.js:118-230](), [src/framework/components/element/text-element.js:332-726]()

### Text Processing Pipeline

The `_updateText()` method processes text through multiple stages [src/framework/components/element/text-element.js:333-726]():

| Stage | Description | Key Code |
|-------|-------------|----------|
| Symbol Extraction | Convert text to array of unicode symbols | [text-element.js:344]() |
| Markup Evaluation | Parse and extract markup tags | [text-element.js:352-359]() |
| RTL Reordering | Apply bidirectional text algorithm | [text-element.js:362-385]() |
| Color Palette | Build per-symbol color/outline/shadow palettes | [text-element.js:401-593]() |
| Mesh Generation | Create geometry for visible characters | [text-element.js:599-726]() |

### Font Asset Management

Text elements use `LocalizedAsset` to support localization [src/framework/components/element/text-element.js:136-140]():

```mermaid
graph LR
    LocalizedAsset["LocalizedAsset<br/>_fontAsset"]
    FontLoadEvent["'load' event"]
    FontChangeEvent["'change' event"]
    FontRemoveEvent["'remove' event"]
    
    UpdateFont["_onFontLoad()<br/>_onFontChange()<br/>_onFontRemove()"]
    UpdateText["_updateText()"]
    
    LocalizedAsset --> FontLoadEvent
    LocalizedAsset --> FontChangeEvent
    LocalizedAsset --> FontRemoveEvent
    
    FontLoadEvent --> UpdateFont
    FontChangeEvent --> UpdateFont
    FontRemoveEvent --> UpdateFont
    
    UpdateFont --> UpdateText
```

**Diagram: Font Asset Event Flow**

Sources: [src/framework/components/element/text-element.js:136-140](), [src/framework/components/element/text-element.js:288-313]()

### Text Layout and Wrapping

Text layout is handled by `_updateMeshes()` which performs line breaking, alignment, and glyph positioning [src/framework/components/element/text-element.js:1462-1953]():

**Key Layout Features:**

| Feature | Implementation | Code Reference |
|---------|----------------|----------------|
| Word Wrapping | `_wrapLines` property triggers line breaking | [text-element.js:1567-1726]() |
| Auto Font Sizing | `_autoFitWidth`/`_autoFitHeight` scales font | [text-element.js:1501-1551]() |
| Max Lines | `_maxLines` limits visible lines | [text-element.js:1556-1563]() |
| Alignment | `_alignment` Vec2 for horizontal/vertical | [text-element.js:1780-1853]() |
| Line Height | `_lineHeight` and `_scaledLineHeight` | [text-element.js:159-160]() |

**Line Breaking Algorithm:**

The line breaking logic supports multiple break modes [src/framework/components/element/text-element.js:1567-1726]():

- Whitespace breaks (spaces, tabs)
- Word boundary breaks (hyphens, zero-width spaces)
- CJK character breaks (each character can break)
- Special handling for non-breaking CJK characters

Sources: [src/framework/components/element/text-element.js:73-86](), [src/framework/components/element/text-element.js:1567-1726]()

### Markup System

The markup system allows inline styling using XML-like tags [src/framework/components/element/text-element.js:352-593]():

**Supported Tags:**

| Tag | Attributes | Effect |
|-----|-----------|--------|
| `<color>` | `value="#RRGGBB"` | Per-character color tinting |
| `<outline>` | `color`, `thickness` | Per-character outline |
| `<shadow>` | `color`, `offset`, `offsetX`, `offsetY` | Per-character shadow |

The markup system builds palettes to minimize shader complexity [src/framework/components/element/text-element.js:401-593]():

```mermaid
graph TB
    subgraph "Markup Processing"
        EnableMarkup["enableMarkup = true"]
        ParseTags["Markup.evaluate()"]
        Tags["tags array<br/>per symbol"]
    end
    
    subgraph "Palette Generation"
        ColorPalette["_colorPalette<br/>RGB array"]
        OutlinePalette["_outlinePalette<br/>RGBA + thickness"]
        ShadowPalette["_shadowPalette<br/>RGBA + offset"]
    end
    
    subgraph "Symbol Indexes"
        SymbolColors["_symbolColors<br/>index per symbol"]
        SymbolOutlines["_symbolOutlineParams<br/>index per symbol"]
        SymbolShadows["_symbolShadowParams<br/>index per symbol"]
    end
    
    subgraph "Vertex Data"
        ColorAttribute["SEMANTIC_COLOR<br/>per vertex"]
        OutlineAttribute["SEMANTIC_ATTR8<br/>per vertex"]
        ShadowAttribute["SEMANTIC_ATTR9<br/>per vertex"]
    end
    
    EnableMarkup --> ParseTags
    ParseTags --> Tags
    
    Tags --> ColorPalette
    Tags --> OutlinePalette
    Tags --> ShadowPalette
    
    ColorPalette --> SymbolColors
    OutlinePalette --> SymbolOutlines
    ShadowPalette --> SymbolShadows
    
    SymbolColors --> ColorAttribute
    SymbolOutlines --> OutlineAttribute
    SymbolShadows --> ShadowAttribute
```

**Diagram: Markup Palette System**

Sources: [src/framework/components/element/text-element.js:352-593](), [src/framework/components/element/text-element.js:1856-1953]()

### Text Mesh Generation

Each font texture generates a separate `MeshInfo` structure [src/framework/components/element/text-element.js:23-48]():

```javascript
class MeshInfo {
    count: number;          // number of symbols
    quad: number;           // number of quads created
    lines: {};              // quads per line
    positions: [];          // float array
    normals: [];            // float array
    uvs: [];                // float array
    colors: [];             // float array
    indices: [];            // float array
    outlines: [];           // float array (SEMANTIC_ATTR8)
    shadows: [];            // float array (SEMANTIC_ATTR9)
    meshInstance: MeshInstance;
}
```

The mesh is created by `createTextMesh()` [src/framework/components/element/text-element.js:58-71]():

| Vertex Stream | Semantic | Components | Purpose |
|--------------|----------|------------|---------|
| Positions | `SEMANTIC_POSITION` | 3 (xyz) | Quad corners |
| Normals | `SEMANTIC_NORMAL` | 3 (xyz) | Always (0,0,-1) |
| Colors | `SEMANTIC_COLOR` | 4 (rgba) | Per-vertex color |
| UVs | `SEMANTIC_TEXCOORD0` | 2 (uv) | Font atlas coordinates |
| Outline | `SEMANTIC_ATTR8` | 3 | Outline parameters |
| Shadow | `SEMANTIC_ATTR9` | 3 | Shadow parameters |

Sources: [src/framework/components/element/text-element.js:23-71](), [src/framework/components/element/text-element.js:610-708]()

### Text Material Management

Materials are retrieved from `ElementComponentSystem` based on rendering mode [src/framework/components/element/text-element.js:755-774]():

```mermaid
graph TB
    GetMaterial["getTextElementMaterial()"]
    
    ScreenSpace{"screenSpace?"}
    MSDF{"font.type === FONT_MSDF?"}
    Markup{"enableMarkup?"}
    
    ScreenSpaceMSDF["defaultScreenSpaceTextMaterial"]
    ScreenSpaceBitmap["defaultScreenSpaceBitmapTextMaterial"]
    WorldSpaceMSDF["defaultTextMaterial"]
    WorldSpaceBitmap["defaultBitmapTextMaterial"]
    
    MarkupVariant["+ textAttibutes variant"]
    
    GetMaterial --> ScreenSpace
    ScreenSpace -->|true| MSDF
    ScreenSpace -->|false| MSDF
    
    MSDF -->|true + screenSpace| ScreenSpaceMSDF
    MSDF -->|false + screenSpace| ScreenSpaceBitmap
    MSDF -->|true + !screenSpace| WorldSpaceMSDF
    MSDF -->|false + !screenSpace| WorldSpaceBitmap
    
    ScreenSpaceMSDF --> Markup
    ScreenSpaceBitmap --> Markup
    WorldSpaceMSDF --> Markup
    WorldSpaceBitmap --> Markup
    
    Markup -->|true| MarkupVariant
```

**Diagram: Text Material Selection**

Material properties [src/framework/components/element/system.js:338-390]():

| Property | Value | Notes |
|----------|-------|-------|
| `useLighting` | false | UI doesn't use scene lighting |
| `useTonemap` | false | No tonemapping |
| `useFog` | false | No fog |
| `blendType` | `BLEND_PREMULTIPLIED` | Alpha blending |
| `depthWrite` | false | Rendered after opaque geometry |
| `depthTest` | false (screen space) | Screen space skips depth test |
| `emissiveVertexColor` | true | Uses vertex colors |

Sources: [src/framework/components/element/system.js:338-390](), [src/framework/components/element/text-element.js:755-774]()

---

## ImageElement

### Core Architecture

`ImageElement` uses an `ImageRenderable` helper class to manage rendering resources [src/framework/components/element/image-element.js:41-274]():

```mermaid
graph TB
    subgraph "ImageElement"
        Texture["_texture<br/>Texture resource"]
        Sprite["_sprite<br/>Sprite resource"]
        Material["_material<br/>Material"]
        Renderable["_renderable<br/>ImageRenderable"]
    end
    
    subgraph "ImageRenderable"
        RenderModel["model<br/>Model instance"]
        RenderNode["node<br/>GraphNode"]
        RenderMesh["mesh<br/>Mesh"]
        RenderMI["meshInstance<br/>MeshInstance"]
        UnmaskMI["unmaskMeshInstance<br/>for masking"]
    end
    
    subgraph "Asset Management"
        TextureAsset["_textureAsset<br/>Asset ID"]
        MaterialAsset["_materialAsset<br/>Asset ID"]
        SpriteAsset["_spriteAsset<br/>Asset ID"]
    end
    
    Texture --> Renderable
    Sprite --> Renderable
    Material --> Renderable
    
    Renderable --> RenderModel
    Renderable --> RenderNode
    Renderable --> RenderMesh
    RenderMesh --> RenderMI
    RenderMesh --> UnmaskMI
    
    TextureAsset -.loads.-> Texture
    MaterialAsset -.loads.-> Material
    SpriteAsset -.loads.-> Sprite
```

**Diagram: ImageElement Structure**

Sources: [src/framework/components/element/image-element.js:41-274](), [src/framework/components/element/image-element.js:276-346]()

### Mesh Generation

The image mesh is a simple quad with configurable UVs [src/framework/components/element/image-element.js:428-479]():

**Default Mesh Vertex Format:**

| Semantic | Components | Purpose |
|----------|------------|---------|
| `SEMANTIC_POSITION` | 3 (xyz) | Quad corners |
| `SEMANTIC_NORMAL` | 3 (xyz) | Always (0,0,1) |
| `SEMANTIC_TEXCOORD0` | 2 (uv) | Texture coordinates |

The quad is rendered as a `PRIMITIVE_TRISTRIP` with 4 vertices [src/framework/components/element/image-element.js:470-473]().

Mesh updates handle pivot and rect [src/framework/components/element/image-element.js:481-620]():

```mermaid
graph TB
    UpdateMesh["_updateMesh()"]
    
    CalcSize["Calculate w, h<br/>from calculatedWidth/Height"]
    FitMode{"fitMode check"}
    ApplyAspect["Apply aspect ratio<br/>FITMODE_CONTAIN or COVER"]
    
    Use9Slice{"sprite.renderMode<br/>SLICED or TILED?"}
    
    Setup9Slice["Setup 9-slice parameters:<br/>innerOffset, outerScale,<br/>atlasRect"]
    UpdateVertices["Update vertex positions<br/>and UVs in vertex buffer"]
    
    SetTransform["Set node transform<br/>scale and position"]
    
    UpdateMesh --> CalcSize
    CalcSize --> FitMode
    FitMode -->|"!= STRETCH"| ApplyAspect
    FitMode -->|"= STRETCH"| Use9Slice
    ApplyAspect --> Use9Slice
    
    Use9Slice -->|true| Setup9Slice
    Use9Slice -->|false| UpdateVertices
    
    Setup9Slice --> SetTransform
    UpdateVertices --> SetTransform
```

**Diagram: Image Mesh Update Flow**

Sources: [src/framework/components/element/image-element.js:481-620]()

### Sprite Support

`ImageElement` supports sprite assets which reference a `TextureAtlas` [src/framework/components/element/image-element.js:628-661]():

```mermaid
graph LR
    subgraph "Sprite System"
        SpriteAsset["Sprite Asset"]
        Sprite["Sprite"]
        Atlas["TextureAtlas"]
        Frames["frames dictionary"]
    end
    
    subgraph "Frame Data"
        Rect["rect: Vec4<br/>x,y,w,h in pixels"]
        Pivot["pivot: Vec2<br/>0-1 normalized"]
        Border["border: Vec4<br/>9-slice borders"]
    end
    
    subgraph "Mesh Selection"
        RenderMode{"sprite.renderMode"}
        SimpleMesh["Use sprite.meshes[frame]"]
        NineSliceMesh["Use sprite.meshes[frame]<br/>9-slice mesh"]
        DefaultMesh["Use _defaultMesh"]
    end
    
    SpriteAsset --> Sprite
    Sprite --> Atlas
    Atlas --> Frames
    Frames --> Rect
    Frames --> Pivot
    Frames --> Border
    
    Sprite --> RenderMode
    RenderMode -->|SIMPLE| SimpleMesh
    RenderMode -->|SLICED/TILED| NineSliceMesh
    RenderMode -->|no sprite| DefaultMesh
```

**Diagram: Sprite Integration**

The `_updateSprite()` method handles sprite changes [src/framework/components/element/image-element.js:628-661]():

1. Determines if 9-slicing is used
2. Gets mesh from sprite or uses default mesh
3. Calculates target aspect ratio from sprite frame
4. Calls `refreshMesh()` to update geometry

Sources: [src/framework/components/element/image-element.js:628-661](), [src/scene/sprite.js:52-71]()

### 9-Slicing

Nine-slicing allows images to scale without distorting corners or edges [src/framework/components/element/image-element.js:506-563]():

**9-Slice Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `innerOffset` | Vec4 | Border sizes in normalized coordinates (0-1) |
| `outerScale` | Vec2 | Total size of the element |
| `atlasRect` | Vec4 | UV rectangle in texture atlas |

These are passed to the shader as material parameters [src/framework/components/element/image-element.js:546-558]():

```mermaid
graph TB
    subgraph "9-Slice Setup"
        FrameData["Sprite Frame<br/>border property"]
        CalcInner["Calculate innerOffset<br/>from border pixels"]
        CalcAtlas["Calculate atlasRect<br/>from frame rect"]
        CalcOuter["Calculate outerScale<br/>ensuring minimum size"]
    end
    
    subgraph "Node Transform"
        Scale["node scale<br/>from PPU and borders"]
        Position["node position<br/>from pivot"]
    end
    
    subgraph "Shader Uniforms"
        InnerUniform["innerOffset uniform"]
        OuterUniform["outerScale uniform"]
        AtlasUniform["atlasRect uniform"]
    end
    
    FrameData --> CalcInner
    FrameData --> CalcAtlas
    FrameData --> CalcOuter
    
    CalcInner --> InnerUniform
    CalcOuter --> OuterUniform
    CalcAtlas --> AtlasUniform
    
    CalcInner --> Scale
    CalcOuter --> Scale
    Scale --> Position
```

**Diagram: 9-Slice Parameter Flow**

The material uses `nineSlicedMode` property to enable 9-slice shader [src/framework/components/element/system.js:410-485]():

- `SPRITE_RENDERMODE_SLICED`: Stretches inner regions
- `SPRITE_RENDERMODE_TILED`: Tiles inner regions

Sources: [src/framework/components/element/image-element.js:506-563](), [src/framework/components/element/system.js:410-485]()

### Fit Modes

The `fitMode` property controls how images maintain aspect ratio [src/framework/components/element/image-element.js:486-497]():

| Fit Mode | Behavior | Code Logic |
|----------|----------|------------|
| `FITMODE_STRETCH` | Fill element bounds, ignore aspect ratio | No aspect adjustment |
| `FITMODE_CONTAIN` | Fit inside bounds, maintain aspect ratio | `actualRatio > targetRatio` → adjust width |
| `FITMODE_COVER` | Cover entire bounds, maintain aspect ratio | `actualRatio < targetRatio` → adjust width |

```mermaid
graph TB
    Start["Element bounds<br/>calculatedWidth, calculatedHeight"]
    HasAspect{"targetAspectRatio > 0?"}
    CheckMode{"fitMode"}
    
    CalcActual["actualRatio =<br/>calculatedWidth / calculatedHeight"]
    
    Contain{"fitMode = CONTAIN<br/>AND actualRatio > targetRatio"}
    Cover{"fitMode = COVER<br/>AND actualRatio < targetRatio"}
    
    AdjustW["w = calculatedHeight * targetRatio"]
    AdjustH["h = calculatedWidth / targetRatio"]
    UseOriginal["w = calculatedWidth<br/>h = calculatedHeight"]
    
    Start --> HasAspect
    HasAspect -->|false| UseOriginal
    HasAspect -->|true| CheckMode
    CheckMode -->|STRETCH| UseOriginal
    CheckMode -->|CONTAIN/COVER| CalcActual
    
    CalcActual --> Contain
    Contain -->|true| AdjustW
    Contain -->|false| Cover
    Cover -->|true| AdjustW
    Cover -->|false| AdjustH
```

**Diagram: Fit Mode Logic**

Sources: [src/framework/components/element/image-element.js:486-497](), [src/framework/components/element/constants.js]()

### Image Material Management

Material selection depends on rendering mode and masking [src/framework/components/element/image-element.js:410-426]():

```mermaid
graph TB
    GetMaterial["getImageElementMaterial()"]
    
    ScreenSpace{"screenSpace"}
    Mask{"mask"}
    NineSlice{"nineSliced"}
    NineTile{"nineSliceTiled"}
    
    SS_Mask_Slice["defaultScreenSpaceImageMask9SlicedMaterial"]
    SS_Mask_Tile["defaultScreenSpaceImageMask9TiledMaterial"]
    SS_Mask["defaultScreenSpaceImageMaskMaterial"]
    SS_Slice["defaultScreenSpaceImage9SlicedMaterial"]
    SS_Tile["defaultScreenSpaceImage9TiledMaterial"]
    SS_Normal["defaultScreenSpaceImageMaterial"]
    
    WS_Mask_Slice["defaultImageMask9SlicedMaterial"]
    WS_Mask_Tile["defaultImageMask9TiledMaterial"]
    WS_Mask["defaultImageMaskMaterial"]
    WS_Slice["defaultImage9SlicedMaterial"]
    WS_Tile["defaultImage9TiledMaterial"]
    WS_Normal["defaultImageMaterial"]
    
    GetMaterial --> ScreenSpace
    ScreenSpace -->|true| Mask
    ScreenSpace -->|false| Mask
    
    Mask -->|"true + SS"| NineSlice
    Mask -->|"false + SS"| NineSlice
    Mask -->|"true + WS"| NineSlice
    Mask -->|"false + WS"| NineSlice
    
    NineSlice -->|"true + SS + mask"| SS_Mask_Slice
    NineSlice -->|"false + SS + mask"| NineTile
    NineTile -->|"true + SS + mask"| SS_Mask_Tile
    NineTile -->|"false + SS + mask"| SS_Mask
    
    NineSlice -->|"true + SS"| SS_Slice
    NineSlice -->|"false + SS"| NineTile
    NineTile -->|"true + SS"| SS_Tile
    NineTile -->|"false + SS"| SS_Normal
```

**Diagram: Image Material Selection Tree**

All image materials use `StandardMaterial` with these settings [src/framework/components/element/system.js:392-408]():

| Property | Value | Purpose |
|----------|-------|---------|
| `diffuse` | (0,0,0) | Black to prevent ambient light |
| `emissive` | (1,1,1) | Full emissive for color tinting |
| `emissiveMap` | Texture | The image texture |
| `opacityMap` | Texture | Alpha channel for transparency |
| `useLighting` | false | UI doesn't use scene lighting |
| `blendType` | `BLEND_PREMULTIPLIED` | Alpha blending |
| `depthWrite` | false | Rendered after opaque geometry |

Mask materials additionally set [src/framework/components/element/system.js:415-425]():

| Property | Value | Purpose |
|----------|-------|---------|
| `alphaTest` | 1 | Only fully opaque pixels write stencil |
| `redWrite` | false | Don't write to color buffer |
| `greenWrite` | false | |
| `blueWrite` | false | |
| `alphaWrite` | false | |

Sources: [src/framework/components/element/system.js:392-485](), [src/framework/components/element/image-element.js:410-426]()

### Masking Support

Image elements support masking through stencil buffer operations [src/framework/components/element/image-element.js:95-133]():

```mermaid
graph TB
    subgraph "Mask Element"
        MaskImage["ImageElement<br/>mask = true"]
        MaskRef["_maskRef<br/>stencil value"]
        MeshInst["meshInstance<br/>writes stencil"]
    end
    
    subgraph "Masked Element"
        MaskedImage["ImageElement<br/>masked by mask"]
        ReadStencil["reads _maskRef<br/>from mask"]
        TestStencil["StencilParameters<br/>FUNC_EQUAL test"]
    end
    
    subgraph "Unmask"
        UnmaskMI["unmaskMeshInstance"]
        ClearStencil["Renders after children<br/>clears stencil"]
    end
    
    MaskImage --> MaskRef
    MaskRef --> MeshInst
    
    MaskRef -.copies to.-> ReadStencil
    ReadStencil --> TestStencil
    TestStencil --> MaskedImage
    
    MaskImage --> UnmaskMI
    UnmaskMI --> ClearStencil
```

**Diagram: Image Masking Flow**

The `setMask()` method creates an `unmaskMeshInstance` [src/framework/components/element/image-element.js:95-133](). This renders after all children to clear the stencil buffer, ensuring the mask only affects the intended hierarchy.

Sources: [src/framework/components/element/image-element.js:95-133](), [src/framework/components/element/image-element.js:671-678]()

---

## Screen Space vs World Space Rendering

Both text and image elements adapt their rendering based on whether they're in a screen space or world space hierarchy [src/framework/components/element/component.js:42-46]().

### Screen Space

When an element has a `ScreenComponent` ancestor with `screenSpace = true`:

| Aspect | Behavior |
|--------|----------|
| Material | Uses screen space variants (`depthTest = false`) |
| Culling | Can use screen-based culling (`cull` property) |
| Layer | Renders to `LAYER_HUD` |
| Transform | Projected using orthographic screen matrix |
| Resolution | Scaled by screen resolution and `scale` property |

### World Space

When no screen space ancestor exists or `screenSpace = false`:

| Aspect | Behavior |
|--------|----------|
| Material | Uses world space variants (`depthTest = true`) |
| Culling | Uses frustum culling (`cull = true`) |
| Layer | Renders to `LAYER_WORLD` |
| Transform | Uses standard world transform |
| Resolution | No automatic scaling |

The distinction is detected by `element._isScreenSpace()` and `element._isScreenCulled()` [src/framework/components/element/image-element.js:220-226](), [src/framework/components/element/text-element.js:604-608]().

Material updates occur when:
- Element type changes
- Screen property changes [src/framework/components/element/component.js:299-304]()
- Screen space mode changes [src/framework/components/element/text-element.js:268-270]()

Sources: [src/framework/components/element/component.js:42-46](), [src/framework/components/element/image-element.js:375-426](), [src/framework/components/element/text-element.js:260-270](), [src/framework/components/screen/component.js:16-55]()

---

## Performance Considerations

### Batching

Both text and image elements support batching through `BatchGroup` [src/framework/components/element/component.js:477-514]():

- Set `batchGroupId` property to group elements for batching
- System automatically manages insertion/removal from batcher
- Text uses `BatchGroup.ELEMENT`, sprites use `BatchGroup.SPRITE`

### Mesh Caching

Text elements cache mesh generation results:
- Meshes only regenerated when text, font, or layout properties change
- Multiple texture pages supported for large fonts [src/framework/components/element/text-element.js:599-709]()
- Uses `_meshInfo` array to track per-texture-page data

Image elements cache:
- Default quad mesh reused for simple sprites [src/framework/components/element/image-element.js:319-320]()
- 9-slice meshes come from sprite asset [src/framework/components/element/image-element.js:637-638]()

### Material Sharing

The `ElementComponentSystem` creates and shares default materials:
- Text materials: 8 variants (screen/world × MSDF/bitmap × markup/no-markup) [src/framework/components/element/system.js:338-390]()
- Image materials: 12 variants (screen/world × mask/no-mask × normal/9-slice/9-tile) [src/framework/components/element/system.js:410-509]()

Custom materials can override defaults via `materialAsset` or `material` property [src/framework/components/element/image-element.js:680-713]().

Sources: [src/framework/components/element/component.js:477-514](), [src/framework/components/element/system.js:338-509](), [src/framework/components/element/text-element.js:599-709]()

---

# Page: Sprite Component

# Sprite Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/element/component.js
- src/framework/components/element/image-element.js
- src/framework/components/element/system.js
- src/framework/components/element/text-element.js
- src/framework/components/screen/component.js
- src/framework/components/screen/system.js
- src/framework/components/sprite/component.js
- src/framework/components/sprite/sprite-animation-clip.js
- src/framework/components/sprite/system.js
- src/framework/parsers/material/json-standard-material.js
- src/scene/materials/standard-material-validator.js
- src/scene/sprite.js
- src/scene/texture-atlas.js

</details>



The Sprite Component enables entities to render 2D sprites and sprite animations in world space or as part of the 3D scene. It supports single static sprites, animated sprite sequences, and various rendering modes including 9-slicing for scalable UI elements.

**Note:** For screen-space 2D UI rendering using sprites, see [Element Component](#5.1) which provides different functionality optimized for user interfaces.

## Architecture Overview

The Sprite Component system consists of multiple interconnected classes that handle sprite rendering, animation, and resource management.

**Component and System Architecture**

```mermaid
graph TB
    subgraph "Framework Layer"
        SpriteComponentSystem["SpriteComponentSystem<br/>src/framework/components/sprite/system.js"]
        SpriteComponent["SpriteComponent<br/>src/framework/components/sprite/component.js"]
        SpriteAnimationClip["SpriteAnimationClip<br/>src/framework/components/sprite/sprite-animation-clip.js"]
    end
    
    subgraph "Scene Layer"
        Sprite["Sprite<br/>src/scene/sprite.js"]
        TextureAtlas["TextureAtlas<br/>src/scene/texture-atlas.js"]
        Model["Model"]
        MeshInstance["MeshInstance"]
        Mesh["Mesh"]
        GraphNode["GraphNode"]
    end
    
    subgraph "Rendering"
        Material["StandardMaterial"]
        Texture["Texture"]
    end
    
    SpriteComponentSystem --> SpriteComponent
    SpriteComponent --> SpriteAnimationClip
    SpriteComponent --> Sprite
    SpriteComponent --> Model
    SpriteComponent --> MeshInstance
    SpriteComponent --> GraphNode
    
    SpriteAnimationClip --> Sprite
    
    Sprite --> TextureAtlas
    Sprite --> Mesh
    
    TextureAtlas --> Texture
    
    MeshInstance --> Mesh
    MeshInstance --> Material
    
    Material --> Texture
```

Sources: [src/framework/components/sprite/component.js:1-700](), [src/framework/components/sprite/system.js:1-265](), [src/framework/components/sprite/sprite-animation-clip.js:1-500](), [src/scene/sprite.js:1-401]()

## Component Types

The SpriteComponent supports two distinct operational modes controlled by the `type` property.

| Type | Constant | Description | Use Case |
|------|----------|-------------|----------|
| Simple | `SPRITETYPE_SIMPLE` | Renders a single frame from a sprite asset | Static sprites, icons, logos |
| Animated | `SPRITETYPE_ANIMATED` | Plays sprite animation clips with frame sequences | Character animations, effects, cutscenes |

**Type Switching Behavior**

```mermaid
stateDiagram-v2
    [*] --> SIMPLE: type = SPRITETYPE_SIMPLE
    [*] --> ANIMATED: type = SPRITETYPE_ANIMATED
    
    SIMPLE --> ANIMATED: Change type
    ANIMATED --> SIMPLE: Change type
    
    state SIMPLE {
        [*] --> DefaultClip
        DefaultClip --> RenderFrame: Set frame property
    }
    
    state ANIMATED {
        [*] --> SelectClip
        SelectClip --> PlayClip: play(clipName)
        PlayClip --> UpdateFrame: Update loop (dt)
        UpdateFrame --> PlayClip
        PlayClip --> [*]: stop()
    }
```

Sources: [src/framework/components/sprite/component.js:216-249](), [src/framework/components/sprite/constants.js]()

## Sprite Resource and TextureAtlas

The `Sprite` class defines regions within a `TextureAtlas` texture. Each sprite references one or more frames, where each frame specifies a rectangular region, pivot point, and optional border for 9-slicing.

**Sprite Frame Data Structure**

```mermaid
classDiagram
    class Sprite {
        -GraphicsDevice _device
        -number _pixelsPerUnit
        -number _renderMode
        -TextureAtlas _atlas
        -string[] _frameKeys
        -Mesh[] _meshes
        +frameKeys
        +atlas
        +pixelsPerUnit
        +renderMode
        +meshes
        _createMeshes()
        _createSimpleMesh(frame)
        _create9SliceMesh()
    }
    
    class TextureAtlas {
        -Texture _texture
        -object _frames
        +texture
        +frames
        setFrame(key, data)
        removeFrame(key)
    }
    
    class FrameData {
        +Vec4 rect
        +Vec2 pivot
        +Vec4 border
    }
    
    Sprite --> TextureAtlas: references
    TextureAtlas --> FrameData: contains multiple
    TextureAtlas --> Texture: uses
    Sprite --> Mesh: generates per frame
```

**Frame Properties:**
- **rect** (`Vec4`): x, y, width, height in pixels within the texture
- **pivot** (`Vec2`): Normalized position (0-1) around which rotation/scaling occurs
- **border** (`Vec4`): left, bottom, right, top border widths for 9-slicing (in pixels)

Sources: [src/scene/sprite.js:26-401](), [src/scene/texture-atlas.js:15-151]()

## Render Modes

The `renderMode` property controls how sprites are rendered, affecting both mesh generation and visual output.

| Render Mode | Constant | Description | Mesh Complexity |
|-------------|----------|-------------|-----------------|
| Simple | `SPRITE_RENDERMODE_SIMPLE` | Single quad, direct texture mapping | 4 vertices, 2 triangles |
| Sliced | `SPRITE_RENDERMODE_SLICED` | 9-slice scaling with border preservation | 16 vertices, 18 triangles |
| Tiled | `SPRITE_RENDERMODE_TILED` | 9-slice with tiled center region | 16 vertices, 18 triangles |

**Render Mode Mesh Generation**

```mermaid
graph TD
    Start["Sprite._createMeshes()"] --> CheckMode{"renderMode?"}
    
    CheckMode -->|SIMPLE| CreateSimple["_createSimpleMesh()<br/>4 vertices<br/>positions based on<br/>pivot & pixelsPerUnit"]
    CheckMode -->|SLICED/TILED| Create9Slice["_create9SliceMesh()<br/>16 vertices<br/>3x3 grid structure"]
    
    CreateSimple --> SetPositions["Calculate positions:<br/>(-hp*w, -vp*h) to<br/>((1-hp)*w, (1-vp)*h)"]
    SetPositions --> SetUVs["Set UVs from<br/>frame.rect"]
    
    Create9Slice --> SetGrid["Create 3x3 grid<br/>with edge and<br/>center regions"]
    SetGrid --> SetSliceUVs["UVs: 0 or 1<br/>per region"]
    
    SetUVs --> BuildMesh["Mesh.fromGeometry()"]
    SetSliceUVs --> BuildMesh
    
    BuildMesh --> StoreMesh["Store in<br/>_meshes array"]
```

**9-Slicing Border Application (Component Level):**

When `renderMode` is SLICED or TILED, the component applies the frame's border data using shader parameters:

- `innerOffset` uniform: scaled border widths
- `outerScale` uniform: target width/height
- `atlasRect` uniform: frame position in texture

Sources: [src/scene/sprite.js:218-338](), [src/framework/components/sprite/component.js:516-560]()

## Animation System

The animation system uses `SpriteAnimationClip` instances to manage playback of frame sequences.

**Animation Clip Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Created: new SpriteAnimationClip()
    
    Created --> LoadingAsset: spriteAsset set
    LoadingAsset --> Ready: Sprite resource loaded
    Created --> Ready: sprite set directly
    
    Ready --> Playing: play()
    Playing --> Paused: pause()
    Paused --> Playing: resume()
    Playing --> Stopped: stop()
    Stopped --> Ready
    
    state Playing {
        [*] --> UpdateTime
        UpdateTime --> CalculateFrame: time += dt * speed
        CalculateFrame --> CheckLoop: frame = time * fps
        CheckLoop --> UpdateTime: loop=true && end
        CheckLoop --> FireEnd: loop=false && end
        FireEnd --> [*]
    }
```

**Key Animation Classes and Properties:**

| Class | Property | Type | Description |
|-------|----------|------|-------------|
| `SpriteAnimationClip` | `fps` | `number` | Frames per second (negative for reverse) |
| | `loop` | `boolean` | Whether animation repeats |
| | `frame` | `number` | Current frame index |
| | `time` | `number` | Current time in seconds |
| | `sprite` | `Sprite` | Sprite resource being animated |
| `SpriteComponent` | `clips` | `Object<string, SpriteAnimationClip>` | Dictionary of animation clips |
| | `currentClip` | `SpriteAnimationClip` | Currently playing clip |
| | `speed` | `number` | Global speed multiplier |

**Animation Update Flow:**

```mermaid
sequenceDiagram
    participant System as SpriteComponentSystem
    participant Component as SpriteComponent
    participant Clip as SpriteAnimationClip
    participant Sprite as Sprite
    
    System->>System: onUpdate(dt)
    loop For each enabled component
        System->>Component: Access _currentClip
        System->>Clip: _update(dt)
        Clip->>Clip: _time += dt * speed
        Clip->>Clip: Calculate frame from time
        alt Frame changed
            Clip->>Component: _showFrame(frameIndex)
            Component->>Sprite: Get mesh for frame
            Component->>Component: Update MeshInstance
        end
        alt Animation ended
            Clip->>Clip: Fire 'end' event
            Clip->>Component: Fire 'end' event
        end
    end
```

Sources: [src/framework/components/sprite/sprite-animation-clip.js:100-490](), [src/framework/components/sprite/component.js:377-439](), [src/framework/components/sprite/system.js:240-255]()

## Rendering Pipeline

The SpriteComponent integrates with the engine's rendering system through `Model` and `MeshInstance` classes.

**Rendering Setup and Update**

```mermaid
graph TB
    subgraph "Component Initialization"
        Constructor["SpriteComponent<br/>constructor"] --> CreateNode["Create GraphNode<br/>_node"]
        CreateNode --> CreateModel["Create Model<br/>_model"]
        CreateModel --> AddToEntity["entity.addChild(_model.graph)"]
    end
    
    subgraph "Sprite Assignment"
        SetSprite["Set sprite property"] --> CheckAtlas{"sprite.atlas<br/>exists?"}
        CheckAtlas -->|Yes| CreateMeshInstance["Create MeshInstance<br/>with mesh from sprite"]
        CheckAtlas -->|No| SkipRender["Skip rendering"]
        
        CreateMeshInstance --> SetMaterial["Set material<br/>(default or 9-sliced)"]
        SetMaterial --> SetTextures["Set texture parameters:<br/>texture_emissiveMap<br/>texture_opacityMap"]
        SetTextures --> SetUniforms["Set uniforms:<br/>material_emissive<br/>material_opacity"]
    end
    
    subgraph "Frame Update"
        ShowFrame["_showFrame(frameIndex)"] --> GetMesh["Get mesh from<br/>sprite.meshes[frame]"]
        GetMesh --> CheckRenderMode{"renderMode?"}
        
        CheckRenderMode -->|SIMPLE| SetSimpleMesh["meshInstance.mesh = mesh<br/>node.setLocalScale(1,1,1)"]
        CheckRenderMode -->|SLICED/TILED| Set9SliceMesh["meshInstance.mesh = mesh<br/>Calculate scale/offset<br/>Set shader parameters"]
        
        SetSimpleMesh --> UpdateModel["Update model visibility"]
        Set9SliceMesh --> UpdateModel
    end
    
    AddToEntity --> SetSprite
    SetUniforms --> ShowFrame
```

**Layer and Draw Order Management:**

The component manages its visibility through layers and draw order:

| Property | Purpose | Default |
|----------|---------|---------|
| `layers` | Array of Layer IDs to render in | `[LAYERID_WORLD]` |
| `drawOrder` | Manual sort order within layer | `0` |
| `batchGroupId` | Batch group for optimization | `-1` (no batching) |

Sources: [src/framework/components/sprite/component.js:139-204](), [src/framework/components/sprite/component.js:661-800]()

## Material System

The SpriteComponent uses `StandardMaterial` instances configured for sprite rendering.

**Material Configuration**

```mermaid
graph LR
    subgraph "Default Material Creation"
        Create["Create StandardMaterial"] --> SetBlend["blendType = BLEND_PREMULTIPLIED"]
        SetBlend --> DisableLighting["useLighting = false<br/>useTonemap = false<br/>useFog = false"]
        DisableLighting --> SetMaps["emissiveMap = defaultTexture<br/>opacityMap = defaultTexture"]
        SetMaps --> SetCull["cull = CULLFACE_NONE<br/>(for flip support)"]
    end
    
    subgraph "9-Sliced Materials"
        Clone["Clone default material"] --> SetMode["nineSlicedMode =<br/>SLICED or TILED"]
        SetMode --> Update["material.update()"]
    end
    
    subgraph "Runtime Parameters"
        SetColor["material_emissive:<br/>color RGB"] --> SetOpacity["material_opacity:<br/>color.a"]
        SetOpacity --> Set9SliceParams["9-slice parameters:<br/>innerOffset<br/>outerScale<br/>atlasRect"]
    end
```

**Material Types:**

1. **defaultMaterial**: Basic sprite material for SIMPLE mode
2. **default9SlicedMaterialSlicedMode**: Material with `nineSlicedMode = SPRITE_RENDERMODE_SLICED`
3. **default9SlicedMaterialTiledMode**: Material with `nineSlicedMode = SPRITE_RENDERMODE_TILED`

These materials are lazily created and cached by `SpriteComponentSystem`.

Sources: [src/framework/components/sprite/system.js:58-124](), [src/framework/components/sprite/component.js:316-325]()

## Transform and Visual Properties

The SpriteComponent provides properties for controlling sprite appearance and orientation.

**Transform Properties**

| Property | Type | Effect | Applicable Modes |
|----------|------|--------|------------------|
| `width` | `number` | Target width for rendering | SLICED, TILED |
| `height` | `number` | Target height for rendering | SLICED, TILED |
| `flipX` | `boolean` | Mirrors sprite horizontally via negative X scale | All |
| `flipY` | `boolean` | Mirrors sprite vertically via negative Y scale | All |

**Transform Update Implementation:**

```mermaid
graph TD
    SetWidth["Set width property"] --> CheckMode{"renderMode<br/>SLICED/TILED?"}
    CheckMode -->|Yes| UpdateTransform["_updateTransform()"]
    CheckMode -->|No| Skip["No visual change"]
    
    UpdateTransform --> CalcScale["Calculate scale factors:<br/>scaleX = width / (innerOffset.x * scaleMul)<br/>scaleY = height / (innerOffset.y * scaleMul)"]
    CalcScale --> ApplyFlip["Apply flip multipliers:<br/>scaleX *= flipX ? -1 : 1<br/>scaleY *= flipY ? -1 : 1"]
    ApplyFlip --> SetNodeScale["node.setLocalScale(scaleX, scaleY, 1)"]
    SetNodeScale --> SetNodePos["node.setLocalPosition(<br/>offset based on pivot)"]
    SetNodePos --> SetUniforms["Set shader uniforms:<br/>innerOffset<br/>outerScale<br/>atlasRect"]
```

**Visual Properties:**

```mermaid
classDiagram
    class VisualProperties {
        +Color color
        +number opacity
        +number drawOrder
        +number[] layers
        +number batchGroupId
    }
    
    class ColorApplication {
        _colorUniform: Float32Array[3]
        material_emissive parameter
    }
    
    class OpacityApplication {
        material_opacity parameter
    }
    
    VisualProperties --> ColorApplication: RGB to uniform
    VisualProperties --> OpacityApplication: Alpha to uniform
```

The `color` property sets the emissive color tint, while `opacity` controls alpha transparency. These are applied to the material via `setParameter()` calls on the `MeshInstance`.

Sources: [src/framework/components/sprite/component.js:473-560](), [src/framework/components/sprite/component.js:327-373]()

## Integration with Batching System

The SpriteComponent supports dynamic batching for performance optimization through the `batchGroupId` property.

**Batching Integration Flow**

```mermaid
sequenceDiagram
    participant Component as SpriteComponent
    participant Batcher as app.batcher
    participant BatchGroup as BatchGroup.SPRITE
    participant Scene as Scene Layers
    
    Note over Component: batchGroupId changed
    
    alt Previous batch group >= 0
        Component->>Batcher: remove(SPRITE, oldId, entity)
    end
    
    alt New batch group >= 0
        Component->>Batcher: insert(SPRITE, newId, entity)
        Note over Batcher: Component added to batch
        Note over Scene: Model removed from layers
    else New batch group < 0
        Component->>Scene: addModelToLayers(model)
        Note over Scene: Model directly in scene
    end
```

When `batchGroupId >= 0`, the component is managed by the batching system and its model is removed from scene layers. When `batchGroupId < 0`, the component renders independently.

Sources: [src/framework/components/sprite/component.js:567-597]()

## Component Lifecycle

**Complete Component Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Construction: new SpriteComponent()
    
    Construction --> Initialization: initializeComponentData()
    
    state Initialization {
        [*] --> SetType
        SetType --> SetSprite: type determined
        SetSprite --> SetProperties: spriteAsset/sprite set
        SetProperties --> [*]
    }
    
    Initialization --> Enabled: enabled & entity.enabled
    
    state Enabled {
        [*] --> ShowModel
        ShowModel --> RenderLoop
        
        state RenderLoop {
            [*] --> UpdateClip: If ANIMATED
            UpdateClip --> UpdateFrame
            UpdateFrame --> RenderFrame
            RenderFrame --> [*]
        }
    }
    
    Enabled --> Disabled: enabled=false
    Disabled --> Enabled: enabled=true
    
    Enabled --> Destruction: onDestroy()
    Disabled --> Destruction: onDestroy()
    
    state Destruction {
        [*] --> RemoveBatch: batchGroupId >= 0
        RemoveBatch --> DestroyModel
        DestroyModel --> DestroyClips
        DestroyClips --> [*]
    }
    
    Destruction --> [*]
```

**Key Lifecycle Methods:**

1. **Construction**: `GraphNode`, `Model`, and default `SpriteAnimationClip` created
2. **Initialization**: Properties set from component data via `SpriteComponentSystem.initializeComponentData()`
3. **Asset Loading**: Sprite assets loaded, meshes created
4. **Enable/Disable**: `_showModel()` / `_hideModel()` manage layer visibility
5. **Frame Update**: `_currentClip._update(dt)` called by system
6. **Destruction**: `onDestroy()` cleans up resources, removes from batching

Sources: [src/framework/components/sprite/component.js:139-204](), [src/framework/components/sprite/component.js:835-888](), [src/framework/components/sprite/system.js:137-214]()

---

# Page: Particle System

# Particle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/particle-system/component.js
- src/framework/components/particle-system/data.js
- src/framework/components/particle-system/system.js
- src/scene/materials/default-material.js
- src/scene/materials/material.js
- src/scene/mesh-instance.js
- src/scene/morph-instance.js
- src/scene/morph-target.js
- src/scene/morph.js
- src/scene/particle-system/cpu-updater.js
- src/scene/particle-system/gpu-updater.js
- src/scene/particle-system/particle-emitter.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleInputRgba8.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleOutputRgba8.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleUpdaterNoRespawn.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleUpdaterRespawn.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleInputRgba8.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleOutputRgba8.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleUpdaterNoRespawn.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleUpdaterRespawn.js

</details>



The Particle System enables simulation and rendering of particle effects in PlayCanvas. It provides CPU and GPU-based particle simulation modes, supporting configurable emission patterns, animated particle properties, and integration with the scene's lighting and rendering pipeline. Particles can be rendered as billboards, meshes, or stretched along their motion vector.

For UI-based 2D sprite rendering, see [Sprite Component](#5.3). For general 3D model rendering, see [Model and Render Components](#4.1).

---

## Architecture Overview

The particle system follows the Entity-Component-System pattern with three primary classes: `ParticleSystemComponent` manages component properties and lifecycle, `ParticleSystemComponentSystem` orchestrates updates across all particle system instances, and `ParticleEmitter` performs the actual particle simulation and rendering.

**Particle System Class Structure**

```mermaid
graph TB
    subgraph "Component Layer"
        PSC["ParticleSystemComponent<br/>(component.js)"]
        PSCS["ParticleSystemComponentSystem<br/>(system.js)"]
        PSCD["ParticleSystemComponentData<br/>(data.js)"]
    end
    
    subgraph "Simulation Core"
        PE["ParticleEmitter<br/>(particle-emitter.js)"]
        CPU["ParticleCPUUpdater<br/>(cpu-updater.js)"]
        GPU["ParticleGPUUpdater<br/>(gpu-updater.js)"]
    end
    
    subgraph "Rendering"
        MI["MeshInstance<br/>(mesh-instance.js)"]
        PM["ParticleMaterial<br/>(particle-material.js)"]
        Mesh["Mesh<br/>(mesh.js)"]
    end
    
    subgraph "Assets"
        ColorMap["Texture (colorMap)"]
        NormalMap["Texture (normalMap)"]
        MeshAsset["Mesh Asset"]
    end
    
    PSC -->|owns| PSCD
    PSC -->|managed by| PSCS
    PSC -->|creates| PE
    
    PE -->|uses| CPU
    PE -->|uses| GPU
    PE -->|creates| MI
    PE -->|creates| PM
    PE -->|creates| Mesh
    
    PSC -->|loads| ColorMap
    PSC -->|loads| NormalMap
    PSC -->|loads| MeshAsset
    
    MI -->|renders with| PM
    MI -->|renders| Mesh
```

Sources: [src/framework/components/particle-system/component.js:110-171](), [src/framework/components/particle-system/system.js:88-132](), [src/scene/particle-system/particle-emitter.js:223-388]()

---

## Component System Integration

The particle system integrates with the engine through `ParticleSystemComponentSystem`, which registers with the application's component systems and handles per-frame updates for all active particle emitters.

### Component Properties

`ParticleSystemComponent` exposes approximately 60 configurable properties organized into functional groups:

| Property Group | Key Properties | Description |
|---|---|---|
| **Emission** | `numParticles`, `rate`, `rate2`, `lifetime` | Controls particle allocation and spawn timing |
| **Emitter Shape** | `emitterShape`, `emitterExtents`, `emitterRadius` | Defines spatial distribution of particle spawning |
| **Velocity** | `initialVelocity`, `localVelocityGraph`, `velocityGraph` | Controls particle motion over lifetime |
| **Visual** | `colorGraph`, `alphaGraph`, `scaleGraph` | Animates particle appearance over lifetime |
| **Rendering** | `blendType`, `depthWrite`, `lighting`, `sort` | Determines how particles render to screen |
| **Animation** | `animTilesX`, `animTilesY`, `animSpeed`, `animLoop` | Configures sprite sheet animation on particles |
| **Space** | `localSpace`, `screenSpace`, `orientation` | Defines particle coordinate system |

Sources: [src/framework/components/particle-system/component.js:19-88](), [src/framework/components/particle-system/data.js:12-119]()

### Update Loop Integration

The system updates particles using a fixed timestep simulation with configurable substeps to maintain stable simulation regardless of frame rate:

```mermaid
sequenceDiagram
    participant App as AppBase
    participant PSCS as ParticleSystemComponentSystem
    participant PE as ParticleEmitter
    participant Updater as CPU/GPU Updater
    
    App->>PSCS: systems.update(dt)
    
    loop For each enabled component
        PSCS->>PE: simTime += dt
        
        alt simTime >= fixedTimeStep
            PSCS->>PSCS: numSteps = floor(simTime / fixedTimeStep)
            PSCS->>PSCS: numSteps = min(numSteps, maxSubSteps)
            
            loop For numSteps
                PSCS->>PE: addTime(fixedTimeStep, false)
                PE->>Updater: update(delta)
            end
        end
        
        PSCS->>PE: finishFrame()
    end
```

Sources: [src/framework/components/particle-system/system.js:209-261]()

---

## ParticleEmitter Core

`ParticleEmitter` is the central class managing particle simulation state, material properties, mesh instances, and update strategies. Each component instance owns one emitter.

### Initialization and Rebuild

The emitter initializes by allocating GPU textures for particle data storage, creating vertex/index buffers for rendering geometry, and compiling shaders for both simulation and rendering passes:

**Key Initialization Steps:**
1. **Texture allocation**: Creates `particleTexIN`, `particleTexOUT` textures sized `numParticles × particleTexHeight` to store particle state (position, velocity, rotation, lifetime)
2. **Vertex buffer creation**: Generates quad vertices or custom mesh instances for each particle
3. **Shader compilation**: Builds simulation shaders (`shaderParticleUpdateRespawn`, `shaderParticleUpdateNoRespawn`, `shaderParticleUpdateOnStop`) and rendering shader via `ParticleMaterial`
4. **Material setup**: Configures blend modes, depth testing, and shader parameters
5. **Mesh instance creation**: Creates `MeshInstance` with appropriate render style and layer assignment

Sources: [src/scene/particle-system/particle-emitter.js:239-388](), [src/scene/particle-system/particle-emitter.js:623-1079]()

### Emitter Shapes

Particles spawn within a defined volume controlled by `emitterShape`:

| Shape | Configuration | Spawn Distribution |
|---|---|---|
| `EMITTERSHAPE_BOX` | `emitterExtents`, `emitterExtentsInner` | Random positions within box bounds, excluding inner volume |
| `EMITTERSHAPE_SPHERE` | `emitterRadius`, `emitterRadiusInner` | Random positions on spherical surface or volume, excluding inner radius |

Initial velocity direction depends on shape: box emitters direct particles along local Z-axis, while sphere emitters direct particles radially outward.

Sources: [src/scene/particle-system/particle-emitter.js:264](), [src/scene/particle-system/cpu-updater.js:68-113]()

---

## Simulation Modes

The particle system supports two simulation modes: CPU-based (`ParticleCPUUpdater`) for flexibility and GPU-based (`ParticleGPUUpdater`) for performance. The mode is selected automatically based on device capabilities and user configuration.

### CPU Simulation

CPU mode runs particle updates in JavaScript, providing full control over particle behavior and supporting particle sorting for correct transparency rendering:

**CPU Update Process:**
1. Read particle state from `particleTex` array
2. Update each particle's position, velocity, rotation, and lifetime
3. Apply velocity graphs, local velocity, radial speed
4. Handle particle wrapping, collision with wrap bounds
5. Sort particles if `sort !== PARTICLESORT_NONE`
6. Write updated state to vertex buffer for rendering

CPU mode is required when `sort !== PARTICLESORT_NONE` or when the device lacks GPU particle support.

Sources: [src/scene/particle-system/cpu-updater.js:63-412]()

### GPU Simulation

GPU mode offloads particle simulation to shaders, rendering the particle state update as a full-screen pass into render targets. This provides significantly higher performance for large particle counts:

**GPU Update Process:**
1. Bind `particleTexIN` (current state) as input texture
2. Bind `particleTexOUT` render target as output
3. Set shader uniforms (emitter position, delta time, bounds, velocities)
4. Render full-screen quad with simulation shader
5. Swap input/output textures for next frame
6. Material reads from updated texture during render pass

The simulation state is encoded into RGBA textures, supporting both 32-bit float (`PIXELFORMAT_RGBA32F`) and 8-bit compressed (`PIXELFORMAT_RGBA8`) formats.

Sources: [src/scene/particle-system/gpu-updater.js:20-198](), [src/scene/particle-system/particle-emitter.js:1189-1275]()

### Simulation Shader Architecture

```mermaid
graph LR
    subgraph "GPU Simulation Pass"
        TexIN["particleTexIN<br/>(Float/RGBA8 Texture)"]
        SimShader["Simulation Shader<br/>(particleUpdateRespawn/<br/>NoRespawn/OnStop)"]
        RT["RenderTarget<br/>(particleTexOUT)"]
    end
    
    subgraph "Render Pass"
        RenderShader["Particle Render Shader<br/>(ParticleMaterial)"]
        FrameBuffer["Screen/RT"]
    end
    
    TexIN -->|read state| SimShader
    SimShader -->|write updated state| RT
    RT -->|becomes next frame's input| TexIN
    RT -->|read for rendering| RenderShader
    RenderShader -->|draw particles| FrameBuffer
```

Sources: [src/scene/particle-system/gpu-updater.js:90-197](), [src/scene/particle-system/particle-emitter.js:1189-1275]()

---

## Particle Properties and Animation

Particle appearance and behavior are controlled by time-based curves (`Curve` and `CurveSet`) that interpolate values over the particle's normalized lifetime (0 to 1).

### Graph Properties

Each graph property typically has two variants (`graphName` and `graphName2`) to enable random variation per particle:

| Property | Type | Purpose |
|---|---|---|
| `scaleGraph`, `scaleGraph2` | `Curve` | Particle size over lifetime |
| `colorGraph`, `colorGraph2` | `CurveSet` (RGB) | Particle color over lifetime |
| `alphaGraph`, `alphaGraph2` | `Curve` | Particle opacity over lifetime |
| `velocityGraph`, `velocityGraph2` | `CurveSet` (XYZ) | World-space velocity over lifetime |
| `localVelocityGraph`, `localVelocityGraph2` | `CurveSet` (XYZ) | Local-space velocity over lifetime |
| `rotationSpeedGraph`, `rotationSpeedGraph2` | `Curve` | Angular velocity over lifetime |
| `radialSpeedGraph`, `radialSpeedGraph2` | `Curve` | Radial expansion speed over lifetime |

Each particle randomly selects a value between the base graph and the secondary graph at spawn time, creating natural variation within the particle system.

Sources: [src/framework/components/particle-system/component.js:65-86](), [src/scene/particle-system/particle-emitter.js:312-332]()

### Texture Encoding for GPU

For GPU simulation, curve data is sampled at `precision` intervals (default 32) and packed into textures:

- `internalTex0`: Color and alpha curves packed as RGBA
- `internalTex1`: Velocity and local velocity data
- `internalTex2`: Scale, rotation speed, and radial speed data
- `internalTex3`: Additional animation and timing data

The shader samples these textures using the particle's normalized lifetime to retrieve interpolated values.

Sources: [src/scene/particle-system/particle-emitter.js:1080-1188]()

---

## Rendering Pipeline Integration

Particles render through the standard mesh instance pipeline, with custom material and shader support for particle-specific features.

### MeshInstance and Material

Each `ParticleEmitter` creates a `MeshInstance` with a `ParticleMaterial` (or `ShaderMaterial` for custom particles):

```mermaid
graph TB
    PE["ParticleEmitter"]
    MI["MeshInstance"]
    Mat["ParticleMaterial"]
    Mesh["Mesh (quad/custom)"]
    Layer["Scene Layer"]
    
    PE -->|creates| MI
    PE -->|creates| Mat
    PE -->|creates/references| Mesh
    
    MI -->|references| Mat
    MI -->|references| Mesh
    MI -->|added to| Layer
    
    Layer -->|renders| MI
```

The material configures:
- **Blend mode**: Set via `blendType` (additive, normal, premultiplied, etc.)
- **Depth writes**: Controlled by `depthWrite` property
- **Lighting**: Optional diffuse lighting via `lighting` and `halfLambert`
- **Texture maps**: `colorMap` and optional `normalMap`
- **Shader defines**: GPU vs CPU mode, lighting, animation, orientation

Sources: [src/scene/particle-system/particle-emitter.js:1276-1390](), [src/scene/particle-system/particle-emitter.js:388]()

### Particle Geometry

Particles can render as:

1. **Billboard quads** (default): Four vertices per particle, camera-facing
2. **Stretched quads**: Elongated along velocity vector via `stretch` property
3. **Custom mesh**: User-provided mesh via `mesh` or `meshAsset` properties

The vertex buffer layout includes:
- Particle position/velocity data (from texture or vertex attributes)
- Lifetime/angle data for shader animation
- UV coordinates for texture mapping
- Instance IDs for vertex shader to look up per-particle data

Sources: [src/scene/particle-system/particle-emitter.js:1390-1567]()

### Render Layers and Sorting

Particles are added to scene layers specified by the `layers` array property. The `sort` property determines rendering order:

| Sort Mode | Value | Behavior | Performance |
|---|---|---|---|
| `PARTICLESORT_NONE` | 0 | No sorting, arbitrary order | Fast (GPU supported) |
| `PARTICLESORT_DISTANCE` | 1 | Sort by distance to camera | Slow (CPU only) |
| `PARTICLESORT_NEWER_FIRST` | 2 | Sort by spawn time (newest first) | Slow (CPU only) |
| `PARTICLESORT_OLDER_FIRST` | 3 | Sort by spawn time (oldest first) | Slow (CPU only) |

Sorting forces CPU simulation mode due to the need to reorder particles each frame.

Sources: [src/framework/components/particle-system/component.js:483-504](), [src/scene/particle-system/particle-emitter.js:1568-1624]()

---

## Shader System

The particle system uses multiple shader chunks that combine to create complete vertex and fragment shaders for both simulation and rendering passes.

### Simulation Shaders

Three simulation shader variants handle different lifecycle modes:

- **`shaderParticleUpdateRespawn`**: Respawns particles when `loop === true`, wrapping lifetime back to spawn
- **`shaderParticleUpdateNoRespawn`**: Hides particles after death when `loop === false`
- **`shaderParticleUpdateOnStop`**: Handles graceful shutdown when system is stopped

These shaders are cached and shared between emitters with matching configurations.

Sources: [src/scene/particle-system/particle-emitter.js:365-367]()

### Rendering Shader Chunks

The rendering shader is built from chunks including:

- **Vertex shaders**: `particleVS`, `particle_billboardVS`, `particle_meshVS`, `particle_stretchVS`
- **Fragment shaders**: `particlePS`, `particle_lightingPS`, `particle_animFrameClampPS`
- **Input/output encoding**: `particleInputRgba8`, `particleOutputRgba8` for compressed texture formats

The system registers chunks for both GLSL (WebGL) and WGSL (WebGPU) via `particleChunksGLSL` and `particleChunksWGSL` collections.

Sources: [src/framework/components/particle-system/system.js:129-131](), [src/scene/shader-lib/glsl/chunks/particle/frag/particleInputRgba8.js:1-42](), [src/scene/shader-lib/wgsl/chunks/particle/frag/particleOutputRgba8.js:1-40]()

### Texture State Encoding

For GPU simulation with 8-bit texture compression (`pack8 === true`), particle state is encoded into RGBA8 textures to reduce memory bandwidth:

**Texture Layout (4 horizontal strips):**
- **Strip 0 (y < 1.0)**: Position X (RG encoded), Position Y (BA encoded)
- **Strip 1 (y < 2.0)**: Position Z (RG encoded), Rotation angle (BA encoded)
- **Strip 2 (y < 3.0)**: Velocity XYZ (RGB), Visibility flag (A)
- **Strip 3 (y < 4.0)**: Lifetime (RGBA encoded as single float)

Encoding functions like `encodeFloatRG` and `decodeFloatRGBA` pack/unpack float values to/from 8-bit channels with precision loss.

Sources: [src/scene/shader-lib/glsl/chunks/particle/frag/particleInputRgba8.js:1-42](), [src/scene/shader-lib/glsl/chunks/particle/frag/particleOutputRgba8.js:1-40](), [src/scene/particle-system/cpu-updater.js:38-60]()

---

## Property Change Handling

The component distinguishes between "simple" and "complex" property changes to optimize rebuilds:

**Simple Properties** (no rebuild required):
- `emitterExtents`, `emitterRadius`, `loop`, `initialVelocity`, `animSpeed`, `normalMap`, `particleNormal`

**Complex Properties** (trigger `rebuild()`):
- `numParticles`, `lifetime`, `rate`, `emitterShape`, `lighting`, `sort`, `depthWrite`, `screenSpace`, `colorMap`, mesh-related properties

**Graph Properties** (update internal textures):
- All curve/curve-set properties trigger texture regeneration for GPU simulation

Sources: [src/framework/components/particle-system/component.js:19-86]()

---

## Example Configuration

A typical fire particle effect might be configured as:

```javascript
entity.addComponent('particlesystem', {
    numParticles: 100,
    lifetime: 2.0,
    rate: 0.01,
    emitterShape: pc.EMITTERSHAPE_BOX,
    emitterExtents: new pc.Vec3(0.5, 0.1, 0.5),
    
    // Upward motion with randomness
    localVelocityGraph: new pc.CurveSet([
        [0, 0], [0, 0]  // X
    ], [
        [0, 2, 1, 3]    // Y (upward 2-3 m/s)
    ], [
        [0, 0], [0, 0]  // Z
    ]),
    
    // Fade from orange to red to transparent
    colorGraph: new pc.CurveSet([
        [0, 1, 1, 0.8]    // R
    ], [
        [0, 0.5, 1, 0.1]  // G
    ], [
        [0, 0, 1, 0]      // B
    ]),
    alphaGraph: new pc.Curve([0, 1, 1, 0]),
    
    // Grow then shrink
    scaleGraph: new pc.Curve([0, 0.1, 0.5, 1.0, 1, 0.2]),
    
    blendType: pc.BLEND_ADDITIVE,
    depthWrite: false,
    sort: pc.PARTICLESORT_NONE  // GPU simulation
});
```

Sources: [src/framework/components/particle-system/component.js:221-1656]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/scene/camera.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



This page documents advanced rendering techniques and specialized features of the PlayCanvas Engine that extend beyond basic scene rendering. These features enable sophisticated visual effects, performance optimizations, and physically-accurate rendering.

For batching and draw call optimization techniques, see [Batching and Optimization](#7.2). For gaussian splat rendering, see [Gaussian Splatting](#7.1). For standard material properties and shader generation, see [Materials](#3.6) and [Shader System](#3.5).

## Overview

The engine provides several advanced rendering capabilities:

- **Clustered Lighting**: Efficient rendering of hundreds of dynamic lights
- **Advanced Shadow Techniques**: VSM, PCF, PCSS, and cascaded shadow maps
- **Lightmapping**: Runtime baking of static lighting into textures
- **Skeletal Animation**: Skinning with bone AABBs and morph targets
- **Custom Shader Passes**: Specialized rendering modes with shader variants
- **Physical Units**: Physically-based light intensity and camera exposure
- **Environment Lighting**: Image-based lighting with prefiltered cubemaps

## Clustered Lighting

Clustered lighting enables efficient rendering of hundreds of dynamic lights by subdividing the camera frustum into clusters and assigning lights to clusters. This is enabled by default and is the only lighting mode supported on WebGPU.

### Architecture

```mermaid
graph TB
    Scene["Scene<br/>_clusteredLightingEnabled"]
    LightingParams["LightingParams<br/>scene/lighting/lighting-params.js"]
    Lights["Light Instances<br/>scene/light.js"]
    Camera["Camera<br/>Renders Scene"]
    
    Scene -->|"lighting property"| LightingParams
    Lights -->|"clusteredFlags<br/>clusteredData"| LightingParams
    Camera -->|"uses clusters"| LightingParams
    
    LightingParams -->|"cells8, maxLightsPerCell<br/>shadowsEnabled, cookiesEnabled"| Clusters["Light Clusters<br/>3D Grid in Frustum"]
    
    Clusters -->|"culled per cluster"| Rendering["Forward Renderer<br/>Efficient Light Loops"]
    
    style Scene fill:#f9f9f9
    style LightingParams fill:#f9f9f9
    style Clusters fill:#f9f9f9
```

**Clustered Lighting Architecture**

Sources: [src/scene/scene.js:336-339](), [src/scene/scene.js:428-450]()

### Configuration

The Scene exposes clustered lighting configuration through the `lighting` property:

| Property | Type | Description |
|----------|------|-------------|
| `clusteredLightingEnabled` | boolean | Enable/disable clustered lighting (default: true, WebGPU only supports true) |
| `lighting.cells8` | Vec3 | Number of cells in each dimension (8-bit values) |
| `lighting.maxLightsPerCell` | number | Maximum lights per cell (default: 255) |
| `lighting.shadowsEnabled` | boolean | Enable shadow atlas for omni/spot lights |
| `lighting.cookiesEnabled` | boolean | Enable cookie texture atlas |
| `lighting.areaLightsEnabled` | boolean | Enable area light shapes |

```javascript
// Configure clustered lighting
app.scene.lighting.cells8.set(16, 8, 16); // Adjust grid density
app.scene.lighting.maxLightsPerCell = 128; // Limit lights per cell
```

Sources: [src/scene/scene.js:336-339](), [src/framework/components/light/component.js:1-60]()

### Light Properties for Clustering

Each Light stores data for cluster assignment in compressed format:

- `clusteredFlags` - Bitfield encoding light properties (16 bits)
- `clusteredData` - Packed light parameters (Uint32Array[3])
- `clusteredData16` - 16-bit view of clusteredData for efficient encoding

The flags encode: light type, falloff mode, shadow casting, cookie usage, and cookie channel. This data is updated when light properties change and used by the clustering system to efficiently dispatch lights during rendering.

Sources: [src/scene/light.js:159-181](), [src/scene/light.js:408-420]()

## Advanced Shadow Techniques

The engine supports multiple shadow mapping techniques with different quality/performance tradeoffs.

### Shadow Type Comparison

```mermaid
graph LR
    subgraph "Shadow Types"
        PCF1["PCF1<br/>Single Sample<br/>Hard Shadows"]
        PCF3["PCF3<br/>3x3 Filter<br/>Soft Shadows"]
        VSM["VSM<br/>Variance Shadow Map<br/>Blur Filter"]
        PCSS["PCSS<br/>Contact Hardening<br/>Variable Penumbra"]
    end
    
    subgraph "Quality vs Performance"
        PCF1 -->|"Fastest"| Perf1["Low Cost"]
        PCF3 -->|"Balanced"| Perf2["Medium Cost"]
        VSM -->|"Smooth Blur"| Perf3["Medium-High Cost"]
        PCSS -->|"Realistic"| Perf4["Highest Cost"]
    end
    
    subgraph "Format Support"
        PCF1 -.->|"16F or 32F"| Formats1["Depth Texture"]
        PCF3 -.->|"16F or 32F"| Formats2["Depth Texture"]
        VSM -.->|"16F or 32F"| Formats3["Color Texture"]
        PCSS -.->|"32F only"| Formats4["Filterable Depth"]
    end
```

**Shadow Type Comparison**

Sources: [src/scene/light.js:7-18](), [src/scene/light.js:483-524]()

### Shadow Type Configuration

Shadow types are configured per-light via the `shadowType` property:

| Constant | Description | Requirements |
|----------|-------------|--------------|
| `SHADOW_PCF1_16F` / `SHADOW_PCF1_32F` | Single sample, hard shadows | Basic depth texture |
| `SHADOW_PCF3_16F` / `SHADOW_PCF3_32F` | 3×3 PCF filter, soft shadows | Basic depth texture |
| `SHADOW_VSM_16F` / `SHADOW_VSM_32F` | Variance shadow maps with blur | Half-float or float renderable |
| `SHADOW_PCSS_32F` | PCSS contact hardening | Float filterable textures |

The Light class automatically falls back to supported shadow types based on device capabilities:

```javascript
// Light selects best available shadow type
light.shadowType = SHADOW_PCSS_32F; // Falls back to PCF3 if not supported
```

Sources: [src/scene/light.js:483-524](), [src/framework/components/light/component.js:1-60]()

### Cascaded Shadow Maps (Directional Lights)

Directional lights support cascaded shadow maps (CSM) to improve shadow quality over large distances by splitting the view frustum into multiple cascades.

```mermaid
graph TD
    Frustum["Camera Frustum"]
    Frustum -->|"split by distance"| C1["Cascade 1<br/>Near: High Detail"]
    Frustum -->|"split by distance"| C2["Cascade 2<br/>Medium Distance"]
    Frustum -->|"split by distance"| C3["Cascade 3<br/>Far Distance"]
    Frustum -->|"split by distance"| C4["Cascade 4<br/>Very Far: Low Detail"]
    
    C1 -->|"viewport [0,0,0.5,0.5]"| Atlas["Shadow Atlas<br/>2048x2048"]
    C2 -->|"viewport [0,0.5,0.5,0.5]"| Atlas
    C3 -->|"viewport [0.5,0,0.5,0.5]"| Atlas
    C4 -->|"viewport [0.5,0.5,0.5,0.5]"| Atlas
    
    Atlas --> Shader["Shader Samples<br/>Correct Cascade"]
```

**Cascaded Shadow Maps Layout**

| Property | Type | Description |
|----------|------|-------------|
| `numCascades` | number | Number of cascades (1-4) |
| `cascadeDistribution` | number | Linear (0.0) to logarithmic (1.0) split |
| `cascadeBlend` | number | Blend factor between cascades (0.0-1.0) |
| `shadowDistance` | number | Maximum shadow rendering distance |

Sources: [src/scene/light.js:49-55](), [src/scene/light.js:372-384](), [src/framework/components/light/component.js:385-425]()

### PCSS Soft Shadows

PCSS (Percentage-Closer Soft Shadows) provides realistic contact-hardening shadows where the penumbra size varies based on distance from the shadow caster.

| Property | Type | Description |
|----------|------|-------------|
| `penumbraSize` | number | Size of the penumbra in world units |
| `shadowSamples` | number | Number of PCF samples (quality) |
| `shadowBlockerSamples` | number | Number of blocker search samples |
| `penumbraFalloff` | number | Falloff exponent for penumbra |

The PCSS implementation uses two-stage sampling: blocker search followed by variable-size PCF filtering. The `_softShadowParams` Float32Array stores these parameters for shader access.

Sources: [src/scene/light.js:278-282](), [src/scene/light.js:345-360](), [src/scene/light.js:662-677]()

## Lightmapping

The engine supports runtime lightmap baking, allowing static lighting to be baked into textures for improved performance.

```mermaid
graph TB
    subgraph "Lightmap Configuration"
        Scene["Scene Settings"]
        Scene --> LMSize["lightmapSizeMultiplier<br/>lightmapMaxResolution"]
        Scene --> LMMode["lightmapMode<br/>BAKE_COLOR or BAKE_COLORDIR"]
        Scene --> LMFilter["lightmapFilterEnabled<br/>Bilateral Filter"]
        Scene --> Ambient["ambientBake<br/>ambientBakeNumSamples"]
    end
    
    subgraph "Component Setup"
        Model["ModelComponent"]
        Light["LightComponent"]
        Model --> LMComp["lightmapped: true<br/>castShadowsLightmap: true"]
        Light --> LMLight["bake: true<br/>bakeNumSamples<br/>bakeArea (penumbra)"]
    end
    
    subgraph "Baking Process"
        Lightmapper["Lightmapper<br/>framework/lightmapper"]
        Lightmapper --> Bake["lightmapper.bake()"]
        Bake --> LMTextures["Lightmap Textures<br/>Per-Model UV1"]
    end
    
    Scene --> Lightmapper
    Model --> Lightmapper
    Light --> Lightmapper
    
    LMTextures --> Runtime["Runtime Rendering<br/>Multiplies Lightmap × Material"]
    
    style Scene fill:#f9f9f9
    style Lightmapper fill:#f9f9f9
```

**Lightmap Baking Architecture**

Sources: [src/scene/scene.js:145-236](), [src/framework/components/model/component.js:459-475]()

### Scene Lightmap Settings

| Property | Type | Description |
|----------|------|-------------|
| `lightmapMode` | number | `BAKE_COLOR` or `BAKE_COLORDIR` (with directional info) |
| `lightmapSizeMultiplier` | number | Resolution multiplier (default: 1) |
| `lightmapMaxResolution` | number | Maximum texture size (default: 2048) |
| `lightmapHDR` | boolean | Use HDR format for smoother results |
| `lightmapFilterEnabled` | boolean | Bilateral filter to reduce noise |
| `lightmapFilterRange` | number | Filter spatial range (default: 10) |
| `lightmapFilterSmoothness` | number | Filter color sensitivity (default: 0.2) |

Sources: [src/scene/scene.js:192-236](), [src/scene/scene.js:547-583]()

### Ambient Light Baking

Ambient light from skybox or scene ambient color can be baked into lightmaps:

| Property | Type | Description |
|----------|------|-------------|
| `ambientBake` | boolean | Enable ambient light baking |
| `ambientBakeNumSamples` | number | Hemisphere samples (1-255) |
| `ambientBakeSpherePart` | number | Portion of sphere as light source (0.0-1.0) |
| `ambientBakeOcclusionBrightness` | number | AO brightness adjustment (-1 to 1) |
| `ambientBakeOcclusionContrast` | number | AO contrast adjustment (-1 to 1) |

Sources: [src/scene/scene.js:145-167](), [src/scene/scene.js:382-420]()

### Model Component Lightmap Properties

Components opt into lightmapping:

```javascript
entity.model.lightmapped = true; // Receives baked lighting
entity.model.castShadowsLightmap = true; // Casts shadows during baking
entity.model.lightmapSizeMultiplier = 2.0; // 2x resolution for this model
```

Sources: [src/framework/components/model/component.js:459-475](), [src/framework/components/model/component.js:559-576]()

### Light Baking Properties

Lights configure their contribution to lightmaps:

| Property | Type | Description |
|----------|------|-------------|
| `bake` | boolean | Include in lightmap baking |
| `bakeDir` | boolean | Contribute to directional lightmaps |
| `bakeNumSamples` | number | Samples for this light (1-255) |
| `bakeArea` | number | Penumbra angle for soft shadows (directional only) |

Sources: [src/scene/light.js:212-216](), [src/framework/components/light/component.js:427-467]()

## Skinning and Morphing

The engine supports skeletal animation via skinning and blend shape animation via morph targets.

### Skinning Architecture

```mermaid
graph TB
    subgraph "Skin Data"
        Skin["Skin<br/>scene/skin.js"]
        Skin --> IBP["inverseBindPose: Mat4[]<br/>boneNames: string[]"]
    end
    
    subgraph "Skinning Instance"
        SkinInstance["SkinInstance<br/>scene/skin-instance.js"]
        SkinInstance --> Bones["bones: GraphNode[]<br/>Resolved from names"]
        SkinInstance --> BoneTexture["Bone Texture<br/>Mat4 palette as texture"]
    end
    
    subgraph "Mesh Configuration"
        Mesh["Mesh<br/>scene/mesh.js"]
        Mesh --> BoneAabb["boneAabb: BoundingBox[]<br/>Per-bone bounds"]
        Mesh --> VertexData["SEMANTIC_BLENDINDICES<br/>SEMANTIC_BLENDWEIGHT"]
    end
    
    subgraph "Rendering"
        MeshInstance["MeshInstance<br/>scene/mesh-instance.js"]
        MeshInstance --> SkinInstance
        MeshInstance --> Mesh
        SkinInstance --> Shader["Skinning Shader<br/>Matrix palette lookup"]
    end
    
    Skin -->|"shared"| SkinInstance
    Mesh -->|"shared"| MeshInstance
    
    style Skin fill:#f9f9f9
    style Mesh fill:#f9f9f9
```

**Skinning Data Flow**

Sources: [src/scene/skin.js:1-29](), [src/scene/mesh.js:442-568]()

### Bone AABBs

The Mesh class computes per-bone AABBs to enable efficient culling of skinned objects. These bounds are calculated during initialization and account for morph target deformations if present.

The `_initBoneAabbs` method:
1. Iterates through vertices
2. For each vertex, reads blend weights and indices
3. Expands the AABB of each influencing bone
4. Accounts for maximum morph displacement if morph targets exist
5. Handles normalized position data (INT8, UINT8, INT16, UINT16)

Sources: [src/scene/mesh.js:442-568]()

### Morph Targets

Morph targets (blend shapes) are stored in the Morph class and applied via MorphInstance. The system supports:

- Delta positions, normals, and tangents
- CPU or GPU-based blending
- Multiple morph targets with per-target weights
- Automatic AABB expansion to account for maximum deformation

The Mesh stores a reference to the Morph via the `morph` property (reference counted). Each MeshInstance with morphing has a corresponding MorphInstance that manages blend weights.

Sources: [src/scene/mesh.js:360-382](), [src/framework/components/model/component.js:428-436]()

## Custom Shader Passes

Cameras can use custom shader passes to render with specialized shader variants. This enables effects like rendering to different buffers, using simplified shaders for reflections, or implementing custom rendering techniques.

```mermaid
graph TB
    Camera["CameraComponent"]
    Camera -->|"setShaderPass(name)"| ShaderPass["ShaderPass.allocate()<br/>scene/shader-pass.js"]
    
    ShaderPass --> PassInfo["ShaderPassInfo<br/>name, index, isForward"]
    PassInfo --> Define["Shader Define<br/>e.g., CUSTOM_PASS"]
    
    Camera -->|"shaderPassInfo"| Render["Rendering"]
    
    Material["Material<br/>onUpdateShader callback"]
    Material -->|"options.pass === passId"| ModifyShader["Modify Shader Options<br/>Disable features, etc."]
    
    Render --> Material
    
    style Camera fill:#f9f9f9
    style Material fill:#f9f9f9
```

**Custom Shader Pass Flow**

Sources: [src/framework/components/camera/component.js:144-206]()

### Usage

```javascript
// Create custom shader pass
const passId = camera.setShaderPass('reflection_pass');
// This adds define: REFLECTION_PASS_PASS to shaders

// Modify shader compilation for this pass
material.onUpdateShader = function(options) {
    if (options.pass === passId) {
        // Use simpler shader for reflections
        options.litOptions.normalMapEnabled = false;
        options.litOptions.useSpecular = false;
    }
    return options;
};
```

Available built-in passes include: `SHADERPASS_FORWARD`, `SHADERPASS_ALBEDO`, `SHADERPASS_OPACITY`, `SHADERPASS_WORLDNORMAL`, `SHADERPASS_SPECULARITY`, `SHADERPASS_GLOSS`, `SHADERPASS_METALNESS`, `SHADERPASS_AO`, `SHADERPASS_EMISSION`, `SHADERPASS_LIGHTING`, `SHADERPASS_UV0`.

Sources: [src/framework/components/camera/component.js:144-196]()

## Physical Units

The engine supports physically-based lighting using real-world units for lights and cameras, providing consistent and predictable lighting behavior.

```mermaid
graph LR
    subgraph "Scene Configuration"
        Scene["Scene<br/>physicalUnits: true"]
        Scene --> Exposure["exposure: ignored<br/>Uses camera aperture"]
    end
    
    subgraph "Light Configuration"
        Light["Light<br/>usePhysicalUnits: true"]
        Light --> Lum["luminance (lm/m²)<br/>Replaces intensity"]
        Light --> Area["Light area/angle<br/>Affects luminance"]
    end
    
    subgraph "Camera Configuration"
        Camera["Camera"]
        Camera --> Aperture["aperture (f-stops)<br/>Default: 16"]
        Camera --> Shutter["shutter (seconds)<br/>Default: 1/1000"]
        Camera --> ISO["sensitivity (ISO)<br/>Default: 1000"]
    end
    
    Scene --> CalcExposure["EV = log2(aperture² / shutter × ISO/100)<br/>Final Exposure"]
    Light --> CalcLuminance["Luminance Calculations<br/>Area light equations"]
    Camera --> CalcExposure
    
    CalcExposure --> Shader["Shader Applies<br/>Physical Exposure"]
    CalcLuminance --> Shader
    
    style Scene fill:#f9f9f9
    style Light fill:#f9f9f9
    style Camera fill:#f9f9f9
```

**Physical Units System**

Sources: [src/scene/scene.js:247-251](), [src/scene/light.js:472-481](), [src/scene/camera.js:407-419]()

### Enabling Physical Units

```javascript
// Enable physical units on scene
app.scene.physicalUnits = true;

// Light now uses luminance instead of intensity
light.usePhysicalUnits = true;
light.luminance = 20000; // lm/m² (typical for sunlight)

// Camera exposure is calculated from physical parameters
camera.aperture = 16; // f/16 (f-stop)
camera.shutter = 1 / 1000; // 1ms exposure time
camera.sensitivity = 1000; // ISO 1000
```

When `physicalUnits` is enabled:
- Light `intensity` is ignored, `luminance` is used instead
- Scene `exposure` is ignored, camera physical parameters determine exposure
- Area light shapes affect the effective luminance
- Spot light cone angle affects luminance (solid angle)

Sources: [src/framework/components/camera/component.js:311-328](), [src/framework/components/light/component.js:212-230](), [src/scene/scene.js:247-251]()

## Environment Lighting

The engine supports image-based lighting (IBL) using prefiltered cubemaps for both specular reflections and diffuse irradiance.

```mermaid
graph TB
    subgraph "Input"
        SkyboxCube["Skybox Cubemap<br/>_skyboxCubeMap"]
        Prefiltered["6 Prefiltered Cubemaps<br/>_prefilteredCubemaps[0-5]"]
    end
    
    subgraph "Environment Atlas"
        EnvAtlas["Environment Atlas<br/>_envAtlas<br/>2D Texture"]
        Internal["_internalEnvAtlas<br/>Generated from cubemaps"]
    end
    
    subgraph "Scene Usage"
        Skybox["Skybox Rendering<br/>skyboxMip, skyboxRotation"]
        IBL["Image-Based Lighting<br/>Specular reflections"]
    end
    
    SkyboxCube -->|"mip 0"| Skybox
    Prefiltered -->|"EnvLighting.generatePrefilteredAtlas()"| Internal
    Internal --> EnvAtlas
    
    EnvAtlas --> IBL
    Prefiltered -->|"or individual cubemaps"| IBL
    
    Scene["Scene Properties"]
    Scene --> SkyInt["skyboxIntensity / skyboxLuminance"]
    Scene --> SkyHigh["skyboxHighlightMultiplier<br/>Enhance bright areas for bloom"]
    Scene --> SkyRot["skyboxRotation: Quat<br/>_skyboxRotationMat3"]
    
    SkyInt --> Skybox
    SkyHigh --> Skybox
    SkyRot --> Skybox
    
    style EnvAtlas fill:#f9f9f9
    style Scene fill:#f9f9f9
```

**Environment Lighting Architecture**

Sources: [src/scene/scene.js:256-268](), [src/scene/scene.js:453-488](), [src/scene/scene.js:585-625]()

### Setting Environment Lighting

The `setSkybox` method accepts an array where:
- `cubemaps[0]` - Base skybox cubemap for rendering (mip 0)
- `cubemaps[1]` - Either an environment atlas texture or the first prefiltered cubemap
- `cubemaps[2-6]` - Remaining prefiltered cubemaps (if not using atlas)

```javascript
// Using prefiltered cubemaps
scene.setSkybox([
    skyboxCubemap,
    prefiltered128,
    prefiltered64,
    prefiltered32,
    prefiltered16,
    prefiltered8,
    prefiltered4
]);

// Or using environment atlas
scene.setSkybox([skyboxCubemap, envAtlas]);
```

Sources: [src/scene/scene.js:872-895]()

### Skybox Properties

| Property | Type | Description |
|----------|------|-------------|
| `skyboxIntensity` | number | Multiplier for skybox brightness (non-physical) |
| `skyboxLuminance` | number | Luminance in lm/m² (physical units mode) |
| `skyboxMip` | number | Mip level to display (0-5, uses prefiltered cubemaps) |
| `skyboxRotation` | Quat | Rotation applied to skybox sampling |
| `skyboxHighlightMultiplier` | number | Multiplier after clipping to enhance bloom |

The skybox supports rotation via quaternion, which is converted to a 3×3 matrix for shader use. The rotation shader code is only included when rotation is non-identity to avoid overhead.

Sources: [src/scene/scene.js:648-770](), [src/scene/scene.js:712-726]()

### Prefiltered Cubemaps vs Environment Atlas

The engine supports two approaches for storing prefiltered environment data:

1. **Six Prefiltered Cubemaps**: Traditional approach with separate cubemaps for each roughness level (128×128, 64×64, 32×32, 16×16, 8×8, 4×4)

2. **Environment Atlas**: Single 2D texture containing all prefiltered data in an optimized layout, generated via `EnvLighting.generatePrefilteredAtlas()`

The atlas approach uses less memory and provides more efficient sampling. The `_internalEnvAtlas` is automatically generated and managed by the Scene when prefiltered cubemaps are provided.

Sources: [src/scene/scene.js:315-316](), [src/scene/scene.js:470-475](), [src/scene/scene.js:590-615]()

---

# Page: Gaussian Splatting

# Gaussian Splatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/scene/camera.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



## Overview

Gaussian Splatting is a rendering technique that represents 3D scenes as collections of 3D Gaussian primitives (splats). Each splat is defined by a position, rotation, scale, color, and opacity. The PlayCanvas Engine provides `GSplatComponent` for rendering gaussian splat point clouds on entities.

The system includes:
- **Component System**: `GSplatComponent` and `GSplatComponentSystem` for entity integration
- **Asset Handler**: `GSplatHandler` for loading PLY and SOGS format files
- **Data Formats**: Support for uncompressed PLY, compressed PLY, and SOGS
- **Rendering Pipeline**: GPU-accelerated rendering with automatic depth sorting
- **View Dependence**: Spherical harmonics for directional appearance variation

**Sources:** [src/framework/application.js:30](), [src/framework/application.js:186]()

---

## Component System Integration

The Gaussian Splatting system integrates with the PlayCanvas component architecture through `GSplatComponent` and `GSplatComponentSystem`.

### Registration in Application

```mermaid
graph TB
    Application["Application<br/>constructor"]
    
    subgraph "Component Systems"
        GSplatComponentSystem["GSplatComponentSystem"]
        ModelComponentSystem["ModelComponentSystem"]
        CameraComponentSystem["CameraComponentSystem"]
    end
    
    subgraph "Resource Handlers"
        GSplatHandler["GSplatHandler"]
        ModelHandler["ModelHandler"]
        TextureHandler["TextureHandler"]
    end
    
    Application -->|registers| GSplatComponentSystem
    Application -->|registers| GSplatHandler
    
    GSplatComponentSystem -.manages.-> GSplatComponent["GSplatComponent"]
    GSplatHandler -.loads.-> GSplatAsset["Asset<br/>type: 'gsplat'"]
    GSplatAsset -.resource.-> GSplatResource["GSplatResource"]
    GSplatComponent -.references.-> GSplatAsset
```

**Sources:** [src/framework/application.js:30](), [src/framework/application.js:42](), [src/framework/application.js:186](), [src/framework/application.js:216]()

### GSplatComponent Usage

`GSplatComponent` enables an entity to render gaussian splat point clouds. The component references a gsplat asset and manages the rendering instance.

**Adding to an Entity:**

```javascript
const entity = new pc.Entity();
entity.addComponent('gsplat', {
    asset: gsplatAssetId,
    layers: [pc.LAYERID_WORLD]
});
```

**Component Properties:**

The component system follows the same pattern as other rendering components like `ModelComponent`. Key configuration includes:
- Asset reference (PLY or SOGS file)
- Layer assignment for rendering order
- Material customization options

The component internally creates a `GSplatInstance` which manages the rendering resources and integration with the scene's layer composition.

**Sources:** [src/framework/application.js:186](), [src/framework/components/model/component.js:1-50]()

---

## Asset Handling

Gaussian Splat assets are loaded through the `GSplatHandler` which delegates to format-specific parsers.

### Asset Handler Architecture

```mermaid
graph TB
    subgraph "Asset System"
        AssetRegistry["AssetRegistry"]
        GSplatAsset["Asset<br/>type: 'gsplat'"]
    end
    
    subgraph "Handler and Parsers"
        GSplatHandler["GSplatHandler"]
        PlyParser["PlyParser"]
        SogsParser["SogsParser"]
    end
    
    subgraph "Format Detection"
        DetectFormat["Detect Format<br/>by extension"]
        PlyExtension[".ply"]
        SogsExtension[".sogs"]
    end
    
    subgraph "Parser Output"
        GSplatResource["GSplatResource"]
        GSplatCompressedResource["GSplatCompressedResource"]
        GSplatSogsResource["GSplatSogsResource"]
    end
    
    AssetRegistry -->|load| GSplatAsset
    GSplatAsset --> GSplatHandler
    GSplatHandler --> DetectFormat
    
    DetectFormat --> PlyExtension
    DetectFormat --> SogsExtension
    
    PlyExtension --> PlyParser
    SogsExtension --> SogsParser
    
    PlyParser -->|uncompressed| GSplatResource
    PlyParser -->|compressed| GSplatCompressedResource
    SogsParser -->|GPU format| GSplatSogsResource
    
    GSplatResource -.stored in.-> GSplatAsset
    GSplatCompressedResource -.stored in.-> GSplatAsset
    GSplatSogsResource -.stored in.-> GSplatAsset
```

**Sources:** [src/framework/application.js:216](), [src/framework/handlers/gsplat.js:1-50]()

### Supported File Formats

The engine supports three gaussian splat formats:

| Format | Extension | Compression | Best Use Case |
|--------|-----------|-------------|---------------|
| **Uncompressed PLY** | `.ply` | None | Development, editing |
| **Compressed PLY** | `.ply` | 8-16x | Network delivery |
| **SOGS** | `.sogs` | 8-16x + texture | Production, GPU-optimized |

The handler automatically detects the format based on file extension and content. PLY files can be either uncompressed or compressed (detected during parsing). SOGS files consist of a `meta.json` and texture files.

**Sources:** [src/framework/parsers/ply.js:1-50](), [src/framework/parsers/sogs.js:1-50]()

---

## Data Format Architecture

The engine supports three Gaussian Splat data formats, each represented by a distinct class with a common interface for iteration and bounding calculations.

### Format Class Hierarchy

```mermaid
graph TB
    subgraph "Data Formats"
        GSplatData["GSplatData<br/>(Uncompressed PLY)"]
        GSplatCompressedData["GSplatCompressedData<br/>(Compressed PLY)"]
        GSplatSogsData["GSplatSogsData<br/>(SOGS)"]
    end
    
    subgraph "Common Interface"
        createIter["createIter(p, r, s, c, sh)"]
        calcAabb["calcAabb(result)"]
        getCenters["getCenters()"]
        shBands["shBands property"]
    end
    
    subgraph "Iterators"
        SplatIterator["SplatIterator"]
        SplatCompressedIterator["SplatCompressedIterator"]
        GSplatSogsIterator["GSplatSogsIterator"]
    end
    
    GSplatData --> createIter
    GSplatCompressedData --> createIter
    GSplatSogsData --> createIter
    
    GSplatData --> calcAabb
    GSplatCompressedData --> calcAabb
    GSplatSogsData --> calcAabb
    
    GSplatData --> getCenters
    GSplatCompressedData --> getCenters
    GSplatSogsData --> getCenters
    
    GSplatData --> shBands
    GSplatCompressedData --> shBands
    GSplatSogsData --> shBands
    
    GSplatData -.creates.-> SplatIterator
    GSplatCompressedData -.creates.-> SplatCompressedIterator
    GSplatSogsData -.creates.-> GSplatSogsIterator
```

**Sources:** [src/scene/gsplat/gsplat-data.js:95-479](), [src/scene/gsplat/gsplat-compressed-data.js:96-366](), [src/scene/gsplat/gsplat-sogs-data.js:151-562]()

### GSplatData (Uncompressed PLY)

`GSplatData` stores Gaussian Splat data in uncompressed floating-point format. Each splat contains position, rotation quaternion, scale, base color/opacity, and optional spherical harmonics coefficients.

| Property | Type | Description |
|----------|------|-------------|
| `elements` | `PlyElement[]` | PLY element data including 'vertex' element |
| `numSplats` | `number` | Total count of Gaussian splats |
| `comments` | `string[]` | File header comments |
| `shBands` | `number` | Number of spherical harmonics bands (0-3) |

**Key Methods:**
- `createIter(p, r, s, c, sh)` - Returns `SplatIterator` for reading splat data [src/scene/gsplat/gsplat-data.js:160-162]()
- `calcAabb(result, pred)` - Calculates bounding box [src/scene/gsplat/gsplat-data.js:172-223]()
- `getCenters()` - Returns `Float32Array` of splat centers for sorting [src/scene/gsplat/gsplat-data.js:265-277]()
- `reorderData()` - Applies Morton order for GPU cache coherency [src/scene/gsplat/gsplat-data.js:474-476]()

**Sources:** [src/scene/gsplat/gsplat-data.js:95-479]()

### GSplatCompressedData (Compressed PLY)

`GSplatCompressedData` stores splats using quantized values packed into chunks of 256 splats, achieving 8-16x memory reduction.

| Property | Type | Description |
|----------|------|-------------|
| `chunkData` | `Float32Array` | Min/max bounds per chunk |
| `vertexData` | `Uint32Array` | Packed splat data (4 uint32 per splat) |
| `shData0`, `shData1`, `shData2` | `Uint8Array` | Optional quantized spherical harmonics |
| `shBands` | `number` | Number of SH bands (0-3) |

**Bit-field Packing:**
- Position: 11-10-11 bits
- Rotation: 2-10-10-10 bits (quaternion with largest component flag)
- Scale: 11-10-11 bits
- Color: 8-8-8-8 bits (RGBA)

The `decompress()` method converts to uncompressed `GSplatData` format [src/scene/gsplat/gsplat-compressed-data.js:290-365]().

**Sources:** [src/scene/gsplat/gsplat-compressed-data.js:96-368]()

### GSplatSogsData (SOGS Format)

`GSplatSogsData` stores splat data as GPU textures for optimal rendering performance. The format uses codebooks for quantization and supports versions 1 and 2.

**Texture Storage:**

| Property | Type | Description |
|----------|------|-------------|
| `means_l`, `means_u` | `Texture` | Position data (lower/upper bytes) |
| `quats` | `Texture` | Rotation quaternions |
| `scales` | `Texture` | Scale values |
| `sh0` | `Texture` | Base color/opacity |
| `sh_centroids` | `Texture` | SH coefficient palette |
| `sh_labels` | `Texture` | SH palette indices per splat |

**GPU Processing:**

SOGS data requires GPU-side processing via `prepareGpuData()` [src/scene/gsplat/gsplat-sogs-data.js:502-554]():

1. Center generation [src/scene/gsplat/gsplat-sogs-data.js:349-410]()
2. Data packing and reordering [src/scene/gsplat/gsplat-sogs-data.js:413-463]()
3. Spherical harmonics palette processing [src/scene/gsplat/gsplat-sogs-data.js:465-500]()

The `decompress()` method converts to `GSplatData` format [src/scene/gsplat/gsplat-sogs-data.js:262-347]().

**Sources:** [src/scene/gsplat/gsplat-sogs-data.js:151-562]()

---

## Loading Pipeline

### Asset Loading Flow

The `GSplatHandler` delegates to format-specific parsers based on file extension.

```mermaid
graph TB
    subgraph "Asset Request"
        AssetRegistry["Asset Registry"]
        PlyAsset["PLY Asset<br/>type: 'gsplat'"]
        SogsAsset["SOGS Asset<br/>type: 'gsplat'"]
    end
    
    subgraph "Parsers"
        PlyParser["PlyParser"]
        SogsParser["SogsParser"]
    end
    
    subgraph "File Reading"
        readPly["readPly()<br/>Streaming Parser"]
        StreamBuf["StreamBuf<br/>Chunked Reader"]
        parseHeader["parseHeader()"]
    end
    
    subgraph "Format Detection"
        isCompressed["isCompressedPly()"]
        isFloat["isFloatPly()"]
        readCompressed["readCompressedPly()"]
        readFloat["readFloatPly()"]
        readGeneral["readGeneralPly()"]
    end
    
    subgraph "SOGS Loading"
        loadMeta["Load meta.json"]
        loadTextures["loadTextures()"]
        combineProgress["combineProgress()"]
        TextureAssets["Texture Assets<br/>means_l, means_u, etc."]
    end
    
    subgraph "Data Objects"
        GSplatData["GSplatData"]
        GSplatCompressedData["GSplatCompressedData"]
        GSplatSogsData["GSplatSogsData"]
    end
    
    subgraph "Resource Objects"
        GSplatResource["GSplatResource"]
        GSplatCompressedResource["GSplatCompressedResource"]
        GSplatSogsResource["GSplatSogsResource"]
    end
    
    AssetRegistry --> PlyAsset
    AssetRegistry --> SogsAsset
    
    PlyAsset --> PlyParser
    SogsAsset --> SogsParser
    
    PlyParser --> readPly
    readPly --> StreamBuf
    StreamBuf --> parseHeader
    parseHeader --> isCompressed
    parseHeader --> isFloat
    
    isCompressed -->|true| readCompressed
    isFloat -->|true| readFloat
    isCompressed -->|false| readGeneral
    
    readCompressed --> GSplatCompressedData
    readFloat --> GSplatData
    readGeneral --> GSplatData
    
    SogsParser --> loadMeta
    loadMeta --> loadTextures
    loadTextures --> combineProgress
    loadTextures --> TextureAssets
    TextureAssets --> GSplatSogsData
    
    GSplatData -->|asset.data.reorder| reorderData["reorderData()"]
    reorderData --> GSplatData
    
    GSplatData -->|decompress=false| GSplatResource
    GSplatCompressedData -->|decompress=false| GSplatCompressedResource
    GSplatCompressedData -->|decompress=true| GSplatResource
    GSplatSogsData -->|decompress=false| GSplatSogsResource
    GSplatSogsData -->|decompress=true| GSplatResource
```

**Sources:** [src/framework/parsers/ply.js:567-644](), [src/framework/parsers/sogs.js:84-225]()

### PLY Parser

`PlyParser` handles PLY files with streaming parsing for large files.

**Loading Steps:**

1. Stream initialization with `StreamBuf` [src/framework/parsers/ply.js:496]()
2. Header parsing and format detection [src/framework/parsers/ply.js:499-533]()
3. Format-specific reading:
   - Compressed PLY [src/framework/parsers/ply.js:211-241]()
   - Float PLY (fast path) [src/framework/parsers/ply.js:243-247]()
   - General PLY (fallback) [src/framework/parsers/ply.js:391-439]()
4. Optional Morton order reordering [src/framework/parsers/ply.js:616-620]()
5. Resource construction [src/framework/parsers/ply.js:623-626]()

**Sources:** [src/framework/parsers/ply.js:1-644]()

### SOGS Parser

`SogsParser` handles SOGS format consisting of `meta.json` and texture files.

**Loading Steps:**

1. Load `meta.json` metadata [src/framework/parsers/sogs.js:214-220]()
2. Convert v1 to v2 format if needed [src/framework/parsers/sogs.js:44-77]()
3. Create texture assets [src/framework/parsers/sogs.js:114-134]()
4. Load textures in parallel [src/framework/parsers/sogs.js:151-154]()
5. Assemble `GSplatSogsData` [src/framework/parsers/sogs.js:157-166]()
6. Run GPU preparation [src/framework/parsers/sogs.js:174]()
7. Create resource [src/framework/parsers/sogs.js:179-181]()

**Sources:** [src/framework/parsers/sogs.js:84-225]()

---

## Rendering Pipeline Integration

The rendering pipeline integrates gaussian splats through `GSplatInstance`, which manages materials, sorting, and mesh instance creation.

### Rendering Architecture

```mermaid
graph TB
    subgraph "Resource Layer"
        GSplatResource["GSplatResource"]
        GSplatSogsResource["GSplatSogsResource"]
        GSplatCompressedResource["GSplatCompressedResource"]
        
        GSplatData2["GSplatData"]
        GSplatSogsData2["GSplatSogsData"]
        GSplatCompressedData2["GSplatCompressedData"]
    end
    
    subgraph "Instance Layer"
        GSplatInstance["GSplatInstance"]
        MeshInstance["MeshInstance<br/>instancing enabled"]
        ShaderMaterial["ShaderMaterial<br/>gsplatVS/gsplatPS"]
        OrderTexture["orderTexture<br/>(PIXELFORMAT_R32U)"]
    end
    
    subgraph "Sorting System"
        GSplatSorter["GSplatSorter"]
        SortWorker["SortWorker<br/>Web Worker"]
        CentersArray["centers: Float32Array"]
    end
    
    subgraph "Rendering Components"
        VertexBuffer["mesh.vertexBuffers"]
        IndexBuffer["mesh.indexBuffer"]
        InstanceBuffer["instanceIndices<br/>VertexBuffer"]
    end
    
    subgraph "Optional: High Quality SH"
        GSplatResolveSH["GSplatResolveSH<br/>SOGS only"]
        ShResolutionRT["SH Resolution<br/>RenderTarget"]
    end
    
    GSplatResource --> GSplatData2
    GSplatSogsResource --> GSplatSogsData2
    GSplatCompressedResource --> GSplatCompressedData2
    
    GSplatResource --> GSplatInstance
    GSplatSogsResource --> GSplatInstance
    GSplatCompressedResource --> GSplatInstance
    
    GSplatInstance --> MeshInstance
    GSplatInstance --> ShaderMaterial
    GSplatInstance --> OrderTexture
    GSplatInstance --> GSplatSorter
    
    GSplatInstance -->|highQualitySH=true| GSplatResolveSH
    GSplatResolveSH --> ShResolutionRT
    
    GSplatSorter --> SortWorker
    GSplatSorter --> CentersArray
    SortWorker -->|updated event| OrderTexture
    
    GSplatInstance -.configures.-> VertexBuffer
    GSplatInstance -.configures.-> IndexBuffer
    GSplatInstance -.configures.-> InstanceBuffer
    
    MeshInstance -->|renders with| ShaderMaterial
    ShaderMaterial -->|reads| OrderTexture
```

**Sources:** [src/scene/gsplat/gsplat-instance.js:24-263]()

### GSplatInstance

`GSplatInstance` manages rendering, sorting, and material configuration for gaussian splats.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `resource` | `GSplatResourceBase` | The splat resource (data + GPU resources) |
| `orderTexture` | `Texture` | R32U texture with sorted splat indices |
| `meshInstance` | `MeshInstance` | Mesh instance for rendering |
| `sorter` | `GSplatSorter` | Web worker sorting manager |

**Material Configuration:**

The `configureMaterial()` method sets shader parameters [src/scene/gsplat/gsplat-instance.js:172-184]():
- Shader defines for data format
- Order texture binding
- Alpha clipping threshold
- Dithering mode (bluenoise/bayer/none)
- Blend mode and depth write

**Frame Update:**

The `update()` method executes each frame [src/scene/gsplat/gsplat-instance.js:229-243]():
1. Check visibility by cameras
2. Sort splats by first camera
3. Optionally resolve spherical harmonics
4. Clear camera list

**Sources:** [src/scene/gsplat/gsplat-instance.js:24-263]()

### Shader Material

Gaussian splats render using specialized shaders (`gsplatVS` and `gsplatPS`) configured through `ShaderMaterial`.

**Material Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `splatOrder` | `Texture` | Sorted splat indices (R32U format) |
| `numSplats` | `number` | Visible splat count |
| `viewport` | `number[2]` | Render target dimensions |
| `alphaClip` | `number` | Alpha threshold |

**Dithering Modes:**
- `DITHER_NONE` - Alpha blending
- `DITHER_BLUENOISE` - Blue noise stochastic transparency
- `DITHER_BAYER` - Bayer matrix dithering

**Sources:** [src/scene/gsplat/gsplat-material.js:1-56](), [src/scene/gsplat/gsplat-instance.js:172-184]()

---

## Depth Sorting

Gaussian splats require back-to-front sorting for correct alpha blending. The engine uses web worker-based sorting with ping-pong buffers.

### Sorting Architecture

```mermaid
graph TB
    subgraph "Main Thread"
        GSplatInstance2["GSplatInstance"]
        GSplatSorter2["GSplatSorter"]
        OrderTexture2["orderTexture<br/>Texture (R32U)"]
        
        CameraUpdate["Camera Position/Direction<br/>Updated Each Frame"]
        UploadTexture["orderTexture.upload()"]
    end
    
    subgraph "Web Worker Thread"
        SortWorker2["SortWorker"]
        CentersData["centers: Float32Array<br/>(x, y, z per splat)"]
        ChunksData["chunks: Float32Array<br/>(x, y, z, radius per 256 splats)"]
        OrderBuffer["order: Uint32Array<br/>(splat indices)"]
        
        CalcDistances["Calculate Distances<br/>dot(center - cameraPos, cameraDir)"]
        Histogram["Histogram Binning<br/>numBins=32"]
        CountingSort["Counting Sort<br/>O(n) complexity"]
        BinarySearch["Binary Search<br/>Find behind-camera cutoff"]
    end
    
    subgraph "Ping-Pong Buffers"
        BufferA["OrderBuffer A<br/>(Main Thread)"]
        BufferB["OrderBuffer B<br/>(Worker Thread)"]
    end
    
    GSplatInstance2 -->|sort()| CameraUpdate
    CameraUpdate -->|setCamera()| GSplatSorter2
    
    GSplatSorter2 -->|postMessage| SortWorker2
    SortWorker2 --> CentersData
    SortWorker2 --> ChunksData
    
    SortWorker2 --> CalcDistances
    CalcDistances --> Histogram
    Histogram --> CountingSort
    CountingSort --> OrderBuffer
    OrderBuffer --> BinarySearch
    
    BinarySearch -->|postMessage| GSplatSorter2
    GSplatSorter2 -->|updated event| OrderTexture2
    GSplatSorter2 --> UploadTexture
    
    BufferA -.swap.-> BufferB
    BufferB -.swap.-> BufferA
```

**Sources:** [src/scene/gsplat/gsplat-sorter.js:6-117](), [src/scene/gsplat/gsplat-sort-worker.js:2-312]()

### GSplatSorter

`GSplatSorter` manages web worker communication and buffer swapping for lock-free updates.

**Ping-Pong Buffer Strategy:**

1. Main thread sends order buffer to worker
2. Worker sorts data in received buffer
3. Worker returns sorted buffer
4. Main thread swaps buffers and uploads to GPU
5. Old buffer becomes worker's scratch buffer

[src/scene/gsplat/gsplat-sorter.js:16-33]()

**Camera Updates:**

The `setCamera()` method sends camera position/direction to worker [src/scene/gsplat/gsplat-sorter.js:109-114]().

**Sources:** [src/scene/gsplat/gsplat-sorter.js:6-117]()

### Sort Worker Algorithm

The worker implements optimized O(n) sorting in a dedicated thread [src/scene/gsplat/gsplat-sort-worker.js:2-312]().

**Algorithm Steps:**

1. **Distance Calculation** - Dot product with camera direction [src/scene/gsplat/gsplat-sort-worker.js:147-162]()
2. **Histogram Binning** - Adaptive bin distribution [src/scene/gsplat/gsplat-sort-worker.js:118-134]()
3. **Counting Sort** - O(n) integer key sort [src/scene/gsplat/gsplat-sort-worker.js:165-175]()
4. **Culling** - Binary search for behind-camera splats [src/scene/gsplat/gsplat-sort-worker.js:178-189]()

**Chunk Optimization:**

For compressed data, chunk bounds (256 splats) build histogram efficiently, allocating sorting precision where needed [src/scene/gsplat/gsplat-sort-worker.js:118-145]().

**Sources:** [src/scene/gsplat/gsplat-sort-worker.js:2-312]()

---

## Spherical Harmonics Support

Gaussian Splats can include spherical harmonics (SH) coefficients to represent view-dependent appearance. The engine supports 0 to 3 bands of SH data.

### SH Bands Configuration

| Bands | Coefficients per Color | Total Coefficients | Description |
|-------|------------------------|-------------------|-------------|
| 0 | 0 | 0 | View-independent color only |
| 1 | 3 | 9 | Basic directional variation |
| 2 | 8 | 24 | Improved directional detail |
| 3 | 15 | 45 | High-quality view dependence |

Each band adds coefficients for RGB channels: band 1 = 3 coefficients × 3 channels = 9 total, etc.

**Data Storage:**

- **Uncompressed PLY**: Properties named `f_rest_0` through `f_rest_44` [src/scene/gsplat/gsplat-data.js:350-366]()
- **Compressed PLY**: `shData0`, `shData1`, `shData2` arrays with quantized coefficients [src/scene/gsplat/gsplat-compressed-data.js:84-91]()
- **SOGS**: `sh_centroids` texture (coefficient palette) + `sh_labels` texture (indices) [src/scene/gsplat/gsplat-sogs-data.js:128-146]()

### High Quality SH Resolution (SOGS Only)

For SOGS data with SH bands > 0, the engine offers two evaluation modes:

**Standard Mode (GPU):**
- Evaluates SH in vertex/fragment shader
- Fast, approximate calculation
- Default mode

**High Quality Mode (`GSplatResolveSH`):**
- Pre-resolves SH coefficients to view-dependent colors on GPU
- Uses compute shader or render-to-texture
- Stores results in additional textures
- Enabled via `GSplatInstance` constructor option [src/scene/gsplat/gsplat-instance.js:245-260]():

```javascript
setHighQualitySH(value) {
    const { resource } = this;
    const { gsplatData } = resource;
    
    if (gsplatData instanceof GSplatSogsData &&
        gsplatData.shBands > 0 &&
        value === !!this.resolveSH) {
        
        if (this.resolveSH) {
            this.resolveSH.destroy();
            this.resolveSH = null;
        } else {
            this.resolveSH = new GSplatResolveSH(resource.device, this);
        }
    }
}
```

When high quality SH is enabled, `GSplatResolveSH` renders each frame to compute view-dependent colors [src/scene/gsplat/gsplat-instance.js:238]().

**Sources:** [src/scene/gsplat/gsplat-instance.js:245-260](), [src/scene/gsplat/gsplat-data.js:350-366]()

---

## Data Format Comparison

The three supported formats offer different trade-offs between file size, load time, and runtime performance:

| Format | Class | Compression | Load Speed | Memory Usage | Best Use Case |
|--------|-------|-------------|------------|--------------|---------------|
| **Uncompressed PLY** | `GSplatData` | None | Fast | High | Development, editing |
| **Compressed PLY** | `GSplatCompressedData` | 8-16x | Fast | Low | Network delivery |
| **SOGS** | `GSplatSogsData` | 8-16x + texture compression | Slower (multiple files) | Low | Production, GPU-optimized |

**Memory Comparison (per splat):**

- **Uncompressed PLY**: ~256 bytes (64 floats without SH, 244 floats with 3 bands of SH)
- **Compressed PLY**: ~16 bytes base + 3 bytes per SH coefficient
- **SOGS**: ~16 bytes (GPU texture format with codebook compression)

**Conversion Options:**

All formats support conversion to uncompressed `GSplatData`:
- `GSplatCompressedData.decompress()` [src/scene/gsplat/gsplat-compressed-data.js:290-365]()
- `GSplatSogsData.decompress()` [src/scene/gsplat/gsplat-sogs-data.js:262-347]()

This is useful for:
- Editing splat properties
- CPU-based processing
- Compatibility with tools expecting standard format

**Sources:** [src/scene/gsplat/gsplat-data.js:95-479](), [src/scene/gsplat/gsplat-compressed-data.js:96-368](), [src/scene/gsplat/gsplat-sogs-data.js:151-562]()

---

# Page: Batching and Optimization

# Batching and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/element/component.js
- src/framework/components/element/image-element.js
- src/framework/components/element/system.js
- src/framework/components/element/text-element.js
- src/framework/components/screen/component.js
- src/framework/components/screen/system.js
- src/framework/components/sprite/component.js
- src/framework/components/sprite/sprite-animation-clip.js
- src/framework/components/sprite/system.js
- src/framework/lightmapper/lightmapper.js
- src/framework/parsers/material/json-standard-material.js
- src/platform/graphics/constants.js
- src/platform/graphics/graphics-device.js
- src/platform/graphics/null/null-graphics-device.js
- src/platform/graphics/render-target.js
- src/platform/graphics/texture-utils.js
- src/platform/graphics/texture.js
- src/platform/graphics/webgl/webgl-gpu-profiler.js
- src/platform/graphics/webgl/webgl-graphics-device.js
- src/platform/graphics/webgl/webgl-texture.js
- src/platform/graphics/webgpu/constants.js
- src/platform/graphics/webgpu/webgpu-gpu-profiler.js
- src/platform/graphics/webgpu/webgpu-graphics-device.js
- src/platform/graphics/webgpu/webgpu-mipmap-renderer.js
- src/platform/graphics/webgpu/webgpu-query-set.js
- src/platform/graphics/webgpu/webgpu-render-pipeline.js
- src/platform/graphics/webgpu/webgpu-render-target.js
- src/platform/graphics/webgpu/webgpu-texture.js
- src/scene/composition/layer-composition.js
- src/scene/composition/render-action.js
- src/scene/materials/standard-material-validator.js
- src/scene/renderer/forward-renderer.js
- src/scene/renderer/renderer.js
- src/scene/renderer/shadow-renderer.js
- src/scene/sprite.js
- src/scene/texture-atlas.js

</details>



This document covers the PlayCanvas Engine's performance optimization systems, focusing on draw call reduction, batching, culling, and rendering state management. These systems are critical for achieving high frame rates, especially on mobile devices and when rendering many objects.

For shader-level optimization and variant caching, see [Shader System](#3.5). For general rendering pipeline architecture, see [Rendering Pipeline](#3.2).

---

## Overview

The engine employs multiple optimization strategies to minimize CPU overhead and GPU state changes:

- **Batch Groups**: Group similar renderable objects to combine draw calls
- **Draw Call Reduction**: Minimize state changes through material and shader sorting
- **Culling**: Skip rendering of objects outside the camera frustum or screen
- **Hardware Instancing**: Use GPU instancing for repeated geometry
- **Shader Variant Caching**: Reuse compiled shaders across materials

These systems work together across the rendering pipeline, from scene organization through final draw call submission.

---

## Batch Group System

### Architecture

The `BatchGroup` class provides a mechanism to group similar mesh instances for combined rendering. Elements and sprites can be assigned to batch groups to reduce draw calls.

```mermaid
graph TB
    subgraph "Application Layer"
        App["AppBase"]
        Batcher["app.batcher<br/>(Batch Manager)"]
    end
    
    subgraph "Component Layer"
        ElementComp["ElementComponent<br/>batchGroupId"]
        SpriteComp["SpriteComponent<br/>batchGroupId"]
    end
    
    subgraph "Batching System"
        BatchGroup["BatchGroup<br/>ELEMENT constant"]
        Insert["batcher.insert()"]
        Remove["batcher.remove()"]
    end
    
    subgraph "Rendering"
        Model["Model<br/>meshInstances"]
        Layer["Layer<br/>Mesh Collection"]
    end
    
    App --> Batcher
    ElementComp --> Insert
    SpriteComp --> Insert
    Insert --> BatchGroup
    Remove --> BatchGroup
    
    BatchGroup -.modifies.-> Model
    Model --> Layer
    
    ElementComp -.has.-> Model
    SpriteComp -.has.-> Model
```

**Batch Group Assignment Flow**

Sources: [src/framework/components/element/component.js:482-504](), [src/framework/components/sprite/component.js:164-165]()

### Element Component Integration

The `ElementComponent` exposes batching through the `batchGroupId` property:

```mermaid
sequenceDiagram
    participant User
    participant ElementComp as ElementComponent
    participant Batcher as app.batcher
    participant Layer
    
    User->>ElementComp: set batchGroupId = N
    
    alt Previous batch group exists
        ElementComp->>Batcher: remove(ELEMENT, oldId, entity)
    end
    
    alt New batch group assigned
        ElementComp->>Batcher: insert(ELEMENT, newId, entity)
    end
    
    alt Unbatching (id < 0)
        ElementComp->>Layer: addModelToLayers(model)
        Note over ElementComp,Layer: Re-add model to scene rendering
    end
```

**Element Batching Lifecycle**

When `batchGroupId` is set to a value >= 0, the element is enrolled in batching. Setting it to -1 removes the element from batching and restores normal rendering.

Sources: [src/framework/components/element/component.js:482-504]()

### Batch Group Types

The `BatchGroup` class defines different batching strategies through constants:

| Constant | Value | Usage |
|----------|-------|-------|
| `BatchGroup.ELEMENT` | Defined in batch-group.js | UI elements (ImageElement, TextElement) |
| `BatchGroup.SPRITE` | Defined in batch-group.js | Sprite components |

Each type has specialized logic for combining meshes with similar properties (materials, textures, shaders).

Sources: [src/framework/components/element/component.js:9](), [src/framework/components/sprite/component.js:10]()

---

## Draw Call Optimization

### Material Sorting and State Changes

The forward renderer minimizes draw calls through two-phase rendering: material preparation followed by draw call execution.

```mermaid
graph TB
    subgraph "renderForwardPrepareMaterials()"
        Input["Draw Calls Array"]
        Loop["For each MeshInstance"]
        CheckMat["Material Changed?"]
        UpdateMat["updateUniforms()<br/>material.dirty = false"]
        GetShader["getShaderInstance()<br/>with lightHash"]
        Store["Store in _drawCallList"]
    end
    
    subgraph "renderForwardInternal()"
        Render["For each prepared call"]
        NewMat["isNewMaterial?"]
        SetShader["device.setShader()"]
        SetMaterial["material.setParameters()"]
        SetLights["dispatchLights()"]
        DrawCall["device.draw()"]
    end
    
    Input --> Loop
    Loop --> CheckMat
    CheckMat -->|Yes| UpdateMat
    UpdateMat --> GetShader
    CheckMat -->|No| GetShader
    GetShader --> Store
    
    Store --> Render
    Render --> NewMat
    NewMat -->|Yes| SetShader
    SetShader --> SetMaterial
    SetMaterial --> SetLights
    NewMat -->|No| DrawCall
    SetLights --> DrawCall
```

**Draw Call Preparation and Execution Pipeline**

The renderer tracks `prevMaterial` to detect when materials change, incrementing `_materialSwitches` counter for each state change.

Sources: [src/scene/renderer/forward-renderer.js:490-575](), [src/scene/renderer/forward-renderer.js:577-703]()

### Draw Call Lists

The `_drawCallList` object accumulates prepared draw calls with metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `drawCalls` | `Array<MeshInstance>` | Mesh instances to render |
| `shaderInstances` | `Array<ShaderInstance>` | Compiled shaders for each call |
| `isNewMaterial` | `Array<boolean>` | Whether material changed from previous |
| `lightMaskChanged` | `Array<boolean>` | Whether lighting setup changed |

This structure enables the renderer to minimize redundant GPU state changes during the actual draw phase.

Sources: [src/scene/renderer/forward-renderer.js:37-49](), [src/scene/renderer/forward-renderer.js:500-505]()

### Material Switching Statistics

The renderer tracks material switching overhead:

```javascript
// Forward renderer statistics
this._materialSwitches = 0;  // Incremented on material change
this._forwardDrawCalls = 0;  // Total draw calls issued
this._instancedDrawCalls = 0; // Draw calls using instancing
```

These metrics help identify batching opportunities and measure optimization effectiveness.

Sources: [src/scene/renderer/forward-renderer.js:88](), [src/scene/renderer/forward-renderer.js:554](), [src/scene/renderer/forward-renderer.js:690]()

---

## Culling Systems

### Frustum Culling

The renderer performs frustum culling during the cull phase, skipping objects outside the camera view:

```mermaid
graph TB
    subgraph "Culling Pipeline"
        Start["Layer Culling"]
        Frustum["Camera Frustum"]
        CheckBounds["Test AABB vs Frustum"]
        Visible["Add to Visible List"]
        Culled["Skip (Increment _numDrawCallsCulled)"]
    end
    
    subgraph "Mesh Instance State"
        AABB["meshInstance.aabb"]
        CullFlag["meshInstance.cull"]
        VisibleFunc["meshInstance.isVisibleFunc"]
    end
    
    Start --> Frustum
    Frustum --> CheckBounds
    CheckBounds -->|Inside| Visible
    CheckBounds -->|Outside| Culled
    
    AABB -.used by.-> CheckBounds
    CullFlag -.enables.-> CheckBounds
    VisibleFunc -.custom check.-> CheckBounds
```

**Frustum Culling Flow**

The `Renderer` maintains `_numDrawCallsCulled` to track culled objects per frame.

Sources: [src/scene/renderer/renderer.js:215]()

### Screen Space Culling

UI elements using screen space can be culled based on screen visibility:

```javascript
// Element component culling setup
if (cull && element._isScreenSpace()) {
    visibleFn = function (camera) {
        return element.isVisibleForCamera(camera);
    };
}
this.meshInstance.cull = cull;
this.meshInstance.isVisibleFunc = visibleFn;
```

The `isVisibleFunc` callback allows custom visibility logic per mesh instance, particularly useful for screen-space UI elements.

Sources: [src/framework/components/element/image-element.js:217-234]()

### Culling Configuration

Each `MeshInstance` has configurable culling properties:

| Property | Type | Purpose |
|----------|------|---------|
| `cull` | `boolean` | Enable/disable frustum culling |
| `isVisibleFunc` | `function` | Custom visibility test |
| `_aabbVer` | `number` | AABB version for cache invalidation |
| `_updateAabbFunc` | `function` | Custom AABB calculation |

Setting `cull = false` forces the mesh to always render, bypassing frustum tests.

Sources: [src/framework/components/element/image-element.js:217-235](), [src/framework/components/element/image-element.js:258-264]()

---

## Shader and Uniform Management

### Shader Variant Caching

Mesh instances obtain shader variants through `getShaderInstance()`, which caches compiled shaders based on:

- Material properties
- Light configuration (via `lightHash`)
- Scene settings (`shaderParams`)
- Object-specific defines (`_shaderDefs`)

```mermaid
graph LR
    MeshInst["MeshInstance"]
    GetShader["getShaderInstance()"]
    Cache["Shader Variant Cache"]
    Compile["Compile New Variant"]
    Return["Return ShaderInstance"]
    
    MeshInst --> GetShader
    GetShader --> Cache
    Cache -->|Hit| Return
    Cache -->|Miss| Compile
    Compile --> Return
    
    GetShader -.inputs.-> LightHash["lightHash"]
    GetShader -.inputs.-> Params["shaderParams"]
    GetShader -.inputs.-> Defs["_shaderDefs"]
```

**Shader Instance Retrieval**

The caching system prevents recompilation of identical shaders across multiple objects.

Sources: [src/scene/renderer/forward-renderer.js:565]()

### Uniform Buffer Management

On devices supporting uniform buffers (WebGPU and some WebGL2), the renderer uses bind groups to batch uniform updates:

```mermaid
graph TB
    subgraph "Uniform Buffer Formats"
        ViewFormat["viewUniformFormat<br/>Camera/View Uniforms"]
        MeshFormat["Mesh Uniform Format<br/>Per-Object Data"]
    end
    
    subgraph "Bind Groups"
        ViewBG["viewBindGroup<br/>BINDGROUP_VIEW"]
        MeshBG["meshBindGroup<br/>BINDGROUP_MESH"]
    end
    
    subgraph "Rendering"
        SetBG["device.setBindGroup()"]
        Draw["device.draw()"]
    end
    
    ViewFormat --> ViewBG
    MeshFormat --> MeshBG
    
    ViewBG --> SetBG
    MeshBG --> SetBG
    SetBG --> Draw
```

**Bind Group Architecture**

Bind groups reduce the number of individual uniform updates by grouping related uniforms together.

Sources: [src/scene/renderer/renderer.js:199-200]()

### Uniform Update Strategy

The renderer minimizes uniform updates through several strategies:

1. **Dirty Tracking**: Materials set `dirty = false` after update to skip redundant uploads
2. **View-Level Caching**: Camera uniforms updated once per view, not per draw call  
3. **Bind Group Reuse**: Multiple objects share view-level bind groups
4. **Conditional Updates**: Light uniforms only updated when `lightMaskChanged` is true

Sources: [src/scene/renderer/forward-renderer.js:557-563](), [src/scene/renderer/forward-renderer.js:610-617]()

---

## Hardware Instancing

### Instancing Support

The engine supports GPU instancing for rendering multiple instances of the same mesh with different transforms:

```javascript
// Instancing check in draw loop
const instancingData = drawCall.instancingData;
if (instancingData && instancingData.count <= 0) {
    continue; // Skip empty instance batches
}

// Later in rendering
if (instancingData) {
    device.setVertexBuffer(instancingData.vertexBuffer);
}
device.draw(mesh.primitive[style], indexBuffer, instancingData?.count, indirectData);
```

When `instancingData` is present, a single draw call renders `count` instances, significantly reducing CPU overhead for repeated geometry.

Sources: [src/scene/renderer/forward-renderer.js:538-541](), [src/scene/renderer/forward-renderer.js:646-648](), [src/scene/renderer/forward-renderer.js:688]()

### Instancing Statistics

The forward renderer tracks instanced draw calls separately:

```javascript
this._instancedDrawCalls++;  // Incremented for each instanced draw
```

This metric helps evaluate instancing effectiveness in the scene.

Sources: [src/scene/renderer/forward-renderer.js:684](), [src/scene/renderer/forward-renderer.js:692]()

### Instancing Configuration

Mesh instances configure instancing through the `instancingData` property, which contains:

- Vertex buffer with per-instance attributes (transforms, colors, etc.)
- Instance count
- Buffer layout matching shader expectations

The renderer automatically uses instancing when available, falling back to individual draw calls when `instancingData` is null.

Sources: [src/scene/renderer/forward-renderer.js:538-541](), [src/scene/renderer/forward-renderer.js:645-648]()

---

## Layer Organization and Rendering Order

### Draw Order Management

Components expose a `drawOrder` property to control rendering sequence within layers:

```javascript
set drawOrder(value) {
    // Store priority in top 8 bits, drawOrder in lower 24 bits
    const priority = this.screen ? this.screen.screen.priority : 0;
    if (value > 0xFFFFFF) {
        Debug.warn(`Element.drawOrder larger than max size of: ${0xFFFFFF}`);
        value = 0xFFFFFF;
    }
    this._drawOrder = (priority << 24) + value;
    this.fire('set:draworder', this._drawOrder);
}
```

Screen priority occupies the high bits, allowing screens to control global rendering order while elements control order within a screen.

Sources: [src/framework/components/element/component.js:619-632]()

### Layer Assignment

Components can be assigned to specific layers for rendering organization:

```javascript
set layers(value) {
    // Remove from old layers
    if (this._addedModels.length) {
        for (let i = 0; i < this._layers.length; i++) {
            const layer = this.system.app.scene.layers.getLayerById(this._layers[i]);
            if (layer) {
                for (let j = 0; j < this._addedModels.length; j++) {
                    layer.removeMeshInstances(this._addedModels[j].meshInstances);
                }
            }
        }
    }
    
    this._layers = value;
    
    // Add to new layers
    if (!this.enabled || !this.entity.enabled || !this._addedModels.length) {
        return;
    }
    for (let i = 0; i < this._layers.length; i++) {
        const layer = this.system.app.scene.layers.getLayerById(this._layers[i]);
        if (layer) {
            for (let j = 0; j < this._addedModels.length; j++) {
                layer.addMeshInstances(this._addedModels[j].meshInstances);
            }
        }
    }
}
```

Changing layers requires removing mesh instances from old layers and adding to new ones.

Sources: [src/framework/components/element/component.js:677-703]()

---

## Performance Monitoring

### Statistics Collection

The renderer exposes performance counters for optimization analysis:

| Counter | Property | Purpose |
|---------|----------|---------|
| Material Switches | `_materialSwitches` | Number of material state changes |
| Forward Draw Calls | `_forwardDrawCalls` | Total draw calls in forward pass |
| Instanced Draw Calls | `_instancedDrawCalls` | Draw calls using GPU instancing |
| Shadow Draw Calls | `_shadowDrawCalls` | Draw calls for shadow rendering |
| Culled Draw Calls | `_numDrawCallsCulled` | Objects skipped by culling |
| Skin Draw Calls | `_skinDrawCalls` | Draw calls requiring skinning |

These counters reset each frame and provide insight into rendering efficiency.

Sources: [src/scene/renderer/forward-renderer.js:87-89](), [src/scene/renderer/renderer.js:211-217]()

### Timing Metrics

The renderer tracks time spent in different rendering phases:

```javascript
// Renderer timing properties
this._skinTime = 0;              // Skinning calculations
this._morphTime = 0;             // Morph target processing  
this._cullTime = 0;              // Culling operations
this._shadowMapTime = 0;         // Shadow map rendering
this._forwardTime = 0;           // Forward rendering
this._lightClustersTime = 0;     // Clustered lighting setup
```

These metrics use `now()` timestamps to measure milliseconds spent in each phase.

Sources: [src/scene/renderer/renderer.js:203-208](), [src/scene/renderer/forward-renderer.js:89-91]()

### Profiler Integration

Debug builds include profiler hooks:

```javascript
// #if _PROFILER
if (camera === ForwardRenderer.skipRenderCamera) {
    if (ForwardRenderer._skipRenderCounter >= ForwardRenderer.skipRenderAfter) {
        continue;
    }
    ForwardRenderer._skipRenderCounter++;
}
// #endif
```

The profiler can selectively skip rendering specific draw calls for isolation testing.

Sources: [src/scene/renderer/forward-renderer.js:523-527]()

---

## Best Practices

### Batching Guidelines

1. **Group Similar Objects**: Assign elements with the same material/texture to the same batch group
2. **Minimize Batch Group Count**: Too many groups fragments the scene into small batches
3. **Profile Before Optimizing**: Use `_materialSwitches` and `_forwardDrawCalls` to identify bottlenecks
4. **Static vs Dynamic**: Consider separate batching strategies for static and animated content

### Material Management

1. **Share Materials**: Reuse material instances across mesh instances when possible
2. **Parameter Overrides**: Use mesh instance parameters instead of creating new materials
3. **Texture Atlasing**: Combine multiple textures into atlases to reduce material count
4. **Avoid Dirty Materials**: Update materials before rendering to prevent per-frame recompilation

### Culling Configuration

1. **Enable Culling**: Keep `meshInstance.cull = true` unless objects must always render
2. **Accurate AABBs**: Ensure bounding boxes are tight to maximize culling effectiveness
3. **Custom Visibility**: Use `isVisibleFunc` for complex visibility requirements
4. **Update AABBs**: Invalidate `_aabbVer` when transforms or geometry change

### Draw Order Optimization

1. **Minimize State Changes**: Group objects by material to reduce state transitions
2. **Opaque Then Transparent**: Render opaque geometry before transparent for early-z optimization
3. **Layer Organization**: Use layers to separate rendering passes (world, UI, effects)
4. **Draw Order Range**: Reserve draw order ranges for different content types to avoid conflicts