<!-- source: DeepWiki mcp.deepwiki.com · repo defold/defold · page 4 Editor Architecture · fetched 2026-11-12 -->

# Editor Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build_tools/run.py
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/util/LibraryTest.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/Library.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/PackedResources.java
- editor/.idea/codeStyles/Project.xml
- editor/bundle-resources/config
- editor/emacs_clojure_indent.el
- editor/project.clj
- editor/resources/logback.xml
- editor/scripts/bundle.py
- editor/src/clj/editor/bootloader.clj
- editor/src/clj/editor/debug.clj
- editor/src/clj/editor/ns_batch_builder.clj
- editor/src/clj/editor/scene_async.clj
- editor/src/clj/editor/updater.clj
- editor/src/clj/internal/util.clj
- editor/src/clj/util/coll.clj
- editor/src/dev/dev.clj
- editor/src/java/com/defold/editor/Editor.java
- editor/src/java/com/defold/editor/EditorApplication.java
- editor/src/java/com/defold/editor/Start.java
- editor/src/java/com/defold/util/SupportPath.java
- editor/tasks/leiningen/check_and_exit.clj
- editor/test/editor/code/util_test.clj
- editor/test/editor/updater_test.clj
- editor/test/internal/util_test.clj
- editor/test/util/coll_test.clj
- engine/tools/src/launcher/launcher.cpp
- engine/tools/src/launcher/macos_events.h
- engine/tools/src/launcher/macos_events.mm
- engine/tools/src/launcher/wscript

</details>



## Purpose and Scope

This document provides an architectural overview of the Defold Editor, a desktop application built using Clojure and JavaFX. The editor implements a sophisticated graph-based state management system (**Dynamo Graph**) that powers all UI updates, data dependencies, and transactions. This page covers the overall structure and how major subsystems integrate. For detailed information about specific subsystems:

