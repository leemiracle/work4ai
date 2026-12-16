<!-- source: DeepWiki mcp.deepwiki.com · repo effekseer/Effekseer · page 1 Overview · fetched 2026-11-12 -->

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

