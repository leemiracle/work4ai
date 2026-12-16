# Page: Introduction to PixiJS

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/CONTRIBUTING.md
- .github/PULL_REQUEST_TEMPLATE.md
- README.md
- scripts/README.md
- scripts/plugins/eslint-require-tilde-imports.mjs
- skills/pixijs-application/SKILL.md
- skills/pixijs-application/references/application-options.md
- skills/pixijs-assets/references/bundles.md
- skills/pixijs-assets/references/caching.md
- skills/pixijs-assets/references/svg.md
- skills/pixijs-html-source/SKILL.md
- skills/pixijs-math/SKILL.md
- src/__docs__/concepts/performance-tips.md
- src/app/Application.ts
- src/app/ResizePlugin.ts
- src/app/TickerPlugin.ts
- src/app/__docs__/app.md
- src/app/__tests__/Application.test.ts
- src/app/init.ts
- src/assets/__docs__/resolver.md
- src/culling/Culler.ts
- src/culling/CullerPlugin.ts
- src/culling/CullingMixins.d.ts
- src/culling/__tests__/Culler.test.ts
- src/culling/cullingMixin.ts
- src/rendering/init.ts
- src/rendering/renderers/autoDetectRenderer.ts
- src/rendering/renderers/shared/GCSystem.ts
- src/rendering/renderers/shared/__tests__/GCSystem.test.ts
- src/rendering/renderers/shared/texture/RenderableGCSystem.ts
- src/rendering/renderers/shared/texture/utils/textureFrom.ts
- src/scene/__docs__/container/index.md
- src/scene/__docs__/graphics/index.md
- src/scene/__docs__/text/bitmap.md
- src/scene/__docs__/text/canvas.md
- src/utils/index.ts

</details>



## Purpose and Scope

This guide covers basic setup, installation, and first steps with PixiJS, focusing on the `Application` class and asset loading fundamentals. You will learn to create a working PixiJS application using core classes like `Application`, `Assets`, and `Sprite`. This page specifically addresses the asynchronous initialization flow required in PixiJS v8.

## Installation

PixiJS offers multiple installation methods depending on your project setup:

### NPM Installation

Install PixiJS in an existing project:

```bash
npm install pixi.js
```

This installs the complete PixiJS package with TypeScript definitions [README.md:47-49]().

### Create PixiJS CLI

Generate a new project with a pre-configured build system:

```bash
npm create pixi.js@latest
```

This command uses the PixiJS Create utility to set up a project structure with one command [README.md:36-43]().

## Application Class Fundamentals

The `Application` class is a convenience wrapper that manages the renderer, the root stage, and the animation ticker [src/app/Application.ts:122-134]().

### Application Initialization Flow

```mermaid
flowchart TD
    A["new Application()"] --> B["app.init(options)"]
    B --> C["document.body.appendChild(app.canvas)"]
    C --> D["Assets.load(url)"]
    D --> E["new Sprite(texture)"]
    E --> F["app.stage.addChild(sprite)"]
    F --> G["app.ticker.add(callback)"]
    
    subgraph "Code Entity Space"
    B1["Application.init()"]
    D1["Assets.load()"]
    G1["Ticker.add()"]
    end
    
    B -.-> B1
    D -.-> D1
    G -.-> G1
```

In PixiJS v8, the application **must** be initialized using the asynchronous `init()` method rather than passing options to the constructor [src/app/Application.ts:160-161]().

Sources:
- [src/app/Application.ts:122-167]()
- [README.md:52-89]()

### Core Application API

The `Application` instance provides several key properties:

| Property | Type | Description |
|----------|------|-------------|
| `canvas` | `HTMLCanvasElement` | The element where the scene is rendered [src/app/Application.ts:222-225](). |
| `stage` | `Container` | The root display container for the scene graph [src/app/Application.ts:177-188](). |
| `renderer` | `Renderer` | The underlying WebGL or WebGPU rendering engine [src/app/Application.ts:215-220](). |
| `ticker` | `Ticker` | The animation loop manager provided by `TickerPlugin` [src/app/TickerPlugin.ts:151-186](). |
| `screen` | `Rectangle` | A rectangle representing the size of the view [src/app/Application.ts:227-231](). |

Sources:
- [src/app/Application.ts:170-231]()
- [src/app/TickerPlugin.ts:139-206]()

### Application.init() Options

The `ApplicationOptions` interface defines how the renderer is configured [src/app/Application.ts:115]().

| Option | Type | Description |
|--------|------|-------------|
| `background` | `string \| number` | The color of the canvas background [README.md:61](). |
| `resizeTo` | `Window \| HTMLElement` | Element to automatically resize the canvas to [src/app/Application.ts:102](). |
| `preference` | `'webgl' \| 'webgpu'` | Preferred rendering backend [src/app/Application.ts:106](). |
| `autoStart` | `boolean` | Whether to start the render loop immediately [src/app/TickerPlugin.ts:51-60](). |

Sources:
- [src/app/Application.ts:78-115]()
- [src/app/TickerPlugin.ts:42-87]()

## Asset Loading with Assets Class

The `Assets` class is the primary interface for loading resources like textures, fonts, and JSON data [src/assets/Assets.ts:276-281]().

### Assets.load() and Resolver

```mermaid
flowchart LR
    URL["'bunny.png'"] --> Resolver["Resolver.resolveUrl()"]
    Resolver --> Loader["Loader.load()"]
    Loader --> Texture["Texture Instance"]
    
    subgraph "Natural Language to Code"
    N1["'Load Asset'"] --- C1["Assets.load()"]
    N2["'Find URL'"] --- C2["Resolver.ts"]
    N3["'Fetch Bits'"] --- C3["Loader.ts"]
    end
```

The loading process involves:
1. **Resolver**: Maps an alias or generic URL to a specific resource path based on device capabilities (e.g., selecting `.webp` over `.png`) [src/assets/resolver/Resolver.ts:44-77]().
2. **Loader**: Uses `LoaderParsers` to fetch and process the raw data into usable PixiJS objects [src/assets/loader/Loader.ts:101-104]().

Sources:
- [src/assets/Assets.ts:81-156]()
- [src/assets/resolver/Resolver.ts:78-130]()
- [src/assets/loader/Loader.ts:111-150]()

## Animation with Ticker

The `Ticker` class manages a list of callbacks that fire every frame [src/ticker/Ticker.ts:23-27]().

### Frame-Independent Movement

When using `app.ticker.add()`, the callback receives a `Ticker` object containing timing data [src/ticker/Ticker.ts:8-20]().

- `deltaTime`: A dimensionless scalar (usually ~1.0 at 60 FPS). Multiply your movement values by this to ensure consistent speed across different refresh rates [src/ticker/Ticker.ts:127-142]().
- `deltaMS`: The actual time elapsed since the last frame in milliseconds [src/ticker/Ticker.ts:143-167]().

Sources:
- [src/ticker/Ticker.ts:71-180]()
- [src/app/TickerPlugin.ts:112-116]()

## Basic Usage Example

```typescript
import { Application, Assets, Sprite } from 'pixi.js';

(async () => {
    const app = new Application();
    
    // Initialize with options [src/app/Application.ts:143-150]()
    await app.init({ 
        background: '#1099bb', 
        resizeTo: window 
    });

    document.body.appendChild(app.canvas);

    // Load texture [README.md:67]()
    const texture = await Assets.load('https://pixijs.com/assets/bunny.png');

    // Create Sprite [README.md:70]()
    const bunny = new Sprite(texture);
    bunny.anchor.set(0.5);
    bunny.x = app.screen.width / 2;
    bunny.y = app.screen.height / 2;

    app.stage.addChild(bunny);

    // Update loop [README.md:82-88]()
    app.ticker.add((time) => {
        bunny.rotation += 0.1 * time.deltaTime;
    });
})();
```

Sources:
- [README.md:52-89]()
- [src/app/Application.ts:136-159]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/maths/__tests__/Matrix.test.ts
- src/maths/__tests__/Transform.test.ts
- src/maths/matrix/Matrix.ts
- src/maths/misc/const.ts
- src/scene/container/Container.ts
- src/scene/container/__tests__/Container.Events.test.ts
- src/scene/container/__tests__/Container.Visual.test.ts
- src/scene/container/__tests__/Container.test.ts
- src/scene/container/container-mixins/childrenHelperMixin.ts
- src/scene/container/container-mixins/collectRenderablesMixin.ts
- src/scene/container/container-mixins/getFastGlobalBoundsMixin.ts
- src/scene/graphics/shared/Graphics.ts
- src/scene/layers/RenderLayer.ts
- src/scene/layers/__tests__/RenderLayer.test.ts
- src/scene/mesh/shared/Mesh.ts
- src/scene/particle-container/shared/ParticleContainer.ts
- src/scene/sprite-nine-slice/NineSliceSprite.ts
- src/scene/sprite-tiling/TilingSprite.ts
- src/scene/sprite/Sprite.ts
- src/scene/text-bitmap/BitmapText.ts
- src/scene/text-html/HTMLText.ts
- src/scene/text/AbstractText.ts
- src/scene/text/Text.ts
- src/scene/view/ViewContainer.ts
- src/ticker/Ticker.ts
- src/ticker/__tests__/Ticker.test.ts
- src/ticker/const.ts
- tests/visual/scenes/mask/mask-out-of-viewport.scene.ts
- tests/visual/snapshots/mask-out-of-viewport-scene-ts-webgl1.png
- tests/visual/snapshots/mask-out-of-viewport-scene-ts-webgl2.png
- tests/visual/snapshots/mask-out-of-viewport-scene-ts-webgpu.png

</details>



This document covers the fundamental concepts that underpin PixiJS as a 2D rendering engine. These concepts form the foundation for building interactive graphics applications and understanding how PixiJS organizes and renders visual content.

## The Application

The `Application` class serves as the main entry point and orchestrator for PixiJS applications. It manages the core systems including the renderer, animation ticker, and root `stage` container.

**Application Class Structure**

```mermaid
graph TD
    Application["Application"]
    init["app.init()"]
    renderer["app.renderer"]
    ticker["app.ticker"]
    stage["app.stage"]
    canvas["app.canvas"]
    screen["app.screen"]
    
    Application --> init
    Application --> renderer
    Application --> ticker
    Application --> stage
    Application --> canvas
    Application --> screen
    
    stage --> Container["Container (root)"]
    renderer --> WebGLRenderer["WebGL/WebGPU Renderer"]
    ticker --> AnimationLoop["RAF Animation Loop"]
```

**Application Initialization Workflow**

The Application provides a simple interface to initialize PixiJS:

1.  **Initialization**: `await app.init()` sets up renderer and canvas.
2.  **Root Container**: `app.stage` provides the scene graph root.
3.  **Rendering**: Automatic render loop via `app.ticker`.
4.  **Canvas Access**: `app.canvas` for DOM integration.
5.  **Screen Info**: `app.screen` provides viewport dimensions.

Sources: `src/scene/container/Container.ts:51-84`

## Scene Graph and Container Hierarchy

The scene graph is a hierarchical tree structure where every visual element is a node. This tree determines rendering order, coordinate spaces, and parent-child relationships. The base of this system is the `Container` class.

**Container Class Hierarchy**

```mermaid
graph TD
    Container["Container"]
    ViewContainer["ViewContainer"]
    
    addChild["Container.addChild()"]
    removeChild["Container.removeChild()"]
    children["Container.children[]"]
    parent["Container.parent"]
    
    Container --> addChild
    Container --> removeChild
    Container --> children
    Container --> parent
    Container --> ViewContainer
    
    Sprite["Sprite"]
    Text["Text"] 
    Graphics["Graphics"]
    Mesh["Mesh"]
    
    ViewContainer --> Sprite
    ViewContainer --> Text
    ViewContainer --> Graphics  
    ViewContainer --> Mesh
```

**Container System Properties**

*   **Hierarchical Structure**: `Container` manages child-parent relationships via the `children` array [src/scene/container/Container.ts:41-41]().
*   **Transform Inheritance**: Child transforms are calculated relative to their parents [src/scene/container/Container.ts:749-782]().
*   **Rendering Order**: Children are rendered in the order they appear in the `children` array. Later children render on top.
*   **Lifecycle Management**: Container destruction can be configured to cascade to children [src/scene/container/Container.ts:152-163]().

**Key Container Methods (via ChildrenHelperMixin)**
*   `addChild(...children)`: Adds one or more children to the container [src/scene/container/container-mixins/childrenHelperMixin.ts:16-16]().
*   `removeChild(...children)`: Removes children from the container [src/scene/container/container-mixins/childrenHelperMixin.ts:17-17]().
*   `getChildAt(index)`: Returns the child at the specified index [src/scene/container/container-mixins/childrenHelperMixin.ts:90-90]().
*   `setChildIndex(child, index)`: Changes the position of an existing child [src/scene/container/container-mixins/childrenHelperMixin.ts:113-113]().

Sources: [src/scene/container/Container.ts:35-41](), [src/scene/container/container-mixins/childrenHelperMixin.ts:12-166]()

## Display Objects

Display objects are the visual elements added to the scene graph. In PixiJS v8, most renderable objects extend from `ViewContainer`, which bridges the scene graph with the rendering pipeline.

**Display Object Class Hierarchy**

```mermaid
graph TD
    Container["Container<br/>(base class)"]
    ViewContainer["ViewContainer<br/>(renderable base)"]
    
    renderPipeId["ViewContainer.renderPipeId"]
    batched["ViewContainer.batched"]
    onViewUpdate["ViewContainer.onViewUpdate()"]
    
    ViewContainer --> renderPipeId
    ViewContainer --> batched  
    ViewContainer --> onViewUpdate
    
    Container --> ViewContainer
    
    Sprite["Sprite<br/>renderPipeId: 'sprite'"]
    Text["Text<br/>renderPipeId: 'text'"]
    BitmapText["BitmapText<br/>renderPipeId: 'bitmapText'"] 
    HTMLText["HTMLText<br/>renderPipeId: 'htmlText'"]
    Graphics["Graphics<br/>renderPipeId: 'graphics'"]
    Mesh["Mesh<br/>renderPipeId: 'mesh'"]
    TilingSprite["TilingSprite<br/>renderPipeId: 'tilingSprite'"]
    NineSliceSprite["NineSliceSprite<br/>renderPipeId: 'nineSliceSprite'"]
    
    ViewContainer --> Sprite
    ViewContainer --> Text
    ViewContainer --> BitmapText
    ViewContainer --> HTMLText
    ViewContainer --> Graphics
    ViewContainer --> Mesh
    ViewContainer --> TilingSprite
    ViewContainer --> NineSliceSprite
```

**Core Display Object Types**

| Class | `renderPipeId` | Key Role |
| :--- | :--- | :--- |
| `Sprite` | `'sprite'` | Displays a single texture [src/scene/sprite/Sprite.ts:169-169](). |
| `Text` | `'text'` | Renders text using the Canvas API [src/scene/text/Text.ts:167-167](). |
| `BitmapText` | `'bitmapText'` | High-performance text using pre-rendered textures [src/scene/text-bitmap/BitmapText.ts:131-131](). |
| `HTMLText` | `'htmlText'` | Renders rich text using HTML/CSS via SVG `foreignObject` [src/scene/text-html/HTMLText.ts:172-172](). |
| `Graphics` | `'graphics'` | Renders vector shapes and paths [src/scene/graphics/shared/Graphics.ts:98-98](). |
| `Mesh` | `'mesh'` | Flexible rendering using custom `Geometry` and `Shader` [src/scene/mesh/shared/Mesh.ts:100-100](). |
| `TilingSprite` | `'tilingSprite'` | Efficiently repeats a texture across an area [src/scene/sprite-tiling/TilingSprite.ts:164-165](). |
| `NineSliceSprite` | `'nineSliceSprite'` | 9-slice scaling for UI elements [src/scene/sprite-nine-slice/NineSliceSprite.ts:177-179]().

Sources: [src/scene/sprite/Sprite.ts:98-134](), [src/scene/text/Text.ts:83-162](), [src/scene/graphics/shared/Graphics.ts:64-95](), [src/scene/mesh/shared/Mesh.ts:78-98]()

## Transform System

Every `Container` possesses a transform system that handles its position, scale, rotation, and skew.

**Transform Properties**

| Property | Implementation | Description |
| :--- | :--- | :--- |
| `position` | `ObservablePoint` | Local X and Y coordinates. |
| `scale` | `ObservablePoint` | Local scaling factor (default 1, 1). |
| `rotation` | `number` | Local rotation in radians. |
| `pivot` | `ObservablePoint` | The origin point for rotation and scaling within the object. |
| `skew` | `ObservablePoint` | Skewing transformation. |

**Coordinate Spaces**

1.  **Local Space**: Coordinates relative to the object's own origin.
2.  **World Space**: Global coordinates relative to the root of the stage.
3.  **Group Space**: Coordinates relative to the nearest `RenderGroup` ancestor.

**Matrix Hierarchy**

*   `localTransform`: The matrix representing the object's own transform properties [src/scene/container/Container.ts:5-5]().
*   `worldTransform`: The calculated global matrix including all parent transforms.

Sources: [src/scene/container/Container.ts:43-49](), [src/scene/container/Container.ts:749-782]()

## Ticker Loop

The `Ticker` class manages the animation loop, providing a mechanism to execute functions repeatedly on each frame. It's crucial for animations, game logic, and continuous updates.

**Ticker Class Structure**

```mermaid
graph TD
    Ticker["Ticker"]
    add["Ticker.add(callback, context, priority)"]
    addOnce["Ticker.addOnce(callback, context, priority)"]
    remove["Ticker.remove(callback, context)"]
    start["Ticker.start()"]
    stop["Ticker.stop()"]
    update["Ticker.update()"]
    
    deltaTime["Ticker.deltaTime"]
    deltaMS["Ticker.deltaMS"]
    elapsedMS["Ticker.elapsedMS"]
    lastTime["Ticker.lastTime"]
    autoStart["Ticker.autoStart"]

    Ticker --> add
    Ticker --> addOnce
    Ticker --> remove
    Ticker --> start
    Ticker --> stop
    Ticker --> update
    Ticker --> deltaTime
    Ticker --> deltaMS
    Ticker --> elapsedMS
    Ticker --> lastTime
    Ticker --> autoStart
```

**Key Ticker Properties and Methods**

*   `add(callback, context, priority)`: Adds a listener function to the ticker [src/ticker/Ticker.ts:71-71]().
    *   `priority`: Listeners can be assigned a `UPDATE_PRIORITY` (e.g., `HIGH`, `NORMAL`, `LOW`) to control execution order [src/ticker/const.ts:1-1]().
*   `addOnce(callback, context, priority)`: Adds a listener that will be called only once on the next frame [src/ticker/Ticker.ts:61-64]().
*   `remove(callback, context)`: Removes a previously added listener.
*   `start()`: Starts the ticker, requesting animation frames.
*   `stop()`: Stops the ticker, pausing the animation loop.
*   `deltaTime`: A dimensionless scalar representing the fraction of a frame at the target framerate, useful for frame-independent animations [src/ticker/Ticker.ts:142-142]().
*   `deltaMS`: Time elapsed in milliseconds from the last frame, capped and scaled by `speed` [src/ticker/Ticker.ts:167-167]().
*   `elapsedMS`: Raw time elapsed in milliseconds, uncapped and unscaled [src/ticker/Ticker.ts:180-180]().
*   `lastTime`: The timestamp of the last update [src/ticker/Ticker.ts:195-195]().
*   `autoStart`: If `true`, the ticker automatically starts when a listener is added [src/ticker/Ticker.ts:125-125]().

Sources: [src/ticker/Ticker.ts:71-196](), [src/ticker/const.ts:1-1]()

## Culling

Culling is an optimization technique used to improve rendering performance by preventing objects that are outside the camera's view or are too small to be visible from being rendered. PixiJS provides culling capabilities through the `cullingMixin`.

**Culling Mechanism**

*   **`cullingMixin`**: This mixin adds culling functionality to `Container` objects [src/scene/container/Container.ts:3-3]().
*   **`cullable` property**: A boolean flag on a `Container` that determines if it should be considered for culling. If `false`, the object and its children will always be rendered.
*   **`cullArea`**: A `Rectangle` defining the area within which the object must be to be rendered. If an object's bounds do not intersect with the `cullArea`, it is culled.
*   **`renderGroup`**: Culling is often managed at the `RenderGroup` level, which can efficiently determine visibility for a collection of objects.

**Benefits of Culling**

*   **Reduced Draw Calls**: Fewer objects sent to the GPU.
*   **Improved Frame Rates**: Less processing for objects not in view.
*   **Lower CPU Usage**: Less time spent traversing and preparing invisible parts of the scene graph.

Sources: [src/scene/container/Container.ts:3-3](), [src/scene/container/container-mixins/getFastGlobalBoundsMixin.ts:1-1](), [src/scene/container/container-mixins/collectRenderablesMixin.ts:1-1]()

## Rendering Lifecycle

The rendering process in PixiJS is driven by a system of "Pipes" and "Instructions".

1.  **Scene Update**: The ticker triggers an update. Changes in display objects call `onViewUpdate()` [src/scene/text/Text.ts:172-172]().
2.  **Instruction Generation**: The renderer traverses the scene graph. For each `ViewContainer`, it identifies the appropriate `RenderPipe` via `renderPipeId` [src/scene/view/ViewContainer.ts:100-100]().
3.  **Batching**: If `batched` is true, the renderer attempts to combine the object with previous ones to reduce draw calls [src/scene/sprite/Sprite.ts:172-172]().
4.  **Execution**: The `RenderPipe` converts instructions into GPU commands (WebGL or WebGPU).

**GraphicsContext and Reuse**
For `Graphics` objects, the `GraphicsContext` stores drawing instructions (fills, strokes, paths). Multiple `Graphics` objects can share a single `GraphicsContext` to reuse GPU-ready geometry [src/scene/graphics/shared/GraphicsContext.ts:76-80]().

Sources: [src/scene/graphics/shared/Graphics.ts:109-137](), [src/scene/graphics/shared/GraphicsContext.ts:71-74](), [src/scene/view/ViewContainer.ts:38-108]()

---

# Page: Build System and Development Infrastructure

# Build System and Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .configs/knip.jsonc
- .github/actions/setup/action.yml
- .github/actions/unit/action.yml
- .github/workflows/publish-branch.yaml
- .github/workflows/publish-switch.yml
- .github/workflows/pull-name.yml
- .github/workflows/pull-unit.yml
- .github/workflows/pull-visuals.yml
- .github/workflows/push.yml
- .github/workflows/release.yml
- .github/workflows/stack-blitz-publish.yaml
- .gitignore
- .nvmrc
- package-lock.json
- package.json
- scripts/index/index.mts
- scripts/release.mts
- scripts/types/fixTypes.mts
- scripts/utils/exports.mts
- src/assets/__tests__/unresolved.test.ts
- tsconfig.json

</details>



This document provides a comprehensive overview of PixiJS's build system and development infrastructure. It covers the complete workflow from source code compilation to testing, bundling, and release preparation. The system is designed to support a modular TypeScript codebase with multiple output formats, comprehensive testing, and automated quality assurance.

For detailed build configuration and bundling processes, see [Build Configuration](#2.1). For information about the visual testing framework, see [Visual Testing Framework](#2.2). For the overall architecture that this build system supports, see [Architecture Overview](#3).

## Build System Architecture

The PixiJS build system is built around multiple coordinated tools that handle compilation, bundling, testing, and quality assurance. The system supports both library builds and application bundles with different output formats.

Title: Build System Data Flow
```mermaid
flowchart TD
    subgraph "Source Code"
        SRC["src/ TypeScript Sources"]
        TESTS["tests/ Test Suites"]
        SCRIPTS["scripts/ Build Scripts"]
    end

    subgraph "Build Configuration"
        PKG["package.json scripts"]
        TS["tsconfig.json"]
        ROLLUP["rollup.config.js"]
        JEST["jest.config.js"]
    end

    subgraph "Build Pipeline"
        TSC["TypeScript Compilation"]
        BUILD_MTS["scripts/build.mts"]
        ROLLUPBUILD["Rollup Bundling"]
        DTSBUNDLE["dts-bundle-generator"]
    end

    subgraph "Output Artifacts"
        LIB["lib/ (CJS/ESM Modules)"]
        DIST["dist/ (Bundled Files)"]
        TYPES["lib/index.d.ts"]
        DOCS[".s3_uploads/docs/"]
    end

    subgraph "Quality Assurance"
        UNITTEST["jest unit"]
        VISUALTEST["jest visual"]
        LINT["eslint"]
        TYPECHECK["test:types"]
    end

    SRC --> TSC
    SCRIPTS --> BUILD_MTS
    
    PKG --> BUILD_MTS
    PKG --> ROLLUPBUILD
    PKG --> DTSBUNDLE
    
    TS --> TSC
    ROLLUP --> ROLLUPBUILD
    
    TSC --> LIB
    BUILD_MTS --> LIB
    BUILD_MTS --> DIST
    DTSBUNDLE --> TYPES
    
    TESTS --> UNITTEST
    TESTS --> VISUALTEST
    SRC --> LINT
    SRC --> TYPECHECK
```

**Build Pipeline Overview**
The build system coordinates multiple tools through npm scripts defined in `package.json`. The main build command `npm run build` executes `node ./scripts/build.mts` [package.json:40](), which handles the orchestration of Rollup for bundling and TypeScript for individual module compilation. The project uses a workspace-like structure for its `examples` and `playground` [package.json:16-19]().

Sources: [package.json:16-47](), [tsconfig.json:1-34]()

## Development Workflow

The development workflow supports both active development and continuous integration through watch modes, testing, and automated quality checks.

Title: Local Development Infrastructure
```mermaid
flowchart LR
    subgraph "Development Commands"
        START["npm start"]
        WATCHLIB["npm run watch:lib"]
        TESTVIS["npm run test:visual"]
    end

    subgraph "Watch System"
        NODEMON["nodemon"]
        BUILD_DEV["build.mts --dev"]
        PLAYGROUND["playground/"]
    end

    subgraph "Development Server"
        HTTPSERVER["http-server"]
        VIS_ASSETS["tests/visual/assets/"]
    end

    START --> NODEMON
    START --> PLAYGROUND
    WATCHLIB --> NODEMON
    NODEMON --> BUILD_DEV
    
    TESTVIS --> HTTPSERVER
    HTTPSERVER --> VIS_ASSETS
```

**Development Environment Setup**
The development environment uses `nodemon` to watch for file changes in the `src/` directory [package.json:45-46](). The `npm start` command simultaneously launches the development playground and the library watcher [package.json:38](). For visual testing, a local `http-server` is used to serve assets required for scene rendering.

Sources: [package.json:38-47]()

## Testing Infrastructure

PixiJS employs a comprehensive testing strategy that includes unit testing, visual regression testing, and type checking across multiple renderer backends.

Title: Visual Testing Logic (Natural Language to Code)
```mermaid
flowchart TD
    subgraph "Test Definition"
        SCENE_FILE["*.scene.ts"]
        TEST_SCENE["TestScene Interface"]
    end

    subgraph "Execution Engine"
        VISUAL_TEST_TS["tests/visual/visuals.test.ts"]
        RENDER_TEST["renderTest() function"]
        AUTO_DETECT["autoDetectRenderer()"]
    end

    subgraph "Validation"
        PIXELMATCH["pixelmatch"]
        SNAPSHOTS["tests/visual/snapshots/*.png"]
        PR_UPLOADS[".pr_uploads/visual/"]
    end

    SCENE_FILE -- "implements" --> TEST_SCENE
    VISUAL_TEST_TS -- "iterates" --> SCENE_FILE
    VISUAL_TEST_TS -- "calls" --> RENDER_TEST
    RENDER_TEST -- "configures" --> AUTO_DETECT
    RENDER_TEST -- "compares with" --> PIXELMATCH
    PIXELMATCH -- "reads" --> SNAPSHOTS
    PIXELMATCH -- "on failure" --> PR_UPLOADS
```

**Testing Framework Architecture**
The testing infrastructure uses Jest. Visual tests are particularly critical, utilizing `pixelmatch` [package.json:109]() to compare the output of different renderers against stored snapshots. If a test fails in a CI environment, the diff images are saved to `.pr_uploads/visual/` for debugging. For details, see [Visual Testing Framework](#2.2).

Sources: [package.json:48-52, 109]()

## Package Management and Exports

PixiJS uses a sophisticated package export system to provide multiple entry points and support different environments.

| Export Path | Purpose | Environment | Source Entry |
|-------------|---------|-------------|--------------|
| `.` | Main library entry | Universal | `src/index.ts` |
| `./browser` | Browser-optimized | Browser | `src/bundle.browser.ts` [package.json:132]() |
| `./webworker` | Web Worker support | Worker | `src/bundle.webworker.ts` [package.json:188]() |
| `./math-extras` | Extended math utils | Universal | `src/bundle.math-extras.ts` [package.json:138]() |
| `./unsafe-eval` | CSP-compliant eval | Universal | `src/bundle.unsafe-eval.ts` [package.json:146]() |

**Bundle Configuration**
The `package.json` defines a `bundles` array that maps source entry points to distribution targets [package.json:130-191](). This configuration drives the `build.mts` script to generate specialized versions of the library, such as `dist/pixi.mjs` for modern browsers and `dist/webworker.mjs` for offscreen rendering [package.json:133, 189](). For details, see [Build Configuration](#2.1).

Sources: [package.json:130-191]()

## Build Output Structure

The build system generates multiple output directories with different purposes and target audiences.

Title: Directory Mapping (Code Entity Space)
```mermaid
flowchart TD
    ROOT["/ (Project Root)"]
    
    ROOT --> SRC_DIR["src/ (TypeScript Sources)"]
    ROOT --> LIB_DIR["lib/ (Compiled Modules)"]
    ROOT --> DIST_DIR["dist/ (Bundled Assets)"]
    ROOT --> S3_DIR[".s3_uploads/ (Release Staging)"]
    ROOT --> PR_DIR[".pr_uploads/ (CI Artifacts)"]

    LIB_DIR --> INDEX_MJS["index.mjs (ESM Entry)"]
    LIB_DIR --> INDEX_JS["index.js (CJS Entry)"]
    LIB_DIR --> INDEX_DTS["index.d.ts (Types)"]

    DIST_DIR --> BUNDLE_JS["pixi.js (UMD)"]
    DIST_DIR --> BUNDLE_MJS["pixi.mjs (ESM Bundle)"]
    
    S3_DIR --> DOCS_DIR["docs/ (Typedoc Output)"]
    PR_DIR --> VIS_DIFFS["visual/ (Test Failures)"]
```

**Output Directory Structure**
- `lib/`: Contains the compiled TypeScript files in both CommonJS and ESM formats, preserving the source structure for fine-grained imports [package.json:20-22]().
- `dist/`: Contains the final minified bundles intended for CDNs and direct browser usage [package.json:31]().
- `.s3_uploads/`: A staging area for files that will be uploaded to S3 during the release process, including documentation and bundles [.gitignore:54-56]().
- `.pr_uploads/`: A temporary directory for artifacts generated during pull request checks, such as visual test diff images [.gitignore:51-53]().

Sources: [package.json:20-22, 31](), [.gitignore:34-36, 51-56]()

## Quality Assurance Pipeline

The QA pipeline ensures code quality through multiple automated checks that run both locally and in CI environments.

**Quality Assurance Integration**
The project uses `husky` for git hooks [package.json:101]() and `lint-staged` to run `eslint` on changed files [package.json:57-59](). The CI pipeline, defined in GitHub Workflows, executes unit tests, visual tests, and type checking on every push and pull request [.github/workflows/pull-unit.yml:1-30](), [.github/workflows/pull-visuals.yml:1-24](). The release process is fully automated, including publishing to NPM and deploying to S3 [.github/workflows/release.yml:1-65]().

Sources: [package.json:57-59, 101](), [.github/workflows/release.yml:1-65](), [.github/workflows/push.yml:1-46](), [.github/workflows/pull-unit.yml:1-30](), [.github/workflows/pull-visuals.yml:1-24]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .nvmrc
- package-lock.json
- package.json
- scripts/index/index.mts
- scripts/release.mts
- scripts/types/fixTypes.mts
- scripts/utils/exports.mts
- src/assets/__tests__/unresolved.test.ts
- tsconfig.json
- types/Jest.d.ts
- types/PixiMixins.d.ts
- types/Shaders.d.ts

</details>



This document details the PixiJS build system architecture, including build scripts, TypeScript compilation, Rollup bundling, and the package exports system. The build configuration supports multiple output formats, development workflows, and modular package distribution.

For information about visual testing infrastructure that integrates with the build system, see [Visual Testing Framework](#2.2). For overall development workflow context, see [Build System and Development Infrastructure](#2).

## Build System Overview

The PixiJS build system orchestrates multiple compilation and bundling processes to produce library distributions, type definitions, and development artifacts. The system is driven by a custom build script located at `./scripts/build.mts` [package.json:40]().

### Build Process Flow

The build system executes a coordinated sequence managed by the `build` npm script.

Title: "Build Pipeline Architecture"
```mermaid
flowchart TD
    subgraph "Source Files"
        SRC["src/ TypeScript Source"]
        SHADERS["Shader Files (.vert, .frag, .wgsl)"]
    end

    subgraph "Build Controller"
        BUILD_MTS["scripts/build.mts"]
    end

    subgraph "Compilation Engines"
        ESBUILD["esbuild (Fast JS/TS)"]
        ROLLUP["Rollup (Bundling)"]
        DTS["dts-bundle-generator"]
    end

    subgraph "Output Artifacts"
        LIB["lib/ (ESM/CJS Modules)"]
        DIST["dist/ (Browser Bundles)"]
        TYPES_OUT["lib/index.d.ts"]
    end

    SRC --> BUILD_MTS
    SHADERS --> BUILD_MTS

    BUILD_MTS --> ESBUILD
    BUILD_MTS --> ROLLUP
    BUILD_MTS --> DTS

    ESBUILD --> LIB
    ROLLUP --> DIST
    DTS --> TYPES_OUT
```

Sources: [package.json:40-42](), [package.json:91](), [package.json:113]()

## Build Scripts Architecture

The build system is controlled through npm scripts that orchestrate different compilation phases. Each script serves a specific purpose in the overall build pipeline.

| Script | Purpose | Implementation |
|--------|---------|--------------|
| `clean` | Remove build artifacts | `rimraf "{lib,dist}"` [package.json:39]() |
| `build` | Full production build | `node ./scripts/build.mts` [package.json:40]() |
| `build:lib` | Development library build | `node ./scripts/build.mts --lib --dev` [package.json:41]() |
| `watch:lib` | Incremental dev build | `nodemon` watching `./src/*` [package.json:46]() |
| `dist` | Distribution release build | `clean` + `build` + `build:docs` [package.json:44]() |
| `test` | Run all test suites | `node ./scripts/test.mts` [package.json:48]() |

The build process follows this sequence:
1.  **Clean phase** - Removes existing `lib` and `dist` directories [package.json:39]().
2.  **Library Generation** - Compiles TypeScript source into `lib/` using `esbuild` for speed [package.json:91]().
3.  **Rollup bundling** - Produces browser-compatible UMD and ESM bundles in `dist/` [package.json:113]().
4.  **Declaration processing** - Generates bundled type definitions using `dts-bundle-generator` [package.json:90]().

Sources: [package.json:37-56]()

## TypeScript Configuration System

The TypeScript compilation uses `tsconfig.json` to define the language standards and path mappings used throughout the monorepo.

Title: "TypeScript Entity Mapping"
```mermaid
graph TB
    subgraph "Compiler Options"
        TARGET["target: es2020"]
        MOD["module: ESNext"]
        STRICT["strict: true"]
    end

    subgraph "Path Aliases"
        TILDE["~/* -> ./src/*"]
        PIXI_JS["pixi.js -> ./src/index.ts"]
        TESTS["@test-utils -> ./tests/utils/index.ts"]
    end

    subgraph "Type Definitions"
        NODE["types: node"]
        WEBGPU["types: @webgpu/types"]
    end

    TARGET --> tsconfig.json
    TILDE --> tsconfig.json
    WEBGPU --> tsconfig.json
```

The configuration targets `es2020` [tsconfig.json:3]() and includes support for `WebWorker` and `DOM` environments [tsconfig.json:4](). It uses a `~` alias to allow internal source files to reference each other without complex relative paths [tsconfig.json:23]().

Sources: [tsconfig.json:1-34]()

## Rollup Bundling System

The bundling system creates multiple distribution formats defined in the `bundles` array within `package.json` [package.json:130]().

### Bundle Configurations

Each bundle entry defines the source entry point and the resulting browser files.

| Bundle Name | Source | Target (UMD) | Module (ESM) |
|-------------|--------|--------------|--------------|
| Browser | `src/bundle.browser.ts` | `dist/pixi.js` | `dist/pixi.mjs` |
| Math Extras | `src/bundle.math-extras.ts` | `dist/packages/math-extras.js` | `dist/packages/math-extras.mjs` |
| Unsafe Eval | `src/bundle.unsafe-eval.ts` | `dist/packages/unsafe-eval.js` | `dist/packages/unsafe-eval.mjs` |
| WebWorker | `src/bundle.webworker.ts` | `dist/webworker.js` | `dist/webworker.mjs` |

Sources: [package.json:131-191]()

## Package Exports System

PixiJS uses the modern `exports` field in `package.json` to provide fine-grained control over how different environments (Node.js, Browser, Bundlers) resolve the library. The `scripts/utils/exports.mts` script [scripts/utils/exports.mts:1-134]() dynamically generates the `exports` field in `package.json` based on predefined sub-imports and specific entry points.

Title: "Package Export Resolution"
```mermaid
graph TD
    subgraph "Entry Point: pixi.js"
        ROOT["."]
        BROWSER["./browser"]
        WORKER["./webworker"]
        GIF["./gif"]
        HTML_SOURCE["./html-source"]
    end

    subgraph "Conditions"
        TYPES_LT_6["types@<6.0"]
        TYPES["types"]
        IMPORT["import"]
        REQUIRE["require"]
    end

    subgraph "File Targets"
        INDEX_MJS["lib/index.mjs"]
        INDEX_JS["lib/index.js"]
        INDEX_DTS["lib/index.d.ts"]
        INDEX_LEGACY_DTS["lib/index.legacy.d.ts"]
        BROWSER_ALL_MJS["lib/environment-browser/browserAll.mjs"]
        BROWSER_ALL_JS["lib/environment-browser/browserAll.js"]
        WEBWORKER_ALL_MJS["lib/environment-webworker/webworkerAll.mjs"]
        WEBWORKER_ALL_JS["lib/environment-webworker/webworkerAll.js"]
        GIF_INIT_MJS["lib/gif/init.mjs"]
        GIF_INIT_JS["lib/gif/init.js"]
        GIF_INIT_LEGACY_DTS["lib/gif/init.legacy.d.ts"]
        HTML_SOURCE_INIT_MJS["lib/html-source/init.mjs"]
        HTML_SOURCE_INIT_JS["lib/html-source/init.js"]
        HTML_SOURCE_INIT_LEGACY_DTS["lib/html-source/init.legacy.d.ts"]
    end

    ROOT --> TYPES_LT_6 --> INDEX_LEGACY_DTS
    ROOT --> TYPES --> INDEX_DTS
    ROOT --> IMPORT --> INDEX_MJS
    ROOT --> REQUIRE --> INDEX_JS

    BROWSER --> IMPORT --> BROWSER_ALL_MJS
    BROWSER --> REQUIRE --> BROWSER_ALL_JS

    WORKER --> IMPORT --> WEBWORKER_ALL_MJS
    WORKER --> REQUIRE --> WEBWORKER_ALL_JS

    GIF --> TYPES_LT_6 --> GIF_INIT_LEGACY_DTS
    GIF --> TYPES --> GIF_INIT_DTS["lib/gif/init.d.ts"]
    GIF --> IMPORT --> GIF_INIT_MJS
    GIF --> REQUIRE --> GIF_INIT_JS

    HTML_SOURCE --> TYPES_LT_6 --> HTML_SOURCE_INIT_LEGACY_DTS
    HTML_SOURCE --> TYPES --> HTML_SOURCE_INIT_DTS["lib/html-source/init.d.ts"]
    HTML_SOURCE --> IMPORT --> HTML_SOURCE_INIT_MJS
    HTML_SOURCE --> REQUIRE --> HTML_SOURCE_INIT_JS
```

The `exportFields` object [scripts/utils/exports.mts:51]() defines the main entry point (`.`) and specific environment entry points (`./browser`, `./webworker`). It also includes entries for features like `./gif` and `./html-source` [scripts/utils/exports.mts:80-103](). The script iterates through `subImports` [scripts/utils/exports.mts:7]() to generate export fields for various modules such as `./accessibility`, `./math-extras`, and `./filters` [scripts/utils/exports.mts:8-29](). This structure supports tree-shaking by allowing developers to import only the specific systems they need.

Sources: [scripts/utils/exports.mts:1-134](), [package.json:20-29](), [package.json:51-104]()

## Side Effects and Initialization

The build system manages "side effects"—code that runs automatically upon import to register systems or inject functionality.

The `sideEffects` array in `package.json` [package.json:193]() lists modules that must not be tree-shaken if the package is used. These typically include `init` files that register:
-   **Environment**: `./lib/environment-browser/browserAll.*` [package.json:194]()
-   **Main Index**: `./lib/index.*` [package.json:196]()
-   **Rendering Systems**: `./lib/rendering/init.*` [package.json:197]()
-   **Spritesheet**: `./lib/spritesheet/init.*` [package.json:198]()
-   **Texture Utilities**: `./lib/rendering/renderers/shared/texture/utils/textureFrom.*` [package.json:199]()
-   **Feature Systems**: `./lib/gif/init.*`, `./lib/html-source/init.*`, `./lib/accessibility/init.*`, `./lib/advanced-blend-modes/init.*`, `./lib/app/init.*`, `./lib/compressed-textures/dds/init.*`, etc. [package.json:200-207]()

The `scripts/utils/exports.mts` script also dynamically populates the `sideEffects` array based on the `subImports` list [scripts/utils/exports.mts:116-127]().

Sources: [package.json:193-207](), [scripts/utils/exports.mts:105-127]()

## Type Fixing and Generation

The build process includes several steps to ensure correct and comprehensive TypeScript type definitions. The `scripts/types/fixTypes.mts` script [scripts/types/fixTypes.mts:1-107]() is responsible for these fixes.

### Mixin Reference Paths

The `addMixinReferencePaths` function [scripts/types/fixTypes.mts:21-40]() scans all `.d.ts` files in the `src` directory and adds `/// <reference path="..." />` directives to `lib/index.d.ts`. This ensures that mixin type definitions, such as those found in `types/PixiMixins.d.ts` [types/PixiMixins.d.ts:1-19](), are correctly included in the main declaration file.

### Shader Type Declarations

The `copyShaders` function [scripts/types/fixTypes.mts:43-60]() copies `types/Shaders.d.ts` [types/Shaders.d.ts:1-20]() to the `lib` folder and adds a reference path to `lib/index.d.ts`. This provides type support for shader files (`.wgsl`, `.vert`, `.frag`) directly within TypeScript.

### Versioned Type Entries

The `writeVersionedEntries` function [scripts/types/fixTypes.mts:81-103]() handles compatibility for different TypeScript versions, specifically for WebGPU types.
-   It copies `types/WebGPUCanvas.d.ts` to `lib/WebGPUCanvas.d.ts` and references it in `lib/index.d.ts`.
-   For TypeScript versions older than 6.0 (which lack native WebGPU types), it generates `.legacy.d.ts` files for the main `index`, `gif/init`, and `html-source/init` entry points. These legacy files include `/// <reference types="@webgpu/types" />` to pull in the necessary WebGPU declarations.
-   The `package.json` `typesVersions` field [package.json:23-28]() and `exports` conditions (`types@<6.0`) [scripts/utils/exports.mts:40]() direct older TypeScript versions to these legacy declaration files.

Sources: [scripts/types/fixTypes.mts:1-107](), [types/PixiMixins.d.ts:1-19](), [types/Shaders.d.ts:1-20](), [package.json:23-28](), [scripts/utils/exports.mts:40]()

## Index Generation

The `scripts/index/index.mts` script [scripts/index/index.mts:1-93]() automatically generates `index.ts` files within each subdirectory of `src`. These `index.ts` files re-export all non-`init.ts`, non-`browserAll.ts`, non-`webworkerAll.ts`, and non-`*.worker.ts` TypeScript files, as well as shader files (`.vert`, `.frag`, `.glsl`, `.wgsl`). This simplifies imports within the codebase and ensures that all public API components are easily discoverable.

The script performs the following actions:
1.  Finds all directories within `src` [scripts/index/index.mts:8]().
2.  For each directory, it finds all TypeScript files, excluding specific patterns like `init.ts`, `browserAll.ts`, `webworkerAll.ts`, `*.worker.ts`, `index.ts`, and test/docs directories [scripts/index/index.mts:11-31]().
3.  Generates `export * from './file';` statements for each found TypeScript file [scripts/index/index.mts:37]().
4.  Finds all shader files (`.vert`, `.frag`, `.glsl`, `.wgsl`) within the directory [scripts/index/index.mts:41]().
5.  Generates `export { default as ShaderName } from './shader.ext';` statements for each shader, converting the filename to a PascalCase identifier [scripts/index/index.mts:44-53]().
6.  Combines these export statements and writes them to the `index.ts` file in the respective directory [scripts/index/index.mts:59-60]().
7.  Supports `--check` mode to verify if `index.ts` files are up-to-date and `--write` mode to update them [scripts/index/index.mts:67-87]().

Sources: [scripts/index/index.mts:1-93]()

## Development Workflow Integration

The build system is designed for rapid iteration.

1.  **Watch Mode**: `npm run watch:lib` uses `nodemon` to watch for changes in `.ts`, `.vert`, `.frag`, and `.wgsl` files [package.json:46]().
2.  **Visual Testing**: Integrated into the build pipeline via `npm run test:visual` [package.json:49](). When tests fail, artifacts are saved to `.pr_uploads/visual/` [package.json:52]().
3.  **CI/CD**: GitHub Actions handle the automated build and distribution. The `Release` workflow runs `npm run dist` [package.json:44]() and uploads the contents of `dist/` to GitHub Releases and S3 [package.json:44]().
4.  **Release Process**: The `npm run release` script [package.json:55]() executes `scripts/release.mts` [scripts/release.mts:1-37](), which bumps the version of all packages, updates `package.json` and `package-lock.json`, commits the changes, and pushes tags to Git.

Sources: [package.json:39-56](), [scripts/release.mts:1-37]()

---

# Page: Visual Testing Framework

# Visual Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/visual/assets/bunny.1.png
- tests/visual/assets/bunny.png
- tests/visual/assets/profile-abel@2x.jpg
- tests/visual/scenes/sprite/sprite.scene.ts
- tests/visual/snapshots/mipmap-scene-ts-webgl1.png
- tests/visual/snapshots/mipmap-scene-ts-webgl2.png
- tests/visual/snapshots/mipmap-scene-ts-webgpu.png
- tests/visual/tester.ts
- tests/visual/types.ts
- tests/visual/visuals.test.ts

</details>



## Purpose and Scope

The Visual Testing Framework ensures rendering consistency across PixiJS's multiple renderer backends (WebGL1, WebGL2, WebGPU, and Canvas) by capturing snapshots of rendered scenes and performing pixel-perfect comparisons against reference images. This system automatically validates that visual output remains consistent when code changes are made, preventing rendering regressions across different hardware abstraction layers. [tests/visual/tester.ts:33-48](), [tests/visual/visuals.test.ts:5-20]()

## Architecture Overview

The visual testing framework operates as a Jest-based system that discovers scene files, renders them across different renderer types, and compares the output against stored snapshots.

Title: Visual Testing Framework Component Relationship
```mermaid
graph TB
    subgraph "Test Discovery"
        GLOB["`glob.sync('**/*.scene.ts')`"]
        SCENES["`TestScene` Objects"]
        FILTER["`SCENE_FILTER` Env"]
    end
    
    subgraph "Test Execution"
        RUNNER["`visuals.test.ts`"]
        TESTER["`renderTest()`"]
        RENDERER_FACTORY["`getRenderer()`"]
    end
    
    subgraph "Rendering Pipeline"
        AUTO["`autoDetectRenderer()`"]
        EXTRACT["`renderer.extract.canvas()`"]
        STAGE["`Container` (Stage)"]
    end
    
    subgraph "Comparison System"
        PIXELMATCH["`pixelmatch()`"]
        PNGJS["`PNG.sync.read()`"]
        DIFF["`saveSnapShot()` (Diff)"]
    end
    
    subgraph "Resource Management"
        ASSETS["`Assets.init()`"]
        POOL["`TexturePool.clear()`"]
        GC["`RenderableGCSystem`"]
    end

    GLOB --> SCENES
    SCENES --> FILTER
    FILTER --> RUNNER
    RUNNER --> TESTER
    TESTER --> RENDERER_FACTORY
    RENDERER_FACTORY --> AUTO
    
    TESTER --> STAGE
    STAGE --> EXTRACT
    
    EXTRACT --> PIXELMATCH
    PNGJS --> PIXELMATCH
    PIXELMATCH --> DIFF
    
    TESTER --> ASSETS
    TESTER --> POOL
    AUTO --> GC
```
Sources: [tests/visual/visuals.test.ts:1-20](), [tests/visual/tester.ts:56-112](), [src/rendering/renderers/shared/texture/RenderableGCSystem.ts:73-87]()

## Test Discovery and Execution Flow

The framework follows a systematic approach to discover, filter, and execute visual tests across multiple renderer backends. It leverages `glob` to find `.scene.ts` files and `require` to load the scene definitions. [tests/visual/visuals.test.ts:11-20]()

Title: Visual Test Execution Logic
```mermaid
flowchart TD
    START["`npm run test:visual`"]
    DISCOVER["`glob.sync('**/*.scene.ts')`"]
    LOAD["`require(scenePath).scene`"]
    
    subgraph "Filtering Logic"
        ONLYCHECK{"`scene.data.only?`"}
        CICHECK{"`isCI && scene.data.only?`"}
        SKIPCI{"`isCI && scene.data.skipCI?`"}
        ERROR["`throw Error`"]
    end
    
    subgraph "Initialization"
        RESETASSETS["`Assets.reset()`"]
        SETBASE["`setAssetBasePath()`"]
        CLEARTEXTURES["`TexturePool.clear()`"]
    end
    
    subgraph "Renderer Iteration"
        LOOP["`renderers.forEach(rendererType)`"]
        GET_R["`getRenderer(rendererType)`"]
        CREATE["`scene.data.create(scene, renderer)`"]
        EXTRACT["`renderer.extract.canvas()`"]
    end
    
    subgraph "Validation"
        COMPARE["`pixelmatch(prev, current)`"]
        THRESHOLD{"`match > pixelMatch?`"}
        SAVEDIFF["`saveSnapShot(.pr_uploads)`"]
        PASS["`expect(res).toBeLessThanOrEqual()`"]
    end
    
    START --> DISCOVER
    DISCOVER --> LOAD
    LOAD --> ONLYCHECK
    ONLYCHECK -->|Yes| CICHECK
    ONLYCHECK -->|No| SKIPCI
    CICHECK -->|Yes| ERROR
    CICHECK -->|No| SKIPCI
    SKIPCI -->|No| RESETASSETS
    SKIPCI -->|Yes| START
    
    RESETASSETS --> SETBASE
    SETBASE --> CLEARTEXTURES
    CLEARTEXTURES --> LOOP
    
    LOOP --> GET_R
    GET_R --> CREATE
    CREATE --> EXTRACT
    EXTRACT --> COMPARE
    COMPARE --> THRESHOLD
    THRESHOLD -->|Yes| SAVEDIFF
    THRESHOLD -->|No| PASS
    SAVEDIFF --> PASS
```
Sources: [tests/visual/visuals.test.ts:34-118](), [tests/visual/tester.ts:86-181]()

## Core Components

### Test Runner (`visuals.test.ts`)
The main entry point for visual testing. It handles environment setup, such as setting the `Assets` base path to either a local server or a GitHub raw URL depending on whether it's running in CI. [tests/visual/visuals.test.ts:39-52]()

| Component | Function | Location |
|-----------|----------|----------|
| Scene Discovery | `glob.sync` finds all `.scene.ts` files in `./tests`. | [tests/visual/visuals.test.ts:13]() |
| Renderer Selection | Determines which renderers to run based on `scene.data.renderers` or `excludeRenderers`. | [tests/visual/visuals.test.ts:66-81]() |
| Timeout Handling | Sets long timeouts (10,000s) if `DEBUG_MODE` is active. | [tests/visual/visuals.test.ts:92]() |
| Asset Management | Resets `Assets` and clears `TexturePool` before every test. | [tests/visual/visuals.test.ts:98-102]() |

Sources: [tests/visual/visuals.test.ts:1-118]()

### Visual Tester (`tester.ts`)
The `renderTest` function manages the lifecycle of a single visual snapshot. [tests/visual/tester.ts:86-181]()

1.  **Renderer Acquisition**: Calls `getRenderer` which uses `autoDetectRenderer` with specific preferences (`webgpu`, `webgl`, `canvas`). [tests/visual/tester.ts:56-73]()
2.  **Scene Setup**: Creates a `Container` (stage) and a `Graphics` object to fill the background with the renderer's background color. [tests/visual/tester.ts:96-102]()
3.  **Extraction**: Uses the `renderer.extract.canvas` system to pull the rendered result into an `HTMLCanvasElement`. [tests/visual/tester.ts:108-111]()
4.  **Comparison**: Uses `pixelmatch` to compare the extracted buffer against a saved snapshot in `./tests/visual/snapshots/`. [tests/visual/tester.ts:131-138]()

Sources: [tests/visual/tester.ts:1-181]()

### Renderer Configuration
The framework supports four primary rendering targets via `RenderType`. [tests/visual/types.ts:4]()

| RenderType | `preference` | `preferWebGLVersion` |
|------------|--------------|----------------------|
| `webgpu`   | `webgpu`     | N/A                  |
| `webgl2`   | `webgl`      | 2                    |
| `webgl1`   | `webgl`      | 1                    |
| `canvas`   | `canvas`     | N/A                  |

Sources: [tests/visual/tester.ts:33-48]()

## Resource and Garbage Collection
Visual tests are heavy on GPU resources. To prevent memory leaks during long test suites:
- **TexturePool**: Cleared before every test iteration. [tests/visual/visuals.test.ts:98]()
- **RenderableGCSystem**: Automatically cleans up GPU resources for objects that haven't been rendered for a period (default 1 minute). This system runs every 30 seconds. [src/rendering/renderers/shared/texture/RenderableGCSystem.ts:38-48](), [src/rendering/renderers/shared/texture/RenderableGCSystem.ts:94-101]()
- **Renderer Cleanup**: If custom `RendererOptions` are provided for a specific test, the renderer is destroyed immediately after the test completes. [tests/visual/tester.ts:175-178]()

Sources: [src/rendering/renderers/shared/texture/RenderableGCSystem.ts:73-101](), [tests/visual/tester.ts:175-178]()

## Test Configuration (`TestScene`)

Visual tests are defined by a `TestScene` object. [tests/visual/types.ts:7-20]()

```typescript
export interface TestScene {
    it: string; // Description of the test
    create: (scene: Container, renderer: Renderer) => Promise<void>; // Function to build the scene
    id?: string; // Unique ID for the snapshot filename
    options?: Partial<RendererOptions>; // Custom renderer settings (e.g., antialias)
    pixelMatch?: number; // Threshold for CI (default 100 pixels)
    pixelMatchLocal?: number; // Threshold for local runs
    skip?: boolean; // Skip the test entirely
    skipCI?: boolean; // Skip the test in CI
    only?: boolean; // Run only this test
    renderers?: Partial<RenderTypeFlags> | RenderType[]; // Limit to specific renderers
    excludeRenderers?: RenderType[]; // Exclude specific renderers
}
```
Sources: [tests/visual/types.ts:7-20]()

## Integration and Artifacts

### Scripts
- `npm run test:visual`: Runs the visual test suite. [package.json:41]()
- `npm run lint`: Ensures visual tests follow the `requireTildeImports` rule, enforcing `~/` aliases for internal imports. [eslint.config.mjs:148-155]()

### CI Artifacts
If a visual test fails in CI (where `match > pixelMatch`), the framework generates a "Combined Canvas". [tests/visual/tester.ts:140-150]()
- **Expected**: The reference snapshot.
- **Actual**: What was rendered in the current run.
- **Diff**: A visual heat map of differences.
These are saved to `.pr_uploads/visual/` for inspection in Pull Requests. [tests/visual/tester.ts:171](), [.gitignore:52]()

Sources: [package.json:41](), [eslint.config.mjs:148-155](), [tests/visual/tester.ts:140-171]()

---

# Page: Examples, Playground and Skills Docs

# Examples, Playground and Skills Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/pixijs-application/SKILL.md
- skills/pixijs-application/references/application-options.md
- skills/pixijs-assets/references/bundles.md
- skills/pixijs-assets/references/caching.md
- skills/pixijs-assets/references/svg.md
- skills/pixijs-core-concepts/SKILL.md
- skills/pixijs-core-concepts/references/renderers.md
- skills/pixijs-create/SKILL.md
- skills/pixijs-html-source/SKILL.md
- skills/pixijs-math/SKILL.md
- skills/pixijs/SKILL.md
- skills/pixijs/references/index.md
- src/__docs__/concepts/architecture.md
- src/__docs__/concepts/performance-tips.md
- src/app/__docs__/app.md
- src/extensions/Extensions.ts
- src/extensions/__docs__/extensions.md
- src/index.docs.ts
- src/rendering/init.ts
- src/rendering/renderers/__tests__/RendererLoader.test.ts
- src/rendering/renderers/autoDetectRenderer.ts
- src/rendering/renderers/canvas/CanvasRenderer.ts
- src/rendering/renderers/shared/texture/utils/textureFrom.ts

</details>



This page describes the various resources available for learning and experimenting with PixiJS: the examples gallery, the Vite-based playground application, StackBlitz templates, and the agent-facing "skills" documentation. These resources provide practical demonstrations, interactive coding environments, and detailed explanations to help users understand and utilize the PixiJS codebase.

## Examples Gallery

The PixiJS examples gallery showcases various features and use cases of the library. These examples are typically self-contained code snippets that demonstrate how to achieve specific visual effects or interactions. They serve as a valuable reference for developers looking for practical implementations of PixiJS functionalities.

## Vite-based Playground

The PixiJS playground is a Vite-based application designed for interactive experimentation and rapid prototyping. It provides a live-reloading development environment where users can write and test PixiJS code directly in their browser. This setup allows for quick iteration and exploration of the API without the need for complex project configuration.

The playground leverages Vite for its fast development server and hot module replacement (HMR) capabilities. This ensures that changes to the code are reflected almost instantly in the browser, enhancing the development workflow.

## StackBlitz Templates

StackBlitz templates offer pre-configured PixiJS projects that can be launched directly in a web-based IDE. These templates are particularly useful for quickly starting new projects, sharing code, or demonstrating specific features without requiring any local setup. They integrate with the PixiJS library and provide a ready-to-use environment for coding and testing.

## Skills Documentation

The "skills" documentation is an agent-facing set of detailed guides designed to provide in-depth information about specific PixiJS functionalities. These documents are structured to cover core concepts, API usage, common patterns, and potential pitfalls for various aspects of the library. They are intended to be comprehensive resources for developers seeking a deeper understanding of the PixiJS codebase.

The skills documentation is organized into a hierarchical structure, with a main `SKILL.md` file acting as a router to more specialized skills. For instance, the `pixijs` skill [skills/pixijs/SKILL.md:1-5]() serves as the entry point, directing users to other skills like `pixijs-application` [skills/pixijs/SKILL.md:21-23]() for application setup or `pixijs-core-concepts` [skills/pixijs/SKILL.md:24-26]() for understanding the rendering pipeline.

Each skill document, such as `skills/pixijs-core-concepts/SKILL.md` [skills/pixijs-core-concepts/SKILL.md:1-132](), provides:
*   A `name` and `description` for quick identification.
*   `Triggers` which are keywords that should match the skill.
*   A "Quick Start" section with basic code examples.
*   "Related skills" for further exploration.
*   "Topics" that link to more detailed reference markdown files (e.g., `references/renderers.md` [skills/pixijs-core-concepts/SKILL.md:31-32]()).
*   A "Decision guide" to help users choose the right skill for their task.
*   "Quick concepts" summarizing key ideas.
*   "Common Mistakes" to highlight frequent errors and their solutions.
*   An "API Reference" section linking to the official PixiJS documentation.

### Renderer Selection and Initialization

A key aspect covered in the skills documentation, particularly `pixijs-core-concepts`, is how PixiJS selects and initializes its renderer. The `autoDetectRenderer` function [src/rendering/renderers/autoDetectRenderer.ts:88-176]() is responsible for automatically determining the most appropriate renderer (WebGL, WebGPU, or Canvas) for the current environment. This function is used internally by `Application.init()` [src/app/__docs__/app.md:26-28]().

Users can specify their renderer preference using the `preference` option in `ApplicationOptions` [src/app/__docs__/app.md:104-104](). This can be a single `RendererPreference` string (e.g., `'webgpu'`) to try that renderer first, or an array of `RendererPreference` strings (e.g., `['webgpu', 'webgl']`) to restrict and order the renderer choices [src/rendering/renderers/autoDetectRenderer.ts:92-116]().

```typescript
// Example from skills/pixijs-core-concepts/references/renderers.md
const app = new Application();

await app.init({
  preference: ["webgpu", "webgl"],
  width: 800,
  height: 600,
  background: 0x222233,
  antialias: true,
});

document.body.appendChild(app.canvas);
```
[skills/pixijs-core-concepts/references/renderers.md:9-21]()

Renderer-specific options can be provided via `webgpu`, `webgl`, or `canvasOptions` properties within the `AutoDetectOptions` [src/rendering/renderers/autoDetectRenderer.ts:34-39]().

```typescript
// Example from skills/pixijs-core-concepts/references/renderers.md
await app.init({
  width: 800,
  height: 600,
  webgpu: { antialias: true, powerPreference: "high-performance" },
  webgl: { antialias: true, premultipliedAlpha: false },
  canvasOptions: { backgroundAlpha: 0 },
});
```
[skills/pixijs-core-concepts/references/renderers.md:48-54]()

### Renderer Architecture: Systems and Pipes

The skills documentation explains that each renderer (`WebGLRenderer`, `WebGPURenderer`, `CanvasRenderer`) is composed of `System`s and `RenderPipe`s [skills/pixijs-core-concepts/references/renderers.md:60-61]().
*   **Systems** are lifecycle services that manage GPU state (e.g., textures, buffers, state, events, filters, masks).
*   **RenderPipes** are per-renderable instruction builders that handle rendering for specific display object types (e.g., sprite, graphics, mesh, particle, text, tiling-sprite).

This modular architecture is heavily reliant on the PixiJS extension system.

#### Extension System and Lazy Loading

The PixiJS extension system, managed by the global `extensions` object [src/extensions/Extensions.ts:1-540](), allows for modularity and lazy loading of backend-specific code. Extensions are registered with metadata, including an `ExtensionType` [src/extensions/Extensions.ts:6-95]() and an optional `name` and `priority` [src/extensions/Extensions.ts:103-110]().

For renderers, `ExtensionType.WebGLLoader`, `ExtensionType.WebGPULoader`, and `ExtensionType.CanvasLoader` are used to dynamically import backend-specific systems and pipes [src/extensions/Extensions.ts:27-59](). These loaders are async hooks that the renderer awaits during initialization, ensuring that only the necessary code for the chosen backend is loaded, thus optimizing bundle size [skills/pixijs-core-concepts/references/renderers.md:68-72]().

```typescript
// Example from src/extensions/__docs__/extensions.md
extensions.add(
    {
        extension: { type: ExtensionType.WebGLLoader, name: 'my-plugin' },
        load: () => import('./gl/register'), // registers WebGL systems and pipes on import
    },
    {
        extension: { type: ExtensionType.WebGPULoader, name: 'my-plugin' },
        load: () => import('./gpu/register'),
    },
);
```
[src/extensions/__docs__/extensions.md:152-161]()

This mechanism ensures that `WebGLRenderer` and `WebGPURenderer` systems and pipes are loaded only when `autoDetectRenderer` [src/rendering/renderers/autoDetectRenderer.ts:88-176]() determines they are needed. For example, `src/rendering/init.ts` [src/rendering/init.ts:1-21]() adds core rendering extensions like `AlphaMask`, `ColorMask`, `StencilMask`, and various `TextureSource` types.

### Diagram: Renderer Selection and Extension Loading

```mermaid
graph TD
    A[Application.init(options)] --> B{autoDetectRenderer(options)};
    B --> C{Determine Preferred Renderer Order};
    C --> D{Iterate Preferred Renderers};

    subgraph Renderer Selection Loop
        D --> E{Check RendererType (e.g., "webgpu")};
        E -- "isWebGPUSupported()" --> F{Import WebGPURenderer};
        F --> G[Set RendererClass = WebGPURenderer];
        G --> H[Set finalOptions = options + options.webgpu];
        H --> I[Break Loop];

        E -- "isWebGLSupported()" --> J{Import WebGLRenderer};
        J --> K[Set RendererClass = WebGLRenderer];
        K --> L[Set finalOptions = options + options.webgl];
        L --> I;

        E -- "rendererType === 'canvas'" --> M{Import CanvasRenderer};
        M --> N[Set RendererClass = CanvasRenderer];
        N --> O[Set finalOptions = options + options.canvasOptions];
        O --> I;
    end

    I --> P{Delete renderer-specific options from finalOptions};
    P --> Q{If !RendererClass, Throw Error};
    Q --> R[Instantiate renderer = new RendererClass()];
    R --> S[renderer.init(finalOptions)];

    subgraph Renderer Initialization (renderer.init)
        S --> T[Load Environment Extensions];
        T --> U{Load Renderer-Specific Extensions (e.g., WebGLLoader)};
        U -- "extensions.add({ type: ExtensionType.WebGLLoader, load: () => import(...) })" --> V[Dynamically Import Module];
        V --> W[Register Systems and Pipes via extensions.add()];
        W --> X[Create Renderer Systems and Pipes];
    end

    X --> Y[Return Initialized Renderer];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#ccf,stroke:#333,stroke-width:2px
    style P fill:#bbf,stroke:#333,stroke-width:2px
    style Q fill:#bbf,stroke:#333,stroke-width:2px
    style R fill:#bbf,stroke:#333,stroke-width:2px
    style S fill:#bbf,stroke:#333,stroke-width:2px
    style T fill:#ddf,stroke:#333,stroke-width:2px
    style U fill:#ddf,stroke:#333,stroke-width:2px
    style V fill:#ddf,stroke:#333,stroke-width:2px
    style W fill:#ddf,stroke:#333,stroke-width:2px
    style X fill:#ddf,stroke:#333,stroke-width:2px
    style Y fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Renderer Selection and Extension Loading Flow**
Sources: [src/rendering/renderers/autoDetectRenderer.ts:88-176](), [src/app/__docs__/app.md:26-28](), [src/extensions/Extensions.ts:27-59](), [src/extensions/__docs__/extensions.md:152-161]()

### Diagram: Extension System Overview

```mermaid
graph TD
    A[Extension Registry (extensions)] --> B{extensions.add(extension)};
    B --> C[Normalize Extension Format];
    C --> D{Store by ExtensionType};

    subgraph Extension Types
        D --> E[ExtensionType.Application];
        D --> F[ExtensionType.WebGLSystem];
        D --> G[ExtensionType.WebGPULoader];
        D --> H[ExtensionType.LoadParser];
        D --> I[ExtensionType.TextureSource];
        D --> J[...other ExtensionTypes];
    end

    K[Application] -- "Uses Application extensions" --> E;
    L[AbstractRenderer] -- "Uses WebGLSystem/WebGPUSystem/CanvasSystem" --> F;
    L -- "Awaits WebGLLoader/WebGPULoader/CanvasLoader" --> G;
    M[Assets] -- "Uses LoadParser/ResolveParser/CacheParser/DetectionParser" --> H;
    N[TextureSource.from()] -- "Uses TextureSource extensions" --> I;

    subgraph Extension Structure
        O[Extension Object] --> P[extension: ExtensionMetadata];
        P --> Q[type: ExtensionType | ExtensionType[]];
        P --> R[name?: string];
        P --> S[priority?: number];
        O --> T[ref: any (Class or Object)];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#ddf,stroke:#333,stroke-width:2px
    style L fill:#ddf,stroke:#333,stroke-width:2px
    style M fill:#ddf,stroke:#333,stroke-width:2px
    style N fill:#ddf,stroke:#333,stroke-width:2px
    style O fill:#eee,stroke:#333,stroke-width:2px
    style P fill:#eee,stroke:#333,stroke-width:2px
    style Q fill:#eee,stroke:#333,stroke-width:2px
    style R fill:#eee,stroke:#333,stroke-width:2px
    style S fill:#eee,stroke:#333,stroke-width:2px
    style T fill:#eee,stroke:#333,stroke-width:2px
```
**Diagram: PixiJS Extension System Overview**
Sources: [src/extensions/Extensions.ts:1-540](), [src/__docs__/concepts/architecture.md:26-70]()

Sources:
*   [src/rendering/renderers/autoDetectRenderer.ts:1-177]()
*   [src/rendering/init.ts:1-21]()
*   [src/extensions/Extensions.ts:1-540]()
*   [skills/pixijs/references/index.md:1-136]()
*   [skills/pixijs-core-concepts/references/renderers.md:1-287]()
*   [skills/pixijs-core-concepts/SKILL.md:1-132]()
*   [src/app/__docs__/app.md:1-265]()
*   [src/index.docs.ts:1-57]()
*   [skills/pixijs/SKILL.md:1-66]()
*   [src/__docs__/concepts/architecture.md:1-95]()
*   [src/extensions/__docs__/extensions.md:1-242]()
*   [src/rendering/renderers/shared/texture/utils/textureFrom.ts:1-137]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/pixijs-custom-rendering/SKILL.md
- skills/pixijs-custom-rendering/references/advanced-gpu.md
- skills/pixijs-performance/SKILL.md
- src/rendering/__docs__/rendering.md
- src/rendering/__docs__/textures.md
- src/rendering/index.ts
- src/rendering/renderers/gl/GlBackBufferSystem.ts
- src/rendering/renderers/gl/WebGLRenderer.ts
- src/rendering/renderers/gl/context/GlContextSystem.ts
- src/rendering/renderers/gl/texture/__tests__/GlIntegerTexture.test.ts
- src/rendering/renderers/gl/texture/uploaders/glUploadBufferImageResource.ts
- src/rendering/renderers/gl/texture/utils/mapFormatToGlFormat.ts
- src/rendering/renderers/gpu/WebGPURenderer.ts
- src/rendering/renderers/gpu/shader/utils/__tests__/generateGpuLayoutGroups.test.ts
- src/rendering/renderers/gpu/texture/__tests__/GpuIntegerTexture.test.ts
- src/rendering/renderers/gpu/texture/uploaders/gpuUploadBufferImageResource.ts
- src/rendering/renderers/shared/system/AbstractRenderer.ts
- src/rendering/renderers/shared/system/SharedSystems.ts
- src/rendering/renderers/shared/texture/__tests__/BufferImageSource.test.ts
- src/rendering/renderers/shared/texture/sources/BufferImageSource.ts
- src/rendering/renderers/shared/texture/utils/__tests__/getTexelRangeRects.test.ts
- src/rendering/renderers/shared/texture/utils/getTexelRangeRects.ts
- tests/visual/scenes/compressed-textures/restore-context.scene.ts

</details>



This document provides a high-level overview of PixiJS's architecture, focusing on the renderer systems and core abstractions that form the foundation of the library. It covers the system-based architecture pattern, multi-platform rendering support, and key architectural decisions that enable PixiJS's performance and flexibility.

For information about the rendering pipeline flow and batching details, see [Rendering Pipeline](#3.1). For scene graph concepts and display object hierarchy, see [Scene Graph System](#4).

## Core Architecture Principles

PixiJS is built around several key architectural principles:

**System-Based Architecture**: The renderer is composed of modular systems that each handle specific responsibilities like context management, texture uploading, shader compilation, and state management [src/rendering/renderers/shared/system/AbstractRenderer.ts:134-158]().

**Multi-Platform Rendering**: A single API supports both WebGL and WebGPU backends through shared abstractions and platform-specific implementations [src/rendering/renderers/gl/WebGLRenderer.ts:30-48](), [src/rendering/renderers/gpu/WebGPURenderer.ts:29-46]().

**Extensible Design**: The system architecture allows for easy extension and customization through the extension system [src/rendering/renderers/shared/system/AbstractRenderer.ts:34-42]().

**Performance Focus**: Systems are designed to minimize state changes, batch operations efficiently, and leverage GPU capabilities.

### High-Level Architecture Layers

The following diagram bridges the natural language concepts of the engine to the specific code entities that implement them.

Title: Architecture Layers and Code Entities
```mermaid
graph TD
    subgraph "Application Layer"
        APP["Application"]
        ASSETS["Assets"]
    end
    
    subgraph "Scene Graph Layer"
        CONTAINER["Container<br/>(scene/container/Container)"]
        DISPLAYOBJECTS["Display Objects<br/>(Sprite, Text, Graphics)"]
    end
    
    subgraph "Rendering Abstraction"
        ABSTRACTRENDERER["AbstractRenderer<br/>(shared/system/AbstractRenderer)"]
        SYSTEMS["System<br/>(shared/system/System)"]
        PIPES["RenderPipe<br/>(shared/instructions/RenderPipe)"]
    end
    
    subgraph "Platform Implementation"
        WEBGLRENDERER["WebGLRenderer<br/>(gl/WebGLRenderer)"]
        WEBGPURENDERER["WebGPURenderer<br/>(gpu/WebGPURenderer)"]
        GLSYSTEMS["GlContextSystem<br/>(gl/context/GlContextSystem)"]
        GPUSYSTEMS["GpuDeviceSystem<br/>(gpu/GpuDeviceSystem)"]
    end
    
    subgraph "Resource Management"
        TEXTURES["TextureSystem<br/>(shared/texture/Texture)"]
        BUFFERS["BufferSystem<br/>(shared/buffer/Buffer)"]
        RENDERTARGETS["RenderTargetSystem<br/>(shared/renderTarget/RenderTargetSystem)"]
    end

    APP --> CONTAINER
    ASSETS --> TEXTURES
    CONTAINER --> DISPLAYOBJECTS
    DISPLAYOBJECTS --> ABSTRACTRENDERER
    
    ABSTRACTRENDERER --> SYSTEMS
    ABSTRACTRENDERER --> PIPES
    ABSTRACTRENDERER --> WEBGLRENDERER
    ABSTRACTRENDERER --> WEBGPURENDERER
    
    WEBGLRENDERER --> GLSYSTEMS
    WEBGPURENDERER --> GPUSYSTEMS
    
    SYSTEMS --> TEXTURES
    SYSTEMS --> BUFFERS
    SYSTEMS --> RENDERTARGETS
```

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:1-130](), [src/rendering/renderers/gl/WebGLRenderer.ts:89-91](), [src/rendering/renderers/gpu/WebGPURenderer.ts:90-92](), [src/rendering/index.ts:46-49]()

## Renderer System Architecture

The `AbstractRenderer` serves as the foundation for all PixiJS renderers, implementing a system-based architecture where functionality is distributed across specialized systems [src/rendering/renderers/shared/system/AbstractRenderer.ts:127-130]().

### System Configuration and Initialization

Title: Renderer Initialization and System Runners
```mermaid
graph TD
    RENDERERCONFIG["RendererConfig<br/>(AbstractRenderer.ts)"]
    ABSTRACTRENDERER["AbstractRenderer"]
    SYSTEMRUNNER["SystemRunner<br/>(shared/system/SystemRunner)"]
    SYSTEMS["systems[]"]
    RENDERPIPES["renderPipes[]"]
    
    RENDERERCONFIG --> ABSTRACTRENDERER
    ABSTRACTRENDERER --> SYSTEMS
    ABSTRACTRENDERER --> RENDERPIPES
    ABSTRACTRENDERER --> SYSTEMRUNNER
    
    subgraph "DefaultRunners"
        INIT["init"]
        RENDER["render"] 
        DESTROY["destroy"]
        CONTEXTCHANGE["contextChange"]
        PRERENDER["prerender"]
        POSTRENDER["postrender"]
    end
    
    SYSTEMRUNNER --> INIT
    SYSTEMRUNNER --> RENDER
    SYSTEMRUNNER --> DESTROY
    SYSTEMRUNNER --> CONTEXTCHANGE
    SYSTEMRUNNER --> PRERENDER
    SYSTEMRUNNER --> POSTRENDER
```

The renderer configuration defines which systems and render pipes are included [src/rendering/renderers/shared/system/AbstractRenderer.ts:34-42](). The `SystemRunner` coordinates lifecycle events across these modules [src/rendering/renderers/shared/system/AbstractRenderer.ts:106-118]().

| Component | Purpose | Configuration Location |
|-----------|---------|------------------------|
| `systems` | Core functionality modules | [src/rendering/renderers/gl/WebGLRenderer.ts:30-46]() |
| `renderPipes` | Rendering process handlers | [src/rendering/renderers/gl/WebGLRenderer.ts:47]() |
| `renderPipeAdaptors` | Platform-specific adaptors | [src/rendering/renderers/gl/WebGLRenderer.ts:48]() |
| `runners` | Event system for coordinating systems | [src/rendering/renderers/shared/system/AbstractRenderer.ts:106-118]() |

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:34-42](), [src/rendering/renderers/shared/system/AbstractRenderer.ts:106-118]()

### Core System Types

PixiJS systems fall into several categories:

**Shared Systems** (used by all renderers) [src/rendering/renderers/shared/system/SharedSystems.ts:29-42]():
- `ViewSystem` - Canvas and screen management [src/rendering/renderers/shared/system/SharedSystems.ts:33]()
- `BackgroundSystem` - Background color and clearing [src/rendering/renderers/shared/system/SharedSystems.ts:30]()
- `TextureGCSystem` - Texture garbage collection [src/rendering/renderers/shared/system/SharedSystems.ts:36]()
- `GenerateTextureSystem` - Render-to-texture capability [src/rendering/renderers/shared/system/SharedSystems.ts:37]()

**WebGL-Specific Systems** [src/rendering/renderers/gl/WebGLRenderer.ts:30-46]():
- `GlContextSystem` - WebGL context management [src/rendering/renderers/gl/WebGLRenderer.ts:9]()
- `GlBufferSystem` - Buffer object management [src/rendering/renderers/gl/WebGLRenderer.ts:8]()
- `GlShaderSystem` - Shader compilation and binding [src/rendering/renderers/gl/WebGLRenderer.ts:18]()
- `GlRenderTargetSystem` - WebGL-specific render target management [src/rendering/renderers/gl/WebGLRenderer.ts:17]()

**WebGPU-Specific Systems** [src/rendering/renderers/gpu/WebGPURenderer.ts:29-44]():
- `GpuDeviceSystem` - WebGPU device and adapter management [src/rendering/renderers/gpu/WebGPURenderer.ts:11]()
- `GpuBufferSystem` - WebGPU buffer management [src/rendering/renderers/gpu/WebGPURenderer.ts:9]()
- `PipelineSystem` - WebGPU pipeline and state management [src/rendering/renderers/gpu/WebGPURenderer.ts:17]()
- `GpuTextureSystem` - WebGPU texture operations [src/rendering/renderers/gpu/WebGPURenderer.ts:21]()

Sources: [src/rendering/renderers/gl/WebGLRenderer.ts:30-46](), [src/rendering/renderers/gpu/WebGPURenderer.ts:29-44](), [src/rendering/renderers/shared/system/SharedSystems.ts:29-42]()

## Multi-Platform Architecture

### Platform Implementation and Adaptors

PixiJS uses an adaptor pattern to bridge shared systems with platform-specific code. For example, the `RenderTargetSystem` uses either `GlRenderTargetAdaptor` or `GpuRenderTargetAdaptor` depending on the renderer type.

Title: Render Target Adaptor Pattern
```mermaid
graph TB
    subgraph "Shared Abstraction"
        RTSYSTEM["RenderTargetSystem<br/>(shared/renderTarget/RenderTargetSystem)"]
        RTADAPTOR["RenderTargetAdaptor<br/>(Interface)"]
    end
    
    subgraph "WebGL Implementation"
        GLADAPTOR["GlRenderTargetAdaptor<br/>(gl/renderTarget/GlRenderTargetAdaptor)"]
        GLRT["GlRenderTarget"]
    end
    
    subgraph "WebGPU Implementation"  
        GPUADAPTOR["GpuRenderTargetAdaptor<br/>(gpu/renderTarget/GpuRenderTargetAdaptor)"]
        GPURT["GpuRenderTarget"]
    end
    
    RTSYSTEM --> RTADAPTOR
    RTADAPTOR <|-- GLADAPTOR
    RTADAPTOR <|-- GPUADAPTOR
    GLADAPTOR --> GLRT
    GPUADAPTOR --> GPURT
```

Sources: [src/rendering/index.ts:50-51](), [src/rendering/index.ts:72-73]()

### Context and Device Management

The context systems handle platform-specific graphics API initialization:

**WebGL Context System (`GlContextSystem`)**:
- Manages `WebGL2RenderingContext` and extensions [src/rendering/renderers/gl/context/GlContextSystem.ts:122-157]().
- Handles context loss and restoration [src/rendering/renderers/gl/context/GlContextSystem.ts:187-188]().
- Supports multi-view rendering to multiple canvases [src/rendering/renderers/gl/context/GlContextSystem.ts:65-70]().

**WebGPU Device System (`GpuDeviceSystem`)**:
- Manages the `GPUDevice`, `GPUAdapter`, and `GPUQueue` [src/rendering/renderers/gpu/WebGPURenderer.ts:11]().
- Handles limit detection and feature requirements [src/rendering/renderers/gpu/WebGPURenderer.ts:13]().

Sources: [src/rendering/renderers/gl/context/GlContextSystem.ts:77-160](), [src/rendering/renderers/gpu/WebGPURenderer.ts:123-137]()

## Resource Management Architecture

### View and Canvas Management

The `ViewSystem` manages the main canvas attached to the DOM.

Key responsibilities include:
- **Canvas Initialization**: Creates or wraps an `ICanvas` (HTML or Offscreen) [src/rendering/renderers/shared/system/AbstractRenderer.ts:13]().
- **Sizing**: Manages the `screen` rectangle and `autoDensity` for high-DPI displays.
- **Root Render Target**: Creates the primary `RenderTarget` that wraps the canvas texture.

Sources: [src/rendering/renderers/shared/system/SharedSystems.ts:33]()

### Back Buffer System

The `GlBackBufferSystem` (WebGL only) allows rendering the scene to a texture before presenting it to the screen. This is required for complex blend modes that need to sample existing screen pixels [src/rendering/renderers/gl/GlBackBufferSystem.ts:43-57]().

Sources: [src/rendering/renderers/gl/GlBackBufferSystem.ts:58-86](), [src/rendering/renderers/gl/WebGLRenderer.ts:129]()

## Extension and Customization Points

The PixiJS architecture provides several extension points. For details, see [Extensions and Environments](#3.2).

**System Extensions**: New systems can be registered via `ExtensionType.WebGLSystem` or `ExtensionType.WebGPUSystem` [src/rendering/renderers/gl/WebGLRenderer.ts:55](), [src/rendering/renderers/gpu/WebGPURenderer.ts:53]().

**Render Pipe Extensions**: Custom rendering logic for specific display objects is added via `ExtensionType.WebGLPipes` or `ExtensionType.WebGPUPipes` [src/rendering/renderers/gl/WebGLRenderer.ts:56](), [src/rendering/renderers/gpu/WebGPURenderer.ts:54]().

**Platform Adaptors**: Specific features like Graphics or Mesh rendering use adaptors to bridge pipes to the underlying API [src/rendering/renderers/gl/WebGLRenderer.ts:48](), [src/rendering/renderers/gpu/WebGPURenderer.ts:46]().

Sources: [src/rendering/renderers/gl/WebGLRenderer.ts:1-60](), [src/rendering/renderers/gpu/WebGPURenderer.ts:1-58]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/filters/Filter.ts
- src/filters/FilterPipe.ts
- src/filters/FilterSystem.ts
- src/rendering/batcher/__tests__/BatcherPipe.test.ts
- src/rendering/batcher/shared/BatcherPipe.ts
- src/rendering/mask/alpha/AlphaMaskPipe.ts
- src/rendering/mask/alpha/__tests__/AlphaMaskPipe.test.ts
- src/rendering/mask/color/ColorMaskPipe.ts
- src/rendering/renderers/shared/instructions/Instruction.ts
- src/rendering/renderers/shared/instructions/InstructionSet.ts
- src/rendering/renderers/shared/instructions/RenderPipe.ts
- src/rendering/renderers/shared/view/View.ts
- src/scene/container/RenderContainer.ts
- src/scene/container/RenderGroup.ts
- src/scene/container/RenderGroupPipe.ts
- src/scene/container/RenderGroupSystem.ts
- src/scene/container/__tests__/RenderGroup.test.ts
- src/scene/container/utils/updateRenderGroupTransforms.ts
- src/scene/text/shared/AbstractTextSystem.ts
- src/utils/logging/logScene.ts

</details>



The PixiJS rendering pipeline transforms scene objects into efficient GPU commands through a multi-stage process involving **Render Groups**, **Render Pipes**, **Batching Systems**, and **Instruction Processing**. This system ensures optimal performance by grouping similar objects together and minimizing GPU state changes through a decoupled architecture.

## Pipeline Overview

The rendering pipeline consists of several key stages that process display objects from the scene graph into optimized GPU rendering commands.

### High-Level Flow

```mermaid
flowchart TD
    subgraph "Scene Layer"
        SO["Container / ViewContainer"]
        RG["RenderGroup<br/>InstructionSet"]
    end

    subgraph "Processing Layer"
        RGS["RenderGroupSystem<br/>_updateRenderGroups()"]
        RP["RenderPipes<br/>SpritePipe, GraphicsPipe, MeshPipe"]
        BP["BatcherPipe<br/>Batching Coordinator"]
    end

    subgraph "Instruction Layer"
        IS["InstructionSet<br/>renderPipes: RenderPipes"]
        BATCH["Batch Objects<br/>GPU Draw Calls"]
    end

    subgraph "Execution Layer"
        EI["executeInstructions()<br/>loop instructions"]
        AD["Adaptors<br/>GlBatchAdaptor, GpuBatchAdaptor"]
        SYS["Systems<br/>Shader, Geometry, State"]
    end

    SO --> RG
    RG --> RGS
    RGS --> RP
    RP --> BP
    BP --> BATCH
    BATCH --> IS
    IS --> EI
    EI --> AD
    AD --> SYS
```

**Pipeline Flow Overview**
Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:282-342](), [src/scene/container/RenderGroupSystem.ts:45-94](), [src/scene/container/utils/executeInstructions.ts:1-21]()

## Render Groups and Instruction Sets

A `RenderGroup` is responsible for generating and maintaining a set of instructions for a subtree of the scene graph. It watches for changes and determines whether to rebuild the entire `InstructionSet` or simply update existing data.

### Key Classes
- **`RenderGroup`**: Holds the `InstructionSet` and manages the local/world transforms for its root and children. [src/scene/container/RenderGroup.ts:52-80]()
- **`InstructionSet`**: A list of `Instruction` objects (like `Batch`, `FilterInstruction`, or `RenderGroup`) that the renderer executes in sequence. [src/rendering/renderers/shared/instructions/InstructionSet.ts:15-25]()
- **`RenderGroupSystem`**: The high-level system that orchestrates the update of transforms and the execution of instructions. [src/scene/container/RenderGroupSystem.ts:26-43]()

Sources: [src/scene/container/RenderGroup.ts:52-132](), [src/scene/container/RenderGroupSystem.ts:45-94]()

## Render Pipes System

Render pipes are specialized processors that handle different types of scene objects. Each pipe implements the `RenderPipe` interface and manages the lifecycle of specific renderable types.

### Pipe Architecture

| Method | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `addRenderable()` | Adds a renderable to the instruction set. | Called when `structureDidChange` is true. [src/rendering/renderers/shared/instructions/RenderPipe.ts:78-78]() |
| `updateRenderable()` | Updates existing GPU data (e.g., positions). | Called when the scene is static but transforms changed. [src/rendering/renderers/shared/instructions/RenderPipe.ts:85-85]() |
| `validateRenderable()` | Checks if a rebuild is required. | Returns boolean to trigger instruction rebuild. [src/rendering/renderers/shared/instructions/RenderPipe.ts:99-99]() |

### Core Pipes
- **`SpritePipe`**: Handles standard sprites and integrates with the batcher.
- **`GraphicsPipe`**: Processes vector data from `GraphicsContext`.
- **`BlendModePipe`**: Manages blend mode state changes and handles "Advanced" blend modes by wrapping renderables in filters. [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:50-76]()
- **`FilterPipe`**: Manages the application of `FilterEffect` via `pushFilter` and `popFilter` instructions. [src/filters/FilterSystem.ts:155-188]()
- **`AlphaMaskPipe`**: Manages alpha masks, which are implemented using `FilterEffect` and `MaskFilter`. It handles pooling of `AlphaMaskEffect` instances and ensures proper cleanup of mask bindings. [src/rendering/mask/alpha/AlphaMaskPipe.ts:112-128](), [src/rendering/mask/alpha/AlphaMaskPipe.ts:202-206]()
- **`ColorMaskPipe`**: Manages color masks. [src/rendering/mask/color/ColorMaskPipe.ts:1-10]()
- **`RenderGroupPipe`**: Handles the rendering of `RenderGroup` instructions, including caching as texture. [src/scene/container/RenderGroupPipe.ts:16-25]()
- **`CustomRenderPipe`**: Executes custom render functions defined in `RenderContainer`. [src/scene/RenderContainer.ts:127-130]()

Sources: [src/rendering/renderers/shared/instructions/RenderPipe.ts:65-100](), [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:92-146](), [src/rendering/mask/alpha/AlphaMaskPipe.ts:112-128](), [src/rendering/mask/alpha/AlphaMaskPipe.ts:202-206](), [src/rendering/mask/color/ColorMaskPipe.ts:1-10](), [src/scene/container/RenderGroupPipe.ts:16-25](), [src/scene/RenderContainer.ts:127-130]()

## Batching System

The batching system groups similar objects (sharing textures, blend modes, and topology) into single draw calls.

### Batcher Logic
1. **`BatcherPipe`**: Acts as the coordinator. It routes renderables to the appropriate `Batcher`. [src/rendering/batcher/shared/BatcherPipe.ts:29-60]()
2. **`Batcher`**: Manages the geometry buffers (vertex and index). It breaks batches when a state change (like a new texture or blend mode) occurs. [src/rendering/batcher/shared/Batcher.ts:293-350]()
3. **`Batch`**: The resulting instruction containing the `start` index, `size`, and `textures` required for the draw call. [src/rendering/batcher/shared/Batcher.ts:76-103]()

```mermaid
flowchart LR
    subgraph "Batcher Processing"
        ADD["Batcher.add()"]
        PACK["packAttributes()"]
        BREAK["Batcher.break()"]
    end

    subgraph "GPU Resource"
        GEOM["Geometry<br/>Buffer Management"]
        TEX["Texture Bindings"]
    end

    ADD --> PACK
    PACK --> BREAK
    BREAK --> GEOM
    BREAK --> TEX
```

Sources: [src/rendering/batcher/shared/BatcherPipe.ts:69-132](), [src/rendering/batcher/shared/Batcher.ts:425-654]()

## Execution and Adaptors

The final stage of the pipeline is execution. The `AbstractRenderer` triggers the `RenderGroupSystem`, which calls `executeInstructions`.

### Platform Adaptors
PixiJS uses adaptors to translate high-level batch instructions into API-specific calls:
- **`GlBatchAdaptor`**: Binds shaders and geometry via `renderer.shader.bind` and `renderer.geometry.draw`. [src/rendering/batcher/gl/GlBatchAdaptor.ts:44-79]()
- **`GpuBatchAdaptor`**: Uses WebGPU `GPURenderPassEncoder` to set pipelines and bind groups.

### WebGL Execution Detail
```mermaid
flowchart TD
    E["executeInstructions()"]
    B["GlBatchAdaptor.execute()"]
    S["GlShaderSystem.bind()"]
    G["GlGeometrySystem.draw()"]

    E --> B
    B --> S
    B --> G
```

Sources: [src/rendering/batcher/gl/GlBatchAdaptor.ts:15-80](), [src/scene/container/utils/executeInstructions.ts:1-21]()

## Advanced Features

### Cache As Texture
`RenderGroup` supports caching its entire subtree into a texture. When `isCachedAsTexture` is enabled, the `RenderGroupSystem` redirects rendering into an offscreen `RenderTarget` from the `TexturePool`. [src/scene/container/RenderGroup.ts:155-160](), [src/scene/container/RenderGroupSystem.ts:121-163]()

### Filter Pipeline
The `FilterSystem` manages a stack of `FilterData`. It handles "flip-flopping" between textures for multi-pass filters and calculates the necessary `globalFrame` and `uInputSize` uniforms for the GPU. [src/filters/FilterSystem.ts:168-183]()

### Render Target Management
The `RenderTargetSystem` (via `GlRenderTargetAdaptor` or `GpuRenderTargetAdaptor`) handles the binding of framebuffers and the configuration of viewports and clear colors. [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:176-185]()

Sources: [src/scene/container/RenderGroupSystem.ts:101-169](), [src/filters/FilterSystem.ts:155-250](), [src/rendering/renderers/gl/renderTarget/GlRenderTargetAdaptor.ts:84-115]()

---

# Page: Extensions and Environments

# Extensions and Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/pixijs-core-concepts/SKILL.md
- skills/pixijs-core-concepts/references/renderers.md
- skills/pixijs-create/SKILL.md
- skills/pixijs/SKILL.md
- skills/pixijs/references/index.md
- src/__docs__/concepts/architecture.md
- src/assets/loader/parsers/textures/loadVideoTextures.ts
- src/environment-browser/BrowserAdapter.ts
- src/environment-webworker/WebWorkerAdapter.ts
- src/environment/ImageLike.ts
- src/environment/adapter.ts
- src/environment/autoDetectEnvironment.ts
- src/environment/canvas/ICanvasRenderingContext2D.ts
- src/environment/index.ts
- src/extensions/Extensions.ts
- src/extensions/__docs__/extensions.md
- src/index.docs.ts
- src/rendering/renderers/__tests__/RendererLoader.test.ts
- src/rendering/renderers/canvas/CanvasRenderer.ts
- src/rendering/renderers/gl/shader/GenerateShaderSyncCode.ts
- src/rendering/renderers/gl/shader/utils/createUboElementsSTD40.ts
- src/rendering/renderers/gl/shader/utils/generateArraySyncSTD40.ts
- src/rendering/renderers/gl/texture/utils/mapFormatToGlInternalFormat.ts
- src/rendering/renderers/gpu/shader/utils/__tests__/createUboSyncFunctionWGSL.test.ts
- src/rendering/renderers/gpu/shader/utils/generateArraySyncWGSL.ts
- src/rendering/renderers/shared/extract/ExtractSystem.ts
- src/rendering/renderers/shared/shader/UboSystem.ts
- src/rendering/renderers/shared/shader/types.ts
- src/rendering/renderers/shared/shader/utils/uboSyncFunctions.ts
- src/scene/text-html/HTMLTextRenderData.ts
- src/scene/text-html/utils/getSVGUrl.ts
- src/scene/text-html/utils/measureHtmlText.ts
- src/unsafe-eval/shader/generateShaderSyncPolyfill.ts
- src/unsafe-eval/ubo/__tests__/generateUboSyncPolyfill.test.ts
- src/unsafe-eval/ubo/generateUboSyncPolyfill.ts

</details>



This page documents the core mechanisms in PixiJS v8 that manage extensions, environment abstraction, and polyfills for unsafe-eval constrained contexts. It covers the extension registry and format, the modular init system using asynchronous loaders, the environment adapter system with support for multiple runtime contexts (browser, web worker), and the unsafe-eval polyfills for shader uniform buffer handling.

---

## 1. Extension Registry and Types

PixiJS v8 employs a formal **extension system** to register modular plugins, loaders, rendering systems, and environment adaptors. Extensions are categorized by *ExtensionType*, an enumeration defining all supported extension categories.

### ExtensionType Enum

The `ExtensionType` enum declares distinct types representing various plugin classes:

- **Application**: Registered as Application plugins.
- **WebGLPipes, WebGLSystem, WebGLLoader**: Extensions related to WebGL renderer pipes, systems, and lazy-loaded modules.
- **WebGPUPipes, WebGPUSystem, WebGPULoader**: Equivalent types for the WebGPU renderer.
- **CanvasSystem, CanvasPipes, CanvasLoader**: Canvas backend related extensions.
- **Asset and Asset parsers**: Include `Asset`, `LoadParser`, `ResolveParser`, `CacheParser`, `DetectionParser` for asset pipeline registrations.
- **MaskEffect, BlendMode, TextureSource, TextureUploaderWebGL, TextureUploaderWebGPU**: Specialized extension types for rendering effects and texture support.
- **Environment**: Marks environment adapter extensions.
- **ShapeBuilder, Batcher**: Extensions for custom shape triangulation or batching.

The enum allows multiple `type` values (array) for an extension that serves more than one role.

```ts
enum ExtensionType
{
    Application = 'application',
    WebGLPipes = 'webgl-pipes',
    WebGLPipesAdaptor = 'webgl-pipes-adaptor',
    WebGLSystem = 'webgl-system',
    WebGLLoader = 'webgl-loader',
    WebGPUPipes = 'webgpu-pipes',
    WebGPUPipesAdaptor = 'webgpu-pipes-adaptor',
    WebGPUSystem = 'webgpu-system',
    WebGPULoader = 'webgpu-loader',
    CanvasSystem = 'canvas-system',
    CanvasPipesAdaptor = 'canvas-pipes-adaptor',
    CanvasPipes = 'canvas-pipes',
    CanvasLoader = 'canvas-loader',
    Asset = 'asset',
    LoadParser = 'load-parser',
    ResolveParser = 'resolve-parser',
    CacheParser = 'cache-parser',
    DetectionParser = 'detection-parser',
    MaskEffect = 'mask-effect',
    BlendMode = 'blend-mode',
    TextureSource = 'texture-source',
    TextureUploaderWebGL = 'texture-uploader-webgl',
    TextureUploaderWebGPU = 'texture-uploader-webgpu',
    Environment = 'environment',
    ShapeBuilder = 'shape-builder',
    Batcher = 'batcher',
}
```

The enum enables a precise categorization of extensions, facilitating registration, sorting, and loader execution based on their roles in the library [src/extensions/Extensions.ts:6-95]().

### Extension Metadata and Format

Extensions are registered with metadata describing:

- `type`: ExtensionType or an array of types.
- `name` (optional): A string identifier or API name.
- `priority` (optional): Sorting order for execution or loading.
- `ref`: The actual class or object implementing the extension.

The internal registry normalizes raw extension input (classes, objects) into a strict format ensuring uniform metadata handling.

```ts
interface ExtensionFormat
{
    type: ExtensionType | ExtensionType[];
    name?: string;
    priority?: number;
    ref: any;
}
```

Normalization extracts declared static `extension` metadata from classes or treats raw objects as metadata itself, throwing on invalid types [src/extensions/Extensions.ts:99-184]().

### Extension Lifecycle and Loading

- Extensions of type `WebGLLoader`, `WebGPULoader`, or `CanvasLoader` represent async loaders invoked during renderer initialization.
- These loader extensions return promises from their `load()` methods importing backend-specific systems and pipes dynamically. This keeps main bundles lean.
- Loaders are deduplicated by name and executed concurrently.
- Extensions can be added or removed dynamically, and hooks trigger handlers accordingly.

This approach promotes modular, backend-specific code split by environment [src/extensions/Extensions.ts:17-59, 70-100]().

---

## 2. Initialization Modules and Asset Loader Extensions

PixiJS employs an initialization approach using extensions and parsers registered in the extension system. Asset parsing and loading also leverage this extensibility.

### Example: Video Texture Loader Extension

The video texture loading plugin `loadVideoTextures` is registered as a `LoadParser` type extension. This extension exposes:

- `name` and `id` properties for identification.
- `test` method that detects if a given URL matches valid video extensions or MIME types supported by the browser.
- `load` method which creates an HTMLVideoElement, configures cross-origin attributes, preloads video via event listeners, and wraps in a `VideoSource` texture.
- It merges user options (`autoPlay`, `preload`, `alphaMode`) with defaults and browser capabilities, leveraging helper utilities like `detectVideoAlphaMode` and `getResolutionOfUrl`.

Through this modular parser, Assets API can asynchronously load video textures with advanced options seamlessly [src/assets/loader/parsers/textures/loadVideoTextures.ts:1-205]().

---

## 3. Environment Adapters: Abstracting Runtime Contexts

PixiJS is designed to run in diverse JavaScript contexts: traditional browsers, Web Workers, or even Node.js SSR environments. To enable this, the **DOMAdapter** abstraction interface encapsulates all DOM and global object interactions.

### The `Adapter` Interface

The `Adapter` interface defines all DOM-dependent calls PixiJS might make, including:

- `createCanvas(width?, height?)` - create a canvas element or offscreen canvas.
- `createImage()` - create an image-like object.
- `getCanvasRenderingContext2D()` - returns the 2D context prototype.
- `getWebGLRenderingContext()` - returns the WebGL context constructor.
- `getNavigator()` - returns navigator-like info { userAgent, gpu }.
- `getBaseUrl()` - returns a base URL string for resolving resource URLs.
- `getFontFaceSet()` - returns the browser fonts API or null.
- `fetch(url, options?)` - fetch implementation returning a Response.
- `parseXML(xmlStr)` - parses XML string into a Document.

This interface abstracts the platform so PixiJS is portable beyond the browser environment [src/environment/adapter.ts:14-34]().

### DOMAdapter Singleton

- Default adapter is `BrowserAdapter` implementing the interface with native DOM/web APIs.
- Developers can set a different adapter at runtime using `DOMAdapter.set(newAdapter)`.
- Using `DOMAdapter.get()` returns the current adapter used everywhere in PixiJS for environment-specific calls.
- This must be set **before** application initialization for correct behavior.

Example adapting PixiJS to Worker environment:

```ts
import { DOMAdapter, WebWorkerAdapter } from 'pixi.js';

// Switch to WebWorkerAdapter before init.
DOMAdapter.set(WebWorkerAdapter);

const app = new Application();
await app.init({ width: 800, height: 600 });
```

This design ensures renderer, loader, and other subsystems operate uniformly across environments without direct DOM access, facilitating non-browser or CSP-restricted setups [src/environment/adapter.ts:1-75]().

---

## 4. Unsafe-eval Polyfills: Uniform Buffer Object (UBO) Sync

Shader uniform buffers (UBOs) require uploading complex uniform data layouts efficiently. Typically, PixiJS generates dynamic GLSL/WGSL shader code and dynamic uniform upload methods using `new Function()` (unsafe-eval). However, strict Content Security Policies prohibit unsafe-eval calls.

### Polyfill Strategy

To work within CSP constraints, PixiJS provides **polyfill implementations** for UBO uniform sync callbacks:

- The polyfill generator builds synchronized upload functions **statically** by walking uniform buffer elements.
- Separate implementations exist for standard GLSL (STD40 layout) and WebGPU WGSL uniform layouts.
- The polyfill iterates uniform elements, writes uniform values to a shared Float32Array with proper strides/alignment, without using `eval()` or dynamic code generation.
- The upload functions are optimized using precomputed offsets and size/alignment constants from layout metadata.
- The polyfill returns a callback that performs the uniform data transfer in place for each frame.

This approach trades static generated code size for full CSP compliance.

### Implementation Highlights

- Two entry functions `generateUboSyncPolyfillSTD40` and `generateUboSyncPolyfillWGSL` call a shared generator with layout-specific details.
- Upload functions are selected via `uniformParsers`, falling back to standard value or array uploaders.
- Alignment data for WGSL is derived from `WGSL_ALIGN_SIZE_DATA`; for STD40 from `WGSL_TO_STD40_SIZE`.
- The callback synchronizes the uniform group data into a Float32Array used as buffer backing.

This mechanism transparently replaces the unsafe-eval-enabled sync functions when strict CSP restrictions are in effect [src/unsafe-eval/ubo/generateUboSyncPolyfill.ts:1-138]().

---

## 5. Overview of Data Flow in Extensions and Environments

### Extension Registration & Initialization Flow

```mermaid
flowchart TD
  A[Register Extension] --> B[Normalize Metadata]
  B --> C{ExtensionType includes Loader?}
  C -->|Yes| D[Add to Loader Queue]
  C -->|No| E[Register Static Extension]
  D --> F[Execute Loader.load() async]
  F --> G[Import Backend-Specific Modules]
  G --> H[Modules Register More Extensions]
  H --> E
```

- Extensions are registered via the centralized registry.
- Extensions with Loader type trigger async loading during renderer init.
- Loader extensions `load()` dynamically import backend code that itself calls `extensions.add()`.
- Static extensions provide immediate functionality upon registration [src/extensions/Extensions.ts:119-180]().

---

### Environment Adapter Usage in PixiJS Subsystems

```mermaid
flowchart TD
  subgraph PixiJS
    R[Renderer (WebGL/WebGPU/Canvas)] 
    L[Loader]
    A[Application]
  end

  subgraph EnvironmentAdapter
    DA[DOMAdapter.get()] -->|Provides| CANV[createCanvas()]
    DA --> IMG[createImage()]
    DA --> NAV[getNavigator()]
    DA --> FETCH[fetch()]
  end

  A --> R
  A --> L
  R --> DA
  L --> DA
```

- PixiJS core subsystems (Renderer, Loader, Application) request DOM/Env functionality exclusively through `DOMAdapter`.
- `DOMAdapter` delegates calls to concrete adapter implementations (e.g., BrowserAdapter or WebWorkerAdapter).
- This decouples PixiJS from direct DOM access [src/environment/adapter.ts:7-75]().

---

## 6. Summary Table: Key Classes and Functions


| Concept                       | Main Code Entities                                  | Description                                                                                       |
|------------------------------|----------------------------------------------------|-------------------------------------------------------------------------------------------------|
| Extension Types Enum          | `ExtensionType`                                    | Enumerated categories of available plugin extension types in PixiJS.                            |
| Extension Normalizer          | `normalizeExtension()`                             | Converts raw extension inputs (class, object) into normalized metadata for registration.        |
| Asset Loader Extension        | `loadVideoTextures`                                | Example LoaderParser extension for loading video textures asynchronously with support options.  |
| Environment Abstraction       | `Adapter` interface, `DOMAdapter` singleton       | Interface with methods to abstract canvas/image/context creation and platform features.          |
| Unsafe-eval UBO Polyfill      | `generateUboSyncPolyfillSTD40()`, `generateUboSyncPolyfillWGSL()` | Generates callback functions for uniform buffer uploads without unsafe-eval.                     |


---

## 7. References

- `src/extensions/Extensions.ts` — Extension types, metadata, normalization logic [1-185]()
- `src/assets/loader/parsers/textures/loadVideoTextures.ts` — Video texture loader extension example [1-205]()
- `src/environment/adapter.ts` — Adapter interface, DOMAdapter abstraction singleton [1-75]()
- `src/unsafe-eval/ubo/generateUboSyncPolyfill.ts` — UBO sync polyfill generator for strict CSP [1-139]()



# Cross-domain Association Diagrams

### Diagram 1: Natural Language Concepts Mapped to Extension System Code Entities

```mermaid
graph TD
  NL_Extensions["<b>Extensions System</b><br>Modular plugins & loaders"]
  NL_Type["Extension <br> Types"]
  NL_Loaders["Async Renderer <br> Loaders (WebGLLoader, WebGPULoader)"]
  NL_AssetLoaders["Asset <br>Load Parsers"]
  NL_Environment["Environment Adapters"]

  Code_ExtensionType["`ExtensionType` enum<br>(src/extensions/Extensions.ts)"]
  Code_Normalize["`normalizeExtension()` function<br>(normalize extension input)"]
  Code_LoadVideo["`loadVideoTextures` loader extension<br>(src/assets/loader/parsers/textures/loadVideoTextures.ts)"]
  Code_DOMAdapter["`DOMAdapter` singleton<br>(src/environment/adapter.ts)"]

  NL_Extensions --> Code_ExtensionType
  NL_Extensions --> Code_Normalize
  NL_Loaders --> Code_ExtensionType
  NL_AssetLoaders --> Code_LoadVideo
  NL_Environment --> Code_DOMAdapter
```

---

### Diagram 2: Environment Interface and Usage Flow in PixiJS

```mermaid
graph LR
  subgraph EnvironmentAdapter
    Adapter["`Adapter` interface<br>createCanvas(), createImage(), fetch(), ..."]
    BrowserAdapter["BrowserAdapter<br>implements Adapter - DOM APIs"]
    WebWorkerAdapter["WebWorkerAdapter<br>implements Adapter - offscreen canvas etc."]
    DOMAdapter["`DOMAdapter` singleton<br>get()/set()"]
  end

  subgraph PixiJS_Systems
    Renderer["Renderer (WebGL, WebGPU, Canvas)"]
    Loader["Asset Loader"]
    Application["Application"]
  end

  BrowserAdapter --> DOMAdapter
  WebWorkerAdapter --> DOMAdapter

  DOMAdapter --> Renderer
  DOMAdapter --> Loader
  DOMAdapter --> Application
```

---

This concludes the detailed technical documentation for the Extensions and Environments system in PixiJS 8. It builds understanding for users or contributors of how PixiJS maintains modularity, environment abstraction, and security compliance via cohesive extension and adapter layers.

Sources:  
[src/extensions/Extensions.ts](),  
[src/assets/loader/parsers/textures/loadVideoTextures.ts](),  
[src/environment/adapter.ts](),  
[src/unsafe-eval/ubo/generateUboSyncPolyfill.ts]()

---

# Page: Scene Graph System

# Scene Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/scene/container/Container.ts
- src/scene/container/__tests__/Container.Events.test.ts
- src/scene/container/__tests__/Container.Visual.test.ts
- src/scene/container/__tests__/Container.test.ts
- src/scene/container/container-mixins/childrenHelperMixin.ts
- src/scene/graphics/shared/Graphics.ts
- src/scene/mesh/shared/Mesh.ts
- src/scene/particle-container/shared/ParticleContainer.ts
- src/scene/sprite-nine-slice/NineSliceSprite.ts
- src/scene/sprite-tiling/TilingSprite.ts
- src/scene/sprite/Sprite.ts
- src/scene/text-bitmap/BitmapText.ts
- src/scene/text-html/HTMLText.ts
- src/scene/text/AbstractText.ts
- src/scene/text/Text.ts
- src/scene/view/ViewContainer.ts

</details>



The Scene Graph System provides the hierarchical display object structure that forms the foundation of PixiJS rendering. It manages parent-child relationships, coordinate transformations, and the organization of visual elements into a tree structure that can be efficiently rendered.

For information about the rendering pipeline that processes scene graph objects, see [Rendering Pipeline](#3.1). For details about specific display object implementations, see [Display Objects](#4.2).

## Core Architecture

The scene graph is built on two fundamental base classes that establish the hierarchy and rendering capabilities:

```mermaid
graph TD
    Container["Container<br/>(Base Display Object)"] --> ViewContainer["ViewContainer<br/>(Renderable Base)"]
    Container --> |"extends"| ContainerImpl["Container Implementation<br/>• Transform Management<br/>• Child Hierarchy<br/>• Event System"]
    ViewContainer --> |"extends"| ViewImpl["ViewContainer Implementation<br/>• Bounds Calculation<br/>• Hit Testing<br/>• GPU Data Management"]
    
    ViewContainer --> Sprite["Sprite"]
    ViewContainer --> Text["Text"]
    ViewContainer --> Graphics["Graphics"]
    ViewContainer --> Mesh["Mesh"]
    ViewContainer --> TilingSprite["TilingSprite"]
    ViewContainer --> NineSliceSprite["NineSliceSprite"]
    ViewContainer --> BitmapText["BitmapText"]
    ViewContainer --> HTMLText["HTMLText"]
    
    Container --> |"can contain"| Container
    ViewContainer --> |"can contain"| Container
```

**Sources:** [src/scene/container/Container.ts:41-41](), [src/scene/view/ViewContainer.ts:5-30](), [src/scene/sprite/Sprite.ts:134-134](), [src/scene/graphics/shared/Graphics.ts:95-95]()

### Container: The Foundation

`Container` serves as the base class for all display objects, providing:

- **Hierarchy Management**: Parent-child relationships through the `children` array and `parent` reference.
- **Transform System**: Position, scale, rotation, skew, pivot, and origin properties.
- **Event System**: Comprehensive event emission via `EventEmitter` for lifecycle hooks like `added`, `childAdded`, and `destroyed`.
- **Render Groups**: Support for batching optimization through the `RenderGroup` system.

The `Container` class uses several mixins to provide modular functionality including culling, effects, bounds calculation, and child management. For details, see [Container](#4.1).

**Sources:** [src/scene/container/Container.ts:1-25](), [src/scene/container/Container.ts:88-178](), [src/scene/container/container-mixins/childrenHelperMixin.ts:12-166]()

### ViewContainer: The Renderable Layer

`ViewContainer` extends `Container` to add rendering capabilities for objects that have a visual representation (a "View"):

- **Bounds Calculation**: Abstract `updateBounds()` method implemented by subclasses to define the visual area.
- **Hit Testing**: Point-in-bounds checking via `containsPoint()`.
- **GPU Integration**: Management of GPU-specific data through `_gpuData` records.
- **Render Pipeline**: Integration with the rendering system via a unique `renderPipeId`.

For details, see [Display Objects](#4.2).

**Sources:** [src/scene/view/ViewContainer.ts:31-137]()

## Transform System

The scene graph implements a multi-level transform system that efficiently manages coordinate spaces:

```mermaid
graph TB
    subgraph "Transform Hierarchy"
        LocalTransform["localTransform<br/>(Matrix)"]
        GroupTransform["groupTransform<br/>(Relative to RenderGroup)"]
        WorldTransform["worldTransform<br/>(Global scene space)"]
        
        LocalTransform --> GroupTransform
        GroupTransform --> WorldTransform
    end
    
    subgraph "Transform Properties"
        Position["position (ObservablePoint)"]
        Scale["scale (ObservablePoint)"]
        Rotation["rotation (number)"]
        Skew["skew (ObservablePoint)"]
        Pivot["pivot (ObservablePoint)"]
    end
    
    Position --> LocalTransform
    Scale --> LocalTransform
    Rotation --> LocalTransform
    Skew --> LocalTransform
    Pivot --> LocalTransform
```

**Sources:** [src/scene/container/Container.ts:45-48](), [src/scene/container/Container.ts:5-7]()

### Transform Levels

1. **Local Transform**: Based on the container's direct properties (position, scale, rotation, etc.).
2. **Group Transform**: Transform relative to the container's `RenderGroup`.
3. **World Transform**: Final transform in global scene coordinates.

The system uses `ObservablePoint` objects for properties that trigger `onViewUpdate()` or matrix recalculations when modified, ensuring efficient change tracking.

**Sources:** [src/scene/container/Container.ts:202-209](), [src/scene/sprite/Sprite.ts:202-209]()

## Display Object Hierarchy

The scene graph supports a variety of display object types, each optimized for specific rendering scenarios:

| Class | Purpose | Source |
|---|---|---|
| `Sprite` | Basic image/texture rendering | [src/scene/sprite/Sprite.ts:134-134]() |
| `Graphics` | Procedural vector shapes | [src/scene/graphics/shared/Graphics.ts:95-95]() |
| `Mesh` | Custom geometry and shaders | [src/scene/mesh/shared/Mesh.ts:94-97]() |
| `TilingSprite` | Repeating patterns and parallax | [src/scene/sprite-tiling/TilingSprite.ts:164-164]() |
| `NineSliceSprite` | UI scaling with fixed borders | [src/scene/sprite-nine-slice/NineSliceSprite.ts:177-177]() |
| `Text` | Canvas-based rich text | [src/scene/text/Text.ts:162-162]() |
| `BitmapText` | High-performance texture-based text | [src/scene/text-bitmap/BitmapText.ts:123-128]() |
| `HTMLText` | HTML/CSS-based text via SVG | [src/scene/text-html/HTMLText.ts:164-169]()

### Specialized Display Objects

Each display object type serves specific rendering needs. For example, `Graphics` relies on a `GraphicsContext` to store drawing instructions, which can be shared across multiple instances to save memory. `Text` objects extend `AbstractText` to handle common properties like `anchor` and `resolution`.

**Sources:** [src/scene/graphics/shared/Graphics.ts:40-50](), [src/scene/text/AbstractText.ts:112-163]()

## Bounds and Hit Testing

The scene graph provides comprehensive bounds calculation and hit testing capabilities. `ViewContainer` subclasses implement `updateBounds()` to define their local boundaries.

- **Local Bounds**: The area occupied by the object in its own coordinate space.
- **Global Bounds**: The area occupied in world space, calculated by applying the `worldTransform` to local bounds.
- **Bounds Optimization**: Bounds are often cached and only marked as dirty when children or transforms change.

**Sources:** [src/scene/view/ViewContainer.ts:133-134](), [src/scene/text/Text.ts:209-215]()

## Render Groups and Performance

The scene graph integrates with the rendering system through `RenderGroup` objects. A `Container` can be promoted to a `RenderGroup`, which acts as a boundary for batching and transform caching.

For details on how `RenderGroup` optimizes draw calls and manages draw-order via `RenderLayer`, see [Render Groups and Performance Optimization](#4.3).

**Sources:** [src/scene/container/Container.ts:24-24](), [src/scene/container/Container.ts:12-12]()

## Event System Integration

The scene graph provides a comprehensive event system for lifecycle management and user interaction. Containers emit events when children are added or removed, or when the container itself is destroyed.

```mermaid
graph LR
    subgraph "Container Events"
        Added["added"]
        Removed["removed"]
        ChildAdded["childAdded"]
        ChildRemoved["childRemoved"]
        Destroyed["destroyed"]
        VisibleChanged["visibleChanged"]
    end
    
    subgraph "Interaction"
        PointerDown["pointerdown"]
        PointerUp["pointerup"]
        GlobalEvents["Federated Events"]
    end
```

**Sources:** [src/scene/container/Container.ts:88-178]()

---

# Page: Container

# Container

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .vscode/settings.json
- src/rendering/mask/utils/addMaskLocalBounds.ts
- src/rendering/renderers/shared/blendModes/BlendModePipe.ts
- src/scene/container/Container.ts
- src/scene/container/__tests__/Container.Events.test.ts
- src/scene/container/__tests__/Container.Visual.test.ts
- src/scene/container/__tests__/Container.test.ts
- src/scene/container/__tests__/DummyView.ts
- src/scene/container/__tests__/getGlobalAlpha.test.ts
- src/scene/container/__tests__/getGlobalBounds.test.ts
- src/scene/container/__tests__/getGlobalTransform.test.ts
- src/scene/container/bounds/Bounds.ts
- src/scene/container/bounds/getFastGlobalBounds.ts
- src/scene/container/bounds/getGlobalBounds.ts
- src/scene/container/bounds/getLocalBounds.ts
- src/scene/container/bounds/getRenderableBounds.ts
- src/scene/container/bounds/utils/matrixAndBoundsPool.ts
- src/scene/container/container-mixins/childrenHelperMixin.ts
- src/scene/container/container-mixins/getGlobalMixin.ts
- src/scene/container/container-mixins/measureMixin.ts
- src/scene/container/container-mixins/toLocalGlobalMixin.ts
- src/scene/container/utils/checkChildrenDidChange.ts
- src/scene/graphics/shared/Graphics.ts
- src/scene/mesh/shared/Mesh.ts
- src/scene/particle-container/shared/Particle.ts
- src/scene/particle-container/shared/ParticleContainer.ts
- src/scene/particle-container/shared/__tests__/Particle.test.ts
- src/scene/sprite-nine-slice/NineSliceSprite.ts
- src/scene/sprite-tiling/TilingSprite.ts
- src/scene/sprite/Sprite.ts
- src/scene/text-bitmap/BitmapText.ts
- src/scene/text-html/HTMLText.ts
- src/scene/text/AbstractText.ts
- src/scene/text/Text.ts
- src/scene/view/ViewContainer.ts

</details>



The `Container` class is the foundation of PixiJS's hierarchical display object system, providing the core functionality for organizing, transforming, and managing display objects in a tree structure. It serves as the base class for all display objects that can contain children and participate in the scene graph.

For information about specific renderable objects like sprites and graphics, see [Display Objects](#4.2). For details about render optimization and batching, see [Render Groups and Performance Optimization](#4.3).

## Class Hierarchy

`Container` forms the root of PixiJS's display object inheritance hierarchy. All visual elements in PixiJS extend either `Container` directly or `ViewContainer` (which adds specific rendering view capabilities).

### Entity Mapping: Scene Objects
Title: Scene Graph Entity Mapping
```mermaid
graph TD
    EventEmitter["EventEmitter (eventemitter3)"] --> Container["Container (src/scene/container/Container.ts)"]
    Container --> ViewContainer["ViewContainer (src/scene/view/ViewContainer.ts)"]
    
    ViewContainer --> Sprite["Sprite (src/scene/sprite/Sprite.ts)"]
    ViewContainer --> Graphics["Graphics (src/scene/graphics/shared/Graphics.ts)"] 
    ViewContainer --> Mesh["Mesh (src/scene/mesh/shared/Mesh.ts)"]
    ViewContainer --> AbstractText["AbstractText (src/scene/text/AbstractText.ts)"]
    ViewContainer --> TilingSprite["TilingSprite (src/scene/sprite-tiling/TilingSprite.ts)"]
    ViewContainer --> NineSliceSprite["NineSliceSprite (src/scene/sprite-nine-slice/NineSliceSprite.ts)"]
    
    AbstractText --> Text["Text (src/scene/text/Text.ts)"]
    AbstractText --> BitmapText["BitmapText (src/scene/text-bitmap/BitmapText.ts)"]
    AbstractText --> HTMLText["HTMLText (src/scene/text-html/HTMLText.ts)"]
```
Sources: [src/scene/container/Container.ts:641-647](), [src/scene/view/ViewContainer.ts:38](), [src/scene/sprite/Sprite.ts:134](), [src/scene/graphics/shared/Graphics.ts:94](), [src/scene/text/Text.ts:162](), [src/scene/text-bitmap/BitmapText.ts:123]()

## Core Architecture

`Container` implements fundamental systems that work together to provide comprehensive display object management. It utilizes a mixin-based architecture to provide features like culling, effects, and child management.

### System Interaction
Title: Container Internal Systems and Data Flow
```mermaid
graph TB
    subgraph "Container Core Systems"
        Transform["Transform System<br/>localTransform, groupTransform, worldTransform"]
        Children["Child Management<br/>addChild, removeChild, children[]"]
        Events["Event System<br/>added, removed, childAdded, childRemoved"]
        
        Transform -.-> RenderGroup["RenderGroup (src/scene/container/RenderGroup.ts)"]
        Children --> Events
        Transform --> Events
    end
    
    subgraph "Mixins (src/scene/container/container-mixins/)"
        Effects["effectsMixin.ts<br/>filters, mask"]
        Measure["measureMixin.ts<br/>getBounds(), boundsArea"]
        Culling["cullingMixin.ts<br/>cullable, culled"]
        Sort["sortMixin.ts<br/>sortChildren(), sortableChildren"]
        Find["findMixin.ts<br/>getChildByLabel(), getChildByName(), getChildrenByLabel(), getChildrenByName()"]
        GetGlobal["getGlobalMixin.ts<br/>getGlobalPosition(), getGlobalRotation(), getGlobalScale(), getGlobalSkew()"]
        OnRender["onRenderMixin.ts<br/>onRender()"]
        CacheAsTexture["cacheAsTextureMixin.ts<br/>cacheAsBitmap"]
        ToLocalGlobal["toLocalGlobalMixin.ts<br/>toLocal(), toGlobal()"]
        GetFastGlobalBounds["getFastGlobalBoundsMixin.ts<br/>getFastGlobalBounds()"]
        CollectRenderables["collectRenderablesMixin.ts<br/>_collectRenderables()"]
    end
    
    Transform --> Measure
    Children --> Measure
    Effects --> RenderGroup
```
Sources: [src/scene/container/Container.ts:13-23](), [src/scene/container/Container.ts:749-779](), [src/scene/container/Container.ts:703](), [src/scene/container/Container.ts:88-164]()

## Transform System

The `Container` transform system manages object positioning, scaling, rotation, and skewing through a multi-level matrix hierarchy optimized for `RenderGroup` structures.

### Transform Hierarchy
The system uses `ObservablePoint` for properties to trigger updates automatically. To save memory, properties like `skew` and `pivot` use shared default instances until modified.

| Property | Type | Description | File Reference |
|----------|------|-------------|----------------|
| `position` | `ObservablePoint` | Local position relative to parent | [src/scene/container/Container.ts:803]() |
| `scale` | `ObservablePoint` | Scaling factors along x/y axes | [src/scene/container/Container.ts:828]() |
| `rotation` | `number` | Rotation in radians | [src/scene/container/Container.ts:456]() |
| `angle` | `number` | Rotation in degrees (alias) | [src/scene/container/Container.ts:471]() |
| `pivot` | `ObservablePoint` | Center point for rotation/scaling | [src/scene/container/Container.ts:816]() |
| `skew` | `ObservablePoint` | Skew transformation | [src/scene/container/Container.ts:840]() |

Sources: [src/scene/container/Container.ts:45-48](), [src/scene/container/Container.ts:456-552](), [src/scene/container/Container.ts:749-779]()

## Child Management

Child management is handled via the `childrenHelperMixin` [src/scene/container/container-mixins/childrenHelperMixin.ts:1-182](). The `children` array is read-only to ensure that parent-child relationship changes are always processed through official methods that trigger necessary updates.

### Child Operations Flow
Title: Child Manipulation Lifecycle
```mermaid
sequenceDiagram
    participant P as Parent Container
    participant C as Child Container
    participant RG as RenderGroup System
    
    Note over P,C: addChild(child)
    P->>C: _setParent(P)
    C->>C: emit("added", P)
    P->>P: emit("childAdded", C, P, index)
    P->>RG: updateRenderGroupStructure()
    Note over P,C: removeChild(child)
    P->>C: _setParent(null)
    C->>C: emit("removed", P)
    P->>P: emit("childRemoved", C, P, index)
```
Sources: [src/scene/container/Container.ts:973-1147](), [src/scene/container/container-mixins/childrenHelperMixin.ts:16-166]()

## Event System

`Container` provides lifecycle events for monitoring state changes. These are critical for systems that need to react to the scene graph hierarchy changes.

| Event | Parameters | Description |
|-------|------------|-------------|
| `added` | `(container: Container)` | Emitted when this container is added to a parent |
| `removed` | `(container: Container)` | Emitted when this container is removed from its parent |
| `childAdded` | `(child, container, index)` | Emitted when a child is added to this container |
| `childRemoved` | `(child, container, index)` | Emitted when a child is removed from this container |
| `visibleChanged` | `(visible: boolean)` | Emitted when the `visible` property is toggled |
| `destroyed` | `(container: Container)` | Emitted when the container is destroyed |

Sources: [src/scene/container/Container.ts:88-178](), [src/scene/container/Container.ts:103-163]()

## Visibility and Rendering Control

PixiJS differentiates between an object being "invisible" and "not renderable".

- **`visible`**: If `false`, the object and its children are neither rendered nor have their transforms updated. [src/scene/container/Container.ts:563-570]()
- **`renderable`**: If `false`, the object is not rendered, but its transforms are still updated. This is useful for containers used as logic nodes or calculation parents. [src/scene/container/Container.ts:581-588]()
- **`alpha`**: Inherited opacity. If `0`, the object is effectively invisible but still participates in the scene graph. [src/scene/container/Container.ts:888-900]()

## Performance Optimization

### Render Groups
A `RenderGroup` isolates a subtree of the scene graph. This allows PixiJS to upload transforms to the GPU as a single block and avoids re-calculating global transforms for every child when the group parent moves.
Sources: [src/scene/container/Container.ts:595-637](), [src/scene/container/RenderGroup.ts:24]()

### Bounds Calculation
The `measureMixin` [src/scene/container/container-mixins/measureMixin.ts:11-40]() provides the `getBounds()` method. By default, bounds are calculated recursively by traversing all children. For optimization, a `boundsArea` (Rectangle) can be provided to skip this calculation.
Sources: [src/scene/container/Container.ts:919](), [src/scene/container/container-mixins/measureMixin.ts:11-40]()

### Culling
The `cullingMixin` [src/culling/cullingMixin.ts:1-20]() allows the renderer to skip objects that are outside the viewport. When `cullable` is true, the `culled` property is managed by the culling system.
Sources: [src/scene/container/Container.ts:3](), [src/culling/cullingMixin.ts:1-20]()

## Effects System

The `effectsMixin` [src/scene/container/container-mixins/effectsMixin.ts:1-219]() manages visual modifications like masks and filters.

- **Masking**: Can be a `Graphics` object, a `Sprite`, or a `Container`. Supports inverse masking. [src/scene/container/container-mixins/effectsMixin.ts:60-131]()
- **Filters**: An array of `Filter` objects. These are applied in the post-processing stage of the rendering pipeline. [src/scene/container/container-mixins/effectsMixin.ts:28-40]()
- **Filter Area**: A specific `Rectangle` that defines where filters should be applied, optimizing performance by limiting the effect's texture size. [src/scene/container/container-mixins/effectsMixin.ts:151-175]()

Sources: [src/scene/container/container-mixins/effectsMixin.ts:1-219]()

---

# Page: Display Objects

# Display Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/scene/SceneMixins.d.ts
- src/scene/container/Container.ts
- src/scene/container/__tests__/Container.Events.test.ts
- src/scene/container/__tests__/Container.Visual.test.ts
- src/scene/container/__tests__/Container.test.ts
- src/scene/container/container-mixins/childrenHelperMixin.ts
- src/scene/graphics/shared/Graphics.ts
- src/scene/mesh-plane/MeshPlane.ts
- src/scene/mesh-plane/PlaneGeometry.ts
- src/scene/mesh-simple/MeshRope.ts
- src/scene/mesh-simple/MeshSimple.ts
- src/scene/mesh-simple/RopeGeometry.ts
- src/scene/mesh/shared/Mesh.ts
- src/scene/particle-container/shared/ParticleContainer.ts
- src/scene/particle-container/shared/ParticleContainerPipe.ts
- src/scene/particle-container/shared/__tests__/ParticleContainer.test.ts
- src/scene/particle-container/shared/__tests__/ParticleContainerWorldColor.test.ts
- src/scene/sprite-nine-slice/NineSliceGeometry.ts
- src/scene/sprite-nine-slice/NineSliceSprite.ts
- src/scene/sprite-nine-slice/NineSliceSpriteMixins.d.ts
- src/scene/sprite-nine-slice/__tests__/NineSliceSprite.test.ts
- src/scene/sprite-tiling/TilingSprite.ts
- src/scene/sprite/Sprite.ts
- src/scene/text-bitmap/BitmapText.ts
- src/scene/text-bitmap/utils/bitmapTextSplit.ts
- src/scene/text-html/HTMLText.ts
- src/scene/text-split/AbstractSplitText.ts
- src/scene/text-split/SplitBitmapText.ts
- src/scene/text-split/SplitText.ts
- src/scene/text-split/types.ts
- src/scene/text/AbstractText.ts
- src/scene/text/Text.ts
- src/scene/view/ViewContainer.ts
- tests/visual/scenes/sprite/nine-slice-trim.scene.ts
- tests/visual/snapshots/bitmap-text-lineheight-scene-ts-webgl1.png
- tests/visual/snapshots/bitmap-text-lineheight-scene-ts-webgl2.png
- tests/visual/snapshots/bitmap-text-lineheight-scene-ts-webgpu.png
- tests/visual/snapshots/nine-slice-trim-scene-ts-canvas.png
- tests/visual/snapshots/nine-slice-trim-scene-ts-webgl1.png
- tests/visual/snapshots/nine-slice-trim-scene-ts-webgl2.png
- tests/visual/snapshots/nine-slice-trim-scene-ts-webgpu.png

</details>



This document covers the concrete display object implementations in PixiJS that extend the base `Container` class to provide renderable content. Display objects are the visual elements that can be added to the scene graph and rendered to the screen.

For information about the base `Container` class and scene graph fundamentals, see Container. For performance optimization techniques including `RenderGroups`, see Render Groups and Performance Optimization.

## Display Object Hierarchy

PixiJS display objects follow a clear inheritance hierarchy where all renderable objects extend from `ViewContainer`, which itself extends `Container`. This architecture separates scene graph management from rendering concerns.

### Code Entity Mapping: Display Hierarchy

```mermaid
graph TD
    Container["Container (src/scene/container/Container.ts)"] --> ViewContainer["ViewContainer (src/scene/view/ViewContainer.ts)"]
    ViewContainer --> Sprite["Sprite (src/scene/sprite/Sprite.ts)"]
    ViewContainer --> Text["Text (src/scene/text/Text.ts)"]
    ViewContainer --> TilingSprite["TilingSprite (src/scene/sprite-tiling/TilingSprite.ts)"]
    ViewContainer --> NineSliceSprite["NineSliceSprite (src/scene/sprite-nine-slice/NineSliceSprite.ts)"]
    ViewContainer --> Graphics["Graphics (src/scene/graphics/shared/Graphics.ts)"]
    ViewContainer --> Mesh["Mesh (src/scene/mesh/shared/Mesh.ts)"]
    ViewContainer --> ParticleContainer["ParticleContainer (src/scene/particle-container/shared/ParticleContainer.ts)"]
    
    AbstractText["AbstractText (src/scene/text/AbstractText.ts)"] --> Text
    AbstractText --> BitmapText["BitmapText (src/scene/text-bitmap/BitmapText.ts)"]
    AbstractText --> HTMLText["HTMLText (src/scene/text-html/HTMLText.ts)"]

    Mesh --> MeshSimple["MeshSimple (src/scene/mesh-simple/MeshSimple.ts)"]
    Mesh --> MeshRope["MeshRope (src/scene/mesh-simple/MeshRope.ts)"]
    Mesh --> MeshPlane["MeshPlane (src/scene/mesh-plane/MeshPlane.ts)"]

    Text --> SplitText["SplitText (src/scene/text-split/SplitText.ts)"]
    BitmapText --> SplitBitmapText["SplitBitmapText (src/scene/text-split/SplitBitmapText.ts)"]
```

Sources: [src/scene/container/Container.ts:41](), [src/scene/view/ViewContainer.ts:38-40](), [src/scene/sprite/Sprite.ts:134](), [src/scene/text/Text.ts:162-164](), [src/scene/text/AbstractText.ts:242-247](), [src/scene/particle-container/shared/ParticleContainer.ts:100](), [src/scene/mesh/shared/Mesh.ts:94](), [src/scene/mesh-simple/MeshSimple.ts:30](), [src/scene/mesh-simple/MeshRope.ts:29](), [src/scene/mesh-plane/MeshPlane.ts:29](), [src/scene/text-split/SplitText.ts:20](), [src/scene/text-split/SplitBitmapText.ts:20]()

## ViewContainer Base Class

`ViewContainer` serves as the foundation for all renderable display objects. It extends `Container` with rendering-specific functionality and implements the `View` interface.

### Core ViewContainer Properties

| Property | Type | Purpose |
|----------|------|---------|
| `renderPipeId` | `string` | Identifies which render pipe processes this object (e.g., 'sprite', 'text') |
| `batched` | `boolean` | Flag indicating if the object is eligible for the batching system |
| `_gpuData` | `Record<number, any>` | Internal storage for renderer-specific data, indexed by renderer UID |
| `roundPixels` | `boolean` | Whether to round positions to whole pixels during rendering |
| `autoGarbageCollect` | `boolean` | If `true`, the GPU resource will be garbage collected automatically when not used. |
| `_gcLastUsed` | `number` | Timestamp of the last time the GPU resource was used. |

Sources: [src/scene/view/ViewContainer.ts:38-40](), [src/scene/view/ViewContainer.ts:50-72](), [src/scene/sprite/Sprite.ts:169-172](), [src/scene/graphics/shared/Graphics.ts:98-100]()

## Sprite Display Objects

### Sprite
The `Sprite` object is a fundamental drawing item used to display images. It supports high-performance batching and anchor-based positioning.

*   **Texture Management**: The `_texture` property holds the `Texture` instance to be rendered. [src/scene/sprite/Sprite.ts:177]()
*   **Anchor Point**: Controlled by an `ObservablePoint` (`_anchor`), defining the origin for rotation and scaling. [src/scene/sprite/Sprite.ts:174]()
*   **Batching**: Uses `BatchableSprite` to pass geometry and texture data to the `SpritePipe`. [src/scene/sprite/Sprite.ts:6]()

### TilingSprite
Renders a repeating texture across a defined area. The texture can be scrolled, scaled, and rotated independently of the sprite container via `tilePosition`, `tileScale`, and `tileRotation`.

*   **Tiling Properties**: `tilePosition`, `tileScale`, and `tileRotation` control the texture's transformation within the sprite's bounds. [src/scene/sprite-tiling/TilingSprite.ts:68-99]()
*   **Anchor Application**: The `applyAnchorToTexture` property determines if the texture coordinates are influenced by the sprite's anchor. [src/scene/sprite-tiling/TilingSprite.ts:145-146]()

Sources: [src/scene/sprite/Sprite.ts:134-210](), [src/scene/sprite-tiling/TilingSprite.ts:164-202]()

### NineSliceSprite
Implements 9-slice scaling, dividing a texture into 9 regions. Corners (1, 3, 7, 9) remain unscaled, while edges (2, 4, 6, 8) and the center (5) stretch to fit the sprite's dimensions.

*   **Borders**: Defined by `leftWidth`, `topHeight`, `rightWidth`, and `bottomHeight`. These properties control the fixed-size regions of the texture. [src/scene/sprite-nine-slice/NineSliceSprite.ts:71-116]()
*   **Geometry**: Uses `NineSliceGeometry` to dynamically generate vertices based on dimensions and borders. [src/scene/sprite-nine-slice/NineSliceGeometry.ts:10]()

Sources: [src/scene/sprite-nine-slice/NineSliceSprite.ts:15-48](), [src/scene/sprite-nine-slice/NineSliceSprite.ts:177-200]()

## Text Display Objects

PixiJS provides multiple text implementations through the `AbstractText` base class.

### Text (Canvas)
Renders text using the browser's Canvas 2D API. It generates a texture at runtime via `CanvasTextGenerator`.

*   **Texture Styling**: `textureStyle` and `autoGenerateMipmaps` can be configured for the generated text texture. [src/scene/text/Text.ts:69-75]()
*   **Pipeline**: Handled by `CanvasTextPipe`, which manages `BatchableText` objects. [src/scene/text/Text.ts:161-163]()
*   **Update Flow**: When `text` or `style` changes, `_didTextUpdate` is set to true, triggering a texture regeneration in the pipe. [src/scene/text/AbstractText.ts:300-301]()

### HTMLText
Renders text using HTML/CSS via SVG `foreignObject`. This allows for rich text features like CSS shadows, complex layouts, and system fonts.

*   **Texture Styling**: Similar to `Text`, `textureStyle` and `autoGenerateMipmaps` are available for the generated texture. [src/scene/text-html/HTMLText.ts:68-75]()
*   **Pipeline**: `HTMLTextPipe` handles asynchronous texture generation from HTML content. [src/scene/text-html/HTMLText.ts:167-169]()
*   **Texture Generation**: Uses `_updateGpuText` to resolve a `texturePromise`. [src/scene/text-html/HTMLTextPipe.ts:102-135]()

### BitmapText
A `BitmapText` object creates text using pre-rendered bitmap fonts. It supports both loaded bitmap fonts (XML/FNT) and dynamically generated ones.

*   **Performance**: Offers faster rendering and lower memory usage for repeated characters compared to Canvas/HTML text. [src/scene/text-bitmap/BitmapText.ts:39-42]()
*   **Font Management**: `BitmapFontManager` handles dynamic font generation and reuse. [src/scene/text-bitmap/BitmapFontManager.ts:5]()
*   **Resolution**: Unlike other text types, `BitmapText` resolution is managed by the `BitmapFont` itself, not individual instances. [src/scene/text-bitmap/BitmapText.ts:197-200]()

### SplitText and SplitBitmapText
These classes extend `Text` and `BitmapText` respectively, providing advanced text effects by splitting text into individual characters or words, allowing for per-character manipulation.

*   **AbstractSplitText**: Base class for split text, managing the `_children` array for individual text elements. [src/scene/text-split/AbstractSplitText.ts:10]()
*   **SplitText**: Extends `Text` to create individual `Text` objects for each character/word. [src/scene/text-split/SplitText.ts:20]()
*   **SplitBitmapText**: Extends `BitmapText` to create individual `BitmapText` objects for each character/word. [src/scene/text-split/SplitBitmapText.ts:20]()

Sources: [src/scene/text/Text.ts:162-164](), [src/scene/text/AbstractText.ts:300-301](), [src/scene/text-html/HTMLText.ts:156](), [src/scene/text-bitmap/BitmapText.ts:123-128](), [src/scene/text-split/SplitText.ts:20](), [src/scene/text-split/SplitBitmapText.ts:20]()

## Graphics and Mesh

### Graphics
A `Graphics` object is a `ViewContainer` that uses a `GraphicsContext` to store drawing instructions (rects, paths, fills).

*   **Context Sharing**: Multiple `Graphics` objects can share a single `GraphicsContext` to reuse geometry and reduce memory. [src/scene/graphics/shared/Graphics.ts:159-182]()
*   **Instructions**: The context stores `GraphicsInstructions` which are converted to GPU buffers by the `GraphicsPipe`. [src/scene/graphics/shared/GraphicsContext.ts:71-84]()
*   **Drawing API**: Provides methods like `rect()`, `circle()`, `lineTo()`, `fill()`, `stroke()` for vector drawing. [src/scene/graphics/shared/Graphics.ts:74-77]()

### Mesh
Provides low-level access to the rendering pipeline by combining `Geometry`, `Shader`, and `State`.

*   **Geometry**: Contains vertex buffers, indices, and attributes. [src/scene/mesh/shared/Mesh.ts:191-205]()
*   **Shader**: Processes the geometry on the GPU. Defaults to `TextureShader`. [src/scene/mesh/shared/Mesh.ts:173-184]()
*   **State**: Defines WebGL/WebGPU rendering state (e.g., blending, culling). [src/scene/mesh/shared/Mesh.ts:151]()

### Mesh Variants
PixiJS includes several specialized `Mesh` implementations:

*   **MeshSimple**: A basic mesh that uses a single texture and a simple shader. [src/scene/mesh-simple/MeshSimple.ts:30]()
*   **MeshRope**: Extends `MeshSimple` to create a rope-like mesh, often used for trails or flexible objects. It uses `RopeGeometry`. [src/scene/mesh-simple/MeshRope.ts:29]()
*   **MeshPlane**: Extends `MeshSimple` to create a planar mesh, useful for distorting textures or creating grid-like effects. It uses `PlaneGeometry`. [src/scene/mesh-plane/MeshPlane.ts:29]()

### Data Flow: Graphics Rendering

```mermaid
graph LR
    Graphics["Graphics Object (src/scene/graphics/shared/Graphics.ts)"] -- "uses" --> GraphicsContext["GraphicsContext (src/scene/graphics/shared/GraphicsContext.ts)"]
    GraphicsContext -- "stores" --> Instructions["GraphicsInstructions (Fill/Stroke/Path)"]
    Instructions -- "processed by" --> GraphicsPipe["GraphicsPipe (src/scene/graphics/shared/GraphicsPipe.ts)"]
    GraphicsPipe -- "generates" --> BatchableGraphics["BatchableGraphics"]
    BatchableGraphics -- "consumed by" --> Batcher["Batcher System"]
```

Sources: [src/scene/graphics/shared/Graphics.ts:95-137](), [src/scene/graphics/shared/GraphicsContext.ts:84-113](), [src/scene/mesh/shared/Mesh.ts:94-157]()

## ParticleContainer

The `ParticleContainer` is a highly optimized `Container` designed for rendering a large number of sprites with the same texture. It sacrifices some flexibility for significant performance gains.

*   **Limitations**: Children must be `Sprite` objects and cannot have children themselves. They also cannot have filters, masks, or complex transforms. [src/scene/particle-container/shared/ParticleContainer.ts:100-102]()
*   **Performance**: Achieves high performance by combining all child sprites into a single mesh, reducing draw calls. [src/scene/particle-container/shared/ParticleContainer.ts:100-102]()
*   **Properties**: `maxSize`, `properties`, and `batchSize` control the container's capacity and batching behavior. [src/scene/particle-container/shared/ParticleContainer.ts:113-127]()
*   **Render Pipe**: Processed by the `ParticleContainerPipe`. [src/scene/particle-container/shared/ParticleContainer.ts:100]()

Sources: [src/scene/particle-container/shared/ParticleContainer.ts:100-127]()

## Technical Implementation Details

### Render Pipes and Batching
Each display object type is associated with a specific `RenderPipe` via its `renderPipeId`. Pipes are responsible for converting the high-level scene object into `BatchableElement` instances.

| Object Type | RenderPipeId | Pipe Implementation | Batchable Element |
|-------------|--------------|---------------------|-------------------|
| `Sprite` | `'sprite'` | `SpritePipe` | `BatchableSprite` |
| `Text` | `'text'` | `CanvasTextPipe` | `BatchableText` |
| `HTMLText` | `'htmlText'` | `HTMLTextPipe` | `BatchableHTMLText` |
| `BitmapText` | `'bitmapText'` | `BitmapTextPipe` | `BitmapTextGraphics` |
| `Graphics` | `'graphics'` | `GraphicsPipe` | `BatchableGraphics` |
| `Mesh` | `'mesh'` | `MeshPipe` | `BatchableMesh` |
| `ParticleContainer` | `'particleContainer'` | `ParticleContainerPipe` | `BatchableParticleContainer` |

Sources: [src/scene/sprite/Sprite.ts:169](), [src/scene/text/Text.ts:161](), [src/scene/text-html/HTMLText.ts:167](), [src/scene/text-bitmap/BitmapText.ts:131](), [src/scene/graphics/shared/Graphics.ts:98](), [src/scene/mesh/shared/Mesh.ts:100](), [src/scene/particle-container/shared/ParticleContainer.ts:100]()

---

# Page: Render Groups and Performance Optimization

# Render Groups and Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/plugins/eslint-require-tilde-imports.mjs
- src/app/Application.ts
- src/app/ResizePlugin.ts
- src/app/TickerPlugin.ts
- src/app/__tests__/Application.test.ts
- src/app/init.ts
- src/culling/Culler.ts
- src/culling/CullerPlugin.ts
- src/culling/CullingMixins.d.ts
- src/culling/__tests__/Culler.test.ts
- src/culling/cullingMixin.ts
- src/filters/Filter.ts
- src/filters/FilterSystem.ts
- src/rendering/mask/alpha/AlphaMaskPipe.ts
- src/rendering/mask/alpha/__tests__/AlphaMaskPipe.test.ts
- src/rendering/renderers/shared/GCSystem.ts
- src/rendering/renderers/shared/__tests__/GCSystem.test.ts
- src/rendering/renderers/shared/texture/RenderableGCSystem.ts
- src/scene/container/RenderGroup.ts
- src/scene/container/RenderGroupPipe.ts
- src/scene/container/RenderGroupSystem.ts
- src/scene/container/__tests__/RenderGroup.test.ts
- src/scene/container/container-mixins/collectRenderablesMixin.ts
- src/scene/container/container-mixins/getFastGlobalBoundsMixin.ts
- src/scene/container/utils/definedProps.ts
- src/scene/container/utils/updateRenderGroupTransforms.ts
- src/scene/layers/RenderLayer.ts
- src/scene/layers/__tests__/RenderLayer.test.ts
- src/scene/text/shared/AbstractTextSystem.ts
- src/ticker/Ticker.ts
- src/ticker/__tests__/Ticker.test.ts
- src/ticker/const.ts
- src/utils/browser/isMobile.ts
- src/utils/const.ts
- src/utils/index.ts
- src/utils/logging/logScene.ts
- src/utils/misc/Transform.ts
- src/utils/path.ts
- src/utils/pool/Pool.ts
- src/utils/pool/PoolGroup.ts
- src/utils/pool/__tests__/Pool.test.ts
- src/utils/sayHello.ts
- src/utils/types.ts
- tests/visual/scenes/mask/mask-out-of-viewport.scene.ts
- tests/visual/snapshots/mask-out-of-viewport-scene-ts-webgl1.png
- tests/visual/snapshots/mask-out-of-viewport-scene-ts-webgl2.png
- tests/visual/snapshots/mask-out-of-viewport-scene-ts-webgpu.png

</details>



This document explains the RenderGroup system, cache-as-texture functionality, and performance optimization strategies in PixiJS. RenderGroups serve as rendering optimization units that batch display objects together and can be cached as textures for improved performance. This system integrates closely with the FilterSystem to provide efficient visual effects processing.

For information about the Container hierarchy and basic display object management, see [Container](#4.1). For details about specific display object implementations, see [Display Objects](#4.2). For information about the core rendering pipeline, see [Rendering Pipeline](#3.1).

## RenderGroup Architecture

The `RenderGroup` class serves as the fundamental unit for organizing and optimizing rendering operations. Each RenderGroup manages a tree of display objects and generates instruction sets for efficient GPU rendering.

### Core RenderGroup Structure

```mermaid
classDiagram
    class RenderGroup {
        +root: Container
        +isCachedAsTexture: boolean
        +textureNeedsUpdate: boolean
        +texture?: Texture
        +instructionSet: InstructionSet
        +worldTransform: Matrix
        +renderGroupChildren: RenderGroup[]
        +enableCacheAsTexture(options)
        +disableCacheAsTexture()
        +updateCacheTexture()
    }

    class RenderGroupSystem {
        +render(options)
        -_updateCachedRenderGroups()
        -_updateRenderGroups()
    }

    class RenderGroupPipe {
        +addRenderGroup(renderGroup, instructionSet)
        +execute(renderGroup)
    }

    class InstructionSet {
        +renderPipes: RenderPipes
        +add(instruction)
        +reset()
    }

    RenderGroup --> InstructionSet : "holds"
    RenderGroupSystem --> RenderGroup : "manages"
    RenderGroupPipe --> RenderGroup : "processes"
    RenderGroup --> RenderGroup : "renderGroupChildren"
```

Sources: [src/scene/container/RenderGroup.ts:52-132](), [src/scene/container/RenderGroupSystem.ts:26-44](), [src/rendering/renderers/shared/instructions/InstructionSet.ts:1-50]()

### Hierarchical Organization

RenderGroups form a tree structure that mirrors the scene graph but provides optimization boundaries. Each `Container` can optionally create its own `RenderGroup`, breaking the rendering hierarchy into manageable chunks.

```mermaid
graph TD
    subgraph "Scene Graph Structure"
        A["Root Container"] --> B["Child Container<br/>(RenderGroup)"]
        A --> C["Child Container"]
        B --> D["Sprite"]
        B --> E["Graphics"]
        C --> F["Text"]
        C --> G["Mesh"]
    end

    subgraph "RenderGroup Hierarchy"
        RG1["RootRenderGroup<br/>instructionSet"] --> RG2["ChildRenderGroup<br/>instructionSet"]
        RG1 -.-> H["Direct Instructions<br/>Text, Mesh"]
        RG2 -.-> I["Batched Instructions<br/>Sprite, Graphics"]
    end

    A -.-> RG1
    B -.-> RG2
```

Sources: [src/scene/container/RenderGroup.ts:59-60](), [src/scene/container/RenderGroup.ts:134-153](), [src/scene/container/RenderGroup.ts:216-226]()

## Cache-as-Texture System

The cache-as-texture feature renders a `RenderGroup` to a texture once, then reuses that texture for subsequent frames. This provides significant performance benefits for complex, static content.

### Cache-as-Texture Configuration

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `antialias` | boolean | Enable texture antialiasing | `false` |
| `resolution` | number | Texture resolution multiplier | renderer resolution |
| `scaleMode` | SCALE_MODE | Texture scaling mode | `'linear'` |

Sources: [src/scene/container/RenderGroup.ts:19-43]()

### Cache-as-Texture Rendering Flow

```mermaid
flowchart TD
    A["Container.cacheAsTexture()"] --> B["RenderGroup.enableCacheAsTexture()"]
    B --> C["Set isCachedAsTexture = true"]
    C --> D["Set textureNeedsUpdate = true"]

    D --> E["Next Render Frame"]
    E --> F["RenderGroupSystem._updateCachedRenderGroups()"]
    F --> G{"textureNeedsUpdate?"}

    G -->|Yes| H["Calculate bounds via getLocalBounds()"]
    H --> I["TexturePool.getOptimalTexture()"]
    I --> J["Store in renderGroup.texture"]

    G -->|No| K["Skip texture update"]

    J --> L["RenderGroupPipe.execute()"]
    K --> L
    L --> M{"isCachedAsTexture?"}

    M -->|Yes| N["Render to texture"]
    M -->|No| O["Execute direct instructions"]
```

Sources: [src/scene/container/RenderGroup.ts:155-160](), [src/scene/container/RenderGroupSystem.ts:101-163](), [src/scene/container/RenderGroup.ts:172-184]()

## Performance Optimization Strategies

### Batching and Instruction Generation

RenderGroups optimize performance by generating efficient instruction sets that minimize state changes and enable batching of similar operations via `RenderPipes`.

```mermaid
flowchart TB
    subgraph "Optimization Pipeline"
        A["Container Tree"] --> B["validateRenderables()"]
        B --> C["updateRenderGroupTransforms()"]
        C --> D{"structureDidChange?"}

        D -->|Yes| E["Rebuild InstructionSet"]
        D -->|No| F["updateRenderable()"]

        E --> G["InstructionSet.reset()"]
        G --> H["Execute Instructions via executeInstructions()"]
    end
```

Sources: [src/scene/container/RenderGroupSystem.ts:180-194](), [src/scene/container/utils/updateRenderGroupTransforms.ts:16-59](), [src/scene/container/utils/executeInstructions.ts:1-21]()

### Update Tick Optimization

The system uses update ticks to avoid redundant transform calculations during the rendering lifecycle.

| Property | Purpose |
|----------|---------|
| `updateTick` | Incremental counter in `RenderGroup` to track processed containers |
| `container.updateTick` | Last tick when container was processed to skip duplicate work |
| `gcTick` | Garbage collection tracking tick for GPU resources |

Sources: [src/scene/container/RenderGroup.ts:69-70](), [src/scene/container/utils/updateRenderGroupTransforms.ts:22-44](), [src/scene/container/utils/updateRenderGroupTransforms.ts:110-111]()

### Memory Management

The system includes several memory optimization features:

- **Texture Pooling**: `TexturePool.getOptimalTexture()` reuses textures of similar dimensions to reduce allocation overhead.
- **Renderable GC**: `RenderableGCSystem` cleans up GPU resources that haven't been rendered for a specific duration (default 1 minute).
- **Instruction Reuse**: `InstructionSet` objects are reset and reused rather than recreated every frame.
- **Object Pooling**: The `BigPool` (from [src/utils/pool/PoolGroup.ts]()) is used to manage instances of frequently created objects like `AlphaMaskEffect` [src/rendering/mask/alpha/AlphaMaskPipe.ts:28-89]() and `BatchableSprite` [src/scene/container/RenderGroupPipe.ts:80](), reducing garbage collection overhead.

Sources: [src/scene/container/RenderGroupSystem.ts:143-148](), [src/rendering/renderers/shared/texture/RenderableGCSystem.ts:38-68](), [src/scene/container/RenderGroup.ts:78-79](), [src/utils/pool/Pool.ts:1-142](), [src/rendering/mask/alpha/AlphaMaskPipe.ts:202]()

## FilterSystem Integration

The `FilterSystem` manages the filter pipeline, applying visual effects to scene items. It uses a stack-based approach for nested filters and manages temporary textures via `TexturePool`.

### Filter System Data Flow

```mermaid
graph LR
    subgraph "Filter Execution"
        A["pushFilter()"] --> B["Calculate filter bounds"]
        B --> C["Get input texture from TexturePool"]
        C --> D["Apply filter shader"]
        D --> E["popFilter()"]
        E --> F["Return textures to pool"]
    end

    subgraph "Filter Classes"
        G["FilterSystem"]
        H["Filter"]
        I["FilterEffect"]
    end

    G --> I
    I --> H
```

Sources: [src/filters/FilterSystem.ts:155-200](), [src/filters/FilterSystem.ts:75-148](), [src/filters/FilterEffect.ts:1-36]()

### Optimization through filterArea

The `EffectsMixin` allows setting a `filterArea`. This is a performance optimization that defines a specific region for filter effects, avoiding expensive bounds calculations for the entire display object hierarchy every frame.

Sources: [src/scene/container/container-mixins/effectsMixin.ts:151-175]()

## Blend Mode Optimization

The `BlendModePipe` handles blend mode switching. It differentiates between standard blend modes (handled by GPU state) and advanced blend modes (handled via the `FilterSystem`).

| Blend Mode Type | Processing Method | Performance Impact |
|-----------------|-------------------|-------------------|
| Standard | Direct GPU blend mode via `State` | Minimal |
| Advanced | Wrapped in `FilterEffect` via `FilterSystem` | Higher, requires offscreen pass |

Sources: [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:38-50](), [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:143-146](), [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:180-191]()

### Advanced Blend Mode Pipeline

When an advanced blend mode is encountered, the `BlendModePipe` breaks the current batch and inserts a `FilterInstruction` to process the subsequent renderables through a specialized blend filter.

Sources: [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:148-178]()

---

# Page: Math and Geometry Primitives

# Math and Geometry Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/color/Color.ts
- src/color/__docs__/color.md
- src/color/__tests__/Color.test.ts
- src/math-extras/MathExtraMixins.d.ts
- src/math-extras/__tests__/Point.test.ts
- src/math-extras/init.ts
- src/math-extras/pointExtras.ts
- src/math-extras/rectangleExtras.ts
- src/math-extras/util.ts
- src/maths/__tests__/Circle.test.ts
- src/maths/__tests__/Ellipse.test.ts
- src/maths/__tests__/Matrix.test.ts
- src/maths/__tests__/ObservablePoint.test.ts
- src/maths/__tests__/RoundedRectangle.test.ts
- src/maths/__tests__/Transform.test.ts
- src/maths/__tests__/Triangle.test.ts
- src/maths/matrix/Matrix.ts
- src/maths/misc/const.ts
- src/maths/point/ObservablePoint.ts
- src/maths/point/Point.ts
- src/maths/shapes/Circle.ts
- src/maths/shapes/Ellipse.ts
- src/maths/shapes/Polygon.ts
- src/maths/shapes/Rectangle.ts
- src/maths/shapes/RoundedRectangle.ts
- src/maths/shapes/ShapePrimitive.ts
- src/maths/shapes/Triangle.ts
- src/scene/container/__tests__/getLocalBounds.test.ts
- src/scene/graphics/__tests__/Graphics.Bounds.test.ts
- src/scene/graphics/shared/utils/getMaxMiterRatio.ts
- src/scene/sprite-nine-slice/init.ts

</details>



This page details the mathematical and geometric primitive classes available in PixiJS. These classes are fundamental for defining positions, transformations, and shapes within the PixiJS scene graph, enabling operations like hit testing, bounds calculation, and complex geometric manipulations.

## Point and ObservablePoint

PixiJS provides two primary classes for representing 2D coordinates: `Point` and `ObservablePoint`. Both store `x` and `y` coordinates, but `ObservablePoint` adds a mechanism to notify an observer when its values change.

### Point

The `Point` class [src/maths/point/Point.ts:38-218]() represents a static location in a two-dimensional coordinate system. It is a simple data structure with `x` and `y` properties.

**Key Features:**
*   **Properties**: `x` [src/maths/point/Point.ts:52-52]() and `y` [src/maths/point/Point.63-63]() store the coordinates.
*   **Constructor**: `new Point(x, y)` [src/maths/point/Point.ts:72-75]() initializes the point.
*   **Cloning**: The `clone()` method [src/maths/point/Point.ts:103-106]() creates a new `Point` instance with the same coordinates.
*   **Copying**:
    *   `copyFrom(p: PointData)` [src/maths/point/Point.ts:131-136]() copies the `x` and `y` values from another `PointData` object into the current `Point`.
    *   `copyTo<T extends PointLike>(p: T)` [src/maths/point/Point.ts:152-157]() copies the current `Point`'s `x` and `y` values to another `PointLike` object.
*   **Equality**: The `equals(p: PointData)` method [src/maths/point/Point.ts:183-186]() checks if another `PointData` object has the same `x` and `y` values.
*   **Setting Values**: The `set(x, y)` method [src/maths/point/Point.ts:212-217]() updates the `x` and `y` coordinates. If `y` is omitted, it defaults to `x`.

```mermaid
classDiagram
    direction LR
    class Point {
        +x: number
        +y: number
        +constructor(x, y)
        +clone(): Point
        +copyFrom(p: PointData): this
        +copyTo(p: T): T
        +equals(p: PointData): boolean
        +set(x, y): this
    }
    class PointData {
        +x: number
        +y: number
    }
    class PointLike {
        +x: number
        +y: number
        +set(x, y): this
    }
    Point --|> PointLike
    PointData <|-- PointLike : "implements"
```
**Diagram: Point Class Structure**

Sources:
*   [src/maths/point/Point.ts:38-218]()

### ObservablePoint

The `ObservablePoint` class [src/maths/point/ObservablePoint.ts:73-302]() extends the concept of a `Point` by adding an observer pattern. It notifies a registered `Observer` whenever its `x` or `y` coordinates change. This is particularly useful for automatically triggering updates in other parts of the system that depend on a point's position.

**Key Features:**
*   **Observer**: It requires an `Observer<ObservablePoint>` [src/maths/point/ObservablePoint.ts:37-45]() instance in its constructor, which has an `_onUpdate` method [src/maths/point/ObservablePoint.ts:44-44]() called on changes.
*   **Properties**: `_x` [src/maths/point/ObservablePoint.ts:76-76]() and `_y` [src/maths/point/ObservablePoint.ts:78-78]() store the coordinates internally. The public `x` and `y` properties are getters/setters that trigger the observer.
*   **Constructor**: `new ObservablePoint(observer, x, y)` [src/maths/point/ObservablePoint.ts:89-94]() initializes the point and registers the observer.
*   **Cloning**: `clone(observer?: Observer<ObservablePoint>)` [src/maths/point/ObservablePoint.ts:119-121]() creates a new `ObservablePoint`, optionally with a new observer.
*   **Setting Values**: The `set(x, y)` method [src/maths/point/ObservablePoint.ts:143-153]() updates coordinates and calls `_observer._onUpdate(this)` [src/maths/point/ObservablePoint.ts:149-149]() if values have changed.
*   **Copying**:
    *   `copyFrom(p: PointData)` [src/maths/point/ObservablePoint.ts:178-188]() copies values from `p` and triggers `_onUpdate` if changes occur.
    *   `copyTo<T extends PointLike>(p: T)` [src/maths/point/ObservablePoint.ts:204-208]() copies values to `p`, which in turn calls `p.set(this._x, this._y)` [src/maths/point/ObservablePoint.ts:206-206]().

```mermaid
classDiagram
    direction LR
    class ObservablePoint {
        -_x: number
        -_y: number
        -readonly _observer: Observer<ObservablePoint>
        +constructor(observer, x, y)
        +clone(observer?): ObservablePoint
        +set(x, y): this
        +copyFrom(p: PointData): this
        +copyTo(p: T): T
        +x: number
        +y: number
    }
    class Observer {
        +_onUpdate(point?): void
    }
    class PointData {
        +x: number
        +y: number
    }
    class PointLike {
        +x: number
        +y: number
        +set(x, y): this
    }
    ObservablePoint --|> PointLike
    ObservablePoint o-- Observer : "notifies"
    PointData <|-- PointLike : "implements"
```
**Diagram: ObservablePoint Class Structure**

Sources:
*   [src/maths/point/ObservablePoint.ts:73-302]()

## Matrix

The `Matrix` class [src/maths/matrix/Matrix.ts:62-1014]() represents a 3x3 transformation matrix used for 2D transformations like translation, rotation, scaling, and skewing. It is fundamental for managing the position, orientation, and size of display objects within the scene graph.

**Key Features:**
*   **Components**: Stores `a`, `b`, `c`, `d`, `tx`, `ty` [src/maths/matrix/Matrix.ts:68-98]() which correspond to the elements of a 3x3 matrix:
    ```
    | a  c  tx |
    | b  d  ty |
    | 0  0  1  |
    ```
*   **Constructor**: `new Matrix(a, b, c, d, tx, ty)` [src/maths/matrix/Matrix.ts:116-124]() initializes the matrix, defaulting to an identity matrix.
*   **Initialization**:
    *   `fromArray(array: number[])` [src/maths/matrix/Matrix.ts:159-167]() sets matrix components from a flat array.
    *   `set(a, b, c, d, tx, ty)` [src/maths/matrix/Matrix.ts:193-202]() directly sets all components.
    *   `identity()` [src/maths/matrix/Matrix.ts:251-258]() resets the matrix to an identity matrix.
*   **Transformations**:
    *   `translate(x, y)` [src/maths/matrix/Matrix.ts:300-307]() applies a translation.
    *   `scale(x, y)` [src/maths/matrix/Matrix.ts:320-327]() applies a scaling.
    *   `rotate(angle)` [src/maths/matrix/Matrix.ts:340-350]() applies a rotation.
    *   `skew(skewX, skewY)` [src/maths/matrix/Matrix.ts:363-374]() applies a skew.
*   **Concatenation**:
    *   `append(matrix)` [src/maths/matrix/Matrix.ts:387-400]() multiplies this matrix by another matrix (this * matrix).
    *   `prepend(matrix)` [src/maths/matrix/Matrix.ts:413-426]() multiplies another matrix by this matrix (matrix * this).
*   **Point Transformation**:
    *   `apply(pos, newPos?)` [src/maths/matrix/Matrix.ts:439-448]() transforms a point by this matrix.
    *   `applyInverse(pos, newPos?)` [src/maths/matrix/Matrix.ts:461-470]() transforms a point by the inverse of this matrix.
*   **Decomposition**: `decompose(transform)` [src/maths/matrix/Matrix.ts:500-549]() extracts position, scale, skew, and rotation from the matrix into a `TransformableObject`.
*   **Inversion**: `invert()` [src/maths/matrix/Matrix.ts:562-580]() calculates the inverse of the matrix.
*   **Cloning**: `clone()` [src/maths/matrix/Matrix.ts:593-596]() creates a new `Matrix` instance with the same values.

```mermaid
classDiagram
    direction LR
    class Matrix {
        +a: number
        +b: number
        +c: number
        +d: number
        +tx: number
        +ty: number
        +array: Float32Array | null
        +constructor(a, b, c, d, tx, ty)
        +fromArray(array: number[]): void
        +set(a, b, c, d, tx, ty): this
        +toArray(transpose?, out?): Float32Array
        +identity(): this
        +translate(x, y): this
        +scale(x, y): this
        +rotate(angle): this
        +skew(skewX, skewY): this
        +append(matrix): this
        +prepend(matrix): this
        +apply(pos, newPos?): PointData
        +applyInverse(pos, newPos?): PointData
        +decompose(transform): this
        +invert(): this
        +clone(): Matrix
    }
    class TransformableObject {
        +position: PointData
        +scale: PointData
        +pivot: PointData
        +skew: PointData
        +rotation: number
    }
    Matrix ..> PointData : "uses"
    Matrix ..> TransformableObject : "decomposes to"
```
**Diagram: Matrix Class Structure**

Sources:
*   [src/maths/matrix/Matrix.ts:62-1014]()

## Shape Primitives

PixiJS provides several classes to define common geometric shapes, which are often used for hit areas, drawing, and collision detection. All shape primitives implement the `ShapePrimitive` interface [src/maths/shapes/ShapePrimitive.ts]().

### Rectangle

The `Rectangle` class [src/maths/shapes/Rectangle.ts:44-847]() represents an axis-aligned rectangular area.

**Key Features:**
*   **Properties**: `x`, `y`, `width`, `height` [src/maths/shapes/Rectangle.ts:75-111]() define its position (top-left corner) and dimensions.
*   **Edges**: `left` [src/maths/shapes/Rectangle.ts:148-151](), `right` [src/maths/shapes/Rectangle.ts:174-177](), `top` [src/maths/shapes/Rectangle.ts:200-203](), `bottom` [src/maths/shapes/Rectangle.ts:225-228]() provide convenient access to its boundaries.
*   **Constructor**: `new Rectangle(x, y, width, height)` [src/maths/shapes/Rectangle.ts:119-124]() initializes the rectangle.
*   **Cloning**: `clone()` [src/maths/shapes/Rectangle.ts:241-244]() creates a new `Rectangle` instance.
*   **Copying**: `copyFrom(rectangle)` [src/maths/shapes/Rectangle.ts:260-265]() and `copyTo(rectangle)` [src/maths/shapes/Rectangle.ts:281-286]() facilitate copying values between rectangles.
*   **Containment**:
    *   `contains(x, y)` [src/maths/shapes/Rectangle.ts:302-305]() checks if a point is inside.
    *   `containsRect(rect)` [src/maths/shapes/Rectangle.ts:321-324]() checks if another rectangle is fully contained.
    *   `strokeContains(x, y, strokeWidth, alignment)` [src/maths/shapes/Rectangle.ts:340-343]() checks if a point is within the rectangle's stroke.
*   **Intersection**: `intersects(rect)` [src/maths/shapes/Rectangle.ts:356-360]() checks for overlap with another rectangle.
*   **Padding**: `pad(paddingX, paddingY)` [src/maths/shapes/Rectangle.ts:373-380]() expands the rectangle by a given padding.
*   **Merging**: `enlarge(rect)` [src/maths/shapes/Rectangle.ts:393-406]() expands this rectangle to include another rectangle.
*   **Type**: `type` property is `'rectangle'` [src/maths/shapes/Rectangle.ts:63-63]().

Sources:
*   [src/maths/shapes/Rectangle.ts:44-847]()

### RoundedRectangle

The `RoundedRectangle` class [src/maths/shapes/RoundedRectangle.ts:45-410]() is an extension of `Rectangle` with rounded corners.

**Key Features:**
*   **Properties**: Inherits `x`, `y`, `width`, `height` and adds `radius` [src/maths/shapes/RoundedRectangle.ts:115-115]() for corner curvature.
*   **Constructor**: `new RoundedRectangle(x, y, width, height, radius)` [src/maths/shapes/RoundedRectangle.ts:143-149]() initializes the rounded rectangle.
*   **Bounds**: `getBounds(out?)` [src/maths/shapes/RoundedRectangle.ts:173-182]() returns a standard `Rectangle` representing its bounding box (ignoring corner radius).
*   **Cloning**: `clone()` [src/maths/shapes/RoundedRectangle.ts:206-209]() creates a new `RoundedRectangle` instance.
*   **Copying**: `copyFrom(rectangle)` [src/maths/shapes/RoundedRectangle.ts:220-223]() and `copyTo(rectangle)` [src/maths/shapes/RoundedRectangle.ts:234-237]() copy values.
*   **Containment**: `contains(x, y)` [src/maths/shapes/RoundedRectangle.ts:250-253]() checks if a point is inside, considering the rounded corners.
*   **Stroke Containment**: `strokeContains(x, y, strokeWidth, alignment)` [src/maths/shapes/RoundedRectangle.ts:300-303]() checks if a point is within the stroke of the rounded rectangle.
*   **Type**: `type` property is `'roundedRectangle'` [src/maths/shapes/RoundedRectangle.ts:134-134]().

Sources:
*   [src/maths/shapes/RoundedRectangle.ts:45-410]()

### Circle

The `Circle` class [src/maths/shapes/Circle.ts:28-292]() represents a circular area.

**Key Features:**
*   **Properties**: `x`, `y` (center coordinates) and `radius` [src/maths/shapes/Circle.ts:42-66]().
*   **Constructor**: `new Circle(x, y, radius)` [src/maths/shapes/Circle.ts:77-81]() initializes the circle.
*   **Cloning**: `clone()` [src/maths/shapes/Circle.ts:94-97]() creates a new `Circle` instance.
*   **Copying**: `copyFrom(circle)` [src/maths/shapes/Circle.ts:108-111]() and `copyTo(circle)` [src/maths/shapes/Circle.ts:122-125]() copy values.
*   **Containment**: `contains(x, y)` [src/maths/shapes/Circle.ts:138-141]() checks if a point is inside.
*   **Stroke Containment**: `strokeContains(x, y, strokeWidth, alignment)` [src/maths/shapes/Circle.ts:160-163]() checks if a point is within the circle's stroke.
*   **Bounds**: `getBounds(out?)` [src/maths/shapes/Circle.ts:200-203]() returns a `Rectangle` representing its bounding box.
*   **Type**: `type` property is `'circle'` [src/maths/shapes/Circle.ts:75-75]().

Sources:
*   [src/maths/shapes/Circle.ts:28-292]()

### Ellipse

The `Ellipse` class [src/maths/shapes/Ellipse.ts:30-325]() represents an elliptical area.

**Key Features:**
*   **Properties**: `x`, `y` (center coordinates), `halfWidth`, `halfHeight` [src/maths/shapes/Ellipse.ts:42-78]() (half the total width and height).
*   **Constructor**: `new Ellipse(x, y, halfWidth, halfHeight)` [src/maths/shapes/Ellipse.ts:105-110]() initializes the ellipse.
*   **Cloning**: `clone()` [src/maths/shapes/Ellipse.ts:134-137]() creates a new `Ellipse` instance.
*   **Copying**: `copyFrom(ellipse)` [src/maths/shapes/Ellipse.ts:218-221]() and `copyTo(ellipse)` [src/maths/shapes/Ellipse.ts:232-235]() copy values.
*   **Containment**: `contains(x, y)` [src/maths/shapes/Ellipse.ts:158-173]() checks if a point is inside using the ellipse equation.
*   **Stroke Containment**: `strokeContains(x, y, strokeWidth, alignment)` [src/maths/shapes/Ellipse.ts:201-204]() checks if a point is within the ellipse's stroke.
*   **Bounds**: `getBounds(out?)` [src/maths/shapes/Ellipse.ts:252-255]() returns a `Rectangle` representing its bounding box.
*   **Type**: `type` property is `'ellipse'` [src/maths/shapes/Ellipse.ts:97-97]().

Sources:
*   [src/maths/shapes/Ellipse.ts:30-325]()

### Polygon

The `Polygon` class [src/maths/shapes/Polygon.ts:45-556]() defines a shape using an array of points, forming a closed or open path.

**Key Features:**
*   **Properties**: `points` [src/maths/shapes/Polygon.ts:65-65]() (a flat array of `[x1, y1, x2, y2, ...]`) and `closePath` [src/maths/shapes/Polygon.ts:86-86]() (boolean indicating if the path is closed).
*   **Constructor**: `new Polygon(points)` [src/maths/shapes/Polygon.ts:117-136]() accepts an array of `PointData` or numbers, or a variable list of points/coordinates.
*   **Winding**: `isClockwise()` [src/maths/shapes/Polygon.ts:162-179]() determines if the polygon's points are arranged clockwise.
*   **Containment**:
    *   `contains(x, y)` [src/maths/shapes/Polygon.ts:209-212]() checks if a point is inside the polygon.
    *   `containsPolygon(polygon)` [src/maths/shapes/Polygon.ts:198-198]() checks if another polygon is fully contained within this one.
*   **Stroke Containment**: `strokeContains(x, y, strokeWidth, alignment)` [src/maths/shapes/Polygon.ts:240-243]() checks if a point is within the polygon's stroke.
*   **Bounds**: `getBounds(out?)` [src/maths/shapes/Polygon.ts:270-273]() returns a `Rectangle` representing its bounding box.
*   **Cloning**: `clone()` [src/maths/shapes/Polygon.ts:300-303]() creates a new `Polygon` instance.
*   **Copying**: `copyFrom(polygon)` [src/maths/shapes/Polygon.ts:314-317]() and `copyTo(polygon)` [src/maths/shapes/Polygon.ts:328-331]() copy values.
*   **Type**: `type` property is `'polygon'` [src/maths/shapes/Polygon.ts:106-106]().

Sources:
*   [src/maths/shapes/Polygon.ts:45-556]()

### Triangle

The `Triangle` class [src/maths/shapes/Triangle.ts:29-340]() defines a triangular shape using three points.

**Key Features:**
*   **Properties**: `x`, `y`, `x2`, `y2`, `x3`, `y3` [src/maths/shapes/Triangle.ts:60-122]() define the coordinates of its three vertices.
*   **Constructor**: `new Triangle(x, y, x2, y2, x3, y3)` [src/maths/shapes/Triangle.ts:132-139]() initializes the triangle.
*   **Cloning**: `clone()` [src/maths/shapes/Triangle.ts:208-211]() creates a new `Triangle` instance.
*   **Copying**: `copyFrom(triangle)` [src/maths/shapes/Triangle.ts:222-225]() and `copyTo(triangle)` [src/maths/shapes/Triangle.ts:236-239]() copy values.
*   **Containment**: `contains(x, y)` [src/maths/shapes/Triangle.ts:159-169]() checks if a point is inside using barycentric coordinates.
*   **Stroke Containment**: `strokeContains(pointX, pointY, strokeWidth, alignment)` [src/maths/shapes/Triangle.ts:192-195]() checks if a point is within the triangle's stroke.
*   **Bounds**: `getBounds(out?)` [src/maths/shapes/Triangle.ts:256-259]() returns a `Rectangle` representing its bounding box.
*   **Type**: `type` property is `'triangle'` [src/maths/shapes/Triangle.ts:48-48]().

Sources:
*   [src/maths/shapes/Triangle.ts:29-340]()

## Color

The `Color` class [src/color/Color.ts:164-1194]() is a utility for managing and manipulating colors in various formats. It leverages the `@pixi/colord` library for robust color parsing and conversion.

**Key Features:**
*   **ColorSource**: Supports a wide range of input formats for color definition, including CSS color names, hex values (e.g., `#ff0000`, `0xff0000`), RGB/RGBA objects and strings, HSL/HSVA objects and strings, and number arrays [src/color/Color.ts:87-101]().
*   **Constructor**: `new Color(value)` [src/color/Color.ts:209-212]() creates a new `Color` instance from a `ColorSource`.
*   **Static Shared Instance**: `Color.shared` [src/color/Color.ts:167-196]() provides a mutable singleton `Color` object for one-off operations to avoid unnecessary allocations.
*   **Value Setting**: `setValue(value)` [src/color/Color.ts:225-228]() updates the color from a `ColorSource`.
*   **Component Access**: Provides getters and setters for `red`, `green`, `blue`, `alpha` [src/color/Color.ts:241-300]() (normalized 0-1).
*   **Format Conversion**:
    *   `toHex()` [src/color/Color.ts:313-316]() returns the color as a hex string (e.g., `#RRGGBB`).
    *   `toHexa()` [src/color/Color.ts:329-332]() returns the color as a hex string with alpha (e.g., `#RRGGBBAA`).
    *   `toNumber()` [src/color/Color.ts:345-348]() returns the color as a 24-bit integer (0xRRGGBB).
    *   `toRgbString()` [src/color/Color.ts:361-364]() returns the color as an `rgb()` or `rgba()` CSS string.
    *   `toRgbArray()` [src/color/Color.ts:377-380]() returns the color as an `[r, g, b]` array (0-1).
    *   `toArray(out?)` [src/color/Color.ts:393-400]() returns the color as an `[r, g, b, a]` array (0-1).
    *   `toHslaArray()` [src/color/Color.ts:413-416]() returns the color as an `[h, s, l, a]` array (0-1).
    *   `toHsvaArray()` [src/color/Color.ts:429-432]() returns the color as an `[h, s, v, a]` array (0-1).
*   **Color Manipulation**:
    *   `setAlpha(alpha)` [src/color/Color.ts:445-448]() sets the alpha component.
    *   `premultiply(alpha, out?)` [src/color/Color.ts:461-470]() premultiplies the RGB components by a given alpha.
    *   `multiply(color, out?)` [src/color/Color.ts:483-492]() multiplies this color's RGB components by another color's RGB components.
    *   `setBrightness(value)` [src/color/Color.ts:505-508]() sets the brightness (value) of the color.
    *   `setHue(value)` [src/color/Color.ts:521-524]() sets the hue of the color.
    *   `setSaturation(value)` [src/color/Color.ts:537-540]() sets the saturation of the color.
    *   `setLightness(value)` [src/color/Color.ts:553-556]() sets the lightness of the color.
    *   `setLuminance(value)` [src/color/Color.ts:569-572]() sets the luminance of the color.
    *   `setTint(value)` [src/color/Color.ts:585-588]() applies a tint color.
    *   `setDarkness(value)` [src/color/Color.ts:601-604]() sets the darkness of the color.
    *   `setWhiteness(value)` [src/color/Color.ts:617-620]() sets the whiteness of the color.
    *   `setBlackness(value)` [src/color/Color.ts:633-636]() sets the blackness of the color.
    *   `setGrayscale(value)` [src/color/Color.ts:649-652]() sets the grayscale value of the color.
    *   `setInvert(value)` [src/color/Color.ts:665-668]() inverts the color.
    *   `setMix(color, value)` [src/color/Color.ts:681-684]() mixes this color with another.
    *   `setSaturate(value)` [src/color/Color.ts:697-700]() saturates the color.
    *   `setDesaturate(value)` [src/color/Color.ts:713-716]() desaturates the color.
    *   `setLighten(value)` [src/color/Color.ts:729-732]() lightens the color.
    *   `setDarken(value)` [src/color/Color.ts:745-748]() darkens the color.
    *   `setFade(value)` [src/color/Color.ts:761-764]() fades the color (adjusts alpha).
    *   `setSpin(value)` [src/color/Color.ts:777-780]() spins the hue of the color.
    *   `setComplement()` [src/color/Color.ts:793-796]() sets the color to its complement.
    *   `setAnalogous(value)` [src/color/Color.ts:809-812]() sets the color to an analogous color.
    *   `setMonochromatic(value)` [src/color/Color.ts:825-828]() sets the color to a monochromatic shade.
    *   `setTriadic()` [src/color/Color.ts:841-844]() sets the color to a triadic color.
    *   `setTetradic()` [src/color/Color.ts:857-860]() sets the color to a tetradic color.
*   **Cloning**: `clone()` [src/color/Color.ts:873-876]() creates a new `Color` instance with the same value.
*   **Copying**: `copyFrom(color)` [src/color/Color.ts:887-890]() and `copyTo(color)` [src/color/Color.ts:901-904]() copy values between `Color` instances.
*   **Equality**: `equals(color)` [src/color/Color.ts:915-918]() checks if two `Color` instances represent the same color.

Sources:
*   [src/color/Color.ts:164-1194]()

## Math Extras

The `math-extras` module [src/math-extras/util.ts:1-141]() provides additional mathematical utilities and extends existing PixiJS math classes with more advanced functionalities.

**Key Features:**
*   **Floating Point Comparison**: `floatEqual(a, b, epsilon)` [src/math-extras/util.ts:22-32]() compares two floating-point numbers for approximate equality using an epsilon value.
*   **Line/Segment Intersection**:
    *   `lineIntersection(aStart, aEnd, bStart, bEnd, outPoint?)` [src/math-extras/util.ts:115-119]() computes the intersection point of two unbounded lines.
    *   `segmentIntersection(aStart, aEnd, bStart, bEnd, outPoint?)` [src/math-extras/util.ts:137-141]() computes the intersection point of two line segments, returning `NaN` if they don't intersect within their bounds.
*   **Point Extensions**: The `Point` class is extended with methods for vector math [src/math-extras/pointExtras.ts:6-130]():
    *   `add(other, outPoint?)`: Vector addition.
    *   `subtract(other, outPoint?)`: Vector subtraction.
    *   `multiply(other, outPoint?)`: Component-wise multiplication.
    *   `multiplyScalar(scalar, outPoint?)`: Scalar multiplication.
    *   `dot(other)`: Dot product.
    *   `cross(other)`: Cross product (returns scalar Z component for 2D vectors).
    *   `normalize(outPoint?)`: Normalizes the vector to unit length.
    *   `magnitude()`: Returns the length of the vector.
    *   `magnitudeSquared()`: Returns the squared length of the vector.
    *   `project(onto, outPoint?)`: Projects this vector onto another vector.
    *   `reflect(normal, outPoint?)`: Reflects this vector across a normal vector.
    *   `rotate(radians, outPoint?)`: Rotates the vector by a given angle.
*   **Rectangle Extensions**: The `Rectangle` class is extended with methods for additional geometric operations [src/math-extras/rectangleExtras.ts:6-82]():
    *   `getCenter(outPoint?)`: Returns the center point of the rectangle.
    *   `getCorner(corner, outPoint?)`: Returns the coordinates of a specific corner (TOP_LEFT, TOP_RIGHT, BOTTOM_LEFT, BOTTOM_RIGHT).
    *   `getCircumference()`: Returns the circumference of the rectangle.
    *   `getArea()`: Returns the area of the rectangle.
    *   `getAspectRatio()`: Returns the aspect ratio (width / height).
    *   `getDiagonal()`: Returns the length of the diagonal.
    *   `getPerimeter()`: Returns the perimeter of the rectangle.
    *   `getIntersection(rect, out?)`: Returns the intersection rectangle with another rectangle.
    *   `getUnion(rect, out?)`: Returns the smallest rectangle that contains both this and another rectangle.

Sources:
*   [src/math-extras/util.ts:1-141]()
*   [src/math-extras/pointExtras.ts:6-130]()
*   [src/math-extras/rectangleExtras.ts:6-82]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/rendering/renderers/gl/GlBackBufferSystem.ts
- src/rendering/renderers/gl/WebGLRenderer.ts
- src/rendering/renderers/gl/context/GlContextSystem.ts
- src/rendering/renderers/gpu/WebGPURenderer.ts
- src/rendering/renderers/shared/system/AbstractRenderer.ts
- src/rendering/renderers/shared/system/SharedSystems.ts
- tests/visual/scenes/compressed-textures/restore-context.scene.ts

</details>



The Rendering System forms the core foundation of PixiJS's graphics rendering capabilities. It provides an abstracted, system-based architecture that supports multiple rendering backends (WebGL and WebGPU) while managing GPU resources, render targets, and the rendering pipeline. This system handles the low-level details of interfacing with graphics APIs, context management, and coordinating the various subsystems required for efficient 2D graphics rendering.

For information about the batching and optimization of rendering commands, see [Batching System](#5.2). For details about render pipes that process different display object types, see [Render Pipes](#5.3). For texture management and GPU resource handling, see [Texture System](#6). For low-level resource management like buffers and uniform groups, see [Resource Management](#5.4).

## Architecture Overview

The Rendering System is built around the `AbstractRenderer` base class which provides a plugin-based architecture where functionality is distributed across specialized systems. Each renderer is composed of multiple systems that handle specific aspects of rendering, from context management to resource handling.

### Renderer Class Hierarchy

The following diagram illustrates the relationship between the base renderer and its concrete implementations.

Title: Renderer Class Hierarchy
```mermaid
classDiagram
    class AbstractRenderer {
        <<abstract>>
        +type: number
        +name: string
        +runners: Runners
        +renderPipes: PIPES
        +render(options: RenderOptions)
        +resize(width, height, resolution)
        +clear(options: ClearOptions)
        +init(options)
        +destroy(options)
    }
    
    class WebGLRenderer {
        +gl: GlRenderingContext
        +constructor()
    }
    
    class WebGPURenderer {
        +gpu: GPU
        +constructor()
    }
    
    AbstractRenderer <|-- WebGLRenderer
    AbstractRenderer <|-- WebGPURenderer
    
    class RendererConfig {
        +type: number
        +name: string
        +systems: SystemConstructor[]
        +renderPipes: PipeConstructor[]
        +renderPipeAdaptors: any[]
    }
    
    AbstractRenderer --> RendererConfig
```

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:158-164](), [src/rendering/renderers/gl/WebGLRenderer.ts:93-95](), [src/rendering/renderers/gpu/WebGPURenderer.ts:95-97](), [src/rendering/renderers/shared/system/AbstractRenderer.ts:49-59]()

### System-Based Architecture

The renderer delegates functionality to specialized systems that implement the `System` interface. These systems are automatically registered and managed through the renderer's lifecycle via the `extensions` manager.

Title: System Registration and Organization
```mermaid
graph TB
    subgraph "AbstractRenderer"
        SystemRunner["SystemRunner"]
        SystemsHash["_systemsHash"]
        RenderPipes["renderPipes"]
    end
    
    subgraph "SharedSystems"
        ViewSystem["ViewSystem"]
        BackgroundSystem["BackgroundSystem"]
        HelloSystem["HelloSystem"]
        GenerateTextureSystem["GenerateTextureSystem"]
    end
    
    subgraph "DefaultWebGLSystems"
        GlContextSystem["GlContextSystem"]
        GlBufferSystem["GlBufferSystem"]
        GlTextureSystem["GlTextureSystem"]
        GlRenderTargetSystem["GlRenderTargetSystem"]
        GlShaderSystem["GlShaderSystem"]
        GlStateSystem["GlStateSystem"]
        GlBackBufferSystem["GlBackBufferSystem"]
    end
    
    subgraph "DefaultWebGPUSystems"
        GpuDeviceSystem["GpuDeviceSystem"]
        GpuBufferSystem["GpuBufferSystem"]
        GpuTextureSystem["GpuTextureSystem"]
        GpuRenderTargetSystem["GpuRenderTargetSystem"]
        GpuShaderSystem["GpuShaderSystem"]
        PipelineSystem["PipelineSystem"]
        GpuEncoderSystem["GpuEncoderSystem"]
    end
    
    SystemRunner --> ViewSystem
    SystemRunner --> BackgroundSystem
    SystemRunner --> HelloSystem
    
    SystemRunner --> GlContextSystem
    SystemRunner --> GlBufferSystem
    SystemRunner --> GlRenderTargetSystem
    
    SystemRunner --> GpuDeviceSystem
    SystemRunner --> GpuBufferSystem
    SystemRunner --> PipelineSystem
```

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:472-512](), [src/rendering/renderers/gl/WebGLRenderer.ts:31-47](), [src/rendering/renderers/gpu/WebGPURenderer.ts:30-45](), [src/rendering/renderers/shared/system/SharedSystems.ts:29-42]()

## Renderer Implementations

### AbstractRenderer

The `AbstractRenderer` class provides the foundation for all renderer implementations. It manages the system lifecycle through `SystemRunner` instances, handles rendering operations, and provides a unified interface for both WebGL and WebGPU backends.

Key responsibilities include:
- **System Lifecycle**: Managing `init`, `destroy`, and `contextChange` runners [src/rendering/renderers/shared/system/AbstractRenderer.ts:138-149]().
- **Rendering Pipeline**: The `render` method coordinates with `RenderGroup` and `RenderPipe` systems to draw containers [src/rendering/renderers/shared/system/AbstractRenderer.ts:282-343]().
- **Viewport Management**: Resizing the screen and view via the `ViewSystem` [src/rendering/renderers/shared/system/AbstractRenderer.ts:351-361]().

### WebGL & WebGPU Renderers

PixiJS provides two primary concrete renderers. For deep technical details on their implementation, see [WebGL & WebGPU Renderers](#5.1).

| Renderer | API Backend | Core System Focus |
|--------|---------|---------|
| `WebGLRenderer` | WebGL 2 (Primary) / WebGL 1 | State management, Framebuffer binding, Shader compilation [src/rendering/renderers/gl/WebGLRenderer.ts:129-143](). |
| `WebGPURenderer` | WebGPU | Pipeline caching, Command Encoders, Bind Groups [src/rendering/renderers/gpu/WebGPURenderer.ts:128-141](). |

Sources: [src/rendering/renderers/gl/WebGLRenderer.ts:98-143](), [src/rendering/renderers/gpu/WebGPURenderer.ts:100-141]()

## Core Rendering Systems

### View System

The `ViewSystem` manages the main canvas element attached to the DOM. It handles canvas creation, resizing, and maintains the `screen` rectangle.

- **Canvas Management**: Creates a canvas via `DOMAdapter` if none is provided [src/rendering/renderers/shared/view/ViewSystem.ts:176]().
- **Resolution**: Handles high-DPI scaling through `resolution` and `autoDensity` [src/rendering/renderers/shared/view/ViewSystem.ts:119-153]().
- **Root RenderTarget**: Maintains the primary `RenderTarget` that wraps the canvas texture [src/rendering/renderers/shared/view/ViewSystem.ts:179-183]().

Sources: [src/rendering/renderers/shared/view/ViewSystem.ts:71-187]()

### Render Target System

The `RenderTargetSystem` manages where the GPU draws pixels. It supports rendering to the screen (canvas) or to textures (Render-to-Texture).

- **Abstraction**: Uses `RenderTargetAdaptor` to bridge WebGL (`GlRenderTargetAdaptor`) and WebGPU (`GpuRenderTargetAdaptor`) implementations [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:62-173]().
- **State**: Manages the `viewport`, `clearColor`, and `mipLevel` for the current render pass [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:84-113]().
- **MRT**: Supports Multiple Render Targets where one draw call outputs to several textures [src/rendering/renderers/gl/renderTarget/GlRenderTargetAdaptor.ts:47-51]().

Sources: [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:176-210](), [src/rendering/renderers/gl/renderTarget/GlRenderTargetAdaptor.ts:20-51](), [src/rendering/renderers/gpu/renderTarget/GpuRenderTargetAdaptor.ts:20-101]()

### Pipeline & State Systems

In WebGPU, the `PipelineSystem` manages the creation and caching of `GPURenderPipeline` objects. It uses a multi-tiered hashing strategy to avoid expensive pipeline recreation [src/rendering/renderers/gpu/pipeline/PipelineSystem.ts:71-85]().

In WebGL, the `GlStateSystem` manages the global state of the WebGL context, such as blend modes, depth testing, and face culling.

Sources: [src/rendering/renderers/gpu/pipeline/PipelineSystem.ts:86-174](), [src/rendering/renderers/gl/state/GlStateSystem.ts:20-50]()

### Back Buffer System (WebGL)

The `GlBackBufferSystem` is a specialized WebGL system that renders the scene to an internal texture before presenting it to the screen. This is required for advanced blend modes and certain post-processing effects where reading from the screen is necessary [src/rendering/renderers/gl/GlBackBufferSystem.ts:43-57](). The system uses a "big triangle" geometry to draw the back buffer texture to the target [src/rendering/renderers/gl/GlBackBufferSystem.ts:14-22]().

Sources: [src/rendering/renderers/gl/GlBackBufferSystem.ts:58-184](), [src/rendering/renderers/gl/GlBackBufferSystem.ts:14-22]()

## System Coordination

The renderer uses `SystemRunner` to broadcast events across all registered systems.

Title: Renderer Lifecycle Events
| Runner | Code Entity | Description |
|--------|-------------|-------------|
| `init` | `System.init` | Called when the renderer is initialized. |
| `contextChange` | `System.contextChange` | Called when the GPU context is created or restored. |
| `renderStart` | `System.renderStart` | Called at the beginning of `renderer.render()`. |
| `renderEnd` | `System.renderEnd` | Called at the end of `renderer.render()`. |
| `destroy` | `System.destroy` | Called when the renderer is disposed. |

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:138-149](), [src/rendering/renderers/shared/system/SystemRunner.ts:10-50]()

---

# Page: WebGL & WebGPU Renderers

# WebGL & WebGPU Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/pixijs-application/SKILL.md
- skills/pixijs-application/references/application-options.md
- skills/pixijs-assets/references/bundles.md
- skills/pixijs-assets/references/caching.md
- skills/pixijs-assets/references/svg.md
- skills/pixijs-html-source/SKILL.md
- skills/pixijs-math/SKILL.md
- src/__docs__/concepts/performance-tips.md
- src/app/__docs__/app.md
- src/rendering/batcher/gpu/generateGPULayout.ts
- src/rendering/init.ts
- src/rendering/renderers/__tests__/RenderTarget.test.ts
- src/rendering/renderers/__tests__/RenderTargetSystem.test.ts
- src/rendering/renderers/autoDetectRenderer.ts
- src/rendering/renderers/canvas/renderTarget/CanvasRenderTargetAdaptor.ts
- src/rendering/renderers/gl/GlBackBufferSystem.ts
- src/rendering/renderers/gl/WebGLRenderer.ts
- src/rendering/renderers/gl/context/GlContextSystem.ts
- src/rendering/renderers/gl/renderTarget/GlRenderTargetAdaptor.ts
- src/rendering/renderers/gl/state/GlStateSystem.ts
- src/rendering/renderers/gl/state/mapWebGLBlendModesToPixi.ts
- src/rendering/renderers/gpu/GpuDeviceSystem.ts
- src/rendering/renderers/gpu/GpuEncoderSystem.ts
- src/rendering/renderers/gpu/GpuLimitsSystem.ts
- src/rendering/renderers/gpu/WebGPURenderer.ts
- src/rendering/renderers/gpu/pipeline/PipelineSystem.ts
- src/rendering/renderers/gpu/renderTarget/GpuRenderTargetAdaptor.ts
- src/rendering/renderers/gpu/renderTarget/__tests__/GpuRenderTargetAdaptor.test.ts
- src/rendering/renderers/gpu/state/GpuBlendModesToPixi.ts
- src/rendering/renderers/shared/renderTarget/RenderTarget.ts
- src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts
- src/rendering/renderers/shared/renderTarget/isRenderingToScreen.ts
- src/rendering/renderers/shared/state/State.ts
- src/rendering/renderers/shared/state/const.ts
- src/rendering/renderers/shared/system/AbstractRenderer.ts
- src/rendering/renderers/shared/system/SharedSystems.ts
- src/rendering/renderers/shared/texture/utils/textureFrom.ts
- tests/visual/scenes/compressed-textures/restore-context.scene.ts
- tests/visual/scenes/textures/copy-depth-texture.scene.ts
- tests/visual/snapshots/blend-mode-max-scene-ts-webgl1.png
- tests/visual/snapshots/blend-mode-max-scene-ts-webgl2.png
- tests/visual/snapshots/blend-mode-max-scene-ts-webgpu.png
- tests/visual/snapshots/blend-mode-min-scene-ts-webgl1.png
- tests/visual/snapshots/blend-mode-min-scene-ts-webgl2.png

</details>



This document covers the concrete WebGL and WebGPU renderer implementations in PixiJS, including their system architectures, context management, and rendering pipelines. These renderers extend the abstract renderer foundation to provide GPU-accelerated rendering using web graphics APIs.

## Abstract Renderer Foundation

Both WebGL and WebGPU renderers inherit from `AbstractRenderer`, which provides the core system architecture and rendering lifecycle management. The abstract renderer operates on a system-based architecture where specialized systems handle different aspects of rendering functionality.

### Renderer Architecture

The `AbstractRenderer` manages systems through a configuration-driven approach where systems are registered and initialized dynamically.

Title: AbstractRenderer Architecture
```mermaid
graph TD
    subgraph "AbstractRenderer Architecture"
        AR["AbstractRenderer<PIPES, OPTIONS, CANVAS>"]
        
        subgraph "Core Components"
            CONFIG["RendererConfig"]
            RUNNERS["SystemRunner instances"]
            SYSTEMS["System instances"]
            PIPES["RenderPipe instances"]
        end
        
        subgraph "Renderer Lifecycle"
            INIT["init(options)"]
            RENDER["render(options)"]
            RESIZE["resize()"]
            DESTROY["destroy()"]
        end
        
        subgraph "System Management"
            ADDSYS["_addSystems()"]
            ADDPIPES["_addPipes()"]
            SYSHASH["_systemsHash"]
        end
    end
    
    AR --> CONFIG
    AR --> RUNNERS
    AR --> SYSTEMS
    AR --> PIPES
    
    CONFIG --> ADDSYS
    CONFIG --> ADDPIPES
    ADDSYS --> SYSHASH
    
    INIT --> ADDSYS
    INIT --> ADDPIPES
```

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:34-42](), [src/rendering/renderers/shared/system/AbstractRenderer.ts:225-275]()

## WebGL Renderer Implementation

The `WebGLRenderer` extends `AbstractRenderer` to provide WebGL-specific rendering capabilities. It includes specialized systems for managing WebGL context, geometry, shaders, and state.

Title: WebGLRenderer System Stack
```mermaid
graph TB
    subgraph "WebGLRenderer System Stack"
        WEBGLREN["WebGLRenderer"]
        GLCTX["GlContextSystem"]
        GLBACK["GlBackBufferSystem"]
        GLBUF["GlBufferSystem"]
        GLTEX["GlTextureSystem"]
        GLRT["GlRenderTargetSystem"]
        GLGEOM["GlGeometrySystem"]
        GLSHADER["GlShaderSystem"]
        GLENC["GlEncoderSystem"]
        GLSTATE["GlStateSystem"]
        GLSTENCIL["GlStencilSystem"]
        GLMASK["GlColorMaskSystem"]
        
        subgraph "Shared Systems"
            VIEW["ViewSystem"]
            BG["BackgroundSystem"]
            SHARED["...SharedSystems"]
        end
    end
    
    WEBGLREN --> GLCTX
    WEBGLREN --> GLBACK
    WEBGLREN --> GLBUF
    WEBGLREN --> GLTEX
    WEBGLREN --> GLRT
    WEBGLREN --> GLGEOM
    WEBGLREN --> GLSHADER
    WEBGLREN --> GLENC
    WEBGLREN --> GLSTATE
    WEBGLREN --> GLSTENCIL
    WEBGLREN --> GLMASK
    WEBGLREN --> VIEW
    WEBGLREN --> BG
    WEBGLREN --> SHARED
```

Sources: [src/rendering/renderers/gl/WebGLRenderer.ts:30-46](), [src/rendering/renderers/gl/WebGLRenderer.ts:144-155]()

### WebGL Context Management

The `GlContextSystem` handles WebGL context creation, extension management, and context loss recovery. It supports both WebGL 1.0 and 2.0 contexts with automatic feature detection.
[src/rendering/renderers/gl/context/GlContextSystem.ts:77-78]()

| Context Feature | WebGL 1.0 | WebGL 2.0 | Extension Required |
|-----------------|-----------|-----------|--------------------|
| 32-bit indices | ❌ | ✅ | `OES_element_index_uint` |
| Uniform Buffer Objects | ❌ | ✅ | None |
| Vertex Array Objects | ❌ | ✅ | `OES_vertex_array_object` |
| sRGB Textures | ❌ | ✅ | `EXT_sRGB` |
| Non-POT Wrapping | ❌ | ✅ | None |
| MSAA | ❌ | ✅ | None |

Title: GlContextSystem Flow
```mermaid
graph LR
    subgraph "GlContextSystem Flow"
        INIT["init(options)"]
        CTX_CREATE["createContext()"]
        CTX_INIT["initFromContext()"]
        GET_EXT["getExtensions()"]
        VALIDATE["validateContext()"]
        EMIT["emit contextChange"]
    end
    
    INIT --> CTX_CREATE
    CTX_CREATE --> CTX_INIT
    CTX_INIT --> GET_EXT
    CTX_INIT --> VALIDATE
    CTX_INIT --> EMIT
```

Sources: [src/rendering/renderers/gl/context/GlContextSystem.ts:129-144](), [src/rendering/renderers/gl/context/GlContextSystem.ts:210-256]()

## WebGPU Renderer Implementation

The `WebGPURenderer` provides next-generation graphics API support through WebGPU. It uses a pipeline-based architecture with bind groups for resource management.

Title: WebGPURenderer System Stack
```mermaid
graph TB
    subgraph "WebGPURenderer System Stack"
        WEBGPUREN["WebGPURenderer"]
        GPUDEV["GpuDeviceSystem"]
        GPUBUF["GpuBufferSystem"]
        GPUTEX["GpuTextureSystem"]
        GPURT["GpuRenderTargetSystem"]
        GPUSHADER["GpuShaderSystem"]
        GPUENC["GpuEncoderSystem"]
        GPUSTATE["GpuStateSystem"]
        PIPELINE["PipelineSystem"]
        BINDGROUP["BindGroupSystem"]
        GPUSTENCIL["GpuStencilSystem"]
        GPUMASK["GpuColorMaskSystem"]
        
        subgraph "Shared Systems"
            VIEW2["ViewSystem"]
            BG2["BackgroundSystem"]
            SHARED2["...SharedSystems"]
        end
    end
    
    WEBGPUREN --> GPUDEV
    WEBGPUREN --> GPUBUF
    WEBGPUREN --> GPUTEX
    WEBGPUREN --> GPURT
    WEBGPUREN --> GPUSHADER
    WEBGPUREN --> GPUENC
    WEBGPUREN --> GPUSTATE
    WEBGPUREN --> PIPELINE
    WEBGPUREN --> BINDGROUP
    WEBGPUREN --> GPUSTENCIL
    WEBGPUREN --> GPUMASK
    WEBGPUREN --> VIEW2
    WEBGPUREN --> BG2
    WEBGPUREN --> SHARED2
```

Sources: [src/rendering/renderers/gpu/WebGPURenderer.ts:29-44](), [src/rendering/renderers/gpu/WebGPURenderer.ts:141-152]()

### WebGPU Device Management

The `GpuDeviceSystem` is responsible for requesting and managing the `GPUAdapter` and `GPUDevice`. It handles device loss and restoration, and probes for available WebGPU extensions. [src/rendering/renderers/gpu/GpuDeviceSystem.ts:66-67]()

The system attempts to restore a lost device by re-requesting a new adapter and device. [src/rendering/renderers/gpu/GpuDeviceSystem.ts:140-156]()
It also exposes `extensions` property which contains information about supported WebGPU features, such as `transientAttachment` and `tileBased` GPU architecture detection. [src/rendering/renderers/gpu/GpuDeviceSystem.ts:123-127]()

Title: GpuDeviceSystem Initialization
```mermaid
graph TD
    subgraph "GpuDeviceSystem Initialization"
        INIT["init(options)"]
        CREATE_DEV_ADAPTOR["_createDeviceAndAdaptor(options)"]
        SET_GPU["_setGpu(gpu)"]
        EMIT_CONTEXT_CHANGE["renderer.runners.contextChange.emit(this.gpu)"]
        HANDLE_LOST_DEVICE["gpu.device.lost.then(() => this._restoreDevice())"]
    end

    INIT --> CREATE_DEV_ADAPTOR
    CREATE_DEV_ADAPTOR --> SET_GPU
    SET_GPU --> EMIT_CONTEXT_CHANGE
    SET_GPU --> HANDLE_LOST_DEVICE
```

Sources: [src/rendering/renderers/gpu/GpuDeviceSystem.ts:108-117](), [src/rendering/renderers/gpu/GpuDeviceSystem.ts:119-138](), [src/rendering/renderers/gpu/GpuDeviceSystem.ts:140-156]()

### Pipeline and State Management

The `PipelineSystem` in WebGPU manages the creation and caching of `GPURenderPipeline` objects. It uses a two-tiered caching strategy based on unique keys derived from geometry, shaders, and global state. [src/rendering/renderers/gpu/pipeline/PipelineSystem.ts:66-67]()

The `getGraphicsStateKey` function combines `geometryLayout`, `shaderKey`, `state`, `blendMode`, `topology`, and `overrideId` into a single numerical key for caching. [src/rendering/renderers/gpu/pipeline/PipelineSystem.ts:86-101]()
The `getGlobalStateKey` function combines `stencilStateId`, `multiSampleCount`, `colorMask`, `colorTargetCount`, `depthStencilFormat`, `colorFormatId`, `depthReadOnly`, and `invertFrontFace` to create a global state key. [src/rendering/renderers/gpu/pipeline/PipelineSystem.ts:131-150]()

Title: WebGPU Pipeline Caching Logic
```mermaid
graph TD
    subgraph "Pipeline Key Generation"
        GGSK["getGraphicsStateKey()"]
        GLSK["getGlobalStateKey()"]
        
        GEOM["Geometry Layout"]
        PROG["GpuProgram Layout"]
        STATE["Blend/Depth State"]
        
        STENCIL["Stencil State"]
        MSAA["MSAA Count"]
        MASK["Color Mask"]
    end
    
    GEOM --> GGSK
    PROG --> GGSK
    STATE --> GGSK
    
    STENCIL --> GLSK
    MSAA --> GLSK
    MASK --> GLSK
    
    GGSK --> PIPE["_pipeCache"]
    GLSK --> PSTATE["_pipeStateCaches"]
```

Sources: [src/rendering/renderers/gpu/pipeline/PipelineSystem.ts:31-64](), [src/rendering/renderers/gpu/pipeline/PipelineSystem.ts:169-200]()

## Render Target System

The `RenderTargetSystem` manages where the GPU draws pixels. It supports rendering to the screen (canvas), textures, or multi-layered targets (cube maps/array textures). [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:33-33]()

The `RenderTarget` class describes the properties of a render target, including its dimensions, resolution, color attachments, and depth/stencil buffers. [src/rendering/renderers/shared/renderTarget/RenderTarget.ts:115-124]() It supports options for antialiasing, stencil, and depth buffers. [src/rendering/renderers/shared/renderTarget/RenderTarget.ts:149-150]()

The `BindState` interface defines the persistent description of a render-surface binding, including the target, frame, mip level, layer, and Y-orientation. [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:43-67]() The `BindOptions` extends `BindState` to include per-call clear actions. [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:75-84]()

### Adaptor Pattern

The system uses a shared interface `RenderTargetAdaptor` to bridge the logic between WebGL and WebGPU. [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:99-100]()

| Adaptor | Implementation | Renderer |
|---------|----------------|----------|
| `GlRenderTargetAdaptor` | [src/rendering/renderers/gl/renderTarget/GlRenderTargetAdaptor.ts:20-21]() | `WebGLRenderer` |
| `GpuRenderTargetAdaptor` | [src/rendering/renderers/gpu/renderTarget/GpuRenderTargetAdaptor.ts:42-43]() | `WebGPURenderer` |

The `RenderTargetAdaptor` defines methods for `init`, `copyToTexture`, `startRenderPass`, `clear`, and `finishRenderPass`. [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:106-174]()

### Back Buffer Management (WebGL)

For advanced blend modes that require reading the current frame, the `GlBackBufferSystem` enables rendering to an offscreen texture before presenting it to the main canvas. [src/rendering/renderers/gl/GlBackBufferSystem.ts:43-57]() This system is activated by setting `useBackBuffer: true` in the renderer options. [src/rendering/renderers/gl/GlBackBufferSystem.ts:57-57]()

The `renderStart` method checks if the back buffer should be used for the current render and redirects the render target if necessary. [src/rendering/renderers/gl/GlBackBufferSystem.ts:146-159]() The `renderEnd` method calls `_presentBackBuffer` to draw the contents of the back buffer to the main canvas. [src/rendering/renderers/gl/GlBackBufferSystem.ts:162-165]()

Title: WebGL Back Buffer Presentation
```mermaid
graph LR
    subgraph "Back Buffer Flow"
        START["renderStart()"]
        DRAW["Render Scene to Texture"]
        END["renderEnd()"]
        PRESENT["_presentBackBuffer()"]
        TRIANGLE["Draw Big Triangle to Screen"]
    end
    
    START --> DRAW
    DRAW --> END
    END --> PRESENT
    PRESENT --> TRIANGLE
```

Sources: [src/rendering/renderers/gl/GlBackBufferSystem.ts:43-57](), [src/rendering/renderers/gl/GlBackBufferSystem.ts:167-184]()

## Auto-Detection

The `autoDetectRenderer` function determines the best renderer for the environment based on hardware support and user preference. [src/rendering/renderers/autoDetectRenderer.ts:85-110]()

1.  **WebGPU**: Checked first via `isWebGPUSupported`.
2.  **WebGL**: Checked if WebGPU is unavailable or not preferred.

Sources: [src/rendering/renderers/autoDetectRenderer.ts:85-110]()

## View System Integration

The `ViewSystem` manages the main `ICanvas` and its corresponding `Texture` and `RenderTarget`.

Title: ViewSystem Data Flow
```mermaid
graph LR
    subgraph "ViewSystem Entities"
        VS["ViewSystem"]
        CV["ICanvas"]
        TX["Texture<CanvasSource>"]
        RT["RenderTarget"]
    end
    
    VS -- "manages" --> CV
    CV -- "wrapped by" --> TX
    TX -- "backing for" --> RT
```

Sources: [src/rendering/renderers/shared/view/ViewSystem.ts:159-187](), [src/rendering/renderers/shared/texture/sources/CanvasSource.ts:33-42]()

---

# Page: Batching System

# Batching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/filters/FilterPipe.ts
- src/rendering/batcher/__tests__/BatcherPipe.test.ts
- src/rendering/batcher/gl/GlBatchAdaptor.ts
- src/rendering/batcher/gpu/getTextureBatchBindGroup.ts
- src/rendering/batcher/shared/Batcher.ts
- src/rendering/batcher/shared/BatcherPipe.ts
- src/rendering/high-shader/shader-bits/generateTextureBatchBit.ts
- src/rendering/mask/color/ColorMaskPipe.ts
- src/rendering/renderers/shared/Renderable.ts
- src/rendering/renderers/shared/instructions/Instruction.ts
- src/rendering/renderers/shared/instructions/InstructionSet.ts
- src/rendering/renderers/shared/instructions/RenderPipe.ts
- src/rendering/renderers/shared/view/View.ts
- src/scene/container/RenderContainer.ts
- src/scene/graphics/__tests__/Graphics.test.ts
- src/scene/graphics/gl/GlGraphicsAdaptor.ts
- src/scene/graphics/gpu/GpuGraphicsAdaptor.ts
- src/scene/graphics/shared/BatchableGraphics.ts
- src/scene/graphics/shared/GraphicsContextSystem.ts
- src/scene/graphics/shared/GraphicsPipe.ts
- src/scene/mesh/__tests__/Mesh.test.ts
- src/scene/mesh/gl/GlMeshAdaptor.ts
- src/scene/mesh/gpu/GpuMeshAdapter.ts
- src/scene/mesh/shared/BatchableMesh.ts
- src/scene/mesh/shared/MeshPipe.ts
- src/scene/sprite-nine-slice/NineSliceSpritePipe.ts
- src/scene/sprite-tiling/TilingSpritePipe.ts
- src/scene/sprite/BatchableSprite.ts
- src/scene/text/sdfShader/SdfShader.ts
- tests/visual/scenes/mesh/fully-custom-mesh.scene.ts

</details>



The Batching System is a core performance optimization layer in PixiJS designed to minimize GPU draw calls and state changes. It groups similar display objects (Sprites, Graphics, Meshes) into batches that share the same rendering state—primarily textures, blend modes, and primitive topologies.

The system consists of three main tiers:
1.  **Batcher**: Manages geometry packing into shared vertex/index buffers.
2.  **BatcherPipe**: A high-level coordinator that routes `BatchableElement` objects to the correct batchers.
3.  **Platform Adaptors**: `GlBatchAdaptor` and `GpuBatchAdaptor` which translate batch instructions into WebGL or WebGPU commands.

## Core Architecture

The architecture bridges the gap between high-level scene objects and low-level GPU buffers.

**Batching System Architecture**

```mermaid
flowchart TB
    subgraph "Batchable Elements (Code Space)"
        BS["BatchableSprite"]
        BG["BatchableGraphics"]
        BM["BatchableMesh"]
    end

    subgraph "BatcherPipe Management [src/rendering/batcher/shared/BatcherPipe.ts]"
        BP["BatcherPipe"]
        AB["_activeBatches"]
        DB["DefaultBatcher"]
    end

    subgraph "Core Batcher [src/rendering/batcher/shared/Batcher.ts]"
        B["Batcher"]
        AB_ATTR["attributeBuffer"]
        AB_INDEX["indexBuffer"]
        BATCHES["batches[]"]
    end

    subgraph "Platform Adaptors"
        GLA["GlBatchAdaptor [src/rendering/batcher/gl/GlBatchAdaptor.ts]"]
        GPA["GpuBatchAdaptor [src/rendering/batcher/gpu/GpuBatchAdaptor.ts]"]
    end

    BS --> BP
    BG --> BP
    BM --> BP

    BP --> AB
    AB --> DB
    DB --> B

    B --> AB_ATTR
    B --> AB_INDEX
    B --> BATCHES

    BATCHES --> GLA
    BATCHES --> GPA
```

Sources: [src/rendering/batcher/shared/BatcherPipe.ts:29-50](), [src/rendering/batcher/shared/Batcher.ts:32-75](), [src/rendering/batcher/gl/GlBatchAdaptor.ts:15-20](), [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:19-25]()

## Core Components

### Batcher Class
The `Batcher` class is an abstract base that manages the accumulation of geometry. It maintains a `ViewableBuffer` for attributes and an `IndexBufferArray` for indices.

Key implementation details:
- **Geometry Packing**: It uses `packAttributes` (implemented by subclasses like `DefaultBatcher`) to write vertex data directly into a shared buffer [src/rendering/batcher/shared/Batcher.ts:480-500]().
- **Texture Tracking**: It maintains a `BatchTextureArray` to track which textures are currently "active" in the batch [src/rendering/batcher/shared/Batcher.ts:44-45]().
- **Batch Breaking**: When a state change occurs (e.g., new blend mode or texture limit reached), it calls `break()`, which finalizes the current `Batch` object and starts a new one [src/rendering/batcher/shared/Batcher.ts:480-654]().

Sources: [src/rendering/batcher/shared/Batcher.ts:32-75]()

### BatcherPipe
The `BatcherPipe` serves as the interface between the rendering loop and the batchers. It implements the `InstructionPipe` interface, meaning it can record `Batch` instructions into an `InstructionSet`.

- **addToBatch**: This is the primary entry point. It checks if the current batcher can accept the element or if a new batcher is required [src/rendering/batcher/shared/BatcherPipe.ts:91-110]().
- **execute**: During the render phase, it iterates through the generated batches and calls the platform-specific adaptor [src/rendering/batcher/shared/BatcherPipe.ts:152-164]().

Sources: [src/rendering/batcher/shared/BatcherPipe.ts:29-206]()

### BatchableElement Interface
Objects that want to be batched must implement `BatchableElement`. This interface provides the metadata required for the Batcher to allocate space in the global buffers.

| Property | Type | Description |
| :--- | :--- | :--- |
| `batcherName` | `string` | The ID of the batcher to use (e.g., 'default') |
| `texture` | `Texture` | The texture used by this element |
| `indexSize` | `number` | Number of indices this element uses |
| `attributeSize`| `number` | Number of vertices this element uses |
| `topology` | `Topology` | Primitive type (e.g., 'triangle-list') |

Sources: [src/rendering/batcher/shared/Batcher.ts:115-194]()

## Geometry Packing Pipeline

The transition from a `BatchableElement` to GPU-ready buffer data involves packing logic.

**Data Flow: Element to Buffer**

```mermaid
flowchart LR
    subgraph "Entity: BatchableQuadElement [src/rendering/batcher/shared/Batcher.ts]"
        BQE["packAsQuad: true"]
    end

    subgraph "Function: packAttributes [src/rendering/batcher/shared/DefaultBatcher.ts]"
        PA["packQuadAttributes()"]
    end

    subgraph "Resource: ViewableBuffer [src/utils/data/ViewableBuffer.ts]"
        VB["float32View"]
        UB["uint32View"]
    end

    subgraph "GPU Entity: GPUBuffer [src/rendering/renderers/gpu/buffer/GpuBufferSystem.ts]"
        GB["device.queue.writeBuffer"]
    end

    BQE --> PA
    PA --> VB
    PA --> UB
    VB --> GB
    UB --> GB
```

Sources: [src/rendering/batcher/shared/Batcher.ts:198-227](), [src/utils/data/ViewableBuffer.ts:2-3](), [src/rendering/renderers/gpu/buffer/GpuBufferSystem.ts:73-93]()

## Platform Specific Adaptors

### WebGL: GlBatchAdaptor
The `GlBatchAdaptor` handles the execution of batches on the WebGL backend. It interacts with the `GlGeometrySystem` and `GlShaderSystem`.

- **start()**: Binds the batch shader and the shared `BatchGeometry` [src/rendering/batcher/gl/GlBatchAdaptor.ts:44-61]().
- **execute()**: Binds the textures to specific locations and calls `gl.drawElements` [src/rendering/batcher/gl/GlBatchAdaptor.ts:63-82]().

Sources: [src/rendering/batcher/gl/GlBatchAdaptor.ts:15-82]()

### WebGPU: GpuBatchAdaptor
The `GpuBatchAdaptor` handles execution for the WebGPU backend.

- **start()**: Sets the pipeline and the shared geometry [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:32-62]().
- **execute()**: Creates a `BindGroup` for the textures using `getTextureBatchBindGroup` and issues a `drawIndexed` command [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:64-100]().

Sources: [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:19-100]()

## Texture Batching Logic

Textures are batched using a "multi-texture" approach. A single shader can sample from multiple texture units (up to the hardware limit, typically 8-16).

1.  **Check**: The batcher checks if a texture is already in the current `BatchTextureArray` [src/rendering/batcher/shared/Batcher.ts:572-580]().
2.  **Add**: If not present and there is room, the texture is added to the array and assigned a local `textureId` [src/rendering/batcher/shared/Batcher.ts:598-600]().
3.  **Break**: If the array is full (`maxTextures` reached), the batch is broken and a new one starts [src/rendering/batcher/shared/Batcher.ts:543-546]().

Sources: [src/rendering/batcher/shared/Batcher.ts:572-610](), [src/rendering/batcher/shared/BatchTextureArray.ts:9-10]()

## Performance Optimization Details

### Buffer Pooling
To avoid frequent memory allocations, the system uses a `batchPool` to reuse `Batch` objects [src/rendering/batcher/shared/Batcher.ts:79-107](). The `ViewableBuffer` also grows dynamically but is rarely shrunk unless `shrinkToFit` is true [src/rendering/renderers/shared/buffer/Buffer.ts:172-173]().

Sources: [src/rendering/batcher/shared/Batcher.ts:79-107](), [src/rendering/renderers/shared/buffer/Buffer.ts:49-50]()

### Interleaved Attributes
The batching system typically uses interleaved attributes (Position, UV, Color, TextureID in one buffer) to improve cache locality during vertex fetching. This is handled by the `vertexSize` property of the `Batcher` [src/rendering/batcher/shared/Batcher.ts:312]().

Sources: [src/rendering/batcher/shared/Batcher.ts:312]()

---

# Page: Render Pipes

# Render Pipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/filters/FilterPipe.ts
- src/rendering/batcher/__tests__/BatcherPipe.test.ts
- src/rendering/batcher/shared/BatcherPipe.ts
- src/rendering/high-shader/defaultProgramTemplate.ts
- src/rendering/high-shader/shader-bits/globalUniformsBit.ts
- src/rendering/high-shader/shader-bits/textureBit.ts
- src/rendering/mask/color/ColorMaskPipe.ts
- src/rendering/renderers/shared/instructions/Instruction.ts
- src/rendering/renderers/shared/instructions/InstructionSet.ts
- src/rendering/renderers/shared/instructions/RenderPipe.ts
- src/rendering/renderers/shared/renderTarget/GlobalUniformSystem.ts
- src/rendering/renderers/shared/view/View.ts
- src/scene/container/CustomRenderPipe.ts
- src/scene/container/RenderContainer.ts
- src/scene/sprite-tiling/shader/tilingBit.ts
- tests/visual/scenes/container/custom-render.scene.ts
- tests/visual/scenes/mesh/custom-mesh-instanced.scene.ts
- tests/visual/scenes/mesh/custom-mesh.scene.ts
- tests/visual/scenes/mesh/triangle.scene.ts
- tests/visual/snapshots/custom-render-scene-ts-webgl1.png
- tests/visual/snapshots/custom-render-scene-ts-webgl2.png
- tests/visual/snapshots/custom-render-scene-ts-webgpu.png

</details>



Render Pipes are the core processing system that transforms scene graph display objects into GPU-renderable instructions. They serve as the bridge between high-level display objects (Sprites, Graphics, Meshes, Text) and the low-level batching and rendering systems. Each display object type has a corresponding render pipe that handles its specific rendering requirements, manages GPU-specific data, and coordinates with the batching system for optimal performance.

## Render Pipe Architecture

The render pipe system is built around three core interfaces that handle different aspects of the rendering pipeline:

| Interface | Role | Implementation Examples |
| :--- | :--- | :--- |
| `RenderPipe<T>` | Processes specific display object types into batchable elements or instructions. | `SpritePipe`, `MeshPipe`, `GraphicsPipe`, `CanvasTextPipe`, `CustomRenderPipe` |
| `InstructionPipe<T>` | Executes specific instructions during the rendering phase. | `BatcherPipe`, `MeshPipe`, `FilterSystem`, `BlendModePipe`, `CustomRenderPipe` |
| `BatchPipe` | Specifically used to build and render Batches. | `BatcherPipe` |

Sources: [src/rendering/renderers/shared/instructions/RenderPipe.ts:16-62](), [src/rendering/renderers/shared/instructions/RenderPipe.ts:65-105](), [src/rendering/renderers/shared/instructions/RenderPipe.ts:109-128]()

### Render Pipe Data Flow
This diagram illustrates how system components like `RenderGroupSystem` interact with specific `RenderPipe` entities to produce `InstructionSet` data.

```mermaid
graph TD
    subgraph "Scene Logic Space"
        RG_SYS["RenderGroupSystem"]
        CONTAINER["Container / ViewContainer"]
    end

    subgraph "Render Pipe Space (Code Entities)"
        SPRITE_PIPE["SpritePipe"]
        MESH_PIPE["MeshPipe"]
        GRAPHICS_PIPE["GraphicsPipe"]
        TEXT_PIPE["CanvasTextPipe / HTMLTextPipe"]
        BLEND_PIPE["BlendModePipe"]
        CUSTOM_RENDER_PIPE["CustomRenderPipe"]
    end

    subgraph "Instruction Space"
        INS_SET["InstructionSet"]
        BATCH_INS["Batch (Instruction)"]
        MESH_INS["Mesh (Instruction)"]
        CUSTOM_RENDER_INS["RenderContainer (Instruction)"]
    end

    RG_SYS -- "validateRenderables()" --> SPRITE_PIPE
    RG_SYS -- "executeInstructions()" --> INS_SET

    CONTAINER -- "addRenderable()" --> SPRITE_PIPE
    CONTAINER -- "addRenderable()" --> MESH_PIPE
    CONTAINER -- "addRenderable()" --> CUSTOM_RENDER_PIPE

    SPRITE_PIPE -- "addToBatch()" --> BATCH_INS
    MESH_PIPE -- "add()" --> MESH_INS
    BLEND_PIPE -- "add()" --> INS_SET
    CUSTOM_RENDER_PIPE -- "add(container)" --> INS_SET

    INS_SET -- "contains" --> BATCH_INS
    INS_SET -- "contains" --> MESH_INS
    INS_SET -- "contains" --> CUSTOM_RENDER_INS
```
Sources: [src/rendering/renderers/shared/instructions/RenderPipe.ts:65-101](), [src/rendering/renderers/shared/instructions/RenderPipe.ts:109-128](), [src/scene/container/CustomRenderPipe.ts:45-49](), [src/rendering/batcher/shared/BatcherPipe.ts:91-110]()

## Core Render Pipe Implementations

### MeshPipe
The `MeshPipe` handles `Mesh` objects. It can operate in two modes: **Batched** (using `BatchableMesh`) or **Direct** (adding the Mesh itself as an instruction for complex shaders).

- **Validation**: Checks if the mesh `batched` property changed or if geometry size changed [src/scene/mesh/shared/MeshPipe.ts:98-139]().
- **Execution**: If not batched, `execute()` is called, which updates `localUniforms` (transform, color, roundPixels) and triggers the `MeshAdaptor` [src/scene/mesh/shared/MeshPipe.ts:185-204]().

Sources: [src/scene/mesh/shared/MeshPipe.ts:65-101](), [src/scene/mesh/shared/BatchableMesh.ts:13-40]()

### GraphicsPipe
The `GraphicsPipe` manages `Graphics` objects. It relies on the `GraphicsContextSystem` to generate geometry.

- **Batching**: If the `GpuGraphicsContext` is batchable, it converts the context's internal batches into `BatchableGraphics` instances stored in `GraphicsGpuData` [src/scene/graphics/shared/GraphicsPipe.ts:101-114]().
- **Direct Rendering**: For non-batchable graphics (e.g., those with custom shaders), it breaks the current batch and adds the `Graphics` object as a direct instruction [src/scene/graphics/shared/GraphicsPipe.ts:115-119]().

Sources: [src/scene/graphics/shared/GraphicsPipe.ts:50-73](), [src/scene/graphics/shared/BatchableGraphics.ts:16-32]()

### Text Pipes (Canvas & HTML)
PixiJS uses specialized pipes for text rendering to manage texture generation and caching.

- **CanvasTextPipe**: Manages `Text` objects. It uses `GCManagedHash` to track active text textures and updates `BatchableText` when styles change [src/scene/text/canvas/CanvasTextPipe.ts:12-41]().
- **HTMLTextPipe**: Manages `HTMLText`. Since HTML rendering is asynchronous, this pipe handles `texturePromise` and triggers a `RenderGroup` structure change once the texture is ready [src/scene/text-html/HTMLTextPipe.ts:102-149]().

Sources: [src/scene/text/canvas/CanvasTextPipe.ts:60-80](), [src/scene/text-html/HTMLTextPipe.ts:70-93]()

### CustomRenderPipe
The `CustomRenderPipe` allows for custom rendering logic by executing a user-defined `render` function on a `RenderContainer`.

- **Add Renderable**: When a `RenderContainer` is added, the pipe breaks the current batch and adds the `RenderContainer` itself as an instruction to the `InstructionSet` [src/scene/container/CustomRenderPipe.ts:45-49]().
- **Execute**: During execution, it calls the `render` method of the `RenderContainer`, passing the current `Renderer` instance [src/scene/container/CustomRenderPipe.ts:51-55](). This allows users to implement arbitrary rendering commands.
- **Validation**: `validateRenderable` always returns `false` for `RenderContainer` objects, meaning the instruction set will always be rebuilt if a `RenderContainer` is present and its state changes [src/scene/container/CustomRenderPipe.ts:42-42]().

Sources: [src/scene/container/CustomRenderPipe.ts:22-31](), [src/scene/container/RenderContainer.ts:79-80](), [src/scene/container/RenderContainer.ts:127-130]()

### FilterSystem & FilterPipe
The `FilterSystem` acts as a `RenderPipe` for `FilterInstruction` types. It manages a `FilterStack` and handles the "push/pop" logic for offscreen render targets.

- **Global Uniforms**: Manages `uInputSize`, `uOutputFrame`, and `uGlobalFrame` for shaders [src/filters/FilterSystem.ts:171-178]().
- **Instruction**: A `FilterInstruction` contains an action (`pushFilter` or `popFilter`) and the `FilterEffect` to apply [src/filters/FilterSystem.ts:61-68]().

Sources: [src/filters/FilterSystem.ts:155-183](), [src/filters/FilterSystem.ts:75-111]()

## Advanced Blend Modes & Composable Shaders

Advanced blend modes (like `multiply`, `overlay`, `screen`) are implemented as specialized filters via the `BlendModePipe`.

### BlendModePipe Logic
When an advanced blend mode is detected, the pipe:
1. Breaks the current batch [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:150-150]().
2. Pushes a `FilterInstruction` using a `BlendModeFilter` [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:166-173]().
3. Collects subsequent renderables into an `activeBlend` list to be rendered into the filter's input texture [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:127-135]().

Sources: [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:50-76](), [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:119-146]()

### High-Shader System for Composable GPU Programs

The high-shader system allows for the creation of composable GPU programs by injecting "shader bits" into predefined templates. This enables flexible and efficient shader generation without writing full shader code from scratch.

The system uses templates for vertex and fragment shaders, for both WebGPU (WGSL) and WebGL (GLSL). These templates define common structures and entry points, with placeholders for custom code.

- **Templates**:
    - `vertexGPUTemplate` (WGSL) [src/rendering/high-shader/defaultProgramTemplate.ts:2-45]()
    - `fragmentGPUTemplate` (WGSL) [src/rendering/high-shader/defaultProgramTemplate.ts:49-71]()
    - `vertexGlTemplate` (GLSL) [src/rendering/high-shader/defaultProgramTemplate.ts:75-110]()
    - `fragmentGlTemplate` (GLSL) [src/rendering/high-shader/defaultProgramTemplate.ts:114-135]()

- **Shader Bits**: Small, reusable snippets of shader code that can be injected into the templates. These bits can define uniforms, varyings, functions, or modify the main shader logic.
    - Example: `globalUniformsBit` defines the `GlobalUniforms` struct and its binding for WebGPU [src/rendering/high-shader/shader-bits/globalUniformsBit.ts:2-16](). `globalUniformsBitGl` provides the equivalent for WebGL [src/rendering/high-shader/shader-bits/globalUniformsBit.ts:34-45]().

- **Injection Points**: The templates include specific markers like `{{header}}`, `{{start}}`, `{{main}}`, `{{end}}`, `{{in}}`, `{{struct}}`, and `{{return}}` where shader bits can inject their code. This allows for modular shader development.

This system is used by various components, for example, the `Mesh` class can take a `Shader` object which can be constructed using these composable parts [tests/visual/scenes/mesh/custom-mesh.scene.ts:130-140]().

Sources: [src/rendering/high-shader/defaultProgramTemplate.ts:1-142](), [src/rendering/high-shader/shader-bits/globalUniformsBit.ts:1-45](), [tests/visual/scenes/mesh/custom-mesh.scene.ts:130-140]()

## GPU Data Management Lifecycle

Each pipe maintains a cache of GPU-specific data mapped by the renderer's `uid`. This ensures that if a display object is rendered by multiple renderers (e.g., a main stage and a mini-map), each has its own resource state.

### Code Entity Association: GPU Data
This diagram maps the internal data structures used by pipes to store GPU state.

```mermaid
classDiagram
    class ViewContainer {
        +Record~number, GPUData~ _gpuData
    }
    class GPUData {
        <<interface>>
        +destroy()
    }
    class MeshGpuData {
        +MeshData meshData
        +BatchableMesh batchableMesh
    }
    class GraphicsGpuData {
        +BatchableGraphics[] batches
        +boolean batched
    }
    class TilingSpriteGpuData {
        +BatchableMesh batchableMesh
        +MeshGeometry geometry
        +TilingSpriteShader shader
    }

    ViewContainer "1" *-- "many" GPUData : contains
    GPUData <|-- MeshGpuData
    GPUData <|-- GraphicsGpuData
    GPUData <|-- TilingSpriteGpuData
```
Sources: [src/scene/mesh/shared/MeshPipe.ts:25-34](), [src/scene/graphics/shared/GraphicsPipe.ts:34-47](), [src/scene/sprite-tiling/TilingSpritePipe.ts:24-46]()

### Validation and Updates
The `RenderGroupSystem` orchestrates the update lifecycle:
1. **Validation Phase**: Calls `pipe.validateRenderable(renderable)`. If it returns `true`, the `RenderGroup` must rebuild its instructions [src/scene/container/RenderGroupSystem.ts:180-184]().
2. **Add Phase**: If instructions are dirty, `pipe.addRenderable(renderable, instructionSet)` is called to populate the set [src/scene/container/RenderGroup.ts:78-79]().
3. **Update Phase**: If instructions are valid but data (like transforms) changed, `pipe.updateRenderable(renderable)` is called to update existing GPU buffers without rebuilding the instruction list [src/scene/container/RenderGroupSystem.ts:190-195]().

Sources: [src/scene/container/RenderGroupSystem.ts:171-200](), [src/scene/container/RenderGroup.ts:46-52]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/prepare/PrepareBase.ts
- src/prepare/PrepareMixins.d.ts
- src/prepare/PrepareQueue.ts
- src/prepare/PrepareSystem.ts
- src/prepare/PrepareUpload.ts
- src/prepare/__tests__/PrepareSystem.test.ts
- src/prepare/init.ts
- src/rendering/batcher/gpu/GpuBatchAdaptor.ts
- src/rendering/batcher/shared/BatchGeometry.ts
- src/rendering/renderers/__tests__/BindGroup.test.ts
- src/rendering/renderers/__tests__/Geometry.test.ts
- src/rendering/renderers/gl/buffer/GlBuffer.ts
- src/rendering/renderers/gl/buffer/GlBufferSystem.ts
- src/rendering/renderers/gl/geometry/GlGeometrySystem.ts
- src/rendering/renderers/gl/shader/GlProgram.ts
- src/rendering/renderers/gl/shader/GlShaderSystem.ts
- src/rendering/renderers/gl/shader/GlUniformGroupSystem.ts
- src/rendering/renderers/gl/shader/program/extractAttributesFromGlProgram.ts
- src/rendering/renderers/gl/shader/program/generateProgram.ts
- src/rendering/renderers/gpu/GpuUniformBatchPipe.ts
- src/rendering/renderers/gpu/buffer/GpuBufferSystem.ts
- src/rendering/renderers/gpu/pipeline/__tests__/bakeOverridesIntoSource.test.ts
- src/rendering/renderers/gpu/shader/BindGroup.ts
- src/rendering/renderers/gpu/shader/BindResource.ts
- src/rendering/renderers/gpu/shader/GpuProgram.ts
- src/rendering/renderers/shared/buffer/Buffer.ts
- src/rendering/renderers/shared/buffer/BufferResource.ts
- src/rendering/renderers/shared/buffer/__tests__/Buffer.test.ts
- src/rendering/renderers/shared/geometry/Geometry.ts
- src/rendering/renderers/shared/shader/Shader.ts
- src/rendering/renderers/shared/shader/UniformGroup.ts
- src/rendering/renderers/shared/shader/__tests__/UniformGroup.test.ts
- src/rendering/renderers/shared/texture/TextureStyle.ts
- src/rendering/renderers/shared/texture/TextureView.ts
- src/scene/mesh/shared/MeshGeometry.ts
- src/utils/data/GCManagedHash.ts

</details>



This document covers GPU resource lifecycle management in PixiJS, including textures, buffers, uniforms, and automatic garbage collection systems. Resource management ensures efficient GPU memory usage through proper allocation, tracking, reuse, and cleanup of graphics resources.

For information about the rendering pipeline that uses these resources, see [Rendering Pipeline](#3.1). For texture-specific operations like creation and loading, see [Texture System](#6).

## Core Resource Types

PixiJS manages several types of GPU resources that implement the `BindResource` interface for shader binding:

| Resource Type | Purpose | Key Class |
|---------------|---------|-----------|
| Texture Sources | Image data on GPU | `TextureSource` |
| Buffers | Vertex/uniform data | `Buffer` |
| Buffer Resources | Partial buffer views | `BufferResource` |
| Uniform Groups | Shader uniform collections | `UniformGroup` |
| Texture Styles | Sampling parameters | `TextureStyle` |

All resources share common lifecycle patterns: creation, GPU upload, usage tracking, and eventual cleanup through garbage collection or explicit destruction.

**Resource Hierarchy and Relationships**

```mermaid
graph TB
    subgraph "Core Resources"
        BR["`BindResource`<br/>Interface"]
        TS["`TextureSource`<br/>Texture Data"]
        BUF["`Buffer`<br/>GPU Buffer"]
        BR_RES["`BufferResource`<br/>Buffer View"]
        UG["`UniformGroup`<br/>Shader Uniforms"]
        STYLE["`TextureStyle`<br/>Sampling Parameters"]
    end
    
    subgraph "Management Systems"
        GLTEX["`GlTextureSystem`<br/>WebGL Management"]
        GPUTEX["`GpuTextureSystem`<br/>WebGPU Management"]
        POOL["`TexturePool`<br/>Reuse System"]
        GC["`GCSystem`<br/>Garbage Collection"]
        MASH["`GCManagedHash`<br/>Resource Tracker"]
    end
    
    subgraph "Binding System"
        BG["`BindGroup`<br/>Resource Collection"]
        SHADER["`Shader`<br/>GPU Program"]
    end

    BR --> TS
    BR --> BUF
    BR --> BR_RES
    BR --> UG
    BR --> STYLE
    
    BUF --> BR_RES
    TS --> GLTEX
    TS --> GPUTEX
    TS --> POOL
    
    TS --> BG
    BUF --> BG
    UG --> BG
    STYLE --> BG
    
    BG --> SHADER
    
    GLTEX --> MASH
    GPUTEX --> MASH
    MASH --> GC
```

Sources: [src/rendering/renderers/shared/texture/sources/TextureSource.ts:103-112](), [src/rendering/renderers/shared/buffer/Buffer.ts:94-100](), [src/rendering/renderers/gpu/shader/BindResource.ts:8-12](), [src/rendering/renderers/gpu/shader/BindGroup.ts:30-46](), [src/rendering/renderers/shared/GCSystem.ts:1-20]()

## Texture Resource Management

The texture system manages image data through `TextureSource` objects that handle GPU upload, style parameters, and lifecycle events.

### TextureSource Lifecycle

`TextureSource` is the core resource for texture data, handling GPU upload and lifecycle management. It maintains `_gpuData` which maps renderer UIDs to platform-specific objects like `GlTexture` or `GPUTextureGpuData`.

```mermaid
graph TD
    subgraph "Creation"
        CREATE["`new TextureSource()`"]
        OPTS["`TextureSourceOptions`"]
        RESOURCE["`resource`"]
    end
    
    subgraph "GPU Management"
        INIT["`initSource()`"]
        UPLOAD["`onSourceUpdate()`"]
        UNLOAD["`onSourceUnload()`"]
    end
    
    subgraph "Events"
        UPDATE["`update`"]
        RESIZE["`resize`"]
        UNLOAD_EV["`unload`"]
        DESTROY["`destroy`"]
    end
    
    subgraph "Tracking"
        GCDATA["`_gcData`"]
        LASTUSED["`_gcLastUsed`"]
        RESID["`_resourceId`"]
    end

    CREATE --> INIT
    OPTS --> CREATE
    RESOURCE --> CREATE
    
    INIT --> UPLOAD
    UPDATE --> UPLOAD
    RESIZE --> UPLOAD
    
    UPLOAD --> LASTUSED
    LASTUSED --> GCDATA
    
    DESTROY --> UNLOAD
    UNLOAD_EV --> UNLOAD
```

Sources: [src/rendering/renderers/shared/texture/sources/TextureSource.ts:103-160](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:128-131](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:114-117](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:130-134]()

### Platform-Specific Management

**WebGL Texture Management (`GlTextureSystem`)**
- Manages `GlTexture` wrappers. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:35-46]()
- Uses `GCManagedHash` to track and unload textures. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:76-81]()
- Handles various uploaders (image, video, compressed, cube). [src/rendering/renderers/gl/texture/GlTextureSystem.ts:84-94]()

**WebGPU Texture Management (`GpuTextureSystem`)**
- Creates `GPUTexture` and `GPUTextureView` via `GPUTextureGpuData`. [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:29-46]()
- Automatically calculates `mipLevelCount` if `autoGenerateMipmaps` is enabled. [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:121-126]()
- Configures `GPUTextureUsage` including `TEXTURE_BINDING`, `COPY_DST`, and `RENDER_ATTACHMENT`. [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:128-134]()

Sources: [src/rendering/renderers/gl/texture/GlTextureSystem.ts:35-110](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:53-167]()

## Buffer Resource Management

Buffers manage typed array data for vertex attributes, indices, and uniform data with automatic GPU synchronization.

### Buffer Lifecycle

The `Buffer` class handles GPU buffer creation, updates, and destruction. It tracks `_updateID` to determine when data needs to be re-synced to the GPU.

```mermaid
graph TD
    subgraph "Buffer Configuration"
        BOPTS["`BufferOptions`"]
        BUSAGE["`BufferUsage`"]
        SHRINK["`shrinkToFit`"]
    end
    
    subgraph "GPU Sync"
        UP_BUF["`updateBuffer()`"]
        WRITE["`queue.writeBuffer()`"]
        MAP["`getMappedRange()`"]
    end
    
    subgraph "State"
        UID["`uid`"]
        RESID["`_resourceId`"]
        DIRTY["`_updateID`"]
    end

    BOPTS --> UID
    BUSAGE --> UP_BUF
    DIRTY --> UP_BUF
    UP_BUF --> WRITE
    UP_BUF --> MAP
    SHRINK --> WRITE
```

Sources: [src/rendering/renderers/shared/buffer/Buffer.ts:94-184](), [src/rendering/renderers/gpu/buffer/GpuBufferSystem.ts:73-93](), [src/rendering/renderers/gpu/buffer/GpuBufferSystem.ts:107-125]()

### Geometry and Attribute Management

`Geometry` organizes `Buffer` objects into attributes (position, uv, etc.) and an optional `indexBuffer`. [src/rendering/renderers/shared/geometry/Geometry.ts:158-163]()

- **WebGL**: `GlGeometrySystem` uses Vertex Array Objects (VAOs) to cache attribute bindings. [src/rendering/renderers/gl/geometry/GlGeometrySystem.ts:32-45]() The `bind` method [src/rendering/renderers/gl/geometry/GlGeometrySystem.ts:154-172]() retrieves or creates a VAO for the given geometry and program, then binds it. `updateBuffers` [src/rendering/renderers/gl/geometry/GlGeometrySystem.ts:184-195]() ensures that the underlying `Buffer` data is uploaded to the GPU.
- **WebGPU**: `GpuEncoderSystem` binds buffers via `setVertexBuffer` and `setIndexBuffer` during command encoding. [src/rendering/renderers/gpu/GpuEncoderSystem.ts:107-125]()

Sources: [src/rendering/renderers/shared/geometry/Geometry.ts:134-168](), [src/rendering/renderers/gl/geometry/GlGeometrySystem.ts:154-172](), [src/rendering/renderers/gpu/GpuEncoderSystem.ts:147-166]()

## Uniform and BindGroup Management

`UniformGroup` collects shader uniforms into buffers. In WebGPU, these are grouped into `BindGroup` objects.

### UniformGroup

The `UniformGroup` class manages collections of uniform data for shaders. [src/rendering/renderers/shared/shader/UniformGroup.ts:89-90]()
- It can operate in "Normal mode" (individual uniform calls) or "Uniform buffer mode" (UBO). [src/rendering/renderers/shared/shader/UniformGroup.ts:40-46]()
- If `ubo` is true, it maintains an internal `Buffer` to store uniform data. [src/rendering/renderers/shared/shader/UniformGroup.ts:125-125]()
- `isStatic` property controls whether the data is re-uploaded each frame or only when `update()` is called. [src/rendering/renderers/shared/shader/UniformGroup.ts:130-133]()
- The `_dirtyId` property tracks changes to the uniform data, signaling the need for GPU updates. [src/rendering/renderers/shared/shader/UniformGroup.ts:136-139]()

### BindGroup

A `BindGroup` is a collection of `BindResource` items (Textures, Samplers, Buffers, UniformGroups). [src/rendering/renderers/gpu/shader/BindGroup.ts:30-46]()
- It generates a unique `_key` based on the `_resourceId` of its contained resources to facilitate caching of native GPU bind groups. [src/rendering/renderers/gpu/shader/BindGroup.ts:67-86]()
- The `setResource` method [src/rendering/renderers/gpu/shader/BindGroup.ts:114-135]() manages event listeners for resource changes, ensuring the `_key` is invalidated when a resource changes.
- The `_touch` method [src/rendering/renderers/gpu/shader/BindGroup.ts:153-166]() updates the `_gcLastUsed` timestamp for all contained resources, preventing them from being garbage collected while still in use by the bind group.

### Shader and Program Integration

The `Shader` class acts as a unified interface for both WebGL and WebGPU programs. [src/rendering/renderers/shared/shader/Shader.ts:163-170]()
- It can contain a `GlProgram` for WebGL and/or a `GpuProgram` for WebGPU. [src/rendering/renderers/shared/shader/Shader.ts:26-27]()
- `Shader` can be initialized with `resources` (a key-value map of `BindResource` objects) or `groups` (a record of `BindGroup` objects). [src/rendering/renderers/shared/shader/Shader.ts:81-87](), [src/rendering/renderers/shared/shader/Shader.ts:73-74]()
- The `GlShaderSystem` handles binding `GlProgram`s and syncing uniforms. [src/rendering/renderers/gl/shader/GlShaderSystem.ts:77-96]() It generates a `ShaderSyncFunction` [src/rendering/renderers/gl/shader/GlShaderSystem.ts:87-91]() to efficiently update uniforms.
- For WebGL, `bindUniformBlock` [src/rendering/renderers/gl/shader/GlShaderSystem.ts:113-157]() is used to bind `UniformGroup`s or `BufferResource`s as Uniform Buffer Objects (UBOs). It uses `GlBufferSystem.freeLocationForBufferBase` [src/rendering/renderers/gl/buffer/GlBufferSystem.ts:141-187]() to find an available binding point.
- The `GpuBatchAdaptor` for WebGPU uses `BindGroup`s to set resources for batched rendering. [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:85-87]() It sets the global uniforms bind group at index 0 and the batch-specific bind group (containing textures) at index 1. [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:62-63](), [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:101-101]()

### TextureStyle

`TextureStyle` defines how a texture should be sampled (e.g., wrap mode, filter mode, anisotropy). [src/rendering/renderers/shared/texture/TextureStyle.ts:78-80]()
- It implements `BindResource` and emits a `change` event when its properties are modified, triggering updates in `BindGroup`s. [src/rendering/renderers/shared/texture/TextureStyle.ts:82-86]()
- It uses `createResourceIdFromString` [src/rendering/renderers/shared/texture/TextureStyle.ts:17-27]() to generate a unique `_resourceId` based on its current style properties, allowing for caching of sampler objects on the GPU.

Sources: [src/rendering/renderers/gpu/shader/BindGroup.ts:30-140](), [src/rendering/renderers/gpu/GpuEncoderSystem.ts:132-145](), [src/rendering/renderers/shared/shader/UniformGroup.ts:88-100](), [src/rendering/renderers/gpu/shader/BindGroup.ts:67-86](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:65-82](), [src/rendering/renderers/shared/shader/Shader.ts:163-170](), [src/rendering/renderers/gl/shader/GlShaderSystem.ts:77-96](), [src/rendering/renderers/gl/shader/GlShaderSystem.ts:113-157](), [src/rendering/renderers/gl/buffer/GlBufferSystem.ts:141-187](), [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:85-87](), [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:62-63](), [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:101-101](), [src/rendering/renderers/shared/texture/TextureStyle.ts:78-80](), [src/rendering/renderers/shared/texture/TextureStyle.ts:82-86](), [src/rendering/renderers/shared/texture/TextureStyle.ts:17-27]()

## Garbage Collection and Pooling

PixiJS uses several systems to prevent memory leaks and reduce allocation overhead.

### GCManagedHash

Both `GlTextureSystem`, `GpuTextureSystem`, `GlGeometrySystem`, and `GpuBufferSystem` use `GCManagedHash` to track resources. This utility monitors resource usage and triggers `onUnload` callbacks when resources are no longer needed.
- `GCManagedHash` is initialized with a `renderer`, `type` (e.g., 'resource'), `onUnload` callback, and `name`. [src/utils/data/GCManagedHash.ts:1-10]()
- For `GlGeometrySystem`, `_managedGeometries` tracks `Geometry` instances and calls `onGeometryUnload` when a geometry is no longer used. [src/rendering/renderers/gl/geometry/GlGeometrySystem.ts:94-99]()
- For `GpuBufferSystem`, `_managedBuffers` tracks `Buffer` instances and calls `onBufferUnload`. [src/rendering/renderers/gpu/buffer/GpuBufferSystem.ts:53-58]()

Sources: [src/rendering/renderers/gl/texture/GlTextureSystem.ts:76-81](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:84-89](), [src/rendering/renderers/gl/geometry/GlGeometrySystem.ts:94-99](), [src/rendering/renderers/gpu/buffer/GpuBufferSystem.ts:53-58](), [src/utils/data/GCManagedHash.ts:1-10]()

### Resource Pooling

- **Batch Pool**: `Batcher` uses an internal `batchPool` to reuse `Batch` instructions, reducing object creation during the rendering loop. [src/rendering/batcher/shared/Batcher.ts:79-107]()
- **Graphics Context Pool**: `GpuGraphicsContext` uses `BigPool` to recycle `BatchableGraphics` and `GraphicsContextRenderData`. [src/scene/graphics/shared/GraphicsContextSystem.ts:42-65]()
- **Canvas Pool**: `CanvasPool` is used by texture systems to reuse canvas elements for texture generation. [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:6]()

Sources: [src/rendering/batcher/shared/Batcher.ts:82-96](), [src/scene/graphics/shared/GraphicsContextSystem.ts:29-73]()

---

# Page: Texture System

# Texture System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/rendering/renderers/gl/texture/GlTexture.ts
- src/rendering/renderers/gl/texture/uploaders/GLTextureUploader.ts
- src/rendering/renderers/gl/texture/uploaders/glUploadImageResource.ts
- src/rendering/renderers/gl/texture/uploaders/glUploadVideoResource.ts
- src/rendering/renderers/gpu/renderTarget/GpuRenderTargetSystem.ts
- src/rendering/renderers/gpu/texture/uploaders/gpuUploadImageSource.ts
- src/rendering/renderers/gpu/texture/uploaders/gpuUploadVideoSource.ts
- src/rendering/renderers/shared/background/BackgroundSystem.ts
- src/rendering/renderers/shared/texture/Texture.ts
- src/rendering/renderers/shared/texture/TextureGCSystem.ts
- src/rendering/renderers/shared/texture/TexturePool.ts
- src/rendering/renderers/shared/texture/__tests__/VideoSource.test.ts
- src/rendering/renderers/shared/texture/sources/CanvasSource.ts
- src/rendering/renderers/shared/texture/sources/ImageSource.ts
- src/rendering/renderers/shared/texture/sources/VideoSource.ts
- src/rendering/renderers/shared/view/ViewSystem.ts

</details>



The Texture System is the resource management layer responsible for handling all texture resources from creation to GPU binding. It manages the complete lifecycle of textures including `TextureSource` creation, GPU uploading, sampling configuration, and memory management across WebGL and WebGPU backends. The system provides a unified interface for texture operations while handling backend-specific optimizations and resource cleanup.

The system consists of three main components: `TextureSource` (holds image data), `Texture` (defines usage frames), and `TextureStyle` (controls GPU sampling), along with renderer-specific systems (`GlTextureSystem`, `GpuTextureSystem`) and resource management utilities (`TexturePool`, garbage collectors).

## Core Components

The Texture System is built around several key components that work together to provide a unified interface for texture management.

### System Architecture

```mermaid
graph TB
    subgraph "Core Texture Classes"
        TS["TextureSource<br/>_resourceType: textureSource<br/>uid, _resourceId<br/>uploadMethodId"]
        T["Texture<br/>source: TextureSource<br/>frame: Rectangle<br/>uvs: UVs"]
        TST["TextureStyle<br/>_resourceType: textureSampler<br/>addressMode, scaleMode"]
    end
    
    subgraph "Renderer Systems"
        GTS["GlTextureSystem<br/>_managedTextures<br/>bind(), getGlSource()"]
        GPS["GpuTextureSystem<br/>_managedTextures<br/>getGpuSource()"]
    end
    
    subgraph "Resource Management"
        TP["TexturePool<br/>getOptimalTexture()<br/>returnTexture()"]
        TGC["TextureGCSystem<br/>count, maxIdle<br/>run()"]
    end
    
    subgraph "GPU Resources"
        GLT["GlTexture<br/>texture: WebGLTexture"]
        GPUT["GPUTexture"]
        BG["BindGroup<br/>resources<br/>_key"]
    end
    
    T --> TS
    TS --> TST
    
    GTS --> TS
    GPS --> TS
    
    GTS --> GLT
    GPS --> GPUT
    GPS --> BG
    
    TP --> T
    TGC --> TS
```

Sources: [src/rendering/renderers/shared/texture/Texture.ts:143-227](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:103-210](), [src/rendering/renderers/shared/texture/TextureStyle.ts:82-164](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:35-81](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:53-102]()

### Texture Class

The `Texture` class is the main interface developers interact with. It represents an image or part of an image that can be used for rendering. Each texture contains a reference to a `TextureSource` (which holds the actual image data) along with information about which portion of the source to use (frame) and how it's mapped to surfaces (UVs). [src/rendering/renderers/shared/texture/Texture.ts:143-147]()

Key features of the `Texture` class:
- References a `TextureSource` that contains the actual image data [src/rendering/renderers/shared/texture/Texture.ts:168-168]()
- Defines a frame rectangle to use a specific portion of the source [src/rendering/renderers/shared/texture/Texture.ts:196-196]()
- Maintains UV coordinates for mapping the texture onto surfaces [src/rendering/renderers/shared/texture/Texture.ts:179-179]()
- Supports rotation and trimming for optimized texture atlases [src/rendering/renderers/shared/texture/Texture.ts:177-177]()
- Can be created from various sources (images, canvases, videos) via `Texture.from()` [src/rendering/renderers/shared/texture/Texture.ts:155-155]()

```mermaid
flowchart TD
    A["Texture.from()"] --> B{"Source Type"}
    B -->|"Image"| C["ImageSource"]
    B -->|"Canvas"| D["CanvasSource"]
    B -->|"Video"| E["VideoSource"]
    B -->|"Buffer"| F["BufferImageSource"]
    C & D & E & F --> G["TextureSource"]
    G --> H["Texture"]
```

Sources: [src/rendering/renderers/shared/texture/Texture.ts:143-227](), [src/rendering/renderers/shared/texture/utils/textureFrom.ts:12-100]()

### TextureSource Class

The `TextureSource` class manages the actual image resource and handles uploading it to the GPU. It implements the `BindResource` interface with `_resourceType = 'textureSource'`. [src/rendering/renderers/shared/texture/sources/TextureSource.ts:112-146]()

It extends `EventEmitter` to notify systems of changes:
- Emits `'update'` when pixel data changes [src/rendering/renderers/shared/texture/sources/TextureSource.ts:105-105]()
- Emits `'resize'` when dimensions change [src/rendering/renderers/shared/texture/sources/TextureSource.ts:108-108]()
- Emits `'styleChange'` when sampling parameters change [src/rendering/renderers/shared/texture/sources/TextureSource.ts:109-109]()
- Emits `'destroy'` and `'unload'` for lifecycle management [src/rendering/renderers/shared/texture/sources/TextureSource.ts:106-107]()

#### Upload Method System

The texture system uses a pluggable upload architecture where different types of resources use specialized upload handlers. Both `GlTextureSystem` and `GpuTextureSystem` maintain registries of these upload handlers, selected based on the source's `uploadMethodId` property. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:84-94](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:91-101]()

| Upload Method | Description | Source Types |
|---------------|-------------|--------------|
| `image` | Standard image resources | `ImageSource` |
| `buffer` | Raw pixel data buffers | `BufferImageSource` |
| `video` | Video frame resources | `VideoSource` |
| `compressed` | Compressed texture formats | Compressed textures |

Sources: [src/rendering/renderers/shared/texture/sources/TextureSource.ts:103-210](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:84-94](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:91-101]()

## Texture Management

The `Texture Management` child page covers the details of class relationships and lifecycle.

For details, see [Texture Management](#6.1).

### Key Concepts in Management:
- **Lifecycle**: How textures move from creation to destruction. [src/rendering/renderers/shared/texture/sources/TextureSource.ts:446-500]()
- **Specialized Sources**: Handling of `VideoSource`, `CanvasSource`, and `BufferImageSource`. [src/rendering/renderers/shared/texture/sources/VideoSource.ts:59-82](), [src/rendering/renderers/shared/texture/sources/BufferImageSource.ts:14-25]()
- **Resolution**: Managing `pixelWidth/Height` vs logical `width/height`. [src/rendering/renderers/shared/texture/sources/TextureSource.ts:164-178]()

## GPU Texture Handling

The `GPU Texture Handling` child page details how the renderers interact with the GPU.

For details, see [GPU Texture Handling](#6.2).

### Key Concepts in GPU Handling:
- **Binding**: How `GlTextureSystem` and `GpuTextureSystem` bind textures to the pipeline. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:133-155](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:235-253]()
- **Uploading**: The process of moving CPU-side resources to GPU memory via `GLTextureUploader` and `GpuTextureUploader`. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:295-307](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:169-185]()
- **Garbage Collection**: The `GCManagedHash` and `TextureGCSystem` which prune unused GPU resources. Note that `TextureGCSystem` is deprecated in favor of the more general `GCSystem`. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:76-81](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:84-89](), [src/rendering/renderers/shared/texture/TextureGCSystem.ts:45-47]()

## Texture Styles and Sampling

The `TextureStyle` class defines how a texture is sampled when rendered. It implements the `BindResource` interface with `_resourceType = 'textureSampler'`. [src/rendering/renderers/shared/texture/TextureStyle.ts:82-90]()

It controls properties like:
- **Address Mode**: Handling of coordinates outside 0-1 (clamp, repeat, mirror). [src/rendering/renderers/shared/texture/TextureStyle.ts:114-117]()
- **Scale Mode**: Interpolation method (nearest, linear). [src/rendering/renderers/shared/texture/TextureStyle.ts:102-102]()
- **Mipmap Filter**: Blending between mipmap levels. [src/rendering/renderers/shared/texture/TextureStyle.ts:105-105]()

Sources: [src/rendering/renderers/shared/texture/TextureStyle.ts:82-164]()

## Advanced Features

### Mipmapping
The system supports automatic mipmap generation during upload. For WebGPU, this is handled by `GpuMipmapGenerator`. [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:187-197]() For WebGL, it uses native `gl.generateMipmap`. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:310-317]()

### Texture Pooling
`TexturePool` provides a mechanism to reuse textures of similar dimensions and formats, reducing the overhead of frequent allocations and deallocations, especially for temporary render targets. The pool buckets textures by size, flags, format, and scale mode. [src/rendering/renderers/shared/texture/TexturePool.ts:19-171]()

```mermaid
graph TD
    A[Request Texture] --> B{TexturePool.getOptimalTexture()};
    B --> C{Check Buckets};
    C -- "Found" --> D[Return Existing Texture];
    C -- "Not Found" --> E[Create New Texture];
    E --> D;
    D --> F[Use Texture];
    F --> G[Return Texture];
    G --> H{TexturePool.returnTexture()};
    H --> I[Add to Buckets];
```

Sources: [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:187-197](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:310-317](), [src/rendering/renderers/shared/texture/TexturePool.ts:19-171]()

---

# Page: Texture Management

# Texture Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/rendering/renderers/gl/texture/GlTexture.ts
- src/rendering/renderers/gl/texture/uploaders/GLTextureUploader.ts
- src/rendering/renderers/gl/texture/uploaders/glUploadImageResource.ts
- src/rendering/renderers/gl/texture/uploaders/glUploadVideoResource.ts
- src/rendering/renderers/gpu/renderTarget/GpuRenderTargetSystem.ts
- src/rendering/renderers/gpu/texture/uploaders/gpuUploadImageSource.ts
- src/rendering/renderers/gpu/texture/uploaders/gpuUploadVideoSource.ts
- src/rendering/renderers/shared/background/BackgroundSystem.ts
- src/rendering/renderers/shared/extract/GenerateTextureSystem.ts
- src/rendering/renderers/shared/texture/RenderTexture.ts
- src/rendering/renderers/shared/texture/Texture.ts
- src/rendering/renderers/shared/texture/TextureGCSystem.ts
- src/rendering/renderers/shared/texture/TextureMatrix.ts
- src/rendering/renderers/shared/texture/TexturePool.ts
- src/rendering/renderers/shared/texture/__tests__/ExternalSource.test.ts
- src/rendering/renderers/shared/texture/__tests__/GenerateTexture.test.ts
- src/rendering/renderers/shared/texture/__tests__/VideoSource.test.ts
- src/rendering/renderers/shared/texture/sources/CanvasSource.ts
- src/rendering/renderers/shared/texture/sources/ExternalSource.ts
- src/rendering/renderers/shared/texture/sources/ImageSource.ts
- src/rendering/renderers/shared/texture/sources/VideoSource.ts
- src/rendering/renderers/shared/view/ViewSystem.ts
- tests/visual/scenes/mask/alpha-mask-multiple-render-to-texture.scene.ts
- tests/visual/scenes/textures/external-source-texture-update.scene.ts
- tests/visual/scenes/textures/external-source-texture.scene.ts
- tests/visual/snapshots/alpha-mask-multiple-render-to-texture-scene-ts-webgl1.png
- tests/visual/snapshots/alpha-mask-multiple-render-to-texture-scene-ts-webgl2.png
- tests/visual/snapshots/alpha-mask-multiple-render-to-texture-scene-ts-webgpu.png
- tests/visual/snapshots/external-source-texture-scene-ts-webgl1.png
- tests/visual/snapshots/external-source-texture-scene-ts-webgl2.png
- tests/visual/snapshots/external-source-texture-scene-ts-webgpu.png
- tests/visual/snapshots/external-source-texture-update-scene-ts-webgl1.png
- tests/visual/snapshots/external-source-texture-update-scene-ts-webgl2.png
- tests/visual/snapshots/external-source-texture-update-scene-ts-webgpu.png

</details>



This document covers the core texture management system in PixiJS, focusing on the `TextureSource` and `Texture` classes, their relationship, and lifecycle management. These classes form the foundation of how PixiJS handles image data and texture coordinates for rendering.

For information about GPU-specific texture handling including upload strategies and GPU resource management, see GPU Texture Handling.

## Core Architecture Overview

The texture management system is built around two primary classes that work together to provide a complete texturing solution:

Title: Texture Management Class Relationships
```mermaid
graph TD
    subgraph "Core Texture Classes"
        TS["TextureSource (src/rendering/renderers/shared/texture/sources/TextureSource.ts)"]
        T["Texture (src/rendering/renderers/shared/texture/Texture.ts)"]
    end
    
    subgraph "Resource Types"
        IMG["ImageSource (src/rendering/renderers/shared/texture/sources/ImageSource.ts)"]
        CANVAS["CanvasSource (src/rendering/renderers/shared/texture/sources/CanvasSource.ts)"]
        VIDEO["VideoSource (src/rendering/renderers/shared/texture/sources/VideoSource.ts)"]
        BUFFER["BufferImageSource (src/rendering/renderers/shared/texture/sources/BufferImageSource.ts)"]
        EXTERNAL["ExternalSource (src/rendering/renderers/shared/texture/sources/ExternalSource.ts)"]
    end
    
    subgraph "Display Properties"
        FRAME["frame: Rectangle (src/maths/shapes/Rectangle.ts)"]
        UVS["uvs: UVs (src/rendering/renderers/shared/texture/Texture.ts)"]
        MATRIX["TextureMatrix (src/rendering/renderers/shared/texture/TextureMatrix.ts)"]
    end
    
    subgraph "Styling"
        STYLE["TextureStyle (src/rendering/renderers/shared/texture/TextureStyle.ts)"]
    end
    
    IMG --> TS
    CANVAS --> TS
    VIDEO --> TS
    BUFFER --> TS
    EXTERNAL --> TS
    
    TS --> T
    TS --> STYLE
    T --> FRAME
    T --> UVS
    T --> MATRIX
```

Sources: [src/rendering/renderers/shared/texture/sources/TextureSource.ts:94-102](), [src/rendering/renderers/shared/texture/Texture.ts:143-146](), [src/rendering/renderers/shared/texture/TextureStyle.ts:11-20]()

## TextureSource: The Data Container

`TextureSource` serves as the fundamental container for texture data and GPU-related properties. It implements the `BindResource` interface, making it bindable to GPU shaders, and extends `EventEmitter` for lifecycle notifications.

### Core Properties and Functionality

Title: TextureSource Internal Structure
```mermaid
graph TB
    subgraph "TextureSource Structure"
        RESOURCE["resource: T (Line 184)"]
        DIMENSIONS["pixelWidth: number (Line 165)<br/>pixelHeight: number (Line 167)<br/>width: number (Line 173)<br/>height: number (Line 178)"]
        GPU_PROPS["format: TEXTURE_FORMATS (Line 207)<br/>mipLevelCount: number (Line 236)<br/>sampleCount: number (Line 241)<br/>alphaMode: ALPHA_MODES (Line 253)"]
        UPLOAD["uploadMethodId: string (Line 159)"]
        STYLE["style: TextureStyle (Line 260)"]
    end
    
    subgraph "Key Functions"
        UPDATE["update() (Line 382)"]
        RESIZE["resize() (Line 321)"]
        DESTROY["destroy() (Line 399)"]
        UNLOAD["unload() (Line 417)"]
    end
    
    RESOURCE --> DIMENSIONS
    DIMENSIONS --> GPU_PROPS
    GPU_PROPS --> UPLOAD
    UPLOAD --> STYLE
    
    UPDATE --> RESIZE
    RESIZE --> DESTROY
    DESTROY --> UNLOAD
```

Sources: [src/rendering/renderers/shared/texture/sources/TextureSource.ts:103-112](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:152-263](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:382-427]()

The `TextureSource` class manages the resolution-aware dimension system where:
- `pixelWidth`/`pixelHeight`: Actual pixel dimensions [src/rendering/renderers/shared/texture/sources/TextureSource.ts:165-167]().
- `width`/`height`: Logical dimensions accounting for resolution [src/rendering/renderers/shared/texture/sources/TextureSource.ts:173-178]().
- Resolution scaling: `width = pixelWidth / resolution` [src/rendering/renderers/shared/texture/sources/TextureSource.ts:171-172]().

### Specialized Sources

PixiJS provides several specialized `TextureSource` implementations to handle different types of image data:

| Class | Resource Type | Upload ID | Key Features |
|---|---|---|---|
| `VideoSource` | `HTMLVideoElement` | `"video"` | Handles playback, looping, and frame updates via `requestVideoFrameCallback` [src/rendering/renderers/shared/texture/sources/VideoSource.ts:59-210](). It supports `autoLoad`, `autoPlay`, `updateFPS`, `crossorigin`, `loop`, `muted`, `playsinline`, `preload`, and `alphaMode` options [src/rendering/renderers/shared/texture/sources/VideoSource.ts:26-47](). |
| `BufferImageSource` | `TypedArray` | `"buffer"` | Uploads raw pixel data directly to the GPU [src/rendering/renderers/shared/texture/sources/BufferImageSource.ts:10-15](). |
| `ImageSource` | `ImageBitmap`, `HTMLCanvasElement`, `OffscreenCanvas`, `ICanvas`, `VideoFrame`, `HTMLImageElement`, `HTMLVideoElement` | `"image"` | Standard wrapper for browser-supported image formats [src/rendering/renderers/shared/texture/sources/ImageSource.ts:10-27](). It automatically garbage collects unused resources [src/rendering/renderers/shared/texture/sources/ImageSource.ts:44-44](). |
| `CanvasSource` | `ICanvas` | `"image"` | Manages an `ICanvas` (e.g., `HTMLCanvasElement` or `OffscreenCanvas`) as a texture source. It supports `autoDensity` for CSS scaling and provides a `context2D` for drawing [src/rendering/renderers/shared/texture/sources/CanvasSource.ts:33-41](). The canvas is resized based on `width`, `height`, and `resolution` [src/rendering/renderers/shared/texture/sources/CanvasSource.ts:98-108](). |
| `ExternalSource` | `GPUExternalTexture` | `"external"` | Wraps a `GPUExternalTexture` for WebGPU, allowing efficient use of video frames without copying data [src/rendering/renderers/shared/texture/sources/ExternalSource.ts:10-15](). |

Sources: [src/rendering/renderers/shared/texture/sources/VideoSource.ts:88](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:84-94](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:91-102](), [src/rendering/renderers/shared/texture/sources/VideoSource.ts:26-47](), [src/rendering/renderers/shared/texture/sources/BufferImageSource.ts:10-15](), [src/rendering/renderers/shared/texture/sources/ImageSource.ts:10-27](), [src/rendering/renderers/shared/texture/sources/ImageSource.ts:44-44](), [src/rendering/renderers/shared/texture/sources/CanvasSource.ts:33-41](), [src/rendering/renderers/shared/texture/sources/CanvasSource.ts:98-108](), [src/rendering/renderers/shared/texture/sources/ExternalSource.ts:10-15]()

## Texture: The Display Wrapper

`Texture` wraps a `TextureSource` and adds display-specific functionality like frame rectangles for sprite sheets, UV coordinates, and default anchors.

### Frame and UV Management

Title: Texture Frame and UV System
```mermaid
graph LR
    subgraph "Texture Rectangles"
        FRAME["frame: Rectangle (Line 196)"]
        ORIG["orig: Rectangle (Line 198)"]
        TRIM["trim: Rectangle (Line 200)"]
    end
    
    subgraph "UV Coordinates"
        UVS["uvs: UVs (Line 179)"]
    end
    
    subgraph "Transformation"
        ROTATE["rotate: number (Line 177)"]
        MATRIX["TextureMatrix (src/rendering/renderers/shared/texture/TextureMatrix.ts)"]
    end
    
    FRAME --> UVS
    ORIG --> UVS
    TRIM --> UVS
    ROTATE --> UVS
    UVS --> MATRIX
```

Sources: [src/rendering/renderers/shared/texture/Texture.ts:177-203](), [src/rendering/renderers/shared/texture/Texture.ts:299-307]()

### UV Calculation Process

The `updateUvs()` method calculates texture coordinates based on frame dimensions and rotation:
1. **Normal UV calculation**: Maps the `frame` rectangle to normalized `0..1` coordinates relative to the `TextureSource` [src/rendering/renderers/shared/texture/Texture.ts:322-334]().
2. **Rotated UV calculation**: Uses `groupD8` to compensate for rotations (e.g., from TexturePacker) [src/rendering/renderers/shared/texture/Texture.ts:336-373]().
3. **Dynamic updates**: Automatically recalculates when frame or source dimensions change if `dynamic` is true [src/rendering/renderers/shared/texture/Texture.ts:70-79]().

Sources: [src/rendering/renderers/shared/texture/Texture.ts:322-373]()

## TextureMatrix

The `TextureMatrix` class [src/rendering/renderers/shared/texture/TextureMatrix.ts:23-24]() controls UV mapping from the `Texture`'s normal space to the `TextureSource`'s normal space. It accounts for `trim` and `rotate` properties of the `Texture` and can contain clamp settings for `Mesh` and `TilingSprite`.

Key properties:
- `mapCoord`: A `Matrix` that transforms texture region coordinates to texture coordinates [src/rendering/renderers/shared/texture/TextureMatrix.ts:29-32]().
- `clampOffset`: Adjusts frame clamping, useful for smoother borders [src/rendering/renderers/shared/texture/TextureMatrix.ts:37-40]().
- `clampMargin`: Adjusts frame clamping, useful for transparent trimmed textures in atlases [src/rendering/renderers/shared/texture/TextureMatrix.ts:41-45]().
- `uClampFrame`: Normalized clamp region coordinates [src/rendering/renderers/shared/texture/TextureMatrix.ts:48-51]().
- `uClampOffset`: Normalized clamp offset [src/rendering/renderers/shared/texture/TextureMatrix.ts:54-54]().

The `update()` method recalculates `mapCoord`, `uClampFrame`, and `uClampOffset` whenever the associated `Texture` changes [src/rendering/renderers/shared/texture/TextureMatrix.ts:159-202](). It listens for `update` events from the `Texture` to trigger these recalculations [src/rendering/renderers/shared/texture/TextureMatrix.ts:108-110]().

Sources: [src/rendering/renderers/shared/texture/TextureMatrix.ts:23-24](), [src/rendering/renderers/shared/texture/TextureMatrix.ts:29-32](), [src/rendering/renderers/shared/texture/TextureMatrix.ts:37-40](), [src/rendering/renderers/shared/texture/TextureMatrix.ts:41-45](), [src/rendering/renderers/shared/texture/TextureMatrix.ts:48-51](), [src/rendering/renderers/shared/texture/TextureMatrix.ts:54-54](), [src/rendering/renderers/shared/texture/TextureMatrix.ts:159-202](), [src/rendering/renderers/shared/texture/TextureMatrix.ts:108-110]()

## RenderTexture

`RenderTexture` is a specialized `Texture` that can be used as a rendering target. Instead of being backed by an image or canvas, it's backed by a `TextureSource` that is configured to be a render target. This allows rendering a scene or a portion of it into a texture, which can then be used like any other texture.

`RenderTexture` extends `Texture` and provides methods to resize the underlying `TextureSource` [src/rendering/renderers/shared/texture/RenderTexture.ts:59](). It's commonly used for effects, caching complex display objects, or creating dynamic textures.

Sources: [src/rendering/renderers/shared/texture/RenderTexture.ts:59]()

## TexturePool

The `TexturePool` [src/rendering/renderers/shared/texture/TexturePool.ts:72-72]() is a utility for managing and reusing `Texture` instances, primarily `RenderTexture`s, to reduce memory allocations and improve performance. It's used by systems like `FilterSystem` and `GenerateTextureSystem`.

Key features:
- **Pooling**: Stores idle textures in buckets based on their dimensions, format, scale mode, and other flags [src/rendering/renderers/shared/texture/TexturePool.ts:78-78]().
- **Requesting Textures**: `getTexture(options)` retrieves a texture from the pool or creates a new one if none are available [src/rendering/renderers/shared/texture/TexturePool.ts:180-200]().
- **Returning Textures**: `returnTexture(texture)` returns a texture to the pool for reuse [src/rendering/renderers/shared/texture/TexturePool.ts:209-219]().
- **Screen Size Management**: The pool can size textures based on registered screen sizes using `ScreenSizeRegistry` [src/rendering/renderers/shared/texture/TexturePool.ts:85-85]().
- **Options**: Configurable with `TextureSourceOptions` for default texture properties [src/rendering/renderers/shared/texture/TexturePool.ts:75-75]().

The `GenerateTextureSystem` [src/rendering/renderers/shared/extract/GenerateTextureSystem.ts:168-170]() uses the `TexturePool` to efficiently create `RenderTexture`s from display objects.

Sources: [src/rendering/renderers/shared/texture/TexturePool.ts:72-72](), [src/rendering/renderers/shared/texture/TexturePool.ts:78-78](), [src/rendering/renderers/shared/texture/TexturePool.ts:180-200](), [src/rendering/renderers/shared/texture/TexturePool.ts:209-219](), [src/rendering/renderers/shared/texture/TexturePool.ts:85-85](), [src/rendering/renderers/shared/texture/TexturePool.ts:75-75](), [src/rendering/renderers/shared/extract/GenerateTextureSystem.ts:168-170]()

## CanvasPool

The `CanvasPool` [src/rendering/renderers/shared/texture/CanvasPool.ts:10-10]() is a specialized pool for `ICanvas` elements. It's used to reuse canvas elements, particularly for `CanvasSource` and text rendering, to minimize DOM manipulation and memory allocation.

It provides methods to `getCanvas(id, width, height)` and `returnCanvas(canvas)` [src/rendering/renderers/shared/texture/CanvasPool.ts:26-26]().

Sources: [src/rendering/renderers/shared/texture/CanvasPool.ts:10-10](), [src/rendering/renderers/shared/texture/CanvasPool.ts:26-26]()

## Lifecycle Management

### Creation and Initialization Flow

Title: Texture Initialization Sequence
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant TS as "TextureSource"
    participant T as "Texture"
    participant Style as "TextureStyle"
    participant Renderer as "Gl/GpuTextureSystem"
    
    App->>TS: new TextureSource(options)
    TS->>Style: new TextureStyle(styleOptions)
    TS->>TS: Initialize dimensions (pixelWidth/Height)
    
    App->>T: new Texture({source: textureSource})
    T->>TS: Listen for 'resize' events (Line 273)
    T->>T: updateUvs()
    
    Note over Renderer: First use in rendering
    Renderer->>TS: initSource(source)
    TS->>Renderer: Emit 'update' event
    Renderer->>Renderer: Upload pixels to GPU
```

Sources: [src/rendering/renderers/shared/texture/sources/TextureSource.ts:218-263](), [src/rendering/renderers/shared/texture/Texture.ts:234-276](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:128-131](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:114-117]()

### Garbage Collection Integration

PixiJS uses a `GCSystem` to manage GPU memory. `TextureSource` implements `GCable` [src/rendering/renderers/shared/texture/sources/TextureSource.ts:112]():
- `_gcLastUsed`: Stores the timestamp of the last time the texture was used in a frame [src/rendering/renderers/shared/texture/sources/TextureSource.ts:134]().
- `autoGarbageCollect`: If true, the system will automatically unload the texture from the GPU after a period of inactivity [src/rendering/renderers/shared/texture/sources/TextureSource.ts:88]().
- `onSourceUnload`: The renderers' texture systems listen for unload events to free backend resources [src/rendering/renderers/gl/texture/GlTextureSystem.ts:79](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:87]().

The `TextureGCSystem` [src/rendering/renderers/shared/texture/TextureGCSystem.ts:48-48]() is a deprecated system that was previously responsible for texture garbage collection. Its functionality has been superseded by the more general `GCSystem`.

Sources: [src/rendering/renderers/shared/texture/sources/TextureSource.ts:129-134](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:157-161](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:199-204](), [src/rendering/renderers/shared/texture/TextureGCSystem.ts:48-48]()

### Destruction and Cleanup

When `Texture.destroy()` is called:
1. It emits a `destroy` event [src/rendering/renderers/shared/texture/Texture.ts:381]().
2. It removes listeners from its `TextureSource` [src/rendering/renderers/shared/texture/Texture.ts:384]().
3. If `destroySource` is true, it calls `source.destroy()` [src/rendering/renderers/shared/texture/Texture.ts:389]().

When `TextureSource.destroy()` is called:
1. It emits a `destroy` event for renderers to cleanup GPU memory [src/rendering/renderers/shared/texture/sources/TextureSource.ts:401]().
2. It destroys the internal `TextureStyle` [src/rendering/renderers/shared/texture/sources/TextureSource.ts:404]().
3. It nullifies the `resource` reference to allow CPU garbage collection [src/rendering/renderers/shared/texture/sources/TextureSource.ts:406]().

Sources: [src/rendering/renderers/shared/texture/Texture.ts:379-394](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:399-415]()

---

# Page: GPU Texture Handling

# GPU Texture Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/compressed-textures/__tests__/CompressedTextures.test.ts
- src/compressed-textures/basis/detectBasis.ts
- src/compressed-textures/basis/init.ts
- src/compressed-textures/basis/loadBasis.ts
- src/compressed-textures/basis/types.ts
- src/compressed-textures/basis/utils/createLevelBuffers.ts
- src/compressed-textures/basis/utils/gpuFormatToBasisTranscoderFormat.ts
- src/compressed-textures/basis/worker/basis.worker.ts
- src/compressed-textures/dds/init.ts
- src/compressed-textures/dds/loadDDS.ts
- src/compressed-textures/dds/parseDDS.ts
- src/compressed-textures/ktx/init.ts
- src/compressed-textures/ktx/loadKTX.ts
- src/compressed-textures/ktx/parseKTX.ts
- src/compressed-textures/ktx2/const.ts
- src/compressed-textures/ktx2/init.ts
- src/compressed-textures/ktx2/loadKTX2.ts
- src/compressed-textures/ktx2/types.ts
- src/compressed-textures/ktx2/utils/convertFormatIfRequired.ts
- src/compressed-textures/ktx2/utils/createLevelBuffersFromKTX.ts
- src/compressed-textures/ktx2/utils/getTextureFormatFromKTXTexture.ts
- src/compressed-textures/shared/detectCompressed.ts
- src/compressed-textures/shared/resolveCompressedTextureUrl.ts
- src/rendering/renderers/gl/texture/GlTextureSystem.ts
- src/rendering/renderers/gpu/BindGroupSystem.ts
- src/rendering/renderers/gpu/shader/utils/__tests__/extractStructAndGroups.test.ts
- src/rendering/renderers/gpu/shader/utils/extractStructAndGroups.ts
- src/rendering/renderers/gpu/shader/utils/generateGpuLayoutGroups.ts
- src/rendering/renderers/gpu/texture/GpuTextureSystem.ts
- src/rendering/renderers/shared/texture/sources/TextureSource.ts

</details>



This document covers the low-level GPU texture management systems in PixiJS, including texture uploading, binding, resource management, and garbage collection. It focuses on the `GlTextureSystem` and `GpuTextureSystem` classes that handle GPU-specific texture operations for WebGL and WebGPU respectively.

For information about texture concepts and the `Texture`/`TextureSource` classes, see Texture Management. For broader rendering pipeline context, see Rendering System.

## Architecture Overview

PixiJS manages GPU textures through platform-specific systems that handle the conversion from `TextureSource` objects to actual GPU texture resources. The architecture abstracts GPU differences while providing optimized implementations for both WebGL and WebGPU.

### GPU Texture System Architecture

```mermaid
graph TD
    subgraph "Application Layer"
        TextureSource["TextureSource"]
        Texture["Texture"]
    end
    
    subgraph "GPU Systems"
        GlTextureSystem["GlTextureSystem"]
        GpuTextureSystem["GpuTextureSystem"]
    end
    
    subgraph "GPU Resources"
        GlTexture["GlTexture<br/>(WebGLTexture wrapper)"]
        GPUTextureGpuData["GPUTextureGpuData<br/>(WebGPU native)"]
        WebGLSampler["WebGLSampler"]
        GPUSampler["GPUSampler"]
    end
    
    subgraph "Resource Management"
        GCSystem["GCSystem"]
        GCManagedHash["GCManagedHash"]
        TexturePool["TexturePool"]
    end
    
    TextureSource --> GlTextureSystem
    TextureSource --> GpuTextureSystem
    Texture --> GlTextureSystem
    Texture --> GpuTextureSystem
    
    GlTextureSystem --> GlTexture
    GlTextureSystem --> WebGLSampler
    GpuTextureSystem --> GPUTextureGpuData
    GpuTextureSystem --> GPUSampler
    
    GCSystem --> GlTextureSystem
    GCSystem --> GpuTextureSystem
    GCManagedHash --> GlTextureSystem
    GCManagedHash --> GpuTextureSystem
    TexturePool --> TextureSource
```

Sources: [src/rendering/renderers/gl/texture/GlTextureSystem.ts:35-72](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:53-102](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:103-134]()

## WebGL Texture System

The `GlTextureSystem` manages WebGL textures and samplers, handling texture upload, binding, and WebGL-specific resource management.

### Core Components

The system maintains several key data structures:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `_managedTextures` | `GCManagedHash` tracking active `TextureSource` objects | `initSource()`, `onSourceUnload()` |
| `_glSamplers` | Caches WebGL sampler objects by style | `_getGlSampler()` |
| `_boundTextures` | Tracks currently bound textures per location | `bindSource()`, `_activateLocation()` |
| `_uploads` | Maps upload method IDs to `GLTextureUploader` | `onSourceUpdate()` |

Sources: [src/rendering/renderers/gl/texture/GlTextureSystem.ts:45-95](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:157-175]()

### Texture Initialization and Upload

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TS as "TextureSource"
    participant GTS as "GlTextureSystem"  
    participant GL as "WebGL Context"
    participant Uploader as "GLTextureUploader"
    
    App->>TS: "create TextureSource"
    App->>GTS: "bind(texture, location)"
    GTS->>GTS: "getGlSource(source)"
    
    alt "First time binding"
        GTS->>GTS: "_initSource(source)"
        GTS->>GL: "gl.createTexture()"
        GTS->>GTS: "_managedTextures.add(source)"
        GTS->>TS: "on('update', onSourceUpdate)"
    end
    
    GTS->>GTS: "onSourceUpdate(source)"
    GTS->>GL: "gl.bindTexture(target, texture)"
    GTS->>Uploader: "upload(source, glTexture, gl)"
    
    alt "Auto-generate mipmaps"
        GTS->>GL: "gl.generateMipmap(target)"
    end
```

Sources: [src/rendering/renderers/gl/texture/GlTextureSystem.ts:133-175](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:241-304]()

### Texture Binding and Sampling

The WebGL system handles texture binding across multiple texture units and manages sampler state:

```typescript
// Binding process from GlTextureSystem.bindSource()
public bindSource(source: TextureSource, location = 0): void
{
    const gl = this._gl;

    source._gcLastUsed = this._renderer.gc.now;

    if (this._boundTextures[location] !== source)
    {
        this._boundTextures[location] = source;
        this._activateLocation(location);

        source ||= Texture.EMPTY.source;

        // bind texture and source!
        const glTexture = this.getGlSource(source);

        gl.bindTexture(glTexture.target, glTexture.texture);
    }
}
```

Sources: [src/rendering/renderers/gl/texture/GlTextureSystem.ts:157-175](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:177-196]()

## WebGPU Texture System  

The `GpuTextureSystem` provides WebGPU texture management with modern GPU features like bind groups and texture views.

### Key Differences from WebGL

| Aspect | WebGL (GlTextureSystem) | WebGPU (GpuTextureSystem) |
|--------|------------------------|---------------------------|
| Texture Storage | `GlTexture` wrapper | `GPUTextureGpuData` with `GPUTextureView` |
| Sampling | Managed via `WebGLSampler` | Managed via `GPUSampler` |
| Binding | Unit-based `gl.bindTexture` | `BindGroup` based via `BindGroupSystem` |
| Resource Management | `GCManagedHash` | `GCManagedHash` + `renderer.gc` integration |

Sources: [src/rendering/renderers/gl/texture/GlTextureSystem.ts:5-15](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:29-46](), [src/rendering/renderers/gpu/BindGroupSystem.ts:48-52]()

### Bind Group Management

WebGPU uses bind groups to efficiently group related resources. The `GpuTextureSystem` works with the `BindGroupSystem` to ensure textures are correctly mapped to shader slots.

```mermaid
graph TD
    subgraph "Bind Group Mapping"
        TextureSource["TextureSource"] --> GPUTextureGpuData["GPUTextureGpuData"]
        GPUTextureGpuData --> GPUTextureView["GPUTextureView"]
        TextureStyle["TextureStyle"] --> GPUSampler["GPUSampler"]
    end
    
    subgraph "BindGroupSystem"
        GPUTextureView --> GetBindGroup["getBindGroup(bindGroup, program, groupIndex)"]
        GPUSampler --> GetBindGroup
    end
```

The `BindGroupSystem` creates and caches `GPUBindGroup` objects. The cache key for a bind group includes the resources' unique IDs and the program's layout key to ensure that the bind group exactly matches the shader's expected layout.

```typescript
// From BindGroupSystem.getBindGroup()
public getBindGroup(bindGroup: BindGroup, program: GpuProgram, groupIndex: number): GPUBindGroup
{
    // The cache key must include both the resources AND the program layout,
    // because a GPUBindGroup must exactly match its GPUBindGroupLayout.
    // Two programs with different layouts cannot share a GPUBindGroup,
    // even if they use the same resources.
    // Bit shift combines layoutKey and groupIndex into single number (groupIndex < 16)
    const key = `${bindGroup._key}:${(program._layoutKey << 4) | groupIndex}`;
    const entry = this._hash[key];

    // a swept slot holds null rather than being deleted, so this covers both kinds of miss
    if (entry)
    {
        entry._gcLastUsed = this._renderer.gc.now;

        return entry.gpuBindGroup;
    }

    return this._createBindGroup(key, bindGroup, program, groupIndex);
}
```
Sources: [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:29-46](), [src/rendering/renderers/gpu/BindGroupSystem.ts:86-104]()

### Texture Upload Process

The WebGPU system handles texture uploads through specialized uploaders:

```typescript
// From GpuTextureSystem.onSourceUpdate()
protected onSourceUpdate(source: TextureSource): void
{
    const gpuTexture = this.getGpuSource(source);

    // destroyed!
    if (!gpuTexture) return;

    if (this._uploads[source.uploadMethodId])
    {
        this._uploads[source.uploadMethodId].upload(source, gpuTexture, this._gpu);
    }

    if (source.autoGenerateMipmaps && source.mipLevelCount > 1)
    {
        this.onUpdateMipmaps(source);
    }
}
```

Sources: [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:169-185](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:91-101]()

## Texture Upload Methods

Both systems support multiple texture upload methods through specialized uploader modules:

| Upload Method | WebGL Uploader | WebGPU Uploader | Use Case |
|---------------|----------------|-----------------|----------|
| `"image"` | `glUploadImageResource` | `gpuUploadImageResource` | `HTMLImageElement`, `ImageBitmap`, `HTMLCanvasElement` |
| `"buffer"` | `glUploadBufferImageResource` | `gpuUploadBufferImageResource` | Raw typed array data |
| `"video"` | `glUploadVideoResource` | `gpuUploadVideoResource` | `HTMLVideoElement` |  
| `"compressed"` | `glUploadCompressedTextureResource` | `gpuUploadCompressedTextureResource` | Basis, KTX, DDS formats |
| `"cube"` | `createGlUploadCubeTextureResource` | `createGpuUploadCubeTextureResource` | Cube maps |

Sources: [src/rendering/renderers/gl/texture/GlTextureSystem.ts:84-95](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:91-101]()

## Garbage Collection Systems

PixiJS employs a centralized `GCSystem` to prevent GPU memory leaks by tracking resource usage.

### Texture Garbage Collection

Textures are tracked via `GCManagedHash`. The `TextureSource` stores a `_gcLastUsed` timestamp which is updated every time the texture is bound or used in a batch.

```mermaid
graph TD
    subgraph "GC Lifecycle"
        Bind["Texture bound in GlTextureSystem/GpuTextureSystem"] --> Touch["Update _gcLastUsed = renderer.gc.now"]
        Touch --> Scheduler["GCSystem runs periodic check"]
        Scheduler --> Check{"now - _gcLastUsed > maxIdle?"}
        Check -->|"Yes"| Unload["onUnload callback triggered"]
        Unload --> Destroy["GPU Resource Destroyed"]
    end
```

Sources: [src/rendering/renderers/gl/texture/GlTextureSystem.ts:161-161](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:84-89](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:103-134]()

## Compressed Texture Support

PixiJS supports modern compressed texture formats (Basis, KTX, DDS) through specialized uploaders that handle block-based data.

### Compressed Format Handling

Compressed textures bypass standard pixel-upload paths. In WebGPU, the `GpuTextureSystem` calculates the correct block alignment for the texture descriptor:

```typescript
// From GpuTextureSystem._initSource()
const blockData = blockDataMap[source.format] || { blockBytes: 4, blockWidth: 1, blockHeight: 1 };

const width = Math.ceil(source.pixelWidth / blockData.blockWidth) * blockData.blockWidth;
const height = Math.ceil(source.pixelHeight / blockData.blockHeight) * blockData.blockHeight;
```

The `blockDataMap` provides format-specific block dimensions and byte sizes for compressed textures, ensuring correct GPU texture creation.
Sources: [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:130-149](), [src/rendering/renderers/gpu/texture/uploaders/gpuUploadCompressedTextureResource.ts:9-9]()

### Compressed Texture Loaders

PixiJS provides dedicated loaders for various compressed texture formats, often leveraging Web Workers for transcoding to avoid blocking the main thread.

```mermaid
graph TD
    A[Asset URL] --> B{File Extension?}
    B -- ".basis" --> C[loadBasis]
    B -- ".ktx" --> D[loadKTX]
    B -- ".ktx2" --> E[loadKTX2]

    C --> F[Web Worker: Basis Transcoder]
    D --> G[parseKTX]
    E --> H[Web Worker: KTX2 Transcoder]

    F --> I[CompressedSource Options]
    G --> I
    H --> I

    I --> J[CompressedSource]
    J --> K[createTexture]
    K --> L[Texture]
```

Sources:
- Basis: [src/compressed-textures/basis/loadBasis.ts:21-63](), [src/compressed-textures/basis/worker/basis.worker.ts:112-119]()
- KTX: [src/compressed-textures/ktx/loadKTX.ts:21-67](), [src/compressed-textures/ktx/parseKTX.ts:1-1]()
- KTX2: [src/compressed-textures/ktx2/loadKTX2.ts:23-65](), [src/compressed-textures/ktx2/worker/loadKTX2onWorker.ts:1-1]()
- DDS: [src/compressed-textures/dds/parseDDS.ts:11-49]()

## Texture Pooling

The `TexturePool` class (often used via `Assets` or internal systems) optimizes performance by reusing texture instances of the same size and format, reducing the frequency of expensive GPU allocations.

Sources: [src/rendering/renderers/shared/texture/TexturePool.ts:7-10]()

---

# Page: Text System

# Text System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/scene/graphics/__tests__/Graphics.Destroy.test.ts
- src/scene/graphics/shared/fill/FillGradient.ts
- src/scene/graphics/shared/fill/FillPattern.ts
- src/scene/text-html/BatchableHTMLText.ts
- src/scene/text/TextStyle.ts
- src/scene/text/canvas/BatchableText.ts
- src/scene/text/canvas/CanvasTextSystem.ts
- src/scene/text/utils/generateTextStyleKey.ts
- src/utils/data/uid.ts

</details>



The Text System provides comprehensive text rendering capabilities in PixiJS, supporting rich typography, styling, and multiple rendering backends. It handles text display objects, style management, texture generation, and efficient rendering through canvas-based, bitmap-based, and HTML/SVG-based approaches.

For information about the broader rendering pipeline that text participates in, see [Rendering Pipeline](#3.1). For details about the graphics fill system used by text styling, see [Graphics and Effects](#8).

## Text System Architecture

The text system consists of several interconnected components that work together to render styled text efficiently across different technologies:

```mermaid
graph TB
    subgraph "Display Objects (Scene Graph)"
        TEXT["Text"]
        HTMLTEXT["HTMLText"]
        BITMAPTEXT["BitmapText"]
    end
    
    subgraph "Styling & Data"
        TEXTSTYLE["TextStyle"]
        BITMAPFONT["BitmapFont / DynamicBitmapFont"]
        METRICS["CanvasTextMetrics"]
    end
    
    subgraph "Systems (Renderer)"
        CANVASSYS["CanvasRendererTextSystem"]
        HTMLSYS["HTMLTextSystem"]
        BITMAPMGR["BitmapFontManager"]
    end
    
    subgraph "Batching & GPU"
        BATCHTEXT["BatchableText"]
        BATCHHTML["BatchableHTMLText"]
        SPRITEBATCH["BatchableSprite (Bitmap)"]
    end

    TEXT --> TEXTSTYLE
    HTMLTEXT --> TEXTSTYLE
    BITMAPTEXT --> TEXTSTYLE
    
    TEXTSTYLE --> METRICS
    
    TEXT -.-> CANVASSYS
    HTMLTEXT -.-> HTMLSYS
    BITMAPTEXT -.-> BITMAPMGR
    
    CANVASSYS --> BATCHTEXT
    HTMLSYS --> BATCHHTML
    BITMAPMGR --> SPRITEBATCH
```

The system supports three primary text rendering approaches:
1. **Canvas-based**: Renders text to a temporary canvas to create a texture.
2. **HTML/SVG-based**: Uses the browser's DOM engine to render complex CSS/HTML as an image.
3. **Bitmap-based**: Uses a texture atlas of pre-rendered (or dynamically rendered) glyphs for high-performance rendering.

Sources: [src/scene/text/canvas/CanvasTextSystem.ts:11-25](), [src/scene/text-html/HTMLTextSystem.ts:30-40](), [src/scene/text-bitmap/BitmapFontManager.ts:71-170]()

## Text Style System

The `TextStyle` class provides comprehensive styling options for text rendering, supporting fonts, colors, effects, and layout properties.

### Styling Options
- **Font**: `fontFamily`, `fontSize`, `fontStyle` (normal/italic/oblique), `fontWeight`, and `fontVariant` [src/scene/text/TextStyle.ts:76-230]().
- **Fill & Stroke**: Supports solid colors, `FillGradient` (linear/radial), and `FillPattern` [src/scene/text/TextStyle.ts:42-74]().
- **Effects**: `dropShadow` (color, blur, distance, angle) and standard PixiJS `filters` [src/scene/text/utils/generateTextStyleKey.ts:94-105]().
- **Layout**: `align` (left/center/right/justify), `lineHeight`, `letterSpacing`, `wordWrap`, and `whiteSpace` handling [src/scene/text/TextStyle.ts:8-22]().

For details on advanced styling, gradients, and patterns, see [Text Styling](#7.1).

Sources: [src/scene/text/TextStyle.ts:1-230](), [src/scene/text/utils/generateTextStyleKey.ts:8-26]()

## Text Rendering Backends

PixiJS provides specialized systems for different rendering strategies:

### Canvas Text Rendering
The `CanvasRendererTextSystem` manages text rendered via the Canvas2D API. It utilizes `CanvasTextMetrics` to calculate precise text bounds and line wrapping before drawing to a `TextureSource`.
- **Metrics**: `CanvasTextMetrics.measureText` handles grapheme segmentation and word wrapping [src/scene/text/canvas/CanvasTextMetrics.ts:154-180]().
- **Caching**: Textures are cached based on a unique `styleKey` generated from the style properties [src/scene/text/utils/generateTextStyleKey.ts:35-54]().

Sources: [src/scene/text/canvas/CanvasTextSystem.ts:11-25](), [src/scene/text/utils/generateTextStyleKey.ts:35-54]()

### HTML Text Rendering
The `HTMLTextSystem` leverages the browser's ability to render HTML/CSS.
- **SVG Pipeline**: Converts text and styles into an SVG string, loads it as an image, and uploads it to the GPU [src/scene/text-html/HTMLTextSystem.ts:167-195]().
- **Platform Compatibility**: Handles WebGPU-specific CORS issues and Safari font loading quirks by using temporary canvases when necessary [src/scene/text-html/HTMLTextSystem.ts:43-60]().

Sources: [src/scene/text-html/HTMLTextSystem.ts:43-60](), [src/scene/text-html/HTMLTextSystem.ts:167-195]()

### Bitmap Text Rendering
Managed by `BitmapFontManager`, this system is the most performant for frequently changing text.
- **Static Fonts**: Uses pre-generated XML or text-based font atlases [src/scene/text-bitmap/asset/bitmapFontXMLParser.ts:1-10]().
- **Dynamic Fonts**: `DynamicBitmapFont` generates glyphs on-the-fly as they are needed in the scene, caching them into a texture atlas [src/scene/text-bitmap/DynamicBitmapFont.ts:37-60]().

For details on metrics, layout, and specific renderer implementations, see [Text Rendering](#7.2).

Sources: [src/scene/text-bitmap/DynamicBitmapFont.ts:37-60](), [src/scene/text-bitmap/asset/bitmapFontXMLParser.ts:1-10]()

## Resource and Memory Management

The text system implements sophisticated caching and cleanup to prevent memory leaks:

| Component | Mechanism | File Reference |
|-----------|-----------|----------------|
| **Texture Caching** | `_activeTextures` map tracks textures by `styleKey` | [src/scene/text-html/HTMLTextSystem.ts:50-54]() |
| **Ref Counting** | `usageCount` increments when a text object uses a style; decrements on destroy | [src/scene/text-html/HTMLTextSystem.ts:123-155]() |
| **Texture Pooling** | `TexturePool` and `CanvasPool` are used to recycle resources | [src/scene/text-html/HTMLTextSystem.ts:3-5]() |
| **GPU Data** | `BatchableText` objects hold temporary GPU state for the batcher | [src/scene/text/canvas/BatchableText.ts:4-7]() |

### Layout and Metrics Flow
When text changes, the system performs a layout pass to determine the geometry:

```mermaid
graph LR
    subgraph "Input"
        STR["String Content"]
        STYLE["TextStyle"]
    end
    
    subgraph "Layout Engine"
        TOKEN["textTokenization"]
        WRAP["wordWrap"]
        METRIC["CanvasTextMetrics"]
    end
    
    subgraph "Output"
        LAYDATA["BitmapTextLayoutData"]
        GLYPHS["Char Positions"]
    end

    STR --> TOKEN
    STYLE --> WRAP
    TOKEN --> WRAP
    WRAP --> METRIC
    METRIC --> LAYDATA
    LAYDATA --> GLYPHS
```

Sources: [src/scene/text-bitmap/utils/getBitmapTextLayout.ts:42-61](), [src/scene/text/canvas/CanvasTextMetrics.ts:59-87](), [src/scene/text/canvas/utils/textTokenization.ts:1-10]()

## Performance Considerations
- **Texture Sizes**: PixiJS often rounds text textures to power-of-two (Po2) dimensions for better GPU compatibility [src/scene/text/utils/getPo2TextureFromSource.ts:10-20]().
- **Batching**: Both `Text` and `HTMLText` produce batchable objects (`BatchableText`, `BatchableHTMLText`) that allow multiple text strings to be drawn in a single GPU call if they share a texture atlas or style [src/scene/text/canvas/BatchableText.ts:1-7](), [src/scene/text-html/BatchableHTMLText.ts:9-12]().
- **Bitmap Scaling**: `BitmapText` is scaled via the `fontSize / baseMeasurementFontSize` ratio, avoiding expensive re-renders when simply resizing text [src/scene/text-bitmap/utils/getBitmapTextLayout.ts:53-54]().

Sources: [src/scene/text/utils/getPo2TextureFromSource.ts:10-59](), [src/scene/text-bitmap/utils/getBitmapTextLayout.ts:49-61](), [src/scene/text/canvas/BatchableText.ts:1-7](), [src/scene/text-html/BatchableHTMLText.ts:9-12]()

---

# Page: Text Styling

# Text Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/scene/SceneMixins.d.ts
- src/scene/graphics/__tests__/Graphics.Destroy.test.ts
- src/scene/graphics/shared/fill/FillGradient.ts
- src/scene/graphics/shared/fill/FillPattern.ts
- src/scene/text-bitmap/utils/bitmapTextSplit.ts
- src/scene/text-html/BatchableHTMLText.ts
- src/scene/text-html/HTMLTextStyle.ts
- src/scene/text-html/__tests__/HTMLTextStyle.test.ts
- src/scene/text-split/AbstractSplitText.ts
- src/scene/text-split/SplitBitmapText.ts
- src/scene/text-split/SplitText.ts
- src/scene/text-split/__tests__/SegmentedText.test.ts
- src/scene/text-split/types.ts
- src/scene/text/TextStyle.ts
- src/scene/text/canvas/BatchableText.ts
- src/scene/text/canvas/CanvasTextSystem.ts
- src/scene/text/utils/canvasTextSplit.ts
- src/scene/text/utils/generateTextStyleKey.ts
- src/utils/data/uid.ts
- tests/visual/scenes/text-split/text-leading-whitespace-split.scene.ts
- tests/visual/scenes/text/text-filter-style.scene.ts
- tests/visual/snapshots/bitmap-text-lineheight-scene-ts-webgl1.png
- tests/visual/snapshots/bitmap-text-lineheight-scene-ts-webgl2.png
- tests/visual/snapshots/bitmap-text-lineheight-scene-ts-webgpu.png
- tests/visual/snapshots/text-filter-style-scene-ts-webgl1.png
- tests/visual/snapshots/text-leading-whitespace-split-scene-ts-canvas.png
- tests/visual/snapshots/text-leading-whitespace-split-scene-ts-webgl1.png
- tests/visual/snapshots/text-leading-whitespace-split-scene-ts-webgl2.png
- tests/visual/snapshots/text-leading-whitespace-split-scene-ts-webgpu.png

</details>



The `TextStyle` class provides comprehensive visual formatting for text objects, including advanced styling options like gradients, patterns, and effects. The styling system supports rich visual appearance through fill/stroke configurations, drop shadow properties, and sophisticated layout controls that work consistently across different text rendering backends.

For text rendering implementation details, see Text Rendering. For the broader text system architecture, see Text System.

## TextStyle Class Architecture

The `TextStyle` class manages all visual properties for text objects through a reactive system that automatically updates text appearance when style properties changes. The class integrates with the graphics system to support advanced fills and effects.

#### TextStyle Core Implementation

```mermaid
graph TB
    subgraph "TextStyle Class"
        TextStyle_class["TextStyle"]
        _fill["_fill: ConvertedFillStyle"]
        _stroke["_stroke: ConvertedStrokeStyle"]
        _dropShadow["_dropShadow: TextDropShadow"]
        styleKey["styleKey: string"]
        _tick["_tick: number"]
    end
    
    subgraph "Graphics Integration"
        toFillStyle["toFillStyle()"]
        toStrokeStyle["toStrokeStyle()"]
        FillGradient_class["FillGradient"]
        FillPattern_class["FillPattern"]
    end
    
    subgraph "Text Objects"
        Text_class["Text"]
        HTMLText_class["HTMLText"]
        BitmapText_class["BitmapText"]
    end
    
    subgraph "Rendering Systems"
        CanvasRendererTextSystem["CanvasRendererTextSystem"]
        AbstractTextSystem["AbstractTextSystem"]
        BatchableText["BatchableText"]
    end
    
    TextStyle_class --> _fill
    TextStyle_class --> _stroke
    TextStyle_class --> _dropShadow
    TextStyle_class --> styleKey
    TextStyle_class --> _tick
    
    _fill --> toFillStyle
    _stroke --> toStrokeStyle
    toFillStyle --> FillGradient_class
    toFillStyle --> FillPattern_class
    
    TextStyle_class --> Text_class
    TextStyle_class --> HTMLText_class
    TextStyle_class --> BitmapText_class
    
    CanvasRendererTextSystem --> AbstractTextSystem
    AbstractTextSystem --> BatchableText
```

Sources: [src/scene/text/TextStyle.ts:333-352](), [src/scene/text/TextStyle.ts:10-21](), [src/scene/text/canvas/CanvasTextSystem.ts:11-25](), [src/scene/text/canvas/BatchableText.ts:4-7]()

## Style Property Categories

The `TextStyle` class organizes styling properties into distinct categories, each managing specific aspects of text appearance and behavior.

```mermaid
graph LR
    subgraph "Font Configuration"
        fontFamily["fontFamily"]
        fontSize["fontSize"]
        fontStyle["fontStyle"]
        fontWeight["fontWeight"]
        fontVariant["fontVariant"]
    end
    
    subgraph "Visual Styling"
        fill["fill"]
        stroke["stroke"]
        dropShadow["dropShadow"]
    end
    
    subgraph "Layout Control"
        align["align"]
        lineHeight["lineHeight"]
        letterSpacing["letterSpacing"]
        padding["padding"]
        textBaseline["textBaseline"]
    end
    
    subgraph "Text Flow"
        wordWrap["wordWrap"]
        wordWrapWidth["wordWrapWidth"]
        breakWords["breakWords"]
        whiteSpace["whiteSpace"]
    end
    
    subgraph "Optimization"
        trim["trim"]
        styleKey["styleKey"]
    end
    
    TextStyle_class["TextStyle"] --> Font_Configuration
    TextStyle_class --> Visual_Styling
    TextStyle_class --> Layout_Control
    TextStyle_class --> Text_Flow
    TextStyle_class --> Optimization
```

Sources: [src/scene/text/TextStyle.ts:513-640](), [src/scene/text/TextStyle.ts:814-932](), [src/scene/text/utils/generateTextStyleKey.ts:8-26]()

## Font Configuration Types

The text styling system provides comprehensive font configuration through type-safe definitions that cover all standard font properties.

| Property | Type | Values | Description |
|----------|------|--------|-------------|
| `fontFamily` | `string \| string[]` | Font name(s) | Primary font with fallback options |
| `fontSize` | `number \| string` | Size value | Font size in pixels or CSS units |
| `fontStyle` | `TextStyleFontStyle` | `'normal' \| 'italic' \| 'oblique'` | Font slant style |
| `fontWeight` | `TextStyleFontWeight` | `'normal' \| 'bold' \| '100'-'900'` | Font thickness/boldness |
| `fontVariant` | `TextStyleFontVariant` | `'normal' \| 'small-caps'` | Font capitalization variant |

Sources: [src/scene/text/TextStyle.ts:128-128](), [src/scene/text/TextStyle.ts:177-177](), [src/scene/text/TextStyle.ts:216-230](), [src/scene/text/TextStyle.ts:558-591]()

## Advanced Fill and Stroke Options

The `TextStyle` class supports sophisticated fill and stroke configurations through integration with the graphics system, enabling gradients and patterns.

#### Fill Input Types

The `fill` property accepts various inputs, which are converted into a standard `FillStyle` internally.

```mermaid
graph TB
    subgraph "TextStyleFill Inputs"
        Color_string["string (e.g. 'red')"]
        Hex_number["number (e.g. 0xff0000)"]
        FillGradient_obj["FillGradient"]
        FillPattern_obj["FillPattern"]
        Canvas_types["CanvasGradient | CanvasPattern"]
    end
    
    subgraph "Processing"
        toFillStyle_func["toFillStyle()"]
        toStrokeStyle_func["toStrokeStyle()"]
    end
    
    subgraph "Internal State"
        _fill_prop["_fill: ConvertedFillStyle"]
        _stroke_prop["_stroke: ConvertedStrokeStyle"]
    end
    
    Color_string --> toFillStyle_func
    Hex_number --> toFillStyle_func
    FillGradient_obj --> toFillStyle_func
    FillPattern_obj --> toFillStyle_func
    
    toFillStyle_func --> _fill_prop
    toStrokeStyle_func --> _stroke_prop
```

Sources: [src/scene/text/TextStyle.ts:42-74](), [src/scene/text/TextStyle.ts:10-11]()

#### Gradient Fill Implementation

Gradients in text are created using `FillGradient` objects. They can be linear or radial and support multiple color stops. The `FillGradient` class [src/scene/graphics/shared/fill/FillGradient.ts:140-172]() allows defining gradient type, start/end points or center/radii, and color stops. The `textureSpace` property [src/scene/graphics/shared/fill/FillGradient.ts:39-39]() determines if coordinates are 'global' or 'local'.

```mermaid
graph LR
    subgraph "FillGradient Options"
        LinearGradientOptions["LinearGradientOptions"]
        RadialGradientOptions["RadialGradientOptions"]
        colorStops["colorStops: {offset, color}[]"]
    end
    
    subgraph "Properties"
        type_prop["type: 'linear' | 'radial'"]
        textureSpace["textureSpace: 'local' | 'global'"]
        wrapMode["wrapMode: WRAP_MODE"]
    end
    
    FillGradient["FillGradient"] --> type_prop
    FillGradient --> colorStops
    FillGradient --> textureSpace
```

Sources: [src/scene/graphics/shared/fill/FillGradient.ts:25-112](), [src/scene/graphics/shared/fill/FillGradient.ts:140-172]()

#### Pattern Fill Implementation

Pattern fills use `FillPattern` objects that wrap textures with repetition controls. The `FillPattern` class [src/scene/graphics/shared/fill/FillPattern.ts:140-196]() takes a `Texture` and `repetition` mode. The `repetitionMap` [src/scene/graphics/shared/fill/FillPattern.ts:91-108]() converts repetition modes like `'repeat-x'` into `addressModeU` and `addressModeV` for texture sampling.

```mermaid
graph LR
    subgraph "Pattern Configuration"
        Texture_input["Texture"]
        PatternRepetition["'repeat' | 'repeat-x' | 'repeat-y' | 'no-repeat'"]
    end
    
    subgraph "Repetition Mapping"
        addressModeU["addressModeU"]
        addressModeV["addressModeV"]
    end
    
    FillPattern["FillPattern"] --> Texture_input
    FillPattern --> PatternRepetition
    PatternRepetition --> addressModeU
    PatternRepetition --> addressModeV
```

Sources: [src/scene/graphics/shared/fill/FillPattern.ts:17-36](), [src/scene/graphics/shared/fill/FillPattern.ts:91-108](), [src/scene/graphics/shared/fill/FillPattern.ts:140-196]()

## Style Key Generation and Caching

The `TextStyle` class implements a caching system through automatic style key generation that enables efficient tracking of style changes.

#### Style Key Implementation

The `generateTextStyleKey` function [src/scene/text/utils/generateTextStyleKey.ts:35-54]() creates a unique string representing the current state of a `TextStyle` instance. This is used by the rendering systems to determine if a text texture needs to be regenerated. The key is built by iterating over a predefined set of style properties (`valuesToIterateForKeys` [src/scene/text/utils/generateTextStyleKey.ts:8-26]()) and appending unique identifiers for complex objects like `_fill`, `_stroke`, `dropShadow`, and `filters` [src/scene/text/utils/generateTextStyleKey.ts:48-51](). The `uid` utility [src/utils/data/uid.ts:45-53]() is used to generate unique IDs for various internal objects, including `textStyle` [src/utils/data/uid.ts:35-35]().

```mermaid
graph TB
    subgraph "Key Generation"
        generateTextStyleKey["generateTextStyleKey()"]
        valuesToIterate["valuesToIterateForKeys[]"]
        addFillStyleKey["addFillStyleKey()"]
        addStrokeStyleKey["addStrokeStyleKey()"]
        addDropShadowKey["addDropShadowKey()"]
        addFiltersKey["addFiltersKey()"]
    end
    
    subgraph "Property Sources"
        align["align"]
        fontSize["fontSize"]
        fontFamily["fontFamily"]
        wordWrap["wordWrap"]
        fill_data["_fill data"]
        stroke_data["_stroke data"]
        dropShadow_data["dropShadow data"]
        filters_data["filters data"]
    end
    
    generateTextStyleKey --> valuesToIterate
    generateTextStyleKey --> addFillStyleKey
    generateTextStyleKey --> addStrokeStyleKey
    generateTextStyleKey --> addDropShadowKey
    generateTextStyleKey --> addFiltersKey
    
    valuesToIterate --> align
    valuesToIterate --> fontSize
    valuesToIterate --> fontFamily
    valuesToIterate --> wordWrap
    addFillStyleKey --> fill_data
    addStrokeStyleKey --> stroke_data
    addDropShadowKey --> dropShadow_data
    addFiltersKey --> filters_data
```

Sources: [src/scene/text/utils/generateTextStyleKey.ts:8-54](), [src/scene/text/utils/generateTextStyleKey.ts:56-66](), [src/scene/text/canvas/BatchableText.ts:6-6](), [src/scene/text-html/BatchableHTMLText.ts:13-13](), [src/utils/data/uid.ts:35-35](), [src/utils/data/uid.ts:45-53]()

## SplitText and SplitBitmapText for Animations

While not directly part of the `TextStyle` class, `SplitText` and `SplitBitmapText` are specialized display objects that facilitate animated text effects by splitting text into individual characters or words, each maintaining the base style.

`SplitBitmapText` [src/scene/text-split/SplitBitmapText.ts:145-178]() extends `AbstractSplitText` and uses `bitmapTextSplit` [src/scene/text-bitmap/utils/bitmapTextSplit.ts:1-1]() to segment text. Similarly, `SplitText` [src/scene/text-split/SplitText.ts:1-1]() uses `canvasTextSplit` [src/scene/text/utils/canvasTextSplit.ts:103-106]() for canvas-based text. These classes allow for fine-grained control over individual text segments, enabling complex animations and effects.

#### Text Splitting Flow

```mermaid
graph LR
    subgraph "Input"
        SourceText["Text / BitmapText"]
        Style["TextStyle"]
    end
    
    subgraph "Processing"
        SplitText_logic["SplitText / SplitBitmapText"]
        TextMetrics["CanvasTextMetrics / BitmapTextMetrics"]
        SplitFunction["canvasTextSplit() / bitmapTextSplit()"]
        SegmentGrouping["groupTextSegments()"]
    end
    
    subgraph "Output"
        Container_out["Container"]
        Lines["lines: Container[]"]
        Words["words: Container[]"]
        Chars["chars: Text[] / BitmapText[]"]
    end
    
    SourceText --> SplitText_logic
    Style --> SplitText_logic
    SplitText_logic --> TextMetrics
    TextMetrics --> SplitFunction
    SplitFunction --> SegmentGrouping
    SegmentGrouping --> Container_out
    Container_out --> Lines
    Container_out --> Words
    Container_out --> Chars
```

Sources: [src/scene/text/TextStyle.ts:333-352](), [src/scene/text/TextStyle.ts:703-724](), [src/scene/text-split/SplitBitmapText.ts:145-178](), [src/scene/text-bitmap/utils/bitmapTextSplit.ts:1-1](), [src/scene/text/utils/canvasTextSplit.ts:103-106](), [src/scene/text/utils/canvasTextSplit.ts:46-90]()

## Layout and Measurement

The system includes utilities for measuring text and calculating bounds, which is critical for alignment and word wrapping.

#### HTML Text Measurement

For `HTMLText`, measurement is performed by rendering the content into a hidden DOM element and querying its dimensions.

```mermaid
graph TB
    subgraph "Measurement Pipeline"
        measureHtmlText["measureHtmlText()"]
        domElement["domElement.innerHTML"]
        svgRoot["svgRoot.appendChild"]
    end
    
    subgraph "Calculations"
        scrollWidth["scrollWidth"]
        scrollHeight["scrollHeight"]
        dropShadow_adjust["DropShadow Offset Adjustment"]
    end
    
    measureHtmlText --> domElement
    domElement --> svgRoot
    svgRoot --> scrollWidth
    svgRoot --> scrollHeight
    scrollWidth --> dropShadow_adjust
    scrollHeight --> dropShadow_adjust
```

Sources: [src/scene/text-html/utils/measureHtmlText.ts:19-69]()

## Prepare System Integration

The `PrepareUpload` system ensures that text resources and their associated styles are ready on the GPU before rendering.

| Item Type | Upload Function | Action |
|-----------|-----------------|--------|
| `Text` | `uploadText` | Initializes GPU text via render pipes |
| `HTMLText` | `uploadHTMLText` | Initializes GPU HTML text via render pipes |
| `BitmapText` | `uploadBitmapText` | Initializes GPU bitmap text via render pipes |
| `GraphicsContext` | `uploadGraphicsContext` | Resolves fills (gradients/patterns) to textures |

Sources: [src/prepare/PrepareUpload.ts:23-45](), [src/prepare/PrepareUpload.ts:52-65](), [src/prepare/PrepareUpload.ts:71-94]()

---

# Page: Text Rendering

# Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/maths/__tests__/groupD8.test.ts
- src/maths/matrix/groupD8.ts
- src/rendering/renderers/shared/texture/__tests__/TexturePool.test.ts
- src/scene/text-bitmap/AbstractBitmapFont.ts
- src/scene/text-bitmap/BitmapFont.ts
- src/scene/text-bitmap/BitmapFontManager.ts
- src/scene/text-bitmap/DynamicBitmapFont.ts
- src/scene/text-bitmap/__tests__/BitmapFont.test.ts
- src/scene/text-bitmap/__tests__/BitmapFontManager.test.ts
- src/scene/text-bitmap/__tests__/BitmapText.test.ts
- src/scene/text-bitmap/asset/__tests__/bitmapFontTextParser.test.ts
- src/scene/text-bitmap/asset/__tests__/bitmapFontXMLStringParser.test.ts
- src/scene/text-bitmap/asset/bitmapFontTextParser.ts
- src/scene/text-bitmap/asset/bitmapFontXMLParser.ts
- src/scene/text-bitmap/utils/getBitmapTextLayout.ts
- src/scene/text-html/HTMLTextPipe.ts
- src/scene/text-html/HTMLTextSystem.ts
- src/scene/text-html/__tests__/HTMLText.test.ts
- src/scene/text/__tests__/Text.test.ts
- src/scene/text/__tests__/TextMetrics.test.ts
- src/scene/text/canvas/CanvasTextMetrics.ts
- src/scene/text/canvas/CanvasTextPipe.ts
- src/scene/text/canvas/__tests__/CanvasTextMetrics.test.ts
- src/scene/text/utils/__tests__/getPo2TextureFromSource.test.ts
- src/scene/text/utils/getPo2TextureFromSource.ts
- src/scene/text/utils/updateTextBounds.ts
- tests/utils/loseContext.ts
- tests/visual/assets/fonts/font-spritesheet.json
- tests/visual/assets/fonts/font-spritesheet.png
- tests/visual/assets/fonts/font-text-no-base.fnt
- tests/visual/assets/fonts/font-text-no-base.png
- tests/visual/assets/fonts/font-xml-no-base.fnt
- tests/visual/scenes/text-bitmap/bitmap-text-glyphless-wordbreak.scene.ts
- tests/visual/scenes/text-bitmap/bitmap-text-no-base-xml.scene.ts
- tests/visual/scenes/text-bitmap/bitmap-text-no-base.scene.ts
- tests/visual/scenes/text/text-bounds.scene.ts
- tests/visual/snapshots/bitmap-text-glyphless-wordbreak-scene-ts-webgl1.png
- tests/visual/snapshots/bitmap-text-glyphless-wordbreak-scene-ts-webgl2.png
- tests/visual/snapshots/bitmap-text-glyphless-wordbreak-scene-ts-webgpu.png
- tests/visual/snapshots/bitmap-text-no-base-scene-ts-canvas.png
- tests/visual/snapshots/bitmap-text-no-base-scene-ts-webgl1.png
- tests/visual/snapshots/text-bounds-scene-ts-webgl1.png
- tests/visual/snapshots/text-bounds-scene-ts-webgl2.png
- tests/visual/snapshots/text-bounds-scene-ts-webgpu.png

</details>



This document covers PixiJS's text rendering system, which transforms `Text`, `HTMLText`, and `BitmapText` display objects into GPU-optimized textures or batched geometry. The system provides three primary rendering backends: canvas-based rendering for standard text, HTML/SVG-based rendering for rich text, and a high-performance Bitmap Font system for large volumes of text.

For information about text styling configuration, see [Text Styling (7.1)](). For information about display objects themselves, see [Display Objects (4.2)]().

## Architecture Overview

PixiJS text rendering employs distinct pipelines depending on the text type and performance requirements:

```mermaid
graph TD
    Text["Text Display Object"] --> TextPipe["CanvasTextPipe"]
    HTMLText["HTMLText Display Object"] --> HTMLPipe["HTMLTextPipe"]
    BitmapText["BitmapText Display Object"] --> BitmapPipe["BitmapTextPipe"]
    
    TextPipe --> CanvasSystem["CanvasTextSystem"]
    HTMLPipe --> HTMLSystem["HTMLTextSystem"]
    BitmapPipe --> BitmapManager["BitmapFontManager"]
    
    CanvasSystem --> CanvasGen["Canvas Rendering"]
    HTMLSystem --> SVGGen["SVG Generation"]
    BitmapManager --> Atlas["Texture Atlas / Dynamic Font"]
    
    CanvasGen --> CanvasTex["Canvas Texture"]
    SVGGen --> SVGTex["SVG Image Texture"]
    Atlas --> Glyphs["Glyph Quads"]
    
    CanvasTex --> Batch["Batching System"]
    SVGTex --> Batch
    Glyphs --> Batch
```

**Text Rendering Pipeline Architecture**

The system utilizes three parallel rendering approaches:
- **Canvas Text Rendering**: Uses HTML5 Canvas 2D context for standard text with fills, strokes, and drop shadows.
- **HTML Text Rendering**: Generates SVG markup and converts to images for rich text with HTML-like styling.
- **Bitmap Text Rendering**: Uses pre-rendered or dynamically generated glyph atlases for maximum performance.

Sources: [src/scene/text/canvas/CanvasTextPipe.ts:12-22](), [src/scene/text-html/HTMLTextPipe.ts:16-26](), [src/scene/text-bitmap/BitmapFontManager.ts:18-70]()

## Canvas Text Rendering System

The canvas text rendering system handles standard text rendering through the HTML5 Canvas 2D API. It renders the entire block of text into a single texture.

```mermaid
graph TD
    TextObj["Text Object"] --> Validate["CanvasTextPipe.validateRenderable()"]
    Validate --> StyleKey["text.styleKey"]
    StyleKey --> Cache{{"CanvasTextSystem Cache Hit?"}}
    
    Cache -->|Hit| Reuse["Reuse Existing Texture"]
    Cache -->|Miss| Update["CanvasTextPipe._updateGpuText()"]
    
    Update --> CanvasSystem["CanvasTextSystem.getManagedTexture()"]
    CanvasSystem --> RenderCanvas["Render to Canvas"]
    
    RenderCanvas --> Po2Texture["getPo2TextureFromSource()"]
    Po2Texture --> FinalTexture["Final Texture"]
    
    FinalTexture --> BatchableText["BatchableText"]
    Reuse --> BatchableText
```

**Canvas Text Rendering Flow**

The `CanvasTextPipe` manages the lifecycle of text textures on the GPU. It tracks resolution changes and style updates to determine when a re-render is necessary.

| Component | Responsibility |
|-----------|---------------|
| `CanvasTextPipe` | Validates renderables and coordinates texture updates. [src/scene/text/canvas/CanvasTextPipe.ts:12-37]() |
| `CanvasTextSystem` | Manages the global cache of canvas-generated textures. |
| `CanvasTextMetrics` | Measures text dimensions and handles word wrapping/line breaking. [src/scene/text/canvas/CanvasTextMetrics.ts:59-177]() |
| `BatchableText` | A specialized `BatchableElement` that holds the generated texture and bounds. [src/scene/text/canvas/BatchableText.ts:1-7]() |

Sources: [src/scene/text/canvas/CanvasTextPipe.ts:49-80](), [src/scene/text/canvas/CanvasTextMetrics.ts:59-132]()

## HTML Text Rendering System  

The HTML text rendering system creates SVG images for complex text layouts, allowing for CSS-based styling and HTML tags.

```mermaid
graph TD
    HTMLTextObj["HTMLText Object"] --> ValidateHTML["HTMLTextPipe.validateRenderable()"]
    ValidateHTML --> AsyncUpdate["HTMLTextPipe._updateGpuText() async"]
    
    AsyncUpdate --> HTMLSystem["HTMLTextSystem.getTexturePromise()"]
    HTMLSystem --> MeasureText["measureHtmlText()"]
    MeasureText --> CreateSVG["getSVGUrl()"]
    
    CreateSVG --> LoadSVG["loadSVGImage()"]
    LoadSVG --> WebGPUCheck{{"WebGPU Renderer?"}}
    
    WebGPUCheck -->|Yes| CanvasWorkaround["getTemporaryCanvasFromImage()"]
    WebGPUCheck -->|No| DirectTexture["Direct ImageSource"]
    
    CanvasWorkaround --> FinalHTMLTexture["Final Texture"]
    DirectTexture --> FinalHTMLTexture
    
    FinalHTMLTexture --> BatchableHTML["BatchableHTMLText"]
```

**HTML Text Rendering Flow**

The HTML text system requires asynchronous processing because SVG images must be loaded before they can be uploaded to the GPU.

- **WebGPU Workaround**: In WebGPU, SVGs cannot be uploaded directly due to CORS/security restrictions in some browsers. PixiJS draws the SVG to a temporary canvas first. [src/scene/text-html/HTMLTextSystem.ts:42-47]()
- **Reference Counting**: Textures are shared between `HTMLText` objects with identical styles using a reference counting system in `HTMLTextSystem`. [src/scene/text-html/HTMLTextSystem.ts:75-101]()

Sources: [src/scene/text-html/HTMLTextPipe.ts:102-149](), [src/scene/text-html/HTMLTextSystem.ts:30-155]()

## Bitmap Font System

The Bitmap Font system provides the highest performance by rendering individual characters as quads from a texture atlas.

### Static vs. Dynamic Fonts
1. **Static Bitmap Fonts**: Pre-loaded XML or text-based font files where all characters are already rendered into an atlas. `BitmapFont` is used for this. [src/scene/text-bitmap/BitmapFont.ts:127-205]()
2. **Dynamic Bitmap Fonts**: Characters are rendered to an atlas on-demand using a canvas as they are encountered in text strings. `DynamicBitmapFont` is used for this. [src/scene/text-bitmap/DynamicBitmapFont.ts:37-134]()

```mermaid
graph TD
    BT["BitmapText Object"] --> Layout["getBitmapTextLayout()"]
    Layout --> Chars["resolveCharacters()"]
    
    Chars --> FontType{{"Is Dynamic?"}}
    FontType -->|Yes| Ensure["DynamicBitmapFont.ensureCharacters()"]
    FontType -->|No| Ready["Use Static Atlas"]
    
    Ensure --> CanvasRender["Render Glyph to Canvas Page"]
    CanvasRender --> UpdateTexture["Update GPU Texture Source"]
    
    Ready --> Batcher["BitmapTextPipe"]
    UpdateTexture --> Batcher
```

**Bitmap Font Character Resolution**

The `DynamicBitmapFont` class manages one or more texture "pages". When a new character is needed, it finds space on the current page or creates a new one. [src/scene/text-bitmap/DynamicBitmapFont.ts:149-170]()

Sources: [src/scene/text-bitmap/BitmapFontManager.ts:71-185](), [src/scene/text-bitmap/DynamicBitmapFont.ts:136-186]()

## Text Metrics and Layout

Accurate measurement is critical for alignment and wrapping. `CanvasTextMetrics` provides the core logic used by both `Text` and `BitmapFont` (for dynamic generation).

| Feature | Implementation |
|---------|----------------|
| **Grapheme Splitting** | Uses `Intl.Segmenter` if available to correctly handle emojis and complex scripts. [src/scene/text/canvas/CanvasTextMetrics.ts:154-177]() |
| **Word Wrap** | `wordWrap` utility calculates line breaks based on `wordWrapWidth`. [src/scene/text/canvas/utils/wordWrap.ts:1-6]() |
| **Font Metrics** | `measureFont` determines baseline, ascent, and descent by rendering a test string (`|ÉqÅ`) to a small canvas. [src/scene/text/canvas/CanvasTextMetrics.ts:132-141]() |

Sources: [src/scene/text/canvas/CanvasTextMetrics.ts:59-177](), [src/scene/text-bitmap/utils/getBitmapTextLayout.ts:9-14]()

## Performance and Memory Management

Text rendering is resource-intensive, so PixiJS employs several caching and pooling strategies:

1. **GCManagedHash**: Used in `CanvasTextPipe` and `HTMLTextPipe` to track active text objects and clean up GPU resources when they are no longer used. [src/scene/text/canvas/CanvasTextPipe.ts:31-37](), [src/scene/text-html/HTMLTextPipe.ts:35-41]()
2. **Texture Pooling**: `HTMLTextSystem` uses `TexturePool` to reuse textures of similar sizes, reducing allocation overhead. [src/rendering/renderers/shared/texture/TexturePool.ts:1-10]()
3. **LRU Caching**: `BitmapFontManager` uses Least Recently Used (LRU) caches for font measurements and layouts to avoid redundant calculations. [src/scene/text-bitmap/BitmapFontManager.ts:1-1]()
4. **Canvas Pooling**: The `CanvasPool` is used to reuse HTMLCanvasElement instances for rendering glyphs or text blocks. [src/rendering/renderers/shared/texture/CanvasPool.ts:1-10]()

Sources: [src/scene/text/canvas/CanvasTextPipe.ts:125-142](), [src/scene/text-html/HTMLTextSystem.ts:123-155](), [src/scene/text-bitmap/DynamicBitmapFont.ts:149-170]()

---

# Page: Graphics and Effects

# Graphics and Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/maths/__tests__/Rectangle.test.ts
- src/scene/graphics/shared/GraphicsContext.ts
- src/scene/graphics/shared/__tests__/GraphicsPath.transform.test.ts
- src/scene/graphics/shared/buildCommands/buildAdaptiveQuadratic.ts
- src/scene/graphics/shared/path/GraphicsPath.ts
- src/scene/graphics/shared/path/ShapePath.ts
- src/scene/graphics/shared/path/roundShape.ts

</details>



This page covers the vector graphics system, visual effects, and HTML integration in PixiJS. The graphics system provides programmatic drawing through `GraphicsContext` and `GraphicsPath`. Visual effects are handled via the `FilterSystem` for post-processing and a robust masking system. Additionally, the `DOMContainer` allows for seamless integration of HTML elements into the scene graph.

## System Overview

PixiJS graphics and effects integrate with the rendering pipeline through specialized pipes and systems.

### Graphics and Effects Architecture

```mermaid
flowchart TB
    subgraph VectorGraphics["Vector Graphics (8.1)"]
        GraphicsContext["GraphicsContext"] --> GraphicsPath["GraphicsPath"]
        GraphicsPath --> ShapePath["ShapePath"]
        GraphicsContext --> SVGParser["SVGParser"]
        toFillStyle["toFillStyle"] --> FillTypes["Gradients & Patterns"]
    end
    
    subgraph FilterSystem["Filters (8.2)"] 
        FilterSystem2["FilterSystem"] --> Filter["Filter"]
        Filter --> BlurFilter["BlurFilter"]
        Filter --> BlurFilterPass["BlurFilterPass"]
        FilterSystem2 --> TexturePool["TexturePool"]
    end
    
    subgraph MaskEffects["Masks & HTML (8.3)"]
        MaskSystem["Masking (Stencil/Sprite)"]
        DOMContainer["DOMContainer"] --> DOMPipe["DOMPipe"]
        DOMPipe --> CanvasObserver["CanvasObserver"]
    end
    
    VectorGraphics --> RenderPipeline["Rendering Pipeline"]
    FilterSystem --> RenderPipeline
    MaskEffects --> RenderPipeline
```

Sources:
- [src/scene/graphics/shared/GraphicsContext.ts:35-68]()
- [src/filters/Filter.ts:134-184]()
- [src/dom/DOMContainer.ts:89-103]()
- [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:155-194]()

## Vector Graphics

The vector graphics system provides a Canvas-like API for defining 2D shapes and paths. It uses `GraphicsContext` to record drawing instructions, which are then converted into geometry for the GPU.

- **GraphicsContext**: The primary state machine for drawing. It manages fills, strokes, and a list of drawing instructions. It can be shared between `Graphics` objects to reuse geometry generation. [src/scene/graphics/shared/GraphicsContext.ts:81-158]()
- **GraphicsPath**: Defines the geometry of a path using commands like `moveTo`, `lineTo`, and `arc`. It stores a sequence of `PathInstruction` objects. [src/scene/graphics/shared/path/GraphicsPath.ts:37-82]()
- **ShapePath**: An internal class used by `GraphicsPath` to translate high-level drawing commands into a format suitable for the `GraphicsContext` rendering engine. It handles path starts, ends, and transformations for shapes. [src/scene/graphics/shared/path/ShapePath.ts:37-46]()
- **Fills and Strokes**: Supports solid colors, textures, `FillGradient`, and `FillPattern`. The `toFillStyle` utility handles the conversion of various input types into a standard internal format. [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:155-194]()
- **SVG Parsing**: The `SVGParser` can take SVG strings or elements and translate them into `GraphicsContext` instructions. [src/scene/graphics/shared/svg/SVGParser.ts:37-76]()

For details, see [Vector Graphics](#8.1).

## Filters

Filters are GPU shaders applied to a display object's rendered texture. They enable effects like blurs, color adjustments, and displacement mapping.

- **Filter Class**: The base class for all effects. It requires `GlProgram` for WebGL and `GpuProgram` for WebGPU. [src/filters/Filter.ts:134-150]()
- **Blur System**: The `BlurFilter` manages high-quality Gaussian blurs by coordinating multiple `BlurFilterPass` instances (horizontal and vertical). [src/filters/defaults/blur/BlurFilter.ts:130-172]()
- **Performance**: Filters use a `TexturePool` to manage temporary render targets, reducing allocation overhead. [src/filters/defaults/blur/BlurFilterPass.ts:143-146]()
- **Optimization**: Modern filters support optimized passes (e.g., halving strength per pass) and UBO batching on WebGPU. [src/filters/defaults/blur/BlurFilterPass.ts:168-221]()

For details, see [Filters](#8.2).

## Masks and Effects

This section covers how PixiJS restricts rendering areas and integrates non-canvas content.

- **Masking**: Supports stencil masks (geometry-based), scissor masks (rectangular), and sprite masks (texture-alpha based).
- **DOMContainer**: An experimental feature that allows HTML elements (like `<input>` or `<div>`) to be treated as display objects. [src/dom/DOMContainer.ts:89-125]()
- **DOMPipe**: Synchronizes the DOM element's CSS transform with the PixiJS world transform, ensuring HTML content moves and scales with the scene. [src/dom/DOMPipe.ts:140-148]()
- **CanvasObserver**: Monitors the canvas position and scale to ensure the `DOMPipe` overlays elements accurately. [src/dom/CanvasObserver.ts:3-10]()

For details, see [Masks and Effects](#8.3).

## Code Entity Mapping

The following diagram maps high-level concepts to the specific classes and files that implement them.

```mermaid
flowchart LR
    subgraph ConceptSpace["Natural Language Concepts"]
        VectorDrawing["Vector Drawing"]
        PathDefinition["Path Definition"]
        PathBuilding["Path Building"]
        PostProcessing["Post-Processing"]
        HTMLIntegration["HTML Integration"]
        FillLogic["Fill/Stroke Logic"]
    end

    subgraph CodeSpace["Code Entities"]
        GraphicsContext["GraphicsContext.ts"]
        GraphicsPath["GraphicsPath.ts"]
        ShapePath["ShapePath.ts"]
        Filter["Filter.ts"]
        DOMContainer["DOMContainer.ts"]
        toFillStyle["convertFillInputToFillStyle.ts"]
        BlurFilter["BlurFilter.ts"]
        buildAdaptiveQuadratic["buildAdaptiveQuadratic.ts"]
        roundedShapeArc["roundShape.ts"]
    end

    VectorDrawing -- uses --> GraphicsContext
    GraphicsContext -- defines instructions for --> GraphicsPath
    GraphicsPath -- builds geometry via --> ShapePath
    ShapePath -- uses build commands --> buildAdaptiveQuadratic
    ShapePath -- uses build commands --> roundedShapeArc
    PostProcessing -- base class --> Filter
    PostProcessing -- specific implementation --> BlurFilter
    HTMLIntegration -- integrates --> DOMContainer
    FillLogic -- converts input to style --> toFillStyle
```

Sources:
- [src/scene/graphics/shared/GraphicsContext.ts:1-100]()
- [src/scene/graphics/shared/path/GraphicsPath.ts:1-100]()
- [src/scene/graphics/shared/path/ShapePath.ts:1-100]()
- [src/filters/Filter.ts:1-150]()
- [src/dom/DOMContainer.ts:1-50]()
- [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:1-100]()
- [src/scene/graphics/shared/buildCommands/buildAdaptiveQuadratic.ts:1-40]()
- [src/scene/graphics/shared/path/roundShape.ts:1-100]()

### Graphics Implementation Table

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Path Definition** | `GraphicsPath` | `src/scene/graphics/shared/path/GraphicsPath.ts` |
| **Shape Path Builder** | `ShapePath` | `src/scene/graphics/shared/path/ShapePath.ts` |
| **Quadratic Curve Builder** | `buildAdaptiveQuadratic` | `src/scene/graphics/shared/buildCommands/buildAdaptiveQuadratic.ts` |
| **Rounded Shape Arc** | `roundedShapeArc` | `src/scene/graphics/shared/path/roundShape.ts` |
| **Blur Effect** | `BlurFilter` | `src/filters/defaults/blur/BlurFilter.ts` |
| **HTML Wrapper** | `DOMContainer` | `src/dom/DOMContainer.ts` |
| **SVG Converter** | `SVGParser` | `src/scene/graphics/shared/svg/SVGParser.ts` |
| **Geometry Builder** | `buildContextBatches` | `src/scene/graphics/shared/utils/buildContextBatches.ts` |

Sources:
- [src/scene/graphics/shared/path/GraphicsPath.ts:37-46]()
- [src/scene/graphics/shared/path/ShapePath.ts:37-46]()
- [src/scene/graphics/shared/buildCommands/buildAdaptiveQuadratic.ts:24-30]()
- [src/scene/graphics/shared/path/roundShape.ts:12-16]()
- [src/filters/defaults/blur/BlurFilter.ts:130-132]()
- [src/dom/DOMContainer.ts:89-92]()
- [src/scene/graphics/shared/svg/SVGParser.ts:37-40]()
- [src/scene/graphics/shared/utils/buildContextBatches.ts:44-50]()

---

# Page: Vector Graphics

# Vector Graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/maths/__tests__/Polygon.test.ts
- src/maths/__tests__/Rectangle.test.ts
- src/maths/index.ts
- src/maths/misc/getOrientationOfPoints.ts
- src/scene/graphics/shared/FillTypes.ts
- src/scene/graphics/shared/GraphicsContext.ts
- src/scene/graphics/shared/__tests__/GraphicsContextSystem.test.ts
- src/scene/graphics/shared/__tests__/GraphicsPath.transform.test.ts
- src/scene/graphics/shared/__tests__/parseSVGDefinitions.test.ts
- src/scene/graphics/shared/buildCommands/ShapeBuildCommand.ts
- src/scene/graphics/shared/buildCommands/buildAdaptiveQuadratic.ts
- src/scene/graphics/shared/buildCommands/buildCircle.ts
- src/scene/graphics/shared/buildCommands/buildLine.ts
- src/scene/graphics/shared/buildCommands/buildPolygon.ts
- src/scene/graphics/shared/buildCommands/buildRectangle.ts
- src/scene/graphics/shared/buildCommands/buildTriangle.ts
- src/scene/graphics/shared/path/GraphicsPath.ts
- src/scene/graphics/shared/path/ShapePath.ts
- src/scene/graphics/shared/path/roundShape.ts
- src/scene/graphics/shared/svg/SVGParser.ts
- src/scene/graphics/shared/svg/parseSVGDefinitions.ts
- src/scene/graphics/shared/utils/buildContextBatches.ts
- src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts
- src/scene/index.ts
- src/scene/text/__tests__/TextStyle.test.ts
- src/scene/text/canvas/utils/getCanvasFillStyle.ts
- tests/visual/scenes/graphics/svg/graphics-svg-radial-gradient.scene.ts
- tests/visual/snapshots/graphics-svg-radial-gradient-scene-ts-canvas.png
- tests/visual/snapshots/graphics-svg-radial-gradient-scene-ts-webgl1.png
- tests/visual/snapshots/graphics-svg-radial-gradient-scene-ts-webgl2.png
- tests/visual/snapshots/graphics-svg-radial-gradient-scene-ts-webgpu.png

</details>



This document covers PixiJS's vector graphics system, which enables programmatic creation of 2D shapes, paths, and drawings through drawing commands. The system provides a Canvas 2D-like API for creating rectangles, circles, polygons, bezier curves, and complex paths that can be filled, stroked, and transformed.

For information about bitmap/raster graphics and textures, see Texture System. For text rendering, see Text System. For advanced visual effects applied to graphics, see Filters.

## Architecture Overview

The vector graphics system is built around three core layers that transform high-level drawing commands into GPU-renderable primitives. The primary user-facing class is `Graphics`, which acts as a `View` within the scene graph.

### Code Entity Relationship

The following diagram maps natural language concepts to the specific classes and properties found in the codebase.

Title: Vector Graphics Entity Mapping
```mermaid
graph TD
    subgraph "Scene Graph (Code Entity Space)"
        G["Graphics"]
        GC["GraphicsContext"]
        GP["GraphicsPath"]
        STYLE["ConvertedFillStyle / ConvertedStrokeStyle"]
    end

    subgraph "Natural Language Concepts"
        S["'The Shape'"]
        D["'Drawing Instructions'"]
        P["'The Path'"]
        A["'Appearance/Style'"]
    end

    S -- "Implemented by" --> G
    D -- "Stored in" --> GC
    P -- "Managed by" --> GP
    A -- "Defined by" --> STYLE

    G -- "owns/references" --> GC
    GC -- "contains" --> GP
    GC -- "holds state" --> STYLE
```
Sources: [src/scene/graphics/shared/Graphics.ts:95-103](), [src/scene/graphics/shared/GraphicsContext.ts:84-171](), [src/scene/graphics/shared/path/GraphicsPath.ts:37-45]()

## GraphicsContext - Main Drawing API

`GraphicsContext` serves as the primary interface for vector graphics creation, providing a Canvas 2D-like API with method chaining support. It is a lightweight object that can be shared between multiple `Graphics` instances to reuse GPU-ready geometry [src/scene/graphics/shared/GraphicsContext.ts:76-83]().

### Drawing State and Instructions

The context maintains a state stack including fill styles, stroke styles, and a transformation matrix [src/scene/graphics/shared/GraphicsContext.ts:169-171](). Drawing operations are recorded as `GraphicsInstructions`.

Title: GraphicsContext Instruction Flow
```mermaid
graph LR
    subgraph "GraphicsContext Methods"
        rect["rect()"]
        fill["fill()"]
        stroke["stroke()"]
        texture["texture()"]
    end
    
    subgraph "Instruction Types (GraphicsInstructions)"
        FI["FillInstruction"]
        SI["StrokeInstruction"]
        TI["TextureInstruction"]
    end
    
    rect -- "Adds to path" --> GP["GraphicsPath"]
    fill -- "Creates" --> FI
    stroke -- "Creates" --> SI
    texture -- "Creates" --> TI

    FI -- "Appended to" --> INST["instructions: GraphicsInstructions[]"]
    SI -- "Appended to" --> INST
    TI -- "Appended to" --> INST
```

| Instruction Type | Properties | Source |
|:---|:---|:---|
| `FillInstruction` | `action: 'fill' \| 'cut'`, `data: { style, path, hole }` | [src/scene/graphics/shared/GraphicsContext.ts:38-42]() |
| `StrokeInstruction` | `action: 'stroke'`, `data: { style, path, hole }` | [src/scene/graphics/shared/GraphicsContext.ts:45-49]() |
| `TextureInstruction` | `action: 'texture'`, `data: { image, dx, dy, dw, dh, transform, alpha, style }` | [src/scene/graphics/shared/GraphicsContext.ts:52-68]() |

Sources: [src/scene/graphics/shared/GraphicsContext.ts:38-71](), [src/scene/graphics/shared/GraphicsContext.ts:156-171]()

## Fill and Stroke Styles

PixiJS converts various input formats (colors, textures, gradients, patterns) into normalized internal styles using `toFillStyle` and `toStrokeStyle` [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:155-221]().

### Style Conversion Logic

The `toFillStyle` function handles the following input types:
- **ColorLike**: Hex numbers, `Color` objects, or CSS-like strings [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:45-58]().
- **Texture**: Direct `Texture` instances [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:68-73]().
- **FillPattern**: Repeating textures with local transforms [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:83-95]().
- **FillGradient**: Linear or radial gradients [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:105-119]().

Default styles are defined statically on `GraphicsContext`:
- `GraphicsContext.defaultFillStyle`: White color, alpha 1, `Texture.WHITE` [src/scene/graphics/shared/GraphicsContext.ts:100-113]().
- `GraphicsContext.defaultStrokeStyle`: Width 1, white color, alignment 0.5, miter limit 10 [src/scene/graphics/shared/GraphicsContext.ts:116-141]().

Sources: [src/scene/graphics/shared/GraphicsContext.ts:100-141](), [src/scene/graphics/shared/utils/convertFillInputToFillStyle.ts:1-221]()

## GraphicsPath and ShapePath

`GraphicsPath` stores a list of `PathInstruction` objects [src/scene/graphics/shared/path/GraphicsPath.ts:43](). These are raw path commands like `moveTo`, `lineTo`, and `arcTo`.

The `GraphicsPath` class internally uses a `ShapePath` to manage the actual geometric primitives (rectangles, circles, polygons) that make up the path [src/scene/graphics/shared/path/GraphicsPath.ts:67-81](). `ShapePath` translates the high-level drawing commands into a collection of `ShapePrimitiveWithHoles` objects [src/scene/graphics/shared/path/ShapePath.ts:49]().

Title: GraphicsPath and ShapePath Interaction
```mermaid
graph TD
    GC["GraphicsContext"] -- "uses" --> GP["GraphicsPath"]
    GP -- "contains instructions for" --> PI["PathInstruction[]"]
    GP -- "generates/updates" --> SP["ShapePath"]
    SP -- "stores" --> SPWH["ShapePrimitiveWithHoles[]"]

    subgraph "PathInstruction Actions"
        moveTo["moveTo"]
        lineTo["lineTo"]
        arc["arc"]
        rect["rect"]
        roundRect["roundRect"]
        ellipse["ellipse"]
        poly["poly"]
        regularPoly["regularPoly"]
        roundPoly["roundPoly"]
        roundShape["roundShape"]
        filletRect["filletRect"]
        chamferRect["chamferRect"]
        quadraticCurveTo["quadraticCurveTo"]
        bezierCurveTo["bezierCurveTo"]
        arcTo["arcTo"]
        arcToSvg["arcToSvg"]
        closePath["closePath"]
        addPath["addPath"]
    end

    PI --> moveTo
    PI --> lineTo
    PI --> arc
    PI --> rect
    PI --> roundRect
    PI --> ellipse
    PI --> poly
    PI --> regularPoly
    PI --> roundPoly
    PI --> roundShape
    PI --> filletRect
    PI --> chamferRect
    PI --> quadraticCurveTo
    PI --> bezierCurveTo
    PI --> arcTo
    PI --> arcToSvg
    PI --> closePath
    PI --> addPath
```
Sources: [src/scene/graphics/shared/path/GraphicsPath.ts:18-26](), [src/scene/graphics/shared/path/GraphicsPath.ts:37-45](), [src/scene/graphics/shared/path/ShapePath.ts:46-59]()

### Build Commands

The `ShapePath` class uses a set of `ShapeBuildCommand` functions to convert geometric primitives into vertex data. These commands are registered via the extension system [src/scene/graphics/shared/utils/buildContextBatches.ts:31-34]().

Key build commands include:
- `buildRectangle` [src/scene/graphics/shared/buildCommands/buildRectangle.ts]()
- `buildCircle`, `buildEllipse`, `buildRoundedRectangle` [src/scene/graphics/shared/buildCommands/buildCircle.ts]()
- `buildPolygon` [src/scene/graphics/shared/buildCommands/buildPolygon.ts]()
- `buildTriangle` [src/scene/graphics/shared/buildCommands/buildTriangle.ts]()
- `buildLine` [src/scene/graphics/shared/buildCommands/buildLine.ts]()
- `buildPixelLine` [src/scene/graphics/shared/buildCommands/buildPixelLine.ts]()
- `buildArc` [src/scene/graphics/shared/buildCommands/buildArc.ts]()
- `buildArcTo` [src/scene/graphics/shared/buildCommands/buildArcTo.ts]()
- `buildArcToSvg` [src/scene/graphics/shared/buildCommands/buildArcToSvg.ts]()
- `buildAdaptiveBezier` [src/scene/graphics/shared/buildCommands/buildAdaptiveBezier.ts]()
- `buildAdaptiveQuadratic` [src/scene/graphics/shared/buildCommands/buildAdaptiveQuadratic.ts]()

These commands are responsible for generating the raw vertex and index data that will eventually be sent to the GPU.

Sources: [src/scene/graphics/shared/utils/buildContextBatches.ts:31-34](), [src/scene/index.ts:46-57]()

### SVG Integration
The system includes an `SVGParser` that can convert SVG data into `GraphicsContext` instructions [src/scene/graphics/shared/svg/SVGParser.ts](). This allows complex vector assets to be rendered directly within the PixiJS scene graph.

The `SVGParser` processes SVG elements, parses definitions (like gradients) using `parseSVGDefinitions` [src/scene/graphics/shared/svg/parseSVGDefinitions.ts](), and then iterates through child elements to render shapes. It handles styling inheritance and different SVG shape types, including complex paths with `fill-rule` for holes [src/scene/graphics/shared/svg/SVGParser.ts:60-206]().

Title: SVG to Graphics Data Flow
```mermaid
graph TD
    SVG_Input["SVG String / Element"]
    SVG_PARSER["SVGParser.ts"]
    PARSE_DEFS["parseSVGDefinitions.ts"]
    PARSE_STYLE["parseSVGStyle.ts"]
    RENDER_CHILDREN["renderChildren()"]
    GRAPHICS_CONTEXT["GraphicsContext"]
    GRAPHICS_DISPLAY_OBJECT["Graphics (Display Object)"]

    SVG_Input -- "Input to" --> SVG_PARSER
    SVG_PARSER -- "Calls" --> PARSE_DEFS
    PARSE_DEFS -- "Populates" --> SESSION_DEFS["Session.defs (Gradient Map)"]
    SVG_PARSER -- "Initial style from" --> PARSE_STYLE
    SVG_PARSER -- "Iterates children, calls" --> RENDER_CHILDREN
    RENDER_CHILDREN -- "Inherits/Parses styles" --> PARSE_STYLE
    RENDER_CHILDREN -- "Appends drawing commands to" --> GRAPHICS_CONTEXT
    GRAPHICS_CONTEXT -- "Used by" --> GRAPHICS_DISPLAY_OBJECT

    style_input["SVG Element Style Attributes"] -- "Processed by" --> PARSE_STYLE
    gradient_defs["<defs> elements"] -- "Processed by" --> PARSE_DEFS
    shape_elements["<path>, <rect>, <circle>, etc."] -- "Processed by" --> RENDER_CHILDREN
```
Sources: [src/scene/graphics/shared/GraphicsContext.ts:13](), [src/scene/graphics/shared/Graphics.ts:139-156](), [src/scene/graphics/shared/svg/SVGParser.ts:37-72](), [src/scene/graphics/shared/svg/parseSVGDefinitions.ts:16-46]()

## Rendering and Batching

The `Graphics` class is a `ViewContainer` that uses the `graphics` render pipe [src/scene/graphics/shared/Graphics.ts:95-98]().

### Batch Modes
The `GraphicsContext` supports three batching strategies to optimize performance [src/scene/graphics/shared/GraphicsContext.ts:35-36]():
- **'auto'**: PixiJS decides whether to batch based on instruction complexity.
- **'batch'**: Forces the instructions into the batching system.
- **'no-batch'**: Instructions are drawn individually (useful for very large/complex paths).

### Geometry Generation
When a `Graphics` object is rendered, the `GraphicsPipe` processes the `GraphicsContext`. If the context is dirty, it regenerates the GPU geometry (tessellation of paths into triangles). This geometry is then cached in `_gpuData` [src/scene/graphics/shared/GraphicsContext.ts:91]().

The `buildContextBatches` function is central to this process. It iterates through the `GraphicsInstructions` and uses the registered `ShapeBuildCommand`s to generate vertices, UVs, and indices for each shape or texture instruction. These are then grouped into `BatchableGraphics` objects [src/scene/graphics/shared/utils/buildContextBatches.ts:44-87](). For fills, `triangulateWithHoles` is used to handle complex polygons with internal cutouts [src/scene/graphics/shared/utils/buildContextBatches.ts:197-206]().

Sources: [src/scene/graphics/shared/Graphics.ts:95-103](), [src/scene/graphics/shared/GraphicsContext.ts:35-36](), [src/scene/graphics/shared/GraphicsContext.ts:152-156](), [src/scene/graphics/shared/utils/buildContextBatches.ts:44-87](), [src/scene/graphics/shared/utils/buildContextBatches.ts:197-206]()

---

# Page: Filters

# Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/events/EventTicker.ts
- src/filters/CanvasFilterSystem.ts
- src/filters/Filter.ts
- src/filters/FilterSystem.ts
- src/filters/blend-modes/BlendModeFilter.ts
- src/filters/blend-modes/blend-template.frag
- src/filters/blend-modes/blend-template.wgsl
- src/filters/defaults/alpha/AlphaFilter.ts
- src/filters/defaults/blur/BlurFilter.ts
- src/filters/defaults/blur/BlurFilterPass.ts
- src/filters/defaults/blur/gpu/blur-template.wgsl
- src/filters/defaults/color-matrix/ColorMatrixFilter.ts
- src/filters/defaults/color-matrix/__tests__/ColorMatrixFilter.test.ts
- src/filters/defaults/color-matrix/colorMatrixFilter.wgsl
- src/filters/defaults/displacement/DisplacementFilter.ts
- src/filters/defaults/displacement/displacement.frag
- src/filters/defaults/displacement/displacement.wgsl
- src/filters/defaults/noise/NoiseFilter.ts
- src/filters/defaults/noise/noise.wgsl
- src/filters/defaults/passthrough/PassthroughFilter.ts
- src/filters/defaults/passthrough/passthrough.frag
- src/filters/defaults/passthrough/passthrough.wgsl
- src/filters/index.ts
- src/filters/init.ts
- src/rendering/mask/alpha/AlphaMaskPipe.ts
- src/rendering/mask/alpha/__tests__/AlphaMaskPipe.test.ts
- src/rendering/renderers/__tests__/UniformBatch.test.ts
- src/scene/container/RenderGroup.ts
- src/scene/container/RenderGroupPipe.ts
- src/scene/container/RenderGroupSystem.ts
- src/scene/container/__tests__/RenderGroup.test.ts
- src/scene/container/utils/updateRenderGroupTransforms.ts
- src/scene/text/shared/AbstractTextSystem.ts
- src/utils/logging/logScene.ts
- tests/visual/scenes/filters/anitalias-filter.scene.ts
- tests/visual/scenes/filters/blur-filter-legacy.scene.ts
- tests/visual/scenes/filters/blur-filter.scene.ts
- tests/visual/scenes/filters/disabled-filters.scene.ts
- tests/visual/snapshots/anitalias-filter-scene-ts-webgl1.png
- tests/visual/snapshots/anitalias-filter-scene-ts-webgl2.png
- tests/visual/snapshots/anitalias-filter-scene-ts-webgpu.png
- tests/visual/snapshots/blur-filter-legacy-scene-ts-webgl1.png
- tests/visual/snapshots/blur-filter-legacy-scene-ts-webgl2.png
- tests/visual/snapshots/blur-filter-legacy-scene-ts-webgpu.png
- tests/visual/snapshots/blur-filter-scene-ts-webgl1.png
- tests/visual/snapshots/blur-filter-scene-ts-webgl2.png
- tests/visual/snapshots/blur-filter-scene-ts-webgpu.png
- tests/visual/snapshots/disabled-filters-scene-ts-webgl1.png
- tests/visual/snapshots/disabled-filters-scene-ts-webgl2.png
- tests/visual/snapshots/disabled-filters-scene-ts-webgpu.png

</details>



The filter system in PixiJS provides a framework for applying post-processing effects to display objects. Filters enable visual effects like blur, color manipulation, displacement, and custom shader-based transformations applied during the rendering pipeline. The system handles render target management, texture pooling, and bounds calculation automatically while providing a simple interface for both built-in and custom effects.

## Filter Architecture

The filter system is built on a three-tier architecture consisting of the `FilterSystem` for pipeline management, `FilterInstruction` objects for render commands, and `FilterData` for managing filter state during execution.

### Code Entity Space: Filter Core Classes
```mermaid
graph TB
    subgraph "Instruction Layer [src/filters/FilterSystem.ts]"
        FilterInstruction["FilterInstruction (Interface)"]
        pushFilter["action: 'pushFilter'"]
        popFilter["action: 'popFilter'"]
        FilterEffect["FilterEffect (Class)"]
    end
    
    subgraph "Data Management [src/filters/FilterSystem.ts]"
        FilterData["FilterData (Class)"]
        inputTexture["inputTexture: Texture"]
        bounds["bounds: Bounds"]
        filters["filters: Filter[]"]
    end
    
    subgraph "System Layer [src/filters/FilterSystem.ts]"
        FilterSystem["FilterSystem (Class)"]
        TexturePool["TexturePool [src/rendering/renderers/shared/texture/TexturePool.ts]"]
        UniformGroup["UniformGroup [src/rendering/renderers/shared/shader/UniformGroup.ts]"]
        BindGroup["BindGroup [src/rendering/renderers/gpu/shader/BindGroup.ts]"]
    end
    
    subgraph "Display Objects [src/scene/container/Container.ts]"
        Container["Container"]
        RenderGroup["RenderGroup [src/scene/container/RenderGroup.ts]"]
    end
    
    FilterInstruction --> pushFilter
    FilterInstruction --> popFilter
    FilterInstruction --> FilterEffect
    
    FilterSystem --> FilterData
    FilterSystem --> TexturePool
    FilterSystem --> UniformGroup
    FilterSystem --> BindGroup
    
    FilterData --> inputTexture
    FilterData --> bounds
    FilterData --> filters
    
    Container --> FilterInstruction
    RenderGroup --> FilterInstruction
```
Sources: [src/filters/FilterSystem.ts:61-68](), [src/filters/FilterSystem.ts:75-148](), [src/filters/FilterSystem.ts:155-181]()

The `FilterInstruction` interface defines render commands with `renderPipeId: 'filter'` and actions for pushing/popping filter contexts. The `FilterData` class maintains the state for each filter application including textures, bounds, and filter chains.

Sources: [src/filters/FilterSystem.ts:61-68](), [src/filters/FilterSystem.ts:75-148]()

## Filter Application Pipeline

The filter pipeline processes display objects by rendering them to intermediate textures and applying shader effects. The `FilterSystem` manages this process through instruction-based rendering.

### Pipeline Flow: push() to pop()
```mermaid
graph TD
    start["FilterInstruction"]
    
    subgraph "FilterSystem Pipeline [src/filters/FilterSystem.ts]"
        push["push() - Line 195"]
        calculateArea["_calculateFilterArea() - Line 796"]
        calculateBounds["_calculateFilterBounds() - Line 896"]
        setupTextures["_setupFilterTextures() - Line 583"]
        
        subgraph "Filter Application"
            applyFilters["_applyFiltersToTexture() - Line 840"]
            singleFilter["Single Filter: filter.apply()"]
            multiFilter["Multi-Filter Flip-Flop"]
        end
        
        pop["pop() - Line 376"]
        returnTextures["TexturePool.returnTexture()"]
    end
    
    start --> push
    push --> calculateArea
    calculateArea --> calculateBounds
    calculateBounds --> setupTextures
    setupTextures --> applyFilters
    
    applyFilters --> singleFilter
    applyFilters --> multiFilter
    
    singleFilter --> pop
    multiFilter --> pop
    pop --> returnTextures
```
Sources: [src/filters/FilterSystem.ts:195-258](), [src/filters/FilterSystem.ts:376-404](), [src/filters/FilterSystem.ts:583-663](), [src/filters/FilterSystem.ts:840-894]()

The pipeline follows these stages:
1.  **Bounds Calculation**: `_calculateFilterArea` determines the affected region using `getGlobalRenderableBounds` or a custom `filterArea` [src/filters/FilterSystem.ts:796-838]().
2.  **Texture Setup**: `_setupFilterTextures` acquires textures from the `TexturePool`. If `antialias` is requested, it uses an antialiased texture for the first pass [src/filters/FilterSystem.ts:583-663]().
3.  **Application**: `_applyFiltersToTexture` iterates through the filter list. If multiple filters are present, it "flip-flops" between two textures to apply effects sequentially [src/filters/FilterSystem.ts:840-894]().
4.  **Blending**: If a filter has `blendRequired: true`, the system captures the `backTexture` (the background already rendered) to pass into the shader [src/filters/FilterSystem.ts:406-474]().

## Built-in Filters

PixiJS provides several optimized built-in filters. The most notable is the `BlurFilter`, which uses a specialized multi-pass approach.

### BlurFilter Implementation
The `BlurFilter` is a wrapper around two `BlurFilterPass` instances (one horizontal, one vertical). It uses a Gaussian blur kernel [src/filters/defaults/blur/BlurFilter.ts:167-172]().

| Property | Description | Default |
| :--- | :--- | :--- |
| `strength` | Overall blur intensity | `8` |
| `quality` | Number of passes (higher = smoother) | `4` |
| `kernelSize` | Size of the blur kernel (5, 7, 9, 11, 13, 15) | `5` |
| `repeatEdgePixels` | Clamps texture coordinates to prevent transparent edges | `false` |

Sources: [src/filters/defaults/blur/BlurFilter.ts:43-88](), [src/filters/defaults/blur/BlurFilter.ts:152-161]()

### DisplacementFilter Implementation
The `DisplacementFilter` uses a sprite's texture as a displacement map. The red channel of the map controls horizontal displacement, and the green channel controls vertical displacement [src/filters/defaults/displacement/DisplacementFilter.ts:65-73]().

| Property | Description | Default |
| :--- | :--- | :--- |
| `sprite` | The sprite whose texture is used as the displacement map. | (Required) |
| `scale` | The scale of the displacement effect. Can be a single number or a `PointData` object for separate X/Y scaling. | `20` |

The filter calculates a `uFilterMatrix` to transform the displacement map coordinates and extracts rotation from the sprite's `worldTransform` to apply displacement correctly [src/filters/defaults/displacement/DisplacementFilter.ts:193-206](). The shader code for displacement is found in [src/filters/defaults/displacement/displacement.wgsl:83-87]().

Sources: [src/filters/defaults/displacement/DisplacementFilter.ts:36-63](), [src/filters/defaults/displacement/DisplacementFilter.ts:100-176](), [src/filters/defaults/displacement/DisplacementFilter.ts:193-206](), [src/filters/defaults/displacement/displacement.wgsl:83-87]()

### ColorMatrixFilter Implementation
The `ColorMatrixFilter` applies a 5x4 color matrix to the pixels. This allows for various color adjustments like brightness, contrast, saturation, hue rotation, and sepia effects. It uses a `uColorMatrix` uniform and a `uMatrixCol` uniform for color manipulation.

Sources: [src/filters/defaults/color-matrix/ColorMatrixFilter.ts:1-10](), [src/filters/defaults/color-matrix/ColorMatrixFilter.ts:12-15]()

### AlphaFilter Implementation
The `AlphaFilter` simply adjusts the alpha (opacity) of the display object. It uses a `uAlpha` uniform to control the transparency.

Sources: [src/filters/defaults/alpha/AlphaFilter.ts:1-10]()

### NoiseFilter Implementation
The `NoiseFilter` adds random noise to the display object, which can be used to simulate film grain or other textured effects. It uses a `uNoise` uniform to control the intensity of the noise.

Sources: [src/filters/defaults/noise/NoiseFilter.ts:1-10](), [src/filters/defaults/noise/noise.wgsl:1-10]()

## Advanced Blend Modes

Advanced blend modes (e.g., `overlay`, `screen`, `color-burn`) are implemented using the `FilterSystem` via the `BlendModePipe`. Unlike standard hardware blend modes, these require access to the background pixels.

### Code Entity Space: BlendMode to Filter Mapping
```mermaid
graph LR
    subgraph "BlendModePipe [src/rendering/renderers/shared/blendModes/BlendModePipe.ts]"
        Pipe["BlendModePipe"]
        Hash["_filterHash: Record<BLEND_MODES, FilterEffect>"]
        Map["BLEND_MODE_FILTERS: Record<string, Filter>"]
    end
    
    subgraph "Filter System Integration"
        Effect["FilterEffect"]
        Filter["BlendModeFilter (e.g. OverlayFilter)"]
        Instruction["FilterInstruction (action: 'pushFilter')"]
    end
    
    Pipe --> Hash
    Hash --> Effect
    Effect --> Filter
    Pipe --> Instruction
```
Sources: [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:23-35](), [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:119-146]()

When an advanced blend mode is detected:
1.  The `BlendModePipe` breaks the current batch [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:150]().
2.  It ensures a `FilterEffect` exists for that blend mode [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:180-191]().
3.  It adds a `pushFilter` instruction to the `InstructionSet`, causing the `FilterSystem` to capture the background as `uBackTexture` [src/rendering/renderers/shared/blendModes/BlendModePipe.ts:166-177]().

## FilterSystem Implementation Details

The `FilterSystem` maintains global uniforms shared across all filters to provide coordinate mapping between the screen and the filter texture.

### Global Filter Uniforms
The `_filterGlobalUniforms` group [src/filters/FilterSystem.ts:171-178]() includes:
*   `uInputSize`: `[width, height, 1/width, 1/height]` of the input texture.
*   `uInputPixel`: `[pixelWidth, pixelHeight, 1/pixelWidth, 1/pixelHeight]`.
*   `uInputClamp`: Clamping coordinates `[left, top, right, bottom]` to prevent sampling outside the filtered area.
*   `uOutputFrame`: The destination frame in the output render target.
*   `uGlobalFrame`: The global screen-space coordinates of the filter area.

Sources: [src/filters/FilterSystem.ts:171-178](), [src/filters/FilterSystem.ts:665-744]()

### Implementation Notes & Constraints
*   **Nesting**: Nesting filters that require blending (back-texture access) is complex and may not work correctly in all scenarios due to the "chicken and egg" problem of background sampling [src/filters/FilterSystem.ts:49-50]().
*   **Performance**: Filters are expensive because they break batching and require multiple render target switches [src/filters/Filter.ts:91-108]().
*   **RenderGroups**: Filters currently have limited support for `RenderGroups` as the render group matrix must be manually accounted for [src/filters/FilterSystem.ts:46-47]().
*   **AlphaMaskPipe**: The `AlphaMaskPipe` uses `FilterEffect` and `MaskFilter` internally to apply alpha masks. It manages pooling of `AlphaMaskEffect` instances to optimize performance, ensuring that mask bindings are released when effects are returned to the pool [src/rendering/mask/alpha/AlphaMaskPipe.ts:28-89](), [src/rendering/mask/alpha/AlphaMaskPipe.ts:125-127](), [src/rendering/mask/alpha/__tests__/AlphaMaskPipe.test.ts:103-145]().

Sources: [src/filters/FilterSystem.ts:42-60](), [src/filters/Filter.ts:84-108](), [src/rendering/mask/alpha/AlphaMaskPipe.ts:28-89](), [src/rendering/mask/alpha/AlphaMaskPipe.ts:125-127](), [src/rendering/mask/alpha/__tests__/AlphaMaskPipe.test.ts:103-145]()

---

# Page: Masks and Effects

# Masks and Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/container_alpha-channel-mask.ts
- src/advanced-blend-modes/init.ts
- src/assets/detections/utils/testImageFormat.ts
- src/assets/detections/utils/testVideoFormat.ts
- src/bundle.browser.ts
- src/dom/CanvasObserver.ts
- src/dom/DOMContainer.ts
- src/dom/DOMMixins.d.ts
- src/dom/DOMPipe.ts
- src/dom/__tests__/DOMContainer.test.ts
- src/dom/index.ts
- src/dom/init.ts
- src/environment-browser/browserAll.ts
- src/environment-webworker/webworkerAll.ts
- src/filters/FilterEffect.ts
- src/filters/mask/MaskFilter.ts
- src/filters/mask/mask.frag
- src/filters/mask/mask.wgsl
- src/index.ts
- src/rendering/mask/MaskEffectManager.ts
- src/rendering/mask/alpha/AlphaMask.ts
- src/rendering/mask/scissor/ScissorMask.ts
- src/rendering/mask/stencil/StencilMask.ts
- src/rendering/mask/stencil/StencilMaskPipe.ts
- src/rendering/mask/stencil/__tests__/StencilMaskPipe.test.ts
- src/rendering/renderers/gl/GlColorMaskSystem.ts
- src/rendering/renderers/gl/GlEncoderSystem.ts
- src/rendering/renderers/gl/GlRenderTarget.ts
- src/rendering/renderers/gl/GlStencilSystem.ts
- src/rendering/renderers/gpu/GpuColorMaskSystem.ts
- src/rendering/renderers/gpu/GpuStencilSystem.ts
- src/rendering/renderers/gpu/renderTarget/GpuRenderTarget.ts
- src/scene/__docs__/scene.md
- src/scene/container/container-mixins/effectsMixin.ts
- tests/visual/scenes/mask/alpha-channel-mask.scene.ts
- tests/visual/snapshots/alpha-channel-mask-scene-ts-webgl1.png
- tests/visual/snapshots/alpha-channel-mask-scene-ts-webgl2.png

</details>



This page covers the visual effects system in PixiJS, including the masking system (Stencil, Scissor, Sprite/Alpha masks), the advanced filter pipeline, and the `DOMContainer` for hybrid HTML/WebGL rendering.

## Masking System

PixiJS supports multiple masking strategies depending on the source object and desired effect. Masks are managed by the `MaskEffectManager` and implemented via specific render pipes.

### Mask Types and Implementation

| Mask Type | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| **Stencil Mask** | `StencilMaskPipe` | Uses the GPU stencil buffer to clip rendering to a `Graphics` shape. [src/rendering/mask/stencil/StencilMaskPipe.ts:17-19]() |
| **Scissor Mask** | `ScissorMaskPipe` | Uses `gl.scissor` or equivalent for simple rectangular clipping. Faster than stencil for axis-aligned rects. [src/rendering/mask/scissor/ScissorMask.ts:1-10]() |
| **Alpha/Sprite Mask** | `MaskFilter` | Uses a `Sprite` or `Container` as a mask. The alpha channel (and red channel) of the mask texture determines visibility. [src/filters/mask/MaskFilter.ts:36-38]() |

### Mask Data Flow

The `effectsMixin` provides the user-facing API for masking. When `setMask` is called, it updates the container's internal effect state, which the `RenderGroup` then uses to generate instructions.

```mermaid
graph TD
    subgraph "User API"
        C["Container"] -- "setMask(options)" --> EM["EffectsMixin"]
        EM -- "adds" --> ME["MaskEffect"]
    end

    subgraph "Instruction Generation"
        RG["RenderGroup"] -- "traverses" --> C
        RG -- "detects MaskEffect" --> RGP["RenderGroupPipe"]
        RGP -- "push/pop" --> MEM["MaskEffectManager"]
    end

    subgraph "GPU Execution"
        MEM -- "selects" --> SMP["StencilMaskPipe"]
        MEM -- "selects" --> MF["MaskFilter"]
        SMP -- "draws" --> SB["Stencil Buffer"]
        MF -- "samples" --> MT["Mask Texture"]
    end

    Sources: [src/scene/container/container-mixins/effectsMixin.ts:148-164](), [src/rendering/mask/MaskEffectManager.ts:1-20]()
```

The `EffectsMixin` interface defines the `mask` and `filters` properties, along with the `setMask` method, allowing a `Container` to manage its visual effects. The `Mask` type can be a `number` (mask ID), a `Container` (for stencil/alpha masks), or `null` to clear the mask. `MaskOptions` provides additional control over mask behavior, such as `inverse` and `channel` (for alpha masks). [src/scene/container/container-mixins/effectsMixin.ts:148-164]()

The `StencilMaskPipe` is responsible for handling stencil masks. It adds `StencilMaskInstruction` objects to the `InstructionSet` during the rendering process. When `pushMaskBegin` is executed, it enables stencil testing, sets the stencil mode to `RENDERING_MASK_ADD`, increments the `maskStackIndex`, and disables color writing. The mask object itself is then rendered into the stencil buffer. When `pushMaskEnd` is executed, it sets the stencil mode to `MASK_ACTIVE` or `INVERSE_MASK_ACTIVE` based on the `inverse` option and re-enables color writing. The `popMaskBegin` and `popMaskEnd` actions reverse these operations, decrementing the `maskStackIndex` and clearing the stencil buffer if the stack is empty. [src/rendering/mask/stencil/StencilMaskPipe.ts:39-94](), [src/rendering/mask/stencil/StencilMaskPipe.ts:128-192]()

The `MaskFilter` is used for alpha/sprite masks. It extends the `Filter` class and takes a `Sprite` as its mask. It uses a `TextureMatrix` to handle the mask texture coordinates and uniforms for `uFilterMatrix`, `uMaskClamp`, `uAlpha`, `uInverse`, and `uChannel`. The `apply` method updates these uniforms and the mask texture before calling `filterManager.applyFilter`. The `_getSafeTexture` method ensures that if the mask texture is destroyed, it gracefully falls back to `Texture.EMPTY` to prevent crashes. [src/filters/mask/MaskFilter.ts:36-86](), [src/filters/mask/MaskFilter.ts:126-145](), [src/filters/mask/MaskFilter.ts:152-168]()

### Stencil Buffer Management

The `GlStencilSystem` (for WebGL) and `GpuStencilSystem` (for WebGPU) manage the stencil buffer. They provide methods to set the stencil mode and reference value. The `setStencilMode` function updates the GPU's stencil state based on the provided `STENCIL_MODES` and `stencilReference`. Each `GlRenderTarget` and `GpuRenderTarget` stores its own `stencilMode` and `stencilReference` to ensure correct state restoration when render targets change. [src/rendering/renderers/gl/GlStencilSystem.ts:15-16](), [src/rendering/renderers/gl/GlStencilSystem.ts:124-166](), [src/rendering/renderers/gpu/renderTarget/GpuRenderTarget.ts:41-45](), [src/rendering/renderers/gl/GlRenderTarget.ts:30-34]()

## FilterSystem Architecture

The `FilterSystem` is a stack-based pipeline responsible for applying post-processing effects. It manages intermediate textures (flip-flopping) and uniform updates for `Filter` objects.

### FilterData and Stack Management

The system uses `FilterData` to track the state of a filter pass, including the `inputTexture`, `backTexture` (for blending), and the calculated `globalFrame`.

```mermaid
classDiagram
    class FilterSystem {
        +renderer: Renderer
        -_filterStack: FilterData[]
        -_activeFilterData: FilterData
        +push(instruction: FilterInstruction)
        +pop()
        -_applyFiltersToTexture(filterData: FilterData)
    }
    class FilterData {
        +inputTexture: Texture
        +backTexture: Texture
        +filters: Filter[]
        +bounds: Bounds
        +globalFrame: Rectangle
        +resolution: number
    }
    class FilterInstruction {
        +renderPipeId: "filter"
        +action: "pushFilter" | "popFilter"
        +filterEffect: FilterEffect
    }
    FilterSystem --> FilterData : manages stack
    FilterInstruction --> FilterData : provides config
```

Sources: [src/filters/FilterEffect.ts:1-20]()

### Filter Application Pipeline

1.  **Push**: `FilterSystem.push` calculates the filter area and grabs an optimal texture from the `TexturePool`.
2.  **Render**: The scene graph children are rendered into the `inputTexture`.
3.  **Pop**: `FilterSystem.pop` triggers `_applyFiltersToTexture`. If multiple filters exist, it "flip-flops" between textures.
4.  **Shader Execution**: Each filter's shader is executed using a full-screen `quadGeometry`.

Sources: [src/filters/FilterEffect.ts:1-20]()

## Cache as Texture System

`RenderGroup` provides a mechanism to cache a complex container hierarchy into a single texture. This is critical for performance when applying filters to many static objects.

*   **Activation**: Enabled via `container.cacheAsTexture()`.
*   **Invalidation**: When a child changes, `updateCacheTexture()` marks the group for a redraw in the next frame.
*   **Implementation**: The `RenderGroupSystem` detects `isCachedAsTexture`, allocates a texture from `TexturePool`, and redirects rendering to that texture.

Sources: [src/filters/FilterEffect.ts:1-20]()

## DOMContainer for HTML Integration

`DOMContainer` is an experimental display object that allows embedding native HTML elements (like `<input>` or `<iframe>`) into the PixiJS scene graph. [src/dom/DOMContainer.ts:46-55]()

### DOMContainer Structure and Properties

The `DOMContainer` extends `ViewContainer` and has a `renderPipeId` of `'dom'`. It manages an `HTMLElement` and an `_anchor` point. The `anchor` property allows setting the origin point of the DOM element relative to its dimensions, similar to how `anchor` works for sprites. [src/dom/DOMContainer.ts:91-100](), [src/dom/DOMContainer.ts:148-162]()

```mermaid
classDiagram
    class ViewContainer {
        +worldTransform: Matrix
        +globalDisplayStatus: number
        +groupAlpha: number
        +width: number
        +height: number
        +onViewUpdate(): void
        +updateBounds(): void
    }
    class DOMContainer {
        +renderPipeId: string = "dom"
        +batched: boolean = false
        +_anchor: Point
        -_element: HTMLElement
        +element: HTMLElement
        +anchor: PointData | number
        +constructor(options: DOMContainerOptions)
        +destroy(): void
    }
    class DOMContainerOptions {
        +element?: HTMLElement
        +anchor?: PointData | number
    }
    ViewContainer <|-- DOMContainer
    DOMContainer "1" -- "1" HTMLElement : "_element"
    DOMContainer "1" -- "1" Point : "_anchor"
    DOMContainer "1" -- "1" DOMContainerOptions : "options"
```

The `DOMContainer`'s `updateBounds` method calculates its bounds based on the `offsetWidth` and `offsetHeight` of its associated `HTMLElement`. If no element is present, the bounds are set to zero. [src/dom/DOMContainer.ts:197-218]()

### DOMPipe Mechanism

The `DOMPipe` synchronizes the HTML element's CSS transform with the PixiJS `worldTransform`.

1.  **Initialization**: The `DOMPipe` is initialized with the renderer and creates a main `_domElement` (a `div`) that acts as a container for all `DOMContainer` elements. This `_domElement` is styled to be absolutely positioned and to capture pointer events. A `CanvasObserver` is used to keep this main `_domElement` in sync with the renderer's canvas. [src/dom/DOMPipe.ts:45-71]()
2.  **Attachment**: When a `DOMContainer` is added to the scene graph, the `DOMPipe`'s `addRenderable` method adds it to an internal `_attachedDomElements` array. [src/dom/DOMPipe.ts:78-84]()
3.  **Sync**: In the `postrender` phase, the `DOMPipe` iterates through all attached `DOMContainer`s. It ensures the main `_domElement` is attached to the document. For each `DOMContainer`, it checks its `globalDisplayStatus` and `parent` to determine visibility. If visible, it ensures the `DOMContainer`'s `element` is a child of the `_domElement`. [src/dom/DOMPipe.ts:106-138]()
4.  **Transform**: It calculates the CSS `transform` and `transformOrigin` based on the `DOMContainer`'s `worldTransform`, `width`, `height`, and `_anchor`. This CSS transform is then applied to the `DOMContainer`'s `element.style.transform` and `element.style.transformOrigin`. The `groupAlpha` is also applied to `element.style.opacity`. [src/dom/DOMPipe.ts:140-148]()

```mermaid
graph LR
    subgraph "PixiJS Renderer"
        R["Renderer"] -- "runners.postrender.add(this)" --> DP["DOMPipe"]
        R -- "canvas" --> CO["CanvasObserver"]
    end

    subgraph "DOMPipe Internal"
        DP -- "manages" --> _DE["_domElement: HTMLDivElement"]
        DP -- "observes" --> CO
        DP -- "stores" --> ADE["_attachedDomElements: DOMContainer[]"]
    end

    subgraph "Browser DOM"
        _DE -- "appendChild" --> HE["HTMLElement (from DOMContainer)"]
        CO -- "syncs position/scale" --> _DE
    end

    subgraph "DOMContainer"
        DC["DOMContainer"] -- "element" --> HE
        DC -- "worldTransform" --> DP
        DC -- "anchor" --> DP
        DC -- "width/height" --> DP
        DC -- "groupAlpha" --> DP
    end

    DP -- "calculates CSS transform" --> HE

    Sources: [src/dom/DOMPipe.ts:45-71](), [src/dom/DOMPipe.ts:106-148](), [src/dom/DOMContainer.ts:197-218]()
```

The `DOMPipe` is registered as an extension for WebGL, WebGPU, and Canvas rendering pipelines. [src/dom/DOMPipe.ts:19-26](), [src/dom/init.ts:6]()

## Advanced Blend Modes

Advanced blend modes (e.g., `overlay`, `color-burn`) are implemented as special-case filters. The `BlendModePipe` handles the logic of switching from standard hardware blending to a filter-based approach.

*   **Detection**: `BlendModePipe` checks if a blend mode is "advanced" via the `BLEND_MODE_FILTERS` registry.
*   **Injection**: It breaks the current batch and injects a `FilterInstruction` with a `BlendModeFilter`.
*   **Cleanup**: When the mode changes back to `normal`, it pops the filter.

Sources: [src/advanced-blend-modes/init.ts:1-2]()

---

# Page: Assets and Loading

# Assets and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/assets/Assets.ts
- src/assets/__tests__/Assets.test.ts
- src/assets/__tests__/bundle.test.ts
- src/assets/loader/Loader.ts
- src/assets/loader/parsers/textures/utils/createTexture.ts
- src/assets/resolver/Resolver.ts
- src/assets/resolver/__tests__/Resolver.test.ts
- src/assets/types.ts
- src/compressed-textures/ktx2/worker/ktx.worker.ts
- src/compressed-textures/ktx2/worker/loadKTX2onWorker.ts
- src/scene/text-bitmap/init.ts

</details>



The Assets system in PixiJS is a unified, promise-based pipeline for discovering, resolving, loading, and caching resources. It replaces the legacy `Loader` from earlier versions with a more robust architecture that handles complex asset dependencies (like spritesheets and fonts), automatic format detection (AVIF, WebP), and URL aliasing.

## System Architecture

The asset management lifecycle is divided into four primary stages:
1.  **Discovery (Manifest)**: Defining what assets exist and their metadata.
2.  **Resolution (Resolver)**: Mapping abstract aliases (e.g., `"hero-run"`) to concrete URLs based on device capabilities (e.g., `"hero@2x.webp"`).
3.  **Loading (Loader)**: Fetching raw data and parsing it into usable PixiJS objects (Textures, Fonts, etc.).
4.  **Storage (Cache)**: Keeping loaded assets in memory for instant retrieval.

### Natural Language to Code Entity Mapping

The following diagram maps high-level asset concepts to their corresponding classes and interfaces in the codebase.

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Main API** | `Assets` [src/assets/Assets.ts:81]() | The static entry point for all asset operations. |
| **URL Resolver** | `Resolver` [src/assets/resolver/Resolver.ts:78]() | Handles alias mapping and format/resolution selection. |
| **Pipeline** | `Loader` [src/assets/loader/Loader.ts:111]() | Manages the asynchronous fetching and parsing queue. |
| **Storage** | `Cache` [src/assets/cache/Cache.ts:205]() | Singleton for storing and retrieving loaded objects. |
| **Definition** | `UnresolvedAsset` [src/assets/types.ts:241]() | The structure used to define an asset before resolution. |

### Asset Lifecycle Flow

This diagram illustrates how a request for an asset moves through the system components.

```mermaid
graph TD
    User["User Code: Assets.load('alias')"] --> Assets["Assets (Static Class)"]
    Assets --> Resolver["Resolver.resolve('alias')"]
    Resolver --> Selection["Format/Resolution Selection"]
    Selection --> Resolved["ResolvedAsset Object"]
    Resolved --> Loader["Loader.load(ResolvedAsset)"]
    Loader --> Parsers["LoaderParsers (e.g., loadTextures)"]
    Parsers --> Result["PixiJS Object (Texture/Font)"]
    Result --> Cache["Cache.set(alias, Result)"]
    Cache --> UserReturn["Promise Resolves"]
```

**Sources:**
- [src/assets/Assets.ts:33-156]()
- [src/assets/resolver/Resolver.ts:44-77]()
- [src/assets/loader/Loader.ts:101-110]()
- [src/assets/cache/Cache.ts:156-205]()

## Assets API and Loader

The `Assets` class is the high-level controller that orchestrates the `Loader`, `Resolver`, and `Cache`. It provides a simplified interface for initializing the system with a manifest and loading bundles of assets.

*   **Initialization**: `Assets.init()` configures the `basePath`, `manifest`, and `texturePreference` (e.g., preferring WebP over PNG) [src/assets/Assets.ts:81-179]().
*   **Resolution**: The `Resolver` uses rules to decide which specific file to load. It supports retina prefixes (e.g., `@2x`) and format variations defined via glob-like patterns in the `UnresolvedAsset` [src/assets/resolver/Resolver.ts:85-162]().
*   **The Loader Pipeline**: The `Loader` maintains a `promiseCache` to ensure that the same URL is never loaded twice simultaneously [src/assets/loader/Loader.ts:171-190](). It uses a system of `LoaderParser` objects to handle different file types.

For details, see [Assets API and Loader](#9.1).

**Sources:**
- [src/assets/Assets.ts:1-200]()
- [src/assets/resolver/Resolver.ts:1-120]()
- [src/assets/loader/Loader.ts:111-171]()

## Asset Parsers and Spritesheets

The power of the loading system lies in its extensibility through `LoaderParser` implementations. These parsers detect if they can handle a specific asset and then transform the raw response into a PixiJS resource.

### Core Parsers
*   **Textures**: Handled by `loadTextures` and `loadVideoTextures`, creating `TextureSource` and `Texture` objects [src/assets/Assets.ts:19-20]().
*   **Fonts**: `loadWebFont` manages the loading of `.ttf`, `.woff`, and `.woff2` files using the browser's FontFace API [src/assets/loader/parsers/loadWebFont.ts:144-160]().
*   **Spritesheets**: The `spritesheetAsset` extension parses JSON atlas data, loads the associated image, and generates multiple `Texture` objects from a single source [src/spritesheet/spritesheetAsset.ts:84-149]().

### Animated Assets
PixiJS supports complex animated assets through specialized classes:
*   **Spritesheets**: The `Spritesheet` class provides access to `textures` and `animations` defined in the JSON [src/spritesheet/Spritesheet.ts:215-230]().
*   **AnimatedSprite**: A display object that plays sequences of textures, often sourced from a `Spritesheet` [src/scene/sprite-animated/AnimatedSprite.ts:60-201]().
*   **GIFs**: Supported via the `GifSprite` and `GifSource` classes, allowing direct playback of animated GIF files [src/gif/GifSprite.ts:223-240]().

For details, see [Asset Parsers and Spritesheets](#9.2).

**Sources:**
- [src/assets/loader/parsers/loadWebFont.ts:13-62]()
- [src/spritesheet/Spritesheet.ts:14-93]()
- [src/spritesheet/spritesheetAsset.ts:118-149]()
- [src/scene/sprite-animated/AnimatedSprite.ts:9-59]()
- [src/gif/GifSprite.ts:49-184]()

## Cache System

The `Cache` is a singleton that stores loaded assets by their aliases. It is "parser-aware," meaning that when a complex asset like a `Spritesheet` is cached, the cache can automatically index the individual textures within that sheet so they can be retrieved by their own names [src/assets/cache/Cache.ts:156-163]().

*   **Key Mapping**: `Cache` maintains a mapping between user-provided aliases and the actual cached keys [src/assets/cache/Cache.ts:12-15]().
*   **Retrieval**: `Assets.get(alias)` is the standard way to pull an asset from the cache [src/assets/cache/Cache.ts:37-49]().

**Sources:**
- [src/assets/cache/Cache.ts:7-153]()
- [src/assets/cache/Cache.ts:205]()

---

# Page: Assets API and Loader

# Assets API and Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/assets/Assets.ts
- src/assets/__tests__/Assets.test.ts
- src/assets/__tests__/bundle.test.ts
- src/assets/cache/Cache.ts
- src/assets/detections/parsers/detectAvif.ts
- src/assets/detections/parsers/detectDefaults.ts
- src/assets/detections/parsers/detectMp4.ts
- src/assets/detections/parsers/detectOgv.ts
- src/assets/detections/parsers/detectWebm.ts
- src/assets/detections/parsers/detectWebp.ts
- src/assets/loader/Loader.ts
- src/assets/loader/parsers/loadWebFont.ts
- src/assets/loader/parsers/textures/utils/createTexture.ts
- src/assets/loader/workers/WorkerManager.ts
- src/assets/loader/workers/checkImageBitmap.worker.ts
- src/assets/loader/workers/loadImageBitmap.worker.ts
- src/assets/resolver/Resolver.ts
- src/assets/resolver/__tests__/Resolver.test.ts
- src/assets/types.ts
- src/compressed-textures/basis/worker/loadBasisOnWorker.ts
- src/compressed-textures/ktx2/worker/ktx.worker.ts
- src/compressed-textures/ktx2/worker/loadKTX2onWorker.ts
- src/scene/text-bitmap/init.ts
- src/scene/text-html/__tests__/getFontCss.test.ts
- src/scene/text-html/utils/getFontCss.ts
- src/scene/text-html/utils/loadFontCSS.ts
- tests/visual/assets/cloud-pot-pma.png
- tests/visual/scenes/text/text-dynamic-update.scene.ts
- tests/visual/scenes/textures/premultiplied-alpha.scene.ts
- tests/visual/snapshots/html-text-family-multi-scene-ts-webgl1.png
- tests/visual/snapshots/html-text-family-multi-scene-ts-webgl2.png
- tests/visual/snapshots/html-text-family-multi-scene-ts-webgpu.png
- tests/visual/snapshots/premultiplied-alpha-scene-ts-webgl1.png
- tests/visual/snapshots/premultiplied-alpha-scene-ts-webgl2.png
- tests/visual/snapshots/premultiplied-alpha-scene-ts-webgpu.png
- types/Temp.d.ts

</details>



The Assets system in PixiJS is a unified, promise-based pipeline for discovering, loading, and caching game resources. It replaces the legacy `Loader` class from earlier versions with a more robust architecture comprising four primary sub-systems: the **Assets** static interface, the **Resolver**, the **Loader**, and the **Cache**.

## Overview of the Assets System

The `Assets` class serves as the high-level entry point for developers. It coordinates the data flow between URL resolution, physical loading, and memory management [src/assets/Assets.ts:78-80]().

### Core Components

| Component | Class | Responsibility |
| :--- | :--- | :--- |
| **API Wrapper** | `Assets` | Static interface for all operations (load, add, get, unload) [src/assets/Assets.ts:241](). |
| **Resolver** | `Resolver` | Maps aliases to URLs and handles format/resolution selection [src/assets/resolver/Resolver.ts:78](). |
| **Loader** | `Loader` | Executes the physical loading of files via `LoaderParser` plugins [src/assets/loader/Loader.ts:111](). |
| **Cache** | `Cache` | Stores loaded assets in memory for instant retrieval [src/assets/cache/Cache.ts:11]().

### System Data Flow

The following diagram illustrates how a request for an asset moves through the system components.

**Asset Loading Pipeline**
```mermaid
graph TD
    User["User Code: Assets.load('hero')"] --> Assets["Assets (Static Class)"]
    Assets --> Resolver["Resolver (URL Mapping)"]
    Resolver --> BestURL["Selects best URL (e.g., hero@2x.webp)"]
    BestURL --> Loader["Loader (Fetch & Parse)"]
    Loader --> CacheCheck{"Is in Cache?"}
    CacheCheck -- Yes --> Return["Return Cached Promise"]
    CacheCheck -- No --> Network["Fetch from Network"]
    Network --> Parsers["LoaderParsers (Texture, JSON, etc.)"]
    Parsers --> Cache["Store in Cache"]
    Cache --> Return
```
Sources: [src/assets/Assets.ts:544-580](), [src/assets/loader/Loader.ts:186-220](), [src/assets/resolver/Resolver.ts:44-70]()

---

## The Resolver

The `Resolver` is responsible for "unresolving" an alias or a complex source pattern into a specific, loadable URL [src/assets/resolver/Resolver.ts:44-49](). It handles retina resolution selection (e.g., `@2x`) and file format preferences based on browser support [src/assets/resolver/Resolver.ts:52-65]().

### URL Aliasing and Bundles
Assets can be grouped into **Bundles**, allowing developers to load related assets for a specific game scene or level in one call [src/assets/Assets.ts:128-140]().

- **`Assets.add()`**: Manually registers an alias to a source [src/assets/Assets.ts:457]().
- **`Assets.addBundle()`**: Groups multiple assets under a single bundle ID [src/assets/Assets.ts:483]().
- **`Assets.init()`**: Can ingest an `AssetsManifest` to configure the entire Resolver state at startup [src/assets/Assets.ts:311-325]().

### Preference Logic
The Resolver uses `prefer()` rules to decide which version of an asset to load when multiple sources are provided.
- **Resolution**: Prefers `@2x`, `@3x`, etc., based on `window.devicePixelRatio` [src/assets/resolver/Resolver.ts:85]().
- **Format**: Prefers modern formats like `webp` or `avif` if the browser supports them [src/assets/Assets.ts:173-179]().

Sources: [src/assets/resolver/Resolver.ts:149-165](), [src/assets/Assets.ts:156-179]()

---

## The Loader Pipeline

The `Loader` is a low-level engine that manages the physical transfer of data [src/assets/loader/Loader.ts:101-104](). It uses a collection of `LoaderParser` objects to determine how to process different file types.

### Implementation Detail: Promise Caching
The Loader maintains a `promiseCache`. If multiple parts of an application request the same URL simultaneously, the Loader returns the same promise to ensure the network request only happens once [src/assets/loader/Loader.ts:171]().

### Loader Configuration
The `LoadOptions` interface allows for granular control over the loading behavior:
- **`strategy`**: Can be `throw` (default), `skip`, or `retry` [src/assets/loader/Loader.ts:58-62]().
- **`retryCount`**: Number of attempts for the `retry` strategy [src/assets/loader/Loader.ts:72-74]().
- **`onProgress`**: A callback receiving a normalized `0.0` to `1.0` value [src/assets/loader/Loader.ts:28-31]().

**Code Entity Space: Loader Internals**
```mermaid
classDiagram
    class Loader {
        +promiseCache: Record~string, Promise~
        +parsers: LoaderParser[]
        +load(url, options)
        -_getLoadPromiseAndParser(url, data)
    }
    class LoaderParser {
        +id: string
        +test(url): boolean
        +load(url, options): Promise
        +unload(asset): void
    }
    Loader o-- LoaderParser : uses
```
Sources: [src/assets/loader/Loader.ts:111-171](), [src/assets/loader/parsers/LoaderParser.ts:1-50]()

### Worker-based Loading

The `WorkerManager` class [src/assets/loader/workers/WorkerManager.ts:18]() facilitates offloading asset processing to Web Workers, preventing the main thread from being blocked. This is particularly useful for computationally intensive tasks like decoding `ImageBitmap` [src/assets/loader/workers/WorkerManager.ts:83-96]() or compressed textures like Basis [src/compressed-textures/basis/worker/loadBasisOnWorker.ts:40-46]() and KTX2 [src/compressed-textures/ktx2/worker/loadKTX2onWorker.ts:40-46]().

The `WorkerManager` maintains a pool of workers and a queue for tasks. When a task is requested (e.g., `loadImageBitmap`), it's added to the queue. An available worker from the pool picks up the task, processes it, and returns the result. If no workers are available, the task waits in the queue [src/assets/loader/workers/WorkerManager.ts:183-196](). The number of workers is limited by `navigator.hardwareConcurrency` [src/assets/loader/workers/WorkerManager.ts:119-121]().

**WorkerManager Workflow**
```mermaid
graph TD
    Request["Assets.load() Request"] --> WorkerManager["WorkerManager (src/assets/loader/workers/WorkerManager.ts)"]
    WorkerManager --> Queue["_queue (Pending Tasks)"]
    Queue --> _next["_next() (Process Queue)"]
    _next --> GetWorker["_getWorker()"]
    GetWorker -- "Worker Available" --> WorkerPool["_workerPool (Idle Workers)"]
    GetWorker -- "New Worker Needed" --> CreateWorker["new LoadImageBitmapWorker()"]
    CreateWorker --> WorkerPool
    WorkerPool --> Worker["Worker (e.g., loadImageBitmap.worker.ts)"]
    Worker --> ProcessTask["Process ImageBitmap / Basis / KTX2"]
    ProcessTask --> PostMessage["worker.postMessage()"]
    PostMessage --> WorkerManagerCallback["_complete() (Resolve/Reject Promise)"]
    WorkerManagerCallback --> ReturnWorker["_returnWorker()"]
    ReturnWorker --> WorkerPool
```
Sources: [src/assets/loader/workers/WorkerManager.ts:18-208](), [src/assets/loader/workers/loadImageBitmap.worker.ts:1-10](), [src/compressed-textures/basis/worker/loadBasisOnWorker.ts:1-57](), [src/compressed-textures/ktx2/worker/loadKTX2onWorker.ts:1-57]()

---

## Cache System

The `Cache` is a simple key-value store. Unlike the `Loader` which caches *promises* of active requests, the `Cache` stores the *finalized* asset objects (like `Texture` or `Spritesheet`) [src/assets/cache/Cache.ts:11-15]().

### Interaction with Assets API
When `Assets.load()` is called, the system first checks the `Cache`. If the asset is present, it is returned immediately. When `Assets.unload()` is called, the asset is removed from the cache and its `destroy()` method is typically invoked via the corresponding `LoaderParser.unload` implementation [src/assets/Assets.ts:684-690]().

Sources: [src/assets/cache/Cache.ts:11-40](), [src/assets/Assets.ts:634-650]()

---

## Background Loading

PixiJS includes a `BackgroundLoader` that can load assets in the background during idle time without blocking the main thread or showing a loading bar to the user [src/assets/BackgroundLoader.ts:10-15]().

### Implementation
The `BackgroundLoader` uses a queue system. It starts loading assets one by one only when the `Assets` system is not actively processing a foreground `load()` or `loadBundle()` request [src/assets/Assets.ts:758-765]().

**Background Loading Workflow**
```mermaid
graph LR
    Queue["Background Queue"] --> Process["Process Next Asset"]
    Process --> ActiveCheck{"Is Foreground Loader Busy?"}
    ActiveCheck -- Yes --> Wait["Wait for Idle"]
    ActiveCheck -- No --> Load["Loader.load()"]
    Load --> Queue
```
Sources: [src/assets/BackgroundLoader.ts:50-80](), [src/assets/Assets.ts:5-10]()

---

## Summary of Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `Assets.init()` | [src/assets/Assets.ts:311]() | Initializes the system with preferences and manifests. |
| `Assets.load()` | [src/assets/Assets.ts:544]() | Resolves and loads one or more assets. |
| `Assets.get()` | [src/assets/Assets.ts:634]() | Synchronously retrieves an asset from the Cache. |
| `Resolver.resolve()` | [src/assets/resolver/Resolver.ts:417]() | Internal method to turn an alias into a `ResolvedAsset` object. |
| `Loader.load()` | [src/assets/loader/Loader.ts:275]() | Internal method to trigger the `LoaderParser` chain. |

Sources: [src/assets/Assets.ts:1-800](), [src/assets/resolver/Resolver.ts:1-500](), [src/assets/loader/Loader.ts:1-350]()

---

# Page: Asset Parsers and Spritesheets

# Asset Parsers and Spritesheets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eslint.config.mjs
- examples/html-source_interactive_form.ts
- playground/vite.config.ts
- src/assets/AssetExtension.ts
- src/assets/cache/parsers/cacheTextureArray.ts
- src/assets/loader/__tests__/Loader.test.ts
- src/assets/loader/parsers/LoaderParser.ts
- src/assets/loader/parsers/loadJson.ts
- src/assets/loader/parsers/loadTxt.ts
- src/assets/loader/parsers/textures/loadSVG.ts
- src/assets/loader/parsers/textures/loadTextures.ts
- src/assets/loader/parsers/textures/loadVideoTextures.ts
- src/assets/resolver/parsers/resolveTextureUrl.ts
- src/bundle.gif.ts
- src/bundle.html-source.ts
- src/environment-browser/BrowserAdapter.ts
- src/environment-webworker/WebWorkerAdapter.ts
- src/environment/ImageLike.ts
- src/environment/adapter.ts
- src/environment/autoDetectEnvironment.ts
- src/environment/canvas/ICanvasRenderingContext2D.ts
- src/environment/index.ts
- src/gif/GifAsset.ts
- src/gif/GifSource.ts
- src/gif/GifSprite.ts
- src/gif/__tests__/GifAsset.test.ts
- src/gif/__tests__/GifSource.test.ts
- src/gif/__tests__/GifSprite.test.ts
- src/gif/index.ts
- src/html-source/ElementImageSource.ts
- src/html-source/HTMLSource.ts
- src/html-source/HTMLSourceMixins.d.ts
- src/html-source/HTMLSourceTypes.ts
- src/html-source/glUploadHTMLResource.ts
- src/html-source/gpuUploadHTMLResource.ts
- src/rendering/renderers/gl/texture/utils/getSupportedGlCompressedTextureFormats.ts
- src/rendering/renderers/gl/texture/utils/mapFormatToGlInternalFormat.ts
- src/rendering/renderers/gpu/GpuExtensions.ts
- src/rendering/renderers/shared/extract/ExtractSystem.ts
- src/scene/sprite-animated/AnimatedSprite.ts
- src/scene/sprite-animated/__tests__/AnimatedSprite.test.ts
- src/scene/text-html/HTMLTextRenderData.ts
- src/scene/text-html/utils/getSVGUrl.ts
- src/scene/text-html/utils/measureHtmlText.ts
- src/spritesheet/Spritesheet.ts
- src/spritesheet/__tests__/Spritesheet.test.ts
- src/spritesheet/__tests__/spritesheetAsset.test.ts
- src/spritesheet/spritesheetAsset.ts
- src/utils/browser/detectVideoAlphaMode.ts
- tests/utils/blobToBase64.ts
- tests/utils/index.ts
- tests/utils/waitForPendingHTMLText.ts

</details>



This page documents the technical implementation of asset parsing within PixiJS, focusing on the `LoaderParser` interface and its concrete implementations for textures, videos, SVGs, web fonts, and complex atlas structures like Spritesheets.

## The LoaderParser Interface

The `Assets` system uses a plugin-based architecture where different file types are handled by objects implementing the `LoaderParser` interface. These parsers are registered with the `ExtensionType.LoadParser` [src/assets/loader/parsers/textures/loadTextures.ts:109-113]().

### Parser Lifecycle
1.  **Test**: The `test` method checks if the URL or data is compatible with the parser [src/assets/loader/parsers/textures/loadTextures.ts:121-124]().
2.  **Load**: The `load` method performs the asynchronous retrieval and processing [src/assets/loader/parsers/textures/loadTextures.ts:126-172]().
3.  **Unload**: The `unload` method cleans up GPU resources and memory [src/assets/loader/parsers/textures/loadTextures.ts:174-177]().

Sources: [src/assets/loader/parsers/textures/loadTextures.ts:103-178](), [src/assets/loader/parsers/LoaderParser.ts:8-16]()

---

## Texture and Video Parsers

### Image Textures (`loadTextures`)
The default image parser prioritizes performance by using `ImageBitmap` and Web Workers where available.

*   **Worker Integration**: If `preferWorkers` is enabled, it uses `WorkerManager` to decode images off the main thread [src/assets/loader/parsers/textures/loadTextures.ts:130-135]().
*   **Fallback**: If Workers or `createImageBitmap` are unsupported, it falls back to standard `HTMLImageElement` loading [src/assets/loader/parsers/textures/loadTextures.ts:141-162]().
*   **Source Creation**: It wraps the resulting resource in an `ImageSource` with `premultiply-alpha-on-upload` by default [src/assets/loader/parsers/textures/loadTextures.ts:164-169]().

### Video Textures (`loadVideoTextures`)
Handles video formats (mp4, webm, etc.) and initializes the `VideoSource`.

*   **Capabilities Check**: Uses `testVideoFormat` to determine browser support for specific MIME types [src/assets/loader/parsers/textures/loadVideoTextures.ts:119-142]().
*   **Configuration**: Supports options like `autoPlay`, `muted`, `loop`, and `playsinline` passed via the asset data [src/assets/loader/parsers/textures/loadVideoTextures.ts:191-210]().
*   **Playback Synchronization**: `VideoSource` uses `requestVideoFrameCallback` (if available) or the shared `Ticker` to upload new frames to the GPU [src/rendering/renderers/shared/texture/sources/VideoSource.ts:169-210]().

### SVG Parsers (`loadSvg`)
SVGs can be loaded in two modes via `LoadSVGConfig`:
1.  **Texture Mode**: Renders the SVG to a canvas at a specific resolution and creates an `ImageSource` [src/assets/loader/parsers/textures/loadSVG.ts:92-135]().
2.  **Graphics Mode**: Parses the SVG XML into a `GraphicsContext`, allowing it to be rendered as vector data [src/assets/loader/parsers/textures/loadSVG.ts:137-147]().

Sources: [src/assets/loader/parsers/textures/loadTextures.ts:103-178](), [src/assets/loader/parsers/textures/loadVideoTextures.ts:162-220](), [src/rendering/renderers/shared/texture/sources/VideoSource.ts:59-210](), [src/assets/loader/parsers/textures/loadSVG.ts:50-90]()

---

## Spritesheet Parsing and Animation

The `Spritesheet` class manages a collection of textures derived from a single atlas image and a JSON definition.

### Spritesheet Data Flow
The `spritesheetAsset` extension handles the coordinated loading of the JSON and its associated image [src/spritesheet/spritesheetAsset.ts:84-133]().

| Entity | Role |
| :--- | :--- |
| `SpritesheetData` | Interface defining the JSON structure (frames, animations, meta) [src/spritesheet/Spritesheet.ts:50-93]() |
| `spritesheetAsset` | The `AssetExtension` that connects the JSON loader to the Spritesheet parser [src/spritesheet/spritesheetAsset.ts:84-86]() |
| `Spritesheet.parse()` | The internal logic that crops the base texture into individual `Texture` objects [src/spritesheet/Spritesheet.ts:265-310]() |

### Spritesheet Loading Diagram
This diagram shows how the `Assets` system resolves a Spritesheet request.

Title: Spritesheet Loading Sequence
```mermaid
sequenceDiagram
    participant A as Assets
    participant R as Resolver
    participant L as Loader
    participant SP as SpritesheetParser
    participant S as Spritesheet

    A->>R: resolve("atlas.json")
    R-->>A: { src: "atlas.json", loadParser: "spritesheet" }
    A->>L: load("atlas.json")
    L->>L: loadJson("atlas.json")
    L->>SP: testParse(jsonContent)
    SP->>L: load(json.meta.image)
    L-->>SP: baseTexture
    SP->>S: new Spritesheet(baseTexture, jsonContent)
    S->>S: parse()
    Note over S: Creates sub-textures<br/>from frame data
    SP-->>L: Spritesheet Instance
    L-->>A: Spritesheet Instance
```
Sources: [src/spritesheet/spritesheetAsset.ts:134-186](), [src/spritesheet/Spritesheet.ts:265-275]()

### AnimatedSprite Integration
`Spritesheet` automatically groups frames into animations if the `animations` key is present in the JSON [src/spritesheet/Spritesheet.ts:55](). These arrays of textures can be passed directly to an `AnimatedSprite`.

*   **Animation Speed**: Controlled via `animationSpeed` (default 1) [src/scene/sprite-animated/AnimatedSprite.ts:77]().
*   **Update Loop**: By default, it uses `Ticker.shared` to advance frames [src/scene/sprite-animated/AnimatedSprite.ts:121-123]().

Sources: [src/spritesheet/Spritesheet.ts:312-328](), [src/scene/sprite-animated/AnimatedSprite.ts:60-129]()

---

## GIF Support

PixiJS provides dedicated support for GIF animations through `GifSource` and `GifSprite`.

*   **`GifSource`**: This class is responsible for parsing GIF data, extracting individual frames, and managing their display times. It uses a worker-based approach for efficient decoding.
*   **`GifSprite`**: Extends `Sprite` and provides playback controls similar to `AnimatedSprite`, but specifically tailored for GIF data. It handles frame advancement, looping, and callbacks for animation events [src/gif/GifSprite.ts:223-900]().
    *   **Options**: `GifSpriteOptions` allows configuration of `animationSpeed`, `loop`, `autoPlay`, `onComplete`, `onLoop`, `onFrameChange`, and a fallback `fps` [src/gif/GifSprite.ts:49-184]().
    *   **Update Mechanism**: Similar to `AnimatedSprite`, it can auto-update using `Ticker.shared` or be manually updated [src/gif/GifSprite.ts:103-115]().

Sources: [src/gif/GifSprite.ts:223-900](), [src/gif/GifSprite.ts:49-184]()

---

## HTML Sources

PixiJS can render HTML content as textures, allowing for dynamic and rich text or UI elements within the scene graph. This is achieved through `ElementImageSource` and associated upload mechanisms.

*   **`ElementImageSource`**: This `TextureSource` subclass takes an HTML `HTMLElement` as its resource. It captures the rendered state of the HTML element and provides it as a texture [src/html-source/ElementImageSource.ts:1-10]().
*   **`glUploadHTMLResource` / `gpuUploadHTMLResource`**: These functions are responsible for taking the rendered HTML content (typically a `CanvasRenderingContext2D` or `ImageBitmap` generated from the HTML) and uploading it to the GPU as a texture for WebGL and WebGPU renderers, respectively [src/html-source/glUploadHTMLResource.ts](), [src/html-source/gpuUploadHTMLResource.ts]().
*   **Usage**: This functionality is primarily leveraged by `HTMLText` for rendering rich text, but can also be used for embedding other HTML elements.

Sources: [src/html-source/ElementImageSource.ts:1-10](), [src/html-source/glUploadHTMLResource.ts](), [src/html-source/gpuUploadHTMLResource.ts]()

---

## Technical Mapping: Data to Entities

The following diagram maps the relationship between raw data inputs and the PixiJS classes that handle them.

Title: Asset Data to Code Entity Mapping
```mermaid
graph TD
    subgraph "Input Data"
        JSON[".json file"]
        IMG[".png / .jpg / .avif / .webp file"]
        VID[".mp4 / .webm file"]
        SVG[".svg file"]
        GIF[".gif file"]
        HTML[HTML String / HTMLElement]
    end

    subgraph "Loader Parsers"
        P_JSON["loadJson"]
        P_TEX["loadTextures"]
        P_VID["loadVideoTextures"]
        P_SVG["loadSvg"]
        P_GIF["loadGif"]
        P_HTML["loadHTML"]
        P_SS["spritesheetAsset.loader"]
    end

    subgraph "PixiJS Core Entities"
        T_SRC["ImageSource"]
        V_SRC["VideoSource"]
        SVG_GC["GraphicsContext"]
        GIF_SRC["GifSource"]
        HTML_SRC["ElementImageSource"]
        TEX["Texture"]
        SS["Spritesheet"]
        AS["AnimatedSprite"]
        GS["GifSprite"]
    end

    JSON --> P_JSON
    P_JSON --> P_SS
    IMG --> P_TEX
    P_TEX --> T_SRC
    T_SRC --> TEX
    VID --> P_VID
    P_VID --> V_SRC
    V_SRC --> TEX
    SVG --> P_SVG
    P_SVG --> TEX
    P_SVG --> SVG_GC
    GIF --> P_GIF
    P_GIF --> GIF_SRC
    GIF_SRC --> GS
    HTML --> P_HTML
    P_HTML --> HTML_SRC
    HTML_SRC --> TEX
    P_SS --> SS
    TEX -.-> SS
    SS -.-> TEX
    SS -.-> AS
    TEX -.-> AS
```
Sources: [src/assets/loader/parsers/textures/loadTextures.ts:103-113](), [src/assets/loader/parsers/textures/loadVideoTextures.ts:162-171](), [src/assets/loader/parsers/textures/loadSVG.ts:50-60](), [src/spritesheet/spritesheetAsset.ts:128-132](), [src/gif/GifAsset.ts:29-38](), [src/html-source/HTMLSourceTypes.ts:1-10]()

---

# Page: Events and Accessibility

# Events and Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/pixijs-events/SKILL.md
- src/accessibility/AccessibilityMixins.d.ts
- src/accessibility/AccessibilitySystem.ts
- src/accessibility/__tests__/AccessibilitySystem.test.ts
- src/accessibility/__tests__/accessibleTarget.test.ts
- src/accessibility/accessibilityTarget.ts
- src/events/EventBoundary.ts
- src/events/EventBoundaryTypes.ts
- src/events/EventSystem.ts
- src/events/EventsMixins.d.ts
- src/events/FederatedEvent.ts
- src/events/FederatedEventMap.ts
- src/events/FederatedEventTarget.ts
- src/events/FederatedMouseEvent.ts
- src/events/FederatedPointerEvent.ts
- src/events/FederatedWheelEvent.ts
- src/events/__docs__/events.md
- src/events/__tests__/EventBoundary.test.ts
- src/events/__tests__/EventSystem.test.ts
- src/events/deprecatedTypes.ts

</details>



The Events and Accessibility systems in PixiJS provide a robust infrastructure for handling user interactions and ensuring content is available to assistive technologies. These systems work in tandem to map low-level browser inputs (mouse, touch, pointer) to high-level scene graph interactions and accessible DOM representations.

## Federated Event System

PixiJS utilizes a **Federated Event System** that implements the [W3C Pointer Events](https://www.w3.org/TR/pointerevents/) standard. This system normalizes various input types into a single consistent API, allowing developers to write interaction logic once for both desktop and mobile platforms.

### Core Components

*   **`EventSystem`**: The main manager for input normalization. It listens to native browser events on the canvas and converts them into `FederatedEvent` objects [src/events/EventSystem.ts:202-210](). It also manages the `EventBoundary` and `EventsTicker` [src/events/EventSystem.ts:2-4]().
*   **`EventBoundary`**: Acts as a "barrier" for hit-testing and event dispatch. It determines which `Container` in the scene graph is the target of an event by performing recursive hit tests [src/events/EventBoundary.ts:80-86](). It also manages event propagation and pooling of `FederatedEvent` instances [src/events/EventBoundary.ts:139-140]().
*   **`FederatedEvent`**: A synthetic event class that mirrors the DOM `UIEvent` interface, providing standard properties like `target`, `currentTarget`, and `path`, as well as propagation control via `stopPropagation()` [src/events/FederatedEvent.ts:130-198](). Specific event types like `FederatedPointerEvent`, `FederatedMouseEvent`, and `FederatedWheelEvent` extend this base class [src/events/FederatedPointerEvent.ts:49-50]().
*   **`EventsTicker`**: A utility class that provides a mechanism for dispatching events on every frame, particularly useful for `dynamic` event modes [src/events/EventTicker.ts:4-4]().

### Interaction Flow

The following diagram illustrates how a native browser event is processed and dispatched through the PixiJS hierarchy.

**Event Propagation Architecture**

```mermaid
graph TD
    subgraph "Browser Layer"
        Native["Native Event (Pointer/Mouse/Touch)"]
    end

    subgraph "Event System Space"
        ES["EventSystem"]
        ET["EventsTicker"]
        EB["EventBoundary"]
        FE["FederatedEvent"]
        FPE["FederatedPointerEvent"]
        FME["FederatedMouseEvent"]
        FWE["FederatedWheelEvent"]
    end

    subgraph "Scene Graph Space"
        Root["rootTarget (Container)"]
        Target["Hit Target (Container)"]
    end

    Native -- "Dispatches" --> ES
    ES -- "Normalizes & Maps" --> EB
    EB -- "Hit Tests" --> Root
    Root -- "Propagates to" --> Target
    Target -- "Dispatches" --> FE
    FE -- "Subclasses" --> FPE
    FE -- "Subclasses" --> FME
    FE -- "Subclasses" --> FWE
    ES -- "Uses for dynamic events" --> ET
```

Sources: [src/events/EventSystem.ts:202-210](), [src/events/EventBoundary.ts:80-86](), [src/events/FederatedEvent.ts:130-198](), [src/events/EventTicker.ts:4-4](), [src/events/FederatedPointerEvent.ts:49-50]()

For details, see [Event System](#10.1).

---

## Accessibility System

The **Accessibility System** provides screen reader and keyboard navigation support by creating an accessible DOM layer that sits directly over the PixiJS canvas. This layer mirrors the interactive elements of the scene graph, allowing assistive technologies to interact with WebGL/WebGPU content as if it were standard HTML.

### Key Features

*   **`AccessibilitySystem`**: Manages the creation and positioning of a "shadow DOM" of `div` elements that overlay interactive containers [src/accessibility/AccessibilitySystem.ts:90-100](). It handles the mapping of PixiJS `Container` properties to HTML attributes for accessibility [src/accessibility/AccessibilitySystem.ts:181-193]().
*   **`accessibleTarget` Mixin**: Automatically mixed into the `Container` class, providing properties like `accessible`, `accessibleTitle`, and `tabIndex` to any display object [src/accessibility/accessibilityTarget.ts:175-187](). These properties control how the `AccessibilitySystem` generates the corresponding DOM elements.
*   **Automatic Activation**: By default, the system remains dormant until the user presses the `Tab` key, at which point the accessible overlay is generated [src/accessibility/AccessibilitySystem.ts:114-135](). This behavior can be configured via `AccessibilitySystemOptions` [src/accessibility/AccessibilitySystem.ts:33-54]().

### System Relationship

This diagram shows how the `AccessibilitySystem` bridges the internal `Container` state to external DOM elements used by screen readers.

**Accessibility Mapping Architecture**

```mermaid
graph LR
    subgraph "PixiJS Internal"
        C["Container"]
        AT["AccessibleTarget (Mixin)"]
    end

    subgraph "AccessibilitySystem"
        AS["AccessibilitySystem"]
        Pool["_pools (Div Recycling)"]
        AHTMLE["AccessibleHTMLElement"]
    end

    subgraph "DOM Layer"
        Div["HTML Div Element"]
        Canvas["HTMLCanvasElement"]
    end

    C -- "Applies properties" --> AT
    AT -- "Registers with" --> AS
    AS -- "Creates/Manages" --> AHTMLE
    AHTMLE -- "Is a" --> Div
    Div -- "Positioned over" --> Canvas
    AS -- "Uses for performance" --> Pool
```

Sources: [src/accessibility/AccessibilitySystem.ts:90-100](), [src/accessibility/accessibilityTarget.ts:148-163](), [src/accessibility/AccessibilityMixins.d.ts:7-7](), [src/accessibility/AccessibilitySystem.ts:164-165]()

### Interaction Modes

The system supports various `eventMode` settings on `Container` objects to optimize performance and define interaction behavior:

| Mode | Description |
| :--- | :--- |
| `none` | Ignores all interaction events, including children [src/events/FederatedEventTarget.ts:161](). |
| `passive` | **Default.** Does not emit events and ignores hit testing on itself and non-interactive children. Interactive children will still emit events [src/events/FederatedEventTarget.ts:161](). |
| `auto` | Does not emit events but is hit tested if parent is interactive [src/events/FederatedEventTarget.ts:161](). |
| `static` | Emits events and is hit tested. Use for stationary interactive elements like buttons [src/events/FederatedEventTarget.ts:161](). |
| `dynamic` | Emits events and is hit tested but will also receive mock interaction events fired from a ticker to allow for interaction when the mouse isn't moving [src/events/FederatedEventTarget.ts:161](). |

For details, see [Accessibility](#10.2).

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/pixijs-events/SKILL.md
- src/events/EventBoundary.ts
- src/events/EventBoundaryTypes.ts
- src/events/EventSystem.ts
- src/events/EventsMixins.d.ts
- src/events/FederatedEvent.ts
- src/events/FederatedEventMap.ts
- src/events/FederatedEventTarget.ts
- src/events/FederatedMouseEvent.ts
- src/events/FederatedPointerEvent.ts
- src/events/FederatedWheelEvent.ts
- src/events/__docs__/events.md
- src/events/__tests__/EventBoundary.test.ts
- src/events/__tests__/EventSystem.test.ts
- src/events/deprecatedTypes.ts

</details>



The PixiJS Event System provides a robust, federated model for handling user interactions such as mouse, touch, and pointer events. It normalizes native browser events into a consistent `FederatedEvent` structure and manages complex propagation (bubbling and capturing) through the display hierarchy.

## Core Architecture

The system is built on three primary pillars:
1.  **EventSystem**: The high-level manager that hooks into the browser's DOM and normalizes incoming native events [src/events/EventSystem.ts:202-211]().
2.  **EventBoundary**: The logic engine that performs hit-testing and manages the event lifecycle (dispatch, propagation, and target resolution) [src/events/EventBoundary.ts:80-86]().
3.  **FederatedEvents**: Synthetic, DOM-compliant event objects that mirror standard `PointerEvent`, `MouseEvent`, and `WheelEvent` interfaces [src/events/FederatedEvent.ts:130-131]().

### Data Flow: From Native to Federated

The following diagram illustrates how a native DOM event is transformed and propagated through the PixiJS architecture.

**Event Translation and Dispatch Flow**
```mermaid
graph TD
    subgraph "Browser Space"
        A["Native Event (PointerEvent/TouchEvent)"]
    end

    subgraph "EventSystem (Code Entity)"
        B["EventSystem.onPointerModel()"]
        C["EventSystem.bootstrapEvent()"]
        D["EventSystem.rootBoundary"]
    end

    subgraph "EventBoundary (Code Entity)"
        E["EventBoundary.mapPointerDown() / mapPointerMove()"]
        F["EventBoundary.hitTest()"]
        G["EventBoundary.dispatchEvent()"]
        H["EventBoundary.propagate()"]
    end

    subgraph "Scene Graph"
        I["Target Container"]
        J["Parent Containers (Bubbling)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```
Sources: [src/events/EventSystem.ts:202-211](), [src/events/EventBoundary.ts:150-173](), [src/events/EventBoundary.ts:417-430]()

---

## EventSystem

The `EventSystem` is a renderer-level system registered via the `ExtensionType.WebGLSystem` or `WebGPUSystem` [src/events/EventSystem.ts:202-211](). Its primary responsibility is normalization. It maps touch events to pointer events and ensures that coordinates are correctly translated from the DOM space into the PixiJS screen space.

### Key Responsibilities
- **Normalization**: Maps `touchstart` to `pointerdown`, `touchmove` to `pointermove`, etc. [src/events/EventSystem.ts:16-22]().
- **Feature Toggling**: Allows enabling/disabling specific features like `globalMove`, `click`, or `wheel` for performance optimization [src/events/EventSystem.ts:117-199]().
- **Ticker Integration**: Uses `EventsTicker` to handle `dynamic` event modes, ensuring interactive elements update even when the pointer is stationary [src/events/EventSystem.ts:149-157]().

Sources: [src/events/EventSystem.ts:16-22](), [src/events/EventSystem.ts:117-199](), [src/events/EventSystem.ts:202-211]()

---

## EventBoundary

The `EventBoundary` acts as a "barrier" and dispatcher. While the `EventSystem` handles the root boundary (the canvas), developers can create additional boundaries for sub-sections of the scene graph [src/events/EventBoundary.ts:23-38]().

### Hit Testing and Interaction Modes
The boundary determines the target of an event using `hitTest(x, y)` [src/events/EventBoundary.ts:417-430](). This process is governed by the `eventMode` of Containers:

| Mode | Description |
| :--- | :--- |
| `none` | Ignores all interaction; prevents hit testing on children [src/events/FederatedEventTarget.ts:161](). |
| `passive` | **Default**. Does not emit events itself; only interactive children emit events [src/events/FederatedEventTarget.ts:161](). |
| `auto` | Hit tested only if a parent is interactive [src/events/FederatedEventTarget.ts:161](). |
| `static` | Standard interaction; emits events and is hit tested [src/events/FederatedEventTarget.ts:161](). |
| `dynamic` | Same as static, but receives synthetic events from the ticker [src/events/FederatedEventTarget.ts:161](). |

### Propagation Model
The boundary implements a standard three-phase propagation model:
1.  **Capture Phase**: Event trickles down from the `rootTarget` to the target.
2.  **At Target**: Event is triggered on the target.
3.  **Bubble Phase**: Event bubbles up from the target back to the `rootTarget` [src/events/EventBoundary.ts:84-86]().

**Event Propagation Mapping**
```mermaid
graph TD
    subgraph "EventBoundary.propagate()"
        direction TB
        P1["Capture Phase (Path: Root -> Target)"]
        P2["At Target Phase"]
        P3["Bubble Phase (Path: Target -> Root)"]
    end

    subgraph "Code Implementation"
        F1["EventBoundary.notifyTarget()"]
        F2["FederatedEvent.stopPropagation()"]
    end

    P1 --> F1
    P2 --> F1
    P3 --> F1
    F1 -.-> F2
```
Sources: [src/events/EventBoundary.ts:810-840](), [src/events/EventBoundary.ts:861-890](), [src/events/FederatedEvent.ts:238-245]()

---

## Federated Events

PixiJS uses `FederatedEvent` and its subclasses to provide a familiar API for web developers.

### Class Hierarchy
- **FederatedEvent**: Base class implementing the standard `UIEvent` interface [src/events/FederatedEvent.ts:130]().
    - **FederatedMouseEvent**: Adds coordinates (`client`, `global`, `screen`) and button states [src/events/FederatedMouseEvent.ts:48-51]().
    - **FederatedPointerEvent**: Adds pointer-specific data like `pressure`, `tiltX`, `tiltY`, and `pointerId` [src/events/FederatedPointerEvent.ts:49-55]().
    - **FederatedWheelEvent**: Adds scroll delta information.

### Coordinate Systems
`FederatedMouseEvent` provides several points for coordinate tracking:
- `global`: Coordinates in the world/stage space [src/events/FederatedMouseEvent.ts:116]().
- `client`: Coordinates relative to the canvas DOM element [src/events/FederatedMouseEvent.ts:74]().
- `screen`: Coordinates relative to the renderer's screen [src/events/FederatedMouseEvent.ts:128]().
- `getLocalPosition(container)`: A utility to transform the global event position into any container's local space [src/events/FederatedMouseEvent.ts:170-173]().

Sources: [src/events/FederatedEvent.ts:130](), [src/events/FederatedMouseEvent.ts:48-128](), [src/events/FederatedPointerEvent.ts:49-132]()

---

## Integration and Mixins

The event system is integrated into the core `Container` class via TypeScript mixins. This allows any `Container` to have properties like `onclick`, `onpointerdown`, and `eventMode` [src/events/init.ts:1-7]().

### Global Events
If `EventSystemFeatures.globalMove` is enabled, the system tracks the pointer even when it leaves the bounds of a specific container. This triggers events like `globalpointermove`, which are essential for implementing drag-and-drop functionality [src/events/EventSystem.ts:140-160]().

Sources: [src/events/init.ts:1-7](), [src/events/EventSystem.ts:140-160](), [src/events/FederatedEventTarget.ts:164-202]()

---

# Page: Accessibility

# Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/accessibility/AccessibilityMixins.d.ts
- src/accessibility/AccessibilitySystem.ts
- src/accessibility/__tests__/AccessibilitySystem.test.ts
- src/accessibility/__tests__/accessibleTarget.test.ts
- src/accessibility/accessibilityTarget.ts

</details>



The Accessibility system in PixiJS provides screen reader and keyboard navigation support by creating an accessible DOM layer over the WebGL/WebGPU canvas. This layer synchronizes with the PixiJS scene graph, allowing assistive technologies to interact with visual elements as if they were standard HTML elements.

## AccessibilitySystem

The `AccessibilitySystem` is the core engine responsible for managing the lifecycle of the accessible DOM tree. It is registered as a renderer extension for both WebGL and WebGPU [src/accessibility/AccessibilitySystem.ts:93-99]().

### Activation Lifecycle

By default, the system remains dormant to avoid unnecessary DOM overhead. It activates based on user intent or configuration:
1.  **Keyboard Interaction**: The system listens for the `Tab` key (`KEY_CODE_TAB = 9`). Upon detection, it calls `setAccessibilityEnabled(true)` [src/accessibility/AccessibilitySystem.ts:501-512]().
2.  **Programmatic Control**: Developers can force activation via `renderer.accessibility.setAccessibilityEnabled(true)` [src/accessibility/AccessibilitySystem.ts:76-79]().
3.  **Deactivation**: If `deactivateOnMouseMove` is enabled (default), moving the mouse will disable the accessibility layer [src/accessibility/AccessibilitySystem.ts:522-530]().

### Data Flow: Scene to DOM

The system operates by hooking into the renderer's `postrender` phase. It traverses the scene graph and generates a "shadow" DOM of `<div>` or other semantic elements that mirror the position and metadata of `Container` objects marked as `accessible`.

#### Accessibility System Architecture
```mermaid
graph TD
    subgraph "PixiJS Scene Graph"
        A["Container (accessible: true)"] --> B["Container (accessible: true)"]
    end

    subgraph "AccessibilitySystem"
        C["postrender()"] --> D["update()"]
        D --> E["_updateAccessibleObjects()"]
        E --> F["_pools (DOM Element Pool)"]
    end

    subgraph "Accessibility DOM Layer"
        G["_div (Container Div)"]
        H["AccessibleHTMLElement (button/h1/etc)"]
    end

    A -- "Metadata" --> E
    F -- "Recycle/Create" --> H
    H -- "Append" --> G
    G -- "Overlay" --> I["Canvas Element"]
```
Sources: [src/accessibility/AccessibilitySystem.ts:281-300](), [src/accessibility/AccessibilitySystem.ts:165-165]()

## AccessibleTarget Mixin

The `AccessibleTarget` interface defines the properties added to every `Container` via PixiJS's mixin system [src/accessibility/AccessibilityMixins.d.ts:7-10](). These properties allow developers to define how an object should be perceived by screen readers.

| Property | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `accessible` | `boolean` | `false` | Enables accessibility tracking for this object [src/accessibility/accessibilityTarget.ts:44](). |
| `accessibleTitle` | `string` | `null` | Sets the `title` attribute of the shadow DOM element [src/accessibility/accessibilityTarget.ts:57](). |
| `accessibleHint` | `string` | `null` | Sets the `aria-label` attribute [src/accessibility/accessibilityTarget.ts:69](). |
| `tabIndex` | `number` | `0` | Controls the keyboard navigation order [src/accessibility/accessibilityTarget.ts:85](). |
| `accessibleType` | `string` | `'button'` | The HTML tag to use (e.g., 'button', 'h1', 'link') [src/accessibility/accessibilityTarget.ts:99](). |
| `accessibleText` | `string` | `null` | Inner text content for the shadow element [src/accessibility/accessibilityTarget.ts:125](). |
| `accessibleChildren`| `boolean` | `true` | If `false`, prevents all children from being accessible [src/accessibility/accessibilityTarget.ts:141](). |

Sources: [src/accessibility/accessibilityTarget.ts:32-142]()

## Implementation Details

### DOM Management and Pooling
To maintain performance, `AccessibilitySystem` uses an internal pool (`_pools`) to recycle DOM elements [src/accessibility/AccessibilitySystem.ts:165-165](). Elements are grouped by their `tagName` (defined by `accessibleType`). When a container is no longer rendered or its `accessible` property becomes `false`, its associated `_accessibleDiv` is returned to the pool [src/accessibility/AccessibilitySystem.ts:394-403]().

### Coordinate Synchronization
The system calculates the screen-space bounding box of accessible containers during `update()`.
1. It retrieves the world bounds of the container [src/accessibility/AccessibilitySystem.ts:355-356]().
2. It translates these bounds into CSS pixels relative to the canvas [src/accessibility/AccessibilitySystem.ts:365-375]().
3. It updates the `style` of the `AccessibleHTMLElement` to perfectly overlay the visual representation [src/accessibility/AccessibilitySystem.ts:377-386]().

### Mobile Support: The Touch Hook
On mobile devices (tablets and phones), the system creates a "Touch Hook" [src/accessibility/AccessibilitySystem.ts:195-199](). This is a tiny, invisible button (`_hookDiv`) located at coordinates (-1000, -1000). When a mobile screen reader (like VoiceOver or TalkBack) focuses this hook, the `AccessibilitySystem` activates immediately [src/accessibility/AccessibilitySystem.ts:484-492]().

#### Entity Mapping: Code to Concept
```mermaid
graph LR
    subgraph "Natural Language"
        N1["Screen Reader Support"]
        N2["Keyboard Navigation"]
        N3["Semantic Elements"]
    end

    subgraph "Code Entity Space"
        C1["AccessibilitySystem"]
        C2["AccessibleTarget"]
        C3["AccessibleHTMLElement"]
        C4["_onKeyDown"]
    end

    N1 --> C1
    N2 --> C4
    N3 --> C3
    C1 -- "uses" --> C2
    C2 -- "manages" --> C3
```
Sources: [src/accessibility/AccessibilitySystem.ts:57-89](), [src/accessibility/accessibilityTarget.ts:148-163]()

## Integration with Renderer

The `AccessibilitySystem` is automatically initialized when using `Application` or `autoDetectRenderer` unless `skipExtensionImports` is set to `true`.

Key functions in the rendering lifecycle:
- `init(options)`: Configures default behavior such as `debug` mode or `activateOnTab` [src/accessibility/AccessibilitySystem.ts:232-249]().
- `postrender()`: The entry point for the update loop, ensuring the DOM layer matches the latest frame [src/accessibility/AccessibilitySystem.ts:281-300]().
- `destroy()`: Cleans up the DOM overlay, touch hooks, and event listeners [src/accessibility/AccessibilitySystem.ts:540-565]().

Sources: [src/accessibility/AccessibilitySystem.ts:90-113]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/pixijs-core-concepts/SKILL.md
- skills/pixijs-core-concepts/references/renderers.md
- skills/pixijs-create/SKILL.md
- skills/pixijs-custom-rendering/SKILL.md
- skills/pixijs-custom-rendering/references/advanced-gpu.md
- skills/pixijs-performance/SKILL.md
- skills/pixijs/SKILL.md
- skills/pixijs/references/index.md
- src/__docs__/concepts/architecture.md
- src/extensions/Extensions.ts
- src/extensions/__docs__/extensions.md
- src/index.docs.ts
- src/rendering/__docs__/rendering.md
- src/rendering/__docs__/textures.md
- src/rendering/index.ts
- src/rendering/renderers/__tests__/RendererLoader.test.ts
- src/rendering/renderers/canvas/CanvasRenderer.ts
- src/rendering/renderers/gl/texture/__tests__/GlIntegerTexture.test.ts
- src/rendering/renderers/gl/texture/uploaders/glUploadBufferImageResource.ts
- src/rendering/renderers/gl/texture/utils/mapFormatToGlFormat.ts
- src/rendering/renderers/gpu/shader/utils/__tests__/generateGpuLayoutGroups.test.ts
- src/rendering/renderers/gpu/texture/__tests__/GpuIntegerTexture.test.ts
- src/rendering/renderers/gpu/texture/uploaders/gpuUploadBufferImageResource.ts
- src/rendering/renderers/shared/texture/__tests__/BufferImageSource.test.ts
- src/rendering/renderers/shared/texture/sources/BufferImageSource.ts
- src/rendering/renderers/shared/texture/utils/__tests__/getTexelRangeRects.test.ts
- src/rendering/renderers/shared/texture/utils/getTexelRangeRects.ts
- src/rendering/renderers/shared/view/__tests__/ViewSystem.test.ts
- src/utils/logging/deprecation.ts

</details>



This page provides definitions and technical context for PixiJS-specific terminology, architectural concepts, and domain-specific jargon used throughout the codebase.

## Core Scene Graph Concepts

### Container
The base class for all scene graph objects. It handles hierarchical transformations, child management, and event emission [src/scene/container/Container.ts:41-84](). Unlike previous versions, `Container` in v8 is highly modularized using mixins for features like culling, bounds calculation, and rendering [src/scene/container/Container.ts:1-25]().

### RenderGroup
A logical grouping within the scene graph that allows PixiJS to optimize transformations. A `RenderGroup` maintains its own set of local transforms and can be updated independently of other groups [src/scene/container/RenderGroup.ts:1-24](). It is a key part of the v8 optimization strategy to reduce the cost of deep scene graph updates [src/scene/container/utils/updateRenderGroupTransforms.ts:1-20]().

### View
An interface for any `Container` that has a visual representation (e.g., `Sprite`, `Mesh`, `Text`). Views provide a `renderPipeId` which tells the renderer which pipe should handle their drawing [src/scene/sprite/Sprite.ts:169-169](), [src/scene/text/Text.ts:167-167]().

### Anchor & Pivot
*   **Anchor**: Used primarily by `Sprite` and `Text`. It is a normalized value (0-1) representing the origin of the texture relative to the object's position [src/scene/sprite/Sprite.ts:79-79]().
*   **Pivot**: The origin point (in pixels) around which the object rotates and scales [src/scene/container/Container.ts:46-46]().

Sources: [src/scene/container/Container.ts:1-25](), [src/scene/container/Container.ts:41-84](), [src/scene/container/Container.ts:46-46](), [src/scene/container/RenderGroup.ts:1-24](), [src/scene/container/utils/updateRenderGroupTransforms.ts:1-20](), [src/scene/sprite/Sprite.ts:169-169](), [src/scene/sprite/Sprite.ts:79-79](), [src/scene/text/Text.ts:167-167]()

---

## Rendering Pipeline Terminology

### Render Pipe
A specialized handler responsible for translating a specific type of `View` into rendering instructions. For example, the `SpritePipe` handles `Sprite` objects, while the `TextPipe` handles `Text` objects [src/rendering/renderers/shared/instructions/RenderPipe.ts:1-10]().

### Batcher
A system that combines multiple draw calls into a single one by merging geometry and textures. PixiJS uses a `Batcher` to significantly improve performance when rendering many similar objects like Sprites [src/rendering/batcher/shared/Batcher.ts:1-20](). It uses platform-specific adaptors like `GlBatchAdaptor` [src/rendering/batcher/gl/GlBatchAdaptor.ts:1-10]() and `GpuBatchAdaptor` [src/rendering/batcher/gpu/GpuBatchAdaptor.ts:1-10]().

### Instruction
A low-level command generated by the `RenderPipe` and consumed by the `InstructionSystem`. Instructions represent atomic GPU operations like "Draw these triangles" or "Bind this texture" [src/rendering/renderers/shared/instructions/Instruction.ts:1-10]().

### Natural Language to Code Entity Mapping: Rendering Pipeline

The following diagram maps high-level rendering concepts to their specific implementations in the PixiJS core.

**Rendering Architecture Map**
```mermaid
graph TD
    subgraph "Scene Space"
        A["Sprite / Text / Graphics"] -- "has" --> B["renderPipeId"]
    end

    subgraph "Pipe Space"
        B -- "lookup" --> C["RenderPipe"]
        C -- "generates" --> D["Instruction"]
    end

    subgraph "Hardware Space"
        D -- "executed by" --> E["InstructionSystem"]
        E -- "calls" --> F["WebGLRenderer / WebGPURenderer"]
    end

    style A fill:none,stroke-width:2px
    style C fill:none,stroke-width:2px
    style F fill:none,stroke-width:2px
```
Sources: [src/rendering/renderers/shared/instructions/RenderPipe.ts:1-10](), [src/scene/sprite/Sprite.ts:169-169](), [src/rendering/renderers/shared/instructions/Instruction.ts:1-10]()

---

## Texture & Resource Management

### TextureSource
The raw data backing a texture. It contains the actual pixels (from an `Image`, `Canvas`, `Video`, etc.) and information about how that data should be uploaded to the GPU [src/rendering/renderers/shared/texture/sources/TextureSource.ts:94-112](). Multiple `Texture` objects can share a single `TextureSource` (common in spritesheets).

### Texture
A wrapper around a `TextureSource` that defines a specific frame (rectangle) and UV coordinates. This allows for "sub-textures" where one large image contains many smaller sprites [src/rendering/renderers/shared/texture/Texture.ts:143-147]().

### BufferImageSource
A specialized `TextureSource` that uses a `TypedArray` or `ArrayBuffer` as its resource. It allows for direct manipulation of pixel data in memory and supports partial updates to the GPU texture [src/rendering/renderers/shared/texture/sources/BufferImageSource.ts:128-132](). The `update()` method can be used to upload only a specific range of texels to the GPU [src/rendering/renderers/shared/texture/sources/BufferImageSource.ts:197-255](), [skills/pixijs-custom-rendering/references/advanced-gpu.md:22-33](), [src/rendering/renderers/gl/texture/uploaders/glUploadBufferImageResource.ts:73-118](), [src/rendering/renderers/gpu/texture/uploaders/gpuUploadBufferImageResource.ts:39-59]().

### TexturePool
A utility for recycling textures, especially useful for temporary `RenderTexture` objects used in filters to avoid constant allocation and garbage collection [src/rendering/renderers/shared/texture/TexturePool.ts:1-15]().

### GC (Garbage Collection) System
A PixiJS-specific system (`GCSystem`) that manages the lifecycle of GPU resources like textures and buffers. It tracks usage and automatically unloads resources from the GPU if they haven't been used for a specific duration [src/rendering/renderers/shared/GCSystem.ts:1-10](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:131-134]().

Sources: [src/rendering/renderers/shared/GCSystem.ts:1-10](), [src/rendering/renderers/shared/texture/sources/BufferImageSource.ts:128-132](), [src/rendering/renderers/shared/texture/sources/BufferImageSource.ts:197-255](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:131-134](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:94-112](), [src/rendering/renderers/shared/texture/Texture.ts:143-147](), [src/rendering/renderers/shared/texture/TexturePool.ts:1-15](), [src/rendering/renderers/gl/texture/uploaders/glUploadBufferImageResource.ts:73-118](), [src/rendering/renderers/gpu/texture/uploaders/gpuUploadBufferImageResource.ts:39-59](), [skills/pixijs-custom-rendering/references/advanced-gpu.md:22-33]()

---

## Graphics & Geometry

### GraphicsContext
A reusable set of drawing instructions (paths, fills, strokes). By separating the context from the `Graphics` display object, PixiJS allows multiple objects to share the same geometry, reducing memory and processing overhead [src/scene/graphics/shared/GraphicsContext.ts:76-83]().

### Buffer
A wrapper for GPU-side data. PixiJS uses `Buffer` to store vertex data, index data, and uniform data [src/rendering/renderers/shared/buffer/Buffer.ts:1-10](). It is managed by `GlBufferSystem` [src/rendering/renderers/gl/buffer/GlBufferSystem.ts:1-10]() or `GpuBufferSystem` [src/rendering/renderers/gpu/buffer/GpuBufferSystem.ts:1-10]().

### Natural Language to Code Entity Mapping: Graphics System

**Graphics Data Flow**
```mermaid
graph LR
    subgraph "User API"
        G["Graphics Object"] -- "uses" --> GC["GraphicsContext"]
    end

    subgraph "Data Generation"
        GC -- "contains" --> INST["GraphicsInstructions"]
        INST -- "converted by" --> GCS["GraphicsContextSystem"]
    end

    subgraph "GPU Resources"
        GCS -- "allocates" --> BUF["Buffer (Vertex/Index)"]
        GCS -- "manages" --> TEX["Texture (Fills/Patterns)"]
    end

    style G fill:none,stroke-width:2px
    style GC fill:none,stroke-width:2px
    style BUF fill:none,stroke-width:2px
```
Sources: [src/scene/graphics/shared/GraphicsContext.ts:71-83](), [src/scene/graphics/shared/GraphicsContextSystem.ts:1-15](), [src/rendering/renderers/shared/buffer/Buffer.ts:1-10]()

---

## Glossary Table of Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **UV** | UV Coordinates | Texture mapping coordinates (U=horizontal, V=vertical) [src/rendering/renderers/shared/texture/Texture.ts:35-44](). |
| **SRT** | Scale, Rotation, Translation | The components of a 2D transformation matrix [src/scene/container/Container.ts:43-49](). |
| **RT** | Render Target | A surface (like a texture or canvas) that the GPU draws into [src/rendering/renderers/shared/renderTarget/RenderTarget.ts:1-10](). |
| **AABB** | Axis-Aligned Bounding Box | The simplest form of bounds calculation used for culling [src/scene/container/bounds/Bounds.ts:1-15](). |
| **VBO** | Vertex Buffer Object | (Internal Jargon) Refers to the GPU buffer containing vertex data [src/rendering/renderers/gl/buffer/GlBufferSystem.ts:1-10](). |
| **UBO** | Uniform Buffer Object | A GPU buffer that stores uniform data, allowing for efficient updates and sharing of uniform values across multiple shaders. Required for WebGPU, optional for WebGL2+ [skills/pixijs-custom-rendering/SKILL.md:109-110](). |
| **WGSL** | WebGPU Shading Language | The shading language used for WebGPU [skills/pixijs-custom-rendering/SKILL.md:46-46](). |
| **GLSL** | OpenGL Shading Language | The shading language used for WebGL [skills/pixijs-custom-rendering/SKILL.md:44-44](). |

Sources: [src/rendering/renderers/shared/texture/Texture.ts:35-44](), [src/scene/container/Container.ts:43-49](), [src/scene/container/bounds/Bounds.ts:1-15](), [src/rendering/renderers/gl/buffer/GlBufferSystem.ts:1-10](), [src/rendering/renderers/shared/renderTarget/RenderTarget.ts:1-10](), [skills/pixijs-custom-rendering/SKILL.md:109-110](), [skills/pixijs-custom-rendering/SKILL.md:44-46]()