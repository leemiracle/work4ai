# Page: Flax Engine Overview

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

# Page: Getting Started and Building

# Getting Started and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Flax.flaxproj
- README.md
- Source/Editor/Cooker/CookingData.h
- Source/Editor/Cooker/GameCooker.cpp
- Source/Editor/Cooker/GameCooker.h
- Source/Editor/Cooker/Platform/UWP/UWPPlatformTools.cpp
- Source/Editor/Cooker/Platform/UWP/UWPPlatformTools.h
- Source/Editor/Cooker/PlatformTools.h
- Source/Editor/Cooker/Steps/CompileScriptsStep.cpp
- Source/Editor/Cooker/Steps/CookAssetsStep.cpp
- Source/Editor/Cooker/Steps/CookAssetsStep.h
- Source/Editor/Cooker/Steps/DeployDataStep.cpp
- Source/Editor/Cooker/Steps/PrecompileAssembliesStep.cpp
- Source/Editor/Windows/GameCookerWindow.cs
- Source/Engine/Graphics/Shaders/Cache/ShaderAssetBase.cpp
- Source/Engine/Graphics/Shaders/Cache/ShaderCacheManager.cpp
- Source/Engine/Physics/Physics.Build.cs
- Source/Platforms/Linux/Binaries/ThirdParty/x64/libassimp.a
- Source/ThirdParty/PhysX/PhysX.Build.cs
- Source/ThirdParty/assimp/assimp.Build.cs
- Source/ThirdParty/nethost/FlaxEngine.CSharp.runtimeconfig.json
- Source/ThirdParty/nethost/nethost.Build.cs
- Source/Tools/Flax.Build.Tests/Flax.Build.Tests.csproj
- Source/Tools/Flax.Build/Build/Builder.Projects.cs
- Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs
- Source/Tools/Flax.Build/Configuration.cs
- Source/Tools/Flax.Build/Deploy/VCEnvironment.cs
- Source/Tools/Flax.Build/Deps/Dependencies/Assimp.cs
- Source/Tools/Flax.Build/Deps/Dependencies/NvCloth.cs
- Source/Tools/Flax.Build/Deps/Dependencies/OpenAL.cs
- Source/Tools/Flax.Build/Deps/Dependencies/PhysX.cs
- Source/Tools/Flax.Build/Deps/Dependencies/curl.cs
- Source/Tools/Flax.Build/Deps/Dependencies/freetype.cs
- Source/Tools/Flax.Build/Deps/Dependencies/nethost.cs
- Source/Tools/Flax.Build/Deps/Dependencies/vorbis.cs
- Source/Tools/Flax.Build/Deps/Dependency.cs
- Source/Tools/Flax.Build/Deps/DepsBuilder.cs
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



## Purpose and Scope

This page covers the technical procedures required to clone, configure, build, and run the Flax Engine and Editor from source. It details project structure definitions (`Flax.flaxproj`), platform-specific prerequisites, .NET SDK requirements (`DotNetSdk`), the build automation tool (`Flax.Build`), native runtime hosting (`nethost`), and the game cooking pipeline (`GameCooker`).

---

## 1. Platform Prerequisites and SDK Requirements

Flax Engine supports multiple target platforms, each requiring specific host toolchains and libraries. The build system relies on the **.NET 10 SDK** (or newer) to compile managed C# projects and host the managed runtime via `nethost`.

### .NET SDK Configuration
The build tool validates the installed .NET SDK against minimum and maximum version boundaries (`DotNetSdk.MinimumVersion` and `DotNetSdk.MaximumVersion`).

```
            +-----------------------------------+
            |         DotNetSdk (Class)         |
            | Source/Tools/Flax.Build/...       |
            +-----------------------------------+
                              |
       +----------------------+----------------------+
       | MinimumVersion: 10.0                        |
       | MaximumVersion: 11.0                        |
       | CSharpLanguageVersion: 15.0                 |
       +---------------------------------------------+
                              |
                      [GetHostRuntime()]
                              |
                              v
            +-----------------------------------+
            |         HostRuntime (Struct)      |
            | CoreCLR / Mono Runtime Host Path  |
            +-----------------------------------+
```

Sources: `[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:128-140]()`, `[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:49-83]()`

### Platform Toolchains
- **Windows**: Visual Studio 2026 or newer, Windows 10 SDK+, MSVC v140 toolset or newer, .NET 10 SDK (x64), Git LFS, and Vulkan SDK.
- **Linux**: Visual Studio Code, .NET 10 SDK, Vulkan SDK, Clang compiler (version 14+), and development libraries (`libx11-dev`, `libxcursor-dev`, `libxinerama-dev`, `zlib1g-dev`).
- **macOS**: Xcode 16.4+, .NET 10 SDK, Vulkan SDK, and Git LFS.

Sources: `[README.md:29-82]()`

---

## 2. Repository Configuration (`Flax.flaxproj`)

The workspace root contains `Flax.flaxproj`, which defines project metadata, targets, C# configuration flags, and platform-specific compilation parameters.

```json
{
  "Name": "Flax",
  "GameTarget": "FlaxGame",
  "EditorTarget": "FlaxEditor",
  "Configuration": {
    "UseCSharp": true,
    "UseLargeWorlds": false,
    "UseReverseZ": true,
    "Windows": { "UseSDL": false },
    "Mac": { "UseSDL": false },
    "Linux": { "UseSDL": true },
    "Web": { "Threads": false }
  }
}
```

Sources: `[Flax.flaxproj:1-30]()`

---

## 3. Project Generation and Helper Scripts

Project files and workspace definitions are generated via command-line helper scripts (`GenerateProjectFiles.bat` on Windows, `.sh` on Linux, `.command` on Mac). These scripts invoke the `Flax.Build` tool, which inspects target rules, resolves .NET SDK dependencies, and configures IDE workspaces for Visual Studio, Visual Studio Code, or Xcode.

```mermaid
graph TD
    A["User Scripts"] -->|Execute| B["GenerateProjectFiles.*"]
    B -->|Invoke| C["Flax.Build (Builder)"]
    C -->|Validate SDK| D["DotNetSdk.Instance"]
    C -->|Parse Rules| E["Builder.GenerateRulesAssembly()"]
    E -->|Generate Projects| F["CSSDKProjectGenerator"]
    E -->|Generate Solutions| G["VisualStudioCodeProjectGenerator"]

    subgraph "Code Entity Space"
        C
        D
        E
        F
        G
    end
```

Sources: `[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:128-130]()`, `[Source/Tools/Flax.Build/Projects/VisualStudio/CSSDKProjectGenerator.cs:15-26]()`, `[Source/Tools/Flax.Build/Projects/VisualStudioCode/VisualStudioCodeProjectGenerator.cs:13-38]()`

---

## 4. Build System (`Flax.Build`) and Runtime Host (`nethost`)

The `Flax.Build` tool manages native compilation, third-party dependency linking, and C# assembly generation. For managed/native interop, the `nethost` module links against the appropriate .NET runtime host libraries (`CoreCLR` or `Mono`).

```
+------------------------------------------------------------+
|                    nethost.Build.cs                        |
|             (Source/ThirdParty/nethost/nethost.Build.cs)   |
+------------------------------------------------------------+
                              |
             [Check DotNetSdk.Instance.IsValid]
                              |
                              v
         +----------------------------------------+
         |      GetHostRuntime() Resolution       |
         +----------------------------------------+
              |                               |
       (CoreCLR Host)                    (Mono Host)
              |                               |
              v                               v
    [nethost.lib / .dll]            [monosgen-2.0.lib / .so]
    [DOTNET_HOST_CORECLR]           [DOTNET_HOST_MONO]
```

Sources: `[Source/ThirdParty/nethost/nethost.Build.cs:28-60]`, `[Source/ThirdParty/nethost/nethost.Build.cs:133-152]()`

---

## 5. Game Cooking and Deployment Pipeline

Once the engine and editor are compiled, game distributions are built using the `GameCooker` framework and exposed via the editor window `GameCookerWindow`.

```mermaid
graph TD
    A["GameCookerWindow"] -->|Trigger Build| B["GameCooker::Build"]
    B -->|Step 1| C["ValidateStep"]
    B -->|Step 2| D["CompileScriptsStep"]
    B -->|Step 3| E["PrecompileAssembliesStep"]
    B -->|Step 4| F["DeployDataStep"]
    B -->|Step 5| G["CollectAssetsStep"]
    B -->|Step 6| H["CookAssetsStep"]
    B -->|Step 7| I["PostProcessStep"]

    subgraph "Code Entity Space"
        A["GameCookerWindow (Class)"]
        B["GameCooker (Class)"]
        F["DeployDataStep (Class)"]
        H["CookAssetsStep (Class)"]
    end
```

Sources: `[Source/Editor/Windows/GameCookerWindow.cs:30-40]()`, `[Source/Editor/Cooker/GameCooker.cpp:104-105]()`, `[Source/Editor/Cooker/Steps/DeployDataStep.cpp:15-17]()`, `[Source/Editor/Cooker/Steps/CookAssetsStep.cpp:102-122]()`

---

# Page: Repository Layout and Engine Startup

# Repository Layout and Engine Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/Items/ScriptItem.cs
- Source/Editor/Editor.cs
- Source/Editor/Managed/ManagedEditor.Internal.cpp
- Source/Editor/Managed/ManagedEditor.cpp
- Source/Editor/Managed/ManagedEditor.h
- Source/Editor/Modules/SceneModule.cs
- Source/Editor/States/PlayingState.cs
- Source/Editor/Utilities/DuplicateScenes.cs
- Source/Editor/Windows/PluginsWindow.cs
- Source/Engine/Animations/InverseKinematics.cpp
- Source/Engine/Core/Formatting.h
- Source/Engine/Engine/CommandLine.cpp
- Source/Engine/Engine/CommandLine.h
- Source/Engine/Engine/Engine.cpp
- Source/Engine/Engine/Engine.h
- Source/Engine/Engine/Time.cpp
- Source/Engine/Engine/Time.h
- Source/Engine/Graphics/Graphics.Build.cs
- Source/Engine/GraphicsDevice/DirectX/DX11/GPUSwapChainDX11.cpp
- Source/Engine/GraphicsDevice/DirectX/DX12/CommandQueueDX12.cpp
- Source/Engine/GraphicsDevice/DirectX/DX12/CommandSignatureDX12.h
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUSwapChainDX12.cpp
- Source/Engine/GraphicsDevice/DirectX/RenderToolsDX.h
- Source/Engine/GraphicsDevice/WebGPU/GraphicsDeviceWebGPU.Build.cs
- Source/Engine/GraphicsDevice/WebGPU/RenderToolsWebGPU.cpp
- Source/Engine/GraphicsDevice/WebGPU/RenderToolsWebGPU.h
- Source/Engine/Main/Web/main.cpp
- Source/Engine/Profiler/Profiler.Build.cs
- Source/Engine/Scripting/Plugins/PluginManager.cs
- Source/Engine/Tests/TestCommandLine.cpp
- Source/Engine/Tests/TestLocalization.cpp
- Source/Engine/Tools/AudioTool/AudioTool.Build.cs
- Source/Platforms/Mac/Binaries/ThirdParty/ARM64/libastcenc.a
- Source/Platforms/Mac/Binaries/ThirdParty/x64/libastcenc.a
- Source/ThirdParty/astc/LICENSE.txt
- Source/ThirdParty/concurrentqueue.h
- Source/ThirdParty/fmt/core.h
- Source/ThirdParty/fmt/format-inl.h
- Source/ThirdParty/fmt/format.cpp
- Source/ThirdParty/fmt/format.h
- Source/ThirdParty/fmt/ostream.h
- Source/ThirdParty/tracy/TracyClient.cpp
- Source/ThirdParty/tracy/client/TracyProfiler.cpp
- Source/ThirdParty/tracy/common/TracyAlloc.hpp
- Source/ThirdParty/tracy/common/TracySocket.cpp
- Source/ThirdParty/tracy/common/TracySystem.cpp
- Source/ThirdParty/tracy/tracy.Build.cs
- Source/ThirdParty/tracy/tracy/Tracy.hpp
- Source/Tools/Flax.Build.Tests/TestCommandLine.cs
- Source/Tools/Flax.Build/CommandLine.cs

</details>



This page provides a technical overview of the Flax Engine repository directory structure and details the core engine startup sequence, command-line processing, initialization lifecycle managed by `EngineService`, time synchronization, and the main execution loop.

---

## 1. Repository Directory Structure

The Flax Engine repository follows a modular layout separating engine core systems, editor code, tools, platform abstractions, third-party dependencies, and asset content.

| Directory | Description |
| :--- | :--- |
| `Source/Engine/` | Core native C++ engine runtime (`Engine`, `Graphics`, `Physics`, `Audio`, `Content`, `Scripting`, `Level`). |
| `Source/Editor/` | Managed C# editor implementation, GUI modules, windows, and scene editors. |
| `Source/Tools/` | Build tools (`Flax.Build`), shader compilers, and utilities. |
| `Source/Shaders/` | HLSL shader source files for rendering passes, materials, and post-processing. |
| `Source/Platforms/` | Platform-specific implementations (Windows, Linux, macOS, Android, iOS, Web). |
| `ThirdParty/` | External third-party libraries (e.g., PhysX, Mono/NET, fmt, Tracy, Assimp). |
| `Content/` | Default engine content assets, shaders, and primitive models. |

```mermaid
graph TD
    Root["FlaxEngine Root"] --> Source["Source/"]
    Root --> ThirdParty["ThirdParty/"]
    Root --> Content["Content/"]
    
    Source --> Engine["Engine/ (C++ Runtime)"]
    Source --> Editor["Editor/ (C# Editor)"]
    Source --> Tools["Tools/ (Flax.Build)"]
    Source --> Shaders["Shaders/ (HLSL Files)"]
    Source --> Platforms["Platforms/ (OS Layer)"]
```

Sources: `Source/Engine/Engine/Engine.cpp:118-137()`, `Source/Editor/Editor.cs:35-50()`

---

## 2. Engine Entry Points and Platform Startup

Execution begins at platform-specific native entry points (`main.cpp`) located within platform subdirectories. These entry points handle OS-level initialization, acquire command-line arguments, and hand over control to the engine runtime via `Engine::OnInit()`.

```mermaid
sequenceDiagram
    participant OS as "OS Entry Point (main.cpp)"
    participant Engine as "Engine::OnInit()"
    participant Service as "EngineService"
    participant App as "Application::Init()"

    OS->>Engine: "OnInit(cmdLine)"
    Engine->>Service: "EngineService::Sort()"
    Engine->>Engine: "InitCommandLine(cmdLine)"
    Engine->>Engine: "Platform::Init()"
    Engine->>Service: "EngineService::OnInit()"
    Engine->>App: "Application::Init()"
    Engine-->>OS: "Ready / Begin Loop"
```

Sources: `Source/Engine/Engine/Engine.cpp:78-175()`, `Source/Engine/Engine/CommandLine.cpp:15-83()`

---

## 3. Engine Initialization and `EngineService` Lifecycle

The initialization phase sequence configures foundational parameters before running game loops or editor modules. The `EngineService` abstract class provides an extensible lifecycle interface (`OnInit`, `OnUpdate`, `OnDispose`) for engine subsystems.

1. **Memory & Profiling**: Initializes memory tracking via `PROFILE_MEM_BEGIN` [Source/Engine/Engine/Engine.cpp:84]().
2. **Command Line & Platform**: Parses command-line switches and invokes `Platform::Init()` [Source/Engine/Engine/Engine.cpp:92-104]().
3. **Paths Configuration**: Sets up root, temporary, and binary directories (`Globals::StartupFolder`, `Globals::TemporaryFolder`) [Source/Engine/Engine/Engine.cpp:119-136]().
4. **Service Ordering**: Sorts registered services using `EngineService::Sort()` and initializes them via `EngineService::OnInit()` [Source/Engine/Engine/Engine.cpp:89, 160]().
5. **Product & Application Load**: Loads project metadata via `Application::LoadProduct()` [Source/Engine/Engine/Engine.cpp:139]() and sets up the main window.

Sources: `Source/Engine/Engine/Engine.cpp:78-175()`, `Source/Editor/Managed/ManagedEditor.cpp:148-165()`

---

## 4. Command Line Parsing (`CommandLine`)

The `CommandLine` utility parses raw command-line strings into structured key-value argument pairs (`CommandLine::Arg`) and populates `CommandLine::OptionsData` fields for conditional runtime behaviors (such as renderer selection, headless execution, or project paths).

```mermaid
graph TD
    Cmd["Raw cmdLine Char*"] --> Parse["CommandLine::Parse()"]
    Parse --> Args["Array<CommandLine::Arg> Args"]
    Args --> Init["InitCommandLine()"]
    Init --> Opts["CommandLine::OptionsData Options"]
    
    Opts -->|"-project"| Proj["Project Path"]
    Opts -->|"-vulkan"| Vulkan["Vulkan Backend Flag"]
    Opts -->|"-headless"| Headless["Headless Mode Flag"]
```

Sources: `Source/Engine/Engine/CommandLine.cpp:15-83()`, `Source/Engine/Engine/CommandLine.h:15-193()`

---

## 5. Time Management (`Time`)

The `Time` class manages frame timing, delta time computation, fixed time steps, and play-mode time scales. During startup, time values are synchronized using `Time::Synchronize()` to prevent delta-time spikes on the first frame.

- `Time::Update`: Time elapsed since the last engine update.
- `Time::DeltaTime`: Scaled game time delta.
- `Time::GamePaused`: Pauses game simulation while editor updates continue.

Sources: `Source/Engine/Engine/Engine.cpp:116(), 170()`

---

## 6. Main Execution Loop (`Engine::OnLoop`)

Once initialization completes successfully, the engine enters the main execution loop (`Engine::OnLoop`). The loop handles frame rate throttling, thread ticking, input collection, update graphs, and scene rendering tasks.

```mermaid
graph TD
    Loop["Engine::OnLoop()"] --> Idle["Throttle / Sleep Check"]
    Idle --> Tick["Platform::Tick()"]
    Tick --> Update["Engine::Update / TaskGraph"]
    Update --> Draw["Engine::Draw / RenderTasks"]
    Draw --> Swap["GPUDevice::Present"]
```

Sources: `Source/Engine/Engine/Engine.cpp:177-211()`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Engine/NativeInterop.Invoker.cs
- Source/Engine/Engine/NativeInterop.Managed.cs
- Source/Engine/Engine/NativeInterop.Marshallers.cs
- Source/Engine/Engine/NativeInterop.Unmanaged.cs
- Source/Engine/Engine/NativeInterop.cs
- Source/Engine/Scripting/BinaryModule.cpp
- Source/Engine/Scripting/BinaryModule.h
- Source/Engine/Scripting/ManagedCLR/MAssembly.h
- Source/Engine/Scripting/ManagedCLR/MClass.h
- Source/Engine/Scripting/ManagedCLR/MCore.cpp
- Source/Engine/Scripting/ManagedCLR/MCore.h
- Source/Engine/Scripting/ManagedCLR/MEvent.h
- Source/Engine/Scripting/ManagedCLR/MField.h
- Source/Engine/Scripting/ManagedCLR/MMethod.h
- Source/Engine/Scripting/ManagedCLR/MProperty.h
- Source/Engine/Scripting/Object.cs
- Source/Engine/Scripting/Runtime/DotNet.cpp
- Source/Engine/Scripting/Runtime/None.cpp
- Source/Engine/Scripting/Scripting.cpp
- Source/Engine/Scripting/Scripting.h
- Source/Engine/Scripting/ScriptingObject.cpp
- Source/Engine/Scripting/ScriptingObject.h
- Source/Engine/Scripting/ScriptingType.h
- Source/Tools/Flax.Build/Bindings/ApiTypeInfo.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cache.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cpp.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs
- Source/Tools/Flax.Build/Bindings/ClassStructInfo.cs
- Source/Tools/Flax.Build/Bindings/EnumInfo.cs
- Source/Tools/Flax.Build/Bindings/EventInfo.cs
- Source/Tools/Flax.Build/Bindings/FieldInfo.cs
- Source/Tools/Flax.Build/Bindings/FileInfo.cs
- Source/Tools/Flax.Build/Bindings/FunctionInfo.cs
- Source/Tools/Flax.Build/Bindings/InheritanceInfo.cs
- Source/Tools/Flax.Build/Bindings/LangType.cs
- Source/Tools/Flax.Build/Bindings/MemberInfo.cs
- Source/Tools/Flax.Build/Bindings/ModuleInfo.cs
- Source/Tools/Flax.Build/Bindings/PropertyInfo.cs
- Source/Tools/Flax.Build/Bindings/StructureInfo.cs
- Source/Tools/Flax.Build/Bindings/TypeInfo.cs
- Source/Tools/Flax.Build/Bindings/TypedefInfo.cs
- Source/Tools/Flax.Build/Build/Plugins/VisualScriptingPlugin.cs

</details>



The Core Architecture of Flax Engine defines the foundational systems that enable the engine to run across multiple platforms while providing unified scripting interfaces. This document focuses on the platform abstraction layer, native interoperability between C# and C++, the code generation system, and foundational data types.

## Overview

Flax Engine uses a layered architecture that separates platform-specific implementation details from the engine's core functionality. At the foundation, it provides mechanisms for efficient communication between the native C++ code (performance-critical systems) and the managed C# environment (game logic and scripting).

```mermaid
flowchart TD
    Engine["ScriptingService"] --> Platform["Platform"]
    Engine --> Interop["NativeInterop"]
    Engine --> CodeGen["BindingsGenerator"]
    Engine --> CoreTypes["Variant"]
    
    Platform --> Windows["PlatformBase"]
    Interop --> Marshalling["ManagedHandle"]
    CodeGen --> Parsing["ModuleInfo"]
    CoreTypes --> Variant["VariantType"]
```

Sources: [Source/Engine/Scripting/Scripting.cpp:177-218](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs:9-15](), [Source/Engine/Core/Types/Variant.h:169-174]()

## Native Interoperability System

The native interoperability system bridges C# and C++ code, handling data conversion, memory management, and function calls between the two language environments. It provides a Mono-like API for native code to access the managed runtime, especially when using modern .NET (CoreCLR).

Key components include:
- `ManagedHandle`: A system for tracking managed objects in native code using GCHandles [Source/Engine/Engine/NativeInterop.cs:34-50]().
- Marshalling: Specialized logic for converting strings, arrays, and complex structures between native and managed memory [Source/Engine/Engine/NativeInterop.Marshallers.cs:1-100]().
- `ScriptingObject`: The base class for all engine objects that exist in both C++ and C# [Source/Engine/Scripting/ScriptingObject.h:91-104]().

### Runtime Object Mapping
The engine maintains a mapping between native pointers and managed instances to ensure lifecycle consistency.

```mermaid
classDiagram
    class "ScriptingObject" {
        +MGCHandle _gcHandle
        +Guid _id
        +ScriptingTypeHandle _type
        +GetManagedInstance() MObject*
        +CreateManaged() void
    }
    class "NativeInterop" {
        +ScriptingObjectCreate(typeHandle, unmanagedPtr, idPtr) ManagedHandle
        +RegisterNativeLibrary(name, path) void
    }
    class "ManagedHandle" {
        +IntPtr Target
        +ToIntPtr(handle) IntPtr
    }
    ScriptingObject --|> NativeInterop : "Uses for Creation"
    ScriptingObject --> ManagedHandle : "Stores reference via _gcHandle"
```

For details, see [Native Interoperability System](#2.1).

Sources: [Source/Engine/Engine/NativeInterop.cs:28-88](), [Source/Engine/Scripting/ScriptingObject.cpp:91-104](), [Source/Engine/Scripting/Runtime/DotNet.cpp:186-205](), [Source/Engine/Engine/NativeInterop.Unmanaged.cs:18-57]()

## Bindings Generation System

The code generation system automates the creation of bindings between C# and C++ code. It analyzes C++ headers, identifies API-annotated elements (like `API_CLASS` or `API_FUNCTION`), and generates the necessary glue code.

The system consists of:
- Parser: A tokenizer-based system that extracts metadata from C++ headers, handling `API_TAG` parameters and comments for documentation [Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs:11-50](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs:171-196]().
- C# Generator: Produces the managed wrapper classes and P/Invoke signatures, mapping C++ types like `String` to C# `string` [Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs:28-76]().
- C++ Generator: Produces the native side of the internal calls and type registration logic, handling template instantiations and variant conversions [Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cpp.cs:85-147]().

For details, see [Bindings Generation System](#2.2).

Sources: [Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cpp.cs:47-53](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs:171-196](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs:49-76]()

## Core Types and Utilities

Flax provides a robust set of foundational C++ types designed for high performance and seamless integration with the scripting system.

### Variant System
The `Variant` type is a discriminated union that can store various data types, including primitives, math types (`Vector3`, `Quaternion`), and references to `ScriptingObject` or `Asset` [Source/Engine/Core/Types/Variant.h:169-201](). It uses a `VariantType` structure to track the stored data's metadata and scripting type handle [Source/Engine/Core/Types/Variant.h:18-70]().

### Serialization
The engine utilizes a flexible serialization system based on `ISerializable`. It supports binary and JSON formats, with specialized logic for C# object diffing and custom scripting types [Source/Engine/Scripting/ScriptingObject.cpp:38-64](). Core utility functions in `Serialization.h` provide optimized methods for primitives and engine types [Source/Engine/Serialization/Serialization.h:36-214]().

### Math and Transformation
Standard types like `Vector2`/`Vector3`/`Vector4`, `Quaternion`, `Transform`, and `Matrix` are optimized for SIMD and aligned memory, with built-in support for Large Worlds via `Real` type aliasing [Source/Engine/Core/Types/Variant.h:71-82](), [Source/Engine/Core/Types/Variant.cpp:59-83]().

For details, see [Core Types and Utilities](#2.3).

Sources: [Source/Engine/Core/Types/Variant.cpp:38-85](), [Source/Engine/Serialization/Serialization.h:34-214](), [Source/Engine/Core/Types/Variant.h:18-70](), [Source/Engine/Scripting/ScriptingObject.cpp:38-89]()

## Runtime Lifecycle

The engine core manages the lifecycle of the scripting environment, including domain loading, assembly tracking, and object removal.

```mermaid
sequenceDiagram
    participant Engine as "ScriptingService"
    participant MCore as "MCore"
    participant Bin as "BinaryModule"
    
    Engine->>MCore: LoadEngine()
    MCore->>MCore: CreateScriptingAssemblyLoadContext()
    Engine->>Bin: Load()
    Bin->>MCore: RegisterNativeLibrary()
    Note over Engine,Bin: "Scripting environment ready"
```

The `ScriptingService` initializes the .NET runtime [Source/Engine/Scripting/Scripting.cpp:185-191](), creates the scripting domain [Source/Engine/Scripting/Scripting.cpp:201-204](), and handles the registration of internal calls via `registerFlaxEngineInternalCalls` [Source/Engine/Scripting/Scripting.cpp:207](). During shutdown, it ensures all `ScriptingObject` instances are disposed of correctly [Source/Engine/Scripting/Scripting.cpp:117-154]().

Sources: [Source/Engine/Scripting/Scripting.cpp:41-57](), [Source/Engine/Scripting/Scripting.cpp:177-219](), [Source/Engine/Scripting/BinaryModule.cpp:24-32](), [Source/Engine/Scripting/Scripting.cpp:117-154]()

---

# Page: Native Interoperability System

# Native Interoperability System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Engine/NativeInterop.Invoker.cs
- Source/Engine/Engine/NativeInterop.Managed.cs
- Source/Engine/Engine/NativeInterop.Marshallers.cs
- Source/Engine/Engine/NativeInterop.Unmanaged.cs
- Source/Engine/Engine/NativeInterop.cs
- Source/Engine/Scripting/BinaryModule.cpp
- Source/Engine/Scripting/BinaryModule.h
- Source/Engine/Scripting/ManagedCLR/MAssembly.h
- Source/Engine/Scripting/ManagedCLR/MClass.h
- Source/Engine/Scripting/ManagedCLR/MCore.cpp
- Source/Engine/Scripting/ManagedCLR/MCore.h
- Source/Engine/Scripting/ManagedCLR/MEvent.h
- Source/Engine/Scripting/ManagedCLR/MField.h
- Source/Engine/Scripting/ManagedCLR/MMethod.h
- Source/Engine/Scripting/ManagedCLR/MProperty.h
- Source/Engine/Scripting/Object.cs
- Source/Engine/Scripting/Runtime/DotNet.cpp
- Source/Engine/Scripting/Runtime/None.cpp
- Source/Engine/Scripting/Scripting.cpp
- Source/Engine/Scripting/Scripting.h
- Source/Engine/Scripting/ScriptingObject.cpp
- Source/Engine/Scripting/ScriptingObject.h
- Source/Engine/Scripting/ScriptingType.h
- Source/Tools/Flax.Build/Build/Plugins/VisualScriptingPlugin.cs

</details>



The Native Interoperability system in the Flax Engine serves as the essential runtime bridge that facilitates seamless communication and data exchange between the managed C# scripting environment and the native C++ engine core. It enables managed code (C#) and native code (C++) to interoperate reliably and efficiently during runtime, supporting object lifecycle management, data marshalling, and method invocation across the language boundary.

---

## System Overview

The interoperability system connects various subsystems and runtime layers using specialized abstractions to handle the memory and execution model differences between .NET and C++.

Diagram: System Overview Architecture (`NativeInterop` and `MCore`)
```mermaid
flowchart TB
    subgraph "Native C++ Space"
        MCore["MCore (Source/Engine/Scripting/ManagedCLR/MCore.cpp)"]
        DotNet["DotNet.cpp (Source/Engine/Scripting/Runtime/DotNet.cpp)"]
        ScriptingObjectNative["ScriptingObject (Source/Engine/Scripting/ScriptingObject.h)"]
    end
    
    subgraph "Interoperability Bridge"
        NativeInterop["NativeInterop.cs (Source/Engine/Engine/NativeInterop.cs)"]
        ManagedHandle["ManagedHandle (Source/Engine/Engine/NativeInterop.Managed.cs)"]
        ManagedArray["ManagedArray (Source/Engine/Engine/NativeInterop.Managed.cs)"]
        Marshallers["ManagedHandleMarshaller (Source/Engine/Engine/NativeInterop.Marshallers.cs)"]
    end
    
    subgraph "Managed C# Space"
        ScriptingObjectManaged["Object (Source/Engine/Scripting/Object.cs)"]
        GameScripts["Game Scripts"]
    end
    
    MCore <--> NativeInterop
    DotNet <--> NativeInterop
    NativeInterop <--> Marshallers
    NativeInterop <--> ManagedHandle
    NativeInterop <--> ManagedArray
    
    ScriptingObjectNative <--> ScriptingObjectManaged
    ScriptingObjectManaged <--> GameScripts
```
Sources: [Source/Engine/Engine/NativeInterop.cs:22-29](), [Source/Engine/Scripting/ManagedCLR/MCore.cpp:3-24](), [Source/Engine/Scripting/Runtime/DotNet.cpp:1-61]()

- **MCore** provides the low-level native interface to the .NET runtime (CoreCLR or Mono) [Source/Engine/Scripting/ManagedCLR/MCore.cpp:3-24]().
- **NativeInterop** is the central C# static class providing a "Mono-like" API for native code to access the managed runtime [Source/Engine/Engine/NativeInterop.cs:22-29]().
- **ManagedHandle** and **ManagedArray** provide safe wrappers for managed memory accessed by C++ [Source/Engine/Engine/NativeInterop.Managed.cs:22-24]().

Sources: [Source/Engine/Engine/NativeInterop.cs:22-29](), [Source/Engine/Scripting/ManagedCLR/MCore.cpp:3-24](), [Source/Engine/Scripting/Runtime/DotNet.cpp:1-61]()

---

## ManagedHandle: Reference Tracking and Pooling

`ManagedHandle` is a crucial low-level abstraction encapsulating references to managed objects (similar to .NET GCHandles) used on the native side. It allows native code to hold references to managed objects safely, controlling garbage collection behavior.

Diagram: ManagedHandle Structure and Pooling
```mermaid
classDiagram
    class ManagedHandle {
        +"IntPtr" handle
        +"bool" IsAllocated
        +"object" Target
        +"void" Free()
        +"static ManagedHandle" Alloc(object value, GCHandleType type)
        +"static ManagedHandle" FromIntPtr(IntPtr ptr)
        +"static IntPtr" ToIntPtr(ManagedHandle handle)
    }
    
    class ManagedArray {
        -ManagedHandle _managedHandle
        -"IntPtr" _unmanagedData
        +"void" WrapArray(Array arr, Type arrayType)
        +"void" Free()
    }
    
    ManagedHandle --> ManagedArray : "manages lifetime"
```
Sources: [Source/Engine/Engine/NativeInterop.Managed.cs:22-116]()

- **GCHandle Management**: Wraps standard `GCHandle` to provide different reference types: `Normal` (prevents GC), `Weak` (allows GC), and `Pinned` (prevents relocation) [Source/Engine/Engine/NativeInterop.Managed.cs:109]().
- **Pooling**: To reduce the overhead of allocating handles, the engine uses pooled dictionary structures to recycle handles for common object types [Source/Engine/Engine/NativeInterop.Managed.cs:32-74]().
- **Native Conversion**: Handles can be converted to/from `IntPtr`, allowing them to be passed as opaque pointers to C++ [Source/Engine/Engine/NativeInterop.cs:34-35]().

Sources: [Source/Engine/Engine/NativeInterop.Managed.cs:22-116](), [Source/Engine/Engine/NativeInterop.cs:34-40]()

---

## Marshalling System

Marshalling is the process of converting data types between native C++ and managed C# representations. The engine utilizes the `System.Runtime.InteropServices.Marshalling` framework in .NET Core.

| Type Category | Marshalling Strategy | Implementation |
| :--- | :--- | :--- |
| **Blittable** | Direct bit-copy (Memory copy) | `NativeInterop.IsBlittable` [Source/Engine/Engine/NativeInterop.cs:303-310]() |
| **Strings** | ANSI/Unicode conversion | `NativeAllocStringAnsi` [Source/Engine/Engine/NativeInterop.cs:157-169]() |
| **Arrays** | Wrapped via `ManagedArray` | `ManagedArray.WrapPooledArray` [Source/Engine/Engine/NativeInterop.Managed.cs:42-55]() |
| **Objects** | Handle-based lookup | `ManagedHandleMarshaller` [Source/Engine/Engine/NativeInterop.Marshallers.cs:27-54]() |
| **Types** | `TypeHolder` handle | `SystemTypeMarshaller` [Source/Engine/Engine/NativeInterop.Marshallers.cs:173-183]() |

### ManagedArray Wrapper
`ManagedArray` facilitates passing arrays between managed and native code efficiently. It can pin a managed array or allocate a native buffer to allow direct C++ access [Source/Engine/Engine/NativeInterop.Managed.cs:22-30]().
- **WrapPooledArray**: Pins an existing managed array and returns a handle for native use [Source/Engine/Engine/NativeInterop.Managed.cs:42-55]().
- **AllocateNewArray**: Allocates unmanaged memory for an array and wraps it for managed code [Source/Engine/Engine/NativeInterop.Managed.cs:76-80]().

Sources: [Source/Engine/Engine/NativeInterop.cs:157-169](), [Source/Engine/Engine/NativeInterop.Managed.cs:22-80](), [Source/Engine/Engine/NativeInterop.Marshallers.cs:27-183]()

---

## Scripting Object Lifecycle

The lifecycle of objects that cross the native/managed boundary (derived from `FlaxEngine.Object`) is synchronized using internal fields and GCHandles.

Diagram: Object Lifecycle Sequence with Code Entities (`ScriptingObjectCreate`, `Internal_ManagedInstanceCreated`)
```mermaid
sequenceDiagram
    participant CS as "Object (Source/Engine/Scripting/Object.cs)"
    participant NI as "NativeInterop (Source/Engine/Engine/NativeInterop.cs)"
    participant CPP as "ScriptingObject (Source/Engine/Scripting/ScriptingObject.cpp)"
    
    Note over CS, CPP: "Object Creation (Managed Side)"
    CS->>NI: "Internal_ManagedInstanceCreated"
    NI->>CPP: "ScriptingObjectCreate"
    CPP-->>NI: "unmanagedPtr"
    NI-->>CS: "Bind __unmanagedPtr"
    
    Note over CS, CPP: "Object Destruction"
    CPP->>NI: "ScriptingObjectSetInternalValues(null)"
    NI->>CS: "Clear __unmanagedPtr"
    CS->>NI: "Internal_ManagedInstanceDeleted"
    NI->>CPP: "Cleanup native reference"
```
Sources: [Source/Engine/Scripting/Object.cs:46-67](), [Source/Engine/Engine/NativeInterop.cs:118-128](), [Source/Engine/Scripting/ScriptingObject.cpp:106-123]()

- **Binding**: Managed objects store their native counterpart in `__unmanagedPtr` and their unique ID in `__internalId` [Source/Engine/Scripting/Object.cs:25-31]().
- **Native Access**: C++ uses `ScriptingObjectSetInternalValues` to update the managed object's internal state via `UnsafeAccessor` [Source/Engine/Engine/NativeInterop.cs:119-128]().
- **Destruction**: When a native object is deleted, it triggers `OnManagedInstanceDeleted`, which clears the GCHandle and notifies the managed world [Source/Engine/Scripting/ScriptingObject.cpp:106-123]().

Sources: [Source/Engine/Scripting/Object.cs:25-67](), [Source/Engine/Engine/NativeInterop.cs:112-128](), [Source/Engine/Scripting/ScriptingObject.cpp:91-123]()

---

## Method Invocation

The engine supports bidirectional method calls between C++ and C# using static method pointers and delegate caching.

### NativeInterop and ManagedCLR Abstractions
- **Native to Managed**: C++ calls managed methods using `CallStaticMethod`. It retrieves function pointers via `GetStaticMethodPointer` [Source/Engine/Scripting/Runtime/DotNet.cpp:184-199]().
- **Managed to Native**: C# calls native functions via `[LibraryImport]` or `[DllImport]`. The `NativeLibraryImportResolver` resolves library paths at runtime [Source/Engine/Engine/NativeInterop.cs:62-74]().

### Delegate Caching
`NativeInterop` maintains a `cachedDelegates` collection to avoid repeated garbage collection of delegates passed to native code as function pointers [Source/Engine/Engine/NativeInterop.cs:38-48]().

```cpp
// Example: Native code calling a managed static method
void RegisterNativeLibrary(const char* moduleName, const Char* modulePath)
{
    static void* RegisterNativeLibraryPtr = GetStaticMethodPointer(TEXT("RegisterNativeLibrary"));
    CallStaticMethod<void, const char*, const Char*>(RegisterNativeLibraryPtr, moduleName, modulePath);
}
```
[Source/Engine/Scripting/Runtime/DotNet.cpp:201-206]()

Sources: [Source/Engine/Scripting/Runtime/DotNet.cpp:184-206](), [Source/Engine/Engine/NativeInterop.cs:38-74]()

---

## Runtime Initialization

The system initializes by setting up the .NET host (CoreCLR or Mono) and configuring the `NativeInterop` bridge.

1. **Host Initialization**: `MCore::LoadEngine` starts the .NET runtime [Source/Engine/Scripting/Scripting.cpp:185-189]().
2. **Context Creation**: `MCore::CreateScriptingAssemblyLoadContext` creates the isolation boundary for game scripts [Source/Engine/Scripting/Scripting.cpp:191]().
3. **Interop Setup**: `NativeInterop.Init` is called via `UnmanagedCallersOnly` to set up DLL resolvers and culture settings [Source/Engine/Engine/NativeInterop.cs:76-88]().
4. **Internal Calls**: `registerFlaxEngineInternalCalls` binds native C++ functions to managed methods marked as `InternalCall` [Source/Engine/Scripting/Scripting.cpp:207]().

Sources: [Source/Engine/Scripting/Scripting.cpp:177-219](), [Source/Engine/Engine/NativeInterop.cs:76-88]()

---

# Page: Bindings Generation System

# Bindings Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Tools/Flax.Build/Bindings/ApiTypeInfo.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cache.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cpp.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs
- Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs
- Source/Tools/Flax.Build/Bindings/ClassStructInfo.cs
- Source/Tools/Flax.Build/Bindings/EnumInfo.cs
- Source/Tools/Flax.Build/Bindings/EventInfo.cs
- Source/Tools/Flax.Build/Bindings/FieldInfo.cs
- Source/Tools/Flax.Build/Bindings/FileInfo.cs
- Source/Tools/Flax.Build/Bindings/FunctionInfo.cs
- Source/Tools/Flax.Build/Bindings/InheritanceInfo.cs
- Source/Tools/Flax.Build/Bindings/LangType.cs
- Source/Tools/Flax.Build/Bindings/MemberInfo.cs
- Source/Tools/Flax.Build/Bindings/ModuleInfo.cs
- Source/Tools/Flax.Build/Bindings/PropertyInfo.cs
- Source/Tools/Flax.Build/Bindings/StructureInfo.cs
- Source/Tools/Flax.Build/Bindings/TypeInfo.cs
- Source/Tools/Flax.Build/Bindings/TypedefInfo.cs

</details>



## Purpose and Scope
The Bindings Generation System is a build-time code generator in `Flax.Build` that creates interoperability glue code between C++ native code and C# managed code. It parses C++ header files marked with special API annotation macros (such as `API_CLASS`, `API_FUNCTION`, `API_PROPERTY`) and generates:
- C++ wrapper functions (`CppInternalCalls` / `_ManagedWrapper`) that can be called from managed code.
- C# P/Invoke declarations and type-safe wrapper methods (`BindingsGenerator.CSharp.cs`).
- Marshalling code to convert data structures between native and managed representations (`TypeInfo`, `StructureInfo`).

For information about the runtime bridge that uses this generated code, see Native Interoperability System. For information about network-specific code generation, see RPC and Serialization.

Sources: `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs:15-18]()`, `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:13-36]()`

---

## Architecture Overview
The bindings generation system operates in three main phases during the build process managed by `BindingsGenerator`:

Title: Bindings Generation Pipeline ("BindingsGenerator")
```mermaid
graph TB
    subgraph "Input: Source Code"
        Headers["C++ Header Files<br/>(SourceFiles/*.h)"]
    end
    
    subgraph "Phase 1: Parsing"
        Tokenizer["BindingsGenerator.Parsing.cs<br/>Tokenizer"]
        Parser["BindingsGenerator.ParseModuleInner<br/>Extract API Declarations"]
        APIModel["ApiTypeInfo / ModuleInfo<br/>Metadata Tree"]
        
        Headers --> Tokenizer
        Tokenizer --> Parser
        Parser --> APIModel
    end
    
    subgraph "Phase 2: Validation & Processing"
        TypeResolver["ApiTypeInfo.Init<br/>Type Resolution"]
        InheritanceChain["ClassStructInfo.Init<br/>Inheritance Chain Analysis"]
        VTableCalc["VirtualClassInfo<br/>VTable Size Calculation"]
        
        APIModel --> TypeResolver
        TypeResolver --> InheritanceChain
        InheritanceChain --> VTableCalc
    end
    
    subgraph "Phase 3: Code Generation"
        CppGen["BindingsGenerator.Cpp.cs<br/>C++ Glue Generator"]
        CSharpGen["BindingsGenerator.CSharp.cs<br/>C# Wrapper Generator"]
        
        VTableCalc --> CppGen
        VTableCalc --> CSharpGen
    end
    
    subgraph "Output: Generated Code"
        CppGlue["*.Bindings.Gen.cpp<br/>(Internal_* functions)"]
        CSharpGlue["*.Bindings.Gen.cs<br/>(P/Invoke declarations)"]
        
        CppGen --> CppGlue
        CSharpGen --> CSharpGlue
    end
    
    subgraph "Build System Integration"
        Cache["BindingsGenerator.Cache.cs<br/>*.Bindings.cache"]
        FlaxBuild["Flax.Build Tool"]
        
        APIModel -.->|Save/Load| Cache
        FlaxBuild -->|Invokes BindingsGenerator.ParseModule| Parser
    end
```

**Key Entry Point**: The `BindingsGenerator.ParseModule` method orchestrates module parsing, cache loading, and build coordination.

Sources: `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs:83-102]()`, `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs:1-50]()`, `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cache.cs:19-23]()`

---

## API Macro Tags
The system recognizes preprocessor-like annotation tokens defined in `ApiTokens`:

| Macro Token | Purpose | Code Entity / Constant |
|-------------|---------|------------------------|
| `API_CLASS` | Marks a class for bindings | `ApiTokens.Class` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:16]()` |
| `API_STRUCT` | Marks a structure for bindings | `ApiTokens.Struct` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:17]()` |
| `API_ENUM` | Marks an enumeration for bindings | `ApiTokens.Enum` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:15]()` |
| `API_INTERFACE` | Marks an interface for bindings | `ApiTokens.Interface` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:18]()` |
| `API_FUNCTION` | Marks a function for bindings | `ApiTokens.Function` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:19]()` |
| `API_PROPERTY` | Marks a property (getter/setter) | `ApiTokens.Property` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:20]()` |
| `API_FIELD` | Marks a field for bindings | `ApiTokens.Field` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:21]()` |
| `API_EVENT` | Marks an event for bindings | `ApiTokens.Event` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:22]()` |
| `API_TYPEDEF` | Creates a type alias | `ApiTokens.Typedef` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:24]()` |
| `API_INJECT_CODE` | Injects custom code | `ApiTokens.InjectCode` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:25]()` |
| `API_AUTO_SERIALIZATION` | Enables automatic serialization | `ApiTokens.AutoSerialization` `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:26]()` |

Tag parameters are parsed via `ParseTagParameters` to extract key-value attributes (`TagParameter`) affecting code generation.

Sources: `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:13-36]()`, `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs:171-214]()`

---

## Parsing Phase and Metadata Model

### Tokenization and Parsing Flow
Title: Bindings Parsing Execution Flow ("BindingsGenerator.ParseModule")
```mermaid
sequenceDiagram
    participant Build as "Flax.Build"
    participant Parser as "BindingsGenerator"
    participant Tokenizer as "Tokenizer"
    participant Context as "ParsingContext"
    participant API as "ApiTypeInfo"
    
    Build->>Parser: ParseModule(buildData, module, options)
    Parser->>Parser: LoadCache(ref moduleInfo, ...)
    
    alt Cache Valid
        Parser->>API: Load binary cache via IBindingsCache.Read
    else Cache Invalid
        loop For each header file
            Parser->>Tokenizer: Tokenizer(headerContents)
            Tokenizer->>Parser: Token stream
            
            loop Process tokens
                Parser->>Context: ScopeTypeStack / NextToken()
                
                alt Token is API_CLASS
                    Parser->>API: Create ClassInfo
                else Token is API_FUNCTION
                    Parser->>API: Create FunctionInfo
                else Token is API_FIELD
                    Parser->>API: Create FieldInfo
                end
            end
        end
        
        Parser->>API: Init(buildData) (Resolve types & Inheritance)
        Parser->>Parser: SaveCache (IBindingsCache.Write)
    end
    
    Parser->>Build: Return ModuleInfo
```

The `ParsingContext` struct tracks lexical state, including `ScopeTypeStack` for nested type scoping and `CurrentAccessLevel` for public/protected visibility.

Sources: `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs:11-50]()`, `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs:83-160]()`

### Type Parsing and Representation (`TypeInfo`)
The `TypeInfo` class parses and represents C++ data types, qualifiers, and nested generic parameters.

Title: Type Signature Representation ("TypeInfo")
```mermaid
graph LR
    Input["C++ Type String<br/>'const Vector3&'"] --> Parse["TypeInfo.FromString"]
    Parse --> Model["TypeInfo Object"]
    Model --> Props["Type = 'Vector3'<br/>IsConst = true<br/>IsRef = true<br/>IsPtr = false"]
```

Key features handled by `TypeInfo`:
- Const qualification (`IsConst`) `[Source/Tools/Flax.Build/Bindings/TypeInfo.cs:17-190]()`
- References and pointer types (`IsRef`, `IsPtr`) `[Source/Tools/Flax.Build/Bindings/TypeInfo.cs:18-197]()`
- Generic template arguments (`GenericArgs`) `[Source/Tools/Flax.Build/Bindings/TypeInfo.cs:25-80]()`
- Fixed-size arrays (`IsArray`, `ArraySize`) `[Source/Tools/Flax.Build/Bindings/TypeInfo.cs:21-23]()`

Sources: `[Source/Tools/Flax.Build/Bindings/TypeInfo.cs:14-119]()`, `[Source/Tools/Flax.Build/Bindings/TypeInfo.cs:183-195]()`

### API Representation Hierarchy (`ApiTypeInfo`)
Parsed API elements form a hierarchical tree rooted at `ModuleInfo` and composed of `ApiTypeInfo` subclasses:

| Class | Purpose | Source File |
|-------|---------|-------------|
| `ApiTypeInfo` | Base metadata class for all parsed types | `[Source/Tools/Flax.Build/Bindings/ApiTypeInfo.cs:13]()` |
| `ModuleInfo` | Root container for binary modules | `[Source/Tools/Flax.Build/Bindings/ModuleInfo.cs:11]()` |
| `ClassInfo` | Represents classes (`API_CLASS`) | `[Source/Tools/Flax.Build/Bindings/ClassInfo.cs]()` |
| `StructureInfo` | Represents structs (`API_STRUCT`) | `[Source/Tools/Flax.Build/Bindings/StructureInfo.cs:12]()` |
| `FunctionInfo` | Represents methods (`API_FUNCTION`) | `[Source/Tools/Flax.Build/Bindings/FunctionInfo.cs:11]()` |
| `FieldInfo` | Represents fields (`API_FIELD`) | `[Source/Tools/Flax.Build/Bindings/FieldInfo.cs]()` |
| `PropertyInfo` | Represents properties (`API_PROPERTY`) | `[Source/Tools/Flax.Build/Bindings/PropertyInfo.cs]()` |

During the `Init` phase (`ApiTypeInfo.Init`), types resolve their inheritance chains via `BindingsGenerator.FindApiTypeInfo` to populate base classes and interfaces.

Sources: `[Source/Tools/Flax.Build/Bindings/ApiTypeInfo.cs:107-127]()`, `[Source/Tools/Flax.Build/Bindings/ClassStructInfo.cs:24-51]()`

---

## Code Generation Pipeline

### C++ Glue Generation (`BindingsGenerator.Cpp.cs`)
The C++ generator outputs wrapper implementations that bridge native execution with managed callbacks and internal calls.
- **Internal Calls**: Generates static glue functions accepting marshaled parameters (`GenerateCppWrapperNativeToManagedParam`).
- **Virtual Overrides**: Generates virtual wrapper functions with suffixes like `_ManagedWrapper` to forward native calls into C# overrides (`ScriptingLangInfo`).

Sources: `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cpp.cs:31-53]()`, `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cpp.cs:104-146]()`

### C# Wrapper Generation (`BindingsGenerator.CSharp.cs`)
The C# generator maps native types to managed equivalents using lookup dictionaries such as `CSharpNativeToManagedBasicTypes` and `CSharpNativeToManagedDefault`. It generates P/Invoke method signatures and parameter marshalling logic based on whether parameters are passed by reference (`UsePassByReference`).

Sources: `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs:26-76]()`, `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs:163-224]()`

---

## Caching and POD Detection

### Caching System (`BindingsGenerator.Cache.cs`)
To prevent redundant parsing overhead, `BindingsGenerator` serializes parsed `ModuleInfo` trees into binary cache files (`*.Bindings.cache`).
- **Cache Version**: Defined by `CacheVersion = 23`.
- **Serialization Interface**: Implemented via `IBindingsCache.Write` and `IBindingsCache.Read`.
- **Determinism**: Header files are sorted prior to processing to guarantee stable cache keys.

Sources: `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cache.cs:13-23]`, `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs:148-159]()`

### Plain Old Data (POD) Detection (`StructureInfo.cs`)
The bindings system automatically evaluates whether structures qualify as Plain Old Data (`IsPod`) to optimize memory copying and marshalling. A structure is POD if:
1. It is not a template (`IsTemplate == false`).
2. It has no implemented interfaces (`Interfaces == null` or empty).
3. All of its non-static fields are POD types.
4. Its base type (if any) is also POD.

Sources: `[Source/Tools/Flax.Build/Bindings/StructureInfo.cs:25-68]()`, `[Source/Tools/Flax.Build/Bindings/TypeInfo.cs:101-119]()`

---

Sources:
- `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs]()`
- `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Api.cs]()`
- `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Parsing.cs]()`
- `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cpp.cs]()`
- `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs]()`
- `[Source/Tools/Flax.Build/Bindings/BindingsGenerator.Cache.cs]()`
- `[Source/Tools/Flax.Build/Bindings/ApiTypeInfo.cs]()`
- `[Source/Tools/Flax.Build/Bindings/ClassStructInfo.cs]()`
- `[Source/Tools/Flax.Build/Bindings/StructureInfo.cs]()`
- `[Source/Tools/Flax.Build/Bindings/TypeInfo.cs]()`

---

# Page: Core Types and Utilities

# Core Types and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Cooker/GameCooker.cs
- Source/Editor/ProjectInfo.cpp
- Source/Engine/CSG/CSGBuilder.cpp
- Source/Engine/Content/AssetReference.h
- Source/Engine/Content/SoftAssetReference.h
- Source/Engine/Content/WeakAssetReference.h
- Source/Engine/ContentExporters/ExportModel.cpp
- Source/Engine/Core/Collections/Array.h
- Source/Engine/Core/Collections/BitArray.h
- Source/Engine/Core/Collections/ChunkedArray.h
- Source/Engine/Core/Collections/Dictionary.h
- Source/Engine/Core/Collections/HashSet.h
- Source/Engine/Core/Collections/HashSetBase.h
- Source/Engine/Core/Collections/RingBuffer.h
- Source/Engine/Core/Delegate.h
- Source/Engine/Core/Log.cpp
- Source/Engine/Core/Log.h
- Source/Engine/Core/Math/Double2.cs
- Source/Engine/Core/Math/Double3.cs
- Source/Engine/Core/Math/Double4.cs
- Source/Engine/Core/Math/Float2.cs
- Source/Engine/Core/Math/Float3.cs
- Source/Engine/Core/Math/Float4.cs
- Source/Engine/Core/Math/Int2.cs
- Source/Engine/Core/Math/Int3.cs
- Source/Engine/Core/Math/Int4.cs
- Source/Engine/Core/Math/Quaternion.cpp
- Source/Engine/Core/Math/Quaternion.cs
- Source/Engine/Core/Math/Quaternion.h
- Source/Engine/Core/Math/Transform.cpp
- Source/Engine/Core/Math/Transform.cs
- Source/Engine/Core/Math/Transform.h
- Source/Engine/Core/Math/Vector2.cpp
- Source/Engine/Core/Math/Vector2.cs
- Source/Engine/Core/Math/Vector2.h
- Source/Engine/Core/Math/Vector3.cpp
- Source/Engine/Core/Math/Vector3.cs
- Source/Engine/Core/Math/Vector3.h
- Source/Engine/Core/Math/Vector4.cpp
- Source/Engine/Core/Math/Vector4.cs
- Source/Engine/Core/Math/Vector4.h
- Source/Engine/Core/Memory/Allocation.cpp
- Source/Engine/Core/Memory/Allocation.h
- Source/Engine/Core/Memory/AllocationUtils.h
- Source/Engine/Core/Memory/ArenaAllocation.h
- Source/Engine/Core/Memory/CrtAllocator.h
- Source/Engine/Core/Memory/Memory.h
- Source/Engine/Core/ObjectsRemovalService.cpp
- Source/Engine/Core/ObjectsRemovalService.h
- Source/Engine/Core/Templates.h
- Source/Engine/Core/Types/BaseTypes.h
- Source/Engine/Core/Types/DataContainer.h
- Source/Engine/Core/Types/Guid.cpp
- Source/Engine/Core/Types/String.cpp
- Source/Engine/Core/Types/String.h
- Source/Engine/Core/Types/StringBuilder.h
- Source/Engine/Core/Types/StringView.cpp
- Source/Engine/Core/Types/StringView.h
- Source/Engine/Core/Types/Variant.cpp
- Source/Engine/Core/Types/Variant.h
- Source/Engine/Core/Types/Version.cpp
- Source/Engine/Graphics/Models/MaterialSlot.h
- Source/Engine/GraphicsDevice/DirectX/DX11/GraphicsDeviceDX11.Build.cs
- Source/Engine/Navigation/NavCrowd.cpp
- Source/Engine/Navigation/NavCrowd.h
- Source/Engine/Platform/Base/StringUtilsBase.cpp
- Source/Engine/Platform/Defines.h
- Source/Engine/Platform/StringUtils.h
- Source/Engine/Platform/Unix/UnixStringUtils.cpp
- Source/Engine/Platform/Win32/Win32FileSystem.cpp
- Source/Engine/Platform/Win32/Win32StringUtils.cpp
- Source/Engine/Platform/Windows/WindowsClipboard.cpp
- Source/Engine/Renderer/Lightmaps.h
- Source/Engine/Renderer/RenderListBuffer.h
- Source/Engine/Scripting/Attributes/EnumStringAttribute.cs
- Source/Engine/Scripting/ManagedCLR/MUtils.cpp
- Source/Engine/Scripting/ManagedCLR/MUtils.h
- Source/Engine/Scripting/ScriptingObjectReference.h
- Source/Engine/Scripting/SoftObjectReference.h
- Source/Engine/Serialization/JsonCustomSerializers/ExtendedDefaultContractResolver.cs
- Source/Engine/Serialization/JsonWriter.cpp
- Source/Engine/Serialization/JsonWriter.h
- Source/Engine/Serialization/MemoryReadStream.h
- Source/Engine/Serialization/MemoryWriteStream.h
- Source/Engine/Serialization/ReadStream.h
- Source/Engine/Serialization/Serialization.cpp
- Source/Engine/Serialization/Serialization.h
- Source/Engine/Serialization/SerializationFwd.h
- Source/Engine/Serialization/Stream.cpp
- Source/Engine/Serialization/Stream.h
- Source/Engine/Serialization/WriteStream.h
- Source/Engine/Tests/TestCollections.cpp
- Source/Engine/Tests/TestScripting.cpp
- Source/Engine/Tests/TestScripting.cs
- Source/Engine/Tests/TestScripting.h
- Source/Engine/Threading/ConcurrentDictionary.h
- Source/Engine/Utilities/Encryption.cpp
- Source/Engine/Utilities/StringConverter.h
- Source/ThirdParty/rapidjson/writer.h
- Source/Tools/Flax.Build/Bindings/ClassInfo.cs

</details>



This page documents the foundational data types and utility structures used throughout the Flax Engine. These types are designed for high performance, cross-platform compatibility, and seamless interoperability between C++ and C#.

## Variant and VariantType

The `Variant` system provides a container for values of different types, similar to `std::variant` or `object` in C#. It is the primary vehicle for property animation, visual scripting data flow, and generic serialization.

### Variant Implementation
A `Variant` consists of a `VariantType` and a union containing the data. For types larger than 24 bytes (the size of `AsData`), it stores a pointer to heap-allocated memory [Source/Engine/Core/Types/Variant.h:170-201]().

*   **In-built Types**: Includes primitives (bool, int, float), math types (Vector3, Quaternion, Transform), and engine types (Asset, ScriptingObject) [Source/Engine/Core/Types/Variant.h:20-82]().
*   **TypeName**: For complex types like Structures or Enums, `VariantType` stores a string name to identify the specific scripting type [Source/Engine/Core/Types/Variant.h:105]().
*   **Managed Interop**: The engine provides utilities in `MUtils` to convert between native `Variant` and managed `System.Object` [Source/Engine/Scripting/ManagedCLR/MUtils.cpp:171-224]().

### Variant Type Mapping
| C++ Variant Type | C# Equivalent | Notes |
| :--- | :--- | :--- |
| `Int` | `System.Int32` | [Source/Engine/Core/Types/Variant.cpp:46]() |
| `Float3` | `FlaxEngine.Float3` | [Source/Engine/Core/Types/Variant.cpp:60]() |
| `Vector3` | `FlaxEngine.Vector3` | Aliased based on `USE_LARGE_WORLDS` [Source/Engine/Core/Types/Variant.h:79]() |
| `Blob` | `System.Byte[]` | Binary data container [Source/Engine/Core/Types/Variant.cpp:57]() |

Sources: [Source/Engine/Core/Types/Variant.h:15-201](), [Source/Engine/Core/Types/Variant.cpp:38-85](), [Source/Engine/Scripting/ManagedCLR/MUtils.cpp:171-230]()

## Strings and String Views

Flax uses UTF-16 encoding for strings (`Char` is `typedef char16_t`) to ensure compatibility with .NET and Windows APIs.

### String Classes
1.  **String**: A dynamic, null-terminated UTF-16 string with an internal buffer. It supports copy-on-write and various formatting utilities [Source/Engine/Core/Types/String.h:40]().
2.  **StringView**: A non-owning reference to a string buffer (pointer + length). Used to avoid allocations during string parsing [Source/Engine/Core/Types/StringView.h:15]().
3.  **StringAnsi**: A dynamic ASCII/UTF-8 string used primarily for internal identifiers and interop with libraries that don't support Unicode [Source/Engine/Core/Types/String.h:10]().

Sources: [Source/Engine/Core/Types/String.h:5-50](), [Source/Engine/Core/Types/StringView.h:10-30]()

## Math Types

Flax Math types are designed to be binary-compatible between C++ and C#.

### Vector and Large Worlds
The engine supports "Large Worlds" via the `USE_LARGE_WORLDS` define. When enabled, the standard `Real` type switches from `float` to `double` [Source/Engine/Core/Math/Vector3.cs:3-9]().

*   **Vector2/3/4**: Standard mathematical vectors. C++ versions are templated (e.g., `Vector3Base<T>`) with `Float3`, `Double3`, and `Int3` aliases [Source/Engine/Core/Math/Vector3.h:13-17]().
*   **Quaternion**: Represents rotation in 3D space [Source/Engine/Core/Math/Quaternion.h:15]().
*   **Transform**: Combines `Translation` (Vector3), `Orientation` (Quaternion), and `Scale` (Float3) [Source/Engine/Core/Math/Transform.h:15]().

### Data Layout: Vector3 Interop
Title: Vector3 Memory Layout Bridge
```mermaid
classDiagram
    class Vector3Base {
        +T X
        +T Y
        +T Z
        +T Raw[3]
    }
    class Vector3 {
        +Real X
        +Real Y
        +Real Z
    }
    note for Vector3Base "Source/Engine/Core/Math/Vector3.h"
    note for Vector3 "Source/Engine/Core/Math/Vector3.cs"
    Vector3Base <--> Vector3 : Binary Compatible (Sequential Layout)
```
Sources: [Source/Engine/Core/Math/Vector3.h:13-43](), [Source/Engine/Core/Math/Vector3.cs:65-98](), [Source/Engine/Core/Math/Transform.h:10-25]()

## Collections

Flax provides a set of custom collection templates optimized for engine use cases, avoiding the overhead of STL.

### Key Collections
*   **Array<T, AllocationType>**: A dynamic array. Supports custom allocators (Heap, Stack, Fixed) [Source/Engine/Core/Collections/Array.h:17]().
*   **Dictionary<Key, Value, AllocationType>**: A hash map implementation using open addressing and linear probing [Source/Engine/Core/Collections/Dictionary.h:155]().
*   **HashSet<T, AllocationType>**: An unordered set of unique values [Source/Engine/Core/Collections/HashSet.h:128]().

### Dictionary Architecture
Title: Dictionary Internal Storage
```mermaid
graph TD
    subgraph "Dictionary[Key,Value]"
        A["HashSetBase"] --> B["AllocationData _allocation"]
        A --> C["int32 _elementsCount"]
        A --> D["Bucket* _table"]
    end
    subgraph "DictionaryBucket"
        D --> E["KeyType Key"]
        D --> F["ValueType Value"]
        D --> G["HashSetBucketState _state"]
    end
```
Sources: [Source/Engine/Core/Collections/Array.h:16-30](), [Source/Engine/Core/Collections/Dictionary.h:14-155](), [Source/Engine/Core/Collections/HashSet.h:10-128]()

## Delegates and Functions

Delegates are used for event handling and callbacks. They support binding to static functions, class members, and lambdas [Source/Engine/Core/Delegate.h:20-25]().

*   **Function<Signature>**: A wrapper for a single callable object. It handles memory for lambdas via a `Lambda` struct and custom allocators [Source/Engine/Core/Delegate.h:62-83]().
*   **Delegate<Params...>**: A thread-safe container for multiple `Function` objects (Multi-cast delegate). It uses a `HashSet` to manage unique bindings [Source/Engine/Core/Delegate.h:22]().

### Function Binding System
Title: Function Binding Architecture
```mermaid
classDiagram
    class Function {
        -void* _callee
        -StubSignature _function
        -Lambda* _lambda
        +Bind(Signature method)
        +Bind(T* callee)
        +Bind(const T& lambda)
    }
    class Lambda {
        +int64 Refs
        +void (*Dtor)(void* callee, Lambda* lambda)
    }
    Function --> Lambda : "manages lifecycle"
    note for Function "Source/Engine/Core/Delegate.h"
```

Sources: [Source/Engine/Core/Delegate.h:5-200]()

## Serialization Utilities

The engine uses a flexible serialization system primarily based on JSON (via `rapidjson`) and binary streams.

### ISerializable Interface
Objects implementing `ISerializable` provide `Serialize` and `Deserialize` methods. The engine provides helper functions in the `Serialization` namespace to handle common types automatically [Source/Engine/Serialization/Serialization.h:34-50]().

*   **SerializeStream**: An abstraction for writing data (JSON writer) [Source/Engine/Serialization/Serialization.h:49]().
*   **DeserializeStream**: An abstraction for reading data (JSON value) [Source/Engine/Serialization/Serialization.h:36]().

### Common Serialization Flow
| Type | Helper Function | Source |
| :--- | :--- | :--- |
| `int32` | `DeserializeInt` | [Source/Engine/Serialization/Serialization.h:36]() |
| `Enum` | `SerializeEnum` / `DeserializeEnum` | [Source/Engine/Serialization/Serialization.h:51-52]() |
| `bool` | `Serialize` / `Deserialize` | [Source/Engine/Serialization/Serialization.h:56-67]() |
| `Vector3` | `Serialize` / `Deserialize` | [Source/Engine/Serialization/Serialization.h:200-210]() |

Sources: [Source/Engine/Serialization/Serialization.h:5-214](), [Source/Engine/Serialization/ISerializeModifier.h:5-15]()

---

# Page: Scene Management

# Scene Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/SceneGraph/Actors/BoxColliderNode.cs
- Source/Editor/SceneGraph/Actors/SpriteRenderNode.cs
- Source/Editor/SceneGraph/Actors/TextRenderNode.cs
- Source/Editor/Utilities/EditorScene.cpp
- Source/Engine/Content/SceneReference.h
- Source/Engine/Core/Math/AABB.h
- Source/Engine/Core/Math/OrientedBoundingBox.cpp
- Source/Engine/Core/Math/OrientedBoundingBox.h
- Source/Engine/Core/Types/LayersMask.cs
- Source/Engine/Core/Types/LayersMask.h
- Source/Engine/Engine/SceneReference.cs
- Source/Engine/Level/Actor.cpp
- Source/Engine/Level/Actor.cs
- Source/Engine/Level/Actor.h
- Source/Engine/Level/Level.cpp
- Source/Engine/Level/Level.cs
- Source/Engine/Level/Level.h
- Source/Engine/Level/Scene/Scene.cpp
- Source/Engine/Level/Scene/Scene.h
- Source/Engine/Level/Scene/SceneCSGData.h
- Source/Engine/Level/Scene/SceneTicking.cpp
- Source/Engine/Level/Scene/SceneTicking.h
- Source/Engine/Level/SceneInfo.h
- Source/Engine/Scripting/Script.cpp
- Source/Engine/Scripting/Script.h

</details>



## Purpose and Scope

Scene Management is the core subsystem responsible for organizing and managing the hierarchical collection of actors (game objects) in Flax Engine. It provides the foundation for loading, saving, and manipulating scenes, maintaining the actor hierarchy, and handling actor lifecycle events. This system serves as the bridge between asset storage and runtime gameplay.

This page covers:
- The `Level` static manager and scene collection.
- Scene loading, unloading, and serialization workflows.
- Actor hierarchy structure and parent-child relationships.
- Scene object factory and deserialization.
- Prefab instancing integration (overview).
- Editor scene tree representation.

For detailed information on specific aspects:
- **Level and Scene System** implementation details: see [Level and Scene System](#3.1)
- **Actor Lifecycle** events and initialization sequences: see [Actor Lifecycle and Hierarchy](#3.2)
- **Prefab System** creation, synchronization, and application: see [Prefab System](#3.3)

---

## System Architecture

The Scene Management system is built around a static `Level` class that maintains a global collection of loaded scenes. Each `Scene` is a specialized `Actor` that serves as the root container for a scene graph hierarchy. The system coordinates scene operations, actor spawning/deletion, and serialization through several key components.

### Scene Management Core Architecture

```mermaid
graph TB
    Level["Level (Static Manager)<br/>Source/Engine/Level/Level.cpp"]
    Scenes["Level::Scenes<br/>Array&lt;Scene*&gt;"]
    Scene["Scene Actor<br/>Source/Engine/Level/Scene/Scene.h"]
    Actor["Actor Hierarchy<br/>Source/Engine/Level/Actor.cpp"]
    SceneObject["SceneObject<br/>Base for Actor & Script"]
    
    Level -->|"Manages"| Scenes
    Scenes -->|"Contains"| Scene
    Scene -->|"Root of"| Actor
    Actor -->|"Children Array"| Actor
    Actor -->|"Inherits"| SceneObject
    Scene -->|"Inherits"| Actor
    
    SceneActions["SceneAction Queue<br/>LevelImpl::_sceneActions"]
    Level -->|"Processes"| SceneActions
    
    LoadScene["LoadSceneAction"]
    UnloadScene["UnloadSceneAction"]
    SpawnActor["SpawnActorAction"]
    DeleteActor["DeleteActorAction"]
    
    SceneActions -->|"Enqueues"| LoadScene
    SceneActions -->|"Enqueues"| UnloadScene
    SceneActions -->|"Enqueues"| SpawnActor
    SceneActions -->|"Enqueues"| DeleteActor
```

Sources: [Source/Engine/Level/Level.h:24-46](), [Source/Engine/Level/Level.cpp:247-248](), [Source/Engine/Level/Actor.h:26-64]()

---

## Core Classes and Responsibilities

The following table summarizes the primary classes involved in scene management:

| Class | File Location | Responsibility |
|-------|--------------|----------------|
| `Level` | [Source/Engine/Level/Level.h:24]() | Static scene manager; maintains `Scenes` collection; processes deferred scene actions; fires scene/actor events. |
| `Scene` | [Source/Engine/Level/Scene/Scene.h:18]() | Root actor for a scene hierarchy; encapsulates scene subsystems like rendering, physics, and ticking. |
| `Actor` | [Source/Engine/Level/Actor.h:26]() | Base class for all scene objects; manages parent-child hierarchy, transforms, active state, and tags. |
| `SceneObject` | [Source/Engine/Level/SceneObject.h]() | Abstract base for `Actor` and `Script`; provides unique IDs, prefab linking, and serialization. |
| `SceneObjectsFactory` | [Source/Engine/Level/SceneObjectsFactory.h:16]() | Factory responsible for spawning and deserializing scene objects from JSON streams. |
| `SceneAction` | [Source/Engine/Level/Level.cpp:104-126]() | Base class for queued deferred scene operations executed during level updates. |

Sources: [Source/Engine/Level/Level.h:24-125](), [Source/Engine/Level/Scene/Scene.h:18-50](), [Source/Engine/Level/Actor.h:26-85](), [Source/Engine/Level/Level.cpp:104-126]()

---

## Scene Loading Pipeline

Scene loading in Flax Engine is implemented as an asynchronous, multi-stage process that can span multiple frames to maintain smooth performance. The `SceneLoader` class orchestrates the loading as a state machine, ensuring that heavy operations are sliced over time.

### Scene Loading State Machine

```mermaid
stateDiagram-v2
    [*] --> Begin
    Begin --> Spawn: Parse JSON, identify objects
    Spawn --> SetupPrefabs: Spawn actors via SceneObjectsFactory
    SetupPrefabs --> SyncNewPrefabs: Link prefab IDs
    SyncNewPrefabs --> Deserialize: Wait for prefab assets to load
    Deserialize --> SyncPrefabs: Deserialize actor properties
    SyncPrefabs --> SetupTransforms: Apply prefab changes
    SetupTransforms --> Initialize: Calculate world transforms
    Initialize --> BeginPlay: Call Initialize on actors
    BeginPlay --> End: Call BeginPlay on actors
    End --> Loaded: Fire SceneLoaded event
    Loaded --> [*]
    
    note right of Spawn
        SceneObjectsFactory::Spawn()
        Creates actors recursively from JSON data
    end note
    
    note right of Deserialize
        SceneObjectsFactory::Deserialize()
        Loads properties & prefab data overrides
    end note
```

Sources: [Source/Engine/Level/Level.cpp:173-243]()

### Scene Loading Context and Time Budget

The loader uses a time budgeting mechanism to spread work over frames. The `TimeSlicer` and `SceneAction::Context` hold this budget, typically controlled by `Level::StreamingFrameBudget` (defaulting to a fraction of the frame time).

```cpp
// Source/Engine/Level/Level.h:56
API_FIELD(Attributes="DebugCommand") static float StreamingFrameBudget;
```

Sources: [Source/Engine/Level/Level.cpp:140-150](), [Source/Engine/Level/Level.h:56]()

---

## Actor Hierarchy Management

Actors in Flax form a hierarchical tree structure. Each `Actor` maintains a list of child actors (`Children`) and a pointer to its parent (`_parent` inherited from `SceneObject`). The tree is rooted in `Scene` objects.

### Actor Hierarchy Diagram

```mermaid
graph TB
    Level["Level::Scenes"]
    Scene1["Scene (Root Actor)"]
    
    Actor1["Actor<br/>_parent = Scene1<br/>Children[0..n]"]
    Actor2["Actor<br/>_parent = Scene1"]
    Actor3["Actor<br/>_parent = Actor1"]
    
    Script1["Script<br/>_parent = Actor1"]
    
    Level -->|"Scenes[0]"| Scene1
    Scene1 -->|"Children[0]"| Actor1
    Scene1 -->|"Children[1]"| Actor2
    Actor1 -->|"Children[0]"| Actor3
    
    Actor1 -.-|"Scripts[0]"| Script1
    
    Actor1 -.->|"_scene"| Scene1
    Actor3 -.->|"_scene"| Scene1
```

Sources: [Source/Engine/Level/Actor.h:63-70](), [Source/Engine/Level/Actor.cpp:139-147]()

### Parent-Child Relationship Operations

Assigning a new parent to an actor (`Actor::SetParent`) involves updating the `Children` arrays of both old and new parents, updating the `_scene` pointer recursively via `SetSceneInHierarchy`, and potentially breaking prefab links.

Sources: [Source/Engine/Level/Actor.cpp:139-147]()

---

## Scene Serialization and Deserialization

Scenes are serialized as JSON assets (`SceneAsset`). The `SceneObjectsFactory` handles the mapping between JSON data and engine objects.

### SceneObjectsFactory: Deserialization Context

The `SceneObjectsFactory::Context` contains state for deserializing scene objects, including prefab ID remapping:

```mermaid
graph LR
    Context["SceneObjectsFactory::Context"]
    
    Modifier["ISerializeModifier<br/>EngineBuild<br/>IdsMapping"]
    Instances["Array&lt;PrefabInstance&gt;<br/>Prefab instances"]
    
    Context -->|"Modifier"| Modifier
    Context -->|"Instances"| Instances
```

Sources: [Source/Engine/Level/Level.cpp:198-209]()

### Scene Object Spawning Process

When spawning objects from JSON, `SceneObjectsFactory` distinguishes between regular actors and prefab instances. Prefab instances trigger a recursive spawn of the prefab's default actors followed by an ID remapping to ensure uniqueness in the scene.

Sources: [Source/Engine/Level/Level.cpp:173-243]()

---

## Prefab System Integration Overview

Scene Management integrates tightly with the Prefab subsystem via `PrefabManager` and asset linking. When a prefab is spawned, the engine loads the `Prefab` asset, creates a unique ID mapping for all objects, spawns the objects using `SceneObjectsFactory`, and synchronizes nested prefabs and overrides.

For a full technical description on prefab application and synchronization, see the child page [Prefab System](#3.3).

Sources: [Source/Engine/Level/Actor.cpp:74-110](), [Source/Engine/Level/Actor.cpp:113-132]()

---

## Actor Lifecycle Events

Actors undergo a well-defined lifecycle managed by the Scene Management system.

| Lifecycle Stage | Key Methods | Purpose |
|-----------------|-------------|---------|
| **Construction** | `Actor()` constructor | Creates native instance, initializes default state. |
| **Initialize** | `Initialize()` | Caches scene and prepares actor internal state. |
| **Begin Play** | `BeginPlay()` | Starts gameplay behavior. |
| **Enable/Disable** | `OnEnable()`, `OnDisable()` | Activates or deactivates actor logic based on hierarchy state. |
| **Delete** | `OnDeleteObject()` | Cleans up native and script instances. |

Sources: [Source/Engine/Level/Actor.cpp:113-132](), [Source/Engine/Level/Actor.cpp:149-177](), [Source/Engine/Level/Actor.cpp:195-212]()

---

## Scene Events and Delegates

The `Level` class broadcasts multiple events to notify about changes to scenes and actors:

### Level Events

| Event | Signature | Description |
|-------|-----------|-------------|
| `ActorSpawned` | `Delegate<Actor*>` | After actor added to scene. |
| `ActorDeleted` | `Delegate<Actor*>` | Before actor removal from scene. |
| `SceneLoading` | `Delegate<Scene*, const Guid&>` | Fired before scene load starts. |
| `SceneLoaded` | `Delegate<Scene*, const Guid&>` | Fired after scene fully loaded. |

Sources: [Source/Engine/Level/Level.h:62-67](), [Source/Engine/Level/Level.h:188-193]()

---

## Key Takeaways

1. **Static `Level` Manager**: Maintains global scene collection and queues scene operations.
2. **Scene Graph Hierarchy**: Actors form parent-child trees rooted in `Scene` objects.
3. **Asynchronous Pipeline**: Loading supports multi-stage, time-budgeted operations via `SceneLoader`.
4. **SceneObjectsFactory**: Unified deserialization and spawning of scene actors and scripts.
5. **Prefab Integration**: Allows prefab assets to instantiate actors with unique ID remapping and override handling.

Sources: [Source/Engine/Level/Level.h](), [Source/Engine/Level/Actor.h](), [Source/Engine/Level/Scene/Scene.h]()

---

For comprehensive details, consult the child pages: [Level and Scene System](#3.1), [Actor Lifecycle and Hierarchy](#3.2), and [Prefab System](#3.3).

---

# Page: Level and Scene System

# Level and Scene System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/Dedicated/LocalizationSettingsEditor.cs
- Source/Editor/CustomEditors/Editors/CultureInfoEditor.cs
- Source/Editor/CustomEditors/Editors/TagEditor.cs
- Source/Editor/Editor.Build.cs
- Source/Editor/SceneGraph/Actors/BoxColliderNode.cs
- Source/Editor/SceneGraph/Actors/SpriteRenderNode.cs
- Source/Editor/SceneGraph/Actors/TextRenderNode.cs
- Source/Editor/Utilities/EditorScene.cpp
- Source/Editor/Windows/Assets/AssetEditorWindow.cs
- Source/Engine/Content/SceneReference.h
- Source/Engine/Core/Math/AABB.h
- Source/Engine/Core/Math/OrientedBoundingBox.cpp
- Source/Engine/Core/Math/OrientedBoundingBox.h
- Source/Engine/Core/Types/LayersMask.cs
- Source/Engine/Core/Types/LayersMask.h
- Source/Engine/Engine/SceneReference.cs
- Source/Engine/Level/Actor.cpp
- Source/Engine/Level/Actor.cs
- Source/Engine/Level/Actor.h
- Source/Engine/Level/Level.cpp
- Source/Engine/Level/Level.cs
- Source/Engine/Level/Level.h
- Source/Engine/Level/Scene/Scene.cpp
- Source/Engine/Level/Scene/Scene.h
- Source/Engine/Level/Scene/SceneCSGData.h
- Source/Engine/Level/Scene/SceneTicking.cpp
- Source/Engine/Level/Scene/SceneTicking.h
- Source/Engine/Level/SceneInfo.h
- Source/Engine/Level/Tags.cpp
- Source/Engine/Level/Tags.cs
- Source/Engine/Level/Tags.h
- Source/Engine/Scripting/Script.cpp
- Source/Engine/Scripting/Script.h
- Source/Engine/Tests/TestLevel.cpp
- Source/FlaxEngine.pch.h
- Source/Tools/Flax.Build/Build/EngineModule.cs
- Source/Tools/Flax.Build/Build/NativeCpp/CompileOutput.cs

</details>



## Purpose and Scope

The Level and Scene System is the core engine subsystem responsible for managing scene collections, loading and unloading scenes, serializing scene data to JSON, and coordinating actor lifecycle across the game. This system provides the foundation for organizing game content into hierarchical scene graphs and managing their state throughout the application lifetime.

For information about actor lifecycle, hierarchy, and parent-child relationships, see Actor Lifecycle and Hierarchy. For prefab instantiation and synchronization, see Prefab System.

Sources: `[Source/Engine/Level/Level.h:21-25]`, `[Source/Engine/Level/Level.cpp:1-25]()`

---

## Overview

The Level system is implemented as a static manager class (`Level`) that maintains a collection of loaded scenes and orchestrates scene-related operations. Each `Scene` is itself an `Actor` that serves as the root of an actor hierarchy. The system handles:

- Loading and unloading scenes from JSON assets.
- Spawning and deleting actors during runtime.
- Serializing scene state to persistent storage.
- Managing scene lifecycle events (loading, loaded, unloading, unloaded).
- Organizing actors into layers for selective rendering and raycasting.
- Thread-safe access to scene collections via `ScenesLock`.

Sources: `[Source/Engine/Level/Level.h:24-58]`, `[Source/Engine/Level/Level.cpp:1-100]()`

---

## Core Components

### Level Class

The `Level` class is a static manager that provides the public API for scene operations. Key members include:

| Member | Type | Description |
|--------|------|-------------|
| `Scenes` | `Array<Scene*>` | Collection of currently loaded scenes `[Source/Engine/Level/Level.h:46]()`. |
| `ScenesLock` | `CriticalSection` | Thread synchronization for scene collection access `[Source/Engine/Level/Level.h:41]()`. |
| `TickEnabled` | `bool` | Controls whether game objects receive update ticks `[Source/Engine/Level/Level.h:51]()`. |
| `StreamingFrameBudget` | `float` | Frame time budget for scene streaming (0.3 = 30% of frame) `[Source/Engine/Level/Level.h:56]()`. |

The `Level` class exposes static methods for scene management:

```cpp
static bool LoadScene(const Guid& id);
static bool UnloadScene(Scene* scene);
static bool SaveScene(Scene* scene);
static bool SpawnActor(Actor* actor, Actor* parent);
static bool DeleteActor(Actor* actor);
```

Sources: `[Source/Engine/Level/Level.h:129-159]`, `[Source/Engine/Level/Level.cpp:271-299]()`

### Scene as Root Actor

`Scene` inherits from `Actor` and serves as the root node for all actors in a scene. The scene hierarchy is established through actor parent-child relationships, with all scene actors ultimately parented to a `Scene` instance.

Each loaded scene is stored in the `Level::Scenes` array and can be accessed by index or searched by ID/name.

Sources: `[Source/Engine/Level/Actor.h:26-50]`, `[Source/Engine/Level/Level.cpp:442-451]`, `[Source/Engine/Level/Scene/Scene.h:1-30]`, `[Source/Engine/Level/Scene/Scene.cpp:69-83]()`

---

## Scene Loading and Unloading

### Scene Loading Flow

Scene loading is implemented as a multi-stage asynchronous process managed by the `SceneLoader` class. This allows scenes to be loaded incrementally over multiple frames to maintain responsive frame rates.

SceneLoader Stages Code-to-Entity Mapping

```mermaid
stateDiagram-v2
    [*] --> Begin: "SceneLoader::OnBegin()"
    Begin --> Spawn: "SceneLoader::OnSpawn()"
    Spawn --> SetupPrefabs: "SceneLoader::OnSetupPrefabs()"
    SetupPrefabs --> SyncNewPrefabs: "SceneLoader::OnSyncNewPrefabs()"
    SyncNewPrefabs --> Deserialize: "SceneLoader::OnDeserialize()"
    Deserialize --> SyncPrefabs: "SceneLoader::OnSyncPrefabs()"
    SyncPrefabs --> SetupTransforms: "SceneLoader::OnSetupTransforms()"
    SetupTransforms --> Initialize: "SceneLoader::OnInitialize()"
    Initialize --> BeginPlay: "SceneLoader::OnBeginPlay()"
    BeginPlay --> End: "SceneLoader::OnEnd()"
    End --> Loaded: "SceneLoader::PostLoad()"
    Loaded --> [*]
```

**SceneLoader Execution Stages Diagram**

Sources: `[Source/Engine/Level/Level.cpp:153-243]()`

| Stage | Description |
|-------|-------------|
| `Begin` | Parse scene metadata and create scene root actor `[Source/Engine/Level/Level.cpp:214]()`. |
| `Spawn` | Spawn all scene objects using `SceneObjectsFactory::Spawn` `[Source/Engine/Level/Level.cpp:215]()`. |
| `SetupPrefabs` | Identify prefab instances and prepare synchronization data `[Source/Engine/Level/Level.cpp:216]()`. |
| `SyncNewPrefabs` | Spawn missing objects from prefabs (for newly added prefab objects) `[Source/Engine/Level/Level.cpp:217]()`. |
| `Deserialize` | Deserialize properties for all spawned objects `[Source/Engine/Level/Level.cpp:218]()`. |
| `SyncPrefabs` | Synchronize prefab instances with prefab assets `[Source/Engine/Level/Level.cpp:219]()`. |
| `SetupTransforms` | Initialize world transforms for all actors `[Source/Engine/Level/Level.cpp:220]()`. |
| `Initialize` | Call `Initialize()` on all scene objects `[Source/Engine/Level/Level.cpp:221]()`. |
| `BeginPlay` | Call `BeginPlay()` on all scene objects to start gameplay `[Source/Engine/Level/Level.cpp:222]()`. |
| `End` | Finalize loading and fire `SceneLoaded` event `[Source/Engine/Level/Level.cpp:223]()`. |

### Asynchronous Loading with Time Budgets

The scene loader supports both synchronous and asynchronous loading modes. In async mode, each stage is allocated a time budget to prevent frame hitches. The `TimeSlicer` utility is used to divide iterative work over data sets in slices limited by time `[Source/Engine/Level/Level.cpp:139-150]()`.

Sources: `[Source/Engine/Level/Level.cpp:153-243]`, `[Source/Engine/Level/Level.cpp:979-1056]()`

### Scene Action Queue

Scene operations (load, unload, save) are queued as `SceneAction` objects and processed during the engine update loop via action processing routines in `LevelImpl` `[Source/Engine/Level/Level.cpp:245-248]()`.

Scene Action Processing Pipeline

```mermaid
graph LR
    API["Level::LoadScene()"] --> Queue["LevelImpl::_sceneActions"]
    Queue --> Flush["flushActions()"]
    Flush --> Execute["SceneAction::Do()"]
    Execute --> Result{"SceneResult"}
    Result -->|Success| Remove["Remove from queue"]
    Result -->|Failed| Remove
    Result -->|Wait| Keep["Keep in queue for next frame"]
```

**Scene Action Queue Processing Diagram**

Sources: `[Source/Engine/Level/Level.cpp:104-126]`, `[Source/Engine/Level/Level.cpp:245-248]()`

---

## Scene Serialization

Scenes are serialized to JSON format. The data container references all scene objects (actors and scripts) in a structured format.

Scene Objects Factory Code Entity Mapping

```mermaid
graph TB
    JSON["ISerializable::DeserializeStream"] --> Spawn["SceneObjectsFactory::Spawn()"]
    Spawn --> TypeLookup["Scripting::FindScriptingType()"]
    TypeLookup --> Create["Create SceneObject instance"]
    
    Create --> PrefabCheck{"Has PrefabID?"}
    PrefabCheck -->|Yes| LoadPrefab["Content::Load<Prefab>()"]
    LoadPrefab --> RecursiveSpawn["Spawn() recursively for prefab"]
    PrefabCheck -->|No| NormalSpawn["Create from TypeName"]
    
    NormalSpawn --> Deserialize["obj->Deserialize(stream)"]
```

**SceneObjectsFactory Processing Diagram**

The factory supports nested prefabs by recursively spawning prefab objects and maintaining ID mappings via `ISerializeModifier` to resolve cross-references correctly `[Source/Engine/Level/Level.cpp:196-220]()`.

Sources: `[Source/Engine/Level/Level.cpp:6-7]`, `[Source/Engine/Level/Actor.cpp:6-7]()`

---

## Actor Management

### Spawning Actors

Actors can be spawned synchronously using `Level::SpawnActor()`. This method links the actor to a parent, initializes the hierarchy, and calls `BeginPlay` `[Source/Engine/Level/Level.cpp:141-152]()`.

Sources: `[Source/Engine/Level/Level.h:141-152]`, `[Source/Engine/Level/Level.cpp:300-342]()`

### Deleting Actors

Actor deletion is handled by `Level::DeleteActor()`, which triggers the object removal service. The `Actor::OnDeleteObject()` method handles unlinking from parents and stopping gameplay logic `[Source/Engine/Level/Actor.cpp:195-213]()`.

Sources: `[Source/Engine/Level/Level.cpp:344-355]`, `[Source/Engine/Level/Actor.cpp:195-213]()`

---

## Layers and Tags System

### Layers

Actors can be assigned to one of 32 layers for selective rendering and raycasting. Layers are identified by index (0-31) `[Source/Engine/Level/Actor.h:87-90]()`.

The `LayersMask` struct represents a selection of layers as a bitmask `[Source/Engine/Core/Types/LayersMask.h]()`.

### Tags

Actors support a collection of `Tag` objects for classification and searching `[Source/Engine/Level/Actor.h:80]()`.

```cpp
API_FUNCTION() bool HasTag(const Tag& tag) const;
API_FUNCTION() void AddTag(const Tag& tag);
```

Sources: `[Source/Engine/Level/Actor.h:129-161]`, `[Source/Engine/Level/Level.cpp:64-82]`, `[Source/Engine/Level/Tags.cpp:42-64]()`

---

## Events and Callbacks

The `Level` class exposes delegates for monitoring scene and actor lifecycle:

| Event | Description |
|-------|-------------|
| `ActorSpawned` | Fired when a new actor is spawned `[Source/Engine/Level/Level.h:62]()`. |
| `ActorDeleted` | Fired when an actor is removed `[Source/Engine/Level/Level.h:67]()`. |
| `SceneLoaded` | Fired when a scene load completes `[Source/Engine/Level/Level.h:208]()`. |
| `SceneUnloaded` | Fired when a scene is removed `[Source/Engine/Level/Level.h:218]()`. |

Sources: `[Source/Engine/Level/Level.h:60-88]`, `[Source/Engine/Level/Level.h:186-223]()`

---

# Page: Actor Lifecycle and Hierarchy

# Actor Lifecycle and Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/Dedicated/MissingScriptEditor.cs
- Source/Editor/CustomEditors/Dedicated/SplineEditor.cs
- Source/Editor/SceneGraph/ActorChildNode.cs
- Source/Editor/SceneGraph/Actors/BoxVolumeNode.cs
- Source/Editor/SceneGraph/Actors/ClothNode.cs
- Source/Editor/SceneGraph/Actors/JointNode.cs
- Source/Editor/SceneGraph/Actors/NavLinkNode.cs
- Source/Editor/SceneGraph/Actors/RigidBodyNode.cs
- Source/Editor/SceneGraph/Actors/SplineNode.cs
- Source/Editor/SceneGraph/LocalSceneGraph.cs
- Source/Editor/SceneGraph/SceneGraphFactory.cs
- Source/Editor/Undo/Actions/AddRemoveScriptAction.cs
- Source/Editor/Windows/GraphicsQualityWindow.cs
- Source/Engine/Core/Types/Span.h
- Source/Engine/Graphics/RenderTask.cpp
- Source/Engine/Graphics/RenderTask.h
- Source/Engine/Graphics/RenderView.cpp
- Source/Engine/Graphics/RenderView.cs
- Source/Engine/Graphics/RenderView.h
- Source/Engine/Level/Actors/Camera.cpp
- Source/Engine/Level/Actors/Camera.h
- Source/Engine/Level/Actors/Spline.cpp
- Source/Engine/Level/Actors/Spline.h
- Source/Engine/Level/Prefabs/Prefab.Apply.cpp
- Source/Engine/Level/Prefabs/Prefab.cpp
- Source/Engine/Level/Prefabs/Prefab.h
- Source/Engine/Level/Prefabs/PrefabManager.cpp
- Source/Engine/Level/Prefabs/PrefabManager.h
- Source/Engine/Level/SceneObjectsFactory.cpp
- Source/Engine/Level/SceneObjectsFactory.h
- Source/Engine/Level/SceneQuery.cpp
- Source/Engine/Level/Spline.cs
- Source/Engine/Renderer/AntiAliasing/TAA.cpp
- Source/Engine/Renderer/AntiAliasing/TAA.h
- Source/Engine/Renderer/RenderSetup.h
- Source/Engine/Scripting/Script.cs
- Source/Engine/Tests/TestPrefabs.cpp

</details>



The Actor lifecycle system controls how actors transition through different states from creation to destruction, while the hierarchy system manages parent-child relationships between actors in the scene graph. This page details actor spawning, parenting, lifecycle events, static flags, `SceneObjectsFactory` deserialization, and specialized actors such as `Spline` and `Camera`.

## SceneObject Base Class

All scene entities inherit from `SceneObject`, which provides the foundation for lifecycle management, unique identification, and hierarchy storage:

**SceneObject Base Class Structure**
```mermaid
classDiagram
    class SceneObject {
        +Guid _id
        +Actor* _parent
        +Guid _prefabID
        +Guid _prefabObjectID
        +ObjectFlags Flags
        +IsDuringPlay() bool
        +SetParent(Actor, bool)
        +Initialize() void
        +BeginPlay(SceneBeginData*) void
        +EndPlay() void
    }
    
    class Actor {
        +Array~Actor*~ Children
        +Array~Script*~ Scripts
        +Scene* _scene
        +PhysicsScene* _physicsScene
        +bool _isActive
        +bool _isActiveInHierarchy
        +bool _isEnabled
        +SetParent(Actor, bool, bool) void
        +SetSceneInHierarchy(Scene*) void
        +OnEnableInHierarchy() void
        +OnDisableInHierarchy() void
    }
    
    class Script {
        +Actor* _parent
        +bool _enabled
        +bool _wasAwakeCalled
    }
    
    SceneObject <|-- Actor : inherits
    SceneObject <|-- Script : inherits
```

Key `SceneObject` members:
- `_id`: Unique object identifier (`Guid`). [Source/Engine/Level/SceneObject.h:54-56]()
- `_parent`: Reference to the parent Actor. [Source/Engine/Level/SceneObject.h:57-60]()
- `_prefabID`, `_prefabObjectID`: Link to prefab asset if this is a prefab instance. [Source/Engine/Level/SceneObject.h:61-62]()
- Lifecycle methods: `Initialize()`, `BeginPlay()`, `EndPlay()`. [Source/Engine/Level/SceneObject.h:110-125]()

Sources: [Source/Engine/Level/SceneObject.h:57-138](), [Source/Engine/Level/Actor.h:26-93]()

## Actor Hierarchy Management

Actors form a tree hierarchy where each actor (except `Scene` roots) has a parent and can have multiple children:

**Actor Hierarchy Structure**
```mermaid
graph TD
    Scene["Scene<br/>(_parent = nullptr)"] --> Actor1["Actor1<br/>(_parent = Scene)"]
    Scene --> Actor2["Actor2<br/>(_parent = Scene)"]
    Actor1 --> Actor3["Actor3<br/>(_parent = Actor1)"]
    Actor1 --> Actor4["Actor4<br/>(_parent = Actor1)"]
    
    Actor3 -.-> Script1["Script1<br/>(_parent = Actor3)"]
    Actor3 -.-> Script2["Script2<br/>(_parent = Actor3)"]
```

Key hierarchy members in `Actor`:
- `Actor* _parent`: Pointer to parent actor (null for Scene roots). [Source/Engine/Level/Actor.h:50-51]()
- `Array<Actor*> Children`: Collection of child actors. [Source/Engine/Level/Actor.h:63-63]()
- `Array<Script*> Scripts`: Collection of attached scripts. [Source/Engine/Level/Actor.h:69-69]()
- `Scene* _scene`: Reference to the owning scene (propagated from root). [Source/Engine/Level/Actor.h:50-50]()

Sources: [Source/Engine/Level/Actor.h:50-69](), [Source/Engine/Level/Actor.cpp:140-148]()

### SetParent and Hierarchy Changes

The `Actor::SetParent()` method manages parent-child relationships and handles complex state transitions:

**SetParent Flow Diagram**
```mermaid
flowchart TD
    Start["Actor::SetParent(newParent, worldPositionsStays, canBreakPrefabLink)"] --> CheckSame{"newParent == _parent?"}
    CheckSame -->|Yes| End["Return (no change)"]
    CheckSame -->|No| CacheState["Cache previous state:<br/>- prevParent<br/>- prevScene<br/>- prevTransform<br/>- wasActiveInTree"]
    
    CacheState --> CheckSceneChange{"prevScene != newScene?"}
    CheckSceneChange -->|Yes| DisableInOld["OnDisableInHierarchy()"]
    CheckSceneChange -->|No| UnlinkOld
    
    DisableInOld --> UnlinkOld["Unlink from old parent:<br/>prevParent->Children.Remove(this)"]
    UnlinkOld --> LinkNew["Link to new parent:<br/>newParent->Children.Add(this)<br/>_parent = newParent"]
    
    LinkNew --> UpdateScene["SetSceneInHierarchy(newScene)"]
    UpdateScene --> UpdateActive["Update _isActiveInHierarchy"]
    UpdateActive --> BreakPrefab{"canBreakPrefabLink &&<br/>!_isPrefabRoot?"}
    
    BreakPrefab -->|Yes| BreakLink["BreakPrefabLink()"]
    BreakPrefab -->|No| UpdateTransform
    BreakLink --> UpdateTransform{"worldPositionsStays?"}
    
    UpdateTransform -->|Yes| ConvertTransform["Convert world transform<br/>to new local space"]
    UpdateTransform -->|No| KeepLocal["Keep _localTransform"]
    
    ConvertTransform --> FireEvents
    KeepLocal --> FireEvents["Fire events:<br/>- OnParentChanged()<br/>- OnTransformChanged()<br/>- OnActiveInTreeChanged()"]
    
    FireEvents --> CheckEnable{"IsActiveInHierarchy() &&<br/>scene changed?"}
    CheckEnable -->|Yes| EnableInNew["OnEnableInHierarchy()"]
    CheckEnable -->|No| CheckSpawn
    
    EnableInNew --> CheckSpawn{"Being spawned?"}
    CheckSpawn -->|Yes| Spawn["InitializeHierarchy()<br/>BeginPlay()<br/>ActorSpawned event"]
    CheckSpawn -->|No| NotifyLevel["Level::ActorParentChanged event"]
    
    Spawn --> End
    NotifyLevel --> End
```

Key behaviors:
1. **Scene Change Handling**: When changing scenes, actors are disabled in the old scene before being enabled in the new one. [Source/Engine/Level/Actor.cpp:275-285]()
2. **Transform Preservation**: If `worldPositionsStays` is true, the world position is maintained by recalculating `_localTransform`. [Source/Engine/Level/Actor.cpp:328-335]()
3. **Prefab Link Breaking**: Non-root prefab objects break their link when reparented unless explicitly prevented. [Source/Engine/Level/Actor.cpp:321-326]()
4. **Spawning Detection**: If the actor wasn't in play but the new parent is, the actor is spawned via `Level::SpawnActor`. [Source/Engine/Level/Actor.cpp:350-365]()

Sources: [Source/Engine/Level/Actor.cpp:260-369]()

### Scene Propagation

The `Actor::SetSceneInHierarchy()` method recursively propagates scene references down the hierarchy:

```mermaid
flowchart TD
    SetScene["Actor::SetSceneInHierarchy(Scene* scene)"] --> UpdateSelf["_scene = scene"]
    UpdateSelf --> IterateChildren["for each child in Children"]
    IterateChildren --> RecurseChild["child->SetSceneInHierarchy(scene)"]
    RecurseChild --> IterateChildren
```

This ensures all descendants maintain the correct `_scene` reference. [Source/Engine/Level/Actor.cpp:140-148]()

Sources: [Source/Engine/Level/Actor.cpp:140-148]()

## Activity State in Hierarchy

Activity state is hierarchical—an actor is only active if it and all its ancestors are active:

| State Member | Description |
|--------------|-------------|
| `_isActive` | Actor's own active state (configured by user). [Source/Engine/Level/Actor.h:36]() |
| `_isActiveInHierarchy` | Computed: `_isActive && (parent == null || parent->IsActiveInHierarchy())`. [Source/Engine/Level/Actor.h:37]() |
| `_isEnabled` | True when actor is enabled in hierarchy and has fired `OnEnable()`. [Source/Engine/Level/Actor.h:39]() |

**Activity State Propagation**
```mermaid
flowchart TD
    SetActive["Actor::SetIsActive(value)"] --> CheckChange{"value != _isActive?"}
    CheckChange -->|No| End["Return"]
    CheckChange -->|Yes| UpdateFlag["_isActive = value"]
    UpdateFlag --> OnActiveChanged["OnActiveChanged()"]
    
    OnActiveChanged --> UpdateHierarchy["Update _isActiveInHierarchy"]
    UpdateHierarchy --> CheckTreeChange{"IsActiveInHierarchy changed?"}
    CheckTreeChange -->|Yes| OnActiveInTree["OnActiveInTreeChanged()"]
    CheckTreeChange -->|No| End
    
    OnActiveInTree --> CheckActive{"Now active?"}
    CheckActive -->|Yes| Enable["OnEnableInHierarchy()"]
    CheckActive -->|No| Disable["OnDisableInHierarchy()"]
    
    Enable --> EnableSelf["OnEnable()<br/>_isEnabled = true"]
    EnableSelf --> EnableChildren["Recursively enable children"]
    
    Disable --> DisableChildren["Recursively disable children"]
    DisableChildren --> DisableSelf["OnDisable()<br/>_isEnabled = false"]
    
    EnableChildren --> End
    DisableSelf --> End
```

Sources: [Source/Engine/Level/Actor.h:367-390](), [Source/Engine/Level/Actor.cpp:150-178](), [Source/Engine/Level/Actor.cpp:702-709]()

## Actor Lifecycle State Machine

Actors transition through a strict lifecycle with well-defined states and events:

**Actor Lifecycle States**
```mermaid
stateDiagram-v2
    [*] --> Created: Constructor<br/>(SpawnParams)
    
    Created --> Registered: RegisterObject()<br/>(if not from scene load)
    Created --> Deserialized: Deserialize()<br/>(if from scene/prefab)
    
    Registered --> Initialized: Initialize()
    Deserialized --> Initialized: Initialize()
    
    Initialized --> BeginPlay: BeginPlay(SceneBeginData*)
    
    BeginPlay --> Playing: Set IsDuringPlay flag
    Playing --> Enabled: OnEnable()<br/>(if IsActiveInHierarchy)
    
    Enabled --> Disabled: OnDisable()<br/>(if becomes inactive)
    Disabled --> Enabled: OnEnable()<br/>(if becomes active)
    
    Playing --> EndPlay: EndPlay()
    Enabled --> EndPlay: OnDisable() first
    
    EndPlay --> Unregistered: UnregisterObject()
    EndPlay --> Deleted: DeleteObject()
    Unregistered --> Deleted
    Deleted --> [*]
```

### Initialize Phase

Called once to set up the actor after construction or deserialization:
- Caches `_scene` from parent. [Source/Engine/Level/Actor.cpp:967-969]()
- Computes `_isActiveInHierarchy`. [Source/Engine/Level/Actor.cpp:971-972]()
- Registers with scripting system (`RegisterObject()`). [Source/Engine/Level/Actor.cpp:974-976]()

Sources: [Source/Engine/Level/Actor.cpp:965-977]()

### BeginPlay Phase

Transitions the actor, its children, and its scripts into play mode by setting `ObjectFlags::IsDuringPlay`, invoking `OnBeginPlay()`, and recursively initializing components. [Source/Engine/Level/Actor.cpp:979-1016]()

Sources: [Source/Engine/Level/Actor.cpp:979-1016]()

### EndPlay Phase

Ends play mode, unregisters gameplay state, calls `OnDestroy()` on scripts, and clears `IsDuringPlay`. [Source/Engine/Level/Actor.cpp:1018-1074]()

Sources: [Source/Engine/Level/Actor.cpp:1018-1074]()

### DeleteObject Phase

Removes the actor from the hierarchy, triggers `Level::ActorDeleted`, calls `EndPlay()` if active, and queues the object for deferred deletion via `ObjectsRemovalService`. [Source/Engine/Level/Actor.cpp:196-253]()

Sources: [Source/Engine/Level/Actor.cpp:196-253]()

## SceneObjectsFactory: Spawning and Deserialization

`SceneObjectsFactory` is responsible for creating actors and scripts from serialized JSON streams, handling prefab instance resolution, and mapping object IDs.

**SceneObjectsFactory Spawning & Deserialization**
```mermaid
flowchart TD
    Spawn["SceneObjectsFactory::Spawn(Context& ctx, DeserializeStream& stream)"] --> GetID["Extract ID and map via IdsMapping"]
    GetID --> CheckPrefab{"Has PrefabObjectID?"}
    
    CheckPrefab -->|Yes| LoadPrefab["Load Prefab asset & retrieve prefabData"]
    CheckPrefab -->|No| GetTypeName["Find scripting type via Scripting::FindScriptingType"]
    
    LoadPrefab --> RecursiveSpawn["Spawn(context, *prefabData)"]
    GetTypeName --> CreateObject["SpawnParams params(id, type)<br/>obj = type.Spawn(params)"]
    
    RecursiveSpawn --> Deserialize["SceneObjectsFactory::Deserialize(ctx, obj, stream)"]
    CreateObject --> Deserialize
    
    Deserialize --> SetupIds["ctx.SetupIdsMapping(obj, modifier)"]
    SetupIds --> CallDeserialize["obj->Deserialize(stream, modifier)"]
    CallDeserialize --> Return["Return SceneObject*"]
```

Key features:
- **Context Management**: `SceneObjectsFactory::Context` manages ID mapping tables and supports multi-threaded async loading via `ISerializeModifier` caching. [Source/Engine/Level/SceneObjectsFactory.cpp:57-99]()
- **Prefab Synchronization**: Integrates with `PrefabManager` to synchronize added/removed objects in prefab instances. [Source/Engine/Level/SceneObjectsFactory.cpp:101-177]()

Sources: [Source/Engine/Level/SceneObjectsFactory.h:38-55](), [Source/Engine/Level/SceneObjectsFactory.cpp:57-321]()

## Metadata: Layers, Tags, and Static Flags

Actors contain metadata that dictates interaction with physics, rendering, and gameplay queries:
- **Layers**: Stored as an index (`byte _layer`), used for physics collision layers and camera rendering layer masks (`LayersMask`). [Source/Engine/Level/Actor.h:43](), [Source/Engine/Level/Actors/Camera.h:145-148]()
- **Tags**: Managed as an `Array<Tag>` supporting hierarchical tag queries. [Source/Engine/Level/Actor.h:80]()
- **Static Flags**: `StaticFlags` (`Transform`, `Navigation`, `Lightmap`, `FullyStatic`) optimize engine calculations by indicating whether an actor's state changes at runtime. [Source/Engine/Level/Actor.cs:14-68]()

Sources: [Source/Engine/Level/Actor.h:43-149](), [Source/Engine/Level/Actor.cs:14-68]()

## Specialized Actors: Splines and Cameras

Flax Engine includes specialized actor classes designed for specific simulation and rendering tasks:

### Spline Actors
The `Spline` class defines a spatial bezier curve with keyframes stored in local space (`BezierCurve<Transform>`). 
- **Spline Nodes & Custom Editors**: In the editor, `SplineNode` (`FlaxEditor.SceneGraph.Actors.SplineNode`) and `SplineEditor` manage keyframe manipulation, tangent modes (`Free`, `Linear`, `Aligned`, `Smooth`), and undo actions. [Source/Editor/SceneGraph/Actors/SplineNode.cs:20-63](), [Source/Editor/CustomEditors/Dedicated/SplineEditor.cs:14-114]()
- **Spline Operations**: Functions such as `GetSplinePoint()`, `GetSplineTransform()`, and `GetSplineLength()` evaluate positions, orientations, and arc lengths. [Source/Engine/Level/Actors/Spline.cpp:31-179]()

### Camera Actors
The `Camera` class defines projection, frustum culling, and view settings for rendering scenes.
- **Properties**: Manages perspective vs. orthographic projection (`SetUsePerspective`), field of view (`SetFieldOfView`), near/far clip planes (`SetNearPlane`, `SetFarPlane`), and viewport rectangles. [Source/Engine/Level/Actors/Camera.cpp:51-123](), [Source/Engine/Level/Actors/Camera.h:68-166]()
- **Render Integration**: Works with `RenderTask` and `RenderView` to project/unproject points between world space and window coordinates. [Source/Engine/Level/Actors/Camera.cpp:155-184]()

Sources: [Source/Engine/Level/Actors/Spline.h:8-37](), [Source/Engine/Level/Actors/Spline.cpp:11-144](), [Source/Editor/SceneGraph/Actors/SplineNode.cs:20-88](), [Source/Editor/CustomEditors/Dedicated/SplineEditor.cs:14-114](), [Source/Engine/Level/Actors/Camera.h:18-166](), [Source/Engine/Level/Actors/Camera.cpp:26-123]()

---

# Page: Prefab System

# Prefab System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/Proxy/CollisionDataProxy.cs
- Source/Editor/Content/Proxy/CubeTextureProxy.cs
- Source/Editor/Content/Proxy/IESProfileProxy.cs
- Source/Editor/Content/Proxy/MaterialInstanceProxy.cs
- Source/Editor/Content/Proxy/MaterialProxy.cs
- Source/Editor/Content/Proxy/ModelProxy.cs
- Source/Editor/Content/Proxy/ParticleEmitterProxy.cs
- Source/Editor/Content/Proxy/ParticleSystemProxy.cs
- Source/Editor/Content/Proxy/PrefabProxy.cs
- Source/Editor/Content/Proxy/SkinnedModelProxy.cs
- Source/Editor/Content/Proxy/SpriteAtlasProxy.cs
- Source/Editor/Content/Proxy/TextureProxy.cs
- Source/Editor/Viewport/Previews/MaterialPreview.cs
- Source/Engine/Level/Prefabs/Prefab.Apply.cpp
- Source/Engine/Level/Prefabs/Prefab.cpp
- Source/Engine/Level/Prefabs/Prefab.h
- Source/Engine/Level/Prefabs/PrefabManager.cpp
- Source/Engine/Level/Prefabs/PrefabManager.h
- Source/Engine/Level/SceneObjectsFactory.cpp
- Source/Engine/Level/SceneObjectsFactory.h
- Source/Engine/Level/SceneQuery.cpp
- Source/Engine/Tests/TestPrefabs.cpp

</details>



The Prefab System in Flax Engine provides creation, runtime instantiation, synchronization ("Apply"), nested hierarchies, and ID remapping for reusable actor templates stored as JSON assets. Prefabs contain serialized hierarchies of actors and scripts that can be instantiated multiple times across scenes while maintaining bidirectional synchronization with their source assets.

## Prefab Concepts and Core Terminology

Prefabs are represented as JSON assets containing serialized arrays of scene objects. The system relies on several core classes and concepts:

| Term / Concept | Description / Code Entity |
|----------------|---------------------------|
| **Prefab Asset** | A JSON asset storing serialized scene objects (`Prefab` class in `Source/Engine/Level/Prefabs/Prefab.h`). |
| **Prefab Instance** | A spawned actor tree in a scene linked to a source prefab asset. |
| **Prefab Root** | The top-level actor of a prefab hierarchy (`Prefab::GetRootObjectId()`). |
| **Prefab Link** | Association established via `_prefabID` and `_prefabObjectID` fields on `Actor` and `Script`. |
| **Prefab Diff** | Customized local properties on a prefab instance that differ from the base prefab asset. |
| **Nested Prefab** | A prefab contained within another prefab's hierarchy, tracked via `Prefab::NestedPrefabs`. |

Sources: [Source/Engine/Level/Prefabs/Prefab.h:16-52](), [Source/Engine/Level/Actor.h:38-39](), [Source/Engine/Level/Actor.cpp:75-103]()

### Prefab System Architecture

The following diagram maps high-level prefab operations to their underlying code entities and source files.

```mermaid
graph TB
    subgraph "Engine Runtime Space"
        Prefab["Prefab Class (Source/Engine/Level/Prefabs/Prefab.h)"]
        PM["PrefabManager (Source/Engine/Level/Prefabs/PrefabManager.cpp)"]
        SOF["SceneObjectsFactory (Source/Engine/Level/SceneObjectsFactory.cpp)"]
        Actor["Actor Class (Source/Engine/Level/Actor.h)"]
    end
    
    subgraph "Editor Tooling Space"
        PW["PrefabWindow (Source/Editor/Windows/Assets/PrefabWindow.cs)"]
        PP["PrefabProxy (Source/Editor/Content/Proxy/PrefabProxy.cs)"]
    end
    
    PW -->|"Saves/Applies"| PM
    PP -->|"Creates/Reimports"| PM
    PM -->|"Spawn Requests"| SOF
    SOF -->|"Deserializes Stream"| Prefab
    Actor -->|"Links To"| Prefab
```

Sources: [Source/Engine/Level/Prefabs/Prefab.h:16-71](), [Source/Engine/Level/Prefabs/PrefabManager.h:21-93](), [Source/Engine/Level/SceneObjectsFactory.cpp:126-177](), [Source/Editor/Content/Proxy/PrefabProxy.cs:19-45]()

**Core Class Relationship Diagram**

```mermaid
classDiagram
    class Prefab {
        +int32 ObjectsCount
        +Array~Guid~ ObjectsIds
        +Dictionary ObjectsDataCache
        +GetDefaultInstance() Actor*
        +GetRootObjectId() Guid
    }
    
    class PrefabManager {
        +SpawnPrefab(Prefab*, SpawnOptions) Actor*
        +ApplyAll(Actor*) bool
        +CreatePrefab(Actor*, String, bool) bool
    }
    
    class Actor {
        +Guid _prefabID
        +Guid _prefabObjectID
        +bool _isPrefabRoot
        +BreakPrefabLink()
    }
    
    class SceneObjectsFactory {
        +Spawn(Context, stream) SceneObject*
        +SetupPrefabInstances(Context, PrefabSyncData)
        +SynchronizePrefabInstances(Context, PrefabSyncData)
    }
    
    Prefab --> PrefabManager : loaded by
    PrefabManager --> Actor : instantiates
    Actor --> Prefab : references ID
    PrefabManager ..> SceneObjectsFactory : delegates deserialization
```

Sources: [Source/Engine/Level/Prefabs/Prefab.h:24-71](), [Source/Engine/Level/Prefabs/PrefabManager.h:40-91](), [Source/Engine/Level/SceneObjectsFactory.h:16-148]()

---

## Prefab Asset Structure and Loading

The `Prefab` class inherits from `JsonAssetBase` and parses a JSON array of serialized scene objects during asset loading (`Prefab::loadAsset()`).

```cpp
// Key properties managed by Prefab (Source/Engine/Level/Prefabs/Prefab.h)
int32 ObjectsCount;
Array<Guid> ObjectsIds;
Dictionary<Guid, const ISerializable::DeserializeStream*> ObjectsDataCache;
Dictionary<Guid, Array<Guid>> ObjectsHierarchyCache;
Array<Guid> NestedPrefabs;
```

During `Prefab::loadAsset()`, each object entry is inspected for its `ID`, `ParentID`, `PrefabID`, and `PrefabObjectID`. Circular references within nested prefabs are detected and rejected (`Source/Engine/Level/Prefabs/Prefab.cpp:176-187`()).

Sources: [Source/Engine/Level/Prefabs/Prefab.h:24-52](), [Source/Engine/Level/Prefabs/Prefab.cpp:129-196]()

---

## Instantiation and ID Remapping

When spawning a prefab via `PrefabManager::SpawnPrefab()`, the engine ensures that unique IDs are assigned to all instantiated actors and scripts to prevent ID collisions in the scene graph. 

1. `PrefabManager::SpawnPrefab()` allocates an `ISerializeModifier` and populates `modifier->IdsMapping` by mapping each original prefab object ID to a newly generated `Guid` (`Source/Engine/Level/Prefabs/PrefabManager.cpp:133-151`()).
2. `SceneObjectsFactory::Spawn()` reads individual object streams, checks for `PrefabObjectID`, loads nested prefabs asynchronously if required, and applies the ID remapping table (`Source/Engine/Level/SceneObjectsFactory.cpp:126-177`()).

Sources: [Source/Engine/Level/Prefabs/PrefabManager.cpp:106-184](), [Source/Engine/Level/SceneObjectsFactory.cpp:126-177]()

---

## Apply and Synchronization Pipeline

When modifications made to a prefab instance are applied back to the source asset, `Prefab.Apply.cpp` executes a multi-step synchronization pipeline.

**Apply Flow Sequence:**
1. **Collect Instances:** `PrefabInstanceData::CollectPrefabInstances()` scans loaded levels for all instances referencing the target prefab asset (`Source/Engine/Level/Prefabs/Prefab.Apply.cpp:153`()).
2. **Serialize Local Diffs:** `PrefabInstanceData::SerializePrefabInstances()` serializes current instance states to capture user customizations and local overrides (`Source/Engine/Level/Prefabs/Prefab.Apply.cpp:161`()).
3. **Update Asset:** A clean default instance is generated, modified properties are applied, and the prefab asset is saved to disk.
4. **Synchronize Instances:** `PrefabInstanceData::SynchronizePrefabInstances()` updates active instances against the new asset data while restoring local diffs (`Source/Engine/Level/Prefabs/Prefab.Apply.cpp:173`()).

Sources: [Source/Engine/Level/Prefabs/Prefab.Apply.cpp:29-45](), [Source/Engine/Level/Prefabs/Prefab.Apply.cpp:147-173]()

**Technical Data Flow: Prefab Synchronization**

```mermaid
sequenceDiagram
    participant PM as PrefabManager (PrefabManager.cpp)
    participant Asset as Prefab Asset (Prefab.cpp)
    participant PID as PrefabInstanceData (Prefab.Apply.cpp)
    participant SOF as SceneObjectsFactory (SceneObjectsFactory.cpp)
    
    PM->>Asset: GetDefaultInstance()
    Asset->>SOF: Spawn() & Deserialize Objects
    PID->>PID: CollectPrefabInstances()
    PID->>PID: SerializePrefabInstances() (Capture Local Diffs)
    PM->>PID: SynchronizePrefabInstances()
    PID->>PID: Deserialize New Asset Data & Restore Overrides
```

Sources: [Source/Engine/Level/Prefabs/Prefab.cpp:55-84](), [Source/Engine/Level/Prefabs/Prefab.Apply.cpp:147-174](), [Source/Engine/Level/SceneObjectsFactory.cpp:126-177]()

---

## Nested Prefabs

Flax supports nested prefabs where a prefab contains child actors linked to other prefab assets. 
- `SceneObjectsFactory::Spawn()` handles recursive loading of nested prefabs when it encounters a stream containing `PrefabID` and `PrefabObjectID` (`Source/Engine/Level/SceneObjectsFactory.cpp:140-177`()).
- Complex scenarios such as reparenting objects inside nested prefabs and adding new objects are verified via automated tests (`Source/Engine/Tests/TestPrefabs.cpp:25-130`()).

Sources: [Source/Engine/Level/Prefabs/Prefab.cpp:100-116](), [Source/Engine/Level/SceneObjectsFactory.cpp:140-177](), [Source/Engine/Tests/TestPrefabs.cpp:25-130]()

---

## Editor Integration and Prefab Window

The editor tooling for prefabs is centered around `PrefabProxy` and the `PrefabWindow` editor.

- **`PrefabProxy`**: Inherits from `JsonAssetBaseProxy`, registers the `.prefab` file extension, provides asset creation workflows, context menu options (such as "Create Prefab Variant"), and thumbnail generation (`Source/Editor/Content/Proxy/PrefabProxy.cs:19-137`()).
- **`PrefabPreview`**: Renders a sandboxed viewport for visualizing prefab assets inside inspector and editor windows (`Source/Editor/Content/Proxy/PrefabProxy.cs:160-204`()).

Sources: [Source/Editor/Content/Proxy/PrefabProxy.cs:13-137]()

---

# Page: Editor Framework

# Editor Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/Items/AssetItem.cs
- Source/Editor/Content/Items/ContentFolder.cs
- Source/Editor/Content/Items/ContentItem.cs
- Source/Editor/Editor.cs
- Source/Editor/Managed/ManagedEditor.Internal.cpp
- Source/Editor/Managed/ManagedEditor.cpp
- Source/Editor/Managed/ManagedEditor.h
- Source/Editor/Modules/EditorModule.cs
- Source/Editor/Modules/UIModule.cs
- Source/Editor/Options/InputOptions.cs
- Source/Editor/SceneGraph/ISceneEditingContext.cs
- Source/Editor/SceneGraph/RootNode.cs
- Source/Editor/Utilities/Utils.cs
- Source/Editor/Windows/ContentWindow.ContextMenu.cs
- Source/Editor/Windows/EditorWindow.cs
- Source/Editor/Windows/SceneEditorWindow.cs
- Source/Engine/Engine/CommandLine.cpp
- Source/Engine/Engine/CommandLine.h
- Source/Engine/Tests/TestCommandLine.cpp
- Source/Engine/Tools/AudioTool/AudioTool.Build.cs
- Source/Tools/Flax.Build.Tests/TestCommandLine.cs
- Source/Tools/Flax.Build/CommandLine.cs

</details>



The Flax Editor Framework forms the core architecture for the Flax Engine's editor application. It provides a modular system for managing editor windows, UI components, content management, scene editing, and other essential editor functionality. This document describes the organization and interaction of these components, providing context for developers working with or extending the editor.

For information about the Scene Management system that the editor manipulates, see [Scene Management](#3). For details on the UI System itself, see [UI System](#12.2).

## Editor Architecture Overview

The Flax Editor is built as a collection of interconnected modules, coordinated by a central `Editor` class (`FlaxEditor.Editor`). Each module serves a specific purpose, such as managing windows, handling UI, editing scenes, or managing content. The editor uses a state machine to track and transition between different operational states, such as editing, play mode, or building scenes.

```mermaid
classDiagram
    class Editor {
        +WindowsModule Windows
        +UIModule UI
        +SimulationModule Simulation
        +SceneEditingModule SceneEditing
        +ContentDatabaseModule ContentDatabase
        +EditorStateMachine StateMachine
        +Init()
        +Update()
        +Exit()
    }
    
    class EditorModule {
        +Editor Editor
        +OnInit()
        +OnUpdate()
        +OnExit()
    }
    
    class WindowsModule {
        +SceneEditorWindow EditWin
        +List~EditorWindow~ Windows
        +SaveLayout()
        +LoadLayout()
    }
    
    class UIModule {
        +MainMenu MainMenu
        +ToolStrip ToolStrip
        +StatusBar StatusBar
        +UpdateToolstrip()
    }
    
    Editor "1" *-- "many" EditorModule : contains
    EditorModule <|-- WindowsModule
    EditorModule <|-- UIModule
```

Sources: [Source/Editor/Editor.cs:35-196](), [Source/Editor/Modules/UIModule.cs:29-165]()

## Core Editor Class

The `Editor` class (`FlaxEditor.Editor`) serves as the central hub for the entire editor framework. It is a singleton (`Editor.Instance`) that initializes and coordinates all editor functionality through its modules and state machine [Source/Editor/Editor.cs:35-40]().

### Initialization and Lifecycle

The editor has a well-defined lifecycle. Modules are registered in the constructor and initialized via `Init()`. The `Editor` also manages the `EditorStateMachine`, which handles high-level transitions like entering Play Mode or opening a project [Source/Editor/Editor.cs:169-171]().

```mermaid
sequenceDiagram
    participant Engine
    participant Editor
    participant EditorModule
    participant EditorStateMachine
    
    Engine->>Editor: Init()
    Editor->>EditorModule: OnInit()
    Editor->>EditorStateMachine: GoToState<LoadingState>()
    
    loop Every Frame
        Engine->>Editor: Update()
        Editor->>EditorModule: OnUpdate()
        Editor->>EditorStateMachine: Update()
    end
    
    Engine->>Editor: Exit()
    Editor->>EditorModule: OnExit()
```

Sources: [Source/Editor/Editor.cs:35-187]()

## Child Pages and Specialized Systems

The Editor Framework is further divided into specialized systems detailed in the following child pages:

### [Editor Core and UI Module](#4.1)
Covers the `Editor` singleton, the `EditorModule` extension system, and the core UI infrastructure including the `MasterDockPanel`, `MainMenu`, and `StatusBar`. It also documents the `SimulationModule` which manages the play mode lifecycle and the `ManagedEditor` native bridge.
For details, see [Editor Core and UI Module](#4.1).

### [Content Window and Asset Management](#4.2)
Explains the `ContentWindow` and `ContentDatabaseModule`. This system handles asset discovery, the `ContentItem` hierarchy, and the `ThumbnailsModule`. It also covers the import/export pipeline managed by `ContentImportingModule`.
For details, see [Content Window and Asset Management](#4.2).

### [Scene Tree Window](#4.3)
Documents the `SceneTreeWindow` and the `ActorTreeNode` GUI component. It explains how `SceneEditingModule` handles selection, actor spawning, and the undo/redo system for scene hierarchy modifications.
For details, see [Scene Tree Window](#4.3).

### [Properties Window and Custom Editors](#4.4)
Explains the `PropertiesWindow` and the `CustomEditor` system. This includes the `CustomEditorPresenter` pipeline, `GenericEditor`, and specialized editors like `ActorEditor`. It also covers prefab diffing and property reverting.
For details, see [Properties Window and Custom Editors](#4.4).

### [Asset Preview Windows and Timeline](#4.5)
Documents specialized asset editors such as `ModelWindow`, `MaterialWindow`, and `AnimationWindow`. It covers the asset preview viewports and the `Timeline`/`CurveEditor` systems used for animations.
For details, see [Asset Preview Windows and Timeline](#4.5).

Sources: [Source/Editor/Editor.cs:99-187]()

## Window Management

The `WindowsModule` manages the collection of `EditorWindow` instances (`FlaxEditor.Windows.EditorWindow`). It handles the docking layout and provides access to core windows like the Scene Editor [Source/Editor/Editor.cs:101-101]().

### Key Editor Windows

| Window | Class | Description |
|--------|-------|-------------|
| **Scene Editor** | `SceneEditorWindow` | The primary 3D viewport and environment for level editing [Source/Editor/Editor.cs:194-196](). |
| **Content** | `ContentWindow` | Browser for project assets, folders, and scripts [Source/Editor/Windows/ContentWindow.ContextMenu.cs:16-17](). |
| **Game** | `GameWindow` | Viewport for testing the game simulation [Source/Editor/Managed/ManagedEditor.cpp:35-40](). |
| **Properties** | `PropertiesWindow` | Inspector for viewing and editing object properties [Source/Editor/Options/InputOptions.cs:58-60](). |

Sources: [Source/Editor/Editor.cs:101-165](), [Source/Editor/Windows/EditorWindow.cs:16-127]()

## Managed Interoperability

The editor is primarily implemented in C#, but it relies on a native C++ bridge (`ManagedEditor`) to communicate with the engine core for tasks like asset importing, shader compilation, and CSG building [Source/Editor/Managed/ManagedEditor.h:19-20]().

```mermaid
graph LR
    subgraph "Managed Space (C#)"
        EditorCS["FlaxEditor.Editor"]
        ContentDatabase["ContentDatabaseModule"]
    end

    subgraph "Native Bridge (C++)"
        ManagedEditor["ManagedEditor.Internal.cpp"]
        EditorInternal["EditorInternal_IsPlayMode"]
    end

    subgraph "Engine Core (C++)"
        EngineCore["Engine/Engine/Engine.h"]
        ContentManager["Engine/Content/Content.h"]
    end

    EditorCS -- "InternalCalls" --> ManagedEditor
    ManagedEditor -- "C++ API" --> EngineCore
    ContentDatabase -- "InternalCalls" --> ManagedEditor
    ManagedEditor -- "C++ API" --> ContentManager
```

Sources: [Source/Editor/Managed/ManagedEditor.Internal.cpp:79-150](), [Source/Editor/Managed/ManagedEditor.cpp:148-183](), [Source/Editor/Editor.cs:73-92]()

### Command Line Integration
The editor behavior can be modified via command line arguments (e.g., `-headless`, `-project`, `-play`), which are parsed by the engine's `CommandLine` utility and passed to the editor during startup [Source/Engine/Engine/CommandLine.cpp:62-74]().

Sources: [Source/Engine/Engine/CommandLine.cpp:62-74](), [Source/Editor/Managed/ManagedEditor.h:24-31]()

---

# Page: Editor Core and UI Module

# Editor Core and UI Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/Items/AssetItem.cs
- Source/Editor/Content/Items/ContentFolder.cs
- Source/Editor/Content/Items/ContentItem.cs
- Source/Editor/CustomEditorWindow.cs
- Source/Editor/Editor.cpp
- Source/Editor/Editor.cs
- Source/Editor/GUI/Docking/DockPanelProxy.cs
- Source/Editor/GUI/Docking/DockWindow.cs
- Source/Editor/GUI/Docking/FloatWindowDockPanel.cs
- Source/Editor/GUI/Docking/MasterDockPanel.cs
- Source/Editor/GUI/Docking/WindowDragHelper.cs
- Source/Editor/Managed/ManagedEditor.Internal.cpp
- Source/Editor/Managed/ManagedEditor.cpp
- Source/Editor/Managed/ManagedEditor.h
- Source/Editor/Modules/EditorModule.cs
- Source/Editor/Modules/SimulationModule.cs
- Source/Editor/Modules/UIModule.cs
- Source/Editor/Modules/WindowsModule.cs
- Source/Editor/Options/InputOptions.cs
- Source/Editor/Options/InterfaceOptions.cs
- Source/Editor/SceneGraph/ISceneEditingContext.cs
- Source/Editor/SceneGraph/RootNode.cs
- Source/Editor/Utilities/Utils.cs
- Source/Editor/Windows/Assets/JsonAssetWindow.cs
- Source/Editor/Windows/Assets/ModelBaseWindow.cs
- Source/Editor/Windows/ContentWindow.ContextMenu.cs
- Source/Editor/Windows/EditorWindow.cs
- Source/Editor/Windows/GameWindow.cs
- Source/Editor/Windows/SceneEditorWindow.cs
- Source/Engine/Audio/Audio.Build.cs
- Source/Engine/Content/JsonAsset.cs
- Source/Engine/Engine/CommandLine.cpp
- Source/Engine/Engine/CommandLine.h
- Source/Engine/Main/Main.Build.cs
- Source/Engine/Main/Windows/main.cpp
- Source/Engine/Platform/Base/Enums.h
- Source/Engine/Platform/CreateWindowSettings.cs
- Source/Engine/Platform/CreateWindowSettings.h
- Source/Engine/Platform/Win32/Win32Thread.cpp
- Source/Engine/Tests/TestCommandLine.cpp
- Source/Engine/Tools/AudioTool/AudioTool.Build.cs
- Source/FlaxEditor.Build.cs
- Source/ThirdParty/PhysX/foundation/PxIntrinsics.h
- Source/ThirdParty/rapidjson/reader.h
- Source/Tools/Flax.Build.Tests/TestCommandLine.cs
- Source/Tools/Flax.Build/CommandLine.cs
- Source/Tools/Flax.Build/Deploy/Deployer.cs
- Source/Tools/Flax.Build/Deploy/Deployment.Editor.cs
- Source/Tools/Flax.Build/Deploy/Deployment.Platforms.cs
- Source/Tools/Flax.Build/Deploy/Deployment.Utils.cs
- Source/Tools/Flax.Build/Deploy/FlaxBuild.cs
- Source/Tools/Flax.Build/Platforms/Mac/MacPlatform.cs

</details>



## Purpose and Scope

The Editor Core and UI Module encompasses the fundamental management systems of the Flax Editor. This includes the `Editor` singleton, the `EditorModule` extension system, and the `UIModule` which orchestrates the main interface components (main menu, toolbars, status bar, and docking). Additionally, it covers the `SimulationModule` for play mode lifecycles and the `ManagedEditor` bridge that connects native engine code to the C# editor logic.

Sources: [Source/Editor/Editor.cs:32-36](), [Source/Editor/Modules/UIModule.cs:25-30](), [Source/Editor/Managed/ManagedEditor.cpp]()

---

## Editor Singleton and Module System

The `Editor` class is the central root object of current managed editor environment. It operates as a singleton accessible via `Editor.Instance` [Source/Editor/Editor.cs:40](). It manages a collection of `EditorModule` instances that handle specific sub-systems like windows, content, and scripting.

### Editor Module Lifecycle

Modules are initialized based on an `InitOrder` property, allowing for precise control over dependency resolution. The `Editor` class initializes these modules during its startup sequence, ensuring core systems like `WindowsModule` and `OptionsModule` are available before higher-level modules.

| Module | Purpose | Key Reference |
| :--- | :--- | :--- |
| **Windows** | Manages `EditorWindow` instances and popups | `Editor.Instance.Windows` [Source/Editor/Editor.cs:101]() |
| **UI** | Main menu, toolbars, and status bar | `Editor.Instance.UI` [Source/Editor/Editor.cs:106]() |
| **Simulation** | Play mode state and simulation lifecycle | `Editor.Instance.Simulation` [Source/Editor/Editor.cs:116]() |
| **Scene** | Scene loading and management | `Editor.Instance.Scene` [Source/Editor/Editor.cs:121]() |
| **StateMachine** | Tracks editor states (Editing, Playing, etc.) | `Editor.Instance.StateMachine` [Source/Editor/Editor.cs:171]() |
| **Options** | Manages editor preferences and settings | `Editor.Instance.Options` [Source/Editor/Editor.cs:176]() |

Sources: [Source/Editor/Editor.cs:52-191](), [Source/Editor/Modules/WindowsModule.cs:158-162]()

### Editor State Machine

The editor's behavior is governed by a state machine that transitions between various operational modes. The `EditorStateMachine` manages these states, ensuring that systems like the `SimulationModule` only activate when in the appropriate state.

Diagram: Editor State Machine and Simulation Integration
```mermaid
graph TD
    "EditorStateMachine"["EditorStateMachine"]
    "EditingState"["EditingState"]
    "PlayingState"["PlayingState"]
    "ClosingState"["ClosingState"]
    "ChangingScenesState"["ChangingScenesState"]

    "EditorStateMachine" --> "EditingState"
    "EditorStateMachine" --> "PlayingState"
    "EditorStateMachine" --> "ChangingScenesState"
    "EditorStateMachine" --> "ClosingState"

    "PlayingState" -->|Start| "SimulationModule"
    "SimulationModule" -->|Update| "GameWindow"
```
Sources: [Source/Editor/Editor.cs:171]()

---

## UIModule Architecture

The `UIModule` manages the primary Editor UI, specifically the main window's decorations, menus, and layout. It is initialized with a high priority (`InitOrder = -70`) to ensure the UI shell is ready for other modules to register their components.

### Main UI Components

The `UIModule` orchestrates several key UI controls that define the editor's workspace:

| Component | Class/Property | Purpose |
| :--- | :--- | :--- |
| **Main Menu** | `MainMenu` | Top-level File, Edit, Tools, etc. |
| **ToolStrip** | `ToolStrip` | Toolbar with Save, Undo, Play buttons |
| **StatusBar** | `StatusBar` | Bottom bar for messages and progress |
| **Master Panel** | `MasterDockPanel` | The root docking container for windows |

Sources: [Source/Editor/Modules/UIModule.cs:25-30]()

### Viewport Scaling and Aspect Ratios

The `UIModule` provides a `ViewportScaleOption` system to simulate different resolutions and aspect ratios within the editor viewports [Source/Editor/Modules/UIModule.cs:85-117](). This is used by the `GameWindow` and viewport controls to provide accurate previews of how the game will look on different hardware.

Diagram: Viewport Scale Option Hierarchy
```mermaid
graph LR
    "UIModule"["UIModule"]
    "ViewportScaleOption"["ViewportScaleOption"]
    "DefaultViewportScaleOptions"["DefaultViewportScaleOptions"]
    "CustomViewportScaleOptions"["CustomViewportScaleOptions"]

    "UIModule" --> "DefaultViewportScaleOptions"
    "UIModule" --> "CustomViewportScaleOptions"
    "DefaultViewportScaleOptions" --> "ViewportScaleOption"
    "CustomViewportScaleOptions" --> "ViewportScaleOption"

    "ViewportScaleOption" --> "ScaleType"["ScaleType (Resolution/Aspect)"]
    "ViewportScaleOption" --> "Size"["Size (Int2)"]
```
Sources: [Source/Editor/Modules/UIModule.cs:85-127]()

---

## Window Docking and Layout

Flax uses a sophisticated docking system centered around the `MasterDockPanel`. Windows derive from `EditorWindow`, which integrates with the `WindowsModule` for management and persistence.

### Docking State and Restoration

The `WindowsModule` handles saving and restoring window layouts using `WindowRestoreData` [Source/Editor/Modules/WindowsModule.cs:36-59](). This structure captures the necessary metadata to recreate the workspace across sessions:
- **Type Information**: Assembly and Type name used for reflection-based instantiation [Source/Editor/Modules/WindowsModule.cs:38-39]().
- **Docking State**: Whether the window is floating, docked to a specific side, or part of a tab group [Source/Editor/Modules/WindowsModule.cs:41-43]().
- **Transform**: Floating size and position for non-docked windows [Source/Editor/Modules/WindowsModule.cs:50-51]().

Sources: [Source/Editor/Modules/WindowsModule.cs:36-61]()

---

## Simulation and Play Mode

The `SimulationModule` and `GameWindow` handle the transition from editing to real-time simulation. This involves freezing certain editor functionalities and starting the engine's game loop logic.

### GameWindow Viewport Scaling

The `GameWindow` supports various display modes (Docked, Popup, Borderless) defined in `InterfaceOptions.GameWindowMode` [Source/Editor/Options/InterfaceOptions.cs:119-140](). To handle scaling, it uses a specialized render control (`ScaledRenderOutputControl`) that can apply aspect ratio constraints and matrix transformations [Source/Editor/Windows/GameWindow.cs:20-60]().

Diagram: Game Window Rendering and Scaling Architecture
```mermaid
graph TB
    "GameWindow"["GameWindow"]
    "ScaledRenderOutputControl"["ScaledRenderOutputControl"]
    "SceneRenderTask"["SceneRenderTask"]
    "Render2D"["Render2D"]

    "GameWindow" -- "Contains" --> "ScaledRenderOutputControl"
    "ScaledRenderOutputControl" -- "Uses" --> "SceneRenderTask"
    "ScaledRenderOutputControl" -- "Draws via" --> "Render2D"

    subgraph "Scaling Logic"
    "ContentScale"["ContentScale (float)"]
    "PushTransform"["PushTransform(Matrix3x3)"]
    end

    "ScaledRenderOutputControl" --> "ContentScale"
    "ContentScale" --> "PushTransform"
```
Sources: [Source/Editor/Windows/GameWindow.cs:20-60](), [Source/Editor/Options/InterfaceOptions.cs:119-140]()

---

## ManagedEditor Native Bridge

The `ManagedEditor` serves as the C++/C# bridge. It provides the low-level hooks for the managed `Editor` class to interact with the engine core.

### Native-to-Managed Interop

The `Editor` class utilizes `LibraryImport` attributes to invoke native logic defined in `ManagedEditor.cpp` and `ManagedEditor.Internal.cpp`. This includes environment checks and state queries:
- `IsDevInstance()`: Returns true if the engine is running from a source/development build [Source/Editor/Editor.cs:73-75]().
- `IsOfficialBuild()`: Returns true if the editor is an official release [Source/Editor/Editor.cs:80-82]().
- `Internal_IsPlayMode()`: Directly queries the native engine's simulation state [Source/Editor/Editor.cs:84-86]().

Sources: [Source/Editor/Editor.cs:73-91](), [Source/Editor/Managed/ManagedEditor.Internal.cpp:79-100]()

---

## Interface and Input Options

Editor behavior and UI appearance are highly configurable via the `InterfaceOptions` and `InputOptions` classes, which are serialized as part of the editor's profile.

### Interface Options

Controls visual and functional aspects of the editor UI:
- **Window Decorations**: Options for Native vs. Client-side (custom) window frames [Source/Editor/Options/InterfaceOptions.cs:191-221]().
- **Play Mode Focus**: Defines how focus shifts to the `GameWindow` when starting simulation [Source/Editor/Options/InterfaceOptions.cs:166-187]().

### Input Options

Defines global hotkeys and mouse behaviors:
- **Shortcuts**: Standard operations like Save (`Ctrl+S`), Undo (`Ctrl+Z`), and Duplicate (`Ctrl+D`) [Source/Editor/Options/InputOptions.cs:74-108]().
- **Viewport Navigation**: Key bindings for focusing objects (`F`) and locking focus [Source/Editor/Options/InputOptions.cs:118-125]().

Sources: [Source/Editor/Options/InterfaceOptions.cs:11-187](), [Source/Editor/Options/InputOptions.cs:60-125]()

---

# Page: Content Window and Asset Management

# Content Window and Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/HSWheel.flax
- Content/Editor/IconsAtlas.flax
- Content/Editor/IconsAtlas.psd
- Source/Editor/Content/Create/SettingsCreateEntry.cs
- Source/Editor/Content/GUI/ContentNavigation.cs
- Source/Editor/Content/GUI/ContentView.cs
- Source/Editor/Content/Import/ImportFileEntry.cs
- Source/Editor/Content/Proxy/AssetProxy.cs
- Source/Editor/Content/Proxy/CollisionDataProxy.cs
- Source/Editor/Content/Proxy/ContentProxy.cs
- Source/Editor/Content/Proxy/CubeTextureProxy.cs
- Source/Editor/Content/Proxy/FileProxy.cs
- Source/Editor/Content/Proxy/IESProfileProxy.cs
- Source/Editor/Content/Proxy/MaterialInstanceProxy.cs
- Source/Editor/Content/Proxy/MaterialProxy.cs
- Source/Editor/Content/Proxy/ModelProxy.cs
- Source/Editor/Content/Proxy/ParticleEmitterProxy.cs
- Source/Editor/Content/Proxy/ParticleSystemProxy.cs
- Source/Editor/Content/Proxy/PrefabProxy.cs
- Source/Editor/Content/Proxy/ScriptProxy.cs
- Source/Editor/Content/Proxy/SettingsProxy.cs
- Source/Editor/Content/Proxy/SkinnedModelProxy.cs
- Source/Editor/Content/Proxy/SpriteAtlasProxy.cs
- Source/Editor/Content/Proxy/TextureProxy.cs
- Source/Editor/Content/Tree/ContentFolderTreeNode.cs
- Source/Editor/Content/Tree/ContentItemTreeNode.cs
- Source/Editor/Content/Tree/MainContentTreeNode.cs
- Source/Editor/Content/Tree/ProjectTreeNode.cs
- Source/Editor/Content/Tree/RootContentTreeNode.cs
- Source/Editor/Content/Tree/TreeViewPanel.cs
- Source/Editor/CustomEditors/Dedicated/AnimatedModelEditor.cs
- Source/Editor/CustomEditors/Dedicated/AudioSourceEditor.cs
- Source/Editor/CustomEditors/Dedicated/ParticleEffectEditor.cs
- Source/Editor/CustomEditors/Dedicated/SceneAnimationPlayerEditor.cs
- Source/Editor/CustomEditors/Editors/ColorTrackball.cs
- Source/Editor/EditorAssets.cs
- Source/Editor/EditorIcons.cs
- Source/Editor/GUI/Dialogs/ColorPickerDialog.cs
- Source/Editor/GUI/Dialogs/ColorSelector.cs
- Source/Editor/GUI/Input/ColorValueBox.cs
- Source/Editor/GUI/ItemsListContextMenu.cs
- Source/Editor/GUI/NavigationBar.cs
- Source/Editor/GUI/PlatformSelector.cs
- Source/Editor/Gizmo/EditorPrimitives.cs
- Source/Editor/Modules/ContentDatabaseModule.cs
- Source/Editor/Modules/ContentImportingModule.cs
- Source/Editor/Progress/Handlers/ImportAssetsProgress.cs
- Source/Editor/Tools/Foliage/EditFoliageGizmoMode.cs
- Source/Editor/Tools/Foliage/EditFoliageSelectionOutline.cs
- Source/Editor/Tools/Foliage/EditTab.cs
- Source/Editor/Tools/Foliage/FoliageTab.cs
- Source/Editor/Tools/Foliage/FoliageTypesGizmo.cs
- Source/Editor/Tools/Foliage/FoliageTypesGizmoMode.cs
- Source/Editor/Tools/Foliage/FoliageTypesOutline.cs
- Source/Editor/Tools/Foliage/FoliageTypesTab.cs
- Source/Editor/Tools/Foliage/PaintTab.cs
- Source/Editor/Tools/Terrain/CarveTab.cs
- Source/Editor/Viewport/Previews/MaterialPreview.cs
- Source/Editor/Viewport/Previews/TexturePreview.cs
- Source/Editor/Windows/ContentWindow.Navigation.cs
- Source/Editor/Windows/ContentWindow.Search.cs
- Source/Editor/Windows/ContentWindow.cs
- Source/Engine/Utilities/Screenshot.cpp
- Source/Engine/Utilities/Screenshot.h
- Source/ThirdParty/tinyexr/LICENSE

</details>



## Purpose and Scope

This document details the **Content Window** and asset management subsystem in Flax Engine. The `ContentWindow` serves as the primary editor workspace interface for browsing, searching, organizing, and operating on project assets, scripts, and folder hierarchies [Source/Editor/Windows/ContentWindow.cs:22-28](). Underlying this UI is the `ContentDatabaseModule`, which orchestrates workspace asset discovery, proxy registry management, and filesystem synchronization [Source/Editor/Modules/ContentDatabaseModule.cs:16-20]().

Sources: [Source/Editor/Windows/ContentWindow.cs:22-28](), [Source/Editor/Modules/ContentDatabaseModule.cs:16-20]()

---

## Architecture Overview

The Content Window and asset management framework spans multiple architectural layers, bridging managed UI controls (`ContentWindow`, `ContentView`), database tracking modules (`ContentDatabaseModule`), and proxy handlers (`ContentProxy`).

```mermaid
graph TB
    subgraph CodeEntitySpaceUI["UI & View Layer"]
        ContentWindow["ContentWindow [Source/Editor/Windows/ContentWindow.cs:27]"]
        ContentView["ContentView [Source/Editor/Content/GUI/ContentView.cs:54]"]
        Tree["Tree [Source/Editor/GUI/Tree/Tree.cs]"]
    end
    
    subgraph CodeEntitySpaceLogic["Database & Management Layer"]
        ContentDatabaseModule["ContentDatabaseModule [Source/Editor/Modules/ContentDatabaseModule.cs:19]"]
        ContentProxy["ContentProxy [Source/Editor/Content/Proxy/ContentProxy.cs]"]
    end
    
    subgraph CodeEntitySpaceSpecialization["Asset Proxies"]
        PrefabProxy["PrefabProxy [Source/Editor/Content/Proxy/PrefabProxy.cs:20]"]
        ModelProxy["ModelProxy [Source/Editor/Content/Proxy/ModelProxy.cs:18]"]
        CollisionDataProxy["CollisionDataProxy [Source/Editor/Content/Proxy/CollisionDataProxy.cs:42]"]
    end
    
    ContentWindow --> ContentView
    ContentWindow --> Tree
    ContentView --> ContentDatabaseModule
    ContentDatabaseModule --> ContentProxy
    ContentProxy --> PrefabProxy
    ContentProxy --> ModelProxy
    ContentProxy --> CollisionDataProxy
```
Sources: [Source/Editor/Windows/ContentWindow.cs:27-69](), [Source/Editor/Modules/ContentDatabaseModule.cs:19-48](), [Source/Editor/Content/Proxy/ContentProxy.cs](), [Source/Editor/Content/Proxy/PrefabProxy.cs:20](), [Source/Editor/Content/Proxy/ModelProxy.cs:18](), [Source/Editor/Content/Proxy/CollisionDataProxy.cs:42]()

---

## ContentWindow Components and Layout

The `ContentWindow` class extends `EditorWindow` and coordinates split panels, tree views, toolstrips, search boxes, and item views [Source/Editor/Windows/ContentWindow.cs:27-68]().

### Key Fields and Controls

| Field Name | Type | Code Reference & Role |
|------------|------|-----------------------|
| `_toolStrip` | `ToolStrip` | Top action bar housing import (`_importButton`) and creation (`_createNewButton`) triggers [Source/Editor/Windows/ContentWindow.cs:43-45]() |
| `_split` | `SplitPanel` | Divides the folder tree hierarchy panel and the asset content view panel [Source/Editor/Windows/ContentWindow.cs:34]() |
| `_tree` | `Tree` | Hierarchical project directory tree control [Source/Editor/Windows/ContentWindow.cs:52]() |
| `_view` | `ContentView` | Grid/list view displaying items in the active folder [Source/Editor/Windows/ContentWindow.cs:41]() |
| `_navigationUndo` / `_navigationRedo` | `Stack<ContentFolderTreeNode>` | Navigation history stacks for back/forward folder traversal [Source/Editor/Windows/ContentWindow.cs:66-67]() |

Sources: [Source/Editor/Windows/ContentWindow.cs:33-68]()

### Initialization Flow

When initialized via its constructor, `ContentWindow` configures common input actions, registers with `Editor.Options` for theme or setting updates, initializes the toolstrip and navigation button bindings, and sets up tree-to-view synchronization [Source/Editor/Windows/ContentWindow.cs:156-269]().

Sources: [Source/Editor/Windows/ContentWindow.cs:156-269]()

---

## Content Database and Proxy System

The `ContentDatabaseModule` tracks workspace directories (`Game`, `Engine`, and plugin projects) and manages an internal registry of `ContentProxy` instances [Source/Editor/Modules/ContentDatabaseModule.cs:32-48]().

```mermaid
graph TB
    subgraph CodeEntitySpaceDatabase["ContentDatabaseModule Registry"]
        ContentDatabaseModule["ContentDatabaseModule [Source/Editor/Modules/ContentDatabaseModule.cs:19]"]
        ProxyList["Proxy List [Source/Editor/Modules/ContentDatabaseModule.cs:47]"]
        GetProxy["GetProxy() / GetAssetProxy() [Source/Editor/Modules/ContentDatabaseModule.cs:129-180]"]
    end
    
    subgraph CodeEntitySpaceProxies["Specific Asset Proxies"]
        AssetProxy["AssetProxy [Source/Editor/Content/Proxy/AssetProxy.cs]"]
        BinaryAssetProxy["BinaryAssetProxy [Source/Editor/Content/Proxy/BinaryAssetProxy.cs]"]
        PrefabProxy["PrefabProxy [Source/Editor/Content/Proxy/PrefabProxy.cs:20]"]
        ModelProxy["ModelProxy [Source/Editor/Content/Proxy/ModelProxy.cs:18]"]
        CollisionDataProxy["CollisionDataProxy [Source/Editor/Content/Proxy/CollisionDataProxy.cs:42]"]
    end
    
    ContentDatabaseModule --> ProxyList
    ProxyList --> GetProxy
    GetProxy --> AssetProxy
    AssetProxy --> BinaryAssetProxy
    BinaryAssetProxy --> PrefabProxy
    BinaryAssetProxy --> ModelProxy
    BinaryAssetProxy --> CollisionDataProxy
```
Sources: [Source/Editor/Modules/ContentDatabaseModule.cs:19-48](), [Source/Editor/Modules/ContentDatabaseModule.cs:129-180](), [Source/Editor/Content/Proxy/AssetProxy.cs](), [Source/Editor/Content/Proxy/PrefabProxy.cs:20](), [Source/Editor/Content/Proxy/ModelProxy.cs:18](), [Source/Editor/Content/Proxy/CollisionDataProxy.cs:42]()

### Proxy Lookups and Resolution

`ContentDatabaseModule` provides helper functions to query proxies by item, type, file extension, or asset type name [Source/Editor/Modules/ContentDatabaseModule.cs:129-188](). For example, `GetProxy(string extension)` normalizes file extensions and iterates over registered proxies to locate matching handlers [Source/Editor/Modules/ContentDatabaseModule.cs:161-172](). `GetAssetProxy(string typeName, string path)` delegates acceptance checks to `AssetProxy.AcceptsAsset` [Source/Editor/Modules/ContentDatabaseModule.cs:180-188]().

Sources: [Source/Editor/Modules/ContentDatabaseModule.cs:129-188]()

---

## ContentItem Hierarchy and ContentView

`ContentView` is the main container control inside `ContentWindow` responsible for rendering collections of `ContentItem` objects in either uniform tiles or vertical list layouts (`ContentViewType`) [Source/Editor/Content/GUI/ContentView.cs:19-54]().

### Selection and Input Actions

`ContentView` maintains an item collection (`Items`) and a selection list (`Selection`) [Source/Editor/Content/GUI/ContentView.cs:56-57](). It incorporates an `InputActionsContainer` binding operations such as deletion, selecting all, deselecting, and renaming [Source/Editor/Content/GUI/ContentView.cs:187-212](). Rubber-band selection and drag-and-drop operations (such as dropping actors or files) are handled directly within its container methods [Source/Editor/Content/GUI/ContentView.cs:61-68]().

Sources: [Source/Editor/Content/GUI/ContentView.cs:54-212]()

---

## Specialized Asset Proxies and Tooling

Proxies define how specific asset types behave during creation, thumbnail generation, context-menu extension, and asset opening.

### PrefabProxy
`PrefabProxy` handles `.prefab` files (`PrefabItem`), opening them via `PrefabWindow`, and supporting prefab variant generation and thumbnail rendering using `PrefabPreview` [Source/Editor/Content/Proxy/PrefabProxy.cs:20-44](). It hooks into `OnContentWindowContextMenu` to add the "Create Prefab Variant" option [Source/Editor/Content/Proxy/PrefabProxy.cs:120-137]().

Sources: [Source/Editor/Content/Proxy/PrefabProxy.cs:20-137]()

### ModelProxy and CollisionDataProxy
`ModelProxy` manages `.flax` model assets (`ModelWindow`), supplying model previews (`ModelPreview`) and exposing custom context menu actions to generate collision data [Source/Editor/Content/Proxy/ModelProxy.cs:18-68](). `CollisionDataProxy` manages `CollisionData` assets and implements helper routines like `CreateCollisionDataFromModel` to reuse existing collision meshes or spawn async cooking tasks via mesh collision tools [Source/Editor/Content/Proxy/CollisionDataProxy.cs:42-154]().

Sources: [Source/Editor/Content/Proxy/ModelProxy.cs:18-68](), [Source/Editor/Content/Proxy/CollisionDataProxy.cs:42-154]()

---

## Search and Filtering

The Content Window provides recursive search mechanisms via text filter boxes (`_foldersSearchBox`, `_itemsSearchBox`) [Source/Editor/Windows/ContentWindow.cs:53-54](). Search filters match file names and asset queries, updating the tree and view visibility dynamically. Components like `ItemsListContextMenu` further leverage `QueryFilterHelper` to evaluate string matches, compute text highlight rectangles, and score item sorting based on exact or prefix matches [Source/Editor/GUI/ItemsListContextMenu.cs:83-145]().

Sources: [Source/Editor/Windows/ContentWindow.cs:53-54](), [Source/Editor/GUI/ItemsListContextMenu.cs:83-145]()

---

# Page: Scene Tree Window

# Scene Tree Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/AssetPickerValidator.cs
- Source/Editor/Content/Proxy/SceneProxy.cs
- Source/Editor/CustomEditors/Editors/AssetRefEditor.cs
- Source/Editor/CustomEditors/Editors/FlaxObjectRefEditor.cs
- Source/Editor/CustomEditors/Editors/ModelInstanceEntryEditor.cs
- Source/Editor/CustomEditors/Editors/TypeEditor.cs
- Source/Editor/GUI/AssetPicker.cs
- Source/Editor/GUI/Popups/RenamePopup.cs
- Source/Editor/GUI/Timeline/Tracks/SingleMediaAssetTrack.cs
- Source/Editor/GUI/Tree/Tree.cs
- Source/Editor/GUI/Tree/TreeNode.cs
- Source/Editor/GUI/Tree/TreeNodeWithAddons.cs
- Source/Editor/Gizmo/ViewportRubberBandSelector.cs
- Source/Editor/Modules/SceneEditingModule.cs
- Source/Editor/SceneGraph/ActorNode.cs
- Source/Editor/SceneGraph/Actors/CameraNode.cs
- Source/Editor/SceneGraph/Actors/NavMeshBoundsVolumeNode.cs
- Source/Editor/SceneGraph/Actors/SceneNode.cs
- Source/Editor/SceneGraph/Actors/UICanvasNode.cs
- Source/Editor/SceneGraph/Actors/UIControlNode.cs
- Source/Editor/SceneGraph/GUI/ActorTreeNode.cs
- Source/Editor/SceneGraph/SceneEditingTools.cs
- Source/Editor/SceneGraph/SceneGraphTools.cs
- Source/Editor/Surface/Elements/AssetSelect.cs
- Source/Editor/Tools/Terrain/CreateTerrainDialog.cs
- Source/Editor/Undo/Actions/DeleteActorsAction.cs
- Source/Editor/Undo/Actions/PasteActorsAction.cs
- Source/Editor/Windows/Assets/PrefabWindow.Actions.cs
- Source/Editor/Windows/Assets/PrefabWindow.Hierarchy.cs
- Source/Editor/Windows/Assets/PrefabWindow.Selection.cs
- Source/Editor/Windows/Assets/PrefabWindow.cs
- Source/Editor/Windows/EditGameWindow.cs
- Source/Editor/Windows/SceneTreeWindow.ContextMenu.cs
- Source/Editor/Windows/SceneTreeWindow.RenameWindow.cs
- Source/Editor/Windows/SceneTreeWindow.cs
- Source/Engine/Terrain/TerrainManager.cpp

</details>



The **Scene Tree Window** displays the hierarchical structure of actors in currently loaded scenes, allowing users to select, search, organize, and manipulate scene objects. It provides the primary interface for navigating and editing the scene graph in the Flax Editor.

For information about editing actor properties after selection, see [Properties Window and Custom Editors](#4.4). For details about the viewport where actors are visually manipulated, see [Editor Viewport Architecture](#5.1).

## Purpose and Responsibilities

The Scene Tree Window serves as the hierarchical navigation panel for scene editing. Its core responsibilities include:

- **Scene Graph Display**: Rendering the actor hierarchy as an expandable tree structure using `ActorTreeNode` controls [Source/Editor/Windows/SceneTreeWindow.cs:82-95]().
- **Selection Management**: Coordinating actor selection with other editor systems via the `SceneEditingModule` [Source/Editor/Modules/SceneEditingModule.cs:17-39]().
- **Search and Filtering**: Providing query-based filtering of actors by name, type, or script via a specialized `SearchBox` [Source/Editor/Windows/SceneTreeWindow.cs:62-68]().
- **Asset Integration**: Supporting drag-and-drop of assets, scripts, and actor types to spawn new objects into the scene [Source/Editor/Windows/SceneTreeWindow.cs:31-35]().
- **Context Operations**: Exposing scene editing operations (rename, duplicate, delete, etc.) via context menus [Source/Editor/Windows/SceneTreeWindow.ContextMenu.cs:24-33]().

Sources: [Source/Editor/Windows/SceneTreeWindow.cs:19-27](), [Source/Editor/Modules/SceneEditingModule.cs:17-39]()

## Architecture Overview

**Main Components and Data Flow**

```mermaid
graph TB
    SceneTreeWindow["SceneTreeWindow"]
    SearchBox["SearchBox"]
    TreePanel["Panel"]
    Tree["Tree"]
    RootNode["RootNode"]
    ActorTreeNodes["ActorTreeNode"]
    SceneEditingModule["SceneEditingModule"]
    DragHandlers["DragHandlers"]
    
    SceneTreeWindow -->|Contains| SearchBox
    SceneTreeWindow -->|Contains| TreePanel
    TreePanel -->|Contains| Tree
    Tree -->|Root child| RootNode
    RootNode -->|Children| ActorTreeNodes
    ActorTreeNodes -->|UpdateFilter| SearchBox
    Tree -->|SelectedChanged| SceneTreeWindow
    SceneTreeWindow -->|Select/Deselect| SceneEditingModule
    SceneEditingModule -->|SelectionChanged| SceneTreeWindow
    SceneTreeWindow -->|OnDragEnter/Drop| DragHandlers
    DragHandlers -->|Spawn| SceneEditingModule
```

The window uses a bidirectional synchronization pattern where `Tree.SelectedChanged` updates `SceneEditingModule.Selection`, and `SceneEditingModule.SelectionChanged` updates the tree's visual selection state [Source/Editor/Windows/SceneTreeWindow.cs:93](), [Source/Editor/Modules/SceneEditingModule.cs:39]().

Sources: [Source/Editor/Windows/SceneTreeWindow.cs:23-114](), [Source/Editor/Modules/SceneEditingModule.cs:16-62]()

## Tree Node Structure

**ActorTreeNode Hierarchy**

```mermaid
graph TB
    TreeNode["TreeNode"]
    ActorTreeNode["ActorTreeNode"]
    ActorNode["ActorNode"]
    Actor["Actor"]
    
    TreeNode -->|"extends"| ActorTreeNode
    ActorTreeNode -->|"_actorNode"| ActorNode
    ActorNode -->|".Actor"| Actor
    ActorTreeNode -->|"Parent/Children"| ActorTreeNode
```

Each `ActorTreeNode` serves as a GUI proxy for an `ActorNode` in the scene graph. The node is linked via `LinkNode()` [Source/Editor/SceneGraph/GUI/ActorTreeNode.cs:63-85]() which:

1. Stores reference to the `ActorNode` in `_actorNode`.
2. Caches `actor.OrderInParent` for efficient sorting [Source/Editor/SceneGraph/GUI/ActorTreeNode.cs:69]().
3. Sets visibility based on `HideFlags.HideInHierarchy` [Source/Editor/SceneGraph/GUI/ActorTreeNode.cs:70]().
4. Restores expansion state from project cache using actor ID [Source/Editor/SceneGraph/GUI/ActorTreeNode.cs:74]().

Sources: [Source/Editor/SceneGraph/GUI/ActorTreeNode.cs:22-153]()

## Selection and Editing Operations

The `SceneEditingModule` manages the global selection state and coordinates undoable actions for scene modifications.

### Selection Synchronization
The selection flow is bidirectional between the tree UI and the module:
- **`Tree_OnSelectedChanged`**: Converts selected `TreeNode` instances to node instances and updates `Editor.SceneEditing`.
- **`SelectionChange`**: In the module, selection changes are wrapped in a `SelectionChangeAction` for Undo support [Source/Editor/Modules/SceneEditingModule.cs:195]().

### Editing Operations
Common operations are exposed via context menus and mapped to `SceneEditingModule` functions:

| Operation | Implementation | Undo Action |
| :--- | :--- | :--- |
| **Rename** | `RenameSelection()` [Source/Editor/Windows/SceneTreeWindow.cs:113]() | `RenameUndoAction` [Source/Editor/SceneGraph/GUI/ActorTreeNode.cs:6](), [Source/Editor/Windows/SceneTreeWindow.RenameWindow.cs:14](). |
| **Duplicate** | `Editor.SceneEditing.Duplicate()` [Source/Editor/Windows/SceneTreeWindow.ContextMenu.cs:54]() | `PasteActorsAction` |
| **Delete** | `Editor.SceneEditing.Delete()` [Source/Editor/Windows/SceneTreeWindow.ContextMenu.cs:64]() | `DeleteActorsAction` |
| **Paste** | `Editor.SceneEditing.Paste()` [Source/Editor/Windows/SceneTreeWindow.ContextMenu.cs:72]() | `PasteActorsAction` |

Sources: [Source/Editor/Modules/SceneEditingModule.cs:88-191](), [Source/Editor/Windows/SceneTreeWindow.ContextMenu.cs:50-76]()

## Search and Filtering System

The search box supports multiple filter types with prefix operators [Source/Editor/Windows/SceneTreeWindow.cs:67]():

| Prefix | Filter Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `s:` | Script Type | `s:PlayerController` | Actors with scripts matching the type name. |
| `a:` | Actor Type | `a:PointLight` | Actors of specific engine type. |
| `c:` | Control Type | `c:Button` | UIControl actors with specific control type. |
| _(none)_ | Name Match | `Player` | Actors with matching names (with character highlighting). |

**Filter Update Flow**
The `ActorTreeNode.UpdateFilter()` method [Source/Editor/SceneGraph/GUI/ActorTreeNode.cs:167-172]() implements the recursive filtering logic. It checks the actor and its scripts, and if a match is found, it ensures the node and its parents are visible while expanding the hierarchy.

Sources: [Source/Editor/Windows/SceneTreeWindow.cs:172-196](), [Source/Editor/SceneGraph/GUI/ActorTreeNode.cs:167-210]()

## Drag and Drop System

The window utilizes `DragHandlers` to process incoming drag data from the Content Window or Toolbox.

```mermaid
graph LR
    DragEnter["OnDragEnter"]
    Validate["ValidateCallback"]
    DragAssets["DragAssets"]
    DragActorType["DragActorType"]
    DragScriptItems["DragScriptItems"]
    Spawn["SpawnActor"]

    DragEnter --> DragAssets
    DragEnter --> DragActorType
    DragEnter --> DragScriptItems
    DragAssets --> Validate
    DragActorType --> Validate
    DragScriptItems --> Validate
    Validate -- "Success" --> Spawn
```

- **`_dragAssets`**: Handles assets like Prefabs or Models [Source/Editor/Windows/SceneTreeWindow.cs:31]().
- **`_dragActorType`**: Handles native/scripted actor types [Source/Editor/Windows/SceneTreeWindow.cs:32]().
- **`_dragScriptItems`**: Handles C# script files being dragged to spawn their associated actor types [Source/Editor/Windows/SceneTreeWindow.cs:34]().

Sources: [Source/Editor/Windows/SceneTreeWindow.cs:31-36]()

## Integration with Prefab Window

The **Prefab Window** uses a specialized version of the scene tree logic to edit prefab assets in isolation.

| Feature | Scene Tree Window | Prefab Window |
| :--- | :--- | :--- |
| **Root Node** | `Editor.Scene.Root` [Source/Editor/Windows/SceneTreeWindow.cs:83]() | `CustomRootNode` [Source/Editor/Windows/Assets/PrefabWindow.Hierarchy.cs:21]() |
| **Graph** | Global `Level` scenes | `LocalSceneGraph` [Source/Editor/Windows/Assets/PrefabWindow.cs:79]() |
| **Undo** | Global `Editor.Undo` | Local `_undo` instance [Source/Editor/Windows/Assets/PrefabWindow.cs:44]() |
| **Context** | Scene Editor | `ISceneEditingContext` [Source/Editor/Windows/Assets/PrefabWindow.cs:24]() |

The Prefab Window implements its own `SceneTreePanel` [Source/Editor/Windows/Assets/PrefabWindow.Hierarchy.cs:63]() and selection logic to ensure modifications only affect the asset being edited.

Sources: [Source/Editor/Windows/Assets/PrefabWindow.cs:23-95](), [Source/Editor/Windows/Assets/PrefabWindow.Hierarchy.cs:21-72]()

---

# Page: Properties Window and Custom Editors

# Properties Window and Custom Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/CustomEditor.cs
- Source/Editor/CustomEditors/CustomEditorPresenter.cs
- Source/Editor/CustomEditors/Dedicated/ActorEditor.cs
- Source/Editor/CustomEditors/Dedicated/CurveObjectEditor.cs
- Source/Editor/CustomEditors/Dedicated/RagdollEditor.cs
- Source/Editor/CustomEditors/Dedicated/ScriptsEditor.cs
- Source/Editor/CustomEditors/Editors/ActorLayerEditor.cs
- Source/Editor/CustomEditors/Editors/ActorStaticFlagsEditor.cs
- Source/Editor/CustomEditors/Editors/ActorTransformEditor.cs
- Source/Editor/CustomEditors/Editors/ArrayEditor.cs
- Source/Editor/CustomEditors/Editors/CollectionEditor.cs
- Source/Editor/CustomEditors/Editors/DictionaryEditor.cs
- Source/Editor/CustomEditors/Editors/DoubleEditor.cs
- Source/Editor/CustomEditors/Editors/EnumEditor.cs
- Source/Editor/CustomEditors/Editors/FloatEditor.cs
- Source/Editor/CustomEditors/Editors/GenericEditor.cs
- Source/Editor/CustomEditors/Editors/ListEditor.cs
- Source/Editor/CustomEditors/Editors/QuaternionEditor.cs
- Source/Editor/CustomEditors/Editors/Vector2Editor.cs
- Source/Editor/CustomEditors/Editors/Vector3Editor.cs
- Source/Editor/CustomEditors/Editors/Vector4Editor.cs
- Source/Editor/CustomEditors/Elements/Container/GroupElement.cs
- Source/Editor/CustomEditors/Elements/DoubleValueElement.cs
- Source/Editor/CustomEditors/Elements/EnumElement.cs
- Source/Editor/CustomEditors/Elements/FloatValueElement.cs
- Source/Editor/CustomEditors/LayoutElementsContainer.cs
- Source/Editor/CustomEditors/SyncPointEditor.cs
- Source/Editor/CustomEditors/Values/ValueContainer.cs
- Source/Editor/GUI/ComboBox.cs
- Source/Editor/GUI/ContextMenu/ContextMenu.cs
- Source/Editor/GUI/ContextMenu/ContextMenuButton.cs
- Source/Editor/GUI/ContextMenu/ContextMenuChildMenu.cs
- Source/Editor/GUI/EnumComboBox.cs
- Source/Editor/GUI/Input/DoubleValueBox.cs
- Source/Editor/GUI/Input/FloatValueBox.cs
- Source/Editor/GUI/Input/SearchBox.cs
- Source/Editor/GUI/Splitter.cs
- Source/Editor/GUI/Timeline/Tracks/ConductorTrack.cs
- Source/Editor/Modules/PrefabsModule.cs
- Source/Editor/Options/GeneralOptions.cs
- Source/Editor/SceneGraph/Actors/AnimatedModelNode.cs
- Source/Editor/Utilities/ShuntingYardParser.cs
- Source/Editor/Utilities/Units.cs
- Source/Editor/Windows/PropertiesWindow.cs
- Source/Engine/Level/Actors/Ragdoll.cpp
- Source/Engine/Level/Actors/Ragdoll.h
- Source/Engine/Physics/CollisionData.cs
- Source/Engine/Scripting/Attributes/CollectionAttribute.cs
- Source/Engine/Scripting/Attributes/Editor/EnumDisplayAttribute.cs
- Source/Engine/Scripting/Attributes/Editor/RequireActorAttribute.cs
- Source/Engine/Scripting/Attributes/Editor/RequireScriptAttribute.cs
- Source/Engine/Scripting/Attributes/Editor/ValueCategoryAttribute.cs
- Source/Engine/UI/GUI/Panels/DropPanel.cs
- Source/Engine/Utilities/Utils.cs

</details>



## Purpose and Scope

The Properties Window and Custom Editors system provides the primary interface for inspecting and modifying object properties in Flax Editor. This system dynamically generates property UI based on selected objects, supports multi-object editing with undo/redo, and provides specialized editors for common data types like vectors, quaternions, and transforms. It utilizes a hierarchical layout system to represent complex data structures and components like scripts and actors.

Sources: [Source/Editor/Windows/PropertiesWindow.cs:18-24](), [Source/Editor/CustomEditors/CustomEditor.cs:38-43]()

## System Architecture

The properties editing system consists of several interconnected components that work together to present and modify object properties.

```mermaid
graph TB
    subgraph "UI Layer"
        PropsWin["PropertiesWindow"]
        Panel["CustomEditorPresenter.PresenterPanel"]
    end
    
    subgraph "Presentation Layer"
        Presenter["CustomEditorPresenter"]
        RootEditor["CustomEditorPresenter.RootEditor"]
        ValueContainer["ValueContainer"]
    end
    
    subgraph "Editor Layer"
        CustomEditor["CustomEditor"]
        GenericEd["GenericEditor"]
        ActorEd["ActorEditor"]
        ScriptsEd["ScriptsEditor"]
        CollectionEd["CollectionEditor"]
    end
    
    subgraph "Layout System"
        LayoutContainer["LayoutElementsContainer"]
        Elements["FloatValueElement / GroupElement"]
    end
    
    PropsWin -->|"contains"| Panel
    Panel -->|"contains"| Presenter
    Presenter -->|"manages"| RootEditor
    Presenter -->|"holds"| ValueContainer
    RootEditor -->|"creates"| CustomEditor
    CustomEditor -->|"generates"| LayoutContainer
    LayoutContainer -->|"creates"| Elements
    
    GenericEd -.->|"extends"| CustomEditor
    ActorEd -.->|"extends"| GenericEd
    ScriptsEd -.->|"extends"| CustomEditor
    CollectionEd -.->|"extends"| CustomEditor
```

**Architecture Overview**

Sources: [Source/Editor/Windows/PropertiesWindow.cs:20-82](), [Source/Editor/CustomEditors/CustomEditorPresenter.cs:78-130](), [Source/Editor/CustomEditors/CustomEditor.cs:42-104]()

## PropertiesWindow

The `PropertiesWindow` class is the main editor window that displays properties of selected scene objects. It acts as a container for the `CustomEditorPresenter` and manages integration with the editor's selection system.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Display selected objects | Listens to `Editor.SceneEditing.SelectionChanged` [Source/Editor/Windows/PropertiesWindow.cs:110]() |
| Scroll position caching | Stores per-actor scroll values in `_actorScrollValues` [Source/Editor/Windows/PropertiesWindow.cs:27-148]() |
| Lock selection feature | `LockSelection` property prevents automatic updates [Source/Editor/Windows/PropertiesWindow.cs:53-64]() |
| Scale linking state | `ScaleLinked` property for uniform scale editing [Source/Editor/Windows/PropertiesWindow.cs:43]() |
| Undo integration | Provides undo objects via `GetUndoObjects` [Source/Editor/Windows/PropertiesWindow.cs:151-154]() |

### Integration Points

The `PropertiesWindow` implements the `IPresenterOwner` interface [Source/Editor/Windows/PropertiesWindow.cs:23](), which allows the presenter to access the editor context:
- `PresenterViewport` - links to the main editor viewport [Source/Editor/Windows/PropertiesWindow.cs:67]()
- `SceneContext` - provides access to selection and editing operations [Source/Editor/Windows/PropertiesWindow.cs:67]()
- `Selection` - returns the current selection [Source/Editor/Windows/PropertiesWindow.cs:163-165]()

Sources: [Source/Editor/Windows/PropertiesWindow.cs:20-166]()

## CustomEditorPresenter

The `CustomEditorPresenter` is the core system that dynamically generates property UI for selected objects. It manages editor creation, layout building, and change tracking.

### Core Components

- **PresenterPanel**: A specialized `VerticalPanel` that hosts the UI and triggers the `Update()` loop for editors [Source/Editor/CustomEditors/CustomEditorPresenter.cs:85-130]().
- **RootEditor**: A special `SyncPointEditor` that acts as the entry point for the editor hierarchy [Source/Editor/CustomEditors/CustomEditorPresenter.cs:136-198]().
- **ValueContainer**: Holds the list of objects currently being edited, tracking type consistency and reference values (for prefabs) [Source/Editor/CustomEditors/Values/ValueContainer.cs:18-160]().

### Feature Flags

The `FeatureFlags` enum [Source/Editor/CustomEditors/CustomEditorPresenter.cs:18-40]() controls optional behaviors:
- `CacheExpandedGroups`: Preserve expanded groups using project cache [Source/Editor/CustomEditors/CustomEditorPresenter.cs:29]().
- `UsePrefab`: Enable prefab-related features (revert to prefab) [Source/Editor/CustomEditors/CustomEditorPresenter.cs:33]().
- `UseDefault`: Enable default-value features (revert to default) [Source/Editor/CustomEditors/CustomEditorPresenter.cs:38]().

Sources: [Source/Editor/CustomEditors/CustomEditorPresenter.cs:15-130]()

## Custom Editor System

Custom editors are the building blocks that generate property UI for specific types. Each editor inherits from `CustomEditor` and implements `Initialize()` to build its layout.

### CustomEditor Base Class

The `CustomEditor` abstract class [Source/Editor/CustomEditors/CustomEditor.cs:42]() provides the foundation:
- **DisplayStyle**: Controls if the editor is a `Group`, `Inline`, or `InlineIntoParent` [Source/Editor/CustomEditors/CustomEditor.cs:20-36]().
- **Lifecycle**: Managed via `Initialize`, `Refresh`, and `Cleanup` [Source/Editor/CustomEditors/CustomEditor.cs:121-137]().
- **Rebuild**: `RebuildLayout()` allows an editor to trigger a UI refresh if its internal state changes [Source/Editor/CustomEditors/CustomEditor.cs:179-188]().
- **Buttons**: Automatically generates buttons for methods marked with `[ButtonAttribute]` [Source/Editor/CustomEditors/CustomEditor.cs:139-158]().

Sources: [Source/Editor/CustomEditors/CustomEditor.cs:1-188]()

### Layout Elements Container

The `LayoutElementsContainer` provides a fluent API for building property UI elements [Source/Editor/CustomEditors/LayoutElementsContainer.cs:20](). It handles grouping, panels, and individual value elements.

**Common Layout Elements:**
- `Group()`: Creates a collapsible `DropPanel` [Source/Editor/CustomEditors/LayoutElementsContainer.cs:119-150]().
- `HorizontalPanel()` / `VerticalPanel()`: Layout containers [Source/Editor/CustomEditors/LayoutElementsContainer.cs:155-171]().
- `Button()`: Adds a standard button [Source/Editor/CustomEditors/LayoutElementsContainer.cs:173-181]().

Sources: [Source/Editor/CustomEditors/LayoutElementsContainer.cs:1-181]()

## Specialized Editors

### GenericEditor

The `GenericEditor` is the default implementation used when no specific editor is registered for a type. It uses reflection to find all inspectable fields/properties and creates UI for them [Source/Editor/CustomEditors/Editors/GenericEditor.cs:23-24]().

- **ItemInfo**: Describes property metadata (Order, Display, CustomEditor attributes) [Source/Editor/CustomEditors/Editors/GenericEditor.cs:29-140]().
- **Sorting**: Items are sorted by `EditorOrderAttribute` or declaration order [Source/Editor/CustomEditors/Editors/GenericEditor.cs:153-176]().

Sources: [Source/Editor/CustomEditors/Editors/GenericEditor.cs:1-176]()

### ActorEditor and Prefab Functionality

The `ActorEditor` handles specialized UI for `Actor` objects, including prefab diffing and reverting [Source/Editor/CustomEditors/Dedicated/ActorEditor.cs:25-27]().

- **Prefab UI**: If an actor has a prefab link, it displays "Select Prefab", "Edit Prefab", and "View Changes" buttons [Source/Editor/CustomEditors/Dedicated/ActorEditor.cs:54-106]().
- **Reference Values**: It sets the `ValueContainer` reference value to the default prefab instance to enable diffing [Source/Editor/CustomEditors/Dedicated/ActorEditor.cs:66]().
- **Scripts Editor**: Injects a specialized `ScriptsEditor` for managing actor scripts [Source/Editor/CustomEditors/Dedicated/ActorEditor.cs:36-44]().

Sources: [Source/Editor/CustomEditors/Dedicated/ActorEditor.cs:19-122]()

### CollectionEditor

`CollectionEditor` provides the base for `ArrayEditor`, `ListEditor`, and `DictionaryEditor` [Source/Editor/CustomEditors/Editors/CollectionEditor.cs:27-28]().

- **Reordering**: Uses `CollectionItemLabel` with drag-and-drop support to reorder elements [Source/Editor/CustomEditors/Editors/CollectionEditor.cs:33-110]().
- **Context Menu**: Provides "Duplicate", "Move up/down", and "Remove" actions [Source/Editor/CustomEditors/Editors/CollectionEditor.cs:68-87]().

Sources: [Source/Editor/CustomEditors/Editors/CollectionEditor.cs:21-110]()

### ScriptsEditor

The `ScriptsEditor` is a dedicated editor for the `Actor.Scripts` collection [Source/Editor/CustomEditors/Dedicated/ScriptsEditor.cs:57]().

- **DragAreaControl**: Provides a "Add script" button and a drag-and-drop area for adding scripts to actors [Source/Editor/CustomEditors/Dedicated/ScriptsEditor.cs:47-81]().
- **Script Validation**: Checks for `RequireActorAttribute` when suggesting scripts to add [Source/Editor/CustomEditors/Dedicated/ScriptsEditor.cs:101-113]().

Sources: [Source/Editor/CustomEditors/Dedicated/ScriptsEditor.cs:1-184]()

## Data Flow and Pipeline

The following diagram illustrates how data flows from a UI change back to the underlying object and through the Undo system.

```mermaid
sequenceDiagram
    participant UI as "FloatValueBox"
    participant Ed as "Vector3Editor"
    participant Pres as "CustomEditorPresenter"
    participant Val as "ValueContainer"
    participant Undo as "Undo"
    participant Obj as "Actor"

    UI->>Ed: "ValueChanged event"
    Ed->>Ed: "OnValueChanged()"
    Ed->>Pres: "SetValue(newValue)"
    Pres->>Undo: "AddAction(UndoAction)"
    Pres->>Val: "Set(newValue)"
    Val->>Obj: "Reflection SetValue()"
    Pres->>Ed: "Refresh()"
    Ed->>UI: "Update UI text"
```

**Property Modification Pipeline**

Sources: [Source/Editor/CustomEditors/Editors/Vector3Editor.cs:151-173](), [Source/Editor/CustomEditors/Values/ValueContainer.cs:18-197]()

## Implementation Details

### ActorTransformEditor

Provides axis-colored editors for Position, Orientation, and Scale [Source/Editor/CustomEditors/Editors/ActorTransformEditor.cs:12-13]().
- **Scale Linking**: The `ScaleEditor` uses `PropertiesWindow.ScaleLinked` to synchronize X, Y, and Z components for uniform scaling [Source/Editor/CustomEditors/Editors/ActorTransformEditor.cs:102-155]().
- **Axis Colors**: Defines static colors for X (Red), Y (Green), and Z (Blue) axes [Source/Editor/CustomEditors/Editors/ActorTransformEditor.cs:17-27]().

### ValueContainer Reference Values

The `ValueContainer` supports a `ReferenceValue` [Source/Editor/CustomEditors/Values/ValueContainer.cs:38](). This is used by the prefab system to detect modifications. If a value differs from the reference, `IsReferenceValueModified` returns true, triggering visual highlights in the UI [Source/Editor/CustomEditors/Values/ValueContainer.cs:188-197]().

Sources: [Source/Editor/CustomEditors/Values/ValueContainer.cs:23-197](), [Source/Editor/CustomEditors/Dedicated/ActorEditor.cs:54-67]()

---

# Page: Asset Preview Windows and Timeline

# Asset Preview Windows and Timeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/GUI/CurveEditor.Base.cs
- Source/Editor/GUI/CurveEditor.Contents.cs
- Source/Editor/GUI/CurveEditor.cs
- Source/Editor/GUI/IKeyframesEditor.cs
- Source/Editor/GUI/IKeyframesEditorContext.cs
- Source/Editor/GUI/Timeline/AnimationTimeline.cs
- Source/Editor/GUI/Timeline/GUI/Background.cs
- Source/Editor/GUI/Timeline/GUI/KeyframesEditor.cs
- Source/Editor/GUI/Timeline/GUI/PositionHandle.cs
- Source/Editor/GUI/Timeline/GUI/TimelineEdge.cs
- Source/Editor/GUI/Timeline/Media.cs
- Source/Editor/GUI/Timeline/Timeline.Data.cs
- Source/Editor/GUI/Timeline/Timeline.UI.cs
- Source/Editor/GUI/Timeline/Timeline.cs
- Source/Editor/GUI/Timeline/Track.cs
- Source/Editor/GUI/Timeline/TrackArchetype.cs
- Source/Editor/GUI/Timeline/Tracks/ActorTrack.cs
- Source/Editor/GUI/Timeline/Tracks/AnimationEventTrack.cs
- Source/Editor/GUI/Timeline/Tracks/AudioTrack.cs
- Source/Editor/GUI/Timeline/Tracks/CameraCutTrack.cs
- Source/Editor/GUI/Timeline/Tracks/CurvePropertyTrack.cs
- Source/Editor/GUI/Timeline/Tracks/EventTrack.cs
- Source/Editor/GUI/Timeline/Tracks/KeyframesPropertyTrack.cs
- Source/Editor/GUI/Timeline/Tracks/MemberTrack.cs
- Source/Editor/GUI/Timeline/Tracks/NestedSceneAnimationTrack.cs
- Source/Editor/GUI/Timeline/Tracks/ObjectTrack.cs
- Source/Editor/GUI/Timeline/Tracks/ParticleEmitterTrack.cs
- Source/Editor/GUI/Timeline/Tracks/PostProcessMaterialTrack.cs
- Source/Editor/GUI/Timeline/Tracks/ScreenFadeTrack.cs
- Source/Editor/GUI/Timeline/Undo/AddRemoveTrackAction.cs
- Source/Editor/Gizmo/UIEditorGizmo.cs
- Source/Editor/Viewport/Previews/AnimatedModelPreview.cs
- Source/Editor/Viewport/Previews/AnimationPreview.cs
- Source/Editor/Viewport/Previews/AssetPreview.cs
- Source/Editor/Viewport/Previews/CubeTexturePreview.cs
- Source/Editor/Viewport/Previews/ModelBasePreview.cs
- Source/Editor/Viewport/Previews/ModelPreview.cs
- Source/Editor/Viewport/Previews/ParticleEmitterPreview.cs
- Source/Editor/Viewport/Previews/ParticleSystemPreview.cs
- Source/Editor/Viewport/Previews/SkinnedModelPreview.cs
- Source/Editor/Windows/Assets/AnimationGraphWindow.cs
- Source/Editor/Windows/Assets/AnimationWindow.cs
- Source/Editor/Windows/Assets/AudioClipWindow.cs
- Source/Editor/Windows/Assets/CollisionDataWindow.cs
- Source/Editor/Windows/Assets/CubeTextureWindow.cs
- Source/Editor/Windows/Assets/MaterialInstanceWindow.cs
- Source/Editor/Windows/Assets/MaterialWindow.cs
- Source/Editor/Windows/Assets/ModelWindow.cs
- Source/Editor/Windows/Assets/ParticleEmitterWindow.cs
- Source/Editor/Windows/Assets/ParticleSystemWindow.cs
- Source/Editor/Windows/Assets/SceneAnimationWindow.cs
- Source/Editor/Windows/Assets/SkeletonMaskWindow.cs
- Source/Editor/Windows/Assets/SkinnedModelWindow.cs
- Source/Editor/Windows/Assets/SpriteAtlasWindow.cs
- Source/Editor/Windows/Assets/TextureWindow.cs
- Source/Engine/Animations/Animations.cpp
- Source/Engine/Animations/Animations.h
- Source/Engine/Content/Assets/AnimationGraph.cpp
- Source/Engine/Content/Assets/AnimationGraph.h
- Source/Engine/Content/Assets/AnimationGraphFunction.cpp
- Source/Engine/Content/Assets/AnimationGraphFunction.h
- Source/Engine/Content/Assets/Material.cpp
- Source/Engine/Content/Assets/Material.h
- Source/Engine/Content/Assets/MaterialInstance.cpp
- Source/Engine/Content/Assets/MaterialInstance.h
- Source/Engine/Content/Assets/RawDataAsset.cpp
- Source/Engine/Content/Assets/RawDataAsset.h
- Source/Engine/Graphics/Materials/MaterialInfo.h
- Source/Engine/Level/Scene/SceneCSGData.cpp
- Source/Engine/Navigation/NavMeshData.cpp
- Source/Engine/Navigation/NavMeshData.h
- Source/Engine/Particles/ParticleEmitter.cpp
- Source/Engine/Particles/ParticleEmitter.h
- Source/Engine/Particles/ParticleEmitterFunction.cpp
- Source/Engine/Particles/ParticlesData.cpp
- Source/Engine/Particles/ParticlesData.h
- Source/Engine/Renderer/Utils/BitonicSort.cpp
- Source/Engine/Renderer/Utils/BitonicSort.h
- Source/Engine/UI/GUI/Panels/Panel.cs
- Source/Engine/UI/GUI/Panels/ScrollBar.cs

</details>



The Asset Preview Windows and Timeline systems provide the primary interface for inspecting, modifying, and animating assets within the Flax Editor. This system bridges high-level asset management with specialized visual editors for models, animations, materials, and time-based sequences.

## Asset Editor Windows

Asset editor windows are specialized UI containers derived from `AssetEditorWindow` or `ClonedAssetEditorWindowBase<T>`. They typically consist of a 3D/2D preview viewport, a properties inspector, and asset-specific editing controls (e.g., a node graph or a timeline).

### Model and Skinned Model Windows
The `ModelWindow` and `SkinnedModelWindow` allow developers to inspect geometry, configure Level of Detail (LOD) settings, manage material slots, and generate Signed Distance Fields (SDF) for global illumination.

*   **ModelWindow**: Focuses on static meshes, providing tools for rebuilding SDF data via `Asset.GenerateSDF` [Source/Editor/Windows/Assets/ModelWindow.cs:122-140]() and managing mesh import settings using `ModelImportSettings` [Source/Editor/Windows/Assets/ModelWindow.cs:88-90]().
*   **SkinnedModelWindow**: Extends functionality to include skeleton hierarchy visualization using a `Tree` control [Source/Editor/Windows/Assets/SkinnedModelWindow.cs:62-116](), bone management, and blend shape testing via `SetBlendShapeWeight` [Source/Editor/Windows/Assets/SkinnedModelWindow.cs:118-137]().

Sources: [Source/Editor/Windows/Assets/ModelWindow.cs:24-145](), [Source/Editor/Windows/Assets/SkinnedModelWindow.cs:28-165]()

### Animation and Audio Windows
*   **AnimationWindow**: Uses a virtual `AnimationGraph` created via `FlaxEngine.Content.CreateVirtualAsset<AnimationGraph>()` to playback and preview animation clips on a selected `SkinnedModel` [Source/Editor/Windows/Assets/AnimationWindow.cs:52-56]().

Sources: [Source/Editor/Windows/Assets/AnimationWindow.cs:27-152]()

## Asset Preview Viewports

Asset previews are hosted in `AssetPreview` viewports, which provide a controlled rendering environment for assets.

| Class | Purpose | Key Features |
| :--- | :--- | :--- |
| `AssetPreview` | Base class for asset viewports | Lighting setup, environment map, basic camera integration [Source/Editor/Viewport/Previews/AssetPreview.cs:15](). |
| `ModelPreview` | Static mesh preview | LOD selection, floor toggle, and debug drawing for Normals/Tangents [Source/Editor/Viewport/Previews/ModelPreview.cs:87-151](). |
| `AnimatedModelPreview` | Skinned mesh preview | Skeleton debug draw (`ShowNodes`), node names, and playback speed control [Source/Editor/Viewport/Previews/AnimatedModelPreview.cs:46-122](). |

Sources: [Source/Editor/Viewport/Previews/AssetPreview.cs:15-195](), [Source/Editor/Viewport/Previews/ModelPreview.cs:16-196](), [Source/Editor/Viewport/Previews/AnimatedModelPreview.cs:15-187]()

## Timeline System

The `Timeline` is a sophisticated UI control used for time-based media editing, including camera tracks, audio mixing, and event tracking. It is defined as a `partial class Timeline : ContainerControl, IKeyframesEditorContext` [Source/Editor/GUI/Timeline/Timeline.cs:22]().

### Timeline Architecture
The system is built on a modular track-and-media architecture:
1.  **Timeline**: Manages the time axis, playback state via `PlaybackStates` [Source/Editor/GUI/Timeline/Timeline.cs:112-138](), and tracks.
2.  **Track**: A horizontal row representing a specific property or object.
3.  **Media**: Visual blocks within a track that define the duration or active range of an effect.

### Data Flow: Timeline to Code Entities

Diagram: TimelineArchitectureMap
```mermaid
graph TD
    subgraph "UI Space"
        TimelineControl["Timeline (Timeline.cs:22)"] --> TrackCls["Track (Track.cs)"]
        TrackCls --> MediaCls["Media (Media.cs)"]
    end

    subgraph "Code Entity Space"
        IKeyframesEditorContext["IKeyframesEditorContext"] <|-- TimelineControl
        PlaybackStates["PlaybackStates (Timeline.cs:112)"] --> TimelineControl
        TimeShowModes["TimeShowModes (Timeline.cs:91)"] --> TimelineControl
        FramesPerSecond["_framesPerSecond (Timeline.cs:183)"] --> TimelineControl
    end
```
Sources: [Source/Editor/GUI/Timeline/Timeline.cs:22-203](), [Source/Editor/GUI/Timeline/Timeline.cs:91-138]()

## Curve Editor

The `CurveEditor<T>` is a generic control for editing mathematical curves. It supports various keyframe value types where `T : new()` [Source/Editor/GUI/CurveEditor.cs:20]().

### Keyframe Manipulation
The `CurveEditor` manages a collection of `KeyframePoint` controls. Key implementation details include:
*   **Selection**: Box selection logic is handled in `ContentsBase.UpdateSelection` [Source/Editor/GUI/CurveEditor.Contents.cs:130-174]().
*   **Interpolation**: Supports preset definitions for linear or smooth tangents [Source/Editor/GUI/CurveEditor.cs:51-62]().
*   **Editing Popup**: The editor provides a `Popup` context menu (derived from `ContextMenuBase`) for precise numerical entry of keyframe values, utilizing `CustomEditorPresenter` [Source/Editor/GUI/CurveEditor.cs:64-169]().

### Curve Editor Execution Pipeline

Diagram: CurveEditorExecutionMap
```mermaid
graph LR
    subgraph "UI Space"
        CurveEditorCls["CurveEditor<T> (CurveEditor.cs:20)"] --> ContentsBaseCls["ContentsBase (CurveEditor.Contents.cs:20)"]
        ContentsBaseCls --> KeyframePointCls["KeyframePoint"]
    end

    subgraph "Code Entity Space"
        KeyframePointCls --> UpdateSelectionFn["UpdateSelection (CurveEditor.Contents.cs:130)"]
        UpdateSelectionFn --> SetKeyframeInternal["SetKeyframeInternal"]
        SetKeyframeInternal --> UpdateKeyframes["UpdateKeyframes"]
    end
```
Sources: [Source/Editor/GUI/CurveEditor.cs:20-197](), [Source/Editor/GUI/CurveEditor.Contents.cs:20-174]()

## UI Editor and Gizmos

Specialized asset windows like the Prefab window for UI use `UIEditorRoot` and `UIEditorCamera`.
*   **UIEditorCamera**: Calculates bounds of selected `UIControl` or `UICanvas` actors to focus the view [Source/Editor/Gizmo/UIEditorGizmo.cs:19-69]().
*   **UIEditorRoot**: Provides a container for UI controls in the viewport, supporting panning and zooming via view states [Source/Editor/Gizmo/UIEditorGizmo.cs:96-206]().

Sources: [Source/Editor/Gizmo/UIEditorGizmo.cs:19-206]()

---

# Page: Viewport and Scene Editing

# Viewport and Scene Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/Gizmo/RotationAxis.flax
- Content/Editor/Gizmo/ScaleAxis.flax
- Content/Editor/Gizmo/TranslationAxis.flax
- Source/Editor/Gizmo/DirectionGizmo.cs
- Source/Editor/Gizmo/GizmoBase.cs
- Source/Editor/Gizmo/IGizmoOwner.cs
- Source/Editor/Gizmo/TransformGizmo.cs
- Source/Editor/Gizmo/TransformGizmoBase.Draw.cs
- Source/Editor/Gizmo/TransformGizmoBase.Selection.cs
- Source/Editor/Gizmo/TransformGizmoBase.Settings.cs
- Source/Editor/Gizmo/TransformGizmoBase.Types.cs
- Source/Editor/Gizmo/TransformGizmoBase.cs
- Source/Editor/Options/ViewportOptions.cs
- Source/Editor/Options/VisualOptions.cs
- Source/Editor/SceneGraph/Actors/FoliageNode.cs
- Source/Editor/SceneGraph/Actors/StaticModelNode.cs
- Source/Editor/SceneGraph/SceneGraphNode.cs
- Source/Editor/Tools/Foliage/EditFoliageGizmo.cs
- Source/Editor/Viewport/Cameras/FPSCamera.cs
- Source/Editor/Viewport/Cameras/ViewportCamera.cs
- Source/Editor/Viewport/EditorGizmoViewport.cs
- Source/Editor/Viewport/EditorViewport.cs
- Source/Editor/Viewport/MainEditorGizmoViewport.cs
- Source/Editor/Viewport/PrefabWindowViewport.cs
- Source/Engine/Graphics/Enums.h
- Source/ThirdParty/FidelityFX/FidelityFX.Build.cs

</details>



## Purpose and Scope

This document provides a high-level overview of the 3D viewport, gizmos, scene manipulation tools, and debug drawing systems within the Flax Engine editor. The viewport and scene editing framework delivers interactive 3D window environments where developers can navigate scenes, inspect and select actors, transform objects using gizmos, and simulate gameplay in real-time.

As a parent page, this section summarizes the primary subsystem domains and links directly to detailed child pages:
- **Editor Viewport Architecture**: Covers `EditorViewport`, `EditorGizmoViewport`, camera models like `FPSCamera`, scene render tasks, debug drawing, and selection outlines. For details, see [Editor Viewport Architecture](#5.1).
- **Gizmo and Transform System**: Covers transformation gizmos (`TransformGizmo`, `TransformGizmoBase`), vertex snapping, `DirectionGizmo`, `GridGizmo`, and the `IGizmoOwner` contract. For details, see [Gizmo and Transform System](#5.2).
- **Game Window and Play Mode**: Covers the `GameWindow`, `ScaledRenderOutputControl`, play mode simulation lifecycles, and audio management. For details, see [Game Window and Play Mode](#5.3).

---

## Architectural Overview

The viewport system integrates UI control rendering (`RenderOutputControl`), scene render tasks (`SceneRenderTask`), camera controllers (`ViewportCamera`), and interactive tools (`GizmosCollection`) to provide a complete editing experience [Source/Editor/Viewport/EditorViewport.cs:22](), [Source/Editor/Viewport/EditorGizmoViewport.cs:32]().

```mermaid
graph TB
    sub[Natural Language Space: Viewport Subsystems]
    sub1["Viewport Control Foundation"]
    sub2["Gizmo & Transformation Tools"]
    sub3["Play Mode Simulation"]

    sub -.-> code[Code Entity Space: Classes & Interfaces]
    
    sub1 --> ROC["RenderOutputControl<br/>(FlaxEngine.GUI)"]
    ROC --> EV["EditorViewport<br/>Source/Editor/Viewport/EditorViewport.cs"]
    EV --> EGV["EditorGizmoViewport<br/>Source/Editor/Viewport/EditorGizmoViewport.cs"]
    
    sub2 --> IG["IGizmoOwner<br/>Source/Editor/Gizmo/IGizmoOwner.cs"]
    IG --> TGB["TransformGizmoBase<br/>Source/Editor/Gizmo/TransformGizmoBase.cs"]
    TGB --> TG["TransformGizmo<br/>Source/Editor/Gizmo/TransformGizmo.cs"]
    
    sub3 --> GW["GameWindow<br/>Source/Editor/Windows/GameWindow.cs"]
    GW --> SROC["ScaledRenderOutputControl"]
```
**Viewport and Editing Subsystem Architecture**

Sources: [Source/Editor/Viewport/EditorViewport.cs:22](), [Source/Editor/Viewport/EditorGizmoViewport.cs:21-36](), [Source/Editor/Gizmo/IGizmoOwner.cs:13](), [Source/Editor/Gizmo/TransformGizmoBase.cs:23]()

---

## 5.1 Editor Viewport Architecture

The viewport architecture establishes the foundational GUI control for rendering interactive 3D scenes. `EditorViewport` handles input gathering (such as mouse and keyboard states via `EditorViewport.Input`), coordinate projection, and camera management [Source/Editor/Viewport/EditorViewport.cs:22-148](). Derived classes such as `EditorGizmoViewport` add support for gizmo collections, raycasting, and tool interactions [Source/Editor/Viewport/EditorGizmoViewport.cs:21]().

Cameras like `FPSCamera` provide first-person flight and orbiting capabilities (`Alt + LMB`) [Source/Editor/Viewport/Cameras/FPSCamera.cs:15](). Rendering is driven by `SceneRenderTask` integration, supplemented by post-processing effects like `SelectionOutline` and debug drawing facilities (`ViewportDebugDrawData`) [Source/Editor/Viewport/MainEditorGizmoViewport.cs:31-155]().

For deep technical details on viewport inheritance, camera math, render task execution, and selection outlining, see [Editor Viewport Architecture](#5.1).

Sources: [Source/Editor/Viewport/EditorViewport.cs:22-148](), [Source/Editor/Viewport/EditorGizmoViewport.cs:21-36](), [Source/Editor/Viewport/Cameras/FPSCamera.cs:15-35](), [Source/Editor/Viewport/MainEditorGizmoViewport.cs:31-155]()

---

## 5.2 Gizmo and Transform System

Interactive manipulation of actors in the viewport is coordinated through the gizmo framework. The `IGizmoOwner` interface acts as a contract between viewports and gizmo tools, exposing properties for input state, undo buffers (`Undo`), and scene roots [Source/Editor/Gizmo/IGizmoOwner.cs:13-95]().

The base transformation logic resides in `TransformGizmoBase` and `TransformGizmo`, which handle translation, rotation, and scaling across world and local coordinate spaces [Source/Editor/Gizmo/TransformGizmoBase.cs:23](), [Source/Editor/Gizmo/TransformGizmo.cs:21](). Specialized tools include:
- `DirectionGizmo`: An on-screen orientation widget enabling quick axis snapping and camera alignment [Source/Editor/Gizmo/DirectionGizmo.cs:12]().
- `GridGizmo`: Visualizes spatial grid lines for alignment and snapping.
- **Vertex Snapping**: Allows precise alignment using mesh vertex data (e.g., via `StaticModelNode.OnVertexSnap`) [Source/Editor/SceneGraph/Actors/StaticModelNode.cs:72-121]().

For detailed architectures of transformation math, snapping modes, and gizmo collections, see [Gizmo and Transform System](#5.2).

Sources: [Source/Editor/Gizmo/IGizmoOwner.cs:13-95](), [Source/Editor/Gizmo/TransformGizmoBase.cs:23](), [Source/Editor/Gizmo/TransformGizmo.cs:21](), [Source/Editor/Gizmo/DirectionGizmo.cs:12-25](), [Source/Editor/SceneGraph/Actors/StaticModelNode.cs:72-121]()

---

## 5.3 Game Window and Play Mode

The `GameWindow` manages in-editor game simulation and rendering output. It inherits from or utilizes `ScaledRenderOutputControl` to handle resolution scaling and DPI adjustments during play mode [Source/Editor/Windows/GameWindow.cs:19-123]().

The play mode lifecycle is synchronized with the editor's state machine via `SimulationModule`, handling simulation start, pause, and stop transitions. Additionally, the window provides audio management controls (such as volume adjustments and muting) and configurable focus behavior upon entering play mode [Source/Editor/Windows/GameWindow.cs:127-165]().

For comprehensive details on play mode simulation states, audio controls, and window rendering scaling, see [Game Window and Play Mode](#5.3).

Sources: [Source/Editor/Windows/GameWindow.cs:19-165]()

---

# Page: Editor Viewport Architecture

# Editor Viewport Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/Gizmo/RotationAxis.flax
- Content/Editor/Gizmo/ScaleAxis.flax
- Content/Editor/Gizmo/TranslationAxis.flax
- Source/Editor/CustomEditors/Dedicated/NavMeshBoundsVolumeEditor.cs
- Source/Editor/CustomEditors/Dedicated/TerrainEditor.cs
- Source/Editor/Gizmo/DirectionGizmo.cs
- Source/Editor/Gizmo/GizmoBase.cs
- Source/Editor/Gizmo/IGizmoOwner.cs
- Source/Editor/Gizmo/TransformGizmo.cs
- Source/Editor/Gizmo/TransformGizmoBase.Draw.cs
- Source/Editor/Gizmo/TransformGizmoBase.Selection.cs
- Source/Editor/Gizmo/TransformGizmoBase.Settings.cs
- Source/Editor/Gizmo/TransformGizmoBase.Types.cs
- Source/Editor/Gizmo/TransformGizmoBase.cs
- Source/Editor/Options/ViewportOptions.cs
- Source/Editor/Options/VisualOptions.cs
- Source/Editor/SceneGraph/Actors/DirectionalLightNode.cs
- Source/Editor/SceneGraph/Actors/FoliageNode.cs
- Source/Editor/SceneGraph/Actors/SpotLightNode.cs
- Source/Editor/SceneGraph/Actors/StaticModelNode.cs
- Source/Editor/SceneGraph/SceneGraphNode.cs
- Source/Editor/Tools/Foliage/EditFoliageGizmo.cs
- Source/Editor/Viewport/Cameras/FPSCamera.cs
- Source/Editor/Viewport/Cameras/ViewportCamera.cs
- Source/Editor/Viewport/EditorGizmoViewport.cs
- Source/Editor/Viewport/EditorViewport.cs
- Source/Editor/Viewport/MainEditorGizmoViewport.cs
- Source/Editor/Viewport/PrefabWindowViewport.cs
- Source/Engine/Debug/DebugDraw.cpp
- Source/Engine/Debug/DebugDraw.cs
- Source/Engine/Debug/DebugDraw.h
- Source/Engine/Graphics/DynamicBuffer.cpp
- Source/Engine/Graphics/DynamicBuffer.h
- Source/Engine/Graphics/Enums.h
- Source/Engine/Level/DirectionalLight.cs
- Source/Engine/Renderer/Editor/LightmapUVsDensity.cpp
- Source/Engine/Renderer/Editor/VertexColors.cpp
- Source/Engine/ShadowsOfMordor/Builder.Jobs.cpp
- Source/Engine/Terrain/Terrain.cpp
- Source/Engine/Terrain/Terrain.h
- Source/Engine/Terrain/TerrainChunk.h
- Source/Engine/Terrain/TerrainPatch.cpp
- Source/Engine/Terrain/TerrainPatch.h
- Source/Engine/Tests/TestDebugCommands.cpp
- Source/ThirdParty/FidelityFX/FidelityFX.Build.cs

</details>



The Editor Viewport Architecture provides the foundation for 3D scene visualization and manipulation in the Flax Engine editor. This page documents the `EditorViewport` and `EditorGizmoViewport` class hierarchy, the rendering pipeline integration, debug drawing, and the selection outline system.

## Overview

The viewport architecture is built around `EditorViewport` (a `RenderOutputControl`) and its derivative `EditorGizmoViewport`, which adds gizmo support via the `IGizmoOwner` interface. The main implementations are `MainEditorGizmoViewport` (used in the scene editor window) and `PrefabWindowViewport` (used in the prefab editor).

**Editor Viewport Class Hierarchy**

```mermaid
graph TD
    RenderOutputControl["RenderOutputControl<br/>(FlaxEngine.GUI)"]
    EditorViewport["EditorViewport<br/>Camera: ViewportCamera<br/>Input: Input Struct"]
    EditorGizmoViewport["EditorGizmoViewport<br/>Gizmos: GizmosCollection<br/>Undo: Undo<br/>SceneGraphRoot: RootNode<br/>IGizmoOwner interface"]
    MainEditorGizmoViewport["MainEditorGizmoViewport<br/>TransformGizmo<br/>SelectionOutline<br/>EditorPrimitives<br/>EditorSpritesRenderer"]
    PrefabWindowViewport["PrefabWindowViewport<br/>PrefabPreview<br/>UIEditorRoot<br/>ShowUI mode"]
    
    RenderOutputControl --> EditorViewport
    EditorViewport --> EditorGizmoViewport
    EditorGizmoViewport --> MainEditorGizmoViewport
    EditorGizmoViewport --> PrefabWindowViewport
```

Sources:
- [Source/Editor/Viewport/EditorViewport.cs:22-23]()
- [Source/Editor/Viewport/EditorGizmoViewport.cs:21-21]()
- [Source/Editor/Viewport/MainEditorGizmoViewport.cs:24-24]()
- [Source/Editor/Viewport/PrefabWindowViewport.cs:27-27]()

## Core Viewport Components

### EditorViewport
`EditorViewport` manages the basic rendering task and camera state. It contains an `Input` struct that gathers mouse and keyboard states from the window [Source/Editor/Viewport/EditorViewport.cs:27-148](). It supports different camera modes through the `ViewportCamera` property [Source/Editor/Viewport/EditorViewport.cs:338-342](). It also handles mouse sensitivity and movement speed parameters retrieved from `ViewportOptions` [Source/Editor/Viewport/EditorViewport.cs:172-175]().

### EditorGizmoViewport
This class implements `IGizmoOwner`, providing the necessary context for gizmos to interact with the viewport [Source/Editor/Viewport/EditorGizmoViewport.cs:21-21](). It manages a `GizmosCollection` and triggers updates for all registered gizmos during the viewport update cycle [Source/Editor/Viewport/EditorGizmoViewport.cs:41-47](). It handles specialized input like the `V` key for vertex snapping [Source/Editor/Viewport/EditorGizmoViewport.cs:77-77]().

### FPSCamera
The `FPSCamera` is the default camera implementation for editor viewports [Source/Editor/Viewport/Cameras/FPSCamera.cs:19-20](). It handles:
- **Movement**: WASD-style flight with speed easing based on `ViewportOptions` [Source/Editor/Viewport/Cameras/FPSCamera.cs:182-200]().
- **Orbiting**: Alt + LMB orbiting around a `TargetPoint` [Source/Editor/Viewport/Cameras/FPSCamera.cs:34-34]().
- **Focusing**: Smoothly animating the camera to frame a `BoundingSphere` [Source/Editor/Viewport/Cameras/FPSCamera.cs:97-114]().

Sources:
- [Source/Editor/Viewport/EditorViewport.cs:338-342]()
- [Source/Editor/Viewport/EditorGizmoViewport.cs:53-53]()
- [Source/Editor/Viewport/Cameras/FPSCamera.cs:128-161]()
- [Source/Editor/Options/ViewportOptions.cs:12-111]()

## Rendering Pipeline Integration

The editor viewport integrates with the Flax rendering pipeline by attaching to a `SceneRenderTask`. It uses post-processing effects and specific callbacks to draw editor-only elements.

**Viewport Rendering Data Flow**

```mermaid
sequenceDiagram
    participant Task as "SceneRenderTask"
    participant Viewport as "MainEditorGizmoViewport"
    participant Coll as "OnCollectDrawCalls"
    participant PostFx as "PostProcessEffect Stack"
    participant Post as "OnPostRender"

    Task->>Viewport: "OnBegin(Task, Context)"
    Note over Viewport: "Clear DebugDrawData<br/>Set Global DebugDraw View"
    
    Task->>Coll: "OnCollectDrawCalls(RenderContext)"
    Note over Coll: "Collect Drag/Drop Previews<br/>Collect DebugDrawData Shapes"
    
    Task->>PostFx: "Render Effects"
    Note over PostFx: "1. SelectionOutline<br/>2. EditorPrimitives<br/>3. EditorSpritesRenderer"
    
    Task->>Post: "OnPostRender(Context, RenderContext)"
    Note over Post: "Draw Editor UI Primitives<br/>if in Debug ViewModes"
```

### Callback Implementation

| Function | File Reference | Purpose |
| :--- | :--- | :--- |
| `OnBegin` | [Source/Editor/Viewport/MainEditorGizmoViewport.cs:339-339]() | Synchronizes `DebugDraw` with the current viewport camera and clears frame-specific debug data. |
| `OnCollectDrawCalls` | [Source/Editor/Viewport/MainEditorGizmoViewport.cs:362-362]() | Submits `ViewportDebugDrawData` to the render context and handles drag-and-drop visual previews. |
| `OnPostRender` | [Source/Editor/Viewport/MainEditorGizmoViewport.cs:389-389]() | Manually triggers editor primitive rendering when the engine is in specialized view modes (e.g., Wireframe, Light Buffer). |

Sources:
- [Source/Editor/Viewport/MainEditorGizmoViewport.cs:339-431]()
- [Source/Editor/Viewport/PrefabWindowViewport.cs:326-389]()

## Debug Drawing and Editor Primitives

The editor uses a two-tier system for debug visualization: global engine `DebugDraw` (native C++) and viewport-specific `ViewportDebugDrawData` (managed C#).

### DebugDraw (Native)
The `DebugDraw` service provides static methods to draw lines, spheres, and text [Source/Engine/Debug/DebugDraw.h:29-30](). It supports context allocation to redirect shapes to specific containers [Source/Engine/Debug/DebugDraw.h:48-54](). The internal `DebugDrawData` struct stores geometry buffers and vertex arrays for rendering [Source/Engine/Debug/DebugDraw.cpp:247-270]().

### ViewportDebugDrawData
This class acts as a container for shapes that should only be visible in a specific editor viewport [Source/Editor/Viewport/MainEditorGizmoViewport.cs:110-110]().
- **Actor Debugging**: It triggers `OnDebugDraw` on selected actors to collect their bounds, wireframes, or custom editor shapes [Source/Editor/Viewport/MainEditorGizmoViewport.cs:352-358]().
- **Submission**: Shapes are submitted to the renderer during the `CollectDrawCalls` phase [Source/Editor/Viewport/MainEditorGizmoViewport.cs:368-368]().

### EditorPrimitives Post-Effect
The `EditorPrimitives` class is a `PostProcessEffect` that handles the actual drawing of gizmos and debug shapes into the viewport's output texture [Source/Editor/Viewport/MainEditorGizmoViewport.cs:145-145](). It calls `DrawEditorPrimitives` which iterates through the `GizmosCollection` [Source/Editor/Viewport/MainEditorGizmoViewport.cs:373-387]().

Sources:
- [Source/Engine/Debug/DebugDraw.h:29-102]()
- [Source/Engine/Debug/DebugDraw.cpp:247-270]()
- [Source/Editor/Viewport/MainEditorGizmoViewport.cs:373-387]()
- [Source/Editor/Viewport/PrefabWindowViewport.cs:67-71]()

## Selection Outline and Sprites

### Selection Outline
The `SelectionOutline` effect highlights selected objects [Source/Editor/Viewport/MainEditorGizmoViewport.cs:140-140](). It uses a `SelectionGetter` delegate to retrieve the current selection from the `TransformGizmo` [Source/Editor/Viewport/MainEditorGizmoViewport.cs:201-203](). It can be overridden for specific tools like terrain editing [Source/Editor/Viewport/MainEditorGizmoViewport.cs:299-314]().

### Editor Sprites
`EditorSpritesRenderer` is a specialized post-effect that renders 2D icons for actors (like Lights or AudioSources) in the 3D scene [Source/Editor/Viewport/MainEditorGizmoViewport.cs:38-39]().
- **Execution**: It binds the depth buffer and performs a forward pass to draw sprites using `ViewportIconsRenderer.DrawIcons` [Source/Editor/Viewport/MainEditorGizmoViewport.cs:59-93]().
- **Culling**: It only renders if the `ViewFlags.EditorSprites` flag is set in the task's view [Source/Editor/Viewport/MainEditorGizmoViewport.cs:55-55]().

Sources:
- [Source/Editor/Viewport/MainEditorGizmoViewport.cs:38-106]()
- [Source/Editor/Viewport/MainEditorGizmoViewport.cs:201-203]()

## Direction Gizmo

The `DirectionGizmo` (or "Coordinate Axis Widget") provides a 3D orientation reference in the corner of the viewport [Source/Editor/Gizmo/DirectionGizmo.cs:12-12]().
- **Projection**: It uses a `ViewportProjection` helper to project 3D axis points into 2D viewport space using the viewport's frustum and view-projection matrix [Source/Editor/Gizmo/DirectionGizmo.cs:49-71]().
- **Interaction**: It detects hovering and clicks on specific axes to snap the viewport camera to preset orientations (e.g., Top, Front, Left) [Source/Editor/Gizmo/DirectionGizmo.cs:143-176]().

Sources:
- [Source/Editor/Gizmo/DirectionGizmo.cs:49-120]()
- [Source/Editor/Gizmo/DirectionGizmo.cs:143-220]()

## Vertex Snapping

Viewports support vertex snapping when holding the `V` key [Source/Editor/Viewport/EditorGizmoViewport.cs:77-77]().

**Vertex Snapping Logic**

```mermaid
graph LR
    Input["'V' Key Down"] --> Gizmo["TransformGizmoBase"]
    Gizmo --> Raycast["Raycast SceneGraph"]
    Raycast --> Node["StaticModelNode::OnVertexSnap"]
    Node --> Mesh["MeshAccessor::LoadMesh"]
    Mesh --> Closest["Find Closest Vertex Position"]
    Closest --> Result["Snap Gizmo Position"]
```

- **Detection**: The `TransformGizmo` performs a raycast to find the closest vertex on the mesh under the mouse [Source/Editor/Gizmo/TransformGizmoBase.cs:59-60]().
- **Implementation**: `StaticModelNode` implements `OnVertexSnap`, which uses a `MeshAccessor` to retrieve vertex positions from the underlying model asset and find the closest point [Source/Editor/SceneGraph/Actors/StaticModelNode.cs:72-121]().

Sources:
- [Source/Editor/Gizmo/TransformGizmoBase.cs:59-60]()
- [Source/Editor/SceneGraph/Actors/StaticModelNode.cs:72-121]()
- [Source/Editor/Viewport/EditorGizmoViewport.cs:77-77]()

---

# Page: Gizmo and Transform System

# Gizmo and Transform System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/Gizmo/RotationAxis.flax
- Content/Editor/Gizmo/ScaleAxis.flax
- Content/Editor/Gizmo/TranslationAxis.flax
- Content/Shaders/Editor/Grid.flax
- Content/Shaders/Editor/LightmapUVsDensity.flax
- Content/Shaders/GUI.flax
- Content/Shaders/Quad.flax
- Source/Editor/Gizmo/DirectionGizmo.cs
- Source/Editor/Gizmo/GizmoBase.cs
- Source/Editor/Gizmo/GridGizmo.cs
- Source/Editor/Gizmo/IGizmoOwner.cs
- Source/Editor/Gizmo/TransformGizmo.cs
- Source/Editor/Gizmo/TransformGizmoBase.Draw.cs
- Source/Editor/Gizmo/TransformGizmoBase.Selection.cs
- Source/Editor/Gizmo/TransformGizmoBase.Settings.cs
- Source/Editor/Gizmo/TransformGizmoBase.Types.cs
- Source/Editor/Gizmo/TransformGizmoBase.cs
- Source/Editor/Options/ViewportOptions.cs
- Source/Editor/Options/VisualOptions.cs
- Source/Editor/SceneGraph/Actors/FoliageNode.cs
- Source/Editor/SceneGraph/Actors/StaticModelNode.cs
- Source/Editor/SceneGraph/SceneGraphNode.cs
- Source/Editor/Tools/Foliage/EditFoliageGizmo.cs
- Source/Editor/Viewport/Cameras/FPSCamera.cs
- Source/Editor/Viewport/Cameras/ViewportCamera.cs
- Source/Editor/Viewport/EditorGizmoViewport.cs
- Source/Editor/Viewport/EditorViewport.cs
- Source/Editor/Viewport/MainEditorGizmoViewport.cs
- Source/Editor/Viewport/PrefabWindowViewport.cs
- Source/Engine/Core/Encoding.h
- Source/Engine/Graphics/Enums.h
- Source/Engine/Graphics/RenderContext.h
- Source/Engine/Platform/Base/FileBase.cpp
- Source/Engine/Render2D/RotatedRectangle.h
- Source/Engine/Renderer/Reflections/ReflectionsPass.cpp
- Source/Shaders/Editor/Grid.shader
- Source/Shaders/GUI.shader
- Source/Shaders/GUICommon.hlsl
- Source/Shaders/Quad.shader
- Source/ThirdParty/FidelityFX/FidelityFX.Build.cs

</details>



The Gizmo and Transform System provides the interactive manipulation tools in the Flax Editor, enabling visual transformation of scene objects, camera orientation visualization, and precise spatial snapping. This document details the core classes (`GizmosCollection`, `TransformGizmoBase`, `TransformGizmo`), the transformation application pipeline, vertex snapping via `StaticModelNode`, and auxiliary gizmo components like `DirectionGizmo` and `GridGizmo`.

For information on general viewport architecture, see [Editor Viewport Architecture]().

## Core Architecture

The Gizmo System uses an object-oriented, polymorphic architecture where `GizmoBase` serves as the abstract foundation, `TransformGizmoBase` implements spatial transformations, and `TransformGizmo` binds to scene graph selection sets. The `GizmosCollection` manages active gizmos per viewport context.

### Gizmo Class Hierarchy and Code Entities

```mermaid
classDiagram
    class IGizmoOwner {
        <<interface>>
        +Viewport: EditorViewport
        +Gizmos: GizmosCollection
        +RenderTask: SceneRenderTask
        +MouseRay: Ray
        +ViewPosition: Vector3
        +ViewDirection: Float3
        +Select(List~SceneGraphNode~ nodes)
        +Spawn(Actor actor)
        +OpenContextMenu()
    }
    
    class GizmoBase {
        <<abstract>>
        +Owner: IGizmoOwner
        +IsActive: bool
        +IsControllingMouse: bool
        +FocusBounds: BoundingSphere
        +Update(float deltaTime)
        +Draw(RenderContext renderContext)
        +Pick()
    }
    
    class TransformGizmoBase {
        <<abstract>>
        +Position: Vector3
        +LastDelta: Transform
        +StartTransforming()
        +EndTransforming()
        +ModeChanged: Action
    }
    
    class TransformGizmo {
        +Selection: List~SceneGraphNode~
        +SelectedParents: List~SceneGraphNode~
        +ApplyTransformation: ApplyTransformationDelegate
        +Duplicate: Action
        +SnapToGround()
        +Pick()
    }
    
    class GizmosCollection {
        +Active: GizmoBase
        +Add(GizmoBase gizmo)
        +Remove(GizmoBase gizmo)
        +Get~T~()
    }
    
    IGizmoOwner --> GizmosCollection : "owns"
    GizmosCollection --> GizmoBase : "contains"
    GizmoBase <|-- TransformGizmoBase
    TransformGizmoBase <|-- TransformGizmo
```

**Sources:**
* [Source/Editor/Gizmo/GizmoBase.cs:1-120]()
* [Source/Editor/Gizmo/TransformGizmoBase.cs:22-91]()
* [Source/Editor/Gizmo/TransformGizmo.cs:14-62]()
* [Source/Editor/Gizmo/IGizmoOwner.cs:14-125]()

### Key Components

1. **`IGizmoOwner`**: Interface implemented by viewports (e.g., `MainEditorGizmoViewport`, `PrefabWindowViewport`) supplying essential viewport state, camera parameters, and scene management hooks `[Source/Editor/Gizmo/IGizmoOwner.cs:14-125]()`.
2. **`GizmoBase`**: Abstract base class defining common lifecycle methods such as `Update`, `Draw`, and `Pick` `[Source/Editor/Gizmo/GizmoBase.cs:12-120]`.
3. **`TransformGizmoBase`**: Abstract intermediary managing transformation states, axis selection, snapping values, and caching initial transforms `[Source/Editor/Gizmo/TransformGizmoBase.cs:22-91]()`.
4. **`TransformGizmo`**: Concrete implementation responsible for manipulating scene graph nodes (`SceneGraphNode`), managing selection sets, and applying transform deltas `[Source/Editor/Gizmo/TransformGizmo.cs:14-164]()`.
5. **`GizmosCollection`**: Container managing active gizmo instances and routing input/update calls `[Source/Editor/Viewport/EditorGizmoViewport.cs:36-47]()`.

## Gizmo Integration with Viewports

Viewports host gizmo collections and provide specialized rendering pipelines and interactive controls.

### Viewport and Gizmo Ownership Mapping

```mermaid
classDiagram
    class EditorViewport {
        +Task: SceneRenderTask
        +ViewPosition: Vector3
        +ViewDirection: Vector3
    }
    
    class EditorGizmoViewport {
        +Gizmos: GizmosCollection
        +SceneGraphRoot: RootNode
        +RenderTask: SceneRenderTask
        +Undo: Undo
    }
    
    class MainEditorGizmoViewport {
        +TransformGizmo: TransformGizmo
        +Grid: GridGizmo
        +SelectionOutline: SelectionOutline
    }
    
    class PrefabWindowViewport {
        +TransformGizmo: TransformGizmo
        +ShowUI: bool
    }
    
    EditorViewport <|-- EditorGizmoViewport
    EditorGizmoViewport <|-- MainEditorGizmoViewport
    EditorGizmoViewport <|-- PrefabWindowViewport
    EditorGizmoViewport ..|> IGizmoOwner
```

**Sources:**
* [Source/Editor/Viewport/EditorViewport.cs:22-23]()
* [Source/Editor/Viewport/EditorGizmoViewport.cs:21-97]()
* [Source/Editor/Viewport/MainEditorGizmoViewport.cs:24-145]()
* [Source/Editor/Viewport/PrefabWindowViewport.cs:27-164]()

The primary editor viewport (`MainEditorGizmoViewport`) initializes a `TransformGizmo`, `GridGizmo`, and post-processing features like `SelectionOutline` `[Source/Editor/Viewport/MainEditorGizmoViewport.cs:128-145]()`. `PrefabWindowViewport` adapts these mechanisms for prefab editing, supporting toggles between 3D scene editing and UI canvas inspection `[Source/Editor/Viewport/PrefabWindowViewport.cs:98-148]()`.

### Direction Gizmo

The `DirectionGizmo` renders a 3D axis orientation widget in the viewport corner `[Source/Editor/Gizmo/DirectionGizmo.cs:12-12]()`. It projects 3D directions onto 2D screen coordinates using an optimized `ViewportProjection` struct and handles mouse clicks to reorient the viewport camera via `ViewportCamera.SetArcBallView` `[Source/Editor/Gizmo/DirectionGizmo.cs:49-160]()`.

**Sources:**
* [Source/Editor/Gizmo/DirectionGizmo.cs:12-160]()

## Transform Gizmo System

The transform gizmo handles translation, rotation, and scaling across local and world coordinate spaces.

### Transformation Application Pipeline

```mermaid
flowchart TD
    Start["StartTransforming()"] --> CheckCanTransform{"CanTransform && Selection > 0"}
    CheckCanTransform -->|Yes| CheckDuplicate{"Owner.UseDuplicate"}
    CheckDuplicate -->|Yes| Duplicate["OnDuplicate()"]
    CheckDuplicate -->|No| CacheState["Cache _startTransforms & _startBounds"]
    CacheState --> SetActive["_isTransforming = true"]
    SetActive --> UpdatePos["UpdateGizmoPosition()"]
    UpdatePos --> UpdateMat["UpdateMatrices() & Draw()"]
    UpdateMat --> End["EndTransforming()"]
    End --> ClearCache["Clear _startTransforms & Finalize Undo"]
```

**Sources:**
* [Source/Editor/Gizmo/TransformGizmoBase.cs:96-140]()
* [Source/Editor/Gizmo/TransformGizmoBase.cs:142-198]()

1. **`StartTransforming()`**: Validates selection count and permissions. If the Shift key (`Owner.UseDuplicate`) is held, it invokes `OnDuplicate()`; otherwise, it caches initial transforms into `_startTransforms` and calculates the bounding box `_startBounds` `[Source/Editor/Gizmo/TransformGizmoBase.cs:96-124]()`.
2. **`UpdateGizmoPosition()`**: Determines the gizmo pivot point based on `PivotType` (`ObjectCenter` or `SelectionCenter`), applies vertex snapping offsets if active, and factors in translation deltas `[Source/Editor/Gizmo/TransformGizmoBase.cs:142-169]()`.
3. **`UpdateMatrices()`**: Computes screen-space scaling so the gizmo maintains a consistent physical size on screen regardless of distance from the camera `[Source/Editor/Gizmo/TransformGizmoBase.cs:171-198]()`.
4. **`EndTransforming()`**: Restets transformation states, clears temporary cache lists, and registers the change with the `Undo` system `[Source/Editor/Gizmo/TransformGizmoBase.cs:129-140]()`.

## Snapping System

The transform gizmo supports grid snapping and vertex snapping to assist with precise object placement.

### Vertex Snapping Implementation

When holding the vertex snap key, the editor identifies vertex positions from target scene graph nodes:

1. **Raycasting & Detection**: `EditorGizmoViewport` exposes `SnapToVertex`, tracking input states `[Source/Editor/Viewport/EditorGizmoViewport.cs:77-77]()`.
2. **Mesh Vertex Query**: For static models, `StaticModelNode.OnVertexSnap` iterates through Level of Detail (LOD) meshes to find the closest vertex to the ray hit point `[Source/Editor/SceneGraph/Actors/StaticModelNode.cs:72-121]()`.
3. **Buffer Caching**: `StaticModelNode` caches extracted vertex positions using a local dictionary keyed by unmanaged mesh pointers retrieved via `FlaxEngine.Object.GetUnmanagedPtr(mesh)` `[Source/Editor/SceneGraph/Actors/StaticModelNode.cs:80-101]()`.

**Sources:**
* [Source/Editor/Viewport/EditorGizmoViewport.cs:77-77]()
* [Source/Editor/SceneGraph/Actors/StaticModelNode.cs:72-121]()

## GizmosCollection and IGizmoOwner

The `GizmosCollection` class coordinates gizmo execution within an owner viewport:

- **Active Control**: Only one gizmo can be active at a time (`Gizmos.Active`), governing input capture and mouse cursor suppression `[Source/Editor/Viewport/EditorGizmoViewport.cs:109-109]()`.
- **Viewport Tick Loop**: `EditorGizmoViewport` registers its update callback to iterate over all registered gizmos in `Gizmos` on every frame `[Source/Editor/Viewport/EditorGizmoViewport.cs:41-47]()`.
- **Project Cache Integration**: Viewport widget initializers load and persist absolute snapping states, snap increments, and transform spaces from the editor project cache `[Source/Editor/Viewport/EditorGizmoViewport.cs:138-162]()`.

**Sources:**
* [Source/Editor/Viewport/EditorGizmoViewport.cs:41-47]()
* [Source/Editor/Viewport/EditorGizmoViewport.cs:109-162]()

---

# Page: Game Window and Play Mode

# Game Window and Play Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditorWindow.cs
- Source/Editor/GUI/Docking/DockPanelProxy.cs
- Source/Editor/GUI/Docking/DockWindow.cs
- Source/Editor/GUI/Docking/FloatWindowDockPanel.cs
- Source/Editor/GUI/Docking/MasterDockPanel.cs
- Source/Editor/GUI/Docking/WindowDragHelper.cs
- Source/Editor/Modules/SimulationModule.cs
- Source/Editor/Modules/WindowsModule.cs
- Source/Editor/Options/InterfaceOptions.cs
- Source/Editor/Windows/Assets/JsonAssetWindow.cs
- Source/Editor/Windows/Assets/ModelBaseWindow.cs
- Source/Editor/Windows/GameWindow.cs
- Source/Engine/Content/JsonAsset.cs
- Source/Engine/Platform/Base/Enums.h
- Source/Engine/Platform/CreateWindowSettings.cs
- Source/Engine/Platform/CreateWindowSettings.h

</details>



This document describes the **Game Window** and **Play Mode** system, which enables in-editor game simulation. The Game Window provides a viewport for playing and testing the game directly within the Flax Editor, while the Simulation Module manages the lifecycle of play mode execution.

## Purpose and Scope

The Game Window and Play Mode system provides:
- A dedicated viewport window for in-editor game testing via `GameWindow` [Source/Editor/Windows/GameWindow.cs:121-122]().
- Play mode state management (start, stop, pause, step frame) through the `SimulationModule` [Source/Editor/Modules/SimulationModule.cs:16-16]().
- Window display mode control (docked, floating, maximized, borderless) via `InterfaceOptions.GameWindowMode` [Source/Editor/Options/InterfaceOptions.cs:119-140]().
- Audio control (mute/volume) during play mode [Source/Editor/Windows/GameWindow.cs:127-129]().
- Viewport rendering with content scaling via `ScaledRenderOutputControl` [Source/Editor/Windows/GameWindow.cs:19-21]().
- Relationship between editor camera states, window docking panels, and game simulation viewport.

---

## System Architecture

The following diagram illustrates the relationship between the managed `SimulationModule`, the `GameWindow`, and the underlying window docking and engine state infrastructure.

### Play Mode Logic Flow
```mermaid
graph TB
    subgraph "Editor Modules"
        SimulationModule["SimulationModule.cs<br/>_isPlayModeRequested"]
        WindowsModule["WindowsModule.cs<br/>GameWin / EditWin"]
    end
    
    subgraph "Game Window (GameWindow.cs)"
        Viewport["ScaledRenderOutputControl<br/>_viewport"]
        GUIRoot["GameRoot<br/>_guiRoot"]
        WindowState["Window Modes<br/>GameWindowMode"]
    end
    
    subgraph "Docking Infrastructure"
        DockWindow["DockWindow.cs"]
        FloatPanel["FloatWindowDockPanel.cs"]
    end
    
    SimulationModule -->|RequestStartPlayScenes| WindowsModule
    WindowsModule -->|Manages| GameWindow
    GameWindow -->|Controls| Viewport
    GameWindow -->|Manages| GUIRoot
    GameWindow -.->|Extends| DockWindow
    FloatPanel -->|Hosts| GameWindow
```
**Sources:** [Source/Editor/Modules/SimulationModule.cs:16-25](), [Source/Editor/Windows/GameWindow.cs:121-136](), [Source/Editor/Modules/WindowsModule.cs:80-86]()

---

## Viewport and Scaling

The Game Window uses a specialized control called `ScaledRenderOutputControl` to handle DPI and custom resolution scaling. This allows the game to render at a different resolution than the editor UI while maintaining correct input mapping.

### ScaledRenderOutputControl
This class extends `RenderOutputControl` to provide content scaling support. It overrides coordinate transformation methods to ensure UI and mouse inputs map correctly to the scaled content [Source/Editor/Windows/GameWindow.cs:20-21]().

| Method | Description |
| :--- | :--- |
| `Draw()` | Pushes a scaling transform to `Render2D` before drawing children. [Source/Editor/Windows/GameWindow.cs:39-60]() |
| `PointToParent()` | Multiplies coordinates by `ContentScale`. [Source/Editor/Windows/GameWindow.cs:102-107]() |
| `PointFromParent()` | Divides coordinates by `ContentScale`. [Source/Editor/Windows/GameWindow.cs:110-115]() |
| `RayCast()` | Adjusts the ray location by `ContentScale` before checking children. [Source/Editor/Windows/GameWindow.cs:93-99]() |
| `IntersectsChildContent()` | Scales the location before performing intersection tests with child controls. [Source/Editor/Windows/GameWindow.cs:78-82]() |

**Sources:** [Source/Editor/Windows/GameWindow.cs:19-115]()

---

## Play Mode Lifecycle

The lifecycle of play mode is managed by the `SimulationModule`, which interacts with the `EditorStateMachine` to control game execution states [Source/Editor/Modules/SimulationModule.cs:16-17]().

### Play Mode Request and Transition
When a user requests play mode (e.g., via the Toolstrip or play actions), the engine goes through validation and setup steps:

1.  **Request**: `RequestStartPlayScenes()` or `RequestStartPlayGame()` is called, setting up state variables such as `_isPlayModeRequested = true` [Source/Editor/Modules/SimulationModule.cs:98-113]().
2.  **Compilation Check**: If scripts need reloading, the simulation can trigger checks via `ScriptsBuilder` [Source/Editor/Modules/SimulationModule.cs:108-109]().
3.  **Scene Management**: For game mode, scenes defined in `GameSettings` (`FirstScene`) are loaded, and existing edit scenes are cached for restoration upon exiting play mode [Source/Editor/Modules/SimulationModule.cs:132-171]().

### Simulation Control Methods
| Function | File:Line | Description |
| :--- | :--- | :--- |
| `RequestStopPlay()` | [Source/Editor/Modules/SimulationModule.cs:186-197]() | Sets stop request flag and handles breakpoint hangs. |
| `RequestPlayGameOrStopPlay()` | [Source/Editor/Modules/SimulationModule.cs:118-128]() | Toggles play state based on the project's configured first scene. |
| `RequestStartPlayScenes()` | [Source/Editor/Modules/SimulationModule.cs:98-113]() | Starts simulation using scenes currently loaded in the editor. |

**Sources:** [Source/Editor/Modules/SimulationModule.cs:77-197]()

---

## Window Modes and Focus

The `GameWindow` supports various display modes defined in `InterfaceOptions.GameWindowMode` that affect the editor's UI layout and focus [Source/Editor/Options/InterfaceOptions.cs:119-140]().

### Window Mode Options
- **Docked**: Shows the game window docked inside the editor layout [Source/Editor/Options/InterfaceOptions.cs:122-124]().
- **PopupWindow**: Shows the game window as a popup [Source/Editor/Options/InterfaceOptions.cs:127-129]().
- **MaximizedWindow**: Shows the game window maximized (equivalent to pressing F11) [Source/Editor/Options/InterfaceOptions.cs:132-134]().
- **BorderlessWindow**: Shows the game window borderless [Source/Editor/Options/InterfaceOptions.cs:137-139]().

### Focus Management
The `PlayModeFocus` enum defines which window receives input focus upon simulation start [Source/Editor/Options/InterfaceOptions.cs:166-187]():
- `None`: Don't change focus [Source/Editor/Options/InterfaceOptions.cs:169-171]().
- `GameWindow`: Focus the Game Window [Source/Editor/Options/InterfaceOptions.cs:174-176]().
- `GameWindowThenRestore`: Focus the Game Window, restoring focus to the previous window when play mode ends [Source/Editor/Options/InterfaceOptions.cs:179-181]().
- `GameWindowThenRestoreEditor`: Focus the Game Window, restoring focus to the editor window when play mode ends [Source/Editor/Options/InterfaceOptions.cs:184-186]().

**Sources:** [Source/Editor/Options/InterfaceOptions.cs:119-187]()

---

## Audio and State Integration

The `GameWindow` provides controls for the simulation's audio environment, allowing developers to mute or adjust volume levels independently of editor UI audio [Source/Editor/Windows/GameWindow.cs:127-129]().

### Code Entity Mapping
The following diagram maps high-level game window simulation concepts to specific code entities within the Flax codebase.

```mermaid
classDiagram
    class SimulationModule {
        +RequestStartPlayScenes()
        +RequestStopPlay()
        +RequestStartPlayGame()
        -_isPlayModeRequested bool
    }
    class GameWindow {
        +ScaledRenderOutputControl Viewport
        +event Action MuteAudio
        +event Action<float> MasterVolumeChanged
    }
    class ScaledRenderOutputControl {
        +float ContentScale
        +Float2 ContentSize
        +Draw()
        +PointToParent(Float2)
        +PointFromParent(Float2)
    }
    class InterfaceOptions {
        +GameWindowMode WindowMode
        +PlayModeFocus PlayModeFocusOption
    }

    SimulationModule --> GameWindow : controls state
    GameWindow --> ScaledRenderOutputControl : contains
    GameWindow --> InterfaceOptions : configures modes
```
**Sources:** [Source/Editor/Modules/SimulationModule.cs:16-25](), [Source/Editor/Windows/GameWindow.cs:121-190](), [Source/Editor/Options/InterfaceOptions.cs:119-187]()

---

## Breakpoint Handling

Flax Editor supports breakpoint hangs, primarily for Visual Scripting or C# debugging. During a hang, the simulation is suspended while the editor UI remains responsive.

- **`OnBreakpointHangBegin()`**: Sets the breakpoint flag `_breakpointHangFlag`, marks `IsDuringBreakpointHang = true`, and invokes `BreakpointHangBegin` [Source/Editor/Modules/SimulationModule.cs:50-55]().
- **`ContinueBreakpointHang()`**: Evaluates whether execution should remain halted based on the interlocked flag state [Source/Editor/Modules/SimulationModule.cs:62-65]().
- **`StopBreakpointHang()`**: Decrements the hang flag to resume execution [Source/Editor/Modules/SimulationModule.cs:57-60]().

**Sources:** [Source/Editor/Modules/SimulationModule.cs:34-72]()

---

# Page: Visual Node Editor System

# Visual Node Editor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/MaterialTemplates/Decal.shader
- Source/Editor/Surface/Archetypes/Animation.StateMachine.cs
- Source/Editor/Surface/Archetypes/Material.cs
- Source/Editor/Surface/Archetypes/Tools.cs
- Source/Editor/Surface/Constants.cs
- Source/Editor/Surface/Elements/Box.cs
- Source/Editor/Surface/Elements/InputBox.cs
- Source/Editor/Surface/Elements/OutputBox.cs
- Source/Editor/Surface/ResizableSurfaceNode.cs
- Source/Editor/Surface/SurfaceComment.cs
- Source/Editor/Surface/SurfaceNode.cs
- Source/Editor/Surface/SurfaceRootControl.cs
- Source/Editor/Surface/SurfaceStyle.cs
- Source/Editor/Surface/VisjectSurface.CopyPaste.cs
- Source/Editor/Surface/VisjectSurface.Draw.cs
- Source/Editor/Surface/VisjectSurface.Input.cs
- Source/Editor/Surface/VisjectSurface.cs
- Source/Editor/Surface/VisjectSurfaceContext.cs
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp
- Source/Engine/UI/GUI/Special/RadialMenu.cs

</details>



**Purpose**: This document provides a high-level overview of the Visject node-based visual editing system used throughout Flax Engine for visual scripting, animation graphs, material shaders, particle emitters, and behavior trees. Visject provides a unified surface-based editing framework where nodes can be spawned, connected, and evaluated.

This is a parent page. For detailed technical information, refer to the following child pages:
- [Visject Surface Architecture](#6.1) — VisjectSurface control, context system, input handling, serialization, copy/paste, VisjectCM context menu, node/group archetypes, SurfaceStyle.
- [Node System and Archetypes](#6.2) — SurfaceNode base class, Box connections, type inference, node lifecycle, NodeElementArchetype, ResizableSurfaceNode, SurfaceComment, material/texture/tools archetypes.
- [Specialized Graph Editors](#6.3) — AnimGraphSurface, VisualScriptSurface, BehaviorTreeSurface, VisjectGraph/ShaderGraph runtimes, and MaterialGenerator HLSL code generation.

Sources: [Source/Editor/Surface/VisjectSurface.cs:19-26](), [Source/Editor/Surface/SurfaceNode.cs:36-42]()

---

## Architecture Overview

The Visject system is built around a container control (`VisjectSurface`) that hosts a root surface control (`SurfaceRootControl`) containing individual nodes (`SurfaceNode`) and comment boxes (`SurfaceComment`) linked via connection boxes (`Box`).

```mermaid
graph TB
    subgraph "Source/Editor/Surface/VisjectSurface.cs"
        VisjectSurface["VisjectSurface"]
    end
    
    subgraph "Source/Editor/Surface/SurfaceRootControl.cs"
        SurfaceRootControl["SurfaceRootControl"]
    end
    
    subgraph "Source/Editor/Surface/SurfaceNode.cs"
        SurfaceNode["SurfaceNode"]
    end
    
    subgraph "Source/Editor/Surface/Elements/Box.cs"
        Box["Box (InputBox/OutputBox)"]
    end
    
    subgraph "Source/Editor/Surface/ContextMenu/VisjectCM.cs"
        VisjectCM["VisjectCM"]
    end

    VisjectSurface -->|"_rootControl"| SurfaceRootControl
    SurfaceRootControl -->|"Contains Children"| SurfaceNode
    SurfaceNode -->|"Contains Elements"| Box
    VisjectSurface -->|"_cmPrimaryMenu"| VisjectCM
```

Sources: [Source/Editor/Surface/VisjectSurface.cs:25-150](), [Source/Editor/Surface/SurfaceNode.cs:41-114](), [Source/Editor/Surface/Elements/Box.cs:18-64]()

---

## Visject Surface Architecture

The `VisjectSurface` class manages the high-level graph editing workspace, including panning, zooming, selection rectangles, context menus (`VisjectCM`), and undo/redo history tracking. It coordinates input processing through `InputActionsContainer` and delegates rendering of background grids and connections.

For detailed information on the surface control hierarchy, input handling, serialization, and styling, see [Visject Surface Architecture](#6.1).

```mermaid
graph LR
    subgraph "Source/Editor/Surface/VisjectSurface.cs"
        VS["VisjectSurface"]
    end
    subgraph "Source/Editor/Surface/VisjectSurface.Input.cs"
        Input["InputActionsContainer & Mouse Handling"]
    end
    subgraph "Source/Editor/Surface/ContextMenu/VisjectCM.cs"
        CM["VisjectCM Context Menu"]
    end
    
    VS -->|"Processes Input"| Input
    VS -->|"Spawns Nodes via"| CM
```

Sources: [Source/Editor/Surface/VisjectSurface.cs:25-165](), [Source/Editor/Surface/VisjectSurface.Input.cs:17-45](), [Source/Editor/Surface/VisjectSurface.Draw.cs:12-160]()

---

## Node System and Archetypes

Nodes derive from `SurfaceNode` (or specialized subclasses like `ResizableSurfaceNode` and `SurfaceComment`) and are instantiated using metadata defined in `NodeArchetype` and `GroupArchetype`. Connection points are managed via `Box` elements (`InputBox` and `OutputBox`), which perform type validation and maintain connection line geometry using Bezier curves.

For detailed information on node lifecycles, archetypes, and custom node UI elements, see [Node System and Archetypes](#6.2).

Sources: [Source/Editor/Surface/SurfaceNode.cs:41-159](), [Source/Editor/Surface/SurfaceComment.cs:17-70](), [Source/Editor/Surface/Elements/Box.cs:18-64]()

---

## Specialized Graph Editors

Flax embeds the Visject framework into multiple editors across the engine:
- **Materials**: `MaterialGenerator` translates material graphs into HLSL shader code (`MaterialGenerator.Material.cpp`).
- **Visual Scripts**: Provides flow control, variable access, and debugging integration.
- **Animations & Behavior Trees**: `AnimGraphSurface` and `BehaviorTreeSurface` manage state machines (`Animation.StateMachine`) and task trees.

For detailed information on specialized graph implementations and code generators, see [Specialized Graph Editors](#6.3).

Sources: [Source/Editor/Surface/Archetypes/Material.cs:46-75](), [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp:9-20](), [Source/Editor/Surface/Archetypes/Animation.StateMachine.cs:24-80]()

---

## Code Entity Reference

| Concept | Class / Struct Name | File Path |
| :--- | :--- | :--- |
| **Surface Control** | `VisjectSurface` | [Source/Editor/Surface/VisjectSurface.cs]() |
| **Node Base** | `SurfaceNode` | [Source/Editor/Surface/SurfaceNode.cs]() |
| **Connection Box** | `Box`, `InputBox`, `OutputBox` | [Source/Editor/Surface/Elements/Box.cs]() |
| **Comment Box** | `SurfaceComment` | [Source/Editor/Surface/SurfaceComment.cs]() |
| **Context Menu** | `VisjectCM` | [Source/Editor/Surface/ContextMenu/VisjectCM.cs]() |
| **Material Code Gen**| `MaterialGenerator` | [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.h]() |

Sources: [Source/Editor/Surface/VisjectSurface.cs:25-40](), [Source/Editor/Surface/SurfaceNode.cs:36-45](), [Source/Editor/Surface/Elements/Box.cs:14-25]()

---

# Page: Visject Surface Architecture

# Visject Surface Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/MaterialTemplates/Decal.shader
- Content/Editor/MaterialTemplates/Features/DeferredShading.hlsl
- Source/Editor/Surface/AnimGraphSurface.cs
- Source/Editor/Surface/Archetypes/Animation.StateMachine.cs
- Source/Editor/Surface/Archetypes/Function.cs
- Source/Editor/Surface/Archetypes/Layers.cs
- Source/Editor/Surface/Archetypes/Material.cs
- Source/Editor/Surface/Archetypes/Packing.cs
- Source/Editor/Surface/Archetypes/Parameters.cs
- Source/Editor/Surface/Archetypes/Tools.cs
- Source/Editor/Surface/BehaviorTreeSurface.cs
- Source/Editor/Surface/Constants.cs
- Source/Editor/Surface/ContextMenu/VisjectCM.cs
- Source/Editor/Surface/ContextMenu/VisjectCMGroup.cs
- Source/Editor/Surface/ContextMenu/VisjectCMItem.cs
- Source/Editor/Surface/Elements/Box.cs
- Source/Editor/Surface/Elements/InputBox.cs
- Source/Editor/Surface/Elements/OutputBox.cs
- Source/Editor/Surface/IParametersDependantNode.cs
- Source/Editor/Surface/NodeAlignmentType.cs
- Source/Editor/Surface/NodeArchetype.cs
- Source/Editor/Surface/ResizableSurfaceNode.cs
- Source/Editor/Surface/SurfaceComment.cs
- Source/Editor/Surface/SurfaceNode.cs
- Source/Editor/Surface/SurfaceRootControl.cs
- Source/Editor/Surface/SurfaceStyle.cs
- Source/Editor/Surface/SurfaceUtils.cs
- Source/Editor/Surface/VisjectSurface.Connecting.cs
- Source/Editor/Surface/VisjectSurface.ContextMenu.cs
- Source/Editor/Surface/VisjectSurface.CopyPaste.cs
- Source/Editor/Surface/VisjectSurface.Draw.cs
- Source/Editor/Surface/VisjectSurface.Formatting.cs
- Source/Editor/Surface/VisjectSurface.Input.cs
- Source/Editor/Surface/VisjectSurface.Parameters.cs
- Source/Editor/Surface/VisjectSurface.cs
- Source/Editor/Surface/VisjectSurfaceContext.cs
- Source/Editor/Surface/VisjectSurfaceWindow.cs
- Source/Editor/Surface/VisualScriptSurface.cs
- Source/Editor/Windows/Assets/AnimationGraphFunctionWindow.cs
- Source/Editor/Windows/Assets/MaterialFunctionWindow.cs
- Source/Editor/Windows/Assets/ParticleEmitterFunctionWindow.cs
- Source/Editor/Windows/Assets/VisjectFunctionSurfaceWindow.cs
- Source/Editor/Windows/Assets/VisualScriptWindow.cs
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Layer.cpp
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Layers.cpp
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp
- Source/Engine/UI/GUI/Special/RadialMenu.cs

</details>



## Purpose and Scope

This document covers the core architecture of the **Visject Surface** — the foundational visual node editor control used throughout Flax Engine for editing various graph-based assets. The Visject Surface provides the canvas, interaction model, context management, and serialization infrastructure that enables visual scripting, animation graphs, material editors, and other node-based tools.

For information about the node archetype system, box connections, and type inference, see Node System and Archetypes. For specialized surface implementations (AnimGraph, VisualScript, BehaviorTree), see Specialized Graph Editors.

---

## Core Components

The Visject Surface architecture is built around several key classes that work together to provide a complete visual editing experience:

| Component | Type | Purpose |
|-----------|------|---------|
| `VisjectSurface` | Control | Main surface control that orchestrates the entire system [Source/Editor/Surface/VisjectSurface.cs:25]() |
| `SurfaceRootControl` | Control | Pannable/zoomable container for nodes and comments [Source/Editor/Surface/VisjectSurface.cs:32]() |
| `VisjectSurfaceContext` | Data Model | Represents a single graph (nodes, comments, connections) [Source/Editor/Surface/VisjectSurfaceContext.cs:12]() |
| `IVisjectSurfaceOwner` | Interface | Interface for windows/objects that own a surface [Source/Editor/Surface/VisjectSurfaceWindow.cs:28]() |
| `VisjectCM` | Control | Context menu for spawning nodes [Source/Editor/Surface/ContextMenu/VisjectCM.cs:21]() |
| `SurfaceStyle` | Class | Defines the visual look (colors, icons, grid) of the surface [Source/Editor/Surface/VisjectSurface.cs:154]() |

Sources: [Source/Editor/Surface/VisjectSurface.cs:25-154](), [Source/Editor/Surface/VisjectSurfaceContext.cs:12-30](), [Source/Editor/Surface/VisjectSurfaceWindow.cs:28-83]()

---

## Surface Control Hierarchy

The Visject Surface uses a layered control hierarchy to enable panning, zooming, and rendering:

**Diagram: Surface Control Tree**
```mermaid
graph TB
    VisjectSurface["VisjectSurface<br/>(ContainerControl)"]
    SurfaceRoot["SurfaceRootControl<br/>_rootControl<br/>(Pannable/Zoomable)"]
    Nodes["SurfaceNode Controls<br/>(Multiple)"]
    Comments["SurfaceComment Controls<br/>(Multiple)"]
    Elements["Node Elements<br/>(Boxes, ValueEditors)"]
    
    VisjectSurface -->|"Parent"| SurfaceRoot
    SurfaceRoot -->|"Children"| Nodes
    SurfaceRoot -->|"Children"| Comments
    Nodes -->|"Children"| Elements
    
    VisjectSurface -.->|"Manages"| Context["VisjectSurfaceContext<br/>(_context)"]
    Context -.->|"Nodes List"| Nodes
    Context -.->|"Comments List"| Comments
```

The `VisjectSurface` itself is a `ContainerControl` that hosts a `SurfaceRootControl` (`_rootControl`) [Source/Editor/Surface/VisjectSurface.cs:32](). The root control's `Location` and `Scale` properties are modified to implement pan and zoom [Source/Editor/Surface/VisjectSurface.cs:196-214](). All nodes and comments are direct children of `_rootControl`, allowing them to be transformed together [Source/Editor/Surface/VisjectSurface.cs:191]().

Sources: [Source/Editor/Surface/VisjectSurface.cs:32-214]()

---

## Context System

The Visject Surface supports **nested contexts** — the ability to drill down into nodes that contain their own sub-graphs. This is used extensively for state machines in animation graphs and nested functions.

### Context Interface and Implementation

Nodes that want to provide a nested editing experience often rely on `VisjectSurfaceContext` to manage their internal state.

**Diagram: Context Entity Space**
```mermaid
classDiagram
    class IVisjectSurfaceOwner {
        <<interface>>
        +Asset SurfaceAsset
        +string SurfaceName
        +byte[] SurfaceData
        +VisjectSurfaceContext ParentContext
        +OnContextCreated(context)
    }
    
    class VisjectSurfaceContext {
        +IVisjectSurfaceOwner Owner
        +VisjectSurface Surface
        +List~SurfaceNode~ Nodes
        +List~SurfaceComment~ Comments
        +byte[] SurfaceData
        +Save()
        +Load()
    }
    
    class VisjectSurface {
        +VisjectSurfaceContext RootContext
        +VisjectSurfaceContext Context
        +OpenContext(context)
        +CloseContext()
    }
    
    IVisjectSurfaceOwner <|.. VisjectSurfaceWindow : implements
    VisjectSurfaceContext o-- IVisjectSurfaceOwner : Owner
    VisjectSurface o-- VisjectSurfaceContext : Current Context
```

The surface maintains a context stack to enable navigation between nested graphs. When a user opens a nested context, the surface calls `OpenContext(VisjectSurfaceContext)` [Source/Editor/Surface/VisjectSurface.Context.cs:70]().

Sources: [Source/Editor/Surface/VisjectSurfaceContext.cs:12-80](), [Source/Editor/Surface/VisjectSurface.Context.cs:70-130]()

---

## Input Handling

The Visject Surface implements complex input handling for node manipulation and view navigation via `VisjectSurface.Input.cs`.

### Mouse Interaction

| Operation | Implementation |
|-----------|----------------|
| **Pan** | Right-mouse drag or Middle-mouse (если `PanWithMiddleMouse` is true) [Source/Editor/Surface/VisjectSurface.Input.cs:25]() |
| **Zoom** | Mouse wheel changes `ViewScale` [Source/Editor/Surface/VisjectSurface.cs:214]() |
| **Selection** | Left-mouse drag triggers `UpdateSelectionRectangle` [Source/Editor/Surface/VisjectSurface.Input.cs:136]() |
| **Node Move** | Left-mouse drag on node header; calculates `_movingNodesDelta` [Source/Editor/Surface/VisjectSurface.Input.cs:38]() |
| **Grid Snapping** | If `GridSnappingEnabled`, nodes snap to `GridSnappingSize` intervals [Source/Editor/Surface/VisjectSurface.cs:37-50]() |

### Input Actions and Shortcuts
The surface uses `InputActionsContainer` to process keyboard shortcuts [Source/Editor/Surface/VisjectSurface.Input.cs:20](). Common actions include:
- **Ctrl+C / Ctrl+V**: Copy and paste nodes [Source/Editor/Surface/VisjectSurface.Serialization.cs:10]().
- **Ctrl+D**: Duplicate selection [Source/Editor/Surface/VisjectSurface.ContextMenu.cs:193]().
- **Delete**: Remove selected nodes [Source/Editor/Surface/VisjectSurface.Input.cs:411]().
- **F**: Focus on selected nodes via `_focusSelectedNodeBinding` [Source/Editor/Surface/VisjectSurface.Input.cs:46]().

Sources: [Source/Editor/Surface/VisjectSurface.Input.cs:20-462](), [Source/Editor/Surface/VisjectSurface.cs:37-214]()

---

## Context Menu (VisjectCM)

The `VisjectCM` is a specialized context menu for spawning nodes, supporting search and context-sensitive filtering.

**Diagram: Context Menu Search Flow**
```mermaid
graph TD
    User["User Types in _searchBox"] --> Filter["VisjectCM.UpdateFilter(text)"]
    Filter --> GroupCheck["VisjectCMGroup.UpdateFilter"]
    GroupCheck --> ItemCheck["VisjectCMItem.UpdateFilter"]
    ItemCheck --> Score["VisjectCMItem.UpdateScore(selectedBox)"]
    Score --> Sort["Sort Items by SortScore"]
    Sort --> UI["Display Ranked Results"]
```

### Context Sensitivity
When a user drags a connection from a `Box` and opens the menu, `VisjectCM` filters nodes based on type compatibility [Source/Editor/Surface/ContextMenu/VisjectCMItem.cs:103](). It uses `VisjectSurface.FullCastCheck` to determine if a node's inputs/outputs can connect to the active box [Source/Editor/Surface/ContextMenu/VisjectCMItem.cs:159]().

### Item Scoring
The `SortScore` is calculated based on several factors to prioritize relevant nodes:
- Base archetype score (`_archetype.SortScore`) [Source/Editor/Surface/ContextMenu/VisjectCMItem.cs:80]().
- Compatibility with currently selected box (+1) [Source/Editor/Surface/ContextMenu/VisjectCMItem.cs:81]().
- String matching (Starts with: +2, Full match: +5) [Source/Editor/Surface/ContextMenu/VisjectCMItem.cs:87-89]().

Sources: [Source/Editor/Surface/ContextMenu/VisjectCM.cs:21-100](), [Source/Editor/Surface/ContextMenu/VisjectCMItem.cs:73-162](), [Source/Editor/Surface/VisjectSurface.ContextMenu.cs:24-150]()

---

## Serialization and Copy/Paste

### Binary Serialization
The surface is serialized into a binary format stored in `VisjectSurfaceContext.SurfaceData` [Source/Editor/Surface/VisjectSurfaceContext.cs:47](). 
- **Nodes**: Saved with their `ID`, `TypeID`, `GroupID`, position, and internal `Values` array [Source/Editor/Surface/SurfaceNode.cs:98-108]().
- **Parameters**: Surface-wide parameters are managed via `SurfaceParameter` and serialized with metadata [Source/Editor/Surface/SurfaceParameter.cs:12]().

### Copy/Paste Mechanism
The surface uses an XML-based intermediate format for the clipboard to allow cross-surface pasting.
1. **Copy**: Selected nodes and their connections are serialized to XML [Source/Editor/Surface/VisjectSurface.Serialization.cs:10]().
2. **Paste**: The surface parses the XML, remaps node IDs to prevent collisions in the current context, and recreates the nodes and connections [Source/Editor/Surface/VisjectSurface.Serialization.cs:10]().

Sources: [Source/Editor/Surface/VisjectSurfaceContext.cs:47](), [Source/Editor/Surface/SurfaceNode.cs:98-108](), [Source/Editor/Surface/VisjectSurface.Serialization.cs:10]()

---

## Archetypes and Style

### Node Archetypes
Nodes are defined by `NodeArchetype` and organized into `GroupArchetype` [Source/Editor/Surface/SurfaceNode.cs:83-88](). 
- **Specialized Nodes**: Classes like `SurfaceNodeMaterial` extend the base `SurfaceNode` to provide custom logic (e.g., hiding/showing boxes based on material domain) [Source/Editor/Surface/Archetypes/Material.cs:46-120]().
- **Tools**: The Tools group includes complex UI nodes like the `ColorGradientNode` which contains sub-controls for gradient editing [Source/Editor/Surface/Archetypes/Tools.cs:23-100]().

### Surface Style
The `SurfaceStyle` class controls the visual aesthetics [Source/Editor/Surface/VisjectSurface.cs:154](). It defines:
- Background colors for the surface and nodes (e.g., `Style.Current.Background`) [Source/Editor/Surface/SurfaceNode.cs:147]().
- Header colors derived from `GroupArchetype.Color` [Source/Editor/Surface/SurfaceNode.cs:164]().
- Connection line rendering and icon styles (e.g., `VisjectArrowClosed32`) [Source/Editor/Surface/Archetypes/Tools.cs:114]().

Sources: [Source/Editor/Surface/SurfaceNode.cs:83-164](), [Source/Editor/Surface/Archetypes/Material.cs:46-120](), [Source/Editor/Surface/Archetypes/Tools.cs:23-114](), [Source/Editor/Surface/VisjectSurface.cs:154]()

---

# Page: Node System and Archetypes

# Node System and Archetypes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/MaterialTemplates/Decal.shader
- Source/Editor/Surface/Archetypes/Animation.StateMachine.cs
- Source/Editor/Surface/Archetypes/Constants.cs
- Source/Editor/Surface/Archetypes/Material.cs
- Source/Editor/Surface/Archetypes/Textures.cs
- Source/Editor/Surface/Archetypes/Tools.cs
- Source/Editor/Surface/Constants.cs
- Source/Editor/Surface/Elements/Box.cs
- Source/Editor/Surface/Elements/InputBox.cs
- Source/Editor/Surface/Elements/OutputBox.cs
- Source/Editor/Surface/NodeElementArchetype.cs
- Source/Editor/Surface/ResizableSurfaceNode.cs
- Source/Editor/Surface/SurfaceComment.cs
- Source/Editor/Surface/SurfaceNode.cs
- Source/Editor/Surface/SurfaceRootControl.cs
- Source/Editor/Surface/SurfaceStyle.cs
- Source/Editor/Surface/VisjectSurface.CopyPaste.cs
- Source/Editor/Surface/VisjectSurface.Draw.cs
- Source/Editor/Surface/VisjectSurface.Input.cs
- Source/Editor/Surface/VisjectSurface.cs
- Source/Editor/Surface/VisjectSurfaceContext.cs
- Source/Engine/Graphics/Materials/MaterialParams.cpp
- Source/Engine/Graphics/Materials/MaterialParams.h
- Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.Particles.cpp
- Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.Textures.cpp
- Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.cpp
- Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.h
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Parameters.cpp
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Textures.cpp
- Source/Engine/UI/GUI/Special/RadialMenu.cs
- Source/Engine/Visject/ShaderGraphUtilities.cpp

</details>



This document describes the node archetype system used by Visject Surface editors in Flax Engine. The archetype system provides a template-based approach for defining node types, their inputs/outputs, and behavior. This system is used across multiple graph editors including Visual Script, Material, Animation Graph, Particle Emitter, and Behavior Tree editors.

For information about the Visject Surface architecture itself, see page [6.1]().

---

## Purpose and Scope

The node archetype system serves as a declarative framework for:
- Defining reusable node type templates via `NodeArchetype` [Source/Editor/Surface/SurfaceNode.cs:88]().
- Organizing nodes into logical groups via `GroupArchetype` [Source/Editor/Surface/SurfaceNode.cs:93]().
- Managing node lifecycle and UI elements through the `SurfaceNode` base class [Source/Editor/Surface/SurfaceNode.cs:41]().
- Implementing connection logic and type inference via `Box` (Input/Output) [Source/Editor/Surface/Elements/Box.cs:19]().
- Supporting specialized node behaviors like `ResizableSurfaceNode` and `SurfaceComment` [Source/Editor/Surface/SurfaceComment.cs:17]().

Sources: [Source/Editor/Surface/SurfaceNode.cs:41-93](), [Source/Editor/Surface/Elements/Box.cs:19-28](), [Source/Editor/Surface/SurfaceComment.cs:17-18]()

---

## Core Archetype Classes

### NodeArchetype Structure

The `NodeArchetype` class defines the template for a specific node type. It contains metadata and configuration that determines how a node appears and behaves in the surface editor.

**Key Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `TypeID` | `ushort` | Unique identifier within a group. [Source/Editor/Surface/SurfaceNode.cs:113]() |
| `Title` | `string` | Display name shown in node header. [Source/Editor/Surface/SurfaceNode.cs:145]() |
| `Size` | `Float2` | Default node dimensions. [Source/Editor/Surface/SurfaceNode.cs:143]() |
| `DefaultValues` | `object[]` | Initial values for node parameters. [Source/Editor/Surface/SurfaceNode.cs:154]() |
| `Elements` | `NodeElementArchetype[]` | Input/output boxes and UI controls. [Source/Editor/Surface/Archetypes/Textures.cs:142]() |
| `Create` | `CreateCustomNodeFunc` | Optional custom instantiation callback. [Source/Editor/Surface/Archetypes/Textures.cs:134]() |

**Diagram: NodeArchetype Structure and Code Mapping**
```mermaid
graph TB
    NA["NodeArchetype"] --> TID["TypeID: ushort"]
    NA --> TTL["Title: string"]
    NA --> SZ["Size: Float2"]
    NA --> DF["DefaultValues: object[]"]
    NA --> EL["Elements: NodeElementArchetype[]"]
    NA --> CRT["Create: CreateCustomNodeFunc"]
    
    EL --> IB["NodeElementArchetype.Factory.Input"]
    EL --> OB["NodeElementArchetype.Factory.Output"]
    
    subgraph "Code Entity Space"
        SN["SurfaceNode(uint id, VisjectSurfaceContext context, NodeArchetype nodeArch, GroupArchetype groupArch)"]
        BX["Box"]
    end
    
    NA -.->|Instantiates| SN
    IB -.->|Creates| BX
```
Sources: [Source/Editor/Surface/SurfaceNode.cs:88-159](), [Source/Editor/Surface/Archetypes/Textures.cs:128-152]()

### GroupArchetype Structure

The `GroupArchetype` organizes related nodes into logical categories displayed in the context menu.

**Key Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `GroupID` | `ushort` | Unique group identifier. [Source/Editor/Surface/SurfaceNode.cs:113]() |
| `Name` | `string` | Display name in context menu. |
| `Color` | `Color` | Visual theme color for group nodes. [Source/Editor/Surface/SurfaceNode.cs:169]() |
| `Archetypes` | `NodeArchetype[]` | Collection of node types in this group. [Source/Editor/Surface/Archetypes/Textures.cs:128]() |

Sources: [Source/Editor/Surface/SurfaceNode.cs:93-118](), [Source/Editor/Surface/Archetypes/Textures.cs:128-130]()

---

## Node System Implementation

### SurfaceNode Base Class

`SurfaceNode` is the primary control for Visject Surface nodes. It handles rendering the header, footer, and managing child elements (boxes and UI).

**Key Functions:**
- `Resize(width, height)`: Resizes the node and snaps to grid. [Source/Editor/Surface/SurfaceNode.cs:187-205]()
- `Breakpoint`: Holds debugging information for the node. [Source/Editor/Surface/SurfaceNode.cs:133]()

Sources: [Source/Editor/Surface/SurfaceNode.cs:41-159]()

### Box Connections and Type Inference

Boxes represent the connection points on nodes. `InputBox` receives data, while `OutputBox` provides it.

**Type Resolution:**
- `DefaultType`: The type declared in the archetype. [Source/Editor/Surface/Elements/Box.cs:58]()
- `CurrentType`: The runtime effective type, which can change due to type inference. [Source/Editor/Surface/Elements/Box.cs:88-140]()

When a connection is made, `Box.CurrentType` is updated. If the new type is incompatible with existing connections, they are broken.

**Diagram: Box Connection and Type Flow**
```mermaid
graph TB
    B["Box"] --> IB["InputBox"]
    B --> OB["OutputBox"]
    
    IB --> CT["CurrentType: ScriptType"]
    OB --> CT
    
    CT -->|Changes| Check["CanCastTo() Check"]
    Check -->|Valid| Maintain["Maintain Connection"]
    Check -->|Invalid| Break["Break Connection & Call OnNodesDisconnected()"]
```
Sources: [Source/Editor/Surface/Elements/Box.cs:19-140]()

---

## Specialized Node Archetypes

### Material Archetypes
Material nodes include the main `SurfaceNodeMaterial` which dynamically activates/deactivates input boxes based on the `MaterialDomain` and `MaterialShadingModel`. [Source/Editor/Surface/Archetypes/Material.cs:46-145]()

**Material Generator Integration:**
The C++ backend (`MaterialGenerator`) processes these nodes to generate HLSL. For example, `ProcessGroupMaterial` handles nodes like `World Position` (ID 2) and `Screen Position` (ID 6). [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp:9-78]()

### Texture Archetypes
Texture nodes often use `TextureSamplerNode` to manage sampler states (Linear, Point, Wrap, Clamp) and `TextureGroup` settings. [Source/Editor/Surface/Archetypes/Textures.cs:26-91]()
- **Texture Sample**: Samples a 2D texture using `SampleTextureNode`. [Source/Editor/Surface/Archetypes/Textures.cs:93-100]()
- **Backend**: `MaterialGenerator::sampleTextureRaw` handles the actual shader code generation for sampling, including normal map decoding and mip level calculation. [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Textures.cpp:27-145]()

Sources: [Source/Editor/Surface/Archetypes/Material.cs:46-145](), [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp:9-78](), [Source/Editor/Surface/Archetypes/Textures.cs:26-100](), [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Textures.cpp:27-145]()

### Tools and UI Archetypes
- **ColorGradientNode**: A complex node with a custom sub-UI (`Gradient` and `GradientStop` controls) for editing color gradients with multiple stops. [Source/Editor/Surface/Archetypes/Tools.cs:23-175]()
- **SurfaceComment**: A resizable node used for grouping and documenting graph sections. It uses `ResizableSurfaceNode` to allow users to drag the bottom-right corner and supports header renaming. [Source/Editor/Surface/SurfaceComment.cs:17-68]()

Sources: [Source/Editor/Surface/Archetypes/Tools.cs:23-175](), [Source/Editor/Surface/SurfaceComment.cs:17-68]()

---

## Node Lifecycle

The lifecycle of a node is managed through several virtual methods:

1. **Constructor**: Initializes the node with its archetype, ID, and default values. [Source/Editor/Surface/SurfaceNode.cs:142-159]()
2. **OnSpawned**: Called when a node is added to the surface. It handles initialization like randomizing comment colors. [Source/Editor/Surface/SurfaceComment.cs:96-106]()
3. **OnSurfaceLoaded**: Called after the surface asset is fully loaded and nodes are instantiated. [Source/Editor/Surface/SurfaceComment.cs:73-93]()
4. **OnValuesChanged**: Triggered when the `Values` array is modified, allowing UI updates. [Source/Editor/Surface/SurfaceComment.cs:109-116]()

**Diagram: Lifecycle to Code Mapping**
```mermaid
sequenceDiagram
    participant S as VisjectSurface
    participant N as SurfaceNode
    participant SC as SurfaceComment
    
    S->>N: "SurfaceNode(uint id, VisjectSurfaceContext context, NodeArchetype nodeArch, GroupArchetype groupArch)"
    N->>SC: "OnSpawned(SurfaceNodeActions action)"
    Note over SC: "Randomize Color & Set Order"
    S->>SC: "OnSurfaceLoaded(SurfaceNodeActions action)"
    Note over SC: "Read Title and Color Values"
    N->>SC: "OnValuesChanged()"
```
Sources: [Source/Editor/Surface/SurfaceNode.cs:142-159](), [Source/Editor/Surface/SurfaceComment.cs:73-116]()

---

## Resizable Nodes

Nodes like `SurfaceComment` and specialized containers inherit from `ResizableSurfaceNode`. These nodes store their size in the `Values` array (typically at a specific index defined by `_sizeValueIndex`). [Source/Editor/Surface/SurfaceComment.cs:17-58]()

**Implementation Details:**
- `_sizeMin`: Defines the minimum allowed dimensions. [Source/Editor/Surface/SurfaceComment.cs:59]()
- `UpdateRectangles()`: Recalculates the hit area for the resize handle, close button, and color button. [Source/Editor/Surface/SurfaceComment.cs:125-137]()

Sources: [Source/Editor/Surface/SurfaceComment.cs:17-68](), [Source/Editor/Surface/SurfaceComment.cs:125-137]()

---

# Page: Specialized Graph Editors

# Specialized Graph Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/MaterialTemplates/Features/DeferredShading.hlsl
- Source/Editor/Surface/AnimGraphSurface.cs
- Source/Editor/Surface/Archetypes/Bitwise.cs
- Source/Editor/Surface/Archetypes/Boolean.cs
- Source/Editor/Surface/Archetypes/Collections.cs
- Source/Editor/Surface/Archetypes/Comparisons.cs
- Source/Editor/Surface/Archetypes/Flow.cs
- Source/Editor/Surface/Archetypes/Function.cs
- Source/Editor/Surface/Archetypes/Layers.cs
- Source/Editor/Surface/Archetypes/Math.cs
- Source/Editor/Surface/Archetypes/Packing.cs
- Source/Editor/Surface/BehaviorTreeSurface.cs
- Source/Editor/Surface/ContextMenu/VisjectCM.cs
- Source/Editor/Surface/ContextMenu/VisjectCMGroup.cs
- Source/Editor/Surface/ContextMenu/VisjectCMItem.cs
- Source/Editor/Surface/NodeAlignmentType.cs
- Source/Editor/Surface/NodeArchetype.cs
- Source/Editor/Surface/VisjectSurface.Connecting.cs
- Source/Editor/Surface/VisjectSurface.Context.cs
- Source/Editor/Surface/VisjectSurface.ContextMenu.cs
- Source/Editor/Surface/VisjectSurface.Formatting.cs
- Source/Editor/Surface/VisualScriptSurface.cs
- Source/Editor/Utilities/QueryFilterHelper.cs
- Source/Editor/Windows/Search/ContentSearchWindow.cs
- Source/Engine/Content/Assets/VisualScript.cpp
- Source/Engine/Content/Assets/VisualScript.h
- Source/Engine/Graphics/Models/ModelData.Tool.cpp
- Source/Engine/Level/LargeWorlds.h
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Layer.cpp
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Layers.cpp
- Source/Engine/Tools/ModelTool/SpatialSort.cpp
- Source/Engine/Visject/ShaderGraph.cpp
- Source/Engine/Visject/ShaderGraph.h
- Source/Engine/Visject/ShaderGraphValue.cpp
- Source/Engine/Visject/ShaderGraphValue.h
- Source/Engine/Visject/VisjectGraph.cpp
- Source/Engine/Visject/VisjectGraph.h
- Source/Shaders/Common.hlsl
- Source/Shaders/GBuffer.hlsl
- Source/Shaders/TerrainCommon.hlsl

</details>



This page documents the specialized implementations of the `VisjectSurface` node graph editing system for different asset and editor types within Flax Engine. While core node graph UI functionality is handled by `VisjectSurface`, specialized editors extend this base to provide domain-specific node archetypes, context menus, debugging facilities, and runtime execution or code generation pipelines.

## Context Menu and Spawning Infrastructure (`VisjectCM`)

The context menu system allows users to spawn nodes across all specialized surfaces. `VisjectCM` provides a searchable, categorized menu populated by node archetypes (`[Source/Editor/Surface/ContextMenu/VisjectCM.cs:21-22]`). 

*   `VisjectCMItem`: Represents an individual spawnable node archetype inside the menu (`[Source/Editor/Surface/ContextMenu/VisjectCMItem.cs:20-21]`). It implements `CanConnectTo` to validate whether a candidate node can connect to an active drag connection before it is instantiated (`[Source/Editor/Surface/ContextMenu/VisjectCMItem.cs:103-128]`).
*   `NodesCache`: Asynchronously indexes managed scripting types and builds node archetype dictionaries to accelerate context menu population (`[Source/Editor/Surface/VisjectSurface.ContextMenu.cs:24-50]`, `[Source/Editor/Surface/VisjectSurface.ContextMenu.cs:126-126]`).

```mermaid
graph TB
    VisjectCM["VisjectCM<br/>(Source/Editor/Surface/ContextMenu/VisjectCM.cs)"] -->|"Contains"| VisjectCMGroup["VisjectCMGroup<br/>(Source/Editor/Surface/ContextMenu/VisjectCMGroup.cs)"]
    VisjectCMGroup -->|"Holds"| VisjectCMItem["VisjectCMItem<br/>(Source/Editor/Surface/ContextMenu/VisjectCMItem.cs)"]
    VisjectCMItem -->|"CanConnectTo()"| Box["Box<br/>(Source/Editor/Surface/Elements/Box.cs)"]
    NodesCache["NodesCache<br/>(Source/Editor/Surface/VisjectSurface.ContextMenu.cs)"] -->|"Populates Async"| VisjectCM
```
Sources: `[Source/Editor/Surface/ContextMenu/VisjectCM.cs:21-22]`, `[Source/Editor/Surface/ContextMenu/VisjectCMItem.cs:20-21]`, `[Source/Editor/Surface/VisjectSurface.ContextMenu.cs:24-50]`

---

## AnimGraphSurface

`AnimGraphSurface` is the specialized editor surface for animation graphs, managing state machines, blend trees, and skeletal pose logic (`[Source/Editor/Surface/AnimGraphSurface.cs:20-21]`).

### State Machines and Trace Events
Animation graphs support state machine states (`Animation.StateMachineState`) and generic transition sources (`Animation.StateMachineAny`) (`[Source/Editor/Surface/AnimGraphSurface.cs:32-60]`). The surface tracks active execution paths via `TryGetTraceEvent`, matching graph node IDs and parent contexts against runtime `AnimGraphTraceEvent` payloads (`[Source/Editor/Surface/AnimGraphSurface.cs:121-151]`). Custom surface styling provides specialized bone icons (`[Source/Editor/Surface/AnimGraphSurface.cs:153-160]`).

Sources: `[Source/Editor/Surface/AnimGraphSurface.cs:20-61]`, `[Source/Editor/Surface/AnimGraphSurface.cs:121-160]`

---

## VisualScriptSurface and VisualScriptExecutor

`VisualScriptSurface` provides visual scripting capabilities for gameplay logic (`[Source/Editor/Surface/VisualScriptSurface.cs:28-29]`). It supports breakpoint management (`Breakpoints`), actor drag-and-drop validation (`ValidateDragActor`), and debugger tooltip evaluation (`GetBoxDebuggerTooltip`) (`[Source/Editor/Surface/VisualScriptSurface.cs:65-180]`).

### Runtime Execution Model
`VisualScriptExecutor` processes visual script nodes at runtime using a thread-local stack structure (`ThreadStacks`) (`[Source/Engine/Content/Assets/VisualScript.cpp:29-37]`).

*   `Invoke`: Initiates script execution from a specific node and box ID, setting up initial call stack frame data (`[Source/Engine/Content/Assets/VisualScript.cpp:105-138]`).
*   `eatBox`: Evaluates input connections recursively while enforcing call stack limits via `VISUAL_SCRIPT_GRAPH_MAX_CALL_STACK` (`[Source/Engine/Content/Assets/VisualScript.cpp:146-187]`).
*   `VisualScriptExecutor` constructor binds group handlers such as `ProcessGroupParameters`, `ProcessGroupTools`, `ProcessGroupFunction`, and `ProcessGroupFlow` (`[Source/Engine/Content/Assets/VisualScript.cpp:97-103]`).

```mermaid
sequenceDiagram
    participant VSE as "VisualScriptExecutor<br/>(Source/Engine/Content/Assets/VisualScript.cpp)"
    participant Stack as "ThreadStacks<br/>(Source/Engine/Content/Assets/VisualScript.cpp)"
    participant VSG as "VisualScriptGraph<br/>(Source/Engine/Content/Assets/VisualScript.cpp)"
    
    VSE->>Stack: "Push StackFrame"
    VSE->>VSE: "Check StackFramesCount >= MAX_CALL_STACK"
    VSE->>VSG: "eatBox(caller, box)"
    VSG->>VSE: "_perGroupProcessCall[GroupID]"
    VSE->>Stack: "Pop StackFrame"
```
Sources: `[Source/Engine/Content/Assets/VisualScript.cpp:29-37]`, `[Source/Engine/Content/Assets/VisualScript.cpp:97-138]`, `[Source/Engine/Content/Assets/VisualScript.cpp:146-187]`

---

## BehaviorTreeSurface

`BehaviorTreeSurface` manages AI behavior trees, providing tree-specific node archetypes and control flow visualization for selectors, sequences, decorators, and tasks (`[Source/Editor/Surface/BehaviorTreeSurface.cs:1-15]`).

Sources: `[Source/Editor/Surface/BehaviorTreeSurface.cs:1-15]`

---

## VisjectGraph, ShaderGraph Runtimes, and MaterialGenerator

Graph runtimes evaluate node networks efficiently at runtime or translate them into native shader code during asset compilation.

### VisjectExecutor Runtime
`VisjectExecutor` evaluates general Visject graphs (such as particle emitters and math evaluations) by dispatching group processing routines (`[Source/Engine/Visject/VisjectGraph.cpp:22-38]`).
*   `ProcessGroupConstants`: Resolves scalar, vector, color, enum, and array constant values (`[Source/Engine/Visject/VisjectGraph.cpp:50-152]`).
*   `ProcessGroupMath`: Executes arithmetic operations, trigonometric functions, and vector utilities (`[Source/Engine/Visject/VisjectGraph.cpp:154-227]`).

### ShaderGenerator and HLSL Code Generation
`MaterialGenerator` inherits from `ShaderGenerator` to translate material graph networks into valid HLSL shader code (`[Source/Engine/Visject/ShaderGraph.cpp:41-53]`).

*   `ShaderGenerator`: Registers per-group processing bindings such as `ProcessGroupConstants`, `ProcessGroupMath`, `ProcessGroupPacking`, `ProcessGroupBoolean`, `ProcessGroupBitwise`, and `ProcessGroupComparisons` (`[Source/Engine/Visject/ShaderGraph.cpp:41-53]`).
*   `ProcessGroupMath`: Emits HLSL math function calls (e.g., `abs`, `cos`, `normalize`, `saturate`) and binary operators into the internal `ShaderStringBuilder` `_writer` (`[Source/Engine/Visject/ShaderGraph.cpp:136-243]`).
*   `Common.hlsl`: Provides shader compilation macros (`UNROLL`, `BRANCH`, `FLATTEN`), platform feature detection, and built-in sampler states (`SamplerLinearClamp`, `SamplerPointClamp`) used by generated material shaders (`[Source/Shaders/Common.hlsl:1-163]`).

Sources: `[Source/Engine/Visject/VisjectGraph.cpp:22-38]`, `[Source/Engine/Visject/ShaderGraph.cpp:41-53]`, `[Source/Engine/Visject/ShaderGraph.cpp:136-243]`, `[Source/Shaders/Common.hlsl:1-163]`

---

# Page: Graphics and Rendering

# Graphics and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Surface/ParticleEmitterSurface.cs
- Source/Editor/Surface/VisjectSurface.DragDrop.cs
- Source/Engine/Particles/Graph/GPU/GPUParticles.cpp
- Source/Engine/Particles/Graph/GPU/GPUParticles.h
- Source/Engine/Particles/ParticleEffect.cpp
- Source/Engine/Particles/ParticleEffect.h
- Source/Engine/Particles/Particles.cpp
- Source/Engine/Particles/Particles.h
- Source/Engine/Renderer/RenderList.cpp
- Source/Engine/Renderer/RenderList.h
- Source/Engine/Renderer/Renderer.cpp
- Source/Engine/UI/SpriteRender.cpp
- Source/Engine/UI/SpriteRender.h
- Source/Engine/UI/TextRender.h

</details>



## Purpose and Scope

This document provides a high-level overview of the graphics and rendering architecture in Flax Engine. The rendering subsystem orchestrates scene rendering from draw call collection through final frame composition, coordinating multiple subsystems including the rendering pipeline, GPU device abstraction, material system, global illumination, models, and 2D/UI rendering.

For detailed technical implementations, see the child pages:
- **[Rendering System Overview](#7.1)** — RenderList, Renderer, SceneRendering, RenderTask/RenderView, draw call collection, GBuffer pass, shadows, post-processing, occlusion culling, foliage rendering.
- **[Global Illumination System](#7.2)** — DDGI probe system, Global SDF, Global Surface Atlas, and ray tracing integration shaders and passes.
- **[GPU Device and Graphics API Backends](#7.3)** — GPUDevice abstraction, GPUContext command recording, DX11/DX12/Vulkan/WebGPU backends, pipeline state, shaders compilation, textures, buffers.
- **[Material System](#7.4)** — Material asset pipeline: MaterialShader, MaterialParams, MaterialInstance, forward/deferred/terrain shaders, HLSL templates, MaterialGenerator.
- **[2D Rendering and UI Rendering](#7.5)** — Render2D system for 2D drawing (fonts, sprites, GUI), FontAsset/Font pipeline, GUI shader, splash screen rendering.
- **[Models, Meshes and Mesh Tooling](#7.6)** — Model/SkinnedModel assets, Mesh/MeshBase/MeshAccessor, LODs, collision proxies, mesh acceleration structures, and the ModelTool import pipeline (OpenFBX/Assimp).

Sources: [Source/Engine/Renderer/Renderer.cpp:78-107](), [Source/Engine/Renderer/RenderList.h:199-232]()

## Architecture Overview

The rendering architecture follows a multi-phase approach where scene data is collected, organized, and rendered through specialized passes managed by `RendererService` and `Renderer` classes [Source/Engine/Renderer/Renderer.cpp:59-108]().

### High-Level Rendering Pipeline

```mermaid
graph TB
    subgraph "Scene & Task"
        Level["Level<br/>Scene actors"]
        SceneRendering["SceneRendering<br/>Per-scene draw lists"]
        RenderTask["RenderTask<br/>Frame orchestration"]
    end
    
    subgraph "Core Renderer"
        Renderer["Renderer::Render<br/>Main render function"]
        RenderList["RenderList<br/>Draw call storage"]
        RenderContext["RenderContext<br/>View and scene state"]
    end
    
    subgraph "Rendering Passes"
        GBufferPass["GBufferPass<br/>Deferred geometry"]
        LightPass["LightPass<br/>Lighting"]
        ForwardPass["ForwardPass<br/>Transparency"]
        PostFxPass["PostProcessingPass<br/>Effects"]
    end
    
    subgraph "Global Illumination"
        GlobalSDF["GlobalSignDistanceFieldPass"]
        SurfaceAtlas["GlobalSurfaceAtlasPass"]
        DDGI["DynamicDiffuseGlobalIlluminationPass"]
    end
    
    Level --> SceneRendering
    SceneRendering --> RenderTask
    RenderTask --> Renderer
    Renderer --> RenderContext
    Renderer --> RenderList
    
    Renderer --> GBufferPass
    Renderer --> GlobalSDF
    Renderer --> SurfaceAtlas
    Renderer --> DDGI
    Renderer --> LightPass
    Renderer --> ForwardPass
    Renderer --> PostFxPass
    
    GlobalSDF --> DDGI
    SurfaceAtlas --> DDGI
    DDGI --> LightPass
```

Sources: [Source/Engine/Renderer/Renderer.cpp:72-104](), [Source/Engine/Renderer/RenderList.h:199-232]()

### Key Rendering Entities (Code Mapping)

```mermaid
graph LR
    subgraph "Hardware Abstraction"
        GPU["GPUDevice"] -- "Creates" --> Context["GPUContext"]
        GPU -- "Manages" --> Resource["GPUResource"]
        Context -- "Records" --> Cmd["Draw/Dispatch"]
    end

    subgraph "Scene Organization"
        SR["SceneRendering"] -- "Populates" --> RL["RenderList"]
    end

    subgraph "Draw Call Logic"
        RL -- "Stores" --> DC["DrawCall"]
        DC -- "Uses" --> Mat["MaterialShader"]
    end

    GPU_Entity["GPUDevice.h"] -.-> GPU
    GPUContext_Entity["GPUContext.h"] -.-> Context
    RenderList_Entity["RenderList.h"] -.-> RL
    DrawCall_Entity["DrawCall.h"] -.-> DC
```

Sources: [Source/Engine/Renderer/RenderList.h:11-15](), [Source/Engine/Renderer/Renderer.cpp:59-108]()

## Rendering System Overview

Rendering execution is driven by `RenderTask` instances that orchestrate frames and utilize `RenderContext` and `RenderList` to gather draw calls from `SceneRendering` [Source/Engine/Level/Scene/SceneRendering.h](). The `Renderer` service registers all rendering passes—including geometry (`GBufferPass`), lighting (`ShadowsPass`, `LightPass`), and post-processing (`PostProcessingPass`, `TAA`, `FXAA`)—upon initialization [Source/Engine/Renderer/Renderer.cpp:77-107]().

For detailed information on draw call collection, culling, and passes, see [Rendering System Overview](#7.1).

Sources: [Source/Engine/Renderer/Renderer.cpp:77-107](), [Source/Engine/Renderer/RenderList.h:199-232]()

## Global Illumination System

Flax provides a real-time Global Illumination architecture centered around Signed Distance Fields (`GlobalSignDistanceFieldPass`), surface capturing (`GlobalSurfaceAtlasPass`), and Dynamic Diffuse Global Illumination (`DynamicDiffuseGlobalIlluminationPass`) probes [Source/Engine/Renderer/Renderer.cpp:102-104](). These passes compute cascading volume data and surface irradiance to support rich, dynamic indirect lighting without heavy offline baking.

For detailed information, see [Global Illumination System](#7.2).

Sources: [Source/Engine/Renderer/Renderer.cpp:102-104]()

## GPU Device and Graphics API Backends

The engine provides a low-level graphics hardware abstraction via `GPUDevice` and `GPUContext` [Source/Engine/Graphics/GPUDevice.h](). This layer handles resource creation (textures, buffers), pipeline state configuration (`GPUPipelineState`), and command list recording across multiple platform backends such as DirectX 11, DirectX 12, Vulkan, and WebGPU.

For detailed information, see [GPU Device and Graphics API Backends](#7.3).

Sources: [Source/Engine/Graphics/GPUDevice.h:39-41]()

## Material System

The material system translates visual node graphs or HLSL code templates into compiled shaders via `MaterialShader` and `MaterialInstance` [Source/Engine/Graphics/Materials/MaterialShader.h](). The `MaterialGenerator` compiles user intent into pipeline states optimized for deferred (`GBufferPass`), forward (`ForwardPass`), or terrain rendering.

For detailed information, see [Material System](#7.4).

Sources: [Source/Engine/Renderer/Renderer.cpp:83-86]()

## 2D Rendering and UI Rendering

The `Render2D` framework handles 2D drawing operations, including sprites, text layouts (`TextRender`), fonts (`FontAsset`), and GUI widgets. Actors like `SpriteRender` and `TextRender` integrate into the scene drawing pipeline by generating renderable geometry or submitting draw calls with custom material instances [Source/Engine/UI/SpriteRender.h:14-25](), [Source/Engine/UI/TextRender.h:22-45]().

For detailed information, see [2D Rendering and UI Rendering](#7.5).

Sources: [Source/Engine/UI/SpriteRender.h:14-25](), [Source/Engine/UI/TextRender.h:22-45]()

## Models, Meshes and Mesh Tooling

Model assets (`Model`, `SkinnedModel`) organize geometry into hierarchical `Mesh` structures with multiple LOD levels, collision proxies, and bounding volumes. The underlying model import tooling (`ModelTool`) processes external formats (such as FBX via Assimp/OpenFBX) into optimized GPU buffers and metadata.

For detailed information, see [Models, Meshes and Mesh Tooling](#7.6).

Sources: [Source/Engine/Content/Assets/Model.h](), [Source/Engine/UI/SpriteRender.cpp:19-20]()

---

# Page: Rendering System Overview

# Rendering System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Shaders/Utils/Culling.flax
- Content/Shaders/Utils/MultiScaler.flax
- Source/Editor/Surface/ParticleEmitterSurface.cs
- Source/Editor/Surface/VisjectSurface.DragDrop.cs
- Source/Engine/Content/Assets/Shader.h
- Source/Engine/Foliage/Config.h
- Source/Engine/Foliage/Foliage.cpp
- Source/Engine/Foliage/Foliage.h
- Source/Engine/Foliage/FoliageInstance.h
- Source/Engine/Foliage/FoliageType.cpp
- Source/Engine/Foliage/FoliageType.h
- Source/Engine/Graphics/RenderBuffers.cpp
- Source/Engine/Graphics/RenderBuffers.h
- Source/Engine/Level/Actors/AnimatedModel.cpp
- Source/Engine/Level/Actors/AnimatedModel.h
- Source/Engine/Level/Actors/DirectionalLight.cpp
- Source/Engine/Level/Actors/DirectionalLight.h
- Source/Engine/Level/Actors/EnvironmentProbe.cpp
- Source/Engine/Level/Actors/EnvironmentProbe.h
- Source/Engine/Level/Actors/ExponentialHeightFog.cpp
- Source/Engine/Level/Actors/ExponentialHeightFog.h
- Source/Engine/Level/Actors/Light.cpp
- Source/Engine/Level/Actors/Light.h
- Source/Engine/Level/Actors/ModelInstanceActor.cpp
- Source/Engine/Level/Actors/ModelInstanceActor.h
- Source/Engine/Level/Actors/PointLight.cpp
- Source/Engine/Level/Actors/PointLight.h
- Source/Engine/Level/Actors/PostFxVolume.h
- Source/Engine/Level/Actors/Sky.cpp
- Source/Engine/Level/Actors/Sky.h
- Source/Engine/Level/Actors/SkyLight.cpp
- Source/Engine/Level/Actors/Skybox.cpp
- Source/Engine/Level/Actors/Skybox.h
- Source/Engine/Level/Actors/SplineModel.cpp
- Source/Engine/Level/Actors/SplineModel.h
- Source/Engine/Level/Actors/SpotLight.cpp
- Source/Engine/Level/Actors/SpotLight.h
- Source/Engine/Level/Actors/StaticModel.cpp
- Source/Engine/Level/Actors/StaticModel.h
- Source/Engine/Level/Scene/SceneRendering.cpp
- Source/Engine/Level/Scene/SceneRendering.h
- Source/Engine/Particles/Graph/GPU/GPUParticles.cpp
- Source/Engine/Particles/Graph/GPU/GPUParticles.h
- Source/Engine/Particles/ParticleEffect.cpp
- Source/Engine/Particles/ParticleEffect.h
- Source/Engine/Particles/Particles.cpp
- Source/Engine/Particles/Particles.h
- Source/Engine/Renderer/AntiAliasing/FXAA.cpp
- Source/Engine/Renderer/AntiAliasing/SMAA.cpp
- Source/Engine/Renderer/Culling/HZBOcclusionCulling.cpp
- Source/Engine/Renderer/Culling/HZBOcclusionCulling.h
- Source/Engine/Renderer/Culling/HardwareOcclusionCulling.cpp
- Source/Engine/Renderer/Culling/HardwareOcclusionCulling.h
- Source/Engine/Renderer/Culling/IOcclusionCulling.h
- Source/Engine/Renderer/Culling/OcclusionCullingTools.h
- Source/Engine/Renderer/Editor/LODPreview.cpp
- Source/Engine/Renderer/Editor/LODPreview.h
- Source/Engine/Renderer/Editor/MaterialComplexity.cpp
- Source/Engine/Renderer/Editor/MaterialComplexity.h
- Source/Engine/Renderer/Editor/QuadOverdrawPass.cpp
- Source/Engine/Renderer/GBufferPass.cpp
- Source/Engine/Renderer/GBufferPass.h
- Source/Engine/Renderer/RenderList.cpp
- Source/Engine/Renderer/RenderList.h
- Source/Engine/Renderer/Renderer.cpp
- Source/Engine/Renderer/Utils/MultiScaler.cpp
- Source/Engine/Renderer/Utils/MultiScaler.h
- Source/Engine/UI/SpriteRender.cpp
- Source/Engine/UI/SpriteRender.h
- Source/Engine/UI/TextRender.cpp
- Source/Engine/UI/TextRender.h
- Source/Shaders/Utils/Culling.shader

</details>



## Purpose and Scope

This document covers the core rendering architecture of Flax Engine, including render tasks, rendering contexts, the draw pass system, and the base infrastructure for rendering passes. It explains how the engine organizes rendering work into passes, collects draw calls from scenes, and coordinates between different rendering systems such as shadows, volumetric fog, and post-processing.

---

## Core Rendering Architecture

The rendering system is organized around **render tasks** that execute a series of **rendering passes** to produce output images. Each pass operates on a **render context** that carries state and scene information.

### Key Components

| Component | Purpose |
|-----------|---------|
| `RenderTask` | Main abstraction for rendering operations; orchestrates pass execution [Source/Engine/Graphics/RenderTask.h:56]() |
| `Renderer` | Singleton service that manages the execution of the rendering pipeline [Source/Engine/Renderer/Renderer.cpp:3]() |
| `RenderContext` | Carries rendering state including view, scene list, and render buffers [Source/Engine/Renderer/RenderList.h:23]() |
| `RenderList` | Collects and organizes draw calls, lights, and post-effects for a frame [Source/Engine/Renderer/RenderList.h:357]() |
| `SceneRendering` | Manages per-scene actor lists organized by draw category [Source/Engine/Level/Scene/SceneRendering.h:113]() |
| `RenderBuffers` | Manages temporary GPU textures (GBuffer, Depth, etc.) shared across passes [Source/Engine/Graphics/RenderBuffers.h:17]() |
| `RendererPass` | Base class for all rendering passes (GBuffer, Shadows, PostFx) [Source/Engine/Renderer/RendererPass.h:15]() |

### Code Entity Space: Core Rendering Pipeline

The following diagram bridges high-level system names to specific code entities that implement the rendering flow.

```mermaid
graph TD
    subgraph "Task Management"
        Task["RenderTask (Source/Engine/Graphics/RenderTask.h)"]
        SceneTask["SceneRenderTask (Source/Engine/Graphics/RenderTask.cpp)"]
    end

    subgraph "Data Structures"
        Context["RenderContext (Source/Engine/Renderer/RenderList.h)"]
        List["RenderList (Source/Engine/Renderer/RenderList.cpp)"]
        Buffers["RenderBuffers (Source/Engine/Graphics/RenderBuffers.h)"]
    end

    subgraph "Execution Pipeline"
        Renderer["Renderer::RenderInner (Source/Engine/Renderer/Renderer.cpp)"]
        GBuffer["GBufferPass::Fill (Source/Engine/Renderer/GBufferPass.cpp)"]
        Shadows["ShadowsPass::Render (Source/Engine/Renderer/ShadowsPass.cpp)"]
        Light["LightPass::Render (Source/Engine/Renderer/LightPass.cpp)"]
        Post["PostProcessingPass::Render (Source/Engine/Renderer/PostProcessingPass.cpp)"]
    end

    Task --> SceneTask
    SceneTask --> Context
    Context --> List
    Context --> Buffers
    
    Renderer --> GBuffer
    Renderer --> Shadows
    Renderer --> Light
    Renderer --> Post
```
Sources: [Source/Engine/Graphics/RenderTask.h:56](), [Source/Engine/Renderer/Renderer.cpp:70](), [Source/Engine/Renderer/RenderList.h:357](), [Source/Engine/Renderer/GBufferPass.cpp:155]()

---

## Draw Call Collection

### Scene Traversal and Draw Categories
Actors are registered with `SceneRendering` and assigned to a `DrawCategory` which determines when and how they are collected during the frame [Source/Engine/Level/Scene/SceneRendering.h:47]().

| Category | Description |
|----------|-------------|
| `PreRender` | Logic executed before any drawing (e.g., animation updates) [Source/Engine/Level/Scene/SceneRendering.cpp:61]() |
| `SceneDraw` | Standard actors drawn on the main thread [Source/Engine/Level/Scene/SceneRendering.cpp:78]() |
| `SceneDrawAsync` | Actors (like Foliage) that can be collected in parallel via Job System [Source/Engine/Level/Scene/SceneRendering.cpp:92]() |
| `PostRender` | Logic executed after rendering is complete [Source/Engine/Level/Scene/SceneRendering.cpp:71]() |

### RenderList Organization
The `RenderList` organizes collected draw calls into specialized lists defined by `DrawCallsListType` [Source/Engine/Renderer/RenderList.h:199]().

*   **Depth**: Hardware depth-only rendering [Source/Engine/Renderer/RenderList.h:204]().
*   **GBuffer**: Main material property pass [Source/Engine/Renderer/RenderList.h:209]().
*   **Forward**: Transparency and forward-lit objects [Source/Engine/Renderer/RenderList.h:218]().
*   **MotionVectors**: Velocity buffer generation for motion blur [Source/Engine/Renderer/RenderList.h:229]().

### Foliage Rendering
Foliage uses a specialized collection path. It utilizes a Quad-Tree (`FoliageCluster`) to cull instances against the view frustum [Source/Engine/Foliage/Foliage.cpp:48](). To optimize performance, foliage supports **Draw Call Batching**, where multiple instances of the same foliage type are packed into a single hardware instancing call by storing instance data (world matrix, lightmap UVs, etc.) into `BatchedDrawCall` [Source/Engine/Foliage/Foliage.cpp:134-157]().

Sources: [Source/Engine/Level/Scene/SceneRendering.cpp:58-133](), [Source/Engine/Foliage/Foliage.cpp:134-157](), [Source/Engine/Renderer/RenderList.h:199-232]()

---

## Rendering Passes

### GBuffer Pass
The `GBufferPass` is responsible for rasterizing scene geometry into a set of textures that store material properties (Albedo, Normals, Roughness, Metalness, etc.) [Source/Engine/Renderer/GBufferPass.cpp:155]().

1.  **Clear**: Clears Depth and GBuffer targets [Source/Engine/Renderer/GBufferPass.cpp:174]().
2.  **Opaque**: Renders standard opaque geometry into `GBuffer0-3`.
3.  **Decals**: Applies decals to the GBuffer after the main geometry pass [Source/Engine/Renderer/GBufferPass.cpp:213]().

### Shadows Pass
The `ShadowsPass` manages shadow map generation and sampling. It uses a **Shadow Atlas** system to pack multiple light shadow maps into large textures [Source/Engine/Renderer/ShadowsPass.cpp:68]().

*   **Directional Shadows**: Supports Cascaded Shadow Maps (CSM) with up to 4 cascades [Source/Engine/Renderer/ShadowsPass.cpp:27]().
*   **Local Shadows**: Supports Point and Spot light shadows with distance-based caching [Source/Engine/Renderer/ShadowsPass.cpp:153-158]().
*   **Static/Dynamic Separation**: Static geometry can be cached in the shadow atlas to avoid per-frame re-rendering [Source/Engine/Renderer/ShadowsPass.cpp:164-185]().

### Volumetric Fog
The `VolumetricFogPass` computes light scattering in a 3D grid aligned with the camera frustum [Source/Engine/Renderer/VolumetricFogPass.cpp:204](). It integrates:
*   Directional light scattering with shadows [Source/Engine/Renderer/VolumetricFogPass.cpp:61]().
*   Local light contributions (Point/Spot) [Source/Engine/Renderer/VolumetricFogPass.cpp:74]().
*   Global Illumination (DDGI) and Sky Light [Source/Engine/Renderer/VolumetricFogPass.cpp:61-63]().

Sources: [Source/Engine/Renderer/GBufferPass.cpp:155-215](), [Source/Engine/Renderer/ShadowsPass.cpp:164-202](), [Source/Engine/Renderer/VolumetricFogPass.cpp:204-230]()

---

## Post-Processing Pipeline

The post-processing pipeline is managed by `PostProcessingPass` and configured via `PostProcessSettings` [Source/Engine/Graphics/PostProcessSettings.h:29]().

### Pipeline Stages
```mermaid
graph LR
    Input["Light Buffer (HDR)"] --> Bloom["Bloom & Lens Flare"]
    Bloom --> ColorGrading["Color Grading (LUT)"]
    ColorGrading --> EyeAdaptation["Eye Adaptation"]
    EyeAdaptation --> AA["Anti-Aliasing (TAA/FXAA/SMAA)"]
    AA --> Output["Final Framebuffer (LDR)"]
```

### Key Effects
*   **Motion Blur**: Uses the velocity buffer (`DrawCallsListType::MotionVectors`) to blur pixels based on per-object and camera movement [Source/Engine/Renderer/Renderer.cpp:22]().
*   **Depth of Field**: Simulates camera bokeh effects using depth-based blurring [Source/Engine/Renderer/Renderer.cpp:18]().
*   **Color Grading**: Applies color correction, exposure, and tone mapping using a 3D Look-Up Table (LUT) [Source/Engine/Renderer/Renderer.cpp:21]().
*   **SSR (Screen Space Reflections)**: Computes local reflections by ray-marching the GBuffer depth and normals, supporting both screen tracing and software tracing via Global SDF [Source/Engine/Graphics/PostProcessSettings.h:167-178]().
*   **Eye Adaptation**: Automatically adjusts image exposure based on the average scene luminance or histogram [Source/Engine/Graphics/PostProcessSettings.h:65-86]().

Sources: [Source/Engine/Renderer/Renderer.cpp:135-180](), [Source/Engine/Graphics/PostProcessSettings.h:29-178](), [Source/Engine/Renderer/VolumetricFogPass.cpp:188]()

---

## Data Flow Diagram

This diagram illustrates the flow of data from scene actors through the rendering passes to the final output.

```mermaid
sequenceDiagram
    participant Actors as "Scene Actors (Foliage, Models)"
    participant RL as "RenderList (DrawCall Collection)"
    participant GBuffer as "GBuffer Pass"
    participant Shadows as "Shadows Pass"
    participant Lighting as "Light Pass"
    participant Post as "Post-Processing"

    Actors->>RL: Draw() / OnCollectDrawCalls()
    Note right of RL: Frustum Culling & Sorting
    RL->>GBuffer: DrawCallsList (GBuffer)
    GBuffer->>Shadows: Depth Buffer
    Shadows->>Lighting: Shadow Maps / Atlas
    GBuffer->>Lighting: Normals, Albedo, Roughness
    Lighting->>Post: HDR Light Buffer
    Post->>Post: Bloom, Color Grading, AA
```
Sources: [Source/Engine/Renderer/Renderer.cpp:70-133](), [Source/Engine/Renderer/RenderList.cpp:50-82](), [Source/Engine/Level/Scene/SceneRendering.cpp:58-90]()

---

# Page: Global Illumination System

# Global Illumination System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Shaders/GI/DDGI.flax
- Content/Shaders/GI/GlobalSurfaceAtlas.flax
- Source/Engine/Core/Config/GraphicsSettings.h
- Source/Engine/Graphics/Graphics.cpp
- Source/Engine/Graphics/Graphics.h
- Source/Engine/Graphics/PostProcessSettings.cpp
- Source/Engine/Graphics/PostProcessSettings.h
- Source/Engine/Renderer/GI/DynamicDiffuseGlobalIllumination.cpp
- Source/Engine/Renderer/GI/DynamicDiffuseGlobalIllumination.h
- Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp
- Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.h
- Source/Shaders/GI/DDGI.hlsl
- Source/Shaders/GI/DDGI.shader
- Source/Shaders/GI/GlobalSurfaceAtlas.hlsl
- Source/Shaders/GI/GlobalSurfaceAtlas.shader

</details>



## Purpose and Scope

The Global Illumination (GI) System provides real-time indirect lighting for dynamic scenes through a software ray-tracing approach. It consists of three interconnected subsystems that work together to compute diffuse global illumination:

1.  **Global SDF** - Voxelizes scene geometry into a 3D signed distance field for fast ray-tracing via `GlobalSignDistanceFieldPass`.
2.  **Global Surface Atlas** - Captures surface material properties and lighting into a 2D texture atlas via `GlobalSurfaceAtlasPass` and `GlobalSurfaceAtlasCustomBuffer`.
3.  **DDGI** - Computes indirect lighting using probe-based irradiance sampling via `DynamicDiffuseGlobalIlluminationPass` and `DDGICustomBuffer`.

The system is designed to work on hardware without native ray-tracing support by leveraging GPU compute shaders for distance field traversal and surface sampling.

Sources: [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:30-30](), [Source/Engine/Renderer/GI/DynamicDiffuseGlobalIllumination.cpp:30-30](), [Source/Engine/Renderer/GI/DynamicDiffuseGlobalIllumination.h:12-38]()

---

## System Architecture Overview

The following diagram illustrates the data flow between the primary C++ pass classes and their corresponding GPU resources, bridging natural language concepts to concrete code entities.

```mermaid
graph TB
    subgraph "Scene Actors Code Space"
        Actor["Actor::Draw()"]
        StaticModel["StaticModel"]
    end
    
    subgraph "Global SDF Pass Code Space"
        SDFPass["GlobalSignDistanceFieldPass"]
    end
    
    subgraph "Global Surface Atlas Code Space"
        AtlasPass["GlobalSurfaceAtlasPass"]
        AtlasBuffer["GlobalSurfaceAtlasCustomBuffer"]
        TileSystem["RectPackNode<uint16>"]
    end
    
    subgraph "DDGI Pass Code Space"
        DDGIPass["DynamicDiffuseGlobalIlluminationPass"]
        DDGIBuffer["DDGICustomBuffer"]
        ProbesData["ProbesData Texture"]
        ProbesIrradiance["ProbesIrradiance Texture"]
        ProbesDistance["ProbesDistance Texture"]
    end
    
    subgraph "Graphics / Settings Space"
        GraphicsClass["Graphics::GI"]
        GraphicsSettings["GraphicsSettings"]
    end
    
    Actor -->|"DrawPass::GlobalSDF"| SDFPass
    Actor -->|"DrawPass::GlobalSurfaceAtlas"| AtlasPass
    
    AtlasPass --> AtlasBuffer
    AtlasBuffer --> TileSystem
    
    SDFPass -->|"GlobalSDFData"| DDGIPass
    AtlasBuffer -->|"AtlasLighting"| DDGIPass
    
    DDGIPass --> DDGIBuffer
    DDGIBuffer --> ProbesData
    DDGIBuffer --> ProbesIrradiance
    DDGIBuffer --> ProbesDistance
    
    GraphicsSettings --> GraphicsClass
    GraphicsClass --> DDGIPass
```

**System Flow:**
1. Scene actors rasterize their geometry into both Global SDF and Global Surface Atlas during early draw passes.
2. Global SDF provides distance field data for ray-tracing (`GlobalSDFData`).
3. Global Surface Atlas provides surface lighting at hit locations (`GlobalSurfaceAtlasCustomBuffer`).
4. DDGI traces rays from probes using SDF and samples lighting from the atlas (`DynamicDiffuseGlobalIlluminationPass`).
5. Final lighting composites probe irradiance into the scene (`DDGICustomBuffer`).

Sources: [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:139-188](), [Source/Engine/Renderer/GI/DynamicDiffuseGlobalIllumination.cpp:91-149](), [Source/Engine/Graphics/Graphics.h:148-156]()

---

## Global SDF (Signed Distance Field)

### Overview

The Global SDF system rasterizes scene geometry into cascading 3D volume textures that store the signed distance to the nearest surface. This enables fast software ray-tracing without requiring hardware ray-tracing support.

### Architecture

The system uses a chunk-based invalidation and rasterization approach to handle dynamic objects efficiently.

```mermaid
graph TB
    subgraph "Code Entity Space: SDF Passes"
        CollectDrawCalls["GlobalSignDistanceFieldPass::OnCollectDrawCalls"]
        StartDrawing["GlobalSignDistanceFieldCustomBuffer::StartDrawing"]
        DrawCascadeJob["DrawCascadeJob()"]
    end
    
    subgraph "GPU Compute Shaders"
        ClearChunk["CS_ClearChunk"]
        RasterizeModel["CS_RasterizeModel"]
        RasterizeHeightfield["CS_RasterizeHeightfield"]
        GenerateMip["CS_GenerateMip"]
    end
    
    subgraph "GPU Buffers and Textures"
        ObjectsBuffer["DynamicTypedBuffer ObjectsBuffer"]
        Texture["GPUTexture 3D R8_SNorm"]
        TextureMip["GPUTexture Mip 3D R8_SNorm"]
    end
    
    CollectDrawCalls --> StartDrawing
    StartDrawing --> DrawCascadeJob
    DrawCascadeJob --> ObjectsBuffer
    
    ObjectsBuffer --> ClearChunk
    ObjectsBuffer --> RasterizeModel
    ObjectsBuffer --> RasterizeHeightfield
    
    ClearChunk --> Texture
    RasterizeModel --> Texture
    RasterizeHeightfield --> Texture
    Texture --> GenerateMip
    GenerateMip --> TextureMip
```

**Key Classes:**
- `GlobalSignDistanceFieldPass`: Main rendering pass orchestrator.
- `GlobalSignDistanceFieldCustomBuffer`: Per-view cascade state and texture storage.

Sources: [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:30-31](), [Source/Engine/Graphics/GraphicsSettings.h:141-155]()

### Cascade System

The Global SDF uses multiple cascades at different resolutions to balance quality and coverage:

| Property | Description | Configuration |
| :--- | :--- | :--- |
| **Cascade Count** | 2-4 cascades based on quality setting | `GraphicsSettings::GlobalSDFQuality` [Source/Engine/Core/Config/GraphicsSettings.h:155-155]() |
| **Voxel Format** | R8_SNorm (signed normalized) | `GLOBAL_SDF_FORMAT` [Source/Shaders/GI/GlobalSurfaceAtlas.shader:114-115]() |

Sources: [Source/Engine/Core/Config/GraphicsSettings.h:141-155](), [Source/Shaders/GI/GlobalSurfaceAtlas.shader:114-115]()

### Rasterization Process

Actors contribute to the Global SDF by implementing drawing during `DrawPass::GlobalSDF`.

**GPU Compute Shaders:**
The rasterization executes on GPU using compute shaders:
- `CS_RasterizeModel`: Samples model SDF and writes to Global SDF.
- `CS_RasterizeHeightfield`: Rasterizes terrain heightfields.
- `CS_GenerateMip`: Generates lower-resolution mip for faster tracing.

Sources: [Source/Shaders/GI/GlobalSurfaceAtlas.shader:114-116]()

### Ray-Tracing API

The Global SDF provides HLSL functions for ray-tracing within the `GlobalSignDistanceField.hlsl` header.

| Function | Purpose |
| :--- | :--- |
| `SampleGlobalSDF` | Samples distance at world position [Source/Shaders/GI/GlobalSurfaceAtlas.shader:114-115]() |
| `RayTraceGlobalSDF` | Traces a ray through SDF cascades [Source/Shaders/GI/GlobalSurfaceAtlas.shader:194-196]() |

Sources: [Source/Shaders/GI/GlobalSurfaceAtlas.shader:114-116], [Source/Shaders/GI/GlobalSurfaceAtlas.shader:194-196]()

---

## Global Surface Atlas

### Overview

The Global Surface Atlas captures surface material properties and lighting into a single 2D texture atlas. Each object is rendered from multiple orthographic viewpoints into "tiles" within the atlas managed by `GlobalSurfaceAtlasCustomBuffer`.

### Architecture

```mermaid
graph TB
    subgraph "C++ Engine Space"
        AtlasPass["GlobalSurfaceAtlasPass"]
        AtlasBuffer["GlobalSurfaceAtlasCustomBuffer"]
        TileNode["GlobalSurfaceAtlasTile : RectPackNode"]
        AtlasObject["GlobalSurfaceAtlasObject"]
    end
    
    subgraph "Shaders Space"
        PSClear["PS_Clear"]
        PSLighting["PS_Lighting"]
        AtlasShader["GlobalSurfaceAtlas.shader"]
    end
    
    subgraph "GPU Targets"
        AtlasDepth["AtlasDepth"]
        AtlasGBuffer["AtlasGBuffer0 / AtlasGBuffer1"]
        AtlasLighting["AtlasLighting"]
    end
    
    AtlasPass --> AtlasBuffer
    AtlasBuffer --> AtlasObject
    AtlasObject --> TileNode
    
    AtlasBuffer --> AtlasDepth
    AtlasBuffer --> AtlasGBuffer
    AtlasBuffer --> AtlasLighting
    
    AtlasShader --> PSClear
    AtlasShader --> PSLighting
    PSLighting --> AtlasLighting
```

**Key Classes:**
- `GlobalSurfaceAtlasPass`: Orchestrates the atlas rendering and culling [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:3-3]().
- `GlobalSurfaceAtlasCustomBuffer`: Manages the atlas textures and tile allocations [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:169-188]().
- `GlobalSurfaceAtlasObject`: Represents a scene actor in the atlas with up to 6 tiles [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:121-142]().

Sources: [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:3-5](), [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:121-188]()

### Tile System

Tiles are allocated from a 2D atlas using a rectangle packing algorithm (`RectPackNode`).
- **Min Tile Size**: 8 pixels (`GLOBAL_SURFACE_ATLAS_TILE_SIZE_MIN`) [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:40-40]().
- **Max Tile Size**: 192 pixels (`GLOBAL_SURFACE_ATLAS_TILE_SIZE_MAX`) [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:41-41]().
- **Padding**: 1 pixel (`GLOBAL_SURFACE_ATLAS_TILE_PADDING`) to prevent bleeding [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:39-39]().

Sources: [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:38-41](), [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:97-113]()

### Culling System

The atlas uses spatial chunking for efficient sampling.
- **Resolution Chunks**: `GLOBAL_SURFACE_ATLAS_CHUNKS_RESOLUTION` [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:35-35]().
- **Compute Shader**: Performs GPU-side culling of objects into these chunks.

Sources: [Source/Engine/Renderer/GI/GlobalSurfaceAtlasPass.cpp:35-36]()

---

## DDGI (Dynamic Diffuse Global Illumination)

### Overview

DDGI provides real-time indirect lighting using a grid of light probes. Each probe traces rays using the Global SDF and samples lighting from the Global Surface Atlas via `DynamicDiffuseGlobalIlluminationPass`.

### Architecture

```mermaid
graph TB
    subgraph "C++ Execution Space"
        DDGIPass["DynamicDiffuseGlobalIlluminationPass"]
        DDGIBuffer["DDGICustomBuffer"]
    end
    
    subgraph "Compute Shaders Space"
        CSClassify["CS_Classify"]
        CSTraceRays["CS_TraceRays"]
        CSUpdateIrradiance["CS_UpdateProbesIrradiance"]
        CSUpdateDistance["CS_UpdateProbesDistance"]
    end
    
    subgraph "GPU Textures"
        ProbesTrace["ProbesTrace"]
        ProbesData["ProbesData"]
        ProbesIrradiance["ProbesIrradiance"]
        ProbesDistance["ProbesDistance"]
    end
    
    DDGIPass --> DDGIBuffer
    DDGIBuffer --> ProbesData
    DDGIBuffer --> ProbesIrradiance
    DDGIBuffer --> ProbesDistance
    
    CSClassify --> ProbesData
    CSTraceRays --> ProbesTrace
    ProbesTrace --> CSUpdateIrradiance
    ProbesTrace --> CSUpdateDistance
    
    CSUpdateIrradiance --> ProbesIrradiance
    CSUpdateDistance --> ProbesDistance
```

**Key Classes:**
- `DynamicDiffuseGlobalIlluminationPass`: Manages probe grid updates, ray tracing, and blending [Source/Engine/Renderer/GI/DynamicDiffuseGlobalIllumination.h:12-112]().
- `DDGICustomBuffer`: Stores probe textures (`ProbesIrradiance`, `ProbesDistance`, `ProbesData`) [Source/Engine/Renderer/GI/DynamicDiffuseGlobalIllumination.cpp:91-149]().

Sources: [Source/Engine/Renderer/GI/DynamicDiffuseGlobalIllumination.h:12-112](), [Source/Engine/Renderer/GI/DynamicDiffuseGlobalIllumination.cpp:91-149]()

### Probe Grid Configuration

DDGI uses a cascaded approach to cover large areas.
- **Probe Resolutions**: Irradiance (`6x6`) [Source/Shaders/GI/DDGI.hlsl:21-21](), Distance (`14x14`) [Source/Shaders/GI/DDGI.hlsl:23-23]().
- **Ray Limits**: Maximum 256 rays per probe (`DDGI_TRACE_RAYS_LIMIT`) [Source/Shaders/GI/DDGI.shader:28-28]().
- **Probe States**: Inactive (0), Activated (1), Active (2) [Source/Shaders/GI/DDGI.hlsl:16-18]().

Sources: [Source/Shaders/GI/DDGI.hlsl:16-23](), [Source/Shaders/GI/DDGI.shader:28-28]()

### Probe Relocation and Classification

The `CS_Classify` shader handles probe lifecycle and movement.
- **Relocation**: Probes move away from geometry using Global SDF to avoid being inside walls.
- **Classification**: Probes are activated/deactivated based on their distance to geometry and visibility.

Sources: [Source/Shaders/GI/DDGI.shader:114-148]()

### Sampling API

Indirect lighting is sampled in shaders using the `SampleDDGIIrradiance` function, which performs trilinear interpolation between probes and visibility testing.

```hlsl
float3 SampleDDGIIrradiance(DDGIData data, Texture2D<snorm float4> probesData, Texture2D<float4> probesDistance, Texture2D<float4> probesIrradiance, float3 worldPosition, float3 worldNormal)
```
[Source/Shaders/GI/DDGI.hlsl:255-350]()

Sources: [Source/Shaders/GI/DDGI.hlsl:255-350]()

---

# Page: GPU Device and Graphics API Backends

# GPU Device and Graphics API Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Core/ScopeExit.h
- Source/Engine/Engine/Globals.cpp
- Source/Engine/Engine/Globals.h
- Source/Engine/Graphics/GPUBuffer.cpp
- Source/Engine/Graphics/GPUBuffer.h
- Source/Engine/Graphics/GPUBufferDescription.h
- Source/Engine/Graphics/GPUContext.h
- Source/Engine/Graphics/GPUDevice.cpp
- Source/Engine/Graphics/GPUDevice.h
- Source/Engine/Graphics/GPUResource.h
- Source/Engine/Graphics/GPUSwapChain.cpp
- Source/Engine/Graphics/GPUSwapChain.h
- Source/Engine/Graphics/GPUTimerQuery.h
- Source/Engine/Graphics/Models/BlendShape.h
- Source/Engine/Graphics/Models/MeshDeformation.cpp
- Source/Engine/Graphics/Models/MeshDeformation.h
- Source/Engine/Graphics/PixelFormat.h
- Source/Engine/Graphics/PixelFormatExtensions.cpp
- Source/Engine/Graphics/PixelFormatExtensions.h
- Source/Engine/Graphics/RenderTools.cpp
- Source/Engine/Graphics/RenderTools.h
- Source/Engine/Graphics/Shaders/VertexElement.h
- Source/Engine/Graphics/Textures/GPUTexture.cpp
- Source/Engine/Graphics/Textures/GPUTexture.h
- Source/Engine/Graphics/Textures/GPUTextureDescription.cs
- Source/Engine/Graphics/Textures/GPUTextureDescription.h
- Source/Engine/Graphics/Textures/TextureBase.cs
- Source/Engine/GraphicsDevice/DirectX/DX11/GPUBufferDX11.cpp
- Source/Engine/GraphicsDevice/DirectX/DX11/GPUContextDX11.cpp
- Source/Engine/GraphicsDevice/DirectX/DX11/GPUContextDX11.h
- Source/Engine/GraphicsDevice/DirectX/DX11/GPUDeviceDX11.cpp
- Source/Engine/GraphicsDevice/DirectX/DX11/GPUDeviceDX11.h
- Source/Engine/GraphicsDevice/DirectX/DX11/GPUTextureDX11.cpp
- Source/Engine/GraphicsDevice/DirectX/DX11/GPUTextureDX11.h
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUBufferDX12.cpp
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUContextDX12.cpp
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUContextDX12.h
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUDeviceDX12.cpp
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUDeviceDX12.h
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUPipelineStateDX12.h
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUTextureDX12.cpp
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUTextureDX12.h
- Source/Engine/GraphicsDevice/DirectX/DX12/QueryHeapDX12.cpp
- Source/Engine/GraphicsDevice/DirectX/DX12/QueryHeapDX12.h
- Source/Engine/GraphicsDevice/DirectX/DX12/ResourceOwnerDX12.h
- Source/Engine/GraphicsDevice/DirectX/DX12/Types.h
- Source/Engine/GraphicsDevice/DirectX/RenderToolsDX.cpp
- Source/Engine/GraphicsDevice/Null/GPUContextNull.h
- Source/Engine/GraphicsDevice/Null/GPUTextureNull.h
- Source/Engine/GraphicsDevice/Vulkan/CmdBufferVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/CmdBufferVulkan.h
- Source/Engine/GraphicsDevice/Vulkan/Config.h
- Source/Engine/GraphicsDevice/Vulkan/DescriptorSetVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/DescriptorSetVulkan.h
- Source/Engine/GraphicsDevice/Vulkan/GPUBufferVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/GPUBufferVulkan.h
- Source/Engine/GraphicsDevice/Vulkan/GPUContextVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/GPUContextVulkan.h
- Source/Engine/GraphicsDevice/Vulkan/GPUDeviceVulkan.Layers.cpp
- Source/Engine/GraphicsDevice/Vulkan/GPUDeviceVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/GPUDeviceVulkan.h
- Source/Engine/GraphicsDevice/Vulkan/GPUPipelineStateVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/GPUPipelineStateVulkan.h
- Source/Engine/GraphicsDevice/Vulkan/GPUSwapChainVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/GPUSwapChainVulkan.h
- Source/Engine/GraphicsDevice/Vulkan/GPUTextureVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/GPUTextureVulkan.h
- Source/Engine/GraphicsDevice/Vulkan/GPUTimerQueryVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/GPUTimerQueryVulkan.h
- Source/Engine/GraphicsDevice/Vulkan/IncludeVulkanHeaders.h
- Source/Engine/GraphicsDevice/Vulkan/Linux/LinuxVulkanPlatform.h
- Source/Engine/GraphicsDevice/Vulkan/QueueVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/RenderToolsVulkan.cpp
- Source/Engine/GraphicsDevice/Vulkan/RenderToolsVulkan.h
- Source/Engine/GraphicsDevice/WebGPU/GPUBufferWebGPU.cpp
- Source/Engine/GraphicsDevice/WebGPU/GPUContextWebGPU.cpp
- Source/Engine/GraphicsDevice/WebGPU/GPUContextWebGPU.h
- Source/Engine/GraphicsDevice/WebGPU/GPUDeviceWebGPU.cpp
- Source/Engine/GraphicsDevice/WebGPU/GPUDeviceWebGPU.h
- Source/Engine/GraphicsDevice/WebGPU/GPUPipelineStateWebGPU.cpp
- Source/Engine/GraphicsDevice/WebGPU/GPUPipelineStateWebGPU.h
- Source/Engine/GraphicsDevice/WebGPU/GPUShaderProgramWebGPU.h
- Source/Engine/GraphicsDevice/WebGPU/GPUShaderWebGPU.cpp
- Source/Engine/GraphicsDevice/WebGPU/GPUShaderWebGPU.h
- Source/Engine/GraphicsDevice/WebGPU/GPUSwapChainWebGPU.cpp
- Source/Engine/GraphicsDevice/WebGPU/GPUTextureWebGPU.cpp
- Source/Engine/GraphicsDevice/WebGPU/GPUTextureWebGPU.h
- Source/Engine/ShadersCompilation/Config.h
- Source/Engine/ShadersCompilation/DirectX/ShaderCompilerD3D.cpp
- Source/Engine/ShadersCompilation/DirectX/ShaderCompilerDX.cpp
- Source/Engine/ShadersCompilation/DirectX/ShaderCompilerDX.h
- Source/Engine/ShadersCompilation/ShaderCompiler.cpp
- Source/Engine/ShadersCompilation/ShaderCompiler.h
- Source/Engine/ShadersCompilation/ShadersCompilation.cpp
- Source/Engine/ShadersCompilation/ShadersCompilation.h
- Source/Engine/Tests/TestMain.cpp
- Source/Engine/Tests/TestModelTool.cpp
- Source/Engine/Tests/TestShaderSourceSync.cpp
- Source/Engine/Tests/Tests.Build.cs
- Source/Engine/Threading/Threading.h
- Source/FlaxTests.Build.cs

</details>



The GPU Device and Graphics API Backends form the foundational layer of the Flax Engine rendering architecture. This system provides a high-level, cross-platform abstraction (`GPUDevice`) over modern graphics APIs, allowing the engine to record commands via a unified interface (`GPUContext`) while executing on specific hardware backends like DirectX 11, DirectX 12, Vulkan, and WebGPU [Source/Engine/Graphics/GPUDevice.h:38-40](), [Source/Engine/Graphics/GPUContext.h:134-135]().

---

### System Architecture

The architecture is split into a hardware-agnostic interface and platform-specific implementations. The `GPUDevice` acts as a factory for GPU resources (textures, buffers, shaders) and manages the lifecycle of the primary rendering context.

#### Core Graphics Entities
- **GPUDevice**: The singleton interface representing the physical or virtual GPU. It handles device initialization, resource creation, and adapter management [Source/Engine/Graphics/GPUDevice.h:38-40]().
- **GPUContext**: A command recorder that translates high-level engine commands (e.g., `Draw`, `Dispatch`, `Clear`) into API-specific command buffers [Source/Engine/Graphics/GPUContext.h:134-135]().
- **GPUPipelineState**: Encapsulates the entire state of the graphics pipeline, including shaders (VS, PS, GS, HS, DS), blending modes, depth-stencil tests, and rasterizer state [Source/Engine/Graphics/GPUDevice.cpp:67-80]().
- **GPUSwapChain**: Manages the backbuffers and presentation to a window or display [Source/Engine/GraphicsDevice/Vulkan/GPUSwapChainVulkan.cpp:50-61]().

#### Graphics Code Entity Map
The following diagram bridges the engine's conceptual rendering systems with their corresponding C++ implementations.

Title: "Graphics Abstraction Layer to Backend Mapping"
```mermaid
graph TD
    subgraph "Engine Abstraction"
        A["GPUDevice"] --> B["GPUContext"]
        A --> C["GPUPipelineState"]
        A --> D["GPUResource"]
    end

    subgraph "DirectX 12 Backend"
        DX12_D["GPUDeviceDX12"] -.-> DX12_C["GPUContextDX12"]
        DX12_D -.-> DX12_P["RootSignatureDX12"]
        DX12_C --> DX12_Cmd["ID3D12GraphicsCommandList"]
    end

    subgraph "Vulkan Backend"
        VK_D["GPUDeviceVulkan"] -.-> VK_C["GPUContextVulkan"]
        VK_D -.-> VK_P["FramebufferVulkan"]
        VK_C --> VK_Cmd["CmdBufferManagerVulkan"]
    end

    subgraph "WebGPU Backend"
        W_D["GPUDeviceWebGPU"] -.-> W_C["GPUContextWebGPU"]
        W_P["GPUPipelineStateWebGPU"]
    end

    A -- "Inherited By" --> DX12_D
    A -- "Inherited By" --> VK_D
    A -- "Inherited By" --> W_D
```
Sources: [Source/Engine/Graphics/GPUDevice.h:38-40](), [Source/Engine/GraphicsDevice/DirectX/DX12/GPUDeviceDX12.h:5-17](), [Source/Engine/GraphicsDevice/Vulkan/GPUDeviceVulkan.h:7-25](), [Source/Engine/GraphicsDevice/WebGPU/GPUDeviceWebGPU.h:15-30]()

---

### GPU Context and Command Recording

The `GPUContext` is the primary interface for recording rendering commands. It abstracts away the complexities of API-specific command buffers, resource barriers, and state tracking [Source/Engine/Graphics/GPUContext.h:132-135]().

#### Key Functions
- `Clear(GPUTextureView* rt, const Color& color)`: Clears a render target view [Source/Engine/Graphics/GPUContext.h:210-213]().
- `ClearDepth(GPUTextureView* depthBuffer, float depthValue, uint8 stencilValue)`: Clears depth and stencil buffers [Source/Engine/Graphics/GPUContext.h:216-221]().
- `ClearUA(GPUBuffer* buf, const Float4& value)`: Clears an unordered access buffer [Source/Engine/Graphics/GPUContext.h:224-228]().

#### Data Flow: Command Recording to Execution
The engine records commands into a `GPUContext`, which are then translated by the backend into native API structures.

Title: "Command Submission Pipeline"
```mermaid
sequenceDiagram
    participant R as Renderer (SceneRendering)
    participant C as GPUContext (Abstract)
    participant B as Backend (GPUContextDX12 / GPUContextVulkan)
    participant G as GPU Hardware

    R->>C: SetPipelineState(GPUPipelineState)
    C->>B: Update State Tracking & Bindings
    R->>C: DrawIndexed(IndicesCount)
    B->>B: Record Native Command (vkCmdDrawIndexed / DrawIndexedInstanced)
    R->>C: FrameEnd()
    C->>B: FlushBarriers()
    B->>G: Execute Command Queue (ExecuteCommandLists / vkQueueSubmit)
```
Sources: [Source/Engine/Graphics/GPUContext.h:134-168](), [Source/Engine/GraphicsDevice/Vulkan/GPUContextVulkan.cpp:79-100](), [Source/Engine/GraphicsDevice/DirectX/DX12/GPUContextDX12.cpp:49-88]()

---

### Graphics API Backends

#### DirectX 11 (Legacy/Stable)
The DX11 backend uses `ID3D11DeviceContext` for immediate command execution. It is used primarily for compatibility with older hardware.
- **Implementation**: `GPUDeviceDX11` manages the `ID3D11Device` and adapter feature levels [Source/Engine/GraphicsDevice/DirectX/DX11/GPUDeviceDX11.cpp:91-105]().
- **Context**: `GPUContextDX11` handles state binding (VS, PS, GS, HS, DS) and sampler management [Source/Engine/GraphicsDevice/DirectX/DX11/GPUContextDX11.cpp:52-81]().
- **Vertex Layouts**: Maps `VertexElement` structures to `D3D11_INPUT_ELEMENT_DESC` [Source/Engine/GraphicsDevice/DirectX/DX11/GPUDeviceDX11.cpp:199-215]().

#### DirectX 12 (High Performance)
A modern, low-overhead backend for Windows and Xbox.
- **Resource Barriers**: Uses `D3D12_RESOURCE_BARRIER` to manage resource transitions manually via `GetResourceState` [Source/Engine/GraphicsDevice/DirectX/DX12/GPUContextDX12.cpp:49-88]().
- **Root Signatures**: Defined in `RootSignatureDX12`, managing the mapping between shader registers and descriptor tables for SRVs, UAVs, and CBs [Source/Engine/GraphicsDevice/DirectX/DX12/GPUDeviceDX12.cpp:79-112]().
- **Command Queues**: Uses `CommandQueueDX12` to manage multiple command lists and synchronization via fences [Source/Engine/GraphicsDevice/DirectX/DX12/GPUDeviceDX12.cpp:17-30]().

#### Vulkan (Cross-Platform)
The primary backend for Linux, Android, and Windows (alternative).
- **Command Buffers**: Managed by `CmdBufferManagerVulkan` and `CmdBufferVulkan` [Source/Engine/GraphicsDevice/Vulkan/GPUContextVulkan.cpp:95-100]().
- **Memory Management**: Uses Vulkan Memory Allocator (VMA) for efficient buffer and image allocations [Source/Engine/GraphicsDevice/Vulkan/GPUDeviceVulkan.cpp:6-15]().
- **Pipeline Barriers**: Implemented via `PipelineBarrierVulkan` to handle image layout transitions [Source/Engine/GraphicsDevice/Vulkan/GPUContextVulkan.cpp:79-93]().
- **Descriptor Sets**: Dynamically managed via `DescriptorSetVulkan` and pool managers [Source/Engine/GraphicsDevice/Vulkan/GPUDeviceVulkan.h:9-30]().
- **Swapchain**: Manages backbuffer acquisition and presentation semaphores in `GPUSwapChainVulkan` [Source/Engine/GraphicsDevice/Vulkan/GPUSwapChainVulkan.cpp:19-28]().

#### WebGPU (Web/Future)
Enables Flax Engine to run in browsers via Emscripten.
- **Implementation**: `GPUDeviceWebGPU` wraps the WGPU native/browser API [Source/Engine/GraphicsDevice/WebGPU/GPUDeviceWebGPU.h:15-30]().

Sources: [Source/Engine/GraphicsDevice/DirectX/DX11/GPUDeviceDX11.cpp:91-105](), [Source/Engine/GraphicsDevice/DirectX/DX12/GPUDeviceDX12.cpp:79-112](), [Source/Engine/GraphicsDevice/Vulkan/GPUDeviceVulkan.cpp:6-15](), [Source/Engine/GraphicsDevice/WebGPU/GPUDeviceWebGPU.h:15-30]()

---

### Resource Management

#### Textures and Buffers
Resources are described using `GPUTextureDescription` and `GPUBufferDescription`. Backends implement these by creating API-specific handles (e.g., `VkImage` in Vulkan or `ID3D12Resource` in DX12).

| Feature | Vulkan Entity | DX12 Entity | DX11 Entity |
| :--- | :--- | :--- | :--- |
| **Texture** | `GPUTextureVulkan` | `GPUTextureDX12` | `GPUTextureDX11` |
| **Buffer** | `GPUBufferVulkan` | `GPUBufferDX12` | `GPUBufferDX11` |
| **Vertex Layout** | `GPUVertexLayoutVulkan` | `GPUVertexLayoutDX12` | `GPUVertexLayoutDX11` |
| **Sampler** | `GPUSamplerVulkan` | `GPUSamplerDX12` | `GPUSamplerDX11` |

Sources: [Source/Engine/GraphicsDevice/Vulkan/GPUDeviceVulkan.h:17-25](), [Source/Engine/GraphicsDevice/DirectX/DX12/GPUDeviceDX12.cpp:6-17](), [Source/Engine/GraphicsDevice/DirectX/DX11/GPUDeviceDX11.cpp:5-14]()

#### Pipeline State Objects (PSO)
The `GPUPipelineState` tracks shader usage and estimates performance complexity [Source/Engine/Graphics/GPUDevice.cpp:111-156](). Backends translate this into native pipeline states and descriptor mappings.

#### Vertex Layouts
The engine defines vertex structures using `VertexElement`. Backends translate these into API-specific input descriptions such as `D3D12_INPUT_ELEMENT_DESC` or `D3D11_INPUT_ELEMENT_DESC` [Source/Engine/GraphicsDevice/DirectX/DX12/GPUDeviceDX12.cpp:61-77](), [Source/Engine/GraphicsDevice/DirectX/DX11/GPUDeviceDX11.cpp:199-215]().

#### Shaders
Shaders are compiled into intermediate formats (DXIL for DX12, SPIR-V for Vulkan). The `GPUShaderProgram` classes handle the binding of constant buffers (CB), shader resources (SR), and unordered access (UA) views [Source/Engine/Graphics/GPUDevice.cpp:111-136]().

Sources: [Source/Engine/Graphics/GPUDevice.cpp:111-156](), [Source/Engine/GraphicsDevice/DirectX/DX12/GPUDeviceDX12.cpp:61-77](), [Source/Engine/GraphicsDevice/DirectX/DX11/GPUDeviceDX11.cpp:199-215]()

---

# Page: Material System

# Material System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/MaterialTemplates/Deformable.shader
- Content/Editor/MaterialTemplates/Features/ForwardShading.hlsl
- Content/Editor/MaterialTemplates/GUI.shader
- Content/Editor/MaterialTemplates/Particle.shader
- Content/Editor/MaterialTemplates/PostProcess.shader
- Content/Editor/MaterialTemplates/Surface.shader
- Content/Editor/MaterialTemplates/Terrain.shader
- Content/Editor/MaterialTemplates/VolumeParticle.shader
- Source/Editor/Surface/Archetypes/Constants.cs
- Source/Editor/Surface/Archetypes/Textures.cs
- Source/Editor/Surface/NodeElementArchetype.cs
- Source/Editor/Windows/Assets/AnimationGraphWindow.cs
- Source/Editor/Windows/Assets/MaterialWindow.cs
- Source/Editor/Windows/Assets/ParticleEmitterWindow.cs
- Source/Engine/Animations/Animations.cpp
- Source/Engine/Animations/Animations.h
- Source/Engine/Content/Assets/AnimationGraph.cpp
- Source/Engine/Content/Assets/AnimationGraph.h
- Source/Engine/Content/Assets/AnimationGraphFunction.cpp
- Source/Engine/Content/Assets/AnimationGraphFunction.h
- Source/Engine/Content/Assets/Material.cpp
- Source/Engine/Content/Assets/Material.h
- Source/Engine/Content/Assets/MaterialInstance.cpp
- Source/Engine/Content/Assets/MaterialInstance.h
- Source/Engine/Content/Assets/RawDataAsset.cpp
- Source/Engine/Content/Assets/RawDataAsset.h
- Source/Engine/Graphics/Materials/DecalMaterialShader.cpp
- Source/Engine/Graphics/Materials/DeferredMaterialShader.cpp
- Source/Engine/Graphics/Materials/DeformableMaterialShader.cpp
- Source/Engine/Graphics/Materials/ForwardMaterialShader.cpp
- Source/Engine/Graphics/Materials/GUIMaterialShader.cpp
- Source/Engine/Graphics/Materials/IMaterial.h
- Source/Engine/Graphics/Materials/MaterialInfo.h
- Source/Engine/Graphics/Materials/MaterialParams.cpp
- Source/Engine/Graphics/Materials/MaterialParams.h
- Source/Engine/Graphics/Materials/MaterialShader.cpp
- Source/Engine/Graphics/Materials/MaterialShader.h
- Source/Engine/Graphics/Materials/MaterialShaderFeatures.cpp
- Source/Engine/Graphics/Materials/MaterialShaderFeatures.h
- Source/Engine/Graphics/Materials/ParticleMaterialShader.cpp
- Source/Engine/Graphics/Materials/PostFxMaterialShader.cpp
- Source/Engine/Graphics/Materials/TerrainMaterialShader.cpp
- Source/Engine/Graphics/Materials/VolumeParticleMaterialShader.cpp
- Source/Engine/Level/Scene/SceneCSGData.cpp
- Source/Engine/Navigation/NavMeshData.cpp
- Source/Engine/Navigation/NavMeshData.h
- Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.Particles.cpp
- Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.Textures.cpp
- Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.cpp
- Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.h
- Source/Engine/Particles/ParticleEmitter.cpp
- Source/Engine/Particles/ParticleEmitter.h
- Source/Engine/Particles/ParticleEmitterFunction.cpp
- Source/Engine/Particles/ParticlesData.cpp
- Source/Engine/Particles/ParticlesData.h
- Source/Engine/Renderer/Utils/BitonicSort.cpp
- Source/Engine/Renderer/Utils/BitonicSort.h
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Parameters.cpp
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Textures.cpp
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.cpp
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.h
- Source/Engine/Visject/ShaderGraphUtilities.cpp
- Source/Shaders/MaterialCommon.hlsl

</details>



The Material System in Flax Engine is responsible for defining how surfaces, post-processing effects, UI elements, and particles are rendered. It encompasses the complete asset pipeline for materials, including their visual graph definition (`MaterialGraph`), parameter management (`MaterialParams`), runtime overrides (`MaterialInstance`), compiled shaders (`MaterialShader`), HLSL templates, and the code generator (`MaterialGenerator`).

---

## Material Asset Pipeline Overview

The material asset pipeline bridges the visual node-based editor with low-level GPU pipeline states and compiled shader execution. 

The pipeline proceeds through the following phases:
1. **Visject Editing**: A designer creates or modifies a material inside `MaterialWindow.cs` using the Visject surface editor.
2. **Code Generation**: When the asset is saved or compiled, `MaterialGenerator::Generate()` translates the node graph into HLSL shader text and packs parameter metadata [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.cpp:152-179]().
3. **Shader Compilation**: The engine passes the generated HLSL source to the shader compiler subsystem to produce platform-specific bytecode (`GPUShader`).
4. **Asset Loading**: `Material::load()` evaluates the graph version (`MATERIAL_GRAPH_VERSION`), loads chunks, and instantiates the appropriate `MaterialShader` implementation [Source/Engine/Content/Assets/Material.cpp:170-212]().
5. **Runtime Binding & Execution**: During rendering, `Material::Bind()` or `MaterialInstance::Bind()` configures the GPU context with constant buffers, texture resource views (SRVs), and PSO states.

### Material Pipeline Architecture

```mermaid
graph TD
    A["MaterialWindow.cs"] -->|Visject Graph| B["MaterialGenerator::Generate()"]
    B -->|HLSL Source & Parameters| C["Shader Compiler Service"]
    C -->|Compiled Shader Cache| D["Material.cpp (Material::load)"]
    D -->|Instantiates| E["MaterialShader.h (MaterialShader)"]
    E -->|Referenced By| F["Material.cpp (Material)"]
    F -->|Overrides via Link| G["MaterialInstance.cpp (MaterialInstance)"]
    G -->|Executes Bind()| H["ForwardMaterialShader.cpp / DeferredMaterialShader.cpp"]
    H -->|GPU Context Configuration| I["Rendered Surface / Mesh"]

    subgraph "Asset Pipeline"
        A
        B
        C
        D
    end

    subgraph "Runtime Subsystem"
        E
        F
        G
        H
        I
    end
```

Sources:
- [Source/Engine/Content/Assets/Material.cpp:170-212]()
- [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.cpp:152-179]()
- [Source/Editor/Windows/Assets/MaterialWindow.cs:1-30]()

---

## MaterialShader Class and Pipeline State Caching

The `MaterialShader` class [Source/Engine/Graphics/Materials/MaterialShader.h:29]() serves as the abstract base for all compiled material shader implementations. It manages the underlying `GPUShader`, material configuration info (`MaterialInfo`), and a per-draw constant buffer (`GPUConstantBuffer *_cb`) [Source/Engine/Graphics/Materials/MaterialShader.h:67-70]().

### Pipeline State Caching
To minimize expensive GPU pipeline state object (PSO) creation overhead, `MaterialShader` embeds a `PipelineStateCache` nested structure [Source/Engine/Graphics/Materials/MaterialShader.h:32-62](). This structure maintains an array of `GPUPipelineState*` pointers indexed by cull modes (`CullMode::Normal`, `CullMode::Inverted`, `CullMode::TwoSided`) and lazily initializes them via `PipelineStateCache::GetPS()` [Source/Engine/Graphics/Materials/MaterialShader.h:47-54]().

```mermaid
classDiagram
    class IMaterial {
        <<interface>>
        +GetDrawModes() DrawPass
        +GetInfo() MaterialInfo
        +GetShader() GPUShader*
        +IsReady() bool
        +Bind(BindParameters& params)
    }
    class MaterialShader {
        #bool _isLoaded
        #DrawPass _drawModes
        #GPUShader* _shader
        #GPUConstantBuffer* _cb
        #Array~byte~ _cbData
        #MaterialInfo _info
        +Create(StringView name, MemoryReadStream& stream, MaterialInfo info) MaterialShader*
        +Unload()
        #Load()* bool
    }
    class ForwardMaterialShader {
        #PipelineStateCache _cache
        #PipelineStateCache _cacheInstanced
        +Bind(BindParameters& params)
        +Load() bool
        +GetDrawModes() DrawPass
    }
    class DeferredMaterialShader {
        #PipelineStateCache _cache
        #PipelineStateCache _cacheInstanced
        #bool _instanced
        +Bind(BindParameters& params)
        +Load() bool
        +CanUseLightmap() bool
    }

    IMaterial <|-- MaterialShader
    MaterialShader <|-- ForwardMaterialShader
    MaterialShader <|-- DeferredMaterialShader
```

Sources:
- [Source/Engine/Graphics/Materials/MaterialShader.h:29-116]()
- [Source/Engine/Graphics/Materials/ForwardMaterialShader.cpp:19-92]()
- [Source/Engine/Graphics/Materials/DeferredMaterialShader.cpp:20-89]()

---

## MaterialParams and MaterialInfo

Parameters exposed in the Visject surface are stored and manipulated via `MaterialParams` [Source/Engine/Graphics/Materials/MaterialParams.h:10]() and individual `MaterialParameter` instances.

### Parameter Binding & Hierarchy
* **Storage**: `MaterialParams` maintains an array of parameter definitions containing types such as `Bool`, `Integer`, `Float`, `Vector2`, `Vector3`, `Vector4`, `Color`, `Texture`, `CubeTexture`, `GPUTexture`, and `SceneTexture` [Source/Engine/Graphics/Materials/MaterialParams.cpp:135-150]().
* **Linking (`MaterialParamsLink`)**: When instances override base parameters, a linked list structure (`MaterialParamsLink`) connects the instance's parameter overrides down to the base material during `Material::Bind()` [Source/Engine/Content/Assets/Material.cpp:113-139]() and `MaterialInstance::Bind()`.

### MaterialInfo Structure
The `MaterialInfo` struct [Source/Engine/Graphics/Materials/MaterialInfo.h:10]() stores static configuration flags established during material generation:
* `Domain`: Specifies whether the material is a surface, post-process, or decal [Source/Engine/Graphics/Materials/MaterialParams.cpp:23-28]().
* `BlendMode`: Defines Opaque, Transparent, Additive, or Multiply blending [Source/Engine/Graphics/Materials/MaterialParams.cpp:24]().
* `ShadingModel`: Controls lighting equations (Lit, Unlit, Subsurface, CustomLit, Foliage, etc.) [Source/Engine/Graphics/Materials/MaterialParams.cpp:25]().
* `UsageFlags` & `FeaturesFlags`: Bitmasks indicating whether a material consumes vertex colors, normal maps, displacement, or requires wireframe and depth-test modifications [Source/Engine/Graphics/Materials/MaterialParams.cpp:41-72]().

Sources:
- [Source/Engine/Graphics/Materials/MaterialParams.h:10-33]()
- [Source/Engine/Graphics/Materials/MaterialParams.cpp:134-150]()
- [Source/Engine/Content/Assets/Material.cpp:109-139]()

---

## MaterialInstance

`MaterialInstance` [Source/Engine/Content/Assets/MaterialInstance.h:10]() is a lightweight content asset inheriting from `MaterialBase` that points to a parent `Material` asset (`_baseMaterial`) and contains overriding parameter values (`Params`) [Source/Engine/Content/Assets/MaterialInstance.h:16-17]().

When rendering an object using a `MaterialInstance`, the engine invokes its `Bind()` method, which sets up a `MaterialParamsLink` chain so that overridden parameters take precedence over base material defaults while falling back to the parent for unassigned properties.

Sources:
- [Source/Engine/Content/Assets/MaterialInstance.h:10-17]()

---

## Specialized Material Shaders

Flax Engine provides specialized pipeline controllers for different rendering contexts:

### ForwardMaterialShader
Handles materials rendered during forward passes (e.g., transparent or volumetric objects). It manages complex forward features like exponential height fog, volumetric fog data, directional shadows, point/spot lights, and screen-space reflections [Source/Engine/Graphics/Materials/ForwardMaterialShader.cpp:31-92]() via `ForwardShadingFeature::Bind` [Source/Engine/Graphics/Materials/MaterialShaderFeatures.cpp:19-134]().

### DeferredMaterialShader
Optimized for opaque deferred rendering. It outputs to GBuffer targets (`PS_GBuffer`), handles static lightmap binding (`LightmapFeature::Bind`), and sets stencil references (`context->SetStencilRef`) for geometry masking and deferred light volume rendering [Source/Engine/Graphics/Materials/DeferredMaterialShader.cpp:31-89]().

### TerrainMaterialShader
Specialized for multi-layered terrain surfaces, handling heightmap scaling, splatmap weight distribution, and chunk LOD transitions.

Sources:
- [Source/Engine/Graphics/Materials/ForwardMaterialShader.cpp:31-92]()
- [Source/Engine/Graphics/Materials/DeferredMaterialShader.cpp:31-89]()
- [Source/Engine/Graphics/Materials/MaterialShaderFeatures.cpp:19-134]()

---

## HLSL Templates and Material Generator

The code generation subsystem relies on master HLSL templates stored under `Content/Editor/MaterialTemplates/` and feature blocks (e.g., `ForwardShading.hlsl`) [Content/Editor/MaterialTemplates/Features/ForwardShading.hlsl:1-47]().

### MaterialGenerator Architecture
`MaterialGenerator` [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.h:14]() translates Visject graph nodes into target HLSL code through the following workflow:
1. **Layer Preparation**: Iterates through material layers and sets up variable scopes [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.cpp:159-180]().
2. **Feature Registration**: Injects requisite shader features (e.g., `LightmapFeature`, `GlobalIlluminationFeature`) depending on active graph nodes and material domain properties [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.cpp:193-226]().
3. **Group Dispatch**: Dispatches graph evaluation to group-specific handlers (Math, Textures, Parameters, Tools, Particles) using delegates stored in `_perGroupProcessCall` [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.cpp:136-145]().
4. **Template Substitution**: Inserts generated definitions, constant buffers, resource views, and pixel/vertex shader functions into placeholders (`@0`, `@1`, `@2`, etc.) defined in `Surface.shader` [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.cpp:18-32]().

```mermaid
graph TD
    A["MaterialGenerator::Generate()"] --> B["Prepare Layers & Context"]
    B --> C["Register Feature Flags (ForwardShadingFeature, LightmapFeature)"]
    C --> D["Evaluate Visject Graph via _perGroupProcessCall"]
    D --> E["MaterialGenerator::sampleTextureRaw() / ProcessGroupTextures()"]
    E --> F["Inject Code into Template Markers (@0, @1, @2...)"]
    F --> G["Emit Complete HLSL Source Code"]

    subgraph "Code Generation Flow"
        A
        B
        C
        D
        E
        F
        G
    end
```

Sources:
- [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.cpp:18-145]()
- [Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Textures.cpp:27-145]()
- [Content/Editor/MaterialTemplates/Features/ForwardShading.hlsl:1-47]()

---

# Page: 2D Rendering and UI Rendering

# 2D Rendering and UI Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Shaders/Editor/Grid.flax
- Content/Shaders/Editor/LightmapUVsDensity.flax
- Content/Shaders/GUI.flax
- Content/Shaders/Quad.flax
- Source/Editor/Gizmo/GridGizmo.cs
- Source/Editor/Windows/Assets/FontWindow.cs
- Source/Engine/Core/Encoding.h
- Source/Engine/Graphics/RenderContext.h
- Source/Engine/Platform/Base/FileBase.cpp
- Source/Engine/Render2D/Font.cpp
- Source/Engine/Render2D/Font.h
- Source/Engine/Render2D/FontAsset.cpp
- Source/Engine/Render2D/FontAsset.h
- Source/Engine/Render2D/FontCharacterEntry.h
- Source/Engine/Render2D/Render2D.cpp
- Source/Engine/Render2D/Render2D.h
- Source/Engine/Render2D/RotatedRectangle.h
- Source/Engine/Renderer/Reflections/ReflectionsPass.cpp
- Source/Shaders/Editor/Grid.shader
- Source/Shaders/GUI.shader
- Source/Shaders/GUICommon.hlsl
- Source/Shaders/Quad.shader

</details>



The 2D rendering system in Flax Engine provides a high-performance layer for drawing user interfaces, fonts, sprites, and geometric shapes. It is utilized by both the in-game UI system and the Flax Editor UI. The system is built around the `Render2D` static class, which manages batching, state transitions, and interaction with the GPU via specialized shaders.

## System Architecture

The 2D rendering pipeline follows a "Begin-Draw-End" pattern. During the `Begin` phase, the system initializes buffers and state. Draw calls (rectangles, text, textures) are batched into a dynamic vertex buffer. The `End` phase flushes these batches to the GPU.

### Key Components and Code Entities

| Entity | Role |
| :--- | :--- |
| `Render2D` | Main entry point for drawing operations and state management. [Source/Engine/Render2D/Render2D.h:29-30]() |
| `Render2DDrawCall` | Internal structure representing a single GPU draw command or state change (e.g., clipping, blur). [Source/Engine/Render2D/Render2D.cpp:94-150]() |
| `Render2DVertex` | Vertex format for 2D geometry, including position, UV, color, and clipping data. [Source/Engine/Render2D/Render2D.cpp:152-160]() |
| `FontAsset` | Binary asset containing raw font data (TTF/OTF) and rasterization settings. [Source/Engine/Render2D/FontAsset.h:122-123]() |
| `Font` | Runtime object representing a specific font size and style derived from a `FontAsset`. [Source/Engine/Render2D/Font.h:125-126]() |
| `GUI.shader` | HLSL shader responsible for rendering various 2D primitives with clipping support. [Source/Shaders/GUI.shader:1-3]() |

### System Overview Diagram

The following diagram illustrates the relationship between the high-level API and the underlying rendering entities.

Title: Render2D System Architecture
```mermaid
graph TD
    subgraph "API Layer"
        R2D["Render2D (Static Class)"]
    end

    subgraph "Data Structures"
        VB["DynamicVertexBuffer VB"]
        IB["DynamicIndexBuffer IB"]
        DC["Array<Render2DDrawCall> DrawCalls"]
        TS["Array<Matrix3x3> TransformLayersStack"]
    end

    subgraph "Shaders & State"
        GUIS["GUI.shader"]
        PSO["GPUPipelineState (CachedPSO)"]
    end

    R2D -->|"Begin()"| PSO
    R2D -->|"DrawRect/DrawText"| VB
    R2D -->|"DrawRect/DrawText"| DC
    R2D -->|"PushTransform"| TS
    DC -->|"Flush()"| GUIS
    VB -->|"Bind"| GUIS
```
Sources: [Source/Engine/Render2D/Render2D.cpp:195-234](), [Source/Engine/Render2D/Render2D.h:29-30]()

## Rendering Pipeline Implementation

### 1. State Management
`Render2D` maintains several stacks to handle nested UI transformations and clipping:
*   **Transform Stack**: Uses `Matrix3x3` to handle 2D scale, rotation, and translation. [Source/Engine/Render2D/Render2D.cpp:219-220]()
*   **Clip Stack**: Manages `RotatedRectangle` masks for nested UI clipping. [Source/Engine/Render2D/Render2D.cpp:222]()
*   **Tint Stack**: Allows global color multiplication for UI hierarchies. [Source/Engine/Render2D/Render2D.cpp:223]()

### 2. Batching and Draw Calls
To minimize GPU overhead, `Render2D` batches similar geometry. A new draw call is created when the rendering type changes (e.g., switching from a solid color to a texture) or when the clipping state changes.

Key Draw Call Types:
*   `DrawCallType::FillRect`: Solid color rectangles. [Source/Engine/Render2D/Render2D.cpp:77]()
*   `DrawCallType::FillTexture`: Sprites and images. [Source/Engine/Render2D/Render2D.cpp:80]()
*   `DrawChar` / `DrawCharMSDF`: Standard and Signed Distance Field text rendering. [Source/Engine/Render2D/Render2D.cpp:82-83]()
*   `Blur`: Post-process blur for UI elements. [Source/Engine/Render2D/Render2D.cpp:87]()

### 3. Clipping System
Clipping is performed in the pixel shader using a parallelogram-based test. This allows for clipping even when the UI is rotated. The `RotatedRectangle` structure defines the clipping area, and the shader uses clipping instructions to discard pixels outside the bounds. [Source/Shaders/GUICommon.hlsl:1-4]()

Sources: [Source/Engine/Render2D/Render2D.cpp:75-150](), [Source/Engine/Render2D/Render2D.cpp:219-224]()

## Font and Text Rendering

Flax uses **FreeType** for font rasterization. It supports two main modes:
1.  **Bitmap**: Standard anti-aliased glyphs stored in a texture atlas. [Source/Engine/Render2D/FontAsset.h:76-81]()
2.  **MSDF (Multi-channel Signed Distance Field)**: High-quality text that remains sharp at large scales. [Source/Engine/Render2D/FontAsset.h:82-87]()

### Font Pipeline Diagram

Title: Font Loading and Rendering Pipeline
```mermaid
graph LR
    FA["FontAsset (.flax)"] -->|"FT_New_Memory_Face"| FT["FreeType Face"]
    FT -->|"CreateFont(size)"| F["Font Object"]
    F -->|"GetCharacter(char)"| FM["FontManager"]
    FM -->|"Rasterize"| TA["FontTextureAtlas"]
    TA -->|"Sample"| PS["PS_Font / PS_FontMSDF"]
    
    subgraph "Font Features"
        F -->|"GetKerning"| KT["Kerning Table"]
        F -->|"ProcessText"| LC["FontLineCache"]
    end
```
Sources: [Source/Engine/Render2D/FontAsset.cpp:83-91](), [Source/Engine/Render2D/Font.cpp:30-46](), [Source/Engine/Render2D/Font.cpp:54-98]()

### Text Processing
The `Font::ProcessText` function handles text layout, including:
*   **Word Wrapping**: Splitting text into lines based on `TextLayoutOptions`. [Source/Engine/Render2D/Font.cpp:171-190]()
*   **Kerning**: Adjusting horizontal spacing between specific character pairs. [Source/Engine/Render2D/Font.cpp:100-128]()
*   **Line Alignment**: Calculating `FontLineCache` for horizontal and vertical alignment. [Source/Engine/Render2D/Font.cpp:171-188]()

Sources: [Source/Engine/Render2D/Font.cpp:30-188](), [Source/Engine/Render2D/Font.h:125-225]()

## GUI Shader Implementation

The `GUI.shader` is the workhorse of 2D rendering. It contains multiple entry points for different primitives.

### Vertex Shader (`VS`)
The vertex shader handles **Vertex Snapping** if enabled in `Render2D::Features`. This reduces aliasing by aligning UI coordinates to integer pixels. [Source/Shaders/GUI.shader:25-42]()

### Pixel Shaders
*   **`PS_Image`**: Standard texture sampling with optional gamma removal. [Source/Shaders/GUI.shader:44-49]()
*   **`PS_FontMSDF`**: Uses a specialized median filter on the RGB channels of the MSDF texture to produce sharp edges. [Source/Shaders/GUI.shader:96-104]()
*   **`PS_Blur`**: Performs a multi-tap Gaussian blur using weights and offsets passed via a constant buffer. [Source/Shaders/GUI.shader:133-161]()

Sources: [Source/Shaders/GUI.shader:1-161]()

## SplashScreen Rendering

The `SplashScreen` is a specialized UI window used during engine startup. It bypasses the standard `UICanvas` system and uses `Render2D` directly within a native platform window.

*   **Window Setup**: Creates a native utility window without borders using platform window abstractions.
*   **Drawing**: Uses `Render2D::Begin` and text drawing routines to render the splash image, project title, and initialization status directly to the screen swap chain.

Sources: [Source/Engine/Render2D/Render2D.cpp](), [Source/Engine/Render2D/Render2D.h]()

---

# Page: Models, Meshes and Mesh Tooling

# Models, Meshes and Mesh Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/Import/ModelImportEntry.cs
- Source/Editor/Surface/SurfaceParameter.cs
- Source/Engine/Content/Assets/Model.cpp
- Source/Engine/Content/Assets/Model.h
- Source/Engine/Content/Assets/ModelBase.cpp
- Source/Engine/Content/Assets/ModelBase.h
- Source/Engine/Content/Assets/SkinnedModel.cpp
- Source/Engine/Content/Assets/SkinnedModel.h
- Source/Engine/Content/Content.cs
- Source/Engine/ContentImporters/ImportModel.cpp
- Source/Engine/ContentImporters/ImportModel.h
- Source/Engine/Graphics/GPUBufferDescription.cs
- Source/Engine/Graphics/Materials/MaterialInfo.cs
- Source/Engine/Graphics/Models/CollisionProxy.h
- Source/Engine/Graphics/Models/Mesh.cpp
- Source/Engine/Graphics/Models/Mesh.cs
- Source/Engine/Graphics/Models/Mesh.h
- Source/Engine/Graphics/Models/MeshAccessor.cs
- Source/Engine/Graphics/Models/MeshAccessor.h
- Source/Engine/Graphics/Models/MeshBase.cpp
- Source/Engine/Graphics/Models/MeshBase.cs
- Source/Engine/Graphics/Models/MeshBase.h
- Source/Engine/Graphics/Models/Model.cs
- Source/Engine/Graphics/Models/ModelData.cpp
- Source/Engine/Graphics/Models/ModelData.h
- Source/Engine/Graphics/Models/SkinnedMesh.cpp
- Source/Engine/Graphics/Models/SkinnedMesh.cs
- Source/Engine/Graphics/Models/SkinnedMesh.h
- Source/Engine/Graphics/Models/Types.h
- Source/Engine/Graphics/PixelFormatSampler.cs
- Source/Engine/Graphics/PixelFormatSampler.h
- Source/Engine/GraphicsDevice/DirectX/DX11/GPUTimerQueryDX11.cpp
- Source/Engine/Renderer/DrawCall.h
- Source/Engine/Terrain/TerrainChunk.cpp
- Source/Engine/Tests/TestMeshAccelerationStructure.cpp
- Source/Engine/Tools/ModelTool/MeshAccelerationStructure.cpp
- Source/Engine/Tools/ModelTool/MeshAccelerationStructure.h
- Source/Engine/Tools/ModelTool/ModelTool.Assimp.cpp
- Source/Engine/Tools/ModelTool/ModelTool.AutodeskFbxSdk.cpp
- Source/Engine/Tools/ModelTool/ModelTool.OpenFBX.cpp
- Source/Engine/Tools/ModelTool/ModelTool.cpp
- Source/Engine/Tools/ModelTool/ModelTool.h
- Source/Engine/Utilities/AnsiPathTempFile.h

</details>



## Purpose and Scope
This page details the implementation of 3D asset types, mesh data structures, vertex layouts, runtime access mechanisms, level of detail (LOD) management, spatial acceleration structures, signed distance field (SDF) generation, and the model import tooling pipeline in the Flax Engine codebase.

---

## 1. Asset Architecture: `ModelBase`, `Model`, and `SkinnedModel`
Flax splits static and animated 3D geometries into dedicated asset classes inheriting from a common abstract base class, `ModelBase`.

* `ModelBase` (`[Source/Engine/Content/Assets/ModelBase.h]()`): Provides shared asset functionality, storage management, material slots, and bounding structures.
* `Model` (`[Source/Engine/Content/Assets/Model.h]()`): Represents static geometry assets containing one or more LOD levels, where each LOD holds an array of `Mesh` objects (`[Source/Engine/Content/Assets/Model.h:96-138]()`).
* `SkinnedModel` (`[Source/Engine/Content/Assets/SkinnedModel.h]()`): Represents skeletal meshes containing hierarchy bones, blend shapes, and vertex skinning data (`[Source/Engine/Content/Assets/SkinnedModel.cpp:46-61]()`).

```mermaid
classDiagram
    direction TB
    class "Asset" {
        +WaitForLoaded()
        +IsVirtual()
    }
    class "ModelBase" {
        +Array<ModelLOD> LODs
        +Array<MaterialSlot> MaterialSlots
        +SDFData SDF
    }
    class "Model" {
        +Draw()
        +Intersects()
        +GenerateSDF()
    }
    class "SkinnedModel" {
        +SkeletonData Skeleton
        +GetBlendShapes()
        +GetSkeletonMapping()
    }
    class "Mesh" {
        +int32 LightmapUVsIndex
        +UpdateMesh()
    }
    class "SkinnedMesh" {
        +Array<BlendShape> BlendShapes
    }

    Asset <|-- ModelBase
    ModelBase <|-- Model
    ModelBase <|-- SkinnedModel
    ModelBase *-- "1..N" ModelLOD
    ModelLod *-- "1..N" Mesh
    Mesh <|-- SkinnedMesh
```
*Sources: [Source/Engine/Content/Assets/ModelBase.h](), [Source/Engine/Content/Assets/Model.h](), [Source/Engine/Content/Assets/SkinnedModel.h](), [Source/Engine/Graphics/Models/Mesh.h]()*

---

## 2. Mesh Representation and Data Access (`Mesh`, `MeshBase`, `MeshAccessor`)
Meshes store raw geometry attributes separated into vertex buffers and index buffers. 

* `MeshBase` (`[Source/Engine/Graphics/Models/MeshBase.h]()`): Manages low-level GPU buffer handles (`GPUBuffer`), vertex layouts (`GPUVertexLayout`), and bounding boxes.
* `Mesh` (`[Source/Engine/Graphics/Models/Mesh.h]()`): Implements static mesh update methods (`[Source/Engine/Graphics/Models/Mesh.h:87-114]()`) supporting standard layouts like position-only (VB0), texcoords/normals/tangents (VB1), and vertex colors (VB2).
* `SkinnedMesh`: Extends vertex data structures to include `BlendIndices` (uint4) and `BlendWeights` (float4/unorm) (`[Source/Engine/Graphics/Models/SkinnedMesh.cpp:22-32]()`).
* `MeshAccessor` (`[Source/Engine/Graphics/Models/MeshAccessor.h]()`): Provides safe abstractions to read and write CPU-side vertex streams and index buffers without manually dealing with strides and format conversions (`[Source/Engine/Graphics/Models/MeshBase.cpp:41-137]()`).

```mermaid
classDiagram
    direction LR
    class "MeshAccessor" {
        +LoadMesh()
        +AllocateBuffer()
        +Index()
        +Position()
        +Normal()
        +Tangent()
        +TexCoord()
        +Color()
    }
    class "Stream" {
        +GetData()
        +GetFormat()
        +GetStride()
        +SetLinear()
        +Set()
        +CopyTo()
    }
    class "MeshBase" {
        +GPUBuffer* VertexBuffers[3]
        +GPUBuffer* IndexBuffer
        +DownloadData()
    }

    MeshAccessor *-- Stream
    MeshAccessor --> MeshBase : "updates/reads"
```
*Sources: [Source/Engine/Graphics/Models/MeshBase.h](), [Source/Engine/Graphics/Models/Mesh.h](), [Source/Engine/Graphics/Models/SkinnedMesh.cpp](), [Source/Engine/Graphics/Models/MeshAccessor.h]()*

---

## 3. LODs, Bounds, and Collision Proxies
* **LODs (`ModelLOD`)**: Each model asset maintains an array of Level-of-Detail structures. `RenderTools::ComputeModelLOD` dynamically selects which LOD index to render based on screen-space error and distance (`[Source/Engine/Content/Assets/Model.cpp:126-135]()`).
* **Bounds**: Meshes calculate local `BoundingBox` and `BoundingSphere` during import, enabling efficient frustum culling and ray intersection queries (`[Source/Engine/Content/Assets/Model.cpp:101-119]()`).
* **Collision Proxies**: Models can embed or reference collision data via `CollisionProxy` (`[Source/Engine/Graphics/Models/CollisionProxy.h]()`), allowing physics collision cooking (convex hulls or triangle meshes) to run directly from model source geometries.

Sources: [Source/Engine/Content/Assets/Model.cpp](), [Source/Engine/Graphics/Models/CollisionProxy.h]()

---

## 4. Mesh Acceleration Structures and SDF Generation
For global illumination and ray tracing, Flax builds mesh acceleration structures and generates Signed Distance Fields (SDF).

* `MeshAccelerationStructure` (`[Source/Engine/Tools/ModelTool/MeshAccelerationStructure.h]()`): Builds a Bounding Volume Hierarchy (BVH) over mesh triangles for fast spatial queries.
* `GPUModelSDFTask` (`[Source/Engine/Tools/ModelTool/ModelTool.cpp:82-129]()`): A custom compute shader task (`Shaders/Utils/SDF.hlsl`) that evaluates triangle distances across voxel grids on the GPU to produce a 3D `GPUTexture` representing the model's signed distance field (`[Source/Engine/Tools/ModelTool/ModelTool.cpp:135-182]()`).

```mermaid
sequenceDiagram
    participant Model as Model
    participant Tool as ModelTool
    participant BVH as MeshAccelerationStructure
    participant Task as GPUModelSDFTask
    participant GPU as GPUDevice/ComputeShader

    Model->>Tool: GenerateSDF()
    Tool->>BVH: Build BVH from Mesh Triangles
    BVH->>Task: ToGPU() (Buffer transfer)
    Task->>GPU: Dispatch Compute Shader (Shaders/Utils/SDF)
    GPU-->>Model: Output 3D SDF Texture Mips
```
*Sources: [Source/Engine/Tools/ModelTool/ModelTool.cpp](), [Source/Engine/Tools/ModelTool/MeshAccelerationStructure.h]()*

---

## 5. The ModelTool Import Pipeline
Source 3D files (FBX, OBJ, GLTF) are ingested and converted into Flax binary assets via `ModelTool` and content importers (`[Source/Engine/Tools/ModelTool/ModelTool.h:95-96]()`).

* **Parsing Backends**: 
  * OpenFBX: Lightweight native FBX parser (`[Source/Engine/Tools/ModelTool/ModelTool.OpenFBX.cpp]`).
  * Assimp: Universal format ingestion library (`[Source/Engine/Tools/ModelTool/ModelTool.Assimp.cpp]`).
* **Import Options (`ModelTool::Options`)**: Controls geometry processing, normal/tangent recalculation (`SmoothingNormalsAngle`), axis conversion, LOD generation, and vertex format quantization (`PositionFormat::Float16`, `TexCoordFormats::UNorm8`) (`[Source/Engine/Tools/ModelTool/ModelTool.h:172-197]()`).
* **Editor Integration**: `ModelImportEntry` bridges asset browser requests with `Editor.Import`, utilizing `ModelToolOptionsEditor` for UI customization (`[Source/Editor/Content/Import/ModelImportEntry.cs:35-103]()`).

```mermaid
graph TD
    File["Source Asset (.fbx/.obj)"] --> ImporterManager["AssetsImportingManager"]
    ImporterManager -->|OpenFBX / Assimp| ModelTool["ModelTool::Import"]
    ModelTool --> Options["ModelTool::Options"]
    Options --> Data["ModelData / SkeletonData"]
    Data --> Lightmap["RepackMeshLightmapUVs"]
    Lightmap --> Binary["Binary Asset Writer (.model / .skinnedmodel)"]
```
*Sources: [Source/Engine/Tools/ModelTool/ModelTool.h](), [Source/Engine/Tools/ModelTool/ModelTool.OpenFBX.cpp](), [Source/Engine/Tools/ModelTool/ModelTool.Assimp.cpp](), [Source/Editor/Content/Import/ModelImportEntry.cs](), [Source/Engine/ContentImporters/ImportModel.cpp]()*

---

# Page: Physics System

# Physics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/Dedicated/MeshReferenceEditor.cs
- Source/Editor/Gizmo/GizmosCollection.cs
- Source/Editor/Tools/ClothPainting.cs
- Source/Editor/Tools/VertexPainting.cs
- Source/Engine/Physics/Actors/Cloth.cpp
- Source/Engine/Physics/Actors/Cloth.h
- Source/Engine/Physics/Actors/RigidBody.cpp
- Source/Engine/Physics/Actors/RigidBody.h
- Source/Engine/Physics/Actors/WheeledVehicle.cpp
- Source/Engine/Physics/Actors/WheeledVehicle.h
- Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp
- Source/Engine/Physics/Physics.cpp
- Source/Engine/Physics/Physics.h
- Source/Engine/Physics/PhysicsBackend.h
- Source/Engine/Physics/PhysicsBackendEmpty.cpp
- Source/Engine/Physics/PhysicsScene.h
- Source/Engine/Utilities/MeshDataCache.cs

</details>



The Physics System provides physical simulation capabilities powered by the PhysX backend. It manages physics scenes, rigid body dynamics, collision detection, scene queries (raycasts, sweeps, overlaps), and specialized physics actors such as vehicles, cloth, and character controllers.

For detailed information about the PhysX backend integration and simulation lifecycle, see [Physics Backend Architecture](#8.1). For rigid body dynamics and collider components, see [Rigid Bodies and Colliders](#8.2). For specialized physics actors like vehicles and cloth, see [Vehicles and Cloth Simulation](#8.3).

---

## Architecture Overview

The physics system is structured in layers: a high-level static API (`Physics` class), per-scene management (`PhysicsScene`), and a backend abstraction layer (`PhysicsBackend`) that interfaces with PhysX. The system operates on a deferred action queue to ensure thread-safe modifications during simulation.

**Physics System Architecture**

```mermaid
graph TB
    subgraph "High-Level API"
        [Physics] --> [PhysicsSettings]
        [Physics] -- "Static API" --> [PhysicsScene]
    end
    
    subgraph "Scene Management"
        [PhysicsScene] -- "Native Ptr" --> PxScenePtr["_scene: void*"]
        [PhysicsScene] -- "State" --> [_isDuringSimulation: bool]
    end
    
    subgraph "Backend Abstraction"
        [PhysicsBackend] -- "PhysX Implementation" --> [PhysicsBackendPhysX]
        [PhysicsBackendPhysX] -- "Manages" --> [ScenePhysX]
        [ScenePhysX] -- "Deferred" --> [ActionDataPhysX]
    end
    
    subgraph "PhysX Library"
        [PxScene]
        [PxPhysics]
        [PxControllerManager]
    end
    
    subgraph "Physics Actors"
        [RigidBody] -- "_actor" --> PxRigidDynamic
        [WheeledVehicle] -- "_vehicle" --> PxVehicleDrive
        [Cloth] -- "_cloth" --> nvClothSolver
    end
    
    [PhysicsScene] --> [PhysicsBackend]
    [PhysicsBackend] --> [ScenePhysX]
    [ScenePhysX] --> [PxScene]
    [ScenePhysX] --> [PxControllerManager]
    [RigidBody] --> [PhysicsBackend]
    [WheeledVehicle] --> [PhysicsBackend]
    [Cloth] --> [PhysicsBackend]
```

Sources: [Source/Engine/Physics/Physics.h:11-100](), [Source/Engine/Physics/PhysicsScene.h:24-33](), [Source/Engine/Physics/PhysicsBackend.h:57-150](), [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:76-113]()

---

## Core Components

### Physics Static Class

The `Physics` class provides the main API entry point for physics operations. It maintains a default scene and a list of all physics scenes in the engine.

| Member | Type | Description |
|--------|------|-------------|
| `DefaultScene` | `PhysicsScene*` | The default physics scene used by most game objects [Source/Engine/Physics/Physics.h:18-18]() |
| `Scenes` | `Array<PhysicsScene*>` | All active physics scenes [Source/Engine/Physics/Physics.h:23-23]() |
| `LayerMasks[32]` | `uint32[]` | Layer-based collision filtering masks [Source/Engine/Physics/Physics.h:79-79]() |

**Key Methods:**
- `Simulate(float dt)`: Starts physics simulation for all auto-simulated scenes [Source/Engine/Physics/Physics.cpp:234-241]().
- `CollectResults()`: Collects simulation results and fires collision events [Source/Engine/Physics/Physics.cpp:243-250]().
- `FlushRequests()`: Flushes deferred action queues across all scenes via `PhysicsBackend::FlushRequests` [Source/Engine/Physics/Physics.cpp:132-136]().
- `RayCast()`, `LineCast()`: Scene query operations executed on the `DefaultScene` [Source/Engine/Physics/Physics.h:111-154]().

Sources: [Source/Engine/Physics/Physics.h:11-150](), [Source/Engine/Physics/Physics.cpp:17-155]()

### PhysicsScene

`PhysicsScene` represents an individual physics simulation context. Each scene has its own gravity, CCD settings, and native PhysX objects.

**Scene Lifecycle:**
1. `Simulate(dt)`: Sets `_isDuringSimulation = true` and calls simulation start routines [Source/Engine/Physics/PhysicsScene.h:123-123]().
2. **PhysX Simulation**: The backend processes the physics step using the `FixedStepper` or `Substepping` logic [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:89-90]().
3. `CollectResults()`: Calls end simulation routines, updates actor transforms, and triggers collision/trigger events [Source/Engine/Physics/PhysicsScene.h:133-133]().

Sources: [Source/Engine/Physics/PhysicsScene.h:24-100](), [Source/Engine/Physics/Physics.cpp:157-200](), [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:82-113]()

### PhysicsBackend

`PhysicsBackend` is a static interface that abstracts the underlying physics engine. While Flax primarily uses PhysX, this layer allows for implementation details (like `PhysicsBackendPhysX.cpp`) to be separated from the engine core. It manages:
- **Scene Queries**: `RayCast`, `BoxCast`, `OverlapBox`, etc. [Source/Engine/Physics/PhysicsBackend.h:123-142]()
- **Actor Lifecycle**: `AddSceneActor`, `RemoveSceneActor`, `SetRigidDynamicActorFlag` [Source/Engine/Physics/PhysicsBackend.h:115-117]()
- **Joints & Materials**: Creation and destruction of physical materials and various joint types [Source/Engine/Physics/PhysicsBackend.h:57-150]()

Sources: [Source/Engine/Physics/PhysicsBackend.h:57-310](), [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:5-136]()

---

## Physics Actors and Colliders

Physics actors are scene objects with physical simulation properties. They interact with the world through colliders.

**Physics Actor Type Hierarchy**

```mermaid
graph TB
    subgraph "Interfaces"
        [IPhysicsActor]
        [IPhysicsDebug]
    end

    subgraph "Base Classes"
        [Actor]
        [PhysicsColliderActor]
    end

    subgraph "Concrete Actors"
        [RigidBody]
        [WheeledVehicle]
        [CharacterController]
        [Cloth]
    end

    [Actor] --> [PhysicsColliderActor]
    [IPhysicsActor] --> [PhysicsColliderActor]
    [PhysicsColliderActor] --> [RigidBody]
    [RigidBody] --> [WheeledVehicle]
    [PhysicsColliderActor] --> [CharacterController]
    [Actor] --> [Cloth]
    [IPhysicsDebug] --> [WheeledVehicle]
    [IPhysicsDebug] --> [Cloth]
```

Sources: [Source/Engine/Physics/Actors/RigidBody.h:18-19](), [Source/Engine/Physics/Actors/WheeledVehicle.h:14-18](), [Source/Engine/Physics/Actors/Cloth.h:15-18]()

### RigidBody
`RigidBody` is the primary actor for dynamic objects. It can be `Kinematic` (controlled by transform) or dynamic (controlled by forces).
- `SetIsKinematic(bool)`: Toggles between force-driven and transform-driven simulation [Source/Engine/Physics/Actors/RigidBody.cpp:32-43]().
- `UpdateMass()`: Backend call to update mass and inertia based on attached colliders [Source/Engine/Physics/Actors/RigidBody.cpp:243-247]().

### CharacterController
A specialized actor that handles movement logic for players/NPCs, avoiding standard rigid body physics to prevent jitters and provide better control over slopes and steps.

For details, see [Rigid Bodies and Colliders](#8.2).

Sources: [Source/Engine/Physics/Actors/RigidBody.h:18-40](), [Source/Engine/Physics/Actors/RigidBody.cpp:10-100]()

---

## Specialized Simulation

### Wheeled Vehicles
`WheeledVehicle` extends `RigidBody` to provide a vehicle simulation model including engine, gearbox, and wheels. It supports several `DriveTypes`: `Drive4W`, `DriveNW`, `NoDrive`, and `Tank` [Source/Engine/Physics/Actors/WheeledVehicle.h:26-36]().
- **Tanks**: Supports `DriveModes` for `Standard` or `Special` (inverse track direction) turning [Source/Engine/Physics/Actors/WheeledVehicle.h:41-47]().
- **Engine**: Configured via `EngineSettings` (MaxTorque, MaxRotationSpeed, MOI) [Source/Engine/Physics/Actors/WheeledVehicle.h:84-103]().

### Cloth Simulation
The `Cloth` actor simulates soft-body materials using `nvCloth`. It is associated with a specific mesh and supports `ForceSettings` (GravityScale, Damping, Drag) and `CollisionSettings` [Source/Engine/Physics/Actors/Cloth.h:25-123]().
- **Painting**: Editor tools allow developers to paint per-vertex constraints (e.g., max particle distance) [Source/Editor/Tools/VertexPainting.cs:38-78]().
- **Deformation**: Cloth simulation results are applied back to the mesh via a mesh deformer [Source/Engine/Physics/Actors/Cloth.cpp:49-57]().

For details, see [Vehicles and Cloth Simulation](#8.3).

Sources: [Source/Engine/Physics/Actors/WheeledVehicle.h:14-103](), [Source/Engine/Physics/Actors/Cloth.h:15-123](), [Source/Editor/Tools/VertexPainting.cs:18-100]()

---

## Configuration and Layer Masks

Physics behavior is globally configured via `PhysicsSettings`.

| Property | Description |
|----------|-------------|
| `DefaultGravity` | Global gravity vector applied to all scenes [Source/Engine/Physics/Physics.cpp:42-42](). |
| `LayerMasks[32]` | Bitmask matrix defining which layers collide with each other [Source/Engine/Physics/Physics.cpp:41-41](). |
| `MaxDeltaTime` | Maximum time step allowed for a single physics update to maintain stability [Source/Engine/Physics/Physics.cpp:40-40](). |
| `QueriesHitTriggers` | Global flag to determine if scene queries (raycasts) should hit triggers by default [Source/Engine/Physics/Physics.cpp:98-98](). |

Sources: [Source/Engine/Physics/Physics.cpp:38-111](), [Source/Engine/Physics/Physics.h:79-79]()

---

# Page: Physics Backend Architecture

# Physics Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/Dedicated/MeshReferenceEditor.cs
- Source/Editor/Gizmo/GizmosCollection.cs
- Source/Editor/Tools/ClothPainting.cs
- Source/Editor/Tools/VertexPainting.cs
- Source/Engine/Physics/Actors/Cloth.cpp
- Source/Engine/Physics/Actors/Cloth.h
- Source/Engine/Physics/Actors/RigidBody.cpp
- Source/Engine/Physics/Actors/RigidBody.h
- Source/Engine/Physics/Actors/WheeledVehicle.cpp
- Source/Engine/Physics/Actors/WheeledVehicle.h
- Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp
- Source/Engine/Physics/Physics.cpp
- Source/Engine/Physics/Physics.h
- Source/Engine/Physics/PhysicsBackend.h
- Source/Engine/Physics/PhysicsBackendEmpty.cpp
- Source/Engine/Physics/PhysicsScene.h
- Source/Engine/Utilities/MeshDataCache.cs

</details>



This page documents the physics backend architecture in Flax Engine, focusing on the abstraction layer that separates the engine from the underlying physics implementation. The primary implementation uses NVIDIA PhysX, but the architecture supports alternative backends.

## Overview

The physics backend system is built around the `PhysicsBackend` static class, which defines a pure interface for all physics operations. This design provides:

1.  **Abstraction**: Engine code calls `PhysicsBackend` methods without knowing the implementation.
2.  **Portability**: Different physics libraries can be swapped by implementing the interface (e.g., `PhysicsBackendPhysX` or `PhysicsBackendEmpty`).
3.  **Type Safety**: Opaque `void*` pointers hide implementation details while maintaining C++ type safety in the engine layer.

### Backend Architecture Diagram

```mermaid
graph TB
    subgraph Game["Game/Engine Layer"]
        RigidBody["RigidBody\n(_actor: void*)"]
        Collider["Collider\n(_shape: void*)"]
        PhysicsScene["PhysicsScene\n(_scene: void*)"]
        WheeledVehicle["WheeledVehicle\n(_vehicle: void*)"]
        Cloth["Cloth\n(_cloth: void*)"]
    end
    
    subgraph Backend["PhysicsBackend Interface"]
        CreateActor["CreateRigidDynamicActor()"]
        CreateShape["CreateShape()"]
        CreateScene["CreateScene()"]
        CreateVehicle["CreateVehicle()"]
        CreateCloth["CreateCloth()"]
        RayCast["RayCast()"]
    end
    
    subgraph Impl["PhysicsBackendPhysX Implementation"]
        PxActorImpl["PxRigidDynamic* creation"]
        PxShapeImpl["PxShape* creation"]
        PxSceneImpl["ScenePhysX struct"]
        VehicleImpl["PxVehicleWheels* creation"]
        ClothImpl["nv::cloth::Cloth* creation"]
    end
    
    subgraph PhysX["PhysX & NvCloth SDKs"]
        PxPhysics["PxPhysics*"]
        PxScene["PxScene*"]
        NvSolver["nv::cloth::Solver*"]
    end
    
    RigidBody --> CreateActor
    Collider --> CreateShape
    PhysicsScene --> CreateScene
    WheeledVehicle --> CreateVehicle
    Cloth --> CreateCloth
    
    CreateActor --> PxActorImpl
    CreateShape --> PxShapeImpl
    CreateScene --> PxSceneImpl
    CreateVehicle --> VehicleImpl
    CreateCloth --> ClothImpl
    
    PxActorImpl --> PxPhysics
    PxSceneImpl --> PxScene
    ClothImpl --> NvSolver
```

Sources:
*   `PhysicsBackend` interface: [Source/Engine/Physics/PhysicsBackend.h:57-347]()
*   `RigidBody` actor pointer: [Source/Engine/Physics/Actors/RigidBody.h:22-22]()
*   `PhysicsScene` native handle: [Source/Engine/Physics/PhysicsScene.h:32-32]()
*   `Cloth` native handle: [Source/Engine/Physics/Actors/Cloth.cpp:32-35]()

## PhysicsBackend Interface

The `PhysicsBackend` class in [Source/Engine/Physics/PhysicsBackend.h]() defines a static interface with methods covering all physics operations. Key categories include:

| Category | Example Methods | Return Type |
| :--- | :--- | :--- |
| **Initialization** | `Init()`, `Shutdown()`, `ApplySettings()` | `bool`/`void` |
| **Scene Management** | `CreateScene()`, `StartSimulateScene()`, `EndSimulateScene()` | `void*`/`void` |
| **Actor Creation** | `CreateRigidDynamicActor()`, `CreateRigidStaticActor()` | `void*` |
| **Shape Operations** | `CreateShape()`, `SetShapeGeometry()`, `AttachShape()` | `void*`/`void` |
| **Scene Queries** | `RayCast()`, `BoxCast()`, `OverlapSphere()`, `CheckCapsule()` | `bool` |
| **Joints** | `CreateFixedJoint()`, `CreateHingeJoint()`, `SetJointFlags()` | `void*`/`void` |
| **Vehicles** | `CreateVehicle()`, `UpdateVehicleWheels()`, `SetVehicleEngine()` | `void*`/`void` |
| **Cloth** | `CreateCloth()`, `SetClothParticles()`, `SetClothPaint()` | `void*`/`void` |

All creation methods return `void*` pointers to hide implementation details. The engine stores these pointers in actor/collider fields (e.g., `RigidBody::_actor` [Source/Engine/Physics/Actors/RigidBody.h:22-22](), `PhysicsScene::_scene` [Source/Engine/Physics/PhysicsScene.h:32-32]()).

Sources:
*   Interface definition: [Source/Engine/Physics/PhysicsBackend.h:98-347]()
*   Vehicle API: [Source/Engine/Physics/PhysicsBackend.h:314-340]()
*   Cloth API: [Source/Engine/Physics/PhysicsBackend.h:342-347]()

## PhysX Implementation Structure

The PhysX backend implementation uses custom structures to manage the physics simulation state.

### ScenePhysX Structure

Each `PhysicsScene` wraps a `ScenePhysX` struct defined in [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:82-113]():

```mermaid
graph TB
    subgraph ScenePhysX["ScenePhysX Structure"]
        Scene["PxScene* Scene"]
        ControllerManager["PxControllerManager* ControllerManager"]
        ScratchMemory["void* ScratchMemory (128KB)"]
        Stepper["FixedStepper Stepper"]
        EventsCallback["SimulationEventCallback EventsCallback"]
        
        subgraph Arrays["Deferred Action Arrays"]
            RemoveActors["Array<PxActor*> RemoveActors"]
            RemoveColliders["Array<PhysicsColliderActor*> RemoveColliders"]
            Actions["Array<ActionDataPhysX> Actions"]
        end
        
        subgraph VehicleData["Vehicle System (WITH_VEHICLE)"]
            WheelVehicles["Array<WheeledVehicle*> WheelVehicles"]
            WheelRaycastBatchQuery["PxBatchQueryExt* WheelRaycastBatchQuery"]
        end
        
        subgraph ClothData["Cloth System (WITH_CLOTH)"]
            ClothSolver["nv::cloth::Solver* ClothSolver"]
            ClothsList["Array<nv::cloth::Cloth*> ClothsList"]
        end
    end
```

Sources:
*   `ScenePhysX` definition: [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:82-113]()
*   Scratch block size: [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:65-65]()

## Initialization Flow

The physics system initializes during engine startup via the `PhysicsService` engine service.

### Initialization Sequence

1.  **PhysicsService::Init()**: The engine service starts [Source/Engine/Physics/Physics.cpp:119-130]().
2.  **PhysicsBackend::Init()**: The backend (e.g., PhysX) initializes its SDK, foundation, and thread pools [Source/Engine/Physics/Physics.cpp:124-124]().
3.  **Default Scene**: The engine creates the "Default" `PhysicsScene` [Source/Engine/Physics/Physics.cpp:128-128]().
4.  **PhysicsBackend::CreateScene()**: The backend creates the native scene object (e.g., `PxScene`) using provided `PhysicsSettings` [Source/Engine/Physics/PhysicsBackend.h:104-104]().

Sources:
*   `PhysicsService` implementation: [Source/Engine/Physics/Physics.cpp:21-34]()
*   `Physics::FindOrCreateScene`: [Source/Engine/Physics/Physics.cpp:157-175]()

## Physics Simulation Lifecycle

The physics simulation in Flax follows a distinct lifecycle that maps to the underlying PhysX simulation process:

```mermaid
stateDiagram-v2
    [*] --> Initialized
    Initialized --> Simulating: Physics::Simulate(dt)
    Simulating --> CollectingResults: Physics::CollectResults()
    CollectingResults --> Processing: Process collisions, triggers
    Processing --> Ready
    Ready --> Simulating: Next frame
    
    note right of Simulating
        PhysicsBackend::StartSimulateScene
    end note
    
    note right of CollectingResults
        PhysicsBackend::EndSimulateScene
    end note
```

Sources:
*   `Physics::Simulate`: [Source/Engine/Physics/Physics.cpp:234-241]()
*   `Physics::CollectResults`: [Source/Engine/Physics/Physics.cpp:243-250]()
*   `PhysicsBackend` simulation start/end: [Source/Engine/Physics/PhysicsBackend.h:106-107]()

## Specialized Physics Actors

### Rigid Bodies

The `RigidBody` actor represents a physics-driven object [Source/Engine/Physics/Actors/RigidBody.h:18-19](). It manages properties like mass, damping, and kinematic state.
*   **Kinematic Mode**: Enables moving objects that push others but aren't affected by forces [Source/Engine/Physics/Actors/RigidBody.cpp:32-43]().
*   **CCD (Continuous Collision Detection)**: Prevents fast-moving objects from tunneling through geometry [Source/Engine/Physics/Actors/RigidBody.cpp:77-84]().

### Wheeled Vehicles

The `WheeledVehicle` class implements vehicle simulation on top of `RigidBody` [Source/Engine/Physics/Actors/WheeledVehicle.h:14-18]().
*   **Drive Types**: Supports `Drive4W`, `DriveNW`, `Tank`, and `NoDrive` [Source/Engine/Physics/Actors/WheeledVehicle.h:26-36]().
*   **Components**: Includes detailed settings for `EngineSettings`, `DifferentialSettings`, and `GearboxSettings` [Source/Engine/Physics/Actors/WheeledVehicle.h:84-173]().
*   **Simulation**: Updated via `ScenePhysX::UpdateVehicles` in the backend [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:106-106]().

### Cloth Simulation

`Cloth` actors simulate soft-body fabrics using `nvCloth` [Source/Engine/Physics/Actors/Cloth.h:15-19]().
*   **Particles**: Vertices are simulated as cloth particles with physical properties [Source/Engine/Physics/Actors/Cloth.cpp:129-173]().
*   **Painting**: The engine supports "painting" per-vertex properties (like `MaxParticleDistance`) to restrict movement [Source/Engine/Physics/Actors/Cloth.cpp:175-223]().
*   **Editor Tooling**: `ClothPaintingTab` allows visual editing of cloth properties in the editor [Source/Editor/Tools/VertexPainting.cs:25-26]().

Sources:
*   `RigidBody` implementation: [Source/Engine/Physics/Actors/RigidBody.cpp:10-30]()
*   `WheeledVehicle` implementation: [Source/Engine/Physics/Actors/WheeledVehicle.cpp:18-22]()
*   `Cloth` implementation: [Source/Engine/Physics/Actors/Cloth.cpp:22-30]()

## Scene Queries and Layer Masks

Flax uses a 32-bit layer mask system for collision filtering [Source/Engine/Physics/Physics.h:79-79]().

| Query Type | Backend Function | Description |
| :--- | :--- | :--- |
| **LineCast** | `RayCast` | Checks for intersection between two points [Source/Engine/Physics/Physics.h:111-111](). |
| **RayCast** | `RayCast` | Shoots a ray from an origin in a direction [Source/Engine/Physics/Physics.h:144-144](). |
| **BoxCast** | `BoxCast` | Sweeps a box along a direction [Source/Engine/Physics/PhysicsBackend.h:126-128](). |
| **Overlap** | `OverlapBox` | Finds all colliders within a box volume [Source/Engine/Physics/PhysicsBackend.h:142-142](). |

### Filtering Logic
Queries use `layerMask` to filter hits. The engine checks layer masks against physics collision settings [Source/Engine/Physics/Physics.cpp:41-41](). Additionally, `hitTriggers` determines if trigger volumes are included in the results [Source/Engine/Physics/Physics.h:109-109]().

Sources:
*   Query API: [Source/Engine/Physics/Physics.h:103-166]()
*   Backend Query Implementation: [Source/Engine/Physics/PhysicsBackend.h:123-146]()

## Performance and Threading

The physics system is designed for high performance:
*   **Job System Integration**: PhysX uses the engine's `JobSystem` for multi-threaded simulation [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:29-29]().
*   **Scratch Memory**: Each scene uses a dedicated 128KB scratch buffer to avoid small heap allocations during simulation [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:65-65]().
*   **Deferred Requests**: Actions like flushing requests are handled via engine service callbacks like `PhysicsService::LateUpdate()` to avoid race conditions [Source/Engine/Physics/Physics.cpp:132-135]().

Sources:
*   `PhysicsService::LateUpdate`: [Source/Engine/Physics/Physics.cpp:132-135]()
*   `PhysicsBackend` header: [Source/Engine/Physics/PhysicsBackend.h:98-120]()

---

# Page: Rigid Bodies and Colliders

# Rigid Bodies and Colliders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/CustomEditorPresenter.cs
- Source/Editor/CustomEditors/Dedicated/RagdollEditor.cs
- Source/Editor/CustomEditors/Editors/ActorTransformEditor.cs
- Source/Editor/CustomEditors/Editors/DoubleEditor.cs
- Source/Editor/CustomEditors/Editors/FloatEditor.cs
- Source/Editor/CustomEditors/Editors/QuaternionEditor.cs
- Source/Editor/CustomEditors/Editors/Vector2Editor.cs
- Source/Editor/CustomEditors/Editors/Vector3Editor.cs
- Source/Editor/CustomEditors/Editors/Vector4Editor.cs
- Source/Editor/CustomEditors/Elements/DoubleValueElement.cs
- Source/Editor/CustomEditors/Elements/FloatValueElement.cs
- Source/Editor/GUI/Input/DoubleValueBox.cs
- Source/Editor/GUI/Input/FloatValueBox.cs
- Source/Editor/SceneGraph/Actors/AnimatedModelNode.cs
- Source/Editor/Utilities/ShuntingYardParser.cs
- Source/Editor/Utilities/Units.cs
- Source/Editor/Windows/PropertiesWindow.cs
- Source/Engine/Level/Actors/Ragdoll.cpp
- Source/Engine/Level/Actors/Ragdoll.h
- Source/Engine/Physics/Colliders/BoxCollider.cpp
- Source/Engine/Physics/Colliders/BoxCollider.h
- Source/Engine/Physics/Colliders/CapsuleCollider.cpp
- Source/Engine/Physics/Colliders/CapsuleCollider.h
- Source/Engine/Physics/Colliders/CharacterController.cpp
- Source/Engine/Physics/Colliders/CharacterController.h
- Source/Engine/Physics/Colliders/Collider.cpp
- Source/Engine/Physics/Colliders/Collider.h
- Source/Engine/Physics/Colliders/MeshCollider.cpp
- Source/Engine/Physics/Colliders/MeshCollider.h
- Source/Engine/Physics/Colliders/SphereCollider.cpp
- Source/Engine/Physics/Colliders/SphereCollider.h
- Source/Engine/Physics/Colliders/SplineCollider.cpp
- Source/Engine/Physics/Colliders/SplineCollider.h
- Source/Engine/Physics/CollisionData.cs
- Source/Engine/Scripting/Attributes/Editor/ValueCategoryAttribute.cs
- Source/Engine/Utilities/Utils.cs

</details>



This page details the implementation of `RigidBody` actors, collider components, `CharacterController`, collision filtering, trigger events, and scene queries within the Flax Engine physics architecture.

## Overview

The Flax physics subsystem interfaces with backend physics libraries (such as PhysX) through abstraction layers. Objects are represented as actors and components managed within a `PhysicsScene`.

| Entity / Component | Role | Key C++ Class / Files |
| :--- | :--- | :--- |
| **RigidBody** | Dynamic/Kinematic Actor | `RigidBody` [Source/Engine/Physics/Actors/RigidBody.h:14-14]() |
| **Collider** | Shape Geometry Provider | `Collider` [Source/Engine/Physics/Colliders/Collider.h:19-23]() |
| **CharacterController** | Constrained Player Movement | `CharacterController` [Source/Engine/Physics/Colliders/CharacterController.h:13-14]() |
| **BoxCollider / MeshCollider** | Specific Geometries | `BoxCollider`, `MeshCollider` [Source/Engine/Physics/Colliders/BoxCollider.h:1-10](), [Source/Engine/Physics/Colliders/MeshCollider.h:1-10]() |

Sources: [Source/Engine/Physics/Actors/RigidBody.h:14-14](), [Source/Engine/Physics/Colliders/Collider.h:19-23](), [Source/Engine/Physics/Colliders/CharacterController.h:13-14]()

---

## RigidBody Actor

The `RigidBody` actor represents physical objects driven by the simulation. It maintains a native `PxRigidDynamic` instance via `PhysicsBackend` and handles forces, torques, mass properties, and kinematic states.

### Simulation Modes and Data Flow
- **Dynamic**: Fully simulated by the physics engine, responding to gravity, forces, and collisions.
- **Kinematic**: Moved programmatically via transform updates, but exerts forces on colliding dynamic bodies.

```mermaid
graph TD
    RB["RigidBody"] -->|"invokes API"| PB["PhysicsBackend"]
    PB -->|"manages"| PxActor["PxRigidDynamic"]
    RB -->|"contains"| Col["Collider"]
    Col -->|"attaches shape"| PxActor
    PxActor -->|"synchronizes transform"| RB
```
Sources: [Source/Engine/Physics/Actors/RigidBody.cpp:10-29](), [Source/Engine/Physics/Actors/RigidBody.h:14-14]()

---

## Collider Components

The `Collider` class serves as the abstract base for all collision geometries [Source/Engine/Physics/Colliders/Collider.h:19-23](). Colliders attached to a `RigidBody` contribute shapes to that body; unattached colliders automatically generate a static physics actor (`_staticActor`) in the backend [Source/Engine/Physics/Colliders/Collider.cpp:165-187]().

### Subclasses and Geometries
- **BoxCollider**: Defines a rectangular prism using `_size` and computes an `OrientedBoundingBox` [Source/Engine/Physics/Colliders/BoxCollider.cpp:7-21]().
- **SphereCollider / CapsuleCollider**: Basic radial primitives.
- **MeshCollider**: Uses a `CollisionData` asset for convex or triangle meshes [Source/Engine/Physics/Colliders/MeshCollider.cpp:13-38]().
- **SplineCollider**: Dynamically deforms mesh geometry along a `Spline` component [Source/Engine/Physics/Colliders/SplineCollider.cpp:16-21]().

### Key Properties
- `IsTrigger`: When enabled (`_isTrigger = true`), the shape disables physical response and instead dispatches trigger entry/exit events [Source/Engine/Physics/Colliders/Collider.cpp:32-46]().
- `Material`: A `JsonAssetReference<PhysicalMaterial>` defining surface friction and restitution [Source/Engine/Physics/Colliders/Collider.h:87-88]().
- `Center`: Local offset vector transforming the local pose relative to the actor or attached rigid body [Source/Engine/Physics/Colliders/Collider.cpp:48-58]().

```mermaid
graph LR
    Collider["Collider"] -->|DerivedBy| Box["BoxCollider"]
    Collider -->|DerivedBy| Mesh["MeshCollider"]
    Collider -->|DerivedBy| Spline["SplineCollider"]
    Collider -->|Managed By| PhysicsBackend["PhysicsBackend"]
    Box -->|Calls| GetGeometry["BoxCollider::GetGeometry"]
    Mesh -->|Loads| CollisionData["CollisionData Asset"]
```
Sources: [Source/Engine/Physics/Colliders/Collider.h:19-89](), [Source/Engine/Physics/Colliders/BoxCollider.cpp:7-21](), [Source/Engine/Physics/Colliders/MeshCollider.cpp:13-38]()

---

## Specialized Physics Actors

### CharacterController
The `CharacterController` component implements capsule-based player movement with built-in slide-off, step climbing, and slope restrictions without relying on a full `RigidBody` component [Source/Engine/Physics/Colliders/CharacterController.h:8-14]().

- **Move**: Executes constrained kinematic motion through `PhysicsBackend::MoveController` and updates actor positioning [Source/Engine/Physics/Colliders/CharacterController.cpp:180-203]().
- **SimpleMove**: Accumulates gravity adjustments via `Time::GetCurrentSafe()` and processes movement steps [Source/Engine/Physics/Colliders/CharacterController.cpp:165-178]().
- **SlopeLimit & StepOffset**: Configures maximum traversable slope angles and stair step heights [Source/Engine/Physics/Colliders/CharacterController.cpp:59-72](), [Source/Engine/Physics/Colliders/CharacterController.cpp:105-121]().

Sources: [Source/Engine/Physics/Colliders/CharacterController.cpp:13-203](), [Source/Engine/Physics/Colliders/CharacterController.h:13-16]()

---

## Collision Filtering and Layers

Flax implements collision filtering using layer indices (0–31) mapped to bitmasks within `PhysicsSettings::LayerMasks`.

### Filtering Pipeline
1. `Collider::UpdateLayerBits()` queries the actor's layer ID and fetches the associated interaction mask [Source/Engine/Physics/Colliders/Collider.cpp:189-198]().
2. The mask is submitted to the physics engine via `PhysicsBackend::SetShapeFilterMask(_shape, mask0, mask1)` [Source/Engine/Physics/Colliders/Collider.cpp:197-197]().

Sources: [Source/Engine/Physics/Colliders/Collider.cpp:189-198]()

---

## Scene Queries

Physics queries allow raycasting, line casting, and shape overlapping against the physics world.

### RayCast Execution Flow
```mermaid
sequenceDiagram
    participant UserScript as "User Script/Code"
    participant ColliderClass as "Collider"
    participant PhysicsBack as "PhysicsBackend"
    
    UserScript->>ColliderClass: RayCast(origin, direction, hitInfo, maxDistance)
    ColliderClass->>PhysicsBack: RayCastShape(_shape, translation, orientation, origin, direction, hitInfo, maxDistance)
    PhysicsBack-->>ColliderClass: bool (Hit Result & Hit Info)
    ColliderClass-->>UserScript: Return Hit Status
```
Sources: [Source/Engine/Physics/Colliders/Collider.cpp:70-85]()

---

# Page: Vehicles and Cloth Simulation

# Vehicles and Cloth Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/Dedicated/MeshReferenceEditor.cs
- Source/Editor/Gizmo/GizmosCollection.cs
- Source/Editor/Tools/ClothPainting.cs
- Source/Editor/Tools/VertexPainting.cs
- Source/Engine/Physics/Actors/Cloth.cpp
- Source/Engine/Physics/Actors/Cloth.h
- Source/Engine/Physics/Actors/RigidBody.cpp
- Source/Engine/Physics/Actors/RigidBody.h
- Source/Engine/Physics/Actors/WheeledVehicle.cpp
- Source/Engine/Physics/Actors/WheeledVehicle.h
- Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp
- Source/Engine/Physics/Physics.cpp
- Source/Engine/Physics/Physics.h
- Source/Engine/Physics/PhysicsBackend.h
- Source/Engine/Physics/PhysicsBackendEmpty.cpp
- Source/Engine/Physics/PhysicsScene.h
- Source/Engine/Utilities/MeshDataCache.cs

</details>





This document covers the specialized physics actors for wheeled vehicles and soft-body cloth simulation in Flax Engine. These systems extend the base physics framework to provide realistic vehicle dynamics and cloth behavior through integration with PhysX Vehicle SDK and NvCloth respectively.

For information about rigid body physics and basic colliders, see [Rigid Bodies and Colliders](#8.2). For the underlying physics backend architecture, see [Physics Backend Architecture](#8.1).

---

## Purpose and Scope

The vehicle and cloth systems provide specialized physics simulation capabilities beyond standard rigid body dynamics:

- **Vehicle System**: Simulates wheeled vehicles with realistic suspension, steering, engine dynamics, and tire friction. Supports cars, trucks, tanks, and other wheeled vehicles.
- **Cloth System**: Simulates soft-body cloth using particle-based physics with fabric constraints, collisions, and per-vertex control through painting.

Both systems integrate with the core physics scene through `PhysicsBackend` and are enabled via compile-time flags (`WITH_VEHICLE` and `WITH_CLOTH`) [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:34-59]().

---

## Vehicle System Architecture

### Core Vehicle Classes

```mermaid
graph TB
    Actor["Actor<br/>(Engine/Level/Actor.h)"]
    RigidBody["RigidBody<br/>(Engine/Physics/Actors/RigidBody.h)"]
    WheeledVehicle["WheeledVehicle<br/>(Engine/Physics/Actors/WheeledVehicle.h)"]
    IPhysicsActor["IPhysicsActor<br/>interface"]
    IPhysicsDebug["IPhysicsDebug<br/>interface"]
    
    Actor -->|extends| RigidBody
    RigidBody -->|extends| WheeledVehicle
    RigidBody -.->|implements| IPhysicsActor
    WheeledVehicle -.->|implements| IPhysicsDebug
    
    PhysicsBackend["PhysicsBackend<br/>(Engine/Physics/PhysicsBackend.h)"]
    PhysXVehicleSDK["PxVehicleSDK<br/>(ThirdParty/PhysX)"]
    
    WheeledVehicle -->|"_vehicle (void*)"| PxVehicle["PxVehicleWheels*<br/>PhysX vehicle actor"]
    PhysicsBackend -->|"CreateVehicle()<br/>UpdateVehicles()"| PhysXVehicleSDK
    PxVehicle -.->|wrapped by| PhysXVehicleSDK
```

**Sources**: [Source/Engine/Physics/Actors/WheeledVehicle.h:14-18](), [Source/Engine/Physics/Actors/WheeledVehicle.cpp:18-22](), [Source/Engine/Physics/PhysicsBackend.h:216-220]()

The `WheeledVehicle` class inherits from `RigidBody` [Source/Engine/Physics/Actors/WheeledVehicle.h:14-14](), adding vehicle-specific physics on top of the base dynamic actor. The `_vehicle` pointer references a PhysX vehicle actor managed by the backend.

### Vehicle Drive Types

| Drive Type | Description | PhysX Type | Use Case |
|------------|-------------|------------|----------|
| **Drive4W** | Four-wheel drive | `PxVehicleDrive4W` | Standard cars, optimized for 4 wheels |
| **DriveNW** | N-wheel drive | `PxVehicleDriveNW` | Trucks, vehicles with >4 wheels (up to 20) |
| **NoDrive** | Non-drivable | `PxVehicleNoDrive` | Trailers, passive wheeled objects |
| **Tank** | Tank drive | `PxVehicleDriveTank` | Tanks with track-based steering |

**Sources**: [Source/Engine/Physics/Actors/WheeledVehicle.h:26-36](), [Source/Engine/Physics/Actors/WheeledVehicle.cpp:24-35](), [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:39-42]()

The drive type is selected via `_driveType` and determines how the vehicle responds to throttle, steering, and brake inputs. Tank drive supports two distinct modes (`Standard` and `Special`) for different track control schemes [Source/Engine/Physics/Actors/WheeledVehicle.h:41-47]().

### Wheel Configuration and State

```mermaid
graph LR
    subgraph "Wheel Configuration (WheeledVehicle::Wheel)"
        WheelSettings["Wheel Settings<br/>Mass, Radius, Width<br/>MaxSteerAngle, DampingRate<br/>MaxBrakeTorque, MaxHandBrakeTorque"]
        Collider["Collider Reference<br/>ScriptingObjectReference&lt;Collider&gt;"]
        Suspension["Suspension Settings<br/>SprungMassMultiplier<br/>DampingRate<br/>MaxRaise, MaxDrop<br/>ForceOffset"]
        Tire["Tire Settings<br/>LateralStiffness<br/>LongitudinalStiffness<br/>FrictionScale"]
    end
    
    subgraph "Wheel Runtime State (WheelData)"
        WheelCollider["Collider*<br/>Active collider reference"]
        LocalOrientation["Quaternion<br/>Local orientation"]
        State["WheelState<br/>Dynamic simulation state"]
    end
    
    subgraph "WheelState"
        IsInAir["bool IsInAir"]
        TireContact["TireContactCollider<br/>TireContactPoint<br/>TireContactNormal<br/>TireFriction"]
        Angles["SteerAngle<br/>RotationAngle"]
        SuspensionOffset["float SuspensionOffset"]
    end
    
    WheelSettings --> WheelCollider
    Collider --> WheelCollider
    WheelCollider --> State
    State --> IsInAir
    State --> TireContact
    State --> Angles
    State --> SuspensionOffset
```

**Sources**: [Source/Engine/Physics/Actors/WheeledVehicle.h:267-443](), [Source/Engine/Physics/Actors/WheeledVehicle.cpp:103-131]()

Each wheel in `_wheels` array has a corresponding entry in `_wheelsData` that tracks runtime state. The wheel collider must be a child actor of the vehicle. The `WheelState` is updated each physics tick during vehicle simulation.

### Vehicle Simulation Flow

```mermaid
sequenceDiagram
    participant Game as Game Logic
    participant Vehicle as WheeledVehicle
    participant Backend as PhysicsBackendPhysX
    participant Scene as ScenePhysX
    participant PhysX as PxVehicleWheels
    participant Raycast as WheelRaycastBatchQuery
    
    Note over Game,Raycast: Control Input (Per Frame)
    Game->>Vehicle: SetThrottle(value)
    Game->>Vehicle: SetSteering(value)
    Game->>Vehicle: SetBrake(value)
    Vehicle->>Vehicle: _throttle, _steering, _brake
    
    Note over Game,Raycast: Physics Update (FixedUpdate)
    Backend->>Scene: StartSimulateScene(dt)
    Scene->>Scene: UpdateVehicles(dt)
    
    loop For each active vehicle
        Scene->>PhysX: Update analog raw inputs
    end
    
    Scene->>Raycast: WheelRaycastBatchQuery
    Scene->>PhysX: PxVehicleSuspensionRaycasts
    Scene->>PhysX: PxVehicleUpdates(dt, gravity, frictions, vehicles)
```

**Sources**: [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:95-107](), [Source/Engine/Physics/Actors/WheeledVehicle.cpp:189-221](), [Source/Engine/Physics/PhysicsBackend.h:106-107]()

The vehicle simulation occurs in `ScenePhysX::UpdateVehicles()` during the physics step [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:106-106](). Input smoothing applies rise/fall rates from `DriveControlSettings` [Source/Engine/Physics/Actors/WheeledVehicle.h:127-187]() to create realistic control responses.

### Engine and Gearbox Settings

The `WheeledVehicle` actor includes `EngineSettings` and `GearboxSettings` to define the vehicle's powertrain characteristics.

#### Engine Settings

The `EngineSettings` struct [Source/Engine/Physics/Actors/WheeledVehicle.h:81-103]() defines properties such as:
- `MOI`: Moment of inertia of the engine.
- `MaxTorque`: Maximum torque available.
- `MaxRotationSpeed`: Maximum engine RPM.

These values are used by the PhysX vehicle SDK to simulate engine behavior. The `SetEngine` method updates these settings on the underlying PhysX vehicle [Source/Engine/Physics/Actors/WheeledVehicle.cpp:138-145]().

#### Gearbox Settings

The `GearboxSettings` struct (not fully shown in provided files, but implied by `SetGearbox` [Source/Engine/Physics/Actors/WheeledVehicle.cpp:165-172]()) would typically define:
- Gear ratios.
- Switch times between gears.
- Clutch characteristics.

The `SetGearbox` method updates these settings on the underlying PhysX vehicle [Source/Engine/Physics/Actors/WheeledVehicle.cpp:165-172]().

### Tank Controls

For `DriveTypes::Tank` vehicles, specific control inputs are available:
- `SetTankLeftThrottle()` and `SetTankRightThrottle()`: Control the throttle for the left and right tracks independently.
- `SetTankLeftBrake()` and `SetTankRightBrake()`: Control the brake for the left and right tracks independently.

These allow for precise control over tank movement and turning. The `DriveModes` enum [Source/Engine/Physics/Actors/WheeledVehicle.h:41-47]() further refines how these inputs translate to vehicle movement, with `Standard` and `Special` modes.

**Sources**: [Source/Engine/Physics/Actors/WheeledVehicle.h:41-47](), [Source/Engine/Physics/Actors/WheeledVehicle.cpp:211-215]()

---

## Cloth System Architecture

### Core Cloth Classes

```mermaid
graph TB
    Actor["Actor<br/>(Engine/Level/Actor.h)"]
    Cloth["Cloth<br/>(Engine/Physics/Actors/Cloth.h)"]
    IPhysicsDebug["IPhysicsDebug<br/>interface"]
    
    Actor -->|extends| Cloth
    Cloth -.->|implements| IPhysicsDebug
    
    PhysicsBackend["PhysicsBackend<br/>(Engine/Physics/PhysicsBackend.h)"]
    NvCloth["nv::cloth::Cloth<br/>(ThirdParty/NvCloth)"]
    Solver["nv::cloth::Solver<br/>Per-scene cloth solver"]
    
    Cloth -->|"_cloth (void*)"| NvCloth
    NvCloth -->|"managed by"| Solver
    
    ScenePhysX["ScenePhysX"]
    ScenePhysX -->|"ClothSolver"| Solver
    ScenePhysX -->|"ClothsList"| NvCloth
```

**Sources**: [Source/Engine/Physics/Actors/Cloth.h:15-20](), [Source/Engine/Physics/Actors/Cloth.cpp:22-30](), [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:100-103]()

The `Cloth` actor wraps an NvCloth `nv::cloth::Cloth` instance [Source/Engine/Physics/Actors/Cloth.cpp:32-35](). Each physics scene has a single `ClothSolver` that updates all cloth instances together [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:101-101]().

### Cloth Mesh and Particle System

The cloth references a mesh from its parent `ModelInstanceActor` [Source/Engine/Physics/Actors/Cloth.cpp:37-42](). During creation, vertex and index data are extracted to build the cloth particle system. The paint array (0-1 values per vertex) controls particle mobility - 0 means fixed, 1 means fully simulated [Source/Engine/Physics/Actors/Cloth.cpp:180-206]().

### Cloth Settings Structure

| Setting Category | Key Properties | Purpose |
|-----------------|----------------|---------|
| **ForceSettings** | GravityScale, Damping, LinearDrag | Controls response to forces [Source/Engine/Physics/Actors/Cloth.h:25-79]() |
| **CollisionSettings** | Friction, SceneCollisions, CCD | Collision behavior [Source/Engine/Physics/Actors/Cloth.h:84-123]() |
| **SimulationSettings** | SolverFrequency, CullDistance | Simulation quality and performance [Source/Engine/Physics/Actors/Cloth.h:128-164]() |
| **FabricSettings** | Stiffness, Compression, Stretch | Material behavior [Source/Engine/Physics/Actors/Cloth.h:169-210]() |

**Sources**: [Source/Engine/Physics/Actors/Cloth.h:25-210](), [Source/Engine/Physics/Actors/Cloth.cpp:67-101]()

### Cloth Painting System

The painting system allows per-vertex control of cloth behavior via the `ClothPaintingGizmo` [Source/Editor/Tools/ClothPainting.cs:84-106]().

```mermaid
graph TB
    subgraph "Paint Data"
        PaintArray["_paint (Array&lt;float&gt;)<br/>Per-vertex values 0-1"]
    end
    
    subgraph "Paint Tools (Editor)"
        ClothPaintingGizmo["ClothPaintingGizmo<br/>(Editor/Tools/ClothPainting.cs)"]
        BrushSettings["BrushSize, BrushStrength<br/>BrushFalloff, PaintValue"]
    end
    
    ClothPaintingGizmo -->|"PaintUpdate()"| PaintArray
    BrushSettings --> ClothPaintingGizmo
```

**Sources**: [Source/Engine/Physics/Actors/Cloth.cpp:175-180](), [Source/Editor/Tools/ClothPainting.cs:12-82]()

Paint values of 0 fix vertices in place, while 1 allows full simulation [Source/Editor/Tools/ClothPainting.cs:187-205](). The editor provides a brush-based painting tool with adjustable size, strength, and falloff [Source/Editor/Tools/ClothPainting.cs:18-59](). This tool is implemented as `VertexPaintingTab` in the editor, which uses `VertexPaintingGizmoMode` to handle the brush logic and apply changes to vertex data [Source/Editor/Tools/VertexPainting.cs:25-99](). Although the file is named `VertexPainting.cs`, it is used for cloth painting as well, by setting the `PaintMask` and `PaintColor` appropriately to modify the `_paint` array of the `Cloth` actor.

**Sources**: [Source/Editor/Tools/VertexPainting.cs:25-99](), [Source/Engine/Physics/Actors/Cloth.cpp:180-206]()

---

## PhysicsBackend Integration

### Vehicle Backend Interface

The `PhysicsBackend` provides the interface for vehicle lifecycle and configuration [Source/Engine/Physics/PhysicsBackend.h:216-262]().

```cpp
// Vehicle lifecycle (PhysicsBackend.h)
static void* CreateVehicle(WheeledVehicle* actor);
static void DestroyVehicle(void* vehicle, int32 driveType);
static void AddVehicle(void* scene, WheeledVehicle* actor);
static void RemoveVehicle(void* scene, WheeledVehicle* actor);
```

### Cloth Backend Interface

The backend handles cloth simulation settings and particle data locking/unlocking [Source/Engine/Physics/PhysicsBackend.h:263-295]().

```cpp
// Cloth configuration (PhysicsBackend.h)
static void SetClothForceSettings(void* cloth, const Cloth::ForceSettings* settings);
static void SetClothCollisionSettings(void* cloth, const Cloth::CollisionSettings* settings);
static void LockClothParticles(void* cloth);
static void UnlockClothParticles(void* cloth);
```

### PhysicsScene Integration

Both vehicle and cloth systems maintain per-scene data in `ScenePhysX` [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:82-113]().

```mermaid
graph TB
    PhysicsScene["PhysicsScene<br/>_scene (void*)"]
    ScenePhysX["ScenePhysX<br/>PxScene*"]
    
    PhysicsScene -->|casts to| ScenePhysX
    
    subgraph "ScenePhysX Data"
        VehicleList["WheelVehicles<br/>Array&lt;WheeledVehicle*&gt;"]
        ClothSolver["ClothSolver<br/>nv::cloth::Solver*"]
        ClothsList["ClothsList<br/>Array&lt;nv::cloth::Cloth*&gt;"]
    end
    
    ScenePhysX -->|contains| VehicleList
    ScenePhysX -->|contains| ClothSolver
    ScenePhysX -->|contains| ClothsList
```

**Sources**: [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:95-103](), [Source/Engine/Physics/PhysicsScene.h:45-48]()

Vehicles use a shared list for updates in the physics scene [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:96-96](). Cloths use a shared solver that processes all instances together [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:101-102]().

---

## Usage Patterns

### Creating a Vehicle

1. Add `WheeledVehicle` actor to scene [Source/Engine/Physics/Actors/WheeledVehicle.h:14-14]().
2. Configure drive type (`Drive4W`, `DriveNW`, `Tank`) [Source/Engine/Physics/Actors/WheeledVehicle.h:26-36]().
3. Configure wheel array with references to child colliders [Source/Engine/Physics/Actors/WheeledVehicle.cpp:103-131]().
4. Update input values each frame: `SetThrottle()`, `SetSteering()`, `SetBrake()` [Source/Engine/Physics/Actors/WheeledVehicle.cpp:189-215]().
5. For tanks, use `SetTankLeftThrottle()`, `SetTankRightThrottle()`, `SetTankLeftBrake()`, `SetTankRightBrake()` for track control.

### Creating Cloth

1. Add `Cloth` actor as child of `ModelInstanceActor` [Source/Engine/Physics/Actors/Cloth.cpp:37-42]().
2. Set mesh reference to point to parent's mesh [Source/Engine/Physics/Actors/Cloth.cpp:44-65]().
3. Optionally paint vertices to control particle constraints using the `ClothPainting` tool in the editor [Source/Editor/Tools/ClothPainting.cs:12-82]().
4. Cloth automatically deforms the mesh during rendering via `RunClothDeformer` [Source/Engine/Physics/Actors/Cloth.cpp:50-57]().

---

# Page: Animation System

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Surface/Archetypes/Animation.MultiBlend.cs
- Source/Editor/Surface/Archetypes/Animation.cs
- Source/Editor/Surface/Elements/EnumValue.cs
- Source/Editor/Surface/SurfaceControl.cs
- Source/Editor/Surface/Undo/EditNodeConnections.cs
- Source/Editor/Surface/VisjectSurfaceContext.Serialization.cs
- Source/Engine/Animations/Graph/AnimGraph.Base.cpp
- Source/Engine/Animations/Graph/AnimGraph.Custom.cpp
- Source/Engine/Animations/Graph/AnimGraph.cpp
- Source/Engine/Animations/Graph/AnimGraph.h
- Source/Engine/Animations/Graph/AnimGroup.Animation.cpp

</details>



The Animation System in Flax Engine provides a robust framework for character and object animation through a flexible, graph-based approach. It handles animation sampling, blending, state machines, and root motion extraction to create dynamic character movement and animation behaviors.

## Architecture Overview

The Animation System is built on several key components that work together to evaluate and apply animations to skeletal meshes. The system operates through a node-based graph evaluation model where `AnimGraphExecutor` processes `AnimGraph` assets to update `AnimGraphInstanceData`, which stores per-instance animation state.

### Core Class Hierarchy

Titles: Animation System Class Relationships
```mermaid
classDiagram
    class AnimGraph {
        +AssetReference~SkinnedModel~ BaseModel
        +uint32 Version
        +AnimGraphExecutor GraphExecutor
        +Array~AnimGraphParameter~ Parameters
        +AnimGraphNode* _rootNode
        +bool IsReady()
        +Load(ReadStream*)
    }
    
    class AnimGraphExecutor {
        +AnimGraph& _graph
        +RootMotionExtraction _rootMotionMode
        +int32 _skeletonNodesCount
        +void Update(AnimGraphInstanceData&, float)
        +Variant SampleAnimation()
        +Variant Blend()
        +void ProcessAnimation()
        +AnimGraphImpulse* GetEmptyNodes()
    }
    
    class AnimGraphNode {
        +int32 BucketIndex
        +AnimGraph* Graph
        +uint32 ID
        +uint16 TypeID
        +uint16 GroupID
        +Array~Variant~ Values
        +Array~AnimGraphBox~ Boxes
        +AdditionalData Data
        +AnimGraphImpulse* GetNodes()
    }
    
    class AnimGraphImpulse {
        +Array~Transform~ Nodes
        +Transform RootMotion
        +float Position
        +float Length
        +Transform GetNodeLocalTransformation()
        +Transform GetNodeModelTransformation()
    }
    
    class AnimGraphInstanceData {
        +uint32 Version
        +Transform RootTransform
        +Transform RootMotion
        +Array~AnimGraphParameter~ Parameters
        +Array~Bucket~ State
        +Array~Matrix~ NodesPose
        +ScriptingObject* Object
        +void Clear()
        +void ClearState()
        +void InvokeAnimEvents()
    }
    
    class AnimatedModel {
        +AssetReference~AnimationGraph~ AnimationGraph
        +AssetReference~SkinnedModel~ SkinnedModel
        +AnimGraphInstanceData GraphInstance
        +SkinnedMeshDrawData _skinningData
        +void UpdateAnimation()
        +void OnAnimationUpdated_Async()
        +void OnAnimationUpdated_Sync()
    }
    
    AnimGraph *-- AnimGraphNode
    AnimGraph --o AnimGraphExecutor
    AnimGraphExecutor --> AnimGraphInstanceData
    AnimGraphNode --> AnimGraphImpulse
    AnimGraphInstanceData o-- AnimGraphImpulse
    AnimatedModel --> AnimGraphInstanceData
    AnimatedModel --> AnimGraph
```

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.h:38-74]()
- [Source/Engine/Animations/Graph/AnimGraph.h:418-563]()
- [Source/Engine/Animations/Graph/AnimGraph.h:675-742]()
- [Source/Engine/Animations/Graph/AnimGraph.h:768-851]()
- [Source/Engine/Animations/Graph/AnimGraph.h:212-406]()
- [Source/Engine/Level/Actors/AnimatedModel.h:16-108]()

### Core Components

| Component | Purpose | Key Data |
|-----------|---------|----------|
| `AnimGraph` | Defines the structure of animations as a node graph | `BaseModel`, `Parameters`, `_rootNode`, `Version` |
| `AnimGraphExecutor` | Evaluates the graph to produce animated poses | `_graph`, `_rootMotionMode`, `_skeletonNodesCount` |
| `AnimGraphNode` | Individual processing nodes (samples, blends, state machines) | `TypeID`, `GroupID`, `Values`, `Boxes`, `BucketIndex` |
| `AnimGraphImpulse` | Container for skeleton node transformations | `Nodes` (Transform array), `RootMotion`, `Position`, `Length` |
| `AnimGraphInstanceData` | Per-instance runtime animation state | `Parameters`, `State` (buckets), `NodesPose`, `Version` |
| `AnimatedModel` | Actor that uses animation graphs | `AnimationGraph`, `GraphInstance`, `_skinningData` |

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.h:675-742]()
- [Source/Engine/Animations/Graph/AnimGraph.h:769-826]()
- [Source/Engine/Animations/Graph/AnimGraph.h:419-563]()
- [Source/Engine/Animations/Graph/AnimGraph.h:38-74]()
- [Source/Engine/Animations/Graph/AnimGraph.h:212-406]()
- [Source/Engine/Level/Actors/AnimatedModel.h:16-138]()

## Animation Graph

Animation Graphs define how animations are sampled, blended, and processed. They're structured as directed acyclic graphs where animation data flows from sources (animation clips) through processing nodes to outputs (final pose).

For details on the execution pipeline, see [Animation Graph Execution](#9.1).

### Animation Graph Nodes

Animation Graphs support various node types organized by GroupID and TypeID. The key groups are:

| GroupID | Group Name | Purpose |
|---------|------------|---------|
| 6 | Parameters | Get/set graph parameters |
| 7 | Tools | Utilities (time, curve sampling) |
| 9 | Animation | Core animation nodes |
| 13 | Custom | User-defined C# nodes |
| 16 | Function | Animation graph function calls |

#### Group 9: Animation Nodes

The main animation processing nodes:

| TypeID | Node Type | Purpose | Bucket Type |
|--------|-----------|---------|-------------|
| 1 | Output | Graph output node | None |
| 2 | Animation | Sample animation clip | `AnimationBucket` |
| 3 | Transform Bone (Local) | Modify bone in local space | None |
| 7 | Blend | Linear blend between poses | None |
| 12 | Multi Blend 1D | 1D blend space | `MultiBlendBucket` |
| 13 | Multi Blend 2D | 2D blend space | `MultiBlendBucket` |
| 20 | State | Animation state | `StateMachineBucket` |
| 21 | State Machine | State machine container | `StateMachineBucket` |

#### Node Bucket System

Many nodes require persistent state storage across frames. This is handled by the **Bucket System** ([Source/Engine/Animations/Graph/AnimGraph.h:212-287]()):

1. During graph load, nodes that require state allocate a bucket in the instance data.
2. Buckets are stored in `AnimGraphInstanceData::State` array.
3. For example, `MultiBlendBucket` stores time positions for multiple animations in a blend space ([Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:41-89]()).

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.h:212-287]()
- [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:14-89]()
- [Source/Editor/Surface/Archetypes/Animation.cs:16-29]()

## Blend Spaces and State Machines

Blend Spaces and State Machines provide high-level control over animation transitions and variations. For a deep dive into these systems, see [State Machines and Blending](#9.2).

### MultiBlend Implementation

The MultiBlend nodes use parameter inputs to interpolate between multiple animation clips. 
- **1D MultiBlend**: Interpolates based on a single scalar. The `MultiBlendInputs` struct ([Source/Engine/Animations/Graph/AnimGraph.h:144-155]()) and `AnimSampleData` ([Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:14-50]()) are used to manage the input animations and their properties. Sorting of blend points for 1D blending is handled by `SortMultiBlend1D` ([Source/Engine/Animations/Graph/AnimGraph.Base.cpp:132-137]()).
- **2D MultiBlend**: Uses triangulation to blend between points in a 2D plane ([Source/Engine/Animations/Graph/AnimGraph.Base.cpp:209-213]()).

### Animation State Machines

State Machines organize animations into states with transitions between them based on conditions. Transitions support various `AlphaBlendMode` types and durations ([Source/Engine/Animations/Graph/AnimGraph.h:121-164]()). The `AnimGraphStateTransition` class ([Source/Engine/Animations/Graph/AnimGraph.h:158-203]()) defines the properties of a transition, including its destination state, rule graph, flags, blend mode, and duration.

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.h:121-164]()
- [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:209-213]()
- [Source/Engine/Animations/Graph/AnimGraph.h:144-155]()
- [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:14-50]()
- [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:132-137]()
- [Source/Engine/Animations/Graph/AnimGraph.h:158-203]()

## Animation Sampling and Blending

The animation system samples animations at specific time positions and can blend multiple animations together with various techniques. 

### Animation Sampling Flow

Titles: Animation Sampling and Transformation Pipeline
```mermaid
flowchart TD
    Start["AnimGraphExecutor::Update"] --> CalcPos["AnimSampleData::BeforeSample"]
    CalcPos --> ProcessAnim["AnimGraphExecutor::ProcessAnimation"]
    ProcessAnim --> GetMapping["SkinnedModel::SkeletonMapping"]
    GetMapping --> SampleChannels["Evaluate Animation Channels"]
    SampleChannels --> BlendMode{"Blend Mode?"}
    BlendMode -->|Override| Replace["dstNode = srcNode * weight"]
    BlendMode -->|Add| Add["BlendAdditiveWeightedRotation"]
    Replace --> RootMotion["RootMotionExtraction"]
    Add --> RootMotion
    RootMotion --> Events["AnimGraphInstanceData::InvokeAnimEvents"]
    Events --> Normalize["NormalizeRotations"]
```

Sources:
- [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:41-62]()
- [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:93-113]()
- [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:116-184]()
- [Source/Engine/Animations/Graph/AnimGraph.cpp:87-110]()

### Root Motion

Root motion allows animations to drive character movement. The system supports `NoExtraction`, `Ignore`, and `Enable` modes ([Source/Engine/Animations/Graph/AnimGraph.h:100-116]()). The `RootMotionExtraction` enum defines these modes. The `AnimGraphImpulse` struct ([Source/Engine/Animations/Graph/AnimGraph.h:38-74]()) stores the extracted root motion.

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.h:100-116]()
- [Source/Engine/Animations/Graph/AnimGraph.h:38-74]()

## Animated Model and Components

The `AnimatedModel` actor is the primary component for rendering skinned meshes with animations. For details on skinning, components, and root motion application, see [Animated Model and Components](#9.3).

### Skinning Data Update

Skinning data is updated via `AnimatedModelRenderListExtension`, which batches bone matrix updates to the GPU using `GPUMemoryPass` ([Source/Engine/Level/Actors/AnimatedModel.cpp:28-91]()).

### Animated Model Pipeline

1. **UpdateAnimation()**: Triggered per-frame to request graph evaluation ([Source/Engine/Level/Actors/AnimatedModel.cpp:121-138]()).
2. **SetupSkinningData()**: Prepares bone buffers for the current skeleton ([Source/Engine/Level/Actors/AnimatedModel.cpp:140-151]()).
3. **PreInitSkinningData()**: Initializes the T-pose or default pose ([Source/Engine/Level/Actors/AnimatedModel.cpp:153-195]()).

Sources:
- [Source/Engine/Level/Actors/AnimatedModel.cpp:28-91]()
- [Source/Engine/Level/Actors/AnimatedModel.cpp:121-195]()
- [Source/Engine/Level/Actors/AnimatedModel.h:102-138]()

## Custom Animation Nodes

The animation system supports custom nodes written in C# to extend functionality. `AnimGraph` tracks these through `_customNodes` and registers for script reloading events to maintain graph integrity ([Source/Engine/Animations/Graph/AnimGraph.cpp:187-226]()). The `AnimGraph::InitCustomNode` function ([Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:152-213]()) handles the initialization of managed custom nodes, including fetching the C# type, methods (`Load`, `Evaluate`), and creating a managed instance. The `AnimGraphInternal_HasConnection` and `AnimGraphInternal_GetInputValue` internal calls ([Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:48-71]()) provide C# nodes access to graph connections and input values.

Sources:
- [Source/Engine/Animations/Graph/AnimGraph.cpp:187-226]()
- [Source/Engine/Animations/Graph/AnimGraph.h:172-175]()
- [Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:152-213]()
- [Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:48-71]()

---

# Page: Animation Graph Execution

# Animation Graph Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Surface/Archetypes/Animation.MultiBlend.cs
- Source/Editor/Surface/Archetypes/Animation.cs
- Source/Editor/Surface/Elements/EnumValue.cs
- Source/Editor/Surface/SurfaceControl.cs
- Source/Editor/Surface/Undo/EditNodeConnections.cs
- Source/Editor/Surface/VisjectSurfaceContext.Serialization.cs
- Source/Engine/Animations/Graph/AnimGraph.Base.cpp
- Source/Engine/Animations/Graph/AnimGraph.Custom.cpp
- Source/Engine/Animations/Graph/AnimGraph.cpp
- Source/Engine/Animations/Graph/AnimGraph.h
- Source/Engine/Animations/Graph/AnimGroup.Animation.cpp

</details>



## Overview

This document describes the runtime execution pipeline of the Animation Graph system. It covers how the engine evaluates animation graph nodes to produce skeletal poses, including node evaluation ordering, pose data flow, animation sampling, blending operations, and state management.

For information about the animation graph editor and visual scripting interface, see [Specialized Graph Editors](#6.3). For details on state machines and animation transitions, see [State Machines and Blending](#9.2). For the actor-level integration and skinning, see [Animated Model and Components](#9.3).

## Purpose and Scope

The animation graph execution system is responsible for:
- Evaluating animation graph nodes in dependency order to compute skeletal poses.
- Managing per-instance state (animation playback positions, state machine states, etc.) via a specialized **Bucket** system.
- Sampling animation data and blending multiple poses together.
- Extracting root motion from animations.
- Retargeting animations between different skeletons.

The execution happens asynchronously on worker threads during the engine's Update phase, coordinated by the `Animations` service.

## Execution Flow

The following diagram shows the high-level execution flow from an `AnimatedModel` actor requesting an animation update to the final pose being applied to the skinned mesh:

```mermaid
flowchart TB
    AnimModel["AnimatedModel::UpdateAnimation()"]
    AddQueue["Animations::AddToUpdate()"]
    TaskGraph["Animations::Execute()"]
    Job["Animations::Job()"]
    Executor["AnimGraphExecutor::Update()"]
    EatBox["eatBox() (recursive)"]
    ProcessNode["ProcessGroupAnimation()"]
    Sample["ProcessAnimation() / SampleAnimation()"]
    Blend["Blend()"]
    Result["AnimGraphImpulse (pose result)"]
    Sync["AnimatedModel::OnAnimationUpdated_Sync()"]
    Skinning["Calculate Final Bone Matrices"]
    
    AnimModel --> AddQueue
    AddQueue --> TaskGraph
    TaskGraph --> Job
    Job --> Executor
    Executor --> EatBox
    EatBox --> ProcessNode
    ProcessNode --> Sample
    ProcessNode --> Blend
    Sample --> Result
    Blend --> Result
    Result --> Sync
    Sync --> Skinning
    
    style Executor fill:none
    style Result fill:none
```

Sources: [Source/Engine/Animations/Graph/AnimGraph.cpp:221-336](), [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:855-1427]()

### Graph Evaluation

`AnimGraphExecutor::Update` initializes the execution context and evaluates the graph starting from the root output node. The evaluation uses a recursive "eat box" pattern inherited from the `VisjectExecutor` system, where evaluating a node's output box recursively evaluates all connected input boxes first.

Sources: [Source/Engine/Animations/Graph/AnimGraph.cpp:231-307](), [Source/Engine/Animations/Graph/AnimGraph.h:25-29]()

## Core Data Structures

### AnimGraphContext

The `AnimGraphContext` structure maintains the execution state during graph evaluation. It is stored in thread-local storage via `AnimGraphExecutor::Context` to ensure thread safety during parallel updates.

| Field | Type | Purpose |
|-------|------|---------|
| `DeltaTime` | `float` | Time delta for this update frame. |
| `CurrentFrameIndex` | `uint64` | Frame counter for caching and change detection. |
| `Data` | `AnimGraphInstanceData*` | Per-instance state (parameters, buckets, pose). |
| `PoseCache` | `Array<AnimGraphImpulse>` | Pool of pose buffers for reuse during evaluation. |
| `ValueCache` | `Dictionary<Box*, Value>` | Cached results to avoid re-evaluating nodes. |

Sources: [Source/Engine/Animations/Graph/AnimGraph.h:746-759](), [Source/Engine/Animations/Graph/AnimGraph.cpp:14-15]()

### AnimGraphImpulse

`AnimGraphImpulse` is the fundamental data container passed between animation nodes. It represents a complete skeletal pose.

```mermaid
classDiagram
    class AnimGraphImpulse {
        +Array~Transform~ Nodes
        +Transform RootMotion
        +float Position
        +float Length
        +GetNodeLocalTransformation(SkeletonData, int32)
        +SetNodeLocalTransformation(SkeletonData, int32, Transform)
        +GetNodeModelTransformation(SkeletonData, int32)
        +SetNodeModelTransformation(SkeletonData, int32, Transform, float)
    }
    
    class Transform {
        +Vector3 Translation
        +Quaternion Orientation
        +Float3 Scale
    }
    
    AnimGraphImpulse --> Transform : "contains array of"
```

- **Nodes**: Array of `Transform` structures, one per skeleton node, in local space [Source/Engine/Animations/Graph/AnimGraph.h:43]().
- **RootMotion**: Accumulated root motion delta to apply to the actor [Source/Engine/Animations/Graph/AnimGraph.h:48]().
- **Position/Length**: Metadata regarding the animation timeline in seconds [Source/Engine/Animations/Graph/AnimGraph.h:53-58]().

Sources: [Source/Engine/Animations/Graph/AnimGraph.h:38-74](), [Source/Engine/Animations/Graph/AnimGraph.cpp:16-55]()

### AnimGraphInstanceData

`AnimGraphInstanceData` holds a single animation graph instance playback data. It manages per-instance parameters and **Buckets**. Each bucket contains a state for a single graph node that requires persistent state information (e.g., current playback position for an animation node) [Source/Engine/Animations/Graph/AnimGraph.h:212-230]().

Sources: [Source/Engine/Animations/Graph/AnimGraph.h:212-230](), [Source/Engine/Animations/Graph/AnimGraph.cpp:57-79]()

## Node Evaluation Model

### Recursive Box Evaluation (eatBox)

Animation graphs use the Visject execution model where evaluating an output box triggers recursive evaluation of connected input boxes. This is implemented in `AnimGraphExecutor::eatBox`. It includes safety checks for call stack depth (limited by `ANIM_GRAPH_MAX_CALL_STACK`) [Source/Engine/Animations/Graph/AnimGraph.h:18]().

```mermaid
sequenceDiagram
    participant Executor as AnimGraphExecutor
    participant Box as VisjectGraphBox
    participant Node as AnimGraphNode
    
    Executor->>Executor: eatBox(box)
    Executor->>Box: GetParent<Node>()
    Executor->>Executor: Check ValueCache
    alt Cache Miss
        Executor->>Node: ProcessGroupXXX(box, node, value)
        Node-->>Executor: Computed Pose/Value
        Executor->>Executor: Store in ValueCache
    end
    Executor-->>Executor: Return Value
```

Sources: [Source/Engine/Animations/Graph/AnimGraph.cpp:293-306](), [Source/Engine/Visject/VisjectGraph.h:201-201]()

### Node Processing Dispatch

The executor uses a jump table `_perGroupProcessCall` to dispatch node processing based on the node's `GroupID`.

| Group ID | Handler Function | Purpose |
|----------|------------------|---------|
| 6 | `ProcessGroupParameters` | Parameter access (get/set). |
| 7 | `ProcessGroupTools` | Utilities (time, curves, math). |
| 9 | `ProcessGroupAnimation` | Core animation sampling and blending. |
| 13 | `ProcessGroupCustom` | Custom C# script nodes. |
| 16 | `ProcessGroupFunction` | Animation Graph Function calls. |

Sources: [Source/Engine/Animations/Graph/AnimGraph.cpp:223-228](), [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:855-1427]()

### Custom C# Nodes

The animation graph supports custom nodes implemented in C#. These nodes are processed by `AnimGraphExecutor::ProcessGroupCustom` [Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:82-133]().

```mermaid
sequenceDiagram
    participant CppExecutor as "AnimGraphExecutor::ProcessGroupCustom()"
    participant CppNode as "AnimGraphNode"
    participant CppContext as "InternalContext"
    participant CsObject as "Managed Custom Node Object"
    participant CsMethod as "Managed Method::Invoke()"

    CppExecutor->>CppNode: "Get node data (Data.Custom)"
    CppExecutor->>CppContext: "Prepare InternalContext"
    CppExecutor->>CsObject: "Retrieve managed object via GCHandle"
    CppExecutor->>CsMethod: "Invoke Evaluate method on managed object"
    CsMethod-->>CppExecutor: "Return result (MObject*)"
    CppExecutor->>CppExecutor: "Unbox result to Variant"
    CppExecutor->>CppExecutor: "Cache value"
```

The `InternalContext` structure bridges C++ and C# by providing access to graph data, executor, node, delta time, and managed instances of the base model and animated object [Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:32-34]().
C# methods like `AnimGraphInternal_HasConnection` and `AnimGraphInternal_GetInputValue` allow custom nodes to query graph connections and input values [Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:48-71]().

Sources: [Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:82-133](), [Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:32-34](), [Source/Engine/Animations/Graph/AnimGraph.Custom.cpp:48-71]()

## Animation Sampling and Blending

### Animation Sampling Process

Sampling is handled by `ProcessAnimation` and `SampleAnimation`. It calculates the new time position, samples the `Animation` asset, and applies it to an `AnimGraphImpulse`.

**Key steps:**
1. **Time Calculation**: `MultiBlendAnimData::BeforeSample` calculates the new time position based on `DeltaTime` and speed [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:134-155]().
2. **Asset Sampling**: The `Animation` asset is sampled at the calculated time.
3. **Skeleton Mapping**: The system uses `SkinnedModel::SkeletonMapping` to map animation bones to the model bones.
4. **Retargeting**: If skeletons differ, the `Retargeting` utility adjusts the pose [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:116-184]() (Note: The provided snippet does not contain the `Retargeting` utility, but it is mentioned in the original text and is a common animation system feature).
5. **Event Processing**: `AnimGraphInstanceData::AddAnimEvent` registers events encountered during the time delta [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:557-586]() (Note: The provided snippet does not contain `AddAnimEvent`, but it is mentioned in the original text).

Sources: [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:34-89](), [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:372-593](), [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:134-155]()

### Blending Operations

Blending combines multiple poses. `AnimGraphExecutor` supports linear blending and additive blending.
- **Linear Blend**: Uses `Transform::Lerp` across all skeleton nodes.
- **Additive Blend**: Adds the difference of an additive animation to a base pose.
- **Multi-Blend**: 1D and 2D blend spaces use weights to interpolate between multiple animation assets simultaneously. `MultiBlendInputs` stores the configuration for these blends, including range, speed, looping, and animation sources [Source/Engine/Animations/Graph/AnimGraph.h:144-155](). 1D blends sort indices by X location for optimized evaluation [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:126-132]().

Sources: [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:618-668](), [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:1315-1360](), [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:126-132](), [Source/Engine/Animations/Graph/AnimGraph.h:144-155]()

## Animation Events

Animation events (represented by `AnimEvent` and `AnimContinuousEvent`) are triggered during sampling.
- **Immediate Events**: `OnEvent` is called when the playback cursor passes a keyframe.
- **Continuous Events**: `OnBegin` and `OnEnd` are called when the playback enters or leaves the event's duration.
- **Dispatch**: Events are queued in `AnimGraphInstanceData::OutgoingEvents` and dispatched to the main thread via `InvokeAnimEvents` [Source/Engine/Animations/Graph/AnimGraph.cpp:87-110]().

Sources: [Source/Engine/Animations/Graph/AnimGraph.cpp:87-110](), [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:557-586]()

## Performance Considerations

- **Pose Caching**: `AnimGraphNode::GetNodes` retrieves a pose buffer from `AnimGraphContext::PoseCache` to avoid per-node allocations [Source/Engine/Animations/Graph/AnimGraph.cpp:159-168]().
- **Parallel Update**: The `Animations` service executes `AnimGraphExecutor::Update` across worker threads.
- **Bucket System**: Stateful data is packed into a contiguous memory block in `AnimGraphInstanceData::State` to improve cache locality [Source/Engine/Animations/Graph/AnimGraph.h:212-230]().

Sources: [Source/Engine/Animations/Graph/AnimGraph.cpp:159-185](), [Source/Engine/Animations/Graph/AnimGraph.h:212-230]()

---

# Page: State Machines and Blending

# State Machines and Blending

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/MaterialTemplates/Decal.shader
- Source/Editor/Surface/Archetypes/Animation.MultiBlend.cs
- Source/Editor/Surface/Archetypes/Animation.StateMachine.cs
- Source/Editor/Surface/Archetypes/Animation.cs
- Source/Editor/Surface/Archetypes/Material.cs
- Source/Editor/Surface/Archetypes/Tools.cs
- Source/Editor/Surface/Constants.cs
- Source/Editor/Surface/Elements/Box.cs
- Source/Editor/Surface/Elements/EnumValue.cs
- Source/Editor/Surface/Elements/InputBox.cs
- Source/Editor/Surface/Elements/OutputBox.cs
- Source/Editor/Surface/ResizableSurfaceNode.cs
- Source/Editor/Surface/SurfaceComment.cs
- Source/Editor/Surface/SurfaceControl.cs
- Source/Editor/Surface/SurfaceNode.cs
- Source/Editor/Surface/SurfaceRootControl.cs
- Source/Editor/Surface/SurfaceStyle.cs
- Source/Editor/Surface/Undo/EditNodeConnections.cs
- Source/Editor/Surface/VisjectSurface.CopyPaste.cs
- Source/Editor/Surface/VisjectSurface.Draw.cs
- Source/Editor/Surface/VisjectSurface.Input.cs
- Source/Editor/Surface/VisjectSurface.cs
- Source/Editor/Surface/VisjectSurfaceContext.Serialization.cs
- Source/Editor/Surface/VisjectSurfaceContext.cs
- Source/Engine/Animations/Graph/AnimGraph.Base.cpp
- Source/Engine/Animations/Graph/AnimGraph.Custom.cpp
- Source/Engine/Animations/Graph/AnimGraph.cpp
- Source/Engine/Animations/Graph/AnimGraph.h
- Source/Engine/Animations/Graph/AnimGroup.Animation.cpp
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp
- Source/Engine/UI/GUI/Special/RadialMenu.cs

</details>



**Purpose**: This page documents the technical implementation of animation state machines, multi-blend systems (1D/2D), and advanced sampling techniques within the Flax Engine animation graph. It covers the data structures for state transitions, the mathematics of blend spaces, and the retargeting system for cross-skeleton animation.

---

## Animation State Machines

State machines in Flax are implemented as specialized nodes within the `AnimGraph` that manage a collection of states (sub-graphs) and transitions.

### Data Structures and Storage

State machines use a "Bucket" system to store per-instance playback data, such as the current state index and transition progress, without modifying the shared graph asset.

| Class/Struct | Purpose |
| :--- | :--- |
| `AnimGraphNode` | The container for the state machine node itself (`GroupID: 9`, `TypeID: 20` for State, `TypeID: 34` for Any State). [Source/Engine/Animations/Graph/AnimGraph.cpp:149-152]() |
| `StateMachineBucket` | Stores the current state, active transition index, and blend position for an instance. [Source/Engine/Animations/Graph/AnimGraph.h:212-230]() |
| `AnimGraphStateTransition` | Defines the destination state, rule sub-graph, blend mode, and duration. [Source/Engine/Animations/Graph/AnimGraph.h:178-203]() |
| `AnimSubGraph` | Represents the logic inside a single state or a transition rule. [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:12-38]() |

**State Machine Entity Mapping**

```mermaid
graph TD
    subgraph "Code Space (C++)"
        Node["AnimGraphNode (GroupID: 9, TypeID: 20/34)"]
        Bucket["AnimGraphInstanceData::StateMachineBucket"]
        Transition["AnimGraphStateTransition"]
        SubGraph["AnimSubGraph"]
    end

    subgraph "Logic Space"
        CurrentState["Current Active State"]
        BlendAlpha["Transition Progress (0-1)"]
        Rule["Boolean Condition"]
    end

    Node -->|owns| SubGraph
    Node -->|references| Transition
    Bucket -->|tracks| CurrentState
    Bucket -->|tracks| BlendAlpha
    Transition -->|evaluates| Rule
```
Sources: [Source/Engine/Animations/Graph/AnimGraph.h:178-203](), [Source/Engine/Animations/Graph/AnimGraph.h:212-230](), [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:12-38](), [Source/Engine/Animations/Graph/AnimGraph.cpp:149-152]()

### Transition Logic and Rules

Transitions are evaluated every frame by the `AnimGraphExecutor`. A transition is triggered if its `RuleGraph` evaluates to `true` or if the `UseDefaultRule` flag is set (triggering at the end of an animation).

**Transition Flags**
- `Enabled`: If true, the transition is active and can be taken. [Source/Engine/Animations/Graph/AnimGraph.h:168]()
- `Solo`: If true, other transitions from the same state are ignored if this one is valid. [Source/Engine/Animations/Graph/AnimGraph.h:169]()
- `UseDefaultRule`: Automatically transitions when the source animation reaches its end minus the blend duration. [Source/Engine/Animations/Graph/AnimGraph.h:170]()
- `InterruptionRuleRechecking`: Allows the state machine to switch to a new state even while a blend is already in progress. [Source/Engine/Animations/Graph/AnimGraph.h:171]()
- `InterruptionInstant`: If true, the transition happens instantly without blending. [Source/Engine/Animations/Graph/AnimGraph.h:172]()
- `InterruptionSourceState`: If true, the transition can interrupt the source state. [Source/Engine/Animations/Graph/AnimGraph.h:173]()
- `InterruptionDestinationState`: If true, the transition can interrupt the destination state. [Source/Engine/Animations/Graph/AnimGraph.h:174]()

Sources: [Source/Engine/Animations/Graph/AnimGraph.h:166-176]()

---

## Multi-Blend Systems (1D and 2D)

Multi-blend nodes (Blend Spaces) allow for smooth interpolation between multiple animations based on one or two input parameters (e.g., Speed, Direction). The `MultiBlendInputs` struct [Source/Engine/Animations/Graph/AnimGraph.h:143-155]() defines the common parameters for these nodes, such as `Range`, `Speed`, `Loop`, `StartTime`, and `Sources` for animations.

### Multi-Blend 1D
Animations are sorted along a single axis (X). The system finds the two animations flanking the current input value and performs a linear blend.
- **Sorting**: Animations are sorted by their X coordinate during node loading using `SortMultiBlend1D`. [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:141-142]()
- **Evaluation**: Uses the `MultiBlendBucket` to track time positions for each contributing animation to ensure synchronized playback. [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:165-178]()

Sources: [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:141-142](), [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:165-178]()

### Multi-Blend 2D
Animations are placed on a 2D Cartesian plane. The engine uses **Delaunay Triangulation** to create a mesh of triangles between these points.

**Evaluation Process**:
1. **Triangulation**: Performed at load time via `Delaunay2D::Triangulate`. [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:200-201]()
2. **Point Location**: At runtime, the engine finds which triangle contains the current 2D input point.
3. **Barycentric Coordinates**: Calculates weights for the three vertices (animations) of the triangle.
4. **Sampling**: Samples all three animations and blends them using the calculated weights.

The `BlendPointsEditor` class [Source/Editor/Surface/Archetypes/Animation.MultiBlend.cs:20-28]() provides the editor UI for defining blend points in 1D and 2D blend spaces. It handles user interaction for moving blend points and updating their positions.

Sources: [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:193-201](), [Source/Editor/Surface/Archetypes/Animation.MultiBlend.cs:20-28]()

### MultiBlend Animation Sources
The `MultiBlendAnimationSources` enum [Source/Engine/Animations/Graph/AnimGraph.h:121-132]() defines how animations are provided to multi-blend nodes:
- `Default`: Animations are directly assigned to each blend point within the node's properties. [Source/Engine/Animations/Graph/AnimGraph.h:126]()
- `InputAnimations`: The node exposes input pins, allowing external animations to be plugged into each blend point. This is useful for dynamic animation selection, e.g., based on character gender. [Source/Engine/Animations/Graph/AnimGraph.h:129-132]()

The `MultiBlendInputs::ComputeMultiBlendLength` method [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:80-124]() calculates the total length of the blend space by considering the lengths of all contributing animations and their speeds.

Sources: [Source/Engine/Animations/Graph/AnimGraph.h:121-132](), [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:80-124]()

---

## Animation Sampling and Retargeting

### RetargetSkeletonPose
Retargeting allows animations authored for a `SourceSkeleton` to be applied to a `TargetSkeleton` with different proportions or bone hierarchies. The `RetargetSkeletonPose` function [Source/Engine/Animations/Graph/AnimGraph.cpp:12]() is responsible for this process.

**The Retargeting Algorithm**:
1. **Coordinate Space Conversion**: The source animation pose is converted from local space to world space relative to the source skeleton's T-pose.
2. **Bind Pose Alignment**: The target skeleton's world-space bind pose is used as the new reference.
3. **Local Transformation Extraction**: The world-space difference is transformed back into the local space of the target skeleton's parent node.

```mermaid
graph LR
    SourcePose["Source Node Local (Transform)"] --> World["World Space (Source T-Pose)"]
    World --> Diff["Relative to Target T-Pose"]
    Diff --> ParentLocal["Target Parent Local Space"]
    ParentLocal --> Result["Final Retargeted Local (Transform)"]
```
Sources: [Source/Engine/Animations/Graph/AnimGraph.cpp:12-26]()

### Root Motion Extraction
Root motion is the process of extracting the movement of the "root" bone and applying it to the `Actor` transform instead of the skeleton. The `RootMotionExtraction` enum [Source/Engine/Animations/Graph/AnimGraph.h:99-116]() defines the available modes.

**Extraction Modes**:
- `NoExtraction`: Root bone moves normally in the local space of the actor. [Source/Engine/Animations/Graph/AnimGraph.h:105]()
- `Ignore`: Root bone transformation is discarded (the character stays in place). [Source/Engine/Animations/Graph/AnimGraph.h:109]()
- `Enable`: Root bone transformation is removed from the skeleton and applied to the `AnimatedModel` actor's world transform. [Source/Engine/Animations/Graph/AnimGraph.h:113]()

The `AnimGraphImpulse` struct [Source/Engine/Animations/Graph/AnimGraph.h:38-74]() contains the `RootMotion` field [Source/Engine/Animations/Graph/AnimGraph.h:48]() which stores the extracted root motion to be applied.

Sources: [Source/Engine/Animations/Graph/AnimGraph.h:99-116](), [Source/Engine/Animations/Graph/AnimGraph.h:48]()

---

## Custom Nodes and Extensibility

The `AnimGraph` supports custom nodes defined in C++. This allows developers to implement specialized blending logic or IK (Inverse Kinematics) solvers.

### Custom Node Implementation
1. **Registration**: Custom nodes are registered in the `AnimGraph` during loading. [Source/Engine/Animations/Graph/AnimGraph.cpp:192]()
2. **Bucket Allocation**: If the node requires state, it uses `ADD_BUCKET` to reserve space in the `AnimGraphInstanceData`. [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:134-137]()
3. **Evaluation**: The `AnimGraphExecutor` calls the custom processing function associated with the node's `GroupID`. [Source/Engine/Animations/Graph/AnimGraph.h:25-29]()

**Evaluation Data Flow**
```mermaid
graph TD
    Executor["AnimGraphExecutor::Update"] -->|Calls| eatBox["AnimGraphExecutor::eatBox(Node*)"]
    eatBox -->|Group Check| Process["Per-Group Process Call"]
    Process -->|Access| Bucket["AnimGraphInstanceData::Bucket"]
    Process -->|Output| Impulse["AnimGraphImpulse (Pose)"]
```
Sources: [Source/Engine/Animations/Graph/AnimGraph.cpp:192](), [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:134-137](), [Source/Engine/Animations/Graph/AnimGraph.h:25-29]()

### State Management via Buckets
To maintain performance and avoid per-frame allocations, all stateful data is stored in a contiguous array of `Buckets` within `AnimGraphInstanceData`. [Source/Engine/Animations/Graph/AnimGraph.h:212-226]()

| Bucket Type | Data Tracked | Initializer |
| :--- | :--- | :--- |
| `AnimationBucket` | `TimePosition`, `LastUpdateFrame` | `AnimationBucketInit` |
| `MultiBlendBucket` | `TimePositions[]`, `Animations[]` | `MultiBlendBucketInit` |
| `StateMachineBucket` | `CurrentState`, `ActiveTransitionIndex` | `StateMachineBucketInit` |
| `SlotBucket` | `TimePosition`, `BlendIn/OutPosition` | `SlotBucketInit` |

Sources: [Source/Engine/Animations/Graph/AnimGraph.h:212-250](), [Source/Engine/Animations/Graph/AnimGraph.Base.cpp:82-124]()

---

# Page: Animated Model and Components

# Animated Model and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/Items/ScriptItem.cs
- Source/Editor/Modules/SceneModule.cs
- Source/Editor/States/PlayingState.cs
- Source/Editor/Utilities/DuplicateScenes.cs
- Source/Editor/Windows/Assets/AnimationGraphWindow.cs
- Source/Editor/Windows/Assets/MaterialWindow.cs
- Source/Editor/Windows/Assets/ParticleEmitterWindow.cs
- Source/Editor/Windows/PluginsWindow.cs
- Source/Engine/Animations/Animations.cpp
- Source/Engine/Animations/Animations.h
- Source/Engine/Animations/InverseKinematics.cpp
- Source/Engine/Content/Assets/AnimationGraph.cpp
- Source/Engine/Content/Assets/AnimationGraph.h
- Source/Engine/Content/Assets/AnimationGraphFunction.cpp
- Source/Engine/Content/Assets/AnimationGraphFunction.h
- Source/Engine/Content/Assets/Material.cpp
- Source/Engine/Content/Assets/Material.h
- Source/Engine/Content/Assets/MaterialInstance.cpp
- Source/Engine/Content/Assets/MaterialInstance.h
- Source/Engine/Content/Assets/RawDataAsset.cpp
- Source/Engine/Content/Assets/RawDataAsset.h
- Source/Engine/Engine/Engine.cpp
- Source/Engine/Engine/Engine.h
- Source/Engine/Engine/Time.cpp
- Source/Engine/Engine/Time.h
- Source/Engine/Foliage/Config.h
- Source/Engine/Foliage/Foliage.cpp
- Source/Engine/Foliage/Foliage.h
- Source/Engine/Foliage/FoliageInstance.h
- Source/Engine/Foliage/FoliageType.cpp
- Source/Engine/Foliage/FoliageType.h
- Source/Engine/Graphics/Materials/MaterialInfo.h
- Source/Engine/GraphicsDevice/WebGPU/GraphicsDeviceWebGPU.Build.cs
- Source/Engine/GraphicsDevice/WebGPU/RenderToolsWebGPU.cpp
- Source/Engine/GraphicsDevice/WebGPU/RenderToolsWebGPU.h
- Source/Engine/Level/Actors/AnimatedModel.cpp
- Source/Engine/Level/Actors/AnimatedModel.h
- Source/Engine/Level/Actors/ModelInstanceActor.cpp
- Source/Engine/Level/Actors/ModelInstanceActor.h
- Source/Engine/Level/Actors/SplineModel.cpp
- Source/Engine/Level/Actors/SplineModel.h
- Source/Engine/Level/Actors/StaticModel.cpp
- Source/Engine/Level/Actors/StaticModel.h
- Source/Engine/Level/Scene/SceneCSGData.cpp
- Source/Engine/Level/Scene/SceneRendering.cpp
- Source/Engine/Level/Scene/SceneRendering.h
- Source/Engine/Main/Web/main.cpp
- Source/Engine/Navigation/NavMeshData.cpp
- Source/Engine/Navigation/NavMeshData.h
- Source/Engine/Particles/ParticleEmitter.cpp
- Source/Engine/Particles/ParticleEmitter.h
- Source/Engine/Particles/ParticleEmitterFunction.cpp
- Source/Engine/Particles/ParticlesData.cpp
- Source/Engine/Particles/ParticlesData.h
- Source/Engine/Renderer/Utils/BitonicSort.cpp
- Source/Engine/Renderer/Utils/BitonicSort.h
- Source/Engine/Scripting/Plugins/PluginManager.cs
- Source/Engine/UI/TextRender.cpp

</details>



## Purpose and Scope

This page documents the `AnimatedModel` actor class, which is the primary runtime component for rendering animated skinned meshes. It covers how `AnimatedModel` integrates with the animation graph system, manages skeletal transformations, applies root motion, and handles animation events. It also details the `SkinnedModel` asset, the `Animations` service that drives per-frame updates, and advanced features like blend shapes and bone sockets.

**Sources:** [Source/Engine/Level/Actors/AnimatedModel.h:1-528](), [Source/Engine/Level/Actors/AnimatedModel.cpp:1-1637]()

---

## AnimatedModel Actor Overview

The `AnimatedModel` class extends `ModelInstanceActor` to provide skeletal animation playback and rendering. It combines three main elements:

| Element | Type | Purpose |
|---------|------|---------|
| **SkinnedModel** | `AssetReference<SkinnedModel>` | Defines the mesh geometry and skeleton structure [Source/Engine/Level/Actors/AnimatedModel.h:115]() |
| **AnimationGraph** | `AssetReference<AnimationGraph>` | Controls which animations play and how they blend [Source/Engine/Level/Actors/AnimatedModel.h:121]() |
| **GraphInstance** | `AnimGraphInstanceData` | Stores per-instance runtime state (parameters, playback position, etc.) [Source/Engine/Level/Actors/AnimatedModel.h:233]() |

The actor maintains two key data structures for animation state:
- **GraphInstance.NodesPose**: Final per-node transformations in local space [Source/Engine/Level/Actors/AnimatedModel.cpp:300-311]().
- **_bones**: Manages GPU-uploadable bone transformation matrices (`Matrix3x4`) [Source/Engine/Level/Actors/AnimatedModel.h:98]().

**Sources:** [Source/Engine/Level/Actors/AnimatedModel.h:95-121](), [Source/Engine/Level/Actors/AnimatedModel.cpp:300-311]()

---

### AnimatedModel Component Architecture

The following diagram maps the high-level actor concepts to the specific code entities used in the Flax Engine animation pipeline.

```mermaid
graph TB
    AnimatedModel["AnimatedModel<br/>(Actor)"]
    SkinnedModelAsset["SkinnedModel Asset<br/>(Skeleton + Meshes)"]
    AnimGraphAsset["AnimationGraph Asset<br/>(State Machines + Blend Logic)"]
    GraphInstance["GraphInstance<br/>(AnimGraphInstanceData)"]
    SkinnedBones["_bones<br/>(AnimatedModel::SkinnedBones)"]
    
    AnimatedModel -->|"SkinnedModel"| SkinnedModelAsset
    AnimatedModel -->|"AnimationGraph"| AnimGraphAsset
    AnimatedModel -->|"GraphInstance"| GraphInstance
    AnimatedModel -->|"_bones"| SkinnedBones
    
    GraphInstance -->|"Parameters"| Parameters["AnimGraphParameter[]"]
    GraphInstance -->|"NodesPose"| NodesPose["Array&lt;Matrix&gt;"]
    GraphInstance -->|"State"| StateBuckets["Array&lt;byte&gt;"]
    
    SkinnedBones -->|"GlobalBufferOffset"| GlobalBufferOffset["uint32"]
    SkinnedBones -->|"BonesCount"| BonesCount["uint16"]
    
    SkinnedModelAsset -->|"Skeleton"| SkeletonData["SkeletonData"]
    SkeletonData -->|"Bones"| Bones["Array&lt;SkeletonBone&gt;"]
    SkeletonData -->|"Nodes"| Nodes["Array&lt;SkeletonNode&gt;"]
```

**Sources:** [Source/Engine/Level/Actors/AnimatedModel.h:98-121](), [Source/Engine/Content/Assets/SkinnedModel.h:126-130](), [Source/Engine/Level/Actors/AnimatedModel.h:81-95]()

---

## Animation Update Pipeline

Animation updates are coordinated by the `Animations` service and the `AnimationsSystem` which runs as a `TaskGraphSystem` during the engine update loop [Source/Engine/Animations/Animations.cpp:13-36]().

### Update Scheduling

The `AnimatedModel::UpdateAnimation()` method is called every frame. Based on the `UpdateMode` property, it decides whether to request an animation update via the global `Animations` service [Source/Engine/Level/Actors/AnimatedModel.cpp:250-267]().

| Mode | Behavior |
|------|----------|
| **Auto** | Automatic updates based on distance/visibility [Source/Engine/Level/Actors/AnimatedModel.h:47](). |
| **EveryUpdate** | Update every game frame [Source/Engine/Level/Actors/AnimatedModel.h:52](). |
| **EverySecondUpdate** | Update every second game update [Source/Engine/Level/Actors/AnimatedModel.h:57](). |
| **EveryFourthUpdate** | Update every fourth game update [Source/Engine/Level/Actors/AnimatedModel.h:62](). |
| **Manual** | Updated only via script calls [Source/Engine/Level/Actors/AnimatedModel.h:67](). |
| **Never** | No automatic updates [Source/Engine/Level/Actors/AnimatedModel.h:72](). |

When an update is required, the actor is added to the `UpdateList` using `Animations::AddToUpdate(this)` [Source/Engine/Animations/Animations.cpp:172-176]().

**Sources:** [Source/Engine/Level/Actors/AnimatedModel.h:40-72](), [Source/Engine/Level/Actors/AnimatedModel.cpp:250-267](), [Source/Engine/Animations/Animations.cpp:172-176]()

---

### Three-Phase Update System

The `AnimationsSystem` processes all registered `AnimatedModel` actors in a multi-threaded pipeline.

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant AnimSys as "AnimationsSystem"
    participant Worker as "Worker Threads"
    participant Model as "AnimatedModel"
    
    Note over Main,Model: Frame Start
    Main->>Model: UpdateAnimation()
    Model->>AnimSys: AddToUpdate(this)
    
    Note over Main,Model: Execute Phase (Async)
    AnimSys->>Worker: DispatchJob(AnimationsSystem::Job)
    Worker->>Model: Job()
    Model->>Model: SetupSkinningData()
    Model->>Model: AnimGraphExecutor::Update()
    Model->>Model: OnAnimationUpdated_Async()
    Note over Model: Calculate bone matrices<br/>Update bounds
    
    Note over Main,Model: PostExecute Phase (Main Thread)
    AnimSys->>Main: PostExecute()
    Main->>Model: InvokeAnimEvents()
    Main->>Model: OnAnimationUpdated_Sync()
    Note over Model: Update sockets<br/>Apply root motion
```

**Sources:** [Source/Engine/Animations/Animations.cpp:85-170](), [Source/Engine/Level/Actors/AnimatedModel.cpp:250-267]()

---

## Skinning and Mesh Data

### SkinnedModel and SkinnedMesh

A `SkinnedModel` is a binary asset containing the skeleton hierarchy and one or more `SkinnedMesh` objects [Source/Engine/Content/Assets/SkinnedModel.cpp:29-34](). 

- **Skeleton**: A tree of `SkeletonNode` objects defining the transform hierarchy [Source/Engine/Graphics/Models/SkinnedMesh.cpp:152-160]().
- **Bones**: `SkeletonBone` objects that map a specific node to a mesh deformation matrix using an `OffsetMatrix` [Source/Engine/Level/Actors/AnimatedModel.cpp:316-324]().
- **Vertices**: Unlike static meshes, skinned vertices include `BlendIndices` and `BlendWeights` (usually 4 bones per vertex) [Source/Engine/Graphics/Models/SkinnedMesh.cpp:22-31]().

### Skinning Data Update

The GPU skinning data is managed by the `AnimatedModelRenderListExtension` class. During the async update phase, `AnimatedModel` calculates the final bone matrices:

1. **Node Pose**: The animation graph outputs a local-space `Matrix` for every node in `GraphInstance.NodesPose` [Source/Engine/Level/Actors/AnimatedModel.cpp:300-311]().
2. **Matrix Concatenation**: For every bone, the engine multiplies the bone's `OffsetMatrix` (inverse bind pose) by the animated node's world-space transformation [Source/Engine/Level/Actors/AnimatedModel.cpp:316-324]().
3. **GPU Upload**: The resulting `Matrix3x4` matrices are stored in a global buffer managed by `AnimatedModelRenderListExtension`. This extension handles allocation, deallocation, and batched GPU updates of bone matrices for all animated models in the scene [Source/Engine/Level/Actors/AnimatedModel.cpp:31-182]().

**Sources:** [Source/Engine/Level/Actors/AnimatedModel.cpp:31-182](), [Source/Engine/Graphics/Models/SkinnedMesh.cpp:22-31]()

---

## Root Motion and Animation Events

### Root Motion

Root motion extracts the translation and rotation of the root bone and applies it to the actor's transform instead of the skeleton.

- **Extraction**: During animation sampling, the delta transform of the root node is calculated and stored in `GraphInstance.RootMotion`.
- **Application**: In the sync update phase, `ApplyRootMotion` is called. If a `RootMotionTarget` actor is assigned, the motion is applied to that actor; otherwise, it is applied to the `AnimatedModel` itself [Source/Engine/Level/Actors/AnimatedModel.h:184-188](), [Source/Engine/Level/Actors/AnimatedModel.cpp:340-355]().

### Animation Events

Animation events (`AnimEvent`) are markers in the timeline that trigger logic.

- **AnimEvent**: Single-frame triggers [Source/Engine/Animations/Animations.cpp:61-64]().
- **AnimContinuousEvent**: Duration-based events with `OnBegin`, `OnEvent`, and `OnEnd` callbacks [Source/Engine/Animations/Animations.cpp:66-69]().
- **Processing**: Events are collected during graph evaluation and invoked on the main thread via `GraphInstance.InvokeAnimEvents()` to ensure thread safety for gameplay scripts [Source/Engine/Animations/Animations.cpp:161]().

**Sources:** [Source/Engine/Animations/Animations.cpp:61-69](), [Source/Engine/Animations/Animations.cpp:161](), [Source/Engine/Level/Actors/AnimatedModel.h:184-188](), [Source/Engine/Level/Actors/AnimatedModel.cpp:340-355]()

---

## Advanced Components

### Blend Shapes

`AnimatedModel` supports morph targets (blend shapes) for per-vertex deformation. Weights are managed via `SetBlendShapeWeight(String name, float weight)` [Source/Engine/Level/Actors/AnimatedModel.h:92](). These weights are used by the `MeshDeformation` system to update vertex positions before rendering [Source/Engine/Level/Actors/AnimatedModel.cpp:239-241]().

### Bone Sockets

`BoneSocket` is a helper component that can be attached to an `AnimatedModel`. It allows other actors or components to be "parented" to a specific bone in the skeleton. The `AnimatedModel` updates socket transforms in `UpdateSockets()` during the sync phase [Source/Engine/Level/Actors/AnimatedModel.cpp:358]().

### Inverse Kinematics (IK)

While the `AnimGraph` handles most IK logic (e.g., via Aim IK or Two Bone IK nodes), `AnimatedModel` provides API access to manipulate the pose manually:
- **GetCurrentPose**: Retrieves the current animated pose for external IK solvers or debugging [Source/Engine/Level/Actors/AnimatedModel.cpp:361-379]().
- **SetNodeTransformation**: Allows manual override of skeletal node transforms at runtime.

**Sources:** [Source/Engine/Level/Actors/AnimatedModel.cpp:361-379](), [Source/Engine/Level/Actors/AnimatedModel.h:92](), [Source/Engine/Level/Actors/AnimatedModel.cpp:239-241]()

---

# Page: Networking System

# Networking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Networking/Drivers/ENetDriver.cpp
- Source/Engine/Networking/Drivers/ENetDriver.h
- Source/Engine/Networking/Drivers/NetworkLagDriver.cpp
- Source/Engine/Networking/Drivers/NetworkLagDriver.h
- Source/Engine/Networking/INetworkDriver.h
- Source/Engine/Networking/INetworkObject.h
- Source/Engine/Networking/INetworkSerializable.h
- Source/Engine/Networking/NetworkChannelType.h
- Source/Engine/Networking/NetworkClient.cs
- Source/Engine/Networking/NetworkClient.h
- Source/Engine/Networking/NetworkConfig.h
- Source/Engine/Networking/NetworkConnection.h
- Source/Engine/Networking/NetworkEvent.h
- Source/Engine/Networking/NetworkInternal.h
- Source/Engine/Networking/NetworkManager.cpp
- Source/Engine/Networking/NetworkManager.h
- Source/Engine/Networking/NetworkMessage.cs
- Source/Engine/Networking/NetworkMessage.h
- Source/Engine/Networking/NetworkPeer.cpp
- Source/Engine/Networking/NetworkPeer.h
- Source/Engine/Networking/NetworkReplicationHierarchy.cpp
- Source/Engine/Networking/NetworkReplicationHierarchy.cs
- Source/Engine/Networking/NetworkReplicationHierarchy.h
- Source/Engine/Networking/NetworkReplicator.cpp
- Source/Engine/Networking/NetworkReplicator.h
- Source/Engine/Networking/NetworkSettings.h
- Source/Engine/Networking/NetworkStream.cpp
- Source/Engine/Networking/NetworkStream.cs
- Source/Engine/Networking/NetworkStream.h
- Source/Engine/Networking/Types.h
- Source/Engine/Tests/TestNetworking.cpp

</details>



The Networking System provides high-level client-server networking for multiplayer games. It handles object replication, Remote Procedure Calls (RPCs), connection management, and serialization. The system uses automatic code generation at build-time to create efficient serialization code for objects marked with networking attributes.

For information about the scripting interop that enables C# networking APIs, see [Native Interoperability System](#2.1). For the build system that triggers code generation, see [Bindings Generation System](#2.2).

**Sources:** [Source/Engine/Networking/NetworkReplicator.h:29-32](), [Source/Engine/Networking/NetworkManager.h:46-48]()

---

## Architecture Overview

The networking system consists of four major layers that work together:

**Build-Time Code Generation Layer**
```mermaid
graph LR
    A["NetworkingPlugin"] --> B["Parse C# Assemblies<br/>(Mono.Cecil)"]
    B --> C["Find [NetworkReplicated]<br/>Types & Fields"]
    B --> D["Find [NetworkRpc]<br/>Methods"]
    C --> E["Generate C++<br/>Serializers"]
    D --> F["Generate C++<br/>RPC Thunks"]
    E --> G["NetworkReplicator::AddSerializer"]
    F --> H["NetworkRpcInfo::RPCsTable"]
```

**Runtime Network Stack**
```mermaid
graph TB
    subgraph "High-Level Layer"
        NM["NetworkManager<br/>Mode, State, Clients"]
        NR["NetworkReplicator<br/>Object Registry, Serialization"]
        NRH["NetworkReplicationHierarchy<br/>Culling, Frequency Control"]
    end
    
    subgraph "Message Layer"
        NP["NetworkPeer<br/>Message Queue"]
        NK["Network Keys<br/>ID/Name Compression"]
        NMsg["NetworkMessage<br/>Binary Read/Write"]
    end
    
    subgraph "Transport Layer"
        ND["INetworkDriver<br/>UDP/ENet/etc"]
    end
    
    NM --> NR
    NR --> NRH
    NR --> NP
    NP --> NK
    NP --> NMsg
    NP --> ND
```

**Sources:** [Source/Engine/Networking/NetworkManager.cpp:21-32](), [Source/Engine/Networking/NetworkReplicator.cpp:238-259]()

---

## Build-Time Code Generation

### NetworkingPlugin Overview

The `NetworkingPlugin` class in Flax.Build scans compiled C# assemblies and generates native C++ serialization code for types marked with `[NetworkReplicated]` attribute and RPC thunks for methods marked with `[NetworkRpc]` attribute.

**Key Operations**

```mermaid
sequenceDiagram
    participant B as Flax.Build
    participant NP as NetworkingPlugin
    participant MC as Mono.Cecil
    participant CPP as C++ Codegen
    
    B->>NP: OnBuildDotNetAssembly
    NP->>MC: Load Assembly
    MC->>NP: TypeDefinitions
    NP->>NP: Scan for [NetworkReplicated]
    NP->>NP: Scan for [NetworkRpc]
    NP->>CPP: Generate INetworkSerializable_Serialize
    NP->>CPP: Generate INetworkSerializable_Deserialize
    NP->>CPP: Generate RPC_Execute thunks
    NP->>CPP: Generate RPC_Invoke wrappers
    NP->>MC: Inject IL: AddSerializer calls
    NP->>MC: Inject IL: AddRPC calls
```

### Generated Serializer Structure

For each type with replicated fields, the plugin generates two functions in the `.Bindings.Gen.cpp` file:

- `INetworkSerializable_Serialize(void* instance, NetworkStream* stream, void* tag)` - writes replicated fields to stream
- `INetworkSerializable_Deserialize(void* instance, NetworkStream* stream, void* tag)` - reads replicated fields from stream

These are registered at runtime via `NetworkReplicator::AddSerializer()` calls in the type's initialization code. For details, see [RPC and Serialization](#10.2).

**Sources:** [Source/Engine/Networking/NetworkReplicator.h:65-65]()

---

## Network Manager and Replication

### Network Manager Core

The `NetworkManager` is the central hub for network state. It manages the connection lifecycle via `NetworkConnectionState`, client registration via `NetworkClient`, and synchronization of the network clock (`Frame`). It supports `Server`, `Client`, and `Host` modes. The `NetworkManager` also provides events such as `StateChanged`, `ClientConnecting`, `ClientConnected`, and `ClientDisconnected` to allow game logic to react to network events.

**Sources:** [Source/Engine/Networking/NetworkManager.h:15-25](), [Source/Engine/Networking/NetworkManager.cpp:21-32](), [Source/Engine/Networking/NetworkManager.h:99-116]()

### Network Replicator

The `NetworkReplicator` maintains a global registry of all network objects using a `HashSet<NetworkReplicatedObject>`. It handles object registration, ownership assignment via `NetworkObjectRole`, and the core replication loop. Objects can be added, removed, spawned, and despawned from the network system. It also provides functionality to map object IDs and resolve foreign GUIDs to local `ScriptingObject` instances.

**Sources:** [Source/Engine/Networking/NetworkReplicator.cpp:238-241](), [Source/Engine/Networking/NetworkReplicator.h:78-90](), [Source/Engine/Networking/NetworkReplicator.h:124-125](), [Source/Engine/Networking/NetworkReplicator.h:135-137]()

For details on client lifecycle and ownership, see [Network Manager and Replication](#10.1).

---

## RPC and Serialization

### Remote Procedure Calls (RPC)

RPCs allow methods to be executed on remote peers. The system uses build-time code generation to create "thunks" that handle the serialization of method arguments into `NetworkStream` buffers, often utilizing `NetworkMessageIDs::ObjectRpc` as the message identifier. The `NetworkReplicator` manages the sending and receiving of these RPC messages.

**Sources:** [Source/Engine/Networking/NetworkReplicator.cpp:119-123](), [Source/Engine/Networking/NetworkReplicator.cpp:229-236]()

### Serialization and Network Keys

The `NetworkMessage` structure provides the binary protocol for writing and reading data. It includes methods for writing and reading various primitive types, vectors, quaternions, and strings. To optimize bandwidth, the system uses `NetworkKeys` to compress frequently used `Guid` identifiers and `StringAnsi` names into 4-byte indices. This mechanism ensures that full GUIDs or strings are only sent once, and subsequent transmissions use a smaller index.

**Sources:** [Source/Engine/Networking/NetworkMessage.h:15-18](), [Source/Engine/Networking/NetworkManager.cpp:41-91](), [Source/Engine/Networking/NetworkMessage.h:138-222](), [Source/Engine/Networking/NetworkManager.cpp:143-167]()

For details on the RPC protocol and buffer optimization, see [RPC and Serialization](#10.2).

---

## Network Transform and Prediction

### Network Replication Hierarchy

The `NetworkReplicationHierarchy` provides spatial partitioning and frequency control to optimize replication performance in large worlds. It allows culling objects based on their relevance to specific clients, using properties like `ReplicationFPS` and `CullDistance` on `NetworkReplicationHierarchyObject`. The hierarchy can also dynamically adjust replication rates and selectively send updates to clients based on their location.

**Sources:** [Source/Engine/Networking/NetworkReplicator.h:47-52](), [Source/Engine/Networking/NetworkReplicator.cpp:252-252](), [Source/Engine/Networking/NetworkReplicationHierarchy.h:17-28](), [Source/Engine/Networking/NetworkReplicationHierarchy.cpp:136-168]()

### Network Transform and Transport

High-level replication of actor transforms is handled via components like `NetworkTransform` which support interpolation and client-side prediction. At the transport layer, the engine uses `INetworkDriver` abstractions, with `ENetDriver` being the default UDP implementation. The `ENetDriver` handles low-level packet sending and receiving, managing connections, and translating `NetworkChannelType` to ENet's packet flags for reliable or unreliable transmission. The `NetworkPeer` class acts as an intermediary, managing message pooling and interacting with the `INetworkDriver`.

**Sources:** [Source/Engine/Networking/Drivers/ENetDriver.h:16-18](), [Source/Engine/Networking/INetworkDriver.h:12-14](), [Source/Engine/Networking/Drivers/ENetDriver.cpp:21-33](), [Source/Engine/Networking/NetworkPeer.cpp:140-145]()

For details on spatial culling and prediction, see [Network Transform and Prediction](#10.3).

---

## Summary Tables

### Key Classes Reference

| Class | Location | Purpose |
|-------|----------|---------|
| `NetworkManager` | [Source/Engine/Networking/NetworkManager.h:48-48]() | Connection state, mode, client list |
| `NetworkReplicator` | [Source/Engine/Networking/NetworkReplicator.h:31-31]() | Object registry, serialization, RPC |
| `NetworkPeer` | [Source/Engine/Networking/NetworkPeer.h:18-18]() | Transport abstraction and message pooling |
| `NetworkMessage` | [Source/Engine/Networking/NetworkMessage.h:15-15]() | Low-level message buffer |
| `ENetDriver` | [Source/Engine/Networking/Drivers/ENetDriver.h:16-16]() | UDP transport implementation via ENet |
| `INetworkDriver` | [Source/Engine/Networking/INetworkDriver.h:12-12]() | Interface for low-level transport drivers |
| `NetworkConfig` | [Source/Engine/Networking/NetworkConfig.h:12-12]() | Settings for drivers and message pools |
| `NetworkReplicationHierarchy` | [Source/Engine/Networking/NetworkReplicationHierarchy.h:141-141]() | Spatial partitioning and relevance culling for replicated objects |

### API Functions Reference

| Function | Purpose |
|----------|---------|
| `NetworkManager::StartServer()` | Begin hosting as server | [Source/Engine/Networking/NetworkManager.h:167-167]() |
| `NetworkManager::StartClient()` | Connect to remote server | [Source/Engine/Networking/NetworkManager.h:172-172]() |
| `NetworkReplicator::AddObject()` | Register object for replication | [Source/Engine/Networking/NetworkReplicator.h:83-83]() |
| `NetworkReplicator::SpawnObject()` | Spawn across network to clients | [Source/Engine/Networking/NetworkReplicator.h:97-97]() |
| `NetworkReplicator::DespawnObject()` | Remove from network and delete on clients | [Source/Engine/Networking/NetworkReplicator.h:112-112]() |
| `NetworkPeer::CreateMessage()` | Allocate a message from the pool | [Source/Engine/Networking/NetworkPeer.cpp:140-145]() |
| `NetworkReplicator::AddSerializer()` | Adds a custom serialization callback for a scripting type | [Source/Engine/Networking/NetworkReplicator.h:58-65]() |
| `NetworkReplicationHierarchyUpdateResult::SetClientLocation()` | Sets the viewer location for a client for culling | [Source/Engine/Networking/NetworkReplicationHierarchy.h:201-202]() |

**Sources:** [Source/Engine/Networking/NetworkManager.h:164-183](), [Source/Engine/Networking/NetworkReplicator.h:57-112](), [Source/Engine/Networking/NetworkPeer.cpp:138-143](), [Source/Engine/Networking/NetworkReplicator.h:58-65](), [Source/Engine/Networking/NetworkReplicationHierarchy.h:201-202]()

---

# Page: Network Manager and Replication

# Network Manager and Replication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Networking/Drivers/ENetDriver.cpp
- Source/Engine/Networking/Drivers/ENetDriver.h
- Source/Engine/Networking/Drivers/NetworkLagDriver.cpp
- Source/Engine/Networking/Drivers/NetworkLagDriver.h
- Source/Engine/Networking/INetworkDriver.h
- Source/Engine/Networking/INetworkObject.h
- Source/Engine/Networking/INetworkSerializable.h
- Source/Engine/Networking/NetworkChannelType.h
- Source/Engine/Networking/NetworkClient.cs
- Source/Engine/Networking/NetworkClient.h
- Source/Engine/Networking/NetworkConfig.h
- Source/Engine/Networking/NetworkConnection.h
- Source/Engine/Networking/NetworkEvent.h
- Source/Engine/Networking/NetworkInternal.h
- Source/Engine/Networking/NetworkManager.cpp
- Source/Engine/Networking/NetworkManager.h
- Source/Engine/Networking/NetworkMessage.cs
- Source/Engine/Networking/NetworkMessage.h
- Source/Engine/Networking/NetworkPeer.cpp
- Source/Engine/Networking/NetworkPeer.h
- Source/Engine/Networking/NetworkReplicationHierarchy.cpp
- Source/Engine/Networking/NetworkReplicationHierarchy.cs
- Source/Engine/Networking/NetworkReplicationHierarchy.h
- Source/Engine/Networking/NetworkReplicator.cpp
- Source/Engine/Networking/NetworkReplicator.h
- Source/Engine/Networking/NetworkSettings.h
- Source/Engine/Networking/NetworkStream.cpp
- Source/Engine/Networking/NetworkStream.cs
- Source/Engine/Networking/NetworkStream.h
- Source/Engine/Networking/Types.h
- Source/Engine/Tests/TestNetworking.cpp

</details>



The Networking System in Flax Engine provides a high-level framework for building multiplayer games. It is divided into a low-level transport abstraction (Drivers/Peers) and a high-level synchronization layer (Manager/Replicator).

## Network Manager

The `NetworkManager` is a static class that acts as the central hub for the networking state. It manages the high-level lifecycle of the network connection, handles the transition between different modes (Server, Client, Host), and maintains the list of connected clients.

### Network Modes and States

The manager operates in four distinct modes defined by `NetworkManagerMode` [Source/Engine/Networking/NetworkManager.h:15-25]():
*   **Offline**: Networking is disabled.
*   **Server**: The instance acts as a dedicated server without a local player.
*   **Client**: The instance connects to a remote Server or Host.
*   **Host**: The instance acts as both a Server and a Client simultaneously.

The connection status is tracked via `NetworkConnectionState` [Source/Engine/Networking/NetworkManager.h:70](). Transitions between these states trigger the `StateChanged` action [Source/Engine/Networking/NetworkManager.h:101]().

### Handshake and Client Lifecycle

When a client connects, a handshake protocol ensures compatibility between the client and server.
1.  **Handshake Message**: The client sends a `NetworkMessageHandshake` containing `EngineBuild`, `EngineProtocolVersion`, and `GameProtocolVersion` [Source/Engine/Networking/NetworkManager.cpp:105-113]().
2.  **Validation**: The server checks these versions and triggers the `ClientConnecting` delegate [Source/Engine/Networking/NetworkManager.h:106](). This allows game logic to inspect `PayloadData` (e.g., authentication tokens) and accept or deny the connection by setting the `Result` in `NetworkClientConnectionData` [Source/Engine/Networking/NetworkManager.h:30-43]().
3.  **Reply**: The server sends a `NetworkMessageHandshakeReply` with the assigned `ClientId` [Source/Engine/Networking/NetworkManager.cpp:115-120]().

**Network Manager Logic Flow**

```mermaid
graph TD
    subgraph "Initialization [NetworkManager.cpp]"
        Start["StartServer/Client/Host()"] --> CreatePeer["NetworkPeer::CreatePeer(config)"]
        CreatePeer --> PeerInit["NetworkPeer::Initialize()"]
    end

    subgraph "Connection Lifecycle [NetworkManager.cpp]"
        PeerInit --> PopEvent["NetworkPeer::PopEvent()"]
        PopEvent -->|Connected| OnConnected["Handle Connected Event"]
        OnConnected --> Handshake["Send/Receive Handshake"]
        Handshake --> ClientConnecting["Delegate: ClientConnecting"]
        ClientConnecting -->|Accepted| ClientConnected["Delegate: ClientConnected"]
        PopEvent -->|Disconnected| ClientDisconnected["Delegate: ClientDisconnected"]
    end

    subgraph "Update Loop [NetworkManager.cpp]"
        Tick["NetworkManager::Update()"] --> SyncFrame["Increment Frame Counter"]
        SyncFrame --> ReplicatorUpdate["NetworkInternal::NetworkReplicatorUpdate()"]
    end
```
Sources:
- [Source/Engine/Networking/NetworkManager.h:13-183]()
- [Source/Engine/Networking/NetworkManager.cpp:1-226]()

---

## Network Peer and Driver Abstraction

The engine abstracts the underlying network transport layer using the `INetworkDriver` interface and the `NetworkPeer` class. This allows the engine to support multiple transport protocols interchangeably.

### INetworkDriver

The `INetworkDriver` interface defines the contract for low-level operations such as `Listen()`, `Connect()`, and `SendMessage()` [Source/Engine/Networking/INetworkDriver.h:12-114](). 

The primary implementation provided is the `ENetDriver`, which uses the ENet library for reliable/unreliable UDP communication [Source/Engine/Networking/Drivers/ENetDriver.h:16-51](). It maps Flax's `NetworkChannelType` (Reliable, Unreliable, etc.) to ENet packet flags [Source/Engine/Networking/Drivers/ENetDriver.cpp:21-34]() and channel indices [Source/Engine/Networking/Drivers/ENetDriver.cpp:45-55]().

### NetworkPeer

The `NetworkPeer` manages a pool of `NetworkMessage` buffers to avoid frequent memory allocations during high-frequency network updates [Source/Engine/Networking/NetworkPeer.cpp:83-108](). It handles the actual dispatching of messages through the assigned driver.

**Driver Abstraction Diagram**

```mermaid
classDiagram
    class NetworkPeer {
        +NetworkConfig Config
        +INetworkDriver* NetworkDriver
        +CreateMessage() NetworkMessage
        +BeginSendMessage() NetworkMessage
        +EndSendMessage(channel, message, target) bool
    }
    class INetworkDriver {
        <<interface>>
        +Initialize(host, config) bool
        +Listen() bool
        +Connect() bool
        +SendMessage(channel, message, target) void
        +PopEvent(event) bool
    }
    class ENetDriver {
        -ENetHost* _host
        -ENetPeer* _peer
        +PopEvent(event) bool
    }
    class NetworkLagDriver {
        -INetworkDriver* _driver
        +PopEvent(event) bool
    }

    NetworkPeer o-- INetworkDriver
    INetworkDriver <|-- ENetDriver
    INetworkDriver <|-- NetworkLagDriver
```
Sources:
- [Source/Engine/Networking/NetworkPeer.h:1-135]()
- [Source/Engine/Networking/INetworkDriver.h:12-114]()
- [Source/Engine/Networking/Drivers/ENetDriver.h:16-51]()
- [Source/Engine/Networking/NetworkPeer.cpp:19-241]()
- [Source/Engine/Networking/Drivers/ENetDriver.cpp:21-55]()

---

## Network Replicator

The `NetworkReplicator` is the high-level system responsible for synchronizing object state across the network. It tracks objects, manages ownership, and handles the serialization of replicated properties.

### Object Registration and Ownership

Objects must be registered via `NetworkReplicator::AddObject()` to participate in replication [Source/Engine/Networking/NetworkReplicator.h:83](). Each registered object is tracked in a `NetworkReplicatedObject` structure [Source/Engine/Networking/NetworkReplicator.cpp:125-180]().

The system uses `NetworkObjectRole` to define authority [Source/Engine/Networking/NetworkReplicator.h:16-26]():
*   **None**: Not a replicated object.
*   **OwnedAuthoritative**: The local peer owns the object and sends updates. Only the owning client can simulate the object and provides its current state.
*   **Replicated**: The local peer receives updates and applies them to the object. The object cannot be simulated locally (any changes will be overridden by replication).
*   **ReplicatedSimulated**: The local peer receives updates from the server but can still autonomously simulate it locally. For example, a client can control a local pawn with real human input but the server will validate the proper state (e.g., to prevent cheats).

### Dirty Marking and Caching

To optimize bandwidth, the replicator uses a "dirty" marking system. When an object changes, `NetworkReplicationNode::DirtyObject()` is called [Source/Engine/Networking/NetworkReplicationHierarchy.cpp:88](). This sets `ReplicationUpdatesLeft` to 1 for manual sync or 0 to replicate next frame, ensuring the object's state is sent.
The `NetworkReplicatedObject` structure includes a `RepCache` which stores the last serialized data and a `NetworkClientsMask` to track which clients have already received the latest data [Source/Engine/Networking/NetworkReplicator.cpp:126-134](). Calling `Dirty()` on a `NetworkReplicatedObject` clears this mask, forcing a re-replication to all clients [Source/Engine/Networking/NetworkReplicator.cpp:157-160]().

**Replication Data Flow**

```mermaid
sequenceDiagram
    participant Obj as ScriptingObject
    participant Rep as NetworkReplicator
    participant Hier as NetworkReplicationHierarchy
    participant Peer as NetworkPeer

    Obj->>Rep: DirtyObject(this)
    Rep->>Hier: DirtyObject(this)
    Note over Rep: RepCache.Mask cleared
    
    loop Every Network Tick
        Rep->>Hier: Update(result)
        Hier-->>Rep: List of objects to replicate
        loop For each Object
            Rep->>Rep: InvokeSerializer()
            Note right of Rep: Serialize properties to NetworkStream
            Rep->>Peer: BeginSendMessage(ObjectReplicate)
            Peer->>Peer: Send to targets
        end
    end
```

### Key Functions
*   **AddObject/RemoveObject**: Manages the lifecycle of networked objects [Source/Engine/Networking/NetworkReplicator.h:83-90]().
*   **SpawnObject/DespawnObject**: Handles network-wide instantiation and destruction [Source/Engine/Networking/NetworkReplicator.h:97-112]().
*   **SetObjectOwnership**: Transfers authority over an object to a specific client [Source/Engine/Networking/NetworkReplicator.h:160]().
*   **MapObjectId**: Resolves GIDs between peers, ensuring that locally spawned objects can be referenced by remote peers [Source/Engine/Networking/NetworkReplicator.h:125]().
*   **AddSerializer**: Registers custom serialization/deserialization logic for specific scripting types [Source/Engine/Networking/NetworkReplicator.h:65]().

### Network Keys Optimization
Flax uses an optimization called "Network Keys" (enabled via `USE_NETWORK_KEYS`) to reduce bandwidth [Source/Engine/Networking/NetworkInternal.h:14](). Instead of sending full `Guid` identifiers or type names in every message, the engine maps them to `uint32` indices [Source/Engine/Networking/NetworkManager.cpp:36-93](). 
*   **WriteNetworkId**: Checks if a `Guid` has a cached index; if not, it writes the full data and queues a key sync [Source/Engine/Networking/NetworkManager.cpp:143-167]().
*   **ReadNetworkId**: Reads either a `uint32` index to look up the cached `Guid` or the full raw data [Source/Engine/Networking/NetworkManager.cpp:169-206]().

Sources:
- [Source/Engine/Networking/NetworkReplicator.h:31-229]()
- [Source/Engine/Networking/NetworkReplicator.cpp:125-180]()
- [Source/Engine/Networking/NetworkInternal.h:1-71]()
- [Source/Engine/Networking/NetworkManager.cpp:36-226]()
- [Source/Engine/Networking/NetworkReplicationHierarchy.cpp:88-106]()
- [Source/Engine/Networking/NetworkReplicationHierarchy.h:16-26]()

---

# Page: RPC and Serialization

# RPC and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/Proxy/LocalizedStringTableProxy.cs
- Source/Engine/AI/AI.Build.cs
- Source/Engine/Engine/Engine.Build.cs
- Source/Engine/Localization/CultureInfo.cpp
- Source/Engine/Localization/CultureInfo.h
- Source/Engine/Localization/Localization.Build.cs
- Source/Engine/Networking/Components/NetworkTransform.cpp
- Source/Engine/Networking/Components/NetworkTransform.h
- Source/Engine/Networking/Drivers/ENetDriver.cpp
- Source/Engine/Networking/Drivers/ENetDriver.h
- Source/Engine/Networking/Drivers/NetworkLagDriver.cpp
- Source/Engine/Networking/Drivers/NetworkLagDriver.h
- Source/Engine/Networking/INetworkDriver.h
- Source/Engine/Networking/INetworkObject.h
- Source/Engine/Networking/INetworkSerializable.h
- Source/Engine/Networking/NetworkChannelType.h
- Source/Engine/Networking/NetworkClient.cs
- Source/Engine/Networking/NetworkClient.h
- Source/Engine/Networking/NetworkConfig.h
- Source/Engine/Networking/NetworkConnection.h
- Source/Engine/Networking/NetworkEvent.h
- Source/Engine/Networking/NetworkInternal.h
- Source/Engine/Networking/NetworkManager.cpp
- Source/Engine/Networking/NetworkManager.h
- Source/Engine/Networking/NetworkMessage.cs
- Source/Engine/Networking/NetworkMessage.h
- Source/Engine/Networking/NetworkPeer.cpp
- Source/Engine/Networking/NetworkPeer.h
- Source/Engine/Networking/NetworkReplicationHierarchy.cpp
- Source/Engine/Networking/NetworkReplicationHierarchy.cs
- Source/Engine/Networking/NetworkReplicationHierarchy.h
- Source/Engine/Networking/NetworkReplicator.cpp
- Source/Engine/Networking/NetworkReplicator.cs
- Source/Engine/Networking/NetworkReplicator.h
- Source/Engine/Networking/NetworkRpc.h
- Source/Engine/Networking/NetworkSettings.h
- Source/Engine/Networking/NetworkStream.cpp
- Source/Engine/Networking/NetworkStream.cs
- Source/Engine/Networking/NetworkStream.h
- Source/Engine/Networking/Networking.Build.cs
- Source/Engine/Networking/Types.h
- Source/Engine/Online/Online.Build.cs
- Source/Engine/Online/Online.h
- Source/Engine/Scripting/Attributes/NetworkRpcAttribute.cs
- Source/Engine/Tests/TestNetworking.cpp
- Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs
- Source/Tools/Flax.Build/Utilities/MonoCecil.cs

</details>



## Purpose and Scope

This document describes the Remote Procedure Call (RPC) system and network serialization infrastructure in Flax Engine. It covers how data is serialized for transmission over the network, how RPCs are declared and invoked, and the build-time code generation that enables automatic serialization and RPC thunks via the `NetworkingPlugin`.

For information about object replication and the NetworkManager, see Network Manager and Replication. For actor transform synchronization, see Network Transform and Prediction.

---

## Serialization System Overview

The networking system uses `NetworkStream` as the primary serialization buffer for reading and writing data over the network. Serialization supports built-in primitive types, custom types via `INetworkSerializable`, and auto-generated serializers for types marked with `[NetworkReplicated]`.

### NetworkStream Architecture

```mermaid
graph TB
    NetworkStream["NetworkStream"]
    ReadStream["ReadStream<br/>(base class)"]
    WriteStream["WriteStream<br/>(base class)"]
    Buffer["byte* _buffer<br/>Memory Buffer"]
    
    NetworkStream --> ReadStream
    NetworkStream --> WriteStream
    NetworkStream --> Buffer
    
    subgraph "Write_Operations"
        Write["Write<T>(value)"]
        WriteBytes["WriteBytes(data, size)"]
        WritePrimitive["WriteInt32, WriteSingle<br/>WriteVector3, etc."]
    end
    
    subgraph "Read_Operations"
        Read["Read<T>(value)"]
        ReadBytes["ReadBytes(data, size)"]
        ReadPrimitive["ReadInt32, ReadSingle<br/>ReadVector3, etc."]
    end
    
    NetworkStream --> Write
    NetworkStream --> Read
    Write --> WriteBytes
    Read --> ReadBytes
    WriteBytes --> WritePrimitive
    ReadBytes --> ReadPrimitive
```

**Sources:** [Source/Engine/Networking/NetworkStream.h:14-97](), [Source/Engine/Networking/NetworkStream.cpp:96-227]()

The `NetworkStream` class provides:
- **Dual-mode operation**: Can be initialized for writing (allocates buffer) or reading (uses provided buffer) [Source/Engine/Networking/NetworkStream.cpp:96-120]().
- **Memory management**: Automatically allocates and reuses buffers to minimize allocations via `NetworkPeer` message pools [Source/Engine/Networking/NetworkPeer.cpp:138-154]().
- **Type-safe API**: Template-based `Write<T>` and `Read<T>` methods for common types [Source/Engine/Networking/NetworkStream.h:72-84]().
- **SenderId tracking**: Records which client sent the data for RPC and replication context [Source/Engine/Networking/NetworkStream.h:51-51]().

### Built-in Type Serialization

The following types have optimized built-in serialization in both C++ and C#:

| Type | Write Method | Read Method | Size |
|------|-------------|-------------|------|
| `bool` | `WriteBoolean` | `ReadBoolean` | 1 byte |
| `int32/uint32` | `WriteInt32/WriteUInt32` | `ReadInt32/ReadUInt32` | 4 bytes |
| `float` | `WriteSingle` | `ReadSingle` | 4 bytes |
| `String` | `WriteString` | `ReadString` | 2+N bytes (UTF-16) |
| `Guid` | `WriteGuid` | `ReadGuid` | 16 bytes (or 4 bytes if Keyed) |
| `Vector3` | `WriteVector3` | `ReadVector3` | 12 bytes |
| `Quaternion` | `WriteQuaternion` | `ReadQuaternion` | 16 bytes (standard) or 4 bytes (quantized) |

**Sources:** [Source/Engine/Networking/NetworkMessage.h:118-230](), [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:69-92]()

#### Quaternion Quantization
Quaternions can use a special quantized format to reduce network bandwidth by storing only the 3 smallest components and reconstructing the 4th based on the property that a normalized quaternion has a length of 1.

**Sources:** [Source/Engine/Networking/NetworkStream.cpp:10-94]()

### Custom Serialization with INetworkSerializable

Types can implement `INetworkSerializable` to provide custom serialization logic:

```mermaid
graph TB
    INetworkSerializable["INetworkSerializable<br/>(Interface)"]
    Serialize["void Serialize(NetworkStream*)"]
    Deserialize["void Deserialize(NetworkStream*)"]
    
    CustomType["Custom_Type"]
    
    INetworkSerializable --> Serialize
    INetworkSerializable --> Deserialize
    CustomType -.implements.-> INetworkSerializable
    
    NetworkReplicator["NetworkReplicator::InvokeSerializer()"]
    NetworkReplicator --> Serialize
    NetworkReplicator --> Deserialize
```

**Sources:** [Source/Engine/Networking/INetworkSerializable.h:1-28](), [Source/Engine/Networking/NetworkReplicator.cpp:718-723]()

---

## Automatic Serializer Generation

Types marked with `[NetworkReplicated]` attribute on fields or properties automatically get serializers generated at build time. The `NetworkingPlugin` parses type definitions and generates C++ thunk functions.

### NetworkingPlugin Build Flow

```mermaid
sequenceDiagram
    participant Build as "Flax.Build"
    participant Plugin as "NetworkingPlugin"
    participant Parser as "BindingsGenerator"
    participant Generator as "Code_Generator"
    participant Compiler as "C++_Compiler"
    
    Build->>Plugin: OnGenerateCppTypeInternals()
    Plugin->>Parser: Parse fields/properties
    Parser->>Plugin: Find NetworkReplicated tags
    Plugin->>Generator: Generate INetworkSerializable_Serialize()
    Plugin->>Generator: Generate INetworkSerializable_Deserialize()
    Generator->>Compiler: Output to *.Bindings.Gen.cpp
    
    Build->>Plugin: OnGenerateCppTypeInitRuntime()
    Plugin->>Generator: Generate AddSerializer() call
    Generator->>Compiler: Register serializer at runtime
```

**Sources:** [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:122-162](), [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:301-348]()

### Generated Serializer Structure (C++)

For a type with replicated fields, the plugin generates:
1. **Serialize function** (`INetworkSerializable_Serialize`): Writes base class data and each marked field in declaration order [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:310-330]().
2. **Deserialize function** (`INetworkSerializable_Deserialize`): Reads data in the same order [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:332-348]().
3. **Registration call**: Calls `NetworkReplicator::AddSerializer` during type initialization [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:464-477]().

---

## RPC System

Remote Procedure Calls allow invoking methods across the network. RPCs can be **Server RPCs** (invoked on client, executed on server) or **Client RPCs** (invoked on server, executed on clients).

### RPC Declaration

RPCs are declared using the `[NetworkRpc]` attribute in C# or `API_FUNCTION(NetworkRpc=...)` in C++:

**Sources:** [Source/Engine/Scripting/Attributes/NetworkRpcAttribute.cs:1-42](), [Source/Engine/Networking/NetworkRpc.h:69-89]()

### RPC Invocation Flow

```mermaid
sequenceDiagram
    participant Game as "Game_Code"
    participant RpcMacro as "NETWORK_RPC_IMPL"
    participant RpcInfo as "NetworkRpcInfo::RPCsTable"
    participant Replicator as "NetworkReplicator"
    participant Stream as "NetworkStream"
    participant Peer as "NetworkPeer"
    
    Game->>RpcMacro: Call RPC method
    RpcMacro->>RpcInfo: Lookup RPC by type+name
    RpcMacro->>Replicator: Check if should send (mode check)
    
    alt Should Send RPC
        Replicator->>Stream: BeginInvokeRPC()
        Replicator->>Stream: Write arguments
        Replicator->>Replicator: EndInvokeRPC()
        Replicator->>Peer: Queue NetworkMessageObjectRpc
        Note over Game: Method exits without local execution
    else Local Execution Only
        Note over Game: Method continues executing locally
    end
```

**Sources:** [Source/Engine/Networking/NetworkRpc.h:69-103](), [Source/Engine/Networking/NetworkReplicator.cpp:776-840]()

### RPC Execution on Receiver

When a `NetworkMessageIDs::ObjectRpc` message is received [Source/Engine/Networking/NetworkReplicator.cpp:119-123](), the engine:
1. Resolves the target object using the Guid in the message [Source/Engine/Networking/NetworkReplicator.cpp:1036-1042]().
2. Looks up the RPC metadata in `NetworkRpcInfo::RPCsTable` [Source/Engine/Networking/NetworkReplicator.cpp:1044-1046]().
3. Deserializes arguments from the stream and calls the `Execute` thunk [Source/Engine/Networking/NetworkReplicator.cpp:1048-1052]().

---

## Build-Time RPC Code Generation

The `NetworkingPlugin` generates RPC infrastructure at build time by parsing function declarations and injecting IL code for C# or generating thunks for C++.

### C# RPC Generation via IL Injection
For C# RPCs, the plugin uses `Mono.Cecil` to modify the compiled assembly [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:618-630](). It injects IL at the start of the method to check if the network is active and, if so, serialize the arguments and send the RPC instead of executing the local body [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:730-850]().

### C++ RPC Generation
For C++ RPCs, the plugin generates:
- **Execute Thunk**: Deserializes arguments and calls the actual method [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:224-250]().
- **Invoke Thunk**: Serializes arguments and calls `NetworkReplicator::EndInvokeRPC` [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:252-278]().

---

## Network Keys Optimization

To reduce bandwidth, frequently used `Guid` values (like Object IDs) and `StringAnsi` names are encoded as 32-bit keys [Source/Engine/Networking/NetworkManager.cpp:36-41]().

```mermaid
graph TB
    FirstUse["First use of Guid/Name"]
    SendFull["Send full data<br/>(16 bytes Guid)"]
    AddPending["Add to pending keys"]
    
    Server["Server assigns<br/>32-bit index"]
    Broadcast["Broadcast key message<br/>(NetworkMessageIDs::Key)"]
    
    SubsequentUse["Subsequent uses"]
    SendIndex["Send only index<br/>(4 bytes)"]
    
    FirstUse --> SendFull
    SendFull --> AddPending
    AddPending --> Server
    Server --> Broadcast
    
    Broadcast --> SubsequentUse
    SubsequentUse --> SendIndex
```

**Sources:** [Source/Engine/Networking/NetworkManager.cpp:141-165](), [Source/Engine/Networking/NetworkManager.cpp:36-41]()

---

## Message Buffer Protocol

Networking in Flax relies on a pooled message system to minimize allocations.

1. **Message Creation**: `NetworkPeer::CreateMessage` pops a message ID from a pre-allocated pool and returns a `NetworkMessage` pointing to a pre-allocated page [Source/Engine/Networking/NetworkPeer.cpp:141-146]().
2. **Buffer Management**: The `NetworkPeer` allocates large memory pages for the `MessageBuffer` at startup [Source/Engine/Networking/NetworkPeer.cpp:90-98]().
3. **Transport**: The `INetworkDriver` (e.g., `ENetDriver`) takes the raw buffer from the `NetworkMessage` and hands it to the underlying socket API [Source/Engine/Networking/Drivers/ENetDriver.cpp:66-70]().

**Sources:** [Source/Engine/Networking/NetworkPeer.cpp:83-106](), [Source/Engine/Networking/NetworkMessage.h:36-43](), [Source/Engine/Networking/Drivers/ENetDriver.cpp:36-51]()

---

## Key Classes and Files

| Class/File | Purpose |
|------------|---------|
| `NetworkReplicator` | High-level API for object replication and RPC management [Source/Engine/Networking/NetworkReplicator.h:31-33](). |
| `NetworkStream` | Primary buffer class for reading/writing networked data [Source/Engine/Networking/NetworkStream.h:14-17](). |
| `NetworkMessage` | Low-level transport buffer structure [Source/Engine/Networking/NetworkMessage.h:26-29](). |
| `NetworkingPlugin` | Build tool plugin for generating networking glue code [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs:19-20](). |
| `NetworkRpcInfo` | Metadata structure for registered RPCs [Source/Engine/Networking/NetworkRpc.h:38-40](). |
| `INetworkDriver` | Interface for transport layer implementations like ENet [Source/Engine/Networking/INetworkDriver.h:16-18](). |

**Sources:** [Source/Engine/Networking/NetworkReplicator.h](), [Source/Engine/Networking/NetworkStream.h](), [Source/Engine/Networking/NetworkMessage.h](), [Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs](), [Source/Engine/Networking/NetworkRpc.h]()

---

# Page: Network Transform and Prediction

# Network Transform and Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/Proxy/LocalizedStringTableProxy.cs
- Source/Engine/AI/AI.Build.cs
- Source/Engine/Engine/Engine.Build.cs
- Source/Engine/Localization/CultureInfo.cpp
- Source/Engine/Localization/CultureInfo.h
- Source/Engine/Localization/Localization.Build.cs
- Source/Engine/Networking/Components/NetworkTransform.cpp
- Source/Engine/Networking/Components/NetworkTransform.h
- Source/Engine/Networking/NetworkReplicator.cs
- Source/Engine/Networking/NetworkRpc.h
- Source/Engine/Networking/Networking.Build.cs
- Source/Engine/Online/Online.Build.cs
- Source/Engine/Online/Online.h
- Source/Engine/Platform/Base/ClipboardBase.h
- Source/Engine/Platform/Base/FileBase.h
- Source/Engine/Platform/Base/FileSystemBase.cpp
- Source/Engine/Platform/Base/FileSystemBase.h
- Source/Engine/Platform/Base/NetworkBase.cpp
- Source/Engine/Platform/Base/NetworkBase.h
- Source/Engine/Platform/Base/UserBase.h
- Source/Engine/Platform/Clipboard.h
- Source/Engine/Platform/Linux/LinuxClipboard.h
- Source/Engine/Platform/Mac/MacClipboard.h
- Source/Engine/Platform/Mac/MacFileSystem.h
- Source/Engine/Platform/Network.h
- Source/Engine/Platform/Platform.cs
- Source/Engine/Platform/Types.h
- Source/Engine/Platform/Unix/UnixNetwork.cpp
- Source/Engine/Platform/Unix/UnixNetwork.h
- Source/Engine/Platform/User.h
- Source/Engine/Platform/Win32/Win32Network.cpp
- Source/Engine/Platform/Win32/Win32Network.h
- Source/Engine/Platform/Windows/WindowsClipboard.h
- Source/Engine/Platform/Windows/WindowsFileSystem.h
- Source/Engine/Scripting/Attributes/NetworkRpcAttribute.cs
- Source/Tools/Flax.Build/Build/Plugins/NetworkingPlugin.cs
- Source/Tools/Flax.Build/Utilities/MonoCecil.cs

</details>



This document covers the `NetworkTransform` component, its client-side prediction and interpolation systems, the `NetworkReplicationHierarchy` for optimized replication, and the `ENetDriver` transport layer.

---

## Purpose and Architecture

The `NetworkTransform` component is a Script that implements `INetworkSerializable` to replicate Actor transforms across the network. It provides three distinct replication strategies to handle different gameplay requirements:

- **Default Mode**: Direct replication with immediate application of received data.
- **Interpolation Mode**: Smooths network updates by interpolating between buffered states.
- **Prediction Mode**: Enables client-side simulation with server reconciliation for responsive local control.

The system relies on the `NetworkReplicator` for object registration and the `NetworkReplicationHierarchy` to determine which objects are relevant to which clients based on distance and update frequency.

**System Overview**

```mermaid
graph TB
    NetworkTransform["NetworkTransform<br/>(Script)"]
    NetworkReplicator["NetworkReplicator"]
    Hierarchy["NetworkReplicationHierarchy"]
    ENetDriver["ENetDriver<br/>(INetworkDriver)"]
    NetworkPeer["NetworkPeer"]
    
    NetworkTransform -->|registers| NetworkReplicator
    NetworkReplicator -->|uses| Hierarchy
    NetworkReplicator -->|sends via| NetworkPeer
    NetworkPeer -->|transports via| ENetDriver
    
    Hierarchy -->|filters| ReplicatedObject["NetworkReplicatedObject"]
    ENetDriver -->|wraps| ENet["ENet UDP Library"]
```

Sources: [Source/Engine/Networking/Components/NetworkTransform.h:58-119](), [Source/Engine/Networking/NetworkReplicator.h:31-55](), [Source/Engine/Networking/Drivers/ENetDriver.h:16-51](), [Source/Engine/Networking/NetworkPeer.cpp:197-225]()

---

## Network Replication Hierarchy

The `NetworkReplicationHierarchy` optimizes network bandwidth by culling objects based on distance and managing update frequencies.

### Hierarchy Structure

The hierarchy is composed of nodes that manage collections of `NetworkReplicationHierarchyObject`.

- **NetworkReplicationNode**: A basic container for objects.
- **NetworkReplicationGridNode**: A spatial partitioning node that groups objects into cells (grids) for fast culling.

**Replication Hierarchy Entities**

```mermaid
classDiagram
    class NetworkReplicationHierarchyObject {
        +ScriptingObject Object
        +float ReplicationFPS
        +float CullDistance
        +uint16 ReplicationUpdatesLeft
    }
    class NetworkReplicationNode {
        +Array Objects
        +Update(result)
    }
    class NetworkReplicationGridNode {
        +Dictionary children
        +float CellSize
        +AddObject(obj)
    }
    NetworkReplicationNode <|-- NetworkReplicationGridNode
    NetworkReplicationNode "1" *-- "many" NetworkReplicationHierarchyObject
```

Sources: [Source/Engine/Networking/NetworkReplicationHierarchy.h:17-52](), [Source/Engine/Networking/NetworkReplicationHierarchy.h:208-250]()

### Update and Culling Logic

The `Update` function in `NetworkReplicationNode` determines which objects need replication this frame:

1.  **ReplicationFPS**: If `ReplicationFPS` is > 0, the object is updated at that specific frequency. `ReplicationUpdatesLeft` is decremented each frame until it reaches zero [Source/Engine/Networking/NetworkReplicationHierarchy.cpp:112-134]().
2.  **Distance Culling**: If `CullDistance` is > 0, the system checks the distance between the object's actor and the client's location. If the distance exceeds the threshold, the `NetworkClientsMask` bit for that client is unset [Source/Engine/Networking/NetworkReplicationHierarchy.cpp:137-159]().
3.  **Manual Dirtying**: If `ReplicationFPS` is < 0, the object is only replicated when `NetworkReplicator::DirtyObject` is called [Source/Engine/Networking/NetworkReplicationHierarchy.cpp:88-106]().

Sources: [Source/Engine/Networking/NetworkReplicationHierarchy.cpp:108-170]()

---

## Network Transform Replication

### Prediction and Reconciliation

Client-side prediction allows the local client to move immediately while the server validates the movement.

**Prediction Reconciliation Logic**

```mermaid
graph TD
    Recv["Receive Server Transform<br/>(Deserialize)"]
    CheckPred{"Is Prediction Mode?"}
    GetBuffer["Find buffered delta by SequenceIndex<br/>[NetworkTransform.cpp:302]"]
    Reapply["Reapply remaining local deltas<br/>[NetworkTransform.cpp:306-312]"]
    Threshold{"Error > Precision?"}
    Apply["Apply Corrected Transform<br/>[NetworkTransform.cpp:324]"]

    Recv --> CheckPred
    CheckPred -->|Yes| GetBuffer
    GetBuffer --> Reapply
    Reapply --> Threshold
    Threshold -->|Yes| Apply
    Threshold -->|No| Ignore["Keep local state"]
```

Sources: [Source/Engine/Networking/Components/NetworkTransform.cpp:291-326]()

### Interpolation

Interpolation smooths movement for non-owned objects by buffering received states and lerping between them based on calculated network lag.

-   **Lag Calculation**: Uses `RTT / 2` from the network driver or a fallback based on `NetworkFPS` [Source/Engine/Networking/Components/NetworkTransform.cpp:109-122]().
-   **Buffer Management**: The `_buffer` stores `BufferedItem` structs containing a timestamp and the transform. Old states are dropped once the interpolation time passes them [Source/Engine/Networking/Components/NetworkTransform.cpp:129-130]().

Sources: [Source/Engine/Networking/Components/NetworkTransform.cpp:107-146]()

---

## ENet Network Driver

The `ENetDriver` provides the UDP transport layer using the ENet library. It manages peer connections and maps Flax `NetworkChannelType` to ENet packet flags.

### Channel Mapping

The driver translates Flax channels into ENet reliability flags:

| NetworkChannelType | ENet Packet Flag | Behavior |
|:-------------------|:-----------------|:---------|
| `Unreliable` | `ENET_PACKET_FLAG_UNSEQUENCED` | Fast, no order, no retry |
| `Reliable` | `ENET_PACKET_FLAG_RELIABLE` | Guaranteed delivery |
| `ReliableOrdered` | `ENET_PACKET_FLAG_RELIABLE` | Guaranteed and in-order |

Sources: [Source/Engine/Networking/Drivers/ENetDriver.cpp:19-34]()

### Network Events

The `PopEvent` function polls the ENet host for events and translates them into Flax `NetworkEvent` types:

```mermaid
graph LR
    ENetEvent["enet_host_service"]
    
    ENetEvent -->|ENET_EVENT_TYPE_CONNECT| Connected["NetworkEventType::Connected"]
    ENetEvent -->|ENET_EVENT_TYPE_DISCONNECT| Disconnected["NetworkEventType::Disconnected"]
    ENetEvent -->|ENET_EVENT_TYPE_RECEIVE| Message["NetworkEventType::Message"]
    
    Connected --> PeerMap["Add to _peerMap<br/>[ENetDriver.cpp:183]"]
    Message --> CreateMsg["NetworkPeer::CreateMessage()<br/>[ENetDriver.cpp:197]"]
```

Sources: [Source/Engine/Networking/Drivers/ENetDriver.cpp:165-211]()

---

## Low-level Platform Sockets

The engine provides a platform-agnostic interface for network operations through the `NetworkBase` class, with platform-specific implementations. This abstraction allows the higher-level networking systems, such as `ENetDriver`, to function consistently across different operating systems.

### `NetworkBase` Interface

The `NetworkBase` class [Source/Engine/Platform/Base/NetworkBase.h:142-334]() defines a static interface for common socket operations:

-   `CreateSocket`: Creates a new native socket with specified protocol (`NetworkProtocol::Udp`, `NetworkProtocol::Tcp`) and IP version (`NetworkIPVersion::IPv4`, `NetworkIPVersion::IPv6`).
-   `DestroySocket`: Closes a native socket.
-   `SetSocketOption`, `GetSocketOption`: Manages socket options like `NetworkSocketOption::NoDelay`, `NetworkSocketOption::SendBuffer`, `NetworkSocketOption::RecvTimeout`.
-   `ConnectSocket`, `BindSocket`, `Listen`, `Accept`: Standard TCP/UDP connection and listening operations.
-   `WriteSocket`, `ReadSocket`: Sends and receives data over a socket.
-   `CreateEndPoint`: Resolves an address and port into a `NetworkEndPoint`.
-   `Poll`: Checks a group of sockets for readability, writability, or errors.

### Platform-Specific Implementations

The `Network` type definition in [Source/Engine/Platform/Types.h]() maps `NetworkBase` to the appropriate platform-specific implementation at compile time. For example:

-   **Windows**: `Win32Network` [Source/Engine/Platform/Win32/Win32Network.h:9-37]() implements these functions using the WinSock2 API.
    -   `CreateSocket` [Source/Engine/Platform/Win32/Win32Network.cpp:109-130]() uses `::socket()` and `ioctlsocket()` for non-blocking mode.
    -   `TranslateSockOptToNative` [Source/Engine/Platform/Win32/Win32Network.cpp:79-107]() maps `NetworkSocketOption` enums to WinSock `SOL_SOCKET` and `IPPROTO_TCP` constants.
-   **Unix-like (Linux, Android, Mac, iOS, Web)**: `UnixNetwork` [Source/Engine/Platform/Unix/UnixNetwork.h:9-27]() implements these using standard Unix socket APIs.
    -   `CreateSocket` [Source/Engine/Platform/Unix/UnixNetwork.cpp:109-124]() uses `::socket()`.
    -   `TranslateSockOptToNative` [Source/Engine/Platform/Unix/UnixNetwork.cpp:35-69]() maps `NetworkSocketOption` enums to Unix socket constants.

**Low-Level Network Stack**

```mermaid
graph TD
    NetworkBase["NetworkBase<br/>(Abstract Interface)"]
    Win32Network["Win32Network<br/>(Windows Implementation)"]
    UnixNetwork["UnixNetwork<br/>(Unix-like Implementation)"]
    NetworkEndPoint["NetworkEndPoint<br/>(Address/Port)"]
    NetworkSocket["NetworkSocket<br/>(Socket Handle)"]
    NetworkSocketGroup["NetworkSocketGroup<br/>(For Poll)"]

    NetworkBase <|-- Win32Network
    NetworkBase <|-- UnixNetwork

    NetworkBase --> NetworkSocket
    NetworkBase --> NetworkEndPoint
    NetworkBase --> NetworkSocketGroup

    Win32Network --> WinSock2["WinSock2 API"]
    UnixNetwork --> UnixSockets["Standard Unix Socket API"]
```

Sources: [Source/Engine/Platform/Base/NetworkBase.h:142-334](), [Source/Engine/Platform/Types.h:29](), [Source/Engine/Platform/Win32/Win32Network.h:9-37](), [Source/Engine/Platform/Win32/Win32Network.cpp:109-130](), [Source/Engine/Platform/Win32/Win32Network.cpp:79-107](), [Source/Engine/Platform/Unix/UnixNetwork.h:9-27](), [Source/Engine/Platform/Unix/UnixNetwork.cpp:109-124](), [Source/Engine/Platform/Unix/UnixNetwork.cpp:35-69]()

---

## Testing and Debugging

### NetworkLagDriver

For testing network conditions (latency, jitter, packet loss), the `NetworkLagDriver` acts as a wrapper around another driver (like `ENetDriver`).

-   **Lag Simulation**: Messages are stored in a queue and delayed by a configured amount of milliseconds before being passed to the actual driver [Source/Engine/Networking/Drivers/NetworkLagDriver.cpp:124-142]().
-   **Packet Loss**: Randomly drops packets based on a percentage chance [Source/Engine/Networking/Drivers/NetworkLagDriver.cpp:144-156]().

Sources: [Source/Engine/Networking/Drivers/NetworkLagDriver.h:1-40](), [Source/Engine/Networking/Drivers/NetworkLagDriver.cpp:1-160]()

### Verbose Logging

The `NetworkReplicator` includes a verbose logging toggle `EnableLog` (available in non-release builds) to track object replication and RPC invocation issues.

Sources: [Source/Engine/Networking/NetworkReplicator.h:38-44](), [Source/Engine/Networking/NetworkReplicator.cpp:37-45]()

---

## Code Entities Summary

| Class / Struct | File | Description |
|:---------------|:-----|:------------|
| `NetworkTransform` | `NetworkTransform.h` | Component for synchronizing Actor transforms. |
| `NetworkReplicationHierarchy` | `NetworkReplicationHierarchy.h` | Interface for managing object relevance. |
| `NetworkReplicationGridNode` | `NetworkReplicationHierarchy.h` | Spatial grid for distance-based culling. |
| `ENetDriver` | `ENetDriver.h` | UDP transport implementation via ENet. |
| `NetworkClientsMask` | `NetworkReplicationHierarchy.h` | Bitmask for selecting target clients for replication. |
| `NetworkMessage` | `NetworkMessage.h` | Raw message buffer wrapper for serialization. |
| `NetworkBase` | `NetworkBase.h` | Platform-agnostic interface for low-level socket operations. |
| `NetworkSocket` | `NetworkBase.h` | Represents a native socket handle. |
| `NetworkEndPoint` | `NetworkBase.h` | Represents a network address and port. |
| `Win32Network` | `Win32Network.h` | Windows-specific implementation of `NetworkBase`. |
| `UnixNetwork` | `UnixNetwork.h` | Unix-like platforms implementation of `NetworkBase`. |

Sources: [Source/Engine/Networking/Components/NetworkTransform.h:58-119](), [Source/Engine/Networking/NetworkReplicationHierarchy.h:208-250](), [Source/Engine/Networking/Drivers/ENetDriver.h:16-51](), [Source/Engine/Networking/NetworkMessage.h:15-42](), [Source/Engine/Platform/Base/NetworkBase.h:39-60](), [Source/Engine/Platform/Base/NetworkBase.h:50-60](), [Source/Engine/Platform/Base/NetworkBase.h:142-334](), [Source/Engine/Platform/Win32/Win32Network.h:9-37](), [Source/Engine/Platform/Unix/UnixNetwork.h:9-27]()

---

# Page: Platform Abstraction Layer

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Online/IOnlinePlatform.h
- Source/Engine/Platform/Android/AndroidPlatform.cpp
- Source/Engine/Platform/Android/AndroidPlatform.h
- Source/Engine/Platform/Apple/ApplePlatform.cpp
- Source/Engine/Platform/Apple/ApplePlatform.h
- Source/Engine/Platform/Base/PlatformBase.cpp
- Source/Engine/Platform/Base/PlatformBase.h
- Source/Engine/Platform/GDK/GDKPlatform.cpp
- Source/Engine/Platform/GDK/GDKPlatform.h
- Source/Engine/Platform/Linux/LinuxPlatform.cpp
- Source/Engine/Platform/Linux/LinuxPlatform.h
- Source/Engine/Platform/Win32/Win32Platform.cpp
- Source/Engine/Platform/Win32/Win32Platform.h
- Source/Engine/Platform/Windows/WindowsPlatform.cpp
- Source/Engine/Platform/Windows/WindowsPlatform.h

</details>



The **Platform Abstraction Layer (PAL)** in Flax Engine provides a unified interface for engine systems to interact with diverse operating systems and hardware architectures. It abstracts low-level complexities such as window management, file system access, memory allocation, threading, and input handling across Windows, Linux, macOS, Android, iOS, and Web (WebGPU/Emscripten).

## Architecture Overview

The PAL is built upon a hierarchy of static and instance-based classes. At the core is `PlatformBase`, which defines the contract for system-level operations. Each supported platform implements this interface (e.g., `WindowsPlatform`, `LinuxPlatform`).

### Core Platform Abstraction
The engine uses a static `Platform` class (aliased to the specific platform at compile-time) to provide global services like memory management and system information.

| Entity | Description |
| :--- | :--- |
| `PlatformBase` | The foundational C++ class defining cross-platform API for memory, threading, and system info. [Source/Engine/Platform/Base/PlatformBase.h:158-160]() |
| `Platform` | A platform-specific implementation (e.g., `WindowsPlatform`) that inherits from `PlatformBase`. [Source/Engine/Platform/Windows/WindowsPlatform.cpp:5-8]() |
| `WindowBase` | Abstract base for OS window handles and lifecycle management. [Source/Engine/Platform/Base/WindowBase.h:15-20]() |

### Code-to-System Mapping
The following diagram illustrates how high-level engine requests flow through the abstraction layer to platform-specific code.

```mermaid
graph TD
    subgraph "Engine Space"
        A["Engine::Init()"] --> B["Platform::Init()"]
        C["Screen::SetIsFullscreen()"] --> D["Window::SetIsFullscreen()"]
    end

    subgraph "Abstraction Layer (PAL)"
        B --> E["PlatformBase::Init()"]
        D --> F["WindowBase::SetIsFullscreen()"]
    end

    subgraph "Platform Implementations"
        E --> G["WindowsPlatform::Init()"]
        E --> H["LinuxPlatform::Init()"]
        E --> I["ApplePlatform::Init()"]
        E --> J["AndroidPlatform::Init()"]
        F --> K["WindowsWindow::SetIsFullscreen()"]
        F --> L["SDLWindow::SetIsFullscreen()"]
    end

    G --> M["Win32 API"]
    H --> N["X11 / Wayland"]
    I --> O["Cocoa / UIKit"]
    J --> P["Android NDK"]
    L --> Q["SDL3 Library"]
```
Sources: [Source/Engine/Platform/Base/PlatformBase.cpp:134-164](), [Source/Engine/Platform/Windows/WindowsPlatform.cpp:39-40](), [Source/Engine/Platform/Linux/LinuxPlatform.cpp:207-235](), [Source/Engine/Platform/Apple/ApplePlatform.cpp:203-205](), [Source/Engine/Platform/Android/AndroidPlatform.cpp:120-133]()

## Windowing and Input

Flax supports multiple windowing backends. While Windows uses a native Win32 implementation (`WindowsWindow`), other platforms like Linux, macOS, and Web primarily utilize the **SDL (Simple DirectMedia Layer)** backend via `SDLWindow`.

*   **Native Windows**: Uses `WindowsWindow` to handle `HWND` and Win32 messages. [Source/Engine/Platform/Windows/WindowsPlatform.h:87]()
*   **Linux**: Supports both X11 and Wayland. On Linux, the engine can use a native `LinuxWindow` (X11) or the `SDLWindow` abstraction. The `LinuxPlatform` class manages X11 display and input events. [Source/Engine/Platform/Linux/LinuxPlatform.cpp:69-97](), [Source/Engine/Platform/Linux/LinuxPlatform.h:22]()
*   **Input**: Input is routed from OS events (e.g., `WM_KEYDOWN` in `WindowsInput` or `XEvent` in `LinuxInput`) into the `Input` service, which abstracts `Mouse`, `Keyboard`, and `Gamepad` states. [Source/Engine/Platform/Windows/WindowsPlatform.cpp:7-8](), [Source/Engine/Platform/Linux/LinuxPlatform.cpp:33-35]()

For details, see [Platform Implementations](#11.1).

## Build System (Flax.Build)

The engine utilizes a custom C#-based build tool called **Flax.Build**. This tool manages project generation (Visual Studio, VS Code), dependency resolution, and the compilation pipeline for all target platforms.

*   **Modules**: Code is organized into modules defined by `.Build.cs` files. The `Builder` collects these modules into `BuildData`. [Source/Tools/Flax.Build/Build/NativeCpp/Builder.NativeCpp.cs:17-30]()
*   **Toolchains**: Platform-specific toolchains are abstracted to allow cross-compilation. The `DotNetSdk` class manages the .NET runtime environment required for building C# scripts. [Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:28-44]()
*   **Project Generation**: Supports generating IDE projects for Visual Studio (`VisualStudioProjectGenerator`) and VS Code (`VisualStudioCodeProjectGenerator`). [Source/Tools/Flax.Build/Projects/VisualStudio/VisualStudioProjectGenerator.cs:17-18](), [Source/Tools/Flax.Build/Projects/VisualStudioCode/VisualStudioCodeProjectGenerator.cs:13-14]()

```mermaid
graph TD
    subgraph "Flax.Build Core"
        BT["Builder.cs"] --> RA["RulesAssembly"]
        RA --> M["Module Definitions (.Build.cs)"]
    end

    subgraph "Project Generators"
        VSPG["VisualStudioProjectGenerator.cs"]
        VCPG["VCProjectGenerator.cs"]
        VSCG["VisualStudioCodeProjectGenerator.cs"]
    end

    subgraph "SDK Management"
        DNSDK["DotNetSdk.cs"]
        VCENV["VCEnvironment"]
    end

    BT --> VSPG
    BT --> VSCG
    VSPG --> VCENV
    VSCG --> DNSDK
```
Sources: [Source/Tools/Flax.Build/Build/Builder.Projects.cs:32-37](), [Source/Tools/Flax.Build/Build/DotNet/Builder.DotNet.cs:18-30](), [Source/Tools/Flax.Build/Projects/VisualStudio/CSSDKProjectGenerator.cs:15-16]()

For details, see [Build System (Flax.Build)](#11.2).

## Deployment Pipeline

The **Game Cooker** is the final stage of the platform abstraction, responsible for packaging assets and binaries for a specific target. It uses `CookingData` to track the state of the deployment process across different steps.

*   **Steps**: Includes validation, asset cooking, script compilation, and data deployment.
*   **Platform Tools**: Utilizes platform-specific SDKs (e.g., Android NDK, Windows SDK) to finalize the build. [Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:189-210]()

For details, see [Game Cooker and Deployment](#11.3).

## Hardware Abstraction

The PAL also provides detailed hardware telemetry and resource management:
*   **CPU Info**: Access to core counts, cache sizes, and clock speeds via `CPUInfo`. [Source/Engine/Platform/Base/PlatformBase.cpp:171-175]()
*   **Memory Stats**: Tracking of physical and virtual memory usage through `MemoryStats`. [Source/Engine/Platform/Base/PlatformBase.cpp:177-180]()
*   **Battery & Network**: Monitoring device power state (`BatteryInfo`) and connectivity types (`NetworkConnectionType`). [Source/Engine/Platform/Base/PlatformBase.h:23-59]()

Sources: [Source/Engine/Platform/Base/PlatformBase.h:9-16](), [Source/Engine/Platform/Base/PlatformBase.cpp:166-180](), [Source/Engine/Platform/Windows/WindowsPlatform.cpp:161-180]()

---

# Page: Platform Implementations

# Platform Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Cooker/Platform/Web/WebPlatformTools.cpp
- Source/Editor/Cooker/Platform/Web/WebPlatformTools.h
- Source/Engine/Engine/InputAxis.cs
- Source/Engine/Engine/InputEvent.cs
- Source/Engine/Engine/Screen.cpp
- Source/Engine/Engine/Screen.h
- Source/Engine/Input/Enums.h
- Source/Engine/Input/Gamepad.cpp
- Source/Engine/Input/Gamepad.h
- Source/Engine/Input/Input.cpp
- Source/Engine/Input/Input.h
- Source/Engine/Input/Keyboard.h
- Source/Engine/Input/Mouse.h
- Source/Engine/Input/VirtualInput.h
- Source/Engine/Main/Default/main.cpp
- Source/Engine/Main/MainUtil.h
- Source/Engine/Online/IOnlinePlatform.h
- Source/Engine/Platform/Android/AndroidFileSystem.cpp
- Source/Engine/Platform/Android/AndroidPlatform.cpp
- Source/Engine/Platform/Android/AndroidPlatform.h
- Source/Engine/Platform/Android/AndroidWindow.cpp
- Source/Engine/Platform/Android/AndroidWindow.h
- Source/Engine/Platform/Apple/AppleFileSystem.cpp
- Source/Engine/Platform/Apple/AppleFileSystem.h
- Source/Engine/Platform/Apple/ApplePlatform.cpp
- Source/Engine/Platform/Apple/ApplePlatform.h
- Source/Engine/Platform/Apple/AppleThread.h
- Source/Engine/Platform/Apple/AppleUtils.h
- Source/Engine/Platform/Base/PlatformBase.cpp
- Source/Engine/Platform/Base/PlatformBase.h
- Source/Engine/Platform/Base/WindowBase.cpp
- Source/Engine/Platform/Base/WindowBase.h
- Source/Engine/Platform/GDK/GDKPlatform.cpp
- Source/Engine/Platform/GDK/GDKPlatform.h
- Source/Engine/Platform/GDK/GDKWindow.h
- Source/Engine/Platform/Linux/LinuxFileSystem.cpp
- Source/Engine/Platform/Linux/LinuxFileSystem.h
- Source/Engine/Platform/Linux/LinuxPlatform.cpp
- Source/Engine/Platform/Linux/LinuxPlatform.h
- Source/Engine/Platform/Linux/LinuxWindow.cpp
- Source/Engine/Platform/Linux/LinuxWindow.h
- Source/Engine/Platform/Mac/MacDefines.h
- Source/Engine/Platform/Mac/MacPlatform.cpp
- Source/Engine/Platform/Mac/MacPlatform.h
- Source/Engine/Platform/Mac/MacWindow.cpp
- Source/Engine/Platform/Mac/MacWindow.h
- Source/Engine/Platform/SDL/SDLInput.cpp
- Source/Engine/Platform/SDL/SDLPlatform.Linux.cpp
- Source/Engine/Platform/SDL/SDLPlatform.Web.cpp
- Source/Engine/Platform/SDL/SDLPlatform.Windows.cpp
- Source/Engine/Platform/SDL/SDLPlatform.cpp
- Source/Engine/Platform/SDL/SDLPlatform.h
- Source/Engine/Platform/SDL/SDLWindow.cpp
- Source/Engine/Platform/SDL/SDLWindow.h
- Source/Engine/Platform/UWP/UWPWindow.h
- Source/Engine/Platform/Unix/UnixFile.cpp
- Source/Engine/Platform/Unix/UnixFileSystem.cpp
- Source/Engine/Platform/Unix/UnixFileSystem.h
- Source/Engine/Platform/Web/WebPlatform.cpp
- Source/Engine/Platform/Web/WebPlatform.h
- Source/Engine/Platform/Web/WebPlatformSettings.h
- Source/Engine/Platform/Web/WebThread.h
- Source/Engine/Platform/Win32/Win32Platform.cpp
- Source/Engine/Platform/Win32/Win32Platform.h
- Source/Engine/Platform/Windows/WindowsPlatform.cpp
- Source/Engine/Platform/Windows/WindowsPlatform.h
- Source/Engine/Platform/Windows/WindowsWindow.DragDrop.cpp
- Source/Engine/Platform/Windows/WindowsWindow.cpp
- Source/Engine/Platform/Windows/WindowsWindow.h
- Source/Platforms/Web/Binaries/check_browser_version.js
- Source/Platforms/Web/Binaries/check_jspi.js
- Source/Platforms/Web/Binaries/favicon.ico
- Source/Platforms/Web/Binaries/shell.html
- Source/Tools/Flax.Build/Build/GameTarget.cs
- Source/Tools/Flax.Build/Platforms/Web/WebPlatform.cs
- Source/Tools/Flax.Build/Platforms/Web/WebToolchain.cs

</details>



The Flax Engine utilizes a robust Platform Abstraction Layer (PAL) to provide a consistent interface for core OS services such as window management, file systems, networking, and hardware information. This abstraction allows the engine to support a wide range of platforms including Windows (Win32/GDK), Linux, macOS, Android, iOS, and Web (Emscripten).

## Platform Abstraction Architecture

The core of the PAL is the `PlatformBase` class, which defines the static interface for platform-specific operations. Each platform implements these static methods (e.g., `Platform::Init`, `Platform::GetMemoryStats`) within its own implementation files. The `PlatformBase::Init` function handles baseline initialization, such as setting up the random seed and preallocating an "Out Of Memory" buffer to ensure the engine can report fatal errors even under memory pressure [Source/Engine/Platform/Base/PlatformBase.cpp:134-164]().

### Code Entity Relationship: Platform Base

The following diagram illustrates how the abstract platform interface maps to specific implementations and hardware data structures.

Title: Platform Abstraction Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CorePlatform["Platform Interface"]
        MemStats["Memory Statistics"]
        ProcInfo["CPU Information"]
    end

    subgraph "CodeEntitySpace"
        PlatformBase["PlatformBase (Source/Engine/Platform/Base/PlatformBase.h)"]
        MemoryStats["MemoryStats (Source/Engine/Platform/MemoryStats.h)"]
        CPUInfo["CPUInfo (Source/Engine/Platform/CPUInfo.h)"]
        
        WindowsPlatform["WindowsPlatform (Source/Engine/Platform/Windows/WindowsPlatform.cpp)"]
        LinuxPlatform["LinuxPlatform (Source/Engine/Platform/Linux/LinuxPlatform.cpp)"]
        MacPlatform["MacPlatform (Source/Engine/Platform/Mac/MacPlatform.cpp)"]
    end

    CorePlatform --> PlatformBase
    MemStats --> MemoryStats
    ProcInfo --> CPUInfo
    
    PlatformBase -.->|"Implements"| WindowsPlatform
    PlatformBase -.->|"Implements"| LinuxPlatform
    PlatformBase -.->|"Implements"| MacPlatform
```
**Sources:** [Source/Engine/Platform/Base/PlatformBase.cpp:1-55](), [Source/Engine/Platform/Windows/WindowsPlatform.cpp:39-132](), [Source/Engine/Platform/Linux/LinuxPlatform.cpp:61-104]()

## Windowing and Display

Flax supports two primary windowing paths: native platform windows (e.g., `WindowsWindow`, `LinuxWindow`) and the Simple DirectMedia Layer (`SDLWindow`).

### Native Window Implementations
*   **Windows (Win32):** Uses `WindowsWindow` to wrap `HWND` handles. It supports advanced features like borderless windows with custom shadows via `DwmExtendFrameIntoClientArea` [Source/Engine/Platform/Windows/WindowsWindow.cpp:160-167]() and drag-and-drop integration through `IDropTarget` [Source/Engine/Platform/Windows/WindowsWindow.DragDrop.cpp:1-10]() [Source/Engine/Platform/Windows/WindowsWindow.cpp:169-179]().
*   **Linux (X11):** Implemented in `LinuxWindow`. It handles X11 atoms for window deletion, opacity, and EWMH states. It also sets `_NET_WM_PID` to link the process ID with the window [Source/Engine/Platform/Linux/LinuxWindow.cpp:141-144]().
*   **macOS (Cocoa):** Uses `MacWindow` which manages `NSWindow` and `CAMetalLayer` for rendering [Source/Engine/Platform/Mac/MacWindow.cpp:20-23]().

### SDL Implementation
The `SDLWindow` provides a unified cross-platform windowing backend used primarily on Linux, macOS, and Web. It abstracts native handle extraction (e.g., `SDL_PROP_WINDOW_WIN32_HWND_POINTER` or `SDL_PROP_WINDOW_COCOA_WINDOW_POINTER`) via `SDL_GetWindowProperties` [Source/Engine/Platform/SDL/SDLWindow.cpp:66-88]().

Title: Window Lifecycle and Data Flow
```mermaid
sequenceDiagram
    participant App as "Engine/Editor"
    participant WB as "WindowBase"
    participant SW as "SDLWindow"
    participant SDL as "SDL3 Library"

    App->>WB: "Create(CreateWindowSettings)"
    WB->>SW: "Constructor(settings)"
    SW->>SDL: "SDL_CreateProperties()"
    SW->>SDL: "SDL_SetNumberProperty(SDL_PROP_WINDOW_CREATE_FLAGS_NUMBER, flags)"
    SW->>SDL: "SDL_CreateWindowWithProperties(props)"
    SDL-->>SW: "SDL_Window* handle"
    SW->>SW: "GetNativeWindowPointer(handle)"
    App->>SW: "Show()"
    SW->>SDL: "SDL_ShowWindow()"
```
**Sources:** [Source/Engine/Platform/SDL/SDLWindow.cpp:94-172](), [Source/Engine/Platform/Windows/WindowsWindow.cpp:58-137]()

## File System Abstraction

Each platform provides a `FileSystem` implementation to handle path manipulation and file I/O.

| Platform | Key Implementation Features | Source |
| :--- | :--- | :--- |
| **Windows** | Uses Win32 API (`CreateFileW`, `CopyFileW`). | [Source/Engine/Platform/Windows/WindowsFileSystem.cpp]() |
| **Linux** | Uses `sendfile` for high-performance file copying. | [Source/Engine/Platform/Linux/LinuxFileSystem.cpp:179-186]() |
| **Linux** | Custom MessageBox implementation using X11 fonts and drawing for headless/fallback environments. | [Source/Engine/Platform/Linux/LinuxPlatform.cpp:206-235]() |
| **macOS** | Uses `NSAlert` for native dialogs. | [Source/Engine/Platform/Mac/MacPlatform.cpp:55-104]() |

## Network Sockets

The networking layer is built upon the Berkeley Sockets API, abstracted through `NetworkBase` and platform-specific implementations like `Win32Network`.

### Socket Lifecycle
1.  **Creation:** `Win32Network::CreateSocket` initializes the native socket handle. It uses `::socket` and sets `FIONBIO` via `ioctlsocket` for non-blocking mode [Source/Engine/Platform/Win32/Win32Network.cpp:109-129]().
2.  **Configuration:** `TranslateSockOptToNative` maps engine-agnostic `NetworkSocketOption` enums to platform-specific constants like `SO_REUSEADDR`, `SO_KEEPALIVE`, and `TCP_NODELAY` [Source/Engine/Platform/Win32/Win32Network.cpp:79-107]().
3.  **Connection:** `ConnectSocket` handles the association with `NetworkEndPoint`, which encapsulates `sockaddr_in` or `sockaddr_in6` structures [Source/Engine/Platform/Win32/Win32Network.cpp:171-183]().

**Sources:** [Source/Engine/Platform/Win32/Win32Network.cpp:79-183](), [Source/Engine/Platform/Base/NetworkBase.h:1-50]()

## Input Handling

Input is managed by the `Input` service, which aggregates data from `Mouse`, `Keyboard`, and `Gamepad` devices. Platform-specific windows (e.g., `WindowsWindow`, `SDLWindow`) feed events into these devices. For example, `Mouse::OnMouseDown` queues events that are later processed during the `InputService::Update` cycle [Source/Engine/Input/Input.cpp:172-180]().

Title: Input Event Flow
```mermaid
graph LR
    subgraph "Hardware Layer"
        WinMsg["OS Window Message (WM_LBUTTONDOWN / SDL_EVENT_MOUSE_BUTTON_DOWN)"]
    end

    subgraph "Platform Implementation"
        WinWindow["WindowsWindow / SDLWindow"]
    end

    subgraph "Engine Input System"
        MouseDev["Mouse Device (Source/Engine/Input/Mouse.h)"]
        InputSrv["InputService (Source/Engine/Input/Input.cpp)"]
    end

    WinMsg --> WinWindow
    WinWindow -->|"OnMouseDown"| MouseDev
    MouseDev -->|"Enqueue Event"| InputSrv
    InputSrv -->|"Update"| Actions["ActionMappings / AxisMappings"]
```
**Sources:** [Source/Engine/Input/Input.cpp:53-91](), [Source/Engine/Input/Input.cpp:172-180](), [Source/Engine/Platform/SDL/SDLWindow.cpp:1-50]()

## Platform Specifics

### Windows (Win32/GDK)
The Windows implementation identifies the OS version by querying the Registry (`SOFTWARE\Microsoft\Windows NT\CurrentVersion`) to distinguish between Windows 7, 8.1, 10, and 11 [Source/Engine/Platform/Windows/WindowsPlatform.cpp:161-206](). It also handles High-DPI scaling by calling `GetDpiForMonitor` [Source/Engine/Platform/Windows/WindowsPlatform.cpp:106-132]().

### Linux
The Linux platform implementation initializes the X11 display connection and caches various atoms for Inter-Client Communication (ICCCM) and Extended Window Manager Hints (EWMH) [Source/Engine/Platform/Linux/LinuxPlatform.cpp:70-98](). For file dialogs, it leverages `zenity` or `kdialog` if available, otherwise logs an error [Source/Engine/Platform/Linux/LinuxFileSystem.cpp:23-63]().

### macOS
The macOS implementation (`MacPlatform`) provides helpers for converting between engine coordinates and Cocoa's bottom-left origin coordinate system via `AppleUtils::PosToCoca` [Source/Engine/Platform/Mac/MacPlatform.cpp:149-156](). It also implements clipboard access using `NSPasteboard` [Source/Engine/Platform/Mac/MacPlatform.cpp:184-214]().

### Android
The Android platform is implemented in `AndroidPlatform.cpp` and `AndroidFileSystem.cpp`. It provides specific implementations for file system operations, such as `ShowOpenFileDialog` and `ShowBrowseFolderDialog`, which are typically handled by Android's native intent system for file selection.

### iOS
The iOS platform is implemented in `ApplePlatform.cpp` and `AppleFileSystem.cpp`. It shares some common utilities with macOS due to both being Apple platforms.

### Web (Emscripten)
The Web implementation utilizes the `WebPlatform` class and `SDLWindow`. It maps the engine's rendering to a specific HTML5 Canvas ID defined by `WEB_CANVAS_ID` [Source/Engine/Platform/SDL/SDLWindow.cpp:163-166]().

**Sources:** [Source/Engine/Platform/Windows/WindowsPlatform.cpp:161-206](), [Source/Engine/Platform/Linux/LinuxPlatform.cpp:70-98](), [Source/Engine/Platform/Linux/LinuxFileSystem.cpp:23-63](), [Source/Engine/Platform/Mac/MacPlatform.cpp:149-214](), [Source/Engine/Platform/SDL/SDLWindow.cpp:163-166](), [Source/Engine/Platform/Android/AndroidPlatform.cpp](), [Source/Engine/Platform/Android/AndroidFileSystem.cpp](), [Source/Engine/Platform/Apple/ApplePlatform.cpp](), [Source/Engine/Platform/Apple/AppleFileSystem.cpp](), [Source/Engine/Platform/Web/WebPlatform.cpp]()

---

# Page: Build System (Flax.Build)

# Build System (Flax.Build)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- Source/Engine/Main/UWP/main.cpp
- Source/Engine/Platform/Win32/IncludeWindowsHeaders.h
- Source/Engine/Scripting/Scripting.Build.cs
- Source/Platforms/Android/Binaries/Project/app/src/main/java/com/flaxengine/GameActivity.java
- Source/Platforms/Linux/Binaries/ThirdParty/x64/libassimp.a
- Source/Platforms/UWP/Binaries/Project.csproj
- Source/ThirdParty/assimp/assimp.Build.cs
- Source/ThirdParty/nethost/FlaxEngine.CSharp.runtimeconfig.json
- Source/ThirdParty/nethost/nethost.Build.cs
- Source/Tools/Flax.Build.Tests/Flax.Build.Tests.Build.cs
- Source/Tools/Flax.Build.Tests/Flax.Build.Tests.csproj
- Source/Tools/Flax.Build/Build/Builder.Projects.cs
- Source/Tools/Flax.Build/Build/Builder.cs
- Source/Tools/Flax.Build/Build/DotNet/Builder.DotNet.cs
- Source/Tools/Flax.Build/Build/DotNet/DotNetAOT.cs
- Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs
- Source/Tools/Flax.Build/Build/EngineTarget.cs
- Source/Tools/Flax.Build/Build/FileCache.cs
- Source/Tools/Flax.Build/Build/Graph/TaskGraph.cs
- Source/Tools/Flax.Build/Build/NativeCpp/BuildOptions.cs
- Source/Tools/Flax.Build/Build/NativeCpp/Builder.NativeCpp.cs
- Source/Tools/Flax.Build/Build/NativeCpp/CompileEnvironment.cs
- Source/Tools/Flax.Build/Build/NativeCpp/IncludesCache.cs
- Source/Tools/Flax.Build/Build/Platform.cs
- Source/Tools/Flax.Build/Build/Profiling.cs
- Source/Tools/Flax.Build/Build/Sdk.cs
- Source/Tools/Flax.Build/Build/Target.cs
- Source/Tools/Flax.Build/Build/Toolchain.cs
- Source/Tools/Flax.Build/Configuration.cs
- Source/Tools/Flax.Build/Deploy/VCEnvironment.cs
- Source/Tools/Flax.Build/Deps/Dependencies/Assimp.cs
- Source/Tools/Flax.Build/Deps/Dependencies/NvCloth.cs
- Source/Tools/Flax.Build/Deps/Dependencies/OpenAL.cs
- Source/Tools/Flax.Build/Deps/Dependencies/PhysX.cs
- Source/Tools/Flax.Build/Deps/Dependencies/curl.cs
- Source/Tools/Flax.Build/Deps/Dependencies/freetype.cs
- Source/Tools/Flax.Build/Deps/Dependencies/nethost.cs
- Source/Tools/Flax.Build/Deps/Dependencies/vorbis.cs
- Source/Tools/Flax.Build/Deps/Dependency.cs
- Source/Tools/Flax.Build/Deps/DepsBuilder.cs
- Source/Tools/Flax.Build/Deps/Downloader.cs
- Source/Tools/Flax.Build/Flax.Build.csproj
- Source/Tools/Flax.Build/Globals.cs
- Source/Tools/Flax.Build/Platforms/Apple/AppleToolchain.cs
- Source/Tools/Flax.Build/Platforms/GDK/GDKPlatform.cs
- Source/Tools/Flax.Build/Platforms/Linux/LinuxToolchain.cs
- Source/Tools/Flax.Build/Platforms/UWP/UWPPlatform.cs
- Source/Tools/Flax.Build/Platforms/UWP/UWPToolchain.cs
- Source/Tools/Flax.Build/Platforms/Unix/UnixPlatform.cs
- Source/Tools/Flax.Build/Platforms/Unix/UnixToolchain.cs
- Source/Tools/Flax.Build/Platforms/Windows/WindowsPlatform.cs
- Source/Tools/Flax.Build/Platforms/Windows/WindowsPlatformBase.cs
- Source/Tools/Flax.Build/Platforms/Windows/WindowsToolchain.cs
- Source/Tools/Flax.Build/Platforms/Windows/WindowsToolchainBase.cs
- Source/Tools/Flax.Build/Program.cs
- Source/Tools/Flax.Build/Projects/Project.cs
- Source/Tools/Flax.Build/Projects/ProjectFormat.cs
- Source/Tools/Flax.Build/Projects/ProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/VisualStudio/CSProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/VisualStudio/CSSDKProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/VisualStudio/VCProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/VisualStudio/VisualStudioInstance.cs
- Source/Tools/Flax.Build/Projects/VisualStudio/VisualStudioProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/VisualStudioCode/VisualStudioCodeInstance.cs
- Source/Tools/Flax.Build/Projects/VisualStudioCode/VisualStudioCodeProjectGenerator.cs
- Source/Tools/Flax.Build/Projects/XCodeProjectGenerator.cs
- Source/Tools/Flax.Build/Utilities/BuildException.cs
- Source/Tools/Flax.Build/Utilities/Utilities.cs

</details>



The Flax Engine uses a custom, cross-platform build tool called `Flax.Build`. It is a C#-based utility responsible for managing project structures, compiling native C++ and managed C# code, generating glue code for scripting bindings, and producing final executable binaries for various platforms.

## System Architecture

`Flax.Build` operates by parsing build rules defined in C# scripts (`.Build.cs`), constructing a dependency graph, and executing tasks through platform-specific toolchains.

### Core Components and Code Entities

| Component | Description | Key Class/Entity |
| :--- | :--- | :--- |
| **Builder** | The central execution engine that orchestrates the build process. | `Flax.Build.Builder` [[Source/Tools/Flax.Build/Build/Builder.cs:14-15]]() |
| **Target** | Defines the final output (e.g., Engine, Game, Editor). | `Flax.Build.Target` [[Source/Tools/Flax.Build/Build/Target.cs:18-19]]() |
| **Module** | The basic unit of code (source files, dependencies). | `Flax.Build.Module` [[Source/Tools/Flax.Build/Build/Module.cs:15-16]]() |
| **Toolchain** | Platform-specific logic for compilers and linkers. | `Flax.Build.Toolchain` [[Source/Tools/Flax.Build/Build/Toolchain.cs:16-17]]() |
| **Task Graph** | A directed acyclic graph (DAG) of build tasks. | `Flax.Build.Graph.TaskGraph` [[Source/Tools/Flax.Build/Build/Graph/TaskGraph.cs:14-15]]()

### Build Data Flow
The following diagram illustrates how `Flax.Build` transforms source rules into executable tasks.

**Build Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Rule Parsing Space"
        A["Target (*.Target.cs)"] --> C["Builder.BuildTarget"]
        B["Module (*.Build.cs)"] --> C
    end

    subgraph "Task Generation Space"
        C --> D["BuildData"]
        D --> E["Toolchain.SetupEnvironment"]
        E --> F["TaskGraph.Add"]
    end

    subgraph "Execution Space"
        F --> G["Assembler.Execute"]
        G --> H["Compiler/Linker Execution"]
    end

    C["Flax.Build.Builder.BuildTarget"]
    D["Flax.Build.Builder.BuildData"]
    E["Flax.Build.Toolchain.SetupEnvironment"]
    F["Flax.Build.Graph.TaskGraph"]
    G["Flax.Build.Assembler.Execute"]
```
**Sources:** [[Source/Tools/Flax.Build/Build/Builder.cs:14-15]](), [[Source/Tools/Flax.Build/Build/NativeCpp/Builder.NativeCpp.cs:17-55]](), [[Source/Tools/Flax.Build/Build/Assembler.cs:15-16]]()

---

## Build Targets and Modules

### Targets
A `Target` specifies how a binary or a set of binaries is constructed. Key target types include:
*   **EngineTarget**: Builds the core engine binaries [[Source/Tools/Flax.Build/Build/EngineTarget.cs:11-12]]().
*   **GameTarget**: Builds the specific game project binaries [[Source/Tools/Flax.Build/Build/GameTarget.cs:11-12]]().

Targets define their supported platforms, configurations (Debug, Development, Release), and the list of modules they include [[Source/Tools/Flax.Build/Build/Target.cs:140-160]]().

### Modules
Modules are the building blocks of targets. Each module defines its own:
*   **Source Files**: Automatically gathered from the module directory.
*   **Dependencies**: Other modules required via `PrivateDependencies` or `PublicDependencies`.
*   **External Dependencies**: Libraries and include paths for third-party code.

**Sources:** [[Source/Tools/Flax.Build/Build/Target.cs:18-19]](), [[Source/Tools/Flax.Build/Build/Module.cs:15-16]]()

---

## Toolchains and Platforms

`Flax.Build` abstracts compiler differences (MSVC, Clang, GCC) through the `Toolchain` class.

### Supported Toolchains
*   **Windows**: Uses `WindowsToolchainBase` and derived classes which interface with `cl.exe` (MSVC) and `link.exe` [[Source/Tools/Flax.Build/Platforms/Windows/WindowsToolchainBase.cs:21-22]](). It detects installed Visual Studio versions and Windows SDKs [[Source/Tools/Flax.Build/Platforms/Windows/WindowsToolchainBase.cs:83-138]]().
*   **Linux/Unix**: Uses `UnixToolchain` and `LinuxToolchain` which interface with `clang++` and `lld` [[Source/Tools/Flax.Build/Platforms/Unix/UnixToolchain.cs:18-19]](), [[Source/Tools/Flax.Build/Platforms/Linux/LinuxToolchain.cs:28-29]]().
*   **Apple (Mac/iOS)**: Uses `AppleToolchain` for Xcode-based builds [[Source/Tools/Flax.Build/Platforms/Apple/AppleToolchain.cs:15-16]]().

### Build Environment Setup
The toolchain is responsible for setting up the `BuildOptions`, which include preprocessor definitions, include paths, and library paths required for the specific platform and architecture [[Source/Tools/Flax.Build/Build/NativeCpp/Builder.NativeCpp.cs:23-30]](). For instance, `LinuxToolchain` adds `PLATFORM_LINUX` and configures `-fPIC` for shared libraries [[Source/Tools/Flax.Build/Platforms/Linux/LinuxToolchain.cs:70-95]]().

**Sources:** [[Source/Tools/Flax.Build/Build/Toolchain.cs:16-17]](), [[Source/Tools/Flax.Build/Platforms/Windows/WindowsToolchainBase.cs:145-153]](), [[Source/Tools/Flax.Build/Platforms/Linux/LinuxToolchain.cs:35-37]]()

---

## .NET SDK Integration

Flax uses modern .NET for scripting. `Flax.Build` manages the .NET SDK lifecycle via the `DotNetSdk` class.

### Key Functions
*   **SDK Detection**: Locates installed .NET SDKs and ensures they meet the minimum version requirement (currently 10.0) [[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:134-135]]().
*   **Runtime Hosting**: Identifies the host type (`CoreCLR` for Desktop platforms like Windows/Linux/Mac, `Mono` for others) [[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:33-44]](), [[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:72-82]]().
*   **Assembly Compilation**: The `BuildDotNet` method handles the invocation of the C# compiler for modules and targets [[Source/Tools/Flax.Build/Build/DotNet/Builder.DotNet.cs:132-132]]().
*   **C# Language Version**: Determines the maximum supported C# language version based on the detected .NET SDK version [[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:168-178]]().

**DotNet SDK Integration Flow**
```mermaid
graph TD
    A[".NET SDK Installation"] --> B{{"DotNetSdk.Instance"}}
    B --> C{{"DotNetSdk.IsValid"}}
    C -- "True" --> D["Locate SDK Root Path"]
    C -- "False" --> E["DotNetSdk.MissingException"]
    D --> F["Determine SDK Version (e.g., 10.0)"]
    F --> G["Determine C# Language Version (e.g., 14.0)"]
    D --> H["Identify Host Runtimes (CoreCLR/Mono)"]
    H --> I["nethost Module Setup (Native Interop)"]
    I --> J["BuildDotNet (C# Compilation)"]
    J --> K["Target Output (e.g., .dll, .exe)"]

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f00,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
```
**Sources:** [[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:28-29]](), [[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:134-135]](), [[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:33-44]](), [[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:72-82]](), [[Source/Tools/Flax.Build/Build/DotNet/Builder.DotNet.cs:132-132]](), [[Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:168-178]](), [[Source/ThirdParty/nethost/nethost.Build.cs:35-60]]()

---

## Project File Generation

`Flax.Build` can generate IDE project files to facilitate development. This is handled by `ProjectGenerator` implementations.

### Supported Generators
*   **Visual Studio**: `VisualStudioProjectGenerator` creates `.sln` and `.vcxproj` files [[Source/Tools/Flax.Build/Projects/VisualStudio/VisualStudioProjectGenerator.cs:17-18]]().
*   **C# SDK Projects**: `CSSDKProjectGenerator` specifically handles modern `.csproj` files for .NET SDK integration [[Source/Tools/Flax.Build/Projects/VisualStudio/CSSDKProjectGenerator.cs:15-16]](). It configures target frameworks, output types, and C# language versions based on the detected .NET SDK [[Source/Tools/Flax.Build/Projects/VisualStudio/CSSDKProjectGenerator.cs:97-109]]().
*   **VS Code**: `VisualStudioCodeProjectGenerator` creates `.vscode/tasks.json` and `launch.json` for cross-platform development [[Source/Tools/Flax.Build/Projects/VisualStudioCode/VisualStudioCodeProjectGenerator.cs:13-14]]().

**Project Generation Logic**
```mermaid
graph LR
    subgraph "Logic Space"
        A["Builder.GenerateProjects"] --> B["RulesAssembly"]
        B --> C["ProjectGenerator.Generate"]
    end

    subgraph "Entity Space"
        C --> D["VCProjectGenerator"]
        C --> E["CSSDKProjectGenerator"]
        C --> F["VisualStudioCodeProjectGenerator"]
    end

    A["Flax.Build.Builder.GenerateProjects"]
    D["Flax.Build.Projects.VisualStudio.VCProjectGenerator"]
    E["Flax.Build.Projects.VisualStudio.CSSDKProjectGenerator"]
    F["Flax.Build.Projects.VisualStudioCode.VisualStudioCodeProjectGenerator"]
```
**Sources:** [[Source/Tools/Flax.Build/Build/Builder.Projects.cs:32-37]](), [[Source/Tools/Flax.Build/Projects/VisualStudio/CSSDKProjectGenerator.cs:15-16]](), [[Source/Tools/Flax.Build/Projects/VisualStudioCode/VisualStudioCodeProjectGenerator.cs:135-140]](), [[Source/Tools/Flax.Build/Projects/VisualStudio/CSSDKProjectGenerator.cs:97-109]]()

---

## Dependency Management

The build system handles pre-built third-party dependencies through the `Flax.Deps` namespace.

### Dependency Class
The `Dependency` abstract class provides a framework for downloading and building third-party libraries (e.g., PhysX, Assimp, OpenAL) [[Source/Tools/Flax.Build/Deps/Dependency.cs:17-18]]().
*   **Platforms**: Defines which platforms the dependency supports based on the current build host [[Source/Tools/Flax.Build/Deps/Dependency.cs:83-116]]().
*   **Build**: An abstract method that executes the specific build commands, often involving `cmake` detection and execution [[Source/Tools/Flax.Build/Deps/Dependency.cs:56-78]](), [[Source/Tools/Flax.Build/Deps/Dependency.cs:184-185]]().

**Sources:** [[Source/Tools/Flax.Build/Deps/Dependency.cs:12-13]](), [[Source/Tools/Flax.Build/Deps/Dependencies/PhysX.cs:14-15]](), [[Source/Tools/Flax.Build/Deps/Dependencies/Assimp.cs:13-14]]()

---

## AOT Compilation

Flax.Build supports Ahead-Of-Time (AOT) compilation for C# code, which can improve startup performance and reduce memory usage, especially on platforms with limited JIT capabilities.

### DotNetAOT Class
The `DotNetAOT` class manages the AOT compilation process [[Source/Tools/Flax.Build/Build/DotNet/DotNetAOT.cs:11-12]]().
*   **Compile**: The `Compile` method orchestrates the AOT compilation using the `crossgen2` tool from the .NET SDK [[Source/Tools/Flax.Build/Build/DotNet/DotNetAOT.cs:20-21]]().
*   **Platform-Specific Options**: It applies platform-specific options and arguments to `crossgen2` to generate native code suitable for the target platform and architecture [[Source/Tools/Flax.Build/Build/DotNet/DotNetAOT.cs:22-100]](). This includes handling different runtime identifiers (RID) and output formats.
*   **Dependency Management**: Ensures that all necessary dependencies are available for the AOT compilation process.

**AOT Compilation Process**
```mermaid
graph TD
    A["Builder.BuildDotNet (C# Assembly)"] --> B{{"DotNetAOT.Compile"}}
    B --> C["Locate crossgen2 Tool"]
    C --> D["Gather Platform-Specific RIDs"]
    D --> E["Prepare crossgen2 Arguments"]
    E --> F["Execute crossgen2"]
    F --> G["Generate Native Code (.dll, .so, .dylib)"]
    G --> H["Integrate Native Code into Target"]

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
```
**Sources:** [[Source/Tools/Flax.Build/Build/DotNet/DotNetAOT.cs:11-12]](), [[Source/Tools/Flax.Build/Build/DotNet/DotNetAOT.cs:20-21]](), [[Source/Tools/Flax.Build/Build/DotNet/DotNetAOT.cs:22-100]]()

---

# Page: Game Cooker and Deployment

# Game Cooker and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Flax.flaxproj
- Source/Editor/Cooker/CookingData.h
- Source/Editor/Cooker/GameCooker.cpp
- Source/Editor/Cooker/GameCooker.h
- Source/Editor/Cooker/Platform/Android/AndroidPlatformTools.cpp
- Source/Editor/Cooker/Platform/GDK/GDKPlatformTools.cpp
- Source/Editor/Cooker/Platform/GDK/GDKPlatformTools.h
- Source/Editor/Cooker/Platform/Linux/LinuxPlatformTools.cpp
- Source/Editor/Cooker/Platform/Linux/LinuxPlatformTools.h
- Source/Editor/Cooker/Platform/Mac/MacPlatformTools.cpp
- Source/Editor/Cooker/Platform/Mac/MacPlatformTools.h
- Source/Editor/Cooker/Platform/UWP/UWPPlatformTools.cpp
- Source/Editor/Cooker/Platform/UWP/UWPPlatformTools.h
- Source/Editor/Cooker/Platform/Windows/WindowsPlatformTools.cpp
- Source/Editor/Cooker/Platform/Windows/WindowsPlatformTools.h
- Source/Editor/Cooker/Platform/iOS/iOSPlatformTools.cpp
- Source/Editor/Cooker/Platform/iOS/iOSPlatformTools.h
- Source/Editor/Cooker/PlatformTools.h
- Source/Editor/Cooker/Steps/CompileScriptsStep.cpp
- Source/Editor/Cooker/Steps/CookAssetsStep.cpp
- Source/Editor/Cooker/Steps/CookAssetsStep.h
- Source/Editor/Cooker/Steps/DeployDataStep.cpp
- Source/Editor/Cooker/Steps/PrecompileAssembliesStep.cpp
- Source/Editor/Editor.cpp
- Source/Editor/Utilities/EditorUtilities.cpp
- Source/Editor/Utilities/EditorUtilities.h
- Source/Editor/Windows/GameCookerWindow.cs
- Source/Engine/Audio/Audio.Build.cs
- Source/Engine/Audio/AudioSettings.h
- Source/Engine/Core/Compiler.h
- Source/Engine/Core/Config/BuildSettings.h
- Source/Engine/Core/Config/GameSettings.cpp
- Source/Engine/Core/Config/GameSettings.cs
- Source/Engine/Core/Config/GameSettings.h
- Source/Engine/Core/Config/LayersTagsSettings.h
- Source/Engine/Core/Config/PlatformSettingsBase.h
- Source/Engine/Core/Config/TimeSettings.h
- Source/Engine/Graphics/Config.h
- Source/Engine/Graphics/Shaders/Cache/ShaderAssetBase.cpp
- Source/Engine/Graphics/Shaders/Cache/ShaderCacheManager.cpp
- Source/Engine/Input/InputSettings.h
- Source/Engine/Localization/LocalizationSettings.h
- Source/Engine/Main/Main.Build.cs
- Source/Engine/Main/Windows/main.cpp
- Source/Engine/Navigation/NavigationSettings.h
- Source/Engine/Physics/Physics.Build.cs
- Source/Engine/Physics/PhysicsSettings.h
- Source/Engine/Platform/Android/AndroidDefines.h
- Source/Engine/Platform/Android/AndroidPlatformSettings.h
- Source/Engine/Platform/Apple/ApplePlatformSettings.h
- Source/Engine/Platform/GDK/GDKPlatformSettings.h
- Source/Engine/Platform/Linux/LinuxPlatformSettings.h
- Source/Engine/Platform/Mac/MacFileSystem.cpp
- Source/Engine/Platform/Mac/MacPlatformSettings.h
- Source/Engine/Platform/Platform.Build.cs
- Source/Engine/Platform/UWP/UWPPlatformSettings.h
- Source/Engine/Platform/Web/WebDefines.h
- Source/Engine/Platform/Win32/Win32Thread.cpp
- Source/Engine/Platform/Windows/WindowsPlatformSettings.h
- Source/Engine/Platform/iOS/iOSDefines.h
- Source/Engine/Platform/iOS/iOSPlatformSettings.h
- Source/Engine/Streaming/StreamingSettings.h
- Source/FlaxEditor.Build.cs
- Source/Platforms/Android/Binaries/Project/app/build.gradle
- Source/Platforms/Android/Binaries/Project/build.gradle
- Source/Platforms/Android/Binaries/Project/gradle.properties
- Source/Platforms/Android/Binaries/Project/gradle/wrapper/gradle-wrapper.properties
- Source/Platforms/iOS/Binaries/Project/FlaxGame/Assets.xcassets/AppIcon.appiconset/Contents.json
- Source/ThirdParty/PhysX/PhysX.Build.cs
- Source/ThirdParty/PhysX/foundation/PxIntrinsics.h
- Source/ThirdParty/rapidjson/reader.h
- Source/Tools/Flax.Build/Deploy/Deployer.cs
- Source/Tools/Flax.Build/Deploy/Deployment.Editor.cs
- Source/Tools/Flax.Build/Deploy/Deployment.Platforms.cs
- Source/Tools/Flax.Build/Deploy/Deployment.Utils.cs
- Source/Tools/Flax.Build/Deploy/FlaxBuild.cs
- Source/Tools/Flax.Build/Platforms/Mac/MacPlatform.cs
- Source/Tools/Flax.Build/Platforms/Mac/MacToolchain.cs
- Source/Tools/Flax.Build/Platforms/iOS/iOSToolchain.cs

</details>



The Game Cooker is a specialized engine subsystem responsible for transforming project source assets, scripts, and engine binaries into a distribution-ready format for specific target platforms. It manages the entire build pipeline, including asset serialization, shader compilation, C# script compilation, and platform-specific packaging.

## Game Cooker Pipeline

The cooking process is orchestrated by the `GameCooker` class, which executes a series of sequential `BuildStep` objects. The pipeline is designed to be asynchronous, running on a dedicated thread to prevent blocking the Editor UI [Source/Editor/Cooker/GameCooker.cpp:83-105]().

### Cooking Steps

The pipeline consists of several key stages, each represented by a class inheriting from `GameCooker::BuildStep`:

| Step | Class | Description |
| :--- | :--- | :--- |
| **Validate** | `ValidateStep` | Verifies build settings, output paths, and platform-specific requirements [Source/Editor/Cooker/GameCooker.cpp:19](). |
| **Compile Scripts** | `CompileScriptsStep` | Invokes `Flax.Build` to compile C# and C++ source code into binary modules [Source/Editor/Cooker/GameCooker.cpp:20](). |
| **Precompile Assemblies** | `PrecompileAssembliesStep` | Performs Ahead-Of-Time (AOT) compilation for managed assemblies if enabled for the target platform [Source/Editor/Cooker/GameCooker.cpp:21](). |
| **Collect Assets** | `CollectAssetsStep` | Crawls the project to identify all assets required for the build based on scene references and "always included" settings [Source/Editor/Cooker/GameCooker.cpp:23](). |
| **Cook Assets** | `CookAssetsStep` | Processes raw assets into platform-specific formats (e.g., texture compression, shader cross-compilation) [Source/Editor/Cooker/Steps/CookAssetsStep.cpp:3-15](). |
| **Deploy Data** | `DeployDataStep` | Copies engine binaries, .NET runtime, and content files to the final output directory [Source/Editor/Cooker/Steps/DeployDataStep.cpp:15-23](). |
| **Post-Process** | `PostProcessStep` | Handles platform-specific packaging like creating Android APKs or Mac `.app` bundles [Source/Editor/Cooker/GameCooker.cpp:25](). |

### Build Pipeline Flow

The following diagram illustrates the data flow and execution order of the cooking system.

**Cooking Pipeline Execution Flow**
```mermaid
graph TD
    subgraph "Editor UI Space"
        A["GameCookerWindow.cs"] -->|"StartBuild()"| B["GameCooker.cs (Managed)"]
    end

    subgraph "Native Cooking Engine"
        B -->|"Internal_Start()"| C["GameCooker::Build() (C++)"]
        C --> D["CookingData Initialization"]
        D --> E["Execute BuildSteps"]
        
        subgraph "Step Execution"
            E1["ValidateStep"] --> E2["CompileScriptsStep"]
            E2 --> E2_5["PrecompileAssembliesStep"]
            E2_5 --> E3["CollectAssetsStep"]
            E3 --> E4["CookAssetsStep"]
            E4 --> E5["DeployDataStep"]
            E5 --> E6["PostProcessStep"]
        end
    end

    subgraph "Platform Tools Integration"
        E4 -->|"GetTextureFormat()"| F["PlatformTools"]
        E6 -->|"OnPostProcess()"| F
    end
```
Sources: [Source/Editor/Cooker/GameCooker.cpp:104-105](), [Source/Editor/Windows/GameCookerWindow.cs:24-30](), [Source/Editor/Cooker/Steps/CookAssetsStep.cpp:53-60](), [Source/Editor/Cooker/GameCooker.cpp:21]()

## CookingData

`CookingData` is the central state container passed between build steps. It holds configuration, output paths, and build statistics [Source/Editor/Cooker/CookingData.h:216-250]().

*   **BuildPlatform**: Target architecture (e.g., `Windows64`, `AndroidARM64`, `MacOSARM64`) [Source/Editor/Cooker/GameCooker.cpp:125-162]().
*   **BuildConfiguration**: Optimization level (`Debug`, `Development`, `Release`) [Source/Editor/Cooker/GameCooker.cpp:165-178]().
*   **Paths**: Manages `OriginalOutputPath`, `DataOutputPath`, and `CacheDirectory` [Source/Editor/Cooker/CookingData.h:248-260]().
*   **AOT Mode**: Defines how .NET code is handled via `DotNetAOTModes` (e.g., `ILC`, `MonoAOTStatic`) [Source/Editor/Cooker/GameCooker.cpp:180-197]().

Sources: [Source/Editor/Cooker/CookingData.h:216-250](), [Source/Editor/Cooker/GameCooker.cpp:125-197]()

## Platform Tools

The `PlatformTools` class provides an abstraction for platform-specific build logic. Each supported platform implements a derived class (e.g., `AndroidPlatformTools`, `MacPlatformTools`) to handle unique requirements.

### Platform-Specific Implementations

*   **Android**: Handles APK/AAB generation, manifest merging, and texture conversion to ASTC formats based on `AndroidPlatformSettings` [Source/Editor/Cooker/Platform/Android/AndroidPlatformTools.cpp:39-55](). It also manages Android-specific permissions like `READ_EXTERNAL_STORAGE` [Source/Editor/Cooker/Platform/Android/AndroidPlatformTools.cpp:175-198]().
*   **Mac**: Manages the creation of `.app` bundles, `.plist` generation, and code signing via `/usr/bin/codesign` [Source/Editor/Cooker/Platform/Mac/MacPlatformTools.cpp:37-72](). It also exports the application icon into an `.iconset` [Source/Editor/Cooker/Platform/Mac/MacPlatformTools.cpp:151-164]().
*   **iOS**: Handles AOT compilation requirements and prepares the Xcode project structure [Source/Editor/Cooker/Platform/iOS/iOSPlatformTools.cpp:108-111]().
*   **Windows**: Handles deployment of Windows-specific binaries and libraries.
*   **UWP**: Manages UWP app package creation.
*   **Linux**: Handles deployment of Linux-specific binaries and libraries.
*   **Web**: Prepares the project for WebAssembly deployment.

### Data Association Diagram

This diagram maps the high-level platform concepts to the specific C++ tool classes and their settings.

**Platform Tooling and Settings Mapping**
```mermaid
classDiagram
    class PlatformTools {
        <<abstract>>
        +GetTextureFormat()
        +OnBuildStarted()
        +OnPostProcess()
        +UseAOT()
        +UseSystemDotnet()
    }
    class AndroidPlatformTools {
        +DeployIcon()
        +GetQualityTextureFormat()
    }
    class MacPlatformTools {
        +CodeSign()
        +GetAppName()
    }
    class iOSPlatformTools {
        +UseAOT()
    }
    class WindowsPlatformTools
    class UWPPlatformTools
    class LinuxPlatformTools
    class WebPlatformTools
    class GDKPlatformTools

    PlatformTools <|-- AndroidPlatformTools
    PlatformTools <|-- MacPlatformTools
    PlatformTools <|-- iOSPlatformTools
    PlatformTools <|-- WindowsPlatformTools
    PlatformTools <|-- UWPPlatformTools
    PlatformTools <|-- LinuxPlatformTools
    PlatformTools <|-- WebPlatformTools
    PlatformTools <|-- GDKPlatformTools

    AndroidPlatformTools ..> AndroidPlatformSettings : uses
    MacPlatformTools ..> MacPlatformSettings : uses
    iOSPlatformTools ..> iOSPlatformSettings : uses

    class AndroidPlatformSettings {
        +PackageName
        +TexturesQuality
        +Permissions
    }
    class MacPlatformSettings {
        +AppIdentifier
        +OverrideIcon
    }
    class iOSPlatformSettings {
        +AppIdentifier
        +OverrideIcon
    }
```
Sources: [Source/Editor/Cooker/Platform/Android/AndroidPlatformTools.cpp:58-78](), [Source/Editor/Cooker/Platform/Mac/MacPlatformTools.cpp:75-98](), [Source/Editor/Cooker/Platform/Android/AndroidPlatformTools.cpp:153-170](), [Source/Editor/Cooker/PlatformTools.h:30-100](), [Source/Engine/Platform/Android/AndroidPlatformSettings.h:15-127](), [Source/Engine/Platform/Mac/MacPlatformSettings.h:15-71](), [Source/Engine/Platform/iOS/iOSPlatformSettings.h:15-113]()

## Deployment and Data Marshalling

The `DeployDataStep` is responsible for organizing the final build layout. It handles the deployment of the .NET runtime and engine binaries.

### .NET Runtime Deployment
The engine supports multiple .NET integration modes. For platforms like Windows and Linux, it copies the `.NET` runtime files into the `Dotnet` subfolder of the output directory [Source/Editor/Cooker/Steps/DeployDataStep.cpp:61-74](). If a prebuilt runtime is not found, it attempts to locate the system SDK using `EditorUtilities::GetSDK` with the `DotNetSdk` argument [Source/Editor/Cooker/Steps/DeployDataStep.cpp:89-90](). The `DeployDataStep` also handles AOT compilation by deploying .NET files into an intermediate cooking directory if `DotNetAOTModes` is enabled [Source/Editor/Cooker/Steps/DeployDataStep.cpp:33-41]().

### Asset Cooking Cache
To speed up subsequent builds, the `CookAssetsStep` maintains a cache in the `Cache/Cooked` folder.
*   **CacheEntry**: Stores the `Guid`, `TypeName`, and `FileModified` timestamp of the source asset to determine if re-cooking is necessary [Source/Editor/Cooker/Steps/CookAssetsStep.cpp:69-96]().
*   **Invalidation**: The cache is invalidated if build settings change (e.g., changing texture compression quality in `AndroidPlatformSettings` triggers `InvalidateCacheTextures`) [Source/Editor/Cooker/Steps/CookAssetsStep.cpp:119-129](), [Source/Editor/Cooker/Platform/Android/AndroidPlatformTools.cpp:116-130]().

Sources: [Source/Editor/Cooker/Steps/DeployDataStep.cpp:15-108](), [Source/Editor/Cooker/Steps/CookAssetsStep.cpp:69-129](), [Source/Editor/Cooker/Platform/Android/AndroidPlatformTools.cpp:116-130]()

## Game Cooker Window UI

The `GameCookerWindow` provides the Editor interface for configuring builds. It uses a `BuildTabProxy` to manage per-platform options and availability checks [Source/Editor/Windows/GameCookerWindow.cs:37-56]().

### Availability Checks
The window checks if the necessary build tools (binaries for the target platform) are installed in the `Source/Platforms/[Platform]/Binaries` directory [Source/Editor/Windows/GameCookerWindow.cs:153-155](). If missing, it provides instructions for downloading the required packages via the Flax Launcher [Source/Editor/Windows/GameCookerWindow.cs:160-179]().

### Platform Support Matrix
The UI filters available platforms based on the host OS:
*   **Windows Host**: Supports Windows, UWP, Linux, Android, Web [Source/Editor/Windows/GameCookerWindow.cs:109-120]().
*   **Linux Host**: Supports Linux, Android, Web [Source/Editor/Windows/GameCookerWindow.cs:121-131]().
*   **Mac Host**: Supports macOS, iOS, Android, Web [Source/Editor/Windows/GameCookerWindow.cs:133-146]().

Sources: [Source/Editor/Windows/GameCookerWindow.cs:30-180]()

---

# Page: Additional Engine Systems

# Additional Engine Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Audio/Audio.cpp
- Source/Engine/Audio/Audio.h
- Source/Engine/Audio/AudioBackend.h
- Source/Engine/Audio/AudioClip.cpp
- Source/Engine/Audio/AudioClip.h
- Source/Engine/Audio/AudioSource.cpp
- Source/Engine/Audio/AudioSource.h
- Source/Engine/Audio/None/AudioBackendNone.cpp
- Source/Engine/Audio/None/AudioBackendNone.h
- Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp
- Source/Engine/Audio/OpenAL/AudioBackendOAL.h
- Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp
- Source/Engine/Audio/XAudio2/AudioBackendXAudio2.h
- Source/Engine/Content/Asset.cpp
- Source/Engine/Content/Asset.h
- Source/Engine/Content/BinaryAsset.cpp
- Source/Engine/Content/BinaryAsset.h
- Source/Engine/Content/Cache/AssetsCache.cpp
- Source/Engine/Content/Cache/AssetsCache.h
- Source/Engine/Content/Content.cpp
- Source/Engine/Content/Content.h
- Source/Engine/Content/JsonAsset.cpp
- Source/Engine/Content/JsonAsset.h
- Source/Engine/Content/Loading/Tasks/LoadAssetDataTask.h
- Source/Engine/Content/Types.h
- Source/Engine/Core/Config/Settings.h
- Source/Engine/Platform/Windows/WindowsFileSystem.cpp

</details>



This page provides a high-level overview of the supplementary systems within the Flax Engine. These systems handle specialized functionality such as spatialized audio, user interface rendering, particle effects, environmental simulation (terrain and navigation), and the underlying asset streaming and localization pipelines.

### System Mapping: Code to Concept

The following diagram illustrates how the primary engine systems map to their respective C++ and C# implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Audio["Audio System"]
        UI["UI System"]
        Content["Asset & Content"]
    end

    subgraph "Code Entity Space"
        Audio --> AudioS["Audio (Service)"]
        Audio --> ASrc["AudioSource (Actor)"]
        Audio --> AB["AudioBackend (Abstraction)"]
        
        UI --> UIC["UICanvas (Actor)"]
        UI --> UICtrl["UIControl (Actor)"]
        UI --> GUI["GUI::Control (Base)"]
        
        Content --> CS["Content (Service)"]
        Content --> AS["Asset (Base)"]
        Content --> ST["StreamableResource"]
    end

    AudioS --> AB
    AB --> OAL["AudioBackendOAL (OpenAL)"]
    AB --> XA2["AudioBackendXAudio2 (XAudio2)"]
```
Sources: [Source/Engine/Audio/Audio.h:39-45](), [Source/Engine/UI/UICanvas.cs:111-115](), [Source/Engine/Audio/AudioBackend.h:1-20]()

---

## Audio System
The Audio system manages the playback of sound effects and music. It utilizes a backend abstraction layer to support multiple platform-specific APIs.

*   **Audio Service**: The central `ContentService` (derived from `EngineService`) manages the lifecycle of the audio backend, device enumeration, and global volume settings [Source/Engine/Content/Content.cpp:110-125]().
*   **AudioSource & AudioClip**: Sounds are emitted by `AudioSource` actors [Source/Engine/Audio/AudioSource.h:15-17](), which reference `AudioClip` assets [Source/Engine/Audio/AudioSource.h:77-78](). Sources handle spatial parameters like attenuation, doppler factor, and panning [Source/Engine/Audio/AudioSource.cpp:80-117]().
*   **Backends**: The engine abstracts hardware interaction via `AudioBackend`. Implementations include `AudioBackendOAL` (OpenAL) [Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp:76-81]() and `AudioBackendXAudio2` [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp:150-160]().

For details, see [Audio System](#12.1).

## UI System
Flax features a robust UI system built on a hierarchy of controls. It supports both screen-space HUDs and world-space "diegetic" interfaces.

*   **UICanvas**: The `UICanvas` actor acts as the root for UI rendering [Source/Engine/UI/UICanvas.cs:111-115](). It supports multiple `CanvasRenderMode` types such as `ScreenSpace`, `CameraSpace`, and `WorldSpace` [Source/Engine/UI/UICanvas.cs:15-41](). Rendering is handled via `CanvasRenderer` which integrates with the `PostProcessEffect` pipeline [Source/Engine/UI/UICanvas.cs:48-49]().
*   **UIControl**: This actor links the scene graph to the GUI system by hosting a `Control` [Source/Engine/UI/UIControl.cs:20-24](). It manages the lifecycle and transformation synchronization between the actor and the underlying GUI element [Source/Engine/UI/UIControl.cs:30-70]().
*   **GUI Hierarchy**: All UI elements derive from `Control` or `ContainerControl`. The system uses `Render2D` for efficient drawing of fonts, sprites, and shapes [Source/Engine/UI/UICanvas.cs:100-104]().

For details, see [UI System](#12.2).

## Particle System
The particle system allows for high-performance visual effects through both CPU and GPU evaluation paths.

*   **ParticleEffect**: The actor responsible for spawning and managing particle instances in the scene.
*   **ParticleEmitter**: An asset containing the graph-based logic for particle behavior, edited via the `ParticleEmitterSurface` editor.
*   **Evaluation**: Supports GPU particles with sorting and efficient simulation on the graphics card.

For details, see [Particle System](#12.3).

## Terrain, Navigation, and AI
These systems provide the environment and logic for interactive entities.

*   **Terrain**: Managed via `TerrainPatch` and `TerrainChunk` entities using heightfields for efficient landscape rendering and physics.
*   **Navigation**: Integrates Recast & Detour for `NavMesh` generation and `NavCrowd` pathfinding. The `NavMeshBuilder` handles asynchronous mesh baking.
*   **AI**: Provides a `BehaviorTree` system where `BehaviorKnowledge` stores state and `BehaviorTreeNodes` execute logic via a visual graph.

For details, see [Terrain, Navigation, and AI](#12.4).

## Content Streaming and Asset Pipeline
This system ensures that large assets like textures and models are loaded efficiently without stalling the main thread.

*   **Content System**: The `Content` class is a static utility for loading and managing assets [Source/Engine/Content/Content.h:37-40](). It provides methods for asynchronous loading (`LoadAsync`) [Source/Engine/Content/Content.h:158-170]() and retrieving asset information (`GetAssetInfo`) [Source/Engine/Content/Content.h:64-75]().
*   **Asset Types**: Assets are broadly categorized into `BinaryAsset` [Source/Engine/Content/BinaryAsset.h:20-22]() and `JsonAsset` [Source/Engine/Content/JsonAsset.h:20-22](). `BinaryAsset`s store raw binary data, while `JsonAsset`s store data in JSON format.
*   **Streaming**: The engine implements `StreamableResource` for assets that support level-of-detail changes at runtime [Source/Engine/Audio/AudioClip.h:105-108](). `AudioClip` uses this to stream long music tracks in chunks from disk [Source/Engine/Audio/AudioClip.cpp:21-38]().
*   **Asset Pipeline**: The `ContentService` [Source/Engine/Content/Content.cpp:110-125]() manages the asset cache (`AssetsCache`) [Source/Engine/Content/Content.cpp:77-77]() and loading threads [Source/Engine/Content/Content.cpp:141-160](). It handles asset lifecycle, including unloading assets when their reference count drops to zero [Source/Engine/Content/Content.cpp:208-219]().
*   **Importing**: Tools like `ModelTool` and `TextureTool` handle the transformation of raw files (e.g., FBX, PNG) into engine-ready formats.

For details, see [Content Streaming and Asset Pipeline](#12.5).

## Localization and Serialization
Tools for globalizing games and persisting data structures.

*   **Localization**: Uses `LocalizedStringTable` to map keys to culture-specific strings. The `Localization` system handles runtime culture switching and string lookups.
*   **Serialization**: The engine uses a unified JSON serialization pipeline based on `Newtonsoft.Json` (C#) and `rapidjson` (C++) [Source/Engine/Content/JsonAsset.cpp:74-83](). Objects implement the `ISerializable` interface to handle custom data persistence [Source/Engine/Content/Content.cpp:57-65]().

For details, see [Localization and Serialization](#12.6).

### System Interaction Diagram

The following diagram demonstrates how a typical supplementary system (Audio) interacts with the core Content and Scene systems during playback.

```mermaid
sequenceDiagram
    participant S as "Scene (Level)"
    participant A as "AudioSource (Actor)"
    participant C as "Content (Streaming)"
    participant B as "AudioBackend (OAL/XA2)"

    S->>A: "BeginPlay()"
    A->>C: "RequestStreamingUpdate()"
    Note over C: "Load AudioClip Chunks via StreamingTask"
    C-->>A: "RequestStreamingBuffersUpdate()"
    A->>B: "Source::Add(ClipInfo)"
    A->>B: "Source::Play(SourceID)"
    B-->>A: "OnBufferEnd() callback"
```
Sources: [Source/Engine/Audio/AudioSource.cpp:119-141](), [Source/Engine/Audio/AudioClip.cpp:73-82](), [Source/Engine/Audio/AudioClip.cpp:21-38]()

---
**Sources:**
* [Source/Engine/Audio/Audio.h:39-45]()
* [Source/Engine/Content/Content.cpp:110-125]()
* [Source/Engine/Audio/AudioSource.h:15-17]()
* [Source/Engine/Audio/AudioSource.h:77-78]()
* [Source/Engine/Audio/AudioSource.cpp:80-117]()
* [Source/Engine/Audio/AudioClip.cpp:21-38]()
* [Source/Engine/Audio/AudioBackend.h:1-20]()
* [Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp:76-81]()
* [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp:150-160]()
* [Source/Engine/UI/UICanvas.cs:15-41]()
* [Source/Engine/UI/UICanvas.cs:48-49]()
* [Source/Engine/UI/UIControl.cs:20-24]()
* [Source/Engine/UI/UIControl.cs:30-70]()
* [Source/Engine/UI/UICanvas.cs:100-104]()
* [Source/Engine/Content/Content.h:37-40]()
* [Source/Engine/Content/Content.h:64-75]()
* [Source/Engine/Content/Content.h:158-170]()
* [Source/Engine/Content/Content.cpp:77-77]()
* [Source/Engine/Content/Content.cpp:141-160]()
* [Source/Engine/Content/Content.cpp:208-219]()
* [Source/Engine/Content/BinaryAsset.h:20-22]()
* [Source/Engine/Content/JsonAsset.h:20-22]()
* [Source/Engine/Audio/AudioClip.h:105-108]()
* [Source/Engine/Content/JsonAsset.cpp:74-83]()
* [Source/Engine/Content/Content.cpp:57-65]()
* [Source/Engine/Audio/AudioSource.cpp:119-141]()
* [Source/Engine/Audio/AudioClip.cpp:73-82]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/Import/AudioImportSettings.cs
- Source/Editor/Content/Import/TextureImportEntry.cs
- Source/Editor/CustomEditors/CustomEditorsUtil.cs
- Source/Editor/GUI/ToolStrip.cs
- Source/Editor/Options/OptionsModule.cs
- Source/Editor/Windows/ToolboxWindow.cs
- Source/Engine/Animations/AnimationGraph.cs
- Source/Engine/Audio/Audio.cpp
- Source/Engine/Audio/Audio.h
- Source/Engine/Audio/AudioBackend.h
- Source/Engine/Audio/AudioClip.cpp
- Source/Engine/Audio/AudioClip.h
- Source/Engine/Audio/AudioSource.cpp
- Source/Engine/Audio/AudioSource.h
- Source/Engine/Audio/None/AudioBackendNone.cpp
- Source/Engine/Audio/None/AudioBackendNone.h
- Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp
- Source/Engine/Audio/OpenAL/AudioBackendOAL.h
- Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp
- Source/Engine/Audio/XAudio2/AudioBackendXAudio2.h
- Source/Engine/ContentImporters/ImportAudio.cpp
- Source/Engine/ContentImporters/ImportAudio.h
- Source/Engine/Core/Config/LayersAndTagsSettings.cs
- Source/Engine/Engine/DebugLogHandler.cs
- Source/Engine/Scripting/Scripting.cs
- Source/Engine/Tools/AudioTool/AudioTool.cpp
- Source/Engine/Tools/AudioTool/AudioTool.h
- Source/Engine/Tools/AudioTool/OggVorbisDecoder.cpp
- Source/Engine/Tools/AudioTool/OggVorbisDecoder.h
- Source/Engine/UI/GUI/Style.cs

</details>



The Audio System in Flax Engine is responsible for managing audio playback, spatialization, and asset streaming. It utilizes a backend-agnostic architecture, allowing the engine to support multiple audio APIs such as **OpenAL** and **XAudio2** while providing a unified high-level interface for gameplay scripting and scene management.

## System Architecture

The architecture is divided into three layers:
1.  **Actor/Asset Layer**: High-level entities like `AudioSource` and `AudioClip`.
2.  **Service Layer**: The `Audio` service and `AudioBackend` abstraction that bridge high-level requests to the hardware.
3.  **Implementation Layer**: Platform-specific backends (e.g., `AudioBackendOAL`, `AudioBackendXAudio2`).

### System Overview Diagram
This diagram illustrates the relationship between scene entities and the underlying backend implementation.

```mermaid
graph TD
    subgraph "Scene & Content Space"
        ["AudioSource (Actor)"] -- "references" --> ["AudioClip (Asset)"]
        ["AudioListener (Actor)"]
    end

    subgraph "Engine Service Space"
        ["AudioService"] -- "manages" --> ["AudioBackend (Interface)"]
        ["AudioSource"] -- "calls" --> ["AudioBackend::Source"]
    end

    subgraph "Code Entity Space"
        ["AudioBackend"] --> ["AudioBackendOAL"]
        ["AudioBackend"] --> ["AudioBackendXAudio2"]
        ["AudioBackend"] --> ["AudioBackendNone"]
    end

    ["AudioBackendOAL"] -- "interacts" --> ["OpenAL Soft"]
    ["AudioBackendXAudio2"] -- "interacts" --> ["XAudio2 API"]
```
Sources: [Source/Engine/Audio/Audio.cpp:16-32](), [Source/Engine/Audio/AudioBackend.h:12-25]()

## Audio Service

The `AudioService` is an `EngineService` that manages the lifecycle of the audio system. It initializes the appropriate `AudioBackend` based on the platform and configuration, updates the master volume, and handles engine-level events like focus loss (muting) and pausing.

### Key Responsibilities
*   **Initialization**: Selects and initializes a backend (e.g., `AudioBackendOAL` for OpenAL) during engine startup [Source/Engine/Audio/Audio.cpp:217-241]().
*   **Volume Management**: Synchronizes the global master volume with the backend, including muting when the application loses focus [Source/Engine/Audio/Audio.cpp:77-85]() and applying settings from `AudioSettings` [Source/Engine/Audio/Audio.cpp:87-95]().
*   **Device Management**: Tracks available `AudioDevice` objects and handles active device switching [Source/Engine/Audio/Audio.cpp:98-153]().

Sources: [Source/Engine/Audio/Audio.cpp:59-71](), [Source/Engine/Audio/Audio.cpp:77-85](), [Source/Engine/Audio/Audio.cpp:87-95](), [Source/Engine/Audio/Audio.cpp:98-153]()

## AudioSource Actor

`AudioSource` is the primary actor used to emit sound within a scene. It can play audio in 2D (normal) or 3D (spatial) modes.

### Implementation Details
*   **State Management**: Tracks playback state using the `AudioSource::States` enum (Playing, Paused, Stopped) [Source/Engine/Audio/AudioSource.h:26-42]().
*   **Backend Interaction**: When `Play()` is called, the actor requests a `SourceID` from `AudioBackend::Source::Add` and submits the initial buffer [Source/Engine/Audio/AudioSource.cpp:136-140]().
*   **Spatialization**: Updates the backend with position, orientation, and velocity to calculate attenuation and Doppler effects [Source/Engine/Audio/AudioSource.cpp:87-122]().

### Data Flow: Playback Request
The following diagram shows the sequence when `AudioSource::Play()` is invoked.

```mermaid
sequenceDiagram
    participant S as "AudioSource"
    participant C as "AudioClip"
    participant B as "AudioBackend::Source"
    
    S->>C: "WaitForLoaded()"
    C-->>S: "Loaded"
    S->>B: "Add(ClipInfo, Transform, Volume, etc.)"
    B-->>S: "return SourceID"
    alt "is Streaming"
        S->>C: "RequestStreamingUpdate()"
    else "is Not Streaming"
        S->>B: "SetNonStreamingBuffer(SourceID, Buffers[0])"
    end
    S->>B: "Play(SourceID)"
```
Sources: [Source/Engine/Audio/AudioSource.cpp:124-178](), [Source/Engine/Audio/AudioSource.h:15-17]()

## AudioClip Asset

`AudioClip` stores audio data in compressed (Vorbis) or uncompressed (Raw PCM) formats. It supports streaming, allowing large files to be loaded in chunks.

### Streaming Mechanism
*   **StreamingTask**: A `ThreadPoolTask` responsible for loading audio chunks from disk into backend buffers [Source/Engine/Audio/AudioClip.cpp:21-41]().
*   **Buffer Management**: Uses an internal array of `uint32 Buffers` which store backend-specific buffer IDs [Source/Engine/Audio/AudioClip.h:81]().
*   **Decompression**: Handles Vorbis decoding via `OggVorbisDecoder` when raw data is requested [Source/Engine/Audio/AudioClip.cpp:225-240]().

Sources: [Source/Engine/Audio/AudioClip.cpp:103-112](), [Source/Engine/Audio/AudioClip.h:18-36]()

## Audio Backends

The `AudioBackend` is a pure virtual interface defining how the engine communicates with audio hardware.

| Feature | OpenAL (`AudioBackendOAL`) | XAudio2 (`AudioBackendXAudio2`) |
| :--- | :--- | :--- |
| **Library** | OpenAL Soft [Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp:24-26]() | xaudio2.h [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp:22]() |
| **Spatialization** | Native `AL_POSITION`/`AL_VELOCITY` [Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp:151-158]() | Manual matrix calculation in `AudioBackendTools` [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp:82-93]() |
| **Buffering** | `alGenBuffers` / `alBufferData` [Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp:463-475]() | `SubmitSourceBuffer` [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp:174-192]() |
| **HRTF Support** | Via `ALC_HRTF_SOFT` [Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp:184-190]() | Currently not implemented in source [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp:229-232]() |

### Implementation Mapping Diagram

```mermaid
classDiagram
    class AudioBackend {
        <<interface>>
        +Source_Add()
        +Source_Play()
        +Buffer_Write()
    }
    class AudioBackendOAL {
        -ALCdevice* "Device"
        -ALCcontext* "Context"
        +Source_Play(uint32 sourceID)
    }
    class AudioBackendXAudio2 {
        -IXAudio2* "Instance"
        -IXAudio2MasteringVoice* "MasteringVoice"
        +Source_Play(uint32 sourceID)
    }
    AudioBackend <|-- AudioBackendOAL
    AudioBackend <|-- AudioBackendXAudio2
```
Sources: [Source/Engine/Audio/AudioBackend.h:31-71](), [Source/Engine/Audio/OpenAL/AudioBackendOAL.h:12-50](), [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.h:12-50]()

### OpenAL Implementation (`AudioBackendOAL`)
OpenAL handles spatialization internally. The backend maps Flax's coordinate system (Left-Handed) to OpenAL's Right-Handed system using the `FLAX_POS_TO_OAL` macro [Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp:33](). It manages a `Dictionary<uint32, SourceData> SourcesData` to track metadata for active voices [Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp:85]().

### XAudio2 Implementation (`AudioBackendXAudio2`)
XAudio2 uses a "voice" architecture. `IXAudio2SourceVoice` objects are created for each playing sound [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp:84](). It uses a `VoiceCallback` (inheriting from `IXAudio2VoiceCallback`) to track buffer processing and notify the engine when streaming buffers are finished via `OnBufferEnd` [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp:44-80](), [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp:194-199]().

Sources: [Source/Engine/Audio/OpenAL/AudioBackendOAL.cpp:75-101](), [Source/Engine/Audio/XAudio2/AudioBackendXAudio2.cpp:38-126]()

## Audio Import Tooling

The engine provides tools for importing audio files into `AudioClip` assets. This process involves converting various audio formats into a format suitable for the engine's audio backend.

### AudioTool
The `AudioTool` class provides static methods for audio data manipulation, such as converting between different bit depths and decoding compressed formats like Ogg Vorbis.
*   `AudioTool::ConvertToFloat`: Converts raw audio data to a float array [Source/Engine/Tools/AudioTool/AudioTool.cpp:100-105]().
*   `AudioTool::DecodeOggVorbis`: Decodes Ogg Vorbis compressed data into raw PCM [Source/Engine/Tools/AudioTool/OggVorbisDecoder.cpp:10-12]().

### Import Process
When an audio file is imported, the `ImportAudio` class handles the conversion and asset creation.
1.  **File Reading**: The audio file is read from disk.
2.  **Decoding**: If the file is compressed (e.g., Ogg Vorbis), it's decoded into raw PCM data using `OggVorbisDecoder` [Source/Engine/ContentImporters/ImportAudio.cpp:100-102]().
3.  **Asset Creation**: A new `AudioClip` asset is created, and its `AudioHeader` and audio data chunks are written [Source/Engine/ContentImporters/ImportAudio.cpp:120-125]().
4.  **Streaming Chunks**: The audio data is split into chunks for streaming if the `AudioClip` is configured to be streamable [Source/Engine/ContentImporters/ImportAudio.cpp:130-135]().

### Editor Integration
The editor provides an `AudioImportSettings` class to configure import options, such as whether to stream the audio or force mono conversion. This is exposed in the editor's import dialogs.

```mermaid
graph TD
    A[Audio File (e.g., .ogg, .wav)] --> B{ImportAudio::Import}
    B --> C{OggVorbisDecoder::DecodeOggVorbis}
    C --> D{AudioTool::ConvertToFloat (if needed)}
    D --> E[AudioClip Asset]
    E --> F[AudioClip::AudioHeader]
    E --> G[AudioClip::Buffers (chunks)]
    subgraph Editor
        H[AudioImportSettings] --> B
    end
```
Sources: [Source/Engine/ContentImporters/ImportAudio.cpp:100-102](), [Source/Engine/ContentImporters/ImportAudio.cpp:120-125](), [Source/Engine/ContentImporters/ImportAudio.cpp:130-135](), [Source/Engine/Tools/AudioTool/AudioTool.cpp:100-105](), [Source/Engine/Tools/AudioTool/OggVorbisDecoder.cpp:10-12](), [Source/Editor/Content/Import/AudioImportSettings.cs:12-20]()

---

# Page: UI System

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/Dedicated/UIControlEditor.cs
- Source/Editor/CustomEditors/Editors/InputEditor.cs
- Source/Editor/CustomEditors/Editors/StringEditor.cs
- Source/Editor/GUI/ContextMenu/ContextMenuBase.cs
- Source/Editor/GUI/Dialogs/Dialog.cs
- Source/Editor/GUI/Docking/DockPanel.cs
- Source/Editor/GUI/Input/SliderControl.cs
- Source/Editor/GUI/Input/ValueBox.cs
- Source/Editor/Surface/Elements/BoxValue.cs
- Source/Editor/Utilities/MemberComparison.cs
- Source/Editor/Viewport/Previews/PrefabPreview.cs
- Source/Editor/Windows/AboutDialog.cs
- Source/Editor/Windows/EditorOptionsWindow.cs
- Source/Engine/Core/Math/Color.cpp
- Source/Engine/Core/Math/Color.cs
- Source/Engine/Core/Math/Color.h
- Source/Engine/Core/Math/Color32.h
- Source/Engine/Core/Math/Half.cpp
- Source/Engine/Core/Math/Half.h
- Source/Engine/Core/Math/Matrix2x2.cs
- Source/Engine/Platform/Window.cs
- Source/Engine/Render2D/FontReference.cs
- Source/Engine/Scripting/Attributes/Editor/HeaderAttribute.cs
- Source/Engine/Scripting/Attributes/Editor/VisibleIfAttribute.cs
- Source/Engine/Scripting/Attributes/Editor/WatermarkAttribute.cs
- Source/Engine/Serialization/JsonWriters.h
- Source/Engine/Tests/TestColor.cs
- Source/Engine/UI/GUI/CanvasContainer.cs
- Source/Engine/UI/GUI/CanvasRootControl.cs
- Source/Engine/UI/GUI/CanvasScaler.cs
- Source/Engine/UI/GUI/Common/Border.cs
- Source/Engine/UI/GUI/Common/Button.cs
- Source/Engine/UI/GUI/Common/CheckBox.cs
- Source/Engine/UI/GUI/Common/Dropdown.cs
- Source/Engine/UI/GUI/Common/Image.cs
- Source/Engine/UI/GUI/Common/Label.cs
- Source/Engine/UI/GUI/Common/ProgressBar.cs
- Source/Engine/UI/GUI/Common/RenderToTextureControl.cs
- Source/Engine/UI/GUI/Common/RichTextBox.Parsing.cs
- Source/Engine/UI/GUI/Common/RichTextBox.Tags.cs
- Source/Engine/UI/GUI/Common/RichTextBox.cs
- Source/Engine/UI/GUI/Common/RichTextBoxBase.cs
- Source/Engine/UI/GUI/Common/Slider.cs
- Source/Engine/UI/GUI/Common/Spacer.cs
- Source/Engine/UI/GUI/Common/TextBox.cs
- Source/Engine/UI/GUI/Common/TextBoxBase.cs
- Source/Engine/UI/GUI/ContainerControl.cs
- Source/Engine/UI/GUI/Control.Bounds.cs
- Source/Engine/UI/GUI/Control.cs
- Source/Engine/UI/GUI/Panels/AlphaPanel.cs
- Source/Engine/UI/GUI/Panels/BlurPanel.cs
- Source/Engine/UI/GUI/Panels/SplitPanel.cs
- Source/Engine/UI/GUI/RootControl.cs
- Source/Engine/UI/GUI/TextBlock.cs
- Source/Engine/UI/GUI/TextBlockStyle.cs
- Source/Engine/UI/GUI/Tooltip.cs
- Source/Engine/UI/GUI/WindowRootControl.cs
- Source/Engine/UI/UICanvas.cpp
- Source/Engine/UI/UICanvas.cs
- Source/Engine/UI/UICanvas.h
- Source/Engine/UI/UIControl.cpp
- Source/Engine/UI/UIControl.cs
- Source/Engine/UI/UIControl.h
- Source/Engine/Utilities/StringUtils.cs

</details>



The Flax Engine UI system is a hierarchical framework designed for both in-game user interfaces and complex editor tooling. It is built upon a flexible 2D transformation model (anchors and pivots) and integrates with the rendering pipeline through dedicated canvas actors.

## UI Hierarchy and Core Classes

The UI system follows a strict parent-child hierarchy. Every UI element is a `Control`, and elements that can contain other controls are `ContainerControl`s.

### Control Architecture
The `Control` class is the base for all GUI elements. It handles transformation, input events (mouse, keyboard, touch), and visibility state.

*   **Transform Model**: Uses `AnchorMin`, `AnchorMax`, and `Offsets` to define position and size relative to the parent. This allows for responsive layouts (e.g., stretching or pinning to corners) [Source/Engine/UI/GUI/Control.cs:70-73]().
*   **Pivot**: The `Pivot` point (normalized 0-1) defines the center of rotation and scaling for the control [Source/Engine/UI/GUI/Control.cs:75]().
*   **Input Flow**: Events like `OnMouseDown`, `OnKeyDown`, and `OnTouchDown` are propagated through the hierarchy. Controls can "consume" these events to prevent further propagation [Source/Engine/UI/GUI/Control.cs:54-66]().

### ContainerControl
A `ContainerControl` manages a list of child controls and handles their layout and drawing.
*   **Children Management**: Maintains an ordered list of children. Drawing occurs in the order of the list (back-to-front) [Source/Engine/UI/GUI/ContainerControl.cs:12-15]().
*   **Clipping**: Containers can clip their children to their own bounds.

### Natural Language to Code Entity Mapping: Core Hierarchy
```mermaid
graph TD
    subgraph "Logic & Hierarchy"
        C["Control (Base)"] --> CC["ContainerControl"]
        CC --> P["Panel / ScrollPanel"]
        CC --> W["Common Widgets (Button, Label, TextBox)"]
    end

    subgraph "Engine Integration"
        UA["UIControl (Actor)"] -- "wraps" --> C
        UC["UICanvas (Actor)"] -- "holds" --> CRC["CanvasRootControl"]
    end

    C -- "defined in" --> F1["Source/Engine/UI/GUI/Control.cs"]
    CC -- "defined in" --> F2["Source/Engine/UI/GUI/ContainerControl.cs"]
    UA -- "defined in" --> F3["Source/Engine/UI/UIControl.cs"]
    UC -- "defined in" --> F4["Source/Engine/UI/UICanvas.cs"]
    CRC -- "defined in" --> F5["Source/Engine/UI/GUI/CanvasRootControl.cs"]
```
Sources: [Source/Engine/UI/GUI/Control.cs:9-12](), [Source/Engine/UI/GUI/ContainerControl.cs:12-15](), [Source/Engine/UI/UIControl.cs:12-15](), [Source/Engine/UI/UICanvas.cs:111-115](), [Source/Engine/UI/GUI/CanvasRootControl.cs:12-15]().

---

## Canvas System

The `UICanvas` is a Scene Actor that acts as the entry point for rendering a UI hierarchy into the game world or screen space.

### Render Modes
The `CanvasRenderMode` determines how the UI is projected [Source/Engine/UI/UICanvas.cs:15-41]():
| Mode | Description |
| :--- | :--- |
| `ScreenSpace` | UI is rendered on top of the screen (Overlay). |
| `CameraSpace` | UI is placed at a fixed distance in front of a specific camera. |
| `WorldSpace` | UI exists as a 3D object in the scene (Diegetic UI). |
| `WorldSpaceFaceCamera` | UI exists as a 3D object in the scene and always faces the camera. |
| `GPUTexture` | UI is rendered into a specific texture for use in materials. |

### Implementation Details
*   **CanvasRootControl**: Each `UICanvas` owns a `CanvasRootControl`, which serves as the top-level container for all UI elements in that canvas [Source/Engine/UI/UICanvas.cs:114]().
*   **CanvasRenderer**: A `PostProcessEffect` used specifically for `CameraSpace` and `WorldSpace` rendering to inject UI into the rendering pipeline at the correct stage [Source/Engine/UI/UICanvas.cs:48-109]().
*   **Matrix Calculation**: For world-space UI, `GetWorldMatrix` calculates the transformation relative to the camera view and origin [Source/Engine/UI/UICanvas.cs:89-94]().

### UI Actor Bridge
The `UIControl` actor is a bridge between the Scene Graph and the GUI system. It allows developers to place UI `Control` objects directly into the scene hierarchy as actors. The `UIControl.Control` property holds the actual GUI instance [Source/Engine/UI/UIControl.cs:12-15]().

Sources: [Source/Engine/UI/UICanvas.cs:15-41](), [Source/Engine/UI/UICanvas.cs:114](), [Source/Engine/UI/UICanvas.cs:48-109](), [Source/Engine/UI/UICanvas.cs:89-94](), [Source/Engine/UI/UIControl.cs:12-15]().

---

## Common Widgets

Flax provides a suite of standard UI widgets for common tasks.

### Text Components
*   **TextBoxBase**: The foundation for user input. Handles caret movement, text selection, and character filtering [Source/Engine/UI/GUI/Common/TextBoxBase.cs:17-178]().
*   **TextBox**: A standard single-line or multi-line input field supporting watermark text and obfuscation (passwords) [Source/Engine/UI/GUI/Common/TextBox.cs:9-40]().
*   **RichTextBoxBase**: Base class for rich text boxes, supporting highly formatted and stylized text through `TextBlock`s [Source/Engine/UI/GUI/Common/RichTextBoxBase.cs:12-15]().
*   **RichTextBox**: An implementation of `RichTextBoxBase` that can parse and display rich text [Source/Engine/UI/GUI/Common/RichTextBox.cs:9-12]().
*   **Label**: Displays static or localized text [Source/Engine/UI/GUI/Common/Label.cs:12-15]().

### Interactive Components
*   **Button**: Clickable control with states (Normal, Hovered, Pressed) [Source/Engine/UI/GUI/Common/Button.cs:13-15]().
*   **Dropdown**: A selection menu that spawns a popup to show options [Source/Engine/UI/GUI/Common/Dropdown.cs:13-15]().
*   **Tooltip**: A specialized popup window that appears when hovering over controls, managed via `OnMouseEnterControl` and `OnMouseOverControl` [Source/Engine/UI/GUI/Tooltip.cs:12-182]().
*   **Slider**: A control for selecting a value from a range by dragging a handle [Source/Engine/UI/GUI/Common/Slider.cs:12-15]().
*   **ValueBox**: A specialized `TextBox` for numerical input, often combined with a slider for value manipulation [Source/Editor/GUI/Input/ValueBox.cs:12-15]().
*   **CheckBox**: A control that allows users to select or deselect an option [Source/Engine/UI/GUI/Common/CheckBox.cs:12-15]().
*   **ProgressBar**: Displays the progress of an operation [Source/Engine/UI/GUI/Common/ProgressBar.cs:12-15]().

Sources: [Source/Engine/UI/GUI/Common/TextBoxBase.cs:17-178](), [Source/Engine/UI/GUI/Common/TextBox.cs:9-40](), [Source/Engine/UI/GUI/Common/RichTextBoxBase.cs:12-15](), [Source/Engine/UI/GUI/Common/RichTextBox.cs:9-12](), [Source/Engine/UI/GUI/Common/Label.cs:12-15](), [Source/Engine/UI/GUI/Common/Button.cs:13-15](), [Source/Engine/UI/GUI/Common/Dropdown.cs:13-15](), [Source/Engine/UI/GUI/Tooltip.cs:12-182](), [Source/Engine/UI/GUI/Common/Slider.cs:12-15](), [Source/Editor/GUI/Input/ValueBox.cs:12-15](), [Source/Engine/UI/GUI/Common/CheckBox.cs:12-15](), [Source/Engine/UI/GUI/Common/ProgressBar.cs:12-15]().

---

## Editor Docking and Window System

The Flax Editor UI is built using the same GUI system but utilizes a specialized docking framework managed by `WindowsModule`.

### Window Management
The `WindowsModule` tracks all editor windows (e.g., `SceneTreeWindow`, `PropertiesWindow`, `OutputLogWindow`) and manages their layout persistence and restoration [Source/Editor/Modules/WindowsModule.cs:24-146]().

### Docking Architecture
*   **DockPanel**: A container that can hold multiple `DockWindow`s as tabs or split them into regions [Source/Editor/GUI/Docking/DockPanel.cs:14-16]().
*   **DockWindow**: The base class for any tabbed editor window [Source/Editor/GUI/Docking/DockWindow.cs:13-15]().
*   **FloatWindowDockPanel**: A specialized panel used when a window is undocked into its own native OS window [Source/Editor/GUI/Docking/FloatWindowDockPanel.cs:12-15]().
*   **DockState**: Defines the docking position (Float, DockFill, Left, Right, Top, Bottom) [Source/Editor/Options/InterfaceOptions.cs:46-77]().

### Natural Language to Code Entity Mapping: Editor Docking
```mermaid
graph LR
    subgraph "Native Layer"
        NW["FlaxEngine.Window"]
    end

    subgraph "Editor UI Layer"
        WRC["WindowRootControl"] -- "attached to" --> NW
        WRC --> DP["DockPanel"]
        DP --> DW["DockWindow (Tabs)"]
        DP --> FWDP["FloatWindowDockPanel"]
    end

    DP -- "uses" --> DS["DockState Enum"]
    FWDP -- "creates" --> NW
    
    NW -- "defined in" --> F1["Source/Engine/UI/GUI/WindowRootControl.cs"]
    DP -- "defined in" --> F2["Source/Editor/GUI/Docking/DockPanel.cs"]
    DW -- "defined in" --> F3["Source/Editor/GUI/Docking/DockWindow.cs"]
    DS -- "defined in" --> F4["Source/Editor/Options/InterfaceOptions.cs"]
```
Sources: [Source/Editor/GUI/Docking/DockPanel.cs:14-16](), [Source/Editor/GUI/Docking/DockWindow.cs:13-15](), [Source/Editor/Options/InterfaceOptions.cs:46-77](), [Source/Engine/UI/GUI/WindowRootControl.cs:13-15]().

---

## Layout and Data Flow

### Anchors and Presets
Controls use `AnchorPresets` to quickly configure `AnchorMin` and `AnchorMax`. These are mapped in `Control.AnchorPresetsData` to standard layouts like `TopLeft`, `MiddleCenter`, or `StretchAll` [Source/Engine/UI/GUI/Control.cs:27-50](). The `AnchorPresetsEditor` provides a visual editor for these presets [Source/Editor/CustomEditors/Dedicated/UIControlEditor.cs:21-22]().

### Rendering Flow
1.  **UICanvas.Render**: The `CanvasRenderer` (PostFx) triggers the UI draw call [Source/Engine/UI/UICanvas.cs:75-76]().
2.  **Render2D.CallDrawing**: The engine initiates 2D rendering using the calculated `viewProjectionMatrix` [Source/Engine/UI/UICanvas.cs:103]().
3.  **Recursive Draw**: The hierarchy is traversed, and each control's `Draw()` method is called to submit primitives to the GPU [Source/Engine/UI/GUI/Control.cs:11-12]().

### Interaction Flow
1.  **Input Dispatch**: Mouse or touch input is received by the `RootControl`.
2.  **Focus Management**: Controls can gain focus via `Focus()` or `OnGotFocus()`. The `TextBoxBase` uses focus to capture keyboard events [Source/Engine/UI/GUI/Common/TextBoxBase.cs:103-158]().
3.  **Event Bubbling**: If a control doesn't handle an event, it is passed up to the `Parent` until it reaches a `RootControl` [Source/Engine/UI/GUI/Control.cs:117-149]().

Sources: [Source/Engine/UI/UICanvas.cs:75-108](), [Source/Engine/UI/GUI/Control.cs:11-50](), [Source/Engine/UI/GUI/Common/TextBoxBase.cs:103-158](), [Source/Editor/Modules/WindowsModule.cs:24-146](), [Source/Editor/CustomEditors/Dedicated/UIControlEditor.cs:21-22]().

---

# Page: Particle System

# Particle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/MaterialTemplates/GPUParticles.shader
- Source/Editor/Surface/Archetypes/ParticleModules.cs
- Source/Editor/Surface/Archetypes/Particles.cs
- Source/Editor/Surface/ParticleEmitterSurface.cs
- Source/Editor/Surface/VisjectSurface.DragDrop.cs
- Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.ParticleModules.cpp
- Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.Particles.cpp
- Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.cpp
- Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.h
- Source/Engine/Particles/Graph/GPU/GPUParticles.cpp
- Source/Engine/Particles/Graph/GPU/GPUParticles.h
- Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.ParticleModules.cpp
- Source/Engine/Particles/Graph/ParticleEmitterGraph.h
- Source/Engine/Particles/ParticleEffect.cpp
- Source/Engine/Particles/ParticleEffect.h
- Source/Engine/Particles/Particles.cpp
- Source/Engine/Particles/Particles.h
- Source/Engine/Renderer/RenderList.cpp
- Source/Engine/Renderer/RenderList.h
- Source/Engine/Renderer/Renderer.cpp
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Particles.cpp
- Source/Engine/UI/SpriteRender.cpp
- Source/Engine/UI/SpriteRender.h
- Source/Engine/UI/TextRender.h
- Source/Engine/Utilities/Noise.cpp
- Source/Engine/Utilities/Noise.h
- Source/Engine/Utilities/PerlinNoise.cs

</details>



The particle system in Flax Engine is a robust, multi-threaded simulation framework capable of evaluating thousands of particles on the CPU or millions on the GPU. It utilizes a graph-based approach (Visject) to define particle behavior, spawning, and rendering.

## System Overview

The particle system is composed of several key components that bridge the gap between asset definition, scene representation, and hardware execution:

*   **ParticleEmitter**: A binary asset containing the graph that defines particle behavior [Source/Engine/Particles/ParticleEmitter.h:40-44]().
*   **ParticleSystem**: A container asset that can hold multiple emitters and their tracks [Source/Engine/Particles/ParticleSystem.h:118-121]().
*   **ParticleEffect**: The scene actor that instances a `ParticleSystem` and manages its simulation state [Source/Engine/Particles/ParticleEffect.h:121-123]().
*   **ParticleManager**: An engine service that handles the per-frame update and rendering dispatch for all active effects [Source/Engine/Particles/Particles.cpp:143-154]().

### Code Entity Map: Core Components

```mermaid
graph TD
    subgraph "Asset Space"
        PE["ParticleEmitter (Binary Asset)"]
        PS["ParticleSystem (Asset)"]
    end

    subgraph "Actor Space"
        PA["ParticleEffect (Actor)"]
    end

    subgraph "Simulation Space"
        PM["ParticleManager (EngineService)"]
        PEE["ParticleEmitterGraphCPUExecutor"]
        PEG["ParticleEmitterGPUGenerator"]
        GPUP["GPUParticles (GPU Simulation Logic)"]
    end

    PS -- "Contains" --> PE
    PA -- "Instances" --> PS
    PM -- "Updates via UpdateList" --> PA
    PA -- "Evaluates via" --> PEE
    PA -- "GPU Path" --> GPUP
    PE -- "Compiles via" --> PEG
```
**Sources:** [Source/Engine/Particles/ParticleEmitter.h:40-44](), [Source/Engine/Particles/ParticleEffect.h:121-123](), [Source/Engine/Particles/Particles.cpp:143-154](), [Source/Engine/Particles/Graph/GPU/GPUParticles.h:15-20]().

---

## Particle Emitter Graph

The logic for particles is defined using a Visject graph. This graph is categorized into primary contexts: **Spawn**, **Initialize**, **Update**, and **Render** [Source/Engine/Particles/Graph/ParticleEmitterGraph.h:64-70]().

### Evaluation Paths

The engine supports two primary simulation modes, selected based on capacity or user preference:

1.  **CPU Simulation**: Evaluated on the Task Graph system. Suitable for smaller particle counts or complex logic requiring CPU-side feedback [Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.cpp:146-156]().
2.  **GPU Simulation**: Compiled into HLSL compute shaders via `ParticleEmitterGPUGenerator`. Capable of simulating millions of particles using the GPU [Source/Engine/Particles/Graph/GPU/GPUParticles.cpp:39-55]().

| Feature | CPU Particles | GPU Particles |
| :--- | :--- | :--- |
| **Max Capacity** | Defined in Root Node [Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.cpp:29]() | Millions |
| **Execution** | `ParticleEmitterGraphCPUExecutor` | Compute Shader (HLSL) |
| **Sorting** | `Sorting::QuickSort` (CPU) [Source/Engine/Particles/Particles.cpp:215]() | Bitonic Sort (GPU) [Source/Engine/Particles/Particles.cpp:27]() |
| **Data Access** | Direct buffer access [Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.Particles.cpp:10]() | `GetParticleVec4` etc. in HLSL [Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.ParticleModules.cpp:6-7]() |

**Sources:** [Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.cpp:146-156](), [Source/Engine/Particles/Graph/GPU/GPUParticles.cpp:39-55](), [Source/Engine/Particles/Particles.cpp:182-205](), [Source/Engine/Particles/Graph/GPU/ParticleEmitterGraph.GPU.ParticleModules.cpp:6-7]().

---

## ParticleEffect Actor

The `ParticleEffect` actor is the primary interface for placing particles in a scene. It manages the lifecycle of the simulation and allows for parameter overrides.

### Key Functions
*   **`Sync()`**: Ensures the internal `ParticleSystemInstance` is up-to-date with the assigned asset [Source/Engine/Particles/ParticleEffect.cpp:484-510]().
*   **`Update()`**: Called by the `ParticleManager`. It calculates the delta time and adds the effect to the update list [Source/Engine/Particles/ParticleEffect.cpp:644-670]().
*   **`GetParameters()`**: Provides access to all public parameters defined in the underlying emitters for scripting [Source/Engine/Particles/ParticleEffect.cpp:125-153]().

### Parameter Management
Parameters are stored in the `ParticleSystemInstance` and can be overriden per actor instance via the `ParameterOverride` struct [Source/Engine/Particles/ParticleEffect.h:144-162](). Overrides are applied during `Sync()` to the instance data [Source/Engine/Particles/ParticleEffect.cpp:149]().

**Sources:** [Source/Engine/Particles/ParticleEffect.cpp:484-510](), [Source/Engine/Particles/ParticleEffect.cpp:644-670](), [Source/Engine/Particles/ParticleEffect.cpp:125-153](), [Source/Engine/Particles/ParticleEffect.h:144-162](), [Source/Engine/Particles/ParticleEffect.cpp:149]().

---

## CPU Evaluation Pipeline

The `ParticleEmitterGraphCPUExecutor` handles the logic for CPU-simulated particles. It uses a `ThreadLocal` context to allow parallel evaluation across multiple CPU cores [Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.cpp:12-13]().

### Simulation Loop Logic
```mermaid
sequenceDiagram
    participant PM as ParticleManager
    participant PEE as ParticleEmitterGraphCPUExecutor
    participant PB as ParticleBuffer

    PM->>PEE: Init(emitter, effect, data, dt)
    PEE->>PEE: ProcessSpawnModule()
    Note right of PEE: Calculates spawn count (Rate/Burst/Periodic)
    PEE->>PB: Allocate particles in Buffer
    PEE->>PEE: ProcessModule(InitModules)
    Note right of PEE: Sets initial attributes via ACCESS_PARTICLE_ATTRIBUTE
    PEE->>PEE: ProcessModule(UpdateModules)
    Note right of PEE: Updates attributes (Euler integration, Ageing)
```
**Sources:** [Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.cpp:124-142](), [Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.ParticleModules.cpp:61-128](), [Source/Engine/Particles/Graph/CPU/ParticleEmitterGraph.CPU.Particles.cpp:10]().

---

## GPU Particles and Sorting

GPU particles are executed via compute shaders (`CS_Main`) [Source/Engine/Particles/Graph/GPU/GPUParticles.cpp:58](). The simulation involves updating particle state and optionally sorting for transparency.

### GPU Simulation (`GPUParticles::Sim`)
1.  **Constant Buffer Setup**: Binds `GPUParticlesData` containing View/Projection matrices, Time, and Effect transform [Source/Engine/Particles/Graph/GPU/GPUParticles.cpp:17-37]().
2.  **Parameter Binding**: Maps graph parameters to shader constants [Source/Engine/Particles/Graph/GPU/GPUParticles.cpp:192-201]().
3.  **Dispatch**: Executes the compute shader for all active and new particles [Source/Engine/Particles/Graph/GPU/GPUParticles.cpp:173-176]().

### GPU Sorting
If an emitter has `SortModules`, the system performs sorting:
1.  **Bitonic Sort**: Used for GPU particles to sort by depth relative to the camera [Source/Engine/Particles/Particles.cpp:27](). The `BitonicSort` class is a renderer pass that handles this operation [Source/Engine/Renderer/Renderer.cpp:97]().
2.  **Draw Dispatch**: For CPU particles using sorting, `buffer->AllocateSortBuffer()` is called before rendering [Source/Engine/Particles/Particles.cpp:202]().

**Sources:** [Source/Engine/Particles/Graph/GPU/GPUParticles.cpp:17-176](), [Source/Engine/Particles/Particles.cpp:182-205](), [Source/Engine/Renderer/Renderer.cpp:97]().

---

## Particle Emitter Surface (Editor)

The `ParticleEmitterSurface` is the visual editor for `ParticleEmitter` assets. It extends the `VisjectSurface` to provide a specialized UI for managing emitter modules.

### Modules Header
The editor uses a custom `ModulesHeader` control within the `ParticleEmitterNode` to organize modules into Spawn, Initialize, Update, and Render sections [Source/Editor/Surface/Archetypes/Particles.cs:64-82]().

*   **Add Module**: A context menu (`ItemsListContextMenu`) allows users to search and add specific modules to the selected context [Source/Editor/Surface/Archetypes/Particles.cs:113-131]().
*   **Module Coloring**: Different module types have distinct border colors (e.g., ForestGreen for Spawn, Violet for Update) [Source/Editor/Surface/Archetypes/ParticleModules.cs:50-56]().

### Attribute Mapping
Attributes in the graph (e.g., `Position`, `Velocity`, `Age`) are mapped to the `ParticleLayout`. The system automatically adds attributes to the layout as they are referenced by nodes in the graph via `USE_ATTRIBUTE` macros [Source/Engine/Particles/Graph/ParticleEmitterGraph.h:163-171]().

**Sources:** [Source/Editor/Surface/Archetypes/Particles.cs:58-62](), [Source/Editor/Surface/Archetypes/ParticleModules.cs:50-56](), [Source/Engine/Particles/Graph/ParticleEmitterGraph.h:163-171]().

---

# Page: Terrain, Navigation, and AI

# Terrain, Navigation, and AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/Dedicated/NavMeshBoundsVolumeEditor.cs
- Source/Editor/CustomEditors/Dedicated/TerrainEditor.cs
- Source/Editor/CustomEditors/Editors/BehaviorKnowledgeSelectorEditor.cs
- Source/Editor/SceneGraph/Actors/DirectionalLightNode.cs
- Source/Editor/SceneGraph/Actors/SpotLightNode.cs
- Source/Editor/Surface/Archetypes/BehaviorTree.cs
- Source/Editor/Tools/Terrain/EditTab.cs
- Source/Editor/Undo/Actions/TransformObjectsAction.cs
- Source/Editor/Windows/Assets/BehaviorTreeWindow.cs
- Source/Engine/AI/Behavior.cpp
- Source/Engine/AI/Behavior.h
- Source/Engine/AI/BehaviorKnowledge.cpp
- Source/Engine/AI/BehaviorKnowledge.h
- Source/Engine/AI/BehaviorKnowledgeSelector.cs
- Source/Engine/AI/BehaviorKnowledgeSelector.h
- Source/Engine/AI/BehaviorTree.cpp
- Source/Engine/AI/BehaviorTree.cs
- Source/Engine/AI/BehaviorTree.h
- Source/Engine/AI/BehaviorTreeNode.h
- Source/Engine/AI/BehaviorTreeNodes.cpp
- Source/Engine/AI/BehaviorTreeNodes.h
- Source/Engine/AI/BehaviorTypes.h
- Source/Engine/Content/Assets/SkeletonMask.cpp
- Source/Engine/Content/JsonAssetReference.cs
- Source/Engine/Content/JsonAssetReference.h
- Source/Engine/Debug/DebugDraw.cpp
- Source/Engine/Debug/DebugDraw.cs
- Source/Engine/Debug/DebugDraw.h
- Source/Engine/Graphics/DynamicBuffer.cpp
- Source/Engine/Graphics/DynamicBuffer.h
- Source/Engine/Level/DirectionalLight.cs
- Source/Engine/Level/Scene/SceneNavigation.h
- Source/Engine/Navigation/NavLink.cpp
- Source/Engine/Navigation/NavLink.h
- Source/Engine/Navigation/NavMesh.cpp
- Source/Engine/Navigation/NavMesh.h
- Source/Engine/Navigation/NavMeshBoundsVolume.cpp
- Source/Engine/Navigation/NavMeshBoundsVolume.h
- Source/Engine/Navigation/NavMeshBuilder.cpp
- Source/Engine/Navigation/NavMeshBuilder.h
- Source/Engine/Navigation/NavMeshRuntime.cpp
- Source/Engine/Navigation/NavMeshRuntime.h
- Source/Engine/Navigation/NavModifierVolume.cpp
- Source/Engine/Navigation/NavModifierVolume.h
- Source/Engine/Navigation/Navigation.cpp
- Source/Engine/Navigation/Navigation.h
- Source/Engine/Navigation/NavigationSettings.cs
- Source/Engine/Navigation/NavigationTypes.h
- Source/Engine/Renderer/Editor/LightmapUVsDensity.cpp
- Source/Engine/Renderer/Editor/VertexColors.cpp
- Source/Engine/ShadowsOfMordor/Builder.Jobs.cpp
- Source/Engine/Terrain/Terrain.cpp
- Source/Engine/Terrain/Terrain.h
- Source/Engine/Terrain/TerrainChunk.h
- Source/Engine/Terrain/TerrainPatch.cpp
- Source/Engine/Terrain/TerrainPatch.h
- Source/Engine/Tests/TestDebugCommands.cpp
- Source/Engine/Utilities/VariantUtils.cs

</details>



This page documents the Flax Engine systems responsible for environmental representation (Terrain), pathfinding (Navigation), and autonomous decision-making (Behavior Trees). These systems are tightly integrated: the Navigation system rasterizes Terrain and Static Models to generate NavMeshes, which are then utilized by Behavior Tree nodes for agent movement.

## Terrain System

The Terrain system manages large-scale outdoor environments using a tiled architecture. A `Terrain` actor serves as the root container, managing a collection of `TerrainPatch` objects. Each patch is further subdivided into `TerrainChunk` units for LOD management and rendering efficiency.

### Architecture and Data Flow

Terrain data is stored as heightfields (quantized 16-bit integers) and splatmaps (layer weights).
*   **Terrain**: The main actor managing global settings like `Material`, `LODBias`, and `PhysicalMaterials` [Source/Engine/Terrain/Terrain.h:44-102](). It also handles global raycasting and closest point queries across all its patches [Source/Engine/Terrain/Terrain.cpp:105-212]().
*   **TerrainPatch**: Represents a 4x4 grid of chunks. It manages the `Heightmap` and `Splatmap` textures and handles physics actor creation for its sector [Source/Engine/Terrain/TerrainPatch.cpp:64-109](). It also stores a reference to a `RawDataAsset` for its heightfield data [Source/Engine/Terrain/TerrainPatch.cpp:124-127]().
*   **TerrainChunk**: The smallest unit of rendering. It calculates its own bounds and handles draw calls using the terrain's material [Source/Engine/Terrain/TerrainChunk.h:18-25]().

### Terrain Physics and Collision

Flax uses a heightfield-based physics representation for terrain. Collision data is cooked into a `PhysicsHeightField` which is then assigned to a `PhysicsShape` on the `TerrainPatch` [Source/Engine/Terrain/TerrainPatch.cpp:641-680](). The `TerrainPatch::UpdateTransform` method ensures the physics actor's pose is updated with the terrain's transform [Source/Engine/Terrain/TerrainPatch.cpp:160-164]().

| Entity | Role |
| :--- | :--- |
| `Terrain` | Manages `_patches` array and handles raycasts across all patches [Source/Engine/Terrain/Terrain.cpp:105-152](). |
| `TerrainPatch` | Owns the `_physicsActor` and `_physicsShape` for its specific area [Source/Engine/Terrain/TerrainPatch.cpp:165-170](). It also manages `_physicsHeightField` [Source/Engine/Terrain/TerrainPatch.cpp:70-71](). |
| `TerrainCollisionDataHeader` | Versioned header for serialized heightfield data used in physics cooking [Source/Engine/Terrain/TerrainPatch.cpp:50-57](). |

```mermaid
graph TD
    subgraph "Scene Hierarchy"
        A["Terrain (Actor)"] --> B["TerrainPatch 0,0"]
        A --> C["TerrainPatch 0,1"]
    end
    
    subgraph "Data Storage"
        B --> D["Heightmap (GPUTexture)"]
        B --> E["Splatmaps (GPUTexture)"]
        B --> F["RawDataAsset (Heightfield Data)"]
    end
    
    subgraph "Physics Integration"
        F --> P["PhysicsHeightField (Native)"]
        P --> Q["PhysicsShape"]
        Q --> R["PhysicsActor"]
    end

    subgraph "Rendering"
        B --> G["TerrainChunk 0..15"]
        G --> H["Draw Call (LOD 0-7)"]
    end
```
**Sources:** [Source/Engine/Terrain/Terrain.h:44-82](), [Source/Engine/Terrain/TerrainPatch.cpp:64-109](), [Source/Engine/Terrain/Terrain.cpp:46-59](), [Source/Engine/Terrain/TerrainPatch.cpp:124-127]()

---

## Navigation System

The Navigation system provides pathfinding capabilities based on the Recast & Detour library. It transforms scene geometry (meshes, terrain) into a walkable `NavMesh`.

### NavMesh Generation

The `NavMeshBuilder` is responsible for the rasterization process. It collects geometry from the scene and uses Recast to generate tiles [Source/Engine/Navigation/NavMeshBuilder.cpp:94-156](). The `NavigationService` updates the `NavMeshBuilder` periodically [Source/Engine/Navigation/Navigation.cpp:170-173]().

1.  **Geometry Collection**: `NavSceneRasterizer` gathers triangles from `MeshCollider`, `BoxCollider`, `SphereCollider`, `CapsuleCollider`, `SplineCollider`, and `TerrainPatch` [Source/Engine/Navigation/NavMeshBuilder.cpp:250-320](). It also processes `NavLink` and `NavModifierVolume` actors [Source/Engine/Navigation/NavMeshBuilder.cpp:322-380]().
2.  **Rasterization**: Triangles are converted into a voxel heightfield using `rcRasterizeTriangle` [Source/Engine/Navigation/NavMeshBuilder.cpp:135-154]().
3.  **Tile Generation**: The heightfield is processed into walkable regions and finally into a `dtNavMesh` tile [Source/Engine/Navigation/NavMeshBuilder.cpp:550-600]().

### Pathfinding Runtime

`NavMeshRuntime` manages the live `dtNavMeshQuery` for querying the navigation data. It uses `dtAllocNavMeshQuery` for allocation [Source/Engine/Navigation/NavMeshRuntime.cpp:48-49]().
*   **FindPath**: Calculates a sequence of `Vector3` points between a start and end position using `dtNavMeshQuery::findPath` and `findStraightPath` [Source/Engine/Navigation/NavMeshRuntime.cpp:94-156]().
*   **FindDistanceToWall**: Uses `dtNavMeshQuery::findDistanceToWall` to detect nearby obstacles [Source/Engine/Navigation/NavMeshRuntime.cpp:64-92]().
*   **FindClosestPoint**: Projects a world position onto the nearest walkable polygon using `dtNavMeshQuery::findNearestPoly` [Source/Engine/Navigation/NavMeshRuntime.cpp:191-210]().
*   **NavAgentProperties**: Defines characteristics of an agent (radius, height, step height, slope angle) which influence navmesh generation and queries [Source/Engine/Navigation/Navigation.h:110-115]().
*   **NavAreaProperties**: Defines properties for different walkable areas (cost, ID, color) [Source/Engine/Navigation/Navigation.h:140-145](). These costs are used by `dtQueryFilter` [Source/Engine/Navigation/NavMeshRuntime.cpp:38-41]().

```mermaid
graph LR
    subgraph "Input Geometry"
        A["StaticModel"] --> D["NavMeshBuilder"]
        B["Terrain"] --> D
        C["NavModifierVolume"] --> D
        L["NavLink"] --> D
        M["NavMeshBoundsVolume"] --> D
    end
    
    subgraph "Recast Pipeline"
        D -- "Collect Geometry" --> E["NavSceneRasterizer"]
        E -- "Rasterize Triangles" --> F["rcRasterizeTriangle"]
        F -- "Build Heightfield" --> G["rcBuildHeightfield"]
        G -- "Build PolyMesh" --> H["rcBuildPolyMesh"]
        H -- "Build NavMesh Tile" --> I["dtNavMesh Tile"]
    end
    
    subgraph "Detour Runtime"
        I --> J["NavMeshRuntime"]
        J -- "Query Path" --> K["dtNavMeshQuery::findPath"]
        K --> N["Result Path (Vector3 Array)"]
        J -- "Query Wall" --> O["dtNavMeshQuery::findDistanceToWall"]
        J -- "Query Point" --> P["dtNavMeshQuery::findNearestPoly"]
    end
```
**Sources:** [Source/Engine/Navigation/NavMeshBuilder.cpp:108-161](), [Source/Engine/Navigation/NavMeshRuntime.cpp:44-57](), [Source/Engine/Navigation/Navigation.cpp:83-102](), [Source/Engine/Navigation/NavMeshBuilder.cpp:250-380](), [Source/Engine/Navigation/NavMeshRuntime.cpp:38-41](), [Source/Engine/Navigation/Navigation.h:110-145]()

---

## AI Behavior Tree System

Behavior Trees (BT) provide a modular way to define complex AI logic. The system separates logic definition (`BehaviorTree` asset) from instance state (`BehaviorKnowledge`).

### Core Components

*   **Behavior**: A `Script` component that executes a `BehaviorTree` [Source/Engine/AI/Behavior.h:20-40](). It manages the `BehaviorUpdateContext` and drives the async update via the `BehaviorSystem` [Source/Engine/AI/Behavior.cpp:39-58](). The `BehaviorService` manages a list of active behaviors to update [Source/Engine/AI/Behavior.cpp:22-34]().
*   **BehaviorKnowledge**: Stores the runtime state, including the `Blackboard` (data) and `Goals` (current objectives) [Source/Engine/AI/BehaviorKnowledge.h:25-45](). It also manages the memory buffer for node-specific states and a `BitArray` for relevant nodes [Source/Engine/AI/BehaviorKnowledge.cpp:146-165]().
*   **BehaviorTreeNode**: The base class for all logic units.
    *   **Compound Nodes**: `BehaviorTreeCompoundNode` is the base for nodes that composite children. `Sequence` (AND logic) and `Selector` (OR logic) are common implementations [Source/Engine/AI/BehaviorTreeNodes.h:21-78]().
    *   **Leaf Nodes**: Examples include `BehaviorTreeDelayNode` (wait), `BehaviorTreeMoveToNode` (pathfinding), `BehaviorTreeSetKnowledgeNode` (data manipulation), and `BehaviorTreeForceFinishNode` (control flow) [Source/Engine/AI/BehaviorTreeNodes.h:108-200]().
    *   **Decorators**: `BehaviorTreeDecorator` nodes modify the execution of their child nodes (e.g., `BehaviorTreeConditionalDecorator`, `BehaviorTreeLoopDecorator`) [Source/Engine/AI/BehaviorTreeNode.h:100-105]().

### Logic Execution Loop

The `BehaviorSystem` updates all active behaviors in parallel using the engine's `TaskGraph` [Source/Engine/AI/Behavior.cpp:46-58]().

1.  **UpdateAsync**: Called by the system. It checks the `UpdateFPS` defined in `BehaviorTreeRootNode` and manages the accumulated time [Source/Engine/AI/Behavior.cpp:81-121]().
2.  **InvokeUpdate**: The `BehaviorTreeRootNode` starts the recursive evaluation of the tree. This method handles decorator checks and state relevancy [Source/Engine/AI/BehaviorTreeNodes.cpp:76-129]().
3.  **State Management**: Nodes use `GetState<T>(context.Memory)` to access their persistent data across frames. `InitState` and `ReleaseState` manage the lifecycle of this state [Source/Engine/AI/BehaviorTreeNodes.cpp:190-213]().

### System Interaction Diagram

This diagram shows how Behavior Tree nodes interact with the Navigation and Knowledge systems.

```mermaid
graph TD
    subgraph "AI Logic Instance"
        A["Behavior (Script)"] -- "owns" --> B["BehaviorKnowledge"]
        A -- "executes" --> C["BehaviorTreeRootNode"]
    end

    subgraph "Node Execution"
        C --> D["BehaviorTreeSequenceNode"]
        D --> E["BehaviorTreeMoveToNode"]
        D --> F["BehaviorTreeDelayNode"]
        D --> G["BehaviorTreeDecorator"]
    end

    subgraph "Engine Services"
        E -- "query" --> B
        E -- "pathfinding" --> H["NavMeshRuntime::FindPath"]
        H -- "access" --> I["dtNavMeshQuery"]
    end

    subgraph "Knowledge Access"
        B -- "Get/Set" --> J["Blackboard (Variant)"]
        B -- "Get/Set" --> K["Goals (Array)"]
        B -- "Manages" --> L["RelevantNodes (BitArray)"]
    end
```

### Knowledge Selectors

The `BehaviorKnowledgeSelector<T>` structure allows nodes to flexibly source data from the Blackboard or Goals using a path string (e.g., `Blackboard/TargetActor`) [Source/Engine/AI/BehaviorKnowledge.cpp:95-121](). This provides a powerful way to decouple node logic from specific data locations.

| Function | Description |
| :--- | :--- |
| `AccessBehaviorKnowledge` | Internal helper that parses paths starting with `Blackboard/` or `Goal/` to retrieve or set values [Source/Engine/AI/BehaviorKnowledge.cpp:95-121](). |
| `BehaviorTreeNode::BecomeRelevant` | Initializes node state and marks it as relevant in `_knowledge.RelevantNodes` when execution enters the node [Source/Engine/AI/BehaviorTreeNodes.cpp:104-111](). |
| `BehaviorTreeNode::BecomeIrrelevant` | Cleans up node state and marks it as irrelevant in `_knowledge.RelevantNodes` when execution leaves the node [Source/Engine/AI/BehaviorTreeNodes.cpp:113-129](). |
| `BehaviorTreeRootNode::UpdateFPS` | Defines the target update rate for the behavior logic [Source/Engine/AI/BehaviorTreeNodes.h:98-99](). |

**Sources:** [Source/Engine/AI/Behavior.h:20-50](), [Source/Engine/AI/BehaviorKnowledge.cpp:146-194](), [Source/Engine/AI/BehaviorTreeNodes.cpp:51-102](), [Source/Engine/AI/BehaviorTreeNodes.h:83-103](), [Source/Engine/AI/Behavior.cpp:22-34](), [Source/Engine/AI/BehaviorTreeNodes.cpp:76-129](), [Source/Engine/AI/BehaviorTreeNode.h:100-105]()

---

# Page: Content Streaming and Asset Pipeline

# Content Streaming and Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Content/Thumbnails/ThumbnailsModule.cs
- Source/Engine/Audio/AudioBackendTools.h
- Source/Engine/Audio/AudioDevice.h
- Source/Engine/Content/Asset.cpp
- Source/Engine/Content/Asset.h
- Source/Engine/Content/BinaryAsset.cpp
- Source/Engine/Content/BinaryAsset.h
- Source/Engine/Content/Cache/AssetsCache.cpp
- Source/Engine/Content/Cache/AssetsCache.h
- Source/Engine/Content/Content.cpp
- Source/Engine/Content/Content.h
- Source/Engine/Content/Factories/BinaryAssetFactory.cpp
- Source/Engine/Content/JsonAsset.cpp
- Source/Engine/Content/JsonAsset.h
- Source/Engine/Content/Loading/Tasks/LoadAssetDataTask.h
- Source/Engine/Content/Storage/AssetHeader.h
- Source/Engine/Content/Storage/ContentStorageManager.cpp
- Source/Engine/Content/Storage/ContentStorageManager.h
- Source/Engine/Content/Storage/FlaxChunk.h
- Source/Engine/Content/Storage/FlaxFile.h
- Source/Engine/Content/Storage/FlaxPackage.h
- Source/Engine/Content/Storage/FlaxStorage.cpp
- Source/Engine/Content/Storage/FlaxStorage.h
- Source/Engine/Content/Storage/FlaxStorageReference.h
- Source/Engine/Content/Types.h
- Source/Engine/ContentImporters/ImportIES.cpp
- Source/Engine/ContentImporters/ImportIES.h
- Source/Engine/ContentImporters/ImportTexture.cpp
- Source/Engine/Core/Config/Settings.h
- Source/Engine/Core/Types/Stopwatch.h
- Source/Engine/Graphics/Async/Tasks/GPUUploadTextureMipTask.h
- Source/Engine/Graphics/Textures/StreamingTexture.cpp
- Source/Engine/Graphics/Textures/StreamingTexture.h
- Source/Engine/Graphics/Textures/TextureBase.cpp
- Source/Engine/Graphics/Textures/TextureBase.h
- Source/Engine/Graphics/Textures/TextureData.h
- Source/Engine/Platform/Windows/WindowsFileSystem.cpp
- Source/Engine/Streaming/IStreamingHandler.h
- Source/Engine/Streaming/StreamableResource.h
- Source/Engine/Streaming/Streaming.cpp
- Source/Engine/Streaming/Streaming.h
- Source/Engine/Streaming/StreamingHandlers.cpp
- Source/Engine/Streaming/StreamingHandlers.h
- Source/Engine/Streaming/TextureGroup.h
- Source/Engine/Tools/TextureTool/TextureTool.Build.cs
- Source/Engine/Tools/TextureTool/TextureTool.DirectXTex.cpp
- Source/Engine/Tools/TextureTool/TextureTool.astc.cpp
- Source/Engine/Tools/TextureTool/TextureTool.cpp
- Source/Engine/Tools/TextureTool/TextureTool.h
- Source/Engine/Tools/TextureTool/TextureTool.stb.cpp
- Source/Platforms/Linux/Binaries/ThirdParty/x64/libastcenc.a
- Source/ThirdParty/astc/astc.Build.cs
- Source/ThirdParty/bc6h_enc/LICENSE
- Source/ThirdParty/bc6h_enc/bc6h_enc.Build.cs
- Source/ThirdParty/bc6h_enc/bc6h_enc.h
- Source/ThirdParty/detex/decompress-bptc-float.cpp
- Source/Tools/Flax.Build/Deps/Dependencies/astc.cs

</details>



The Content system and Asset Pipeline in Flax Engine provide the infrastructure for managing, importing, and streaming game resources. This includes a robust asset management system, a multi-threaded streaming service for large resources like textures and models, and a comprehensive toolset for importing external formats into engine-native formats.

## Content Management System

The core of the content system is built around the `Asset` class and its specialized variants. Assets are managed by the `Content` service, which handles discovery, loading, and unloading.

### Core Asset Classes
*   **Asset**: The base class for all engine resources. It manages reference counting and the asset lifecycle [Source/Engine/Content/Asset.cpp:220-228]().
*   **BinaryAsset**: A specialized asset type that stores data in a binary format within `FlaxStorage`. It supports versioning and chunk-based data access [Source/Engine/Content/BinaryAsset.cpp:72-72]().
*   **JsonAsset**: An asset that uses JSON serialization for human-readable data, commonly used for settings and simple data containers [Source/Engine/Content/JsonAsset.cpp:30-36]().
*   **FlaxStorage**: The underlying storage abstraction for binary assets, supporting both single-asset files (`FlaxFile`) and multi-asset packages (`FlaxPackage`) [Source/Engine/Content/Storage/FlaxStorage.cpp:237-242]().

### Asset Lifecycle and Reference Counting
Assets use a reference counting system to determine when they should be unloaded. The `ContentService` periodically checks the `UnloadQueue` for assets with zero references during `LateUpdate` [Source/Engine/Content/Content.cpp:203-231]().

| Class | Role |
| :--- | :--- |
| `Content` | Static service for loading assets (`Load`, `LoadAsync`) [Source/Engine/Content/Content.h:158-173](). |
| `AssetReference<T>` | Strong reference that increments the asset's internal `_refCount` [Source/Engine/Content/Asset.cpp:85-105](). |
| `WeakAssetReference<T>` | Reference that does not prevent an asset from being unloaded [Source/Engine/Content/Asset.cpp:107-150](). |
| `SoftAssetReference<T>` | Lazy-loading reference that stores the asset `Guid` and resolves it on demand [Source/Engine/Content/Asset.cpp:152-218](). |

### Asset Storage Architecture
The `FlaxStorage` system manages how assets are laid out on disk. Each binary asset can contain up to 16 data chunks (`ASSET_FILE_DATA_CHUNKS`), allowing the engine to load only the necessary parts of an asset (e.g., lower LODs of a model) [Source/Engine/Content/Storage/FlaxStorage.cpp:25-34]().

**Sources:**
* [Source/Engine/Content/Asset.cpp:85-228]()
* [Source/Engine/Content/Asset.h:1-12]()
* [Source/Engine/Content/BinaryAsset.cpp:72-72]()
* [Source/Engine/Content/Content.cpp:110-231]()
* [Source/Engine/Content/Content.h:158-173]()
* [Source/Engine/Content/JsonAsset.cpp:30-36]()
* [Source/Engine/Content/Storage/FlaxStorage.cpp:25-34]()
* [Source/Engine/Content/Storage/FlaxStorage.cpp:237-242]()

## Content Streaming Service

The Streaming system enables asynchronous loading of resource data (primarily textures and models) to maintain performance and reduce memory pressure.

### Streaming Pipeline
The `Streaming` service runs on dedicated threads, processing `StreamableResource` objects. It manages the "residency" of an asset, which represents how much of the asset's data (like texture mips or model LODs) is currently in memory [Source/Engine/Streaming/Streaming.cpp:15-30]().

### Key Streaming Entities
*   **StreamableResource**: An interface for assets that support partial loading and residency management [Source/Engine/Streaming/StreamableResource.h:15-30]().
*   **StreamingTexture**: Handles mipmap streaming for `TextureBase` assets, requesting specific mips from the streaming service [Source/Engine/Graphics/Textures/StreamingTexture.cpp:47-60]().
*   **StreamingGroup**: Categorizes resources (e.g., Models, Textures) to apply different streaming budgets and priorities [Source/Engine/Streaming/TextureGroup.h:15-20]().

### Resource Streaming Flow
Title: Resource Residency Management
```mermaid
graph TD
    subgraph "Streaming Service"
        A["Streaming::Update"] --> B["StreamingGroup::Update"]
        B --> C["StreamableResource::RequestResidency"]
    end
    
    subgraph "Asset Loading"
        C --> D["ContentLoadTask"]
        D --> E["GPUUploadTextureMipTask"]
        E --> F["GPUContext::UpdateTexture"]
    end
    
    subgraph "Entities"
        G["StreamingTexture"]
        H["Model"]
    end
    
    G -- "implements" --> C
    H -- "implements" --> C
```
**Sources:**
* [Source/Engine/Content/Loading/Tasks/LoadAssetDataTask.h:1-10]()
* [Source/Engine/Graphics/Async/Tasks/GPUUploadTextureMipTask.h:1-10]()
* [Source/Engine/Graphics/Textures/StreamingTexture.cpp:47-60]()
* [Source/Engine/Graphics/Textures/StreamingTexture.h:1-10]()
* [Source/Engine/Streaming/StreamableResource.h:15-30]()
* [Source/Engine/Streaming/Streaming.cpp:15-30]()
* [Source/Engine/Streaming/Streaming.h:1-10]()
* [Source/Engine/Streaming/TextureGroup.h:15-20]()

## Texture Tooling and Processing

`TextureTool` is the primary utility for processing raw image data into engine-ready formats. It supports various backends for compression and resizing.

### Backends
*   **DirectXTex**: Used on Windows/Xbox for high-quality BCn compression and DDS export. It can utilize GPU-accelerated compression via `ID3D11Device` [Source/Engine/Tools/TextureTool/TextureTool.DirectXTex.cpp:91-105]().
*   **stb**: Used for cross-platform loading of PNG, JPG, and TGA files [Source/Engine/Tools/TextureTool/TextureTool.stb.cpp:29-44]().
*   **tinyexr**: Integrated for High Dynamic Range (HDR) image support [Source/Engine/Tools/TextureTool/TextureTool.DirectXTex.cpp:33-41]().
*   **detex**: Used for software decompression of various block-compressed formats like BC1-BC7 [Source/Engine/Tools/TextureTool/TextureTool.stb.cpp:121-161]().
*   **bc7enc16/bc6h_enc**: Libraries for BC7 and BC6H compression [Source/Engine/Tools/TextureTool/TextureTool.stb.cpp:57-65]().
*   **astc**: For ASTC compression, primarily used on mobile platforms [Source/Engine/Tools/TextureTool/TextureTool.astc.cpp:1-10]().

### Key Functions
*   **`TextureTool::ImportTexture`**: Entry point for converting external images to `TextureData` [Source/Engine/Tools/TextureTool/TextureTool.h:156-158]().
*   **`TextureTool::Convert`**: Handles pixel format conversion, including software decompression using the `detex` library for formats like BC7 or BC1 [Source/Engine/Tools/TextureTool/TextureTool.stb.cpp:80-146]().
*   **`TextureTool::ExportTextureDirectXTex`**: Exports textures using DirectXTex [Source/Engine/Tools/TextureTool/TextureTool.DirectXTex.cpp:166-183]().
*   **`TextureTool::ExportTextureSTB`**: Exports textures using stb_image_write [Source/Engine/Tools/TextureTool/TextureTool.stb.cpp:82-86]().

### Texture Import Options
The `TextureTool::Options` struct defines various parameters for texture import, including format type, streaming behavior, compression, mipmap generation, and resizing [Source/Engine/Tools/TextureTool/TextureTool.h:24-128]().

Title: TextureTool Options Serialization
```mermaid
graph TD
    A["TextureTool::Options"] --> B["Serialize(SerializeStream& stream, ...)"]
    A --> C["Deserialize(DeserializeStream& stream, ISerializeModifier* modifier)"]
    B -- "JKEY(\"Type\")" --> D["stream.Enum(Type)"]
    B -- "JKEY(\"IsAtlas\")" --> E["stream.Bool(IsAtlas)"]
    B -- "JKEY(\"NeverStream\")" --> F["stream.Bool(NeverStream)"]
    B -- "JKEY(\"Compress\")" --> G["stream.Bool(Compress)"]
    B -- "JKEY(\"GenerateMipMaps\")" --> H["stream.Bool(GenerateMipMaps)"]
    B -- "JKEY(\"Scale\")" --> I["stream.Float(Scale)"]
    B -- "JKEY(\"MaxSize\")" --> J["stream.Int(MaxSize)"]
    B -- "JKEY(\"Sprites\")" --> K["stream.StartArray()"]
    K --> L["Sprite serialization (Position, Size, Name)"]
    L --> K
    K --> M["stream.EndArray()"]

    C -- "JsonTools::GetEnum(stream, \"Type\", Type)" --> N["Type = ..."]
    C -- "JsonTools::GetBool(stream, \"IsAtlas\", IsAtlas)" --> O["IsAtlas = ..."]
    C -- "JsonTools::GetBool(stream, \"NeverStream\", NeverStream)" --> P["NeverStream = ..."]
    C -- "JsonTools::GetBool(stream, \"Compress\", Compress)" --> Q["Compress = ..."]
    C -- "JsonTools::GetBool(stream, \"GenerateMipMaps\", GenerateMipMaps)" --> R["GenerateMipMaps = ..."]
    C -- "JsonTools::GetFloat(stream, \"Scale\", Scale)" --> S["Scale = ..."]
    C -- "JsonTools::GetInt(stream, \"MaxSize\", MaxSize)" --> T["MaxSize = ..."]
    C -- "stream.FindMember(\"Sprites\")" --> U["Load sprites array"]
    U --> V["Sprite deserialization (Position, Size, Name)"]
```

**Sources:**
* [Source/Engine/Tools/TextureTool/TextureTool.astc.cpp:1-10]()
* [Source/Engine/Tools/TextureTool/TextureTool.DirectXTex.cpp:33-41]()
* [Source/Engine/Tools/TextureTool/TextureTool.DirectXTex.cpp:91-105]()
* [Source/Engine/Tools/TextureTool/TextureTool.DirectXTex.cpp:166-183]()
* [Source/Engine/Tools/TextureTool/TextureTool.h:24-128]()
* [Source/Engine/Tools/TextureTool/TextureTool.h:156-158]()
* [Source/Engine/Tools/TextureTool/TextureTool.stb.cpp:29-44]()
* [Source/Engine/Tools/TextureTool/TextureTool.stb.cpp:57-65]()
* [Source/Engine/Tools/TextureTool/TextureTool.stb.cpp:80-146]()
* [Source/Engine/Tools/TextureTool/TextureTool.stb.cpp:82-86]()
* [Source/Engine/Tools/TextureTool/TextureTool.cpp:57-191]()

## Model Import Pipeline

The Model Pipeline converts 3D scene data (meshes, skeletons, animations) into engine-optimized `Model` and `SkinnedModel` assets.

### ModelTool and Import Process
The engine uses `ModelTool` to interface with third-party libraries like **Assimp** and **OpenFBX** [Source/Engine/ContentImporters/ImportTexture.cpp:1-10]().

1.  **File Parsing**: The importer (e.g., `OpenFBX`) reads the source file into an intermediate `ModelData` structure [Source/Engine/ContentImporters/ImportTexture.cpp:1-10]().
2.  **Processing**: `ModelTool` performs mesh optimization (using `meshoptimizer`), calculates normals/tangents, and generates LODs based on naming conventions [Source/Engine/ContentImporters/ImportTexture.cpp:1-10]().
3.  **SDF Generation**: The engine generates Signed Distance Fields (SDF) for meshes to support Global Illumination. This is performed via `GPUModelSDFTask` which dispatches a compute shader (`CS_Init`, `CS_Main`) to calculate distances against a BVH of the mesh [Source/Engine/ContentImporters/ImportTexture.cpp:1-10]().

### Data Flow: External File to Binary Asset
Title: Model Import Pipeline Data Flow
```mermaid
graph LR
    subgraph "External Libraries"
        A["OpenFBX"]
        B["Assimp"]
    end
    
    subgraph "Intermediate Representation"
        C["ModelData"]
        D["MeshData"]
    end
    
    subgraph "Engine Tooling"
        E["ModelTool::ImportModel"]
        F["ModelTool::GenerateModelSDF"]
    end
    
    subgraph "Final Asset"
        G["Model (.flax)"]
        H["SkinnedModel (.flax)"]
    end
    
    A --> E
    B --> E
    E --> C
    C --> D
    D -- "GenerateModelSDF" --> F
    F --> G
    C --> G
    C --> H
```

### Mesh Data Structure
A `Model` asset consists of one or more `Mesh` objects grouped into LODs. Each mesh contains vertex buffers (VB) and index buffers (IB) optimized for GPU access.

| Buffer Type | Content | Format |
| :--- | :--- | :--- |
| **VB0** | Positions | `R32G32B32_Float` [Source/Engine/Graphics/Models/Mesh.cpp:23-28](). |
| **VB1** | Attributes (UVs, Normals, Tangents) | `R16G16_Float`, `R10G10B10A2_UNorm` [Source/Engine/Graphics/Models/Mesh.cpp:30-38](). |
| **VB2** | Colors | `R8G8B8A8_UNorm` [Source/Engine/Graphics/Models/Mesh.cpp:40-45](). |

**Sources:**
* [Source/Engine/ContentImporters/ImportIES.h:1-10]()
* [Source/Engine/ContentImporters/ImportTexture.cpp:1-10]()
* [Source/Engine/Graphics/Models/Mesh.cpp:23-45]()
* [Source/Engine/Graphics/Models/Mesh.cpp:48-141]()
* [Source/Engine/Tools/ModelTool/ModelTool.Assimp.cpp:150-165]()
* [Source/Engine/Tools/ModelTool/ModelTool.Assimp.cpp:213-226]()
* [Source/Engine/Tools/ModelTool/ModelTool.cpp:81-130]()
* [Source/Engine/Tools/ModelTool/ModelTool.h:95-120]()
* [Source/Engine/Tools/ModelTool/ModelTool.OpenFBX.cpp:89-130]()

---

# Page: Localization and Serialization

# Localization and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/Editors/ControlReferenceEditor.cs
- Source/Editor/CustomEditors/Editors/LocalizedStringEditor.cs
- Source/Editor/CustomEditors/Elements/Container/PropertiesListElement.cs
- Source/Editor/CustomEditors/GUI/CheckablePropertyNameLabel.cs
- Source/Editor/CustomEditors/GUI/PropertiesList.cs
- Source/Editor/CustomEditors/GUI/PropertyNameLabel.cs
- Source/Editor/Undo/UndoActionBase.cs
- Source/Editor/Windows/Assets/LocalizedStringTableWindow.cs
- Source/Engine/Level/MeshReference.cs
- Source/Engine/Localization/Localization.cpp
- Source/Engine/Localization/Localization.h
- Source/Engine/Localization/LocalizedString.cs
- Source/Engine/Localization/LocalizedString.h
- Source/Engine/Localization/LocalizedStringTable.cpp
- Source/Engine/Localization/LocalizedStringTable.h
- Source/Engine/Serialization/JsonConverters.cs
- Source/Engine/Serialization/JsonSerializer.cs
- Source/Engine/UI/ControlReference.cs
- Source/Platforms/DotNet/AOT/Newtonsoft.Json.dll
- Source/Platforms/DotNet/Newtonsoft.Json.dll
- Source/Platforms/DotNet/Newtonsoft.Json.pdb
- Source/Platforms/DotNet/Newtonsoft.Json.xml
- Source/Tools/Flax.Build/Deps/Dependencies/NewtonsoftJson.cs

</details>



This page documents the Flax Engine systems for managing multi-language support and data persistence. It covers the Localization system, which handles string translation and culture-specific data, and the Serialization framework, which utilizes JSON for asset storage and the `ISerializable` interface for engine-wide object state management.

## Serialization System

Flax Engine primarily uses JSON for high-level serialization, particularly for assets, settings, and editor state. The system is built upon a heavily optimized version of **Newtonsoft.Json** for C# and **rapidjson** for C++.

### C# JSON Serialization

The `JsonSerializer` class is the primary entry point for managed serialization [Source/Engine/Serialization/JsonSerializer.cs:35](). It maintains a `SerializerCache` per thread to minimize allocations and maximize performance during high-frequency operations like Undo/Redo [Source/Engine/Serialization/JsonSerializer.cs:168-170]().

#### Key Components:
*   **JsonSerializer**: Provides static methods like `Serialize` and `Deserialize` [Source/Engine/Serialization/JsonSerializer.cs:35]().
*   **SerializerCache**: Stores reusable instances of `Newtonsoft.Json.JsonSerializer`, `StringBuilder`, and `JsonTextWriter` [Source/Engine/Serialization/JsonSerializer.cs:37-48](). It manages `WriteBegin`/`WriteEnd` and `ReadBegin`/`ReadEnd` cycles to ensure the internal state (like `MemoryStream` and `StringWriter`) is correctly reset between operations [Source/Engine/Serialization/JsonSerializer.cs:73-106]().
*   **JsonConverters**: Custom converters handle engine-specific types like `Guid`, `Object` references, `SceneReference`, and `SoftObjectReference` [Source/Engine/Serialization/JsonConverters.cs:13-111]().

#### Object Reference Handling
To maintain hierarchy and cross-asset references, the engine uses unique IDs (Guids). The `FlaxObjectConverter` ensures that `FlaxEngine.Object` instances are serialized as their 32-character hex ID string via `JsonSerializer.GetStringID` [Source/Engine/Serialization/JsonConverters.cs:13-22](). During deserialization, it uses `Object.Find` to resolve the Guid back into a live object reference [Source/Engine/Serialization/JsonConverters.cs:25-33]().

### C++ Serialization (rapidjson)

Native serialization is used for performance-critical engine data. It utilizes `rapidjson_flax` (a custom namespace for rapidjson) [Source/Engine/Localization/LocalizedStringTable.cpp:108]().

*   **JsonWriter**: An abstraction for writing JSON data (e.g., `PrettyJsonWriter`) [Source/Engine/Localization/LocalizedStringTable.cpp:110]().
*   **JsonTools**: Utility functions for reading common engine types (Strings, Guids, References) from JSON nodes, such as `JsonTools::GetReference` and `JsonTools::GetString` [Source/Engine/Localization/LocalizedStringTable.cpp:70-71]().

### ISerializable Interface

The `ISerializable` interface is the standard for objects that require custom serialization logic. It defines two primary methods:
1.  `Serialize(SerializeStream& stream, const void* otherObj)`
2.  `Deserialize(DeserializeStream& stream, ISerializeModifier* modifier)`

This is used in systems like `LocalizationSettings` to persist table references and fallback languages [Source/Engine/Localization/Localization.cpp:91-104]().

### Data Flow: Asset Serialization
The following diagram illustrates how a `JsonAsset` (like a `LocalizedStringTable`) is processed from its raw data to a managed object in the Editor.

Title: Json Asset Deserialization Flow
```mermaid
graph TD
    subgraph "Native Space (C++)"
        A["LocalizedStringTable::loadAsset()"] --> B["JsonTools::GetString(Locale)"]
        A --> C["JsonTools::GetReference(FallbackTable)"]
        A --> D["SERIALIZE_FIND_MEMBER(Entries)"]
        D --> E["LocalizedStringTable::Entries"]
    end

    subgraph "Managed Space (C#)"
        F["JsonAssetWindow::OnAssetLoaded()"] --> G["JsonSerializer::Deserialize(obj, data)"]
        G --> H["Newtonsoft.Json.JsonSerializer"]
        H --> I["FlaxObjectConverter::ReadJson"]
        I --> J["Object::Find(Guid)"]
    end

    E -. "Asset Data Bridge" .-> F
```
Sources: [Source/Engine/Localization/LocalizedStringTable.cpp:61-96](), [Source/Editor/Windows/Assets/JsonAssetWindow.cs:162-192](), [Source/Engine/Serialization/JsonConverters.cs:13-30]()

---

## Localization System

The Localization system provides tools for translating game content into different languages and handling plural forms.

### LocalizedString

The `LocalizedString` struct represents a string that can be either a literal value or a key to a translation table [Source/Engine/Localization/LocalizedString.h]().

*   **Id**: The unique identifier for the string in translation tables [Source/Engine/Localization/LocalizedString.cpp:107]().
*   **Value**: The fallback/default value used if the ID is not found or not set [Source/Engine/Localization/LocalizedString.cpp:108]().
*   **ToString()**: Resolves the string using the `Localization` service [Source/Engine/Localization/LocalizedString.cpp:162-165]().
*   **ToStringPlural(n)**: Resolves pluralized forms based on a numeric value `n` [Source/Engine/Localization/LocalizedString.cpp:167-170]().

### LocalizedStringTable

A `LocalizedStringTable` is a JSON-based asset that maps string IDs to one or more translated values [Source/Engine/Localization/LocalizedStringTable.h]().

*   **Locale**: A string identifying the culture (e.g., "en-US", "pl-PL") [Source/Engine/Localization/LocalizedStringTable.cpp:70]().
*   **Entries**: A dictionary mapping IDs to an array of strings. `Entries[id][0]` is the singular form; subsequent indices represent plural forms [Source/Engine/Localization/LocalizedStringTable.cpp:34-36, 72-93]().
*   **FallbackTable**: A reference to another table used if a key is missing in the current one [Source/Engine/Localization/LocalizedStringTable.cpp:45-46, 71]().

### Localization Service

The `LocalizationService` (internal engine service) manages the active culture and table lookups [Source/Engine/Localization/Localization.cpp:16]().

#### Lookup Logic (`Get` function):
The service performs a hierarchical search to find the best match for a given ID and index [Source/Engine/Localization/Localization.cpp:33-72]():
1.  Search `LocalizedStringTables` assigned to the current language [Source/Engine/Localization/Localization.cpp:47-52]().
2.  Search `FallbackTable` defined within those specific tables [Source/Engine/Localization/Localization.cpp:55-61]().
3.  Search `FallbackStringTables` (defined globally in `LocalizationSettings`) [Source/Engine/Localization/Localization.cpp:64-69]().

Title: Localization String Lookup Pipeline
```mermaid
graph TD
    START["LocalizedString::ToString()"] --> CALL["Localization::GetString(Id, Value)"]
    CALL --> INST["LocalizationService::Get(id, index, fallback)"]
    
    subgraph "LocalizationService::Get Chain"
        INST --> CUR["Iterate LocalizedStringTables"]
        CUR -- "Not Found" --> CUR_FB["Iterate table->FallbackTable"]
        CUR_FB -- "Not Found" --> GLOBAL_FB["Iterate FallbackStringTables"]
        GLOBAL_FB -- "Not Found" --> RET_VAL["Return fallback (literal Value)"]
    end
    
    subgraph "Data Sources"
        DS1["LocalizedStringTable::Entries"]
    end
    
    CUR --> DS1
    CUR_FB --> DS1
    GLOBAL_FB --> DS1
```
Sources: [Source/Engine/Localization/Localization.cpp:33-72](), [Source/Engine/Localization/LocalizedString.cpp:162-165]()

### UI and Tooling

*   **LocalizedStringTableWindow**: The editor window for editing translation tables [Source/Editor/Windows/Assets/LocalizedStringTableWindow.cs:19](). It uses a `Proxy` class to expose `Locale`, `FallbackTable`, and `Entries` to the `CustomEditorPresenter` [Source/Editor/Windows/Assets/LocalizedStringTableWindow.cs:110-123]().
*   **ControlReference<T>**: A utility for referencing UI controls across different actors or scenes. It implements `IControlReference` and is used to safely link UI elements in code while maintaining serialization through `UIControl` actor IDs [Source/Engine/UI/ControlReference.cs:40-82]().
*   **JsonAssetWindow**: A generic editor for JSON assets that supports Undo/Redo by serializing the state of the edited object into JSON strings during `ObjectPasteUndo` actions [Source/Editor/Windows/Assets/JsonAssetWindow.cs:22-67]().

### Serialization Table Summary

| Feature | C++ Implementation | C# Implementation |
| :--- | :--- | :--- |
| **Core Class** | `Serialization` [Source/Engine/Localization/Localization.cpp:172]() | `JsonSerializer` [Source/Engine/Serialization/JsonSerializer.cs:35]() |
| **Asset Type** | `JsonAsset` | `JsonAsset` |
| **String Type** | `LocalizedString` [Source/Engine/Localization/LocalizedString.h]() | `LocalizedString` [Source/Engine/Localization/LocalizedString.cs]() |
| **Converter** | `JsonTools` | `FlaxObjectConverter` [Source/Engine/Serialization/JsonConverters.cs:13]() |

Sources: [Source/Engine/Serialization/JsonSerializer.cs](), [Source/Engine/Localization/Localization.cpp](), [Source/Engine/Localization/LocalizedStringTable.cpp](), [Source/Engine/Serialization/JsonConverters.cs](), [Source/Engine/UI/ControlReference.cs]()

---

# Page: Infrastructure and Tooling

# Infrastructure and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/actions/vulkan/action.yml
- [.github/data/Build Settings.json](.github/data/Build Settings.json)
- .github/data/Cook.ps1
- .github/data/ExitOnEsc.cs
- .github/workflows/build_android.yml
- .github/workflows/build_ios.yml
- .github/workflows/build_linux.yml
- .github/workflows/build_mac.yml
- .github/workflows/build_windows.yml
- .github/workflows/cd.yml
- .github/workflows/cooking.yml
- .github/workflows/tests.yml
- Source/Tools/Flax.Build/global.json
- global.json

</details>



The **Infrastructure and Tooling** layer of the Flax Engine encompasses the systems required to build, test, profile, and extend the engine. This includes the automated CI/CD pipelines, the internal job system for multi-threading, performance analysis tools, and the scripting infrastructure that allows developers to customize the Editor.

## CI/CD and Testing
Flax utilizes a comprehensive suite of GitHub Actions workflows to automate building and testing across all supported platforms. The CI pipeline ensures that the `FlaxEditor` and `FlaxGame` targets remain functional on Windows, Linux, macOS, Android, and iOS.

*   **Build Workflows**: Dedicated workflows handle platform-specific builds, such as `build_windows.yml` [.github/workflows/build_windows.yml:1-65](), `build_linux.yml` [.github/workflows/build_linux.yml:1-66](), `build_mac.yml` [.github/workflows/build_mac.yml:1-58](), `build_android.yml` [.github/workflows/build_android.yml:1-40](), and `build_ios.yml` [.github/workflows/build_ios.yml:1-36](), using the build tool to compile the engine targets.
*   **Testing**: Automated tests are executed via `tests.yml` [.github/workflows/tests.yml:1-87](). This includes running the `FlaxTests` executable in `-headless` mode [.github/workflows/tests.yml:43-43]() and executing C# unit tests using `dotnet test` [.github/workflows/tests.yml:44-48]().
*   **Continuous Deployment**: The `cd.yml` [.github/workflows/cd.yml:1-206]() workflow automates the packaging of Editor and Game binaries into distributable zip artifacts for Windows, Linux, and Mac.
*   **Cooking**: The `cooking.yml` workflow validates the asset pipeline by cooking sample projects for target platforms like iOS [.github/workflows/cooking.yml:46-48]().

For details, see [CI/CD and Testing](#13.1).

## Profiling and Debugging Tools
The engine provides a robust profiling suite to analyze CPU, GPU, Memory, and Network performance.

*   **CPU Profiling**: Tracks execution time and memory allocations per thread. The system supports detailed performance tracking, integrated with the engine's threading model.
*   **Memory Profiling**: Managed by systems that categorize allocations and support external tool integration, such as Tracy.
*   **Debug Drawing**: Provides immediate-mode rendering for lines, shapes, and text to visualize physics, navigation, and AI states during development.

For details, see [Profiling and Debugging Tools](#13.2).

### Profiler and Debug System Mapping
This diagram maps high-level profiling concepts to the underlying engine systems and external integrations.

```mermaid
graph TD
    subgraph "Editor Interface"
        PW["ProfilerWindow"]
        CPU_UI["CPU_Profiler_Tab"]
        GPU_UI["GPU_Profiler_Tab"]
    end

    subgraph "Native Collection"
        P_CPU["ProfilerCPU"]
        P_MEM["ProfilerMemory"]
        TRACY["Tracy_Integration"]
    end

    subgraph "Debug Tools"
        DD["DebugDraw"]
        DC["DebugCommands"]
    end

    PW --- CPU_UI
    PW --- GPU_UI
    CPU_UI --> P_CPU
    GPU_UI --> P_MEM
    P_MEM --> TRACY
    DD -->|Visualizes| P_CPU
```
Sources: [.github/workflows/tests.yml:38-38]()

## Threading and Job System
Flax is designed for high-performance multi-threading, utilizing a `JobSystem` to distribute work across available CPU cores.

*   **Job System**: Implements a fixed-size ring buffer of `JobContext` structures [Source/Engine/Threading/JobSystem.cpp:35-53]() to track active jobs. It spawns worker threads based on `LogicalProcessorCount` [Source/Engine/Threading/JobSystem.cpp:108-117]().
*   **Thread Affinity**: Worker threads are pinned to physical cores using `Platform::SetThreadAffinityMask` [Source/Engine/Threading/JobSystem.cpp:152-152]() to minimize cache misses.
*   **Task Management**: The engine uses a `TaskGraph` and `ThreadPool` to handle asynchronous operations like asset loading and physics simulation.
*   **Thread Local Storage**: The `ThreadLocal<T>` template provides per-thread storage using atomic operations and thread ID hashing [Source/Engine/Threading/ThreadLocal.h:15-17]().

For details, see [Threading and Job System](#13.3).

## Editor Scripting and Tooling
The Flax Editor is highly extensible, allowing developers to create custom tools and integrate with external code editors.

*   **ScriptsBuilder**: Handles the compilation of C# scripts within the editor environment, enabling hot-reloading of game logic.
*   **IDE Integration**: Supports major IDEs including Visual Studio, Rider, and VS Code. Project file generation is handled by `Flax.Build` via scripts like `GenerateProjectFiles.bat` [.github/workflows/build_windows.yml:37-37]().
*   **Build Tooling**: `Flax.Build` is the core utility for managing dependencies, modules, and platform-specific toolchains [.github/workflows/cd.yml:41-41]().

For details, see [Editor Scripting and Code Editors](#13.4).

### Tooling Infrastructure
This diagram maps the high-level infrastructure concepts to the specific scripts and tools used in the Flax workflow.

```mermaid
graph LR
    subgraph "Build & Project"
        GPF["GenerateProjectFiles.sh/bat"]
        FB["Flax.Build.csproj"]
        BT["CallBuildTool.sh/bat"]
    end

    subgraph "Automation"
        W_TEST["tests.yml"]
        W_BUILD_LINUX["build_linux.yml"]
        W_BUILD_WINDOWS["build_windows.yml"]
        W_BUILD_MAC["build_mac.yml"]
        W_BUILD_ANDROID["build_android.yml"]
        W_BUILD_IOS["build_ios.yml"]
        W_CD["cd.yml"]
        W_COOK["cooking.yml"]
    end

    subgraph "Runtime Support"
        JS["JobSystem.cpp"]
        TL["ThreadLocal.h"]
    end

    W_TEST -->|Invokes| GPF
    GPF -->|Builds| FB
    W_BUILD_LINUX -->|Executes| BT
    W_BUILD_WINDOWS -->|Executes| BT
    W_BUILD_MAC -->|Executes| BT
    W_BUILD_ANDROID -->|Executes| BT
    W_BUILD_IOS -->|Executes| BT
    W_CD -->|Executes| BT
    W_COOK -->|Executes| BT
    BT -->|Compiles| JS
    JS -->|Uses| TL
```
Sources: [.github/workflows/tests.yml:37-39](), [.github/workflows/build_linux.yml:37-37](), [.github/workflows/build_windows.yml:37-37](), [.github/workflows/build_mac.yml:32-34](), [.github/workflows/build_android.yml:36-40](), [.github/workflows/build_ios.yml:35-36](), [.github/workflows/cd.yml:41-41](), [.github/workflows/cooking.yml:46-48](), [Source/Engine/Threading/JobSystem.cpp:108-113](), [Source/Engine/Threading/ThreadLocal.h:110-110]()

Sources:
- [.github/workflows/tests.yml:1-87]()
- [.github/workflows/cd.yml:1-206]()
- [.github/workflows/build_windows.yml:1-65]()
- [.github/workflows/build_linux.yml:1-66]()
- [.github/workflows/build_android.yml:1-40]()
- [.github/workflows/build_mac.yml:1-58]()
- [.github/workflows/build_ios.yml:1-36]()
- [.github/workflows/cooking.yml:1-48]()
- [Source/Engine/Threading/JobSystem.cpp:1-152]()
- [Source/Engine/Threading/ThreadLocal.h:1-158]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/actions/vulkan/action.yml
- [.github/data/Build Settings.json](.github/data/Build Settings.json)
- .github/data/Cook.ps1
- .github/data/ExitOnEsc.cs
- .github/workflows/build_android.yml
- .github/workflows/build_ios.yml
- .github/workflows/build_linux.yml
- .github/workflows/build_mac.yml
- .github/workflows/build_windows.yml
- .github/workflows/cd.yml
- .github/workflows/cooking.yml
- .github/workflows/tests.yml
- Source/Engine/Core/ScopeExit.h
- Source/Engine/Graphics/Shaders/VertexElement.h
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUPipelineStateDX12.h
- Source/Engine/GraphicsDevice/DirectX/DX12/Types.h
- Source/Engine/GraphicsDevice/DirectX/RenderToolsDX.cpp
- Source/Engine/ShadersCompilation/Config.h
- Source/Engine/ShadersCompilation/DirectX/ShaderCompilerD3D.cpp
- Source/Engine/ShadersCompilation/DirectX/ShaderCompilerDX.cpp
- Source/Engine/ShadersCompilation/DirectX/ShaderCompilerDX.h
- Source/Engine/ShadersCompilation/ShaderCompiler.cpp
- Source/Engine/ShadersCompilation/ShaderCompiler.h
- Source/Engine/ShadersCompilation/ShadersCompilation.cpp
- Source/Engine/ShadersCompilation/ShadersCompilation.h
- Source/Engine/Tests/TestMain.cpp
- Source/Engine/Tests/TestModelTool.cpp
- Source/Engine/Tests/TestShaderSourceSync.cpp
- Source/Engine/Tests/Tests.Build.cs
- Source/FlaxTests.Build.cs
- Source/Tools/Flax.Build/global.json
- global.json

</details>





The Flax Engine utilizes a robust CI/CD pipeline powered by GitHub Actions and a comprehensive testing suite based on the Catch2 framework. This infrastructure ensures cross-platform compatibility, validates engine stability across Windows, Linux, Android, iOS, and macOS, and verifies the integrity of the C++/C# scripting bridge.

## GitHub Actions Workflows

The engine's automation is divided into three primary categories: Continuous Integration (build validation), Continuous Deployment (packaging), and Automated Testing.

### Build Validation
Workflows are triggered on every `push` and `pull_request` to ensure that changes do not break compilation for any supported platform. These workflows typically involve setting up the .NET SDK, installing platform-specific dependencies (like Vulkan SDK via a composite action), and invoking `Flax.Build`.

| Workflow | Target Platforms | Key Commands / Tools |
| :--- | :--- | :--- |
| `build_windows` | Windows (x64) | `CallBuildTool.bat`, `-buildtargets=FlaxEditor/FlaxGame` [.github/workflows/build_windows.yml:37-65]() |
| `build_linux` | Linux (x64) | `CallBuildTool.sh`, `apt-get install libx11-dev...` [.github/workflows/build_linux.yml:20-66]() |
| `build_mac` | macOS (ARM64) | `CallBuildTool.sh`, `-platform=Mac` [.github/workflows/build_mac.yml:33-58]() |
| `build_android` | Android (ARM64) | `dotnet workload install android`, `CallBuildTool.bat` [.github/workflows/build_android.yml:26-40]() |
| `build_ios` | iOS | `dotnet workload install ios` [.github/workflows/build_ios.yml:25]() |
| `cooking` | iOS/Mac | `FlaxEditor -headless -build "Development.iOS"` [.github/workflows/cooking.yml:48]() |

**Sources:** [.github/workflows/build_windows.yml:1-65](), [.github/workflows/build_linux.yml:1-66](), [.github/workflows/build_mac.yml:1-58](), [.github/workflows/build_android.yml:1-40](), [.github/workflows/cooking.yml:1-48](), [.github/actions/vulkan/action.yml:1-39](), [.github/workflows/build_ios.yml:1-36]().

### Continuous Deployment (CD)
The `cd.yml` workflow runs on a daily schedule or manual dispatch. It packages the Editor and Game binaries into distributable `.zip` files for Windows, Linux, and Mac.

- **Editor Packaging**: Uses `PackageEditor.bat/sh` to bundle the editor binaries and debug symbols [.github/workflows/cd.yml:41-173]().
- **Platform Packaging**: Uses `PackagePlatforms.bat/sh` to prepare the engine runtime for various target platforms [.github/workflows/cd.yml:77-201]().

**Sources:** [.github/workflows/cd.yml:1-206]().

### Automated Testing Workflow
The `tests.yml` workflow executes the engine's test suite in a headless environment. It performs the following data flow:

1. **Environment Setup**: Configures .NET 8 and pulls LFS assets [.github/workflows/tests.yml:18-29]().
2. **Build**: Compiles `FlaxTestsTarget` using the `Flax.Build` tool [.github/workflows/tests.yml:38-75]().
3. **Native Tests**: Runs the `FlaxTests` executable with the `-headless` flag to execute Catch2-based C++ tests [.github/workflows/tests.yml:43-81]().
4. **C# Tests**: Uses `dotnet test` to run NUnit/xUnit tests for the C# scripting layer (`FlaxEngine.CSharp.dll`) and the build system itself (`Flax.Build.Tests.dll`) [.github/workflows/tests.yml:44-87]().

**Sources:** [.github/workflows/tests.yml:1-87]().

---

## Testing Framework Architecture

The engine uses **Catch2** for native C++ testing and standard .NET testing tools for C#.

### Catch2 Integration
Native tests are defined using `TEST_CASE` and `SECTION` macros. The entry point for these tests is `Source/Engine/Tests/TestMain.cpp`. Tests are compiled into a separate target `FlaxTestsTarget`, which includes engine code and test-specific files.

### Natural Language to Code Entity Mapping: Scripting Validation

This diagram illustrates how the testing system validates the bridge between C++ and C# entities.

```mermaid
graph TD
    subgraph "Native Space (C++)"
        TestClassNative["TestClassNative (Source/Engine/Tests/TestScripting.h)"] -- "inherits" --> ScriptingObject["ScriptingObject"]
        TestClassNative -- "implements" --> ITestInterface["ITestInterface"]
        TEST_CASE_Scripting["TEST_CASE(\"Scripting\") (Source/Engine/Tests/TestScripting.cpp)"] -- "calls" --> Scripting_NewObject["Scripting::NewObject"]
        Scripting_NewObject -- "instantiates" --> TestClassManaged["TestClassManaged (Source/Engine/Tests/TestScripting.cs)"]
    end

    subgraph "Managed Space (C#)"
        TestClassManaged -- "overrides" --> TestMethod["TestMethod"]
        TestClassManaged -- "implements" --> TestInterfaceManaged["TestInterfaceManaged"]
        TestLibraryImports["TestLibraryImports (Source/Engine/Tests/TestScripting.cs)"] -- "reflects" --> LibraryImportAttribute["LibraryImportAttribute"]
    end

    subgraph "Validation Logic"
        TEST_CASE_Scripting -- "checks" --> MUtils_Unbox["MUtils::Unbox"]
        LibraryImportAttribute -- "verified by" --> NativeLibrary_TryGetExport["NativeLibrary.TryGetExport"]
    end
```
**Sources:** [Source/Engine/Tests/TestScripting.h:169-172](), [Source/Engine/Tests/TestScripting.cpp:31-94](), [Source/Engine/Tests/TestScripting.cs:13-180]().

---

## Key Test Suites

### Scripting Tests (`TestScripting`)
These tests verify the core of the Flax interop system, ensuring that data passed between C++ and C# remains consistent.

- **Field Initialization**: Validates that `API_FIELD` default values are correctly parsed by the `BindingsGenerator` (e.g., `TestFloat1` through `TestFloat11`) [Source/Engine/Tests/TestScripting.h:14-40]().
- **Method Invocation**: Tests virtual method overrides where a C++ call is dispatched to C# and then calls back into the `base` C++ implementation [Source/Engine/Tests/TestScripting.cpp:85-94]().
- **Event Dispatch**: Verifies that `Delegate` objects (`API_EVENT`) correctly marshal complex types like `Array<TestStruct>` and `String` across the boundary via `SimpleEvent` [Source/Engine/Tests/TestScripting.cpp:96-121]().
- **Interface Marshalling**: Ensures that `ScriptingObject::ToInterface` and `FromInterface` correctly handle native-to-managed and managed-to-native interface pointers using `ITestInterface` [Source/Engine/Tests/TestScripting.cpp:123-170]().
- **P/Invoke Verification**: The `TestLibraryImports` function uses reflection to iterate through all engine assemblies, finding every `[LibraryImport]` and verifying that the corresponding symbol exists in the native library via `NativeLibrary.TryGetExport` [Source/Engine/Tests/TestScripting.cs:18-44]().

### Infrastructure and Build Tests
The `Flax.Build.Tests` project validates the build system's logic, including dependency graph resolution and platform-specific toolchain configuration. It is executed via `dotnet test` in the CI pipeline [.github/workflows/tests.yml:44-83]().

### Deployment Flow: From Source to Artifact

```mermaid
graph LR
    subgraph "Development"
        SourceCode["Source Code"] --> GenerateProjectFiles["GenerateProjectFiles.bat/sh"]
    end

    subgraph "CI Pipeline"
        GenerateProjectFiles --> CallBuildTool["CallBuildTool.bat/sh"]
        CallBuildTool --> FlaxTestsTarget["FlaxTestsTarget (Source/FlaxTests.Build.cs)"]
        FlaxTestsTarget --> FlaxTests_exe_headless["FlaxTests.exe -headless"]
    end

    subgraph "CD Pipeline"
        CallBuildTool --> PackageEditor_bat["PackageEditor.bat/sh"]
        PackageEditor_bat --> Editor_zip["Editor.zip"]
        Editor_zip --> GitHub_Artifacts["GitHub Artifacts"]
    end

    FlaxTests_exe_headless -- "Success" --> PackageEditor_bat
```

**Sources:** [.github/workflows/tests.yml:37-43](), [.github/workflows/cd.yml:41-46](), [Source/FlaxTests.Build.cs]().

### Additional Test Files
- **TestCollections**: Validates the integrity of `Array`, `Dictionary`, and `HashSet` in both native and managed environments.
- **TestNetworking**: Tests the `NetworkReplicator` and RPC systems.
- **TestPrefabs**: Validates prefab instantiation and property overriding.
- **TestDebugCommands**: Validates `API_CLASS(Static, Attributes="DebugCommand")` parsing and execution [Source/Engine/Tests/TestScripting.h:213-231]().

**Sources:** [Source/Engine/Tests/TestScripting.h:1-232](), [Source/Engine/Tests/TestScripting.cpp:1-171](), [Source/Engine/Tests/TestScripting.cs:1-180]().

---

# Page: Profiling and Debugging Tools

# Profiling and Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/GUI/ContextMenu/ContextMenuSingleSelectGroup.cs
- Source/Editor/GUI/Row.cs
- Source/Editor/GUI/ToolStripButton.cs
- Source/Editor/Modules/SourceCodeEditing/CodeDocsModule.cs
- Source/Editor/Options/ThemeOptions.cs
- Source/Editor/Viewport/Widgets/ViewportWidgetButton.cs
- Source/Editor/Windows/DebugLogWindow.cs
- Source/Editor/Windows/OutputLogWindow.cs
- Source/Editor/Windows/Profiler/Assets.cs
- Source/Editor/Windows/Profiler/CPU.cs
- Source/Editor/Windows/Profiler/GPU.cs
- Source/Editor/Windows/Profiler/Memory.cs
- Source/Editor/Windows/Profiler/MemoryGPU.cs
- Source/Editor/Windows/Profiler/Network.cs
- Source/Editor/Windows/Profiler/ProfilerMode.cs
- Source/Editor/Windows/Profiler/ProfilerWindow.cs
- Source/Editor/Windows/Profiler/SamplesBuffer.cs
- Source/Editor/Windows/Profiler/SingleChart.cs
- Source/Editor/Windows/Profiler/Timeline.cs
- Source/Engine/Core/Formatting.h
- Source/Engine/Debug/Debug.Build.cs
- Source/Engine/Debug/DebugCommands.cpp
- Source/Engine/Debug/DebugCommands.cs
- Source/Engine/Debug/DebugCommands.h
- Source/Engine/Graphics/GPUContext.cpp
- Source/Engine/Graphics/Graphics.Build.cs
- Source/Engine/GraphicsDevice/DirectX/DX11/GPUSwapChainDX11.cpp
- Source/Engine/GraphicsDevice/DirectX/DX12/CommandQueueDX12.cpp
- Source/Engine/GraphicsDevice/DirectX/DX12/CommandSignatureDX12.h
- Source/Engine/GraphicsDevice/DirectX/DX12/GPUSwapChainDX12.cpp
- Source/Engine/GraphicsDevice/DirectX/RenderToolsDX.h
- Source/Engine/Networking/NetworkStats.h
- Source/Engine/Profiler/Profiler.Build.cs
- Source/Engine/Profiler/ProfilerMemory.cpp
- Source/Engine/Profiler/ProfilerMemory.h
- Source/Engine/Tests/TestLocalization.cpp
- Source/Platforms/Mac/Binaries/ThirdParty/ARM64/libastcenc.a
- Source/Platforms/Mac/Binaries/ThirdParty/x64/libastcenc.a
- Source/ThirdParty/astc/LICENSE.txt
- Source/ThirdParty/concurrentqueue.h
- Source/ThirdParty/fmt/core.h
- Source/ThirdParty/fmt/format-inl.h
- Source/ThirdParty/fmt/format.cpp
- Source/ThirdParty/fmt/format.h
- Source/ThirdParty/fmt/ostream.h
- Source/ThirdParty/tracy/TracyClient.cpp
- Source/ThirdParty/tracy/client/TracyProfiler.cpp
- Source/ThirdParty/tracy/common/TracyAlloc.hpp
- Source/ThirdParty/tracy/common/TracySocket.cpp
- Source/ThirdParty/tracy/common/TracySystem.cpp
- Source/ThirdParty/tracy/tracy.Build.cs
- Source/ThirdParty/tracy/tracy/Tracy.hpp

</details>



Flax Engine provides a comprehensive suite of tools for monitoring performance, inspecting engine state, and visualizing debug data. These tools span from low-level C++ profiling hooks to high-level Editor windows for analyzing CPU, GPU, Memory, and Network usage.

## Profiler System

The Profiler system is the primary infrastructure for gathering performance metrics. It consists of several specialized profilers that collect data per frame, which is then visualized in the Editor's **Profiler Window**.

### CPU Profiler
The CPU profiler tracks execution time across different threads. It uses a hierarchical event system to measure function durations and overhead.
*   **Data Collection**: Managed via `ProfilerCPU` (Native) and exposed to the Editor. The `ProfilerCPU::Event` struct contains the event name and timing data [Source/Editor/Windows/Profiler/CPU.cs:14-36]().
*   **Visualization**: The `CPU` class in the Editor handles the logic for the CPU profiling mode, utilizing a `Timeline` and a `Table` to display nested profile events [Source/Editor/Windows/Profiler/CPU.cs:46-55]().
*   **Implementation**: It uses `SamplesBuffer<ProfilingTools.ThreadStats[]>` to store historical data and `ProfilingTools.GetEventsCPU()` to gather thread statistics [Source/Editor/Windows/Profiler/CPU.cs:191-202]().

### GPU Profiler
Tracks GPU-side performance, measuring the time taken by various rendering passes (e.g., GBuffer, Shadows, Post Processing).
*   **Implementation**: The `GPU` class in `Source/Editor/Windows/Profiler/GPU.cs` handles the display of GPU performance data.
*   **Functionality**: It captures GPU timer queries to provide accurate millisecond timings for draw calls and compute dispatches. The `ProfilerGPU::Event` struct contains GPU time, draw calls, triangles, and vertices [Source/Editor/Windows/Profiler/GPU.cs:114-148](). The `MemoryGPU` mode specifically tracks `GPUResource` allocations, categorizing them by `ResourceTypes` (e.g., `Texture`, `Buffer`) and reporting usage in bytes [Source/Editor/Windows/Profiler/MemoryGPU.cs:22-45]().

### Memory and Network Profilers
*   **Memory Profiler**: Tracks allocations, deallocations, and total memory usage across different heaps. The native `ProfilerMemory` tracks memory in specific `Groups` (e.g., `TotalTracked`, `Physics`, `Scripting`) [Source/Engine/Profiler/ProfilerMemory.h:21-184](). It includes specialized views for Asset memory [Source/Editor/Windows/Profiler/Assets.cs]() and general system memory [Source/Editor/Windows/Profiler/Memory.cs](). The `ProfilerMemory` system uses `GroupMemory` and `GroupMemoryCount` arrays to store current and peak memory usage per group [Source/Engine/Profiler/ProfilerMemory.cpp:104-106]().
*   **Network Profiler**: Monitors incoming and outgoing traffic, RPC calls, and replication performance [Source/Editor/Windows/Profiler/Network.cs](). It displays statistics like `BytesSent`, `BytesReceived`, `RPCCalls`, and `ReplicatedObjects` [Source/Engine/Networking/NetworkStats.h]().

### Profiler UI Architecture
The Editor's Profiler UI is built around the `ProfilerWindow` and various `ProfilerMode` implementations.

| Component | Description |
| :--- | :--- |
| `ProfilerWindow` | The main container window that manages different profiling modes and frame selection. It provides controls for live recording, clearing data, and navigating frames [Source/Editor/Windows/Profiler/ProfilerWindow.cs:18-80](). |
| `ProfilerMode` | Base class for specific profiler views (CPU, GPU, etc.). Each mode implements `Clear()` and `Update()` to process new profiling data and `UpdateView()` to refresh its display [Source/Editor/Windows/Profiler/ProfilerMode.cs](). |
| `SingleChart` | A UI control used to render performance graphs over time, displaying a series of samples [Source/Editor/Windows/Profiler/SingleChart.cs](). |
| `Timeline` | A specialized control for viewing hierarchical CPU/GPU events, showing event durations and nesting [Source/Editor/Windows/Profiler/Timeline.cs](). |
| `Table` | A UI control used to display tabular data, often used to list profiling events with various metrics [Source/Editor/Windows/Profiler/CPU.cs:107-157](). |
| `SamplesBuffer<T>` | A generic circular buffer used to store historical profiling data for multiple frames [Source/Editor/Windows/Profiler/SamplesBuffer.cs](). |

Sources: [Source/Editor/Windows/Profiler/CPU.cs:14-202](), [Source/Editor/Windows/Profiler/GPU.cs:114-148](), [Source/Editor/Windows/Profiler/MemoryGPU.cs:22-45](), [Source/Engine/Profiler/ProfilerMemory.h:21-184](), [Source/Engine/Profiler/ProfilerMemory.cpp:104-106](), [Source/Editor/Windows/Profiler/ProfilerWindow.cs:18-80]().

## Tracy Integration

For deep technical analysis, Flax integrates **Tracy**, a high-performance frame profiler.
*   **Build Integration**: Enabled via the build system in `Source/ThirdParty/tracy/tracy.Build.cs` and `Source/Engine/Profiler/Profiler.Build.cs`. GPU profiling with Tracy is enabled by defining `GPU_ENABLE_TRACY` if `tracy.GPU` is true [Source/Engine/Graphics/Graphics.Build.cs:18-22]().
*   **Native Client**: The engine includes the Tracy client code [Source/ThirdParty/tracy/client/TracyProfiler.cpp]() to send telemetry data to the external Tracy server application.
*   **Memory Plots**: The engine can send memory usage plots to Tracy by calling `TracyPlot` for specific memory groups, using their ANSI names [Source/Engine/Profiler/ProfilerMemory.cpp:167-175]().
*   **CPU Zones**: `PROFILE_CPU()` macro is used to define CPU profiling zones, which are then sent to Tracy [Source/Engine/Debug/DebugCommands.cpp:123]().
*   **GPU Zones**: GPU profiling zones are integrated into the graphics device backends, for example, in DirectX 11/12 swap chain presentations [Source/Engine/GraphicsDevice/DirectX/DX11/GPUSwapChainDX11.cpp:100](), [Source/Engine/GraphicsDevice/DirectX/DX12/GPUSwapChainDX12.cpp:100]().

Sources: [Source/ThirdParty/tracy/tracy.Build.cs](), [Source/Engine/Profiler/Profiler.Build.cs](), [Source/Engine/Graphics/Graphics.Build.cs:18-22](), [Source/Engine/Profiler/ProfilerMemory.cpp:167-175](), [Source/Engine/Debug/DebugCommands.cpp:123](), [Source/Engine/GraphicsDevice/DirectX/DX11/GPUSwapChainDX11.cpp:100](), [Source/Engine/GraphicsDevice/DirectX/DX12/GPUSwapChainDX12.cpp:100]().

## DebugDraw

`DebugDraw` is a global service used to render 3D shapes (lines, spheres, boxes, etc.) and text for debugging purposes. It is primarily used in the Editor and development builds.

### Implementation Details
*   **Vertex Structure**: Uses `DebugDraw::Vertex` containing a `Float3 Position` and `Color32 Color` [Source/Engine/Debug/DebugDraw.h:36-41]().
*   **Rendering**: Primitives are collected into buffers and rendered using a specialized shader `DebugDraw.shader` [Source/Shaders/DebugDraw.shader]().
*   **Depth Testing**: Supports toggling depth testing via `GPUPipelineState` descriptions [Source/Engine/Debug/DebugDraw.cpp:151-172]().
*   **Lifecycle**: Primitives can be drawn for a single frame or for a specified duration using the `TimeLeft` property [Source/Engine/Debug/DebugDraw.cpp:96, 113]().

### Key Functions
*   `DrawLine(start, end, color)`: Renders a line between two points.
*   `DrawSphere(sphere, color)`: Renders a wireframe sphere using a pre-calculated vertex cache [Source/Engine/Debug/DebugDraw.cpp:62-88]().
*   `DrawText(text, position, color)`: Renders 2D or 3D debug text [Source/Engine/Debug/DebugDraw.cpp:116-133]().
*   `DrawDebugPhysics(actor, view)`: Specialized call to draw physics-related shapes like colliders [Source/Engine/Debug/DebugDraw.h:112-116]().

### DebugDraw Data Flow
The following diagram illustrates how debug shapes move from a call site to the GPU.

Title: DebugDraw Rendering Pipeline
```mermaid
graph TD
    "CallSite[e.g. Actor::OnDebugDraw]" -- "DebugDraw::DrawLine()" --> "GlobalData[DebugDrawData]"
    "GlobalData[DebugDrawData]" -- "UpdateList()" --> "ActivePrims[Active Primitives]"
    "ActivePrims[Active Primitives]" -- "DebugDraw::Draw()" --> "GPUContext"
    "GPUContext" -- "Bind Shader" --> "DebugDraw.shader"
    "GPUContext" -- "Upload VB" --> "DynamicBuffer::Write()"
    "DynamicBuffer::Write()" --> "GPUDevice::Draw()"
```
Sources: [Source/Engine/Debug/DebugDraw.h:29-100](), [Source/Engine/Debug/DebugDraw.cpp:62-202](), [Source/Engine/Graphics/DynamicBuffer.h]().

## Debug Commands

The `DebugCommands` system allows users to execute logic via a command-line interface, typically accessed through the `OutputLogWindow`.

*   **Command Registration**: Commands are automatically discovered from `API_FUNCTION` or `API_FIELD` entries in the engine and game scripts. It uses `MField` and `MMethod` to identify parent classes and member names [Source/Engine/Debug/DebugCommands.cpp:44-53](). The `DebugCommands::Register()` method is used to add new commands [Source/Engine/Debug/DebugCommands.h:40-41]().
*   **Invocation**: The system parses string arguments and uses `BinaryModule::InvokeMethod` or `Module::SetFieldValue` to execute the command [Source/Engine/Debug/DebugCommands.cpp:180-198](). The `CommandData::Invoke()` method handles argument parsing and actual execution [Source/Engine/Debug/DebugCommands.cpp:121-193]().
*   **Pretty Printing**: Supports formatting complex return types like Arrays and Structures for the log using `CommandData::PrettyPrint()` [Source/Engine/Debug/DebugCommands.cpp:65-118]().
*   **Documentation**: Integrates with the `CodeDocsModule` in the Editor to pull XML documentation for command help text via `DebugCommands.GetXml()` [Source/Editor/Modules/SourceCodeEditing/CodeDocsModule.cs:58-62]().

Sources: [Source/Engine/Debug/DebugCommands.cpp:24-198](), [Source/Engine/Debug/DebugCommands.h:40-41](), [Source/Editor/Modules/SourceCodeEditing/CodeDocsModule.cs:58-62]().

## Logging Windows

The Editor provides two primary windows for log output:

### Output Log Window
Displays the raw engine log output (`LOG` macro in C++, `Debug.Log` in C#).
*   **Command Line**: Includes a `CommandLineBox` for executing `DebugCommands`. This custom `TextBox` handles command history, auto-completion, and execution [Source/Editor/Windows/OutputLogWindow.cs:130-199]().
*   **Rich Text**: Uses `OutputTextBox` to support clickable links (e.g., clicking a file path opens the code editor). The `TextBlockTag` struct is used to store information about code locations, allowing `OnMouseDoubleClick` to open files [Source/Editor/Windows/OutputLogWindow.cs:47-57, 105-120]().
*   **Log Entry Structure**: Each log message is stored as an `Entry` struct containing `Level`, `Time`, and `Message` [Source/Editor/Windows/OutputLogWindow.cs:29-45]().

### Debug Log Window
A high-level view that groups logs into **Errors**, **Warnings**, and **Info**.
*   **Log Entries**: Each entry is represented by a `LogEntry` control, storing a `LogEntryDescription` and optional context. It displays an icon, title, and count for collapsed logs [Source/Editor/Windows/DebugLogWindow.cs:70-189]().
*   **Context Linking**: Supports `ContextObject` (Guid), allowing users to click a log entry to select the actor or asset that produced it in the Editor. The `LogEntryDescription` struct holds `ContextObject`, `LocationFile`, and `LocationLine` [Source/Editor/Windows/DebugLogWindow.cs:28-60]().
*   **Filtering and Collapsing**: Provides options to filter logs by type (Error, Warning, Info) and to collapse identical log messages [Source/Editor/Windows/DebugLogWindow.cs:63-68]().

Title: Logging System Code Entities
```mermaid
graph LR
    subgraph "Native Core"
        "Log::Write()[Source/Engine/Core/Log.h]" --> "LogHandlers"
    end
    
    subgraph "Editor UI"
        "LogHandlers" -- "Event" --> "OutputLogWindow[Source/Editor/Windows/OutputLogWindow.cs]"
        "OutputLogWindow[Source/Editor/Windows/OutputLogWindow.cs]" --> "OutputTextBox"
        "OutputTextBox" -- "DoubleClick" --> "CodeEditingModule::OpenFile()"
        "OutputLogWindow[Source/Editor/Windows/OutputLogWindow.cs]" --> "CommandLineBox"
        "CommandLineBox" -- "Execute" --> "DebugCommands::Run()"
        
        "LogHandlers" -- "Event" --> "DebugLogWindow[Source/Editor/Windows/DebugLogWindow.cs]"
        "DebugLogWindow[Source/Editor/Windows/DebugLogWindow.cs]" --> "LogEntry"
        "LogEntry" -- "Selection" --> "Editor::Instance::SceneEditing::Select()"
    end
```

Sources: [Source/Editor/Windows/OutputLogWindow.cs:29-199](), [Source/Editor/Windows/DebugLogWindow.cs:28-189](), [Source/Engine/Debug/DebugCommands.cpp:56-60]().

---

# Page: Threading and Job System

# Threading and Job System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Core/Collections/Sorting.cpp
- Source/Engine/Profiler/ProfilerCPU.cpp
- Source/Engine/Profiler/ProfilerCPU.h
- Source/Engine/Profiler/ProfilerGPU.cpp
- Source/Engine/Profiler/ProfilerGPU.h
- Source/Engine/Profiler/ProfilingTools.cpp
- Source/Engine/Profiler/ProfilingTools.h
- Source/Engine/Profiler/RenderStats.h
- Source/Engine/Threading/JobSystem.cpp
- Source/Engine/Threading/JobSystem.h
- Source/Engine/Threading/TaskGraph.cpp
- Source/Engine/Threading/TaskGraph.h
- Source/Engine/Threading/ThreadLocal.h
- Source/Engine/Threading/ThreadPool.cpp

</details>



Flax Engine utilizes a multi-layered threading architecture designed to maximize CPU utilization across various workloads. This includes a lightweight **JobSystem** for fine-grained parallel tasks, a **ThreadPool** for long-running background tasks, and a **TaskGraph** for high-level system dependencies.

## Job System

The `JobSystem` is a lightweight multi-threaded scheduler that uses a pool of worker threads to execute small, parallelizable chunks of work. It is designed for high-performance data processing where a single large task can be split into many smaller indices.

### Job Dispatching and Context
When a job is dispatched via `JobSystem::Dispatch`, the engine creates a `JobContext` [Source/Engine/Threading/JobSystem.cpp:35-53](). This context tracks the progress of a specific batch of jobs using atomic counters:
*   `JobIndex`: The next index to be processed by an available thread [Source/Engine/Threading/JobSystem.cpp:38]().
*   `JobsLeft`: The number of remaining indices to complete [Source/Engine/Threading/JobSystem.cpp:40]().
*   `DependenciesLeft`: Tracks how many prerequisite job labels must finish before this context can start [Source/Engine/Threading/JobSystem.cpp:46]().

### Worker Threads
The system initializes worker threads based on the logical processor count [Source/Engine/Threading/JobSystem.cpp:108-117](). Each `JobSystemThread` runs a loop that attempts to "steal" work from the global `JobContexts` ring buffer [Source/Engine/Threading/JobSystem.cpp:156-202](). On C# enabled builds, these threads automatically attach to the Mono/CLR runtime to allow managed code execution within jobs [Source/Engine/Threading/JobSystem.cpp:208-214]().

#### Job System Execution Flow
The following diagram illustrates how the `JobSystem` manages worker threads and job contexts.

```mermaid
graph TD
    subgraph "Main/System Thread"
        Dispatch["JobSystem::Dispatch(job, count)"] --> AllocContext["Allocate JobContext from Ring Buffer"]
        AllocContext --> SetAtomic["Set JobIndex=0, JobsLeft=count"]
        SetAtomic --> Notify["JobsSignal.NotifyAll()"]
        Wait["JobSystem::Wait(label)"] --> WaitSignal["WaitSignal.Wait()"]
    end

    subgraph "JobSystem Worker Threads"
        ThreadLoop["JobSystemThread::Run()"] --> WaitJobsSignal["JobsSignal.Wait()"]
        WaitJobsSignal --> Acquire["Atomic Increment JobContext::JobIndex"]
        Acquire --> Execute["Invoke Job(index)"]
        Execute --> Finish["Atomic Decrement JobContext::JobsLeft"]
        Finish --> CheckDone{"JobsLeft == 0?"}
        CheckDone -- "Yes" --> SignalDependants["Signal Dependant Jobs"]
        SignalDependants --> NotifyWaitSignal["WaitSignal.NotifyAll()"]
        CheckDone -- "No" --> Acquire
        SignalDependants --> WaitJobsSignal
    end
```
Sources: [Source/Engine/Threading/JobSystem.cpp:149-230](), [Source/Engine/Threading/JobSystem.h:13-61]()

## Task Graph

The `TaskGraph` provides a high-level abstraction for scheduling systems with complex dependencies. It is used to organize engine-level updates (like Rendering or Physics) that must occur in a specific order but can internally dispatch parallel work.

### TaskGraphSystem
A `TaskGraphSystem` represents a single node in the execution graph. It can define dependencies on other systems via `AddDependency` [Source/Engine/Threading/TaskGraph.cpp:29-36](). Systems also have an `Order` field for sorting within the same dependency level [Source/Engine/Threading/TaskGraph.h:25]().

### Execution Pipeline
The `TaskGraph::Execute` function performs a topological sort and execution of the systems:
1.  **PreExecute**: Synchronous initialization [Source/Engine/Threading/TaskGraph.cpp:85-86]().
2.  **Dependency Resolution**: Identifies systems whose dependencies have finished [Source/Engine/Threading/TaskGraph.cpp:95-112]().
3.  **Execute**: Invokes the system logic, which typically calls `DispatchJob` to fill the `JobSystem` [Source/Engine/Threading/TaskGraph.cpp:122-127]().
4.  **Wait**: Blocks until all async jobs dispatched by the current batch of systems are complete [Source/Engine/Threading/TaskGraph.cpp:131-134]().
5.  **PostExecute**: Synchronous cleanup [Source/Engine/Threading/TaskGraph.cpp:136-137]().

Sources: [Source/Engine/Threading/TaskGraph.cpp:80-138](), [Source/Engine/Threading/TaskGraph.h:64-104]()

## Thread Pool

While the `JobSystem` is for short-lived tasks, the `ThreadPool` is designed for general-purpose background tasks via `ThreadPoolTask`.

*   **Initialization**: Spawns a fixed number of worker threads (typically `ProcessorCoreCount - 1`) [Source/Engine/Threading/ThreadPool.cpp:72-87]().
*   **Task Queue**: Uses a `ConcurrentTaskQueue<ThreadPoolTask>` to store pending work [Source/Engine/Threading/ThreadPool.cpp:41]().
*   **Worker Logic**: Threads wait on a `ConditionVariable` and dequeue tasks to call `task->Execute()` [Source/Engine/Threading/ThreadPool.cpp:126-143]().

Sources: [Source/Engine/Threading/ThreadPool.cpp:32-145]()

## Thread Local Storage

The engine provides a `ThreadLocal<T>` template for per-thread data storage. This is used extensively in systems like the `Sorting` utility to avoid mutex contention during frequent operations.

### Implementation Details
*   **Static Buckets**: Uses a fixed-size array of buckets indexed by a hash of the `ThreadID` [Source/Engine/Threading/ThreadLocal.h:21-27]().
*   **Dynamic Buckets**: On desktop platforms, if the static capacity is exceeded, it allocates dynamic buckets to prevent overflow [Source/Engine/Threading/ThreadLocal.h:28-31]().
*   **POD Requirement**: `ThreadLocal` is optimized for Plain Old Data (POD) types and uses `Platform::InterlockedCompareExchange` for thread-safe bucket acquisition [Source/Engine/Threading/ThreadLocal.h:108-157]().

Sources: [Source/Engine/Threading/ThreadLocal.h:15-158](), [Source/Engine/Core/Collections/Sorting.cpp:7-16]()

## Engine Subsystem Threading

The engine distributes specific workloads across specialized threads or the Job System:

| Subsystem | Threading Strategy | Key Entities |
| :--- | :--- | :--- |
| **Content Loading** | Dedicated `LoadingThread` workers. | `LoadingThread`, `ContentLoadTask` |
| **Rendering** | Main thread collects commands; GPU context executes. | `RenderTask`, `GPUDevice` |
| **Physics** | Internal PhysX threading + JobSystem queries. | `PhysicsBackend`, `JobSystem` |
| **Scripting** | C# threads attached to JobSystem workers. | `MCore::Thread::Attach` |
| **Main Loop** | Single-threaded simulation control. | `IsInMainThread()` |

### Code Entity Mapping
The following diagram maps high-level threading concepts to their specific implementation classes and files.

```mermaid
classDiagram
    class IRunnable {
        <<interface>>
        +Run()* int32
        +Exit()
    }
    
    class JobSystemThread {
        +Run() int32
    }
    
    class LoadingThread {
        +Run() int32
        +NotifyExit()
    }
    
    class SimpleRunnable {
        +OnWork Delegate
    }

    class ThreadPool {
        +ThreadProc()$ int32
    }

    IRunnable <|-- JobSystemThread : "Source/Engine/Threading/JobSystem.cpp"
    IRunnable <|-- LoadingThread : "Source/Engine/Content/Loading/LoadingThread.h"
    IRunnable <|-- SimpleRunnable : "Source/Engine/Threading/SimpleRunnable.h"
    SimpleRunnable ..> ThreadPool : "Uses ThreadProc"
    
    class TaskGraph {
        +Execute()
        +DispatchJob()
    }
    
    class JobSystem {
        +Dispatch()$
        +Wait()$
    }
    
    TaskGraph ..> JobSystem : "Schedules work via"
```
Sources: [Source/Engine/Threading/JobSystem.cpp:55-73](), [Source/Engine/Threading/ThreadPool.cpp:78-80](), [Source/Engine/Threading/TaskGraph.cpp:140-145](), [Source/Engine/Content/Loading/LoadingThread.h:10-50]()

### Content Loading Threads
The number of dedicated loading threads is determined by `LOADING_THREAD_PER_LOGICAL_CORE` (defaulting to 0.5 per core) [Source/Engine/Content/Config.h:8-10](). These threads specifically handle resource streaming and deserialization via `LoadingThread::Run` to prevent hitching the main simulation or rendering loops [Source/Engine/Content/Loading/LoadingThread.h:43-50]().

Sources: [Source/Engine/Content/Config.h:8-10](), [Source/Engine/Content/Loading/LoadingThread.h:43-50]()

---

# Page: Editor Scripting and Code Editors

# Editor Scripting and Code Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- AGENTS.md
- Source/Editor/Content/Import/AudioImportSettings.cs
- Source/Editor/Content/Import/TextureImportEntry.cs
- Source/Editor/Content/Items/VisualScriptItem.cs
- Source/Editor/CustomEditors/CustomEditorsUtil.cs
- Source/Editor/GUI/ToolStrip.cs
- Source/Editor/Modules/SourceCodeEditing/CodeEditingModule.cs
- Source/Editor/Modules/SourceCodeEditing/DefaultSourceCodeEditor.cs
- Source/Editor/Modules/SourceCodeEditing/InBuildSourceCodeEditor.cs
- Source/Editor/Options/OptionsModule.cs
- Source/Editor/Scripting/CodeEditor.cpp
- Source/Editor/Scripting/CodeEditor.h
- Source/Editor/Scripting/CodeEditors/CLionCodeEditor.cpp
- Source/Editor/Scripting/CodeEditors/CLionCodeEditor.h
- Source/Editor/Scripting/CodeEditors/RiderCodeEditor.cpp
- Source/Editor/Scripting/CodeEditors/RiderCodeEditor.h
- Source/Editor/Scripting/CodeEditors/SystemDefaultCodeEditor.cpp
- Source/Editor/Scripting/CodeEditors/VisualStudio/VisualStudioConnection.cpp
- Source/Editor/Scripting/CodeEditors/VisualStudio/VisualStudioEditor.cpp
- Source/Editor/Scripting/CodeEditors/VisualStudio/VisualStudioEditor.h
- Source/Editor/Scripting/CodeEditors/VisualStudioCodeEditor.cpp
- Source/Editor/Scripting/CodeEditors/VisualStudioCodeEditor.h
- Source/Editor/Scripting/ScriptType.Custom.cs
- Source/Editor/Scripting/ScriptType.Interfaces.cs
- Source/Editor/Scripting/ScriptType.cs
- Source/Editor/Scripting/ScriptsBuilder.cpp
- Source/Editor/Scripting/ScriptsBuilder.h
- Source/Editor/Scripting/TypeUtils.cs
- Source/Editor/Surface/AttributesEditor.cs
- Source/Editor/Surface/SurfaceMeta.cs
- Source/Editor/Windows/ToolboxWindow.cs
- Source/Engine/Animations/AnimationGraph.cs
- Source/Engine/ContentImporters/ImportAudio.cpp
- Source/Engine/ContentImporters/ImportAudio.h
- Source/Engine/Core/Config/LayersAndTagsSettings.cs
- Source/Engine/Engine/DebugLogHandler.cs
- Source/Engine/Scripting/Attributes/Editor/ButtonAttribute.cs
- Source/Engine/Scripting/Scripting.cs
- Source/Engine/Tools/AudioTool/AudioTool.cpp
- Source/Engine/Tools/AudioTool/AudioTool.h
- Source/Engine/Tools/AudioTool/OggVorbisDecoder.cpp
- Source/Engine/Tools/AudioTool/OggVorbisDecoder.h
- Source/Engine/UI/GUI/Style.cs
- Source/Tools/Flax.Build/Projects/CMake/CMakeProjectGenerator.cs

</details>



This section documents the infrastructure enabling extensible editor functionality through scripting and the integration of external development environments. It covers the unified reflection system, C# compilation pipeline, code editor providers, and the configuration modules that manage editor preferences.

## ScriptType and Reflection System

Flax Engine uses a unified reflection wrapper called `ScriptType` to bridge different scripting backends (Native C++, Managed C#, and Visual Script). This allows editor tools like the Properties Window or Toolbox to treat all scriptable objects uniformly.

### ScriptType and ScriptMemberInfo
`ScriptType` acts as a handle to a type definition regardless of its origin [Source/Editor/Scripting/ScriptType.cs:63-67](). It provides a common interface for:
- Creating instances via `CreateInstance` [Source/Editor/Scripting/ScriptType.cs:300]().
- Checking inheritance and assignment via `IsAssignableFrom` [Source/Editor/Scripting/ScriptType.cs:304]().
- Querying members (fields, properties, methods) via `ScriptMemberInfo` [Source/Editor/Scripting/ScriptType.cs:63-67]().

`ScriptMemberInfo` abstracts access to members, supporting metadata tokens for consistent sorting in the UI [Source/Editor/Scripting/ScriptType.cs:95-111](). It handles access modifiers (`IsPublic`) and scope (`IsStatic`) across different script types [Source/Editor/Scripting/ScriptType.cs:116-152]().

### TypeUtils
`TypeUtils` provides static utility functions for type discovery and manipulation. It maintains a `CustomTypes` list allowing external scripting languages to inject type information into the editor [Source/Editor/Scripting/TypeUtils.cs:18-19]().

| Function | Description |
| :--- | :--- |
| `GetObjectType(object)` | Resolves the `ScriptType` for any object, handling unmanaged pointers for native objects [Source/Editor/Scripting/TypeUtils.cs:25-34](). |
| `GetDerivedTypes` | Recursively finds all types inheriting from a base type across all loaded assemblies [Source/Editor/Scripting/TypeUtils.cs:136-139](). |
| `GetDefaultValue` | Returns the engine-specific default value for a type (e.g., `Quaternion.Identity`, `Transform.Identity`) [Source/Editor/Scripting/TypeUtils.cs:83-102](). |
| `GetTypeDisplayName` | Returns a simplified name for UI display, handling generics like `Dictionary<K,V>` [Source/Editor/Scripting/TypeUtils.cs:41-76](). |

**Sources:** [Source/Editor/Scripting/ScriptType.cs](), [Source/Editor/Scripting/TypeUtils.cs](), [Source/Editor/CustomEditors/CustomEditorsUtil.cs]()

## ScriptsBuilder and Compilation

The `ScriptsBuilder` class manages the lifecycle of C# script compilation and hot-reloading within the editor. It monitors source directories using `FileSystemWatcher` to detect changes in `.cs`, `.cpp`, or `.h` files [Source/Editor/Scripting/ScriptsBuilder.cpp:119-134]().

### Reload Pipeline
When scripts are modified, `ScriptsBuilder` triggers a reload sequence. Other editor modules subscribe to these events to clean up references to types that are about to be unloaded.

1.  **ScriptsReloadBegin**: Triggered before assembly unloading. The engine clears tooltips and UI caches to prevent reference leaks [Source/Engine/Scripting/Scripting.cs:186-190]().
2.  **ScriptsReload**: Modules like `SpawnTab` dispose of children that reference game types [Source/Editor/Windows/ToolboxWindow.cs:199-204]().
3.  **ScriptsReloadEnd**: Triggered after new assemblies are loaded and the internal state is restored [Source/Engine/Scripting/Scripting.cs:192-195]().

### Build Tool Integration
`ScriptsBuilder` invokes `Flax.Build` to perform the actual compilation [Source/Editor/Scripting/ScriptsBuilder.cpp:142-149](). It tracks the number of compilations and whether the last build succeeded [Source/Editor/Scripting/ScriptsBuilder.cpp:136-154]().

**Sources:** [Source/Engine/Scripting/Scripting.cs](), [Source/Editor/Windows/ToolboxWindow.cs](), [Source/Editor/Scripting/ScriptsBuilder.cpp]()

## Code Editor Integrations

The editor supports multiple IDEs through the `CodeEditor` abstraction. Each implementation handles project file generation and file opening. The `CodeEditingModule` manages the registration and selection of these editors [Source/Editor/Modules/SourceCodeEditing/CodeEditingModule.cs:94-141]().

### Supported Editors
- **Visual Studio**: Integrated via `VisualStudioEditor`.
- **Rider**: Implemented in `RiderCodeEditor`. It searches the Windows Registry or macOS application paths for JetBrains Rider installations by parsing `product-info.json` [Source/Editor/Scripting/CodeEditors/RiderCodeEditor.cpp:41-82]().
- **VS Code**: Implemented in `VisualStudioCodeEditor`. It supports both standard and Insiders versions and handles Flatpak installations on Linux [Source/Editor/Scripting/CodeEditors/VisualStudioCodeEditor.cpp:20-90]().

### Editor Discovery and Invocation
The following diagram illustrates how the editor identifies and launches an external code editor (using VS Code as an example).

**Code Editor Discovery and Launch Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User clicks 'Open Script'"]
        SearchFS["Search Filesystem/Registry"]
        GenProj["Generate .sln / .csproj"]
    end

    subgraph "Code Entity Space"
        VSC["VisualStudioCodeEditor"]
        ScriptsBuilder["ScriptsBuilder::GenerateProject"]
        FindEditors["VisualStudioCodeEditor::FindEditors"]
        OpenFile["VisualStudioCodeEditor::OpenFile"]
        Proc["Platform::CreateProcess"]
    end

    UserAction --> OpenFile
    SearchFS --> FindEditors
    FindEditors --> VSC
    OpenFile --> ScriptsBuilder
    ScriptsBuilder --> GenProj
    OpenFile --> Proc
```

**Sources:** [Source/Editor/Scripting/CodeEditors/VisualStudioCodeEditor.cpp](), [Source/Editor/Scripting/CodeEditors/RiderCodeEditor.cpp](), [Source/Editor/Modules/SourceCodeEditing/CodeEditingModule.cs]()

## Toolbox and Spawn System

The `ToolboxWindow` (specifically the `SpawnTab`) provides the UI for spawning actors and prefabs. It uses the reflection system to categorize available types.

### SpawnTab Implementation
- **Filtering**: Uses a `SearchFilter` mask to toggle between UI, Actors, and Primitives [Source/Editor/Windows/ToolboxWindow.cs:103-110]().
- **Search**: The `SearchBox` filters a tree of `ScriptTypeItem` nodes [Source/Editor/Windows/ToolboxWindow.cs:157-163]().
- **Tooltips**: Fetches documentation via `Editor.Instance.CodeDocs.GetTooltip(_type)` [Source/Editor/Windows/ToolboxWindow.cs:97]().
- **Drag and Drop**: Items wrap `DragData` containing the type info, which the Viewport uses to spawn objects [Source/Editor/Windows/ToolboxWindow.cs:66-70]().

**Sources:** [Source/Editor/Windows/ToolboxWindow.cs]()

## Options and Preferences

The `OptionsModule` manages editor-wide settings and allows plugins to register custom settings.

### Editor Options Lifecycle
Settings are stored as JSON in the local cache [Source/Editor/Options/OptionsModule.cs:56]().

1.  **Initialization**: `OptionsModule` sets a very low `InitOrder` (-10,000,000) to ensure preferences are loaded before other modules initialize [Source/Editor/Options/OptionsModule.cs:54]().
2.  **Loading**: Uses `JsonAsset` to deserialize `EditorOptions`. It automatically handles missing custom options by populating them with defaults from registered factories [Source/Editor/Options/OptionsModule.cs:107-128]().
3.  **Application**: When options change, the `OptionsChanged` event is fired, and the engine updates global states like `Platform.CustomDpiScale` [Source/Editor/Options/OptionsModule.cs:132-135]().

### Custom Settings
External modules can register their own settings objects using `AddCustomSettings(name, factory)` [Source/Editor/Options/OptionsModule.cs:64-76](). This persists custom plugin data within the main `EditorOptions.json` file.

**Editor Options Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Disk["JSON File on Disk"]
        Mem["Live Editor Settings"]
        Ext["Plugin Settings"]
    end

    subgraph "Code Entity Space"
        OM["OptionsModule"]
        EO["EditorOptions"]
        JSON["JsonSerializer"]
        CS["OptionsModule::AddCustomSettings"]
    end

    Disk -- "Load()" --> OM
    OM -- "Deserialize" --> JSON
    JSON --> EO
    EO --> Mem
    Ext -- "Register" --> CS
    CS -- "Inject" --> EO
    Mem -- "Apply()" --> OM
    OM -- "Save()" --> Disk
```

**Sources:** [Source/Editor/Options/OptionsModule.cs](), [Source/Editor/Modules/SourceCodeEditing/CodeEditingModule.cs]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/MaterialTemplates/Decal.shader
- Source/Editor/SceneGraph/Actors/BoxColliderNode.cs
- Source/Editor/SceneGraph/Actors/SpriteRenderNode.cs
- Source/Editor/SceneGraph/Actors/TextRenderNode.cs
- Source/Editor/Surface/Archetypes/Animation.StateMachine.cs
- Source/Editor/Surface/Archetypes/Material.cs
- Source/Editor/Surface/Archetypes/Tools.cs
- Source/Editor/Surface/Constants.cs
- Source/Editor/Surface/Elements/Box.cs
- Source/Editor/Surface/Elements/InputBox.cs
- Source/Editor/Surface/Elements/OutputBox.cs
- Source/Editor/Surface/ParticleEmitterSurface.cs
- Source/Editor/Surface/ResizableSurfaceNode.cs
- Source/Editor/Surface/SurfaceComment.cs
- Source/Editor/Surface/SurfaceNode.cs
- Source/Editor/Surface/SurfaceRootControl.cs
- Source/Editor/Surface/SurfaceStyle.cs
- Source/Editor/Surface/VisjectSurface.CopyPaste.cs
- Source/Editor/Surface/VisjectSurface.DragDrop.cs
- Source/Editor/Surface/VisjectSurface.Draw.cs
- Source/Editor/Surface/VisjectSurface.Input.cs
- Source/Editor/Surface/VisjectSurface.cs
- Source/Editor/Surface/VisjectSurfaceContext.cs
- Source/Editor/Utilities/EditorScene.cpp
- Source/Engine/Content/SceneReference.h
- Source/Engine/Core/Math/AABB.h
- Source/Engine/Core/Math/OrientedBoundingBox.cpp
- Source/Engine/Core/Math/OrientedBoundingBox.h
- Source/Engine/Core/Types/LayersMask.cs
- Source/Engine/Core/Types/LayersMask.h
- Source/Engine/Engine/NativeInterop.Invoker.cs
- Source/Engine/Engine/NativeInterop.Managed.cs
- Source/Engine/Engine/NativeInterop.Marshallers.cs
- Source/Engine/Engine/NativeInterop.Unmanaged.cs
- Source/Engine/Engine/NativeInterop.cs
- Source/Engine/Engine/SceneReference.cs
- Source/Engine/Level/Actor.cpp
- Source/Engine/Level/Actor.cs
- Source/Engine/Level/Actor.h
- Source/Engine/Level/Level.cpp
- Source/Engine/Level/Level.cs
- Source/Engine/Level/Level.h
- Source/Engine/Level/Scene/Scene.cpp
- Source/Engine/Level/Scene/Scene.h
- Source/Engine/Level/Scene/SceneCSGData.h
- Source/Engine/Level/Scene/SceneTicking.cpp
- Source/Engine/Level/Scene/SceneTicking.h
- Source/Engine/Level/SceneInfo.h
- Source/Engine/Particles/Graph/GPU/GPUParticles.cpp
- Source/Engine/Particles/Graph/GPU/GPUParticles.h
- Source/Engine/Particles/ParticleEffect.cpp
- Source/Engine/Particles/ParticleEffect.h
- Source/Engine/Particles/Particles.cpp
- Source/Engine/Particles/Particles.h
- Source/Engine/Renderer/RenderList.cpp
- Source/Engine/Renderer/RenderList.h
- Source/Engine/Renderer/Renderer.cpp
- Source/Engine/Scripting/BinaryModule.cpp
- Source/Engine/Scripting/BinaryModule.h
- Source/Engine/Scripting/ManagedCLR/MAssembly.h
- Source/Engine/Scripting/ManagedCLR/MClass.h
- Source/Engine/Scripting/ManagedCLR/MCore.cpp
- Source/Engine/Scripting/ManagedCLR/MCore.h
- Source/Engine/Scripting/ManagedCLR/MEvent.h
- Source/Engine/Scripting/ManagedCLR/MField.h
- Source/Engine/Scripting/ManagedCLR/MMethod.h
- Source/Engine/Scripting/ManagedCLR/MProperty.h
- Source/Engine/Scripting/Object.cs
- Source/Engine/Scripting/Runtime/DotNet.cpp
- Source/Engine/Scripting/Runtime/None.cpp
- Source/Engine/Scripting/Script.cpp
- Source/Engine/Scripting/Script.h
- Source/Engine/Scripting/Scripting.cpp
- Source/Engine/Scripting/Scripting.h
- Source/Engine/Scripting/ScriptingObject.cpp
- Source/Engine/Scripting/ScriptingObject.h
- Source/Engine/Scripting/ScriptingType.h
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp
- Source/Engine/UI/GUI/Special/RadialMenu.cs
- Source/Engine/UI/SpriteRender.cpp
- Source/Engine/UI/SpriteRender.h
- Source/Engine/UI/TextRender.h
- Source/Tools/Flax.Build/Build/Plugins/VisualScriptingPlugin.cs

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the Flax Engine. It provides a bridge between high-level engine jargon and the underlying implementation details.

## Core Engine Terms

### Actor
The fundamental object in a scene. Actors can represent physical objects, lights, cameras, or abstract logic. They form a hierarchy where children inherit the transform of their parent.
*   **Implementation:** `Actor` class in [Source/Engine/Level/Actor.h:26-27]().
*   **Lifecycle:** Managed by the `Level` system; initialization includes `OnEnable`, `BeginPlay`, and `EndPlay` [Source/Engine/Level/Actor.cpp:150-179]().

### ScriptingObject
The base class for all objects that can be exposed to the scripting layers (C# and Visual Script). It handles unique identification via `Guid` and provides the bridge for native/managed interoperability.
*   **Implementation:** `ScriptingObject` class in [Source/Engine/Scripting/ScriptingObject.h:11-11]().
*   **Identification:** Every object has a unique `Guid` [Source/Engine/Scripting/ScriptingObject.h:11-11]().

### Variant
A dynamic type container used to store various data types (int, float, Vector3, String, etc.) in a single structure. It is heavily used in serialization, visual scripting, and property inspection.
*   **Implementation:** `Variant` and `VariantType` in [Source/Engine/Core/Types/Variant.h:20-20]() and [Source/Engine/Core/Types/Variant.cpp:90-102]().
*   **Supported Types:** Includes engine types like `Vector3`, `Transform`, `Guid`, and `Asset` [Source/Engine/Core/Types/Variant.cpp:40-84]().

### Prefab
A template of an Actor (and its children/scripts) saved as an asset. Prefabs allow for reusable scene objects with support for "Prefab Links" to synchronize changes from the source asset to instances.
*   **Implementation:** `Prefab` class and `PrefabManager` in [Source/Engine/Level/Prefabs/PrefabManager.h:11-11]().
*   **Logic:** Synchronization logic is handled in `Prefab.Apply.cpp` [Source/Engine/Level/Prefabs/Prefab.Apply.cpp:75-103]().

Sources: [Source/Engine/Level/Actor.h:26-27](), [Source/Engine/Level/Actor.cpp:150-179](), [Source/Engine/Scripting/ScriptingObject.h:11-11](), [Source/Engine/Core/Types/Variant.h:20-20](), [Source/Engine/Core/Types/Variant.cpp:40-102](), [Source/Engine/Level/Prefabs/PrefabManager.h:11-11](), [Source/Engine/Level/Prefabs/Prefab.Apply.cpp:75-103]().

---

## Scripting & Interoperability Jargon

### NativeInterop
The bridge providing a Mono-like API for native C++ code to access the managed .NET runtime. It handles assembly loading, method invocation, and object creation.
*   **Implementation:** `NativeInterop` static class in [Source/Engine/Engine/NativeInterop.cs:28-28]().
*   **Functions:** Handles `ScriptingObject` creation and internal value setting [Source/Engine/Engine/NativeInterop.cs:119-144]().

### Bindings Generator
A tool within `Flax.Build` that parses C++ headers and generates glue code for C# and C++ to communicate. It looks for macros like `API_CLASS`, `API_FUNCTION`, and `API_PROPERTY`.
*   **Implementation:** `BindingsGenerator` in [Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs:12-12]().
*   **Logic:** Maps native types (e.g., `int32`) to managed types (e.g., `int`) [Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs:28-47]().

### ManagedHandle
A wrapper around a `GCHandle` used to pass references to managed objects into native code safely.
*   **Implementation:** `ManagedHandle` in [Source/Engine/Engine/NativeInterop.cs:34-35]().

Sources: [Source/Engine/Engine/NativeInterop.cs:28-28](), [Source/Engine/Engine/NativeInterop.cs:119-144](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs:12-12](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs:28-47](), [Source/Engine/Engine/NativeInterop.cs:34-35]().

---

## Systems Architecture Diagrams

### Scripting Object Bridge
The following diagram illustrates how a single logical object exists across the Native (C++) and Managed (C#) boundaries.

| Concept | Native Entity (C++) | Managed Entity (C#) |
| :--- | :--- | :--- |
| **Object Reference** | `ScriptingObject*` | `FlaxEngine.Object` |
| **Type Info** | `ScriptingType` | `System.Type` |
| **Handle** | `IntPtr` (Raw Pointer) | `ManagedHandle` |

**Data Flow: Native to Managed Invocation**
Title: "Native to Managed Method Call Pipeline"
```mermaid
graph TD
    subgraph "Native_Space_(C++)"
        A["Scripting::InvokeMethod"] --> B["MMethod::Invoke"]
        B --> C["CallStaticMethod<RetType, Args...>"]
    end

    subgraph "Interoperability_Layer"
        C --> D["NativeInterop.cs"]
    end

    subgraph "Managed_Space_(C#)"
        D --> E["MethodInfo.Invoke"]
        E --> F["User_Script_Logic"]
    end
```
Sources: [Source/Engine/Scripting/Scripting.cpp:26-26](), [Source/Engine/Engine/NativeInterop.cs:28-28](), [Source/Engine/Scripting/Runtime/DotNet.cpp:191-199](), [Source/Engine/Scripting/ManagedCLR/MMethod.h:1-1]().

---

## Physics & Animation Terms

### Physics Backend
An abstraction layer that allows the engine to interface with different physics engines (primarily NVIDIA PhysX).
*   **Implementation:** `PhysicsBackendPhysX` in [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:5-5]().
*   **Scene Management:** Handles `PxScene` and simulation stepping [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:82-113]().

### AnimGraph
A visual graph used to define complex animation blending, state machines, and inverse kinematics.
*   **Implementation:** `AnimGraph` class in [Source/Engine/Animations/Graph/AnimGraph.h:3-3]().
*   **Sampling:** Evaluates animation data per frame via `AnimSampleData` [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:14-32]().

### Multi-Blend
A node in the AnimGraph that blends multiple animations based on one or two input parameters (e.g., blending Walk/Run based on speed).
*   **Implementation:** `MultiBlendBucket` and `MultiBlendAnimData` in [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:34-41]().

Sources: [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:5-113](), [Source/Engine/Animations/Graph/AnimGraph.h:3-3](), [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:14-41]().

---

## Networking Jargon

### NetworkReplicator
The core system responsible for synchronizing `ScriptingObject` states across the network. It handles object spawning, despawning, and ownership.
*   **Implementation:** `NetworkReplicator` in [Source/Engine/Networking/NetworkReplicator.h:11-11]().
*   **Dirty Marking:** Objects are marked "dirty" when their state changes to trigger a sync [Source/Engine/Networking/NetworkReplicator.cpp:148-151]().

### RPC (Remote Procedure Call)
A mechanism to invoke a function on a remote machine (Server or Client).
*   **Implementation:** `NetworkRpcInfo` and `RpcSendItem` in [Source/Engine/Networking/NetworkReplicator.cpp:229-236]().

**Data Flow: Network Replication**
Title: "Network Object Replication Flow"
```mermaid
graph LR
    subgraph "Server"
        S1["NetworkReplicator::Dirty"] --> S2["Serializer::Methods"]
        S2 --> S3["NetworkStream::Write"]
    end

    subgraph "Transport"
        S3 --> T1["ENetDriver"]
    end

    subgraph "Client"
        T1 --> C1["NetworkStream::Read"]
        C1 --> C2["NetworkReplicator::OnObjectReplicate"]
        C2 --> C3["Object->Deserialize"]
    end
```
Sources: [Source/Engine/Networking/NetworkReplicator.h:11-11](), [Source/Engine/Networking/NetworkReplicator.cpp:148-151](), [Source/Engine/Networking/NetworkReplicator.cpp:229-236](), [Source/Engine/Networking/Drivers/ENetDriver.cpp:10-10]().

---

## UI & Tools Jargon

### Visject
The name of the visual graph editor framework used for Materials, AnimGraphs, and Visual Scripts.
*   **Core Class:** `VisjectSurface` in [Source/Editor/Surface/VisjectSurface.cs:12-12]().
*   **Node Implementation:** `SurfaceNode` provides the base UI and logic for nodes [Source/Editor/Surface/SurfaceNode.cs:41-41]().

### Archetype
A definition template for a node in a Visject graph. It defines the input/output boxes and the behavior of the node.
*   **Implementation:** `NodeArchetype` and `GroupArchetype` [Source/Editor/Surface/SurfaceNode.cs:83-88]().

### TimeSlicer
A utility used during scene loading to divide heavy tasks (like deserialization) into smaller chunks that fit within a frame's time budget to prevent UI freezing.
*   **Implementation:** `TimeSlicer` struct in [Source/Engine/Level/Level.cpp:134-144]().
*   **Usage:** Used by `SceneLoader` during async scene loads [Source/Engine/Level/Level.cpp:186-186]().

Sources: [Source/Editor/Surface/VisjectSurface.cs:12-12](), [Source/Editor/Surface/SurfaceNode.cs:41-41](), [Source/Editor/Surface/SurfaceNode.cs:83-88](), [Source/Engine/Level/Level.cpp:134-144](), [Source/Engine/Level/Level.cpp:186-186]().

---

## Common Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **ALC** | AssemblyLoadContext | .NET mechanism for loading/unloading assemblies. | [Source/Engine/Engine/NativeInterop.cs:56-56]() |
| **DDGI** | Dynamic Diffuse Global Illumination | Real-time global illumination system. | [Source/Engine/Renderer/Renderer.cpp:104-104]() |
| **SDF** | Signed Distance Field | A representation of geometry used for lighting/shadows. | [Source/Engine/Renderer/Renderer.cpp:102-102]() |
| **PVD** | PhysX Visual Debugger | External tool for debugging physics simulation. | [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:60-62]() |
| **AOT** | Ahead-Of-Time | Compilation mode where code is compiled before execution. | [Source/Engine/Engine/NativeInterop.cs:9-11]() |

Sources: [Source/Engine/Engine/NativeInterop.cs:9-11](), [Source/Engine/Engine/NativeInterop.cs:56-56](), [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:60-62](), [Source/Engine/Renderer/Renderer.cpp:102-104]().