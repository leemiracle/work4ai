<!-- source: DeepWiki mcp.deepwiki.com · repo urho3d/urho3d · page 1 Urho3D Engine Overview · fetched 2026-11-12 -->

# Urho3D Engine Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Docs/GettingStarted.dox
- Docs/Reference.dox
- Docs/Urho3D.dox
- README.md
- Source/CMakeLists.txt
- Source/Extras/CMakeLists.txt
- Source/Samples/Sample.inl
- Source/Tools/CMakeLists.txt
- Source/Tools/PackageTool/CMakeLists.txt
- Source/Tools/Urho3DPlayer/Urho3DPlayer.cpp
- Source/Tools/Urho3DPlayer/Urho3DPlayer.h
- Source/Urho3D/CMakeLists.txt
- Source/Urho3D/Engine/Engine.cpp
- SourceAssets/FishBoneLogo.svg
- android/launcher-app/CMakeLists.txt
- bin/Data/Scripts/Utilities/Sample.as
- bin/Data/Textures/FishBoneLogo.png
- bin/Data/Textures/FishBoneLogo.xml

</details>



Urho3D is a free lightweight, cross-platform 2D and 3D game engine implemented in C++ and released under the MIT license. This document provides a comprehensive overview of the engine's architecture, core systems, and how they interact. For specific details about building and setting up the engine, see [Build System and Project Setup](#2).

## Engine Architecture

Urho3D is built around a modular architecture with core subsystems that provide the fundamental functionality required for game development. The engine uses a component-based scene model and an event-driven design pattern to ensure loose coupling between systems.

```mermaid
graph TD
    subgraph "Engine Core"
        Engine["Engine"] --> Context["Context"]
        Context --> Subsystems["Subsystems"]
    end
    
    subgraph "Core Subsystems"
        Subsystems --> ResourceCache["ResourceCache"]
        Subsystems --> Graphics["Graphics"]
        Subsystems --> Renderer["Renderer"]
        Subsystems --> Input["Input"]
        Subsystems --> Audio["Audio"]
        Subsystems --> UI["UI"]
        Subsystems --> Time["Time"]
        Subsystems --> FileSystem["FileSystem"]
        Subsystems --> WorkQueue["WorkQueue"]
        Subsystems --> Log["Log"]
        Subsystems --> Network["Network"]
    end
    
    subgraph "Optional Subsystems"
        Subsystems --> Physics["Physics"]
        Subsystems --> Physics2D["Physics2D"]
        Subsystems --> Navigation["Navigation"]
        Subsystems --> Script["Script/AngelScript"]
        Subsystems --> LuaScript["LuaScript"]
        Subsystems --> IK["IK"]
        Subsystems --> Urho2D["Urho2D"]
        Subsystems --> Database["Database"]
    end
    
    subgraph "Scene System"
        Scene["Scene"] --> Node["Node"]
        Node --> Component["Component"]
    end
    
    Engine --> Scene
```

Sources: [Source/Urho3D/Engine/Engine.cpp](], [Docs/Reference.dox](]

### Core Subsystems

The engine is divided into several core subsystems, each responsible for a specific aspect of functionality. These are implemented as classes that derive from `Object` and are registered with the `Context` during engine initialization.

| Subsystem | Description | Always Created |
|-----------|-------------|----------------|
| Time | Manages frame timing, frame counting, and OS low-resolution timer | ✓ |
| WorkQueue | Executes background tasks in worker threads | ✓ |
| FileSystem | Provides directory and file operations | ✓ |
| Log | Handles logging services | ✓ |
| ResourceCache | Manages resource loading and caching | ✓ |
| Network | Handles UDP networking and scene replication | ✓ |
| Input | Processes keyboard/mouse/touch input | ✓ |
| UI | Manages the graphical user interface | ✓ |
| Audio | Provides sound output functionality | ✓ |
| Graphics | Manages application window, rendering context, and graphics resources | ✗ (not in headless mode) |
| Renderer | Renders 3D scenes and manages quality settings | ✗ (not in headless mode) |
| Script | Provides AngelScript execution environment | ✗ (created manually) |
| LuaScript | Provides Lua execution environment | ✗ (created manually) |
| Console | Interactive console for command input | ✗ (created with Engine::CreateConsole) |
| DebugHud | Displays statistics and debugging information | ✗ (created with Engine::CreateDebugHud) |
| Database | Manages database connections | ✗ (requires build option) |

