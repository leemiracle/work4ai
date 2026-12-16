<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 1 Flax Engine Overview · fetched 2026-11-12 -->

# Flax Engine Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- Source/Editor/Content/Items/ScriptItem.cs
- Source/Editor/Modules/SceneModule.cs
- Source/Editor/States/PlayingState.cs
- Source/Editor/Utilities/DuplicateScenes.cs
- Source/Editor/Windows/PluginsWindow.cs
- Source/Engine/Animations/InverseKinematics.cpp
- Source/Engine/Engine/Engine.cpp
- Source/Engine/Engine/Engine.h
- Source/Engine/Engine/Time.cpp
- Source/Engine/Engine/Time.h
- Source/Engine/GraphicsDevice/WebGPU/GraphicsDeviceWebGPU.Build.cs
- Source/Engine/GraphicsDevice/WebGPU/RenderToolsWebGPU.cpp
- Source/Engine/GraphicsDevice/WebGPU/RenderToolsWebGPU.h
- Source/Engine/Main/Web/main.cpp
- Source/Engine/Scripting/Plugins/PluginManager.cs
- Source/ThirdParty/nethost/FlaxEngine.CSharp.runtimeconfig.json
- Source/Tools/Flax.Build.Tests/Flax.Build.Tests.csproj
- Source/Tools/Flax.Build/Build/Builder.Projects.cs
- Source/Tools/Flax.Build/Configuration.cs
- Source/Tools/Flax.Build/Deploy/VCEnvironment.cs
- Source/Tools/Flax.Build/Deps/Downloader.cs
- Source/Tools/Flax.Build/Flax.Build.csproj
- Source/Tools/Flax.Build/Projects/Project.cs
- Source/Tools/Flax.Build/Projects/ProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/VisualStudio/CSProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/VisualStudio/CSSDKProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/VisualStudio/VCProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/VisualStudio/VisualStudioInstance.cs
- Source/Tools/Flax.Build/Projects/VisualStudio/VisualStudioProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/VisualStudioCode/VisualStudioCodeInstance.cs
- Source/Tools/Flax.Build/Projects/VisualStudioCode/VisualStudioCodeProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/XCodeProjectGenerator.cs

</details>



Flax Engine is a high-performance, cross-platform 3D game engine written in C++ and C# [README.md:6-7](). It features a hybrid architecture where core performance-critical systems (rendering, physics, asset streaming, and scripting runtime) are implemented in native C++, while high-level editor tools, UI modules, and gameplay scripts run in managed C#.

