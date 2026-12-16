<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 4 Editor Framework · fetched 2026-11-12 -->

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