Sources: [Docs/Reference.dox:60-89](], [Source/Urho3D/Engine/Engine.cpp:102-126](]

### Engine Initialization

The engine initialization process creates and registers all necessary subsystems, configures graphics and audio, and sets up resource paths.

```mermaid
sequenceDiagram
    participant App as Application
    participant Engine as Engine
    participant Context as Context
    participant Subsystems as Subsystems
    
    App->>Engine: Initialize(parameters)
    Engine->>Context: RegisterSubsystem(Time)
    Engine->>Context: RegisterSubsystem(WorkQueue)
    Engine->>Context: RegisterSubsystem(FileSystem)
    Engine->>Context: RegisterSubsystem(Log)
    Engine->>Context: RegisterSubsystem(ResourceCache)
    Engine->>Context: RegisterSubsystem(Network)
    Engine->>Context: RegisterSubsystem(Input)
    Engine->>Context: RegisterSubsystem(Audio)
    Engine->>Context: RegisterSubsystem(UI)
    
    alt Not Headless
        Engine->>Context: RegisterSubsystem(Graphics)
        Engine->>Context: RegisterSubsystem(Renderer)
        Engine->>Graphics: SetMode(width, height, ...)
    end
    
    Engine->>Engine: InitializeResourceCache(parameters)
    Engine->>Engine: RegisterSceneLibrary
    Engine->>Engine: RegisterPhysicsLibrary (if enabled)
    Engine->>Engine: RegisterGraphicsLibrary (if headless)
    Engine->>Engine: RegisterNavigationLibrary (if enabled)
    
    Engine-->>App: Return success/failure
```

Sources: [Source/Urho3D/Engine/Engine.cpp:151-344](], [Docs/Reference.dox:179-204](]

### Main Loop

The engine's main loop is the heart of the application, responsible for updating all subsystems, processing input, updating the scene, and rendering.

```mermaid
graph TD
    subgraph "Main Loop"
        RunFrame["Engine::RunFrame()"]
        BeginFrame["Time::BeginFrame()"]
        SendBeginFrameEvent["SendEvent(E_BEGINFRAME)"]
        SendUpdateEvent["SendEvent(E_UPDATE)"]
        SendPostUpdateEvent["SendEvent(E_POSTUPDATE)"]
        SendRenderUpdateEvent["SendEvent(E_RENDERUPDATE)"]
        SendPostRenderUpdateEvent["SendEvent(E_POSTRENDERUPDATE)"]
        EndFrame["Time::EndFrame()"]
        SendEndFrameEvent["SendEvent(E_ENDFRAME)"]
    end
    
    RunFrame --> BeginFrame
    BeginFrame --> SendBeginFrameEvent
    SendBeginFrameEvent --> SendUpdateEvent
    SendUpdateEvent --> SendPostUpdateEvent
    SendPostUpdateEvent --> SendRenderUpdateEvent
    SendRenderUpdateEvent --> SendPostRenderUpdateEvent
    SendPostRenderUpdateEvent --> EndFrame
    EndFrame --> SendEndFrameEvent
    
    subgraph "Scene Updates"
        SendUpdateEvent --> SceneUpdate["Scene::Update"]
        SceneUpdate --> SceneSubsystemUpdate["SendEvent(E_SCENESUBSYSTEMUPDATE)"]
        SceneSubsystemUpdate --> PhysicsPreStep["SendEvent(E_PHYSICSPRESTEP)"]
        PhysicsPreStep --> PhysicsPostStep["SendEvent(E_PHYSICSPOSTSTEP)"]
        PhysicsPostStep --> SmoothingUpdate["SendEvent(E_SMOOTHINGUPDATE)"]
        SmoothingUpdate --> ScenePostUpdate["SendEvent(E_SCENEPOSTUPDATE)"]
    end
    
    subgraph "Rendering"
        SendRenderUpdateEvent --> ViewportsUpdate["Renderer::Update"]
        ViewportsUpdate --> UIRender["UI::Render"]
    end
```

