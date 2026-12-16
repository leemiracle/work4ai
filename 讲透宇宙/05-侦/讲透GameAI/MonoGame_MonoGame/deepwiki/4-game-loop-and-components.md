<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · page 4 Game Loop and Components · fetched 2026-11-12 -->

# Game Loop and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- MonoGame.Framework/DrawableGameComponent.cs
- MonoGame.Framework/Game.cs
- MonoGame.Framework/GameComponent.cs
- MonoGame.Framework/GameComponentCollectionEventArgs.cs
- MonoGame.Framework/GamePlatform.cs
- MonoGame.Framework/GameTime.cs
- MonoGame.Framework/GameWindow.cs
- MonoGame.Framework/Graphics/GraphicsDevice.cs
- MonoGame.Framework/Graphics/IGraphicsDeviceService.cs
- MonoGame.Framework/Graphics/PresentationParameters.cs
- MonoGame.Framework/GraphicsDeviceManager.cs
- MonoGame.Framework/IDrawable.cs
- MonoGame.Framework/IGameComponent.cs
- MonoGame.Framework/IUpdateable.cs
- MonoGame.Framework/MonoGame.Framework.Android.csproj
- MonoGame.Framework/MonoGame.Framework.iOS.csproj
- MonoGame.Framework/ReusableItemList.cs

</details>



## Purpose and Scope

This document details the core architecture of the MonoGame game loop, component system, and service registry. It provides a high-level overview of how the central `Game` class manages timing, execution, modular components, and dependency resolution.

As this is a parent page, deep technical dives are covered in dedicated child pages:
- For detailed timing mechanics, `Game.Run`/`Tick`, fixed vs. variable timestep, and platform lifecycle hooks, see [Game Class and Timing](#4.1).
- For internal collection details of `GameComponent`, `DrawableGameComponent`, `GameComponentCollection`, `IUpdateable`/`IDrawable`, and `GameServiceContainer`, see [Components and Services](#4.2).

For information about graphics rendering details, see [Graphics System](#3). For content management and loading, see [Content Pipeline](#5).

Sources: [MonoGame.Framework/Game.cs:17-26]()

## Game Loop Architecture

The game loop is the heartbeat of every MonoGame application, responsible for updating game state and rendering frames via the primary entry point `Game` class [MonoGame.Framework/Game.cs:17-19]().

```mermaid
flowchart TD
    subgraph "Game Loop Core"
        Run["Game.Run()"] --> |"Initializes"| Init["Initialize()"]
        Init --> BeginRun["BeginRun()"]
        BeginRun --> GameLoop["Game Loop"]
        
        GameLoop --> |"Each frame"| Tick["Game.Tick()"]
        Tick --> |"Updates game state"| Update["Game.Update()"]
        Tick --> |"If not suppressed"| Draw["Game.Draw()"]
        
        GameLoop --> |"On exit"| EndRun["EndRun()"]
        EndRun --> |"Cleanup"| UnloadContent["UnloadContent()"]
    end
    
    subgraph "Component System"
        Update --> |"Updates all"| GameComponents["GameComponentCollection"]
        Draw --> |"Draws all"| DrawableComponents["DrawableGameComponent"]
    end
```

*Game Loop Architecture Diagram*

Sources: [MonoGame.Framework/Game.cs:499-600](), [MonoGame.Framework/Game.cs:446-492]()

### Game Loop Process and Timing

The execution flow is orchestrated by `Game.Run()` which invokes `Platform.RunLoop()`. Each frame, `Game.Tick()` handles timing calculations, fires `Update(GameTime)`, and then invokes `Draw(GameTime)` unless rendering is suppressed. 

For full details on fixed versus variable timesteps, `GameTime` tracking, and platform lifecycle hooks, see [Game Class and Timing](#4.1).

Sources: [MonoGame.Framework/Game.cs:509-623](), [MonoGame.Framework/GamePlatform.cs:143-182]()

## Component System

MonoGame provides a component-based architecture allowing game features to be structured as modular classes that hook directly into the update and draw loops.

```mermaid
classDiagram
    class Game {
        -GameComponentCollection _components
        -SortingFilteringCollection~IUpdateable~ _updateables
        -SortingFilteringCollection~IDrawable~ _drawables
        +Update(GameTime)
        +Draw(GameTime)
        +Initialize()
    }
    
    class IGameComponent {
        <<interface>>
        +Initialize()
    }
    
    class IUpdateable {
        <<interface>>
        +Update(GameTime)
        +Enabled: bool
        +UpdateOrder: int
    }
    
    class IDrawable {
        <<interface>>
        +Draw(GameTime)
        +Visible: bool
        +DrawOrder: int
    }
    
    class GameComponent {
        +Initialize()
        +Update(GameTime)
        +Enabled: bool
        +UpdateOrder: int
    }
    
    class DrawableGameComponent {
        +Draw(GameTime)
        +Visible: bool
        +DrawOrder: int
        +GraphicsDevice: GraphicsDevice
    }
    
    Game "1" o-- "many" IGameComponent: Contains
    IGameComponent <|.. GameComponent
    IUpdateable <|.. GameComponent
    GameComponent <|-- DrawableGameComponent
    IDrawable <|.. DrawableGameComponent
```

*Component System Class Hierarchy*

Sources: [MonoGame.Framework/Game.cs:27-43](), [MonoGame.Framework/Game.cs:906-911]()

### Component Types and Lifecycles

Components fall primarily into two categories:
1. `GameComponent`: Implements `IGameComponent` and `IUpdateable` to execute logic during `Game.Update(GameTime)` [MonoGame.Framework/GameComponent.cs:13-14]().
2. `DrawableGameComponent`: Extends `GameComponent` and implements `IDrawable` to participate in both update and rendering phases [MonoGame.Framework/DrawableGameComponent.cs:18]().

For detailed coverage of collection management, sorting/filtering collections, and initialization sequences, see [Components and Services](#4.2).

Sources: [MonoGame.Framework/GameComponent.cs:13-88](), [MonoGame.Framework/DrawableGameComponent.cs:18-120]()

## Game Services

MonoGame implements a service container pattern (`GameServiceContainer`) accessible via `Game.Services` [MonoGame.Framework/Game.cs:23](), enabling systems, components, and user code to share dependencies.

```mermaid
flowchart TD
    subgraph "Game Service Architecture"
        Game["Game"] --> |"contains"| GSC["GameServiceContainer"]
        GSC --> |"AddService()"| Services["Registered Services"]
        GSC --> |"GetService()"| ServiceLookup["Service Lookup"]
        
        Services --> |"stores"| GDM["GraphicsDeviceManager"]
        Services --> |"stores"| PL["GamePlatform"]
        Services --> |"stores"| CS["Custom Services"]
    end
    
    subgraph "Consumers"
        GC["GameComponent"] --> |"queries"| ServiceLookup
        DGC["DrawableGameComponent"] --> |"queries"| ServiceLookup
    end
```

*Game Services Architecture*

Sources: [MonoGame.Framework/Game.cs:69-76](), [MonoGame.Framework/GraphicsDeviceManager.cs:95-96]()

Core built-in services include `IGraphicsDeviceManager`, `IGraphicsDeviceService`, and `GamePlatform`. For deeper implementation details on service registration and component architecture, see [Components and Services](#4.2).

Sources: [MonoGame.Framework/Game.cs:76](), [MonoGame.Framework/GraphicsDeviceManager.cs:95-96]()

---

