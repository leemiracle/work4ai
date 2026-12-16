<!-- source: DeepWiki mcp.deepwiki.com · repo pixijs/pixijs · page 1 Introduction to PixiJS · fetched 2026-11-12 -->

# Introduction to PixiJS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/CONTRIBUTING.md
- .github/PULL_REQUEST_TEMPLATE.md
- README.md
- scripts/README.md
- scripts/plugins/eslint-require-tilde-imports.mjs
- src/app/Application.ts
- src/app/ResizePlugin.ts
- src/app/TickerPlugin.ts
- src/app/__tests__/Application.test.ts
- src/app/init.ts
- src/assets/__docs__/resolver.md
- src/culling/Culler.ts
- src/culling/CullerPlugin.ts
- src/culling/CullingMixins.d.ts
- src/culling/__tests__/Culler.test.ts
- src/culling/cullingMixin.ts
- src/rendering/renderers/shared/GCSystem.ts
- src/rendering/renderers/shared/__tests__/GCSystem.test.ts
- src/rendering/renderers/shared/texture/RenderableGCSystem.ts
- src/scene/__docs__/container/index.md
- src/scene/__docs__/graphics/index.md
- src/scene/__docs__/text/bitmap.md
- src/scene/__docs__/text/canvas.md
- src/utils/index.ts

</details>



## Purpose and Scope

This document introduces PixiJS, a high-performance 2D graphics library for web applications. It covers the core purpose of PixiJS, its fundamental architecture, and the primary user-facing API components including `Application`, `Assets`, and `Sprite` classes. This introduction provides the foundation for understanding PixiJS's rendering capabilities and development workflow.

