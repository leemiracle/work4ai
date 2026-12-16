# Page: Phaser Overview

# Phaser Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .nvmrc
- CHANGELOG.md
- README.md
- package-lock.json
- package.json
- src/const.js
- src/core/Game.js
- src/phaser-arcade-physics.js
- src/phaser-core.js
- src/phaser-esm.js
- src/phaser-no-physics.js
- src/phaser.js

</details>



Phaser is a fast, free, and fun open source HTML5 game framework that offers WebGL and Canvas rendering across desktop and mobile web browsers. Actively developed for over 10 years, it is maintained by Phaser Studio Inc. and a large open-source community [README.md:9-13]().

## What is Phaser?

Phaser is a comprehensive game development framework that enables developers to create HTML5 games using JavaScript or TypeScript. It provides a robust set of tools, systems, and APIs for handling common game development tasks including rendering, physics, input management, animation, sound, and asset loading [README.md:11-11](), [src/phaser.js:13-22]().

Phaser 4 is a major release built on a brand-new WebGL renderer. The entire rendering pipeline from v3 has been replaced with a modern, node-based architecture that manages WebGL state properly, handles context loss gracefully, and is significantly faster [README.md:90-90]().

Key capabilities of Phaser include:
- **Battle-tested**: Over a decade of development and tens of thousands of shipped games [README.md:81-81]().
- **Truly cross-platform**: Runs on desktop/mobile browsers, YouTube Playables, Discord Activities, Twitch Overlays, and native apps via 3rd party wrappers [README.md:11-11](), [README.md:82-82]().
- **AI-ready**: Includes a comprehensive set of AI agent skills that give coding agents deep knowledge of every Phaser subsystem [README.md:86-86]().
- **Framework agnostic**: Works with React, Vue, Angular, Svelte, or plain JS/TS [README.md:84-84]().

Sources: [README.md:9-13](), [README.md:81-90](), [package.json:2-5](), [src/phaser.js:13-22]()

## Core Architecture

Phaser's architecture is built around a main `Game` class that serves as the central controller, orchestrating various specialized manager systems and starting the main game loop.

### Code Entity Mapping
The following diagram maps the high-level system names to the specific JavaScript classes and files that implement them.

```mermaid
graph TD
    subgraph "CoreController[src/core/Game.js]"
        Game["Phaser.Game"]
    end

    subgraph "GlobalManagers"
        TextureManager["TextureManager (src/textures/TextureManager.js)"]
        CacheManager["CacheManager (src/cache/CacheManager.js)"]
        InputManager["InputManager (src/input/InputManager.js)"]
        SceneManager["SceneManager (src/scene/SceneManager.js)"]
        ScaleManager["ScaleManager (src/scale/ScaleManager.js)"]
        PluginManager["PluginManager (src/plugins/PluginManager.js)"]
        AnimationManager["AnimationManager (src/animations/AnimationManager.js)"]
        DataManager["DataManager (src/data/DataManager.js)"]
    end

    subgraph "LifecycleAndRendering"
        TimeStep["TimeStep (src/core/TimeStep.js)"]
        Renderer["WebGLRenderer / CanvasRenderer (src/renderer/)"]
    end

    Game --> TextureManager
    Game --> CacheManager
    Game --> InputManager
    Game --> SceneManager
    Game --> ScaleManager
    Game --> PluginManager
    Game --> AnimationManager
    Game --> DataManager
    Game --> TimeStep
    Game --> Renderer
```
Sources: [src/core/Game.js:7-29](), [src/core/Game.js:152-244](), [src/phaser.js:24-60]()

### The Game Instance
The `Phaser.Game` instance [src/core/Game.js:57]() is responsible for:
- **Boot Process**: Handling DOM readiness and internal system initialization [src/core/Game.js:38-41]().
- **Configuration**: Parsing the `GameConfig` via the `Config` class [src/core/Game.js:73]().
- **Renderer Creation**: Initializing either a `WebGLRenderer` or `CanvasRenderer` using `CreateRenderer` [src/core/Game.js:14-14]().
- **Global Systems**: Instantiating managers for animations [src/core/Game.js:160](), textures [src/core/Game.js:171](), cache [src/core/Game.js:182](), and input [src/core/Game.js:21]().

For details on how to initialize and configure the engine, see [Getting Started](#1.1) and [Game Configuration](#1.2).

## Phaser 4 Redesign Philosophy

Phaser 4 introduces a major shift in internal architecture while maintaining a familiar public API for v3 developers [README.md:90-90]().

### New Render Node Architecture
The v3 pipeline system is replaced with a node-based renderer. Each render node handles a single task, and the system uses just-in-time rendering where nothing hits the GPU until absolutely necessary [README.md:94-97]().
- **WebGL State Management**: Proper handling of context loss and restoration is now built-in [README.md:90-90]().
- **Optimized Batching**: Quads now use index buffers to reduce vertex upload costs by a third [README.md:96-96]().

### Unified Filter System
Phaser 4 unifies FX and Masks into a single **Filter** system. Filters can now be applied to any `GameObject` or `Camera` [README.md:98-100]().
- **Library of Effects**: Includes Bloom, Blur, Glow, Shadow, Vignette, and new additions like `ImageLight` and `GradientMap` [README.md:101-102]().
- **Masking**: Masks are now filters, allowing a `Container` of filtered objects to act as a mask source [README.md:104-105]().

### High-Performance Objects
- **SpriteGPULayer**: A new game object designed to render millions of sprites by storing all member data in static GPU buffers [README.md:106-110]().

Sources: [README.md:88-110]()

## Subsystem Overview

Phaser is divided into several major subsystems that work together to form the engine.

| Subsystem | Primary Code Entities | Description |
|-----------|-----------------------|-------------|
| **Scene System** | `SceneManager`, `Scene`, `Systems` | Organizes game states and logic into modular "Scenes" [src/core/Game.js:25-25](), [src/phaser.js:50-51](). |
| **Input** | `InputManager`, `InputPlugin` | Handles mouse, touch, keyboard, and gamepad events [src/core/Game.js:21-21](), [src/phaser.js:42-42](). |
| **Rendering** | `WebGLRenderer`, `CanvasRenderer`, `RenderNode` | The dual-mode rendering engine supporting `AUTO`, `WEBGL`, and `CANVAS` [src/const.js:43-71](). |
| **Physics** | `ArcadePhysics`, `MatterPhysics` | Built-in simulation for collisions and dynamics [src/phaser.js:45-45](), [src/phaser-arcade-physics.js:38-40](). |
| **Animations** | `AnimationManager`, `AnimationState` | Global management of frame-based sprite animations [src/core/Game.js:8-8](), [src/phaser.js:27-27](). |
| **Textures** | `TextureManager`, `Texture`, `Frame` | Manages image assets, sprite sheets, and atlases [src/core/Game.js:27-27](), [src/phaser.js:53-53](). |
| **Device** | `Device` | Detects hardware capabilities and OS environments [src/core/Game.js:17-17](). |

### System Integration Diagram
This diagram shows how different subsystems interact during the game loop execution.

```mermaid
sequenceDiagram
    participant TS as "TimeStep (src/core/TimeStep.js)"
    participant SM as "SceneManager (src/scene/SceneManager.js)"
    participant S as "Scene (src/scene/Scene.js)"
    participant R as "Renderer (src/renderer/)"

    TS->>SM: "step(time, delta)"
    SM->>S: "update(time, delta)"
    Note over S: "User Game Logic"
    TS->>SM: "render(renderer)"
    SM->>R: "preRender()"
    SM->>S: "render(renderer)"
    Note over S: "RenderNode Graph Traversal"
    SM->>R: "postRender()"
```
Sources: [src/core/Game.js:28-28](), [src/core/Game.js:25-25](), [src/phaser.js:39-40]()

## Child Pages

For detailed technical information, please refer to the following child pages:

- **[Getting Started](#1.1)** — Covers installation via NPM or CDN [README.md:21-49](), the `create-phaser-game` CLI tool [README.md:51-65](), and using AI agent skills for development [README.md:86-86]().
- **[Game Configuration](#1.2)** — Details the `GameConfig` object, including renderer selection constants (`AUTO`, `WEBGL`, `CANVAS`, `HEADLESS`) [src/const.js:43-83](), scale settings, and debug headers.

Sources: [README.md:21-65](), [src/const.js:43-83](), [src/core/Game.js:73-73]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/CONTRIBUTING.md
- .github/ISSUE_TEMPLATE/bug_report.md
- .github/ISSUE_TEMPLATE/feature_request.md
- .github/PULL_REQUEST_TEMPLATE.md
- .github/no-response.yml
- .gitignore
- .npmignore
- .nvmrc
- CHANGELOG.md
- README.md
- config/webpack-nospector.config.js
- config/webpack.config.js
- config/webpack.dist.config.js
- package-lock.json
- package.json
- scripts/bundle-shaders.js
- scripts/copy-esm-to-examples-watch.js
- scripts/copy-to-examples-watch.js
- scripts/copy-to-examples.js
- src/const.js
- src/core/Game.js

</details>



This guide provides the essential technical information to set up and begin developing with Phaser 4. Phaser is a fast, free, and fun open-source HTML5 game framework that offers WebGL and Canvas rendering across desktop and mobile web browsers.

## Installation and Setup

Phaser 4 can be integrated into projects via several distribution methods, ranging from package managers to direct CDN links.

### Using the Create Phaser Game CLI
The recommended way to start a new project is using the official CLI tool, which provides interactive templates for various frameworks (React, Vue, Angular, Svelte, etc.) and bundlers (Vite, Webpack, Rollup, etc.).

```bash
npm create @phaserjs/game@latest
npx @phaserjs/create-game@latest
yarn create @phaserjs/game
pnpm create @phaserjs/game@latest
bun create @phaserjs/game@latest
```

Sources: [README.md:51-61]()

### Package Managers
Install Phaser as a dependency in an existing project:

```bash
npm install phaser
```

Then import it into your JavaScript or TypeScript files:

```javascript
import Phaser from 'phaser';
```

Sources: [README.md:21-33](), [package.json:2-3]()

### CDN Distribution
For quick prototyping, you can include the pre-built bundles directly in your HTML. Phaser 4 is available on jsDelivr and cdnjs.

```html
<script src="//cdn.jsdelivr.net/npm/phaser@4.1.0/dist/phaser.js"></script>
<script src="//cdn.jsdelivr.net/npm/phaser@4.1.0/dist/phaser.min.js"></script>
```

Sources: [README.md:35-49]()

## Build System and Entry Points

Phaser 4 uses Webpack for its internal build process. The codebase supports multiple entry points depending on the required feature set, allowing developers to optimize bundle sizes.

| Entry Point | File Path | Description |
|---|---|---|
| **Standard** | `src/phaser.js` | The full framework including all systems and physics. [package.json:11-11]() |
| **Arcade Physics** | `src/phaser-arcade-physics.js` | Standard build but excludes Matter.js physics. [config/webpack.dist.config.js:17-18]() |
| **ESM** | `src/phaser-esm.js` | Modern ECMAScript Module build. [config/webpack.dist.config.js:76-77]() |

### Build Scripts
The `package.json` defines several key scripts for development and distribution:
- `npm run build`: Generates a development build in the `/build` folder. [package.json:31-31]()
- `npm run dist`: Generates production-ready minified bundles in the `/dist` folder. [package.json:34-34]()
- `npm run watch`: Rebuilds automatically on source changes. [package.json:32-32]()
- `npm run bundleshaders`: Executes `scripts/bundle-shaders.js` to compile GLSL shaders into the source. [package.json:38-38]()

Sources: [package.json:28-46](), [config/webpack.config.js:8-31](), [config/webpack.dist.config.js:7-119]()

## Core Architecture Overview

The `Phaser.Game` instance acts as the central hub, managing the boot process and global systems.

### System Initialization Data Flow
When a `new Phaser.Game(config)` is called, the following systems are initialized and attached to the game instance:

| System | Class / Entity | Responsibility |
|---|---|---|
| **Config** | `Phaser.Core.Config` | Parses and stores read-only game settings. [src/core/Game.js:73-73]() |
| **Renderer** | `CreateRenderer` | Initializes WebGL or Canvas rendering context. [src/core/Game.js:14-14]() |
| **Textures** | `TextureManager` | Manages all images, atlases, and frames. [src/core/Game.js:171-171]() |
| **Animations** | `AnimationManager` | Global registry for sprite animations. [src/core/Game.js:160-160]() |
| **Scenes** | `SceneManager` | Handles the lifecycle and switching of game states. [src/core/Game.js:25-25]() |
| **Input** | `InputManager` | Centralized handling for Mouse, Touch, and Keyboard. [src/core/Game.js:21-21]() |

### Code Entity Mapping: Game Boot Sequence
This diagram maps the high-level boot process to the specific code entities responsible for each phase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Start Game"]
        Setup["System Setup"]
        RenderInit["Renderer Init"]
        LoopStart["Main Loop Start"]
    end

    subgraph "Code Entity Space"
        Constructor["Phaser.Game.initialize"]
        ConfigClass["Phaser.Core.Config"]
        CreateRenderer["Phaser.Core.CreateRenderer"]
        TimeStep["Phaser.Core.TimeStep"]
        DebugHeader["Phaser.Core.DebugHeader"]
    end

    Start --> Constructor
    Constructor --> ConfigClass
    ConfigClass --> Setup
    Setup --> CreateRenderer
    CreateRenderer --> RenderInit
    RenderInit --> DebugHeader
    DebugHeader --> TimeStep
    TimeStep --> LoopStart
```

Sources: [src/core/Game.js:57-196](), [src/core/Game.js:14-16](), [src/core/Game.js:28-28]()

## AI Agent Knowledge (Skills)

Phaser 4 is designed to be "AI-ready." The repository includes a `skills/` directory containing structured knowledge files. These files provide LLMs and AI coding agents with deep technical context for every subsystem, including component mixin patterns, render node architecture, and event emitter signatures. This makes Phaser 4 an ideal framework for AI-assisted development.

Sources: [README.md:86-87]()

## TypeScript Integration

Phaser 4 provides first-class TypeScript support. Definitions are generated from JSDoc comments using a custom toolchain.

- **Type Definitions**: Located at `types/phaser.d.ts`. [package.json:12-12]()
- **Generation Tool**: The `tsgen` script (using `scripts/tsgen`) parses the source and produces the definition file. [package.json:39-43]()
- **Usage**: IDEs like VS Code use these definitions to provide autocomplete and type checking. [README.md:69-71]()

### Code Entity Mapping: Framework Namespaces
The following diagram illustrates how the `Phaser` root namespace exposes its various subsystems as defined in the framework architecture.

```mermaid
graph LR
    subgraph "Root Namespace"
        P["Phaser"]
    end

    subgraph "Core Modules"
        P -->|"Core"| CO["src/core/Game.js"]
        P -->|"Renderer"| RE["src/renderer"]
        P -->|"Textures"| TX["src/textures/TextureManager.js"]
        P -->|"Animations"| AN["src/animations/AnimationManager.js"]
        P -->|"Input"| IN["src/input/InputManager.js"]
        P -->|"Scenes"| SC["src/scene/SceneManager.js"]
    end

    subgraph "Constants"
        P -->|"AUTO/WEBGL/CANVAS"| CST["src/const.js"]
    end
```

Sources: [src/core/Game.js:7-29](), [src/const.js:13-151]()

## Key Constants

Phaser uses numerical constants for core configuration, primarily defined in `src/const.js`.

| Constant | Value | Description |
|---|---|---|
| `Phaser.AUTO` | 0 | Automatically detect WebGL support, fallback to Canvas. [src/const.js:48-48]() |
| `Phaser.CANVAS` | 1 | Force the Canvas 2D renderer. [src/const.js:59-59]() |
| `Phaser.WEBGL` | 2 | Force the WebGL renderer. [src/const.js:71-71]() |
| `Phaser.HEADLESS` | 3 | No rendering; used for unit testing. [src/const.js:83-83]() |
| `Phaser.FOREVER` | -1 | Used for infinite loops/repeats. [src/const.js:94-94]() |

Sources: [src/const.js:39-95]()

## Development Workflow

1. **Setup**: Use `npm create @phaserjs/game` or `npm install phaser`. [README.md:51-61]()
2. **Configuration**: Define a `GameConfig` object specifying the renderer, dimensions, and initial Scenes. [src/core/Game.js:55-56]()
3. **Build**: Use `npm run build` for development or `npm run dist` for production. [package.json:31-34]()
4. **Testing**: Run `npm run test` to execute the Vitest suite. [package.json:44-44]()

Sources:
- [README.md:1-120]()
- [package.json:1-87]()
- [src/core/Game.js:1-196]()
- [src/const.js:1-154]()
- [config/webpack.config.js:1-56]()
- [config/webpack.dist.config.js:1-120]()

---

# Page: Game Configuration

# Game Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/v4/4.NEXT/CHANGGELOG-v4.NEXT.md
- src/actions/SetRotation.js
- src/core/Config.js
- src/core/CreateRenderer.js
- src/core/DebugHeader.js
- src/core/TimeStep.js
- src/core/VisibilityHandler.js
- src/core/typedefs/AudioConfig.js
- src/core/typedefs/BannerConfig.js
- src/core/typedefs/BootCallback.js
- src/core/typedefs/CallbacksConfig.js
- src/core/typedefs/DOMContainerConfig.js
- src/core/typedefs/FPSConfig.js
- src/core/typedefs/GameConfig.js
- src/core/typedefs/GamepadInputConfig.js
- src/core/typedefs/ImagesConfig.js
- src/core/typedefs/KeyboardInputConfig.js
- src/core/typedefs/LoaderConfig.js
- src/core/typedefs/RenderConfig.js
- src/core/typedefs/ScaleConfig.js
- src/dom/CreateDOMContainer.js
- src/renderer/webgl/typedefs/DrawingContextOptions.js

</details>



The Phaser Game Configuration is a central object that defines how your Phaser game instance behaves, from renderer selection to physics properties. This object is passed when creating a new Phaser game and serves as the single source of configuration for all of Phaser's internal systems. In Phaser 4, this configuration also manages the modern node-based WebGL renderer and unified filter system.

## Overview

To create a Phaser game, you'll need to create a configuration object and pass it to the `Phaser.Game` constructor. The `Phaser.Game` instance is the main controller responsible for handling the boot process, parsing configuration values, and setting up global systems like sound and input.

```javascript
const config = {
    type: Phaser.AUTO,
    width: 800,
    height: 600,
    scene: {
        preload: preload,
        create: create,
        update: update
    }
};

const game = new Phaser.Game(config);
```

Sources: [src/core/typedefs/GameConfig.js:1-34](), [src/core/Config.js:18-34]()

## Configuration Flow and Data Entities

When a `Game` instance is initialized, it immediately creates a `Phaser.Core.Config` instance [src/core/Config.js:35-40](). This class parses the raw `GameConfig` object, resolves all values, and applies defaults.

### Natural Language to Code Entity Mapping

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL1["'How big is the game?'"]
        NL2["'Which renderer should I use?'"]
        NL3["'How do I handle window resizing?'"]
        NL4["'Show a custom console banner'"]
    end

    subgraph "Code Entity Space"
        CE1["Phaser.Core.Config.width / height"]
        CE2["Phaser.Core.Config.renderType"]
        CE3["Phaser.Core.Config.scaleMode"]
        CE4["Phaser.Core.Config.bannerConfig"]
        
        CONST_AUTO["CONST.AUTO (0)"]
        CONST_WEBGL["CONST.WEBGL (2)"]
        CONST_CANVAS["CONST.CANVAS (1)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CONST_AUTO
    NL2 --> CONST_WEBGL
    NL2 --> CONST_CANVAS
    NL3 --> CE3
    NL4 --> CE4
```

Sources: [src/core/Config.js:35-138](), [src/core/typedefs/GameConfig.js:5-9](), [src/const.js:1-20]()

### Implementation Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Game as "Phaser.Game"
    participant Config as "Phaser.Core.Config"
    participant Renderer as "Phaser.Core.CreateRenderer"
    participant Debug as "Phaser.Core.DebugHeader"

    Dev->>Game: new Game(GameConfig)
    Game->>Config: new Config(config)
    Note over Config: Resolves defaults for<br/>Scale, Render, Audio, etc.
    Config-->>Game: config instance
    Game->>Renderer: CreateRenderer(game)
    Note over Renderer: Selects WebGL or Canvas<br/>based on config.renderType
    Game->>Debug: DebugHeader(game)
    Note over Debug: Outputs styled banner<br/>to browser console
```

Sources: [src/core/Config.js:39-158](), [src/core/DebugHeader.js:24-32](), [src/core/CreateRenderer.js:25-31]()

## Core Configuration Structures

### Render Configuration (`RenderConfig`)
The `render` property in `GameConfig` allows fine-tuning of the pipeline, including the v4 node-based WebGL architecture [src/core/typedefs/RenderConfig.js:2-27]().

| Property | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `antialias` | `boolean` | `true` | Uses linear interpolation for textures. |
| `pixelArt` | `boolean` | `false` | Sets `antialias: false` and `roundPixels: true`. |
| `batchSize` | `number` | `16384` | Number of quads per WebGL batch. |
| `maxTextures` | `number` | `-1` | Max GPU textures to use (-1 uses all available). |
| `renderNodes` | `object` | `undefined` | Map of custom Render Nodes for the WebGL Renderer. |

Sources: [src/core/typedefs/RenderConfig.js:2-27](), [src/core/typedefs/GameConfig.js:35-52]()

### Scale Manager Configuration (`ScaleConfig`)
The `scale` configuration is processed within the `Config` class and determines how the canvas is sized and positioned.

```javascript
// Internal resolution in Config.js
var scaleConfig = GetValue(config, 'scale', null);
this.width = GetValue(scaleConfig, 'width', 1024, config);
this.height = GetValue(scaleConfig, 'height', 768, config);
this.scaleMode = GetValue(scaleConfig, (scaleConfig) ? 'mode' : 'scaleMode', 0, config);
this.autoCenter = GetValue(scaleConfig, 'autoCenter', 0, config);
```

Sources: [src/core/Config.js:53-93](), [src/core/typedefs/ScaleConfig.js:1-18]()

## Renderer Selection Constants
The `renderType` property (aliased as `type` in `GameConfig`) uses internal constants defined in `src/const.js`.

*   **`AUTO` (0)**: Detects if the browser supports WebGL via `Features.webGL` [src/core/CreateRenderer.js:42-44]().
*   **`CANVAS` (1)**: Forces the 2D Canvas Renderer [src/core/CreateRenderer.js:51-54]().
*   **`WEBGL` (2)**: Forces the WebGL Renderer [src/core/CreateRenderer.js:47-50]().
*   **`HEADLESS` (3)**: No visual output. Returns early from renderer creation [src/core/CreateRenderer.js:97-101]().

Sources: [src/core/Config.js:136-138](), [src/core/CreateRenderer.js:34-59](), [src/core/DebugHeader.js:33-43]()

## Console Debug Header
Phaser automatically outputs a styled banner to the console via `DebugHeader` unless `hideBanner` is set to `true` [src/core/DebugHeader.js:28-31]().

*   **Version**: Displays `CONST.VERSION` [src/core/DebugHeader.js:109]().
*   **Renderer**: Identifies if the game is running in `WebGL`, `Canvas`, or `Headless` mode [src/core/DebugHeader.js:33-43]().
*   **Audio**: Identifies `Web Audio`, `HTML5 Audio`, or `No Audio` based on device support and config [src/core/DebugHeader.js:44-60]().
*   **Customization**: Uses `bannerBackgroundColor` and `bannerTextColor` from the config to style the output [src/core/DebugHeader.js:66-80]().

Sources: [src/core/DebugHeader.js:24-123]()

## TimeStep Configuration
The game loop heartbeat is configured via the `fps` property in `GameConfig`, which is used to initialize the `TimeStep` [src/core/TimeStep.js:35-41]().

```javascript
// Inside GameConfig
fps: {
    min: 5,      // Minimum FPS before timing loses sync
    target: 60,   // Target FPS for internal calculations
    limit: 0      // Restrict updates to this rate (0 = no limit)
}
```

In v4.NEXT, the `TimeStep` includes a `setFPSLimit(limit)` method to change the frame rate at runtime safely [changelog/v4/4.NEXT/CHANGGELOG-v4.NEXT.md:7]().

Sources: [src/core/TimeStep.js:89-138](), [src/core/typedefs/FPSConfig.js:1-12]()

## DOM Container Configuration
If `dom.createContainer` is enabled and a `parent` is defined, `CreateDOMContainer` creates an absolutely positioned `div` that overlays the game canvas [src/dom/CreateDOMContainer.js:25-32](). This is required for `DOMElement` Game Objects.

```javascript
// src/dom/CreateDOMContainer.js
var div = document.createElement('div');
div.style.cssText = [
    'display: block;',
    'width: ' + game.scale.width + 'px;',
    'height: ' + game.scale.height + 'px;',
    'position: absolute;',
    'pointer-events: ' + config.domPointerEvents + ';'
].join(' ');
game.domContainer = div;
```

Sources: [src/dom/CreateDOMContainer.js:25-52](), [src/core/typedefs/DOMContainerConfig.js:1-10]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .nvmrc
- CHANGELOG.md
- README.md
- package-lock.json
- package.json
- src/const.js
- src/core/Game.js
- src/device/Audio.js
- src/device/Browser.js
- src/device/CanvasFeatures.js
- src/device/Features.js
- src/device/Fullscreen.js
- src/device/Input.js
- src/device/OS.js
- src/device/Video.js
- src/device/index.js
- src/dom/AddToDOM.js
- src/dom/DOMContentLoaded.js
- src/dom/ParseXML.js
- src/dom/RemoveFromDOM.js
- src/dom/RequestAnimationFrame.js
- src/events/EventEmitter.js
- src/events/index.js
- src/sound/SoundManagerCreator.js

</details>



This document describes the fundamental architecture of the Phaser game engine, including the main components, their relationships, and the core flow of execution. It covers the central systems that form the backbone of Phaser's operation, from initialization to game loop execution.

For details on specific subsystems, see the child pages:
- [Game Loop](#2.1) — `TimeStep`, frame timing, and the `ScaleManager`.
- [Plugin System](#2.2) — Global and Scene-level plugin management.
- [Data & Event Systems](#2.3) — `DataManager`, `EventEmitter`, and Clock utilities.

## Overview

Phaser is an HTML5 game framework built for creating games that run in web browsers. The core architecture follows a component-based design where a central `Game` instance manages various specialized subsystems (managers) that handle different aspects of game functionality. In Phaser 4, this architecture has been enhanced with a brand-new node-based WebGL renderer [README.md:88-92]().

### Core Architecture Diagram

```mermaid
graph TD
    Game["Phaser.Game"] --> SceneManager["Phaser.Scenes.SceneManager"]
    Game --> Renderer["Renderer (WebGL/Canvas)"]
    Game --> InputManager["Phaser.Input.InputManager"]
    Game --> TextureManager["Phaser.Textures.TextureManager"]
    Game --> AnimationManager["Phaser.Animations.AnimationManager"]
    Game --> TimeStep["Phaser.Core.TimeStep"]
    Game --> DataManager["Phaser.Data.DataManager (Registry)"]
    Game --> PluginManager["Phaser.Plugins.PluginManager"]
    Game --> CacheManager["Phaser.Cache.CacheManager"]
    Game --> ScaleManager["Phaser.Scale.ScaleManager"]
    Game --> Device["Phaser.Device"]
    
    SceneManager --> Scene["Phaser.Scene"]
    
    Scene --> Systems["Phaser.Scenes.Systems"]
    Systems --> DisplayList["Phaser.GameObjects.DisplayList"]
    Systems --> UpdateList["Phaser.GameObjects.UpdateList"]
    
    DisplayList --> GameObject["Phaser.GameObjects.GameObject"]
    
    style Game stroke-width:2px
    style SceneManager stroke-width:2px
```

Sources: [src/core/Game.js:62-356](), [src/core/Game.js:17-29]().

## Game Class

The `Game` class [src/core/Game.js:57]() is the main controller for the entire Phaser game. It is responsible for handling the boot process, parsing configuration, creating the renderer, and setting up global systems [src/core/Game.js:38-41]().

### Core Properties and Systems

| System | Code Entity | Role |
|--------|-------------|------|
| `config` | `Phaser.Core.Config` | Parsed read-only game configuration [src/core/Game.js:73]() |
| `renderer` | `Renderer` | The WebGL or Canvas renderer instance [src/core/Game.js:82]() |
| `textures` | `Phaser.Textures.TextureManager` | Global texture management [src/core/Game.js:171]() |
| `anims` | `Phaser.Animations.AnimationManager` | Global animation management [src/core/Game.js:160]() |
| `input` | `Phaser.Input.InputManager` | Global input event handling [src/core/Game.js:201]() |
| `registry` | `Phaser.Data.DataManager` | Global data store shared across Scenes [src/core/Game.js:193]() |
| `loop` | `Phaser.Core.TimeStep` | Main game loop and timing controller [src/core/Game.js:255]() |
| `scale` | `Phaser.Scale.ScaleManager` | Canvas scaling and alignment [src/core/Game.js:211]() |
| `plugins` | `Phaser.Plugins.PluginManager` | Global and Scene plugin management [src/core/Game.js:245]() |
| `device` | `Phaser.Device` | Browser and hardware capability detection [src/core/Game.js:17]() |

Sources: [src/core/Game.js:66-355]().

### Game Initialization Flow

Phaser initializes by parsing the configuration, determining the renderer type via constants like `AUTO`, `CANVAS`, or `WEBGL` [src/const.js:43-71](), and waiting for the DOM to be ready via `DOMContentLoaded` [src/dom/DOMContentLoaded.js:28]() before booting systems.

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant G as "Phaser.Game"
    participant C as "Phaser.Core.Config"
    participant R as "Phaser.Core.CreateRenderer"
    participant L as "Phaser.Core.TimeStep"
    
    U->>G: "new Game(config)"
    G->>C: "new Config(config)"
    G->>G: "DOMContentLoaded(boot)"
    G->>R: "CreateRenderer(game)"
    G->>G: "Instance Managers (Textures, Anims, etc)"
    G->>L: "loop.start(step)"
    L-->>G: "step(time, delta)"
```

Sources: [src/core/Game.js:61-150](), [src/core/Game.js:359-453](), [src/dom/DOMContentLoaded.js:28-60]().

## Game Loop

The Game Loop is managed by the `TimeStep` class [src/core/Game.js:28](). It abstracts `requestAnimationFrame` and `setTimeout` through the `RequestAnimationFrame` utility [src/dom/RequestAnimationFrame.js:27]() to provide a unified interface for the core update loop [src/dom/RequestAnimationFrame.js:12-14]().

For details on delta calculation and the render cycle, see [Game Loop (#2.1)].

## Plugin & Event Systems

Phaser uses a flexible plugin architecture managed by the `PluginManager` [src/core/Game.js:23](). This allows for global systems and Scene-specific logic to be injected dynamically. Communication between these systems is handled by an `EventEmitter` [src/events/EventEmitter.js:29]() which wraps the `eventemitter3` library [src/events/EventEmitter.js:13]().

For details on how plugins are registered and injected, see [Plugin System (#2.2)].
For details on the key-value data store and time-based events, see [Data & Event Systems (#2.3)].

## Device Detection

Phaser performs extensive device and browser feature detection via the `Device` module [src/core/Game.js:17](). This module consists of several sub-objects:
- `Phaser.Device.OS`: Detects the operating system (e.g., Android, iOS, Windows) and environment (e.g., Electron, Cordova) [src/device/OS.js:37-60]().
- `Phaser.Device.Browser`: Identifies the browser type (Chrome, Firefox, Safari) and version [src/device/Browser.js:34-52]().
- `Phaser.Device.Audio`: Checks for playback capabilities for various formats (mp3, ogg, webm) and Web Audio API support [src/device/Audio.js:30-44]().
- `Phaser.Device.Video`: Checks for video format support (h264, vp9, hls) [src/device/Video.js:31-43]().

This information is used to:
- Choose the best renderer (WebGL vs Canvas) [src/core/Game.js:14]().
- Configure audio support (Web Audio vs HTML5 Audio) [src/core/Game.js:31-34]().
- Determine OS-specific behavior, such as Cordova event handling [src/dom/DOMContentLoaded.js:50-53]().

Sources: [src/core/Game.js:17](), [src/device/OS.js:37-60](), [src/device/Browser.js:34-52](), [src/device/Audio.js:30-44](), [src/device/Video.js:31-43](), [src/dom/DOMContentLoaded.js:7-18]().

---

# Page: Game Loop

# Game Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/v4/4.NEXT/CHANGGELOG-v4.NEXT.md
- src/actions/SetRotation.js
- src/core/TimeStep.js
- src/core/typedefs/AudioConfig.js
- src/core/typedefs/BannerConfig.js
- src/core/typedefs/BootCallback.js
- src/core/typedefs/CallbacksConfig.js
- src/core/typedefs/DOMContainerConfig.js
- src/core/typedefs/FPSConfig.js
- src/core/typedefs/GamepadInputConfig.js
- src/core/typedefs/ImagesConfig.js
- src/dom/CreateDOMContainer.js
- src/scale/ScaleManager.js
- src/scale/events/ENTER_FULLSCREEN_EVENT.js
- src/scale/events/FULLSCREEN_FAILED_EVENT.js
- src/scale/events/FULLSCREEN_UNSUPPORTED_EVENT.js
- src/scale/events/LEAVE_FULLSCREEN_EVENT.js
- src/scale/events/ORIENTATION_CHANGE_EVENT.js
- src/scale/events/RESIZE_EVENT.js
- src/scale/events/index.js
- src/scale/index.js

</details>



The Game Loop is the heartbeat of the Phaser game engine, coordinating the update and rendering cycles. In Phaser 4, this is primarily managed by the `TimeStep` class and the `Game.step` method, ensuring that game logic and visual representation remain synchronized with the browser's refresh rate.

## Overview

Phaser's game loop manages the timing between frames, updates game objects, processes physics calculations, and handles rendering. It uses the `RequestAnimationFrame` wrapper to synchronize with the browser's refresh rate, providing consistent gameplay across devices.

The game loop handles:
- **Frame Timing**: Calculating `delta` (time elapsed since last frame) [src/core/TimeStep.js:237-245]().
- **Game State Updates**: Triggering logic in Scenes and global managers [src/core/TimeStep.js:611-650]().
- **Rendering**: Passing the current state to the `WebGLRenderer` or `CanvasRenderer`.
- **Scale Management**: Ensuring the canvas matches its parent container and handles resize events [src/scale/ScaleManager.js:24-40]().

Sources: [src/core/TimeStep.js:14-21](), [src/core/TimeStep.js:237-245](), [src/scale/ScaleManager.js:24-40]()

## Game Loop Architecture

The relationship between the browser's heartbeat and Phaser's internal systems is managed through the `TimeStep` class, which acts as the core runner [src/core/TimeStep.js:16-21]().

### Natural Language to Code Entity Mapping: Core Loop
| Concept | Code Entity | File Reference |
|---------|-------------|----------------|
| Heartbeat Runner | `Phaser.Core.TimeStep` | [src/core/TimeStep.js:37]() |
| RAF Wrapper | `Phaser.DOM.RequestAnimationFrame` | [src/core/TimeStep.js:61]() |
| Game Entry Point | `Phaser.Game.step` | [src/core/TimeStep.js:626]() |
| Delta History | `FPSConfig.deltaHistory` | [src/core/typedefs/FPSConfig.js:9]() |

```mermaid
flowchart TD
    subgraph Browser ["Browser Environment"]
        RAF_INT["window.requestAnimationFrame"]
    end

    subgraph Core ["Core Game Loop Space"]
        TS["Phaser.Core.TimeStep"]
        G["Phaser.Game"]
    end

    RAF_INT --> |"onStep callback"| TS
    TS --> |"step(time, delta)"| G
    
    subgraph StepCycle ["Game.step Lifecycle"]
        G --> PreStep["Emit Phaser.Core.Events.PRE_STEP"]
        PreStep --> Step["Emit Phaser.Core.Events.STEP"]
        Step --> SceneUpdate["SceneManager.update"]
        SceneUpdate --> PostStep["Emit Phaser.Core.Events.POST_STEP"]
        PostStep --> PreRender["Renderer.preRender"]
        PreRender --> SceneRender["SceneManager.render"]
        SceneRender --> PostRender["Renderer.postRender"]
    end
```

Sources: [src/core/TimeStep.js:16-21](), [src/core/TimeStep.js:61](), [src/core/TimeStep.js:611-650](), [src/core/typedefs/FPSConfig.js:9-11]()

## Frame Timing and TimeStep

The `TimeStep` class handles the timing logic. It calculates the `delta` time, which represents the number of milliseconds elapsed since the last frame.

### Key Timing Properties
- **`targetFps`**: The optimum rendering rate (default 60) [src/core/TimeStep.js:108-113]().
- **`fpsLimit`**: An optional cap on how often the game step runs. Can be updated at runtime via `setFPSLimit` [src/core/TimeStep.js:133-143](), [changelog/v4/4.NEXT/CHANGGELOG-v4.NEXT.md:7]().
- **`actualFps`**: An exponential moving average of the current frames per second [src/core/TimeStep.js:189-197]().
- **`delta`**: The time elapsed since the last frame, used for frame-independent movement [src/core/TimeStep.js:237-245]().

### Delta Calculation
Phaser calculates the delta based on the time between `requestAnimationFrame` calls. It includes "delta smoothing" to avoid spikes caused by minor browser hiccups [src/core/typedefs/FPSConfig.js:11](). The calculation is also influenced by `deltaHistory`, which averages consecutive intervals to provide a stable time increment [src/core/typedefs/FPSConfig.js:9]().

Sources: [src/core/TimeStep.js:108-143](), [src/core/TimeStep.js:189-197](), [src/core/typedefs/FPSConfig.js:9-11](), [changelog/v4/4.NEXT/CHANGGELOG-v4.NEXT.md:7]()

## The Step Lifecycle

The `Game.step` function is the main entry point for each frame. It executes a series of phases to ensure data flows correctly from input to logic to display.

| Phase | Description | Code Entity |
|-------|-------------|-------------|
| **Pre-Step** | Global systems like Input and Sound update here. | `Phaser.Core.Events.PRE_STEP` |
| **Step** | General game-level logic updates. | `Phaser.Core.Events.STEP` |
| **Scene Update** | The `SceneManager` iterates through all active scenes to call their `update` methods. | `SceneManager.update` |
| **Post-Step** | Logic that must run after all scenes have updated. | `Phaser.Core.Events.POST_STEP` |
| **Render** | The renderer clears the screen and the `SceneManager` draws the active scenes. | `SceneManager.render` |

Sources: [src/core/TimeStep.js:611-650]()

## ScaleManager and the Loop

The `ScaleManager` is responsible for resizing the game canvas to fit its parent container [src/scale/ScaleManager.js:24-31](). It handles the mapping between the internal game size and the actual display size on the screen.

### Natural Language to Code Entity Mapping: Scaling
| Concept | Code Entity | File Reference |
|---------|-------------|----------------|
| Scaling Logic | `Phaser.Scale.ScaleManager` | [src/scale/ScaleManager.js:126]() |
| Resize Event | `Phaser.Scale.Events.RESIZE` | [src/scale/events/RESIZE_EVENT.js:15]() |
| Orientation | `Phaser.Scale.Events.ORIENTATION_CHANGE` | [src/scale/events/ORIENTATION_CHANGE_EVENT.js:13]() |
| Fit Mode | `Phaser.Scale.ScaleModes.FIT` | [src/scale/ScaleManager.js:69]() |

```mermaid
flowchart LR
    Window["window Event: resize"] --> Scale["Phaser.Scale.ScaleManager"]
    Scale --> UpdateSize["Update gameSize & displaySize"]
    UpdateSize --> Emit["Emit Phaser.Scale.Events.RESIZE"]
    Emit --> Renderer["Renderer.resize"]
    Renderer --> Loop["Next Game Loop Frame uses new dimensions"]
```

The `ScaleManager` supports multiple modes. In `RESIZE` mode, the canvas dimensions are directly adjusted to fill the parent, providing a 1:1 pixel mapping [src/scale/ScaleManager.js:77-83](). In `FIT` mode, the canvas maintains its aspect ratio while being scaled via CSS [src/scale/ScaleManager.js:62-73]().

Sources: [src/scale/ScaleManager.js:24-83](), [src/scale/events/RESIZE_EVENT.js:15-24](), [src/scale/events/ORIENTATION_CHANGE_EVENT.js:13-18]()

## Visibility and Pausing

The game loop's execution is tied to page visibility to conserve resources.
- **Auto-Pause**: If the browser tab loses focus, the `TimeStep` heartbeat typically pauses, resuming only when focus returns [src/core/TimeStep.js:23-28]().
- **Manual Control**: The loop can be controlled via `started` and `running` flags. `running` is toggled when the loop is sent to sleep, while `started` remains true unless the game is fully stopped [src/core/TimeStep.js:72-86]().
- **DOM Container**: If `domCreateContainer` is enabled, Phaser creates a div overlaying the canvas for DOM-based Game Objects, which is also updated in sync with the loop [src/dom/CreateDOMContainer.js:25-52](), [src/core/typedefs/DOMContainerConfig.js:2-8]().

Sources: [src/core/TimeStep.js:23-86](), [src/dom/CreateDOMContainer.js:25-52](), [src/core/typedefs/DOMContainerConfig.js:2-8]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/loader/filetypes/ScenePluginFile.js
- src/physics/matter-js/typedefs/MatterBodyTileOptions.js
- src/physics/matter-js/typedefs/MatterTileOptions.js
- src/physics/matter-js/typedefs/index.js
- src/plugins/BasePlugin.js
- src/plugins/DefaultPlugins.js
- src/plugins/PluginCache.js
- src/plugins/PluginManager.js
- src/plugins/ScenePlugin.js
- src/plugins/index.js
- src/plugins/typedefs/CorePluginContainer.js
- src/plugins/typedefs/CustomPluginContainer.js
- src/plugins/typedefs/GlobalPlugin.js
- src/plugins/typedefs/index.js
- src/scene/InjectionMap.js

</details>



The Phaser Plugin System is a global architecture responsible for extending the engine's functionality. It manages the lifecycle of both global managers (shared across the entire game) and scene-specific tools (instantiated per scene). The system is built around the `PluginManager`, which coordinates with the `PluginCache` to register, instantiate, and inject plugins into the `Scene` environment.

## Core Components

### PluginManager
The `PluginManager` is a global system belonging to the `Phaser.Game` instance [src/plugins/PluginManager.js:21-22](). It handles the installation of plugins from the Game Configuration or dynamically during runtime. It distinguishes between **Global Plugins** (singleton-like instances) and **Scene Plugins** (unique instances per Scene) [src/plugins/PluginManager.js:27-41](). It extends `EventEmitter` to facilitate communication via events [src/plugins/PluginManager.js:61]().

### PluginCache
A static repository that stores plugin constructors and metadata before they are instantiated [src/plugins/PluginCache.js:15-16](). Core internal plugins (like the Input System or Tweens) register themselves here during the engine boot process using `PluginCache.register` [src/plugins/PluginCache.js:22-39]().

### Base Classes
*   **BasePlugin**: The foundation for all global plugins. It provides lifecycle hooks like `init` (setup), `start` (activation), `stop` (deactivation), and `destroy` (cleanup) [src/plugins/BasePlugin.js:19-26]().
*   **ScenePlugin**: Extends `BasePlugin` specifically for per-scene instances. It receives a reference to the `Scene` and its `Systems` upon instantiation and listens for the Scene's `BOOT` event to trigger its own `boot` method [src/plugins/ScenePlugin.js:34-84]().

### DefaultPlugins
A configuration object that defines the standard set of plugins Phaser loads by default [src/plugins/DefaultPlugins.js:29](). It is divided into three categories:
1.  **Global**: Managers like `anims`, `cache`, and `textures` that exist once per game [src/plugins/DefaultPlugins.js:39-51]().
2.  **CoreScene**: Essential systems like `CameraManager`, `GameObjectFactory`, and `DisplayList` installed into every Scene [src/plugins/DefaultPlugins.js:63-74]().
3.  **DefaultScene**: Optional but common systems like `TweenManager`, `InputPlugin`, and `Loader` [src/plugins/DefaultPlugins.js:91-100]().

**Sources:**
* [src/plugins/PluginManager.js:21-86]()
* [src/plugins/PluginCache.js:9-40]()
* [src/plugins/BasePlugin.js:26-128]()
* [src/plugins/ScenePlugin.js:34-143]()
* [src/plugins/DefaultPlugins.js:29-102]()

---

## Plugin Lifecycle and Data Flow

The `PluginManager` manages the transition from "Code Definitions" (constructors in the cache) to "Live Entities" (injected properties in a Scene).

### System Architecture Diagram
This diagram maps the relationship between the management classes and the Scene lifecycle.

```mermaid
graph TD
    subgraph "Global_Space_(Phaser.Game)"
        [PluginManager]
        [PluginCache]
        [Global_Plugins_Instances]
    end

    subgraph "Scene_Space_(Phaser.Scene)"
        [Systems_sys]
        [Scene_Plugins_Instances]
        [InjectionMap]
    end

    [PluginManager] -->|Registers| [PluginCache]
    [PluginManager] -->|Instantiates| [Global_Plugins_Instances]
    [PluginManager] -->|Installs_into| [Systems_sys]
    [PluginCache] -->|Provides_Class| [PluginManager]
    [Systems_sys] -->|Uses| [InjectionMap]
    [InjectionMap] -->|Maps_Sys_Property_to| SceneProperty["Scene_Property_(this.add,_etc)"]
```
**Sources:**
* [src/plugins/PluginManager.js:21-41]()
* [src/scene/InjectionMap.js:17-47]()

---

### Plugin Registration and Installation

Plugins are registered in the `PluginCache` using `register` (for core) or `registerCustom` [src/plugins/PluginCache.js:34-56](). When a Scene boots, the `PluginManager` executes the following flow:

1.  **Global Injection**: It maps references of global managers (e.g., `TextureManager`) into the Scene's `Systems` [src/plugins/PluginManager.js:223-240]().
2.  **Core Scene Plugins**: It instantiates essential plugins defined in `DefaultPlugins.CoreScene` [src/plugins/PluginManager.js:242-255]().
3.  **Default Scene Plugins**: It instantiates optional plugins unless specifically disabled in the Scene config [src/plugins/PluginManager.js:257-270]().
4.  **Custom Scene Plugins**: Any plugins defined in the Scene's specific configuration are created [src/plugins/PluginManager.js:272-286]().

### Injection Map
The `InjectionMap` determines how properties are named when they are attached to the Scene object [src/scene/InjectionMap.js:17](). For example, the `GameObjectFactory` is stored in `Systems.add` but is injected into the Scene as `this.add` [src/scene/InjectionMap.js:32]().

| System Key | Injected Property | Description |
| :--- | :--- | :--- |
| `anims` | `this.anims` | Global Animation Manager [src/scene/InjectionMap.js:22]() |
| `cameras` | `this.cameras` | Scene Camera Manager [src/scene/InjectionMap.js:31]() |
| `add` | `this.add` | Game Object Factory [src/scene/InjectionMap.js:32]() |
| `make` | `this.make` | Game Object Creator [src/scene/InjectionMap.js:33]() |
| `scenePlugin` | `this.scene` | Scene Plugin (Manager interface) [src/scene/InjectionMap.js:34]() |
| `displayList` | `this.children` | Scene Display List [src/scene/InjectionMap.js:35]() |
| `load` | `this.load` | Loader Plugin [src/scene/InjectionMap.js:40]() |
| `arcadePhysics`| `this.physics` | Arcade Physics Plugin [src/scene/InjectionMap.js:44]() |
| `matterPhysics`| `this.matter` | Matter.js Physics Plugin [src/scene/InjectionMap.js:45]() |

**Sources:**
* [src/plugins/PluginManager.js:213-290]()
* [src/scene/InjectionMap.js:17-47]()

---

## Technical Implementation of Injection

The actual injection happens during the Scene's boot phase. The `Systems` class coordinates with the `PluginManager` to populate the Scene instance.

### Code Entity Interaction Diagram
This diagram shows how specific functions and properties interact during Scene initialization.

```mermaid
sequenceDiagram
    participant S as "Scene (this)"
    participant SYS as "Systems (this.sys)"
    participant PM as "PluginManager (game.plugins)"
    participant IM as "InjectionMap"

    Note over S, PM: Scene Initialization
    SYS->>PM: installScenePlugins(sys)
    PM->>PM: createScenePlugin(key, plugin, sys)
    Note over PM: Instantiates Plugin Class
    PM->>SYS: sys[key] = pluginInstance
    SYS->>IM: Get mapping for sys[key]
    IM-->>SYS: Return "mappingKey" (e.g., 'add')
    SYS->>S: S["mappingKey"] = pluginInstance
```

### Key Functions and Classes
*   **PluginManager.installScenePlugin**: Adds a new plugin constructor to the list of plugins that will be instantiated for every scene [src/plugins/PluginManager.js:464]().
*   **ScenePluginFile**: A specialized `File` type that allows loading plugins dynamically via the Loader [src/loader/filetypes/ScenePluginFile.js:35](). Once loaded, it automatically calls `pluginManager.installScenePlugin` to register the script as a live plugin [src/loader/filetypes/ScenePluginFile.js:95-122]().
*   **PluginCache.registerCustom**: Stores a custom plugin in the global cache, allowing it to be retrieved by key for instantiation [src/plugins/PluginCache.js:53-56]().
*   **PluginManager.boot**: Runs once the game has booted and installs all plugins configured in `GameConfig` [src/plugins/PluginManager.js:134-210]().

**Sources:**
* [src/plugins/PluginManager.js:134-210, 464-485]()
* [src/loader/filetypes/ScenePluginFile.js:35-127]()
* [src/plugins/PluginCache.js:53-56]()
* [src/scene/InjectionMap.js:7-15]()

---

# Page: Data & Event Systems

# Data & Event Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cameras/2d/CameraManager.js
- src/curves/CubicBezierCurve.js
- src/curves/Curve.js
- src/curves/EllipseCurve.js
- src/curves/LineCurve.js
- src/curves/QuadraticBezierCurve.js
- src/curves/SplineCurve.js
- src/curves/path/MoveTo.js
- src/curves/path/Path.js
- src/data/DataManager.js
- src/data/DataManagerPlugin.js
- src/dom/AddToDOM.js
- src/dom/DOMContentLoaded.js
- src/dom/ParseXML.js
- src/dom/RemoveFromDOM.js
- src/dom/RequestAnimationFrame.js
- src/events/EventEmitter.js
- src/events/index.js
- src/gameobjects/DisplayList.js
- src/gameobjects/GameObjectCreator.js
- src/gameobjects/GameObjectFactory.js
- src/gameobjects/UpdateList.js
- src/renderer/webgl/ProgramManager.js
- src/renderer/webgl/parameters/WebGLBlendParametersFactory.js
- src/renderer/webgl/parameters/WebGLGlobalParametersFactory.js
- src/renderer/webgl/parameters/WebGLStencilParametersFactory.js
- src/renderer/webgl/renderNodes/filters/BaseFilter.js
- src/time/Clock.js
- src/time/Timeline.js
- src/time/TimerEvent.js
- src/time/typedefs/TimelineEvent.js
- src/time/typedefs/TimelineEventConfig.js
- src/time/typedefs/TimerEventConfig.js
- src/time/typedefs/index.js

</details>



Phaser provides a robust set of utilities for managing state, handling communication between decoupled systems, and scheduling time-based logic. These are primarily handled by the `DataManager`, the `EventEmitter` system, and the `Clock` and `Timeline` systems.

## Event System

Phaser uses an internal event system based on `eventemitter3`. The `EventEmitter` class is the foundation for all event-driven communication in the engine, including Scene lifecycles, Input events, and Data changes [src/time/Timeline.js:8-8]().

### EventEmitter Implementation
The `EventEmitter` allows objects to emit named events which can be listened to by one or more callback functions. It supports standard operations like `on`, `once`, `off`, and `emit`. Many core systems, such as the `Timeline`, extend this class to provide built-in event capabilities [src/time/Timeline.js:98-106]().

**Key Code Entities:**
- `Phaser.Events.EventEmitter`: The base class for event handling [src/events/EventEmitter.js:1-1]().
- `Scene.sys.events`: The event bus for a specific Scene, used by factories to coordinate lifecycle events like `BOOT` and `START` [src/gameobjects/GameObjectFactory.js:54-61]().
- `Game.events`: The global event bus for the entire Game instance.

**Sources:** [src/time/Timeline.js:8-12](), [src/time/Timeline.js:98-106](), [src/gameobjects/GameObjectFactory.js:54-61]()

## Data Management

The `DataManager` provides a key-value store that can be attached to any object (typically Game Objects or Scenes). It extends basic object storage by adding an event-driven layer that notifies listeners when data is added, updated, or removed [src/data/DataManager.js:20-29]().

### DataManager and DataManagerPlugin
While `DataManager` is the core logic class [src/data/DataManager.js:39-44](), the `DataManagerPlugin` is the version injected into Scenes, usually accessible via `this.data`.

| Method | Description |
| --- | --- |
| `set(key, value)` | Sets a value and emits `setdata` or `changedata` events [src/data/DataManager.js:222-240](). |
| `get(key)` | Retrieves a value or an array of values if an array of keys is passed [src/data/DataManager.js:145-171](). |
| `values` | A proxy object allowing direct access (e.g., `data.values.score += 10`) which still triggers events [src/data/DataManager.js:98-103](). |
| `query(regex)` | Returns all entries where the key matches the regular expression [src/data/DataManager.js:199-219](). |

### Data Flow Diagram

The following diagram illustrates how data updates propagate through the system to trigger events.

**DataManager Event Propagation**
```mermaid
graph TD
    User["User Code"] -- "set('hp', 10)" --> DM["Phaser.Data.DataManager.set"]
    DM -- "Check if key exists" --> List["this.list"]
    DM -- "If New Key" --> SetEvent["Emit 'setdata'"]
    DM -- "If Existing" --> ChangeEvent["Emit 'changedata'"]
    DM -- "Specific Key" --> KeyChangeEvent["Emit 'changedata-hp'"]
    SetEvent --> Listener["Registered Listeners"]
    ChangeEvent --> Listener
    KeyChangeEvent --> Listener
```
**Sources:** [src/data/DataManager.js:222-260](), [src/data/DataManager.js:8-10](), [src/data/DataManager.js:39-103]()

## Time Systems

Phaser manages time through three primary layers: the global `Game Loop`, Scene-level `Clocks`, and individual `TimerEvents` or `Timelines`.

### The Clock
Each Scene has a `Clock` plugin (accessible via `this.time`) that manages all `TimerEvents` for that Scene [src/time/Clock.js:15-25](). It is synchronized with the `TimeStep` of the main game loop during the `boot` phase [src/time/Clock.js:154-158]().

**Key Functions:**
- `delayedCall(delay, callback, args, scope)`: A shortcut for creating a one-time Timer Event [src/time/Clock.js:21-25]().
- `addEvent(config)`: Adds a complex `TimerEvent` to the clock. It handles `_pendingInsertion` to ensure thread-safety if added during a loop [src/time/Clock.js:200-213]().
- `preUpdate(time, delta)`: Internal method that moves pending events into the active list and removes those marked for deletion [src/time/Clock.js:364-390]().

### TimerEvent
A `TimerEvent` represents a single or repeating delayed function call [src/time/TimerEvent.js:11-15](). It tracks its own `elapsed` time, `repeatCount`, and `timeScale` [src/time/TimerEvent.js:52-59](), [src/time/TimerEvent.js:100-107]().

### Timeline
Introduced for complex sequencing, a `Timeline` allows developers to schedule multiple events relative to the Timeline's own start time [src/time/Timeline.js:15-22](). It acts as a sequencer for callbacks, events, and even Tweens [src/time/Timeline.js:52-75](). Unlike basic timers, Timelines can be paused, resumed, or looped independently [src/time/Timeline.js:154-180]().

**Timeline Configuration:**
Timelines are defined using `TimelineEventConfig` objects which specify the time `at` which an action should occur [src/time/Timeline.js:39-47]().

| Property | Entity | Description |
| --- | --- | --- |
| `at` | `TimelineEvent.at` | The time in ms when this event should fire [src/time/Timeline.js:54-55](). |
| `run` | `TimelineEvent.run` | The callback function to execute [src/time/Timeline.js:55-55](). |
| `tween` | `TimelineEvent.tween` | A tween configuration to start at the specified time [src/time/Timeline.js:60-64](). |
| `event` | `TimelineEvent.event` | A string event to emit from the Timeline [src/time/Timeline.js:69-69](). |

### Time System Entity Mapping

This diagram maps the natural language concept of "scheduling" to the specific code entities used in the Phaser Time system.

**Time Scheduling Entity Map**
```mermaid
graph LR
    subgraph "Natural Language"
        A["'Wait 2 seconds'"]
        B["'Every 500ms'"]
        C["'Sequence of events'"]
    end

    subgraph "Code Entity Space"
        A --> T1["Phaser.Time.TimerEvent (repeat: 0)"]
        B --> T2["Phaser.Time.TimerEvent (repeat: -1)"]
        C --> TL["Phaser.Time.Timeline"]
    end

    subgraph "Management"
        T1 --> CLK["Phaser.Time.Clock"]
        T2 --> CLK
        TL --> SYS["Phaser.Scenes.Systems.update"]
    end
    
    CLK -->|update| T1
    CLK -->|update| T2
```
**Sources:** [src/time/Clock.js:37-50](), [src/time/TimerEvent.js:23-28](), [src/time/Timeline.js:98-105]()

### Time-Based Lifecycle
The Clock and UpdateList hook into the Scene lifecycle to ensure logic updates correctly. The `UpdateList` specifically manages Game Objects with `preUpdate` methods [src/gameobjects/UpdateList.js:14-19]().

1. **BOOT**: `Clock` initializes and syncs with `game.loop.time` [src/time/Clock.js:152-158]().
2. **START**: `Clock` starts listening to `PRE_UPDATE` and `UPDATE` events [src/time/Clock.js:169-178](). `UpdateList` also begins its update cycle [src/gameobjects/UpdateList.js:125-132]().
3. **PRE_UPDATE**: `Clock` processes `_pendingInsertion` and `_pendingRemoval` lists [src/time/Clock.js:364-390](). `UpdateList` processes its `ProcessQueue` [src/gameobjects/UpdateList.js:129-129]().
4. **UPDATE**: `Clock` iterates through `_active` TimerEvents, incrementing `elapsed` counters [src/time/Clock.js:410-440](). `UpdateList` calls `preUpdate` on all active Game Objects [src/gameobjects/UpdateList.js:145-159]().

**Sources:**
- `src/data/DataManager.js` [src/data/DataManager.js:1-200]()
- `src/gameobjects/GameObjectFactory.js` [src/gameobjects/GameObjectFactory.js:1-100]()
- `src/gameobjects/UpdateList.js` [src/gameobjects/UpdateList.js:1-160]()
- `src/time/Clock.js` [src/time/Clock.js:1-450]()
- `src/time/TimerEvent.js` [src/time/TimerEvent.js:1-210]()
- `src/time/Timeline.js` [src/time/Timeline.js:1-250]()

---

# Page: Scene System

# Scene System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/loader/filetypes/typedefs/PackFileSection.js
- src/physics/arcade/const.js
- src/scene/Scene.js
- src/scene/SceneManager.js
- src/scene/ScenePlugin.js
- src/scene/Settings.js
- src/scene/Systems.js
- src/scene/const.js
- src/scene/typedefs/SceneTransitionConfig.js
- src/scene/typedefs/SceneTransitionStartCallback.js
- src/scene/typedefs/SettingsConfig.js
- src/scene/typedefs/SettingsObject.js

</details>



The Scene System is a core component of the Phaser game engine that manages game states and content organization. It provides a structured way to organize your game into logical sections (scenes) that can be loaded, started, stopped, and transitioned between. The Scene System serves as the foundation for creating modular game structures where each scene represents a distinct state such as a menu, level, loading screen, or game over screen.

## Architecture Overview

The Scene System consists of several key components that work together to manage game state. The `SceneManager` lives at the Game level, while each `Scene` instance possesses its own `Systems` and `ScenePlugin` to manage local state and communication.

```mermaid
graph TD
    subgraph "Game Space (src/core/Game.js)"
        Game["Phaser.Game"] -- "scene: SceneManager" --> SceneManager["Phaser.Scenes.SceneManager"]
    end

    subgraph "Scene Space (src/scene/Scene.js)"
        SceneManager -- "scenes[]" --> Scenes["Phaser.Scene[]"]
        Scenes --> Scene1["Scene Instance"]
        
        Scene1 -- "sys" --> Systems["Phaser.Scenes.Systems"]
        Scene1 -- "scene" --> ScenePlugin["Phaser.Scenes.ScenePlugin"]
        
        Systems -- "displayList" --> DisplayList["Phaser.GameObjects.DisplayList"]
        Systems -- "updateList" --> UpdateList["Phaser.GameObjects.UpdateList"]
        Systems -- "cameras" --> Cameras["Phaser.Cameras.Scene2D.CameraManager"]
    end
    
    ScenePlugin -- "queueOp()" --> SceneManager
```

**Diagram: Scene System Architecture**

Sources:
- [src/scene/SceneManager.js:39-70]()
- [src/scene/Scene.js:28-41]()
- [src/scene/Systems.js:38-200]()
- [src/scene/ScenePlugin.js:32-81]()

The central components include:

- **Scene**: The base class that contains game objects and logic for a specific game state [src/scene/Scene.js:28-33]().
- **SceneManager**: A Game-level system responsible for creating, processing, and updating all Scenes [src/scene/SceneManager.js:18-31]().
- **ScenePlugin**: The main interface (`this.scene`) used by developers to control Scenes via the manager [src/scene/ScenePlugin.js:14-25]().
- **Systems**: The "backbone" of every Scene (`this.sys`), managing the internal display list, update list, and lifecycle [src/scene/Systems.js:17-30]().

## Scene Lifecycle

Scenes in Phaser go through several distinct phases, tracked by status constants. For a deep dive into the initialization, update, and shutdown sequences, see **[Scene Lifecycle](#3.1)**.

| Constant | Value | Description |
|----------|-------|-------------|
| `PENDING` | 0 | Added to manager but not yet started [src/scene/const.js:23]() |
| `INIT` | 1 | The `init()` method is being called [src/scene/const.js:33]() |
| `START` | 2 | Scene is starting up [src/scene/const.js:43]() |
| `LOADING` | 3 | Assets are loading via the Loader Plugin [src/scene/const.js:53]() |
| `CREATING` | 4 | The `create()` method is executing [src/scene/const.js:63]() |
| `RUNNING` | 5 | Scene is fully active (updating and rendering) [src/scene/const.js:73]() |

```mermaid
stateDiagram-v2
    [*] --> PENDING: "Scene added"
    PENDING --> INIT: "init()"
    INIT --> LOADING: "preload()"
    LOADING --> CREATING: "create()"
    CREATING --> RUNNING: "update()"
    
    RUNNING --> PAUSED: "pause()"
    RUNNING --> SLEEPING: "sleep()"
    RUNNING --> SHUTDOWN: "stop()"
    
    PAUSED --> RUNNING: "resume()"
    SLEEPING --> RUNNING: "wake()"
    
    SHUTDOWN --> DESTROYED: "destroy()"
    DESTROYED --> [*]
```

**Diagram: Scene Lifecycle States**

Sources:
- [src/scene/const.js:13-114]()
- [src/scene/SceneManager.js:41-132]()
- [src/scene/Systems.js:81-88]()

## Scene Manager

The `SceneManager` maintains the master list of scenes and an operation queue (`_queue`) to ensure scene changes (like starting or stopping) happen at the start of the game step rather than mid-loop [src/scene/SceneManager.js:93-100](). It also manages a `systemScene`, a default empty Scene used by plugins and managers that need access to a live Scene without being tied to a specific game state [src/scene/SceneManager.js:146-155]().

Key SceneManager responsibilities:
- Processing the `_pending` queue of scenes added during game boot [src/scene/SceneManager.js:187-231]().
- Managing the render order and update order of all active scenes [src/scene/SceneManager.js:64-70]().
- Handling "boot-time" data merging for scenes via the `_data` property [src/scene/SceneManager.js:103-110]().

Sources:
- [src/scene/SceneManager.js:39-177]()
- [src/scene/SceneManager.js:187-231]()

## Scene Plugin and Transitions

The `ScenePlugin` is the developer-facing API. Methods like `this.scene.start()` or `this.scene.launch()` do not execute immediately; they call `manager.queueOp()` to schedule the change for the next frame to prevent race conditions during the game loop [src/scene/ScenePlugin.js:19-23]().

Phaser supports complex transitions between scenes, allowing properties to be tweened while one scene exits and another enters. This is managed via the `SceneTransitionConfig` [src/scene/typedefs/SceneTransitionConfig.js:1-17](). For details on configuration and transition events, see **[Scene Transitions](#3.2)**.

```mermaid
sequenceDiagram
    participant S as "Scene A (src/scene/Scene.js)"
    participant SP as "ScenePlugin (src/scene/ScenePlugin.js)"
    participant SM as "SceneManager (src/scene/SceneManager.js)"
    participant T as "Scene B"
    
    S->>SP: transition(SceneTransitionConfig)
    SP->>SM: queueOp('start', target)
    SM->>T: boot/init
    loop Transition Duration
        SP->>SP: update transitionProgress (0 to 1)
        Note over SP: Invokes onUpdate callback
    end
    SP->>S: shutdown/sleep (based on config)
```

**Diagram: Scene Transition Logic**

Sources:
- [src/scene/ScenePlugin.js:212-219]()
- [src/scene/ScenePlugin.js:389-404]()
- [src/scene/typedefs/SceneTransitionConfig.js:1-17]()

## Scene Systems and Settings

Every Scene is configured via a `SettingsObject`, which is generated from a `SettingsConfig` [src/scene/Settings.js:28-86](). This object tracks the scene's unique `key`, its `active`/`visible` states, and its specific `physics` or `loader` configurations [src/scene/typedefs/SettingsObject.js:2-21]().

The `Systems` instance uses an `InjectionMap` to determine which properties (like `add`, `cameras`, `make`, `events`) are injected directly into the Scene instance for easy access [src/scene/Settings.js:65-67]().

Sources:
- [src/scene/Systems.js:81-88]()
- [src/scene/Settings.js:16-88]()
- [src/scene/typedefs/SettingsConfig.js:2-15]()
- [src/scene/typedefs/SettingsObject.js:2-21]()

## Camera System

Each Scene manages its own viewport and rendering via a `CameraManager`, accessible via `this.cameras` [src/scene/Scene.js:125-129](). This system handles multiple cameras per scene, zoom levels, and screen effects like Flash, Fade, and Shake. For more information, see **[Camera System](#3.3)**.

Sources:
- [src/scene/Scene.js:125-129]()
- [src/scene/Systems.js:215-223]()

## Summary of Child Pages

- **[Scene Lifecycle](#3.1)**: Details the internal state machine (INIT, START, LOADING, RUNNING) and the specific methods (`init`, `preload`, `create`, `update`) called by the engine.
- **[Scene Transitions](#3.2)**: Explains how to move between scenes using `transition`, `sleep`, and `wake`, including passing data between states.
- **[Camera System](#3.3)**: Covers the rendering viewport, camera effects (shake, fade, flash), and how to manage multiple cameras within a single Scene.

Sources:
- [src/scene/Scene.js]()
- [src/scene/SceneManager.js]()
- [src/scene/ScenePlugin.js]()
- [src/scene/Systems.js]()
- [src/scene/Settings.js]()

---

# Page: Scene Lifecycle

# Scene Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cameras/2d/CameraManager.js
- src/gameobjects/DisplayList.js
- src/gameobjects/GameObjectCreator.js
- src/gameobjects/GameObjectFactory.js
- src/gameobjects/UpdateList.js
- src/loader/filetypes/typedefs/PackFileSection.js
- src/physics/arcade/const.js
- src/scene/Scene.js
- src/scene/SceneManager.js
- src/scene/ScenePlugin.js
- src/scene/Settings.js
- src/scene/Systems.js
- src/scene/const.js
- src/scene/typedefs/SceneTransitionConfig.js
- src/scene/typedefs/SceneTransitionStartCallback.js
- src/scene/typedefs/SettingsConfig.js
- src/scene/typedefs/SettingsObject.js
- src/time/Clock.js
- src/time/TimerEvent.js
- src/time/typedefs/TimerEventConfig.js
- src/time/typedefs/index.js

</details>



The Scene Lifecycle in Phaser describes the various states a Scene goes through from creation to destruction. Understanding this lifecycle is essential for structuring game code correctly and managing game state transitions effectively. This page details the implementation in `Scene.js`, the role of `Systems.js`, and the interaction with the `SceneManager`.

## Lifecycle Overview

A Scene in Phaser passes through several distinct states. These transitions are managed by the `SceneManager` and reflected in the `status` property of the Scene's `Settings` object.

```mermaid
stateDiagram-v2
    [*] --> PENDING: new Scene()
    PENDING --> INIT: SceneManager.bootScene()
    INIT --> LOADING: preload()
    LOADING --> CREATING: load complete
    CREATING --> RUNNING: create()
    
    RUNNING --> PAUSED: pause()
    PAUSED --> RUNNING: resume()
    
    RUNNING --> SLEEPING: sleep()
    SLEEPING --> RUNNING: wake()
    
    RUNNING --> SHUTDOWN: shutdown()
    PAUSED --> SHUTDOWN: shutdown()
    SLEEPING --> SHUTDOWN: shutdown()
    
    SHUTDOWN --> DESTROYED: destroy()
    DESTROYED --> [*]
```

Sources: [src/scene/SceneManager.js:456-487](), [src/scene/Systems.js:428-723](), [src/scene/const.js:11-21]()

## Scene States and Settings

The `Phaser.Scenes.Systems` class acts as the backbone of every Scene, owning the `settings` object which tracks the current state. The `Settings.create` function populates the initial `SettingsObject` with default values and status `PENDING`.

| Constant | Value | Description |
|----------|-------|-------------|
| `PENDING` | 0 | Scene instance created but not yet processed by the Manager. |
| `INIT` | 1 | Scene is currently initializing. |
| `START` | 2 | Scene is starting up. |
| `LOADING` | 3 | Scene is preloading assets via the `LoaderPlugin`. |
| `CREATING` | 4 | Assets are loaded; the `create` method is executing. |
| `RUNNING` | 5 | Scene is active, updating, and rendering. |
| `PAUSED` | 6 | Scene is visible but the update loop is suspended. |
| `SLEEPING` | 7 | Scene is inactive; no updates or rendering occur. |
| `SHUTDOWN` | 8 | Scene has been stopped and its systems powered down. |
| `DESTROYED` | 9 | Scene and all its plugins have been permanently deleted. |

Sources: [src/scene/const.js:11-30](), [src/scene/Settings.js:16-86](), [src/scene/Systems.js:87-153]()

## Core Lifecycle Methods

When extending `Phaser.Scene`, specific methods are invoked by the `SceneManager` at key points in the lifecycle. The `Systems` class manages the injection of these systems into the Scene instance via the `InjectionMap`.

### Sequence of Initialization

```mermaid
sequenceDiagram
    participant SM as "Phaser.Scenes.SceneManager"
    participant S as "Phaser.Scene (User Code)"
    participant Sys as "Phaser.Scenes.Systems"
    participant L as "Phaser.Loader.LoaderPlugin"
    
    SM->>Sys: bootScene()
    Sys->>S: init(data)
    Note over S: Variables & Logic setup
    
    SM->>S: preload()
    S->>L: add files to queue
    
    L-->>SM: onLoadComplete
    SM->>S: create(data)
    Note over S: GameObjects & Physics setup
    
    loop Game Loop
        SM->>Sys: step(time, delta)
        Sys->>S: update(time, delta)
    end
```

### `init(data)`
Invoked immediately when the Scene starts. It receives a `data` object passed from `ScenePlugin.start` or `ScenePlugin.launch`.
[src/scene/SceneManager.js:513-534]()

### `preload()`
Used to register assets with the `LoaderPlugin`. If this method exists, the Scene status moves to `LOADING`.
[src/scene/SceneManager.js:544-570]()

### `create(data)`
Called after all assets in the preload queue have finished loading. This is the primary entry point for object instantiation.
[src/scene/SceneManager.js:613-644]()

### `update(time, delta)`
Called every frame while the Scene is in the `RUNNING` state. This is called directly from the `Systems.step` method.
[src/scene/Systems.js:347-367]()

Sources: [src/scene/Scene.js:28-41](), [src/scene/SceneManager.js:470-644](), [src/scene/Systems.js:347-367]()

## Display and Update Lists

Every Scene maintains two primary lists to manage Game Objects during the `RUNNING` state:

1.  **DisplayList**: Inherits from `Phaser.Structs.List`. It manages the rendering order (Z-index) of Game Objects. It performs a `depthSort` based on the `_depth` property of objects.
    [src/gameobjects/DisplayList.js:21-31]()
2.  **UpdateList**: Inherits from `Phaser.Structs.ProcessQueue`. It tracks objects that require a `preUpdate` call every frame (e.g., Sprites for animation). It calls `preUpdate` on all active members during the `sceneUpdate` step.
    [src/gameobjects/UpdateList.js:20-30](), [src/gameobjects/UpdateList.js:145-159]()

### Interaction with GameObjectFactory
The `GameObjectFactory` (`this.add`) automatically registers created objects into these lists via the `existing` method.

```mermaid
graph TD
    Factory["Phaser.GameObjects.GameObjectFactory"] -->|existing| DL["Phaser.GameObjects.DisplayList"]
    Factory -->|existing| UL["Phaser.GameObjects.UpdateList"]
    DL -->|addChildCallback| EventAdded["Phaser.Scenes.Events.ADDED_TO_SCENE"]
    UL -->|sceneUpdate| PreUpdate["GameObject.preUpdate()"]
```

Sources: [src/gameobjects/GameObjectFactory.js:132-147](), [src/gameobjects/DisplayList.js:108-130](), [src/gameobjects/UpdateList.js:145-159]()

## Shutdown and Destruction

The transition to `SHUTDOWN` or `DESTROYED` ensures resources are released.

*   **Shutdown**: Triggered by `this.scene.stop()`. It stops the update/render loop and clears the `DisplayList` and `UpdateList`. Plugins like the `Clock` and `InputPlugin` stop their processing.
    [src/scene/Systems.js:658-701]()
*   **Destroy**: Triggered when a Scene is removed from the `SceneManager`. It calls `shutdown` first, then nullifies all references to plugins and the `Phaser.Game` instance.
    [src/scene/Systems.js:713-752]()

```mermaid
flowchart TD
    Stop["scene.stop()"] --> StatusShutdown["Set Status: SHUTDOWN"]
    StatusShutdown --> EmitShutdown["Emit Event: SHUTDOWN"]
    EmitShutdown --> ClearLists["Clear DisplayList & UpdateList"]
    ClearLists --> ResetPlugins["Plugins.shutdown()"]
    
    Remove["SceneManager.remove()"] --> Destroy["Systems.destroy()"]
    Destroy --> Stop
    ResetPlugins --> NullRefs["Nullify sys, game, and scene refs"]
```

Sources: [src/scene/Systems.js:658-752](), [src/gameobjects/UpdateList.js:169-205](), [src/gameobjects/DisplayList.js:234-250]()

## Scene Lifecycle Events

Lifecycle transitions are broadcast via the `Systems.events` (an `EventEmitter`).

| Event Constant | String | Trigger |
|----------------|--------|---------|
| `BOOT` | `'boot'` | When the Scene is first created and plugins are initialized. |
| `START` | `'start'` | When the Scene transitions from PENDING to INIT. |
| `READY` | `'ready'` | After `create()` has finished executing. |
| `PRE_UPDATE` | `'preupdate'` | Before the main `update` call; used by the `UpdateList`. |
| `UPDATE` | `'update'` | The main logic step. |
| `POST_UPDATE` | `'postupdate'` | After all logic and physics steps are complete. |
| `PRE_RENDER` | `'prerender'` | Immediately before the renderer starts processing the Scene. |
| `RENDER` | `'render'` | During the rendering pass for the Scene's cameras. |
| `SHUTDOWN` | `'shutdown'` | When the Scene stops but remains in the Manager. |
| `DESTROY` | `'destroy'` | When the Scene is being permanently removed. |

Sources: [src/scene/events.js:7-130](), [src/scene/Systems.js:347-391](), [src/gameobjects/GameObjectFactory.js:83-84]()

---

# Page: Scene Transitions

# Scene Transitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/loader/filetypes/typedefs/PackFileSection.js
- src/physics/arcade/const.js
- src/scene/Scene.js
- src/scene/SceneManager.js
- src/scene/ScenePlugin.js
- src/scene/Settings.js
- src/scene/Systems.js
- src/scene/const.js
- src/scene/typedefs/SceneTransitionConfig.js
- src/scene/typedefs/SceneTransitionStartCallback.js
- src/scene/typedefs/SettingsConfig.js
- src/scene/typedefs/SettingsObject.js

</details>



This document covers the Scene transition system in Phaser, which allows for smooth and controlled movement between different Scene objects. Scene transitions provide visual continuity when switching between game states and offer fine-grained control over the transition process including animation effects, timing, and scene management behaviors.

For information about general Scene management, see Scene System. For information about the Scene lifecycle, see Scene Lifecycle.

## Scene Transition Overview

Scene transitions provide a way to move between different scenes with visual continuity. The transition system handles visual effects, timing calculation, and scene state management (stopping, sleeping, or removing scenes).

### Transition Data Flow

The following diagram illustrates the flow from a natural language request to transition scenes into the code entities that execute it.

```mermaid
graph TD
    User["Developer calls transition()"] --> ScenePlugin["Phaser.Scenes.ScenePlugin"]
    ScenePlugin --> SceneTransitionConfig["Phaser.Types.Scenes.SceneTransitionConfig"]
    ScenePlugin --> SceneManager["Phaser.Scenes.SceneManager"]
    SceneManager --> Systems["Phaser.Scenes.Systems"]
    
    subgraph "Execution Logic"
        ScenePlugin -- "updates" --> transitionProgress["transitionProgress (0.0 to 1.0)"]
        Systems -- "manages" --> Settings["Phaser.Types.Scenes.SettingsObject"]
    end

    Settings -- "defines" --> isTransition["isTransition: boolean"]
```

Sources: [src/scene/ScenePlugin.js:25-32](), [src/scene/SceneManager.js:31-39](), [src/scene/Systems.js:30-38](), [src/scene/typedefs/SceneTransitionConfig.js:1-17]()

## Architecture

Scene transitions are implemented through cooperation between several key components. The `ScenePlugin` acts as the primary API, while `SceneManager` handles the queueing of operations.

### Entity Relationship

```mermaid
classDiagram
    class SceneManager {
        +scenes[]
        +keys Record
        +isProcessing boolean
        +queueOp(op, key, data)
    }
    
    class ScenePlugin {
        +transitionProgress number
        -_target Scene
        -_duration number
        -_onUpdate function
        +transition(config)
        +step(time, delta)
    }
    
    class Scene {
        +sys Systems
        +scene ScenePlugin
    }
    
    class Systems {
        +settings SettingsObject
        +isTransitioning() boolean
        +isTransitionOut() boolean
        +isTransitionIn() boolean
    }
    
    Scene "1" *-- "1" Systems : has
    Systems "1" *-- "1" ScenePlugin : contains
    ScenePlugin ..> SceneManager : queues operations via
    SceneManager "1" o-- "*" Scene : manages
```

Sources: [src/scene/SceneManager.js:39-100](), [src/scene/ScenePlugin.js:32-152](), [src/scene/Systems.js:38-87](), [src/scene/Scene.js:28-41]()

## Transition Configuration

When starting a transition, a `Phaser.Types.Scenes.SceneTransitionConfig` object is used. This defines the behavior and callbacks for the lifecycle of the transition.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `target` | string | (required) | The key of the Scene to transition to. |
| `duration` | number | 1000 | The duration of the transition in milliseconds. |
| `sleep` | boolean | false | If true, the source Scene sleeps on completion; otherwise, it stops. |
| `remove` | boolean | false | If true, the source Scene is removed from the Manager after completion. |
| `allowInput` | boolean | false | Whether input is processed during the transition. |
| `moveAbove` | boolean | false | Move the target Scene above the current one in the display list. |
| `moveBelow` | boolean | false | Move the target Scene below the current one in the display list. |
| `onUpdate` | function | null | Callback invoked every frame of the transition. |
| `onStart` | function | null | Callback invoked when the transition starts. |
| `data` | any | null | Data passed to the target scene's `init`/`create` or `wake`. |

Sources: [src/scene/typedefs/SceneTransitionConfig.js:1-17](), [src/scene/Settings.js:50-53](), [src/scene/typedefs/SceneTransitionStartCallback.js:1-9]()

## Transition Lifecycle

The transition process follows a specific sequence of events managed by the `ScenePlugin` and the `SceneManager`.

```mermaid
stateDiagram-v2
    [*] --> Init: scene.transition(config)
    Init --> Out: Source emits "transitionout"
    Out --> TargetLoad: Start/Wake Target Scene
    TargetLoad --> In: Target emits "transitioninit" / "transitionwake"
    In --> Progress: Update transitionProgress (0 -> 1)
    Progress --> Progress: Invoke onUpdate callback
    Progress --> Complete: Duration reached
    Complete --> Cleanup: Source emits "transitioncomplete"
    Cleanup --> [*]: Stop/Sleep/Remove Source
```

Sources: [src/scene/ScenePlugin.js:284-354](), [src/scene/ScenePlugin.js:389-444](), [src/scene/Systems.js:470-541]()

## Key Methods and Implementation

### Initiating a Transition
The `transition(config)` method in `ScenePlugin` validates the target scene and prepares the internal timers. It sets the `isTransition` flag in the scene settings to `true`.

[src/scene/ScenePlugin.js:284-354]()

### The Update Step
The `ScenePlugin.step(time, delta)` method calculates the `transitionProgress` based on the elapsed time. It triggers the `onUpdate` callback and checks if the duration has been exceeded to call `transitionComplete()`.

[src/scene/ScenePlugin.js:389-410]()

### Completion Logic
Upon completion, the `transitionComplete()` method handles the final state of the source scene. If `config.remove` was set, it removes the scene; if `config.sleep` was set, it puts it to sleep; otherwise, it stops the scene.

[src/scene/ScenePlugin.js:412-444]()

## Transition Events

Events are dispatched on the `EventEmitter` of the involved scenes.

- **`transitionout`**: Emitted by the source scene when the transition begins. [src/scene/ScenePlugin.js:351]()
- **`transitioninit`**: Emitted by the target scene during its initialization. [src/scene/Systems.js:771]()
- **`transitionwake`**: Emitted if the target scene was sleeping and is being woken. [src/scene/Systems.js:519]()
- **`transitionstart`**: Emitted by the target scene when it starts running. [src/scene/Systems.js:775]()
- **`transitioncomplete`**: Emitted when the transition duration ends. [src/scene/ScenePlugin.js:420]()

## Scene Management Comparison

Phaser provides several methods to move between scenes, each with different impacts on the scene lifecycle status.

| Method | Source Scene State | Target Scene State | Use Case |
|--------|--------------------|--------------------|----------|
| `start()` | Stopped | Started | Standard hard switch. |
| `switch()` | Sleeping | Started/Woken | Quick toggle (e.g., Inventory). |
| `transition()` | Transitioning -> Stop/Sleep | Started/Woken | Visual animated switch. |
| `pause()` | Paused (Render only) | N/A | Halting logic while visible. |
| `sleep()` | Sleeping (No Render/Update) | N/A | Backgrounding a scene. |
| `resume()` | Running | N/A | Returning from a paused state. |
| `wake()` | Running | N/A | Returning from a sleeping state. |

Sources: [src/scene/ScenePlugin.js:212-221](), [src/scene/ScenePlugin.js:589-596](), [src/scene/ScenePlugin.js:639-647](), [src/scene/const.js:75-95](), [src/scene/ScenePlugin.js:515-523](), [src/scene/ScenePlugin.js:705-713]()

## Progress Tracking

The `transitionProgress` property is a float between 0.0 and 1.0. This is typically used within the `onUpdate` callback to manipulate camera effects (like alpha, zoom, or scroll) or to update shader uniforms.

```javascript
// Example onUpdate usage
onUpdate: function (progress) {
    this.cameras.main.setAlpha(1 - progress);
}
```

Sources: [src/scene/ScenePlugin.js:87-91](), [src/scene/ScenePlugin.js:393-404]()

---

# Page: Camera System

# Camera System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Phaser Compact Texture Atlas Format Specification/Phaser Compact Texture Atlas Format Specification.md](docs/Phaser Compact Texture Atlas Format Specification/Phaser Compact Texture Atlas Format Specification.md)
- src/cache/BaseCache.js
- src/cache/CacheManager.js
- src/cameras/2d/BaseCamera.js
- src/cameras/2d/Camera.js
- src/cameras/2d/CameraManager.js
- src/cameras/2d/effects/Fade.js
- src/cameras/2d/effects/Flash.js
- src/cameras/2d/effects/Pan.js
- src/cameras/2d/effects/RotateTo.js
- src/cameras/2d/effects/Shake.js
- src/cameras/2d/effects/Zoom.js
- src/cameras/2d/effects/index.js
- src/cameras/2d/events/DESTROY_EVENT.js
- src/cameras/2d/events/FLASH_COMPLETE_EVENT.js
- src/cameras/2d/events/FLASH_START_EVENT.js
- src/cameras/2d/events/FOLLOW_UPDATE_EVENT.js
- src/cameras/2d/events/PAN_COMPLETE_EVENT.js
- src/cameras/2d/events/PAN_START_EVENT.js
- src/cameras/2d/events/ROTATE_COMPLETE_EVENT.js
- src/cameras/2d/events/ROTATE_START_EVENT.js
- src/cameras/2d/events/SHAKE_COMPLETE_EVENT.js
- src/cameras/2d/events/SHAKE_START_EVENT.js
- src/cameras/2d/events/ZOOM_COMPLETE_EVENT.js
- src/cameras/2d/events/ZOOM_START_EVENT.js
- src/cameras/2d/events/index.js
- src/cameras/2d/typedefs/CameraFadeCallback.js
- src/cameras/2d/typedefs/CameraFlashCallback.js
- src/cameras/2d/typedefs/CameraPanCallback.js
- src/cameras/2d/typedefs/CameraRotateCallback.js
- src/cameras/2d/typedefs/CameraShakeCallback.js
- src/cameras/2d/typedefs/CameraZoomCallback.js
- src/cameras/controls/FixedKeyControl.js
- src/cameras/controls/SmoothedKeyControl.js
- src/cameras/controls/typedefs/FixedKeyControlConfig.js
- src/cameras/controls/typedefs/SmoothedKeyControlConfig.js
- src/gameobjects/DisplayList.js
- src/gameobjects/GameObjectCreator.js
- src/gameobjects/GameObjectFactory.js
- src/gameobjects/UpdateList.js
- src/loader/filetypes/PCTAtlasFile.js
- src/loader/filetypes/index.js
- src/textures/parsers/AtlasXML.js
- src/textures/parsers/PCT.js
- src/textures/parsers/PCTDecode.js
- src/textures/parsers/index.js
- src/time/Clock.js
- src/time/TimerEvent.js
- src/time/typedefs/TimerEventConfig.js
- src/time/typedefs/index.js

</details>



The Camera System in Phaser is the primary mechanism for rendering Scenes. It provides a view into the game world, allowing for scrolling, zooming, rotating, and the application of various visual effects. Every Scene contains at least one Camera (the Main Camera), managed by a Scene-level `CameraManager`.

## Core Architecture

The system is built on a hierarchy where `BaseCamera` provides foundational properties like the viewport and scroll values, while `Camera` adds advanced features like following Game Objects and special effects.

### BaseCamera Class
`BaseCamera` defines the fundamental viewport logic. It manages the physical position and size of the camera on the canvas, as well as the scroll position which determines what part of the game world is visible [src/cameras/2d/BaseCamera.js:25-34](). It includes components for `AlphaSingle` and `Visible` [src/cameras/2d/BaseCamera.js:64-67]().

Key properties:
*   **Viewport**: The axis-aligned rectangle on the game canvas representing the Camera's physical location [src/cameras/2d/BaseCamera.js:27-30]().
*   **World View**: A `Phaser.Geom.Rectangle` representing the area of the world currently visible, updated during the Camera `preRender` step [src/cameras/2d/BaseCamera.js:172-182]().
*   **Dirty Flag**: Indicates if the viewport, scroll, or transform changed since the last frame, triggering a recalculation of the view matrix [src/cameras/2d/BaseCamera.js:184-196]().

### Camera Class
`Camera` extends `BaseCamera` to include complex logic for following Game Objects and managing visual effect handlers [src/cameras/2d/Camera.js:68-74](). It introduces `FilterList` components for both internal and external post-processing, allowing cameras to have dedicated shaders or masks [src/cameras/2d/Camera.js:87-90]().

### Camera Manager
The `CameraManager` is a Scene plugin responsible for creating and updating all cameras within a Scene [src/cameras/2d/CameraManager.js:17-23](). It maintains a `main` reference to the primary camera [src/cameras/2d/CameraManager.js:101-116](). The manager can handle up to 31 unique cameras that support Game Object exclusion via bitmask IDs; cameras beyond this limit are assigned an ID of zero and cannot be used for `ignore()` calls [src/cameras/2d/CameraManager.js:39-42]().

### Entity Relationship: Camera Infrastructure
This diagram shows how the `CameraManager` relates to the core Camera classes and the Scene.

```mermaid
graph TD
    subgraph "Scene_Space"
        Scene["Phaser.Scene"]
        Systems["Phaser.Scenes.Systems"]
    end

    subgraph "Camera_System"
        CameraManager["Phaser.Cameras.Scene2D.CameraManager"]
        BaseCamera["Phaser.Cameras.Scene2D.BaseCamera"]
        Camera["Phaser.Cameras.Scene2D.Camera"]
    end

    Scene --> CameraManager
    CameraManager --> Systems
    CameraManager -- "manages" --> Camera
    Camera -- "extends" --> BaseCamera
    BaseCamera -- "belongs_to" --> Scene
```
Sources: [src/cameras/2d/CameraManager.js:53-66](), [src/cameras/2d/Camera.js:66-74](), [src/cameras/2d/BaseCamera.js:60-88]()

## Camera Effects

Phaser Cameras come with a suite of built-in effects, each managed by a dedicated class instance within the `Camera` object [src/cameras/2d/Camera.js:122-172]().

| Effect | Class | Description |
| :--- | :--- | :--- |
| **Flash** | `Effects.Flash` | Fills the viewport with a color that fades out over time [src/cameras/2d/effects/Flash.js:13-18](). |
| **Fade** | `Effects.Fade` | Fills the viewport with a color that fades in over time [src/cameras/2d/Camera.js:115-122](). |
| **Shake** | `Effects.Shake` | Randomly offsets the camera position each frame [src/cameras/2d/Camera.js:136-142](). |
| **Zoom** | `Effects.Zoom` | Smoothly changes the camera zoom level over a duration [src/cameras/2d/Camera.js:170-173](). |
| **Pan** | `Effects.Pan` | Smoothly scrolls the camera to a target coordinate [src/cameras/2d/Camera.js:145-152](). |
| **RotateTo** | `Effects.RotateTo` | Smoothly rotates the camera to a specific angle [src/cameras/2d/Camera.js:155-162](). |

### Effect Lifecycle and Events
Each effect follows a standard `start`, `update`, and `finish` lifecycle, emitting events on the camera. For example, the `Flash` effect:
1.  **Start**: `start()` initializes parameters, sets `isRunning` to true, and emits `FLASH_START` [src/cameras/2d/effects/Flash.js:182-211]().
2.  **Update**: `update()` progresses the alpha/timer based on the game loop delta and invokes an optional `onUpdate` callback [src/cameras/2d/effects/Flash.js:217-250]().
3.  **Finish**: `finish()` clears the running flag and emits `FLASH_COMPLETE` [src/cameras/2d/effects/Flash.js:256-267]().

Sources: [src/cameras/2d/Camera.js:115-172](), [src/cameras/2d/effects/Flash.js:30-161]()

## Camera Controls

To facilitate easy movement of cameras via user input, Phaser provides specialized control classes. These are not automatically added to the Scene but can be instantiated to manage camera properties based on keyboard input.

### FixedKeyControl
`FixedKeyControl` provides non-smoothed movement. The camera moves at a fixed speed while keys (up, down, left, right) are held down [src/cameras/controls/FixedKeyControl.js:18-25](). It also supports zoom keys.

### SmoothedKeyControl
`SmoothedKeyControl` adds acceleration, drag, and deceleration to camera movement, creating a "sliding" feel [src/cameras/controls/SmoothedKeyControl.js:18-25](). It requires a configuration object defining `accelX`, `accelY`, and `drag` factors [src/cameras/controls/typedefs/SmoothedKeyControlConfig.js]().

### Logic Flow: Camera Input to Viewport
This diagram maps input entities to the camera transformation logic.

```mermaid
graph LR
    subgraph "Input_Space"
        KB["Phaser.Input.Keyboard.Key"]
    end

    subgraph "Control_Space"
        FKC["Phaser.Cameras.Controls.FixedKeyControl"]
        SKC["Phaser.Cameras.Controls.SmoothedKeyControl"]
    end

    subgraph "Camera_Space"
        Cam["Phaser.Cameras.Scene2D.Camera"]
        Scroll["scrollX_scrollY"]
        Zoom["zoom"]
    end

    KB --> FKC
    KB --> SKC
    FKC -- "updates" --> Scroll
    SKC -- "updates" --> Scroll
    SKC -- "updates" --> Zoom
```
Sources: [src/cameras/controls/FixedKeyControl.js](), [src/cameras/controls/SmoothedKeyControl.js]()

## Data Flow and Rendering

The Camera system interacts heavily with the Scene lifecycle and the Render Pipeline.

1.  **Pre-Update**: The `CameraManager` updates all active cameras. This is where effects (Flash, Shake) and following logic (Lerp) calculate new scroll and rotation values [src/cameras/2d/CameraManager.js:220-235]().
2.  **Culling**: The `worldView` rectangle is used to determine which Game Objects are within the camera's bounds, allowing the renderer to skip objects outside the viewport [src/cameras/2d/BaseCamera.js:172-182]().
3.  **Rendering**: Each camera's `matrix` (a `TransformMatrix`) is applied to the renderer. Game Objects are rendered multiple times if multiple cameras are present, unless they are specifically ignored via `camera.ignore(gameObject)` [src/cameras/2d/Camera.js:44-45]().

### Pixel Rounding
If `roundPixels` is enabled (either globally in `CameraManager` or per `Camera`), the camera will floor its scroll and viewport coordinates before rendering to prevent sub-pixel "bleeding" and artifacts [src/cameras/2d/CameraManager.js:78-88](), [src/cameras/2d/BaseCamera.js:138-145]().

Sources: [src/cameras/2d/CameraManager.js:87-132](), [src/cameras/2d/BaseCamera.js:138-196](), [src/cameras/2d/Camera.js:25-45]()

---

# Page: Game Objects

# Game Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cameras/2d/CameraManager.js
- src/filters/CombineColorMatrix.js
- src/filters/GradientMap.js
- src/filters/Mask.js
- src/filters/Vignette.js
- src/filters/Wipe.js
- src/filters/index.js
- src/gameobjects/DisplayList.js
- src/gameobjects/GameObject.js
- src/gameobjects/GameObjectCreator.js
- src/gameobjects/GameObjectFactory.js
- src/gameobjects/UpdateList.js
- src/gameobjects/blitter/Blitter.js
- src/gameobjects/blitter/Bob.js
- src/gameobjects/components/Alpha.js
- src/gameobjects/components/BlendMode.js
- src/gameobjects/components/ComputedSize.js
- src/gameobjects/components/Depth.js
- src/gameobjects/components/FilterList.js
- src/gameobjects/components/Flip.js
- src/gameobjects/components/GetBounds.js
- src/gameobjects/components/Origin.js
- src/gameobjects/components/ScrollFactor.js
- src/gameobjects/components/Size.js
- src/gameobjects/components/Texture.js
- src/gameobjects/components/Transform.js
- src/gameobjects/components/Visible.js
- src/gameobjects/components/index.js
- src/gameobjects/graphics/Commands.js
- src/gameobjects/graphics/Graphics.js
- src/gameobjects/graphics/GraphicsWebGLRenderer.js
- src/gameobjects/image/Image.js
- src/gameobjects/index.js
- src/gameobjects/sprite/Sprite.js
- src/gameobjects/text/Text.js
- src/gameobjects/tilesprite/TileSprite.js
- src/gameobjects/zone/Zone.js
- src/gameobjects/zone/ZoneCreator.js
- src/gameobjects/zone/ZoneFactory.js
- src/input/typedefs/InputConfiguration.js
- src/renderer/webgl/renderNodes/RenderNodeManager.js
- src/renderer/webgl/renderNodes/filters/FilterGradientMap.js
- src/renderer/webgl/renderNodes/filters/FilterVignette.js
- src/renderer/webgl/renderNodes/index.js
- src/renderer/webgl/shaders/FilterGradientMap-frag.js
- src/renderer/webgl/shaders/FilterVignette-frag.js
- src/renderer/webgl/shaders/FilterWipe-frag.js
- src/renderer/webgl/shaders/index.js
- src/renderer/webgl/shaders/src/FilterGradientMap.frag
- src/renderer/webgl/shaders/src/FilterVignette.frag
- src/renderer/webgl/shaders/src/FilterWipe.frag
- src/time/Clock.js
- src/time/TimerEvent.js
- src/time/typedefs/TimerEventConfig.js
- src/time/typedefs/index.js

</details>



Game Objects are the visual building blocks of any Phaser game. They represent everything displayed on the screen, from simple images to complex interactive elements. All visual entities in Phaser inherit from the base `GameObject` class, providing a consistent interface and shared functionality.

## Overview

The Game Object system is built on a foundation of lifecycle management, data storage, and rendering integration. Every Game Object belongs to exactly one Scene [src/gameobjects/GameObject.js:71]() and is typically managed by two primary lists: the **Display List**, which controls rendering order [src/gameobjects/DisplayList.js:15-20](), and the **Update List**, which handles logic that must run every frame (such as animations) [src/gameobjects/UpdateList.js:18]().

### Code Entity Space: Scene Integration
The following diagram shows how the `GameObject` class interacts with Scene-level management systems.

```mermaid
graph TD
    subgraph "Scene_Systems"
        DL["DisplayList (src/gameobjects/DisplayList.js)"]
        UL["UpdateList (src/gameobjects/UpdateList.js)"]
        GOF["GameObjectFactory (src/gameobjects/GameObjectFactory.js)"]
        GOC["GameObjectCreator (src/gameobjects/GameObjectCreator.js)"]
    end

    subgraph "Base_Entity"
        GO["GameObject (src/gameobjects/GameObject.js)"]
        EE["EventEmitter (eventemitter3)"]
    end

    GOF -- "existing()" --> DL
    GOF -- "existing()" --> UL
    GO -- "Extends" --> EE
    GO -- "parentContainer" --> Container["Container (src/gameobjects/container/Container.js)"]
    GO -- "data" --> DM["DataManager (src/data/DataManager.js)"]
    DL -- "sorts_by" --> Depth["_depth (src/gameobjects/components/Depth.js)"]
```
Sources: [src/gameobjects/GameObject.js:44-57](), [src/gameobjects/GameObjectFactory.js:132-147](), [src/gameobjects/GameObject.js:116-120](), [src/gameobjects/index.js:15-18]()

## Component Mixins

Phaser utilizes a mixin-based architecture rather than deep inheritance. The `GameObject` base class itself is lightweight, and specific features (like position, alpha, or texture handling) are injected via **Components**.

### Common Components
*   **Transform**: Provides `x`, `y`, `z`, `w`, `scale`, and `rotation` [src/gameobjects/components/Transform.js:24-111]().
*   **Alpha**: Handles transparency via `alpha` and `alphaTopLeft/Right/Bottom` [src/gameobjects/components/Alpha.js:13-17]().
*   **Visible**: A simple toggle for the `visible` property [src/gameobjects/components/Visible.js:13-15]().
*   **Texture**: Manages the `texture` and `frame` references [src/gameobjects/components/Texture.js:15-18]().
*   **Depth**: Controls the `_depth` (Z-index) for sorting in the `DisplayList` [src/gameobjects/components/Depth.js:14-17]().
*   **Filters**: New in v4, manages a `FilterList` for WebGL effects like Blur, Glow, and Wipe [src/gameobjects/components/FilterList.js:31-56]().

### Rendering Flags
Game Objects use a `renderFlags` bitmask to determine if they should be processed by the renderer [src/gameobjects/GameObject.js:178](). For example, setting `scaleX` to 0 will automatically flip the transform bit (`_FLAG = 4`) in the mask to prevent unnecessary draw calls [src/gameobjects/components/Transform.js:15-171]().

Sources: [src/gameobjects/GameObject.js:48-51](), [src/gameobjects/components/index.js](), [src/gameobjects/components/Transform.js:168-171](), [src/gameobjects/components/FilterList.js:92-95]()

## Factory and Creator Patterns

Phaser provides two primary ways to instantiate Game Objects within a Scene, both accessible via Scene plugins.

### GameObjectFactory (`this.add`)
The Factory pattern is the standard way to create and add objects. It uses positional arguments and immediately adds the object to the Scene's Display and Update lists [src/gameobjects/GameObjectFactory.js:13-15](). Custom Game Objects can register their own factory methods using `GameObjectFactory.register` [src/gameobjects/GameObjectFactory.js:197]().

### GameObjectCreator (`this.make`)
The Creator pattern uses configuration objects instead of positional arguments [src/gameobjects/GameObjectCreator.js:13-15](). It is useful for data-driven object creation (e.g., loading a level from JSON). By default, it also adds objects to the Scene unless the `add` property in the config is `false` [src/gameobjects/GameObjectCreator.js:17-18]().

```mermaid
graph LR
    subgraph "Factory_Pattern"
        GOF["GameObjectFactory (src/gameobjects/GameObjectFactory.js)"]
        Reg["register()"]
        Ex["existing()"]
    end

    subgraph "Creator_Pattern"
        GOC["GameObjectCreator (src/gameobjects/GameObjectCreator.js)"]
    end

    GOF -- "adds_to" --> DL["DisplayList"]
    GOF -- "adds_to" --> UL["UpdateList"]
    GOC -- "returns" --> Inst["GameObject_Instance"]
```
Sources: [src/gameobjects/GameObjectFactory.js:132-147](), [src/gameobjects/GameObjectCreator.js:155-165]()

## Core Game Object Types

The following categories of Game Objects provide the visual variety in Phaser. Detailed technical information for each can be found in their respective child pages.

### Basic Visuals
*   **Sprite**: The workhorse for static and animated images. It includes an `AnimationState` component (`anims`) to handle frame-based playback [src/gameobjects/sprite/Sprite.js:94-104]().
*   **Image**: A lightweight version of a Sprite that lacks the animation component, intended for static assets [src/gameobjects/sprite/Sprite.js:22-25]().
*   **TileSprite**: A sprite with a repeating texture that can be scrolled and scaled independently. V4 removes previous power-of-two and rotation restrictions [src/gameobjects/tilesprite/TileSprite.js:23-39]().
*   **Blitter**: A high-speed rendering object that manages `Bob` objects—lightweight entities that only have texture, position, and alpha [src/gameobjects/blitter/Blitter.js:25-30]().

For details, see [Basic Game Objects](#4.1).

### Containers and Groups
*   **Container**: Groups multiple Game Objects together so they can be transformed as a single unit [src/gameobjects/GameObject.js:114-120]().
*   **Layer**: A non-transforming version of a Container used primarily for rendering organization and Z-index management [src/gameobjects/index.js:36]().

For details, see [Container](#4.2).

### Special Effects and UI
*   **Particle Systems**: Manages thousands of small particles using `ParticleEmitter` [src/gameobjects/index.js:37]().
*   **Nine Slice**: A UI-focused object that allows textures to be scaled without distorting corners or edges [src/gameobjects/index.js:142]().
*   **Render Texture**: A dynamic texture that you can draw other Game Objects into in real-time [src/gameobjects/rendertexture/RenderTexture.js:39]().

For details, see [Particle Systems](#4.3), [Nine Slice](#4.4), and [Render Texture](#4.5).

### Text and Shapes
*   **Text**: Renders text using standard system or web fonts via an internal hidden Canvas [src/gameobjects/text/Text.js:24-26]().
*   **BitmapText**: Renders text using a fixed texture atlas (Bitmap Font) [src/gameobjects/index.js:26]().
*   **Graphics**: A command-buffer based object used to draw primitive shapes like lines, circles, and polygons [src/gameobjects/graphics/Graphics.js:20-24]().

For details, see [Text and BitmapText](#4.6) and [Shapes and Graphics](#4.7).

### V4 Innovations
Phaser 4 introduces high-performance rendering objects like the **SpriteGPULayer** for massive batching, **CaptureFrame** for mid-render texture snapshots, and **Noise** objects for procedural texture generation [src/gameobjects/index.js:132-144]().

For details, see [V4 New Game Objects](#4.8).

## Time and Lifecycle

Game Objects often interact with the Scene's **Clock** for timed events. The Clock manages `TimerEvent` instances that respect Scene pausing and time scaling [src/time/Clock.js:15-19]().

When a Game Object is destroyed via `destroy()`, it removes itself from all Scene lists and clears its internal `DataManager` [src/gameobjects/GameObject.js:157-166]().

Sources: [src/time/Clock.js:37-70](), [src/gameobjects/GameObject.js:10-13]()

---

# Page: Basic Game Objects

# Basic Game Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/BuildGameObject.js
- src/gameobjects/BuildGameObjectAnimation.js
- src/gameobjects/GameObject.js
- src/gameobjects/GetCalcMatrix.js
- src/gameobjects/bitmaptext/dynamic/DynamicBitmapTextWebGLRenderer.js
- src/gameobjects/bitmaptext/static/BitmapTextWebGLRenderer.js
- src/gameobjects/bitmaptext/typedefs/BitmapTextConfig.js
- src/gameobjects/bitmaptext/typedefs/JSONBitmapText.js
- src/gameobjects/blitter/Blitter.js
- src/gameobjects/blitter/BlitterFactory.js
- src/gameobjects/blitter/BlitterWebGLRenderer.js
- src/gameobjects/blitter/Bob.js
- src/gameobjects/components/Alpha.js
- src/gameobjects/components/BlendMode.js
- src/gameobjects/components/ComputedSize.js
- src/gameobjects/components/Crop.js
- src/gameobjects/components/Depth.js
- src/gameobjects/components/Filters.js
- src/gameobjects/components/Flip.js
- src/gameobjects/components/GetBounds.js
- src/gameobjects/components/Origin.js
- src/gameobjects/components/PathFollower.js
- src/gameobjects/components/ScrollFactor.js
- src/gameobjects/components/Size.js
- src/gameobjects/components/Texture.js
- src/gameobjects/components/TextureCrop.js
- src/gameobjects/components/ToJSON.js
- src/gameobjects/components/Transform.js
- src/gameobjects/components/Visible.js
- src/gameobjects/components/index.js
- src/gameobjects/domelement/DOMElementCSSRenderer.js
- src/gameobjects/graphics/Commands.js
- src/gameobjects/graphics/Graphics.js
- src/gameobjects/graphics/GraphicsWebGLRenderer.js
- src/gameobjects/image/Image.js
- src/gameobjects/image/ImageFactory.js
- src/gameobjects/image/ImageWebGLRenderer.js
- src/gameobjects/particles/ParticleEmitterCanvasRenderer.js
- src/gameobjects/particles/ParticleEmitterCreator.js
- src/gameobjects/particles/ParticleEmitterFactory.js
- src/gameobjects/particles/ParticleEmitterWebGLRenderer.js
- src/gameobjects/particles/typedefs/ParticleEmitterCreatorConfig.js
- src/gameobjects/pathfollower/typedefs/PathConfig.js
- src/gameobjects/pathfollower/typedefs/index.js
- src/gameobjects/rendertexture/typedefs/RenderTextureConfig.js
- src/gameobjects/rendertexture/typedefs/index.js
- src/gameobjects/sprite/Sprite.js
- src/gameobjects/sprite/SpriteCreator.js
- src/gameobjects/sprite/SpriteFactory.js
- src/gameobjects/sprite/SpriteWebGLRenderer.js
- src/gameobjects/sprite/typedefs/SpriteConfig.js
- src/gameobjects/sprite/typedefs/index.js
- src/gameobjects/text/Text.js
- src/gameobjects/tilesprite/TileSprite.js
- src/gameobjects/tilesprite/TileSpriteFactory.js
- src/gameobjects/tilesprite/typedefs/TileSpriteConfig.js
- src/gameobjects/tilesprite/typedefs/index.js
- src/gameobjects/typedefs/GameObjectConfig.js
- src/gameobjects/zone/Zone.js
- src/gameobjects/zone/ZoneCreator.js
- src/gameobjects/zone/ZoneFactory.js
- src/input/typedefs/InputConfiguration.js
- src/renderer/webgl/renderNodes/submitter/SubmitterTilemapGPULayer.js
- src/renderer/webgl/renderNodes/transformer/TransformerImage.js
- src/renderer/webgl/renderNodes/transformer/TransformerStamp.js
- src/renderer/webgl/renderNodes/transformer/TransformerTile.js
- src/renderer/webgl/renderNodes/transformer/TransformerTileSprite.js
- src/tilemaps/TilemapLayerCanvasRenderer.js
- src/utils/string/RemoveAt.js
- src/utils/string/UUID.js
- src/utils/string/UppercaseFirst.js
- src/utils/string/index.js

</details>



This document covers the fundamental Game Object types in Phaser, which serve as the primary visual building blocks for your games. Game Objects are visual entities that live in a Scene and can be positioned, scaled, rotated, and rendered to the screen [src/gameobjects/GameObject.js:19-22]().

## GameObject Base Class

All visual elements in Phaser inherit from the base `GameObject` class, which provides core shared functionality: lifecycle management (active/destroy), data storage via `DataManager`, input handling, and event emission [src/gameobjects/GameObject.js:24-26]().

```mermaid
classDiagram
    class GameObject {
        +Phaser.Scene scene
        +string type
        +boolean active
        +number renderFlags
        +Phaser.Data.DataManager data
        +addedToScene()
        +removedFromScene()
        +destroy()
    }
    GameObject <|-- Sprite
    GameObject <|-- Image
    GameObject <|-- Graphics
    GameObject <|-- TileSprite
    GameObject <|-- Blitter
    GameObject <|-- Zone
    
    class Sprite {
        +Phaser.Animations.AnimationState anims
        +preUpdate(time, delta)
    }
    class Graphics {
        +Array commandBuffer
        +generateTexture(key)
    }
    class TileSprite {
        +Vector2 _tilePosition
        +Vector2 _tileScale
        +number _tileRotation
    }
    class Blitter {
        +Phaser.Structs.List children
        +create(x, y, frame)
    }
    class Zone {
        +setDropZone()
    }
```
Sources: [src/gameobjects/GameObject.js:44-55](), [src/gameobjects/sprite/Sprite.js:54-75](), [src/gameobjects/graphics/Graphics.js:84-100](), [src/gameobjects/tilesprite/TileSprite.js:71-92](), [src/gameobjects/blitter/Blitter.js:63-80](), [src/gameobjects/zone/Zone.js:23-45]()

## Component System

Phaser continues the mixin-based architecture where Game Objects compose functionality through components. The `renderFlags` bitmask (default 15) is controlled by components like `Visible`, `Alpha`, `Transform`, and `Texture` to determine if an object should render [src/gameobjects/GameObject.js:169-178]().

```mermaid
graph TD
    subgraph "Core Components (src/gameobjects/components/)"
        Transform["Transform (pos/scale/rot)"]
        Visible["Visible (render toggle)"]
        Alpha["Alpha (transparency)"]
        Texture["Texture (frame/key)"]
        Origin["Origin (pivot point)"]
        Depth["Depth (z-index)"]
        ScrollFactor["ScrollFactor (parallax)"]
        RenderNodes["RenderNodes (v4 Pipeline)"]
        Filters["Filters (post-processing)"]
    end

    Sprite --> Transform
    Sprite --> Alpha
    Sprite --> Texture
    Sprite --> RenderNodes
    Sprite --> Filters
    
    Graphics --> Transform
    Graphics --> Alpha
    Graphics --> RenderNodes
    
    Blitter --> Texture
    Blitter --> RenderNodes
```

| Component | Key Functions / Properties | Source |
|-----------|----------------------------|--------|
| **Transform** | `x`, `y`, `scaleX`, `scaleY`, `rotation`, `angle`, `setPosition()` | [src/gameobjects/components/Transform.js:24-268]() |
| **Texture** | `texture`, `frame`, `setTexture()`, `setFrame()` | [src/gameobjects/components/Texture.js:25-79]() |
| **Alpha** | `alpha`, `setAlpha()` | [src/gameobjects/components/Alpha.js:11-13]() |
| **Visible** | `visible` | [src/gameobjects/components/Visible.js:11-13]() |
| **RenderNodes** | `initRenderNodes()`, `customRenderNodes` | [src/gameobjects/components/RenderNodes.js:11-15]() |
| **Filters** | `enableFilters()`, `filterCamera`, `renderFilters` | [src/gameobjects/components/Filters.js:52-110]() |

## Core Game Object Types

### Sprite
Sprites are used for both static and animated images. They include an `AnimationState` component (`anims`) which handles playback, queuing, and mixing [src/gameobjects/sprite/Sprite.js:18-24]().
- **Lifecycle**: Automatically registers with the Scene's `UpdateList` to advance animations every frame via `preUpdate` [src/gameobjects/sprite/Sprite.js:139-171]().
- **Rendering**: Uses `DefaultImageNodes` by default in WebGL [src/gameobjects/sprite/Sprite.js:123-128]().

### Image
A lightweight alternative to Sprites for static images. It lacks the `AnimationState` component, reducing memory and processing overhead [src/gameobjects/image/Image.js:17-20](). Use Images for logos, backgrounds, and non-animated UI [src/gameobjects/image/Image.js:18-19]().

### TileSprite
A Sprite with a repeating texture that can be scrolled and scaled independently of the object itself [src/gameobjects/tilesprite/TileSprite.js:23-26]().
- **V4 Improvements**: Now supports rotation, non-power-of-two textures, and compressed textures in WebGL [src/gameobjects/tilesprite/TileSprite.js:34-39]().
- **Implementation**: Uses an internal `_tilePosition` and `_tileScale` [src/gameobjects/tilesprite/TileSprite.js:111-129](). In Canvas mode, it uses an internal `CanvasPool` element to create patterns [src/gameobjects/tilesprite/TileSprite.js:171-181]().

### Graphics
A command-buffer based object for drawing geometry primitives (Rectangles, Circles, Polygons) and paths [src/gameobjects/graphics/Graphics.js:20-22]().
- **Command Buffer**: Methods like `fillRect` or `lineTo` push commands into `commandBuffer` [src/gameobjects/graphics/Graphics.js:141]().
- **WebGL Strategy**: Decomposes paths into polygons and batches operations using a specialized shader [src/gameobjects/graphics/Graphics.js:48-57](). It utilizes `DefaultGraphicsNodes` to handle fill and stroke paths [src/gameobjects/graphics/Graphics.js:13]().
- **Performance**: Use `generateTexture()` to "bake" complex static Graphics into a texture [src/gameobjects/graphics/Graphics.js:51-53]().

### Blitter & Bob
Optimized for rendering hundreds or thousands of instances of the same texture [src/gameobjects/blitter/Blitter.js:27-30]().
- **Blitter**: A container-like object bound to one texture [src/gameobjects/blitter/Blitter.js:33-34]().
- **Bob**: Lightweight child objects with position, alpha, and frame index [src/gameobjects/blitter/Bob.js:16-18](). Bobs do not support individual scaling or rotation [src/gameobjects/blitter/Blitter.js:29]().

### Text
Text objects create an internal hidden Canvas and render text using the standard Canvas `fillText` API, then create a texture from it [src/gameobjects/text/Text.js:24-26]().
- **Performance**: Every change to text contents or style requires remaking the Canvas and re-uploading the texture to the GPU [src/gameobjects/text/Text.js:51-55]().
- **Styling**: Managed via the `TextStyle` class [src/gameobjects/text/Text.js:158]().

### Zone
A non-rendering Game Object used for defining areas in a Scene [src/gameobjects/zone/Zone.js:23-25](). It is typically used for hit zones, drop zones, or spatial triggers [src/gameobjects/zone/Zone.js:26-28]().

## Rendering Data Flow

The transition from high-level Game Object commands to the low-level WebGL renderer involves `RenderNodes` and the `commandBuffer` (for Graphics).

```mermaid
graph LR
    subgraph "Logic Space"
        GO["GameObject"] -- "renderWebGL()" --> Renderer["WebGLRenderer"]
    end

    subgraph "Graphics Implementation (Code Space)"
        G["Graphics.js"] -- "push" --> CB["commandBuffer"]
        CB -- "iterate" --> GW["GraphicsWebGLRenderer.js"]
        GW -- "run" --> RN["FillPath / StrokePath RenderNodes"]
    end

    subgraph "Sprite Implementation (Code Space)"
        S["Sprite.js"] -- "init" --> DIN["DefaultImageNodes"]
        DIN -- "submit" --> Sub["Submitter Node"]
    end
```
Sources: [src/gameobjects/graphics/GraphicsWebGLRenderer.js:63-110](), [src/gameobjects/graphics/Graphics.js:141](), [src/gameobjects/sprite/Sprite.js:123-128](), [src/gameobjects/image/ImageWebGLRenderer.js:25-35](), [src/gameobjects/GameObject.js:173-178]()

## Summary of Basic Objects

| Object | Rendering Strategy | Best Use Case |
| :--- | :--- | :--- |
| **Sprite** | Quad Batching | Animated characters, interactive objects [src/gameobjects/sprite/Sprite.js:18-20]() |
| **Image** | Quad Batching | UI icons, static backgrounds [src/gameobjects/image/Image.js:17-19]() |
| **TileSprite** | Repeating Texture Wrap | Parallax backgrounds, infinite floors [src/gameobjects/tilesprite/TileSprite.js:28-32]() |
| **Graphics** | Command Buffer / Triangulation | Dynamic shapes, debug overlays [src/gameobjects/graphics/Graphics.js:20-22]() |
| **Blitter** | Texture Batching | Bullet hells, starfields, simple particles [src/gameobjects/blitter/Blitter.js:37-38]() |
| **Text** | Canvas-to-Texture | High-quality dynamic text with effects [src/gameobjects/text/Text.js:24-30]() |
| **Zone** | None | Interaction regions, drop zones [src/gameobjects/zone/Zone.js:23-28]() |

Sources: [src/gameobjects/sprite/Sprite.js](), [src/gameobjects/image/Image.js](), [src/gameobjects/tilesprite/TileSprite.js](), [src/gameobjects/graphics/Graphics.js](), [src/gameobjects/blitter/Blitter.js](), [src/gameobjects/text/Text.js](), [src/gameobjects/zone/Zone.js]()

---

# Page: Container

# Container

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/actions/SetScrollFactor.js
- src/actions/SetScrollFactorX.js
- src/actions/SetScrollFactorY.js
- src/gameobjects/components/TransformMatrix.js
- src/gameobjects/container/Container.js
- src/gameobjects/container/ContainerCanvasRenderer.js
- src/gameobjects/container/ContainerFactory.js
- src/gameobjects/container/ContainerWebGLRenderer.js
- src/gameobjects/group/GroupCreator.js
- src/gameobjects/group/GroupFactory.js
- src/gameobjects/group/typedefs/GroupCallback.js
- src/gameobjects/group/typedefs/GroupClassTypeConstructor.js
- src/gameobjects/group/typedefs/GroupConfig.js
- src/gameobjects/group/typedefs/GroupCreateConfig.js
- src/gameobjects/group/typedefs/GroupMultipleCreateCallback.js
- src/gameobjects/group/typedefs/index.js
- src/gameobjects/layer/Layer.js
- src/structs/List.js
- src/structs/Map.js
- src/structs/ProcessQueue.js

</details>



A Container is a specialized Game Object that can hold and manage multiple other Game Objects. It allows you to group related objects together, manipulate them as a single unit, and establish parent-child relationships within your scene hierarchy.

## Overview

Containers provide a powerful way to organize and structure your game scenes. When a Game Object is added to a Container, the Container becomes responsible for the rendering of it. By default, the child is removed from the Scene Display List and added to the Container's internal list [src/gameobjects/container/Container.js:25-29]().

```mermaid
classDiagram
    class GameObject {
        <<Entity>>
        +scene: Scene
        +type: string
        +willRender(camera)
    }
    class Container {
        <<Entity>>
        +list: GameObject[]
        +exclusive: boolean
        +maxSize: number
        +localTransform: TransformMatrix
        +add(child)
        +remove(child)
    }
    GameObject <|-- Container
    Container *-- "0..*" GameObject : manages
```
Sources: [src/gameobjects/container/Container.js:86-114](), [src/gameobjects/container/Container.js:159-161]()

## Container vs. Layer

While both `Container` and `Layer` group Game Objects, they serve different architectural purposes:

| Feature | Container | Layer |
|---------|-----------|-------|
| **Position/Transform** | Has `x`, `y`, `rotation`, `scale`. Children are relative to parent. | No position/size. Purely organizational. |
| **Input/Physics** | Can be enabled for input (requires hit area) and physics. | Cannot be enabled for input or physics. |
| **Nesting** | Can be nested deeply. | Top-most elements; can contain Layers but not be in Containers. |
| **Components** | Includes `Transform`, `ComputedSize`. | Only `Alpha`, `BlendMode`, `Depth`, `Mask`, `Visible`. |

Sources: [src/gameobjects/container/Container.js:86-99](), [src/gameobjects/layer/Layer.js:48-59](), [src/gameobjects/layer/Layer.js:84-93]()

## Transform Accumulation

The transform point of a Container is fixed at `0x0` in local space and cannot be changed [src/gameobjects/container/Container.js:32-34](). When a Container is rendered, it accumulates its own transform with an optional `parentMatrix` to create a `localTransform` [src/gameobjects/container/ContainerWebGLRenderer.js:42-55]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        CM["Container.localTransform"]
        PM["parentMatrix (TransformMatrix)"]
        ITRS["applyITRS()"]
        LM["loadIdentity()"]
        MULT["multiply()"]
    end

    subgraph "Logic"
        Root["Scene Root"] -->|Identity| C1["Container A"]
        C1 -->|localTransform| C2["Container B"]
        C2 -->|localTransform| S1["Sprite Child"]
    end

    PM -->|MULT| CM
    ITRS -->|Set x,y,rot,scale| CM
    LM -->|Reset| CM
```
Sources: [src/gameobjects/container/Container.js:20-20](), [src/gameobjects/container/ContainerWebGLRenderer.js:44-55](), [src/gameobjects/components/TransformMatrix.js:13-19]()

## Property Propagation

Containers propagate specific properties to their children during the render pass to ensure visual consistency:

1.  **Alpha**: The Container's alpha is multiplied by the child's alpha [src/gameobjects/container/ContainerWebGLRenderer.js:127-130]().
2.  **Scroll Factor**: The Container's scroll factor influences the child's final scroll position [src/gameobjects/container/ContainerWebGLRenderer.js:122-125]().
3.  **Blend Mode**: If a Container has a specific blend mode set, it overrides children. If set to `-1` (default), children can maintain individual blend modes [src/gameobjects/container/ContainerWebGLRenderer.js:57-65]().

Sources: [src/gameobjects/container/ContainerWebGLRenderer.js:108-130](), [src/gameobjects/container/ContainerCanvasRenderer.js:48-54]()

## Rendering Implementation

Phaser 4 uses specialized render functions for Containers depending on the active renderer.

### WebGL Renderer (`ContainerWebGLRenderer`)
The WebGL renderer iterates through the `list` of children. For each child, it:
1.  Checks `willRender(camera)` [src/gameobjects/container/ContainerWebGLRenderer.js:78-81]().
2.  Clones the `DrawingContext` if a blend mode change is required [src/gameobjects/container/ContainerWebGLRenderer.js:115-118]().
3.  Calls `child.renderWebGLStep`, passing the Container's `localTransform` as the `parentMatrix` [src/gameobjects/container/ContainerWebGLRenderer.js:133-133]().
4.  Restores the child's original alpha and scroll factor after the call to prevent permanent mutation [src/gameobjects/container/ContainerWebGLRenderer.js:137-145]().

### Canvas Renderer (`ContainerCanvasRenderer`)
The Canvas implementation follows a similar logic but interacts with the `CanvasRenderer` state:
1.  Applies the Container's mask via `mask.preRenderCanvas` if present [src/gameobjects/container/ContainerCanvasRenderer.js:60-63]().
2.  Sets the renderer's global blend mode [src/gameobjects/container/ContainerCanvasRenderer.js:53-54]().
3.  Executes `child.renderCanvas` with the accumulated `transformMatrix` [src/gameobjects/container/ContainerCanvasRenderer.js:89-89]().

Sources: [src/gameobjects/container/ContainerWebGLRenderer.js:27-153](), [src/gameobjects/container/ContainerCanvasRenderer.js:22-100]()

## Implementation Details

### TransformMatrix
The `TransformMatrix` is a 3x3 affine transformation matrix (stored as a `Float32Array`) used to encode position, rotation, scale, and skew [src/gameobjects/components/TransformMatrix.js:12-27](). Containers use this to calculate the world-space coordinates of nested children.

### Exclusive Management
The `exclusive` property (default `true`) determines if a child added to the Container is removed from the Scene's Display List. If set to `false`, the Container replicates the Game Object visually without reparenting it, though this disables input and physics for those children [src/gameobjects/container/Container.js:117-134]().

### Performance Warning
Containers introduce overhead because every child must have its transform recalculated relative to the parent hierarchy. Deep nesting (e.g., a Container inside a Container inside a Container) significantly increases the CPU cost of the render step and input hit testing [src/gameobjects/container/Container.js:61-66]().

### Data Flow for Factory and Creator
Containers are instantiated via the `GameObjectFactory` or `GameObjectCreator` plugins, which register the `container` method [src/gameobjects/container/ContainerFactory.js:31-34]().

```mermaid
sequenceDiagram
    participant Scene
    participant Factory as GameObjectFactory
    participant Container as Container (Class)
    participant List as DisplayList

    Scene->>Factory: container(x, y, children)
    Factory->>Container: new Container(scene, x, y, children)
    Container-->>Factory: instance
    Factory->>List: add(instance)
    List-->>Scene: instance
```
Sources: [src/gameobjects/container/ContainerFactory.js:31-34](), [src/gameobjects/container/Container.js:103-105]()

Sources: [src/gameobjects/container/Container.js:55-66](), [src/gameobjects/components/TransformMatrix.js:54-61]()

---

# Page: Particle Systems

# Particle Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/BuildGameObject.js
- src/gameobjects/BuildGameObjectAnimation.js
- src/gameobjects/bitmaptext/typedefs/BitmapTextConfig.js
- src/gameobjects/bitmaptext/typedefs/JSONBitmapText.js
- src/gameobjects/components/PathFollower.js
- src/gameobjects/components/ToJSON.js
- src/gameobjects/particles/EmitterColorOp.js
- src/gameobjects/particles/EmitterOp.js
- src/gameobjects/particles/GravityWell.js
- src/gameobjects/particles/Particle.js
- src/gameobjects/particles/ParticleEmitter.js
- src/gameobjects/particles/ParticleProcessor.js
- src/gameobjects/particles/index.js
- src/gameobjects/particles/typedefs/EmitZoneData.js
- src/gameobjects/particles/typedefs/EmitZoneObject.js
- src/gameobjects/particles/typedefs/ParticleClassConstructor.js
- src/gameobjects/particles/typedefs/ParticleEmitterConfig.js
- src/gameobjects/particles/typedefs/ParticleEmitterEdgeZoneConfig.js
- src/gameobjects/particles/typedefs/ParticleEmitterOps.js
- src/gameobjects/particles/typedefs/ParticleSortCallback.js
- src/gameobjects/particles/typedefs/RandomZoneSourceCallback.js
- src/gameobjects/particles/zones/DeathZone.js
- src/gameobjects/particles/zones/EdgeZone.js
- src/gameobjects/particles/zones/RandomZone.js
- src/gameobjects/pathfollower/typedefs/PathConfig.js
- src/gameobjects/pathfollower/typedefs/index.js
- src/gameobjects/rendertexture/typedefs/RenderTextureConfig.js
- src/gameobjects/rendertexture/typedefs/index.js
- src/gameobjects/sprite/SpriteCreator.js
- src/gameobjects/sprite/typedefs/SpriteConfig.js
- src/gameobjects/sprite/typedefs/index.js
- src/gameobjects/tilesprite/typedefs/TileSpriteConfig.js
- src/gameobjects/tilesprite/typedefs/index.js
- src/gameobjects/typedefs/GameObjectConfig.js

</details>



Particle systems in Phaser are powerful tools for creating various visual effects such as fire, smoke, explosions, rain, and other dynamic phenomena. This page explains the architecture, components, and usage of the particle system in Phaser.

For information about graphics rendering in general, see [Section 5: Graphics & Rendering]().

## Overview

Phaser's particle system consists of several interconnected components, with the primary ones being the `ParticleEmitter` and `Particle` classes. The emitter controls the emission, update, and rendering of multiple particles, while each particle represents a single visual element with properties like position, velocity, scale, and rotation.

```mermaid
graph TD
    subgraph "Particle System Components"
        PE["ParticleEmitter"]
        P["Particle"]
        EOp["EmitterOp"]
        EOpc["EmitterColorOp"]
        EZ["EmitZones"]
        DZ["DeathZones"]
        GW["GravityWell"]
        PP["ParticleProcessor"]
        
        PE --> P
        PE --> EOp
        PE --> EOpc
        PE --> EZ
        PE --> DZ
        PE --> PP
        PP --> GW
    end
    
    subgraph "Phaser Engine"
        GO["GameObject"]
        DL["DisplayList"]
        UL["UpdateList"]
        
        GO --> PE
        DL --> PE
        UL --> PE
    end
```

Sources: [src/gameobjects/particles/ParticleEmitter.js:108-110](), [src/gameobjects/particles/index.js:11-23]()

## ParticleEmitter

The `ParticleEmitter` is the core class of the particle system. It extends Phaser's `GameObject` class and manages the creation, updating, and rendering of particles. It maintains two lists: `alive` for active particles and `dead` for pooled particles ready for reuse [src/gameobjects/particles/ParticleEmitter.js:387-397]().

```mermaid
classDiagram
    GameObject <|-- ParticleEmitter
    ParticleEmitter *-- Particle
    ParticleEmitter *-- EmitterOp
    ParticleEmitter *-- EmitterColorOp
    ParticleEmitter *-- DeathZone
    ParticleEmitter *-- EdgeZone
    ParticleEmitter *-- RandomZone
    ParticleEmitter *-- ParticleProcessor
    ParticleProcessor <|-- GravityWell
    
    class ParticleEmitter {
        +particleClass : function
        +ops : ParticleEmitterOps
        +radial : boolean
        +frequency : number
        +emitting : boolean
        +alive : Particle[]
        +dead : Particle[]
        +emitZones : List
        +deathZones : List
        +processors : List
        +start()
        +stop()
        +explode()
        +flow()
        +update()
        +addEmitZone()
        +addDeathZone()
        +addGravityWell()
    }
    
    class Particle {
        +emitter : ParticleEmitter
        +x : number
        +y : number
        +velocityX : number
        +velocityY : number
        +accelerationX : number
        +accelerationY : number
        +angle : number
        +rotation : number
        +scaleX : number
        +scaleY : number
        +alpha : number
        +tint : number
        +life : number
        +lifeT : number
        +fire()
        +update()
        +computeVelocity()
        +kill()
    }
```

Sources: [src/gameobjects/particles/ParticleEmitter.js:108-110](), [src/gameobjects/particles/ParticleEmitter.js:338-932](), [src/gameobjects/particles/Particle.js:33-48]()

### Key Properties

- **particleClass**: The class used to create particles (defaults to `Particle`). You can extend the base class to add custom properties [src/gameobjects/particles/ParticleEmitter.js:366-372]().
- **frequency**: Time interval between particle emissions in ms. If 0, it emits one particle per update [src/gameobjects/particles/ParticleEmitter.js:529-536]().
- **emitting**: Controls whether the emitter is currently active [src/gameobjects/particles/ParticleEmitter.js:599-606]().
- **radial**: If `true`, particles emit in all directions based on `angle` and `speed` [src/gameobjects/particles/ParticleEmitter.js:633-640]().
- **gravityX/Y**: Global gravity applied to all particles in this emitter [src/gameobjects/particles/ParticleEmitter.js:499-513]().
- **maxParticles**: Maximum number of particle objects this emitter can create in its pool [src/gameobjects/particles/ParticleEmitter.js:581-588]().
- **maxAliveParticles**: Maximum number of particles that can be alive simultaneously [src/gameobjects/particles/ParticleEmitter.js:564-571]().

Sources: [src/gameobjects/particles/ParticleEmitter.js:366-640]()

### Main Methods

- **explode(count, x, y)**: Emits a specific number of particles at once, optionally at a new position [src/gameobjects/particles/ParticleEmitter.js:1174-1188]().
- **flow(frequency, count)**: Sets the emitter to emit `count` particles every `frequency` ms [src/gameobjects/particles/ParticleEmitter.js:1203-1218]().
- **setEmitZone(zoneConfig)**: Sets the zone from which particles are emitted [src/gameobjects/particles/ParticleEmitter.js:1248-1262]().
- **addGravityWell(config)**: Adds a `GravityWell` processor to the emitter [src/gameobjects/particles/ParticleEmitter.js:1330-1341]().

Sources: [src/gameobjects/particles/ParticleEmitter.js:1174-1341]()

## Particle

The `Particle` class is a lightweight object owned by an emitter. Particles are pooled and recycled for performance; when a particle's lifespan expires, it is returned to the `dead` pool [src/gameobjects/particles/Particle.js:17-24]().

### Lifecycle Methods

- **fire(x, y)**: Triggered when a particle is emitted. It resets the particle's state and calculates initial values from the emitter's `EmitterOp` settings [src/gameobjects/particles/Particle.js:428-440]().
- **update(delta, step, processors)**: Called every frame. It updates the particle's lifespan, applies `EmitterOp` updates, executes `ParticleProcessor` logic, and moves the particle [src/gameobjects/particles/Particle.js:577-600]().
- **computeVelocity(emitter, delta, step, processors)**: Internal method that calculates the new velocity and position, applying gravity and processors [src/gameobjects/particles/Particle.js:679-695]().

Sources: [src/gameobjects/particles/Particle.js:428-695]()

## EmitterOp and Property Configuration

Phaser uses `EmitterOp` to manage properties like `alpha`, `scale`, and `speed`. These can be configured as static values, arrays, callbacks, or complex interpolation objects [src/gameobjects/particles/EmitterOp.js:19-27]().

```mermaid
graph TD
    subgraph "EmitterOp Configuration Mapping"
        CFM["configFastMap (Simple)"]
        COM["configOpMap (Complex)"]
        
        CFM --> |"Direct Assignment"| PE_Props["active, blendMode, frequency, radial..."]
        COM --> |"EmitterOp Instance"| PE_Ops["alpha, scaleX, speed, lifespan..."]
    end
    
    subgraph "Data Flow"
        VAL["Config Value"] --> EOP_Set["EmitterOp.setMethods()"]
        EOP_Set --> EMIT_CB["onEmit Callback"]
        EOP_Set --> UPD_CB["onUpdate Callback"]
    end
```

Sources: [src/gameobjects/particles/ParticleEmitter.js:46-105](), [src/gameobjects/particles/EmitterOp.js:333-350]()

### Configuration Forms
- **Static**: `x: 400` [src/gameobjects/particles/ParticleEmitter.js:116-120]().
- **Random Array**: `x: [100, 200]` [src/gameobjects/particles/ParticleEmitter.js:124-128]().
- **Callback**: `x: (p, k, t, v) => v + 50` [src/gameobjects/particles/ParticleEmitter.js:132-142]().
- **Interpolation**: `{ values: [0, 100, 50], interpolation: 'bezier' }` [src/gameobjects/particles/ParticleEmitter.js:176-193]().
- **Stepped**: `{ steps: 32, start: 0, end: 576 }` [src/gameobjects/particles/ParticleEmitter.js:195-211]().

### EmitterColorOp
A specialized version of `EmitterOp` that handles color interpolation over a particle's lifetime. It decomposes hex colors into R, G, and B channels to perform smooth transitions [src/gameobjects/particles/EmitterColorOp.js:15-24](). It is automatically used when the `color` property is present in the emitter configuration [src/gameobjects/particles/EmitterColorOp.js:26-28]().

Sources: [src/gameobjects/particles/EmitterColorOp.js:123-149]()

## Emission and Death Zones

Zones provide geometric control over particle spawning and destruction.

### Emit Zones
- **EdgeZone**: Places particles sequentially or randomly along the edges of a shape (Circle, Rectangle, Path, etc.) [src/gameobjects/particles/zones/EdgeZone.js:10-24](). It uses a source object with a `getPoints` method [src/gameobjects/particles/zones/EdgeZone.js:31]().
- **RandomZone**: Places particles at random locations within the interior of a shape [src/gameobjects/particles/zones/RandomZone.js:10-19]().

### Death Zones
A `DeathZone` kills a particle if it enters (or leaves) a specific geometric area [src/gameobjects/particles/zones/DeathZone.js:10-17]().
- **killOnEnter**: If `true`, the particle is killed when `source.contains(x, y)` is true [src/gameobjects/particles/zones/DeathZone.js:63-69]().

Sources: [src/gameobjects/particles/zones/EdgeZone.js:38-42](), [src/gameobjects/particles/zones/DeathZone.js:26-31]()

## Particle Processors

`ParticleProcessor` is a base class for components that manipulate particles during the update loop [src/gameobjects/particles/ParticleProcessor.js:10-17]().

### GravityWell
The `GravityWell` simulates Newtonian gravity. It applies a force inversely proportional to the square of the distance between the particle and the well's coordinates [src/gameobjects/particles/GravityWell.js:13-19]().
- **power**: The strength of the attraction (positive) or repulsion (negative) [src/gameobjects/particles/GravityWell.js:160-162]().
- **epsilon**: A distance threshold to prevent extreme or infinite force when a particle is very close to the well [src/gameobjects/particles/GravityWell.js:133-139]().

Sources: [src/gameobjects/particles/GravityWell.js:108-130]()

## PathFollower

The `PathFollower` component provides methods for making a Game Object follow a `Phaser.Curves.Path` at a configurable speed [src/gameobjects/components/PathFollower.js:14-17](). It uses an internal Tween to animate progress along the path and can optionally rotate the object to face the direction of travel [src/gameobjects/components/PathFollower.js:15-16]().

- **setPath**: Assigns a path and optional configuration to the follower [src/gameobjects/components/PathFollower.js:126-145]().
- **startFollow**: Begins the animation along the path using the `pathTween` [src/gameobjects/components/PathFollower.js:197-230]().

Sources: [src/gameobjects/components/PathFollower.js:23-230]()

## Summary Table: ParticleEmitter Configuration

| Property | Type | Description |
| :--- | :--- | :--- |
| `active` | boolean | If false, the emitter does not update or render [src/gameobjects/particles/typedefs/ParticleEmitterConfig.js:5](). |
| `emitting` | boolean | If false, the emitter stops spawning new particles [src/gameobjects/particles/typedefs/ParticleEmitterConfig.js:23](). |
| `frequency` | number | Delay between emissions. -1 for "explode" mode [src/gameobjects/particles/typedefs/ParticleEmitterConfig.js:17](). |
| `lifespan` | EmitterOp | Duration in ms before a particle is recycled [src/gameobjects/particles/typedefs/ParticleEmitterConfig.js:37](). |
| `color` | number[] | Array of hex colors to interpolate through [src/gameobjects/particles/typedefs/ParticleEmitterConfig.js:51](). |
| `blendMode` | string/int | WebGL/Canvas blend mode for rendering [src/gameobjects/particles/typedefs/ParticleEmitterConfig.js:6](). |

Sources: [src/gameobjects/particles/typedefs/ParticleEmitterConfig.js:2-70]()

---

# Page: Nine Slice

# Nine Slice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/nineslice/NineSlice.js
- src/gameobjects/nineslice/NineSliceCreator.js
- src/gameobjects/nineslice/NineSliceFactory.js
- src/gameobjects/nineslice/NineSliceRender.js
- src/gameobjects/nineslice/NineSliceWebGLRenderer.js
- src/gameobjects/nineslice/typedefs/NineSliceConfig.js
- src/gameobjects/nineslice/typedefs/index.js
- src/gameobjects/rope/Rope.js
- src/gameobjects/rope/RopeCanvasRenderer.js
- src/gameobjects/rope/RopeCreator.js
- src/gameobjects/rope/RopeFactory.js
- src/gameobjects/rope/RopeRender.js
- src/gameobjects/rope/RopeWebGLRenderer.js
- src/gameobjects/video/VideoCanvasRenderer.js
- src/gameobjects/video/VideoCreator.js
- src/gameobjects/video/VideoFactory.js
- src/gameobjects/video/VideoRender.js
- src/gameobjects/video/VideoWebGLRenderer.js

</details>



The Nine Slice Game Object allows you to display a texture-based object that can be stretched both horizontally and vertically while retaining fixed-sized corners. This is particularly useful for creating UI elements like buttons, panels, or dialogs that need to resize based on content without distorting the visual style.

## Overview

A Nine Slice (also known as 9-slice, 9-patch, or scale-9) is a technique that divides a texture into nine regions. When the object is resized, each region scales differently:

- The four corners remain unscaled.
- The top and bottom edges stretch horizontally only.
- The left and right edges stretch vertically only.
- The center stretches both horizontally and vertically.

This allows for creating flexible UI components that maintain their visual integrity at any size.

```mermaid
flowchart TB
    subgraph "Nine Slice Concept"
    A["1: Top-Left\n(fixed)"] --- B["2: Top\n(stretches horizontally)"] --- C["3: Top-Right\n(fixed)"]
    A --- D["4: Left\n(stretches vertically)"] --- G["7: Bottom-Left\n(fixed)"]
    D --- E["5: Center\n(stretches both)"] --- F["6: Right\n(stretches vertically)"]
    G --- H["8: Bottom\n(stretches horizontally)"] --- I["9: Bottom-Right\n(fixed)"]
    C --- F --- I
    B --- E --- H
    end
```

Sources: [src/gameobjects/nineslice/NineSlice.js:15-47]()

## Creating a Nine Slice

You can create a `NineSlice` Game Object through the `GameObjectFactory` or the `GameObjectCreator`.

```javascript
// Using the Factory (adds to Scene automatically)
// Format: this.add.nineslice(x, y, texture, frame, width, height, leftWidth, rightWidth, topHeight, bottomHeight)
const panel = this.add.nineslice(400, 300, 'panel', null, 300, 200, 20, 20, 20, 20);

// Using the Creator (returns instance)
const panel2 = this.make.nineslice({
    x: 400,
    y: 300,
    key: 'panel',
    width: 300,
    height: 200,
    leftWidth: 20,
    rightWidth: 20,
    topHeight: 20,
    bottomHeight: 20
});
```

The `NineSliceConfig` typedef defines the configuration object used by the creator [src/gameobjects/nineslice/typedefs/NineSliceConfig.js:2-16]().

Sources: [src/gameobjects/nineslice/NineSliceFactory.js:101-104](), [src/gameobjects/nineslice/NineSliceCreator.js:26-52]()

## Nine Slice Structure

The structure of a `NineSlice` divides the texture into 9 distinct regions as illustrated:

```mermaid
graph TD
    subgraph "Nine Slice Structure"
    direction LR
        A["leftWidth (A)"] --- B["rightWidth (B)"]
        C["topHeight (C)"] --- D["bottomHeight (D)"]
        
        subgraph "Texture Regions"
            direction TB
            R1["1"] --- R2["2"] --- R3["3"]
            R4["4"] --- R5["5"] --- R6["6"]
            R7["7"] --- R8["8"] --- R9["9"]
        end
    end

    classDef columnLabel fill:none,stroke:none
    classDef rowLabel fill:none,stroke:none
    class A,B columnLabel
    class C,D rowLabel
```

When changing this object's width and/or height:
- Regions 1, 3, 7, and 9 (corners) remain unscaled [src/gameobjects/nineslice/NineSlice.js:43-43]().
- Regions 2 and 8 (horizontal edges) stretch horizontally only [src/gameobjects/nineslice/NineSlice.js:44-44]().
- Regions 4 and 6 (vertical edges) stretch vertically only [src/gameobjects/nineslice/NineSlice.js:45-45]().
- Region 5 (center) stretches both horizontally and vertically [src/gameobjects/nineslice/NineSlice.js:46-46]().

Sources: [src/gameobjects/nineslice/NineSlice.js:25-47]()

## Three Slice Variant

You can also create a 3-slice version that only stretches horizontally. This is triggered by providing only `leftWidth` and `rightWidth` while leaving `topHeight` and `bottomHeight` as zero or undefined [src/gameobjects/nineslice/NineSlice.js:69-71]().

When changing this object's width:
- Regions 1 and 3 (sides) remain unscaled [src/gameobjects/nineslice/NineSlice.js:64-64]().
- Region 2 (center) stretches horizontally [src/gameobjects/nineslice/NineSlice.js:65-65]().
- The height is fixed to the height of the texture frame and cannot be changed [src/gameobjects/nineslice/NineSlice.js:62-62]().

Sources: [src/gameobjects/nineslice/NineSlice.js:48-71]()

## Tiling Support

The `NineSlice` object supports tiling instead of stretching for its scalable regions via the `tileX` and `tileY` parameters [src/gameobjects/nineslice/NineSlice.js:122-123]().

- **tileX**: Scalable horizontal regions (2, 5, 8) are repeated.
- **tileY**: Scalable vertical regions (4, 5, 6) are repeated.

Each tile is slightly stretched so that a whole number of tiles fit the area, minimizing distortion compared to pure stretching [src/gameobjects/nineslice/NineSlice.js:122-123]().

Sources: [src/gameobjects/nineslice/NineSlice.js:122-123]()

## Rope Game Object

The `Rope` Game Object is a related entity that renders a texture stretched along a series of vertices (a strip).

- **Purpose**: Ideal for flags, banners, cloth, or wavy surfaces [src/gameobjects/rope/Rope.js:22-25]().
- **Vertices**: Unlike a Sprite, it can have many vertices arranged in a horizontal or vertical strip [src/gameobjects/rope/Rope.js:27-29]().
- **Animation**: Supports `AnimationState` via the `anims` property [src/gameobjects/rope/Rope.js:105]().
- **Rendering**: Uses `batchStrip` in the WebGL renderer [src/gameobjects/rope/RopeWebGLRenderer.js:53-66]().

Sources: [src/gameobjects/rope/Rope.js:17-40](), [src/gameobjects/rope/RopeWebGLRenderer.js:53-66]()

## Technical Implementation

### Data Flow and Rendering

The `NineSlice` object manages a collection of vertices that define the 9 (or 3) quads.

```mermaid
flowchart LR
    subgraph "NineSlice System Entities"
    NS["NineSlice Class"] -- "uses" --> NSR["NineSliceRender Mixin"]
    NSR -- "calls" --> NSWR["NineSliceWebGLRenderer"]
    NSWR -- "accesses" --> NSV["NineSliceVertex"]
    NSWR -- "submits to" --> BH["BatchHandler (Quad)"]
    end

    subgraph "Code Locations"
    NSC["src/gameobjects/nineslice/NineSlice.js"]
    NSRC["src/gameobjects/nineslice/NineSliceRender.js"]
    NSWRC["src/gameobjects/nineslice/NineSliceWebGLRenderer.js"]
    NSVC["src/gameobjects/nineslice/NineSliceVertex.js"]
    end
```

The `NineSliceWebGLRenderer` iterates through the vertices of the object [src/gameobjects/nineslice/NineSliceWebGLRenderer.js:49](). It takes pairs of vertices (top-left and bottom-right of each slice) and calculates a transformed quad using the `calcMatrix` [src/gameobjects/nineslice/NineSliceWebGLRenderer.js:53-59](). These quads are then submitted to the `BatchHandler` for rendering [src/gameobjects/nineslice/NineSliceWebGLRenderer.js:61-83]().

### Rope Implementation Details

The `Rope` object functions by mapping a texture across a series of user-defined points.

```mermaid
flowchart TD
    subgraph "Rope Entity Flow"
    R["Rope Game Object"] -- "points" --> RWR["RopeWebGLRenderer"]
    RWR -- "calls updateVertices if dirty" --> R
    RWR -- "extracts" --> GLT["glTexture"]
    RWR -- "calls batchStrip" --> BH["BatchHandler (Strip)"]
    end

    subgraph "Key Rope Properties"
    P["points: Vector2Like[]"]
    V["vertices: Float32Array"]
    U["uv: Float32Array"]
    C["colors: Uint32Array"]
    end

    R --- P
    R --- V
    R --- U
    R --- C
```

Sources: [src/gameobjects/rope/Rope.js:108-165](), [src/gameobjects/rope/RopeWebGLRenderer.js:28-67]()

### Integration with Texture Packer

`NineSlice` can automatically populate its slice values if they are defined in Texture Packer 7.1.0+ and exported in the atlas JSON [src/gameobjects/nineslice/NineSlice.js:84-88]().

### Constraints
- **Minimum Size**: The minimum width is `leftWidth + rightWidth`. The minimum height is `topHeight + bottomHeight` [src/gameobjects/nineslice/NineSlice.js:73-75]().
- **Trimming**: Does not support trimmed textures from Texture Packer, as trimming interferes with UV stretching [src/gameobjects/nineslice/NineSlice.js:90-91]().
- **Renderer**: The `NineSlice` object is WebGL only [src/gameobjects/nineslice/NineSliceFactory.js:78-81]().

Sources: [src/gameobjects/nineslice/NineSlice.js:73-91](), [src/gameobjects/nineslice/NineSliceWebGLRenderer.js:26-84](), [src/gameobjects/nineslice/NineSliceFactory.js:78-81]()

## Key Components

The `NineSlice` class mixes in several core components to provide standard Game Object functionality:

- `AlphaSingle`: Single alpha value for the whole object [src/gameobjects/nineslice/NineSlice.js:130]().
- `Texture`: Management of the source texture and frame [src/gameobjects/nineslice/NineSlice.js:138]().
- `Transform`: Position, scale, and rotation [src/gameobjects/nineslice/NineSlice.js:139]().
- `RenderNodes`: Integration with the v4 render graph [src/gameobjects/nineslice/NineSlice.js:136]().

Sources: [src/gameobjects/nineslice/NineSlice.js:129-142]()

---

# Page: Render Texture

# Render Texture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/bitmaptext/dynamic/DynamicBitmapTextCreator.js
- src/gameobjects/bitmaptext/static/BitmapTextCreator.js
- src/gameobjects/blitter/BlitterCreator.js
- src/gameobjects/container/ContainerCreator.js
- src/gameobjects/graphics/GraphicsCreator.js
- src/gameobjects/image/ImageCreator.js
- src/gameobjects/rendertexture/RenderTexture.js
- src/gameobjects/rendertexture/RenderTextureCanvasRenderer.js
- src/gameobjects/rendertexture/RenderTextureCreator.js
- src/gameobjects/rendertexture/RenderTextureFactory.js
- src/gameobjects/rendertexture/RenderTextureRender.js
- src/gameobjects/rendertexture/RenderTextureRenderModes.js
- src/gameobjects/rendertexture/RenderTextureWebGLRenderer.js
- src/gameobjects/tilesprite/TileSpriteCreator.js
- src/gameobjects/tilesprite/TileSpriteWebGLRenderer.js
- src/renderer/webgl/DrawingContext.js
- src/renderer/webgl/renderNodes/DynamicTextureHandler.js
- src/renderer/webgl/typedefs/WebGLGlobalParameters.js
- src/renderer/webgl/wrappers/WebGLBufferWrapper.js
- src/renderer/webgl/wrappers/WebGLFramebufferWrapper.js
- src/renderer/webgl/wrappers/WebGLGlobalWrapper.js
- src/renderer/webgl/wrappers/WebGLProgramWrapper.js
- src/renderer/webgl/wrappers/WebGLTextureUnitsWrapper.js
- src/renderer/webgl/wrappers/WebGLTextureWrapper.js
- src/renderer/webgl/wrappers/WebGLVAOWrapper.js
- src/textures/DynamicTexture.js
- src/textures/DynamicTextureCommands.js
- src/textures/typedefs/CaptureConfig.js

</details>



A Render Texture is a special type of Game Object in Phaser that allows you to draw other game objects, textures, and frames directly onto a dynamic texture. In Phaser v4, the Render Texture acts as a high-level wrapper around a `DynamicTexture`, providing a way to generate and display runtime graphics efficiently without expensive GPU uploads on every change [src/gameobjects/rendertexture/RenderTexture.js:13-32]().

## Overview

Render Textures combine two powerful components:
1.  **Dynamic Texture**: A special texture class that manages the underlying WebGL Framebuffer or Canvas element [src/textures/DynamicTexture.js:21-30]().
2.  **Image Game Object**: The `RenderTexture` class extends `Image`, allowing it to be positioned, scaled, and transformed within the Scene like any other visual object [src/gameobjects/rendertexture/RenderTexture.js:75-77]().

### Code Entity Relationship
The following diagram illustrates how the Render Texture system bridges the high-level Game Object API with the low-level Texture and Rendering systems.

Title: Render Texture Architecture
```mermaid
graph TD
    subgraph "Game Object Space"
        RT["RenderTexture"]
        RT_Render["RenderTextureRender Mixin"]
        IMG["Image"]
    end

    subgraph "Texture System"
        DT["DynamicTexture"]
        DTC["DynamicTextureCommands"]
        CB["commandBuffer (Array)"]
    end

    subgraph "Render Pipeline"
        DTH["DynamicTextureHandler (RenderNode)"]
        DC["DrawingContext"]
        FBW["WebGLFramebufferWrapper"]
    end

    RT -- "extends" --> IMG
    RT -- "proxies to" --> DT
    RT -- "mixins" --> RT_Render
    DT -- "stores" --> CB
    CB -- "referenced by" --> DTC
    RT -- "uses" --> DC
    DC -- "owns" --> FBW
    DTH -- "executes" --> CB
```
Sources: [src/gameobjects/rendertexture/RenderTexture.js:75-81](), [src/textures/DynamicTexture.js:143-143](), [src/renderer/webgl/renderNodes/DynamicTextureHandler.js:36-51](), [src/renderer/webgl/DrawingContext.js:136-154]()

## Render Texture vs. Dynamic Texture

Since Phaser 3.60, the core drawing functionality resides in the `DynamicTexture` class. The choice between them depends on the intended use case:

| Feature | **Render Texture** | **Dynamic Texture** |
|:---|:---|:---|
| **Primary Role** | A Game Object for Scene display. | A global asset for texture management. |
| **Storage** | Scene-specific by default. | Stored in the global `TextureManager`. |
| **Visibility** | Directly visible in the Scene. | Must be applied to a Sprite/Image to be seen. |
| **Use Case** | Single-object dynamic displays (e.g., a canvas). | Shared textures, masks, or shader inputs. |

Sources: [src/gameobjects/rendertexture/RenderTexture.js:34-43]()

## Command Buffer and Deferred Rendering

Phaser v4 utilizes a **Command Buffer** system for `DynamicTexture`. When you call methods like `draw`, `fill`, or `erase`, Phaser does not execute the draw call immediately. Instead, it pushes a command and its arguments into an internal array [src/textures/DynamicTexture.js:143-143]().

The `commandBuffer` is flushed by the `DynamicTextureHandler` render node, which iterates through the recorded commands and executes them against the texture's WebGL framebuffer [src/renderer/webgl/renderNodes/DynamicTextureHandler.js:13-27]().

### Render Modes
The `renderMode` property controls this behavior [src/gameobjects/rendertexture/RenderTexture.js:135-140]():
*   **`render`**: Draws the current contents of the texture to each frame [src/gameobjects/rendertexture/RenderTexture.js:129-129]().
*   **`redraw`**: Calls `render()` and redraws the texture every frame, but does not render itself [src/gameobjects/rendertexture/RenderTexture.js:130-132]().
*   **`all`**: Calls `render()` then draws the texture to the frame [src/gameobjects/rendertexture/RenderTexture.js:133-133]().

The `RenderTextureWebGLRenderer` uses these flags to determine whether to trigger the `render()` logic (flushing the command buffer) and whether to proceed with the standard `ImageWebGLRenderer` call [src/gameobjects/rendertexture/RenderTextureWebGLRenderer.js:32-52]().

Sources: [src/gameobjects/rendertexture/RenderTexture.js:135-140](), [src/renderer/webgl/renderNodes/DynamicTextureHandler.js:68-116](), [src/gameobjects/rendertexture/RenderTextureWebGLRenderer.js:24-54]()

## Drawing Operations

The `RenderTexture` provides a comprehensive API for manipulating pixels. Most of these methods are proxied to the underlying `DynamicTexture`.

### Draw and Batching
*   **`draw(entries, x, y, alpha, tint)`**: Draws Game Objects, Textures, or Frames to the Render Texture [src/gameobjects/rendertexture/RenderTextureRender.js:352-358]().
*   **`stamp(key, frame, x, y, alpha, tint, ...)`**: A high-performance way to draw many frames with specific transforms (rotation, scale) using the `TextureManager.resetStamp` utility [src/renderer/webgl/renderNodes/DynamicTextureHandler.js:163-178]().
*   **Batching**: Using `beginDraw()`, `batchDraw()`, and `endDraw()` allows for optimized drawing by grouping operations [src/gameobjects/rendertexture/RenderTextureRender.js:524-545]().

### Erase and Fill
*   **`fill(color, x, y, width, height)`**: Fills a rectangular region with a solid color. In WebGL, this uses the `fillRectNode` within the `DynamicTextureHandler` [src/renderer/webgl/renderNodes/DynamicTextureHandler.js:143-161]().
*   **`erase(entries, x, y)`**: Sets the internal `eraseMode` to true, which changes how subsequent draw commands are handled by the renderer to "cut out" pixels using specific blend modes [src/renderer/webgl/renderNodes/DynamicTextureHandler.js:208-223]().

### Internal Camera
Each Render Texture contains its own `Camera` [src/gameobjects/rendertexture/RenderTexture.js:113-113](). This camera only impacts the placement of Game Objects drawn to the texture. It can be scrolled, zoomed, and rotated independently of the Scene's main camera [src/gameobjects/rendertexture/RenderTexture.js:100-112]().

## Technical Implementation

### WebGL Architecture
In WebGL mode, the `DynamicTexture` manages a `DrawingContext` which contains a `WebGLFramebufferWrapper` [src/renderer/webgl/DrawingContext.js:136-143](). This wrapper manages the `WebGLTexture` and its attachments (color, depth, stencil) [src/renderer/webgl/wrappers/WebGLFramebufferWrapper.js:46-49]().

Title: Render Loop Flow
```mermaid
sequenceDiagram
    participant RT as RenderTexture
    participant DT as DynamicTexture
    participant DTH as DynamicTextureHandler
    participant DC as DrawingContext
    participant GL as WebGLRenderer

    Note over RT, DT: User calls draw()
    RT->>DT: draw(sprite)
    DT->>DT: commandBuffer.push(STAMP)
    
    Note over DTH, GL: Render Node Step
    DTH->>DTH: run(dynamicTexture)
    DTH->>DC: use()
    DC->>GL: setFramebuffer(fbw)
    loop for each command in commandBuffer
        DTH->>DTH: process STAMP/FILL/CLEAR/ERASE
        DTH->>GL: drawArrays/drawElements via Submitter
    end
    DTH->>DT: clear commandBuffer (if not preserved)
```
Sources: [src/renderer/webgl/renderNodes/DynamicTextureHandler.js:68-116](), [src/renderer/webgl/DrawingContext.js:136-143](), [src/textures/DynamicTexture.js:143-143]()

### Limitations
*   **Anti-aliasing**: Under WebGL1, Framebuffers cannot be anti-aliased. Shapes or Graphics drawn directly to a Render Texture may appear aliased [src/gameobjects/rendertexture/RenderTexture.js:45-48]().
*   **Context Loss**: If the WebGL context is lost, the contents are destroyed. Redrawing must be handled via the `restorewebgl` event [src/gameobjects/rendertexture/RenderTexture.js:57-61]().
*   **Mipmaps**: Mipmap regeneration is expensive and disabled by default. It requires the `mipmapRegeneration` render config option [src/gameobjects/rendertexture/RenderTexture.js:50-55]().

Sources: [src/gameobjects/rendertexture/RenderTexture.js:45-61](), [src/renderer/webgl/wrappers/WebGLTextureWrapper.js:12-19]()

---

# Page: Text and BitmapText

# Text and BitmapText

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/bitmaptext/GetBitmapTextSize.js
- src/gameobjects/bitmaptext/ParseFromAtlas.js
- src/gameobjects/bitmaptext/ParseRetroFont.js
- src/gameobjects/bitmaptext/ParseXMLBitmapFont.js
- src/gameobjects/bitmaptext/RetroFont.js
- src/gameobjects/bitmaptext/const.js
- src/gameobjects/bitmaptext/dynamic/DynamicBitmapText.js
- src/gameobjects/bitmaptext/static/BitmapText.js
- src/gameobjects/bitmaptext/typedefs/BitmapFontCharacterData.js
- src/gameobjects/bitmaptext/typedefs/BitmapFontData.js
- src/gameobjects/pathfollower/PathFollower.js
- src/gameobjects/pathfollower/PathFollowerFactory.js
- src/gameobjects/text/GetTextSize.js
- src/gameobjects/text/MeasureText.js
- src/gameobjects/text/TextStyle.js
- src/gameobjects/text/typedefs/TextMetrics.js
- src/gameobjects/text/typedefs/TextPadding.js
- src/gameobjects/text/typedefs/TextShadow.js
- src/gameobjects/text/typedefs/TextStyle.js
- src/gameobjects/text/typedefs/TextWordWrap.js
- src/gameobjects/text/typedefs/index.js
- src/input/InputPluginCache.js
- src/physics/arcade/components/OverlapCirc.js
- src/physics/arcade/components/OverlapRect.js
- src/physics/arcade/components/Pushable.js
- src/physics/arcade/components/index.js
- src/physics/index.js
- src/physics/matter-js/PhysicsJSONParser.js
- src/physics/matter-js/index.js
- src/physics/matter-js/poly-decomp/index.js

</details>



This page details how Phaser renders text using two primary Game Objects: `Text` and `BitmapText`. It covers their respective features, underlying mechanisms, and how to configure them for various use cases, including styling, word wrapping, and font parsing.

## Text Game Object

The `Text` Game Object provides a flexible way to display text using the browser's Canvas API. It creates an internal hidden Canvas element, renders text to it using `CanvasRenderingContext2D.fillText()`, and then uses this canvas as a texture for rendering in the game. This approach allows `Text` objects to leverage all standard Canvas text features, such as gradient fills, strokes, and shadows.

A key characteristic of `Text` objects is their dynamic nature. Any change to the text content or style requires re-rendering the internal canvas and re-uploading the texture to the GPU (in WebGL mode). This can be a performance-intensive operation, especially with frequent updates or many `Text` objects. For static or frequently updated text, `BitmapText` is a more performant alternative.

### Text Style

The appearance of a `Text` object is controlled by its `TextStyle` [src/gameobjects/text/TextStyle.js:59]() instance, accessible via the `Text.style` property. The `TextStyle` class manages various properties that influence how the text is rendered.

The `TextStyle` constructor [src/gameobjects/text/TextStyle.js:63-64]() takes a `Text` object and a style configuration object. It initializes properties like `fontFamily`, `fontSize`, `fontStyle`, `backgroundColor`, `color`, `stroke`, `strokeThickness`, and various shadow properties.

The `propertyMap` [src/gameobjects/text/TextStyle.js:14-41]() defines the mapping between configuration keys and the internal properties, along with their default values.

| Property | Role | Default |
|---|---|---|
| `fontFamily` | Font family name | 'Courier' [src/gameobjects/text/TextStyle.js:15]() |
| `fontSize` | Font size with units | '16px' [src/gameobjects/text/TextStyle.js:16]() |
| `color` | Fill color | '#fff' [src/gameobjects/text/TextStyle.js:19]() |
| `stroke` | Stroke color | '#fff' [src/gameobjects/text/TextStyle.js:20]() |
| `strokeThickness` | Thickness of stroke | 0 [src/gameobjects/text/TextStyle.js:21]() |
| `align` | Horizontal alignment | 'left' [src/gameobjects/text/TextStyle.js:28]() |
| `resolution` | Rendering resolution | 0 (Auto) [src/gameobjects/text/TextStyle.js:32]() |

#### Word Wrap

`Text` objects support word wrapping, which can be configured via the `wordWrap` properties within the `TextStyle` [src/gameobjects/text/TextStyle.js:37-40]().

- `wordWrapWidth`: Specifies the maximum width for a line before wrapping [src/gameobjects/text/TextStyle.js:37]().
- `wordWrapCallback`: A custom function to handle word wrapping logic [src/gameobjects/text/TextStyle.js:38]().
- `wordWrapUseAdvanced`: A boolean indicating whether to use advanced word wrapping [src/gameobjects/text/TextStyle.js:40]().

#### Measuring Text

The `MeasureText` module [src/gameobjects/text/MeasureText.js]() provides utilities for calculating text dimensions. The `MeasureText()` function [src/gameobjects/text/MeasureText.js:19]() takes a `TextStyle` object and determines the ascent, descent, and font size. It uses the `actualBoundingBox` API where available [src/gameobjects/text/MeasureText.js:28-39](), falling back to pixel-scanning on a temporary canvas for older environments [src/gameobjects/text/MeasureText.js:88-137]().

The `GetTextSize` function [src/gameobjects/text/GetTextSize.js:19]() calculates the rendered dimensions of a Text object, accounting for `lineSpacing`, `letterSpacing`, and `maxLines` [src/gameobjects/text/GetTextSize.js:29-81]().

```mermaid
graph TD
    A["Text GameObject"] --> B{"Update Trigger"};
    B -- "setText() / setStyle()" --> C["Internal Canvas Sync"];
    C --> D["TextStyle.syncFont()"];
    D --> E["MeasureText()"];
    E --> F["Re-draw Canvas Content"];
    F --> G["Update Texture Source"];

    subgraph "TextStyle Configuration"
        H["TextStyle Object"] --> H1["fontFamily"]
        H --> H2["fontSize"]
        H --> H3["color"]
        H --> H4["stroke"]
    end

    subgraph "Size Calculation"
        I["GetTextSize()"] --> J["context.measureText()"];
        J --> K["Apply letterSpacing"];
        K --> L["Apply lineSpacing"];
    end

    A --- H;
    A --- I;
```
**Text Game Object Implementation Space**
Sources: [src/gameobjects/text/TextStyle.js:14-41](), [src/gameobjects/text/MeasureText.js:19-39](), [src/gameobjects/text/GetTextSize.js:19-81]()

## BitmapText Game Object

`BitmapText` objects [src/gameobjects/bitmaptext/static/BitmapText.js:70]() offer a performance-optimized way to render text. Instead of rendering to a canvas, `BitmapText` uses a pre-rendered texture atlas (bitmap font) and an accompanying XML or JSON file. Each character is rendered as a quad from this atlas.

### Static BitmapText

The `BitmapText` class extends `GameObject` and mixes in standard components like `Alpha`, `Tint`, and `Transform` [src/gameobjects/bitmaptext/static/BitmapText.js:72-89]().

The constructor [src/gameobjects/bitmaptext/static/BitmapText.js:93]() initializes the `font` key and retrieves the `fontData` from the scene's bitmap font cache [src/gameobjects/bitmaptext/static/BitmapText.js:111-126](). It also sets up internal properties for `_fontSize`, `_letterSpacing`, and `_lineSpacing` [src/gameobjects/bitmaptext/static/BitmapText.js:146-170]().

### Dynamic BitmapText

`DynamicBitmapText` [src/gameobjects/bitmaptext/dynamic/DynamicBitmapText.js:54]() extends `BitmapText` and adds the ability to manipulate individual characters during the render pass via a callback. This allows for effects like jiggling text.

The class introduces a `displayCallback` [src/gameobjects/bitmaptext/dynamic/DynamicBitmapText.js:117](). This callback is invoked for each character, receiving a `callbackData` object [src/gameobjects/bitmaptext/dynamic/DynamicBitmapText.js:131-147]() that contains information about the character's `x`, `y`, `scale`, `rotation`, and `tint`.

### Bitmap Font Parsing

Phaser supports multiple ways to parse font data:

- **ParseXMLBitmapFont**: Parses XML data [src/gameobjects/bitmaptext/ParseXMLBitmapFont.js:39](). It extracts `lineHeight` [src/gameobjects/bitmaptext/ParseXMLBitmapFont.js:56]() and iterates through `<char>` nodes to build a map of glyphs with UV coordinates [src/gameobjects/bitmaptext/ParseXMLBitmapFont.js:69-115]().
- **ParseFromAtlas**: Used when the bitmap font texture and XML are part of a larger texture atlas [src/gameobjects/bitmaptext/ParseFromAtlas.js:28]().
- **RetroFont**: Generates `BitmapFontData` from a fixed-width character grid image [src/gameobjects/bitmaptext/ParseRetroFont.js:29](). It calculates UVs based on `charsPerRow`, `spacing`, and `offset` [src/gameobjects/bitmaptext/ParseRetroFont.js:52-123]().

### GetBitmapTextSize

The `GetBitmapTextSize()` function [src/gameobjects/bitmaptext/GetBitmapTextSize.js:28]() calculates the full bounds of a `BitmapText` object. It handles word wrapping by scanning for breaches of `maxWidth` and inserting carriage returns [src/gameobjects/bitmaptext/GetBitmapTextSize.js:129-185](). It returns an object containing local and global dimensions, line lengths, and character positions [src/gameobjects/bitmaptext/GetBitmapTextSize.js:34-60]().

```mermaid
graph TD
    A["BitmapText"] --> B["fontData"];
    B --> C["ParseXMLBitmapFont()"];
    B --> D["ParseRetroFont()"];
    
    subgraph "Character Mapping"
        C --> C1["chars[charCode]"];
        C1 --> C2["xAdvance / xOffset / yOffset"];
        C1 --> C3["u0, v0, u1, v1 (UVs)"];
    end

    subgraph "Dynamic Effects"
        E["DynamicBitmapText"] --> F["displayCallback"];
        F --> G["callbackData"];
        G --> H["Modify per-glyph Transform/Tint"];
    end

    subgraph "Bounds Calculation"
        I["GetBitmapTextSize()"] --> J["measureTextWidth()"];
        J --> K["Calculate wrapping"];
        K --> L["Output local/global bounds"];
    end

    A --- E;
    A --- I;
```
**BitmapText System Architecture**
Sources: [src/gameobjects/bitmaptext/static/BitmapText.js:126](), [src/gameobjects/bitmaptext/ParseXMLBitmapFont.js:92-109](), [src/gameobjects/bitmaptext/ParseRetroFont.js:73-109](), [src/gameobjects/bitmaptext/dynamic/DynamicBitmapText.js:131-147](), [src/gameobjects/bitmaptext/GetBitmapTextSize.js:28-60]()

---

# Page: Shapes and Graphics

# Shapes and Graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/shape/FillPathWebGL.js
- src/gameobjects/shape/FillStyleCanvas.js
- src/gameobjects/shape/LineStyleCanvas.js
- src/gameobjects/shape/Shape.js
- src/gameobjects/shape/StrokePathWebGL.js
- src/gameobjects/shape/arc/Arc.js
- src/gameobjects/shape/arc/ArcCanvasRenderer.js
- src/gameobjects/shape/arc/ArcFactory.js
- src/gameobjects/shape/arc/ArcWebGLRenderer.js
- src/gameobjects/shape/curve/Curve.js
- src/gameobjects/shape/curve/CurveCanvasRenderer.js
- src/gameobjects/shape/curve/CurveFactory.js
- src/gameobjects/shape/curve/CurveWebGLRenderer.js
- src/gameobjects/shape/ellipse/Ellipse.js
- src/gameobjects/shape/ellipse/EllipseCanvasRenderer.js
- src/gameobjects/shape/ellipse/EllipseFactory.js
- src/gameobjects/shape/ellipse/EllipseWebGLRenderer.js
- src/gameobjects/shape/grid/GridCanvasRenderer.js
- src/gameobjects/shape/grid/GridWebGLRenderer.js
- src/gameobjects/shape/isobox/IsoBox.js
- src/gameobjects/shape/isobox/IsoBoxCanvasRenderer.js
- src/gameobjects/shape/isobox/IsoBoxWebGLRenderer.js
- src/gameobjects/shape/isotriangle/IsoTriangle.js
- src/gameobjects/shape/isotriangle/IsoTriangleCanvasRenderer.js
- src/gameobjects/shape/isotriangle/IsoTriangleWebGLRenderer.js
- src/gameobjects/shape/line/Line.js
- src/gameobjects/shape/line/LineCanvasRenderer.js
- src/gameobjects/shape/line/LineFactory.js
- src/gameobjects/shape/line/LineWebGLRenderer.js
- src/gameobjects/shape/polygon/Polygon.js
- src/gameobjects/shape/polygon/PolygonCanvasRenderer.js
- src/gameobjects/shape/polygon/PolygonFactory.js
- src/gameobjects/shape/polygon/PolygonWebGLRenderer.js
- src/gameobjects/shape/rectangle/Rectangle.js
- src/gameobjects/shape/rectangle/RectangleCanvasRenderer.js
- src/gameobjects/shape/rectangle/RectangleWebGLRenderer.js
- src/gameobjects/shape/star/Star.js
- src/gameobjects/shape/star/StarCanvasRenderer.js
- src/gameobjects/shape/star/StarWebGLRenderer.js
- src/gameobjects/shape/triangle/Triangle.js
- src/gameobjects/shape/triangle/TriangleCanvasRenderer.js
- src/gameobjects/shape/triangle/TriangleFactory.js
- src/gameobjects/shape/triangle/TriangleWebGLRenderer.js

</details>



The Shapes and Graphics system in Phaser provides two distinct ways to render primitive geometry: the **Graphics** object, which acts as a command buffer for drawing complex paths, and the **Shape** object, which uses precomputed geometry for high-performance rendering of specific primitives.

## Graphics Command Buffer

The `Graphics` Game Object is a versatile tool for drawing lines, arcs, curves, and shapes. Unlike most Game Objects, it does not use a texture. Instead, it maintains an internal `commandBuffer` that stores drawing instructions [src/gameobjects/graphics/Graphics.js:141]().

### Drawing Lifecycle
1.  **Style Definition**: Set the `lineStyle` or `fillStyle` [src/gameobjects/graphics/Graphics.js:29-44]().
2.  **Path Definition**: Use commands like `beginPath`, `moveTo`, `lineTo`, and `arc`.
3.  **Execution**: Call `fillPath` or `strokePath` to commit the geometry to the buffer.

### Performance and Textures
Rendering complex `Graphics` objects is expensive because WebGL must decompose paths into polygons every frame [src/gameobjects/graphics/Graphics.js:46-49](). For static shapes, use `generateTexture` to "bake" the drawing into a reusable texture [src/gameobjects/graphics/Graphics.js:52-55]().

### Code Entity Mapping: Graphics Commands
The following diagram maps natural language drawing concepts to the internal `Commands` constants used by the renderer.

```mermaid
graph TD
    subgraph "Drawing Logic"
        A["graphics.fillRect()"] --> B["Commands.FILL_STYLE"]
        A --> C["Commands.FILL_RECT"]
        D["graphics.strokePath()"] --> E["Commands.LINE_STYLE"]
        D --> F["Commands.STROKE_PATH"]
    end

    subgraph "Internal Command Buffer"
        C -- "Pushed to" --> G["commandBuffer: Array"]
        F -- "Pushed to" --> G
    end

    subgraph "WebGL Renderer"
        G -- "Iterate" --> H["GraphicsWebGLRenderer"]
        H -- "Case FILL_RECT" --> I["FillRect.run()"]
        H -- "Case STROKE_PATH" --> J["StrokePath.run()"]
    end
```
**Sources:** [src/gameobjects/graphics/Graphics.js:141](), [src/gameobjects/graphics/GraphicsWebGLRenderer.js:110-178](), [src/gameobjects/graphics/Commands.js]()

---

## Shape Game Objects

The `Shape` class is a base class for specialized geometry objects. Unlike `Graphics`, which is a general-purpose buffer, a `Shape` stores specific `pathData` and `pathIndexes` [src/gameobjects/shape/Shape.js:93-103](). This precomputation makes them significantly faster for rendering single primitives like Rectangles or Polygons as they avoid the overhead of command buffer parsing and re-triangulation every frame [src/gameobjects/shape/Shape.js:22-26]().

### Built-in Shape Types
| Class | Geometry Source | Key Features |
| :--- | :--- | :--- |
| `Rectangle` | `Geom.Rectangle` | Supports `setRounded` corners via arc tessellation [src/gameobjects/shape/rectangle/Rectangle.js:109-117](). |
| `Ellipse` | `Geom.Ellipse` | `smoothness` property (default 64) determines point count [src/gameobjects/shape/ellipse/Ellipse.js:98-112](). |
| `Triangle` | `Geom.Triangle` | Defined by three vertices; uses `setTo` for updates [src/gameobjects/shape/triangle/Triangle.js:96-101](). |
| `Polygon` | `Geom.Polygon` | Uses `Earcut` for triangulation of arbitrary point sets [src/gameobjects/shape/polygon/Polygon.js:8](). |
| `Line` | `Geom.Line` | Supports variable `startWidth` and `endWidth` [src/gameobjects/shape/line/LineWebGLRenderer.js:50-54](). |
| `Arc` | `Geom.Circle` | Supports `startAngle`, `endAngle`, and `anticlockwise` winding [src/gameobjects/shape/arc/Arc.js:178-232](). |
| `Star` | N/A | Procedural star with `points`, `innerRadius`, and `outerRadius`. |
| `IsoBox` | N/A | Isometric 3D box with separate `fillTop`, `fillLeft`, and `fillRight` colors [src/gameobjects/shape/isobox/IsoBoxWebGLRenderer.js:65-127](). |
| `IsoTriangle` | N/A | Isometric triangle; can be `reversed` for downward projection [src/gameobjects/shape/isotriangle/IsoTriangleWebGLRenderer.js:45](). |
| `Grid` | N/A | Renders a grid of cells with optional alternating colors and outlines [src/gameobjects/shape/grid/GridWebGLRenderer.js:57-60](). |

### Shape Architecture
```mermaid
classDiagram
    class GameObject {
        <<Base>>
        +type: string
        +scene: Scene
    }
    class Shape {
        +geom: any
        +pathData: number[]
        +pathIndexes: number[]
        +isFilled: boolean
        +isStroked: boolean
        +updateData()
    }
    class Rectangle {
        +radius: number
        +isRounded: boolean
        +updateRoundedData()
    }
    class Ellipse {
        +smoothness: number
        +updateData()
    }
    class IsoBox {
        +projection: number
        +showTop: boolean
    }

    GameObject <|-- Shape
    Shape <|-- Rectangle
    Shape <|-- Ellipse
    Shape <|-- Triangle
    Shape <|-- Polygon
    Shape <|-- Arc
    Shape <|-- IsoBox
```
**Sources:** [src/gameobjects/shape/Shape.js:48-64](), [src/gameobjects/shape/rectangle/Rectangle.js:38-44](), [src/gameobjects/shape/ellipse/Ellipse.js:45-52](), [src/gameobjects/shape/isobox/IsoBox.js]()

---

## Rendering Implementation

Phaser 4 uses a dual-renderer architecture. Shapes share the same render batch as Graphics objects in WebGL [src/gameobjects/shape/Shape.js:22]().

### WebGL Data Flow
In WebGL, shapes are processed through the `RenderNode` system. 
1.  **Matrix Calculation**: `GetCalcMatrix` generates the world transform for the shape [src/gameobjects/shape/rectangle/RectangleWebGLRenderer.js:31]().
2.  **Node Retrieval**: The renderer pulls nodes from `defaultRenderNodes` (e.g., `FillTri`, `FillRect`, `StrokePath`) [src/gameobjects/shape/triangle/TriangleWebGLRenderer.js:37-38]().
3.  **Batch Submission**: 
    -   For complex shapes, `FillPathWebGL` uses precomputed `pathIndexes` to avoid re-triangulating with Earcut every frame [src/gameobjects/shape/FillPathWebGL.js:26-32]().
    -   Simple primitives like `Rectangle` use `FillRect.run()` directly if not rounded [src/gameobjects/shape/rectangle/RectangleWebGLRenderer.js:51]().
    -   `StrokePathWebGL` handles line rendering by generating a strip of triangles based on `lineWidth` [src/gameobjects/shape/StrokePathWebGL.js]().

### Canvas Rendering
The Canvas renderer utilizes `CanvasRenderingContext2D` state management:
-   **Styles**: `FillStyleCanvas` and `LineStyleCanvas` apply colors and alpha to the context [src/gameobjects/shape/FillStyleCanvas.js](), [src/gameobjects/shape/LineStyleCanvas.js]().
-   **Paths**: Uses standard `beginPath`, `moveTo`, `lineTo`, `arc`, and `closePath` methods before calling `fill()` or `stroke()`.

### Implementation Comparison
| Feature | Graphics Object | Shape Object |
| :--- | :--- | :--- |
| **Data Storage** | Dynamic `commandBuffer` [src/gameobjects/graphics/Graphics.js:141]() | Precomputed `pathData` [src/gameobjects/shape/Shape.js:93]() |
| **WebGL Batching** | Same batch as Shapes | Same batch as Graphics |
| **Performance** | Slower (parsed every frame) | Faster (precomputed indices) |
| **Advanced FX** | Supports path smoothing/gradients | Basic fill/stroke only [src/gameobjects/shape/Shape.js:23]() |

**Sources:** [src/gameobjects/shape/Shape.js:22-26](), [src/gameobjects/shape/FillPathWebGL.js](), [src/gameobjects/shape/rectangle/RectangleWebGLRenderer.js:41-69](), [src/gameobjects/shape/triangle/TriangleWebGLRenderer.js:40-72]()

---

## Key Functions and Classes

### Shape Base Class [src/gameobjects/shape/Shape.js]()
-   `setFillStyle(color, alpha)`: Sets the fill properties [src/gameobjects/shape/Shape.js:260]().
-   `setStrokeStyle(lineWidth, color, alpha)`: Sets the stroke properties [src/gameobjects/shape/Shape.js:284]().
-   `pathData`: An array of numbers representing the vertices of the shape [src/gameobjects/shape/Shape.js:93]().
-   `pathIndexes`: An array of indices used for triangle batching in WebGL [src/gameobjects/shape/Shape.js:103]().

### Rectangle Shape [src/gameobjects/shape/rectangle/Rectangle.js]()
-   `setRounded(radius)`: Converts the rectangle into a rounded path using arc segments [src/gameobjects/shape/rectangle/Rectangle.js:109-117]().
-   `updateData()`: Generates the standard 4-point path for a non-rounded rectangle [src/gameobjects/shape/rectangle/Rectangle.js:164-194]().

### IsoBox [src/gameobjects/shape/isobox/IsoBox.js]()
-   Specialized for isometric views.
-   `renderWebGL`: Manages three distinct faces (Top, Left, Right) each with their own color and lighting [src/gameobjects/shape/isobox/IsoBoxWebGLRenderer.js:65-127]().

### Grid [src/gameobjects/shape/grid/Grid.js]()
-   Renders a grid pattern without using a texture.
-   `renderWebGL`: Iterates through the grid dimensions and submits `FillRect` commands for every cell and outline segment [src/gameobjects/shape/grid/GridWebGLRenderer.js:81-221]().

**Sources:** [src/gameobjects/shape/Shape.js](), [src/gameobjects/shape/rectangle/Rectangle.js](), [src/gameobjects/shape/isobox/IsoBoxWebGLRenderer.js](), [src/gameobjects/shape/grid/GridWebGLRenderer.js]()

---

# Page: V4 New Game Objects

# V4 New Game Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/display/ColorBand.js
- src/display/ColorRamp.js
- src/display/RGB.js
- src/display/color/Interpolate.js
- src/display/index.js
- src/display/shader/BaseShader.js
- src/display/typedefs/ColorBandConfig.js
- src/filters/Quantize.js
- src/filters/typedefs/GradientMapConfig.js
- src/filters/typedefs/QuantizeConfig.js
- src/gameobjects/bitmaptext/BatchChar.js
- src/gameobjects/components/RenderSteps.js
- src/gameobjects/components/Tint.js
- src/gameobjects/domelement/CSSBlendModes.js
- src/gameobjects/domelement/DOMElement.js
- src/gameobjects/domelement/DOMElementFactory.js
- src/gameobjects/domelement/DOMElementRender.js
- src/gameobjects/events/VIDEO_LOCKED_EVENT.js
- src/gameobjects/events/VIDEO_METADATA_EVENT.js
- src/gameobjects/events/VIDEO_PLAYING_EVENT.js
- src/gameobjects/events/VIDEO_STALLED_EVENT.js
- src/gameobjects/events/VIDEO_TEXTURE_EVENT.js
- src/gameobjects/events/index.js
- src/gameobjects/extern/Extern.js
- src/gameobjects/extern/ExternCanvasRenderer.js
- src/gameobjects/extern/ExternFactory.js
- src/gameobjects/extern/ExternRender.js
- src/gameobjects/extern/ExternWebGLRenderer.js
- src/gameobjects/gradient/Gradient.js
- src/gameobjects/layer/LayerWebGLRenderer.js
- src/gameobjects/noise/noisecell2d/NoiseCell2D.js
- src/gameobjects/noise/noisecell2d/typedefs/NoiseCell2DQuadConfig.js
- src/gameobjects/noise/noisecell3d/NoiseCell3D.js
- src/gameobjects/noise/noisecell3d/typedefs/NoiseCell3DQuadConfig.js
- src/gameobjects/noise/noisecell4d/NoiseCell4D.js
- src/gameobjects/noise/noisecell4d/typedefs/NoiseCell4DQuadConfig.js
- src/gameobjects/noise/noisesimplex2d/NoiseSimplex2D.js
- src/gameobjects/noise/noisesimplex2d/typedefs/NoiseSimplex2DQuadConfig.js
- src/gameobjects/noise/noisesimplex3d/NoiseSimplex3D.js
- src/gameobjects/noise/noisesimplex3d/typedefs/NoiseSimplex3DQuadConfig.js
- src/gameobjects/spritegpulayer/EasingEncoding.js
- src/gameobjects/spritegpulayer/EasingNaming.js
- src/gameobjects/spritegpulayer/SpriteGPULayer.js
- src/gameobjects/spritegpulayer/SpriteGPULayerCreator.js
- src/gameobjects/spritegpulayer/SpriteGPULayerFactory.js
- src/gameobjects/spritegpulayer/SpriteGPULayerRender.js
- src/gameobjects/spritegpulayer/SpriteGPULayerWebGLRenderer.js
- src/gameobjects/spritegpulayer/typedefs/Member.js
- src/gameobjects/spritegpulayer/typedefs/MemberAnimation.js
- src/gameobjects/spritegpulayer/typedefs/SetAnimation.js
- src/gameobjects/spritegpulayer/typedefs/SpriteGPULayerConfig.js
- src/gameobjects/spritegpulayer/typedefs/index.js
- src/gameobjects/typedefs/RenderWebGLStep.js
- src/gameobjects/video/Video.js
- src/loader/filetypes/VideoFile.js
- src/loader/filetypes/typedefs/AudioFileConfig.js
- src/loader/filetypes/typedefs/AudioFileURLConfig.js
- src/loader/filetypes/typedefs/VideoFileConfig.js
- src/loader/filetypes/typedefs/VideoFileURLConfig.js
- src/renderer/webgl/renderNodes/BatchHandlerQuadSingle.js
- src/renderer/webgl/renderNodes/BatchHandlerStrip.js
- src/renderer/webgl/renderNodes/BatchHandlerTileSprite.js
- src/renderer/webgl/renderNodes/ListCompositor.js
- src/renderer/webgl/renderNodes/filters/FilterQuantize.js
- src/renderer/webgl/renderNodes/submitter/SubmitterSpriteGPULayer.js
- src/renderer/webgl/renderNodes/submitter/typedefs/SubmitterSpriteGPULayerConfig.js
- src/renderer/webgl/shaders/FilterQuantize-frag.js
- src/renderer/webgl/shaders/Gradient-frag.js
- src/renderer/webgl/shaders/NoiseSimplex2D-frag.js
- src/renderer/webgl/shaders/NoiseSimplex3D-frag.js
- src/renderer/webgl/shaders/Ramp-glsl.js
- src/renderer/webgl/shaders/SpriteGPULayer-vert.js
- src/renderer/webgl/shaders/src/FilterQuantize.frag
- src/renderer/webgl/shaders/src/Gradient.frag
- src/renderer/webgl/shaders/src/NoiseSimplex2D.frag
- src/renderer/webgl/shaders/src/NoiseSimplex3D.frag
- src/renderer/webgl/shaders/src/Ramp.glsl
- src/renderer/webgl/shaders/src/SpriteGPULayer.vert
- src/tilemaps/TilemapLayer.js

</details>



Phaser 4 introduces several high-performance and utility Game Objects designed to leverage modern WebGL capabilities and provide deeper integration with the DOM and external libraries. These objects range from GPU-accelerated batching systems to procedural noise generators and enhanced media handling.

## SpriteGPULayer

The `SpriteGPULayer` is a WebGL-only Game Object optimized for rendering massive quantities of quads (up to millions) using GPU-driven data management [src/gameobjects/spritegpulayer/SpriteGPULayer.js:19-33](). Unlike standard Sprites that are processed on the CPU every frame, this layer stores member data in a GPU buffer and renders them in a single draw call [src/gameobjects/spritegpulayer/SpriteGPULayer.js:25-27]().

### Key Features and Constraints
*   **Performance:** Up to 100x faster than individual objects for static or tween-animated quads [src/gameobjects/spritegpulayer/SpriteGPULayer.js:28-29]().
*   **Single Texture:** It can only use one texture, which must be a single image (no multi-atlases) [src/gameobjects/spritegpulayer/SpriteGPULayer.js:84-86]().
*   **Buffer Management:** The buffer is split into segments to optimize partial updates. Editing a member only updates the segment containing it [src/gameobjects/spritegpulayer/SpriteGPULayer.js:68-71]().
*   **Animations:** Supports simple tween animations compiled into the shader and a `frameDataTexture` [src/gameobjects/spritegpulayer/SpriteGPULayer.js:78-80]().

### Implementation Diagram: SpriteGPULayer Data Flow

This diagram illustrates how member data moves from the Game Object to the GPU via the specialized Submitter.

| Entity | Role |
| :--- | :--- |
| `SpriteGPULayer` | High-level container managing members and buffer sizing [src/gameobjects/spritegpulayer/SpriteGPULayer.js:125-141](). |
| `SubmitterSpriteGPULayer` | RenderNode that handles shader programs and vertex/instance buffer layouts [src/renderer/webgl/renderNodes/submitter/SubmitterSpriteGPULayer.js:38-46](). |
| `instanceBufferLayout` | Defines how the GPU reads per-sprite data (position, scale, alpha, tint) [src/renderer/webgl/renderNodes/submitter/SubmitterSpriteGPULayer.js:88-92](). |

```mermaid
graph TD
    A["SpriteGPULayer (GameObject)"] -- "addMember / editMember" --> B["Internal Data Buffer"]
    B -- "Dirty Segments" --> C["SubmitterSpriteGPULayer (RenderNode)"]
    C -- "Update" --> D["WebGLVertexBuffer (Instance Data)"]
    C -- "Bind" --> E["ProgramManager (Shaders)"]
    D --> F["gl.drawArraysInstanced"]
    E --> F
```
**Sources:** [src/gameobjects/spritegpulayer/SpriteGPULayer.js:50-76](), [src/renderer/webgl/renderNodes/submitter/SubmitterSpriteGPULayer.js:127-138]()

---

## Procedural Noise Objects

Phaser 4 introduces a suite of Noise Game Objects that generate smooth, procedural patterns directly on the GPU using fragment shaders. These are useful for clouds, water, fire, or terrain masks [src/gameobjects/noise/noisesimplex2d/NoiseSimplex2D.js:23-26]().

### Available Noise Types
*   **Simplex Noise:** Available in 2D and 3D variants (`NoiseSimplex2D`, `NoiseSimplex3D`). It provides higher quality and better performance than traditional Perlin noise [src/gameobjects/noise/noisesimplex2d/NoiseSimplex2D.js:14-27]().
*   **Cellular Noise:** Available in 2D, 3D, and 4D (`NoiseCell2D`, `NoiseCell3D`, `NoiseCell4D`). Useful for "worley" or "voronoi" style patterns [src/gameobjects/noise/noisecell2d/NoiseCell2D.js:14-20]().

### Common Properties
*   **`noiseCells`**: Controls the density of the pattern [src/gameobjects/noise/noisesimplex2d/NoiseSimplex2D.js:108-112]().
*   **`noiseFlow`**: Rotates the noise field to evolve the pattern over time without scrolling [src/gameobjects/noise/noisesimplex2d/NoiseSimplex2D.js:165-170]().
*   **`noiseWarpAmount`**: Adds turbulence by using secondary octaves to offset the primary noise [src/gameobjects/noise/noisesimplex2d/NoiseSimplex2D.js:179-184]().
*   **`noiseNormalMap`**: A flag to output a normal map instead of a grayscale heightmap, enabling instant integration with Phaser's lighting system [src/gameobjects/noise/noisesimplex2d/NoiseSimplex2D.js:40-41]().

**Sources:** [src/gameobjects/noise/noisesimplex2d/NoiseSimplex2D.js:65-95](), [src/gameobjects/noise/noisesimplex3d/NoiseSimplex3D.js:64-90]()

---

## Video Game Object

The `Video` Game Object manages the playback of video files or streams, rendering them as standard textures that can be scaled, rotated, or tinted [src/gameobjects/video/Video.js:23-47]().

### Playback Lifecycle
1.  **Loading:** Videos can be preloaded via `load.video` or loaded at runtime using `loadURL` [src/gameobjects/video/Video.js:28-43]().
2.  **Unlocking:** Browsers require a user interaction to play video with audio. The `noAudio` flag can bypass this for silent autoplay [src/gameobjects/video/Video.js:61-89]().
3.  **Rendering:** Uses the `requestVideoFrameCallback` API (with polyfills) to synchronize video frames with the Phaser render loop [src/gameobjects/video/Video.js:58-59]().

### Key Events
*   `VIDEO_PLAY`: Fired when the video starts playing [src/gameobjects/events/index.js:22]().
*   `VIDEO_TEXTURE`: Fired when the video texture is created and ready for rendering [src/gameobjects/events/index.js:28]().
*   `VIDEO_COMPLETE`: Fired when the video reaches the end [src/gameobjects/events/index.js:16]().

**Sources:** [src/gameobjects/video/Video.js:123-144](), [src/gameobjects/events/index.js:16-30](), [src/loader/filetypes/VideoFile.js:104-113]()

---

## DOMElement

The `DOMElement` allows HTML/CSS elements to be positioned and manipulated as if they were Game Objects within the Phaser world [src/gameobjects/domelement/DOMElement.js:18-19]().

### Setup Requirements
*   **Config:** `dom.createContainer` must be `true` in the Game Configuration [src/gameobjects/domelement/DOMElement.js:24-27]().
*   **Parent:** A `parent` DOM element must be specified in the config to hold the Phaser canvas and the DOM container [src/gameobjects/domelement/DOMElement.js:29-30]().

### Capabilities and Limitations
*   **Transformation:** Supports `x`, `y`, `scale`, `rotation`, and `alpha` [src/gameobjects/domelement/DOMElement.js:57-58]().
*   **Cameras:** Responds to camera scroll and `scrollFactor`, but does not support complex camera effects like zoom or rotation as cleanly as canvas objects [src/gameobjects/domelement/DOMElement.js:65-67]().
*   **Layering:** DOM elements always float in a container *above* or *below* the game canvas; they cannot be interleaved between standard Sprites [src/gameobjects/domelement/DOMElement.js:60-61]().

**Sources:** [src/gameobjects/domelement/DOMElement.js:103-131]()

---

## Extern

The `Extern` Game Object is a bridge for 3rd-party rendering libraries (e.g., Three.js, Spine, or custom WebGL code) [src/gameobjects/extern/Extern.js:14-15]().

### Render Lifecycle
When the renderer encounters an `Extern` object:
1.  It flushes the current batch to the GPU [src/gameobjects/extern/Extern.js:18-19]().
2.  It calculates a `calcMatrix` representing the object's world transform [src/gameobjects/extern/Extern.js:19-20]().
3.  It calls the `render` method of the Extern object, providing the `WebGLRenderer` and `DrawingContext` [src/gameobjects/extern/Extern.js:28-29]().
4.  The user's custom code executes.
5.  Phaser resumes its own rendering state [src/gameobjects/extern/Extern.js:36-37]().

```mermaid
sequenceDiagram
    participant R as WebGLRenderer
    participant E as Extern Object
    participant GL as WebGL Context

    R->>R: flush()
    R->>E: render(renderer, drawingContext, calcMatrix)
    Note over E: User custom WebGL code
    E->>GL: Bind Shaders/Buffers
    E->>GL: gl.drawArrays()
    E->>R: Return Control
    R->>R: Restore Phaser State
```
**Sources:** [src/gameobjects/extern/Extern.js:78-95](), [src/gameobjects/extern/Extern.js:164-168]()

---

## CaptureFrame and Utility Objects

### CaptureFrame
A WebGL-only object used to capture a frame of the current render pass into a texture. This is often used for mid-render effects or complex post-processing feedback loops.

### Gradient
A specialized object for rendering linear or radial gradients. It utilizes a specific fragment shader to generate smooth color transitions without using large textures [src/gameobjects/gradient/Gradient.js:23-26](). The color data is driven by `ColorBand` and `ColorRamp` logic which manage interpolation styles like `LINEAR`, `SINUSOIDAL`, and `CURVED` [src/renderer/webgl/shaders/src/Ramp.glsl:91-119]().

### Stamp
The `Stamp` object is a lightweight version of an `Image`. It is designed for "stamping" textures into a `RenderTexture` or `DynamicTexture` with minimal overhead, lacking the full component suite of a standard Sprite.

**Sources:** [src/gameobjects/gradient/Gradient.js:15-40](), [src/renderer/webgl/shaders/src/Ramp.glsl:20-87]()

---

# Page: Graphics & Rendering

# Graphics & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/bitmaptext/dynamic/DynamicBitmapTextCanvasRenderer.js
- src/gameobjects/bitmaptext/static/BitmapTextCanvasRenderer.js
- src/gameobjects/blitter/BlitterCanvasRenderer.js
- src/gameobjects/graphics/GraphicsCanvasRenderer.js
- src/gameobjects/image/ImageCanvasRenderer.js
- src/gameobjects/sprite/SpriteCanvasRenderer.js
- src/gameobjects/tilesprite/TileSpriteCanvasRenderer.js
- src/renderer/BlendModes.js
- src/renderer/ScaleModes.js
- src/renderer/canvas/CanvasRenderer.js
- src/renderer/canvas/utils/GetBlendModes.js
- src/renderer/snapshot/CanvasSnapshot.js
- src/renderer/snapshot/WebGLSnapshot.js
- src/renderer/snapshot/index.js
- src/renderer/snapshot/typedefs/SnapshotCallback.js
- src/renderer/snapshot/typedefs/SnapshotState.js
- src/renderer/snapshot/typedefs/index.js
- src/renderer/webgl/WebGLRenderer.js
- src/scale/const/CENTER_CONST.js
- src/scale/const/ORIENTATION_CONST.js
- src/scale/const/SCALE_MODE_CONST.js
- src/scale/const/ZOOM_CONST.js

</details>



The Graphics & Rendering system in Phaser is responsible for drawing game objects to the screen. It provides a dual-renderer architecture with WebGL as the primary renderer for performance and Canvas as a fallback for compatibility. This page focuses on the architecture, components, and flow of the rendering pipeline. For information about specific rendering techniques or game objects, see their respective wiki pages.

## Rendering Architecture Overview

Phaser's rendering architecture is designed to efficiently draw game objects while abstracting away the complexities of WebGL and Canvas rendering. The system is built around a main renderer (WebGL or Canvas), the v4 `RenderNode` graph, and wrapped WebGL resources.

### Rendering System Flow
```mermaid
flowchart TD
    subgraph "Game_Loop"
        preRender["preRender()"]
        processRender["render()"]
        postRender["postRender()"]
    end

    [Game] --> Renderer["Renderer (WebGLRenderer/CanvasRenderer)"]
    Renderer --> preRender
    preRender --> processRender
    processRender --> postRender

    Renderer --> RenderNodeManager["RenderNodeManager"]
    RenderNodeManager --> RenderNode1["RenderNode (e.g. BatchHandlerQuad)"]
    RenderNodeManager --> RenderNode2["RenderNode (e.g. ListCompositor)"]

    Renderer --> TextureManager["TextureManager"]
    Renderer --> ResourceWrappers["WebGL Resource Wrappers"]

    ResourceWrappers --> TextureWrapper["WebGLTextureWrapper"]
    ResourceWrappers --> BufferWrapper["WebGLBufferWrapper"]
    ResourceWrappers --> ProgramWrapper["WebGLProgramWrapper"]
    ResourceWrappers --> FramebufferWrapper["WebGLFramebufferWrapper"]

    [Scene] --> Cameras["CameraManager"]
    Cameras --> Camera1["Camera"]

    [Scene] --> DisplayList["DisplayList"]
    DisplayList --> GameObject1["GameObject"]

    Camera1 --> processRender
    DisplayList --> processRender
```
Sources: [src/renderer/webgl/WebGLRenderer.js:45-136](), [src/renderer/canvas/CanvasRenderer.js:21-78](), [src/renderer/webgl/WebGLRenderer.js:141-159]().

## Renderer Types

Phaser provides two renderer implementations to support a wide range of devices and browsers:

### WebGL Renderer
The WebGL renderer is the primary rendering system, offering superior performance and visual capabilities through hardware acceleration. It manages the WebGL context, the `RenderNode` graph, and resources. For details, see [WebGL Renderer](#5.1).

Key responsibilities include:
- Managing the WebGL context and state [src/renderer/webgl/WebGLRenderer.js:45-72]().
- Coordinating the v4 `RenderNode` graph via `RenderNodeManager` [src/renderer/webgl/WebGLRenderer.js:141-148]().
- Managing WebGL resource lifecycle through "wrappers" (e.g., `WebGLBufferWrapper`, `WebGLTextureWrapper`, `WebGLFramebufferWrapper`, `WebGLProgramWrapper`) [src/renderer/webgl/WebGLRenderer.js:22-29]().
- Handling context loss and restoration through state tracking [src/renderer/webgl/WebGLRenderer.js:54-66]().

### Canvas Renderer
The Canvas renderer provides a fallback for devices that don't support WebGL. It uses the 2D Canvas API with simplified rendering capabilities:
- Manages 2D canvas rendering contexts via `gameContext` and `currentContext` [src/renderer/canvas/CanvasRenderer.js:123-139]().
- Tracks internal state such as alpha, blending, and scaling [src/renderer/canvas/CanvasRenderer.js:21-34]().
- Maps Phaser blend modes to canvas compositing operations via `GetBlendModes` [src/renderer/canvas/CanvasRenderer.js:153-159]().
- Provides batching logic for sprites via `batchSprite` [src/gameobjects/image/ImageCanvasRenderer.js:21-26]().

Sources: [src/renderer/webgl/WebGLRenderer.js:45-136](), [src/renderer/canvas/CanvasRenderer.js:21-34](), [src/renderer/canvas/CanvasRenderer.js:153-159]().

## v4 RenderNode Graph

Phaser 4 introduces a new rendering architecture based on a graph of `RenderNode` instances, managed by the `RenderNodeManager`. This system replaces the v3 pipeline system, offering greater flexibility and modularity. Each `RenderNode` performs a specific rendering task, such as batching, compositing, or applying filters. For details, see [Pipeline System](#5.2).

### Core Render Entities
```mermaid
flowchart TD
    WebGLRenderer["WebGLRenderer"] -- "manages" --> RenderNodeManager["RenderNodeManager"]
    RenderNodeManager -- "creates/retrieves" --> RenderNode["RenderNode (Base Class)"]

    subgraph "Core_RenderNodes"
        BatchHandlerQuad["BatchHandlerQuad"]
        BatchHandlerStrip["BatchHandlerStrip"]
        BatchHandlerPointLight["BatchHandlerPointLight"]
        ListCompositor["ListCompositor"]
        CameraRenderNode["CameraRenderNode"]
    end

    RenderNodeManager --> BatchHandlerQuad
    RenderNodeManager --> BatchHandlerStrip
    RenderNodeManager --> BatchHandlerPointLight
    RenderNodeManager --> ListCompositor
    RenderNodeManager --> CameraRenderNode

    CameraRenderNode -- "renders" --> DisplayList["Scene Display List"]
```
Sources: [src/renderer/webgl/WebGLRenderer.js:141-148](), [src/renderer/webgl/WebGLRenderer.js:151-159]().

## Blend Modes

Phaser supports a wide range of blend modes that are mapped differently depending on the active renderer.

| Mode | Renderer Support | Description |
| :--- | :--- | :--- |
| `NORMAL` | WebGL & Canvas | Default: draws new shapes on top [src/renderer/BlendModes.js:30-35](). |
| `ADD` | WebGL & Canvas | Colors are added together [src/renderer/BlendModes.js:38-46](). |
| `MULTIPLY` | WebGL & Canvas | Top layer multiplied by bottom (darker) [src/renderer/BlendModes.js:49-57](). |
| `SCREEN` | WebGL & Canvas | Inverted multiply (lighter) [src/renderer/BlendModes.js:60-68](). |
| `ERASE` | WebGL & Canvas | Alpha erase mode [src/renderer/BlendModes.js:214-220](). |
| `OVERLAY` / `DARKEN` | Canvas Only | Specialized 2D compositing [src/renderer/BlendModes.js:71-89](). |

Sources: [src/renderer/BlendModes.js:14-220](), [src/renderer/canvas/CanvasRenderer.js:153-159]().

## Shader System

Phaser provides a dedicated shader system for custom rendering effects. For details, see [Shader System](#5.3).
- **Shader Game Object**: Allows developers to use custom GLSL shaders within their games.
- **ShaderProgramFactory**: Manages the creation and retrieval of variant shaders in the WebGL renderer [src/renderer/webgl/WebGLRenderer.js:162-168]().

## Filters and Post-Processing

Phaser 4 introduces a unified `FilterList` component for applying visual effects and masks, replacing the v3 FX and BitmapMask systems. Filters are applied via specialized `RenderNode`s. For details, see [Filters and Post-Processing](#5.4).

## Lighting System

Phaser's lighting system allows for dynamic 2D lighting effects, primarily through `PointLight` game objects and the `Lighting` component. This system integrates with the `RenderNode` graph to apply lighting shaders. For details, see [Lighting System](#5.5).

## Snapshots

The renderer can capture the current state of the canvas or a specific region:
- **WebGL Snapshot**: Reads pixels from the WebGL context using `gl.readPixels`. It handles inverted Y-axes and optional un-premultiplication of alpha [src/renderer/snapshot/WebGLSnapshot.js:32-126]().
- **Canvas Snapshot**: Uses `drawImage` or `getImageData` on the 2D context to capture areas or individual pixels [src/renderer/snapshot/CanvasSnapshot.js:30-95]().

Sources: [src/renderer/snapshot/WebGLSnapshot.js:32-126](), [src/renderer/snapshot/CanvasSnapshot.js:30-95]().

## Summary

Phaser's Graphics & Rendering system provides a powerful and flexible architecture for efficient rendering. The dual-renderer approach ensures broad compatibility, while the v4 `RenderNode` graph delivers modular performance. The system abstracts complex WebGL resource management and provides unified components for transforms, filters, and lighting.

---

# Page: WebGL Renderer

# WebGL Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/bitmaptext/dynamic/DynamicBitmapTextCanvasRenderer.js
- src/gameobjects/bitmaptext/static/BitmapTextCanvasRenderer.js
- src/gameobjects/blitter/BlitterCanvasRenderer.js
- src/gameobjects/graphics/GraphicsCanvasRenderer.js
- src/gameobjects/image/ImageCanvasRenderer.js
- src/gameobjects/rendertexture/RenderTexture.js
- src/gameobjects/sprite/SpriteCanvasRenderer.js
- src/gameobjects/tilesprite/TileSpriteCanvasRenderer.js
- src/renderer/BlendModes.js
- src/renderer/ScaleModes.js
- src/renderer/canvas/CanvasRenderer.js
- src/renderer/canvas/utils/GetBlendModes.js
- src/renderer/snapshot/CanvasSnapshot.js
- src/renderer/snapshot/WebGLSnapshot.js
- src/renderer/snapshot/index.js
- src/renderer/snapshot/typedefs/SnapshotCallback.js
- src/renderer/snapshot/typedefs/SnapshotState.js
- src/renderer/snapshot/typedefs/index.js
- src/renderer/webgl/DrawingContext.js
- src/renderer/webgl/WebGLRenderer.js
- src/renderer/webgl/renderNodes/DynamicTextureHandler.js
- src/renderer/webgl/typedefs/WebGLGlobalParameters.js
- src/renderer/webgl/wrappers/WebGLBufferWrapper.js
- src/renderer/webgl/wrappers/WebGLFramebufferWrapper.js
- src/renderer/webgl/wrappers/WebGLGlobalWrapper.js
- src/renderer/webgl/wrappers/WebGLProgramWrapper.js
- src/renderer/webgl/wrappers/WebGLTextureUnitsWrapper.js
- src/renderer/webgl/wrappers/WebGLTextureWrapper.js
- src/renderer/webgl/wrappers/WebGLVAOWrapper.js
- src/scale/const/CENTER_CONST.js
- src/scale/const/ORIENTATION_CONST.js
- src/scale/const/SCALE_MODE_CONST.js
- src/scale/const/ZOOM_CONST.js
- src/textures/DynamicTexture.js

</details>



The WebGL Renderer is the primary high-performance rendering engine in Phaser. It manages the WebGL context, shader programs, texture units, and the state of the GPU. In Phaser v4, the renderer uses a modular "wrapper" system for WebGL objects and a sophisticated `DrawingContext` for managing rendering state across the `RenderNode` graph.

## Architecture Overview

The WebGL Renderer acts as a state manager and resource factory. It encapsulates raw WebGL calls into "Wrappers" to ensure that the WebGL state remains clean and can be restored in the event of context loss [src/renderer/webgl/WebGLRenderer.js:45-66]().

### Code Entity Map: Renderer Core

The following diagram maps high-level rendering concepts to the specific classes and files that implement them.

```mermaid
graph TD
    subgraph "State & Context Management"
        Renderer["WebGLRenderer (WebGLRenderer.js)"]
        DC["DrawingContext (DrawingContext.js)"]
        GLW["WebGLGlobalWrapper (WebGLGlobalWrapper.js)"]
    end

    subgraph "Resource Wrappers"
        TexW["WebGLTextureWrapper (WebGLTextureWrapper.js)"]
        BufW["WebGLBufferWrapper (WebGLBufferWrapper.js)"]
        ProgW["WebGLProgramWrapper (WebGLProgramWrapper.js)"]
        VAOW["WebGLVAOWrapper (WebGLVAOWrapper.js)"]
        FBOW["WebGLFramebufferWrapper (WebGLFramebufferWrapper.js)"]
    end

    subgraph "Factories & Managers"
        RNM["RenderNodeManager (RenderNodeManager.js)"]
        SPF["ShaderProgramFactory (ShaderProgramFactory.js)"]
        DCP["DrawingContextPool (DrawingContextPool.js)"]
    end

    Renderer --> DC
    Renderer --> RNM
    Renderer --> SPF
    DC --> GLW
    DC --> DCP
    Renderer --> TexW
    Renderer --> BufW
    Renderer --> ProgW
    Renderer --> FBOW
    Renderer --> VAOW
```

Sources: [src/renderer/webgl/WebGLRenderer.js:141-174](), [src/renderer/webgl/DrawingContext.js:15-60](), [src/renderer/webgl/wrappers/WebGLGlobalWrapper.js:10-40]()

## Initialization and Boot

The `WebGLRenderer` is initialized during the Game boot process. It reads configuration from the `GameConfig` to set up the `WebGLRenderingContext` [src/renderer/webgl/WebGLRenderer.js:81-120]().

1.  **Context Creation**: Configures attributes like `antialiasGL`, `alpha`, `stencil`, and `powerPreference` [src/renderer/webgl/WebGLRenderer.js:87-98]().
2.  **State Wrappers**: Initializes wrappers for global state, texture units, and buffers during the `boot` sequence [src/renderer/webgl/WebGLRenderer.js:235-245]().
3.  **Render Node Manager**: Sets up the `RenderNodeManager` that handles the v4 pipeline nodes [src/renderer/webgl/WebGLRenderer.js:141-148]().
4.  **Shader Factory**: Initializes the `ShaderProgramFactory` for managing GLSL variants [src/renderer/webgl/WebGLRenderer.js:164-168]().

Sources: [src/renderer/webgl/WebGLRenderer.js:81-174](), [src/renderer/webgl/WebGLRenderer.js:235-245]()

## WebGL State Wrappers

Phaser uses a wrapper-based architecture to manage persistent WebGL objects. This abstraction allows the renderer to recreate resources automatically after a context loss and prevents external code from polluting the internal state [src/renderer/webgl/WebGLRenderer.js:54-66]().

| Wrapper | Purpose |
| :--- | :--- |
| `WebGLBufferWrapper` | Manages `gl.ARRAY_BUFFER` and `gl.ELEMENT_ARRAY_BUFFER` [src/renderer/webgl/wrappers/WebGLBufferWrapper.js:1](). |
| `WebGLTextureWrapper` | Manages `WebGLTexture` objects, including mipmaps, filters, and pixel data source [src/renderer/webgl/wrappers/WebGLTextureWrapper.js:39-192](). |
| `WebGLFramebufferWrapper` | Manages Framebuffer Objects (FBOs) and associated renderbuffers [src/renderer/webgl/wrappers/WebGLFramebufferWrapper.js:50-171](). |
| `WebGLProgramWrapper` | Manages compiled and linked `WebGLProgram` instances [src/renderer/webgl/wrappers/WebGLProgramWrapper.js:1](). |
| `WebGLVAOWrapper` | Manages Vertex Array Objects for efficient attribute binding [src/renderer/webgl/wrappers/WebGLVAOWrapper.js:1](). |
| `WebGLGlobalWrapper` | Tracks global state like blend modes, depth testing, and viewport [src/renderer/webgl/wrappers/WebGLGlobalWrapper.js:42-100](). |

Sources: [src/renderer/webgl/WebGLRenderer.js:22-31](), [src/renderer/webgl/wrappers/WebGLTextureWrapper.js:39-192](), [src/renderer/webgl/wrappers/WebGLGlobalWrapper.js:42-100](), [src/renderer/webgl/wrappers/WebGLFramebufferWrapper.js:50-171]()

## DrawingContext

The `DrawingContext` represents a specific rendering target and its associated state (Camera, Blend Mode, Scissor, etc.).

*   **Cloning**: Drawing contexts can be cloned via `getClone()` to branch the rendering state [src/renderer/webgl/DrawingContext.js:386-402]().
*   **Targeting**: A context can render to the main canvas or a `WebGLFramebufferWrapper` target [src/renderer/webgl/DrawingContext.js:115-130]().
*   **Lifecycle**: Contexts are retrieved from a `DrawingContextPool` to minimize object allocation overhead [src/renderer/webgl/DrawingContextPool.js:10-30]().
*   **Auto Clear**: Controls which buffers (`COLOR`, `DEPTH`, `STENCIL`) are cleared when the context becomes active [src/renderer/webgl/DrawingContext.js:109-123]().

### Context State Flow

```mermaid
graph LR
    subgraph "DrawingContext (DrawingContext.js)"
        DC["DrawingContext Instance"]
        DCS["state: WebGLGlobalParameters"]
        DCB["blendMode"]
        DCC["camera"]
    end

    subgraph "Renderer Global State"
        RGW["WebGLGlobalWrapper"]
        RTU["WebGLTextureUnitsWrapper"]
    end

    DC -->|Applies| RGW
    DC -->|Sets Viewport| RGW
    DC -->|Sets Scissor| RGW
```

Sources: [src/renderer/webgl/DrawingContext.js:36-224](), [src/renderer/webgl/WebGLRenderer.js:17-34]()

## Snapshot System

The snapshot system allows capturing the contents of the WebGL canvas or a specific framebuffer into an Image or Color object.

*   **WebGLSnapshot**: Uses `gl.readPixels` to extract raw RGBA data [src/renderer/snapshot/WebGLSnapshot.js:55-68]().
*   **Coordinate Inversion**: Because WebGL's Y-axis is inverted relative to the DOM, the system calculates the correct destination Y and flips pixel data during the copy to a temporary canvas [src/renderer/snapshot/WebGLSnapshot.js:53-82]().
*   **Un-premultiplication**: If `unpremultiplyAlpha` is enabled, the system reverses the premultiplied alpha applied by the GPU to restore original color values [src/renderer/snapshot/WebGLSnapshot.js:89-97]().

Sources: [src/renderer/snapshot/WebGLSnapshot.js:32-126]()

## Context Loss and Restoration

The renderer handles `webglcontextlost` and `webglcontextrestored` events to ensure stability.

1.  **Loss**: The renderer marks all wrappers as invalid and stops the game loop.
2.  **Restoration**:
    *   The renderer re-acquires the `WebGLRenderingContext`.
    *   It iterates through all `WebGLTextureWrapper`, `WebGLBufferWrapper`, and `WebGLProgramWrapper` instances to recreate their underlying WebGL objects [src/renderer/webgl/WebGLRenderer.js:54-60]().
    *   Systems like `DynamicTexture` and `RenderTexture` are notified via the `restorewebgl` event, allowing them to redraw their contents as they lose data on context loss [src/textures/DynamicTexture.js:54-60](), [src/gameobjects/rendertexture/RenderTexture.js:57-60]().

Sources: [src/renderer/webgl/WebGLRenderer.js:52-71](), [src/textures/DynamicTexture.js:54-60](), [src/gameobjects/rendertexture/RenderTexture.js:57-60]()

## Utility Functions

The `Phaser.Renderer.WebGL.Utils` namespace provides optimized helpers for the renderer:

*   **Color Packing**: `getTintFromFloats` packs four 0.0-1.0 floats into a single `Uint32` for vertex data [src/renderer/webgl/Utils.js:30-38]().
*   **Texture Limits**: `checkShaderMax` determines hardware limits for texture units, often capped at 16 for performance stability [src/renderer/webgl/Utils.js:115-131]().
*   **Lighting**: `updateLightingUniforms` synchronizes the `LightsManager` state with shader uniforms [src/renderer/webgl/Utils.js:159-210]().

Sources: [src/renderer/webgl/Utils.js:30-38](), [src/renderer/webgl/Utils.js:115-131](), [src/renderer/webgl/Utils.js:159-210]()

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/filters/CombineColorMatrix.js
- src/filters/GradientMap.js
- src/filters/Mask.js
- src/filters/Vignette.js
- src/filters/Wipe.js
- src/filters/index.js
- src/gameobjects/components/FilterList.js
- src/gameobjects/components/Lighting.js
- src/gameobjects/components/RenderSteps.js
- src/gameobjects/domelement/CSSBlendModes.js
- src/gameobjects/domelement/DOMElement.js
- src/gameobjects/domelement/DOMElementFactory.js
- src/gameobjects/domelement/DOMElementRender.js
- src/gameobjects/extern/Extern.js
- src/gameobjects/extern/ExternCanvasRenderer.js
- src/gameobjects/extern/ExternFactory.js
- src/gameobjects/extern/ExternRender.js
- src/gameobjects/extern/ExternWebGLRenderer.js
- src/gameobjects/index.js
- src/gameobjects/layer/LayerWebGLRenderer.js
- src/gameobjects/typedefs/RenderWebGLStep.js
- src/renderer/webgl/Utils.js
- src/renderer/webgl/const.js
- src/renderer/webgl/index.js
- src/renderer/webgl/renderNodes/BatchHandler.js
- src/renderer/webgl/renderNodes/BatchHandlerPointLight.js
- src/renderer/webgl/renderNodes/BatchHandlerQuad.js
- src/renderer/webgl/renderNodes/BatchHandlerTriFlat.js
- src/renderer/webgl/renderNodes/Camera.js
- src/renderer/webgl/renderNodes/FillRect.js
- src/renderer/webgl/renderNodes/FillTri.js
- src/renderer/webgl/renderNodes/ListCompositor.js
- src/renderer/webgl/renderNodes/RebindContext.js
- src/renderer/webgl/renderNodes/RenderNodeManager.js
- src/renderer/webgl/renderNodes/ShaderQuad.js
- src/renderer/webgl/renderNodes/YieldContext.js
- src/renderer/webgl/renderNodes/filters/BaseFilterShader.js
- src/renderer/webgl/renderNodes/filters/FilterBlur.js
- src/renderer/webgl/renderNodes/filters/FilterGradientMap.js
- src/renderer/webgl/renderNodes/filters/FilterParallelFilters.js
- src/renderer/webgl/renderNodes/filters/FilterSampler.js
- src/renderer/webgl/renderNodes/filters/FilterVignette.js
- src/renderer/webgl/renderNodes/index.js
- src/renderer/webgl/renderNodes/submitter/SubmitterQuad.js
- src/renderer/webgl/renderNodes/submitter/SubmitterTile.js
- src/renderer/webgl/renderNodes/submitter/SubmitterTileSprite.js
- src/renderer/webgl/renderNodes/typedefs/BatchHandlerConfig.js
- src/renderer/webgl/renderNodes/typedefs/BatchHandlerQuadRenderOptions.js
- src/renderer/webgl/shaders/FilterGradientMap-frag.js
- src/renderer/webgl/shaders/FilterVignette-frag.js
- src/renderer/webgl/shaders/FilterWipe-frag.js
- src/renderer/webgl/shaders/Multi-frag.js
- src/renderer/webgl/shaders/Multi-vert.js
- src/renderer/webgl/shaders/TilemapGPULayer-frag.js
- src/renderer/webgl/shaders/TilemapGPULayer-vert.js
- src/renderer/webgl/shaders/index.js
- src/renderer/webgl/shaders/src/FilterGradientMap.frag
- src/renderer/webgl/shaders/src/FilterVignette.frag
- src/renderer/webgl/shaders/src/FilterWipe.frag
- src/renderer/webgl/shaders/src/Multi.frag
- src/renderer/webgl/shaders/src/Multi.vert
- src/renderer/webgl/shaders/src/TilemapGPULayer.frag
- src/renderer/webgl/shaders/src/TilemapGPULayer.vert
- src/renderer/webgl/typedefs/WebGLAttributeBufferLayout.js
- src/renderer/webgl/wrappers/index.js
- src/structs/RTree.js

</details>



The Pipeline System in Phaser v4 is a redesigned, graph-based rendering architecture centered around the `RenderNode` and `DrawingContext`. Unlike the fixed-function pipelines of previous versions, v4 uses a tree of specialized nodes to manage everything from camera orchestration and batching to complex filter chains and post-processing.

## Core Architecture

The system is managed by the `RenderNodeManager`, which handles the lifecycle, caching, and execution of `RenderNode` instances.

### RenderNode Manager
The `RenderNodeManager` creates and provides access to all nodes. It supports lazy construction of built-in nodes and allows for custom node registration [src/renderer/webgl/renderNodes/RenderNodeManager.js:81-95](). It also manages the `maxParallelTextureUnits`, which determines multi-texture batching performance [src/renderer/webgl/renderNodes/RenderNodeManager.js:121-139]().

```mermaid
classDiagram
    class RenderNodeManager {
        +renderer: WebGLRenderer
        +maxParallelTextureUnits: number
        +nodes: Object
        +getNode(name)
        +addNode(name, node)
        +addNodeConstructor(name, constructor)
        +debugToString()
    }
    class RenderNode {
        +name: string
        +manager: RenderNodeManager
        +renderer: WebGLRenderer
        +run(drawingContext, ...args)
    }
    RenderNodeManager "1" *-- "many" RenderNode : manages
```

Sources: [src/renderer/webgl/renderNodes/RenderNodeManager.js:103-153](), [src/renderer/webgl/renderNodes/RenderNode.js:12-30]()

### The Rendering Graph
Rendering in v4 is a traversal of the node graph. The root is typically a `Camera` node, which uses a `ListCompositor` to iterate through game objects.

```mermaid
flowchart TD
    CameraNode["Camera Node"] --> ListCompositor["ListCompositor Node"]
    ListCompositor --> Submitter["Submitter Nodes (e.g. SubmitterQuad)"]
    Submitter --> BatchHandler["BatchHandler Nodes (e.g. BatchHandlerQuad)"]
    
    subgraph "Logic to Code Entity Space"
    CameraNode -- "implements" --> CameraJS["src/renderer/webgl/renderNodes/Camera.js"]
    ListCompositor -- "implements" --> ListCompositorJS["src/renderer/webgl/renderNodes/ListCompositor.js"]
    BatchHandler -- "implements" --> BatchHandlerJS["src/renderer/webgl/renderNodes/BatchHandler.js"]
    end
```

Sources: [src/renderer/webgl/renderNodes/Camera.js:59-83](), [src/renderer/webgl/renderNodes/ListCompositor.js:12-40](), [src/renderer/webgl/renderNodes/RenderNodeManager.js:56-61]()

## Camera Render Node

The `Camera` node is the primary orchestrator of the rendering pipeline for a single Phaser Camera. It handles background clearing, child rendering, and isolation for filters [src/renderer/webgl/renderNodes/Camera.js:22-38]().

- **Isolation**: If a camera has filters, a non-opaque alpha, or `forceComposite` set, it allocates a temporary framebuffer from the `drawingContextPool` [src/renderer/webgl/renderNodes/Camera.js:131-142]().
- **Filter Chains**: It processes `internal` filters (applied to contents) and `external` filters (applied to the final camera quad) [src/renderer/webgl/renderNodes/Camera.js:137-141]().
- **Flash/Fade**: It uses the `FillCamera` node to draw post-render overlays [src/renderer/webgl/renderNodes/Camera.js:65-74]().
- **Composition**: The final result is drawn back to the parent context using `BatchHandlerQuadSingle` [src/renderer/webgl/renderNodes/Camera.js:54-63]().

Sources: [src/renderer/webgl/renderNodes/Camera.js:47-95](), [src/renderer/webgl/renderNodes/Camera.js:120-165]()

## Batching and Submitters

Phaser v4 separates the logic of *what* to draw from *how* to batch it.

### Submitter Nodes
Submitters (like `SubmitterQuad`) receive high-level data from Game Objects (e.g., a Sprite's frame and transform) and translate them into vertex data for a `BatchHandler` [src/renderer/webgl/renderNodes/submitter/SubmitterQuad.js:24-40]().

### Batch Handlers
Batch Handlers manage the actual WebGL buffers and draw calls. They determine when a batch must be "flushed" (e.g., when a texture limit is reached or a shader changes) [src/renderer/webgl/renderNodes/RenderNodeManager.js:90-92]().

| Batch Handler | Purpose |
|---|---|
| `BatchHandlerQuad` | Standard batching for 4-vertex quads (Sprites, Images) [src/renderer/webgl/renderNodes/BatchHandlerQuad.js:15-25]() |
| `BatchHandlerStrip` | For triangle strips (Ropes) [src/renderer/webgl/renderNodes/BatchHandlerStrip.js:17-25]() |
| `BatchHandlerTriFlat` | For flat-colored triangles (Graphics) [src/renderer/webgl/renderNodes/BatchHandlerTriFlat.js:19-25]() |
| `BatchHandlerPointLight` | Specialized batcher for the PointLight game object [src/renderer/webgl/renderNodes/BatchHandlerPointLight.js:14-25]() |

Sources: [src/renderer/webgl/renderNodes/RenderNodeManager.js:14-20](), [src/renderer/webgl/renderNodes/index.js:15-21]()

## The Filter System

Filters in v4 (replacing v3 FX) are integrated directly into the `RenderNode` graph via the `FilterList` component [src/gameobjects/components/FilterList.js:31-37]().

### Internal vs External Filters
- **Internal**: Applied to the camera contents before they are drawn to the parent context. These match the object/view being filtered [src/gameobjects/components/FilterList.js:58-64]().
- **External**: Applied to the camera output after it has been placed into scene coordinate space. These are full-screen and can be more expensive [src/gameobjects/components/FilterList.js:65-80]().

### Filter Execution Flow
Filters are stacked and applied in the order of the `FilterList` [src/gameobjects/components/FilterList.js:82-83]().

```mermaid
sequenceDiagram
    participant GO as GameObject
    participant CN as CameraNode (RenderNode)
    participant LC as ListCompositor
    participant BH as BatchHandler
    
    GO->>CN: run()
    CN->>LC: run(children)
    LC->>BH: batch vertices
    CN->>CN: apply internal filters
    CN->>CN: apply external filters
    CN->>BH: draw final quad to parent
```

Sources: [src/renderer/webgl/renderNodes/Camera.js:120-142](), [src/gameobjects/components/FilterList.js:60-69]()

## Data Flow: Sprite to Screen

This diagram maps the path from a Game Object to the final GPU draw call.

```mermaid
flowchart LR
    Sprite["Sprite.renderWebGL()"] --> Submitter["SubmitterQuad.run()"]
    Submitter --> Transformer["TransformerImage.run()"]
    Transformer --> Submitter
    Submitter --> Batch["BatchHandlerQuad.add()"]
    Batch -- "if full" --> Flush["BatchHandlerQuad.flush()"]
    Flush --> GL["gl.drawElements()"]

    subgraph "Code Entity Space"
    Submitter -- "is" --> SubmitterQuad["src/renderer/webgl/renderNodes/submitter/SubmitterQuad.js"]
    Transformer -- "is" --> TransformerImage["src/renderer/webgl/renderNodes/transformer/TransformerImage.js"]
    Batch -- "is" --> BatchHandlerQuad["src/renderer/webgl/renderNodes/BatchHandlerQuad.js"]
    end
```

Sources: [src/renderer/webgl/renderNodes/submitter/SubmitterQuad.js:24-40](), [src/renderer/webgl/renderNodes/RenderNodeManager.js:59-65](), [src/renderer/webgl/renderNodes/index.js:62-72]()

## Standalone Renderers
Some complex objects, like `DOMElement` or `Extern`, bypass parts of the pipeline to handle unique requirements. 

- **DOMElement**: Renders via the DOM container positioned over the canvas [src/gameobjects/domelement/DOMElement.js:32-34](). It is managed via `DOMElementRender` mixin [src/gameobjects/domelement/DOMElement.js:115]().
- **Extern**: Allows for 3rd party WebGL code, flushing the current batch and providing a clean state for custom shaders [src/gameobjects/extern/Extern.js:17-23]().

Sources: [src/gameobjects/domelement/DOMElement.js:124-131](), [src/gameobjects/extern/Extern.js:14-27]()

---

# Page: Shader System

# Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/display/ColorRamp.js
- src/display/RGB.js
- src/display/color/Interpolate.js
- src/display/index.js
- src/display/shader/BaseShader.js
- src/filters/Quantize.js
- src/filters/typedefs/QuantizeConfig.js
- src/gameobjects/gradient/Gradient.js
- src/gameobjects/shader/Shader.js
- src/gameobjects/shader/ShaderCanvasRenderer.js
- src/gameobjects/shader/ShaderCreator.js
- src/gameobjects/shader/ShaderFactory.js
- src/gameobjects/shader/ShaderRender.js
- src/gameobjects/shader/ShaderWebGLRenderer.js
- src/renderer/webgl/ProgramManager.js
- src/renderer/webgl/Utils.js
- src/renderer/webgl/parameters/WebGLBlendParametersFactory.js
- src/renderer/webgl/parameters/WebGLGlobalParametersFactory.js
- src/renderer/webgl/parameters/WebGLStencilParametersFactory.js
- src/renderer/webgl/renderNodes/BatchHandler.js
- src/renderer/webgl/renderNodes/BatchHandlerPointLight.js
- src/renderer/webgl/renderNodes/BatchHandlerTriFlat.js
- src/renderer/webgl/renderNodes/ShaderQuad.js
- src/renderer/webgl/renderNodes/filters/BaseFilter.js
- src/renderer/webgl/renderNodes/filters/FilterQuantize.js
- src/renderer/webgl/renderNodes/typedefs/BatchHandlerConfig.js
- src/renderer/webgl/shaders/FilterQuantize-frag.js
- src/renderer/webgl/shaders/Gradient-frag.js
- src/renderer/webgl/shaders/Multi-frag.js
- src/renderer/webgl/shaders/Multi-vert.js
- src/renderer/webgl/shaders/Ramp-glsl.js
- src/renderer/webgl/shaders/TilemapGPULayer-vert.js
- src/renderer/webgl/shaders/src/FilterQuantize.frag
- src/renderer/webgl/shaders/src/Gradient.frag
- src/renderer/webgl/shaders/src/Multi.frag
- src/renderer/webgl/shaders/src/Multi.vert
- src/renderer/webgl/shaders/src/Ramp.glsl
- src/renderer/webgl/shaders/src/TilemapGPULayer.vert
- src/time/Timeline.js
- src/time/typedefs/TimelineEvent.js
- src/time/typedefs/TimelineEventConfig.js

</details>



The Phaser Shader System provides a way to use custom WebGL shaders within your game. It allows you to create visual effects that would be impossible with standard sprites and images. This document covers the Shader Game Object, `BaseShader` resources, GLSL file loading, and the underlying `ProgramManager`.

## Overview

The Shader System in Phaser v4 has been redesigned to use a more modular architecture involving `RenderNodes`. A `Shader` Game Object acts as a wrapper around a `ShaderQuad` render node, separating the scene-graph logic from the GPU execution logic.

Title: Shader System Architecture
```mermaid
flowchart TD
    A["Shader (GameObject)"] -- "owns" --> B["ShaderQuad (RenderNode)"]
    B -- "requests" --> C["ProgramManager"]
    C -- "compiles" --> D["WebGLProgram"]
    
    E["BaseShader (Resource)"] -- "source for" --> A
    F["LoaderPlugin.glsl"] -- "creates" --> E
    
    A -- "manages" --> G["Uniforms"]
    G -- "default" --> H["uProjectionMatrix"]
    G -- "custom" --> I["setupUniforms()"]
    
    A -- "optional" --> J["setRenderToTexture()"]
    J -- "uses" --> K["DrawingContext"]
    K -- "targets" --> L["WebGLTextureWrapper"]
```

Sources: [src/gameobjects/shader/Shader.js:17-53](), [src/gameobjects/shader/Shader.js:145-152](), [src/gameobjects/shader/Shader.js:178-185]()

## BaseShader Resource

A `BaseShader` is a resource class that contains the raw GLSL code for a shader. These are stored in the Shader Cache and are typically created by the GLSL File Loader.

- **key**: Unique identifier within the cache [src/display/shader/BaseShader.js:41-48]().
- **fragmentSrc**: The raw string containing the fragment shader source [src/display/shader/BaseShader.js:50-59]().
- **vertexSrc**: The raw string containing the vertex shader source [src/display/shader/BaseShader.js:61-70]().
- **uniforms**: Default uniform values associated with this shader [src/display/shader/BaseShader.js:72-81]().

Sources: [src/display/shader/BaseShader.js:35-83]()

## Shader Game Object

The `Shader` Game Object allows you to render a fragment shader as a rectangular quad in the world. It supports standard transformations like scaling, rotation, and positioning.

### Initialization and Config
When creating a `Shader`, you can provide a `ShaderQuadConfig`. If a string is provided, it is treated as the `fragmentKey` to look up in the Shader Cache [src/gameobjects/shader/Shader.js:120-123]().

```javascript
// Example creation via Factory
this.add.shader({
    fragmentKey: 'plasma',
    setupUniforms: (setUniform, drawingContext) => {
        setUniform('uTime', drawingContext.renderer.game.loop.getDuration());
    }
}, 400, 300, 512, 512);
```

### Key Functions and Components
- `setUniform(key, value)`: Sets a uniform value on the underlying `renderNode` [src/gameobjects/shader/Shader.js:246-261]().
- `setRenderToTexture(key)`: Redirects the shader output to a custom `DrawingContext` and `WebGLTextureWrapper` instead of the screen [src/gameobjects/shader/Shader.js:424-471]().
- `setupUniforms`: A callback function that runs every time the shader renders, allowing for dynamic uniform updates [src/gameobjects/shader/Shader.js:153-153]().
- `textures`: An array of `Phaser.Textures.Texture` objects bound to the shader (mapped to `iChannel0` through `iChannelN`) [src/gameobjects/shader/Shader.js:133-142]().

Sources: [src/gameobjects/shader/Shader.js:117-164](), [src/gameobjects/shader/Shader.js:246-261](), [src/gameobjects/shader/ShaderFactory.js:35-38]()

## Internal Shaders and Templates

Phaser uses internal template shaders for batching and specialized rendering. These often include the `#pragma phaserTemplate` directive, which the `ProgramManager` uses to inject code dynamically.

### The Multi Shader
The `Multi` shader is the primary shader used for batched rendering (Sprites, Images, etc.). 
- **Vertex Attributes**: `inPosition`, `inTexCoord`, `inTexDatum`, `inTintEffect`, `inTint` [src/renderer/webgl/shaders/src/Multi.vert:18-22]().
- **Varyings**: Transfers texture coordinates and tint data to the fragment stage [src/renderer/webgl/shaders/src/Multi.vert:24-27]().

### Specialized Shaders
- **TilemapGPULayer**: Optimized for rendering large tilemaps on the GPU [src/renderer/webgl/shaders/src/TilemapGPULayer.vert:1-40]().
- **Ramp Shader**: Used for color mapping and gradient effects, featuring functions like `getRampAt` and `ditherIGN` [src/renderer/webgl/shaders/src/Ramp.glsl:1-247]().
- **FilterQuantize**: A fragment shader for color quantization effects [src/renderer/webgl/shaders/src/FilterQuantize.frag:1-20]().

Sources: [src/renderer/webgl/shaders/src/Multi.vert:1-43](), [src/renderer/webgl/shaders/src/Ramp.glsl:228-247](), [src/renderer/webgl/shaders/src/FilterQuantize.frag:1-20]()

## ProgramManager

The `ProgramManager` is the central authority for WebGL program lifecycles. It compiles, links, and caches programs to avoid redundant GPU operations.

Title: Program Compilation Sequence
```mermaid
sequenceDiagram
    participant S as "Shader (GameObject)"
    participant SQ as "ShaderQuad (RenderNode)"
    participant PM as "ProgramManager"
    participant GL as "WebGL Context"

    S->>SQ: run(drawingContext)
    SQ->>PM: getProgram(config)
    alt Program not cached
        PM->>PM: parseTemplates(vertexSrc, fragmentSrc)
        PM->>GL: createShader & compileShader
        PM->>GL: createProgram & linkProgram
        PM->>PM: store in programCache
    end
    PM-->>SQ: WebGLProgram
    SQ->>GL: useProgram(program)
```

Sources: [src/renderer/webgl/ProgramManager.js:1-100](), [src/gameobjects/shader/ShaderWebGLRenderer.js:21-48]()

## Rendering Data Flow

The `ShaderWebGLRenderer` bridges the Scene's display list and the WebGL pipeline.

1. **Submission**: The `Shader` object is submitted to the renderer [src/gameobjects/shader/ShaderWebGLRenderer.js:25-25]().
2. **Context Switching**: If `drawingContext` is present (Render-to-Texture), the renderer pushes this context to the `DrawingContext` stack [src/gameobjects/shader/ShaderWebGLRenderer.js:27-40]().
3. **Execution**: The `ShaderQuad.run()` method is invoked. It sets up attributes, uniforms via `setupUniforms`, and performs the `gl.drawArrays` call [src/gameobjects/shader/ShaderWebGLRenderer.js:42-42]().
4. **Restoration**: The renderer pops the `DrawingContext`, returning to the previous framebuffer [src/gameobjects/shader/ShaderWebGLRenderer.js:44-47]().

Sources: [src/gameobjects/shader/ShaderWebGLRenderer.js:21-50](), [src/gameobjects/shader/ShaderRender.js:1-20]()

## Implementation Details

| Entity | Role |
|-------|------|
| `Shader` | High-level Game Object with Transform, Visibility, and Depth components [src/gameobjects/shader/Shader.js:102-115](). |
| `BaseShader` | Data container for GLSL strings and metadata [src/display/shader/BaseShader.js:35-73](). |
| `ShaderQuad` | Specialized `RenderNode` that handles the vertex buffer and draw calls for a single quad [src/gameobjects/shader/Shader.js:151-151](). |
| `ProgramManager` | Compiles GLSL and manages `WebGLProgram` instances [src/renderer/webgl/ProgramManager.js:1-50](). |
| `DrawingContext` | Manages WebGL state, including viewport and framebuffer targets [src/gameobjects/shader/Shader.js:167-174](). |
| `ShaderFactory` | Injects the `shader` method into `GameObjectFactory` [src/gameobjects/shader/ShaderFactory.js:35-38](). |

Sources: [src/gameobjects/shader/Shader.js:102-174](), [src/display/shader/BaseShader.js:35-73](), [src/gameobjects/shader/ShaderFactory.js:33-39]()

---

# Page: Filters and Post-Processing

# Filters and Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cameras/2d/typedefs/CameraPaddingWrapper.js
- src/filters/Barrel.js
- src/filters/Blend.js
- src/filters/Blur.js
- src/filters/Bokeh.js
- src/filters/ColorMatrix.js
- src/filters/CombineColorMatrix.js
- src/filters/Controller.js
- src/filters/Displacement.js
- src/filters/Glow.js
- src/filters/GradientMap.js
- src/filters/ImageLight.js
- src/filters/Key.js
- src/filters/Mask.js
- src/filters/NormalTools.js
- src/filters/PanoramaBlur.js
- src/filters/Shadow.js
- src/filters/Vignette.js
- src/filters/Wipe.js
- src/filters/index.js
- src/filters/typedefs/ImageLightConfig.js
- src/filters/typedefs/ImageLightSourceCallback.js
- src/filters/typedefs/KeyConfig.js
- src/filters/typedefs/NormalToolsConfig.js
- src/filters/typedefs/NormalToolsSourceCallback.js
- src/filters/typedefs/PanoramaBlurConfig.js
- src/gameobjects/components/FilterList.js
- src/gameobjects/index.js
- src/renderer/webgl/const.js
- src/renderer/webgl/index.js
- src/renderer/webgl/renderNodes/Camera.js
- src/renderer/webgl/renderNodes/FillRect.js
- src/renderer/webgl/renderNodes/FillTri.js
- src/renderer/webgl/renderNodes/RebindContext.js
- src/renderer/webgl/renderNodes/RenderNodeManager.js
- src/renderer/webgl/renderNodes/YieldContext.js
- src/renderer/webgl/renderNodes/filters/BaseFilterShader.js
- src/renderer/webgl/renderNodes/filters/FilterBlur.js
- src/renderer/webgl/renderNodes/filters/FilterGradientMap.js
- src/renderer/webgl/renderNodes/filters/FilterImageLight.js
- src/renderer/webgl/renderNodes/filters/FilterKey.js
- src/renderer/webgl/renderNodes/filters/FilterNormalTools.js
- src/renderer/webgl/renderNodes/filters/FilterPanoramaBlur.js
- src/renderer/webgl/renderNodes/filters/FilterParallelFilters.js
- src/renderer/webgl/renderNodes/filters/FilterSampler.js
- src/renderer/webgl/renderNodes/filters/FilterVignette.js
- src/renderer/webgl/renderNodes/filters/FilterWipe.js
- src/renderer/webgl/renderNodes/index.js
- src/renderer/webgl/shaders/FilterGradientMap-frag.js
- src/renderer/webgl/shaders/FilterImageLight-frag.js
- src/renderer/webgl/shaders/FilterKey-frag.js
- src/renderer/webgl/shaders/FilterNormalTools-frag.js
- src/renderer/webgl/shaders/FilterPanoramaBlur-frag.js
- src/renderer/webgl/shaders/FilterVignette-frag.js
- src/renderer/webgl/shaders/FilterWipe-frag.js
- src/renderer/webgl/shaders/index.js
- src/renderer/webgl/shaders/src/FilterGradientMap.frag
- src/renderer/webgl/shaders/src/FilterImageLight.frag
- src/renderer/webgl/shaders/src/FilterKey.frag
- src/renderer/webgl/shaders/src/FilterNormalTools.frag
- src/renderer/webgl/shaders/src/FilterPanoramaBlur.frag
- src/renderer/webgl/shaders/src/FilterVignette.frag
- src/renderer/webgl/shaders/src/FilterWipe.frag
- src/renderer/webgl/typedefs/WebGLAttributeBufferLayout.js
- src/renderer/webgl/wrappers/index.js
- src/structs/RTree.js

</details>



Phaser 4 introduces a unified **Filters** system that replaces the separate FX and BitmapMask systems from Phaser 3. This system is built directly into the WebGL `RenderNode` graph, allowing for efficient, stackable post-processing effects applied to Game Objects and Cameras.

## Filter Architecture

The filter system is divided into two main parts: **Controllers** (which hold the state and logic) and **RenderNodes** (which perform the actual WebGL operations).

### FilterList Component
Every Camera and Game Object (when enabled via `enableFilters()`) contains a `FilterList` component [src/gameobjects/components/FilterList.js:37-38](). This component manages a stack of `Phaser.Filters.Controller` instances [src/gameobjects/components/FilterList.js:124]().

### Internal vs. External Filters
The `FilterList` distinguishes between two rendering contexts:

| Type | Context | Behavior | Use Case |
| :--- | :--- | :--- | :--- |
| **Internal** | Object Space | Applied before the object's world transformation (rotation/scale) [src/gameobjects/components/FilterList.js:71-74](). | Effects that follow the object, like a glow on an animated sprite. |
| **External** | Camera Space | Applied after the object is transformed into the camera context [src/gameobjects/components/FilterList.js:75-76](). | Full-screen effects or masks that cover the entire view [src/gameobjects/components/FilterList.js:79-80](). |

### Implementation Flow
The `Phaser.Renderer.WebGL.RenderNodes.Camera` node orchestrates the filter pipeline [src/renderer/webgl/renderNodes/Camera.js:103-110]():
1. **Objects** render to a texture the size of the camera [src/gameobjects/components/FilterList.js:62]().
2. **Internal Filters** process that texture into new textures, applying effects [src/gameobjects/components/FilterList.js:63]().
3. The result is drawn to a context-sized texture, accounting for Camera transforms [src/gameobjects/components/FilterList.js:65-66]().
4. **External Filters** process this final texture [src/gameobjects/components/FilterList.js:67-68]().
5. The final output is drawn to the display [src/gameobjects/components/FilterList.js:69]().

**Sources:** [src/gameobjects/components/FilterList.js:57-82](), [src/filters/Controller.js:11-30](), [src/renderer/webgl/renderNodes/Camera.js:138-141]()

## Built-in Filter Types

Phaser 4 includes a comprehensive suite of filters, each with a corresponding Controller in `Phaser.Filters` and a RenderNode in `Phaser.Renderer.WebGL.RenderNodes` [src/renderer/webgl/renderNodes/RenderNodeManager.js:29-54]().

### Core Visual Effects
*   **Glow**: Creates a soft, luminous halo. Uses stochastic sampling for high-quality corners [src/filters/Glow.js:16-37]().
*   **Blur**: Standard Gaussian-style blurring, available in Low, Med, and High quality variants [src/renderer/webgl/renderNodes/RenderNodeManager.js:32-35]().
*   **Shadow**: Renders a drop shadow or inner shadow based on the object's alpha [src/gameobjects/components/FilterList.js:26]().
*   **Vignette**: Darkens the corners of the view [src/gameobjects/components/FilterList.js:28]().
*   **Bloom**: A combination of blur and additive blending (implemented via `FilterList` presets).

### Technical & Utility Filters
*   **Mask**: Uses a texture or another Game Object as an alpha mask [src/filters/Mask.js:17-25](). Supports inversion and automatic updates if the mask object changes [src/filters/Mask.js:21-27]().
*   **ColorMatrix**: Performs color grading, grayscale, sepia, and hue rotation [src/filters/ColorMatrix.js:13]().
*   **Displacement**: Uses a map texture to warp the pixels of the input [src/filters/Displacement.js:15]().
*   **Key**: Performs chroma-keying (green-screen) effects [src/filters/Key.js:19]().
*   **Wipe**: Transition effect that reveals or hides pixels based on a direction or texture [src/filters/Wipe.js:29]().

### Advanced Rendering
*   **ImageLight**: Implements Image Based Lighting (IBL). Uses a panorama environment map and a normal map to simulate reflections [src/filters/ImageLight.js:18-28]().
*   **GradientMap**: Maps input luminosity to a `ColorRamp` [src/filters/GradientMap.js:17]().
*   **NormalTools**: Utilities for manipulating normal maps in real-time [src/filters/NormalTools.js:21]().

**Sources:** [src/gameobjects/components/FilterList.js:8-29](), [src/renderer/webgl/renderNodes/RenderNodeManager.js:29-54](), [src/filters/Mask.js:66-75]()

## System Integration Diagram

The following diagram shows how `FilterList` coordinates with the `RenderNodeManager` to execute shaders.

### Filter Execution Logic
```mermaid
graph TD
    subgraph "GameObject_or_Camera"
        FL["FilterList (Component)"]
    end

    subgraph "Phaser_Filters_Space"
        C["Controller (Base Class)"]
        GlowC["Glow Controller"]
        MaskC["Mask Controller"]
    end

    subgraph "Phaser_Renderer_WebGL_RenderNodes_Space"
        RNM["RenderNodeManager"]
        GRN["FilterGlow (RenderNode)"]
        MRN["FilterMask (RenderNode)"]
        BFS["BaseFilterShader"]
    end

    FL -->|holds| GlowC
    FL -->|holds| MaskC
    GlowC -->|extends| C
    MaskC -->|extends| C

    GlowC -->|references_ID| RNM
    RNM -->|"getNode('FilterGlow')"| GRN
    RNM -->|"getNode('FilterMask')"| MRN
    
    GRN -->|extends| BFS
    MRN -->|extends| BFS
    
    BFS -->|executes| SimpleTextureVert["SimpleTexture-vert.js"]
    GRN -->|executes| GlowShader["FilterGlow-frag.js"]
    MRN -->|executes| MaskShader["FilterMask-frag.js"]
```
**Sources:** [src/gameobjects/components/FilterList.js:99-125](), [src/renderer/webgl/renderNodes/RenderNodeManager.js:143-156](), [src/filters/Controller.js:24-30](), [src/renderer/webgl/renderNodes/filters/BaseFilterShader.js:47-50]()

## Data Encoding: ColorRamp and Shaders

Filters like `GradientMap` and the `Gradient` Game Object [src/gameobjects/index.js:133]() rely on complex color data. Phaser 4 uses a specialized encoding system to pass `ColorRamp` data to the GPU via textures.

### ColorRamp Encoding
A `ColorRamp` consists of multiple `ColorBand` objects. To avoid expensive uniform updates, the ramp is encoded into a `dataTexture`:
1.  **Numbers** are encoded in "RG.BA" form.
2.  **Binary Tree**: The texture contains a symmetrical tree of band ranges for fast O(log n) lookup in the shader.
3.  **Ramp Shader Snippet**: Shaders include `Ramp.glsl` [src/renderer/webgl/shaders/index.js:60]() which provides `getBand()` and `getRampAt()` functions to decode this texture.

### Shader Data Flow
```mermaid
graph LR
    subgraph "CPU_Space"
        CR["ColorRamp"]
        CB["ColorBand"]
        CR -->|contains| CB
        CR -->|"encode()"| DT["Data Texture (RGBA)"]
    end

    subgraph "GPU_Shader_(Ramp.glsl)"
        US["uniform sampler2D uRampTexture"]
        GB["getBand(progress)"]
        GR["getRampAt(progress)"]
        
        DT -.-> US
        US --> GB
        GB --> GR
        GR -->|"Final Color"| FragColor["gl_FragColor"]
    end
```
**Sources:** [src/renderer/webgl/shaders/index.js:60](), [src/gameobjects/components/FilterList.js:17](), [src/renderer/webgl/shaders/FilterGradientMap-frag.js]()

## Parallel Filters
The `FilterParallelFilters` node [src/renderer/webgl/renderNodes/RenderNodeManager.js:47]() allows multiple filters to be executed in a single pass if their shaders are compatible. This reduces the number of draw calls and texture swaps (ping-ponging) required for complex effects.

**Sources:** [src/renderer/webgl/renderNodes/RenderNodeManager.js:47](), [src/gameobjects/components/FilterList.js:51]()

## Padding and Bounds
Filters that sample neighboring pixels (like Blur or Glow) require extra space around the object to prevent "clipping" at the texture edges [src/filters/Glow.js:21-24]().
*   **Padding Override**: Controllers can have a manual `paddingOverride` [src/filters/Controller.js:71]().
*   **Automatic Padding**: Use `getPaddingCeil` [src/filters/Controller.js:152]() to ensure the rendering texture is large enough to accommodate the filter's kernel size.

**Sources:** [src/filters/Controller.js:71-83](), [src/filters/Glow.js:50-51](), [src/filters/Controller.js:152-168]()

---

# Page: Lighting System

# Lighting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/components/Lighting.js
- src/gameobjects/lights/Light.js
- src/gameobjects/lights/LightsManager.js
- src/gameobjects/lights/LightsPlugin.js
- src/gameobjects/pointlight/PointLight.js
- src/gameobjects/pointlight/PointLightCreator.js
- src/gameobjects/pointlight/PointLightFactory.js
- src/gameobjects/pointlight/PointLightRender.js
- src/renderer/webgl/renderNodes/BatchHandlerQuad.js
- src/renderer/webgl/renderNodes/submitter/SubmitterQuad.js
- src/renderer/webgl/renderNodes/submitter/SubmitterTile.js
- src/renderer/webgl/renderNodes/submitter/SubmitterTileSprite.js
- src/renderer/webgl/renderNodes/typedefs/BatchHandlerQuadRenderOptions.js
- src/renderer/webgl/shaders/PointLight-frag.js
- src/renderer/webgl/shaders/PointLight-vert.js
- src/renderer/webgl/shaders/TilemapGPULayer-frag.js
- src/renderer/webgl/shaders/src/PointLight.frag
- src/renderer/webgl/shaders/src/PointLight.vert
- src/renderer/webgl/shaders/src/TilemapGPULayer.frag

</details>



The Lighting System in Phaser provides two distinct approaches to illumination: a deferred-style **Lighting Manager** that interacts with Game Objects via normal maps, and a specialized **Point Light** Game Object that uses a dedicated shader for high-performance localized effects.

## 1. Lights Manager and the Light Class

The `LightsManager` is responsible for managing all `Light` objects within a Scene and controlling the global `ambientColor` [src/gameobjects/lights/LightsManager.js:25-29](). It is created automatically by the Scene Systems and is accessed via `this.lights` [src/gameobjects/lights/LightsManager.js:28](). To use the system, it must be enabled using `this.lights.enable()` [src/gameobjects/lights/LightsManager.js:150-159]().

### 1.1 The Light Class
A `Light` is a 2D point light source that affects Game Objects with the `Lighting` component enabled. It extends `Phaser.Geom.Circle` and includes components for visibility, origin, and scroll factors [src/gameobjects/lights/Light.js:28-55]().

*   **Color & Intensity**: Managed via `Phaser.Display.RGB` and a scalar `intensity` value which scales the overall brightness [src/gameobjects/lights/Light.js:63-80]().
*   **Z-Depth**: A `z` property determines the "height" of the light, which affects the relief effect when interacting with normal maps. Lit game objects are considered to be at `z=0`. If `z` is larger than the light's radius, it will not affect them [src/gameobjects/lights/Light.js:82-101]().
*   **Culling**: The manager automatically culls lights that do not intersect with the camera view or exceed the `maxLights` limit defined in the Game Config [src/gameobjects/lights/LightsManager.js:35-40]().

### 1.2 Data Flow: Light to Shader
```mermaid
graph TD
    subgraph "Scene Space"
        LM["LightsManager"]
        L["Light Object"]
        LM -- "manages" --> L
    end

    subgraph "Render Pipeline"
        BHQ["BatchHandlerQuad"]
        MDL["MakeDefineLights"]
        MAL["MakeApplyLighting"]
        MGN["MakeGetNormalFromMap"]
    end

    L -- "Position/Color/Radius/Z" --> BHQ
    BHQ -- "Injects Uniforms" --> MDL
    MDL -- "Fragment Shader" --> MGN
    MGN -- "Normal Sampling" --> MAL
    MAL -- "Per-Pixel Light" --> FS["Fragment Shader Output"]
```
Sources: [src/gameobjects/lights/LightsManager.js:46-101](), [src/renderer/webgl/renderNodes/BatchHandlerQuad.js:114-133]()

---

## 2. Point Light Game Object

The `PointLight` Game Object is a specialized visual element that renders a light-like effect using a custom shader. Unlike the `Light` class, it does not interact with other Game Objects or normal maps; it is a standalone visual effect [src/gameobjects/lights/LightsManager.js:108-115]().

### 2.1 Technical Characteristics
*   **Custom Shader**: Uses `PointLight-vert.js` and `PointLight-frag.js` for rendering a radial gradient with attenuation [src/renderer/webgl/shaders/PointLight-vert.js:1-28](), [src/renderer/webgl/shaders/PointLight-frag.js:1-25]().
*   **Batching**: For maximum performance, `PointLight` objects should be placed consecutively in the display list. They are managed by the `DefaultPointLightNodes` which utilizes a specific batching strategy [src/gameobjects/pointlight/PointLight.js:24-30](), [src/gameobjects/pointlight/PointLight.js:147-151]().
*   **Properties**: Includes `color` (as a `Phaser.Display.Color`), `radius`, `intensity`, and `attenuation` (the rate of light fall-off from the center) [src/gameobjects/pointlight/PointLight.js:95-128]().

| Property | Description | Code Reference |
| :--- | :--- | :--- |
| `radius` | The reach of the light effect in pixels. Updates width/height. | [src/gameobjects/pointlight/PointLight.js:162-176]() |
| `intensity` | Scalar multiplied by light colors during rendering. | [src/gameobjects/pointlight/PointLight.js:106-115]() |
| `attenuation` | Fall-off force from the center point. | [src/gameobjects/pointlight/PointLight.js:117-128]() |

Sources: [src/gameobjects/pointlight/PointLight.js:64-135](), [src/gameobjects/pointlight/PointLightFactory.js:51-54]()

---

## 3. Lighting Component Integration

Game Objects (such as Sprites or Images) integrate with the lighting system via the `Lighting` component [src/gameobjects/components/Lighting.js:22](). This component provides methods to enable per-pixel lighting and configure self-shadowing [src/gameobjects/components/Lighting.js:8-13]().

### 3.1 Normal Mapping
When `setLighting(true)` is called, the Game Object will respond to lights in the scene [src/gameobjects/components/Lighting.js:68-79](). It uses normal maps to calculate surface orientation. If a Game Object lacks a normal map, it defaults to a flat surface calculation [src/gameobjects/lights/Light.js:19-23]().

### 3.2 Self-Shadowing
The `Lighting` component supports `selfShadow` configuration. This uses the normal map to cast contact shadows on the object's own surface, creating an impression of depth [src/gameobjects/components/Lighting.js:41-50]().
*   **Penumbra**: Controls shadow sharpness [src/gameobjects/components/Lighting.js:93]().
*   **Diffuse Flat Threshold**: Determines the brightness level where diffuse lighting is considered flat [src/gameobjects/components/Lighting.js:94]().

### 3.3 Pipeline Execution
The v4 RenderNode system, specifically `SubmitterQuad`, resolves these settings before passing them to a `BatchHandler` [src/renderer/webgl/renderNodes/submitter/SubmitterQuad.js:97-104](). The `BatchHandlerQuad` uses `shaderAdditions` to build the lighting-capable shader:
1.  **MakeDefineLights**: Defines light structures and ambient uniforms [src/renderer/webgl/renderNodes/BatchHandlerQuad.js:128]().
2.  **MakeGetNormalFromMap**: Logic for extracting normals from the normal map texture [src/renderer/webgl/renderNodes/BatchHandlerQuad.js:131]().
3.  **MakeApplyLighting**: Lambertian lighting calculations applied to the fragment [src/renderer/webgl/renderNodes/BatchHandlerQuad.js:132]().

```mermaid
classDiagram
    class LightsManager {
        +lights: Light[]
        +ambientColor: RGB
        +maxLights: number
        +enable()
        +addLight()
    }
    class Light {
        +radius: number
        +color: RGB
        +intensity: number
        +z: number
        +zNormal: number
    }
    class LightingComponent {
        +lighting: boolean
        +selfShadow: object
        +setLighting(enable)
        +setSelfShadow(enabled, penumbra)
    }
    class SubmitterQuad {
        +batchHandler: string
        +run()
        -_lightingOptions: object
    }

    LightsManager "1" *-- "many" Light : manages
    SubmitterQuad ..> LightingComponent : reads state
    SubmitterQuad ..> LightsManager : fetches active lights
```
Sources: [src/gameobjects/lights/LightsManager.js:46-101](), [src/gameobjects/lights/Light.js:47-133](), [src/gameobjects/components/Lighting.js:22-60](), [src/renderer/webgl/renderNodes/submitter/SubmitterQuad.js:34-83]()

---

# Page: Textures and Assets

# Textures and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/loader/File.js
- src/loader/FileTypesManager.js
- src/loader/LoaderPlugin.js
- src/loader/MultiFile.js
- src/loader/const.js
- src/loader/filetypes/AudioFile.js
- src/loader/filetypes/AudioSpriteFile.js
- src/loader/filetypes/MultiAtlasFile.js
- src/loader/filetypes/PackFile.js
- src/loader/filetypes/PluginFile.js
- src/loader/filetypes/ScriptFile.js
- src/loader/index.js
- src/textures/Frame.js
- src/textures/Texture.js
- src/textures/TextureManager.js
- src/textures/TextureSource.js
- src/textures/const.js
- src/textures/index.js
- src/textures/parsers/Canvas.js
- src/textures/parsers/Image.js
- src/textures/parsers/JSONArray.js
- src/textures/parsers/JSONHash.js
- src/textures/parsers/SpriteSheet.js
- src/textures/parsers/SpriteSheetFromAtlas.js
- src/textures/parsers/UnityYAML.js

</details>



## Overview

The Textures and Assets system in Phaser manages the lifecycle of all external files and visual data used in a game. This system spans from the initial loading of raw files via the `LoaderPlugin` to the management of GPU-ready textures in the `TextureManager`. It also encompasses specialized data structures like Tilemaps for grid-based level design.

This page serves as a high-level entry point for these subsystems. For deep technical details, refer to the specific child pages.

## Asset Loading Pipeline

The `LoaderPlugin` handles the acquisition of external content such as Images, Sounds, JSON data, and Scripts. Each Scene in Phaser has its own instance of the Loader, accessible via the `this.load` property [[src/loader/LoaderPlugin.js:21-52]](). While each Scene manages its own queue, the resulting assets are placed into global, game-level caches like the `CacheManager` or `TextureManager`, making them accessible across all Scenes [[src/loader/LoaderPlugin.js:35-39]]().

The loader uses a variety of specialized `File` types (e.g., `ImageFile`, `AudioFile`) and `MultiFile` types (e.g., `MultiAtlasFile`, `AudioSpriteFile`) to handle complex assets that require multiple network requests or specific post-processing steps [[src/loader/File.js:18-28]](), [[src/loader/MultiFile.js:12-19]]().

### Loading Flow Diagram

```mermaid
graph TD
    subgraph "Scene Lifecycle"
        A["Scene.preload()"] --> B["LoaderPlugin.image() / .atlas() / .audio()"]
        B["LoaderPlugin methods"] --> C["LoaderPlugin.start()"]
    end

    subgraph "Loader Internals"
        C --> D["FileTypesManager.install()"]
        D --> E["File / MultiFile Instances"]
        E --> F["XHRLoader / Tag Loader"]
        F --> G["File.onProcess()"]
    end

    subgraph "Global Storage"
        G --> H["TextureManager (Images/Atlases)"]
        G --> I["CacheManager (JSON/XML/Audio)"]
    end
```
Sources: [[src/loader/LoaderPlugin.js:21-44]](), [[src/loader/File.js:33-64]](), [[src/loader/File.js:87-111]](), [[src/loader/LoaderPlugin.js:112-113]]().

For details on supported file types and custom loaders, see **[Asset Loading](#6.3)**.

## Texture Management

The `TextureManager` is a global singleton created when Phaser boots, responsible for creating, storing, and manipulating textures [[src/textures/TextureManager.js:34-54]](). It parses raw data from the loader into `Texture` objects, which contain one or more `TextureSource` objects and a collection of `Frame` objects [[src/textures/Texture.js:14-38]]().

### Texture Entity Relationship

```mermaid
classDiagram
    direction LR
    class "TextureManager" {
        +list: Object
        +get(key) Texture
        +addAtlas(key, source, data)
    }
    class "Texture" {
        +key: string
        +source: TextureSource[]
        +frames: Object
        +add(name, sourceIndex, x, y, w, h)
    }
    class "TextureSource" {
        +image: HTMLElement
        +glTexture: WebGLTextureWrapper
        +width: number
        +height: number
    }
    class "Frame" {
        +name: string
        +cutX: number
        +cutY: number
        +u0: number
        +v0: number
    }

    "TextureManager" "1" --o "many" "Texture" : manages
    "Texture" "1" --* "many" "TextureSource" : contains
    "Texture" "1" --* "many" "Frame" : defines
    "Frame" ..> "TextureSource" : references index
```
Sources: [[src/textures/TextureManager.js:100-100]](), [[src/textures/Texture.js:68-95]](), [[src/textures/TextureSource.js:40-79]](), [[src/textures/Frame.js:32-64]]().

### Key Texture Concepts
*   **TextureSource**: Wraps the actual pixel data (Image, Canvas, or Video) and manages the `WebGLTextureWrapper` used by the renderer. In WebGL mode, it creates and owns the wrapper uploaded to the GPU [[src/textures/TextureSource.js:14-25]]().
*   **Frame**: A rectangular sub-region of a `TextureSource`. It defines position, dimensions, and UV coordinates. Game Objects like Sprites reference a specific `Frame` to determine what to render [[src/textures/Frame.js:12-18]]().
*   **Parsers**: Specialized functions like `JSONArray` and `SpriteSheet` that slice a `TextureSource` into multiple `Frame` objects based on external data or grid configurations [[src/textures/parsers/JSONArray.js:10-23]](), [[src/textures/parsers/SpriteSheet.js:10-14]]().
*   **DynamicTexture**: A specialized texture that can be drawn to at runtime, acting as a dynamic render target for stamps and other drawing operations [[src/textures/TextureManager.js:12-12]](), [[src/textures/TextureManager.js:138-140]]().

For details on texture parsers, compressed textures, and dynamic textures, see **[Texture Management](#6.1)**.

## Tilemap System

Tilemaps allow for the creation of large levels using small, reusable "tiles." The system parses data from formats like Tiled JSON or CSV into a `Tilemap` object. This object manages `LayerData` and `Tile` instances, which are then rendered via `TilemapLayer` objects.

### Tilemap Components Overview

| Component | Description |
|-----------|-------------|
| **Tilemap** | The master container for map data, layers, and tilesets. |
| **Tileset** | Maps a range of tile IDs to a specific texture and its frames. |
| **Tile** | Represents a single cell in the map grid, containing ID and collision data. |
| **TilemapLayer** | A Game Object that renders a specific layer of the map. |

For details on tile manipulation, collision, and hexagonal maps, see **[Tilemap System](#6.2)**.

## System Interaction

The following diagram illustrates how the `LoaderPlugin`, `TextureManager`, and Game Objects interact to display an image:

```mermaid
sequenceDiagram
    participant Scene
    participant LP as LoaderPlugin
    participant TM as TextureManager
    participant GO as Sprite/Image
    
    Scene->>LP: load.image("hero", "hero.png")
    LP->>LP: XHRLoader.fetch()
    LP->>TM: addImage("hero", data)
    TM->>TM: new Texture("hero")
    TM->>TM: new Frame("__BASE")
    Scene->>GO: add.image(x, y, "hero")
    GO->>TM: get("hero")
    TM-->>GO: returns Texture
    GO->>GO: setFrame("__BASE")
```
Sources: [[src/loader/LoaderPlugin.js:96-100]](), [[src/textures/TextureManager.js:42-45]](), [[src/textures/Texture.js:143-148]]().

---

## Related Topics
*   **[Texture Management](#6.1)** — Deep dive into `Texture`, `Frame`, and texture parsers.
*   **[Tilemap System](#6.2)** — Detailed guide on tilesets, layers, and Tiled integration.
*   **[Asset Loading](#6.3)** — Comprehensive list of supported file types and `Loader` mechanics.

---

# Page: Texture Management

# Texture Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Phaser Compact Texture Atlas Format Specification/Phaser Compact Texture Atlas Format Specification.md](docs/Phaser Compact Texture Atlas Format Specification/Phaser Compact Texture Atlas Format Specification.md)
- src/cache/BaseCache.js
- src/cache/CacheManager.js
- src/cameras/controls/FixedKeyControl.js
- src/cameras/controls/SmoothedKeyControl.js
- src/cameras/controls/typedefs/FixedKeyControlConfig.js
- src/cameras/controls/typedefs/SmoothedKeyControlConfig.js
- src/loader/filetypes/CompressedTextureFile.js
- src/loader/filetypes/PCTAtlasFile.js
- src/loader/filetypes/index.js
- src/textures/CanvasTexture.js
- src/textures/Frame.js
- src/textures/Texture.js
- src/textures/TextureManager.js
- src/textures/TextureSource.js
- src/textures/const.js
- src/textures/index.js
- src/textures/parsers/AtlasXML.js
- src/textures/parsers/Canvas.js
- src/textures/parsers/Image.js
- src/textures/parsers/JSONArray.js
- src/textures/parsers/JSONHash.js
- src/textures/parsers/PCT.js
- src/textures/parsers/PCTDecode.js
- src/textures/parsers/SpriteSheet.js
- src/textures/parsers/SpriteSheetFromAtlas.js
- src/textures/parsers/UnityYAML.js
- src/textures/parsers/VerifyCompressedTexture.js
- src/textures/parsers/index.js
- src/textures/typedefs/PixelConfig.js
- src/textures/typedefs/SpriteSheetConfig.js
- src/textures/typedefs/SpriteSheetFromAtlasConfig.js
- src/textures/typedefs/index.js

</details>



The Texture Management system in Phaser is responsible for loading, creating, storing, and manipulating all textures used in a game. It serves as a centralized repository for all image assets, providing efficient access to textures and their frames for game objects like sprites, images, and UI elements.

## Core Architecture

The Texture Management system consists of several interdependent components that work together to provide a comprehensive texture handling solution.

### Component Hierarchy

```mermaid
classDiagram
    class TextureManager {
        +list: Object
        +game: Game
        +addDynamicTexture()
        +addCanvas()
        +get()
        +remove()
    }
    
    class Texture {
        +key: string
        +source: TextureSource[]
        +frames: Object
        +firstFrame: string
        +add()
        +get()
    }
    
    class TextureSource {
        +source: HTMLElement | WebGLTextureWrapper
        +image: HTMLElement
        +glTexture: WebGLTextureWrapper
        +width: number
        +height: number
        +scaleMode: number
    }
    
    class Frame {
        +name: string
        +cutX: number
        +cutY: number
        +cutWidth: number
        +cutHeight: number
        +u0/v0/u1/v1: number
    }
    
    class DynamicTexture {
        +commandBuffer: Array
        +renderer: Renderer
        +camera: Camera
        +render()
    }

    TextureManager "1" --> "*" Texture : manages
    Texture "1" --> "*" TextureSource : contains
    Texture "1" --> "*" Frame : defines
    Texture <|-- DynamicTexture : extends
    Texture <|-- CanvasTexture : extends
```

Sources: [src/textures/TextureManager.js:54-100](), [src/textures/Texture.js:39-95](), [src/textures/TextureSource.js:40-146](), [src/textures/Frame.js:32-147](), [src/textures/CanvasTexture.js:46-108]().

### Data Flow: Asset to Screen

```mermaid
flowchart TD
    subgraph "Creation Flow"
        Load["Loader.image / Loader.atlas"] --> Parse["Texture Parsers (JSONArray, SpriteSheet)"]
        Parse --> Create["TextureManager.addTexture"]
        Create --> AddFrames["Texture.add (Frame Creation)"]
        AddFrames --> Store["TextureManager.list"]
    end
    
    subgraph "Usage Flow"
        GameObj["Sprite / Image / TileSprite"] --> Request["TextureManager.get"]
        Request --> Lookup["Key Lookup"]
        Lookup --> Retrieve["Texture & Frame Reference"]
        Retrieve --> Render["Renderer (WebGL/Canvas)"]
    end
    
    Store --> Lookup
```

Sources: [src/textures/TextureManager.js:332-384](), [src/textures/TextureManager.js:238-256](), [src/textures/Texture.js:169-192]().

## Key Components

### TextureManager
The `TextureManager` is a global manager (usually accessed via `this.textures` in a Scene) that handles all textures. It is an `EventEmitter` and maintains a `list` of all `Texture` objects identified by unique string keys [src/textures/TextureManager.js:54-100]().

- **Boot Process**: During boot, it creates default textures like `__DEFAULT`, `__MISSING`, and `__WHITE` [src/textures/TextureManager.js:195-214]().
- **Lifecycle**: It provides methods to `remove` textures, which destroys all associated frames and sources [src/textures/TextureManager.js:282-311]().
- **Internal Tools**: It maintains a temporary canvas for pixel manipulation [src/textures/TextureManager.js:102-121]() and holds a `stamp` and `tileSprite` for internal drawing operations [src/textures/TextureManager.js:136-172]().

### Texture
A `Texture` consists of at least one `TextureSource` and a collection of `Frame` objects [src/textures/Texture.js:13-38]().
- Every texture has a `__BASE` frame representing the entire source [src/textures/Texture.js:20-21]().
- Multi-atlas textures can contain multiple `TextureSource` instances [src/textures/Texture.js:72-76]().
- **Smooth Pixel Art**: A v4 property `smoothPixelArt` allows for shader-based smoothing of upscaled pixel art [src/textures/Texture.js:130-141]().

### TextureSource
Encapsulates the raw pixel data, such as an `HTMLImageElement`, `HTMLCanvasElement`, or `HTMLVideoElement` [src/textures/TextureSource.js:14-29]().
- **WebGL Integration**: In WebGL mode, it creates and owns a `WebGLTextureWrapper` [src/textures/TextureSource.js:19-20]().
- **Resolution**: Handles the `resolution` of the source image [src/textures/TextureSource.js:108-115]().
- **Compressed Data**: Stores compression algorithm information if the source is a compressed texture [src/textures/TextureSource.js:95-105]().

### Frame
Defines a rectangular sub-region within a `TextureSource`. It stores `cutX`, `cutY`, and dimensions, as well as UV coordinates used by the renderer [src/textures/Frame.js:12-31]().
- **Trim**: Supports packed atlas frames where whitespace has been removed via `setTrim` [src/textures/Frame.js:456-489]().
- **Scaling**: Includes `setScale9` for Nine-Slice rendering borders [src/textures/Frame.js:536-559]().

## Texture Types

### CanvasTexture
A specialized texture backed by an `HTMLCanvasElement`. It provides a `context` for 2D drawing operations [src/textures/CanvasTexture.js:15-33]().
- **Refresh**: In WebGL, `refresh()` must be called after canvas modifications to re-upload the texture to the GPU [src/textures/CanvasTexture.js:21-25]().
- **Data Views**: Provides `imageData`, `data` (Uint8ClampedArray), and `pixels` (Uint32Array) for direct pixel access [src/textures/CanvasTexture.js:110-170]().

### DynamicTexture
A powerful texture type that allows drawing textures, frames, and Game Objects directly to it.
- **Internal Camera**: Features its own `Camera` to transform objects drawn to it.
- **Rendering**: Unlike standard textures, it can act as a render target for complex drawing operations [src/textures/DynamicTexture.js:12-25]().

## Texture Parsers

Phaser includes several parsers to handle different data formats during the asset loading and texture creation phase:

| Parser | Description | File |
| :--- | :--- | :--- |
| `JSONArray` | Parses Texture Packer JSON Array format. | [src/textures/parsers/JSONArray.js:24-118]() |
| `JSONHash` | Parses Texture Packer JSON Hash format. | [src/textures/parsers/JSONHash.js:24-122]() |
| `SpriteSheet` | Parses a grid of uniform frames. | [src/textures/parsers/SpriteSheet.js:36-123]() |
| `SpriteSheetFromAtlas` | Extracts a SpriteSheet from a single frame within an atlas. | [src/textures/parsers/SpriteSheetFromAtlas.js:32-183]() |
| `UnityYAML` | Parses Unity Texture Meta files. | [src/textures/parsers/UnityYAML.js:13-23]() |
| `PCT` | Parses Phaser Compact Texture Atlas format. | [src/textures/parsers/PCT.js:13-23]() |

Sources: [src/textures/parsers/index.js:11-25]().

## Compressed Textures

Phaser 4 supports GPU-native compressed formats (PVR, KTX) via `CompressedTextureFile` [src/loader/filetypes/CompressedTextureFile.js:23-31]().
- **Format Selection**: Automatically selects the best format supported by the user's GPU (ASTC, S3TC, ETC, PVRTC) at load time [src/loader/filetypes/CompressedTextureFile.js:25-27]().
- **Multi-Atlas Support**: Can parse multi-atlas manifests to dynamically queue multiple compressed textures and normal maps [src/loader/filetypes/CompressedTextureFile.js:115-186]().
- **Parsers**: Uses `KTXParser` and `PVRParser` to extract header information and mipmap levels [src/loader/filetypes/CompressedTextureFile.js:15-19]().

## Implementation Details

### WebGL Texture Wrapping
Phaser 4 uses `WebGLTextureWrapper` to abstract the underlying `WebGLTexture`. This allows the renderer to handle context loss and restoration without other systems needing to manage the raw GL objects [src/textures/TextureSource.js:11-20]().

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        TM["TextureManager.js"]
        T["Texture.js"]
        TS["TextureSource.js"]
        WTW["WebGLTextureWrapper.js"]
    end

    TM -- "owns" --> T
    T -- "owns" --> TS
    TS -- "owns" --> WTW
    WTW -- "wraps" --> GLT["WebGLTexture (Browser)"]
```

Sources: [src/textures/TextureManager.js:100-100](), [src/textures/Texture.js:72-76](), [src/textures/TextureSource.js:193-203]().

### Key Texture Manager Methods

- `addBase64(key, data)`: Adds an image to the manager from a base64 string [src/textures/TextureManager.js:406-435]().
- `addAtlas(key, image, data)`: Adds a texture atlas using a JSON parser [src/textures/TextureManager.js:814-904]().
- `getPixel(x, y, key, frame)`: Extracts color data for a specific pixel using the internal `_tempCanvas` [src/textures/TextureManager.js:1178-1229]().
- `setFilter(key, filterMode)`: Sets the `minFilter` and `magFilter` for all sources in a texture [src/textures/Texture.js:516-529]().

Sources: [src/textures/TextureManager.js:54-1229](), [src/textures/Texture.js:39-529]().

---

# Page: Tilemap System

# Tilemap System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/renderer/index.js
- src/tilemaps/Formats.js
- src/tilemaps/ImageCollection.js
- src/tilemaps/ObjectHelper.js
- src/tilemaps/Tile.js
- src/tilemaps/Tilemap.js
- src/tilemaps/TilemapLayerWebGLRenderer.js
- src/tilemaps/Tileset.js
- src/tilemaps/components/Copy.js
- src/tilemaps/components/CreateFromTiles.js
- src/tilemaps/components/CullTiles.js
- src/tilemaps/components/FilterTiles.js
- src/tilemaps/components/FindByIndex.js
- src/tilemaps/components/FindTile.js
- src/tilemaps/components/ForEachTile.js
- src/tilemaps/components/GetCullTilesFunction.js
- src/tilemaps/components/GetTileAt.js
- src/tilemaps/components/GetTileAtWorldXY.js
- src/tilemaps/components/GetTileCorners.js
- src/tilemaps/components/GetTileCornersFunction.js
- src/tilemaps/components/GetTileToWorldXFunction.js
- src/tilemaps/components/GetTileToWorldXYFunction.js
- src/tilemaps/components/GetTileToWorldYFunction.js
- src/tilemaps/components/GetTilesWithin.js
- src/tilemaps/components/GetTilesWithinShape.js
- src/tilemaps/components/GetTilesWithinWorldXY.js
- src/tilemaps/components/GetWorldToTileXFunction.js
- src/tilemaps/components/GetWorldToTileXYFunction.js
- src/tilemaps/components/GetWorldToTileYFunction.js
- src/tilemaps/components/HasTileAtWorldXY.js
- src/tilemaps/components/HexagonalCullBounds.js
- src/tilemaps/components/HexagonalGetTileCorners.js
- src/tilemaps/components/HexagonalTileToWorldXY.js
- src/tilemaps/components/HexagonalWorldToTileXY.js
- src/tilemaps/components/PutTileAt.js
- src/tilemaps/components/PutTileAtWorldXY.js
- src/tilemaps/components/PutTilesAt.js
- src/tilemaps/components/Randomize.js
- src/tilemaps/components/RemoveTileAt.js
- src/tilemaps/components/RemoveTileAtWorldXY.js
- src/tilemaps/components/RenderDebug.js
- src/tilemaps/components/SetCollision.js
- src/tilemaps/components/SetCollisionBetween.js
- src/tilemaps/components/SetCollisionByExclusion.js
- src/tilemaps/components/SetCollisionByProperty.js
- src/tilemaps/components/SetCollisionFromCollisionGroup.js
- src/tilemaps/components/TileToWorldX.js
- src/tilemaps/components/TileToWorldXY.js
- src/tilemaps/components/TileToWorldY.js
- src/tilemaps/components/WorldToTileX.js
- src/tilemaps/components/WorldToTileXY.js
- src/tilemaps/components/WorldToTileY.js
- src/tilemaps/components/index.js
- src/tilemaps/const/index.js
- src/tilemaps/index.js
- src/tilemaps/mapdata/LayerData.js
- src/tilemaps/mapdata/MapData.js
- src/tilemaps/mapdata/ObjectLayer.js
- src/tilemaps/parsers/FromOrientationString.js
- src/tilemaps/parsers/Parse.js
- src/tilemaps/parsers/Parse2DArray.js
- src/tilemaps/parsers/ParseCSV.js
- src/tilemaps/parsers/impact/ParseTileLayers.js
- src/tilemaps/parsers/impact/ParseTilesets.js
- src/tilemaps/parsers/impact/ParseWeltmeister.js
- src/tilemaps/parsers/impact/index.js
- src/tilemaps/parsers/index.js
- src/tilemaps/parsers/tiled/AssignTileProperties.js
- src/tilemaps/parsers/tiled/Base64Decode.js
- src/tilemaps/parsers/tiled/BuildTilesetIndex.js
- src/tilemaps/parsers/tiled/ParseGID.js
- src/tilemaps/parsers/tiled/ParseJSONTiled.js
- src/tilemaps/parsers/tiled/ParseObject.js
- src/tilemaps/parsers/tiled/ParseTileLayers.js
- src/tilemaps/parsers/tiled/ParseTilesets.js
- src/tilemaps/parsers/tiled/index.js
- src/tilemaps/typedefs/CreateFromObjectLayerConfig.js
- src/tilemaps/typedefs/CreateFromObjectsClassTypeConstructor.js

</details>



The Tilemap System provides the foundation for creating, loading, and managing tile-based maps in Phaser games. This system supports various map formats including Tiled JSON, CSV, and programmatically generated maps, while offering flexible rendering capabilities and multiple map orientations.

For information about textures used in tilemaps, see 6.1 Texture Management.

## Overview

The Tilemap System in Phaser is designed around a separation between data and rendering. A `Tilemap` instance holds the map's data and structure, while `TilemapLayer` objects handle the actual rendering of tile layers.

```mermaid
graph TD
    subgraph "Tilemap System (src/tilemaps)"
        Tilemap["Tilemap.js"] --> MapData["mapdata/MapData.js"]
        Tilemap --> |"creates"| TilemapLayer["TilemapLayer.js"]
        MapData --> LayerData["mapdata/LayerData.js"]
        LayerData --> |"contains"| Tile["Tile.js"]
        MapData --> |"stores"| Tileset["Tileset.js"]
        MapData --> |"contains"| ObjectLayer["mapdata/ObjectLayer.js"]
        TilemapLayer --> |"renders"| LayerData
    end
    
    Scene["Phaser.Scene"] --> |"creates"| Tilemap
    TilemapLayer --> |"added to"| DisplayList["DisplayList"]
```

**Tilemap System Component Relationships**

Sources: [src/tilemaps/Tilemap.js:45-73](), [src/tilemaps/mapdata/MapData.js:11-23](), [src/tilemaps/mapdata/LayerData.js:11-23](), [src/tilemaps/Tile.js:14-40](), [src/tilemaps/Tileset.js:12-17](), [src/tilemaps/mapdata/ObjectLayer.js:11-17]()

As of Phaser 3.50.0, the Tilemap system supports four types of map orientations:

1. **Orthogonal** - Traditional square grid maps.
2. **Isometric** - Diamond-shaped grid maps.
3. **Hexagonal** - Hexagon-based grid maps.
4. **Staggered** - Offset grid maps.

Sources: [src/tilemaps/Tilemap.js:55-62](), [src/tilemaps/const/ORIENTATION_CONST.js:25-67]()

## Core Components

### Tilemap

The `Tilemap` class is the core container for tilemap data. It's not a display object itself, but rather manages the data structure of the map and provides methods for interacting with it. It holds base dimensions (`tileWidth`, `tileHeight`) and handles the lifecycle of layers and tilesets.

Sources: [src/tilemaps/Tilemap.js:45-160]()

### TilemapLayer

`TilemapLayer` is a display object that renders a specific layer of the tilemap. It combines the capabilities of former Static and Dynamic layers into a single API. It handles the integration with the WebGL and Canvas renderers.

Sources: [src/tilemaps/Tilemap.js:63-73](), [src/tilemaps/TilemapLayer.js:1-100]()

### Tile

The `Tile` class represents a single tile within the tilemap. It contains data about the tile's position, index, properties, and collision information. Tiles are lightweight data objects and do not extend `GameObject`.

```mermaid
classDiagram
    class Tile {
        +layer: LayerData
        +index: number
        +x: number
        +y: number
        +width: number
        +height: number
        +pixelX: number
        +pixelY: number
        +properties: object
        +rotation: number
        +collideLeft: boolean
        +collideRight: boolean
        +collideUp: boolean
        +collideDown: boolean
        +faceLeft: boolean
        +faceRight: boolean
        +faceTop: boolean
        +faceBottom: boolean
        +tint: number
        +alpha: number
        +visible: boolean
        +flipX: boolean
        +flipY: boolean
        +containsPoint(x, y): boolean
        +getBounds(): Rectangle
        +updatePixelXY(): void
        +setCollision(value): Tile
        +setCollisionCallback(callback, context): Tile
        +resetCollision(): Tile
        +copy(tile): Tile
    }
```

**Tile Class Structure**

Sources: [src/tilemaps/Tile.js:14-180](), [src/tilemaps/Tile.js:200-240]()

### Tileset

A `Tileset` object maps tile indexes (GIDs) to positions within a single image. It supports tile spacing, margins, and drawing offsets. It also manages animated tiles via `getAnimatedTileId`.

Sources: [src/tilemaps/Tileset.js:12-138](), [src/tilemaps/Tileset.js:460-500]()

### MapData & LayerData

`MapData` represents the entire map structure (all layers, tilesets, and objects). `LayerData` represents a specific tile layer, containing the 2D `data` array of `Tile` objects.

Sources: [src/tilemaps/mapdata/MapData.js:24-221](), [src/tilemaps/mapdata/LayerData.js:28-213]()

## Map Creation and Loading

### Tiled JSON Parsing

The `ParseJSONTiled` function processes Tiled JSON. It walks the layer hierarchy, including group layers, and handles finite or infinite (chunked) maps.

| Feature | Support Detail |
|---------|----------------|
| **Infinite Maps** | Supported via `chunks` data. |
| **Group Layers** | Flattened into the map; parent opacity/visibility/offset are inherited. |
| **Compression** | **Unsupported**. Zlib/Gzip compressed layers are skipped. |
| **Encoding** | Uncompressed Base64 is decoded automatically. |
| **Hexagonal** | Reads `hexSideLength`, `staggerAxis`, and `staggerIndex`. |

Sources: [src/tilemaps/parsers/tiled/ParseJSONTiled.js:19-95](), [src/tilemaps/parsers/tiled/ParseTileLayers.js:16-118](), [src/tilemaps/parsers/tiled/ParseTileLayers.js:135-175]()

### Other Formats

- **CSV**: Handled by `ParseCSV`.
- **2D Array**: Handled by `Parse2DArray`.
- **Impact/Weltmeister**: Supported via dedicated parsers.

Sources: [src/tilemaps/parsers/ParseCSV.js:19-100](), [src/tilemaps/parsers/Parse2DArray.js:19-100]()

## Coordinate Systems and Conversions

The system provides robust conversion between Tile XY (grid) and World XY (pixels).

```mermaid
graph LR
    subgraph "Coordinate Conversion (src/tilemaps/components)"
        direction TB
        WorldCoords["World Coordinates (Pixels)"]
        TileCoords["Tile Coordinates (Grid Units)"]
        
        WorldCoords -->|"WorldToTileXY.js"| TileCoords
        TileCoords -->|"TileToWorldXY.js"| WorldCoords
        
        HexWorld["Hex World"] -->|"HexagonalWorldToTileXY.js"| TileCoords
        TileCoords -->|"HexagonalTileToWorldXY.js"| HexWorld
    end
```

**Coordinate Conversion System**

Conversion logic factors in:
- Layer position (`x`, `y`).
- Layer scale (`scaleX`, `scaleY`).
- Camera scroll and scroll factors (`scrollFactorX/Y`).

Sources: [src/tilemaps/components/WorldToTileXY.js:26-58](), [src/tilemaps/components/TileToWorldXY.js:7-38](), [src/tilemaps/components/HexagonalWorldToTileXY.js:9-61](), [src/tilemaps/components/HexagonalTileToWorldXY.js:9-40]()

## Tile Manipulation Components

Phaser uses a component-based approach for tile manipulation. These functions are imported into the `Tilemap` and `TilemapLayer` classes.

- **Modification**: `PutTileAt` [src/tilemaps/components/PutTileAt.js:29-96](), `RemoveTileAt` [src/tilemaps/components/RemoveTileAt.js:18-56](), `Randomize` [src/tilemaps/components/Randomize.js:18-40]().
- **Querying**: `GetTileAt` [src/tilemaps/components/GetTileAt.js:18-34](), `GetTilesWithin` [src/tilemaps/components/GetTilesWithin.js:18-50](), `HasTileAtWorldXY` [src/tilemaps/components/HasTileAtWorldXY.js:7-25]().
- **Collision**: `SetCollisionBetween` [src/tilemaps/components/SetCollisionBetween.js:18-50](), `SetCollisionByExclusion` [src/tilemaps/components/SetCollisionByExclusion.js:18-40]().
- **Conversion**: `CreateFromTiles` converts tile indexes into Sprite objects [src/tilemaps/components/CreateFromTiles.js:29-111]().

Sources: [src/tilemaps/components/index.js:1-100]()

## Culling and Rendering

To maintain performance, Phaser only renders tiles within the camera's viewport.

1. **Bounds Calculation**: `CullBounds` calculates the visible tile range based on the camera's `worldView` [src/tilemaps/components/CullBounds.js:7-40]().
2. **Culling**: `CullTiles` filters the `LayerData` based on these bounds. If `skipCull` is enabled or scroll factors are not 1, culling is bypassed [src/tilemaps/components/CullTiles.js:28-52]().
3. **WebGL Rendering**: `TilemapLayerWebGLRenderer` iterates through culled tiles, fetches animated tile IDs from the tileset, and submits them to the `RenderNode` pipeline via `Submitter` nodes [src/tilemaps/TilemapLayerWebGLRenderer.js:50-131]().

Sources: [src/tilemaps/components/CullTiles.js:10-54](), [src/tilemaps/TilemapLayerWebGLRenderer.js:37-134]()

## Hexagonal Maps

Hexagonal maps require specific logic for staggering and bounds.
- **Stagger Axis**: 'x' or 'y' determines if rows or columns are offset.
- **Hex Side Length**: The length of the internal side of the hexagon.
- **Culling**: `HexagonalCullBounds` handles the complex geometry of overlapping hex bounds [src/tilemaps/components/HexagonalCullBounds.js:9-100]().
- **Corners**: `HexagonalGetTileCorners` provides the world-space vertices of a hex tile [src/tilemaps/components/HexagonalGetTileCorners.js:9-40]().

Sources: [src/tilemaps/mapdata/LayerData.js:155-171](), [src/tilemaps/parsers/tiled/ParseTileLayers.js:155-172](), [src/tilemaps/components/HexagonalCullBounds.js:9-100]()

---

# Page: Asset Loading

# Asset Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/loader/File.js
- src/loader/FileTypesManager.js
- src/loader/GetURL.js
- src/loader/LoaderPlugin.js
- src/loader/MergeXHRSettings.js
- src/loader/MultiFile.js
- src/loader/XHRLoader.js
- src/loader/XHRSettings.js
- src/loader/const.js
- src/loader/filetypes/AnimationJSONFile.js
- src/loader/filetypes/AtlasJSONFile.js
- src/loader/filetypes/AtlasXMLFile.js
- src/loader/filetypes/AudioFile.js
- src/loader/filetypes/AudioSpriteFile.js
- src/loader/filetypes/BinaryFile.js
- src/loader/filetypes/BitmapFontFile.js
- src/loader/filetypes/GLSLFile.js
- src/loader/filetypes/HTML5AudioFile.js
- src/loader/filetypes/HTMLFile.js
- src/loader/filetypes/ImageFile.js
- src/loader/filetypes/JSONFile.js
- src/loader/filetypes/MultiAtlasFile.js
- src/loader/filetypes/PackFile.js
- src/loader/filetypes/PluginFile.js
- src/loader/filetypes/SVGFile.js
- src/loader/filetypes/ScriptFile.js
- src/loader/filetypes/SpriteSheetFile.js
- src/loader/filetypes/TextFile.js
- src/loader/filetypes/TilemapCSVFile.js
- src/loader/filetypes/TilemapImpactFile.js
- src/loader/filetypes/TilemapJSONFile.js
- src/loader/filetypes/UnityAtlasFile.js
- src/loader/filetypes/XMLFile.js
- src/loader/index.js
- src/loader/typedefs/XHRSettingsObject.js

</details>



The Phaser Asset Loading pipeline is a robust, parallelized system responsible for fetching, processing, and caching external resources. It is primarily managed by the `LoaderPlugin`, which resides within every Scene. The system supports a wide array of file types, from simple images and sounds to complex multi-file assets like Texture Atlases and Tilemaps.

## Architecture Overview

The loading pipeline is built on a hierarchy of classes that manage the lifecycle of an asset from a URL request to a processed object in the global cache.

### Key Components

| Component | Responsibility |
| :--- | :--- |
| `LoaderPlugin` | The Scene-level interface for queueing and starting loads. Manages the overall progress and concurrency [src/loader/LoaderPlugin.js:53](). |
| `File` | Base class for all individual assets. Handles XHR/Tag loading logic and state transitions [src/loader/File.js:33](). |
| `MultiFile` | A container for assets that require multiple files to function (e.g., an Image + JSON for an Atlas) [src/loader/MultiFile.js:13](). |
| `XHRLoader` | A wrapper for `XMLHttpRequest` used to fetch data for most file types [src/loader/XHRLoader.js:13](). |
| `CacheManager` | Global system where loaded and processed data is stored for access across all Scenes [src/cache/CacheManager.js:16](). |

### System Entity Mapping

The following diagram illustrates how the natural language concepts of "Loading" map to specific code entities within the Phaser namespace.

```mermaid
graph TD
    subgraph "Code Entity Space"
        LP["Phaser.Loader.LoaderPlugin"]
        F["Phaser.Loader.File"]
        MF["Phaser.Loader.MultiFile"]
        FTM["Phaser.Loader.FileTypesManager"]
        CM["Phaser.Cache.CacheManager"]
        XHR["Phaser.Loader.XHRLoader"]
    end

    subgraph "Natural Language Concepts"
        Queue["Asset Queueing"] --> LP
        Single["Single Resource"] --> F
        Complex["Linked Resources"] --> MF
        Registry["File Type Registry"] --> FTM
        Storage["Global Storage"] --> CM
        Transport["Network Transport"] --> XHR
    end

    LP -- "manages" --> F
    LP -- "manages" --> MF
    LP -- "uses" --> XHR
    F -- "stores in" --> CM
    FTM -- "injects methods into" --> LP
```
**Sources:** [src/loader/LoaderPlugin.js:20-52](), [src/loader/File.js:17-32](), [src/loader/FileTypesManager.js:11-15]()

---

## The Loader Lifecycle

The loader operates through a series of states defined in `src/loader/const.js`.

1.  **Queueing**: Assets are added via `this.load.[type]`. This creates a `File` or `MultiFile` instance and adds it to the `list` queue [src/loader/LoaderPlugin.js:1053-1070]().
2.  **Starting**: When `start()` is called (automatically in `Scene.preload`), the loader moves files from `list` to `inflight` [src/loader/LoaderPlugin.js:1145-1160]().
3.  **Loading**: The `File.load()` method is called. Most files use `XHRLoader`, but some (like `HTML5AudioFile` or `ImageFile` with `imageLoadType` set) use tag-based loading [src/loader/File.js:417-430](), [src/loader/filetypes/ImageFile.js:89-95]().
4.  **Processing**: Once the raw data is received, `onProcess()` is called to parse the data (e.g., decoding Web Audio or parsing JSON) [src/loader/File.js:490-505](), [src/loader/filetypes/AudioFile.js:87-111]().
5.  **Caching**: The `addToCache()` method is called to move the processed data into the `CacheManager` or `TextureManager` [src/loader/File.js:560-575]().

### Loading Data Flow

```mermaid
sequenceDiagram
    participant S as Scene
    participant LP as LoaderPlugin
    participant F as File (e.g. ImageFile)
    participant X as XHRLoader
    participant C as CacheManager

    S->>LP: load.image(key, url)
    LP->>F: new ImageFile()
    LP->>LP: addFile(file)
    S->>LP: start()
    LP->>F: load()
    F->>X: XHRLoader(file)
    X-->>F: response (Blob/Text)
    F->>F: onProcess()
    F->>C: addToCache()
    C-->>LP: emit(FILE_COMPLETE)
    LP-->>S: emit(COMPLETE)
```
**Sources:** [src/loader/LoaderPlugin.js:1240-1280](), [src/loader/File.js:380-410](), [src/loader/XHRLoader.js:10-30]()

---

## File Types and Implementation

Phaser uses a modular system for file types. Each file type extends the base `File` class and implements its own `onProcess` and `addToCache` logic.

### Common File Types

| Class | Type | Description |
| :--- | :--- | :--- |
| `ImageFile` | `image` | Loads images via XHR (as Blobs) or Image tags. Supports linked normal maps [src/loader/filetypes/ImageFile.js:35-87](). |
| `JSONFile` | `json` | Fetches text and parses it via `JSON.parse`. Supports `dataKey` extraction [src/loader/filetypes/JSONFile.js:39-89](). |
| `AudioFile` | `audio` | Automatically chooses between Web Audio (ArrayBuffer) or HTML5 Audio [src/loader/filetypes/AudioFile.js:134-167](). |
| `AtlasJSONFile` | `atlasjson` | A `MultiFile` linking an `ImageFile` and a `JSONFile` for texture atlases [src/loader/filetypes/AtlasJSONFile.js:38-84](). |
| `PluginFile` | `plugin` | Loads a JS file and installs it into the `PluginManager` via a script tag [src/loader/filetypes/PluginFile.js:97-133](). |
| `SVGFile` | `svg` | Loads SVG text, optionally resizes via `svgConfig`, and rasterizes to a texture [src/loader/filetypes/SVGFile.js:87-187](). |
| `GLSLFile` | `glsl` | Loads raw shader source code and wraps it in a `BaseShader` [src/loader/filetypes/GLSLFile.js:81-102](). |
| `TilemapJSONFile` | `tilemapJSON` | Extends `JSONFile` to store data in the tilemap cache with `TILED_JSON` format [src/loader/filetypes/TilemapJSONFile.js:31-58](). |
| `BitmapFontFile` | `bitmapfont` | A `MultiFile` linking an image and XML/JSON data for BitmapText [src/loader/filetypes/BitmapFontFile.js:37-84](). |

### Audio Loading Logic
The `AudioFile.create` static method is a factory that detects device capabilities. If Web Audio is supported and not disabled in `GameConfig`, it returns an `AudioFile` (using `AudioContext.decodeAudioData`). Otherwise, it returns an `HTML5AudioFile` which creates standard HTML `Audio` elements [src/loader/filetypes/AudioFile.js:134-167](), [src/loader/filetypes/HTML5AudioFile.js:144-191]().

---

## XHR Settings and Customization

The loader allows for fine-grained control over network requests via `XHRSettings`.

-   **Global Settings**: Defined in the Game Configuration under `loader` [src/loader/XHRSettings.js:15-30]().
-   **File-level Settings**: Can be passed during the `load.[type]` call to override global defaults like headers, credentials, or response types [src/loader/File.js:127-138]().
-   **Base URL and Path**: `LoaderPlugin.baseURL` and `LoaderPlugin.path` are prepended to relative URLs [src/loader/LoaderPlugin.js:129-152]().

```javascript
// Example of file-specific XHR settings
this.load.json({
    key: 'data',
    url: 'api/data.json',
    xhrSettings: {
        header: 'Authorization',
        headerValue: 'Bearer token'
    }
});
```
**Sources:** [src/loader/XHRSettings.js:15-50](), [src/loader/LoaderPlugin.js:165-172]()

---

## Cache Management

Once assets are loaded, they are stored in the `CacheManager`. This manager contains several `BaseCache` instances, categorized by asset type.

-   **Texture Manager**: Handles images, atlases, and sprite sheets [src/loader/LoaderPlugin.js:100]().
-   **Base Caches**: `json`, `xml`, `text`, `audio`, `tilemap`, `video`, `shader`, etc. [src/loader/LoaderPlugin.js:91]().

The `CacheManager` is global to the `Game` instance, meaning assets loaded in one Scene are immediately available to all other Scenes via their respective keys [src/loader/LoaderPlugin.js:35-39]().

### Cache Structure

```mermaid
graph LR
    subgraph "CacheManager"
        BJ["BaseCache (JSON)"]
        BT["BaseCache (Tilemap)"]
        BA["BaseCache (Audio)"]
        BS["BaseCache (Shader)"]
    end
    
    subgraph "TextureManager"
        T["Textures/Frames"]
    end

    ImageFile -- "addToCache" --> T
    JSONFile -- "addToCache" --> BJ
    TilemapJSONFile -- "addToCache" --> BT
    AudioFile -- "addToCache" --> BA
    GLSLFile -- "addToCache" --> BS
```
**Sources:** [src/loader/filetypes/JSONFile.js:65](), [src/loader/filetypes/TilemapJSONFile.js:43](), [src/loader/filetypes/GLSLFile.js:61](), [src/loader/filetypes/AudioFile.js:64]()

---

## Multi-Files

`MultiFile` is used for assets that are functionally linked. For example, a `BitmapFont` requires both an image (the characters) and an XML file (the character coordinates).

-   The `MultiFile` class tracks the loading status of all its child `File` objects [src/loader/MultiFile.js:15-30]().
-   It only triggers `addToCache` when **all** child files have successfully loaded and reached a ready state [src/loader/filetypes/BitmapFontFile.js:94-108]().
-   Linked files can also be handled via `File.setLink`, such as an image and its normal map [src/loader/filetypes/ImageFile.js:78-87]().

**Sources:** [src/loader/MultiFile.js:15-50](), [src/loader/filetypes/BitmapFontFile.js:37-84](), [src/loader/filetypes/ImageFile.js:193-220]()

---

# Page: Physics

# Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/group/Group.js
- src/physics/arcade/ArcadeImage.js
- src/physics/arcade/ArcadePhysics.js
- src/physics/arcade/ArcadeSprite.js
- src/physics/arcade/Body.js
- src/physics/arcade/Collider.js
- src/physics/arcade/Factory.js
- src/physics/arcade/GetCollidesWith.js
- src/physics/arcade/PhysicsGroup.js
- src/physics/arcade/SetCollisionObject.js
- src/physics/arcade/StaticBody.js
- src/physics/arcade/StaticPhysicsGroup.js
- src/physics/arcade/World.js
- src/physics/arcade/components/Collision.js
- src/physics/arcade/typedefs/PhysicsGroupConfig.js
- src/physics/arcade/typedefs/PhysicsGroupDefaults.js
- src/physics/matter-js/Factory.js
- src/physics/matter-js/MatterGameObject.js
- src/physics/matter-js/MatterImage.js
- src/physics/matter-js/MatterPhysics.js
- src/physics/matter-js/MatterSprite.js
- src/physics/matter-js/MatterTileBody.js
- src/physics/matter-js/PointerConstraint.js
- src/physics/matter-js/World.js
- src/physics/matter-js/events/DRAG_END_EVENT.js
- src/physics/matter-js/events/DRAG_EVENT.js
- src/physics/matter-js/events/DRAG_START_EVENT.js
- src/physics/matter-js/typedefs/MatterDebugConfig.js
- src/physics/matter-js/typedefs/MatterRunnerConfig.js
- src/physics/matter-js/typedefs/MatterWorldConfig.js

</details>



The Physics system in Phaser provides simulation of physical interactions between game objects. It allows you to add realistic movement, collisions, and other physics-based behaviors to your game entities. Phaser offers two primary physics systems: Arcade Physics and Matter.js.

- **Arcade Physics**: A lightweight and fast 2D physics system suitable for most arcade-style games. For details, see [Arcade Physics](#7.1).
- **Matter.js Physics**: An integration of the full-featured Matter.js 2D physics engine, offering more advanced features like rigid bodies, compound bodies, and constraints. For details, see [Matter.js Physics](#7.2).

## Overview

Phaser's physics systems are integrated into game scenes via plugins, allowing you to define how game objects interact physically. Both systems provide a `World` instance per scene, which manages the physics simulation, and a `Factory` for easily creating physics-enabled game objects and interactions.

### Physics System Architecture

The following diagram illustrates how the physics plugins bridge the gap between the Phaser Scene and the underlying simulation entities.

```mermaid
flowchart TD
    subgraph "Scene_Context"
        ["Phaser.Scene"]
    end

    subgraph "Arcade_Physics_AABB_System"
        ArcadePhysics["Phaser.Physics.Arcade.ArcadePhysics"]
        ArcadeWorld["Phaser.Physics.Arcade.World"]
        ArcadeFactory["Phaser.Physics.Arcade.Factory"]
        ArcadeBody["Phaser.Physics.Arcade.Body"]
        ArcadeStaticBody["Phaser.Physics.Arcade.StaticBody"]
        
        ArcadePhysics --> ArcadeWorld
        ArcadePhysics --> ArcadeFactory
        ArcadeFactory --> ArcadeBody
        ArcadeFactory --> ArcadeStaticBody
    end

    subgraph "Matter_js_Physics_Full_Body_System"
        MatterPhysics["Phaser.Physics.Matter.MatterPhysics"]
        MatterWorld["Phaser.Physics.Matter.World"]
        MatterFactory["Phaser.Physics.Matter.Factory"]
        MatterEngine["MatterJS.Engine"]
        
        MatterPhysics --> MatterWorld
        MatterPhysics --> MatterFactory
        MatterWorld --> MatterEngine
    end

    ["Phaser.Scene"] --> ArcadePhysics
    ["Phaser.Scene"] --> MatterPhysics
```
Sources: [src/physics/arcade/ArcadePhysics.js:33-40](), [src/physics/arcade/World.js:59-76](), [src/physics/arcade/Factory.js:28-60](), [src/physics/arcade/Body.js:37-45](), [src/physics/arcade/StaticBody.js:40-48](), [src/physics/matter-js/MatterPhysics.js:95-136](), [src/physics/matter-js/World.js:47-64](), [src/physics/matter-js/Factory.js:43-75]()

## Arcade Physics

Arcade Physics is Phaser's built-in lightweight 2D physics system. It uses the Projection Method for collision resolution, which is fast and efficient for "arcade" style games [src/physics/arcade/ArcadePhysics.js:22-31](). It supports:
* **Dynamic Bodies**: Represented by the `Body` class, these can move, accelerate, and bounce [src/physics/arcade/Body.js:18-23]().
* **Static Bodies**: Represented by the `StaticBody` class, these are fixed in place and ideal for platforms [src/physics/arcade/StaticBody.js:16-26]().
* **Groups**: `PhysicsGroup` for dynamic pooling and `StaticPhysicsGroup` for immovable environmental elements [src/physics/arcade/PhysicsGroup.js:16-32](), [src/physics/arcade/StaticPhysicsGroup.js:16-28]().

For detailed information on using Arcade Physics, including its `World`, `Body`, `StaticBody`, `PhysicsGroup`, `Factory`, `Collider`, collision categories, and tilemap collision, see [Arcade Physics](#7.1).

Sources: [src/physics/arcade/ArcadePhysics.js:22-40](), [src/physics/arcade/Body.js:18-36](), [src/physics/arcade/StaticBody.js:16-39](), [src/physics/arcade/PhysicsGroup.js:16-45](), [src/physics/arcade/StaticPhysicsGroup.js:16-42]()

## Matter.js Physics

Phaser integrates the Matter.js 2D physics engine, providing a more advanced and feature-rich physics solution. Matter.js is a full-body physics system supporting rigid bodies, compound bodies, constraints, and physical properties like mass and density [src/physics/matter-js/MatterPhysics.js:39-62]().

Key components include:
* **World**: Manages the `MatterJS.Engine` and the `localWorld` composite [src/physics/matter-js/World.js:68-83]().
* **Factory**: Provides methods to create complex shapes like `rectangle`, `circle`, and `polygon` and adds them to the simulation [src/physics/matter-js/Factory.js:78-168]().
* **MatterTileBody**: A wrapper that associates Matter bodies with `Phaser.Tilemaps.Tile` objects, supporting Tiled collision shapes [src/physics/matter-js/MatterTileBody.js:18-48]().

For detailed information on using Matter.js Physics, including its `World`, `Factory`, `MatterSprite`, `MatterImage`, `MatterGameObject`, `MatterTileBody`, `PointerConstraint`, and the bundled Matter.js library, see [Matter.js Physics](#7.2).

Sources: [src/physics/matter-js/MatterPhysics.js:39-87](), [src/physics/matter-js/World.js:25-46](), [src/physics/matter-js/Factory.js:22-41](), [src/physics/matter-js/MatterTileBody.js:18-48]()

### Matter.js Core Components

This diagram maps high-level Phaser Matter classes to the underlying Matter.js entities and factories.

```mermaid
classDiagram
    class MatterPhysics {
        +scene: Phaser.Scene
        +world: Phaser.Physics.Matter.World
        +add: Phaser.Physics.Matter.Factory
        +body: MatterJS.Body
        +composite: MatterJS.Composite
    }
    
    class MatterWorld {
        +engine: MatterJS.Engine
        +localWorld: MatterJS.World
        +runner: MatterJS.Runner
        +enabled: boolean
        +autoUpdate: boolean
        +setGravity(x, y, scale)
    }
    
    class MatterFactory {
        +world: Phaser.Physics.Matter.World
        +rectangle(x, y, width, height)
        +circle(x, y, radius)
        +polygon(x, y, sides, radius)
        +pointerConstraint(options)
    }

    class MatterTileBody {
        +tile: Phaser.Tilemaps.Tile
        +world: Phaser.Physics.Matter.World
        +setFromTileRectangle(options)
        +setFromTileCollision(options)
    }
    
    MatterPhysics --> MatterWorld : "manages"
    MatterPhysics --> MatterFactory : "exposes"
    MatterWorld --> MatterJS_Engine : "Engine.create()"
    MatterFactory --> MatterTileBody : "instantiates"
```
Sources: [src/physics/matter-js/MatterPhysics.js:95-190](), [src/physics/matter-js/World.js:53-204](), [src/physics/matter-js/Factory.js:43-75](), [src/physics/matter-js/MatterTileBody.js:66-132]()

---

# Page: Arcade Physics

# Arcade Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/display/align/index.js
- src/gameobjects/group/Group.js
- src/geom/rectangle/FitInside.js
- src/geom/rectangle/FitOutside.js
- src/physics/arcade/ArcadePhysics.js
- src/physics/arcade/Body.js
- src/physics/arcade/Collider.js
- src/physics/arcade/Factory.js
- src/physics/arcade/GetCollidesWith.js
- src/physics/arcade/GetOverlapX.js
- src/physics/arcade/GetOverlapY.js
- src/physics/arcade/PhysicsGroup.js
- src/physics/arcade/ProcessX.js
- src/physics/arcade/ProcessY.js
- src/physics/arcade/SeparateX.js
- src/physics/arcade/SeparateY.js
- src/physics/arcade/SetCollisionObject.js
- src/physics/arcade/StaticBody.js
- src/physics/arcade/StaticPhysicsGroup.js
- src/physics/arcade/World.js
- src/physics/arcade/components/Acceleration.js
- src/physics/arcade/components/Angular.js
- src/physics/arcade/components/Bounce.js
- src/physics/arcade/components/Collision.js
- src/physics/arcade/components/Debug.js
- src/physics/arcade/components/Drag.js
- src/physics/arcade/components/Enable.js
- src/physics/arcade/components/Friction.js
- src/physics/arcade/components/Gravity.js
- src/physics/arcade/components/Immovable.js
- src/physics/arcade/components/Mass.js
- src/physics/arcade/components/Size.js
- src/physics/arcade/components/Velocity.js
- src/physics/arcade/index.js
- src/physics/arcade/tilemap/ProcessTileSeparationX.js
- src/physics/arcade/tilemap/ProcessTileSeparationY.js
- src/physics/arcade/tilemap/SeparateTile.js
- src/physics/arcade/tilemap/TileCheckX.js
- src/physics/arcade/tilemap/TileCheckY.js
- src/physics/arcade/tilemap/index.js
- src/physics/arcade/typedefs/PhysicsGroupConfig.js
- src/physics/arcade/typedefs/PhysicsGroupDefaults.js
- src/physics/matter-js/components/index.js
- src/scene/index.js
- src/structs/Size.js
- src/structs/index.js
- src/utils/NULL.js
- src/utils/index.js

</details>



Arcade Physics is Phaser's lightweight and fast physics simulation system built for arcade-style games. It handles collision detection, physical movement, and other physics-related behaviors with high performance and simple configuration. Arcade Physics uses the Projection Method for collision resolution, making it suitable for most 2D games but with some limitations when many objects are in close proximity or resting upon each other [src/physics/arcade/ArcadePhysics.js:28-31]().

## Core Architecture

Arcade Physics consists of several key components that work together to create the simulation:

### Code Entity Relationship

The following diagram maps the natural language concepts of the physics system to their specific code entities and relationships.

```mermaid
classDiagram
    class "Scene" {
        +physics: ArcadePhysics
    }
    class "ArcadePhysics" {
        +world: World
        +add: Factory
        +config: ArcadeWorldConfig
        +nextCategory(): number
        -boot()
        -start()
        -getConfig()
    }
    class "World" {
        +scene: Scene
        +bodies: Set<Body>
        +staticBodies: Set<StaticBody>
        +colliders: ProcessQueue<Collider>
        +gravity: Vector2
        +bounds: Rectangle
        +checkCollision: CheckCollisionObject
        +fps: number
        +fixedStep: boolean
        +update(time, delta)
        +postUpdate()
        +addCollider()
        +addOverlap()
        +enableBody()
        +disableBody()
    }
    class "Factory" {
        +world: World
        +scene: Scene
        +sys: Systems
        +collider()
        +overlap()
        +existing()
        +staticImage()
        +image()
        +staticSprite()
        +sprite()
        +staticGroup()
        +group()
    }
    class "Body" {
        +world: World
        +gameObject: GameObject
        +isBody: boolean = true
        +enable: boolean = true
        +isCircle: boolean
        +radius: number
        +offset: Vector2
        +position: Vector2
        +velocity: Vector2
        +acceleration: Vector2
        +drag: Vector2
        +gravity: Vector2
        +bounce: Vector2
        +friction: Vector2
        +mass: number
        +immovable: boolean
        +pushable: boolean
        +collisionCategory: number
        +collisionMask: number
        +update(delta)
        +postUpdate()
    }
    class "StaticBody" {
        +world: World
        +gameObject: GameObject
        +isBody: boolean = true
        +enable: boolean = true
        +position: Vector2
        +width: number
        +height: number
        +physicsType: number
        +update()
    }
    class "Collider" {
        +world: World
        +active: boolean
        +overlapOnly: boolean
        +object1: ArcadeColliderType
        +object2: ArcadeColliderType
        +collideCallback: ArcadePhysicsCallback
        +processCallback: ArcadePhysicsCallback
        +update()
    }
    class "PhysicsGroup" {
        +world: World
        +physicsType: number = DYNAMIC_BODY
        +defaults: PhysicsGroupDefaults
        +createCallbackHandler(child)
    }
    class "StaticPhysicsGroup" {
        +world: World
        +physicsType: number = STATIC_BODY
        +createCallbackHandler(child)
    }

    "Scene" --|> "ArcadePhysics" : "has"
    "ArcadePhysics" --|> "World" : "manages"
    "ArcadePhysics" --|> "Factory" : "creates via"
    "World" --|> "Body" : "contains"
    "World" --|> "StaticBody" : "contains"
    "World" --|> "Collider" : "manages"
    "Factory" --|> "Body" : "creates"
    "Factory" --|> "PhysicsGroup" : "creates"
    "Factory" --|> "StaticPhysicsGroup" : "creates"
    "Body" --|> "CollisionComponent" : "mixes in"
    "StaticBody" --|> "CollisionComponent" : "mixes in"
    "PhysicsGroup" --|> "Group" : "extends"
    "StaticPhysicsGroup" --|> "Group" : "extends"
```

Sources: [src/physics/arcade/ArcadePhysics.js:40-113](), [src/physics/arcade/World.js:59-112](), [src/physics/arcade/Body.js:37-220](), [src/physics/arcade/StaticBody.js:40-175](), [src/physics/arcade/Factory.js:28-60](), [src/physics/arcade/Collider.js:30-117](), [src/physics/arcade/PhysicsGroup.js:46-132](), [src/physics/arcade/StaticPhysicsGroup.js:43-116]().

The primary components are:

1.  **ArcadePhysics** (`src/physics/arcade/ArcadePhysics.js`): The main plugin instance belonging to a Scene. It initializes the `World` and `Factory` and hooks into Scene events (`BOOT`, `START`, `UPDATE`, `POST_UPDATE`) [src/physics/arcade/ArcadePhysics.js:101-146]().
2.  **World** (`src/physics/arcade/World.js`): Manages the physics simulation. It maintains sets of `bodies` and `staticBodies`, handles `colliders` via a `ProcessQueue`, and defines simulation parameters like `gravity` and `fps` [src/physics/arcade/World.js:79-162]().
3.  **Body** (`src/physics/arcade/Body.js`): A dynamic physics body that can move and respond to forces. It is typically attached to a `GameObject` and tracks state like `velocity`, `acceleration`, and `blocked` status [src/physics/arcade/Body.js:19-24]().
4.  **StaticBody** (`src/physics/arcade/StaticBody.js`): A non-moving physics body for immovable environmental elements. It has no velocity or acceleration and does not automatically sync with its parent's transformations after creation [src/physics/arcade/StaticBody.js:19-27]().
5.  **Factory** (`src/physics/arcade/Factory.js`): Accessible via `this.physics.add`, it provides methods to create physics-enabled objects and colliders [src/physics/arcade/Factory.js:18-27]().
6.  **Collider** (`src/physics/arcade/Collider.js`): Checks for collision or overlap between two objects/groups every step and invokes callbacks [src/physics/arcade/Collider.js:11-15]().
7.  **PhysicsGroup** (`src/physics/arcade/PhysicsGroup.js`): A group where members are automatically given dynamic bodies [src/physics/arcade/PhysicsGroup.js:17-26]().
8.  **StaticPhysicsGroup** (`src/physics/arcade/StaticPhysicsGroup.js`): A group where members are automatically given static bodies [src/physics/arcade/StaticPhysicsGroup.js:19-27]().

## Physics Bodies

Arcade Physics distinguishes between dynamic and static bodies using the `physicsType` constant [src/physics/arcade/const.js]().

### Body Properties and Logic

| Property | Type | Description |
| :--- | :--- | :--- |
| `velocity` | `Vector2` | Current speed in pixels per second [src/physics/arcade/Body.js:282](). |
| `acceleration` | `Vector2` | Change in velocity per second [src/physics/arcade/Body.js:304](). |
| `drag` | `Vector2` | Resistance to movement [src/physics/arcade/Body.js:326](). |
| `bounce` | `Vector2` | Energy rebound factor (0 to 1) [src/physics/arcade/Body.js:372](). |
| `mass` | `number` | Used in separation calculations [src/physics/arcade/Body.js:410](). |
| `immovable` | `boolean` | If true, body is not moved by collisions [src/physics/arcade/Body.js:421](). |
| `pushable` | `boolean` | If true, body can be pushed by others [src/physics/arcade/Body.js:432](). |
| `blocked` | `object` | Flags for world bounds/tile collision [src/physics/arcade/Body.js:655](). |
| `touching` | `object` | Flags for body-to-body collision [src/physics/arcade/Body.js:671](). |

Sources: [src/physics/arcade/Body.js:282-671](), [src/physics/arcade/StaticBody.js:136-175]().

## Simulation and Spatial Indexing

Arcade Physics uses an **RTree** spatial index for fast broad-phase collision detection [src/physics/arcade/World.js:28](). This allows the system to skip checks for objects that are far apart.

### The Simulation Loop

```mermaid
flowchart TD
    Update["World.update(time, delta)"]
    FixedStep{"fixedStep?"}
    ComputeSteps["Calculate number of steps based on FPS"]
    Step["World.step(dt)"]
    UpdateBodies["Body.update(dt)\nApply acceleration, velocity, gravity"]
    ProcessColliders["World.processColliders()\nRun Broad-phase (RTree)\nRun Narrow-phase (Separation)"]
    PostUpdate["World.postUpdate()\nSync GameObjects with Bodies"]

    Update --> FixedStep
    FixedStep -- Yes --> ComputeSteps --> Step
    FixedStep -- No --> Step
    Step --> UpdateBodies
    UpdateBodies --> ProcessColliders
    ProcessColliders --> PostUpdate
```

Sources: [src/physics/arcade/World.js:168-173](), [src/physics/arcade/World.js:742-835](), [src/physics/arcade/World.js:1252-1289]().

## Collision Detection and Separation

Collision is handled in two phases:
1.  **Overlap Detection**: Calculating if two bodies intersect.
2.  **Separation**: Moving bodies apart and adjusting velocities based on mass and bounce.

### Separation Algorithms
The system uses `SeparateX` and `SeparateY` functions to resolve collisions.

-   **SeparateX**: Resolves horizontal overlap using `GetOverlapX` and `ProcessX` [src/physics/arcade/SeparateX.js:28-64]().
-   **SeparateY**: Resolves vertical overlap using `GetOverlapY` and `ProcessY` [src/physics/arcade/SeparateY.js:28-64]().

If `overlapOnly` is set in the `Collider`, the bodies will not be moved; only the overlap data and callbacks will be triggered [src/physics/arcade/SeparateX.js:36-40]().

### Collision Categories and Masks
Bodies can be filtered using 32-bit bitmasks:
-   `collisionCategory`: The category this body belongs to [src/physics/arcade/ArcadePhysics.js:99]().
-   `collisionMask`: A bitmask of categories this body should collide with [src/physics/arcade/PhysicsGroup.js:156]().

Sources: [src/physics/arcade/ArcadePhysics.js:202-222](), [src/physics/arcade/components/Collision.js:17-37]().

## Tilemap Collision

Arcade Physics integrates with the Tilemap system to allow bodies to collide with tiles.
-   **World.separateTile**: Handles the logic for a body hitting a specific tile [src/physics/arcade/World.js:29]().
-   **TileIntersectsBody**: Narrow-phase check for tile/body intersection [src/physics/arcade/tilemap/TileIntersectsBody.js:33]().
-   **ProcessTileCallbacks**: Checks if a tile has a collision callback or `collides` property set [src/physics/arcade/tilemap/ProcessTileCallbacks.js:26]().

Sources: [src/physics/arcade/World.js:22-33](), [src/physics/arcade/tilemap/SeparateTile.js:10-26]().

## Factory and Physics Groups

The `Factory` class simplifies the creation of physics objects:
-   `factory.image` / `factory.sprite`: Creates a Game Object and enables a dynamic body [src/physics/arcade/Factory.js:159-168]().
-   `factory.staticImage` / `factory.staticSprite`: Creates a Game Object and enables a static body [src/physics/arcade/Factory.js:135-144]().
-   `factory.collider`: Adds a `Collider` to the `World` [src/physics/arcade/Factory.js:76-79]().

### Physics Groups
`PhysicsGroup` extends the standard `Group` to provide physics-specific features:
-   **Defaults**: Automatically applies properties like `gravity`, `bounce`, and `drag` to new members [src/physics/arcade/PhysicsGroup.js:167-189]().
-   **Callbacks**: Uses `internalCreateCallback` to enable bodies as soon as an object is added to the group [src/physics/arcade/PhysicsGroup.js:61-62]().

Sources: [src/physics/arcade/Factory.js:76-120](), [src/physics/arcade/PhysicsGroup.js:46-132]().

---

# Page: Matter.js Physics

# Matter.js Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/pathfollower/PathFollower.js
- src/gameobjects/pathfollower/PathFollowerFactory.js
- src/gameobjects/text/GetTextSize.js
- src/gameobjects/text/MeasureText.js
- src/gameobjects/text/TextStyle.js
- src/gameobjects/text/typedefs/TextMetrics.js
- src/gameobjects/text/typedefs/TextPadding.js
- src/gameobjects/text/typedefs/TextShadow.js
- src/gameobjects/text/typedefs/TextStyle.js
- src/gameobjects/text/typedefs/TextWordWrap.js
- src/gameobjects/text/typedefs/index.js
- src/input/InputPluginCache.js
- src/physics/arcade/ArcadeImage.js
- src/physics/arcade/ArcadeSprite.js
- src/physics/arcade/components/OverlapCirc.js
- src/physics/arcade/components/OverlapRect.js
- src/physics/arcade/components/Pushable.js
- src/physics/arcade/components/index.js
- src/physics/index.js
- src/physics/matter-js/Factory.js
- src/physics/matter-js/MatterGameObject.js
- src/physics/matter-js/MatterImage.js
- src/physics/matter-js/MatterPhysics.js
- src/physics/matter-js/MatterSprite.js
- src/physics/matter-js/MatterTileBody.js
- src/physics/matter-js/PhysicsEditorParser.js
- src/physics/matter-js/PhysicsJSONParser.js
- src/physics/matter-js/PointerConstraint.js
- src/physics/matter-js/World.js
- src/physics/matter-js/components/Bounce.js
- src/physics/matter-js/components/Collision.js
- src/physics/matter-js/components/Force.js
- src/physics/matter-js/components/Friction.js
- src/physics/matter-js/components/Gravity.js
- src/physics/matter-js/components/Mass.js
- src/physics/matter-js/components/Sensor.js
- src/physics/matter-js/components/SetBody.js
- src/physics/matter-js/components/Sleep.js
- src/physics/matter-js/components/Transform.js
- src/physics/matter-js/components/Velocity.js
- src/physics/matter-js/events/DRAG_END_EVENT.js
- src/physics/matter-js/events/DRAG_EVENT.js
- src/physics/matter-js/events/DRAG_START_EVENT.js
- src/physics/matter-js/index.js
- src/physics/matter-js/lib/body/Body.js
- src/physics/matter-js/lib/body/Composite.js
- src/physics/matter-js/lib/collision/Collision.js
- src/physics/matter-js/lib/collision/Contact.js
- src/physics/matter-js/lib/collision/Detector.js
- src/physics/matter-js/lib/collision/Pair.js
- src/physics/matter-js/lib/collision/Pairs.js
- src/physics/matter-js/lib/collision/Resolver.js
- src/physics/matter-js/lib/constraint/Constraint.js
- src/physics/matter-js/lib/core/Common.js
- src/physics/matter-js/lib/core/Engine.js
- src/physics/matter-js/lib/core/Matter.js
- src/physics/matter-js/lib/core/Runner.js
- src/physics/matter-js/lib/factory/Bodies.js
- src/physics/matter-js/lib/factory/Composites.js
- src/physics/matter-js/lib/plugins/MatterAttractors.js
- src/physics/matter-js/lib/plugins/MatterCollisionEvents.js
- src/physics/matter-js/lib/plugins/MatterWrap.js
- src/physics/matter-js/lib/render/Render.js
- src/physics/matter-js/poly-decomp/index.js
- src/physics/matter-js/typedefs/MatterDebugConfig.js
- src/physics/matter-js/typedefs/MatterRunnerConfig.js
- src/physics/matter-js/typedefs/MatterWorldConfig.js
- types/matter.d.ts

</details>



The Matter.js Physics integration in Phaser provides a powerful and feature-rich rigid body physics engine, enabling complex simulations with compound bodies, realistic collisions, constraints, and more. This page documents the core classes, components, and systems that comprise Phaser's Matter.js Physics plugin, detailing the internal architecture, data flow, and usage patterns.

---

## Purpose and Scope

This section covers the usage and implementation of the MatterPhysics plugin within Phaser. It explains the roles and relationships among key classes such as `MatterPhysics`, `World`, and `Factory`, along with Game Object wrappers like `MatterSprite` and `MatterImage`. It also details the specialized classes like `MatterTileBody`, the pointer interaction system via `PointerConstraint`, the `SetBody` component mixin for physics body management, and the `PhysicsEditorParser` for importing physics shapes. Finally, it references the embedded Matter.js physics engine library utilized by Phaser.

---

## 1. MatterPhysics Plugin

### Overview

`MatterPhysics` acts as the main interface between a Phaser Scene and the Matter.js physics engine. It encapsulates the creation and management of the Matter world (`World` instance), the factory for body creation (`Factory`), and exposes key Matter modules for convenience.

It integrates tightly with Phaser's Scene lifecycle and Input systems to provide a seamless physics simulation environment.

### Key Responsibilities

- Holding a reference to the active Phaser Scene and its Systems [src/physics/matter-js/MatterPhysics.js:108-117]().
- Parsing and managing Matter World configuration [src/physics/matter-js/MatterPhysics.js:126]().
- Providing access to the Matter Physics World, Factory, and Body utility modules [src/physics/matter-js/MatterPhysics.js:133-175]().
- Proxying Matter.js core modules such as `Composite`, `Constraint`, `Body`, `Bounds`, and geometry utilities [src/physics/matter-js/MatterPhysics.js:175-230]().
- Setting up the decomposition library for concave polygons via `poly-decomp` [src/physics/matter-js/MatterPhysics.js:36]().
- Listening to scene events to manage physics updates.

### Initialization and Config

On construction (see [src/physics/matter-js/MatterPhysics.js:95-163]()), `MatterPhysics`:

- Stores the scene reference, and system references.
- Parses the Matter World config from scene or game config defaults.
- Creates a `Matter.World` instance and a `Matter.Factory` instance bound to the world.
- Sets up a variety of utility references to popular Matter.js submodules.

### Usage

You interact with the plugin via `this.matter` inside a Scene. This uses the Factory internally to create and add bodies [src/physics/matter-js/Factory.js:21-34]().

**Sources:** [src/physics/matter-js/MatterPhysics.js:1-180](), [src/physics/matter-js/Factory.js:1-75]()

---

## 2. World Class

### Overview

`World` manages the core Matter.js physics simulation instance within Phaser. It creates the Matter Engine, manages composite objects, timing, gravity, and debug visualization [src/physics/matter-js/World.js:25-36]().

It extends Phaser's `EventEmitter` and proxies Matter.js events, providing a modular integration into the Scene update loop [src/physics/matter-js/World.js:47-55]().

### Internal Data Flow and Lifecycle

- The Matter Engine (`this.engine`) and the root Matter World composite (`this.localWorld`) are created with the given configuration [src/physics/matter-js/World.js:73-82]().
- Gravity vector configuration is applied during construction [src/physics/matter-js/World.js:84-93]().
- Runner configuration controls the simulation update timing and iteration counts [src/physics/matter-js/World.js:144-163]().
- Automatically calls `Engine.update` every time the game steps if `autoUpdate` is enabled [src/physics/matter-js/World.js:166-175]().
- Handles debug graphics creation and rendering when enabled [src/physics/matter-js/World.js:177-195]().

### Properties

- `scene`: Reference to the Phaser Scene [src/physics/matter-js/World.js:64]().
- `engine`: The Matter.js engine instance [src/physics/matter-js/World.js:73]().
- `localWorld`: The Matter.js World composite of bodies and constraints [src/physics/matter-js/World.js:82]().
- `walls`: Four bodies representing the bounds of the physics world [src/physics/matter-js/World.js:102]().
- `runner`: The configured Matter.js Runner instance [src/physics/matter-js/World.js:163]().

### Diagram: MatterPhysics to World Interaction

```mermaid
classDiagram
    class MatterPhysics {
        +scene: Scene
        +config: MatterWorldConfig
        +world: World
        +add: Factory
        +body: Body
        +composite: Composite
    }
    class World {
        +engine: MatterJS_Engine
        +localWorld: MatterJS_World
        +update(time, delta): void
        +setGravity(x, y, scale): void
        +drawDebug: boolean
    }
    MatterPhysics --> World : "has instance (this.world)"
    World --> MatterJS_Engine : "encapsulates (Engine.create)"
```

**Sources:** [src/physics/matter-js/World.js:1-200](), [src/physics/matter-js/MatterPhysics.js:133-136]()

---

## 3. Factory Class

### Overview

The `Factory` provides convenient methods to create Matter.js physics bodies and automatically add them to the physics world [src/physics/matter-js/Factory.js:21-34]().

### Responsibilities and Methods

- Create common body shapes: `rectangle`, `circle`, `polygon`, `trapezoid` [src/physics/matter-js/Factory.js:91-168]().
- Create bodies from vertices using `fromVertices` [src/physics/matter-js/Factory.js:171-189]().
- Create Phaser GameObject wrappers with physics bodies: `MatterSprite`, `MatterImage` [src/physics/matter-js/Factory.js:12-14]().
- Add bodies to the `World` on creation [src/physics/matter-js/Factory.js:95]().

### Diagram: Factory Creation Flow

```mermaid
flowchart TD
    A["Factory.rectangle()"] --> B["Bodies.rectangle()"]
    B --> C["MatterJS_Body.create()"]
    C --> D["World.add(body)"]
    D --> E["Return Body Instance"]
```

**Sources:** [src/physics/matter-js/Factory.js:1-200](), [src/physics/matter-js/lib/factory/Bodies.js]()

---

## 4. MatterSprite, MatterImage, and MatterGameObject

### Overview

These classes extend Phaser's core Game Objects to integrate them with Matter.js physics. They mix in several Matter components to handle physics behavior and synchronization.

- **MatterSprite:** Extends `Phaser.GameObjects.Sprite`. Supports animation and uses `Components.SetBody` [src/physics/matter-js/MatterSprite.js:80-97]().
- **MatterImage:** Extends `Phaser.GameObjects.Image`. Lightweight static image with a physics body [src/physics/matter-js/MatterImage.js:71-88]().
- **MatterGameObject:** The base class for matter-enabled game objects [src/physics/matter-js/MatterGameObject.js]().

### Components Mixed In

Both Sprite and Image mix in a standard suite of physics components: `Bounce`, `Collision`, `Force`, `Friction`, `Gravity`, `Mass`, `Sensor`, `SetBody`, `Sleep`, `Static`, `Transform`, and `Velocity` [src/physics/matter-js/MatterSprite.js:84-97](), [src/physics/matter-js/MatterImage.js:75-88]().

### Initialization

On construction, a rectangular body matching the frame dimensions is created by default unless a `shape` is provided in `options` [src/physics/matter-js/MatterSprite.js:141-150]().

### Diagram: Game Object Integration

```mermaid
classDiagram
    class MatterSprite {
        +world: World
        +anims: AnimationState
        +setBody(shape, options)
        +setRectangle(width, height, options)
    }
    class MatterImage {
        +world: World
        +setBody(shape, options)
    }
    class SetBody {
        +setBody(config, options)
        +setRectangle(width, height, options)
        +setCircle(radius, options)
        +setExistingBody(body, addToWorld)
    }
    MatterSprite --|> Sprite
    MatterImage --|> Image
    MatterSprite ..|> SetBody : "Mixins"
    MatterImage ..|> SetBody : "Mixins"
```

**Sources:** [src/physics/matter-js/MatterSprite.js:1-158](), [src/physics/matter-js/MatterImage.js:1-147](), [src/physics/matter-js/components/SetBody.js:21-41]()

---

## 5. MatterTileBody

### Overview

`MatterTileBody` associates a single Matter physics body with a tile from Phaser's Tilemap system [src/physics/matter-js/MatterTileBody.js:18-28]().

### Key Features

- Wraps a Phaser Tile and creates a corresponding Matter body [src/physics/matter-js/MatterTileBody.js:66-77]().
- Supports shapes from Tiled collision groups or defaults to a rectangle [src/physics/matter-js/MatterTileBody.js:105-118]().
- Handles tile flipping by scaling the body using `Body.scale` [src/physics/matter-js/MatterTileBody.js:124-131]().
- Mixes in components like `Bounce`, `Friction`, `Gravity`, and `Static` [src/physics/matter-js/MatterTileBody.js:53-62]().

**Sources:** [src/physics/matter-js/MatterTileBody.js:1-160]()

---

## 6. PointerConstraint

### Overview

`PointerConstraint` enables click-and-drag interaction for Matter physics bodies via input pointers [src/physics/matter-js/PointerConstraint.js:20-28]().

### Core Functionality

- Listens to `POINTER_DOWN` and `POINTER_UP` events [src/physics/matter-js/PointerConstraint.js:153-154]().
- On down, captures the pointer and camera [src/physics/matter-js/PointerConstraint.js:169-176]().
- In `update`, it performs hit testing against bodies in the world using `Detector.canCollide` and `Bounds.contains` [src/physics/matter-js/PointerConstraint.js:207-250]().
- Uses a native Matter Constraint to link the body to the pointer position [src/physics/matter-js/PointerConstraint.js:149]().

**Sources:** [src/physics/matter-js/PointerConstraint.js:1-250]()

---

## 7. SetBody Component Mixins

### Overview

The `SetBody` component provides methods to configure physics bodies for Game Objects [src/physics/matter-js/components/SetBody.js:18-21]().

### Capabilities

- `setRectangle`, `setCircle`, `setPolygon`, `setTrapezoid` methods [src/physics/matter-js/components/SetBody.js:29-101]().
- `setExistingBody(body, addToWorld)`: Assigns an external body and updates the Game Object's origin based on the body's center of mass or offset [src/physics/matter-js/components/SetBody.js:108-173]().
- `setBody(config, options)`: High-level method that parses strings (like 'circle') or config objects to generate the body [src/physics/matter-js/components/SetBody.js:182-185]().

**Sources:** [src/physics/matter-js/components/SetBody.js:1-185]()

---

## 8. PhysicsEditorParser

### Overview

`PhysicsEditorParser` imports physics body data created in third-party tools like PhysicsEditor. It is used by `SetBody` and `Factory` to create complex, multi-part bodies from JSON data [src/physics/matter-js/components/SetBody.js:11](), [src/physics/matter-js/Factory.js:16]().

---

## 9. Bundled Matter.js Library

Phaser includes a bundled version of Matter.js. Key modules include:

- **Engine:** Manages the simulation state and updates [src/physics/matter-js/lib/core/Engine.js:8-11]().
- **Body:** Methods for creating and manipulating rigid bodies. A `Matter.Body` is a rigid body that can be simulated by a `Matter.Engine` [src/physics/matter-js/lib/body/Body.js:2-8]().
- **Engine.update:** Moves the simulation forward by `delta` ms [src/physics/matter-js/lib/core/Engine.js:84](). It handles gravity application, integration, and constraint solving [src/physics/matter-js/lib/core/Engine.js:133-150]().

### Default Body Properties
When a body is created via `Body.create`, it is initialized with defaults for `density` (0.001), `friction` (0.1), `restitution` (0), and `frictionAir` (0.01) [src/physics/matter-js/lib/body/Body.js:65-69]().

### Diagram: Engine Update Loop

```mermaid
flowchart TD
    A["Engine.update(engine, delta)"] --> B["Events.trigger('beforeUpdate')"]
    B --> C["Sleeping.update()"]
    C --> D["Engine._bodiesApplyGravity()"]
    D --> E["Engine._bodiesUpdate() (Integration)"]
    E --> F["Constraint.solveAll()"]
    F --> G["Detector.collisions()"]
    G --> H["Pairs.update()"]
    H --> I["Resolver.solvePosition()"]
    I --> J["Resolver.solveVelocity()"]
    J --> K["Events.trigger('afterUpdate')"]
```

**Sources:** [src/physics/matter-js/lib/core/Engine.js:84-210](), [src/physics/matter-js/lib/body/Body.js:39-116]()

---

# Summary Diagram: Mapping Natural Language Concepts to Code Entities

```mermaid
graph TD
    Scene["Phaser Scene"] -->|this.matter| MatterPhysics["MatterPhysics (MatterPhysics.js)"]
    MatterPhysics -->|this.matter.world| World["World (World.js)"]
    MatterPhysics -->|this.matter.add| Factory["Factory (Factory.js)"]
    
    Factory -->|creates| MatterSprite["MatterSprite (MatterSprite.js)"]
    Factory -->|creates| MatterImage["MatterImage (MatterImage.js)"]
    
    MatterSprite -->|mixes| SetBody["SetBody Component (SetBody.js)"]
    MatterSprite -->|synchronizes| Transform["Transform Component (Transform.js)"]
    
    World -->|updates| Engine["MatterJS_Engine (lib/core/Engine.js)"]
    Engine -->|manages| Body["MatterJS_Body (lib/body/Body.js)"]
    
    Tile["Tilemap Tile"] -->|wrapped by| MatterTileBody["MatterTileBody (MatterTileBody.js)"]
    
    Input["User Input"] -->|drag| PointerConstraint["PointerConstraint (PointerConstraint.js)"]
```

**Sources:** [src/physics/matter-js/MatterPhysics.js](), [src/physics/matter-js/World.js](), [src/physics/matter-js/Factory.js](), [src/physics/matter-js/components/Transform.js]()

---

# Page: Input System

# Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/input/CreateInteractiveObject.js
- src/input/InputManager.js
- src/input/InputPlugin.js
- src/input/gamepad/Axis.js
- src/input/gamepad/Button.js
- src/input/gamepad/Gamepad.js
- src/input/keyboard/KeyboardManager.js
- src/input/keyboard/KeyboardPlugin.js
- src/input/keyboard/combo/KeyCombo.js
- src/input/keyboard/index.js
- src/input/keyboard/keys/Key.js
- src/input/mouse/MouseManager.js
- src/input/touch/TouchManager.js
- src/input/typedefs/InteractiveObject.js

</details>



The Phaser Input System is responsible for handling all user input in a Phaser game, including mouse, touch, keyboard, and gamepad interactions. It provides a centralized way to capture input events, process them, and distribute them to the appropriate game objects. This document covers the architecture and core components of the input system, how events flow through the system, and how to work with different input types.

For specific details about pointer input (mouse and touch), see [Pointer Input](#8.1). For information about keyboard input, see [Keyboard Input](#8.2). For gamepad input, see [Gamepad Input](#8.3).

## System Architecture

The Input System follows a hierarchical structure with several key components working together:

### Architecture Overview

```mermaid
graph TD
    subgraph "Game Level (Global)"
        A["Phaser.Game"] --> B["Phaser.Input.InputManager"]
        B --> C["Phaser.Input.Mouse.MouseManager"]
        B --> D["Phaser.Input.Touch.TouchManager"]
        B --> E["Phaser.Input.Keyboard.KeyboardManager"]
        B --> F["Phaser.Input.Pointer[]"]
        F --> G["Phaser.Input.Pointer (mousePointer)"]
        F --> H["Phaser.Input.Pointer (touch pointers)"]
        B --> I["Phaser.Input.Pointer (activePointer)"]
    end
    
    subgraph "Scene Level (Plugin)"
        J["Phaser.Scene"] --> K["Phaser.Input.InputPlugin"]
        K --> L["Phaser.Types.Input.InteractiveObject[]"]
        K --> M["_draggable[]"]
        K --> N["_list[]"]
    end
    
    B -.-> K
```

Sources: [src/input/InputManager.js:41-201](), [src/input/InputPlugin.js:74-300]()

### Key Components:

1.  **InputManager**: The central manager for all input handling across the entire game instance [src/input/InputManager.js:41-45]().
2.  **InputPlugin**: Each scene has its own `InputPlugin` (accessed via `this.input`) that handles input for that scene's objects [src/input/InputPlugin.js:30-33]().
3.  **Pointer**: Objects that represent mouse or touch inputs. The first entry in the `pointers` array is reserved for the mouse pointer, while subsequent entries handle multi-touch [src/input/InputManager.js:155-165]().
4.  **Specialized Managers**: Separate managers for keyboard, mouse, and touch input are owned by the `InputManager` [src/input/InputManager.js:128-153]().

## Input Manager

The `InputManager` (`Phaser.Input.InputManager`) is the core component that oversees all input handling in a Phaser game. It's created during game initialization and maintains specialized managers for different input types, along with a collection of pointers.

### InputManager Class Structure

```mermaid
classDiagram
    class InputManager {
        +game: Phaser.Game
        +enabled: boolean
        +events: Phaser.Events.EventEmitter
        +mouse: Phaser.Input.Mouse.MouseManager
        +touch: Phaser.Input.Touch.TouchManager
        +keyboard: Phaser.Input.Keyboard.KeyboardManager
        +pointers: Phaser.Input.Pointer[]
        +activePointer: Phaser.Input.Pointer
        +mousePointer: Phaser.Input.Pointer
        +canvas: HTMLCanvasElement
        +addPointer(quantity)
        +setDefaultCursor(cursor)
    }
```

Sources: [src/input/InputManager.js:41-201]()

The `InputManager`:
-   Creates and manages input devices based on the game configuration [src/input/InputManager.js:128-153]().
-   Maintains `Pointer` objects for tracking mouse/touch input [src/input/InputManager.js:180-187]().
-   The `mousePointer` is always the first pointer in the array if enabled [src/input/InputManager.js:198]().

## Input Plugin

Every Scene in Phaser has its own `InputPlugin` (`Phaser.Input.InputPlugin`), which handles input specifically for that scene. The `InputPlugin` maintains lists of interactive objects and processes input events for them.

### InputPlugin Class Structure

```mermaid
classDiagram
    class InputPlugin {
        +scene: Phaser.Scene
        +manager: Phaser.Input.InputManager
        +enabled: boolean
        +topOnly: boolean
        +pollRate: number
        +_list: Phaser.GameObjects.GameObject[]
        +_draggable: Phaser.GameObjects.GameObject[]
        +setInteractive(gameObject, hitArea, callback)
        +setDraggable(gameObject, value)
        +hitTestPointer(pointer)
    }
```

Sources: [src/input/InputPlugin.js:74-274]()

Key features of the `InputPlugin`:
-   Maintains lists of interactive objects within the scene (`_list`, `_draggable`) [src/input/InputPlugin.js:272-274]().
-   Injects specialized plugins like `KeyboardPlugin` via `InputPluginCache` [src/input/InputPlugin.js:159]().
-   Processes pointer events and distributes them to game objects.

## Pointer System

The Pointer system provides a unified way to handle both mouse and touch input through a common interface. Pointers track position, button states, and movement.

For details, see [Pointer Input](#8.1).

## Interactive Objects

Game objects can be made interactive through the `InputPlugin`. When a game object is interactive, it can respond to pointer events like clicks, drags, and hovers.

### InteractiveObject Creation Flow

```mermaid
graph TD
    A["Phaser.GameObjects.GameObject"] --> B["gameObject.setInteractive()"]
    B --> C["Phaser.Input.InputPlugin.enable()"]
    C --> D["Phaser.Input.CreateInteractiveObject()"]
    D --> E["gameObject.input = InteractiveObject"]
    E --> F["Add to InputPlugin._list[]"]
```

Sources: [src/input/InputPlugin.js:43-50](), [src/input/CreateInteractiveObject.js:28-68]()

The `InteractiveObject` created contains:
-   References to the game object and hit area (`gameObject`, `hitArea`) [src/input/CreateInteractiveObject.js:32-43]().
-   Local coordinates for pointer interaction (`localX`, `localY`) [src/input/CreateInteractiveObject.js:50-51]().
-   Drag state and coordinates (`dragState`, `dragStartX`, `dragStartY`, etc.) [src/input/CreateInteractiveObject.js:56-65]().

## Event Flow

Understanding how events flow through the input system is crucial:

### Event Distribution Sequence

```mermaid
sequenceDiagram
    participant DOM as "DOM Events"
    participant MouseMgr as "Phaser.Input.Mouse.MouseManager"
    participant TouchMgr as "Phaser.Input.Touch.TouchManager"
    participant IM as "Phaser.Input.InputManager"
    participant IP as "Phaser.Input.InputPlugin"
    participant GO as "Phaser.GameObjects.GameObject"
    
    DOM->>MouseMgr: Mouse events (mousedown, etc.)
    DOM->>TouchMgr: Touch events (touchstart, etc.)
    MouseMgr->>IM: Update Pointer state
    TouchMgr->>IM: Update Pointer states
    IM->>IP: update()
    IP->>IP: hitTestPointer()
    IP->>GO: Emit events (pointerdown, etc.)
```

Sources: [src/input/mouse/MouseManager.js:18-20](), [src/input/touch/TouchManager.js:18-20](), [src/input/InputManager.js:21-31]()

## Polling System

The input system can poll for input state changes even when no DOM events occur. This is controlled through the `pollRate` property on the `InputPlugin`:

| `pollRate` value | Behavior |
| :--------------- | :------------------------------------ |
| -1 (default)     | Only poll on user movement            |
| 0                | Poll every frame (constant checking)  |
| > 0              | Poll every N milliseconds             |

Sources: [src/input/InputPlugin.js:202-212]()

## Drag and Drop System

The Input System provides a robust drag and drop capability. A drag operation moves through states: `0` (not dragged), `1` (being checked), and `2` (being dragged) [src/input/CreateInteractiveObject.js:53-56]().

Key drag properties on the `InputPlugin`:
-   `dragDistanceThreshold`: Distance in pixels a pointer must move to start a drag [src/input/InputPlugin.js:251]().
-   `dragTimeThreshold`: Time in ms a pointer must be held before dragging starts [src/input/InputPlugin.js:261]().

Sources: [src/input/InputPlugin.js:251-270](), [src/input/CreateInteractiveObject.js:53-65]()

## Child Pages

For more detailed information on specific input types, refer to the respective Wiki pages:

-   **[Pointer Input](#8.1)** — Working with mouse and touch input. Covers `Pointer` class, `MouseManager`, `TouchManager`, `InteractiveObject`, hit testing, and coordinate transformation.
-   **[Keyboard Input](#8.2)** — Handling keyboard input. Covers `KeyboardPlugin`, `KeyboardManager`, `Key` object, `KeyCodes`, and `KeyCombo`.
-   **[Gamepad Input](#8.3)** — Using gamepad/controller input. Covers the `Gamepad` class, `Button`, and `Axis`.

---

# Page: Pointer Input

# Pointer Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/input/CreateInteractiveObject.js
- src/input/InputManager.js
- src/input/InputPlugin.js
- src/input/Pointer.js
- src/input/gamepad/Axis.js
- src/input/gamepad/Button.js
- src/input/gamepad/Gamepad.js
- src/input/keyboard/KeyboardManager.js
- src/input/keyboard/KeyboardPlugin.js
- src/input/keyboard/combo/KeyCombo.js
- src/input/keyboard/index.js
- src/input/keyboard/keys/Key.js
- src/input/mouse/MouseManager.js
- src/input/touch/TouchManager.js
- src/input/typedefs/InteractiveObject.js

</details>



## Overview

The Pointer Input system in Phaser handles all input from mouse and touch devices, providing a unified interface for both input types. This system tracks pointer positions, button states, movement, and timing to enable various interactions in your game.

Phaser creates pointers as needed, with the first pointer (`pointer1`) always available, representing either the mouse or the primary touch input. Additional pointers are created to support multi-touch functionality via the `InputPlugin.addPointer` method [src/input/Pointer.js:15-21]().

Sources: [src/input/Pointer.js:15-37]()

## Pointer Architecture

The Pointer system combines both mouse and touch inputs into a single unified system. Each pointer instance encapsulates the state and behavior of an input source, whether from a mouse or a touch event.

### Pointer System Architecture

```mermaid
flowchart TD
    InputManager["InputManager"] --> MouseManager["MouseManager"]
    InputManager --> TouchManager["TouchManager"]
    InputManager --> KeyboardManager["KeyboardManager"]

    MouseManager --> DOMMouseEvents["DOM Mouse Events"]
    TouchManager --> DOMTouchEvents["DOM Touch Events"]
    KeyboardManager --> DOMKeyboardEvents["DOM Keyboard Events"]

    DOMMouseEvents --> InputManagerProcess["InputManager Processing"]
    DOMTouchEvents --> InputManagerProcess
    DOMKeyboardEvents --> InputManagerProcess

    InputManagerProcess --> Pointer["Pointer (id: 0 to n)"]
    Pointer --> InputPlugin["InputPlugin (per Scene)"]

    InputPlugin --> InteractiveObject["InteractiveObject (per GameObject)"]
    InteractiveObject --> HitTest["Hit Testing"]
    InteractiveObject --> DragDrop["Drag & Drop State Machine"]

    InputPlugin --> SceneEvents["Scene Input Events"]
    InteractiveObject --> GameObjectEvents["GameObject Input Events"]

    subgraph Game_Configuration ["Game Configuration"]
        configInputMouse["input.mouse"]
        configInputTouch["input.touch"]
        configInputKeyboard["input.keyboard"]
        configInputActivePointers["input.activePointers"]
        configInputSmoothFactor["input.smoothFactor"]
        configInputMouseEventTarget["input.mouseEventTarget"]
        configInputTouchEventTarget["input.touchEventTarget"]
        configInputKeyboardEventTarget["input.keyboardEventTarget"]
    end

    configInputMouse --> MouseManager
    configInputTouch --> TouchManager
    configInputKeyboard --> KeyboardManager
    configInputActivePointers --> InputManager
    configInputSmoothFactor --> Pointer
    configInputMouseEventTarget --> MouseManager
    configInputTouchEventTarget --> TouchManager
    configInputKeyboardEventTarget --> KeyboardManager
```

The `InputManager` [src/input/InputManager.js:41-45]() is the central hub for all input. It initializes `MouseManager` [src/input/InputManager.js:143](), `TouchManager` [src/input/InputManager.js:152](), and `KeyboardManager` [src/input/InputManager.js:134]() based on the game configuration. These managers listen to native DOM events and queue them for processing. The `InputManager` then processes these events, updates `Pointer` objects [src/input/InputManager.js:180-187](), and dispatches them to the `InputPlugin` [src/input/InputPlugin.js:74-81]() associated with each `Scene`. The `InputPlugin` handles scene-specific input logic, including hit testing against `InteractiveObject`s and managing drag-and-drop operations.

Each `Pointer` object represents a single input point. By default, Phaser creates pointers based on the `input.activePointers` configuration [src/input/InputManager.js:178-187]().

Sources: [src/input/Pointer.js:38-42](), [src/input/InputManager.js:41-45](), [src/input/InputManager.js:134-152](), [src/input/InputManager.js:178-187](), [src/input/InputPlugin.js:74-81]()

## Pointer Object

The `Pointer` class contains properties and methods to track input state across both mouse and touch interactions.

### Pointer Class Entity Map

```mermaid
classDiagram
    class Pointer {
        +manager: InputManager
        +id: number
        +event: TouchEvent|MouseEvent|WheelEvent
        +downElement: any
        +upElement: any
        +camera: Camera
        +button: number
        +buttons: number
        +position: Vector2
        +prevPosition: Vector2
        +midPoint: Vector2
        +velocity: Vector2
        +worldX: number
        +worldY: number
        +isDown: boolean
        +primaryDown: boolean
        +wasTouch: boolean
        +downX: number
        +downY: number
        +upX: number
        +upY: number
        +downTime: number
        +upTime: number
        +moveTime: number
        +active: boolean
        +dirty: boolean
        +getDistance() number
        +getDuration() number
        +getAngle() number
        +positionToCamera(camera, output) Vector2
    }
```

The `Pointer` object [src/input/Pointer.js:38]() tracks:
- **Spatial Data**: Current screen coordinates (`position`) [src/input/Pointer.js:148-153](), previous positions (`prevPosition`) [src/input/Pointer.js:156-167](), and world coordinates (`worldX`, `worldY`) [src/input/Pointer.js:264-275]().
- **Button States**: The button that triggered the last event (`button`) [src/input/Pointer.js:108-123]() and a bitmask of all held buttons (`buttons`) [src/input/Pointer.js:126-143]().
- **Temporal Data**: Timestamps for down, up, and move events (`downTime`, `upTime`, `moveTime`) [src/input/Pointer.js:290-329]().
- **Movement**: Real-time `velocity` [src/input/Pointer.js:188-192]() and interpolation via `smoothFactor` [src/input/Pointer.js:225-236]().
- **Source Context**: Whether the input was touch-based (`wasTouch`) [src/input/Pointer.js:376-386]() and the DOM elements involved (`downElement`, `upElement`) [src/input/Pointer.js:72-93]().

Sources: [src/input/Pointer.js:38-400]()

## Position Tracking

Pointer positions are tracked in multiple coordinate systems:

| Property | Description |
|----------|-------------|
| `position` | Current screen coordinates as a `Vector2` [src/input/Pointer.js:148-153]() |
| `worldX`, `worldY` | Game world coordinates translated through the current camera [src/input/Pointer.js:264-275]() |
| `prevPosition` | Position before the most recent update [src/input/Pointer.js:156-167]() |
| `downX`, `downY` | Position where the pointer was last pressed down [src/input/Pointer.js:448-459]() |
| `upX`, `upY` | Position where the pointer was last released [src/input/Pointer.js:462-473]() |

The `positionToCamera` method [src/input/Pointer.js:520-536]() converts screen coordinates to world coordinates relative to a specific camera.

Sources: [src/input/Pointer.js:148-167](), [src/input/Pointer.js:264-275](), [src/input/Pointer.js:448-473](), [src/input/Pointer.js:520-536]()

## Button States

Phaser tracks mouse buttons using a bitmask and specific button IDs:

- **button**: The ID of the button that changed state (e.g., 0: Left, 1: Middle, 2: Right) [src/input/Pointer.js:108-123]().
- **buttons**: A bitmask representing all currently held buttons (1: Left, 2: Right, 4: Middle, 8: Back, 16: Forward) [src/input/Pointer.js:126-143]().

On touch devices, `button` is always 0 and `buttons` reflects the touch state [src/input/Pointer.js:111-143]().

Sources: [src/input/Pointer.js:108-143]()

## Pointer Events Flow

The lifecycle of an input event from the DOM to a Game Object:

```mermaid
sequenceDiagram
    participant DOM as "DOM (Window/Canvas)"
    participant Manager as "Mouse/TouchManager"
    participant IM as "InputManager"
    participant IP as "InputPlugin (Scene)"
    participant IO as "InteractiveObject"

    DOM->>Manager: native event (mousedown/touchstart)
    Manager->>IM: queue event
    IM->>IM: update cycle
    IM->>IM: transformPointer(pointer, event)
    IM->>IP: processPointerDown(pointer)
    IP->>IP: hitTest(pointer, gameObjects, camera)
    IP->>IO: hitAreaCallback(hitArea, localX, localY)
    IO-->>IP: true (Hit detected)
    IP->>IP: Sort by display list depth
    Note over IP: If topOnly is true, only top object wins
    IP->>IO: Dispatch 'pointerdown' on GameObject
    IP->>IP: Emit 'pointerdown' on Scene.input
```

1.  **Managers**: `MouseManager` [src/input/mouse/MouseManager.js:30]() and `TouchManager` [src/input/touch/TouchManager.js:30]() capture native DOM events.
2.  **InputManager**: Processes the event queue during the game loop [src/input/InputManager.js:41]().
3.  **Coordinate Transformation**: Native coordinates are transformed into canvas-space.
4.  **Hit Testing**: The `InputPlugin` [src/input/InputPlugin.js:74]() performs a hit test using the `hitAreaCallback` defined in the `InteractiveObject` [src/input/CreateInteractiveObject.js:28]().
5.  **Event Dispatch**: Confirmed hits trigger events on both the Game Object and the Scene Input Plugin [src/input/InputPlugin.js:35-51]().

Sources: [src/input/InputManager.js:41](), [src/input/InputPlugin.js:74](), [src/input/CreateInteractiveObject.js:28](), [src/input/mouse/MouseManager.js:30](), [src/input/touch/TouchManager.js:30]()

## Interactive Objects

An `InteractiveObject` is a data structure created via `CreateInteractiveObject` [src/input/CreateInteractiveObject.js:28]() when a Game Object is enabled for input.

| Property | Description |
|----------|-------------|
| `hitArea` | The geometry shape (e.g., Rectangle, Circle) used for intersection [src/input/CreateInteractiveObject.js:43]() |
| `hitAreaCallback` | The function that performs the "contains" check [src/input/CreateInteractiveObject.js:44]() |
| `dragState` | `0`: Not dragged, `1`: Checking, `2`: Dragging [src/input/CreateInteractiveObject.js:53-56]() |
| `dropZone` | Boolean indicating if the object can receive drag-drops [src/input/CreateInteractiveObject.js:36]() |
| `localX`, `localY` | Pointer coordinates relative to the object's origin [src/input/CreateInteractiveObject.js:50-51]() |

Sources: [src/input/CreateInteractiveObject.js:28-68]()

## Advanced Input Settings

### topOnly Flag
The `InputPlugin.topOnly` property [src/input/InputPlugin.js:185]() defaults to `true`. When enabled, only the top-most Game Object in the display list receives input events. If `false`, all overlapping interactive objects under the pointer will trigger events.

### Drag and Drop
The drag state machine is managed via the `dragState` property [src/input/CreateInteractiveObject.js:53](). Objects marked `draggable: true` [src/input/CreateInteractiveObject.js:35]() are monitored for movement after a `pointerdown`. If the pointer moves beyond a specific threshold, the state transitions to `2` (Dragging) [src/input/CreateInteractiveObject.js:56]().

### Coordinate Transformation
Phaser handles nested transformations (e.g., inside Containers) by using the Game Object's world transform matrix to invert the pointer position into local space before running the `hitAreaCallback` [src/input/CreateInteractiveObject.js:50-51]().

Sources: [src/input/InputPlugin.js:185](), [src/input/CreateInteractiveObject.js:35-56]()

---

# Page: Keyboard Input

# Keyboard Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/input/CreateInteractiveObject.js
- src/input/InputManager.js
- src/input/InputPlugin.js
- src/input/gamepad/Axis.js
- src/input/gamepad/Button.js
- src/input/gamepad/Gamepad.js
- src/input/gamepad/configs/SNES_USB_Controller.js
- src/input/gamepad/configs/Sony_PlayStation_DualShock_4.js
- src/input/gamepad/configs/XBox360_Controller.js
- src/input/gamepad/configs/index.js
- src/input/keyboard/KeyboardManager.js
- src/input/keyboard/KeyboardPlugin.js
- src/input/keyboard/combo/KeyCombo.js
- src/input/keyboard/index.js
- src/input/keyboard/keys/Key.js
- src/input/keyboard/keys/KeyCodes.js
- src/input/mouse/MouseManager.js
- src/input/touch/TouchManager.js
- src/input/typedefs/InteractiveObject.js

</details>



This page documents how Phaser's keyboard input system works, detailing how to detect key presses, handle key states, and create complex key combinations in your games. For information about mouse and touch input, see Pointer Input.

## Overview

The keyboard input system in Phaser provides a structured way to handle keyboard events, transforming raw DOM keyboard events into an easy-to-use API. The system allows you to track the state of individual keys, detect key combinations, and respond to key events.

Title: Keyboard Input Data Flow
```mermaid
graph TD
    DOM["DOM Keyboard Events"] --> KeyboardManager["KeyboardManager"]
    KeyboardManager --> Queue["Event Queue (this.queue)"]
    Queue --> KP["KeyboardPlugin (Scene-level)"]
    KP --> K["Key Objects"]
    KP --> KC["KeyCombo Objects"]
    K --> GC["Game Code / Update Loop"]
    KC --> GC
```

Sources:
- [src/input/keyboard/KeyboardManager.js:46-53]()
- [src/input/keyboard/KeyboardPlugin.js:22-58]()

## Architecture

Keyboard input in Phaser follows a hierarchical structure where the global `InputManager` owns a `KeyboardManager`, while each `Scene` owns a `KeyboardPlugin`.

Title: Keyboard System Class Relationships
```mermaid
classDiagram
    class InputManager {
        +keyboard: KeyboardManager
    }
    class KeyboardManager {
        +queue: KeyboardEvent[]
        +captures: number[]
        +enabled: boolean
        +target: any
        +preventDefault: boolean
        +onKeyDown(event)
        +onKeyUp(event)
        +startListeners()
        +addCapture(keycode)
    }
    class InputPlugin {
        +keyboard: KeyboardPlugin
    }
    class KeyboardPlugin {
        +keys: Key[]
        +combos: KeyCombo[]
        +manager: KeyboardManager
        +enabled: boolean
        +addKey(keyCode)
        +addKeys(keys)
        +createCursorKeys()
        +addKeyCombo(keys, config)
        +checkDown(key, duration)
    }
    class Key {
        +keyCode: number
        +isDown: boolean
        +isUp: boolean
        +timeDown: number
        +timeUp: number
        +duration: number
        +repeats: number
        +getDuration()
        +reset()
    }
    class KeyCombo {
        +keyCodes: number[]
        +current: number
        +index: number
        +matched: boolean
        +resetOnMatch: boolean
        +maxKeyDelay: number
    }
    
    InputManager "1" --> "1" KeyboardManager : owns
    InputPlugin "1" --> "1" KeyboardPlugin : owns
    KeyboardPlugin "1" --> "*" Key : manages
    KeyboardPlugin "1" --> "*" KeyCombo : manages
    KeyboardPlugin ..> KeyboardManager : references
```

Sources:
- [src/input/InputManager.js:128-134]()
- [src/input/keyboard/KeyboardPlugin.js:67-183]()
- [src/input/keyboard/keys/Key.js:29-232]()
- [src/input/keyboard/KeyboardManager.js:30-144]()
- [src/input/keyboard/combo/KeyCombo.js:51-112]()

## Accessing the Keyboard Plugin

The `KeyboardPlugin` is a Scene-level system accessed through the Scene's input plugin. It is responsible for processing events from the global queue for its specific Scene.

```javascript
// In a Scene method
this.input.keyboard
```

You can enable or disable keyboard input for a specific scene using the `enabled` property [src/input/keyboard/KeyboardPlugin.js:123-131]().

Sources:
- [src/input/keyboard/KeyboardPlugin.js:29-33]()
- [src/input/keyboard/KeyboardPlugin.js:123-131]()

## Creating and Using Keys

### Creating Individual Keys

The `addKey` method creates and returns a `Key` object tied to a specific keyboard key [src/input/keyboard/KeyboardPlugin.js:475-539]().

```javascript
// Using key codes
var spaceKey = this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.SPACE);

// Using string representation
var aKey = this.input.keyboard.addKey('A');
```

Sources:
- [src/input/keyboard/KeyboardPlugin.js:475-539]()
- [src/input/keyboard/keys/KeyCodes.js:21-111]()

### Creating Multiple Keys

You can use `addKeys` to create an object containing multiple Key instances at once [src/input/keyboard/KeyboardPlugin.js:434-473]().

```javascript
// Using an object mapping
var keys = this.input.keyboard.addKeys({
    up: Phaser.Input.Keyboard.KeyCodes.W,
    left: Phaser.Input.Keyboard.KeyCodes.A,
    down: Phaser.Input.Keyboard.KeyCodes.S,
    right: Phaser.Input.Keyboard.KeyCodes.D
});
```

Sources:
- [src/input/keyboard/KeyboardPlugin.js:434-473]()

### Creating Cursor Keys

`createCursorKeys` is a helper that returns an object containing `up`, `down`, `left`, `right`, `space`, and `shift` [src/input/keyboard/KeyboardPlugin.js:396-411]().

Sources:
- [src/input/keyboard/KeyboardPlugin.js:396-411]()

## Key States and Events

A `Key` object maintains internal state updated by the `KeyboardPlugin` during the game loop.

Title: Key State Lifecycle
```mermaid
stateDiagram-v2
    [*] --> isUp: Default
    isUp --> isDown: Key Pressed (DOM keydown)
    isDown --> isDown: repeats++ (if held)
    isDown --> isUp: Key Released (DOM keyup)
    
    state isDown {
        direction LR
        _justDown: _justDown = true (one frame)
        Active: isDown = true
    }
```

Sources:
- [src/input/keyboard/keys/Key.js:77-94]()
- [src/input/keyboard/keys/Key.js:192-200]()
- [src/input/keyboard/keys/Key.js:202-211]()

### Checking Key States

In the update loop, you can poll the `Key` object for its current status:

*   `isDown`: `true` as long as the key is held [src/input/keyboard/keys/Key.js:77-84]().
*   `justDown`: `true` only for the frame the key was pressed [src/input/keyboard/keys/Key.js:353-363]().
*   `justUp`: `true` only for the frame the key was released [src/input/keyboard/keys/Key.js:365-375]().

Sources:
- [src/input/keyboard/keys/Key.js:353-375]()
- [src/input/keyboard/KeyboardPlugin.js:697-722]()

### Key Events

`Key` objects extend `EventEmitter` and emit local events:

```javascript
this.keyA.on('down', (key, event) => { ... });
this.keyA.on('up', (key, event) => { ... });
```

You can enable `emitOnRepeat` to fire the 'down' event continuously while the key is held [src/input/keyboard/keys/Key.js:180-190]().

Sources:
- [src/input/keyboard/keys/Key.js:31-37]()
- [src/input/keyboard/keys/Key.js:180-190]()

## Key Combinations (KeyCombo)

The `KeyCombo` class tracks a sequence of keys. It listens for the `ANY_KEY_DOWN` event from the `KeyboardPlugin` and processes the sequence [src/input/keyboard/combo/KeyCombo.js:214-221]().

```javascript
this.input.keyboard.createCombo('PHASER', { resetOnMatch: true });

this.input.keyboard.on('keycombomatch', (combo, event) => {
    console.log('Word matched!');
});
```

Sources:
- [src/input/keyboard/combo/KeyCombo.js:51-112]()
- [src/input/keyboard/combo/KeyCombo.js:214-230]()

## Keyboard Manager and Event Queueing

The `KeyboardManager` is a global helper that attaches listeners to the `target` (usually `window`) [src/input/keyboard/KeyboardManager.js:158-169]().

1.  **Event Capture**: Native events are pushed into `this.queue` [src/input/keyboard/KeyboardManager.js:194]().
2.  **Processing**: The `InputManager` triggers the processing of this queue during the game step.
3.  **Prevention**: If a key is in the `captures` array, `event.preventDefault()` is called to stop browser scrolling/behavior [src/input/keyboard/KeyboardManager.js:198-200]().

Sources:
- [src/input/keyboard/KeyboardManager.js:53]()
- [src/input/keyboard/KeyboardManager.js:186-200]()
- [src/input/keyboard/KeyboardManager.js:306-320]()

## Keyboard Modifiers

The `Key` object automatically captures the state of modifier keys at the time of the event:
*   `altKey` [src/input/keyboard/keys/Key.js:97-104]()
*   `ctrlKey` [src/input/keyboard/keys/Key.js:106-113]()
*   `shiftKey` [src/input/keyboard/keys/Key.js:115-122]()
*   `metaKey` (Command/Windows key) [src/input/keyboard/keys/Key.js:124-135]()

Sources:
- [src/input/keyboard/keys/Key.js:97-135]()

## Key Capture (preventDefault)

To prevent the browser from reacting to specific keys (like arrow keys scrolling the page), use `addCapture`:

```javascript
// Global capture for the whole game
this.input.keyboard.addCapture([ 37, 38, 39, 40 ]);
```

This populates the `captures` array in the `KeyboardManager` [src/input/keyboard/KeyboardManager.js:94-98]().

Sources:
- [src/input/keyboard/KeyboardManager.js:306-320]()
- [src/input/keyboard/KeyboardPlugin.js:275-293]()

## Summary of Key Classes

| Class | Role | Context |
|-------|------|---------|
| `KeyboardManager` | Global DOM event listener and queue manager. | Global (`InputManager`) |
| `KeyboardPlugin` | Scene-level interface for creating Keys and Combos. | Scene (`InputPlugin`) |
| `Key` | State tracker for a single physical key. | Managed by Plugin |
| `KeyCombo` | Sequence detector for multiple key presses. | Managed by Plugin |
| `KeyCodes` | Mapping of friendly names to numeric key codes. | Static Constant |

Sources:
- [src/input/keyboard/KeyboardManager.js:15-26]()
- [src/input/keyboard/KeyboardPlugin.js:22-58]()
- [src/input/keyboard/keys/Key.js:12-24]()
- [src/input/keyboard/keys/KeyCodes.js:7-19]()

---

# Page: Gamepad Input

# Gamepad Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/input/CreateInteractiveObject.js
- src/input/InputManager.js
- src/input/InputPlugin.js
- src/input/gamepad/Axis.js
- src/input/gamepad/Button.js
- src/input/gamepad/Gamepad.js
- src/input/gamepad/configs/SNES_USB_Controller.js
- src/input/gamepad/configs/Sony_PlayStation_DualShock_4.js
- src/input/gamepad/configs/XBox360_Controller.js
- src/input/gamepad/configs/index.js
- src/input/keyboard/KeyboardManager.js
- src/input/keyboard/KeyboardPlugin.js
- src/input/keyboard/combo/KeyCombo.js
- src/input/keyboard/index.js
- src/input/keyboard/keys/Key.js
- src/input/keyboard/keys/KeyCodes.js
- src/input/mouse/MouseManager.js
- src/input/touch/TouchManager.js
- src/input/typedefs/InteractiveObject.js

</details>



The Gamepad Input system in Phaser allows games to interface with hardware controllers using the Standard Gamepad layout defined by the W3C Gamepad API. It provides high-level abstractions for buttons, axes (analog sticks), and triggers, along with built-in configurations for popular controllers like the DualShock 4 and Xbox 360.

## Architecture and Data Flow

Gamepad support is managed by the `GamepadPlugin`, which is a Scene-level plugin. Unlike Mouse or Touch, which are handled directly by the `InputManager` [src/input/InputManager.js:134-153](), the Gamepad system is injected into Scenes via the `InputPluginCache` [src/input/InputPlugin.js:159]().

### Gamepad System Hierarchy

The following diagram illustrates the relationship between the Scene, the Input Manager, and the Gamepad entities.

**Gamepad Entity Relationship**
```mermaid
graph TD
    subgraph "Scene_Space" ["Scene Space"]
        Scene["Phaser.Scene"]
        IP["InputPlugin (this.input)"]
    end

    subgraph "Plugin_Space" ["Plugin Space"]
        GPP["GamepadPlugin (this.input.gamepad)"]
    end

    subgraph "Hardware_Abstraction" ["Hardware Abstraction"]
        GP["Gamepad"]
        BTN["Button"]
        AX["Axis"]
    end

    Scene --> IP
    IP --> GPP
    GPP -- "manages" --> GP
    GP -- "contains_0..N" --> BTN
    GP -- "contains_0..N" --> AX
    GP -- "wraps" --> NavigatorGP["navigator.getGamepads()"]
```
Sources: [src/input/InputPlugin.js:118-172](), [src/input/gamepad/Gamepad.js:15-30](), [src/input/gamepad/Button.js:12-25]()

## The Gamepad Class

The `Gamepad` class represents a single physical controller connected to the browser [src/input/gamepad/Gamepad.js:21](). Each instance contains arrays of `Button` and `Axis` objects that map to the physical hardware.

### Key Properties
- `id`: A string identifying the controller (vendor ID, product ID, and name) [src/input/gamepad/Gamepad.js:71]().
- `index`: The unique index assigned by the browser [src/input/gamepad/Gamepad.js:82]().
- `buttons`: An array of `Phaser.Input.Gamepad.Button` objects [src/input/gamepad/Gamepad.js:98]().
- `axes`: An array of `Phaser.Input.Gamepad.Axis` objects [src/input/gamepad/Gamepad.js:114]().
- `vibration`: Access to the `GamepadHapticActuator` for rumble support, if available [src/input/gamepad/Gamepad.js:125]().

### Directional Sticks
Phaser provides convenience `Vector2` properties for the standard two-stick layout:
- `leftStick`: Represents axes 0 and 1.
- `rightStick`: Represents axes 2 and 3.

Sources: [src/input/gamepad/Gamepad.js:40-125]()

## Buttons and Axes

### Button Class
The `Button` class tracks the state of a single physical button [src/input/gamepad/Button.js:12]().
- **Value**: A float between 0 and 1, supporting pressure-sensitive triggers [src/input/gamepad/Button.js:70]().
- **Threshold**: The value (default 1) at which the button is considered "pressed" [src/input/gamepad/Button.js:82]().
- **Events**: Emits `BUTTON_DOWN` and `BUTTON_UP` via the `GamepadPlugin` [src/input/gamepad/Button.js:121-128](). It also triggers events on the `Gamepad` instance itself [src/input/gamepad/Button.js:122-129]().

### Axis Class
The `Axis` class represents an analog input, such as one direction of a joystick [src/input/gamepad/Axis.js:12]().
- **Value**: Typically ranges from -1 to 1.
- **Threshold**: A "dead zone" setting to ignore small drifts in the hardware.

Sources: [src/input/gamepad/Button.js:26-131](), [src/input/gamepad/Axis.js:12-30]()

## Standard Mapping and Configs

Phaser includes predefined configurations to map the `buttons` and `axes` arrays of specific hardware to the W3C Standard Gamepad layout. This ensures that "Button 0" always refers to the primary action button (e.g., 'X' on DualShock, 'A' on Xbox).

| Controller | Config File |
| :--- | :--- |
| **Sony PlayStation DualShock 4** | `src/input/gamepad/configs/Sony_PlayStation_DualShock_4.js` |
| **Microsoft XBox 360** | `src/input/gamepad/configs/XBox360_Controller.js` |
| **SNES USB Controller** | `src/input/gamepad/configs/SNES_USB_Controller.js` |

### Mapping Logic
The `Gamepad` class internally references standard clusters to provide semantic access:
- **Left Cluster (D-Pad)**: `_LCLeft` (index 14), `_LCRight` (index 15), `_LCTop` (index 12), `_LCBottom` (index 13) [src/input/gamepad/Gamepad.js:139-170]().
- **Right Cluster (Action Buttons)**: `_RCLeft` (index 2), `_RCRight` (index 1), `_RCTop` (index 3), `_RCBottom` (index 0) [src/input/gamepad/Gamepad.js:179-210]().

Sources: [src/input/gamepad/Gamepad.js:127-210](), [src/input/gamepad/configs/index.js]()

## Integration with Input System

The `InputPlugin` acts as the gateway for all Scene-level input [src/input/InputPlugin.js:31](). While `Pointer` input is handled via `InteractiveObject` [src/input/CreateInteractiveObject.js:28](), Gamepad input is typically handled via polling in the `update` loop or by listening to events on the `GamepadPlugin`.

**System Interaction Diagram**
```mermaid
sequenceDiagram
    participant HW as "Hardware Controller"
    participant B as "Browser (Navigator)"
    participant GM as "GamepadPlugin"
    participant GP as "Gamepad Instance"
    participant S as "Scene Update Loop"

    HW->>B: Button Pressed
    B->>GM: GamepadEvent ('gamepadconnected')
    GM->>GP: Instantiate Gamepad
    Note over GM, GP: Map buttons/axes via Configs
    loop Every Frame
        GM->>GP: update()
        GP->>B: Poll navigator.getGamepads()
        GP->>GP: Update Button/Axis values
        alt Threshold Reached
            GP->>GM: Emit "down" event
        end
        S->>GP: Read this.pad1.leftStick.x
    end
```
Sources: [src/input/InputPlugin.js:118-128](), [src/input/gamepad/Gamepad.js:30-114](), [src/input/gamepad/Button.js:109-131]()

---

# Page: Animation

# Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/animations/Animation.js
- src/animations/AnimationFrame.js
- src/animations/AnimationManager.js
- src/animations/AnimationState.js
- src/animations/events/ANIMATION_COMPLETE_KEY_EVENT.js
- src/animations/typedefs/Animation.js
- src/animations/typedefs/AnimationFrame.js
- src/animations/typedefs/GenerateFrameNames.js
- src/animations/typedefs/GenerateFrameNumbers.js
- src/animations/typedefs/JSONAnimation.js
- src/animations/typedefs/JSONAnimationFrame.js
- src/animations/typedefs/JSONAnimations.js
- src/animations/typedefs/PlayAnimationConfig.js
- src/animations/typedefs/index.js
- src/textures/parsers/PVRParser.js
- src/tweens/TweenManager.js
- src/tweens/builders/NumberTweenBuilder.js
- src/tweens/builders/StaggerBuilder.js
- src/tweens/builders/TweenBuilder.js
- src/tweens/builders/TweenChainBuilder.js
- src/tweens/index.js
- src/tweens/tween/BaseTween.js
- src/tweens/tween/BaseTweenData.js
- src/tweens/tween/ReservedProps.js
- src/tweens/tween/Tween.js
- src/tweens/tween/TweenChain.js
- src/tweens/tween/TweenData.js
- src/tweens/tween/TweenFrameData.js
- src/tweens/tween/const.js
- src/tweens/typedefs/StaggerConfig.js
- src/tweens/typedefs/TweenCallbackTypes.js
- src/tweens/typedefs/TweenDataConfig.js
- src/tweens/typedefs/TweenDataGenConfig.js
- src/tweens/typedefs/TweenFrameDataConfig.js
- src/tweens/typedefs/TweenOnPauseCallback.js
- src/tweens/typedefs/TweenOnResumeCallback.js
- src/tweens/typedefs/index.js

</details>



This page covers Phaser's Animation system, which allows you to create smooth transitions for game object properties and frame-based animations. The primary implementation is through the Tween system and the Frame Animation system.

## Core Animation Concepts

The Animation system in Phaser is built around two main types of animation: **Tweens** and **Frame Animations**.

**Tweens** are a way to alter one or more properties of a target object over a defined period of time, using various easing functions [src/tweens/TweenManager.js:23-24](). They are managed by the `TweenManager` [src/tweens/TweenManager.js:21-25]() and can be chained together using `TweenChain`s [src/tweens/tween/TweenChain.js:17-23](). Individual property animations within a `Tween` are handled by `TweenData` instances [src/tweens/tween/TweenData.js:13-18](), and frame-based property changes (swapping textures) are handled by `TweenFrameData` [src/tweens/tween/TweenFrameData.js:13-21]().

**Frame Animations** involve displaying a sequence of `AnimationFrame`s over time to create the illusion of motion. These are defined globally by the `AnimationManager` [src/animations/AnimationManager.js:21-27]() and then played back on individual Game Objects using an `AnimationState` component [src/animations/AnimationState.js:18-24]().

### Animation System Architecture

The following diagram bridges the natural language concept of "Animation" to the specific classes used in the codebase.

```mermaid
graph TD
    subgraph "Animation System Core Components"
        AM["AnimationManager (src/animations/AnimationManager.js)"] --> |"defines global"| A["Animation (src/animations/Animation.js)"]
        AM --> |"manages"| AS["AnimationState (src/animations/AnimationState.js)"]
        A --> |"composed of"| AF["AnimationFrame (src/animations/AnimationFrame.js)"]

        TM["TweenManager (src/tweens/TweenManager.js)"] --> |"manages"| T["Tween (src/tweens/tween/Tween.js)"]
        TM --> |"manages"| TC["TweenChain (src/tweens/tween/TweenChain.js)"]
        T --> |"contains"| TD["TweenData (src/tweens/tween/TweenData.js)"]
        T --> |"contains"| TFD["TweenFrameData (src/tweens/tween/TweenFrameData.js)"]
        TC --> |"sequences"| T1["Tween"]
        TC --> |"sequences"| T2["Tween"]
    end

    subgraph "Game Objects Space"
        GO["GameObject"] --> |"has component"| AS
        GO --> |"is target of"| TD
        GO_SPRITE["Sprite"] --> |"is target of"| TFD
    end
```

Sources:
- [src/tweens/TweenManager.js:21-65]()
- [src/tweens/tween/Tween.js:19-53]()
- [src/tweens/tween/TweenChain.js:17-37]()
- [src/tweens/tween/TweenData.js:13-50]()
- [src/animations/AnimationManager.js:21-43]()
- [src/animations/Animation.js:16-39]()
- [src/animations/AnimationState.js:18-41]()

## Tween System Overview

The Tween system is a powerful and flexible way to animate properties of game objects. It is managed by the `TweenManager`, which is a Scene Plugin [src/tweens/TweenManager.js:21-21](). Tweens are designed to be "fire-and-forget", automatically destroying themselves upon completion unless the `persist` flag is set [src/tweens/TweenManager.js:44-48]().

For detailed information on the Tween system, see [Tween System](#9.1).

### Tween Manager and Builders

The `TweenManager` provides methods like `add` and `chain` to create animations. It uses internal builders like `TweenBuilder` [src/tweens/builders/TweenBuilder.js:41-50](), `NumberTweenBuilder` [src/tweens/builders/NumberTweenBuilder.js:29-38](), and `StaggerBuilder` [src/tweens/builders/StaggerBuilder.js:52-53]() to parse configuration objects.

```mermaid
graph TD
    subgraph "Scene Context"
        S["Scene"] --> |"this.tweens"| TM["TweenManager (src/tweens/TweenManager.js)"]
    end

    TM --> |"calls"| TB["TweenBuilder (src/tweens/builders/TweenBuilder.js)"]
    TM --> |"calls"| NTB["NumberTweenBuilder (src/tweens/builders/NumberTweenBuilder.js)"]
    TM --> |"calls"| SB["StaggerBuilder (src/tweens/builders/StaggerBuilder.js)"]

    TB --> |"creates"| TW["Tween (src/tweens/tween/Tween.js)"]
    NTB --> |"creates"| TW_N["Tween (isNumberTween: true)"]
    SB --> |"returns"| ST["Stagger Function"]

    TW --> |"uses"| TD["TweenData (src/tweens/tween/TweenData.js)"]
```

Sources:
- [src/tweens/TweenManager.js:10-17]()
- [src/tweens/builders/TweenBuilder.js:23-49]()
- [src/tweens/builders/NumberTweenBuilder.js:20-37]()
- [src/tweens/builders/StaggerBuilder.js:12-51]()

### Tween States and Lifecycle

A `Tween` goes through various states defined in `TWEEN_CONST` [src/tweens/tween/const.js:23-217](). The `BaseTween` class manages common properties like `loop`, `loopDelay`, and `timeScale` [src/tweens/tween/BaseTween.js:109-137]().

| State | Description |
|---|---|
| `PENDING` | Initial state before being added to the manager [src/tweens/tween/const.js:114-119](). |
| `ACTIVE` | Currently being processed (playing or paused) [src/tweens/tween/const.js:126-131](). |
| `PLAYING_FORWARD` | Actively interpolating towards the end value [src/tweens/tween/const.js:62-67](). |
| `PLAYING_BACKWARD`| Interpolating back to start (during a yoyo) [src/tweens/tween/const.js:71-77](). |
| `FINISHED` | Playback finished but held in memory via `persist` [src/tweens/tween/const.js:187-192](). |

Sources:
- [src/tweens/tween/const.js:23-217]()
- [src/tweens/tween/BaseTween.js:178-180]()

## Frame Animation Overview

Frame animations involve playing a sequence of images from a texture atlas or sprite sheet. This system is managed by the global `AnimationManager` [src/animations/AnimationManager.js:21-27]().

For detailed information on frame animations, see [Frame Animation](#9.2).

### Animation Manager

The `AnimationManager` is a global system responsible for defining and storing animations. It persists across all Scenes [src/animations/AnimationManager.js:21-23](). It handles global configurations like `globalTimeScale` [src/animations/AnimationManager.js:78-83]() and maintains a map of all registered `Animation` instances [src/animations/AnimationManager.js:91-95]().

### AnimationState Component

The `AnimationState` component is the bridge between the global animation definitions and a specific Game Object (like a Sprite). It maintains the playback state, including the `currentAnim`, `currentFrame`, and `accumulator` for timing [src/animations/AnimationState.js:118-135](). It also supports mixing, which specifies a unique delay when transitioning between two specific animations [src/animations/AnimationManager.js:145-151]().

Sources:
- [src/animations/AnimationManager.js:21-33]()
- [src/animations/AnimationState.js:16-41]()
- [src/animations/Animation.js:19-29]()

## Summary

Phaser's Animation system provides two distinct yet complementary approaches:
1.  **Tween System**: Flexible property-based and numeric animations using easing and interpolation [src/tweens/tween/Tween.js:19-21]().
2.  **Frame Animation**: Traditional sprite sheet animations managed via global keys and local state components [src/animations/AnimationManager.js:29-31]().

---

# Page: Tween System

# Tween System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/textures/parsers/PVRParser.js
- src/tweens/TweenManager.js
- src/tweens/builders/GetBoolean.js
- src/tweens/builders/GetEaseFunction.js
- src/tweens/builders/GetInterpolationFunction.js
- src/tweens/builders/GetNewValue.js
- src/tweens/builders/GetProps.js
- src/tweens/builders/GetTargets.js
- src/tweens/builders/GetValueOp.js
- src/tweens/builders/NumberTweenBuilder.js
- src/tweens/builders/StaggerBuilder.js
- src/tweens/builders/TweenBuilder.js
- src/tweens/builders/TweenChainBuilder.js
- src/tweens/builders/index.js
- src/tweens/index.js
- src/tweens/tween/BaseTween.js
- src/tweens/tween/BaseTweenData.js
- src/tweens/tween/Defaults.js
- src/tweens/tween/ReservedProps.js
- src/tweens/tween/Tween.js
- src/tweens/tween/TweenChain.js
- src/tweens/tween/TweenData.js
- src/tweens/tween/TweenFrameData.js
- src/tweens/tween/const.js
- src/tweens/typedefs/GetActiveCallback.js
- src/tweens/typedefs/GetEndCallback.js
- src/tweens/typedefs/GetStartCallback.js
- src/tweens/typedefs/NumberTweenBuilderConfig.js
- src/tweens/typedefs/StaggerConfig.js
- src/tweens/typedefs/TweenBuilderConfig.js
- src/tweens/typedefs/TweenCallbackTypes.js
- src/tweens/typedefs/TweenDataConfig.js
- src/tweens/typedefs/TweenDataGenConfig.js
- src/tweens/typedefs/TweenFrameDataConfig.js
- src/tweens/typedefs/TweenOnActiveCallback.js
- src/tweens/typedefs/TweenOnCompleteCallback.js
- src/tweens/typedefs/TweenOnLoopCallback.js
- src/tweens/typedefs/TweenOnPauseCallback.js
- src/tweens/typedefs/TweenOnRepeatCallback.js
- src/tweens/typedefs/TweenOnResumeCallback.js
- src/tweens/typedefs/TweenOnStartCallback.js
- src/tweens/typedefs/TweenOnStopCallback.js
- src/tweens/typedefs/TweenOnUpdateCallback.js
- src/tweens/typedefs/TweenOnYoyoCallback.js
- src/tweens/typedefs/TweenPropConfig.js
- src/tweens/typedefs/index.js

</details>



The Tween System in Phaser is a powerful animation framework that allows you to manipulate object properties over time. It provides a flexible way to create smooth transitions for position, opacity, scale, and other numeric properties. This document covers the architecture, features, and usage of the Tween System in Phaser.

For information about sprite animations (frame-based animations), see Animation System.

## Core Architecture

The Tween System is built around several key classes that work together to create and manage animations. The following diagram shows the main components and their relationships:

```mermaid
classDiagram
    direction TB
    "Phaser.Events.EventEmitter" <|-- BaseTween
    BaseTween <|-- Tween
    BaseTween <|-- TweenChain
    BaseTweenData <|-- TweenData
    BaseTweenData <|-- TweenFrameData
    TweenManager "1" --> "*" Tween : manages
    TweenManager "1" --> "*" TweenChain : manages
    Tween "1" --> "*" TweenData : contains
    Tween "1" --> "*" TweenFrameData : contains
    TweenChain "1" --> "*" Tween : sequences

    class TweenManager {
        +scene : Phaser.Scene
        +tweens : Tween[]
        +timeScale : number
        +add(config)
        +create(config)
        +existing(tween)
        +addCounter(config)
        +chain(config)
        +update(time, delta)
    }
    class BaseTween {
        +parent : TweenManager|TweenChain
        +data : TweenData[]|Tween[]
        +state : number
        +callbacks : object
        +timeScale : number
        +play()
        +pause()
        +resume()
        +stop()
        +complete()
    }
    class Tween {
        +targets : object[]
        +totalTargets : number
        +isSeeking : boolean
        +isInfinite : boolean
        +elapsed : number
        +totalElapsed : number
        +duration : number
        +progress : number
        +totalDuration : number
        +totalProgress : number
        +isNumberTween : boolean
        +add(targetIndex, key, getEnd, getStart, getActive, ease, delay, duration, yoyo, hold, repeat, repeatDelay, flipX, flipY, interpolation, interpolationData)
        +addFrame(targetIndex, texture, frame, delay, duration, hold, repeat, repeatDelay, flipX, flipY)
        +update(delta)
        +seek(amount)
    }
    class TweenChain {
        +currentTween : Tween
        +currentIndex : number
        +nextTween()
        +setCurrentTween(index)
    }
    class BaseTweenData {
        +tween : Tween
        +targetIndex : number
        +delay : function
        +duration : number
        +yoyo : boolean
        +hold : number
        +repeat : number
        +repeatDelay : number
        +flipX : boolean
        +flipY : boolean
        +state : number
    }
    class TweenData {
        +key : string
        +getActiveValue : function
        +getEndValue : function
        +getStartValue : function
        +ease : function
        +start : number
        +previous : number
        +current : number
        +end : number
        +interpolation : function
        +interpolationData : number[]
        +update(delta)
    }
    class TweenFrameData {
        +key : string
        +startTexture : string
        +endTexture : string
        +startFrame : string|number
        +endFrame : string|number
        +yoyo : boolean
        +update(delta)
    }
```

Sources: [src/tweens/tween/BaseTween.js:20-28](), [src/tweens/tween/Tween.js:34-40](), [src/tweens/TweenManager.js:65-70](), [src/tweens/tween/TweenData.js:50-56](), [src/tweens/tween/TweenFrameData.js:44-50](), [src/tweens/tween/TweenChain.js:37-43]()

## Component Roles

- **TweenManager**: A Scene plugin that controls and updates all Tweens. It handles lag smoothing and time scaling at a global level. [src/tweens/TweenManager.js:20-64]()
- **BaseTween**: An abstract class extending `EventEmitter`. It contains shared properties for both standard Tweens and TweenChains, including looping and callback management. [src/tweens/tween/BaseTween.js:13-27]()
- **Tween**: Manipulates properties of one or more target objects using `TweenData` instances. [src/tweens/tween/Tween.js:17-33]()
- **TweenChain**: A specialized Tween that plays an array of Tweens in sequence. [src/tweens/tween/TweenChain.js:16-36]()
- **TweenData**: Responsible for interpolating a single property on a single target. It manages its own state (e.g., `PLAYING_FORWARD`, `HOLD_DELAY`). [src/tweens/tween/TweenData.js:13-49]()
- **TweenFrameData**: A variant of TweenData that changes a target's texture and frame instead of numeric properties. [src/tweens/tween/TweenFrameData.js:13-43]()

Sources: [src/tweens/TweenManager.js:20-64](), [src/tweens/tween/BaseTween.js:13-27](), [src/tweens/tween/Tween.js:17-33](), [src/tweens/tween/TweenChain.js:16-36](), [src/tweens/tween/TweenData.js:13-49](), [src/tweens/tween/TweenFrameData.js:13-43]()

## Tween Lifecycle and States

Tweens and TweenData objects use constants from `TWEEN_CONST` to manage their internal logic.

| State | Constant | Description |
|-------|----------|-------------|
| **TweenData** | `PLAYING_FORWARD` | Actively interpolating from start to end. [src/tweens/tween/const.js:60-67]() |
| **TweenData** | `HOLD_DELAY` | Paused at the end value before yoyo or repeat. [src/tweens/tween/const.js:80-87]() |
| **Tween** | `PENDING` | Created but not yet added to the Manager. [src/tweens/tween/const.js:111-119]() |
| **Tween** | `ACTIVE` | Currently being processed by the Manager. [src/tweens/tween/const.js:121-131]() |
| **Tween** | `PENDING_REMOVE` | Finished playback, waiting for cleanup. [src/tweens/tween/const.js:163-171]() |

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> ACTIVE : Manager.add()
    ACTIVE --> START_DELAY : if delay > 0
    START_DELAY --> PLAYING : delay expires
    ACTIVE --> PLAYING : if delay == 0
    
    state PLAYING {
        direction LR
        FORWARD --> HOLD : if yoyo
        HOLD --> BACKWARD : yoyo starts
        FORWARD --> REPEAT_DELAY : if repeat
        BACKWARD --> REPEAT_DELAY : if repeat
    }
    
    PLAYING --> LOOP_DELAY : if loop > 0
    LOOP_DELAY --> PLAYING : loop starts
    PLAYING --> COMPLETE : all cycles done
    COMPLETE --> PENDING_REMOVE
    PENDING_REMOVE --> [*] : Destroyed
```

Sources: [src/tweens/tween/const.js:23-217](), [src/tweens/tween/TweenData.js:209-363]()

## Tween Builders and Configuration

Phaser uses specific builder functions to parse configuration objects and instantiate Tweens.

- **TweenBuilder**: The standard parser for `this.tweens.add()`. It handles target resolution, property extraction via `GetProps`, and expands shortcuts like `scale` into `scaleX` and `scaleY`. [src/tweens/builders/TweenBuilder.js:23-49](), [src/tweens/builders/TweenBuilder.js:183-187]()
- **NumberTweenBuilder**: Used for "counter" tweens via `this.tweens.addCounter()`. It tweens a numeric value on a dummy object. [src/tweens/builders/NumberTweenBuilder.js:19-37]()
- **TweenChainBuilder**: Constructs sequential chains via `this.tweens.chain()`. [src/tweens/builders/TweenChainBuilder.js:14-41]()
- **GetValueOp**: A critical utility that determines if a property value is absolute, relative (`+=`), random (`[min, max]`), or a function. [src/tweens/builders/GetValueOp.js:12-25]()

### Value Operations
When defining a property like `x: '+=100'`, `GetValueOp` parses this into `getEnd` and `getStart` callbacks for the `TweenData`. [src/tweens/builders/GetValueOp.js:56-120]()

Sources: [src/tweens/builders/TweenBuilder.js:23-49](), [src/tweens/builders/NumberTweenBuilder.js:19-37](), [src/tweens/builders/GetValueOp.js:12-25]()

## Advanced Features

### Stagger
The `StaggerBuilder` creates functions that return different values based on a target's index. This is used to create "wave" or "cascade" effects. [src/tweens/builders/StaggerBuilder.js:12-51]()
- **Grid Stagger**: Calculates distances from a point in a grid (e.g., `from: 'center'`). [src/tweens/builders/StaggerBuilder.js:79-130]()
- **Ease Stagger**: Applies an easing function to the stagger distribution. [src/tweens/builders/StaggerBuilder.js:132-172]()

### Persist Flag
By default, Tweens are "fire-and-forget" and destroy themselves upon completion. Setting `persist: true` prevents this, allowing the Tween to be kept in memory and restarted manually. [src/tweens/TweenManager.js:44-49]()

### Seeking and Progress
- **seek(amount)**: Jumps the Tween to a specific point in time (in milliseconds). [src/tweens/tween/Tween.js:513-551]()
- **progress**: A value between 0 and 1 representing the completion of the current cycle. [src/tweens/tween/Tween.js:127-132]()
- **totalProgress**: A value between 0 and 1 representing the completion of the entire Tween including all loops. [src/tweens/tween/Tween.js:148-156]()

Sources: [src/tweens/builders/StaggerBuilder.js:12-51](), [src/tweens/TweenManager.js:44-49](), [src/tweens/tween/Tween.js:513-551]()

## Tween Update Loop

The `TweenManager` is driven by the Scene's update list. Every frame, it calculates the delta time and updates all active Tweens.

```mermaid
sequenceDiagram
    participant Manager as TweenManager
    participant T as Tween
    participant TD as TweenData
    participant Obj as Target Object

    Manager->>Manager: update(time, delta)
    Manager->>T: update(delta * timeScale)
    T->>T: Check state (DELAY, LOOP, etc)
    T->>TD: update(delta)
    TD->>TD: Calculate progress (elapsed / duration)
    TD->>TD: Apply Ease Function
    TD->>Obj: Set property (key) to calculated value
    TD-->>T: Return finished status
    T-->>Manager: Return finished status
    Manager->>Manager: Remove completed non-persistent Tweens
```

Sources: [src/tweens/TweenManager.js:699-773](), [src/tweens/tween/Tween.js:653-739](), [src/tweens/tween/TweenData.js:209-363]()

---

# Page: Frame Animation

# Frame Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/animations/Animation.js
- src/animations/AnimationFrame.js
- src/animations/AnimationManager.js
- src/animations/AnimationState.js
- src/animations/events/ANIMATION_COMPLETE_KEY_EVENT.js
- src/animations/typedefs/Animation.js
- src/animations/typedefs/AnimationFrame.js
- src/animations/typedefs/GenerateFrameNames.js
- src/animations/typedefs/GenerateFrameNumbers.js
- src/animations/typedefs/JSONAnimation.js
- src/animations/typedefs/JSONAnimationFrame.js
- src/animations/typedefs/JSONAnimations.js
- src/animations/typedefs/PlayAnimationConfig.js
- src/animations/typedefs/index.js

</details>



This page covers the detailed technical aspects of frame-based sprite animation in Phaser, focusing on key classes and systems involved: `AnimationManager`, `Animation`, `AnimationFrame`, and `AnimationState`. It describes the implementation and data flow for managing, playing back, and sequencing animations defined as frames, including playback state tracking, frame timing, and JSON export/import of animation data.

---

## 9.2.1 Overview and Purpose

Frame animation in Phaser involves playing sequences of texture frames (sprites) to create animated motion. These animations are composed of an ordered set of `AnimationFrame` instances, which define discrete frames from textures. The system manages precise timing, looping, chaining, and playback control of these frame sequences.

The animation system separates global animation definitions from per-instance playback state:

- **AnimationManager**: Singleton managing all global animation definitions for the game [src/animations/AnimationManager.js:21-31]().
- **Animation**: Defines a single frame-based animation sequence, its frames, and playback properties [src/animations/Animation.js:16-24]().
- **AnimationFrame**: Represents a single frame inside an animation sequence, with timing and frame references [src/animations/AnimationFrame.js:10-16]().
- **AnimationState**: Attached to a specific Game Object (like a Sprite), manages playback state, advancing frames, delays, repeats, and chaining of animations [src/animations/AnimationState.js:15-24]().

Animation data can also be exported to or imported from JSON, facilitating asset pipelines and dynamic animation creation.

**Sources:**
[src/animations/AnimationManager.js:21-31](), [src/animations/Animation.js:16-24](), [src/animations/AnimationFrame.js:10-16](), [src/animations/AnimationState.js:15-24]()

---

## 9.2.2 AnimationManager: Global Animation Registry and Controller

The `AnimationManager` is a global system responsible for defining and storing all animations in a Phaser game [src/animations/AnimationManager.js:21-23](). It is owned by the `Phaser.Game` instance and is accessible in scenes via `this.anims` [src/animations/AnimationManager.js:33-56]().

Key responsibilities:
- **Global Storage**: Maintains a `Phaser.Structs.Map` of all defined `Animation` objects [src/animations/AnimationManager.js:95]().
- **Mixing**: Manages "mixes," which are unique delays specified between pairs of animations to smooth transitions [src/animations/AnimationManager.js:145-161]().
- **Bootstrapping**: Hooks into the `BOOT` event of the game to reference the `TextureManager` [src/animations/AnimationManager.js:127-142]().
- **Event Emission**: Inherits from `EventEmitter` to broadcast lifecycle events like `ADD_ANIMATION` or `REMOVE_ANIMATION` [src/animations/AnimationManager.js:45-51]().

### Animation System Structure

```mermaid
graph TD
  subgraph "Code Entity Space"
    Game["Phaser.Game"] -- "owns" --> AM["Phaser.Animations.AnimationManager"]
    AM -- "contains" --> Map["Phaser.Structs.Map"]
    Map -- "holds" --> Anim["Phaser.Animations.Animation"]
    AM -- "references" --> TM["Phaser.Textures.TextureManager"]
    AM -- "emits" --> Events["Phaser.Animations.Events"]
  end

  subgraph "Natural Language Space"
    Registry["Global Animation Registry"]
    Mixes["Transition Delays (Mixes)"]
    Lifecycle["Animation Lifecycle Events"]
  end

  Registry <--> AM
  Mixes <--> AM
  Lifecycle <--> Events
```

**Sources:**
[src/animations/AnimationManager.js:21-142](), [src/animations/AnimationManager.js:45-51](), [src/animations/AnimationManager.js:95]()

---

## 9.2.3 Animation: Frame Sequence and Playback Configuration

The `Animation` class represents a sequence of frames and the rules for playing them back [src/animations/Animation.js:17-21](). While it holds the "recipe," it does not hold the playback state for specific sprites.

Attributes defined in `Animation` include:
- `key`: Unique identifying string [src/animations/Animation.js:61]().
- `frames`: An array of `AnimationFrame` objects [src/animations/Animation.js:80]().
- `frameRate`: Playback speed in frames per second (default 24) [src/animations/Animation.js:95]().
- `duration`: Total duration in ms; if set, it derives the `frameRate` [src/animations/Animation.js:106]().
- `msPerFrame`: The calculated time each frame is displayed, excluding frame-specific modifiers [src/animations/Animation.js:115]().
- `skipMissedFrames`: Boolean to skip frames if the game lags [src/animations/Animation.js:125]().
- `delay` & `repeatDelay`: Timing offsets for the start and loops [src/animations/Animation.js:135-155]().
- `yoyo`: If true, plays forward then backward [src/animations/Animation.js:165]().
- `showOnStart` / `hideOnComplete`: Visibility toggles for the target Game Object [src/animations/Animation.js:188-198]().

### Animation Class Structure

```mermaid
classDiagram
class Animation {
  +AnimationManager manager
  +string key
  +AnimationFrame[] frames
  +number frameRate
  +number duration
  +number msPerFrame
  +boolean skipMissedFrames
  +number delay
  +number repeat
  +number repeatDelay
  +boolean yoyo
  +boolean showBeforeDelay
  +boolean showOnStart
  +boolean hideOnComplete
  +boolean randomFrame
  +getFrames()
}
```

**Sources:**
[src/animations/Animation.js:61-208](), [src/animations/typedefs/Animation.js:2-20]()

---

## 9.2.4 AnimationFrame: Single Frame Data and Linkage

An `AnimationFrame` represents a single entry in an animation sequence [src/animations/AnimationFrame.js:11-12](). It links the animation logic to the actual `Phaser.Textures.Frame`.

Properties:
- `textureKey` & `textureFrame`: Identifiers for the source texture and specific frame [src/animations/AnimationFrame.js:47-56]().
- `index`: The position within the animation sequence [src/animations/AnimationFrame.js:65]().
- `frame`: A direct reference to the `Phaser.Textures.Frame` object used for rendering [src/animations/AnimationFrame.js:74]().
- `duration`: An optional per-frame duration modifier (in ms) that adds to the animation's base `msPerFrame` [src/animations/AnimationFrame.js:128]().
- `isKeyFrame`: A flag to mark significant frames for event triggers [src/animations/AnimationFrame.js:150]().
- `prevFrame` / `nextFrame`: References used for sequence navigation [src/animations/AnimationFrame.js:107-118]().

**Sources:**
[src/animations/AnimationFrame.js:47-150](), [src/animations/typedefs/AnimationFrame.js:5-9]()

---

## 9.2.5 AnimationState: Per-GameObject Playback Controller

`AnimationState` (accessible via `sprite.anims`) is the component responsible for the actual playback on a Game Object [src/animations/AnimationState.js:18-24](). It tracks the progress and handles the logic of switching frames.

Key properties:
- `currentAnim`: The `Animation` currently being played [src/animations/AnimationState.js:123]().
- `currentFrame`: The `AnimationFrame` currently displayed [src/animations/AnimationState.js:135]().
- `accumulator`: A millisecond counter used to determine when to advance to the next frame [src/animations/AnimationState.js:208]().
- `nextAnim` & `nextAnimsQueue`: Mechanisms for chaining animations together [src/animations/AnimationState.js:148-159]().
- `timeScale`: Local multiplier for playback speed [src/animations/AnimationState.js:177]().

### AnimationState Entity Map

```mermaid
graph LR
  subgraph "Code Entity Space"
    Sprite["Phaser.GameObjects.Sprite"] -- "has" --> AS["Phaser.Animations.AnimationState"]
    AS -- "references" --> GlobalAM["Phaser.Animations.AnimationManager"]
    AS -- "tracks" --> Anim["Phaser.Animations.Animation"]
    AS -- "updates" --> Accumulator["accumulator (ms)"]
    AS -- "manages" --> Queue["nextAnimsQueue"]
  end

  subgraph "Natural Language Space"
    Playback["Playback State"]
    Chaining["Animation Chaining"]
    Timing["Delta Time Accumulation"]
  end

  Playback <--> AS
  Chaining <--> Queue
  Timing <--> Accumulator
```

**Sources:**
[src/animations/AnimationState.js:18-208](), [src/animations/AnimationState.js:148-159]()

---

## 9.2.6 Playback Logic: Timing and Chaining

### Accumulator and Frame Advancement
Playback is driven by the `update(time, delta)` loop. The `delta` is added to the `accumulator` [src/animations/AnimationState.js:208](). When the `accumulator` exceeds the `msPerFrame` of the current animation (plus any per-frame duration), the state advances to the next `AnimationFrame`. If `skipMissedFrames` is enabled, the state may jump multiple frames in a single update to maintain synchronization with real-time [src/animations/Animation.js:125]().

### Chained Animations
Animations can be sequenced using the `chain()` method, which populates the `nextAnimsQueue` [src/animations/AnimationState.js:159](). When the `currentAnim` completes its repeats and yoyo phases, the `AnimationState` checks the queue and automatically begins playback of the next entry.

**Sources:**
[src/animations/Animation.js:115-125](), [src/animations/AnimationState.js:159-208]()

---

## 9.2.7 Serialization: JSON Export and Import

The animation system supports serialization into a JSON format for easy loading from external files.

- **Export**: `AnimationManager.toJSON()` produces a `JSONAnimations` object containing a list of all animations and the global time scale [src/animations/typedefs/JSONAnimations.js:1-7]().
- **AnimationFrame JSON**: Each frame exports its `key`, `frame` ID, `duration`, and `keyframe` status [src/animations/AnimationFrame.js:161-169]().
- **Animation JSON**: Includes all playback configuration (rate, repeat, yoyo, etc.) and the array of frame data [src/animations/typedefs/JSONAnimation.js:2-19]().

### Data Roles Summary

| Class | Primary Role | Key Data |
| :--- | :--- | :--- |
| `AnimationManager` | Global Registry | Map of all `Animation` instances [src/animations/AnimationManager.js:95]() |
| `Animation` | Sequence Template | `frames[]`, `frameRate`, `repeat`, `yoyo` [src/animations/Animation.js:80-165]() |
| `AnimationFrame` | Frame Metadata | `textureKey`, `textureFrame`, `duration` [src/animations/AnimationFrame.js:47-128]() |
| `AnimationState` | Playback Instance | `accumulator`, `currentFrame`, `isPlaying` [src/animations/AnimationState.js:101-208]() |

**Sources:**
[src/animations/AnimationManager.js:95](), [src/animations/Animation.js:80-165](), [src/animations/AnimationFrame.js:47-128](), [src/animations/AnimationState.js:101-208]()

---

# Page: Sound

# Sound

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/components/Mask.js
- src/sound/BaseSound.js
- src/sound/BaseSoundManager.js
- src/sound/events/PAN_EVENT.js
- src/sound/html5/HTML5AudioSound.js
- src/sound/html5/HTML5AudioSoundManager.js
- src/sound/noaudio/NoAudioSound.js
- src/sound/noaudio/NoAudioSoundManager.js
- src/sound/typedefs/SpatialSoundConfig.js
- src/sound/webaudio/WebAudioSound.js
- src/sound/webaudio/WebAudioSoundManager.js

</details>



The Sound system in Phaser provides comprehensive audio support for games, allowing developers to add, play, and control sound effects and music. The system offers several different implementations to accommodate browser support variations, with the primary options being Web Audio API and HTML5 Audio.

For information about specific sound property configurations, see [HTML5 Audio](#10.1). For details on spatial audio, see [Web Audio](#10.2).

## Core Architecture

The Sound system in Phaser is organized into a manager-based architecture, where a single Sound Manager instance manages multiple Sound objects. The system provides three different implementations to handle varying browser support and platform capabilities.

```mermaid
classDiagram
    class BaseSoundManager {
        +game: Game
        +sounds: BaseSound[]
        +mute: boolean
        +volume: number
        +pauseOnBlur: boolean
        +locked: boolean
        +add(key, config)
        +addAudioSprite(key, config)
        +play(key, config)
        +remove(sound)
    }
    
    class WebAudioSoundManager {
        +context: AudioContext
        +destination: AudioNode
        +masterMuteNode: GainNode
        +masterVolumeNode: GainNode
        +listenerPosition: Vector2
        +createAudioContext(game)
        +setAudioContext(context)
    }
    
    class HTML5AudioSoundManager {
        +override: boolean
        +audioPlayDelay: number
        +loopEndOffset: number
        +onBlurPausedSounds: HTML5AudioSound[]
        +unlock()
    }
    
    class NoAudioSoundManager {
    }
    
    BaseSoundManager <|-- WebAudioSoundManager
    BaseSoundManager <|-- HTML5AudioSoundManager
    BaseSoundManager <|-- NoAudioSoundManager
    
    class BaseSound {
        +manager: BaseSoundManager
        +key: string
        +isPlaying: boolean
        +isPaused: boolean
        +duration: number
        +totalDuration: number
        +markers: object
        +addMarker(marker)
        +play(markerName, config)
        +pause()
        +resume()
        +stop()
    }
    
    class WebAudioSound {
        +audioBuffer: AudioBuffer
        +source: AudioBufferSourceNode
        +muteNode: GainNode
        +volumeNode: GainNode
        +pannerNode: StereoPannerNode
        +spatialNode: PannerNode
        +spatialSource: Vector2Like
    }
    
    class HTML5AudioSound {
        +tags: HTMLAudioElement[]
        +audio: HTMLAudioElement
        +startTime: number
        +previousTime: number
    }
    
    class NoAudioSound {
    }
    
    BaseSound <|-- WebAudioSound
    BaseSound <|-- HTML5AudioSound
    BaseSound <|-- NoAudioSound
    
    BaseSoundManager "1" --o "*" BaseSound : manages
```

Sources: [src/sound/BaseSoundManager.js:38-186](), [src/sound/webaudio/WebAudioSoundManager.js:41-106](), [src/sound/html5/HTML5AudioSoundManager.js:37-140](), [src/sound/noaudio/NoAudioSoundManager.js:31-49](), [src/sound/BaseSound.js:31-183](), [src/sound/webaudio/WebAudioSound.js:37-220](), [src/sound/html5/HTML5AudioSound.js:40-104]().

## Sound Manager Overview

The Sound Manager is responsible for loading, playing, and controlling all audio in a Phaser game. The game automatically instantiates the appropriate Sound Manager implementation based on browser support and configuration.

```mermaid
flowchart TB
    subgraph "Sound Manager Initialization"
        Game["Phaser.Game"] --> |reads| AudioConfig["GameConfig.audio"]
        AudioConfig --> |determines| Implementation["Implementation Logic"]
        Implementation --> |"Web Audio API"| WebAudio["WebAudioSoundManager"]
        Implementation --> |"Legacy / Mobile Fallback"| HTML5Audio["HTML5AudioSoundManager"]
        Implementation --> |"audio.disable = true"| NoAudio["NoAudioSoundManager"]
    end

    subgraph "Sound Management Flow"
        Manager["BaseSoundManager"] --> |"add(key)"| Sound["BaseSound Instance"]
        Manager --> |"volume / mute"| GlobalSettings["Global Mix Settings"]
        GlobalSettings --> |"affects"| Sound
        Sound --> |"emit()"| Events["Phaser.Sound.Events"]
        Manager --> |"onGameBlur / onGameFocus"| SystemEvents["Visibility Lifecycle"]
    end
```

Sources: [src/sound/BaseSoundManager.js:180-185](), [src/sound/webaudio/WebAudioSoundManager.js:41-91](), [src/sound/html5/HTML5AudioSoundManager.js:37-139]().

### Sound Manager Features

The Sound Manager provides the following core functionalities:

| Feature | Description |
|---------|-------------|
| Sound Addition | Create and add new sound instances via `add(key, config)` [src/sound/BaseSoundManager.js:188-198](). |
| Audio Sprites | Combine multiple sounds into one file using `addAudioSprite(key, config)` [src/sound/BaseSoundManager.js:203-215](). |
| Volume Control | Control global volume via the `volume` property [src/sound/BaseSoundManager.js:90-97](). |
| Mute Control | Toggle global silence via the `mute` property [src/sound/BaseSoundManager.js:80-87](). |
| Rate/Detune | Global playback speed and pitch adjustments [src/sound/BaseSoundManager.js:111-130](). |
| Focus Handling | Automatically pause audio on browser blur via `pauseOnBlur` [src/sound/BaseSoundManager.js:100-108](). |
| Spatial Listener | Position the listener in the world (Web Audio only) via `listenerPosition` [src/sound/BaseSoundManager.js:167-178](). |

## Implementation Types

Phaser provides three different Sound Manager implementations:

### Web Audio API (`WebAudioSoundManager`)

The default implementation for modern browsers. It routes audio through a complex node graph for real-time manipulation.

- **AudioContext Management**: Handles creation and resumption of the `AudioContext` [src/sound/webaudio/WebAudioSoundManager.js:149-168]().
- **Master Node Chain**: Connects all sounds through `masterMuteNode` -> `masterVolumeNode` -> `destination` [src/sound/webaudio/WebAudioSoundManager.js:60-78]().
- **Spatial Support**: Supports 3D spatialization via `PannerNode` and `StereoPannerNode` [src/sound/webaudio/WebAudioSound.js:101-119]().
- **Visibility Handling**: Includes specific logic for iOS 17/18 to resume audio when the game becomes visible [src/sound/webaudio/WebAudioSoundManager.js:109-133]().

For details, see [Web Audio](#10.2).

### HTML5 Audio (`HTML5AudioSoundManager`)

Used when Web Audio is unavailable or disabled. It relies on standard `<audio>` tags.

- **Tag Pooling**: Manages multiple tags for the same asset to allow limited overlapping playback [src/sound/html5/HTML5AudioSound.js:50-59]().
- **Latency Compensation**: Uses `audioPlayDelay` and `loopEndOffset` to mitigate browser playback lag [src/sound/html5/HTML5AudioSoundManager.js:58-87]().
- **Mobile Unlocking**: Specific logic to unlock audio tags on mobile touch events [src/sound/html5/HTML5AudioSoundManager.js:163-202]().

For details, see [HTML5 Audio](#10.1).

### No Audio (`NoAudioSoundManager`)

A graceful degradation fallback that prevents code from breaking when audio is unsupported or disabled. It provides a `NOOP` version of the Sound API.

Sources: [src/sound/noaudio/NoAudioSoundManager.js:14-49](), [src/sound/noaudio/NoAudioSound.js:31-48]().

## Sound Objects

### Basic Sound Properties and Methods

Each sound instance inherits from `BaseSound` and provides:

| Property/Method | Description |
|-----------------|-------------|
| `isPlaying` | Read-only boolean indicating active playback [src/sound/BaseSound.js:61-69](). |
| `isPaused` | Read-only boolean indicating a paused state [src/sound/BaseSound.js:71-80](). |
| `duration` | Current marker or total sound duration in seconds [src/sound/BaseSound.js:95-104](). |
| `play()` | Starts playback, optionally with a marker or config [src/sound/BaseSound.js:297-341](). |
| `pause()` | Pauses the sound and emits `PAUSE` event [src/sound/BaseSound.js:353-376](). |
| `stop()` | Stops playback and resets position [src/sound/BaseSound.js:389-410](). |
| `addMarker()` | Defines a sub-section of the audio for playback [src/sound/BaseSound.js:186-230](). |

### Sound Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Added: Manager.add(key)
    Added --> Playing: play()
    Playing --> Paused: pause()
    Paused --> Playing: resume()
    Playing --> Stopped: stop()
    Playing --> Finished: End of file/marker
    Finished --> Playing: play()
    Stopped --> Playing: play()
    Finished --> [*]: destroy()
```

Sources: [src/sound/BaseSound.js:297-410](), [src/sound/html5/HTML5AudioSound.js:125-182]().

## Spatial Audio

Web Audio sounds support 3D spatialization. This is configured via `SpatialSoundConfig` which includes properties like `panningModel`, `distanceModel`, and `rolloffFactor`. Sounds can also be set to automatically `follow` a Game Object's position.

```mermaid
flowchart LR
    subgraph "Spatial Audio Graph"
        Source["AudioBufferSourceNode"] --> Mute["Mute GainNode"]
        Mute --> Vol["Volume GainNode"]
        Vol --> Spatial["PannerNode (3D)"]
        Spatial --> Stereo["StereoPannerNode"]
        Stereo --> Master["Master Nodes"]
    end
```

Sources: [src/sound/webaudio/WebAudioSound.js:211-229](), [src/sound/typedefs/SpatialSoundConfig.js:1-24]().

## Mobile Audio Handling

Phaser includes internal mechanisms to handle "Locked" audio states common on mobile browsers (where audio cannot play without a user gesture).

- **Lock Detection**: Managers check `context.state` (Web Audio) or `ontouchstart` presence (HTML5) [src/sound/webaudio/WebAudioSoundManager.js:89](), [src/sound/html5/HTML5AudioSoundManager.js:100]().
- **Unlock Logic**: Listens for `touchend` or `click` to resume the `AudioContext` or play a silent buffer [src/sound/webaudio/WebAudioSoundManager.js:339-380](), [src/sound/html5/HTML5AudioSoundManager.js:163-212]().

Sources: [src/sound/BaseSoundManager.js:133-155](), [src/sound/webaudio/WebAudioSoundManager.js:89-106]().

---

# Page: HTML5 Audio

# HTML5 Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/components/Mask.js
- src/loader/filetypes/HTML5AudioFile.js
- src/sound/BaseSound.js
- src/sound/BaseSoundManager.js
- src/sound/events/PAN_EVENT.js
- src/sound/html5/HTML5AudioSound.js
- src/sound/html5/HTML5AudioSoundManager.js
- src/sound/noaudio/NoAudioSound.js
- src/sound/noaudio/NoAudioSoundManager.js
- src/sound/typedefs/SpatialSoundConfig.js
- src/sound/webaudio/WebAudioSound.js
- src/sound/webaudio/WebAudioSoundManager.js

</details>



HTML5 Audio is one of the sound system implementations in Phaser, using the browser's native HTML `<audio>` elements for audio playback. This approach provides good browser compatibility but has some limitations compared to the Web Audio API. For information about the Web Audio implementation, see [Web Audio](#10.2).

## Overview and Architecture

HTML5 Audio is implemented through two main classes: `HTML5AudioSoundManager` which manages audio resources and `HTML5AudioSound` which handles playback of individual sounds.

### Entity Relationship Diagram
The following diagram shows the relationship between the sound manager, the sound objects, and the underlying browser entities.

```mermaid
classDiagram
    class EventEmitter {
        <<interface>>
    }
    class BaseSoundManager {
        +game Phaser.Game
        +sounds BaseSound[]
        +locked boolean
        +add(key, config)
    }
    class HTML5AudioSoundManager {
        +override boolean
        +audioPlayDelay number
        +loopEndOffset number
        +lockedActionsQueue array
        +add(key, config)
        +unlock()
    }
    class BaseSound {
        +manager BaseSoundManager
        +key string
        +isPlaying boolean
    }
    class HTML5AudioSound {
        +tags HTMLAudioElement[]
        +audio HTMLAudioElement
        +startTime number
        +previousTime number
        +play(markerName, config)
        +pause()
        +resume()
        +pickAndPlayAudioTag()
    }
    
    EventEmitter <|-- BaseSoundManager
    BaseSoundManager <|-- HTML5AudioSoundManager
    EventEmitter <|-- BaseSound
    BaseSound <|-- HTML5AudioSound
    
    HTML5AudioSoundManager "1" --> "*" HTML5AudioSound : "manages"
    HTML5AudioSound "*" --> "*" HTMLAudioElement : "pools"
```

Sources:
- [src/sound/html5/HTML5AudioSoundManager.js:29-140]()
- [src/sound/html5/HTML5AudioSound.js:40-104]()
- [src/sound/BaseSoundManager.js:38-186]()
- [src/sound/BaseSound.js:31-183]()

### System Selection
Within the Phaser game engine architecture, the HTML5 Audio implementation is one of three possible sound systems chosen during the boot process based on device capabilities or configuration.

```mermaid
graph TD
    subgraph "Phaser Sound System Selection"
        Game["Phaser.Game"] --> SoundManager["Sound Manager Factory"]
        SoundManager -- "Web Audio Support" --> WebAudioSoundManager["WebAudioSoundManager"]
        SoundManager -- "Fallback/Config" --> HTML5AudioSoundManager["HTML5AudioSoundManager"]
        SoundManager -- "Disabled/Unsupported" --> NoAudioSoundManager["NoAudioSoundManager"]
    end
```

Sources:
- [src/sound/BaseSoundManager.js:34-37]()
- [src/sound/noaudio/NoAudioSoundManager.js:31-49]()
- [src/sound/html5/HTML5AudioSoundManager.js:29-37]()

## HTML5AudioSoundManager

The `HTML5AudioSoundManager` class manages HTML5 Audio sounds. It extends the `BaseSoundManager` and implements HTML5 Audio-specific functionality like tag pooling and audio unlocking.

### Key Properties and Settings

| Property | Type | Description |
|----------|------|-------------|
| `override` | boolean | If `true`, allows hijacking audio tags from playing sounds when no free tags are available. Default is `true`. [src/sound/html5/HTML5AudioSoundManager.js:56]() |
| `audioPlayDelay` | number | Time difference in seconds between calling play and when the sound actually starts. Default is `0.1`. [src/sound/html5/HTML5AudioSoundManager.js:71]() |
| `loopEndOffset` | number | Value to offset the loop end to compensate for lag when looping. Default is `0.05`. [src/sound/html5/HTML5AudioSoundManager.js:86]() |
| `locked` | boolean | Indicates if audio is locked (requires user interaction to unlock). Initialized based on `ontouchstart` presence. [src/sound/html5/HTML5AudioSoundManager.js:100]() |
| `lockedActionsQueue` | `array` | A queue of all actions performed on sound objects while audio was locked. [src/sound/html5/HTML5AudioSoundManager.js:113]() |

Sources:
- [src/sound/html5/HTML5AudioSoundManager.js:51-113]()

### Audio Locking and Unlocking

Mobile devices require sounds to be triggered from an explicit user action (like a tap) before any sound can be played. 

1.  **Detection**: The manager sets `locked` to `true` if `ontouchstart` is in `window` [src/sound/html5/HTML5AudioSoundManager.js:100]().
2.  **Unlocking**: The `unlock()` method is called to attempt to clear the lock [src/sound/html5/HTML5AudioSoundManager.js:169]().
3.  **Interaction**: It listens for `touchend` on `document.body` [src/sound/html5/HTML5AudioSoundManager.js:202-211]().
4.  **Action Processing**: Once unlocked, it iterates through the `lockedActionsQueue` and executes the stored sound commands (like `play` or `resume`) in order [src/sound/html5/HTML5AudioSoundManager.js:286-300]().

Sources:
- [src/sound/html5/HTML5AudioSoundManager.js:100-113]()
- [src/sound/html5/HTML5AudioSoundManager.js:169-300]()

### Blur/Focus Handling

The `HTML5AudioSoundManager` inherits blur/focus handling from `BaseSoundManager`. 
- **Blur**: When the game loses focus, sounds are paused if `pauseOnBlur` is enabled [src/sound/BaseSoundManager.js:400-419]().
- **Focus**: When the game regains focus, the manager attempts to resume sounds that were automatically paused [src/sound/BaseSoundManager.js:421-439]().

Sources:
- [src/sound/BaseSoundManager.js:100-108]()
- [src/sound/BaseSoundManager.js:400-439]()

## HTML5AudioSound

The `HTML5AudioSound` class represents an individual sound instance. Unlike Web Audio, it relies on native `<audio>` elements.

### Sound Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Initialized: "new HTML5AudioSound()"
    Initialized --> Playing: "play()"
    Playing --> Paused: "pause()"
    Paused --> Playing: "resume()"
    Playing --> Stopped: "stop()"
    Playing --> Playing: "update() -> Loop Logic"
    Playing --> Stopped: "update() -> Ended"
    Stopped --> [*]: "destroy()"
```

Sources:
- [src/sound/html5/HTML5AudioSound.js:125-146]()
- [src/sound/html5/HTML5AudioSound.js:157-183]()
- [src/sound/html5/HTML5AudioSound.js:194-219]()

### Tag Pooling Mechanism

Because an HTML5 `<audio>` tag cannot play the same file simultaneously at different positions, Phaser uses a tag pool.

- **Initialization**: During loading, the `HTML5AudioFile` creates multiple `Audio` elements based on the `instances` config (default 1) [src/loader/filetypes/HTML5AudioFile.js:148-180]().
- **Selection**: When `play()` is called, `pickAndPlayAudioTag()` is invoked [src/sound/html5/HTML5AudioSound.js:245]().
- **Idle Check**: It looks for a tag where `dataset.used === 'false'` [src/sound/html5/HTML5AudioSound.js:255]().
- **Hijacking**: If no idle tag exists and `manager.override` is true, it finds the tag closest to finishing its playback and re-purposes it [src/sound/html5/HTML5AudioSound.js:267-293]().

Sources:
- [src/loader/filetypes/HTML5AudioFile.js:144-180]()
- [src/sound/html5/HTML5AudioSound.js:245-351]()
- [src/sound/html5/HTML5AudioSoundManager.js:56]()

## Playback Logic

### Looping Logic
HTML5 Audio does not support precise native looping for markers or short clips. Phaser manages this in the `update()` method:
- It checks if `audio.currentTime` has reached the end of the marker or sound [src/sound/html5/HTML5AudioSound.js:433]().
- It applies `manager.loopEndOffset` to trigger the loop slightly early, compensating for the lag of resetting the `currentTime` [src/sound/html5/HTML5AudioSound.js:433]().
- If looping, it resets `audio.currentTime` to the marker start [src/sound/html5/HTML5AudioSound.js:435]().

Sources:
- [src/sound/html5/HTML5AudioSound.js:372-505]()
- [src/sound/html5/HTML5AudioSoundManager.js:86]()

### Audio Play Delay
The `audioPlayDelay` property [src/sound/html5/HTML5AudioSoundManager.js:71]() accounts for the latency between the `play()` call and the actual start of audio output. This is used when calculating `startTime` for scheduled playback [src/sound/html5/HTML5AudioSound.js:315]().

Sources:
- [src/sound/html5/HTML5AudioSoundManager.js:71]()
- [src/sound/html5/HTML5AudioSound.js:315-322]()

## Limitations and Comparison

HTML5 Audio is generally a fallback for when the Web Audio API is unavailable.

| Feature | HTML5 Audio | Web Audio |
|---------|-------------|-----------|
| **Spatial Audio** | Not supported (Pan is visual-only) | Full 3D PannerNode support [src/sound/webaudio/WebAudioSound.js:213]() |
| **Precision** | Low (Subject to browser thread lag) | High (Sample-accurate) |
| **Simultaneous Play** | Requires multiple pre-loaded tags [src/sound/html5/HTML5AudioSound.js:22-25]() | Unlimited from one buffer |
| **Effects** | None | Full node chain (Filter, Delay, etc.) |
| **Detune** | Limited support | Full cent-based detuning |

Sources:
- [src/sound/html5/HTML5AudioSound.js:13-29]()
- [src/sound/webaudio/WebAudioSound.js:13-25]()
- [src/sound/events/PAN_EVENT.js:10-27]()

## Usage Examples

### Loading with Instances
To allow a sound to be played up to 3 times simultaneously:
```javascript
this.load.audio('sfx', 'assets/audio/sound.mp3', { instances: 3 });
```
Sources: [src/loader/filetypes/HTML5AudioFile.js:148-150]()

### Playing with Markers
```javascript
var sound = this.sound.add('sfx');
sound.addMarker({ name: 'low', start: 1, duration: 2 });
sound.play('low', { volume: 0.5 });
```
Sources: [src/sound/BaseSound.js:196-230](), [src/sound/html5/HTML5AudioSound.js:125-146]()

## Summary of Key Functions

- `HTML5AudioSoundManager.add(key, config)`: Creates a new `HTML5AudioSound` instance [src/sound/html5/HTML5AudioSoundManager.js:153-160]().
- `HTML5AudioSound.pickAndPlayAudioTag()`: The core logic for tag selection and playback initiation [src/sound/html5/HTML5AudioSound.js:245-351]().
- `HTML5AudioSound.update(time)`: The internal loop handling looping and ending of sounds [src/sound/html5/HTML5AudioSound.js:372-505]().
- `HTML5AudioSoundManager.unlock()`: Handles the user-interaction requirement for mobile audio [src/sound/html5/HTML5AudioSoundManager.js:169-284]().

Sources:
- [src/sound/html5/HTML5AudioSoundManager.js:153-160]()
- [src/sound/html5/HTML5AudioSound.js:245-505]()

---

# Page: Web Audio

# Web Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/device/Audio.js
- src/device/Browser.js
- src/device/CanvasFeatures.js
- src/device/Features.js
- src/device/Fullscreen.js
- src/device/Input.js
- src/device/OS.js
- src/device/Video.js
- src/device/index.js
- src/gameobjects/components/Mask.js
- src/sound/BaseSound.js
- src/sound/BaseSoundManager.js
- src/sound/SoundManagerCreator.js
- src/sound/events/PAN_EVENT.js
- src/sound/html5/HTML5AudioSound.js
- src/sound/html5/HTML5AudioSoundManager.js
- src/sound/noaudio/NoAudioSound.js
- src/sound/noaudio/NoAudioSoundManager.js
- src/sound/typedefs/SpatialSoundConfig.js
- src/sound/webaudio/WebAudioSound.js
- src/sound/webaudio/WebAudioSoundManager.js

</details>



This document details Phaser's Web Audio API implementation, which provides advanced audio capabilities for games. For information about the simpler HTML5 Audio implementation, see [HTML5 Audio](#10.1).

Web Audio API is a high-level JavaScript API for processing and synthesizing audio in web applications. Phaser's implementation leverages the power of Web Audio to provide spatial audio, precise playback control, and better performance than HTML5 Audio.

## Architecture Overview

The Web Audio implementation in Phaser uses a node-based system where audio signals flow through a chain of processing nodes before reaching the destination (speakers).

**Diagram: Web Audio Node Chain**
```mermaid
flowchart TD
    subgraph "WebAudioSoundManager [src/sound/webaudio/WebAudioSoundManager.js]"
        AudioContext["AudioContext"]
        MasterMuteNode["masterMuteNode (GainNode)"]
        MasterVolumeNode["masterVolumeNode (GainNode)"]
        Destination["Destination (AudioNode)"]
    end

    subgraph "WebAudioSound [src/sound/webaudio/WebAudioSound.js]"
        Source["source (AudioBufferSourceNode)"]
        MuteNode["muteNode (GainNode)"]
        VolumeNode["volumeNode (GainNode)"]
        SpatialNode["spatialNode (PannerNode)"]
        PannerNode["pannerNode (StereoPannerNode)"]
    end

    AudioContext --> MasterMuteNode
    MasterMuteNode --> MasterVolumeNode
    MasterVolumeNode --> Destination

    Source --> MuteNode
    MuteNode --> VolumeNode
    VolumeNode --> SpatialNode
    SpatialNode --> PannerNode
    PannerNode --> MasterMuteNode
```

Sources: [src/sound/webaudio/WebAudioSoundManager.js:41-88](), [src/sound/webaudio/WebAudioSound.js:83-120](), [src/sound/webaudio/WebAudioSound.js:209-228]()

## Key Components

### WebAudioSoundManager

The `WebAudioSoundManager` is the central management class for all Web Audio sounds in a Phaser game. It extends `BaseSoundManager` and provides Web Audio-specific functionality.

Key responsibilities:
- Creates and manages the `AudioContext` [src/sound/webaudio/WebAudioSoundManager.js:56-56]().
- Handles global volume and mute controls through master gain nodes [src/sound/webaudio/WebAudioSoundManager.js:65-78]().
- Manages the audio playback lifecycle and global playback rates [src/sound/BaseSoundManager.js:111-130]().
- Implements spatial audio listener positioning via `listenerPosition` [src/sound/BaseSoundManager.js:167-178]().
- Handles the unlocking of audio on user interactions to satisfy browser autoplay policies [src/sound/webaudio/WebAudioSoundManager.js:339-379]().

**Diagram: Sound Manager Class Relationship**
```mermaid
classDiagram
    class BaseSoundManager {
        +game: Game
        +sounds: BaseSound[]
        +mute: boolean
        +volume: number
        +listenerPosition: Vector2
        +addAudioSprite(key, config)
    }
    class WebAudioSoundManager {
        +context: AudioContext
        +masterMuteNode: GainNode
        +masterVolumeNode: GainNode
        +destination: AudioNode
        +add(key, config)
        +decodeAudio(audioKey, audioData)
        +setAudioContext(context)
        +unlock()
    }
    BaseSoundManager <|-- WebAudioSoundManager
    WebAudioSoundManager --> WebAudioSound : "creates via add()"
```

Sources: [src/sound/webaudio/WebAudioSoundManager.js:41-57](), [src/sound/BaseSoundManager.js:38-186](), [src/sound/webaudio/WebAudioSoundManager.js:177-212]()

### WebAudioSound

The `WebAudioSound` class represents an individual sound using Web Audio API. It handles the creation of source nodes and various audio processing nodes.

Key features:
- Uses `AudioBuffer` data from the cache for playback [src/sound/webaudio/WebAudioSound.js:54-54]().
- Manages an `AudioBufferSourceNode` (and a `loopSource` for gapless loops) [src/sound/webaudio/WebAudioSound.js:62-80]().
- Controls audio properties such as `volume`, `mute`, `rate`, and `detune` [src/sound/webaudio/WebAudioSound.js:83-100]().
- Provides spatial audio positioning using `PannerNode` and `StereoPannerNode` [src/sound/webaudio/WebAudioSound.js:101-119]().

Sources: [src/sound/webaudio/WebAudioSound.js:37-120](), [src/sound/webaudio/WebAudioSound.js:209-228]()

## Web Audio Features

### Sound Playback Control

Web Audio offers precise control over sound playback with features such as:

| Feature | Description | Method / Property |
|---------|-------------|--------|
| Play | Start playback from the beginning or a marker | `play(markerName, config)` [src/sound/webaudio/WebAudioSound.js:255-255]() |
| Pause | Pause the current playback | `pause()` [src/sound/webaudio/WebAudioSound.js:322-322]() |
| Resume | Resume a paused sound | `resume()` [src/sound/webaudio/WebAudioSound.js:361-361]() |
| Stop | Stop playback completely | `stop()` [src/sound/webaudio/WebAudioSound.js:401-401]() |
| Seek | Jump to a specific position in seconds | `seek` [src/sound/webaudio/WebAudioSound.js:885-885]() |
| Loop | Toggle sound looping | `loop` [src/sound/webaudio/WebAudioSound.js:931-931]() |
| Rate | Change playback speed | `rate` [src/sound/webaudio/WebAudioSound.js:755-755]() |
| Detune | Adjust pitch in cents (-1200 to 1200) | `detune` [src/sound/webaudio/WebAudioSound.js:794-794]() |
| Pan | Position sound in stereo field (-1 to 1) | `pan` [src/sound/webaudio/WebAudioSound.js:842-842]() |

### Audio Sprites

Audio sprites allow you to define multiple sound segments within a single audio file. The `BaseSoundManager` handles this by parsing a JSON spritemap from the cache [src/sound/BaseSoundManager.js:215-221](). Each marker in the spritemap is added to the sound instance [src/sound/BaseSoundManager.js:223-230]().

Sources: [src/sound/BaseSoundManager.js:215-230]()

### Spatial Audio System

Spatial audio allows positioning sounds in 3D space. Phaser uses a `PannerNode` to handle 3D positioning and distance attenuation.

- **Listener**: The `BaseSoundManager` tracks a `listenerPosition` (Vector2) [src/sound/BaseSoundManager.js:174-178]().
- **Source**: `WebAudioSound` can have a `spatialNode` and a `spatialSource` which can be a static position or a Game Object to follow [src/sound/webaudio/WebAudioSound.js:113-129]().
- **Stereo Panning**: A `StereoPannerNode` is used for simple left/right balance [src/sound/webaudio/WebAudioSound.js:101-111]().

Sources: [src/sound/webaudio/WebAudioSound.js:101-129](), [src/sound/BaseSoundManager.js:167-178]()

### Detune and Rate Calculation

The final playback rate of a sound is a combination of local and global settings. The `WebAudioSound` class calculates `totalRate` by combining its own `rate` and `detune` with the manager's global `_rate` and `_detune` [src/sound/webaudio/WebAudioSound.js:956-970]().

The formula converts detune (cents) to a frequency multiplier: `multiplier = Math.pow(2, detune / 1200)`.

Sources: [src/sound/webaudio/WebAudioSound.js:956-970]()

### AudioContext Management

The `WebAudioSoundManager` handles the `AudioContext` lifecycle:
- **Creation**: It creates a new `AudioContext` or reuses one provided in `GameConfig` [src/sound/webaudio/WebAudioSoundManager.js:149-168]().
- **Context Switching**: `setAudioContext` allows replacing the context, which requires re-creating the master gain nodes [src/sound/webaudio/WebAudioSoundManager.js:177-212]().
- **Visibility**: On `VISIBLE` events (e.g., tab focus), it performs a suspend/resume cycle to fix audio issues on specific platforms like iOS [src/sound/webaudio/WebAudioSoundManager.js:118-133]().

## Handling Browser Lock

Mobile and modern desktop browsers require an explicit user gesture (tap/click) before the `AudioContext` can start.
- `WebAudioSoundManager` initializes with `locked = true` if the context state is `suspended` [src/sound/webaudio/WebAudioSoundManager.js:89-89]().
- The `unlock` method attaches listeners to `touchend`, `mouseup`, and `keydown` to resume the context [src/sound/webaudio/WebAudioSoundManager.js:339-379]().

Sources: [src/sound/webaudio/WebAudioSoundManager.js:89-103](), [src/sound/webaudio/WebAudioSoundManager.js:339-379]()

## Web Audio vs Alternatives

Phaser provides multiple sound implementations depending on device support detected in `src/device/Audio.js` [src/device/Audio.js:15-29]().

| Implementation | Class | Use Case |
|---------|-----------|-------------|
| **Web Audio** | `WebAudioSound` | Default; high performance, spatial audio, precise timing [src/sound/webaudio/WebAudioSound.js:14-25](). |
| **HTML5 Audio** | `HTML5AudioSound` | Fallback; uses `<audio>` tags, limited features, no spatial audio [src/sound/html5/HTML5AudioSound.js:14-25](). |
| **No Audio** | `NoAudioSound` | Graceful degradation if audio is disabled or unsupported [src/sound/noaudio/NoAudioSound.js:30-37](). |

Sources: [src/sound/webaudio/WebAudioSound.js:14-25](), [src/sound/html5/HTML5AudioSound.js:14-25](), [src/sound/noaudio/NoAudioSound.js:30-37](), [src/device/Audio.js:53-55]()

---

# Page: Math, Geometry & Utilities

# Math, Geometry & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/geom/line/Line.js
- src/geom/line/NormalX.js
- src/geom/polygon/ContainsPoint.js
- src/geom/polygon/GetPoints.js
- src/geom/polygon/Polygon.js
- src/geom/rectangle/Rectangle.js
- src/geom/triangle/Centroid.js
- src/geom/triangle/CircumCenter.js
- src/geom/triangle/CircumCircle.js
- src/geom/triangle/ContainsArray.js
- src/geom/triangle/ContainsPoint.js
- src/geom/triangle/GetPoint.js
- src/geom/triangle/GetPoints.js
- src/geom/triangle/InCenter.js
- src/geom/triangle/Random.js
- src/geom/triangle/RotateAroundPoint.js
- src/geom/triangle/Triangle.js
- src/math/Bernstein.js
- src/math/Matrix3.js
- src/math/Matrix4.js
- src/math/Quaternion.js
- src/math/Rotate.js
- src/math/RotateAround.js
- src/math/RotateAroundDistance.js
- src/math/TransformXY.js
- src/math/Vector2.js
- src/math/Vector3.js
- src/math/Vector4.js
- src/math/random-data-generator/RandomDataGenerator.js
- src/utils/array/Shuffle.js

</details>



Phaser provides a comprehensive suite of mathematical, geometric, and general utility functions and classes to support game development. This includes robust vector and matrix operations for transformations, various geometry primitives for collision detection and spatial reasoning, and a collection of general-purpose utilities for array manipulation, random data generation, and more. These systems are fundamental building blocks used throughout the Phaser engine, from rendering and physics to input handling and animation.

This page offers a high-level overview of these core components. For detailed information on specific classes and functions, please refer to their respective child pages.

## Math Library

The Phaser Math Library (`Phaser.Math`) provides a wide array of mathematical tools essential for game development. This includes classes for representing vectors and matrices in 2D, 3D, and 4D space, as well as a powerful seeded random data generator. It also offers various interpolation methods, easing functions, and utilities for angle manipulation and distance calculations. These components are crucial for handling transformations, physics calculations, animation curves, and generating procedural content.

For details on specific math functions, vector and matrix classes, random data generation, easing, and interpolation, see [Math Library](#11.1).

### Vector and Matrix Operations

Phaser provides dedicated classes for handling vector and matrix mathematics. These are optimized for performance and integrate seamlessly with the rendering and physics systems.

#### Vectors

- `Phaser.Math.Vector2`: Represents a 2D vector with `x` and `y` components [src/math/Vector2.js:32-70](). It is used for positions, directions, and velocities. Many APIs accept a `Vector2Like` object [src/math/Vector2.js:13-22]().
- `Phaser.Math.Vector3`: Represents a 3D vector with `x`, `y`, and `z` components [src/math/Vector3.js:38-86](). Essential for 3D transformations, camera unprojection, and normals [src/math/Vector3.js:13-27]().
- `Phaser.Math.Vector4`: Represents a 4D vector with `x`, `y`, `z`, and `w` components [src/math/Vector4.js:33-93](). Used for homogeneous coordinates, RGBA colors, and quaternions [src/math/Vector4.js:13-22]().

#### Matrices

- `Phaser.Math.Matrix3`: A 3x3 column-major matrix stored as a `Float32Array` of 9 values [src/math/Matrix3.js:28-42](). Typically used for 2D affine transformations and normal matrices [src/math/Matrix3.js:13-19]().
- `Phaser.Math.Matrix4`: A 4x4 column-major matrix stored as a `Float32Array` of 16 values [src/math/Matrix4.js:33-58](). This is the primary matrix class for WebGL rendering, supporting projection, view, and model matrices [src/math/Matrix4.js:16-24]().

#### Quaternions

- `Phaser.Math.Quaternion`: Represents a rotation in 3D space using four components (`x`, `y`, `z`, `w`) [src/math/Quaternion.js:45-102](). Quaternions avoid gimbal lock and provide smooth interpolation between orientations [src/math/Quaternion.js:28-34]().

### Random Data Generation

The `Phaser.Math.RandomDataGenerator` class provides a seeded random number generator [src/math/random-data-generator/RandomDataGenerator.js:29-105](). This allows for reproducible random sequences, which is invaluable for debugging and creating consistent procedural content. Access is typically via `Phaser.Math.RND` [src/math/random-data-generator/RandomDataGenerator.js:13-17]().

### Math Library Entity Map

The following diagram maps natural language mathematical concepts to their specific code entities in Phaser.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        ["2D Point"]
        ["3D Rotation"]
        ["Seeded Randomness"]
        ["Transform Matrix"]
    end

    subgraph "Code Entity Space"
        ["Phaser.Math.Vector2"]
        ["Phaser.Math.Quaternion"]
        ["Phaser.Math.RandomDataGenerator"]
        ["Phaser.Math.Matrix4"]
    end

    ["2D Point"] --- ["Phaser.Math.Vector2"]
    ["3D Rotation"] --- ["Phaser.Math.Quaternion"]
    ["Seeded Randomness"] --- ["Phaser.Math.RandomDataGenerator"]
    ["Transform Matrix"] --- ["Phaser.Math.Matrix4"]
```

Sources:
- [src/math/Vector2.js:32-70]()
- [src/math/Vector3.js:38-86]()
- [src/math/Vector4.js:33-93]()
- [src/math/Matrix3.js:28-42]()
- [src/math/Matrix4.js:33-58]()
- [src/math/Quaternion.js:45-102]()
- [src/math/random-data-generator/RandomDataGenerator.js:29-105]()

## Geometry

Phaser's Geometry library (`Phaser.Geom`) provides a set of fundamental geometric primitives and utilities for working with shapes in 2D space. These primitives are used for defining areas, collision detection, hit testing, and drawing.

For detailed information on geometry primitives, intersection tests, and the Curves/Path system, see [Geometry](#11.2).

### Geometric Primitives

- `Phaser.Geom.Line`: Represents a finite line segment defined by two endpoints (`x1`, `y1`) and (`x2`, `y2`) [src/geom/line/Line.js:36-93]().
- `Phaser.Geom.Polygon`: Represents a closed shape defined by a series of connected straight lines [src/geom/polygon/Polygon.js:34-74](). Supports multiple input formats like strings or arrays [src/geom/polygon/Polygon.js:93-111]().
- `Phaser.Geom.Rectangle`: Represents an axis-aligned rectangle defined by `x`, `y`, `width`, and `height` [src/geom/rectangle/Rectangle.js:36-97](). Used extensively for bounds and viewports [src/geom/rectangle/Rectangle.js:16-25]().
- `Phaser.Geom.Triangle`: Represents a triangle defined by three vertices [src/geom/triangle/Triangle.js:37-120](). Useful for hit testing and defining spawn regions [src/geom/triangle/Triangle.js:16-24]().

### Geometry Class Relationships

This diagram illustrates how geometry primitives interact with mathematical vectors and internal utility functions.

```mermaid
graph TD
    subgraph "Geometry Primitives"
        ["Line"]
        ["Triangle"]
        ["Polygon"]
        ["Rectangle"]
    end

    subgraph "Internal Logic & Math"
        ["Vector2"]
        ["Contains"]
        ["GetPoints"]
        ["ShoelaceFormula"]
    end

    ["Line"] -- "uses" --> ["Vector2"]
    ["Triangle"] -- "calls" --> ["Contains"]
    ["Polygon"] -- "uses" --> ["ShoelaceFormula"]
    ["Rectangle"] -- "calls" --> ["GetPoints"]
```

Sources:
- [src/geom/line/Line.js:36-93]()
- [src/geom/polygon/Polygon.js:34-74]()
- [src/geom/triangle/Triangle.js:37-120]()
- [src/geom/rectangle/Rectangle.js:36-97]()

## Display Utilities

The Display Utilities (`Phaser.Display`) provide a collection of tools for managing colors, aligning display objects, and applying masks.

For details on color management, alignment, masking, and canvas utilities, see [Display Utilities](#11.3).

- `Phaser.Display.Color`: A class for representing and manipulating colors, supporting RGB and HSV.
- `Phaser.Display.GeometryMask`: A mask that uses a geometric shape to define visible areas.
- `Phaser.Display.CanvasPool`: Manages a pool of reusable HTML Canvas elements.

## Utility Functions

The `Phaser.Utils` and `Phaser.Structs` namespaces contain general-purpose utility functions and data structures.

For detailed information on array utilities, string utilities, object utilities, and specialized data structures, see [Utility Functions](#11.4).

### Specialized Data Structures

Phaser includes several optimized data structures designed for game loop environments:

| Class | Purpose | Source |
|-------|---------|--------|
| `List` | A generic, ordered collection of items. | [src/structs/List.js]() |
| `Map` | A custom map implementation storing key-value pairs. | [src/structs/Map.js]() |
| `ProcessQueue` | Safely manages item lifecycle during update loops. | [src/structs/ProcessQueue.js]() |
| `Size` | A structure for representing and scaling dimensions. | [src/structs/Size.js]() |

Sources:
- [src/structs/List.js:38-103]()
- [src/structs/Map.js:44-72]()
- [src/structs/ProcessQueue.js:40-107]()

---

# Page: Math Library

# Math Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/curves/index.js
- src/math/Bernstein.js
- src/math/GetCentroid.js
- src/math/Hash.js
- src/math/HashCell.js
- src/math/HashSimplex.js
- src/math/LinearXY.js
- src/math/Matrix3.js
- src/math/Matrix4.js
- src/math/Median.js
- src/math/Quaternion.js
- src/math/RandomXYZW.js
- src/math/Rotate.js
- src/math/RotateAround.js
- src/math/RotateAroundDistance.js
- src/math/SmoothStep.js
- src/math/SmootherStep.js
- src/math/TransformXY.js
- src/math/Vector2.js
- src/math/Vector3.js
- src/math/Vector4.js
- src/math/angle/CounterClockwise.js
- src/math/angle/GetClockwiseDistance.js
- src/math/angle/GetCounterClockwiseDistance.js
- src/math/angle/GetShortestDistance.js
- src/math/angle/Random.js
- src/math/angle/RandomDegrees.js
- src/math/angle/RotateTo.js
- src/math/angle/ShortestBetween.js
- src/math/angle/index.js
- src/math/const.js
- src/math/distance/DistancePower.js
- src/math/fuzzy/Ceil.js
- src/math/fuzzy/Equal.js
- src/math/fuzzy/Floor.js
- src/math/fuzzy/GreaterThan.js
- src/math/fuzzy/LessThan.js
- src/math/index.js
- src/math/interpolation/CatmullRomInterpolation.js
- src/math/interpolation/CubicBezierInterpolation.js
- src/math/interpolation/LinearInterpolation.js
- src/math/interpolation/QuadraticBezierInterpolation.js
- src/math/interpolation/SmoothStepInterpolation.js
- src/math/interpolation/SmootherStepInterpolation.js
- src/math/interpolation/index.js
- src/math/pow2/GetPowerOfTwo.js
- src/math/pow2/IsSizePowerOfTwo.js
- src/math/pow2/IsValuePowerOfTwo.js
- src/math/random-data-generator/RandomDataGenerator.js
- src/math/typedefs/HashCellConfig.js
- src/math/typedefs/HashSimplexConfig.js
- src/utils/array/Shuffle.js

</details>



Phaser's Math Library provides a comprehensive set of utilities for mathematical operations, essential for game development. This includes vector and matrix classes for 2D and 3D transformations, a robust random data generator, various easing and interpolation functions, angle and distance calculations, and noise generation algorithms. These tools are fundamental for handling positions, rotations, scaling, physics, animations, and procedural content generation within a Phaser game.

## Core Math Classes

Phaser provides several core classes for handling common mathematical entities like vectors, matrices, and quaternions. These classes are designed for efficiency and ease of use in game development contexts, often adapted from high-performance libraries like `gl-matrix` [src/math/Vector2.js:7-8]().

### Vector2

The `Phaser.Math.Vector2` class represents a vector in 2D space, defined by `x` and `y` components [src/math/Vector2.js:14-30](). It is widely used for positions, directions, and velocities. Many Phaser APIs accept a `Vector2Like` object (any object with `x` and `y` number properties) [src/math/Vector2.js:20-22]().

**Key Features:**
*   **Initialization:** Can be initialized with `x` and `y` coordinates or a `Vector2Like` object [src/math/Vector2.js:36-69]().
*   **Manipulation:** Methods for setting (`set`, `setTo`), copying (`copy`, `setFromObject`), cloning (`clone`), and component-wise operations like `ceil`, `floor`, and `invert` (swapping x and y) [src/math/Vector2.js:73-202]().
*   **Comparison:** `equals` for strict equality and `fuzzyEquals` for approximate equality using an epsilon value [src/math/Vector2.js:229-253]().
*   **Arithmetic Operations:** `add`, `subtract`, `multiply`, `divide`, `scale` for component-wise arithmetic [src/math/Vector2.js:259-320]().
*   **Geometric Operations:**
    *   `dot`: Calculates the dot product [src/math/Vector2.js:326-335]().
    *   `cross`: Calculates the cross product (scalar result for 2D vectors) [src/math/Vector2.js:341-350]().
    *   `normalize`: Normalizes the vector to a length of 1 [src/math/Vector2.js:356-365]().
    *   `limit`: Limits the vector's length to a maximum value [src/math/Vector2.js:371-384]().
    *   `distance`: Calculates the Euclidean distance to another vector [src/math/Vector2.js:390-399]().
    *   `distanceSq`: Calculates the squared Euclidean distance [src/math/Vector2.js:405-414]().
    *   `length`, `lengthSq`: Get the vector's magnitude or squared magnitude [src/math/Vector2.js:420-442]().
    *   `angle`: Returns the angle of the vector in radians [src/math/Vector2.js:448-457]().
    *   `rotate`: Rotates the vector by a given angle [src/math/Vector2.js:463-475]().
    *   `lerp`: Linear interpolation between two vectors [src/math/Vector2.js:481-490]().
    *   `transformMat3`: Transforms the vector by a 3x3 matrix [src/math/Vector2.js:496-512]().

```mermaid
classDiagram
    class Vector2 {
        +number x
        +number y
        +Vector2(x, y)
        +clone(): Vector2
        +copy(src): Vector2
        +set(x, y): Vector2
        +ceil(): Vector2
        +floor(): Vector2
        +invert(): Vector2
        +setToPolar(angle, length): Vector2
        +equals(v): boolean
        +fuzzyEquals(v, epsilon): boolean
        +add(v): Vector2
        +subtract(v): Vector2
        +multiply(v): Vector2
        +scale(scale): Vector2
        +distance(v): number
        +length(): number
        +normalize(): Vector2
        +dot(v): number
        +cross(v): number
        +angle(): number
        +rotate(angle): Vector2
        +lerp(v, t): Vector2
        +transformMat3(mat): Vector2
    }
```
Title: `Phaser.Math.Vector2` Class Diagram
Sources: [src/math/Vector2.js:14-527]()

### Vector3

The `Phaser.Math.Vector3` class represents a vector in 3D space, with `x`, `y`, and `z` components [src/math/Vector3.js:29-37](). It is used for 3D positions, directions, and normals, especially in WebGL rendering.

**Key Features:**
*   **Initialization:** Can be initialized with `x`, `y`, `z` coordinates or an object with these properties [src/math/Vector3.js:40-85]().
*   **Directional Helpers:** `up` sets the vector to (0, 1, 0) [src/math/Vector3.js:98-105]().
*   **Arithmetic Operations:** Includes `addVectors` and `subVectors` to store results of operations between two other vectors [src/math/Vector3.js:160-196]().
*   **Geometric Operations:** `crossVectors` calculates the cross product of two vectors [src/math/Vector3.js:200-223]().
*   **Transformations:** `transformMat4` and `transformQuat` allow for matrix and quaternion-based rotation/translation [src/math/Vector3.js:391-429]().

Sources: [src/math/Vector3.js:29-429]()

### Vector4

The `Phaser.Math.Vector4` class represents a four-component vector (`x`, `y`, `z`, `w`) [src/math/Vector4.js:24-32](). It is typically used for homogeneous coordinates in 3D space or RGBA color values [src/math/Vector4.js:16-22]().

**Key Features:**
*   **Manipulation:** `set`, `copy`, `clone` [src/math/Vector4.js:98-176]().
*   **Arithmetic:** Component-wise `add`, `subtract`, and `scale` [src/math/Vector4.js:179-236]().
*   **Transformations:** `transformMat4` applies a 4x4 matrix, while `transformQuat` applies a rotation [src/math/Vector4.js:310-348]().

Sources: [src/math/Vector4.js:16-348]()

### Matrix3 and Matrix4

Phaser uses column-major matrices stored in `Float32Array` for WebGL compatibility.

*   **Matrix3:** A 3x3 matrix (9 values) used for 2D affine transforms and normal matrices for lighting [src/math/Matrix3.js:13-17]().
    *   `fromMat4`: Extracts the upper-left 3x3 rotation/scale from a `Matrix4` [src/math/Matrix3.js:116-139]().
    *   `invert`: Calculates the matrix inverse, returning `null` if the determinant is zero [src/math/Matrix3.js:227-266]().
*   **Matrix4:** A 4x4 matrix (16 values) for 3D transformations including projection and view matrices [src/math/Matrix4.js:16-32]().
    *   `transform`: Generates a matrix from position (`Vector3`), scale (`Vector3`), and rotation (`Quaternion`) [src/math/Matrix4.js:186-227]().
    *   `perspective` / `orthographic`: Generates projection matrices [src/math/Matrix4.js:614-720]().
    *   `lookAt`: Generates a view matrix for cameras [src/math/Matrix4.js:726-754]().

Sources: [src/math/Matrix3.js:13-266](), [src/math/Matrix4.js:16-754]()

### Quaternion

The `Phaser.Math.Quaternion` class represents a rotation in 3D space [src/math/Quaternion.js:28-36](). It uses an `onChangeCallback` to notify listeners when components change [src/math/Quaternion.js:95-101]().

**Key Features:**
*   **Conversion:** `setFromEuler` [src/math/Quaternion.js:515-530]() and `setFromRotationMatrix` [src/math/Quaternion.js:536-570]().
*   **Interpolation:** `slerp` provides spherical linear interpolation for smooth rotation transitions [src/math/Quaternion.js:402-428]().

Sources: [src/math/Quaternion.js:28-570]()

## Random Data Generation

### RandomDataGenerator

Phaser provides a seeded random number generator via `Phaser.Math.RandomDataGenerator` [src/math/random-data-generator/RandomDataGenerator.js:22-29](). A global instance is available at `Phaser.Math.RND` [src/math/const.js:58-62]().

**Methods:**
*   **Initialization:** `sow(seeds)` resets the generator with a new seed array [src/math/random-data-generator/RandomDataGenerator.js:193-219]().
*   **Ranges:** `integerInRange(min, max)` [src/math/random-data-generator/RandomDataGenerator.js:262-274]() and `realInRange(min, max)` [src/math/random-data-generator/RandomDataGenerator.js:276-288]().
*   **Distributions:** `normal()` returns a number with a Gaussian distribution [src/math/random-data-generator/RandomDataGenerator.js:295-320]().
*   **Utilities:** `pick(array)` returns a random element [src/math/random-data-generator/RandomDataGenerator.js:345-354](), while `shuffle(array)` shuffles an array in place [src/math/random-data-generator/RandomDataGenerator.js:371-380]().

Sources: [src/math/random-data-generator/RandomDataGenerator.js:22-380](), [src/math/const.js:58-62]()

## Interpolation and Easing

Phaser includes various interpolation methods for calculating values between points:

*   **Linear:** `Phaser.Math.Linear` for simple linear transitions [src/math/index.js:50]().
*   **SmoothStep:** `Phaser.Math.Interpolation.SmoothStep` uses a cubic Hermite function for an S-shaped transition [src/math/interpolation/SmoothStepInterpolation.js:28-31]().
*   **Bezier:** `QuadraticBezier` [src/math/interpolation/QuadraticBezierInterpolation.js:52-55]() and `CubicBezier` for smooth curves.
*   **CatmullRom:** `Phaser.Math.CatmullRom` for spline-based interpolation [src/math/index.js:32]().
*   **Bernstein:** Polynomial interpolation used for Bezier curves [src/math/Bernstein.js:30]().

Easing functions are organized into sub-namespaces like `Phaser.Math.Easing.Bounce`, `Phaser.Math.Easing.Elastic`, etc [src/math/index.js:19]().

Sources: [src/math/interpolation/SmoothStepInterpolation.js:28-31](), [src/math/interpolation/QuadraticBezierInterpolation.js:52-55](), [src/math/index.js:19-50]()

## Noise Generation

Phaser 4.0.0 introduced advanced hashing and noise functions for procedural generation:

*   **HashCell:** Generates cellular (Worley/Voronoi) noise by distorting a grid based on hashes [src/math/HashCell.js:10-16](). It supports 1-4 dimensions and returns the distance to the nearest cell center [src/math/HashCell.js:43-46]().
*   **HashSimplex:** Generates Simplex noise for smooth, continuous procedural variety [src/math/HashSimplex.js:40-47]().
*   **Hash:** A non-cryptographic hash function that transforms input vectors into unpredictable but deterministic values [src/math/Hash.js]().

Sources: [src/math/HashCell.js:10-46](), [src/math/HashSimplex.js:40-47]()

## Angle and Distance Utilities

*   **Angle:** Functions like `RotateAround` [src/math/RotateAround.js:24-36]() rotate a point around a pivot. `Angle.ShortestBetween` finds the smallest difference between two angles [src/math/index.js:17]().
*   **Distance:** `Distance.Between` calculates Euclidean distance. Specialized variants like `DistancePower` are also available [src/math/distance/DistancePower.js:26]().

Sources: [src/math/RotateAround.js:24-36](), [src/math/index.js:17-18]()

## Math Constants

The library exports several core constants for convenience [src/math/const.js:7-84]():

| Constant | Value | Description |
| :--- | :--- | :--- |
| `TAU` | `Math.PI * 2` | Full circle in radians [src/math/const.js:16]() |
| `PI_OVER_2` | `Math.PI / 2` | 90 degrees in radians [src/math/const.js:25]() |
| `EPSILON` | `1.0e-6` | Floating-point tolerance [src/math/const.js:34]() |
| `DEG_TO_RAD` | `PI / 180` | Degree to Radian conversion [src/math/const.js:43]() |
| `RAD_TO_DEG` | `180 / PI` | Radian to Degree conversion [src/math/const.js:52]() |
| `MIN_SAFE_INTEGER` | `-2^53 + 1` | Minimum safe integer [src/math/const.js:72]() |
| `MAX_SAFE_INTEGER` | `2^53 - 1` | Maximum safe integer [src/math/const.js:82]() |

Sources: [src/math/const.js:7-84]()

## System Architecture

The following diagram shows how the `Phaser.Math` namespace aggregates its various components.

```mermaid
graph TD
    subgraph "Phaser.Math Namespace"
        Index["src/math/index.js"]
        Const["src/math/const.js"]
        V2["Vector2.js"]
        V3["Vector3.js"]
        V4["Vector4.js"]
        M3["Matrix3.js"]
        M4["Matrix4.js"]
        Quat["Quaternion.js"]
        RND_Class["RandomDataGenerator.js"]
    end

    Index --> Const
    Index --> V2
    Index --> V3
    Index --> V4
    Index --> M3
    Index --> M4
    Index --> Quat
    Index --> RND_Class

    subgraph "Specialized Modules"
        Angle["angle/"]
        Dist["distance/"]
        Ease["easing/"]
        Interp["interpolation/"]
        Noise["HashCell.js / HashSimplex.js"]
    end

    Index --> Angle
    Index --> Dist
    Index --> Ease
    Index --> Interp
    Index --> Noise
```
Title: Math Library Component Map
Sources: [src/math/index.js:14-82]()

The following diagram illustrates the relationship between the random number generation entities.

```mermaid
graph LR
    subgraph "Random System"
        RND_Instance["Phaser.Math.RND"]
        RND_Generator["RandomDataGenerator"]
        Seeds["seeds: string[]"]
    end

    RND_Instance -- "is instance of" --> RND_Generator
    RND_Generator -- "initialized by" --> Seeds
    RND_Generator -- "provides" --> IntInRange["integerInRange()"]
    RND_Generator -- "provides" --> Normal["normal()"]
    RND_Generator -- "provides" --> Pick["pick()"]
```
Title: Random Data Generator Entity Relationship
Sources: [src/math/random-data-generator/RandomDataGenerator.js:22-354](), [src/math/const.js:58-62]()

---

# Page: Geometry

# Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/curves/CubicBezierCurve.js
- src/curves/Curve.js
- src/curves/EllipseCurve.js
- src/curves/LineCurve.js
- src/curves/QuadraticBezierCurve.js
- src/curves/SplineCurve.js
- src/curves/path/MoveTo.js
- src/curves/path/Path.js
- src/data/DataManager.js
- src/data/DataManagerPlugin.js
- src/gameobjects/bitmaptext/typedefs/BitmapTextCharacter.js
- src/gameobjects/bitmaptext/typedefs/BitmapTextLines.js
- src/gameobjects/bitmaptext/typedefs/BitmapTextSize.js
- src/gameobjects/bitmaptext/typedefs/BitmapTextWord.js
- src/geom/circle/index.js
- src/geom/ellipse/index.js
- src/geom/intersects/GetLineToLine.js
- src/geom/intersects/GetLineToPolygon.js
- src/geom/intersects/GetRaysFromPointToPolygon.js
- src/geom/intersects/index.js
- src/geom/line/Line.js
- src/geom/line/NormalX.js
- src/geom/polygon/ContainsPoint.js
- src/geom/polygon/Earcut.js
- src/geom/polygon/GetPoints.js
- src/geom/polygon/Perimeter.js
- src/geom/polygon/Polygon.js
- src/geom/polygon/Simplify.js
- src/geom/polygon/Smooth.js
- src/geom/polygon/Translate.js
- src/geom/polygon/index.js
- src/geom/rectangle/FromXY.js
- src/geom/rectangle/Intersection.js
- src/geom/rectangle/Rectangle.js
- src/geom/rectangle/SameDimensions.js
- src/geom/rectangle/index.js
- src/geom/triangle/Centroid.js
- src/geom/triangle/CircumCenter.js
- src/geom/triangle/CircumCircle.js
- src/geom/triangle/ContainsArray.js
- src/geom/triangle/ContainsPoint.js
- src/geom/triangle/GetPoint.js
- src/geom/triangle/GetPoints.js
- src/geom/triangle/InCenter.js
- src/geom/triangle/Random.js
- src/geom/triangle/RotateAroundPoint.js
- src/geom/triangle/Triangle.js
- src/geom/triangle/index.js
- src/math/typedefs/Vector3Like.js
- src/math/typedefs/Vector4Like.js

</details>



Phaser's Geometry system provides a suite of primitive shapes and utility functions for geometric calculations, intersection testing, and path creation. These primitives are fundamental building blocks for game logic, collision detection, and visual representations. This page details the core geometry classes, polygon triangulation, intersection utilities, and the Curves/Path system.

## Geometry Primitives

Phaser includes several fundamental geometric shapes, each represented by a dedicated class in the `Phaser.Geom` namespace. These classes define the properties of the shapes and provide methods for common operations like checking containment, getting points along their perimeter, and calculating their bounds.

### Circle

The `Phaser.Geom.Circle` class represents a circular shape defined by its center coordinates (`x`, `y`) and `radius`.

**Key Properties:**
*   `x`: The x-coordinate of the center.
*   `y`: The y-coordinate of the center.
*   `radius`: The radius of the circle.
*   `type`: A read-only constant `GEOM_CONST.CIRCLE` [src/geom/circle/Circle.js:48-53]().

**Key Methods:**
*   `contains(x, y)`: Checks if a given point `(x, y)` is within the circle [src/geom/circle/Circle.js:70-79]().
*   `getPoint(position, output)`: Returns a point on the circumference at a given normalized position (0 to 1) [src/geom/circle/Circle.js:89-100]().
*   `getPoints(quantity, stepRate, output)`: Generates an array of points along the circumference [src/geom/circle/Circle.js:111-122]().
*   `getRandomPoint(point)`: Returns a randomly chosen point from within the circle's area [src/geom/circle/Circle.js:133-144]().
*   `setTo(x, y, radius)`: Sets the circle's properties [src/geom/circle/Circle.js:155-168]().

Sources:
*   `src/geom/circle/Circle.js`

### Ellipse

The `Phaser.Geom.Ellipse` class defines an elliptical shape using its center coordinates (`x`, `y`), `width`, and `height`.

**Key Properties:**
*   `x`: The x-coordinate of the center.
*   `y`: The y-coordinate of the center.
*   `width`: The width of the ellipse.
*   `height`: The height of the ellipse.
*   `type`: A read-only constant `GEOM_CONST.ELLIPSE` [src/geom/ellipse/Ellipse.js:50-55]().

**Key Methods:**
*   `contains(x, y)`: Checks if a given point `(x, y)` is within the ellipse [src/geom/ellipse/Ellipse.js:72-81]().
*   `getPoint(position, output)`: Returns a point on the perimeter at a given normalized position (0 to 1) [src/geom/ellipse/Ellipse.js:91-102]().
*   `getPoints(quantity, stepRate, output)`: Generates an array of points along the perimeter [src/geom/ellipse/Ellipse.js:113-124]().
*   `getRandomPoint(point)`: Returns a randomly chosen point from within the ellipse's area [src/geom/ellipse/Ellipse.js:135-146]().
*   `setTo(x, y, width, height)`: Sets the ellipse's properties [src/geom/ellipse/Ellipse.js:157-172]().

Sources:
*   `src/geom/ellipse/Ellipse.js`

### Line

The `Phaser.Geom.Line` class represents a straight line segment defined by two endpoints: (`x1`, `y1`) and (`x2`, `y2`).

**Key Properties:**
*   `x1`, `y1`: Coordinates of the starting point.
*   `x2`, `y2`: Coordinates of the ending point.
*   `type`: A read-only constant `GEOM_CONST.LINE` [src/geom/line/Line.js:48-53]().

**Key Methods:**
*   `getPoint(position, output)`: Returns a point along the line segment at a given normalized position (0 to 1) [src/geom/line/Line.js:98-111]().
*   `getPoints(quantity, stepRate, output)`: Generates an array of points along the line segment [src/geom/line/Line.js:132-135]().
*   `getRandomPoint(point)`: Returns a randomly chosen point on the line segment [src/geom/line/Line.js:149-152]().
*   `setTo(x1, y1, x2, y2)`: Sets the line's endpoints [src/geom/line/Line.js:168-182]().
*   `setFromObjects(start, end)`: Sets the line's endpoints from two `Vector2Like` objects [src/geom/line/Line.js:195-204]().
*   `getPointA(out)`: Returns a `Vector2` representing the start point (`x1`, `y1`) [src/geom/line/Line.js:209-212]().
*   `getPointB(out)`: Returns a `Vector2` representing the end point (`x2`, `y2`) [src/geom/line/Line.js:225-228]().

Sources:
*   `src/geom/line/Line.js`

### Polygon

The `Phaser.Geom.Polygon` class represents a closed shape defined by an ordered list of points. It supports various input formats for defining its points including strings, arrays of numbers, and arrays of objects [src/geom/polygon/Polygon.js:27-33]().

**Key Properties:**
*   `points`: An array of `Phaser.Math.Vector2` objects defining the polygon's vertices [src/geom/polygon/Polygon.js:64-68]().
*   `area`: The calculated area of the polygon [src/geom/polygon/Polygon.js:58-62]().
*   `type`: A read-only constant `GEOM_CONST.POLYGON` [src/geom/polygon/Polygon.js:44-49]().

**Key Methods:**
*   `contains(x, y)`: Checks if a given point `(x, y)` is within the polygon [src/geom/polygon/Polygon.js:87-90]().
*   `setTo(points)`: Sets the polygon's points, supporting string, array of objects, or array of arrays formats [src/geom/polygon/Polygon.js:112-158]().
*   `calculateArea()`: Calculates and updates the `area` property using the Shoelace formula [src/geom/polygon/Polygon.js:168-197]().
*   `getPoints(quantity, step, output)`: Returns an array of `Vector2` objects along the perimeter [src/geom/polygon/Polygon.js:214-217]().

Sources:
*   `src/geom/polygon/Polygon.js`

### Rectangle

The `Phaser.Geom.Rectangle` class represents an axis-aligned rectangular shape defined by its top-left corner (`x`, `y`), `width`, and `height`.

**Key Properties:**
*   `x`, `y`: Coordinates of the top-left corner.
*   `width`, `height`: Dimensions of the rectangle.
*   `type`: A read-only constant `GEOM_CONST.RECTANGLE` [src/geom/rectangle/Rectangle.js:50-55]().
*   `left`, `right`, `top`, `bottom`: Getters/setters for the rectangle's edges [src/geom/rectangle/Rectangle.js:100-175]().

**Key Methods:**
*   `contains(x, y)`: Checks if a given point `(x, y)` is within the rectangle [src/geom/rectangle/Rectangle.js:186-195]().
*   `getPoint(position, output)`: Returns a point on the perimeter at a given normalized position (0 to 1) [src/geom/rectangle/Rectangle.js:206-217]().
*   `getPoints(quantity, stepRate, output)`: Generates an array of points along the perimeter [src/geom/rectangle/Rectangle.js:228-239]().
*   `getRandomPoint(point)`: Returns a randomly chosen point from within the rectangle's area [src/geom/rectangle/Rectangle.js:250-253]().
*   `setTo(x, y, width, height)`: Sets the rectangle's properties [src/geom/rectangle/Rectangle.js:267-279]().
*   `setEmpty()`: Sets the rectangle to an empty state (0,0,0,0) [src/geom/rectangle/Rectangle.js:288-294]().
*   `copyFrom(source)`: Copies the properties from another rectangle [src/geom/rectangle/Rectangle.js:303-310]().
*   `clone()`: Returns a new `Rectangle` with the same properties [src/geom/rectangle/Rectangle.js:319-322]().
*   `getCenter(out)`: Returns the center point of the rectangle [src/geom/rectangle/Rectangle.js:331-334]().
*   `getAspectRatio()`: Returns the aspect ratio (width / height) [src/geom/rectangle/Rectangle.js:343-346]().
*   `getArea()`: Returns the area (width * height) [src/geom/rectangle/Rectangle.js:355-358]().
*   `getPerimeter()`: Returns the perimeter (2 * (width + height)) [src/geom/rectangle/Rectangle.js:367-370]().
*   `offset(x, y)`: Moves the rectangle by `x` and `y` [src/geom/rectangle/Rectangle.js:379-386]().
*   `offsetPoint(point)`: Moves the rectangle by a `Vector2` [src/geom/rectangle/Rectangle.js:395-402]().
*   `union(rect)`: Returns a new rectangle that is the union of this rectangle and another [src/geom/rectangle/Rectangle.js:411-414]().
*   `isEmpty()`: Checks if the rectangle has zero width or height [src/geom/rectangle/Rectangle.js:423-426]().

Sources:
*   `src/geom/rectangle/Rectangle.js`

### Triangle

The `Phaser.Geom.Triangle` class defines a triangular shape by three vertices: (`x1`, `y1`), (`x2`, `y2`), and (`x3`, `y3`).

**Key Properties:**
*   `x1`, `y1`: Coordinates of the first vertex.
*   `x2`, `y2`: Coordinates of the second vertex.
*   `x3`, `y3`: Coordinates of the third vertex.
*   `type`: A read-only constant `GEOM_CONST.TRIANGLE` [src/geom/triangle/Triangle.js:51-56]().

**Key Methods:**
*   `contains(x, y)`: Checks if a given point `(x, y)` is within the triangle [src/geom/triangle/Triangle.js:134-137]().
*   `getPoint(position, output)`: Returns a point on the perimeter at a given normalized position (0 to 1) [src/geom/triangle/Triangle.js:151-154]().
*   `getPoints(quantity, stepRate, output)`: Generates an array of points along the perimeter [src/geom/triangle/Triangle.js:171-174]().
*   `getRandomPoint(vec)`: Returns a random point from within the triangle's area [src/geom/triangle/Triangle.js:188-191]().
*   `setTo(x1, y1, x2, y2, x3, y3)`: Sets the triangle's vertices [src/geom/triangle/Triangle.js:207-223]().

Sources:
*   `src/geom/triangle/Triangle.js`

## Earcut Polygon Triangulation

Phaser integrates the Earcut library for triangulating polygons. This is crucial for rendering complex concave or self-intersecting polygons efficiently using WebGL, as GPUs typically render triangles.

The `Phaser.Geom.Polygon.Earcut` function [src/geom/polygon/Earcut.js:16-20]() takes an array of polygon vertices and returns an array of triangle indices.

Sources:
*   `src/geom/polygon/Earcut.js`

## Intersection Utilities

Phaser provides a set of utility functions for checking intersections between various geometric primitives.

### GetLineToLine

The `Phaser.Geom.Intersects.GetLineToLine(line1, line2, out)` function [src/geom/intersects/GetLineToLine.js:16-19]() determines the intersection point of two infinite lines defined by `line1` and `line2`. If the lines are parallel or coincident, it returns `null`.

```mermaid
graph TD
    A["Line 1 (x1, y1, x2, y2)"] --> B{"Calculate Denominator"}
    C["Line 2 (x1, y1, x2, y2)"] --> B
    B -- "Denominator == 0" --> D{"Lines Parallel/Coincident?"}
    D -- "Yes" --> E["Return null"]
    B -- "Denominator != 0" --> F{"Calculate t and u"}
    F -- "0 <= t <= 1 AND 0 <= u <= 1" --> G{"Intersection within segments"}
    F -- "Else" --> H{"Intersection outside segments"}
    G --> I["Calculate Intersection Point (x, y)"]
    H --> E
    I --> J["Return Vector2(x, y)"]
```
**Diagram: GetLineToLine Flow**

Sources:
*   `src/geom/intersects/GetLineToLine.js`

### GetRaysFromPointToPolygon

The `Phaser.Geom.Intersects.GetRaysFromPointToPolygon(point, polygon, out)` function [src/geom/intersects/GetRaysFromPointToPolygon.js:16-19]() calculates rays from a given `point` to each vertex of a `polygon`.

Sources:
*   `src/geom/intersects/GetRaysFromPointToPolygon.js`

## Curves and Path System

Phaser's `Phaser.Curves` namespace provides a system for defining and manipulating complex paths using various curve types.

### Curve (Base Class)

The `Phaser.Curves.Curve` class [src/curves/Curve.js:34-40]() is an abstract base class for all curve types.

**Key Methods:**
*   `draw(graphics, pointsTotal)`: Draws the curve onto a `Graphics` object [src/curves/Curve.js:136-142]().
*   `getBounds(out, accuracy)`: Returns a `Rectangle` representing the curve's bounds [src/curves/Curve.js:158-176]().
*   `getPoint(t, out)`: Returns a point at a normalized position `t` (0 to 1) along the curve [src/curves/Curve.js:270-273]().

Sources:
*   `src/curves/Curve.js`

### Specific Curve Types

*   **LineCurve**: A straight line segment [src/curves/LineCurve.js:33-40]().
*   **EllipseCurve**: An elliptical arc [src/curves/EllipseCurve.js:46-52]().
*   **QuadraticBezierCurve**: A quadratic Bézier curve [src/curves/QuadraticBezierCurve.js:28-34]().
*   **CubicBezierCurve**: A cubic Bézier curve [src/curves/CubicBezierCurve.js:38-44]().
*   **SplineCurve**: A Catmull-Rom spline curve [src/curves/SplineCurve.js:32-38]().

### Path

The `Phaser.Curves.Path` class [src/curves/path/Path.js:39-44]() combines multiple `Curve` objects into a single continuous compound curve.

**Key Methods:**
*   `add(curve)`: Appends a `Curve` to the path [src/curves/path/Path.js:154-159]().
*   `lineTo(x, y)`: Adds a `LineCurve` [src/curves/path/Path.js:246-249]().
*   `moveTo(x, y)`: Sets the `startPoint` of the path [src/curves/path/Path.js:138-139]().

```mermaid
graph TD
    subgraph "Phaser.Curves Namespace"
        Curve["Curve (Base)"]
        LineCurve["LineCurve"]
        EllipseCurve["EllipseCurve"]
        QuadraticBezier["QuadraticBezier"]
        CubicBezier["CubicBezier"]
        Spline["SplineCurve"]
        Path["Path"]
    end

    subgraph "Phaser.Geom Namespace"
        Rectangle["Rectangle"]
        Line["Line"]
        Polygon["Polygon"]
    end

    LineCurve -- "Extends" --> Curve
    EllipseCurve -- "Extends" --> Curve
    QuadraticBezier -- "Extends" --> Curve
    CubicBezier -- "Extends" --> Curve
    Spline -- "Extends" --> Curve

    Path -- "curves[]" --> Curve
    Path -- "getBounds()" --> Rectangle
    LineCurve -- "getBounds()" --> Rectangle
    
    Path -- "lineTo()" --> LineCurve
    Path -- "ellipseTo()" --> EllipseCurve
    Path -- "splineTo()" --> Spline
    Path -- "quadraticBezierTo()" --> QuadraticBezier
    Path -- "cubicBezierTo()" --> CubicBezier
```
**Diagram: Curves and Path System Architecture**

Sources:
*   `src/curves/path/Path.js`
*   `src/curves/Curve.js`
*   `src/curves/LineCurve.js`
*   `src/curves/EllipseCurve.js`
*   `src/curves/QuadraticBezierCurve.js`
*   `src/curves/CubicBezierCurve.js`
*   `src/curves/SplineCurve.js`

---

# Page: Display Utilities

# Display Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/display/ColorRamp.js
- src/display/RGB.js
- src/display/canvas/CanvasInterpolation.js
- src/display/canvas/CanvasPool.js
- src/display/canvas/Smoothing.js
- src/display/canvas/TouchAction.js
- src/display/canvas/UserSelect.js
- src/display/color/Color.js
- src/display/color/ColorSpectrum.js
- src/display/color/ColorToRGBA.js
- src/display/color/ComponentToHex.js
- src/display/color/GetColor.js
- src/display/color/GetColor32.js
- src/display/color/HSLToColor.js
- src/display/color/HSVColorWheel.js
- src/display/color/HSVToRGB.js
- src/display/color/HexStringToColor.js
- src/display/color/HueToComponent.js
- src/display/color/IntegerToColor.js
- src/display/color/IntegerToRGB.js
- src/display/color/Interpolate.js
- src/display/color/ObjectToColor.js
- src/display/color/RGBStringToColor.js
- src/display/color/RGBToHSV.js
- src/display/color/ValueToColor.js
- src/display/color/index.js
- src/display/index.js
- src/display/mask/GeometryMask.js
- src/display/shader/BaseShader.js
- src/display/typedefs/ColorObject.js
- src/filters/Quantize.js
- src/filters/typedefs/QuantizeConfig.js
- src/gameobjects/gradient/Gradient.js
- src/renderer/webgl/renderNodes/filters/FilterQuantize.js
- src/renderer/webgl/shaders/FilterQuantize-frag.js
- src/renderer/webgl/shaders/Gradient-frag.js
- src/renderer/webgl/shaders/Ramp-glsl.js
- src/renderer/webgl/shaders/src/FilterQuantize.frag
- src/renderer/webgl/shaders/src/Gradient.frag
- src/renderer/webgl/shaders/src/Ramp.glsl

</details>



The Display Utilities in Phaser provide a comprehensive set of tools for managing colors, handling display alignment, applying masks, and optimizing canvas usage. This section covers the `Color` class for flexible color manipulation, utilities for converting between HSV and RGB color spaces, `ColorBand` and `ColorRamp` for advanced gradient definitions, `GeometryMask` for canvas-based masking, `CanvasPool` for efficient canvas element reuse, and various helpers for aligning Game Objects and determining their display bounds.

## Color Management

Phaser offers robust color management through the `Phaser.Display.Color` class and a suite of utility functions. This system allows for flexible color representation, conversion, and manipulation.

### `Phaser.Display.Color` Class

The `Phaser.Display.Color` class [src/display/color/Color.js:36-41]() is a mutable representation of a color, storing red, green, blue, and alpha values (0-255 range). It automatically handles conversions to WebGL-compatible normalized floats (0-1), HSV color space, CSS rgba strings, and packed 24/32-bit integer formats.

**Key Properties:**
*   `r`, `g`, `b`, `a`: Internal red, green, blue, and alpha color values (0-255) [src/display/color/Color.js:51-89]().
*   `_h`, `_s`, `_v`: Internal hue, saturation, and value (brightness) color values (0-1) [src/display/color/Color.js:101-125](). These are updated when RGB values change, unless explicitly locked.
*   `gl`: An array `[red, green, blue, alpha]` containing WebGL-compatible normalized float values (0-1) [src/display/color/Color.js:145-146]().
*   `_color`: Pre-calculated 24-bit integer color value (0xRRGGBB) [src/display/color/Color.js:158-162]().
*   `_color32`: Pre-calculated 32-bit integer color value (0xAARRGGBB) [src/display/color/Color.js:167-171]().
*   `_rgba`: Pre-calculated CSS `rgba()` string representation [src/display/color/Color.js:176-179]().

**Core Methods:**
*   `setTo(red, green, blue, alpha, updateHSV)`: Sets the RGB and alpha values. Automatically updates HSV values unless `updateHSV` is `false` [src/display/color/Color.js:208-234]().
*   `setGLTo(red, green, blue, alpha)`: Sets the WebGL-compatible normalized float values (0-1) [src/display/color/Color.js:238-264]().
*   `transparent()`: Sets all color components to 0, making the color fully transparent [src/display/color/Color.js:187-203]().
*   `update(updateHSV)`: Recalculates all derived color formats (GL, hex, rgba string, HSV) based on the current RGB values [src/display/color/Color.js:268-290](). This is called automatically when `r`, `g`, `b`, or `a` properties are set, or can be called manually.
*   `setFromHSV(h, s, v, alpha)`: Sets the color from HSV values, converting them to RGB [src/display/color/Color.js:309-329]().
*   `setFromRGB(color)`: Sets the color from a `Phaser.Types.Display.ColorObject` [src/display/color/Color.js:333-349]().
*   `setFromInteger(color)`: Sets the color from a 24-bit integer (0xRRGGBB) [src/display/color/Color.js:353-369]().
*   `setFromInteger32(color)`: Sets the color from a 32-bit integer (0xAARRGGBB) [src/display/color/Color.js:373-389]().
*   `setFromHexString(hex)`: Sets the color from a hex string (e.g., `#FF0000`, `0xFF0000`) [src/display/color/Color.js:393-409]().
*   `setFromRGBString(rgb)`: Sets the color from an RGB string (e.g., `rgb(255,0,0)`, `rgba(255,0,0,0.5)`) [src/display/color/Color.js:413-429]().
*   `clone()`: Returns a new `Color` object with the same values [src/display/color/Color.js:433-443]().
*   `equals(color)`: Compares this color to another `Color` object [src/display/color/Color.js:447-457]().
*   `random(min, max)`: Randomizes the RGB values within a given range [src/display/color/Color.js:461-480]().
*   `lighten(amount)`: Increases the lightness of the color [src/display/color/Color.js:484-500]().
*   `darken(amount)`: Decreases the lightness of the color [src/display/color/Color.js:504-520]().
*   `saturate(amount)`: Increases the saturation of the color [src/display/color/Color.js:524-540]().
*   `desaturate(amount)`: Decreases the saturation of the color [src/display/color/Color.js:544-560]().
*   `grayscale()`: Converts the color to grayscale [src/display/color/Color.js:564-574]().
*   `invert()`: Inverts the color [src/display/color/Color.js:578-588]().
*   `setHue(value)`: Sets the hue component (0-1) [src/display/color/Color.js:600-610]().
*   `setSaturation(value)`: Sets the saturation component (0-1) [src/display/color/Color.js:622-632]().
*   `setLightness(value)`: Sets the lightness component (0-1) [src/display/color/Color.js:644-654]().
*   `destroy()`: Cleans up references [src/display/color/Color.js:658-665]().

```mermaid
classDiagram
    direction LR
    class Color {
        -number r
        -number g
        -number b
        -number a
        -number _h
        -number _s
        -number _v
        -boolean _locked
        +number[] gl
        -number _color
        -number _color32
        -string _rgba
        +Color(red, green, blue, alpha)
        +transparent() Color
        +setTo(red, green, blue, alpha, updateHSV) Color
        +setGLTo(red, green, blue, alpha) Color
        +update(updateHSV) Color
        +setFromHSV(h, s, v, alpha) Color
        +setFromRGB(color) Color
        +setFromInteger(color) Color
        +setFromInteger32(color) Color
        +setFromHexString(hex) Color
        +setFromRGBString(rgb) Color
        +clone() Color
        +equals(color) boolean
        +random(min, max) Color
        +lighten(amount) Color
        +darken(amount) Color
        +saturate(amount) Color
        +desaturate(amount) Color
        +grayscale() Color
        +invert() Color
        +setHue(value) Color
        +setSaturation(value) Color
        +setLightness(value) Color
        +destroy() void
    }
```
Diagram: `Phaser.Display.Color` Class Structure
Sources: [src/display/color/Color.js:36-665]()

### HSV/RGB Conversion and Interpolation

Phaser provides dedicated functions for converting between RGB and HSV color spaces, and for interpolating colors.

**Conversion Functions:**
*   `Phaser.Display.Color.HSVToRGB(h, s, v, out)`: Converts HSV (hue, saturation, value) to RGB. Hue, saturation, and value are normalized (0-1). Returns a `Phaser.Types.Display.ColorObject` [src/display/color/HSVToRGB.js:47-73]().
*   `Phaser.Display.Color.RGBToHSV(r, g, b, out)`: Converts RGB (red, green, blue) to HSV. RGB values are 0-255. Returns a `Phaser.Types.Display.ColorObject` with normalized HSV values [src/display/color/RGBToHSV.js:1-70]().

**Interpolation Functions (`Phaser.Display.Color.Interpolate` namespace):**
*   `RGBWithRGB(r1, g1, b1, r2, g2, b2, length, index)`: Interpolates between two RGB color values [src/display/color/Interpolate.js:36-53]().
*   `HSVWithHSV(h1, s1, v1, h2, s2, v2, length, index, sign)`: Interpolates between two HSV color ranges. The `sign` parameter controls the direction of hue interpolation (0 for nearest, positive for increase, negative for decrease) [src/display/color/Interpolate.js:78-100]().
*   `ColorWithColor(color1, color2, length, index, hsv, hsvSign)`: Interpolates between two `Phaser.Display.Color` objects, optionally in HSV space [src/display/color/Interpolate.js:119-130]().
*   `ColorWithRGB(color, r, g, b, length, index)`: Interpolates between a `Phaser.Display.Color` object and RGB values [src/display/color/Interpolate.js:149-156]().

```mermaid
graph TD
    subgraph "Color Conversion"
        A["HSVToRGB(h,s,v)"] --> B["ColorObject/Color"]
        C["RGBToHSV(r,g,b)"] --> D["ColorObject/Color"]
    end

    subgraph "Color Interpolation"
        E["RGBWithRGB(r1,g1,b1,r2,g2,b2)"] --> F["ColorObject"]
        G["HSVWithHSV(h1,s1,v1,h2,s2,v2)"] --> H["ColorObject"]
        I["ColorWithColor(color1,color2)"] --> J["ColorObject"]
        K["ColorWithRGB(color,r,g,b)"] --> L["ColorObject"]
    end

    B --- I
    D --- G
```
Diagram: Color Conversion and Interpolation Flow
Sources:
*   [src/display/color/HSVToRGB.js:47-73]()
*   [src/display/color/RGBToHSV.js:1-70]()
*   [src/display/color/Interpolate.js:36-156]()

### `Phaser.Display.RGB` Class

The `Phaser.Display.RGB` class [src/display/RGB.js:27-31]() is a lightweight representation of a color using normalized red, green, and blue components (0-1). It's primarily used internally by WebGL pipelines and other systems requiring efficient color state tracking.

**Key Features:**
*   `_rgb`: An internal array `[red, green, blue]` storing the normalized color values [src/display/RGB.js:41-44]().
*   `onChangeCallback`: A callback function invoked whenever any RGB component changes. It receives `(red, green, blue)` as arguments [src/display/RGB.js:50-54]().
*   `dirty`: A boolean flag indicating if the color has been modified [src/display/RGB.js:60-63]().
*   `set(red, green, blue)`: Sets the RGB values, marks the object as dirty, and triggers `onChangeCallback` [src/display/RGB.js:80-89]().
*   `equals(red, green, blue)`: Compares the current RGB values with given ones [src/display/RGB.js:106-111]().
*   `r`, `g`, `b` properties: Getters and setters for individual RGB components, which automatically trigger `onChange` when modified [src/display/RGB.js:140-201]().

Sources: [src/display/RGB.js:27-216]()

### `Phaser.Display.ColorBand` and `Phaser.Display.ColorRamp`

These classes define complex color transitions, particularly for the `Phaser.GameObjects.Gradient` object.

#### `Phaser.Display.ColorBand`

A `ColorBand` defines a segment of a color ramp, specifying start and end colors, their positions (0-1), color space (RGB or HSV variants), and interpolation method (linear, curved, sinusoidal, etc.) [src/display/ColorBand.js:1-120]().

#### `Phaser.Display.ColorRamp`

The `ColorRamp` class [src/display/ColorRamp.js:41-42]() manages a collection of `ColorBand` objects. It encodes ramp data into a texture for WebGL shaders, using a binary tree structure for efficient lookup.

**Key Properties:**
*   `bands`: Array of `Phaser.Display.ColorBand` instances [src/display/ColorRamp.js:65-69]().
*   `gpuEncode`: If `true`, the ramp is stored as a texture for GPU use [src/display/ColorRamp.js:74-78]().
*   `dataTexture`: The `Phaser.Textures.Texture` wrapping the GPU data [src/display/ColorRamp.js:85-91]().
*   `glTexture`: The WebGL texture wrapper for the encoded ramp [src/display/ColorRamp.js:96-101]().
*   `bandTreeDepth`: Levels in the binary tree used to decode the texture in shaders [src/display/ColorRamp.js:116-121]().

**Core Methods:**
*   `setBands(bands, encode)`: Sets color bands and re-encodes the texture if necessary [src/display/ColorRamp.js:152-189]().
*   `encode()`: Manually builds the data texture from the bands. It packs numerical data (ranges, interpolation modes) and color values into texels [src/display/ColorRamp.js:193-200]().
*   `getColor(progress, dither)`: CPU-side interpolation to get a color at a specific point [src/display/ColorRamp.js:418-436]().

The `Ramp-glsl.js` shader snippet [src/renderer/webgl/shaders/Ramp-glsl.js:1-196]() provides the GPU implementation for decoding this texture via `getRampAt(progress)` [src/renderer/webgl/shaders/src/Ramp.glsl:228-247]().

```mermaid
graph TD
    A["Phaser.Display.ColorRamp"] --> B["bands: ColorBand[]"]
    B --> C["setBands(bands, encode)"]
    C -- "if gpuEncode" --> D["encode()"]
    D -- "Creates/Updates" --> E["dataTexture: Phaser.Textures.Texture"]
    E -- "Wraps" --> F["glTexture: WebGLTextureWrapper"]
    F -- "Sampled by" --> G["Gradient Shader"]
    G -- "Calls GLSL" --> H["getRampAt(progress)"]
```
Diagram: `ColorRamp` to GPU Data Flow
Sources:
*   [src/display/ColorRamp.js:41-450]()
*   [src/renderer/webgl/shaders/Ramp-glsl.js:1-196]()
*   [src/renderer/webgl/shaders/src/Ramp.glsl:1-248]()

## Masking

Phaser provides masking capabilities to control the visibility of Game Objects. The `GeometryMask` is a canvas-renderer specific mask.

### `Phaser.Display.Masks.GeometryMask`

The `GeometryMask` class [src/display/mask/GeometryMask.js:33-38]() uses a `Phaser.GameObjects.Graphics` object as a clipping path.

**Key Features:**
*   `geometryMask`: The `Phaser.GameObjects.Graphics` object defining the mask shape [src/display/mask/GeometryMask.js:48-52]().
*   `preRenderCanvas(renderer, mask, camera)`: Saves context and applies the `clip()` path based on the graphics object [src/display/mask/GeometryMask.js:76-91]().
*   `postRenderCanvas(renderer)`: Restores the canvas context [src/display/mask/GeometryMask.js:97-103]().

**Important Note:** `GeometryMask` is only supported in the Canvas Renderer. WebGL masking is handled via the `FilterList` component [src/display/mask/GeometryMask.js:28-29]().

Sources: [src/display/mask/GeometryMask.js:33-122]()

## Canvas Utilities

Phaser provides a `CanvasPool` for efficient management and reuse of HTMLCanvasElement objects.

### `Phaser.Display.Canvas.CanvasPool`

The `CanvasPool` [src/display/canvas/CanvasPool.js:27-30]() is a global static object designed to recycle 2D Context Canvas DOM elements.

**Key Functions:**
*   `create(parent, width, height, canvasType)`: Retrieves a free canvas or creates a new one [src/display/canvas/CanvasPool.js:43-89]().
*   `create2D(parent, width, height)`: Wrapper for `Phaser.CANVAS` types [src/display/canvas/CanvasPool.js:106-109]().
*   `createWebGL(parent, width, height)`: Creates a WebGL canvas (not pooled) [src/display/canvas/CanvasPool.js:127-130]().
*   `remove(parent)`: Frees a canvas by nulling its parent and resetting dimensions to 1x1 [src/display/canvas/CanvasPool.js:173-187]().

```mermaid
graph TD
    subgraph "CanvasPool API"
        A["create2D()"] --> B["first(Phaser.CANVAS)"]
        C["remove(parent)"] --> D["pool array"]
    end
    B -- "if null" --> E["document.createElement('canvas')"]
    B -- "if found" --> F["Recycle Canvas"]
    F --> G["Set Width/Height"]
    E --> G
```
Diagram: `CanvasPool` Recycling Logic
Sources: [src/display/canvas/CanvasPool.js:27-251]()

## Display Alignment and Bounds

Phaser provides utilities for positioning and calculating the dimensions of Game Objects.

### Display Alignment
The `Phaser.Display.Align` namespace provides static methods for positioning Game Objects relative to others [src/display/align/index.js:1-24]().
*   `In`: Positions a child inside a parent.
*   `To`: Positions a child outside a parent.

### Display Bounds Utilities
The `Phaser.Display.Bounds` namespace calculates bounding boxes [src/display/bounds/index.js:1-10]().
*   `GetBounds`: Returns a `Phaser.Geom.Rectangle` representing the object's world bounds.
*   `GetCenter`: Returns the center point of the bounds.

Sources:
*   [src/display/align/index.js:1-24]()
*   [src/display/bounds/index.js:1-10]()
*   [src/display/index.js:1-24]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/actions/AddEffectBloom.js
- src/actions/AddEffectShine.js
- src/actions/AddMaskShape.js
- src/actions/AlignTo.js
- src/actions/Angle.js
- src/actions/Call.js
- src/actions/FitToRegion.js
- src/actions/GetFirst.js
- src/actions/GetLast.js
- src/actions/GridAlign.js
- src/actions/IncAlpha.js
- src/actions/IncX.js
- src/actions/IncXY.js
- src/actions/IncY.js
- src/actions/PlaceOnLine.js
- src/actions/ScaleY.js
- src/actions/SetAlpha.js
- src/actions/SetBlendMode.js
- src/actions/SetDepth.js
- src/actions/SetHitArea.js
- src/actions/index.js
- src/actions/typedefs/AddEffectBloomConfig.js
- src/actions/typedefs/AddEffectBloomReturn.js
- src/actions/typedefs/AddEffectShineReturn.js
- src/actions/typedefs/AddMaskShapeConfig.js
- src/actions/typedefs/CallCallback.js
- src/actions/typedefs/FitToRegionItemCoverage.js
- src/actions/typedefs/GridAlignConfig.js
- src/actions/typedefs/index.js
- src/display/align/to/QuickSet.js
- src/display/align/to/index.js
- src/gameobjects/components/Crop.js
- src/gameobjects/components/TextureCrop.js
- src/gameobjects/components/TransformMatrix.js
- src/gameobjects/container/Container.js
- src/gameobjects/container/ContainerCanvasRenderer.js
- src/gameobjects/container/ContainerFactory.js
- src/gameobjects/container/ContainerWebGLRenderer.js
- src/gameobjects/layer/Layer.js
- src/structs/List.js
- src/structs/Map.js
- src/structs/ProcessQueue.js
- src/utils/array/Add.js
- src/utils/array/AddAt.js
- src/utils/array/BringToTop.js
- src/utils/array/Each.js
- src/utils/array/EachInRange.js
- src/utils/array/GetAll.js
- src/utils/array/GetFirst.js
- src/utils/array/MoveDown.js
- src/utils/array/NumberArrayStep.js
- src/utils/array/QuickSelect.js
- src/utils/array/Range.js
- src/utils/array/RemoveBetween.js
- src/utils/array/RemoveRandomElement.js
- src/utils/array/SafeRange.js
- src/utils/array/SendToBack.js
- src/utils/array/SetAll.js
- src/utils/array/matrix/CheckMatrix.js
- src/utils/array/matrix/MatrixToString.js
- src/utils/array/matrix/ReverseColumns.js
- src/utils/array/matrix/ReverseRows.js
- src/utils/array/matrix/Rotate180.js
- src/utils/array/matrix/RotateLeft.js
- src/utils/array/matrix/RotateMatrix.js
- src/utils/array/matrix/RotateRight.js
- src/utils/array/matrix/TransposeMatrix.js
- src/utils/string/RemoveAt.js
- src/utils/string/UUID.js
- src/utils/string/UppercaseFirst.js
- src/utils/string/index.js

</details>



Phaser provides a comprehensive set of general-purpose utility functions and data structures to facilitate common programming tasks within game development. These utilities cover array manipulation, string operations, object handling, and specialized data structures like `List`, `Map`, `ProcessQueue`, and `Size`. Additionally, the `Actions` system offers batch manipulation capabilities for Game Objects.

## Array Utilities

Phaser includes several functions for efficient array manipulation, located in `src/utils/array/`(). These functions often provide more robust or game-specific behaviors than native JavaScript array methods.

### Adding Elements

*   **`Phaser.Utils.Array.Add`** [src/utils/array/Add.js:23-77](): Adds a `child` (or an array of children) to the end of an `array`. It ensures uniqueness by checking if the `child` already exists in the `array` before adding it [src/utils/array/Add.js:52-52](). An optional `callback` can be provided, which is invoked for each successfully added child [src/utils/array/Add.js:64-64]().
*   **`Phaser.Utils.Array.AddAt`** [src/utils/array/AddAt.js:25-90](): Inserts a `child` (or an array of children) into an `array` at a specified `index`. Similar to `Add`, it checks for uniqueness [src/utils/array/AddAt.js:61-61]() and can invoke a `callback` for each added child.

Sources: [src/utils/array/Add.js](), [src/utils/array/AddAt.js]()

### Removing Elements

*   **`Phaser.Utils.Array.Remove`** [src/utils/array/Remove.js:22-68](): Removes a `child` (or array of children) from an `array`. If the `child` is found, it's removed [src/utils/array/Remove.js:51-51](), and an optional `callback` is invoked [src/utils/array/Remove.js:53-53]().

Sources: [src/utils/array/Remove.js]()

### Retrieving Elements

*   **`Phaser.Utils.Array.GetFirst`** [src/utils/array/GetFirst.js:34-77](): Returns the first element in an `array` that matches a given `property` and `value`. It supports optional `startIndex` and `endIndex` for searching within a specific range [src/utils/array/GetFirst.js:44-57](). A negative `startIndex` (e.g., -1) will start the search from the end of the array [src/utils/array/GetFirst.js:59-73]().
*   **`Phaser.Utils.Array.GetLast`** [src/actions/GetLast.js:20-56](): While implemented as an Action, it functions as an array utility, returning the last element in an array that matches a given property and value.

Sources: [src/utils/array/GetFirst.js](), [src/actions/GetLast.js]()

### Array Generation and Manipulation

*   **`Phaser.Utils.Array.Range`** [src/utils/array/Range.js:25-103](): Generates an array of numbers within a specified range, with an optional `step` value.
*   **`Phaser.Utils.Array.QuickSelect`** [src/utils/array/QuickSelect.js:14-111](): Implements the Quickselect algorithm to find the k-th smallest element in an unsorted array. This is more efficient than a full sort if only a specific order statistic is needed.
*   **`Phaser.Utils.Array.SetAll`** [src/utils/array/SetAll.js:21-44](): Sets a specific `property` on all elements in an `array` to a given `value`.
*   **`Phaser.Utils.Array.Each`** [src/utils/array/Each.js:21-48](): Iterates over each element in an array and executes a `callback` function for each element.

Sources: [src/utils/array/Range.js](), [src/utils/array/QuickSelect.js](), [src/utils/array/SetAll.js](), [src/utils/array/Each.js]()

### Matrix Operations

Phaser provides a set of utilities for manipulating 2D array matrices, found in `src/utils/array/matrix/`(). A matrix is defined as a two-dimensional array where all sub-arrays (rows) have the same length [src/utils/array/matrix/RotateLeft.js:12-13]().

*   **`Phaser.Utils.Array.Matrix.CheckMatrix`** [src/utils/array/matrix/CheckMatrix.js:21-42](): Validates if a given array is a valid matrix.
*   **`Phaser.Utils.Array.Matrix.RotateMatrix`** [src/utils/array/matrix/RotateMatrix.js:24-54](): Rotates a matrix by a specified `angle` (90, 180, or 270 degrees).
*   **`Phaser.Utils.Array.Matrix.RotateLeft`** [src/utils/array/matrix/RotateLeft.js:37-46](): Rotates a matrix to the left (counter-clockwise) by 90 degrees, `amount` times. This function internally calls `RotateMatrix` [src/utils/array/matrix/RotateLeft.js:43-43]().
*   **`Phaser.Utils.Array.Matrix.RotateRight`** [src/utils/array/matrix/RotateRight.js:37-46](): Rotates a matrix to the right (clockwise) by 90 degrees, `amount` times. This function internally calls `RotateMatrix` [src/utils/array/matrix/RotateRight.js:43-43]().
*   **`Phaser.Utils.Array.Matrix.Rotate180`** [src/utils/array/matrix/Rotate180.js:24-33](): Rotates a matrix by 180 degrees.
*   **`Phaser.Utils.Array.Matrix.ReverseRows`** [src/utils/array/matrix/ReverseRows.js:24-34](): Reverses the order of rows in a matrix.
*   **`Phaser.Utils.Array.Matrix.ReverseColumns`** [src/utils/array/matrix/ReverseColumns.js:24-34](): Reverses the order of elements within each column of a matrix.
*   **`Phaser.Utils.Array.Matrix.TransposeMatrix`** [src/utils/array/matrix/TransposeMatrix.js:24-49](): Transposes a matrix, swapping its rows and columns.
*   **`Phaser.Utils.Array.Matrix.MatrixToString`** [src/utils/array/matrix/MatrixToString.js:26-53](): Converts a matrix into a string representation, useful for debugging.

Sources: [src/utils/array/matrix/CheckMatrix.js](), [src/utils/array/matrix/RotateMatrix.js](), [src/utils/array/matrix/RotateLeft.js](), [src/utils/array/matrix/RotateRight.js](), [src/utils/array/matrix/Rotate180.js](), [src/utils/array/matrix/ReverseRows.js](), [src/utils/array/matrix/ReverseColumns.js](), [src/utils/array/matrix/TransposeMatrix.js](), [src/utils/array/matrix/MatrixToString.js]()

### Diagram: Array Utility Functions

Title: Array Utility Flow
```mermaid
graph TD
    subgraph "Phaser.Utils.Array"
        A["Add"] --> A1["Add child to end"]
        A1 --> A2{"Unique?"}
        A2 -- "Yes" --> A3["Add to array"]
        A3 -- "Optional" --> A4["Invoke addCallback"]

        B["AddAt"] --> B1["Add child at index"]
        B1 --> B2{"Unique?"}
        B2 -- "Yes" --> B3["Insert into array"]
        B3 -- "Optional" --> B4["Invoke addCallback"]

        C["Remove"] --> C1["Remove child from array"]
        C1 -- "Optional" --> C2["Invoke removeCallback"]

        D["GetFirst"] --> D1["Search array from startIndex to endIndex"]
        D1 --> D2{"Matches property/value?"}
        D2 -- "Yes" --> D3["Return first match"]
        D2 -- "No" --> D4["Return null"]

        E["GetLast"] --> E1["Search array from endIndex to startIndex"]
        E1 --> E2{"Matches property/value?"}
        E2 -- "Yes" --> E3["Return last match"]
        E2 -- "No" --> E4["Return null"]

        F["Range"] --> F1["Generate array of numbers"]

        G["QuickSelect"] --> G1["Find k-th smallest element"]

        H["SetAll"] --> H1["Set property on all elements"]

        I["Each"] --> I1["Execute callback for each element"]
    end

    subgraph "Phaser.Utils.Array.Matrix"
        M1["CheckMatrix"] --> M1A{"Is valid matrix?"}
        M2["RotateMatrix"] --> M2A["Rotate by angle"]
        M3["RotateLeft"] --> M2
        M4["RotateRight"] --> M2
        M5["Rotate180"] --> M2
        M6["ReverseRows"] --> M6A["Reverse row order"]
        M7["ReverseColumns"] --> M7A["Reverse column elements"]
        M8["TransposeMatrix"] --> M8A["Swap rows and columns"]
        M9["MatrixToString"] --> M9A["Convert to string"]
    end

    A -- "Used by" --> List_Add["Phaser.Structs.List.add"]
    B -- "Used by" --> List_AddAt["Phaser.Structs.List.addAt"]
    C -- "Used by" --> List_Remove["Phaser.Structs.List.remove"]
    D -- "Used by" --> List_GetFirst["Phaser.Structs.List.getFirst"]
```

Sources: [src/utils/array/Add.js](), [src/utils/array/AddAt.js](), [src/utils/array/Remove.js](), [src/utils/array/GetFirst.js](), [src/actions/GetLast.js](), [src/utils/array/Range.js](), [src/utils/array/QuickSelect.js](), [src/utils/array/SetAll.js](), [src/utils/array/Each.js](), [src/utils/array/matrix/CheckMatrix.js](), [src/utils/array/matrix/RotateMatrix.js](), [src/utils/array/matrix/RotateLeft.js](), [src/utils/array/matrix/RotateRight.js](), [src/utils/array/matrix/Rotate180.js](), [src/utils/array/matrix/ReverseRows.js](), [src/utils/array/matrix/ReverseColumns.js](), [src/utils/array/matrix/TransposeMatrix.js](), [src/utils/array/matrix/MatrixToString.js](), [src/structs/List.js]()

## String Utilities

Phaser provides string utility functions in `src/utils/string/`() primarily for formatting and unique ID generation.

*   **`Phaser.Utils.String.UUID`** [src/utils/string/UUID.js:20-41](): Generates a Universally Unique Identifier (UUID) string.
*   **`Phaser.Utils.String.UppercaseFirst`** [src/utils/string/UppercaseFirst.js:18-28](): Converts the first character of a string to uppercase.
*   **`Phaser.Utils.String.RemoveAt`** [src/utils/string/RemoveAt.js:19-35](): Removes a character from a string at a specific index.

Sources: [src/utils/string/UUID.js](), [src/utils/string/UppercaseFirst.js](), [src/utils/string/RemoveAt.js]()

## Object Utilities

*   **`Phaser.Utils.Object.GetFastValue`** [src/utils/object/GetFastValue.js:23-45](): Safely retrieves a value from an object using a string key. It provides a default value if the property is not found or is null. This is used extensively in `Actions` like `FitToRegion` [src/actions/FitToRegion.js:59-62]() and `GridAlign` [src/actions/GridAlign.js:47-55]().

Sources: [src/utils/object/GetFastValue.js](), [src/actions/FitToRegion.js](), [src/actions/GridAlign.js]()

## Structs

Phaser defines several specialized data structures in `src/structs/`() used internally for managing collections with specific behaviors.

### List

The `Phaser.Structs.List` [src/structs/List.js:38-103]() is a generic, ordered collection. It is the backing structure for Scene display lists and layers [src/gameobjects/layer/Layer.js:79-81]().

**Key Methods:**
*   **`add(child, skipCallback)`** [src/structs/List.js:116-126](): Adds a `child` to the end. Calls `ArrayUtils.Add` [src/structs/List.js:124-124]().
*   **`addAt(child, index, skipCallback)`** [src/structs/List.js:142-152](): Adds a `child` at a specific `index`. Calls `ArrayUtils.AddAt` [src/structs/List.js:150-150]().
*   **`sort(property, handler)`** [src/structs/List.js:203-221](): Sorts the list using `StableSort` [src/structs/List.js:218-218]().
*   **`getFirst(property, value, startIndex, endIndex)`** [src/structs/List.js:243-255](): Calls `ArrayUtils.GetFirst` [src/structs/List.js:251-251]().
*   **`remove(child, skipCallback)`** [src/structs/List.js:288-306](): Calls `ArrayUtils.Remove` [src/structs/List.js:304-304]().

Sources: [src/structs/List.js](), [src/utils/array/Add.js](), [src/utils/array/AddAt.js](), [src/utils/array/Remove.js](), [src/utils/array/GetFirst.js](), [src/utils/array/StableSort.js]()

### Map

The `Phaser.Structs.Map` [src/structs/Map.js:44-73]() is a custom key-value store. Unlike native `Map`, it maintains an internal object for `entries` [src/structs/Map.js:60-60]() and provides simple `size` tracking [src/structs/Map.js:127-127]().

**Key Methods:**
*   **`setAll(elements)`** [src/structs/Map.js:91-102](): Populates map from an array of key-value pairs.
*   **`set(key, value)`** [src/structs/Map.js:123-133](): Adds or updates an entry.
*   **`get(key)`** [src/structs/Map.js:148-154](): Retrieves a value by key.
*   **`delete(key)`** [src/structs/Map.js:209-218](): Removes an entry.

Sources: [src/structs/Map.js]()

### ProcessQueue

The `Phaser.Structs.ProcessQueue` [src/structs/ProcessQueue.js:40-108]() manages collections where items may be added or removed during iteration (e.g., in a game loop). It defers these changes to a safe point.

**Internal Lists:**
*   `_pending` [src/structs/ProcessQueue.js:61-61](): Items waiting to become active.
*   `_active` [src/structs/ProcessQueue.js:74-74](): Currently active items.
*   `_destroy` [src/structs/ProcessQueue.js:87-87](): Items waiting to be removed.

**Key Methods:**
*   **`add(item)`** [src/structs/ProcessQueue.js:179-192](): Pushes to `_pending`.
*   **`remove(item)`** [src/structs/ProcessQueue.js:209-230](): Pushes to `_destroy`.
*   **`update()`** [src/structs/ProcessQueue.js:233-286](): Synchronizes lists by moving pending items to active and removing destroy items.

Sources: [src/structs/ProcessQueue.js]()

### Diagram: ProcessQueue State Transition

Title: ProcessQueue Lifecycle
```mermaid
graph LR
    subgraph "External API"
        Add["add(item)"]
        Rem["remove(item)"]
    end

    subgraph "Internal State"
        P["_pending Array"]
        A["_active Array"]
        D["_destroy Array"]
    end

    Add --> P
    Rem --> D
    
    subgraph "update() Method"
        P -- "Move to" --> A
        D -- "Remove from" --> A
        A -- "Iterate" --> Exec["Execute Logic"]
    end
```

Sources: [src/structs/ProcessQueue.js]()

## Actions Batch-Manipulation System

The `Phaser.Actions` [src/actions/index.js:11-71]() namespace provides functions for batch operations on arrays of Game Objects.

**Key Actions:**

*   **`AddEffectBloom`** [src/actions/AddEffectBloom.js:76-104](): Adds a Bloom post-processing effect by creating `ParallelFilters`, `Threshold`, and `Blur` filters [src/actions/AddEffectBloom.js:94-96]().
*   **`AddMaskShape`** [src/actions/AddMaskShape.js:60-141](): Applies a mask using a dynamically created shape. It uses `FitToRegion` [src/actions/AddMaskShape.js:130-130]() to size the mask shape.
*   **`FitToRegion`** [src/actions/FitToRegion.js:45-95](): Transforms Game Objects to fit within a rectangular `region`. It supports different `scaleMode` options (Inside, Outside, or Independent) [src/actions/FitToRegion.js:71-91]().
*   **`GridAlign`** [src/actions/GridAlign.js:40-126](): Arranges Game Objects in a grid layout. It uses a temporary `Zone` [src/actions/GridAlign.js:13-13]() and `AlignIn` [src/actions/GridAlign.js:67-67]().

### Diagram: Actions System Architecture

Title: Action System Components
```mermaid
graph TD
    subgraph "Phaser.Actions"
        A["AddEffectBloom"] --> F1["ParallelFilters"]
        A --> F2["Threshold"]
        A --> F3["Blur"]

        B["AddMaskShape"] --> S["Shape GameObject"]
        B --> FR["FitToRegion"]
        B --> M["Mask Filter"]

        C["FitToRegion"] --> GO["GameObject"]
        C --> R["Region"]
        C -- "Calculates" --> Pos["Position"]
        C -- "Calculates" --> Scale["Scale"]

        D["GridAlign"] --> GO
        D -- "Uses" --> TZ["tempZone: Phaser.GameObjects.Zone"]
        D -- "Uses" --> AI["AlignIn"]

        E["SetX"] --> GO
        F["SetAlpha"] --> GO
        G["PlayAnimation"] --> GO
        H["Call"] --> GO
    end

    FR -- "Used by" --> B
```

Sources: [src/actions/index.js](), [src/actions/AddEffectBloom.js](), [src/actions/AddMaskShape.js](), [src/actions/FitToRegion.js](), [src/actions/GridAlign.js](), [src/actions/SetAlpha.js](), [src/actions/SetDepth.js](), [src/actions/SetXY.js]()

---

# Page: Infrastructure & Tooling

# Infrastructure & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .eslintignore
- .eslintrc.json
- .github/CONTRIBUTING.md
- .github/ISSUE_TEMPLATE/bug_report.md
- .github/ISSUE_TEMPLATE/feature_request.md
- .github/PULL_REQUEST_TEMPLATE.md
- .github/no-response.yml
- .gitignore
- .npmignore
- config/webpack-nospector.config.js
- config/webpack.config.js
- config/webpack.dist.config.js
- scripts/bundle-shaders.js
- scripts/copy-esm-to-examples-watch.js
- scripts/copy-to-examples-watch.js
- scripts/copy-to-examples.js

</details>



This page provides a high-level overview of the infrastructure and tooling used in the Phaser codebase. It covers the build system, TypeScript definition generation, testing setup, and guidelines for contributing to the project. For detailed information on each topic, please refer to the linked child pages.

## Build System & Distribution

Phaser utilizes Webpack to bundle its source code into various distribution formats. This process involves several Webpack configurations tailored for different build targets, including development, production, and specific module types. The build system also handles the bundling of shaders via a dedicated script.

The primary build entry points are `phaser.js`, `phaser-arcade-physics.js`, and `phaser-esm.js` [config/webpack.dist.config.js:15-19](). The output bundles are available in Universal Module Definition (UMD) and ES Module (ESM) formats, with minified versions for production use [config/webpack.dist.config.js:23-29](). Production builds utilize `TerserPlugin` for minification and `DefinePlugin` to set flags like `WEBGL_DEBUG` to `false` [config/webpack.dist.config.js:36-49]().

For development, a watch script automatically copies the built Phaser files to the examples directory, facilitating rapid iteration [config/webpack.config.js:43-51](). Additionally, the `scripts/bundle-shaders.js` utility parses GLSL files from the source directory and converts them into JavaScript modules that can be included in the final bundles [scripts/bundle-shaders.js:3-30]().

For details, see [Build System & Distribution](#12.1).

### Build Pipeline and Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        Dev["Development Build"]
        Prod["Production Bundles"]
        Shaders["Shader Processing"]
    end

    subgraph "Code Entity Space"
        WPC["config/webpack.config.js"]
        WPD["config/webpack.dist.config.js"]
        SBS["scripts/bundle-shaders.js"]
        CTEW["scripts/copy-to-examples-watch.js"]
        
        UMD["phaser-umd"]
        ESM["phaser-esm"]
    end

    Dev -- "defined in" --> WPC
    Prod -- "defined in" --> WPD
    Shaders -- "handled by" --> SBS
    
    WPC -- "triggers" --> CTEW
    WPD -- "generates" --> UMD
    WPD -- "generates" --> ESM
```
Sources:
- [config/webpack.config.js:13-15]()
- [config/webpack.dist.config.js:9-10]()
- [config/webpack.dist.config.js:69-70]()
- [scripts/bundle-shaders.js:3-4]()

## TypeScript Definitions

Phaser generates its TypeScript definition files (`.d.ts`) from JSDoc comments within the JavaScript source code. This process is handled by a custom tool named `tsgen`. The `tsgen` tool parses the JSDoc output and converts it into `dts-dom` objects, which are then emitted as TypeScript declarations.

The `Parser` class in `tsgen` is responsible for iterating through doclets (JSDoc parsed entities) and creating corresponding TypeScript declarations such as namespaces, classes, interfaces (for mixins), members, functions, and typedefs. This ensures that Phaser's extensive API is accurately represented in the TypeScript type definitions, providing developers with strong typing and autocompletion benefits. The generated definitions are output to `types/phaser.d.ts`.

For details, see [TypeScript Definitions](#12.2).

## Testing

Phaser's testing infrastructure is built around Vitest and a JSDOM environment. This setup allows for efficient unit and integration testing of the codebase. The tests cover various aspects of the engine, from core functionalities to specific game objects and systems.

There are two main patterns for testing: direct `require` of modules for isolated unit tests, and a more comprehensive approach involving a real Phaser `Game` instance via a `helper.js` utility for tests that require a full game environment. The testing setup also includes mocks for browser APIs like Canvas and WebGL to enable headless testing. Adherence to code style conventions is enforced by ESLint, using the configuration defined in `.eslintrc.json` [.eslintrc.json:1-102]().

For details, see [Testing](#12.3).

## Contribution Guidelines

Phaser encourages community contributions, which can range from bug fixes and documentation improvements to new features. The project maintains a clear set of guidelines in `.github/CONTRIBUTING.md` to ensure a smooth process.

Key aspects of contributing include:
*   **Reporting Issues**: Use GitHub Issues for bug reports, providing isolated and reproducible test cases, and live examples [.github/CONTRIBUTING.md:9-19]().
*   **Support Forum**: For general support or questions, the Phaser Support Forum is recommended [.github/CONTRIBUTING.md:21-23]().
*   **Making Changes**: Contributors are expected to check out both the Phaser and Phaser 3 Examples repositories at the same directory level, install dependencies using `npm install`, and use `webpack` to build the project [.github/CONTRIBUTING.md:40-59]().
*   **Code Style**: Adherence to the project's ESLint and EditorConfig settings is mandatory. Phaser uses 4 spaces for tabs and strict equality `===` [.github/CONTRIBUTING.md:75-86](). Pull Requests that primarily change coding style will be closed [.github/CONTRIBUTING.md:61-69]().

### Contribution Workflow and Standards

```mermaid
graph LR
    subgraph "Standards & Rules"
        LINT[".eslintrc.json"]
        STYLE[".editorconfig"]
    end

    subgraph "Process Entities"
        ISSUE[".github/ISSUE_TEMPLATE/bug_report.md"]
        PR[".github/PULL_REQUEST_TEMPLATE.md"]
        CONTRIB[".github/CONTRIBUTING.md"]
    end

    CONTRIB -- "enforces" --> LINT
    CONTRIB -- "references" --> ISSUE
    CONTRIB -- "guides" --> PR
```

For more information, refer to the official [.github/CONTRIBUTING.md]() file.

Sources:
- [.github/CONTRIBUTING.md:9-19]()
- [.github/CONTRIBUTING.md:21-23]()
- [.github/CONTRIBUTING.md:40-59]()
- [.github/CONTRIBUTING.md:75-86]()
- [.eslintrc.json:21-41]()

---

# Page: Build System & Distribution

# Build System & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .npmignore
- config/webpack-nospector.config.js
- config/webpack.config.js
- config/webpack.dist.config.js
- dist/phaser-arcade-physics.js
- dist/phaser-arcade-physics.min.js
- dist/phaser.esm.js
- dist/phaser.esm.min.js
- dist/phaser.js
- dist/phaser.min.js
- scripts/bundle-shaders.js
- scripts/copy-esm-to-examples-watch.js
- scripts/copy-to-examples-watch.js
- scripts/copy-to-examples.js
- src/phaser-arcade-physics.js
- src/phaser-core.js
- src/phaser-esm.js
- src/phaser-no-physics.js
- src/phaser.js
- types/phaser.d.ts

</details>



This page details how the Phaser game engine is built and distributed. It covers the various Webpack configurations used for different build targets, the entry points for the main Phaser bundles, the shader bundling process, and the scripts responsible for copying built files to the examples directory.

## Webpack Configurations

Phaser uses Webpack to bundle its source code into distributable files. There are several Webpack configuration files, each tailored for a specific build scenario.

### Standard Development Build

The standard development build is configured in `config/webpack.config.js` [config/webpack.config.js:1-56](). This configuration is used during development and includes source maps for easier debugging.

Key features:
*   **Mode**: `development` [config/webpack.config.js:9]()
*   **Context**: `src/` directory [config/webpack.config.js:11]()
*   **Entry Point**: `phaser.js` [config/webpack.config.js:14]()
*   **Output**: Bundles to the `build/` directory [config/webpack.config.js:20]() with `[name].js` filename [config/webpack.config.js:25]().
*   **Library Type**: `umd` (Universal Module Definition) [config/webpack.config.js:28-29](), making it compatible with various module systems and available as a browser global.
*   **Source Maps**: Generates detailed source maps (`source-map`) [config/webpack.config.js:17, config/webpack.config.js:54]() for debugging.
*   **DefinePlugin**: Sets global constants like `CANVAS_RENDERER`, `WEBGL_RENDERER`, `WEBGL_DEBUG`, and `FEATURE_SOUND` to `true` [config/webpack.config.js:36-40]().
*   **AfterEmitPlugin**: Executes `scripts/copy-to-examples-watch.js` [config/webpack.config.js:45]() after each build to update the examples.

Sources: `config/webpack.config.js`, `dist/phaser.js`

### Distribution Builds

The distribution builds are configured in `config/webpack.dist.config.js`. This file defines multiple build targets for different distribution needs, including minified and unminified versions, and a version without the Arcade Physics system.

Key features:
*   **Multiple Entries**: Defines entry points for the full Phaser build (`phaser.js`), a build without Arcade Physics (`phaser-no-physics.js`), and a build with only Arcade Physics (`phaser-arcade-physics.js`).
*   **Output**: All distribution builds are placed in the `dist/` directory.
*   **Minification**: Includes configurations for minified versions (`.min.js`) using `TerserPlugin`.
*   **ESM Output**: Generates ES Module (ESM) versions (`.esm.js`, `.esm.min.js`) alongside UMD builds.
*   **DefinePlugin**: Similar to the development build, it sets feature flags.

Sources: `config/webpack.dist.config.js`

### No Spector.js Build

The `config/webpack-nospector.config.js` configuration is used to create a build of Phaser that excludes the Spector.js debugging tool. This is primarily for production or deployment environments where the debugging overhead is not desired.

Key features:
*   **Mode**: `production`
*   **Entry Point**: `phaser.js`
*   **Output**: Bundles to the `build/` directory.
*   **DefinePlugin**: Sets `WEBGL_DEBUG` to `false` to disable Spector.js integration.

Sources: `config/webpack-nospector.config.js`

### Webpack Configuration Flow
```mermaid
graph TD
    A["Start Build Process"] --> B{{"config/webpack.config.js"}};
    A --> C{{"config/webpack.dist.config.js"}};
    A --> D{{"config/webpack-nospector.config.js"}};

    B -- "Development Build" --> B1["Entry: src/phaser.js"];
    B1 -- "Output: build/phaser.js" --> B2["UMD Module"];
    B2 -- "Includes Source Maps" --> B3["DefinePlugin: WEBGL_DEBUG=true, FEATURE_SOUND=true, etc."];
    B3 -- "AfterEmitPlugin" --> B4["scripts/copy-to-examples-watch.js"];

    C -- "Distribution Builds" --> C1["Entry: src/phaser.js"];
    C1 --> C2["Entry: src/phaser-arcade-physics.js"];
    C1 --> C3["Entry: src/phaser-no-physics.js"];
    C1 -- "Output: dist/phaser.js, dist/phaser.min.js" --> C4["UMD & Minified UMD"];
    C1 -- "Output: dist/phaser.esm.js, dist/phaser.esm.min.js" --> C5["ESM & Minified ESM"];
    C2 -- "Output: dist/phaser-arcade-physics.js, dist/phaser-arcade-physics.min.js" --> C6["UMD & Minified UMD"];
    C3 -- "Output: dist/phaser-no-physics.js, dist/phaser-no-physics.min.js" --> C7["UMD & Minified UMD"];
    C4 & C5 & C6 & C7 -- "DefinePlugin: WEBGL_DEBUG=false, FEATURE_SOUND=true, etc." --> C8["TerserPlugin for minification"];

    D -- "No Spector Build" --> D1["Entry: src/phaser.js"];
    D1 -- "Output: build/phaser.js" --> D2["UMD Module"];
    D2 -- "DefinePlugin: WEBGL_DEBUG=false" --> D3["No Spector.js"];
```
Sources: `config/webpack.config.js`, `config/webpack.dist.config.js`, `config/webpack-nospector.config.js`

## Build Entry Points

Phaser provides several entry points to allow for different feature sets in the final bundle.

### `src/phaser.js`

This is the main entry point for the full Phaser build [src/phaser.js:24-60](). It includes all core Phaser features, including all physics systems (Arcade Physics and Matter.js). When built as a UMD bundle, it exposes the `Phaser` global object [src/phaser.js:84]().

Sources: `src/phaser.js`, `types/phaser.d.ts`

### `src/phaser-arcade-physics.js`

This entry point creates a build of Phaser that includes Arcade Physics but *excludes* Matter.js [src/phaser-arcade-physics.js:13-15](). This is useful for projects that only require the simpler Arcade Physics system, resulting in a smaller bundle size.

Sources: `src/phaser-arcade-physics.js`

### `src/phaser-no-physics.js`

This entry point creates a build of Phaser that *excludes both* Arcade Physics and Matter.js. This is the smallest possible Phaser build, suitable for projects that do not require any physics simulation.

Sources: `src/phaser-no-physics.js`

### `src/phaser-core.js`

This entry point is an alternative for a "Core build only" [src/phaser-core.js:13-15](). It includes a minimal set of Phaser features, primarily focusing on rendering, game objects, and basic input, without many of the higher-level systems like `Curves` [src/phaser-core.js:17-104]().

Sources: `src/phaser-core.js`

### `src/phaser-esm.js`

This entry point is specifically for generating the ES Module (ESM) build of Phaser. It allows for the export of the `Phaser` object for modern JavaScript environments, as seen in the final distributed ESM bundles [dist/phaser.esm.js:1-2]().

Sources: `src/phaser-esm.js`, `dist/phaser.esm.js`

## Shader Bundler Script

The `scripts/bundle-shaders.js` script is responsible for bundling GLSL shader files into a single JavaScript file. This script is executed as part of the build process.

The script performs the following steps:
1.  Reads all `.glsl` files from the `src/renderer/webgl/shaders/` directory.
2.  For each shader, it extracts the filename (without extension) and its content.
3.  It then generates a JavaScript file (`src/renderer/webgl/shaders/Bundle.js`) that exports an object where keys are shader names and values are the shader source code strings. This allows shaders to be imported and used directly in the Phaser codebase.

Sources: `scripts/bundle-shaders.js`

## Distribution Bundles

The `dist/` directory contains the final distributable bundles of Phaser.

### UMD Bundles

*   `phaser.js` [dist/phaser.js:1-10](): The full, unminified UMD build of Phaser.
*   `phaser.min.js` [dist/phaser.min.js:1](): The full, minified UMD build of Phaser.
*   `phaser-arcade-physics.js` [dist/phaser-arcade-physics.js:1-10](): The unminified UMD build including Arcade Physics, excluding Matter.js.
*   `phaser-arcade-physics.min.js` [dist/phaser-arcade-physics.min.js:1](): The minified UMD build including Arcade Physics, excluding Matter.js.

Sources: `dist/phaser.js`, `dist/phaser.min.js`, `dist/phaser-arcade-physics.js`, `dist/phaser-arcade-physics.min.js`

### ESM Bundles

*   `phaser.esm.js` [dist/phaser.esm.js:1-2](): The full, unminified ES Module build of Phaser.
*   `phaser.esm.min.js` [dist/phaser.esm.min.js:1](): The full, minified ES Module build of Phaser.

Sources: `dist/phaser.esm.js`, `dist/phaser.esm.min.js`

## Copy-to-Examples Scripts

Phaser includes scripts to automatically copy the built files to the `examples/` directory, facilitating testing and development of examples.

### `scripts/copy-to-examples.js`

This script performs a one-time copy of the built UMD Phaser files (`phaser.js`, `phaser.min.js`, `phaser-arcade-physics.js`, `phaser-arcade-physics.min.js`) from the `dist/` directory to the `examples/` directory. It also copies the `phaser.d.ts` TypeScript definition file.

Sources: `scripts/copy-to-examples.js`

### `scripts/copy-to-examples-watch.js`

This script is similar to `copy-to-examples.js` but is designed to be run in watch mode. It is triggered by the `AfterEmitPlugin` in `config/webpack.config.js` [config/webpack.config.js:43-51]() during development builds, ensuring that the examples always use the latest built version of Phaser.

Sources: `scripts/copy-to-examples-watch.js`, `config/webpack.config.js`

### `scripts/copy-esm-to-examples-watch.js`

This script specifically copies the ES Module builds (`phaser.esm.js`, `phaser.esm.min.js`) to the `examples/` directory. It is also intended for watch mode to keep ESM examples updated.

Sources: `scripts/copy-esm-to-examples-watch.js`

### Build and Distribution Process
```mermaid
graph TD
    A["Phaser Source Code (src/)"] --> B["scripts/bundle-shaders.js"];
    B --> C["src/renderer/webgl/shaders/Bundle.js"];

    C --> D1{{"config/webpack.config.js"}};
    C --> D2{{"config/webpack.dist.config.js"}};
    C --> D3{{"config/webpack-nospector.config.js"}};

    D1 -- "Development Build" --> E1["build/phaser.js (UMD, Source Maps, Debug)"];
    E1 -- "AfterEmitPlugin" --> F1["scripts/copy-to-examples-watch.js"];
    F1 --> G1["examples/phaser.js"];
    F1 --> G2["examples/phaser.min.js"];
    F1 --> G3["examples/phaser-arcade-physics.js"];
    F1 --> G4["examples/phaser-arcade-physics.min.js"];
    F1 --> G5["examples/phaser.d.ts"];

    D2 -- "Distribution Builds" --> E2["dist/phaser.js (UMD)"];
    D2 --> E3["dist/phaser.min.js (UMD, Minified)"];
    D2 --> E4["dist/phaser.esm.js (ESM)"];
    D2 --> E5["dist/phaser.esm.min.js (ESM, Minified)"];
    D2 --> E6["dist/phaser-arcade-physics.js (UMD)"];
    D2 --> E7["dist/phaser-arcade-physics.min.js (UMD, Minified)"];
    D2 --> E8["dist/phaser-no-physics.js (UMD)"];
    D2 --> E9["dist/phaser-no-physics.min.js (UMD, Minified)"];

    D3 -- "No Spector Build" --> E10["build/phaser.js (UMD, No Spector)"];

    E2 & E3 & E4 & E5 & E6 & E7 & E8 & E9 --> H["npm publish"];

    subgraph "Examples Sync"
        F1
        I["scripts/copy-to-examples.js"]
        J["scripts/copy-esm-to-examples-watch.js"]
        F1 & I & J --> G1 & G2 & G3 & G4 & G5 & G6["examples/phaser.esm.js"] & G7["examples/phaser.esm.min.js"];
    end
```
Sources: `scripts/bundle-shaders.js`, `config/webpack.config.js`, `config/webpack.dist.config.js`, `config/webpack-nospector.config.js`, `scripts/copy-to-examples.js`, `scripts/copy-to-examples-watch.js`, `scripts/copy-esm-to-examples-watch.js`, `.npmignore`

---

# Page: TypeScript Definitions

# TypeScript Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- dist/phaser-arcade-physics.js
- dist/phaser-arcade-physics.min.js
- dist/phaser.esm.js
- dist/phaser.esm.min.js
- dist/phaser.js
- dist/phaser.min.js
- scripts/tsgen/bin/Parser.js
- scripts/tsgen/bin/Parser.js.map
- scripts/tsgen/bin/publish.js
- scripts/tsgen/bin/publish.js.map
- scripts/tsgen/jsdoc-plugins/this.js
- scripts/tsgen/jsdoc-plugins/typedef.js
- scripts/tsgen/jsdoc-tsd.conf.json
- scripts/tsgen/src/Parser.ts
- scripts/tsgen/src/publish.ts
- scripts/tsgen/test/bin/game.js
- scripts/tsgen/test/bin/game.js.map
- scripts/tsgen/test/output.txt
- scripts/tsgen/test/src/game.ts
- scripts/tsgen/test/tsconfig.json
- scripts/tsgen/tsconfig.json
- types/phaser.d.ts

</details>



Phaser provides comprehensive TypeScript type definitions to enable type-safe development and enhance developer experience through autocompletion and error checking. These definitions are automatically generated from the JSDoc comments within the Phaser JavaScript codebase. This page details the process, tools, and key components involved in generating the `types/phaser.d.ts` file.

## Overview of the Generation Process

The TypeScript definition generation process in Phaser involves several steps:
1.  **JSDoc Parsing**: The JavaScript source files, annotated with JSDoc comments, are parsed by JSDoc.
2.  **Custom JSDoc Plugins**: Specific JSDoc plugins (`typedef.js`, `this.js`) are used to enhance the JSDoc output, particularly for handling custom type definitions and `this` contexts.
3.  **`tsgen` Tool**: A custom Node.js tool, `tsgen`, processes the JSDoc output. This tool consists primarily of `Parser.ts` and `publish.ts`.
4.  **`dts-dom` Library**: The `tsgen` tool uses the `dts-dom` library to programmatically construct TypeScript AST (Abstract Syntax Tree) objects.
5.  **Type Definition Emission**: The constructed `dts-dom` objects are then emitted as a `.d.ts` file.
6.  **Post-processing**: Minor text replacements are performed on the generated `.d.ts` file.

The primary output of this process is the `types/phaser.d.ts` file, which is then used by TypeScript projects.

Sources:
- [scripts/tsgen/src/Parser.ts:1-47]()
- [types/phaser.d.ts:1-2]()

## The `tsgen` Tool

The `tsgen` tool is a custom script designed to convert JSDoc output into TypeScript declaration files. It is executed via `npm run tsgen`.

### `publish.ts`

The `publish.ts` script is the entry point for the `tsgen` tool. It orchestrates the entire generation process.

```mermaid
graph TD
    A["Start npm run tsgen"] --> B["jsdoc-tsd.conf.json"];
    B --> C["JSDoc Parser"];
    C --> D["JSDoc JSON Output"];
    D --> E["publish.ts"];
    E --> F["Parser.ts"];
    F --> G["dts-dom AST Construction"];
    G --> H["Emit .d.ts String"];
    H --> I["Post-processing (object & replacement)"];
    I --> J["types/phaser.d.ts"];
```
Title: "TypeScript Definition Generation Flow"

Sources:
- [scripts/tsgen/jsdoc-tsd.conf.json:1-34]()
- [scripts/tsgen/src/Parser.ts:1-47]()
- [scripts/tsgen/src/publish.ts:1-14]()
- [types/phaser.d.ts:1-2]()

The `publish.ts` script performs the following key actions:
1.  **Loads JSDoc Data**: It reads the JSON output generated by JSDoc, which contains all parsed documentation.
2.  **Initializes Parser**: It instantiates the `Parser` class, passing the JSDoc data. [scripts/tsgen/src/publish.ts:10-10]()
3.  **Emits Definitions**: It calls the `emit()` method on the `Parser` instance to get the final TypeScript definition string. [scripts/tsgen/src/publish.ts:12-12]()
4.  **Writes to File**: The generated string is then written to `types/phaser.d.ts`. [scripts/tsgen/src/publish.ts:14-14]()

### `Parser.ts`

The `Parser.ts` class is the core component responsible for transforming JSDoc doclets into `dts-dom` objects. It is specifically designed to work with JSDoc 3.6.6 output. [scripts/tsgen/src/Parser.ts:4-6]()

The `Parser` class maintains three main collections:
-   `topLevel`: An array of `dom.TopLevelDeclaration` objects, representing declarations that will appear at the root of the `.d.ts` file. [scripts/tsgen/src/Parser.ts:12-12]()
-   `objects`: A map of `longname` to `dom.DeclarationBase` for classes, members, functions, etc. [scripts/tsgen/src/Parser.ts:13-13]()
-   `namespaces`: A map of `longname` to `dom.NamespaceDeclaration` for Phaser namespaces. [scripts/tsgen/src/Parser.ts:14-14]()

#### Constructor (`Parser(docs: any[])`)

The constructor initializes the parser and orchestrates the main parsing and resolution steps:
1.  **`parseObjects(docs)`**: Iterates through each JSDoc doclet and creates corresponding `dts-dom` objects. [scripts/tsgen/src/Parser.ts:23-23]()
2.  **`resolveObjects(docs)`**: Resolves references between objects (e.g., parent-child relationships, type references). [scripts/tsgen/src/Parser.ts:25-25]()
3.  **`resolveInheritance(docs)`**: Handles class inheritance, removing members inherited from parent classes to avoid duplication. [scripts/tsgen/src/Parser.ts:31-31]()
4.  **`resolveParents(docs)`**: Establishes parent-child relationships within the `dts-dom` structure. [scripts/tsgen/src/Parser.ts:33-33]()
5.  **Adds Global Declarations**:
    -   Adds an alias for `integer` to `number`. [scripts/tsgen/src/Parser.ts:39-39]()
    -   Creates a `declare module 'phaser'` block and exports `Phaser` within it. [scripts/tsgen/src/Parser.ts:42-46]()

#### `parseObjects(docs: any[])`

This method is central to the conversion. It iterates through each `doclet` (a parsed JSDoc comment) and determines its `kind` to create the appropriate `dts-dom` object.

Key logic within `parseObjects`:
-   **Component Mixin Handling**: Many Phaser components (e.g., `Phaser.GameObjects.Components.Alpha`) are explicitly marked as `mixin` kind. This ensures they are generated as TypeScript interfaces. [scripts/tsgen/src/Parser.ts:87-113]()
-   **Enum Forcing**: Certain Phaser constants (e.g., `Phaser.BlendModes`, `Phaser.Scale.ScaleModes`) are explicitly forced to be treated as enums (`doclet.isEnum = true`) to generate proper TypeScript enum declarations. [scripts/tsgen/src/Parser.ts:115-133]()
-   **Physics Component Mixins**: Physics components (Arcade, Impact, Matter) are also explicitly set as `mixin` kind. [scripts/tsgen/src/Parser.ts:135-138]()
-   **`dts-dom` Object Creation**: Based on the `doclet.kind`, it calls helper methods like `createNamespace`, `createClass`, `createInterface`, `createEnum`, `createMember`, `createFunction`, `createTypedef`, and `createEvent` to build the `dts-dom` representation. [scripts/tsgen/src/Parser.ts:146-176]()

#### `emit(): string`

This method serializes the constructed `dts-dom` objects into a single TypeScript declaration string. [scripts/tsgen/src/Parser.ts:49-73]()
-   It prepends a header comment and a reference to `matter.d.ts`. [scripts/tsgen/src/Parser.ts:57-57]()
-   It uses `dom.emit()` to convert each `dts-dom` object into its string representation. [scripts/tsgen/src/Parser.ts:59-61]()
-   A post-processing step replaces `object &` with `{ [key: string]: any } &` to handle specific type intersections. [scripts/tsgen/src/Parser.ts:70-70]()

Sources:
- [scripts/tsgen/src/Parser.ts:10-47]()
- [scripts/tsgen/src/Parser.ts:49-73]()
- [scripts/tsgen/src/Parser.ts:75-189]()

### JSDoc-to-TypeScript Conversion Logic

The `Parser.ts` contains detailed logic for mapping JSDoc constructs to TypeScript equivalents.

```mermaid
graph TD
    A["JSDoc Doclet"] --> B{"Doclet Kind?"};
    B -- "namespace" --> C["createNamespace"];
    B -- "class" --> D["createClass"];
    B -- "mixin" --> E["createInterface"];
    B -- "member (isEnum=true)" --> F["createEnum"];
    B -- "member / constant" --> G["createMember"];
    B -- "function" --> H["createFunction"];
    B -- "typedef" --> I["createTypedef"];
    B -- "event" --> J["createEvent"];
    C --> K["dom.NamespaceDeclaration"];
    D --> L["dom.ClassDeclaration"];
    E --> M["dom.InterfaceDeclaration"];
    F --> N["dom.EnumDeclaration"];
    G --> O["dom.PropertyDeclaration"];
    H --> P["dom.FunctionDeclaration"];
    I --> Q["dom.TypeAliasDeclaration"];
    J --> R["dom.TypeAliasDeclaration (listener)"];
    K & L & M & N & O & P & Q & R --> S["Parser.objects / Parser.namespaces"];
```
Title: "JSDoc Doclet to dts-dom Mapping"

Sources:
- [scripts/tsgen/src/Parser.ts:146-176]()

#### Type Conversion

The `Parser` includes a `convertType(type: string)` method that translates JSDoc type strings into `dom.Type` objects. This handles:
-   Primitive types (`string`, `number`, `boolean`, `any`, `void`, `null`, `undefined`).
-   Array types (e.g., `Array.<string>`, `string[]`).
-   Object types (`object`, `Object`).
-   Union types (e.g., `(string|number)`).
-   `integer` is mapped to `number`. [scripts/tsgen/src/Parser.ts:39-39]()

#### Handling Context and Metadata

The generation process relies on plugins to handle non-standard JSDoc behavior:
- **`jsdoc-plugins/this.js`**: Inferred `this` context within JSDoc comments is used to generate appropriate `this` types in function signatures.
- **`jsdoc-plugins/typedef.js`**: Extends JSDoc to better handle `@typedef` declarations, ensuring they are correctly parsed into `dom.TypeAliasDeclaration` objects. [scripts/tsgen/jsdoc-tsd.conf.json:21-21]()

Sources:
- [scripts/tsgen/jsdoc-plugins/this.js]()
- [scripts/tsgen/jsdoc-plugins/typedef.js]()

## `jsdoc-tsd.conf.json`

This configuration file guides the JSDoc parser.
-   **`source.include`**: Specifies the directories containing the JavaScript source files to be parsed (`../../src/`). [scripts/tsgen/jsdoc-tsd.conf.json:6-8]()
-   **`source.exclude`**: Lists files to be ignored, such as build outputs or polyfills. [scripts/tsgen/jsdoc-tsd.conf.json:9-16]()
-   **`plugins`**: Includes the custom JSDoc plugins (`./jsdoc-plugins/typedef`). [scripts/tsgen/jsdoc-tsd.conf.json:21-21]()
-   **`opts.destination`**: Sets the output directory to `../../types/`. [scripts/tsgen/jsdoc-tsd.conf.json:26-26]()
-   **`opts.template`**: Points to the `tsgen/bin/` directory, indicating that `publish.js` will be used as the JSDoc template. [scripts/tsgen/jsdoc-tsd.conf.json:24-24]()

Sources:
- [scripts/tsgen/jsdoc-tsd.conf.json:1-34]()

## Output: `types/phaser.d.ts`

The final output is the `types/phaser.d.ts` file.
-   It starts with a warning not to edit it directly. [types/phaser.d.ts:1-1]()
-   It includes a reference to `matter.d.ts` for Matter.js types. [types/phaser.d.ts:2-2]()
-   It contains global type aliases like `DataEachCallback` or `ContentLoadedCallback`. [types/phaser.d.ts:4-9]()
-   The entire Phaser API is encapsulated within a `declare namespace Phaser { ... }` block. [types/phaser.d.ts:33-33]()

Sources:
- [types/phaser.d.ts:1-33]()

## Testing the Definitions

The `scripts/tsgen/test/src/game.ts` file serves as a comprehensive test for the generated TypeScript definitions. It exercises as much of the Phaser API surface as possible. [scripts/tsgen/test/bin/game.js:19-22]()

| Test Component | Purpose |
| :--- | :--- |
| `BootScene` | Tests Scene lifecycle methods like `init`, `preload`, and `create`. [scripts/tsgen/test/bin/game.js:26-50]() |
| `Loader` | Exercises various file types (`image`, `atlas`, `audio`, `glsl`). [scripts/tsgen/test/bin/game.js:34-45]() |
| `Game Objects` | Validates types for `Image`, `Sprite`, `Text`, `Container`, and `Graphics`. [scripts/tsgen/test/bin/game.js:54-137]() |
| `Shapes` | Checks definitions for `Rectangle`, `Circle`, `Triangle`, `Star`, etc. [scripts/tsgen/test/bin/game.js:139-150]() |

Sources:
- [scripts/tsgen/test/bin/game.js:19-160]()
- [scripts/tsgen/test/src/game.ts]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .eslintignore
- .eslintrc.json
- .nvmrc
- CHANGELOG.md
- README.md
- package-lock.json
- package.json
- src/const.js
- src/core/Game.js

</details>



Phaser utilizes a modern testing infrastructure built on **Vitest** and **jsdom** to ensure engine stability across its diverse subsystems. The environment is configured to simulate a browser-like DOM, allowing for the testing of both logic-heavy utility functions and complex game-loop behaviors.

## Test Environment

The testing suite is powered by the following core components:

| Component | Role |
|-----------|------|
| **Vitest** | The primary test runner and assertion framework, replacing older Mocha/Chai setups [package.json:78-78](). |
| **jsdom** | Provides a headless browser environment, simulating `window`, `document`, and DOM events [package.json:70-70](). |
| **Canvas Mocks** | Since jsdom does not natively support WebGL or high-performance Canvas, mocks are utilized to prevent crashes during the boot process. |

The test scripts are defined in the root `package.json`:
* `npm run test`: Runs the full suite once using `vitest run` [package.json:44-44]().
* `npm run test:watch`: Runs Vitest in watch mode for active development [package.json:45-45]().

The environment is strictly controlled by the Node version specified in the project configuration [ .nvmrc:1-1 ]().

### Sources:
* [package.json:44-45]()
* [package.json:70-78]()
* [.nvmrc:1-1]()

---

## Testing Patterns

Phaser developers use two distinct patterns depending on the scope of the feature being tested.

### 1. Direct Require (Unit Testing)
This pattern is used for stateless utility functions, math libraries, or data structures. It involves importing the specific module and asserting against its output without starting a Phaser Game instance.

**Common targets:**
* `Phaser.Math` utilities and constants [src/const.js:151-151]().
* Geometry intersection tests.
* Data structures like `List` or `ProcessQueue`.

### 2. Real Phaser Game (Integration Testing)
For testing Scenes, Game Objects, or the Renderer, a real `Phaser.Game` instance is instantiated [src/core/Game.js:57-61](). This ensures that the lifecycle events (boot, preUpdate, update, postRender) are firing correctly.

To facilitate this, Phaser uses a `HEADLESS` renderer mode [src/const.js:73-83](). This mode avoids creating actual WebGL contexts while still maintaining the internal logic of the `TimeStep` and `SceneManager`.

### System Integration Flow
The following diagram illustrates how a test interacts with the Phaser `Game` instance during an integration test.

**Test Execution Flow**
```mermaid
graph TD
    subgraph "Test_Environment"
        T["Vitest_Runner"] -->|"init"| J["jsdom"]
        T -->|"mock"| C["Canvas/WebGL_Mocks"]
    end

    subgraph "Phaser_Engine"
        G["Phaser.Game"] -->|"config"| CF["Config_type_HEADLESS"]
        G -->|"boot"| SM["SceneManager"]
        G -->|"loop"| TS["TimeStep"]
    end

    T -->|"instantiate"| G
    TS -->|"step"| SM
    SM -->|"update"| SO["Scene_Objects"]
    T -->|"assert"| SO
```

### Sources:
* [src/core/Game.js:57-83]()
* [src/const.js:73-83]()
* [src/core/Game.js:28-28]()

---

## Mocks and Headless Rendering

Because the test environment lacks a GPU, Phaser provides a specific `HEADLESS` renderer constant. This constant is used in the `GameConfig` to signal that the engine should not attempt to initialize `WebGLRenderer` or `CanvasRenderer` [src/const.js:73-83]().

* **CanvasPool**: In a testing environment, the `CanvasPool` provides mocked canvas elements to systems that require them for measurement (like `Text` or `BitmapText`) [src/core/Game.js:10-10]().
* **WebGL Mocks**: The global `WEBGL_RENDERER` and `CANVAS_RENDERER` flags are handled via ESLint globals and Vitest defines to prevent the inclusion of heavy rendering code where unnecessary [.eslintrc.json:14-17]().

### Sources:
* [src/const.js:73-83]()
* [src/core/Game.js:10-10]()
* [.eslintrc.json:14-17]()

---

## Code Style and Conventions

Tests must adhere to the project's strict ESLint configuration to ensure consistency. Phaser 4 maintains an **ES5-compatible** core for maximum browser compatibility, which is enforced during testing and linting [.eslintrc.json:21-41]().

### Key Constraints:
* **No Arrow Functions**: Standard `function` syntax must be used [.eslintrc.json:23-23]().
* **No Block Scoping**: Use `var` instead of `let/const` in engine-level code [.eslintrc.json:25-25]().
* **Brace Style**: Allman style (braces on new lines) is required [.eslintrc.json:65-65]().
* **Consistent This**: The identifier `_this` is used for context binding [.eslintrc.json:70-70]().
* **Switch Case Indentation**: Cases must be indented relative to the switch statement [.eslintrc.json:73-73]().

### Entity Mapping
The following diagram maps the linting rules to the specific code entities they affect within the test suite.

**Style Enforcement Mapping**
```mermaid
graph LR
    subgraph "ESLint_Rules_eslintrc.json"
        R1["es5/no-arrow-functions"]
        R2["brace-style_allman"]
        R3["consistent-this_this"]
    end

    subgraph "Code_Entities"
        E1["Test_Callback_Functions"]
        E2["Class/Function_Definitions"]
        E3["Context_Binding"]
    end

    R1 -.->|"Enforces"| E1
    R2 -.->|"Formats"| E2
    R3 -.->|"Standardizes"| E3
```

### Sources:
* [.eslintrc.json:23-26]()
* [.eslintrc.json:65-70]()
* [.eslintrc.json:73-73]()
* [package.json:35-36]()

---

## What Not to Test

To maintain a performant CI/CD pipeline, the following should generally be avoided in the main test suite:

1.  **Actual GPU Output**: Do not test pixel-perfect rendering results; these are handled via visual regression tools outside of the main Vitest suite. Phaser 4's new Render Node architecture is designed for performance, and functional tests should focus on the node graph logic rather than the final fragment shader output [README.md:94-97]().
2.  **External Assets**: Tests should use generated data or internal managers (e.g., `TextureManager`) rather than loading external PNG/JSON files to avoid network dependency [src/core/Game.js:171-171]().
3.  **Third-Party Libraries**: Physics engines like `Matter.js` have their own suites; Phaser tests should focus on the *integration* (the `MatterPhysics` plugin) rather than the internal math of the library itself [README.md:83-83]().

### Sources:
* [src/core/Game.js:171-171]()
* [README.md:83-83]()
* [README.md:94-97]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .nvmrc
- CHANGELOG.md
- README.md
- package-lock.json
- package.json
- src/cameras/2d/typedefs/CameraPaddingWrapper.js
- src/const.js
- src/core/Game.js
- src/filters/Barrel.js
- src/filters/Blur.js
- src/filters/Bokeh.js
- src/filters/ColorMatrix.js
- src/filters/CombineColorMatrix.js
- src/filters/Displacement.js
- src/filters/Glow.js
- src/filters/GradientMap.js
- src/filters/Mask.js
- src/filters/Shadow.js
- src/filters/Vignette.js
- src/filters/Wipe.js
- src/filters/index.js
- src/gameobjects/bitmaptext/BatchChar.js
- src/gameobjects/bitmaptext/dynamic/DynamicBitmapTextCanvasRenderer.js
- src/gameobjects/bitmaptext/static/BitmapTextCanvasRenderer.js
- src/gameobjects/blitter/BlitterCanvasRenderer.js
- src/gameobjects/components/FilterList.js
- src/gameobjects/graphics/GraphicsCanvasRenderer.js
- src/gameobjects/group/Group.js
- src/gameobjects/image/ImageCanvasRenderer.js
- src/gameobjects/index.js
- src/gameobjects/sprite/SpriteCanvasRenderer.js
- src/gameobjects/spritegpulayer/EasingEncoding.js
- src/gameobjects/spritegpulayer/EasingNaming.js
- src/gameobjects/spritegpulayer/SpriteGPULayer.js
- src/gameobjects/spritegpulayer/SpriteGPULayerCreator.js
- src/gameobjects/spritegpulayer/SpriteGPULayerFactory.js
- src/gameobjects/spritegpulayer/SpriteGPULayerRender.js
- src/gameobjects/spritegpulayer/SpriteGPULayerWebGLRenderer.js
- src/gameobjects/spritegpulayer/typedefs/Member.js
- src/gameobjects/spritegpulayer/typedefs/MemberAnimation.js
- src/gameobjects/spritegpulayer/typedefs/SetAnimation.js
- src/gameobjects/spritegpulayer/typedefs/SpriteGPULayerConfig.js
- src/gameobjects/spritegpulayer/typedefs/index.js
- src/gameobjects/tilesprite/TileSpriteCanvasRenderer.js
- src/loader/filetypes/typedefs/PackFileSection.js
- src/physics/arcade/ArcadePhysics.js
- src/physics/arcade/Body.js
- src/physics/arcade/Collider.js
- src/physics/arcade/Factory.js
- src/physics/arcade/GetCollidesWith.js
- src/physics/arcade/PhysicsGroup.js
- src/physics/arcade/SetCollisionObject.js
- src/physics/arcade/StaticBody.js
- src/physics/arcade/StaticPhysicsGroup.js
- src/physics/arcade/World.js
- src/physics/arcade/components/Collision.js
- src/physics/arcade/const.js
- src/physics/arcade/typedefs/PhysicsGroupConfig.js
- src/physics/arcade/typedefs/PhysicsGroupDefaults.js
- src/renderer/canvas/CanvasRenderer.js
- src/renderer/webgl/WebGLRenderer.js
- src/renderer/webgl/renderNodes/BatchHandlerQuadSingle.js
- src/renderer/webgl/renderNodes/BatchHandlerStrip.js
- src/renderer/webgl/renderNodes/BatchHandlerTileSprite.js
- src/renderer/webgl/renderNodes/RenderNodeManager.js
- src/renderer/webgl/renderNodes/filters/FilterGradientMap.js
- src/renderer/webgl/renderNodes/filters/FilterVignette.js
- src/renderer/webgl/renderNodes/index.js
- src/renderer/webgl/renderNodes/submitter/SubmitterSpriteGPULayer.js
- src/renderer/webgl/renderNodes/submitter/typedefs/SubmitterSpriteGPULayerConfig.js
- src/renderer/webgl/shaders/FilterGradientMap-frag.js
- src/renderer/webgl/shaders/FilterVignette-frag.js
- src/renderer/webgl/shaders/FilterWipe-frag.js
- src/renderer/webgl/shaders/SpriteGPULayer-vert.js
- src/renderer/webgl/shaders/index.js
- src/renderer/webgl/shaders/src/FilterGradientMap.frag
- src/renderer/webgl/shaders/src/FilterVignette.frag
- src/renderer/webgl/shaders/src/FilterWipe.frag
- src/renderer/webgl/shaders/src/SpriteGPULayer.vert
- src/scene/Scene.js
- src/scene/SceneManager.js
- src/scene/ScenePlugin.js
- src/scene/Settings.js
- src/scene/Systems.js
- src/scene/const.js
- src/scene/typedefs/SceneTransitionConfig.js
- src/scene/typedefs/SceneTransitionStartCallback.js
- src/scene/typedefs/SettingsConfig.js
- src/scene/typedefs/SettingsObject.js
- src/textures/parsers/PVRParser.js
- src/tweens/TweenManager.js
- src/tweens/builders/NumberTweenBuilder.js
- src/tweens/builders/StaggerBuilder.js
- src/tweens/builders/TweenBuilder.js
- src/tweens/builders/TweenChainBuilder.js
- src/tweens/index.js
- src/tweens/tween/BaseTween.js
- src/tweens/tween/BaseTweenData.js
- src/tweens/tween/ReservedProps.js
- src/tweens/tween/Tween.js
- src/tweens/tween/TweenChain.js
- src/tweens/tween/TweenData.js
- src/tweens/tween/TweenFrameData.js
- src/tweens/tween/const.js
- src/tweens/typedefs/StaggerConfig.js
- src/tweens/typedefs/TweenCallbackTypes.js
- src/tweens/typedefs/TweenDataConfig.js
- src/tweens/typedefs/TweenDataGenConfig.js
- src/tweens/typedefs/TweenFrameDataConfig.js
- src/tweens/typedefs/TweenOnPauseCallback.js
- src/tweens/typedefs/TweenOnResumeCallback.js
- src/tweens/typedefs/index.js

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Phaser 4 engine. It serves as a technical reference for onboarding engineers to understand the relationships between high-level concepts and their implementation in the source code.

## Core System Terms

### Game Instance
The central controller of the Phaser engine. It manages the boot process, global systems (textures, animations, input), and the main game loop [src/core/Game.js:38-45](). It acts as the owner for the renderer and the Scene Manager [src/core/Game.js:82-171]().

### Scene
A discrete state of the game (e.g., Main Menu, Level 1). Each Scene has its own systems, display list, and update list, managed by the `SceneManager` [src/core/Game.js:25-25](). Scenes contain a `Systems` object (`sys`) which manages the lifecycle and plugins for that specific state [src/scene/SceneManager.js:227-231]().

### Game Object
The base class for all entities that can be placed within a Scene [src/physics/arcade/Body.js:35-36](). Examples include `Sprite`, `Image`, and `Container`. Game Objects are typically created via factories like `GameObjectFactory` [src/tweens/tween/Tween.js:11-11]().

### Data Manager
A key-value storage system available globally (`registry`) or per Scene, allowing for data sharing and event emission [src/core/Game.js:185-193]().

**Sources:** [src/core/Game.js:38-193](), [src/scene/SceneManager.js:227-231]()

---

## Rendering Jargon

### Render Node
A fundamental unit in Phaser 4's new rendering architecture. Each node handles a specific rendering task, such as batching quads or managing camera transforms. The `RenderNodeManager` orchestrates these nodes [src/renderer/webgl/WebGLRenderer.js:147-154]().

### Wrapper
A Phaser-specific abstraction around raw WebGL objects (e.g., `WebGLBufferWrapper`, `WebGLTextureWrapper`). Wrappers store metadata and allow Phaser to gracefully handle WebGL context loss and restoration by recreating the WebGL state [src/renderer/webgl/WebGLRenderer.js:54-65]().

### SpriteGPULayer
A high-performance rendering layer introduced in Phaser 4. It handles massive numbers of sprites (up to a million) by storing member data in static GPU buffers, reducing vertex upload costs [README.md:106-110]().

### Unified Filter System
A system that combines v3's FX and Masks into a single pipeline. Filters can be applied to any Game Object or Camera, taking an input image and producing a processed output via shaders [README.md:98-102](). It replaces the restricted v3 mask system with a more flexible `FilterList` component [src/gameobjects/components/FilterList.js:1-10]().

### Drawing Context
An abstraction used by the WebGL renderer to manage the current drawing state, including viewport and scissor tests. These are often pooled via `DrawingContextPool` [src/renderer/webgl/WebGLRenderer.js:17-33]().

**Sources:** [src/renderer/webgl/WebGLRenderer.js:17-154](), [README.md:98-110]()

---

## Physics & Movement

### Arcade Physics
A lightweight, high-performance AABB (Axis-Aligned Bounding Box) physics system. It uses an RTree spatial index for fast broad-phase collision detection [src/physics/arcade/World.js:39-48]().

### Body
The physical representation of a Game Object in Arcade Physics.
*   **Dynamic Body**: A `Body` that can move, accelerate, and bounce [src/physics/arcade/Body.js:19-23]().
*   **Static Body**: A `StaticBody` that has a fixed position and does not move when collided with, optimized for environment geometry [src/physics/arcade/Body.js:25-25]().

### Tween
A system for interpolating the properties of one or more targets over time based on an easing function [src/tweens/tween/Tween.js:18-21](). Tweens are managed by the `TweenManager` and can manipulate any property that does not begin with an underscore [src/tweens/tween/Tween.js:23-33]().

**Sources:** [src/physics/arcade/World.js:39-48](), [src/physics/arcade/Body.js:19-25](), [src/tweens/tween/Tween.js:18-33]()

---

## Architecture Diagrams

### System Entity Mapping
The following diagram maps high-level game concepts to their primary code entities and files.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TheGameInstance"]
        B["VisualEntity"]
        C["PhysicsSimulation"]
        D["SceneLifecycle"]
    end

    subgraph "CodeEntitySpace"
        A1["Phaser.Game"]
        B1["Phaser.GameObjects.GameObject"]
        C1["Phaser.Physics.Arcade.World"]
        D1["Phaser.Scenes.Systems"]
        
        A2["src/core/Game.js"]
        B2["src/gameobjects/GameObject.js"]
        C2["src/physics/arcade/World.js"]
        D2["src/scene/Systems.js"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B1 --- B2
    C --- C1
    C1 --- C2
    D --- D1
    D1 --- D2
```
**Sources:** [src/core/Game.js:57-61](), [src/physics/arcade/World.js:59-65](), [src/scene/Systems.js:1-15]()

### WebGL Pipeline Architecture
Phaser 4 uses a node-based renderer. The diagram below illustrates the flow from the `WebGLRenderer` through its managers and nodes.

**WebGL Internal Flow**
```mermaid
graph LR
    subgraph "RendererCore"
        WGLR["WebGLRenderer"]
        RNM["RenderNodeManager"]
        SPF["ShaderProgramFactory"]
    end

    subgraph "StateWrappers"
        GW["WebGLGlobalWrapper"]
        TW["WebGLTextureWrapper"]
        BW["WebGLBufferWrapper"]
        VAO["WebGLVAOWrapper"]
    end

    subgraph "RenderNodes"
        CRN["cameraRenderNode"]
    end

    WGLR --> RNM
    WGLR --> GW
    WGLR --> SPF
    RNM --> CRN
    GW --> VAO
    WGLR --> TW
    WGLR --> BW
```
**Sources:** [src/renderer/webgl/WebGLRenderer.js:81-174](), [src/renderer/webgl/WebGLRenderer.js:22-29]()

---

## Abbreviations & Common Terms

| Term | Full Name | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **AABB** | Axis-Aligned Bounding Box | A non-rotated rectangle used for fast collision detection in Arcade Physics. | [src/physics/arcade/World.js:46-48]() |
| **VAO** | Vertex Array Object | A WebGL object that stores vertex attribute state, managed via `WebGLVAOWrapper`. | [src/renderer/webgl/WebGLRenderer.js:29-29]() |
| **JIT** | Just-In-Time | Phaser 4's rendering philosophy where nothing hits the GPU until it absolutely has to. | [README.md:96-97]() |
| **UMD** | Universal Module Definition | A build format used for browser `<script>` tag compatibility. | [package.json:13-13]() |
| **ESM** | ES Modules | Modern JavaScript module format used for `import/export`. | [package.json:14-14]() |
| **FBO** | Frame Buffer Object | An off-screen buffer used for rendering, managed via `WebGLFramebufferWrapper`. | [src/renderer/webgl/WebGLRenderer.js:28-28]() |

**Sources:** [src/renderer/webgl/WebGLRenderer.js:28-29](), [README.md:96-97](), [package.json:13-14]()