Sources: [Docs/Reference.dox:232-250](], [Source/Urho3D/Engine/Engine.cpp](]

## Scene System

Urho3D uses a component-based scene graph system, where each `Scene` contains a hierarchy of `Node` objects that can have `Component` objects attached to them to provide specific functionality.

```mermaid
classDiagram
    Object <|-- Serializable
    Serializable <|-- Animatable
    Animatable <|-- Node
    Animatable <|-- Component
    Node <|-- Scene
    Node "1" *-- "many" Node: children
    Node "1" *-- "many" Component: components
    Component <|-- Drawable
    Component <|-- LogicComponent
    Component <|-- PhysicsComponent
    Drawable <|-- StaticModel
    Drawable <|-- Light
    Drawable <|-- Camera
    PhysicsComponent <|-- RigidBody
    PhysicsComponent <|-- CollisionShape
    
    class Object {
        +SendEvent()
        +SubscribeToEvent()
    }
    class Serializable {
        +Load()
        +Save()
    }
    class Node {
        +CreateChild()
        +AddComponent()
        +SetPosition()
        +SetRotation()
        +SetScale()
    }
    class Component {
        +GetNode()
        +SetEnabled()
    }
    class Scene {
        +LoadXML()
        +SaveXML()
        +LoadJSON()
        +SaveJSON()
    }
```

Sources: [Docs/Reference.dox:320-385](]

### Node and Component Hierarchy

Nodes represent positions in 3D space and form a hierarchy. Components attach to nodes to add functionality. This separation allows for flexible composition of game objects.

| Feature | Node | Component |
|---------|------|-----------|
| Has transform (position, rotation, scale) | ✓ | ✗ |
| Can have children | ✓ | ✗ |
| Can be created/destroyed at runtime | ✓ | ✓ |
| Can be enabled/disabled | ✓ | ✓ |
| Can be identified by ID | ✓ | ✓ |
| Can be identified by name | ✓ | ✗ |
| Can be identified by tag | ✓ | ✗ |
| Can subscribe to events | ✓ | ✓ |

Sources: [Docs/Reference.dox:320-368](]

## Resource System

The `ResourceCache` subsystem manages loading and caching of resources like textures, models, materials, etc.

```mermaid
graph TD
    subgraph "Resource System"
        ResourceCache["ResourceCache"]
        ResourceDirs["Resource Directories"]
        PackageFiles["Package Files"]
        BackgroundLoader["Background Loading"]
        
        ResourceCache --> ResourceDirs
        ResourceCache --> PackageFiles
        ResourceCache --> BackgroundLoader
        
        ResourceDirs --> FileSystem["FileSystem"]
        PackageFiles --> PackageFile["PackageFile"]
        
        ResourceCache --> Resources["Resources"]
    end
    
    subgraph "Resource Types"
        Resources --> Image["Image"]
        Resources --> Model["Model"]
        Resources --> Material["Material"]
        Resources --> Texture["Texture2D/3D/Cube"]
        Resources --> Sound["Sound"]
        Resources --> Animation["Animation"]
        Resources --> ParticleEffect["ParticleEffect"]
        Resources --> XMLFile["XMLFile"]
        Resources --> JSONFile["JSONFile"]
        Resources --> ScriptFile["ScriptFile"]
    end
    
    Application["Application"] --> ResourceCache
```

Sources: [Docs/Reference.dox:413-471](]

## Event System

Urho3D uses an event-based system for communication between objects. Events are identified by string hash IDs and can carry data in `VariantMap` containers.