- **Graph-based state management**: See [Dynamo Graph System](#4.1) — covers `defnode`, transactional updates, and lazy evaluation.
- **UI framework and views**: See [Application View and UI Framework](#4.2) — documents `AppView`, JavaFX/cljfx integration, and the scene viewport.
- **Code editing features**: See [Code Editing System](#4.3) — details the Lua editor, LSP integration, and the debugger.
- **Build pipeline integration**: See [Build and Deployment Integration](#4.4) — explains integration with Bob, hot reload, and native extensions.

The editor is distinct from the runtime engine (covered in [Engine Architecture](#3)) and the standalone build system (covered in [Build System](#5)).

## High-Level Architecture

The editor consists of three major architectural layers: the UI layer (JavaFX), the graph layer (Dynamo), and the project management layer. All application state flows through the graph system, enabling undo/redo, dependency tracking, and reactive UI updates.

```mermaid
graph TB
    subgraph "UI Layer - JavaFX & cljfx"
        Stage["Stage (Main Window)"]
        AppView["AppView Node<br/>(Central Orchestrator)"]
        MenuBar["MenuBar"]
        EditorTabs["Editor Tabs<br/>(TabPane)"]
        ToolTabs["Tool Tabs<br/>(Console, Errors)"]
        AssetBrowser["Asset Browser<br/>(TreeView)"]
        OutlineView["Outline View<br/>(TreeView)"]
        PropertiesView["Properties View<br/>(GridPane)"]
    end
    
    subgraph "Graph Layer - Dynamo"
        GraphSystem["dynamo.graph<br/>(Public API)"]
        NodeSystem["internal.node<br/>(Node Type System)"]
        TransactionSystem["internal.transaction<br/>(Transactional Updates)"]
    end
    
    subgraph "Project Layer"
        DefoldProject["DefoldProject Node"]
        Workspace["Workspace Node"]
        ResourceNodes["ResourceNode Hierarchy"]
        ResourceWatch["ResourceWatch<br/>(FS Sync)"]
    end
    
    subgraph "Build Integration"
        Bob["Bob Build Tool"]
        NativeExt["editor.engine.native-extensions"]
        Pipeline["editor.pipeline"]
    end
    
    Stage --> AppView
    AppView --> MenuBar
    AppView --> EditorTabs
    AppView --> ToolTabs
    AppView --> AssetBrowser
    AppView --> OutlineView
    AppView --> PropertiesView
    
    AppView --> GraphSystem
    OutlineView --> GraphSystem
    PropertiesView --> GraphSystem
    AssetBrowser --> GraphSystem
    
    GraphSystem --> NodeSystem
    GraphSystem --> TransactionSystem
    
    NodeSystem --> DefoldProject
    DefoldProject --> Workspace
    DefoldProject --> ResourceNodes
    Workspace --> ResourceWatch
    
    AppView --> Pipeline
    Pipeline --> Bob
    Pipeline --> NativeExt
```

**Sources:** [editor/src/clj/editor/app_view.clj:15-100](), [editor/src/clj/editor/boot_open_project.clj:82-102](), [editor/src/clj/editor/defold_project.clj:15-60]()

## Core Node Types and Orchestration

The editor defines several critical node types using `g/defnode` that form the backbone of the application. The `AppView` node serves as the central orchestrator, connecting UI state to the graph system.

### Key Node Type Definitions

| Node Type | File | Primary Responsibilities |
|-----------|------|-------------------------|
| `AppView` | [editor/src/clj/editor/app_view.clj]() | Central UI orchestrator, manages active tabs and user selections. |
| `Workspace` | [editor/src/clj/editor/workspace.clj]() | Manages file system resources, project directory, and resource types. |
| `DefoldProject` | [editor/src/clj/editor/defold_project.clj]() | Root project node, coordinates resource loading (`load-resource-node`). |
| `ResourceNode` | [editor/src/clj/editor/resource_node.clj]() | Base type for all resource-backed nodes (scenes, scripts, etc.). |
| `OutlineView` | [editor/src/clj/editor/outline_view.clj]() | Tree-based navigation of the project hierarchy. |
| `PropertiesView` | [editor/src/clj/editor/properties_view.clj]() | Editable property grid for selected nodes. |
| `AssetBrowser` | [editor/src/clj/editor/asset_browser.clj]() | File system browser with drag-and-drop and context menus. |

**Sources:** [editor/src/clj/editor/app_view.clj:15-120](), [editor/src/clj/editor/workspace.clj:15-110](), [editor/src/clj/editor/defold_project.clj:15-130]()

## Graph System Integration

All editor state flows through the Dynamo Graph system. Node values are computed lazily based on declared dependencies, and the system maintains a cache with automatic invalidation via counters.

### Transaction Flow

When user actions modify the editor state, they trigger transactions through the graph system. For example, `g/transact` is used to apply changes to the project graph.

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Component (JavaFX)"
    participant AppView as "editor.app-view"
    participant Graph as "dynamo.graph"
    participant Node as "Target Node"
    
    User->>UI: Edit Property
    UI->>AppView: Trigger Event Handler
    AppView->>Graph: g/transact [tx-steps]
    Graph->>Node: Apply g/set-property
    Graph-->>AppView: Return New Basis
    AppView->>UI: cljfx Refresh
    UI->>Graph: g/node-value (Lazy Eval)
    Graph-->>UI: Updated Value
```

**Sources:** [editor/src/clj/editor/app_view.clj:107-134](), [editor/src/clj/editor/boot_open_project.clj:89-102]()

## Project and Resource Management

The editor organizes files and assets through a hierarchy of nodes rooted at `Workspace` and `DefoldProject`.

### Resource Loading Architecture

When a project opens, resources are loaded incrementally. The `DefoldProject` namespace handles the logic for reading file content and instantiating graph nodes.

```mermaid
graph TB
    Workspace["editor.workspace/Workspace"]
    Project["editor.defold-project/Project"]
    Loader["project/load-resource-node"]
    Sync["project/resource-sync!"]
    
    subgraph "Resource Node Hierarchy"
        NodeA["ResourceNode (Script)"]
        NodeB["ResourceNode (Scene)"]
    end
    
    Workspace --> Project
    Project --> Sync
    Sync --> Loader
    Loader --> NodeA
    Loader --> NodeB
```

**Sources:** [editor/src/clj/editor/defold_project.clj:93-125](), [editor/src/clj/editor/workspace.clj:59-109]()

### Resource Node Lifecycle

Each resource file in the project corresponds to a `ResourceNode` in the graph:

| Lifecycle Stage | Function | Description |
|-----------------|----------|-------------|
| **Discovery** | `workspace/resource-sync!` | Detects file system changes. |
| **Reading** | `project/read-node-load-info` | Reads file content and SHA256 hashes. |
| **Loading** | `project/load-resource-node` | Calls resource-specific `load-fn` to populate the graph. |
| **Connection** | `g/connect` | Links nodes to the project for save tracking. |

**Sources:** [editor/src/clj/editor/defold_project.clj:140-165](), [editor/src/clj/editor/workspace.clj:151-179]()

## UI Component Integration

The editor uses JavaFX for all UI rendering, often via the `cljfx` wrapper for functional UI definition.

### Major UI Components

- **AppView**: Defined in `editor.app-view`, it manages the main window split panes (`left-pane`, `right-pane`, `bottom-pane`) [editor/src/clj/editor/app_view.clj:124-136]().
- **Asset Browser**: Defined in `editor.asset-browser`, provides the `tree-item` view for the project structure [editor/src/clj/editor/asset_browser.clj:79-82]().
- **Outline View**: Defined in `editor.outline-view`, uses `ExtendedTreeView` to show the hierarchy of the active document [editor/src/clj/editor/outline_view.clj:41-49]().
- **Properties View**: Defined in `editor.properties-view`, renders property editors for the current selection [editor/src/clj/editor/properties_view.clj:15-50]().

**Sources:** [editor/src/clj/editor/app_view.clj:124-151](), [editor/src/clj/editor/asset_browser.clj:15-50](), [editor/src/clj/editor/outline_view.clj:15-50]()

## Initialization Sequence

The editor bootstraps through a sequence orchestrated by `editor.boot` and `editor.boot-open-project`. The `Start.java` class is the initial entry point for the JavaFX application, handling resource unpacking and preloading of non-thread-safe JavaFX classes before handing off to the Clojure-based `EditorApplication`.

```mermaid
graph TD
    A[com.defold.editor.Start.java] --> B{Resource Unpacking & JavaFX Preload};
    B --> C[com.defold.editor.EditorApplication.java];
    C --> D[editor.boot/main];
    D --> E[editor.boot-open-project/initialize-project!];
    E --> F[editor.boot-open-project/setup-workspace!];
    F --> G[editor.boot-open-project/load-stage!];
    G --> H[Editor UI Ready];

    subgraph Java Initialization
        A
        B
        C
    end

    subgraph Clojure Initialization
        D
        E
        F
        G
    end
```

1.  **Java Entry Point**: `com.defold.editor.Start.java` is the main entry point for the JavaFX application. It unpacks native resources using `ResourceUnpacker.unpackResources()` and preloads specific JavaFX classes to prevent `ConcurrentModificationException` issues during parallel namespace loading [editor/src/java/com/defold/editor/Start.java:41-65](), [editor/src/java/com/defold/editor/Start.java:128-134]().
2.  **Clojure Application Launch**: `Start.java` then instantiates and runs `EditorApplication`, which loads the Clojure namespaces [editor/src/java/com/defold/editor/Start.java:68-75]().
3.  **Main Entry**: `editor.boot/main` initializes global preferences and localization [editor/src/clj/editor/boot.clj:122-149]().
4.  **System Init**: `initialize-project!` creates the core graphs (`*workspace-graph*`, `*project-graph*`, `*view-graph*`) [editor/src/clj/editor/boot_open_project.clj:82-87]().
5.  **Workspace Setup**: `setup-workspace!` creates the `Workspace` node and registers resource types [editor/src/clj/editor/boot_open_project.clj:89-102]().
6.  **Stage Loading**: `load-stage!` loads the FXML and creates the main JavaFX `Scene` [editor/src/clj/editor/boot_open_project.clj:154-183]().

**Sources:** [editor/src/clj/editor/boot.clj:59-86](), [editor/src/clj/editor/boot_open_project.clj:79-102](), [editor/src/java/com/defold/editor/Start.java:41-65](), [editor/src/java/com/defold/editor/Start.java:128-134]()

## Relationship to Other Systems

The editor architecture integrates with but remains distinct from:

-   **Bob**: The editor uses `com.dynamo.bob.Platform` and `com.dynamo.bob.archive.EngineVersion` for build and versioning logic [editor/src/clj/editor/workspace.clj:44-45](), [editor/src/clj/editor/boot.clj:35](). The `bundle.py` script is responsible for packaging the editor, including the Java runtime and various dependencies, into a distributable format [editor/scripts/bundle.py:1-37]().
-   **Engine Runtime**: The editor interacts with the engine via SSDP for target discovery and the `hot-reload` system [editor/src/clj/editor/app_view.clj:55-83]().
-   **Build System**: Orchestrated via `editor.pipeline.bob` and native extension handling in `editor.engine.native-extensions` [editor/src/clj/editor/app_view.clj:44-67](). The `launcher.cpp` program is a C++ executable that reads configuration from `bundle-resources/config` to locate the Java runtime and editor JAR, then launches the JVM [engine/tools/src/launcher/launcher.cpp:164-171](), [editor/bundle-resources/config:16-21]().

**Sources:** [editor/src/clj/editor/app_view.clj:29-88](), [editor/src/clj/editor/workspace.clj:43-55](), [editor/scripts/bundle.py:1-37](), [engine/tools/src/launcher/launcher.cpp:164-171](), [editor/bundle-resources/config:16-21]()

---

