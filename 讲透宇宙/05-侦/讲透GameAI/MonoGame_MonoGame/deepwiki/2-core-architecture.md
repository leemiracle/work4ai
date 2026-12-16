<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- MonoGame.Framework/FrameworkDispatcher.cs
- MonoGame.Framework/Game.cs
- MonoGame.Framework/GamePlatform.cs
- MonoGame.Framework/GameWindow.cs
- MonoGame.Framework/Graphics/GraphicsDevice.cs
- MonoGame.Framework/Graphics/PresentationParameters.cs
- MonoGame.Framework/GraphicsDeviceManager.cs
- MonoGame.Framework/MonoGame.Framework.Android.csproj
- MonoGame.Framework/MonoGame.Framework.iOS.csproj
- MonoGame.Framework/Platform/Native/Media.Interop.cs
- MonoGame.Framework/Platform/Native/MediaPlayer.Native.cs
- MonoGame.Framework/Platform/Native/Song.Native.cs
- Tests/Framework/Audio/AudioTestFixtureBase.cs
- native/monogame/common/MGM.cpp
- native/monogame/include/api_MGM.h
- native/monogame/include/api_enums.h

</details>



The Core Architecture of MonoGame provides the foundational framework that ties together all systems required to create and run games across multiple desktop, mobile, and console platforms. This document explains the central components, their relationships, and the high-level control flow centered around the `Microsoft.Xna.Framework.Game` class [MonoGame.Framework/Game.cs:16-21]().

