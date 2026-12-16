<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 3 Scene System · fetched 2026-11-12 -->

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

