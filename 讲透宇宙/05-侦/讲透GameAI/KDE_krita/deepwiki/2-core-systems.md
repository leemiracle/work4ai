<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 2 Core Systems · fetched 2026-11-12 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This page documents the three fundamental architectural layers of Krita: the Document layer (data/model), View layer (presentation), and Window layer (UI container). These systems implement a Model-View-Controller pattern where `KisDocument` manages image data and persistence, `KisView` handles display and interaction with a single document, and `KisMainWindow` provides the windowing and UI chrome. The singleton `KisPart` coordinates these components and manages application-wide state.

For information about canvas rendering backends, see [Canvas and Rendering](#3). For layer management operations, see [Layer System](#7).

---

## Document-View-Window Architecture

The core architecture separates data management, presentation, and UI concerns into three distinct layers coordinated by `KisPart`.

### Architecture Overview

```mermaid
graph TB
    subgraph "Coordination Layer"
        KisPart["KisPart<br/>(Singleton Coordinator)"]
    end
    
    subgraph "Window Layer"
        MainWindow["KisMainWindow<br/>MDI Container"]
        ViewManager["KisViewManager<br/>Tool/Action Management"]
        MdiArea["QMdiArea<br/>Document Tabs"]
        Dockers["Docker System<br/>Panels/Tools"]
        MainWindow --> ViewManager
        MainWindow --> MdiArea
        MainWindow --> Dockers
    end
    
    subgraph "View Layer"
        View1["KisView<br/>Document Display"]
        View2["KisView<br/>Document Display"]
        Canvas["KisCanvas2<br/>Rendering Surface"]
        ZoomMgr["KisZoomManager"]
        CanvasController["KisCanvasController"]
        View1 --> Canvas
        View1 --> ZoomMgr
        View1 --> CanvasController
    end
    
    subgraph "Document Layer"
        Doc1["KisDocument"]
        Doc2["KisDocument"]
        Image["KisImageSP<br/>Pixel Data"]
        UndoStack["KUndo2Stack<br/>Undo/Redo"]
        ImportExport["KisImportExportManager<br/>File I/O"]
        Doc1 --> Image
        Doc1 --> UndoStack
        Doc1 --> ImportExport
    end
    
    KisPart --> MainWindow
    KisPart --> View1
    KisPart --> View2
    KisPart --> Doc1
    KisPart --> Doc2
    
    MainWindow --> View1
    MainWindow --> View2
    MdiArea --> View1
    MdiArea --> View2
    
    View1 -.displays.-> Doc1
    View2 -.displays.-> Doc2
    
    ViewManager --> View1
```

**Sources:** [libs/ui/KisPart.h:51-292](), [libs/ui/KisDocument.h:62-646](), [libs/ui/KisView.h:54-386](), [libs/ui/KisMainWindow.h:38-504]()

---

## The Document Layer

`KisDocument` is the model layer that manages image data, persistence, and editing history. Each document owns exactly one `KisImageSP` containing the pixel data and layer hierarchy. For deep technical details on saving mechanisms and the undo system, see [Document Management](#2.1).

### Document Structure

```mermaid
graph TB
    KisDocument["KisDocument<br/>Main Container"]
    
    subgraph "Image Data"
        KisImage["KisImageSP<br/>Pixel Engine"]
        NodeHierarchy["Layer/Node Tree<br/>KisGroupLayer root"]
        ColorSpace["Color Space Info<br/>Profile/Depth"]
    end
    
    subgraph "Undo System"
        UndoStack["UndoStack<br/>extends KUndo2Stack"]
        UndoStore["KisDocumentUndoStore<br/>Command Storage"]
    end
    
    subgraph "Persistence"
        ImportExportMgr["KisImportExportManager"]
        AutoSave["Auto-save Timer<br/>QTimer"]
        PathInfo["File Path<br/>MIME Type<br/>Modified Flag"]
    end
    
    subgraph "Metadata"
        DocInfo["KoDocumentInfo<br/>Author/Title/Comments"]
        GridConfig["KisGridConfig"]
        GuidesConfig["KisGuidesConfig"]
        Assistants["Painting Assistants List"]
    end
    
    KisDocument --> KisImage
    KisDocument --> UndoStack
    KisDocument --> ImportExportMgr
    KisDocument --> AutoSave
    KisDocument --> DocInfo
    KisDocument --> PathInfo
    
    KisImage --> NodeHierarchy
    KisImage --> ColorSpace
    
    UndoStack --> UndoStore
    
    DocInfo --> GridConfig
    DocInfo --> GuidesConfig
    DocInfo --> Assistants
```

**Sources:** [libs/ui/KisDocument.cpp:294-446](), [libs/ui/KisDocument.h:62-646]()

---

## The View Layer

`KisView` is the presentation layer that displays a document and handles user interaction with the canvas. Multiple views can display the same document simultaneously with independent zoom and pan settings. For details on how views manage tools and coordinate with the canvas, see [View System](#2.2).

### View Structure

```mermaid
graph TB
    KisView["KisView<br/>Document Display Widget"]
    
    subgraph "Canvas System"
        CoordConverter["KisCoordinatesConverter<br/>Widget↔Image Transform"]
        CanvasController["KisCanvasController<br/>Scroll/Pan Management"]
        Canvas2["KisCanvas2<br/>Rendering Abstraction"]
        CanvasWidget["OpenGL or QPainter Widget"]
    end
    
    subgraph "View Management"
        ViewManager["KisViewManager<br/>Tool/Action Coordination"]
        ZoomManager["KisZoomManager<br/>Zoom State"]
        InputManager["KisInputManager<br/>Input Events"]
        ResourceProvider["KisCanvasResourceProvider<br/>Current Tool/Color/Brush"]
    end
    
    subgraph "Display Features"
        Decorations["Canvas Decorations<br/>Assistants/Refs"]
        AssistantsDecor["KisPaintingAssistantsDecoration"]
        RefImagesDecor["KisReferenceImagesDecoration"]
    end
    
    KisView --> CoordConverter
    KisView --> CanvasController
    KisView --> Canvas2
    KisView --> ViewManager
    KisView --> ZoomManager
    
    CanvasController --> Canvas2
    Canvas2 --> CanvasWidget
    Canvas2 --> CoordConverter
    
    ViewManager --> InputManager
    ViewManager --> ResourceProvider
    
    Canvas2 --> Decorations
    Decorations --> AssistantsDecor
    Decorations --> RefImagesDecor
    
    KisView -.observes.-> KisDocument
```

**Sources:** [libs/ui/KisView.cpp:102-255](), [libs/ui/KisView.h:54-386]()

---

## The Window Layer

`KisMainWindow` is the top-level UI container that provides MDI (Multiple Document Interface), dockers, menus, toolbars, and window-level coordination. Each main window can display multiple documents in tabs. For more information on MDI implementation and docker management, see [Window System](#2.3).

### Window Structure

```mermaid
graph TB
    KisMainWindow["KisMainWindow<br/>extends KXmlGuiWindow"]
    
    subgraph "Central Widget Stack"
        WidgetStack["QStackedWidget"]
        WelcomePage["KisWelcomePageWidget"]
        MdiArea["QMdiArea<br/>Tab-based MDI"]
        SubWindows["QMdiSubWindow instances<br/>contain KisView"]
    end
    
    subgraph "View Management"
        ViewManager["KisViewManager<br/>owns KisActionManager"]
        ActionCollection["KisKActionCollection<br/>All Actions"]
        NodeManager["KisNodeManager<br/>Layer Operations"]
        SelectionManager["KisSelectionManager"]
    end
    
    subgraph "Dockers"
        DockWidgetsMap["QMap<QString, QDockWidget*>"]
        ToolOptionsDocker["KoToolDocker<br/>Tool Options"]
        LayerBox["LayerBox Docker"]
        OtherDockers["Color, Brush, etc."]
    end
    
    subgraph "Session Management"
        WorkspaceModel["KisResourceModel<br/>Workspaces"]
        WindowState["Window Geometry/State"]
        WindowLayoutMgr["KisWindowLayoutManager"]
    end
    
    KisMainWindow --> WidgetStack
    KisMainWindow --> ViewManager
    KisMainWindow --> DockWidgetsMap
    KisMainWindow --> WorkspaceModel
    
    WidgetStack --> WelcomePage
    WidgetStack --> MdiArea
    MdiArea --> SubWindows
    SubWindows --> KisView
    
    ViewManager --> ActionCollection
    ViewManager --> NodeManager
    ViewManager --> SelectionManager
    
    DockWidgetsMap --> ToolOptionsDocker
    DockWidgetsMap --> LayerBox
    DockWidgetsMap --> OtherDockers
    
    WindowLayoutMgr --> WindowState
```

**Sources:** [libs/ui/KisMainWindow.cpp:179-661](), [libs/ui/KisMainWindow.h:38-504]()

---

## The Coordination Layer

`KisPart` is the singleton coordinator that manages the lifecycle and relationships of all documents, views, and windows. It serves as the application-wide registry and factory for core components. For details on how sessions capture the application state, see [Session and Workspace Management](#2.4).

### KisPart Coordination

```mermaid
graph TB
    KisPart["KisPart (Singleton)<br/>Application Coordinator"]
    
    subgraph "Managed Lists"
        Documents["QList<QPointer<KisDocument>><br/>All Open Documents"]
        Views["QList<QPointer<KisView>><br/>All Views"]
        MainWindows["QList<QPointer<KisMainWindow>><br/>All Windows"]
    end
    
    subgraph "Factory Methods"
        CreateDoc["createDocument()<br/>createTemporaryDocument()"]
        CreateView["createView()"]
        CreateWindow["createMainWindow()"]
    end
    
    subgraph "Session Management"
        CurrentSession["KisSessionResourceSP<br/>currentSession"]
        SessionManager["KisSessionManagerDialog"]
    end
    
    subgraph "Global Services"
        IdleWatcher["KisIdleWatcher<br/>Detect Idle State"]
        AnimCache["KisAnimationCachePopulator<br/>Background Rendering"]
        PlaybackEngine["KisPlaybackEngine<br/>Animation Playback"]
    end
    
    KisPart --> Documents
    KisPart --> Views
    KisPart --> MainWindows
    
    KisPart --> CreateDoc
    KisPart --> CreateView
    KisPart --> CreateWindow
    
    KisPart --> CurrentSession
    KisPart --> SessionManager
    
    KisPart --> IdleWatcher
    KisPart --> AnimCache
    KisPart --> PlaybackEngine
    
    IdleWatcher -.triggers.-> AnimCache
    
    Documents -.tracked by.-> IdleWatcher
```

**Sources:** [libs/ui/KisPart.cpp:89-191](), [libs/ui/KisPart.h:51-292]()

---

## Summary

The Krita core systems implement a clean separation of concerns:

| Layer | Primary Class | Responsibility | Multiplicity |
|-------|---------------|----------------|--------------|
| **Document** | `KisDocument` | Data/model: image, undo stack, persistence | One per open file |
| **View** | `KisView` | Presentation: display, zoom, canvas | Multiple per document |
| **Window** | `KisMainWindow` | UI container: MDI, dockers, menus | Multiple per application |
| **Coordinator** | `KisPart` | Registry: manage all instances | Singleton |

This architecture enables:
- Multiple views of same document with independent zoom/pan [libs/ui/KisView.h:404-411]()
- Multiple windows for multi-monitor workflows [libs/ui/KisMainWindow.cpp:1755-1881]()
- Clean separation between data and presentation [libs/ui/KisDocument.cpp:316-320]()
- Consistent undo/redo across all views of a document [libs/ui/KisDocument.cpp:302]()
- Independent document lifecycles within same application [libs/ui/KisPart.cpp:106-109]()

For detailed information about specific subsystems:
- Document serialization and KRA format: see [Document Management](#2.1)
- Canvas rendering and tool interaction: see [View System](#2.2)
- Docker management and workspace layouts: see [Window System](#2.3)
- Session persistence and window arrangements: see [Session and Workspace Management](#2.4)

---

