<!-- source: DeepWiki mcp.deepwiki.com · repo effekseer/Effekseer · page 3 Editor Applications · fetched 2026-11-12 -->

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

