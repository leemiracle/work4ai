<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 2 Core Architecture · fetched 2026-11-12 -->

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

