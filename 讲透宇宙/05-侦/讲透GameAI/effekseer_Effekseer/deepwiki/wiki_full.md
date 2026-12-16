# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- CMakeLists.txt
- Dev/CMakeLists.txt
- Dev/Cpp/3rdParty/flatbuffers/include/flatbuffers/stl_emulation.h
- Dev/Cpp/CMakeLists.txt
- Dev/Cpp/EditorCommon/GUI/MainWindow.cpp
- Dev/Cpp/Effekseer/CMakeLists.txt
- Dev/Cpp/Effekseer/Effekseer.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Base.Pre.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.h
- Dev/Cpp/EffekseerMaterialEditor/CMakeLists.txt
- Dev/Cpp/Test/CMakeLists.txt
- Dev/Cpp/Viewer/3D/EffectRenderer.cpp
- Dev/Cpp/Viewer/3D/EffectRenderer.h
- Dev/Cpp/Viewer/CMakeLists.txt
- Dev/Cpp/Viewer/DynamicLinkLibrary.h
- Dev/Editor/EffekseerCore/Binary/Exporter.cs
- Dev/Editor/EffekseerCore/Core.cs
- Dev/Editor/EffekseerCore/packages.config
- Dev/Editor/EffekseerCoreGUI/swig/EffectRecorder.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffectRenderer.cs
- Dev/Editor/EffekseerCoreGUI/swig/ViewerEffectBehavior.cs
- Dev/build.Linux.sh
- Dev/clean.sh
- Docker/Ubuntu/Dockerfile
- Examples/CustomAsyncLoader/CMakeLists.txt
- Examples/CustomLoader/CMakeLists.txt
- Examples/Distortion/CMakeLists.txt
- Examples/NetworkClient/CMakeLists.txt
- Examples/NetworkServer/CMakeLists.txt
- Examples/OpenGL/CMakeLists.txt
- Examples/SortHandle/CMakeLists.txt
- Examples/Trigger/CMakeLists.txt
- LICENSE_TOOL
- README.md
- Tool/EffekseerLauncher/build_windows.bat
- build.py
- docs/Development/HowToBuild.md
- release_tool.py

</details>



## Purpose and Scope

Effekseer is a particle effect editing tool designed primarily for game development. It consists of two major subsystems: a **C#/.NET editor application** for designing particle effects and a **C++ runtime engine** for playing those effects in applications. This page provides a high-level overview of the entire system architecture, component relationships, and data flow.

For detailed information about specific subsystems, see:
- Runtime engine internals: [Runtime Engine](#2)
- Editor implementation: [Editor Applications](#3)
- Build system and infrastructure: [Build System and Infrastructure](#5)

**Sources**: [README.md:1-108](), [Dev/Editor/EffekseerCore/Core.cs:1-50](), [Dev/Cpp/Effekseer/Effekseer.h:1-57]()

## What is Effekseer

Effekseer is a particle effect system that enables designers, not just programmers, to create and edit visual effects. The workflow consists of:

1. **Designing effects** in the Effekseer editor (C#/.NET application)
2. **Exporting** effects to `.efkefc` binary format
3. **Playing effects** in games/applications via the runtime library (C++)

The system supports real-time preview during editing through a native C++ viewer integrated with the C# editor via SWIG bindings.

**Key features**:
- Visual node-based effect editing
- Material editor with custom shader support
- Multi-platform runtime with 6 graphics API backends
- Network-based live effect reloading for development

**Sources**: [README.md:1-26](), [Dev/Editor/EffekseerCore/Core.cs:12-60]()

## System Architecture

```mermaid
graph TB
    subgraph "Editor Environment (C# / .NET 9.0)"
        EffekseerExe["Effekseer.exe<br/>Main Editor Application"]
        CoreDLL["EffekseerCore.dll<br/>Core.Root (NodeRoot tree)<br/>Binary.Exporter"]
        CoreGUIDLL["EffekseerCoreGUI.dll<br/>UI Components"]
        MaterialEditorExe["MaterialEditor.exe<br/>Node-based Material Editor"]
    end
    
    subgraph "Editor-Runtime Bridge (SWIG)"
        SwigBindings["SWIG Generated Bindings<br/>Native.cs<br/>EffekseerNativePINVOKE.cs<br/>GUIManager.cs"]
    end
    
    subgraph "Native Viewer (C++)"
        GUIManager["efk::GUIManager<br/>ImGui integration"]
        EffectRenderer["EffectRenderer<br/>3D preview"]
        ViewerDLL["Viewer.dll/so<br/>Graphics abstraction"]
    end
    
    subgraph "Runtime Engine (C++)"
        ManagerClass["Effekseer::Manager<br/>Effect playback controller"]
        EffectClass["Effekseer::Effect<br/>LoadBody() from binary<br/>Resource paths storage"]
        SettingClass["Effekseer::Setting<br/>Resource loaders<br/>Coordinate system"]
        InstanceSystem["Instance Hierarchy<br/>InstanceGlobal<br/>InstanceContainer<br/>InstanceGroup"]
    end
    
    subgraph "Rendering Backends (C++)"
        RendererGL["EffekseerRendererGL"]
        RendererDX11["EffekseerRendererDX11"]
        RendererDX9["EffekseerRendererDX9"]
        RendererDX12["EffekseerRendererDX12<br/>(via LLGI)"]
        RendererVulkan["EffekseerRendererVulkan<br/>(via LLGI)"]
        RendererMetal["EffekseerRendererMetal<br/>(via LLGI)"]
    end
    
    BinaryFile["Binary Format<br/>.efkefc files<br/>Header: 'SKFE'<br/>Resource paths<br/>Node hierarchy"]
    
    EffekseerExe --> CoreDLL
    EffekseerExe --> CoreGUIDLL
    MaterialEditorExe --> CoreDLL
    CoreGUIDLL --> SwigBindings
    SwigBindings --> GUIManager
    SwigBindings --> EffectRenderer
    GUIManager --> ViewerDLL
    EffectRenderer --> ViewerDLL
    
    CoreDLL -->|"Binary.Exporter.Export()"| BinaryFile
    
    BinaryFile -->|"Effect::Create()"| EffectClass
    EffectClass --> SettingClass
    ManagerClass --> EffectClass
    ManagerClass --> InstanceSystem
    
    ManagerClass --> RendererGL
    ManagerClass --> RendererDX11
    ManagerClass --> RendererDX9
    ManagerClass --> RendererDX12
    ManagerClass --> RendererVulkan
    ManagerClass --> RendererMetal
```

**Figure 1: Complete System Architecture with Code Entities**

The architecture divides into four distinct layers:

1. **Editor Environment**: C# applications (`Effekseer.exe`, `MaterialEditor.exe`) using `EffekseerCore.dll` for data management and `EffekseerCoreGUI.dll` for UI
2. **Native Bridge**: SWIG-generated P/Invoke bindings enable C# to call native C++ viewer code
3. **Viewer Integration**: Native libraries (`Viewer.dll`, `efk::GUIManager`) provide real-time preview and recording
4. **Runtime Engine**: Pure C++ library (`Effekseer::Manager`, `Effekseer::Effect`) for effect playback with multiple renderer backends

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:1-60](), [Dev/Cpp/Effekseer/Effekseer.h:1-57](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h:1-107](), [CMakeLists.txt:1-510]()

## Supported Platforms and Graphics APIs

Effekseer supports multiple platforms and graphics APIs through a modular renderer architecture:

| Graphics API | Implementation | Architecture | Platform Support |
|-------------|----------------|--------------|-----------------|
| OpenGL | `EffekseerRendererGL` | Direct | Windows, Linux, macOS, WebGL |
| DirectX 9 | `EffekseerRendererDX9` | Direct | Windows |
| DirectX 11 | `EffekseerRendererDX11` | Direct | Windows |
| DirectX 12 | `EffekseerRendererDX12` | via LLGI | Windows |
| Vulkan | `EffekseerRendererVulkan` | via LLGI | Windows, Linux, Android |
| Metal | `EffekseerRendererMetal` | via LLGI | macOS, iOS |

**LLGI (Low-Level Graphics Interface)** is an abstraction layer used for modern APIs (DX12, Vulkan, Metal) that handles resource management, command buffers, and shader compilation (including SPIR-V via glslang).

**Build system**: CMake-based, with platform-specific configurations. The root `CMakeLists.txt` orchestrates builds for all components.

**Sources**: [README.md:29-40](), [CMakeLists.txt:35-96](), [Dev/Cpp/CMakeLists.txt:1-198]()

## Data Flow Pipeline

```mermaid
sequenceDiagram
    participant Designer as Effect Designer
    participant EditorCore as EffekseerCore<br/>Core.Root (NodeRoot)
    participant BinaryExporter as Binary.Exporter<br/>(C#)
    participant FileSystem as .efkefc File
    participant EffectLoader as Effect::Create<br/>(C++)
    participant Manager as Manager<br/>(C++)
    participant Renderer as Renderer Backend
    
    Designer->>EditorCore: Edit effect<br/>(node tree, parameters)
    Designer->>BinaryExporter: Save/Export
    
    Note over BinaryExporter: Serialize order:<br/>1. Textures<br/>2. Sounds<br/>3. Models<br/>4. Materials<br/>5. Curves<br/>6. Dynamic params<br/>7. Node tree
    
    BinaryExporter->>FileSystem: Write binary<br/>Header: "SKFE"<br/>Version: 1810<br/>Resource paths<br/>Node hierarchy
    
    Note over FileSystem: Only resource paths stored,<br/>not actual resource data
    
    Designer->>Manager: Load effect at runtime
    Manager->>EffectLoader: Effect::Create(path)
    EffectLoader->>FileSystem: Read .efkefc
    FileSystem-->>EffectLoader: Binary data
    
    EffectLoader->>EffectLoader: LoadBody()<br/>Parse structure<br/>Build EffectNode tree
    
    EffectLoader->>EffectLoader: OnLoadingResource()<br/>Load actual textures/models<br/>via resource loaders
    
    EffectLoader-->>Manager: EffectRef
    Manager->>Manager: Play(effect)<br/>Create instances
    Manager->>Renderer: Draw(instances)
```

**Figure 2: Data Flow from Editor to Runtime**

**Key stages**:

1. **Editing**: Designer manipulates `Core.Root` (a `NodeRoot` tree) in the C# editor
2. **Export**: `Binary.Exporter.Export()` serializes the tree to `.efkefc` binary format (version 1810)
3. **Runtime Loading**: 
   - `Effect::Create()` reads the binary via `EffectImplemented::LoadBody()`
   - Only resource **paths** are stored in binary; actual resources loaded via `Setting` loaders
   - Returns an `EffectRef` to the Manager
4. **Playback**: `Manager::Play()` creates instance hierarchies and dispatches to renderers

**Sources**: [Dev/Editor/EffekseerCore/Binary/Exporter.cs:1-90](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:36-302](), [Dev/Editor/EffekseerCore/Core.cs:616-717]()

## Core Components

### Editor Components (C#)

| Class | File | Purpose |
|-------|------|---------|
| `Core` | `EffekseerCore/Core.cs` | Static manager for editor state, `Core.Root` contains the node tree |
| `Data.NodeRoot` | `EffekseerCore/Core.cs` | Root of effect hierarchy, contains child nodes |
| `Binary.Exporter` | `Binary/Exporter.cs` | Serializes effects to `.efkefc` binary format |
| `Command.CommandManager` | Referenced in Core | Undo/redo system for editor operations |

The editor uses a static `Core` class that manages:
- `Core.Root`: The current effect's node tree (`NodeRoot`)
- `Core.SelectedNode`: Currently selected node in UI
- `Core.StartFrame`/`Core.EndFrame`: Playback range
- `Core.EffectBehavior`: Global effect settings

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:12-240]()

### Runtime Components (C++)

| Class | File | Purpose |
|-------|------|---------|
| `Manager` / `ManagerImplemented` | `Effekseer/Effekseer.Manager.h` | Central controller for playing effects |
| `Effect` / `EffectImplemented` | `Effekseer/Effekseer.Effect.h` | Effect data container, loads from binary |
| `Setting` | `Effekseer/Effekseer.Setting.h` | Configuration with resource loaders |
| `Instance` | `Effekseer.Instance.cpp` | Individual particle instance |
| `InstanceGlobal` | `Effekseer.InstanceGlobal.h` | Shared state per effect instance |
| `EffectNode` | Referenced in Effect | Base class for node types (Sprite, Ribbon, Ring, Model, Track) |

**Manager** is the primary API for applications:
```cpp
Manager::Create(maxInstances)    // Create manager
Manager::Play(effect, position)  // Play effect
Manager::Update(deltaFrame)       // Update all effects
Manager::Draw(drawParameter)      // Render all effects
```

**Effect** loads and stores effect data:
```cpp
Effect::Create(manager, data, size)  // Load from binary
Effect::Reload(...)                   // Reload for live editing
```

**Sources**: [Dev/Cpp/Effekseer/Effekseer.h:1-57](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h:1-107](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h:1-202](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.h:1-200]()

## Binary Format Structure

The `.efkefc` file format has this structure (as of version 1810):

```mermaid
graph LR
    Header["Header<br/>'SKFE' (4 bytes)"]
    Version["Version<br/>(int32, 1810)"]
    Textures["Color Textures<br/>(count + paths)"]
    NormalTex["Normal Textures<br/>(count + paths)"]
    DistortTex["Distortion Textures<br/>(count + paths)"]
    Sounds["Sounds<br/>(count + paths)"]
    Models["Models<br/>(count + paths)"]
    Materials["Materials<br/>(count + paths)"]
    Curves["Curves<br/>(count + paths)"]
    DynamicParams["Dynamic Parameters<br/>(count + data)"]
    NodeTree["Node Tree<br/>(recursive structure)"]
    
    Header --> Version
    Version --> Textures
    Textures --> NormalTex
    NormalTex --> DistortTex
    DistortTex --> Sounds
    Sounds --> Models
    Models --> Materials
    Materials --> Curves
    Curves --> DynamicParams
    DynamicParams --> NodeTree
```

**Figure 3: Binary File Structure**

- **Header validation**: First 4 bytes must be 'SKFE' (reversed as 'EFKS' in memory)
- **Version**: Binary format version (1810 = latest)
- **Resource sections**: Only store UTF-16 **paths** to external files, not the actual data
- **Node tree**: Serialized recursively with type-specific parameters for each node

The runtime loads actual resources (textures, models, etc.) on-demand via `Setting` loaders, enabling resource sharing and delayed loading.

**Sources**: [Dev/Editor/EffekseerCore/Binary/Exporter.cs:65-90](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:304-400]()

## Integration Model

Applications integrate Effekseer through three steps:

1. **Initialize Manager with renderers**:
```cpp
auto manager = Effekseer::Manager::Create(8000);
manager->SetSpriteRenderer(spriteRenderer);
manager->SetCoordinateSystem(CoordinateSystem::RH);
```

2. **Load and play effects**:
```cpp
auto effect = Effekseer::Effect::Create(manager, u"effect.efkefc");
auto handle = manager->Play(effect, 0, 0, 0);
```

3. **Update and render each frame**:
```cpp
manager->Update(deltaTime);
manager->Draw(drawParameter);
```

The manager abstracts all rendering backends through the `Backend::GraphicsDevice` interface, allowing applications to remain renderer-agnostic.

**Network live-reload**: Effekseer includes an optional network module (`Effekseer::Server`, `Effekseer::Client`) for live effect reloading during development.

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h:56-200](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:263-302]()

## Build and Deployment

The project uses **CMake** as its build system with a Python build script (`build.py`) that orchestrates the complete build:

1. **C++ runtime and viewer**: Built via CMake for all platforms
2. **C# editor**: Built via `dotnet build` (.NET 9.0)
3. **SWIG bindings**: Generated during CMake build for editor-viewer bridge

**CI/CD**: GitHub Actions (`.github/workflows/build.yml`) builds for Windows, Linux, and macOS on every commit, running tests and generating release artifacts.

**Output structure**:
```
Dev/release/
├── Effekseer.exe           (Editor)
├── MaterialEditor.exe      (Material editor)
├── Viewer.dll/so           (Native viewer)
├── EffekseerCore.dll       (Core library)
└── tools/                  (Resource converters)
```

**Sources**: [CMakeLists.txt:1-510](), [build.py:1-200](), [.github/workflows/build.yml:1-252](), [docs/Development/HowToBuild.md:1-122]()

---

# Page: Runtime Engine

# Runtime Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Effekseer/Effekseer.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Base.Pre.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeModel.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeModel.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRibbon.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRibbon.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRing.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRing.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeSprite.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeSprite.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeTrack.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeTrack.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.h
- Dev/Cpp/Viewer/3D/EffectRenderer.cpp
- Dev/Cpp/Viewer/3D/EffectRenderer.h
- Dev/Editor/EffekseerCore/Binary/Exporter.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffectRecorder.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffectRenderer.cs
- Dev/Editor/EffekseerCoreGUI/swig/ViewerEffectBehavior.cs

</details>



## Purpose and Scope

The Runtime Engine is the C++ core library responsible for playing back and rendering particle effects at runtime. It loads binary effect files (`.efkefc`) exported from the editor, manages the lifecycle of particle instances, and dispatches rendering commands to platform-specific backends.

This page provides an architectural overview of the runtime engine components. For detailed information:
- Effect playback control and resource management: see [Manager and Effect Core](#2.1)
- Particle instance lifecycle and memory pooling: see [Instance Lifecycle and Memory Management](#2.2)
- Effect node types and rendering pipeline: see [EffectNode Types and Rendering Pipeline](#2.3)
- Platform-specific rendering implementations: see [Renderer Backend Implementations](#2.4)
- Graphics abstraction layer for the viewer: see [Graphics Device Abstraction](#2.5)

For information about the editor that produces effect files, see [Editor Applications](#3).

**Sources**: [Dev/Cpp/Effekseer/Effekseer.h:1-57]()

## System Architecture

The runtime engine follows a layered architecture separating effect data, playback control, particle instances, and rendering:

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Playback Management Layer"
        Manager["Manager<br/>(ManagerImplemented)<br/>Handle: Play/Stop/Update<br/>Files: Effekseer.Manager.cpp/h"]
        Setting["Setting<br/>Resource Loaders<br/>Coordinate System<br/>Files: Effekseer.Setting.cpp/h"]
    end
    
    subgraph "Effect Data Layer"
        Effect["Effect<br/>(EffectImplemented)<br/>Binary loader<br/>Resource container<br/>Files: Effekseer.Effect.cpp/h"]
        EffectNode["EffectNode<br/>(EffectNodeImplemented)<br/>Node tree structure<br/>Files: Effekseer.EffectNode.cpp/h"]
    end
    
    subgraph "Instance Runtime Layer"
        InstanceGlobal["InstanceGlobal<br/>Per-effect state<br/>Dynamic params<br/>Files: Effekseer.InstanceGlobal.cpp/h"]
        InstanceContainer["InstanceContainer<br/>Per-node organization<br/>Files: Effekseer.InstanceContainer.cpp/h"]
        InstanceGroup["InstanceGroup<br/>Timing-based batching<br/>Files: Effekseer.InstanceGroup.cpp/h"]
        Instance["Instance<br/>Individual particle<br/>Transform/Lifecycle<br/>Files: Effekseer.Instance.cpp/h"]
    end
    
    subgraph "Rendering Backends"
        SpriteRenderer["SpriteRenderer"]
        RibbonRenderer["RibbonRenderer"]
        RingRenderer["RingRenderer"]
        ModelRenderer["ModelRenderer"]
        TrackRenderer["TrackRenderer"]
    end
    
    App --> Manager
    Manager --> Setting
    Manager --> Effect
    Manager --> InstanceGlobal
    
    Effect --> EffectNode
    
    InstanceGlobal --> InstanceContainer
    InstanceContainer --> InstanceGroup
    InstanceGroup --> Instance
    
    Manager --> SpriteRenderer
    Manager --> RibbonRenderer
    Manager --> RingRenderer
    Manager --> ModelRenderer
    Manager --> TrackRenderer
```

**Sources**: [Dev/Cpp/Effekseer/Effekseer.h:1-57](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h:19-489](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:1-490]()

## Core Components

### Manager

`Manager` (implemented as `ManagerImplemented`) is the primary interface for applications. It controls effect playback and maintains active effect instances.

**Key Responsibilities**:
- Loading effects via `Effect::Create()`
- Playing effects via `Play()` returning a `Handle`
- Updating particle simulations via `Update()`
- Dispatching rendering via `Draw()`
- Managing worker threads for parallel updates

**Key Classes**:
- `Manager` - abstract interface [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h:56-548]()
- `ManagerImplemented` - concrete implementation [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:19-490]()
- `Manager::DrawSet` - internal structure tracking active effects [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:27-116]()

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1-2767](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:1-490]()

### Effect

`Effect` (implemented as `EffectImplemented`) is a container for effect data loaded from binary `.efkefc` files. It stores resource references and the node tree hierarchy.

**Key Responsibilities**:
- Binary format parsing (header 'SKFE' + version)
- Resource path storage (textures, models, materials, curves)
- EffectNode tree construction
- Dynamic parameter definitions

**Loading Pipeline**:
1. `Effect::Create()` calls `EffectFactory::OnLoading()`
2. `EffectImplemented::LoadBody()` parses binary structure
3. `EffectFactory::OnLoadingResource()` loads actual GPU resources

**Key Classes**:
- `Effect` - abstract interface [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h:229-478]()
- `EffectImplemented` - concrete implementation [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h:100-280]()
- `EffectFactory` - binary loader [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h:112-222]()

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:1-1092](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h:1-280]()

### Instance Hierarchy

The instance system uses a five-level hierarchy optimized for memory locality and cache efficiency:

```mermaid
graph TB
    IG["InstanceGlobal<br/>Shared per-effect state<br/>Files: Effekseer.InstanceGlobal.cpp/h"]
    IC["InstanceContainer<br/>Per-node organization<br/>Files: Effekseer.InstanceContainer.cpp/h"]
    IGr["InstanceGroup<br/>Timing-based batch<br/>Linked list<br/>Files: Effekseer.InstanceGroup.cpp/h"]
    I["Instance<br/>Single particle<br/>Transform, color, UV<br/>Files: Effekseer.Instance.cpp/h"]
    ICh["InstanceChunk<br/>Memory pool<br/>Generation 0-19<br/>Files: Effekseer.InstanceChunk.h"]
    
    IG --> |"owns root"| IC
    IC --> |"contains"| IGr
    IC --> |"has children"| IC
    IGr --> |"linked list"| IGr
    IGr --> |"contains"| I
    I --> |"linked list"| I
    ICh --> |"stores 32"| I
    
    Manager["Manager"] --> |"pools by generation"| ICh
```

**Hierarchy Levels**:
1. **InstanceGlobal**: Per-effect shared state (random seed, dynamic parameters, global color)
2. **InstanceContainer**: Per-node organization (matches EffectNode tree structure)
3. **InstanceGroup**: Timing-based batches (instances created in same frame)
4. **Instance**: Individual particle (transform, lifecycle, rendering data)
5. **InstanceChunk**: Memory pool (stores 32 instances, organized by generation 0-19)

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:88-1044](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h:1-299](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.h:1-145]()

### EffectNode Hierarchy

Effect nodes define particle behavior and rendering. The node tree is loaded from the binary and mirrors the editor's node hierarchy.

```mermaid
graph TB
    EffectNodeBase["EffectNode<br/>(EffectNodeImplemented)<br/>Abstract base<br/>Files: Effekseer.EffectNode.cpp/h"]
    
    NodeRoot["EffectNodeRoot<br/>Root node"]
    NodeSprite["EffectNodeSprite<br/>Billboard sprites<br/>Files: Effekseer.EffectNodeSprite.cpp/h"]
    NodeRibbon["EffectNodeRibbon<br/>Connected ribbons<br/>Files: Effekseer.EffectNodeRibbon.cpp/h"]
    NodeRing["EffectNodeRing<br/>Ring/disc shapes<br/>Files: Effekseer.EffectNodeRing.cpp/h"]
    NodeModel["EffectNodeModel<br/>3D model instances<br/>Files: Effekseer.EffectNodeModel.cpp/h"]
    NodeTrack["EffectNodeTrack<br/>Smoothed trails<br/>Files: Effekseer.EffectNodeTrack.cpp/h"]
    
    EffectNodeBase <|-- NodeRoot
    EffectNodeBase <|-- NodeSprite
    EffectNodeBase <|-- NodeRibbon
    EffectNodeBase <|-- NodeRing
    EffectNodeBase <|-- NodeModel
    EffectNodeBase <|-- NodeTrack
    
    NodeRoot --> |"children"| EffectNodeBase
```

**Node Parameters** (stored in `EffectNodeImplemented`):
- `CommonValues` - lifecycle, generation, removal timing
- `TranslationParam`, `RotationParam`, `ScalingParam` - transform parameters
- `GenerationLocation` - spawn method (point, line, sphere, circle, model)
- `RendererCommon` - material, textures, UV, fade, custom data
- `Sound` - audio playback parameters

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.cpp:1-730](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.h:1-623]()

## Effect Playback Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Mgr as Manager
    participant Eff as Effect
    participant IG as InstanceGlobal
    participant IC as InstanceContainer
    participant I as Instance
    participant Ren as Renderer
    
    App->>Mgr: Effect::Create(path)
    Mgr->>Eff: LoadBody(binary)
    Note over Eff: Parse node tree<br/>Load resources
    Eff-->>Mgr: EffectRef
    
    App->>Mgr: Play(effect, x, y, z)
    Mgr->>IG: new InstanceGlobal
    Mgr->>IC: CreateInstanceContainer(root)
    Note over IC: Recursively create<br/>child containers
    IC->>I: CreateRootInstance()
    Mgr-->>App: Handle
    
    loop Every Frame
        App->>Mgr: Update(deltaFrame)
        Mgr->>I: Update(deltaFrame)
        Note over I: UpdateTransform<br/>Apply physics<br/>Check lifecycle
        I->>I: GenerateChildrenIfRequired
        
        App->>Mgr: Draw(DrawParameter)
        Mgr->>I: Draw(next, index, userData)
        I->>Ren: Rendering(instance, next)
        Note over Ren: Emit draw calls
    end
    
    App->>Mgr: StopEffect(handle)
    Note over Mgr,I: Mark for removal<br/>GC after 2 frames
```

**Update Pipeline**:
1. `Manager::Update()` - advances time for all active effects [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1408-1584]()
2. `Instance::Update()` - updates individual particles [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:407-596]()
3. `Instance::UpdateTransform()` - computes matrices [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:627-839]()

**Rendering Pipeline**:
1. `Manager::Draw()` - filters visible effects [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1813-2019]()
2. `EffectNode::Rendering()` - dispatches to renderer [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.cpp:550-552]()
3. Type-specific renderer (Sprite/Ribbon/Ring/Model/Track) emits draw calls

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1-2767](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:1-1044]()

## File Organization

The runtime engine source is organized under `Dev/Cpp/Effekseer/`:

| Directory/File | Purpose |
|---------------|---------|
| `Effekseer.h` | Main public header aggregating all includes |
| `Effekseer/Effekseer.Manager.cpp/h` | Manager implementation and interface |
| `Effekseer/Effekseer.Effect.cpp/h` | Effect data container and loader |
| `Effekseer/Effekseer.Instance.cpp/h` | Particle instance implementation |
| `Effekseer/Effekseer.InstanceGlobal.cpp/h` | Per-effect shared state |
| `Effekseer/Effekseer.InstanceContainer.cpp/h` | Per-node instance organization |
| `Effekseer/Effekseer.InstanceGroup.cpp/h` | Timing-based instance batching |
| `Effekseer/Effekseer.InstanceChunk.h` | Memory pool for instances |
| `Effekseer/Effekseer.EffectNode.cpp/h` | Base effect node class |
| `Effekseer/Effekseer.EffectNodeSprite.cpp/h` | Sprite node type |
| `Effekseer/Effekseer.EffectNodeRibbon.cpp/h` | Ribbon node type |
| `Effekseer/Effekseer.EffectNodeRing.cpp/h` | Ring node type |
| `Effekseer/Effekseer.EffectNodeModel.cpp/h` | Model node type |
| `Effekseer/Effekseer.EffectNodeTrack.cpp/h` | Track node type |
| `Effekseer/Effekseer.Setting.cpp/h` | Global settings and loaders |
| `Effekseer/Parameter/` | Parameter structures (translation, rotation, UV, etc.) |
| `Effekseer/Renderer/` | Renderer interfaces (SpriteRenderer, RibbonRenderer, etc.) |
| `Effekseer/Backend/` | Graphics device abstraction |
| `Effekseer/SIMD/` | SIMD math library (Vec3f, Mat43f, Quaternionf) |

**Sources**: [Dev/Cpp/Effekseer/Effekseer.h:1-57]()

## Key Data Structures

### Handle

A `Handle` is an integer identifier returned by `Manager::Play()` to reference an active effect instance:

```cpp
typedef int Handle;
```

Used for operations like `StopEffect(handle)`, `SetLocation(handle, x, y, z)`, `GetInstanceCount(handle)`.

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Base.Pre.h:106]()

### Manager::DrawSet

Internal structure tracking each active effect:

- `EffectRef ParameterPointer` - effect data
- `InstanceContainer* InstanceContainerPointer` - root container
- `InstanceGlobal* GlobalPointer` - shared state
- `SIMD::Mat43f GlobalMatrix` - world transform
- `bool IsPaused`, `IsShown`, `IsRemoving` - state flags
- `float Speed`, `TimeScale` - playback control

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:27-116]()

### Instance

Core particle structure (16-byte aligned):

- `TimeSeriesMatrix globalMatrix_` - current and previous transforms for interpolation
- `float livingTime_`, `livedTime_` - lifecycle tracking
- `RandObject m_randObject` - per-instance RNG
- `InstanceTranslationState translation_state_` - physics state
- `RotationState rotation_values`, `ScalingState scaling_values` - transform state
- Union of renderer-specific data (`sprite`, `ribbon`, `ring`, `model`, `track`)
- `InstanceGroup* childrenGroups_` - linked list of child groups

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h:62-295]()

### Setting

Global configuration and resource loaders:

- `EffectLoaderRef` - loads `.efkefc` files
- `TextureLoaderRef`, `ModelLoaderRef`, `MaterialLoaderRef` - resource loaders
- `SoundLoaderRef`, `CurveLoaderRef` - additional resource types
- `CoordinateSystem` - left-handed or right-handed
- `GpuParticleFactoryRef` - GPU particle system factory

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.cpp:1-277](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.h:1-268]()

## Memory Management

The runtime uses object pooling to minimize allocations:

```mermaid
graph LR
    Manager["Manager"] --> |"pools"| PoolChunk["InstancePool&lt;InstanceChunk&gt;<br/>Chunks by generation 0-19"]
    Manager --> |"pools"| PoolGroup["InstancePool&lt;InstanceGroup&gt;<br/>Reusable groups"]
    Manager --> |"pools"| PoolContainer["InstancePool&lt;InstanceContainer&gt;<br/>Reusable containers"]
    
    PoolChunk --> |"32 instances each"| Chunk0["Generation 0 Chunks"]
    PoolChunk --> |"32 instances each"| Chunk1["Generation 1 Chunks"]
    PoolChunk --> |"..."| ChunkN["Generation 19 Chunks"]
```

**Pooling Strategy**:
- Instances are allocated from `InstanceChunk` pools organized by generation (0-19)
- Each chunk stores 32 instances
- `InstanceGroup` and `InstanceContainer` are also pooled
- Objects returned to pool on removal, reused on next allocation

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:484-527](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:137-145]()

## Coordinate Systems

The runtime supports both left-handed (LH) and right-handed (RH) coordinate systems, configured via `Setting::SetCoordinateSystem()`:

- **Left-Handed**: DirectX convention (Z forward, Y up, X right)
- **Right-Handed**: OpenGL convention (-Z forward, Y up, X right)

Parameters are converted during `EffectNode::AdjustSettings()` by negating Z-axis values when switching to LH.

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.cpp:45-138](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.cpp:1-277]()

## Thread Safety

`Manager` supports multithreaded updates via worker threads:

- `LaunchWorkerThreads(count)` - creates worker threads
- Update processing can be asynchronous when `UpdateParameter::SyncUpdate = false`
- Rendering operations acquire `renderingMutex_` for thread safety
- Effect reloading can occur on render thread with proper locking

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:529-546](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:162-164]()

---

# Page: Manager and Effect Core

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Effekseer/Effekseer.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Base.Pre.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.h
- Dev/Cpp/Viewer/3D/EffectRenderer.cpp
- Dev/Cpp/Viewer/3D/EffectRenderer.h
- Dev/Editor/EffekseerCore/Binary/Exporter.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffectRecorder.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffectRenderer.cs
- Dev/Editor/EffekseerCoreGUI/swig/ViewerEffectBehavior.cs

</details>



The Core System forms the foundation of Effekseer's runtime engine, providing the central orchestration layer for particle effect playback. This system manages the lifecycle of effects from loading through execution, coordinates resource management, and drives the primary update loop that advances all active particle effects.

For information about instance hierarchies and specific particle behaviors, see [Instance Management](#2.2). For rendering backends and graphics API integration, see [Rendering System](#2.3).

## Architecture Overview

The Core System is built around two primary classes: `Manager` serves as the central orchestrator, while `Effect` represents loaded effect definitions. The `Manager` maintains collections of active effect instances, coordinates resource loading, and drives update cycles. Each `Effect` contains the complete definition of a particle effect including its node hierarchy and resource references.

```mermaid
graph TB
    subgraph "Core System Components"
        Manager["Manager<br/>(ManagerImplemented)"]
        Effect["Effect<br/>(EffectImplemented)"]
        DrawSet["DrawSet<br/>(Active Effect Instance)"]
        InstanceGlobal["InstanceGlobal<br/>(Shared Instance State)"]
    end
    
    subgraph "Resource Management"
        Setting["Setting<br/>(Configuration)"]
        Loaders["Resource Loaders<br/>(Texture, Sound, Model, etc.)"]
        Resources["Loaded Resources<br/>(TextureRef, ModelRef, etc.)"]
    end
    
    subgraph "Update Loop"
        UpdateParam["UpdateParameter<br/>(Frame Delta, Intervals)"]
        Flip["Flip()<br/>(Threading Synchronization)"]
        WorkerThreads["WorkerThread[]<br/>(Parallel Processing)"]
    end
    
    Manager --> DrawSet
    Manager --> Setting
    Manager --> WorkerThreads
    Effect --> Resources
    DrawSet --> InstanceGlobal
    DrawSet --> Effect
    Setting --> Loaders
    Loaders --> Resources
    Manager --> UpdateParam
    Manager --> Flip
```

Sources: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h:47-48](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:19-20](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h:229](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h:100]()

## Manager Architecture

The `Manager` class, implemented as `ManagerImplemented`, serves as the central coordination point for all effect operations. It maintains collections of active effects, manages resource loaders, and coordinates the update loop across multiple worker threads.

### Core Manager Responsibilities

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Effect Lifecycle | Create, play, stop, and destroy effects | `Play()`, `StopEffect()`, `StopAllEffects()` |
| Resource Management | Configure and coordinate resource loaders | `SetTextureLoader()`, `SetSoundLoader()`, `SetModelLoader()` |
| Update Coordination | Drive frame updates and threading | `Update()`, `Flip()`, `DoUpdate()` |
| Instance Tracking | Maintain active effect instances | `AddDrawSet()`, `GCDrawSet()` |

```mermaid
graph LR
    subgraph "ManagerImplemented Core Data"
        DrawSets["m_DrawSets<br/>Map&lt;Handle, DrawSet&gt;<br/>Active Effects"]
        RemovingDrawSets["m_RemovingDrawSets[2]<br/>Effects Being Destroyed"]
        RenderingDrawSets["m_renderingDrawSets<br/>Effects Ready for Rendering"]
        InstancePools["pooledInstanceChunks_<br/>pooledInstanceGroup_<br/>pooledInstanceContainers_"]
    end
    
    subgraph "Resource Loaders"
        Setting["m_setting<br/>SettingRef"]
        SpriteRenderer["m_spriteRenderer"]
        RibbonRenderer["m_ribbonRenderer"]
        ModelRenderer["m_modelRenderer"]
        SoundPlayer["m_soundPlayer"]
    end
    
    subgraph "Threading"
        WorkerThreads["m_WorkerThreads<br/>WorkerThread[]"]
        RenderingMutex["m_renderingMutex<br/>Thread Synchronization"]
    end
    
    DrawSets --> RemovingDrawSets
    RemovingDrawSets --> RenderingDrawSets
    Setting --> SpriteRenderer
    Setting --> RibbonRenderer
    WorkerThreads --> RenderingMutex
```

Sources: [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:148-195](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:129-146]()

### DrawSet Management

Each active effect instance is represented by a `DrawSet` structure that contains the complete state for a playing effect, including transformation matrices, timing information, and references to the effect definition and instance hierarchy.

```mermaid
graph TB
    subgraph "DrawSet Structure"
        ParameterPointer["ParameterPointer<br/>EffectRef<br/>Effect Definition"]
        InstanceContainerPointer["InstanceContainerPointer<br/>Root Instance Container"]
        GlobalPointer["GlobalPointer<br/>InstanceGlobal*<br/>Shared State"]
        
        Transform["Transform Data<br/>GlobalMatrix, BaseMatrix<br/>Rotation, Scaling"]
        Timing["Timing Data<br/>Speed, TimeScale<br/>NextUpdateFrame"]
        State["State Flags<br/>IsPaused, IsShown<br/>IsRemoving, GoingToStop"]
    end
    
    ParameterPointer --> Transform
    InstanceContainerPointer --> Timing
    GlobalPointer --> State
```

Sources: [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:27-116](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:129-146]()

## Effect Management

The `Effect` class represents a complete particle effect definition loaded from binary data. Effects contain hierarchical node structures, resource references, and configuration parameters that define how particles behave and appear.

### Effect Loading and Creation

Effects are created through factory methods that handle binary parsing, resource loading, and validation. The loading process separates effect structure from resource loading, allowing for flexible resource management strategies.

```mermaid
graph TB
    subgraph "Effect Creation Flow"
        CreateManager["Effect::Create(manager, data)<br/>Entry Point"]
        CreateSetting["Effect::Create(setting, data)<br/>Alternative Entry Point"]
        EffectFactory["EffectFactory::OnLoading()<br/>Binary Parsing"]
        LoadBody["EffectImplemented::LoadBody()<br/>Structure Loading"]
        LoadResources["EffectFactory::OnLoadingResource()<br/>Resource Loading"]
    end
    
    subgraph "Effect Structure"
        RootNode["m_pRoot<br/>EffectNode*<br/>Node Hierarchy"]
        Resources["Resource Arrays<br/>m_pImages[], m_pWaves[]<br/>models_[], materials_[]"]
        Metadata["Effect Metadata<br/>m_version, m_maginification<br/>Culling, LODs"]
    end
    
    CreateManager --> EffectFactory
    CreateSetting --> EffectFactory
    EffectFactory --> LoadBody
    LoadBody --> RootNode
    EffectFactory --> LoadResources
    LoadResources --> Resources
    LoadBody --> Metadata
```

Sources: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:263-302](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:304-613](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:127-189]()

### Resource Management

Effects maintain collections of resources including textures, sounds, models, materials, and curves. Resources are loaded through configurable loader interfaces, allowing the system to integrate with different graphics APIs and file systems.

| Resource Type | Storage | Loader Interface |
|---------------|---------|------------------|
| Color Textures | `m_pImages` | `TextureLoader` |
| Normal/Distortion Textures | `m_normalImages`, `m_distortionImages` | `TextureLoader` |
| Sound Data | `m_pWaves` | `SoundLoader` |
| 3D Models | `models_` | `ModelLoader` |
| Materials | `materials_` | `MaterialLoader` |
| Animation Curves | `curves_` | `CurveLoader` |

Sources: [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h:118-141](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:131-188]()

## Update Loop Architecture

The Core System implements a sophisticated update loop that supports both synchronous and asynchronous processing, automatic frame timing, and multi-threaded particle updates.

### Update Process Flow

```mermaid
graph TB
    subgraph "Update Entry Points"
        UpdateFloat["Update(float deltaFrame)<br/>Simple Update"]
        UpdateParam["Update(UpdateParameter)<br/>Advanced Update"]
    end
    
    subgraph "Update Coordination"
        BeginUpdate["BeginUpdate()<br/>Preparation"]
        DoUpdate["DoUpdate()<br/>Core Processing"]
        EndUpdate["EndUpdate()<br/>Cleanup"]
        Flip["Flip()<br/>Thread Synchronization"]
    end
    
    subgraph "Processing Steps"
        PreUpdate["Preupdate()<br/>Per-Effect Preparation"]
        StopStoppingEffects["StopStoppingEffects()<br/>Lifecycle Management"]
        ExecuteEvents["ExecuteEvents()<br/>State Changes"]
        GCDrawSet["GCDrawSet()<br/>Cleanup"]
    end
    
    UpdateFloat --> BeginUpdate
    UpdateParam --> BeginUpdate
    BeginUpdate --> DoUpdate
    DoUpdate --> PreUpdate
    PreUpdate --> StopStoppingEffects
    StopStoppingEffects --> ExecuteEvents
    ExecuteEvents --> GCDrawSet
    DoUpdate --> EndUpdate
    EndUpdate --> Flip
```

Sources: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1369-1449](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1278-1367](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1451-1573]()

### Multi-threading Support

The Manager supports parallel processing through worker threads that can process instance updates concurrently. The threading model uses a producer-consumer pattern where the main thread coordinates work distribution and worker threads process instance chunks.

```mermaid
graph LR
    subgraph "Main Thread"
        MainUpdate["Main Thread<br/>DoUpdate()"]
        WorkDistribution["Work Distribution<br/>Instance Chunks"]
        Synchronization["Worker Sync<br/>WaitForComplete()"]
    end
    
    subgraph "Worker Threads"
        WorkerThread1["WorkerThread[0]<br/>RunAsync()"]
        WorkerThread2["WorkerThread[1]<br/>RunAsync()"]
        WorkerThreadN["WorkerThread[N]<br/>RunAsync()"]
    end
    
    subgraph "Instance Processing"
        InstanceChunks["instanceChunks_[]<br/>by Generation"]
        UpdateInstances["UpdateInstances()<br/>Parallel Processing"]
    end
    
    MainUpdate --> WorkDistribution
    WorkDistribution --> WorkerThread1
    WorkDistribution --> WorkerThread2
    WorkDistribution --> WorkerThreadN
    WorkerThread1 --> UpdateInstances
    WorkerThread2 --> UpdateInstances
    WorkerThreadN --> UpdateInstances
    UpdateInstances --> InstanceChunks
    WorkerThread1 --> Synchronization
    WorkerThread2 --> Synchronization
    WorkerThreadN --> Synchronization
```

Sources: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1485-1517](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:119](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:539-556]()

## Core Data Structures

### InstanceGlobal

The `InstanceGlobal` class provides shared state and coordination for all instances within a single effect. It tracks instance counts, manages timing, handles dynamic parameters, and coordinates triggers.

```mermaid
graph TB
    subgraph "InstanceGlobal State"
        InstanceCount["m_instanceCount<br/>Active Instance Tracking"]
        UpdatedFrame["m_updatedFrame<br/>Frame Counter"]
        DeltaFrame["nextDeltaFrame_<br/>Next Frame Delta"]
        
        DynamicInputs["dynamicInputParameters[4]<br/>Runtime Parameter Input"]
        TriggerCounts["m_inputTriggerCounts[4]<br/>Event Trigger Counts"]
        RandObject["m_randObjects<br/>Random Number Generator"]
        
        GlobalMatrix["EffectGlobalMatrix<br/>Effect Transform"]
        TargetLocation["m_targetLocation<br/>Target Position"]
        UserData["m_userData<br/>User-defined Data"]
    end
    
    InstanceCount --> UpdatedFrame
    UpdatedFrame --> DeltaFrame
    DynamicInputs --> TriggerCounts
    TriggerCounts --> RandObject
    GlobalMatrix --> TargetLocation
    TargetLocation --> UserData
```

Sources: [Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.h:29-139](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.cpp:30-63]()

### Memory Management

The Core System uses object pools to minimize allocation overhead during effect playback. Pools are maintained for the most frequently allocated objects: instance chunks, instance groups, and instance containers.

| Pool Type | Purpose | Configuration |
|-----------|---------|---------------|
| `pooledInstanceChunks_` | Memory blocks for particle instances | Based on `instance_max` parameter |
| `pooledInstanceGroup_` | Groups of particles within nodes | 32-object increments, reusable |
| `pooledInstanceContainers_` | Node hierarchy containers | 32-object increments, reusable |

Sources: [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:137-139](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:461-471](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:494-537]()

---

# Page: Instance Lifecycle and Memory Management

# Instance Lifecycle and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeModel.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeModel.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRibbon.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRibbon.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRing.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRing.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeSprite.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeSprite.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeTrack.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeTrack.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h

</details>



## Purpose and Scope

This page documents the particle instance lifecycle system and memory management strategies in the Effekseer runtime engine. It covers the five-level instance hierarchy, state transitions from creation through removal, memory pooling via `InstanceChunk`, and parent-child relationship management. For information about the Manager and Effect system that creates instances, see [Manager and Effect Core](#2.1). For details on how instances are rendered, see [EffectNode Types and Rendering Pipeline](#2.3).

---

## Instance Hierarchy Overview

The Effekseer runtime organizes particle instances in a five-level hierarchy designed for efficient memory allocation, parent-child relationships, and batch rendering.

```mermaid
graph TB
    Manager["Manager<br/>(Effekseer::Manager)"]
    InstanceGlobal["InstanceGlobal<br/>Per-effect shared state<br/>Dynamic params, random state"]
    InstanceContainer1["InstanceContainer<br/>Per-node organization<br/>For EffectNode 0"]
    InstanceContainer2["InstanceContainer<br/>For EffectNode 1"]
    InstanceGroup1["InstanceGroup<br/>Timing-based batch<br/>Linked list structure"]
    InstanceGroup2["InstanceGroup<br/>Another timing group"]
    Instance1["Instance<br/>Individual particle<br/>Transform, lifecycle"]
    Instance2["Instance"]
    Instance3["Instance"]
    InstanceChunk["InstanceChunk<br/>Memory pool by generation<br/>Generations 0-19"]
    
    Manager -->|"manages"| InstanceGlobal
    InstanceGlobal -->|"owns root"| InstanceContainer1
    InstanceContainer1 -->|"contains"| InstanceGroup1
    InstanceContainer1 -->|"contains"| InstanceGroup2
    InstanceContainer1 -->|"has children"| InstanceContainer2
    InstanceGroup1 -->|"contains"| Instance1
    InstanceGroup1 -->|"contains"| Instance2
    InstanceGroup2 -->|"contains"| Instance3
    Manager -->|"pools by generation"| InstanceChunk
    InstanceChunk -.->|"stores"| Instance1
    InstanceChunk -.->|"stores"| Instance2
    InstanceChunk -.->|"stores"| Instance3
```

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h:62-294](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:88-127]()

| Level | Class | Purpose | Key Characteristics |
|-------|-------|---------|---------------------|
| 1 | `InstanceGlobal` | Per-effect shared state | Global color, dynamic parameters, random state, target location |
| 2 | `InstanceContainer` | Per-node organization | One per `EffectNode`, manages child containers, references root `InstanceGlobal` |
| 3 | `InstanceGroup` | Timing-based batching | Groups instances spawned at same time, linked list via `NextUsedByInstance` |
| 4 | `Instance` | Individual particle | Single particle with transform, color, lifecycle state, renderer values |
| 5 | `InstanceChunk` | Memory pooling | Pools instances by generation (0-19), reduces allocation overhead |

---

## Instance Lifecycle States

Each `Instance` progresses through well-defined states during its lifetime, controlled by the `eInstanceState` enumeration stored in the `m_State` field.

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: Initialize()
    ACTIVE --> ACTIVE: Update()<br/>livingTime_ < livedTime_
    ACTIVE --> REMOVING: Remove condition met<br/>FadeOut type = AFTER_REMOVED
    ACTIVE --> REMOVED: Remove condition met<br/>FadeOut type != AFTER_REMOVED
    REMOVING --> REMOVING: Update()<br/>removingTime_ < FadeOut.Frame
    REMOVING --> REMOVED: removingTime_ >= FadeOut.Frame
    REMOVED --> [*]: Kill()
    
    note right of ACTIVE
        Normal particle behavior
        Updates transform, color
        Generates children
    end note
    
    note right of REMOVING
        Fade-out phase
        removingTime_ increments
        Still renders
    end note
    
    note right of REMOVED
        Cleanup phase
        Detach children
        Stop GPU emitter
    end note
```

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:507-592]()

### State Enumeration

```cpp
enum eInstanceState {
    INSTANCE_STATE_ACTIVE,     // Normal operation
    INSTANCE_STATE_REMOVING,   // Fade-out in progress
    INSTANCE_STATE_REMOVED,    // Marked for deletion
    INSTANCE_STATE_DISPOSING   // (internal cleanup state)
};
```

### Removal Conditions

Instances transition from `ACTIVE` to `REMOVING` or `REMOVED` when any of these conditions are met:

| Removal Timing | Code Location | Description |
|----------------|---------------|-------------|
| `WhenLifeIsExtinct` | [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:515-521]() | `livingTime_ > livedTime_` |
| `WhenParentIsRemoved` | [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:524-531]() | Parent state is not `ACTIVE` |
| `WhenChildrenIsExtinct` | [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:534-537]() | All child groups inactive |
| `WhenTriggered` | [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:540-544]() | Trigger condition activated |
| Kill Rules | [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:547-553]() | Custom kill rules (position bounds, etc.) |

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:507-596]()

---

## Lifecycle Phases

### Phase 1: Construction and Initialization

The `Instance` constructor initializes basic relationships and allocates child `InstanceGroup` objects.

```mermaid
sequenceDiagram
    participant Manager as Manager
    participant Chunk as InstanceChunk
    participant Inst as Instance
    participant Container as InstanceContainer
    participant Group as InstanceGroup
    
    Manager->>Chunk: Allocate from pool (generation)
    Chunk->>Inst: new Instance(manager, node, container, group)
    Inst->>Inst: Set ColorInheritance = white
    Inst->>Inst: Set ColorParent = white
    
    loop For each child EffectNode
        Inst->>Container: GetChild(i)
        Container->>Group: CreateInstanceGroup()
        Group-->>Inst: Return allocated group
        Inst->>Inst: Link to childrenGroups_ list
    end
    
    Inst->>Inst: Initialize uvAnimationData_[i].uvTimeOffset = 0
```

**Constructor**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:88-127]()

Key initialization:
- Sets `ColorInheritance` and `ColorParent` to white (255,255,255,255)
- Allocates child `InstanceGroup` objects for each child `EffectNode`
- Links child groups in a linked list via `NextUsedByInstance`
- Initializes UV animation offsets to zero

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:88-127]()

### Phase 2: Initialize() - Parent Binding

The `Initialize()` method is called when the instance is first created, establishing parent relationships and seed values.

```mermaid
graph TB
    Initialize["Initialize(parent, spawnDeltaFrame, instanceNumber)"]
    
    Initialize --> SetState["m_State = ACTIVE"]
    SetState --> ParentRef["m_pParent = parent<br/>parentMatrix_ = Identity"]
    ParentRef --> TimeInit["livingTime_ = 0.0f<br/>livedTime_ = max<br/>removingTime_ = 0.0f"]
    TimeInit --> SpawnDelta["spawnDeltaFrame_ = spawnDeltaFrame<br/>m_InstanceNumber = instanceNumber"]
    SpawnDelta --> RandomSeed["Get seed from InstanceGlobal<br/>m_randObject.SetSeed(seed)"]
    RandomSeed --> VelocityInit["prevPosition_ = (0,0,0)<br/>prevLocalVelocity_ = (0,0,0)<br/>globalDirection_ = (0,1,0)"]
    VelocityInit --> ModifierInit["location_modify_global_ = (0,0,0)<br/>velocity_modify_global_ = (0,0,0)"]
    ModifierInit --> FirstTimeFlag["isFirstTime_ = true"]
```

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:207-237]()

### Phase 3: FirstUpdate() - Parameter Initialization

The first time `Update()` is called, `FirstUpdate()` initializes all rendering and physics parameters from the `EffectNode`.

```mermaid
graph TB
    FirstUpdate["FirstUpdate()"]
    
    FirstUpdate --> ClearFlag["isFirstTime_ = false"]
    ClearFlag --> InitChildren["Initialize all childrenGroups_<br/>group->Initialize(rand, this)"]
    InitChildren --> CheckParent{Has parent?}
    
    CheckParent -->|No parent| RootInit["generationLocation_ = Identity<br/>parentMatrix_ = Identity<br/>Return"]
    
    CheckParent -->|Has parent| CalcLife["Calculate livedTime_<br/>from CommonValues.RefEqLife"]
    CalcLife --> UpdateParent["m_pParent->UpdateTransform(0)"]
    UpdateParent --> BindMatrix["Bind parentMatrix_ based on<br/>TranslationBindType,<br/>RotationBindType,<br/>ScalingBindType"]
    
    BindMatrix --> ColorBind["Bind ColorParent based on<br/>ColorBindType"]
    ColorBind --> InitTranslation["TranslationParam.InitializeTranslationState()"]
    InitTranslation --> InitRotation["RotationFunctions::InitRotation()"]
    InitRotation --> InitScaling["ScalingFunctions::InitScaling()"]
    InitScaling --> InitCollision["CollisionsFunctions::Initialize()"]
    
    InitCollision --> GenLocation["GenerationLocation.GenerateGenerationPosition()<br/>Calculate spawn location"]
    GenLocation --> SoundDelay["Initialize sound delay"]
    SoundDelay --> InitUV["Initialize UV animation for 6 UV slots"]
    InitUV --> InitAlpha["AlphaCutoffFunctions::InitAlphaThreshold()"]
    InitAlpha --> InitCustomData["Initialize CustomData1 and CustomData2"]
    
    InitCustomData --> ApplyGenLocation["Apply generationLocation_ to<br/>prevPosition_ and globalDirection_"]
    ApplyGenLocation --> InitRenderer["m_pEffectNode->InitializeRenderedInstance()"]
    InitRenderer --> GPUEmitter{GPU particles?}
    
    GPUEmitter -->|Yes| CreateGPU["Create GPU emitter<br/>gpuParticleSystem->NewEmitter()<br/>Set random seed<br/>StartEmit()"]
    GPUEmitter -->|No| Done["Done"]
    CreateGPU --> Done
```

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:239-405]()

Key operations:
- **Child Initialization** ([line 250-254]()): Initializes all child `InstanceGroup` objects with shared random state
- **Lifetime Calculation** ([line 270-272]()): Evaluates `RefEqLife` equation to determine particle lifespan
- **Parent Matrix Binding** ([line 283-304]()): Captures parent transform based on bind types (Always, WhenCreating, NotBind)
- **Translation/Rotation/Scaling State** ([line 325-328]()): Initializes physics state for movement
- **Generation Location** ([line 332-341]()): Calculates spawn position from `GenerationLocation` parameter
- **UV Animation** ([line 349-352]()): Initializes 6 UV parameter slots for texture animation
- **Renderer Initialization** ([line 390]()): Calls node-specific renderer setup (Sprite, Model, etc.)
- **GPU Particles** ([line 392-404]()): Creates GPU emitter if node uses GPU particle system

---

### Phase 4: Update() - Main Loop

The `Update()` method is called every frame with `deltaFrame` (typically 1.0 for normal speed).

```mermaid
graph TB
    Update["Update(deltaFrame, shown)"]
    
    Update --> CheckFirst{isFirstTime_?}
    CheckFirst -->|Yes| CallFirst["FirstUpdate()"]
    CheckFirst -->|No| SkipFirst["Skip"]
    CallFirst --> SkipFirst
    
    SkipFirst --> CheckParent["Check parent removal<br/>Check parent sequence change"]
    CheckParent --> CheckUpdate{Update required?}
    
    CheckUpdate -->|No - cached| Return["Return early<br/>(matrix already valid)"]
    
    CheckUpdate -->|Yes| InvalidateCache["m_GlobalMatrix43Calculated = false<br/>m_ParentMatrix43Calculated = false"]
    InvalidateCache --> SoundCheck{Sound delay?}
    
    SoundCheck -->|Yes| PlaySound["RequestToPlaySound()"]
    SoundCheck -->|No| TimeStep
    PlaySound --> TimeStep["livingTime_ += deltaFrame"]
    
    TimeStep --> UpdateTransform["UpdateTransform(deltaFrame)<br/>Calculate new globalMatrix_"]
    UpdateTransform --> GPUUpdate{gpuEmitterID >= 0?}
    
    GPUUpdate -->|Yes| UpdateGPU["Update GPU emitter transform<br/>Update GPU emitter color"]
    GPUUpdate -->|No| ColorUpdate
    UpdateGPU --> ColorUpdate["Update ColorParent from parent<br/>if ColorBindType == Always"]
    
    ColorUpdate --> ParentRemoval{Parent removing?}
    ParentRemoval -->|Yes| DetachParent["UpdateParentMatrix(deltaFrame)<br/>m_pParent = nullptr"]
    ParentRemoval -->|No| UpdateChildren
    DetachParent --> UpdateChildren["UpdateChildrenGroupMatrix()"]
    
    UpdateChildren --> AlphaThreshold["Calculate alphaThreshold_<br/>if version >= 1600"]
    AlphaThreshold --> CheckActive{m_State == ACTIVE?}
    
    CheckActive -->|No| CheckRemoving{m_State == REMOVING?}
    
    CheckActive -->|Yes| CheckRemoval["Check removal conditions:<br/>- WhenLifeIsExtinct<br/>- WhenParentIsRemoved<br/>- WhenChildrenIsExtinct<br/>- WhenTriggered<br/>- Kill rules"]
    CheckRemoval --> ShouldRemove{Remove?}
    
    ShouldRemove -->|No| AllowTime["is_time_step_allowed = true"]
    
    ShouldRemove -->|Yes| FadeType{FadeOutType?}
    FadeType -->|AFTER_REMOVED| SetRemoving["m_State = REMOVING"]
    FadeType -->|Other| CallKill["Kill()<br/>Return"]
    SetRemoving --> AllowTime
    
    CheckRemoving -->|Yes| IncrementRemoving["removingTime_ += deltaFrame"]
    IncrementRemoving --> CheckFadeOut{removingTime_ ><br/>FadeOut.Frame?}
    CheckFadeOut -->|Yes| CallKill2["Kill()<br/>Return"]
    CheckFadeOut -->|No| AllowTime
    
    AllowTime --> Return2["Return"]
    CallKill --> End["End"]
    CallKill2 --> End
    Return2 --> End
```

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:407-596]()

Key optimizations:
- **Matrix Caching** ([line 426-429]()): Skips update if `m_GlobalMatrix43Calculated` is true and no changes detected
- **Parent Sequence Checking** ([line 418-422]()): Detects if parent matrix changed via `sequenceNumber_`
- **Conditional Updates** ([line 424]()): Only updates on non-zero `deltaFrame` or special rotation types

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:407-596]()

---

### Phase 5: UpdateTransform() - Physics and Matrix Calculation

`UpdateTransform()` calculates the instance's world transformation matrix, handling physics, collisions, and force fields.

```mermaid
graph TB
    UpdateTransform["UpdateTransform(deltaFrame)"]
    
    UpdateTransform --> CheckCached{m_GlobalMatrix43Calculated?}
    CheckCached -->|Yes| ReturnEarly["Return (already computed)"]
    CheckCached -->|No| CheckRoot{Root node?}
    
    CheckRoot -->|Yes| ReturnEarly
    CheckRoot -->|No| SetSequence["sequenceNumber_ = GetSequenceNumber()"]
    
    SetSequence --> UpdateParent{Has parent?}
    UpdateParent -->|Yes| CallUpdateParent["UpdateParentMatrix(deltaFrame)"]
    UpdateParent -->|No| SkipParent
    CallUpdateParent --> SkipParent["Continue"]
    
    SkipParent --> CalcAccel["Calculate acceleration:<br/>- Follow parent steering OR<br/>- TranslationParam acceleration<br/>- Apply GenerationLocation rotation"]
    
    CalcAccel --> AccelRot["Calculate accel for rotation<br/>(if CalculateInGlobal)"]
    AccelRot --> CalcRotation["RotationFunctions::CalculateRotation()<br/>OR prepare for global rotation"]
    CalcRotation --> CalcScaling["ScalingFunctions::UpdateScaling()"]
    
    CalcScaling --> LocalForce{LocalForceField?}
    LocalForce -->|Yes| ApplyLocal["forceField_.Update()<br/>Add to local_acc"]
    LocalForce -->|No| UpdatePosition
    ApplyLocal --> UpdatePosition["localPosition += localVelocity * deltaFrame<br/>+ local_acc * accelaration_delta<br/>localVelocity += local_acc"]
    
    UpdatePosition --> StorePreview["prevPosition_ = localPosition<br/>prevLocalVelocity_ = localVelocity"]
    StorePreview --> CallNodeUpdate["m_pEffectNode->UpdateRenderedInstance()"]
    
    CallNodeUpdate --> BuildMatrix["Build calcMat = SRT(scaling, rotation, localPosition)<br/>Apply GenerationLocation if needed<br/>Multiply by parentMatrix_"]
    
    BuildMatrix --> GlobalForce{Global force field?}
    GlobalForce -->|Yes| ApplyGlobalForce["forceField_.UpdateGlobal()<br/>Add to acc_global_sum"]
    GlobalForce -->|No| Collision
    ApplyGlobalForce --> Collision
    
    Collision{Collisions enabled?}
    Collision -->|Yes| ApplyCollision["CollisionsFunctions::Update()<br/>Modify location_modify_global_<br/>Reduce livedTime_ on collision"]
    Collision -->|No| GlobalRotation
    ApplyCollision --> GlobalRotation
    
    GlobalRotation{Rotation in global?}
    GlobalRotation -->|Yes| CalcGlobalRot["RotationFunctions::CalculateRotationGlobal()<br/>Rebuild calcMat with global rotation"]
    GlobalRotation -->|No| ApplyModifiers
    CalcGlobalRot --> ApplyModifiers
    
    ApplyModifiers["Apply location_modify_global_<br/>Update velocity_modify_global_<br/>Multiply by mat_location_global"]
    
    ApplyModifiers --> StepMatrix["globalMatrix_.Step(calcMat, livingTime_)"]
    StepMatrix --> UpdateDirection["Calculate deltaPosition<br/>Update globalDirection_<br/>prevGlobalPosition_ = currentPosition"]
    
    UpdateDirection --> SetRendered["globalMatrix_rendered = calcMat"]
    SetRendered --> SetFlag["m_GlobalMatrix43Calculated = true"]
```

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:627-839]()

Key transformations:
- **Acceleration Calculation** ([line 656-698]()): Either follow-parent steering or standard translation acceleration
- **Accelaration Delta** ([line 646-651]()): Uses trapezoid interpolation for multi-frame updates
- **Local Force Fields** ([line 722-733]()): Applies forces in local space
- **Global Force Fields** ([line 765-771]()): Applies forces in world space (gravity, attractors)
- **Collisions** ([line 773-801]()): Ground and scene collision with velocity reflection
- **Global Rotation** ([line 803-813]()): Rotates to face velocity direction if enabled
- **Matrix Step** ([line 824]()): Updates `TimeSeriesMatrix` with interpolation support

---

### Phase 6: Kill() - Cleanup and Removal

The `Kill()` method detaches the instance from child groups and stops GPU emitters.

```mermaid
graph TB
    Kill["Kill()"]
    
    Kill --> CheckActive{IsActive()?}
    CheckActive -->|No| ReturnEarly["Return (already removed)"]
    CheckActive -->|Yes| DetachChildren["Loop childrenGroups_:<br/>group->IsReferencedFromInstance = false"]
    
    DetachChildren --> GPUCheck{gpuEmitterID_ >= 0?}
    GPUCheck -->|Yes| StopGPU["GetGpuParticleSystem()->StopEmit()<br/>gpuEmitterID_ = -1"]
    GPUCheck -->|No| SetState
    StopGPU --> SetState["m_State = INSTANCE_STATE_REMOVED"]
    
    SetState --> ManagerCleanup["Manager marks for deletion<br/>Returns to InstanceChunk pool"]
```

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:970-987]()

---

## Memory Management

### InstanceChunk Pooling

The `Manager` allocates instances from `InstanceChunk` pools organized by generation (0-19). This reduces allocation overhead and improves cache locality.

```mermaid
graph TB
    subgraph "Manager Memory Pools"
        Manager["Manager"]
        Chunk0["InstanceChunk<br/>Generation 0"]
        Chunk1["InstanceChunk<br/>Generation 1"]
        Chunk19["InstanceChunk<br/>Generation 19"]
        Manager --> Chunk0
        Manager --> Chunk1
        Manager -.-> Chunk19
    end
    
    subgraph "Allocation Process"
        Request["Request Instance<br/>for EffectNode"]
        GetGen["Calculate generation<br/>from node depth"]
        Allocate["Allocate from<br/>InstanceChunk[generation]"]
        Init["Call Instance constructor"]
        
        Request --> GetGen
        GetGen --> Allocate
        Allocate --> Init
    end
    
    subgraph "Deallocation Process"
        Kill["Instance::Kill()"]
        MarkRemoved["m_State = REMOVED"]
        ManagerCollect["Manager collects<br/>removed instances"]
        ReturnPool["Return to<br/>InstanceChunk pool"]
        
        Kill --> MarkRemoved
        MarkRemoved --> ManagerCollect
        ManagerCollect --> ReturnPool
    end
    
    Chunk0 -.->|"Allocate from pool"| Allocate
    ReturnPool -.->|"Return to pool"| Chunk0
```

**Benefits**:
- Reduces memory fragmentation
- Improves CPU cache performance (similar generations accessed together)
- Enables efficient batching for rendering

**Sources**: Based on high-level architecture descriptions in provided diagrams

---

### Parent-Child Relationship Management

Each `Instance` maintains a linked list of child `InstanceGroup` objects via the `childrenGroups_` pointer.

```mermaid
graph LR
    ParentInst["Instance (Parent)"]
    ChildGroup1["InstanceGroup<br/>(Child 0)<br/>NextUsedByInstance"]
    ChildGroup2["InstanceGroup<br/>(Child 1)<br/>NextUsedByInstance"]
    ChildGroup3["InstanceGroup<br/>(Child 2)<br/>NextUsedByInstance"]
    
    ChildInst1["Instance"]
    ChildInst2["Instance"]
    ChildInst3["Instance"]
    
    ParentInst -->|"childrenGroups_"| ChildGroup1
    ChildGroup1 -->|"NextUsedByInstance"| ChildGroup2
    ChildGroup2 -->|"NextUsedByInstance"| ChildGroup3
    ChildGroup3 -->|"nullptr"| End["null"]
    
    ChildGroup1 -->|"contains"| ChildInst1
    ChildGroup2 -->|"contains"| ChildInst2
    ChildGroup3 -->|"contains"| ChildInst3
```

**Key Methods**:
- `GenerateChildrenIfRequired()` ([Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:134-145]()): Iterates child groups to spawn new instances
- `UpdateChildrenGroupMatrix()` ([Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:147-153]()): Propagates parent transform to children
- `AreChildrenActive()` ([Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:598-609]()): Checks if any child group is still active

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:88-127](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:134-153]()

---

### Matrix Caching Strategy

To minimize redundant calculations, `Instance` caches transformation matrices with dirty flags.

```mermaid
graph TB
    UpdateCall["Update() called"]
    
    UpdateCall --> CheckFlags{m_GlobalMatrix43Calculated<br/>AND<br/>m_ParentMatrix43Calculated?}
    
    CheckFlags -->|Yes| CheckDelta{deltaFrame == 0<br/>AND<br/>No special rotation<br/>AND<br/>Parent not changed?}
    
    CheckDelta -->|Yes| Skip["Return early<br/>(use cached matrix)"]
    CheckDelta -->|No| Invalidate
    
    CheckFlags -->|No| Invalidate["Invalidate cache:<br/>m_GlobalMatrix43Calculated = false<br/>m_ParentMatrix43Calculated = false"]
    
    Invalidate --> Compute["Compute new matrices:<br/>UpdateTransform(deltaFrame)"]
    Compute --> SetFlags["m_GlobalMatrix43Calculated = true<br/>m_ParentMatrix43Calculated = true"]
    SetFlags --> Done["Use new matrix"]
```

**Cache Fields**:

| Field | Type | Purpose |
|-------|------|---------|
| `m_GlobalMatrix43Calculated` | `bool` | True if `globalMatrix_` is up-to-date |
| `m_ParentMatrix43Calculated` | `bool` | True if `parentMatrix_` is up-to-date |
| `sequenceNumber_` | `uint32_t` | Manager's frame sequence, used to detect parent changes |
| `globalMatrix_` | `TimeSeriesMatrix` | Current and previous world transform |
| `globalMatrix_rendered` | `SIMD::Mat43f` | Final matrix used for rendering |

**Invalidation Triggers**:
- Non-zero `deltaFrame` ([line 424]())
- Parent `sequenceNumber_` changed ([line 421]())
- Rotation type is `RotateToViewpoint` ([line 424]())

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:426-433](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h:167-171]()

---

## Key Data Structures

### TimeSeriesMatrix

The `TimeSeriesMatrix` class stores the current and previous transformation matrices with timestamps, enabling interpolation for smooth rendering at non-integer frame times.

```cpp
class TimeSeriesMatrix {
    SIMD::Mat43f previous_;           // Previous frame's matrix
    SIMD::Mat43f current_;            // Current frame's matrix
    float previousTime_;              // Time of previous matrix
    float currentTime_;               // Time of current matrix
    bool isCurrentMatrixSpecified_;   // Whether current has been set
    
public:
    void Reset(const SIMD::Mat43f& matrix, float time);
    void Step(const SIMD::Mat43f& matrix, float time);
    SIMD::Mat43f Get(float time) const;  // Interpolates between previous/current
};
```

**Methods**:
- `Reset()` ([line 17-24]()): Sets both previous and current to the same matrix
- `Step()` ([line 26-41]()): Advances: `previous = current`, `current = matrix`
- `Get(time)` ([line 53-86]()): SLERP interpolation for rotation, linear for translation/scale

**Use Case**: Allows rendering at sub-frame times (e.g., 0.5 frames) for motion blur or high-refresh-rate displays.

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h:42-60](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:17-86]()

---

### Instance Field Reference

The `Instance` class contains extensive state for physics, rendering, and lifecycle management.

| Category | Field | Type | Description |
|----------|-------|------|-------------|
| **Hierarchy** | `m_pManager` | `ManagerImplemented*` | Parent manager |
| | `m_pEffectNode` | `EffectNodeImplemented*` | Template node |
| | `m_pContainer` | `InstanceContainer*` | Owning container |
| | `ownGroup_` | `InstanceGroup*` | Group this instance belongs to |
| | `childrenGroups_` | `InstanceGroup*` | Linked list of child groups |
| | `m_pParent` | `Instance*` | Parent instance |
| **Lifecycle** | `m_State` | `eInstanceState` | Current lifecycle state |
| | `livingTime_` | `float` | Time since creation (frames) |
| | `livedTime_` | `float` | Total lifetime (frames) |
| | `removingTime_` | `float` | Time since removal started |
| | `isFirstTime_` | `bool` | True before FirstUpdate() |
| | `is_time_step_allowed` | `bool` | Whether time can advance |
| | `m_InstanceNumber` | `int32_t` | Spawn order within group |
| **Transform** | `globalMatrix_` | `TimeSeriesMatrix` | World transform with history |
| | `globalMatrix_rendered` | `SIMD::Mat43f` | Final rendering matrix |
| | `parentMatrix_` | `SIMD::Mat43f` | Parent's transform |
| | `generationLocation_` | `SIMD::Mat43f` | Spawn location offset |
| | `sequenceNumber_` | `uint32_t` | Frame sequence for cache validation |
| **Physics** | `prevPosition_` | `SIMD::Vec3f` | Previous local position |
| | `prevGlobalPosition_` | `SIMD::Vec3f` | Previous world position |
| | `prevLocalVelocity_` | `SIMD::Vec3f` | Previous velocity |
| | `globalDirection_` | `SIMD::Vec3f` | Normalized movement direction |
| | `location_modify_global_` | `SIMD::Vec3f` | Global position offset (collisions) |
| | `velocity_modify_global_` | `SIMD::Vec3f` | Global velocity offset (collisions) |
| | `steering_vec_` | `SIMD::Vec3f` | Follow-parent steering force |
| | `forceField_` | `LocalForceFieldInstance` | Force field state |
| **Rendering** | `ColorInheritance` | `Color` | Color passed to children |
| | `ColorParent` | `Color` | Color inherited from parent |
| | `rendererValues` | `union` | Node-type-specific render data (sprite/ribbon/ring/model/track) |
| | `uvAnimationData_` | `array[6]` | UV animation state for 6 texture slots |
| | `alphaThreshold_` | `float` | Alpha cutoff threshold |
| | `isUVFlippedH_` | `bool` | Horizontal UV flip flag |
| **Random** | `m_randObject` | `RandObject` | Per-instance random generator |
| **GPU** | `gpuEmitterID_` | `int32_t` | GPU particle emitter ID (-1 if none) |
| **Collision** | `collisionState_` | `CollisionsState` | Collision tracking state |
| **Custom** | `customDataValues1` | `InstanceCustomData` | User-defined data slot 1 |
| | `customDataValues2` | `InstanceCustomData` | User-defined data slot 2 |

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h:62-294]()

---

## Summary

The Effekseer instance lifecycle system provides:

1. **Five-level hierarchy**: `InstanceGlobal` → `InstanceContainer` → `InstanceGroup` → `Instance` → `InstanceChunk`
2. **Four lifecycle states**: `ACTIVE` → `REMOVING` → `REMOVED` → destruction
3. **Efficient memory pooling**: `InstanceChunk` pools by generation (0-19)
4. **Matrix caching**: Dirty flags prevent redundant transform calculations
5. **Parent-child management**: Linked lists and reference counting for hierarchical effects
6. **Time-interpolated transforms**: `TimeSeriesMatrix` enables sub-frame interpolation

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp]()

---

# Page: EffectNode Types and Rendering Pipeline

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeModel.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeModel.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRibbon.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRibbon.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRing.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRing.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeSprite.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeSprite.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeTrack.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeTrack.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h

</details>



This document covers the multi-API rendering backends that handle the actual graphics output of particle effects in Effekseer. The rendering system provides a unified interface for drawing effects across OpenGL, DirectX 9/11/12, Metal, and Vulkan graphics APIs through both legacy direct implementations and modern abstraction layers.

For graphics device abstraction and platform-specific implementations, see [Graphics Platform Abstraction](#2.4). For material compilation and shader generation, see [Material System](#2.5).

## Architecture Overview

The rendering system is structured around two main architectural approaches: legacy direct API implementations and modern LLGI-based implementations that provide a common abstraction layer for newer graphics APIs.

```mermaid
graph TB
    subgraph "Application Layer"
        EffectManager["Effekseer::Manager"]
    end
    
    subgraph "Renderer Interface Layer"
        RendererCommon["EffekseerRendererCommon<br/>Base Classes & Utilities"]
    end
    
    subgraph "Legacy Direct API Renderers"
        RendererGL["EffekseerRendererGL<br/>OpenGL Implementation"]
        RendererDX9["EffekseerRendererDX9<br/>DirectX 9 Implementation"]
        RendererDX11["EffekseerRendererDX11<br/>DirectX 11 Implementation"}
    end
    
    subgraph "Modern LLGI-based Renderers"
        RendererLLGI["EffekseerRendererLLGI<br/>Common LLGI Layer"]
        RendererDX12["EffekseerRendererDX12<br/>DirectX 12 Implementation"]
        RendererMetal["EffekseerRendererMetal<br/>Metal Implementation"]
        RendererVulkan["EffekseerRendererVulkan<br/>Vulkan Implementation"]
    end
    
    subgraph "Graphics Device Abstraction"
        GraphicsDevice["Effekseer::Backend::GraphicsDevice<br/>Abstract Interface"]
    end
    
    EffectManager --> RendererCommon
    RendererCommon --> RendererGL
    RendererCommon --> RendererDX9
    RendererCommon --> RendererDX11
    RendererCommon --> RendererLLGI
    
    RendererLLGI --> RendererDX12
    RendererLLGI --> RendererMetal
    RendererLLGI --> RendererVulkan
    
    RendererGL --> GraphicsDevice
    RendererDX9 --> GraphicsDevice
    RendererDX11 --> GraphicsDevice
    RendererLLGI --> GraphicsDevice
```

**Sources:** [Dev/Cpp/EffekseerRendererGL/EffekseerRendererGL.h:1-9](), [Dev/Cpp/EffekseerRendererDX11/EffekseerRendererDX11.h:1-9](), [Dev/Cpp/EffekseerRendererDX9/EffekseerRendererDX9.h:1-9](), [Dev/Cpp/EffekseerRendererMetal/EffekseerRendererMetal.h:1-10](), [Dev/Cpp/EffekseerRendererDX12/EffekseerRendererDX12.h:1-10](), [Dev/Cpp/EffekseerRendererVulkan/EffekseerRendererVulkan.h:1-10]()

## Graphics Device Abstraction Layer

The core of the rendering system is built around the `GraphicsDevice` abstraction layer, which provides a unified interface for all rendering operations regardless of the underlying graphics API.

```mermaid
graph TB
    subgraph "Core Graphics Abstractions"
        GraphicsDevice["GraphicsDevice<br/>Main Device Interface"]
        
        BufferTypes["Buffer Types"]
        VertexBuffer["VertexBuffer"]
        IndexBuffer["IndexBuffer"]
        UniformBuffer["UniformBuffer"]
        ComputeBuffer["ComputeBuffer"]
        
        ResourceTypes["Resource Types"]
        Texture["Texture"]
        Shader["Shader"]
        VertexLayout["VertexLayout"]
        PipelineState["PipelineState"]
        FrameBuffer["FrameBuffer"]
        RenderPass["RenderPass"]
    end
    
    subgraph "Drawing Operations"
        DrawParameter["DrawParameter<br/>Draw Call Configuration"]
        DispatchParameter["DispatchParameter<br/>Compute Dispatch Configuration"]
    end
    
    subgraph "Resource Management"
        TextureParameter["TextureParameter<br/>Texture Creation Config"]
        PipelineStateParameter["PipelineStateParameter<br/>Pipeline Configuration"]
        VertexLayoutElement["VertexLayoutElement<br/>Vertex Format Definition"]
    end
    
    GraphicsDevice --> BufferTypes
    BufferTypes --> VertexBuffer
    BufferTypes --> IndexBuffer
    BufferTypes --> UniformBuffer
    BufferTypes --> ComputeBuffer
    
    GraphicsDevice --> ResourceTypes
    ResourceTypes --> Texture
    ResourceTypes --> Shader
    ResourceTypes --> VertexLayout
    ResourceTypes --> PipelineState
    ResourceTypes --> FrameBuffer
    ResourceTypes --> RenderPass
    
    GraphicsDevice --> DrawParameter
    GraphicsDevice --> DispatchParameter
    
    TextureParameter --> Texture
    PipelineStateParameter --> PipelineState
    VertexLayoutElement --> VertexLayout
```

**Sources:** [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:19-44](), [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:495-702]()

### Key Abstraction Components

The `GraphicsDevice` class provides factory methods for creating graphics resources and execution methods for rendering operations:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `VertexBuffer` | Vertex data storage | `CreateVertexBuffer()`, `UpdateVertexBuffer()` |
| `IndexBuffer` | Index data storage | `CreateIndexBuffer()`, `UpdateIndexBuffer()` |
| `UniformBuffer` | Shader uniform data | `CreateUniformBuffer()`, `UpdateUniformBuffer()` |
| `Texture` | Image resources | `CreateTexture()`, `CreateRenderTexture()` |
| `Shader` | Shader programs | `CreateShaderFromKey()`, `CreateShaderFromCodes()` |
| `PipelineState` | Rendering pipeline configuration | `CreatePipelineState()` |

**Sources:** [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:495-702]()

### Resource Parameters and Configuration

The system uses strongly-typed parameter structures to configure graphics resources:

```mermaid
graph LR
    subgraph "Texture Configuration"
        TextureParameter["TextureParameter"]
        TextureFormatType["TextureFormatType<br/>R8G8B8A8_UNORM<br/>BC1/BC2/BC3<br/>R16G16B16A16_FLOAT"]
        TextureUsageType["TextureUsageType<br/>RenderTarget<br/>Array<br/>External"]
    end
    
    subgraph "Pipeline Configuration"
        PipelineStateParameter["PipelineStateParameter"]
        TopologyType["TopologyType<br/>Triangle<br/>Line<br/>Point"]
        BlendFuncType["BlendFuncType<br/>SrcAlpha<br/>OneMinusSrcAlpha"]
        DepthFuncType["DepthFuncType<br/>Less<br/>GreaterEqual"]
    end
    
    subgraph "Vertex Layout Configuration"
        VertexLayoutElement["VertexLayoutElement"]
        VertexLayoutFormat["VertexLayoutFormat<br/>R32G32B32A32_FLOAT<br/>R8G8B8A8_UNORM"]
    end
    
    TextureParameter --> TextureFormatType
    TextureParameter --> TextureUsageType
    
    PipelineStateParameter --> TopologyType
    PipelineStateParameter --> BlendFuncType
    PipelineStateParameter --> DepthFuncType
    
    VertexLayoutElement --> VertexLayoutFormat
```

**Sources:** [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:47-82](), [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:229-239](), [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:445-469](), [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:360-382]()

## Renderer Implementations

### Legacy Direct API Renderers

The legacy renderers provide direct implementations for older or simpler graphics APIs:

| Renderer | API Target | Module |
|----------|------------|--------|
| `EffekseerRendererGL` | OpenGL 3.x/4.x | OpenGL ES 2.0/3.x support |
| `EffekseerRendererDX9` | DirectX 9.0c | Legacy Windows DirectX |
| `EffekseerRendererDX11` | DirectX 11 | Modern Windows DirectX |

Each legacy renderer follows the same header structure pattern:

- `EffekseerRenderer[API].Base.Pre.h` - Base definitions and prerequisites
- `EffekseerRenderer[API].Renderer.h` - Main renderer implementation

**Sources:** [Dev/Cpp/EffekseerRendererGL/EffekseerRendererGL.h:5-6](), [Dev/Cpp/EffekseerRendererDX11/EffekseerRendererDX11.h:5-6](), [Dev/Cpp/EffekseerRendererDX9/EffekseerRendererDX9.h:5-6]()

### Modern LLGI-based Renderers

The modern renderers utilize the LLGI (Low Level Graphics Interface) abstraction layer to provide unified implementations across next-generation graphics APIs:

| Renderer | API Target | LLGI Integration |
|----------|------------|------------------|
| `EffekseerRendererDX12` | DirectX 12 | `#include <EffekseerRendererLLGI/Common.h>` |
| `EffekseerRendererMetal` | Metal (macOS/iOS) | `#include <EffekseerRendererLLGI/Common.h>` |
| `EffekseerRendererVulkan` | Vulkan | `#include <EffekseerRendererLLGI/Common.h>` |

The LLGI-based approach allows sharing common implementation code while providing API-specific optimizations where needed.

**Sources:** [Dev/Cpp/EffekseerRendererMetal/EffekseerRendererMetal.h:7](), [Dev/Cpp/EffekseerRendererDX12/EffekseerRendererDX12.h:7](), [Dev/Cpp/EffekseerRendererVulkan/EffekseerRendererVulkan.h:7]()

## Drawing Operations and Resource Binding

The rendering system uses parameter structures to encapsulate all the state needed for draw calls and compute dispatches:

### DrawParameter Structure

The `DrawParameter` structure consolidates all resources needed for a single draw call:

| Field | Purpose | Limits |
|-------|---------|--------|
| `VertexBufferPtr` | Vertex data source | Single buffer |
| `IndexBufferPtr` | Index data source | Single buffer |
| `PipelineStatePtr` | Render state configuration | Single pipeline |
| `VertexUniformBufferPtrs` | Vertex shader uniforms | 4 buffer slots |
| `PixelUniformBufferPtrs` | Pixel shader uniforms | 4 buffer slots |
| `ResourceBinders` | Textures and compute buffers | 16 resource slots |

**Sources:** [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:306-333]()

### Resource Binding System

The system uses a flexible `ResourceBinder` variant type to handle different resource types:

```mermaid
graph TB
    ResourceBinder["ResourceBinder<br/>std::variant"]
    
    NullBinder["std::nullptr_t<br/>Empty Slot"]
    TextureBinder["TextureBinder<br/>Texture + Sampling State"]
    ComputeBufferBinder["ComputeBufferBinder<br/>Buffer + Access Mode"]
    
    TextureRef["TextureRef"]
    TextureWrapType["TextureWrapType<br/>Clamp/Repeat"]
    TextureSamplingType["TextureSamplingType<br/>Linear/Nearest"]
    
    ComputeBufferRef["ComputeBufferRef"]
    ReadOnlyFlag["ReadOnly<br/>bool"]
    
    ResourceBinder --> NullBinder
    ResourceBinder --> TextureBinder
    ResourceBinder --> ComputeBufferBinder
    
    TextureBinder --> TextureRef
    TextureBinder --> TextureWrapType
    TextureBinder --> TextureSamplingType
    
    ComputeBufferBinder --> ComputeBufferRef
    ComputeBufferBinder --> ReadOnlyFlag
```

**Sources:** [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:293-304](), [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:281-291]()

---

# Page: Renderer Backend Implementations

# Renderer Backend Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Dev/Cpp/CMakeLists.txt
- Dev/Cpp/Effekseer/CMakeLists.txt
- Dev/Cpp/EffekseerMaterialEditor/CMakeLists.txt
- Dev/Cpp/EffekseerRendererDX11/EffekseerRendererDX11.h
- Dev/Cpp/EffekseerRendererDX12/EffekseerRendererDX12.h
- Dev/Cpp/EffekseerRendererDX9/EffekseerRendererDX9.h
- Dev/Cpp/EffekseerRendererGL/EffekseerRendererGL.h
- Dev/Cpp/EffekseerRendererMetal/EffekseerRendererMetal.h
- Dev/Cpp/EffekseerRendererVulkan/EffekseerRendererVulkan.h
- Dev/Cpp/Test/CMakeLists.txt
- Dev/Cpp/Viewer/CMakeLists.txt
- Examples/CustomAsyncLoader/CMakeLists.txt
- Examples/CustomLoader/CMakeLists.txt
- Examples/Distortion/CMakeLists.txt
- Examples/NetworkClient/CMakeLists.txt
- Examples/NetworkServer/CMakeLists.txt
- Examples/OpenGL/CMakeLists.txt
- Examples/SortHandle/CMakeLists.txt
- Examples/Trigger/CMakeLists.txt

</details>



## Purpose and Scope

This document describes the six graphics API backends that render Effekseer particle effects: OpenGL, DirectX 9, DirectX 11, DirectX 12, Vulkan, and Metal. It covers the two-tier architecture (legacy direct implementations vs. LLGI-based abstraction), build configuration, and shared renderer components.

For information about the abstract graphics device interface used by the viewer, see [Graphics Device Abstraction](#2.5). For details on how the Manager dispatches rendering commands to these backends, see [EffectNode Types and Rendering Pipeline](#2.3).

---

## Architecture Overview

Effekseer's renderer backends are divided into two architectural tiers based on implementation approach and maturity.

### Two-Tier Renderer Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        Manager["Effekseer::Manager"]
    end
    
    subgraph "Legacy Direct Implementations"
        RendererGL["EffekseerRendererGL"]
        RendererDX9["EffekseerRendererDX9"]
        RendererDX11["EffekseerRendererDX11"]
        RendererCommon["EffekseerRendererCommon<br/>Shared Utilities"]
    end
    
    subgraph "LLGI-Based Implementations"
        RendererLLGI["EffekseerRendererLLGI<br/>Shared LLGI Code"]
        RendererDX12["EffekseerRendererDX12"]
        RendererVulkan["EffekseerRendererVulkan"]
        RendererMetal["EffekseerRendererMetal"]
    end
    
    subgraph "LLGI Abstraction Layer"
        LLGICore["LLGI Core"]
        LLGIDx12["LLGI::Graphics DX12"]
        LLGIVulkan["LLGI::Graphics Vulkan"]
        LLGIMetal["LLGI::Graphics Metal"]
    end
    
    subgraph "Platform APIs"
        OpenGLAPI["OpenGL API"]
        DX9API["DirectX 9 API"]
        DX11API["DirectX 11 API"]
        DX12API["DirectX 12 API"]
        VulkanAPI["Vulkan API"]
        MetalAPI["Metal API"]
    end
    
    subgraph "Shader Compilation"
        Glslang["glslang<br/>SPIR-V Compiler"]
    end
    
    App --> Manager
    Manager --> RendererGL
    Manager --> RendererDX9
    Manager --> RendererDX11
    Manager --> RendererDX12
    Manager --> RendererVulkan
    Manager --> RendererMetal
    
    RendererCommon --> RendererGL
    RendererCommon --> RendererDX9
    RendererCommon --> RendererDX11
    
    RendererGL --> OpenGLAPI
    RendererDX9 --> DX9API
    RendererDX11 --> DX11API
    
    RendererLLGI --> RendererDX12
    RendererLLGI --> RendererVulkan
    RendererLLGI --> RendererMetal
    
    RendererDX12 --> LLGICore
    RendererVulkan --> LLGICore
    RendererMetal --> LLGICore
    
    LLGICore --> LLGIDx12
    LLGICore --> LLGIVulkan
    LLGICore --> LLGIMetal
    
    LLGIDx12 --> DX12API
    LLGIVulkan --> VulkanAPI
    LLGIMetal --> MetalAPI
    
    LLGIVulkan --> Glslang
```

**Sources:** [CMakeLists.txt:35-52](), [Dev/Cpp/CMakeLists.txt:71-136]()

### Backend Classification

| Backend | Tier | Module Directory | Build Option | Primary Platforms |
|---------|------|-----------------|--------------|-------------------|
| OpenGL | Legacy | `EffekseerRendererGL/` | `BUILD_GL` | Windows, Linux, macOS |
| DirectX 9 | Legacy | `EffekseerRendererDX9/` | `BUILD_DX9` | Windows only |
| DirectX 11 | Legacy | `EffekseerRendererDX11/` | `BUILD_DX11` | Windows only |
| DirectX 12 | LLGI-Based | `EffekseerRendererDX12/` | `BUILD_DX12` | Windows only |
| Vulkan | LLGI-Based | `EffekseerRendererVulkan/` | `BUILD_VULKAN` | Windows, Linux |
| Metal | LLGI-Based | `EffekseerRendererMetal/` | `BUILD_METAL` | macOS, iOS |

**Legacy renderers** directly implement platform-specific graphics APIs and share common utilities through `EffekseerRendererCommon`. They have higher importance scores (OpenGL: 41.41, DX11: 27.99, DX9: 23.58), indicating they are mature and widely used.

**LLGI-based renderers** use the Low-Level Graphics Interface abstraction layer (`LLGI`) to isolate modern API complexity. They have lower importance scores (Metal: 14.94, DX12: 13.84, Vulkan: 10.34), suggesting they are newer implementations.

**Sources:** [CMakeLists.txt:35-52](), [Dev/Cpp/CMakeLists.txt:82-136]()

---

## Legacy Renderer Implementations

Legacy renderers directly implement graphics APIs without an intermediate abstraction layer. They follow a consistent structure across OpenGL, DirectX 9, and DirectX 11.

### Module Structure

```mermaid
graph TB
    subgraph "EffekseerRendererGL"
        GLHeader["EffekseerRendererGL.h<br/>Public API Header"]
        GLBasePre["EffekseerRendererGL.Base.Pre.h<br/>Forward Declarations"]
        GLRenderer["EffekseerRendererGL.Renderer.h<br/>Renderer Interface"]
    end
    
    subgraph "EffekseerRendererDX11"
        DX11Header["EffekseerRendererDX11.h<br/>Public API Header"]
        DX11BasePre["EffekseerRendererDX11.Base.Pre.h<br/>Forward Declarations"]
        DX11Renderer["EffekseerRendererDX11.Renderer.h<br/>Renderer Interface"]
    end
    
    subgraph "EffekseerRendererDX9"
        DX9Header["EffekseerRendererDX9.h<br/>Public API Header"]
        DX9BasePre["EffekseerRendererDX9.Base.Pre.h<br/>Forward Declarations"]
        DX9Renderer["EffekseerRendererDX9.Renderer.h<br/>Renderer Interface"]
    end
    
    subgraph "EffekseerRendererCommon"
        RendererCommon["Shared Renderer Utilities<br/>• Vertex Buffers<br/>• Index Buffers<br/>• Shader Management<br/>• Material Parameters"]
    end
    
    GLHeader --> GLBasePre
    GLHeader --> GLRenderer
    DX11Header --> DX11BasePre
    DX11Header --> DX11Renderer
    DX9Header --> DX9BasePre
    DX9Header --> DX9Renderer
    
    GLRenderer -.uses.-> RendererCommon
    DX11Renderer -.uses.-> RendererCommon
    DX9Renderer -.uses.-> RendererCommon
```

**Sources:** [Dev/Cpp/EffekseerRendererGL/EffekseerRendererGL.h:1-9](), [Dev/Cpp/EffekseerRendererDX11/EffekseerRendererDX11.h:1-9](), [Dev/Cpp/EffekseerRendererDX9/EffekseerRendererDX9.h:1-9]()

### Header File Pattern

All legacy renderers follow an identical header structure:

**OpenGL:**
```cpp
// EffekseerRendererGL.h
#include "EffekseerRendererGL/EffekseerRendererGL.Base.Pre.h"
#include "EffekseerRendererGL/EffekseerRendererGL.Renderer.h"
```

**DirectX 11:**
```cpp
// EffekseerRendererDX11.h
#include "EffekseerRendererDX11/EffekseerRendererDX11.Base.Pre.h"
#include "EffekseerRendererDX11/EffekseerRendererDX11.Renderer.h"
```

**DirectX 9:**
```cpp
// EffekseerRendererDX9.h
#include "EffekseerRendererDX9/EffekseerRendererDX9.Base.Pre.h"
#include "EffekseerRendererDX9/EffekseerRendererDX9.Renderer.h"
```

The `Base.Pre.h` file contains forward declarations and preprocessor configuration, while `Renderer.h` defines the renderer interface and factory functions.

**Sources:** [Dev/Cpp/EffekseerRendererGL/EffekseerRendererGL.h:1-9](), [Dev/Cpp/EffekseerRendererDX11/EffekseerRendererDX11.h:1-9](), [Dev/Cpp/EffekseerRendererDX9/EffekseerRendererDX9.h:1-9]()

### OpenGL Renderer Configuration

OpenGL supports multiple API versions through compile-time definitions:

| Definition | API Version | Platforms |
|------------|-------------|-----------|
| `__EFFEKSEER_RENDERER_GLES2__` | OpenGL ES 2.0 | Mobile, Web |
| `__EFFEKSEER_RENDERER_GLES3__` | OpenGL ES 3.0 | Mobile, Web |
| `__EFFEKSEER_RENDERER_GL3__` | OpenGL 3.x+ | Desktop |

These are set via CMake options `USE_OPENGLES2`, `USE_OPENGLES3`, and `USE_OPENGL3`.

**Sources:** [Dev/Cpp/CMakeLists.txt:30-69]()

---

## LLGI-Based Renderer Implementations

Modern renderers (DirectX 12, Vulkan, Metal) use the LLGI abstraction layer to manage low-level graphics API complexity.

### LLGI Architecture Integration

```mermaid
graph TB
    subgraph "Renderer Layer"
        DX12Renderer["EffekseerRendererDX12"]
        VulkanRenderer["EffekseerRendererVulkan"]
        MetalRenderer["EffekseerRendererMetal"]
    end
    
    subgraph "LLGI Common Layer"
        LLGICommon["EffekseerRendererLLGI/Common.h<br/>Shared LLGI Integration"]
        LLGIRendererImpl["LLGI Renderer Implementation<br/>• Command Buffers<br/>• Resource Management<br/>• Pipeline States"]
    end
    
    subgraph "LLGI Core"
        LLGIGraphicsDevice["LLGI::Graphics<br/>Device Interface"]
        LLGICommandList["LLGI::CommandList"]
        LLGIRenderPass["LLGI::RenderPass"]
        LLGITexture["LLGI::Texture"]
        LLGIBuffer["LLGI::VertexBuffer<br/>LLGI::IndexBuffer"]
    end
    
    subgraph "LLGI Backend Implementations"
        LLGIDx12Impl["LLGI DX12 Backend"]
        LLGIVulkanImpl["LLGI Vulkan Backend"]
        LLGIMetalImpl["LLGI Metal Backend"]
    end
    
    DX12Renderer --> LLGICommon
    VulkanRenderer --> LLGICommon
    MetalRenderer --> LLGICommon
    
    LLGICommon --> LLGIRendererImpl
    
    LLGIRendererImpl --> LLGIGraphicsDevice
    LLGIRendererImpl --> LLGICommandList
    LLGIRendererImpl --> LLGIRenderPass
    LLGIRendererImpl --> LLGITexture
    LLGIRendererImpl --> LLGIBuffer
    
    LLGIGraphicsDevice --> LLGIDx12Impl
    LLGIGraphicsDevice --> LLGIVulkanImpl
    LLGIGraphicsDevice --> LLGIMetalImpl
```

**Sources:** [Dev/Cpp/EffekseerRendererMetal/EffekseerRendererMetal.h:1-10](), [Dev/Cpp/EffekseerRendererDX12/EffekseerRendererDX12.h:1-10](), [Dev/Cpp/EffekseerRendererVulkan/EffekseerRendererVulkan.h:1-10]()

### Header File Pattern with LLGI

Modern renderers include the LLGI common header:

**DirectX 12:**
```cpp
// EffekseerRendererDX12.h
#include "EffekseerRendererDX12/EffekseerRendererDX12.Base.Pre.h"
#include "EffekseerRendererDX12/EffekseerRendererDX12.Renderer.h"
#include <EffekseerRendererLLGI/Common.h>
```

**Vulkan:**
```cpp
// EffekseerRendererVulkan.h
#include "EffekseerRendererVulkan/EffekseerRendererVulkan.Base.Pre.h"
#include "EffekseerRendererVulkan/EffekseerRendererVulkan.Renderer.h"
#include <EffekseerRendererLLGI/Common.h>
```

**Metal:**
```cpp
// EffekseerRendererMetal.h
#include "EffekseerRendererMetal/EffekseerRendererMetal.Base.Pre.h"
#include "EffekseerRendererMetal/EffekseerRendererMetal.Renderer.h"
#include <EffekseerRendererLLGI/Common.h>
```

The additional `EffekseerRendererLLGI/Common.h` inclusion provides shared LLGI-specific utilities and type definitions.

**Sources:** [Dev/Cpp/EffekseerRendererMetal/EffekseerRendererMetal.h:1-10](), [Dev/Cpp/EffekseerRendererDX12/EffekseerRendererDX12.h:1-10](), [Dev/Cpp/EffekseerRendererVulkan/EffekseerRendererVulkan.h:1-10]()

### Vulkan Shader Compilation

Vulkan requires SPIR-V shader compilation via `glslang`:

```mermaid
graph LR
    GLSLShader["GLSL Shader Source"]
    Glslang["glslang Compiler"]
    SPIRV["SPIR-V Binary"]
    VulkanPipeline["Vulkan Pipeline"]
    
    GLSLShader --> Glslang
    Glslang --> SPIRV
    SPIRV --> VulkanPipeline
```

The build system integrates `glslang` as a submodule when `BUILD_VULKAN` is enabled:

- `glslang` source directory: `Dev/Cpp/3rdParty/glslang/`
- CMake configuration disables unnecessary components (HLSL, tests, binaries)
- Include directories exported via `GLSLANG_INCLUDE_DIR`

**Sources:** [CMakeLists.txt:174-207]()

---

## Build Configuration

### CMake Renderer Options

```mermaid
graph TB
    subgraph "Root CMakeLists.txt"
        BuildOptions["Renderer Build Options"]
        BuildGL["BUILD_GL = ON"]
        BuildDX9["BUILD_DX9 = ON (Windows only)"]
        BuildDX11["BUILD_DX11 = ON (Windows only)"]
        BuildDX12["BUILD_DX12 = ON (Windows only)"]
        BuildVulkan["BUILD_VULKAN = OFF (opt-in)"]
        BuildMetal["BUILD_METAL = ON (Apple only)"]
    end
    
    subgraph "Dev/Cpp/CMakeLists.txt"
        BuildCommon["add_subdirectory(EffekseerRendererCommon)"]
        BuildLLGI["add_subdirectory(3rdParty/LLGI)<br/>(if DX12, Metal, or Vulkan)"]
        BuildRendererDirs["add_subdirectory for each enabled renderer"]
    end
    
    subgraph "Renderer Libraries"
        EffekseerRendererCommon["EffekseerRendererCommon<br/>Static Library"]
        LLGI["LLGI<br/>Static Library"]
        RendererLibs["EffekseerRendererGL<br/>EffekseerRendererDX9<br/>EffekseerRendererDX11<br/>EffekseerRendererDX12<br/>EffekseerRendererVulkan<br/>EffekseerRendererMetal"]
    end
    
    BuildOptions --> BuildGL
    BuildOptions --> BuildDX9
    BuildOptions --> BuildDX11
    BuildOptions --> BuildDX12
    BuildOptions --> BuildVulkan
    BuildOptions --> BuildMetal
    
    BuildOptions --> BuildCommon
    BuildOptions --> BuildLLGI
    BuildOptions --> BuildRendererDirs
    
    BuildCommon --> EffekseerRendererCommon
    BuildLLGI --> LLGI
    BuildRendererDirs --> RendererLibs
```

**Sources:** [CMakeLists.txt:35-52](), [Dev/Cpp/CMakeLists.txt:71-136]()

### Platform-Specific Defaults

The build system automatically enables appropriate renderers based on the target platform:

**Windows:**
```cmake
option(BUILD_DX9 "Build DirectX9 modules" ON)
option(BUILD_DX11 "Build DirectX11 modules" ON)
option(BUILD_DX12 "Build DirectX12 modules" ON)
```

**Non-Windows:**
```cmake
option(BUILD_DX9 "Build DirectX9 modules" OFF)
option(BUILD_DX11 "Build DirectX11 modules" OFF)
option(BUILD_DX12 "Build DirectX12 modules" OFF)
```

**Apple:**
```cmake
option(BUILD_METAL "Build metal modules" ON)
```

**Non-Apple:**
```cmake
option(BUILD_METAL "Build metal modules" OFF)
```

**All Platforms:**
```cmake
option(BUILD_GL "Build OpenGL" ON)
option(BUILD_VULKAN "Build vulkan modules" OFF)  # Opt-in
```

**Sources:** [CMakeLists.txt:35-52]()

### LLGI Build Dependencies

When any LLGI-based renderer is enabled, the build system configures the LLGI submodule:

```cmake
if(BUILD_DX12 OR BUILD_METAL OR BUILD_VULKAN)
  set(USE_CREATE_COMPILER_FUNCTION OFF CACHE BOOL "For LLGI" FORCE)
  set(USE_THIRDPARTY_DIRECTORY ON CACHE BOOL "For LLGI" FORCE)
  
  if(BUILD_VULKAN)
    set(GLSLANG_INCLUDE_DIR "${GLSLANG_INCLUDE_DIR}" CACHE STRING "For LLGI" FORCE)
  endif()
  
  add_subdirectory(3rdParty/LLGI)
  set_target_properties(LLGI PROPERTIES FOLDER Thirdparty)
  
  add_subdirectory(EffekseerRendererLLGI)
  set_property(TARGET EffekseerRendererLLGI PROPERTY FOLDER Libraries)
endif()
```

The LLGI configuration:
- Disables compiler function creation (handled externally)
- Enables third-party directory structure
- Links `glslang` when Vulkan is enabled
- Builds `EffekseerRendererLLGI` shared code

**Sources:** [Dev/Cpp/CMakeLists.txt:82-106]()

### Vulkan-Specific Configuration

Vulkan requires additional build steps for shader compilation:

```cmake
if(BUILD_VULKAN)
  set(BUILD_VULKAN ON CACHE BOOL "For LLGI" FORCE)
  set(BUILD_VULKAN_COMPILER ON CACHE BOOL "For LLGI" FORCE)
  add_definitions(-D__EFFEKSEER_BUILD_VULKAN__)
  
  # Configure glslang
  set(ENABLE_HLSL OFF CACHE BOOL "For glslang" FORCE)
  set(ENABLE_CTEST OFF CACHE BOOL "For glslang" FORCE)
  set(ENABLE_GLSLANG_BINARIES OFF CACHE BOOL "For glslang" FORCE)
  set(ENABLE_OPT OFF CACHE BOOL "For glslang" FORCE)
  
  set(GLSLANG_INCLUDE_DIR 
      "${CMAKE_CURRENT_SOURCE_DIR}/Dev/Cpp/3rdParty/glslang/"
      "${CMAKE_CURRENT_SOURCE_DIR}/Dev/Cpp/3rdParty/")
  add_subdirectory(Dev/Cpp/3rdParty/glslang/)
endif()
```

This configuration:
- Enables Vulkan compiler support in LLGI
- Defines `__EFFEKSEER_BUILD_VULKAN__` preprocessor symbol
- Disables unnecessary `glslang` features
- Exports `glslang` include directories

**Sources:** [CMakeLists.txt:77-207]()

---

## Shared Components

### EffekseerRendererCommon

`EffekseerRendererCommon` provides platform-agnostic rendering utilities shared across legacy renderers.

**Build Integration:**
```cmake
add_subdirectory(EffekseerRendererCommon)
set_property(TARGET EffekseerRendererCommon PROPERTY FOLDER Libraries)
```

**Purpose:**
- Vertex buffer management abstractions
- Index buffer management abstractions  
- Shader parameter structures
- Material parameter resolution
- Common rendering algorithms

This library is built before any renderer and linked by OpenGL, DirectX 9, and DirectX 11 implementations.

**Sources:** [Dev/Cpp/CMakeLists.txt:74-75]()

### Renderer Subdirectory Build Order

```mermaid
graph TB
    BuildStart["CMake Configuration"]
    
    BuildCommon["Build EffekseerRendererCommon"]
    
    CheckLLGI{"BUILD_DX12 OR<br/>BUILD_METAL OR<br/>BUILD_VULKAN?"}
    BuildLLGI["Build LLGI"]
    BuildRendererLLGI["Build EffekseerRendererLLGI"]
    
    CheckDX9{"BUILD_DX9?"}
    BuildDX9["Build EffekseerRendererDX9"]
    
    CheckDX11{"BUILD_DX11?"}
    BuildDX11["Build EffekseerRendererDX11"]
    
    CheckGL{"BUILD_GL?"}
    BuildGL["Build EffekseerRendererGL"]
    
    CheckDX12{"BUILD_DX12?"}
    BuildDX12["Build EffekseerRendererDX12"]
    
    CheckMetal{"BUILD_METAL?"}
    BuildMetal["Build EffekseerRendererMetal"]
    
    CheckVulkan{"BUILD_VULKAN?"}
    BuildVulkan["Build EffekseerRendererVulkan"]
    
    BuildStart --> BuildCommon
    BuildCommon --> CheckLLGI
    
    CheckLLGI -->|Yes| BuildLLGI
    CheckLLGI -->|No| CheckDX9
    BuildLLGI --> BuildRendererLLGI
    BuildRendererLLGI --> CheckDX9
    
    CheckDX9 -->|Yes| BuildDX9
    CheckDX9 -->|No| CheckDX11
    BuildDX9 --> CheckDX11
    
    CheckDX11 -->|Yes| BuildDX11
    CheckDX11 -->|No| CheckGL
    BuildDX11 --> CheckGL
    
    CheckGL -->|Yes| BuildGL
    CheckGL -->|No| CheckDX12
    BuildGL --> CheckDX12
    
    CheckDX12 -->|Yes| BuildDX12
    CheckDX12 -->|No| CheckMetal
    BuildDX12 --> CheckMetal
    
    CheckMetal -->|Yes| BuildMetal
    CheckMetal -->|No| CheckVulkan
    BuildMetal --> CheckVulkan
    
    CheckVulkan -->|Yes| BuildVulkan
    CheckVulkan -->|No| BuildStart
```

**Sources:** [Dev/Cpp/CMakeLists.txt:71-136]()

---

## Test and Example Integration

### Test Framework Renderer Support

The test framework validates all enabled renderers:

```cmake
# Test/CMakeLists.txt
list(APPEND common_lib EffekseerRendererGL)

if(WIN32)
  list(APPEND common_lib EffekseerRendererDX11)
  list(APPEND common_lib EffekseerRendererDX9)
endif()

if(BUILD_DX12 OR BUILD_METAL OR BUILD_VULKAN)
  list(APPEND common_lib LLGI)
endif()

if(BUILD_DX12)
  list(APPEND common_lib EffekseerRendererDX12)
endif()

if(BUILD_METAL)
  list(APPEND common_lib EffekseerRendererMetal)
endif()

if(BUILD_VULKAN)
  list(APPEND common_lib EffekseerRendererVulkan)
endif()
```

This allows the `TestCpp` executable to run screenshot validation and runtime tests across all configured backends.

**Sources:** [Dev/Cpp/Test/CMakeLists.txt:35-63]()

### Example Applications

Example applications demonstrate renderer usage patterns:

**Single Renderer (OpenGL only):**
```cmake
# Examples/OpenGL/CMakeLists.txt
target_link_libraries(Example_OpenGL PRIVATE 
    Effekseer 
    EffekseerRendererGL 
    Example_Utils
    ${EFK_EXAMPLES_GLFW})
```

**Multiple Renderers:**
```cmake
# Examples/CustomLoader/CMakeLists.txt
set(MODULE_LIBRARIES Effekseer EffekseerRendererGL ${EFK_EXAMPLES_GLFW} Example_Utils)

if(WIN32)
  list(APPEND MODULE_LIBRARIES EffekseerRendererDX9)
  list(APPEND MODULE_LIBRARIES EffekseerRendererDX11)
endif()
```

Examples conditionally link renderers based on platform and build configuration, demonstrating the flexibility of the multi-backend architecture.

**Sources:** [Examples/OpenGL/CMakeLists.txt:12-14](), [Examples/CustomLoader/CMakeLists.txt:31-38]()

---

## Viewer Application Integration

The viewer application (used by the editor for preview) links multiple renderers:

**Windows:**
```cmake
target_link_libraries(Viewer PRIVATE 
    EffekseerRendererDX11 
    EffekseerRendererGL
    EffekseerSoundOSMixer)
```

**macOS/Linux:**
```cmake
target_link_libraries(Viewer PRIVATE 
    EffekseerRendererGL 
    ${OpenAL_LIBRARY}
    ${OPENGL_LIBRARIES})
```

This allows the editor to select the appropriate renderer at runtime based on user preferences or platform capabilities.

**Sources:** [Dev/Cpp/Viewer/CMakeLists.txt:154-195]()

---

# Page: Graphics Device Abstraction

# Graphics Platform Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Viewer/EffekseerTool/EffekseerTool.Base.h
- Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.cpp
- Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.h
- Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.cpp
- Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.h
- Dev/Cpp/Viewer/Graphics/efk.Graphics.h
- Dev/Editor/Effekseer/GUI/Dock/Recorder.cs

</details>



This document covers the graphics platform abstraction layer in Effekseer, which provides a unified interface for graphics operations across multiple APIs while supporting platform-specific optimizations and rendering capabilities. This abstraction enables both the runtime engine and editor applications to work seamlessly across DirectX, OpenGL, Metal, and Vulkan backends.

For information about the higher-level rendering system and multi-API backend implementations, see [Rendering System](#2.3). For details about material compilation and shader generation across platforms, see [Material System](#2.5).

## Core Backend Abstraction

The foundation of Effekseer's graphics abstraction is the `Effekseer::Backend::GraphicsDevice` class, which defines a platform-agnostic interface for all graphics operations. This interface abstracts core graphics concepts including vertex and index buffers, textures, shaders, and rendering pipelines.

```mermaid
classDiagram
    class GraphicsDevice {
        +CreateVertexBuffer()
        +CreateIndexBuffer()
        +CreateTexture()
        +CreateShader()
        +CreatePipelineState()
        +Draw()
        +SetViewport()
        +BeginRenderPass()
        +EndRenderPass()
    }
    
    class VertexBuffer {
        +UpdateData()
    }
    
    class IndexBuffer {
        +UpdateData()
        +GetStrideType()
        +GetElementCount()
    }
    
    class Texture {
        +GetParameter()
    }
    
    class Shader {
    }
    
    class PipelineState {
    }
    
    GraphicsDevice --> VertexBuffer : "creates"
    GraphicsDevice --> IndexBuffer : "creates"
    GraphicsDevice --> Texture : "creates"
    GraphicsDevice --> Shader : "creates"
    GraphicsDevice --> PipelineState : "creates"
```

The `GraphicsDevice` interface supports comprehensive graphics operations including resource creation, pipeline management, and rendering commands. Key parameters and enums define texture formats, blend states, and vertex layouts in a platform-neutral manner.

**Sources:** [Dev/Cpp/Effekseer/Effekseer/Backend/GraphicsDevice.h:495-702]()

## Platform-Specific Graphics Implementations

The viewer components implement platform-specific graphics classes that inherit from the base `efk::Graphics` interface. These implementations handle platform-specific device initialization, resource management, and presentation.

```mermaid
graph TB
    subgraph "Graphics Abstraction Layer"
        Graphics["efk::Graphics<br/>Base Interface"]
        
        subgraph "Platform Implementations"
            GraphicsDX11["efk::GraphicsDX11<br/>DirectX 11 Implementation"]
            GraphicsGL["efk::GraphicsGL<br/>OpenGL Implementation"]
        end
        
        subgraph "Backend Integration"
            BackendDevice["Effekseer::Backend::GraphicsDevice<br/>Platform Abstraction"]
            DX11Backend["EffekseerRendererDX11::Backend::GraphicsDevice"]
            GLBackend["EffekseerRendererGL::Backend::GraphicsDevice"]
        end
    end
    
    Graphics --> GraphicsDX11
    Graphics --> GraphicsGL
    
    GraphicsDX11 --> DX11Backend
    GraphicsGL --> GLBackend
    
    DX11Backend --> BackendDevice
    GLBackend --> BackendDevice
```

### DirectX 11 Implementation

The `GraphicsDX11` class provides a complete DirectX 11 implementation with device management, swap chain creation, and render target handling. It initializes the D3D11 device with appropriate feature levels and manages the presentation pipeline.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Device Management | D3D11 device and context creation | `Initialize()`, `ResetDevice()` |
| Swap Chain | Window presentation | `Present()`, `Resize()` |
| Render Targets | Framebuffer management | `SetRenderTarget()`, `Clear()` |
| Texture Operations | Texture copying and saving | `CopyTo()`, `SaveTexture()` |

**Sources:** [Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.cpp:42-187](), [Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.h:14-81]()

### OpenGL Implementation

The `GraphicsGL` class implements OpenGL-specific functionality including framebuffer management, texture operations, and viewport handling. It creates framebuffers for render-to-texture operations and manages OpenGL state.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Framebuffer Management | OpenGL framebuffer creation | `Initialize()`, `SetRenderTarget()` |
| Texture Operations | Texture copying and blitting | `CopyTo()`, `ResolveRenderTarget()` |
| State Management | OpenGL state handling | `Clear()`, `Present()` |

**Sources:** [Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.cpp:57-315](), [Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.h:14-59]()

## Viewer Graphics Interface

The base `efk::Graphics` class defines the common interface that all platform-specific implementations must support. This interface focuses on high-level operations needed by the viewer applications.

```mermaid
classDiagram
    class Graphics {
        +Initialize()
        +Present()
        +Resize()
        +SetRenderTarget()
        +Clear()
        +CopyTo()
        +SaveTexture()
        +ResolveRenderTarget()
        +CheckFormatSupport()
        +GetMultisampleLevel()
        +GetGraphicsDevice()
    }
    
    class TextureFeatureType {
        <<enumeration>>
        Texture2D
        MultisampledTexture2DRenderTarget
        MultisampledTexture2DResolve
    }
    
    Graphics --> TextureFeatureType : "uses"
```

The interface supports essential operations including initialization, presentation, render target management, and texture operations. The `Presented` callback function allows integration with presentation timing systems.

**Sources:** [Dev/Cpp/Viewer/Graphics/efk.Graphics.h:24-72]()

## Recording and Texture Operations

The graphics abstraction supports comprehensive texture operations essential for effect recording and export functionality. These operations enable frame capture, texture format conversion, and multi-sampling resolve operations.

```mermaid
graph LR
    subgraph "Texture Operations"
        SourceTexture["Source Texture<br/>Backend::TextureRef"]
        DestTexture["Destination Texture<br/>Backend::TextureRef"]
        PixelBuffer["Pixel Buffer<br/>std::vector&lt;Color&gt;"]
    end
    
    subgraph "Graphics Operations"
        CopyTo["CopyTo()<br/>Texture-to-Texture Copy"]
        SaveTexture["SaveTexture()<br/>Texture-to-Memory"]
        ResolveRT["ResolveRenderTarget()<br/>MSAA Resolve"]
    end
    
    SourceTexture --> CopyTo
    CopyTo --> DestTexture
    
    SourceTexture --> SaveTexture
    SaveTexture --> PixelBuffer
    
    SourceTexture --> ResolveRT
    ResolveRT --> DestTexture
```

### Texture Format Support

The abstraction includes comprehensive texture format support with platform-specific capability checking:

| Format Category | Supported Formats | Platform Considerations |
|----------------|-------------------|------------------------|
| Standard Color | R8G8B8A8_UNORM, B8G8R8A8_UNORM | Universal support |
| HDR Formats | R16G16B16A16_FLOAT, R32G32B32A32_FLOAT | Modern GPU requirement |
| Compressed | BC1, BC2, BC3 | DirectX native, OpenGL via extensions |
| Depth Formats | D24S8, D32, D32S8 | Platform-specific implementation |

**Sources:** [Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.cpp:367-417](), [Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.cpp:83-121]()

## Effect Recording Integration

The `EffectRecorder` class demonstrates how the graphics abstraction integrates with higher-level systems to provide effect recording capabilities. It uses the graphics interface to capture rendered frames and export them in various formats.

```mermaid
graph TB
    subgraph "Recording Pipeline"
        EffectRecorder["EffectRecorder<br/>Recording Controller"]
        RenderTarget["RenderImage<br/>Render Target"]
        Graphics["Graphics Interface<br/>Platform Abstraction"]
        
        subgraph "Export Formats"
            SpriteCallback["RecorderCallbackSprite<br/>PNG Sequence"]
            GifCallback["RecorderCallbackGif<br/>Animated GIF"]
            AviCallback["RecorderCallbackAvi<br/>Video Export"]
        end
    end
    
    EffectRecorder --> RenderTarget
    RenderTarget --> Graphics
    Graphics --> SpriteCallback
    Graphics --> GifCallback
    Graphics --> AviCallback
```

The recording system leverages the `SaveTexture()` method to extract pixel data from rendered frames, demonstrating the practical utility of the graphics abstraction for complex operations like effect export and analysis.

**Sources:** [Dev/Cpp/Viewer/Recorder/EffectRecorder.cpp:308-437](), [Dev/Cpp/Viewer/Recorder/EffectRecorder.h:14-55]()

## SWIG Integration Bridge

The graphics abstraction integrates with the C# editor applications through SWIG bindings, exposing key graphics functionality to the managed code environment.

```mermaid
graph LR
    subgraph "C# Editor"
        EditorApp["Editor Application<br/>Managed Code"]
        GraphicsDevice["Tool::GraphicsDevice<br/>C# Wrapper"]
    end
    
    subgraph "SWIG Bridge"
        SWIGInterface["viewer.i<br/>SWIG Definition"]
    end
    
    subgraph "Native C++"
        NativeGraphics["efk::Graphics<br/>Platform Implementation"]
        BackendDevice["Backend::GraphicsDevice<br/>Core Abstraction"]
    end
    
    EditorApp --> GraphicsDevice
    GraphicsDevice --> SWIGInterface
    SWIGInterface --> NativeGraphics
    NativeGraphics --> BackendDevice
```

The SWIG interface exposes graphics device functionality including texture operations, render target management, and device capability queries to the C# editor applications.

**Sources:** [Dev/viewer.i:126-127](), [Dev/viewer.i:151-152]()

---

# Page: Editor Applications

# Editor Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- Dev/CMakeLists.txt
- Dev/Cpp/3rdParty/flatbuffers/include/flatbuffers/stl_emulation.h
- Dev/Cpp/EditorCommon/GUI/MainWindow.cpp
- Dev/Cpp/Effekseer/Effekseer/Material/Effekseer.MaterialFile.h
- Dev/Cpp/EffekseerMaterial/efkMat.Base.h
- Dev/Cpp/EffekseerMaterial/efkMat.CommandManager.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.CommandManager.h
- Dev/Cpp/EffekseerMaterial/efkMat.Library.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Models.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Models.h
- Dev/Cpp/EffekseerMaterial/efkMat.Parameters.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Parameters.h
- Dev/Cpp/EffekseerMaterial/efkMat.StringContainer.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.StringContainer.h
- Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.h
- Dev/Cpp/EffekseerMaterial/efkMat.Utils.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Utils.h
- Dev/Cpp/EffekseerMaterial/efkMat.Utils.mm
- Dev/Cpp/EffekseerMaterialEditor/Graphics/efkMat.Graphics.cpp
- Dev/Cpp/EffekseerMaterialEditor/Graphics/efkMat.Graphics.h
- Dev/Cpp/EffekseerMaterialEditor/effekseerMaterialEditor.cpp
- Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp
- Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.h
- Dev/Cpp/Viewer/DynamicLinkLibrary.h
- Dev/Editor/EffekseerCore/Core.cs
- Dev/Editor/EffekseerCore/packages.config
- Dev/build.Linux.sh
- Dev/clean.sh
- Docker/Ubuntu/Dockerfile
- LICENSE_TOOL
- README.md
- Tool/EffekseerLauncher/build_windows.bat
- build.py
- docs/Development/HowToBuild.md
- release_tool.py

</details>



## Overview

The Effekseer editor environment consists of two primary C#/.NET applications for creating particle effects and custom materials. These applications provide visual editing interfaces while leveraging native C++ components for real-time preview and rendering. 

The **Main Effect Editor** (`Effekseer.exe`) allows designers to create complete particle effects by composing node hierarchies, configuring parameters, and exporting binary effect files (`.efkefc`). The **Material Editor** (`EffekseerMaterialEditor.exe`) provides a node-based interface for creating custom shader materials that can be used within effects, exporting material files (`.efkmat`).

For detailed information about specific subsystems:
- Main editor state management and file operations: see [Main Editor Architecture](#3.1)
- Material node graph editing and shader generation: see [Material Editor](#3.2)
- Data structures and command pattern: see [Editor Data Model](#3.3)
- Binary serialization and version migration: see [Binary Format and Serialization](#3.4)

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:10-14](), [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:1-10](), [README.md:1-27]()

## Application Architecture

The editor applications are built using a hybrid architecture that combines C# for UI and application logic with C++ for performance-critical operations like rendering and preview.

```mermaid
graph TB
    subgraph "Main Effect Editor Process"
        MainExe["Effekseer.exe<br/>(C# Entry Point)"]
        CoreDLL["EffekseerCore.dll<br/>(Data Model & Logic)"]
        CoreGUIDLL["EffekseerCoreGUI.dll<br/>(UI Components)"]
        MainExe --> CoreDLL
        MainExe --> CoreGUIDLL
    end
    
    subgraph "Material Editor Process"
        MatExe["EffekseerMaterialEditor.exe<br/>(C++ Entry Point)"]
        MatEditor["EffekseerMaterial::Editor<br/>(Edit Session Manager)"]
        MatModels["EffekseerMaterial::Material<br/>(Node Graph Model)"]
        MatExporter["EffekseerMaterial::TextExporter<br/>(Shader Code Generator)"]
        MatExe --> MatEditor
        MatEditor --> MatModels
        MatEditor --> MatExporter
    end
    
    subgraph "Native Preview System"
        ViewerDLL["Viewer.dll/so<br/>(Native Rendering)"]
        ImGui["ImGui<br/>(UI Framework)"]
        GLFW["GLFW<br/>(Windowing)"]
        ViewerDLL --> ImGui
        ViewerDLL --> GLFW
    end
    
    subgraph "IPC Communication"
        KeyValueStorage["IPC::KeyValueFileStorage<br/>(Shared Memory)"]
        CommandQueue["IPC::CommandQueue<br/>(Message Passing)"]
    end
    
    CoreGUIDLL -.SWIG P/Invoke.-> ViewerDLL
    MatEditor --> KeyValueStorage
    MatEditor --> CommandQueue
    CoreDLL -.monitors.-> KeyValueStorage
    
    subgraph "File System"
        EffectFiles[".efkefc files<br/>(Effect Data)"]
        MaterialFiles[".efkmat files<br/>(Material Data)"]
    end
    
    CoreDLL --> EffectFiles
    MatModels --> MaterialFiles
    EffectFiles -.references.-> MaterialFiles
```

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:12-60](), [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:89-154](), [Dev/Cpp/EffekseerMaterialEditor/effekseerMaterialEditor.cpp:200-301]()

## Main Effect Editor

The main effect editor is implemented as a C# application with static state management through the `Effekseer.Core` class. The core responsibilities include:

| Component | Class/Namespace | Purpose |
|-----------|----------------|---------|
| **Core Manager** | `Effekseer.Core` | Static entry point managing all editor state |
| **Node Tree** | `Data.NodeRoot` | Hierarchical structure of effect nodes |
| **Settings** | `Data.OptionValues`, `Data.EnvironmentValues` | User preferences and environment configuration |
| **Effect Properties** | `Data.EffectBehaviorValues`, `Data.EffectCullingValues`, `Data.EffectLODValues` | Effect-level parameters |
| **Dynamic Parameters** | `Data.DynamicValues` | Runtime-controllable parameters |
| **Global Settings** | `Data.GlobalValues` | Project-wide settings |
| **Recording** | `Data.RecordingValues` | Screenshot and video export settings |
| **Command System** | `Command.CommandManager` | Undo/redo functionality |

The editor supports extensibility through a scripting system (when `SCRIPT_ENABLED` is defined) that allows C# and Python scripts for custom commands, import/export operations, and selection-based actions.

For complete details on the Core architecture, see [Main Editor Architecture](#3.1).

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:12-239](), [Dev/Editor/EffekseerCore/Core.cs:306-335]()

## Material Editor

The material editor is a standalone C++ application that provides node-based material authoring. Unlike the main editor, it runs entirely in native code with ImGui for the UI and integrates with the node editor library `imgui-node-editor`.

```mermaid
graph TB
    subgraph "Material Editor Session"
        EditorInstance["EffekseerMaterial::Editor<br/>Manages editing sessions"]
        EditorContent["EditorContent<br/>Per-file editing context"]
        EditorInstance --> EditorContent
    end
    
    subgraph "Material Data Model"
        Material["EffekseerMaterial::Material<br/>Node graph container"]
        Node["Node<br/>Individual graph nodes"]
        Pin["Pin<br/>Node input/output"]
        Link["Link<br/>Connections between pins"]
        NodeParam["NodeParameter<br/>Node type definition"]
        Material --> Node
        Node --> Pin
        Material --> Link
        Node --> NodeParam
    end
    
    subgraph "Export Pipeline"
        TextExporter["TextExporter<br/>Generates shader code"]
        MaterialFile["Effekseer::MaterialFile<br/>Binary material format"]
        TextExporter --> MaterialFile
    end
    
    subgraph "Preview System"
        Preview["Preview<br/>Real-time material preview"]
        Graphics["Graphics<br/>OpenGL rendering"]
        Mesh["Mesh<br/>Preview geometry"]
        Preview --> Graphics
        Preview --> Mesh
    end
    
    EditorContent --> Material
    EditorInstance --> Preview
    Material --> TextExporter
    
    subgraph "Command Pattern"
        CommandManager["CommandManager<br/>Undo/redo stack"]
        ICommand["ICommand<br/>Interface"]
        ChangeNumberCommand["ChangeNumberCommand"]
        ChangeStringCommand["ChangeStringCommand"]
        ICommand <|-- ChangeNumberCommand
        ICommand <|-- ChangeStringCommand
    end
    
    Material --> CommandManager
    CommandManager --> ICommand
```

Key classes in the material editor:

- **`Editor`** [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:522-547](): Manages multiple open material files and the preview system
- **`EditorContent`** [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:246-263](): Represents a single open material file with its own undo/redo stack and node editor context
- **`Material`** [Dev/Cpp/EffekseerMaterial/efkMat.Models.cpp:233-270](): The node graph data structure containing nodes, links, and textures
- **`TextExporter`** [Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.cpp:456-573](): Traverses the node graph and generates GLSL/HLSL shader code

For detailed information about material editing, see [Material Editor](#3.2).

**Sources**: [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.h:89-154](), [Dev/Cpp/EffekseerMaterial/efkMat.Models.h:233-303](), [Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.cpp:456-573]()

## Editor Data Flow

```mermaid
sequenceDiagram
    participant User as Designer
    participant MainEditor as Main Editor<br/>(Effekseer.Core)
    participant NodeRoot as Data.NodeRoot<br/>(Effect Tree)
    participant CommandMgr as CommandManager<br/>(Undo/Redo)
    participant Binary as Binary Exporter
    participant MatEditor as Material Editor<br/>(EffekseerMaterial::Editor)
    participant IPC as IPC System
    
    User->>MainEditor: Edit Effect Parameters
    MainEditor->>CommandMgr: Execute Command
    CommandMgr->>NodeRoot: Modify Node Tree
    
    User->>MainEditor: Reference Material
    MainEditor->>IPC: OpenMaterial(path)
    IPC->>MatEditor: Load Material
    
    User->>MatEditor: Edit Material Nodes
    MatEditor->>MatEditor: Update Node Graph
    MatEditor->>IPC: NotifyUpdate(path)
    IPC->>MainEditor: Material Changed
    MainEditor->>MainEditor: Reload Material Preview
    
    User->>MainEditor: Save Effect
    MainEditor->>NodeRoot: Collect Tree Data
    NodeRoot->>Binary: Serialize to .efkefc
    Binary->>Binary: Write Binary Format
    
    User->>MatEditor: Save Material
    MatEditor->>MatEditor: Material.Save()
    MatEditor->>Binary: Write .efkmat
```

The main editor and material editor communicate through an IPC (Inter-Process Communication) system when both are running. The `IPC::KeyValueFileStorage` [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:536-537]() provides shared memory for material binary data, while `IPC::CommandQueue` [Dev/Cpp/EffekseerMaterialEditor/effekseerMaterialEditor.cpp:279-289]() handles message passing for commands like `OpenMaterial`, `OpenOrCreateMaterial`, and `NotifyUpdate`.

When a material is modified in the material editor, the changes are written to the shared storage, and a notification is sent to the main editor to reload the material preview. This enables real-time preview of material changes within the context of the complete effect.

**Sources**: [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:385-443](), [Dev/Cpp/EffekseerMaterialEditor/effekseerMaterialEditor.cpp:395-433]()

## Version and Scripting Support

Both editors include version management for backward compatibility and forward migration:

**Main Editor Version**: Currently `"1.80β2"` [Dev/Editor/EffekseerCore/Core.cs:14]()

**Material Editor Version**: Uses integer version codes including `MaterialVersion18 = 1800` [Dev/Cpp/EffekseerMaterial/efkMat.Base.h:32]()

The main editor includes a versioning system that parses version strings (handling alpha, beta, and RC suffixes) and applies migration updaters when loading older files [Dev/Editor/EffekseerCore/Core.cs:1166-1266](). Multiple updater classes like `ProjectVersionUpdator14xTo15x`, `ProjectVersionUpdator15xTo16Alpha1`, etc. transform data structures across versions [Dev/Editor/EffekseerCore/Core.cs:796-983]().

The main editor also supports optional scripting (when compiled with `SCRIPT_ENABLED`) using IronPython and C#. Scripts can be placed in:
- `scripts/command/` - Custom menu commands
- `scripts/selected/` - Actions on selected nodes  
- `scripts/export/` - Custom export formats
- `scripts/import/` - Custom import formats

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:14](), [Dev/Editor/EffekseerCore/Core.cs:149-173](), [Dev/Editor/EffekseerCore/Core.cs:337-453](), [Dev/Cpp/EffekseerMaterial/efkMat.Base.h:23-33]()

## Build Configuration

The editors are built using different build systems reflecting their implementation languages:

**Main Effect Editor (C#)**:
- Built with `dotnet` CLI targeting .NET 9.0
- Project file: [Dev/Editor/Effekseer/Effekseer.csproj]()
- Dependencies managed via NuGet: [Dev/Editor/EffekseerCore/packages.config]()
- Build command: `dotnet build Dev/Editor/Effekseer/Effekseer.csproj`
- Publish command: `dotnet publish -c Release --self-contained -r win-x64|linux-x64|osx-x64`

**Material Editor (C++)**:
- Built with CMake as part of the main C++ build
- Entry point: [Dev/Cpp/EffekseerMaterialEditor/effekseerMaterialEditor.cpp:200-469]()
- Integrates with GLFW, ImGui, and OpenGL for UI and rendering
- Statically links `EffekseerMaterial` library containing core editing logic

Both editors share the native viewer library built via CMake, which the C# editor accesses through SWIG-generated P/Invoke bindings. See [SWIG Interop and Editor-Native Bridge](#4.2) for details on this integration.

**Sources**: [build.py:114-178](), [.github/workflows/build.yml:39-176](), [Dev/Cpp/EffekseerMaterialEditor/effekseerMaterialEditor.cpp:200-301](), [docs/Development/HowToBuild.md:1-145]()

---

# Page: Main Editor Architecture

# Main Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- Dev/CFlagOverrides.cmake
- Dev/CMakeLists.txt
- Dev/Cpp/3rdParty/flatbuffers/include/flatbuffers/stl_emulation.h
- Dev/Cpp/EditorCommon/GUI/MainWindow.cpp
- Dev/Cpp/IPC/CMakeLists.txt
- Dev/Cpp/Viewer/DynamicLinkLibrary.h
- Dev/Editor/CMakeLists.txt
- Dev/Editor/Effekseer/Effekseer.csproj
- Dev/Editor/EffekseerCore/Core.cs
- Dev/Editor/EffekseerCore/EffekseerCore.csproj
- Dev/Editor/EffekseerCore/packages.config
- Dev/Editor/EffekseerCoreGUI/CMakeLists.txt
- Dev/Editor/EffekseerCoreGUI/EffekseerCoreGUI.csproj
- Dev/Editor/EffekseerLit/CMakeLists.txt
- Dev/Editor/TestCSharp/TestCSharp.csproj
- Dev/build.Linux.sh
- Dev/clean.sh
- Docker/Ubuntu/Dockerfile
- LICENSE_TOOL
- README.md
- Tool/EffekseerLauncher/build_windows.bat
- build.py
- docs/Development/HowToBuild.md
- release_tool.py

</details>



The Main Editor is the primary C# application for creating and editing particle effects in Effekseer. It provides a comprehensive GUI interface for project management, node-based effect editing, and real-time preview capabilities. The editor integrates a native C++ rendering engine through SWIG bindings to deliver high-performance effect visualization and editing.

For information about the specialized material editing capabilities, see [Material Editor](#3.2). For details about the underlying GUI framework and ImGui integration, see [GUI Framework](#4). For data structures and serialization formats, see [Data Model and Serialization](#3.3).

## Architecture Overview

The Main Editor follows a layered architecture where C# editor components interface with native C++ systems through SWIG bindings:

```mermaid
graph TB
    subgraph "Main Editor Application"
        CoreCS["Core (C#)<br/>Project Management"]
        Program["Program<br/>Application Entry Point"]
        MainMenu["MainMenu<br/>Menu Bar System"]
        Commands["Commands<br/>Command System"]
    end
    
    subgraph "GUI Layer"
        Manager["Manager<br/>GUI Framework Manager"]
        DockPanels["DockPanel[]<br/>Editing Panels"]
        Viewer["Viewer<br/>Effect Preview"]
    end
    
    subgraph "Native Layer (SWIG)"
        NativeManager["NativeManager<br/>ImGui Bridge"]
        HardwareDevice["HardwareDevice<br/>Graphics Interface"]
        EffectRenderer["EffectRenderer<br/>Native Renderer"]
    end
    
    Program --> CoreCS
    Program --> Manager
    MainMenu --> Commands
    Commands --> CoreCS
    Manager --> NativeManager
    Manager --> HardwareDevice
    Viewer --> EffectRenderer
    DockPanels --> CoreCS
    
    CoreCS --> NativeManager
```

**Main Editor Application Layer**
The main editor application consists of a centralized `Core` class that manages all project state, a command system for user operations, and a main menu providing standard file operations.

Sources: [Dev/Editor/EffekseerCore/Core.cs:1-1557](), [Dev/Editor/Effekseer/Program.cs:1-195](), [Dev/Editor/Effekseer/GUI/Menu/MainMenu.cs:1-144]()

## Core Project Management

The `Core` class serves as the central orchestrator for all project-related operations in the editor:

```mermaid
graph TB
    Core["Core"]
    NodeRoot["NodeRoot<br/>Effect Hierarchy"]
    SelectedNode["SelectedNode<br/>Current Selection"]
    
    subgraph "Project State"
        IsChanged["IsChanged<br/>Dirty Flag"]
        StartFrame["StartFrame/EndFrame<br/>Playback Range"]
        IsLoop["IsLoop<br/>Playback Mode"]
    end
    
    subgraph "Global Settings"
        OptionValues["Option<br/>Editor Settings"]
        EnvironmentValues["Environment<br/>Rendering Environment"]
        RecordingValues["Recording<br/>Export Settings"]
        EffectBehaviorValues["EffectBehavior<br/>Runtime Behavior"]
    end
    
    subgraph "Resource Management"
        ResourceCache["ResourceCache<br/>Asset Cache"]
        DynamicValues["Dynamic<br/>Dynamic Parameters"]
        ProceduralModelValues["ProceduralModel<br/>Procedural Models"]
    end
    
    Core --> NodeRoot
    Core --> SelectedNode
    Core --> IsChanged
    Core --> StartFrame
    Core --> IsLoop
    Core --> OptionValues
    Core --> EnvironmentValues
    Core --> RecordingValues
    Core --> EffectBehaviorValues
    Core --> ResourceCache
    Core --> DynamicValues
    Core --> ProceduralModelValues
```

**Key Responsibilities:**
- **Project Lifecycle**: Manages `New()`, `LoadFrom()`, `SaveTo()` operations
- **Node Management**: Maintains effect hierarchy through `Root` property and `SelectedNode` tracking
- **State Tracking**: Monitors changes via `IsChanged` flag and command system integration
- **Resource Coordination**: Handles file loading through `OnFileLoaded` callback and `ResourceCache`

Sources: [Dev/Editor/EffekseerCore/Core.cs:12-60](), [Dev/Editor/EffekseerCore/Core.cs:572-614](), [Dev/Editor/EffekseerCore/Core.cs:985-1075]()

## Application Lifecycle

The editor follows a standard initialization and execution pattern managed through the `Program` class and `App` class:

| Phase | Component | Key Operations |
|-------|-----------|----------------|
| **Entry** | `Program.Main()` | Command line parsing, error handling setup |
| **Initialization** | `App.Initialize()` | Core initialization, GUI setup, dock panel creation |
| **Execution** | `App.Run()` | Main event loop, GUI updates, rendering |
| **Shutdown** | `Core.Dispose()` | Resource cleanup, settings persistence |

**Initialization Sequence:**
1. `Core.Initialize()` - Sets up core systems and loads configuration
2. GUI framework initialization through `Manager.Initialize()`
3. Dock panel creation for editing interfaces
4. Event handler registration for project state changes
5. Script system initialization (if enabled)

**Command Line Support:**
The editor supports both GUI and command-line operation modes for batch processing:
- Input/output file specification via `-in` and `-o` flags
- Export format control via `-f` flag (efk, gltf, glb)
- Magnification scaling via `-m` flag
- Material cache generation via `--materialcache` flag

Sources: [Dev/Editor/Effekseer/Program.cs:15-112](), [Dev/Editor/Effekseer/App.cs:17-119](), [Dev/Editor/EffekseerCore/Core.cs:321-335]()

## Main Menu and Commands

The editor implements a command-driven architecture where user actions are processed through a centralized command system:

```mermaid
graph LR
    MainMenu["MainMenu"]
    CommandMenuProvider["CommandMenuProvider"]
    Commands["Commands"]
    Shortcuts["Shortcuts"]
    
    subgraph "File Operations"
        NewCmd["New()"]
        OpenCmd["Open()"]
        SaveCmd["Overwrite()"]
        SaveAsCmd["SaveAs()"]
    end
    
    subgraph "Edit Operations"
        UndoCmd["Undo()"]
        RedoCmd["Redo()"]
        CopyCmd["Copy()"]
        PasteCmd["Paste()"]
    end
    
    subgraph "Node Operations"
        AddNodeCmd["AddNode()"]
        RemoveNodeCmd["RemoveNode()"]
        RenameNodeCmd["RenameNode()"]
    end
    
    MainMenu --> CommandMenuProvider
    CommandMenuProvider --> Commands
    Shortcuts --> Commands
    
    Commands --> NewCmd
    Commands --> OpenCmd
    Commands --> SaveCmd
    Commands --> SaveAsCmd
    Commands --> UndoCmd
    Commands --> RedoCmd
    Commands --> CopyCmd
    Commands --> PasteCmd
    Commands --> AddNodeCmd
    Commands --> RemoveNodeCmd
    Commands --> RenameNodeCmd
```

**Command Registration:**
Commands are registered through reflection-based attribute system:
- `[UniqueName]` attribute provides command identifier for shortcut mapping
- `[Name]` attribute provides localized display name
- `Shortcuts.SetFunction()` maps keyboard shortcuts to command functions

**File Operations:**
- `New()` - Creates new project with unsaved changes dialog
- `Open()` - File browser integration with recent files tracking
- `SaveAs()` - Export with format selection (.efkefc format)
- Backup system via `SaveBackup()` and `RestoreLastSession()`

Sources: [Dev/Editor/Effekseer/GUI/Menu/MainMenu.cs:20-42](), [Dev/Editor/EffekseerCoreGUI/GUI/Commands.cs:12-45](), [Dev/Editor/EffekseerCoreGUI/GUI/Commands.cs:47-244]()

## Node Editing Interface

The editor provides comprehensive node editing capabilities through a dock-based interface system:

| Dock Panel | Purpose | Target Data |
|------------|---------|-------------|
| `NodeTreeView` | Hierarchical node navigation | `Core.Root` tree structure |
| `CommonValues` | Basic node properties | `Node.CommonValues` |
| `LocationValues` | Position and movement | `Node.LocationValues` |
| `RotationValues` | Rotation parameters | `Node.RotationValues` |
| `ScaleValues` | Scaling parameters | `Node.ScalingValues` |
| `RendererValues` | Rendering settings | `Node.DrawingValues` |
| `RendererCommonValues` | Common render settings | `Node.RendererCommonValues` |

**Node Selection and Editing:**
- Central `Core.SelectedNode` property tracks current selection
- `OnAfterSelectNode` event triggers UI updates across dock panels
- Copy/paste operations via `Core.Copy()` and `Core.Paste()` with XML serialization
- Node hierarchy manipulation through `AddChild()`, `RemoveChild()`, `InsertParent()`

**Layer Limitations:**
The editor enforces a maximum node depth through `Constant.NodeLayerLimit` to prevent excessive nesting that could impact performance.

Sources: [Dev/Editor/EffekseerCore/Core.cs:222-239](), [Dev/Editor/EffekseerCore/Core.cs:492-549](), [Dev/Editor/EffekseerCoreGUI/GUI/Commands.cs:379-431]()

## Integration Points

The Main Editor integrates with several subsystems to provide a complete editing environment:

```mermaid
graph TB
    subgraph "Main Editor Core"
        CoreManagement["Core<br/>Project Management"]
        CommandSystem["Commands<br/>User Operations"]
        MenuSystem["MainMenu<br/>Interface"]
    end
    
    subgraph "Rendering Integration"
        ViewerIntegration["Viewer<br/>Effect Preview"]
        HardwareDevice["HardwareDevice<br/>Graphics API"]
        EffectRenderer["EffectRenderer<br/>Native Rendering"]
    end
    
    subgraph "External Systems"
        NetworkSystem["Network<br/>Runtime Connection"]
        RecordingSystem["Recorder<br/>Video Export"]
        MaterialSystem["Material Editor<br/>Shader Editing"]
        FileBrowser["FileBrowser<br/>Asset Management"]
    end
    
    CoreManagement --> ViewerIntegration
    CoreManagement --> NetworkSystem
    CommandSystem --> RecordingSystem
    MenuSystem --> MaterialSystem
    ViewerIntegration --> HardwareDevice
    HardwareDevice --> EffectRenderer
    
    CoreManagement <--> FileBrowser
```

**Native Integration:**
- SWIG bindings provide seamless C#/C++ interoperability
- `Manager.HardwareDevice` abstracts graphics API differences
- Real-time preview through native rendering engine

**Asset Pipeline:**
- `FileBrowser` integration for resource management
- Automatic asset discovery and thumbnail generation
- Support for various formats (images, models, materials, sounds)

**Runtime Connection:**
- Network system enables live effect preview in external applications
- Binary export pipeline for runtime consumption
- Material cache generation for optimized loading

Sources: [Dev/Editor/EffekseerCoreGUI/GUI/Manager.cs:127-176](), [Dev/Editor/Effekseer/GUI/Menu/WindowMenu.cs:6-38](), [Dev/Editor/EffekseerCoreGUI/GUI/Dock/FileBrowser.cs:9-61]()

---

# Page: Material Editor

# Material Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Effekseer/Effekseer/Material/Effekseer.MaterialFile.h
- Dev/Cpp/EffekseerMaterial/efkMat.Base.h
- Dev/Cpp/EffekseerMaterial/efkMat.CommandManager.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.CommandManager.h
- Dev/Cpp/EffekseerMaterial/efkMat.Library.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Models.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Models.h
- Dev/Cpp/EffekseerMaterial/efkMat.Parameters.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Parameters.h
- Dev/Cpp/EffekseerMaterial/efkMat.StringContainer.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.StringContainer.h
- Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.h
- Dev/Cpp/EffekseerMaterial/efkMat.Utils.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Utils.h
- Dev/Cpp/EffekseerMaterial/efkMat.Utils.mm
- Dev/Cpp/EffekseerMaterialEditor/Graphics/efkMat.Graphics.cpp
- Dev/Cpp/EffekseerMaterialEditor/Graphics/efkMat.Graphics.h
- Dev/Cpp/EffekseerMaterialEditor/effekseerMaterialEditor.cpp
- Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp
- Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.h

</details>



The Material Editor is a standalone node-based shader authoring tool for creating custom materials in Effekseer. It provides a visual graph interface where users connect nodes representing mathematical operations, textures, parameters, and built-in functions to define material appearance. The editor compiles node graphs into shader code and provides real-time preview rendering.

For information about the main Effekseer Editor application, see [Main Editor Architecture](#3.1). For details on the binary material format consumed by the runtime, see [Material Parameters](#6.2).

## Architecture Overview

The Material Editor is implemented as a C++ application using ImGui and the imgui-node-editor library for the visual node graph interface. It operates independently but can communicate with the main Effekseer Editor via IPC for seamless workflow integration.

### System Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["effekseerMaterialEditor.cpp<br/>main()<br/>GLFW Window Setup"]
        Editor["Editor<br/>Multi-document Manager"]
        EditorContent["EditorContent<br/>Per-tab Document"]
    end
    
    subgraph "Data Model"
        Material["Material<br/>Node Graph Container"]
        Node["Node<br/>Graph Node Instance"]
        Pin["Pin<br/>Input/Output Connection"]
        Link["Link<br/>Pin-to-Pin Connection"]
        NodeParameter["NodeParameter<br/>Node Type Definition"]
    end
    
    subgraph "Command System"
        CommandManager["CommandManager<br/>Undo/Redo History"]
        ICommand["ICommand<br/>ChangeNumberCommand<br/>ChangeStringCommand"]
    end
    
    subgraph "Export Pipeline"
        TextExporter["TextExporter<br/>Graph-to-Code Compiler"]
        TextCompiler["TextCompiler<br/>Variable Management"]
        MaterialFile["Effekseer::MaterialFile<br/>Binary Output"]
    end
    
    subgraph "Preview System"
        Preview["Preview<br/>Material Renderer"]
        Graphics["Graphics<br/>OpenGL Backend"]
        Texture["Texture/TextureCache"]
        Mesh["Mesh<br/>Sphere/Screen Geometry"]
    end
    
    subgraph "UI Framework"
        ImGuiNodeEditor["ax::NodeEditor<br/>Node Graph Editing"]
        ImGui["ImGui<br/>Immediate Mode UI"]
    end
    
    subgraph "IPC Integration"
        KeyValueFileStorage["KeyValueFileStorage<br/>Shared Memory Storage"]
        CommandQueue["CommandQueue<br/>EfkCmdToMatEdit<br/>EfkCmdFromMatEdit"]
    end
    
    App --> Editor
    Editor --> EditorContent
    EditorContent --> Material
    EditorContent --> ImGuiNodeEditor
    
    Material --> Node
    Material --> Link
    Material --> CommandManager
    Node --> Pin
    Node --> NodeParameter
    
    CommandManager --> ICommand
    
    Editor --> TextExporter
    TextExporter --> TextCompiler
    TextExporter --> MaterialFile
    
    Editor --> Preview
    Preview --> Graphics
    Preview --> Texture
    Preview --> Mesh
    
    EditorContent --> KeyValueFileStorage
    App --> CommandQueue
    
    ImGuiNodeEditor --> ImGui
```

**Sources:**
- [Dev/Cpp/EffekseerMaterialEditor/effekseerMaterialEditor.cpp:1-718]()
- [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.h:1-195]()
- [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:1-2471]()

## Editor Class

The `Editor` class manages the overall application state, including multiple open materials (as tabs), the node library, preview rendering, and user interactions.

### Editor Document Management

```mermaid
graph TB
    Editor["Editor<br/>graphics_<br/>library<br/>preview_<br/>keyValueFileStorage_"]
    
    EditorContent1["EditorContent<br/>material_<br/>editorContext_<br/>path_<br/>previousChangedID_"]
    EditorContent2["EditorContent<br/>(Tab 2)"]
    EditorContent3["EditorContent<br/>(Tab 3)"]
    
    Material1["Material<br/>nodes_<br/>links_<br/>commandManager_"]
    Material2["Material"]
    Material3["Material"]
    
    NodeEditorContext1["ax::NodeEditor::EditorContext<br/>Per-tab Graph State"]
    NodeEditorContext2["ax::NodeEditor::EditorContext"]
    NodeEditorContext3["ax::NodeEditor::EditorContext"]
    
    Editor --> |"contents_[0]"| EditorContent1
    Editor --> |"contents_[1]"| EditorContent2
    Editor --> |"contents_[2]"| EditorContent3
    Editor --> |"selectedContentInd_"| EditorContent1
    
    EditorContent1 --> Material1
    EditorContent2 --> Material2
    EditorContent3 --> Material3
    
    EditorContent1 --> NodeEditorContext1
    EditorContent2 --> NodeEditorContext2
    EditorContent3 --> NodeEditorContext3
```

The `Editor` maintains a vector of `EditorContent` instances, each representing an open material file displayed as a tab in the UI. Each `EditorContent` owns a `Material` (the node graph data) and an `ax::NodeEditor::EditorContext` (the imgui-node-editor state).

**Key Methods:**
- `New()` - Creates a new material tab [efkMat.Editor.cpp:549-555]()
- `Load(const char* path)` - Loads a material from file [efkMat.Editor.cpp:578-595]()
- `LoadOrSelect(const char* path)` - Loads or switches to existing tab [efkMat.Editor.cpp:610-624]()
- `Save()` - Saves the current material [efkMat.Editor.cpp:626-640]()
- `Update()` - Main update loop [efkMat.Editor.cpp:680-787]()
- `UpdateNodes()` - Updates node state and preview [efkMat.Editor.cpp:789-927]()
- `UpdatePopup()` - Handles context menus [efkMat.Editor.cpp:929-1146]()
- `UpdateCreating()` - Handles link creation [efkMat.Editor.cpp:1148-1276]()
- `UpdateDeleting()` - Handles node/link deletion [efkMat.Editor.cpp:1278-1330]()

**Sources:**
- [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.h:89-194]()
- [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:522-787]()

### EditorContent Class

Each `EditorContent` represents a single material document:

```mermaid
classDiagram
    class EditorContent {
        -Editor* editor_
        -string path_
        -string name_
        -shared_ptr~Material~ material_
        -ax::NodeEditor::EditorContext* editorContext_
        -bool hasStorageRef_
        -uint64_t previousChangedID_
        +bool IsLoading
        +bool IsClosing
        +Save() bool
        +SaveAs(const char* path) void
        +Load(const char* path, shared_ptr~Library~ library) ErrorCode
        +UpdateBinary() void
        +UpdatePath(const char* path) void
        +GetMaterial() shared_ptr~Material~
        +GetName() string
        +GetPath() string
        +GetIsChanged() bool
    }
```

The `EditorContent` manages the lifecycle of a single material file, tracking whether it has unsaved changes by comparing the current `CommandManager` history ID with `previousChangedID_`.

**Sources:**
- [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.h:39-87]()
- [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:246-488]()

## Material Data Model

The `Material` class is the core data structure representing a node graph. It maintains collections of nodes, links, textures, and provides methods for graph manipulation and validation.

### Material Class Structure

```mermaid
classDiagram
    class Material {
        -string path_
        -vector~shared_ptr~Node~~ nodes_
        -vector~shared_ptr~Link~~ links_
        -map~string, shared_ptr~TextureInfo~~ textures_
        -uint64_t nextGuid_
        -shared_ptr~CommandManager~ commandManager_
        +array~CustomDataProperty, 2~ CustomData
        +Initialize() void
        +CreateNode(shared_ptr~NodeParameter~, bool, uint64_t) shared_ptr~Node~
        +RemoveNode(shared_ptr~Node~) void
        +ConnectPin(shared_ptr~Pin~, shared_ptr~Pin~) ConnectResultType
        +BreakPin(shared_ptr~Link~) bool
        +CanConnectPin(shared_ptr~Pin~, shared_ptr~Pin~) ConnectResultType
        +GetConnectedPins(shared_ptr~Pin~) vector~shared_ptr~Pin~~
        +GetDesiredPinType(shared_ptr~Pin~, unordered_set~shared_ptr~Pin~~) ValueType
        +FindNode(uint64_t guid) shared_ptr~Node~
        +FindPin(uint64_t guid) shared_ptr~Pin~
        +FindLink(uint64_t guid) shared_ptr~Link~
        +FindTexture(const char* path) shared_ptr~TextureInfo~
        +ChangeValue(shared_ptr~NodeProperty~, array~float, 4~) void
        +MakeDirty(shared_ptr~Node~) void
        +UpdateWarnings() void
        +Save(vector~uint8_t~, const char*) bool
        +Load(vector~uint8_t~, shared_ptr~Library~, const char*) ErrorCode
    }
    
    class Node {
        -bool isDirtied_
        -bool isContentDirtied_
        -bool isPosDirtied_
        +shared_ptr~NodeParameter~ Parameter
        +vector~shared_ptr~Pin~~ InputPins
        +vector~shared_ptr~Pin~~ OutputPins
        +vector~shared_ptr~NodeProperty~~ Properties
        +uint64_t GUID
        +Vector2DF Pos
        +Vector2DF CommentSize
        +bool IsPreviewOpened
        +shared_ptr~NodeDescription~ Description
        +WarningType CurrentWarning
        +shared_ptr~UserObject~ UserObj
        +GetInputPinIndex(const string&) int32_t
        +GetOutputPinIndex(const string&) int32_t
        +GetProperty(const string&) shared_ptr~NodeProperty~
    }
    
    class Pin {
        +shared_ptr~PinParameter~ Parameter
        +weak_ptr~Node~ Parent
        +PinDirectionType PinDirection
        +int32_t PinIndex
        +uint64_t GUID
        +bool IsEnabled
    }
    
    class Link {
        +shared_ptr~Pin~ InputPin
        +shared_ptr~Pin~ OutputPin
        +uint64_t GUID
    }
    
    class NodeProperty {
        +array~float, 4~ Floats
        +string Str
        +shared_ptr~Material~ MaterialFunction
        +unique_ptr~Gradient~ GradientData
        +weak_ptr~Node~ Parent
    }
    
    Material "1" --> "*" Node : nodes_
    Material "1" --> "*" Link : links_
    Node "1" --> "*" Pin : InputPins/OutputPins
    Node "1" --> "*" NodeProperty : Properties
    Link "1" --> "1" Pin : InputPin
    Link "1" --> "1" Pin : OutputPin
    Pin "*" --> "1" Node : Parent
```

**Key Concepts:**

- **GUID System**: All nodes, pins, and links have unique 64-bit GUIDs for identification and persistence [efkMat.Models.cpp:401-412]()
- **Dirty Flags**: Nodes track `isDirtied_` (shader needs recompile), `isContentDirtied_` (uniforms changed), and `isPosDirtied_` (position changed) [efkMat.Models.h:119-121]()
- **Pin Validation**: `CanConnectPin()` checks for loops, type compatibility, and direction [efkMat.Models.cpp:414-454]()
- **Type Inference**: `GetDesiredPinType()` recursively determines pin types based on connections [efkMat.Models.cpp:1144-1253]()

**Sources:**
- [Dev/Cpp/EffekseerMaterial/efkMat.Models.h:233-346]()
- [Dev/Cpp/EffekseerMaterial/efkMat.Models.h:115-190]()
- [Dev/Cpp/EffekseerMaterial/efkMat.Models.cpp:401-1310]()

## Node Parameter System

Node types are defined by `NodeParameter` subclasses that describe inputs, outputs, properties, and behavior. The `Library` class contains all available node types.

### Node Type Hierarchy

```mermaid
graph TB
    NodeParameter["NodeParameter<br/>Abstract Base<br/>InputPins, OutputPins, Properties<br/>GetOutputType(), GetHeader(), GetWarning()"]
    
    subgraph "Math Nodes"
        NodeAdd["NodeAdd<br/>InitializeAsIn2Out1Param2()"]
        NodeSubtract["NodeSubtract"]
        NodeMultiply["NodeMultiply"]
        NodeDivide["NodeDivide"]
    end
    
    subgraph "Parameter Nodes"
        NodeParameter1["NodeParameter1<br/>Float1 Output"]
        NodeParameter2["NodeParameter2<br/>Float2 Output"]
        NodeParameter3["NodeParameter3<br/>Float3 Output"]
        NodeParameter4["NodeParameter4<br/>Float4 Output"]
    end
    
    subgraph "Texture Nodes"
        NodeSampleTexture["NodeSampleTexture<br/>Texture + UV → Color"]
        NodeTextureObject["NodeTextureObject<br/>Path → Texture"]
        NodeTextureObjectParameter["NodeTextureObjectParameter<br/>Named Parameter → Texture"]
    end
    
    subgraph "Special Nodes"
        NodeOutput["NodeOutput<br/>Final Material Output"]
        NodeBranch["NodeBranch<br/>Condition ? True : False"]
        NodeGradient["NodeGradient<br/>Fixed Gradient"]
        NodeGradientParameter["NodeGradientParameter<br/>Named Gradient Parameter"]
    end
    
    NodeParameter --> NodeAdd
    NodeParameter --> NodeSubtract
    NodeParameter --> NodeMultiply
    NodeParameter --> NodeDivide
    NodeParameter --> NodeParameter1
    NodeParameter --> NodeParameter2
    NodeParameter --> NodeParameter3
    NodeParameter --> NodeParameter4
    NodeParameter --> NodeSampleTexture
    NodeParameter --> NodeTextureObject
    NodeParameter --> NodeTextureObjectParameter
    NodeParameter --> NodeOutput
    NodeParameter --> NodeBranch
    NodeParameter --> NodeGradient
    NodeParameter --> NodeGradientParameter
```

**Node Parameter Components:**

Each `NodeParameter` defines:
- **InputPins**: Vector of `PinParameter` describing input connections
- **OutputPins**: Vector of `PinParameter` describing output values
- **Properties**: Vector of `NodePropertyParameter` for editable values
- **BehaviorComponents**: Optional behavior modifiers (e.g., `NodeParameterBehaviorComponentOutput` for enabling/disabling pins) [efkMat.Parameters.h:75-100]()

**Sources:**
- [Dev/Cpp/EffekseerMaterial/efkMat.Parameters.h:171-292]()
- [Dev/Cpp/EffekseerMaterial/efkMat.Parameters.cpp:8-31]()
- [Dev/Cpp/EffekseerMaterialEditor/efkMat.Library.cpp:6-120]()

### Node Creation Example

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant Material
    participant Library
    participant NodeParameter
    participant Node
    
    User->>Editor: Right-click background
    Editor->>Editor: Open node creation popup
    User->>Editor: Select "Add" node
    Editor->>Library: FindContentWithTypeName("Add")
    Library-->>Editor: LibraryContent<NodeAdd>
    Editor->>NodeParameter: Create()
    NodeParameter-->>Editor: shared_ptr<NodeAdd>
    Editor->>Material: CreateNode(nodeParam, false)
    Material->>Material: GetIDAndNext() for GUID
    Material->>Node: Create Node instance
    Note over Node: Initialize InputPins, OutputPins<br/>from NodeParameter
    Material->>Node: Set GUID, Pos
    Material-->>Editor: shared_ptr<Node>
    Editor->>Material: Set node position from mouse
```

**Sources:**
- [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:974-1016]()
- [Dev/Cpp/EffekseerMaterial/efkMat.Models.cpp:1312-1396]()

## TextExporter and Shader Generation

The `TextExporter` class traverses the node graph starting from an `Output` node and generates GLSL shader code. This is a critical component that translates the visual graph into executable shader programs.

### Export Pipeline

```mermaid
graph TB
    subgraph "Export Process"
        Export["TextExporter::Export()<br/>Entry Point"]
        Gather["GatherNodes()<br/>Depth-First Traversal"]
        Extract["Extract Resources<br/>Textures, Uniforms, Gradients"]
        Assign["Assign Indices<br/>Texture Slots, Uniform Offsets"]
        Compile["TextCompiler<br/>Generate Shader Code"]
        Output["TextExporterResult<br/>Code + Metadata"]
    end
    
    subgraph "Code Generation"
        Variable["AddVariable()<br/>GLSL Variable Declaration"]
        Operation["Add(), Mul(), Normalize()<br/>GLSL Operations"]
        Texture["Texture Sampling<br/>texture(sampler, uv)"]
        Gradient["Gradient Sampling<br/>SampleGradient()"]
    end
    
    Export --> Gather
    Gather --> Extract
    Extract --> Assign
    Assign --> Compile
    Compile --> Variable
    Compile --> Operation
    Compile --> Texture
    Compile --> Gradient
    Compile --> Output
```

**Key Data Structures:**

- **TextExporterNode**: Wraps a `Node` with computed input/output `TextExporterPin` data [efkMat.TextExporter.h:70-75]()
- **TextExporterPin**: Contains type information, connected status, and resource references (uniform, texture, gradient) [efkMat.TextExporter.h:55-68]()
- **TextExporterUniform**: Describes a shader uniform parameter [efkMat.TextExporter.h:13-23]()
- **TextExporterTexture**: Describes a texture slot [efkMat.TextExporter.h:28-41]()
- **TextExporterGradient**: Describes a gradient uniform (fixed or parameter) [efkMat.TextExporter.h:43-53]()

### Shader Code Generation Example

```mermaid
sequenceDiagram
    participant Material
    participant TextExporter
    participant TextCompiler
    participant Node
    
    Material->>TextExporter: Export(material, outputNode)
    TextExporter->>TextExporter: GatherNodes() - DFS from output
    Note over TextExporter: Collects all reachable nodes
    
    TextExporter->>TextExporter: Create TextExporterNode for each
    loop For each node
        TextExporter->>Node: Check node type
        alt Is Parameter Node
            TextExporter->>TextExporter: Extract uniform
            Note over TextExporter: Store name, type, default
        else Is Texture Node
            TextExporter->>TextExporter: Extract texture
            Note over TextExporter: Store path, sampler type
        else Is Gradient Node
            TextExporter->>TextExporter: Extract gradient
            Note over TextExporter: Store gradient data
        end
    end
    
    TextExporter->>TextExporter: Assign texture indices
    TextExporter->>TextExporter: Assign uniform offsets
    TextExporter->>TextExporter: Assign gradient offsets
    
    loop For each node in reverse order
        TextExporter->>TextCompiler: Generate variable declarations
        alt Math Operation
            TextCompiler->>TextCompiler: Add(id1, id2)
            Note over TextCompiler: float v3 = v1 + v2;
        else Texture Sample
            TextCompiler->>TextCompiler: texture(sampler, uv)
            Note over TextCompiler: float4 v5 = texture(tex0, v4);
        else Gradient Sample
            TextCompiler->>TextCompiler: SampleGradient()
            Note over TextCompiler: float4 v7 = SampleGradient(grad0(), v6);
        end
    end
    
    TextExporter->>TextExporter: ExportOutputNode()
    Note over TextExporter: Generate final output assignments<br/>Emissive = v10;<br/>BaseColor = v11;
    
    TextExporter-->>Material: TextExporterResult<br/>(Code, Uniforms, Textures)
```

**Sources:**
- [Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.cpp:456-1036]()
- [Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.cpp:42-454]()

### TextCompiler Variable Management

The `TextCompiler` class manages intermediate GLSL variables during code generation:

```mermaid
classDiagram
    class TextCompiler {
        -TextExporter* exporter_
        -ostringstream str_
        -int32_t variableID_
        -unordered_map~int32_t, Variable~ variables_
        -int32_t cameraPositionID_
        -int32_t worldPositionID_
        -int32_t pixelNormalDirID_
        +AddVariable(ValueType, string) int32_t
        +AddConstant(float, string) int32_t
        +Add(int32_t id1, int32_t id2) int32_t
        +Mul(int32_t id1, int32_t id2) int32_t
        +Normalize(int32_t id) int32_t
        +Dot(int32_t id1, int32_t id2) int32_t
        +ComponentMask(int32_t id, array~bool, 4~) int32_t
        +Str() string
    }
    
    class Variable {
        +string Name
        +ValueType Type
    }
    
    TextCompiler "1" --> "*" Variable : variables_
```

Each operation returns a variable ID that subsequent operations can reference. For example:
1. `id1 = AddConstant(1.0, "const1")` generates `float const1 = 1.0;`
2. `id2 = AddConstant(2.0, "const2")` generates `float const2 = 2.0;`
3. `id3 = Add(id1, id2, "sum")` generates `float sum = (const1 + const2);`

**Sources:**
- [Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.cpp:42-454]()

## Preview System

The `Preview` class compiles shader code and renders a real-time preview of the material on either a screen quad or sphere mesh.

### Preview Architecture

```mermaid
graph TB
    subgraph "Preview Class"
        Preview["Preview<br/>renderTarget_<br/>depthTarget_<br/>renderPass_<br/>shader_<br/>pipeline_"]
        UpdateShader["UpdateShader(CompileResult)<br/>Compile GLSL → Pipeline"]
        UpdateUniforms["UpdateUniforms()<br/>Set Texture/Uniform Values"]
        Render["Render()<br/>Draw to Framebuffer"]
    end
    
    subgraph "Compilation"
        CompileResult["CompileResult<br/>materialFile<br/>textures<br/>uniforms<br/>gradients"]
        MaterialCompiler["EffekseerMaterialCompilerGL<br/>CompileMaterial()"]
        Shader["Backend::Shader<br/>GLSL Vertex + Pixel"]
        VertexLayout["Backend::VertexLayout"]
        Pipeline["Backend::PipelineState"]
    end
    
    subgraph "Rendering Resources"
        RenderTarget["Backend::RenderTexture<br/>256x256"]
        DepthTarget["Backend::DepthTexture<br/>256x256"]
        VertexBuffer["Backend::VertexBuffer<br/>Sphere or Screen Quad"]
        IndexBuffer["Backend::IndexBuffer"]
        UniformBuffer["Backend::UniformBuffer<br/>VS + PS Constants"]
    end
    
    Preview --> UpdateShader
    Preview --> UpdateUniforms
    Preview --> Render
    
    UpdateShader --> CompileResult
    CompileResult --> MaterialCompiler
    MaterialCompiler --> Shader
    MaterialCompiler --> VertexLayout
    Shader --> Pipeline
    VertexLayout --> Pipeline
    
    Render --> RenderTarget
    Render --> DepthTarget
    Render --> VertexBuffer
    Render --> IndexBuffer
    Render --> UniformBuffer
```

**Preview Workflow:**

1. **Shader Compilation**: When a node graph changes, `UpdateShader()` is called with a `CompileResult`
   - Extracts generic shader code from `MaterialFile`
   - Calls `EffekseerMaterialCompilerGL::CompileMaterial()` to generate GLSL
   - Creates `Backend::Shader` from vertex and pixel shader source
   - Builds `Backend::PipelineState` with shader, vertex layout, and render state [efkMat.Graphics.cpp:413-582]()

2. **Uniform Updates**: `UpdateUniforms()` updates texture slots and uniform buffers when parameter values change [efkMat.Graphics.cpp:584-705]()

3. **Rendering**: `Render()` draws the material to a 256×256 framebuffer
   - Sets render pass with color and depth targets
   - Binds pipeline, vertex/index buffers, textures, uniforms
   - Issues draw call for sphere or screen quad mesh
   - Result texture displayed in UI via `ImGui::Image()` [efkMat.Graphics.cpp:707-796]()

**Sources:**
- [Dev/Cpp/EffekseerMaterialEditor/Graphics/efkMat.Graphics.h:234-287]()
- [Dev/Cpp/EffekseerMaterialEditor/Graphics/efkMat.Graphics.cpp:338-796]()

## File Format and Serialization

Materials are saved to `.efkmat` files as JSON with an embedded version number. The `Material` class handles both loading and saving through `SaveAsStrInternal()` and `LoadFromStrInternal()`.

### Save/Load Pipeline

```mermaid
graph LR
    subgraph "Save Flow"
        Material1["Material<br/>nodes_, links_"]
        SaveAsStr["SaveAsStrInternal()<br/>Convert to JSON"]
        JSON["JSON String<br/>picojson"]
        Compress["Optional Compression"]
        BinaryFile[".efkmat File<br/>Version + JSON"]
    end
    
    subgraph "Load Flow"
        BinaryFile2[".efkmat File"]
        Decompress["Optional Decompression"]
        ParseJSON["picojson::parse()"]
        JSONData["JSON Object"]
        LoadFromStr["LoadFromStrInternal()<br/>Reconstruct Graph"]
        Material2["Material<br/>Restored nodes_, links_"]
    end
    
    Material1 --> SaveAsStr
    SaveAsStr --> JSON
    JSON --> Compress
    Compress --> BinaryFile
    
    BinaryFile2 --> Decompress
    Decompress --> ParseJSON
    ParseJSON --> JSONData
    JSONData --> LoadFromStr
    LoadFromStr --> Material2
```

### JSON Structure

The `.efkmat` file contains a JSON object with the following structure:

```json
{
  "Project": "EffekseerMaterial",
  "Nodes": [
    {
      "GUID": 12345,
      "Type": "Add",
      "PosX": 100.0,
      "PosY": 200.0,
      "IsPreviewOpened": false,
      "Props": [
        { "Value1": 1.0 },
        { "Value1": 2.0 }
      ]
    }
  ],
  "Links": [
    {
      "GUID": 67890,
      "InputGUID": 12345,
      "InputPin": "Value1",
      "OutputGUID": 54321,
      "OutputPin": "Output"
    }
  ],
  "CustomData": [...],
  "Textures": [...]
}
```

**Key Serialization Details:**

- **Version Migration**: Supports multiple material versions (MaterialVersion15 through MaterialVersion18) with automatic migration [efkMat.Base.h:23-32]()
- **Path Handling**: Texture paths are stored as relative paths when saving, converted to absolute when loading [efkMat.Models.cpp:556-568]()
- **GUID Preservation**: GUIDs are preserved during save/load for IO operations, but regenerated for copy/paste to avoid conflicts [efkMat.Models.cpp:766-834]()
- **Property Serialization**: Different property types (Float1-4, String, Texture, Gradient) have custom serialization logic [efkMat.Models.cpp:513-609]()

**Sources:**
- [Dev/Cpp/EffekseerMaterial/efkMat.Models.cpp:457-705]()
- [Dev/Cpp/EffekseerMaterial/efkMat.Models.cpp:708-1144]()
- [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:288-337]()

## IPC Integration

The Material Editor can operate in "IPC mode" for integration with the main Effekseer Editor. It uses shared memory (`KeyValueFileStorage`) and command queues for bi-directional communication.

### IPC Architecture

```mermaid
graph TB
    subgraph "Effekseer Editor (C#)"
        MainEditor["Main Editor"]
        MaterialSelector["Material File Selector"]
    end
    
    subgraph "IPC Layer"
        CmdToMat["CommandQueue<br/>EfkCmdToMatEdit<br/>1MB Buffer"]
        CmdFromMat["CommandQueue<br/>EfkCmdFromMatEdit<br/>1MB Buffer"]
        Storage["KeyValueFileStorage<br/>EfkStorage<br/>Shared Memory"]
    end
    
    subgraph "Material Editor (C++)"
        MatEditor["Material Editor<br/>effekseerMaterialEditor"]
        Editor["Editor Class"]
        EditorContent["EditorContent"]
    end
    
    MainEditor --> MaterialSelector
    MaterialSelector --> |"OpenMaterial<br/>OpenOrCreateMaterial"| CmdToMat
    
    CmdToMat --> MatEditor
    MatEditor --> Editor
    Editor --> EditorContent
    
    EditorContent --> |"NotifyUpdate"| CmdFromMat
    CmdFromMat --> MainEditor
    
    EditorContent <--> |"AddRef<br/>UpdateFile<br/>ReleaseRef"| Storage
    Storage <--> MainEditor
```

**IPC Command Types:**

1. **Terminate**: Shuts down the material editor [effekseerMaterialEditor.cpp:399-403]()
2. **OpenMaterial**: Opens an existing material file [effekseerMaterialEditor.cpp:404-408]()
3. **OpenOrCreateMaterial**: Opens material or creates new if not found [effekseerMaterialEditor.cpp:409-418]()
4. **NotifyUpdate**: Sends binary material data back to main editor when modified [effekseerMaterialEditor.cpp:422-433]()

**KeyValueFileStorage Integration:**

Each `EditorContent` registers its material path with `KeyValueFileStorage` via `AddRef()`, and writes binary material data via `UpdateFile()` whenever the command history changes. This allows the main editor to immediately see material updates without explicit file I/O.

```mermaid
sequenceDiagram
    participant User
    participant MatEditor as Material Editor
    participant EditorContent
    participant Storage as KeyValueFileStorage
    participant MainEditor as Main Editor
    
    MainEditor->>MatEditor: IPC: OpenMaterial("path/to/mat.efkmat")
    MatEditor->>EditorContent: Load(path)
    EditorContent->>Storage: AddRef(path)
    Storage-->>EditorContent: hasStorageRef_ = true
    
    User->>MatEditor: Edit node graph
    MatEditor->>EditorContent: Material modified
    EditorContent->>EditorContent: Detect CommandManager history change
    EditorContent->>Storage: UpdateFile(path, binaryData)
    EditorContent->>MainEditor: IPC: NotifyUpdate(path)
    
    MainEditor->>Storage: Read material data
    MainEditor->>MainEditor: Reload material in preview
```

**Sources:**
- [Dev/Cpp/EffekseerMaterialEditor/effekseerMaterialEditor.cpp:279-433]()
- [Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp:385-443]()

## Command System

The Material Editor implements undo/redo functionality through the `CommandManager` class and `ICommand` interface.

### Command Pattern Implementation

```mermaid
classDiagram
    class ICommand {
        <<interface>>
        +Execute() void
        +Unexecute() void
        +Merge(ICommand*) bool
        +GetTag() const char*
    }
    
    class ChangeNumberCommand {
        -shared_ptr~NodeProperty~ prop_
        -array~float, 4~ newValue_
        -array~float, 4~ oldValue_
        +Execute() void
        +Unexecute() void
        +Merge(ICommand*) bool
    }
    
    class ChangeStringCommand {
        -shared_ptr~NodeProperty~ prop_
        -string newValue_
        -string oldValue_
        +Execute() void
        +Unexecute() void
        +Merge(ICommand*) bool
    }
    
    class CommandManager {
        -vector~shared_ptr~ICommand~~ commands_
        -int32_t currentIndex_
        -uint64_t historyID_
        -bool mergeDisabled_
        +Execute(shared_ptr~ICommand~) void
        +Undo() void
        +Redo() void
        +GetHistoryID() uint64_t
    }
    
    ICommand <|-- ChangeNumberCommand
    ICommand <|-- ChangeStringCommand
    CommandManager "1" --> "*" ICommand : commands_
```

**Command Types:**

- **ChangeNumberCommand**: Modifies float properties (color, position, numeric values) [efkMat.Models.cpp:95-155]()
- **ChangeStringCommand**: Modifies string properties (names, file paths) [efkMat.Models.cpp:157-227]()
- **ChangeNodeRegionCommand**: Modifies node position and comment size [efkMat.Models.cpp:229-281]()
- **ChangeMultiNodePosCommand**: Modifies positions of multiple nodes simultaneously [efkMat.Models.cpp:283-347]()
- **DelegateCommand**: Wraps lambda functions for custom undo/redo [efkMat.CommandManager.cpp:5-23]()

**Merge Optimization:**

Commands can merge with the previous command if they modify the same property. This prevents creating excessive history entries when dragging sliders or typing. The `Merge()` method checks if commands are compatible and updates the old value while keeping the new value [efkMat.Models.cpp:136-149]().

**Sources:**
- [Dev/Cpp/EffekseerMaterial/efkMat.CommandManager.h:11-97]()
- [Dev/Cpp/EffekseerMaterial/efkMat.CommandManager.cpp:5-176]()
- [Dev/Cpp/EffekseerMaterial/efkMat.Models.cpp:95-347]()

---

# Page: Editor Data Model

# Editor Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- Dev/CMakeLists.txt
- Dev/Cpp/3rdParty/flatbuffers/include/flatbuffers/stl_emulation.h
- Dev/Cpp/EditorCommon/GUI/MainWindow.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h
- Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp
- Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.h
- Dev/Cpp/Viewer/DynamicLinkLibrary.h
- Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs
- Dev/Editor/EffekseerCore/Core.cs
- Dev/Editor/EffekseerCore/Data/IO.cs
- Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurve.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveColor.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveVector2D.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveVector3D.cs
- Dev/Editor/EffekseerCore/packages.config
- Dev/build.Linux.sh
- Dev/clean.sh
- Dev/release/resources/languages/en/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/es/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/ja/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/zhcn/Effekseer_BasicRenderSettings.csv
- Docker/Ubuntu/Dockerfile
- LICENSE_TOOL
- README.md
- Tool/EffekseerLauncher/build_windows.bat
- build.py
- docs/Development/HowToBuild.md
- release_tool.py

</details>



## Purpose and Scope

This document describes the data model used by the Effekseer editor to represent particle effects during authoring. It covers the core data structures (`NodeRoot`, `RendererCommonValues`), custom value types, the command pattern implementation for undo/redo functionality, and the serialization system. For information about binary export and runtime data structures, see [Binary Format and Serialization](#3.4). For the overall editor architecture, see [Main Editor Architecture](#3.1).

---

## Core Static Manager and Global State

The `Core` class in [Dev/Editor/EffekseerCore/Core.cs]() serves as the central static manager for the entire editor, maintaining global state and coordinating between UI and data layers.

### Core Data Structure

```mermaid
graph TB
    Core["Core (static)"]
    
    subgraph "Node Tree"
        Root["NodeRoot Root"]
        SelectedNode["NodeBase SelectedNode"]
    end
    
    subgraph "Effect-Level Settings"
        EffectBehavior["EffectBehaviorValues"]
        Culling["EffectCullingValues"]
        LOD["EffectLODValues"]
        Global["GlobalValues"]
        Dynamic["DynamicValues"]
        ProceduralModel["ProceduralModelValues"]
    end
    
    subgraph "Application Settings"
        Option["OptionValues"]
        Environment["EnvironmentValues"]
        Recording["RecordingValues"]
    end
    
    subgraph "State Management"
        CommandManager["Command.CommandManager"]
        IsChanged["bool IsChanged"]
        ResourceCache["Utils.ResourceCache"]
    end
    
    Core --> Root
    Core --> SelectedNode
    Core --> EffectBehavior
    Core --> Culling
    Core --> LOD
    Core --> Global
    Core --> Dynamic
    Core --> ProceduralModel
    Core --> Option
    Core --> Environment
    Core --> Recording
    Core --> CommandManager
    Core --> IsChanged
    Core --> ResourceCache
```

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:12-217]()

The `Core` class exposes static properties for:

| Property | Type | Description |
|----------|------|-------------|
| `Root` | `NodeRoot` | The root node of the effect hierarchy |
| `SelectedNode` | `NodeBase` | Currently selected node in the tree |
| `EffectBehavior` | `EffectBehaviorValues` | Effect-wide behavior settings |
| `Culling` | `EffectCullingValues` | Culling parameters |
| `LodValues` | `EffectLODValues` | Level-of-detail configuration |
| `Global` | `GlobalValues` | Global effect parameters |
| `Dynamic` | `DynamicValues` | Dynamic input parameters |
| `ProceduralModel` | `ProceduralModelValues` | Procedural model definitions |
| `Option` | `OptionValues` | Editor options |
| `Recording` | `RecordingValues` | Recording/export settings |
| `IsChanged` | `bool` | Dirty flag for unsaved changes |

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:56-217]()

---

## Node Hierarchy Model

The effect is represented as a tree of nodes, where each node can have child nodes and contains rendering and behavior parameters.

### NodeRoot and NodeBase

```mermaid
graph TB
    NodeRoot["NodeRoot"]
    NodeBase["NodeBase (abstract)"]
    Node["Node (concrete)"]
    
    ChildrenCollection["NodeBase.ChildrenCollection"]
    
    NodeRoot --> |inherits| NodeBase
    Node --> |inherits| NodeBase
    NodeBase --> |owns| ChildrenCollection
    
    ChildrenCollection --> |contains| Node
    
    subgraph "Node Properties (example)"
        CommonValues["CommonValues"]
        LocationValues["LocationValues"]
        RotationValues["RotationValues"]
        ScalingValues["ScalingValues"]
        RendererCommonValues["RendererCommonValues"]
        DrawingValues["DrawingValues"]
    end
    
    Node --> CommonValues
    Node --> LocationValues
    Node --> RotationValues
    Node --> ScalingValues
    Node --> RendererCommonValues
    Node --> DrawingValues
```

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:56-60](), [Dev/Editor/EffekseerCore/Core.cs:222-239]()

The node hierarchy supports:
- **Parent-child relationships**: Each node can have multiple children via `ChildrenCollection`
- **Selection tracking**: `Core.SelectedNode` tracks the currently selected node
- **Tree operations**: Add, remove, move nodes with undo/redo support

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:1281-1347]()

---

## RendererCommonValues Structure

The `RendererCommonValues` class is one of the most important data structures in the editor, containing all rendering-related parameters for a node. It is defined in [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs]().

### Material and Texture Configuration

```mermaid
graph TB
    RCV["RendererCommonValues"]
    
    subgraph "Material Settings"
        Material["Enum&lt;MaterialType&gt; Material"]
        EmissiveScaling["Float EmissiveScaling"]
        MaterialFile["MaterialFileParameter"]
    end
    
    subgraph "Texture Slots"
        ColorTexture["PathForImage ColorTexture"]
        NormalTexture["PathForImage NormalTexture"]
        Filter["Enum&lt;FilterType&gt; Filter"]
        Wrap["Enum&lt;WrapType&gt; Wrap"]
    end
    
    subgraph "Blend and Depth"
        AlphaBlend["Enum&lt;AlphaBlendType&gt;"]
        ZWrite["Boolean ZWrite"]
        ZTest["Boolean ZTest"]
    end
    
    subgraph "Fade Effects"
        FadeInType["Enum&lt;FadeInMethod&gt;"]
        FadeIn["FadeInParamater"]
        FadeOutType["Enum&lt;FadeOutMethod&gt;"]
        FadeOut["FadeOutParamater"]
    end
    
    subgraph "UV and Custom Data"
        UV["Enum&lt;UVType&gt; UV"]
        UVDefault["UVDefaultParamater"]
        UVFixed["UVFixedParamater"]
        UVAnimation["UVAnimationSupportedFrameBlendParameter"]
        CustomData1["CustomDataParameter"]
        CustomData2["CustomDataParameter"]
    end
    
    RCV --> Material
    RCV --> EmissiveScaling
    RCV --> MaterialFile
    RCV --> ColorTexture
    RCV --> NormalTexture
    RCV --> Filter
    RCV --> Wrap
    RCV --> AlphaBlend
    RCV --> ZWrite
    RCV --> ZTest
    RCV --> FadeInType
    RCV --> FadeIn
    RCV --> FadeOutType
    RCV --> FadeOut
    RCV --> UV
    RCV --> UVDefault
    RCV --> UVFixed
    RCV --> UVAnimation
    RCV --> CustomData1
    RCV --> CustomData2
```

**Sources**: [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:792-1000]()

### Material Type Enumeration

The `MaterialType` enum determines the rendering behavior:

| Value | Description |
|-------|-------------|
| `Default` | Standard material with color texture |
| `BackDistortion` | Distortion effect affecting background |
| `Lighting` | Material with normal mapping and lighting |
| `File` | Custom material loaded from file |

**Sources**: [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:794-800]()

### Selector Pattern for Conditional Properties

The `RendererCommonValues` class uses C# attributes to implement a selector pattern where certain properties are only shown/serialized based on the value of an enum:

```
[Selector(ID = 3)]
public Value.Enum<MaterialType> Material { get; private set; }

[Selected(ID = 3, Value = (int)MaterialType.Default)]
[Selected(ID = 3, Value = (int)MaterialType.Lighting)]
public Value.Float EmissiveScaling { get; private set; }
```

This pattern ensures that `EmissiveScaling` is only relevant when `Material` is set to `Default` or `Lighting`.

**Sources**: [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:794-805]()

---

## MaterialFileParameter and Dynamic Values

The `MaterialFileParameter` class enables dynamic material parameter management, where the editor adapts its UI based on the contents of a loaded material file.

### Dynamic Value Status Tracking

```mermaid
graph TB
    MFP["MaterialFileParameter"]
    Path["Value.PathForMaterial Path"]
    ValueStatuses["List&lt;ValueStatus&gt; valueStatuses"]
    
    subgraph "ValueStatus Structure"
        StatusKey["StatusKey"]
        ValueObject["object Value"]
        Name["string Name"]
        Description["string Description"]
        IsShown["bool IsShown"]
        Priority["int Priority"]
    end
    
    MFP --> Path
    MFP --> ValueStatuses
    ValueStatuses --> StatusKey
    ValueStatuses --> ValueObject
    ValueStatuses --> Name
    ValueStatuses --> Description
    ValueStatuses --> IsShown
    ValueStatuses --> Priority
    
    subgraph "Material Information"
        MatInfo["Utils.MaterialInformation"]
        Textures["TextureInformation[]"]
        Uniforms["UniformInformation[]"]
        Gradients["GradientInformation[]"]
        CustomData["CustomDataInformation[]"]
    end
    
    Path --> |loads| MatInfo
    MatInfo --> Textures
    MatInfo --> Uniforms
    MatInfo --> Gradients
    MatInfo --> CustomData
    
    MatInfo --> |updates| ValueStatuses
```

**Sources**: [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:138-790]()

### ApplyMaterial Method Flow

When a material file is loaded via `Path.OnChanged`, the `ApplyMaterial` method synchronizes the editor's value status list:

1. **Load material information**: Parse the `.efkmat` file to extract texture, uniform, and gradient definitions
2. **Match existing values**: Use `StatusKey` (combining name and uniform name) to find existing values
3. **Create new values**: If a material parameter is not found, create a new `Value` object (e.g., `Value.Float`, `Value.PathForImage`)
4. **Update visibility**: Set `IsShown` flag based on whether the parameter is exposed in the material
5. **Sync default values**: Update default values from the material file

**Sources**: [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:257-601]()

### StatusKey System

The `StatusKey` class provides a versioned key system for matching material parameters:

```
public class StatusKey
{
    public string Name = string.Empty;
    public string UniformName = string.Empty;
    public string Footer = string.Empty;  // TYPE_T, TYPE_U0, etc.
    
    public override string ToString()
    {
        return System.Net.WebUtility.UrlEncode(Name) + " " + 
               System.Net.WebUtility.UrlEncode(UniformName) + " " + 
               Footer;
    }
}
```

This allows the editor to track material parameters across file changes and project versions.

**Sources**: [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:698-787]()

---

## CustomDataParameter

The `CustomDataParameter` class allows nodes to pass custom data to materials, supporting multiple data types.

### CustomDataType Enumeration

```mermaid
graph TB
    CDP["CustomDataParameter"]
    CustomData["Enum&lt;CustomDataType&gt; CustomData"]
    
    subgraph "Data Type Options"
        None["None"]
        Fixed2D["Fixed2D - Vector2D"]
        Random2D["Random2D - Vector2DWithRandom"]
        Easing2D["Easing2D - Vector2DEasingParamater"]
        FCurve2D["FCurve2D - FCurveVector2D"]
        Fixed4D["Fixed4D - Vector4D"]
        FCurveColor["FCurveColor - FCurveColorRGBA"]
        DynamicInput["DynamicInput"]
    end
    
    CDP --> CustomData
    CustomData --> None
    CustomData --> Fixed2D
    CustomData --> Random2D
    CustomData --> Easing2D
    CustomData --> FCurve2D
    CustomData --> Fixed4D
    CustomData --> FCurveColor
    CustomData --> DynamicInput
```

**Sources**: [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:22-47]()

The selector pattern is used here as well: when `CustomData` is set to `Fixed2D`, only the `Fixed` property (of type `Value.Vector2D`) is shown. When set to `FCurve2D`, only the `FCurve` property is shown.

**Sources**: [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:49-136]()

### GetValues Method

The `GetValues()` method returns an array of `EditableValue` objects that the UI layer can bind to:

```
public EditableValue[] GetValues()
{
    var ret = new List<EditableValue>();
    
    EditableValue ev = new EditableValue();
    ev.Value = CustomData;
    ev.Title = (Name != string.Empty) ? Name : "CustomData" + customDataNum;
    ev.SelfSelectorID = 10;
    ret.Add(ev);
    
    ret.Add(EditableValue.Create(Fixed, this.GetType().GetProperty("Fixed")));
    ret.Add(EditableValue.Create(Random, this.GetType().GetProperty("Random")));
    // ... other properties
    
    return ret.ToArray();
}
```

**Sources**: [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:94-125]()

---

## Value Type System

The editor uses a sophisticated value type system in the `Effekseer.Data.Value` namespace. Each value type wraps primitive data and provides change tracking, undo/redo integration, and serialization support.

### Core Value Types

| Type | Wrapped Data | Description |
|------|--------------|-------------|
| `Value.Int` | `int` | Integer with min/max bounds |
| `Value.Float` | `float` | Floating-point with min/max bounds |
| `Value.Boolean` | `bool` | Boolean flag |
| `Value.String` | `string` | Text string |
| `Value.Vector2D` | `float X, Y` | 2D vector |
| `Value.Vector3D` | `float X, Y, Z` | 3D vector |
| `Value.Vector4D` | `float X, Y, Z, W` | 4D vector |
| `Value.Color` | `byte R, G, B, A` | RGBA color |
| `Value.Enum<T>` | `T` | Enumeration value |
| `Value.Path` | `string` | File path with absolute/relative resolution |

**Sources**: [Dev/Editor/EffekseerCore/Data/IO.cs:478-700]()

### Path Types for Resources

Specialized path types handle resource references:

- `Value.PathForImage`: Texture files with filter string
- `Value.PathForSound`: Audio files
- `Value.PathForModel`: 3D model files
- `Value.PathForMaterial`: Material definition files (`.efkmat`)

These path types resolve relative paths against the project's base path and notify when changed.

**Sources**: [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:145-176]()

### FCurve Value Types

F-Curves provide time-based animation:

- `FCurve<T>`: Single animated value (float or int)
- `FCurveVector2D`: Two animated values (X, Y)
- `FCurveVector3D`: Three animated values (X, Y, Z)
- `FCurveColorRGBA`: Four animated values (R, G, B, A)

Each FCurve contains:
- `StartType` and `EndType`: `Enum<FCurveEdge>` defining edge behavior (Constant, Loop, LoopInversely)
- `OffsetMax` and `OffsetMin`: Random offset range
- `Sampling`: Frequency for binary export
- `Keys`: Collection of `FCurveKey<T>` objects

**Sources**: [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:8-106](), [Dev/Editor/EffekseerCore/Data/Value/FCurveVector2D.cs:8-27](), [Dev/Editor/EffekseerCore/Data/Value/FCurveColor.cs:8-35]()

---

## Command Pattern for Undo/Redo

The editor implements a command pattern through the `Command.CommandManager` class, which is integrated with the `Core` class to provide undo/redo functionality.

### Command Manager Integration

```mermaid
graph TB
    Core["Core (static)"]
    CommandManager["Command.CommandManager"]
    
    subgraph "Command Operations"
        Execute["Execute(ICommand)"]
        Undo["Undo()"]
        Redo["Redo()"]
        StartCollection["StartCollection()"]
        EndCollection["EndCollection()"]
    end
    
    subgraph "Value Change Flow"
        UserAction["User Action in UI"]
        ValueChange["Value.SetValue()"]
        CreateCommand["Create DelegateCommand"]
        ExecuteCommand["CommandManager.Execute()"]
        ChangedEvent["OnChanged event"]
        UpdateFlag["Set Core.IsChanged"]
    end
    
    Core --> CommandManager
    CommandManager --> Execute
    CommandManager --> Undo
    CommandManager --> Redo
    CommandManager --> StartCollection
    CommandManager --> EndCollection
    
    UserAction --> ValueChange
    ValueChange --> CreateCommand
    CreateCommand --> ExecuteCommand
    ExecuteCommand --> ChangedEvent
    ChangedEvent --> UpdateFlag
```

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:325](), [Dev/Editor/EffekseerCore/Core.cs:1268-1271]()

### Command Collection Pattern

Complex operations that involve multiple changes use command collections:

```csharp
Command.CommandManager.StartCollection();
// Multiple operations here
movedNode.Parent.RemoveChild(movedNode);
targetParent.AddChild(movedNode, targetIndex);
SelectedNode = movedNode;
Command.CommandManager.EndCollection();
```

This ensures that multiple related operations are treated as a single undoable action.

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:1332-1345]()

### IsChanged Flag

The `Core.IsChanged` flag is automatically updated when the command manager executes commands:

```csharp
static void CommandManager_Changed(object sender, EventArgs e)
{
    IsChanged = true;
}
```

This provides dirty tracking for unsaved changes.

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:1268-1271]()

---

## Serialization System

The editor uses XML for project file persistence and a separate binary format for runtime export.

### XML Serialization Architecture

```mermaid
graph TB
    subgraph "Save Process"
        SaveAsXmlDocument["Core.SaveAsXmlDocument()"]
        SaveObjectToElement["IO.SaveObjectToElement()"]
        SaveToElement["IO.SaveToElement&lt;T&gt;()"]
        XmlDocument["System.Xml.XmlDocument"]
    end
    
    subgraph "Load Process"
        LoadFromXml["Core.LoadFromXml()"]
        LoadObjectFromElement["IO.LoadObjectFromElement()"]
        LoadFromElement["IO.LoadFromElement()"]
    end
    
    subgraph "Data to Serialize"
        Root["NodeRoot"]
        Behavior["EffectBehaviorValues"]
        Culling["EffectCullingValues"]
        LOD["EffectLODValues"]
        Global["GlobalValues"]
        Dynamic["DynamicValues"]
        Recording["RecordingValues (conditional)"]
    end
    
    SaveAsXmlDocument --> SaveObjectToElement
    SaveObjectToElement --> SaveToElement
    SaveToElement --> XmlDocument
    
    Root --> SaveObjectToElement
    Behavior --> SaveObjectToElement
    Culling --> SaveObjectToElement
    LOD --> SaveObjectToElement
    Global --> SaveObjectToElement
    Dynamic --> SaveObjectToElement
    Recording --> SaveObjectToElement
    
    LoadFromXml --> LoadObjectFromElement
    LoadObjectFromElement --> LoadFromElement
```

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:616-666](), [Dev/Editor/EffekseerCore/Core.cs:719-989]()

### Project File Structure

The saved XML follows this structure:

```xml
<?xml version="1.0" encoding="utf-8"?>
<EffekseerProject>
  <Root>
    <!-- Node hierarchy -->
  </Root>
  <Behavior>
    <!-- Effect behavior settings -->
  </Behavior>
  <Culling>
    <!-- Culling parameters -->
  </Culling>
  <LOD>
    <!-- LOD settings -->
  </LOD>
  <Global>
    <!-- Global parameters -->
  </Global>
  <Dynamic>
    <!-- Dynamic input definitions -->
  </Dynamic>
  <ProceduralModel>
    <!-- Procedural model definitions -->
  </ProceduralModel>
  <Recording>
    <!-- Recording settings (optional) -->
  </Recording>
  <ToolVersion>1.80β2</ToolVersion>
  <Version>3</Version>
  <StartFrame>0</StartFrame>
  <EndFrame>160</EndFrame>
  <IsLoop>True</IsLoop>
</EffekseerProject>
```

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:629-653]()

### IO Attribute System

Properties are decorated with `IOAttribute` to control serialization:

```csharp
[IO(Export = true)]
public MaterialFileParameter MaterialFile { get; private set; }
```

When `Export = true`, the property is always serialized. When not specified, properties are only serialized if they differ from defaults (unless `isClip = true`).

**Sources**: [Dev/Editor/EffekseerCore/Data/IO.cs:118-119](), [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:849-855]()

### Reflection-Based Serialization

The `IO.SaveObjectToElement` method uses reflection to discover and serialize properties:

```csharp
var properties = o.GetType().GetProperties(BindingFlags.Public | BindingFlags.Instance);

foreach (var property in properties)
{
    var io_attribute = property.GetCustomAttributes(typeof(IOAttribute), false)
                              .FirstOrDefault() as IOAttribute;
    if (io_attribute != null && !io_attribute.Export) continue;
    
    var propertyName = property.Name;
    var propertyType = property.PropertyType;
    var property_value = property.GetValue(o, null);
    
    SaveObjectToElement(doc, isClip, e_o, requiredToExport, 
                       propertyName, propertyType, property_value);
}
```

**Sources**: [Dev/Editor/EffekseerCore/Data/IO.cs:110-167]()

### Version Migration System

When loading older project files, the editor applies version-specific updaters:

```csharp
if (toolVersion < ParseVersion("1.50β3"))
{
    var updater = new Utils.ProjectVersionUpdator14xTo15x();
    updater.Update(doc);
}

if (toolVersion < ParseVersion("1.60α1"))
{
    var updater = new Utils.ProjectVersionUpdator15xTo16Alpha1();
    updater.Update(doc);
}
// ... more version checks
```

This ensures backward compatibility with projects created in older versions of Effekseer.

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:795-983]()

---

## Copy/Paste System

The editor provides copy/paste functionality at the node level and for individual properties.

### Copy/Paste Implementation

```mermaid
graph LR
    Copy["Core.Copy(NodeBase)"]
    SaveToXml["IO.SaveObjectToElement()"]
    XmlString["string (XML)"]
    Paste["Core.Paste(NodeBase, string)"]
    LoadFromXml["IO.LoadFromElement()"]
    
    Copy --> SaveToXml
    SaveToXml --> XmlString
    XmlString --> Paste
    Paste --> LoadFromXml
    LoadFromXml --> |Apply to| NodeBase
```

The copy operation serializes a node to XML:

```csharp
public static string Copy(Data.NodeBase node)
{
    if (node == null) return string.Empty;
    
    System.Xml.XmlDocument doc = new System.Xml.XmlDocument();
    var element = Data.IO.SaveObjectToElement(doc, "CopiedNode", node, true);
    doc.AppendChild(element);
    
    return doc.InnerXml;
}
```

The paste operation deserializes and applies the XML:

```csharp
public static void Paste(Data.NodeBase node, string data)
{
    if (node == null) return;
    if (!IsValidXml(data)) return;
    
    System.Xml.XmlDocument doc = new System.Xml.XmlDocument();
    doc.LoadXml(data);
    
    if (doc.ChildNodes.Count == 0 || doc.ChildNodes[0].Name != "CopiedNode") return;
    
    Command.CommandManager.StartCollection();
    Data.IO.LoadFromElement(doc.ChildNodes[0] as System.Xml.XmlElement, node, true);
    Command.CommandManager.EndCollection();
}
```

**Sources**: [Dev/Editor/EffekseerCore/Core.cs:492-567]()

---

## Summary

The Effekseer editor data model is characterized by:

1. **Static Core Manager**: The `Core` class provides a global access point for all editor state
2. **Node Hierarchy**: Effects are represented as trees of `NodeBase` objects, with `NodeRoot` at the top
3. **Value Type System**: Strongly-typed wrappers (`Value.Int`, `Value.Float`, etc.) provide change tracking and undo/redo integration
4. **Dynamic Material Parameters**: `MaterialFileParameter` adapts the editor UI based on loaded material files using a `ValueStatus` tracking system
5. **Command Pattern**: All modifications go through `Command.CommandManager` for undo/redo support
6. **XML Serialization**: Reflection-based serialization with attribute control and version migration
7. **Selector Pattern**: UI properties are conditionally shown based on enum values using `[Selector]` and `[Selected]` attributes

This architecture separates data representation from UI concerns while maintaining type safety and providing comprehensive undo/redo functionality throughout the editor.

**Sources**: [Dev/Editor/EffekseerCore/Core.cs](), [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs](), [Dev/Editor/EffekseerCore/Data/IO.cs]()

---

# Page: Binary Format and Serialization

# Binary Format and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- Dev/CMakeLists.txt
- Dev/Cpp/3rdParty/flatbuffers/include/flatbuffers/stl_emulation.h
- Dev/Cpp/EditorCommon/GUI/MainWindow.cpp
- Dev/Cpp/Effekseer/Effekseer.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Base.Pre.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.h
- Dev/Cpp/Viewer/3D/EffectRenderer.cpp
- Dev/Cpp/Viewer/3D/EffectRenderer.h
- Dev/Cpp/Viewer/DynamicLinkLibrary.h
- Dev/Editor/EffekseerCore/Binary/Exporter.cs
- Dev/Editor/EffekseerCore/Core.cs
- Dev/Editor/EffekseerCore/packages.config
- Dev/Editor/EffekseerCoreGUI/swig/EffectRecorder.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffectRenderer.cs
- Dev/Editor/EffekseerCoreGUI/swig/ViewerEffectBehavior.cs
- Dev/build.Linux.sh
- Dev/clean.sh
- Docker/Ubuntu/Dockerfile
- LICENSE_TOOL
- README.md
- Tool/EffekseerLauncher/build_windows.bat
- build.py
- docs/Development/HowToBuild.md
- release_tool.py

</details>



## Purpose and Scope

This document describes Effekseer's binary effect file format (.efkefc) and the serialization pipeline that converts editor data into runtime-loadable binary structures. It covers:

- The .efkefc binary format structure and header specification
- The C# export pipeline ([Binary.Exporter](#)) that serializes editor data
- The C++ runtime loader ([EffectFactory](#)) that deserializes binary data into `EffectImplemented` instances
- Resource path storage and resolution mechanisms
- Version migration system for backward compatibility

For information about the XML-based editor project format, see [Main Editor Architecture](#3.1). For runtime effect playback, see [Manager and Effect Core](#2.1). For material-specific binary formats (.efkmat), see [Material Editor](#3.2).

---

## Binary File Format Structure

The .efkefc binary format uses a chunk-based structure with a magic header, version identifier, and ordered resource/parameter sections.

### File Header Specification

| Offset | Size | Type | Field | Description |
|--------|------|------|-------|-------------|
| 0x00 | 4 | char[4] | Magic | "SKFE" (little-endian: 0x45, 0x46, 0x4B, 0x53) |
| 0x04 | 4 | int32 | Version | Binary format version (e.g., 1810 for v1.80) |
| 0x08+ | Variable | - | Resources | Color textures, normal textures, distortion textures, sounds, models, materials, curves |
| - | Variable | - | Dynamic Inputs | Default values for dynamic parameters |
| - | Variable | - | Node Tree | Hierarchical effect node structure |

**Sources:**
- [Dev/Editor/EffekseerCore/Binary/Exporter.cs:69-73]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:315-320]()

### Resource Section Layout

```mermaid
graph TB
    subgraph "Binary File Structure"
        Header["Header<br/>'SKFE' + Version"]
        ColorTex["Color Textures<br/>Count + Paths[]"]
        NormalTex["Normal Textures<br/>Count + Paths[]"]
        DistTex["Distortion Textures<br/>Count + Paths[]"]
        Sounds["Sounds<br/>Count + Paths[]"]
        Models["Models<br/>Count + Paths[]"]
        Materials["Materials<br/>Count + Paths[]"]
        Curves["Curves<br/>Count + Paths[]"]
        ProcModels["Procedural Models<br/>Count + Parameters[]"]
        DynInputs["Dynamic Inputs<br/>Count + Defaults[]"]
        DynEq["Dynamic Equations<br/>Count + Bytecode[]"]
        NodeTree["Node Tree<br/>Hierarchical Structure"]
    end
    
    Header --> ColorTex
    ColorTex --> NormalTex
    NormalTex --> DistTex
    DistTex --> Sounds
    Sounds --> Models
    Models --> Materials
    Materials --> Curves
    Curves --> ProcModels
    ProcModels --> DynInputs
    DynInputs --> DynEq
    DynEq --> NodeTree
```
**Diagram: Binary file section ordering**

**Sources:**
- [Dev/Editor/EffekseerCore/Binary/Exporter.cs:677-794]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:329-531]()

### String Encoding

Resource paths are stored as null-terminated UTF-16 (Unicode) strings with a length prefix:

```
[Length: int32] [UTF-16 String Data] [0x00, 0x00 terminator]
```

The length field represents the number of 16-bit characters plus the null terminator, divided by 2.

**Sources:**
- [Dev/Editor/EffekseerCore/Binary/Exporter.cs:680-683]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:341-344]()

---

## Export Pipeline: C# Editor to Binary

The export process traverses the editor's node tree, collects resource paths, and serializes data in a deterministic order.

```mermaid
graph TB
    Designer["Designer Edits Effect"]
    CoreRoot["Core.Root<br/>(NodeRoot)"]
    SaveAsXml["Core.SaveAsXmlDocument()<br/>Creates XML Document"]
    EfkEfc["EfkEfc Class<br/>Container for Binary + XML"]
    Exporter["Binary.Exporter.Export()<br/>Main Export Entry Point"]
    
    subgraph "Resource Collection Phase"
        GetTex["get_textures() Lambda<br/>Traverses Node Tree"]
        GetWaves["get_waves() Lambda"]
        GetModels["get_models() Lambda"]
        GetMaterials["get_materials() Lambda"]
        GetCurves["get_curves() Lambda"]
        GetProcModels["get_procedural_models() Lambda"]
    end
    
    subgraph "Serialization Phase"
        WriteHeader["Write 'SKFE' + Version"]
        WriteTextures["Write Texture Paths<br/>UsedTextures HashSet"]
        WriteResources["Write Sounds/Models/Materials"]
        WriteDynamic["Write Dynamic Inputs/Equations"]
        WriteNodes["Write Node Hierarchy"]
    end
    
    BinaryData["byte[] Binary Data"]
    EfkEfcFile[".efkefc File on Disk"]
    
    Designer --> CoreRoot
    CoreRoot --> SaveAsXml
    SaveAsXml --> EfkEfc
    EfkEfc --> Exporter
    
    Exporter --> GetTex
    GetTex --> GetWaves
    GetWaves --> GetModels
    GetModels --> GetMaterials
    GetMaterials --> GetCurves
    GetCurves --> GetProcModels
    
    GetProcModels --> WriteHeader
    WriteHeader --> WriteTextures
    WriteTextures --> WriteResources
    WriteResources --> WriteDynamic
    WriteDynamic --> WriteNodes
    
    WriteNodes --> BinaryData
    BinaryData --> EfkEfc
    EfkEfc --> EfkEfcFile
```
**Diagram: Export pipeline from editor to .efkefc file**

**Sources:**
- [Dev/Editor/EffekseerCore/Core.cs:709-717]()
- [Dev/Editor/EffekseerCore/Binary/Exporter.cs:65-67]()

### Binary.Exporter Class

The `Binary.Exporter` class in the C# editor performs the serialization:

**Key Methods:**
- `Export(Data.NodeRoot rootNode, float magnification)` - Main entry point at [Dev/Editor/EffekseerCore/Binary/Exporter.cs:65]()
- Internal lambdas for resource collection: `get_textures`, `get_waves`, `get_models`, `get_materials`, `get_curves`, `get_procedural_models` starting at [Dev/Editor/EffekseerCore/Binary/Exporter.cs:92]()

**Resource Collection Strategy:**
1. Traverse the node tree recursively via lambdas
2. Collect unique resource paths into `HashSet<string>` collections (`UsedTextures`, `Sounds`, `Models`, etc.)
3. Sort paths alphabetically to ensure deterministic output
4. Assign indices to each resource for reference in node data

**Sources:**
- [Dev/Editor/EffekseerCore/Binary/Exporter.cs:38-90]()
- [Dev/Editor/EffekseerCore/Binary/Exporter.cs:352-647]()

### Version Constants

Export versions are defined in the `ExporterVersion` enum:

```csharp
public enum ExporterVersion
{
    Ver1500 = 1500,
    Ver16Alpha1 = 1600,
    // ... incremental versions
    Ver18Alpha3 = 1802,
    Ver1800 = 1810,
    Latest = Ver1800,
}
```

The current version (`Latest`) is written to the binary header at export time.

**Sources:**
- [Dev/Editor/EffekseerCore/Binary/Exporter.cs:11-36]()

---

## Runtime Loading: Binary to C++ Structures

The C++ runtime uses the `EffectFactory` and `EffectImplemented` classes to deserialize binary data.

```mermaid
graph TB
    subgraph "Loading Entry Points"
        EffectCreate["Effect::Create()<br/>Static Factory"]
        EffectLoader["EffectLoader::Load()<br/>File I/O"]
    end
    
    subgraph "EffectFactory Processing"
        OnCheckSupported["EffectFactory::OnCheckIsBinarySupported()<br/>Validate 'SKFE' Header"]
        OnLoading["EffectFactory::OnLoading()<br/>Calls LoadBody"]
        OnLoadingResource["EffectFactory::OnLoadingResource()<br/>Load Actual Resources"]
    end
    
    subgraph "EffectImplemented Deserialization"
        LoadBody["EffectImplemented::LoadBody()<br/>Parse Binary Structure"]
        BinaryReader["BinaryReader&lt;true&gt;<br/>Template Helper"]
        ReadHeader["Read Header + Version"]
        ReadColorTex["Read m_ImagePaths"]
        ReadNormalTex["Read m_normalImagePaths"]
        ReadDistTex["Read m_distortionImagePaths"]
        ReadWaves["Read m_WavePaths"]
        ReadModels["Read modelPaths_"]
        ReadMaterials["Read materialPaths_"]
        ReadCurves["Read curvePaths_"]
        ReadProcModels["Read proceduralModelParameters_"]
        ReadDynamic["Read defaultDynamicInputs<br/>dynamicEquation"]
        ReadNodes["Read Node Tree<br/>Recursive LoadChildren"]
    end
    
    subgraph "Resource Manager"
        ResourceMgr["ResourceManager"]
        LoadTexture["LoadTexture()<br/>via TextureLoader"]
        LoadSound["LoadSoundData()<br/>via SoundLoader"]
        LoadModel["LoadModel()<br/>via ModelLoader"]
        LoadMaterial["LoadMaterial()<br/>via MaterialLoader"]
        LoadCurve["LoadCurve()<br/>via CurveLoader"]
    end
    
    EffectCreate --> EffectLoader
    EffectLoader --> OnCheckSupported
    OnCheckSupported --> OnLoading
    OnLoading --> LoadBody
    LoadBody --> BinaryReader
    BinaryReader --> ReadHeader
    ReadHeader --> ReadColorTex
    ReadColorTex --> ReadNormalTex
    ReadNormalTex --> ReadDistTex
    ReadDistTex --> ReadWaves
    ReadWaves --> ReadModels
    ReadModels --> ReadMaterials
    ReadMaterials --> ReadCurves
    ReadCurves --> ReadProcModels
    ReadProcModels --> ReadDynamic
    ReadDynamic --> ReadNodes
    
    OnLoading --> OnLoadingResource
    OnLoadingResource --> ResourceMgr
    ResourceMgr --> LoadTexture
    ResourceMgr --> LoadSound
    ResourceMgr --> LoadModel
    ResourceMgr --> LoadMaterial
    ResourceMgr --> LoadCurve
```
**Diagram: Runtime loading pipeline from .efkefc to EffectImplemented**

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:263-302]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:36-189]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:304-531]()

### EffectFactory Class

The `EffectFactory` class (defined at [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h:112-222]()) provides hooks for custom binary loading:

**Key Virtual Methods:**
- `OnCheckIsBinarySupported(const void* data, int32_t size)` - Validates the "SKFE" magic header
- `OnLoading(Effect* effect, ...)` - Calls `LoadBody` to parse the binary structure
- `OnLoadingResource(Effect* effect, ...)` - Loads actual resource data (textures, sounds, models)
- `OnUnloadingResource(Effect* effect)` - Releases resources when effect is destroyed

The default implementation loads resources automatically via the `ResourceManager`.

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:107-253]()

### EffectImplemented::LoadBody Method

The core deserialization logic resides in `EffectImplemented::LoadBody` at [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:304]():

**Loading Sequence:**
1. **Validate Header** (lines 315-318): Check for "SKFE" magic bytes
2. **Read Version** (line 320): Store in `m_version` for compatibility checks
3. **Version Validation** (lines 323-326): Reject if version > `SupportBinaryVersion` (Version18 = 1810)
4. **Color Textures** (lines 329-346): Read count, allocate `m_ImagePaths` and `m_pImages` vectors
5. **Normal/Distortion Textures** (lines 349-387): Read if version >= 9
6. **Sounds** (lines 390-410): Read if version >= 1
7. **Models** (lines 412-432): Read if version >= 6
8. **Materials** (lines 434-454): Read if version >= 15
9. **Curves** (lines 456-476): Read if version >= Version16Alpha8
10. **Procedural Models** (lines 478-493): Read parameters for runtime generation
11. **Dynamic Inputs** (lines 503-518): Read default values for `defaultDynamicInputs` array
12. **Dynamic Equations** (lines 521-541): Read bytecode for runtime evaluation
13. **Node Tree** (subsequent code): Recursive deserialization of effect hierarchy

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:304-541]()

### BinaryReader Helper

The `BinaryReader<true>` template (with endian-swapping) provides type-safe deserialization:

```cpp
BinaryReader<true> binaryReader(const_cast<uint8_t*>(data), size);
binaryReader.Read(imageCount, 0, elementCountMax);  // With bounds checking
binaryReader.Read(m_ImagePaths[i].get(), length);   // Read char16_t array
```

Bounds checking prevents buffer overruns using `elementCountMax` (1024) and `dynamicBinaryCountMax` (102400).

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:307-312]()

---

## Resource Resolution and Loading

Resource paths stored in the binary are relative paths. The runtime resolves them by combining with a base material path.

```mermaid
graph LR
    subgraph "Binary Storage"
        RelPath["Relative Path<br/>'textures/particle.png'"]
    end
    
    subgraph "Runtime Resolution"
        MaterialPath["materialPath Parameter<br/>'C:/effects/'"]
        PathHelper["PathHelper::Combine()<br/>Path Concatenation"]
        FullPath["Full Path<br/>'C:/effects/textures/particle.png'"]
    end
    
    subgraph "ResourceManager"
        LoadTexture["ResourceManager::LoadTexture()"]
        TextureLoader["TextureLoader Interface"]
        TextureData["TextureRef<br/>GPU Texture Handle"]
    end
    
    subgraph "Effect Storage"
        ImagePaths["m_ImagePaths[i]<br/>Relative Path Storage"]
        Images["m_pImages[i]<br/>TextureRef Storage"]
    end
    
    RelPath --> PathHelper
    MaterialPath --> PathHelper
    PathHelper --> FullPath
    FullPath --> LoadTexture
    LoadTexture --> TextureLoader
    TextureLoader --> TextureData
    TextureData --> Images
    RelPath --> ImagePaths
```
**Diagram: Resource path resolution and loading flow**

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:127-189]()

### Path Resolution Process

In `EffectFactory::OnLoadingResource`:

1. **Path Combination**: For each resource, combine `materialPath` (directory of .efkefc) with `effect->GetColorImagePath(i)` (relative path from binary)
2. **Resource Loading**: Call `resourceMgr->LoadTexture(fullPath, TextureType::Color)` which delegates to the user-provided `TextureLoader`
3. **Reference Storage**: Store returned `TextureRef` in the effect's `m_pImages` vector
4. **Indexed Access**: At runtime, nodes reference textures by integer index into these vectors

**Resource Types:**
- **Color Textures**: `TextureType::Color` (main particle textures)
- **Normal Textures**: `TextureType::Normal` (lighting calculations)
- **Distortion Textures**: `TextureType::Distortion` (background distortion effects)

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:131-178]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h:118-140]()

### Deferred Resource Loading

The binary stores only resource **paths**, not the actual resource data. This enables:

- **Resource Sharing**: Multiple effects can reference the same texture/model by path
- **Custom Loaders**: Applications provide their own `TextureLoader`, `ModelLoader`, etc.
- **Delayed Loading**: Resources are loaded when `OnLoadingResource` is called, after binary parsing
- **Memory Efficiency**: Unused resources (due to LOD/culling) may never be loaded

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:127-242]()

---

## Version Migration System

Effekseer maintains backward compatibility by detecting file versions and applying migration transformations.

### Version Constants

| Constant | Value | Defined In |
|----------|-------|------------|
| `Version16Alpha8` | 1607 | [Utils/Effekseer.BinaryVersion.h]() |
| `Version17` | 1710 | [Utils/Effekseer.BinaryVersion.h]() |
| `Version18` | 1810 | [Utils/Effekseer.BinaryVersion.h]() |
| `SupportBinaryVersion` | Version18 | [EffectImplemented.h:107]() |

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h:107]()

### Migration Trigger Points

The C# editor applies migrations when loading XML project files (not binary):

```mermaid
graph TB
    LoadXml["Core.LoadFromXml()<br/>Parse XML Document"]
    CheckVersion["ParseVersion(toolVersion)<br/>Parse α/β/RC Suffixes"]
    
    subgraph "Migration Chain"
        V14to15["toolVersion &lt; 1.50β3<br/>ProjectVersionUpdator14xTo15x"]
        V15to16A1["toolVersion &lt; 1.60α1<br/>ProjectVersionUpdator15xTo16Alpha1"]
        V16A1toA2["toolVersion &lt;= 1.60α2<br/>ProjectVersionUpdator16Alpha1To16Alpha2"]
        V16A2to16["toolVersion &lt; 1.60α3<br/>ProjectVersionUpdator16Alpha2To16x"]
        V16A5to16["toolVersion &lt; 1.60α6<br/>ProjectVersionUpdator16Alpha5To16x"]
        V16A8to16["toolVersion &lt; 1.60α9<br/>ProjectVersionUpdator16Alpha8To16x"]
        V16to17A1["toolVersion &lt; 1.70α1<br/>ProjectVersionUpdator16xTo17Alpha1"]
        V17A1toA2["toolVersion &lt; 1.70α2<br/>ProjectVersionUpdator17Alpha1To17Alpha2"]
        V17to18B2["toolVersion &lt; 1.80β2<br/>ProjectVersionUpdator17To18Beta2"]
    end
    
    UpdatedRoot["NodeRoot with Migrated Data"]
    
    LoadXml --> CheckVersion
    CheckVersion --> V14to15
    V14to15 --> V15to16A1
    V15to16A1 --> V16A1toA2
    V16A1toA2 --> V16A2to16
    V16A2to16 --> V16A5to16
    V16A5to16 --> V16A8to16
    V16A8to16 --> V16to17A1
    V16to17A1 --> V17A1toA2
    V17A1toA2 --> V17to18B2
    V17to18B2 --> UpdatedRoot
```
**Diagram: Version migration chain in C# editor**

**Sources:**
- [Dev/Editor/EffekseerCore/Core.cs:795-983]()

### C++ Runtime Compatibility

The C++ runtime does **not** perform migrations. It only validates that the binary version is supported:

```cpp
if (m_version > SupportBinaryVersion)
{
    return false;  // Reject files from newer editor versions
}
```

Conditional loading based on version:
```cpp
if (m_version >= 9)  // Normal/distortion textures added in v9
{
    // Read normal and distortion texture paths
}
```

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:323-326]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:349-387]()

### ParseVersion Algorithm

The editor's `ParseVersion` function (at [Dev/Editor/EffekseerCore/Core.cs:1166]()) converts version strings like "1.60α3" to comparable integers:

1. **Extract Minor Version Suffix**: Identify α (alpha), β (beta), or RC (release candidate)
2. **Assign Base Offsets**: α=0, β=10, RC=20, (stable)=30
3. **Parse Major.Minor**: Convert "1.60" → 16000
4. **Combine**: `(major*minor*100) + minorOffset` → "1.60α3" becomes 16003

This enables numeric comparisons like `if (toolVersion < ParseVersion("1.60α3"))`.

**Sources:**
- [Dev/Editor/EffekseerCore/Core.cs:1166-1266]()

---

## Binary Format Variations

### .efkefc vs .efkbac Format

The standard `.efkefc` format can include an additional XML section for backup purposes (.efkbac):

| Format | Contains | Use Case |
|--------|----------|----------|
| `.efkefc` | Binary data + Optional XML metadata | Standard effect file for runtime |
| `.efkbac` | Binary data + XML metadata + `<BackupOriginalPath>` | Automatic backup with recovery path |

**EfkEfc Container Class** ([Dev/Editor/EffekseerCore/IO/EfkEfc.cs]()):
- Stores both binary effect data and XML editor metadata
- Binary data is used by runtime; XML is for editor compatibility
- `Save(path)` writes both sections to a single file
- `Load(path)` reads both sections, checking for "EFKE" magic header

**Backup-Specific Extensions:**
- `Core.SaveBackup(path)` adds a `<BackupOriginalPath>` XML element pointing to the original .efkefc
- `Core.OpenBackup(path)` extracts this path and restores the original file location reference

**Sources:**
- [Dev/Editor/EffekseerCore/Core.cs:674-706]()
- [Dev/Editor/EffekseerCore/Core.cs:991-1056]()

### Compression and Optimization

The binary format does **not** use compression. Resource paths are stored verbatim as Unicode strings. Potential optimizations:

1. **String Deduplication**: Currently, identical paths (e.g., shared textures) are stored multiple times in different nodes
2. **Index-Based References**: The exporter assigns indices to resources (see `texture_and_index` map at [Dev/Editor/EffekseerCore/Binary/Exporter.cs:352-359]()), but paths are still written in full to the file
3. **Binary Compactness**: Numeric data uses fixed-width types (int32, float32) with no variable-length encoding

**Sources:**
- [Dev/Editor/EffekseerCore/Binary/Exporter.cs:352-647]()

---

## Data Integrity and Validation

### Magic Header Validation

Both editor and runtime validate the "SKFE" header:

**C# Editor** ([Dev/Editor/EffekseerCore/Core.cs:1023-1032]()):
```csharp
if (buf[0] != 'E' || buf[1] != 'F' || buf[2] != 'K' || buf[3] != 'E')
{
    isNewFormat = false;  // Fall back to legacy XML format
}
```

**C++ Runtime** ([Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:315-318]()):
```cpp
int head = 0;
binaryReader.Read(head);
if (memcmp(&head, "SKFE", 4) != 0)
    return false;  // Reject invalid files
```

**Sources:**
- [Dev/Editor/EffekseerCore/Core.cs:1023-1032]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:107-115]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:315-318]()

### Bounds Checking

The `BinaryReader` template enforces maximum element counts to prevent memory exhaustion:

```cpp
const int32_t elementCountMax = 1024;          // Max textures/models/etc.
const int32_t dynamicBinaryCountMax = 102400;  // Max dynamic equation bytecode size

binaryReader.Read(imageCount, 0, elementCountMax);  // Reject if > 1024
```

If counts exceed limits, the read operation fails and loading aborts.

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:307-308]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:331]()

---

## Summary Table: Key Classes and Methods

| Component | Language | Key Classes/Methods | Purpose |
|-----------|----------|---------------------|---------|
| **Export** | C# | `Binary.Exporter.Export()` | Serialize editor data to binary |
| | | `Core.SaveAsXmlDocument()` | Generate XML metadata |
| | | `EfkEfc.Save()` | Write .efkefc file |
| **Import** | C++ | `EffectFactory::OnLoading()` | Parse binary structure |
| | | `EffectImplemented::LoadBody()` | Deserialize effect data |
| | | `BinaryReader<true>` | Type-safe reading with endian swap |
| **Resources** | C++ | `EffectFactory::OnLoadingResource()` | Load actual GPU/audio resources |
| | | `ResourceManager::LoadTexture()` | Resolve paths and create resources |
| **Validation** | C#/C++ | Magic header check ("SKFE") | Detect file format |
| | | Version comparison | Ensure compatibility |
| **Migration** | C# | `ProjectVersionUpdatorXXX` classes | Update old project files |
| | | `Core.ParseVersion()` | Parse α/β/RC version strings |

**Sources:**
- [Dev/Editor/EffekseerCore/Binary/Exporter.cs:38-90]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:36-253]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:304-541]()
- [Dev/Editor/EffekseerCore/Core.cs:795-983]()

---

# Page: GUI and Preview System

# GUI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Viewer/EffekseerTool/EffekseerTool.Base.h
- Dev/Cpp/Viewer/GUI/NodeFrameTimeline.cpp
- Dev/Cpp/Viewer/GUI/NodeFrameTimeline.h
- Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp
- Dev/Cpp/Viewer/GUI/efk.GUIManager.h
- Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.cpp
- Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.h
- Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.cpp
- Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.h
- Dev/Cpp/Viewer/Graphics/efk.Graphics.h
- Dev/Cpp/Viewer/dll_cs.cxx
- Dev/Editor/Effekseer/GUI/Dock/EffectViwer.cs
- Dev/Editor/Effekseer/GUI/Dock/NodeTreeView.cs
- Dev/Editor/Effekseer/GUI/Dock/Recorder.cs
- Dev/Editor/EffekseerCoreGUI/GUI/Icons.cs
- Dev/Editor/EffekseerCoreGUI/GUI/Viewer.cs
- Dev/Editor/EffekseerCoreGUI/Images.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs
- Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs
- Dev/viewer.i

</details>



The GUI Framework provides an ImGui-based graphical user interface system that bridges C++ native functionality with C# editor applications through SWIG-generated bindings. This framework serves as the foundation for all user interface components in both the Effekseer editor and viewer applications, handling window management, input processing, rendering, and cross-platform compatibility.

For information about the core runtime engine, see [Runtime Engine](#2). For details about editor applications that use this framework, see [Editor Applications](#3).

## Architecture Overview

The GUI Framework follows a layered architecture where ImGui provides the core rendering capabilities, wrapped by a C++ management layer, and exposed to C# applications through SWIG-generated bindings.

```mermaid
graph TB
    subgraph "C# Editor Layer"
        CSEditor["C# Editor Applications"]
        CSGUIManager["GUIManager.cs"]
        CSComponents["GUI Components<br/>(NodeTreeView, Viewer, etc.)"]
    end
    
    subgraph "SWIG Binding Layer"
        SWIGWrapper["EffekseerNativePINVOKE.cs"]
        SWIGBridge["dll_cs.cxx"]
        SWIGCallbacks["Director Callbacks"]
    end
    
    subgraph "C++ Native Layer"
        NativeGUIManager["efk::GUIManager"]
        ImGuiWrapper["ImGui Integration"]
        WindowSystem["efk::Window"]
        GraphicsAbstraction["Graphics Device Abstraction"]
    end
    
    subgraph "Platform Layer"
        ImGui["ImGui Core"]
        GLFW["GLFW Window System"]
        GraphicsAPIs["OpenGL / DirectX"]
    end
    
    CSEditor --> CSGUIManager
    CSEditor --> CSComponents
    CSGUIManager --> SWIGWrapper
    CSComponents --> SWIGWrapper
    SWIGWrapper --> SWIGBridge
    SWIGBridge --> SWIGCallbacks
    SWIGBridge --> NativeGUIManager
    NativeGUIManager --> ImGuiWrapper
    NativeGUIManager --> WindowSystem
    ImGuiWrapper --> ImGui
    WindowSystem --> GLFW
    GraphicsAbstraction --> GraphicsAPIs
    
    style CSEditor fill:#e1f5fe
    style NativeGUIManager fill:#f3e5f5
    style SWIGBridge fill:#e8f5e8
```

Sources: [Dev/Cpp/Viewer/GUI/efk.GUIManager.h:1-500](), [Dev/Cpp/Viewer/dll_cs.cxx:1-100](), [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:1-50]()

## Core Components

### Native GUI Manager

The `efk::GUIManager` class serves as the central orchestrator for all GUI operations, managing ImGui initialization, window lifecycle, and graphics device integration.

```mermaid
graph LR
    subgraph "efk::GUIManager Core Functions"
        Init["Initialize()"]
        InitGUI["InitializeGUI()"]
        ResetGUI["ResetGUI()"]
        RenderGUI["RenderGUI()"]
        DoEvents["DoEvents()"]
        Terminate["Terminate()"]
    end
    
    subgraph "Window Management"
        Window["efk::Window"]
        WindowCallbacks["Window Callbacks<br/>(Resized, Focused, Droped)"]
        DPIHandling["DPI Scaling"]
    end
    
    subgraph "ImGui Integration"
        ImGuiContext["ImGui Context"]
        ImGuiPlatforms["Platform Implementations<br/>(OpenGL, DirectX)"]
        ImGuiStyle["Style Management"]
    end
    
    Init --> Window
    InitGUI --> ImGuiContext
    ResetGUI --> ImGuiPlatforms
    RenderGUI --> ImGuiPlatforms
    DoEvents --> WindowCallbacks
    Window --> DPIHandling
    ImGuiContext --> ImGuiStyle
    
    style Init fill:#ffeb3b
    style ImGuiContext fill:#4caf50
    style Window fill:#2196f3
```

Sources: [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:298-378](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:380-428](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:479-504]()

### SWIG Binding System

The SWIG binding system generates comprehensive C++/C# interoperability code, including automatic memory management, exception handling, and callback mechanisms.

```mermaid
graph TB
    subgraph "C# Managed Side"
        CSClass["GUIManager.cs"]
        PInvoke["EffekseerNativePINVOKE.cs"]
        Callbacks["GUIManagerCallback.cs"]
    end
    
    subgraph "SWIG Generated Bridge"
        NativeMethods["Native Method Wrappers"]
        ExceptionHandling["SWIG Exception System"]
        StringMarshaling["String Helper Callbacks"]
        DirectorSystem["SWIG Director Pattern"]
    end
    
    subgraph "C++ Native Side"
        NativeImpl["efk::GUIManager Implementation"]
        CallbackInterface["GUIManagerCallback Interface"]
        NativeTypes["Native Data Types"]
    end
    
    CSClass --> PInvoke
    PInvoke --> NativeMethods
    Callbacks --> DirectorSystem
    NativeMethods --> ExceptionHandling
    NativeMethods --> StringMarshaling
    ExceptionHandling --> NativeImpl
    DirectorSystem --> CallbackInterface
    StringMarshaling --> NativeTypes
    
    style PInvoke fill:#ff9800
    style DirectorSystem fill:#9c27b0
    style ExceptionHandling fill:#f44336
```

Sources: [Dev/Cpp/Viewer/dll_cs.cxx:174-314](), [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:17-127](), [Dev/Cpp/Viewer/dll_cs.cxx:644-720]()

## Graphics Device Integration

The GUI Framework abstracts graphics device operations to support multiple rendering APIs while maintaining consistent ImGui functionality.

| Graphics API | Platform Support | Implementation Files |
|--------------|------------------|---------------------|
| OpenGL | Cross-platform | `imgui_impl_opengl3.cpp` |
| DirectX 11 | Windows | `imgui_impl_dx11.cpp` |
| DirectX 9/12 | Windows | Renderer-specific implementations |
| Metal | macOS | Via LLGI abstraction |
| Vulkan | Cross-platform | Via LLGI abstraction |

The initialization logic selects the appropriate ImGui backend based on the device type:

```mermaid
graph TD
    DeviceInit["InitializeGUI(DeviceType)"]
    CheckType{"Device Type?"}
    OpenGLPath["OpenGL Path"]
    DirectXPath["DirectX 11 Path"]
    
    OpenGLInit["ImGui_ImplGlfw_InitForOpenGL()"]
    OpenGLImplInit["ImGui_ImplOpenGL3_Init()"]
    
    DirectXInit["ImGui_ImplGlfw_InitForVulkan()"]
    DirectXImplInit["ImGui_ImplDX11_Init()"]
    
    CommonSetup["Common ImGui Setup<br/>(StyleColorsDark, ConfigFlags)"]
    
    DeviceInit --> CheckType
    CheckType -->|"DeviceType::OpenGL"| OpenGLPath
    CheckType -->|"DeviceType::DirectX11"| DirectXPath
    
    OpenGLPath --> OpenGLInit
    OpenGLInit --> OpenGLImplInit
    DirectXPath --> DirectXInit
    DirectXInit --> DirectXImplInit
    
    OpenGLImplInit --> CommonSetup
    DirectXImplInit --> CommonSetup
```

Sources: [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:387-428](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:592-658]()

## Event System and Callbacks

The framework implements a comprehensive callback system for handling window events, user interactions, and application lifecycle management.

### Callback Interface Definition

The `GUIManagerCallback` interface defines virtual methods for various events:

```mermaid
graph LR
    subgraph "GUIManagerCallback Interface"
        Resized["Resized(x, y)"]
        Focused["Focused()"]
        Droped["Droped()"]
        Closing["Closing() → bool"]
        Iconify["Iconify(flag)"]
        DpiChanged["DpiChanged(scale)"]
        ClickLink["ClickLink(path) → bool"]
    end
    
    subgraph "SWIG Director Implementation"
        SwigDirector["SwigDirector_GUIManagerCallback"]
        CallbackPointers["Function Pointers<br/>(swig_callbackResized, etc.)"]
        VirtualDispatch["Virtual Method Dispatch"]
    end
    
    subgraph "C# Implementation"
        CSCallback["C# Callback Class"]
        EventHandlers["Event Handler Methods"]
        AppLogic["Application Logic"]
    end
    
    Resized --> SwigDirector
    Focused --> SwigDirector
    Droped --> SwigDirector
    Closing --> SwigDirector
    SwigDirector --> CallbackPointers
    CallbackPointers --> VirtualDispatch
    VirtualDispatch --> CSCallback
    CSCallback --> EventHandlers
    EventHandlers --> AppLogic
```

Sources: [Dev/Cpp/Viewer/dll_cs.cxx:644-720](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:315-366]()

## Widget System and Controls

The framework provides extensive widget functionality through ImGui wrappers that handle UTF-16 string conversion and cross-platform compatibility.

### Core Widget Categories

| Widget Category | Key Functions | Usage Examples |
|-----------------|---------------|-----------------|
| Layout | `Begin()`, `End()`, `BeginChild()`, `Columns()` | Window management, panels |
| Input | `InputText()`, `DragFloat()`, `Checkbox()` | Parameter editing |
| Display | `Text()`, `Image()`, `Button()` | Information display |
| Navigation | `TreeNode()`, `Selectable()`, `TabBar()` | Node trees, selection |
| Styling | `PushStyleColor()`, `PushStyleVar()` | Theme customization |

### String Handling and Localization

The framework implements comprehensive UTF-16 string handling for international character support:

```mermaid
graph LR
    subgraph "C# String Input"
        CSString["C# string (UTF-16)"]
        CSToUTF16["C# → char16_t*"]
    end
    
    subgraph "Native String Processing"
        UTF16Input["char16_t* input"]
        UTF8Convert["utf8str<SIZE> conversion"]
        ImGuiCall["ImGui API call"]
    end
    
    subgraph "String Utilities"
        StringHelper["StringHelper::ConvertUtf16ToUtf8()"]
        EscapeHandling["Percent Escape Processing"]
        BufferManagement["Static Buffer Management"]
    end
    
    CSString --> CSToUTF16
    CSToUTF16 --> UTF16Input
    UTF16Input --> UTF8Convert
    UTF8Convert --> StringHelper
    StringHelper --> EscapeHandling
    EscapeHandling --> BufferManagement
    BufferManagement --> ImGuiCall
```

Sources: [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:148-168](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1067-1125](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1127-1144]()

## Usage Patterns

### Typical C# Application Flow

C# applications using the GUI framework follow a consistent pattern of initialization, event loop, and cleanup:

```mermaid
graph TD
    AppStart["Application Start"]
    InitGUI["Initialize GUIManager"]
    CreateGraphics["Create Graphics Device"]
    SetupCallbacks["Setup Event Callbacks"]
    
    MainLoop{"Main Event Loop"}
    DoEvents["DoEvents()"]
    ResetGUI["ResetGUI()"]
    RenderApp["Render Application UI"]
    RenderGUI["RenderGUI()"]
    Present["Present()"]
    
    Cleanup["Cleanup"]
    Terminate["Terminate()"]
    AppEnd["Application End"]
    
    AppStart --> InitGUI
    InitGUI --> CreateGraphics
    CreateGraphics --> SetupCallbacks
    SetupCallbacks --> MainLoop
    
    MainLoop --> DoEvents
    DoEvents --> ResetGUI
    ResetGUI --> RenderApp
    RenderApp --> RenderGUI
    RenderGUI --> Present
    Present --> MainLoop
    
    MainLoop -->|"Exit Requested"| Cleanup
    Cleanup --> Terminate
    Terminate --> AppEnd
    
    style MainLoop fill:#2196f3
    style RenderApp fill:#4caf50
```

Sources: [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:50-153](), [Dev/Editor/EffekseerCoreGUI/GUI/Viewer.cs:252-292]()

### Custom Component Development

The framework supports custom GUI components through inheritance and composition patterns, as demonstrated by the `NodeTreeView` implementation:

Sources: [Dev/Editor/Effekseer/GUI/Dock/NodeTreeView.cs:9-287](), [Dev/Editor/EffekseerCoreGUI/GUI/Icons.cs:8-73](), [Dev/Editor/EffekseerCoreGUI/Images.cs:19-48]()

---

# Page: Native GUI Manager and ImGui Integration

# Native GUI Manager and ImGui Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Viewer/GUI/NodeFrameTimeline.cpp
- Dev/Cpp/Viewer/GUI/NodeFrameTimeline.h
- Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp
- Dev/Cpp/Viewer/GUI/efk.GUIManager.h
- Dev/Cpp/Viewer/dll_cs.cxx
- Dev/Editor/Effekseer/GUI/Dock/EffectViwer.cs
- Dev/Editor/Effekseer/GUI/Dock/NodeTreeView.cs
- Dev/Editor/EffekseerCoreGUI/GUI/Icons.cs
- Dev/Editor/EffekseerCoreGUI/GUI/Viewer.cs
- Dev/Editor/EffekseerCoreGUI/Images.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs
- Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs
- Dev/viewer.i

</details>



The Native GUI Manager (`efk::GUIManager`) provides a cross-platform wrapper around the ImGui immediate-mode UI library, managing window creation via GLFW and rendering via OpenGL or DirectX 11. It bridges C++ native rendering with the C# editor application through SWIG-generated bindings.

For information about the overall editor architecture, see [Editor Applications](#3). For details on the SWIG interop layer, see [SWIG Interop and Editor-Native Bridge](#4.2).

## Architecture Overview

The GUI system consists of several layers that bridge the C# editor to native ImGui rendering:

```mermaid
graph TB
    CSharpEditor["C# Editor Application<br/>Effekseer.exe"]
    SwigWrapper["SWIG C# Wrapper<br/>GUIManager.cs"]
    PInvoke["P/Invoke Layer<br/>EffekseerNativePINVOKE.cs"]
    GUIManager["efk::GUIManager<br/>C++ Wrapper"]
    ImGuiCore["ImGui Core<br/>Immediate Mode GUI"]
    ImGuiBackend["ImGui Platform Backend"]
    GLFW["GLFW<br/>Window Management"]
    GLBackend["OpenGL Backend<br/>imgui_impl_opengl3"]
    DX11Backend["DirectX 11 Backend<br/>imgui_impl_dx11"]
    Window["efk::Window<br/>GLFW Wrapper"]
    
    CSharpEditor --> SwigWrapper
    SwigWrapper --> PInvoke
    PInvoke --> GUIManager
    GUIManager --> ImGuiCore
    GUIManager --> Window
    ImGuiCore --> ImGuiBackend
    ImGuiBackend --> GLBackend
    ImGuiBackend --> DX11Backend
    Window --> GLFW
    GLBackend --> GLFW
    DX11Backend --> GLFW
```

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1-654](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.h:1-500]()

## Core Components

### GUIManager Class

The `efk::GUIManager` class serves as the primary interface for all GUI operations:

| Component | Type | Purpose |
|-----------|------|---------|
| `window` | `efk::Window*` | GLFW window wrapper for OS-level windowing |
| `deviceType` | `Effekseer::Tool::DeviceType` | OpenGL or DirectX11 rendering backend |
| `callback` | `GUIManagerCallback*` | Event callback handler (Resized, Focused, Droped, etc.) |
| `mainWindow_` | `std::shared_ptr<Effekseer::MainWindow>` | Main window abstraction for DPI scaling |
| `framerateController_` | `FramerateController` | Frame timing and delta time calculation |
| `markdownConfig_` | `ImGui::MarkdownConfig` | Markdown rendering configuration |

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.h:286-580](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:287-293]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant App as C# Application
    participant SWIG as SWIG Wrapper
    participant GM as GUIManager
    participant Win as Window
    participant GLFW as GLFW
    participant ImGui as ImGui

    App->>SWIG: Initialize(mainWindow, deviceType)
    SWIG->>GM: Initialize()
    GM->>Win: new Window()
    GM->>Win: Initialize(mainWindow, deviceType)
    Win->>GLFW: glfwCreateWindow()
    GM->>Win: Setup callbacks (Resized, Focused, etc.)
    
    alt OpenGL
        GM->>GLFW: MakeCurrent()
        GM->>GLFW: Initialize OpenGL extensions
    end
    
    App->>SWIG: InitializeGUI(graphicsDevice)
    SWIG->>GM: InitializeGUI()
    GM->>ImGui: CreateContext()
    GM->>ImGui: Set PlatformLocaleDecimalPoint
    
    alt OpenGL
        GM->>ImGui: ImGui_ImplGlfw_InitForOpenGL()
        GM->>ImGui: ImGui_ImplOpenGL3_Init()
    else DirectX 11
        GM->>ImGui: ImGui_ImplGlfw_InitForVulkan()
        GM->>ImGui: ImGui_ImplDX11_Init()
    end
    
    GM->>ImGui: StyleColorsDark()
    GM->>GM: ResetGUIStyle()
```

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:295-373](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:375-423]()

## ImGui Integration

### Platform Backend Selection

The GUIManager supports two rendering backends, selected at initialization:

**OpenGL Backend:**
- Uses GLSL version 150 (macOS) or 130 (other platforms)
- Initializes via `ImGui_ImplOpenGL3_Init()`
- Renders with `ImGui_ImplOpenGL3_RenderDrawData()`

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:382-395]()

**DirectX 11 Backend (Windows only):**
- Enables `ImGuiConfigFlags_ViewportsEnable` for multi-viewport support
- Initializes via `ImGui_ImplDX11_Init()` with device and context
- Renders with `ImGui_ImplDX11_RenderDrawData()`

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:397-410]()

### Frame Rendering Cycle

```mermaid
graph LR
    DoEvents["DoEvents()<br/>Process window events"] --> ResetGUI
    ResetGUI["ResetGUI()<br/>NewFrame calls"] --> UICode["C# UI Code<br/>Calls ImGui wrappers"]
    UICode --> RenderGUI["RenderGUI()<br/>EndFrame + Render"]
    RenderGUI --> Present["Present()<br/>Swap buffers"]
    Present --> DoEvents
```

The rendering cycle is managed through three key methods:

1. **ResetGUI()** - Prepares ImGui for a new frame:
   - Calls backend-specific `NewFrame()` (OpenGL or DX11)
   - Calls `ImGui_ImplGlfw_NewFrame()`
   - Calls `ImGui::NewFrame()`

2. **RenderGUI(bool isValid)** - Finalizes and renders the frame:
   - Calls `ImGui::EndFrame()`
   - If valid, renders draw data via backend-specific function
   - Handles multi-viewport rendering if enabled
   - Restores OpenGL context if needed

3. **Present()** - Swaps the display buffers via window

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:585-654](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:517-520]()

## Event Handling System

### Callback Interface

The `GUIManagerCallback` abstract class defines events that the C# editor can respond to:

| Callback Method | Purpose | Typical Use |
|----------------|---------|-------------|
| `Resized(int x, int y)` | Window size changed | Update viewport, resize buffers |
| `Focused()` | Window gained focus | Resume rendering, reload resources |
| `Droped()` | File drag-and-drop | Load dropped effect/resource file |
| `Closing()` | Window close requested | Show save dialog, return false to cancel |
| `Iconify(int f)` | Window minimized/restored | Pause rendering when minimized |
| `DpiChanged(float scale)` | Display DPI changed | Rescale UI elements |
| `ClickLink(const char16_t* url)` | Markdown link clicked | Open URL in browser |

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:312-363](), [Dev/viewer.i:111]()

### Window Event Registration

Events are registered during initialization and forwarded from the `Window` object:

```mermaid
graph LR
    GLFWCallbacks["GLFW Callbacks"] --> WindowLambdas["Window Lambdas"]
    WindowLambdas --> GUIManagerLambdas["GUIManager Lambdas<br/>(lines 312-363)"]
    GUIManagerLambdas --> SwigDirector["SWIG Director<br/>GUIManagerCallback"]
    SwigDirector --> CSharpOverride["C# Override Methods"]
```

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:312-363]()

## String Conversion and UTF-16 Support

### UTF-16 to UTF-8 Conversion

Since ImGui uses UTF-8 internally but the Effekseer editor uses UTF-16 (char16_t), the GUIManager provides conversion utilities:

**utf8str Template:**
A stack-allocated converter for short strings:

```cpp
template <size_t SIZE>
struct utf8str
{
    enum { size = SIZE };
    char data[SIZE];
    utf8str(const char16_t* u16str)
    {
        data[0] = 0;
        if (u16str)
        {
            Effekseer::Tool::StringHelper::ConvertUtf16ToUtf8(data, SIZE, u16str);
        }
    }
    operator const char*() const { return data; }
};
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:145-165]()

**Usage Pattern:**
Most wrapper functions convert strings on-the-fly:

```cpp
bool GUIManager::Button(const char16_t* label, float size_x, float size_y)
{
    return ImGui::Button(utf8str<256>(label), ImVec2(size_x, size_y));
}
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1157-1160]()

### Percentage Character Escaping

To prevent format string issues, the `CallWithEscaped` function doubles any `%` characters in text:

```cpp
void CallWithEscaped(const std::function<void(const char*)>& f, const char16_t* text)
{
    bool isPersentFound = false;
    // Check for % in text...
    if (isPersentFound)
    {
        // Create escaped string with %% instead of %
        std::u16string text_;
        for (size_t i = 0;; i++)
        {
            if (text[i] == 0) break;
            if (text[i] == u'%')
                text_ += u"%%";
            else
                text_ += text[i];
        }
        f(utf8str<1024>(text_.c_str()));
    }
    else
    {
        f(utf8str<1024>(text));
    }
}
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1062-1120]()

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:145-165](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1062-1120]()

## ImGui Wrapper Functions

### Function Categories

The GUIManager wraps hundreds of ImGui functions, organized by category:

| Category | Example Functions | Purpose |
|----------|------------------|---------|
| **Window Management** | `Begin()`, `End()`, `BeginChild()`, `EndChild()` | Create and manage windows |
| **Layout** | `SameLine()`, `Spacing()`, `Separator()`, `Indent()` | Control element positioning |
| **Widgets** | `Button()`, `Checkbox()`, `InputText()`, `DragFloat()` | Interactive UI elements |
| **Style** | `PushStyleColor()`, `PushStyleVar()`, `GetStyleVar()` | Customize appearance |
| **Drawing** | `AddRectFilled()`, `BeginDrawList()` | Custom rendering |
| **Tables** | `BeginTable()`, `TableSetupColumn()`, `TableNextRow()` | Tabular layouts |
| **Docking** | `DockSpace()`, `DockBuilderSplitNode()` | Window docking system |

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.h:34-580](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:678-2677]()

### Custom Extensions

The GUIManager adds several custom widgets beyond standard ImGui:

**ToggleButton:**
An animated on/off switch with smooth transitions:

```cpp
bool GUIManager::ToggleButton(const char16_t* label, bool* p_checked)
{
    // Custom rendering with animation
    float t = *p_checked ? 1.0f : 0.0f;
    float ANIM_SPEED = 0.08f;
    if (g.LastActiveId == g.CurrentWindow->GetID(labelU8))
    {
        float t_anim = ImSaturate(g.LastActiveIdTimer / ANIM_SPEED);
        t = *p_checked ? (t_anim) : (1.0f - t_anim);
    }
    // Renders rounded rectangle with sliding circle
}
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1200-1248]()

**ImageButton_ (Custom):**
A modified image button without hover highlighting:

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:44-85]()

**DragFloatN/DragIntN:**
Allows independent min/max values per component:

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:199-274]()

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:44-85](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:199-274](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1200-1248]()

## SWIG Bridge to C#

### Type Mapping

The SWIG interface file defines how C++ types are exposed to C#:

```swig
%feature("director") GUIManagerCallback;

%apply int INOUT[] { int* v }
%apply bool INOUT[] { bool* v }
%apply float INOUT[] { float* v }
%apply bool *INOUT { bool* p_open }
%apply bool *INOUT { bool* p_selected }
```

[Dev/viewer.i:66-75]()

### Director Pattern for Callbacks

The `GUIManagerCallback` uses SWIG directors to allow C# code to override virtual methods:

```mermaid
graph TB
    CSharpCallback["C# GUIManagerCallback Override"] --> SwigDirector["SWIG Director Proxy"]
    SwigDirector --> CppCallback["C++ GUIManagerCallback::Resized()"]
    CppCallback --> GUIManager["GUIManager Lambda"]
    GUIManager --> Window["Window Event"]
```

[Dev/viewer.i:111](), [Dev/Cpp/Viewer/dll_cs.cxx:362-397]()

### P/Invoke Function Declarations

The generated `EffekseerNativePINVOKE.cs` contains all the DllImport declarations:

```csharp
[global::System.Runtime.InteropServices.DllImport("Viewer", EntryPoint="CSharp_...")]
public static extern void GUIManager_Initialize(
    global::System.Runtime.InteropServices.HandleRef jarg1,
    global::System.Runtime.InteropServices.HandleRef jarg2,
    int jarg3);
```

[Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:38-56]()

**Sources:** [Dev/viewer.i:1-181](), [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:1-500](), [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:1-700]()

## DPI Scaling and Style Management

### DPI-Aware Scaling

The GUIManager applies DPI scaling to all UI elements:

```cpp
void GUIManager::ResetGUIStyle()
{
    ImGuiStyle& style = ImGui::GetStyle();
    
    style = ImGuiStyle(); // Reset to defaults
    style.ChildRounding = 3.f;
    style.GrabRounding = 3.f;
    style.WindowRounding = 3.f;
    style.ScrollbarRounding = 3.f;
    style.FrameRounding = 3.f;
    style.WindowTitleAlign = ImVec2(0.5f, 0.5f);
    
    // Apply DPI scaling to all sizes
    style.ScaleAllSizes(mainWindow_->GetDPIScale());
    
    // Convert colors to grayscale
    for (int32_t i = 0; i < ImGuiCol_COUNT; i++)
    {
        auto v = (style.Colors[i].x + style.Colors[i].y + style.Colors[i].z) / 3.0f;
        style.Colors[i].x = v;
        style.Colors[i].y = v;
        style.Colors[i].z = v;
    }
}
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:425-452]()

### DPI Change Handling

When DPI changes (e.g., moving window to different monitor), the style is recalculated:

```cpp
window->DpiChanged = [this](float scale) -> void
{
    this->ResetGUIStyle();
    
    if (this->callback != nullptr)
    {
        this->callback->DpiChanged(scale);
    }
};
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:355-363]()

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:425-452](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:355-363]()

## Image and Texture Handling

### Texture ID Conversion

ImGui uses `ImTextureID` (void pointer) for textures. The GUIManager converts Effekseer's typed texture objects:

```cpp
static ImTextureID ToImTextureID(std::shared_ptr<Effekseer::Tool::Image> image)
{
    if (image != nullptr)
    {
        auto texture = image->GetTexture();
        if (texture != nullptr)
        {
#ifdef _WIN32
            auto t_dx11 = dynamic_cast<EffekseerRendererDX11::Backend::Texture*>(texture.Get());
            if (t_dx11 != nullptr)
            {
                return reinterpret_cast<ImTextureID>(t_dx11->GetSRV());
            }
#endif
            auto t_gl = dynamic_cast<EffekseerRendererGL::Backend::Texture*>(texture.Get());
            if (t_gl != nullptr)
            {
                auto buffer = t_gl->GetBuffer();
                // Set texture filtering
                glBindTexture(GL_TEXTURE_2D, buffer);
                glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
                glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
                return reinterpret_cast<ImTextureID>(static_cast<size_t>(buffer));
            }
        }
    }
    return nullptr;
}
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:167-197]()

### Image Rendering Functions

The wrapper provides functions to display images:

```cpp
void GUIManager::ImageData(std::shared_ptr<Effekseer::Tool::Image> user_texture_id, 
                          float x, float y, 
                          float uv0_x, float uv0_y, 
                          float uv1_x, float uv1_y)
{
    ImGui::Image(ToImTextureID(user_texture_id), ImVec2(x, y), 
                {uv0_x, uv0_y}, {uv1_x, uv1_y});
}
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1162-1165]()

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:167-197](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1162-1176]()

## Platform-Specific Features

### Multi-Viewport Support

On Windows with DirectX 11, multi-viewport (undocked windows) is enabled:

```cpp
#ifdef _WIN32
else if (deviceType == Effekseer::Tool::DeviceType::DirectX11)
{
    io.ConfigFlags |= ImGuiConfigFlags_ViewportsEnable;
    // ... DirectX 11 initialization
}
#endif
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:398-410]()

At the end of each frame, platform windows are updated:

```cpp
{
    ImGuiIO& io = ImGui::GetIO();
    if (io.ConfigFlags & ImGuiConfigFlags_ViewportsEnable)
    {
        ImGui::UpdatePlatformWindows();
        if (isValid)
        {
            ImGui::RenderPlatformWindowsDefault();
        }
    }
}
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:637-648]()

### Clipboard Operations

Cross-platform clipboard access via GLFW:

```cpp
const char16_t* GUIManager::GetClipboardText()
{
    auto ret = glfwGetClipboardString(window->GetGLFWWindows());
    if (ret == nullptr)
    {
        static std::u16string empty;
        return empty.c_str();
    }
    clipboard = Effekseer::Tool::StringHelper::ConvertUtf8ToUtf16(ret);
    return clipboard.c_str();
}

void GUIManager::SetClipboardText(const char16_t* text)
{
    glfwSetClipboardString(window->GetGLFWWindows(), 
        Effekseer::Tool::StringHelper::ConvertUtf16ToUtf8(text).c_str());
}
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:661-676]()

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:398-410](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:637-653](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:661-676]()

## Node Tree UI Components

The GUIManager is extensively used to build the effect node tree UI visible in the editor. The C# code uses the wrapper to create tree nodes with drag-and-drop support:

```csharp
// From NodeTreeView.cs
var flag = swig.TreeNodeFlags.OpenOnArrow | 
           swig.TreeNodeFlags.OpenOnDoubleClick | 
           swig.TreeNodeFlags.DefaultOpen | 
           swig.TreeNodeFlags.SpanFullWidth;

if (Core.SelectedNode == this.Node)
{
    flag = flag | swig.TreeNodeFlags.Selected;
}

var label = icon + " " + Node.Name + id;
IsExpanding = Manager.NativeManager.TreeNodeEx(label, flag);
```

[Dev/Editor/Effekseer/GUI/Dock/NodeTreeView.cs:556-595]()

**Drag-and-Drop Implementation:**

```csharp
// Drag source
if (Manager.NativeManager.BeginDragDropSource())
{
    byte[] idBuf = BitConverter.GetBytes(UniqueID);
    if (Manager.NativeManager.SetDragDropPayload(treeView.treePyloadName, idBuf, idBuf.Length))
    {
    }
    Manager.NativeManager.Text(this.Node.Name);
    Manager.NativeManager.EndDragDropSource();
}

// Drop target
if (Manager.NativeManager.BeginDragDropTarget())
{
    int size = 0;
    if (Manager.NativeManager.AcceptDragDropPayload(treeView.treePyloadName, 
        treeView.treePyload, treeView.treePyload.Length, ref size))
    {
        var sourceID = BitConverter.ToInt32(treeView.treePyload, 0);
        treeView.exchangeEvents.Add(
            Tuple.Create(sourceID, UniqueID, MovingNodeEventType.Insert));
    }
    Manager.NativeManager.EndDragDropTarget();
}
```

[Dev/Editor/Effekseer/GUI/Dock/NodeTreeView.cs:607-709]()

**Sources:** [Dev/Editor/Effekseer/GUI/Dock/NodeTreeView.cs:551-651](), [Dev/Editor/Effekseer/GUI/Dock/NodeTreeView.cs:607-709]()

## Font and Internationalization

### Font Atlas Management

The GUIManager invalidates fonts when needed (e.g., after loading custom fonts):

```cpp
void GUIManager::InvalidateFont()
{
    if (deviceType == Effekseer::Tool::DeviceType::OpenGL)
    {
        ImGui_ImplOpenGL3_DestroyFontsTexture();
    }
#if _WIN32
    else if (deviceType == Effekseer::Tool::DeviceType::DirectX11)
    {
        ImGui_ImplDX11_InvalidateDeviceObjects();
    }
#endif
}
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:567-583]()

### Locale-Aware Decimal Points

ImGui's decimal point character is set based on system locale:

```cpp
ImGui::CreateContext();
ImGui::GetIO().PlatformLocaleDecimalPoint = *localeconv()->decimal_point;
```

[Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:377-378]()

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:567-583](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:377-378]()

## Cleanup and Termination

The termination sequence ensures proper resource cleanup:

```mermaid
sequenceDiagram
    participant App as C# Application
    participant GM as GUIManager
    participant ImGui as ImGui
    participant ImPlot as ImPlot
    participant Window as Window

    App->>GM: Terminate()
    GM->>ImPlot: DestroyContext()
    
    alt OpenGL
        GM->>ImGui: ImGui_ImplOpenGL3_Shutdown()
    else DirectX 11
        GM->>ImGui: ImGui_ImplDX11_Shutdown()
    end
    
    GM->>ImGui: ImGui_ImplGlfw_Shutdown()
    GM->>ImGui: DestroyContext()
    GM->>Window: MakeNone()
    GM->>Window: Terminate()
    GM->>Window: delete window
```

**Sources:** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:474-499]()

---

# Page: SWIG Interop and Editor-Native Bridge

# SWIG Interop and Editor-Native Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- Dev/CMakeLists.txt
- Dev/Cpp/3rdParty/flatbuffers/include/flatbuffers/stl_emulation.h
- Dev/Cpp/EditorCommon/GUI/MainWindow.cpp
- Dev/Cpp/Viewer/DynamicLinkLibrary.h
- Dev/Cpp/Viewer/GUI/NodeFrameTimeline.cpp
- Dev/Cpp/Viewer/GUI/NodeFrameTimeline.h
- Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp
- Dev/Cpp/Viewer/GUI/efk.GUIManager.h
- Dev/Cpp/Viewer/dll_cs.cxx
- Dev/Editor/Effekseer/GUI/Dock/EffectViwer.cs
- Dev/Editor/Effekseer/GUI/Dock/NodeTreeView.cs
- Dev/Editor/EffekseerCore/Core.cs
- Dev/Editor/EffekseerCore/packages.config
- Dev/Editor/EffekseerCoreGUI/GUI/Icons.cs
- Dev/Editor/EffekseerCoreGUI/GUI/Viewer.cs
- Dev/Editor/EffekseerCoreGUI/Images.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs
- Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs
- Dev/build.Linux.sh
- Dev/clean.sh
- Dev/viewer.i
- Docker/Ubuntu/Dockerfile
- LICENSE_TOOL
- README.md
- Tool/EffekseerLauncher/build_windows.bat
- build.py
- docs/Development/HowToBuild.md
- release_tool.py

</details>



This page documents the SWIG-based interoperability layer that bridges the C# editor application with the C++ native rendering and GUI subsystems. This bridge enables the editor to control the viewer window, render effects in real-time, and handle user input events. For information about the native GUI implementation, see [Native GUI Manager and ImGui Integration](#4.1). For details on the C# editor architecture, see [Main Editor Architecture](#3.1).

## Purpose and Scope

The SWIG interop layer provides:
- **Bidirectional communication** between C# editor and C++ viewer
- **Type marshaling** for primitive types, strings (UTF-8/UTF-16), and complex objects
- **Callback mechanisms** using SWIG directors for C++-to-C# event notifications
- **Exception handling** across language boundaries
- **Memory management** bridging managed and unmanaged code lifetimes

## Architecture Overview

### Three-Layer Bridge Architecture

```mermaid
graph TB
    subgraph "C# Managed Layer"
        CSharpApp["C# Editor Application<br/>(Effekseer.exe)"]
        ViewerCS["Viewer.cs<br/>High-level C# API"]
        GUIManagerCS["GUIManager.cs<br/>SWIG-generated wrapper"]
        Callbacks["GUIManagerCallback<br/>C# implementation"]
    end
    
    subgraph "P/Invoke Interop Layer"
        PINVOKE["EffekseerNativePINVOKE.cs<br/>DllImport declarations"]
        ExceptionHelper["SWIGExceptionHelper<br/>Exception marshaling"]
        StringHelper["SWIGStringHelper<br/>String marshaling"]
    end
    
    subgraph "C++ Native Layer"
        SwigWrapper["dll_cs.cxx<br/>SWIG-generated C++ stubs"]
        GUIManagerCPP["efk::GUIManager<br/>Native implementation"]
        DirectorBase["Swig::Director<br/>Callback routing"]
        ImGui["ImGui + GLFW<br/>Native UI"]
    end
    
    CSharpApp --> ViewerCS
    ViewerCS --> GUIManagerCS
    GUIManagerCS --> PINVOKE
    PINVOKE --> SwigWrapper
    SwigWrapper --> GUIManagerCPP
    GUIManagerCPP --> ImGui
    
    Callbacks -.callbacks.-> DirectorBase
    DirectorBase -.callbacks.-> GUIManagerCPP
    
    PINVOKE --> ExceptionHelper
    PINVOKE --> StringHelper
    ExceptionHelper --> SwigWrapper
    StringHelper --> SwigWrapper
```

**Sources**: 
- [Dev/viewer.i:1-160]()
- [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:1-200]()
- [Dev/Cpp/Viewer/dll_cs.cxx:1-500]()

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant App as C# Editor Application
    participant Viewer as Viewer.cs
    participant GUIManager as GUIManager.cs<br/>(SWIG wrapper)
    participant PINVOKE as EffekseerNativePINVOKE
    participant Native as Native GUIManager<br/>(C++)
    participant Window as GLFW Window
    
    App->>Viewer: Initialize(deviceType)
    Viewer->>GUIManager: new GUIManager()
    GUIManager->>PINVOKE: new_GUIManager()
    PINVOKE->>Native: Create instance
    Native-->>PINVOKE: Handle (IntPtr)
    
    App->>Viewer: SetCallback(callback)
    Viewer->>GUIManager: SetCallback(callback)
    GUIManager->>PINVOKE: GUIManager_SetCallback
    PINVOKE->>Native: Store director pointer
    
    Note over Window,Native: User drags file into window
    Window->>Native: GLFW drop callback
    Native->>Native: window->Droped lambda
    Native->>PINVOKE: Director callback
    PINVOKE->>GUIManager: Invoke C# callback
    GUIManager->>Viewer: Droped() override
    Viewer->>App: File dropped event
```

**Sources**:
- [Dev/Editor/EffekseerCoreGUI/GUI/Viewer.cs:12-293]()
- [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:287-373]()
- [Dev/Cpp/Viewer/dll_cs.cxx:362-397]()

## SWIG Interface Definition

The SWIG interface file defines the contract between C# and C++.

### Interface File Structure

The primary SWIG interface is defined in [Dev/viewer.i:1-160](). Key sections:

```
%module(directors="1") EffekseerNative
```
- Enables director support for callbacks

```
%include "wchar.i"
%include "stdint.i"
%include "char16.i"
%include "u16string.i"
```
- Includes type mappings for wide strings and standard integers

```
%feature("director") GUIManagerCallback;
%feature("director") IOCallback;
%feature("director") EffectRendererCallback;
```
- Marks classes that need C++-to-C# callbacks

```
%shared_ptr(Effekseer::MainWindow);
%shared_ptr(Effekseer::Tool::Image);
```
- Defines shared pointer handling for specific types

**Typemap Examples** from [Dev/viewer.i:66-97]():

| C++ Type | C# Direction | Purpose |
|----------|--------------|---------|
| `int* v` | `INOUT[]` | Array modification (e.g., color values) |
| `bool* p_open` | `INOUT` | Single value modification (e.g., window open state) |
| `float* keys` | `INOUT[]` | F-Curve keyframe data |
| `const double* xValues` | `INPUT[]` | Read-only plot data |

**Sources**:
- [Dev/viewer.i:1-160]()

## Generated Code Structure

### C# P/Invoke Layer (EffekseerNativePINVOKE)

The P/Invoke layer provides direct DllImport declarations to the native DLL.

**Exception Registration** [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:17-125]():

```
static SWIGExceptionHelper swigExceptionHelper = new SWIGExceptionHelper();
```

The exception helper registers callbacks during static initialization:
- `SWIGRegisterExceptionCallbacks_EffekseerNative` - registers 11 exception types
- `SWIGRegisterExceptionCallbacksArgument_EffekseerNative` - registers argument exceptions

When a C++ exception occurs, the native code invokes these callbacks to throw appropriate C# exceptions.

**String Marshaling** [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:174-192]():

```
[DllImport("Viewer", EntryPoint="SWIGRegisterStringCallback_EffekseerNative")]
public static extern void SWIGRegisterStringCallback_EffekseerNative(SWIGStringDelegate);
```

Handles:
- UTF-8 strings via `SWIGStringHelper`
- UTF-16 wide strings via `SWIGStringWithLengthHelper`
- Platform differences (wchar_t size varies: 2 bytes on Windows, 4 bytes on Linux/Mac)

**Sources**:
- [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:1-250]()
- [Dev/Cpp/Viewer/dll_cs.cxx:178-333]()

### C++ SWIG Wrapper Layer

The C++ wrapper handles marshaling and director dispatch.

**Exception Handling Tables** [Dev/Cpp/Viewer/dll_cs.cxx:213-231]():

```cpp
static SWIG_CSharpException_t SWIG_csharp_exceptions[] = {
  { SWIG_CSharpApplicationException, NULL },
  { SWIG_CSharpArithmeticException, NULL },
  // ... 11 exception types
};
```

**String Callback Registration** [Dev/Cpp/Viewer/dll_cs.cxx:292-319]():

The native code registers functions to create managed strings:
- `SWIG_csharp_string_callback` - for UTF-8
- `SWIG_csharp_wstring_with_length_callback` - for UTF-16

**Director Base Class** [Dev/Cpp/Viewer/dll_cs.cxx:362-397]():

```cpp
namespace Swig {
  class Director { };
  
  class DirectorException : public std::exception {
    std::string swig_msg;
  };
  
  class DirectorPureVirtualException : public DirectorException {
    // Thrown when C# doesn't override required virtual method
  };
}
```

**Sources**:
- [Dev/Cpp/Viewer/dll_cs.cxx:1-500]()

### C# Wrapper Classes

**GUIManager Wrapper** [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:13-60]():

Each wrapped C++ class follows this pattern:

```
public class GUIManager : global::System.IDisposable {
  private global::System.Runtime.InteropServices.HandleRef swigCPtr;
  protected bool swigCMemOwn;
  
  internal GUIManager(global::System.IntPtr cPtr, bool cMemoryOwn) {
    swigCMemOwn = cMemoryOwn;
    swigCPtr = new HandleRef(this, cPtr);
  }
  
  ~GUIManager() { Dispose(false); }
  public void Dispose() { Dispose(true); GC.SuppressFinalize(this); }
}
```

Each method wraps a P/Invoke call:

```
public bool Initialize(MainWindow mainWindow, DeviceType deviceType) {
  bool ret = EffekseerNativePINVOKE.GUIManager_Initialize(
    swigCPtr, MainWindow.getCPtr(mainWindow), (int)deviceType);
  return ret;
}
```

**Sources**:
- [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:1-250]()

## Type Marshaling

### String Type Conversions

**UTF-16 String Marshaling** (char16_t ↔ C# string):

The SWIG interface uses custom typemaps [Dev/viewer.i:33-36]():
- `%include "char16.i"` - handles char16_t pointers
- `%include "u16string.i"` - handles std::u16string

**Native Implementation** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:145-165]():

```cpp
template <size_t SIZE>
struct utf8str {
  char data[SIZE];
  utf8str(const char16_t* u16str) {
    data[0] = 0;
    if (u16str) {
      Effekseer::Tool::StringHelper::ConvertUtf16ToUtf8(data, SIZE, u16str);
    }
  }
  operator const char*() const { return data; }
};
```

This helper converts UTF-16 strings to UTF-8 for ImGui, which expects UTF-8.

**C# to Native** [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:76-77]():

```
public void SetTitle(string title) {
  EffekseerNativePINVOKE.GUIManager_SetTitle(swigCPtr, title);
}
```

The string is marshaled as `[MarshalAs(UnmanagedType.LPWStr)]` by default.

**Sources**:
- [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:145-165]()
- [Dev/viewer.i:33-36]()

### Pointer and Array Marshaling

**INOUT Arrays** [Dev/viewer.i:66-97]():

For arrays that need modification:
```
%apply float INOUT[] { float* col }
```

Generates C# signatures like:
```
public bool ColorEdit3(string label, float[] col)
```

**INOUT Pointers** for single values:
```
%apply bool *INOUT { bool* p_open }
```

Generates:
```
public bool Begin(string name, ref bool p_open)
```

**Memory Ownership**:
- `swigCMemOwn` flag indicates if C# owns the native memory
- Finalizer calls native destructor only if owned
- Shared pointers use reference counting

**Sources**:
- [Dev/viewer.i:66-110]()
- [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:14-58]()

## Callback Mechanisms (Directors)

Directors enable C++ code to call back into C# virtual methods.

### Director Pattern Implementation

```mermaid
graph LR
    subgraph "C# Layer"
        CSharpCallback["GUIManagerCallback<br/>(C# class with overrides)"]
    end
    
    subgraph "SWIG Director Layer"
        DirectorProxy["SwigDirector_GUIManagerCallback<br/>(C++ proxy class)"]
        Delegates["C# delegates<br/>(function pointers)"]
    end
    
    subgraph "Native Layer"
        NativeCode["GUIManager<br/>(stores callback pointer)"]
        EventSource["GLFW/ImGui<br/>(event source)"]
    end
    
    CSharpCallback -->|"registers"| DirectorProxy
    DirectorProxy -->|"stores"| Delegates
    NativeCode -->|"calls virtual"| DirectorProxy
    DirectorProxy -->|"invokes"| Delegates
    Delegates -->|"calls back"| CSharpCallback
    EventSource -->|"triggers"| NativeCode
```

**Sources**:
- [Dev/Cpp/Viewer/dll_cs.cxx:362-397]()

### GUIManagerCallback Interface

**C++ Callback Interface** [Dev/Cpp/Viewer/GUI/efk.GUIManager.h:650-670]():

```cpp
class GUIManagerCallback {
public:
  virtual void Resized(int x, int y) {}
  virtual void Focused() {}
  virtual void SetPath(const char16_t* path) {}
  virtual void Droped() {}
  virtual bool Closing() { return true; }
  virtual void Iconify(int i) {}
  virtual void DpiChanged(float scale) {}
};
```

**Callback Registration** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:312-363]():

```cpp
window->Resized = [this](int x, int y) -> void {
  if (this->callback != nullptr) {
    this->callback->Resized(x, y);
  }
};

window->Droped = [this](const char* path) -> void {
  if (this->callback != nullptr) {
    this->callback->SetPath(
      Effekseer::Tool::StringHelper::ConvertUtf8ToUtf16(path).c_str());
    this->callback->Droped();
  }
};
```

**C# Implementation** [Dev/Editor/EffekseerCoreGUI/GUI/Viewer.cs:12-13]():

```
public class Viewer : EffectRendererCallback {
  // Viewer inherits from callback base and overrides methods
}
```

**Sources**:
- [Dev/Cpp/Viewer/GUI/efk.GUIManager.h:650-670]()
- [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:312-363]()
- [Dev/Editor/EffekseerCoreGUI/GUI/Viewer.cs:12-76]()

### Drag-and-Drop Event Flow

Example of a complete callback flow:

```mermaid
sequenceDiagram
    participant GLFW as GLFW Window
    participant Lambda as C++ Lambda Callback
    participant Callback as callback->Droped()
    participant Director as SWIG Director Proxy
    participant Delegate as C# Delegate
    participant Override as C# Override Method
    participant Editor as Editor Application
    
    Note over GLFW: User drops file
    GLFW->>Lambda: glfwSetDropCallback()
    Lambda->>Lambda: Convert UTF-8 to UTF-16
    Lambda->>Callback: callback->SetPath(path16)
    Lambda->>Callback: callback->Droped()
    Callback->>Director: Virtual call dispatch
    Director->>Delegate: Invoke function pointer
    Delegate->>Override: Droped() override
    Override->>Editor: Load dropped file
```

**Implementation** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:328-335]():

```cpp
window->Droped = [this](const char* path) -> void {
  if (this->callback != nullptr) {
    this->callback->SetPath(
      Effekseer::Tool::StringHelper::ConvertUtf8ToUtf16(path).c_str());
    this->callback->Droped();
  }
};
```

**Sources**:
- [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:328-335]()

## Exception Handling Across Boundaries

### Exception Flow

```mermaid
graph TB
    CppCode["C++ Native Code<br/>Throws std::exception"]
    -->CatchBlock["SWIG Wrapper<br/>try/catch block"]
    
    CatchBlock-->ExceptionMapper["Exception Mapper<br/>Maps to C# exception type"]
    
    ExceptionMapper-->PendingException["SWIGPendingException<br/>Thread-local storage"]
    
    PendingException-->PInvokeReturn["P/Invoke Returns<br/>Check pending exception"]
    
    PInvokeReturn-->ThrowManaged["Throw C# Exception<br/>In managed code"]
    
    ThrowManaged-->CSharpHandler["C# Exception Handler<br/>try/catch in C# code"]
```

**Exception Registration** [Dev/Cpp/Viewer/dll_cs.cxx:253-276]():

```cpp
SWIGEXPORT void SWIGSTDCALL SWIGRegisterExceptionCallbacks_EffekseerNative(
  SWIG_CSharpExceptionCallback_t applicationCallback,
  SWIG_CSharpExceptionCallback_t arithmeticCallback,
  // ... other exception callbacks
) {
  SWIG_csharp_exceptions[SWIG_CSharpApplicationException].callback = applicationCallback;
  SWIG_csharp_exceptions[SWIG_CSharpArithmeticException].callback = arithmeticCallback;
  // ... store other callbacks
}
```

**Setting Pending Exception** [Dev/Cpp/Viewer/dll_cs.cxx:233-239]():

```cpp
static void SWIGUNUSED SWIG_CSharpSetPendingException(
  SWIG_CSharpExceptionCodes code, const char *msg) {
  SWIG_CSharpExceptionCallback_t callback = 
    SWIG_csharp_exceptions[code].callback;
  callback(msg);
}
```

**C# Exception Retrieval** [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:129-171]():

```
public static bool Pending {
  get {
    bool pending = false;
    if (numExceptionsPending > 0)
      if (pendingException != null)
        pending = true;
    return pending;
  }
}
```

After each P/Invoke call, SWIG checks for pending exceptions and throws them.

**Sources**:
- [Dev/Cpp/Viewer/dll_cs.cxx:233-276]()
- [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:129-171]()

## Memory Management

### Ownership Models

**C++ Owned Objects** [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:14-58]():

```
private HandleRef swigCPtr;
protected bool swigCMemOwn;

protected virtual void Dispose(bool disposing) {
  lock(this) {
    if (swigCPtr.Handle != IntPtr.Zero) {
      if (swigCMemOwn) {
        swigCMemOwn = false;
        EffekseerNativePINVOKE.delete_GUIManager(swigCPtr);
      }
      swigCPtr = new HandleRef(null, IntPtr.Zero);
    }
  }
}
```

- `swigCMemOwn == true`: C# owns the object, destructor is called
- `swigCMemOwn == false`: C++ owns the object, no destruction from C#

**Shared Pointer Objects** [Dev/viewer.i:115-129]():

```
%shared_ptr(Effekseer::Tool::Image);
%shared_ptr(Effekseer::Tool::EffectRecorder);
// ... other shared_ptr types
```

SWIG generates reference counting wrappers that call `AddRef()`/`Release()` on the C++ shared_ptr.

**Director Lifetime**:
- Director objects are allocated by C# and stored in native code
- Native code holds raw pointers to directors
- Directors must outlive all native callbacks
- SWIG ensures directors are kept alive via `GC.KeepAlive()`

**Sources**:
- [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:14-58]()
- [Dev/viewer.i:115-129]()

## Build Integration

### SWIG Code Generation

The SWIG interface file [Dev/viewer.i:1-160]() is processed by SWIG to generate:

1. **C++ wrapper**: `Dev/Cpp/Viewer/dll_cs.cxx`
2. **C# P/Invoke layer**: `Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs`
3. **C# wrapper classes**: `Dev/Editor/EffekseerCoreGUI/swig/*.cs` (one per C++ class)

**CMake Integration** (inferred from build structure):

The build process:
1. Runs SWIG on `viewer.i` to generate C++ and C# code
2. Compiles C++ code into `Viewer.dll` (Windows) or `libViewer.so` (Linux)
3. C# editor references the generated C# files
4. At runtime, P/Invoke loads the native library

**DllImport Target** [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:38-56]():

```
[DllImport("Viewer", EntryPoint="SWIGRegisterExceptionCallbacks_EffekseerNative")]
```

The library name "Viewer" resolves to:
- `Viewer.dll` on Windows
- `libViewer.so` on Linux
- `Viewer.dylib` on macOS

**Sources**:
- [Dev/viewer.i:1-160]()
- [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:38-56]()
- [build.py:130-177]()

## Common Interop Patterns

### Method Call Pattern

**C# to C++** [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:88-91]():

```
public void SetSize(int width, int height) {
  EffekseerNativePINVOKE.GUIManager_SetSize(swigCPtr, width, height);
}
```

1. C# wrapper method receives call
2. Forwards to P/Invoke with native handle (`swigCPtr`)
3. P/Invoke marshals arguments
4. Native function extracts C++ object from handle
5. Calls actual C++ method

### Event Callback Pattern

**C++ to C#** (Drag-and-Drop example):

1. GLFW triggers drop event
2. Lambda callback stored in `window->Droped`
3. Lambda converts UTF-8 path to UTF-16
4. Calls `callback->SetPath()` and `callback->Droped()`
5. SWIG director routes to C# delegate
6. C# override method executes
7. Editor application processes dropped file

### Image/Texture Passing

**Texture Handle Conversion** [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:167-197]():

```cpp
static ImTextureID ToImTextureID(std::shared_ptr<Effekseer::Tool::Image> image) {
  if (image != nullptr) {
    auto texture = image->GetTexture();
    if (texture != nullptr) {
      #ifdef _WIN32
      auto t_dx11 = dynamic_cast<EffekseerRendererDX11::Backend::Texture*>(texture.Get());
      if (t_dx11 != nullptr) {
        return reinterpret_cast<ImTextureID>(t_dx11->GetSRV());
      }
      #endif
      auto t_gl = dynamic_cast<EffekseerRendererGL::Backend::Texture*>(texture.Get());
      if (t_gl != nullptr) {
        return reinterpret_cast<ImTextureID>(static_cast<size_t>(t_gl->GetBuffer()));
      }
    }
  }
  return nullptr;
}
```

Images are passed as `shared_ptr<Image>` across the boundary, and the native handle is extracted for rendering.

**Sources**:
- [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:167-197]()

## Summary

The SWIG interop layer provides a comprehensive bridge between C# and C++:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **SWIG Interface** | Defines bindings | `Dev/viewer.i` |
| **C++ Wrapper** | Marshals calls, handles directors | `Dev/Cpp/Viewer/dll_cs.cxx` |
| **P/Invoke Layer** | DllImport declarations | `EffekseerNativePINVOKE.cs` |
| **C# Wrappers** | High-level C# API | `GUIManager.cs`, etc. |
| **Directors** | C++ → C# callbacks | Director proxy classes |
| **Exception Handling** | Cross-boundary errors | Exception registration |
| **String Marshaling** | UTF-8/UTF-16 conversion | String helpers |
| **Memory Management** | Ownership tracking | `swigCMemOwn`, shared_ptr |

This architecture enables seamless integration between the managed editor application and the high-performance native rendering engine while maintaining type safety and proper resource management.

**Sources**:
- [Dev/viewer.i:1-160]()
- [Dev/Cpp/Viewer/dll_cs.cxx:1-600]()
- [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:1-250]()
- [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:1-100]()
- [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:287-373]()

---

# Page: Recording and Screenshot System

# Recording and Screenshot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Viewer/EffekseerTool/EffekseerTool.Base.h
- Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.cpp
- Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.h
- Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.cpp
- Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.h
- Dev/Cpp/Viewer/Graphics/efk.Graphics.h
- Dev/Editor/Effekseer/GUI/Dock/Recorder.cs

</details>



## Purpose and Scope

The Recording and Screenshot System provides functionality for capturing rendered effect frames and exporting them as images, sprite sheets, animated GIFs, or video files. This system enables users to generate production-ready assets from effects designed in the editor.

This page covers the recording pipeline from UI configuration through texture capture to file export. For information about the preview rendering that generates frames to be recorded, see [EffectRenderer](#4.1). For the C# editor UI framework, see [Native GUI Manager and ImGui Integration](#4.1).

## System Architecture

The recording system operates across three layers: a C# configuration UI, a native recording controller, and graphics backend texture capture implementations.

```mermaid
graph TB
    subgraph "C# Editor Layer"
        RecorderDock["Recorder (DockPanel)<br/>GUI/Dock/Recorder.cs"]
        RecordingData["Core.Recording<br/>Configuration Data"]
    end
    
    subgraph "SWIG Bridge"
        EffectRecorderProxy["swig.EffectRecorder<br/>P/Invoke Wrapper"]
        RecordingParameter["swig.RecordingParameter<br/>Parameter Struct"]
    end
    
    subgraph "Native Recording Layer"
        EffectRecorderNative["EffectRecorder (C++)<br/>Recording Controller"]
        ViewerInterface["Viewer Methods<br/>RecordSpriteSheet()<br/>RecordSprite()<br/>RecordAsGifAnimation()<br/>RecordAsAVI()<br/>RecordAsH264()"]
    end
    
    subgraph "Graphics Abstraction"
        GraphicsInterface["Graphics<br/>Abstract Interface"]
        SaveTextureMethod["SaveTexture()<br/>Texture → Pixels"]
        GraphicsDX11["GraphicsDX11<br/>DirectX 11 Impl"]
        GraphicsGL["GraphicsGL<br/>OpenGL Impl"]
    end
    
    subgraph "Output"
        Files["Files<br/>.png, .gif, .avi, .mp4"]
    end
    
    RecorderDock --> RecordingData
    RecorderDock --> EffectRecorderProxy
    RecordingData --> RecordingParameter
    RecordingParameter --> ViewerInterface
    EffectRecorderProxy --> EffectRecorderNative
    ViewerInterface --> EffectRecorderNative
    
    EffectRecorderNative --> GraphicsInterface
    GraphicsInterface --> SaveTextureMethod
    SaveTextureMethod --> GraphicsDX11
    SaveTextureMethod --> GraphicsGL
    
    GraphicsDX11 --> Files
    GraphicsGL --> Files
```

**Sources:** 
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:9-553]()
- [Dev/Cpp/Viewer/Graphics/efk.Graphics.h:24-72]()

## Recording Configuration

### Recording Parameters

The `Recorder` dock panel exposes configuration parameters stored in `Core.Recording`:

| Parameter | Type | Purpose |
|-----------|------|---------|
| RecordingWidth | int | Output width in pixels |
| RecordingHeight | int | Output height in pixels |
| RecordingStartingFrame | int | First frame to capture |
| RecordingEndingFrame | int | Last frame to capture |
| RecordingFrequency | int | Capture every N frames |
| RecordingScale | int | Resolution multiplier |
| RecordingHorizontalCount | int | Sprite sheet columns |
| RecordingExporter | enum | Export format type |
| RecordingTransparentMethod | enum | Transparency handling |
| RecordingStorageTarget | enum | Global/Local storage |

The UI validates that `RecordingEndingFrame - RecordingStartingFrame >= 0` before initiating recording [379-386]().

**Sources:**
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:96-109]()

### Export Format Types

The system supports five export formats, defined in the `selectedExportTypes` array:

```mermaid
graph LR
    Formats["Export Formats"]
    
    Formats --> SingleImage["0: Single Image<br/>Sprite Sheet"]
    Formats --> MultiImage["1: Multiple Images<br/>Image Sequence"]
    Formats --> GIF["2: GIF Animation<br/>Animated Loop"]
    Formats --> AVI["3: AVI Video<br/>Uncompressed"]
    Formats --> H264["4: H.264 Video<br/>MP4 (Windows Only)"]
    
    SingleImage --> RecordSpriteSheet["RecordSpriteSheet()"]
    MultiImage --> RecordSprite["RecordSprite()"]
    GIF --> RecordAsGifAnimation["RecordAsGifAnimation()"]
    AVI --> RecordAsAVI["RecordAsAVI()"]
    H264 --> RecordAsH264["RecordAsH264()"]
```

H.264 export is only available on Windows platforms, detected via `System.OperatingSystem.Platform` checks [49-56]().

**Sources:**
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:44-56]()
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:393-414]()

### Transparency Methods

Four transparency handling modes control how alpha channels are processed:

| Index | Method | Description |
|-------|--------|-------------|
| 0 | None | No transparency processing |
| 1 | UseOriginalImage | Preserve effect's alpha channel |
| 2 | GenerateAlpha | Calculate transparency from render |
| 3 | GenerateAlpha2 | Alternative alpha generation |

These are mapped to `swig.TransparenceType` when passed to native code [450]().

**Sources:**
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:58-61]()

## Recording Workflow

### Initiation Sequence

```mermaid
sequenceDiagram
    participant User
    participant RecorderUI as "Recorder UI"
    participant FileDialog as "FileDialog"
    participant Viewer
    participant EffectRecorder as "EffectRecorder (Native)"
    participant Graphics as "Graphics Backend"
    
    User->>RecorderUI: Click Record button
    RecorderUI->>RecorderUI: Validate frame range
    RecorderUI->>FileDialog: SaveDialog(filter)
    FileDialog-->>RecorderUI: filename
    RecorderUI->>Viewer: LoadEffectFunc()
    Note over RecorderUI: Set working directory to StartDirectory
    RecorderUI->>RecorderUI: Create RecordingParameter
    RecorderUI->>Viewer: RecordSprite/Sheet/Gif/AVI/H264()
    Viewer->>EffectRecorder: Initialize recording
    EffectRecorder-->>RecorderUI: EffectRecorder instance
    RecorderUI->>RecorderUI: OpenPopup("RecorderProgress")
    
    loop Until completed
        RecorderUI->>EffectRecorder: Step(4)
        EffectRecorder->>Graphics: SaveTexture()
        Graphics-->>EffectRecorder: Pixel data
        EffectRecorder->>EffectRecorder: Process & encode frame
        RecorderUI->>EffectRecorder: GetProgress()
        EffectRecorder-->>RecorderUI: Progress (0.0-1.0)
        RecorderUI->>User: Update progress bar
    end
    
    RecorderUI->>EffectRecorder: End()
    RecorderUI->>EffectRecorder: Dispose()
    RecorderUI->>RecorderUI: CloseCurrentPopup()
```

**Sources:**
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:377-500]()
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:508-552]()

### Progress Tracking

The progress dialog updates during recording via the `UpdateProgressDialog` method:

1. `effectRecorder.Step(4)` advances recording by up to 4 frames [516]()
2. `effectRecorder.GetProgress()` returns completion ratio [529]()
3. `effectRecorder.IsCompleted()` checks if recording finished [519]()
4. User can abort via button, triggering `End()` and `Dispose()` [544-546]()

**Sources:**
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:507-552]()

## Texture Capture Implementation

### Graphics Interface

The abstract `Graphics` class defines the texture capture contract:

```cpp
virtual void SaveTexture(Effekseer::Backend::TextureRef texture, 
                        std::vector<Effekseer::Color>& pixels) = 0;
```

This method reads GPU texture data into a CPU-side pixel buffer. The `Effekseer::Color` structure represents RGBA pixels.

**Sources:**
- [Dev/Cpp/Viewer/Graphics/efk.Graphics.h:44]()

### DirectX 11 Implementation

The DirectX 11 implementation follows this sequence:

```mermaid
graph TB
    SaveTexture["GraphicsDX11::SaveTexture()"]
    CreateStaging["Create Staging Texture<br/>D3D11_USAGE_STAGING<br/>D3D11_CPU_ACCESS_READ|WRITE"]
    CopyResource["context->CopyResource()<br/>GPU → Staging"]
    MapTexture["context->Map()<br/>Lock CPU access"]
    CopyPixels["memcpy() per row<br/>Account for RowPitch"]
    UnmapTexture["context->Unmap()<br/>Release lock"]
    ReleaseStaging["ES_SAFE_RELEASE(texture_)"]
    
    SaveTexture --> CreateStaging
    CreateStaging --> CopyResource
    CopyResource --> MapTexture
    MapTexture --> CopyPixels
    CopyPixels --> UnmapTexture
    UnmapTexture --> ReleaseStaging
```

Key implementation details:

1. **Staging texture creation** [290-312](): Creates a texture with `D3D11_USAGE_STAGING` and `D3D11_CPU_ACCESS_READ | D3D11_CPU_ACCESS_WRITE`, required for CPU access
2. **CopyResource** [314](): Copies from the source texture (likely a render target) to the staging texture
3. **Map/Unmap** [318, 331](): Locks the texture for CPU access, providing a `D3D11_MAPPED_SUBRESOURCE` with pointer and pitch
4. **Row-by-row copy** [324-329](): Accounts for `RowPitch` (row stride) which may differ from width × pixel size due to alignment

```cpp
for (UINT h = 0; h < recordingTextureDesc.Height; h++)
{
    auto dst_ = &(pixels[h * recordingTextureDesc.Width]);
    auto src_ = &(((uint8_t*)mr.pData)[h * mr.RowPitch]);
    memcpy(dst_, src_, recordingTextureDesc.Width * sizeof(Effekseer::Color));
}
```

**Sources:**
- [Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.cpp:284-334]()

### OpenGL Implementation

The OpenGL implementation uses `glGetTexImage`:

```mermaid
graph TB
    SaveTextureGL["SaveTextureGL() Helper"]
    BindTexture["glBindTexture(GL_TEXTURE_2D)"]
    SetPixelStore["glPixelStorei(GL_UNPACK_ALIGNMENT, 1)"]
    GetTexImage["glGetTexImage()<br/>GL_RGBA, GL_UNSIGNED_BYTE"]
    FlipVertical["Flip Y-axis<br/>OpenGL → Standard orientation"]
    UnbindTexture["glBindTexture(0)"]
    
    SaveTextureGL --> BindTexture
    BindTexture --> SetPixelStore
    SetPixelStore --> GetTexImage
    GetTexImage --> FlipVertical
    FlipVertical --> UnbindTexture
```

The implementation includes Y-axis flipping [30-36]() because OpenGL's texture origin is bottom-left while image formats typically use top-left:

```cpp
for (auto y = 0; y < height; y++)
{
    for (auto x = 0; x < width; x++)
    {
        dst[x + y * width] = src[x + (height - y - 1) * width];
    }
}
```

The `GraphicsGL::SaveTexture` method wraps the helper [236-241]():

```cpp
void GraphicsGL::SaveTexture(Effekseer::Backend::TextureRef texture, 
                             std::vector<Effekseer::Color>& pixels)
{
    auto t = texture.DownCast<EffekseerRendererGL::Backend::Texture>();
    pixels.resize(t->GetParameter().Size[0] * t->GetParameter().Size[1]);
    SaveTextureGL(pixels, t->GetBuffer(), 
                  t->GetParameter().Size[0], t->GetParameter().Size[1]);
}
```

**Sources:**
- [Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.cpp:12-41]()
- [Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.cpp:236-241]()

## Texture Copy and Resolve Operations

The Graphics interface provides additional operations for managing render targets during recording.

### CopyTo Method

Copies texture data between two `Effekseer::Backend::TextureRef` objects. The method handles both direct copies and multisampled texture resolution:

```mermaid
graph TB
    CopyTo["CopyTo(src, dst)"]
    CheckSize["Check Size Match"]
    CheckFormat["Check Format Match"]
    CheckSamples["Check SampleCount"]
    DirectCopy["Direct Copy<br/>CopyResource (DX11)<br/>glCopyTexSubImage2D (GL)"]
    ResolveMS["ResolveRenderTarget()<br/>Resolve MSAA"]
    
    CopyTo --> CheckSize
    CheckSize --> CheckFormat
    CheckFormat --> CheckSamples
    CheckSamples -->|Same samples| DirectCopy
    CheckSamples -->|Different samples| ResolveMS
```

**DirectX 11** [204-207]():
```cpp
context->CopyResource(d->GetTexture(), s->GetTexture());
```

**OpenGL** [116-119]():
```cpp
glCopyTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, 0, 0, 
                    dst->GetParameter().Size[0], 
                    dst->GetParameter().Size[1]);
```

**Sources:**
- [Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.cpp:189-208]()
- [Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.cpp:83-123]()

### ResolveRenderTarget Method

Resolves multisampled (MSAA) textures to non-multisampled textures, required before reading texture data:

**DirectX 11** [354-365](): Uses `ID3D11DeviceContext::ResolveSubresource`:
```cpp
context->ResolveSubresource(destDX11->GetTexture(), 0, 
                           srcDX11->GetTexture(), 0, 
                           desc.Format);
```

**OpenGL** [291-327](): Uses `glBlitFramebuffer` between temporary framebuffers:
```cpp
GL::glBindFramebuffer(GL_READ_FRAMEBUFFER, frameBufferForCopySrc);
GL::glBindFramebuffer(GL_DRAW_FRAMEBUFFER, frameBufferForCopyDst);
// ... attach textures ...
glBlitFramebuffer(0, 0, srcWidth, srcHeight,
                  0, 0, destWidth, destHeight,
                  GL_COLOR_BUFFER_BIT, GL_NEAREST);
```

**Sources:**
- [Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.cpp:354-365]()
- [Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.cpp:291-327]()

## RecordingParameter Structure

The native recording process receives parameters via `swig.RecordingParameter`, constructed from editor configuration:

```cpp
recordingParameter.Count = count;                    // Total frames to capture
recordingParameter.HorizontalCount = horizontalCount; // Sprite sheet columns
recordingParameter.Freq = freq;                       // Frame capture frequency
recordingParameter.OffsetFrame = startingFrame;       // Starting frame offset
recordingParameter.Transparence = (swig.TransparenceType)selectedAlphaIndex;
recordingParameter.Scale = Core.Recording.RecordingScale.Value;
```

The `Count` is calculated as: `(endingFrame - startingFrame) / frequency + 1` [388]().

**Sources:**
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:444-451]()

## Platform-Specific Export

### File Dialog and Path Handling

The recording workflow uses `swig.FileDialog.SaveDialog()` to prompt for output path [416](), with format-specific file extensions:

| Format | Extension |
|--------|-----------|
| Single Image | .png |
| Image Sequence | .png |
| GIF Animation | .gif |
| AVI Video | .avi |
| H.264 Video | .mp4 |

The system automatically appends the extension if missing [422-425]():
```csharp
if (System.IO.Path.GetExtension(filename) != "." + filter)
{
    filename += "." + filter;
}
```

**Sources:**
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:393-425]()

### Working Directory Management

Before recording, the system temporarily switches to the application's start directory [434-437]():

```csharp
var tempDirectory = System.IO.Directory.GetCurrentDirectory();
System.IO.Directory.SetCurrentDirectory(Application.StartDirectory);
// ... recording ...
System.IO.Directory.SetCurrentDirectory(tempDirectory);
```

This ensures resource paths resolve correctly during effect loading.

**Sources:**
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:434-497]()

## Integration Points

### Viewer Integration

The recording system integrates with the viewer through method calls on the `Manager.Viewer` object:

| Method | Purpose |
|--------|---------|
| `LoadEffectFunc()` | Reload current effect before recording [431]() |
| `RecordSpriteSheet(filename, params)` | Generate single sprite sheet [459]() |
| `RecordSprite(filename, params)` | Generate image sequence [465]() |
| `RecordAsGifAnimation(filename, params)` | Generate animated GIF [471]() |
| `RecordAsAVI(filename, params)` | Generate AVI video [477]() |
| `RecordAsH264(filename, params)` | Generate H.264 MP4 [483]() |

Each method returns an `EffectRecorder` instance or `null` on failure.

**Sources:**
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:427-495]()

### Render Target Integration

The recording UI synchronizes guide dimensions with the effect renderer [86-89](), [370-372]():

```csharp
mainRenderer.GuideWidth = Core.Recording.RecordingWidth.Value;
mainRenderer.GuideHeight = Core.Recording.RecordingHeight.Value;
mainRenderer.RendersGuide = Core.Recording.IsRecordingGuideShown;
```

This ensures the rendered output matches the recording dimensions.

**Sources:**
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:86-89]()
- [Dev/Editor/Effekseer/GUI/Dock/Recorder.cs:370-372]()

---

# Page: Build System and Infrastructure

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- CMakeLists.txt
- Dev/CMakeLists.txt
- Dev/Cpp/3rdParty/flatbuffers/include/flatbuffers/stl_emulation.h
- Dev/Cpp/CMakeLists.txt
- Dev/Cpp/EditorCommon/GUI/MainWindow.cpp
- Dev/Cpp/Effekseer/CMakeLists.txt
- Dev/Cpp/EffekseerMaterialEditor/CMakeLists.txt
- Dev/Cpp/Test/CMakeLists.txt
- Dev/Cpp/Test/Runtime/RuntimeTest.cpp
- Dev/Cpp/Test/main.cpp
- Dev/Cpp/Viewer/CMakeLists.txt
- Dev/Cpp/Viewer/DynamicLinkLibrary.h
- Dev/Editor/EffekseerCore/Core.cs
- Dev/Editor/EffekseerCore/packages.config
- Dev/build.Linux.sh
- Dev/clean.sh
- Docker/Ubuntu/Dockerfile
- Examples/CustomAsyncLoader/CMakeLists.txt
- Examples/CustomLoader/CMakeLists.txt
- Examples/Distortion/CMakeLists.txt
- Examples/NetworkClient/CMakeLists.txt
- Examples/NetworkServer/CMakeLists.txt
- Examples/OpenGL/CMakeLists.txt
- Examples/SortHandle/CMakeLists.txt
- Examples/Trigger/CMakeLists.txt
- LICENSE_TOOL
- README.md
- Tool/EffekseerLauncher/build_windows.bat
- build.py
- docs/Development/HowToBuild.md
- release_tool.py

</details>



This document describes the CMake-based build system, CI/CD pipeline, and testing infrastructure for Effekseer. The system orchestrates compilation of C++ runtime components, C# editor applications, and platform-specific renderer backends while managing external dependencies and automated testing.

For runtime engine build targets, see [Runtime Engine](#2). For editor application architecture, see [Editor Applications](#3).

## Overview

Effekseer's build infrastructure consists of CMake for C++ compilation, .NET SDK for C# projects, Python scripts for orchestration, and GitHub Actions for CI/CD. The system produces executables for Windows, macOS, and Linux with support for six graphics APIs.

```mermaid
graph TB
    subgraph BuildOrchestration["Build Orchestration Layer"]
        BuildPy["build.py"]
        ReleasePy["release_tool.py"]
    end
    
    subgraph CMakeLayer["CMake Build System"]
        RootCMake["CMakeLists.txt"]
        DevCppCMake["Dev/Cpp/CMakeLists.txt"]
        EffekseerCMake["Dev/Cpp/Effekseer/CMakeLists.txt"]
        ViewerCMake["Dev/Cpp/Viewer/CMakeLists.txt"]
        TestCMake["Dev/Cpp/Test/CMakeLists.txt"]
    end
    
    subgraph DotNetLayer[".NET Build System"]
        EffekseerCsproj["Dev/Editor/Effekseer/Effekseer.csproj"]
        CoreCsproj["Dev/Editor/EffekseerCore/EffekseerCore.csproj"]
    end
    
    subgraph CILayer["CI/CD Pipeline"]
        GHWorkflow[".github/workflows/build.yml"]
        ScreenshotTest["Script/test_screenshot.py"]
    end
    
    subgraph ExternalDeps["External Dependencies"]
        ExternalProjects["ExternalProject_zlib<br/>ExternalProject_libpng<br/>ExternalProject_glfw<br/>ExternalProject_OpenSoundMixer"]
        Submodules["git submodules:<br/>LLGI<br/>glslang<br/>flatbuffers"]
    end
    
    BuildPy --> RootCMake
    BuildPy --> EffekseerCsproj
    RootCMake --> DevCppCMake
    DevCppCMake --> EffekseerCMake
    DevCppCMake --> ViewerCMake
    DevCppCMake --> TestCMake
    GHWorkflow --> BuildPy
    GHWorkflow --> ScreenshotTest
    RootCMake --> ExternalProjects
    RootCMake --> Submodules
```

**Build System Architecture**

The build process executes in phases: (1) Python scripts initialize environment and invoke CMake/dotnet commands, (2) CMake configures C++ projects and external dependencies, (3) .NET SDK compiles C# editor applications, (4) CI pipeline validates through automated tests.

Sources: [CMakeLists.txt:1-12](), [build.py:114-178](), [.github/workflows/build.yml:1-21](), [Dev/CMakeLists.txt:1-6]()

## CMake Build Configuration

The root `CMakeLists.txt` defines project-wide options and delegates to modular configurations in `Dev/Cpp/`, `Tool/`, and `Examples/` directories. Each module has its own `CMakeLists.txt` that specifies targets, dependencies, and compilation flags.

### Module Organization

```mermaid
graph TB
    Root["CMakeLists.txt<br/>(project: Effekseer)"]
    
    subgraph DevModule["Dev/ Module"]
        DevCMake["Dev/CMakeLists.txt"]
        DevCppCMake["Dev/Cpp/CMakeLists.txt<br/>(project: Effekseer)"]
        
        subgraph CoreLibs["Core Libraries"]
            EffekseerLib["Effekseer/CMakeLists.txt<br/>STATIC library<br/>effekseer_src"]
            RendererCommon["EffekseerRendererCommon/CMakeLists.txt"]
        end
        
        subgraph Renderers["Renderer Backends"]
            RendererGL["EffekseerRendererGL/CMakeLists.txt"]
            RendererDX9["EffekseerRendererDX9/CMakeLists.txt"]
            RendererDX11["EffekseerRendererDX11/CMakeLists.txt"]
            RendererLLGI["EffekseerRendererLLGI/CMakeLists.txt"]
        end
        
        subgraph Applications["Applications"]
            ViewerLib["Viewer/CMakeLists.txt<br/>SHARED library<br/>Viewer"]
            MaterialEditorExe["EffekseerMaterialEditor/CMakeLists.txt<br/>EXECUTABLE"]
            TestExe["Test/CMakeLists.txt<br/>EXECUTABLE TestCpp"]
        end
    end
    
    subgraph ToolModule["Tool/ Module"]
        ToolCMake["Tool/CMakeLists.txt"]
    end
    
    subgraph ExamplesModule["Examples/ Module"]
        ExamplesCMake["Examples/CMakeLists.txt"]
    end
    
    Root --> DevCMake
    Root --> ToolCMake
    Root --> ExamplesModule
    DevCMake --> DevCppCMake
    DevCppCMake --> EffekseerLib
    DevCppCMake --> RendererCommon
    DevCppCMake --> RendererGL
    DevCppCMake --> RendererDX9
    DevCppCMake --> RendererDX11
    DevCppCMake --> RendererLLGI
    DevCppCMake --> ViewerLib
    DevCppCMake --> MaterialEditorExe
    DevCppCMake --> TestExe
```

**CMake Module Hierarchy**

The core library `Effekseer` is defined in [Dev/Cpp/Effekseer/CMakeLists.txt:1-226]() as a static library with 169 source files. Renderer modules depend on `Effekseer` and `EffekseerRendererCommon`. Applications link against both core and renderer libraries based on build flags.

Sources: [CMakeLists.txt:469](), [Dev/CMakeLists.txt:1-6](), [Dev/Cpp/CMakeLists.txt:1-198](), [Dev/Cpp/Effekseer/CMakeLists.txt:1-13]()

### Build Options and Platform Detection

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_VIEWER` | OFF | Builds `Viewer` shared library (requires `USE_LIBPNG_LOADER=ON`) |
| `BUILD_EDITOR` | OFF | Builds C# editor via `Dev/Editor/CMakeLists.txt` |
| `BUILD_TEST` | OFF | Builds `TestCpp` executable and test framework |
| `BUILD_EXAMPLES` | ON | Builds example applications in `Examples/` |
| `BUILD_GL` | ON | Builds `EffekseerRendererGL` |
| `BUILD_DX9` | WIN32 | Builds `EffekseerRendererDX9` |
| `BUILD_DX11` | WIN32 | Builds `EffekseerRendererDX11` |
| `BUILD_DX12` | WIN32 | Builds `EffekseerRendererDX12` via LLGI |
| `BUILD_VULKAN` | OFF | Builds `EffekseerRendererVulkan` via LLGI, requires `glslang` |
| `BUILD_METAL` | APPLE | Builds `EffekseerRendererMetal` via LLGI |
| `USE_MSVC_RUNTIME_LIBRARY_DLL` | OFF | Controls MSVC runtime linkage (`/MD` vs `/MT`) |
| `NETWORK_ENABLED` | ON | Enables `__EFFEKSEER_NETWORK_ENABLED__` for IPC features |
| `SANITIZE_ENABLED` | OFF | Enables address/undefined sanitizers |

Platform-specific configuration:
- **Windows**: Sets `CMAKE_MSVC_RUNTIME_LIBRARY` based on `USE_MSVC_RUNTIME_LIBRARY_DLL` [CMakeLists.txt:118-140]()
- **macOS**: Sets `CMAKE_OSX_DEPLOYMENT_TARGET=10.15` and `CMAKE_OSX_ARCHITECTURES=arm64;x86_64` for universal binaries [CMakeLists.txt:3-7]()
- **Linux**: Enables `CMAKE_POSITION_INDEPENDENT_CODE` and sets `OpenGL_GL_PREFERENCE=GLVND` [CMakeLists.txt:105-108]()

Sources: [CMakeLists.txt:19-52](), [CMakeLists.txt:94-140](), [Dev/Cpp/CMakeLists.txt:20-56]()

### External Dependencies via ExternalProject

The root CMakeLists uses `ExternalProject_Add` to build third-party libraries with consistent flags:

```mermaid
graph LR
    subgraph ExternalTargets["ExternalProject Targets"]
        Zlib["ExternalProject_zlib<br/>SOURCE: Dev/Cpp/3rdParty/zlib<br/>INSTALL: build/ThirdParty/Install/zlib"]
        Libpng["ExternalProject_libpng<br/>DEPENDS: zlib<br/>INSTALL: build/ThirdParty/Install/libpng"]
        Libgd["ExternalProject_libgd<br/>DEPENDS: zlib<br/>INSTALL: build/ThirdParty/Install/libgd"]
        GLFW["ExternalProject_glfw<br/>SOURCE: Downloads/glfw<br/>INSTALL: build/ThirdParty/Install/glfw"]
        OSM["ExternalProject_OpenSoundMixer<br/>SOURCE: Downloads/OpenSoundMixer<br/>INSTALL: build/ThirdParty/Install/OpenSoundMixer"]
    end
    
    subgraph Variables["CMake Variables"]
        InclVars["EFK_THIRDPARTY_INCLUDES<br/>EFK_THIRDPARTY_LIBRARY_DIRECTORIES"]
        LibVars["ZLIB_LIB_DEBUG/RELEASE<br/>LIBPNG_LIB_DEBUG/RELEASE<br/>GD_LIB_DEBUG/RELEASE<br/>GLFW3_LIB_DEBUG/RELEASE<br/>OSM_LIB_DEBUG/RELEASE"]
    end
    
    Zlib --> Libpng
    Zlib --> Libgd
    Libpng --> InclVars
    GLFW --> InclVars
    OSM --> InclVars
    InclVars --> LibVars
```

**External Dependency Build Graph**

Key external projects configured if `BUILD_VIEWER=ON`:
- `ExternalProject_zlib`: Builds zlib with `ZLIB_BUILD_EXAMPLES=OFF`, outputs `zlibstatic.lib` (MSVC) or `libz.a` (Unix) [CMakeLists.txt:218-256]()
- `ExternalProject_libpng`: Depends on zlib, builds with `PNG_SHARED=OFF`, outputs `libpng16_static.lib` or `libpng16.a` [CMakeLists.txt:265-334]()
- `ExternalProject_libgd`: Image processing library, depends on zlib, outputs `libgd_static.lib` or `libgd.a` [CMakeLists.txt:337-379]()
- `ExternalProject_glfw`: Window management, outputs `glfw3.lib` or `libglfw3.a` [CMakeLists.txt:414-449]()
- `ExternalProject_OpenSoundMixer`: Audio library, outputs `OpenSoundMixer.lib` or `libOpenSoundMixer.a` [CMakeLists.txt:382-407]()

For Vulkan builds (`BUILD_VULKAN=ON`), the system either uses external glslang via `USE_EXTERNAL_GLSLANG` or builds from `Dev/Cpp/3rdParty/glslang/` with `ENABLE_HLSL=OFF`, `ENABLE_CTEST=OFF` [CMakeLists.txt:174-206]().

Applications link dependencies via `target_link_libraries()` with debug/release library names. For example, `Viewer` links: `"${GD_LIB_DEBUG}"`, `"${LIBPNG_LIB_RELEASE}"`, `"${ZLIB_LIB_DEBUG}"`, `"${OSM_LIB_RELEASE}"` [Dev/Cpp/Viewer/CMakeLists.txt:118-141]().

Sources: [CMakeLists.txt:209-408](), [Dev/Cpp/Viewer/CMakeLists.txt:113-146](), [Dev/Cpp/Test/CMakeLists.txt:28-33]()

## Project Organization and Solution Structure

The Effekseer repository separates C++ runtime components (`Dev/Cpp/`) from C# editor applications (`Dev/Editor/`). The editor targets .NET 9.0 and consists of core data model libraries and executable applications.

### C# Project Structure

```mermaid
graph TB
    subgraph EditorProjects["C# Editor Projects (.NET 9.0)"]
        EffekseerExe["Effekseer.csproj<br/>OutputType: Exe<br/>TargetFramework: net9.0<br/>SelfContained: true"]
        
        CoreDll["EffekseerCore.csproj<br/>OutputType: Library<br/>Core.cs: Version 1.80β2"]
        
        CoreGUIDll["EffekseerCoreGUI.csproj<br/>OutputType: Library<br/>SWIG bindings"]
    end
    
    subgraph NativeLibs["Native Dependencies (P/Invoke)"]
        ViewerDll["Viewer.dll/so<br/>C++ SHARED library<br/>efk::GUIManager"]
        
        SwigBindings["SWIG Generated:<br/>Native.cs<br/>EffekseerNativePINVOKE.cs<br/>GUIManager.cs"]
    end
    
    subgraph ExternalPackages["NuGet Packages"]
        IronPython["IronPython 2.7.9"]
        DLR["DynamicLanguageRuntime 1.2.2"]
        NewtonsoftJson["Newtonsoft.Json 13.0.1"]
    end
    
    EffekseerExe --> CoreDll
    EffekseerExe --> CoreGUIDll
    CoreGUIDll --> ViewerDll
    CoreGUIDll --> SwigBindings
    CoreDll --> IronPython
    CoreDll --> DLR
    CoreDll --> NewtonsoftJson
```

**Editor Project Dependencies**

The `Effekseer.csproj` project references:
- `EffekseerCore.csproj`: Contains `Core.cs` (version `1.80β2`) with data model classes like `NodeRoot`, `EffectBehaviorValues`, `RecordingValues` [Dev/Editor/EffekseerCore/Core.cs:14]()
- `EffekseerCoreGUI.csproj`: Provides UI components and SWIG bindings to native viewer

The build process uses `dotnet publish` with runtime identifiers:
- **Windows**: `win-x64` self-contained publish to `Dev/release/win-x64/publish` [build.py:163-166]()
- **macOS**: `osx-x64` self-contained publish to `Dev/release/osx-x64/publish` [build.py:156-160]()
- **Linux**: `linux-x64` self-contained publish to `Dev/release/linux-x64/publish` [build.py:168-177]()

NuGet packages are referenced in `packages.config`:
- `IronPython` (2.7.9): Enables C# scripting in editor
- `DynamicLanguageRuntime` (1.2.2): Required by IronPython
- `Newtonsoft.Json` (13.0.1): JSON serialization

Sources: [Dev/Editor/EffekseerCore/Core.cs:1-14](), [Dev/Editor/EffekseerCore/packages.config:1-6](), [build.py:156-177]()

### Build Script Orchestration

The `build.py` script coordinates C++ and C# builds:

**Key Functions**:
- `is_windows()`, `is_mac()`, `is_linux()`: Platform detection [build.py:34-42]()
- `run_command(cmd, env=None)`: Executes shell commands with error handling [build.py:11-17]()
- `main()`: Main entry point, configures CMake and invokes dotnet [build.py:114-213]()

**Build Sequence**:
1. **CMake Configuration**: Creates `build/` directory and runs `cmake .. -A x64 -DBUILD_VIEWER=ON -D BUILD_TEST=ON` (Windows) or `cmake .. -G Xcode` (macOS) [build.py:139-153]()
2. **CMake Build**: Executes `cmake --build . --config Release` [build.py:153]()
3. **.NET Build**: Runs `dotnet build Dev/Editor/Effekseer/Effekseer.csproj` [build.py:156-177]()
4. **.NET Publish**: Runs `dotnet publish` with `--self-contained -r <runtime-id>` [build.py:158-169]()

For macOS packaging (`PACKAGEING_FOR_MAC=1`), creates `Dev/Mac/Effekseer.app` bundle with `EffekseerLauncher` executable and generates `.dmg` via `hdiutil create` [build.py:179-203]().

Sources: [build.py:11-213]()

## Testing Framework and CI/CD

The testing infrastructure validates runtime behavior across multiple graphics APIs through platform abstraction and automated screenshot comparison.

### RuntimeTest Platform Abstraction

```mermaid
graph TB
    subgraph TestEntry["Test Entry Point"]
        MainCpp["main.cpp<br/>int main(int argc, char* argv[])"]
        TestHelper["TestHelper::ParseArg()<br/>TestHelper::Run()"]
    end
    
    subgraph PlatformClasses["Platform Test Classes"]
        EffectPlatform["EffectPlatform<br/>virtual Initialize()<br/>virtual Update()<br/>virtual TakeScreenshot()"]
        
        PlatformGL["EffectPlatformGL<br/>OpenGL/GLFW"]
        PlatformDX9["EffectPlatformDX9<br/>DirectX 9"]
        PlatformDX11["EffectPlatformDX11<br/>DirectX 11"]
        PlatformDX12["EffectPlatformDX12<br/>DirectX 12/LLGI"]
        PlatformVulkan["EffectPlatformVulkan<br/>Vulkan/LLGI"]
        PlatformMetal["EffectPlatformMetal<br/>Metal/LLGI"]
    end
    
    subgraph TestSuites["Test Suites"]
        RuntimeTest["RuntimeTest.cpp<br/>BasicRuntimeDeviceLostTest()<br/>StartingFrameTest()<br/>UpdateHandleTest()<br/>ReloadTest()"]
        BasicRendering["BasicRendering.cpp<br/>Rendering validation"]
        Performance["Performance.cpp<br/>Benchmark tests"]
        TextureFormats["TextureFormats.cpp<br/>Format support"]
    end
    
    MainCpp --> TestHelper
    TestHelper --> RuntimeTest
    
    RuntimeTest --> EffectPlatform
    EffectPlatform --> PlatformGL
    EffectPlatform --> PlatformDX9
    EffectPlatform --> PlatformDX11
    EffectPlatform --> PlatformDX12
    EffectPlatform --> PlatformVulkan
    EffectPlatform --> PlatformMetal
    
    RuntimeTest --> BasicRendering
    RuntimeTest --> Performance
    RuntimeTest --> TextureFormats
```

**Test Platform Architecture**

The `RuntimeTest.cpp` file defines platform-agnostic test functions that instantiate specific platform implementations:

**Example Test Function**:
```cpp
void StartingFrameTest() {
    srand(0);
#ifdef _WIN32
    auto platform = std::make_shared<EffectPlatformDX11>();
#else
    auto platform = std::make_shared<EffectPlatformGL>();
#endif
    EffectPlatformInitializingParameter param;
    platform->Initialize(param);
    platform->Play(/* effect path */, Effekseer::Vector3D(), 30);
    for (size_t i = 0; i < 20; i++) {
        platform->Update();
    }
    platform->TakeScreenshot("StartingFrame_0.png");
    platform->Terminate();
}
```

Platform classes implement:
- `Initialize(EffectPlatformInitializingParameter)`: Sets up graphics context, creates Manager [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:76-78]()
- `Play(const char16_t* path, ...)`: Loads effect and calls `Manager::Play()` [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:80]()
- `Update()`: Calls `Manager::Update()` and renders frame [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:82-85]()
- `TakeScreenshot(const char* name)`: Captures framebuffer to PNG [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:86]()

Tests validate scenarios like:
- **Device Lost Handling**: `BasicRuntimeDeviceLostTest()` toggles fullscreen on DX9 [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:25-64]()
- **Handle-Based Updates**: `UpdateHandleTest()` verifies `IsUpdatedByHandle` mode [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:91-198]()
- **Playback Control**: `PlaybackSpeedTest()`, `PlaybackRandomSeedTest()` [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:200-298]()
- **Effect Reload**: `ReloadTest()` validates `Effect::Reload()` preserves instance state [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:370-411]()
- **LOD System**: `LODsTest()` verifies level-of-detail transitions based on distance [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:850-900]()

Sources: [Dev/Cpp/Test/main.cpp:16-43](), [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:25-930](), [Dev/Cpp/Test/CMakeLists.txt:5-26]()

### Screenshot Validation System

The `Script/test_screenshot.py` Python script performs pixel-perfect validation of rendered output:

**Validation Process**:
1. Runs `TestCpp.exe` to generate screenshot PNGs in test directories
2. Compares generated images against reference images in `TestData/`
3. Reports differences using image comparison libraries (e.g., Pillow)

The CI pipeline executes screenshot tests after building:
```yaml
- name: Test
  run: |
    cd build/Dev/Cpp/Test/Release/
    TestCpp.exe
  shell: cmd

- name: Test
  run: python Script/test_screenshot.py
  shell: cmd
```

Sources: [.github/workflows/build.yml:78-92]()

### GitHub Actions CI/CD Pipeline

```mermaid
graph TB
    subgraph Triggers["Workflow Triggers"]
        Push["push:<br/>master, 15x, 16x, 17x"]
        PullRequest["pull_request:<br/>master, 15x, 16x, 17x"]
        Release["release:<br/>types: published"]
    end
    
    subgraph Jobs["CI Jobs"]
        WinX86["win_x86_build<br/>windows-2022<br/>Win32 build"]
        
        Tests["tests<br/>windows-2022<br/>x64 build + tests"]
        
        BuildMatrix["Build Matrix<br/>windows-2022 (x64)<br/>ubuntu-22.04<br/>macos-14"]
    end
    
    subgraph TestPhases["Test Execution"]
        BuildTest["cmake --build<br/>--config Release"]
        RunTestCpp["TestCpp.exe"]
        RunScreenshot["test_screenshot.py"]
    end
    
    subgraph Artifacts["Artifact Generation"]
        ReleaseCpp["release_cpp.py<br/>EffekseerForCpp"]
        ReleaseTool["release_tool.py<br/>Effekseer Tool"]
        UploadArtifacts["actions/upload-artifact@v4"]
    end
    
    subgraph Deployment["Deployment"]
        Deploy["Deploy Job<br/>Collect artifacts"]
        GHRelease["GitHub Release<br/>Upload on tag"]
    end
    
    Push --> WinX86
    Push --> Tests
    Push --> BuildMatrix
    PullRequest --> Tests
    Release --> GHRelease
    
    Tests --> BuildTest
    BuildTest --> RunTestCpp
    RunTestCpp --> RunScreenshot
    
    BuildMatrix --> ReleaseCpp
    BuildMatrix --> ReleaseTool
    ReleaseCpp --> UploadArtifacts
    ReleaseTool --> UploadArtifacts
    
    UploadArtifacts --> Deploy
    Deploy --> GHRelease
```

**GitHub Actions Workflow Structure**

The `.github/workflows/build.yml` defines multiple jobs:

**Job: `tests`** (windows-2022):
- **Setup**: Installs Python 3.12, .NET 9.0, initializes git submodules with LFS [.github/workflows/build.yml:52-72]()
- **Build**: Runs `python build.py from_ci` [.github/workflows/build.yml:75-76]()
- **Test Execution**: Runs `TestCpp.exe` in `build/Dev/Cpp/Test/Release/` [.github/workflows/build.yml:78-82]()
- **Screenshot Validation**: Runs `python Script/test_screenshot.py` [.github/workflows/build.yml:90-92]()

**Job: `Build` (matrix strategy)**:
- **Matrix**: `[linux, windows_x64, mac]` with specific OS versions [.github/workflows/build.yml:95-108]()
- **Dependencies**: Linux installs `libpulse-dev libglvnd-dev libx11-dev libopenal-dev libvulkan-dev libgtk-3-dev dotnet-sdk-3.1` [.github/workflows/build.yml:133-143]()
- **Build**: Executes `python3 build.py` or `python build.py` [.github/workflows/build.yml:149-157]()
- **Packaging**: Windows runs `release_cpp.py` and `release_tool.py` [.github/workflows/build.yml:159-169]()

**Job: `Deploy`**:
- **Dependencies**: `needs: [tests, Build]` [.github/workflows/build.yml:190]()
- **Artifact Download**: Downloads all platform artifacts via `actions/download-artifact@v4` [.github/workflows/build.yml:194-212]()
- **Packaging**: Creates `.zip` archives from artifact directories [.github/workflows/build.yml:214-227]()
- **Release Upload**: On release events, uploads artifacts to GitHub release using `GITHUB_TOKEN` [.github/workflows/build.yml:235-250]()

Environment variables:
- `EFFEKSEER_VERSION`: Set to `180Beta2` [.github/workflows/build.yml:21]()

Sources: [.github/workflows/build.yml:1-252](), [build.py:114-176](), [release_tool.py:20-116]()

## Build Scripts and Automation

### Main Build Script

The `build.py` script serves as the primary build orchestrator, handling platform detection, dependency setup, and build execution:

Key functions include:
- **Platform Detection**: `is_windows()`, `is_mac()`, `is_linux()` determine build paths
- **Dependency Management**: Downloads nuget, sets up environment variables
- **CMake Integration**: Configures and builds projects with appropriate flags
- **Editor Building**: Compiles and publishes .NET applications with platform-specific runtimes

The script supports both development builds and CI builds via the `from_ci` command line argument.

Sources: [build.py:34-176]()

### Release Packaging

The `release_tool.py` script creates distributable packages by:

1. **Directory Structure**: Creates `EffekseerTool/Tool/bin` hierarchy
2. **Binary Collection**: Copies compiled executables and libraries  
3. **Resource Packaging**: Includes samples, documentation, and assets
4. **Platform Adaptation**: Handles executable permissions and platform-specific files

Sources: [release_tool.py:20-116]()

## Platform-Specific Considerations

### Windows Configuration

Windows builds support multiple Visual Studio versions and DirectX SDKs:
- **Runtime Libraries**: Configurable via `USE_MSVC_RUNTIME_LIBRARY_DLL`
- **Graphics APIs**: Full DirectX 9/11/12 support plus OpenGL and Vulkan
- **Dependencies**: Uses vcpkg-style external project management

### macOS Configuration  

macOS builds create universal binaries supporting both Intel and Apple Silicon:
- **Deployment Target**: Set to macOS 10.14 minimum via `CMAKE_OSX_DEPLOYMENT_TARGET`
- **Universal Binaries**: `CMAKE_OSX_ARCHITECTURES` set to `arm64;x86_64`
- **Code Signing**: Enables hardened runtime for notarization compatibility

### Linux Configuration

Linux builds focus on broad distribution compatibility:
- **Position Independent Code**: Required for shared library compatibility
- **OpenGL Context**: Uses GLVND for modern OpenGL loading
- **Package Dependencies**: Comprehensive system library requirements in CI

Sources: [CMakeLists.txt:3-5](), [CMakeLists.txt:94-109](), [.github/workflows/build.yml:128-139]()

The build infrastructure successfully manages the complexity of a multi-platform, multi-API graphics engine while maintaining developer productivity and release quality through comprehensive automation.

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Dev/Cpp/CMakeLists.txt
- Dev/Cpp/Effekseer/CMakeLists.txt
- Dev/Cpp/EffekseerMaterialEditor/CMakeLists.txt
- Dev/Cpp/Test/CMakeLists.txt
- Dev/Cpp/Viewer/CMakeLists.txt
- Examples/CustomAsyncLoader/CMakeLists.txt
- Examples/CustomLoader/CMakeLists.txt
- Examples/Distortion/CMakeLists.txt
- Examples/NetworkClient/CMakeLists.txt
- Examples/NetworkServer/CMakeLists.txt
- Examples/OpenGL/CMakeLists.txt
- Examples/SortHandle/CMakeLists.txt
- Examples/Trigger/CMakeLists.txt

</details>



This document covers the CMake build system configuration for Effekseer, including project structure, build options, external dependency management, and cross-platform compilation setup. The CMake configuration orchestrates building the C++ runtime engine, renderers for multiple graphics APIs, editor components, and testing infrastructure.

For information about the CI/CD pipeline and automated testing, see [CI/CD and Testing](#5.2).

## Project Structure and Organization

The CMake build system is organized hierarchically with the root [CMakeLists.txt:1-464]() defining the overall project structure and build options, then delegating to component-specific configurations.

### Root Project Configuration

```mermaid
graph TB
    subgraph "Root Configuration"
        RootCMake["CMakeLists.txt<br/>Project: Effekseer"]
        Options["Build Options<br/>BUILD_VIEWER, BUILD_EDITOR<br/>BUILD_TEST, BUILD_EXAMPLES"]
        Platform["Platform Detection<br/>WIN32, APPLE, UNIX"]
    end
    
    subgraph "C++ Components"
        DevCpp["Dev/Cpp/CMakeLists.txt<br/>Project: Effekseer C CXX"]
        CoreLib["Effekseer/CMakeLists.txt<br/>Core Library"]
        RendererCommon["EffekseerRendererCommon<br/>Base Renderer"]
    end
    
    subgraph "Graphics API Renderers"
        RendererGL["EffekseerRendererGL"]
        RendererDX9["EffekseerRendererDX9"]
        RendererDX11["EffekseerRendererDX11"]
        RendererDX12["EffekseerRendererDX12"]
        RendererMetal["EffekseerRendererMetal"]
        RendererVulkan["EffekseerRendererVulkan"]
        RendererLLGI["EffekseerRendererLLGI"]
    end
    
    RootCMake --> DevCpp
    DevCpp --> CoreLib
    DevCpp --> RendererCommon
    RendererCommon --> RendererGL
    RendererCommon --> RendererDX9
    RendererCommon --> RendererDX11
    RendererLLGI --> RendererDX12
    RendererLLGI --> RendererMetal
    RendererLLGI --> RendererVulkan
```

**Sources:** [CMakeLists.txt:1-464](), [Dev/Cpp/CMakeLists.txt:1-183]()

The root configuration establishes the `Effekseer` project with minimum CMake version 3.15 and defines critical build options that control which components are compiled.

### Build Options and Feature Flags

The build system uses extensive option-based configuration to control feature compilation:

| Option | Default | Purpose |
|--------|---------|---------|
| `BUILD_VIEWER` | OFF | Native effect viewer application |
| `BUILD_EDITOR` | OFF | C# editor applications |
| `BUILD_TEST` | OFF | Test framework and runtime tests |
| `BUILD_EXAMPLES` | ON | Example applications |
| `BUILD_GL` | ON | OpenGL renderer |
| `BUILD_VULKAN` | OFF | Vulkan renderer via LLGI |
| `BUILD_DX9/DX11/DX12` | Platform-dependent | DirectX renderers |
| `BUILD_METAL` | macOS only | Metal renderer via LLGI |

**Sources:** [CMakeLists.txt:17-46]()

## External Dependencies Management

The build system uses `ExternalProject_Add` to manage third-party libraries, building them from source with consistent compiler flags and runtime library settings.

### Dependency Build Configuration

```mermaid
graph TB
    subgraph "Image Processing Dependencies"
        Zlib["ExternalProject_zlib<br/>Downloads/zlib"]
        LibPNG["ExternalProject_libpng<br/>Dev/Cpp/3rdParty/libpng"]
        LibGD["ExternalProject_libgd<br/>Downloads/libgd"]
    end
    
    subgraph "Graphics Dependencies"
        GLFW["ExternalProject_glfw<br/>Downloads/glfw"]
        GLEW["ExternalProject_glew<br/>Downloads/glew"]
        LLGI["3rdParty/LLGI<br/>Modern Graphics APIs"]
    end
    
    subgraph "Audio Dependencies"
        OSM["ExternalProject_OpenSoundMixer<br/>Downloads/OpenSoundMixer"]
    end
    
    subgraph "Shader Compilation"
        GLSLang["glslang<br/>Dev/Cpp/3rdParty/glslang"]
    end
    
    LibPNG --> Zlib
    LibGD --> Zlib
    LLGI --> GLSLang
    
    subgraph "Install Directories"
        ThirdPartyInstall["CMAKE_CURRENT_BINARY_DIR/<br/>ThirdParty/Install/"]
    end
    
    Zlib --> ThirdPartyInstall
    LibPNG --> ThirdPartyInstall
    LibGD --> ThirdPartyInstall
    GLFW --> ThirdPartyInstall
    GLEW --> ThirdPartyInstall
    OSM --> ThirdPartyInstall
```

**Sources:** [CMakeLists.txt:173-345](), [CMakeLists.txt:347-408]()

### Platform-Specific Dependency Configuration

The build system handles platform differences in dependency configuration:

```mermaid
graph LR
    subgraph "Windows Dependencies"
        WinGLEW["libglew32d/libglew32"]
        WinLibs["Debug/Release Postfix"]
    end
    
    subgraph "macOS Dependencies"
        MacFrameworks["Cocoa, IOKit, CoreFoundation<br/>CoreVideo, Metal"]
        MacPNG["PNG_HARDWARE_OPTIMIZATIONS=OFF"]
    end
    
    subgraph "Linux Dependencies"
        LinuxGL["OpenGL, X11"]
        LinuxThreads["CMAKE_THREAD_LIBS_INIT"]
        LinuxPIC["CMAKE_POSITION_INDEPENDENT_CODE"]
    end
```

**Sources:** [CMakeLists.txt:200-213](), [CMakeLists.txt:222-243](), [CMakeLists.txt:94-97]()

## Component Build Dependencies

The C++ component build system follows a clear dependency hierarchy with the core `Effekseer` library at the base.

### Core Library Configuration

```mermaid
graph TB
    subgraph "Effekseer Core Library"
        EffekseerTarget["add_library(Effekseer STATIC)"]
        EffekseerSources["effekseer_public_h<br/>effekseer_h<br/>effekseer_src"]
        EffekseerFeatures["NETWORK_ENABLED<br/>BUILD_WITH_EASY_PROFILER"]
    end
    
    subgraph "Public Headers"
        PublicAPI["Effekseer.h<br/>Effekseer.Modules.h<br/>Effekseer.SIMD.h"]
        CoreHeaders["Manager.h, Effect.h<br/>Math.h, Resource.h"]
        BackendHeaders["Backend/GraphicsDevice.h<br/>Network/Server.h, Client.h"]
    end
    
    EffekseerTarget --> EffekseerSources
    EffekseerSources --> PublicAPI
    EffekseerSources --> CoreHeaders
    EffekseerSources --> BackendHeaders
```

**Sources:** [Dev/Cpp/Effekseer/CMakeLists.txt:1-229]()

### Renderer Library Dependencies

```mermaid
graph TB
    subgraph "Renderer Architecture"
        Common["EffekseerRendererCommon<br/>Base classes, utilities"]
        
        DirectRenderers["Direct API Renderers"]
        LLGIRenderers["LLGI-based Renderers"]
        
        GL["EffekseerRendererGL"]
        DX9["EffekseerRendererDX9"]
        DX11["EffekseerRendererDX11"]
        
        LLGI["EffekseerRendererLLGI"]
        DX12["EffekseerRendererDX12"]
        Metal["EffekseerRendererMetal"]
        Vulkan["EffekseerRendererVulkan"]
    end
    
    Common --> DirectRenderers
    Common --> LLGIRenderers
    
    DirectRenderers --> GL
    DirectRenderers --> DX9
    DirectRenderers --> DX11
    
    LLGIRenderers --> LLGI
    LLGI --> DX12
    LLGI --> Metal
    LLGI --> Vulkan
    
    subgraph "Material Compilers"
        MaterialGL["EffekseerMaterialCompilerGL"]
        MaterialDX["EffekseerMaterialCompilerDX9/11/12"]
        MaterialMetal["EffekseerMaterialCompilerMetal"]
    end
    
    GL --> MaterialGL
    DX9 --> MaterialDX
    DX11 --> MaterialDX
    DX12 --> MaterialDX
    Metal --> MaterialMetal
```

**Sources:** [Dev/Cpp/CMakeLists.txt:78-125](), [Dev/Cpp/EffekseerRendererCommon/CMakeLists.txt:1-102]()

## Graphics API and Platform Configuration

The build system handles multiple graphics APIs with platform-specific availability and configuration requirements.

### Graphics API Build Logic

```mermaid
graph TB
    subgraph "Platform Detection"
        WIN32Check{{"WIN32"}}
        APPLECheck{{"APPLE"}}
        UNIXCheck{{"UNIX AND NOT APPLE"}}
    end
    
    subgraph "Windows Graphics APIs"
        WinDX9["BUILD_DX9=ON"]
        WinDX11["BUILD_DX11=ON"] 
        WinDX12["BUILD_DX12=ON"]
        WinGL["BUILD_GL=ON"]
    end
    
    subgraph "macOS Graphics APIs"
        MacMetal["BUILD_METAL=ON"]
        MacGL["BUILD_GL=ON"]
    end
    
    subgraph "Linux Graphics APIs"
        LinuxGL["BUILD_GL=ON"]
        LinuxVulkan["BUILD_VULKAN=optional"]
    end
    
    WIN32Check --> WinDX9
    WIN32Check --> WinDX11
    WIN32Check --> WinDX12
    WIN32Check --> WinGL
    
    APPLECheck --> MacMetal
    APPLECheck --> MacGL
    
    UNIXCheck --> LinuxGL
    UNIXCheck --> LinuxVulkan
```

**Sources:** [CMakeLists.txt:32-46](), [Dev/Cpp/CMakeLists.txt:28-66]()

### LLGI Integration for Modern APIs

The Low Level Graphics Interface (LLGI) abstraction enables support for modern graphics APIs:

```mermaid
graph TB
    subgraph "LLGI Configuration"
        LLGICondition{{"BUILD_DX12 OR BUILD_METAL OR BUILD_VULKAN"}}
        LLGISubdir["add_subdirectory(3rdParty/LLGI)"]
        LLGIOptions["USE_CREATE_COMPILER_FUNCTION=OFF<br/>USE_THIRDPARTY_DIRECTORY=ON"]
    end
    
    subgraph "Vulkan-Specific Setup"
        VulkanEnabled{{"BUILD_VULKAN"}}
        GLSLangSetup["GLSLANG_INCLUDE_DIR configuration<br/>glslang subdirectory"]
        VulkanDefines["__EFFEKSEER_BUILD_VULKAN__"]
    end
    
    subgraph "DirectX 12 Setup"
        DX12Enabled{{"BUILD_DX12"}}
        DX12Defines["__EFFEKSEER_BUILD_DX12__"]
    end
    
    LLGICondition --> LLGISubdir
    LLGICondition --> LLGIOptions
    
    VulkanEnabled --> GLSLangSetup
    VulkanEnabled --> VulkanDefines
    
    DX12Enabled --> DX12Defines
```

**Sources:** [CMakeLists.txt:74-91](), [Dev/Cpp/CMakeLists.txt:79-95](), [CMakeLists.txt:141-171]()

## Material Compiler Build Configuration

The material compiler system generates platform-specific shader code from material descriptions.

### Material Compiler Architecture

```mermaid
graph TB
    subgraph "Material Compiler Common"
        Common["EffekseerMaterialCompilerCommon<br/>ShaderGeneratorCommon"]
        GLSLGen["EffekseerMaterialCompilerGLSLGenerator<br/>GLSL generation"]
        HLSLGen["EffekseerMaterialCompilerHLSLGenerator<br/>HLSL generation"]
    end
    
    subgraph "Platform-Specific Compilers"
        CompilerGL["EffekseerMaterialCompilerGL<br/>SHARED library"]
        CompilerDX9["EffekseerMaterialCompilerDX9<br/>SHARED library"]
        CompilerDX11["EffekseerMaterialCompilerDX11<br/>SHARED library"]
        CompilerDX12["EffekseerMaterialCompilerDX12<br/>SHARED library"]
        CompilerMetal["EffekseerMaterialCompilerMetal<br/>SHARED library"]
    end
    
    subgraph "Output Configuration"
        ToolsDir["Dev/release/tools/<br/>Runtime output directory"]
        DebugPostfix["Debug builds: .Debug postfix"]
    end
    
    Common --> GLSLGen
    Common --> HLSLGen
    
    GLSLGen --> CompilerGL
    HLSLGen --> CompilerDX9
    HLSLGen --> CompilerDX11
    HLSLGen --> CompilerDX12
    Common --> CompilerMetal
    
    CompilerGL --> ToolsDir
    CompilerDX9 --> ToolsDir
    CompilerDX11 --> ToolsDir
    CompilerDX12 --> ToolsDir
    CompilerMetal --> ToolsDir
```

**Sources:** [Dev/Cpp/EffekseerMaterialCompiler/CMakeLists.txt:1-349]()

## Build Output and Installation Configuration

The build system configures output directories and installation targets for different component types.

### Output Directory Structure

```mermaid
graph TB
    subgraph "Build Outputs"
        DevRelease["Dev/release/<br/>Main applications"]
        DevReleaseTools["Dev/release/tools/<br/>Material compilers"]
        StandardLib["lib/<br/>Static libraries"]
        StandardInclude["include/<br/>Public headers"]
    end
    
    subgraph "Component Output Mapping"
        Viewer["Viewer → Dev/release/"]
        MaterialEditor["MaterialEditor → Dev/release/"]
        MaterialCompilers["Material Compilers → Dev/release/tools/"]
        Libraries["Static Libraries → lib/"]
        Headers["Public Headers → include/"]
    end
    
    Viewer --> DevRelease
    MaterialEditor --> DevRelease
    MaterialCompilers --> DevReleaseTools
    Libraries --> StandardLib
    Headers --> StandardInclude
```

**Sources:** [Dev/Cpp/Viewer/CMakeLists.txt:262-269](), [Dev/Cpp/EffekseerMaterialEditor/CMakeLists.txt:165-167](), [Dev/Cpp/EffekseerMaterialCompiler/CMakeLists.txt:48-56]()

### CMake Export Configuration

Static libraries provide CMake export configurations for downstream consumption:

```mermaid
graph LR
    subgraph "Install Targets"
        Library["Static Library Target"]
        Headers["Public Headers"]
        Config["CMake Config"]
    end
    
    subgraph "Export Files"
        LibInstall["ARCHIVE DESTINATION lib"]
        HeaderInstall["DESTINATION include/"]
        ConfigInstall["lib/cmake/<target>-config.cmake"]
    end
    
    Library --> LibInstall
    Headers --> HeaderInstall
    Config --> ConfigInstall
    
    subgraph "Usage"
        FindPackage["find_package(Effekseer)"]
        LinkLibraries["target_link_libraries(app Effekseer)"]
    end
    
    ConfigInstall --> FindPackage
    FindPackage --> LinkLibraries
```

**Sources:** [Dev/Cpp/Effekseer/CMakeLists.txt:218-229](), [Dev/Cpp/EffekseerRendererCommon/CMakeLists.txt:91-102]()

---

# Page: Project Organization and Solution Structure

# Project Organization and Solution Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/CFlagOverrides.cmake
- Dev/Cpp/IPC/CMakeLists.txt
- Dev/Editor/CMakeLists.txt
- Dev/Editor/Effekseer.sln
- Dev/Editor/Effekseer/Effekseer.csproj
- Dev/Editor/EffekseerCore/EffekseerCore.csproj
- Dev/Editor/EffekseerCoreGUI/CMakeLists.txt
- Dev/Editor/EffekseerCoreGUI/EffekseerCoreGUI.csproj
- Dev/Editor/EffekseerLit/CMakeLists.txt
- Dev/Editor/TestCSharp/TestCSharp.csproj

</details>



## Purpose and Scope

This document describes the organization of the C# editor projects in the Effekseer codebase, including the Visual Studio solution structure, project dependencies, .NET 9.0 configuration, and NuGet package management. For information about the CMake build system that orchestrates these projects, see [CMake Build Configuration](#5.1). For testing infrastructure, see [Testing Framework and CI/CD](#5.3).

## Solution Structure

The editor environment is organized as a Visual Studio solution containing four C# projects that target .NET 9.0. The solution file is located at [Dev/Editor/Effekseer.sln:1-66]() and defines the following projects:

| Project | Type | GUID | Purpose |
|---------|------|------|---------|
| EffekseerCore | Class Library | E2495770-1734-4C77-8028-92040A1D36CB | Core data model and business logic |
| EffekseerCoreGUI | Class Library | 5F18AFCD-CD2C-4097-9806-E0C5E3FB86CB | GUI components and SWIG bindings |
| Effekseer | WinExe | 30984EBA-2329-4BAF-9E9D-88A5B62D7014 | Main editor application |
| TestCSharp | Exe | BEAAA432-CABF-496D-866C-0AE102CDAEDC | C# unit tests |

The solution supports both x64 and x86 platform configurations with Debug and Release build configurations [Dev/Editor/Effekseer.sln:22-26]().

**Sources**: [Dev/Editor/Effekseer.sln:1-66]()

## Project Dependency Graph

```mermaid
graph TB
    subgraph "Editor Solution"
        Effekseer["Effekseer.exe<br/>(Main Application)"]
        EffekseerCore["EffekseerCore.dll<br/>(Data Model & Logic)"]
        EffekseerCoreGUI["EffekseerCoreGUI.dll<br/>(GUI Components)"]
        TestCSharp["TestCSharp.exe<br/>(Unit Tests)"]
    end
    
    subgraph "Native Dependencies"
        Viewer["Viewer.dll<br/>(C++ Native Library)"]
    end
    
    subgraph "NuGet Packages"
        IronPython["IronPython 2.7.9"]
        NewtonsoftJson["Newtonsoft.Json 13.0.1"]
        MSCSharp["Microsoft.CSharp 4.7.0"]
        DynamicLanguageRuntime["DynamicLanguageRuntime 1.2.2"]
    end
    
    Effekseer -->|ProjectReference| EffekseerCore
    Effekseer -->|ProjectReference| EffekseerCoreGUI
    Effekseer -->|ProjectDependency| Viewer
    
    EffekseerCoreGUI -->|ProjectReference| EffekseerCore
    EffekseerCoreGUI -->|Link| Viewer
    
    TestCSharp -->|ProjectReference| Effekseer
    TestCSharp -->|ProjectReference| EffekseerCore
    TestCSharp -->|ProjectReference| EffekseerCoreGUI
    
    EffekseerCore -->|PackageReference| IronPython
    EffekseerCore -->|PackageReference| NewtonsoftJson
    EffekseerCore -->|PackageReference| MSCSharp
    EffekseerCore -->|PackageReference| DynamicLanguageRuntime
    
    Effekseer -->|PackageReference| NewtonsoftJson
    Effekseer -->|PackageReference| MSCSharp
    
    EffekseerCoreGUI -->|PackageReference| NewtonsoftJson
    EffekseerCoreGUI -->|PackageReference| DynamicLanguageRuntime
    
    TestCSharp -->|PackageReference| NewtonsoftJson
    TestCSharp -->|PackageReference| MSCSharp
```

The dependency graph shows a three-tier architecture where `Effekseer.exe` depends on both library projects, `EffekseerCoreGUI` depends on `EffekseerCore`, and both GUI projects link to the native `Viewer.dll` for rendering functionality. The explicit `ProjectDependencies` section in [Dev/Editor/Effekseer.sln:9-11]() ensures that the native Viewer library is built before the editor application.

**Sources**: [Dev/Editor/Effekseer.sln:9-17](), [Dev/Editor/Effekseer/Effekseer.csproj:24-27](), [Dev/Editor/EffekseerCore/EffekseerCore.csproj:13-19](), [Dev/Editor/EffekseerCoreGUI/EffekseerCoreGUI.csproj:13-15]()

## EffekseerCore Project

The `EffekseerCore` project serves as the foundational data model and business logic layer. It is compiled as a shared library (`EffekseerCore.dll`) that outputs to the `Dev/release` directory.

### Project Configuration

```mermaid
graph LR
    subgraph "EffekseerCore.csproj Properties"
        TargetFramework["TargetFramework<br/>net9.0"]
        AllowUnsafe["AllowUnsafeBlocks<br/>true"]
        Platform["Platforms<br/>x64"]
        OutputPath["OutputPath<br/>../../release"]
        AssemblyName["AssemblyName<br/>EffekseerCore"]
        DefineConstants["DefineConstants<br/>SCRIPT_ENABLED<br/>DOTNET_STARNDARD"]
    end
```

Key configuration properties from [Dev/Editor/EffekseerCore/EffekseerCore.csproj:3-11]():

- **TargetFramework**: `net9.0` - Uses .NET 9.0 runtime
- **AllowUnsafeBlocks**: `true` - Enables unsafe code for P/Invoke interop
- **Platforms**: `x64` - 64-bit only builds
- **OutputPath**: `../../release` - Outputs directly to release folder without framework subdirectory
- **DefineConstants**: `SCRIPT_ENABLED;DOTNET_STARNDARD` - Conditional compilation symbols

### Source Organization

The CMake configuration at [Dev/Editor/CMakeLists.txt:9-34]() organizes source files into logical groups:

| Directory | Purpose |
|-----------|---------|
| `EffekseerCore/*.cs` | Core classes and interfaces |
| `Binary/*.cs`, `Binary/RenderData/*.cs` | Binary serialization and export |
| `Command/*.cs` | Command pattern for undo/redo |
| `Data/*.cs`, `Data/Group/*.cs`, `Data/Value/*.cs` | Node data structures and value types |
| `Exporter/*.cs` | Effect export pipeline |
| `InternalScript/*.cs`, `Script/*.cs` | Python scripting integration |
| `IO/*.cs` | File I/O and resource loading |
| `Utils/*.cs` | Utility classes |
| `Localization/*.cs` | Internationalization support |

### NuGet Dependencies

The project references three key packages [Dev/Editor/EffekseerCore/EffekseerCore.csproj:16-18]():

1. **IronPython 2.7.9**: Provides Python scripting support for procedural effect generation
2. **Newtonsoft.Json 13.0.1**: JSON serialization for project files and settings
3. **Microsoft.CSharp 4.7.0**: Dynamic language runtime support

**Sources**: [Dev/Editor/EffekseerCore/EffekseerCore.csproj:1-21](), [Dev/Editor/CMakeLists.txt:9-66]()

## EffekseerCoreGUI Project

The `EffekseerCoreGUI` project contains GUI components and SWIG-generated bindings that bridge C# to the native C++ viewer library. It depends on `EffekseerCore` and links to `Viewer.dll`.

### Project Structure

```mermaid
graph TB
    subgraph "EffekseerCoreGUI Source Files"
        Root["Root Directory<br/>*.cs"]
        Swig["swig/<br/>(SWIG bindings)"]
        Configs["Configs/<br/>(Configuration)"]
        GUI["GUI/<br/>(UI components)"]
        BindableComponent["GUI/BindableComponent/<br/>(Data binding)"]
        Dialog["GUI/Dialog/<br/>(Dialogs)"]
        Dock["GUI/Dock/<br/>(Dockable panels)"]
        Menu["GUI/Menu/<br/>(Menu system)"]
        IO["IO/<br/>(File operations)"]
        Plugin["Plugin/<br/>(Plugin system)"]
        Process["Process/<br/>(Process management)"]
        Utils["Utils/<br/>(Utilities)"]
        MQO["IO/mqoToEffekseerModelConverter/<br/>(MQO model import)"]
    end
    
    Swig -.->|"P/Invoke to"| ViewerDLL["Viewer.dll<br/>(Native C++)"]
    GUI --> BindableComponent
    GUI --> Dialog
    GUI --> Dock
    GUI --> Menu
    IO --> MQO
```

The file structure is defined in [Dev/Editor/EffekseerCoreGUI/CMakeLists.txt:4-21]() and includes SWIG-generated bindings in the `swig/` directory that provide the interface to native rendering functions.

### Dependencies and Linkage

The project configuration at [Dev/Editor/EffekseerCoreGUI/EffekseerCoreGUI.csproj:13-15]() establishes a project reference to `EffekseerCore`, while the CMake configuration at [Dev/Editor/EffekseerCoreGUI/CMakeLists.txt:49]() adds linkage to both `EffekseerCore` and the native `Viewer` library:

```
target_link_libraries(EffekseerCoreGUI PRIVATE EffekseerCore Viewer)
```

**Sources**: [Dev/Editor/EffekseerCoreGUI/EffekseerCoreGUI.csproj:1-17](), [Dev/Editor/EffekseerCoreGUI/CMakeLists.txt:1-50]()

## Effekseer Main Application

The `Effekseer` project is the primary executable that provides the effect editor user interface. It is configured as a Windows application (`WinExe`) and outputs as `Effekseer.exe`.

### Application Properties

Key properties from [Dev/Editor/Effekseer/Effekseer.csproj:3-15]():

```mermaid
graph TB
    subgraph "Effekseer.csproj Configuration"
        OutputType["OutputType: WinExe<br/>(Windows GUI application)"]
        TargetFramework["TargetFramework: net9.0"]
        StartupObject["StartupObject: Effekseer.Program"]
        AssemblyName["AssemblyName: Effekseer"]
        ApplicationIcon["ApplicationIcon: icon.ico"]
        DefineConstants["DefineConstants:<br/>SCRIPT_ENABLED<br/>DOTNET_STARNDARD"]
        AllowUnsafeBlocks["AllowUnsafeBlocks: true"]
    end
```

The `StartupObject` property specifies `Effekseer.Program` as the entry point, which must contain a `Main()` method. The `ApplicationIcon` property embeds the editor's icon into the executable.

### Source Organization

The application sources are organized into functional areas [Dev/Editor/CMakeLists.txt:72-85]():

| Directory | Purpose |
|-----------|---------|
| `Effekseer/*.cs` | Main application logic and initialization |
| `Effekseer/Data/*.cs` | Application-specific data structures |
| `Effekseer/GUI/*.cs` | Main window and UI framework |
| `Effekseer/GUI/Dock/*.cs` | Dockable panel implementations (node tree, properties, etc.) |
| `Effekseer/GUI/Menu/*.cs` | Menu bar and menu item handlers |
| `Effekseer/Properties/*.cs` | Assembly metadata and settings |
| `Effekseer/Utils/*.cs` | Application utilities |

### Build Dependencies

The project declares explicit dependencies in [Dev/Editor/CMakeLists.txt:100-102]():

```
add_dependencies(EffekseerEditor EffekseerCore Viewer EffekseerCoreGUI)
target_link_libraries(EffekseerEditor PRIVATE EffekseerCore Viewer EffekseerCoreGUI)
```

This ensures the native `Viewer` library and both C# libraries are built before the main application, and establishes the linkage for the final executable.

**Sources**: [Dev/Editor/Effekseer/Effekseer.csproj:1-29](), [Dev/Editor/CMakeLists.txt:72-128]()

## TestCSharp Project

The `TestCSharp` project provides unit testing for the C# editor components. It is configured as a console application that depends on all three main projects.

### Configuration

From [Dev/Editor/TestCSharp/TestCSharp.csproj:3-14]():

- **OutputType**: `Exe` (console application)
- **TargetFramework**: `net9.0`
- **StartupObject**: `TestCSharp.Program`
- **AssemblyName**: `Effekseer` (note: same assembly name as main editor)

The project references all three editor assemblies [Dev/Editor/TestCSharp/TestCSharp.csproj:23-27]():

```xml
<ProjectReference Include="..\Effekseer\Effekseer.csproj" />
<ProjectReference Include="..\EffekseerCore\EffekseerCore.csproj" />
<ProjectReference Include="..\EffekseerCoreGUI\EffekseerCoreGUI.csproj" />
```

This allows tests to exercise functionality across all layers of the editor stack. The CMake configuration conditionally includes this project when `BUILD_TEST` is enabled [Dev/Editor/CMakeLists.txt:130-164]().

**Sources**: [Dev/Editor/TestCSharp/TestCSharp.csproj:1-29](), [Dev/Editor/CMakeLists.txt:130-164]()

## Build Output Configuration

All projects share a unified build output configuration that simplifies deployment and reduces path complexity.

### Output Path Strategy

```mermaid
graph TB
    subgraph "Build Output Configuration"
        ProjectRoot["Project Root<br/>(Dev/Editor/)"]
        ReleaseDir["Output Directory<br/>(Dev/release/)"]
        
        EffekseerCore["EffekseerCore.dll"]
        EffekseerCoreGUI["EffekseerCoreGUI.dll"]
        Effekseer["Effekseer.exe"]
        TestCSharp["Effekseer.TestCSharp.exe"]
        ViewerDLL["Viewer.dll<br/>(Native)"]
    end
    
    ProjectRoot -->|"OutputPath: ../../release"| ReleaseDir
    ReleaseDir --> EffekseerCore
    ReleaseDir --> EffekseerCoreGUI
    ReleaseDir --> Effekseer
    ReleaseDir --> TestCSharp
    ReleaseDir --> ViewerDLL
```

Each project specifies the same output configuration:

- **OutputPath**: `../../release` (relative to project directory)
- **AppendTargetFrameworkToOutputPath**: `false` - Prevents creating `net9.0/` subdirectory

This is consistently set across all projects:
- [Dev/Editor/EffekseerCore/EffekseerCore.csproj:7-8]()
- [Dev/Editor/EffekseerCoreGUI/EffekseerCoreGUI.csproj:7-8]()
- [Dev/Editor/Effekseer/Effekseer.csproj:9-10]()
- [Dev/Editor/TestCSharp/TestCSharp.csproj:9-10]()

The unified output directory simplifies runtime dependencies, as all assemblies and the native viewer library are in the same directory, eliminating the need for complex assembly probing paths.

**Sources**: [Dev/Editor/EffekseerCore/EffekseerCore.csproj:7-8](), [Dev/Editor/EffekseerCoreGUI/EffekseerCoreGUI.csproj:7-8](), [Dev/Editor/Effekseer/Effekseer.csproj:9-10]()

## CMake Integration with C# Projects

The editor uses CMake to orchestrate C# project builds alongside the C++ runtime and viewer libraries. This provides cross-platform build configuration and integration with the broader Effekseer build system.

### C# Language Support

The root CMake file enables C# as a supported language [Dev/Editor/CMakeLists.txt:1]():

```cmake
enable_language(CSharp)
cmake_minimum_required(VERSION 3.23)
```

CMake 3.23 or higher is required for proper C# project support. The CMake configuration generates Visual Studio solution files that can also be built directly using MSBuild or `dotnet build`.

### Project Declaration Pattern

Each C# project follows a consistent declaration pattern. For example, the EffekseerCore library is defined at [Dev/Editor/CMakeLists.txt:36-66]():

```cmake
add_library(EffekseerCore SHARED ${files_core})

set_target_properties(EffekseerCore PROPERTIES 
    DOTNET_SDK "Microsoft.NET.Sdk"
    DOTNET_TARGET_FRAMEWORK "net9.0"
)

set_property(TARGET EffekseerCore PROPERTY VS_GLOBAL_AllowUnsafeBlocks "true")
set_property(TARGET EffekseerCore PROPERTY VS_GLOBAL_AppendTargetFrameworkToOutputPath "false")
set_property(TARGET EffekseerCore PROPERTY VS_GLOBAL_DefineConstants "SCRIPT_ENABLED;")

set_target_properties(
  EffekseerCore
  PROPERTIES VS_DOTNET_REFERENCES
    "System;System.Xml;System.Xml.Linq;System.IO.Compression;System.IO.Compression.FileSystem"
)

set_property(
  TARGET EffekseerCore
  PROPERTY VS_PACKAGE_REFERENCES
    "Newtonsoft.Json_13.0.1;DynamicLanguageRuntime_1.2.2;IronPython_2.7.9"
)
```

### CMake Project Hierarchy

```mermaid
graph TB
    RootCMake["Dev/Editor/CMakeLists.txt<br/>(Root C# Build)"]
    CoreGUICMake["Dev/Editor/EffekseerCoreGUI/CMakeLists.txt"]
    LitCMake["Dev/Editor/EffekseerLit/CMakeLists.txt"]
    
    RootCMake -->|"Defines"| EffekseerCore["EffekseerCore<br/>(Library Target)"]
    RootCMake -->|"add_subdirectory"| CoreGUICMake
    RootCMake -->|"add_subdirectory"| LitCMake
    RootCMake -->|"Defines"| EffekseerEditor["EffekseerEditor<br/>(Executable Target)"]
    RootCMake -->|"Defines if BUILD_TEST"| TestCSharp["TestCSharp<br/>(Test Target)"]
    
    CoreGUICMake -->|"Defines"| EffekseerCoreGUI["EffekseerCoreGUI<br/>(Library Target)"]
    LitCMake -->|"Defines"| EffekseerEditorLit["EffekseerEditorLit<br/>(Minimal Editor)"]
    
    EffekseerEditor -.->|"add_dependencies"| EffekseerCore
    EffekseerEditor -.->|"add_dependencies"| Viewer["Viewer<br/>(Native C++)"]
    EffekseerEditor -.->|"add_dependencies"| EffekseerCoreGUI
```

The root CMakeLists.txt at [Dev/Editor/CMakeLists.txt:1-168]() defines the core library and main editor, then includes subdirectories for EffekseerCoreGUI [Dev/Editor/CMakeLists.txt:69]() and EffekseerLit [Dev/Editor/CMakeLists.txt:166](). The `add_dependencies` calls at [Dev/Editor/CMakeLists.txt:100]() ensure correct build order.

### Visual Studio Properties Mapping

CMake sets Visual Studio-specific properties using the `VS_GLOBAL_` prefix. These properties map directly to `.csproj` MSBuild properties:

| CMake Property | MSBuild Property | Purpose |
|----------------|------------------|---------|
| `VS_GLOBAL_AllowUnsafeBlocks` | `<AllowUnsafeBlocks>` | Enable unsafe code blocks |
| `VS_GLOBAL_AppendTargetFrameworkToOutputPath` | `<AppendTargetFrameworkToOutputPath>` | Flat output directory |
| `VS_GLOBAL_DefineConstants` | `<DefineConstants>` | Conditional compilation symbols |
| `VS_GLOBAL_OutputType` | `<OutputType>` | WinExe, Exe, or Library |
| `VS_GLOBAL_ApplicationIcon` | `<ApplicationIcon>` | Executable icon path |
| `VS_GLOBAL_GenerateDependencyFile` | `<GenerateDependencyFile>` | deps.json generation |

The `DOTNET_TARGET_FRAMEWORK` property specifically targets .NET 9.0 across all projects, ensuring consistent runtime requirements.

**Sources**: [Dev/Editor/CMakeLists.txt:1-168](), [Dev/Editor/EffekseerCoreGUI/CMakeLists.txt:1-50](), [Dev/Editor/EffekseerLit/CMakeLists.txt:1-48]()

## Platform-Specific Configuration

### Runtime Library Selection

The build system provides control over the MSVC runtime library linkage through the `EFK_USE_MSVC_RUNTIME_LIBRARY_DLL` option, configured in [Dev/CFlagOverrides.cmake:11-26]():

```cmake
if(DEFINED EFK_USE_MSVC_RUNTIME_LIBRARY_DLL AND EFK_USE_MSVC_RUNTIME_LIBRARY_DLL)
  set(_EFK_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>DLL")
else()
  set(_EFK_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")
endif()

set(CMAKE_MSVC_RUNTIME_LIBRARY "${_EFK_MSVC_RUNTIME_LIBRARY}" CACHE STRING "MSVC runtime library" FORCE)
```

This affects the native C++ components (Viewer.dll) that the C# projects depend on. By default, the static runtime (`/MT`, `/MTd`) is used to reduce deployment dependencies.

### Platform Constraints

All C# projects are configured for x64 only [Dev/Editor/Effekseer/Effekseer.csproj:4](), [Dev/Editor/EffekseerCore/EffekseerCore.csproj:6](). The platform configuration is set in the solution file [Dev/Editor/Effekseer.sln:22-26]():

```
GlobalSection(SolutionConfigurationPlatforms) = preSolution
    Debug|x64 = Debug|x64
    Debug|x86 = Debug|x86
    Release|x64 = Release|x64
    Release|x86 = Release|x86
EndGlobalSection
```

However, individual project configurations only build for x64 [Dev/Editor/Effekseer.sln:37-43](). The x86 configuration is present in the solution for legacy compatibility but is not actively built.

**Sources**: [Dev/CFlagOverrides.cmake:11-26](), [Dev/Editor/Effekseer.sln:22-58]()

## NuGet Package Management

### Package Dependencies Matrix

The following table summarizes NuGet package usage across the editor projects:

| Package | Version | EffekseerCore | EffekseerCoreGUI | Effekseer | TestCSharp |
|---------|---------|---------------|------------------|-----------|------------|
| Newtonsoft.Json | 13.0.1 | ✓ | ✓ | ✓ | ✓ |
| Microsoft.CSharp | 4.7.0 | ✓ | | ✓ | ✓ |
| IronPython | 2.7.9 | ✓ | | | |
| DynamicLanguageRuntime | 1.2.2 | ✓ | ✓ | | |

**Newtonsoft.Json** is used universally for JSON serialization of project files, settings, and data interchange. **Microsoft.CSharp** provides dynamic language features. **IronPython** enables Python scripting in the editor core, while **DynamicLanguageRuntime** supports IronPython's runtime requirements.

### CMake Package Reference Syntax

CMake specifies NuGet packages using the `VS_PACKAGE_REFERENCES` property with version suffixes [Dev/Editor/CMakeLists.txt:61-65]():

```cmake
set_property(
  TARGET EffekseerCore
  PROPERTY VS_PACKAGE_REFERENCES
    "Newtonsoft.Json_13.0.1;DynamicLanguageRuntime_1.2.2;IronPython_2.7.9"
)
```

This translates to `<PackageReference>` elements in the generated `.csproj` files during Visual Studio project generation.

**Sources**: [Dev/Editor/EffekseerCore/EffekseerCore.csproj:16-18](), [Dev/Editor/Effekseer/Effekseer.csproj:20-21](), [Dev/Editor/CMakeLists.txt:61-65]()

## Conditional Compilation Symbols

All C# projects define consistent preprocessor symbols that enable conditional compilation across the codebase.

### Standard Definitions

```mermaid
graph LR
    subgraph "DefineConstants"
        SCRIPT_ENABLED["SCRIPT_ENABLED<br/>(Enable Python scripting)"]
        DOTNET_STANDARD["DOTNET_STARNDARD<br/>(Note: typo in original)"]
        TRACE["TRACE<br/>(Enable diagnostic tracing)"]
    end
```

The symbols are defined in each project:
- **SCRIPT_ENABLED**: Enables IronPython scripting features [Dev/Editor/EffekseerCore/EffekseerCore.csproj:10]()
- **DOTNET_STARNDARD**: Intended to mark .NET Standard compatibility (note: contains typo "STARNDARD") [Dev/Editor/Effekseer/Effekseer.csproj:8]()
- **TRACE**: Enables trace-level diagnostics in debug and release builds [Dev/Editor/Effekseer/Effekseer.csproj:8]()

These symbols are consistently set across all projects using both the `<DefineConstants>` MSBuild property and CMake's `VS_GLOBAL_DefineConstants` property [Dev/Editor/CMakeLists.txt:47-49]():

```cmake
set_property(TARGET EffekseerCore PROPERTY VS_GLOBAL_DefineConstants "SCRIPT_ENABLED;")
target_compile_definitions(EffekseerCore PRIVATE SCRIPT_ENABLED)
```

**Sources**: [Dev/Editor/Effekseer/Effekseer.csproj:8-13](), [Dev/Editor/EffekseerCore/EffekseerCore.csproj:10](), [Dev/Editor/CMakeLists.txt:47-49]()

---

# Page: Testing Framework and CI/CD

# Testing Framework and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- Dev/CMakeLists.txt
- Dev/Cpp/3rdParty/flatbuffers/include/flatbuffers/stl_emulation.h
- Dev/Cpp/EditorCommon/GUI/MainWindow.cpp
- Dev/Cpp/Test/Runtime/RuntimeTest.cpp
- Dev/Cpp/Test/main.cpp
- Dev/Cpp/Viewer/DynamicLinkLibrary.h
- Dev/Editor/EffekseerCore/Core.cs
- Dev/Editor/EffekseerCore/packages.config
- Dev/build.Linux.sh
- Dev/clean.sh
- Docker/Ubuntu/Dockerfile
- LICENSE_TOOL
- README.md
- Tool/EffekseerLauncher/build_windows.bat
- build.py
- docs/Development/HowToBuild.md
- release_tool.py

</details>



Effekseer's testing infrastructure validates the C++ runtime engine across six graphics APIs (DirectX 9/11/12, OpenGL, Vulkan, Metal) and three platforms (Windows, macOS, Linux). The system uses platform abstraction classes (`EffectPlatform*`) for cross-API testing, screenshot-based visual regression validation, and GitHub Actions for automated builds and deployment.

For CMake build configuration, see [5.1 CMake Build Configuration](#5.1).

## GitHub Actions CI/CD Pipeline

The workflow file `.github/workflows/build.yml` defines four job types that execute based on trigger events (push to master/15x/16x/17x branches, pull requests, or GitHub releases).

**GitHub Actions CI/CD Workflow**

```mermaid
graph TB
    subgraph "Event Triggers"
        ReleaseTrigger["on.release<br/>types: published"]
        PushTrigger["on.push<br/>branches: master, 15x, 16x, 17x"]
        PRTrigger["on.pull_request"]
    end
    
    subgraph "Job: win_x86_build"
        WinX86CMake["cmake -A Win32<br/>-DBUILD_VIEWER=ON<br/>-DBUILD_TEST=ON"]
        WinX86Build["cmake --build<br/>--config Release"]
    end
    
    subgraph "Job: tests"
        TestsBuildPy["python build.py from_ci"]
        TestsCppExe["TestCpp.exe"]
        TestsScreenshot["test_screenshot.py"]
        TestsArtifact["Upload Test Artifacts"]
    end
    
    subgraph "Job: Build (Matrix)"
        MatrixOS["matrix: linux, windows_x64, mac"]
        MatrixBuildPy["python build.py"]
        MatrixReleaseCpp["release_cpp.py<br/>(windows_x64 only)"]
        MatrixReleaseTool["release_tool.py"]
        MatrixArtifacts["Upload Artifacts"]
    end
    
    subgraph "Job: Deploy"
        DeployDownload["Download All Artifacts"]
        DeployZip["Zip Artifacts"]
        DeployGitHub["Upload to GitHub Release<br/>(on release trigger only)"]
    end
    
    PushTrigger --> WinX86CMake
    PushTrigger --> TestsBuildPy
    PushTrigger --> MatrixBuildPy
    PRTrigger --> MatrixBuildPy
    ReleaseTrigger --> MatrixBuildPy
    
    WinX86CMake --> WinX86Build
    
    TestsBuildPy --> TestsCppExe
    TestsCppExe --> TestsScreenshot
    TestsScreenshot --> TestsArtifact
    
    MatrixBuildPy --> MatrixReleaseCpp
    MatrixBuildPy --> MatrixReleaseTool
    MatrixReleaseCpp --> MatrixArtifacts
    MatrixReleaseTool --> MatrixArtifacts
    
    TestsArtifact --> DeployDownload
    MatrixArtifacts --> DeployDownload
    DeployDownload --> DeployZip
    DeployZip --> DeployGitHub
```

### Job Definitions

| Job Name | Runs On | Purpose | Key Steps |
|----------|---------|---------|-----------|
| `win_x86_build` | windows-2022 | Validate x86 compilation | CMake configure (Win32), build Release |
| `tests` | windows-2022 | Execute runtime and screenshot tests | `build.py from_ci`, `TestCpp.exe`, `test_screenshot.py` |
| `Build` | Matrix (ubuntu-22.04, windows-2022, macos-14) | Multi-platform release builds | `build.py`, packaging scripts |
| `Deploy` | ubuntu-latest | Aggregate artifacts, deploy to releases | Download artifacts, create zips, GitHub release upload |

The `FROM_CI` CMake option is set by the `tests` job to enable CI-specific behavior. The `Build` job matrix produces platform-specific artifacts: `Effekseer180Beta2Win`, `Effekseer180Beta2Linux`, `Effekseer180Beta2Mac`, and `EffekseerForCpp180Beta2`.

Sources: [.github/workflows/build.yml:1-252]()

## Runtime Test Framework Architecture

The test framework in `Dev/Cpp/Test/` provides platform abstraction classes (`EffectPlatform*`) that encapsulate graphics API initialization, effect playback, and screenshot capture. Test functions instantiate these platforms and execute validation logic.

**Runtime Test System Structure**

```mermaid
graph TB
    subgraph "Test Execution [main.cpp]"
        MainEntry["main(argc, argv)"]
        SetLogger["Effekseer::SetLogger()"]
        ParseArg["TestHelper::ParseArg()"]
        RunTests["TestHelper::Run()"]
    end
    
    subgraph "Platform Abstractions [Runtime/EffectPlatform*.h]"
        BasePlatform["EffectPlatform<br/>(Abstract Base)"]
        PlatformDX9["EffectPlatformDX9"]
        PlatformDX11["EffectPlatformDX11"]
        PlatformDX12["EffectPlatformDX12"]
        PlatformGL["EffectPlatformGL"]
        PlatformVulkan["EffectPlatformVulkan"]
        PlatformMetal["EffectPlatformMetal"]
    end
    
    subgraph "Test Functions [Runtime/RuntimeTest.cpp]"
        DeviceLostTest["BasicRuntimeDeviceLostTest()"]
        StartFrameTest["StartingFrameTest()"]
        UpdateHandleTest["UpdateHandleTest()"]
        PlaybackSpeedTest["PlaybackSpeedTest()"]
        RandomSeedTest["PlaybackRandomSeedTest()"]
        MassPlayTest["MassPlayTest()"]
        ReloadTest["ReloadTest()"]
        UpdateToMoveTest["UpdateToMoveTest()"]
        InstanceDisposeTest["InstanceDisposeTest()"]
        DX11DeferredTest["DX11DefferedContextTest()"]
        ProceduralCacheTest["ProceduralModelCacheTest()"]
        CullingTest["CullingTest()"]
        RenderLimitTest["RenderLimitTest()"]
        SRGBLinearTest["SRGBLinearTest()"]
        LODsTest["LODsTest()"]
    end
    
    subgraph "Test Registration [RuntimeTest.cpp:904-951]"
        RegMacro["TestRegister<br/>(Class Template)"]
    end
    
    MainEntry --> SetLogger
    SetLogger --> ParseArg
    ParseArg --> RunTests
    
    BasePlatform --> PlatformDX9
    BasePlatform --> PlatformDX11
    BasePlatform --> PlatformDX12
    BasePlatform --> PlatformGL
    BasePlatform --> PlatformVulkan
    BasePlatform --> PlatformMetal
    
    RunTests --> DeviceLostTest
    RunTests --> StartFrameTest
    RunTests --> UpdateHandleTest
    
    DeviceLostTest --> PlatformDX9
    StartFrameTest --> PlatformDX11
    UpdateHandleTest --> PlatformGL
    RenderLimitTest --> PlatformDX11
    RenderLimitTest --> PlatformVulkan
    RenderLimitTest --> PlatformDX12
    RenderLimitTest --> PlatformGL
    RenderLimitTest --> PlatformMetal
    
    RegMacro -.registers.-> DeviceLostTest
    RegMacro -.registers.-> StartFrameTest
    RegMacro -.registers.-> UpdateHandleTest
```

### Platform Abstraction Classes

Each `EffectPlatform*` class implements:
- `Initialize(EffectPlatformInitializingParameter)`: Create graphics device and Effekseer manager
- `Play(path)`: Load and play an effect file (.efk or .efkefc)
- `Update()`: Advance simulation and render frame
- `TakeScreenshot(filename)`: Capture framebuffer to PNG
- `GetManager()`: Return Effekseer::Manager instance

Platform-specific implementations are selected via preprocessor conditionals:

```cpp
#ifdef _WIN32
    auto platform = std::make_shared<EffectPlatformDX11>();
#elif defined(__APPLE__)
    auto platform = std::make_shared<EffectPlatformMetal>();
#else
    auto platform = std::make_shared<EffectPlatformGL>();
#endif
```

The `__FROM_CI__` macro gates resource-intensive tests to avoid timeouts in CI environments.

Sources: [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:1-18](), [Dev/Cpp/Test/main.cpp:16-44]()

## Test Execution Flow

The `tests` job in GitHub Actions executes the complete test suite including C++ runtime tests and screenshot validation.

**Test Execution Pipeline**

```mermaid
graph LR
    subgraph "build.py [build.py:114-178]"
        BuildPyEntry["main()"]
        CMakeConfigure["cmake -A x64<br/>-DBUILD_TEST=ON<br/>suffix: -D FROM_CI=ON"]
        CMakeBuild["cmake --build<br/>--config Release"]
        DotnetPublish["dotnet publish<br/>Effekseer.csproj"]
    end
    
    subgraph "TestCpp.exe [build/Dev/Cpp/Test/Release/]"
        TestCppMain["main(argc, argv)"]
        TestRunner["TestHelper::Run(parsed)"]
        RuntimeTests["RuntimeTest functions<br/>(see Test Categories)"]
        TakeScreenshots["platform->TakeScreenshot()"]
    end
    
    subgraph "test_screenshot.py [Script/]"
        ScreenPy["unittest.main()"]
        CompareImages["Compare generated vs reference"]
        ReportDiffs["Report visual regressions"]
    end
    
    BuildPyEntry --> CMakeConfigure
    CMakeConfigure --> CMakeBuild
    CMakeBuild --> DotnetPublish
    CMakeBuild --> TestCppMain
    
    TestCppMain --> TestRunner
    TestRunner --> RuntimeTests
    RuntimeTests --> TakeScreenshots
    
    TakeScreenshots --> ScreenPy
    ScreenPy --> CompareImages
    CompareImages --> ReportDiffs
```

The `build.py` script accepts `from_ci` as a command-line argument, which sets `FROM_CI=ON` in the CMake configuration. This enables CI-specific test behavior. After building, the workflow navigates to `build/Dev/Cpp/Test/Release/` to execute `TestCpp.exe`, then runs `python Script/test_screenshot.py` to validate rendered output.

Sources: [build.py:114-153](), [.github/workflows/build.yml:74-92](), [Dev/Cpp/Test/main.cpp:16-44]()

## Platform-Specific Test Execution

Test functions use conditional compilation to select appropriate graphics APIs based on the build platform. The `__FROM_CI__` macro gates expensive multi-API tests.

### API Availability by Platform

| Platform | Compiled APIs | Default Test API | Full Multi-API Tests |
|----------|---------------|------------------|---------------------|
| Windows | DX9, DX11, DX12, OpenGL, Vulkan | DX11 | All APIs (when `!__FROM_CI__`) |
| macOS | Metal, OpenGL | Metal | Metal + OpenGL (when `!__FROM_CI__`) |
| Linux | OpenGL, Vulkan | OpenGL | OpenGL + Vulkan (when `!__FROM_CI__`) |

### Conditional Compilation Patterns

Test functions select platforms using preprocessor directives:

```cpp
// Simple single-API test
srand(0);
#ifdef _WIN32
    auto platform = std::make_shared<EffectPlatformDX11>();
#else
    auto platform = std::make_shared<EffectPlatformGL>();
#endif
```

Multi-API tests iterate over all available platforms:

```cpp
#if !defined(__FROM_CI__)
    #ifdef _WIN32
        // Test DX9, DX11, DX12, GL
    #elif defined(__APPLE__)
        // Test Metal, GL
    #else
        // Test GL, Vulkan
    #endif
#endif
```

Platform-specific tests like `BasicRuntimeDeviceLostTest()` (device loss) and `DX11DefferedContextTest()` (deferred context) only compile on Windows.

Sources: [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:67-89](), [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:490-527](), [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:622-702]()

## Test Function Categories

`RuntimeTest.cpp` defines 15 test functions registered via `TestRegister` template instances. Each test validates specific engine behavior.

### Test Function Reference

| Function | Lines | Purpose | Effect Files Used |
|----------|-------|---------|-------------------|
| `BasicRuntimeDeviceLostTest` | 25-65 | DirectX device loss/fullscreen switching | SimpleLaser.efk, Model_Parameters1.efk, ProcedualModel01.efkefc |
| `StartingFrameTest` | 67-89 | Effect playback starting at frame 30 | SimpleLaser.efk |
| `UpdateHandleTest` | 91-198 | Instance lifecycle with/without handle updates | SimpleLaser.efk, Ribbon_Parameters1.efk, Parents1.efk, DestroyWhenNoMoreChildren.efkefc |
| `PlaybackSpeedTest` | 200-249 | Playback speed modification (0.5x) | SimpleLaser.efk |
| `PlaybackRandomSeedTest` | 251-298 | Random seed control | SimpleLaser.efk |
| `MassPlayTest` | 300-368 | High instance count stress testing | SimpleLaser.efk, DestroyWhenNoMoreChildren.efkefc |
| `ReloadTest` | 370-411 | Hot-reloading effects at runtime | SimpleLaser.efk |
| `UpdateToMoveTest` | 413-466 | `UpdateHandleToMoveToFrame()` functionality | SimpleLaser.efk |
| `InstanceDisposeTest` | 468-527 | Resource cleanup across all platforms | Model_Parameters1.efk |
| `CustomAllocatorTest` | 529-542 | Custom STL allocator validation | N/A (data structure test) |
| `DX11DefferedContextTest` | 544-565 | DirectX 11 deferred context support | SimpleLaser.efk |
| `ProceduralModelCacheTest` | 567-590 | Procedural model caching | ProcedualModel01.efkefc, ProcedualModel02.efkefc |
| `CullingTest` | 592-619 | Effect culling behavior | Sphere.efkefc |
| `RenderLimitTest` | 621-702 | Renderer resource limit handling | Multiple effect files |
| `SRGBLinearTest` | 704-848 | sRGB/linear color space handling | 10+ test effects |
| `LODsTest` | 850-900 | Level-of-detail distance transitions | SimpleLODs.efkefc |

### Test Registration

Tests register themselves at static initialization via the `TestRegister` template:

```cpp
TestRegister Runtime_UpdateHandleTest("Runtime.UpdateHandleTest", []() -> void
    { UpdateHandleTest(); });
```

The test runner (`TestHelper::Run()`) invokes registered tests matching command-line filter arguments.

### Screenshot Validation

Tests call `platform->TakeScreenshot(filename)` to generate reference images. The Python script `test_screenshot.py` compares these against baseline images to detect rendering regressions. Screenshot tests execute for each graphics API, generating platform-specific baselines (e.g., `SL_SimpleLaser_DX11.png`, `SL_SimpleLaser_GL.png`).

Sources: [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:25-951](), [.github/workflows/build.yml:90-92]()

## Artifact Generation and Deployment

The CI/CD system produces several types of build artifacts:

- **Runtime SDK** (`EffekseerForCpp`): Headers and libraries for C++ integration
- **Editor Tools** (`EffekseerTool`): Complete editor applications for each platform  
- **Test Results**: Screenshot comparisons and execution logs

The `Deploy` job aggregates artifacts from all platform builds and publishes them to GitHub Releases for tagged versions, ensuring synchronized multi-platform releases.

Sources: [.github/workflows/build.yml:184-246](), [release_tool.py:20-116]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h
- Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp
- Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.h
- Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs
- Dev/Editor/EffekseerCore/Data/IO.cs
- Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurve.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveColor.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveVector2D.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveVector3D.cs
- Dev/release/resources/languages/en/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/es/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/ja/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/zhcn/Effekseer_BasicRenderSettings.csv

</details>



## Overview

This document covers specialized subsystems that enable advanced particle effect behaviors in Effekseer. These features allow artists to create complex time-varying animations and sophisticated material configurations beyond basic particle parameters.

**Scope**: This page provides an overview of F-Curve animation and renderer common values systems. For detailed implementation information, see:
- F-Curve animation system: [F-Curve Animation System](#6.1)
- Renderer parameters and material configuration: [Renderer Common Values and Material Parameters](#6.2)

The editor data model and binary serialization are covered in [Editor Data Model](#3.3) and [Binary Format and Serialization](#3.4).

---

## F-Curve Animation System Overview

The F-Curve (Function Curve) system provides time-varying parameter control through Bezier curve interpolation. This enables smooth, artist-controlled animation of particle properties over their lifetime or absolute time.

### System Architecture

The F-Curve system spans three components: editor data model (C#), visual curve editor (C++ ImGui), and runtime evaluation (C++ engine).

```mermaid
graph TB
    subgraph "Editor Data Model (C#)"
        FCurve["FCurve&lt;T&gt;<br/>Dev/Editor/EffekseerCore/Data/Value/FCurve.cs<br/>• Keys: List&lt;FCurveKey&lt;T&gt;&gt;<br/>• StartType/EndType: FCurveEdge<br/>• OffsetMin/OffsetMax"]
        FCurveKey["FCurveKey&lt;T&gt;<br/>• Frame: int<br/>• Value: T<br/>• LeftX/Y, RightX/Y: float<br/>• InterpolationType"]
        FCurveVector2D["FCurveVector2D<br/>• Timeline: FCurveTimelineMode<br/>• X, Y: FCurve&lt;float&gt;"]
        FCurveColorRGBA["FCurveColorRGBA<br/>• R, G, B, A: FCurve&lt;int&gt;"]
        FCurveVector3D["FCurveVector3D<br/>• X, Y, Z: FCurve&lt;float&gt;"]
    end
    
    subgraph "ImGui Editor Widget (C++)"
        BeginFCurve["BeginFCurve()<br/>Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:563<br/>• Grid rendering<br/>• Zoom/pan controls<br/>• Mouse interaction"]
        FCurveWidget["FCurve()<br/>fcurve.cpp:59<br/>• Point manipulation<br/>• Bezier handle editing<br/>• Area selection"]
        EndFCurve["EndFCurve()<br/>fcurve.cpp:855"]
        FieldScreenConverter["FieldScreenConverter<br/>fcurve.cpp:172<br/>• F2S: Field to Screen<br/>• S2F: Screen to Field"]
    end
    
    subgraph "Runtime Evaluation (C++)"
        FCurveRuntime["FCurve<br/>Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h:20<br/>• keys_: vector&lt;float&gt;<br/>• offset_, len_, freq_<br/>• start_, end_: FCurveEdge"]
        FCurveScalar["FCurveScalar<br/>• Timeline: FCurveTimelineType<br/>• S: FCurve"]
        FCurveVector2DRuntime["FCurveVector2D<br/>• X, Y, Z: FCurve"]
        FCurveVectorColor["FCurveVectorColor<br/>• R, G, B, A: FCurve"]
        GetValue["GetValue(living, life)<br/>Effekseer.FCurves.cpp:302<br/>• Edge handling<br/>• Bezier interpolation"]
    end
    
    FCurve --> FCurveKey
    FCurve --> FCurveVector2D
    FCurve --> FCurveColorRGBA
    FCurve --> FCurveVector3D
    
    BeginFCurve --> FCurveWidget
    FCurveWidget --> EndFCurve
    FCurveWidget --> FieldScreenConverter
    
    FCurveRuntime --> FCurveScalar
    FCurveRuntime --> FCurveVector2DRuntime
    FCurveRuntime --> FCurveVectorColor
    FCurveRuntime --> GetValue
    
    FCurve -.Binary Export.-> FCurveRuntime
```

**Sources**: 
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:1-683]()
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:1-1478]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h:1-116]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:1-329]()

### Key Data Structures

| Component | Class | Purpose |
|-----------|-------|---------|
| **Editor** | `FCurve<T>` | Generic curve with type parameter (float, int) |
| **Editor** | `FCurveKey<T>` | Individual keyframe with Bezier handles |
| **Editor** | `FCurveVector2D/3D` | Multi-dimensional curves with timeline mode |
| **Runtime** | `FCurve` | Sampled curve data (no keyframes) |
| **Runtime** | `FCurveScalar/Vector2D/Vector3D` | Typed curve containers |

### Timeline Modes

F-Curves support two timeline evaluation modes defined in `FCurveTimelineMode` [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:8-14]():

- **Time Mode**: Evaluates using absolute frame number
- **Percent Mode**: Evaluates using particle lifetime percentage (0-100%)

### Edge Behavior

Curves define behavior outside the keyframe range via `FCurveEdge` [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h:23-28]():

- **Constant**: Hold first/last keyframe value
- **Loop**: Repeat the curve cyclically
- **LoopInversely**: Repeat with alternating direction

**Sources**:
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:18-25]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:67-141]()

---

## Renderer Common Values Overview

The `RendererCommonValues` class centralizes rendering configuration shared across particle types (Sprite, Ribbon, Ring, Model, Track). This includes material selection, textures, blend modes, UV animation, and custom shader parameters.

### RendererCommonValues Structure

```mermaid
graph TB
    RendererCommonValues["RendererCommonValues<br/>Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:792"]
    
    subgraph "Material Configuration"
        Material["Material: Enum&lt;MaterialType&gt;<br/>• Default<br/>• BackDistortion<br/>• Lighting<br/>• File"]
        MaterialFile["MaterialFile: MaterialFileParameter<br/>• Path: PathForMaterial<br/>• ValueStatuses: List&lt;ValueStatus&gt;"]
        EmissiveScaling["EmissiveScaling: Float<br/>line:805"]
    end
    
    subgraph "Texture Slots"
        ColorTexture["ColorTexture: PathForImage<br/>line:811"]
        NormalTexture["NormalTexture: PathForImage<br/>line:831"]
        Filter["Filter: Enum&lt;FilterType&gt;<br/>• Nearest<br/>• Linear"]
        Wrap["Wrap: Enum&lt;WrapType&gt;<br/>• Repeat<br/>• Clamp<br/>• Mirror"]
    end
    
    subgraph "Blend and Depth"
        AlphaBlend["AlphaBlend: Enum&lt;AlphaBlendType&gt;<br/>• Opacity<br/>• Blend<br/>• Add<br/>• Sub<br/>• Mul"]
        ZWrite["ZWrite: Boolean<br/>line:861"]
        ZTest["ZTest: Boolean<br/>line:864"]
    end
    
    subgraph "UV Animation"
        UV["UV: Enum&lt;UVType&gt;<br/>line:920<br/>• Default<br/>• Fixed<br/>• Animation<br/>• Scroll<br/>• FCurve"]
        UVDefault["UVDefault: UVDefaultParamater"]
        UVFixed["UVFixed: UVFixedParamater<br/>• Start, Size: Vector2D"]
        UVAnimation["UVAnimation<br/>UVAnimationSupportedFrameBlendParameter<br/>• FrameLength, FrameCountX/Y<br/>• FlipbookInterpolationType"]
        UVScroll["UVScroll: UVScrollParamater<br/>• Speed: Vector2DWithRandom"]
        UVFCurve["UVFCurve: UVFCurveParamater<br/>• Start, Size: FCurveVector2D"]
    end
    
    subgraph "Fade Control"
        FadeIn["FadeIn: FadeInParamater<br/>• Frame: Float<br/>• StartSpeed/EndSpeed: EasingStart/End"]
        FadeOut["FadeOut: FadeOutParamater<br/>• WithinLifetime<br/>• AfterRemoved"]
    end
    
    subgraph "Custom Data"
        CustomData1["CustomData1: CustomDataParameter<br/>line:968"]
        CustomData2["CustomData2: CustomDataParameter<br/>line:973"]
        CustomDataType["CustomDataType enum:<br/>• None<br/>• Fixed2D/4D<br/>• Random2D<br/>• Easing2D<br/>• FCurve2D<br/>• FCurveColor<br/>• DynamicInput"]
    end
    
    RendererCommonValues --> Material
    RendererCommonValues --> MaterialFile
    RendererCommonValues --> EmissiveScaling
    RendererCommonValues --> ColorTexture
    RendererCommonValues --> NormalTexture
    RendererCommonValues --> Filter
    RendererCommonValues --> Wrap
    RendererCommonValues --> AlphaBlend
    RendererCommonValues --> ZWrite
    RendererCommonValues --> ZTest
    RendererCommonValues --> UV
    RendererCommonValues --> FadeIn
    RendererCommonValues --> FadeOut
    RendererCommonValues --> CustomData1
    RendererCommonValues --> CustomData2
    
    UV --> UVDefault
    UV --> UVFixed
    UV --> UVAnimation
    UV --> UVScroll
    UV --> UVFCurve
    
    CustomData1 --> CustomDataType
    CustomData2 --> CustomDataType
```

**Sources**:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:792-1023]()

### MaterialFileParameter System

When `Material` is set to `MaterialType.File`, the `MaterialFileParameter` class dynamically resolves shader parameters from `.efkmat` material files.

```mermaid
graph TB
    MaterialFileParameter["MaterialFileParameter<br/>RendererCommonValues.cs:138"]
    Path["Path: PathForMaterial<br/>line:145"]
    MaterialInfo["Utils.MaterialInformation<br/>Loaded from .efkmat<br/>line:182"]
    
    subgraph "Value Status System"
        ValueStatus["ValueStatus<br/>line:688<br/>• Key: StatusKey<br/>• Value: object<br/>• Name, Description<br/>• IsShown, Priority"]
        StatusKey["StatusKey<br/>line:698<br/>• Name<br/>• UniformName<br/>• Footer (TYPE_U0-4, TYPE_T, TYPE_G)"]
    end
    
    subgraph "Material Parameters"
        Textures["Textures<br/>• PathForImage values<br/>GetTextures(): line:603"]
        Uniforms["Uniforms<br/>• Float, Vector2D, Vector3D, Vector4D<br/>GetUniforms(): line:628"]
        Gradients["Gradients<br/>• Gradient values<br/>GetGradients(): line:650"]
    end
    
    subgraph "Parameter Matching"
        FindValue["FindValue(key, blacklist, withName)<br/>line:159<br/>Matches by UniformName or Name"]
        ApplyMaterial["ApplyMaterial(MaterialInformation)<br/>line:257<br/>• Create/update ValueStatus<br/>• Set default values<br/>• Update CustomData names"]
    end
    
    MaterialFileParameter --> Path
    Path --> MaterialInfo
    MaterialFileParameter --> ValueStatus
    ValueStatus --> StatusKey
    
    MaterialInfo --> ApplyMaterial
    ApplyMaterial --> Textures
    ApplyMaterial --> Uniforms
    ApplyMaterial --> Gradients
    
    ValueStatus --> FindValue
```

**Sources**:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:138-790]()

### Custom Data Parameters

`CustomDataParameter` provides shader-accessible data channels with multiple value types [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:49-136]():

| Type | Data Structure | Use Case |
|------|----------------|----------|
| **None** | - | No custom data |
| **Fixed2D** | `Vector2D` | Constant 2D value |
| **Random2D** | `Vector2DWithRandom` | Randomized 2D range |
| **Easing2D** | `Vector2DEasingParamater` | Interpolated 2D |
| **FCurve2D** | `FCurveVector2D` | Curve-driven 2D |
| **Fixed4D** | `Vector4D` | Constant 4D value |
| **FCurveColor** | `FCurveColorRGBA` | Curve-driven color |
| **DynamicInput** | Dynamic parameter | Runtime-controlled value |

Custom data names and descriptions are populated from material metadata when using `MaterialType.File` [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:187-211]().

**Sources**:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:22-136]()
- [Dev/release/resources/languages/en/Effekseer_BasicRenderSettings.csv:75-89]()

### UV Animation Types

The `UVType` enum supports five UV transformation modes [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1242-1254]():

| Type | Parameter Class | Description |
|------|----------------|-------------|
| **Default** | `UVDefaultParamater` | Standard UV mapping (0-1) |
| **Fixed** | `UVFixedParamater` | Static offset and size |
| **Animation** | `UVAnimationSupportedFrameBlendParameter` | Sprite sheet animation with frame blending |
| **Scroll** | `UVScrollParamater` | Continuous UV scrolling |
| **FCurve** | `UVFCurveParamater` | F-Curve controlled UV transform |

The `UVAnimationSupportedFrameBlendParameter` supports flipbook interpolation via `FlipbookInterpolationType` [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1266-1273]():
- **None**: Hard cuts between frames
- **Lerp**: Linear blend between consecutive frames

**Sources**:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1085-1189]()
- [Dev/release/resources/languages/en/Effekseer_BasicRenderSettings.csv:69-109]()

### Binary Serialization

The `RendererCommonValues` binary serializer handles material-dependent data layout [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:14-250]():

```mermaid
sequenceDiagram
    participant Exporter as Binary.Exporter
    participant RCV as RendererCommonValues
    participant MatSerializer as MaterialSerializer
    participant TexAggregator as TextureValuesAggregator
    
    Exporter->>RCV: GetBytes(value, indices, converter)
    RCV->>RCV: Write Material enum (int)
    
    alt Material == Default/Lighting
        RCV->>RCV: Write EmissiveScaling (float)
    end
    
    RCV->>TexAggregator: Create aggregator
    RCV->>MatSerializer: AddMaterialData(value, aggregator, indices)
    MatSerializer->>TexAggregator: Add textures based on MaterialType
    TexAggregator-->>RCV: Texture index bytes
    
    RCV->>RCV: Write AlphaBlend, Filter, Wrap enums
    RCV->>RCV: Write ZTest, ZWrite bools
    RCV->>RCV: Write FadeIn/FadeOut with easing
    
    RCV->>RCV: Serialize UV parameters
    Note over RCV: BasicUvSerializer for main UV<br/>AdvancedUvSerializer for Alpha/Distortion/Blend
    
    RCV->>RCV: Write CustomData1 (type + data)
    RCV->>RCV: Write CustomData2 (type + data)
    
    RCV->>RCV: Write AlphaCutoff, Falloff, SoftParticle
    RCV-->>Exporter: Binary byte array
```

**Sources**:
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:10-302]()

---

## Integration with Node System

Both F-Curves and `RendererCommonValues` integrate with the effect node hierarchy (see [EffectNode Types and Rendering Pipeline](#2.3)):

- **F-Curves** can control any numeric parameter (position, rotation, scale, color, etc.)
- **RendererCommonValues** instances are owned by rendering nodes (Sprite, Ribbon, Ring, Model, Track)
- Custom data can be referenced in materials via shader uniforms

For material creation workflow, see [Material Editor](#3.2).

**Sources**:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:792-1023]()
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:1-683]()

---

# Page: F-Curve Animation System

# F-Curve Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h
- Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp
- Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.h
- Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs
- Dev/Editor/EffekseerCore/Data/IO.cs
- Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurve.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveColor.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveVector2D.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveVector3D.cs
- Dev/release/resources/languages/en/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/es/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/ja/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/zhcn/Effekseer_BasicRenderSettings.csv

</details>



## Purpose and Scope

This document describes the F-Curve (Function Curve) animation system in Effekseer, which provides time-varying parameter animation using Bezier curve interpolation or linear interpolation. F-Curves allow particle parameters to change smoothly over a particle's lifetime or over absolute time, supporting multiple edge behaviors (constant, loop, loop inversely) and both scalar and multi-dimensional values.

For information about other animation systems like easing and random values, see the CustomDataParameter system in [6.2](#6.2). For general particle lifecycle management, see [2.2](#2.2).

---

## System Architecture

The F-Curve system spans three major components: the C# editor data model, binary serialization format, and C++ runtime evaluation engine. Additionally, an ImGui-based visual editor widget provides interactive curve manipulation.

**Diagram: F-Curve System Architecture**

```mermaid
graph TB
    subgraph "C# Editor Layer"
        FCurveEditor["Value.FCurve&lt;T&gt;<br/>Editor Data Model"]
        FCurveKey["Value.FCurveKey&lt;T&gt;<br/>Keyframe Storage"]
        FCurveVariants["FCurveVector2D<br/>FCurveVector3D<br/>FCurveColorRGBA"]
    end
    
    subgraph "Binary Serialization"
        BinaryExport["Binary.RendererCommonValues<br/>GetBytes()"]
        SamplingStrategy["Sampled Key Array<br/>freq, offset, len"]
    end
    
    subgraph "C++ Runtime Engine"
        FCurveRuntime["Effekseer::FCurve<br/>Sampled Evaluation"]
        FCurveTypes["FCurveScalar<br/>FCurveVector2D<br/>FCurveVector3D<br/>FCurveVectorColor"]
        Evaluation["GetValue()<br/>Edge Handling"]
    end
    
    subgraph "ImGui Editor Widget"
        FCurveWidget["ImGui::FCurve()<br/>Interactive Editor"]
        BeginEnd["BeginFCurve()<br/>EndFCurve()"]
        Operations["AddFCurvePoint()<br/>RemoveFCurvePoint()"]
    end
    
    FCurveEditor --> FCurveKey
    FCurveEditor --> FCurveVariants
    FCurveEditor --> BinaryExport
    BinaryExport --> SamplingStrategy
    SamplingStrategy --> FCurveRuntime
    FCurveRuntime --> FCurveTypes
    FCurveTypes --> Evaluation
    
    FCurveEditor -.SWIG Bridge.-> FCurveWidget
    FCurveWidget --> BeginEnd
    FCurveWidget --> Operations
    
    style FCurveEditor fill:#e1f5ff
    style FCurveRuntime fill:#ffe1e1
    style FCurveWidget fill:#e1ffe1
```

**Sources:**
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:1-683]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h:1-117]()
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.h:1-82]()

---

## Editor Data Model (C#)

### Core Classes

The editor-side F-Curve implementation provides full-precision Bezier curve representation with command pattern support for undo/redo operations.

**Diagram: C# F-Curve Class Structure**

```mermaid
classDiagram
    class IFCurve {
        <<interface>>
        +Enum~FCurveEdge~ StartType
        +Enum~FCurveEdge~ EndType
        +Float OffsetMax
        +Float OffsetMin
        +Int Sampling
        +GetValue(frame) float
        +RemoveKey(key)
        +Keys IEnumerable
    }
    
    class FCurve~T~ {
        -List~FCurveKey~ keys
        +Enum~FCurveEdge~ StartType
        +Enum~FCurveEdge~ EndType
        +Float OffsetMax
        +Float OffsetMin
        +Int Sampling
        +AddKey(key)
        +RemoveKey(key)
        +SetKeys(keys)
        +GetValue(frame) float
        +GetBytes() byte[]
    }
    
    class FCurveKey~T~ {
        -int _frame
        -T _value
        -float _left_x
        -float _left_y
        -float _right_x
        -float _right_y
        -FCurveInterpolation _interpolation_type
        +SetFrame(frame)
        +SetValueAsFloat(value)
        +SetLeft(x, y)
        +SetRight(x, y)
        +Commit()
    }
    
    class FCurveVector2D {
        +Enum~FCurveTimelineMode~ Timeline
        +FCurve~float~ X
        +FCurve~float~ Y
        +GetBytes() byte[]
    }
    
    class FCurveVector3D {
        +Enum~FCurveTimelineMode~ Timeline
        +FCurve~float~ X
        +FCurve~float~ Y
        +FCurve~float~ Z
        +GetBytes() byte[]
    }
    
    class FCurveColorRGBA {
        +Enum~FCurveTimelineMode~ Timeline
        +FCurve~int~ R
        +FCurve~int~ G
        +FCurve~int~ B
        +FCurve~int~ A
        +GetBytes() byte[]
    }
    
    IFCurve <|.. FCurve~T~
    FCurve~T~ o-- FCurveKey~T~
    FCurveVector2D *-- FCurve~float~
    FCurveVector3D *-- FCurve~float~
    FCurveColorRGBA *-- FCurve~int~
```

**Sources:**
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:35-683]()
- [Dev/Editor/EffekseerCore/Data/Value/FCurveVector2D.cs:1-30]()
- [Dev/Editor/EffekseerCore/Data/Value/FCurveVector3D.cs:1-33]()
- [Dev/Editor/EffekseerCore/Data/Value/FCurveColor.cs:1-36]()

### Key Data Structures

| Enum | Values | Description |
|------|--------|-------------|
| `FCurveTimelineMode` | Time, Percent | Determines if frame is absolute time or lifetime percentage |
| `FCurveEdge` | Constant, Loop, LoopInversely | Behavior outside defined key range |
| `FCurveInterpolation` | Bezier, Linear | Interpolation method between keys |

The `FCurve<T>` class [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:49-683]() manages a collection of `FCurveKey<T>` objects and provides:
- **Key Management**: Add/remove keys via command pattern for undo/redo
- **Bezier Evaluation**: Calculates interpolated values using cubic Bezier curves
- **Binary Export**: Converts to sampled array for runtime efficiency

The `FCurveKey<T>` class [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:720-850]() stores:
- Frame position
- Value at that frame
- Left handle coordinates (for incoming tangent)
- Right handle coordinates (for outgoing tangent)
- Interpolation type (Bezier or Linear)

**Sources:**
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:8-33]()
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:49-683]()
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:720-850]()

### Bezier Curve Mathematics

The system uses cubic Bezier curves for smooth interpolation. The evaluation process [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:370-402]():

1. **Handle Normalization**: Ensures handles don't overlap via `NormalizeValues()` [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:471-506]()
2. **T Parameter Calculation**: Solves cubic equation via `CalcT()` [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:556-644]()
3. **Value Computation**: Evaluates Bezier using `CalcBezierValue()` [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:655-663]()

The cubic equation for X coordinate: `c0 + t*c1 + t²*c2 + t³*c3 = frame`

Where:
- `c3 = k2X - k1X + 3*(k1rhX - k2lhX)`
- `c2 = 3*(k1X - 2*k1rhX + k2lhX)`
- `c1 = 3*(k1rhX - k1X)`
- `c0 = k1X - frame`

**Sources:**
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:370-413]()
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:556-663]()

---

## Binary Format and Serialization

### Sampling Strategy

To optimize runtime performance, F-Curves are converted from Bezier keyframes to uniformly sampled arrays during export. The `GetBytes()` method [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:226-292]() generates:

**Binary Structure:**
```
[StartEdge: int32]         // Edge behavior before first key
[EndEdge: int32]           // Edge behavior after last key
[OffsetMax: float]         // Random offset range maximum
[OffsetMin: float]         // Random offset range minimum
[Offset: int32]            // Frame offset (first key frame)
[Length: int32]            // Total frame span (last - first)
[Frequency: int32]         // Sampling frequency (Sampling.Value)
[Count: int32]             // Number of sampled values
[Values: float[Count]]     // Sampled values at uniform intervals
```

Sampling frequency (`Sampling` property, default 10) controls the trade-off between accuracy and memory. Higher values produce smoother curves but larger file sizes.

**Sources:**
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:226-292]()
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:136-153]()

### Serialization in Context

F-Curves appear in the binary export pipeline [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:110-198]() when:

| Parameter Type | Usage | File Reference |
|---------------|--------|----------------|
| `CustomDataType.FCurve2D` | 2D custom data animation | [Binary/RendererCommonValues.cs:136-141]() |
| `CustomDataType.FCurveColor` | RGBA color animation | [Binary/RendererCommonValues.cs:149-153]() |
| `UVType.FCurve` | UV coordinate animation | [Data/RendererCommonValues.cs:1174-1189]() |

**Sources:**
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:110-198]()
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1174-1189]()

---

## Runtime Evaluation (C++)

### Runtime Class Hierarchy

**Diagram: C++ Runtime F-Curve Classes**

```mermaid
classDiagram
    class FCurve {
        -int32_t offset_
        -int32_t len_
        -int32_t freq_
        -FCurveEdge start_
        -FCurveEdge end_
        -vector~float~ keys_
        -float defaultValue_
        -float offsetMax_
        -float offsetMin_
        +Load(data, version) int32_t
        +GetValue(living, life, type) float
        +GetOffset(randObj) float
        +ChangeCoordinate()
        +Maginify(value)
    }
    
    class FCurveScalar {
        +FCurveTimelineType Timeline
        +FCurve S
        +Load(data, version) int32_t
        +GetValues(living, life) float
        +GetOffsets(randObj) float
    }
    
    class FCurveVector2D {
        +FCurveTimelineType Timeline
        +FCurve X
        +FCurve Y
        +Load(data, version) int32_t
        +GetValues(living, life) Vec2f
        +GetOffsets(randObj) Vec2f
    }
    
    class FCurveVector3D {
        +FCurveTimelineType Timeline
        +FCurve X
        +FCurve Y
        +FCurve Z
        +Load(data, version) int32_t
        +GetValues(living, life) Vec3f
        +GetOffsets(randObj) Vec3f
    }
    
    class FCurveVectorColor {
        +FCurveTimelineType Timeline
        +FCurve R
        +FCurve G
        +FCurve B
        +FCurve A
        +Load(data, version) int32_t
        +GetValues(living, life) array~float,4~
        +GetOffsets(randObj) array~float,4~
    }
    
    FCurveScalar *-- FCurve
    FCurveVector2D *-- FCurve
    FCurveVector3D *-- FCurve
    FCurveVectorColor *-- FCurve
```

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h:20-113]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:10-329]()

### Value Evaluation Algorithm

The `GetValue()` method [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:67-141]() evaluates F-Curves at runtime using linear interpolation between sampled points:

**Evaluation Flow:**
```mermaid
flowchart TD
    Start["GetValue(living, life, type)"]
    CalcFrame["Calculate frame based on<br/>FCurveTimelineType"]
    CheckEmpty{"keys_.size()<br/>== 0?"}
    ReturnDefault["Return defaultValue_"]
    
    AdjustOffset["frame -= offset_"]
    CheckBefore{"frame < 0?"}
    CheckAfter{"frame > len_?"}
    
    HandleStart["Apply Start Edge:<br/>Constant/Loop/LoopInversely"]
    HandleEnd["Apply End Edge:<br/>Constant/Loop/LoopInversely"]
    
    CalcIndex["ind = frame / freq_"]
    Interpolate["Linear interpolation:<br/>v = keys_[ind] +<br/>(keys_[ind+1]-keys_[ind])<br/>* (frame-ind*freq_)/subF"]
    
    Return["Return interpolated value"]
    
    Start --> CalcFrame
    CalcFrame --> CheckEmpty
    CheckEmpty -->|Yes| ReturnDefault
    CheckEmpty -->|No| AdjustOffset
    AdjustOffset --> CheckBefore
    CheckBefore -->|Yes| HandleStart
    CheckBefore -->|No| CheckAfter
    CheckAfter -->|Yes| HandleEnd
    CheckAfter -->|No| CalcIndex
    HandleStart --> CalcIndex
    HandleEnd --> CalcIndex
    CalcIndex --> Interpolate
    Interpolate --> Return
```

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:67-141]()

### Edge Behavior Implementation

The `FCurveEdge` enum [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h:23-28]() defines three behaviors:

| Edge Type | Implementation | Code Reference |
|-----------|---------------|----------------|
| `Constant` | Return first/last key value | [FCurves.cpp:92-95, 108-110]() |
| `Loop` | `frame = fmodf(frame - flen, flen)` | [FCurves.cpp:96-98, 113-115]() |
| `LoopInversely` | `frame = flen - fmodf(frame - flen, flen)` | [FCurves.cpp:100-103, 116-119]() |

Timeline modes affect frame calculation [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:72-80]():
- `Time`: Uses absolute `living` frames
- `Percent`: Converts to percentage: `frame = living / life * 100.0f`

**Sources:**
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h:14-28]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:67-141]()

---

## ImGui Editor Widget (C++)

### Widget Architecture

The ImGui F-Curve editor [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:1-1487]() provides interactive curve manipulation through a state-machine-based interface.

**Diagram: ImGui F-Curve Editor State Machine**

```mermaid
stateDiagram-v2
    [*] --> None
    None --> SelectingWithArea: StartSelectingAreaFCurve()<br/>Mouse drag detected
    SelectingWithArea --> FinishedSelectingWithArea: Mouse released
    FinishedSelectingWithArea --> None: Next frame
    
    None --> Panning: Right mouse drag
    Panning --> None: Mouse released
    
    None --> DraggingKey: Left click on key
    DraggingKey --> None: Mouse released
    
    None --> DraggingHandle: Left click on handle
    DraggingHandle --> None: Mouse released
    
    note right of SelectingWithArea
        AreaStartingX/Y to AreaEndingX/Y
        Stored in FCurveContext
    end note
    
    note right of Panning
        IS_PANNING flag in StateStorage
        OFFSET_X/Y modified by drag delta
    end note
```

**Sources:**
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:11-85]()
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:563-875]()

### Core Widget Functions

**Table: Primary Widget API**

| Function | Purpose | Parameters | Returns |
|----------|---------|------------|---------|
| `BeginFCurve()` | Initialize curve editor frame | id, size, current, scale, min_kv, max_kv | bool (success) |
| `EndFCurve()` | Finalize frame | None | void |
| `FCurve()` | Main curve editor widget | keys, values, handles, interpolation types, etc. | bool (changed) |
| `AddFCurvePoint()` | Add keyframe at position | v, keys arrays, count | bool (added) |
| `RemoveFCurvePoint()` | Remove keyframe | keys arrays, count | bool (removed) |
| `IsHoveredOnFCurve()` | Check mouse hover on curve | keys, values, handles, edge types | bool (hovered) |
| `IsFCurvePanning()` | Check if currently panning | None | bool (panning) |

**Sources:**
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.h:6-82]()
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:563-1487]()

### Field-Screen Coordinate Conversion

The `FieldScreenConverter` class [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:172-207]() handles transformation between field coordinates (curve space) and screen coordinates (pixel space):

```cpp
// Field to Screen
ImVec2 F2S(p) = {
    (p.x - offset_x_) * scale_x_ + innerRect_.Min.x,
    (-p.y - offset_y_) * scale_y_ + innerRect_.Min.y + height_ / 2
}

// Screen to Field  
ImVec2 S2F(p) = {
    (p.x - innerRect_.Min.x) / scale_x_ + offset_x_,
    -((p.y - innerRect_.Min.y - height_ / 2) / scale_y_ + offset_y_)
}
```

State is persisted via `ImGuiWindow::StateStorage` using `FCurveStorageValues` enum [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:18-37]():
- `SCALE_X`, `SCALE_Y`: Zoom levels
- `OFFSET_X`, `OFFSET_Y`: Pan offsets
- `IS_PANNING`: Pan state flag
- `DELTA_X`, `DELTA_Y`: Mouse drag deltas
- `SELECTING_AREA_START/END`: Selection rectangle

**Sources:**
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:18-37]()
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:172-207]()

### Interactive Operations

**Grid Rendering** [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:728-787]():
- Draws adaptive grid based on zoom level
- Major/minor grid lines with 5:1 ratio
- Grid spacing: `pow(5, round(logn(5, screenGridSize * fieldByPixel)))`

**Mouse Interactions** [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:606-655]():
- Alt + Scroll: Horizontal zoom
- Ctrl + Scroll: Vertical zoom
- Scroll (no modifier): Vertical pan
- Right drag: Pan view
- Left drag: Move keys/handles or area select

**Bezier Handle Editing** [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:1175-1312]():
- Handles visualized as lines from keyframe to control point
- Draggable with constraints to prevent handle overlap
- `ClampHandles()` ensures: `leftHandleKey[i] <= key[i] <= rightHandleKey[i]`

**Sources:**
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:606-787]()
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:1175-1312]()

---

## Usage in Particle System

### UV Animation with F-Curves

The `UVFCurveParamater` class [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1174-1189]() enables F-Curve-driven UV coordinate animation:

```csharp
public class UVFCurveParamater
{
    public Value.FCurveVector2D Start { get; private set; }
    public Value.FCurveVector2D Size { get; private set; }
}
```

When `UV` type is set to `FCurve` [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1242-1254](), the UV coordinates are evaluated per-frame using the defined curves, allowing complex UV scrolling and scaling patterns.

**Sources:**
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1174-1189]()
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:1242-1254]()

### Custom Data Parameters

F-Curves can drive custom shader parameters via `CustomDataParameter` [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:49-136]():

| Custom Data Type | F-Curve Variant | Usage |
|-----------------|----------------|--------|
| `FCurve2D` | `Value.FCurveVector2D` | 2D custom parameter animation |
| `FCurveColor` | `Value.FCurveColorRGBA` | RGBA color animation |

The material file system reads these parameters [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:187-210]() and applies custom data names from the `.efkmat` material definition.

**Example Export Flow:**
```mermaid
sequenceDiagram
    participant Editor as "RendererCommonValues<br/>(Editor Data)"
    participant Binary as "Binary.RendererCommonValues<br/>(Serializer)"
    participant Runtime as "EffectNode<br/>(C++ Runtime)"
    participant Instance as "Instance<br/>(Particle)"
    
    Editor->>Binary: CustomData1.FCurve.GetBytes()
    Binary->>Binary: Sample curve at freq intervals
    Binary->>Binary: Pack: Timeline, X.keys[], Y.keys[]
    Binary->>Runtime: Load binary during Effect::Create
    Runtime->>Runtime: FCurveVector2D::Load()
    Runtime->>Instance: Store FCurve in ParameterCustomData
    Instance->>Instance: GetValues(living, life) per frame
    Instance->>Instance: Apply to custom shader parameter
```

**Sources:**
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:49-136]()
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:110-198]()

### Timeline Mode Impact

The `FCurveTimelineMode` enum [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:8-15]() affects parameter behavior:

- **Time Mode**: Frame advances based on absolute time since particle spawn. Suitable for effects that should animate consistently regardless of particle lifetime (e.g., flames flickering at constant rate).

- **Percent Mode**: Frame calculated as `(living / life) * 100`. Ensures animation completes within particle lifetime, normalized to 0-100 range. Ideal for fade-in/fade-out effects or lifecycle-synchronized animations.

Runtime conversion [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:72-80]():
```cpp
float frame = 0;
if (type == FCurveTimelineType::Time) {
    frame = living;
} else {
    frame = living / life * 100.0f;
}
```

**Sources:**
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:8-15]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:67-80]()

---

## Summary

The F-Curve animation system provides a sophisticated solution for time-varying particle parameters, combining precise Bezier curve editing in the C# editor with efficient sampled evaluation in the C++ runtime. The system architecture separates concerns effectively:

- **Editor Layer**: Full-precision Bezier curves with undo/redo support
- **Binary Format**: Sampled arrays optimized for runtime performance
- **Runtime Engine**: Fast linear interpolation with configurable edge behaviors
- **Visual Editor**: ImGui-based interactive curve manipulation

This design enables artists to create complex animation patterns while maintaining real-time performance in the particle system.

**Sources:**
- [Dev/Editor/EffekseerCore/Data/Value/FCurve.cs:1-683]()
- [Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp:1-329]()
- [Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp:1-1487]()

---

# Page: Renderer Common Values and Material Parameters

# Renderer Common Values and Material Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.FCurves.h
- Dev/Cpp/Effekseer/Effekseer/Material/Effekseer.MaterialFile.h
- Dev/Cpp/EffekseerMaterial/efkMat.Base.h
- Dev/Cpp/EffekseerMaterial/efkMat.CommandManager.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.CommandManager.h
- Dev/Cpp/EffekseerMaterial/efkMat.Library.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Models.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Models.h
- Dev/Cpp/EffekseerMaterial/efkMat.Parameters.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Parameters.h
- Dev/Cpp/EffekseerMaterial/efkMat.StringContainer.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.StringContainer.h
- Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.h
- Dev/Cpp/EffekseerMaterial/efkMat.Utils.cpp
- Dev/Cpp/EffekseerMaterial/efkMat.Utils.h
- Dev/Cpp/EffekseerMaterial/efkMat.Utils.mm
- Dev/Cpp/EffekseerMaterialEditor/Graphics/efkMat.Graphics.cpp
- Dev/Cpp/EffekseerMaterialEditor/Graphics/efkMat.Graphics.h
- Dev/Cpp/EffekseerMaterialEditor/effekseerMaterialEditor.cpp
- Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.cpp
- Dev/Cpp/EffekseerMaterialEditor/efkMat.Editor.h
- Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.cpp
- Dev/Cpp/Viewer/3rdParty/imgui_addon/fcurve/fcurve.h
- Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs
- Dev/Editor/EffekseerCore/Data/IO.cs
- Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurve.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveColor.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveVector2D.cs
- Dev/Editor/EffekseerCore/Data/Value/FCurveVector3D.cs
- Dev/release/resources/languages/en/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/es/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/ja/Effekseer_BasicRenderSettings.csv
- Dev/release/resources/languages/zhcn/Effekseer_BasicRenderSettings.csv

</details>



This document describes the `RendererCommonValues` data structure and the material parameter system in Effekseer. These systems define how particles are rendered, including material selection, texture parameters, blending modes, UV transformations, and custom data inputs. For information about the Material Editor itself, see page [3.2](#3.2). For binary format serialization details, see page [3.4](#3.4).

## Overview

`RendererCommonValues` contains all rendering parameters shared across different particle node types (Sprite, Ribbon, Ring, Model, Track). When the material type is set to "File", the `MaterialFileParameter` subsystem dynamically extracts shader parameters (textures, uniforms, gradients) from `.efkmat` files and exposes them to the effect designer. This enables custom shader materials to define their own parameter sets without modifying the editor.

**Key Components:**
- **RendererCommonValues**: Base rendering configuration (C# data model)
- **MaterialFileParameter**: Dynamic parameter extraction from `.efkmat` files
- **CustomDataParameter**: User-defined 2D/4D parameters for material inputs
- **ValueStatus**: Runtime tracking of material parameter state

Sources:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:792-1023]()

## RendererCommonValues Structure

The `RendererCommonValues` class defines the core rendering parameters for particle nodes. It uses a selector pattern with multiple material types, each exposing different parameter subsets.

```mermaid
classDiagram
    class RendererCommonValues {
        +Enum~MaterialType~ Material
        +Float EmissiveScaling
        +PathForImage ColorTexture
        +PathForImage NormalTexture
        +Enum~FilterType~ Filter
        +Enum~WrapType~ Wrap
        +Enum~AlphaBlendType~ AlphaBlend
        +Boolean ZWrite
        +Boolean ZTest
        +Enum~UVType~ UV
        +MaterialFileParameter MaterialFile
        +CustomDataParameter CustomData1
        +CustomDataParameter CustomData2
        +Enum~FadeInMethod~ FadeInType
        +Enum~FadeOutMethod~ FadeOutType
        +Float DistortionIntensity
        +Int UVFlipHorizontalProbability
    }
    
    class MaterialFileParameter {
        +PathForMaterial Path
        +ValueStatus[] GetValueStatus()
        +ValueStatus FindValue(key)
        +ApplyMaterial(info)
        +GetTextures(info)
        +GetUniforms(info)
        +GetGradients(info)
    }
    
    class CustomDataParameter {
        +Enum~CustomDataType~ CustomData
        +Vector2D Fixed
        +Vector2DWithRandom Random
        +Vector2DEasingParamater Easing
        +FCurveVector2D FCurve
        +Vector4D Fixed4
        +FCurveColorRGBA FCurveColor
    }
    
    class ValueStatus {
        +StatusKey Key
        +object Value
        +string Name
        +string Description
        +bool IsShown
        +int Priority
    }
    
    RendererCommonValues *-- MaterialFileParameter
    RendererCommonValues *-- CustomDataParameter
    MaterialFileParameter *-- "0..*" ValueStatus
```

**Material Types** (selector ID=3):
- `Default` (0): Basic sprite rendering with color texture
- `Lighting` (1): Lit material with color + normal textures
- `BackDistortion` (2): Refraction/distortion effects
- `File` (3): Custom material from `.efkmat` file

Sources:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:792-1022]()
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:14-302]()

## MaterialFileParameter and Dynamic Parameter Extraction

When `Material` is set to `File`, the `MaterialFileParameter` system loads a `.efkmat` file and dynamically extracts shader parameters. This occurs in the C# editor during design-time, and the extracted parameters are serialized into the `.efkefc` effect file.

```mermaid
graph TB
    Designer["Effect Designer"] --> |"Selects .efkmat"| PathChange["Path.OnChanged Event"]
    PathChange --> LoadMaterial["MaterialInformation.Load()"]
    LoadMaterial --> ExtractParams["Extract Textures, Uniforms, Gradients"]
    
    ExtractParams --> Textures["Texture Parameters<br/>• Name, UniformName<br/>• DefaultPath<br/>• IsParam (user-editable)<br/>• Priority"]
    ExtractParams --> Uniforms["Uniform Parameters<br/>• Type (Float1-4)<br/>• DefaultValues[4]<br/>• Priority"]
    ExtractParams --> Gradients["Gradient Parameters<br/>• Data (8 colors, 8 alphas)<br/>• Priority"]
    
    Textures --> CreateStatus["Create/Update ValueStatus"]
    Uniforms --> CreateStatus
    Gradients --> CreateStatus
    
    CreateStatus --> UIExpose["Expose in Editor UI<br/>via GetValues()"]
    
    UIExpose --> Designer
    
    CreateStatus --> SerializeBinary["Binary.RendererCommonValues.GetBytes()"]
    SerializeBinary --> EffectFile[".efkefc File"]
    
    style PathChange fill:#f9f9f9
    style CreateStatus fill:#f9f9f9
```

**Key Process** ([Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:179-211]()):

1. **Material Load**: `Path_OnChanged` triggers when `.efkmat` file is selected
2. **Information Extraction**: `MaterialInformation.Load()` parses compiled material metadata
3. **Parameter Matching**: `ApplyMaterial()` matches extracted parameters to existing `ValueStatus` objects using `StatusKey` (matches by `UniformName` or `Name`)
4. **UI Exposure**: Parameters with `IsShown=true` appear in editor via `GetValues()`
5. **Binary Export**: Parameter values are serialized into `.efkefc` via `GetTextures()`, `GetUniforms()`, `GetGradients()`

Sources:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:138-255]()
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:258-601]()
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:252-266]()

## StatusKey System and Parameter Resolution

The `StatusKey` system enables robust parameter matching across material versions. Parameters are identified by a composite key to handle renames and type changes gracefully.

```mermaid
classDiagram
    class StatusKey {
        +string Name
        +string UniformName
        +string Footer
        +ToString() string
        +IsSame(StatusKey, withName) bool
    }
    
    class TextureInfo {
        +string Name
        +string UniformName
        +string DefaultPath
        +bool IsParam
        +int Priority
        +string Description
    }
    
    class UniformInfo {
        +string Name
        +string UniformName
        +int Type
        +float[] DefaultValues
        +int Priority
        +string Description
    }
    
    class GradientInfo {
        +string Name
        +string UniformName
        +Gradient Data
        +int Priority
        +string Description
    }
    
    StatusKey <.. TextureInfo : creates from
    StatusKey <.. UniformInfo : creates from
    StatusKey <.. GradientInfo : creates from
    
    note for StatusKey "Footer encodes type:<br/>TYPE_T (texture)<br/>TYPE_U0-U4 (uniforms)<br/>TYPE_G (gradient)"
```

**Key Generation** ([Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:743-768]()):
- **Texture**: `StatusKey{ Name, UniformName, Footer="TYPE_T" }`
- **Uniform**: `StatusKey{ Name, UniformName, Footer="TYPE_U{0-4}" }` (digit = float count)
- **Gradient**: `StatusKey{ Name, UniformName, Footer="TYPE_G" }`

**Matching Strategy** ([Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:770-776]()):
1. **Primary match**: `UniformName` equality (shader-level identifier)
2. **Fallback match**: `Name` equality (user-facing name, used if `withName=true`)
3. **Footer must match**: Ensures type safety (texture vs uniform vs gradient)

This allows materials to rename display names without breaking saved effects, as long as `UniformName` remains stable.

Sources:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:698-787]()
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:159-170]()

## Material Parameter Types and Runtime Structures

The material editor exports three parameter categories to the runtime. These map to `TextExporter` structures in the C++ material compiler.

### Texture Parameters

```mermaid
graph LR
    EditorNode["TextureObjectParameter Node<br/>(Material Editor)"] --> Extract["TextExporter::Export()"]
    Extract --> TexParam["TextExporterTexture<br/>• Name<br/>• UniformName<br/>• DefaultPath<br/>• Index (-1 for internal)<br/>• Sampler (Repeat/Wrap)<br/>• Priority<br/>• GUID"]
    TexParam --> CompileResult["CompileResult.textures"]
    CompileResult --> Binary["MaterialFile.SetTextureIndex()"]
    Binary --> Runtime["Effekseer::MaterialFile<br/>texture bindings"]
    
    style TexParam fill:#f9f9f9
```

**Texture Index Assignment** ([Dev/Cpp/EffekseerMaterial/efkMat.Editor.cpp:154-179]()):
- Materials can have user-exposed textures (`IsParam=true`, `Index >= 0`)
- Internal textures from `TextureObject` nodes have `Index = -1`
- The exporter filters and sorts textures by index before compilation

Sources:
- [Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.cpp:594-651]()
- [Dev/Cpp/EffekseerMaterial/efkMat.Editor.cpp:114-124]()

### Uniform Parameters

Uniforms are scalar/vector constants with editor UI bindings.

**Types** ([Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.h:13-23]()):
```
TextExporterUniform {
    ValueType Type;              // Float1, Float2, Float3, Float4
    string Name;                 // Display name
    string UniformName;          // Shader uniform identifier
    array<float, 4> DefaultConstants;
    int32_t Offset;              // Buffer offset (runtime)
    int32_t Priority;            // UI sort order
    uint64_t GUID;
    NodeDescription* Description;
}
```

**C# Mapping** ([Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:433-483]()):
- Editor creates `Value.Float`, `Value.Vector2D`, `Value.Vector3D`, or `Value.Vector4D` based on `Type`
- Default values are applied via `ChangeDefaultValue()` methods
- User changes update the stored value, which is serialized to binary

Sources:
- [Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.h:10-23]()
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:370-493]()

### Gradient Parameters

Gradients are HDR color curves with alpha channels, introduced in version 1.7.

```mermaid
graph TB
    GradNode["Gradient/GradientParameter Node"] --> Export["TextExporter extracts"]
    Export --> GradStruct["TextExporterGradient<br/>• Name, UniformName<br/>• IsFixed (constant)<br/>• Defaults (Gradient data)<br/>• Priority, GUID"]
    
    GradStruct --> FixedPath["IsFixed=true:<br/>MaterialFile.FixedGradients"]
    GradStruct --> ParamPath["IsFixed=false:<br/>MaterialFile.Gradients"]
    
    FixedPath --> CompileTime["Baked into shader<br/>(GLSL/HLSL constant)"]
    ParamPath --> Runtime["User-editable gradient<br/>(8 colors, 8 alphas)"]
    
    style GradStruct fill:#f9f9f9
```

**Gradient Data Structure** ([Dev/Cpp/EffekseerMaterial/efkMat.Models.h:22-59]()):
```
Gradient {
    int ColorCount;  // 0-8
    ColorMarker Colors[8] {
        float Position;       // 0.0-1.0
        array<float, 3> Color;  // RGB
        float Intensity;      // HDR multiplier
    }
    int AlphaCount;  // 0-8
    AlphaMarker Alphas[8] {
        float Position;  // 0.0-1.0
        float Alpha;     // 0.0-1.0
    }
}
```

**Editor Handling** ([Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:495-563]()):
- C# side uses `Value.Gradient` class
- `ApplyMaterial()` updates `DefaultValue` from material file
- UI widget provided by `ImGradientHDR` (C++ ImGui addon)

Sources:
- [Dev/Cpp/EffekseerMaterial/efkMat.Models.h:21-59]()
- [Dev/Cpp/EffekseerMaterial/efkMat.TextExporter.cpp:654-683]()
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:495-563]()

## CustomData System

`CustomData1` and `CustomData2` provide two additional parameter slots that can be driven by various sources (fixed values, random, easing, F-curves). Materials can read these via `customData1` and `customData2` uniforms.

### CustomDataType Variants

| Type | Description | Components | Editor Class |
|------|-------------|------------|--------------|
| `None` | No custom data | - | - |
| `Fixed2D` | Constant 2D vector | X, Y | `Value.Vector2D` |
| `Random2D` | Random range 2D | Min, Max per axis | `Value.Vector2DWithRandom` |
| `Easing2D` | Interpolated 2D | Start, End, Easing curve | `Vector2DEasingParamater` |
| `FCurve2D` | Time-driven 2D curve | F-curve data | `Value.FCurveVector2D` |
| `Fixed4D` | Constant 4D vector | X, Y, Z, W | `Value.Vector4D` |
| `FCurveColor` | Time-driven RGBA curve | F-curve data | `Value.FCurveColorRGBA` |
| `DynamicInput` | Runtime-provided | External source | - |

**Binary Serialization** ([Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:111-198]()):

Each `CustomDataParameter` serializes as:
1. **Type enum** (1 byte)
2. **Type-specific data**:
   - `Fixed2D`: 2 floats (X, Y)
   - `Random2D`: 4 floats (MinX, MaxX, MinY, MaxY) + random seed
   - `Easing2D`: 4 floats (Start) + 4 floats (End) + 3 floats (easing curve)
   - `FCurve2D`: F-curve binary data (see page [6.1](#6.1))
   - `Fixed4D`: 4 floats (X, Y, Z, W)
   - `FCurveColor`: F-curve binary data for RGBA channels

**Material Usage** ([Dev/Cpp/EffekseerMaterial/efkMat.Editor.cpp:922-926]()):

Materials access custom data via predefined uniforms:
```cpp
// In material shader:
uniform vec4 customData1;  // Set from CustomData1
uniform vec4 customData2;  // Set from CustomData2
```

The runtime evaluates the selected `CustomDataType` per-particle and passes the result to the material shader.

Sources:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:22-136]()
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:110-198]()
- [Dev/Cpp/EffekseerMaterial/efkMat.Editor.cpp:474-500]()

### CustomData Name and Description Override

When a material file defines custom data requirements, it can override the default "CustomData1" and "CustomData2" labels:

```mermaid
sequenceDiagram
    participant Designer
    participant PathOnChanged
    participant MaterialInfo
    participant CustomDataParam
    
    Designer->>PathOnChanged: Select .efkmat file
    PathOnChanged->>MaterialInfo: Load material metadata
    MaterialInfo->>MaterialInfo: Parse CustomData[0-1]<br/>{ Summary, Description, DefaultValues }
    MaterialInfo->>CustomDataParam: Set Name = Summary<br/>Set Desc = Description
    CustomDataParam->>CustomDataParam: Changed() event
    CustomDataParam->>Designer: UI shows custom label
```

**Implementation** ([Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:187-211]()):
- Material file provides `CustomData[0].Summary` → becomes `CustomData1.Name`
- Material file provides `CustomData[0].Description` → becomes `CustomData1.Desc`
- Empty strings reset to default ("CustomData1", "CustomData2")
- Also sets default values for `Fixed4D` variant

Sources:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:179-211]()
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:94-135]()

## UV Types and Texture Reference Targets

The `UV` selector (ID=2) determines how texture coordinates are generated/transformed. When UV types other than `Default` are used, the `UVTextureReferenceTarget` specifies which material texture's coordinates should be modified.

### UV Type Summary

| UV Type | Purpose | Parameters |
|---------|---------|------------|
| `Default` (0) | Standard UV from mesh | None |
| `Fixed` (1) | Static UV window | Position, Size |
| `Animation` (2) | Sprite sheet animation | Frame size, Frame count, Loop type |
| `Scroll` (3) | Continuous UV scrolling | Speed (X, Y), Angle, Size |
| `FCurve` (4) | F-curve driven UV | Position, Size curves over time |

**UVTextureReferenceTarget** ([Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:8-20]()):
```csharp
enum UVTextureReferenceTargetType {
    None = 0,      // Not applicable (UV.Default)
    Texture1 = 1,  // Color/Distortion texture (most common)
    Texture2 = 2,  // Normal texture (Lighting material)
    Texture3 = 3,  // Alpha texture
    Texture4 = 4,  // UV Distortion texture
}
```

This allows effects to animate UVs for specific textures while leaving others unchanged (e.g., scroll the color texture but keep the normal map static).

### UV Binary Serialization

```mermaid
graph TB
    UVProp["UV Property<br/>(C# Editor)"] --> Serializer["BasicUvSerializer/<br/>AdvancedUvSerializer"]
    Serializer --> SerializedData["Serialized UV Data:<br/>• Type enum<br/>• Type-specific params<br/>• Texture reference target"]
    
    SerializedData --> ColorUV["Color Texture UV<br/>(BasicUvSerializer)"]
    SerializedData --> AdvancedUV["Advanced Textures UV<br/>(AdvancedUvSerializer)"]
    
    AdvancedUV --> AlphaUV["Alpha Texture UV"]
    AdvancedUV --> UVDistUV["UV Distortion Texture UV"]
    AdvancedUV --> BlendUV["Blend Texture UV"]
    AdvancedUV --> BlendAlphaUV["Blend Alpha Texture UV"]
    AdvancedUV --> BlendDistUV["Blend UV Distortion UV"]
    
    style SerializedData fill:#f9f9f9
```

**Serialization Process** ([Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:96-101]()):
1. **Basic UV**: Serialized via `BasicUvSerializer` for the primary color/distortion texture
2. **Advanced UVs**: Serialized via `AdvancedUvSerializer` for alpha, UV distortion, blend textures
3. **Each UV block**: Contains UV type enum, type-specific parameters, and texture reference target

Sources:
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:8-20]()
- [Dev/Editor/EffekseerCore/Data/RendererCommonValues.cs:918-957]()
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:96-101]()
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:268-301]()

## Material File Compilation and Preview

The material editor compiles `.efkmat` files into `Effekseer::MaterialFile` structures for runtime use. During editing, a live preview renders the material with test data.

```mermaid
graph TB
    MatEditor["Material Editor<br/>(efkMat.Editor)"] --> Compile["Compile(graphics, material, node)"]
    
    Compile --> TextExport["TextExporter::Export()"]
    TextExport --> ExtractNodes["Extract connected nodes<br/>Check CustomData1/2 usage<br/>Gather gradients/textures/uniforms"]
    
    ExtractNodes --> GenCode["Generate shader code<br/>• Generic code string<br/>• Texture/uniform declarations<br/>• Gradient samplers"]
    
    GenCode --> MaterialFile["Effekseer::MaterialFile<br/>• SetGenericCode()<br/>• SetTextureCount()<br/>• SetUniformCount()<br/>• RequiredMethods"]
    
    MaterialFile --> CompileShader["MaterialCompilerGL/<br/>MaterialCompilerDX11"]
    CompileShader --> Preview["Preview::UpdateShader()"]
    
    Preview --> Render["Render sphere/quad<br/>with material"]
    
    ExtractNodes --> CustomData["customData1Count<br/>customData2Count"]
    CustomData --> MaterialFile
    
    style MaterialFile fill:#f9f9f9
    style GenCode fill:#f9f9f9
```

**Compile Function** ([Dev/Cpp/EffekseerMaterial/efkMat.Editor.cpp:87-189]()):
1. **Export**: `TextExporter::Export()` traverses material graph and generates shader code
2. **Populate MaterialFile**: Sets generic code, texture/uniform metadata, custom data counts
3. **Create Preview**: Instantiates `Preview` object with compiled shader
4. **Extract Uniforms**: `ExtractUniforms()` provides texture/uniform lists for UI

**Preview Update** ([Dev/Cpp/EffekseerMaterial/efkMat.Editor.cpp:821-844]()):
- When output node is dirty, recompile and call `preview_->UpdateShader(compileResult)`
- When only content is dirty (parameter values changed), call `preview_->UpdateUniforms()`
- Preview continuously renders with `UpdateConstantValues(time, customData1, customData2)`

Sources:
- [Dev/Cpp/EffekseerMaterial/efkMat.Editor.cpp:87-189]()
- [Dev/Cpp/EffekseerMaterial/efkMat.Editor.cpp:191-236]()
- [Dev/Cpp/EffekseerMaterial/efkMat.Editor.cpp:790-927]()
- [Dev/Cpp/EffekseerMaterialEditor/Graphics/efkMat.Graphics.cpp:231-367]()

## Binary Format Integration

During effect export, `RendererCommonValues` is serialized by `Binary.RendererCommonValues.GetBytes()`. The format varies based on the selected material type.

**Serialization Order** ([Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:22-249]()):
1. Material type enum
2. Emissive scaling (if Default or Lighting)
3. Texture values (material-dependent):
   - Material `Default`/`Lighting`/`BackDistortion`: Color texture index
   - Material `File`: Material file index + texture/uniform/gradient parameter values
4. Alpha blend, filter, wrap modes
5. Z-test, Z-write flags
6. Fade in/out parameters (if enabled)
7. UV parameters (basic + advanced)
8. UV flip probability
9. Color inheritance type
10. Distortion intensity
11. CustomData1 serialization
12. CustomData2 serialization
13. Alpha cutoff parameters (if enabled)
14. Falloff parameters (if enabled)
15. Soft particle parameters

**Material File Specific Serialization** ([Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:252-266]()):

When `Material.Value == MaterialType.File`, the `MaterialSerializer` handles:
- Writing material file index to global material dictionary
- Serializing each texture parameter's index and path
- Serializing each uniform parameter's value (respecting type: Float, Vector2D, Vector3D, Vector4D)
- Serializing each gradient parameter's data (8 color markers, 8 alpha markers)

This allows the runtime to reconstruct the exact material parameter state from the binary `.efkefc` file.

Sources:
- [Dev/Editor/EffekseerCore/Binary/RendererCommonValues.cs:14-302]()