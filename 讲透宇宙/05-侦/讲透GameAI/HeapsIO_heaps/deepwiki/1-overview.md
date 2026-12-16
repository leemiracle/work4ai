<!-- source: DeepWiki mcp.deepwiki.com · repo HeapsIO/heaps · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- LICENSE
- README.md
- h3d/pass/Border.hx
- h3d/pass/Copy.hx
- h3d/pass/CubeCopy.hx
- h3d/pass/ScreenFx.hx
- h3d/shader/AlphaMSDF.hx
- h3d/shader/MinMaxShader.hx
- h3d/shader/ScreenShader.hx
- haxelib.json
- hxd/App.hx
- hxd/Cursor.hx
- hxd/DropFileEvent.hx
- hxd/Key.hx
- hxd/System.hl.hx
- hxd/System.js.hx
- hxd/Window.hl.hx
- hxd/Window.hx
- hxd/Window.js.hx
- samples/Cursor.hx

</details>



Heaps is a high-performance cross-platform game engine written in Haxe that provides a comprehensive solution for both 2D and 3D game development. This document provides a high-level overview of the Heaps engine architecture, its core components, and how they interact to create a cohesive graphics rendering system.

The Heaps engine is designed with flexibility and performance in mind, leveraging modern GPUs across desktop, mobile, and consoles [README.md:9-15](). It supports HTML5 (WebGL), Mobile (iOS/Android), Desktop (OpenGL/DirectX), and major consoles [README.md:11-16]().

## Engine Architecture

The Heaps engine implements a layered architecture where `h3d.Engine` orchestrates rendering through platform-specific `Driver` implementations. The `hxd.App` class serves as the standard entry point, providing automated setup for both 2D and 3D scenes [hxd/App.hx:13-34]().

**High-Level Architecture**

```mermaid
graph TB
    App["hxd.App"] --> Engine["h3d.Engine"]
    App --> s2d["s2d: h2d.Scene"]
    App --> s3d["s3d: h3d.scene.Scene"]
    App --> sevents["sevents: hxd.SceneEvents"]
    
    subgraph "Core Orchestration"
        Engine --> mainLoop["hxd.System.mainLoop()"]
        mainLoop --> present["driver.present()"]
    end
    
    subgraph "Platform Layer"
        System["hxd.System"] --> Window["hxd.Window"]
        Window --> SDL["sdl.Window (hlsdl)"]
        Window --> DX["dx.Window (hldx)"]
        Window --> JS["js.html.CanvasElement (js)"]
    end
    
    subgraph "Scene Systems"
        s2d --> Render2D["h2d.Scene.render()"]
        s3d --> Render3D["h3d.scene.Scene.render()"]
    end
```
Sources: [hxd/App.hx:13-51](), [hxd/System.hl.hx:69-95](), [hxd/Window.hl.hx:102-131](), [hxd/Window.js.hx:92-186]().

### Core Application Lifecycle

A typical Heaps application starts via `hxd.System.start()`, which initializes the windowing system and begins the main loop [hxd/System.hl.hx:113-132](). The `hxd.App` class manages the high-level frame flow:
1.  **Update Phase**: `hxd.Timer.update()` followed by `update(dt)` for game logic [hxd/App.hx:196-199]().
2.  **Event Phase**: `hxd.SceneEvents.checkEvents()` processes input [hxd/App.hx:197]().
3.  **Render Phase**: `h3d.Engine.render(this)` triggers the drawing of 3D and then 2D scenes [hxd/App.hx:127-130]().

**Main Loop Execution**

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `hxd.System` | Platform event processing (SDL/DX/JS) and frame presentation. | [hxd/System.hl.hx:69-95]() |
| `hxd.Window` | Manages native window handles, resize events, and mouse modes. | [hxd/Window.hl.hx:40-131]() |
| `hxd.Timer` | Calculates delta time (`dt`) and tracks frame counts. | [hxd/App.hx:196-201]() |
| `h3d.Engine` | Low-level GPU state management and draw call orchestration. | [hxd/App.hx:204]() |

Sources: [hxd/System.hl.hx:69-95](), [hxd/App.hx:195-205]().

## Scene Management

Scene management is split between `h2d.Scene` (2D) and `h3d.scene.Scene` (3D). The `hxd.App` class initializes both by default, allowing for hybrid 2D/3D applications [hxd/App.hx:145-146]().

### 2D and 3D Interaction