```mermaid
sequenceDiagram
    participant Sender as Sender (Object)
    participant Receiver as Receiver (Object)
    participant Context as Context
    
    Receiver->>Receiver: SubscribeToEvent(eventType, handler)
    Sender->>Sender: SendEvent(eventType, eventData)
    Sender->>Context: GetEventReceivers(eventType)
    Context-->>Sender: EventReceiverGroup
    Sender->>Receiver: Invoke handler(eventType, eventData)
```

Sources: [Docs/Reference.dox:92-177](]

## Scripting System

Urho3D supports both AngelScript and Lua for scripting game logic. The scripting subsystems provide bindings to the engine's C++ API.

```mermaid
graph TD
    subgraph "Scripting System"
        ScriptSubsystem["Script Subsystem"]
        LuaScriptSubsystem["LuaScript Subsystem"]
        
        ScriptSubsystem --> AngelScriptEngine["AngelScript Engine"]
        ScriptSubsystem --> ScriptFile["ScriptFile"]
        ScriptSubsystem --> ScriptInstance["ScriptInstance"]
        
        LuaScriptSubsystem --> LuaState["Lua State"]
        LuaScriptSubsystem --> LuaFunction["LuaFunction"]
        
        AngelScriptEngine --> GeneratedBindings["Generated Bindings"]
        LuaState --> LuaBindings["Lua Bindings"]
    end
    
    subgraph "Bindings"
        GeneratedBindings --> AngelScriptAPI["AngelScript API"]
        LuaBindings --> LuaAPI["Lua API"]
    end
```

Sources: [Docs/Urho3D.dox:30-31](], [Source/Tools/Urho3DPlayer/Urho3DPlayer.cpp](]

## Application Framework

The engine provides an `Application` class as a framework for creating Urho3D applications. It handles engine setup, initialization, main loop, and cleanup.

```mermaid
classDiagram
    Object <|-- Application
    Application <|-- Sample
    Application <|-- Urho3DPlayer
    
    class Object {
        +SendEvent()
        +SubscribeToEvent()
    }
    class Application {
        #engineParameters_ : VariantMap
        +Setup()
        +Start()
        +Stop()
        +Run()
    }
    class Sample {
        +CreateLogo()
        +SetWindowTitleAndIcon()
        +CreateConsoleAndDebugHud()
    }
    class Urho3DPlayer {
        -scriptFileName_ : String
        +HandleScriptReloadStarted()
        +HandleScriptReloadFinished()
    }
```

Sources: [Source/Tools/Urho3DPlayer/Urho3DPlayer.cpp](], [Source/Samples/Sample.inl](], [Docs/Reference.dox:270-318](]

## Build System

Urho3D uses CMake for its build system, supporting multiple platforms and configurations.

```mermaid
graph TD
    subgraph "Build System"
        CMake["CMake"]
        BuildScripts["Build Scripts"]
        CMakeModules["CMake Modules"]
        
        CMake --> BuildScripts
        CMake --> CMakeModules
        
        BuildScripts --> LinuxBuild["Linux Build"]
        BuildScripts --> WindowsBuild["Windows Build"]
        BuildScripts --> MacOSBuild["macOS Build"]
        BuildScripts --> AndroidBuild["Android Build"]
        BuildScripts --> iOSBuild["iOS/tvOS Build"]
        BuildScripts --> WebBuild["Web Build"]
        
        CMakeModules --> UrhoCommon["UrhoCommon.cmake"]
    end
```

Sources: [CMakeLists.txt](], [Source/CMakeLists.txt](], [Docs/GettingStarted.dox:75-98](]

## Summary

Urho3D is a modular game engine with a component-based architecture. Its main features include:

1. Cross-platform support (Windows, macOS, Linux, Android, iOS, Web)
2. Multiple rendering APIs (OpenGL, Direct3D9, Direct3D11)
3. Component-based scene system
4. Comprehensive resource management
5. Event-driven communication
6. Scripting support (AngelScript, Lua)
7. Physics simulation (3D and 2D)
8. Navigation system
9. 2D and 3D rendering capabilities
10. UI system

The engine's modular design allows developers to use only the components they need, and its component-based architecture promotes code reuse and separation of concerns.

Sources: [README.md](], [Docs/Urho3D.dox](]

---

