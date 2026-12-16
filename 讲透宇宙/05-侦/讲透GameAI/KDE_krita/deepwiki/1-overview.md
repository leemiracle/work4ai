<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/CONTRIBUTING.md
- AUTHORS
- CODE_OF_CONDUCT.md
- HACKING
- Mainpage.dox
- README.md

</details>



This document provides a high-level introduction to the Krita codebase architecture, covering the major systems, their interactions, and how the application is structured from build to runtime. It serves as an entry point for developers who need to understand how Krita's components fit together.

For detailed information about specific subsystems, see:
- [Build System and Configuration](#1.1) — Comprehensive guide to CMake configuration, dependency management, and platform-specific settings.
- [Application Structure](#1.2) — Overview of the core application classes: `KisApplication`, `KisPart`, `KisMainWindow`, `KisDocument`, and `KisView`.
- [Initialization and Startup](#1.3) — Detailed walkthrough of application startup from `main()` through OpenGL initialization and plugin loading.

## Application Foundation

Krita is a Qt5/Qt6-based desktop application built using CMake, with a modular plugin architecture. The application follows a Model-View-Controller pattern where `KisImage` represents the model (pixel data and layer hierarchy), `KisView` represents the view (display and user interaction), and various manager classes act as controllers.

**Core Application Flow**

```mermaid
graph TB
    main["main.cc<br/>main()"]
    app["KisApplication"]
    part["KisPart<br/>(singleton)"]
    mainwin["KisMainWindow"]
    doc["KisDocument"]
    view["KisView"]
    image["KisImage"]
    
    main -->|"Creates"| app
    app -->|"Calls start()"| part
    part -->|"Creates"| mainwin
    mainwin -->|"Hosts"| view
    view -->|"Displays"| doc
    doc -->|"Contains"| image
    
    part -.->|"Coordinates"| mainwin
    part -.->|"Manages"| doc
    part -.->|"Tracks"| view
```

**Sources:** [krita/main.cc:214-681](), [libs/ui/KisApplication.cpp:219-334](), [libs/ui/KisPart.cpp:1-1000](), [libs/ui/KisMainWindow.cpp:344-661]()

The application entry point is `main()` in [krita/main.cc:214](), which:
1. Configures OpenGL rendering based on system capabilities and user preferences.
2. Creates the `KisApplication` instance.
3. Initializes resource systems (brushes, patterns, gradients).
4. Starts the main event loop.

`KisApplication` (defined in [libs/ui/KisApplication.cpp:219]()) manages application-wide state including plugin loading via `KoPluginLoader`, resource type registration, and single-instance management via `QtSingleApplication`.

`KisPart` ([libs/ui/KisPart.cpp]()) is a singleton coordinator that creates and manages `KisMainWindow` instances and coordinates the document lifecycle across windows.

## Major Subsystems

### Document-View-Canvas Architecture

```mermaid
graph TB
    subgraph Model
        KisDocument["KisDocument<br/>File I/O, Undo, Metadata"]
        KisImage["KisImage<br/>Pixel Engine, Layers"]
        KisNode["KisNode Hierarchy<br/>Paint/Group/Mask Layers"]
    end
    
    subgraph View
        KisView["KisView<br/>Display Configuration"]
        KisViewManager["KisViewManager<br/>Tool/Action Management"]
    end
    
    subgraph Canvas
        KisCanvas2["KisCanvas2<br/>Backend Abstraction"]
        KisOpenGLCanvas2["KisOpenGLCanvas2<br/>GPU Rendering"]
        KisQPainterCanvas["KisQPainterCanvas<br/>CPU Fallback"]
    end
    
    subgraph Controllers
        KisNodeManager["KisNodeManager<br/>Layer Operations"]
        KisLayerManager["KisLayerManager<br/>Layer Properties"]
        KisToolProxy["KisToolProxy<br/>Tool Delegation"]
    end
    
    KisDocument --> KisImage
    KisImage --> KisNode
    KisView --> KisDocument
    KisView --> KisViewManager
    KisView --> KisCanvas2
    KisCanvas2 --> KisOpenGLCanvas2
    KisCanvas2 --> KisQPainterCanvas
    KisViewManager --> KisNodeManager
    KisViewManager --> KisLayerManager
    KisCanvas2 --> KisToolProxy
    KisOpenGLCanvas2 -.->|"Reads"| KisImage
    KisQPainterCanvas -.->|"Reads"| KisImage
```

**Sources:** [libs/ui/KisDocument.cpp:602-650](), [libs/ui/KisDocument.cpp:167-292](), [libs/ui/KisView.cpp:100-118](), [libs/ui/KisView.cpp:202-210](), [libs/ui/canvas/kis_canvas2.cpp:144-490](), [libs/ui/opengl/kis_opengl_canvas2.cpp:81-159]()

*   **KisDocument** ([libs/ui/KisDocument.cpp:602-650]()): The model layer managing the `KisImage` lifecycle, file I/O, and the undo stack via `KUndo2Stack`.
*   **KisView** ([libs/ui/KisView.cpp:202-210]()): Connects documents to the UI, owning the canvas and managing view transformations.
*   **KisCanvas2** ([libs/ui/canvas/kis_canvas2.cpp:144-490]()): Abstracts rendering backends, delegating to `KisOpenGLCanvas2` or `KisQPainterCanvas`.

### Resource System

The resource system (introduced in Krita 5.0) manages brushes, patterns, gradients, and other reusable assets using a SQLite-backed cache.

**Sources:** [libs/ui/KisResourceServerProvider.cpp](), [libs/ui/KisApplication.cpp:370-400](), [libs/resources/KisResourceLocator.h]()

*   **KisResourceLocator**: A singleton that registers storage locations (folders, bundles, memory) and coordinates with the database.
*   **KisResourceCacheDb**: Provides SQLite storage for resource metadata, tags, and version history.
*   **Resource Loaders**: Registered in `KisApplication::registerResources()` [libs/ui/KisApplication.cpp:418-460]() for various types like `KisPaintOpPreset` and `KoPattern`.

### Painting Pipeline

The painting pipeline transforms user input into pixel changes through several stages, ensuring stroke isolation.

**Sources:** [libs/ui/input/kis_input_manager.cpp:1-100](), [libs/ui/tool/kis_tool_freehand.cc:1-200](), [libs/ui/tool/strokes/freehand_stroke.cpp:1-200]()

1.  **Input Processing**: `KisInputManager` captures events and `KisToolProxy` routes them to the active tool.
2.  **Tool Activation**: Tools like `KisToolFreehand` use `KisPaintOpPreset` for brush configuration.
3.  **Stroke Execution**: `KisResourcesSnapshot` captures configuration at the start, and `FreehandStroke` executes the changes via the `KisUpdateScheduler`.

### Build System and Configuration

Krita uses CMake for project definition and dependency management.

**Sources:** [CMakeLists.txt:1-200](), [libs/CMakeLists.txt](), [plugins/CMakeLists.txt]()

*   **CMake Configuration**: Supports both Qt5 and Qt6 [CMakeLists.txt:14]().
*   **Version Management**: Defined via `KRITA_VERSION_STRING` [CMakeLists.txt:134-145]().
*   **Component Structure**: Core logic in `libs/`, dynamic features in `plugins/`, and platform-specific logic in `packaging/`.

## Initialization Sequence

The initialization sequence ensures that the environment is ready for rendering and resource management before the UI is shown.

```mermaid
sequenceDiagram
    participant main as main()
    participant KisApplication
    participant KisOpenGL
    participant KisResourceLocator
    participant KisPart
    participant KisMainWindow
    
    main->>main: Load kritadisplayrc
    main->>KisOpenGL: selectSurfaceConfig()
    KisOpenGL->>KisOpenGL: Probe GPU capabilities
    KisOpenGL-->>main: Renderer config
    
    main->>KisApplication: new KisApplication()
    KisApplication->>KisApplication: Set Qt attributes
    
    main->>KisApplication: initializeGlobals()
    main->>KisApplication: addResourceTypes()
    main->>KisApplication: registerResources()
    
    KisApplication->>KisResourceLocator: initialize()
    KisResourceLocator->>KisResourceLocator: Create SQLite DB
    KisResourceLocator->>KisResourceLocator: Scan storages
    
    KisApplication->>KisApplication: loadPlugins()
    KisApplication->>KisPart: startBlankSession()
    KisPart->>KisMainWindow: new KisMainWindow()
    KisMainWindow->>KisMainWindow: Setup UI and canvas
```

**Sources:** [krita/main.cc:358-681](), [libs/ui/KisApplication.cpp:363-632](), [libs/ui/KisMainWindow.cpp:344-661]()

1.  **OpenGL Setup**: GPU capabilities are probed to select the best surface configuration [libs/ui/opengl/kis_opengl.cpp:500-800]().
2.  **Global Initialization**: `KisApplication` sets up global states and registers resource types [libs/ui/KisApplication.cpp:370-400]().
3.  **UI Launch**: `KisPart` starts a session and creates the `KisMainWindow`, which loads its UI from `krita5.xmlgui`.

## Code Organization

*   **libs/**: Core libraries including the pixel engine (`image/`), UI framework (`ui/`), and brush engines (`brushengine/`).
*   **plugins/**: Extensions for tools, file formats, and filters.
*   **packaging/**: Scripts for creating AppImages, installers, and APKs.
*   **HACKING**: Contains coding guidelines, preferring Qt classes over STL and specific indentation rules [HACKING:1-100]().

**Sources:** [CMakeLists.txt:1-100](), [libs/CMakeLists.txt:1-50](), [HACKING:1-100]()

---

