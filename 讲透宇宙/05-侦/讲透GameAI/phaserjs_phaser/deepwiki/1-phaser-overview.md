<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 1 Phaser Overview · fetched 2026-11-12 -->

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

