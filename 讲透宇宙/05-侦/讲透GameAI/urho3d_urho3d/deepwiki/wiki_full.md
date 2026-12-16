# Page: Urho3D Engine Overview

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

# Page: Build System and Project Setup

# Build System and Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- .clang-tidy
- .github/workflows/bump_year.yml
- .github/workflows/main.yml
- .github/workflows/website.yml
- CMakeLists.txt
- Docs/GettingStarted.dox
- Docs/Reference.dox
- Docs/Urho3D.dox
- README.md
- Source/CMakeLists.txt
- Source/Extras/CMakeLists.txt
- Source/ThirdParty/.clang-tidy
- Source/ThirdParty/SDL/CMakeLists.txt
- Source/Tools/CMakeLists.txt
- Source/Tools/PackageTool/CMakeLists.txt
- Source/Tools/Urho3DPlayer/CMakeLists.txt
- Source/Urho3D/CMakeLists.txt
- android/launcher-app/CMakeLists.txt
- cmake/Modules/FindReadline.cmake
- cmake/Modules/FindVideoCore.cmake
- cmake/Modules/UrhoCommon.cmake
- licenses/dviglo/LICENSE
- rakefile
- script/.build-options
- script/.env-file
- script/cmake_vs.bat
- script/dockerized.sh

</details>



This page documents Urho3D's build system architecture, project configuration, and setup procedures. It covers how to build the engine from source, configure build options, and integrate Urho3D into your own projects. For information about platform-specific requirements, see [Building](#1).

## Build System Architecture

Urho3D uses CMake as its primary build system tool, with additional support scripts to simplify the build process across different platforms. The build system is designed to be flexible, supporting numerous build options and cross-platform compilation.

```mermaid
flowchart TD
    subgraph "User Interface"
        scripts["Build Scripts (.sh/.bat)"]
        rake["Rake Tasks"]
        direct["Direct CMake Commands"]
    end

    subgraph "Build System Core"
        cmake["CMake Configuration"]
        docker["Dockerized Builds"]
        modules["CMake Modules"]
    end

    subgraph "Platform Targets"
        windows["Windows (VS/MinGW)"]
        macos["macOS/iOS/tvOS (Xcode)"]
        linux["Linux/RPI/ARM"]
        android["Android"]
        web["Web (Emscripten)"]
    end

    scripts --> cmake
    rake --> cmake
    rake --> docker
    direct --> cmake
    docker --> cmake

    cmake --> modules
    cmake --> windows
    cmake --> macos
    cmake --> linux
    cmake --> android
    cmake --> web
```

The build system consists of several key components:

1. **CMake Configuration**: The core build system that handles dependency resolution, compiler configuration, and build file generation
2. **Build Scripts**: Shell scripts and batch files that simplify the CMake invocation
3. **Rake Tasks**: Ruby-based build tasks for high-level build operations
4. **Dockerized Builds**: Container-based builds for cross-platform compilation

Sources: [CMakeLists.txt](), [Source/CMakeLists.txt](), [rakefile](), [script/dockerized.sh]()

## Build Scripts and Command-Line Tools

Urho3D provides several scripts in the `script` directory to simplify the build process. These scripts configure CMake with appropriate settings for different platforms and generators.

| Script Name | Purpose |
|-------------|---------|
| `cmake_generic.sh` / `.bat` | Auto-detect and use default generator |
| `cmake_vs*.bat` | Configure for Visual Studio |
| `cmake_xcode.sh` | Configure for Xcode |
| `cmake_ninja.sh` / `.bat` | Configure for Ninja build system |
| `cmake_eclipse.sh` | Configure for Eclipse CDT |
| `cmake_mingw.bat` | Configure for MinGW toolchain |
| `cmake_rpi.sh` | Configure for Raspberry Pi cross-compilation |
| `cmake_arm.sh` | Configure for generic ARM cross-compilation |

Basic usage:
```
<script-name> /path/to/build-tree [build-options]
```

For example:
```
./script/cmake_generic.sh build -DURHO3D_LUA=1 -DURHO3D_OPENGL=1
```

For cross-platform builds, the `dockerized.sh` script provides a containerized build environment:

```
./script/dockerized.sh linux|mingw|android|rpi|arm|web [command]
```

Sources: [rakefile](), [script/dockerized.sh](), [Docs/GettingStarted.dox:74-97]()

## Rake Build Tasks

The `rakefile` provides high-level tasks for common build operations, which abstract the underlying build commands:

| Task | Description |
|------|-------------|
| `rake cmake` | Invokes CMake to configure and generate build files |
| `rake build` | Builds the project |
| `rake clean` | Cleans the build tree |
| `rake test` | Runs tests |
| `rake doc` | Generates documentation |
| `rake install` | Installs the built artifacts |
| `rake package` | Creates distribution packages |
| `rake new` | Creates a new project based on Urho3D |

The Rake tasks automatically handle environment setup and can be used with the Dockerized build system:

```
./script/dockerized.sh android rake build
```

Sources: [rakefile](), [.github/workflows/main.yml]()

## CMake Structure and Organization

```mermaid
flowchart TD
    root["CMakeLists.txt (Root)"] --> common["UrhoCommon.cmake"]
    root --> source["Source/CMakeLists.txt"]
    
    source --> thirdparty["Source/ThirdParty/CMakeLists.txt"]
    source --> engine["Source/Urho3D/CMakeLists.txt"]
    source --> tools["Source/Tools/CMakeLists.txt"]
    source --> samples["Source/Samples/CMakeLists.txt"]
    source --> extras["Source/Extras/CMakeLists.txt (Optional)"]
    
    engine --> coreSystems["Core Systems\n(Container, Core, etc.)"]
    engine --> graphicsSystems["Graphics Systems\n(Graphics, Renderer, etc.)"]
    engine --> scriptSystems["Scripting Systems\n(AngelScript, Lua, etc.)"]
    engine --> otherSystems["Other Optional Systems\n(Physics, Network, etc.)"]
    
    tools --> assetImporter["AssetImporter"]
    tools --> packageTool["PackageTool"]
    tools --> player["Urho3DPlayer"]
    tools --> other["Other Tools"]
```

The CMake configuration is organized hierarchically:

1. **Root CMakeLists.txt**: Sets up project-wide configuration, includes the UrhoCommon module, and sets SDK install destinations
2. **UrhoCommon.cmake**: Defines common functions, macros, and settings used throughout the build system
3. **Source/CMakeLists.txt**: Configures main components (ThirdParty, Urho3D library, Tools, Samples)
4. **Source/Urho3D/CMakeLists.txt**: Configures the Urho3D engine library with its subsystems
5. **Source/Tools, Samples, Extras**: Configure additional components based on build options

Sources: [CMakeLists.txt](), [Source/CMakeLists.txt](), [Source/Urho3D/CMakeLists.txt](), [Source/Tools/CMakeLists.txt](), [cmake/Modules/UrhoCommon.cmake]()

## Build Options

Urho3D provides numerous build options to customize the engine configuration. Options can be passed to the build scripts or set directly in CMake with `-D` command-line arguments.

### Core Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| URHO3D_LIB_TYPE | STRING | STATIC | Library type (STATIC or SHARED) |
| URHO3D_64BIT | BOOL | * | Enable 64-bit build (default based on compiler) |
| CMAKE_BUILD_TYPE | STRING | Release | Build configuration (Release, RelWithDebInfo, Debug) |
| URHO3D_PCH | BOOL | ON | Enable precompiled headers |
| URHO3D_THREADING | BOOL | ON | Enable multithreading support |

### Feature Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| URHO3D_ANGELSCRIPT | BOOL | ON | Enable AngelScript scripting |
| URHO3D_LUA | BOOL | ON | Enable Lua scripting |
| URHO3D_NETWORK | BOOL | ON | Enable networking support |
| URHO3D_PHYSICS | BOOL | ON | Enable 3D physics (Bullet) |
| URHO3D_PHYSICS2D | BOOL | ON | Enable 2D physics (Box2D) |
| URHO3D_NAVIGATION | BOOL | ON | Enable navigation mesh/crowd system |
| URHO3D_URHO2D | BOOL | ON | Enable 2D graphics components |
| URHO3D_IK | BOOL | ON | Enable inverse kinematics |

### Platform-Specific Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| IOS | BOOL | OFF | Configure for iOS platform |
| TVOS | BOOL | OFF | Configure for tvOS platform |
| ANDROID | BOOL | OFF | Configure for Android platform |
| WEB | BOOL | OFF | Configure for Web platform |
| RPI | BOOL | OFF | Configure for Raspberry Pi |
| ARM | BOOL | OFF | Configure for generic ARM |
| URHO3D_OPENGL | BOOL | ON | Enable OpenGL rendering (Windows) |
| URHO3D_D3D11 | BOOL | ON | Enable Direct3D 11 (Windows) |

See [script/.build-options]() for the complete list of available options.

Sources: [script/.build-options](), [Docs/GettingStarted.dox:99-186]()

## Build Process

### Native Build Process

The native build process involves two main steps:

1. **Generation**: Using CMake to generate the build files appropriate for your platform/toolchain
2. **Compilation**: Using the generated build system to compile the code

Example for Unix-like systems:
```bash
# Generate build files
./script/cmake_generic.sh build

# Build the project
cd build && make

# Run tests (optional)
make test

# Install (optional)
make install
```

For IDE-based builds (Visual Studio, Xcode):
1. Generate project files using the appropriate script
2. Open the generated project in the IDE
3. Build using the IDE's build command

Sources: [Docs/GettingStarted.dox:190-227]()

### Cross-Platform Build Process

For cross-platform builds, Urho3D provides a Dockerized build environment:

```bash
# Build for Android
./script/dockerized.sh android rake build

# Build for Web
./script/dockerized.sh web rake build

# Build for Raspberry Pi
./script/dockerized.sh rpi rake build
```

Each platform has specific setup requirements and build considerations:

* **Android**: Uses Gradle wrapper with CMake integration
* **iOS/tvOS**: Uses Xcode project generation with specific toolchain options
* **Web**: Uses Emscripten toolchain with specific memory and optimization settings
* **Raspberry Pi**: Uses cross-compilation toolchain with specific ARM options

Sources: [Docs/GettingStarted.dox:228-286](), [.github/workflows/main.yml]()

## Continuous Integration

Urho3D uses GitHub Actions for continuous integration, testing builds across multiple platforms and configurations:

```mermaid
flowchart TD
    ci["CI/CD Workflow"] --> checkChanges["Check Changes"]
    checkChanges --> |"Source files changed"| matrix["Matrix Build Strategy"]
    
    matrix --> linux["Linux Builds"]
    matrix --> macos["macOS Builds"]
    matrix --> windows["Windows Builds"]
    matrix --> web["Web Builds"]
    matrix --> android["Android Builds"]
    
    subgraph "Per Configuration"
        config["Configuration Matrix\n- Library Type (Shared/Static)\n- Architecture (32/64-bit)\n- Build Type (Debug/Release)\n- Graphics API (OpenGL/D3D11)"]
    end
    
    linux --> config
    macos --> config
    windows --> config
    web --> config
    android --> config
    
    config --> cmake["CMake Configure"]
    cmake --> build["Build Step"]
    build --> test["Test Step"]
    test --> package["Package Step"]
    package --> upload["Upload Artifacts"]
```

The CI system builds and tests many combinations of:
- Platforms (Linux, macOS, Windows, Web, Android)
- Architectures (32-bit, 64-bit)
- Library types (static, shared)
- Build types (debug, release)
- Graphics APIs (OpenGL, D3D11)

Sources: [.github/workflows/main.yml]()

## Project Setup

### Creating a New Project

Urho3D provides a Rake task to scaffold a new project:

```bash
rake new[MyGame,~/projects,false]
```

Arguments:
1. Project name (default: UrhoApp)
2. Parent directory (default: ~/projects)
3. Whether to copy files instead of creating symbolic links (default: false)

The generated project includes:
- CMakeLists.txt with proper Urho3D integration
- Basic directory structure
- Starter code that shows a simple 3D scene

### Integration with Existing Projects

To use Urho3D in an existing CMake project:

1. Find the Urho3D package:
   ```cmake
   # Set URHO3D_HOME if Urho3D is not installed in standard locations
   set(URHO3D_HOME /path/to/urho3d/installation)
   find_package(Urho3D REQUIRED)
   ```

2. Include Urho3D directories and link with the library:
   ```cmake
   include_directories(${URHO3D_INCLUDE_DIRS})
   target_link_libraries(YourTarget ${URHO3D_LIBRARIES})
   ```

3. Setup resources and runtime directory:
   ```cmake
   file(COPY ${URHO3D_RESOURCE_PATH}/CoreData DESTINATION ${CMAKE_RUNTIME_OUTPUT_DIRECTORY})
   ```

Sources: [rakefile:140-163](), [Source/Tools/Urho3DPlayer/CMakeLists.txt]()

## SDK Structure

When Urho3D is built and installed, it creates an SDK structure that can be used by other projects:

```
<install-prefix>/
  ├── include/
  │   └── Urho3D/             # Public headers
  │       ├── Core/           # Core system headers
  │       ├── Graphics/       # Graphics system headers
  │       ├── ...             # Other system headers
  │       └── ThirdParty/     # Third-party library headers
  │
  ├── lib/ or lib64/          # Libraries
  │   └── Urho3D/
  │       ├── libUrho3D.a     # Static library (or .lib on Windows)
  │       └── libUrho3D.so    # Shared library (if built as shared)
  │
  ├── share/
  │   └── Urho3D/
  │       ├── cmake/          # CMake modules for finding and using Urho3D
  │       └── scripts/        # Build scripts
  │
  └── bin/                    # Executables and tools
      ├── Urho3DPlayer        # The player application
      ├── AssetImporter       # Asset importing tool
      └── ...                 # Other tools
```

Sources: [CMakeLists.txt:35-69]()

## Package Generation

Urho3D can generate packages for distribution:

```bash
rake package
```

This creates platform-specific packages (ZIP, TAR.GZ, DEB, RPM) containing:
- Urho3D library (static or shared)
- Header files
- CMake modules
- Tools
- Documentation (if built)

Platform-specific packages include:
- Windows: ZIP files
- macOS/Linux: TAR.GZ files
- Linux: DEB/RPM packages (where applicable)
- Android: AAR library packages

Sources: [CMakeLists.txt:70-159](), [rakefile:124-130]()

---

# Page: CMake Configuration

# CMake Configuration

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
- Source/ThirdParty/SDL/CMakeLists.txt
- Source/Tools/CMakeLists.txt
- Source/Tools/PackageTool/CMakeLists.txt
- Source/Tools/Urho3DPlayer/CMakeLists.txt
- Source/Urho3D/CMakeLists.txt
- android/launcher-app/CMakeLists.txt

</details>



This document provides detailed information on the CMake configuration system used in Urho3D for building the engine across different platforms. It covers the structure of CMake files, available build options, and how to configure your build for specific platforms.

For information on continuous integration and testing, see [Continuous Integration](#2.2). For general engine setup, see [Build System and Project Setup](#2).

## Build System Overview

Urho3D uses CMake to maintain cross-platform capability while providing a flexible build configuration system. The build system is designed to accommodate various:

- Operating systems (Windows, macOS, Linux, Android, iOS, tvOS, Web)
- Compiler toolchains (MSVC, GCC, Clang, MinGW)
- Build targets (desktop, mobile, web)
- Feature configuration options

```mermaid
flowchart TB
    subgraph "Root CMake Files"
        root["CMakeLists.txt"]
        UrhoCommon["cmake/Modules/UrhoCommon.cmake"]
    end
    
    subgraph "Main Engine"
        source["Source/CMakeLists.txt"]
        urho3d["Source/Urho3D/CMakeLists.txt"]
    end
    
    subgraph "Other Components"
        thirdparty["Source/ThirdParty/*/CMakeLists.txt"]
        tools["Source/Tools/CMakeLists.txt"]
        extras["Source/Extras/CMakeLists.txt"]
    end
    
    subgraph "Platform-Specific"
        toolchains["cmake/Toolchains/*.cmake"]
        android["android/*/CMakeLists.txt"]
    end
    
    root --> UrhoCommon
    root --> source
    source --> urho3d
    source --> thirdparty
    source --> tools
    source --> extras
    root --> toolchains
    toolchains --> android
```

Sources: [CMakeLists.txt:1-189](), [Source/CMakeLists.txt:1-64](), [Source/Urho3D/CMakeLists.txt:1-507]()

### Build System Structure

The CMake configuration follows a hierarchical structure:

1. **Root CMakeLists.txt**: Defines project settings, SDK installation paths, and includes the common module
2. **UrhoCommon.cmake**: Core build system logic, macros, and functions for build configuration
3. **Source-level CMakeLists.txt**: Configures all source components including main library and tools
4. **Component-specific CMakeLists.txt**: Individual configuration for library, tools, and extras
5. **Toolchain files**: Platform-specific build settings for cross-compilation

```mermaid
flowchart TD
    subgraph "Build Process"
        direction LR
        config["CMake Configuration"]
        generate["Build System Generation"]
        build["Build Process"]
        install["Installation"]
    end
    
    subgraph "Configuration Files"
        buildScripts["Script/cmake_*.sh/bat"]
        toolchain["Toolchain Files"]
        cmakeLists["CMakeLists.txt Files"]
        commonModule["UrhoCommon.cmake"]
    end
    
    buildScripts --> config
    toolchain --> config
    cmakeLists --> config
    commonModule --> config
    
    config --> generate
    generate --> build
    build --> install
    
    subgraph "Output Files"
        binaries["Executables"]
        libraries["Libraries"]
        resources["Resources"]
        headers["Header Files"]
    end
    
    install --> binaries
    install --> libraries
    install --> resources
    install --> headers
```

Sources: [CMakeLists.txt:1-189](), [Source/CMakeLists.txt:1-64]()

## Build Scripts and Usage

Urho3D provides several build scripts in the `script` directory to simplify the build process.

### Usage Syntax

The basic usage of build scripts is:

```
<script-name> /path/to/build-tree [build-options]
```

Where:
- `<script-name>` is one of the provided build scripts
- `/path/to/build-tree` is the target directory for the build files
- `[build-options]` are optional CMake options passed to the configuration

For an existing build tree, you can reconfigure by changing to the build directory and using:

```
<script-name> [build-options]
```

### Available Build Scripts

The following build scripts are provided for different generator types and platforms:

| Script | Purpose |
|--------|---------|
| `cmake_generic.sh/bat` | Uses default generator for your system |
| `cmake_vs20xx.bat` | Creates Visual Studio solutions (Windows) |
| `cmake_xcode.sh` | Creates Xcode project (macOS) |
| `cmake_eclipse.sh` | Creates Eclipse project files |
| `cmake_codeblocks.sh/bat` | Creates CodeBlocks project files |
| `cmake_codelite.sh/bat` | Creates CodeLite project files |
| `cmake_ninja.sh/bat` | Uses Ninja generator |
| `cmake_mingw.bat` | Uses MinGW generator (Windows) |
| `cmake_rpi.sh` | Cross-compiles for Raspberry Pi |
| `cmake_ios.sh` | Cross-compiles for iOS |
| `cmake_tvos.sh` | Cross-compiles for tvOS |
| `cmake_arm.sh` | Cross-compiles for generic ARM |

Sources: [Docs/GettingStarted.dox:75-97]()

### Android Platform

For Android, Urho3D has integrated with the Gradle build system. Instead of the CMake scripts above, use the Gradle wrapper provided at the project root:

```
./gradlew build        # Linux/macOS
gradlew.bat build      # Windows
```

You can also use Android Studio to open the project for building and debugging.

Sources: [Docs/GettingStarted.dox:228-257](), [android/launcher-app/CMakeLists.txt:1-21]()

## Build Options

Urho3D provides many build options to customize the engine's features. These options are passed to CMake with the syntax `-D<OPTION>=<VALUE>`.

### Common Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `URHO3D_64BIT` | * | Enable 64-bit build, default based on compiler |
| `URHO3D_LIB_TYPE` | `STATIC` | Library type, can be `STATIC` or `SHARED` |
| `URHO3D_ANGELSCRIPT` | 1 | Enable AngelScript scripting support |
| `URHO3D_LUA` | 1 | Enable Lua scripting support |
| `URHO3D_LUAJIT` | 1 | Enable LuaJIT (faster Lua implementation) |
| `URHO3D_PHYSICS` | 1 | Enable Physics support (Bullet physics) |
| `URHO3D_NAVIGATION` | 1 | Enable Navigation support |
| `URHO3D_NETWORK` | 1 | Enable Networking support |
| `URHO3D_IK` | 1 | Enable inverse kinematics support |
| `URHO3D_URHO2D` | 1 | Enable 2D rendering support |
| `URHO3D_PLAYER` | 1 | Build Urho3D script player |
| `URHO3D_SAMPLES` | 1 | Build sample applications |
| `URHO3D_TOOLS` | 1 | Build tools |
| `URHO3D_EXTRAS` | 0 | Build extras |
| `URHO3D_DOCS` | 0 | Generate documentation as part of build |
| `CMAKE_BUILD_TYPE` | `Release` | Build configuration type (`Release`, `Debug`, `RelWithDebInfo`) |

Sources: [Docs/GettingStarted.dox:99-187]()

### Graphics Options

| Option | Default | Description |
|--------|---------|-------------|
| `URHO3D_OPENGL` | 1 | Enable OpenGL support (Windows-specific) |
| `URHO3D_D3D11` | 1 | Enable Direct3D 11 support (Windows-specific) |
| `URHO3D_SSE` | * | Enable SIMD instruction set |
| `URHO3D_WEBP` | 1 | Enable WebP image support |

Sources: [Docs/GettingStarted.dox:99-187](), [Source/Urho3D/CMakeLists.txt:42-104]()

### Platform-Specific Options

| Option | Default | Description |
|--------|---------|-------------|
| `IOS` | 0 | Configure for iOS platform |
| `TVOS` | 0 | Configure for tvOS platform |
| `ANDROID` | * | Configure for Android platform (set by Android Gradle plugin) |
| `WEB` | 0 | Configure for Web platform using Emscripten |
| `RPI` | 0 | Configure for Raspberry Pi |
| `ARM` | 0 | Configure for generic ARM platform |
| `MINGW` | 0 | Configure for MinGW |
| `URHO3D_MACOSX_BUNDLE` | 0 | Use MACOSX_BUNDLE for macOS executables |
| `URHO3D_WIN32_CONSOLE` | 0 | Use console subsystem instead of Windows GUI |

Sources: [Docs/GettingStarted.dox:99-187]()

### Advanced Options

| Option | Default | Description |
|--------|---------|-------------|
| `URHO3D_THREADING` | 1 | Enable multithreading support |
| `URHO3D_TESTING` | 0 | Enable testing support |
| `URHO3D_PCH` | 1 | Enable precompiled header support |
| `URHO3D_DATABASE_ODBC` | 0 | Enable database support with ODBC |
| `URHO3D_DATABASE_SQLITE` | 0 | Enable database support with SQLite |
| `URHO3D_PROFILING` | 1 | Enable default profiling support |
| `URHO3D_LOGGING` | 1 | Enable logging support |
| `URHO3D_MINIDUMPS` | 1 | Enable minidumps on crash (VS only) |
| `URHO3D_FILEWATCHER` | 1 | Enable filewatcher support |
| `URHO3D_HASH_DEBUG` | 0 | Enable StringHash collision detection (slower) |
| `URHO3D_STATIC_RUNTIME` | 0 | Use static C/C++ runtime (MSVC only) |
| `URHO3D_SSL` | 0 | Enable HTTPS support for HttpRequest |
| `URHO3D_GENERATEBINDINGS` | 0 | Enable script API binding generation |

Sources: [Docs/GettingStarted.dox:99-187](), [Source/Urho3D/CMakeLists.txt:77-105]()

## CMake Configuration Workflow

The CMake configuration process in Urho3D follows a structured workflow to prepare the build system:

```mermaid
flowchart TD
    input["User Input (Options, Platform)"]
    scripts["Build Scripts (cmake_*.sh/bat)"]
    common["UrhoCommon.cmake Module"]
    config["CMake Configuration"]
    toolchain["Toolchain Files"]
    
    input --> scripts
    scripts --> config
    common --> config
    toolchain --> config
    
    config --> checkOptions["Validate Options"]
    checkOptions --> setupPaths["Setup Paths and Directories"]
    setupPaths --> detectFeatures["Feature Detection"]
    detectFeatures --> configureLibs["Configure Libraries"]
    configureLibs --> generateBuild["Generate Build Files"]
    
    generateBuild --> IDE["IDE Project Files"]
    generateBuild --> makefiles["Makefiles"]
    generateBuild --> ninja["Ninja Build Files"]
```

Sources: [Docs/GettingStarted.dox:190-227](), [CMakeLists.txt:1-189]()

### Configuration Steps

1. **Parse Command Line Options**: CMake processes command line options passed through build scripts
2. **Load Common Module**: The `UrhoCommon.cmake` module is loaded to provide shared functionality
3. **Platform Detection**: The build system detects the host and target platforms
4. **Setup Paths**: Configure source, build, and install paths
5. **Feature Detection**: Detect available system features and libraries
6. **Library Configuration**: Configure the main engine library and dependencies
7. **Generate Build Files**: Generate the build system files based on the selected generator

Sources: [CMakeLists.txt:1-189](), [Source/CMakeLists.txt:1-64](), [Source/Urho3D/CMakeLists.txt:1-507]()

## Third-Party Libraries Configuration

Urho3D includes several third-party libraries that are configured as part of the build process. The configuration of these libraries is handled in their respective CMakeLists.txt files.

```mermaid
flowchart LR
    engine["Urho3D Engine Library"]
    
    subgraph "Core Libraries"
        bullet["Bullet Physics"]
        box2d["Box2D Physics"]
        lua["Lua/LuaJIT"]
        angelscript["AngelScript"]
        recast["Recast/Detour Navigation"]
    end
    
    subgraph "Graphics & Media"
        sdl["SDL"]
        freetype["FreeType"]
        assimp["Open Asset Import"]
        webp["WebP"]
        stb["STB Image"]
    end
    
    subgraph "Utilities"
        pugixml["pugiXML"]
        rapidjson["RapidJSON"]
        lz4["LZ4 Compression"]
        sqlite["SQLite (Optional)"]
    end
    
    engine --> bullet
    engine --> box2d
    engine --> lua
    engine --> angelscript
    engine --> recast
    engine --> sdl
    engine --> freetype
    engine --> assimp
    engine --> webp
    engine --> stb
    engine --> pugixml
    engine --> rapidjson
    engine --> lz4
    engine --> sqlite
```

Sources: [Source/CMakeLists.txt:1-64](), [Source/ThirdParty/SDL/CMakeLists.txt:1-310]()

### Library Configuration Control

Third-party libraries are configured based on the build options selected. For example:

- If `URHO3D_PHYSICS` is disabled, Bullet physics will not be included
- If `URHO3D_LUA` is disabled, Lua support will not be included
- If `URHO3D_ANGELSCRIPT` is disabled, AngelScript will not be included

The main control for library inclusion is in [Source/Urho3D/CMakeLists.txt:106-127]():

```
foreach (DIR IK Navigation Network Physics Physics2D Urho2D WebP)
    string (TOUPPER URHO3D_${DIR} OPT)
    if (NOT ${OPT})
        list (APPEND EXCLUDED_SOURCE_DIRS ${DIR})
    endif ()
endforeach ()
if (NOT URHO3D_ANGELSCRIPT)
    list (APPEND EXCLUDED_SOURCE_DIRS AngelScript)
endif ()
if (NOT URHO3D_LUA)
    list (APPEND EXCLUDED_SOURCE_DIRS LuaScript)
endif ()
```

Sources: [Source/Urho3D/CMakeLists.txt:106-127]()

## Cross-Platform Configuration

The build system includes toolchain files for cross-compiling to different platforms.

### Cross-Compilation Workflow

```mermaid
flowchart TD
    subgraph "Host Platform"
        hostCompiler["Host Compiler"]
        cmakeConfig["CMake Configuration"]
        buildScripts["Build Scripts"]
    end
    
    subgraph "Cross-Compilation Setup"
        toolchain["Toolchain Files"]
        crossCompiler["Cross Compiler"]
        sysroot["System Root"]
    end
    
    subgraph "Target Platforms"
        android["Android"]
        ios["iOS/tvOS"]
        web["Web (Emscripten)"]
        rpi["Raspberry Pi"]
        arm["Generic ARM"]
    end
    
    buildScripts --> cmakeConfig
    toolchain --> cmakeConfig
    crossCompiler --> cmakeConfig
    sysroot --> cmakeConfig
    
    cmakeConfig --> android
    cmakeConfig --> ios
    cmakeConfig --> web
    cmakeConfig --> rpi
    cmakeConfig --> arm
```

Sources: [Docs/GettingStarted.dox:228-283]()

### Platform-Specific Configuration

Each platform has specific configuration settings and build options:

#### Android Configuration

- Uses Gradle build system with CMake integration
- Set `ANDROID_ABI` to specify target architectures
- Native activities handled through SDL

Sources: [Docs/GettingStarted.dox:228-257](), [android/launcher-app/CMakeLists.txt:1-21]()

#### iOS/tvOS Configuration

- Uses special toolchain files for cross-compilation
- Builds as Mach-O universal binary containing multiple architectures
- App bundles created with all resources included

Sources: [Docs/GettingStarted.dox:258-265]()

#### Web Configuration

- Uses Emscripten toolchain
- Special handling for memory configurations
- Support for WebAssembly and asm.js targets

Sources: [Docs/GettingStarted.dox:99-187]()

#### Raspberry Pi/ARM Configuration

- Custom toolchain files for cross-compilation
- Graphics configuration for specific GPU capabilities
- CPU-specific optimizations configurable through `RPI_ABI` or `ARM_ABI_FLAGS`

Sources: [Docs/GettingStarted.dox:266-283]()

## Tools Configuration

Urho3D includes several tools that are built as part of the configuration process.

### Tool Build Configuration

Tools are built based on the `URHO3D_TOOLS` option, which is enabled by default. The main configuration for tools is in [Source/Tools/CMakeLists.txt:1-78]().

Tools include:
- **PackageTool**: For creating resource packages
- **AssetImporter**: For importing 3D models and scenes
- **Urho3DPlayer**: For running script applications
- **OgreImporter**: For converting Ogre resources
- **ScriptCompiler**: For precompiling AngelScript scripts
- **RampGenerator**: For generating color ramps
- **SpritePacker**: For packing sprite sheets

Special handling is used for cross-compilation environments:

```
if (CMAKE_CROSSCOMPILING)
    check_native_compiler_exist ()
    # When cross-compiling, build the host tool as external project
    include (ExternalProject)
    if (IOS OR TVOS)
        # Special handling for iOS/tvOS
        set (ALTERNATE_COMMAND...)
    else ()
        set (ALTERNATE_COMMAND...)
    endif ()
    ExternalProject_Add (PackageTool...)
endif ()
```

Sources: [Source/Tools/CMakeLists.txt:6-78](), [Source/Tools/PackageTool/CMakeLists.txt:1-88](), [Source/Tools/Urho3DPlayer/CMakeLists.txt:1-39]()

## Advanced CMake Functionality

Urho3D's build system uses several advanced CMake features and custom macros.

### Dependency Handling

Dependencies between targets are managed carefully to ensure correct build order, especially for:
- Generated source files
- Script bindings
- Cross-compiled tools

### Custom Macros and Functions

The build system includes custom CMake macros and functions:

- `define_source_files`: Standardizes source file declaration
- `setup_library`: Sets up the main library target
- `setup_executable`: Configures executable targets
- `setup_test`: Defines test cases
- `set_output_directories`: Controls output file locations
- `enable_pch`: Manages precompiled headers

Sources: [Source/Urho3D/CMakeLists.txt:141-168](), [Source/Tools/PackageTool/CMakeLists.txt:80-87]()

### Feature Detection

The build system includes extensive feature detection for:
- Available libraries and headers
- Compiler capabilities
- Platform-specific features

Examples from [Source/CMakeLists.txt:7-22]():

```
include (CheckIncludeFile)
foreach (HEADER stdint.h inttypes.h malloc.h)
    string (TOUPPER HAVE_${HEADER} HAVE_HEADER)
    string (REPLACE . _ HAVE_HEADER ${HAVE_HEADER})
    check_include_file (${HEADER} ${HAVE_HEADER})
endforeach ()
include (CheckFunctionExists)
foreach (FUNCT __sincosf malloc_usable_size)
    string (TOUPPER HAVE_${FUNCT} HAVE_FUNCT)
    check_function_exists (${FUNCT} ${HAVE_FUNCT})
endforeach ()
```

## Common Configuration Examples

Here are some common configuration examples for different use cases:

### Basic Static Library Build

```
./script/cmake_generic.sh ../build
```

### Shared Library Build

```
./script/cmake_generic.sh ../build -DURHO3D_LIB_TYPE=SHARED
```

### Minimal Build (Reduced Features)

```
./script/cmake_generic.sh ../build -DURHO3D_ANGELSCRIPT=0 -DURHO3D_LUA=0 -DURHO3D_PHYSICS=0 -DURHO3D_NETWORK=0 -DURHO3D_NAVIGATION=0 -DURHO3D_URHO2D=0
```

### Debug Build with Tools

```
./script/cmake_generic.sh ../build -DCMAKE_BUILD_TYPE=Debug -DURHO3D_TOOLS=1
```

### Cross-Compiling for Android

```
./gradlew -P ANDROID_ABI=arm64-v8a build
```

### Cross-Compiling for iOS

```
./script/cmake_ios.sh ../build-ios
```

### Cross-Compiling for Web

```
./script/cmake_generic.sh ../build-web -DWEB=1
```

Sources: [Docs/GettingStarted.dox:99-187](), [Docs/GettingStarted.dox:190-227]()

## Conclusion

The CMake configuration system in Urho3D provides a flexible and powerful way to build the engine for various platforms and with different feature sets. By understanding the available options and build process, you can customize the engine to suit your specific needs and target platforms.

For more detailed information on specific aspects of the build system:
- Refer to the documentation in `Docs/GettingStarted.dox`
- Examine the CMake scripts in the `cmake/Modules` directory
- Look at the platform-specific toolchain files in `cmake/Toolchains`

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- .clang-tidy
- .github/workflows/bump_year.yml
- .github/workflows/main.yml
- .github/workflows/website.yml
- Source/ThirdParty/.clang-tidy
- cmake/Modules/FindReadline.cmake
- cmake/Modules/FindVideoCore.cmake
- cmake/Modules/UrhoCommon.cmake
- licenses/dviglo/LICENSE
- rakefile
- script/.build-options
- script/.env-file
- script/cmake_vs.bat
- script/dockerized.sh

</details>



This document describes the Continuous Integration (CI) and Continuous Deployment (CD) system used by the Urho3D engine. It covers the automated build, test, and deployment processes that ensure code quality and enable efficient development workflows. For information about the overall build system and CMake configuration, see [CMake Configuration](#2.1).

## Overview

The Urho3D project uses GitHub Actions as its primary CI/CD platform. The system automatically builds, tests, and packages the engine across multiple platforms, compilers, and configurations. This ensures that code changes don't break functionality on any supported platform and provides pre-built binaries for users.

### CI/CD Workflow Architecture

```mermaid
flowchart TD
    subgraph "Triggers"
        push["Push Event"]
        pr["Pull Request"]
        dispatch["Repository Dispatch"]
    end

    subgraph "Initial Process"
        init["Initialize CI Job"]
        whatchanged["Check Changed Files"]
    end
    
    subgraph "Platform Builds"
        linux["Linux Builds"]
        macos["macOS/iOS/tvOS Builds"]
        windows["Windows Builds"]
        web["Web/Emscripten Builds"]
        android["Android Builds"]
    end
    
    subgraph "Build Steps"
        cmake["CMake Configuration"]
        compile["Compilation"]
        test["Testing"]
        package["Packaging"]
        publish["Publishing"]
    end

    push --> init
    pr --> init
    dispatch --> init
    
    init --> whatchanged
    whatchanged --> linux
    whatchanged --> macos
    whatchanged --> windows
    whatchanged --> web
    whatchanged --> android
    
    linux --> cmake
    macos --> cmake
    windows --> cmake
    web --> cmake
    android --> cmake
    
    cmake --> compile
    compile --> test
    test --> package
    package --> publish
    
    class push,pr,dispatch,init,whatchanged,linux,macos,windows,web,android,cmake,compile,test,package,publish default
```

Sources: [.github/workflows/main.yml:1-143](), [rakefile:1-40]()

## Workflow Configuration

The CI/CD workflow is defined in the main GitHub Actions workflow file. It triggers on push events, pull requests, and manual dispatches.

```mermaid
flowchart LR
    subgraph "GitHub Actions"
        main["main.yml"]
        website["website.yml"]
    end
    
    subgraph "Build Scripts"
        rake["rakefile"]
        dockerized["dockerized.sh"]
        build_opts["script/.build-options"]
        env_file["script/.env-file"]
    end
    
    main --> rake
    main --> dockerized
    website --> main
    
    dockerized --> env_file
    rake --> build_opts
    build_opts --> env_file
    
    class main,website,rake,dockerized,build_opts,env_file default
```

Sources: [.github/workflows/main.yml:4-15](), [.github/workflows/website.yml:1-34](), [script/dockerized.sh:1-15]()

### Initialization Process

Each workflow run starts with an initialization job that determines whether to proceed with builds:

1. The `init` job checks if changes affect non-website files
2. If only website files have changed, it sets a `skip` output variable 
3. Subsequent jobs run conditionally based on this variable

Sources: [.github/workflows/main.yml:12-25]()

## Build Matrix

The CI system uses a build matrix to test a wide range of configurations across different platforms. This approach ensures compatibility and identifies platform-specific issues early.

### Platform Matrix Structure

```mermaid
flowchart TD
    subgraph "Build Matrix"
        direction LR
        subgraph "Platforms"
            linux["Linux (Native)"]
            linux_old["Linux (Dockerized)"]
            macos["macOS"]
            ios["iOS"]
            tvos["tvOS"]
            windows["Windows"]
            android["Android"]
            web["Emscripten/Web"]
            rpi["Raspberry Pi"]
            arm["Generic ARM"]
        end
        
        subgraph "Library Types"
            static["Static Library"]
            shared["Shared Library"]
        end
        
        subgraph "Architectures"
            x64["64-bit"]
            x86["32-bit"]
        end
        
        subgraph "Compilers"
            gcc["GCC"]
            clang["Clang"]
            vs["Visual Studio"]
            mingw["MinGW"]
        end
        
        subgraph "Build Types"
            release["Release"]
            debug["Debug"]
        end
        
        subgraph "Graphics APIs"
            opengl["OpenGL"]
            d3d11["Direct3D 11"]
        end
    end
    
    class linux,linux_old,macos,ios,tvos,windows,android,web,rpi,arm,static,shared,x64,x86,gcc,clang,vs,mingw,release,debug,opengl,d3d11 default
```

Sources: [.github/workflows/main.yml:26-140](), [.github/workflows/main.yml:302-351](), [.github/workflows/main.yml:354-475](), [.github/workflows/main.yml:505-618](), [.github/workflows/main.yml:619-699]()

### Build Configuration Table

This table shows the key build configurations tested in the CI system:

| Platform | Architectures | Compilers | Library Types | Build Types |
|----------|---------------|-----------|--------------|-------------|
| Linux    | 32/64-bit     | GCC, Clang| Static, Shared | Debug, Release |
| macOS    | 64-bit        | Clang     | Static, Shared | Release |
| iOS      | 64-bit        | Clang     | Static       | Release |
| tvOS     | 64-bit        | Clang     | Static       | Release |
| Windows  | 32/64-bit     | MSVC, MinGW | Static, Shared | Debug, Release |
| Android  | ARM, x86      | Clang     | Static, Shared | Debug, Release |
| Web      | WebAssembly   | Emscripten| Static       | Debug, Release |
| RPI      | 32/64-bit     | GCC       | Static, Shared | Debug, Release |
| ARM      | 32/64-bit     | GCC       | Static, Shared | Debug, Release |

Sources: [.github/workflows/main.yml:33-46](), [.github/workflows/main.yml:154-161](), [.github/workflows/main.yml:219-227](), [.github/workflows/main.yml:312-313](), [.github/workflows/main.yml:362-393](), [.github/workflows/main.yml:513-533]()

## Dockerized Build Environment

For consistent build environments, Urho3D uses Docker containers for many platforms. The `dockerized.sh` script manages container execution.

### Dockerized Build Process

```mermaid
flowchart TB
    subgraph "Host System"
        script["dockerized.sh"]
        project_dir["Urho3D Project Directory"]
        env_file["script/.env-file"]
        cache_dir["Build Cache Directory"]
    end
    
    subgraph "Docker Container"
        entrypoint["Container Entrypoint"]
        build_env["Build Environment"]
        mounted_project["Mounted Project Directory"]
        mounted_cache["Mounted Cache Directory"]
        build_process["Build Process"]
    end
    
    script --> entrypoint
    project_dir --> mounted_project
    env_file --> build_env
    cache_dir --> mounted_cache
    
    entrypoint --> build_env
    build_env --> build_process
    mounted_project --> build_process
    mounted_cache --> build_process
    
    class script,project_dir,env_file,cache_dir,entrypoint,build_env,mounted_project,mounted_cache,build_process default
```

Sources: [script/dockerized.sh:1-82](), [.github/workflows/main.yml:78-79]()

### Container Selection Logic

The `dockerized.sh` script selects the appropriate container based on the target platform:

1. Determines which container technology to use (Docker or Podman)
2. Selects the appropriate container image based on the target platform
3. Mounts the project directory and cache directory
4. Passes environment variables from `.env-file`
5. Executes the specified command inside the container

Sources: [script/dockerized.sh:10-79]()

## Build Process

The build process follows a consistent pattern across all platforms, managed by the Rake build system.

### Build Steps

```mermaid
flowchart LR
    subgraph "Rake Build Process"
        direction TB
        init["Initialize Build"]
        cmake["CMake Configuration"]
        build["Build Code"]
        test["Run Tests"]
        doc["Generate Documentation"]
        install["Install Components"]
        package["Package Artifacts"]
    end
    
    init --> cmake
    cmake --> build
    build --> test
    test --> doc
    doc --> install
    install --> package
    
    class init,cmake,build,test,doc,install,package default
```

Sources: [rakefile:18-127]()

### Key Build Tasks

The main Rake tasks used in the CI process are:

1. `cmake` - Invokes CMake to configure the build
2. `build` - Compiles the code
3. `test` - Runs tests
4. `doc` - Generates documentation
5. `install` - Installs the built components
6. `package` - Creates distribution packages

Each task is executed using the appropriate platform-specific settings based on environment variables.

Sources: [rakefile:18-129](), [.github/workflows/main.yml:80-118]()

## Testing Framework

The CI system runs automated tests to ensure functionality across platforms.

### Test Types

1. **Core Engine Tests** - Tests for engine components and features
2. **Tool Tests** - Tests for build and asset processing tools
3. **Sample Application Tests** - Tests using the sample applications
4. **Scaffolding Tests** - Tests for new project templates

Tests are run using the CTest framework on supported platforms, with platform-specific test runners (e.g., xvfb-run for Linux).

Sources: [.github/workflows/main.yml:85-91](), [.github/workflows/main.yml:273-274](), [.github/workflows/main.yml:465-479]()

### Scaffolding Validation

The CI also validates the template project scaffolding process:

1. Creates a new project using `rake new`
2. Builds the new project
3. Runs tests on the new project
4. Cleans up the scaffolded project

This ensures that new projects created from Urho3D templates build and run correctly.

Sources: [.github/workflows/main.yml:98-116](), [.github/workflows/main.yml:287-291](), [.github/workflows/main.yml:485-504]()

## Artifact Processing

The CI system packages and publishes build artifacts for distribution.

### Artifact Generation Flow

```mermaid
flowchart TD
    subgraph "Build Process"
        build["Build"]
        package["Package Artifacts"]
    end
    
    subgraph "Artifact Handling"
        upload["Upload to GitHub Actions"]
        publish_web["Publish Web Builds"]
        publish_android["Publish Android Builds"]
    end
    
    build --> package
    package --> upload
    
    upload --> publish_web
    upload --> publish_android
    
    class build,package,upload,publish_web,publish_android default
```

Sources: [.github/workflows/main.yml:117-144](), [.github/workflows/main.yml:337-351]()

### Generated Artifacts

The CI generates different artifacts depending on the platform:

| Platform | Artifact Type | Format | Destination |
|----------|---------------|--------|-------------|
| Linux    | Library, Tools | tar.gz | GitHub Actions |
| macOS    | Framework     | tar.gz | GitHub Actions |
| Windows  | Library, DLLs | zip    | GitHub Actions |
| Android  | AAR Library   | aar    | GitHub Packages |
| Web      | JavaScript/WASM | js/wasm | GitHub Pages |

Artifacts are uploaded to GitHub Actions and, for certain builds on the master branch or tags, published to distribution channels.

Sources: [.github/workflows/main.yml:120-131](), [.github/workflows/main.yml:132-144](), [.github/workflows/main.yml:347-351]()

## Web Build Publication

Web builds are specifically handled to update the online samples on the Urho3D website.

### Web Publication Process

```mermaid
flowchart TD
    subgraph "Web Build Process"
        build_web["Build Web Version"]
        package_web["Package Web Files"]
    end
    
    subgraph "Publication Process"
        clone_site["Clone Website Repository"]
        update_samples["Update Web Samples"]
        update_json["Update Web.json Data"]
        commit_push["Commit and Push"]
    end
    
    build_web --> package_web
    package_web --> clone_site
    clone_site --> update_samples
    update_samples --> update_json
    update_json --> commit_push
    
    class build_web,package_web,clone_site,update_samples,update_json,commit_push default
```

Sources: [.github/workflows/main.yml:337-351](), [rakefile:234-269](), [.github/workflows/website.yml:1-34]()

When a Web build is successful on the master branch, the system:

1. Clones the website repository
2. Copies the newly built Web samples
3. Updates the sample catalog JSON file
4. Commits and pushes changes to the website repository

This makes the latest Web builds immediately available online.

Sources: [rakefile:234-269]()

## Special Platform Handling

The CI system includes special handling for different platforms to address their unique requirements.

### Android Build Process

```mermaid
flowchart TD
    subgraph "Android Build Setup"
        setup_sdk["Setup Android SDK"]
        install_ndk["Install NDK"]
        install_cmake["Install CMake"]
    end
    
    subgraph "Android Build"
        gradle_build["Gradle Build"]
        aar_package["Package AAR Library"]
        maven_publish["Publish to Maven"]
    end
    
    setup_sdk --> install_ndk
    install_ndk --> install_cmake
    install_cmake --> gradle_build
    gradle_build --> aar_package
    aar_package --> maven_publish
    
    class setup_sdk,install_ndk,install_cmake,gradle_build,aar_package,maven_publish default
```

Sources: [.github/workflows/main.yml:619-699]()

Android builds require additional setup steps:

1. Setting up the Android SDK tools
2. Installing the specific NDK version
3. Installing the compatible CMake version
4. Building with Gradle instead of direct CMake commands
5. Packaging as AAR (Android Archive) files

Sources: [.github/workflows/main.yml:662-695]()

### iOS, tvOS, and macOS Specifics

For Apple platforms, the CI:

1. Selects a specific Xcode version
2. Installs required dependencies with Homebrew
3. Uses Xcode project generation
4. Signs builds with development certificates in CI

Sources: [.github/workflows/main.yml:170-174]()

## CI Performance Optimizations

Several optimizations are employed to improve CI performance:

### Build Caching

```mermaid
flowchart TD
    subgraph "Cache Components"
        ccache["Compiler Cache (ccache)"]
        gradle_cache["Gradle Cache"]
        build_cache["Build Directory Cache"]
    end
    
    subgraph "Cache Operations"
        save["Save Cache"]
        restore["Restore Cache"]
        update["Update Cache"]
    end
    
    restore --> ccache
    restore --> gradle_cache
    restore --> build_cache
    
    ccache --> update
    gradle_cache --> update
    build_cache --> update
    
    update --> save
    
    class ccache,gradle_cache,build_cache,save,restore,update default
```

Sources: [.github/workflows/main.yml:63-77](), [script/dockerized.sh:57-62]()

The CI system uses several caching mechanisms:

1. GitHub Actions cache for dependencies
2. ccache for compiler caching
3. Gradle cache for Android builds
4. Docker volume caching for persistent build data

Source code checksumming is used to determine when caches can be reused or need to be regenerated.

Sources: [rakefile:330-338](), [.github/workflows/main.yml:63-77]()

### Free Space Management

On GitHub Actions runners with limited disk space, the CI:

1. Removes unnecessary large packages (dotnet, Swift, etc.)
2. Cleans package caches
3. Monitors disk space usage during builds

Sources: [.github/workflows/main.yml:57-62](), [.github/workflows/main.yml:630-648]()

## CI Status and Monitoring

The CI status is visible through several channels:

1. GitHub Actions dashboard for the repository
2. Status badges in the repository README
3. Status checks on pull requests

Build artifacts from successful CI runs are available for download from GitHub Actions for 90 days after the run.

## Conclusion

The Continuous Integration system in Urho3D provides comprehensive testing across multiple platforms, compilers, and configurations. It ensures that code changes are validated, packaged, and deployed efficiently. The system makes use of Docker containers, caching mechanisms, and specialized handling for each platform to optimize the build and test process.

---

# Page: Core Engine Architecture

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/Sample.inl
- Source/Tools/Urho3DPlayer/Urho3DPlayer.cpp
- Source/Tools/Urho3DPlayer/Urho3DPlayer.h
- Source/Urho3D/AngelScript/APITemplates.h
- Source/Urho3D/Engine/Engine.cpp
- Source/Urho3D/Scene/Component.cpp
- Source/Urho3D/Scene/Component.h
- Source/Urho3D/Scene/Node.cpp
- Source/Urho3D/Scene/Node.h
- Source/Urho3D/Scene/Scene.cpp
- Source/Urho3D/Scene/Scene.h
- Source/Urho3D/Scene/Serializable.cpp
- Source/Urho3D/Scene/UnknownComponent.cpp
- Source/Urho3D/UI/ListView.cpp
- Source/Urho3D/UI/ListView.h
- Source/Urho3D/UI/ScrollBar.cpp
- Source/Urho3D/UI/Slider.cpp
- Source/Urho3D/UI/Sprite.cpp
- Source/Urho3D/UI/UIElement.cpp
- Source/Urho3D/UI/UIElement.h
- SourceAssets/FishBoneLogo.svg
- bin/Data/Scripts/Utilities/Sample.as
- bin/Data/Textures/FishBoneLogo.png
- bin/Data/Textures/FishBoneLogo.xml

</details>



This page describes the foundational architecture of the Urho3D engine, focusing on the core systems and patterns that enable the engine's functionality. For detailed information about the engine lifecycle and execution flow, see [Engine Lifecycle](#3.1). For information about the container classes, see [Core Containers](#3.3).

## Overview

The Urho3D engine is built on a modular architecture with several key design patterns:

1. **Context-Based Subsystem Management** - A central context object manages engine subsystems
2. **Scene Graph System** - Hierarchical scene representation with nodes and components
3. **Object Model** - Reflection, serialization, and event handling capabilities
4. **Event-Driven Communication** - Decoupled communication between engine systems

The following diagram illustrates the high-level architecture of the Urho3D engine:

```mermaid
classDiagram
    class "Context" {
        +RegisterSubsystem()
        +RegisterFactory()
        +GetSubsystem()
        +CreateObject()
    }
    
    class "Engine" {
        -Initialize()
        -RunFrame()
        -Update()
        -Render()
        +CreateConsole()
        +CreateDebugHud()
    }
    
    class "Object" {
        +GetEventSender()
        +SendEvent()
        +SubscribeToEvent()
    }
    
    class "Scene" {
        +CreateChild()
        +CreateComponent()
        +LoadXML()
        +SaveXML()
    }
    
    class "Node" {
        +CreateChild()
        +CreateComponent()
        +SetPosition()
        +SetRotation()
        +SetScale()
    }
    
    class "Component" {
        +GetNode()
        +SetEnabled()
        +IsEnabled()
    }
    
    class "Serializable" {
        +Serialize()
        +Deserialize()
        +Load()
        +Save()
    }

    Object <|-- Serializable
    Serializable <|-- Node
    Serializable <|-- Component
    Object <|-- Scene
    Scene <|-- Node
    Object <|-- Engine
    Engine --> Context : uses
    Node --> Component : contains
    Scene --> Node : contains
```

Sources: [Source/Urho3D/Engine/Engine.cpp:79-147](), [Source/Urho3D/Scene/Node.cpp:27-44](), [Source/Urho3D/Scene/Component.cpp:31-38]()

## Context and Subsystem Management

The Context class is the cornerstone of Urho3D's architecture. It provides:

1. Centralized registration and access to engine subsystems
2. Object factories for runtime object creation
3. Event handling infrastructure

### Context and Subsystem Registration

```mermaid
flowchart TD
    A["Application"] --> B["Engine"]
    B --> C["Initialize()"]
    C --> D["Register Core Subsystems"]
    D --> D1["Time"]
    D --> D2["WorkQueue"]
    D --> D3["FileSystem"]
    D --> D4["Log"]
    D --> D5["ResourceCache"]
    D --> D6["Localization"]
    D --> D7["Network"]
    D --> D8["Input"]
    D --> D9["Audio"]
    D --> D10["UI"]
    
    C --> E["Register Libraries"]
    E --> E1["SceneLibrary"]
    E --> E2["PhysicsLibrary"]
    E --> E3["NavigationLibrary"]
    
    C --> F["Register Graphics Systems"]
    F --> F1["Graphics"]
    F --> F2["Renderer"]
```

Sources: [Source/Urho3D/Engine/Engine.cpp:102-147](), [Source/Urho3D/Engine/Engine.cpp:151-344]()

All major engine subsystems are registered with the Context during engine initialization. Each subsystem can be accessed by any object that has access to the context:

```cpp
// Example of accessing a subsystem
ResourceCache* cache = GetSubsystem<ResourceCache>();
```

In the initialization phase, subsystems are registered in a specific order to ensure proper dependencies:

1. Core subsystems (Time, FileSystem, Log, ResourceCache, etc.)
2. Scene and other libraries
3. Graphics and rendering systems (if not in headless mode)

## Object Model

The Object class is the base class for most Urho3D classes that require:

1. Type identification and reflection
2. Event sending and subscription capabilities
3. Factory pattern instantiation 

The Serializable class extends Object and provides serialization capabilities, allowing objects to be saved to and loaded from XML, JSON, or binary formats.

```mermaid
flowchart TD
    A["Object"] --> B["RefCounted"]
    A --> C["Type Reflection"]
    A --> D["Event Handling"]
    
    E["Serializable"] --> A
    E --> F["Attribute System"]
    E --> G["Serialization"]
    
    H["Animatable"] --> E
    H --> I["Animation"]
    
    J["Node"] --> H
    K["Component"] --> H
    L["UIElement"] --> E
    
    J --> M["CreateComponent()"]
    K --> N["GetNode()"]
    M --> K
```

Sources: [Source/Urho3D/Scene/Serializable.cpp:39-46](), [Source/Urho3D/Scene/Component.cpp:31-41](), [Source/Urho3D/UI/UIElement.cpp:76-91]()

### Event System

The event system allows for decoupled communication between engine components. Objects can subscribe to events and send events to other objects:

```cpp
// Subscribing to an event
SubscribeToEvent(E_UPDATE, URHO3D_HANDLER(MyClass, HandleUpdate));

// Sending an event
SendEvent(E_MYCUSTOMEVENT, eventData);
```

Events are identified by StringHash values and carry a VariantMap of parameters.

## Scene System

The scene system forms the backbone of the Urho3D engine, providing a hierarchical structure for organizing game objects and their behaviors.

### Scene Graph

```mermaid
flowchart TD
    A["Scene"] --> B["Root Node"]
    B --> C["Child Node 1"]
    B --> D["Child Node 2"]
    
    C --> E["Component 1"]
    C --> F["Component 2"]
    C --> G["Child Node 3"]
    
    D --> H["Component 3"]
    
    G --> I["Component 4"]
    
    subgraph "Component Types"
        J["StaticModel"]
        K["Light"]
        L["Camera"]
        M["RigidBody"]
        N["CollisionShape"]
        O["AnimatedModel"]
    end
```

Sources: [Source/Urho3D/Scene/Scene.cpp:39-75](), [Source/Urho3D/Scene/Node.cpp:27-44](), [Source/Urho3D/Scene/Node.cpp:765-775]()

### Node Class

The Node class is the fundamental building block of the scene graph and provides:

1. Hierarchical parent-child relationships
2. 3D transformation (position, rotation, scale)
3. Component management
4. Serialization and deserialization

Key methods:

| Method | Purpose |
|--------|---------|
| `CreateChild()` | Create and add a child node |
| `CreateComponent()` | Create and add a component |
| `SetPosition()`, `SetRotation()`, `SetScale()` | Set node transformation |
| `GetWorldPosition()`, `GetWorldRotation()`, `GetWorldScale()` | Get world space transformation |
| `LoadXML()`, `SaveXML()` | Serialize/deserialize to XML |
| `LoadJSON()`, `SaveJSON()` | Serialize/deserialize to JSON |

Sources: [Source/Urho3D/Scene/Node.cpp:765-775](), [Source/Urho3D/Scene/Node.cpp:889-932](), [Source/Urho3D/Scene/Node.cpp:415-535]()

### Component System

Components implement specific behaviors and are attached to nodes. This is a classic entity-component pattern that allows for flexible object composition.

Key aspects:

1. Components depend on their parent node for existence
2. Components can access their parent node to query position, etc.
3. Multiple components of the same type can be added to a node (in most cases)
4. Components can be enabled/disabled individually

```mermaid
classDiagram
    class "Node" {
        +CreateComponent()
        +GetComponent()
        +RemoveComponent()
        +GetComponents()
    }
    
    class "Component" {
        +GetNode()
        +SetEnabled()
        +IsEnabled()
        +Remove()
    }
    
    class "Drawable" {
        +UpdateBatches()
        +GetGeometry()
    }
    
    class "Camera" {
        +GetViewMatrix()
        +GetProjection()
        +GetFrustum()
    }
    
    class "Light" {
        +SetLightType()
        +SetColor()
        +SetShadowBias()
    }
    
    class "StaticModel" {
        +SetModel()
        +SetMaterial()
    }
    
    Component <|-- Drawable
    Component <|-- Camera
    Component <|-- Light
    Drawable <|-- StaticModel
    
    Node *-- Component : contains
```

Sources: [Source/Urho3D/Scene/Component.cpp:31-41](), [Source/Urho3D/Scene/Component.cpp:97-119](), [Source/Urho3D/Scene/Node.cpp:889-932]()

## Engine Lifecycle

The Engine class manages the application lifecycle, including:

1. Subsystem initialization
2. Main loop execution
3. Input handling
4. Updating subsystems
5. Rendering

```mermaid
flowchart TD
    A["Engine Constructor"] --> B["Register Core Subsystems"]
    B --> C["Initialize()"]
    C --> D["RunFrame()"]
    
    D --> E["BeginFrame()"]
    E --> F["Update()"]
    F --> G["Render()"]
    G --> H["ApplyFrameLimit()"]
    H --> I["EndFrame()"]
    
    I --> D
    
    J["Exit()"] --> K["~Engine()"]
```

Sources: [Source/Urho3D/Engine/Engine.cpp:79-147](), [Source/Urho3D/Engine/Engine.cpp:496-552]()

### RunFrame Sequence

The RunFrame method executes one iteration of the main engine loop:

1. `BeginFrame()` - Updates time and input
2. `Update()` - Updates scene and subsystems
3. `Render()` - Renders the current view
4. `ApplyFrameLimit()` - Enforces frame rate limits
5. `EndFrame()` - Finalizes the frame

The update loop propagates to all active scenes and their nodes and components.

## Serialization System

The serialization system allows engine objects to be saved to and loaded from various formats:

```mermaid
flowchart TD
    A["Serializable"] --> B["Attribute System"]
    A --> C["XML Serialization"]
    A --> D["Binary Serialization"]
    A --> E["JSON Serialization"]
    
    F["File"] --> G["Load/Save"]
    G --> C
    G --> D
    G --> E
    
    H["Scene"] --> I["LoadXML()"]
    H --> J["SaveXML()"]
    H --> K["LoadJSON()"]
    H --> L["SaveJSON()"]
    H --> M["Load()"]
    H --> N["Save()"]
    
    I --> C
    J --> C
    K --> E
    L --> E
    M --> D
    N --> D
```

Sources: [Source/Urho3D/Scene/Serializable.cpp:39-46](), [Source/Urho3D/Scene/Scene.cpp:95-246]()

The serialization system is based on attributes that are registered for each class. Each attribute defines how a property should be serialized and deserialized.

## User Interface System

The UI system forms a hierarchy similar to the scene graph, but specialized for 2D user interface elements:

```mermaid
classDiagram
    class "UIElement" {
        +SetPosition()
        +SetSize()
        +SetAlignment()
        +CreateChild()
        +RemoveChild()
    }
    
    class "BorderImage" {
        +SetTexture()
        +SetImageRect()
        +SetBorder()
    }
    
    class "Button" {
        +SetPressedOffset()
        +SetPressedColor()
    }
    
    class "ListView" {
        +AddItem()
        +RemoveItem()
        +SetSelection()
    }
    
    class "ScrollView" {
        +SetContentElement()
        +SetViewPosition()
    }
    
    UIElement <|-- BorderImage
    BorderImage <|-- Button
    UIElement <|-- ScrollView
    ScrollView <|-- ListView
    
    UIElement *-- UIElement : contains
```

Sources: [Source/Urho3D/UI/UIElement.cpp:76-91](), [Source/Urho3D/UI/UIElement.cpp:140-150](), [Source/Urho3D/UI/ListView.cpp:148-171]()

The UI system shares many architectural similarities with the scene system, including:

1. Hierarchical parent-child relationships
2. Component-like functionality
3. Event-based interaction
4. Serialization capabilities

## Resource System

The resource system manages loading, caching, and unloading of various asset types:

```mermaid
classDiagram
    class "ResourceCache" {
        +GetResource()
        +ReleaseResource()
        +ReleaseAllResources()
        +AddResourceDir()
        +AddPackageFile()
    }
    
    class "Resource" {
        +Load()
        +Save()
        +SetName()
        +GetName()
    }
    
    class "Image" {
        +SetSize()
        +GetWidth()
        +GetHeight()
    }
    
    class "Model" {
        +SetGeometry()
        +GetGeometry()
    }
    
    class "Material" {
        +SetShaderParameter()
        +SetTexture()
    }
    
    Resource <|-- Image
    Resource <|-- Model
    Resource <|-- Material
    
    ResourceCache o-- Resource : manages
```

Sources: [Source/Urho3D/Engine/Engine.cpp:346-494]()

## Conclusion

The Core Engine Architecture of Urho3D is designed around several key principles:

1. **Modularity** - Subsystems can be enabled/disabled as needed
2. **Composition over Inheritance** - Component-based design for flexibility
3. **Serialization** - Easy saving/loading of scenes and objects
4. **Event-Driven** - Decoupled communication between systems

These design patterns enable Urho3D to be both powerful and flexible, allowing developers to create a wide range of applications and games.

For more detailed information about specific subsystems and features, refer to the related wiki pages:
- [Engine Lifecycle](#3.1)
- [Scene Graph System](#3.2)
- [Core Containers](#3.3)
- [Math Library](#3.4)
- [Rendering System](#4)
- [UI and Input System](#5)

Sources: [Source/Urho3D/Engine/Engine.cpp](), [Source/Urho3D/Scene/Node.cpp](), [Source/Urho3D/Scene/Component.cpp](), [Source/Urho3D/Scene/Scene.cpp](), [Source/Urho3D/UI/UIElement.cpp]()

---

# Page: Engine Lifecycle

# Engine Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/Sample.inl
- Source/Tools/Urho3DPlayer/Urho3DPlayer.cpp
- Source/Tools/Urho3DPlayer/Urho3DPlayer.h
- Source/Urho3D/Engine/Engine.cpp
- SourceAssets/FishBoneLogo.svg
- bin/Data/Scripts/Utilities/Sample.as
- bin/Data/Textures/FishBoneLogo.png
- bin/Data/Textures/FishBoneLogo.xml

</details>



The Engine Lifecycle in Urho3D encompasses the initialization, runtime execution, and shutdown processes of the game engine. This document explains how the engine initializes its subsystems, handles the update and rendering loop, and safely shuts down when the application terminates. For information about the Scene Graph System that interacts with the engine, see [Scene Graph System](#3.2).

## Engine Architecture Overview

The `Engine` class serves as the central component that coordinates all engine subsystems. It manages the lifecycle of various subsystems, handles the main update loop, and provides methods for applications to interface with the engine.

### Engine Subsystem Relationships

```mermaid
graph TD
    Engine["Engine"] --> Time["Time Subsystem"]
    Engine --> WorkQueue["WorkQueue Subsystem"]
    Engine --> FileSystem["FileSystem Subsystem"]
    Engine --> Log["Log Subsystem"]
    Engine --> ResourceCache["ResourceCache Subsystem"]
    Engine --> Localization["Localization Subsystem"]
    Engine --> Network["Network Subsystem"]
    Engine --> Input["Input Subsystem"]
    Engine --> Audio["Audio Subsystem"]
    Engine --> UI["UI Subsystem"]
    Engine --> Graphics["Graphics Subsystem"]
    Engine --> Renderer["Renderer Subsystem"]
    ResourceCache --> FileSystem
    Graphics --> Renderer
    Input --> UI
```

Sources: [Source/Urho3D/Engine/Engine.cpp:79-146]()

## Initialization Process

The engine initialization consists of two major phases: construction and initialization.

### Engine Construction

When an `Engine` object is created, it performs these steps:

1. Registers itself as a subsystem in the provided `Context`
2. Creates and registers core subsystems that don't depend on engine initialization:
   - Time
   - WorkQueue
   - FileSystem
   - Log (if URHO3D_LOGGING is defined)
   - ResourceCache
   - Localization
   - Network (if URHO3D_NETWORK is defined)
   - Database (if URHO3D_DATABASE is defined)
   - Input
   - Audio
   - UI
3. Registers object factories for libraries that aren't automatically registered
4. Subscribes to the E_EXITREQUESTED event

The constructor doesn't establish graphics capabilities or initialize rendering, which happens later.

```mermaid
graph TD
    A["Engine constructor"] --> B["Register Engine as Subsystem"]
    B --> C["Register core subsystems"]
    C --> D["Register object factories"]
    D --> E["Subscribe to E_EXITREQUESTED event"]
```

Sources: [Source/Urho3D/Engine/Engine.cpp:79-146]()

### Engine Initialization

After the `Engine` object is constructed, the `Initialize` method must be called with a parameter map to complete the initialization:

```mermaid
graph TD
    A["Initialize(parameters)"] --> B["Set headless mode"]
    B --> C["Detect and set Graphics API"]
    C --> D["Register Graphics/Renderer subsystems"]
    D --> E["Configure logging"]
    E --> F["Set timer period"]
    F --> G["Create worker threads"]
    G --> H["Initialize resource cache"]
    H --> I["Initialize graphics & audio"]
    I --> J["Initialize input"]
    J --> K["Initialize network"]
    K --> L["Set initialized flag"]
```

Sources: [Source/Urho3D/Engine/Engine.cpp:151-344]()

The initialization process performs these key tasks:

1. Sets headless mode based on parameters
2. Detects and selects a graphics API (OpenGL, D3D11)
3. Registers graphics-related subsystems if not in headless mode
4. Configures the Log subsystem with specified settings
5. Sets up worker threads based on CPU cores (if URHO3D_THREADING is defined)
6. Initializes the ResourceCache with resource paths and packages
7. Configures graphics and audio output with specified parameters
8. Initializes input and network subsystems
9. Sets the `initialized_` flag to true

### Resource Initialization

Resource initialization is a crucial part of the engine setup, handled by the `InitializeResourceCache` method:

1. Processes resource prefix paths
2. Adds resource paths from parameters
3. Adds resource packages
4. Adds autoload paths and their resources

Sources: [Source/Urho3D/Engine/Engine.cpp:346-494]()

## Engine Parameters

The engine is configured using a parameter map passed to the `Initialize` method. Parameters can be parsed from command-line arguments using the `ParseParameters` method.

Key parameters include:

| Parameter | Description |
|-----------|-------------|
| EP_HEADLESS | Run without graphics |
| EP_WINDOW_TITLE | Window title |
| EP_WINDOW_WIDTH | Window width |
| EP_WINDOW_HEIGHT | Window height |
| EP_FULL_SCREEN | Run in fullscreen mode |
| EP_RESOURCE_PREFIX_PATHS | Base paths to look for resources |
| EP_RESOURCE_PATHS | Resource directories |
| EP_RESOURCE_PACKAGES | Package files to use |
| EP_AUTOLOAD_PATHS | Directories for auto-loading resources |
| EP_FRAME_LIMITER | Enable/disable frame limiting |
| EP_WORKER_THREADS | Enable/disable worker threads |
| EP_SOUND | Enable/disable sound |
| EP_SHADOWS | Enable/disable shadows |

Sources: [Source/Urho3D/Engine/Engine.cpp:825-1005]()

## Runtime Execution

### The Main Loop

Once initialized, the engine executes its main loop via the `RunFrame` method, which is called repeatedly until the application exits:

```mermaid
graph TD
    A["RunFrame()"] --> B["Check exit condition"]
    B --> C["Begin frame (Time subsystem)"]
    C --> D["Check if minimized"]
    D -->|Minimized| E["Pause audio if configured"]
    D -->|Not minimized| F["Call Update()"]
    F --> G["Call Render()"]
    G --> H["Apply frame limit"]
    H --> I["End frame (Time subsystem)"]
```

Sources: [Source/Urho3D/Engine/Engine.cpp:496-552]()

The `RunFrame` method:
1. Checks if the engine should exit
2. Begins a new frame via the Time subsystem
3. Pauses updates and audio if minimized (when pauseMinimized_ is enabled)
4. Calls the `Update` method to process logic
5. Calls the `Render` method to render the scene
6. Applies frame limiting based on FPS settings
7. Ends the frame via the Time subsystem

### Update Process

The `Update` method sends a sequence of events that drive the application logic:

```mermaid
graph TD
    A["Update()"] --> B["Send E_UPDATE event"]
    B --> C["Send E_POSTUPDATE event"]
    C --> D["Send E_RENDERUPDATE event"]
    D --> E["Send E_POSTRENDERUPDATE event"]
```

Sources: [Source/Urho3D/Engine/Engine.cpp:712-731]()

These events allow application code to perform updates at appropriate times in the frame cycle:
- E_UPDATE: Main logic update
- E_POSTUPDATE: Post-processing after main logic
- E_RENDERUPDATE: Updates related to rendering
- E_POSTRENDERUPDATE: Final updates after rendering

### Rendering Process

The `Render` method handles scene rendering if not in headless mode:

```mermaid
graph TD
    A["Render()"] -->|Headless mode| B["Return (no rendering)"]
    A -->|Normal mode| C["Graphics::BeginFrame()"]
    C --> D["Renderer::Render()"]
    D --> E["UI::Render()"]
    E --> F["Graphics::EndFrame()"]
```

Sources: [Source/Urho3D/Engine/Engine.cpp:733-748]()

The rendering process:
1. Begins a new frame in the Graphics subsystem
2. Renders the scene via the Renderer subsystem
3. Renders the UI via the UI subsystem
4. Ends the frame in the Graphics subsystem

### Frame Limiting

The `ApplyFrameLimit` method controls the frame rate according to the configured settings:

1. Determines the maximum FPS based on whether the application has focus
2. Waits until the target frame time has elapsed
3. Calculates the time step for the next frame
4. Smooths the time step for stable simulation

Sources: [Source/Urho3D/Engine/Engine.cpp:750-823]()

## Engine Shutdown

The engine shutdown process ensures that resources are properly cleaned up:

```mermaid
graph TD
    A["Exit()"] --> B["Platform-specific checks"]
    B --> C["Call DoExit()"]
    C --> D["Close Graphics subsystem"]
    D --> E["Set exiting_ flag to true"]
```

Sources: [Source/Urho3D/Engine/Engine.cpp:625-1027]()

The shutdown sequence is:
1. The `Exit` method initiates shutdown with platform-specific checks
2. The `DoExit` method closes the Graphics subsystem
3. The `exiting_` flag is set to true, causing the main loop to exit
4. The Engine destructor will automatically clean up remaining resources

## Application Integration

User applications interact with the engine lifecycle through the `Application` class:

```mermaid
graph TD
    A["Main entry point"] --> B["Create Application"]
    B --> C["Create Context & Engine"]
    C --> D["Application::Setup()"]
    D --> E["Configure Engine parameters"]
    E --> F["Engine::Initialize()"]
    F --> G["Application::Start()"]
    G --> H["Main loop"]
    H --> I["Engine::RunFrame()"]
    I --> J["Check Engine::exiting_"]
    J -->|Not exiting| I
    J -->|Exiting| K["Application::Stop()"]
    K --> L["Exit application"]
```

Sources: [Source/Tools/Urho3DPlayer/Urho3DPlayer.cpp:23-202](), [Source/Samples/Sample.inl:26-396]()

The application integration flow:
1. The main function creates an Application instance
2. The Application sets up engine parameters in its `Setup` method
3. The Engine is initialized with these parameters
4. The Application sets up its logic in the `Start` method
5. The main loop calls `Engine::RunFrame()` repeatedly
6. When the engine is exiting, the Application's `Stop` method is called
7. The application exits

## Debug Tools

The Engine provides methods to create debug tools during runtime:

1. `CreateConsole()`: Creates a console for command input
2. `CreateDebugHud()`: Creates a debug HUD for displaying performance statistics

Sources: [Source/Urho3D/Engine/Engine.cpp:554-584]()

## Custom Time Step Management

The Engine allows for control over the simulation time step:

1. `SetTimeStepSmoothing(int frames)`: Sets the number of frames for time step smoothing
2. `SetMinFps(int fps)`: Sets the minimum FPS (caps maximum time step)
3. `SetMaxFps(int fps)`: Sets the maximum FPS (caps minimum time step)
4. `SetNextTimeStep(float seconds)`: Forces a specific time step for the next frame

Sources: [Source/Urho3D/Engine/Engine.cpp:587-623]()

## Example Application Integration

Here's how a typical application integrates with the engine lifecycle:

```cpp
// Create application instance
UniquePtr<Context> context(new Context());
UniquePtr<Application> application(new MyApplication(context));

// Setup, initialize and start
application->Setup();
if (application->GetEngine()->Initialize(application->GetEngineParameters()))
{
    application->Start();
    
    // Main loop
    while (!application->GetEngine()->IsExiting())
        application->GetEngine()->RunFrame();
    
    application->Stop();
}
```

The `URHO3D_DEFINE_APPLICATION_MAIN` macro encapsulates this pattern, making it easier to create Urho3D applications.

Sources: [Source/Tools/Urho3DPlayer/Urho3DPlayer.cpp:23-25](), [Source/Samples/Sample.inl:38-53]()

---

# Page: Scene Graph System

# Scene Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Urho3D/AngelScript/APITemplates.h
- Source/Urho3D/Scene/Component.cpp
- Source/Urho3D/Scene/Component.h
- Source/Urho3D/Scene/Node.cpp
- Source/Urho3D/Scene/Node.h
- Source/Urho3D/Scene/Scene.cpp
- Source/Urho3D/Scene/Scene.h
- Source/Urho3D/Scene/Serializable.cpp
- Source/Urho3D/Scene/UnknownComponent.cpp
- Source/Urho3D/UI/ListView.cpp
- Source/Urho3D/UI/ListView.h
- Source/Urho3D/UI/ScrollBar.cpp
- Source/Urho3D/UI/Slider.cpp
- Source/Urho3D/UI/Sprite.cpp
- Source/Urho3D/UI/UIElement.cpp
- Source/Urho3D/UI/UIElement.h

</details>



The Scene Graph System is the core architecture in Urho3D that manages the hierarchical organization of game objects (nodes) and their behaviors (components). This page explains how the scene graph is structured, how nodes and components interact, and how to effectively use this system to build your game worlds.

For information about scene serialization and loading, see [Scene Management](#5).

## Scene Graph Architecture

The Urho3D scene graph is built around a parent-child hierarchy of nodes, with components attached to those nodes to provide specific functionality. This design follows the composition pattern, where complex behaviors emerge from combining simpler components rather than through inheritance.

```mermaid
classDiagram
    class Serializable {
        +Load()
        +Save()
        +LoadXML()
        +SaveXML()
        +LoadJSON()
        +SaveJSON()
    }
    
    class Animatable {
        +GetAttributeAnimation()
        +SetAttributeAnimation()
    }
    
    class Node {
        +Vector3 position_
        +Quaternion rotation_
        +Vector3 scale_
        +components_
        +children_
        +CreateChild()
        +CreateComponent()
        +GetChild()
        +GetComponent()
    }
    
    class Scene {
        +replicatedNodes_
        +localNodes_
        +Update()
        +LoadAsync()
    }
    
    class Component {
        +Node* node_
        +bool enabled_
        +SetEnabled()
        +IsEnabled()
    }
    
    Serializable <|-- Animatable
    Animatable <|-- Node
    Animatable <|-- Component
    Node <|-- Scene
    Node "1" *-- "*" Component : owns
    Node "1" *-- "*" Node : contains
```

The hierarchy flows from `Serializable` which provides serialization functionality, to `Animatable` which adds attribute animation capability, and then to both `Node` and `Component` classes. A `Scene` is a specialized root-level `Node` that contains all other nodes.

Sources: [Source/Urho3D/Scene/Node.h:61-131]()</a>, [Source/Urho3D/Scene/Component.h:30-45]()</a>, [Source/Urho3D/Scene/Scene.h:68-76]()</a>

## Nodes

Nodes are the fundamental building blocks of the scene graph. Each node can have:
- Position, rotation, and scale in 3D space
- Multiple child nodes
- Multiple components that define behavior

### Node Hierarchy

```mermaid
graph TD
    subgraph "Scene (Root Node)"
        RootNodeA["Node A (Parent)"]
        RootNodeB["Node B (Parent)"]
        
        subgraph "Node A Children"
            NodeA1["Node A1 (Child)"]
            NodeA2["Node A2 (Child)"]
            
            subgraph "Node A1 Children"
                NodeA1a["Node A1a (Grandchild)"]
                NodeA1b["Node A1b (Grandchild)"]
            end
        end
        
        subgraph "Node B Children"
            NodeB1["Node B1 (Child)"]
            NodeB2["Node B2 (Child)"]
        end
        
        RootNodeA --- NodeA1
        RootNodeA --- NodeA2
        NodeA1 --- NodeA1a
        NodeA1 --- NodeA1b
        RootNodeB --- NodeB1
        RootNodeB --- NodeB2
    end
```

Nodes form a tree structure, with one node serving as the parent to multiple child nodes. This hierarchy is used for:

1. **Spatial relationships**: Child nodes inherit transformations from their parents.
2. **Organization**: Logical grouping of related game elements.
3. **Batch operations**: Operations on parent nodes often cascade to children.

Each node has a unique ID within its scene, and can be replicated across the network or exist locally only.

Sources: [Source/Urho3D/Scene/Node.cpp:765-770]()</a>, [Source/Urho3D/Scene/Node.cpp:777-837]()</a>

### Node Creation

Nodes can be created in several ways:

```cpp
// Create a child node directly
Node* childNode = parentNode->CreateChild("MyNode");

// Create a child node with specific ID and creation mode
Node* replicatedNode = parentNode->CreateChild("ReplicatedNode", REPLICATED, nodeId);
Node* localNode = parentNode->CreateChild("LocalNode", LOCAL);

// Create a temporary node that will be automatically removed when no longer referenced
Node* tempNode = parentNode->CreateTemporaryChild("TempNode");
```

The Scene class manages ID assignment, tracking node creation and deletion to ensure unique IDs.

Sources: [Source/Urho3D/Scene/Node.cpp:765-775]()</a>, [Source/Urho3D/Scene/Scene.cpp:232-246]()</a>

### Node Transformation

Nodes have position, rotation, and scale properties that determine their spatial relationship to their parent and the world. The transformation system manages both local and world space coordinates.

```mermaid
graph TD
    subgraph "Transform Hierarchy"
        LocalTransform["Local Transform (relative to parent)"]
        WorldTransform["World Transform (absolute)"]
        ParentTransform["Parent Transform"]
        
        ParentTransform --> |"Inherited by"| LocalTransform
        LocalTransform --> |"Multiplied to get"| WorldTransform
    end
    
    subgraph "Transform Components"
        Position["position_ (Vector3)"]
        Rotation["rotation_ (Quaternion)"]
        Scale["scale_ (Vector3)"]
        
        Position --> LocalTransform
        Rotation --> LocalTransform
        Scale --> LocalTransform
    end
    
    subgraph "Transform Operations"
        SetPosition["SetPosition()"]
        SetWorldPosition["SetWorldPosition()"]
        Translate["Translate()"]
        Rotate["Rotate()"]
        LookAt["LookAt()"]
        
        SetPosition --> Position
        SetWorldPosition --> WorldTransform
        Translate --> Position
        Rotate --> Rotation
        LookAt --> Rotation
    end
```

When a node's transformation changes, it's marked "dirty" which triggers a recalculation of world transformations for itself and all its children. This design efficiently handles complex hierarchies by only recalculating when needed.

Sources: [Source/Urho3D/Scene/Node.cpp:415-458]()</a>, [Source/Urho3D/Scene/Node.cpp:486-535]()</a>, [Source/Urho3D/Scene/Node.cpp:715-762]()</a>

### Node Tagging System

Nodes support a tagging system that allows for flexible categorization and lookup. Tags are string identifiers that can be added to any node.

```cpp
// Add tags to a node
node->AddTag("Enemy");
node->AddTag("Flying");

// Check if a node has a specific tag
if (node->HasTag("Enemy")) {
    // Handle enemy behavior
}

// Find nodes by tag
Vector<Node*> enemies;
scene->GetNodesWithTag(enemies, "Enemy");
```

Tags provide a convenient way to classify nodes without requiring specific inheritance hierarchies or component combinations.

Sources: [Source/Urho3D/Scene/Node.cpp:318-362]()</a>, [Source/Urho3D/Scene/Scene.cpp:1256-1276]()</a>

## Components

Components define behavior and properties for nodes. They adhere to the Component-Entity pattern, where specialized functionality is encapsulated in discrete components rather than through subclassing.

### Component Architecture

```mermaid
graph TD
    subgraph "Node"
        Components["components_ (Vector of Components)"]
    end
    
    subgraph "Component Types"
        GenericComponent["Component (Base Class)"]
        PhysicsComponent["Physics Components"]
        RenderingComponent["Rendering Components"]
        LogicComponent["Logic Components"]
        AudioComponent["Audio Components"]
        CustomComponent["Custom Components"]
    end
    
    Components --> GenericComponent
    GenericComponent --> PhysicsComponent
    GenericComponent --> RenderingComponent
    GenericComponent --> LogicComponent
    GenericComponent --> AudioComponent
    GenericComponent --> CustomComponent
    
    subgraph "Component Operations"
        CreateComponent["CreateComponent()"]
        GetComponent["GetComponent()"]
        RemoveComponent["RemoveComponent()"]
        SetEnabled["SetEnabled()"]
    end
    
    CreateComponent --> Components
    GetComponent --> Components
    RemoveComponent --> Components
    SetEnabled --> GenericComponent
```

Components are managed by their parent node and always have a reference to that node. Each component has a unique ID within the scene and can be enabled or disabled independently.

Sources: [Source/Urho3D/Scene/Component.h:30-45]()</a>, [Source/Urho3D/Scene/Component.cpp:32-40]()</a>

### Component Creation and Registration

Components must be registered with the engine's context to be available for creation:

```cpp
// In component's RegisterObject method
void MyComponent::RegisterObject(Context* context)
{
    context->RegisterFactory<MyComponent>();
    
    // Register attributes
    URHO3D_ATTRIBUTE("My Attribute", myAttribute_, defaultValue, AM_DEFAULT);
}
```

Once registered, components can be created on a node:

```cpp
// Create a component by type
Component* component = node->CreateComponent<RigidBody>();

// Create with specific creation mode
Component* localComponent = node->CreateComponent<RigidBody>(LOCAL);

// Get or create (returns existing if found)
Component* component = node->GetOrCreateComponent<RigidBody>();
```

Sources: [Source/Urho3D/Scene/Node.cpp:889-915]()</a>, [Source/Urho3D/Scene/Component.cpp:26-39]()</a>

### Component Lifecycle

Components follow this general lifecycle:

1. **Creation**: Component is created and added to a node
2. **Initialization**: `OnNodeSet()` is called when the node is assigned
3. **Operation**: Component is enabled/disabled, receives updates
4. **Removal**: Component is removed from node, either explicitly or when the node is destroyed

Components can react to node events such as transformation changes by implementing the appropriate virtual methods:

```cpp
// Called when the node's transformation changes
void MyComponent::OnMarkedDirty(Node* node)
{
    // Update internal state based on node transformation
}

// Called when component is enabled/disabled
void MyComponent::OnSetEnabled()
{
    // React to enabled state change
}
```

Sources: [Source/Urho3D/Scene/Component.cpp:97-119]()</a>, [Source/Urho3D/Scene/Component.cpp:215-229]()</a>

## Scene Management

The `Scene` class serves as the root node of the scene graph hierarchy. It performs special functions beyond what a normal node does:

1. Manages node and component ID allocation
2. Provides scene-wide update mechanisms
3. Handles serialization of the entire scene graph
4. Manages asynchronous loading
5. Provides scene-wide queries and lookups

```mermaid
graph TD
    subgraph "Scene Functionality"
        RootNode["Scene (Root Node)"]
        UpdateLoop["Update Loop"]
        LoadSave["Load/Save Operations"]
        NodeRegistry["Node/Component Registry"]
        NetworkSync["Network Synchronization"]
    end
    
    RootNode --> UpdateLoop
    RootNode --> LoadSave
    RootNode --> NodeRegistry
    RootNode --> NetworkSync
    
    subgraph "Node/Component Management"
        ReplicatedNodes["replicatedNodes_ (HashMap)"]
        LocalNodes["localNodes_ (HashMap)"]
        IDAllocation["ID Allocation"]
    end
    
    NodeRegistry --> ReplicatedNodes
    NodeRegistry --> LocalNodes
    NodeRegistry --> IDAllocation
    
    subgraph "Update Process"
        TimeStep["timeStep_"]
        UpdateEvent["E_UPDATE Event"]
        ComponentUpdates["Component Updates"]
    end
    
    UpdateLoop --> TimeStep
    UpdateLoop --> UpdateEvent
    UpdateEvent --> ComponentUpdates
```

The scene class maintains separate hashmaps for replicated and local nodes to efficiently manage different networking requirements.

Sources: [Source/Urho3D/Scene/Scene.h:68-76]()</a>, [Source/Urho3D/Scene/Scene.cpp:39-75]()</a>, [Source/Urho3D/Scene/Scene.cpp:219-230]()</a>

## Common Operations

### Node Hierarchy Navigation

```cpp
// Getting child nodes
Node* child = node->GetChild("ChildName");
Node* childByIndex = node->GetChild(0);

// Retrieving all children
Vector<Node*> allChildren = node->GetChildren(true); // true = recursive

// Finding by tag
Vector<Node*> taggedNodes = node->GetChildrenWithTag("Enemy", true);
```

### Component Access

```cpp
// Getting a specific component by type
RigidBody* body = node->GetComponent<RigidBody>();

// Getting all components of a type
Vector<Component*> components;
node->GetComponents(components, RigidBody::GetTypeStatic());

// Alternative template approach
Vector<RigidBody*> bodies;
node->GetComponents<RigidBody>(bodies);
```

### Transformation Operations

```cpp
// Setting position (local space)
node->SetPosition(Vector3(1.0f, 2.0f, 3.0f));

// Setting position (world space)
node->SetWorldPosition(Vector3(1.0f, 2.0f, 3.0f));

// Relative movement
node->Translate(Vector3(0.0f, 1.0f, 0.0f), TransformSpace::Local);

// Rotation
node->Rotate(Quaternion(30.0f, Vector3::UP));

// Looking at a target
node->LookAt(targetPosition);
```

### Useful Transform Operations

For converting between local and world space:

```cpp
// Local to world conversion
Vector3 worldPos = node->LocalToWorld(localPos);

// World to local conversion
Vector3 localPos = node->WorldToLocal(worldPos);
```

Sources: [Source/Urho3D/Scene/Node.cpp:1167-1187]()</a>, [Source/Urho3D/Scene/Node.cpp:1212-1230]()</a>, [Source/Urho3D/Scene/Component.cpp:242-257]()</a>

## Best Practices

1. **Hierarchy organization**: Design your scene graph to match the logical structure of your game objects. Group related objects under parent nodes.

2. **Component composition**: Use components for specific functionality rather than creating complex node inheritance hierarchies.

3. **Tag usage**: Use tags for categorization that cuts across hierarchy or component boundaries.

4. **Transform optimization**: Be mindful of deep hierarchies as they can impact performance when transformations propagate.

5. **Local vs. replicated**: Use local nodes/components for objects that don't need network synchronization.

6. **Temporary objects**: Use temporary nodes for short-lived objects to avoid manual cleanup.

7. **Scene queries**: Use scene's query functions (by tag, etc.) for efficient lookups rather than manual traversal.

8. **Serialization**: For complex objects, implement proper serialization in your custom components to ensure scene saving/loading works correctly.

By following these guidelines and understanding the scene graph architecture, you can build efficient and well-organized game worlds in Urho3D.

Sources: [Source/Urho3D/Scene/Node.h:61-131]()</a>, [Source/Urho3D/Scene/Component.h:30-45]()</a>, [Source/Urho3D/Scene/Scene.h:68-76]()</a>

---

# Page: Core Containers

# Core Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/ThirdParty/Assimp/CMakeLists.txt
- Source/ThirdParty/Assimp/code/CMakeLists.txt
- Source/Tools/Tests/Container/Str.cpp
- Source/Tools/Tests/ForceAssert.h
- Source/Tools/Tests/Main.cpp
- Source/Urho3D/Container/Allocator.cpp
- Source/Urho3D/Container/Allocator.h
- Source/Urho3D/Container/ArrayPtr.h
- Source/Urho3D/Container/HashMap.h
- Source/Urho3D/Container/HashSet.h
- Source/Urho3D/Container/LinkedList.h
- Source/Urho3D/Container/List.h
- Source/Urho3D/Container/Ptr.h
- Source/Urho3D/Container/Str.cpp
- Source/Urho3D/Container/Str.h
- Source/Urho3D/Container/Vector.h
- Source/Urho3D/Graphics/OctreeQuery.h
- Source/Urho3D/Math/StringHash.cpp
- Source/Urho3D/Math/StringHash.h
- script/.bash_helpers.sh
- script/cmake_ios.sh
- script/cmake_tvos.sh
- script/cmake_xcode.sh

</details>



## Purpose and Scope

This document provides detailed information about Urho3D's core container classes, which are custom implementations of common data structures. These containers serve as the foundation for data management throughout the engine, offering optimized performance characteristics and consistent interfaces tailored specifically for game development needs.

The core containers in Urho3D provide similar functionality to the C++ Standard Library containers but with customizations for game engine requirements such as memory management control, consistent cross-platform behavior, and integration with Urho3D's object model.

> Note: For information about the math library, including vectors, matrices, and quaternions used for 3D mathematics, see [Math Library](#3.4).

## Container Overview

```mermaid
classDiagram
    class "VectorBase" {
        #buffer_: u8*
        #size_: i32
        #capacity_: i32
        +Reserve()
        +Resize()
    }
    
    class "Vector~T~" {
        +Push()
        +Pop()
        +Insert()
        +Erase()
        +Find()
        +Contains()
    }
    
    class "HashBase" {
        #allocator_: AllocatorBlock*
        #head_: HashNodeBase*
        #tail_: HashNodeBase*
        #ptrs_: HashNodeBase**
        #setSize(i32)
    }
    
    class "HashMap~K,V~" {
        +Insert()
        +Find()
        +Erase()
        +Contains()
        +Rehash()
    }
    
    class "HashSet~T~" {
        +Insert()
        +Erase()
        +Contains()
        +Find()
    }
    
    class "ListBase" {
        #allocator_: AllocatorBlock*
        #head_: ListNodeBase*
        #tail_: ListNodeBase*
        #size_: i32
    }
    
    class "List~T~" {
        +Push()
        +PushFront()
        +Pop()
        +PopFront()
        +Insert()
        +Erase()
        +Find()
    }
    
    class "String" {
        +Append()
        +Insert()
        +Replace()
        +Find()
        +Substring()
        +ToLower()/ToUpper()
    }
    
    class "SharedPtr~T~" {
        -ptr_: T*
        +AddRef()
        +ReleaseRef()
        +Reset()
    }
    
    class "WeakPtr~T~" {
        -ptr_: T*
        -refCount_: RefCount*
        +Lock()
        +Expired()
    }
    
    VectorBase <|-- "Vector~T~"
    HashBase <|-- "HashMap~K,V~"
    HashBase <|-- "HashSet~T~"
    ListBase <|-- "List~T~"
```

Sources: [Source/Urho3D/Container/Vector.h](), [Source/Urho3D/Container/HashMap.h](), [Source/Urho3D/Container/HashSet.h](), [Source/Urho3D/Container/List.h](), [Source/Urho3D/Container/Str.h](), [Source/Urho3D/Container/Ptr.h]()

## Memory Management

Urho3D containers use custom memory allocation strategies for performance and control. The allocator system provides fixed-size block allocation used by containers like `HashMap`, `HashSet`, and `List`. This approach improves performance by reducing memory fragmentation and minimizing allocator calls.

```mermaid
flowchart TD
    subgraph "Memory Allocation System"
        Allocator["Allocator~T~"]
        AllocatorBlock["AllocatorBlock"]
        AllocatorNode["AllocatorNode"]
    end
    
    subgraph "Container Usage"
        HashBase --> Allocator
        ListBase --> Allocator
    end
    
    AllocatorBlock -- "contains" --> AllocatorNode
    Allocator -- "uses" --> AllocatorBlock
    
    AllocatorBlock -- "next_" --> AllocatorBlock
    AllocatorNode -- "next_" --> AllocatorNode
```

Sources: [Source/Urho3D/Container/Allocator.h](), [Source/Urho3D/Container/Allocator.cpp]()

### Key Allocator Components

- **AllocatorBlock**: Manages a block of memory containing multiple nodes
- **AllocatorNode**: Individual elements within a block
- **Allocator\<T\>**: Template class that allocates objects of type T

## Vector

The `Vector` container is a dynamic array implementation similar to C++'s `std::vector`. It provides sequential storage with random access capabilities and automatic memory management.

### Memory Layout

```mermaid
flowchart LR
    subgraph "Vector~T~"
        Buffer["buffer_: u8*"]
        Size["size_: i32"]
        Capacity["capacity_: i32"]
    end
    
    Buffer -- "points to" --> Elements["Elements in memory [0..size-1]"]
    Capacity -- "allocated space" --> MemoryBlock["Memory block [0..capacity-1]"]
```

### Key Features

- Template-based implementation for any type
- Automatic resizing and memory management
- Optimizations for POD (Plain Old Data) types
- Methods for adding, removing, and finding elements

### Usage Example

```cpp
Vector<int> numbers;            // Create empty vector
numbers.Push(10);               // Add elements
numbers.Push(20);
numbers.Push(30);
int secondElement = numbers[1]; // Random access (20)
numbers.Erase(0);               // Remove first element
```

Sources: [Source/Urho3D/Container/Vector.h:1-963]()

## HashMap

The `HashMap` is an associative container that maps keys to values using a hash function. It provides fast lookups with average constant-time complexity.

### Structure Overview

```mermaid
flowchart TD
    subgraph "HashMap Structure"
        HashTable["Hash Table (ptrs_)"]
        NodeChain["Node Chains (Buckets)"]
        NodeList["Linked List of All Nodes"]
    end

    HashTable -- "points to" --> NodeChain
    NodeChain -- "down_ pointers" --> Nodes["Nodes in same bucket"]
    NodeList -- "next_/prev_ pointers" --> AllNodes["All nodes in insertion order"]
```

### Key Features

- Key-value association with fast lookup
- Custom hash function for different key types
- Automatic rehashing when load factor exceeds threshold
- Iteration through elements in insertion order

### Key Classes

- **HashMap\<T, U\>**: Main template class
- **KeyValue**: Entry holding both key and value
- **Node**: Hash map node with linked list pointers
- **Iterator/ConstIterator**: Iteration through the map

Sources: [Source/Urho3D/Container/HashMap.h:1-772]()

## String

The `String` class provides UTF-8 string handling with numerous manipulation functions. It features both stack-based small string optimization and heap allocation for larger strings.

### Implementation Details

```mermaid
flowchart TD
    String -- "uses" --> StringStorage["String Storage"]
    StringStorage -- "if small" --> ShortString["ShortString (Stack-based storage)"]
    StringStorage -- "if large" --> LongString["LongString (Heap-based storage)"]
    
    ShortString -- "capacity" --> SHORT_STRING_CAPACITY["SHORT_STRING_CAPACITY (~15 bytes)"]
    LongString -- "points to" --> HeapBuffer["Heap-allocated buffer"]
```

### Key Features

- UTF-8 encoding support
- Small string optimization (strings under ~15 bytes stored on stack)
- Wide range of string manipulation functions
- Case-insensitive comparison options
- String splitting and joining

### Notable Methods

- **Find/FindLast**: Search for substrings or characters
- **Replace**: Replace substrings or characters
- **Substring**: Extract portions of strings
- **Split/Join**: Convert between strings and string arrays
- **ToUpper/ToLower**: Case conversion with UTF-8 support

Sources: [Source/Urho3D/Container/Str.h:1-608](), [Source/Urho3D/Container/Str.cpp:1-1072]()

## Smart Pointers

Urho3D provides reference-counted smart pointers for automatic memory management of objects.

### Pointer Types

```mermaid
classDiagram
    class "RefCounted" {
        -refCount_: RefCount*
        +AddRef()
        +ReleaseRef()
        +Refs()
        +WeakRefs()
    }
    
    class "RefCount" {
        +refs_: int
        +weakRefs_: int
    }
    
    class "SharedPtr~T~" {
        -ptr_: T*
        +AddRef()
        +ReleaseRef()
        +Reset()
        +StaticCast()
        +DynamicCast()
    }
    
    class "WeakPtr~T~" {
        -ptr_: T*
        -refCount_: RefCount*
        +Lock()
        +Expired()
    }
    
    RefCounted -- RefCount : has >
    SharedPtr~T~ ..> RefCounted : references >
    WeakPtr~T~ ..> RefCount : references >
```

### Key Features

- **SharedPtr\<T\>**: Reference-counting smart pointer that keeps objects alive
- **WeakPtr\<T\>**: Non-owning reference that doesn't prevent destruction
- **Intrusive reference counting** via the RefCounted base class
- **Type-safety** with support for casting between pointer types

### Usage Patterns

```cpp
SharedPtr<Node> node = MakeShared<Node>();  // Create with reference count 1
WeakPtr<Node> weakNode = node;              // Create weak reference
SharedPtr<Node> strongNode = weakNode.Lock(); // Convert weak to strong if alive
```

Sources: [Source/Urho3D/Container/Ptr.h:1-554]()

## Other Containers

### HashSet

`HashSet` is similar to `HashMap` but stores only keys without associated values. It provides constant-time average lookups, insertions, and removals.

```cpp
HashSet<String> uniqueNames;
uniqueNames.Insert("John");  // Add elements
uniqueNames.Insert("Alice");
bool hasJohn = uniqueNames.Contains("John");  // true
```

Sources: [Source/Urho3D/Container/HashSet.h:1-545]()

### List

`List` is a doubly-linked list implementation providing constant-time insertions and removals at any position once an iterator is obtained.

```cpp
List<int> numbers;
numbers.PushFront(10);  // Add to front
numbers.Push(20);       // Add to back
```

Sources: [Source/Urho3D/Container/List.h:1-551]()

### LinkedList

`LinkedList` is a singly-linked list designed for intrusive linking, where elements must inherit from `LinkedListNode`.

```cpp
class MyNode : public LinkedListNode { /* ... */ };
LinkedList<MyNode> nodeList;
auto* newNode = new MyNode();
nodeList.Insert(newNode);
```

Sources: [Source/Urho3D/Container/LinkedList.h:1-176]()

## Common Usage Patterns

### Container Relationships

```mermaid
flowchart TD
    subgraph "Engine Core"
        Scene["Scene Graph"]
        Resources["Resource System"]
        Events["Event System"]
    end
    
    Scene -- "uses" --> Vector["Vector~Component*~"]
    Scene -- "uses" --> HashMap["HashMap~StringHash,Node*~"]
    
    Resources -- "uses" --> SharedPtr["SharedPtr~Resource~"]
    Resources -- "uses" --> HashMap2["HashMap~StringHash,ResourceGroup~"]
    
    Events -- "uses" --> HashMap3["HashMap~StringHash,Vector~EventHandler*~~"]
    Events -- "uses" --> String["Event type names"]
```

### Performance Considerations

- **Vector**: Best for frequent iteration and random access
- **HashMap/HashSet**: Best for lookups by key
- **List**: Best for frequent insertions/removals at arbitrary positions
- **String**: Optimized for small strings with stack allocation
- **Smart Pointers**: Use to manage object lifetimes and prevent memory leaks

## StringHash

The `StringHash` class deserves special mention as it's central to Urho3D's type and resource identification system. It provides fast string-to-integer hash conversion for efficient lookups.

```mermaid
flowchart LR
    String["String (eg. 'Position')"] -- "Calculate()" --> StringHash["StringHash (32-bit integer)"]
    StringHash -- "Used as key in" --> HashMap["HashMap~StringHash,T~"]
```

Key features:
- 32-bit hash values from strings
- Compile-time hashing with constexpr
- Debug mode string tracking for easier debugging
- Used throughout engine for event types, attribute names, and resource types

Sources: [Source/Urho3D/Math/StringHash.h:1-120](), [Source/Urho3D/Math/StringHash.cpp:1-76]()

## Conclusion

Urho3D's core containers provide the foundation for data management throughout the engine. By implementing its own container classes rather than using the C++ Standard Library directly, Urho3D gains:

1. Consistent cross-platform behavior
2. Custom memory management suited for game development
3. Integration with the engine's type system and object model
4. Performance optimizations for game-specific use cases

These containers are used extensively throughout all engine subsystems, and understanding them is essential for effective Urho3D development.

---

# Page: Math Library

# Math Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Urho3D/Math/BoundingBox.cpp
- Source/Urho3D/Math/BoundingBox.h
- Source/Urho3D/Math/Color.cpp
- Source/Urho3D/Math/Color.h
- Source/Urho3D/Math/MathDefs.h
- Source/Urho3D/Math/Matrix3.cpp
- Source/Urho3D/Math/Matrix3.h
- Source/Urho3D/Math/Matrix3x4.cpp
- Source/Urho3D/Math/Matrix3x4.h
- Source/Urho3D/Math/Matrix4.h
- Source/Urho3D/Math/Quaternion.cpp
- Source/Urho3D/Math/Quaternion.h
- Source/Urho3D/Math/Rect.cpp
- Source/Urho3D/Math/Rect.h
- Source/Urho3D/Math/Vector2.cpp
- Source/Urho3D/Math/Vector2.h
- Source/Urho3D/Math/Vector3.h
- Source/Urho3D/Math/Vector4.h
- Source/Urho3D/UI/UISelectable.cpp
- Source/Urho3D/UI/UISelectable.h

</details>



The Urho3D Math Library provides fundamental mathematical utilities required for 3D graphics, physics, and game development. This library implements common data structures such as vectors, matrices, quaternions, and geometric primitives, along with essential mathematical operations and constants.

## Overview

The Math Library serves as a foundation for the entire engine, enabling operations such as vector manipulations, spatial transformations, rotations, and collision detection. It is designed to be efficient while maintaining ease of use.

```mermaid
graph TD
    subgraph "Urho3D Math Library"
        MathDefs["MathDefs.h\nConstants and Utilities"]
        
        subgraph "Vector Types"
            Vector2["Vector2/IntVector2"]
            Vector3["Vector3/IntVector3"]
            Vector4["Vector4"]
        end
        
        subgraph "Matrix Types"
            Matrix3["Matrix3\n3x3 Rotation/Scale"]
            Matrix3x4["Matrix3x4\n3x4 Transform"]
            Matrix4["Matrix4\n4x4 Projection"]
        end
        
        subgraph "Rotation"
            Quaternion["Quaternion"]
        end
        
        subgraph "Geometric Primitives"
            Rect["Rect/IntRect"]
            BoundingBox["BoundingBox"]
        end
        
        Color["Color\nRGBA"]
    end
    
    MathDefs --> Vector2
    MathDefs --> Vector3
    MathDefs --> Matrix3
    MathDefs --> Quaternion
    
    Vector2 --> Vector3
    Vector3 --> Vector4
    
    Matrix3 --> Matrix3x4
    Matrix3x4 --> Matrix4
    
    Matrix3 <--> Quaternion
    
    Vector3 --> BoundingBox
    Vector2 --> Rect
    Vector4 --> Color
```

Sources: [Source/Urho3D/Math/MathDefs.h:1-392](), [Source/Urho3D/Math/Vector2.h:1-433](), [Source/Urho3D/Math/Vector3.h:1-538](), [Source/Urho3D/Math/Matrix3x4.h:1-736]()

## Mathematical Constants and Utility Functions

### Constants

The Math Library defines essential mathematical constants in `MathDefs.h`:

| Constant | Value | Description |
|----------|-------|-------------|
| `M_PI` | 3.14159265358979323846264338327950288f | Pi |
| `M_HALF_PI` | M_PI * 0.5f | Pi/2 |
| `M_EPSILON` | 0.000001f | Small value for float comparisons |
| `M_INFINITY` | std::numeric_limits<float>::infinity() | Infinity value |
| `M_DEGTORAD` | M_PI / 180.0f | Degrees to radians conversion factor |
| `M_RADTODEG` | 1.0f / M_DEGTORAD | Radians to degrees conversion factor |

### Utility Functions

Many mathematical utility functions are available as templates:

```
Equals(T lhs, T rhs)               // Check equality with epsilon
Min(T lhs, T rhs)                  // Return smaller value
Max(T lhs, T rhs)                  // Return larger value
Abs(T value)                       // Return absolute value
Lerp(T lhs, T rhs, T t)            // Linear interpolation
Clamp(T value, T min, T max)       // Clamp value between min and max
Sin(T angle)                       // Sine of angle in degrees
Cos(T angle)                       // Cosine of angle in degrees
Tan(T angle)                       // Tangent of angle in degrees
```

Additional utilities include bit manipulation functions, random number generation, and conversion between floating-point formats.

Sources: [Source/Urho3D/Math/MathDefs.h:24-386]()

## Vector Types

### Vector2 and IntVector2

`Vector2` implements a 2D vector with floating-point components, while `IntVector2` provides an integer variant.

Key operations:
- Basic arithmetic (`+`, `-`, `*`, `/`)
- Dot product
- Length and normalization
- Component-wise operations

```cpp
Vector2 position(10.0f, 5.0f);
Vector2 direction = Vector2(1.0f, 0.0f);
float distance = position.Length();
Vector2 normalized = position.Normalized();
float dot = position.DotProduct(direction);
```

### Vector3 and IntVector3

`Vector3` extends the concept to 3D space with floating-point components, with `IntVector3` providing the integer equivalent.

Key operations include:
- All Vector2 operations plus:
- Cross product
- Orthogonalize
- Projection onto axis/plane/line
- Distance calculations

```cpp
Vector3 position(1.0f, 2.0f, 3.0f);
Vector3 direction = Vector3::FORWARD;  // (0, 0, 1)
Vector3 cross = position.CrossProduct(direction);
```

### Vector4

`Vector4` implements a 4D vector, useful for homogeneous coordinates, quaternions, and colors.

```mermaid
classDiagram
    class Vector2 {
        +float x_
        +float y_
        +Length()
        +Normalize()
        +DotProduct()
    }
    
    class IntVector2 {
        +int x_
        +int y_
        +Length()
    }
    
    class Vector3 {
        +float x_
        +float y_
        +float z_
        +Length()
        +Normalize()
        +DotProduct()
        +CrossProduct()
    }
    
    class IntVector3 {
        +int x_
        +int y_
        +int z_
        +Length()
    }
    
    class Vector4 {
        +float x_
        +float y_
        +float z_
        +float w_
        +DotProduct()
    }
    
    Vector2 <|-- Vector3 : "implicit conversion"
    Vector3 <|-- Vector4 : "implicit conversion"
    Vector2 <.. IntVector2 : "explicit conversion"
    Vector3 <.. IntVector3 : "explicit conversion"
```

All vector types include predefined constants like `ZERO`, `ONE`, `UP`, `DOWN`, etc.

Sources: [Source/Urho3D/Math/Vector2.h:13-434](), [Source/Urho3D/Math/Vector3.h:13-538](), [Source/Urho3D/Math/Vector4.h:12-223]()

## Matrix Types

### Matrix3

`Matrix3` implements a 3×3 matrix primarily used for rotation and scaling operations.

Key features:
- Matrix multiplication
- Transpose and inverse operations
- Scaling operations
- Conversion to/from rotations

### Matrix3x4

`Matrix3x4` implements a 3×4 matrix which is the primary transformation matrix in Urho3D used for scene node transforms. It combines rotation, scaling, and translation in a single matrix.

Key features:
- Transformation of vectors
- Decomposition into translation, rotation, and scale
- Inverse calculation
- Conversion to/from Matrix3 and Matrix4

### Matrix4

`Matrix4` implements a 4×4 matrix for arbitrary linear transforms including projection.

```mermaid
classDiagram
    class Matrix3 {
        +float m00_, m01_, m02_
        +float m10_, m11_, m12_
        +float m20_, m21_, m22_
        +Inverse()
        +Transpose()
        +Scaled()
    }
    
    class Matrix3x4 {
        +float m00_..m23_
        +Inverse()
        +Decompose()
        +ToMatrix3()
        +ToMatrix4()
        +Translation()
        +Rotation()
        +Scale()
    }
    
    class Matrix4 {
        +float m00_..m33_
        +Inverse()
        +Transpose()
        +Decompose()
        +ToMatrix3()
        +SetProjection()
    }
    
    class Quaternion {
        +float w_, x_, y_, z_
        +FromRotationMatrix()
        +ToRotationMatrix()
        +FromEulerAngles()
        +EulerAngles()
    }
    
    Matrix3 <--> Matrix3x4 : "conversion"
    Matrix3x4 <--> Matrix4 : "conversion"
    Matrix3 <--> Quaternion : "conversion"
```

Common transformation operations:

```cpp
// Creating a transformation matrix
Matrix3x4 transform(Vector3 position, Quaternion rotation, Vector3 scale);

// Transforming a vector
Vector3 worldPos = transform * localPos;

// Decomposing a matrix
Vector3 position;
Quaternion rotation;
Vector3 scale;
transform.Decompose(position, rotation, scale);
```

Sources: [Source/Urho3D/Math/Matrix3.h:12-325](), [Source/Urho3D/Math/Matrix3x4.h:16-736](), [Source/Urho3D/Math/Matrix4.h:19-607]()

## Quaternions

The `Quaternion` class represents rotations as a four-dimensional normalized vector (w, x, y, z), providing a more efficient and numerically stable alternative to rotation matrices.

Key features:
- Creation from angles, axes, or matrices
- Conversion to/from Euler angles and matrices
- Normalized linear and spherical interpolation (Nlerp, Slerp)
- Rotation of vectors

```cpp
// Create a quaternion from Euler angles (in degrees)
Quaternion rotation(float pitch, float yaw, float roll);

// Rotate a vector
Vector3 rotated = rotation * vector;

// Interpolate between two rotations (t goes from 0 to 1)
Quaternion interpolated = rotation1.Slerp(rotation2, t);
```

Sources: [Source/Urho3D/Math/Quaternion.h:16-471](), [Source/Urho3D/Math/Quaternion.cpp:14-313]()

## Geometric Primitives

### Rect and IntRect

`Rect` defines a 2D axis-aligned bounding rectangle with floating-point coordinates, while `IntRect` provides an integer variant.

Key features:
- Testing for point/rectangle containment
- Merging and clipping operations
- Size and position queries

### BoundingBox

`BoundingBox` defines a 3D axis-aligned bounding box, used for spatial queries, culling, and collision detection.

Key features:
- Transformation operations
- Merging and clipping
- Intersection tests with other geometric primitives
- Projection to 2D space

```cpp
// Create a bounding box from vertices
BoundingBox box(const Vector3* vertices, unsigned count);

// Test if a point is inside
Intersection result = box.IsInside(point); // INSIDE, OUTSIDE, or INTERSECTS

// Transform the box
BoundingBox transformed = box.Transformed(matrix);
```

Sources: [Source/Urho3D/Math/Rect.h:12-458](), [Source/Urho3D/Math/BoundingBox.h:25-321](), [Source/Urho3D/Math/BoundingBox.cpp:14-282]()

## Color

The `Color` class represents an RGBA color with floating-point components (typically in the range 0.0 to 1.0).

Key features:
- Conversion between different color formats (RGBA, HSL, HSV)
- Conversion to/from 32-bit packed integers
- Gamma correction
- Color manipulation and interpolation

```cpp
// Create a color
Color color(1.0f, 0.5f, 0.2f);  // RGB with alpha=1.0
Color color(1.0f, 0.5f, 0.2f, 0.8f);  // RGBA

// Convert to HSL
Vector3 hsl = color.ToHSL();

// Pack to 32-bit integer
unsigned packed = color.ToU32();
```

Sources: [Source/Urho3D/Math/Color.h:16-339](), [Source/Urho3D/Math/Color.cpp:14-560]()

## Integration with Engine Systems

The Math Library forms the foundation for many other engine systems:

```mermaid
flowchart TD
    subgraph "Math Library"
        Vector3["Vector3"]
        Matrix3x4["Matrix3x4"]
        Quaternion["Quaternion"]
        BoundingBox["BoundingBox"]
    end
    
    subgraph "Scene System"
        Node["Node"]
        Component["Component"]
        Drawable["Drawable"]
    end
    
    subgraph "Graphics System"
        Geometry["Geometry"]
        Frustum["Frustum"]
        Camera["Camera"]
    end
    
    subgraph "Physics System"
        RigidBody["RigidBody"]
        CollisionShape["CollisionShape"]
    end
    
    Node --> Matrix3x4 : "Uses for transform"
    Node --> Vector3 : "Uses for position"
    Node --> Quaternion : "Uses for rotation"
    
    Drawable --> BoundingBox : "Uses for culling"
    
    Camera --> Frustum : "Creates using matrices"
    
    RigidBody --> Vector3 : "Uses for forces"
    CollisionShape --> BoundingBox : "Uses for bounds"
```

Sources: [Source/Urho3D/Math/MathDefs.h:1-392](), [Source/Urho3D/Math/Matrix3x4.h:1-736](), [Source/Urho3D/Math/Vector3.h:1-538]()

## Performance Considerations

The Math Library includes optional SIMD optimizations for improved performance on supported platforms, automatically enabled when `URHO3D_SSE` is defined:

- Vector and matrix operations leverage SSE instructions for faster calculations
- Many operations have both a standard implementation and an optimized SSE variant
- Quaternion operations benefit significantly from SIMD optimizations

For example, in `Matrix3x4`:

```cpp
// SSE-optimized vector multiplication
Vector3 operator *(const Vector3& rhs) const
{
#ifdef URHO3D_SSE
    __m128 vec = _mm_set_ps(1.f, rhs.z_, rhs.y_, rhs.x_);
    __m128 r0 = _mm_mul_ps(_mm_loadu_ps(&m00_), vec);
    // ... more SSE operations ...
#else
    return Vector3(
        (m00_ * rhs.x_ + m01_ * rhs.y_ + m02_ * rhs.z_ + m03_),
        (m10_ * rhs.x_ + m11_ * rhs.y_ + m12_ * rhs.z_ + m13_),
        (m20_ * rhs.x_ + m21_ * rhs.y_ + m22_ * rhs.z_ + m23_)
    );
#endif
}
```

Sources: [Source/Urho3D/Math/Matrix3x4.h:244-272](), [Source/Urho3D/Math/Quaternion.h:233-255]()

## Conclusion

The Urho3D Math Library provides a comprehensive set of mathematical tools needed for game development and 3D graphics. Its careful design enables efficient computations while maintaining a clear and easy-to-use API. The library serves as the foundation for all spatial operations in the engine, from simple transformations to complex physical simulations.

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Urho3D/Graphics/Batch.cpp
- Source/Urho3D/Graphics/Batch.h
- Source/Urho3D/Graphics/Graphics.cpp
- Source/Urho3D/Graphics/Graphics.h
- Source/Urho3D/Graphics/Material.cpp
- Source/Urho3D/Graphics/Material.h
- Source/Urho3D/Graphics/Renderer.cpp
- Source/Urho3D/Graphics/Renderer.h
- Source/Urho3D/Graphics/View.cpp
- Source/Urho3D/Graphics/View.h
- Source/Urho3D/GraphicsAPI/ForceDiscreteGPU.cpp
- bin/CoreData/Shaders/GLSL/Uniforms.glsl
- bin/CoreData/Shaders/HLSL/Uniforms.hlsl
- bin/Data/Scripts/Editor/EditorMaterial.as
- bin/Data/UI/EditorMaterialWindow.xml

</details>



The Urho3D rendering system provides a comprehensive framework for 3D graphics rendering. It handles scene traversal, culling, batching, material management, lighting, shadows, and rendering using multiple graphics APIs. This page describes the architecture and components of the rendering system and how they interact to produce the final rendered output.

For information about specific graphics APIs implementation details, see [Graphics API](#4.1).

## Core Architecture

The rendering system consists of several key components that work together to render a scene:

```mermaid
flowchart TD
    subgraph "Rendering System"
        Graphics["Graphics"]
        Renderer["Renderer"]
        View["View"]
        Batch["Batch"]
        Material["Material"]
        RenderPath["RenderPath"]
        
        Renderer --> Graphics
        Renderer --> View
        View --> Batch
        View --> RenderPath
        Batch --> Material
    end
    
    subgraph "Scene System"
        Octree["Octree"]
        Drawable["Drawable"]
        Camera["Camera"]
        Light["Light"]
        
        Octree --> Drawable
    end
    
    View --> Octree
    View --> Camera
    Batch --> Drawable
    View --> Light
```

Sources: [Source/Urho3D/Graphics/View.h:90-417](), [Source/Urho3D/Graphics/Renderer.h:156-636](), [Source/Urho3D/Graphics/Graphics.h:136-798]()

## Main Components

### Graphics Subsystem

The `Graphics` class is responsible for abstracting the graphics API (OpenGL, Direct3D) and managing the application window, rendering states, and GPU resources. It handles:

- Window creation and management
- Rendering state management (blend modes, depth testing, etc.)
- Shader parameter setting
- Texture and buffer binding
- Low-level draw calls

Sources: [Source/Urho3D/Graphics/Graphics.h:136-798](), [Source/Urho3D/Graphics/Graphics.cpp:44-441]()

### Renderer

The `Renderer` is a high-level subsystem that orchestrates the rendering process. It manages:

- Multiple viewports
- Default render paths and materials
- Shadow mapping
- Occlusion culling
- Quality settings (material, texture, shadows)
- Dynamic instancing
- Screen buffers and auxiliary textures

```mermaid
classDiagram
    class Renderer {
        -viewports_ : Vector~Viewport*~
        -views_ : Vector~View*~
        -defaultRenderPath_ : SharedPtr~RenderPath~
        -defaultTechnique_ : SharedPtr~Technique~
        +SetViewport(index, viewport)
        +SetDefaultRenderPath(renderPath)
        +SetShadowQuality(quality)
        +SetMaterialQuality(quality)
        +Render()
        +Update(timeStep)
        +GetShadowMap(light, camera, viewWidth, viewHeight)
    }
    class View {
        -camera_ : Camera*
        -octree_ : Octree*
        -renderPath_ : RenderPath*
        -geometries_ : Vector~Drawable*~
        -lights_ : Vector~Light*~
        -batchQueues_ : HashMap~int, BatchQueue~
        +Define(renderTarget, viewport)
        +Update(frame)
        +Render()
        +GetDrawables()
        +GetBatches()
    }
    Renderer --> View : creates
```

Sources: [Source/Urho3D/Graphics/Renderer.h:156-636](), [Source/Urho3D/Graphics/Renderer.cpp:245-986]()

### View

The `View` class handles the rendering of a specific view (camera + scene + render target). It's responsible for:

1. Collecting visible scene objects through octree traversal
2. Culling objects outside the camera frustum
3. Processing lights and their influence on geometry
4. Creating and sorting batches for rendering
5. Executing render path commands

```mermaid
flowchart TD
    subgraph "View Processing"
        Define["Define(renderTarget, viewport)"]
        Update["Update(frame)"]
        Render["Render()"]
        
        Define --> Update
        Update --> Render
        
        subgraph "Update"
            GetDrawables["GetDrawables()"]
            GetBatches["GetBatches()"]
            
            GetDrawables --> GetBatches
        end
        
        subgraph "Render"
            ExecuteCommands["ExecuteRenderPathCommands()"]
        end
        
        Update --> Render
    end
```

Sources: [Source/Urho3D/Graphics/View.h:90-417](), [Source/Urho3D/Graphics/View.cpp:40-2062]()

### Render Path

A `RenderPath` defines a sequence of rendering commands that together implement a rendering technique (forward rendering, deferred rendering, etc.). It consists of:

- Render targets definitions
- Multiple commands (scene passes, post-processing, etc.)
- Command parameters and shaders

```mermaid
classDiagram
    class RenderPathCommand {
        +type_ : RenderCommandType
        +tag_ : String
        +sortMode_ : RenderCommandSortMode
        +pass_ : String
        +passIndex_ : unsigned
        +metadata_ : String
        +vertexLights_ : bool
        +markToStencil_ : bool
        +useLitBase_ : bool
        +outputs_ : Vector~Pair~
        +depthStencilName_ : String
        +shaderParameters_ : HashMap~StringHash, Variant~
    }
    class RenderPath {
        -commands_ : Vector~RenderPathCommand~
        -renderTargets_ : Vector~RenderTargetInfo~
        +Load(XMLFile* file)
        +AddCommand(RenderPathCommand)
        +AddRenderTarget(RenderTargetInfo)
        +RemoveCommands(tag)
        +RemoveRenderTargets(tag)
    }
    RenderPath --> "0..*" RenderPathCommand : contains
```

Sources: [Source/Urho3D/Graphics/View.cpp:444-528]()

## Rendering Pipeline

The core rendering process can be broken down into these steps:

### 1. View Preparation

When a view is defined with `View::Define()`, it sets up:
- The render target
- The viewport dimensions
- The scene and camera to render
- The render path to use

### 2. Scene Traversal and Culling

During `View::Update()`:
1. The view queries the scene's octree for visible objects
2. Objects outside the view frustum are culled
3. Visible objects are categorized (geometry, lights, zones)
4. Occlusion testing is performed if enabled

```mermaid
flowchart TB
    subgraph "Scene Traversal"
        OctreeQuery["Query Octree"]
        Frustum["Frustum Culling"]
        Occlusion["Occlusion Culling"]
        Collect["Collect Drawables"]
        
        OctreeQuery --> Frustum
        Frustum --> Occlusion
        Occlusion --> Collect
    end
    
    subgraph "Results"
        Geometries["Geometries"]
        Lights["Lights"]
        Zones["Zones"]
        
        Collect --> Geometries
        Collect --> Lights
        Collect --> Zones
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:778-934]()

### 3. Light Processing and Batch Creation

The view:
1. Processes lights and their influence on geometries
2. Creates shadow maps for shadow-casting lights
3. Forms batches for rendering
4. Sorts batches according to material properties and rendering order

```mermaid
flowchart TB
    subgraph "Batch Creation"
        ProcessLights["Process Lights"]
        GetLightBatches["Get Light Batches"]
        GetBaseBatches["Get Base Batches"]
        
        ProcessLights --> GetLightBatches
        ProcessLights --> GetBaseBatches
    end
    
    subgraph "Batch Processing"
        LightBatches["Light Batches"]
        BaseBatches["Base Batches"]
        ShadowBatches["Shadow Batches"]
        Sort["Sort Batches"]
        
        GetLightBatches --> LightBatches
        GetBaseBatches --> BaseBatches
        ProcessLights --> ShadowBatches
        
        LightBatches --> Sort
        BaseBatches --> Sort
        ShadowBatches --> Sort
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:947-957](), [Source/Urho3D/Graphics/View.cpp:959-1146]()

### 4. Rendering Execution

During `View::Render()`:
1. The view executes render path commands
2. For scene pass commands, geometry batches are rendered
3. For post-processing commands, screen quads are rendered with shaders
4. Final output is written to the render target or backbuffer

```mermaid
flowchart TB
    subgraph "Render Path Execution"
        ExecuteCommands["Execute RenderPath Commands"]
        
        subgraph "Command Types"
            ScenePass["Scene Pass"]
            QuadCommand["Quad Command"]
            LightVolume["Light Volume"]
            Clear["Clear Command"]
        end
        
        ExecuteCommands --> ScenePass
        ExecuteCommands --> QuadCommand
        ExecuteCommands --> LightVolume
        ExecuteCommands --> Clear
    end
    
    subgraph "Rendering"
        SetRenderTargets["Set Render Targets"]
        SetTextures["Set Textures"]
        DrawBatches["Draw Batches"]
        DrawQuad["Draw Quad"]
        
        ScenePass --> DrawBatches
        QuadCommand --> DrawQuad
        LightVolume --> DrawQuad
        
        SetRenderTargets --> SetTextures
        SetTextures --> DrawBatches
        SetTextures --> DrawQuad
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:541-646]()

## Batch Rendering

Batches represent draw calls to the graphics API. The system optimizes rendering by:

1. Grouping similar geometry with the same material
2. Sorting batches to minimize state changes
3. Using instancing for drawing multiple instances efficiently

```mermaid
classDiagram
    class Batch {
        +sortKey_ : hash64
        +distance_ : float
        +renderOrder_ : byte
        +geometry_ : Geometry*
        +material_ : Material*
        +worldTransform_ : Matrix3x4*
        +zone_ : Zone*
        +lightQueue_ : LightBatchQueue*
        +CalculateSortKey()
        +Prepare(view, camera, ...)
        +Draw(view, camera, ...)
    }
    class BatchQueue {
        -batches_ : PODVector~Batch*~
        -batchGroups_ : HashMap~BatchGroupKey, BatchGroup~
        +AddBatch(batch, ...)
        +Sort()
        +SortFrontToBack()
        +SortBackToFront()
        +Draw(...)
    }
    class BatchGroup {
        +instances_ : Vector~InstanceData~
        +startIndex_ : int
        +AddTransforms(batch)
        +SetInstancingData()
        +Draw()
    }
    Batch <-- BatchQueue : contains
    BatchGroup <-- BatchQueue : contains
```

Sources: [Source/Urho3D/Graphics/Batch.h:32-90](), [Source/Urho3D/Graphics/Batch.cpp:25-219]()

## Material System

Materials define how objects are rendered. A material consists of:

1. Techniques (combinations of passes for different quality levels and LOD distances)
2. Shader parameters
3. Textures assigned to texture units
4. Rendering properties (culling, depth bias, etc.)

```mermaid
classDiagram
    class Material {
        -techniques_ : Vector~TechniqueEntry~
        -textures_ : HashMap~TextureUnit, Texture*~
        -shaderParameters_ : HashMap~StringHash, Variant~
        -vertexShaderDefines_ : String
        -pixelShaderDefines_ : String
        -cullMode_ : CullMode
        -shadowCullMode_ : CullMode
        -fillMode_ : FillMode
        +SetTechnique(index, technique, ...)
        +SetTexture(unit, texture)
        +SetShaderParameter(name, value)
        +SetCullMode(mode)
        +GetTechnique(index)
        +GetTexture(unit)
    }
    class TechniqueEntry {
        +technique_ : SharedPtr~Technique~
        +original_ : SharedPtr~Technique~
        +qualityLevel_ : MaterialQuality
        +lodDistance_ : float
    }
    class Technique {
        -passes_ : HashMap~StringHash, SharedPtr~Pass~~
        +IsSupported() : bool
        +CreatePass(name, ...)
        +GetPass(name)
        +GetSupportedPass(name)
    }
    class Pass {
        -vertexShader_ : String
        -pixelShader_ : String
        -blendMode_ : BlendMode
        -depthTestMode_ : CompareMode
        -lightingMode_ : PassLightingMode
        -cullMode_ : CullMode
        -depthWrite_ : bool
        +GetVertexShader() : String
        +GetPixelShader() : String
        +GetBlendMode() : BlendMode
    }
    Material --> "0..*" TechniqueEntry : contains
    TechniqueEntry --> Technique : references
    Technique --> "0..*" Pass : contains
```

Sources: [Source/Urho3D/Graphics/Material.h:87-542](), [Source/Urho3D/Graphics/Material.cpp:179-989]()

## Shader System

Urho3D uses a flexible shader system that supports multiple graphics APIs through shader variations:

1. Shaders are defined with GLSL/HLSL source code
2. Shader variations are created based on defines
3. Shader parameters are set through a uniform interface

The shader system uses a set of standard parameters to pass common data to shaders:

```mermaid
flowchart TB
    subgraph "Shader Parameter Groups"
        Frame["Frame Parameters"]
        Camera["Camera Parameters"]
        Object["Object Parameters"]
        Material["Material Parameters"]
        Light["Light Parameters"]
        Zone["Zone Parameters"]
    end
    
    subgraph "GLSL/HLSL Examples"
        VSParams["VS Parameters:
        - cModel (model matrix)
        - cViewProj (view-projection matrix)
        - cCameraPos (camera position)"]
        
        PSParams["PS Parameters:
        - cMatDiffColor (diffuse color)
        - cLightColor (light color)
        - cLightPos (light position)
        - cFogParams (fog parameters)"]
    end
    
    Frame --> VSParams
    Camera --> VSParams
    Object --> VSParams
    
    Material --> PSParams
    Light --> PSParams
    Zone --> PSParams
```

Sources: [bin/CoreData/Shaders/GLSL/Uniforms.glsl:1-230](), [bin/CoreData/Shaders/HLSL/Uniforms.hlsl:1-126]()

## Forward vs Deferred Rendering

Urho3D supports both forward and deferred rendering paths:

### Forward Rendering

In forward rendering, objects are rendered directly with their materials and lighting is calculated per object:

1. Objects are sorted by distance or material
2. Each object is rendered with its materials
3. Lighting is calculated in the pixel shader for each object

### Deferred Rendering

In deferred rendering, the scene is first rendered to G-buffers (geometry buffers) containing material properties, then lighting is applied in a separate pass:

1. Geometry pass: render material properties to G-buffers (albedo, normal, depth, etc.)
2. Lighting pass: calculate lighting using the G-buffers
3. Final pass: combine the results

```mermaid
flowchart LR
    subgraph "Forward Rendering"
        ForwardGeom["Geometry + Material + Lighting"] --> ForwardResult["Final Output"]
    end
    
    subgraph "Deferred Rendering"
        GBuffer["G-Buffer Pass"] --> LightPass["Light Pass"] --> DeferredResult["Final Output"]
        
        subgraph "G-Buffers"
            Albedo["Albedo"]
            Normal["Normal"]
            Depth["Depth"]
            
            GBuffer --> Albedo
            GBuffer --> Normal
            GBuffer --> Depth
        end
        
        Albedo --> LightPass
        Normal --> LightPass
        Depth --> LightPass
    end
```

The rendering path is defined in XML files and can be customized. The default path is chosen based on hardware capabilities.

Sources: [Source/Urho3D/Graphics/View.cpp:347-470]()

## Shadow Mapping

Urho3D supports shadow mapping for directional, spot, and point lights:

1. For each shadow-casting light, a shadow map is created
2. Shadow casters are rendered from the light's point of view
3. During lighting, the shadow map is sampled to determine shadowing
4. Different shadow qualities are supported (hard, PCF, VSM)

```mermaid
flowchart TB
    subgraph "Shadow Map Generation"
        LightView["Render from Light's View"]
        ShadowMap["Create Shadow Map"]
        
        LightView --> ShadowMap
    end
    
    subgraph "Shadow Application"
        SampleShadow["Sample Shadow Map"]
        CompareDepth["Compare Depths"]
        ApplyShadow["Apply to Lighting"]
        
        SampleShadow --> CompareDepth
        CompareDepth --> ApplyShadow
    end
    
    ShadowMap --> SampleShadow
```

Sources: [Source/Urho3D/Graphics/Renderer.cpp:822-986](), [Source/Urho3D/Graphics/View.cpp:220-236]()

## Conclusion

The Urho3D rendering system provides a flexible and powerful architecture for 3D graphics rendering. It abstracts the graphics API, provides efficient scene traversal and culling, supports both forward and deferred rendering paths, and includes features like shadow mapping, dynamic instancing, and material quality levels.

Understanding how these components interact is key to customizing the rendering process for specific needs, whether creating custom materials, implementing special rendering effects, or optimizing performance.

---

# Page: Graphics Subsystem

# Graphics Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Urho3D/Graphics/Graphics.cpp
- Source/Urho3D/Graphics/Graphics.h
- Source/Urho3D/GraphicsAPI/ForceDiscreteGPU.cpp
- bin/CoreData/Shaders/GLSL/Uniforms.glsl

</details>



## Purpose and Scope

The Graphics subsystem is a core component of the Urho3D engine that manages the application window, rendering state, and GPU resources. It provides an abstraction layer over different graphics APIs (OpenGL and Direct3D11) allowing platform-independent rendering code. For information about higher-level rendering operations and view management, see the Rendering Pipeline page [4.2](#4.2).

Sources: [Source/Urho3D/Graphics/Graphics.h:135-139]()

## Architecture Overview

The Graphics subsystem serves as a bridge between the engine and the underlying graphics hardware. It manages the creation and lifecycle of GPU resources, handles state changes, and provides a unified interface for rendering operations regardless of the graphics API being used.

```mermaid
classDiagram
    class Object {
        +SendEvent()
        +SubscribeToEvent()
    }
    class Graphics {
        +SetScreenMode()
        +BeginFrame()
        +EndFrame()
        +SetRenderTarget()
        +SetViewport()
        +SetBlendMode()
        +Draw()
        +DrawInstanced()
    }
    class GPUObject {
        +OnDeviceLost()
        +OnDeviceReset()
    }
    class VertexBuffer {
        +SetSize()
        +SetData()
    }
    class IndexBuffer {
        +SetSize()
        +SetData()
    }
    class ShaderVariation {
        +Compile()
    }
    class Texture {
        +SetData()
        +GetData()
    }
    class RenderSurface {
        +GetParentTexture()
    }
    
    Object <|-- Graphics
    Graphics *-- GPUObject : "manages"
    GPUObject <|-- VertexBuffer
    GPUObject <|-- IndexBuffer
    GPUObject <|-- Texture
    GPUObject <|-- ShaderVariation
    Texture *-- RenderSurface : "may have"
```

Sources: [Source/Urho3D/Graphics/Graphics.h:136-156](), [Source/Urho3D/Graphics/Graphics.h:665-683]()

## Graphics API Abstraction

The Urho3D engine supports multiple graphics APIs through a clean abstraction layer. This allows applications to be written once and run on different platforms with their respective graphics APIs.

```mermaid
flowchart TD
    subgraph "Application Code"
        App["Application"]
    end
    
    subgraph "Urho3D Engine"
        Graphics["Graphics Subsystem"]
        
        subgraph "API Abstraction"
            GAPI["GAPI Enum"]
            
            subgraph "API Implementations"
                OGL["OpenGL Implementation"]
                D3D11["D3D11 Implementation"]
            end
        end
    end
    
    subgraph "Platform Graphics"
        OpenGL["OpenGL"]
        DirectX["Direct3D 11"]
    end
    
    App --> Graphics
    Graphics --> GAPI
    GAPI --> OGL
    GAPI --> D3D11
    OGL --> OpenGL
    D3D11 --> DirectX
```

The Graphics class uses a static GAPI (Graphics API) enum to determine which implementation to use at runtime. Most functions in the Graphics class are proxy functions that redirect to the appropriate API-specific implementation.

Sources: [Source/Urho3D/Graphics/Graphics.cpp:582-621](), [Source/Urho3D/Graphics/Graphics.h:688-692]()

### API Selection and Initialization

When the Graphics subsystem is constructed, it takes a GAPI parameter that specifies which graphics API to use. The engine supports:

- GAPI_OPENGL: OpenGL implementation (desktop and mobile)
- GAPI_D3D11: Direct3D 11 implementation (Windows only)

```cpp
Graphics::Graphics(Context* context, GAPI gapi)
    : Object(context)
{
    Graphics::gapi = gapi;

#ifdef URHO3D_OPENGL
    if (gapi == GAPI_OPENGL)
    {
        Constructor_OGL();
        return;
    }
#endif

#ifdef URHO3D_D3D11
    if (gapi == GAPI_D3D11)
    {
        Constructor_D3D11();
        return;
    }
#endif
}
```

The subsystem automatically selects the appropriate implementation for each function call based on the current GAPI setting.

Sources: [Source/Urho3D/Graphics/Graphics.cpp:581-600](), [Source/Urho3D/Graphics/Graphics.h:689-692]()

### Discrete GPU Preference

On systems with switchable GPUs (like laptops with integrated and discrete graphics), Urho3D can request the high-performance GPU by default:

Sources: [Source/Urho3D/GraphicsAPI/ForceDiscreteGPU.cpp:4-17]()

## Window Management

The Graphics subsystem is responsible for creating and managing the application window using SDL (Simple DirectMedia Layer).

### Window Creation and Configuration

Window creation occurs during initialization, with various settings that can be configured:

- Window size (width, height)
- Fullscreen/windowed mode
- Borderless mode
- Resizable option
- High DPI support
- VSync (vertical synchronization)
- Triple buffering
- Multi-sampling level
- Monitor selection

```mermaid
flowchart TD
    subgraph "Window Initialization"
        SetScreenMode["SetScreenMode()"]
        AdjustScreenMode["AdjustScreenMode()"]
        CreateWindow["Create Window"]
        CreateDevice["Create Graphics Device"]
        OnScreenModeChanged["OnScreenModeChanged()"]
    end
    
    SetScreenMode --> AdjustScreenMode
    AdjustScreenMode --> CreateWindow
    CreateWindow --> CreateDevice
    CreateDevice --> OnScreenModeChanged
```

Sources: [Source/Urho3D/Graphics/Graphics.h:147-173](), [Source/Urho3D/Graphics/Graphics.cpp:84-152]()

### Screen Mode Parameters

The Graphics subsystem uses `ScreenModeParams` to define window and display settings:

```cpp
struct ScreenModeParams
{
    bool fullscreen_{};
    bool borderless_{};
    bool resizable_{};
    bool highDPI_{};
    bool vsync_{};
    bool tripleBuffer_{};
    int multiSample_{ 1 };
    int monitor_{};
    int refreshRate_{};
};
```

These parameters can be adjusted using the `SetScreenMode()` function, which updates the window and graphics device accordingly.

Sources: [Source/Urho3D/Graphics/Graphics.h:77-122]()

### Window Mode Switching

The engine provides `ToggleFullscreen()` to easily switch between windowed and fullscreen modes:

```cpp
bool Graphics::ToggleFullscreen()
{
    Swap(primaryWindowMode_, secondaryWindowMode_);
    return SetScreenMode(primaryWindowMode_.width_, primaryWindowMode_.height_, primaryWindowMode_.screenParams_);
}
```

Sources: [Source/Urho3D/Graphics/Graphics.h:189-190](), [Source/Urho3D/Graphics/Graphics.cpp:148-152]()

## Rendering State Management

The Graphics subsystem maintains the current rendering state and provides methods to modify various aspects of it.

### Render States

The subsystem provides functions to control rendering states such as:

| State Type | Function | Description |
|------------|----------|-------------|
| Blend Mode | SetBlendMode() | Controls how pixels are blended |
| Color Write | SetColorWrite() | Enables/disables writing to color channels |
| Cull Mode | SetCullMode() | Controls face culling (back, front, none) |
| Depth Test | SetDepthTest() | Controls depth comparison function |
| Depth Write | SetDepthWrite() | Enables/disables writing to depth buffer |
| Fill Mode | SetFillMode() | Sets polygon rendering mode (solid, wireframe, point) |
| Scissor Test | SetScissorTest() | Enables/disables scissor rectangle clipping |
| Stencil Test | SetStencilTest() | Controls stencil buffer operations |

Each state change function updates the internal state tracker and applies the change to the graphics API.

Sources: [Source/Urho3D/Graphics/Graphics.h:288-305](), [Source/Urho3D/Graphics/Graphics.h:568-629]()

### Shader Management

The Graphics subsystem manages shader programs through the `ShaderVariation` class. It provides methods to set shaders and their parameters:

```mermaid
flowchart TD
    subgraph "Shader Management"
        GetShader["GetShader(type, name, defines)"]
        SetShaders["SetShaders(vs, ps)"]
        SetParameter["SetShaderParameter(param, value)"]
    end
    
    GetShader --> SetShaders
    SetShaders --> SetParameter
```

Shaders can be created and accessed using:
```cpp
ShaderVariation* vertexShader = graphics->GetShader(VS, "MyShader", "DEFINE1 DEFINE2");
ShaderVariation* pixelShader = graphics->GetShader(PS, "MyShader", "DEFINE1");
graphics->SetShaders(vertexShader, pixelShader);
```

Parameter values can be set using various overloaded functions:
```cpp
graphics->SetShaderParameter(StringHash("MatDiffColor"), Color(1.0f, 0.0f, 0.0f));
graphics->SetShaderParameter(StringHash("WorldMatrix"), worldMatrix);
```

Sources: [Source/Urho3D/Graphics/Graphics.h:228-253](), [Source/Urho3D/Graphics/Graphics.cpp:154-211]()

### Textures and Sampling

The Graphics subsystem manages texture units and provides methods to set textures:

```cpp
void Graphics::SetTexture(unsigned index, Texture* texture);
void Graphics::SetDefaultTextureFilterMode(TextureFilterMode mode);
void Graphics::SetDefaultTextureAnisotropy(unsigned level);
```

The engine uses predefined texture units for specific purposes, which can be retrieved by name:

```cpp
TextureUnit unit = graphics->GetTextureUnit("DiffMap");
graphics->SetTexture(unit, diffuseTexture);
```

Sources: [Source/Urho3D/Graphics/Graphics.h:266-271](), [Source/Urho3D/Graphics/Graphics.h:546-557]()

## Rendering Operations

The Graphics subsystem provides various methods for drawing geometry.

### Frame Lifecycle

Each frame follows a specific lifecycle managed by the Graphics subsystem:

```mermaid
sequenceDiagram
    participant App as Application
    participant Graphics as Graphics Subsystem
    participant GPU as Graphics Device

    App->>Graphics: BeginFrame()
    Graphics->>GPU: Clear buffers
    App->>Graphics: SetRenderTarget()/SetViewport()
    App->>Graphics: Set rendering states
    App->>Graphics: Draw calls
    App->>Graphics: EndFrame()
    Graphics->>GPU: Swap buffers
```

Sources: [Source/Urho3D/Graphics/Graphics.h:195-198](), [Source/Urho3D/Graphics/Graphics.cpp:733-762]()

### Drawing Geometry

The subsystem provides multiple methods for drawing geometry:

- Non-indexed drawing: `Draw(PrimitiveType, vertexStart, vertexCount)`
- Indexed drawing: `Draw(PrimitiveType, indexStart, indexCount, minVertex, vertexCount)`
- Instanced drawing: `DrawInstanced(...)` (for hardware instancing)

Before drawing, vertex and index buffers must be set:

```cpp
graphics->SetVertexBuffer(vertexBuffer);
graphics->SetIndexBuffer(indexBuffer);
graphics->Draw(TRIANGLE_LIST, 0, indexBuffer->GetIndexCount());
```

Sources: [Source/Urho3D/Graphics/Graphics.h:207-218](), [Source/Urho3D/Graphics/Graphics.cpp:831-904]()

### Render Targets

The subsystem allows rendering to textures using render targets:

```cpp
// Set a texture as render target
graphics->SetRenderTarget(0, renderTexture);
graphics->SetViewport(IntRect(0, 0, renderTexture->GetWidth(), renderTexture->GetHeight()));

// Draw to the render target
// ...

// Reset to default backbuffer
graphics->ResetRenderTargets();
```

Multiple render targets can be set simultaneously for techniques like deferred rendering.

Sources: [Source/Urho3D/Graphics/Graphics.h:272-287](), [Source/Urho3D/Graphics/Graphics.cpp:1292-1395]()

## GPU Resource Management

The Graphics subsystem manages GPU objects through the `GPUObject` base class, which provides a common interface for resources that need to be recreated when the graphics device is lost or reset.

### GPU Object Lifecycle

```mermaid
flowchart TD
    Create["Create GPU Object"]
    Register["Register with Graphics"]
    Use["Use Object"]
    
    subgraph "Device Loss Handling"
        DeviceLost["Device Lost"]
        Release["Release Resources"]
        Restore["Restore Resources"]
    end
    
    Destroy["Destroy Object"]
    Unregister["Unregister from Graphics"]
    
    Create --> Register
    Register --> Use
    Use --> DeviceLost
    DeviceLost --> Release
    Release --> Restore
    Restore --> Use
    Use --> Destroy
    Destroy --> Unregister
```

When a GPU object is created, it registers itself with the Graphics subsystem using `AddGPUObject()`. This allows the subsystem to notify all GPU objects when the device is lost or reset.

Sources: [Source/Urho3D/Graphics/Graphics.h:673-676](), [Source/Urho3D/Graphics/Graphics.cpp:365-377]()

### Scratch Buffers

The Graphics subsystem provides scratch buffers for temporary CPU-side operations like vertex data updates:

```cpp
void* data = graphics->ReserveScratchBuffer(size);
// Use the buffer...
graphics->FreeScratchBuffer(data);
```

These buffers are managed to avoid frequent allocations and deallocations.

Sources: [Source/Urho3D/Graphics/Graphics.h:60-75](), [Source/Urho3D/Graphics/Graphics.h:677-682](), [Source/Urho3D/Graphics/Graphics.cpp:379-457]()

## Advanced Features

### Hardware Capabilities Queries

The Graphics subsystem provides methods to query hardware capabilities:

```cpp
// Check if hardware instancing is supported
bool instancingSupport = graphics->GetInstancingSupport();

// Get supported multisampling levels
Vector<int> msaaLevels = graphics->GetMultiSampleLevels();

// Check for deferred rendering support
bool deferredSupport = graphics->GetDeferredSupport();
```

Sources: [Source/Urho3D/Graphics/Graphics.h:454-482]()

### Shader Precaching

To improve loading times, the engine supports shader precaching:

```cpp
// Begin dumping shaders to a file
graphics->BeginDumpShaders("Shaders.xml");

// ... Render scenes to trigger shader compilation ...

// End dumping
graphics->EndDumpShaders();

// Later, precache shaders from the file
File file(context_, "Shaders.xml");
graphics->PrecacheShaders(file);
```

Sources: [Source/Urho3D/Graphics/Graphics.h:315-323](), [Source/Urho3D/Graphics/Graphics.cpp:341-356]()

### Screenshot Capture

The subsystem allows capturing the current frame to an image:

```cpp
Image screenshot;
graphics->TakeScreenShot(screenshot);
screenshot.SavePNG("Screenshot.png");
```

Sources: [Source/Urho3D/Graphics/Graphics.h:193-194](), [Source/Urho3D/Graphics/Graphics.cpp:716-731]()

## Shader Uniforms

The Graphics subsystem handles shader uniforms through the `SetShaderParameter` functions. The standard uniforms available in shaders are defined in the GLSL shader files.

```mermaid
flowchart TD
    subgraph "Standard Uniform Groups"
        Frame["Frame"]
        Camera["Camera"]
        Light["Light"]
        Material["Material"]
        Object["Object"]
        Zone["Zone"]
    end
    
    subgraph "Parameter Types"
        Float["Float/Int/Bool"]
        Vector["Vector2/3/4"]
        Matrix["Matrix3/4/3x4"]
        Color["Color"]
    end
    
    Graphics["Graphics::SetShaderParameter()"] --> Frame
    Graphics --> Camera
    Graphics --> Light
    Graphics --> Material
    Graphics --> Object
    Graphics --> Zone
    
    Graphics --> Float
    Graphics --> Vector
    Graphics --> Matrix
    Graphics --> Color
```

The standard uniforms are defined in the Uniforms.glsl file for OpenGL and equivalent files for other APIs.

Sources: [Source/Urho3D/Graphics/Graphics.h:230-253](), [bin/CoreData/Shaders/GLSL/Uniforms.glsl:1-229]()

## Conclusion

The Graphics subsystem in Urho3D provides a comprehensive abstraction over graphics APIs, enabling cross-platform rendering with a consistent interface. It manages the application window, rendering state, and GPU resources, while offering a wide range of features for 2D and 3D rendering.

For higher-level rendering functionality built on top of the Graphics subsystem, see the Rendering Pipeline page [4.2](#4.2).

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Urho3D/Graphics/Batch.cpp
- Source/Urho3D/Graphics/Batch.h
- Source/Urho3D/Graphics/Material.cpp
- Source/Urho3D/Graphics/Material.h
- Source/Urho3D/Graphics/Renderer.cpp
- Source/Urho3D/Graphics/Renderer.h
- Source/Urho3D/Graphics/View.cpp
- Source/Urho3D/Graphics/View.h
- bin/CoreData/Shaders/HLSL/Uniforms.hlsl
- bin/Data/Scripts/Editor/EditorMaterial.as
- bin/Data/UI/EditorMaterialWindow.xml

</details>



The Urho3D rendering pipeline transforms a 3D scene into a 2D image on screen through a series of well-defined stages. This page focuses on the core rendering process, from scene traversal to final rendering. For information about the Graphics subsystem that provides the low-level rendering API, see [Graphics Subsystem](#4.1).

## Pipeline Overview

Urho3D's rendering pipeline is flexible and supports both forward and deferred rendering approaches. The main components involved are:

```mermaid
flowchart LR
    subgraph "High Level Flow"
        Renderer["Renderer"] --> View["View"]
        View --> Batches["Batch Creation"]
        Batches --> RenderPath["RenderPath Execution"]
        RenderPath --> Output["Screen/RenderTarget"]
    end
```

Sources: [Source/Urho3D/Graphics/Renderer.cpp](), [Source/Urho3D/Graphics/View.cpp]()

The pipeline consists of several key stages:

1. **Scene Traversal & Culling**: Determines visible objects using the octree
2. **Light Processing**: Identifies visible lights and processes shadows
3. **Batch Creation**: Creates and organizes draw calls
4. **Render Path Execution**: Executes render commands in the specified order
5. **Post-Processing**: Applies screen-space effects (if defined in render path)

## Core Pipeline Components

```mermaid
classDiagram
    Renderer "1" --> "*" View
    View "1" --> "1" RenderPath
    View "1" --> "*" Batch
    View "1" --> "*" BatchQueue
    View "1" --> "*" LightBatchQueue
    Batch --> Material
    Batch --> Geometry
    Batch --> Pass
    RenderPath --> RenderPathCommand
    Material --> Technique
    Technique --> Pass
    Pass --> ShaderVariation
    
    class Renderer {
        +ViewportVector viewports_
        +PrepareView()
        +Render()
    }
    
    class View {
        +Update()
        +Render()
        +GetDrawables()
        +GetBatches()
        +ProcessLights()
        +ExecuteRenderPathCommands()
    }
    
    class RenderPath {
        +Vector~RenderPathCommand~ commands_
    }
    
    class Batch {
        +Prepare()
        +Draw()
        +CalculateSortKey()
    }
    
    class Material {
        +Vector~TechniqueEntry~ techniques_
        +HashMap~TextureUnit, Texture~ textures_
        +GetTechnique()
    }
```

Sources: [Source/Urho3D/Graphics/View.h:90-417](), [Source/Urho3D/Graphics/Renderer.h:156-742](), [Source/Urho3D/Graphics/Material.h:87-305](), [Source/Urho3D/Graphics/Batch.h:31-206]()

## Scene Traversal and Culling

The process begins with determining what objects are visible to the camera.

```mermaid
flowchart TD
    subgraph "Scene Traversal & Culling"
        Start["View::GetDrawables()"] --> QueryOctree["Query octree for visible objects"]
        QueryOctree --> GetZones["Get visible zones"]
        GetZones --> GetOccluders["Get occluders"]
        GetOccluders --> RenderOccluders["Render occluders (if used)"]
        RenderOccluders --> QueryVisible["Query visible geometries & lights"]
        QueryVisible --> ThreadedVisCheck["Thread-based visibility check"]
        ThreadedVisCheck --> MinMaxZ["Calculate min/max Z values"]
        MinMaxZ --> SortLights["Sort lights by importance"]
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:778-944]()

The key steps in this stage are:

1. Query the octree for zones and occluders
2. Determine the camera zone and far clip zone
3. If occlusion is used, render occluders to an occlusion buffer
4. Query for visible geometries and lights, filtered by the occlusion buffer if available
5. Perform visibility checks, calculate depth bounds, and sort lights

## Light Processing

After determining visibility, the pipeline processes lights to prepare for rendering.

```mermaid
flowchart TD
    subgraph "Light Processing"
        Start["View::ProcessLights()"] --> ForEachLight["Process each light in separate threads"]
        ForEachLight --> FindLitGeom["Find geometries affected by light"]
        FindLitGeom --> FindShadowCasters["Find shadow casters"]
        FindShadowCasters --> SetupShadowCams["Setup shadow cameras"]
        SetupShadowCams --> ResultsCollection["Collect results from threads"]
        ResultsCollection --> BuildLightQueues["Build light batch queues"]
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:946-1044]()

The key operations in light processing are:

1. For each light, determine which geometries are affected
2. For shadow-casting lights, determine shadow casters and set up shadow cameras
3. Build light batch queues for rendering

## Batch Creation and Management

Batches are at the core of rendering in Urho3D. A batch represents a drawable geometry with its associated material and settings.

```mermaid
flowchart TD
    subgraph "Batch Creation"
        Start["View::GetBatches()"] --> ProcessLights["Process lights"]
        ProcessLights --> GetLightBatches["Get light batches"]
        GetLightBatches --> GetBaseBatches["Get base batches"]
        GetBaseBatches --> SortBatches["Sort batches"]
        SortBatches --> PrepInstancing["Prepare instancing buffer (if enabled)"]
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:946-988](), [Source/Urho3D/Graphics/Batch.cpp:150-573]()

Batches are organized into different queues:

1. **Base Pass Batches**: For the main (non-lit) rendering
2. **Light Batches**: For lights affecting specific geometries
3. **Alpha Batches**: For transparent objects requiring back-to-front rendering

The batch preparation includes:

1. Setting shaders and render states
2. Setting camera parameters
3. Setting material parameters
4. Setting lighting parameters (if applicable)

## Material System Integration

Materials control how objects are rendered within the pipeline.

```mermaid
flowchart LR
    subgraph "Material System"
        Material["Material"] --> Techniques["Techniques"]
        Material --> Textures["Textures"]
        Material --> ShaderParams["Shader Parameters"]
        Techniques --> Pass["Pass"]
        Pass --> VertexShader["Vertex Shader"]
        Pass --> PixelShader["Pixel Shader"]
        ShaderParams --> VertexShader
        ShaderParams --> PixelShader
        Textures --> PixelShader
    end
```

Sources: [Source/Urho3D/Graphics/Material.cpp:178-524](), [Source/Urho3D/Graphics/Material.h:87-305]()

The material system determines:

1. Which techniques to use based on quality level and distance
2. What textures to bind to shader samplers
3. What shader parameters to set
4. How to configure render states (culling, depth, etc.)

## Render Path Execution

The render path defines the sequence of rendering commands to execute.

```mermaid
flowchart TD
    subgraph "Render Path Execution"
        Start["View::ExecuteRenderPathCommands()"] --> ForEachCommand["For each command in render path"]
        ForEachCommand --> CheckEnabled["Check if command is enabled"]
        CheckEnabled --> SetRenderTargets["Set render targets"]
        SetRenderTargets --> SetTextures["Set textures"]
        SetTextures --> CommandType{"Command Type?"}
        CommandType -->|"Scene Pass"| RenderBatches["Render batch queue"]
        CommandType -->|"Quad"| RenderQuad["Render fullscreen quad"]
        CommandType -->|"Other"| OtherCommand["Execute other command"]
        RenderBatches --> NextCommand["Next command"]
        RenderQuad --> NextCommand
        OtherCommand --> NextCommand
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:194-213]()

Common render path commands include:

1. **Scene passes**: Render the scene with specific shader passes
2. **Quad commands**: Render a fullscreen quad for post-processing
3. **Light volume commands**: Render light volumes for deferred lighting
4. **Forward light commands**: Apply lighting in forward rendering mode

## Deferred vs Forward Rendering

Urho3D supports both rendering approaches:

```mermaid
flowchart LR
    subgraph "Rendering Approaches"
        direction LR
        
        subgraph "Forward Rendering"
            FGeometry["Geometry"] --> FLighting["Lighting per Geometry"]
            FLighting --> FOutput["Output"]
        end
        
        subgraph "Deferred Rendering"
            DGeometry["Geometry"] --> GBuffer["G-Buffer"]
            GBuffer --> DLighting["Lighting Pass"]
            DLighting --> DOutput["Output"]
        end
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:450-473]()

The pipeline detects which approach to use based on the render path:

- **Deferred rendering** is detected by the presence of light volume commands
- **Forward rendering** applies lights directly in geometry passes

The choice impacts how batches are processed and organized.

## Shadow Mapping

Shadow rendering is a significant part of the pipeline:

```mermaid
flowchart TD
    subgraph "Shadow Mapping"
        Start["NeedRenderShadowMap()"] --> CheckShadowMap["Check shadow map"]
        CheckShadowMap --> SetupCamera["Setup shadow camera"]
        SetupCamera --> RenderShadowCasters["Render shadow casters"]
        RenderShadowCasters --> ApplyFilter["Apply shadow filter (if enabled)"]
        ApplyFilter --> UseInLighting["Use shadow map in lighting"]
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:251-254](), [Source/Urho3D/Graphics/Renderer.cpp:822-986]()

The shadow mapping process includes:

1. Obtaining or creating a shadow map texture
2. Setting up the shadow camera based on light type
3. Rendering shadow casters to the shadow map
4. Optionally filtering the shadow map for smoother shadows
5. Using the shadow map during lighting calculations

## Pipeline Data Flow

The following diagram shows the data flow through the main components of the rendering pipeline:

```mermaid
flowchart LR
    subgraph "Pipeline Data Flow"
        Scene["Scene/Octree"] --> View["View"]
        Camera["Camera"] --> View
        View --> Culling["Visibility Culling"]
        Culling --> GeometryList["Visible Geometries"]
        Culling --> LightList["Visible Lights"]
        GeometryList --> BatchCreation["Batch Creation"]
        LightList --> LightProcessing["Light Processing"]
        LightProcessing --> ShadowMaps["Shadow Maps"]
        BatchCreation --> BatchQueues["Batch Queues"]
        ShadowMaps --> RenderExecution["Render Path Execution"]
        BatchQueues --> RenderExecution
        RenderExecution --> RenderTargets["Render Targets/Textures"]
        RenderTargets --> FinalOutput["Final Output"]
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:496-539](), [Source/Urho3D/Graphics/View.cpp:194-248]()

## Shader System Integration

Shaders are a critical part of the rendering pipeline, controlling the visual appearance of rendered objects:

```mermaid
flowchart TD
    subgraph "Shader System"
        Material["Material"] --> ShaderDefines["Shader Defines"]
        Pass["Technique Pass"] --> VSName["Vertex Shader Name"]
        Pass --> PSName["Pixel Shader Name"]
        ShaderDefines --> VSVariation["VS Shader Variation"]
        ShaderDefines --> PSVariation["PS Shader Variation"]
        VSName --> VSVariation
        PSName --> PSVariation
        VSVariation --> CompileVS["Compile VS"]
        PSVariation --> CompilePS["Compile PS"]
        CompileVS --> ShaderProgram["Shader Program"]
        CompilePS --> ShaderProgram
    end
```

Sources: [Source/Urho3D/Graphics/Material.cpp:124-305](), [Source/Urho3D/Graphics/View.cpp:662-776]()

Key aspects of the shader system include:

1. Materials can specify vertex and pixel shader defines
2. Techniques specify which shader passes to use
3. Shader variations are created based on defines and other factors
4. The pipeline sets shader parameters for camera, lights, materials, etc.

## Batching and Instancing

For performance optimization, the pipeline includes batching and instancing:

```mermaid
flowchart TD
    subgraph "Batching & Instancing"
        Geometries["Visible Geometries"] --> SimilarGeoms{"Similar?"}
        SimilarGeoms -->|"Yes"| InstancingEnabled{"Instancing Enabled?"}
        SimilarGeoms -->|"No"| IndividualBatches["Individual Batches"]
        InstancingEnabled -->|"Yes"| InstancedBatch["Instanced Batch"]
        InstancingEnabled -->|"No"| BatchGroup["Batch Group"]
        IndividualBatches --> BatchSorting["Batch Sorting"]
        InstancedBatch --> BatchSorting
        BatchGroup --> BatchSorting
        BatchSorting --> FrontToBack["Front-to-Back (Opaque)"]
        BatchSorting --> BackToFront["Back-to-Front (Transparent)"]
    end
```

Sources: [Source/Urho3D/Graphics/Batch.cpp:25-53](), [Source/Urho3D/Graphics/View.cpp:560-561]()

The pipeline optimizes rendering by:

1. Detecting similar geometries (same material, geometry, etc.)
2. Using hardware instancing when supported and enabled
3. Sorting batches for optimal rendering (front-to-back for opaque, back-to-front for transparent)

## Conclusion

The Urho3D rendering pipeline provides a flexible and powerful system for rendering 3D scenes. It supports multiple rendering approaches, has extensive shadow mapping capabilities, and includes performance optimizations like instancing and batch sorting. The pipeline is controlled through materials, techniques, and render paths, allowing customization for different visual styles and performance requirements.

This overview covers the main components and processes involved in transforming a 3D scene into a final rendered image. For more detailed information on specific aspects, refer to the other pages in the rendering system documentation.

---

# Page: UI and Text Rendering

# UI and Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Urho3D/Graphics/BillboardSet.cpp
- Source/Urho3D/Graphics/BillboardSet.h
- Source/Urho3D/Graphics/ParticleEmitter.cpp
- Source/Urho3D/Graphics/ParticleEmitter.h
- Source/Urho3D/Scene/Serializable.h
- Source/Urho3D/Scene/SplinePath.cpp
- Source/Urho3D/UI/Font.cpp
- Source/Urho3D/UI/Font.h
- Source/Urho3D/UI/Text.cpp
- Source/Urho3D/UI/Text.h
- Source/Urho3D/UI/Text3D.cpp
- Source/Urho3D/UI/Text3D.h

</details>



This document covers Urho3D's text rendering capabilities, both for 2D user interface elements and 3D text in the world. This includes fonts, text layout, text effects, and integration with both the UI system and 3D rendering pipeline. For information about the full UI system beyond text, see [User Interface and Input System](#5).

## Overview

Urho3D provides text rendering functionality through the `Text` class for 2D UI text and the `Text3D` class for rendering text in 3D space. Both systems support features like custom fonts, text alignment, wordwrap, and visual effects such as shadows and outlines.

```mermaid
graph TD
    subgraph "Text Rendering System"
        T["Text"] --> |"inherits from"| UI["UISelectable"]
        T3D["Text3D"] --> |"inherits from"| D["Drawable"]
        T3D --> |"contains"| T
        F["Font"] --> |"provides"| FF["FontFace"]
        T --> |"uses"| F
        T3D --> |"uses"| F
        BBS["BillboardSet"] --> |"inherits from"| D
        T3D -.- |"shares concepts with"| BBS
    end

    subgraph "Related Systems"
        UI --> |"part of"| UIS["UI System"]
        D --> |"part of"| REN["Rendering System"]
        F --> |"loaded by"| RC["ResourceCache"]
    end
```

Sources: [Source/Urho3D/UI/Text.h:60-291](). [Source/Urho3D/UI/Text3D.h:17-247](). [Source/Urho3D/UI/Font.h:29-101]().

## Font System

Fonts in Urho3D are loaded as resources and can be either FreeType fonts (TTF, OTF, WOFF) or bitmap fonts (XML, FNT, SDF). The Font class handles loading and caching of font faces at different sizes.

```mermaid
classDiagram
    class Font {
        +FontType fontType_
        +bool sdfFont_
        +GetFace(float pointSize)
        +IsSDFFont()
        +SetAbsoluteGlyphOffset()
        +SetScaledGlyphOffset()
    }
    
    class FontFace {
        +GetGlyph()
        +GetKerning()
        +GetTextures()
        +HasMutableGlyphs()
    }
    
    class FontFaceFreeType {
        +Load(data, size, pointSize)
    }
    
    class FontFaceBitmap {
        +Load(data, size, pointSize)
    }
    
    Font --> "0..*" FontFace : creates and caches
    FontFace <|-- FontFaceFreeType
    FontFace <|-- FontFaceBitmap
    
    class FontType {
        FONT_NONE
        FONT_FREETYPE
        FONT_BITMAP
    }
    
    Font --> FontType : has type
```

Sources: [Source/Urho3D/UI/Font.h:20-27](). [Source/Urho3D/UI/Font.h:29-101](). [Source/Urho3D/UI/Font.cpp:35-226]().

### Font Features

- **Multiple font types**: Support for TrueType, OpenType, Web Open Font Format, and bitmap fonts
- **SDF fonts**: Special support for Signed Distance Field fonts which maintain crisp edges when scaled
- **Font face caching**: Font faces are cached by point size for efficient reuse
- **Custom offset adjustment**: Supports both absolute and scaled offset adjustments for glyphs

## 2D Text Rendering

The `Text` class is the core component for rendering text in the UI. It inherits from `UISelectable` and handles text layout, character positioning, and rendering of text with various effects.

### Text Structure

```mermaid
classDiagram
    class Text {
        +SetFont(Font*, float)
        +SetText(String)
        +SetTextAlignment(HorizontalAlignment)
        +SetRowSpacing(float)
        +SetWordwrap(bool)
        +SetTextEffect(TextEffect)
        +SetEffectColor(Color)
        +UpdateText()
        +UpdateCharLocations()
        -ConstructBatch()
        -Vector~CharLocation~ charLocations_
        -Vector~GlyphLocation~ pageGlyphLocations_
    }
    
    class TextEffect {
        TE_NONE
        TE_SHADOW
        TE_STROKE
    }
    
    class CharLocation {
        +Vector2 position_
        +Vector2 size_
    }
    
    class GlyphLocation {
        +float x_
        +float y_
        +const FontGlyph* glyph_
    }
    
    Text --> TextEffect : uses
    Text --> "0..*" CharLocation : tracks
    Text --> "0..*" GlyphLocation : tracks for rendering
```

Sources: [Source/Urho3D/UI/Text.h:19-25](). [Source/Urho3D/UI/Text.h:27-57](). [Source/Urho3D/UI/Text.h:60-291]().

### Text Rendering Process

The text rendering process involves several steps:

1. **Text processing**: Convert text to Unicode, handle word wrapping if enabled
2. **Character layout**: Calculate positions for each character based on font metrics
3. **Batch generation**: Create rendering batches for the GPU
4. **Effect application**: Apply shadows or strokes if enabled

```mermaid
flowchart TD
    start["SetText() called"] --> decode["DecodeToUnicode()"]
    decode --> validate["ValidateSelection()"]
    validate --> updateText["UpdateText()"]
    
    updateText --> wordWrap{"wordWrap_\nenabled?"}
    wordWrap -->|"Yes"| wrapCalc["Calculate line breaks\nbased on width"]
    wordWrap -->|"No"| noWrap["Use text as-is"]
    
    wrapCalc --> rowCalc["Calculate row widths"]
    noWrap --> rowCalc
    
    rowCalc --> sizeCalc["Set element size\nbased on text"]
    sizeCalc --> dirtyFlag["Mark charLocationsDirty_"]
    
    dirtyFlag --> getBatches["GetBatches() called\nfor rendering"]
    getBatches --> checkDirty{"charLocationsDirty_?"}
    checkDirty -->|"Yes"| updateLoc["UpdateCharLocations()"]
    checkDirty -->|"No"| continue["Continue with batches"]
    
    updateLoc --> continue
    
    continue --> hoverBatch["Add hover/selection batch"]
    hoverBatch --> effectBatch["Apply text effect if any"]
    effectBatch --> constructBatch["ConstructBatch() for each\nfont texture page"]
    constructBatch --> addBatch["Add to UI batches"]
```

Sources: [Source/Urho3D/UI/Text.cpp:101-228](). [Source/Urho3D/UI/Text.cpp:472-801]().

### Text Features

- **Unicode support**: Full Unicode text rendering
- **Word wrapping**: Automatic line breaks based on container width
- **Multiple alignments**: Left, right, center, and custom alignment options
- **Variable row spacing**: Customizable spacing between text rows
- **Text selection**: Support for selecting portions of text
- **Auto localization**: Optional automatic translation of text
- **Character position queries**: Ability to get position and size of individual characters

## Text Effects

The `Text` class supports several visual effects to enhance text appearance:

| Effect | Description | Parameters |
|--------|-------------|------------|
| None | Regular text rendering | - |
| Shadow | Text with a drop shadow | Shadow offset, shadow color |
| Stroke | Text with an outline | Stroke thickness, stroke color, round stroke |

```mermaid
graph TD
    subgraph "Text Effect Implementation"
        text["Text to render"]
        
        text --> effect{"TextEffect?"}
        
        effect -->|"TE_NONE"| renderNormal["Render text normally"]
        
        effect -->|"TE_SHADOW"| shadow["Render shadow offset text\nwith effect color"]
        shadow --> renderNormal
        
        effect -->|"TE_STROKE"| stroke{"roundStroke_?"}
        stroke -->|"Yes"| roundStroke["Render in circle pattern\naround each character"]
        stroke -->|"No"| regularStroke["Render in rectangular\npattern around each character"]
        roundStroke --> renderNormal
        regularStroke --> renderNormal
    end
```

Sources: [Source/Urho3D/UI/Text.cpp:22-28](). [Source/Urho3D/UI/Text.cpp:168-214]().

## 3D Text Rendering

The `Text3D` class extends text rendering into 3D space by combining the functionality of the `Text` class with the `Drawable` system, allowing text to be rendered as part of the 3D scene.

### Text3D Structure

```mermaid
classDiagram
    class Drawable {
        +UpdateBatches()
        +UpdateGeometry()
        +GetUpdateGeometryType()
    }
    
    class Text3D {
        -Text text_
        -VertexBuffer* vertexBuffer_
        -Material* material_
        -FaceCameraMode faceCameraMode_
        -bool fixedScreenSize_
        +SetFont(Font*, float)
        +SetText(String)
        +SetFaceCameraMode()
        +SetFixedScreenSize()
        -UpdateTextBatches()
        -UpdateTextMaterials()
        -CalculateFixedScreenSize()
    }
    
    Drawable <|-- Text3D
    Text3D --> Text : contains
    
    class FaceCameraMode {
        FC_NONE
        FC_ROTATE_XYZ
        FC_ROTATE_Y
        FC_LOOKAT_XYZ
        FC_LOOKAT_Y
        FC_LOOKAT_MIXED
        FC_DIRECTION
    }
    
    Text3D --> FaceCameraMode : uses
```

Sources: [Source/Urho3D/UI/Text3D.h:17-247](). [Source/Urho3D/Graphics/BillboardSet.cpp:30-40]().

### 3D Text Rendering Process

The process for rendering text in 3D space involves:

1. **Text processing**: Use the contained `Text` object to generate text batches
2. **Vertex buffer creation**: Convert UI batches to 3D geometry
3. **Material setup**: Configure materials for 3D rendering, including SDF support
4. **Camera facing**: Apply camera rotation based on the face camera mode

```mermaid
flowchart TD
    start["Text3D::UpdateBatches()"] --> distance["Calculate distance from camera"]
    distance --> faceCamera{"faceCameraMode_\n!= FC_NONE?"}
    faceCamera -->|"Yes"| calcFixed["CalculateFixedScreenSize()"]
    faceCamera -->|"No"| fixedScreen{"fixedScreenSize_?"}
    
    fixedScreen -->|"Yes"| calcFixed
    fixedScreen -->|"No"| updateBatches["Update batches with transforms"]
    
    calcFixed --> updateBatches
    updateBatches --> dataLoss{"fontDataLost_?"}
    dataLost -->|"Yes"| setFlag["Set flag for geometry update"]
    dataLost -->|"No"| done["Done"]
    
    setFlag --> done
    
    updateGeom["Text3D::UpdateGeometry()"] --> checkData{"fontDataLost_?"}
    checkData -->|"Yes"| updateText["UpdateTextBatches()"]
    checkData -->|"No"| checkFace{"faceCameraMode_ != FC_NONE?"}
    
    updateText --> updateMat["UpdateTextMaterials()"]
    updateMat --> calcFixedAgain["CalculateFixedScreenSize()"]
    
    checkFace -->|"Yes"| calcFixedAgain
    checkFace -->|"No"| checkFixed{"fixedScreenSize_?"}
    
    checkFixed -->|"Yes"| calcFixedAgain
    checkFixed -->|"No"| checkGeom{"geometryDirty_?"}
    
    calcFixedAgain --> checkGeom
    
    checkGeom -->|"Yes"| updateGeometry["Update geometry draw ranges"]
    checkGeom -->|"No"| bufferCheck{"vertexBuffer is dirty?"}
    
    updateGeometry --> bufferCheck
    
    bufferCheck -->|"Yes"| updateBuffer["Update vertex buffer data"]
    bufferCheck -->|"No"| geometryDone["Done"]
    
    updateBuffer --> geometryDone
```

Sources: [Source/Urho3D/UI/Text3D.cpp:96-152](). [Source/Urho3D/UI/Text3D.cpp:557-748]().

### Text3D Features

- **Multiple face camera modes**: Different ways text can face the camera
- **Fixed screen size**: Option to maintain consistent text size regardless of distance
- **3D text effects**: Support for the same effects as 2D text
- **Material customization**: Can use custom materials for rendering
- **Integration with 3D scene**: Behaves like any other drawable in the scene

## Integration with UI System

The `Text` class is designed to function as part of the UI hierarchy:

- Inherits from `UISelectable` which provides selection functionality
- Participates in the UI layout system with features like alignment and wordwrap
- Can respond to UI events and user interaction
- Supports parent-child relationships with other UI elements

## Integration with 3D Scene

The `Text3D` class integrates with the scene graph and rendering pipeline:

- Inherits from `Drawable` for integration with 3D rendering
- Can be attached to any node in the scene
- Works with the camera system for proper orientation
- Shares concepts with other camera-facing elements like billboards

## Performance Considerations

### Text Rendering Optimization

1. **Minimize text changes**:
   - Changing text frequently causes regeneration of text batches
   - Avoid dynamic text updates when possible

2. **Font considerations**:
   - Bitmap fonts are typically faster than TrueType fonts
   - SDF fonts provide good quality at various sizes with a single texture

3. **Text effects**:
   - Text effects (shadows, strokes) increase rendering overhead
   - Stroke effect with many samples is particularly expensive

4. **3D text specifics**:
   - Use fixed screen size carefully as it requires recalculation every frame
   - Face camera modes require transformation updates on camera movement

### Memory Usage

1. **Font caching**:
   - Font faces are cached by point size, consuming memory for each size used
   - Font textures can be large, especially for fonts with many glyphs

2. **Text batches**:
   - Large amounts of text generate large batches
   - Consider breaking up extensive text into multiple elements

## Related Concepts

### Billboards

The text rendering system, particularly for 3D text, shares concepts with the billboard system:

- Camera-facing behavior
- Screen-space sizing options
- Vertex buffer management

The `BillboardSet` class provides similar functionality for rendering camera-oriented quads in 3D space.

Sources: [Source/Urho3D/Graphics/BillboardSet.h:42-215](). [Source/Urho3D/Graphics/BillboardSet.cpp:59-90]().

### Serialization

Text elements support serialization through the `Serializable` system:

- Font, text, alignment, etc. can be saved and loaded
- `Text3D` additionally serializes 3D-specific properties

Sources: [Source/Urho3D/Scene/Serializable.h:27-141](). [Source/Urho3D/UI/Text.cpp:428-470]().

## Common Usage Examples

### Creating 2D Text

```cpp
// Create a Text element
auto* text = new Text(context);
uiRoot->AddChild(text);

// Configure the text
text->SetFont(cache->GetResource<Font>("Fonts/Arial.ttf"), 16);
text->SetText("Hello, World!");
text->SetColor(Color::GREEN);
text->SetHorizontalAlignment(HA_CENTER);
text->SetVerticalAlignment(VA_CENTER);
```

### Creating 3D Text

```cpp
// Create a Text3D component
Node* textNode = scene_->CreateChild("Text3D");
auto* text3D = textNode->CreateComponent<Text3D>();

// Configure the 3D text
text3D->SetFont(cache->GetResource<Font>("Fonts/BlueHighway.ttf"), 24);
text3D->SetText("Hello 3D World!");
text3D->SetColor(Color::YELLOW);
text3D->SetFaceCameraMode(FC_ROTATE_XYZ);
```

### Adding Text Effects

```cpp
// Add a shadow effect
text->SetTextEffect(TE_SHADOW);
text->SetEffectColor(Color(0.0f, 0.0f, 0.0f, 0.5f));
text->SetEffectShadowOffset(IntVector2(2, 2));

// Or add a stroke/outline effect
text->SetTextEffect(TE_STROKE);
text->SetEffectColor(Color::BLACK);
text->SetEffectStrokeThickness(2);
```

---

# Page: User Interface and Input System

# User Interface and Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/48_Hello3DUI/CMakeLists.txt
- Source/Samples/48_Hello3DUI/Hello3DUI.cpp
- Source/Samples/48_Hello3DUI/Hello3DUI.h
- Source/Urho3D/AngelScript/SceneAPI.cpp
- Source/Urho3D/Core/Attribute.h
- Source/Urho3D/Graphics/ParticleEffect.cpp
- Source/Urho3D/Graphics/ParticleEffect.h
- Source/Urho3D/Input/Input.cpp
- Source/Urho3D/Input/Input.h
- Source/Urho3D/Input/InputEvents.h
- Source/Urho3D/Scene/SceneEvents.h
- Source/Urho3D/UI/ProgressBar.cpp
- Source/Urho3D/UI/ProgressBar.h
- Source/Urho3D/UI/UI.cpp
- Source/Urho3D/UI/UI.h
- Source/Urho3D/UI/UIComponent.cpp
- Source/Urho3D/UI/UIComponent.h
- Source/Urho3D/UI/UIEvents.h
- Source/Urho3D/Urho2D/ParticleEffect2D.cpp
- bin/Data/EditorStrings.json
- bin/Data/Particle/Burst.xml
- bin/Data/Scripts/48_Hello3DUI.as
- bin/Data/Scripts/Editor.as
- bin/Data/Scripts/Editor/AttributeEditor.as
- bin/Data/Scripts/Editor/EditorActions.as
- bin/Data/Scripts/Editor/EditorColorWheel.as
- bin/Data/Scripts/Editor/EditorCubeCapture.as
- bin/Data/Scripts/Editor/EditorEventsHandlers.as
- bin/Data/Scripts/Editor/EditorHierarchyWindow.as
- bin/Data/Scripts/Editor/EditorInspectorWindow.as
- bin/Data/Scripts/Editor/EditorLayers.as
- bin/Data/Scripts/Editor/EditorParticleEffect.as
- bin/Data/Scripts/Editor/EditorPreferences.as
- bin/Data/Scripts/Editor/EditorResourceBrowser.as
- bin/Data/Scripts/Editor/EditorScene.as
- bin/Data/Scripts/Editor/EditorSettings.as
- bin/Data/Scripts/Editor/EditorSpawn.as
- bin/Data/Scripts/Editor/EditorUI.as
- bin/Data/Scripts/Editor/EditorUIElement.as
- bin/Data/Scripts/Editor/EditorView.as
- bin/Data/Textures/Editor/HSV20.png
- bin/Data/UI/EditorColorWheel.xml
- bin/Data/UI/EditorLayersWindow.xml
- bin/Data/UI/EditorParticleEffectWindow.xml
- bin/Data/UI/EditorPreferencesDialog.xml
- bin/Data/UI/EditorSettingsDialog.xml
- bin/Data/UI/EditorSpawnWindow.xml

</details>



This page documents Urho3D's UI and Input systems which provide the foundation for user interaction with applications built on the engine. The Input system handles keyboard, mouse, touch, and joystick inputs across platforms, while the UI system provides a framework for creating and managing hierarchical UI elements with styling and event handling. Together, they enable interactive applications that combine 3D content with 2D interfaces.

For information about the rendering pipeline that renders the UI, see the [Rendering System](#4) page.

## Architecture Overview

The UI and Input systems are separate but tightly integrated subsystems in Urho3D. The following diagram shows their relationship:

```mermaid
flowchart TD
    OS["Operating System"] --> SDL["SDL Events"]
    SDL --> Input["Input Subsystem"]
    Input --> Engine["Urho3D Engine Events"]
    Input --> UI["UI Subsystem"]
    UI --> UIElements["UI Elements"]
    
    subgraph "Input Events"
        MouseEvents["Mouse Events"]
        KeyboardEvents["Keyboard Events"]
        TouchEvents["Touch Events"]
        JoystickEvents["Joystick Events"]
    end
    
    Input --> MouseEvents
    Input --> KeyboardEvents
    Input --> TouchEvents
    Input --> JoystickEvents
    
    subgraph "UI Events"
        UIMouseEvents["UI Mouse Events"]
        UIFocusEvents["UI Focus Events"]
        UIDragEvents["UI Drag Events"]
    end
    
    UI --> UIMouseEvents
    UI --> UIFocusEvents
    UI --> UIDragEvents
```

Sources: [Source/Urho3D/Input/Input.h](), [Source/Urho3D/UI/UI.h](), [Source/Urho3D/UI/UIEvents.h](), [Source/Urho3D/Input/InputEvents.h]()

## Input System

The Input system handles user input from devices like keyboards, mice, touchscreens, and game controllers, converting raw SDL events into Urho3D-specific input events.

### Core Components

```mermaid
classDiagram
    class Object {
        +SendEvent()
        +SubscribeToEvent()
    }
    class Input {
        -mouseButtonDown_ : int
        -mouseButtonPress_ : int
        -mousePosition_ : IntVector2
        -mouseMode_ : MouseMode
        -touches_ : HashMap
        -joysticks_ : HashMap
        -keyDown_ : bool[]
        -keyPress_ : bool[]
        +Update()
        +SetMouseVisible(bool)
        +SetMouseMode(MouseMode)
        +GetKeyDown(Key) : bool
        +GetMouseButtonDown(int) : bool
        +GetMousePosition() : IntVector2
    }
    Object <|-- Input
    
    class TouchState {
        +touchID_ : int
        +position_ : IntVector2
        +lastPosition_ : IntVector2
        +delta_ : IntVector2
        +pressure_ : float
        +GetTouchedElement() : UIElement*
    }
    
    class JoystickState {
        +joystick_ : SDL_Joystick*
        +joystickID_ : SDL_JoystickID
        +controller_ : SDL_GameController*
        +screenJoystick_ : UIElement*
        +name_ : String
        +buttons_ : Vector~bool~
        +axes_ : Vector~float~
        +hats_ : Vector~int~
    }
    
    Input "1" *-- "0..*" TouchState : Contains
    Input "1" *-- "0..*" JoystickState : Contains
```

Sources: [Source/Urho3D/Input/Input.h:142-831](), [Source/Urho3D/Input/Input.h:39-57](), [Source/Urho3D/Input/Input.h:59-135]()

### Mouse Modes

The Input system supports different mouse modes that control cursor behavior:

| Mouse Mode | Description |
|------------|-------------|
| MM_ABSOLUTE | Default mode - cursor is visible and can move freely |
| MM_RELATIVE | Used for camera control - cursor is invisible and confined to window |
| MM_WRAP | Cursor wraps around window edges |
| MM_FREE | Cursor is not confined even when invisible |

Mouse modes can be changed using `Input::SetMouseMode()`:

```cpp
input->SetMouseMode(MM_RELATIVE); // For camera control
input->SetMouseMode(MM_ABSOLUTE); // For UI interaction
```

Sources: [Source/Urho3D/Input/Input.h:20-27](), [Source/Urho3D/Input/Input.cpp:833-911]()

### Input Events

The Input system generates the following events:

| Event | Description | Parameters |
|-------|-------------|------------|
| E_MOUSEBUTTONDOWN | Mouse button pressed | Button, Buttons, Qualifiers, Clicks |
| E_MOUSEBUTTONUP | Mouse button released | Button, Buttons, Qualifiers |
| E_MOUSEMOVE | Mouse moved | X, Y, DX, DY, Buttons, Qualifiers |
| E_MOUSEWHEEL | Mouse wheel moved | Wheel, Buttons, Qualifiers |
| E_KEYDOWN | Key pressed | Key, Scancode, Buttons, Qualifiers, Repeat |
| E_KEYUP | Key released | Key, Scancode, Buttons, Qualifiers |
| E_TEXTINPUT | Text input | Text |
| E_TOUCHBEGIN | Touch began | TouchID, X, Y, Pressure |
| E_TOUCHEND | Touch ended | TouchID, X, Y |
| E_TOUCHMOVE | Touch moved | TouchID, X, Y, DX, DY, Pressure |

Example of subscribing to input events:

```cpp
SubscribeToEvent(E_KEYDOWN, URHO3D_HANDLER(MyClass, HandleKeyDown));
SubscribeToEvent(E_MOUSEBUTTONDOWN, URHO3D_HANDLER(MyClass, HandleMouseButtonDown));
```

Sources: [Source/Urho3D/Input/InputEvents.h:13-267]()

### Input Update Cycle

The Input update cycle processes input events and maintains input state:

```mermaid
flowchart TD
    Start["Input::Update()"] --> PollEvents["Poll SDL Events"]
    PollEvents --> HandleEvents["Process SDL Events"]
    HandleEvents --> UpdateDrag["Handle Drag Events"]
    UpdateDrag --> ProcessHover["Process Hover State"]
    ProcessHover --> ProcessTouch["Process Touch Input"]
    ProcessTouch --> End["Send Events"]
```

Sources: [Source/Urho3D/Input/Input.cpp:391-538]()

### Touch and Joystick Support

The Input system provides comprehensive support for touch and joystick input:

- Touch input represented by `TouchState` objects
- Joysticks/controllers represented by `JoystickState` objects
- Screen joystick support (virtual joysticks for touch devices)
- Touch emulation for testing touch interfaces on desktop

Screen joysticks can be created from XML layouts:

```cpp
SDL_JoystickID joystickId = input->AddScreenJoystick(
    cache->GetResource<XMLFile>("UI/ScreenJoystick.xml"),
    cache->GetResource<XMLFile>("UI/DefaultStyle.xml")
);
```

Sources: [Source/Urho3D/Input/Input.cpp:969-1073](), [Source/Urho3D/Input/Input.cpp:312-335]()

## UI System

The UI system manages a hierarchy of UI elements, renders them, and processes input events to handle UI interactions.

### Core Components

```mermaid
classDiagram
    class Object {
        +SendEvent()
        +SubscribeToEvent()
    }
    class UI {
        -rootElement_ : UIElement*
        -rootModalElement_ : UIElement*
        -cursor_ : Cursor*
        -focusElement_ : UIElement*
        -batches_ : PODVector~UIBatch~
        -vertexData_ : PODVector~float~
        +Update(timeStep)
        +Render()
        +SetCursor(cursor)
        +SetFocusElement(element)
        +LoadLayout(XMLFile*) : UIElement*
        +SaveLayout(UIElement*) : bool
    }
    Object <|-- UI
    
    class UIElement {
        -position_ : IntVector2
        -size_ : IntVector2
        -minSize_ : IntVector2
        -style_ : String
        -visible_ : bool
        -children_ : Vector~UIElement*~
        +Update(timeStep)
        +LoadXML(XMLElement)
        +SetStyle(style)
        +SetSize(width, height)
        +SetPosition(x, y)
        +AddChild(element)
    }
    
    class Cursor {
        -shape_ : String
        -useSystemShapes_ : bool
        +SetShape(shape)
        +SetPosition(position)
    }
    
    UI "1" *-- "1" UIElement : rootElement_
    UI "1" *-- "1" UIElement : rootModalElement_
    UI "1" o-- "0..1" Cursor : cursor_
    UIElement "1" *-- "0..*" UIElement : children_
```

Sources: [Source/Urho3D/UI/UI.h:41-719](), [Source/Urho3D/UI/UI.cpp:73-133]()

### UI Element Hierarchy

The UI system uses a hierarchical structure where every UI element can contain child elements:

```mermaid
flowchart TD
    Root["UI.rootElement_"] --> A["Window A"]
    Root --> B["Window B"]
    A --> A1["Button"]
    A --> A2["Text"]
    B --> B1["ListView"]
    B1 --> B1a["ListItem 1"]
    B1 --> B1b["ListItem 2"]
```

The `UI` class manages two root elements:
- `rootElement_`: Contains all regular UI elements
- `rootModalElement_`: Contains modal elements that block interaction with the regular UI

Sources: [Source/Urho3D/UI/UI.cpp:73-76](), [Source/Urho3D/UI/UI.cpp:290-296]()

### UI Element Types

Urho3D provides many built-in UI element types:

| Element Type | Description |
|--------------|-------------|
| UIElement | Base class for all UI elements |
| BorderImage | Image with a border |
| Button | Clickable button |
| CheckBox | Toggle button |
| Cursor | Mouse cursor |
| DropDownList | List with drop-down selection |
| LineEdit | Single-line text editor |
| ListView | Scrollable list |
| Menu | Menu that can be expanded |
| ScrollBar | Scrollbar for scrollable content |
| Slider | Adjustable slider |
| Text | Text display |
| ToolTip | Tooltip popup |
| View3D | 3D scene view within UI |
| Window | Window with title bar and close button |

Sources: [Source/Urho3D/UI/UI.cpp](), [bin/Data/UI/DefaultStyle.xml]()

### UI Events

The UI system generates events for UI interactions:

| Event | Description | Parameters |
|-------|-------------|------------|
| E_UIMOUSECLICK | Mouse click on UI element | Element, X, Y, Button, Buttons, Qualifiers |
| E_UIMOUSECLICKEND | Mouse click end on UI element | Element, X, Y, Button, Buttons, Qualifiers |
| E_HOVERBEGIN | Mouse hover begins on element | Element |
| E_HOVEREND | Mouse hover ends on element | Element |
| E_DRAGBEGIN | Drag operation begins | Element, X, Y, ElementX, ElementY, Buttons, Qualifiers |
| E_DRAGMOVE | Drag operation moves | Element, X, Y, ElementX, ElementY, Buttons, Qualifiers, DX, DY |
| E_DRAGEND | Drag operation ends | Element, X, Y, ElementX, ElementY, Buttons, Qualifiers |
| E_DRAGCANCEL | Drag operation canceled | Element, X, Y, ElementX, ElementY, Buttons, Qualifiers |
| E_FOCUSED | Element gained focus | Element, ByKey |
| E_DEFOCUSED | Element lost focus | Element |

Example of subscribing to UI events:

```cpp
SubscribeToEvent(button, E_RELEASED, URHO3D_HANDLER(MyClass, HandleButtonClick));
```

Sources: [Source/Urho3D/UI/UIEvents.h:10-150]()

### UI Rendering

The UI system renders elements by generating batches of textured quads:

```mermaid
flowchart LR
    Update["UI.Update()"] --> RenderUpdate["UI.RenderUpdate()"]
    RenderUpdate --> GetBatches["Generate UI Batches"]
    GetBatches --> VertexData["Fill Vertex Data"]
    VertexData --> Render["UI.Render()"]
    Render --> Draw["Draw UI Batches"]
    
    UIElement["UIElement.GetBatches()"] --> GetBatches
```

The rendering process:
1. `UI::RenderUpdate()` collects UI batches from all visible elements
2. UI batches are converted to vertex data
3. `UI::Render()` renders the batches using the vertex data

Sources: [Source/Urho3D/UI/UI.cpp:394-524]()

## Integration Between UI and Input

The UI and Input systems are tightly integrated to handle user interaction with UI elements.

### Event Processing Flow

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant SDL as SDL
    participant Input as Input System
    participant UI as UI System
    participant UIElement as UI Element
    
    OS->>SDL: Raw Input
    SDL->>Input: SDL_Event
    Input->>Input: Process Event
    Input->>UI: E_MOUSEBUTTONDOWN
    UI->>UI: GetElementAt(position)
    UI->>UIElement: RouteMouseEvent
    UIElement->>UI: E_UIMOUSECLICK
```

The UI system subscribes to input events to process UI interactions:

```cpp
SubscribeToEvent(E_MOUSEBUTTONDOWN, URHO3D_HANDLER(UI, HandleMouseButtonDown));
SubscribeToEvent(E_MOUSEBUTTONUP, URHO3D_HANDLER(UI, HandleMouseButtonUp));
SubscribeToEvent(E_MOUSEMOVE, URHO3D_HANDLER(UI, HandleMouseMove));
SubscribeToEvent(E_MOUSEWHEEL, URHO3D_HANDLER(UI, HandleMouseWheel));
SubscribeToEvent(E_TOUCHBEGIN, URHO3D_HANDLER(UI, HandleTouchBegin));
SubscribeToEvent(E_TOUCHEND, URHO3D_HANDLER(UI, HandleTouchEnd));
SubscribeToEvent(E_TOUCHMOVE, URHO3D_HANDLER(UI, HandleTouchMove));
SubscribeToEvent(E_KEYDOWN, URHO3D_HANDLER(UI, HandleKeyDown));
SubscribeToEvent(E_TEXTINPUT, URHO3D_HANDLER(UI, HandleTextInput));
```

Sources: [Source/Urho3D/UI/UI.cpp:118-127](), [Source/Urho3D/UI/UI.cpp:298-388]()

### Focus Management

The UI system manages keyboard focus between UI elements:

```mermaid
flowchart TD
    Input["Input Event"] --> FocusCheck["Element Focusable?"]
    FocusCheck -->|Yes| RemoveFocus["Remove Focus from Current Element"]
    RemoveFocus --> SetFocus["Set Focus to New Element"]
    SetFocus --> SendEvents["Send Focus Events"]
    FocusCheck -->|No| End["End"]
```

When UI focus changes:
1. The previously focused element loses focus (E_DEFOCUSED)
2. The new element gains focus (E_FOCUSED)
3. The UI sends a focus change event (E_FOCUSCHANGED)

Sources: [Source/Urho3D/UI/UI.cpp:160-214]()

### Modal Elements

The UI system supports modal elements (like dialog windows) that take priority in input handling:

```mermaid
flowchart TD
    SetModal["SetModalElement(element, true)"] --> AddToRoot["Add to rootModalElement_"]
    AddToRoot --> BlockInput["Block Input to Other Elements"]
    BlockInput --> WaitForDismiss["Wait for Modal Dismissal"]
    WaitForDismiss --> Restore["Restore Original Parent"]
```

Modal elements block input to other UI elements until they are dismissed.

Sources: [Source/Urho3D/UI/UI.cpp:216-288]()

## Additional Features

### Layout Systems

UI elements support several layout modes:

| Layout Mode | Description |
|-------------|-------------|
| LM_FREE | Elements positioned freely |
| LM_HORIZONTAL | Elements arranged horizontally |
| LM_VERTICAL | Elements arranged vertically |
| LM_HORIZ_FLOW | Elements wrap horizontally when needed |
| LM_VERT_FLOW | Elements wrap vertically when needed |

Example:
```cpp
UIElement* container = new UIElement(context);
container->SetLayout(LM_VERTICAL, 8); // Vertical layout with 8px spacing
```

Sources: [Source/Urho3D/UI/UIElement.h]()

### Style System

The UI system supports XML-defined styles:

```mermaid
flowchart LR
    StyleXML["Style XML File"] --> ParseStyles["Parse Styles"]
    ParseStyles --> StyleMap["Style Map"]
    StyleMap --> ApplyStyle["Apply Style to Elements"]
```

Styles define visual properties like colors, fonts, textures, and layout properties.

Example:
```cpp
button->SetStyleAuto(); // Apply default style based on element type
button->SetStyle("RedButton"); // Apply specific style
```

Sources: [Source/Urho3D/UI/UI.cpp:553-602](), [bin/Data/UI/DefaultStyle.xml]()

### UI Component

The `UIComponent` allows rendering UI elements on 3D objects:

```mermaid
flowchart LR
    UIComponent["UIComponent"] --> UIElement["Root UIElement"]
    UIComponent --> Texture["Texture"]
    Texture --> Material["Material"]
    Material --> Model["Model in Scene"]
```

This enables UI interfaces on 3D objects within the scene.

Sources: [Source/Urho3D/UI/UIComponent.cpp:33-104]()

## Common Use Cases

### Creating UI Elements

```cpp
// Create a window
Window* window = ui->GetRoot()->CreateChild<Window>();
window->SetSize(300, 200);
window->SetPosition(100, 100);
window->SetStyleAuto();

// Add a button to the window
Button* button = window->CreateChild<Button>();
button->SetSize(100, 30);
button->SetPosition(100, 50);
button->SetStyleAuto();

// Add text to the button
Text* text = button->CreateChild<Text>();
text->SetAlignment(HA_CENTER, VA_CENTER);
text->SetText("Click Me");
text->SetStyleAuto();
```

### Loading UI Layouts

```cpp
// Load a UI layout from XML
SharedPtr<UIElement> layout = ui->LoadLayout(
    cache->GetResource<XMLFile>("UI/MyLayout.xml"), 
    cache->GetResource<XMLFile>("UI/DefaultStyle.xml")
);
ui->GetRoot()->AddChild(layout);
```

### Handling UI Events

```cpp
// Subscribe to button click
SubscribeToEvent(button, E_RELEASED, URHO3D_HANDLER(MyClass, HandleButtonClick));

// Event handler
void MyClass::HandleButtonClick(StringHash eventType, VariantMap& eventData)
{
    // Button was clicked, take action
}
```

### Configuring Input for 3D Camera Control

```cpp
// Setup for 3D camera control
input->SetMouseVisible(false);
input->SetMouseMode(MM_RELATIVE);

// Restore for UI interaction
input->SetMouseVisible(true);
input->SetMouseMode(MM_ABSOLUTE);
```

## Urho3D Editor Implementation

The Urho3D editor provides a practical example of combining UI and Input systems:

```mermaid
flowchart TD
    EditorUI["Editor UI"] --> MenuBar["Menu Bar"]
    EditorUI --> ToolBar["Tool Bar"]
    EditorUI --> Windows["Editor Windows"]
    Windows --> Hierarchy["Hierarchy Window"]
    Windows --> Inspector["Inspector Window"]
    Windows --> ResourceBrowser["Resource Browser"]
    EditorUI --> Viewport["Viewport UI"]
    Viewport --> Gizmo["Manipulation Gizmo"]
```

The editor implements:
- Menu system for commands
- Hierarchical scene view
- Property inspector
- Resource browser
- 3D viewport with gizmo manipulation
- Multiple input modes (camera control, object manipulation)

Sources: [bin/Data/Scripts/Editor/EditorUI.as:69-102](), [bin/Data/Scripts/Editor/EditorView.as:76-509]()

## Conclusion

Urho3D's UI and Input systems provide a comprehensive framework for creating interactive applications. The Input system manages user input from various devices, while the UI system provides a flexible hierarchy of UI elements with styling and event handling. These systems integrate tightly to enable seamless user interaction with both 2D interfaces and 3D content.

Sources: [Source/Urho3D/Input/Input.h](), [Source/Urho3D/UI/UI.h](), [Source/Urho3D/UI/UIEvents.h](), [Source/Urho3D/Input/InputEvents.h]()

---

# Page: Input Handling

# Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/48_Hello3DUI/CMakeLists.txt
- Source/Samples/48_Hello3DUI/Hello3DUI.cpp
- Source/Samples/48_Hello3DUI/Hello3DUI.h
- Source/Urho3D/Input/Input.cpp
- Source/Urho3D/Input/Input.h
- Source/Urho3D/Input/InputEvents.h
- Source/Urho3D/Scene/SceneEvents.h
- Source/Urho3D/UI/ProgressBar.cpp
- Source/Urho3D/UI/ProgressBar.h
- Source/Urho3D/UI/UI.cpp
- Source/Urho3D/UI/UI.h
- Source/Urho3D/UI/UIComponent.cpp
- Source/Urho3D/UI/UIComponent.h
- Source/Urho3D/UI/UIEvents.h
- bin/Data/Scripts/48_Hello3DUI.as

</details>



The Urho3D Input system provides a unified interface for receiving and processing user inputs from various devices including keyboards, mice, touchscreens, and joysticks. This documentation describes the input subsystem architecture, supported devices, input modes, and integration with the UI system. For information about UI elements and rendering, see [UI Components](#5.2).

## Input System Overview

The Input subsystem converts operating system window messages into an abstracted input state, making it possible to handle input consistently across different platforms. It manages key states, mouse position and buttons, touch input, joystick controls, and emits events that other systems can listen for.

```mermaid
graph TD
    subgraph "Input Subsystem"
        Input["Input Class"]
        InputEvents["Input Events"]
        JoystickState["Joystick State"]
        TouchState["Touch State"]
    end

    subgraph "Platform Layer"
        SDL["SDL Input"]
        OS["OS Input Events"]
    end

    subgraph "Application Layer"
        App["Application Logic"]
        UI["UI System"]
        Scene["Scene Components"]
    end

    OS --> SDL
    SDL --> Input
    Input --> InputEvents
    InputEvents --> App
    InputEvents --> UI
    InputEvents --> Scene
    Input --> JoystickState
    Input --> TouchState
```

Diagram: Input System Architecture

Sources: [Source/Urho3D/Input/Input.h:142-491](), [Source/Urho3D/Input/InputEvents.h:10-226]()

## Input Class and Initialization

The Input subsystem is implemented as the `Input` class which inherits from `Object`. It is created during engine initialization and automatically updates during each frame. The subsystem automatically initializes when the first screen mode is set.

```mermaid
classDiagram
    class Object {
        +SendEvent()
        +SubscribeToEvent()
    }
    
    class Input {
        -keyDown_ : HashSet~int~
        -keyPress_ : HashSet~int~
        -mouseButtonDown_ : MouseButtonFlags
        -mouseButtonPress_ : MouseButtonFlags
        -lastMousePosition_ : IntVector2
        -mouseMove_ : IntVector2
        -joysticks_ : HashMap~JoystickID, JoystickState~
        -touches_ : HashMap~int, TouchState~
        -mouseMode_ : MouseMode
        +Update()
        +GetKeyDown(Key)
        +GetKeyPress(Key)
        +GetMouseButtonDown(MouseButtonFlags)
        +GetMousePosition()
        +GetMouseMove()
        +GetJoystick(SDL_JoystickID)
        +GetTouch(int)
        +SetMouseVisible(bool)
        +SetMouseMode(MouseMode)
        +SetScreenKeyboardVisible(bool)
    }
    
    Object <|-- Input
```

Diagram: Input Class Structure

Sources: [Source/Urho3D/Input/Input.h:142-491](), [Source/Urho3D/Input/Input.cpp:337-380]()

When first initialized, the Input subsystem:
1. Requires SDL with joystick and game controller subsystems
2. Sets up callback events
3. Prepares touch handling capability
4. Subscribes to screen mode events

## Input Events

The Input subsystem emits events when input state changes. Applications can subscribe to these events to respond to user input.

### Key Input Events

| Event Name | Description | Parameters |
|------------|-------------|------------|
| E_KEYDOWN | Key pressed | Key, Scancode, Buttons, Qualifiers, Repeat |
| E_KEYUP | Key released | Key, Scancode, Buttons, Qualifiers |
| E_TEXTINPUT | Text input | Text |

### Mouse Input Events

| Event Name | Description | Parameters |
|------------|-------------|------------|
| E_MOUSEBUTTONDOWN | Mouse button pressed | Button, Buttons, Qualifiers, Clicks |
| E_MOUSEBUTTONUP | Mouse button released | Button, Buttons, Qualifiers |
| E_MOUSEMOVE | Mouse moved | X, Y, DX, DY, Buttons, Qualifiers |
| E_MOUSEWHEEL | Mouse wheel moved | Wheel, Buttons, Qualifiers |

### Touch Input Events

| Event Name | Description | Parameters |
|------------|-------------|------------|
| E_TOUCHBEGIN | Finger press on screen | TouchID, X, Y, Pressure |
| E_TOUCHEND | Finger release from screen | TouchID, X, Y |
| E_TOUCHMOVE | Finger movement on screen | TouchID, X, Y, DX, DY, Pressure |

### Joystick Events

| Event Name | Description | Parameters |
|------------|-------------|------------|
| E_JOYSTICKCONNECTED | Joystick connected | JoystickID |
| E_JOYSTICKDISCONNECTED | Joystick disconnected | JoystickID |
| E_JOYSTICKBUTTONDOWN | Joystick button pressed | JoystickID, Button |
| E_JOYSTICKBUTTONUP | Joystick button released | JoystickID, Button |
| E_JOYSTICKAXISMOVE | Joystick axis moved | JoystickID, Button, Position |
| E_JOYSTICKHATMOVE | Joystick hat moved | JoystickID, Button, Position |

Sources: [Source/Urho3D/Input/InputEvents.h:10-226]()

## Subscribing to Input Events

To handle input events, components or objects must subscribe to the relevant events:

```c++
// Example subscription in a class constructor
SubscribeToEvent(E_KEYDOWN, URHO3D_HANDLER(MyClass, HandleKeyDown));
SubscribeToEvent(E_MOUSEBUTTONDOWN, URHO3D_HANDLER(MyClass, HandleMouseButtonDown));

// Example handler methods
void MyClass::HandleKeyDown(StringHash eventType, VariantMap& eventData)
{
    int key = eventData[KeyDown::P_KEY].GetInt();
    if (key == KEY_ESCAPE)
        engine_->Exit();
}

void MyClass::HandleMouseButtonDown(StringHash eventType, VariantMap& eventData)
{
    int button = eventData[MouseButtonDown::P_BUTTON].GetInt();
    int x = eventData[MouseButtonDown::P_X].GetInt();
    int y = eventData[MouseButtonDown::P_Y].GetInt();
    // Process mouse input
}
```

Sources: [Source/Urho3D/Input/InputEvents.h:10-226]()

## Input State Tracking

The Input subsystem maintains the current state of all input devices, which can be queried at any time.

### Keyboard State

```c++
// Check if a key is currently held down
bool keyDown = input->GetKeyDown(KEY_W);

// Check if a key was pressed this frame
bool keyPress = input->GetKeyPress(KEY_SPACE);

// Check key by scancode
bool scanDown = input->GetScancodeDown(SCANCODE_A);

// Check modifier keys (qualifiers)
bool ctrlDown = input->GetQualifierDown(QUAL_CTRL);
```

### Mouse State

```c++
// Get current mouse position
IntVector2 mousePos = input->GetMousePosition();

// Get mouse movement since last frame
IntVector2 mouseMove = input->GetMouseMove();

// Check if mouse button is down
bool leftDown = input->GetMouseButtonDown(MOUSEB_LEFT);

// Check if mouse button was clicked this frame
bool rightClick = input->GetMouseButtonPress(MOUSEB_RIGHT);

// Get mouse wheel movement
int wheel = input->GetMouseMoveWheel();
```

### Touch Input

```c++
// Get number of active touches
int numTouches = input->GetNumTouches();

// Get specific touch state
TouchState* touch = input->GetTouch(0);
if (touch)
{
    IntVector2 pos = touch->position_;
    IntVector2 delta = touch->delta_;
    float pressure = touch->pressure_;
}
```

### Joystick Input

```c++
// Get number of connected joysticks
int numJoysticks = input->GetNumJoysticks();

// Get joystick by ID
JoystickState* joystick = input->GetJoystick(joystickID);
if (joystick)
{
    // Check button state
    bool buttonDown = joystick->GetButtonDown(0);
    
    // Get axis position (-1.0 to 1.0)
    float axisPos = joystick->GetAxisPosition(0);
    
    // Get hat position (bitmask)
    int hatPos = joystick->GetHatPosition(0);
}
```

Sources: [Source/Urho3D/Input/Input.h:233-307](), [Source/Urho3D/Input/Input.cpp:313-335]()

## Mouse Modes

The Input subsystem supports different mouse modes that control how mouse input is handled:

```mermaid
graph TD
    subgraph "Mouse Modes"
        MM_ABSOLUTE["MM_ABSOLUTE<br>(Default Mode)"]
        MM_RELATIVE["MM_RELATIVE<br>(Relative Mode)"]
        MM_WRAP["MM_WRAP<br>(Wrap Mode)"]
        MM_FREE["MM_FREE<br>(Free Mode)"]
    end
    
    subgraph "Mouse Behaviors"
        Visible["Mouse Visible"]
        Hidden["Mouse Hidden"]
        Confined["Mouse Confined<br>to Window"]
        Position["Position<br>Reporting"]
        Movement["Movement<br>Reporting"]
    end
    
    MM_ABSOLUTE --> Visible
    MM_ABSOLUTE --> Position
    
    MM_RELATIVE --> Hidden
    MM_RELATIVE --> Confined
    MM_RELATIVE --> Movement
    
    MM_WRAP --> Confined
    MM_WRAP --> Position
    
    MM_FREE --> Position
    MM_FREE -.-> Visible
    MM_FREE -.-> Hidden
```

Diagram: Mouse Modes and Behaviors

Sources: [Source/Urho3D/Input/Input.h:20-27](), [Source/Urho3D/Input/Input.cpp:541-911]()

### Mouse Mode Details

- **MM_ABSOLUTE** (default): The OS cursor is visible and can move freely. When invisible, the cursor is confined to the window.
- **MM_RELATIVE**: The OS cursor is invisible and confined to the window. Reports relative movement rather than absolute position.
- **MM_WRAP**: The cursor is confined to the window and wraps around edges when reaching the border.
- **MM_FREE**: The cursor is not confined even when invisible, useful for custom cursor rendering.

```c++
// Switch to relative mouse mode (useful for camera control in FPS games)
input->SetMouseMode(MM_RELATIVE);

// Check current mouse mode
MouseMode mode = input->GetMouseMode();

// Check if mouse is locked (confined to window)
bool locked = input->IsMouseLocked();
```

## Touch Input and Gestures

The Input subsystem provides support for touch input and gesture recognition.

### Touch Handling

Touch input is reported through the touch events (E_TOUCHBEGIN, E_TOUCHMOVE, E_TOUCHEND) and can be queried through the GetTouch() method.

### Gesture Recognition

The Input subsystem supports recording and recognizing multi-touch gestures:

```c++
// Record a gesture (returns true if successful)
bool success = input->RecordGesture();

// Save recorded gestures to a file
input->SaveGestures(file);

// Load gestures from a file
int numLoaded = input->LoadGestures(file);

// Remove a gesture
input->RemoveGesture(gestureID);

// Gesture events
SubscribeToEvent(E_GESTURERECORDED, URHO3D_HANDLER(MyClass, HandleGestureRecorded));
SubscribeToEvent(E_GESTUREINPUT, URHO3D_HANDLER(MyClass, HandleGestureInput));
SubscribeToEvent(E_MULTIGESTURE, URHO3D_HANDLER(MyClass, HandleMultiGesture));
```

Sources: [Source/Urho3D/Input/Input.h:213-224](), [Source/Urho3D/Input/InputEvents.h:152-176]()

## Screen Joysticks

On mobile platforms or for touch-based controls, the Input subsystem supports creating virtual on-screen joysticks:

```c++
// Add a screen joystick with default layout
SDL_JoystickID id = input->AddScreenJoystick();

// Add a screen joystick with custom layout
SDL_JoystickID id = input->AddScreenJoystick(layoutFile, styleFile);

// Remove a screen joystick
input->RemoveScreenJoystick(id);

// Show/hide a screen joystick
input->SetScreenJoystickVisible(id, true);
```

Screen joysticks can be customized through XML files that define their appearance and behavior.

Sources: [Source/Urho3D/Input/Input.cpp:969-1114]()

## Integration with UI System

The Input subsystem works closely with the UI system to provide input handling for UI elements. The UI system subscribes to input events and processes them to determine which UI elements should receive the input.

```mermaid
sequenceDiagram
    participant SDL as SDL Event System
    participant Input as Input Subsystem
    participant UI as UI System
    participant Element as UI Element
    
    SDL->>Input: SDL Window Event
    Input->>Input: Process Event
    Input->>UI: E_MOUSEBUTTONDOWN
    UI->>UI: Find Element at Position
    UI->>Element: E_CLICK
    Element->>Element: Process Click
    Element->>UI: Response (focus change, etc.)
    
    SDL->>Input: SDL Mouse Move
    Input->>UI: E_MOUSEMOVE
    UI->>UI: Find Element under cursor
    UI->>Element: E_HOVERMOVE
    
    SDL->>Input: SDL Key Event
    Input->>UI: E_KEYDOWN
    UI->>Element: Send to focused element
```

Diagram: Input Processing Flow with UI

Sources: [Source/Urho3D/UI/UI.cpp:117-127](), [Source/Urho3D/UI/UI.cpp:336-383]()

### UI Input Processing

1. The UI system subscribes to input events from the Input subsystem
2. When an input event occurs, the UI determines which element should receive it:
   - For mouse/touch events: Elements at the cursor/touch position
   - For keyboard events: The currently focused element
3. The UI sends appropriate events to the affected elements (click, hover, key press, etc.)
4. UI elements may respond by changing state, firing events, or performing actions

### Key UI Event Handlers

The UI system implements several key input event handlers:

- `HandleMouseButtonDown`: Processes mouse button presses and initiates UI element interaction
- `HandleMouseButtonUp`: Completes click interactions and sends click events to elements
- `HandleMouseMove`: Updates hover state and handles drag operations
- `HandleKeyDown`: Routes keyboard input to the focused element
- `HandleTouchBegin/Move/End`: Processes touch input similarly to mouse input

Sources: [Source/Urho3D/UI/UI.cpp:117-127](), [Source/Urho3D/UI/UI.h:336-361]()

## Platform-Specific Considerations

The Input subsystem handles platform-specific differences to provide a consistent API across platforms.

### Desktop Platforms (Windows, macOS, Linux)

- Full support for keyboard, mouse, and joystick input
- Mouse modes for different interaction styles (absolute, relative, wrap)
- Support for multiple monitors and window focus handling

### Mobile Platforms (Android, iOS)

- Touch input as primary interaction method
- Screen joysticks for virtual controls
- On-screen keyboard support
- Accelerometer and gyroscope input (through SDL)

### Web Platform (Emscripten)

Special handling for the web platform is implemented in the `EmscriptenInput` class:

- Pointer lock API for mouse capture in relative mode
- Handling of focus events for the browser environment
- Touch-to-mouse event translation
- Special handling for mouse visibility and movement

Sources: [Source/Urho3D/Input/Input.cpp:69-283](), [Source/Urho3D/Input/Input.cpp:658-794]()

## Usage Examples

### Basic Input Handling

```c++
// In your class constructor or initialization
SubscribeToEvent(E_KEYDOWN, URHO3D_HANDLER(MyClass, HandleKeyDown));
SubscribeToEvent(E_MOUSEMOVE, URHO3D_HANDLER(MyClass, HandleMouseMove));

// Event handlers
void MyClass::HandleKeyDown(StringHash eventType, VariantMap& eventData)
{
    using namespace KeyDown;
    int key = eventData[P_KEY].GetInt();
    
    if (key == KEY_W)
        MoveForward();
    else if (key == KEY_S)
        MoveBackward();
}

void MyClass::HandleMouseMove(StringHash eventType, VariantMap& eventData)
{
    using namespace MouseMove;
    int dx = eventData[P_DX].GetInt();
    int dy = eventData[P_DY].GetInt();
    
    RotateCamera(dx, dy);
}
```

### Camera Control Example

```c++
// In update method for continuous input handling
void MyComponent::Update(float timeStep)
{
    Input* input = GetSubsystem<Input>();
    
    // WASD movement
    Vector3 moveDir = Vector3::ZERO;
    if (input->GetKeyDown(KEY_W))
        moveDir += Vector3::FORWARD;
    if (input->GetKeyDown(KEY_S))
        moveDir += Vector3::BACK;
    if (input->GetKeyDown(KEY_A))
        moveDir += Vector3::LEFT;
    if (input->GetKeyDown(KEY_D))
        moveDir += Vector3::RIGHT;
    
    // Apply movement
    if (moveDir.LengthSquared() > 0.0f)
        node_->Translate(moveDir.Normalized() * moveSpeed_ * timeStep);
    
    // Mouse look (when in relative mode)
    if (input->GetMouseMode() == MM_RELATIVE)
    {
        IntVector2 mouseMove = input->GetMouseMove();
        yaw_ += mouseSensitivity_ * mouseMove.x_;
        pitch_ += mouseSensitivity_ * mouseMove.y_;
        pitch_ = Clamp(pitch_, -90.0f, 90.0f);
        
        node_->SetRotation(Quaternion(pitch_, yaw_, 0.0f));
    }
}
```

Sources: [Source/Urho3D/Input/Input.h:142-491](), [Source/Urho3D/Input/InputEvents.h:10-226]()

## Conclusion

The Input subsystem provides a comprehensive and platform-independent way to handle user input in Urho3D applications. By using the event system, applications can respond to a wide range of input devices and interaction methods while maintaining clean separation between the input subsystem and application logic.

Key features:
- Support for keyboard, mouse, touch, and joystick input
- Multiple mouse interaction modes
- Screen joysticks for virtual controls
- Gesture recognition
- Seamless integration with UI system
- Platform-specific optimizations

For more complex UI interactions and component-specific input handling, see the [UI Components](#5.2) documentation.

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/48_Hello3DUI/CMakeLists.txt
- Source/Samples/48_Hello3DUI/Hello3DUI.cpp
- Source/Samples/48_Hello3DUI/Hello3DUI.h
- Source/Urho3D/Graphics/BillboardSet.cpp
- Source/Urho3D/Graphics/BillboardSet.h
- Source/Urho3D/Graphics/ParticleEmitter.cpp
- Source/Urho3D/Graphics/ParticleEmitter.h
- Source/Urho3D/Input/Input.cpp
- Source/Urho3D/Input/Input.h
- Source/Urho3D/Input/InputEvents.h
- Source/Urho3D/Scene/SceneEvents.h
- Source/Urho3D/Scene/Serializable.h
- Source/Urho3D/Scene/SplinePath.cpp
- Source/Urho3D/UI/Font.cpp
- Source/Urho3D/UI/Font.h
- Source/Urho3D/UI/ProgressBar.cpp
- Source/Urho3D/UI/ProgressBar.h
- Source/Urho3D/UI/Text.cpp
- Source/Urho3D/UI/Text.h
- Source/Urho3D/UI/Text3D.cpp
- Source/Urho3D/UI/Text3D.h
- Source/Urho3D/UI/UI.cpp
- Source/Urho3D/UI/UI.h
- Source/Urho3D/UI/UIComponent.cpp
- Source/Urho3D/UI/UIComponent.h
- Source/Urho3D/UI/UIEvents.h
- bin/Data/Scripts/48_Hello3DUI.as

</details>



The Urho3D engine provides a comprehensive and flexible user interface system. This page documents the core UI components, their relationships, and how they integrate with the Input system to create interactive user interfaces. The UI system supports both traditional 2D interfaces rendered to the screen and 3D interfaces rendered within the 3D world space. For information about the Input system that drives UI interaction, see [Input Handling](#5.1).

## UI Subsystem Architecture

The UI system is built around the `UI` subsystem class, which manages a hierarchical structure of UI elements. The subsystem provides functionality for rendering, input handling, and event processing.

```mermaid
graph TD
    subgraph "UI Subsystem"
        UI["UI"] --> Root["Root Element"]
        UI --> RootModal["Root Modal Element"]
        UI --> Cursor["Cursor"]
        UI --> LoadLayout["LoadLayout()"]
        UI --> Render["Render()"]
        UI --> GetElementAt["GetElementAt()"]
        UI --> SetFocusElement["SetFocusElement()"]
    end
    
    subgraph "UI Element Hierarchy"
        Root --> BorderImage["BorderImage"]
        Root --> Text["Text"]
        Root --> Button["Button"]
        Root --> Window["Window"]
        Root --> OtherElements["Other Elements..."]
        
        BorderImage --> Button
        Button --> CheckBox["CheckBox"]
        Window --> Controls["Window Controls"]
    end
    
    subgraph "3D UI"
        Text3D["Text3D"]
        UIComponent["UIComponent"]
        
        UIComponent --> CustomRoot["Custom Root Element"]
        UIComponent --> RenderTexture["Render To Texture"]
    end
    
    subgraph "Input System"
        Input["Input"]
        Events["InputEvents"]
        
        Input --> Events
        Events --> UI
    end
```

The UI subsystem manages two separate UI hierarchies:
- **Root Element**: Contains all standard UI elements
- **Root Modal Element**: Contains modal UI elements that receive exclusive input

Key methods of the `UI` class include:
- `LoadLayout()`: Load UI elements from XML files
- `GetElementAt()`: Find which UI element is under a screen position
- `SetFocusElement()`: Set keyboard focus to a specific element
- `SetModalElement()`: Create a modal dialog that captures all input
- `Render()`: Render all UI elements to screen or texture

Sources: [Source/Urho3D/UI/UI.h](), [Source/Urho3D/UI/UI.cpp]()

## UI Elements

Urho3D offers a variety of UI elements derived from the base `UIElement` class. These elements create a hierarchical structure where each element can contain child elements.

```mermaid
classDiagram
    Serializable <|-- UIElement
    UIElement <|-- UISelectable
    UIElement <|-- BorderImage
    UISelectable <|-- Text
    BorderImage <|-- Button
    BorderImage <|-- ProgressBar
    BorderImage <|-- Window
    Button <|-- CheckBox
    Button <|-- Slider
    Button <|-- ScrollBar
    
    class Serializable {
        +Load()
        +Save()
    }
    
    class UIElement {
        -position_: IntVector2
        -size_: IntVector2
        -children_: Vector~UIElement*~
        +SetPosition()
        +SetSize()
        +AddChild()
        +RemoveChild()
        +GetChildren()
        +SetVisible()
    }
    
    class UISelectable {
        -selected_: bool
        -hovering_: bool
        +SetSelectable()
        +IsSelected()
    }
    
    class Text {
        -text_: String
        -font_: Font*
        -fontSize_: float
        -textEffect_: TextEffect
        +SetText()
        +SetFont()
        +SetFontSize()
        +SetTextEffect()
    }
    
    class BorderImage {
        -texture_: Texture2D*
        -imageRect_: IntRect
        -border_: IntRect
        +SetTexture()
        +SetImageRect()
        +SetBorder()
    }
    
    class Button {
        -pressedOffset_: IntVector2
        -pressedChildOffset_: IntVector2
        +SetPressedOffset()
        +SetPressedChildOffset()
    }
```

### Common UI Elements

1. **UIElement**: Base class for all UI components, handling position, size, and parent-child relationships
2. **Text**: Displays formatted text with different fonts, sizes, and effects
3. **BorderImage**: Displays a texture with optional borders (useful for panels, windows)
4. **Button**: Clickable element that triggers actions
5. **CheckBox**: Button that toggles between checked/unchecked states
6. **Slider**: Allows selection of a value from a range
7. **Window**: Movable, resizable container for other UI elements
8. **ProgressBar**: Displays progress visually

Sources: [Source/Urho3D/UI/Text.h](), [Source/Urho3D/UI/Text.cpp](), [Source/Urho3D/UI/ProgressBar.h](), [Source/Urho3D/UI/ProgressBar.cpp]()

## Text Rendering

The `Text` class provides robust text rendering capabilities with support for different fonts, effects, and formatting options.

```mermaid
graph TD
    Text["Text"] --> Font["Font"]
    Text --> TextEffects["Text Effects"]
    Text --> Alignment["Alignment Options"]
    Text --> WordWrap["Word Wrapping"]
    
    TextEffects --> Shadow["Shadow Effect"]
    TextEffects --> Stroke["Stroke Effect"]
    
    Alignment --> HA["Horizontal Alignment<br>Left/Center/Right"]
    Alignment --> VA["Vertical Alignment<br>Top/Center/Bottom"]
    
    Font --> FontFace["FontFace"]
    FontFace --> Texture["Font Texture"]
    FontFace --> Glyphs["Glyph Data"]
```

Key features of the `Text` class:
- Font selection and size configuration
- Text effects (shadow, stroke)
- Horizontal and vertical alignment options
- Word wrapping
- Text selection
- Localization support

Text effects available:
| Effect Type | Description | Configuration Options |
|-------------|-------------|----------------------|
| `TE_NONE` | No effect (default) | - |
| `TE_SHADOW` | Drop shadow behind text | Shadow offset, shadow color |
| `TE_STROKE` | Outline around each character | Stroke thickness, stroke color, round stroke |

Example text element with settings:
```cpp
auto* text = new Text(context_);
text->SetFont("Fonts/Arial.ttf", 16);
text->SetText("Hello, World!");
text->SetTextEffect(TE_SHADOW);
text->SetEffectShadowOffset(IntVector2(1, 1));
text->SetEffectColor(Color(0.0f, 0.0f, 0.0f, 0.5f));
```

Sources: [Source/Urho3D/UI/Text.h:60-291](), [Source/Urho3D/UI/Text.cpp:35-800]()

## 3D UI Capabilities

Urho3D supports rendering UI elements in 3D space through two main mechanisms: `Text3D` component and `UIComponent`.

```mermaid
graph TD
    subgraph "3D UI Options"
        Text3D["Text3D"]
        UIComponent["UIComponent"]
    end
    
    Text3D --> Drawable["Drawable"]
    Text3D --> TextBehavior["Text Behavior"]
    Text3D --> FaceCam["Face Camera Modes"]
    
    UIComponent --> RUIElem["Root UI Element"]
    UIComponent --> Texture["Texture2D"]
    UIComponent --> Material["Material"]
    UIComponent --> StaticModel["Static Model"]
    
    FaceCam --> FC_NONE["FC_NONE<br>No rotation"]
    FaceCam --> FC_ROTATE_XYZ["FC_ROTATE_XYZ<br>Face camera in all axes"]
    FaceCam --> FC_ROTATE_Y["FC_ROTATE_Y<br>Y-axis rotation only"]
    FaceCam --> FC_LOOKAT_XYZ["FC_LOOKAT_XYZ<br>Look at camera position"]
    
    TextBehavior --> FixedSize["Fixed Screen Size"]
    TextBehavior --> WorldSpace["World Space Size"]
```

### Text3D Component

The `Text3D` component renders text directly in 3D space, acting as a billboarded text element attached to a scene node.

Key features:
- Inherits text capabilities from `Text` class
- Can be configured to face the camera using various modes
- Supports fixed screen size mode (size doesn't change with distance)
- Uses billboard geometry for efficient rendering
- Supports the same text effects as the 2D Text element

Example usage:
```cpp
// Create a scene node for the 3D text
Node* textNode = scene_->CreateChild("TextNode");
textNode->SetPosition(Vector3(0, 2, 0));

// Create and configure the Text3D component
auto* text3D = textNode->CreateComponent<Text3D>();
text3D->SetText("3D Text Example");
text3D->SetFont("Fonts/BlueHighway.ttf", 24);
text3D->SetColor(Color::WHITE);
text3D->SetFaceCameraMode(FC_ROTATE_XYZ);
text3D->SetAlignment(HA_CENTER, VA_CENTER);
```

### UIComponent

The `UIComponent` renders an entire UI hierarchy to a texture that can be applied to 3D geometry, allowing for complex interfaces on 3D objects.

Key features:
- Creates and manages a root UI element that can contain any UI elements
- Renders the UI to a texture automatically
- Provides input mapping between screen coordinates and the 3D UI
- Allows for interactive UI elements on 3D surfaces

Example usage:
```cpp
// Create a scene node with a model to display the UI
Node* node = scene_->CreateChild("UI3DNode");
node->SetPosition(Vector3(0, 1, 5));
auto* model = node->CreateComponent<StaticModel>();
model->SetModel(cache->GetResource<Model>("Models/Plane.mdl"));

// Create the UI component 
auto* uiComponent = node->CreateComponent<UIComponent>();
auto* rootElement = uiComponent->GetRoot();

// Add UI elements to the root element
auto* button = rootElement->CreateChild<Button>();
button->SetStyleAuto();
button->SetPosition(100, 100);
button->SetSize(200, 50);

auto* buttonText = button->CreateChild<Text>();
buttonText->SetAlignment(HA_CENTER, VA_CENTER);
buttonText->SetText("3D Button");
buttonText->SetStyleAuto();
```

Sources: [Source/Urho3D/UI/Text3D.h:17-289](), [Source/Urho3D/UI/Text3D.cpp:32-748](), [Source/Urho3D/UI/UIComponent.h:21-67](), [Source/Urho3D/UI/UIComponent.cpp:34-519]()

## UI Event System

The UI system uses Urho3D's event system to handle user interactions. These events are triggered by user actions and propagated to UI elements.

```mermaid
sequenceDiagram
    participant Input as Input System
    participant UI as UI Subsystem
    participant Element as UI Element
    participant App as Application Code
    
    Input->>Input: Process raw input
    Input->>UI: Send input events (E_MOUSEBUTTON*, E_KEY*)
    UI->>UI: Determine target element
    UI->>Element: Dispatch UI-specific events
    Element->>App: Send element events (E_CLICK, etc)
    
    Note over UI,Element: Event bubbling through hierarchy
```

### Common UI Events

The UI system defines a comprehensive set of events in `UIEvents.h`:

| Event Type | Description | Key Parameters |
|------------|-------------|----------------|
| `E_CLICK` | Element clicked | Element, Button, X, Y |
| `E_DOUBLECLICK` | Element double-clicked | Element, Button, X, Y |
| `E_DRAGBEGIN` | Drag operation started | Element, X, Y, Button |
| `E_DRAGMOVE` | Element dragged | Element, X, Y, DX, DY |
| `E_DRAGEND` | Drag operation ended | Element, X, Y |
| `E_HOVERBEGIN` | Mouse entered element | Element |
| `E_HOVEREND` | Mouse left element | Element |
| `E_FOCUSED` | Element gained focus | Element |
| `E_DEFOCUSED` | Element lost focus | Element |
| `E_LAYOUTUPDATED` | Element layout changed | Element |
| `E_NAMECHANGED` | Element name changed | Element |
| `E_RESIZED` | Element resized | Element, Width, Height |
| `E_VISIBLECHANGED` | Element visibility changed | Element, Visible |

### Event Handling Example

```cpp
// Subscribe to button click event
SubscribeToEvent(button, E_CLICK, URHO3D_HANDLER(MyClass, HandleButtonClick));

// Event handler method
void MyClass::HandleButtonClick(StringHash eventType, VariantMap& eventData)
{
    using namespace Click;
    
    UIElement* clickedElement = static_cast<UIElement*>(eventData[P_ELEMENT].GetPtr());
    int mouseButton = eventData[P_BUTTON].GetInt();
    int x = eventData[P_X].GetInt();
    int y = eventData[P_Y].GetInt();
    
    URHO3D_LOGINFO("Button clicked at: " + String(x) + ", " + String(y));
}
```

Sources: [Source/Urho3D/UI/UIEvents.h:12-288](), [Source/Urho3D/Input/InputEvents.h:13-224]()

## UI and Input Integration

The UI system integrates with the Input subsystem to process user interactions. This relationship is crucial for handling mouse, keyboard, and touch inputs.

```mermaid
graph TD
    subgraph "Input System"
        InputSys["Input Subsystem"]
        Mouse["Mouse Input"]
        Keyboard["Keyboard Input"]
        Touch["Touch Input"]
        
        Mouse --> InputSys
        Keyboard --> InputSys
        Touch --> InputSys
    end
    
    subgraph "UI System"
        UISys["UI Subsystem"]
        ElementHit["GetElementAt()"]
        Focus["SetFocusElement()"]
        Modal["SetModalElement()"]
        
        UISys --> ElementHit
        UISys --> Focus
        UISys --> Modal
    end
    
    subgraph "Event Flow"
        MouseButtonUp["E_MOUSEBUTTONUP"]
        MouseButtonDown["E_MOUSEBUTTONDOWN"]
        MouseMove["E_MOUSEMOVE"]
        KeyDown["E_KEYDOWN"]
        KeyUp["E_KEYUP"]
        
        Click["E_CLICK"]
        DoubleClick["E_DOUBLECLICK"]
        Focused["E_FOCUSED"]
    end
    
    InputSys --> MouseButtonDown
    InputSys --> MouseButtonUp
    InputSys --> MouseMove
    InputSys --> KeyDown
    InputSys --> KeyUp
    
    MouseButtonDown --> UISys
    MouseButtonUp --> UISys
    MouseMove --> UISys
    KeyDown --> UISys
    KeyUp --> UISys
    
    UISys --> Click
    UISys --> DoubleClick
    UISys --> Focused
```

### Input Processing Flow

1. Input subsystem collects and processes raw input events
2. UI subsystem receives these events via event subscription
3. UI determines which element is under the cursor using `GetElementAt()`
4. UI dispatches appropriate events to the target element
5. Element processes the event and may trigger additional element-specific events
6. Application code receives element events via event subscription

### Key Input-Related Methods

| Method | Purpose | Class |
|--------|---------|-------|
| `GetElementAt(position)` | Find element under cursor | UI |
| `SetFocusElement(element)` | Set keyboard focus | UI |
| `SetModalElement(element, enable)` | Create modal dialog | UI |
| `ConvertSystemToUI(position)` | Convert screen to UI coordinates | UI |
| `SetMouseVisible(visible)` | Show/hide system cursor | Input |
| `SetMouseMode(mode)` | Control mouse behavior | Input |
| `GetKeyDown(key)` | Check if key is pressed | Input |
| `GetMouseButtonDown(button)` | Check if mouse button is down | Input |

Sources: [Source/Urho3D/UI/UI.cpp:118-169](), [Source/Urho3D/Input/Input.cpp:337-540]()

## Working with UI Layouts

Urho3D supports defining UI layouts in XML files, making it easier to create complex user interfaces.

```mermaid
graph LR
    XMLFile["XML Layout File"] --> LoadLayout["UI::LoadLayout()"]
    LoadLayout --> UIRoot["UI Root<br>UIElement"]
    StyleFile["XML Style File"] --> LoadLayout
    
    subgraph "Layout Loading Process"
        Parse["Parse XML"]
        Create["Create Elements"]
        Configure["Configure Attributes"]
        
        Parse --> Create --> Configure
    end
    
    LoadLayout --- Parse
```

### Example XML Layout

```xml
<element>
    <window style="Window">
        <text style="WindowTitle" text="Window Title" />
        <button name="Button1" position="20,50" size="100,30">
            <text text="Click Me" alignment="Center" />
        </button>
        <linedit name="LineEdit1" position="20,100" size="200,30" />
    </window>
</element>
```

### Loading and Using a Layout

```cpp
auto* cache = GetSubsystem<ResourceCache>();
auto* ui = GetSubsystem<UI>();

// Load both layout and style XML files
auto* layoutFile = cache->GetResource<XMLFile>("UI/MyLayout.xml");
auto* styleFile = cache->GetResource<XMLFile>("UI/DefaultStyle.xml");

// Load the layout, applying the style
SharedPtr<UIElement> layout = ui->LoadLayout(layoutFile, styleFile);

// Add to the UI root
ui->GetRoot()->AddChild(layout);

// Access specific elements by name
Button* button = layout->GetChildDynamicCast<Button>("Button1", true);
if (button)
    SubscribeToEvent(button, E_CLICK, URHO3D_HANDLER(MyClass, HandleButtonClick));
```

Sources: [Source/Urho3D/UI/UI.cpp:553-603]()

## Best Practices

### UI Performance Optimization

1. **Minimize UI Hierarchy Depth**: Keep your UI hierarchy as shallow as possible
2. **Limit Dynamic Changes**: Changing UI element properties triggers layout updates
3. **Use Texture Atlases**: Combine UI textures into atlases to reduce draw calls
4. **Optimize Text Rendering**: Text rendering is relatively expensive
   - Cache static text
   - Limit the number of different fonts and sizes
   - Be cautious with text effects

### UI Scaling and Resolution Independence

For resolution-independent UI:

```cpp
// Scale the UI to desired logical resolution (e.g., 1280×720)
auto* ui = GetSubsystem<UI>();
auto* graphics = GetSubsystem<Graphics>();

// Option 1: Scale to specific width
ui->SetWidth(1280.0f);

// Option 2: Set scale factor directly
float scale = (float)graphics->GetWidth() / 1280.0f;
ui->SetScale(scale);

// Option 3: Use custom size
ui->SetCustomSize(IntVector2(1280, 720));
```

Sources: [Source/Urho3D/UI/UI.cpp:719-746]()

## Conclusion

Urho3D's UI system provides a flexible and feature-rich framework for creating both 2D and 3D user interfaces. By leveraging the hierarchical structure, event system, and 3D capabilities, you can create interactive and visually appealing interfaces for your applications. The integration with the Input system ensures responsive and intuitive user interaction.

The UI system is designed to be both powerful and efficient, allowing for complex interfaces while maintaining good performance. Understanding the key components and their relationships will help you make the most of Urho3D's UI capabilities.

---

# Page: Scripting System

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- Docs/AngelScriptAPI.h
- Docs/CMakeLists.txt
- Docs/Doxyfile.in
- Docs/ScriptAPI.dox
- Source/Tools/BindingGenerator/Doxyfile.in
- Source/Urho3D/.soversion
- Source/Urho3D/AngelScript/Generated_Classes.cpp
- Source/Urho3D/AngelScript/Generated_DefaultConstructors.cpp
- Source/Urho3D/AngelScript/Generated_GlobalVariables.cpp
- Source/Urho3D/AngelScript/Generated_Includes.h
- Source/Urho3D/AngelScript/Generated_Members.h
- Source/Urho3D/AngelScript/Generated_ObjectTypes.cpp
- Source/Urho3D/Base/PrimitiveTypes.cpp
- Source/Urho3D/Base/PrimitiveTypes.h
- Source/Urho3D/Graphics/CustomGeometry.cpp
- Source/Urho3D/Graphics/CustomGeometry.h
- Source/Urho3D/Graphics/Drawable.cpp
- Source/Urho3D/Graphics/Drawable.h
- Source/Urho3D/Graphics/Geometry.cpp
- Source/Urho3D/Graphics/Geometry.h
- Source/Urho3D/Graphics/StaticModel.cpp
- Source/Urho3D/Graphics/StaticModel.h
- Source/Urho3D/Graphics/StaticModelGroup.cpp
- Source/Urho3D/Graphics/StaticModelGroup.h
- Source/Urho3D/Graphics/TerrainPatch.cpp
- Source/Urho3D/Graphics/TerrainPatch.h
- Source/Urho3D/UI/MessageBox.cpp
- Source/Urho3D/UI/MessageBox.h

</details>



The Urho3D Scripting System provides a way to write game logic and extend engine functionality using scripting languages rather than C++. This enables faster development cycles, runtime modifications, and makes the engine more accessible to users with limited C++ experience. Urho3D supports two scripting languages: AngelScript and Lua.

## Architecture Overview

The scripting system consists of two main subsystems: Script (for AngelScript) and LuaScript (for Lua). Both subsystems provide similar functionality but with separate implementations tailored to their respective language features and conventions.

Title: Scripting System Architecture

```mermaid
graph TD
    subgraph "Core Engine"
        Engine["Engine"]
        EventSystem["Event System"]
        Resource["Resource System"]
    end
    
    subgraph "Scripting Subsystems"
        Script["Script Subsystem"]
        LuaScript["LuaScript Subsystem"]
    end
    
    subgraph "Script Engines"
        AngelScriptEngine["AngelScript Engine"]
        LuaEngine["Lua Engine"]
    end
    
    subgraph "API Bindings"
        ASBindings["AngelScript Bindings"]
        LuaBindings["Lua Bindings"]
    end
    
    subgraph "Script Components"
        ScriptInstance["ScriptInstance\nComponent"]
        LuaScriptComponent["LuaScript\nComponent"]
    end
    
    subgraph "Script Resources"
        ScriptFile["ScriptFile\nResource"]
        LuaFile["LuaFile\nResource"]
    end
    
    Engine --> Script
    Engine --> LuaScript
    
    Script --> AngelScriptEngine
    Script --> ASBindings
    Script --> ScriptFile
    Script --> ScriptInstance
    
    LuaScript --> LuaEngine
    LuaScript --> LuaBindings
    LuaScript --> LuaFile
    LuaScript --> LuaScriptComponent
    
    ScriptInstance -- "Events" --> EventSystem
    LuaScriptComponent -- "Events" --> EventSystem
    
    Resource --> ScriptFile
    Resource --> LuaFile
```

Sources:
- The Scripting System Architecture diagram from the context
- [Source/Urho3D/AngelScript/Generated_Members.h]()/[Source/Urho3D/AngelScript/Generated_Classes.cpp]()

## Core Scripting Features

Both AngelScript and Lua implementations provide the following key features:

1. **Engine API Bindings**: Most of Urho3D's classes, methods, and properties are exposed to scripts
2. **Event Subscription**: Scripts can subscribe to and send events using the event system
3. **Script Components**: Components that can be added to scene nodes to execute script code
4. **Resource Management**: Script files are loaded and cached as resources
5. **Hot Reloading**: Changes to script files can be detected and reloaded at runtime

## AngelScript Integration

AngelScript is a statically-typed scripting language with C++-like syntax. It's tightly integrated with Urho3D and provides access to most of the engine's functionality.

Title: AngelScript Binding System

```mermaid
graph TD
    subgraph "Generated Binding Files"
        GenClasses["Generated_Classes.cpp"]
        GenMembers["Generated_Members.h"]
        GenGlobals["Generated_GlobalVariables.cpp"]
        GenTypes["Generated_ObjectTypes.cpp"]
        GenConstructors["Generated_DefaultConstructors.cpp"]
    end
    
    subgraph "Registration Functions"
        RegisterClasses["Register_X Functions"]
        RegisterMembers["RegisterMembers_X Functions"]
        RegisterGlobals["RegisterGlobalProperty/Function"]
        RegisterTypes["RegisterObjectType"]
        RegisterConstructors["RegisterObjectBehaviour"]
    end
    
    subgraph "AngelScript Engine"
        ASEngine["asIScriptEngine"]
    end
    
    ScriptAPI["ScriptAPI.dox\n(Documentation)"]
    Manual["Manual.h\n(Manual Bindings)"]
    
    GenClasses --> RegisterClasses
    GenMembers --> RegisterMembers
    GenGlobals --> RegisterGlobals
    GenTypes --> RegisterTypes
    GenConstructors --> RegisterConstructors
    
    RegisterClasses --> ASEngine
    RegisterMembers --> ASEngine
    RegisterGlobals --> ASEngine
    RegisterTypes --> ASEngine
    RegisterConstructors --> ASEngine
    
    Manual --> ASEngine
    ScriptAPI -- "Documents" --> ASEngine
```

Sources:
- [Source/Urho3D/AngelScript/Generated_Classes.cpp]()/[Source/Urho3D/AngelScript/Generated_Members.h]()
- [Source/Urho3D/AngelScript/Generated_GlobalVariables.cpp]()/[Source/Urho3D/AngelScript/Generated_ObjectTypes.cpp]()
- [Docs/AngelScriptAPI.h]()/[Docs/ScriptAPI.dox]()

### AngelScript API Bindings

The engine's API is exposed to AngelScript through automatically generated binding code. This includes:

- Classes and structs (`Generated_Classes.cpp`, `Generated_ObjectTypes.cpp`)
- Member functions and properties (`Generated_Members.h`)
- Global variables and functions (`Generated_GlobalVariables.cpp`)
- Default constructors (`Generated_DefaultConstructors.cpp`)

The bindings are comprehensive, providing access to most of Urho3D's functionality, including:

- Scene management
- Graphics and rendering
- Input handling
- Physics
- Audio
- Networking
- Resource loading
- UI system

### ScriptInstance Component

The `ScriptInstance` component enables attaching AngelScript code to scene nodes. The component can:

1. Load and execute script objects
2. Pass method calls to script objects
3. Handle events and forward them to script event handlers
4. Allow access to script object variables from C++

## Lua Integration

Lua is a dynamically-typed scripting language known for its simplicity and embeddability. The Urho3D Lua integration provides similar functionality to the AngelScript integration but with syntax and conventions appropriate for Lua.

### Lua API Bindings

The Lua API bindings are generated using a combination of tolua++ (a tool that generates Lua bindings from C++ headers) and package definition files (`.pkg`). The bindings expose the Urho3D API to Lua, allowing scripts to access engine functionality.

### LuaScript Component

The `LuaScript` component enables attaching Lua code to scene nodes, providing similar functionality to the `ScriptInstance` component but for Lua scripts.

## Event System Integration

A key feature of the scripting system is its tight integration with Urho3D's event system. Scripts can both subscribe to events and send events, enabling communication between different parts of the application.

Title: Script Event Handling

```mermaid
graph TD
    subgraph "Engine Core"
        EventSender["Event Sender (Any Object)"]
        EventSystem["Event System"]
    end
    
    subgraph "AngelScript"
        ASComponent["ScriptInstance Component"]
        ASEventHandler["AngelScript Event Handler"]
        ASFunction["AngelScript Function"]
    end
    
    subgraph "Lua"
        LuaComponent["LuaScript Component"]
        LuaEventHandler["Lua Event Handler"]
        LuaFunction["Lua Function"]
    end
    
    EventSender --> |"SendEvent()"| EventSystem
    
    ASComponent --> |"SubscribeToEvent()"| EventSystem
    EventSystem --> |"Event Data"| ASEventHandler
    ASEventHandler --> ASFunction
    
    LuaComponent --> |"SubscribeToEvent()"| EventSystem
    EventSystem --> |"Event Data"| LuaEventHandler
    LuaEventHandler --> LuaFunction
```

Sources:
- [Docs/ScriptAPI.dox:6-968]()

### Available Events

Urho3D provides a wide range of events that scripts can subscribe to, including:

- Engine lifecycle events (BeginFrame, Update, PostUpdate)
- Input events (KeyDown, MouseMove, etc.)
- Physics events (PhysicsCollision, etc.)
- UI events (Click, TextChanged, etc.)
- Network events (ClientConnected, NetworkMessage, etc.)
- Resource events (ResourceLoaded, etc.)
- Scene events (NodeAdded, ComponentAdded, etc.)

A comprehensive list of available events is documented in `ScriptAPI.dox`.

### Event Subscription in Scripts

Both AngelScript and Lua scripts can subscribe to events using the following pattern:

**AngelScript:**
```
SubscribeToEvent("EventName", "HandleEvent");

void HandleEvent(StringHash eventType, VariantMap& eventData)
{
    // Handle the event
}
```

**Lua:**
```
self:SubscribeToEvent("EventName", "HandleEvent")

function HandleEvent(eventType, eventData)
    -- Handle the event
end
```

## API Bindings Generation

The API bindings for both scripting languages are largely generated automatically to ensure consistency with the C++ API and to reduce manual maintenance.

### AngelScript Binding Generation

AngelScript bindings are generated through:

1. **Automatic generation**: A binding generator tool processes the C++ headers and generates binding code
2. **Manual additions**: Complex cases that can't be automatically bound are handled manually
3. **Registration functions**: The generated code includes functions to register classes, methods, and properties with the AngelScript engine

The generated files include:
- `Generated_Classes.cpp`: Class registration
- `Generated_Members.h`: Member registration
- `Generated_GlobalVariables.cpp`: Global variable registration
- `Generated_ObjectTypes.cpp`: Object type registration
- `Generated_DefaultConstructors.cpp`: Default constructor registration

Sources:
- [Source/Urho3D/AngelScript/Generated_Classes.cpp:1-13]()
- [Source/Urho3D/AngelScript/Generated_Members.h:1-9]()
- [Source/Urho3D/AngelScript/Generated_GlobalVariables.cpp:1-11]()
- [Source/Urho3D/AngelScript/Generated_ObjectTypes.cpp:1-9]()
- [Source/Urho3D/AngelScript/Generated_DefaultConstructors.cpp:1-9]()

### Lua Binding Generation

Lua bindings are generated using tolua++, which processes package definition files (`.pkg`) that specify which C++ classes and functions to expose to Lua.

## Working with Scripts

### Creating a Script Component

To add script functionality to a node:

1. Create a `ScriptInstance` or `LuaScript` component
2. Set the script file to execute
3. (Optional) Set script attributes

Example (C++):
```cpp
Node* node = scene->CreateChild("ScriptNode");
auto* scriptInstance = node->CreateComponent<ScriptInstance>();
scriptInstance->CreateObject("MyScript");
```

### Script Event Handling

Scripts can subscribe to events from various event senders, including:

- Global events (SubscribeToEvent)
- Node events (SubscribeToNodeEvent)
- Component events (SubscribeToComponentEvent)

The event handler receives the event type and a map of event data parameters specific to the event.

## Script Resources

Both AngelScript and Lua scripts are loaded as resources through the resource cache system.

| Resource Type | Description |
|---------------|-------------|
| ScriptFile    | AngelScript file resource |
| LuaFile       | Lua file resource |

These resources are loaded, cached, and managed like other engine resources, allowing for:
- Hot reloading when files change
- Automatic dependency tracking
- Resource optimization through the resource cache

## Debugging Support

Urho3D provides debugging support for scripts:

- AngelScript integrates with the AngelScript debugger
- Lua scripts can be debugged using standard Lua debugging tools

## Conclusion

The Urho3D Scripting System offers a powerful way to extend the engine with AngelScript or Lua code. Through comprehensive API bindings, tight integration with the event system, and script components, developers can write game logic and engine extensions without modifying the C++ codebase.

Whether you prefer the statically-typed, C++-like syntax of AngelScript or the dynamic, lightweight nature of Lua, Urho3D provides the tools and infrastructure to make scripting a core part of your development workflow.

Sources:
- [Source/Urho3D/AngelScript/Generated_Classes.cpp]()
- [Source/Urho3D/AngelScript/Generated_Members.h]()
- [Source/Urho3D/AngelScript/Generated_GlobalVariables.cpp]()
- [Docs/AngelScriptAPI.h]()
- [Docs/ScriptAPI.dox]()

---

# Page: AngelScript Integration

# AngelScript Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- Docs/AngelScriptAPI.h
- Docs/CMakeLists.txt
- Docs/Doxyfile.in
- Docs/ScriptAPI.dox
- Source/Tools/BindingGenerator/Doxyfile.in
- Source/Urho3D/.soversion
- Source/Urho3D/AngelScript/Generated_Classes.cpp
- Source/Urho3D/AngelScript/Generated_DefaultConstructors.cpp
- Source/Urho3D/AngelScript/Generated_GlobalVariables.cpp
- Source/Urho3D/AngelScript/Generated_Includes.h
- Source/Urho3D/AngelScript/Generated_Members.h
- Source/Urho3D/AngelScript/Generated_ObjectTypes.cpp
- Source/Urho3D/Base/PrimitiveTypes.cpp
- Source/Urho3D/Base/PrimitiveTypes.h
- Source/Urho3D/Graphics/CustomGeometry.cpp
- Source/Urho3D/Graphics/CustomGeometry.h
- Source/Urho3D/Graphics/Drawable.cpp
- Source/Urho3D/Graphics/Drawable.h
- Source/Urho3D/Graphics/Geometry.cpp
- Source/Urho3D/Graphics/Geometry.h
- Source/Urho3D/Graphics/StaticModel.cpp
- Source/Urho3D/Graphics/StaticModel.h
- Source/Urho3D/Graphics/StaticModelGroup.cpp
- Source/Urho3D/Graphics/StaticModelGroup.h
- Source/Urho3D/Graphics/TerrainPatch.cpp
- Source/Urho3D/Graphics/TerrainPatch.h
- Source/Urho3D/UI/MessageBox.cpp
- Source/Urho3D/UI/MessageBox.h

</details>



This document describes how Urho3D integrates with AngelScript, providing an overview of the scripting architecture, binding mechanism, and usage patterns. For information about Lua scripting, see [Lua Integration](#6.2).

## Introduction

AngelScript is a statically-typed scripting language designed to integrate tightly with C++. Urho3D uses AngelScript as one of its primary scripting languages, allowing developers to create game logic without recompiling the engine. The integration provides access to most engine systems and components, event handling capabilities, and performance optimizations.

Urho3D's AngelScript integration is implemented through a combination of:
- Manual API bindings for core functionality
- Auto-generated bindings for most classes and methods
- Script execution and compilation management
- IDE integration support

Sources: `Source/Urho3D/AngelScript/Generated_Classes.cpp`, `Source/Urho3D/AngelScript/Generated_Members.h`

## Integration Architecture

The AngelScript integration follows a layered architecture that progressively builds from low-level bindings to high-level script functionality.

```mermaid
flowchart TD
    subgraph "Urho3D Engine"
        Core["Core Engine Systems"]
        Graphics["Graphics System"]
        Scene["Scene System"]
        UI["UI System"]
        Other["Other Systems"]
    end

    subgraph "AngelScript Integration Layer"
        Script["Script Subsystem"]
        Bindings["API Bindings"]
        ScriptFile["ScriptFile Resource"]
        ScriptInstance["ScriptInstance Component"]
    end

    subgraph "Generated Code"
        GenClasses["Generated_Classes.cpp"]
        GenMembers["Generated_Members.h"]
        GenGlobals["Generated_GlobalVariables.cpp"]
        GenIncludes["Generated_Includes.h"]
    end

    subgraph "User Scripts"
        UserScripts["AngelScript Files (.as)"]
        CompiledScripts["Compiled Script Files (.asc)"]
    end

    Core --> Bindings
    Graphics --> Bindings
    Scene --> Bindings
    UI --> Bindings
    Other --> Bindings
    
    Bindings --> GenClasses
    Bindings --> GenMembers
    Bindings --> GenGlobals
    GenIncludes --> Bindings
    
    Script --> Bindings
    Script --> ScriptFile
    Script --> ScriptInstance
    
    UserScripts --> Script
    Script --> CompiledScripts
```

The AngelScript integration is primarily managed by the `Script` subsystem, which:
- Initializes the AngelScript engine
- Registers the Urho3D API to AngelScript
- Loads and compiles script files
- Manages script execution

Sources: `Source/Urho3D/AngelScript/Generated_Includes.h`, `Source/Urho3D/AngelScript/Generated_Classes.cpp`

## API Binding Mechanism

Urho3D uses a combination of manual and auto-generated bindings to expose engine functionality to AngelScript. This approach allows for optimized bindings for complex cases while automating most of the routine binding work.

```mermaid
flowchart TD
    subgraph "Binding Process"
        API["Urho3D C++ API"]
        BindGen["Binding Generator Tool"]
        GenHeaders["Generated Headers"]
        GenImpl["Generated Implementation"]
        Manual["Manual Bindings"]
        Register["Registration to AngelScript"]
    end
    
    API --> BindGen
    BindGen --> GenHeaders["Generated_Members.h\nGenerated_Includes.h"]
    BindGen --> GenImpl["Generated_Classes.cpp\nGenerated_GlobalVariables.cpp"]
    
    GenHeaders --> Register
    GenImpl --> Register
    Manual --> Register
    
    Register --> AS["AngelScript Engine"]
```

### Registration Types

AngelScript requires registration of various language elements:

| Element Type | Registration Method | Source File |
|--------------|---------------------|-------------|
| Class Types | `RegisterObjectType()` | Generated_ObjectTypes.cpp |
| Constructors | `RegisterObjectBehaviour()` | Generated_Classes.cpp |
| Methods | `RegisterObjectMethod()` | Generated_Members.h |
| Properties | `RegisterObjectProperty()` | Generated_Members.h |
| Global Variables | `RegisterGlobalProperty()` | Generated_GlobalVariables.cpp |
| Global Functions | `RegisterGlobalFunction()` | Various files |

### Example Registration

Here's a simplified view of how a Urho3D class is registered with AngelScript:

1. First, the object type is registered:
```cpp
engine->RegisterObjectType("StaticModel", 0, asOBJ_REF);
```

2. Then constructors and destructors:
```cpp
engine->RegisterObjectBehaviour("StaticModel", asBEHAVE_FACTORY, "StaticModel@ f()", asFUNCTION(StaticModel_Factory), asCALL_CDECL);
engine->RegisterObjectBehaviour("StaticModel", asBEHAVE_RELEASE, "void f()", asMETHOD(StaticModel, ReleaseRef), asCALL_THISCALL);
```

3. Methods are registered:
```cpp
engine->RegisterObjectMethod("StaticModel", "void SetModel(Model@+)", asMETHOD(StaticModel, SetModel), asCALL_THISCALL);
```

4. Properties are registered:
```cpp
engine->RegisterObjectProperty("StaticModel", "bool castShadows", offsetof(StaticModel, castShadows_));
```

Sources: `Source/Urho3D/AngelScript/Generated_Classes.cpp:29-538`, `Source/Urho3D/AngelScript/Generated_Members.h:14-145`

## Script Implementation Components

Urho3D provides several key components for working with AngelScript:

### Script Subsystem

The `Script` subsystem initializes the AngelScript engine and provides methods for:
- Loading and executing script files
- Creating script objects
- Handling script errors
- Managing the script execution environment

### ScriptFile Resource

The `ScriptFile` resource type represents an AngelScript file that can be:
- Loaded from disk
- Executed directly
- Compiled to bytecode (.asc files) for faster loading
- Used as a source for component methods

### ScriptInstance Component

The `ScriptInstance` component allows attaching script behaviors to scene nodes:
- Can be added to any node in the scene
- Loads methods from a ScriptFile
- Automatically calls script event handlers
- Exposes script attributes to the editor

```mermaid
classDiagram
    class Script {
        +Execute(const String& scriptCode): bool
        +ExecuteFile(ScriptFile* file): bool
        +CreateObject(ScriptFile* file, const String& className): ScriptObject*
        +RegisterObject(Context*)
        +SetDefaultScriptFile(ScriptFile*)
        +SetDefaultScene(Scene*)
    }
    
    class ScriptFile {
        +Load(const String& source): bool
        +Execute(const String& functionName): bool
        +GetFunction(const String& declaration): asIScriptFunction*
        +GetClass(const String& className): asITypeInfo*
        +SaveByteCode(Serializer& dest): bool
        +LoadByteCode(Deserializer& source): bool
    }
    
    class ScriptInstance {
        +CreateObject(ScriptFile*, const String& className): bool
        +SetScriptFile(ScriptFile*)
        +SetClassName(const String& className)
        +Execute(const String& methodName): bool
        +DelayedStart()
        +SetEventHandler(const String& eventName, const String& handlerName)
    }
    
    Script --> ScriptFile : Creates/Manages
    ScriptFile <-- ScriptInstance : Uses
    ScriptInstance --> "Node" : Attached to
```

Sources: `Docs/AngelScriptAPI.h:140-198`

## Event System Integration

AngelScript scripts can interact with Urho3D's event system, allowing scripts to:
- Subscribe to engine events
- Send events
- Define custom event handlers

```mermaid
sequenceDiagram
    participant Script as AngelScript
    participant ScriptInstance
    participant EventSystem as Event System
    participant Engine as Engine Subsystems
    
    Engine->>EventSystem: SendEvent("Update", eventData)
    EventSystem->>ScriptInstance: OnEvent("Update", eventData)
    ScriptInstance->>Script: Call "void Update(float timeStep)"
    Script->>ScriptInstance: Subscribe("MouseButtonDown", "HandleMouseClick")
    ScriptInstance->>EventSystem: SubscribeToEvent("MouseButtonDown", ...)
    Engine->>EventSystem: SendEvent("MouseButtonDown", eventData)
    EventSystem->>ScriptInstance: OnEvent("MouseButtonDown", eventData)
    ScriptInstance->>Script: Call "void HandleMouseClick()"
    Script->>EventSystem: SendEvent("MyCustomEvent", customData)
    EventSystem->>Engine: Forward to subscribers
```

### Available Engine Events

Urho3D provides a comprehensive set of events that scripts can subscribe to. These events are organized by category:

| Category | Example Events | Description |
|----------|----------------|-------------|
| Core | BeginFrame, Update, PostUpdate | Main update loop events |
| Input | KeyDown, MouseButtonDown, TouchBegin | Input device events |
| UI | Click, TextChanged, ItemSelected | User interface events |
| Graphics | ScreenMode, BeginRendering | Graphics subsystem events |
| Scene | NodeAdded, ComponentAdded | Scene hierarchy events |
| Network | ServerConnected, ClientConnected | Network communication events |
| Physics | PhysicsCollision, PhysicsPreStep | Physics simulation events |
| Audio | SoundFinished | Audio playback events |

Sources: `Docs/ScriptAPI.dox:6-971`

## Using AngelScript in Urho3D

### Basic Script Structure

A typical AngelScript file in Urho3D follows this structure:

```angelscript
// Function executed when script component is created
void Start()
{
    // Setup is performed here
    SubscribeToEvent("Update", "HandleUpdate");
}

// Custom event handler
void HandleUpdate(float timeStep)
{
    // Called every frame
    Node@ node = self.node;
    node.Rotate(Quaternion(0, 1, 0, timeStep));
}

// Optional delayed initialization
void DelayedStart()
{
    // Called after all components have had their Start() method called
}

// Called when script component is being destroyed
void Stop()
{
    // Cleanup
}
```

### Script Component Attributes

Scripts can define attributes that will appear in the editor and can be saved with the scene:

```angelscript
// Declare an editable attribute
[Attribute("My Script Parameter", "Description", "Category", AttributeMode::AM_EDIT)]
float myParameter = 1.0f;
```

### API Reference and IDE Integration

Urho3D provides AngelScript API header files for IDE integration, enabling code completion and documentation in supported editors.

The `AngelScriptAPI.h` file contains declarations of all classes, methods, and properties available to AngelScript.

Sources: `Docs/AngelScriptAPI.h`

## Performance Considerations

### Compiled Scripts

AngelScript scripts can be compiled to bytecode (.asc files) for faster loading:

```mermaid
flowchart LR
    ASFile[".as Script File"] --> Compile["Script::Compile()"]
    Compile --> ASCFile[".asc Bytecode File"]
    ASCFile --> Load["Script::LoadByteCode()"]
    Load --> Execution["Execution"]
    
    ASFile --> DirectExec["Script::Execute()"] 
    DirectExec --> Execution
```

### Script Performance Tips

1. **Use compiled scripts (.asc)** when loading the same scripts frequently
2. **Minimize event subscriptions** to reduce overhead
3. **Consider C++ for performance-critical code**
4. **Use the appropriate collection types** (Array, Dictionary) based on access patterns
5. **Limit script execution in Update()** handlers for performance-sensitive applications

Sources: `.gitignore:40`

## Debugging and Troubleshooting

Urho3D provides several mechanisms for debugging AngelScript code:

1. **Script errors** are reported through the engine logging system
2. **Runtime errors** provide call stack information when available
3. **The Log subsystem** can be used to output debug information from scripts
4. **Exception handling** is available through the try/catch mechanism

## Conclusion

AngelScript integration in Urho3D provides a powerful way to extend engine functionality without C++ compilation. The comprehensive binding system gives scripts access to nearly all engine features, while the component-based architecture allows for clean organization of game logic.

The combination of static typing, familiar C++-like syntax, and extensive API access makes AngelScript an excellent choice for gameplay programming in Urho3D.

---

# Page: Lua Integration

# Lua Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/AngelScriptAPI.h
- Docs/ScriptAPI.dox
- Source/Samples/99_Benchmark/Benchmark03_MoleculeLogic.h
- Source/Samples/99_Benchmark/FpsCounter.h
- Source/Tools/AssetImporter/AssetImporter.cpp
- Source/Tools/OgreImporter/OgreImporter.cpp
- Source/Tools/OgreImporter/OgreImporterUtils.h
- Source/Tools/PackageTool/PackageTool.cpp
- Source/Tools/RampGenerator/RampGenerator.cpp
- Source/Tools/ScriptCompiler/ScriptCompiler.cpp
- Source/Tools/SpritePacker/CMakeLists.txt
- Source/Tools/SpritePacker/SpritePacker.cpp
- Source/Urho3D/.soversion
- Source/Urho3D/AngelScript/Manual_Container.cpp
- Source/Urho3D/AngelScript/ScriptFile.cpp
- Source/Urho3D/AngelScript/ScriptFile.h
- Source/Urho3D/Base/Utils.h
- Source/Urho3D/Core/Main.h
- Source/Urho3D/Core/MiniDump.cpp
- Source/Urho3D/Engine/Application.h
- Source/Urho3D/Engine/WinWrapped.h
- Source/Urho3D/UI/MessageBox.cpp
- Source/Urho3D/UI/MessageBox.h
- bin/Data/Scripts/Tests.as
- bin/Data/Scripts/Tests/Str/format.as

</details>



This page documents the Lua scripting integration in Urho3D engine. Lua provides an alternative scripting option to AngelScript (covered in [AngelScript Integration](#6.1)), with a different syntax and integration approach. Lua is a lightweight, high-level scripting language designed to be embedded in applications.

## Overview

Urho3D implements Lua integration as a subsystem that allows developers to write gameplay logic, event handlers, and component behaviors using Lua scripts. The Lua integration is designed to provide similar functionality to the AngelScript integration but with Lua's syntax and programming paradigms.

```mermaid
flowchart TD
    subgraph "Engine Core"
        Context["Context"]
        Engine["Engine"]
    end
    
    subgraph "Scripting Systems"
        LuaScript["LuaScript Subsystem"]
        LuaScript --> Context
        
        LuaScript --> LuaState["Lua State"]
        LuaScript --> LuaFile["LuaFile Resource"]
        LuaScript --> LuaFunction["LuaFunction"]
        
        LuaScript --> Bindings["API Bindings"]
        Bindings --> PkgFiles["*.pkg Files"]
    end
    
    subgraph "Event System"
        LuaScript --> EventSystem["Event System"]
        EventSystem --> EventHandlers["Event Handlers"]
    end
```

Sources: [Source/Tools/ScriptCompiler/ScriptCompiler.cpp:75-77]()

## Architecture

The Lua integration consists of several key components that work together to enable Lua scripting in Urho3D applications.

```mermaid
classDiagram
    class Context {
        +RegisterSubsystem()
        +GetSubsystem()
    }
    
    class LuaScript {
        +LuaScript(Context*)
        +Execute(String)
        +ExecuteFile(String)
        +RegisterObject(Context*)
        -luaState_
        -apiBindings_
    }
    
    class LuaFile {
        +LuaFile(Context*)
        +Load(Deserializer&)
        +Execute()
    }
    
    class LuaFunction {
        +LuaFunction()
        +BeginCall()
        +EndCall()
        +AddParameter()
        -functionRef_
    }
    
    Context --> LuaScript: contains
    LuaScript --> LuaFile: uses
    LuaScript --> LuaFunction: creates
```

Sources: [Source/Tools/ScriptCompiler/ScriptCompiler.cpp:63-76]()

### LuaScript Subsystem

The `LuaScript` subsystem is the central component of the Lua integration. It manages the Lua state, loads and executes Lua scripts, and provides the bindings between Lua and the Urho3D engine. This subsystem is registered with the engine context at initialization time.

The subsystem handles:
- Initialization of the Lua state
- Registration of API bindings
- Loading and executing Lua scripts
- Managing script resources
- Integration with the event system

Sources: [Source/Tools/ScriptCompiler/ScriptCompiler.cpp:63-76]()

### Lua API Bindings

Urho3D exposes its API to Lua through bindings generated from `.pkg` files. These bindings allow Lua scripts to interact with the engine's functionality, including:

- Creating and manipulating scene nodes and components
- Handling input events
- Working with resources
- Using the event system
- Accessing engine subsystems

The binding system creates Lua wrappers for Urho3D classes, methods, and global functions, making them accessible from Lua scripts.

Sources: Scripting System Architecture diagram in the introduction

### Event Handling

Similar to the AngelScript integration, the Lua integration allows scripts to subscribe to and handle engine events. This is done through the `LuaScript` subsystem, which connects Lua functions to the Urho3D event system.

## Using Lua in Urho3D

### Setup

To use Lua scripting in your Urho3D application, you need to:

1. Build Urho3D with Lua support enabled (using the `URHO3D_LUA` CMake option)
2. Register the `LuaScript` subsystem with the engine context

```cpp
context->RegisterSubsystem(new LuaScript(context));
```

### Script Files

Lua scripts in Urho3D are regular `.lua` files that contain Lua code. These scripts can be executed directly or loaded as resources through the `ResourceCache`.

### Executing Scripts

The `LuaScript` subsystem provides methods to execute Lua scripts:

- Execute a script file from disk
- Execute a string containing Lua code
- Call specific Lua functions

### Event Subscription

Lua scripts can subscribe to engine events using the event system. This allows script functions to be called in response to events like input, collisions, or custom events.

## Differences from AngelScript

While both Lua and AngelScript integrations provide similar functionality, there are some differences to be aware of:

| Feature | Lua | AngelScript |
|---------|-----|-------------|
| Syntax | Lua syntax | C++-like syntax |
| Typing | Dynamic typing | Static typing |
| Bindings | Generated from `.pkg` files | Generated from C++ headers |
| Performance | Typically faster startup, might be slower at runtime | Slower compilation, potentially faster at runtime |
| Memory Management | Garbage collection | Reference counting |
| API | Similar engine API exposure | Similar engine API exposure |

## Example Use Cases

Lua scripts in Urho3D are commonly used for:

1. Gameplay logic implementation
2. UI behavior scripting
3. Component logic (similar to ScriptInstance in AngelScript)
4. Event handling
5. Rapid prototyping
6. Runtime modification of game behavior

## Performance Considerations

When using Lua scripts in Urho3D, consider the following performance aspects:

1. Lua function calls have overhead compared to native C++ calls
2. Frequent crossing between Lua and C++ can impact performance
3. Complex calculations might be better implemented in C++
4. Lua's garbage collection can cause occasional pauses

## Conclusion

The Lua integration in Urho3D provides a flexible and powerful way to script gameplay logic and behavior. With its dynamic typing, ease of use, and comprehensive engine API exposure, Lua is particularly well-suited for rapid prototyping and runtime modifications. While it has different characteristics than AngelScript, both scripting systems offer similar capabilities and access to the Urho3D engine functionality.

Sources: 
- [Source/Tools/ScriptCompiler/ScriptCompiler.cpp:63-76]()
- [Scripting System Architecture diagram in the introduction]

---

# Page: Navigation System

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp
- Source/Samples/39_CrowdNavigation/CrowdNavigation.h
- Source/Urho3D/Navigation/CrowdAgent.cpp
- Source/Urho3D/Navigation/CrowdAgent.h
- Source/Urho3D/Navigation/CrowdManager.cpp
- Source/Urho3D/Navigation/CrowdManager.h
- Source/Urho3D/Navigation/DynamicNavigationMesh.cpp
- Source/Urho3D/Navigation/DynamicNavigationMesh.h
- Source/Urho3D/Navigation/NavigationEvents.h
- Source/Urho3D/Navigation/NavigationMesh.cpp
- Source/Urho3D/Navigation/NavigationMesh.h
- Source/Urho3D/Navigation/Obstacle.cpp
- Source/Urho3D/Navigation/Obstacle.h
- bin/Data/Scripts/15_Navigation.as
- bin/Data/Scripts/39_CrowdNavigation.as

</details>



The Navigation System in Urho3D provides pathfinding and agent-based navigation capabilities, allowing game entities to intelligently navigate complex environments. This system is built on top of the Recast and Detour libraries, providing a higher-level interface for navigation mesh generation, pathfinding, and crowd simulation.

This document describes the core navigation components including the navigation mesh, crowd management, agents, and obstacles. For information about physics-based movement, see [Physics System](#10).

## Overview

The Navigation System consists of several interrelated components:

1. **Navigation Mesh** - The foundation that defines walkable surfaces
2. **Crowd Management** - Handles coordinated movement of groups of agents
3. **Agents** - Individual entities that move through the environment
4. **Obstacles** - Dynamic or static objects that block navigation
5. **Off-mesh Connections** - Special links that connect otherwise disconnected areas

```mermaid
graph TD
    A["NavigationMesh"] --> B["DynamicNavigationMesh"]
    A --> C["Pathfinding"]
    C --> D["FindPath()"]
    C --> E["FindNearestPoint()"]
    C --> F["Raycast()"]
    
    G["CrowdManager"] --> H["Crowd Simulation"]
    H --> I["Pathfinding"]
    H --> J["Obstacle Avoidance"]
    H --> K["Agent Movement"]
    
    L["CrowdAgent"] --> M["Individual Navigation"]
    M --> N["Target Position"]
    M --> O["Target Velocity"]
    
    P["Obstacles"] --> Q["Navigation Blocking"]
    
    R["OffMeshConnection"] --> S["Special Navigation Links"]
```

Sources: Source/Urho3D/Navigation/NavigationMesh.h:74-383, Source/Urho3D/Navigation/CrowdManager.h:40-190, Source/Urho3D/Navigation/CrowdAgent.h:54-252, Source/Urho3D/Navigation/Obstacle.h:14-80

## Navigation Mesh

The navigation mesh is a representation of walkable surfaces in the scene. It is created by analyzing the scene geometry and generating a simplified mesh that defines where characters can walk.

### NavigationMesh Component

The `NavigationMesh` class is a scene component that collects navigation geometry from child nodes with the `Navigable` component and provides pathfinding services.

Key properties:
- **Tile Size** - Size of navigation mesh tiles
- **Cell Size/Height** - The base size of navigation mesh cells
- **Agent Height/Radius** - The dimensions of agents that will use the mesh
- **Agent Max Climb/Slope** - The maximum height and slope agents can traverse

Key methods:
- **Build()** - Build the entire navigation mesh
- **Build(BoundingBox)** - Rebuild a specific area of the mesh
- **FindPath()** - Find a path between two points
- **FindNearestPoint()** - Find the nearest point on the mesh to a given position
- **Raycast()** - Cast a ray along the navigation mesh

```mermaid
classDiagram
    class NavigationMesh {
        +Build()
        +FindPath()
        +FindNearestPoint()
        +Raycast()
        +MoveAlongSurface()
        +GetRandomPoint()
    }
    
    class DynamicNavigationMesh {
        +AddObstacle()
        +RemoveObstacle()
        +UpdateTile()
    }
    
    NavigationMesh <|-- DynamicNavigationMesh
```

Sources: Source/Urho3D/Navigation/NavigationMesh.h:74-383, Source/Urho3D/Navigation/NavigationMesh.cpp:74-1060

### Dynamic Navigation Mesh

The `DynamicNavigationMesh` extends `NavigationMesh` with support for runtime modifications such as adding and removing obstacles.

```mermaid
graph TD
    A["DynamicNavigationMesh"] --> B["NavigationMesh"]
    A --> C["TileCache"]
    A --> D["Obstacles Management"]
    D --> E["AddObstacle()"]
    D --> F["RemoveObstacle()"]
    D --> G["ObstacleChanged()"]
    A --> H["Streaming Support"]
    H --> I["AddTile()"]
    H --> J["RemoveTile()"]
```

Sources: Source/Urho3D/Navigation/DynamicNavigationMesh.h:24-146, Source/Urho3D/Navigation/DynamicNavigationMesh.cpp:194-463

## Crowd Management

The crowd management system allows for efficient simulation of multiple agents navigating the environment.

### CrowdManager Component

The `CrowdManager` component manages a collection of `CrowdAgent` components, handling their movement and obstacle avoidance.

Key features:
- Query filter types for customizing agent navigation
- Obstacle avoidance parameters for fine-tuning agent behavior
- Path following for all crowd agents

Key methods:
- **SetCrowdTarget()** - Set a destination for a group of agents
- **SetCrowdVelocity()** - Set a velocity for a group of agents
- **ResetCrowdTarget()** - Clear the target for a group of agents
- **GetAgents()** - Get all crowd agents in a node hierarchy

```mermaid
graph TD
    A["CrowdManager"] --> B["DetourCrowd"]
    A --> C["NavigationMesh"]
    A --> D["CrowdAgent Management"]
    D --> E["AddAgent()"]
    D --> F["RemoveAgent()"]
    D --> G["SetCrowdTarget()"]
    A --> H["QueryFilters"]
    A --> I["ObstacleAvoidance"]
    I --> J["ObstacleAvoidanceParams"]
```

Sources: Source/Urho3D/Navigation/CrowdManager.h:40-190, Source/Urho3D/Navigation/CrowdManager.cpp:58-190

## Crowd Agents

Crowd agents are individual entities that navigate through the environment using the navigation mesh and crowd simulation.

### CrowdAgent Component

The `CrowdAgent` component represents an individual agent in the crowd. It can be given destinations or velocities and will automatically navigate while avoiding obstacles and other agents.

Key properties:
- **Target Position/Velocity** - The destination or velocity of the agent
- **Max Speed/Accel** - Maximum movement speed and acceleration
- **Radius/Height** - Physical dimensions of the agent
- **Navigation Quality** - Quality setting for pathfinding (low/medium/high)
- **Navigation Pushiness** - How much the agent pushes other agents

Key methods:
- **SetTargetPosition()** - Set a destination for the agent
- **SetTargetVelocity()** - Set a velocity for the agent
- **ResetTarget()** - Clear the agent's target
- **HasArrived()** - Check if the agent has reached its destination

```mermaid
classDiagram
    class CrowdAgent {
        -Vector3 targetPosition_
        -Vector3 targetVelocity_
        -CrowdAgentRequestedTarget requestedTargetType_
        -float maxSpeed_
        -float maxAccel_
        -float radius_
        -float height_
        +SetTargetPosition(Vector3)
        +SetTargetVelocity(Vector3)
        +ResetTarget()
        +GetPosition()
        +GetVelocity()
        +HasArrived()
    }
    
    class CrowdManager {
        -dtCrowd* crowd_
        +AddAgent(CrowdAgent*, Vector3)
        +RemoveAgent(CrowdAgent*)
        +SetCrowdTarget(Vector3, Node*)
    }
    
    CrowdAgent --> CrowdManager : uses
```

Sources: Source/Urho3D/Navigation/CrowdAgent.h:54-252, Source/Urho3D/Navigation/CrowdAgent.cpp:61-250

### Agent States and Events

Crowd agents have various states and emit events during navigation:

| State | Description |
|-------|-------------|
| `CA_STATE_INVALID` | The agent is not in a valid state |
| `CA_STATE_WALKING` | The agent is traversing a normal navigation mesh polygon |
| `CA_STATE_OFFMESH` | The agent is traversing an off-mesh connection |

| Target State | Description |
|--------------|-------------|
| `CA_TARGET_NONE` | The agent has no target |
| `CA_TARGET_FAILED` | The agent's target cannot be reached |
| `CA_TARGET_VALID` | The agent has a valid target |
| `CA_TARGET_REQUESTING` | The agent is requesting a path to the target |
| `CA_TARGET_VELOCITY` | The agent is following a velocity vector |

Key Events:
- `E_CROWD_AGENT_REPOSITION` - Agent has moved to a new position
- `E_CROWD_AGENT_FAILURE` - Agent has failed to find a path
- `E_CROWD_AGENT_STATE_CHANGED` - Agent's state has changed
- `E_CROWD_AGENT_FORMATION` - Used for positioning agents in formation

Sources: Source/Urho3D/Navigation/CrowdAgent.h:14-52, Source/Urho3D/Navigation/NavigationEvents.h:50-134

## Obstacles

Obstacles are objects that block navigation and can be added or removed dynamically.

### Obstacle Component

The `Obstacle` component represents a physical barrier that agents must navigate around. It can be added, modified, and removed at runtime, and the navigation mesh will update accordingly.

Key properties:
- **Radius** - The radius of the obstacle
- **Height** - The height of the obstacle

```mermaid
graph TD
    A["Obstacle"] --> B["Component"]
    A --> C["Properties"]
    C --> D["radius_"]
    C --> E["height_"]
    A --> F["Methods"]
    F --> G["SetRadius()"]
    F --> H["SetHeight()"]
    A -- "used by" --> I["DynamicNavigationMesh"]
    I --> J["AddObstacle()"]
    I --> K["RemoveObstacle()"]
    I --> L["ObstacleChanged()"]
```

Sources: Source/Urho3D/Navigation/Obstacle.h:14-80, Source/Urho3D/Navigation/Obstacle.cpp:21-142

## Off-mesh Connections

Off-mesh connections are special links that connect parts of the navigation mesh that are not directly connected, such as jumping points, elevator connections, or areas separated by gaps.

### OffMeshConnection Component

The `OffMeshConnection` component creates a connection between two points in the navigation mesh.

Key properties:
- **EndPoint** - The target node for the connection
- **Radius** - The radius of the connection
- **Bidirectional** - Whether the connection can be used in both directions
- **Mask** - A bitmask that can be used to filter connections
- **AreaID** - The area ID of the connection

Sources: Source/Urho3D/Navigation/NavigationMesh.cpp:1062-1080, Source/Urho3D/Navigation/DynamicNavigationMesh.cpp:102-122

## Integration with Scene System

The navigation system integrates closely with the Urho3D Scene system:

```mermaid
graph TD
    A["Scene"] --> B["Nodes"]
    B --> C["NavigationMesh Component"]
    B --> D["CrowdManager Component"]
    B --> E["CrowdAgent Components"]
    B --> F["Obstacle Components"]
    B --> G["OffMeshConnection Components"]
    B --> H["Navigable Component"]
    
    C --> I["Building Navigation Mesh"]
    I --> J["Collects Geometry"]
    I --> K["Processes Geometry"]
    I --> L["Creates Navigation Mesh"]
    
    D --> M["Managing Agents"]
    M --> N["Moving Agents"]
    M --> O["Avoiding Obstacles"]
    M --> P["Path Following"]
```

Sources: Source/Urho3D/Navigation/NavigationMesh.cpp:934-1060, Source/Urho3D/Navigation/CrowdManager.cpp:95-120

## Common Usage Patterns

### Building a Navigation Mesh

```cpp
// Add a NavigationMesh component to the scene
NavigationMesh* navMesh = scene_->CreateComponent<NavigationMesh>();

// Configure the NavigationMesh
navMesh->SetCellSize(0.3f);
navMesh->SetCellHeight(0.2f);
navMesh->SetAgentHeight(2.0f);
navMesh->SetAgentRadius(0.6f);
navMesh->SetAgentMaxClimb(0.9f);
navMesh->SetAgentMaxSlope(45.0f);

// Add a Navigable component to mark geometry for inclusion
scene_->CreateComponent<Navigable>();

// Build the navigation mesh
navMesh->Build();
```

Sources: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:97-116

### Creating and Using CrowdAgents

```cpp
// Create a CrowdManager component
CrowdManager* crowdManager = scene_->CreateComponent<CrowdManager>();

// Configure obstacle avoidance parameters
CrowdObstacleAvoidanceParams params = crowdManager->GetObstacleAvoidanceParams(0);
params.velBias = 0.5f;
params.adaptiveDivs = 7;
params.adaptiveRings = 3;
params.adaptiveDepth = 3;
crowdManager->SetObstacleAvoidanceParams(0, params);

// Create a CrowdAgent
Node* agentNode = scene_->CreateChild("Agent");
CrowdAgent* agent = agentNode->CreateComponent<CrowdAgent>();
agent->SetHeight(2.0f);
agent->SetRadius(0.6f);
agent->SetMaxSpeed(3.0f);
agent->SetMaxAccel(5.0f);

// Set a destination for the agent
agent->SetTargetPosition(Vector3(10.0f, 0.0f, 10.0f));
```

Sources: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:146-153, Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:239-253

### Adding and Removing Obstacles

```cpp
// Create an obstacle
Node* obstacleNode = scene_->CreateChild("Obstacle");
obstacleNode->SetPosition(Vector3(0.0f, 0.0f, 0.0f));
Obstacle* obstacle = obstacleNode->CreateComponent<Obstacle>();
obstacle->SetRadius(2.0f);
obstacle->SetHeight(4.0f);

// Remove an obstacle
obstacleNode->Remove();
```

Sources: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:256-272

### Creating Off-mesh Connections

```cpp
// Create nodes for the start and end points
Node* startNode = scene_->CreateChild("ConnectionStart");
startNode->SetPosition(Vector3(0.0f, 0.0f, 0.0f));
Node* endNode = scene_->CreateChild("ConnectionEnd");
endNode->SetPosition(Vector3(5.0f, 2.0f, 0.0f));

// Create the OffMeshConnection component
OffMeshConnection* connection = startNode->CreateComponent<OffMeshConnection>();
connection->SetEndPoint(endNode);
connection->SetRadius(0.5f);
connection->SetBidirectional(true);
```

Sources: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:275-291

## Event Handling

The navigation system generates various events that can be subscribed to:

```cpp
// Subscribe to crowd agent events
SubscribeToEvent(E_CROWD_AGENT_REPOSITION, URHO3D_HANDLER(MyClass, HandleCrowdAgentReposition));
SubscribeToEvent(E_CROWD_AGENT_FAILURE, URHO3D_HANDLER(MyClass, HandleCrowdAgentFailure));
SubscribeToEvent(E_CROWD_AGENT_STATE_CHANGED, URHO3D_HANDLER(MyClass, HandleCrowdAgentStateChanged));
SubscribeToEvent(E_CROWD_AGENT_FORMATION, URHO3D_HANDLER(MyClass, HandleCrowdAgentFormation));
```

Source: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:227-235

## Advanced Features

### Navigation Mesh Streaming

The navigation system supports streaming of navigation mesh tiles, which can be useful for large environments where the entire navigation mesh doesn't need to be loaded at once.

```cpp
// Enable navigation mesh streaming
NavigationMesh* navMesh = scene_->GetComponent<NavigationMesh>();
int maxTiles = (2 * streamingDistance + 1) * (2 * streamingDistance + 1);
BoundingBox boundingBox = navMesh->GetBoundingBox();
navMesh->Allocate(boundingBox, maxTiles);

// Update tiles based on agent position
IntVector2 currentTile = navMesh->GetTileIndex(agentPosition);
// Load tiles around the current position
// Unload distant tiles
```

Sources: bin/Data/Scripts/39_CrowdNavigation.as:355-366, bin/Data/Scripts/39_CrowdNavigation.as:369-402

### Navigation Quality and Performance

The navigation system provides options to balance between performance and quality:

| Navigation Quality | Description |
|-------------------|-------------|
| `NAVIGATIONQUALITY_LOW` | Basic pathfinding with minimal CPU usage |
| `NAVIGATIONQUALITY_MEDIUM` | Improved pathfinding with obstacle avoidance |
| `NAVIGATIONQUALITY_HIGH` | Full pathfinding with advanced obstacle avoidance |

Sources: Source/Urho3D/Navigation/CrowdAgent.h:39-44, Source/Urho3D/Navigation/CrowdAgent.cpp:182-207

## Debugging Navigation

The navigation system provides debug visualization capabilities:

```cpp
// Enable debug drawing
navMesh->DrawDebugGeometry(true);
crowdManager->DrawDebugGeometry(true);
```

This will visualize:
- The navigation mesh surfaces
- Obstacles
- Off-mesh connections
- Agent paths
- Agent movement vectors

Sources: Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:528-530

## Technical Implementation Notes

The Urho3D navigation system is built on top of the following third-party libraries:

- **Recast** - Used for navigation mesh generation
- **Detour** - Used for pathfinding
- **DetourCrowd** - Used for crowd simulation

Internally, the system uses several key data structures:

- `dtNavMesh` - The Detour navigation mesh
- `dtNavMeshQuery` - Used for pathfinding queries
- `dtCrowd` - Used for crowd simulation
- `dtTileCache` - Used for dynamic navigation mesh tile management

Sources: Source/Urho3D/Navigation/NavigationMesh.cpp:31-36, Source/Urho3D/Navigation/CrowdManager.cpp:17-20, Source/Urho3D/Navigation/DynamicNavigationMesh.cpp:23-29

---

# Page: Editor

# Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Urho3D/AngelScript/SceneAPI.cpp
- Source/Urho3D/Core/Attribute.h
- Source/Urho3D/Graphics/ParticleEffect.cpp
- Source/Urho3D/Graphics/ParticleEffect.h
- Source/Urho3D/Urho2D/ParticleEffect2D.cpp
- bin/Data/EditorStrings.json
- bin/Data/Particle/Burst.xml
- bin/Data/Scripts/Editor.as
- bin/Data/Scripts/Editor/AttributeEditor.as
- bin/Data/Scripts/Editor/EditorActions.as
- bin/Data/Scripts/Editor/EditorColorWheel.as
- bin/Data/Scripts/Editor/EditorCubeCapture.as
- bin/Data/Scripts/Editor/EditorEventsHandlers.as
- bin/Data/Scripts/Editor/EditorHierarchyWindow.as
- bin/Data/Scripts/Editor/EditorInspectorWindow.as
- bin/Data/Scripts/Editor/EditorLayers.as
- bin/Data/Scripts/Editor/EditorParticleEffect.as
- bin/Data/Scripts/Editor/EditorPreferences.as
- bin/Data/Scripts/Editor/EditorResourceBrowser.as
- bin/Data/Scripts/Editor/EditorScene.as
- bin/Data/Scripts/Editor/EditorSettings.as
- bin/Data/Scripts/Editor/EditorSpawn.as
- bin/Data/Scripts/Editor/EditorUI.as
- bin/Data/Scripts/Editor/EditorUIElement.as
- bin/Data/Scripts/Editor/EditorView.as
- bin/Data/Textures/Editor/HSV20.png
- bin/Data/UI/EditorColorWheel.xml
- bin/Data/UI/EditorLayersWindow.xml
- bin/Data/UI/EditorParticleEffectWindow.xml
- bin/Data/UI/EditorPreferencesDialog.xml
- bin/Data/UI/EditorSettingsDialog.xml
- bin/Data/UI/EditorSpawnWindow.xml

</details>



The Urho3D Editor is a comprehensive scene editing tool implemented in AngelScript that provides a visual interface for creating and editing 3D scenes, UI layouts, and other game assets. This document explains the editor's interface, functionality, and common usage patterns.

For information about engine scripting, see [Scripting System](#6). For details on the rendering pipeline used by the editor, see [Rendering System](#4).

## Architecture Overview

The editor is built as a script application on top of the Urho3D engine, consisting of several interconnected systems that manage the editing environment.

```mermaid
graph TD
    MainEditor["Editor.as (Main Script)"] --> EditorUI["EditorUI.as (UI System)"]
    MainEditor --> EditorScene["EditorScene.as (Scene System)"]
    MainEditor --> EditorResourceBrowser["EditorResourceBrowser.as (Resources)"]
    
    EditorUI --> EditorToolBar["EditorToolBar.as"]
    EditorUI --> EditorSecondaryToolbar["EditorSecondaryToolbar.as"]
    EditorUI --> EditorView["EditorView.as (Viewport)"]
    
    EditorScene --> EditorActions["EditorActions.as (Undo/Redo)"]
    EditorScene --> EditorGizmo["EditorGizmo.as (Transform)"]
    
    EditorUI --> HierarchyWindow["EditorHierarchyWindow.as"]
    EditorUI --> InspectorWindow["EditorInspectorWindow.as"]
    EditorUI --> SpecializedEditors["Specialized Editors"]
    
    SpecializedEditors --> EditorMaterial["EditorMaterial.as"]
    SpecializedEditors --> EditorParticleEffect["EditorParticleEffect.as"]
    SpecializedEditors --> EditorTerrain["EditorTerrain.as"]
    SpecializedEditors --> EditorSpawn["EditorSpawn.as"]
```

Sources:
- bin/Data/Scripts/Editor.as
- bin/Data/Scripts/Editor/EditorView.as
- bin/Data/Scripts/Editor/EditorScene.as
- bin/Data/Scripts/Editor/EditorUI.as

## Editor Interface

The editor interface consists of several key elements that provide access to all editing functionality:

### Main Menu and Toolbars

The top menu bar offers comprehensive access to all editor functions:
- **File**: Scene loading/saving, import/export, and resource management
- **Edit**: Clipboard operations, transformation, and scene modifications
- **Create**: Node and component creation tools
- **View**: Window visibility controls
- **UI-layout**: Tools for UI element editing

The main toolbar provides quick access to common editing functions:
- Edit mode selection (Move, Rotate, Scale, Select)
- Axis mode selection (World, Local)
- Scene playback controls
- Picking mode selection

Sources:
- bin/Data/Scripts/Editor/EditorUI.as:67-102
- bin/Data/Scripts/Editor/EditorToolBar.as

### Viewports

The editor supports multiple viewport configurations for scene visualization:

```mermaid
classDiagram
    class ViewportContext {
        +Camera@ camera
        +Node@ cameraNode
        +Node@ cameraLookAtNode
        +Viewport@ viewport
        +float cameraYaw
        +float cameraPitch
        +UIElement@ viewportContextUI
        +uint viewportId
        +ResetCamera()
        +Update()
        +CreateViewportContextUI()
        +HandleResize()
    }
    
    class ViewportModes {
        VIEWPORT_SINGLE
        VIEWPORT_TOP
        VIEWPORT_BOTTOM
        VIEWPORT_LEFT
        VIEWPORT_RIGHT
        VIEWPORT_TOP_LEFT
        VIEWPORT_TOP_RIGHT
        VIEWPORT_BOTTOM_LEFT
        VIEWPORT_BOTTOM_RIGHT
        VIEWPORT_QUAD
    }
    
    ViewportContext --> "1" Camera : contains
    ViewportContext --> "1" Viewport : contains
    ViewportContext --> "1" Node : cameraNode
    ViewportContext --> "1" Node : cameraLookAtNode
```

The viewport system allows:
- Single, split, or quad view configurations
- Camera controls for panning, rotating, and zooming
- Grid visualization for spatial reference
- Transform gizmos for object manipulation

Sources:
- bin/Data/Scripts/Editor/EditorView.as:136-471
- bin/Data/Scripts/Editor/EditorView.as:673-746

### Editor Windows

The editor features several dockable windows that provide specialized functionality:

```mermaid
graph TD
    EditorWindows["Editor Windows"] --> HierarchyWindow["Hierarchy Window (Scene Tree)"]
    EditorWindows --> InspectorWindow["Inspector Window (Attributes)"]
    EditorWindows --> ResourceBrowser["Resource Browser (Assets)"]
    EditorWindows --> SpecializedWindows["Specialized Windows"]
    
    SpecializedWindows --> MaterialEditor["Material Editor"]
    SpecializedWindows --> ParticleEditor["Particle Effect Editor"]
    SpecializedWindows --> SpawnEditor["Spawn Editor"]
    SpecializedWindows --> TerrainEditor["Terrain Editor"]
    SpecializedWindows --> ColorWheel["Color Wheel"]
    SpecializedWindows --> LayerEditor["Layer Editor"]
    
    HierarchyWindow --> SceneTree["Scene Nodes & Components List"]
    InspectorWindow --> AttributeContainers["Node/Component Attribute Containers"]
    ResourceBrowser --> ResourceFilters["Resource Type Filters"]
    ResourceBrowser --> ResourcePreview["Resource Preview Panel"]
```

Sources:
- bin/Data/Scripts/Editor/EditorHierarchyWindow.as
- bin/Data/Scripts/Editor/EditorInspectorWindow.as
- bin/Data/Scripts/Editor/EditorResourceBrowser.as

## Scene Editing

Scene editing is the primary function of the editor, providing tools for creating and manipulating 3D scenes.

### Hierarchy Window

The hierarchy window displays the scene structure as a tree view, showing nodes and components:
- Nodes represent physical or logical entities in the scene
- Components add functionality to nodes (e.g., models, physics, audio)
- Selection in the hierarchy displays attributes in the inspector
- Context menu provides additional operations (create, delete, duplicate)

```mermaid
graph TD
    Scene["Scene"] --> Nodes["Nodes"]
    Nodes --> Components["Components"]
    
    Nodes --> Child1["Child Node 1"]
    Nodes --> Child2["Child Node 2"]
    
    Child1 --> ChildComponents1["Components"]
    Child2 --> ChildComponents2["Components"]
    
    Components --> StaticModel["StaticModel"]
    Components --> RigidBody["RigidBody"]
    Components --> CollisionShape["CollisionShape"]
    
    ChildComponents1 --> Light["Light"]
    ChildComponents2 --> Camera["Camera"]
```

Sources:
- bin/Data/Scripts/Editor/EditorHierarchyWindow.as:56-86
- bin/Data/Scripts/Editor/EditorHierarchyWindow.as:174-284

### Inspector Window

The inspector window displays and allows editing of attributes for selected objects:
- Shows attributes based on the selected object type
- Provides appropriate editors for different attribute types
- Allows creating and managing custom variables
- Shows node tags and component enabled state

Sources:
- bin/Data/Scripts/Editor/EditorInspectorWindow.as:126-173
- bin/Data/Scripts/Editor/AttributeEditor.as

### Gizmo System

The gizmo system provides visual manipulation tools for transforming objects:
- Move gizmo: Translate objects along X, Y, or Z axes
- Rotate gizmo: Rotate objects around X, Y, or Z axes
- Scale gizmo: Resize objects uniformly or along specific axes
- Options for world or local axis orientation

Sources:
- bin/Data/Scripts/Editor/EditorGizmo.as

### Undo/Redo System

The editor includes a comprehensive undo/redo system for reversible editing:
- Edit actions are recorded for undo/redo operations
- Supports multiple types of actions (create, delete, modify)
- Actions can be grouped for complex operations

Sources:
- bin/Data/Scripts/Editor/EditorActions.as:1-105

## Resource Management

The resource browser provides tools for managing and accessing game assets:

```mermaid
graph TD
    ResourceSystem["Resource Browser System"] --> ResourceDirs["Resource Directories"]
    ResourceSystem --> ResourceTypes["Resource Type Identifiers"]
    ResourceSystem --> BrowserUI["Browser UI Components"]
    
    ResourceDirs --> Cache["ResourceCache"]
    ResourceDirs --> DirectoryScanner["Directory Scanner"]
    
    ResourceTypes --> Models["Model/Animation Types"]
    ResourceTypes --> Materials["Material Types"]
    ResourceTypes --> Textures["Texture Types"]
    ResourceTypes --> Scripts["Script Types"]
    ResourceTypes --> Scenes["Scene Types"]
    ResourceTypes --> ParticleEffects["Particle Effect Types"]
    
    BrowserUI --> DirectoryList["Directory ListView"]
    BrowserUI --> FileList["File ListView"]
    BrowserUI --> PreviewPanel["Preview Panel (View3D)"]
    BrowserUI --> SearchFilter["Search & Filtering"]
```

The resource browser allows:
- Browsing resource directories and files
- Filtering resources by type
- Searching for specific resources
- Previewing compatible resources (models, materials, etc.)
- Dragging resources into the scene or inspector

Sources:
- bin/Data/Scripts/Editor/EditorResourceBrowser.as:146-169
- bin/Data/Scripts/Editor/EditorResourceBrowser.as:220-260

## Specialized Editors

The editor includes several specialized tools for specific content types:

### Particle Effect Editor

The particle effect editor provides a visual interface for creating and editing particle effects:
- Controls for emission parameters (rate, direction, velocity)
- Particle property configuration (size, color, rotation)
- Color and texture frame animation
- Real-time preview of effects

Sources:
- bin/Data/Scripts/Editor/EditorParticleEffect.as:28-58
- bin/Data/UI/EditorParticleEffectWindow.xml

### Material Editor

The material editor allows creating and modifying materials:
- Technique and shader selection
- Texture assignment for diffuse, normal, specular maps, etc.
- Material parameter adjustment
- Real-time preview

### Spawn Editor

The spawn editor provides tools for configuring object spawning:
- Controls for position, rotation, and scale randomization
- Spawn count and radius settings
- Parent/child relationship configuration
- Align-to-normal options

Sources:
- bin/Data/Scripts/Editor/EditorSpawn.as:29-77
- bin/Data/UI/EditorSpawnWindow.xml

### Other Specialized Tools

- **Terrain Editor**: For sculpting and texturing terrain
- **Layer Editor**: For managing rendering and physics layers
- **Color Wheel**: For precise color selection
- **Sound Type Editor**: For configuring sound categories

## Editor Settings and Preferences

The editor provides customization options through settings and preferences dialogs:

### Editor Settings

The settings dialog configures editor behavior:
- Camera settings (near/far clip, field of view, speed)
- Manipulation settings (move/rotate/scale steps, snap options)
- Hotkey modes (standard or Blender-style)
- Resource path handling

Sources:
- bin/Data/Scripts/Editor/EditorSettings.as:6-17
- bin/Data/UI/EditorSettingsDialog.xml

### Editor Preferences

The preferences dialog customizes editor appearance:
- UI colors for nodes, components, and attributes
- Default zone settings (ambient color, fog)
- Grid settings (color, size, subdivisions)
- Language selection

Sources:
- bin/Data/Scripts/Editor/EditorPreferences.as

## Editing Workflow

The typical editing workflow in the Urho3D Editor involves:

1. **Scene Creation/Loading**:
   - Create a new scene or load an existing one via the File menu
   - Configure scene parameters using the inspector

2. **Object Creation and Manipulation**:
   - Add nodes and components through the Create menu or hierarchy context menu
   - Position, rotate, and scale objects using transformation gizmos
   - Configure component properties in the inspector

3. **Resource Assignment**:
   - Browse and select resources through the resource browser
   - Assign models, materials, textures, etc., to objects via the inspector
   - Import external resources through the import options

4. **Testing and Refinement**:
   - Test scene behavior using the play/pause controls
   - Make adjustments to objects and properties as needed
   - Use the specialized editors for complex content

5. **Scene Saving and Export**:
   - Save the scene in Urho3D format
   - Export to other formats if needed

This workflow is supported by the various editor windows and tools described above, providing a comprehensive environment for game content creation.

Sources:
- bin/Data/Scripts/Editor/EditorScene.as:181-285
- bin/Data/Scripts/Editor/EditorGizmo.as
- bin/Data/Scripts/Editor/EditorImport.as

## Conclusion

The Urho3D Editor is a versatile tool for creating and manipulating 3D scenes, UI layouts, and other game content. Its modular design, comprehensive feature set, and intuitive interface make it a powerful asset for Urho3D engine development.

Key strengths include:
- Multiple viewport options for different viewing perspectives
- Comprehensive scene hierarchy and component management
- Extensive attribute editing capabilities
- Specialized editors for complex content types
- Resource management and preview functionality
- Undo/redo support for safe experimentation

The editor's AngelScript implementation also makes it highly customizable and extensible for specific project needs.

---

# Page: Asset Pipeline

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/99_Benchmark/Benchmark03_MoleculeLogic.h
- Source/Samples/99_Benchmark/FpsCounter.h
- Source/Tools/AssetImporter/AssetImporter.cpp
- Source/Tools/OgreImporter/OgreImporter.cpp
- Source/Tools/OgreImporter/OgreImporterUtils.h
- Source/Tools/PackageTool/PackageTool.cpp
- Source/Tools/RampGenerator/RampGenerator.cpp
- Source/Tools/ScriptCompiler/ScriptCompiler.cpp
- Source/Tools/SpritePacker/CMakeLists.txt
- Source/Tools/SpritePacker/SpritePacker.cpp
- Source/Urho3D/AngelScript/Manual_Container.cpp
- Source/Urho3D/AngelScript/ScriptFile.cpp
- Source/Urho3D/AngelScript/ScriptFile.h
- Source/Urho3D/Base/Utils.h
- Source/Urho3D/Core/Main.h
- Source/Urho3D/Core/MiniDump.cpp
- Source/Urho3D/Engine/Application.h
- Source/Urho3D/Engine/WinWrapped.h
- bin/Data/Scripts/Tests.as
- bin/Data/Scripts/Tests/Str/format.as

</details>



This document details Urho3D's asset pipeline, which consists of various command-line tools for importing, processing, and packaging game assets. The pipeline manages the workflow from raw asset files (like FBX models or PNG images) to engine-optimized formats ready for runtime use. For information about runtime resource management, see [Core Engine Architecture](#3).

## Asset Pipeline Overview

The asset pipeline in Urho3D consists of specialized command-line tools that convert various external file formats into engine-specific formats optimized for runtime performance.

```mermaid
flowchart LR
    Raw["Raw Assets"]-->Importers
    Importers-->Processed["Processed Assets"]
    Processed-->PackageTool
    PackageTool-->Package[".pak Files"]
    Processed-->ResourceCache
    Package-->ResourceCache
    ResourceCache-->Engine["Engine Runtime"]
    
    subgraph Importers
        AssetImporter["AssetImporter"]
        OgreImporter["OgreImporter"]
        SpritePacker["SpritePacker"]
        ScriptCompiler["ScriptCompiler"]
        RampGenerator["RampGenerator"]
    end
```

Sources: [Source/Tools/AssetImporter/AssetImporter.cpp](), [Source/Tools/PackageTool/PackageTool.cpp]()

## Asset Importers

Urho3D provides several command-line utilities for converting assets from their original formats into engine-optimized formats.

### AssetImporter

The primary tool for importing 3D models, scenes, and animations from various formats (FBX, Collada, etc.). It uses the Assimp library internally to support a wide range of formats.

**Commands:**
```
AssetImporter <command> <input file> <output file> [options]

Commands:
  model       Output a model
  anim        Output animation(s)
  scene       Output a scene
  node        Output a node and its children (prefab)
  dump        Dump scene node structure. No output file is generated
  lod         Combine several Urho3D models as LOD levels
```

**Key Options:**
- `-b` - Save scene in binary format (default XML)
- `-j` - Save scene in JSON format (default XML)
- `-t` - Generate tangents
- `-na` - Do not output animations
- `-nm` - Do not output materials
- `-nt` - Do not output textures
- `-mb <x>` - Maximum number of bones per submesh (default 64)
- `-s <filter>` - Include non-skinning bones in skeleton

**Example:**
```bash
AssetImporter model character.fbx Data/Models/Character.mdl -t
```

Sources: [Source/Tools/AssetImporter/AssetImporter.cpp:239-298](), [Source/Tools/AssetImporter/AssetImporter.cpp:452-598]()

### OgreImporter

Imports Ogre mesh and skeleton XML files into Urho3D model format.

**Usage:**
```
OgreImporter <input file> <output file> [options]
```

**Example:**
```bash
OgreImporter ninja.mesh.xml Data/Models/Ninja.mdl -t
```

Sources: [Source/Tools/OgreImporter/OgreImporter.cpp:60-128]()

### SpritePacker

Creates optimized sprite sheets from individual images.

**Usage:**
```
SpritePacker -options <input files...> <output png file>
```

**Key Options:**
- `-px` and `-py` - Add padding pixels
- `-trim` - Trim excess transparent space
- `-xml 'path'` - Generate SpriteSheet XML file

**Example:**
```bash
SpritePacker -xml Data/Textures/Sheet.xml Sprites/*.png Data/Textures/Sheet.png
```

Sources: [Source/Tools/SpritePacker/SpritePacker.cpp:87-387]()

### RampGenerator

Creates gradient textures and light ramp textures.

**Usage:**
```
RampGenerator <output png file> <width> <power> [dimensions]
```

**Example:**
```bash
RampGenerator Data/Textures/Ramp.png 256 2.2 1
```

Sources: [Source/Tools/RampGenerator/RampGenerator.cpp:55-158]()

### ScriptCompiler

Compiles AngelScript scripts into bytecode for faster loading and execution.

**Usage:**
```
ScriptCompiler <input file> [resource path for includes] [-nostrip]
```

**Example:**
```bash
ScriptCompiler Scripts/Game.as Data/Scripts/Game.asc
```

Sources: [Source/Tools/ScriptCompiler/ScriptCompiler.cpp:147-166]()

## Asset Import Process

```mermaid
flowchart TD
    Input["External Asset Files"]-->Converters

    subgraph "AssetImporter Process"
        Converters["Assimp Library"]-->Processed["Processed Data"]
        Processed-->ModelExport["Model Export"]
        Processed-->SceneExport["Scene Export"]
        Processed-->AnimExport["Animation Export"]
        Processed-->MaterialExport["Material Export"]
        
        ModelExport-->MDL[".mdl Files"]
        SceneExport-->XML[".xml Files"]
        AnimExport-->ANI[".ani Files"]
        MaterialExport-->MAT[".xml Materials"]
    end

    subgraph "ResourceCache (Runtime)"
        MDL-->|"Model::Load()"|Model["Model Object"]
        XML-->|"XMLFile::Load()"|Scene["Scene Object"]
        ANI-->|"Animation::Load()"|Animation["Animation Object"]
        MAT-->|"Material::Load()"|Material["Material Object"]
    end
```

Sources: [Source/Tools/AssetImporter/AssetImporter.cpp:622-644](), [Source/Tools/AssetImporter/AssetImporter.cpp:966-1025]()

## Asset Packaging

### PackageTool

Creates package files (`.pak`) containing multiple assets for efficient distribution and loading.

**Usage:**
```
# Packing
PackageTool -p<options> <input directory> <output package> [base path]

# Unpacking
PackageTool -u<options> <input package> <output directory>

# Info
PackageTool -<mode> <package name>
```

**Packing Options:**
- `q` - Enable quiet mode
- `c` - Enable LZ4 compression

**Info Modes:**
- `i` - Print package information
- `l` - List files in package
- `L` - Show compression ratio (compressed packages only)

**Example:**
```bash
PackageTool -pqc CoreData CoreData.pak
```

Sources: [Source/Tools/PackageTool/PackageTool.cpp:88-138](), [Source/Tools/PackageTool/PackageTool.cpp:272-287]()

### Package File Format

The package file has a simple structure:

```mermaid
classDiagram
    class "PackageFile" {
        +char[4] id
        +unsigned numFiles
        +unsigned checksum
        +FileEntry[] entries
        +byte[] fileData
    }
    
    class "FileEntry" {
        +String name
        +unsigned offset
        +unsigned size
        +unsigned checksum
    }
    
    "PackageFile" --> "FileEntry" : contains
```

1. **Header**: 
   - Identifier (`UPAK` or `ULZ4` for compressed)
   - Number of files
   - Package checksum

2. **File entries**: For each file:
   - Name (path)
   - Data offset in package
   - Size
   - Checksum

3. **File data**: Either raw or LZ4-compressed blocks

Sources: [Source/Tools/PackageTool/PackageTool.cpp:288-401]()

## Script Asset Processing

Urho3D supports compiling AngelScript files (`.as`) to bytecode (`.asc`) for improved loading performance:

```mermaid
flowchart LR
    AS["Script Source (.as)"]-->SC["ScriptCompiler"]
    SC-->ASC["Bytecode (.asc)"]
    
    subgraph "Runtime Loading"
        AS-->|"ScriptFile::BeginLoad()"|Parser["Script Parsing"]
        ASC-->|"ScriptFile::BeginLoad()"|Deserializer["ByteCode Deserializer"]
        
        Parser-->|"asIScriptModule::Build()"|Module["Script Module"]
        Deserializer-->|"asIScriptModule::LoadByteCode()"|Module
        
        Module-->Execution["Script Execution"]
    end
```

The `ScriptFile` class handles both source and bytecode loading:

1. During `BeginLoad()`:
   - Detects if the file is bytecode (has "ASBC" header)
   - For source files, processes #include directives and adds script sections
   - For bytecode, reads the data into a buffer

2. During `EndLoad()`:
   - For bytecode, deserializes and loads with `LoadByteCode()`
   - For source, compiles with `Build()`

Sources: [Source/Urho3D/AngelScript/ScriptFile.cpp:95-168](), [Source/Tools/ScriptCompiler/ScriptCompiler.cpp:147-166]()

## Asset Pipeline Integration

To integrate the asset pipeline into your project:

### Command-Line Integration

You can create shell scripts or batch files to process your assets:

```bash
#!/bin/bash
# Example asset processing script

# Convert models
AssetImporter model Models/Character.fbx Data/Models/Character.mdl -t

# Pack textures
SpritePacker -xml Data/Textures/UI.xml UI/*.png Data/Textures/UI.png

# Compile scripts
ScriptCompiler Scripts/Main.as Data/Scripts/Main.asc

# Package data
PackageTool -pc Data GameData.pak
```

### Build System Integration

For larger projects, integrate asset processing into your build system (CMake, Make, etc.):

```cmake
# Example CMake rule for model processing
add_custom_command(
    OUTPUT ${CMAKE_BINARY_DIR}/Data/Models/Character.mdl
    COMMAND AssetImporter model ${CMAKE_SOURCE_DIR}/Assets/Models/Character.fbx 
            ${CMAKE_BINARY_DIR}/Data/Models/Character.mdl -t
    DEPENDS ${CMAKE_SOURCE_DIR}/Assets/Models/Character.fbx
    COMMENT "Processing Character model"
)
```

## Best Practices

1. **Organize Assets Logically**
   - Use a consistent directory structure
   - Group related assets together
   - Keep source assets separate from processed assets

2. **Model Preparation**
   - Triangulate meshes in your modeling software
   - Set up proper material assignments
   - Apply textures with correct UV mapping
   - Ensure proper scale and orientation

3. **Texture Optimization**
   - Use power-of-two dimensions when possible
   - Use sprite sheets for UI elements and particles
   - Consider mipmaps for distant textures
   - Use appropriate compression formats

4. **Package Creation**
   - Group related assets in the same package
   - Consider separating frequently updated content
   - Use compression for distribution builds
   - Create separate packages for different resource types

5. **Script Optimization**
   - Compile scripts to bytecode for release builds
   - Use script resource caching
   - Organize scripts into logical modules

Sources: [Source/Tools/AssetImporter/AssetImporter.cpp](), [Source/Tools/PackageTool/PackageTool.cpp]()

## Troubleshooting Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Missing textures after model import | Make sure textures are in the correct search path or use `-p <path>` to set resource path |
| Incorrect model orientation | Models might need rotation in the source software. Urho3D uses Y-up, Z-forward convention |
| Script compilation errors | Check if you have all the includes accessible in the resource path |
| PackageTool fails to compress | Check if your files are already compressed (e.g., JPG, PNG) as they won't benefit from additional compression |
| Model appears too large/small | Check the unit scale in your modeling software; adjust using transformation in Urho3D if needed |

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp
- Source/Samples/39_CrowdNavigation/CrowdNavigation.h
- Source/Samples/Sample.inl
- Source/Tools/Urho3DPlayer/Urho3DPlayer.cpp
- Source/Tools/Urho3DPlayer/Urho3DPlayer.h
- Source/Urho3D/Engine/Engine.cpp
- Source/Urho3D/Navigation/CrowdAgent.cpp
- Source/Urho3D/Navigation/CrowdAgent.h
- Source/Urho3D/Navigation/CrowdManager.cpp
- Source/Urho3D/Navigation/CrowdManager.h
- Source/Urho3D/Navigation/DynamicNavigationMesh.cpp
- Source/Urho3D/Navigation/DynamicNavigationMesh.h
- Source/Urho3D/Navigation/NavigationEvents.h
- Source/Urho3D/Navigation/NavigationMesh.cpp
- Source/Urho3D/Navigation/NavigationMesh.h
- Source/Urho3D/Navigation/Obstacle.cpp
- Source/Urho3D/Navigation/Obstacle.h
- SourceAssets/FishBoneLogo.svg
- bin/Data/Scripts/15_Navigation.as
- bin/Data/Scripts/39_CrowdNavigation.as
- bin/Data/Scripts/Utilities/Sample.as
- bin/Data/Textures/FishBoneLogo.png
- bin/Data/Textures/FishBoneLogo.xml

</details>



This page documents the additional specialized capabilities of the Urho3D engine beyond its core systems. These advanced features extend the engine's functionality for specific use cases such as agent navigation, physics simulation, networking, and more. For information about the core engine architecture, refer to [Core Engine Architecture](#3).

## Navigation System

The Navigation system provides pathfinding and crowd simulation capabilities for 3D environments. It's built on the Detour and Recast libraries, offering a comprehensive set of tools for character movement in complex scenes.

```mermaid
classDiagram
    Component <|-- NavigationMesh
    NavigationMesh <|-- DynamicNavigationMesh
    Component <|-- CrowdManager
    Component <|-- CrowdAgent
    Component <|-- Obstacle
    Component <|-- NavArea
    Component <|-- OffMeshConnection
    CrowdManager --> "0..*" CrowdAgent
    NavigationMesh --> "0..*" NavArea
    DynamicNavigationMesh --> "0..*" Obstacle
    
    class NavigationMesh {
        +Build()
        +FindPath()
        +GetRandomPoint()
        +Raycast()
        +DrawDebugGeometry()
    }
    
    class DynamicNavigationMesh {
        +AddObstacle()
        +RemoveObstacle()
        +BuildTile()
    }
    
    class CrowdManager {
        +AddAgent()
        +RemoveAgent()
        +SetCrowdTarget()
    }
    
    class CrowdAgent {
        +SetTargetPosition()
        +SetTargetVelocity()
        +GetAgentState()
        +HasArrived()
    }
    
    class Obstacle {
        +SetRadius()
        +SetHeight()
    }
    
    class NavArea {
        +SetAreaID()
        +SetCost()
    }
    
    class OffMeshConnection {
        +SetEndPoint()
        +SetBidirectional()
        +SetRadius()
    }
```

Sources: [Source/Urho3D/Navigation/NavigationMesh.h](), [Source/Urho3D/Navigation/CrowdAgent.h](), [Source/Urho3D/Navigation/CrowdManager.h](), [Source/Urho3D/Navigation/DynamicNavigationMesh.h](), [Source/Urho3D/Navigation/Obstacle.h]()

### NavigationMesh

The `NavigationMesh` component is the foundation of the navigation system, providing pathfinding capabilities in 3D environments. It can be built for a scene, allowing agents to navigate through complex environments.

Key features:
- Built on Detour/Recast navigation libraries
- Tile-based architecture for efficient memory usage
- Customizable agent parameters (height, radius, climbing ability)
- Supports pathfinding queries, raycasts, and spatial queries
- Visualization of navigation data for debugging

```mermaid
flowchart TD
    subgraph "NavigationMesh API"
        Build["Build()"]
        BuildArea["Build(BoundingBox)"]
        FindPath["FindPath()"]
        FindNearest["FindNearestPoint()"]
        MoveAlong["MoveAlongSurface()"]
        GetRandom["GetRandomPoint()"]
    end
    
    subgraph "Integration Points"
        DrawDebug["DrawDebugGeometry()"]
        Events["NavigationEvents"]
        QueryFilter["QueryFilter Parameters"]
    end
    
    Build --> Events
    BuildArea --> Events
    FindPath --> QueryFilter
    FindNearest --> QueryFilter
    MoveAlong --> QueryFilter
    GetRandom --> QueryFilter
```

Sources: [Source/Urho3D/Navigation/NavigationMesh.cpp](), [Source/Urho3D/Navigation/NavigationMesh.h]()

The `NavigationMesh` supports various configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| Tile Size | Size of navigation mesh tiles | 128 |
| Cell Size | Size of voxel cells used during mesh building | 0.3 |
| Cell Height | Height of voxel cells | 0.2 |
| Agent Height | Minimum ceiling height for the agent | 2.0 |
| Agent Radius | Horizontal radius of the agent | 0.6 |
| Agent Max Climb | Maximum height the agent can climb | 0.9 |
| Agent Max Slope | Maximum walkable slope angle in degrees | 45.0 |
| Region Min Size | Minimum region size for navigation mesh | 8.0 |
| Region Merge Size | Regions smaller than this are merged | 20.0 |
| Edge Max Error | Maximum error for edge simplification | 1.3 |

Sources: [Source/Urho3D/Navigation/NavigationMesh.cpp:52-63]()

### Dynamic Navigation Mesh

The `DynamicNavigationMesh` extends the base navigation mesh with runtime update capabilities, allowing for dynamic obstacles and environment changes.

Key features:
- Real-time updates to the navigation mesh
- Support for adding/removing obstacles dynamically
- Tile streaming for large environments
- Integration with the physics system for automatic mesh updates

```mermaid
sequenceDiagram
    participant App as Application
    participant DNM as DynamicNavigationMesh
    participant TileCache as DetourTileCache
    participant Obs as Obstacle
    
    App->>DNM: Build()
    DNM->>TileCache: Initialize
    
    App->>Obs: Create obstacle
    Obs->>DNM: AddObstacle()
    DNM->>TileCache: AddObstacle()
    TileCache-->>DNM: Mark tiles dirty
    
    App->>DNM: Update()
    DNM->>TileCache: BuildNavMeshTilesAt()
    TileCache-->>DNM: Rebuild affected tiles
    
    Note over App,TileCache: Navigation mesh updates dynamically
```

Sources: [Source/Urho3D/Navigation/DynamicNavigationMesh.cpp](), [Source/Urho3D/Navigation/DynamicNavigationMesh.h]()

### Crowd Navigation

The crowd navigation system, built on DetourCrowd, provides high-level pathfinding and local steering for groups of agents.

#### CrowdManager

The `CrowdManager` component centralizes crowd simulation functionality:
- Manages multiple agents in a shared environment
- Handles obstacle avoidance between agents
- Provides query filter types for different agent capabilities
- Optimizes pathfinding operations for multiple agents

#### CrowdAgent

The `CrowdAgent` component represents an individual agent in the crowd:
- Follows paths calculated by the crowd manager
- Supports different navigation qualities (LOW, MEDIUM, HIGH)
- Offers multiple navigation pushiness options (LOW, MEDIUM, HIGH, NONE)
- Provides events for position updates, state changes, and failures

Agent states:
- INVALID: Agent is not in a valid state
- WALKING: Agent is traversing a normal navigation mesh
- OFFMESH: Agent is traversing an off-mesh connection

Target states:
- NONE: No target set
- FAILED: Failed to reach target
- VALID: Valid target set
- REQUESTING: Requesting a path
- WAITINGFORQUEUE: Waiting in the request queue
- WAITINGFORPATH: Waiting for path computation
- VELOCITY: Using velocity for movement

```mermaid
flowchart LR
    subgraph "CrowdManager"
        CM["CrowdManager"]
        Crowd["DetourCrowd"]
        NavMesh["NavigationMesh"]
        Filter["QueryFilter"]
        AvoidParams["ObstacleAvoidanceParams"]
    end
    
    subgraph "Agents"
        Agent1["CrowdAgent"]
        Agent2["CrowdAgent"]
        Agent3["CrowdAgent"]
    end
    
    CM --> Crowd
    CM --> NavMesh
    Crowd --> Filter
    Crowd --> AvoidParams
    
    Agent1 --> CM
    Agent2 --> CM
    Agent3 --> CM
    
    CM -- "UpdateNodePosition" --> Agent1
    CM -- "UpdateNodePosition" --> Agent2
    CM -- "UpdateNodePosition" --> Agent3
```

Sources: [Source/Urho3D/Navigation/CrowdManager.cpp](), [Source/Urho3D/Navigation/CrowdAgent.cpp](), [Source/Urho3D/Navigation/CrowdAgent.h:14-52]()

### Navigation Obstacles

The `Obstacle` component allows dynamic modification of the navigation mesh:
- Cylindrical shape defined by radius and height
- Can be added/removed at runtime
- Automatically updates affected navigation tiles
- Integrates with scene node transformations

Sources: [Source/Urho3D/Navigation/Obstacle.cpp](), [Source/Urho3D/Navigation/Obstacle.h]()

### OffMesh Connections

`OffMeshConnection` components create custom connections in the navigation mesh:
- Connect areas that aren't automatically connected
- Support for one-way or bidirectional connections
- Useful for ladders, jumps, teleports, etc.
- Can be visualized in debug mode

Sources: [bin/Data/Scripts/39_CrowdNavigation.as:246-265]()

### Navigation Events

The navigation system provides a rich set of events to respond to changes:

| Event | Description |
|-------|-------------|
| E_NAVIGATION_MESH_REBUILT | Navigation mesh has been completely rebuilt |
| E_NAVIGATION_AREA_REBUILT | A specific area of the navigation mesh has been rebuilt |
| E_NAVIGATION_TILE_ADDED | A new tile has been added to the navigation mesh |
| E_NAVIGATION_TILE_REMOVED | A tile has been removed from the navigation mesh |
| E_CROWD_AGENT_FORMATION | Called when positioning agents in a formation |
| E_CROWD_AGENT_REPOSITION | Called when an agent has been repositioned |
| E_CROWD_AGENT_STATE_CHANGED | Called when an agent's state has changed |
| E_CROWD_AGENT_FAILURE | Called when an agent fails to reach its target |

Sources: [Source/Urho3D/Navigation/NavigationEvents.h]()

## Physics System

Urho3D offers a comprehensive physics system with both 3D and 2D capabilities. The physics system is modular and can be disabled during build if not needed.

```mermaid
flowchart TD
    subgraph "Physics3D"
        PW["PhysicsWorld"]
        RB["RigidBody"]
        CS["CollisionShape"]
        RV["RaycastVehicle"]
    end
    
    subgraph "Physics2D"
        P2["Physics2D"]
        RB2["RigidBody2D"]
        CS2["CollisionShape2D"]
    end
    
    subgraph "Integration"
        Component["Component"]
        Scene["Scene"]
        Event["EventSystem"]
    end
    
    Component --> PW
    Component --> RB
    Component --> CS
    Component --> RV
    Component --> P2
    Component --> RB2
    Component --> CS2
    
    Scene --> PW
    Scene --> P2
    
    PW --> Event
    P2 --> Event
    
    PW --> RB
    RB --> CS
    PW --> RV
    
    P2 --> RB2
    RB2 --> CS2
```

Key features:
- Built on Bullet Physics for 3D simulation
- Box2D integration for 2D physics
- Rigid body dynamics with multiple body types
- Various collision shapes (box, sphere, cylinder, etc.)
- Constraints and joints
- Raycast vehicle simulation
- Event-based collision callbacks

Sources: [Source/Urho3D/Engine/Engine.cpp:34-40]()

## Networking

The engine includes a networking system that supports client-server architecture and various network operations.

Key features:
- Client-server model with support for multiple clients
- Network message serialization
- Remote event system
- Network prioritization for bandwidth optimization
- Network state replication
- Support for package caching to optimize downloads

Sources: [Source/Urho3D/Engine/Engine.cpp:28-30](), [Source/Urho3D/Engine/Engine.cpp:322-325]()

## Database Support

Urho3D includes database functionality for persistent data storage.

Features:
- ODBC database connectivity
- SQL query execution
- Database result handling
- Transaction support

Sources: [Source/Urho3D/Engine/Engine.cpp:31-33]()

## Inverse Kinematics (IK)

The engine provides inverse kinematics functionality for character animation.

Features:
- Solver-based IK for skeletal animations
- Effector and constraint systems
- Integration with the animation system
- Support for humanoid and non-humanoid skeletons

Sources: [Source/Urho3D/Engine/Engine.cpp:22-24](), [Source/Urho3D/Engine/Engine.cpp:131-132]()

## 2D Graphics and Physics

Urho3D includes dedicated 2D functionality via the Urho2D module.

Features:
- Sprite and sprite sheet rendering
- 2D physics via Box2D integration
- Tile maps and particle systems
- 2D animation support
- 2D path finding

Sources: [Source/Urho3D/Engine/Engine.cpp:46-48](), [Source/Urho3D/Engine/Engine.cpp:209-211]()

## Conditional Feature Compilation

Advanced features in Urho3D can be selectively enabled or disabled during compilation using preprocessor definitions.

```mermaid
flowchart TD
    subgraph "Engine Optional Features"
        direction TB
        Engine["Engine Core"]
        
        subgraph "URHO3D_NAVIGATION"
            NavMesh["NavigationMesh"]
            DynNavMesh["DynamicNavigationMesh"]
            CrowdManager["CrowdManager"]
        end
        
        subgraph "URHO3D_PHYSICS"
            Physics["PhysicsWorld"]
            RigidBody["RigidBody"]
            Vehicle["RaycastVehicle"]
        end
        
        subgraph "URHO3D_NETWORK"
            Network["Network"]
        end
        
        subgraph "URHO3D_DATABASE"
            Database["Database"]
        end
        
        subgraph "URHO3D_IK"
            IK["IK"]
        end
        
        subgraph "URHO3D_URHO2D"
            Urho2D["Urho2D"]
        end
    end
    
    Engine --> NavMesh
    Engine --> Physics
    Engine --> Network
    Engine --> Database
    Engine --> IK
    Engine --> Urho2D
```

The features that can be conditionally compiled include:
- `URHO3D_NAVIGATION`: Navigation system (NavigationMesh, CrowdAgent, etc.)
- `URHO3D_PHYSICS`: 3D physics support
- `URHO3D_PHYSICS2D`: 2D physics support (part of Urho2D)
- `URHO3D_NETWORK`: Networking capabilities
- `URHO3D_DATABASE`: Database functionality
- `URHO3D_IK`: Inverse kinematics
- `URHO3D_URHO2D`: 2D rendering and physics

Sources: [Source/Urho3D/Engine/Engine.cpp:22-48](), [Source/Urho3D/Engine/Engine.cpp:127-144]()

## Usage Examples

### Navigation System Example

Here's a simplified example of setting up a navigation system based on the provided sample code:

1. Create a navigation mesh:
```cpp
auto* navMesh = scene_->CreateComponent<DynamicNavigationMesh>();
navMesh->SetCellSize(0.3f);
navMesh->SetCellHeight(0.2f);
navMesh->SetAgentHeight(2.0f);
navMesh->SetAgentRadius(0.6f);
scene_->CreateComponent<Navigable>();  // Mark all geometry as navigable
navMesh->Build();  // Build the navigation mesh
```

2. Set up a crowd manager and agent:
```cpp
auto* crowdManager = scene_->CreateComponent<CrowdManager>();
Node* agentNode = scene_->CreateChild("Agent");
auto* agent = agentNode->CreateComponent<CrowdAgent>();
agent->SetHeight(2.0f);
agent->SetRadius(0.5f);
agent->SetMaxSpeed(3.0f);
```

3. Move an agent to a destination:
```cpp
Vector3 destination = /* target position */;
agent->SetTargetPosition(destination);
```

4. Handle agent events:
```cpp
SubscribeToEvent(E_CROWD_AGENT_REPOSITION, URHO3D_HANDLER(MyClass, HandleAgentReposition));
SubscribeToEvent(E_CROWD_AGENT_FAILURE, URHO3D_HANDLER(MyClass, HandleAgentFailure));

void HandleAgentReposition(StringHash eventType, VariantMap& eventData)
{
    Node* node = static_cast<Node*>(eventData[CrowdAgentReposition::P_NODE].GetPtr());
    Vector3 position = eventData[CrowdAgentReposition::P_POSITION].GetVector3();
    Vector3 velocity = eventData[CrowdAgentReposition::P_VELOCITY].GetVector3();
    // Update character animation based on velocity
}
```

Sources: [bin/Data/Scripts/39_CrowdNavigation.as](), [Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp]()

### Dynamic Obstacles Example

Adding and removing obstacles at runtime:

```cpp
// Create an obstacle
Node* obstacleNode = scene_->CreateChild("Obstacle");
obstacleNode->SetPosition(Vector3(10.0f, 0.0f, 10.0f));
auto* obstacle = obstacleNode->CreateComponent<Obstacle>();
obstacle->SetRadius(2.0f);
obstacle->SetHeight(4.0f);

// Remove an obstacle later
obstacleNode->Remove();  // The navigation mesh updates automatically
```

Sources: [bin/Data/Scripts/39_CrowdNavigation.as:212-227](), [Source/Samples/39_CrowdNavigation/CrowdNavigation.cpp:142-144]()

### Off-Mesh Connections Example

Creating connections between different areas of the navigation mesh:

```cpp
// Create start and end points for the connection
Node* startNode = scene_->CreateChild("ConnectionStart");
startNode->SetPosition(Vector3(10.0f, 0.0f, 0.0f));
Node* endNode = scene_->CreateChild("ConnectionEnd");
endNode->SetPosition(Vector3(10.0f, 5.0f, 0.0f));  // Higher elevation

// Create the connection component
auto* connection = startNode->CreateComponent<OffMeshConnection>();
connection->SetEndPoint(endNode);
connection->SetRadius(1.0f);
connection->SetBidirectional(true);  // Can be traversed in both directions
```

Sources: [bin/Data/Scripts/39_CrowdNavigation.as:246-265]()

## Conclusion

Urho3D provides a rich set of advanced features that extend the core engine functionality for specialized purposes. The navigation system is particularly comprehensive, offering solutions for pathfinding, crowd simulation, and dynamic environment updates. Other advanced features like physics, networking, and database support further enhance the engine's capabilities for different types of applications.

These advanced features are designed to be modular, allowing developers to include only what they need for their specific projects. Many features can be conditionally compiled, optimizing the engine's footprint for different use cases.