This parent page provides a high-level architectural overview of the Flax Engine codebase. For detailed instructions on environment setup, cloning, and building, see [Getting Started and Building](#1.1). For an in-depth tour of directory structures and engine startup initialization, see [Repository Layout and Engine Startup](#1.2).

---

## 1.1 Getting Started and Building

The engine and editor can be built across multiple platforms (Windows, Linux, macOS) using the custom C#-based build tool **Flax.Build** [README.md:29-81](). 

- **Prerequisites**: Requires platform-specific build toolchains (such as Visual Studio MSVC for Windows, Clang for Linux, or Xcode for macOS) and the **.NET 10 SDK** [README.md:29-82]().
- **Build System**: Flax.Build parses target rules, manages third-party dependencies via command-line options (`BuildDeps`, `ReBuildDeps`), and generates native project or workspace files (`.sln`, `.slnx`, or VS Code configs) when executed with `--genproject` [Source/Tools/Flax.Build/Configuration.cs:15-34]().

For details, see [Getting Started and Building](#1.1).

Sources: [README.md:29-82](), [Source/Tools/Flax.Build/Configuration.cs:15-34]()

---

## 1.2 Repository Layout and Engine Startup

The repository is organized into distinct directories separating native engine sources (`Source/Engine`), editor tools (`Source/Editor`), platform layers (`Source/Platforms`), and shaders (`Source/Shaders`) [README.md:101-127]().

### Engine Startup & Main Loop
The engine execution begins at platform-specific entry points (`Main/*/main.cpp`) which delegate initialization to `Engine::OnInit` [Source/Engine/Engine/Engine.cpp:78-175](). The main application loop (`Engine::OnLoop`) coordinates frame execution, task graph scheduling, and timing synchronization via `Time` [Source/Engine/Engine/Engine.cpp:177-211]().

Diagram: Engine Startup and Lifecycle Flow

```mermaid
graph TD
    subgraph Startup ["Initialization (Engine.cpp)"]
        A["Main EntryPoint (main.cpp)"] --> B["Engine::OnInit()"]
        B --> C["Platform::Init()"]
        B --> D["EngineService::OnInit()"]
        B --> E["Application::Init()"]
    end

    subgraph Runtime ["Main Loop (Engine::OnLoop)"]
        E --> F["Engine::OnLoop()"]
        F --> G["Time::Synchronize()"]
        F --> H["Engine::UpdateGraph->Dispatch()"]
        F --> I["Platform::Tick()"]
    end

    Startup --> Runtime
```
*Code Entity Mapping*: `Engine::OnInit` initializes core services, while `Engine::OnLoop` drives `Engine::Update`, `Engine::FixedUpdate`, and `Engine::Draw` [Source/Engine/Engine/Engine.cpp:78-211]().

For details, see [Repository Layout and Engine Startup](#1.2).

Sources: [Source/Engine/Engine/Engine.cpp:78-211](), [README.md:101-127]()

---

## Core Architecture and Interoperability

Flax employs a robust multi-layered architecture bridging native C++ and managed C# environments. 

Diagram: Hybrid Architecture and Interop Flow

```mermaid
graph TB
    subgraph NativeLayer ["Native C++ Layer"]
        C_Engine["Engine::OnInit()"]
        C_Level["Level"]
        C_Physics["Physics"]
    end

    subgraph InteropBridge ["Interop & Bindings"]
        M_Assembly["MAssembly / MClass"]
        ManagedEditor["ManagedEditor"]
    end

    subgraph ManagedLayer ["Managed C# Layer"]
        C_Sharp_Engine["FlaxEngine.CSharp"]
        C_Sharp_Editor["FlaxEditor.CSharp"]
    end

    NativeLayer --> InteropBridge
    InteropBridge --> ManagedLayer
```
*Code Entity Mapping*: `MAssembly` and `ManagedEditor` manage reflection, marshalling, and method invocations between C++ and C# domains [Source/Engine/Engine/Engine.cpp:38-44]().

- **Native Interoperability System**: Handles runtime marshalling, object lifecycle tracking via `GCHandle`, and managed-to-native method routing.
- **Bindings Generation System**: Build-time tools parse `API_*` reflection macros to automatically generate C#/C++ interop glue code.
- **Core Types and Utilities**: Provides high-performance foundational types (`Variant`, `String`, vectors, `Quaternion`, `Transform`, containers, and JSON serializers).

Sources: [Source/Engine/Engine/Engine.cpp:38-44](), [README.md:6-7]()

---

## Scene Management and Editor Framework

The scene and editor infrastructure manages game worlds, hierarchies, actor component lifecycles, and user interface systems.

- **Scene Management**: The `Level` class and `SceneAction` asynchronous operations manage scene loading, actor spawning, and hierarchy serialization [Source/Editor/Modules/SceneModule.cs:145-195]().
- **Editor Framework**: Built upon the `Editor` singleton and `EditorModule` architecture, the editor features specialized modules like `SceneModule` for graph manipulation and states like `PlayingState` for play-mode simulation [Source/Editor/Modules/SceneModule.cs:19-25](), [Source/Editor/States/PlayingState.cs:139-170]().

Diagram: Play Mode Transition State Machine

```mermaid
sequenceDiagram
    participant Ed as "Editor"
    participant State as "PlayingState"
    participant Scenes as "DuplicateScenes"
    participant PM as "PluginManager"

    Ed->>State: "OnEnter()"
    State->>Ed: "OnPlayBeginning()"
    State->>Scenes: "GatherSceneData()"
    State->>Ed: "Internal_SetPlayMode(true)"
    State->>PM: "Internal_InitializeGamePlugins()"
    State->>Scenes: "CreateScenes()"
    State->>Ed: "OnPlayBegin()"
```
*Code Entity Mapping*: `PlayingState::OnEnter` duplicates the scene graph, initializes game plugins, and switches runtime execution to simulation mode [Source/Editor/States/PlayingState.cs:139-170]().

Sources: [Source/Editor/Modules/SceneModule.cs:19-195](), [Source/Editor/States/PlayingState.cs:18-170]()

---

## Graphics, Rendering, and Viewport

Flax features a modern, multi-backend rendering pipeline designed for high throughput.

- **Rendering System**: Coordinates draw calls, GBuffer passes, shadow mapping, and post-processing via `RenderList`, `Renderer`, and `RenderTask`.
- **GPU Device**: Abstracts graphics APIs through `GPUDevice` and `GPUContext` supporting DirectX 11/12, Vulkan, and WebGPU backends.
- **Materials and Shaders**: Implements a node-based and HLSL-driven material pipeline (`MaterialShader`, `MaterialGenerator`).

Sources: [README.md:21-23](), [Source/Tools/Flax.Build/Configuration.cs:15-58]()

---

## Physics, Animation, and Networking

- **Physics System**: Backed by PhysX (`PhysicsBackend`, `PhysicsScene`), providing rigid bodies, colliders, raycasting, vehicle physics, and nvCloth integration.
- **Animation System**: Executes animation graphs (`AnimGraphExecutor.Update`) with state machines, blending nodes, and inverse kinematics.
- **Networking System**: Client-server architecture managed by `NetworkManager`, `NetworkReplicator`, and custom RPC serialization pipelines.

Sources: [README.md:6-7]()

---

## Platform Abstraction, Tooling, and Additional Systems

- **Platform Abstraction Layer (PAL)**: Cross-platform support for Windows, Linux, macOS, Android, iOS, and Web via `PlatformBase`, windowing, and file system helpers.
- **Game Cooker**: `GameCooker` pipeline handles asset cooking, platform packaging, and deployment.
- **Additional Systems**: Comprehensive sub-modules for Audio, UI Canvases, Particle Effects, Navigation (Recast/Detour), and Content Streaming.

Sources: [README.md:101-127]()

---