For details on basic setup and installation, see [Getting Started](#1.1). For an explanation of the display hierarchy and rendering lifecycle, see [Key Concepts](#1.2).

## What is PixiJS

PixiJS is a fast, lightweight 2D rendering library that provides hardware-accelerated graphics through WebGL and WebGPU. It delivers cross-platform compatibility while maintaining high performance for interactive graphics applications.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Renderers** | WebGL and WebGPU support for hardware acceleration [README.md:19]() |
| **Performance** | Unmatched speed via optimized batching and resource management [README.md:20]() |
| **Cross-Platform** | Works across all devices and browsers [README.md:31-32]() |
| **Asset Management** | Built-in asset loader for textures, fonts, and data [README.md:22]() |
| **Interactive** | Full mouse and multi-touch support [README.md:23]() |

Sources: [README.md:16-32]()

## Core API Components

### Application Class

The `Application` class is the main entry point for creating a PixiJS application. It handles the setup of core components needed to start rendering, including the renderer, the root stage, and the ticker. [src/app/Application.ts:123-131]()

```mermaid
graph TB
    subgraph "Application [src/app/Application.ts]"
        APP["Application"]
        INIT["init(options)"]
        CANVAS["canvas"]
        STAGE["stage (Container)"]
        TICKER["ticker (Ticker)"]
    end
    
    subgraph "Initialization Options [src/app/Application.ts:78-115]"
        OPTS["ApplicationOptions"]
        BG["background"]
        RESIZE["resizeTo"]
        PREF["preference: 'webgl' | 'webgpu'"]
    end
    
    APP --> INIT
    INIT -.-> OPTS
    INIT --> STAGE
    INIT --> TICKER
    APP --> CANVAS
    
    STAGE --> ROOT["root Container"]
    TICKER --> UPDATE["update loop"]
```

**Application Initialization and Core Components**

The `Application` class coordinates renderer creation via `autoDetectRenderer` [src/app/Application.ts:2](). From PixiJS v8.0.0, applications must be initialized using the asynchronous `init()` method [src/app/Application.ts:160-161]().

Sources: [src/app/Application.ts:78-115](), [src/app/Application.ts:121-167](), [README.md:58-64]()

### Assets System

The `Assets` class provides a modern, promise-based API for loading and managing resources. It handles the complexity of XHR/Fetch, cache management, and format parsing.

```mermaid
graph LR
    subgraph "Assets API [src/assets/Assets.ts]"
        ASSETS["Assets"]
        LOAD["load(url)"]
        INIT_A["init(options)"]
        CACHE["Cache"]
    end
    
    subgraph "Resource Resolution"
        URL["Resource URL"]
        RESOLVER["Resolver"]
        PARSER["LoaderParser"]
    end
    
    ASSETS --> INIT_A
    ASSETS --> LOAD
    LOAD --> RESOLVER
    RESOLVER --> URL
    URL --> PARSER
    PARSER --> RES["Loaded Resource (Texture/Font/etc)"]
```

**Assets Loading System Architecture**

The `Assets.load()` method returns a Promise that resolves to the loaded resource, such as a `Texture` [README.md:67](). The system can be configured with a `basePath` via `Assets.init()` [src/culling/__tests__/Culler.test.ts:23-26]().

Sources: [README.md:67](), [src/culling/__tests__/Culler.test.ts:23-26]()

### Sprite Class

The `Sprite` class is the cornerstone of PixiJS, representing a 2D image rendered to the screen. It is a `Container` that holds a `Texture`.

```mermaid
graph TB
    subgraph "Sprite [src/scene/sprite/Sprite.ts]"
        SPRITE["Sprite"]
        TEX["texture (Texture)"]
        ANC["anchor (ObservablePoint)"]
    end
    
    subgraph "Transform Properties"
        POS["position (x, y)"]
        ROT["rotation"]
        SCALE["scale"]
    end
    
    SPRITE --> TEX
    SPRITE --> ANC
    SPRITE --> POS
    SPRITE --> ROT
    SPRITE --> SCALE
```

**Sprite Object Structure**

`Sprite` objects use an `anchor` to define the origin of the image (defaulting to 0,0 - top-left). Setting `anchor.set(0.5)` centers the texture relative to the sprite's position [README.md:73]().

Sources: [README.md:70-79](), [src/app/Application.ts:157-158]()

## Basic Usage Workflow

A standard PixiJS implementation follows these steps:

| Step | Action | Code Entity |
|------|--------|-------------|
| 1 | Create Instance | `new Application()` [README.md:58]() |
| 2 | Async Init | `app.init({ ... })` [README.md:61]() |
| 3 | Attach to DOM | `document.body.appendChild(app.canvas)` [README.md:64]() |
| 4 | Load Assets | `Assets.load(url)` [README.md:67]() |
| 5 | Create Objects | `new Sprite(texture)` [README.md:70]() |
| 6 | Add to Scene | `app.stage.addChild(sprite)` [README.md:79]() |
| 7 | Animation | `app.ticker.add(callback)` [README.md:82]() |

### Animation and Updates

The `app.ticker` (an instance of the `Ticker` class) automatically invokes registered callbacks every frame. It provides a `time` object containing `deltaTime`, which is used to ensure animations run at a consistent speed regardless of the frame rate [README.md:82-88]().

Sources: [README.md:52-90](), [src/app/Application.ts:133]()

## Architecture Overview

PixiJS is built on a modular architecture that separates scene management from rendering execution.

```mermaid
graph TB
    subgraph "High-Level API"
        APP_C["Application"]
        ASSETS_C["Assets"]
    end
    
    subgraph "Scene Graph [src/scene]"
        STAGE_C["stage (Container)"]
        SPRITE_C["Sprite"]
        GRAPHICS_C["Graphics"]
    end
    
    subgraph "Rendering Core [src/rendering]"
        AUTO["autoDetectRenderer"]
        GL["WebGLRenderer"]
        GPU["WebGPURenderer"]
        PIPE["RenderPipes"]
    end
    
    APP_C --> STAGE_C
    APP_C --> AUTO
    AUTO --> GL
    AUTO --> GPU
    STAGE_C --> SPRITE_C
    STAGE_C --> GRAPHICS_C
    GL --> PIPE
    GPU --> PIPE
```

**PixiJS System Architecture**

The `Application` class uses `autoDetectRenderer` to select the best available rendering backend (WebGPU or WebGL) [src/app/Application.ts:2](). The scene is managed as a tree of `Container` objects, with `app.stage` acting as the root [src/app/Application.ts:177]().

Sources: [src/app/Application.ts:1-6](), [src/app/Application.ts:121-135](), [README.md:19-21]()

## Integration and Extensibility

- **Plugins**: The `Application` class supports plugins like `ResizePlugin`, `TickerPlugin`, and `CullerPlugin` to extend its functionality [src/app/Application.ts:131-134](). These plugins are registered via `extensions.add()` [src/app/Application.ts:48]().
- **Mixins**: PixiJS uses a mixin system to inject functionality into core classes across different packages.
- **Culling**: For performance in large scenes, the `Culler` class can skip rendering objects outside the visible `cullArea` [src/culling/Culler.ts:22-27](). The `CullerPlugin` integrates this into the `Application` lifecycle [src/culling/CullerPlugin.ts:60-68]().
- **Garbage Collection**: The `GCSystem` automatically manages GPU resources, cleaning up unused textures and renderables to prevent memory leaks [src/rendering/renderers/shared/GCSystem.ts:94-95]().

For detailed information about display object hierarchies and transforms, see [Scene Graph System](#4). For rendering pipeline specifics, see [Rendering System](#5).

Sources: [src/app/Application.ts:48](), [src/app/Application.ts:131-134](), [src/culling/Culler.ts:65-97](), [src/culling/CullerPlugin.ts:60-68](), [src/rendering/renderers/shared/GCSystem.ts:94-95]()

---