The `hxd.SceneEvents` class acts as a bridge for input, dispatching events to both 2D and 3D hierarchies [hxd/App.hx:148-150]().

```mermaid
classDiagram
    class App {
        +engine: h3d.Engine
        +s2d: h2d.Scene
        +s3d: h3d.scene.Scene
        +sevents: hxd.SceneEvents
        +init()
        +update(dt: Float)
    }
    class SceneEvents {
        +addScene(scene)
        +checkEvents()
    }
    class Engine {
        +driver: Driver
        +render(drawable: IDrawable)
    }
    App --> SceneEvents
    App --> Engine
    SceneEvents ..> s2d
    SceneEvents ..> s3d
```
Sources: [hxd/App.hx:13-34](), [hxd/App.hx:136-160]().

## Input and Windowing System

Heaps abstracts user input through `hxd.Key` and `hxd.Window`. The windowing system is platform-specific, handling everything from cursor management to drag-and-drop [hxd/Window.hl.hx:206-231]().

### Key Entities in Input Space

*   **`hxd.Window`**: The primary interface for window properties (width, height, title) and mouse modes (Absolute, Relative) [hxd/Window.hl.hx:40-72]().
*   **`hxd.Key`**: Provides standardized key codes and mouse button constants [hxd/Key.hx:7-162]().
*   **`hxd.System`**: Handles the low-level loop initialization and platform-specific cursor setting [hxd/System.js.hx:86-118]().

**Window Event Flow**

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Sys as hxd.System
    participant Win as hxd.Window
    participant App as hxd.App

    OS->>Sys: processEvents()
    Sys->>Win: dispatchEvent(e)
    Win->>Win: eventTargets(e)
    Win->>App: sevents.checkEvents()
```
Sources: [hxd/System.hl.hx:71-77](), [hxd/Window.hl.hx:152-155](), [hxd/App.hx:197]().

## Post-Processing and Screen Effects

Heaps provides a specialized system for full-screen effects via `h3d.pass.ScreenFx`. This allows for efficient implementation of shaders that operate on the entire screen or specific textures [h3d/pass/ScreenFx.hx:3-18]().

### Screen Effect Entities

*   **`h3d.pass.ScreenFx`**: A helper class that manages a `ScreenShader`, a `Pass`, and a `Primitive` (usually a `Plane2D`) to render a shader across a target [h3d/pass/ScreenFx.hx:3-9]().
*   **`h3d.pass.Copy`**: A high-performance utility for copying textures using the GPU, utilizing `ScreenFx` internally if hardware-accelerated copy is unavailable [h3d/pass/Copy.hx:115-127]().
*   **`h3d.shader.ScreenShader`**: The base class for shaders intended for use with `ScreenFx` [h3d/pass/ScreenFx.hx:3]().

**ScreenFx Execution Flow**
1.  **Select Material**: `engine.selectMaterial(pass)` sets the blend and depth states [h3d/pass/ScreenFx.hx:54]().
2.  **Select Shader**: `engine.selectShader(rts)` activates the linked HXSL shader [h3d/pass/ScreenFx.hx:55]().
3.  **Upload Buffers**: `engine.uploadShaderBuffers` sends parameters and globals to the GPU [h3d/pass/ScreenFx.hx:60]().
4.  **Draw**: `primitive.render(engine)` draws the quad [h3d/pass/ScreenFx.hx:62]().

Sources: [h3d/pass/ScreenFx.hx:41-65](), [h3d/pass/Copy.hx:81-127]().

## Roadmap for Codebase Navigation

To understand the Heaps codebase, engineers should follow this path:

1.  **`hxd.App`**: Understand how the engine is initialized and how the main loop is structured [hxd/App.hx]().
2.  **`hxd.System` / `hxd.Window`**: Explore platform-specific implementations (HashLink vs JS) for windowing and event dispatching [hxd/System.hl.hx](), [hxd/Window.js.hx]().
3.  **`h3d.Engine`**: Study the core rendering orchestration and how it interacts with `h3d.impl.Driver` (not provided in this snippet but referenced).
4.  **`h2d` and `h3d.scene`**: Dive into the 2D and 3D scene graphs to see how objects are synchronized and rendered [hxd/App.hx:127-130]().
5.  **`hxsl`**: Learn the shader language pipeline that powers all materials in the engine.

Sources: [hxd/App.hx](), [hxd/System.hl.hx](), [hxd/Window.hl.hx](), [h3d/pass/ScreenFx.hx]().

---