For detailed technical specifications and deeper dives into specific subsystems, refer to the child pages:
- [Platform Abstraction Layer](#2.1) — Covers `GamePlatform`, `GameWindow`, platform-specific partial files (`.OpenGL`, `.DirectX`, `.Native`, `.SDL`), threading models, and `FrameworkDispatcher`.
- [Utilities and Resource Management](#2.2) — Covers `GraphicsResource` lifecycle, `FileHelpers`, `ReflectionHelpers`, hashing utilities, byte buffer pools, compression (LZ4/LZX), and `TitleContainer`.
- [Storage and Device Sensors](#2.3) — Covers save-game APIs (`StorageDevice`, `StorageContainer`, `StorageStream`) and hardware sensors (`Accelerometer`, `Compass`).

---

## Overview and Control Flow

MonoGame's execution model is orchestrated by the `Game` class [MonoGame.Framework/Game.cs:16-21](), which initializes the game window, sets up the graphics subsystem, manages the game loop, and coordinates updates and rendering. 

### Diagram: Architecture Code Entity Mapping
The following diagram bridges natural language concepts to concrete classes and interfaces defined within `MonoGame.Framework`:

```mermaid
classDiagram
    class Game {
        -GameComponentCollection _components
        -GameServiceContainer _services
        -ContentManager _content
        ~GamePlatform Platform
        +Update(GameTime gameTime)
        +Draw(GameTime gameTime)
        +Run()
    }
    
    class GamePlatform {
        <<abstract>>
        +GameWindow Window
        +bool IsActive
        +RunLoop()
        +BeforeUpdate(GameTime gameTime)
        +BeforeDraw(GameTime gameTime)
    }
    
    class GameComponentCollection {
        +Add(IGameComponent component)
        +Remove(IGameComponent component)
    }
    
    class GameServiceContainer {
        +AddService(Type type, object provider)
        +GetService(Type type)
    }
    
    class GraphicsDeviceManager {
        +GraphicsDevice GraphicsDevice
        +BeginDraw()
        +EndDraw()
        +ApplyChanges()
    }
    
    class ContentManager {
        +Load~T~(string assetName)
        +Unload()
    }

    Game "1" *-- "1" GamePlatform : "Instantiates via PlatformCreate"
    Game "1" *-- "1" GameComponentCollection : "Manages"
    Game "1" *-- "1" GameServiceContainer : "Hosts"
    Game "1" *-- "1" ContentManager : "Owns"
    Game "1" --> "1" GraphicsDeviceManager : "Uses IGraphicsDeviceManager"
```
Sources: [MonoGame.Framework/Game.cs:16-84](), [MonoGame.Framework/GamePlatform.cs:13-101](), [MonoGame.Framework/GraphicsDeviceManager.cs:14-97]()

---

## Game Loop and Timing

The game loop governs how ticks, updates, and renders are interleaved. MonoGame supports both fixed and variable time steps via `Game.TargetElapsedTime` and `Game.IsFixedTimeStep` [MonoGame.Framework/Game.cs:49-51]().

### Diagram: Main Game Loop Execution Flow
```mermaid
flowchart TD
    Start["Game.Run()"] --> Init["Platform.BeforeRun()\nInitialize Systems"]
    Init --> TickLoop{"Is Game Running?"}
    
    TickLoop -->|"Yes"| PollEvents["Platform Event Processing\n(Input, Window, Lifecycle)"]
    PollEvents --> CheckStep{"IsFixedTimeStep?"}
    
    CheckStep -->|"True"| Accumulate["Accumulate Elapsed Time"]
    Accumulate --> CheckTime{"Accumulated >= TargetElapsedTime?"}
    CheckTime -->|"Yes"| DoUpdate["Game.Update(GameTime)\nUpdate Game Components"]
    DoUpdate --> ReduceAccum["Decrement Accumulated Time"]
    ReduceAccum --> CheckTime
    CheckTime -->|"No"| DoDraw["Game.Draw(GameTime)\nDrawableGameComponents.Draw()"]
    
    CheckStep -->|"False"| DoVarUpdate["Game.Update(GameTime)\n(Variable DeltaTime)"]
    DoVarUpdate --> DoDraw
    
    DoDraw --> Present["GraphicsDevice.Present()"]
    Present --> TickLoop
    
    TickLoop -->|"No (Exit)"| Shutdown["UnloadContent() & Dispose()"]
```
Sources: [MonoGame.Framework/Game.cs:62-84](), [MonoGame.Framework/GamePlatform.cs:142-192]()

---

## Component and Service Systems

MonoGame provides a modular component architecture allowing game features to be isolated into reusable classes.

- **`IGameComponent` / `GameComponent`**: Base units providing lifecycle methods like `Initialize()` and `Update(GameTime)` [MonoGame.Framework/Game.cs:884-911]().
- **`IDrawable` / `DrawableGameComponent`**: Extends `GameComponent` to participate in rendering passes (`Draw(GameTime)`) with controlled `DrawOrder` sorting [MonoGame.Framework/Game.cs:912-921]().
- **`GameServiceContainer`**: Acts as a service registry accessible via `Game.Services`, allowing decoupled access to singletons such as `IGraphicsDeviceManager` and `GamePlatform` [MonoGame.Framework/Game.cs:69-76]().

Sources: [MonoGame.Framework/Game.cs:22-44](), [MonoGame.Framework/Game.cs:69-84]()

---

## Platform Abstraction Layer

MonoGame targets multiple operating systems and graphics APIs by abstracting platform-specific windowing, input dispatch, and event loops behind `GamePlatform` and `GameWindow`. 

- **Partial Classes & Platform Files**: Platform implementations leverage conditional compilation and file naming conventions (such as `.OpenGL.cs`, `.DirectX.cs`, `.Native.cs`, and `.SDL.cs`) to compile only the necessary backends.
- **`FrameworkDispatcher`**: Handles background asynchronous tasks, including audio updates (`DynamicSoundEffectInstanceManager`, `SoundEffectInstancePool`) and microphone polling [MonoGame.Framework/FrameworkDispatcher.cs:20-51]().

For detailed implementation patterns, compilation symbols, and backend bindings, see [Platform Abstraction Layer](#2.1).

Sources: [MonoGame.Framework/GamePlatform.cs:13-101](), [MonoGame.Framework/FrameworkDispatcher.cs:20-51]()

---

## Utilities and Resource Management

MonoGame includes an internal utility layer designed for asset loading constraints, low-level memory handling, and resource tracking:

- **`GraphicsResource` Lifetime**: Manages GPU resource handles and handles device reset/loss events.
- **Reflection and IO**: `ReflectionHelpers` and `FileHelpers` streamline safe type inspection and cross-platform path resolution.
- **Buffers and Compression**: Custom byte buffer pooling and built-in LZ4/LZX stream decompression optimize asset streaming.
- **`TitleContainer`**: Provides read-only file stream access to packaged assets inside application installation directories.

For complete coverage of these utilities and memory management patterns, see [Utilities and Resource Management](#2.2).

Sources: [MonoGame.Framework/Graphics/GraphicsDevice.cs:150-160]()

---

## Storage and Device Sensors

For persistent state and physical device integration, MonoGame provides standardized cross-platform interfaces:

- **Storage APIs**: `StorageDevice`, `StorageContainer`, and `StorageStream` offer safe, sandboxed container access for game saves.
- **Sensors**: `Accelerometer` and `Compass` classes capture device hardware motion and orientation telemetry on mobile platforms.

For detailed API usage and platform-specific sandboxing rules, see [Storage and Device Sensors](#2.3).

Sources: [MonoGame.Framework/MonoGame.Framework.iOS.csproj:50-52](), [MonoGame.Framework/MonoGame.Framework.Android.csproj:47-48]()

---

